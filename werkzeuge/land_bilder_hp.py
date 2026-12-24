#!/usr/bin/env python3
"""Landschaftsbilder (kit_land_bilder.gd) über den HP-Testweg (docs/regeln/Testen_CI.md «HP-Testweg»), eine Zeile in hp_test.txt je Lauf:
    python3 werkzeuge/land_bilder_hp.py --kapitel 6 --name vorher [--nur wiese,urwald] [--qual medium] [--grafik normal]
Nimmt den Bildschirm des HP (Grafikkarte), wenn er für die Tests freigegeben ist (HP_FASSUNG 5, test_runner/ANLEITUNG.md), sonst Xvfb
(ohne Grafikkarte: Bilder ja, Bildrate nicht aussagekräftig). GODOT kommt vom Workflow (hp_test.txt braucht dafür auch eine godot-Zeile).
Bilder: $TMPDIR/land/<name>_k<N>_<ort>.png -> Artefakt."""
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
    p.add_argument("--name", default="bild")
    p.add_argument("--nur", default="")
    p.add_argument("--qual", default="medium")
    p.add_argument("--grafik", default="normal")
    p.add_argument("--messen", default="4")
    p.add_argument("--vorlauf", default="12")
    p.add_argument("--trocken", action="store_true")
    p.add_argument("--farnprobe", action="store_true")
    p.add_argument("--vergleich", default="", help="Bildrate im gleichen Lauf hin und zurück, z. B. alt,neu,neu30 (kit_land_bilder.gd _vergleich)")
    p.add_argument("--fenster", default="1280x720", help="844x390 = Handy quer, 390x844 = Handy hoch")
    p.add_argument("--anzeige", choices=["bildschirm", "xvfb"], default="bildschirm")
    p.add_argument("--max-s", type=int, default=600)
    a = p.parse_args()
    godot = os.environ.get("GODOT", "")
    if not os.path.isfile(godot):
        print("GODOT fehlt (hp_test.txt braucht eine Zeile «godot werkzeuge/…_test.gd»)")
        return 1
    aus = os.path.join(tempfile.gettempdir(), "land")
    env = dict(os.environ, HOME=os.path.join(tempfile.gettempdir(), "land_home"))
    os.makedirs(aus, exist_ok=True)
    os.makedirs(env["HOME"], exist_ok=True)
    vor, anzeige = [], a.anzeige
    if anzeige == "bildschirm":
        env["DISPLAY"] = ":0"
        try:
            ok = subprocess.run(["xset", "q"], env=env, capture_output=True, timeout=10).returncode == 0
        except (OSError, subprocess.SubprocessError):
            ok = False
        if not ok:
            print("LAND Bildschirm :0 nicht erreichbar - weiter mit Xvfb (ohne Grafikkarte)")
            anzeige = "xvfb"
    if anzeige == "xvfb":
        env.pop("DISPLAY", None)
        if not shutil.which("xvfb-run"):
            print("xvfb-run fehlt")
            return 1
        vor = ["xvfb-run", "-a", "-s", "-screen 0 1280x720x24"]
    argv = vor + [godot, "--path", ".", "--windowed", "--resolution", a.fenster, "--disable-vsync", "-s", os.path.join(R, "werkzeuge", "kit_land_bilder.gd"), "--", "--no-update",
                  "--no-tour", "--grafik", a.grafik, "--qual", a.qual, "--kapitel", a.kapitel, "--messen", a.messen, "--vorlauf", a.vorlauf,
                  "--aus", os.path.join(aus, a.name + "_")] + (["--nur", a.nur] if a.nur else []) + (["--trocken"] if a.trocken else []) + (["--farnprobe"] if a.farnprobe else []) + (["--vergleich", a.vergleich] if a.vergleich else [])
    print("LAND anzeige", anzeige, "name", a.name, flush=True)
    try:
        rc = subprocess.run(argv, cwd=os.path.join(R, "simulator3d"), env=env, timeout=a.max_s).returncode
    except subprocess.TimeoutExpired:
        print("LAND Zeit um (%d s)" % a.max_s)
        rc = 1
    n = [f for f in os.listdir(aus) if f.startswith(a.name + "_k" + a.kapitel + "_") and f.endswith(".png")]
    print("LAND", len(n), "Bilder:", ", ".join(sorted(n)))
    return rc if rc else (0 if n else 1)


if __name__ == "__main__":
    sys.exit(main())
