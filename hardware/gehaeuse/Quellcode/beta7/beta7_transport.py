"""MoveEye Gehäuse v7 BETA – Teil 34 Beta «Transporthaube ohne Laschen» (Entwurf 14.12.2026, NICHT gedruckt, NICHT freigegeben).

Entscheide des Besitzers 14.12.2026: 20:48 «Lass einfach die Laschen von der Haube weg.» – 20:49 Plan bestätigt: «Transporthaube
34 Beta ohne Laschen, sonst gleich wie v6. Im Modell prüfen, ob sie über die neuen Lüftungshauben passt. Lüftungsschlitze bleiben,
wo sie sind.»

Die Haube kommt aus dem v6-Quellcode (Quellcode/v6/haube6.py, bleibt Byte für Byte; hier nur gelesen): gleiche Schale, Rippen,
Klötze, Rille, Fenster, Stopfen 35, TPU-Streifen 36. Weg sind nur die zwei Laschen unter dem Rand (mit ihrem 45°-Joch) und die
Leisten-Stücke auf den Laschen: die runden Leisten laufen jetzt senkrecht bis zur Unterkante des Randes (z -70 im v6-Modell).

Koordinaten: gebaut wie v6 im Modell (x quer, y vorne, z oben, Pan-Achse x = y = 0), dann in die Unterteil-Koordinaten der Beta
(x ab Stirnwand innen nach hinten, y ab linker Wand innen, z ab Boden aussen): x_b = AX - y, y_b = AY + x, z_b = z + 151,3
(geprüft: Unterteil v6 im Modell z -151,28 … -63,31 / Netz 0 … 88,1; Deckel oben -57,3 / 94).

Änderung 14.12.2026 21:13 (Besitzer): Rand nur vorne 1,5 mm kürzer (Tropfleiste), vorderer TPU-Streifen 1,5 mm schmaler.
Beta-3 (Besitzer 29.12.2026 23:58, Punkt 9): die Rippe, die den Bügel 05 berührte (Unterteil-x 27 … 29), ist unten 1 mm kürzer.

    python3 beta7_transport.py              # STL (Einbau-Koordinaten) nach $BETA7_OUT
    python3 beta7_transport.py pruefen      # Aufsetzen, Luft, Band, Druckbett, Stopfen / TPU (Text)
    python3 beta7_transport.py bilder ZIEL  # Ansichten mit aufgesetzter Haube + Detail Band / Lüftungshaube
"""
import math
import os
import sys

import numpy as np
import manifold3d as mf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import beta7_teile as bt                                    # noqa: E402

sys.path.insert(1, bt.V6)
import haube6 as h6                                         # noqa: E402  (v6-Quelle, nur lesen)

Z_OFF = 151.3                                               # Modell (v6-glb) -> Unterteil-Koordinaten
# Besitzer 14.12.2026 21:13: «Bei der Haube kannst du auf die Kante etwas kürzen» -> Rand NUR VORNE 1,5 mm kürzer (stand auf der
# Tropfleiste der Stirnwand auf: Leiste bis Unterteil-z 82,1, Rand ab 81,3). Vorderer TPU-Streifen 36 entsprechend 1,5 mm schmaler.
VORNE_KUERZER = 1.5
# Beta-3 Punkt 9: Querrippe bei y 12 im Modell (Unterteil-x 27 … 29) stand bei y 80 … 82 / z 165 auf der Kante des Bügels 05 auf
RIPPE_KURZ_Y, RIPPE_KUERZER = 12.0, 1.0
BAND_XB = (bt.AX - h6.BAND_Y - h6.BAND_W / 2, bt.AX - h6.BAND_Y + h6.BAND_W / 2)   # Band in Unterteil-x: 75 … 85


# ======================= TEIL ======================================================================
def leisten_ohne_laschen():
    """wie haube6.leisten(), aber nur das senkrechte Stück an der Wand: von der Dachrundung bis zur Unterkante des Randes."""
    sols = []
    for sgn in (-1, 1):
        y0 = h6.BAND_Y + sgn * (h6.BAND_W / 2 + h6.BAND_LUFT + h6.LEISTE_R)
        for side in (-1, 1):
            xw = side * (h6.XO + 0.75)
            sols.append(h6._kapsel((xw, y0, h6.Z_TOP - h6.R - 2.0), (xw, y0, h6.Z_BOT + h6.LEISTE_R), h6.LEISTE_R))
    return sols


def rippen(xs, ys, Hd):
    """Rippen aus haube6, die Querrippe am Bügel 05 (Ebene y = RIPPE_KURZ_Y) unten RIPPE_KUERZER kürzer (oben endet sie im Dach)."""
    out = []
    for m in h6.ribs(xs, ys, Hd):
        b = m.bounding_box()
        kurz = abs(b[1] - (RIPPE_KURZ_Y - h6.RIB_T / 2)) < 1e-3 and abs(b[4] - (RIPPE_KURZ_Y + h6.RIB_T / 2)) < 1e-3
        out.append(m.translate([0, 0, RIPPE_KUERZER]) if kurz else m)
    return out


def haube_modell(mit_laschen=False):
    """wie haube6.build(); mit_laschen=True ergibt genau die v6-Haube (nur zur Kontrolle)."""
    if mit_laschen:
        return h6.build()[0]
    outer = h6.outer_solid()
    inner = h6.outer_solid(h6.WALL)
    shell = outer - inner
    P = h6.moving_cloud(); xs, ys, Hd = h6.heightmap(P)
    rb = mf.Manifold.batch_boolean(rippen(xs, ys, Hd), mf.OpType.Add) ^ inner
    lst = mf.Manifold.batch_boolean(leisten_ohne_laschen(), mf.OpType.Add) - inner
    pd = mf.Manifold.batch_boolean(h6.pads(), mf.OpType.Add) ^ inner
    plus = h6.rille()[1] ^ outer
    h = shell + plus + rb + pd
    h = h - h6.window_cut()
    h = h ^ h6.box3(-200, 200, -200, 200, h6.Z_BOT, 200)
    h = h - h6.box3(-200, 200, h6.YFI - 0.5, 200, h6.Z_BOT - 1, h6.Z_BOT + VORNE_KUERZER)   # nur vorne kürzer
    return h + lst


def nach_unterteil(m):
    """Modell (v6-glb, mm) -> Unterteil-Koordinaten der Beta (Drehung um z, keine Spiegelung)."""
    return m.transform([[0, -1, 0, bt.AX], [1, 0, 0, bt.AY], [0, 0, 1, Z_OFF]])


_C = {}
MULDEN_34 = [(5.0, 5.0), (5.0, 127.0), (80.0, 3.5), (80.0, 128.5)]


def teil_transporthaube():
    if "h" not in _C:
        # Beta-3: 4 Mulden, die Klötze standen 1,1 mm in den Köpfen der Deckelschrauben (schon in Beta-2)
        _C["h"] = bt.D(nach_unterteil(haube_modell()), *[bt.CZ(x, y, 93.0, 95.7, 6.5) for x, y in MULDEN_34])
    return _C["h"]


def teil_stopfen():
    """Stopfen 35 wie v6 (nur für Prüfung / Bilder)"""
    return nach_unterteil(h6.plug())


def tpu_streifen():
    """TPU-Streifen 36 wie v6: 4 Stück innen am Rand (Prüfkörper: Rahmen 1,2 mm innen an der Wand, Höhe wie v6); der vordere
    Streifen VORNE_KUERZER schmaler (bündig mit dem gekürzten Rand)."""
    hgt = -63.3 + 0.5 - h6.Z_BOT
    aussen = h6.box3(-h6.XI, h6.XI, h6.YBI, h6.YFI, h6.Z_BOT, h6.Z_BOT + hgt)
    innen = h6.box3(-h6.XI + h6.TPU_T, h6.XI - h6.TPU_T, h6.YBI + h6.TPU_T, h6.YFI - h6.TPU_T, h6.Z_BOT - 1, h6.Z_BOT + hgt + 1)
    r = (aussen - innen) - h6.box3(-200, 200, h6.YFI - h6.TPU_T - 0.01, 200, h6.Z_BOT - 1, h6.Z_BOT + VORNE_KUERZER)
    return nach_unterteil(r)


# ======================= PRÜFUNG ===================================================================
def _gehaeuse():
    """feste und bewegte Teile der Beta in Grundstellung -> {Name: Manifold}"""
    import beta7_pruefen as bp
    g = {"Unterteil (v7 Beta, mit Lüftungshauben)": bt.teil_unterteil(), "Deckel FT90M": bt.teil_deckel(),
         "Kammklemme / Füsse / Kabel": bt.v6_manifold("g_base"), "Drehteller / Bügel": bt.v6_manifold("g_pan")}
    hv, hf = bt.sg90_netz("kopf"); sv, sf = bt.sg90_netz("sd")
    g["Kopf SG90"] = bt.aus_netz(bt.kipp_nach_welt(hv), hf)
    g["Seitendeckel SG90"] = bt.aus_netz(bt.kipp_nach_welt(sv), sf)
    g["Lampen / Halter / Kamera (Kippgruppe v6)"] = bt.v6_manifold("g_tilt")
    _ = bp
    return g


def lueftungshauben():
    return {"links (Auslass)": bt.lueftungshaube(-1, *bt.AUS_HAUBE_X, bt.AUS_Z),
            "rechts (Einlass)": bt.lueftungshaube(+1, *bt.EIN_HAUBE_X, bt.EIN_Z)}


def aufsetzen(haube, teile, n=6000):
    """Haube senkrecht von oben: ein Punkt bleibt hängen, wenn senkrecht unter ihm Material der Haube liegt (wie haube6_check).
    -> {Teil: Anzahl Punkte}"""
    import trimesh
    v, f = bt.netz(haube)
    hm = trimesh.Trimesh(v, f, process=False)
    ri = trimesh.ray.ray_triangle.RayMeshIntersector(hm)
    lo, hi = hm.bounds
    out = {}
    for k, m in teile.items():
        tv, tf = bt.netz(m)
        tm = trimesh.Trimesh(tv, tf, process=False)
        P = np.vstack([tv, trimesh.sample.sample_surface(tm, n, seed=2)[0]])
        sel = np.all((P[:, :2] > lo[:2] - 0.1) & (P[:, :2] < hi[:2] + 0.1), axis=1) & (P[:, 2] > lo[2])
        q = P[sel]
        if not len(q):
            continue
        hit = ri.intersects_any(q - np.array([0, 0, 0.05]), np.tile([0.0, 0.0, -1.0], (len(q), 1)))
        if hit.any():
            out[k] = (int(hit.sum()), [round(float(a), 1) for a in q[hit].min(0)], [round(float(a), 1) for a in q[hit].max(0)])
    return out


def _yz_schnitt(m, x):
    return bt._perm(m, (1, 2, 0)).slice(float(x))            # (x, y, z) -> (y, z, x): Schnitt bei x, Umriss (y, z)


def band(haube, teile, schritt=0.5):
    """Gummiband quer (Unterteil-x 75 … 85): straff = konvexe Hülle aller Schnitte im Bandstreifen (Haube + Gehäuse).
    -> (Hülle als CrossSection, Befund je Seite)"""
    from shapely.geometry import Polygon, LineString, Point
    alle = [haube] + list(teile.values())
    xs = np.arange(BAND_XB[0], BAND_XB[1] + 1e-6, schritt)
    cs = None
    for x in xs:
        for m in alle:
            c = _yz_schnitt(m, x)
            cs = c if cs is None else cs + c
    hull = cs.hull()
    ring = np.array(hull.to_polygons()[0])
    ring_ls = LineString(np.vstack([ring, ring[:1]]))
    befund = {}
    for (nm, lh), seite in zip(lueftungshauben().items(), (-1, 1)):
        yw = -bt.WALL if seite < 0 else bt.LY + bt.WALL
        fz = bt.AUS_Z if seite < 0 else bt.EIN_Z
        zr = fz[1] + 1.5 + bt.HAUBE_T * math.sqrt(2) + 0.5
        hd = bt.HAUBE_D if seite < 0 else bt.EIN_HAUBE_D
        zp, zb, ya = zr - hd, fz[0] - bt.Z_LAB, yw + seite * hd
        kontakt_x = []
        stuecke = []
        for x in xs:
            pg = [Polygon(p) for p in _yz_schnitt(lh, x).to_polygons() if len(p) >= 3]
            if not pg:
                continue
            from shapely.ops import unary_union
            lp = unary_union(pg).buffer(0.15)
            seg = ring_ls.intersection(lp)
            if seg.length > 0.05:
                kontakt_x.append(float(x))
                stuecke.append(seg)
        if not stuecke:
            befund[nm] = dict(beruehrt=False)
            continue
        from shapely.ops import unary_union
        s = unary_union(stuecke)
        pts = np.array([c for g in getattr(s, "geoms", [s]) for c in g.coords])
        lage = []
        for y, z in pts:
            if abs(y - ya) < 0.4 and abs(z - zp) < 1.2:
                lage.append("Kante oben aussen (Dach → Aussenplatte)")
            elif abs(y - ya) < 0.4 and z < zp:
                lage.append("Aussenplatte (senkrecht)")
            elif z > zp:
                lage.append("Dachschräge 45°")
            else:
                lage.append("Unterkante")
        befund[nm] = dict(beruehrt=True, band_x=[min(kontakt_x), max(kontakt_x)], breite_mm=round(max(kontakt_x) - min(kontakt_x), 1),
                          laenge_mm=round(s.length, 1), y=[round(float(pts[:, 0].min()), 1), round(float(pts[:, 0].max()), 1)],
                          z=[round(float(pts[:, 1].min()), 1), round(float(pts[:, 1].max()), 1)], lage=sorted(set(lage)),
                          kante=dict(y=round(ya, 1), z=round(zp, 1)), unterkante_z=round(zb, 1))
    # wo liegt das Band sonst auf (Ecken der Hülle) – Seitenansicht links / rechts
    ecken = []
    for y, z in ring:
        best = None
        for k, m in [("Haube 34 Beta", haube)] + list(teile.items()):
            for x in (BAND_XB[0], (BAND_XB[0] + BAND_XB[1]) / 2, BAND_XB[1]):
                for p in _yz_schnitt(m, x).to_polygons():
                    if len(p) >= 3 and Polygon(p).exterior.distance(Point(y, z)) < 0.2:
                        best = k
                        break
                if best:
                    break
            if best:
                break
        ecken.append((round(float(y), 1), round(float(z), 1), best or "?"))
    return hull, befund, ecken


def luft(haube, teile):
    return {k: round(haube.min_gap(m, 15.0), 2) for k, m in teile.items()}


def druckbett(haube):
    import beta7_pruefen as bp
    d = bp.druck_lage(haube, [180, 0, 0])
    lo = d.bounding_box()
    g = [lo[3] - lo[0], lo[4] - lo[1], lo[5] - lo[2]]
    ua, uz = bp.ueberhang(d)
    return [round(a, 1) for a in g], ua, uz


def pruefen():
    import beta7_pruefen as bp
    txt = ["Teil 34 Beta – Transporthaube ohne Laschen (Entwurf, nicht gedruckt)", ""]
    h = teil_transporthaube()
    h6m = nach_unterteil(haube_modell(mit_laschen=True))
    st, tpu = teil_stopfen(), tpu_streifen()
    txt.append(f"Haube: {h.volume() / 1000:.1f} cm³ (v6 mit Laschen {h6m.volume() / 1000:.1f} cm³), geschlossen: "
               f"{h.status().name}, Geschlecht {h.genus()}")
    rest = (h6m - h)
    txt.append(f"  Unterschied v6 → Beta: {rest.volume():.0f} mm³ weg (Laschen + Leisten-Stücke), dazu "
               f"{(h - h6m).volume():.1f} mm³ neu (Leisten-Enden am Rand)")
    teile = _gehaeuse()
    teile_lh = dict(teile)
    for k, m in lueftungshauben().items():
        teile_lh["Lüftungshaube " + k] = m
    # 1 Aufsetzen + Luft
    txt += ["", "1 Aufsetzen senkrecht von oben (Kopf in Grundstellung) und kleinste Luft"]
    a = aufsetzen(h, teile)
    txt.append("  Aufsetzen: " + ("frei bis ganz unten" if not a else "HÄNGT an " + "; ".join(
        f"{k} ({n} Punkte, Bereich x {lo[0]}…{hi[0]}, y {lo[1]}…{hi[1]}, z {lo[2]}…{hi[2]})" for k, (n, lo, hi) in a.items())))
    for k, m in teile_lh.items():
        v = (h ^ m).volume()
        g = h.min_gap(m, 15.0)
        txt.append(f"  {k:45s} Überschneidung {v:7.1f} mm³   kleinste Luft {g:5.2f} mm" + ("  (> 15)" if g >= 15.0 else ""))
        if v > 0.1:
            bb = (h ^ m).bounding_box()
            txt.append(f"    -> Bereich x {bb[0]:.1f}…{bb[3]:.1f}, y {bb[1]:.1f}…{bb[4]:.1f}, z {bb[2]:.1f}…{bb[5]:.1f}")
    # Klötze (Auflage) auf dem Deckel
    pads = nach_unterteil(mf.Manifold.batch_boolean(h6.pads(), mf.OpType.Add) ^ h6.outer_solid(h6.WALL))
    txt.append(f"  Klötze ↔ Deckel FT90M: {pads.min_gap(teile['Deckel FT90M'], 5.0):.2f} mm (v6: 0,1 mm Auflage)")
    # 2 Band
    txt += ["", f"2 Gummiband quer bei Unterteil-x {BAND_XB[0]:.0f} … {BAND_XB[1]:.0f} (y -40 im v6-Modell), straff = konvexe Hülle"]
    _, bef, ecken = band(h, {k: teile[k] for k in ("Unterteil (v7 Beta, mit Lüftungshauben)", "Kammklemme / Füsse / Kabel",
                                                    "Deckel FT90M")})
    for k, b in bef.items():
        if not b["beruehrt"]:
            txt.append(f"  Lüftungshaube {k}: berührt das Band nicht")
        else:
            txt.append(f"  Lüftungshaube {k}: BERÜHRT – Band-x {b['band_x'][0]:.1f} … {b['band_x'][1]:.1f} ({b['breite_mm']} mm der 10 mm), "
                       f"Länge {b['laenge_mm']} mm, y {b['y'][0]}…{b['y'][1]}, z {b['z'][0]}…{b['z'][1]}; Lage: {', '.join(b['lage'])} "
                       f"(Kante bei y {b['kante']['y']}, z {b['kante']['z']}; Unterkante z {b['unterkante_z']})")
    txt.append("  Band liegt auf (Ecken der Hülle, je Teil von … bis, y / z):")
    lauf = []
    for y, z, k in ecken:
        if lauf and lauf[-1][0] == k:
            lauf[-1][2] = (y, z)
        else:
            lauf.append([k, (y, z), (y, z)])
    for k, a_, b_ in lauf:
        txt.append(f"    {k:42s} y {a_[0]:6.1f} z {a_[1]:6.1f}  …  y {b_[0]:6.1f} z {b_[1]:6.1f}")
    # 3 Druckbett
    g, ua, uz = druckbett(h)
    gs = sorted(g[:2])
    ok = gs[0] <= bp.BETT[0] and gs[1] <= bp.BETT[1] and g[2] <= bp.BETT[2]
    g6, ua6, _ = druckbett(h6m)
    txt += ["", f"3 Druckbett X2D 256 × 256 × 260: {g[0]} × {g[1]} × {g[2]} mm -> {'passt' if ok else 'PASST NICHT'}; "
                f"Überhang > 45° {ua:.0f} mm² (v6 mit Laschen {ua6:.0f} mm²), Dach unten, ohne Stützen wie v6"]
    # 4 Stopfen + TPU
    txt += ["", "4 Stopfen 35 (aus v6, unverändert) und TPU-Streifen 36 (vorderer Streifen 1,5 mm schmaler)"]
    txt.append(f"  Stopfen ∩ Haube {(st ^ h).volume():.2f} mm³ (Rastnasen 0,45 im Fenster wie v6), Stopfen ↔ Kopf SG90 "
               f"{st.min_gap(teile['Kopf SG90'], 15.0):.2f} mm, ↔ Kippgruppe {st.min_gap(teile['Lampen / Halter / Kamera (Kippgruppe v6)'], 15.0):.2f} mm")
    for k in ("Unterteil (v7 Beta, mit Lüftungshauben)", "Deckel FT90M"):
        i_ = tpu ^ teile[k]
        txt.append(f"  TPU-Rahmen ∩ {k}: {i_.volume():.2f} mm³, kleinste Luft {tpu.min_gap(teile[k], 5.0):.2f} mm")
        if i_.volume() > 0.1:
            bb = i_.bounding_box()
            txt.append(f"    -> Bereich x {bb[0]:.1f}…{bb[3]:.1f}, y {bb[1]:.1f}…{bb[4]:.1f}, z {bb[2]:.1f}…{bb[5]:.1f}")
    v6tub = bt.v6_manifold("01_tub")
    txt.append(f"  (Vergleich v6-Unterteil: TPU ∩ {(tpu ^ v6tub).volume():.2f} mm³, Haube ∩ {(h ^ v6tub).volume():.2f} mm³)")
    print("\n".join(txt))
    return txt


# ======================= BILDER ====================================================================
def bilder(ziel):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import beta7_bild as rb
    os.makedirs(ziel, exist_ok=True)
    h = teil_transporthaube()
    st = teil_stopfen()
    teile = _gehaeuse()
    hull, bef, _ = band(h, {k: teile[k] for k in ("Unterteil (v7 Beta, mit Lüftungshauben)", "Kammklemme / Füsse / Kabel",
                                                  "Deckel FT90M")})
    ring = hull.offset(1.0, mf.JoinType.Round) - hull
    bm = bt._perm(ring.extrude(BAND_XB[1] - BAND_XB[0]), (2, 0, 1)).translate([BAND_XB[0], 0, 0])
    GRAU, HELL, ORANGE, HAUBE, ROT, GRUEN = (0.62, 0.64, 0.67), (0.75, 0.77, 0.8), (0.91, 0.54, 0.16), (0.55, 0.7, 0.85), \
        (0.85, 0.15, 0.15), (0.3, 0.65, 0.35)
    lh = lueftungshauben()
    tub = teile["Unterteil (v7 Beta, mit Lüftungshauben)"]
    sz = [(tub, GRAU), (teile["Deckel FT90M"], HELL), (teile["Kammklemme / Füsse / Kabel"], GRAU), (h, HAUBE), (st, (0.4, 0.55, 0.75)),
          (bm, ROT)] + [(m, GRUEN) for m in lh.values()]
    S = [(*bt.netz(m), c) for m, c in sz]
    TITEL = "MoveEye Gehäuse v7 BETA – Teil 34 Beta Transporthaube ohne Laschen – Entwurf, nicht gedruckt"

    def bild(name, titel, ansichten, unter):
        n = len(ansichten)
        fig = plt.figure(figsize=(7.2 * n, 6.6))
        for i, (az, el, t, bb) in enumerate(ansichten):
            img = rb.render(S, az, el, W=760, H=640, bbox=bb)
            ax = fig.add_axes([i / n, 0.08, 1 / n, 0.82]); ax.imshow(img); ax.set_axis_off(); ax.set_title(t, fontsize=11)
        fig.text(0.01, 0.985, titel, fontsize=13, weight="bold", va="top")
        fig.text(0.01, 0.03, unter, fontsize=9, va="bottom")
        fig.text(0.99, 0.005, TITEL, ha="right", va="bottom", fontsize=7, color="#b00")
        p = os.path.join(ziel, name)
        fig.savefig(p, dpi=100); plt.close(fig)
        print(" ", p, flush=True)

    bb = ([-15, -20, -3], [175, 152, 210])
    leg = "Blau: Haube 34 Beta + Stopfen 35 · Grün: Lüftungshauben (v7 Beta) · Rot: Gummiband (straff gerechnet, Band-x 75–85)"
    bild("01_vorne.png", "Haube 34 Beta aufgesetzt – von vorne", [(180, 0, "vorne", bb)], leg)
    bild("02_seite.png", "Haube 34 Beta aufgesetzt – Seiten", [(-90, 0, "links (Auslass)", bb), (90, 0, "rechts (Einlass)", bb)], leg)
    bild("03_schraeg.png", "Haube 34 Beta aufgesetzt – schräg", [(-140, 22, "vorne links", bb), (-40, 22, "vorne rechts", bb)], leg)
    dl = ([60, -16, 25], [100, 8, 92]); dr = ([60, 124, 50], [100, 148, 92])
    bild("04_detail_band_lueftung.png", "Detail Gummiband ↔ Lüftungshaube (ohne Laschen)",
         [(-150, 10, "links (Auslass) schräg vorne", dl), (-90, 0, "links von der Seite", dl),
          (-30, 10, "rechts (Einlass) schräg vorne", dr), (90, 0, "rechts von der Seite", dr)], leg)
    # Schnitt durch die Bandebene (x 80)
    fig, axs = plt.subplots(1, 2, figsize=(13, 6.6))
    H = np.array(hull.to_polygons()[0])
    for ax, (yl, t) in zip(axs, (((-18, 14), "links (Auslass)"), ((118, 150), "rechts (Einlass)"))):
        for m, c in ((tub, "#9aa0a6"), (h, "#8cb2d9"), (teile["Deckel FT90M"], "#c8ccd0")):
            for pg in _yz_schnitt(m, 80.0).to_polygons():
                pg = np.array(pg); ax.fill(pg[:, 0], pg[:, 1], color=c, ec="k", lw=0.5)
        ax.plot(np.r_[H[:, 0], H[:1, 0]], np.r_[H[:, 1], H[:1, 1]], color="r", lw=2, label="Band (straff)")
        ax.set_xlim(*yl); ax.set_ylim(25, 100); ax.set_aspect("equal"); ax.grid(alpha=0.3); ax.set_title(t + " – Schnitt Band-Mitte x 80")
        ax.set_xlabel("y (mm)"); ax.set_ylabel("z (mm)")
    axs[0].legend(loc="upper right")
    fig.text(0.99, 0.005, TITEL, ha="right", va="bottom", fontsize=7, color="#b00")
    p = os.path.join(ziel, "05_schnitt_bandebene.png"); fig.savefig(p, dpi=100); plt.close(fig); print(" ", p)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "pruefen":
        pruefen()
    elif cmd == "bilder":
        bilder(sys.argv[2] if len(sys.argv) > 2 else "/tmp/transport34")
    else:
        os.makedirs(bt.OUT, exist_ok=True)
        v, f = bt.netz(teil_transporthaube())
        import trimesh
        p = os.path.join(bt.OUT, "MoveEye_v7-Beta_34_Transporthaube_ohne_Laschen.stl")
        trimesh.Trimesh(v, f, process=False).export(p)
        print(p)
