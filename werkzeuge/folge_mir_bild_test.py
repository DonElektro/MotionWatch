#!/usr/bin/env python3
"""Test «🎒 Folge mir» – die GANZE Kette mit Bild (Prüfung 22.12.2026: «das Kamerabild, die Personen-Erkennung, die Wahl der Person
und ‹Kamera vorne› sind nirgends in einer Fahrt geprüft»).

Startet den 3D-Simulator MIT Bild (Xvfb, klein) und MoveEye als eigenes Programm (--headless, Simulation an, Kamera = Bild des
Simulators). Dann:
  1. im Simulator: Mover an, die eigene Figur stellt sich ~5 m vor den Rover und geht langsam los
  2. MoveEye muss die Person SELBST im Kamerabild finden (/api/folge «persons» – nichts wird von Hand gesetzt, keine Position
     aus dem Simulator), der Test tippt wie ein Mensch auf das Kästchen (POST select) und drückt Start
  3. die Figur geht einen Weg mit einer Kurve; geprüft wird mit der Wahrheit des Simulators (nur zum MESSEN): der Rover ist ihr
     nachgefahren (mindestens --strecke m), hat den Abstand gehalten (nie näher als 1,5 m, am Schluss 2–6 m), blieb bei ihrer Spur,
     MoveEye meldet «camera» als Quelle und ist nie über Schritttempo gefahren
  4. Not-Aus über die echte Adresse /api/servo (estop, dann release) -> beendet, der Rover steht, kein Anfahren

Ehrlich statt weich: Der Test braucht ein KI-Modell (ohne Modell schaltet MoveEye die Personen-Erkennung aus, dann startet «Folge
mir» nicht) und einen Rechner, der dem Simulator und MoveEye zusammen mindestens ~3 Bilder/s gibt (ohne Bild hält «Folge mir»
nach 1 s an – Prüfung G1). Fehlt eines davon, endet er mit «NICHT GEPRÜFT» und Exit-Code 3 (nie grün, nie leise übersprungen).

  python3 werkzeuge/folge_mir_bild_test.py --godot /pfad/Godot_v4.3 [--ki-ordner ORDNER] [--datei X.py] [--szene stellplatz]
"""
import argparse
import glob
import json
import math
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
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


def freier_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def http(url, data=None, timeout=10.0):
    body = json.dumps(data).encode() if data is not None else None
    hd = {"Content-Type": "application/json", "Origin": url.split("/api")[0].split("/control")[0]} if body else {}
    try:
        with OP.open(urllib.request.Request(url, data=body, headers=hd), timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as e:
        try:
            return json.loads(e.read() or b"{}")
        except ValueError:
            return {"ok": False, "error": "HTTP %d" % e.code}


def nicht_geprueft(warum, procs):
    print("\nNICHT GEPRÜFT: " + warum, flush=True)
    print("Die Kette mit Bild (Kamera → Erkennung → Wahl der Person → Fahren) ist damit auf diesem Rechner UNGEPRÜFT.", flush=True)
    aus(procs)
    sys.exit(3)


def aus(procs):
    for p in reversed(procs):
        try:
            os.killpg(p.pid, signal.SIGTERM)
        except Exception:
            pass
    time.sleep(1.0)
    for p in procs:
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except Exception:
            pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--godot", default=os.environ.get("GODOT_BIN") or os.environ.get("GODOT", ""))
    ap.add_argument("--datei", default="")
    ap.add_argument("--ki-ordner", default="", help="Ordner mit dem KI-Modell (frozen_inference_graph.pb + .pbtxt), wie pruefstand.py")
    ap.add_argument("--szene", default="stellplatz")
    ap.add_argument("--start-zeit", type=int, default=300)
    ap.add_argument("--strecke", type=float, default=8.0, help="so weit muss der Rover mindestens nachfahren (m)")
    a = ap.parse_args()
    if not a.godot or not os.path.exists(a.godot):
        sys.exit("Godot fehlt: --godot /pfad/Godot_v4.3-stable_linux.x86_64")
    mw = os.path.abspath(a.datei or neueste())
    tmp = tempfile.mkdtemp(prefix="fm_bild_")
    procs = []
    env = dict(os.environ, NO_PROXY="127.0.0.1,localhost", no_proxy="127.0.0.1,localhost")

    def start(cmd, e, log):
        p = subprocess.Popen(cmd, env=e, stdout=open(os.path.join(tmp, log), "w"), stderr=subprocess.STDOUT, start_new_session=True)
        procs.append(p)
        return p
    try:
        if not env.get("DISPLAY"):
            if not shutil.which("Xvfb"):
                sys.exit("Kein Bildschirm und kein Xvfb")
            disp = ":%d" % (70 + os.getpid() % 20)
            start(["Xvfb", disp, "-screen", "0", "960x540x24"], env, "xvfb.log")
            env["DISPLAY"] = disp
            time.sleep(2)
        sp, wp = freier_port(), freier_port()
        sim, web = "http://127.0.0.1:%d" % sp, "http://127.0.0.1:%d" % wp
        senv = dict(env, HOME=os.path.join(tmp, "home"))
        os.makedirs(senv["HOME"])
        start([a.godot, "--path", os.path.join(REPO, "simulator3d"), "--", "--no-update", "--no-tour", "--stream", "--solo", "--scene", a.szene,
               "--hour", "12", "--port", str(sp), "--quality", "simple"], senv, "simulator.log")
        cfg = os.path.join(tmp, "mw")
        os.makedirs(cfg)
        st = {"sim_on": True, "source": "sim:0", "sim_url": sim, "sim_auto": False, "sim_autostart": False, "sim_autostart_v2": False,
              "sim_autoupd": False, "update_url": "", "lang": "de", "desktop_notice": False, "setup_done": True, "armed": False,
              "detection_on": True, "ai_enabled": True, "mover_mode": "auto", "thermal_on": False, "fm_dist": 3.0, "fm_vehicle": "mover",
              "fm_night": False, "fm_card": False, "tours_auto": False, "news_popup": False}
        json.dump({"cfg": st}, open(os.path.join(cfg, "motionwatch_settings.json"), "w"))
        if a.ki_ordner:
            os.makedirs(os.path.join(cfg, "models"), exist_ok=True)
            for fn in os.listdir(a.ki_ordner):
                shutil.copy(os.path.join(a.ki_ordner, fn), os.path.join(cfg, "models", fn))
        start([sys.executable, mw, "--headless", "--port", str(wp), "--bind", "127.0.0.1", "--config", cfg],
              dict(env, MOTIONWATCH_HOME=os.path.join(tmp, "mwhome")), "moveeye.log")
        print("1. Simulator (mit Bild) und MoveEye starten – Protokolle in", tmp, flush=True)
        t_end, s = time.time() + a.start_zeit, {}
        while time.time() < t_end:
            try:
                s = http(web + "/api/state", timeout=4).get("state") or {}
                c = http(sim + "/control", {"action": "get"}, timeout=4)
                if str(s.get("source_status", "")).startswith("connected") and float(s.get("fps") or 0) > 0 and "nicht verbunden" not in str(c.get("status", "")):
                    break
            except Exception:
                pass
            if any(p.poll() is not None for p in procs):
                break
            time.sleep(2)
        else:
            nicht_geprueft("Simulator und MoveEye kamen in %d s nicht zusammen (Quelle «%s», %s Bilder/s) – Rechner zu langsam oder kein Bild."
                           % (a.start_zeit, s.get("source_status"), s.get("fps")), procs)
        if any(p.poll() is not None for p in procs):
            nicht_geprueft("ein Programm hat sich beendet (siehe Protokolle in %s)" % tmp, procs)
        ok(True, "verbunden: Quelle «%s», %s Bilder/s, KI «%s»" % (s.get("source_status"), s.get("fps"), s.get("ai_status")))
        time.sleep(8)
        s = http(web + "/api/state", timeout=6).get("state") or {}
        ki = str(s.get("ai_status") or "")
        fj = http(web + "/api/folge?lang=de")
        if "no model" in ki or "load error" in ki or ki in ("", "off"):
            nicht_geprueft("MoveEye hat hier kein KI-Modell (KI «%s») – ohne Personen-Erkennung startet «Folge mir» nicht. "
                           "Mit --ki-ordner auf einem Rechner mit dem Modell laufen lassen (HP-Testweg)." % ki, procs)
        fps = float(s.get("fps") or 0)
        if fps < 3.0:
            nicht_geprueft("nur %.1f Bilder/s – unter ~3 Bilder/s erkennt MoveEye kaum etwas, und ohne Bild für 1 s hält «Folge mir» an." % fps, procs)
        print("2. Mover an, die Figur stellt sich vor den Rover; MoveEye findet sie selbst im Bild", flush=True)
        http(sim + "/control", {"action": "set", "id": "mover_on", "value": True})
        time.sleep(2)
        r = http(sim + "/control", {"action": "folge_test", "do": "gehe", "pts": [[0.3, 5.0], [-0.3, 5.0], [0.3, 5.0], [-0.3, 5.0], [0.0, 5.0]], "v": 0.4})
        ok(r.get("ok"), "die Figur steht ~5 m vor dem Rover und bewegt sich (%s)" % r.get("error", ""))
        fj, t0 = {}, time.time()
        while time.time() - t0 < 60:
            http(sim + "/control", {"action": "folge_test", "do": "wahr"})        # (moves the figure along its walk)
            fj = http(web + "/api/folge?lang=de")
            if fj.get("persons"):
                break
            time.sleep(0.3)
        ok(bool(fj.get("persons")), "MoveEye sieht selbst eine Person im Kamerabild (%s)" % fj.get("persons"))
        if not fj.get("persons"):
            raise SystemExit
        b = min(fj["persons"], key=lambda p_: abs(p_["d"] - 5.0))["box"]
        ok(abs(min(fj["persons"], key=lambda p_: abs(p_["d"] - 5.0))["d"] - 5.0) < 2.5, "geschätzter Abstand passt zu den wahren ~5 m (%s)" % [p_["d"] for p_ in fj["persons"]])
        r = http(web + "/api/folge", {"action": "select", "x": b[0] + b[2] / 2, "y": b[1] + b[3] / 2})
        ok(r.get("ok"), "antippen (Mitte des Kästchens)")
        r = http(web + "/api/folge", {"action": "start", "lang": "de"})
        if not r.get("ok") and r.get("wake"):
            time.sleep(4)
            r = http(web + "/api/folge", {"action": "start", "lang": "de"})
        ok(r.get("ok") and r.get("on"), "Start über die echte Adresse /api/folge (%s)" % r.get("error", ""))
        print("3. die Figur geht einen Weg mit Kurve – der Rover folgt mit dem, was MoveEye im Bild sieht", flush=True)
        weg = [[0.0, 5.0], [0.0, 5.0 + a.strecke + 4.0], [6.0, 5.0 + a.strecke + 4.0]]
        http(sim + "/control", {"action": "folge_test", "do": "gehe", "pts": weg, "v": 0.9})
        log, t0, w = [], time.time(), {}
        while time.time() - t0 < 150:
            w = http(sim + "/control", {"action": "folge_test", "do": "wahr"})
            fj = http(web + "/api/folge?lang=de")
            if w.get("rel") and w.get("pose"):
                log.append({"t": time.time(), "odo": float(w["pose"].get("odo") or 0), "rel": w["rel"][1], "you": tuple(w["you"]),
                            "rov": (w["pose"]["x"], w["pose"]["y"]), "st": fj.get("state"), "why": fj.get("why"), "src": fj.get("src"), "v": fj.get("v") or 0})
            if w.get("walk_done") and fj.get("state") == "wait":
                break
            time.sleep(0.2)
        if not log:
            ok(False, "keine Messwerte")
            raise SystemExit
        gefahren = log[-1]["odo"] - log[0]["odo"]
        print("  Zustände:", sorted({(e["st"], e["why"]) for e in log}), "· gefahren %.1f m · Abstand %.1f … %.1f m" % (gefahren, min(e["rel"] for e in log), max(e["rel"] for e in log)), flush=True)
        ok(gefahren >= a.strecke, "der Rover ist der Person nachgefahren (%.1f m, verlangt %.0f m)" % (gefahren, a.strecke))
        ok(any(e["st"] == "follow" and e["src"] == "camera" for e in log), "MoveEye folgt mit der Kamera als Quelle («camera»)")
        ok(min(e["rel"] for e in log) >= 1.5, "nie näher als 1,5 m an der Person (%.2f m)" % min(e["rel"] for e in log))
        ok(w.get("walk_done") and log[-1]["st"] == "wait" and 2.0 <= log[-1]["rel"] <= 6.0, "am Ziel: wartet im Abstand (%s, %.1f m)" % (log[-1]["st"], log[-1]["rel"]))
        spur = [e["you"] for e in log]

        def daneben(q):
            return min(math.dist(q, y_) for y_ in spur)
        ok(max(daneben(e["rov"]) for e in log[len(log) // 4:]) < 2.5, "bleibt bei der Spur der Person (höchstens %.1f m daneben)" % max(daneben(e["rov"]) for e in log[len(log) // 4:]))
        ok(max(float(e["v"]) for e in log) <= 1.4 + 1e-6, "nie über Schritttempo")
        vm = max(((b_["odo"] - a_["odo"]) / (b_["t"] - a_["t"]) for a_, b_ in zip(log, log[10:]) if b_["t"] - a_["t"] > 1.0), default=0.0)
        ok(vm <= 1.55, "gemessen im Simulator: nie über Schritttempo (%.2f m/s)" % vm)
        print("4. Not-Aus", flush=True)
        http(sim + "/control", {"action": "folge_test", "do": "gehe", "pts": [list(spur[-1]), [spur[-1][0] + 10.0, spur[-1][1]]], "v": 0.9})
        t0 = time.time()
        while time.time() - t0 < 30 and http(web + "/api/folge").get("state") != "follow":
            http(sim + "/control", {"action": "folge_test", "do": "wahr"})
            time.sleep(0.3)
        r = http(web + "/api/servo", {"op": "estop"})
        time.sleep(2.5)
        o1 = float((http(sim + "/control", {"action": "folge_test", "do": "wahr"}).get("pose") or {}).get("odo") or 0)
        fj = http(web + "/api/folge?lang=de")
        ok(fj.get("on") is False, "Not-Aus: «Folge mir» ganz beendet (%s)" % r)
        http(web + "/api/servo", {"op": "release"})
        time.sleep(3.0)
        o2 = float((http(sim + "/control", {"action": "folge_test", "do": "wahr"}).get("pose") or {}).get("odo") or 0)
        ok(http(web + "/api/folge").get("on") is False and abs(o2 - o1) < 0.05, "nach dem Freigeben: nichts fährt (%.2f m)" % (o2 - o1))
    except SystemExit as e:
        if e.code not in (None, 0):
            raise
    finally:
        aus(procs)
    print()
    if FEHLER:
        print("FEHLER (%d): %s" % (len(FEHLER), " | ".join(FEHLER)))
        print("Protokolle:", tmp)
        sys.exit(1)
    shutil.rmtree(tmp, ignore_errors=True)
    print("Folge-mir-Bild-Test OK")


if __name__ == "__main__":
    main()
