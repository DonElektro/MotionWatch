#!/usr/bin/env python3
"""Misst am Pi, wie schnell die Bilder des Simulators ankommen (nur lesen, ändert nichts, nennt keine Adressen).
Holt /view.jpg vom Simulator so schnell es geht, wie es MoveEye beim Spielen tut (moveeye-7, Punkt 12).
  python3 pi_bild_messen.py [Ordner mit motionwatch_settings.json]"""
import json, os, sys, time, urllib.request
ordner = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/.config/motionwatch")
c = json.load(open(os.path.join(ordner, "motionwatch_settings.json"))); base = str((c.get("cfg") or c).get("sim_url") or "").rstrip("/")
if not base:
    sys.exit("Keine Adresse des Simulators in den Einstellungen")
op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
for w, q in ((960, 70), (1280, 82), (1920, 82)):
    ds, n, neu, last = [], 0, 0, b""
    t0 = time.time()
    while time.time() - t0 < 10:
        a = time.time(); b = op.open(f"{base}/view.jpg?w={w}&q={q}&fps=25&fmt=webp&dock=1&clean=1", timeout=5).read(); ds.append(time.time() - a)
        n += len(b); neu += b != last; last = b
    dt = time.time() - t0; ds.sort()
    print("%4d px: %.0f Abrufe/s, %.1f verschiedene Bilder/s, %d kB je Bild, Mitte %.0f ms, 95 %% %.0f ms" % (w, len(ds) / dt, neu / dt, n / len(ds) / 1024, ds[len(ds) // 2] * 1e3, ds[int(len(ds) * .95)] * 1e3))
