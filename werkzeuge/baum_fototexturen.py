#!/usr/bin/env python3
"""Foto-Zweigbilder für die Bäume des MoveEye Sim (Grafik «Bäume nah», 21.12.2026).

Setzt aus CC0-Fotos von Poly Haven (Blätter, Fichten- und Kiefernzweige, ausgeschnitten mit ihrer Alpha-Maske) je Art ein
Zweigbild 512 × 512 zusammen: Zweig vom Fuss unten in der Mitte nach oben, Blätter / Nadelzweige als Foto. Ausgabe
simulator3d/texturen/baum_<art>.webp (RGBA, sRGB; Fuss des Zweigs unten in der Mitte wie bei den gezeichneten Bildern in
baeume.gd) und die Zeile FOTO_REF für scripts/baeume.gd (mittlere Blattfarbe, linear: der Shader färbt damit nach der
Kronenfarbe / Jahreszeit um).

    python3 werkzeuge/baum_fototexturen.py [--quellen ~/.cache/moveeye_baumfotos] [--aus simulator3d/texturen] [--vorschau bild.jpg]

Die Quellen werden einmal geladen (dl.polyhaven.org, CC0) und mit SHA-256 geprüft; gleiche Quellen = gleiche Bilder
(fester Zufall). Lizenzen / Quellen: simulator3d/LIZENZEN.md, Abschnitt «Foto-Zweige der Bäume».
"""
import argparse
import hashlib
import math
import os
import random
import sys
import urllib.request

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

BASE = "https://dl.polyhaven.org/file/ph-assets/Models/png/1k/"
# Datei -> SHA-256 (Poly Haven, CC0 1.0)
QUELLEN = {
    "fir_tree_01/fir_tree_01_twig_diff_1k.png": "76f6d0c0044d76bac08fbbd3d2ac1c9b66bb046de7d0b1a22aa9b319308f3833",
    "fir_tree_01/fir_tree_01_twig_alpha_1k.png": "3f399629337e7ac3af27a01b08ffb9c0d60224a9dd374a1427761a5c2eea9d6e",
    "pine_tree_01/pine_tree_01_twig_diff_1k.png": "d02c031de64b8ad671f3dd0da19870fa4783d912ae6674aeab0702871deeaeaa",
    "pine_tree_01/pine_tree_01_twig_alpha_1k.png": "6f91aa99f2c27108d6f817f874954aa7df8bfbb4dea2673e9322555a6ae79d99",
    "shrub_01/shrub_01_diff_1k.png": "4f4a46a0f96f8071e91692f38dd292446fdcc9b896b955d92298e1f7529f5484",
    "shrub_01/shrub_01_alpha_1k.png": "eb693835205913dfc705a08fb45f3e8d1c338332bd0097e9837773765b421603",
    "shrub_02/shrub_02_diff_1k.png": "d6f8bcbd221e9229bc8d831a0819717dd74d327cd7f66219de942b7d60d01876",
    "shrub_02/shrub_02_alpha_1k.png": "5c2c31bac311051db77443e1780078403c2df0a832c40fe6ed7bcd982695cdf0",
    "shrub_03/shrub_03_diff_1k.png": "e4bcfd373b67f4bfecea93f2b3f2b51139438b09425983a665b61c78b24dfd5e",
    "shrub_03/shrub_03_alpha_1k.png": "daef00278879a024fd05216aaa1376067a5f25f1b911d08d9bbdc50fda4a0d66",
    "shrub_04/shrub_04_diff_1k.png": "d098301278a46d618118c95da476f737ac57ada38f96d0a354a454cc96133de8",
    "shrub_04/shrub_04_alpha_1k.png": "6ddd60dcdbdcf55d7258ae747866f68f5acc9d88a7735c9eb05b02d6dec527e3",
    "island_tree_01/island_tree_01_leaves_diff_1k.png": "63d3563a22a62151f338ceb4e992de7c31b62e8e3582e2762d5071f02d286349",
}
# Atlas-Kürzel -> (Farbe, Maske oder None = Alpha im Farbbild)
ATLAS = {
    "f": ("fir_tree_01/fir_tree_01_twig_diff_1k.png", "fir_tree_01/fir_tree_01_twig_alpha_1k.png"),
    "p": ("pine_tree_01/pine_tree_01_twig_diff_1k.png", "pine_tree_01/pine_tree_01_twig_alpha_1k.png"),
    "s": ("shrub_01/shrub_01_diff_1k.png", "shrub_01/shrub_01_alpha_1k.png"),
    "w": ("shrub_02/shrub_02_diff_1k.png", "shrub_02/shrub_02_alpha_1k.png"),
    "h": ("shrub_03/shrub_03_diff_1k.png", "shrub_03/shrub_03_alpha_1k.png"),
    "e": ("shrub_04/shrub_04_diff_1k.png", "shrub_04/shrub_04_alpha_1k.png"),
    "i": ("island_tree_01/island_tree_01_leaves_diff_1k.png", None),
}
# Ausschnitte (x0, y0, x1, y1 im 1024er Atlas): je das grösste zusammenhängende Stück darin
TEILE = {
    # Fichten- / Tannenzweige (fir_tree_01), Fuss unten
    "f_gross1": ("f", (313, 410, 660, 794)), "f_gross2": ("f", (650, 463, 975, 850)), "f_y1": ("f", (669, 53, 960, 378)),
    "f_y2": ("f", (194, 48, 426, 319)), "f_seite": ("f", (506, 266, 646, 409)), "f_schmal": ("f", (553, 101, 603, 234)),
    # Kiefernzweige (pine_tree_01)
    "p_gerade": ("p", (36, 45, 225, 420)), "p_schraeg": ("p", (667, 350, 958, 530)),
    # gesägte, breite Blätter (Hasel, Birke, Holunder, Ahorn-Füllung)
    "s0": ("s", (450, 0, 701, 413)), "s11": ("s", (761, 132, 904, 357)), "s22": ("s", (694, 404, 948, 786)),
    "s23": ("s", (206, 420, 484, 824)), "s37": ("s", (587, 726, 682, 901)),
    "h2": ("h", (325, 124, 522, 357)), "h14": ("h", (32, 319, 318, 663)), "h19": ("h", (432, 389, 604, 605)),
    "h31": ("h", (489, 618, 767, 954)),
    # glattrandige, ovale Blätter (Buche, Obst, Eiche-Füllung)
    "i0": ("i", (17, 21, 148, 523)), "i1": ("i", (169, 21, 345, 401)), "i3": ("i", (370, 33, 494, 370)),
    "i4": ("i", (530, 51, 664, 371)), "i6": ("i", (433, 618, 574, 1024)), "i7": ("i", (18, 645, 186, 1024)),
    "e7": ("e", (242, 657, 335, 937)), "e8": ("e", (565, 702, 651, 901)), "e9": ("e", (385, 717, 490, 949)),
    "e1": ("e", (543, 79, 625, 393)), "e2": ("e", (135, 103, 229, 327)),
    # schmale, lanzettliche Blätter (Esche, Liguster, Alpenrose)
    "w4": ("w", (533, 326, 693, 920)), "w5": ("w", (843, 371, 964, 837)), "w6": ("w", (687, 420, 812, 841)),
}
GROESSE = 512
SS = 2                                     # gezeichnet in doppelter Grösse, dann verkleinert (glatte Ränder)


def laden(quellen: str) -> dict:
    os.makedirs(quellen, exist_ok=True)
    out = {}
    for rel, sha in QUELLEN.items():
        p = os.path.join(quellen, rel.replace("/", "__"))
        if not os.path.exists(p):
            print("lade", rel)
            urllib.request.urlretrieve(BASE + rel, p)
        h = hashlib.sha256(open(p, "rb").read()).hexdigest()
        if h != sha:
            sys.exit("Prüfsumme falsch: %s (%s)" % (rel, h))
        out[rel] = p
    return out


def _u8(a: np.ndarray) -> np.ndarray:
    a = a.astype(np.float32)
    return np.clip(a / (257.0 if a.max() > 255 else 1.0), 0, 255).astype(np.uint8)


def atlanten(dateien: dict) -> dict:
    at = {}
    for k, (farbe, maske) in ATLAS.items():
        rgb = np.array(Image.open(dateien[farbe]))
        rgb = _u8(rgb)
        if maske is None:
            a = rgb[..., 3]
        else:
            m = np.array(Image.open(dateien[maske]))
            if m.ndim == 3:
                m = m[..., 0]
            a = np.clip(m.astype(np.float32) * (255.0 / max(1.0, float(m.max()))), 0, 255).astype(np.uint8)
        at[k] = np.dstack([rgb[..., :3], a])
    return at


def teil(at: dict, name: str) -> Image.Image:
    """ein Ausschnitt, nur das grösste Stück, so gedreht, dass die Hauptachse senkrecht steht (Spitze oben)"""
    k, (x0, y0, x1, y1) = TEILE[name]
    a = at[k][y0:y1, x0:x1].copy()
    m = a[..., 3] > 100
    lab, n = ndimage.label(m)
    if n > 1:
        sizes = ndimage.sum(m, lab, range(1, n + 1))
        keep = lab == (int(np.argmax(sizes)) + 1)
        a[..., 3] = np.where(keep, a[..., 3], 0)
    if k == "p":                                     # pine photo: brownish needles -> green (the shader colours by season)
        c = a[..., :3].astype(np.float32)
        lum = c @ np.array([0.3, 0.59, 0.11], dtype=np.float32)
        warm = np.clip((c[..., 0] - c[..., 1] * 0.95) / 40.0, 0, 1)[..., None]
        green = lum[..., None] * np.array([0.85, 1.12, 0.62], dtype=np.float32)
        a[..., :3] = np.clip(c * (1 - warm) + green * warm, 0, 255).astype(np.uint8)
    im = Image.fromarray(a, "RGBA")
    if k in ("f", "p"):
        if name == "p_schraeg":
            im = im.rotate(75, resample=Image.BICUBIC, expand=True)     # foot on the left -> at the bottom
        return im.crop(im.getbbox())
    ys, xs = np.nonzero(a[..., 3] > 100)
    c = np.cov(np.vstack([xs - xs.mean(), ys - ys.mean()]))
    w, v = np.linalg.eigh(c)
    ax = v[:, int(np.argmax(w))]
    if ax[1] > 0:
        ax = -ax                                     # pointing up (tip up in the photos)
    ang = math.degrees(math.atan2(ax[0], -ax[1]))     # 0 = straight up
    im = im.rotate(ang, resample=Image.BICUBIC, expand=True)
    return im.crop(im.getbbox())


def stempel(dst: Image.Image, spr: Image.Image, base: tuple, ang: float, laenge: float, hell: float, flip: bool,
            tint=(1.0, 1.0, 1.0)) -> None:
    """spr mit dem Fuss (unten Mitte) bei base, Richtung ang (Grad, 0 = nach oben, im Uhrzeigersinn), Höhe laenge"""
    s = laenge / spr.height
    im = spr.resize((max(2, int(spr.width * s)), max(2, int(spr.height * s))), Image.LANCZOS)
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    a = np.array(im).astype(np.float32)
    a[..., 0] *= hell * tint[0]
    a[..., 1] *= hell * tint[1]
    a[..., 2] *= hell * tint[2]
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    # pad so the foot is the centre, then rotate around it
    w, h = im.size
    pad = Image.new("RGBA", (w if w % 2 == 0 else w + 1, 2 * h), (0, 0, 0, 0))
    pad.paste(im, (0, 0))
    rot = pad.rotate(-ang, resample=Image.BICUBIC, expand=True)
    cx, cy = rot.width / 2.0, rot.height / 2.0
    dst.alpha_composite(rot, (int(round(base[0] - cx)), int(round(base[1] - cy))))


def zweig(draw: ImageDraw.ImageDraw, pts: list, w0: float, w1: float, col: tuple) -> None:
    n = len(pts) - 1
    for i in range(n):
        w = w0 + (w1 - w0) * i / max(1, n - 1)
        draw.line([pts[i], pts[i + 1]], fill=col, width=max(1, int(round(w))))
        r = w / 2.0
        draw.ellipse([pts[i + 1][0] - r, pts[i + 1][1] - r, pts[i + 1][0] + r, pts[i + 1][1] + r], fill=col)


def _bogen(a, b, bend, n=8):
    out = []
    for i in range(n + 1):
        u = i / n
        out.append((a[0] + (b[0] - a[0]) * u + bend[0] * 4 * u * (1 - u), a[1] + (b[1] - a[1]) * u + bend[1] * 4 * u * (1 - u)))
    return out


def _at(pts, u):
    f = u * (len(pts) - 1)
    i = min(int(f), len(pts) - 2)
    t = f - i
    return (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t)


def _dir(pts, u):
    f = u * (len(pts) - 1)
    i = min(int(f), len(pts) - 2)
    dx, dy = pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]
    return math.degrees(math.atan2(dx, -dy))


# ---- Laub: ein Zweig mit Seitenzweigen, Fotoblätter wechsel- / gegenständig ---------------------------------------------
LAUB = {
    #          Blätter,                      Länge, Seitenzw., je Zweig, Winkel, gegenständig, Zweig-Farbe,   hängend
    "buche": (["i1", "i4", "i3", "i7", "e8", "e9"], 74, 7, 8, 62, False, (92, 78, 62), 0.0),
    "hasel": (["s0", "s11", "s22", "s23", "h2", "h14"], 92, 5, 5, 58, False, (110, 88, 64), 0.0),
    "birke": (["h19", "h31", "s37", "h2", "s11"], 52, 7, 8, 50, False, (70, 52, 40), 0.0),
    "obst": (["e7", "e8", "e9", "i3", "i4"], 66, 6, 7, 55, False, (80, 64, 52), 0.0),
    "liguster": (["e7", "e8", "e9", "e2"], 52, 5, 9, 55, True, (96, 82, 60), 0.0),
}


def laub(at, art: str, rnd: random.Random) -> Image.Image:
    blaetter, L, nside, per, wink, gegen, zcol, _h = LAUB[art]
    S = GROESSE * SS
    L *= SS
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sprites = [teil(at, b) for b in blaetter]
    base = (S / 2, S - 4 * SS)
    tip = (S / 2 + rnd.uniform(-0.08, 0.08) * S, S * 0.06 + L * 1.1)     # the last leaf stays inside the picture
    main = _bogen(base, tip, (rnd.uniform(-0.06, 0.06) * S, 0))
    twigs = [(main, 3.2 * SS, 1.2 * SS)]
    for i in range(nside):
        u = 0.22 + 0.62 * (i + rnd.uniform(0.0, 0.6)) / nside
        p = _at(main, u)
        sd = -1 if i % 2 == 0 else 1
        a = math.radians(_dir(main, u) + sd * rnd.uniform(38, 62))
        ln = S * (0.44 - 0.24 * u) * rnd.uniform(0.85, 1.1)
        q = (p[0] + math.sin(a) * ln, p[1] - math.cos(a) * ln)
        twigs.append((_bogen(p, q, (0, -ln * 0.12)), 2.0 * SS, 0.8 * SS))
    lv = []
    for (pts, w0, w1) in twigs:
        n = per if pts is not main else per + 2
        for j in range(n):
            u = 0.18 + 0.8 * j / max(1, n - 1)
            p = _at(pts, u)
            d = _dir(pts, u)
            sides = [-1, 1] if gegen else [-1 if j % 2 == 0 else 1]
            for sd in sides:
                ang = d + sd * rnd.uniform(wink - 15, wink + 12)
                if j == n - 1 and not gegen:
                    ang = d + rnd.uniform(-10, 10)
                lv.append((rnd.random(), p, ang, L * rnd.uniform(0.75, 1.08) * (1.0 - 0.25 * u * (pts is main)),
                           rnd.randrange(len(sprites)), rnd.random() < 0.5))
    dr = ImageDraw.Draw(img)
    for (pts, w0, w1) in twigs:
        zweig(dr, pts, w0, w1, zcol + (255,))
    lv.sort(key=lambda x: x[0])
    for depth, p, ang, ln, si, fl in lv:
        hell = 0.62 + 0.45 * depth
        stempel(img, sprites[si], p, ang, ln, hell, fl)
    return img


def eiche(at, rnd):
    """gelappte Blätter: ovale Fotoblätter mit ausgeschnittenen Buchten, an den Zweigenden gehäuft"""
    src = [teil(at, b) for b in ["i1", "i4", "i3", "e8"]]
    lob = []
    for s in src:
        a = np.array(s).astype(np.float32)
        h, w = a.shape[:2]
        yy, xx = np.mgrid[0:h, 0:w]
        u = 1.0 - yy / h                       # 0 = foot, 1 = tip
        cx = w / 2.0
        half = (w / 2.0) * (0.68 + 0.32 * np.abs(np.sin(u * math.pi * 4.5)) ** 0.6) * np.clip(np.sin(math.pi * np.clip(u, 0, 1) ** 0.9) * 1.25, 0, 1)
        m = np.abs(xx - cx) <= half + 0.5
        m |= (np.abs(xx - cx) < 2) & (u < 0.12)
        a[..., 3] *= m
        lob.append(Image.fromarray(a.astype(np.uint8), "RGBA"))
    S = GROESSE * SS
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    base = (S / 2, S - 4 * SS)
    lv = []
    for t in range(4):
        a = math.radians(-42 + t * 28 + rnd.uniform(-8, 8))
        ln = S * rnd.uniform(0.5, 0.72)
        q = (base[0] + math.sin(a) * ln, base[1] - math.cos(a) * ln)
        pts = _bogen(base, q, (rnd.uniform(-1, 1) * 0.05 * S, 0))
        # gnarled: a kink
        pts = [(x + rnd.uniform(-1, 1) * 0.01 * S, y) for (x, y) in pts]
        zweig(dr, pts, 3.0 * SS, 1.4 * SS, (78, 62, 48, 255))
        for j in range(12):
            u = 0.3 + 0.7 * j / 11
            p = _at(pts, u)
            ang = _dir(pts, u) + rnd.uniform(-75, 75)
            lv.append((rnd.random(), p, ang, 78 * SS * rnd.uniform(0.8, 1.1), rnd.randrange(len(lob)), rnd.random() < 0.5))
    lv.sort(key=lambda x: x[0])
    for depth, p, ang, ln, si, fl in lv:
        stempel(img, lob[si], p, ang, ln, 0.62 + 0.45 * depth, fl)
    return img


def ahorn(at, rnd):
    """fünflappige Blätter (Umriss gezeichnet, Fläche aus grossen Fotoblättern), gegenständig, lange Stiele"""
    src = [teil(at, b) for b in ["h14", "s23", "s22", "h2"]]
    palms = []
    for s in src:
        R = 200
        w0, h0 = s.size
        inner = s.crop((int(w0 * 0.22), int(h0 * 0.18), int(w0 * 0.78), int(h0 * 0.72)))   # fully covered part of the leaf
        a = np.array(inner.convert("RGB").resize((2 * R, 2 * R), Image.LANCZOS)).astype(np.float32)
        yy, xx = np.mgrid[0:2 * R, 0:2 * R]
        dx, dy = xx - R, yy - R * 1.05
        th = np.arctan2(dx, -dy)
        rr = np.zeros_like(th)
        vein = np.zeros(th.shape, dtype=bool)
        dist = np.hypot(dx, dy)
        for phi, ln in ((0.0, 0.98), (0.9, 0.86), (-0.9, 0.86), (1.85, 0.5), (-1.85, 0.5)):   # five pointed lobes
            d = np.clip((th - phi) * 2.3, -math.pi / 2, math.pi / 2)
            rr = np.maximum(rr, R * ln * np.cos(d) ** 1.6)
            vein |= (np.abs(th - phi) < 0.025 + 1.5 / np.maximum(dist, 1.0)) & (dist < R * ln * 0.85)
        rr = np.maximum(rr * (1.0 - 0.05 * (np.sin(th * 40.0) > 0)), R * 0.3)    # small teeth, a full middle
        m = (dist <= rr) & (np.abs(th) < math.pi * 0.9)
        a[vein] = np.minimum(255, a[vein] * 1.25)
        a = np.dstack([a, np.where(m, 255.0, 0.0)])
        palms.append(Image.fromarray(a.astype(np.uint8), "RGBA").crop((0, 0, 2 * R, int(R * 1.2))))
    S = GROESSE * SS
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    base = (S / 2, S - 4 * SS)
    tip = (S / 2 + rnd.uniform(-0.05, 0.05) * S, S * 0.27)
    main = _bogen(base, tip, (0, 0))
    zweig(dr, main, 3.4 * SS, 1.6 * SS, (96, 84, 66, 255))
    lv = []
    for i in range(5):
        u = 0.25 + 0.75 * i / 4
        p = _at(main, u)
        for sd in (-1, 1):
            a = math.radians(sd * rnd.uniform(50, 80))
            st = 0.09 * S * rnd.uniform(0.8, 1.2)
            q = (p[0] + math.sin(a) * st, p[1] - math.cos(a) * st)
            zweig(dr, [p, q], 1.3 * SS, 1.0 * SS, (150, 120, 70, 255))
            lv.append((rnd.random(), q, math.degrees(a) * 0.8, 0.27 * S * rnd.uniform(0.85, 1.1) * (1.0 - 0.3 * u), rnd.randrange(len(palms))))
    lv.append((0.9, tip, rnd.uniform(-10, 10), 0.22 * S, 0))          # the leaf at the tip
    lv.sort(key=lambda x: x[0])
    for depth, p, ang, ln, si in lv:
        stempel(img, palms[si], p, ang, ln, 0.6 + 0.45 * depth, rnd.random() < 0.5)
    return img


def fieder(at, rnd, holunder: bool):
    """gefiederte Blätter: Esche (4–5 schmale Paare + Endblatt), Holunder (2–3 breite gesägte Paare + rote Beeren)"""
    src = [teil(at, b) for b in (["s0", "s22", "s23", "h14"] if holunder else ["w4", "w5", "w6", "e1", "e2"])]
    S = GROESSE * SS
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    base = (S / 2, S - 4 * SS)
    lv = []
    for f in range(3):
        a = math.radians((f - 1) * 32 + rnd.uniform(-6, 6))
        L = S * rnd.uniform(0.72, 0.88) * (0.85 if holunder else 1.0)
        q = (base[0] + (f - 1) * 0.03 * S + math.sin(a) * L, base[1] - math.cos(a) * L)
        pts = _bogen((base[0] + (f - 1) * 0.03 * S, base[1]), q, ((f - 1) * 0.04 * S, 0))
        zweig(dr, pts, 1.8 * SS, 1.0 * SS, (110, 112, 70, 255))
        pairs = 3 if holunder else 5
        for k in range(pairs):
            u = 0.3 + 0.6 * k / max(1, pairs - 1)
            p = _at(pts, u)
            d = _dir(pts, u)
            for sd in (-1, 1):
                lv.append((rnd.random(), p, d + sd * rnd.uniform(58, 80), S * (0.17 if holunder else 0.14) * rnd.uniform(0.85, 1.1),
                           rnd.randrange(len(src)), rnd.random() < 0.5))
        lv.append((rnd.random(), _at(pts, 0.97), _dir(pts, 0.97), S * (0.16 if holunder else 0.14), rnd.randrange(len(src)), False))
    lv.sort(key=lambda x: x[0])
    for depth, p, ang, ln, si, fl in lv:
        stempel(img, src[si], p, ang, ln, 0.62 + 0.45 * depth, fl)
    if holunder:                                   # the umbel of red berries (red elder of the mountains)
        c = (S / 2 + rnd.uniform(-0.05, 0.05) * S, S * 0.2)
        for k in range(110):
            ang = rnd.random() * math.tau
            r = rnd.random() ** 0.6 * 0.07 * S
            x, y = c[0] + math.cos(ang) * r, c[1] + math.sin(ang) * r * 0.7
            rr = 0.009 * S
            g = rnd.uniform(0.7, 1.0)
            dr.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(int(190 * g), int(28 * g), int(18 * g), 255))
            dr.ellipse([x - rr * 0.35, y - rr * 0.55, x + rr * 0.1, y - rr * 0.1], fill=(235, 150, 130, 255))
    return img


def alpenrose(at, rnd, blueten=True):
    """kurze Triebe, ledrige, schmale Blätter am Triebende gehäuft (Rosetten), rosarote Trichterblüten"""
    src = [teil(at, b) for b in ["e1", "e2", "e7", "w6"]]
    S = GROESSE * SS
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    lv = []
    tips = []
    for t in range(5):
        a0 = (S / 2 + (t - 2) * 0.07 * S, S - 4 * SS)
        a = math.radians((t - 2) * 16 + rnd.uniform(-8, 8))
        L = S * rnd.uniform(0.55, 0.8)
        q = (a0[0] + math.sin(a) * L, a0[1] - math.cos(a) * L)
        pts = _bogen(a0, q, (rnd.uniform(-1, 1) * 0.04 * S, 0))
        zweig(dr, pts, 2.6 * SS, 1.4 * SS, (88, 66, 50, 255))
        tips.append(q)
        for k in range(14):
            u = 0.45 + 0.55 * k / 13
            p = _at(pts, u)
            lv.append((rnd.random(), p, _dir(pts, u) + rnd.uniform(-80, 80) * (1.2 - u * 0.4), S * 0.14 * rnd.uniform(0.8, 1.1),
                       rnd.randrange(len(src)), rnd.random() < 0.5))
    lv.sort(key=lambda x: x[0])
    for depth, p, ang, ln, si, fl in lv:
        stempel(img, src[si], p, ang, ln, 0.55 + 0.4 * depth, fl, (0.85, 0.95, 0.9))
    for q in tips:                                 # flowers: red-dominant pixels = not recoloured by the shader
        for k in range(8):
            ang = rnd.random() * math.tau
            r = rnd.uniform(0.0, 0.035) * S
            x, y = q[0] + math.cos(ang) * r, q[1] + math.sin(ang) * r - 0.02 * S
            rr = 0.016 * S
            g = rnd.uniform(0.75, 1.0)
            dr.ellipse([x - rr, y - rr * 0.8, x + rr, y + rr * 0.8], fill=(int(205 * g), int(40 * g), int(85 * g), 255))
            dr.ellipse([x - rr * 0.4, y - rr * 0.3, x + rr * 0.4, y + rr * 0.3], fill=(int(150 * g), int(20 * g), int(55 * g), 255))
    return img


def nadel(at, art: str, rnd) -> Image.Image:
    """Kiefer: Kiefernzweige als Büschel. Fichte / Tanne (22.12.2026): ein ganzes Astende von oben gesehen – Achse mit vielen
    kleinen Foto-Zweigen links und rechts (Fischgrat), unten breit, zur Spitze schmal. Vorher ein einziger grosser Fächer:
    am Baum sah jede Karte wie ein riesiges Blatt aus."""
    S = GROESSE * SS
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    base = (S / 2, S - 2 * SS)
    if art == "kiefer":
        g = teil(at, "p_gerade")
        sch = teil(at, "p_schraeg")
        lay = [(0.25, sch, -48, 0.7, False), (0.3, sch, 48, 0.7, True), (0.5, g, -22, 0.82, False), (0.55, g, 24, 0.84, True),
               (0.7, sch, -10, 0.85, True), (1.0, g, 0, 0.98, False)]
        for depth, spr, ang, h, fl in lay:
            stempel(img, spr, base, ang + rnd.uniform(-4, 4), S * h * 0.9, 0.62 + 0.42 * depth, fl)
        return img
    tanne = art == "tanne"
    stuecke = [teil(at, n) for n in (("f_schmal", "f_seite", "f_y1", "f_schmal", "f_y2") if not tanne else ("f_schmal", "f_seite", "f_schmal", "f_y1"))]
    tip = (S / 2 + rnd.uniform(-0.03, 0.03) * S, 0.07 * S)
    pts = _bogen(base, tip, (rnd.uniform(-0.03, 0.03) * S, 0), 12)
    dr = ImageDraw.Draw(img)
    n = 13 if tanne else 11
    # behind: darker, shorter twigs between the main ones (depth)
    for i in range(n - 2):
        u = 0.12 + 0.74 * (i + 0.5) / (n - 2)
        for side in (-1, 1):
            ln = S * (0.27 - 0.15 * u) * rnd.uniform(0.75, 1.0)
            ang = _dir(pts, u) + side * rnd.uniform(34, 52)
            stempel(img, rnd.choice(stuecke), _at(pts, u), ang, ln, rnd.uniform(0.52, 0.64), rnd.random() < 0.5)
    zweig(dr, pts, 3.4 * SS, 1.2 * SS, (84, 62, 46, 255))
    for i in range(n):
        u = 0.05 + 0.83 * i / (n - 1)
        for side in (-1, 1):
            ln = S * ((0.36 - 0.2 * u) if not tanne else (0.31 - 0.16 * u)) * rnd.uniform(0.86, 1.08)
            ang = _dir(pts, u) + side * (rnd.uniform(50, 68) if not tanne else rnd.uniform(60, 74))
            stempel(img, rnd.choice(stuecke), _at(pts, u + rnd.uniform(-0.015, 0.015)), ang, ln, rnd.uniform(0.8, 1.02), rnd.random() < 0.5)
    stempel(img, stuecke[0], _at(pts, 0.84), _dir(pts, 0.9), S * 0.17, 1.0, False)
    return img


def laerche(at, rnd) -> Image.Image:
    """Lärche: ein Astende mit dünnen, hängenden Seitentrieben voller Kurztriebe (Nadel-Rosetten), licht; Nadelfarben aus dem
    Fichtenfoto (22.12.2026: Fischgrat wie die Fichte statt vier langer Ruten – die sahen am Baum wie Farnwedel aus)"""
    f = np.array(teil(at, "f_gross1"))
    px = f[f[..., 3] > 200][:, :3].astype(np.float32)
    lum = px.mean(axis=1)
    px = px[(lum > np.percentile(lum, 35))]
    S = GROESSE * SS
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    base = (S / 2, S - 2 * SS)
    tip = (S / 2 + rnd.uniform(-0.04, 0.04) * S, 0.08 * S)
    pts = _bogen(base, tip, (rnd.uniform(-0.04, 0.04) * S, 0), 12)

    def rosetten(tr, nq, hell):
        for q in range(nq):
            c = _at(tr, 0.12 + 0.88 * q / max(1, nq - 1))
            for k in range(20):
                ang = rnd.random() * math.tau
                nl = rnd.uniform(0.022, 0.038) * S
                col = px[rnd.randrange(len(px))] * rnd.uniform(1.05, 1.3) * hell
                e = (c[0] + math.cos(ang) * nl, c[1] + math.sin(ang) * nl * 0.85)
                dr.line([c, e], fill=tuple(int(min(255, v)) for v in col) + (255,), width=max(1, int(1.5 * SS)))
            dr.ellipse([c[0] - 1.6 * SS, c[1] - 1.6 * SS, c[0] + 1.6 * SS, c[1] + 1.6 * SS], fill=(90, 66, 48, 255))

    n = 9
    for lage, hell in ((0, 0.68), (1, 1.0)):
        for i in range(n):
            u = 0.06 + 0.8 * (i + 0.5 * (1 - lage)) / n
            for side in (-1, 1):
                ln = S * (0.34 - 0.18 * u) * rnd.uniform(0.8, 1.1) * (0.8 if lage == 0 else 1.0)
                ang = math.radians(_dir(pts, u) + side * rnd.uniform(48, 70))
                a0 = _at(pts, u)
                b0 = (a0[0] + math.sin(ang) * ln, a0[1] - math.cos(ang) * ln)
                tr = _bogen(a0, b0, (0, 0.035 * S), 6)             # hanging a little
                zweig(dr, tr, 1.6 * SS, 0.9 * SS, (96, 70, 52, 255))
                rosetten(tr, max(3, int(ln / (0.04 * S))), hell)
        if lage == 0:
            zweig(dr, pts, 2.6 * SS, 1.2 * SS, (96, 70, 52, 255))
    rosetten(pts, 16, 1.0)
    return img


BAUER = {
    "fichte": lambda at, r: nadel(at, "fichte", r), "tanne": lambda at, r: nadel(at, "tanne", r),
    "kiefer": lambda at, r: nadel(at, "kiefer", r), "laerche": laerche,
    "buche": lambda at, r: laub(at, "buche", r), "hasel": lambda at, r: laub(at, "hasel", r),
    "birke": lambda at, r: laub(at, "birke", r), "obst": lambda at, r: laub(at, "obst", r),
    "liguster": lambda at, r: laub(at, "liguster", r), "eiche": eiche, "ahorn": ahorn,
    "esche": lambda at, r: fieder(at, r, False), "holunder": lambda at, r: fieder(at, r, True), "alpenrose": alpenrose,
}


def ausbluten(a: np.ndarray) -> np.ndarray:
    """Farbe unter durchsichtigen Pixeln = Nachbarfarbe (keine dunklen Ränder in den kleinen Mipmaps)"""
    m = a[..., 3] > 8
    if m.all():
        return a
    idx = ndimage.distance_transform_edt(~m, return_distances=False, return_indices=True)
    out = a.copy()
    out[..., :3] = a[idx[0], idx[1], :3]
    return out


def lin(c):
    c = np.asarray(c, dtype=np.float64) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quellen", default=os.path.expanduser("~/.cache/moveeye_baumfotos"))
    ap.add_argument("--aus", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "simulator3d", "texturen"))
    ap.add_argument("--vorschau", default="")
    ap.add_argument("--groesse", type=int, default=GROESSE)
    ap.add_argument("--qualitaet", type=int, default=90)
    args = ap.parse_args()
    at = atlanten(laden(args.quellen))
    refs = {}
    tiles = []
    total = 0
    for art, fn in BAUER.items():
        rnd = random.Random(2112 + sum(map(ord, art)))
        big = fn(at, rnd)
        im = big.resize((args.groesse, args.groesse), Image.LANCZOS)
        a = np.array(im)
        a[..., 3] = np.where(a[..., 3] > 127, 255, np.clip(a[..., 3].astype(np.int32) * 2 - 0, 0, 255)).astype(np.uint8)
        a = ausbluten(a)
        px = a[a[..., 3] > 200][:, :3].astype(np.float64)
        green = px[(px[:, 1] >= px[:, 0] * 0.95)]       # leaves / needles (not twigs, berries, flowers)
        ref = lin(green).mean(axis=0) if len(green) else lin(px).mean(axis=0)
        refs[art] = ref
        p = os.path.join(args.aus, "baum_%s.webp" % art)
        Image.fromarray(a, "RGBA").save(p, "WEBP", quality=args.qualitaet, method=6, alpha_quality=100)
        total += os.path.getsize(p)
        print("%-10s %6d B  ref %.4f %.4f %.4f" % (art, os.path.getsize(p), ref[0], ref[1], ref[2]))
        bg = Image.new("RGBA", im.size, (170, 190, 215, 255))
        bg.alpha_composite(Image.fromarray(a, "RGBA"))
        tiles.append(bg.convert("RGB").resize((256, 256)))
    print("zusammen %.1f KB" % (total / 1024.0))
    zeile = "const FOTO_REF := {" + ", ".join('"%s": Color(%.4f, %.4f, %.4f)' % (k, v[0], v[1], v[2]) for k, v in refs.items()) + "}"
    print(zeile)
    gd = os.path.join(args.aus, "..", "scripts", "baeume.gd")
    if os.path.exists(gd) and args.groesse == GROESSE:        # the line belongs into the script (as one line)
        import re
        t = open(gd).read()
        t2 = re.sub(r"^const FOTO_REF := \{.*?\}$", lambda m: zeile, t, count=1, flags=re.M | re.S)
        if t2 != t:
            open(gd, "w").write(t2)
            print("scripts/baeume.gd: const FOTO_REF eingetragen")
    if args.vorschau:
        W = 5
        sh = Image.new("RGB", (256 * W, 256 * ((len(tiles) + W - 1) // W)), (255, 255, 255))
        for i, t in enumerate(tiles):
            sh.paste(t, ((i % W) * 256, (i // W) * 256))
        sh.save(args.vorschau, quality=88)


if __name__ == "__main__":
    main()
