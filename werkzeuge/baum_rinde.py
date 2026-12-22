#!/usr/bin/env python3
"""Foto-Rinde für die Bäume des MoveEye Sim (Grafik «Bäume nah», 22.12.2026).

Aus vier CC0-Fotos von Poly Haven (nahtlose Rinden-Texturen) wird EIN Bild simulator3d/texturen/baum_rinde.webp gebaut:
vier Lagen 256 × 256 übereinander (0 schuppig grau, 1 Kiefernborke, 2 Furchen, 3 fein gefurcht); der Simulator macht daraus
eine Textur mit vier Lagen (scripts/baeume.gd rinde_tex, shaders/rinde.gdshader). Gibt die Zeile RINDE_REF aus (mittlere
Farbe je Lage, sRGB): der Shader färbt damit nach der Rindenfarbe der Art um.

    python3 werkzeuge/baum_rinde.py [--quellen ~/.cache/moveeye_baumfotos] [--aus simulator3d/texturen]

Quellen einmal laden (dl.polyhaven.org, CC0 1.0), mit SHA-256 geprüft. Lizenzen: simulator3d/LIZENZEN.md.
"""
import argparse
import hashlib
import os
import sys
import urllib.request

import numpy as np
from PIL import Image

BASE = "https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/"
# Lage -> (Asset, SHA-256, Sättigung behalten 0..1)
LAGEN = [
    ("bark_willow_02", "95e1380566834aab220bd8ea9a5287f3bfff46910c18017fcb46ebbbe832024f", 0.8),
    ("pine_bark", "89ddfbff0388d30caff902ba600cdf75eb1e651ca71ece6594b5a9b27abb47ab", 0.55),
    ("bark_brown_02", "920fa0bed0c9d78c1d530e99795113afd532d7db746de440f4a85d7c83ed0f1a", 0.7),
    ("bark_brown_01", "4213441aebcb72b9911f5a860e9ce74a61a8f6ce3b9c23d1f204173e7e7f6066", 0.45),
]
N = 256


def holen(ordner, name, sha):
    p = os.path.join(ordner, "%s_diff_1k.jpg" % name)
    if not os.path.exists(p):
        os.makedirs(ordner, exist_ok=True)
        urllib.request.urlretrieve("%s%s/%s_diff_1k.jpg" % (BASE, name, name), p)
    h = hashlib.sha256(open(p, "rb").read()).hexdigest()
    if sha and h != sha:
        sys.exit("SHA-256 von %s stimmt nicht: %s" % (p, h))
    return p, h


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quellen", default=os.path.expanduser("~/.cache/moveeye_baumfotos"))
    ap.add_argument("--aus", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "simulator3d", "texturen"))
    a = ap.parse_args()
    out = Image.new("RGB", (N, N * len(LAGEN)))
    refs = []
    for i, (name, sha, sat) in enumerate(LAGEN):
        p, h = holen(a.quellen, name, sha)
        if not sha:
            print('    ("%s", "%s", %s),' % (name, h, sat))
        im = np.asarray(Image.open(p).convert("RGB").resize((N, N), Image.LANCZOS)).astype(np.float32) / 255.0
        g = (im * np.array([0.2126, 0.7152, 0.0722])).sum(-1, keepdims=True)
        im = g + (im - g) * sat                                    # calmer: no orange / green blotches from far away
        m = im.mean((0, 1))
        im = np.clip(m + (im - m) * 1.1, 0, 1)
        refs.append(im.mean((0, 1)))
        out.paste(Image.fromarray((im * 255 + 0.5).astype(np.uint8)), (0, i * N))
    p = os.path.join(a.aus, "baum_rinde.webp")
    out.save(p, "WEBP", quality=86, method=6)
    if not os.path.exists(p + ".import"):
        open(p + ".import", "w").write(
            '[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[deps]\n\nsource_file="res://texturen/baum_rinde.webp"\n\n[params]\n\n'
            'compress/mode=1\ncompress/lossy_quality=0.85\nmipmaps/generate=false\ndetect_3d/compress_to=0\n')
    print("%s  %.1f KB" % (p, os.path.getsize(p) / 1024.0))
    print("const RINDE_REF := [" + ", ".join("Color(%.3f, %.3f, %.3f)" % tuple(r) for r in refs) + "]")


if __name__ == "__main__":
    main()
