"""Prüfungen für den Halter «hinten» (halter_hinten.py) – Entwurf 09.12.2026.

    python3 halter_hinten_pruefen.py [--haube PFAD/haube.stl] [--bilder] [--json DATEI]

Geprüft (Exit 1, wenn etwas nicht stimmt):
  1. dicht (manifold), passt auf das Druckbett X2D 230 × 249 (und 256 × 256), Höhe
  2. keine Kollision mit Unterteil, Deckel, Füssen (Punkte des Geräts im Halter? kleinster Abstand), Füsse in den Mulden
  3. bewegte Teile (Kopf, Bügel, Lampen) bleiben über der Platte bzw. weit vor ihr (Schwenken 360° gerechnet)
  4. Transport-Haube (falls --haube): kein gemeinsames Volumen mit dem Halter
  5. Bäume Ø15 / 30 / 50 cm und eine Wand: welche Auflagen berühren, Abstand zur Platte (nie berührt)
  6. Druck ohne Stützen: Flächen mit Überhang > 45° (ausser Bett-Fase), Brücken ausgewiesen
  7. Öffnungen des Geräts frei (vorne ab z -77 / -96, Lüftung links / rechts, Bohrfläche im Fenster)
  8. Festigkeit grob: Gerät 1,2 kg, Faktor 5
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import halter_hinten as h  # noqa: E402

FEHLER = []


def ok(bed, text):
    print(("OK    " if bed else "FEHLER") + "  " + text, flush=True)
    if not bed:
        FEHLER.append(text)


def bauraum(me):
    lo, hi = me.bounds
    ext = hi - lo
    a = sorted(ext[:2])
    ok(me.is_watertight and me.is_volume, "dicht und geschlossen (%d Dreiecke)" % len(me.faces))
    ok(a[0] <= 230 and a[1] <= 249 and ext[2] <= 250, "Bauraum X2D 230 × 249: Teil %.1f × %.1f × %.1f mm" % tuple(ext))
    return {"aussen": [round(float(x), 1) for x in ext]}


_BAUM = {}


def naechste(me, pts):
    """kleinster Abstand Punkte -> Halter-Fläche (Punktwolke ca. 0,4 mm + KD-Baum; trimesh.proximity braucht zu viel Speicher)"""
    import trimesh
    from scipy.spatial import cKDTree
    k = id(me)
    if k not in _BAUM:
        n = int(me.area / 0.15)                              # ca. 0,4 mm Punktabstand (Speicher)
        _BAUM[k] = cKDTree(np.vstack([me.vertices, trimesh.sample.sample_surface(me, n, seed=2)[0]]))
    return _BAUM[k].query(pts)[0]


def drinnen(m, pts):
    return np.asarray(m.winding_number(np.asarray(pts, float))) != 0


def kollision(m, me, dev):
    import trimesh
    res = {}
    for n in ("tub", "lid", "feet"):
        g = dev[n]
        pts = np.vstack([g.vertices, trimesh.sample.sample_surface(g, 30000, seed=1)[0]])
        lo, hi = me.bounds
        pts = pts[np.all((pts > lo - 3) & (pts < hi + 3), axis=1)]          # nur was in der Nähe ist
        inn = drinnen(m, pts)
        d = naechste(me, pts)
        tief = float(d[inn].max()) if inn.any() else 0.0
        res[n] = {"abstand_min": round(float(d[~inn].min()), 2), "eindringen_max": round(tief, 2)}
        # das 3D-Modell ist vereinfacht (Füsse Ø14 als Vieleck bis r 7,7): bis 0,8 mm (0,4 Modell + 0,4 Punktabstand) gilt als Berührung, nicht als Kollision
        ok(tief <= 0.8, "%s: keine Kollision (kleinster Abstand %.2f mm, Berührung bis %.2f mm durch das vereinfachte Modell)"
           % (n, d[~inn].min(), tief))
    # Füsse in den Mulden: Unterkante -157,3 = Muldenboden, seitlich Luft
    fu = dev["feet"]
    ok(abs(fu.bounds[0][2] - (h.Z_FT - 3.0)) < 0.05, "Füsse stehen auf dem Muldenboden (z %.2f)" % fu.bounds[0][2])
    # Rand: Luft rundum zum Unterteil
    v = dev["tub"].vertices
    v = v[v[:, 2] < h.Z_RT + 1.0]                       # Unterteil auf Höhe des Randes
    luft = min(h.XI - v[:, 0].max(), h.XI + v[:, 0].min(), h.YFI - v[:, 1].max(), v[:, 1].min() - h.YBI)
    ok(luft >= 0.8, "Rand: Luft zum Unterteil mindestens %.2f mm (Rand %.0f mm hoch, bis z %.1f)" % (luft, h.RAND_H, h.Z_RT))
    res["rand_luft"] = round(float(luft), 2)
    return res


def bewegt(dev):
    """bewegte Teile: grösster Radius um die Pan-Achse (x = y = 0) und tiefster Punkt"""
    r, zmin = 0.0, 1e9
    for n in ("turntable", "yoke", "arm2", "head", "side", "holder", "klotz", "lhdeckel", "lens_w", "lens_ir", "star_w", "star_ir",
              "cam3", "therm", "servo2", "horn2", "tube", "bearing", "bearing2", "pin", "diff"):
        if n in dev:
            v = dev[n].vertices
            r = max(r, float(np.hypot(v[:, 0], v[:, 1]).max()))
            zmin = min(zmin, float(v[:, 2].min()))
    ok(r + 10 < -h.Y_PI, "Schwenken 360°: bewegte Teile bis Radius %.1f mm, Platte innen bei %.1f mm (Luft %.1f)" % (r, -h.Y_PI, -h.Y_PI - r))
    return {"radius_bewegt": round(r, 1), "z_unten_bewegt": round(zmin, 1)}


def haube(m, pfad):
    import trimesh
    import manifold3d as mf
    if not pfad or not os.path.isfile(pfad):
        print("--    Haube: keine Datei (--haube PFAD), nicht geprüft")
        return None
    hb = trimesh.load(pfad)
    mh = mf.Manifold(mf.Mesh(np.asarray(hb.vertices, np.float32), np.asarray(hb.faces, np.uint32)))
    v = (m ^ mh).volume()
    d = naechste(h.to_trimesh(m), np.asarray(hb.vertices)[::3]).min()
    ok(v < 0.01, "Transport-Haube passt mit Halter: gemeinsames Volumen %.3f mm³, kleinster Abstand %.1f mm" % (v, d))
    return {"gemeinsam_mm3": round(v, 3), "abstand": round(float(d), 1)}


def baeume(me):
    """Baum = senkrechter Zylinder in der Mitte hinter dem Halter, so nah wie möglich. Berührt: Punkte < 0,3 mm."""
    v = me.vertices
    hinten = v[v[:, 1] < h.Y_PA + 0.01]
    res = {}
    for d_cm in (15, 30, 40, 50, 0):
        if d_cm:
            R = d_cm * 5.0
            sel = hinten[np.abs(hinten[:, 0]) < R]
            yc = float((sel[:, 1] - np.sqrt(R * R - sel[:, 0] ** 2)).min())
            dist = np.hypot(sel[:, 0], sel[:, 1] - yc) - R
            nah = sel[dist < 0.3]
            # Platte hinten (y = -161), ohne die Auflagen: kleinster Abstand zum Stamm
            xs = np.linspace(-h.ST_X0 + 2, h.ST_X0 - 2, 600)
            xs = xs[(np.abs(np.abs(xs) - sum(h.INNEN_X) / 2) > 6.0)]
            frei = float((np.hypot(xs, h.Y_PA - yc) - R).min())
            gaps = {}
            for nm, (a, b) in (("aussen", (h.ST_X0 - 0.5, h.ST_X1 + 0.5)), ("innen", (h.INNEN_X[0] - 0.5, h.INNEN_X[1] + 0.5))):
                s = sel[(np.abs(sel[:, 0]) >= a) & (np.abs(sel[:, 0]) <= b)]
                gaps[nm] = round(float((np.hypot(s[:, 0], s[:, 1] - yc) - R).min()), 1) if len(s) else None
        else:
            yc = float(hinten[:, 1].min())
            nah = hinten[hinten[:, 1] < yc + 0.3]
            frei = h.Y_PA - yc
            gaps = {"aussen": 0.0, "innen": round(float(h.Y_OA - h.Y_IA) * -1, 1)}
        ber = sorted({("aussen" if abs(x) > (h.INNEN_X[1] + h.ST_X0) / 2 else "innen") + ("_links" if x < 0 else "_rechts") for x in nah[:, 0]})
        name = ("Baum Ø%d cm" % d_cm) if d_cm else "Wand (flach)"
        ok(frei > 2.0 and len(ber) >= 2 and all(b.startswith(("aussen", "innen")) for b in ber),
           "%s: berührt %s; Platte frei %.1f mm; Spalt Auflagen aussen %s / innen %s mm" % (name, ", ".join(ber), frei, gaps["aussen"], gaps["innen"]))
        res[name] = {"beruehrt": ber, "platte_frei_mm": round(frei, 1), "spalt": gaps}
    return res


def ueberhang(me):
    n = me.face_normals
    c = me.triangles_center
    a = me.area_faces
    unten = c[:, 2] < h.Z_BED + h.FASE + 0.05
    steil = (n[:, 2] < -math.cos(math.radians(44.0))) & ~unten          # Überhang > 46° (Normale < 44° von unten); genau 45° ist druckbar
    gruppen = {"Fenster oben (Brücke 100 mm)": (np.abs(c[:, 2] - h.WIN[3]) < 4.0) & (c[:, 0] > h.WIN[0] - 6) & (c[:, 0] < h.WIN[1] + 6)
               & (c[:, 1] > h.Y_IA - 1) & (c[:, 1] < h.Y_PI + 1),
               "Schlitz oben (Bogen R2,5)": (np.abs(np.abs(c[:, 0]) - (h.ST_X0 + h.ST_X1) / 2) < 6) & (c[:, 2] > h.SCHLITZ_Z)
               & (np.abs(c[:, 1] - h.SCHLITZ_Y) < 4) & (c[:, 2] < h.SCHLITZ_Z + h.SCHLITZ[0] / 2 + 1),
               "Rinne unter dem Boden (Brücke ca. 10 mm)": (c[:, 2] < h.Z_BED + h.RINNE_T + 0.1) & (c[:, 1] > h.BAND_FREI[0] - 1)
               & (c[:, 1] < h.BAND_FREI[1] + 1),
               }
    res = {}
    rest = steil.copy()
    for k, g in gruppen.items():
        s = steil & g
        res[k] = round(float(a[s].sum()), 1)
        rest &= ~g
    res["übrige"] = round(float(a[rest].sum()), 1)
    if rest.any():
        cc = c[rest]
        res["übrige_lage"] = [[round(float(x), 1) for x in cc.min(0)], [round(float(x), 1) for x in cc.max(0)]]
    # Brücke Fenster: Spannweite
    res["brücke_fenster_mm"] = h.WIN[1] - h.WIN[0]
    ok(res["übrige"] < 150.0, "Überhang > 45° ohne Stützen: Fenster-Brücke %.0f mm² (100 mm Spannweite, Unterseite unsichtbar), "
       "Rinne %.0f mm² (Brücke ca. 10 mm), Schlitz-Bögen %.0f mm², übrige %.0f mm² (Rundungen an Spitzen / Bögen)"
       % (res["Fenster oben (Brücke 100 mm)"], res["Rinne unter dem Boden (Brücke ca. 10 mm)"], res["Schlitz oben (Bogen R2,5)"], res["übrige"]))
    return res


def oeffnungen(me):
    """Halter darf vor den Öffnungen des Geräts nichts haben: vorne (ab z -96 abwärts gibt es keine, Rand bis -144),
    Lüftung links (x -68,6, y -56 … -6, z -111 … -91) und rechts (x 68,6 … 73, y -82 … -34, z -86 … -71)."""
    v = me.vertices
    def leer(x0, x1, y0, y1, z0, z1):
        s = (v[:, 0] > x0) & (v[:, 0] < x1) & (v[:, 1] > y0) & (v[:, 1] < y1) & (v[:, 2] > z0) & (v[:, 2] < z1)
        return not s.any()
    ok(leer(-75, 75, 40, 60, h.Z_RT + 0.01, 0), "vorne: Halter nur bis z %.1f (tiefste Öffnung vorne z -96)" % h.Z_RT)
    ok(leer(-100, -68.6, -60, 0, -115, -86), "Lüftung links (x -68,6, z -111 … -91) frei bis x -100")
    ok(leer(68.6, 100, -86, -30, -90, -65), "Lüftung rechts mit Regendach (z -86 … -71) frei bis x 100")
    b = h.BOHR
    w = h.WIN
    x0, x1 = max(b[0], w[0]), min(b[1], w[1])
    z0, z1 = max(b[2], w[2]), min(b[3], w[3])
    frei = max(0.0, x1 - x0) * max(0.0, z1 - z0)
    ganz = (b[1] - b[0]) * (b[3] - b[2])
    verdeckt = []
    if b[0] < w[0]:
        verdeckt.append("x %.0f … %.0f (%.0f × %.0f mm)" % (b[0], w[0], w[0] - b[0], b[3] - b[2]))
    if b[1] > w[1]:
        verdeckt.append("x %.0f … %.0f" % (w[1], b[1]))
    if b[2] < w[2] or b[3] > w[3]:
        verdeckt.append("z ausserhalb %.1f … %.1f" % (w[2], w[3]))
    print("INFO    Bohrfläche x %.0f … %.0f, z %.1f … %.1f: %.0f %% im Fenster x %.0f … %.0f, z %.1f … %.1f; hinter Material: %s"
          % (b + (100.0 * frei / ganz,) + w[:4] + (", ".join(verdeckt) or "nichts",)))
    ok(abs(w[0] + w[1]) < 0.01, "Fenster mittig (x %.0f … %.0f), 100 × 48" % (w[0], w[1]))
    return {"bohrflaeche_im_fenster_prozent": round(100.0 * frei / ganz), "hinter_material": verdeckt}


def band(m, me):
    """Gummiband der Haube (10 mm, quer bei y -40): am Rand senkrecht hinunter, unter dem Boden durch. Zwischen den Leisten
    darf nichts weiter aussen liegen als der Rand (x ±72,6), unter dem Boden liegt die Rinne."""
    v = me.vertices
    y0, y1 = h.BAND_FREI
    s = v[(v[:, 1] > y0 + 0.05) & (v[:, 1] < y1 - 0.05)]
    ok(np.abs(s[:, 0]).max() <= h.XO + 0.05, "Band y %.0f … %.0f: an der Seite nichts ausser dem Rand (aussen x %.1f, Strebe endet bei y %.0f)"
       % (y0, y1, np.abs(s[:, 0]).max(), h.FUSS_Y))
    xs = np.linspace(-h.XO + 1, h.XO - 1, 60)
    frei = np.array([[x, h.BAND_Y + dy, h.Z_BED + 0.5] for x in xs for dy in (-4.0, 0.0, 4.0)])
    voll = frei + [0, 0, h.RINNE_T + 0.4]
    w_f, w_v = drinnen(m, frei), drinnen(m, voll)
    voll_ok = w_v | (np.abs(voll[:, 0] - h.SPEAKER[0]) < 0)            # (keine Löcher im Bandbereich)
    unten = h.RINNE_T
    ok(not w_f.any() and voll_ok.all(), "Band unter dem Boden in der Rinne (%.1f tief, %d mm breit, über die ganze Breite, Boden darüber voll)"
       % (h.RINNE_T, y1 - y0))
    le = v[(np.abs(v[:, 0]) > h.XO + 0.5) & (v[:, 1] > y0 - h.LEISTE_T - 0.5) & (v[:, 1] < y1 + h.LEISTE_T + 0.5)]
    ok(len(le) and np.abs(le[:, 0]).max() >= h.XO + h.LEISTE_H - 0.2, "Führungsleisten aussen an beiden Seiten, %.1f mm hoch" % (np.abs(le[:, 0]).max() - h.XO))
    # symmetrisch? Halter gespiegelt an x = 0 (ohne die Löcher des Geräts im Boden)
    import manifold3d as mf
    sp = m.mirror([1, 0, 0])
    diff = (m - sp).volume() / 1000.0
    ok(diff < 15.0, "symmetrisch zu x = 0 bis auf die Bodenlöcher (Lautsprecher, DS18B20, Stativ): Unterschied %.1f cm³" % diff)
    return {"seite_max_x": round(float(np.abs(s[:, 0]).max()), 2), "rinne_mm": round(float(unten - h.Z_BED), 2), "asymmetrie_cm3": round(diff, 1)}


def boden(m):
    """Öffnungen im Wannenboden: Fläche, symmetrisch, Stege zu Mulden / Rinne / Löchern / Rand; Boden unter den Füssen voll"""
    from shapely.geometry import Point
    from shapely.affinity import scale
    p = h.boden_oeffnungen()
    sym = p.symmetric_difference(scale(p, xfact=-1, origin=(0, 0))).area
    st = h.BODEN_STEG - 0.05
    abst = {"Mulden": min(p.distance(Point(fx, fy).buffer(7.4)) for fx, fy in h.FEET),
            "Rinne": p.distance(Point(0, h.BAND_Y).buffer(0.01).union(
                __import__("shapely.geometry", fromlist=["box"]).box(-h.XO, h.BAND_FREI[0], h.XO, h.BAND_FREI[1]))),
            "Lautsprecher": p.distance(Point(h.SPEAKER[0], h.SPEAKER[1]).buffer(h.SPEAKER[2] / 2)),
            "Stativ": p.distance(Point(*h.TRIPOD).buffer(3.4)),
            "Rand": p.distance(h.rr(-h.XO, h.XO, h.YBO, h.YFO, 6.0).difference(h.rr(-h.XI, h.XI, h.YBI, h.YFI, 3.0)))}
    ok(sym < 1.0 and all(v >= st for v in abst.values()),
       "Boden: Öffnungen %.0f cm² in %d Stück, symmetrisch (Abweichung %.1f mm²), Stege mindestens %s"
       % (p.area / 100, len(getattr(p, "geoms", [p])), sym, ", ".join("%s %.1f" % (k, v) for k, v in abst.items())))
    # Boden unter den Füssen voll (Muldenboden): Punkte in jeder Mulde 1 mm über dem Bett sind im Halter
    pts = np.array([[fx + dx, fy + dy, h.Z_BED + 1.0] for fx, fy in h.FEET for dx in (-3, 0, 3) for dy in (-3, 0, 3)])   # Ablaufloch schneidet den Rand an
    ok(drinnen(m, pts).all(), "Boden unter allen 4 Fussmulden voll, nur am Rand vom Ablaufloch angeschnitten (Gerät liegt sicher auf)")
    return {"oeffnungen_cm2": round(p.area / 100, 1), "stege_mm": {k: round(v, 1) for k, v in abst.items()}}


def festigkeit():
    """grob: Gerät 1,2 kg (Schätzung ~1,0 kg: Druckteile ~0,39 kg + Akkus 4 × 21700 ~0,27 kg + Pi/X1206/Servos/Kameras/
    Alu-Klotz/Kabel ~0,3 kg), Faktor 5. Schwerpunkt Mitte Unterteil (y -40, z -105)."""
    g, f = 1.2 * 9.81, 5.0
    F = g * f                                   # 59 N
    hebel_platte = (-40.0 - h.Y_PI)             # 115 mm vor der Platte
    M = F * hebel_platte                        # N·mm, zwei Streben
    hh = h.Z_TOP - h.Z_BED                      # Strebe an der Platte 102 hoch, 8 dick
    W = h.ST_X1 - h.ST_X0
    sig = (M / 2) / (W * hh ** 2 / 6)
    # Kippen um die Unterkante der Auflagen; Spannset auf Schlitzhöhe hält
    hebel_baum = -40.0 - h.Y_IA
    hebel_gurt = h.SCHLITZ_Z - h.Z_BED
    T = F * hebel_baum / hebel_gurt             # nötige Gurtkraft (beide Seiten zusammen)
    # Schlitz-Steg: Gurt drückt auf den Rand vor der Platte (in der Schicht-Ebene), 3,5 mm + Platte dahinter
    # Boden: Gerät auf 4 Füssen, Wanne trägt über die Seitenblöcke; Schicht-Haftung senkrecht: Querkraft in der Strebe
    tau = (F / 2) / (W * hh)
    # Boden mit Öffnungen: das Gerät steht auf 4 Füssen in den Mulden direkt am Rand; der Boden trägt kaum (Rand 10 × 3 und
    # Seitenblöcke tragen). Schlechtester Fall: eine Fussmulde hängt nur am Ring (Steg 6 mm, 5 dick) an zwei Seiten am Rand
    ring = (F / 4) * 10.0 / (2 * 6.0 * 5.0 ** 2 / 6)    # Last je Fuss, Hebel 10 mm, zwei Stege 6 × 5

    res = {"last_N": round(F, 1), "moment_Nm": round(M / 1000, 2), "biegung_strebe_MPa": round(sig, 2),
           "schub_quer_zu_schichten_MPa": round(tau, 3), "boden_ring_MPa": round(ring, 2), "gurtkraft_noetig_N": round(T, 0),
           "asa_MPa": {"in_schicht": 35, "quer_zu_schichten": 15}}
    ok(sig < 3.0 and tau < 1.0 and ring < 5.0, "Festigkeit grob (1,2 kg × 5 = %.0f N): Biegung Strebe %.2f MPa, Schub quer zu den Schichten %.3f MPa, "
       "Boden-Ring um eine Mulde %.1f MPa (ASA ca. 35 / 15 MPa); Spannset muss %.0f N halten (beide Seiten zusammen, Faktor 5 drin)"
       % (F, sig, tau, ring, T))
    return res


# ---------------- Bilder ----------------
def bilder(m, ziel=None, dev=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    ziel = ziel or h.OUT
    os.makedirs(ziel, exist_ok=True)
    dev = dev or h.geraet()
    me = h.to_trimesh(m)
    zeigen = ["tub", "lid", "feet", "turntable", "yoke", "arm2", "head", "side", "holder", "klotz", "lhdeckel", "cam3", "therm",
              "lens_w", "lens_ir", "diff"]
    farben = {"tub": "#b8bcc2", "lid": "#a7abb2", "feet": "#555555", "head": "#6c727a", "klotz": "#c9a46b"}
    L = np.array([0.4, -0.6, 0.7]); L /= np.linalg.norm(L)

    import trimesh
    y0, y1 = h.BAND_Y - h.BAND_B / 2, h.BAND_Y + h.BAND_B / 2
    band = [trimesh.creation.box(bounds=[[sx * h.XO if sx > 0 else -h.XO - 1.0, y0, h.Z_BED + 0.2], [h.XO + 1.0 if sx > 0 else -h.XO, y1, -70.0]])
            for sx in (-1, 1)] + [trimesh.creation.box(bounds=[[-h.XO - 1.0, y0, h.Z_BED + 0.2], [h.XO + 1.0, y1, h.Z_BED + 1.1]])]

    def zeichne(ax, elev, azim, titel, mit_geraet=True, lim=None):
        teile = [(me, "#e67e22", 1.0)] + ([(b, "#2e86c1", 1.0) for b in band] if mit_geraet else [])
        if mit_geraet:
            teile += [(dev[n], farben.get(n, "#9aa0a6"), 1.0) for n in zeigen if n in dev]
        for g, col, a in teile:
            tri = g.vertices[g.faces]
            nrm = g.face_normals
            sh = 0.5 + 0.5 * np.abs(nrm @ L)
            base = np.array(matplotlib.colors.to_rgb(col))
            ax.add_collection3d(Poly3DCollection(tri, facecolors=np.clip(base * sh[:, None], 0, 1), edgecolors="none", alpha=a))
        xl, yl, zl = lim or ((-95, 95), (-195, 60), (-165, 30))
        ax.set_xlim(*xl); ax.set_ylim(*yl); ax.set_zlim(*zl)
        ax.set_box_aspect((xl[1] - xl[0], yl[1] - yl[0], zl[1] - zl[0]))
        ax.view_init(elev, azim); ax.set_axis_off(); ax.set_title(titel, fontsize=12)

    MW = "MoveEye v6 – Halter «hinten», Entwurf, ungetestet"
    fig = plt.figure(figsize=(18, 6.4), dpi=90)
    zeichne(fig.add_subplot(131, projection="3d"), 22, 60, "vorne links (mit Gerät)")
    zeichne(fig.add_subplot(132, projection="3d"), 20, -120, "hinten rechts (Baumseite)", mit_geraet=False)
    zeichne(fig.add_subplot(133, projection="3d"), 0, 0, "von der Seite: Strebe 50° zur Platte")
    fig.suptitle("Halter «hinten»: Wanne mit Rand 10, Fenster 100 × 48 mittig, Streben mit Aussparungen, Spannset-Schlitze 38 × 5, Gummiband (blau) bei y −40",
                 fontsize=12, weight="bold")
    fig.text(0.99, 0.01, MW, ha="right", color="#b00", fontsize=9)
    fig.savefig(os.path.join(ziel, "Halter_hinten_1_Ansichten.png"), bbox_inches="tight"); plt.close(fig)

    fig = plt.figure(figsize=(16, 7), dpi=90)
    zeichne(fig.add_subplot(121, projection="3d"), 12, -100, "von hinten (Baumseite): Fenster, Auflagen", mit_geraet=False)
    zeichne(fig.add_subplot(122, projection="3d"), 90, -90, "von oben", mit_geraet=False, lim=((-95, 95), (-195, 60), (-165, -50)))
    fig.text(0.99, 0.01, MW, ha="right", color="#b00", fontsize=9)
    fig.savefig(os.path.join(ziel, "Halter_hinten_2_ohne_Geraet.png"), bbox_inches="tight"); plt.close(fig)

    # Draufsicht am Baum mit Schwenkbereich
    fig, ax = plt.subplots(figsize=(10, 10), dpi=90)
    ax.set_aspect("equal")
    sec = me.section(plane_origin=[0, 0, -100.0], plane_normal=[0, 0, 1])
    for z, col in ((-150.0, "#f5b041"), (-100.0, "#e67e22"), (-60.0, "#d35400")):
        s = me.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
        if s is not None:
            for p in s.discrete:
                ax.fill(p[:, 0], p[:, 1], color=col, alpha=0.55, lw=0)
    t = dev["tub"].bounds
    ax.add_patch(matplotlib.patches.Rectangle((t[0][0], t[0][1]), t[1][0] - t[0][0], t[1][1] - t[0][1], fc="#b8bcc2", ec="#555", alpha=0.8))
    for d_cm, ls in ((15, ":"), (30, "--"), (50, "-.")):
        R = d_cm * 5.0
        v = me.vertices[me.vertices[:, 1] < h.Y_PA + 0.01]
        v = v[np.abs(v[:, 0]) < R]
        yc = float((v[:, 1] - np.sqrt(R * R - v[:, 0] ** 2)).min())
        ax.add_patch(matplotlib.patches.Circle((0, yc), R, fc="none", ec="#6e4b1f", ls=ls, lw=1.6))
        ax.text(0, yc - R + 12, "Baum Ø%d cm" % d_cm, ha="center", color="#6e4b1f", fontsize=10)
    from matplotlib.patches import Wedge
    ax.add_patch(Wedge((0, 0), 260, 90 - 135, 90 + 135, fc="#3498db", alpha=0.10, ec="#2e86c1"))
    ax.add_patch(Wedge((0, 0), 260, 90 + 135, 90 + 225, fc="#e74c3c", alpha=0.12, ec="#c0392b"))
    ax.text(0, 200, "Schwenkbereich 270° (±135° um vorne)", ha="center", fontsize=12, color="#1f618d", weight="bold")
    ax.text(0, -120, "toter Bereich 90°\nzum Baum", ha="center", va="center", fontsize=11, color="#922b21")
    ax.annotate("", xy=(0, 120), xytext=(0, 0), arrowprops=dict(arrowstyle="->", lw=2, color="#1f618d"))
    ax.text(5, 95, "Mitte = vorne", fontsize=10, color="#1f618d")
    ax.set_xlim(-300, 300); ax.set_ylim(-560, 280); ax.set_axis_off()
    ax.set_title("Am Baum von oben: Rückwand zum Stamm, toter Bereich zeigt zum Baum (Schnitt z -150 / -100 / -60)", fontsize=12)
    fig.text(0.99, 0.01, MW, ha="right", color="#b00", fontsize=9)
    fig.savefig(os.path.join(ziel, "Halter_hinten_3_am_Baum_von_oben.png"), bbox_inches="tight"); plt.close(fig)

    # Gurtweg (Schnitt auf Schlitzhöhe)
    fig, ax = plt.subplots(figsize=(10, 8), dpi=90)
    ax.set_aspect("equal")
    s = me.section(plane_origin=[0, 0, h.SCHLITZ_Z], plane_normal=[0, 0, 1])
    for p in s.discrete:
        ax.fill(p[:, 0], p[:, 1], color="#e67e22", alpha=0.7, lw=0)
    ax.add_patch(matplotlib.patches.Rectangle((t[0][0], t[0][1]), t[1][0] - t[0][0], t[1][1] - t[0][1], fc="#b8bcc2", ec="#555"))
    R = 150.0
    v = me.vertices[me.vertices[:, 1] < h.Y_PA + 0.01]; v = v[np.abs(v[:, 0]) < R]
    yc = float((v[:, 1] - np.sqrt(R * R - v[:, 0] ** 2)).min())
    ax.add_patch(matplotlib.patches.Circle((0, yc), R, fc="#d7bfa0", ec="#6e4b1f", alpha=0.6))
    # Gurt: um den Stamm, aussen an der Auflage, durch den Schlitz, quer im Spalt
    xa = h.ST_X1 + 1.0
    ang = np.linspace(math.radians(-90 + 0), math.radians(270), 200)
    tx = math.degrees(math.asin(min(1.0, xa / (R + 1))))
    th = np.linspace(math.radians(90 - tx), math.radians(90 + tx - 360), 300)
    gx, gy = (R + 1.5) * np.cos(th), yc + (R + 1.5) * np.sin(th)
    ax.plot(gx, gy, color="#2e86c1", lw=3)
    for sx in (-1, 1):
        ax.plot([sx * (R + 1.5) * math.sin(math.radians(tx)), sx * xa, sx * xa, sx * h.ST_X0, -sx * h.ST_X0][:4],
                [yc + (R + 1.5) * math.cos(math.radians(tx)), h.Y_OA, h.SCHLITZ_Y, h.SCHLITZ_Y][:4], color="#2e86c1", lw=3)
    ax.plot([-h.ST_X0, h.ST_X0], [h.SCHLITZ_Y, h.SCHLITZ_Y], color="#2e86c1", lw=3)
    ax.text(0, h.SCHLITZ_Y + 6, "Spannset quer im Spalt (vor der Platte)", ha="center", fontsize=10, color="#1f618d")
    ax.text(0, yc, "Baum Ø30 cm", ha="center", fontsize=11, color="#6e4b1f")
    ax.set_xlim(-200, 200); ax.set_ylim(yc - 170, 60); ax.set_axis_off()
    ax.set_title("Gurtweg: um den Stamm → aussen an der Auflage → Schlitz links → quer im Spalt → Schlitz rechts", fontsize=11)
    fig.text(0.99, 0.01, MW, ha="right", color="#b00", fontsize=9)
    fig.savefig(os.path.join(ziel, "Halter_hinten_4_Gurtweg.png"), bbox_inches="tight"); plt.close(fig)
    print("Bilder nach", ziel, flush=True)


def main():
    args = sys.argv[1:]
    hpfad = args[args.index("--haube") + 1] if "--haube" in args else os.environ.get("HAUBE_STL", "")
    m = h.halter()
    me = h.to_trimesh(m)
    dev = h.geraet()
    erg = {"masse": h.masse(m), "bauraum": bauraum(me), "kollision": kollision(m, me, dev), "bewegt": bewegt(dev),
           "haube": haube(m, hpfad), "baeume": baeume(me), "ueberhang": ueberhang(me), "oeffnungen": oeffnungen(me), "band": band(m, me), "boden": boden(m),
           "festigkeit": festigkeit(), "fehler": FEHLER}
    print("Masse:", json.dumps(erg["masse"], ensure_ascii=False))
    if "--json" in args:
        with open(args[args.index("--json") + 1], "w", encoding="utf-8") as f:
            json.dump(erg, f, ensure_ascii=False, indent=1)
    if "--bilder" in args:
        bilder(m, dev=dev)
    print("FERTIG: %d Fehler" % len(FEHLER))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
