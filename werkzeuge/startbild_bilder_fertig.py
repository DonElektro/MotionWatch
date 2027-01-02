#!/usr/bin/env python3
"""Die zwei Aufnahmen von startbild_bilder.gd fertig machen (Nr. sim-70): Schatten etwas heller, die Nacht blau statt schwarz, als WebP
nach simulator3d/texturen/. Sonst wird nichts verändert oder dazugemalt.
    python3 werkzeuge/startbild_bilder_fertig.py abend.png nacht.png"""
import os
import sys

import numpy as np
from PIL import Image

Z = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "simulator3d", "texturen")


def lade(p):
    return np.asarray(Image.open(p).convert("RGB")).astype(np.float32) / 255.0


def schreibe(a, name):
    p = os.path.join(Z, name)
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(p, quality=88, method=6)
    print(p, os.path.getsize(p) // 1024, "KB")


def main():
    a = lade(sys.argv[1])
    schreibe(np.power(a, 0.80) * np.array([1.06, 1.0, 0.98], np.float32), "start_abenteuer.webp")
    n = lade(sys.argv[2])
    hell = n.max(axis=2, keepdims=True)
    y = np.linspace(0, 1, n.shape[0], dtype=np.float32)[:, None, None]
    blau = np.array([0.035, 0.075, 0.19], np.float32) * (1 - y) + np.array([0.05, 0.13, 0.26], np.float32) * y
    schreibe(np.power(n, 0.82) * np.array([0.92, 1.0, 1.16], np.float32) + blau * np.clip(1 - hell * 2.0, 0, 1), "start_technik.webp")


if __name__ == "__main__":
    main()
