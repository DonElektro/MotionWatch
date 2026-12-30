"""MoveEye Gehäuse v7 BETA – Regenhaube (Teil 42), NEU nach der abgemachten Skizze A (Besitzer 14.12.2026 20:13 / 20:14 / 20:39 / 20:42).

Neu 14.12. 21:29 (Skizze Haube42_Skizze_neu.png, freigegeben): Dachkante ca. 20 mm über dem Kopf, Haube ca. 155 mm hoch; Sicht frei
nur noch Schwenken ±45°, Neigen −20° … +5° (nach oben gekürzt, Besitzer 21:21); unteres Dach nicht.
Entscheide (wörtlich im Auftrag): symmetrisch links/rechts; Grundkonzept / Silhouette wie Skizze A, nicht haargenau; Dachrand rundum
gleich weit (R 115 um die Drehachse, hinten bis 5 mm über das Unterteil); vorne Dach weit vorstehend wie ein Mützenschild, darunter
seitlich OFFEN; hinten grosser Bogen vom Dach hinunter zur hinteren Gehäusekante; Seitenwangen nach unten schmaler (Trompete);
alles gross gerundet (R 20–30), keine fixen Winkel; Tropfkanten am Dachrand und unten am Gehäuse; ohne Stützen druckbar;
Ausschnitt so, dass bei Schwenken ±45° / Neigen −20 … +5° die Sichtkegel von Kamera und Wärmebild frei sind.

Form (je Richtung θ um die Pan-Achse ein Profil in der Ebene (ρ, z); θ = 0 hinten (+x), θ = 180° vorne (−x)):
  Schürze senkrecht über dem Deckelrand (z 84 … 96, 0,8 Luft, unten Tropfnase) -> schräg auf r ≥ R_MITTE (frei für Kopf / Bügel)
  -> senkrecht -> unter β (≤ 40°) nach aussen bis zum Dachrand (R_RAND, Höhe Z_RAND(θ): vorne hoch, hinten tief, mit Tropflippe)
  -> vom Rand senkrecht hoch und in grossem Bogen nach innen (hinten) bzw. kurz unter ≥ 45° (vorne) bis zur Dachfläche.
  Dachfläche eben, DACH_NEIGUNG nach hinten geneigt (Wasser läuft nach hinten ab; beim Druck liegt sie auf dem Bett).
  Seiten: vor X_AUSSCHNITT ist alles unter dem Dachrand weg (Sichtkegel), der Ring läuft dort unter 45° aus (druckbar).
Die nötige Höhe des Dachrands vorne kommt aus den Sichtkegeln (sicht_*), nicht aus der Skizze – siehe Bericht / beta7_pruefen.py.
Befestigung: Gummiband «Variante A» (Besitzer 14.12. 23:51): bei x 96 … 106 durch je einen Schlitz 12 × 6 in den Wangen knapp über
dem Rahmen, innen quer über den Deckel, aussen unter dem Boden durch; Dachkante rundum geschlossen. 6 Auflagen auf dem Deckel ohne
Schrauben (2 hinten, 2 an den Wangen beim Schlitz, 2 vorne am U-Teil).
U-Teil vorne (Teil 45, Besitzer 14.12. 23:26): Schürze vor x 68 als eigenes Teil, Stoss schräg geschäftet 1:1,3, je Seite innen ein
Steg auf dem Deckel; 4 Kunststoffschrauben 3 × 10 (2 je Seite, x 72 / 82, z 105, waagrecht von aussen durch die Haubenwand Ø 3,4
in den Steg, Kernloch Ø 2,5) – die einzigen Schrauben; unten 45°-Abrisskante statt Tropfnase (Druck auf der Stirnfläche liegend).
Beta-3 (Besitzer 29.12.2026 23:58): Bandhaken mit rundem Schlitzende (Halbkreis R 5,5) und dickerer Wand aussen, Auflage dahinter
höher und länger; U-Teil 45 vorne und an den Ecken aussen dicker, Mulden für 2 Deckelschrauben. Festigkeit (geschätzte Lasten): U-Teil
und Bandhaken erreichen in PETG Faktor 2 kurz (Haken 40 N), der Haken dauernd (15 N / 50 °C) nur knapp 1: Band beim Lagern abnehmen.

    python3 beta7_haube.py           # STL-Kennzahlen (in Einbau-Koordinaten des Unterteils)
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
Z_UNTEN, Z_RING = 84.0, 96.0                                # Schürze (deckt die Teilungsfuge z 86)
R_MITTE_INNEN = 74.0                                        # ab der Schräge innen mind. so weit von der Achse (Hülle Kopf r ≤ 69,3)
R_RAND = 115.0                                              # Dachrand um die Drehachse (Variante A)
RAND_HINTEN = LUFT + T_WAND                                           # hinten: so weit über das Unterteil
DACH_NEIGUNG = 2.0                                          # Grad, Dachfläche nach hinten fallend (Ablauf; Druck: Fläche aufs Bett)
Z_DACH_VORNE = 242.0                                        # Dachfläche aussen über dem vorderen Rand (x = AX − R_RAND)
# Höhe des Dachrands (Nase) je Richtung θ (Grad, 0 hinten, 180 vorne). Skizze (Besitzer 14.12. 21:29): Dachkante ca. 20 mm über
# dem Kopf (Kopf oben z ~203), vorne und seitlich gleich hoch; Haube ca. 155 mm hoch. Sicht frei bei Schwenken ±45°, Neigen −20 … +5°
# für Kamera und Wärmebild (Unterkante Tropflippe = Rand − 3,3 über der Hüllfläche); Lampe weiss oben leicht angeschnitten.
RAND_Z = [(0.0, 100.0), (28.0, 108.0), (36.0, 150.0), (48.0, 190.0), (62.0, 215.0), (75.0, 227.0), (180.0, 227.0)]
# Besitzer 15.12. 07:36 Rücken «A»: hinten kein vorstehendes Dach – der Dachrand läuft hinten in den Rücken (Bogen ab dem Rahmen,
# oben auf die Druckgrenze begrenzt); vorne / seitlich Dachrand R 115 auf z 227 wie bisher.
X_AUSSCHNITT = 68.0                                         # Seiten offen vor x 68 (Sichtkegel bis x 64,9 + 3)
AUSSCHNITT_BOGEN = (0.0, 250.0)                             # Kante senkrecht (Band hinter dem Kopf auf geschlossener Wange)
TROPF_LIPPE = 3.0                                           # Tropfkante am Dachrand (nach unten)
BAND_X = (104.0, 114.0)                                     # Gummiband 10 mm in der Mulde der Bandhaken (Besitzer 15.12. 07:42 / 07:44)
HAKEN_Z = (133.0, 139.0)                                    # Haken: Schlitz von der Wangen-Vorderkante nach hinten (offen nach vorne)
MULDE_Z = 128.0                                             # Mulde am hinteren Ende, 5 mm tiefer: Band fällt hinein
HAKEN_R = 2.5
# Beta-3 (Besitzer 29.12.2026 23:58, Punkt 2): Schlitzende als echter Halbkreis (R = halbe Höhe der Mulde = 5,5, Ende x 120), Wand
# rund um den Schlitz aussen aufgedickt (8 mm und bis zum Rahmen hinunter, Besitzer 30.12.2026 01:10, Vorschlag A: 5 mm rund um den Schlitz hielt nur halb so viel). Die rohe Wand ist hier nur
# 1,5 … 2,4 mm dick, weil T_WAND im Profil radial zur Drehachse gemessen ist, die Wange aber schräg dazu steht; HAKEN_WAND gilt
# darum quer zur Wange (y), nicht radial.
HAKEN_WAND = 8.0
HAKEN_RAND = 9.0                                            # volle Dicke so weit rund um den Schlitz
HAKEN_AUSLAUF = 6.0                                         # danach auf dieser Länge auf die rohe Wand auslaufend (druckbar, keine Kerbe)
HAKEN_UNTEN = (95.0, 135.0, 94.0)                          # Verstärkung unter dem Schlitz: x von, x bis, z bis (Rahmen)
AUFLAGE_LUFT = 0.2                                          # Auflagen: so viel über dem Deckel (wie der Steg des U-Teils)
N_THETA = 360
M_PROFIL = 420
R_BOGEN_HINTEN = 45.0                                       # (frühere Fassung, nicht mehr benutzt)
UEBERSTAND_HINTEN = 0.0                                     # (06:37-Fassung: 60) – Rücken A: kein Überstand
HINTEN_WINKEL = (35.0, 70.0)
RUECKEN_RAND = (26.0, 36.0)                                 # θ: bis hier Dachrand = Rahmen hinten, ab da R 115 (dazwischen glatt)
RUECKEN_E = 50.0                                            # Rücken: so weit (waagrecht) reicht der Bogen vom Rand ins Dach (höchstens)
RUECKEN_X = 122.0                                           # Rücken geht hinten bei x 122 in die Dachfläche über (gerade Linie)
WANGE_KANTE = (55.0, 120.0)                                 # Wangen-Vorderkante: Viertelellipse ab (x 68, z 104), Breite, Höhe
RHO_ENDE = 25.0                                             # Profile enden hier auf der Dachfläche; die Mitte schliesst eine Scheibe
UEBERHANG_REGEL = 47.0                                      # Grad gegen die Dachflächen-Normale (Druckrichtung) + 2° Reserve
DRUCK_DREHUNG = [0.0, 180.0 - DACH_NEIGUNG, 0.0]            # Dachfläche nach unten aufs Bett

TA = math.tan(math.radians(DACH_NEIGUNG))
N_P = np.array([math.sin(math.radians(DACH_NEIGUNG)), 0.0, math.cos(math.radians(DACH_NEIGUNG))])   # Normale der Dachfläche


def z_dach(x):
    """Dachfläche aussen (eben, nach hinten fallend)."""
    return Z_DACH_VORNE - TA * (x - (AX - R_RAND))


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
    return P[ConvexHull(P).vertices]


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


def rand_z(theta):
    """Höhe der Randnase in Richtung theta (glatt, symmetrisch)."""
    from scipy.interpolate import PchipInterpolator
    t = abs(math.degrees(math.atan2(math.sin(theta), math.cos(theta))))
    a, z = zip(*RAND_Z)
    return float(PchipInterpolator(a, z)(t))


# ---------------- Druckregel (Überhang gegen die Dachflächen-Normale) ----------------
def _winkel_min(f, lo=0.0, hi=89.0):
    """kleinster Winkel w in [lo, hi] mit f(w) <= cos(UEBERHANG_REGEL) (f fällt in w)."""
    g = math.cos(math.radians(UEBERHANG_REGEL))
    if f(math.radians(hi)) > g:
        return hi
    for _ in range(40):
        m = 0.5 * (lo + hi)
        lo, hi = (m, hi) if f(math.radians(m)) > g else (lo, m)
    return hi


def bevel_min(theta):
    """kleinste Steigung (Grad gegen waagrecht) einer nach aussen fallenden Dachschräge in Richtung theta."""
    c = math.cos(theta)
    return _winkel_min(lambda g: math.sin(g) * c * N_P[0] + math.cos(g) * N_P[2])


def flare_max(theta):
    """grösster Winkel (gegen senkrecht) einer nach oben ausgestellten Wand in Richtung theta (Innenfläche schaut beim Druck
    nach unten)."""
    c = math.cos(theta)
    g = math.cos(math.radians(UEBERHANG_REGEL))
    lo, hi = 0.0, 89.0
    for _ in range(40):
        m = 0.5 * (lo + hi)
        b = math.radians(m)
        val = -math.cos(b) * c * N_P[0] + math.sin(b) * N_P[2]
        lo, hi = (m, hi) if val <= g else (lo, m)
    return lo


# ---------------- Profil ----------------
def _verrunden(pts, radien, n=12):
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
    keep = np.concatenate([[True], seg > 1e-9])
    pl = pl[keep]
    seg = np.linalg.norm(np.diff(pl, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    t = np.linspace(0, s[-1], n)
    return np.column_stack([np.interp(t, s, pl[:, 0]), np.interp(t, s, pl[:, 1])])


def _glatt(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def profil(theta, rand):
    """-> (Wand, Dach, Rand ρ, Rand z): Wand = Profillinie (ρ, z) von der Schürze bis in die Dachscheibe; Dach = Profillinie der
    Dachscheibe vom Rand (Nase) über die gerundete Kante bis zur Dachfläche bei RHO_ENDE. Die Dachscheibe ist rundum geschlossen
    (Rand R 115, hinten +5); hinten läuft die Wand schräg nach innen an die Dachunterseite (Besitzer 15.12. 06:37)."""
    c = math.cos(theta)
    ra = _koerper_r(theta, LUFT + T_WAND)                  # Schürze aussen
    rm = _smax(ra, R_MITTE_INNEN + T_WAND)
    t_deg = abs(math.degrees(math.atan2(math.sin(theta), c)))
    rt = max(_strahl_polygon(theta, rand), ra)              # Dachrand: Kreis R 115 + hinten Schürze aussen (stufenlos)
    zp = lambda r: z_dach(AX + r * c)                      # noqa: E731  Dachfläche aussen bei Radius r
    zr = min(rand_z(theta), zp(rt) - 4.5)                  # Rand mind. 4,5 unter der Dachfläche (Lippe bleibt darunter)
    # Dachscheibe / Rücken: vom Rand senkrecht hoch, Bogen nach innen bis zur Steigung g (Druckregel, oben 45° + Neigung),
    # dann Dachfläche. Kleiner Höhenunterschied: Kreisbogen; grosser (Rücken): Viertelellipse, waagrecht höchstens RUECKEN_E.
    drop = zp(rt) - zr
    g = math.radians(max(bevel_min(theta) + 1.0, 30.0))
    fe = math.pi / 2 - g
    R = drop / (math.sin(fe) - TA * c * (1.0 - math.cos(fe)))
    # Breite E des Bogens (waagrecht): vorne Kreisbogen, hinten so, dass der Übergang auf der Linie x = RUECKEN_X liegt; dazwischen
    # stetig (weiches Maximum) -> von oben keine Stufe / Kerbe. Höchstens drop/2,5 (sonst über der Druckgrenze).
    E_kreis = R * (1 - math.cos(fe))
    E_linie = rt - (RUECKEN_X - AX) / c if c > 0.05 else -99.0
    E = _smax(E_kreis, min(E_linie, RUECKEN_E), 6.0)
    E = min(E, (zp(rt - E) - zr) / 2.3)
    dz = zp(rt - E) - zr
    tg = math.tan(g)
    lo, hi = 1e-3, math.pi / 2 - 1e-3                      # E·tg·tanφ·sinφ = dz·(1 − cosφ)
    for _ in range(60):
        m = 0.5 * (lo + hi)
        lo, hi = (lo, m) if E * tg * math.tan(m) * math.sin(m) > dz * (1 - math.cos(m)) else (m, hi)
    ph = 0.5 * (lo + hi)
    ea, eb = E / (1 - math.cos(ph)), dz / math.sin(ph)
    bogen = [(rt - ea * (1 - math.cos(a)), zr + eb * math.sin(a)) for a in np.linspace(0, ph, 60)]
    pe = (RHO_ENDE, zp(RHO_ENDE))
    dach = bogen[:-1] + _verrunden([bogen[-2], bogen[-1], pe], [3.0])[1:]
    dach = np.array(dach)
    # Wand: Schürze -> Schräge -> senkrecht -> hinten schräg nach innen an die Dachunterseite, seitlich Trompete bis zum Rand
    bk = math.radians(min(43.0, flare_max(theta) - 1.0))
    p1 = (ra, Z_RING)
    p2 = (rm, Z_RING + (rm - ra) / math.tan(bk))
    t = abs(math.degrees(math.atan2(math.sin(theta), c)))
    ov = UEBERSTAND_HINTEN * (1.0 - _glatt((t - HINTEN_WINKEL[0]) / (HINTEN_WINKEL[1] - HINTEN_WINKEL[0])))
    rw = rt - ov
    if ov < 0.5:
        p4 = (rt, zr)
    else:
        zo = float(np.interp(rw, dach[::-1, 0], dach[::-1, 1]))   # Dachscheibe aussen bei rw
        p4 = (rw, zo - T_WAND + 0.8)                              # endet in der Scheibe
    if p4[0] >= rm:
        bw = math.radians(min(40.0, flare_max(theta) - 2.0))      # Trompete nach aussen
        z3 = p4[1] - (p4[0] - rm) / math.tan(bw)
    else:
        lw = math.radians(min(40.0, 90.0 - bevel_min(theta) - 1.0))   # schräg nach innen (Aussenfläche ≥ Druckgrenze)
        z3 = p4[1] - (rm - p4[0]) / math.tan(lw)
    z3 = max(z3, p2[1] + 1.0)
    wand = np.array(_verrunden([(ra, Z_UNTEN), p1, p2, (rm, z3), p4], [6.0, 15.0, 250.0], n=40))
    return wand, dach, rt, zr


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


_ROH = {}


def haube_roh():
    if "m" in _ROH:
        return _ROH["m"]
    rand = _rand_umriss()
    thetas = np.linspace(0, 2 * math.pi, N_THETA, endpoint=False)
    secs, lippen, nasen, schneid, mitte, flach = [], [], [], [], [], []
    dsecs = []
    for th in thetas:
        wand, dach, rt, zr = profil(th, rand)
        rk = float(dach[np.argmax(dach[:, 1] >= z_dach(AX + dach[:, 0] * math.cos(th)) - 0.05), 0])   # Beginn der ebenen Dachfläche
        flach.append((AX + rk * math.cos(th), AY + rk * math.sin(th)))
        pl = _resample(wand, M_PROFIL)
        inn = _versatz(pl, T_WAND)
        inn[0] = (pl[0, 0] - T_WAND, pl[0, 1])              # unten waagrecht abschliessen
        secs.append(np.vstack([pl, inn[::-1]]))
        dl = _resample(dach, 160)
        di = _versatz(dl, T_WAND)
        di[-1] = (dl[-1, 0], dl[-1, 1] - T_WAND / math.cos(math.radians(DACH_NEIGUNG)))
        di[0] = (dl[0, 0] - T_WAND * 0.7, dl[0, 1])
        dsecs.append(np.vstack([dl, di[::-1]]))
        xm, ym = AX + (RHO_ENDE + 10.0) * math.cos(th), AY + (RHO_ENDE + 10.0) * math.sin(th)
        mitte += [(xm, ym, z_dach(xm)), (xm, ym, z_dach(xm) - T_WAND / math.cos(math.radians(DACH_NEIGUNG)))]
        # Tropfkante am Dachrand: 1,2 mm über die Nase hinaus, TROPF_LIPPE senkrecht nach unten, innen 45° zurück
        lippen.append(np.array([(rt - 1.5, zr + 3.0), (rt + 1.2, zr - 0.3), (rt + 1.2, zr - 0.3 - TROPF_LIPPE),
                                (rt - 1.0, zr - 0.3 - TROPF_LIPPE + 2.2)]))
        # Tropfnase unten an der Schürze (aussen, oben 45°)
        ra = pl[0, 0]
        nasen.append(np.array([(ra - 1.0, Z_UNTEN), (ra + 1.8, Z_UNTEN), (ra + 1.8, Z_UNTEN + 1.2), (ra - 1.0, Z_UNTEN + 4.6)]))
        # Schneider für die offenen Seiten: alles unter der Tropflippe (Rand − 6) – wird mit dem Seiten-Prisma geschnitten
        schneid.append(np.array([(1.0, 60.0), (rt + 25.0, 60.0), (rt + 25.0, zr - 6.0), (1.0, zr - 6.0)]))
    schale = bt.U(_loft(secs, thetas), _loft(dsecs, thetas))
    scheibe = mf.Manifold.hull_points(mitte)
    lippe = _loft(lippen, thetas)
    nase = _loft(nasen, thetas)
    _ROH["m"] = (bt.U(schale, scheibe, lippe, nase), _loft(schneid, thetas))
    _ROH["flach"] = flach
    return _ROH["m"]


# Wangen-Vorderkante (Besitzer 15.12. 08:41): Seitenöffnung nur so gross wie die Sichtkegel (Kamera, Wärmebild, Lampen bei
# Schwenken ±45°, Neigen −20 … +5°) + 3 mm. Hüllfläche gerechnet (Sichtkegel ∩ Wand, grösstes x je Höhe) + 3, geglättet; oben läuft
# die Kante als grosser Bogen nach vorne in den Dachrand (Wange -> Dach).
KANTE_TAB = [(96.0, 68.0), (104.0, 68.0), (112.0, 67.8), (122.0, 65.9), (132.0, 63.9), (142.0, 61.6), (152.0, 60.2), (162.0, 60.3),
             (172.0, 60.9), (182.0, 60.8), (190.0, 60.3), (196.0, 58.9), (202.0, 56.0), (207.0, 52.0), (211.0, 45.0),
             (215.0, 36.0), (218.0, 28.0), (220.5, 20.0), (222.0, 8.0), (224.0, -40.0)]
SICHT_RAND = 3.0


def x_ausschnitt(z):
    """Wangen-Vorderkante x(z): unter der U-Teil-Oberkante x 68 (Stoss), darüber Hüllfläche der Sichtkegel + SICHT_RAND."""
    from scipy.interpolate import PchipInterpolator
    zt, xt = zip(*KANTE_TAB)
    return float(PchipInterpolator(zt, xt, extrapolate=True)(min(max(z, zt[0]), zt[-1])))


def seiten_schneider():
    """Prisma (x, z) quer über die ganze Breite: vor der Hinterkante x_ausschnitt(z); unten läuft der Ring unter 45° aus
    (beim Druck wächst er so ohne Stütze aus der Wand)."""
    zs = np.concatenate([[Z_RING], np.linspace(U_OBEN, 224.0, 120)])
    kante = [(x_ausschnitt(z), z) for z in zs]
    poly = [(X_AUSSCHNITT - (Z_RING - Z_UNTEN + 1.0) / 1.3, Z_UNTEN - 1.0)] + kante + [(-200.0, 224.0), (-200.0, Z_UNTEN - 1.0)]
    poly = [(x, z) for x, z in poly]
    return bt._prisma(poly, -150.0, 300.0, "y")


def _haken_schlitz():
    """Umriss des Schlitzes (x, z), geschlossenes Polygon: von vorne offen, Mulde 5 mm tiefer mit Ecken R 2,5, Ende Halbkreis."""
    z0, z1 = HAKEN_Z
    r = (z1 - MULDE_Z) / 2                                  # Halbkreis über die ganze Höhe der Mulde
    xe, ze = BAND_X[1] + 0.5, MULDE_Z + r                   # Mittelpunkt: das Band liegt ganz auf dem geraden Muldenboden
    xm, xf = BAND_X[0] - 3.0, x_ausschnitt(z1) - 15.0
    bogen = [(xe + r * math.cos(a), ze + r * math.sin(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 49)]
    cs = mf.CrossSection([[(xf, z0), (xm, z0), (xm, MULDE_Z)] + bogen + [(xf, z1)]])
    rund = mf.JoinType.Round
    cs = cs.offset(-HAKEN_R, rund, 2.0, 96).offset(HAKEN_R + 2.0, rund, 2.0, 96).offset(-2.0, rund, 2.0, 96)
    cs = cs + mf.CrossSection([[(xf - 20, z0), (xf + 5, z0), (xf + 5, z1), (xf - 20, z1)]])
    return max(cs.to_polygons(), key=len)


def _wand_yy(x, z):
    """rohe Haubenwand links bei Höhe z: (y aussen, y innen) für alle x (Feld)."""
    x = np.asarray(x, float)
    ya, yi = np.full(len(x), np.inf), np.full(len(x), -np.inf)
    for pg in haube_roh()[0].slice(float(z)).to_polygons():
        a = np.array(pg); b = np.roll(a, -1, axis=0)
        for (x0, y0), (x1, y1) in zip(a, b):
            if min(y0, y1) > AY or abs(x1 - x0) < 1e-9:
                continue
            m = (x >= min(x0, x1)) & (x <= max(x0, x1))
            y = y0 + (y1 - y0) * (x[m] - x0) / (x1 - x0)
            ya[m], yi[m] = np.minimum(ya[m], y), np.maximum(yi[m], y)
    return ya, yi


def _haken_anteil(x, z):
    """1 = volle Dicke HAKEN_WAND (bis HAKEN_RAND um den Schlitz), 0 = rohe Wand, dazwischen linear."""
    import shapely
    d = shapely.distance(shapely.Polygon(_haken_schlitz()), shapely.points(np.asarray(x, float), np.asarray(z, float)))
    a = np.clip((HAKEN_RAND + HAKEN_AUSLAUF - d) / HAKEN_AUSLAUF, 0.0, 1.0)
    x, z = np.asarray(x, float), np.asarray(z, float)          # dazu das Feld unter dem Schlitz bis zum Rahmen (HAKEN_UNTEN)
    x0, x1, zu = HAKEN_UNTEN
    d = np.hypot(np.maximum(np.maximum(x0 - x, x - x1), 0.0), np.maximum(zu - z, 0.0))
    return np.maximum(a, np.where(z < MULDE_Z, np.clip(1.0 - d / HAKEN_AUSLAUF, 0.0, 1.0), 0.0))


def haken_verstaerkung():
    """Beta-3 Punkt 2: linke Wange rund um den Schlitz und darunter bis zum Rahmen aussen auf HAKEN_WAND aufgedickt (innen bleibt sie, wie sie ist)."""
    rand = HAKEN_RAND + HAKEN_AUSLAUF + 1.5
    xs = np.arange(50.0, BAND_X[1] + 6.0 + rand + 0.1, 0.5)
    zs = np.arange(HAKEN_UNTEN[2] - HAKEN_AUSLAUF - 1.5, HAKEN_Z[1] + rand + 0.1, 0.5)
    nx, nz = len(xs), len(zs)
    V = np.zeros((2, nz, nx, 3))
    for k, z in enumerate(zs):
        ya, yi = _wand_yy(xs, z)
        w = _haken_anteil(xs, np.full(nx, z))
        V[:, k, :, 0], V[:, k, :, 2] = xs, z
        V[0, k, :, 1] = (1.0 - w) * (ya + 0.3) + w * (yi - HAKEN_WAND)      # aussen (ohne Anteil 0,3 in der Wand versteckt)
        V[1, k, :, 1] = yi - 0.4                                            # innen in der Wand
    nr = np.arange(2 * nz * nx).reshape(2, nz, nx)
    F = []

    def viereck(a, b, c, d):
        F.extend(np.stack([a, b, c], -1).reshape(-1, 3)); F.extend(np.stack([a, c, d], -1).reshape(-1, 3))
    o, i = nr
    viereck(o[:-1, :-1], o[:-1, 1:], o[1:, 1:], o[1:, :-1])
    viereck(i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:])
    viereck(o[0, :-1], i[0, :-1], i[0, 1:], o[0, 1:]); viereck(o[-1, :-1], o[-1, 1:], i[-1, 1:], i[-1, :-1])
    viereck(o[:-1, 0], o[1:, 0], i[1:, 0], i[:-1, 0]); viereck(o[:-1, -1], i[:-1, -1], i[1:, -1], o[1:, -1])
    return bt.aus_netz(V.reshape(-1, 3), np.array(F))


def _kante_innen():
    """Fläche der Wange (x, z) ohne Schlitz, um den halben Randwulst nach innen versetzt: ihr Rand ist die Mittellinie des Wulsts
    (Vorderkante unten -> um den Schlitz -> Vorderkante oben, in einem Zug, Ecken R 2,5)."""
    zs = np.linspace(U_OBEN - 10.0, 230.0, 260)
    wange = mf.CrossSection([[(x_ausschnitt(z), z) for z in zs][::-1] + [(300.0, zs[0]), (300.0, zs[-1])]])
    if wange.area() <= 0:
        wange = mf.CrossSection([[(x_ausschnitt(z), z) for z in zs] + [(300.0, zs[-1]), (300.0, zs[0])]])
    return (wange - mf.CrossSection([_haken_schlitz()])).offset(-WULST_D / 2, mf.JoinType.Round, 2.0, 96)


def band_haken():
    """Bandhaken je Wange (Besitzer 15.12. 07:42 / 07:44, Beta-3 29.12.2026): Schlitz von der Wangen-Vorderkante nach hinten (Band von
    vorne einschieben), am hinteren Ende Mulde 5 mm tiefer, Schlitzende Halbkreis. Geschnitten wird 2,5 mm grösser als der fertige
    Schlitz; der Randwulst (randwulst_haube) füllt bis auf das Mass auf, so sind alle Kanten am Band voll gerundet."""
    fenster = mf.CrossSection([[(40.0, MULDE_Z - 8.0), (BAND_X[1] + 14.0, MULDE_Z - 8.0), (BAND_X[1] + 14.0, HAKEN_Z[1] + 8.0),
                                (40.0, HAKEN_Z[1] + 8.0)]])
    weg = fenster - _kante_innen()
    links = bt._perm(mf.Manifold.extrude(weg, 22.0), (0, 2, 1)).translate([0, -24.0, 0])      # (x, z, y) -> (x, y, z), y -24 … -2
    return [links, _spiegel(links)]


def _auflage(x0, x1, ya, yb, hoch):
    """Auflage auf dem Deckel (AUFLAGE_LUFT darüber) von der Wand bei ya nach innen bis yb, oben 45° zur Wand hoch (ohne Stützen)."""
    z0 = bt.LIDTOP + AUFLAGE_LUFT
    t = abs(yb - ya)
    return bt.hull(bt.B(x0, x1, ya, yb, z0, z0 + 2.5), bt.B(x0, x1, ya, ya + (0.4 if yb > ya else -0.4), z0, z0 + 2.5 + t + hoch))


def auflagen_haube():
    """Besitzer 14.12. 23:45 / 23:51: 2 Nasen hinten innen (Ecken, neben der Kammklemme) und 2 Auflagen innen an den Wangen direkt
    hinter dem Bandschlitz – liegen auf dem Deckel, keine Schrauben."""
    yi = -bt.WALL - LUFT                                    # Schürze innen links
    xr = bt.LX + bt.WALL_REAR + LUFT                         # Schürze innen hinten
    out = []
    for y0, y1 in ((12.0, 22.0), (bt.LY - 22.0, bt.LY - 12.0)):     # hinten: x nach innen, Keil zur Rückwand
        z0 = bt.LIDTOP + AUFLAGE_LUFT
        out.append(bt.hull(bt.B(xr - 8.0, xr + 0.3, y0, y1, z0, z0 + 2.5), bt.B(xr - 0.1, xr + 2.0, y0, y1, z0, z0 + 2.5 + 8.0)))
    # Wange links, hinter dem Band; Beta-3: 13 statt 8 mm lang und 5 mm höher (stützt die Wand unter dem Bandhaken)
    a = _auflage(BAND_X[1] + 3.0, BAND_X[1] + 16.0, yi - 1.7, yi + 7.5, 6.0)
    out += [a, _spiegel(a)]
    return out


WULST_D = 5.0                                               # Randwulst an freien Kanten: 5 mm dick, Vollrundung R 2,5


def _kapselkette(pts, d=WULST_D, pts2=None):
    """Wulst entlang einer Punktfolge (3D): Kugeln Ø d, je zwei als Hülle verbunden; mit pts2 (zweite Folge) flachrund dazwischen."""
    r = d / 2
    kug = [[mf.Manifold.sphere(r, 20).translate(list(map(float, p))) for p in q] for q in (pts, pts2 or [])]
    n = len(pts)
    return mf.Manifold.batch_boolean([mf.Manifold.batch_hull([m for k in kug if k for m in k[i:i + 2]]) for i in range(n - 1)],
                                     mf.OpType.Add)


def randwulst_haube():
    """Randwulst (5 mm, R 2,5) an der Wangen-Vorderkante und rund um den Bandhaken in einem Zug, beide Seiten (Besitzer 15.12. 08:41).
    In der Verstärkung am Haken ist er flachrund und beidseits bündig mit der dicken Wand, sonst mittig auf der rohen Wand."""
    rand = max(_kante_innen().to_polygons(), key=len)
    rand = np.vstack([rand, rand[:1]])
    lang = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(rand, axis=0), axis=1))])
    tt = np.linspace(0.0, lang[-1], int(lang[-1] / 0.8), endpoint=False)
    P = np.column_stack([np.interp(tt, lang, rand[:, 0]), np.interp(tt, lang, rand[:, 1])])
    ok = (P[:, 0] < 200.0) & (P[:, 1] >= U_OBEN) & (P[:, 1] <= 219.0)
    k = int(np.argmin(ok))                                 # Kette beim ersten weggelassenen Punkt aufschneiden
    P = np.roll(P, -k, axis=0)[np.roll(ok, -k)]
    w = _haken_anteil(P[:, 0], P[:, 1])
    pts, pts2 = [], []
    for (x, z), a in zip(P, w):
        ya, yi = (float(q[0]) for q in _wand_yy([x], z))
        if math.isfinite(ya):
            m = (1.0 - a) * 0.5 * (ya + yi)
            pts.append((x, m + a * (yi - WULST_D / 2), z))
            pts2.append((x, m + a * (yi - HAKEN_WAND + WULST_D / 2), z))
    links = _kapselkette(pts, WULST_D, pts2)
    return [links, _spiegel(links)]


def _hohlraeume_fuellen(m, max_ecken=200):
    """winzige eingeschlossene Hohlräume (Rechenreste an Loft-Nähten) mit ihrer eigenen Hülle füllen."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    v, f = bt.netz(m)
    e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    k, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(v), len(v))), directed=False)
    zu = [mf.Manifold.hull_points(v[lab == i].tolist()) for i in range(k) if 4 <= (lab == i).sum() <= max_ecken]
    return bt.U(m, *zu) if zu else m


def _ohne_bohrungen():
    if "ohne" not in _ROH:
        h, schneid = haube_roh()
        v = haken_verstaerkung()
        h = bt.D(bt.U(h, v, _spiegel(v)), schneid ^ seiten_schneider())
        h = bt.D(bt.U(h, *auflagen_haube()), *band_haken())
        h = bt.U(h, *randwulst_haube())
        h = _hohlraeume_fuellen(h)
        teile = h.decompose()                               # Splitter ohne Volumen (Schnittkanten) weglassen
        _ROH["ohne"] = max(teile, key=lambda t: t.volume()) if len(teile) > 1 else h
    return _ROH["ohne"]


def teil_regenhaube():
    return bt.D(_ohne_bohrungen(), *u_schrauben_loecher(U_LOCH_HAUBE, -14.0, -3.0))


# ---------------- U-Teil vorne (Teil 45) ----------------
U_STOSS = X_AUSSCHNITT                                      # Stoss an der Wangen-Vorderkante (Ring geschäftet 1:1,3)
U_OBEN = 104.0                                              # U-Teil 20 mm hoch (Besitzer 15.12. 00:00, Skizze U_Teil_20mm.png)
U_SCHRAUBEN = ((77.0, 101.0), (87.0, 98.0))                # Kunststoffschraube 3 × 10, waagrecht von aussen, versetzt (Handskizze)
U_LOCH_HAUBE, U_KERNLOCH = 3.4, 2.5
U_STEG_Y = (0.0, 6.0)                                       # Steg innen (linke Seite), steht auf dem Deckel (z 94,2)
U_STEG_X, U_STEG_Z = (64.0, 90.0), (94.2, 106.0)
U_SCHAEFT_LUFT = 0.6
# Beta-3 (Besitzer 29.12.2026 23:58, Punkt 3): Front und Ecken aussen dicker (ganze Front gleich dick: Druckfläche), an den Seiten bis
# x 29 auf 2,4 auslaufend; innen unverändert. Bestätigt rund 4,5, gebaut 5,0 (4,5 rechnet sich mit Faktor 1,75, 5,0 mit 2,0).
U_DICKE = 5.0
U_KAPPE_H = 5.0                                             # Höhe der Kappe am Übergang Schürze -> Steg (Beta-2: 2,8)
U_DICK_X = (3.5, 29.0)                                      # volle Dicke bis hier (Ende der Ecke), 2,4 ab hier
# Beta-3 (Punkt 12): Mulden im Steg für die Köpfe der Deckelschrauben (80 / 3,5) und (80 / 128,5): Kopf Ø 5,5, z 92,2 … 95,2
U_MULDE = (80.0, 3.5, 6.5, 1.5)                             # x, y (links), Ø, Tiefe ab Unterkante Steg


def _spiegel(m):
    return m.mirror([0, 1, 0]).translate([0, bt.LY, 0])


def u_schrauben_loecher(d, y0, y1):
    c = [bt.CY(x, z, y0, y1, d, 24) for x, z in U_SCHRAUBEN]
    return c + [_spiegel(m) for m in c]


def u_auflage_vorne():
    """Auflage vorne innen bei der linken Ecke (Besitzer 23:45 / 23:49), neben der Deckelschraube (5, 5); rechts gespiegelt."""
    zA = bt.LIDTOP + AUFLAGE_LUFT
    xi = -bt.WALL - LUFT
    return bt.hull(bt.B(xi - 0.3, xi + 0.3, 10.0, 20.0, zA, U_OBEN), bt.B(xi - 0.3, xi + 8.0, 10.0, 20.0, zA, zA + 1.8))


def alle_auflagen():
    a = u_auflage_vorne()
    return bt.U(*auflagen_haube(), a, _spiegel(a))


def u_wulst_oben():
    """Randwulst oben am U-Teil (5 mm, R 2,5): aussen bündig (Druckfläche bleibt eben), nach innen über den Deckelrand."""
    thetas = np.linspace(math.radians(80), math.radians(280), 160)
    pts = []
    for th in thetas:
        r = _koerper_r(th, LUFT + T_WAND - WULST_D / 2)
        x, y = AX + r * math.cos(th), AY + r * math.sin(th)
        if x <= U_STOSS + 1.0:
            pts.append((x, y, U_OBEN - WULST_D / 2))
    links = [p for p in pts if p[1] < AY]
    rechts = [p for p in pts if p[1] >= AY]
    pts = sorted(links, key=lambda p: -p[0]) + sorted(rechts, key=lambda p: p[0])
    return _kapselkette(pts)


def u_dicke(theta):
    """Wandstärke der Schürze in Richtung theta (aussen dicker: Front und Ecken U_DICKE, Seiten auslaufend auf T_WAND)."""
    x = AX + _koerper_r(theta, LUFT + T_WAND) * math.cos(theta)
    return T_WAND + (U_DICKE - T_WAND) * min(1.0, max(0.0, (U_DICK_X[1] - x) / (U_DICK_X[1] - U_DICK_X[0])))


def u_mulden():
    x, y, d, t = U_MULDE
    m = bt.CZ(x, y, U_STEG_Z[0] - 1.0, U_STEG_Z[0] + t, d, 48)
    return [m, _spiegel(m)]


def teil_u_vorne():
    """Schürze vorne (vor dem Stoss) mit 45°-Abrisskante unten, je Seite Kappe + Steg (wachsen unter 45°, Druck auf der
    Stirnfläche liegend ohne Stützen), Anlage am Steg folgt genau der Haubenwand; Kernlöcher für die Schrauben."""
    if "u" in _ROH:
        return _ROH["u"]
    thetas = np.linspace(0, 2 * math.pi, N_THETA, endpoint=False)
    secs = []
    for th in thetas:
        ri, ra = _koerper_r(th, LUFT), _koerper_r(th, LUFT + u_dicke(th))
        secs.append(np.array([(ri, Z_UNTEN + T_WAND), (ri, U_OBEN), (ra, U_OBEN), (ra, Z_UNTEN)]))   # unten innen hoch (Seiten 45°, Front flacher)
    ring = _loft(secs, thetas) ^ bt.B(-60.0, U_STOSS, -60.0, 200.0, 0.0, 200.0)
    y0, y1 = U_STEG_Y
    z0, z1 = U_STEG_Z
    kappe = bt.hull(bt.B(U_STOSS - 12.0, U_STOSS - 11.9, -bt.WALL - LUFT - T_WAND, -bt.WALL - LUFT, z0, U_OBEN),
                    bt.B(U_STEG_X[0], U_STOSS, -bt.WALL - LUFT - T_WAND, y1, z0, z0 + U_KAPPE_H))
    steg = bt.hull(bt.B(U_STEG_X[0], U_STEG_X[0] + 0.1, y0, y1, z0, z0 + U_KAPPE_H), bt.B(U_STEG_X[0] + 10.0, U_STEG_X[1], y0, y1, z0, z1))
    anlage = bt.hull(bt.B(U_STOSS + 0.6, U_STEG_X[1], -10.0, y0 + 0.1, 96.5, U_OBEN),
                     bt.B(U_STOSS + 0.6, U_STEG_X[1], y0 - 0.1, y0 + 0.1, 94.6, U_OBEN))
    seite = bt.U(kappe, steg, anlage)
    # Auflage vorne innen bei der Ecke (Besitzer 23:45 / 23:49), neben der Deckelschraube (5, 5): von der Schürze nach hinten
    seite = bt.U(seite, u_auflage_vorne())
    seite = bt.U(seite, u_wulst_oben())
    zt = Z_RING + 0.4
    schaeft = bt._prisma([(U_STOSS - (zt - (Z_UNTEN - 1.0)) / 1.3 - U_SCHAEFT_LUFT, Z_UNTEN - 1.0), (U_STOSS + 60.0, Z_UNTEN - 1.0),
                          (U_STOSS + 60.0, zt), (U_STOSS - U_SCHAEFT_LUFT, zt)], -50.0, -bt.WALL - LUFT + 0.3, "y")
    u = bt.D(bt.U(ring, seite, _spiegel(seite)), schaeft, _spiegel(schaeft), _ohne_bohrungen(),
             *u_schrauben_loecher(U_KERNLOCH, -8.0, 8.0), *u_mulden())
    _ROH["u"] = max(u.decompose(), key=lambda t: t.volume())
    return _ROH["u"]


def schrauben_modell():
    """4 Kunststoffschrauben 3 × 10 (Kopf Ø 5,6 × 2,5 aussen an der Haubenwand) – nur für Bilder / Prüfung."""
    s = []
    for x, z in U_SCHRAUBEN:
        s += [bt.CY(x, z, -9.6, -7.1, 5.6, 24), bt.CY(x, z, -7.2, 2.8, 3.0, 16)]
    return bt.U(*s, *[_spiegel(m) for m in s])


def band_modell(dicke=1.0):
    """Gummiband (straff): Hülle aus Unterteil, Deckel und Haube bis zum Muldenboden der Bandhaken; liegt in der Mulde, innen
    gerade quer über den Deckel, aussen zur Bodenkante, unter dem Boden durch."""
    h = teil_regenhaube()
    tub, lid = bt.teil_unterteil(), bt.v6_manifold("02_lid")
    pts = []
    for x in np.linspace(BAND_X[0], BAND_X[1], 5):
        for m, zmax in ((tub, 999.0), (lid, 999.0), (h, MULDE_Z + 0.01)):
            for pg in bt._perm(m, (1, 2, 0)).slice(float(x)).to_polygons():          # (y, z) bei x
                pts += [tuple(map(float, q)) for q in pg if q[1] <= zmax]
    from scipy.spatial import ConvexHull
    P = np.array(pts)
    hp = P[ConvexHull(P).vertices]
    cs = mf.CrossSection([hp.tolist()])
    ring = cs.offset(dicke, mf.JoinType.Round) - cs
    band = mf.Manifold.extrude(ring, BAND_X[1] - BAND_X[0])               # (y, z, x) -> (x, y, z)
    band = bt._perm(band, (2, 0, 1)).translate([BAND_X[0], 0, 0])
    return band, hp


# ---------------- Sichtkegel ----------------
# Kipp-Koordinaten wie v6 (Kippachse im Ursprung, x nach vorne, y quer, z hoch); Spitze = Mitte der Linse vorne (Modell v6:
# cam3, therm, lens_w, lens_ir), Öffnungswinkel (waagrecht, senkrecht), Durchmesser der Öffnung.
SENSOREN = {
    "Kamera": ((18.0, -16.5, 14.5), (66.0, 41.0), 8.0),          # Camera Module 3 NoIR
    "Wärmebild": ((19.0, -16.5, -15.5), (90.0, 66.0), 8.0),      # Thermal-90 (Hersteller 90 × 66)
    "Lampe weiss": ((13.8, -60.2, 17.0), (66.0, 41.0), 20.0),    # ANNAHME: Lichtkegel = Bildfeld der Kamera
    "Lampe IR": ((13.8, -60.2, -17.0), (66.0, 41.0), 20.0),
}
SICHT_SCHWENK = (-45.0, -30.0, -15.0, 0.0, 15.0, 30.0, 45.0)
SICHT_NEIGEN = (-20.0, -10.0, 0.0, 5.0)          # Besitzer 14.12. 21:21: Sicht nach oben gekürzt
SICHT_L = 330.0


def sicht_pyramide(name, schwenk, neigen, extra=0.0):
    """Sichtkegel (Pyramide ab der Linsenöffnung, um 'extra' Grad je Seite erweitert) in Unterteil-Koordinaten; dazu die Spitze."""
    (x, y, z), (h, v), ap = SENSOREN[name]
    th, tv = math.tan(math.radians(h / 2 + extra)), math.tan(math.radians(v / 2 + extra))
    pts = [(x, y + ap / 2 * math.cos(a), z + ap / 2 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
    pts += [(x + SICHT_L, y + sy * SICHT_L * th, z + sz * SICHT_L * tv) for sy in (-1, 1) for sz in (-1, 1)]
    w = bt.kipp_nach_welt(np.array(pts), -neigen, schwenk)          # gleiche Drehrichtung wie beta7_pruefen.bewegt()
    spitze = bt.kipp_nach_welt(np.array([[x, y, z]]), -neigen, schwenk)[0]
    return mf.Manifold.hull_points(w.tolist()), spitze


def sicht_weitwinkel(L=200.0):
    """Weitwinkel (Camera Module 3 Wide, Stirnwand), Beta-3: Lage und Neigung aus beta7_teile WC_LAGE / WC_KIPP (12° nach unten),
    Linse 5 mm vor der Platine, Bildfeld 102° × 67°."""
    a = math.radians(-bt.WC_KIPP)                               # > 0: nach unten
    ax = np.array([-math.cos(a), 0, -math.sin(a)]); up = np.array([-math.sin(a), 0, math.cos(a)]); ri = np.array([0.0, 1.0, 0.0])
    o = np.array(bt.WC_LAGE, float) + 5.0 * ax
    th, tv = math.tan(math.radians(51.0)), math.tan(math.radians(33.5))
    pts = [o + np.array([0, dy, dz]) for dy, dz in ((-4, 0), (4, 0), (0, -4), (0, 4))]
    pts += [o + L * (ax + sy * th * ri + sz * tv * up) for sy in (-1, 1) for sz in (-1, 1)]
    return mf.Manifold.hull_points([list(map(float, p)) for p in pts])


def u_sicht_verlust(name, schwenk, neigen, z_oben=None, n_h=91, n_v=67):
    """Strahlen (n_h × n_v über das Bildfeld), die ohne U-Teil frei ins Gelände gingen und vom U-Teil über z Z_RING abgedeckt
    werden: (grösste Abdeckung in einer Bildspalte in Grad, Anteil der Bildfläche in %)."""
    z_oben = U_OBEN if z_oben is None else z_oben
    (x, y, z), (h, v), ap = SENSOREN[name]
    H = np.radians(np.linspace(-h / 2, h / 2, n_h)); V = np.radians(np.linspace(-v / 2, v / 2, n_v))
    HH, VV = np.meshgrid(H, V, indexing="ij")
    d = np.stack([np.ones_like(HH), np.tan(HH), np.tan(VV)], -1).reshape(-1, 3)
    o = bt.kipp_nach_welt(np.array([[x, y, z]]), -neigen, schwenk)[0]
    r = bt.kipp_nach_welt(np.array([[x, y, z]]) + d, -neigen, schwenk) - o
    r /= np.linalg.norm(r, axis=1, keepdims=True)
    P = o[None, None, :] + r[:, None, :] * np.arange(1, 250, 0.5)[None, :, None]
    dick = T_WAND + (U_DICKE - T_WAND) * np.clip((U_DICK_X[1] - P[..., 0]) / (U_DICK_X[1] - U_DICK_X[0]), 0.0, 1.0)

    def sd(off):
        x0, x1, y0, y1, rr = -bt.WALL - off, bt.LX + bt.WALL_REAR + off, -bt.WALL - off, bt.LY + bt.WALL + off, 6.0 + off
        qx = np.abs(P[..., 0] - (x0 + x1) / 2) - ((x1 - x0) / 2 - rr); qy = np.abs(P[..., 1] - (y0 + y1) / 2) - ((y1 - y0) / 2 - rr)
        return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - rr
    s0 = sd(0.0)
    ring = (s0 > LUFT) & (s0 < LUFT + dick) & (P[..., 2] > Z_RING) & (P[..., 2] < z_oben) & (P[..., 0] < U_STOSS)
    koerper = ((s0 < 0) & (P[..., 2] < bt.LIDTOP)) | ((s0 < LUFT + dick) & (P[..., 2] < Z_RING))
    b = (ring.any(1) & ~koerper.any(1)).reshape(n_h, n_v)
    return float((b.sum(1) * v / (n_v - 1)).max()), float(b.mean() * 100)


def _koerper_huelle():
    """Unterteil + Deckel + anliegende Schürze (aussen + 3,2, bis z 96): was dahinter liegt, sieht die Kamera ohnehin nicht."""
    off = LUFT + T_WAND
    r = 6.0 + off
    cs = mf.CrossSection.square([bt.LX + bt.WALL_REAR + bt.WALL + 2 * off - 2 * r, bt.LY + 2 * bt.WALL + 2 * off - 2 * r]) \
        .translate([-bt.WALL - off + r, -bt.WALL - off + r]).offset(r, mf.JoinType.Round)
    return mf.Manifold.extrude(cs, Z_RING)


def sicht(name, schwenk, neigen, extra=0.0):
    """Sichtkegel ohne den Schatten des Gehäuses (Blick auf das eigene Gehäuse zählt nicht)."""
    p, spitze = sicht_pyramide(name, schwenk, neigen, extra)
    v, f = bt.netz(_koerper_huelle())
    schatten = mf.Manifold.hull_points(np.vstack([v, spitze + (v - spitze) * 30.0]).tolist())
    return p - schatten


def sicht_pruefen(haube, extra_max=12.0):
    """je Sensor: Überschneidung (mm³) bei Schwenken ±45° / Neigen −20 … +5°, kleinster Abstand (mm) und Winkelreserve (Grad, um so
    viel könnte der Kegel ringsum grösser sein, bevor er die Haube berührt; negativ = angeschnitten, so viel kleiner wäre frei)."""
    erg = {}
    for name in SENSOREN:
        vol, gap, reserve, wo = 0.0, 99.0, 99.0, None
        for s in SICHT_SCHWENK:
            for k in SICHT_NEIGEN:
                S = sicht(name, s, k)
                vol = max(vol, (S ^ haube).volume())
                g = haube.min_gap(S, 30.0)
                if g < gap:
                    gap, wo = g, (s, k)
        # Winkelreserve in der engsten Stellung und den Grenzstellungen
        for s, k in {wo, (45.0, 5.0), (-45.0, 5.0), (45.0, -20.0), (-45.0, -20.0), (0.0, 5.0)}:
            if (sicht(name, s, k) ^ haube).volume() >= 1e-3:          # angeschnitten: um wie viel müsste der Kegel kleiner sein?
                lo, hi = -extra_max, 0.0
                for _ in range(8):
                    m = 0.5 * (lo + hi)
                    lo, hi = (lo, m) if (sicht(name, s, k, m) ^ haube).volume() >= 1e-3 else (m, hi)
                reserve = min(reserve, lo); continue
            lo, hi = 0.0, extra_max
            if (sicht(name, s, k, hi) ^ haube).volume() < 1e-3:
                reserve = min(reserve, hi); continue
            for _ in range(7):
                m = 0.5 * (lo + hi)
                lo, hi = (m, hi) if (sicht(name, s, k, m) ^ haube).volume() < 1e-3 else (lo, m)
            reserve = min(reserve, lo)
        erg[name] = dict(ueberschneidung_mm3=round(vol, 2), abstand_mm=round(gap, 1), stellung=wo, reserve_grad=round(reserve, 1))
    return erg


if __name__ == "__main__":
    m = teil_regenhaube()
    print(m.status(), m.genus(), round(m.volume() / 1000, 1), "cm3", [round(x, 1) for x in m.bounding_box()])
