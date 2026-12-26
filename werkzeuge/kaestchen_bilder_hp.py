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
    p.add_argument("--projekt", default="simulator3d", help="Ordner des Simulators (relativ zum Stand)")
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
    rc = 1
    for was in ("kalt_", ""):
        print("DURCHGANG", was or "zählt", flush=True)
        argv = vor + [godot, "--path", ".", "--windowed", "--resolution", "1280x720", "-s",
                      os.path.join(R, "werkzeuge", "kaestchen_bilder.gd"), "--", "--no-update", "--no-tour",
                      "--aus", os.path.join(aus, a.name + "_" + was)]
        try:
            rc = subprocess.run(argv, cwd=os.path.join(R, a.projekt), env=env, timeout=a.max_s).returncode
        except subprocess.TimeoutExpired:
            print("Zeit um (%d s)" % a.max_s)
            rc = 1
    n = sorted(f for f in os.listdir(aus) if f.startswith(a.name + "_") and "_kalt_" not in f and f.endswith(".png"))
    print(len(n), "Bilder:", ", ".join(n))
    return rc if rc else (0 if len(n) >= 16 else 1)


if __name__ == "__main__":
    sys.exit(main())
