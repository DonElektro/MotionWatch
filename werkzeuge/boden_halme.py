#!/usr/bin/env python3
"""Grafik Schritt 4 «Streuobjekte», Nahfeld: die Halm-Textur der Grasbüschel (simulator3d/texturen/boden_halme.png).

Selbst gezeichnet (kein fremdes Bild, keine Lizenz nötig): ein Streifen mit rund 100 Grashalmen und ein paar Rispen auf
durchsichtigem Grund, 512 x 256. Die Farbe ist nur Helligkeit und ein wenig Gelb/Grün-Stich je Halm (Mittel etwa 0,75) -
die Farbe der Wiese kommt im Shader dazu (halme_nah.gdshader). Immer gleiches Bild (fester Zufall).

    python3 werkzeuge/boden_halme.py            # schreibt simulator3d/texturen/boden_halme.png
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter

W, H, S = 512, 256, 4          # S = Überabtastung


def main():
    rnd = random.Random(20261222)
    big = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    blades = []
    for i in range(64):
        x = rnd.uniform(0.04, 0.96) * W
        h = rnd.uniform(0.35, 0.97) * H * (1.0 - 0.35 * abs(x / W - 0.5) * 2.0 * rnd.random())
        blades.append((h, x, False))
    for i in range(44):                                  # kurze Halme unten: das Büschel ist am Fuss dicht
        blades.append((rnd.uniform(0.12, 0.42) * H, rnd.uniform(0.03, 0.97) * W, False))
    for i in range(7):                                   # Rispen: dünne, hohe Stängel mit hellem Kopf
        blades.append((rnd.uniform(0.8, 0.99) * H, rnd.uniform(0.1, 0.9) * W, True))
    blades.sort()                                        # die kurzen zuerst (die langen liegen davor)
    for h, x, stalk in blades:
        lean = rnd.uniform(-0.38, 0.38) * h
        curve = rnd.uniform(0.6, 2.2)
        w0 = rnd.uniform(1.6, 3.4) if not stalk else 1.0
        v = rnd.uniform(0.55, 0.95)
        yel = rnd.uniform(-0.06, 0.12)
        col = (int(255 * min(1.0, v + yel)), int(255 * min(1.0, v + 0.04)), int(255 * max(0.0, v - 0.1 - yel)))
        n = 18
        left, right = [], []
        for k in range(n + 1):
            t = k / n
            px = x + lean * t ** curve
            py = H - h * t
            w = w0 * (1.0 - t) ** 0.7 + 0.25 if not stalk else 0.7
            left.append(((px - w) * S, py * S))
            right.append(((px + w) * S, py * S))
        d.polygon(left + right[::-1], fill=col + (255,))
        if not stalk:                                    # Mittelrippe: eine Spur dunkler
            mid = [((a[0] + b[0]) / 2, a[1]) for a, b in zip(left, right)]
            d.line(mid, fill=tuple(int(c * 0.82) for c in col) + (255,), width=max(1, S // 2))
        else:                                            # Rispe: Körner am Kopf
            tx, ty = x + lean, H - h
            for g in range(9):
                gy = ty + g * 3.2
                gx = x + lean * ((H - gy) / h) ** curve + rnd.uniform(-2.2, 2.2)
                d.ellipse([(gx - 1.5) * S, (gy - 2.4) * S, (gx + 1.5) * S, (gy + 2.4) * S], fill=(236, 222, 160, 255))
    img = big.resize((W, H), Image.LANCZOS)
    # die durchsichtigen Bildpunkte bekommen die Farbe der Halme daneben (sonst dunkle Säume beim Verkleinern)
    rgb = img.convert("RGB")
    a = img.getchannel("A")
    fill = Image.new("RGB", (W, H), (150, 160, 110))
    blur = Image.composite(rgb, fill, a)
    for r in (2, 4, 8):
        b2 = blur.filter(ImageFilter.GaussianBlur(r))
        blur = Image.composite(blur, b2, a.point(lambda p: 255 if p > 8 else 0))
    out = blur.convert("RGBA")
    out.putalpha(a)
    ziel = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "simulator3d", "texturen", "boden_halme.png")
    if len(sys.argv) > 1:
        ziel = sys.argv[1]
    out.save(ziel, optimize=True)
    print("geschrieben:", os.path.normpath(ziel), os.path.getsize(ziel), "Bytes")


if __name__ == "__main__":
    main()
