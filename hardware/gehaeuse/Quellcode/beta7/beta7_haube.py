"""MoveEye Gehäuse v7 BETA – Regenhaube (Teil 42), Variante A (Besitzer 13.12.2026 22:58 / 22:59, Beta-Start 14.12.2026 19:16).

Entscheide (offen.md, wörtlich dort): Dachrand rundum gleich weit um die Drehachse (R ca. 115 mm), hinten bis über das Unterteil;
Seiten teils geschlossen, Öffnung rechteckig mit gerundeten Ecken (Lampenkasten links, Kopf rechts von vorne); Schwenken mind.
±45° / Neigen ±20° frei; Dach ganz oben, nach hinten auslaufend; alles gross gerundet (R 20–30); Tropfkanten: Dach umlaufend,
Haubenrand rundum, Öffnungs-Unterkante schräg nach aussen; ohne Stützen druckbar (Dach unten, umgedreht); Lüftungsschlitze frei.

Form (je Richtung θ um die Pan-Achse ein Profil in der Ebene (ρ, z), Ecken mit Radien verrundet):
  Schürze senkrecht über dem Deckelrand (z 84 … 95, 0,8 Luft) -> schräg auf r ≥ R_MITTE (z 110, frei über dem Bügel) ->
  senkrecht -> unter 45° nach aussen bis zum Dachrand (R_RAND, z = Z_RAND(θ): vorne höher, hinten tiefer) -> Dach unter 45°
  nach innen bis zur ebenen Dachfläche Z_DACH (liegt beim Druck auf dem Bett). Wand T_WAND.
Befestigung: 4 Laschen unten (x 20 / 145, beide Seiten) mit M3 in Einpressmuttern seitlich im Unterteil (Dome in beta7_teile).

    python3 beta7_haube.py           # STL + Masse (in Einbau-Koordinaten des Unterteils)
"""
import math
import os
import sys

import numpy as np
import manifold3d as mf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import beta7_teile as bt                                    # noqa: E402

AX, AY = bt.AX, bt.AY
T_WAND = 2.4
LUFT = 0.8                                                  # Schürze innen ↔ Unterteil / Deckel aussen
Z_UNTEN, Z_SCHUERZE, Z_MITTE = 84.0, 95.0, 110.0
R_MITTE_INNEN = 74.0                                        # ab z 110 innen mind. so weit von der Achse (Hülle ±45/±20: r 62–69)
R_RAND = 115.0                                              # Dachrand um die Drehachse (Variante A)
RAND_HINTEN = 5.0                                           # hinten: so weit über das Unterteil
Z_RAND_VORNE, Z_RAND_HINTEN = 190.0, 175.0
Z_DACH = 211.0                                              # ebene Dachfläche (aussen); innen 208,6 > Hülle 204
TROPF_LIPPE = 3.0                                           # Tropfkante am Dachrand (nach unten)
FENSTER_Y = (6.0, 131.0)                                    # Öffnung (Grundstellung): Lampenkasten y 90–127, Kopf 11,5–75
FENSTER_Z = (120.0, 182.0)                                  # unten: Unterkante Kopf/Lampenkasten (122) - 2; oben: unter dem Rand
FENSTER_R = 16.0
LASCHEN_X = (20.0, 145.0)
LASCHE_B, LASCHE_Z = 14.0, 80.0                             # Breite, Mitte der Schraube (Dom im Unterteil)
N_THETA = 240
RADIEN = {"p1": 6.0, "p2": 15.0, "p3": 25.0, "rand": 0.0, "dach": 3.0}


# ---------------- Umrisse ----------------
def _koerper_r(theta, off):
    """Abstand Achse -> Umriss Unterteil/Deckel aussen (x -2,5 … 163, y -2,5 … 134,5, R 6) + off, in Richtung theta."""
    x0, x1, y0, y1, r = -bt.WALL - off, bt.LX + bt.WALL_REAR + off, -bt.WALL - off, bt.LY + bt.WALL + off, 6.0 + off
    c, s = math.cos(theta), math.sin(theta)
    lo, hi = 0.0, 400.0
    for _ in range(50):                                    # Bisektion: Punkt innerhalb der gerundeten Box?
        m = (lo + hi) / 2
        px, py = AX + c * m, AY + s * m
        qx = max(x0 + r - px, 0.0, px - (x1 - r)); qy = max(y0 + r - py, 0.0, py - (y1 - r))
        inside = (x0 <= px <= x1) and (y0 <= py <= y1) and math.hypot(qx, qy) <= r
        lo, hi = (m, hi) if inside else (lo, m)
    return lo


def _rand_umriss():
    """Dachrand: konvexe Hülle aus Kreis R_RAND um die Achse und den hinteren Ecken des Unterteils + RAND_HINTEN."""
    pts = [(AX + R_RAND * math.cos(a), AY + R_RAND * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 361)]
    rr = 6.0 + RAND_HINTEN
    for cy, sy in ((-bt.WALL + 6.0, -1), (bt.LY + bt.WALL - 6.0, 1)):
        cx = bt.LX + bt.WALL_REAR - 6.0
        for a in np.linspace(0, math.pi / 2, 20):
            pts.append((cx + rr * math.cos(a), cy + sy * rr * math.sin(a)))
    from scipy.spatial import ConvexHull
    P = np.array(pts)
    h = P[ConvexHull(P).vertices]
    return h


def _strahl_polygon(theta, poly):
    c, s = math.cos(theta), math.sin(theta)
    best = None
    n = len(poly)
    for i in range(n):
        ax_, ay_ = poly[i][0] - AX, poly[i][1] - AY
        bx_, by_ = poly[(i + 1) % n][0] - AX, poly[(i + 1) % n][1] - AY
        ex, ey = bx_ - ax_, by_ - ay_
        den = c * ey - s * ex
        if abs(den) < 1e-12:
            continue
        t = (ax_ * ey - ay_ * ex) / den
        u = (ax_ * s - ay_ * c) / den
        if t > 0 and -1e-9 <= u <= 1 + 1e-9:
            best = t if best is None else max(best, t)
    return best


def _smax(a, b, k=8.0):
    return 0.5 * (a + b + math.sqrt((a - b) ** 2 + k * k))


# ---------------- Profil ----------------
def _verrunden(pts, radien, n=10):
    """Polylinie mit Tangential-Bögen an den inneren Punkten (Radius je Punkt, 0 = Ecke bleibt)."""
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        p0, p1, p2 = np.array(pts[i - 1]), np.array(pts[i]), np.array(pts[i + 1])
        r = radien[i - 1]
        d1, d2 = p1 - p0, p2 - p1
        l1, l2 = np.linalg.norm(d1), np.linalg.norm(d2)
        if r <= 0 or l1 < 1e-6 or l2 < 1e-6:
            out.append(tuple(p1)); continue
        u1, u2 = d1 / l1, d2 / l2
        cosw = float(np.clip(np.dot(u1, u2), -1, 1))
        w = math.acos(cosw)                                 # Knickwinkel
        if w < 1e-3:
            out.append(tuple(p1)); continue
        tl = min(r * math.tan(w / 2), 0.45 * l1, 0.45 * l2)
        r = tl / math.tan(w / 2)
        a, b = p1 - u1 * tl, p1 + u2 * tl
        crs = u1[0] * u2[1] - u1[1] * u2[0]
        nrm = np.array([-u1[1], u1[0]]) * (1 if crs > 0 else -1)
        c = a + nrm * r
        a0 = math.atan2(*(a - c)[::-1]); a1 = math.atan2(*(b - c)[::-1])
        da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        for k in range(n + 1):
            ang = a0 + da * k / n
            out.append((c[0] + r * math.cos(ang), c[1] + r * math.sin(ang)))
    out.append(pts[-1])
    return out


def _resample(pl, n):
    pl = np.array(pl, float)
    seg = np.linalg.norm(np.diff(pl, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    t = np.linspace(0, s[-1], n)
    return np.column_stack([np.interp(t, s, pl[:, 0]), np.interp(t, s, pl[:, 1])])


def profil(theta, rand):
    """äussere Profillinie (ρ, z) von unten bis zum Rand der Dachfläche; dazu innen (um T_WAND versetzt)."""
    rb = _koerper_r(theta, LUFT + T_WAND)
    rm = _smax(rb, R_MITTE_INNEN + T_WAND)
    rt = _strahl_polygon(theta, rand)
    zr = 0.5 * (Z_RAND_VORNE + Z_RAND_HINTEN) + 0.5 * (Z_RAND_HINTEN - Z_RAND_VORNE) * math.cos(theta)
    d45 = max(rt - rm, 0.5)
    p3z = min(zr - d45, zr - 1.0)
    p3z = max(p3z, Z_MITTE + 2.0)
    # Schürze senkrecht, dann höchstens 45° nach aussen (die Innenseite zeigt beim Druck – Dach unten – nach unten)
    p1z = max(Z_UNTEN + 0.5, min(Z_SCHUERZE, Z_MITTE - (rm - rb)))
    p2z = max(Z_MITTE, p1z + (rm - rb))
    p3z = max(p3z, p2z + 2.0)
    pts = [(rb, Z_UNTEN), (rb, p1z), (rm, p2z), (rm, p3z), (rt, zr), (rt - (Z_DACH - zr), Z_DACH), (0.0, Z_DACH)]
    pl = _verrunden(pts, [RADIEN["p1"], RADIEN["p2"], RADIEN["p3"], RADIEN["rand"], RADIEN["dach"]])
    pl = [p for p in pl if not (p[1] >= Z_DACH - 1e-6 and p[0] < rt - (Z_DACH - zr) - 1.0)]   # Dachfläche separat
    return np.array(pl), rt, zr


def _versatz(pl, t):
    """Polylinie (ρ, z) um t nach innen versetzen (rechte Normale der Laufrichtung zeigt nach aussen)."""
    d = np.gradient(pl, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-12
    nrm = np.column_stack([d[:, 1], -d[:, 0]])
    return pl - t * nrm


def _loft(sections, thetas):
    """geschlossener Körper aus N Schnitten (je ein geschlossenes Polygon (ρ, z) mit gleicher Punktzahl) rund um die Achse."""
    N, M = len(sections), len(sections[0])
    V = np.zeros((N, M, 3))
    for j, (sec, th) in enumerate(zip(sections, thetas)):
        V[j, :, 0] = AX + sec[:, 0] * math.cos(th)
        V[j, :, 1] = AY + sec[:, 0] * math.sin(th)
        V[j, :, 2] = sec[:, 1]
    F = []
    for j in range(N):
        jn = (j + 1) % N
        for i in range(M):
            ii = (i + 1) % M
            a, b, c, d = j * M + i, jn * M + i, jn * M + ii, j * M + ii
            F += [(a, b, c), (a, c, d)]
    v = V.reshape(-1, 3)
    f = np.array(F)
    tri = v[f]
    vol = np.einsum("ij,ij->i", tri[:, 0], np.cross(tri[:, 1], tri[:, 2])).sum()
    if vol < 0:
        f = f[:, ::-1]
    return bt.aus_netz(v, f)


def haube_roh():
    rand = _rand_umriss()
    thetas = np.linspace(0, 2 * math.pi, N_THETA, endpoint=False)
    secs, dach_aussen, dach_innen, lippen = [], [], [], []
    M = 160
    for th in thetas:
        pl, rt, zr = profil(th, rand)
        pl = _resample(pl, M)
        inn = _versatz(pl, T_WAND)
        inn[0, 1] = pl[0, 1]                                # unten waagrecht abschliessen
        inn[-1, 1] = Z_DACH - T_WAND
        sec = np.vstack([pl, inn[::-1]])
        secs.append(sec)
        dach_aussen.append(pl[-1, 0] + 0.6)
        dach_innen.append(inn[-1, 0])
        # Tropfkante am Dachrand: Dachlinie (45°) 1 mm über den Rand hinaus, dann TROPF_LIPPE senkrecht nach unten, unten 45°
        # zurück zur Wand -> scharfe Abrisskante, beim Druck (Dach unten) überall ≤ 45°
        lippen.append(np.array([(rt - 6.0, zr + 6.0), (rt + 1.0, zr - 1.0), (rt + 1.0, zr - 1.0 - TROPF_LIPPE),
                                (rt - 1.5 - 1.0, zr - 1.5 - 1.0), (rt - 6.0, zr - 6.0 + 2.0)]))
    schale = _loft(secs, thetas)
    poly = [(AX + r * math.cos(t), AY + r * math.sin(t)) for r, t in zip(dach_aussen, thetas)]
    dach = mf.Manifold.extrude(mf.CrossSection([poly]), T_WAND).translate([0, 0, Z_DACH - T_WAND])
    lippe = _loft(lippen, thetas)
    return bt.U(schale, dach, lippe)


def fenster_schneider():
    """Öffnung rechteckig mit gerundeten Ecken, von vorne (−x), nach aussen 45° nach unten geschert (Unterkante schräg nach
    aussen = Tropfkante und druckbar)."""
    y0, y1 = FENSTER_Y
    z0, z1 = FENSTER_Z
    r = FENSTER_R
    cs = mf.CrossSection.square([y1 - y0 - 2 * r, z1 - z0 - 2 * r]).translate([y0 + r, z0 + r]).offset(r, mf.JoinType.Round)
    m = mf.Manifold.extrude(cs, 120.0)                       # (y, z, w)
    v, f = bt.netz(m)
    w = v[:, 2]
    x = -w + 5.0                                             # w 0 … 120 -> x 5 … -115
    yy = v[:, 0]
    zz = v[:, 1] + np.minimum(x - (-30.0), 0.0)              # vor x -30 nach aussen 45° nach unten
    nv = np.column_stack([x, yy, zz])
    return bt.aus_netz(nv, f[:, ::-1])


def laschen():
    """4 Laschen an der Schürze nach unten (z bis LASCHE_Z - 6), Loch Ø 3,4 auf der Dom-Achse des Unterteils."""
    out, cut = [], []
    for x in LASCHEN_X:
        for side in (-1, 1):
            if side < 0:
                yi = -bt.WALL - LUFT
                lasche = bt.B(x - LASCHE_B / 2, x + LASCHE_B / 2, yi - T_WAND, yi, LASCHE_Z - 6.0, Z_UNTEN + 2.0)
            else:
                yi = bt.LY + bt.WALL + LUFT
                lasche = bt.B(x - LASCHE_B / 2, x + LASCHE_B / 2, yi, yi + T_WAND, LASCHE_Z - 6.0, Z_UNTEN + 2.0)
            out.append(lasche)
            cut.append(bt.CY(x, LASCHE_Z, -20.0 if side < 0 else bt.LY - 5, 5.0 if side < 0 else bt.LY + 20.0, 3.4, 32))
    return out, cut


def teil_regenhaube():
    h = haube_roh()
    l, c = laschen()
    h = bt.U(h, *l)
    return bt.D(h, fenster_schneider(), *c)


def dome_unterteil():
    """Dome M3 (Einpressmutter, Loch Ø 4 × 6,7) innen an der linken / rechten Wand für die Laschen, 45°-Keil darunter."""
    add, cut = [], []
    for x in LASCHEN_X:
        for side in (-1, 1):
            if side < 0:
                y0, y1 = -0.3, 7.0
                add.append(bt.CY(x, LASCHE_Z, y0, y1, 8.0, 40))
                add.append(bt.hull(bt.CY(x, LASCHE_Z - 0.5, y0, y1, 7.0, 24), bt.B(x - 3.5, x + 3.5, -0.3, 0.0, LASCHE_Z - 4 - 7.5, LASCHE_Z - 4 - 7.4)))
                cut.append(bt.CY(x, LASCHE_Z, -bt.WALL - 1, 6.7 - bt.WALL + 0.01, 4.0, 32))
            else:
                y0, y1 = bt.LY - 7.0, bt.LY + 0.3
                add.append(bt.CY(x, LASCHE_Z, y0, y1, 8.0, 40))
                add.append(bt.hull(bt.CY(x, LASCHE_Z - 0.5, y0, y1, 7.0, 24), bt.B(x - 3.5, x + 3.5, bt.LY, bt.LY + 0.3, LASCHE_Z - 4 - 7.5, LASCHE_Z - 4 - 7.4)))
                cut.append(bt.CY(x, LASCHE_Z, bt.LY - 6.7 + bt.WALL - 0.01, bt.LY + bt.WALL + 1, 4.0, 32))
    return add, cut


if __name__ == "__main__":
    m = teil_regenhaube()
    print(m.status(), m.genus(), round(m.volume() / 1000, 1), "cm3", [round(x, 1) for x in m.bounding_box()])
