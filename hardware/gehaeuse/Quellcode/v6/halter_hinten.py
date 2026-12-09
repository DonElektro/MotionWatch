"""MoveEye Gehäuse v6 – Halter «hinten» für Baum / Wand (Entwurf, 09.12.2026, ungetestet).

Das Gerät steht in einer Wanne, die Rückwand zeigt zum Baum. So zeigt der tote Bereich (90°) des Schwenkbereichs von 270°
(±135° um vorne) zum Baum. Der heutige Halter (Teil 18 «Halter Wand / Baum», Befestigungswand an der Seite) bleibt als
Variante «seitlich» bestehen; dieser Halter ändert an Teil 18 und am Gerät nichts.

Koordinaten in mm wie gehaeuse_v6_beta.glb umgerechnet (x quer, links -, rechts +; y vorne +; z oben):
Unterteil aussen x ±68,6, y -123 … +42,5, Boden z -151,3 (Füsse bis -157,3), Deckel oben z -57,3.

Aufbau (Entscheide des Besitzers 09.12.2026, Skizze 4):
- Wanne: Boden 5 mm, Mulden für die 4 Füsse (Ø14,8, 3 tief) und Loch für die Schraube 1/4" in die Stativmutter wie Teil 18,
  Rand 10 mm rundum (1 mm Luft zum Unterteil), 4 Ablauflöcher Ø6 in den Ecken, Lautsprecher- und DS18B20-Öffnung wie Teil 18.
- Platte 32 mm hinter der Rückwand (y -161 … -155), oben bis Deckelhöhe (z -57,3), Fenster 100 × 48 MITTIG (x ±50,
  16 mm Steg darüber; 80 % der Bohrfläche, der Streifen x -62 … -50 liegt hinter Material), Rundungen aussen R3, Ecken R5.
- Streben links / rechts 50° zur Platte nach vorne unten zur Wanne, mit Aussparungen (Rahmen 7, Decken 45°); nach hinten
  verlängert = Auflagen am Baum (zwei Längs-Auflagen). Zwei innere Auflagen bei x ±56, 28 mm hoch, ganze Höhe.
- Gummiband der Haube (10 mm) quer bei y -40: je zwei Leisten aussen an der Wanne, Rinne unter dem Boden; die Streben
  enden vorne bei y -51 (Band läuft frei). Ganzer Halter symmetrisch zu x = 0 (ausser den Löchern für das Gerät).
  (Entscheide 09.12.2026 21:02–21:14)
- Öffnungen im Wannenboden (22:09): symmetrisch, Ringe um Mulden / Löcher und die Bandrinne bleiben voll, Wasser läuft ab.
- Spannset 35 mm: Schlitz 38 × 5 in jeder Strebe, direkt vor der Platte. Gurtweg: um den Stamm, aussen an der Auflage entlang,
  durch den Schlitz links, im Spalt zwischen Platte und Gerät quer, durch den Schlitz rechts, zurück um den Stamm.
- Rundungen: Aussenkanten R3 (dünnere Wände: halbe Wanddicke), Innenecken R2, Fensterecken R5, Schlitze / Löcher mit runden
  Enden; Kanten auf dem Druckbett Fase 0,6.
- Druck: so, wie er am Baum hängt (Boden auf dem Bett), ohne Stützen. Material ASA.

    python3 halter_hinten.py            # STL + 3MF + Masse nach hardware/gehaeuse_v6_beta/halter_hinten/
    python3 halter_hinten.py --bilder   # dazu die Vorschaubilder
    python3 halter_hinten_pruefen.py    # Prüfungen (Kollision, Haube, Bäume, Überhang, Bauraum, Festigkeit)

Braucht: numpy, shapely, manifold3d, trimesh (wie der Haube-Entwurf).
"""
import json
import math
import os
import sys

import numpy as np
import manifold3d as mf
from shapely.geometry import LineString, Point, Polygon, box as sbox
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
OUT = os.path.join(REPO, "hardware", "gehaeuse_v6_beta", "halter_hinten")
GLB = os.path.join(REPO, "simulator3d", "inhalte", "gehaeuse", "gehaeuse_v6_beta.glb")
NAME = "MoveEye_v6_Halter_hinten"

# ---------------- Gerät (aus gehaeuse_v6_beta.glb, mm) ----------------
TUB_X, TUB_YF, TUB_YB = 68.6, 42.5, -123.0
TUB_BOT, FOOT_BOT, LID_TOP = -151.3, -157.3, -57.3
FEET = [(sx * 60.0, y) for sx in (-1, 1) for y in (34.0, -114.0)]   # Füsse 14 × 14 (R3_FEET aus v6_entwurf.py umgerechnet)
TRIPOD = (-11.0, 10.0)                  # Stativmutter 1/4" (R3_TRIPOD 30 / 55)
SPEAKER = (34.0, 18.0, 42.0)            # Lautsprecher (R3_SPK 22 / 100), Loch Ø42 wie Teil 18
DS_BOX = (-53.0, -35.0, -3.0, 35.0)     # DS18B20-Käfig: Luft von unten (R3_DS 8 … 40 / 22, ±3 / ±9 wie Teil 18)
BOHR = (-62.0, -2.0, -113.3, -73.3)     # Bohrfläche des Besitzers an der Rückwand: R3_FREE (130,160, 4,64, 38,78) -> x, z

# ---------------- Halter ----------------
Z_BED = FOOT_BOT - 2.0                  # -159,3 Unterkante = Druckbett (wie Teil 18)
FLOOR_T = 5.0
Z_FT = Z_BED + FLOOR_T                  # -154,3 Boden oben = Fussunterkante + Mulde 3
RAND_H = 10.0
Z_RT = Z_FT + RAND_H                    # -144,3 Rand oben
Z_TOP = LID_TOP                         # -57,3 Platte endet auf Deckelhöhe (Transport-Haube frei)
LUFT, RAND_T = 1.0, 3.0
XI, YFI, YBI = TUB_X + LUFT, TUB_YF + LUFT, TUB_YB - LUFT          # Wanne innen ±69,6 / 43,5 / -124
XO, YFO, YBO = XI + RAND_T, YFI + RAND_T, YBI - RAND_T             # Wanne aussen ±72,6 / 46,5 / -127
ABSTAND = 32.0                          # Rückwand -> Platte innen (Besitzer: «ca. 30 mm»)
PL_T = 6.0
Y_PI = TUB_YB - ABSTAND                 # -155 Platte innen
Y_PA = Y_PI - PL_T                      # -161 Platte aussen (zum Baum)
WIN = (-50.0, 50.0, -121.3, -73.3, 5.0) # Fenster 100 × 48 MITTIG, R5; oben 16 mm Steg bis z -57,3 (Besitzer 09.12. «B»)
ST_X0, ST_X1 = 74.0, 82.0               # Streben / äussere Auflagen (8 mm), innen ausserhalb der Wanne
STREBE_WINKEL = 50.0                    # zur Platte gemessen
INNEN_X = (52.0, 60.0)                  # innere Auflagen: Mitte ±56 (neben dem mittigen Fenster), 8 breit, ganze Höhe
INNEN_H = 28.0                          # 28 mm hinter der Platte (Baum Ø15 berührt die Platte nie)
Y_IA = Y_PA - INNEN_H                   # -189
_R40 = 203.0                            # Baum Ø40 (R 200) + Rundung 3
# äussere Auflagen hinten: so, dass ein Baum Ø40 cm alle vier gleichzeitig berührt (Kontakt an den Kanten R3)
Y_OA = round((Y_IA + 3.0 - math.sqrt(_R40 ** 2 - (INNEN_X[0] + 3.0) ** 2)) + math.sqrt(_R40 ** 2 - (ST_X0 + 3.0) ** 2) - 3.0, 1)
GURT_B, SCHLITZ = 35.0, (38.0, 5.0)     # Spannset 35 mm, Schlitz 38 × 5 (runde Enden)
SCHLITZ_Y = Y_PI + 6.0                  # -149 Mitte des Schlitzes (vor der Platte, in der Strebe)
SCHLITZ_Z = (WIN[2] + WIN[3]) / 2       # -97,3 Mitte auf Fensterhöhe (Hebel gegen Kippen)
BAND_Y, BAND_B, BAND_LUFT = -40.0, 10.0, 1.0   # Gummiband der Haube: quer, Mitte der Haube (y -126,8 … 46,3), 10 mm
BAND_FREI = (BAND_Y - BAND_B / 2 - BAND_LUFT, BAND_Y + BAND_B / 2 + BAND_LUFT)   # -46 … -34
LEISTE_T, LEISTE_H = 1.5, 2.0           # Führungsleisten aussen am Rand: 1,5 breit, 2 hoch (abgerundet)
RINNE_T = 1.2                           # Rinne unter dem Boden für das Band (statt Nocken: druckbar ohne Stützen)
FUSS_Y = BAND_FREI[0] - LEISTE_T - 3.5  # Streben und Seitenblöcke enden vorne bei y -51: das Band läuft frei am Rand hinunter
RIPPEN_X = (0.0, -40.0, 40.0)           # Rippen im Spalt (Boden offen: Wasser läuft ab)
RIPPE_B = 6.0
ABLAUF_D = 6.0
BODEN_STEG = 6.0                        # Öffnungen im Wannenboden (Besitzer 09.12. 22:09): Steg zu Rand / Mulden / Löchern / Rinne
BODEN_RIPPEN_X = (0.0, -40.0, 40.0)     # Rippen im Boden hinten = Verlängerung der Rippen im Spalt (Kraftweg Platte -> Wanne)
BODEN_RIPPE_B = 6.0
ABLAUF = [(sx * (XI - 3.6), y) for sx in (-1, 1) for y in (YFI - 3.5, YBI + 3.5)]
R_AUSSEN, R_INNEN, FASE = 3.0, 2.0, 0.6
SEG = 32                                # Kreissegmente (Kugeln / Bögen)


# ---------------- 2D / 3D Hilfen ----------------
def rr(x0, x1, y0, y1, r):
    """Rechteck mit runden Ecken (shapely)"""
    return sbox(x0 + r, y0 + r, x1 - r, y1 - r).buffer(r, resolution=16)


def stadium(a, b, d):
    return LineString([a, b]).buffer(d / 2, resolution=16)


def cs(poly):
    """shapely (Multi)Polygon -> manifold CrossSection"""
    loops = []
    for p in getattr(poly, "geoms", [poly]):
        p = orient(p, 1.0)
        loops.append(np.array(p.exterior.coords)[:-1].tolist())
        loops += [np.array(i.coords)[:-1].tolist() for i in p.interiors]
    return mf.CrossSection(loops)                 # aussen CCW, Löcher CW (Füllregel Positive)


def ext_z(poly, z0, z1):
    return cs(poly).extrude(z1 - z0).translate([0, 0, z0])


def ext_x(poly_yz, x0, x1):
    """Polygon in (y, z), entlang x extrudiert"""
    return cs(poly_yz).extrude(x1 - x0).transform([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0]])


def ext_y(poly_xz, y0, y1):
    """Polygon in (x, z), entlang y extrudiert"""
    return cs(poly_xz).extrude(y1 - y0).transform([[1, 0, 0, 0], [0, 0, 1, y0], [0, 1, 0, 0]])


def kugel(r):
    return mf.Manifold.sphere(r, SEG)


def rund(ext, poly, a0, a1, r):
    """Platte aus einem Profil, alle Kanten rund mit r (Minkowski mit einer Kugel). ext = ext_x / ext_y / ext_z,
    a0 … a1 = Dicke. Innenecken des Profils bleiben so rund, wie sie im Profil sind."""
    kern = poly.buffer(-r, resolution=16)
    t0, t1 = a0 + r, a1 - r
    if t1 - t0 < 0.02:
        m = (a0 + a1) / 2
        t0, t1 = m - 0.01, m + 0.01
    return ext(kern, t0, t1).minkowski_sum(kugel(r))


def kehle_z(xc, yc, sx, sy, z0, z1, r=R_INNEN):
    """Innenecke (Kante entlang z) bei (xc, yc): füllt das Quadrat zur freien Seite (sx, sy) bis auf den Kreis R r"""
    q = sbox(min(xc, xc + sx * r), min(yc, yc + sy * r), max(xc, xc + sx * r), max(yc, yc + sy * r))
    q = q.difference(Point(xc + sx * r, yc + sy * r).buffer(r, resolution=16))
    return ext_z(q, z0, z1)


def bett_fase(m, z0=Z_BED, f=FASE, schicht=0.2):
    """Kanten auf dem Druckbett 0,6 × 45° statt rund (gegen Elefantenfuss): in Schichten von 0,2 mm, wie gedruckt wird"""
    fuss = m.slice(z0 + 0.1)
    weg = []
    for i in range(int(round(f / schicht))):
        ring = fuss - fuss.offset(-(f - i * schicht), mf.JoinType.Round, 2.0, 24)
        weg.append(ring.extrude(schicht).translate([0, 0, z0 + i * schicht - (0.01 if i == 0 else 0.0)]))
    return m - mf.Manifold.batch_boolean(weg, mf.OpType.Add)


# ---------------- Teile ----------------
def hyp_y(z):
    """y der schrägen Strebenkante auf Höhe z: oben an der Platte (y -155, z -57,3), 50° zur Platte nach vorne unten"""
    return Y_PI + (Z_TOP - z) * math.tan(math.radians(STREBE_WINKEL))


def profil_strebe():
    zb = Z_BED - 4.0
    p = Polygon([(Y_OA, Z_TOP), (Y_PI, Z_TOP), (hyp_y(zb), zb), (Y_OA, zb)]).intersection(sbox(Y_OA - 1, zb - 1, FUSS_Y, Z_TOP + 1))
    # Aussparungen (Besitzer 09.12.: «Aussparungen in den Streben»): Rahmen 7 mm, Ecken R3; Decken höchstens 45° (ohne Stützen)
    #  - vor der Platte: zwischen Schlitz, Schräge und Seitenblock; Decke 45° ab der Ecke am Schlitz (parallel zur Schräge wären es 50°)
    #  - hinter der Platte (Auflage): Fenster mit Spitzdach 45°, die Kante zum Baum bleibt als 7-mm-Leiste
    zu = Z_RT + 4.0
    vorne = p.intersection(sbox(SCHLITZ_Y + SCHLITZ[1] / 2, zu - 7.0, FUSS_Y - 1.0, Z_TOP)).buffer(-7.0, resolution=16)
    if not vorne.is_empty:
        yb, zt = vorne.bounds[0], vorne.bounds[3]                    # hinten oben (am Schlitz)
        vorne = vorne.intersection(Polygon([(yb - 1, zt + 1), (yb - 1, zu - 10), (yb - 1 + (zt + 11 - zu), zu - 10)]))
    ya, yb = Y_OA + 7.0, Y_PA - 7.0
    zt = Z_TOP - 7.0 - (yb - ya) / 2
    hinten = Polygon([(ya, zu), (yb, zu), (yb, zt), ((ya + yb) / 2, zt + (yb - ya) / 2), (ya, zt)])
    for a in (vorne, hinten):
        a = a.buffer(-3.0, resolution=16).buffer(3.0, resolution=16)
        if not a.is_empty:
            p = p.difference(a)
    h = SCHLITZ[0]
    sl = stadium((SCHLITZ_Y, SCHLITZ_Z - h / 2 + SCHLITZ[1] / 2), (SCHLITZ_Y, SCHLITZ_Z + h / 2 - SCHLITZ[1] / 2), SCHLITZ[1])
    return p.difference(sl)


def profil_platte():
    x0, x1, z0, z1, r = WIN
    p = sbox(-(ST_X0 + 4.0), Z_BED - 4.0, ST_X0 + 4.0, Z_TOP)      # Enden stecken in den Streben
    return p.difference(rr(x0, x1, z0, z1, r))


def profil_innen(links=False):
    zb = Z_BED - 4.0
    yv = Y_PI - 2.5                     # vorne in der Platte versteckt
    return sbox(Y_IA, zb, yv, Z_TOP)          # ganze Höhe, links und rechts gleich


def rand_2d():
    aussen = rr(-XO, XO, YBO, YFO, RAND_T + 3.0)
    seiten = [sbox(sx * 66.0, Y_PI - 2.0, sx * ST_X1, FUSS_Y) if sx > 0 else sbox(-ST_X1, Y_PI - 2.0, -66.0, FUSS_Y) for sx in (1, -1)]
    p = unary_union([aussen] + seiten).buffer(R_INNEN, resolution=16).buffer(-R_INNEN, resolution=16)
    p = p.buffer(-R_AUSSEN, resolution=16).buffer(R_AUSSEN, resolution=16)
    return p.difference(rr(-XI, XI, YBI, YFI, 3.0))


def kehle_wanne():
    """Innenecke Boden / Rand rundum (R2): Band minus Rohr"""
    innen = rr(-XI, XI, YBI, YFI, 3.0)
    band = innen.difference(innen.buffer(-R_INNEN, resolution=16))
    weg = innen.buffer(-R_INNEN, resolution=16)
    rohr_bahn = weg.exterior.buffer(0.01, resolution=4)
    rohr = ext_z(rohr_bahn, Z_FT + R_INNEN - 0.005, Z_FT + R_INNEN + 0.005).minkowski_sum(kugel(R_INNEN))
    return ext_z(band, Z_FT - 0.5, Z_FT + R_INNEN) - rohr


def boden_oeffnungen():
    """Öffnungen im Wannenboden (2D, symmetrisch zu x = 0): leichter, Wasser läuft auch schräg ab. Voll bleiben: Ring um
    jede Fussmulde, Streifen der Bandrinne (y -40), Ringe um Lautsprecher, DS18B20 und Stativschraube (auch gespiegelt,
    damit der Boden symmetrisch bleibt), ein Steg am Rand entlang und die Rippen x 0 / ±40 hinten."""
    st = BODEN_STEG
    frei = rr(-XI, XI, YBI, YFI, 3.0).buffer(-st - R_INNEN, resolution=16)
    voll = [Point(fx, fy).buffer(7.4 + st, resolution=24) for fx, fy in FEET]
    voll.append(sbox(-XO, BAND_FREI[0] - st, XO, BAND_FREI[1] + st))
    for sx in (1, -1):
        voll.append(Point(sx * SPEAKER[0], SPEAKER[1]).buffer(SPEAKER[2] / 2 + st, resolution=32))
        voll.append(Point(sx * TRIPOD[0], TRIPOD[1]).buffer(3.4 + st + 2.0, resolution=24))
        voll.append(sbox(sx * DS_BOX[0], DS_BOX[2], sx * DS_BOX[1], DS_BOX[3]).buffer(st, resolution=16) if sx > 0 else
                    sbox(-DS_BOX[1], DS_BOX[2], -DS_BOX[0], DS_BOX[3]).buffer(st, resolution=16))
    for x in BODEN_RIPPEN_X:
        voll.append(sbox(x - BODEN_RIPPE_B / 2, YBO, x + BODEN_RIPPE_B / 2, BAND_FREI[0]))
    p = frei.difference(unary_union(voll))
    p = p.buffer(-4.0, resolution=16).buffer(4.0, resolution=16)             # Ecken R4, Zipfel weg
    return unary_union([g for g in getattr(p, "geoms", [p]) if g.area > 60.0])


def boden_oeffnungen_3d(fase=1.0):
    """durch den Boden, oben Fase 1 × 45° (unten macht bett_fase die 0,6)"""
    p = boden_oeffnungen()
    loch = ext_z(p, Z_BED - 1.0, Z_FT + 1.0)
    kegel = mf.Manifold.cylinder(fase + 1.0, 0.001, fase + 1.0, 16)          # 45°
    trichter = ext_z(p, Z_FT - fase - 0.005, Z_FT - fase + 0.005).minkowski_sum(kegel)
    return loch + trichter


def halter(bett=True):
    teile = []
    # Wanne: Boden + Rand (mit Seitenblöcken unter den Streben)
    teile.append(ext_z(rr(-XO + 1, XO - 1, YBO + 1, YFO - 1, 5.0), Z_BED - 1.0, Z_FT))
    teile.append(rund(ext_z, rand_2d(), Z_BED - 4.0, Z_RT, 1.4))
    teile.append(kehle_wanne())
    # Platte mit Fenster
    teile.append(rund(ext_y, profil_platte(), Y_PA, Y_PI, R_AUSSEN))
    # Streben = äussere Auflagen, mit Schlitz für das Spannset
    for sx in (-1, 1):
        x0, x1 = sorted((sx * ST_X0, sx * ST_X1))
        teile.append(rund(ext_x, profil_strebe(), x0, x1, R_AUSSEN))
    # innere Auflagen
    for sx in (-1, 1):
        x0, x1 = sorted((sx * INNEN_X[0], sx * INNEN_X[1]))
        teile.append(rund(ext_x, profil_innen(sx < 0), x0, x1, R_AUSSEN))
    # Rippen im Spalt Platte <-> Wanne (Boden offen)
    for x in RIPPEN_X:
        p = sbox(Y_PI - 2.5, Z_BED - 4.0, YBO + 1.0, Z_RT)
        teile.append(rund(ext_x, p, x - RIPPE_B / 2, x + RIPPE_B / 2, R_AUSSEN))
    # Innenecken R2 (senkrechte Kanten)
    zt = Z_TOP - R_AUSSEN
    for sx in (-1, 1):
        teile.append(kehle_z(sx * ST_X0, Y_PI, -sx, 1, Z_BED, zt))            # Platte vorne / Strebe
        teile.append(kehle_z(sx * ST_X0, Y_PA, -sx, -1, Z_BED, zt))           # Platte hinten / Auflage aussen
        a, b = INNEN_X
        for z0, z1 in ((Z_BED, WIN[2] - R_AUSSEN), (WIN[3] + R_AUSSEN, zt)):  # innen: nicht im Fenster
            teile.append(kehle_z(sx * a, Y_PA, -sx, -1, z0, z1))              # Platte hinten / Auflage innen
        teile.append(kehle_z(sx * b, Y_PA, sx, -1, Z_BED, zt))
    for x in RIPPEN_X:
        for s in (-1, 1):
            teile.append(kehle_z(x + s * RIPPE_B / 2, Y_PI, s, 1, Z_BED, Z_RT - R_AUSSEN))
            teile.append(kehle_z(x + s * RIPPE_B / 2, YBO, s, -1, Z_BED, Z_RT - R_AUSSEN))
    # Führungsleisten für das Gummiband aussen an der Wanne (beidseits), Band dazwischen
    for sx in (-1, 1):
        for yl in (BAND_FREI[0] - LEISTE_T, BAND_FREI[1]):
            p = sbox(yl, Z_BED - 4.0, yl + LEISTE_T, Z_RT - 1.0)
            x0, x1 = sorted((sx * (XO - 1.0), sx * (XO + LEISTE_H)))
            teile.append(rund(ext_x, p, x0, x1, 0.7))
    m = mf.Manifold.batch_boolean(teile, mf.OpType.Add)
    m = m.trim_by_plane([0, 0, 1], Z_BED)
    # Löcher: Mulden, Ablauf, Stativschraube, Lautsprecher, DS18B20
    weg = []
    for fx, fy in FEET:
        weg.append(ext_z(Point(fx, fy).buffer(7.4, resolution=24), Z_FT - 3.0, Z_FT + 1.0))
        weg.append(mf.Manifold.cylinder(1.0, 7.4, 8.4, SEG * 2).translate([fx, fy, Z_FT - 0.5]))    # Fase oben
    for x, y in ABLAUF:
        weg.append(ext_z(Point(x, y).buffer(ABLAUF_D / 2, resolution=16), Z_BED - 1, Z_FT + 3.0))
    weg.append(ext_z(Point(*TRIPOD).buffer(3.4, resolution=16), Z_BED - 1, Z_FT + 1))
    weg.append(ext_z(Point(SPEAKER[0], SPEAKER[1]).buffer(SPEAKER[2] / 2, resolution=32), Z_BED - 1, Z_FT + 1))
    weg.append(ext_z(rr(DS_BOX[0], DS_BOX[1], DS_BOX[2], DS_BOX[3], 3.0), Z_BED - 1, Z_FT + 1))
    # Rinne unter dem Boden quer (Band 10 + 2 × 1 Luft), Seiten 45°: Decke = kurze Brücke ~10 mm
    y0, y1 = BAND_FREI
    rin = Polygon([(y0 - 0.5, Z_BED - 1.0), (y1 + 0.5, Z_BED - 1.0), (y1 + 0.5, Z_BED), (y1 - RINNE_T, Z_BED + RINNE_T),
                   (y0 + RINNE_T, Z_BED + RINNE_T), (y0 - 0.5, Z_BED)])
    weg.append(ext_x(rin, -XO - LEISTE_H - 2, XO + LEISTE_H + 2))
    for x, y, d in [(TRIPOD[0], TRIPOD[1], 6.8), (SPEAKER[0], SPEAKER[1], SPEAKER[2])]:
        weg.append(mf.Manifold.cylinder(1.0, d / 2, d / 2 + 1.0, SEG * 2).translate([x, y, Z_FT - 0.5]))
    weg.append(boden_oeffnungen_3d())
    m = m - mf.Manifold.batch_boolean(weg, mf.OpType.Add)
    if bett:
        m = bett_fase(m)
    return m


def to_trimesh(m):
    import trimesh
    me = m.to_mesh()
    return trimesh.Trimesh(np.asarray(me.vert_properties)[:, :3], np.asarray(me.tri_verts), process=True)


# ---------------- Gerät aus dem 3D-Modell ----------------
def geraet(namen=None):
    """Meshes des Geräts (mm) aus gehaeuse_v6_beta.glb: {name: trimesh}"""
    import trimesh
    s = trimesh.load(GLB)
    out = {}
    for n, g in s.geometry.items():
        if n == "halter" or (namen and n not in namen):
            continue
        g = g.copy()
        v = g.vertices * 1000.0
        g.vertices = np.c_[v[:, 0], -v[:, 2], v[:, 1]]
        out[n] = g
    return out


# ---------------- Ausgabe ----------------
def masse(m):
    me = to_trimesh(m)
    lo, hi = me.bounds
    vol = m.volume() / 1000.0                                   # cm³
    shell = min(vol, me.area * 1.7 / 1000.0)                    # 4 Wände ≈ 1,7 mm
    fil = shell + 0.25 * (vol - shell)                          # 25 % Füllung
    return {"aussen_mm": [round(float(a), 1) for a in hi - lo], "volumen_cm3": round(vol, 1),
            "gramm_voll_asa": round(vol * 1.07), "gramm_druck_asa_ca": round(fil * 1.07),
            "bett": [round(float(lo[0]), 1), round(float(hi[0]), 1), round(float(lo[1]), 1), round(float(hi[1]), 1)]}


def exportieren(m):
    import trimesh  # noqa: F401
    sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..")))
    from export import write_3mf
    os.makedirs(OUT, exist_ok=True)
    me = to_trimesh(m)
    lo, hi = me.bounds
    v = me.vertices - [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]      # Mitte des Betts, Boden auf z 0
    me2 = me.copy()
    me2.vertices = v
    me2.export(os.path.join(OUT, NAME + ".stl"))
    ext = hi - lo
    off = (128.0 - ext[0] / 2, 128.0 - ext[1] / 2)                            # 3MF: Bett 256 × 256 (X2D), Teil in der Mitte
    vv = v - v.min(0)
    write_3mf(os.path.join(OUT, NAME + "_Platte_H.3mf"), [("Halter_hinten", vv, np.asarray(me.faces), off)])
    return me


if __name__ == "__main__":
    import time
    t0 = time.time()
    m = halter()
    me = exportieren(m)
    info = masse(m)
    print("Halter hinten:", json.dumps(info, ensure_ascii=False), "dicht" if me.is_watertight else "NICHT DICHT",
          len(me.faces), "Dreiecke, %.0f s" % (time.time() - t0))
    if "--bilder" in sys.argv:
        import halter_hinten_pruefen as hp
        hp.bilder(m)
