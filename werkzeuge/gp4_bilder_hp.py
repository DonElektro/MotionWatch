#!/usr/bin/env python3
"""Bilder Hospiz (Filme, Wege, zu Fuss auf dem Handy) auf dem HP (HP-Testweg). Eine Zeile in hp_test.txt je Lauf:
    python3 werkzeuge/gp4_bilder_hp.py --name gp4 --max-s 1800
hp_test.txt braucht dazu eine «godot werkzeuge/…_test.gd»-Zeile (GODOT). Bilder: $TMPDIR/bergtal/<name>_*.png -> Artefakt.
Zwei Durchgänge (Besitzer 25.12.2026, 16:12): Jeder HP-Lauf beginnt mit leerem Shader-Speicher. Der erste Durchgang («kalt») füllt ihn
nur, seine Zeiten und sein Ergebnis stehen im Bericht; der zweite zählt. Grenze nach dem Drehen: 20 s (gp4_bilder.gd). --max-s gilt je Durchgang."""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def durchgang(argv, env, max_s):
    """ein Durchgang, Ausgabe laufend -> (Exit-Code, Zeiten nach dem Drehen in ms, Zeile «BILDER FERTIG …»)"""
    p = subprocess.Popen(argv, cwd=os.path.join(R, "simulator3d"), env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         text=True, errors="replace")
    um = []
    uhr = threading.Timer(max_s, lambda: (um.append(1), p.kill()))
    uhr.start()
    zeiten, ende = [], "ohne «BILDER FERTIG» beendet"
    for z in p.stdout:
        print(z, end="", flush=True)
        m = re.match(r"GEDREHT .* wieder da nach \d+ Bildern, (\d+) ms", z)
        if m:
            zeiten.append(int(m.group(1)))
        elif z.startswith("BILDER FERTIG"):
            ende = z.strip()
    rc = p.wait()
    uhr.cancel()
    if um:
        print("BT Zeit um (%d s)" % max_s)
        rc = 1
    return rc, zeiten, ende


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--name", default="bild")
    for k, d in (("nur", ""), ("jahr", ""), ("qual", "medium"), ("grafik", "normal"), ("vorlauf", "6"), ("messen", "3"), ("wetter", "clear")):
        p.add_argument("--" + k, default=d)
    p.add_argument("--maggie", action="store_true")
    p.add_argument("--moveeye", action="store_true")
    p.add_argument("--probe", action="store_true")
    p.add_argument("--max-s", type=int, default=900)
    a = p.parse_args()
    godot = os.environ.get("GODOT", "")
    if not os.path.isfile(godot):
        print("GODOT fehlt (hp_test.txt braucht eine Zeile «godot werkzeuge/…_test.gd»)")
        return 1
    aus = os.path.join(tempfile.gettempdir(), "bergtal")
    env = dict(os.environ, HOME=os.path.join(tempfile.gettempdir(), "bergtal_home"), DISPLAY=":0")
    os.makedirs(aus, exist_ok=True)      # (one HOME for all lines of a run: a new one compiles every shader again, 5 min)
    os.makedirs(env["HOME"], exist_ok=True)
    vor = []
    try:
        ok = subprocess.run(["xset", "q"], env=env, capture_output=True, timeout=10).returncode == 0
    except (OSError, subprocess.SubprocessError):
        ok = False
    if not ok:
        print("BT Bildschirm :0 nicht erreichbar - weiter mit Xvfb (ohne Grafikkarte, Bildrate nicht aussagekräftig)")
        env.pop("DISPLAY", None)
        if not shutil.which("xvfb-run"):
            print("xvfb-run fehlt")
            return 1
        vor = ["xvfb-run", "-a", "-s", "-screen 0 1400x1000x24"]
    argv = vor + [godot, "--path", ".", "--windowed", "--resolution", "1280x720", "--disable-vsync", "-s",
                  os.path.join(R, "werkzeuge", "gp4_bilder.gd"), "--", "--no-update", "--no-tour", "--grafik", a.grafik, "--qual", a.qual,
                  "--vorlauf", a.vorlauf, "--messen", a.messen, "--wetter", a.wetter, "--aus", os.path.join(aus, a.name + "_")]
    argv += (["--nur", a.nur] if a.nur else []) + (["--jahr", a.jahr] if a.jahr else [])
    argv += (["--maggie"] if a.maggie else []) + (["--moveeye"] if a.moveeye else []) + (["--probe"] if a.probe else [])
    aus_i = argv.index("--aus") + 1
    bericht = []
    for was in ("kalt", "zählt"):
        name = a.name + ("_kalt_" if was == "kalt" else "_")
        argv[aus_i] = os.path.join(aus, name)
        print("BT Durchgang «%s»" % was, flush=True)
        rc, zeiten, ende = durchgang(argv, env, a.max_s)
        bericht.append("BT %s: Exit %d, längstes Drehen %.1f s, alle (s): %s | %s" % (
            "1. Durchgang (kalt, füllt den Shader-Speicher, zählt nicht)" if was == "kalt" else "2. Durchgang (zählt)",
            rc, max(zeiten or [0]) / 1000.0, " ".join("%.1f" % (x / 1000.0) for x in zeiten), ende))
    print("\n".join(bericht))
    n = [f for f in os.listdir(aus) if f.startswith(a.name + "_") and not f.startswith(a.name + "_kalt_") and f.endswith(".png")]
    print("BT", len(n), "Bilder:", ", ".join(sorted(n)))
    return rc if rc else (0 if n else 1)


if __name__ == "__main__":
    sys.exit(main())
