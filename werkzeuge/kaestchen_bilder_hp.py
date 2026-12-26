#!/usr/bin/env python3
"""Bilder zu den leeren Kästchen (kaestchen_bilder.gd) auf dem HP (docs/regeln/Testen_CI.md «HP-Testweg»), eine Zeile in hp_test.txt:
    python3 werkzeuge/kaestchen_bilder_hp.py --name neu
hp_test.txt braucht dazu eine «godot werkzeuge/…_test.gd»-Zeile (GODOT). Bilder: $TMPDIR/kaestchen/<name>_*.png -> Artefakt.
Zwei Durchgänge: der erste («kalt») füllt nur den Shader-Speicher, der zweite zählt. --max-s gilt je Durchgang."""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--name", default="bild")
    p.add_argument("--alt", default="", help="Ordner mit alten Skripten (*.gd): liegen nur für diesen Lauf in simulator3d/scripts")
    p.add_argument("--nur-kinder", action="store_true")
    p.add_argument("--max-s", type=int, default=900)
    a = p.parse_args()
    godot = os.environ.get("GODOT", "")
    if not os.path.isfile(godot):
        print("GODOT fehlt (hp_test.txt braucht eine Zeile «godot werkzeuge/…_test.gd»)")
        return 1
    aus = os.path.join(tempfile.gettempdir(), "kaestchen")
    env = dict(os.environ, HOME=os.path.join(tempfile.gettempdir(), "kaestchen_home"), DISPLAY=":0")
    os.makedirs(aus, exist_ok=True)
    os.makedirs(env["HOME"], exist_ok=True)
    vor = []
    try:
        ok = subprocess.run(["xset", "q"], env=env, capture_output=True, timeout=10).returncode == 0
    except (OSError, subprocess.SubprocessError):
        ok = False
    if not ok:
        print("Bildschirm :0 nicht erreichbar - weiter mit Xvfb (ohne Grafikkarte)")
        env.pop("DISPLAY", None)
        if not shutil.which("xvfb-run"):
            print("xvfb-run fehlt")
            return 1
        vor = ["xvfb-run", "-a", "-s", "-screen 0 1280x720x24"]
    skripte, neu = os.path.join(R, "simulator3d", "scripts"), {}
    for f in sorted(os.listdir(os.path.join(R, a.alt))) if a.alt else []:
        if f.endswith(".gd"):
            with open(os.path.join(skripte, f), "rb") as h:
                neu[f] = h.read()
            shutil.copyfile(os.path.join(R, a.alt, f), os.path.join(skripte, f))
    try:
        return laeufe(a, godot, aus, env, vor)
    finally:
        for f, inhalt in neu.items():
            with open(os.path.join(skripte, f), "wb") as h:
                h.write(inhalt)


def laeufe(a, godot, aus, env, vor):
    rc = 1
    for was in ("kalt_", ""):
        print("DURCHGANG", was or "zählt", flush=True)
        argv = vor + [godot, "--path", ".", "--windowed", "--resolution", "1280x720", "-s",
                      os.path.join(R, "werkzeuge", "kaestchen_bilder.gd"), "--", "--no-update", "--no-tour",
                      "--aus", os.path.join(aus, a.name + "_" + was)] + (["--nur-kinder"] if a.nur_kinder else [])
        try:
            rc = subprocess.run(argv, cwd=os.path.join(R, "simulator3d"), env=env, timeout=a.max_s).returncode
        except subprocess.TimeoutExpired:
            print("Zeit um (%d s)" % a.max_s)
            rc = 1
    n = sorted(f for f in os.listdir(aus) if f.startswith(a.name + "_") and "_kalt_" not in f and f.endswith(".png"))
    print(len(n), "Bilder:", ", ".join(n))
    return rc if rc else (0 if len(n) >= (4 if a.nur_kinder else 20) else 1)


if __name__ == "__main__":
    sys.exit(main())
