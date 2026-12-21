#!/usr/bin/env python3
"""Test «🎒 Folge mir» (MoveEye Teil 639zzzzzzzzzzzzzzf, Besitzer 21.12.2026) – ohne Simulator, ohne Kamera:

  A) im eigenen Prozess (Programmdatei geladen, der Teil kommt aus der Zusatz-ZIP):
     1. fm_selftest (Spur ohne Abkürzung, 3 m warten, Schritttempo, verloren 20 m + Halt, Hindernis, steil / kippt / zu schwer,
        Warnung 15 m, andere Leute, Verdrahtung)
     2. kleine Welt (fm_drive_world): Haarnadel-Kurve (180°) ohne Abkürzung, du bleibst stehen = er wartet im Abstand (eingestellt
        2 / 6 m), du kommst zurück = er fährt nicht rückwärts, Tempo nie über fm_vmax
     3. Betrieb mit nachgemachtem Rover: Start / Stopp (Web, QR-Karte «M», Markier-Karte umdrehen), Schutz pausiert (is_armed),
        Kopf gehört «follow» (kopf_may), 410 folgt nicht der grössten Person, Antippen wählt die Person, Push + Ton bei Halt,
        Akku-Warnung, Zustand «follow» an den Simulator, ohne Fahrzeug kein Start, Not-Aus
     4. Rechte: Familie (Recht «head») ja, Kind / Gast nein; Pi-Fenster (nachgemachtes tkinter): Fenster, Start / Stopp, ×
  B) MoveEye ohne Fenster (Demo-Kamera, kein Rover): /folge, /api/folge (Zustand, Start ohne Fahrzeug = Fehler in der Sprache),
     Mehr › Unterwegs mit «🎒 Folge mir», Anleitung «folge-mir» in 5 Sprachen, Einstellungen fm_* im Schema (Mover, «Folge mir ▸»)

  python3 werkzeuge/folge_mir_test.py [--datei X.py] [--nur-a]
"""
import argparse
import glob
import json
import math
import os
import re
import shutil
import sys
import tempfile
import types
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
FEHLER = []


def ok(cond, what):
    (FEHLER.append(what) if not cond else None)
    print(("  ✓ " if cond else "  ✗ ") + what, flush=True)


def neueste():
    return sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                  key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1]


def lade(datei):
    os.environ["MOTIONWATCH_HOME"] = tempfile.mkdtemp(prefix="fm_test_")
    ns = {"__name__": "mw_fm_test", "__file__": os.path.abspath(datei)}
    exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
    return ns


class Tr:
    """a person track like 410 (box in picture pixels, id, distance)"""
    def __init__(self, i, box, d):
        self.id, self.box, self.dist = i, box, d


def fake_tk():
    """a tiny tkinter: widgets remember their options and commands"""
    m = types.ModuleType("tkinter")
    made = []

    class W:
        def __init__(self, *a, **k):
            self.k = dict(k); made.append(self)

        def pack(self, *a, **k):
            return None

        def config(self, **k):
            self.k.update(k)
        configure = config

        def title(self, t):
            self.k["title"] = t

        def winfo_exists(self):
            return not self.k.get("_gone")

        def after(self, ms, fn):
            self.k["_after"] = fn

        def destroy(self):
            self.k["_gone"] = True
    for n in ("Toplevel", "Label", "Frame", "Button"):
        setattr(m, n, type(n, (W,), {}))
    m.made = made
    return m


def teil_a(datei):
    print("A) im eigenen Prozess")
    ns = lade(datei)
    g = ns
    print("1. Selbsttest des Teils")
    try:
        ok(True, "fm_selftest: " + g["fm_selftest"]())
    except AssertionError as e:
        ok(False, f"fm_selftest: {e}")
    print("2. kleine Welt")
    FmKern, world, segd = g["FmKern"], g["fm_drive_world"], g["_fm_seg_dist"]
    hair = [(0.0, 4.0), (0.0, 18.0), (6.0, 18.0), (6.0, 4.0)]       # hairpin: up, across, back down
    k, log = world(hair, 1.1, T=60)
    off = max(segd(e[2][:2], [(0.0, 0.0)] + hair) for e in log[20:])
    ok(off < 1.0, f"Haarnadel-Kurve: bleibt auf deiner Spur ({off:.2f} m daneben, quer hinüber wären 6 m)")
    for d_ in (2.0, 6.0):
        k, log = world([(0.0, 4.0), (0.0, 20.0)], 1.0, kern=FmKern(dist=d_), T=40)
        gap = math.dist(log[-1][1], log[-1][2][:2])
        ok(log[-1][5] == "wait" and abs(gap - d_) < 0.9, f"du stehst: wartet im Abstand {d_:.0f} m ({gap:.2f} m)")
    k, log = world([(0.0, 4.0), (0.0, 16.0), (0.0, 6.0)], 1.0, T=40)       # you come back towards the rover
    ok(min(e[3] for e in log) >= 0.0, "kommst du zurück: er fährt nie rückwärts")
    k, log = world([(0.0, 4.0), (0.0, 60.0)], 3.0, kern=FmKern(vmax=0.8), T=25)
    ok(max(e[3] for e in log) <= 0.8 + 1e-9 and any(x["k"] == "far" for e in log for x in e[7]),
       "Höchsttempo 0,8 m/s eingestellt: nie schneller; du läufst davon = Warnung «far»")
    ok(abs(FmKern(vmax=5.0).vmax - 1.4) < 1e-9, "fm_vmax über Schritttempo wird auf 1,4 m/s begrenzt")

    print("3. Betrieb mit nachgemachtem Rover")
    FM, CFG, MOVER = g["FM"], g["CFG"], g["MOVER"]
    drives, beeps, pushes = [], [], []
    echt_drive = g["mover_drive"]
    g["mover_drive"] = lambda v, w, who="web": (drives.append((round(v, 3), round(w, 3), who)), True)[1]
    g["sound_play"] = lambda *a, **k: (beeps.append(a[0] if a else ""), (True, ""))[1]
    g["_fm_push"] = lambda txt, **kw: pushes.append(txt)
    g["save_settings"] = lambda *a, **k: None
    g["light_set"] = lambda *a, **k: (True, "")
    MOVER.update(avail=False, test=False)
    CFG["detection_on"] = CFG["ai_enabled"] = True
    CFG["sim_on"] = False
    ok(g["fm_start"]("test") == (False, "no vehicle: no motor driver found (Settings › Mover) and no simulator"), "ohne Fahrzeug: kein Start")
    MOVER.update(avail=True, test=False)
    CFG["servo_estop"] = True
    ok(g["fm_start"]("test")[0] is False, "Not-Aus: kein Start")
    CFG["servo_estop"] = False
    CFG["armed"] = True; g["ARM"]["at"] = 0.0
    ok(g["is_armed"](), "vorher: Schutz an")
    ok(g["fm_start"]("test") == (True, ""), "Start (Web)")
    ok(not g["is_armed"](), "während «Folge mir»: Schutz pausiert (keine Alarme)")
    ok("follow" in g["kopf_claims"]() and g["kopf_owner"]() in ("manual", "follow") and g["kopf_track_blocked"](), "der Kopf gehört «follow», 410 folgt nicht der grössten Person")
    ok(g["fm_sim_state"]()["on"] and g["fm_sim_state"]()["vehicle"] == "mover", "Zustand «follow» an den Simulator")
    CFG["fm_vehicle"] = "quad"
    ok(g["fm_sim_state"]()["vehicle"] == "quad", "Fahrzeug Quad wählbar (gleiche Befehle v / w)")
    CFG["fm_vehicle"] = "mover"
    # two persons; a tap chooses the right one; the loop drives
    g["servo_pos"] = lambda: (50.0, 50.0)
    g["kopf_may"] = lambda who, sim_lock=True: True
    g["manual_active"] = lambda: False
    g["servo_blocked"] = lambda: False
    pw, ph = 640, 360
    a_, b_ = Tr(7, (100, 100, 40, 120), 5.0), Tr(9, (420, 90, 40, 130), 4.0)
    g["_fm_frame"]([a_, b_], [], pw, ph, 0.0)
    ok(len(FM["persons"]) == 2, "die Personen für die Seite (Kästchen 0..1)")
    ok(g["fm_select"](0.19, 0.45) == (True, ""), "antippen")
    g["_fm_frame"]([a_, b_], [], pw, ph, 0.0)
    ok(FM["tid"] == 7, f"angetippt = Person #7 ({FM['tid']})")
    ok(FM["others"] == 1, "die andere Person zählt als «andere Leute»")
    import time as _t
    _t.sleep(0.5)
    ok(any(d[2] == "follow" for d in drives), "die Schleife fährt (mover_drive «follow»)")
    # camera: somebody close straight ahead = obstacle; the chosen one gone = never somebody else; two possible = wait; card = you
    near = Tr(11, (305, 60, 30, 300), 0.9)
    g["_fm_frame"]([a_, near], [], pw, ph, 0.0)
    ok(FM["cam_obst"] is not None and FM["cam_obst"] < 0.7, f"Kamera: fremde Person dicht vor dem Rover = Hindernis ({FM['cam_obst']} m)")
    k_ = FmKern(); FM["tid"] = 99
    c_ = [{"id": 1, "obs": (0.0, 5.0)}, {"id": 2, "obs": (10.0, 5.0)}]
    ok(g["_fm_pick"](c_, k_, (0, 0, 0)) is None, "gewählte Person nicht im Bild: nie eine fremde nehmen")
    k_.tgt, k_.tgt_t = (0.0, 5.0), _t.time() - 1.0
    ok(g["_fm_pick"](c_, k_, (0, 0, 0)) is None, "zwei mögliche Personen: warten statt raten")
    ok(g["_fm_pick"](c_[:1], k_, (0, 0, 0)) == c_[0], "nur eine am erwarteten Ort: das bist du")
    g["MK"]["ses"] = {"card": {"size": "a4"}, "t0": 0, "last_obs": {"t": _t.time(), "cx": 0.5, "cy": 0.5, "side": 60.0, "w": 1280}}
    FM["tid"] = 99; FM["kern"].tgt = None
    g["_fm_frame"]([], [], pw, ph, 0.0)
    ok(FM["src"] == "card" and abs(FM["obs"][0]) < 0.1 and 1.0 < FM["obs"][1] < 6.0, f"Markier-Karte allein: Richtung + Abstand ({FM['obs']})")
    g["MK"]["ses"] = None
    # halt -> push + low sound
    beeps.clear(); pushes.clear()
    g["_fm_event"]({"k": "halt", "why": "obstacle"})
    ok("beeplow" in beeps and pushes == ["Obstacle ahead - stopped"], "Halt: Push + Ton")
    g["_fm_event"]({"k": "far", "why": "16"})
    ok(any("more than" in p for p in pushes), "zu weit: Push")
    g["STATE"]["battery"] = {"pct": 15, "on_battery": True}
    _t.sleep(0.4)
    ok(any("Battery low" in p for p in pushes), "Akku tief: Push")
    # stop by QR card, start by QR card, stop by turning the marker card
    ok(g["fm_qr"]({"name": "Folge"}) == (True, "") and not FM["on"], "QR-Karte «M»: Stopp")
    ok(drives and drives[-1][:2] == (0.0, 0.0), "Stopp: der Rover hält (0, 0)")
    ok(g["is_armed"](), "nach dem Stopp: Schutz wieder an")
    ok(g["fm_qr"]({"name": "Folge"}) == (True, "") and FM["on"], "QR-Karte «M»: Start")
    ok(g["fm_card_flip"]() and not FM["on"], "Markier-Karte umdrehen: Stopp (kein Teach-in-Punkt)")
    ok(not g["fm_card_flip"](), "Markier-Karte umdrehen ohne «Folge mir»: wie bisher (Punkt)")
    ok(g["QRK_CMDS"].get("M") and "M" in g["QRK_CMD_ORDER"] and g["qrk_make_param"]("M", {}) == ("", "") and "Follow me" in g["qrk_what"]({"cmd": "M", "p": ""}, "en"),
       "QR-Karten-Werkstatt kennt «🎒 Folge mir an / aus»")
    CFG["armed"] = False
    md = echt_drive
    MOVER.update(avail=True, hand_t=0.0)
    ok(md(0.5, 0.0, "follow") and md(0.3, 0.0, "web") and not md(0.5, 0.0, "follow"), "von Hand fahren (Stick) geht vor «Folge mir»")
    MOVER["hand_t"] = 0.0
    print("4. Rechte und Pi-Fenster")
    ra = g["_ra_639zzzzzzzzzzzzzzf"]
    ok(ra("family", "/api/folge", "POST", {}) is True and ra("kid", "/api/folge", "POST", {}) is False and ra("view", "/folge", "GET", {}) is False
       and ra("admin", "/api/folge", "POST", {}) is True and ra("family", "/api/other", "POST", {}) is g["ROLE_NEXT"], "Recht «head»: Familie ja, Kind / Zuschauer nein")
    tk = fake_tk()
    sys.modules["tkinter"] = tk
    try:
        app = types.SimpleNamespace(root=None, _open_page=lambda p: tk.made.append(("open", p)))
        MOVER.update(avail=True)
        g["fm_tk_open"](app)
        btns = [w for w in tk.made if not isinstance(w, tuple) and type(w).__name__ == "Button"]
        ok(len(btns) == 3 and any(str(b.k.get("text", "")).startswith("×") for b in btns), "Pi-Fenster: Start, im Browser wählen, × Schliessen")
        go = btns[0]
        go.k["command"]()
        ok(FM["on"], "Pi-Fenster: Start")
        lab = [w for w in tk.made if not isinstance(w, tuple) and type(w).__name__ == "Label"][0]
        tk.made[0].k["_after"]()
        ok("■" in go.k["text"] and lab.k["text"].startswith("🎒"), f"Pi-Fenster zeigt den Zustand ({lab.k['text']})")
        go.k["command"]()
        ok(not FM["on"], "Pi-Fenster: Stopp")
    finally:
        sys.modules.pop("tkinter", None)
    for L in ("de", "fr", "it", "rm"):
        ok(g["tr"]("Follow me", L) != "Follow me" and g["tr"]("I lost you - stopped", L) != "I lost you - stopped", f"Texte {L}")


def teil_b(datei):
    print("B) MoveEye ohne Fenster (Demo-Kamera, kein Rover)")
    sys.path.insert(0, HIER)
    import durchklicken as dk
    tmp = tempfile.mkdtemp(prefix="fm_web_")
    port = dk.freier_port()
    p, base = dk.starten(datei, tmp, port)
    try:
        pm = urllib.request.HTTPPasswordMgrWithDefaultRealm()
        pm.add_password(None, base, "admin", dk.PASSWORT)
        op = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPBasicAuthHandler(pm))

        def get(path):
            try:
                r = op.open(base + path, timeout=30)
                return r.status, r.read().decode("utf-8", "replace")
            except urllib.error.HTTPError as e:
                return e.code, e.read().decode("utf-8", "replace")

        def post(path, d):
            req = urllib.request.Request(base + path, data=json.dumps(d).encode(), headers={"Content-Type": "application/json", "Origin": base})
            try:
                r = op.open(req, timeout=30)
                return r.status, json.loads(r.read())
            except urllib.error.HTTPError as e:
                return e.code, json.loads(e.read() or b"{}")
        st, html = get("/folge")
        ok(st == 200 and "fm-go" in html and "fm-pic" in html and 'id="fm-back"' in html, f"/folge ({st})")
        st, j = get("/api/folge?lang=de")
        j = json.loads(j) if st == 200 else {}
        ok(st == 200 and j.get("ok") and j.get("on") is False and j.get("vehicle") == "mover" and j.get("set", {}).get("fm_dist") == 3.0
           and j["set"].get("fm_warn") == 15 and j["set"].get("fm_others") == "slow", f"/api/folge: Zustand, ab Werk 3 m / 15 m / langsam ({st})")
        ok(j.get("vehicle_ok") is False and "kein Fahrzeug" in (j.get("vehicle_err") or ""), "ohne Rover: «kein Fahrzeug» auf Deutsch")
        st, r = post("/api/folge", {"action": "start", "lang": "fr"})
        ok(st == 400 and r.get("ok") is False and "aucun pilote" in (r.get("error") or ""), f"Start ohne Fahrzeug: Fehler in der Sprache ({st} {r.get('error')})")
        st, r = post("/api/folge", {"action": "select", "x": 0.5, "y": 0.5})
        ok(st == 200, "antippen geht auch vor dem Start")
        st, more = get("/more")
        ok(st == 200 and 'href="/folge"' in more and more.find("mg-travel") < more.find('href="/folge"'), "Mehr › Unterwegs: «🎒 Folge mir»")
        st, hlp = get("/help")
        ok('id="folge-mir"' in hlp, "Anleitung de / en")
        for L in ("fr", "it", "rm"):
            st, x = get(f"/i18n/{L}.js?h=1")
            ok(st == 200 and "folge-mir" in x, f"Anleitung {L}")
        st, sch = get("/api/schema?lang=de")
        ok(st == 200 and "fm_dist" in sch and "fm_vehicle" in sch and "Folge mir" in sch, "Einstellungen fm_* im Schema (Mover, «Folge mir ▸»)")
    finally:
        p.terminate()
        try:
            p.wait(10)
        except Exception:
            p.kill()
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--nur-a", action="store_true")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or neueste())
    teil_a(datei)
    if not a.nur_a:
        teil_b(datei)
    print()
    if FEHLER:
        print("FEHLER (%d): %s" % (len(FEHLER), " | ".join(FEHLER)))
        sys.exit(1)
    print("Folge-mir-Test OK")


if __name__ == "__main__":
    main()
