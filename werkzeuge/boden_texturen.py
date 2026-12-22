#!/usr/bin/env python3
"""Boden-Texturen (Grafik Schritt 3, 21.12.2026): CC0-Materialien von ambientCG klein machen für simulator3d/texturen/.

Aufruf:  python3 werkzeuge/boden_texturen.py ORDNER_MIT_ZIPS
         (ORDNER: die ZIP-Dateien <Asset>_1K-JPG.zip von https://ambientcg.com/get?file=<Asset>_1K-JPG.zip)
Schreibt je Material zwei Dateien:
  boden_<name>.jpg     Farbe (Albedo), ALB px, JPG-Qualität 85
  boden_<name>_nh.jpg  R, G = Normale (OpenGL, wie Godot), B = Höhe (Displacement) für das Mischen nach Höhe; NH px
Alle Quellen sind CC0 (ambientCG, https://ambientcg.com, Lizenz: https://docs.ambientcg.com/license/).
"""
import io
import sys
import zipfile
from pathlib import Path

from PIL import Image

# name -> (Asset, Albedo-Grösse, NH-Grösse)
MATS = {
    "fels": ("Rock026", 1024, 512),       # heller, gebankter Kalkfels (Wände, steile Hänge, Blöcke)
    "geroell": ("Gravel020", 1024, 512),  # graues, kantiges Geröll (Schutthalden, Ufer)
    "erde": ("Ground085", 1024, 512),     # brauner Boden mit Steinchen (Übergänge, Trittspuren, Waldboden)
    "rasen": ("Ground037", 1024, 512),    # lückiges Gras mit Erde (abgeweidete / trockene Flecken)
}
OUT = Path(__file__).resolve().parent.parent / "simulator3d" / "texturen"


def part(z: zipfile.ZipFile, asset: str, kind: str) -> Image.Image:
    for n in z.namelist():
        if n.startswith(asset) and n.endswith("_%s.jpg" % kind):
            return Image.open(io.BytesIO(z.read(n)))
    raise SystemExit("%s: %s fehlt" % (asset, kind))


def main() -> None:
    src = Path(sys.argv[1])
    for name, (asset, alb, nh) in MATS.items():
        zp = src / ("%s_1K-JPG.zip" % asset)
        with zipfile.ZipFile(zp) as z:
            c = part(z, asset, "Color").convert("RGB").resize((alb, alb), Image.LANCZOS)
            c.save(OUT / ("boden_%s.jpg" % name), quality=85, optimize=True)
            n = part(z, asset, "NormalGL").convert("RGB").resize((nh, nh), Image.LANCZOS)
            h = part(z, asset, "Displacement").convert("L").resize((nh, nh), Image.LANCZOS)
            r, g, _ = n.split()
            Image.merge("RGB", (r, g, h)).save(OUT / ("boden_%s_nh.jpg" % name), quality=90, optimize=True)
        print(name, asset, (OUT / ("boden_%s.jpg" % name)).stat().st_size, (OUT / ("boden_%s_nh.jpg" % name)).stat().st_size)


if __name__ == "__main__":
    main()
