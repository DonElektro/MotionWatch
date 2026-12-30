#!/usr/bin/env python3
"""Bilder für den Startbildschirm «Zwei Welten» (startbild_bilder.gd, Nr. sim-70) über den HP-Testweg (docs/regeln/Testen_CI.md),
eine Zeile in hp_test.txt:  python3 werkzeuge/startbild_bilder_hp.py [--nur a1,n1] [--qual high]
Nimmt den Bildschirm des Rechners (Grafikkarte), sonst Xvfb. GODOT kommt vom Workflow (dafür braucht hp_test.txt auch eine godot-Zeile).
Bilder: $TMPDIR/startbild/<name>.png -> Artefakt."""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--nur", default="")
    p.add_argument("--qual", default="high")
    p.add_argument("--fenster", default="1920x1080")
    p.add_argument("--max-s", type=int, default=900)
    a = p.parse_args()
    godot = os.environ.get("GODOT", "")
    if not os.path.isfile(godot):
        print("GODOT fehlt (hp_test.txt braucht eine Zeile «godot werkzeuge/…_test.gd»)")
        return 1
    aus = os.path.join(tempfile.gettempdir(), "startbild")
    env = dict(os.environ, HOME=os.path.join(tempfile.gettempdir(), "startbild_home"), DISPLAY=":0")
    os.makedirs(aus, exist_ok=True)
    os.makedirs(env["HOME"], exist_ok=True)
    vor = []
    try:
        ok = subprocess.run(["xset", "q"], env=env, capture_output=True, timeout=10).returncode == 0
    except (OSError, subprocess.SubprocessError):
        ok = False
    if not ok:
        print("STARTBILD Bildschirm :0 nicht erreichbar - weiter mit Xvfb (ohne Grafikkarte)")
        env.pop("DISPLAY", None)
        if not shutil.which("xvfb-run"):
            print("xvfb-run fehlt")
            return 1
        vor = ["xvfb-run", "-a", "-s", "-screen 0 %sx24" % a.fenster]
    argv = vor + [godot, "--path", ".", "--windowed", "--fixed-fps", "60", "--resolution", a.fenster, "-s",
                  os.path.join(R, "werkzeuge", "startbild_bilder.gd"), "--", "--no-update", "--no-tour", "--grafik", "normal",
                  "--qual", a.qual, "--aus", aus + os.sep] + (["--nur", a.nur] if a.nur else [])
    try:
        rc = subprocess.run(argv, cwd=os.path.join(R, "simulator3d"), env=env, timeout=a.max_s).returncode
    except subprocess.TimeoutExpired:
        print("STARTBILD Zeit um (%d s)" % a.max_s)
        rc = 1
    n = sorted(f for f in os.listdir(aus) if f.endswith(".png"))
    print("STARTBILD", len(n), "Bilder:", ", ".join(n))
    return rc if rc else (0 if n else 1)


if __name__ == "__main__":
    sys.exit(main())
