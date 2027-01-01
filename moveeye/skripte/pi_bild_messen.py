#!/usr/bin/env python3
"""Misst am Pi, wie schnell die Bilder des Simulators ankommen (nur lesen, ändert nichts, nennt keine Adressen).
Holt /view.jpg vom Simulator so schnell es geht, wie es MoveEye beim Spielen tut (moveeye-7, Punkt 12).
Fassung 2 (01.01.2027) trennt, was bremst: «Antwort» = bis das erste Byte da ist (der Simulator braucht so lange),
«Übertragen» = danach bis zum letzten Byte (Leitung). /view.jpg schickt immer das schon fertige Bild, das Umwandeln zählt also nicht mit,
es zeigt sich nur an «verschiedene Bilder/s».
  python3 pi_bild_messen.py [Ordner mit motionwatch_settings.json]"""
import json, os, sys, time, urllib.request
ordner = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/.config/motionwatch")
c = json.load(open(os.path.join(ordner, "motionwatch_settings.json"))); base = str((c.get("cfg") or c).get("sim_url") or "").rstrip("/")
if not base:
    sys.exit("Keine Adresse des Simulators in den Einstellungen")
op = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def mitte(x):
    return sorted(x)[len(x) // 2] * 1e3 if x else 0.0


def hole(pfad):
    a = time.time(); r = op.open(base + pfad, timeout=5); e = r.read(1); b = time.time(); d = e + r.read()
    return d, b - a, time.time() - b


d = json.loads(hole("/info")[0]); v = d.get("view") or {}
print("Simulator %s, meldet höchstens %s Bilder/s" % (d.get("version") or d.get("v") or "?", v.get("fps") or "? (alt, rund 6)"))
print("kleine Antwort (/info): Mitte %.0f ms" % mitte([sum(hole("/info")[1:]) for _ in range(20)]))
for w, q in ((640, 55), (960, 70), (1280, 82), (1920, 82)):
    pfad = f"/view.jpg?w={w}&q={q}&fps=25&fmt=webp&dock=1&clean=1"; ende = time.time() + 2.5
    while time.time() < ende:                                 # der Simulator stellt sich zuerst auf die neue Grösse ein
        hole(pfad); time.sleep(0.05)
    an, ue, n, neu, last = [], [], 0, 0, b""; t0 = time.time()
    while time.time() - t0 < 10:
        b, x, y = hole(pfad); an.append(x); ue.append(y); n += len(b); neu += b != last; last = b
    dt = time.time() - t0
    print("%4d px: %.1f Abrufe/s, %.1f verschiedene Bilder/s, %d kB je Bild, Antwort %.0f ms, Übertragen %.0f ms, %.1f Mbit/s"
          % (w, len(an) / dt, neu / dt, n / len(an) / 1024, mitte(an), mitte(ue), n * 8e-6 / dt))
