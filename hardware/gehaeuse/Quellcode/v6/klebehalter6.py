"""MoveEye Gehäuse v6 – Klebehalter für Teile, die im Unterteil noch lose sind (Entwurf, 10.12.2026, ungetestet).

Wunsch des Besitzers (10.12.2026, Skizze 3 «Klebehalter», Ja 18:17): das Gehäuse NICHT neu drucken. Die Halter sind eigene
kleine Druckteile, die ins fertige Unterteil geklebt werden (3M VHB, sonst Sekundenkleber). Am Unterteil ändert sich nichts.

    ③ Mikrofon-Rahmen   Stirnwand innen: zwei Wangen + Boden + hintere Lippe, oben offen; Mikrofon von oben einschieben,
                         Schaumstoff (2 mm) zwischen Mikrofon und Lippe drückt es an die Löcher der Wand.
    ④ Konsole USB-Sound Stirnwand über dem Lautsprecher: Wandplatte, Tablar, Rippe; 2 Kabelbinder durch 4 Schlitze.
    ⑤ Tablar PCA9685    linke Wand: zwei Füsse links / rechts vom Lüftungsauslass, Tablar, 4 Zapfen Ø5 mit Loch Ø2,2
                         (M2.5 selbstschneidend, Lochbild 55,9 × 19).
    ⑥ Bock PAM8403      Boden: hohler Bock, oben eine Nut 1,8 auf beiden Seiten (Platine einschieben, sie klemmt).

Koordinaten = Unterteil v6 (v6_entwurf.py, Runde 12): x ab Stirnwand innen nach hinten, y ab linker Wand innen, z ab Boden
aussen (Innenboden z 2,5). Lage der Platinen = die Dummys in internals_r3() (Modell, nicht nachgemessen).

    python3 klebehalter6.py            # STL je Halter + Prüfung + Vorschaubild nach hardware/gehaeuse_v6_beta/klebehalter/
    python3 klebehalter6.py --pruefen  # nur die Prüfung (Kollision mit Wand / Teilen, Klebefläche, Druck ohne Stützen)
    python3 klebehalter6.py --platte   # nur die Druckplatte K (3MF, alle vier nebeneinander) aus den STL im Ausgabe-Ordner

Im Beta-ZIP und in der Werkstatt (Gehäuse 6.3.0): K1–K4 = Teile 38–41, Platte K (PETG); ins Werkstatt-Modell mit
werkzeuge/gehaeuse_v6_beta.py --klebehalter (eingebaute Lage, wie hier gerechnet).

Braucht: numpy, manifold3d, trimesh, matplotlib (wie halter_hinten.py).
"""
import json
import math
import os
import sys

import numpy as np
import manifold3d as mf
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
OUT = os.path.join(REPO, "hardware", "gehaeuse_v6_beta", "klebehalter")
LUFT = 0.4                               # Luft um jede Platine

# ---------------- Lage im Unterteil (aus internals_r3(), mm) ----------------
ZF = 2.5                                 # Innenboden
MIC = (1.0, 11.0, 12.5, 27.5, 66.0, 78.0)            # Mikrofon x0, x1, y0, y1, z0, z1 (an den Löchern der Stirnwand)
HUB = (10.0, 30.0, 70.0, 118.0, 51.0, 65.0)          # USB-Soundkarte / Mikrofon-Adapter
PCA = (38.0, 100.5, 16.0, 41.4, 64.0, 65.6)          # PCA9685 (62,5 × 25,4), flach
PCA_HOLES = (55.9, 19.0)
PAM = (8.0, 28.0, 30.0, 48.0, 34.0, 35.6)            # PAM8403 (Platine 1,6)
IRW = (40.0, 64.0)                                   # IR-Fenster in der Stirnwand (y, z), Ring Ø 24,8 bis x 7
VENT_L = (50.0, 92.0, 42.0, 54.0)                    # Lüftungsauslass linke Wand: x0, x1, z0, z1


def B(x0, x1, y0, y1, z0, z1):
    return mf.Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def CZ(x, y, z0, z1, d, n=48):
    return mf.Manifold.cylinder(z1 - z0, d / 2, d / 2, n).translate([x, y, z0])


def U(*a):
    r = a[0]
    for m in a[1:]:
        r = r + m
    return r


def keil_x(x0, x1, y0, y1, z0, z1):
    """Dreieck-Rippe: an der Wand (x0) von z0 bis z1, aussen (x1) nur oben (z1) – Stütze unter einem Tablar."""
    poly = [[x0, z0], [x1, z1], [x0, z1]]
    cs = mf.CrossSection([poly])
    m = mf.Manifold.extrude(cs, y1 - y0)                 # Extrusion in z der CS-Ebene -> drehen nach y
    return m.rotate([90, 0, 0]).translate([0, y1, 0])


def keil_y(y0, y1, x0, x1, z0, z1):
    """wie keil_x, aber von der linken Wand (y0) aus nach innen."""
    poly = [[y0, z0], [y1, z1], [y0, z1]]
    cs = mf.CrossSection([poly])
    m = mf.Manifold.extrude(cs, x1 - x0)
    return m.rotate([90, 0, 90]).translate([x0, 0, 0])


# ---------------- ③ Mikrofon-Rahmen ----------------
def teil_mikrofon():
    x0, x1, y0, y1, z0, z1 = MIC
    w = 2.0
    ya, yb = y0 - LUFT, y1 + LUFT
    zb = z0 - LUFT
    foam = 2.0
    xl = x1 + LUFT + foam                                 # Lippe hinter dem Schaumstoff
    wangen = [B(0, xl + w, ya - w, ya, zb - 3.0, z1 + 1.0), B(0, xl + w, yb, yb + w, zb - 3.0, z1 + 1.0)]
    boden = B(0, xl + w, ya - w, yb + w, zb - 3.0, zb)
    lippe = B(xl, xl + w, ya - w, yb + w, zb - 3.0, zb + 8.0)
    ohr = B(0, 1.6, 4.0, ya - w, zb - 3.0, z1 + 1.0)      # Klebe-Ohr links (rechts liegt das IR-Fenster)
    fuss = B(0, 1.6, ya - w, yb + w, zb - 9.0, zb - 3.0)  # Klebe-Leiste unter dem Rahmen (über dem IR-Fenster frei)
    ring = mf.Manifold.cylinder(8.6, 13.0, 13.0, 64).rotate([0, 90, 0]).translate([-1.0, IRW[0], IRW[1]])
    return U(*wangen, boden, lippe, ohr, fuss) - ring          # Ring des IR-Fensters (bis x 7, Ø 24,8) bleibt frei


# ---------------- ④ Konsole USB-Soundkarte ----------------
def teil_konsole_usb():
    x0, x1, y0, y1, z0, z1 = HUB
    ya, yb = 84.0, 116.0                                   # neben der Weitwinkel-Kamera (bis y 78,5) und vor der Wand
    zt = z0 - LUFT                                         # Oberkante Tablar
    t = 3.0
    wand = B(0, t, ya, yb, 31.0, zt)
    tablar = B(0, x1 + 5.0, ya, yb, zt - t, zt)
    rippe = keil_x(t, x1 - 4.0, (ya + yb) / 2 - 1.2, (ya + yb) / 2 + 1.2, 31.0, zt - t)
    body = U(wand, tablar, rippe)
    for xs in (x0 - 3.5, x1 + 1.5):                        # Schlitze 2,5 × 6 für zwei Kabelbinder (bei y 90 und 110)
        for ys in (90.0, 110.0):
            body = body - B(xs - 1.25, xs + 1.25, ys - 3.0, ys + 3.0, zt - t - 1, zt + 1)
    return body


# ---------------- ⑤ Tablar PCA9685 ----------------
def teil_tablar_pca():
    x0, x1, y0, y1, z0, z1 = PCA
    peg = 3.0
    zt = z0 - peg                                          # Oberkante Tablar
    t = 2.5
    vx0, vx1, vz0, vz1 = VENT_L
    tab = B(x0 - 2.0, x1 + 2.5, 0, y1 + 2.0, zt - t, zt)
    fuesse = [B(vx0 - 15.0, vx0 - 3.0, 0, 2.0, vz0 - 2.0, zt), B(vx1 + 3.0, vx1 + 15.0, 0, 2.0, vz0 - 2.0, zt)]
    stuetzen = [keil_y(2.0, 24.0, vx0 - 14.0, vx0 - 11.5, vz0 - 2.0, zt - t),
                keil_y(2.0, 24.0, vx1 + 11.5, vx1 + 14.0, vz0 - 2.0, zt - t)]
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    hl, hw = PCA_HOLES
    pegs, holes = [], []
    for dx in (-hl / 2, hl / 2):
        for dy in (-hw / 2, hw / 2):
            pegs.append(CZ(cx + dx, cy + dy, zt - 0.1, z0, 5.0))
            holes.append(CZ(cx + dx, cy + dy, zt - t - 1, z0 + 1, 2.2))
    body = U(tab, *fuesse, *stuetzen, *pegs)
    for h in holes:
        body = body - h
    return body


# ---------------- ⑥ Bock PAM8403 ----------------
def teil_bock_pam():
    x0, x1, y0, y1, z0, z1 = PAM
    nut = 1.8                                              # Nut für die Platine (1,6)
    w = 1.6
    zt = z0                                                # Platine liegt auf der Tragplatte
    # Fuss: neben der Tasche des Temperaturfühlers (bis y 30) und der Stativmutter (ab x 21 / y 46); voll, nach oben
    # schräg breiter (unter 45°) -> druckt ohne Stützen, unten eine volle Klebefläche 16 × 13,5
    unten = B(x0, x0 + 16.0, 31.0, 44.5, ZF, ZF + 0.5)
    oben = B(x0 - 1.0, x1 + 1.0, y0 - LUFT - w, y1 + LUFT + w, zt - 2.0, zt)
    platte = mf.Manifold.batch_hull([unten, oben])
    lip = 0.8
    seiten = []
    for ys0, ys1, yl0, yl1 in ((y0 - LUFT - w, y0 - LUFT, y0 - LUFT, y0 - LUFT + lip),
                               (y1 + LUFT, y1 + LUFT + w, y1 + LUFT - lip, y1 + LUFT)):
        seiten.append(B(x0 - 1.0, x1 + 1.0, ys0, ys1, zt, zt + nut + 1.2))
        seiten.append(B(x0 - 1.0, x1 + 1.0, yl0, yl1, zt + nut, zt + nut + 1.2))
    stopp = B(x0 - 1.0, x0 - 0.2, y0 - LUFT, y1 + LUFT, zt, zt + nut)   # vorne ein Anschlag (Platine von hinten einschieben)
    return U(platte, *seiten, stopp)


TEILE = {
    "K1": ("Klebehalter_Mikrofon", teil_mikrofon, "③ Mikrofon-Rahmen (Stirnwand)", [0, -90, 0]),
    "K2": ("Klebehalter_Konsole_USB", teil_konsole_usb, "④ Konsole USB-Soundkarte (Stirnwand)", [0, -90, 0]),
    "K3": ("Klebehalter_Tablar_PCA9685", teil_tablar_pca, "⑤ Tablar PCA9685 (linke Wand)", [90, 0, 0]),
    "K4": ("Klebehalter_Bock_PAM8403", teil_bock_pam, "⑥ Bock PAM8403 (Boden)", [0, 0, 0]),
}


def tm(m):
    me = m.to_mesh()
    return trimesh.Trimesh(np.array(me.vert_properties)[:, :3], np.array(me.tri_verts), process=True)


# ---------------- Prüfung ----------------
def _sdf(node, P, n=4000):
    """sdf in Stücken (das ganze Unterteil auf einmal braucht zu viel Speicher)"""
    if len(P) == 0:
        return np.zeros(0)
    return np.concatenate([node.sdf(P[i:i + n]) for i in range(0, len(P), n)])


def pruefen(parts):
    """Kollision mit Unterteil (Wände, Dome, Taschen), Innenhalter, Platinen-Dummys; Klebefläche; Überhang beim Druck."""
    sys.path.insert(0, HERE)
    sys.path.insert(0, os.path.dirname(HERE))
    os.environ.setdefault("V6_RUNDE", "12")
    import v6_entwurf as e
    import v6_druck as d
    tub = d.teil_unterteil()
    innen = e.internals_r3()
    andere = {k: v for k, v in innen.items() if k not in ("free", "feet", "servo1")}
    andere["innenhalter"] = d.teil_innenhalter()
    ziel = {"K1": "mic", "K2": "hub", "K3": "pca", "K4": "pam"}
    erg, ok_all = {}, True
    for k, m in parts.items():
        t = tm(m)
        lo, hi = t.bounds
        g = np.mgrid[lo[0]:hi[0]:0.6, lo[1]:hi[1]:0.6, lo[2]:hi[2]:0.6].reshape(3, -1).T
        inside = g[np.concatenate([t.contains(g[i:i + 10000]) for i in range(0, len(g), 10000)])]
        r = {"volumen_cm3": round(t.volume / 1000, 2), "masse": [round(float(v), 1) for v in (hi - lo)]}
        ds = _sdf(tub, inside)
        r["in_der_wand_mm3"] = round(float((ds < -0.3).sum()) * 0.216, 1)
        stoss = []
        for name, node in andere.items():
            if name == ziel[k]:
                continue
            n = int((_sdf(node, inside) < -0.05).sum())
            if n:
                stoss.append("%s (%.1f mm³)" % (name, n * 0.216))
        r["stoesst_an"] = stoss
        # Klebefläche: Oberfläche, die eine Wand / den Boden berührt (|sdf| < 0.3 an Flächenpunkten mit Normale zur Wand)
        pts, fi = trimesh.sample.sample_surface_even(t, 8000)
        area_per = t.area / max(1, len(pts))
        near = np.abs(_sdf(tub, pts)) < 0.3
        r["klebeflaeche_mm2"] = round(float(near.sum()) * area_per, 0)
        # Platine: Abstand zum eigenen Dummy (darf nur berühren, nicht hinein)
        own = innen[ziel[k]]
        r["platine_hinein_mm3"] = round(float((_sdf(own, inside) < -0.05).sum()) * 0.216, 1)
        ok = r["in_der_wand_mm3"] < 1.0 and not stoss and r["klebeflaeche_mm2"] >= 100 and r["platine_hinein_mm3"] < (25.0 if k == "K4" else 1.0)
        r["ok"] = bool(ok)
        ok_all &= ok
        erg[k] = r
    return erg, ok_all


def ueberhang(t, rot):
    """Anteil der Unterseiten (nicht auf dem Bett), die flacher als 45° hängen – im Druck-Lager."""
    v = t.copy()
    v.apply_transform(trimesh.transformations.euler_matrix(*[math.radians(a) for a in rot], "sxyz"))
    v.apply_translation([0, 0, -v.bounds[0][2]])
    n = v.face_normals
    c = v.triangles_center
    hang = (n[:, 2] < -math.cos(math.radians(45))) & (c[:, 2] > 0.3)
    a = float(v.area_faces[hang].sum())
    return round(a, 1), v


def bild(parts, fn):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    sys.path.insert(0, HERE)
    import v6_entwurf as e
    innen = e.internals_r3()
    fig = plt.figure(figsize=(14, 7.5))
    for i, (el, az, tit) in enumerate(((28, -135, "von hinten links oben"), (28, -45, "von vorne links oben"))):
        ax = fig.add_subplot(1, 2, i + 1, projection="3d")
        for k in ("mic", "hub", "pca", "pam", "x1206", "pi", "speaker", "wcam", "irled"):
            lo, hi = innen[k].bbox()
            x0, y0, z0 = lo
            x1, y1, z1 = hi
            V = np.array([[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0], [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]])
            F = [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [2, 3, 7, 6], [1, 2, 6, 5], [0, 3, 7, 4]]
            ax.add_collection3d(Poly3DCollection([V[f] for f in F], fc="#8899aa", ec="#556", alpha=0.12, lw=0.3))
        for k, m in parts.items():
            t = tm(m)
            ax.add_collection3d(Poly3DCollection(t.triangles, fc="#d22", ec="none", alpha=0.85))
            c = t.bounds.mean(0)
            ax.text(c[0], c[1], t.bounds[1][2] + 4, TEILE[k][2].split(" ")[0], color="#900", fontsize=12)
        # Wände (Linien)
        for (a, b) in (((0, 0, 0), (160, 0, 0)), ((0, 0, 0), (0, 132, 0)), ((0, 0, 0), (0, 0, 86)), ((0, 132, 0), (0, 132, 86)), ((160, 0, 0), (160, 0, 86)),
                       ((0, 0, 86), (160, 0, 86)), ((0, 0, 86), (0, 132, 86))):
            ax.plot(*zip(a, b), color="#333", lw=1)
        ax.set_xlim(0, 160); ax.set_ylim(0, 132); ax.set_zlim(0, 90)
        ax.set_box_aspect((160, 132, 90))
        ax.view_init(el, az)
        ax.set_title("Unterteil " + tit + " (Stirnwand x 0, linke Wand y 0)", fontsize=10)
        ax.set_xlabel("x"); ax.set_ylabel("y"); ax.set_zlabel("z")
    fig.suptitle("Klebehalter v6 (rot) im Unterteil – Platinen grau (Lage aus dem Modell)", fontsize=12)
    plt.tight_layout()
    plt.savefig(fn, dpi=110)
    plt.close(fig)


PLATTE_K = "MoveEye_v6-Test_Platte_K_Klebehalter_PETG.3mf"


def platte_k():
    """Druckplatte K (Bambu X2D, Bett 256 × 256): die vier STL aus OUT in einer Reihe, 10 mm Abstand, in der Mitte des Betts"""
    sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..")))
    from export import write_3mf
    objs, x = [], 0.0
    ms = []
    for k, (name, _f, _t, _r) in TEILE.items():
        me = trimesh.load(os.path.join(OUT, "MoveEye_v6_%s_%s.stl" % (k, name)))
        v = np.asarray(me.vertices) - np.asarray(me.vertices).min(0)
        ms.append(("%s_%s" % (k, name), v, np.asarray(me.faces)))
    breite = sum(float(v[:, 0].max()) for _n, v, _f in ms) + 10.0 * (len(ms) - 1)
    tief = max(float(v[:, 1].max()) for _n, v, _f in ms)
    assert breite < 246 and tief < 246, "Platte K: passt nicht auf 256 × 256"
    x = 128.0 - breite / 2
    for n, v, f in ms:
        objs.append((n, v, f, (round(x, 2), round(128.0 - float(v[:, 1].max()) / 2, 2))))
        x += float(v[:, 0].max()) + 10.0
    fn = os.path.join(OUT, PLATTE_K)
    write_3mf(fn, objs)
    print("Platte K: %s (%.0f × %.0f mm)" % (fn, breite, tief))
    return fn


def main():
    if "--platte" in sys.argv:
        platte_k()
        return 0
    os.makedirs(OUT, exist_ok=True)
    parts = {k: v[1]() for k, v in TEILE.items()}
    erg, ok = pruefen(parts)
    for k, (name, _f, titel, rot) in TEILE.items():
        h, v = ueberhang(tm(parts[k]), rot)
        erg[k]["ueberhang_mm2"] = h
        erg[k]["name"] = titel
        if "--pruefen" not in sys.argv:
            v.export(os.path.join(OUT, "MoveEye_v6_%s_%s.stl" % (k, name)))
    for k, r in erg.items():
        print("%s %-40s %s  Klebefläche %4d mm²  Überhang %5.0f mm²  %s" % (k, r["name"], "OK  " if r["ok"] else "ROT ",
              r["klebeflaeche_mm2"], r["ueberhang_mm2"], ", ".join(r["stoesst_an"]) or "frei"))
    if "--pruefen" not in sys.argv:
        with open(os.path.join(OUT, "Pruefung_Klebehalter.json"), "w", encoding="utf-8") as f:
            json.dump(erg, f, ensure_ascii=False, indent=1)
        bild(parts, os.path.join(OUT, "Klebehalter_im_Unterteil.png"))
    print("Klebehalter:", "OK" if ok else "ROT")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
