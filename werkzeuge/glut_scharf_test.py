#!/usr/bin/env python3
"""«Ist das Feuer aus?» und «Feuer überwachen» bei laufendem Schutz (MoveEye Teil 639zzzw, Besitzer 27.12.2026, haupt-42).

Der Kopf fährt für beide zur Feuerstelle. Die heisse Glut löste dort scharf einen Wärme-Alarm aus (Push und Sirene), wie es bei
«Nochmals prüfen» schon behoben war (glut_own_warm). Echte Kamera-Schleife und echter Servo-Planer, Kamera- und Wärmebild drehen mit dem
Kopf (Aufbau von nachtstart_test.py, Teil C); ausgelöst über /api/glut, den Weg der beiden Knöpfe am Handy:
  1. «Ist das Feuer aus?»: misst die Glut, kein Fehlalarm auf dem Hin- und Rückweg, Kopf wieder am alten Platz
  2. «Feuer überwachen»: dasselbe bei der Messung der Wache
  3. danach zählt ein warmer Körper vor der Kamera wieder: der Alarm kommt (als Wärme oder Person)
  4. ein Alarm während der Fahrt: der Schutz vor der eigenen Fahrt endet sofort
Mit 5.42.0 rot (1 und 2).

  python3 werkzeuge/glut_scharf_test.py [--datei webcam_bewegung_X_Y_Z.py]"""
import argparse
import json
import os
import shutil
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nachtstart_test as NT  # noqa: E402  (MoveEye with made-up pictures that turn with the head)

ok = NT.ok
CFG = {"arm_delay": 0, "thermal_source": "senxor", "thermal_alarm": True, "glut_spot": dict(NT.SPOT), "pan": 20.0, "tilt": 50.0, "detection_on": True,
       "kopf_home_point": "", "track_person": True, "siren_on": "all", "kopf_park": False, "refscan_on_arm": False, "lens_check": False, "glut_every_min": 30.0}
KOERPER = "\n        if _ns_sc().get(\"koerper\") and float(servo_pos()[0]) < 22: f[18:44, 14:24] = 33.0"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default=NT.neueste())
    a = ap.parse_args()
    alt = "_ns_sc().get(\"fire\", 15)\n        return True, f\ndef open_source"
    assert NT.SCHARF.count(alt) == 1
    scharf = NT.SCHARF.replace(alt, alt.replace("\n        return", KOERPER + "\n        return", 1))
    start = "threading.Thread(target=_ns_halten, daemon=True).start()"
    NT.WRAP = NT.WRAP.replace(start, start + scharf.replace("\\", "\\\\"))
    tmp = tempfile.mkdtemp(prefix="glut_scharf_")
    mw = NT.MoveEye(os.path.abspath(a.datei), tmp, "scharf", CFG, {"fire": 180})
    try:
        def lies(t0):
            return [z for z in (json.loads(x) for x in open(mw.scene + ".spur") if x.endswith("\n")) if z[0] >= t0]

        def bilanz(t0):
            z = lies(t0); pos = [x for x in z if x[1] == "pos"]
            return pos, sorted({x[1] + ":" + x[2] for x in z if x[1] in ("push", "sirene")}), max(x[4] for x in pos)

        def pruefen(was, t0):
            pos, alarm, warm = bilanz(t0); last = mw.api("/api/glut")["last"] or {}
            ok(all(x[3] for x in pos), was + ": der Schutz ist und bleibt an")
            ok(max(x[2] for x in pos) >= 59 and last.get("kind") == "glow" and last.get("max") == 180.0, "%s: Kopf fährt hin und misst (%s, %s °C)" % (was, last.get("kind"), last.get("max")))
            ok(abs(pos[-1][2] - 20.0) < 0.5, "%s: Kopf steht wieder am alten Platz (%.1f %%)" % (was, pos[-1][2]))
            ok(not alarm and not warm, "%s: kein Fehlalarm durch die Glut und die eigene Fahrt (%s, warme Flecken %d)" % (was, alarm, warm))

        mw.api("/api/arm", {"action": "arm"}); time.sleep(25)
        ok(not bilanz(time.time() - 5)[1], "vorher ruhig")
        print("1. «Ist das Feuer aus?»", flush=True)
        t0 = time.time(); r = mw.api("/api/glut", {"action": "check", "lang": "de"}); time.sleep(12)
        pruefen("Knopf", t0); ok(r.get("ok") and "180 °C" in r.get("msg", ""), "Antwort: %s" % r.get("msg"))
        time.sleep(8)
        print("2. «Feuer überwachen»", flush=True)
        t0 = time.time(); mw.api("/api/glut", {"action": "watch", "on": True, "lang": "de"})
        while time.time() - t0 < 60 and not ((mw.api("/api/glut")["last"] or {}).get("auto")):
            time.sleep(0.3)
        time.sleep(12); pruefen("Wache", t0)
        mw.api("/api/glut", {"action": "watch", "on": False})
        print("3. ein warmer Körper zählt danach wieder", flush=True)
        mw.bild({"fire": 180, "koerper": True}); t0 = time.time(); time.sleep(10)
        alarm = bilanz(t0)[1]; ok(alarm and set(alarm) & {"push:warm", "push:person"}, "Alarm kommt (%s)" % alarm)
        mw.bild({"fire": 180}); time.sleep(12)
        print("4. Alarm während der Fahrt", flush=True)
        mw.bild({"fire": 180, "alarm_bei": 35}); t0 = time.time(); r = mw.api("/api/glut", {"action": "check", "lang": "de"}); time.sleep(1)
        m = max(x[2] for x in lies(t0) if x[1] == "pos")
        ok(not r.get("ok") and "Alarm geht vor" in r.get("msg", "") and 35 <= m < 59, "der Kopf hält an (%.1f %%, %s)" % (m, r.get("msg")))
        mw.bild({"fire": 180, "alarm_bei": None}); time.sleep(8)      # the head stands between the two places, the embers are in the picture
        alarm = bilanz(t0)[1]; ok(alarm, "Wärme zählt sofort wieder, nicht erst nach 60 s (%s)" % alarm)
    finally:
        mw.stop(); shutil.rmtree(tmp, ignore_errors=True)
    print("ROT: %d Fehler" % len(NT.FEHLER) if NT.FEHLER else "GRÜN", flush=True)
    return 1 if NT.FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
