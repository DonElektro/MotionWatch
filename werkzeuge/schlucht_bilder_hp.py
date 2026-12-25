#!/usr/bin/env python3
"""Vergleichsbilder vorher / nachher für Kapitel 2, 4 und 5 (schlucht_bilder.gd) über den HP-Testweg, eine Zeile in hp_test.txt je Lauf:
    python3 werkzeuge/schlucht_bilder_hp.py --kapitel 2 [--nur schlucht,stufe] [--messen 4]
Bildschirm des HP oder Xvfb wie land_bilder_hp.py. hp_test.txt braucht dazu eine «godot werkzeuge/…_test.gd»-Zeile (GODOT).
Bilder: $TMPDIR/schlucht/<vorher|nachher>_k<N>_<ort>.png -> Artefakt."""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--kapitel", required=True)
    p.add_argument("--nur", default="")
    p.add_argument("--qual", default="medium")
    p.add_argument("--messen", default="4")
    p.add_argument("--vorlauf", default="8")
    p.add_argument("--ohne-vorher", action="store_true")
    p.add_argument("--teile", action="store_true", help="dazu messen, was Pflanzen, Boden und Wasser einzeln kosten")
    p.add_argument("--wer", action="store_true", help="dazu auflisten, was in der Luft hängt")
    p.add_argument("--max-s", type=int, default=900)
    a = p.parse_args()
    godot = os.environ.get("GODOT", "")
    if not os.path.isfile(godot):
        print("GODOT fehlt (hp_test.txt braucht eine Zeile «godot werkzeuge/…_test.gd»)")
        return 1
    aus = os.path.join(tempfile.gettempdir(), "schlucht")
    env = dict(os.environ, HOME=os.path.join(tempfile.gettempdir(), "schlucht_home"), DISPLAY=":0")
    os.makedirs(aus, exist_ok=True)
    os.makedirs(env["HOME"], exist_ok=True)
    vor = []
    try:
        ok = subprocess.run(["xset", "q"], env=env, capture_output=True, timeout=10).returncode == 0
    except (OSError, subprocess.SubprocessError):
        ok = False
    if not ok:
        print("SCHLUCHT Bildschirm :0 nicht erreichbar - weiter mit Xvfb (ohne Grafikkarte)")
        env.pop("DISPLAY", None)
        if not shutil.which("xvfb-run"):
            print("xvfb-run fehlt")
            return 1
        vor = ["xvfb-run", "-a", "-s", "-screen 0 1280x720x24"]
    argv = vor + [godot, "--path", ".", "--windowed", "--disable-vsync", "-s", os.path.join(R, "werkzeuge", "schlucht_bilder.gd"), "--", "--no-update",
                  "--no-tour", "--grafik", "normal", "--qual", a.qual, "--kapitel", a.kapitel, "--messen", a.messen, "--vorlauf", a.vorlauf,
                  "--aus", aus + os.sep] + (["--nur", a.nur] if a.nur else []) + (["--ohne-vorher"] if a.ohne_vorher else []) + (["--teile"] if a.teile else []) + (["--wer"] if a.wer else [])
    try:
        rc = subprocess.run(argv, cwd=os.path.join(R, "simulator3d"), env=env, timeout=a.max_s).returncode
    except subprocess.TimeoutExpired:
        print("SCHLUCHT Zeit um (%d s)" % a.max_s)
        rc = 1
    n = sorted(f for f in os.listdir(aus) if "_k" + a.kapitel + "_" in f)
    print("SCHLUCHT", len(n), "Bilder:", ", ".join(n))
    return rc if rc else (0 if n else 1)


if __name__ == "__main__":
    sys.exit(main())
