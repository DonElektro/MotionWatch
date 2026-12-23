#!/usr/bin/env python3
"""Test «🎒 Folge mir» im laufenden Simulator, im Bergtal (MoveEye Teil 639zzzzzzzzzzzzzzf + Sim mover_folge.gd, Besitzer 21.12.2026).

Gegen einen laufenden 3D-Simulator (CI: Job «Simulator · läuft», $SIM). Der Test ist hier «MoveEye»: er nimmt den Fahr-Kern
FmKern und fm_tracks AUS DER PROGRAMMDATEI ($MW, gleiche Rechnung wie auf dem Pi) und schickt die Ketten wie MoveEye über
POST /state. Das Bild des Simulators braucht er nicht (headless): wo du bist, sagt der Simulator selbst («folge_test» «wahr» =
was eine perfekte Personen-Erkennung melden würde: Richtung und Abstand vom Rover aus). Lage, Neigung, Abstandssensoren und
Last kommen wie im Betrieb aus «mover_pose».

  1. Bergtal, Mover an, die eigene Figur geht einen Weg mit zwei Kurven («folge_test» gehe, 1,1 m/s) – der Rover folgt
     der SPUR (keine Abkürzung über die Kurven: höchstens 1,5 m neben deinem Weg), hält Abstand (am Ziel 2–4,5 m, «wait»),
     nie schneller als Schritttempo
  2. Hindernis vor dem Rover (Abstandssensoren): Halt «obstacle»; die Figur geht weiter -> Warnung «far» über 15 m;
     Hindernis weg -> weiter, holt auf
  3. verloren (keine Sicht mehr): «lost», fährt der Spur nach (höchstens 20 m und nie näher als der Abstand an deinen letzten
     Ort), dann Halt «lost»
  4. Last: 80 kg mit dem heutigen Motor – an einer Steigung steht er («stall» -> Halt); mit dem starken Motor fährt er.
     (Kommt der Weg an keiner Steigung vorbei, steht im Bericht «Steigung nicht getroffen» – die Rechnung selbst prüft
     werkzeuge/folge_mir_test.gd.)
  5. die echte Kette in diesem Prozess: fm_start, _fm_loop, mover_drive, MoverControl (Rampe, Totmann), SimLink – nur das
     Kamerabild (Personen-Erkennung) ist durch die Wahrheit ersetzt (mit dem Bild: werkzeuge/folge_mir_bild_test.py); dazu
     Not-Aus während der Fahrt = beendet, nach «Freigeben» steht der Rover im Simulator weiter
  Der Mover steht im Simulator auf 0,8 m/s (ab Werk): «Folge mir» bringt sein Höchsttempo selbst mit («full»).

  python3 werkzeuge/folge_mir_sim_test.py --sim http://127.0.0.1:9461 [--datei webcam_bewegung_X_Y_Z.py]
"""
import argparse
import glob
import json
import math
import os
import re
import sys
import tempfile
import time
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
FEHLER = []
OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def ok(cond, what):
    (FEHLER.append(what) if not cond else None)
    print(("  ✓ " if cond else "  ✗ ") + what, flush=True)


def neueste():
    return sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                  key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1]


def lade(datei):
    """the program in this process (no start): FmKern, fm_tracks, _fm_seg_dist come from the zip (zd_exec)"""
    os.environ["MOTIONWATCH_HOME"] = tempfile.mkdtemp(prefix="fm_sim_")
    ns = {"__name__": "mw_fm_sim", "__file__": os.path.abspath(datei)}
    exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
    return ns


class Sim:
    def __init__(self, base):
        self.base = base.rstrip("/")

    def _post(self, path, d, timeout=30):
        for k in range(3):                               # a busy CI computer: a late frame is no error (a second try)
            try:
                r = OP.open(urllib.request.Request(self.base + path, data=json.dumps(d).encode(), headers={"Content-Type": "application/json"}),
                            timeout=timeout)
                return json.loads(r.read())
            except (TimeoutError, OSError):
                if k == 2:
                    raise
                time.sleep(1.0)

    def ctl(self, d, timeout=60):
        return self._post("/control", d, timeout)

    def state(self, l, r, follow=None):
        return self._post("/state", {"v": 1, "t": time.time(), "uid": "folge-mir-test:1", "device": "Folge-Test",
                                     "drive": {"l": l, "r": r}, "follow": follow or {"on": False}}, 30)


def tal(p0, az, fwd, right):
    """a point fwd m ahead and right m to the right of p0 (Tal-Meter, az from north clockwise)"""
    a = math.radians(az)
    return [round(p0[0] + fwd * math.sin(a) + right * math.cos(a), 2), round(p0[1] - fwd * math.cos(a) + right * math.sin(a), 2)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sim", default=os.environ.get("SIM", "http://127.0.0.1:9461"))
    ap.add_argument("--datei", default="")
    a = ap.parse_args()
    ns = lade(a.datei or neueste())
    FmKern, fm_tracks, seg_dist = ns["FmKern"], ns["fm_tracks"], ns["_fm_seg_dist"]
    S = Sim(a.sim)
    print("1. Bergtal, Mover, Figur geht einen Weg mit Kurven")
    if not S.ctl({"action": "bkarte", "do": "info"}).get("bergtal"):
        S.ctl({"action": "scenario", "id": "bergtal"}, 300)
    t0 = time.time()
    while time.time() - t0 < 300 and not S.ctl({"action": "bkarte", "do": "info"}).get("bergtal"):
        time.sleep(2)
    def run(secs, kern, see=True, stop_when=None, log=None):
        """«MoveEye» for secs seconds: 10 × a second the state (tracks) to the simulator, the truth of where you are, the core"""
        t_end = time.time() + secs
        l = rr = 0.0
        last = None
        while time.time() < t_end:
            t = time.time()
            follow = {"on": True, "vehicle": "mover", "v": kern.v, "w": kern.w, "st": kern.state, "full": kern.vmax}
            rep = S.state(l, rr, follow)
            w = S.ctl({"action": "folge_test", "do": "wahr"})
            mp = rep.get("mover_pose") or w.get("pose") or {}
            if not mp:
                time.sleep(0.1); continue
            pose = (float(mp["x"]), float(mp["y"]), float(mp["yaw"]))
            obs = tuple(w["rel"]) if see and w.get("rel") else None
            v, om = kern.step(t, pose, obs, {"obst": mp.get("obst"), "pitch": mp.get("pitch"), "roll": mp.get("roll"), "stall": mp.get("stall")})
            l, rr = fm_tracks(v, om, float(mp.get("vmax") or 0.8), float(mp.get("track") or 0.74))
            last = {"t": t, "pose": pose, "v": v, "st": kern.state, "why": kern.why, "ev": list(kern.events),
                    "you": w.get("you"), "done": bool(w.get("walk_done")), "mp": mp, "rel": w.get("rel")}
            kern.events = []
            if log is not None:
                log.append(last)
            if stop_when is not None and stop_when(last):
                break
            time.sleep(max(0.0, 0.1 - (time.time() - t)))
        S.state(0, 0, {"on": False})
        return last

    # the figure walks a way with two bends («folge_test» gehe: evenly 1.1 m/s, round things like a person); a way where a stone /
    # a tree pushes it more than 1.5 m aside is no clean trail: then the next way (mirrored, behind)
    VARIANTEN = [((0, 4), (0, 16), (10, 16), (10, 28)), ((0, 4), (0, 16), (-10, 16), (-10, 28)), ((0, -4), (0, -16), (10, -16), (10, -28)),
                 ((4, 0), (16, 0), (16, 10), (28, 10)), ((-4, 0), (-16, 0), (-16, -10), (-28, -10))]
    for vi, var in enumerate(VARIANTEN):
        S.ctl({"action": "folge_test", "do": "weg"})
        S.ctl({"action": "set", "id": "mover_on", "value": False})       # back to the start place (main.set_mover -> mover_home)
        S.ctl({"action": "set", "id": "mover_on", "value": True})
        S.ctl({"action": "set", "id": "mover_max", "value": 0.8})       # ab Werk - «Folge mir» bringt sein Tempo selbst mit («full»)
        S.ctl({"action": "folge_test", "do": "last", "kg": 0, "motor": "heute"})
        rep = {}
        for _ in range(30):
            rep = S.state(0, 0)
            if rep.get("mover_pose"):
                break
            time.sleep(0.3)
        mp = rep.get("mover_pose") or {}
        if vi == 0:
            ok(all(k in mp for k in ("x", "y", "yaw", "odo", "pitch", "roll", "obst", "load_kg", "stall", "vmax", "track")), f"mover_pose mit allen Feldern ({sorted(mp)})")
        path = [list(p_) for p_ in var]
        r = S.ctl({"action": "folge_test", "do": "gehe", "pts": path, "v": 1.1})
        ok(r.get("ok"), f"die Figur geht los ({r.get('error', '')})")
        vor = float((S.state(0, 0).get("mover_pose") or {}).get("vmax") or 0)     # the top speed without «Folge mir» (the figure walks = exploring)
        kern = FmKern(dist=3.0, warn=15.0, vmax=1.4, others="slow", strict=True)   # strict wie im Betrieb: fehlende Felder = Halt
        log = []
        run(150, kern, log=log, stop_when=lambda e: e["done"] and e["st"] == "wait")
        walked = [tuple(e["you"]) for e in log if e.get("you")]
        dev = max((seg_dist(y_, path) for y_ in walked), default=99.0)
        if dev < 1.5:
            break
        print(f"  Weg {vi + 1}: die Figur musste {dev:.1f} m ausweichen (Hindernis im Weg) - nächster Weg")
    movs = [tuple(e["pose"][:2]) for e in log]
    print(f"  Weg {vi + 1}: {len(log)} Schritte, gefahren {log[-1]['mp'].get('odo') if log else '?'} m")
    ok(log and log[-1]["done"], "die Figur ist am Ziel")
    off = [seg_dist(m, [(0.0, 0.0)] + walked) for m in movs]
    if off:
        i_ = off.index(max(off))
        print(f"  grösster Abstand des Rovers von deiner Spur: {max(off):.2f} m (Schritt {i_} von {len(movs)}, Rover {movs[i_]})")
    if os.environ.get("FM_LOG"):
        json.dump({"walked": walked, "movs": movs, "log": [{k: e[k] for k in ("t", "pose", "v", "st", "why", "rel", "you")} for e in log]},
                  open(os.environ["FM_LOG"], "w"))
    ok(off and max(off) < 1.5, "der Rover fährt deiner Spur nach (keine Abkürzung über die Kurven, < 1,5 m)")
    turned = [e["pose"][2] for e in log]
    ok(max(turned) - min(turned) > 60.0, f"er ist um die Kurven gefahren (Drehung {max(turned) - min(turned):.0f}°)")
    gap = log[-1]["rel"][1] if log and log[-1].get("rel") else None
    ok(log and log[-1]["st"] == "wait" and gap is not None and 2.0 <= gap <= 4.5, f"am Ziel: wartet im Abstand ({log[-1]['st'] if log else '?'}, {gap} m)")
    ok(max(e["v"] for e in log) <= 1.4 + 1e-6, "nie schneller als Schritttempo (1,4 m/s)")
    vm = [float(e["mp"].get("vmax") or 0) for e in log[5:]]
    ok(vm and abs(max(vm) - 1.4) < 0.02 and abs(min(vm) - 1.4) < 0.02, f"der Simulator fährt mit dem Tempo von «Folge mir» (vmax {min(vm) if vm else '?'} … {max(vm) if vm else '?'}), obwohl der Mover auf 0,8 m/s steht")
    odo = [(e["t"], float(e["mp"].get("odo") or 0)) for e in log]
    # (the simulator without a picture saves frames: the metres come in jumps - so over ~8 s, not over 2 s)
    vmax_ist = max(((b[1] - a[1]) / (b[0] - a[0]) for a, b in zip(odo, odo[80:]) if b[0] - a[0] > 6.0), default=0.0)
    ok(0.3 < vmax_ist <= 1.5, f"gemessen im Simulator über je ~8 s: nie schneller als Schritttempo ({vmax_ist:.2f} m/s)")
    rep = S.state(0, 0, {"on": False})
    time.sleep(0.3)
    rep = S.state(0, 0, {"on": False})
    nach = float((rep.get("mover_pose") or {}).get("vmax") or 0)
    ok(abs(nach - vor) < 0.02, f"ohne «Folge mir»: wieder das Tempo von vorher ({vor} m/s vorher, {nach} m/s danach; solange die Figur geht, gilt das Erkunden-Tempo)")

    def weiter(m):
        """from where you stand m metres further in the direction of your last leg"""
        y0 = walked[-1]
        y1 = next((q for q in reversed(walked) if math.dist(q, y0) >= 2.0), (0.0, 0.0))   # 2 m back on your way (not where you stood)
        d_ = math.dist(y0, y1) or 1.0
        return [list(y0), [y0[0] + (y0[0] - y1[0]) / d_ * m, y0[1] + (y0[1] - y1[1]) / d_ * m]]

    print("2. Hindernis vor dem Rover, die Figur geht weiter")
    S.ctl({"action": "folge_test", "do": "hindernis", "ahead": 1.4, "side": 0.0, "r": 0.4})
    S.ctl({"action": "folge_test", "do": "gehe", "pts": weiter(22), "v": 1.1})
    log2 = []
    run(80, kern, log=log2, stop_when=lambda e: any(x["k"] == "far" for x in e["ev"]) or e["done"])
    evs = [x for e in log2 for x in e["ev"]]
    ok(any(x["k"] == "halt" and x["why"] == "obstacle" for x in evs), f"Halt am Hindernis ({[x['k'] + ':' + x['why'] for x in evs]})")
    ok(any(x["k"] == "far" for x in evs), "Warnung: über 15 m weg")
    moved = math.dist(log2[0]["pose"][:2], log2[-1]["pose"][:2]) if log2 else 9
    ok(moved < 1.0, f"steht vor dem Hindernis (bewegt {moved:.2f} m)")
    S.ctl({"action": "folge_test", "do": "weg"})
    log3 = []
    run(100, kern, log=log3, stop_when=lambda e: e["done"] and e["st"] == "wait")
    evs = [x for e in log3 for x in e["ev"]]
    ok(any(x["k"] == "resume" and x["why"] == "obstacle" for x in evs), "Hindernis weg: fährt weiter")
    ok(log3 and log3[-1]["st"] == "wait", f"hat aufgeholt und wartet ({log3[-1]['st'] if log3 else '?'})")
    walked = [tuple(e["you"]) for e in log3 if e.get("you")] or walked

    print("3. verloren: keine Sicht mehr (Prüfung G3: nie näher als der Abstand an deinen letzten Ort)")
    # first you get ahead (the rover stands at an obstacle), then the obstacle goes and at the same moment you are out of sight
    S.ctl({"action": "folge_test", "do": "hindernis", "ahead": 1.4, "side": 0.0, "r": 0.4})
    S.ctl({"action": "folge_test", "do": "gehe", "pts": weiter(12), "v": 1.1})
    run(40, kern, stop_when=lambda e: e["done"])
    S.ctl({"action": "folge_test", "do": "weg"})
    ort = tuple(kern.tgt) if kern.tgt else None
    log4 = []
    run(60, kern, see=False, log=log4, stop_when=lambda e: e["st"] == "halt" and e["why"] == "lost")
    evs = [x for e in log4 for x in e["ev"]]
    ok(any(x["k"] == "lost" for x in evs) and log4 and log4[-1]["st"] == "halt" and log4[-1]["why"] == "lost",
       f"verloren -> fährt der Spur nach -> Halt «lost» ({[x['k'] + ':' + x['why'] for x in evs]})")
    dl = float(log4[-1]["mp"].get("odo", 0)) - float(log4[0]["mp"].get("odo", 0)) if log4 else 0
    ok(2.0 < dl <= 21.0, f"verloren: noch {dl:.1f} m der Spur nach (höchstens 20 m)")
    nah = min((math.dist(e["pose"][:2], ort) for e in log4), default=0.0) if ort else 0.0
    ok(ort is not None and nah >= 2.5, f"nie näher als der Abstand (3 m) an deinen letzten Ort: {nah:.2f} m")
    walked = [tuple(e["you"]) for e in log4 if e.get("you")] or walked

    print("4. Last: 80 kg, heutiger Motor")
    S.ctl({"action": "folge_test", "do": "last", "kg": 80, "motor": "heute"})
    log5, evs = [], []
    for m_ in (25, -25):                               # on; was it downhill (no slope up), back the other way (uphill)
        if log5:
            walked = [tuple(e["you"]) for e in log5 if e.get("you")] or walked
        S.ctl({"action": "folge_test", "do": "gehe", "pts": weiter(m_), "v": 1.1})
        kern2 = FmKern(dist=3.0, warn=60.0, vmax=1.4, strict=True)
        run(35, kern2, log=log5, stop_when=lambda e: (e["st"] == "halt" and e["why"] in ("stall", "steep")) or (e["done"] and e["st"] == "wait"))
        evs = [x for e in log5 for x in e["ev"]]
        if any(x["k"] == "halt" and x["why"] in ("stall", "steep") for x in evs):
            break
    pitches = [abs(float(e["mp"].get("pitch") or 0)) for e in log5]
    if any(x["k"] == "halt" and x["why"] in ("stall", "steep") for x in evs):
        w_ = [x["why"] for x in evs if x["k"] == "halt"][-1]
        ok(True, f"am Hang ({max(pitches):.1f}°): Halt «{w_}» ({'Motor zu schwach für 80 kg' if w_ == 'stall' else 'zu steil'})")
        if w_ == "stall":
            S.ctl({"action": "folge_test", "do": "last", "kg": 80, "motor": "stark"})
            log6 = []
            run(15, kern2, log=log6, stop_when=lambda e: any(x["k"] == "resume" for x in e["ev"]))
            ok(any(x["k"] == "resume" and x["why"] == "stall" for e in log6 for x in e["ev"]), "starker Motor: fährt mit 80 kg weiter")
    else:
        print("  Neigung:", [round(float(e["mp"].get("pitch") or 0)) for e in log5][::5])
        print(f"  Steigung nicht getroffen (grösste Neigung {max(pitches) if pitches else 0:.1f}°) – Rechnung: folge_mir_test.gd")
    S.ctl({"action": "folge_test", "do": "last", "kg": 0, "motor": "heute"})

    print("5. die echte Kette: fm_start -> _fm_loop -> mover_drive -> MoverControl -> SimLink -> Simulator -> mover_pose")
    S.ctl({"action": "set", "id": "mover_on", "value": False})
    S.ctl({"action": "set", "id": "mover_on", "value": True})
    S.ctl({"action": "folge_test", "do": "weg"})
    CFG, FM = ns["CFG"], ns["FM"]
    CFG.update(sim_on=True, sim_url=a.sim, detection_on=True, ai_enabled=True, fm_dist=3.0, fm_vehicle="mover", fm_night=False, mover_mode="auto",
               servo_estop=False, armed=False, mover_speed=70)
    S.ctl({"action": "set", "id": "mover_max", "value": 0.8})
    ns["save_settings"] = lambda *x, **k: None
    ns["MOVERCTL"] = ns["MoverControl"]()
    ns["SimLink"]()
    t0 = time.time()
    # (the test itself steered the simulator until now: it gives the lead to this MoveEye after 4 s of silence - main.gd _mw_lead;
    #  «Folge mir» does not start while another MoveEye steers)
    while time.time() - t0 < 60 and not (ns["SIM"].get("ok") and ns["MOVER"].get("avail") and ns["SIM"].get("mover_pose") and not ns["SIM"].get("follower")):
        time.sleep(0.3)
    ok(ns["MOVER"].get("avail") and not ns["SIM"].get("follower"), f"MoveEye ist mit dem Simulator verbunden, steuert ihn und kennt den Mover ({ns['SIM'].get('msg')})")
    way = [list(p_) for p_ in VARIANTEN[vi][:3]]
    S.ctl({"action": "folge_test", "do": "gehe", "pts": way, "v": 1.0})
    st, err = ns["fm_start"]("Test")
    ok(st, f"fm_start ({err})")
    t0, you, rov, w, end_st = time.time(), [], [], {}, ""
    while time.time() - t0 < 120:
        w = S.ctl({"action": "folge_test", "do": "wahr"})
        FM["pt"] = FM["cam_obst_t"] = time.time()        # (instead of the picture: «a picture came, the camera sees no obstacle» …
        if w.get("rel"):                                 #  … and what _fm_frame would set - the picture itself: folge_mir_bild_test.py)
            FM["obs"], FM["obs_t"], FM["src"] = tuple(w["rel"]), time.time(), "camera"
            you.append(tuple(w["you"])); rov.append((w["pose"]["x"], w["pose"]["y"]))
        end_st = FM["state"]                              # read once: the loop of «Folge mir» runs on in its own thread and may
        if w.get("walk_done") and end_st == "wait":      # creep closer again («follow») right after this line (CI 23.12.2026)
            break
        time.sleep(0.1)
    gap = (w.get("rel") or [0, 99])[1]
    far = max(seg_dist(q, [(0.0, 0.0)] + you) for q in rov)
    ok(end_st == "wait" and 2.0 <= gap <= 4.5, f"der Rover ist nachgefahren und wartet ({end_st}, {gap} m)")
    ok(far < 1.5, f"auf deiner Spur ({far:.2f} m daneben)")
    ok(w.get("follow", {}).get("on") is True and abs(float(w["follow"].get("full") or 0) - 1.4) < 0.01, "der Simulator bekommt «follow» mit dem Höchsttempo «full»")
    # Not-Aus in the real chain (Prüfung R2): ended, the rover stands, after «Freigeben» nothing drives
    S.ctl({"action": "folge_test", "do": "gehe", "pts": [list(you[-1]), [you[-1][0] + (you[-1][0] - you[-30][0]) * 3, you[-1][1] + (you[-1][1] - you[-30][1]) * 3]] if len(you) > 30 else way, "v": 1.0})
    t0 = time.time()
    while time.time() - t0 < 20 and FM["state"] != "follow":
        w = S.ctl({"action": "folge_test", "do": "wahr"})
        FM["pt"] = FM["cam_obst_t"] = time.time()
        if w.get("rel"):
            FM["obs"], FM["obs_t"], FM["src"] = tuple(w["rel"]), time.time(), "camera"
        time.sleep(0.1)
    ok(FM["state"] == "follow", f"fährt wieder hinter dir her ({FM['state']} {FM['why']})")
    CFG["servo_estop"] = True
    time.sleep(2.5)
    o1 = float((S.ctl({"action": "folge_test", "do": "wahr"}).get("pose") or {}).get("odo") or 0)
    ok(not FM["on"], "Not-Aus während der Fahrt: «Folge mir» ganz beendet")
    CFG["servo_estop"] = False
    time.sleep(3.0)
    o2 = float((S.ctl({"action": "folge_test", "do": "wahr"}).get("pose") or {}).get("odo") or 0)
    ok(not FM["on"] and abs(o2 - o1) < 0.05, f"nach «Freigeben»: der Rover im Simulator bleibt stehen ({o2 - o1:.2f} m)")
    ns["fm_stop"]("Test")
    CFG["sim_on"] = False
    S.ctl({"action": "set", "id": "mover_on", "value": False})
    print()
    if FEHLER:
        print("FEHLER (%d): %s" % (len(FEHLER), " | ".join(FEHLER)), flush=True)
        os._exit(1)
    print("Folge-mir-Simulator-Test OK", flush=True)
    os._exit(0)                                          # (threads of the program in this process)


if __name__ == "__main__":
    main()
