#!/usr/bin/env python3
"""Vergleichsbilder und Nachweis für bergtal_stil.gd auf dem HP (docs/regeln/Testen_CI.md «HP-Testweg»), eine Zeile in hp_test.txt je Lauf:
    python3 werkzeuge/bergtal_stil_hp.py --name frei --jahr sommer,winter [--nur wiese,hospiz] [--maggie] [--moveeye] [--qual high] [--grafik hoch]
hp_test.txt braucht dazu eine «godot werkzeuge/…_test.gd»-Zeile (GODOT). Bilder: $TMPDIR/bergtal/<name>_*.png -> Artefakt."""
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
        vor = ["xvfb-run", "-a", "-s", "-screen 0 1280x720x24"]
    argv = vor + [godot, "--path", ".", "--windowed", "--resolution", "1280x720", "--disable-vsync", "-s",
                  os.path.join(R, "werkzeuge", "bergtal_stil_bilder.gd"), "--", "--no-update", "--no-tour", "--grafik", a.grafik, "--qual", a.qual,
                  "--vorlauf", a.vorlauf, "--messen", a.messen, "--wetter", a.wetter, "--aus", os.path.join(aus, a.name + "_")]
    argv += (["--nur", a.nur] if a.nur else []) + (["--jahr", a.jahr] if a.jahr else [])
    argv += (["--maggie"] if a.maggie else []) + (["--moveeye"] if a.moveeye else []) + (["--probe"] if a.probe else [])
    try:
        rc = subprocess.run(argv, cwd=os.path.join(R, "simulator3d"), env=env, timeout=a.max_s).returncode
    except subprocess.TimeoutExpired:
        print("BT Zeit um (%d s)" % a.max_s)
        rc = 1
    n = [f for f in os.listdir(aus) if f.startswith(a.name + "_") and f.endswith(".png")]
    print("BT", len(n), "Bilder:", ", ".join(sorted(n)))
    return rc if rc else (0 if n else 1)


if __name__ == "__main__":
    sys.exit(main())
