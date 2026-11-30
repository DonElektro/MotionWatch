"""MoveEye Gehäuse – ERSTER GROBER ENTWURF für einen neuen Grundkörper (Arbeitsname v6, 30.11.2026).

NUR ENTWURF ZUM ANSEHEN: keine Druckdatei, kein Release, nicht in bau.json. v5.x bleibt unverändert (diese Datei
importiert v5 / v52 / pantilt nur und ändert dort nichts).

Entscheide des Besitzers (Fragebogen 30.11.2026):
- schlichter Quader, alle Kanten gerundet; Akku Geekworm X1206 V2.0 (4 × 21700) UNTER dem Pi 5 (Pogo-Pins)
- Schwenk-/Neigekopf wie heute (pantilt.py / v5 / v52: Drehteller, Gabel, Arm 2, Kopf, Seitendeckel, Diffusor)
- beide Scheinwerfer (weiss + IR) NEU auf dem Kopf (kippen mit, Licht in die Bildmitte, Idee #39)
- Laden über USB-C PD (wasserdichte Einbaubuchse + PD-Trigger) statt GX16
- ein Tastenblock (4 Tasten in einem Bauteil, Lade-LED im selben Feld)
- DS18B20 unten im Schatten mit kleinem Käfig
- weg: Service-Fenster, SD-Schlitz, Akkuklappe, Relais-Buchse, Reserve-GX12 (SD und Akku: Deckel öffnen)

Koordinaten wie v5: Unterteil x 0..LX innen, y 0..LY innen, z = 0 Unterseite Boden; Kopf schaut in Grundstellung
nach -x («vorne»: Weitwinkel, PIR, Mikrofon), hinten (+x) das Service-Feld (USB-C, Tasten, Luft-Einlass).
Alle Masse in mm.  Bilder:  python3 v6_entwurf.py bilder [1 2 3 4 5]   (Ziel: Umgebungsvariable V6_OUT)
Liegt bewusst im Unterordner Quellcode/v6/: Quellcode/*.py geht in die Prüfsumme der v5-Modelle (gehaeuse_bauen.py,
Selbsttest 639w, bau_pruefen.py) – ein Entwurf dort würde v5 als «veraltet» melden.
"""
import math
import os
import sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # Quellcode/ (v5-Modell, nur lesen)
import csg
from csg import *
import pantilt as pt
import v5
import v52

# ======================= ANNAHMEN (NICHT GEMESSEN) =======================
# Geekworm X1206 V2.0 – Herstellerwert nur «PCB 108 × 85 mm», alles andere ANNAHME, bitte nachmessen.
X12_L, X12_W = 108.0, 85.0               # Platine (Hersteller)
X12_H = 28.0                             # ANNAHME: Unterseite Akkuhalter -> Oberseite Platine (Zellen Ø 21,5 unter der Platine)
X12_PI_GAP = 10.0                        # ANNAHME: Oberseite X1206 -> Unterseite Pi 5 (Abstandsbolzen / Pogo-Pins)
X12_X0 = 72.0                            # Lage im Unterteil (x), vor dem Akku: Lautsprecher, Servo, Stativmutter
X12_FOOT = 0.5                           # Auflage-Rippen am Boden
CELL_D, CELL_L = 21.5, 70.5              # 21700 Flat Top (Bau-Infos: höchstens 70,5 × 21,1)
# Pi 5 auf dem X1206: ANNAHME Pi bündig mit der vorderen Platinenkante, mittig in y, USB/Ethernet nach hinten (+x)
PI_L, PI_W = 85.0, 56.0
COOL_H = 16.0                            # Active Cooler (Annahme v5.3)
# USB-C-Einbaubuchse IP67 mit Kappe – ANNAHME runde Bauform mit Gewinde M16 (es gibt auch Flansch-Bauformen)
USBC_D = 16.2
PDT_L, PDT_W = 22.0, 11.0                # PD-Trigger-Platine (ANNAHME, z. B. kleine Platine «fest 12 V»)
# Tastenblock: ANNAHME Folientastatur 1 × 4 (Adafruit 1332: 69 × 20 mm, selbstklebend, Flachkabel durch Schlitz)
KEY_L, KEY_H = 70.0, 21.0
KEY_SLOT = (12.0, 2.0)                   # Schlitz für das Flachkabel (Breite, Höhe)

# ======================= PARAMETER =======================================
TOL = 0.3
LX, LY = X12_X0 + X12_L + 2.0, 92.0      # Innenmasse (LY wie v5: X1206 85 + 2 × 3,5 Luft)
WALL, FLOOR, LID_T = 2.5, 2.5, 3.0
R_EDGE = 6.0                             # alle Aussenkanten gerundet
LID_SKIRT = 8.0                          # Deckel als flache Kappe mit 8 mm Rand (Trennfuge rundum auf einer Höhe)
AX, AY = 40.0, 46.0                      # Pan-Achse (wie v5)
SPK_X, SPK_D = 30.0, 41.0                # Lautsprecher Visaton SC 4.7 ND nach unten (wie v5)
TRIPOD_XY = (62.0, 36.0)                 # 1/4"-Stativmutter (wie v5 -> Halter v5.3 passt vermutlich, prüfen)
FEET = [(6.0, 6.0), (172.0, 6.0), (6.0, 86.0), (172.0, 86.0)]   # wie v5.3 (Mulden im Halter)

# vorne (-x)
WC_Y, WC_Z, WC_TILT = AY, 54.0, 12.0     # Weitwinkel-Kamera (Camera Module 3 Wide) in der Stirnwand, 12° nach unten
IRW_Y, IRW_Z, IRW_D = 20.0, 50.0, 17.0   # IR-Modul 120° (v5.2) – bleibt vorerst (siehe ENTWURF.md, offene Frage)
PIR_Y, PIR_Z, PIR_D = AY, 33.0, 12.4
MIC_Y, MIC_Z = 76.0, 58.0

# hinten (+x): Service-Feld unter einem gemeinsamen Regendach
USBC_Y, USBC_Z = 70.0, 44.0
KEY_Y0, KEY_Z0 = 10.0, 36.0              # Tastenfeld (y 10..80 hinten links -> rechts, von aussen gesehen)
INLET_Y0, INLET_Y1, INLET_Z0, INLET_Z1, INLET_N = 22.0, 58.0, 59.0, 64.0, 7   # Luft-Einlass (Schlitze), über den Tasten
ROOF_Y0, ROOF_Y1, ROOF_D = 4.0, 88.0, 9.0    # Regendach über dem ganzen Feld

# Luft: Einlass hinten -> Kanal über den USB-Buchsen des Pi -> Active Cooler; Auslass -y-Wand mit Regendach
OUT_X0, OUT_X1, OUT_Z0, OUT_Z1, OUT_N = 96.0, 132.0, 42.0, 58.0, 6

# unten: DS18B20 in einer Tasche im Boden, Käfig bündig (im Schatten, Luft von beiden Enden und durch die Schlitze)
DS_X0, DS_X1, DS_Y, DS_W, DS_DEPTH = 8.0, 64.0, 82.0, 12.0, 9.0

# Kopf: Status-LED in die Mitte (Idee #35: x bleibt 3, y 8 -> 0, weil die Lampen links/rechts davon sitzen)
SLED_X, SLED_Y = 3.0, 0.0
# Scheinwerfer auf dem Kopf (kippen mit): zwei Becher links/rechts der Status-LED
LAMP_GAP = 7.6                           # halbe Lücke zwischen den Bechern (Diffusor Ø 14 + Luft)
AIM_DIST = 4000.0                        # Lichtachsen schneiden die Kameraachse in 4 m (Parameter; 2–8 m ändern fast nichts)
LAMP_FRONT_X = 36.0                      # Becher vorne (Blende des Kopfs endet bei 37,5)

# ======================= ABGELEITET ======================================
ZF = FLOOR
HIN = None
X12_Z0 = ZF + X12_FOOT
X12_TOP = X12_Z0 + X12_H
PI_Z = X12_TOP + X12_PI_GAP              # Unterseite Pi
PI_X0, PI_Y0 = X12_X0 + 1.0, AY - PI_W / 2
COOL_TOP = PI_Z + 1.6 + COOL_H
DUCT_TOP = COOL_TOP + 4.0
TOPZ = round(DUCT_TOP + 3.5, 1)          # Deckel-Unterseite (Kabel über der Luftführung)
HIN = TOPZ - ZF
LIDTOP = TOPZ + LID_T
SPLIT_Z = LIDTOP - LID_SKIRT             # Trennfuge Unterteil / Deckel
RING_TOP = LIDTOP + pt.RACE_H
PAN_Z0 = TOPZ + (pt.PAN_Z0 - pt.TOPZ)
CHIM_X = 92.0
OUT_W, OUT_D = LX + 2 * WALL, LY + 2 * WALL
LID_SCREWS = [(5.0, 5.0), (LX - 5.0, 5.0), (5.0, LY - 5.0), (LX - 5.0, LY - 5.0), (100.0, 3.5), (100.0, LY - 3.5)]
CUP_ID = v5.LAMP_MOD_D + 0.4
CUP_OD = CUP_ID + 2 * 2.2
CUP_LEN = 2.5 + 2.5 + v5.LAMP_MOD_L + 1.0    # wie Lampenhalter v5 (Boden, Kabelraum, Modul, 1 mm zurück)
LAMP_Y = LAMP_GAP + CUP_OD / 2           # Mitte Becher (y)
LAMP_Z = pt.HH / 2 + 1.6 + CUP_OD / 2    # Mitte Becher über der Kippachse
CAM_AXIS = (pt.FB, pt.CAM3_LENS_Y, pt.CAM3_LENS_Z)   # Kopfkamera (Kipp-Koordinaten, Blick +x)


class RRBox(csg.N):
    """Quader, Mitte in x/y, z 0..h, ALLE Kanten mit Radius r gerundet."""
    def __init__(s, w, d, h, r):
        s.h2 = np.array([w / 2, d / 2, h / 2]); s.r = r
        s.lo = np.array([-w / 2, -d / 2, 0.]); s.hi = np.array([w / 2, d / 2, h])
    def bbox(s): return s.lo, s.hi
    def _sdf(s, P):
        q = np.abs(P - np.array([0, 0, s.h2[2]])) - (s.h2 - s.r)
        return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(axis=1), 0) - s.r


def outer_shell():
    return T([LX / 2, LY / 2, 0], RRBox(OUT_W, OUT_D, LIDTOP, R_EDGE))


def cavity():
    return T([LX / 2, LY / 2, ZF], RRBox(LX, LY, TOPZ - ZF, R_EDGE - WALL))


def bracket(*a):
    return v5.bracket(*a)


# ======================= UNTERTEIL =======================================
def wc_window_cut():
    """Weitwinkel-Fenster: Trichter nach aussen (grob, ca. 120° × 95°), 12° nach unten geneigt."""
    funnel = T([0, 0, 0], R([0, -90, 0], Cyl(WALL + 3.0, r1=4.5, r2=4.5 + (WALL + 3.0) * 1.6)))   # entlang -x
    return T([1.0, WC_Y, WC_Z], R([0, WC_TILT, 0], funnel))


def part_tub():
    body = I(outer_shell(), box(-20, LX + 20, -20, LY + 20, -1, SPLIT_Z))
    body = D(body, cavity())
    add = []
    for cx, cy in LID_SCREWS:                                   # Deckel-Dome mit 45°-Kegel
        add.append(cyl_z(cx, cy, SPLIT_Z - 10, SPLIT_Z, 8))
        add.append(T([cx, cy, SPLIT_Z - 14], Cyl(4.01, r1=0.01, r2=4.0)))
    lip = D(box(0.8, LX - 0.8, 0.8, LY - 0.8, SPLIT_Z - 1, SPLIT_Z + 2.5), box(2.0, LX - 2.0, 2.0, LY - 2.0, SPLIT_Z - 2, SPLIT_Z + 3))
    add.append(D(lip, *[cyl_z(cx, cy, SPLIT_Z - 3, SPLIT_Z + 4, 8.5) for cx, cy in LID_SCREWS]))   # Falz (Regen)
    add.append(D(cyl_z(SPK_X, AY, ZF - 0.5, ZF + 4, SPK_D + 3.8), cyl_z(SPK_X, AY, ZF, ZF + 5, SPK_D + 0.6)))
    add.append(cyl_z(*TRIPOD_XY, ZF - 0.5, ZF + 6, 18))
    for x in (X12_X0 + 8, X12_X0 + X12_L - 10):                 # Auflage-Rippen X1206 (quer)
        add.append(box(x, x + 2, 4, LY - 4, ZF - 0.5, ZF + X12_FOOT))
    # DS18B20-Tasche: Wanne nach innen
    add.append(box(DS_X0 - 2, DS_X1 + 2, DS_Y - DS_W / 2 - 2, DS_Y + DS_W / 2 + 2, ZF - 0.5, DS_DEPTH + 2))
    # PIR-Hülse, Weitwinkel-Rippen, IR-Hülse (vorne)
    add.append(bracket(-0.5, 8.0, PIR_Y - 8.5, PIR_Y + 8.5, PIR_Z - 17, PIR_Z + 8.5, "x", 0.0))
    add.append(D(cyl_x(IRW_Y, IRW_Z, -0.5, 7.0, IRW_D + 6.0), cyl_x(IRW_Y, IRW_Z, -1, 8, 19.2)))
    # Regendach Service-Feld hinten + Wangen
    xo = LX + WALL
    add.append(bracket(xo - 0.5, xo + ROOF_D, ROOF_Y0, ROOF_Y1, SPLIT_Z - 4, SPLIT_Z - 0.5, "x", xo))
    for yy in (ROOF_Y0, ROOF_Y1 - 2):
        add.append(bracket(xo - 0.5, xo + ROOF_D, yy, yy + 2, 26, SPLIT_Z - 0.5, "x", xo))
    # Regendach Auslass (-y)
    yo = -WALL
    add.append(bracket(OUT_X0 - 4, OUT_X1 + 4, yo - 6, yo + 0.5, OUT_Z1 + 1, OUT_Z1 + 6, "-y", yo))
    for xx in (OUT_X0 - 4, OUT_X1 + 2):
        add.append(bracket(xx, xx + 2, yo - 6, yo + 0.5, OUT_Z0 - 5, OUT_Z1 + 6, "-y", yo))
    # Tastenfeld: flache Mulde mit Rand (Folie liegt geschützt 1 mm tiefer)
    body = U(body, *add)

    cut = []
    for cx, cy in LID_SCREWS:
        cut.append(cyl_z(cx, cy, SPLIT_Z - 9, SPLIT_Z + 1, 2.6))
    for dx in np.arange(-15, 16, 5):                            # 1 Lautsprechergitter
        for dy in np.arange(-15, 16, 5):
            if dx * dx + dy * dy < 17 ** 2:
                cut.append(cyl_z(SPK_X + dx, AY + dy, -1, ZF + 1, 3))
    tx, ty = TRIPOD_XY                                          # 2 Stativmutter
    cut.append(cyl_z(tx, ty, -1, ZF + 7, 6.8))
    cut.append(cyl_z(tx, ty, ZF + 0.2, ZF + 7, 11.3 / math.cos(math.pi / 6), fn=6))
    for fx, fy in FEET:
        cut.append(cyl_z(fx, fy, -1, ZF - 0.6, 5.3))
    # 3 DS18B20: Tasche von unten + Kabelloch nach innen
    cut.append(box(DS_X0, DS_X1, DS_Y - DS_W / 2, DS_Y + DS_W / 2, -1, DS_DEPTH))
    cut.append(cyl_z(DS_X1 - 4, DS_Y, DS_DEPTH - 1, DS_DEPTH + 3, 4.5))
    cut.append(cyl_x(PIR_Y, PIR_Z, -WALL - 1, 9, PIR_D))       # 4 PIR
    for dy, dz in ((0, 0), (-3, 0), (3, 0), (0, 3), (0, -3)):   # 5 Mikrofon
        cut.append(cyl_x(MIC_Y + dy, MIC_Z + dz, -WALL - 1, 1, 1.8))
    cut.append(wc_window_cut())                                 # 6 Weitwinkel
    cut.append(cyl_x(IRW_Y, IRW_Z, -WALL - 1, 7.5, IRW_D))      # 7 IR-Modul 120°
    cut.append(cyl_x(USBC_Y, USBC_Z, LX - 1, LX + WALL + 1, USBC_D))           # 8 USB-C
    cut.append(box(LX - 1, LX + WALL + 1, USBC_Y - 1, USBC_Y + 1, USBC_Z + USBC_D / 2 - 0.5, USBC_Z + USBC_D / 2 + 1.2))
    # 9 Tastenfeld: Mulde 1 mm (Folie geschützt) + ein Schlitz fürs Flachkabel
    cut.append(box(LX + WALL - 1.0, LX + WALL + 1, KEY_Y0, KEY_Y0 + KEY_L, KEY_Z0, KEY_Z0 + KEY_H))
    cut.append(box(LX - 1, LX + WALL + 1, KEY_Y0 + KEY_L / 2 - KEY_SLOT[0] / 2, KEY_Y0 + KEY_L / 2 + KEY_SLOT[0] / 2,
                   KEY_Z0 + 2.0, KEY_Z0 + 2.0 + KEY_SLOT[1]))
    st = (INLET_Y1 - INLET_Y0) / INLET_N                         # 10 Luft-Einlass
    for i in range(INLET_N):
        y = INLET_Y0 + i * st + st * 0.25
        cut.append(T([LX + WALL / 2, y + 1.25, INLET_Z0], RBox(WALL + 2, 2.5, INLET_Z1 - INLET_Z0, 1.0)))
    st = (OUT_X1 - OUT_X0) / OUT_N                               # 11 Luft-Auslass
    for i in range(OUT_N):
        x = OUT_X0 + i * st + st * 0.25
        cut.append(T([x + 1.4, -WALL / 2, OUT_Z0], RBox(2.8, WALL + 2, OUT_Z1 - OUT_Z0, 1.2)))
    return D(body, *cut)


def part_ds_cage():
    """Käfig für den DS18B20: Gitterplatte bündig mit dem Boden, 2 Rastnasen (grob). Enden offen (Luft quer)."""
    plate = box(DS_X0 + TOL, DS_X1 - TOL, DS_Y - DS_W / 2 + TOL, DS_Y + DS_W / 2 - TOL, 0.0, 1.6)
    walls = [box(DS_X0 + TOL, DS_X1 - TOL, y0, y0 + 1.2, 1.6, 4.0) for y0 in (DS_Y - DS_W / 2 + TOL, DS_Y + DS_W / 2 - TOL - 1.2)]
    cut = [box(x, x + 2.2, DS_Y - DS_W / 2 + 2, DS_Y + DS_W / 2 - 2, -1, 3) for x in np.arange(DS_X0 + 4, DS_X1 - 4, 4.4)]
    return D(U(plate, *walls), *cut)


def part_feet():
    return U(*[T([fx, fy, -6.0], v5.part_feet()) for fx, fy in FEET])


# ======================= DECKEL ==========================================
def part_lid():
    body = I(outer_shell(), box(-20, LX + 20, -20, LY + 20, SPLIT_Z, LIDTOP + 1))
    body = D(body, box(0.8 + TOL, LX - 0.8 - TOL, 0.8 + TOL, LY - 0.8 - TOL, SPLIT_Z - 1, SPLIT_Z + 2.5 + TOL), cavity())
    ring = D(cyl_z(AX, AY, LIDTOP - 0.1, RING_TOP, 2 * pt.RING_RO), cyl_z(AX, AY, LIDTOP - 1, RING_TOP + 1, 2 * pt.RING_RI))
    cx = CHIM_X
    chim = D(T([cx, AY, LIDTOP], RBox(16, 30, 9, 3)), T([cx, AY, LIDTOP - 1], RBox(10, 24, 7.5, 2)),
             box(cx - 12, cx, AY - 12, AY + 12, LIDTOP - 1, LIDTOP + 7))
    body = U(body, ring, chim, *[cyl_z(x, y, SPLIT_Z + 0.3, TOPZ, 8) for x, y in LID_SCREWS])
    cut = [T([AX, AY, RING_TOP + pt.GROOVE_OFF], Torus(pt.BB_RING_R, pt.GROOVE_R)),
           box(cx - 6, cx + 6, AY - 12, AY + 12, TOPZ - 1, LIDTOP + 1)]
    for x, y in LID_SCREWS:
        cut.append(cyl_z(x, y, SPLIT_Z - 1, LIDTOP + 1, 3.4))
        cut.append(cyl_z(x, y, LIDTOP - 1.8, LIDTOP + 1, 6.5))
    cut.append(box(AX - (pt.SV_L - pt.SV_SHAFT_OFF) - 0.4, AX + pt.SV_SHAFT_OFF + 0.4,
                   AY - pt.SV_W / 2 - 0.4, AY + pt.SV_W / 2 + 0.4, TOPZ - 3, LIDTOP + 1))
    bc = AX - (pt.SV_L / 2 - pt.SV_SHAFT_OFF)
    for dx in (-pt.SV_HOLE_DL / 2, pt.SV_HOLE_DL / 2):
        cut.append(cyl_z(bc + dx, AY, TOPZ - 3, LIDTOP + 1, pt.SV_HOLE_D))
    return D(body, *cut)


# ======================= KOPF + SCHEINWERFER (Kipp-Koordinaten) ==========
def part_head():
    """Kopf v5.2 (pantilt + Status-LED), LED nach y = 0 (Idee #35), 2 Kabellöcher unter den Lampenbechern, 4 Löcher
    für die Lampenbrücke (M3 von innen in Einsätze der Brücke)."""
    top = pt.HH / 2
    cut = [cyl_z(SLED_X, SLED_Y, top - v52.SLED_SOCK_T, top + 1, v52.SLED_SOCK_D),
           cyl_z(SLED_X, SLED_Y, top - pt.SHELL_T - 1, top + 1, v52.SLED_D)]
    for s in (-1, 1):
        cut.append(cyl_z(LAMP_FRONT_X - CUP_LEN - 4.0, s * LAMP_Y, top - pt.SHELL_T - 1, top + 1, 5.0))   # Lampenkabel
        for x in (-6.0, 14.0):
            cut.append(cyl_z(x, s * (LAMP_Y + 4.0), top - pt.SHELL_T - 1, top + 1, 3.4))
    return D(pt.part_head(), *cut)


def lamp_dir(side):
    """Richtung der Lichtachse (Kipp-Koordinaten) und Winkel (Grad): Ziel = Kameraachse in AIM_DIST."""
    c = np.array([LAMP_FRONT_X - CUP_LEN / 2, side * LAMP_Y, LAMP_Z])
    tgt = np.array([CAM_AXIS[0] + AIM_DIST, CAM_AXIS[1], CAM_AXIS[2]])
    d = tgt - c
    d /= np.linalg.norm(d)
    pitch = math.degrees(math.atan2(-d[2], math.hypot(d[0], d[1])))    # + = nach unten
    yaw = math.degrees(math.atan2(d[1], d[0]))                         # + = nach +y
    return c, d, pitch, yaw


def _cup(side):
    """Ein Becher (lokal: Achse +x, Mitte 0), gedreht auf die Lichtachse, eingesetzt an seiner Stelle."""
    c, d, pitch, yaw = lamp_dir(side)
    x0 = -CUP_LEN / 2
    cup = D(cyl_x(0, 0, x0, -x0, CUP_OD), cyl_x(0, 0, x0 + 2.5, -x0 + 1, CUP_ID), cyl_x(0, 0, x0 - 1, x0 + 3, 4.0))
    return T(c, R([0, pitch, yaw], cup)), c


def part_lamp_bridge():
    """Lampenbrücke (1 Teil): 2 Becher (weiss / IR) + Sattel auf dem Kopfdach + Steg hinten. Lässt die Status-LED frei."""
    top = pt.HH / 2
    parts, cuts = [], []
    for s in (-1, 1):
        cup, c = _cup(s)
        parts.append(cup)
        y0, y1 = sorted([s * LAMP_GAP, s * (LAMP_Y + CUP_OD / 2)])
        saddle = D(box(-9.0, LAMP_FRONT_X, y0, y1, top, c[2] - 2.0), cyl_x(c[1], c[2], -20, 60, CUP_OD - 0.5))
        parts.append(saddle)
        for x in (-6.0, 14.0):
            cuts.append(cyl_z(x, s * (LAMP_Y + 4.0), top - 1, top + 6.0, v5.INS_D if hasattr(v5, "INS_D") else 4.0))
        cuts.append(cyl_z(LAMP_FRONT_X - CUP_LEN - 4.0, s * LAMP_Y, top - 1, LAMP_Z, 5.0))            # Kabel nach unten
    parts.append(box(-9.0, -4.0, -LAMP_GAP - 1, LAMP_GAP + 1, top, top + 4.0))                      # Steg hinter der LED
    return D(U(*parts), *cuts)


def lamp_lenses(side):
    """Dummy: Linse des Moduls (weiss = +y, IR = -y), Kipp-Koordinaten."""
    c, d, pitch, yaw = lamp_dir(side)
    x1 = CUP_LEN / 2 - 1.0
    lens = cyl_x(0, 0, x1 - v5.LAMP_MOD_L, x1, v5.LAMP_MOD_D)
    return T(c, R([0, pitch, yaw], lens))


# ======================= INNENLEBEN (Dummies) ============================
def internals():
    d = {}
    cx0, ny = X12_X0 + (X12_L - 4 * 22.0) / 2 + 11.0, AY
    d["cells"] = U(*[cyl_y(cx0 + i * 22.0, X12_Z0 + 1.0 + CELL_D / 2, ny - CELL_L / 2, ny + CELL_L / 2, CELL_D) for i in range(4)])
    d["x1206"] = U(box(X12_X0, X12_X0 + X12_L, AY - X12_W / 2, AY + X12_W / 2, X12_TOP - 1.6, X12_TOP),
                   box(X12_X0 + 2, X12_X0 + X12_L - 2, AY - 38, AY + 38, X12_Z0, X12_Z0 + 1.5),          # Halter-Boden
                   box(X12_X0 + X12_L - 14, X12_X0 + X12_L, AY + 26, AY + 38, X12_TOP, X12_TOP + 11))   # DC-Buchse (Lage ANNAHME)
    px, py = PI_X0, PI_Y0
    d["pi"] = U(box(px, px + PI_L, py, py + PI_W, PI_Z, PI_Z + 1.6), box(px + 66, px + 87, py + 2, py + 54, PI_Z + 1.6, PI_Z + 17.6))
    d["cooler"] = box(px + 25, px + 56, py + 12, py + 44, PI_Z + 1.6, COOL_TOP)
    # Luftkanal: Einlass hinten -> über die USB-Buchsen -> Haube auf dem Kühler
    t = 1.6
    duct = U(box(px + 25, px + 56, py + 12, py + 44, COOL_TOP + 0.3, DUCT_TOP),
             box(px + 50, LX - 0.3, INLET_Y0 - 1, INLET_Y1 + 1, PI_Z + 19, DUCT_TOP))
    duct_in = U(box(px + 25 + t, px + 56 - t, py + 12 + t, py + 44 - t, COOL_TOP, DUCT_TOP - t),
                box(px + 50, LX + 1, INLET_Y0 - 1 + t, INLET_Y1 + 1 - t, PI_Z + 19 + t, DUCT_TOP - t))
    d["duct"] = D(duct, duct_in)
    pz = ZF + 22.0                                                                                 # PCA9685 stehend (-y-Wand)
    d["pca"] = box(4.0, 66.5, 3.5, 5.1, pz, pz + 25.4)
    d["speaker"] = U(cyl_z(SPK_X, AY, ZF, ZF + 3, SPK_D), cyl_z(SPK_X, AY, ZF + 3, ZF + 27, 30))
    d["hub"] = box(14, 62, LY - 24, LY - 2, ZF + 26, ZF + 38)                                     # USB-Hub + Soundkarte
    d["pam"] = box(LX - 20, LX - 2, 4, 22, X12_TOP + 14, X12_TOP + 20)                            # PAM8403 (hinten)
    d["pdt"] = box(LX - 3.5, LX - 2, USBC_Y - 26 - PDT_L, USBC_Y - 26, USBC_Z - PDT_W / 2, USBC_Z + PDT_W / 2)   # PD-Trigger
    d["usbc"] = cyl_x(USBC_Y, USBC_Z, LX - 16, LX + WALL + 4, 15.5)
    d["keys"] = box(LX + WALL - 1.0, LX + WALL - 0.2, KEY_Y0 + 0.5, KEY_Y0 + KEY_L - 0.5, KEY_Z0 + 0.5, KEY_Z0 + KEY_H - 0.5)
    d["wcam"] = T([1.0, WC_Y, WC_Z], R([0, WC_TILT, 0], U(box(0, 1.0, -12.5, 12.5, -14.5, 9.5), cyl_x(0, 0, -5, 0, 8.0))))
    d["irled"] = cyl_x(IRW_Y, IRW_Z, -0.5, 14.0, 18.8)
    d["pir"] = U(box(8, 26, PIR_Y - 5, PIR_Y + 5, PIR_Z - 5, PIR_Z + 5), cyl_x(PIR_Y, PIR_Z, -1, 8, 9.8))
    d["mic"] = box(1, 11, MIC_Y - 7.5, MIC_Y + 7.5, MIC_Z - 6, MIC_Z + 6)
    d["probe"] = cyl_x(DS_Y, DS_DEPTH / 2 + 0.5, DS_X0 + 3, DS_X1 - 6, 6.0)
    d["cage"] = part_ds_cage()
    sb = TOPZ - pt.TAB_TOP_TO_BOTTOM
    bc = AX - (pt.SV_L / 2 - pt.SV_SHAFT_OFF)
    d["servo1"] = U(box(AX - (pt.SV_L - pt.SV_SHAFT_OFF), AX + pt.SV_SHAFT_OFF, AY - 6.2, AY + 6.2, sb, sb + pt.SV_BODY_H),
                    box(bc - 16.25, bc + 16.25, AY - 6.2, AY + 6.2, TOPZ - 2.5, TOPZ))
    d["feet"] = part_feet()
    return d


def placed(tilt=0.0, pan=180.0):
    def pan_frame(n):
        return T([AX, AY, PAN_Z0], R([0, 0, pan], n))

    def tilt_frame(n):
        return pan_frame(T([0, 0, pt.AXZ], R([0, tilt, 0], n)))
    cam3, th = pt.dummies_head()
    P = {"tub": part_tub(), "lid": part_lid(),
         "turntable": pan_frame(pt.part_turntable()),
         "yoke": pan_frame(U(pt.part_yoke(), v5.cable_clip_arm1())), "arm2": pan_frame(U(pt.part_arm2(), v5.cable_clip())),
         "head": tilt_frame(part_head()), "side": tilt_frame(pt.part_sidecover()),
         "diff": tilt_frame(T([SLED_X, SLED_Y, pt.HH / 2], v52.part_diffuser())),
         "bridge": tilt_frame(part_lamp_bridge()),
         "lens_w": tilt_frame(lamp_lenses(+1)), "lens_ir": tilt_frame(lamp_lenses(-1)),
         "servo2": tilt_frame(pt.dummy_tilt_servo()), "horn2": pan_frame(pt.dummy_tilt_horn()), "horn1": pan_frame(pt.dummy_pan_horn()),
         "cam3": tilt_frame(cam3), "therm": tilt_frame(th),
         "balls": T([AX, AY, RING_TOP + pt.GROOVE_OFF - (pt.GROOVE_R - pt.BB_D / 2)], Torus(pt.BB_RING_R, pt.BB_D / 2))}
    P.update(internals())
    return P


def world_tilt(p, tilt, pan=180.0):
    """Punkt in Kipp-Koordinaten -> Welt (für Achsen in den Bildern)."""
    p = np.asarray(p, float)
    p = csg.rotm([0, tilt, 0]) @ p + np.array([0, 0, pt.AXZ])
    p = csg.rotm([0, 0, pan]) @ p + np.array([AX, AY, PAN_Z0])
    return p


def world_dir(d, tilt, pan=180.0):
    return csg.rotm([0, 0, pan]) @ (csg.rotm([0, tilt, 0]) @ np.asarray(d, float))


# ======================= ÖFFNUNGEN (Vergleich) ===========================
OEFFNUNGEN_V54 = [  # Gehäuse v5.4 = v5.3 + Transportsicherung (Unterteil, aussen sichtbar; Gruppen zählen 1 ×)
    "Lautsprechergitter (Boden)", "Stativmutter (Boden)", "Akkuklappe (Boden)", "DS18B20-Durchführung (Boden)",
    "PIR", "Mikrofon", "Weitwinkel-Fenster", "IR-Modul 120°",
    "Service-Fenster (HDMI + USB-C)", "SD-Schlitz", "Lüftungsschlitze (-y)", "Luft-Einlass (über Service-Fenster)",
    "GX16-Ladebuchse", "Lade-LED (Lichtleiter)", "Relais-Buchse GX12", "Reserve-Öffnung GX12", "Taste 1", "Taste 2"]
OEFFNUNGEN_V6 = [
    "Lautsprechergitter (Boden)", "Stativmutter (Boden)", "DS18B20-Tasche mit Käfig (Boden)",
    "PIR", "Mikrofon", "Weitwinkel-Fenster", "IR-Modul 120°",
    "USB-C PD (hinten)", "Tastenfeld 4 Tasten + Lade-LED (1 Kabelschlitz, hinten)", "Luft-Einlass (hinten)",
    "Luft-Auslass (-y)"]


# ======================= BILDER ==========================================
def bilder(sel=()):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import concept_render as cr
    out = os.environ.get("V6_OUT", "out_v6")
    os.makedirs(out, exist_ok=True)
    cr.COL.update({"bridge": (0.95, 0.55, 0.15), "servo2": (0.15, 0.25, 0.6), "horn1": (0.9, 0.9, 0.9), "horn2": (0.9, 0.9, 0.9),
                   "feet": (0.2, 0.2, 0.2), "probe": (0.75, 0.75, 0.78), "cage": (0.95, 0.75, 0.1), "wcam": (0.1, 0.55, 0.2),
                   "irled": (0.75, 0.1, 0.1), "diff": (0.97, 0.97, 0.92), "duct": (0.95, 0.35, 0.1), "cells": (0.25, 0.55, 0.95),
                   "x1206": (0.1, 0.1, 0.12), "pdt": (0.6, 0.1, 0.6), "usbc": (0.3, 0.3, 0.3), "keys": (0.1, 0.1, 0.1)})
    AUSSEN = ("tub", "lid", "turntable", "yoke", "arm2", "head", "side", "diff", "bridge", "lens_w", "lens_ir", "feet",
              "wcam", "irled", "usbc", "keys", "cage")
    W, H = 900, 680
    MW = "ENTWURF v6 – grob, nicht gemessen, nicht druckbar"

    def fig_save(name, img, notes=(), labels=(), proj=None, title=""):
        fig = plt.figure(figsize=(W / 100, H / 100 + 0.9), dpi=100)
        ax = fig.add_axes([0, 0.9 / (H / 100 + 0.9), 1, H / (H + 90)])
        ax.imshow(img); ax.set_axis_off()
        for txt, p, dx, dy in labels:
            u, v = proj(p)
            ax.annotate(txt, (u, v), (u + dx, v + dy), fontsize=8, color="k",
                        arrowprops=dict(arrowstyle="-", color="0.3", lw=0.7),
                        bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="0.6", lw=0.5))
        fig.text(0.01, 0.985, title, fontsize=11, weight="bold", va="top")
        fig.text(0.99, 0.985, MW, fontsize=8, color="#b00", ha="right", va="top")
        for i, n in enumerate(notes):
            fig.text(0.01, 0.075 - i * 0.025, n, fontsize=8, va="top")
        fig.savefig(f"{out}/{name}.png"); plt.close(fig)
        print(name, flush=True)

    if not sel or "1" in sel:
        P = placed(-10, 160)
        img, proj = cr.render({k: P[k] for k in AUSSEN}, [-1.25, -1.0, 0.6], W=W, H=H)
        fig_save("v6_1_schraeg_vorne", img, proj=proj, title="1 · schräg vorne",
                 labels=[("Weitwinkel", (-WALL, WC_Y, WC_Z), -150, -10), ("IR 120°", (-WALL, IRW_Y, IRW_Z), -60, 60),
                         ("PIR", (-WALL, PIR_Y, PIR_Z), -130, 50), ("Mikrofon", (-WALL, MIC_Y, MIC_Z), -150, -60),
                         ("Auslass + Regendach", ((OUT_X0 + OUT_X1) / 2, -WALL - 3, OUT_Z1), 40, 60),
                         ("Lampenbrücke weiss + IR", world_tilt((25, 0, LAMP_Z + 8), -10, 160), 60, -40)],
                 notes=["Aussen %.0f × %.0f × %.0f mm (Unterteil + Deckel), Kanten R %.0f; Kopf, Gabel, Drehteller wie v5.2 / v5.3." % (OUT_W, OUT_D, LIDTOP, R_EDGE),
                        "Kein Service-Fenster, kein SD-Schlitz, keine Akkuklappe, keine GX-Buchsen mehr."])
    if not sel or "2" in sel:
        P = placed(-10, 200)
        img, proj = cr.render({k: P[k] for k in AUSSEN}, [1.25, 0.85, 0.5], W=W, H=H)
        xo = LX + WALL
        fig_save("v6_2_schraeg_hinten", img, proj=proj, title="2 · schräg hinten: Service-Feld unter einem Regendach",
                 labels=[("USB-C PD (IP67, Kappe)", (xo, USBC_Y, USBC_Z), 70, 50),
                         ("Tastenfeld 4 Tasten + Lade-LED", (xo, KEY_Y0 + KEY_L / 2, KEY_Z0 + KEY_H / 2), 60, 90),
                         ("Luft-Einlass", (xo, (INLET_Y0 + INLET_Y1) / 2, INLET_Z1), 80, -60),
                         ("Kabelkamin", (CHIM_X, AY, LIDTOP + 9), 40, -80)],
                 notes=["Tasten: Ein/Aus (PSW am X1206), «Schutz» (GPIO 12), 2 frei; Lade-LED (GPIO 13) im selben Feld.",
                        "Ein Regendach über Einlass, Tasten und USB-C (Wangen links/rechts)."])
    if not sel or "3" in sel:
        P = placed(0, 180)
        bx = box(-30, LX + 30, AY, LY + 30, -30, 200)          # Schnitt bei y = AY (Mitte), Blick von -y
        keys = ("tub", "lid", "cells", "x1206", "pi", "cooler", "duct", "pca", "speaker", "hub", "pam", "pdt", "usbc", "keys",
                "wcam", "pir", "mic", "probe", "cage", "servo1", "feet", "turntable", "yoke", "head", "bridge", "lens_w",
                "cam3", "therm", "servo2", "diff")
        img, proj = cr.render({k: I(P[k], bx) for k in keys if k in P}, [0.0, -1.0, 0.12], W=W, H=H)
        fig_save("v6_3_Schnitt_X1206_Pi", img, proj=proj, title="3 · Schnitt in der Mitte (y = %.0f): X1206 unter dem Pi 5" % AY,
                 labels=[("4 × 21700 (X1206, ANNAHME Höhe)", (X12_X0 + 52, AY, X12_Z0 + 8), 60, 110),
                         ("X1206 108 × 85", (X12_X0 + 78, AY, X12_TOP - 1), 80, -300),
                         ("Pi 5 (Pogo-Pins, Abstand ANNAHME)", (PI_X0 + 5, AY, PI_Z + 1), -20, -200),
                         ("Active Cooler + Luftkanal", (PI_X0 + 45, AY, DUCT_TOP - 1), 20, -190),
                         ("Lautsprecher nach unten", (SPK_X, AY, ZF + 20), 110, -310),
                         ("Pan-Servo", (AX, AY, TOPZ - 10), -150, -60),
                         ("Trennfuge Deckel", (LX + 2, AY, SPLIT_Z), 30, -110),
                         ("USB-C + PD-Trigger", (LX + 2, USBC_Y, USBC_Z), 20, 90)],
                 notes=["Höhen (mm): X1206 %.0f (Annahme) + Abstand %.0f (Annahme) + Pi + Cooler %.0f + Kanal 4 -> Deckel innen z %.1f." % (X12_H, X12_PI_GAP, COOL_H, TOPZ),
                        "SD-Karte und Zellen: Deckel ab, Pi + X1206 als Block herausheben (keine Klappe, kein Schlitz)."])
    if not sel or "4" in sel:
        fig = plt.figure(figsize=(15, 6.8), dpi=100)
        for i, tilt in enumerate((0.0, -25.0)):
            P = placed(tilt, 180)
            keys = ("turntable", "yoke", "arm2", "head", "side", "diff", "bridge", "lens_w", "lens_ir", "cam3", "therm", "lid")
            bx = box(-40, 90, -40, 140, LIDTOP - 4, 300)
            img, proj = cr.render({k: I(P[k], bx) for k in keys}, [0.0, -1.0, 0.0], W=560, H=560, zoom=0.62)
            ax = fig.add_axes([i * 0.34, 0.17, 0.34, 0.75]); ax.imshow(img); ax.set_axis_off()
            L = 220.0
            for nm, side, col in (("weiss", +1, "#e0a000"), ("IR", -1, "#c00000")):
                c, d, pitch, yaw = lamp_dir(side)
                a = world_tilt(c + d * (CUP_LEN / 2), tilt); b = a + world_dir(d, tilt) * L
                (u0, v0), (u1, v1) = proj(a), proj(b)
                ax.plot([u0, u1], [v0, v1], color=col, lw=1.8, ls="--", label=f"Lichtachse {nm}")
            a = world_tilt(np.array(CAM_AXIS) + [1.5, 0, 0], tilt); b = a + world_dir([1, 0, 0], tilt) * L
            (u0, v0), (u1, v1) = proj(a), proj(b)
            ax.plot([u0, u1], [v0, v1], color="#0060d0", lw=2.0, label="Kameraachse (Camera Module 3)")
            ax.set_title(f"Neigung {tilt:+.0f}°: Lampen kippen mit", fontsize=10)
            if i == 0:
                ax.legend(loc="lower left", fontsize=8)
        P = placed(0.0, 180)
        keys = ("yoke", "arm2", "head", "side", "diff", "bridge", "lens_w", "lens_ir", "cam3", "therm")
        img, proj = cr.render({k: P[k] for k in keys}, [-1.0, 0.0, 0.0], W=560, H=560, zoom=0.9)
        ax = fig.add_axes([0.66, 0.17, 0.34, 0.75]); ax.imshow(img); ax.set_axis_off()
        for nm, side, col in (("weiss", +1, "#e0a000"), ("IR", -1, "#c00000")):
            u, v = proj(world_tilt(lamp_dir(side)[0] + [CUP_LEN / 2, 0, 0], 0.0))
            ax.plot([u], [v], "x", color=col, ms=12, mew=2.5)
            ax.annotate(nm, (u, v), (u + (60 if side < 0 else -80), v - 60), fontsize=9, color=col,
                        arrowprops=dict(arrowstyle="-", color=col, lw=0.8))
        u, v = proj(world_tilt(np.array(CAM_AXIS) + [8, 0, 0], 0.0))
        ax.plot([u], [v], "o", mfc="none", color="#0060d0", ms=12, mew=2.5)
        ax.annotate("Kamera", (u, v), (u + 70, v + 60), fontsize=9, color="#0060d0", arrowprops=dict(arrowstyle="-", color="#0060d0", lw=0.8))
        ax.set_title("von vorne: Lichtachsen (×) und Kameraachse (o)", fontsize=10)
        c, d, pitch, yaw = lamp_dir(+1)
        c2, d2, pitch2, yaw2 = lamp_dir(-1)
        fig.text(0.01, 0.985, "4 · Kopf mit Lampenbrücke: Lichtachsen und Kameraachse (Seitenansicht von -y)", fontsize=11, weight="bold", va="top")
        fig.text(0.99, 0.985, MW, fontsize=8, color="#b00", ha="right", va="top")
        fig.text(0.01, 0.15, "Becher Mitte %.1f mm über der Kippachse, %.1f mm links/rechts; Kamera-Linse bei y %.1f, z %.1f (Kopf)." % (LAMP_Z, LAMP_Y, CAM_AXIS[1], CAM_AXIS[2]), fontsize=9, va="top")
        fig.text(0.01, 0.115, "Lichtachsen auf die Kameraachse in %.0f m gerichtet: weiss %.2f° nach unten / %.2f° seitlich, IR %.2f° / %.2f°." % (AIM_DIST / 1000, pitch, yaw, pitch2, yaw2), fontsize=9, va="top")
        fig.text(0.01, 0.08, "Abstand Lampe <-> Kamera ca. %.0f mm: der Lichtfleck liegt in 2 m %.1f°, in 8 m %.1f° neben der Bildmitte – praktisch immer mitten im Bild." % (
            math.hypot(LAMP_Z - CAM_AXIS[2], LAMP_Y - CAM_AXIS[1]), *[abs(math.degrees(math.atan(math.hypot(LAMP_Z - CAM_AXIS[2], LAMP_Y - CAM_AXIS[1]) / D)) - math.degrees(math.atan(math.hypot(LAMP_Z - CAM_AXIS[2], LAMP_Y - CAM_AXIS[1]) / AIM_DIST))) for D in (2000.0, 8000.0)]), fontsize=9, va="top")
        fig.text(0.01, 0.045, "Seitenansicht: Achse weiss liegt hinter IR. Achsen auf 220 mm gekürzt. Status-LED neu in der Mitte zwischen den Bechern (Idee #35).", fontsize=9, va="top")
        fig.savefig(f"{out}/v6_4_Kopf_Lichtachsen.png"); plt.close(fig); print("4", flush=True)
    if not sel or "5" in sel:
        P = placed(0, 180)
        img, proj = cr.render({k: P[k] for k in ("tub", "feet", "cage", "probe", "lid")}, [-0.45, -0.7, -1.0], W=W, H=H)
        fig_save("v6_5_Unterseite_DS18B20", img, proj=proj, title="5 · Unterseite: DS18B20 im Käfig (Schatten), Lautsprecher, Stativmutter",
                 labels=[("DS18B20 in Tasche, Käfig bündig", ((DS_X0 + DS_X1) / 2, DS_Y, 0), 40, 120),
                         ("1/4\"-Stativmutter", (*TRIPOD_XY, 0), 60, 90), ("Lautsprecher", (SPK_X, AY, 0), 60, -120),
                         ("Boden ganz zu (keine Akkuklappe)", (X12_X0 + 50, AY, 0), 60, 40)],
                 notes=["Füsse in den Ecken wie v5.3 (Mulden im Halter Wand / Baum). Käfig: Schlitze + offene Enden, Fühler ohne Sonne.",
                        "Fühler liegt waagrecht 9 mm tief im Boden; Kabel durch ein Loch am Ende der Tasche nach innen."])


if __name__ == "__main__":
    print("Unterteil + Deckel aussen: %.1f × %.1f × %.1f mm (mit Füssen +6)" % (OUT_W, OUT_D, LIDTOP))
    print("Trennfuge z %.1f, Deckel innen z %.1f, Pi unten z %.1f, Cooler oben z %.1f" % (SPLIT_Z, TOPZ, PI_Z, COOL_TOP))
    print("Kippachse z %.1f, Kopf oben z %.1f, Lampenbrücke oben z %.1f" % (PAN_Z0 + pt.AXZ, PAN_Z0 + pt.AXZ + pt.HH / 2,
                                                                            PAN_Z0 + pt.AXZ + LAMP_Z + CUP_OD / 2))
    for s in (1, -1):
        c, d, p, y = lamp_dir(s)
        print("Lampe", "weiss" if s > 0 else "IR", "Mitte", c.round(1), "nach unten %.2f°, seitlich %.2f°" % (p, y))
    print("Öffnungen v5.4:", len(OEFFNUNGEN_V54), " v6:", len(OEFFNUNGEN_V6))
    if len(sys.argv) > 1 and sys.argv[1] == "bilder":
        bilder(sys.argv[2:])
