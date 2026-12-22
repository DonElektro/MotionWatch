#!/usr/bin/env python3
"""3D-Bilder der Bäume packen (Grafik «Bäume fern», 21.12.2026): aus den Rohbildern von werkzeuge/baum_impostor.gd
(<roh>/<art>_{alles,blatt,rinde,normal}.png, <roh>/<art>.json) werden

  simulator3d/texturen/baum_imp_<art>.webp     R = Helligkeit der Blätter (zur Kronenfarbe, /2.1), G = 1 Blätter
                                               vorne, B = Helligkeit der Rinde (/1.8), A = Deckung
  simulator3d/texturen/baum_imp_<art>_n.webp   Normale im Rahmen (x rechts, y oben, z zur Kamera) * 0.5 + 0.5
  simulator3d/texturen/baum_imp.json           Rahmen je Art (Liste; die Zeile «const IMP» wird in
                                               scripts/baeume.gd eingetragen - JSON aus texturen/ käme nicht ins exportierte Paket)

Mit --kahl (Rohbilder aus baum_impostor.gd --kahl): baum_imp_<art>_kahl.webp und _kahl_n.webp, der Rahmen muss gleich sein wie
beim Sommerbild (sonst Abbruch).

    python3 werkzeuge/baum_impostor.py /tmp/baum_imp [--kahl] [--aus simulator3d/texturen] [--qualitaet 88]
"""
import argparse
import json
import math
import os
import re

import numpy as np
from PIL import Image
from scipy import ndimage


def lum(c):
    return c[..., 0] * 0.2126 + c[..., 1] * 0.7152 + c[..., 2] * 0.0722


def s2l(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def ausbluten(a):
    m = a[..., 3] > 8
    if m.all() or not m.any():
        return a
    idx = ndimage.distance_transform_edt(~m, return_distances=False, return_indices=True)
    out = a.copy()
    out[..., :3] = a[idx[0], idx[1], :3]
    return out


def importdatei(p):
    """Godot-Import: WebP mit Verlust (klein im Paket), mit Mipmaps, nie als VRAM-Textur"""
    if not os.path.exists(p + ".import"):
        open(p + ".import", "w").write(
            '[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[deps]\n\nsource_file="res://texturen/%s"\n\n[params]\n\n'
            'compress/mode=1\ncompress/lossy_quality=0.85\nmipmaps/generate=true\ndetect_3d/compress_to=0\n' % os.path.basename(p))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("roh")
    ap.add_argument("--aus", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "simulator3d", "texturen"))
    ap.add_argument("--qualitaet", type=int, default=88)
    ap.add_argument("--kahl", action="store_true", help="Winterbilder (baeume.gd IMP_KAHL)")
    args = ap.parse_args()
    endung = "_kahl" if args.kahl else ""
    info = {n[:-5]: json.load(open(os.path.join(args.roh, n))) for n in sorted(os.listdir(args.roh))
            if n.endswith(".json") and n != "info.json"}
    jpath = os.path.join(args.aus, "baum_imp.json")
    alt = json.load(open(jpath)) if os.path.exists(jpath) else {}
    total = 0
    for art, i in info.items():
        if args.kahl and any(abs(alt.get(art, {}).get(k, -1) - i[k]) > 0.0015 for k in ("w", "h", "mid", "baum_h", "px")):
            raise SystemExit("%s: Rahmen des Winterbilds passt nicht zum Sommerbild - beide neu backen" % art)
        ld = lambda n: np.array(Image.open(os.path.join(args.roh, "%s_%s.png" % (art, n))).convert("RGBA")).astype(np.float32) / 255.0
        a, b, c, nr = ld("alles"), ld("blatt"), ld("rinde"), ld("normal")
        crown = np.array(i["crown"], dtype=np.float32)
        bark = np.array(i["bark"], dtype=np.float32)
        # the pictures come out of the SubViewport in the shader's own colour space (Compatibility: no conversion), like the
        # crown colour: leaf = crown colour * R * 2.1, bark = bark colour * B * 1.8
        crown_l = float(lum(crown[None, :])[0])
        bark_l = float(lum(bark[None, :])[0])
        aa, ba, ca = a[..., 3] > 0.5, b[..., 3] > 0.5, c[..., 3] > 0.5
        bark_front = ca & (~ba | (np.linalg.norm(a[..., :3] - c[..., :3], axis=-1) < 0.03))
        leaf_src = np.where(bark_front[..., None], b, a)
        R = np.where(leaf_src[..., 3] > 0.5, np.clip(lum(leaf_src[..., :3]) / crown_l / 2.1, 0, 1), 0.4)
        B = np.where(ca, np.clip(lum(c[..., :3]) / bark_l / 1.8, 0.02, 1.0), 0.0)
        G = np.where(bark_front, 0.0, 1.0)
        A = np.where(aa, 1.0, 0.0)
        out = np.dstack([R, G, B, A])
        # normals: written as emission (world) - sRGB or linear in the picture? take the one that gives unit vectors
        cand = []
        for dec in (lambda x: x, s2l):
            v = dec(nr[..., :3]) * 2.0 - 1.0
            ln = np.linalg.norm(v, axis=-1)
            err = float(np.abs(ln[aa] - 1.0).mean()) if aa.any() else 9.0
            cand.append((err, v))
        cand.sort(key=lambda x: x[0])
        nw = cand[0][1]
        nw = nw / np.maximum(np.linalg.norm(nw, axis=-1, keepdims=True), 1e-4)
        H, W = A.shape
        na, ne, fw, ph = int(i["na"]), int(i["ne"]), int(i["fw"]), int(i["px"])
        nf = np.zeros_like(nw)
        for r in range(ne):
            for k in range(na):
                phi = 2 * math.pi * k / na
                e = math.radians(float(i["elev"]) * r)
                v = np.array([math.sin(phi) * math.cos(e), math.sin(e), math.cos(phi) * math.cos(e)])
                right = np.cross([0.0, 1.0, 0.0], [v[0], 0.0, v[2]])
                right /= np.linalg.norm(right)
                up = np.cross(v, right)
                sl = (slice(r * ph, (r + 1) * ph), slice(k * fw, (k + 1) * fw))
                blk = nw[sl]
                nf[sl] = np.stack([blk @ right, blk @ up, blk @ v], axis=-1)
        nimg = np.dstack([nf * 0.5 + 0.5, A])
        o8 = (np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)
        n8 = (np.clip(nimg, 0, 1) * 255 + 0.5).astype(np.uint8)
        o8 = ausbluten(o8)
        n8 = ausbluten(n8)
        n8[..., 3] = 255
        p1 = os.path.join(args.aus, "baum_imp_%s%s.webp" % (art, endung))
        p2 = os.path.join(args.aus, "baum_imp_%s%s_n.webp" % (art, endung))
        Image.fromarray(o8, "RGBA").save(p1, "WEBP", quality=args.qualitaet, alpha_quality=100, method=6)
        Image.fromarray(n8[..., :3], "RGB").save(p2, "WEBP", quality=args.qualitaet, method=6)
        for p in (p1, p2):
            importdatei(p)
        sz = os.path.getsize(p1) + os.path.getsize(p2)
        total += sz
        alt[art] = {k: i[k] for k in ("w", "h", "mid", "baum_h", "px")}
        print("%-16s %4d x %4d  %6.1f KB  (Normalen %s)" % (art, W, H, sz / 1024.0, "sRGB" if cand[0][1] is not None and cand[0][0] == cand[0][0] else "?"))
    if args.kahl:
        print("zusammen %.1f KB (Winterbilder, Rahmen unverändert)" % (total / 1024.0))
        return
    json.dump(alt, open(jpath, "w"), indent=1, sort_keys=True)
    print("zusammen %.1f KB -> %s" % (total / 1024.0, jpath))
    zeile = ("const IMP := {" + ", ".join('"%s": {"w": %.3f, "h": %.3f, "mid": %.3f, "baum_h": %.3f, "px": %d}' % (
        k, v["w"], v["h"], v["mid"], v["baum_h"], v["px"]) for k, v in sorted(alt.items())) + "}")
    gd = os.path.join(args.aus, "..", "scripts", "baeume.gd")
    if os.path.exists(gd):                                   # the frames belong into the script (json in texturen/ is not exported)
        t = re.sub(r"^const IMP := \{.*\}$", lambda m: zeile, open(gd).read(), count=1, flags=re.M)
        open(gd, "w").write(t)
        print("scripts/baeume.gd: const IMP eingetragen (%d Arten)" % len(alt))
    else:
        print(zeile)


if __name__ == "__main__":
    main()
