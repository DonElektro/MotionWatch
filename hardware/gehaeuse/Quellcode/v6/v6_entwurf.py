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

Runde 2 (Besitzer, 30.11.2026):
- EIN Lampenhalter für weiss + IR + Status-LED (LED ganz oben), Lampen zielen weiter in die Bildmitte der Kopfkamera
- Kippachse möglichst zentrisch: Halter an der Kippachse (Arm-2-Seite, aussen), Schwerpunkt Kopf + Halter auf der Achse
- Ladebuchse Hohlstecker 5,5 / 2,1 mm (Einbau mit Mutter, Kappe) statt USB-C PD
- grosse Kabeldurchführung im Deckel mit Verschlussteilen (Tüllenplatte, Kammklemme, Blindplatte)
Runde 1 bleibt erzeugbar: «python3 v6_entwurf.py bilder_r1», Masse «python3 v6_entwurf.py masse».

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

# ======================= RUNDE 3: KOPF-GRÖSSE (vor allen abgeleiteten Werten) =====
# Runde 3: Kopf 66 breit × 64 hoch statt 58 × 58 (Kamera und Wärmebild übereinander mit Luft für Flachkabel und Stecker, siehe
# kopf_pruefung()) und Kippachse 43 statt 40 mm über dem Drehteller (der höhere Kopf streift sonst beim Kippen den Gabelboden).
# pantilt.py bleibt unverändert; nur in diesem Prozess werden die Werte gesetzt. Runde 1 / 2 rechnen mit dem alten Kopf:
# «bilder_r1», «bilder_r2», «masse» wählen ihn selbst, sonst V6_KOPF=v5 setzen.
R3_HW, R3_HH, R3_AXZ = 66.0, 64.0, 43.0
V6_KOPF = os.environ.get("V6_KOPF") or ("v5" if sys.argv[1:2] and sys.argv[1] in ("bilder_r1", "bilder_r2", "masse", "balance") else "r3")


def _kopf_setzen(hw, hh, axz):
    """Kopfmasse in pantilt setzen und die daraus abgeleiteten Werte neu rechnen (wie in pantilt.py)."""
    pt.HW, pt.HH, pt.AXZ = hw, hh, axz
    pt.A1 = pt.HW / 2 + pt.GAP
    pt.TAB_TOP = pt.A1 + pt.ARM_HORN_RECESS - pt.HORN_TOP
    pt.TAB_Y0 = pt.TAB_TOP - pt.SV_TAB_T
    pt.ARM2_SCREWS = [(-7.0, -(pt.A1 + pt.ARM_T + pt.ARM2_FOOT_D / 2)), (7.0, -(pt.A1 + pt.ARM_T + pt.ARM2_FOOT_D / 2))]
    pt.BASE_Y0, pt.BASE_Y1 = -(pt.A1 + pt.ARM_T + pt.ARM2_FOOT_D), pt.A1 + pt.ARM_T
    pt.BOSS_YZ = [(sy * (pt.HW / 2 - 6.5), sz * (pt.HH / 2 - 6.5)) for sy in (-1, 1) for sz in (-1, 1)]
    pt.OPEN_Y = -pt.HW / 2 + pt.SHELL_T
    pt.SIDE_SCREWS = [(-4.0, pt.HH / 2 - 5.5, True), (10.5, pt.HH / 2 - 5.5, True), (-4.0, -(pt.HH / 2 - 5.5), False)]


if V6_KOPF == "r3":
    _kopf_setzen(R3_HW, R3_HH, R3_AXZ)

# Scheinwerfer als Parameter (Runde 3). Runde 1 / 2: Modul v5 Ø18,8 × 14 (gemessen). Runde 3 nach der Abklärung
# gehaeuse_v6/scheinwerfer.md (01.12.2026): ILS PowerStar Ø20 – weiss ILH-ON01-STWH-SC211-WIR200 + Linse Carclo 10196
# (Ø20 × 10), IR 850 nm ILH-IN01-85SL-SC211-WIR200 (50°); Stern 3,85 hoch, Baulänge mit Linse ca. 14; hinten Alu-Scheibe
# Ø20 × 2 + Wärmeleitpad 0,5; Litzen vorne am Stern -> Kerbe 3 × 2 im Becher nach hinten; 2 mm Luft zwischen den Bechern.
if V6_KOPF == "r3":
    LAMP_D, LAMP_L = 20.0, 14.0                  # Stern / Linse Ø20, Stern + Linse 3,85 + 10
    LAMP_FIX = "Stern + Linse von hinten, vorne Schulter Ø18, hinten Alu-Scheibe Ø20 × 2 + Klemmring (2 × M2)"
    LAMP_CABLE = (3.0, 2.0)                      # Kerbe für die Litzen (breit, tief), vom Stern nach hinten
    LAMP_BACK = 2.5                              # Alu-Scheibe 2 + Wärmeleitpad 0,5
    LAMP_FRONT_LIP, LAMP_LIP_D, LAMP_RING = 1.2, 18.0, 1.5   # Schulter vorne, Öffnung, Klemmring hinten
    LAMP_AIR = 2.0                               # Luft zwischen den Bechern
    G_LAMP_R3 = 5.5                              # g pro Lampe mit Linse + Alu-Scheibe (geschätzt, scheinwerfer.md 5–6 g)
else:
    LAMP_D, LAMP_L = v5.LAMP_MOD_D, v5.LAMP_MOD_L
    LAMP_FIX = "Madenschraube M3 von oben (oder Silikon)"
    LAMP_BACK = 2.5
    LAMP_AIR = 1.0
LAMP_CABLE_D = 4.0                               # Runde 1 / 2: Loch im Becherboden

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
SPK_X, SPK_D = 30.0, 41.0                # Runder Lautsprecher Ø 40 mm, 4 Ω, 3 W (z. B. XLY) nach unten (wie v5)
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
KEY_Z0_R2 = 14.0                         # Runde 2: Tastenfeld UNTER die Buchse (in Runde 1 lagen USB-C und Tastenfeld übereinander)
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

# ======================= RUNDE 2 =========================================
# Ladebuchse: Hohlstecker 5,5 / 2,1 mm, Einbau mit Mutter + Kappe – ANNAHME Gewinde M12 (Loch 12,2; es gibt auch M8 / M11)
DC_D, DC_Y, DC_Z = 12.2, 70.0, 44.0      # gleiche Stelle wie USB-C in Runde 1
DC_FLANGE_D, DC_CAP_D, DC_CAP_L = 15.0, 15.5, 9.0
FUSE_L, FUSE_W, FUSE_H = 30.0, 13.0, 10.0  # Sicherungshalter Inline 5 A (wie v5.2)
ROOF_D2 = 13.0                           # Regendach tiefer, damit die Kappe darunter bleibt
# Lampenhalter an der Kippachse (Kipp-Koordinaten, -y = Arm-2-Seite)
ARM2_OUT = pt.A1 + pt.ARM_T              # 35,5 Aussenseite Arm 2
BRG_ID, BRG_OD, BRG_W = 8.0, 16.0, 5.0   # ANNAHME Kugellager 688-2RS (8 × 16 × 5) in Arm 2 (Arm 5 mm dick)
TUBE_OD, TUBE_ID = 8.0, 6.0              # ANNAHME Alu-Rohr 8 × 1, im Seitendeckel eingeklebt, Kabel laufen innen
LH_Y0 = -(ARM2_OUT + 1.0)                # Nabe innen (1 mm Luft zu Arm 2)
ARM2_RIB_D = 4.0                         # Rippen von Arm 2 neu nur 4 mm nach aussen (Runde 1: 8)
ARM2_FOOT_D2 = 5.0                       # Fuss von Arm 2 neu 5 statt 9 mm (der Halter dreht darüber), Schrauben näher am Arm
LH_PL_Y1 = -(ARM2_OUT + 5.5)             # Halter: Platte innen (-41), davor nur die Nabe (Ø LH_HUB_D) -> frei an den Rippen
LH_PL_T = 2.5
LH_HUB_D = 30.0                          # Nabe Ø30 (Abstand zu den Rippen von Arm 2: ab r 19)
LH_PITCH = 0.0                           # wird unten gesetzt (Becher übereinander, 1 mm Steg)
# Lage der Becher: so, dass der Schwerpunkt von Kopf + Halter + Lampen auf der Kippachse liegt
# (aus «python3 v6_entwurf.py masse» gerechnet, Gewichte ANNAHME, siehe masse())
LH_XC, LH_DZ = (-9.2, -2.2) if V6_KOPF == "v5" else (-11.2, -2.9)   # Runde 3: aus masse_r3
# Deckel: grosse Kabeldurchführung statt Kabelkamin
PORT_X, PORT_L, PORT_W, PORT_R = 94.0, 26.0, 44.0, 4.0    # Öffnung (x-Länge, y-Breite)
PORT_RIM, PORT_H = 7.0, 5.0                                # Kragen: Wand 7 (Einsätze M3), 5 mm hoch (Regen)
GASKET_T = 1.5                                             # Flachdichtung TPU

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
CUP_ID = LAMP_D + 0.4
CUP_OD = CUP_ID + 2 * 2.2
CUP_LEN = 2.5 + LAMP_BACK + LAMP_L + 1.0      # wie Lampenhalter v5 (Boden, Kabelraum, Modul, 1 mm zurück)
if V6_KOPF == "r3":
    CUP_LEN = LAMP_FRONT_LIP + LAMP_L + LAMP_BACK + LAMP_RING    # Schulter, Linse + Stern, Alu-Scheibe, Klemmring
LAMP_Y = LAMP_GAP + CUP_OD / 2           # Mitte Becher (y)
LAMP_Z = pt.HH / 2 + 1.6 + CUP_OD / 2    # Mitte Becher über der Kippachse
LH_PITCH = CUP_OD + LAMP_AIR
LH_Y = LH_PL_Y1 - LH_PL_T - CUP_OD / 2 + 0.6       # Mitte Becher (y), Becher an der Platte
LH_ZW, LH_ZI = LH_DZ + LH_PITCH / 2, LH_DZ - LH_PITCH / 2   # weiss oben, IR unten
LH_TOP = LH_ZW + CUP_OD / 2 + 3.0                  # Oberseite LED-Sockel (Status-LED ganz oben)
LH_XR = LH_XC - CUP_LEN / 2                        # Becher hinten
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


def part_tub(runde=2):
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
    rd = ROOF_D if runde == 1 else ROOF_D2
    add.append(bracket(xo - 0.5, xo + rd, ROOF_Y0, ROOF_Y1, SPLIT_Z - 4, SPLIT_Z - 0.5, "x", xo))
    for yy in (ROOF_Y0, ROOF_Y1 - 2):
        add.append(bracket(xo - 0.5, xo + rd, yy, yy + 2, 26 if runde == 1 else 11.0, SPLIT_Z - 0.5, "x", xo))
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
    if runde == 1:
        cut.append(cyl_x(USBC_Y, USBC_Z, LX - 1, LX + WALL + 1, USBC_D))       # 8 USB-C
        cut.append(box(LX - 1, LX + WALL + 1, USBC_Y - 1, USBC_Y + 1, USBC_Z + USBC_D / 2 - 0.5, USBC_Z + USBC_D / 2 + 1.2))
    else:                                                       # 8 Hohlstecker-Buchse 5,5 / 2,1 (Runde 2)
        cut.append(cyl_x(DC_Y, DC_Z, LX - 1, LX + WALL + 1, DC_D))
        cut.append(box(LX - 1, LX + WALL + 1, DC_Y - 1, DC_Y + 1, DC_Z + DC_D / 2 - 0.5, DC_Z + DC_D / 2 + 1.0))   # Verdrehschutz
    # 9 Tastenfeld: Mulde 1 mm (Folie geschützt) + ein Schlitz fürs Flachkabel
    kz = KEY_Z0 if runde == 1 else KEY_Z0_R2
    cut.append(box(LX + WALL - 1.0, LX + WALL + 1, KEY_Y0, KEY_Y0 + KEY_L, kz, kz + KEY_H))
    cut.append(box(LX - 1, LX + WALL + 1, KEY_Y0 + KEY_L / 2 - KEY_SLOT[0] / 2, KEY_Y0 + KEY_L / 2 + KEY_SLOT[0] / 2,
                   kz + 2.0, kz + 2.0 + KEY_SLOT[1]))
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
    ww = 1.6 if globals().get("V6_RUNDE", 0) >= 8 else 1.2               # Runde 8: Wände 1,6 (Mindestwand), innen 8,2 frei
    walls = [box(DS_X0 + TOL, DS_X1 - TOL, y0, y0 + ww, 1.6, 4.0) for y0 in (DS_Y - DS_W / 2 + TOL, DS_Y + DS_W / 2 - TOL - ww)]
    cut = [box(x, x + 2.2, DS_Y - DS_W / 2 + 2, DS_Y + DS_W / 2 - 2, -1, 3) for x in np.arange(DS_X0 + 4, DS_X1 - 4, 4.4)]
    return D(U(plate, *walls), *cut)


def part_feet():
    return U(*[T([fx, fy, -6.0], v5.part_feet()) for fx, fy in FEET])


# ======================= DECKEL ==========================================
def part_lid(runde=2):
    body = I(outer_shell(), box(-20, LX + 20, -20, LY + 20, SPLIT_Z, LIDTOP + 1))
    body = D(body, box(0.8 + TOL, LX - 0.8 - TOL, 0.8 + TOL, LY - 0.8 - TOL, SPLIT_Z - 1, SPLIT_Z + 2.5 + TOL), cavity())
    ring = D(cyl_z(AX, AY, LIDTOP - 0.1, RING_TOP, 2 * pt.RING_RO), cyl_z(AX, AY, LIDTOP - 1, RING_TOP + 1, 2 * pt.RING_RI))
    if runde == 2:
        return part_lid_r2()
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
    lens = cyl_x(0, 0, x1 - LAMP_L, x1, LAMP_D)
    return T(c, R([0, pitch, yaw], lens))


# ======================= INNENLEBEN (Dummies) ============================
def internals(runde=2):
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
    if runde == 1:
        d["pdt"] = box(LX - 3.5, LX - 2, USBC_Y - 26 - PDT_L, USBC_Y - 26, USBC_Z - PDT_W / 2, USBC_Z + PDT_W / 2)   # PD-Trigger
        d["usbc"] = cyl_x(USBC_Y, USBC_Z, LX - 16, LX + WALL + 4, 15.5)
    else:
        d.update(dc_dummies())
    d["keys"] = box(LX + WALL - 1.0, LX + WALL - 0.2, KEY_Y0 + 0.5, KEY_Y0 + KEY_L - 0.5, (KEY_Z0 if runde == 1 else KEY_Z0_R2) + 0.5, (KEY_Z0 if runde == 1 else KEY_Z0_R2) + KEY_H - 0.5)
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


def placed(tilt=0.0, pan=180.0, runde=2):
    def pan_frame(n):
        return T([AX, AY, PAN_Z0], R([0, 0, pan], n))

    def tilt_frame(n):
        return pan_frame(T([0, 0, pt.AXZ], R([0, tilt, 0], n)))
    cam3, th = pt.dummies_head()
    if runde == 2:
        return placed_r2(tilt, pan)
    P = {"tub": part_tub(1), "lid": part_lid(1),
         "turntable": pan_frame(pt.part_turntable()),
         "yoke": pan_frame(U(pt.part_yoke(), v5.cable_clip_arm1())), "arm2": pan_frame(U(pt.part_arm2(), v5.cable_clip())),
         "head": tilt_frame(part_head()), "side": tilt_frame(pt.part_sidecover()),
         "diff": tilt_frame(T([SLED_X, SLED_Y, pt.HH / 2], v52.part_diffuser())),
         "bridge": tilt_frame(part_lamp_bridge()),
         "lens_w": tilt_frame(lamp_lenses(+1)), "lens_ir": tilt_frame(lamp_lenses(-1)),
         "servo2": tilt_frame(pt.dummy_tilt_servo()), "horn2": pan_frame(pt.dummy_tilt_horn()), "horn1": pan_frame(pt.dummy_pan_horn()),
         "cam3": tilt_frame(cam3), "therm": tilt_frame(th),
         "balls": T([AX, AY, RING_TOP + pt.GROOVE_OFF - (pt.GROOVE_R - pt.BB_D / 2)], Torus(pt.BB_RING_R, pt.BB_D / 2))}
    P.update(internals(1))
    return P


def world_tilt(p, tilt, pan=180.0):
    """Punkt in Kipp-Koordinaten -> Welt (für Achsen in den Bildern)."""
    p = np.asarray(p, float)
    p = csg.rotm([0, tilt, 0]) @ p + np.array([0, 0, pt.AXZ])
    p = csg.rotm([0, 0, pan]) @ p + np.array([AX, AY, PAN_Z0])
    return p


def world_dir(d, tilt, pan=180.0):
    return csg.rotm([0, 0, pan]) @ (csg.rotm([0, tilt, 0]) @ np.asarray(d, float))


# ======================= RUNDE 2: DECKEL MIT GROSSER KABELDURCHFÜHRUNG =====
PORT_C = (PORT_X, AY)
PORT_OL, PORT_OW = PORT_L + 2 * PORT_RIM, PORT_W + 2 * PORT_RIM          # Kragen aussen
PORT_INS = [(sx * (PORT_L / 2 + PORT_RIM / 2), sy * (PORT_W / 2 + PORT_RIM / 2)) for sx in (-1, 1) for sy in (-1, 1)]
PLATE_T, SKIRT_T, SKIRT_H = 3.0, 1.6, 3.5                                  # Verschlussplatte, Tropfkante rundum
PLATE_L, PLATE_W = PORT_OL + 2 * (SKIRT_T + 0.4), PORT_OW + 2 * (SKIRT_T + 0.4)


def part_lid_r2():
    """Deckel Runde 2: wie Runde 1, aber statt Kabelkamin eine grosse Öffnung 26 × 44 mit Kragen (6 mm, gegen Wasser
    auf dem Deckel) und 4 Gewindeeinsätzen M3 für die Verschlussteile."""
    body = I(outer_shell(), box(-20, LX + 20, -20, LY + 20, SPLIT_Z, LIDTOP + 1))
    body = D(body, box(0.8 + TOL, LX - 0.8 - TOL, 0.8 + TOL, LY - 0.8 - TOL, SPLIT_Z - 1, SPLIT_Z + 2.5 + TOL), cavity())
    ring = D(cyl_z(AX, AY, LIDTOP - 0.1, RING_TOP, 2 * pt.RING_RO), cyl_z(AX, AY, LIDTOP - 1, RING_TOP + 1, 2 * pt.RING_RI))
    px, py = PORT_C
    collar = T([px, py, LIDTOP - 0.1], RBox(PORT_OL, PORT_OW, PORT_H + 0.1, PORT_R + PORT_RIM))
    body = U(body, ring, collar, *[cyl_z(x, y, SPLIT_Z + 0.3, TOPZ, 8) for x, y in LID_SCREWS])
    cut = [T([AX, AY, RING_TOP + pt.GROOVE_OFF], Torus(pt.BB_RING_R, pt.GROOVE_R)),
           T([px, py, TOPZ - 1], RBox(PORT_L, PORT_W, LIDTOP + PORT_H - TOPZ + 2, PORT_R))]
    for ix, iy in PORT_INS:
        cut.append(cyl_z(px + ix, py + iy, LIDTOP + PORT_H - 6.0, LIDTOP + PORT_H + 1, 4.0))   # Einsatz M3 × 5,7
    for x, y in LID_SCREWS:
        cut.append(cyl_z(x, y, SPLIT_Z - 1, LIDTOP + 1, 3.4))
        cut.append(cyl_z(x, y, LIDTOP - 1.8, LIDTOP + 1, 6.5))
    cut.append(box(AX - (pt.SV_L - pt.SV_SHAFT_OFF) - 0.4, AX + pt.SV_SHAFT_OFF + 0.4,
                   AY - pt.SV_W / 2 - 0.4, AY + pt.SV_W / 2 + 0.4, TOPZ - 3, LIDTOP + 1))
    bc = AX - (pt.SV_L / 2 - pt.SV_SHAFT_OFF)
    for dx in (-pt.SV_HOLE_DL / 2, pt.SV_HOLE_DL / 2):
        cut.append(cyl_z(bc + dx, AY, TOPZ - 3, LIDTOP + 1, pt.SV_HOLE_D))
    return D(body, *cut)


def part_gasket():
    """Flachdichtung TPU 1,5 mm (X2D), liegt auf dem Kragen. Lokal: Mitte Öffnung, z 0 = Kragen oben."""
    g = D(T([0, 0, 0], RBox(PORT_OL, PORT_OW, GASKET_T, PORT_R + PORT_RIM)), T([0, 0, -1], RBox(PORT_L, PORT_W, GASKET_T + 2, PORT_R)))
    return D(g, *[cyl_z(x, y, -1, GASKET_T + 1, 3.4) for x, y in PORT_INS])


def _plate_base(z0=GASKET_T):
    """Grundplatte der Verschlussteile (lokal, z0 = Unterseite auf der Dichtung) mit Tropfkante und 4 Schraubenlöchern."""
    top = T([0, 0, z0], RBox(PLATE_L, PLATE_W, PLATE_T, PORT_R + PORT_RIM + SKIRT_T))
    skirt = D(T([0, 0, z0 - SKIRT_H - GASKET_T], RBox(PLATE_L, PLATE_W, SKIRT_H + GASKET_T + 0.1, PORT_R + PORT_RIM + SKIRT_T)),
              T([0, 0, z0 - SKIRT_H - GASKET_T - 1], RBox(PORT_OL + 0.8, PORT_OW + 0.8, SKIRT_H + GASKET_T + 1.2, PORT_R + PORT_RIM + 0.4)))
    cut = []
    for x, y in PORT_INS:
        cut.append(cyl_z(x, y, z0 - 1, z0 + PLATE_T + 1, 3.4))
        cut.append(cyl_z(x, y, z0 + PLATE_T - (1.2 if globals().get("V6_RUNDE", 0) >= 8 else 1.8), z0 + PLATE_T + 1, 6.4))   # R8: Boden 1,8 (Linsenkopf)
    return U(top, skirt), cut


GLAND_M16 = (0.0, -12.0, 16.2)             # grosse Membrantülle (Bündel), Loch Ø16 – (u, v, Loch). Flach statt M16-Kabel-
#                                            verschraubung: der Lampenhalter dreht nur ca. 22 mm über dem Deckel vorbei
GROMMETS = [(-6.5, 4.5, 10.0), (6.5, 4.5, 10.0)]   # Gummitüllen für 1 Kabel Ø3–5 (ANNAHME Loch 10)
FPC_SLOT = (0.0, 16.0, 18.0, 2.2)          # Schlitz Kamera-Flachkabel (u, v, Länge in u, Breite), TPU-Lippe darüber


def part_closure_a():
    """Variante A «Tüllenplatte» (gedruckt PETG, 4 × M3 in die Einsätze, Flachdichtung darunter):
    1 × grosse Membrantülle (Bündel), 2 × Gummitülle, 1 Schlitz für das Kamera-Flachkabel mit aufgeschraubter TPU-Lippe.
    Alles flach (höchstens 3 mm über der Platte), weil der Lampenhalter darüber schwenkt.
    Blindplatte = dieselbe Platte ohne Löcher."""
    body, cut = _plate_base()
    u, v, d = GLAND_M16
    cut.append(cyl_z(u, v, -10, 10, d))
    for u, v, d in GROMMETS:
        cut.append(cyl_z(u, v, -10, 10, d))
    u, v, L, w = FPC_SLOT
    cut.append(T([u, v, -10], RBox(L, w, 20, w / 2 - 0.01)))
    return D(body, *cut)


def closure_a_dummies():
    z = GASKET_T + PLATE_T
    u, v, d = GLAND_M16
    gland = U(cyl_z(u, v, z, z + 3.0, 21.0), cyl_z(u, v, GASKET_T - 2.5, GASKET_T, 21.0))     # Membrantülle (Dummy)
    gr = U(*[U(cyl_z(u, v, z, z + 2.5, 13.0), cyl_z(u, v, GASKET_T - 2.0, GASKET_T, 13.0)) for u, v, _ in GROMMETS])
    u, v, L, w = FPC_SLOT
    lip = D(T([u, v, z], RBox(L + 8, w + 8, 1.2, 3.0)), T([u, v, z - 1], box(-L / 2, L / 2, -0.15, 0.15, 0, 4)))
    return {"gland": gland, "grommet": gr, "tpu": lip}


COMB_NOTCH = [(-17.0, 4.2), (-11.0, 4.2), (-4.0, 6.2)]      # (v, Ø) Kerben für Rundkabel; Flachkabel-Spalt v 3..21
COMB_FPC = (3.0, 21.0, 1.6)


def part_closure_b(half):
    """Variante B «Kammklemme» aus 2 Hälften (geteilt bei u = 0): Kabel MIT Steckern einlegen, ohne sie zu lösen; je
    Hälfte 2 × M3. An der Trennkante TPU-Streifen (3 mm breit, im Bild schwarz) mit Kerben für 2 × Ø4, 1 × Ø6 und einem
    Spalt fürs Flachkabel. half = -1 / +1."""
    body, cut = _plate_base()
    keep = box(0, half * (PLATE_L / 2 + 1), -PLATE_W, PLATE_W, -20, 20) if half > 0 else box(-PLATE_L / 2 - 1, 0, -PLATE_W, PLATE_W, -20, 20)
    body = I(body, keep)
    cut.append(box(-1.5, 1.5, -PORT_W / 2, PORT_W / 2, -20, 20))   # Nut 3 mm für den TPU-Streifen an der Trennkante
    for v, d in COMB_NOTCH:
        cut.append(cyl_z(0, v, -10, 10, d + 3.0))
    v0, v1, w = COMB_FPC
    cut.append(box(-w / 2 - 1.5, w / 2 + 1.5, v0, v1, -10, 10))
    return D(body, *cut)


def closure_b_tpu():
    """TPU-Streifen der Kammklemme (in der Nut, 3 mm breit): Kerben Ø Kabel, Flachkabel-Spalt."""
    z0 = GASKET_T
    st = box(-1.5, 1.5, -PORT_W / 2 - 3, PORT_W / 2 + 3, z0 - 1.0, z0 + PLATE_T + 0.6)
    cut = [cyl_z(0, v, -10, 10, d - 0.6) for v, d in COMB_NOTCH]
    v0, v1, w = COMB_FPC
    cut.append(box(-w / 2 + 0.3, w / 2 - 0.3, v0, v1, -10, 10))
    return D(st, *cut)


def closure_b_cables():
    z0, z1 = -18.0, 22.0
    cab = [cyl_z(0, v, z0, z1, d - 0.4) for v, d in COMB_NOTCH]
    v0, v1, w = COMB_FPC
    cab.append(box(-0.4, 0.4, v0 + 1.5, v1 - 1.5, z0, z1))
    return U(*cab)


# ======================= RUNDE 2: HOHLSTECKER-BUCHSE ======================
def dc_dummies():
    """Einbaubuchse 5,5 / 2,1 mit Mutter, Kappe (Gummi, an einem Halteband) und Inline-Sicherung 5 A (alles Dummies)."""
    xo = LX + WALL
    d = {}
    d["dcjack"] = U(cyl_x(DC_Y, DC_Z, LX - 18.0, xo + 1.5, DC_D - 0.4),                  # Körper + Gewinde
                    cyl_x(DC_Y, DC_Z, xo, xo + 1.5, DC_FLANGE_D),                         # Bund aussen
                    cyl_x(DC_Y, DC_Z, LX - 3.0, LX, 17.0, fn=6))                          # Mutter innen
    cap = D(cyl_x(DC_Y, DC_Z, xo + 1.5, xo + 1.5 + DC_CAP_L, DC_CAP_D), cyl_x(DC_Y, DC_Z, xo + DC_CAP_L - 1, xo + DC_CAP_L + 3, 4.0))
    band = U(box(xo + 0.3, xo + 1.3, DC_Y - 2.5, DC_Y + 2.5, DC_Z - DC_FLANGE_D / 2 - 6.0, DC_Z - DC_CAP_D / 2 + 1.0),
             box(xo + 0.3, xo + 1.5 + DC_CAP_L / 2, DC_Y - 2.5, DC_Y + 2.5, DC_Z - DC_CAP_D / 2 - 1.2, DC_Z - DC_CAP_D / 2 + 0.2))
    d["dccap"] = U(cap, band)
    d["fuse"] = box(LX - 3.0 - FUSE_W, LX - 3.0, DC_Y - 28.0 - FUSE_L, DC_Y - 28.0, DC_Z - FUSE_H / 2, DC_Z + FUSE_H / 2)
    return d


# ======================= RUNDE 2: KOPFKAMERAS NEU ANGEORDNET ===============
# Thermal-90 Camera Module (Waveshare WS-31941): Platine 45 × 22 mm, MX1.25-10P, SPI + I2C, FOV 90° (H) × 66° (V)
# (Hersteller). Lage der Löcher, der Linse und des Steckers auf der Platine: nicht im Text des Herstellers -> ANNAHME wie v5
# (pantilt.THERM_*), bitte nachmessen. Camera Module 3 NoIR (Standard): 66° × 41°, Platine 25 × 24 (Raspberry Pi).
# Neu: beide Linsen auf Höhe der Kippachse (z 0), nebeneinander, Achsen parallel; Wärmebild links wie bisher (y -18,6),
# Kamera rechts daneben so nah, wie es die Platinen erlauben (Kamera-Platine liegt vor der Wärmebild-Platine, neben dem Modul).
R2_CAM3_LENS = (2.0, 0.0)                # (y, z) Runde 1 / v5: (-13,5, 13,5)
R2_THERM_TOP_Z = 10.5                    # Oberkante Wärmebild-Platine -> Linse z = 10,5 - 10,5 = 0 (v5: -2 -> Linse -12,5)
FOV_CAM3 = (66.0, 41.0)                  # Grad (H, V), Camera Module 3 Standard (NoIR gleich)
FOV_THERM = (90.0, 66.0)                 # Thermal-90 (Hersteller)


class _pt_r2:
    """Setzt die Kamera-Lage in pantilt nur für einen Aufruf um (pantilt selbst bleibt unverändert)."""
    def __enter__(self):
        self.old = (pt.CAM3_LENS_Y, pt.CAM3_LENS_Z, pt.THERM_TOP_Z)
        pt.CAM3_LENS_Y, pt.CAM3_LENS_Z = R2_CAM3_LENS
        pt.THERM_TOP_Z = R2_THERM_TOP_Z
    def __exit__(self, *a):
        pt.CAM3_LENS_Y, pt.CAM3_LENS_Z, pt.THERM_TOP_Z = self.old


def therm_lens_r2():
    with _pt_r2():
        return pt.therm_pos(*pt.THERM_LENS)


CAM_AXIS_R2 = (pt.FB, R2_CAM3_LENS[0], R2_CAM3_LENS[1])


def part_head_r2():
    """Kopf v5.1 (ohne LED-Loch) mit neuer Kamera-Lage: Fenster, Dome, Wärmebild-Stützen. Die untere Stütze am rechten
    Ende der Wärmebild-Platine läge hinter der Kamera-Platine -> 5 mm weiter aussen (über das Platinen-Ende hinaus)."""
    with _pt_r2():
        h = pt.part_head()
        ts = pt.FB - pt.THERM_STAND
        y_old, z_old = pt.therm_pos(38.5, pt.THERM_H + 0.6)
        y_new, _ = pt.therm_pos(43.5, 0)
        h = D(h, cyl_x(y_old, z_old, ts - 0.1, pt.FB - 0.05, 3.3))
        h = U(h, cyl_x(y_new, z_old, ts, pt.FB + 0.5, 3.0))
    return h


def dummies_head_r2():
    with _pt_r2():
        return pt.dummies_head()


# ======================= RUNDE 2: LAMPENHALTER AN DER KIPPACHSE ===========
def lamp_center_r2(side):
    """Mitte des Bechers (Kipp-Koordinaten): side +1 = weiss (oben), -1 = IR (unten)."""
    return np.array([LH_XC, LH_Y, LH_ZW if side > 0 else LH_ZI])


def lamp_dir_r2(side):
    c = lamp_center_r2(side)
    ca = globals().get("CAM_AXIS_LH", CAM_AXIS_R2)
    tgt = np.array([ca[0] + AIM_DIST, ca[1], ca[2]])
    d = tgt - c
    d /= np.linalg.norm(d)
    pitch = math.degrees(math.atan2(-d[2], math.hypot(d[0], d[1])))
    yaw = math.degrees(math.atan2(d[1], d[0]))
    return c, d, pitch, yaw


def _cup_r2(side):
    c, d, pitch, yaw = lamp_dir_r2(side)
    x0 = -CUP_LEN / 2
    cup = D(cyl_x(0, 0, x0, -x0, CUP_OD), cyl_x(0, 0, x0 + 2.5, -x0 + 1, CUP_ID), cyl_x(0, 0, x0 - 1, x0 + 3, LAMP_CABLE_D))
    return T(c, R([0, pitch, yaw], cup))


def _cup_r3(side):
    """Becher Runde 3 (ILS-Stern Ø20): vorne Schulter Ø18 hält die Linse, Bohrung Ø20,4 von hinten, hinten offen für
    Alu-Scheibe + Klemmring (2 × M2), Kerbe 3 × 2 für die Litzen (oben, zur Platte hin)."""
    c, d, pitch, yaw = lamp_dir_r2(side)
    x0, x1 = -CUP_LEN / 2, CUP_LEN / 2
    cup = D(cyl_x(0, 0, x0, x1, CUP_OD),
            cyl_x(0, 0, x0 - 1, x1 - LAMP_FRONT_LIP, CUP_ID),             # Bohrung bis zur Schulter
            cyl_x(0, 0, x1 - LAMP_FRONT_LIP - 1, x1 + 1, LAMP_LIP_D),       # Lichtöffnung Ø18
            box(x0 - 1, x1 - LAMP_FRONT_LIP, -LAMP_CABLE[0] / 2, LAMP_CABLE[0] / 2, CUP_ID / 2 - 0.5, CUP_ID / 2 + LAMP_CABLE[1]),
            *[cyl_x(sy * 7.0, sz * 7.0, x0 - 1, x0 + 6, 1.7) for sy, sz in ((1, 1), (-1, -1))])   # M2 Klemmring (schräg)
    return T(c, R([0, pitch, yaw], cup))


def part_lamp_holder():
    """Lampenhalter Runde 2 (1 Teil, kippt mit): Nabe auf dem Rohr der Kippachse aussen an Arm 2, Platte, Becher weiss
    (oben) und IR (unten) übereinander, ganz oben der Sockel der Status-LED mit dem Diffusor v5.2. Kabel: Lampen + LED
    durch einen Kanal hinten in die Nabe und durch das Rohr in den Kopf (kein Kabel mehr, das beim Kippen biegt)."""
    zb, zt = LH_ZI - CUP_OD / 2, LH_TOP
    hs = HS_L + HS_GAP if globals().get("V6_RUNDE", 0) >= 5 else 0.0   # Runde 5: Kühlkörper hinter den Bechern
    xr = min(LH_XR - hs - 6.0, -LH_HUB_D / 2 + 2)
    xf = max(LH_XC + CUP_LEN / 2 - 2.0, 8.0)
    plate = T([(xr + xf) / 2, LH_PL_Y1 - LH_PL_T / 2, (zb + zt) / 2],          # Platte in der x-z-Ebene, R 4
              R([90, 0, 0], T([0, 0, -LH_PL_T / 2], RBox(xf - xr, zt - zb, LH_PL_T, 4.0))))
    hub = cyl_y(0, 0, LH_PL_Y1 - 0.1, LH_Y0, LH_HUB_D)
    collar = cyl_y(0, 0, LH_Y0, LH_Y0 + 0.6, BRG_ID + 3.0)                 # liegt am Innenring des Lagers an
    spine = box(xr, LH_XR + 0.5, LH_Y - 7.0, LH_PL_Y1 - 0.1, zb + 4.0,
                zt - (0.0 if globals().get("V6_RUNDE", 0) >= 8 else 1.0))   # Kabelkanal hinter den Bechern (R8: bis oben, Dach 1,6)
    zs0 = LH_ZW + CUP_ID / 2 + 0.6                                        # (Druckfassung: Sockel erst über der Becherbohrung)
    sock = U(box(LH_XC - 9.0, LH_XC + 6.0, LH_Y - 8.0, LH_PL_Y1 - 0.1, zs0, zt),
             cyl_z(LH_XC - 1.5, LH_Y, zs0, zt, 17.0))                     # LED-Sockel auf dem weissen Becher
    cupf = _cup_r3 if V6_KOPF == "r3" else _cup_r2
    body = U(plate, hub, collar, spine, sock, cupf(+1), cupf(-1))
    if V6_KOPF == "r3":                                                   # Bohrungen frei halten (Sockel / Rücken ragten hinein)
        bores = []
        for s_ in (1, -1):
            c_, d_, pitch_, yaw_ = lamp_dir_r2(s_)
            bores.append(T(c_, R([0, pitch_, yaw_], cyl_x(0, 0, -CUP_LEN / 2 - 1, CUP_LEN / 2 - LAMP_FRONT_LIP, CUP_ID))))
        body = D(body, *bores)
    if globals().get("V6_RUNDE", 0) >= 7:
        body = U(body, holder_outer_plate())                  # Runde 7: Aussenplatte mit Stift zur Stütze
    r8 = globals().get("V6_RUNDE", 0) >= 8
    # Kanal Nabe -> hinten: Mitte und halbe Breite (Runde 8: 1,7 mm Wand zur Stirnseite der Nabe statt 0,75)
    ych, ychw = ((LH_PL_Y1 - 0.3 + 1.3 + 0.2, 1.3) if globals().get("V6_RUNDE", 0) >= 8 else ((LH_PL_Y1 + LH_Y0) / 2, 1.5))
    cut = [cyl_y(0, 0, LH_PL_Y1 - LH_PL_T - 0.5, LH_Y0 + 1, TUBE_OD + 0.1),          # Rohr (Sackloch bis in die Platte)
           cyl_z(-6.0, 0, -2.0, LH_HUB_D / 2 + 1, 2.6),                           # Klemmschraube M3 von oben aufs Rohr (ANNAHME)
           box(xr + 2.0, 0.0, ych - ychw, ych + ychw, -2.0, 2.0),                  # Kanal Nabe -> hinten
           cyl_z(xr + 3.5, ych, -2.0, 2.0, 2 * ychw),
           cyl_z(xr + 3.5, LH_Y - 1.0, zb + 6.0, zt - 3.0, 3.6 if r8 else 4.0),   # Kanal senkrecht im Rücken (R8: Wand 1,7)
           box(xr + 3.5 - 1.5, xr + 3.5 + 1.5, LH_Y - 1.0, ych + ychw, -2.0, 2.0)]
    for z in (LH_ZW, LH_ZI):
        cut.append(cyl_x(LH_Y - 1.0, z, xr + 3.5, LH_XR + 3.0, 4.0))               # Kanal -> Becherboden
    ls = (LH_XC - 1.5, LH_Y)
    cut += [cyl_z(*ls, zt - v52.SLED_SOCK_T, zt + 1, v52.SLED_SOCK_D),           # Diffusor-Vertiefung + LED Ø5
            cyl_z(*ls, LH_ZW + CUP_OD / 2 + 0.5, zt + 1, v52.SLED_D),
            *([box(xr + 3.5, -4.5, LH_Y - 5.0, LH_Y - 2.2, zt - 3.6, zt - 1.6),       # R8: Kanal neben der Bechermitte
               box(-5.5, ls[0], LH_Y - 5.0, LH_Y - 2.2, zt - 3.6, zt - 1.1)]            # (Boden ≥ 1,8), mündet unter dem Diffusor
              if r8 else [box(xr + 3.5, ls[0], LH_Y - 2.0, LH_Y, zt - 4.0, zt - 2.0)])]
    return D(body, *cut)


def lamp_holder_dummies():
    d = {}
    for nm, s in (("lens_w", +1), ("lens_ir", -1)):
        c, dd, pitch, yaw = lamp_dir_r2(s)
        x1 = CUP_LEN / 2 - 1.0
        d[nm] = T(c, R([0, pitch, yaw], cyl_x(0, 0, x1 - LAMP_L, x1, LAMP_D)))
    d["diff"] = T([LH_XC - 1.5, LH_Y, LH_TOP], v52.part_diffuser())
    if globals().get("V6_RUNDE", 0) >= 5:                    # Kühlkörper Fischer ICK LED R 23,5 × 14 (Dummy mit Rippen)
        for nm, s in (("hs_w", +1), ("hs_ir", -1)):
            c, dd, pitch, yaw = lamp_dir_r2(s)
            x1 = -CUP_LEN / 2 - HS_GAP
            fins = U(cyl_x(0, 0, x1 - 3.0, x1, HS_D),
                     *[R([a, 0, 0], box(x1 - HS_L, x1 - 3.0, -1.0, 1.0, -HS_D / 2, HS_D / 2)) for a in (0, 30, 60, 90, 120, 150)],
                     cyl_x(0, 0, x1 - HS_L, x1 - 3.0, 8.0))
            d[nm] = T(c, R([0, pitch, yaw], fins))
    d["tube"] = D(cyl_y(0, 0, LH_PL_Y1 - LH_PL_T, -pt.HW / 2 + 5.0, TUBE_OD), cyl_y(0, 0, -100, 100, TUBE_ID))
    yb0, yb1 = -ARM2_OUT, -pt.A1
    d["bearing"] = D(cyl_y(0, 0, yb0, yb1, BRG_OD - 0.2), cyl_y(0, 0, yb0 - 1, yb1 + 1, BRG_ID + 0.1))
    return d


def part_sidecover_r2():
    """Seitendeckel v5 mit Rohr-Aufnahme statt M3-Lagerloch: Dom Ø14 innen, Rohr 8 × 1 eingeklebt, Bund Ø11 aussen
    (liegt am Innenring des Lagers an). Kabel aus dem Halter kommen durch das Rohr in den Kopf."""
    sc = pt.part_sidecover()
    dome = cyl_y(0, 0, pt.OPEN_Y - 0.1, pt.OPEN_Y + 6.0, TUBE_OD + 6.0)
    collar = cyl_y(0, 0, -pt.A1 + 0.4, -pt.HW / 2 + 0.1, BRG_ID + 3.0)
    return D(U(sc, dome, collar), cyl_y(0, 0, -pt.HW / 2 - 3, pt.OPEN_Y + 7, TUBE_OD + 0.1))


ARM2_SCREWS_R2 = [(x, -(ARM2_OUT + ARM2_FOOT_D2 / 2)) for x, _ in pt.ARM2_SCREWS]   # neue Löcher im Gabelboden


def part_yoke_r2():
    """Gabel: wie v5.1, nur die 2 Löcher für Arm 2 näher am Arm (Fuss kürzer)."""
    y = U(pt.part_yoke(), v5.cable_clip_arm1())
    return D(y, *[cyl_z(x, yy, 0.8, pt.BASE_T + 1, 2.6) for x, yy in ARM2_SCREWS_R2])


def part_arm2_r2():
    """Arm 2 Runde 2: Kugellager 688 (8 × 16 × 5) statt M3-Achse, Rippen nur 4 mm nach aussen (Platz für die Nabe)."""
    y0, y1 = -pt.A1 - pt.ARM_T, -pt.A1
    plate = pt._arm_plate(y0, y1, pt.BASE_T - 1.4)
    foot = box(-pt.ARM_W / 2, pt.ARM_W / 2, y0 - ARM2_FOOT_D2, y0, pt.BASE_T, pt.BASE_T + 5)
    ribs = [rib_yz(x0, 3.0, y0, -1, pt.BASE_T + 5, ARM2_RIB_D, 8.0) for x0 in (pt.ARM_W / 2 - 3, -pt.ARM_W / 2)]
    body = U(plate, foot, *ribs, v5.cable_clip())
    if globals().get("V6_RUNDE", 0) >= 6:                     # Lagerauge Ø28 für das Lager 61800 (Wand 4,5 statt 2,5)
        body = U(body, cyl_y(0, pt.AXZ, y0, y1, ARM2_BOSS_D))
    cut = [cyl_y(0, pt.AXZ, y0 - 1, y1 + 1, BRG_OD)]
    for x, y in ARM2_SCREWS_R2:
        cut.append(cyl_z(x, y, pt.BASE_T - 1, pt.BASE_T + 6, 3.4))
        cut.append(cyl_z(x, y, pt.BASE_T + 5 - 2.0, pt.BASE_T + 30, 6.4))
    return D(body, *cut)


def placed_r2(tilt=0.0, pan=180.0, intern=True):
    def pan_frame(n):
        return T([AX, AY, PAN_Z0], R([0, 0, pan], n))

    def tilt_frame(n):
        return pan_frame(T([0, 0, pt.AXZ], R([0, tilt, 0], n)))
    cam3, th = dummies_head_r2()
    P = {"tub": part_tub(2), "lid": part_lid(2),
         "gasket": T([PORT_X, AY, LIDTOP + PORT_H], part_gasket()),
         "turntable": pan_frame(pt.part_turntable()),
         "yoke": pan_frame(part_yoke_r2()), "arm2": pan_frame(part_arm2_r2()),
         "head": tilt_frame(part_head_r2()), "side": tilt_frame(part_sidecover_r2()),
         "holder": tilt_frame(part_lamp_holder()),
         "servo2": tilt_frame(pt.dummy_tilt_servo()), "horn2": pan_frame(pt.dummy_tilt_horn()), "horn1": pan_frame(pt.dummy_pan_horn()),
         "cam3": tilt_frame(cam3), "therm": tilt_frame(th),
         "balls": T([AX, AY, RING_TOP + pt.GROOVE_OFF - (pt.GROOVE_R - pt.BB_D / 2)], Torus(pt.BB_RING_R, pt.BB_D / 2))}
    for k, n in lamp_holder_dummies().items():
        P[k] = tilt_frame(n)
    ca = closure_a_dummies()
    lp = lambda n: T([PORT_X, AY, LIDTOP + PORT_H], n)      # noqa: E731
    P.update({"closure": lp(part_closure_a()), "grommet": lp(U(ca["gland"], ca["grommet"])), "tpu": lp(ca["tpu"])})
    if intern:
        P.update(internals(2))
    else:
        P.update({k: v for k, v in internals(2).items() if k in ("feet", "keys", "wcam", "irled", "dcjack", "dccap")})
    return P


# ======================= RUNDE 2: SCHWERPUNKT UND HALTEMOMENT =============
RHO_PETG = 1.27 * 0.85                     # g/cm³ × ANNAHME 85 % (dünne Wände fast voll, Rest Füllung)
# ANNAHME Gewichte (g) der Teile, die nicht gedruckt sind; Lage = Mitte des Dummys (Kipp-Koordinaten)
G_CAM3, G_THERM, G_SERVO, G_LAMP, G_LED, G_SCREWS, G_TUBE, G_CABLE = 4.0, 6.0, 13.4, 7.0, 1.0, 4.0, 1.4, 3.0
if V6_KOPF == "r3":
    G_LAMP = G_LAMP_R3
MG90S_STALL = (0.177, 0.216)               # Nm bei 4,8 / 6 V (1,8 / 2,2 kg·cm, Datenblatt TowerPro)
TILT_RANGE = 70.0                          # ± Grad (wie check5.py)


def vol_props(node, step=0.5):
    """Volumen (cm³), Schwerpunkt (mm) und Trägheit um die y-Achse (g·mm² pro g/cm³) durch Abtasten der SDF."""
    lo, hi = node.bbox()
    xs, ys, zs = [np.arange(lo[i] + step / 2, hi[i], step) for i in range(3)]
    n, s1, s2 = 0, np.zeros(3), 0.0
    for x in xs:
        Y, Z = np.meshgrid(ys, zs, indexing="ij")
        P = np.column_stack([np.full(Y.size, x), Y.ravel(), Z.ravel()])
        m = node.sdf(P) < 0
        if m.any():
            Q = P[m]; n += len(Q); s1 += Q.sum(axis=0); s2 += (Q[:, 0] ** 2 + Q[:, 2] ** 2).sum()
    v = n * step ** 3 / 1000.0
    return v, (s1 / max(n, 1)), (s2 / max(n, 1))


def _centre(node):
    lo, hi = node.bbox()
    return (np.asarray(lo) + np.asarray(hi)) / 2


def mass_items(runde):
    """Liste (Name, Gramm, Schwerpunkt, mittleres r² um die Kippachse) für alles, was mitkippt."""
    cam3, th = dummies_head_r2() if runde == 2 else pt.dummies_head()
    items = []
    printed = [("Kopf", {0: pt.part_head(), 1: part_head(), 2: part_head_r2()}[runde]), ("Seitendeckel", part_sidecover_r2() if runde == 2 else pt.part_sidecover())]
    if runde == 1:
        printed.append(("Lampenbrücke", part_lamp_bridge()))
    if runde == 2:
        printed.append(("Lampenhalter", part_lamp_holder()))
    for nm, node in printed:
        v, c, r2 = vol_props(node)
        items.append((nm, v * RHO_PETG, c, r2))
    sv = pt.dummy_tilt_servo()
    for nm, g, node in (("Camera Module 3", G_CAM3, cam3), ("Thermal-90", G_THERM, th), ("MG90S (Körper)", G_SERVO, sv)):
        c = _centre(node); items.append((nm, g, c, c[0] ** 2 + c[2] ** 2 + 60.0))
    items.append(("Schrauben, Einsätze", G_SCREWS, np.array([4.0, 0.0, 0.0]), 400.0))
    items.append(("Kabel im Kopf", G_CABLE, np.array([-6.0, 0.0, -20.0]), 436.0))
    if runde == 1:
        for s in (1, -1):
            c = lamp_dir(s)[0]; items.append(("Lampe " + ("weiss" if s > 0 else "IR"), G_LAMP, c, c[0] ** 2 + c[2] ** 2))
        items.append(("Status-LED", G_LED, np.array([SLED_X, SLED_Y, pt.HH / 2]), SLED_X ** 2 + (pt.HH / 2) ** 2))
    elif runde == 2:
        for s in (1, -1):
            c = lamp_center_r2(s); items.append(("Lampe " + ("weiss" if s > 0 else "IR"), G_LAMP, c, c[0] ** 2 + c[2] ** 2))
        items.append(("Status-LED", G_LED, np.array([LH_XC - 1.5, LH_Y, LH_TOP]), (LH_XC - 1.5) ** 2 + LH_TOP ** 2))
        items.append(("Rohr 8 × 1", G_TUBE, np.array([0.0, -36.0, 0.0]), 12.0))
    return items


def moment_table(items):
    m = sum(g for _, g, _, _ in items)
    c = sum(g * np.asarray(cc) for _, g, cc, _ in items) / m
    J = sum(g * r2 for _, g, _, r2 in items) / 1e9          # kg·m² (g·mm² -> kg·m²: 1e-3 × 1e-6)
    ths = np.radians(np.linspace(-TILT_RANGE, TILT_RANGE, 141))
    # Moment um die Kippachse = Gewicht × waagrechter Hebel; Kopf schaut nach +x, Neigung dreht um y
    lever = np.abs(c[0] * np.cos(ths) + c[2] * np.sin(ths))
    M = (m / 1000.0) * 9.81 * lever / 1000.0                 # Nm
    return m, c, J, float(M[len(M) // 2]), float(M.max())


def masse():
    out = {}
    for runde, nm in ((0, "v5 (Lampen fest an den Armen)"), (1, "Runde 1 (Lampenbrücke oben)"), (2, "Runde 2 (Halter an der Achse)")):
        items = mass_items(runde)
        m, c, J, M0, Mmax = moment_table(items)
        out[runde] = (m, c, J, M0, Mmax)
        print(f"\n== {nm}")
        for n2, g, cc, _ in items:
            print(f"  {n2:22s} {g:6.1f} g   x {cc[0]:6.1f}  y {cc[1]:6.1f}  z {cc[2]:6.1f}")
        a = J * 524.0                                          # Nm bei 524 rad/s² (60° in ca. 0,1 s, ANNAHME 20 ms Anfahren)
        print(f"  SUMME {m:.1f} g, Schwerpunkt x {c[0]:+.1f} z {c[2]:+.1f} mm (Abstand {math.hypot(c[0], c[2]):.1f} mm zur Achse)")
        print(f"  Haltemoment 0°: {M0 * 1000:.1f} mNm, max (±{TILT_RANGE:.0f}°): {Mmax * 1000:.1f} mNm = "
              f"{Mmax / MG90S_STALL[0] * 100:.1f} % des MG90S-Stillstandsmoments ({MG90S_STALL[0] * 1000:.0f} mNm bei 4,8 V)")
        print(f"  Trägheit {J * 1e6:.1f} kg·mm², Moment fürs Anfahren (524 rad/s²) {a * 1000:.1f} mNm")
    return out


def balance_r2():
    """Schlägt LH_XC / LH_DZ vor, damit der Schwerpunkt auf der Kippachse liegt (Halter verschoben, Rest fest)."""
    items = mass_items(2)
    m, c, *_ = moment_table(items)
    mh = sum(g for n, g, _, _ in items if n.startswith(("Lampe", "Status", "Lampenhalter")))
    print("Halter + Lampen + LED %.1f g von %.1f g; Schwerpunkt jetzt x %+.2f z %+.2f -> verschieben um dx %+.1f dz %+.1f"
          % (mh, m, c[0], c[2], -c[0] * m / mh, -c[2] * m / mh))


# ======================= RUNDE 3: KOPF (Kamera über Wärmebild, 64 × 64) ====
# Echte Masse (Hersteller): Camera Module 3 NoIR 25 × 24 × 11,5 mm, Löcher M2 21 × 12,5 mm; Thermal-90 Camera Module
# (WS-31941) 45 × 22 mm, MX1.25-10P. ANNAHME (nicht im Herstellertext): Linse Kamera 9,5 mm unter der Oberkante,
# Flachkabel-Stecker hinten an der Unterkante (ca. 21 × 5,5 × 2,5), Flachkabel 16 mm breit, Biegeradius ≥ 2,5 mm;
# Wärmebild: Linse 7,4 / 10,5 mm ab links / oben, Linsenblock 13,4 mm, MX1.25 vorne am rechten Ende (4,5 hoch),
# Stecker + Kabel brauchen 8 mm neben der Platine.
R3_LENS_Y = -16.5                        # Kamera und Wärmebild genau übereinander (gleiche y)
R3_CAM_Z, R3_THERM_LENS_Z = 14.5, -15.5  # 5 mm Spalt Kamera-Unterkante ↔ Wärmebild-Oberkante (Flachkabel nach hinten)
CAM_AXIS_R3 = (pt.FB, R3_LENS_Y, R3_CAM_Z)
CAM_AXIS_LH = CAM_AXIS_R3 if V6_KOPF == "r3" else CAM_AXIS_R2      # auf diese Kamera zielen die Lampen im Halter


class _pt_r3:
    def __enter__(self):
        self.old = (pt.CAM3_LENS_Y, pt.CAM3_LENS_Z, pt.THERM_TOP_Z, pt.THERM_LEFT_Y)
        pt.CAM3_LENS_Y, pt.CAM3_LENS_Z = R3_LENS_Y, R3_CAM_Z
        pt.THERM_LEFT_Y = R3_LENS_Y - pt.THERM_LENS[0]
        pt.THERM_TOP_Z = R3_THERM_LENS_Z + pt.THERM_LENS[1]
    def __exit__(self, *a):
        pt.CAM3_LENS_Y, pt.CAM3_LENS_Z, pt.THERM_TOP_Z, pt.THERM_LEFT_Y = self.old


def part_head_r3():
    """Kopf 66 × 64 (v5.1-Bauart, ohne LED-Loch), Kamera oben, Wärmebild unten, Linsen übereinander."""
    with _pt_r3():
        return pt.part_head()


def dummies_head_r3():
    with _pt_r3():
        return pt.dummies_head()


def kopf_optionen():
    """Varianten für die Prüfung (Kipp-Koordinaten): Kamera-Linse (y, z), Wärmebild links / oben, Kopf innen halb."""
    o = {}
    tl2 = -26.0
    o["R2"] = dict(name="Runde 2: nebeneinander, Kopf 58", hw=58.0, hh=58.0, cam=(R2_CAM3_LENS[0], R2_CAM3_LENS[1]),
                   tl=tl2, tt=R2_THERM_TOP_Z, post2=43.5)
    o["R3"] = dict(name="Runde 3: übereinander, Kopf 66 × 64", hw=R3_HW, hh=R3_HH, cam=(R3_LENS_Y, R3_CAM_Z),
                   tl=R3_LENS_Y - 7.4, tt=R3_THERM_LENS_Z + 10.5, post2=38.5)
    o["v5"] = dict(name="v5 / Runde 1: übereinander versetzt, Kopf 58", hw=58.0, hh=58.0, cam=(-13.5, 13.5), tl=-26.0, tt=-2.0, post2=38.5)
    return o


def kopf_boxen(op):
    """Quader (y0, y1, z0, z1, x0, x1) der Bauteile im Kopf (Kipp-Koordinaten, x = Tiefe)."""
    FB = pt.FB if V6_KOPF == "v5" else 17.0
    cy, cz = op["cam"]; tl, tt = op["tl"], op["tt"]
    top = cz + 9.5
    ts = FB - 5.0
    b = {}
    b["Kamera-Platine"] = (cy - 12.5, cy + 12.5, top - 24, top, FB - 4.0, FB - 2.0)        # inkl. Bauteile hinten 1 mm
    b["Kamera-Stecker + Flachkabel-Bogen"] = (cy - 10.5, cy + 10.5, top - 24 - 3.0, top - 24 + 5.5, FB - 7.0, FB - 3.0)
    for i, (dy, dz) in enumerate(((-10.5, 2.0), (10.5, 2.0), (-10.5, 14.5), (10.5, 14.5))):
        b[f"Kamera-Dom {i + 1}"] = (cy + dy - 2.25, cy + dy + 2.25, top - dz - 2.25, top - dz + 2.25, FB - 2.0, FB)
    b["Wärmebild-Platine"] = (tl, tl + 45, tt - 22, tt, ts - 1.6, ts)
    my, mz = tl + 8.45, tt - 10.7
    b["Wärmebild-Linsenblock"] = (my - 6.7, my + 6.7, mz - 6.7, mz + 6.7, ts, ts + 6.5)
    b["MX1.25-Stecker"] = (tl + 40.5, tl + 45, tt - 20.5, tt - 1.5, ts, ts + 4.5)
    b["MX1.25 Kabel (8 mm)"] = (tl + 45, tl + 53, tt - 20.5, tt - 1.5, ts - 1, ts + 4.5)
    b["Wärmebild-Stütze oben"] = (tl + 38.5 - 1.5, tl + 38.5 + 1.5, tt + 0.6 - 1.5, tt + 0.6 + 1.5, ts, FB)
    b["Wärmebild-Stütze unten"] = (tl + op["post2"] - 1.5, tl + op["post2"] + 1.5, tt - 22.6 - 1.5, tt - 22.6 + 1.5, ts, FB)
    for i, v in enumerate((1.75, 20.25)):
        b[f"Wärmebild-Dom {i + 1}"] = (tl + 1.75 - 2.0, tl + 1.75 + 2.0, tt - v - 2.0, tt - v + 2.0, ts, FB)
    return b


def _gap(a, c):
    """Abstand zweier Quader (negativ = Überschneidung)."""
    g = []
    for i in range(3):
        lo1, hi1, lo2, hi2 = a[2 * i], a[2 * i + 1], c[2 * i], c[2 * i + 1]
        g.append(max(lo2 - hi1, lo1 - hi2))
    if max(g) < 0:
        return max(g)
    return max(g)


def kopf_pruefung(key, verbose=True):
    """Kleinste Abstände Kamera-Teile ↔ Wärmebild-Teile und zur Innenwand. Rückgabe [(Paar, mm)] sortiert."""
    op = kopf_optionen()[key]
    b = kopf_boxen(op)
    cam = [k for k in b if k.startswith("Kamera")]
    th = [k for k in b if not k.startswith("Kamera")]
    res = []
    for a in cam:
        for c in th:
            res.append((f"{a} ↔ {c}", _gap(b[a], b[c])))
    wi, hi = op["hw"] / 2 - pt.SHELL_T, op["hh"] / 2 - pt.SHELL_T
    for k, q in b.items():
        if "Dom" in k or "Stütze" in k:
            continue                                            # sitzen an der Wand / Frontwand
        res.append((f"{k} ↔ Innenwand", min(wi - max(abs(q[0]), abs(q[1])), hi - max(abs(q[2]), abs(q[3])))))
    res.sort(key=lambda r: r[1])
    if verbose:
        print("==", op["name"])
        for n, g in res[:8]:
            print(f"  {g:+6.2f} mm  {n}")
    return res


def kopf_breite_nebeneinander():
    """Kopfbreite, wenn Kamera und Wärmebild NEBENEINANDER in einer Ebene sitzen (keine Überdeckung)."""
    innen = 2.0 + 25.0 + 2.0 + 45.0 + 8.0 + 1.0       # Rand, Kamera, Luft, Wärmebild, MX1.25 + Kabel, Rand
    return innen + 2 * pt.SHELL_T


# ======================= RUNDE 3: GRUNDKÖRPER FAST QUADRATISCH ===============
# Lage X1206 ↔ Pi 5 nach dem Foto des Besitzers (01.12.2026) und Geekworm (PCB 108 × 85, Pi 5 oben auf dem X1206,
# DC 5,5/2,1 9–18 V, 2 × USB-A, 2 × 5,1 V XH, Taster XH; wiki.geekworm.com/X1206). FOTO = aus dem Foto geschätzt (± 2 mm).
# Koordinaten: x vorne (0, Blick des Kopfs) -> hinten, y links -> rechts, z Boden aussen = 0.
R3_LX, R3_LY = 132.0, 132.0              # innen
R3_WALL, R3_WALL_REAR = 2.5, 3.0         # Rückwand 3 mm, innen und aussen eben (zum Bohren)
R3_X12_X0, R3_X12_Y0 = 44.0, 14.0        # X1206: 108 in y, 85 in x; vorne 44 mm für Lautsprecher, Sensoren, Stecker
R3_PI_X0 = R3_X12_X0 - 2.0               # FOTO: Pi-Platine steht vorne 2 mm über den X1206 hinaus, Buchsen 8 mm
R3_PI_Y0 = R3_X12_Y0 + X12_L - PI_W      # Pi auf der rechten Hälfte, bündig rechts (FOTO)
R3_PORT_OVER = 8.0                       # FOTO: USB / Ethernet ragen 8 mm über die X1206-Kante
R3_FPC_ROOM = R3_LY - (R3_PI_Y0 + PI_W)  # rechts neben dem Pi: Flachkabel CAM/DISP biegen (10 mm)
R3_X12_Z0 = FLOOR + X12_FOOT             # wie Runde 1 / 2: Akkuhalter unten auf dem Boden (Höhe ANNAHME 28)
R3_X12_TOP = R3_X12_Z0 + X12_H
R3_PI_Z = R3_X12_TOP + X12_PI_GAP        # ANNAHME 10 mm (Foto zeigt die Höhe nicht)
R3_COOL_TOP = R3_PI_Z + 1.6 + COOL_H
# freier Raum hinter der Rückwand (für Buchsen / Schalter, die der Besitzer später bohrt)
R3_FREE = (R3_LX - 30.0, R3_LX, 4.0, 64.0, 38.0, 78.0)    # x0, x1, y0, y1, z0, z1 -> 30 tief, 60 breit, 40 hoch
R3_SPLIT = 80.0                          # Trennfuge über dem freien Raum (Rückwand bis z 80 ein Stück)
R3_LIDTOP = R3_SPLIT + LID_SKIRT
R3_TOPZ = R3_LIDTOP - LID_T
R3_AX, R3_AY = R3_LX / 2, R3_LY / 2      # Pan-Achse in der Mitte
R3_PAN_Z0 = R3_TOPZ + (pt.PAN_Z0 - pt.TOPZ)
R3_RING_TOP = R3_LIDTOP + pt.RACE_H
R3_PORT_C = (96.0, 108.0)                # Kabeldurchführung hinten rechts, lange Seite in x (über dem Pi-Rand rechts)
R3_FEET = [(6.0, 6.0), (R3_LX - 6.0, 6.0), (6.0, R3_LY - 6.0), (R3_LX - 6.0, R3_LY - 6.0)]
R3_SPK = (22.0, 100.0)                   # Lautsprecher nach unten, vorne rechts
R3_TRIPOD = (30.0, 55.0)
R3_DS = (8.0, 40.0, 22.0)                # DS18B20-Tasche x0, x1, y
R3_LID_SCREWS = [(5.0, 5.0), (R3_LX - 5.0, 5.0), (5.0, R3_LY - 5.0), (R3_LX - 5.0, R3_LY - 5.0), (R3_LX / 2, 3.5), (R3_LX / 2, R3_LY - 3.5)]
# vorne (Stirnwand): höher als Runde 2, über den Pi-Steckern
R3_WC = (R3_AY, 64.0)                    # Weitwinkel (y, z), 12° nach unten
R3_IRW = (40.0, 64.0)
R3_PIR = (100.0, 70.0)
R3_MIC = (20.0, 72.0)
# Luft: Einlass rechts oben (über dem Pi), Auslass links (über der linken X1206-Hälfte), je mit Regendach
R3_IN = (78.0, 118.0, 66.0, 74.0)        # x0, x1, z0, z1 (rechte Wand)
R3_OUT = (50.0, 92.0, 42.0, 54.0)        # x0, x1, z0, z1 (linke Wand)

R3_OUT_X0, R3_OUT_X1 = -R3_WALL, R3_LX + R3_WALL_REAR
R3_OUT_W, R3_OUT_D = R3_OUT_X1 - R3_OUT_X0, R3_LY + 2 * R3_WALL

# ======================= RUNDE 4: KLEMME HINTEN, RESERVE, RECHTECKIG ==========
# Runde 4 (Besitzer 01.12.2026): Form quadratisch/hoch aus Runde 3 gewählt, aber die Kammklemme muss aus dem Schwenk- und
# Kippbereich von Kopf und Lampenhalter (≥ 10 mm Luft, auch mit stehenden Kabeln) -> rechteckig, nur so lang wie nötig.
# Bereich der bewegten Teile: huelle_r4() (Pan ±90°, Neigung ±70°, bis 55 mm über dem Deckel). Der Lampenhalter reicht bei
# Pan ±90° nach hinten (r 76 mm um die Pan-Achse); die Klemme liegt darum ≥ 86 mm hinter der Achse.
# Runde 3 bleibt erzeugbar mit V6_RUNDE=3.
V6_RUNDE = int(os.environ.get("V6_RUNDE", "12"))   # Runde 12: Lüfterhalter + Luftkanal (07.12.2026)
HOEHE_RESERVE = 8.0                      # Reserve über der ANGENOMMENEN Höhe X1206 + Akkus (28 mm): Pi sitzt 8 mm höher
PAN_LIMIT_R4 = 90.0                      # Standard pan_limit (MoveEye) – die Klemme passt auch bei ±135° (geprüft)
R4_LOOP_HOOK = (157.5, 44.0)             # Kabelhaken an einem kurzen Arm am Drehteller (r 34 -> 44): Winkel (Pan-Koord.), Radius
TILT_LIMIT_R4 = 60.0                     # Standard tilt_limit (MoveEye); Prüfung zusätzlich mit ±70°
if V6_RUNDE >= 4:
    R3_PI_Z = R3_X12_TOP + HOEHE_RESERVE + X12_PI_GAP
    R3_COOL_TOP = R3_PI_Z + 1.6 + COOL_H
    R3_LX = 177.0                        # innen; Runde 3: 132 (+45 für die Klemme hinter dem Schwenkbereich)
    R3_AX, R3_AY = 46.0, 77.0            # Pan-Achse nach vorne / rechts (Klemme hinten links, so kurz wie möglich)
    R3_SPLIT = 86.0                      # +6: Pan-Servo (unter dem Deckel) über den Pi-Buchsen (Pi 8 mm höher, Reserve)
    R3_LIDTOP = R3_SPLIT + LID_SKIRT
    R3_TOPZ = R3_LIDTOP - LID_T
    R3_PAN_Z0 = R3_TOPZ + (pt.PAN_Z0 - pt.TOPZ)
    R3_RING_TOP = R3_LIDTOP + pt.RACE_H
    R3_FREE = (R3_LX - 30.0, R3_LX, 68.0, 128.0, 38.0, 78.0)   # jetzt hinten RECHTS, hinter dem X1206 (Klemme links)
    R3_PORT_C, R3_PORT_ROT = (153.0, 33.0), 0.0                # Klemme hinten links, Öffnung 26 (x) × 44 (y)
    R3_FEET = [(6.0, 6.0), (R3_LX - 6.0, 6.0), (6.0, R3_LY - 6.0), (R3_LX - 6.0, R3_LY - 6.0)]
    R3_LID_SCREWS = [(5.0, 5.0), (R3_LX - 5.0, 5.0), (5.0, R3_LY - 5.0), (R3_LX - 5.0, R3_LY - 5.0), (R3_LX / 2, 3.5), (R3_LX / 2, R3_LY - 3.5)]
    R3_OUT_X0, R3_OUT_X1 = -R3_WALL, R3_LX + R3_WALL_REAR
    R3_OUT_W, R3_OUT_D = R3_OUT_X1 - R3_OUT_X0, R3_LY + 2 * R3_WALL
else:
    R3_PORT_ROT = 90.0

# ======================= RUNDE 5: KLEMME AUF DER MITTELLINIE, KÜHLKÖRPER ========
# Besitzer 01.12.2026: Kammklemme auf der Mittellinie (links/rechts) des Deckels, hinten, ≥ 10 mm Luft zum Schwenk- und
# Kippbereich; Pan-Achse wenn möglich auch auf die Mittellinie; Grundform so kurz wie möglich. KEINE hohle Achse.
# Scheinwerfer: Kühlkörper hinter den Bechern (Alu-Scheibe 2 mm allein reicht nicht, siehe lampen_temperatur()).
HS_D, HS_L, HS_GAP = 23.5, 14.0, 0.5     # Fischer Elektronik ICK LED R 23,5 × 14 G (RS 722-6785): Ø23,5 × 14, schwarz eloxiert
HS_RTH = 19.16                           # K/W (Hersteller, freie Konvektion)
G_HS = 6.0                               # g pro Kühlkörper – ANNAHME (Hersteller nennt kein Gewicht)
LAMP_P_EL, LAMP_HEAT_FRAC = 1.05, 0.75   # W bei 350 mA (Vf ca. 3 V); Anteil Wärme ANNAHME 75 % (Rest Licht / IR-Strahlung)
if V6_RUNDE >= 5:
    R3_LX = 171.0                        # innen; Runde 4: 177 (Klemme hinten links), Runde 3: 132
    R3_AX, R3_AY = 40.0, R3_LY / 2       # Pan-Achse auf der Mittellinie, 26 mm vor der Mitte von Runde 3
    R3_PORT_C, R3_PORT_ROT = (147.5, R3_LY / 2), 0.0   # Klemme hinten MITTIG, Öffnung 26 (x) × 44 (y)
    R3_FREE = (R3_LX - 30.0, R3_LX, 4.0, 64.0, 38.0, 78.0)   # hinten links, hinter dem X1206 (Kabel laufen darüber nach vorne)
    R3_FEET = [(6.0, 6.0), (R3_LX - 6.0, 6.0), (6.0, R3_LY - 6.0), (R3_LX - 6.0, R3_LY - 6.0)]
    R3_LID_SCREWS = [(5.0, 5.0), (R3_LX - 5.0, 5.0), (5.0, R3_LY - 5.0), (R3_LX - 5.0, R3_LY - 5.0), (R3_LX / 2, 3.5), (R3_LX / 2, R3_LY - 3.5)]
    R3_OUT_X0, R3_OUT_X1 = -R3_WALL, R3_LX + R3_WALL_REAR
    R3_OUT_W, R3_OUT_D = R3_OUT_X1 - R3_OUT_X0, R3_LY + 2 * R3_WALL
    R4_LOOP_HOOK = (180.0, 44.0)         # Haken hinten am Drehteller (zeigt in Grundstellung zur Klemme)
    LH_XC, LH_DZ = 3.4, -1.3             # Halter neu ausgeglichen (masse_r3 mit Kühlkörpern; Druckfassung -1,3)
    LH_ZW, LH_ZI = LH_DZ + LH_PITCH / 2, LH_DZ - LH_PITCH / 2
    LH_TOP = LH_ZW + CUP_OD / 2 + 3.0
    LH_XR = LH_XC - CUP_LEN / 2


# ======================= RUNDE 6: ACHSE DES LAMPENHALTERS STABILER ==============
# Besitzer 01.12.2026: Sorge, dass das Rohr 8 × 1 (Alu) im Lager 688 bricht. Rechnung: festigkeit_r6(). Eingebaut:
# Edelstahlrohr 10 × 1 (1.4301, Kabel-Durchlass Ø 8 statt 6) in Kugellager 61800 / 6800-2RS (10 × 19 × 5), Arm 2 mit
# Lagerauge Ø 28; die gedruckte Nabe des Halters ist bewusst das schwächste Glied (gibt vor dem Rohr nach).
if V6_RUNDE >= 6:
    TUBE_OD, TUBE_ID = 10.0, 8.0         # Edelstahl 1.4301, 10 × 1 (Runde 2–5: Alu 8 × 1)
    BRG_ID, BRG_OD, BRG_W = 10.0, 19.0, 5.0   # 61800-2RS / 6800-2RS (Runde 2–5: 688-2RS 8 × 16 × 5)
    G_TUBE = 4.9                         # g, Edelstahl 10 × 1 × ca. 22 mm (liegt auf der Kippachse, ändert den Schwerpunkt nicht)
ARM2_BOSS_D = 28.0                       # Lagerauge in Arm 2 (Runde 6), Arm sonst 24 breit

# Werkstoffe: Streckgrenze Rp0,2 in MPa (Richtwerte; gedruckt: Lochleibung / Druck in der Nabe, ANNAHME)
WERKSTOFFE = {"Alu 6060-T6": 150.0, "Alu 6063-T6": 170.0, "Stahl E235": 235.0, "Edelstahl 1.4301": 190.0,
              "PETG gedruckt": 40.0, "ASA gedruckt": 35.0}
LAGER_C0 = {"688-2RS (8×16×5)": 570.0, "61800-2RS (10×19×5)": 585.0}   # N, statische Tragzahl (SKF-Richtwerte)


def festigkeit_r6():
    """Grobe Rechnung Rohr / Nabe / Lager unter Eigengewicht, 5 g, Wind und Sturz. Rückgabe: Liste von Zeilen."""
    it = mass_items_r3()
    hg = [(n, g, c) for n, g, c, r in it if n.startswith(("Lampe", "Kühl", "Status", "Lampenhalter"))]
    m = sum(g for n, g, c in hg) / 1000.0                                       # kg
    cy = sum(g * c[1] for n, g, c in hg) / (m * 1000.0)
    yb = -(pt.A1 + pt.ARM_T / 2)                                               # Mitte Lager
    a = abs(cy - yb)                                                           # Hebel Lager -> Schwerpunkt Halter (mm)
    yd = (pt.OPEN_Y - (pt.A1 - 0.4)) / 2 + 3.0                                 # Mitte Einspannung im Seitendeckel (ca.)
    span = abs(yb - yd)
    L_hub = abs(LH_PL_Y1 - LH_PL_T - LH_Y0)                                     # Klemmlänge der Nabe auf dem Rohr
    h_hold = (LH_TOP - (LH_ZI - CUP_OD / 2))
    A_front = CUP_OD * h_hold                                                  # Windfläche (Becher + Platte, von vorne)
    g = 9.81
    faelle = [("Eigengewicht (1 g)", m * g), ("Stoss 5 g (Transport, Anstossen)", 5 * m * g),
              ("Windböe 30 m/s (108 km/h) quer", 0.5 * 1.2 * 30 ** 2 * 1.2 * A_front * 1e-6),
              ("Sturz Tischhöhe, ~300 g (ANNAHME)", 300 * m * g)]
    rohre = [("Alu 8 × 1 (Runde 5)", 8.0, 6.0, ("Alu 6060-T6", "Alu 6063-T6")),
             ("Stahl 8 × 1,5", 8.0, 5.0, ("Stahl E235", "Edelstahl 1.4301")),
             ("Edelstahl 10 × 1 (Runde 6)", 10.0, 8.0, ("Edelstahl 1.4301", "Stahl E235"))]
    rows = []
    for fn, F in faelle:
        M = F * a                                                               # Nmm am Lager
        for rn, D, d, mats in rohre:
            W = math.pi * (D ** 4 - d ** 4) / (32 * D)
            sig = M / W
            p_hub = 6 * M / (D * L_hub ** 2)                                     # Lochleibung Nabe (lineare Verteilung)
            R = F + 1.5 * M / span                                               # Lagerkraft (Rohr im Seitendeckel eingespannt)
            rows.append(dict(fall=fn, F=F, M=M, rohr=rn, sig=sig, sf={k: WERKSTOFFE[k] / sig for k in mats},
                             p_hub=p_hub, sf_hub={k: WERKSTOFFE[k] / p_hub for k in ("PETG gedruckt", "ASA gedruckt")}, R=R))
    # Nabe als Sollbruchstelle: Moment, bei dem die Nabe (PETG) nachgibt, und Spannung im Rohr dabei
    soll = []
    for rn, D, d, mats in rohre:
        M_hub = WERKSTOFFE["PETG gedruckt"] * D * L_hub ** 2 / 6
        W = math.pi * (D ** 4 - d ** 4) / (32 * D)
        soll.append(dict(rohr=rn, M_hub=M_hub, sig=M_hub / W, sf={k: WERKSTOFFE[k] / (M_hub / W) for k in mats},
                         R=1.5 * M_hub / span))
    return dict(m=m, a=a, span=span, L_hub=L_hub, A_front=A_front, rows=rows, soll=soll)



# ======================= RUNDE 7: STÜTZE VOM GABELBODEN ZUM HALTER ==============
# Besitzer 01.12.2026 (Frage 29): Stütze bauen, ca. 10 mm Mehrbreite ok. Der Halter bekommt aussen eine Platte mit einem
# Stahlstift Ø5 auf der Kippachse; der Stift läuft in einem Kugellager 685-2RS (5 × 11 × 5) in einer Stütze, die hinten
# unten um den Kippbereich des Halters herum vom Gabelboden / Arm 2 kommt (dreht beim Schwenken mit, nicht beim Kippen).
# Der Halter liegt damit zwischen zwei Lagern (innen Rohr 10 × 1 in 61800, aussen Stift 5 in 685).
PIN_D = 5.0                              # Stahlstift Ø5 (h6), in die Aussenplatte des Halters eingepresst
BRG2 = (5.0, 11.0, 5.0)                  # 685-2RS: Innen, Aussen, Breite
SUP_T = 4.0                              # Dicke der Stützen-Wange (in y)
SUP_BEAM = (-43.0, -31.0, 4.0, 16.0)     # Balken quer hinter / unter dem Halter: x0, x1, z0, z1 (Pan-Koord.), 12 × 12;
#                                          Ecke vorne oben 41 mm von der Kippachse (Halter mit Kühlkörpern dreht bis r 39)
SUP_LUFT = 1.5                           # Luft Halter-Aussenplatte ↔ Wange
SUP_BAR_W = 16.0                         # Breite der schrägen Wange (in ihrer Ebene), 4 dick
LAGER_C0_685 = 280.0                     # N, statische Tragzahl 685-2RS (Richtwert)
G_PIN = 1.9                              # g, Stift Ø5 × 13 (auf der Kippachse)
if V6_RUNDE >= 7:
    G_TUBE = G_TUBE + G_PIN              # Stift liegt wie das Rohr auf der Kippachse
    # Die Stütze reicht beim Schwenken bis r 89 um die Pan-Achse (Runde 6: 75) -> Klemme weiter nach hinten
    R3_LX = 186.0                        # innen; Runde 6: 171
    R3_PORT_C = (162.0, R3_LY / 2)
    R3_FREE = (R3_LX - 30.0, R3_LX, 4.0, 64.0, 38.0, 78.0)
    R3_FEET = [(6.0, 6.0), (R3_LX - 6.0, 6.0), (6.0, R3_LY - 6.0), (R3_LX - 6.0, R3_LY - 6.0)]
    R3_LID_SCREWS = [(5.0, 5.0), (R3_LX - 5.0, 5.0), (5.0, R3_LY - 5.0), (R3_LX - 5.0, R3_LY - 5.0), (R3_LX / 2, 3.5), (R3_LX / 2, R3_LY - 3.5)]
    R3_OUT_X0, R3_OUT_X1 = -R3_WALL, R3_LX + R3_WALL_REAR
    R3_OUT_W, R3_OUT_D = R3_OUT_X1 - R3_OUT_X0, R3_LY + 2 * R3_WALL

# ======================= RUNDE 8: DOPPELWAND-GABEL (VARIANTE C) ==================
# Besitzer 01.12.2026: Gabel-Konzept C gewählt (gabel_konzepte.py). Arm 2 (61800) und eine schlanke Aussenwand (685, Stift Ø5)
# sind EIN Teil, verbunden durch einen Steg unter dem Halter (z 0 … 5) und einen Flansch hinten (x -24 … -20, bis z 11), der
# über einen Klotz hinter Arm 2 mit 2 × M3 auf der Lasche der Gabel sitzt. Die Stütze von hinten (Runde 7) entfällt; beide
# Lager liegen im selben Teil (fluchten ohne Ausrichten). Der Kasten wird so kurz, wie die Klemme (≥ 10 mm Luft) erlaubt.
C_STEG = [(-30.0, -24.0, 13.0), (-24.0, -20.0, 10.5), (-20.0, -16.0, 8.5)]   # Steg hinten unter dem Halter: (x0, x1, Oberkante); Halter dreht dort
#                                        erst ab z 14,5 / 12 / 10 (vorne bis z 7); vorne frei für den IR-Kegel
C_Z0 = 2.7                               # Unterkante von Teil 05 und der Lasche ausserhalb r 50: Schlaufe (auf dem Deckel) ≥ 9,5 mm frei
C_R_LASCHE = 49.0
C_KLOTZ = (-30.0, -11.5, 12.0)           # Klotz hinter Arm 2 auf der Lasche (y -44 … -35; dort dreht der Halter erst ab z 28): x0, x1, Oberkante
C_WAND_X = (-24.0, 0.0)                  # Aussenwand unten (Dreieck bis ins Lagerauge), vorne bei 0 (IR-Kegel)
C_RIPPE = 3.0                            # Rippe aussen an der Wand (Tiefe in -y)
C_R_MAX = 82.0                           # alles ausserhalb r 82 um die Pan-Achse abgeschnitten (Ecken): Kasten kürzer
TAB = (-30.0, -13.0, -44.0, -35.0) if V6_RUNDE >= 8 else (-27.0, -14.0, -42.0, -35.0)   # Lasche hinten am Gabelboden (z 0 … 4)
TAB_BOLTS = [(-25.0, -39.5), (-16.5, -39.5)] if V6_RUNDE >= 8 else [(-24.0, -38.5), (-17.5, -38.5)]   # Muttern: Wände ≥ 1,7
if V6_RUNDE >= 8:
    R3_LX = float(os.environ.get("V6_LX", "160.0" if V6_RUNDE >= 9 else "175.0"))   # innen; R7: 186; R8: 175 (Schlaufe);
    #   R9: 160 – kürzer geht nicht wegen des Freiraums 30 hinter X1206 / Pi (bis x 129); die Klemme hätte noch Luft
    R3_PORT_C = (R3_LX - 24.0, R3_LY / 2)
    R3_FREE = (R3_LX - 30.0, R3_LX, 4.0, 64.0, 38.0, 78.0)
    R3_FEET = [(6.0, 6.0), (R3_LX - 6.0, 6.0), (6.0, R3_LY - 6.0), (R3_LX - 6.0, R3_LY - 6.0)]
    R3_LID_SCREWS = [(5.0, 5.0), (R3_LX - 5.0, 5.0), (5.0, R3_LY - 5.0), (R3_LX - 5.0, R3_LY - 5.0), (R3_LX / 2, 3.5), (R3_LX / 2, R3_LY - 3.5)]
    R3_OUT_X0, R3_OUT_X1 = -R3_WALL, R3_LX + R3_WALL_REAR
    R3_OUT_W, R3_OUT_D = R3_OUT_X1 - R3_OUT_X0, R3_LY + 2 * R3_WALL


def _holder_outer_y():
    return LH_Y - CUP_OD / 2 - 0.2       # Aussenkante der Becher (y)


def _sup_y():
    """Wange der Stütze: y1 (innen) … y0 (aussen)."""
    y1 = _holder_outer_y() - 3.0 - SUP_LUFT
    return y1 - SUP_T, y1


def holder_outer_plate():
    """Aussenplatte am Halter (Runde 7): verbindet beide Becher aussen, Nabe Ø14 für den Stift Ø5 auf der Kippachse."""
    yo = _holder_outer_y()
    x0, x1 = LH_XC - CUP_LEN / 2, LH_XC + CUP_LEN / 2
    plate = box(x0, x1, yo - 3.0, yo + 0.5, LH_ZI, LH_ZW)
    fill = box(x0, x1, yo - 0.5, LH_Y - 5.0, LH_ZI + 3.0, LH_ZW - 3.0)        # Steg zwischen den Bechern (ausserhalb der Bohrungen)
    boss = cyl_y(0, 0, yo - 3.0, LH_Y - 4.0, 14.0)
    bores = [cyl_x(LH_Y, z, x0 - 1, x1 + 1, CUP_ID + 0.6) for z in (LH_ZW, LH_ZI)]
    pin_bore = PIN_D + 0.1 if V6_RUNDE >= 8 else PIN_D - 0.1   # Runde 8: Stift von aussen durch das 685 einschieben + kleben
    return D(U(plate, fill, boss), *bores, cyl_y(0, 0, yo - 4.0, LH_Y - 3.0, pin_bore))


def part_support_r7():
    """Stütze (Pan-Koordinaten, z = 0 Oberseite Drehteller): Anschluss hinten an Arm 2 / Gabelboden (y in der Ebene von Arm 2),
    Balken 12 × 12 quer hinter / unter dem Kippbereich des Halters (Abstand ≥ 42 mm zur Kippachse), Wange aussen mit Lagerauge
    für 685-2RS auf der Kippachse."""
    bx0, bx1, bz0, bz1 = SUP_BEAM
    ys0, ys1 = _sup_y()
    yarm = -(pt.A1 + pt.ARM_T)
    conn = box(bx0, -pt.ARM_W / 2 + 0.5, yarm, -pt.A1 - 0.5, bz0, bz1)                 # hinter Arm 2, in dessen Ebene
    beam = box(bx0, bx1, ys0, yarm + 0.5, bz0, bz1)
    ax0, az0 = (bx0 + bx1) / 2, (bz0 + bz1) / 2
    L = math.hypot(-ax0, pt.AXZ - az0); ang = math.degrees(math.atan2(pt.AXZ - az0, -ax0))
    bar = T([ax0, 0, az0], R([0, -ang, 0], box(0, L, ys0, ys1, -SUP_BAR_W / 2, SUP_BAR_W / 2)))   # Wange schräg zum Lagerauge
    eye = cyl_y(0, pt.AXZ, ys0, ys1, BRG2[1] + 8.0)
    body = U(conn, beam, bar, eye)
    cut = [cyl_y(0, pt.AXZ, ys0 - 1, ys1 + 1, BRG2[1]), *[cyl_x(y, (bz0 + bz1) / 2, bx0 - 1, -pt.ARM_W / 2 + 1, 3.4)
                                                       for y in (yarm + 1.2,)]]
    return D(body, *cut)


def part_yoke_r8():
    """Gabel Runde 8: Gabel v5 (Boden + Arm 1 + Clip) + Lasche hinten mit 2 Löchern M3 für den Klotz von Arm 2."""
    tab = I(box(TAB[0], TAB[1], TAB[2], TAB[3], 0.0, pt.BASE_T), cyl_z(0, 0, -1, pt.BASE_T + 1, 2 * C_R_LASCHE))   # Ecke: Schlaufe
    # Nut für Arm 2 gefüllt: Teil 05 wird auf dem Rohr in +y aufgeschoben (Arm 2 sitzt auf dem Boden, nicht in einer Nut)
    fill = I(box(-pt.ARM_W / 2 - 0.3, pt.ARM_W / 2 + 0.3, -pt.A1 - pt.ARM_T - 0.3, -pt.A1 + 0.3, 0.0, pt.BASE_T),
             T([0, (pt.BASE_Y0 + pt.BASE_Y1) / 2, 0], RBox(30.0, pt.BASE_Y1 - pt.BASE_Y0, pt.BASE_T, 5)))
    body = U(part_yoke_r2(), tab, fill)
    body = D(body, D(box(-100, 100, -100, 100, -1, pt.BASE_T + 0.5), cyl_z(0, 0, -2, pt.BASE_T + 1, 2 * C_R_LASCHE)))   # Boden-Ecken (Schlaufe)
    return D(body, *[cyl_z(x, y, -1, pt.BASE_T + 1, 3.4) for x, y in TAB_BOLTS])


def part_arm2_r8():
    """Variante C: Arm 2 (Lagerauge 61800) + Aussenwand (Lagerauge 685) + Steg + Flansch + Klotz als EIN Teil (Pan-Koord.)."""
    y0w, y1w = _sup_y()
    yb = pt.BASE_Y0 - 0.3                                  # Ende des Gabelbodens (y -48,5) + Luft
    kx0, kx1, ktop = C_KLOTZ
    a2 = I(part_arm2_r2(), box(-50, 50, -60, 0, pt.BASE_T + 0.3, 100))   # ohne Zapfen in der Nut: in +y aufschiebbar
    steg = U(*[box(min(a, b), max(a, b), y0w + 0.5, TAB[2] - 0.3, C_Z0, top) for a, b, top in C_STEG])
    klotz = box(kx0, kx1, TAB[2], -pt.A1 - 0.5, pt.BASE_T + 0.3, ktop)
    tri = T([0, y0w, 0], RM([[1, 0, 0], [0, 0, 1], [0, 1, 0]], Prism([(C_WAND_X[0], 0.0), (C_WAND_X[1], 0.0), (6.0, AXZ_C), (-6.0, AXZ_C)], y1w - y0w)))
    wand = U(tri, cyl_y(0, AXZ_C, y0w, y1w, BRG2[1] + 8.0))
    rippe = rib_yz(-1.5, 3.0, y0w, -1, 0.0, C_RIPPE, 20.0)
    body = I(U(a2, steg, klotz, wand, rippe), cyl_z(0, 0, -20.0, 120.0, 2 * C_R_MAX))
    body = D(body, D(box(-100, 100, -100, 0, -1, C_Z0), cyl_z(0, 0, -2, C_Z0 + 1, 2 * C_R_LASCHE)))   # unten frei über der Schlaufe
    # aussen unten 45° abgeschrägt (ab r 78,5): dort steigt die Schlaufe zur Klemme an
    body = D(body, D(box(-100, 100, -100, 0, C_Z0 - 0.01, C_Z0 + 3.6), T([0, 0, C_Z0 - 0.01], Cyl(3.62, r1=78.5, r2=82.12))))
    cut = [cyl_y(0, AXZ_C, y0w - 1, y1w + 1, BRG2[1])]
    for x, y in TAB_BOLTS:
        cut.append(cyl_z(x, y, pt.BASE_T - 1, ktop + 1, 3.4))
    return D(body, *cut)


AXZ_C = pt.AXZ


# ======================= RUNDE 9: BÜGEL NACH SKIZZE DES BESITZERS =============
# Besitzer 01.12.2026 (Skizze, ersetzt Variante C): drei gleich hohe Laschen in einer Reihe (links aussen = Lampenhalter-Fach,
# Mitte, rechts aussen = Kopf-Fach), oben halbrund, 5 dick, Boden bündig mit den äusseren Laschen (U-Form, aussen gerundet),
# innen Rundungen r 6, keine Stützen / Befestigungsbügel aussen. Pan-Achse in der Mitte des Bügels (der Kopf sitzt daneben).
# Trennstelle über der Pan-Achse: Teil 1 = linke + mittlere Lasche + linke Bodenhälfte, Teil 2 = rechte Lasche + rechte Hälfte.
# Neuer Drehteller: Mulde 1 mm + Schienen mit 30°-Schrägen vorne / hinten, je Teil 4 × M3 von unten in Gewindeeinsätze.
# Bügel-Koordinaten = Pan-Koordinaten der Runden ≤ 8 (Kippachse bei (0, 0, AXZ), Kopf-Mitte y 0); auf den Teller gesetzt mit
# T([0, BG_Y, BG_Z]) (Kippachse 5 mm höher als bisher, damit der Boden 10 dick werden kann).
BG_T = 5.0                               # Laschen-Dicke
BG_D = 28.0                              # Laschen-Tiefe (x) = Boden-Tiefe; oben Halbkreis r 14 um die Kippachse
BG_R_IN, BG_R_OUT, BG_FASE = 6.0, 6.0, 0.6   # Innenrundung, Aussenrundung unten (U), Kantenbruch
BG_TOP = 4.0                             # Oberkante Boden (Bügel-Koord.; der Kopf / Halter dreht bis z 6,6 / 7,0)
BG_Z = 5.0                               # Bügel 5 mm höher auf den Teller (Teller-Oberseite = Bügel z -5)
BG_MULDE = 1.0                           # Mulde im Teller
BG_BOT = -BG_Z - BG_MULDE                # Unterkante Boden in der Mulde (-6)
BG_BOT_AUSSEN = 2.7 - BG_Z               # Unterkante aussen (Pan z 2,7): Schlaufe ≥ 9,5 mm frei
BG_Y_MULDE = 34.0                        # bis |y_pan| 34 liegt der Boden tief, dann 45° nach oben
BG_SCHRAUBEN = [(sx * 8.0, sy * yy) for sy in (-1, 1) for yy in (10.0, 18.0) for sx in (-1, 1)]   # Pan-Koord.: je Teil 4
BG_FUGE = 0.1                            # halbe Fuge an der Trennstelle (+ Fase 0,8 als Schattenfuge)
TT_SCHIENE = 30.0                        # Grad, Schrägen des Tellers
if V6_RUNDE >= 9:
    SUP_T = BG_T                         # linke Lasche 5 dick (Lager 685 ist 5 breit)
    SUP_LUFT = 1.0                       # Halter ↔ linke Lasche (Runde 7/8: 1,5) -> Gesamtbreite 120,4


def bg_y_lr():
    """Aussenkanten des Bügels (Bügel-y): rechts (Arm-1-Seite) und links (Lampen-Seite)."""
    return pt.A1 + pt.ARM_T, _sup_y()[0]


def bg_shift():
    yr, yl = bg_y_lr()
    return np.array([0.0, -(yr + yl) / 2.0, BG_Z])      # Bügel -> Pan: Mitte des Bügels über die Pan-Achse


def tilt_o():
    """Kippachse in Pan-Koordinaten (z über der Telleroberseite)."""
    if V6_RUNDE >= 9:
        return bg_shift() + np.array([0.0, 0.0, pt.AXZ])
    return np.array([0.0, 0.0, pt.AXZ])


def _okt_xy(x0, x1, y0, y1, c):
    """Rechteck in x-y mit gebrochenen Ecken (c), CCW."""
    return [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]


def _lasche(y0, y1, z0):
    """Lasche: Profil x-z (Rechteck bis zur Achse + Halbkreis r 14), senkrechte Kanten gebrochen."""
    r = BG_D / 2
    prof = U(box(-r, r, y0, y1, z0, pt.AXZ), cyl_y(0, pt.AXZ, y0, y1, BG_D))
    okt = T([0, 0, z0 - 1], Prism(_okt_xy(-r, r, y0, y1, BG_FASE), pt.AXZ + r - z0 + 2))
    return I(prof, okt)


def _boden_profil_y(yb0, yb1):
    """Boden zwischen yb0 und yb1 (Bügel-y): unten tief in der Mulde, aussen 45° hoch (Schlaufe), U-Ecken aussen gerundet."""
    yr, yl = bg_y_lr()
    sy = bg_shift()[1]
    r = BG_D / 2
    ym0, ym1 = -BG_Y_MULDE - sy, BG_Y_MULDE - sy                # Bereich tief (Bügel-y)
    dz = BG_BOT_AUSSEN - BG_BOT
    tief = box(-r, r, max(yb0, ym0), min(yb1, ym1), BG_BOT, BG_TOP)
    hoch = box(-r, r, yb0, yb1, BG_BOT_AUSSEN, BG_TOP)
    keile = []
    for sgn, ym in ((-1, ym0), (1, ym1)):                       # 45°-Übergang (Prisma in y-z, extrudiert in x)
        pts = [(ym, BG_BOT), (ym + sgn * dz, BG_BOT_AUSSEN), (ym, BG_BOT_AUSSEN)]
        if sgn < 0:
            pts = [pts[0], pts[2], pts[1]]
        pts = pts if _ccw(pts) else pts[::-1]
        keile.append(T([-r, 0, 0], RM([[0, 0, 1], [1, 0, 0], [0, 1, 0]], Prism(pts, BG_D))))
    body = I(U(tief, hoch, *keile), box(-r, r, yb0, yb1, BG_BOT - 1, BG_TOP))
    okt2 = T([0, 0, BG_BOT - 1], Prism(_okt_xy(-r, r, yb0 - 5, yb1 + 5, BG_FASE), BG_TOP - BG_BOT + 2))
    return I(body, okt2, _x_fase(BG_BOT, BG_TOP, yb0, yb1))


def _u_ecken(yb0, yb1):
    """Abzug für die äusseren unteren Ecken (U-Form, r 6 in y-z), nur wo der Teil die Aussenkante hat."""
    yr, yl = bg_y_lr()
    r = BG_D / 2
    cuts = []
    for ye, sgn in ((yr, 1), (yl, -1)):
        if yb0 - 0.01 <= ye <= yb1 + 0.01:
            yc, zc = ye - sgn * BG_R_OUT, BG_BOT_AUSSEN + BG_R_OUT
            cuts.append(D(box(-r - 1, r + 1, *sorted([ye + sgn * 1.0, yc]), BG_BOT_AUSSEN - 1, zc),
                          cyl_x(yc, zc, -r - 2, r + 2, 2 * BG_R_OUT)))
    return cuts


def _ccw(pts):
    a = 0.0
    for i in range(len(pts)):
        x0, y0 = pts[i]; x1, y1 = pts[(i + 1) % len(pts)]
        a += x0 * y1 - x1 * y0
    return a > 0


def _ccw_fix(pts):
    return pts if _ccw(pts) else pts[::-1]


def _x_fase(z0, z1, y0, y1):
    """Kanten des Bodens längs y (oben vorne / hinten) gebrochen: Prisma im x-z-Schnitt."""
    r = BG_D / 2
    pts = _ccw_fix([(-r + BG_FASE, z0 - 1), (r - BG_FASE, z0 - 1), (r, z0 - 1 + BG_FASE), (r, z1 - BG_FASE), (r - BG_FASE, z1),
                    (-r + BG_FASE, z1), (-r, z1 - BG_FASE), (-r, z0 - 1 + BG_FASE)])
    # Prisma in x-z (Punkte (x, z)), extrudiert in y
    return T([0, y0 - 5, 0], RM([[1, 0, 0], [0, 0, 1], [0, 1, 0]], Prism(pts, y1 - y0 + 10)))


def _kehle(yf, sgn, z0=BG_TOP):
    """Innenrundung r 6 zwischen Laschenfläche (y = yf) und Bodenoberseite, auf der Seite sgn (+1: +y)."""
    r = BG_D / 2
    y0, y1 = sorted([yf, yf + sgn * BG_R_IN])
    return D(box(-r + BG_FASE, r - BG_FASE, y0, y1, z0 - 0.01, z0 + BG_R_IN), cyl_x(yf + sgn * BG_R_IN, z0 + BG_R_IN, -r - 1, r + 1, 2 * BG_R_IN))


def _tropfen_x(x, z, y0, y1, d, dach=0.8):
    """Bohrung entlang y, liegend gedruckt (+x oben): Kreis + 45°-Dach Richtung +x, flach bei r + dach."""
    r = d / 2
    dia = T([x, 0, z], R([0, 45, 0], box(-r, r, y0, y1, -r, r)))
    return U(cyl_y(x, z, y0, y1, d), I(dia, box(x, x + r + dach, y0, y1, z - r, z + r)))


def _tropfen_z_x(x, y, z0, z1, d, dach=0.6):
    """Bohrung entlang z (Einsatz), liegend gedruckt (+x oben): Kreis + Dach Richtung +x."""
    r = d / 2
    dia = T([x, y, 0], R([0, 0, 45], box(-r, r, -r, r, z0, z1)))
    return U(cyl_z(x, y, z0, z1, d), I(dia, box(x, x + r + dach, y - r, y + r, z0, z1)))


INS_D9, INS_L9 = 4.0, 6.7                # Gewindeeinsatz M3 × 5,7: Loch Ø4,0 × 6,7


def part_buegel_r9(teil=0):
    """Bügel Runde 9 (Bügel-Koordinaten). teil 0 = ganz, 1 = links + Mitte, 2 = rechts."""
    yr, yl = bg_y_lr()
    sy = bg_shift()[1]
    ys = -sy                                                 # Trennstelle (über der Pan-Achse)
    ym0, ym1 = -pt.A1 - pt.ARM_T, -pt.A1                     # mittlere Lasche
    yw0, yw1 = _sup_y()                                      # linke Lasche (= Aussenwand)
    yA0, yA1 = pt.A1, pt.A1 + pt.ARM_T                       # rechte Lasche (Servo)
    if teil == 1:
        yb0, yb1 = yl, ys - BG_FUGE
    elif teil == 2:
        yb0, yb1 = ys + BG_FUGE, yr
    else:
        yb0, yb1 = yl, yr
    parts = [_boden_profil_y(yb0, yb1)]
    las = []
    if teil in (0, 1):
        las += [(yw0, yw1), (ym0, ym1)]
    if teil in (0, 2):
        las += [(yA0, yA1)]
    for a, b in las:
        parts.append(_lasche(a, b, BG_BOT_AUSSEN))
    kehlen = []
    if teil in (0, 1):
        kehlen += [(yw1, 1), (ym0, -1), (ym1, 1)]
    if teil in (0, 2):
        kehlen += [(yA0, -1)]
    for yf, sg in kehlen:
        parts.append(_kehle(yf, sg))
    body = U(*parts)
    # äussere Laschen: unten bündig in die U-Rundung (Lasche reicht bis zur Bodenunterkante, dort gerundet wie der Boden)
    body = I(body, box(-50, 50, yb0, yb1, BG_BOT - 1, 200))
    cut = _u_ecken(yb0, yb1)
    # Trennstelle: Schattenfuge (Fase 0,8 oben)
    if teil == 1:
        cut.append(T([0, yb1, BG_TOP], R([45, 0, 0], box(-20, 20, -0.57, 0.57, -0.57, 0.57))))
    if teil == 2:
        cut.append(T([0, yb0, BG_TOP], R([45, 0, 0], box(-20, 20, -0.57, 0.57, -0.57, 0.57))))
    # Lager: 61800 in der Mitte, 685 links (Pressitz + Tropfen-Dach), Servo-Horn rechts
    if teil in (0, 1):
        cut.append(_tropfen_x(0, pt.AXZ, ym0 - 1, ym1 + 1, BRG_OD + 0.1))
        cut.append(_tropfen_x(0, pt.AXZ, yw0 - 1, yw1 + 1, BRG2[1] + 0.1))
    if teil in (0, 2):
        rec = T([0, yA0 - 0.1, pt.AXZ], R([-90, 0, 0], pt.horn_recess_z(0, 0, 0, pt.ARM_HORN_RECESS + 0.1, along="y")))
        rec = I(rec, box(-50, 50, yA0 - 1, yA1, pt.AXZ - 40, pt.AXZ + pt.HORN_HUB_D / 2 + 0.3))   # einarmiges Horn nach unten
        cut.append(rec)
        cut.append(cyl_y(0, pt.AXZ, yA0 - 1, yA1 + 1, 5.5))
        for dz in (-14.0, -10.0):
            cut.append(cyl_y(0, pt.AXZ + dz, yA0, yA1 - 0.8, 1.5))
    # Zugang zur Mittelschraube des Pan-Servos (über der Pan-Achse, halb in jedem Teil): Ø6,5 durch den Boden
    cut.append(cyl_z(0, ys, BG_BOT - 1, BG_TOP + 1, 6.5))
    # Gewindeeinsätze von unten (Pan-Koordinaten -> Bügel-y)
    for x, y in BG_SCHRAUBEN:
        yb = y - sy
        if yb0 + 3 < yb < yb1 - 3:
            cut.append(_tropfen_z_x(x, yb, BG_BOT - 1, BG_BOT + INS_L9, INS_D9))
    return D(body, *cut)


def part_turntable_r9():
    """Drehteller Runde 9 (Pan-Koord., Oberseite z 0): Mulde für den Bügelboden, Schienen mit 30°-Schrägen bis zur
    Oberkante des Bodens, Enden 30° abgeschrägt (nie über den Teller hinaus), 8 Senkungen M3 von unten, Kugelrille,
    Servohorn-Tasche wie bisher; ohne die alten Löcher und Taschen."""
    R_ = pt.TT_R
    disc = cyl_z(0, 0, -pt.TT_T, 0, 2 * R_)
    r = BG_D / 2 + 0.3
    h = BG_TOP + BG_Z                                         # Oberkante Boden über dem Teller (9)
    run = h / math.tan(math.radians(TT_SCHIENE))
    schienen = []
    for sg in (-1, 1):
        pts = [(sg * r, 0.0), (sg * (r + run), 0.0), (sg * r, h)]
        pts = _ccw_fix(pts)
        schienen.append(T([0, -R_ - 1, 0], RM([[1, 0, 0], [0, 0, 1], [0, 1, 0]], Prism(pts, 2 * R_ + 2))))
    kegel = Cyl(h, r1=R_, r2=R_ - run)
    body = U(disc, I(U(*schienen), kegel))
    cut = [T([0, 0, -pt.TT_T - pt.GROOVE_OFF], Torus(pt.BB_RING_R, pt.GROOVE_R)),
           pt.horn_recess_z(0, 0, -pt.TT_T - 0.1, -pt.TT_T + pt.HORN_POCKET, along="y"),
           cyl_z(0, 0, -pt.TT_T - 1, 1, 5.5),
           box(-r, r, -R_ - 1, R_ + 1, -BG_MULDE, h + 1)]          # Mulde + Kanal zwischen den Schienen
    for y in (-14.0, -10.0, 10.0, 14.0):
        cut.append(cyl_z(0, y, -pt.TT_T - 1, -1.0 - BG_MULDE, 1.5))
    for x, y in BG_SCHRAUBEN:
        cut.append(cyl_z(x, y, -pt.TT_T - 1, 1, 3.4))
        cut.append(cyl_z(x, y, -pt.TT_T - 1, -pt.TT_T + 3.0, 6.5))   # Kopf versenkt (M3 × 8 Zylinderkopf)
    return D(body, *cut)


EINSATZ_AUSZUG = 400.0                   # N, Gewindeeinsatz M3 in PETG, Auszug (ANNAHME, Herstellerangaben 500–900 N in PLA/PETG)


def festigkeit_r9(n_sturz=300.0):
    """Grob: Sturz / Stoss auf den Bügel Runde 9. Lasten aus festigkeit_r7 (Halter zwischen 61800 und 685) + Kopf.
    Laschen: Biegung am Fuss (Höhe bis zur Achse), Boden: Kragarm vom Ende der Mulde bis zur äusseren Lasche,
    Trennstelle: Schrauben / Einsätze ziehen (Kippen um die Kante am Mulden-Ende)."""
    r7 = festigkeit_r7(n_sturz)
    it = mass_items_r3()
    m_tot = sum(g for n, g, c, r in it) / 1000.0
    m_h = r7["m"]
    m_kopf = m_tot - m_h
    sy = bg_shift()[1]
    yr, yl = bg_y_lr()
    h = pt.AXZ - BG_TOP
    W_l_y = BG_D * BG_T ** 2 / 6                 # Lasche, Last quer (y)
    W_l_x = BG_T * BG_D ** 2 / 6                 # Lasche, Last längs (x)
    t_end = BG_TOP - BG_BOT_AUSSEN
    W_b = BG_D * t_end ** 2 / 6                  # Boden aussen (Biegung um x)
    rows = []
    for fall, n in (("Eigengewicht (1 g)", 1.0), ("Stoss 5 g", 5.0), ("Sturz ~%d g (ANNAHME)" % n_sturz, n_sturz)):
        row = [x for x in r7["rows"] if x["fall"].startswith(fall.split(" ")[0]) and x["modus"] == "Stütze steif"][0]
        F_out = row["R_out"]                                   # linke Lasche (685)
        F_kopf = m_kopf * 9.81 * n
        F_mid = row["R_in"] + F_kopf / 2                       # mittlere Lasche (61800 + Kopf-Hälfte)
        F_r = F_kopf / 2                                       # rechte Lasche (Servo)
        lev_l = abs(yl + sy) - BG_Y_MULDE                      # Kragarm links / rechts (ab Mulden-Ende)
        lev_r = abs(yr + sy) - BG_Y_MULDE
        sig_b = max(F_out * lev_l, F_r * lev_r) / W_b
        # Trennstelle Teil 1: Kippen um die Kante am Mulden-Ende (y_pan -34); Schrauben bei -10 / -18 (je 2)
        Mk = F_out * lev_l
        arms = [BG_Y_MULDE - abs(y) for x, y in BG_SCHRAUBEN if y < 0]
        F_schr = Mk * max(arms) / sum(a * a for a in arms)      # höchstbelastete Schraube (lineare Verteilung)
        rows.append(dict(fall=fall, F_out=F_out, F_mid=F_mid, F_r=F_r,
                         sf_lasche_quer=WERKSTOFFE["PETG gedruckt"] / max(F_out * h / W_l_y, 1e-9),
                         sf_lasche_laengs=WERKSTOFFE["PETG gedruckt"] / max(max(F_out, F_mid, F_r) * h / W_l_x, 1e-9),
                         sf_boden=WERKSTOFFE["PETG gedruckt"] / max(sig_b, 1e-9),
                         sf_einsatz=EINSATZ_AUSZUG / max(F_schr, 1e-9), F_schr=F_schr,
                         sf_rohr=row["sf_rohr"], sf_nabe=row["sf_nabe"], sf_lager=min(row["sf_lager_in"], row["sf_lager_aus"])))
    return dict(m_kopf=m_kopf, m_h=m_h, rows=rows, W_b=W_b, t_end=t_end)


def arm2_part():
    if V6_RUNDE >= 9:
        return T(list(bg_shift()), part_buegel_r9(1))
    return part_arm2_r8() if V6_RUNDE >= 8 else part_arm2_r2()


def yoke_part():
    if V6_RUNDE >= 9:
        return T(list(bg_shift()), part_buegel_r9(2))
    return part_yoke_r8() if V6_RUNDE >= 8 else part_yoke_r2()


def turntable_part():
    return part_turntable_r9() if V6_RUNDE >= 9 else pt.part_turntable()


def support_dummies():
    ys0, ys1 = _sup_y()
    yo = _holder_outer_y()
    return {"pin": cyl_y(0, 0, ys0 - (0.0 if V6_RUNDE >= 9 else 1.0), LH_Y - 4.0, PIN_D),
            "bearing2": T([0, 0, 0], D(cyl_y(0, 0, ys0, ys1, BRG2[1] - 0.2), cyl_y(0, 0, ys0 - 1, ys1 + 1, BRG2[0] + 0.1)))}


# ======================= RUNDE 10: SCHEINWERFER MIT ALU-KLOTZ ===================
# Besitzer 05.12.2026 (Skizzen 21:11–21:27, OK zum Umsetzen): statt zwei Bechern + Fischer-Kühlkörpern ein gefertigter
# Alu-Klotz (Höhe = Kopfhöhe 64, Breite 24, Tiefe 15) mit beiden ILS-Sternen vorne übereinander (weiss oben, IR unten,
# Mitte–Mitte 34), 2 × M3 hinten. Druckteil = Schacht: Klotz von oben einschieben, Deckel oben klemmt ihn und trägt die
# Status-LED; vorne je ein Fenster mit Fassung für eine Linse (Carclo 10196 Ø20 × 10); aussen ringsum gerundet;
# innen die Nabe auf dem Rohr 10 × 1 (61800 in der Mittellasche), aussen der Stift Ø5 (685 in der linken Lasche).
# Lage wie bisher: seitlich (links) am Bügel neben dem Kopf, gleiche Kippachse.
# Koordinaten: Kipp-Koordinaten (Kippachse = y-Achse, Blick +x, z oben), Kopf-Mitte y 0, Halter bei y -45 … -79.
KL_B, KL_T, KL_H = 24.0, 15.0, 64.0      # Alu-Klotz: Breite (y), Tiefe (x), Höhe (z)
KL_STERN_ABST = 34.0                      # Mitte–Mitte der Sterne (z)
KL_FASE = 0.5                             # Kanten des Klotzes gebrochen (gleitet im Schacht)
KL_M3 = [(9.0, 12.0), (9.0, 52.0)]        # 2 × M3 hinten (Klotz-Koord. y, z ab aussen / unten), 6 tief
KL_DRAHT = [(18.0, 27.5), (18.0, 36.5)]   # 2 × Ø3 durch (Litzen der Sterne nach hinten), zwischen den Sternen, innen
KL_DRAHT_D = 3.0
RHO_ALU = 2.70                            # g/cm³ (EN AW-6060 / 6082)
STERN_D, STERN_H = 20.0, 3.85             # ILS PowerStar (RS-Angabe 20 × 20 × 3,85)
LINSE_D, LINSE_H = 20.0, 10.0             # Carclo 10196 (RS 697-4272): Ø20 × 10 – Parameter (IR: Linse optional)
LINSE_LIP, LINSE_LIP_D = 1.6, 18.0        # Schulter vorne (hält die Linse), Lichtöffnung
SH_SPIEL = 0.2                            # Spiel Klotz ↔ Schacht je Seite
SH_HINTEN = 4.0                           # Rückwand (mit Kabelrille 2,5 tief)
SH_INNEN, SH_AUSSEN = 3.0, 4.0            # Seitenwände: innen (Nabe, Rohr-Ende), aussen (Stift Ø5)
SH_BODEN, SH_DECKEL = 2.0, 2.5            # Boden, Deckelplatte
SH_R_PROFIL, SH_R_KANTE = 8.0, 2.0        # Rundung im Seitenprofil (x-z) und an allen übrigen Kanten
SH_R_AUSSEN = 5.0                         # Kanten der Aussenseite (passt in die Kehle r 6 der linken Lasche)
SH_R_PROFIL_OBEN = 3.0                    # oben kleiner (der Deckel ist nur 2,5 dick und liefe sonst am Rand spitz aus)
SH_KLEMM = 0.1                            # Deckel drückt 0,1 mm auf den Klotz (sonst Pad 0,5 mm)
SH_RILLE = (5.5, 2.2)                     # Kabelrille hinten (Breite, Tiefe), auf der Innenseite (zur Nabe); Wand dahinter 1,8
SH_ABLAUF_D = 4.0                         # hinten unten: Ablauf / Kabelauslass (Option) Ø4
G_STERN, G_LINSE = 2.5, 1.0               # g (Schätzung, scheinwerfer.md: 2–3 g netto, Linse ca. 1 g)
LAMP_P_R10 = 2.0                          # W elektrisch pro Stern (Besitzer: ca. 2 W), höchstens ca. 5 Min. am Stück
ALU_C = 0.90                              # J/(g·K)
# ---- RUNDE 11 (Besitzer 05.12.2026 ✅): Sterne geschraubt + Wärmeleitpad, Linse auch vor IR, Klotz hinten mit Taschen ----
# Lochbild der ILS PowerStar Ø20 (SC211): Datenblatt nennt nur «mounting holes using M3 screws» und 20 × 20 × 3,85 (weiss) /
# 4,2 (IR OSLON Black mit 50°-Linse); Lochabstand und Lage nur in der Zeichnung (Bild) -> ANNAHME, AM ECHTEN STERN NACHMESSEN.
R11 = V6_RUNDE >= 11
STERN_SCHRAUBE = "M3"                     # «M3» (Datenblatt) oder «M2» (falls die Löcher kleiner sind)
STERN_LOCH_ABST = 15.0                    # Lochabstand Mitte–Mitte (ANNAHME – am echten Stern nachmessen!)
STERN_LOCH_WINKEL = 90.0                  # Lage der 2 Löcher: 90 = übereinander (z), 0 = nebeneinander (y)
STERN_GEW_TIEF = 5.0                      # Gewinde vorne in den Klotz (Kernloch 0,5 tiefer)
STERN_PCB = 1.6                           # Alu-Platine des Sterns (ANNAHME)
STERN_KOPF_H = 1.65 + 0.5                 # Linsenkopf ISO 7380 M3 (1,65) + Kunststoff-Scheibe 0,5 (Datenblatt: Schrauben isolieren)
STERN_PAD = 0.25 if R11 else 0.0          # Wärmeleitpad zwischen Stern und Klotz (0,2–0,25 mm, Ø20 / 20 × 20)
STERN_H_IR = 4.2 if R11 else STERN_H      # IR-Stern mit 50°-Primärlinse (Datenblatt OSLON Black PowerStar IR)
LINSE_LUFT = 0.25                         # Linse vor der höheren LED
KL_TASCHE_TIEF = 7.0                      # Taschen hinten (Fräser R 2): Vorderplatte bleibt 8 mm voll (Wärmeweg zu den Sternen)
KL_TASCHEN = ([(13.5, 21.5, 3.0, 23.0), (13.5, 21.5, 41.0, 61.0),        # (y0, y1, z0, z1) in Klotz-Koord.: neben den
               (2.5, 11.0, 17.5, 30.0), (2.5, 11.0, 34.0, 46.5)]         # M3 hinten, den Litzenlöchern und den Kanten
              if R11 else [])
KL_TASCHE_R = 2.0


def stern_loecher():
    """Gewindelöcher der Sterne vorne (Klotz-Koord. y, z) – 2 je Stern"""
    a = math.radians(STERN_LOCH_WINKEL)
    dy, dz = math.cos(a) * STERN_LOCH_ABST / 2, math.sin(a) * STERN_LOCH_ABST / 2
    out = []
    for zs in (KL_H / 2 - KL_STERN_ABST / 2, KL_H / 2 + KL_STERN_ABST / 2):
        out += [(KL_B / 2 - dy, zs - dz), (KL_B / 2 + dy, zs + dz)]
    return out if R11 else []


def stern_kern():
    return {"M3": 2.5, "M2": 1.6}[STERN_SCHRAUBE]
# Lage (x Klotz-Mitte, z Klotz-Mitte) – x ausgeglichen mit masse_r3 (Schwerpunkt auf der Kippachse), siehe kl_ausgleich()
KL_XC = float(os.environ.get("V6_KL_XC", "-8.4" if R11 else "-7.0"))   # R11: Taschen hinten -> 1,4 mm zurück
KL_ZC = 0.0
SH_Y_IN = -(pt.A1 + pt.ARM_T) - 5.5      # Innenseite des Schachts (wie die Platte bisher, -45)
SH_LUFT_NABE = 1.0                        # Nabe ↔ Mittellasche axial


def kl_geo():
    """Masse des Halters Runde 10 (Kipp-Koordinaten)."""
    y_in = SH_Y_IN
    py1 = y_in - SH_INNEN                                 # Tasche innen
    py0 = py1 - KL_B - 2 * SH_SPIEL                       # Tasche aussen
    y_out = py0 - SH_AUSSEN
    kx0, kx1 = KL_XC - KL_T / 2, KL_XC + KL_T / 2          # Klotz hinten / vorne
    kz0, kz1 = KL_ZC - KL_H / 2, KL_ZC + KL_H / 2
    xr = kx0 - SH_SPIEL - SH_HINTEN                       # Schacht hinten aussen
    xf = kx1 + STERN_PAD + max(STERN_H, STERN_H_IR) + LINSE_LUFT + LINSE_H + LINSE_LIP   # vorne aussen (Linse 0,25 vor dem höheren Stern)
    zb = kz0 - SH_SPIEL - SH_BODEN
    zw = kz1 + SH_KLEMM + 0.3                             # Oberkante Wände (= Trennfuge zum Deckel)
    zt = zw + SH_DECKEL
    ky = (py0 + py1) / 2
    return dict(y_in=y_in, py0=py0, py1=py1, y_out=y_out, kx0=kx0, kx1=kx1, kz0=kz0, kz1=kz1, xr=xr, xf=xf, zb=zb, zw=zw,
                zt=zt, ky=ky, zs_w=KL_ZC + KL_STERN_ABST / 2, zs_ir=KL_ZC - KL_STERN_ABST / 2,
                led=(kx0 + 5.0, ky + 3.0), xl0=kx1 + STERN_PAD + max(STERN_H, STERN_H_IR) + LINSE_LUFT)


def _sh_huelle():
    """Aussenform: Seitenprofil (x-z) mit R 8, übrige Kanten R 2."""
    g = kl_geo()
    dx, dz, wy = g["xf"] - g["xr"], g["zt"] - g["zb"], g["y_in"] - g["y_out"]
    cx, cz = (g["xf"] + g["xr"]) / 2, (g["zt"] + g["zb"]) / 2
    prof = U(I(T([cx, g["y_in"], cz], R([90, 0, 0], RBox(dx, dz, wy, SH_R_PROFIL))), box(-200, 200, -200, 200, -200, cz)),
             I(T([cx, g["y_in"], cz], R([90, 0, 0], RBox(dx, dz, wy, SH_R_PROFIL_OBEN))), box(-200, 200, -200, 200, cz, 200)))
    k_xy = T([cx, (g["y_in"] + g["y_out"]) / 2, g["zb"]], RBox(dx, wy, dz, SH_R_KANTE))
    k_yz = T([g["xr"], (g["y_in"] + g["y_out"]) / 2, cz], R([0, 90, 0], RBox(dz, wy, dx, SH_R_KANTE)))
    ra, wy2 = SH_R_AUSSEN, wy + 2 * SH_R_AUSSEN           # aussen (zur linken Lasche, Kehle r 6) grösser gerundet
    ym2 = g["y_out"] + wy2 / 2
    a_xy = T([cx, ym2, g["zb"]], RBox(dx, wy2, dz, ra))
    a_yz = T([g["xr"], ym2, cz], R([0, 90, 0], RBox(dz, wy2, dx, ra)))
    return I(prof, k_xy, k_yz, a_xy, a_yz)


def _sh_tasche():
    g = kl_geo()
    tasche = box(g["kx0"] - SH_SPIEL, g["kx1"] + SH_SPIEL, g["py0"], g["py1"], g["kz0"] - SH_SPIEL, g["zt"] + 1)
    sw = STERN_D + 0.6                                    # Rinne für die Sterne beim Einschieben (vorne, ganze Höhe)
    zr0 = g["zs_ir"] - sw / 2 - (1.0 if R11 else 0.0)    # R11: Platz für den unteren Schraubenkopf (r 2,85 bei 7,5 unter der Mitte)
    rinne = box(g["kx1"], g["xl0"], g["ky"] - sw / 2, g["ky"] + sw / 2, zr0, g["zt"] + 1)
    return U(tasche, rinne)


def part_schacht_r10():
    """Lampenhalter Runde 10 (Druckteil 08): Schacht für den Alu-Klotz, Fenster + Linsenfassungen, Nabe innen (Rohr 10 × 1,
    Klemmschraube M3), Stift Ø5 aussen, Kabelrille hinten -> Rille innen -> ins Rohr, Ablauf hinten unten."""
    g = kl_geo()
    body = I(_sh_huelle(), box(-200, 200, -200, 200, -200, g["zw"]))
    hub = cyl_y(0, 0, g["y_in"] - 0.1, -(pt.A1 + pt.ARM_T) - SH_LUFT_NABE, LH_HUB_D)
    collar = cyl_y(0, 0, -(pt.A1 + pt.ARM_T) - SH_LUFT_NABE - 0.1, -(pt.A1 + pt.ARM_T) - 0.4, BRG_ID + 3.0)
    body = U(body, hub, collar)
    x_lin0 = g["xl0"]
    cut = [_sh_tasche()]
    for zs in (g["zs_w"], g["zs_ir"]):                    # Linsenfassung + Lichtöffnung
        cut.append(cyl_x(g["ky"], zs, x_lin0 - 0.5, x_lin0 + LINSE_H, LINSE_D + 0.3))
        cut.append(cyl_x(g["ky"], zs, x_lin0, g["xf"] + 1, LINSE_LIP_D))
    yr0, yr1 = g["py1"] - SH_RILLE[0], g["py1"]            # Kabelrille hinten (Innenseite), ganze Höhe, unten Ablauf
    xr1 = g["kx0"] - SH_SPIEL
    cut.append(box(xr1 - SH_RILLE[1], xr1 + 0.01, yr0, yr1, g["zb"] + SH_BODEN - 0.01, g["zt"] + 1))
    cut.append(cyl_x((yr0 + yr1) / 2, g["zb"] + SH_BODEN + SH_ABLAUF_D / 2 - 0.5, g["xr"] - 1, xr1, SH_ABLAUF_D))
    cut.append(box(xr1 - 1.0, 0.0, g["py1"] - 0.01, g["py1"] + 1.6, -2.0, 2.0))      # Rille innen auf Höhe der Achse -> Rohr
    cut.append(cyl_y(0, 0, g["py1"] - 1, -(pt.A1 + pt.ARM_T) + 1, 7.0))              # Durchgang Tasche -> Rohr-Ende
    cut.append(cyl_y(0, 0, g["y_in"] - 2.0, -(pt.A1 + pt.ARM_T) + 1, TUBE_OD + 0.1))  # Rohr (Sackloch, 2 mm in die Wand)
    cut.append(cyl_z(0, (-(pt.A1 + pt.ARM_T) - SH_LUFT_NABE + g["y_in"]) / 2, 3.0, LH_HUB_D / 2 + 1, 2.6))   # Klemmschraube M3 von oben
    cut.append(cyl_y(0, 0, g["y_out"] - 1, g["py0"] + 0.01, PIN_D + 0.1))            # Stift Ø5 (durch, kleben)
    for sy in (-1, 1):                                    # Deckelschrauben M2 × 8 selbstschneidend (vorne, neben der Rinne)
        cut.append(cyl_z((x_lin0 + g["xf"]) / 2 + 1.0, g["ky"] + sy * 10.6, g["zw"] - 8, g["zw"] + 1, 1.6))
    cut.append(cyl_z(xr1 - SH_HINTEN / 2 + 0.3, g["py0"] + 5.0, g["zw"] - 8, g["zw"] + 1, 1.6))   # hinten aussen
    for (yk, zk) in KL_M3:                                # 2 × M3 durch die Rückwand in den Klotz
        cut.append(cyl_x(g["py0"] + SH_SPIEL + yk, g["kz0"] + zk, g["xr"] - 1, xr1 + 0.1, 3.4))
    return D(body, *cut)


def part_schacht_deckel_r10():
    """Deckel (Druckteil 19): Platte mit Zapfen in die Tasche (klemmt den Klotz), Sockel der Status-LED + Diffusor v5.2,
    Kanal für die LED-Beine in die Kabelrille, 3 × M2."""
    g = kl_geo()
    plate = I(_sh_huelle(), box(-200, 200, -200, 200, g["zw"], g["zt"]))
    plug = box(g["kx0"] - SH_SPIEL + 0.15, g["kx1"] + SH_SPIEL - 0.15, g["py0"] + 0.15, g["py1"] - 0.15,
               g["kz1"] - SH_KLEMM, g["zw"] + 0.01)
    lx, ly = g["led"]
    zt = g["zt"]
    sock = cyl_z(lx, ly, zt - 0.01, zt + 3.0, 17.0)
    body = U(plate, plug, sock)
    x_lin0 = g["xl0"]
    xr1 = g["kx0"] - SH_SPIEL
    cut = [cyl_z(lx, ly, zt + 3.0 - v52.SLED_SOCK_T, zt + 4, v52.SLED_SOCK_D),     # Diffusor-Vertiefung
           cyl_z(lx, ly, g["zw"] + 0.8, zt + 4, v52.SLED_D),                      # LED Ø5
           cyl_z(lx, ly, g["kz1"] - SH_KLEMM - 0.1, g["zw"] + 0.8, 5.8),          # Kragen
           box(xr1 - SH_RILLE[1] + 0.5, lx, ly - 1.5, g["py1"] - 1.0, g["kz1"] - 1, g["zw"] + 0.8)]   # Beine -> Rille
    for sy in (-1, 1):
        cut.append(cyl_z((x_lin0 + g["xf"]) / 2 + 1.0, g["ky"] + sy * 10.6, g["zw"] - 1, zt + 1, 2.4))
    cut.append(cyl_z(xr1 - SH_HINTEN / 2 + 0.3, g["py0"] + 5.0, g["zw"] - 1, zt + 1, 2.4))
    return D(body, *cut)


def part_klotz_r10(lokal=False):
    """Alu-Klotz (Dummy / Fertigungsteil). lokal=True: Klotz-Koordinaten (x 0 hinten … 15 vorne, y 0 aussen … 24 innen,
    z 0 unten … 64), sonst Kipp-Koordinaten."""
    f = KL_FASE
    k = I(box(0, KL_T, 0, KL_B, 0, KL_H),
          T([KL_T / 2, KL_B / 2, -1], Prism([(-KL_T / 2 + f, -KL_B / 2), (KL_T / 2 - f, -KL_B / 2), (KL_T / 2, -KL_B / 2 + f),
                                             (KL_T / 2, KL_B / 2 - f), (KL_T / 2 - f, KL_B / 2), (-KL_T / 2 + f, KL_B / 2),
                                             (-KL_T / 2, KL_B / 2 - f), (-KL_T / 2, -KL_B / 2 + f)], KL_H + 2)))
    cut = [cyl_x(y, z, -1, KL_T + 1, KL_DRAHT_D) for y, z in KL_DRAHT]
    cut += [cyl_x(y, z, -1, 6.0, 2.5) for y, z in KL_M3]          # Kernloch M3, 6 tief (Gewinde 5)
    cut += [cyl_x(y, z, KL_T - STERN_GEW_TIEF - 0.5, KL_T + 1, stern_kern()) for y, z in stern_loecher()]   # R11: Sterne schrauben
    for (y0, y1, z0, z1) in KL_TASCHEN:                            # R11: Taschen hinten (leichter)
        cut.append(T([-0.01, (y0 + y1) / 2, (z0 + z1) / 2], R([0, 90, 0], RBox(z1 - z0, y1 - y0, KL_TASCHE_TIEF + 0.01, KL_TASCHE_R))))
    k = D(k, *cut)
    if lokal:
        return k
    g = kl_geo()
    return T([g["kx0"], g["py0"] + SH_SPIEL, g["kz0"]], k)


def lamp_holder_dummies_r10():
    g = kl_geo()
    d = {"klotz": part_klotz_r10()}
    x_lin0 = g["xl0"]
    xs0 = g["kx1"] + STERN_PAD
    for nm, zs in (("w", g["zs_w"]), ("ir", g["zs_ir"])):
        d["star_" + nm] = U(cyl_x(g["ky"], zs, xs0, xs0 + STERN_PCB, STERN_D),
                            cyl_x(g["ky"], zs, xs0 + STERN_PCB, xs0 + (STERN_H if nm == "w" else STERN_H_IR), 6.0))
        if STERN_PAD > 0:                                 # R11: Wärmeleitpad unter dem Stern (mit dem Stern gezeigt)
            d["star_" + nm] = U(d["star_" + nm], cyl_x(g["ky"], zs, g["kx1"], xs0, STERN_D))
        d["lens_" + nm] = U(cyl_x(g["ky"], zs, x_lin0, x_lin0 + 2.0, LINSE_D),
                            T([x_lin0 + 2.0, g["ky"], zs], R([0, 90, 0], Cyl(LINSE_H - 2.0, r1=LINSE_D / 2 - 0.5, r2=LINSE_D / 2 - 0.3))))
    kopf = [cyl_x(g["py0"] + SH_SPIEL + yl, g["kz0"] + zl, xs0 + STERN_PCB, xs0 + STERN_PCB + STERN_KOPF_H, 5.7)
            for (yl, zl) in stern_loecher()]              # R11: Schraubenköpfe (Linsenkopf + Scheibe), mit dem Klotz gezeigt
    if kopf:
        d["klotz"] = U(d["klotz"], *kopf)
    lx, ly = g["led"]
    d["diff"] = T([lx, ly, g["zt"] + 3.0], v52.part_diffuser())
    d["lhdeckel"] = part_schacht_deckel_r10()
    d["tube"] = D(cyl_y(0, 0, g["y_in"] - 2.0, -pt.HW / 2 + 5.0, TUBE_OD), cyl_y(0, 0, -100, 100, TUBE_ID))
    yb0, yb1 = -ARM2_OUT, -pt.A1
    d["bearing"] = D(cyl_y(0, 0, yb0, yb1, BRG_OD - 0.2), cyl_y(0, 0, yb0 - 1, yb1 + 1, BRG_ID + 0.1))
    return d


def _sup_y_r10():
    y1 = kl_geo()["y_out"] - SUP_LUFT
    return y1 - SUP_T, y1


def support_dummies_r10():
    ys0, ys1 = _sup_y()
    return {"pin": cyl_y(0, 0, ys0, kl_geo()["py0"], PIN_D),
            "bearing2": D(cyl_y(0, 0, ys0, ys1, BRG2[1] - 0.2), cyl_y(0, 0, ys0 - 1, ys1 + 1, BRG2[0] + 0.1))}


def kl_masse():
    """Gewichte Runde 10: Klotz (Alu), Schacht + Deckel (gedruckt), Sterne, Linsen."""
    vk = vol_props(part_klotz_r10(), 0.5)
    vs = vol_props(part_schacht_r10(), 0.5)
    vd = vol_props(part_schacht_deckel_r10(), 0.4)
    return dict(klotz=(vk[0] * RHO_ALU, vk[1]), schacht=(vs[0] * RHO_PETG, vs[1]), deckel=(vd[0] * RHO_PETG, vd[1]),
                v_klotz=vk[0])


def lampen_temperatur_r10(t_umg=35.0, dauer=300.0, m=None):
    """Erwärmung des Klotzes in 5 Min. (adiabatisch = ohne Abgabe, vorsichtig) und Beharrung mit grober Abgabe.
    m: Gewicht des Klotzes in g (Runde 11 mit Taschen: aus dem Modell, sonst voll)."""
    if m is None:
        m = vol_props(part_klotz_r10(), 0.5)[0] * RHO_ALU if KL_TASCHEN else KL_B * KL_T * KL_H / 1000.0 * RHO_ALU
    C = m * ALU_C
    res = {}
    a = (2 * (KL_T * KL_H) + KL_T * KL_B) * 1e-6 * 0.5 + KL_B * KL_H * 1e-6 * 0.3   # ANNAHME: Seiten halb, vorne 30 % wirksam
    h = 8.0                                                                            # W/m²K durch die Druckwand (ANNAHME)
    for nm, p in (("ein Stern 2 W", LAMP_P_R10), ("beide Sterne 2 × 2 W", 2 * LAMP_P_R10)):
        q = p * LAMP_HEAT_FRAC
        dT_ad = q * dauer / C
        R_ = 1.0 / (h * a + 2.0 * (0.002 * 0.064 * 2 + 0.03 * 0.034) * 1.0)   # + Wärmeleitung durch 2 mm Wand (grob)
        tau = R_ * C
        dT_5 = q * R_ * (1 - math.exp(-dauer / tau))
        res[nm] = dict(q=q, dT_adiabat=dT_ad, dT_5min=dT_5, dT_dauer=q * R_, tau_min=tau / 60.0)
    return dict(m=m, C=C, faelle=res)


if V6_RUNDE >= 10:
    part_lamp_holder = part_schacht_r10              # noqa: F811
    lamp_holder_dummies = lamp_holder_dummies_r10    # noqa: F811
    _sup_y = _sup_y_r10                              # noqa: F811
    support_dummies = support_dummies_r10            # noqa: F811
    LH_PL_T = SH_INNEN                               # Nabe: Klemmlänge bis in die Innenwand (festigkeit_r7)
    LH_XC = KL_XC
    LH_Y = kl_geo()["ky"]
    LH_TOP = kl_geo()["zt"] + 3.0


# ======================= RUNDE 12: LÜFTERHALTER + LUFTKANAL (Besitzer 07.12.2026 ✅) =============
# Der Besitzer hat nur einen Axiallüfter 30 × 30 × 7,5 (Lochabstand 24, Löcher Ø3,3, 4-polig an FAN des Pi 5) – kein Active
# Cooler, kein Kühlkörper. Zwei neue Druckteile, das Gehäuse (alle bestehenden Teile) bleibt unverändert:
#   20 Lüfterhalter: Platte ÜBER dem Lüfter (Lüfter hängt darunter, bläst nach unten auf den SoC), 4 Klipsstifte durch die
#      Lüfterlöcher, 2 Arme mit Klipsfüssen (Push-Pins) in die 2 Löcher des Active Coolers – alle Stifte zeigen nach unten,
#      darum druckt das Teil umgedreht (Platte auf dem Bett) ohne Stützen.
#   21 Luftkanal: von oben auf die Platte gesteckt (Schürze mit 2 Rastnasen, abziehbar), führt Frischluft vom bestehenden
#      Einlass R3_IN (rechte Wand, Regendach) zur Ansaugseite. Warme Luft geht unter dem Lüfter frei zum Auslass links.
# Pi-Koordinaten (xp, yp) wie die offizielle Zeichnung: Ursprung Ecke USB-C/HDMI-Kante × microSD-Kante, +xp zu Ethernet/USB,
# +yp zur GPIO-Leiste; z ab Oberkante Platine. Im Gehäuse liegt der Pi mit den Buchsen nach vorne (−x), GPIO links (−y):
#   x = R3_PI_X0 + 85 − xp,  y = R3_PI_Y0 + 56 − yp.
# QUELLE der Masse: Raspberry Pi 5 mechanical drawing (Raspberry Pi Ltd, RP-008347-DS-1): Platine 85 × 56, Löcher Ø2,7 auf
# 58 × 49, Kühler-Löcher Ø3 je 6 mm innen neben Loch 1 und Loch 4 -> (3,5 / 9,5) und (61,5 / 46,5). Lage SoC und der Stecker
# (FAN, CAM/DISP, GPIO …) aus der Auswertung der Zeichnung + des offiziellen STEP-Modells in github.com/59psi/SporePrint
# (models/lib/pi5_dims.scad). Höhe SoC 2,0: ANNAHME (Abstand Lüfter ↔ SoC ca. 3 mm).
R12 = V6_RUNDE >= 12
PI5_KUEHL_LOECHER = [(3.5, 9.5), (61.5, 46.5)]   # Zeichnung: Ø3, 6 mm innen neben den Befestigungslöchern 1 und 4
PI5_KUEHL_D = 3.0
PI5_SOC = (33.05, 24.01)                         # BCM2712 Mitte (17 × 14,5)
PI5_SOC_H = 2.0                                  # ANNAHME: Oberkante SoC über der Platine
PI5_PCB_T = 1.6                                  # wie das Modell (echt 1,34–1,41: Klipsfuss hat dann 0,2–0,3 Spiel)
PI5_OBEN = {                                     # Hüllen auf der Platine (xp0, xp1, yp0, yp1, h) – nur für die Prüfung
    "usbc": (6.80, 15.60, -1.35, 6.00, 3.2), "hdmi0": (22.50, 29.10, -1.70, 6.90, 3.4), "hdmi1": (35.90, 42.50, -1.70, 6.90, 3.4),
    "rtc_bat": (16.96, 20.98, 3.30, 6.20, 4.4), "uart": (29.64, 34.96, 2.30, 5.50, 4.4),
    "cam_disp0": (47.19, 50.15, 0.70, 16.20, 4.1), "cam_disp1": (53.39, 56.31, 0.70, 16.20, 4.1),
    "poe": (59.0, 64.0, 7.0, 12.0, 8.5), "gpio": (7.08, 57.82, 49.96, 54.93, 8.56), "fan_hdr": (65.30, 69.70, 40.30, 47.70, 4.3),
    "j_tr": (65.20, 68.30, 49.0, 55.0, 4.5), "led": (0.0, 1.8, 11.7, 14.9, 1.5), "button": (0.4, 3.05, 16.1, 20.7, 3.3),
    "pcie_fpc": (1.24, 5.40, 24.74, 35.24, 4.1), "ethernet": (66.37, 88.05, 2.22, 18.22, 13.88),
    "usb3": (70.47, 88.30, 21.74, 36.33, 16.42), "usb2": (70.33, 88.30, 39.67, 54.25, 16.42),
    "soc": (33.05 - 8.5, 33.05 + 8.5, 24.01 - 7.25, 24.01 + 7.25, 2.0)}
FAN_W, FAN_H, FAN_LOCH, FAN_LOCH_D = 30.0, 7.5, 24.0, 3.3   # Lüfter des Besitzers
FAN_C_PI = (31.0, 24.0)                          # Lüftermitte (xp, yp): über dem SoC, 2 mm Richtung microSD (Klipsstift
#                                                  unten weg vom Stecker CAM/DISP 0)
FAN_LUFT_SOC = 3.0                               # Lüfter-Unterseite ↔ SoC
LH12_PL = 34.0                                   # Platte über dem Lüfter (quadratisch), 2 dick, Öffnung Ø28
LH12_T = 2.0
LH12_OEFF = 28.0
LH12_ARM_B = 5.0                                 # Arme zu den Klipsfüssen
LH12_POST_D, LH12_FUSS_D, LH12_FUSS_H = 5.5, 4.2, 2.0   # Säule, unten schmaler Fuss (Platz neben LED / Stecker)
STIFT_D, STIFT_RAST_D, STIFT_RAST_H, STIFT_SPITZE, STIFT_SCHLITZ = 3.0, 3.7, 0.8, 1.0, 0.6   # Klipsstifte Lüfter (Loch Ø3,3)
KF_D, KF_RAST_D, KF_RAST_H, KF_SPITZE, KF_SCHLITZ = 2.8, 3.6, 0.8, 1.2, 0.6   # Klipsfüsse Pi (Loch Ø3,0)
LK12_W = 1.6                                     # Wand Luftkanal
LK12_SPIEL = 0.2                                 # Schürze innen 34,4 über der Platte 34
LK12_RAST = 0.35                                 # Rastnasen innen an der Schürze (rasten unter der Platte ein)
LK12_MUND_X = (85.0, 117.7)                      # Mündung an der rechten Wand (aussen): Deckelschraube (80 / 128,5) bleibt 1 mm frei
LK12_WAND_LUFT = 0.5                             # Mündung ↔ Innenseite rechte Wand


def pi2w(xp, yp):
    """Pi-Koordinaten (Zeichnung) -> Gehäuse x, y"""
    return R3_PI_X0 + PI_L - xp, R3_PI_Y0 + PI_W - yp


def l12_geo():
    pz = R3_PI_Z + PI5_PCB_T                      # Oberkante Platine
    fb = pz + PI5_SOC_H + FAN_LUFT_SOC            # Lüfter unten
    ft = fb + FAN_H
    cx, cy = pi2w(*FAN_C_PI)
    posts = [pi2w(*h) for h in PI5_KUEHL_LOECHER]
    zt = R3_IN[3] + 1.0                           # Kanal innen bis 1 mm über den Einlass
    return dict(pz=pz, pb=R3_PI_Z, fb=fb, ft=ft, pl0=ft, pl1=ft + LH12_T, cx=cx, cy=cy, posts=posts,
                zt_in=zt, zt=zt + LK12_W, boden0=ft + LH12_T + 0.5, boden1=ft + LH12_T + 0.5 + LK12_W,
                y_wand=R3_LY - LK12_WAND_LUFT)


def _klipsstift(x, y, z_oben, d, rast_d, rast_z, rast_h, spitze, schlitz, schlitz_oben, winkel=0.0):
    """Stift nach unten: Schaft Ø d von z_oben bis zur Rastnase (Fangkante bei rast_z, oben waagrecht), Nase rast_h hoch,
    dann Spitze (Kegel). Schlitz von der Spitze bis schlitz_oben (federt beim Einstecken)."""
    z_n1 = rast_z - rast_h
    z_tip = z_n1 - spitze
    body = U(cyl_z(x, y, rast_z - 0.01, z_oben, d, fn=32),
             cyl_z(x, y, z_n1, rast_z, rast_d, fn=32),
             T([x, y, z_tip], Cyl(spitze + 0.01, r1=d / 2 - 0.35, r2=rast_d / 2, fn=32)))
    sl = T([x, y, 0], R([0, 0, winkel], box(-rast_d, rast_d, -schlitz / 2, schlitz / 2, z_tip - 1, schlitz_oben)))
    return body, sl


def _arm(p, q, b, z0, z1):
    """gerader Arm Breite b von p nach q (x, y), z0..z1"""
    dx, dy = q[0] - p[0], q[1] - p[1]
    L = math.hypot(dx, dy)
    return T([p[0], p[1], 0], R([0, 0, math.degrees(math.atan2(dy, dx))], box(0, L, -b / 2, b / 2, z0, z1)))


def part_luefterhalter_r12():
    """20 Lüfterhalter (Gehäuse-Koordinaten): Platte über dem Lüfter, 4 Klipsstifte durch den Lüfter, 2 Säulen mit
    Klipsfüssen in die Kühler-Löcher des Pi 5."""
    g = l12_geo()
    cx, cy, pl0, pl1 = g["cx"], g["cy"], g["pl0"], g["pl1"]
    plate = T([cx, cy, pl0], RBox(LH12_PL, LH12_PL, LH12_T, 3.0))
    add, cut = [plate], [cyl_z(cx, cy, pl0 - 1, pl1 + 1, LH12_OEFF)]
    for (px, py) in g["posts"]:
        add.append(_arm((cx, cy), (px, py), LH12_ARM_B, pl0, pl1))
        add.append(cyl_z(px, py, g["pz"] + LH12_FUSS_H, pl1, LH12_POST_D, fn=40))
        add.append(cyl_z(px, py, g["pz"], g["pz"] + LH12_FUSS_H + 0.01, LH12_FUSS_D, fn=40))
        b, s = _klipsstift(px, py, g["pz"] + 0.01, KF_D, KF_RAST_D, g["pb"] - 0.05, KF_RAST_H, KF_SPITZE, KF_SCHLITZ,
                           g["pz"] + 1.0, winkel=math.degrees(math.atan2(cy - py, cx - px)) + 90.0)
        add.append(b); cut.append(s)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = cx + sx * FAN_LOCH / 2, cy + sy * FAN_LOCH / 2
            b, s = _klipsstift(x, y, pl0 + 0.01, STIFT_D, STIFT_RAST_D, g["fb"] - 0.15, STIFT_RAST_H, STIFT_SPITZE, STIFT_SCHLITZ,
                               g["fb"] + 4.5, winkel=45.0 * sx * sy)
            add.append(b); cut.append(s)
    body = U(*add)
    # Öffnung nur in der Platte (die Arme führen bis in die Mitte und werden dort mit ausgeschnitten)
    return D(body, *cut)


def _l12_arm_kerben(g, dz0, dz1, extra=0.5):
    return [_arm((g["cx"], g["cy"]), p, LH12_ARM_B + 2 * extra, dz0, dz1) for p in g["posts"]]


def part_luftkanal_r12():
    """21 Luftkanal (Gehäuse-Koordinaten): Haube über der Platte (Schürze rastet unter der Platte ein) + Kanal zur Mündung an
    der rechten Wand vor dem Einlass R3_IN. Unten offen über der Ansaugseite, Boden nur im Kanal."""
    g = l12_geo()
    cx, cy = g["cx"], g["cy"]
    hi = LH12_PL / 2 + LK12_SPIEL                 # Schürze innen (halbe Breite)
    ho = hi + LK12_W
    z_s0 = g["pl0"] - 1.5                         # Schürze reicht 1,5 unter die Platte (über den Lüfterrand)
    mx0, mx1 = LK12_MUND_X
    hood = box(cx - ho, cx + ho, cy - ho, cy + ho, z_s0, g["zt"])
    chan = box(mx0, mx1, cy, g["y_wand"], g["boden0"], g["zt"])
    cut = [box(cx - hi, cx + hi, cy - hi, cy + hi, z_s0 - 1, g["zt_in"]),
           box(mx0 + LK12_W, mx1 - LK12_W, cy - hi + 6.0, g["y_wand"] + 1, g["boden1"], g["zt_in"])]
    cut += _l12_arm_kerben(g, z_s0 - 1, g["pl1"] + 0.3)
    body = D(U(hood, chan), *cut)
    nasen = []                                    # Rastnasen an den Seiten ±x (Arme gehen über die Ecken weg)
    for sx in (-1, 1):
        x0 = cx + sx * hi
        nasen.append(box(*sorted([x0, x0 - sx * LK12_RAST]), cy - 6.0, cy + 6.0, g["pl0"] - 1.0, g["pl0"] - 0.2))
    return U(body, *nasen)


def luefter_dummies_r12():
    """Lüfter 30 × 30 × 7,5 (hängt am Halter) + Stecker an FAN – nur zum Ansehen / für die Prüfung"""
    g = l12_geo()
    cx, cy = g["cx"], g["cy"]
    fan = D(T([cx, cy, g["fb"]], RBox(FAN_W, FAN_W, FAN_H, 1.5)), cyl_z(cx, cy, g["fb"] + 0.8, g["ft"] + 1, 28.0),
            *[cyl_z(cx + sx * FAN_LOCH / 2, cy + sy * FAN_LOCH / 2, g["fb"] - 1, g["ft"] + 1, FAN_LOCH_D) for sx in (-1, 1) for sy in (-1, 1)])
    fan = U(fan, cyl_z(cx, cy, g["fb"] + 0.8, g["ft"] - 0.3, 13.0),
            *[_arm((cx, cy), (cx + 14.0 * math.cos(math.radians(a)), cy + 14.0 * math.sin(math.radians(a))), 2.0, g["fb"], g["fb"] + 0.8)
              for a in (45, 135, 225, 315)])
    x0, x1, y0, y1, h = PI5_OBEN["fan_hdr"]
    (ax, ay), (bx, by) = pi2w(x0, y0), pi2w(x1, y1)
    plug = box(min(ax, bx), max(ax, bx), min(ay, by), max(ay, by), g["pz"], g["pz"] + 6.0)
    return {"fan": fan, "fanplug": plug}


def pi_huellen_r12():
    """Hüllen der Bauteile auf dem Pi 5 nach der Zeichnung (für die Prüfung der Lüfterteile)"""
    pz = R3_PI_Z + PI5_PCB_T
    out = {}
    for k, (x0, x1, y0, y1, h) in PI5_OBEN.items():
        (ax, ay), (bx, by) = pi2w(x0, y0), pi2w(x1, y1)
        out[k] = box(min(ax, bx), max(ax, bx), min(ay, by), max(ay, by), pz, pz + h)
    return out


def festigkeit_r7(n_sturz=300.0):
    """Runde 7: Halter zwischen zwei Lagern (innen Rohr 10 × 1 / 61800, aussen Stift Ø5 / 685 in der Stütze).
    Fall «steif»: Stütze trägt ihren Anteil voll; Fall «Stütze federt»: nur die Hälfte der Entlastung (vorsichtig)."""
    it = mass_items_r3()
    hg = [(n, g, c) for n, g, c, r in it if n.startswith(("Lampe", "Kühl", "Status", "Lampenhalter"))]
    m = sum(g for n, g, c in hg) / 1000.0
    cy = sum(g * c[1] for n, g, c in hg) / (m * 1000.0)
    yb = -(pt.A1 + pt.ARM_T / 2)
    ys0, ys1 = _sup_y(); yo = (ys0 + ys1) / 2
    S = abs(yo - yb); a = abs(cy - yb)
    f_out = a / S                                              # Anteil aussen (Halter starr, zwei Lager)
    e_hub = abs((LH_Y0 + LH_PL_Y1 - LH_PL_T) / 2 - yb)         # Mitte Nabe -> Mitte Lager innen
    W_t = math.pi * (TUBE_OD ** 4 - TUBE_ID ** 4) / (32 * TUBE_OD)
    W_pin = math.pi * PIN_D ** 3 / 32
    L_hub = abs(LH_PL_Y1 - LH_PL_T - LH_Y0)
    span = 7.7
    bar_w, bar_t = SUP_BAR_W, SUP_T
    W_bar = bar_t * bar_w ** 2 / 6                             # Wange, Biegung in ihrer Ebene
    lever_bar = abs((SUP_BEAM[0] + SUP_BEAM[1]) / 2)           # waagrechter Abstand Lagerauge -> Balken
    W_beam = (SUP_BEAM[1] - SUP_BEAM[0]) * (SUP_BEAM[3] - SUP_BEAM[2]) ** 2 / 6
    lever_beam = abs(yo - (-(pt.A1 + pt.ARM_T)))
    rows = []
    for fall, n in (("Eigengewicht (1 g)", 1.0), ("Stoss 5 g", 5.0), ("Sturz ~%d g (ANNAHME)" % n_sturz, n_sturz)):
        F = m * 9.81 * n
        for modus, k in (("Stütze steif", 1.0), ("Stütze federt (50 %)", 0.5)):
            R_out = F * f_out * k
            M_t = max(F * a - R_out * S, 0.0) if k < 1 else F * (1 - f_out) * e_hub   # Moment im Rohr am inneren Lager
            sig_t = M_t / W_t
            p_hub = 6 * M_t / (TUBE_OD * L_hub ** 2)
            R_in = F - R_out + 1.5 * M_t / span
            sig_pin = R_out * (SUP_LUFT + 3.0 + BRG2[2] / 2) / W_pin
            sig_bar = R_out * lever_bar / W_bar
            sig_beam = R_out * lever_beam / W_beam
            rows.append(dict(fall=fall, modus=modus, F=F, R_out=R_out, R_in=R_in, M_t=M_t,
                             sf_rohr=WERKSTOFFE["Edelstahl 1.4301"] / max(sig_t, 1e-9),
                             sf_nabe=WERKSTOFFE["PETG gedruckt"] / max(p_hub, 1e-9),
                             sf_stift=WERKSTOFFE["Edelstahl 1.4301"] / max(sig_pin, 1e-9),
                             sf_wange=WERKSTOFFE["PETG gedruckt"] / max(sig_bar, 1e-9),
                             sf_balken=WERKSTOFFE["PETG gedruckt"] / max(sig_beam, 1e-9),
                             sf_lager_in=LAGER_C0["61800-2RS (10×19×5)"] / R_in, sf_lager_aus=LAGER_C0_685 / max(R_out, 1e-9)))
    return dict(m=m, a=a, S=S, f_out=f_out, e_hub=e_hub, rows=rows)


def lampen_temperatur(t_umg=35.0):
    """Grobe Gehäuse-(Stern-)Temperatur einer Lampe bei Dauerbetrieb, ohne und mit Kühlkörper."""
    q = LAMP_P_EL * LAMP_HEAT_FRAC
    a_disc = math.pi * 0.010 ** 2 + math.pi * 0.020 * 0.002          # Rückseite + Rand der Alu-Scheibe Ø20 × 2 (m²)
    h = 10.0 + 1.0                                                     # W/m²K: freie Konvektion + Strahlung blankes Alu
    r_disc = 1.0 / (h * a_disc)
    r_pad = 0.0005 / (3.0 * math.pi * 0.010 ** 2)                      # Wärmeleitpad 0,5 mm, 3 W/mK
    r_hs = HS_RTH * 1.5                                                # 50 % Zuschlag: halb verdeckt im Halter, waagrecht
    return dict(q=q, r_disc=r_disc, t_disc=t_umg + q * r_disc, r_hs=r_hs + r_pad + 0.5,
                t_hs=t_umg + q * (r_hs + r_pad + 0.5), t_hs_nenn=t_umg + q * (HS_RTH + r_pad + 0.5))




def r3_outer_shell():
    return T([(R3_OUT_X0 + R3_OUT_X1) / 2, R3_LY / 2, 0], RRBox(R3_OUT_W, R3_OUT_D, R3_LIDTOP, R_EDGE))


def r3_cavity():
    return T([R3_LX / 2, R3_LY / 2, ZF], RRBox(R3_LX, R3_LY, R3_TOPZ - ZF, R_EDGE - R3_WALL))


def part_tub_r3():
    body = I(r3_outer_shell(), box(-20, R3_LX + 20, -20, R3_LY + 20, -1, R3_SPLIT))
    body = D(body, r3_cavity())
    add = []
    for cx, cy in R3_LID_SCREWS:
        add.append(cyl_z(cx, cy, R3_SPLIT - 10, R3_SPLIT, 8))
        add.append(T([cx, cy, R3_SPLIT - 14], Cyl(4.01, r1=0.01, r2=4.0)))
    if V6_RUNDE >= 8:   # Dichtfalz innen an der Wand, 1,8 dick (Runde 3–7: 1,2 dick und 0,8 von der Wand weg, nur an den Domen gehalten)
        rin = R_EDGE - R3_WALL
        def _ring(w, z0, z1):
            return D(I(r3_cavity(), box(-5, R3_LX + 5, -5, R3_LY + 5, z0, z1)),
                     T([R3_LX / 2, R3_LY / 2, ZF - 1], RRBox(R3_LX - 2 * w, R3_LY - 2 * w, R3_TOPZ - ZF + 2, rin - w)))
        # darunter 3 Stufen à 0,6 × 0,6 (≈ 45°): druckt ohne Stützen
        lip = U(_ring(1.8, R3_SPLIT - 3.0, R3_SPLIT + 2.0), _ring(1.2, R3_SPLIT - 3.6, R3_SPLIT - 2.9), _ring(0.6, R3_SPLIT - 4.2, R3_SPLIT - 3.5))
    else:
        lip = D(box(0.8, R3_LX - 0.8, 0.8, R3_LY - 0.8, R3_SPLIT - 1, R3_SPLIT + 2.5), box(2.0, R3_LX - 2.0, 2.0, R3_LY - 2.0, R3_SPLIT - 2, R3_SPLIT + 3))
    add.append(D(lip, *[cyl_z(cx, cy, R3_SPLIT - 3, R3_SPLIT + 4, 8.5) for cx, cy in R3_LID_SCREWS]))
    sx, sy = R3_SPK
    add.append(D(cyl_z(sx, sy, ZF - 0.5, ZF + 4, SPK_D + 3.8), cyl_z(sx, sy, ZF, ZF + 5, SPK_D + 0.6)))
    add.append(cyl_z(*R3_TRIPOD, ZF - 0.5, ZF + 6, 18))
    for x in (R3_X12_X0 + 8, R3_X12_X0 + 85 - 10):            # Auflage-Rippen X1206 (in y)
        add.append(box(x, x + 2, R3_X12_Y0 + 2, R3_X12_Y0 + X12_L - 2, ZF - 0.5, ZF + X12_FOOT))
    dx0, dx1, dy = R3_DS
    add.append(box(dx0 - 2, dx1 + 2, dy - DS_W / 2 - 2, dy + DS_W / 2 + 2, ZF - 0.5, DS_DEPTH + 2))
    py, pz = R3_PIR
    add.append(bracket(-0.5, 8.0, py - 8.5, py + 8.5, pz - 17, pz + 8.5, "x", 0.0))
    iy, iz = R3_IRW
    add.append(D(cyl_x(iy, iz, -0.5, 7.0, IRW_D + 6.0), cyl_x(iy, iz, -1, 8, 19.2)))
    # Regendächer seitlich (Einlass rechts, Auslass links)
    x0, x1, z0, z1 = R3_IN
    yo = R3_LY + R3_WALL
    add.append(bracket(x0 - 4, x1 + 4, yo - 0.5, yo + 6, z1 + 1, z1 + 6, "y", yo))
    x0, x1, z0, z1 = R3_OUT
    add.append(bracket(x0 - 4, x1 + 4, -R3_WALL - 6, -R3_WALL + 0.5, z1 + 1, z1 + 6, "-y", -R3_WALL))
    body = U(body, *add)
    cut = [cyl_z(cx, cy, R3_SPLIT - 9, R3_SPLIT + 1, 2.6) for cx, cy in R3_LID_SCREWS]
    for ddx in np.arange(-15, 16, 5):
        for ddy in np.arange(-15, 16, 5):
            if ddx * ddx + ddy * ddy < 17 ** 2:
                cut.append(cyl_z(sx + ddx, sy + ddy, -1, ZF + 1, 3))
    tx, ty = R3_TRIPOD
    cut.append(cyl_z(tx, ty, -1, ZF + 7, 6.8))
    cut.append(cyl_z(tx, ty, ZF + 0.2, ZF + 7, 11.3 / math.cos(math.pi / 6), fn=6))
    for fx, fy in R3_FEET:
        cut.append(cyl_z(fx, fy, -1, ZF - 0.6, 5.3))
    cut.append(box(dx0, dx1, dy - DS_W / 2, dy + DS_W / 2, -1, DS_DEPTH))
    cut.append(cyl_z(dx1 - 4, dy, DS_DEPTH - 1, DS_DEPTH + 3, 4.5))
    cut.append(cyl_x(py, pz, -R3_WALL - 1, 9, PIR_D))
    my, mz = R3_MIC
    for ddy, ddz in ((0, 0), (-3, 0), (3, 0), (0, 3), (0, -3)):
        cut.append(cyl_x(my + ddy, mz + ddz, -R3_WALL - 1, 1, 1.8))
    funnel = R([0, -90, 0], Cyl(R3_WALL + 3.0, r1=4.5, r2=4.5 + (R3_WALL + 3.0) * 1.6))
    cut.append(T([1.0, R3_WC[0], R3_WC[1]], R([0, WC_TILT, 0], funnel)))
    cut.append(cyl_x(iy, iz, -R3_WALL - 1, 7.5, IRW_D))
    x0, x1, z0, z1 = R3_IN
    for x in np.arange(x0, x1, (x1 - x0) / 7):
        cut.append(T([x + 1.4, R3_LY + R3_WALL / 2, z0], RBox(2.8, R3_WALL + 2, z1 - z0, 1.2)))
    x0, x1, z0, z1 = R3_OUT
    for x in np.arange(x0, x1, (x1 - x0) / 7):
        cut.append(T([x + 1.4, -R3_WALL / 2, z0], RBox(2.8, R3_WALL + 2, z1 - z0, 1.2)))
    # Rückwand: KEINE Öffnung (Besitzer bohrt selbst)
    return D(body, *cut)


def _port_local():
    """Kragen + Schnitt der Kabeldurchführung (lokal wie Runde 2, lange Seite in y) -> wird um 90° gedreht."""
    collar = T([0, 0, -0.1], RBox(PORT_OL, PORT_OW, PORT_H + 0.1, PORT_R + PORT_RIM))
    cut = [T([0, 0, -LID_T - 1], RBox(PORT_L, PORT_W, LID_T + PORT_H + 2, PORT_R))]
    cut += [cyl_z(ix, iy, PORT_H - 6.0, PORT_H + 1, 4.0) for ix, iy in PORT_INS]
    return collar, cut


def r3_port(n):
    return T([R3_PORT_C[0], R3_PORT_C[1], R3_LIDTOP], R([0, 0, R3_PORT_ROT], n))


def part_lid_r3():
    body = I(r3_outer_shell(), box(-20, R3_LX + 20, -20, R3_LY + 20, R3_SPLIT, R3_LIDTOP + 1))
    body = D(body, box(0.8 + TOL, R3_LX - 0.8 - TOL, 0.8 + TOL, R3_LY - 0.8 - TOL, R3_SPLIT - 1, R3_SPLIT + 2.5 + TOL), r3_cavity())
    ring = D(cyl_z(R3_AX, R3_AY, R3_LIDTOP - 0.1, R3_RING_TOP, 2 * pt.RING_RO), cyl_z(R3_AX, R3_AY, R3_LIDTOP - 1, R3_RING_TOP + 1, 2 * pt.RING_RI))
    collar, pcut = _port_local()
    body = U(body, ring, r3_port(collar), *[cyl_z(x, y, R3_SPLIT + 0.3, R3_TOPZ, 8) for x, y in R3_LID_SCREWS])
    cut = [T([R3_AX, R3_AY, R3_RING_TOP + pt.GROOVE_OFF], Torus(pt.BB_RING_R, pt.GROOVE_R))] + [r3_port(c) for c in pcut]
    for x, y in R3_LID_SCREWS:
        cut.append(cyl_z(x, y, R3_SPLIT - 1, R3_LIDTOP + 1, 3.4))
        cut.append(cyl_z(x, y, R3_LIDTOP - 1.8, R3_LIDTOP + 1, 6.5))
    cut.append(box(R3_AX - (pt.SV_L - pt.SV_SHAFT_OFF) - 0.4, R3_AX + pt.SV_SHAFT_OFF + 0.4,
                   R3_AY - pt.SV_W / 2 - 0.4, R3_AY + pt.SV_W / 2 + 0.4, R3_TOPZ - 3, R3_LIDTOP + 1))
    bc = R3_AX - (pt.SV_L / 2 - pt.SV_SHAFT_OFF)
    for ddx in (-pt.SV_HOLE_DL / 2, pt.SV_HOLE_DL / 2):
        cut.append(cyl_z(bc + ddx, R3_AY, R3_TOPZ - 3, R3_LIDTOP + 1, pt.SV_HOLE_D))
    return D(body, *cut)


R3_FOTO = ("usba", "pwrin", "xh", "pi_ports", "gpio", "cooler", "csi", "x12parts")   # Lage aus dem Foto geschätzt


def free_frame(t=0.8):
    """Rahmen (12 Kanten) des freien Raums hinter der Rückwand – nur zum Zeigen."""
    x0, x1, y0, y1, z0, z1 = R3_FREE
    e = []
    for y in (y0, y1):
        for z in (z0, z1):
            e.append(box(x0, x1, y - t / 2, y + t / 2, z - t / 2, z + t / 2))
    for x in (x0, x1):
        for z in (z0, z1):
            e.append(box(x - t / 2, x + t / 2, y0, y1, z - t / 2, z + t / 2))
        for y in (y0, y1):
            e.append(box(x - t / 2, x + t / 2, y - t / 2, y + t / 2, z0, z1))
    return U(*e)


def internals_r3():
    d = {}
    x0, y0 = R3_X12_X0, R3_X12_Y0
    # 4 × 21700 unter der Platine, parallel zur 85-mm-Kante (ANNAHME), nebeneinander in y
    cy0 = y0 + (X12_L - 4 * 22.0) / 2 + 11.0
    d["cells"] = U(*[cyl_x(cy0 + i * 22.0, R3_X12_Z0 + 1.0 + CELL_D / 2, x0 + 42.5 - CELL_L / 2, x0 + 42.5 + CELL_L / 2, CELL_D) for i in range(4)])
    d["x1206"] = U(box(x0, x0 + 85, y0, y0 + X12_L, R3_X12_TOP - 1.6, R3_X12_TOP), box(x0 + 2, x0 + 83, y0 + 2, y0 + X12_L - 2, R3_X12_Z0, R3_X12_Z0 + 1.5))
    t = R3_X12_TOP
    # FOTO: Teile auf der linken (Pi-freien) Hälfte; Masse ab vorne (x) / ab links (y)
    d["usba"] = U(box(x0 + 2, x0 + 16, y0 - 2.3, y0 + 12, t, t + 7), box(x0 + 27, x0 + 42, y0 - 2.3, y0 + 12, t, t + 7))
    d["pwrin"] = box(x0 - 1.0, x0 + 12, y0 + 21, y0 + 34, t, t + 11)
    d["xh"] = U(box(x0 + 12, x0 + 17, y0 + 35, y0 + 44, t, t + 6),                                   # XH-Eingang
                *[box(x0 + 50, x0 + 57, y0 + a, y0 + a + 9, t, t + 6) for a in (7, 18.5, 30)],          # 5V Out, 5V Out, PSW
                box(x0 + 48, x0 + 55, y0 + 42, y0 + 47, t, t + 5),                                       # Jumper ALON / AON
                box(x0 + 75, x0 + 82, y0 + 27, y0 + 36, t, t + 6))                                       # PSW (Taster) unten
    d["x12parts"] = box(x0 + 23, x0 + 35, y0 + 33, y0 + 44, t, t + 6)                                    # Spule 2R2
    px, py, pz = R3_PI_X0, R3_PI_Y0, R3_PI_Z
    d["pi"] = box(px, px + PI_L, py, py + PI_W, pz, pz + 1.6)
    pt_ = pz + 1.6
    d["pi_ports"] = U(box(px - 6.0, px + 15, py + 0.4, py + 16, pt_, pt_ + 16),                          # USB 2 (FOTO)
                      box(px - 6.0, px + 15, py + 19, py + 36, pt_, pt_ + 16),                            # USB 3
                      box(px - 6.0, px + 19, py + 38, py + 58, pt_, pt_ + 13.5))                          # Ethernet
    d["gpio"] = U(box(px + 25, px + 83, py + 1, py + 6, pt_, pt_ + 8.5),                                 # Stiftleiste (FOTO)
                  box(px + 25, px + 83, py + 1, py + 6, pt_ + 8.5, pt_ + 20))                             # Dupont-Stecker + Kabel
    d["cooler"] = box(px + 46, px + 84, py + 9, py + 48, pt_, R3_COOL_TOP)                               # FOTO (Lüfter hinten)
    if V6_RUNDE >= 12:                       # Runde 12: kein Active Cooler, sondern Lüfter 30 × 30 im Halter 20 + Luftkanal 21
        ld = luefter_dummies_r12()
        d["cooler"] = ld["fan"]
        d["fanplug"] = ld["fanplug"]
        d["fanholder"] = part_luefterhalter_r12()
        d["duct"] = part_luftkanal_r12()
    d["csi"] = U(box(px + 24, px + 34, py + 52, py + PI_W, pt_, pt_ + 3),                                 # CAM/DISP 0 / 1 (FOTO)
                 box(px + 22, px + 36, py + PI_W, R3_LY - 1.0, pt_, pt_ + 0.6),                         # Flachkabel nach rechts …
                 box(px + 22, px + 36, R3_LY - 2.0, R3_LY - 1.4, pt_, R3_TOPZ - 2))                       # … an der Wand hoch
    sx, sy = R3_SPK
    d["speaker"] = U(cyl_z(sx, sy, ZF, ZF + 3, SPK_D), cyl_z(sx, sy, ZF + 3, ZF + 27, 30))
    d["hub"] = box(10, 30, R3_PI_Y0 + 4, R3_PI_Y0 + 52, pz + 2, pz + 16)                                 # USB-Soundkarte / Mikrofon an Winkeladaptern
    d["pam"] = box(8, 28, 30, 48, 34, 40)
    d["pca"] = box(38, 100.5, 16, 41.4, 64, 65.6)                                                        # PCA9685 flach über der linken Hälfte
    d["wcam"] = T([1.0, R3_WC[0], R3_WC[1]], R([0, WC_TILT, 0], U(box(0, 1.0, -12.5, 12.5, -14.5, 9.5), cyl_x(0, 0, -5, 0, 8.0))))
    d["irled"] = cyl_x(R3_IRW[0], R3_IRW[1], -0.5, 14.0, 18.8)
    d["pir"] = U(box(8, 26, R3_PIR[0] - 5, R3_PIR[0] + 5, R3_PIR[1] - 5, R3_PIR[1] + 5), cyl_x(R3_PIR[0], R3_PIR[1], -1, 8, 9.8))
    d["mic"] = box(1, 11, R3_MIC[0] - 7.5, R3_MIC[0] + 7.5, R3_MIC[1] - 6, R3_MIC[1] + 6)
    dx0, dx1, dy = R3_DS
    d["probe"] = cyl_x(dy, DS_DEPTH / 2 + 0.5, dx0 + 3, dx1 - 6, 6.0)
    d["cage"] = T([dx0 - DS_X0, dy - DS_Y, 0], part_ds_cage())
    sb = R3_TOPZ - pt.TAB_TOP_TO_BOTTOM
    bc = R3_AX - (pt.SV_L / 2 - pt.SV_SHAFT_OFF)
    d["servo1"] = U(box(R3_AX - (pt.SV_L - pt.SV_SHAFT_OFF), R3_AX + pt.SV_SHAFT_OFF, R3_AY - 6.2, R3_AY + 6.2, sb, sb + pt.SV_BODY_H),
                    box(bc - 16.25, bc + 16.25, R3_AY - 6.2, R3_AY + 6.2, R3_TOPZ - 2.5, R3_TOPZ))
    d["feet"] = U(*[T([fx, fy, -6.0], v5.part_feet()) for fx, fy in R3_FEET])
    d["free"] = free_frame()
    return d


def world_tilt_r3(p, tilt, pan=180.0):
    p = np.asarray(p, float)
    p = csg.rotm([0, tilt, 0]) @ p + tilt_o()
    return csg.rotm([0, 0, pan]) @ p + np.array([R3_AX, R3_AY, R3_PAN_Z0])


def placed_r3(tilt=0.0, pan=180.0, intern=True):
    def pan_frame(n):
        return T([R3_AX, R3_AY, R3_PAN_Z0], R([0, 0, pan], n))

    def tilt_frame(n):
        return pan_frame(T(list(tilt_o()), R([0, tilt, 0], n)))
    cam3, th = dummies_head_r3()
    P = {"tub": part_tub_r3(), "lid": part_lid_r3(),
         "gasket": r3_port(T([0, 0, PORT_H], part_gasket())),
         "turntable": pan_frame(turntable_part()),
         "yoke": pan_frame(yoke_part()), "arm2": pan_frame(arm2_part()),
         "head": tilt_frame(part_head_r3()), "side": tilt_frame(part_sidecover_r2()),
         "holder": tilt_frame(part_lamp_holder()),
         "servo2": tilt_frame(pt.dummy_tilt_servo()), "horn2": pan_frame(pt.dummy_tilt_horn()), "horn1": pan_frame(pt.dummy_pan_horn()),
         "cam3": tilt_frame(cam3), "therm": tilt_frame(th),
         "balls": T([R3_AX, R3_AY, R3_RING_TOP + pt.GROOVE_OFF - (pt.GROOVE_R - pt.BB_D / 2)], Torus(pt.BB_RING_R, pt.BB_D / 2))}
    for k, n in lamp_holder_dummies().items():
        P[k] = tilt_frame(n)
    if V6_RUNDE == 7:
        P["support"] = pan_frame(part_support_r7())
    if V6_RUNDE >= 7:
        sd = support_dummies()
        P["pin"] = tilt_frame(sd["pin"])
        P["bearing2"] = pan_frame(T(list(tilt_o()), sd["bearing2"]))
    # Kabeldurchführung: Variante B «Kammklemme» (Entscheid des Besitzers 01.12.2026)
    P.update({"half_a": r3_port(T([0, 0, PORT_H], part_closure_b(-1))), "half_b": r3_port(T([0, 0, PORT_H], part_closure_b(+1))),
              "tpu": r3_port(T([0, 0, PORT_H], closure_b_tpu())), "cables": r3_port(T([0, 0, PORT_H], closure_b_cables()))})
    d = internals_r3()
    if intern:
        P.update(d)
    else:
        P.update({k: d[k] for k in ("feet", "wcam", "irled", "cage")})
    return P


def mass_items_r3():
    cam3, th = dummies_head_r3()
    items = []
    for nm, node in (("Kopf 66 × 64", part_head_r3()), ("Seitendeckel", part_sidecover_r2()), ("Lampenhalter", part_lamp_holder())):
        v, c, r2 = vol_props(node)
        items.append((nm, v * RHO_PETG, c, r2))
    for nm, g, node in (("Camera Module 3", G_CAM3, cam3), ("Thermal-90", G_THERM, th), ("MG90S (Körper)", G_SERVO, pt.dummy_tilt_servo())):
        c = _centre(node); items.append((nm, g, c, c[0] ** 2 + c[2] ** 2 + 60.0))
    items.append(("Schrauben, Einsätze", G_SCREWS, np.array([4.0, 0.0, 0.0]), 400.0))
    items.append(("Kabel im Kopf", G_CABLE, np.array([-6.0, 0.0, -22.0]), 520.0))
    if V6_RUNDE >= 10:                                   # Runde 10: Alu-Klotz statt Becher + Kühlkörper
        g = kl_geo()
        items = [it for it in items if it[0] != "Lampenhalter"]
        for nm, node, rho in (("Lampenhalter Schacht", part_schacht_r10(), RHO_PETG), ("Lampenhalter Deckel", part_schacht_deckel_r10(), RHO_PETG),
                              ("Kühl-Klotz Alu", part_klotz_r10(), RHO_ALU)):
            v, c, r2 = vol_props(node)
            items.append((nm, v * rho, c, r2))
        x_l = g["xl0"] + LINSE_H / 2
        for nm, zs in (("weiss", g["zs_w"]), ("IR", g["zs_ir"])):
            c = np.array([x_l - 4.0, g["ky"], zs])
            items.append(("Lampe " + nm + " (Stern + Linse)", G_STERN + G_LINSE, c, c[0] ** 2 + c[2] ** 2 + 30.0))
        lx, ly = g["led"]
        items.append(("Status-LED + Diffusor", G_LED, np.array([lx, ly, g["zt"] + 3.0]), lx ** 2 + (g["zt"] + 3.0) ** 2))
        items.append(("Rohr 10 × 1 + Stift Ø5", G_TUBE, np.array([0.0, -40.0, 0.0]), 12.0))
        items.append(("Schrauben Halter (2 × M3, 3 × M2)", 1.5, np.array([g["xr"] + 2.0, g["ky"], 0.0]), g["xr"] ** 2 + 300.0))
        if R11:                                          # 4 × M3 × 6 ISO 7380 + Kunststoff-Scheiben vorne, 2 Pads
            items.append(("Sternschrauben 4 × M3 + Scheiben, Pads", 2.0, np.array([g["kx1"] + 2.5, g["ky"], 0.0]), (g["kx1"] + 2.5) ** 2 + 300.0))
        return items
    for s in (1, -1):
        c = lamp_center_r2(s); items.append(("Lampe " + ("weiss" if s > 0 else "IR"), G_LAMP, c, c[0] ** 2 + c[2] ** 2))
    items.append(("Status-LED", G_LED, np.array([LH_XC - 1.5, LH_Y, LH_TOP]), (LH_XC - 1.5) ** 2 + LH_TOP ** 2))
    items.append(("Rohr 8 × 1", G_TUBE, np.array([0.0, -38.0, 0.0]), 12.0))
    if V6_RUNDE >= 5:
        for s_ in (1, -1):
            c = lamp_center_r2(s_) - np.array([CUP_LEN / 2 + HS_GAP + HS_L / 2, 0, 0])
            items.append(("Kühlkörper " + ("weiss" if s_ > 0 else "IR"), G_HS, c, c[0] ** 2 + c[2] ** 2))
    return items


def masse_r3():
    items = mass_items_r3()
    m, c, J, M0, Mmax = moment_table(items)
    for n2, g, cc, _ in items:
        print(f"  {n2:22s} {g:6.1f} g   x {cc[0]:6.1f}  y {cc[1]:6.1f}  z {cc[2]:6.1f}")
    print(f"  SUMME {m:.1f} g, Schwerpunkt x {c[0]:+.2f} z {c[2]:+.2f} mm; Haltemoment max {Mmax * 1000:.2f} mNm; Trägheit {J * 1e6:.1f} kg·mm²")
    mh = sum(g for n, g, _, _ in items if n.startswith(("Lampe", "Status", "Lampenhalter")))
    print("  Vorschlag: Halter verschieben um dx %+.1f dz %+.1f" % (-c[0] * m / mh, -c[2] * m / mh))
    return m, c, J, M0, Mmax


# ======================= RUNDE 4: KABELSCHLAUFE KLEMME ↔ GABEL ===============
LOOP_D = 7.0                             # ANNAHME Kabelbündel Ø7 (Flachkabel Kamera + 4–6 Litzen), in Spiralband


def r4_hook(pan):
    """Kabelhaken am Rand des Drehtellers (dreht mit), Welt-Koordinaten, z = Mitte Drehteller-Rand."""
    a, r = math.radians(R4_LOOP_HOOK[0]), R4_LOOP_HOOK[1]
    p = csg.rotm([0, 0, pan]) @ np.array([r * math.cos(a), r * math.sin(a), 0.0])
    return np.array([R3_AX + p[0], R3_AY + p[1], R3_PAN_Z0 - pt.TT_T / 2])


def r4_entry():
    """Eintritt in die Kammklemme (Kerben liegen auf der Mittellinie der Klemme), 8 mm über der Platte."""
    zt = R3_LIDTOP + PORT_H + GASKET_T + PLATE_T
    return np.array([R3_PORT_C[0], R3_PORT_C[1] - 10.0, zt + 8.0]), zt


LOOP_R = 58.0                            # Schlaufe bleibt ausserhalb r 58 um die Pan-Achse (Gabelboden bis r 51, Drehteller r 34)


def _loop_base(pan):
    H = r4_hook(pan)
    E, zt = r4_entry()
    zl = R3_LIDTOP + LOOP_D / 2 + 0.5                          # Bündel liegt auf dem Deckel
    G2 = np.array([R3_PORT_C[0] - PLATE_L / 2 - 6.0, E[1], zl])  # vor der Tropfkante der Klemme
    a0 = math.atan2(H[1] - R3_AY, H[0] - R3_AX)                # Winkel des Hakens
    a1 = math.atan2(G2[1] - R3_AY, G2[0] - R3_AX)
    da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi          # kürzerer Weg um die Achse (immer über hinten)
    k = max(2, int(abs(da) / math.radians(5)) + 1)
    arc = np.array([[R3_AX + LOOP_R * math.cos(a0 + da * i / k), R3_AY + LOOP_R * math.sin(a0 + da * i / k), zl] for i in range(k + 1)])
    return H, arc, G2, E


def loop_length_r4():
    """Länge Haken -> Klemme: längster Weg über den Pan-Bereich + 10 % (auf 5 mm gerundet)."""
    ls = []
    for p in np.arange(180 - PAN_LIMIT_R4, 180 + PAN_LIMIT_R4 + 1, 5):
        H, arc, G2, E = _loop_base(p)
        ls.append(np.linalg.norm(arc[0] - H) + np.linalg.norm(np.diff(arc, axis=0), axis=1).sum() + np.linalg.norm(G2 - arc[-1])
                  + np.linalg.norm(E - G2) + 15.0)
    return 5.0 * math.ceil(max(ls) * 1.10 / 5.0), min(ls), max(ls)


def loop_points_r4(pan, L=None, n=50):
    """Lage der Schlaufe (vereinfacht): Haken -> auf den Deckel -> um den Drehteller (r 48, nur über hinten) -> gerade zur
    Klemme; die überschüssige Länge liegt als seitlicher Bogen auf diesem geraden Stück (Seite: auf dem Deckel, weiter weg
    von der Achse) -> vor der Klemme hoch in die Kerben."""
    if L is None:
        L = loop_length_r4()[0]
    H, arc, G2, E = _loop_base(pan)
    G1 = arc[-1]
    rest = L - 15.0 - np.linalg.norm(arc[0] - H) - np.linalg.norm(np.diff(arc, axis=0), axis=1).sum() - np.linalg.norm(E - G2)
    base = G2 - G1; bl = np.linalg.norm(base[:2])
    t = np.linspace(0, 1, n)
    best = None
    for sg in (1.0, -1.0):
        nrm = sg * np.array([-base[1], base[0], 0.0]) / bl
        amp = 0.0
        for _ in range(80):
            P = G1[None, :] + t[:, None] * base[None, :] + (amp * np.sin(np.pi * t))[:, None] * nrm[None, :]
            cur = np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
            if cur >= rest - 0.5:
                break
            amp += max(0.5, (rest - cur) / 2.5)
        on_lid = bool(P[:, 0].min() > 3 and P[:, 0].max() < R3_LX - 3 and P[:, 1].min() > 3 and P[:, 1].max() < R3_LY - 3)
        dmin = float(np.hypot(P[:, 0] - R3_AX, P[:, 1] - R3_AY).min())
        key = (on_lid, dmin)
        if best is None or key > best[0]:
            best = (key, P, amp)
    P, amp = best[1], best[2]
    return np.vstack([H, arc[:-1], P, E]), amp


def _surf(node, step=1.0):
    """Punkte nahe der Oberfläche (für Abstände mit KD-Baum; die SDF der Bibliothek ist nicht überall ein echter Abstand)."""
    lo, hi = node.bbox()
    g = np.stack(np.meshgrid(*[np.arange(lo[i], hi[i], step) for i in range(3)], indexing="ij"), -1).reshape(-1, 3)
    d = node.sdf(g)
    if V6_RUNDE >= 8:        # nur Punkte IM Material: Differenzen (D) liefern aussen dicht an Schnitten falsche «Oberflächen»
        return g[(d < 0.0) & (d > -1.1)]
    return g[(d < 0.2) & (d > -0.9)]


def kabel_pruefung_r4(step_pan=10, step_tilt=10, tilt_lim=TILT_LIMIT_R4, pan_lim=PAN_LIMIT_R4):
    """Kleinster Abstand (mm) bewegte Teile ↔ Kammklemme, ↔ stehende Kabel über der Klemme, ↔ Schlaufe (Bündel Ø7).
    Abstände über Oberflächenpunkte (1-mm-Raster, Genauigkeit ca. ± 0,7 mm)."""
    from scipy.spatial import cKDTree
    L, lmin, lmax = loop_length_r4()
    clamp = _surf(U(r3_port(T([0, 0, PORT_H], part_closure_b(-1))), r3_port(T([0, 0, PORT_H], part_closure_b(+1)))))
    cab = _surf(r3_port(T([0, 0, PORT_H], closure_b_cables())))
    tilt_nodes = {"Kopf": U(part_head_r3(), part_sidecover_r2()), "Halter": U(part_lamp_holder(), *lamp_holder_dummies().values())}
    pan_nodes = {"Gabel": U(yoke_part(), arm2_part()), "Drehteller": turntable_part()}
    if V6_RUNDE == 7:
        pan_nodes["Stütze"] = part_support_r7()
    TP = {k: _surf(n, 1.2) for k, n in tilt_nodes.items()}
    PP = {k: _surf(n, 1.2) for k, n in pan_nodes.items()}
    worst = {}
    for p in np.arange(180 - pan_lim, 180 + pan_lim + 0.1, step_pan):
        Q, amp = loop_points_r4(p, L)
        seg = np.vstack([np.linspace(Q[i], Q[i + 1], max(2, int(np.linalg.norm(Q[i + 1] - Q[i]) / 1.0))) for i in range(len(Q) - 1)])
        seg = seg[np.linalg.norm(seg - Q[0], axis=1) > 12.0]      # am Haken befestigt
        Rz = csg.rotm([0, 0, p]); off = np.array([R3_AX, R3_AY, R3_PAN_Z0])
        for t in np.arange(-tilt_lim, tilt_lim + 0.1, step_tilt):
            Ry = csg.rotm([0, t, 0])
            pts = {k: (Rz @ ((Ry @ v.T).T + tilt_o()).T).T + off for k, v in TP.items()}
            pts.update({k: (Rz @ v.T).T + off for k, v in PP.items()})
            for k, v in pts.items():
                tr = cKDTree(v)
                for nm, F, rad in (("Klemme", clamp, 0.0), ("stehende Kabel", cab, 0.0), ("Schlaufe", seg, LOOP_D / 2)):
                    if nm == "Schlaufe" and k == "Drehteller":
                        pass
                    d = float(tr.query(F, k=1)[0].min()) - rad
                    key = (nm, k)
                    if d < worst.get(key, (99,))[0]:
                        worst[key] = (round(d, 1), int(p - 180), int(t))
    return dict(L=L, lmin=round(lmin), lmax=round(lmax), worst=dict(sorted(worst.items(), key=lambda r: r[1][0])))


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
def bilder_r1(sel=()):
    """Bilder der Runde 1 (Lampenbrücke auf dem Kopf, USB-C PD, Kabelkamin)."""
    placed = lambda t, p: globals()["placed"](t, p, runde=1)   # noqa: E731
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


def bilder_r2(sel=()):
    """Bilder der Runde 2 (Ziel: V6_OUT, Standard out_v6_r2)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import concept_render as cr
    out = os.environ.get("V6_OUT", "out_v6_r2")
    os.makedirs(out, exist_ok=True)
    cr.COL.update({"holder": (0.95, 0.55, 0.15), "servo2": (0.15, 0.25, 0.6), "horn1": (0.9, 0.9, 0.9), "horn2": (0.9, 0.9, 0.9),
                   "feet": (0.2, 0.2, 0.2), "probe": (0.75, 0.75, 0.78), "cage": (0.95, 0.75, 0.1), "wcam": (0.1, 0.55, 0.2),
                   "irled": (0.75, 0.1, 0.1), "diff": (0.97, 0.97, 0.92), "duct": (0.95, 0.35, 0.1), "cells": (0.25, 0.55, 0.95),
                   "x1206": (0.1, 0.1, 0.12), "keys": (0.1, 0.1, 0.1), "tube": (0.78, 0.78, 0.8), "bearing": (0.6, 0.6, 0.65),
                   "gasket": (0.12, 0.12, 0.12), "closure": (0.95, 0.55, 0.15), "grommet": (0.08, 0.08, 0.08), "tpu": (0.2, 0.2, 0.22),
                   "dcjack": (0.55, 0.55, 0.58), "dccap": (0.1, 0.1, 0.1), "fuse": (0.85, 0.2, 0.2), "cables": (0.15, 0.15, 0.15),
                   "half_a": (0.95, 0.55, 0.15), "half_b": (0.98, 0.7, 0.35), "blind": (0.95, 0.55, 0.15)})
    AUSSEN = ("tub", "lid", "gasket", "closure", "grommet", "tpu", "turntable", "yoke", "arm2", "head", "side", "holder", "diff",
              "lens_w", "lens_ir", "tube", "bearing", "feet", "dcjack", "dccap", "wcam", "irled", "keys")
    W, H = 900, 680
    MW = "ENTWURF v6 Runde 2 – grob, Gewichte geschätzt, nicht druckbar"

    def head_txt(fig, title):
        fig.text(0.01, 0.985, title, fontsize=11, weight="bold", va="top")
        fig.text(0.99, 0.985, MW, fontsize=8, color="#b00", ha="right", va="top")

    def lab(ax, proj, labels, fs=8):
        for txt, p, dx, dy in labels:
            u, v = proj(p)
            ax.annotate(txt, (u, v), (u + dx, v + dy), fontsize=fs, color="k",
                        arrowprops=dict(arrowstyle="-", color="0.3", lw=0.7),
                        bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="0.6", lw=0.5))

    def fig_one(name, img, proj, title, labels=(), notes=()):
        fig = plt.figure(figsize=(W / 100, H / 100 + 0.9), dpi=100)
        ax = fig.add_axes([0, 0.9 / (H / 100 + 0.9), 1, H / (H + 90)])
        ax.imshow(img); ax.set_axis_off()
        lab(ax, proj, labels)
        head_txt(fig, title)
        for i, n in enumerate(notes):
            fig.text(0.01, 0.075 - i * 0.025, n, fontsize=8, va="top")
        fig.savefig(f"{out}/{name}.png"); plt.close(fig)
        print(name, flush=True)

    wt = lambda p, tilt, pan=180.0: world_tilt(p, tilt, pan)    # noqa: E731
    if not sel or "1" in sel:
        tilt, pan = -10, 160
        P = placed_r2(tilt, pan, intern=False)
        img, proj = cr.render({k: P[k] for k in AUSSEN if k in P}, [-1.7, 0.75, 0.6], W=W, H=H)
        fig_one("r2_1_schraeg_vorne", img, proj, "1 · schräg vorne (Runde 2)",
                labels=[("Status-LED ganz oben", wt((LH_XC - 1.5, LH_Y, LH_TOP + 6), tilt, pan), -40, -70),
                        ("weiss", wt((LH_XC + CUP_LEN / 2, LH_Y, LH_ZW), tilt, pan), -140, -40),
                        ("IR", wt((LH_XC + CUP_LEN / 2, LH_Y, LH_ZI), tilt, pan), -140, 20),
                        ("Lampenhalter an der Kippachse (Arm-2-Seite)", wt((LH_XR, LH_Y - 8, LH_ZI - 10), tilt, pan), 30, 90),
                        ("Weitwinkel", (-WALL, WC_Y, WC_Z), -110, 40)],
                notes=["Aussen %.0f × %.0f × %.0f mm (Unterteil + Deckel). Kopf: Kameras neu auf Achsenhöhe (Bild 6), Halter kippt mit, Kabel durch die Achse." % (OUT_W, OUT_D, LIDTOP),
                       "Breite über Kopf + Halter %.0f mm (Runde 1: 71, v5: 127 mit den Lampen an beiden Armen)." % (ARM2_OUT - (LH_Y - CUP_OD / 2))])
    if not sel or "2" in sel:
        fig = plt.figure(figsize=(15, 7.2), dpi=100)
        r1 = moment_table(mass_items(1)); r0 = moment_table(mass_items(0)); r2 = moment_table(mass_items(2))
        keys = ("yoke", "arm2", "head", "side", "holder", "diff", "lens_w", "lens_ir", "cam3", "therm", "tube", "bearing", "turntable")
        for i, tilt in enumerate((0.0, -40.0)):
            P = placed_r2(tilt, 180, intern=False)
            img, proj = cr.render({k: P[k] for k in keys}, [0.0, 1.0, 0.0], W=560, H=560, zoom=0.85)
            ax = fig.add_axes([i * 0.34, 0.2, 0.34, 0.72]); ax.imshow(img); ax.set_axis_off()
            L = 170.0
            for nm, side, col in (("weiss", +1, "#e0a000"), ("IR", -1, "#c00000")):
                c, d, pitch, yaw = lamp_dir_r2(side)
                a = wt(c + d * (CUP_LEN / 2), tilt); b = a + world_dir(d, tilt) * L
                (u0, v0), (u1, v1) = proj(a), proj(b)
                ax.plot([u0, u1], [v0, v1], color=col, lw=1.8, ls="--", label=f"Lichtachse {nm}")
            a = wt(np.array(CAM_AXIS_R2) + [1.5, 0, 0], tilt); b = a + world_dir([1, 0, 0], tilt) * L
            (u0, v0), (u1, v1) = proj(a), proj(b)
            ax.plot([u0, u1], [v0, v1], color="#0060d0", lw=2.0, label="Kameraachse")
            u, v = proj(wt((0, LH_Y - 20, 0), tilt))
            ax.plot([u], [v], "+", color="k", ms=22, mew=2.0)
            ax.plot([u], [v], "o", mfc="none", color="k", ms=12, mew=1.5, label="Kippachse")
            for nm, rr, col, mk in (("Schwerpunkt Runde 2", r2, "#00a050", "o"), ("Schwerpunkt Kopf allein (v5)", r0, "#7030a0", "s"),
                                    ("Schwerpunkt Runde 1", r1, "#d00000", "^")):
                cc = rr[1]
                u, v = proj(wt((cc[0], LH_Y - 20, cc[2]), tilt))
                ax.plot([u], [v], mk, color=col, ms=9, mec="k", mew=0.8, label=nm)
            ax.set_title(f"von der Halter-Seite, Neigung {tilt:+.0f}°" + (" (nach oben)" if tilt < 0 else ""), fontsize=10)
            ax.set_xlim(0, img.shape[1]); ax.set_ylim(img.shape[0], 0)
            if i == 0:
                ax.legend(loc="upper left", fontsize=7.5, framealpha=0.9)
        P = placed_r2(0.0, 180, intern=False)
        img, proj = cr.render({k: P[k] for k in keys}, [-1.0, 0.0, 0.0], W=560, H=560, zoom=0.85)
        ax = fig.add_axes([0.66, 0.2, 0.34, 0.72]); ax.imshow(img); ax.set_axis_off()
        for nm, side, col in (("weiss", +1, "#e0a000"), ("IR", -1, "#c00000")):
            u, v = proj(wt(lamp_center_r2(side) + [CUP_LEN / 2, 0, 0], 0.0))
            ax.plot([u], [v], "x", color=col, ms=12, mew=2.5)
            ax.annotate(nm, (u, v), (u + 70, v - 30 * side), fontsize=9, color=col, arrowprops=dict(arrowstyle="-", color=col, lw=0.8))
        u, v = proj(wt(np.array(CAM_AXIS_R2) + [8, 0, 0], 0.0))
        ax.plot([u], [v], "o", mfc="none", color="#0060d0", ms=12, mew=2.5)
        y_in, y_out = wt((0, ARM2_OUT + 5, -40), 0.0), wt((0, LH_Y - CUP_OD / 2, -40), 0.0)
        (ua, va), (ub, vb) = proj(wt((20, pt.A1 + pt.ARM_T, -38), 0.0)), proj(wt((20, LH_Y - CUP_OD / 2, -38), 0.0))
        ax.annotate("", (ua, va), (ub, vb), arrowprops=dict(arrowstyle="<->", color="k", lw=1))
        ax.text((ua + ub) / 2, va + 18, "%.0f mm" % (ARM2_OUT - (LH_Y - CUP_OD / 2)), ha="center", fontsize=9)
        ax.set_title("von vorne: Lichtachsen (×), Kamera (o)", fontsize=10)
        ax.set_xlim(0, img.shape[1]); ax.set_ylim(img.shape[0], 0)
        head_txt(fig, "2 · Kopf seitlich: Kippachse, Schwerpunkt, Lichtachsen (Runde 2)")
        c, d, pw, yw = lamp_dir_r2(+1); c2, d2, pi_, yi = lamp_dir_r2(-1)
        lines = [
            "Schwerpunkt Kopf + Halter + Lampen (Gewichte geschätzt): Runde 2 x %+.1f / z %+.1f mm, Runde 1 x %+.1f / z %+.1f mm, Kopf allein (v5) x %+.1f / z %+.1f mm." % (r2[1][0], r2[1][2], r1[1][0], r1[1][2], r0[1][0], r0[1][2]),
            "Haltemoment am Kipp-Servo (Gewicht, max. über ±%.0f°): Runde 2 %.1f mNm, Runde 1 %.1f mNm, v5 %.1f mNm; MG90S hält ca. %.0f mNm (4,8 V)." % (TILT_RANGE, r2[4] * 1e3, r1[4] * 1e3, r0[4] * 1e3, MG90S_STALL[0] * 1e3),
            "Bei ±30 %% Fehler in den Gewichten bleibt Runde 2 unter ca. 2,3 mNm. Trägheit: Runde 2 %.0f, Runde 1 %.0f kg·mm² (Anfahren entsprechend leichter)." % (r2[2] * 1e6, r1[2] * 1e6),
            "Lichtachsen auf die Kameraachse in %.0f m: weiss %.2f° / %.2f°, IR %.2f° / %.2f° (nach unten / seitlich). Becher %.0f mm neben der Kamera." % (AIM_DIST / 1000, pw, yw, pi_, yi, abs(LH_Y - CAM_AXIS_R2[1])),
            "Kabel von Lampen und LED laufen durch das Rohr der Kippachse in den Kopf (nur Verdrehung, kein Biegen beim Kippen)."]
        for i, t in enumerate(lines):
            fig.text(0.01, 0.185 - i * 0.034, t, fontsize=9, va="top")
        fig.savefig(f"{out}/r2_2_Kopf_seitlich_Schwerpunkt.png"); plt.close(fig); print("2", flush=True)
    if not sel or "3" in sel:
        d = lamp_holder_dummies()
        parts = {"holder": part_lamp_holder(), "diff": d["diff"], "lens_w": d["lens_w"], "lens_ir": d["lens_ir"],
                 "tube": d["tube"], "bearing": T([0, -8.0, 0], d["bearing"])}
        fig = plt.figure(figsize=(14, 7.2), dpi=100)
        for i, (view, ttl) in enumerate((([1.0, -1.1, 0.55], "vorne aussen"), ([-1.0, 0.9, 0.4], "hinten innen (Nabe, Kabelkanal)"))):
            img, proj = cr.render(parts, view, W=640, H=600, zoom=0.95)
            ax = fig.add_axes([i * 0.5, 0.14, 0.5, 0.78]); ax.imshow(img); ax.set_axis_off(); ax.set_title(ttl, fontsize=10)
            if i == 0:
                lab(ax, proj, [("Status-LED + Diffusor v5.2 (ganz oben)", (LH_XC - 1.5, LH_Y, LH_TOP + 7), 40, -40),
                               ("weiss", (LH_XC + CUP_LEN / 2, LH_Y, LH_ZW + 4), 60, -10),
                               ("IR", (LH_XC + CUP_LEN / 2, LH_Y, LH_ZI), 60, 20),
                               ("Nabe Ø%.0f, Klemmschraube M3" % LH_HUB_D, (0, LH_Y0, LH_HUB_D / 2 - 2), 120, -90),
                               ("Rohr 8 × 1 (Kabel innen)", (0, -26.0, 4), 90, 40)], fs=9)
            else:
                lab(ax, proj, [("Kabelkanal hinter den Bechern", (LH_XR - 3, LH_Y + 6, (LH_ZW + LH_ZI) / 2), -150, -60),
                               ("Kugellager 688 (in Arm 2)", (0, -36.0, -8), 60, 70),
                               ("Bund am Innenring", (0, LH_Y0, -5.5), -170, 60)], fs=9)
        head_txt(fig, "3 · Lampenhalter: weiss + IR übereinander, Status-LED ganz oben, an der Kippachse")
        fig.text(0.01, 0.12, "Ein Teil (PETG, ca. %.0f g geschätzt), kippt mit dem Kopf. Becher wie Lampenhalter v5 (Modul Ø18,8 × 14), Abstand %.1f mm übereinander." % (vol_props(part_lamp_holder())[0] * RHO_PETG, LH_PITCH), fontsize=9, va="top")
        fig.text(0.01, 0.085, "Lage so gewählt, dass der Schwerpunkt von Kopf + Halter + Lampen auf der Kippachse liegt (Becher %.1f mm hinter, Mitte %.1f mm unter der Achse)." % (-LH_XC, -LH_DZ), fontsize=9, va="top")
        fig.text(0.01, 0.05, "Befestigung: Rohr im Seitendeckel eingeklebt, durch das Lager in Arm 2, Halter darauf geklemmt (+ Verdrehschutz). Stützen, Wände, Kabelkanal: nur skizziert.", fontsize=9, va="top")
        fig.savefig(f"{out}/r2_3_Lampenhalter_nah.png"); plt.close(fig); print("3", flush=True)
    if not sel or "4" in sel:
        tilt, pan = -10, 160
        P = placed_r2(tilt, pan, intern=False)
        xo = LX + WALL
        fig = plt.figure(figsize=(15, 7.2), dpi=100)
        img, proj = cr.render({k: P[k] for k in AUSSEN if k in P}, [1.25, 0.85, 0.5], W=640, H=600)
        ax = fig.add_axes([0, 0.12, 0.5, 0.8]); ax.imshow(img); ax.set_axis_off(); ax.set_title("schräg hinten", fontsize=10)
        lab(ax, proj, [("Hohlstecker-Buchse 5,5 / 2,1 + Kappe", (xo + 6, DC_Y, DC_Z), 60, 60),
                       ("Tastenfeld", (xo, KEY_Y0 + KEY_L / 2, KEY_Z0_R2 + KEY_H / 2), 50, 60),
                       ("Regendach %.0f mm tief" % ROOF_D2, (xo + ROOF_D2 / 2, AY - 30, SPLIT_Z - 3), 200, -40),
                       ("Kabeldurchführung, Variante A", (PORT_X, AY, LIDTOP + PORT_H + 4), -150, -120)])
        box_ = box(LX - 25, LX + 30, -5, LY + 10, 5, LIDTOP + 2)
        keys = ("tub", "dcjack", "dccap", "keys", "lid")
        img, proj = cr.render({k: I(P[k], box_) for k in keys}, [1.0, 0.55, 0.25], W=640, H=600, zoom=1.0)
        ax = fig.add_axes([0.5, 0.12, 0.5, 0.8]); ax.imshow(img); ax.set_axis_off(); ax.set_title("nah: Buchse unter dem Regendach", fontsize=10)
        lab(ax, proj, [("Tastenfeld (neu unter der Buchse)", (xo, KEY_Y0 + KEY_L / 2, KEY_Z0_R2 + 3), 30, 80),
                       ("Kappe (Gummi) am Halteband", (xo + 1.5 + DC_CAP_L, DC_Y, DC_Z), 60, 40),
                       ("Band unter dem Bund eingeklemmt", (xo + 1, DC_Y, DC_Z - DC_FLANGE_D / 2 - 4), 40, 90),
                       ("Loch Ø%.1f + Nase (Verdrehschutz)" % DC_D, (xo, DC_Y, DC_Z + DC_D / 2 + 0.5), 60, -110)], fs=9)
        head_txt(fig, "4 · Rückseite: Ladebuchse Hohlstecker 5,5 / 2,1 mm (statt USB-C PD)")
        fig.text(0.01, 0.1, "Einbaubuchse mit Mutter (ANNAHME Gewinde M12, Loch Ø12,2), innen Inline-Sicherung 5 A, dann Kabel mit Hohlstecker in den DC-Eingang des X1206 (9–18 V).", fontsize=9, va="top")
        fig.text(0.01, 0.065, "Kein PD-Trigger mehr. Mitte = Plus (üblich, prüfen). Kappe ab nur zum Laden; die Buchse sitzt unter dem Regendach, Öffnung nach hinten.", fontsize=9, va="top")
        fig.savefig(f"{out}/r2_4_Rueckseite_Buchse.png"); plt.close(fig); print("4", flush=True)
    if not sel or "5" in sel:
        fig = plt.figure(figsize=(16, 7.0), dpi=100)
        lid = part_lid_r2()
        crop = box(PORT_X - 40, PORT_X + 40, AY - 45, AY + 45, SPLIT_Z, LIDTOP + 40)
        lp = lambda n, dz=0.0: T([PORT_X, AY, LIDTOP + PORT_H + dz], n)    # noqa: E731
        cab_loose = U(*[cyl_z(PORT_X + u, AY + vv, TOPZ - 6, LIDTOP + 24, dd) for u, vv, dd in ((-6, -10, 4.0), (0, -4, 4.0), (6, -12, 6.0), (-4, 8, 4.0))],
                      box(PORT_X - 0.4, PORT_X + 0.4, AY + 4, AY + 18, TOPZ - 6, LIDTOP + 24))
        scenes = [
            ("Anfang: offen, lange Kabel", {"lid": I(lid, crop), "gasket": lp(part_gasket()), "cables": I(cab_loose, crop)}, 0),
            ("Variante A: Tüllenplatte (geschraubt)", {"lid": I(lid, crop), "gasket": lp(part_gasket()), "closure": lp(part_closure_a(), 8.0),
                                                     "grommet": lp(U(closure_a_dummies()["gland"], closure_a_dummies()["grommet"]), 8.0),
                                                     "tpu": lp(closure_a_dummies()["tpu"], 8.0)}, 1),
            ("Variante B: Kammklemme (2 Hälften)", {"lid": I(lid, crop), "gasket": lp(part_gasket()), "half_a": lp(T([-5, 0, 0], part_closure_b(-1)), 0.0),
                                                   "half_b": lp(T([5, 0, 0], part_closure_b(+1)), 0.0), "tpu": lp(closure_b_tpu(), 0.0),
                                                   "cables": lp(closure_b_cables())}, 2)]
        for i, (ttl, parts, kind) in enumerate(scenes):
            img, proj = cr.render(parts, [0.9, -0.75, 1.1], W=520, H=520, zoom=0.95)
            ax = fig.add_axes([i / 3, 0.2, 1 / 3, 0.72]); ax.imshow(img); ax.set_axis_off(); ax.set_title(ttl, fontsize=10)
            z0 = LIDTOP + PORT_H
            if kind == 0:
                lab(ax, proj, [("Öffnung %.0f × %.0f mm" % (PORT_L, PORT_W), (PORT_X + PORT_L / 2, AY, z0), 40, -100),
                               ("Kragen %.0f mm (Regen), 4 Einsätze M3" % PORT_H, (PORT_X - PORT_L / 2 - 4, AY - PORT_W / 2 - 3, z0 - 2), -60, 80),
                               ("Flachdichtung TPU", (PORT_X - PORT_L / 2 - 3, AY + PORT_W / 2, z0 + GASKET_T), -40, -90)], fs=8)
            elif kind == 1:
                lab(ax, proj, [("grosse Membrantülle (Bündel)", (PORT_X + GLAND_M16[0], AY + GLAND_M16[1], z0 + 13), 60, 70),
                               ("2 Gummitüllen", (PORT_X + GROMMETS[1][0], AY + GROMMETS[1][1], z0 + 13), 60, -60),
                               ("Flachkabel-Schlitz + TPU-Lippe", (PORT_X, AY + FPC_SLOT[1], z0 + 13), -40, -90)], fs=8)
            else:
                lab(ax, proj, [("Hälfte 1", (PORT_X - 14, AY - 20, z0 + 4), -60, 60), ("Hälfte 2", (PORT_X + 14, AY - 20, z0 + 4), 40, 70),
                               ("TPU-Streifen mit Kerben", (PORT_X, AY - PORT_W / 2 - 2, z0 + 4), -40, 100),
                               ("Flachkabel", (PORT_X, AY + 12, z0 + 20), 50, -60)], fs=8)
        head_txt(fig, "5 · Deckel: grosse Kabeldurchführung und 2 Verschluss-Varianten")
        notes = ["Am Anfang offen (lange Kabel, Stecker passen durch 26 × 44 mm). Später zu mit einem Zusatzteil auf dem Kragen, Flachdichtung TPU darunter, Tropfkante rundum.",
                 "A Tüllenplatte: 4 × M3, Löcher nach Bedarf (Blindplatte = ohne Löcher). Kabel müssen durch die Tüllen -> Stecker vorher ab oder Tüllen geschlitzt.",
                 "B Kammklemme: 2 Hälften à 2 × M3, TPU-Streifen mit Kerben dazwischen: Kabel MIT Steckern einlegen. Weniger dicht als A (Spalte an den Kerben).",
                 "Flach gehalten (höchstens ca. 12 mm über dem Deckel): der Lampenhalter schwenkt ca. 22 mm über dem Deckel vorbei (geprüft: Abstand ≥ 7,8 mm zu A)."]
        for i, t in enumerate(notes):
            fig.text(0.01, 0.17 - i * 0.037, t, fontsize=9, va="top")
        fig.savefig(f"{out}/r2_5_Deckel_Durchfuehrung.png"); plt.close(fig); print("5", flush=True)
    if not sel or "6" in sel:
        fig = plt.figure(figsize=(16, 7.4), dpi=100)
        keys = ("yoke", "arm2", "head", "side", "holder", "diff", "lens_w", "lens_ir", "cam3", "therm", "tube", "bearing", "turntable", "servo2")
        P = placed_r2(0.0, 0.0, intern=False)                    # pan 0: Kopf schaut nach +x (Welt = Kipp-Koordinaten + Versatz)
        tl = therm_lens_r2()
        lenses = (("Camera Module 3 NoIR", R2_CAM3_LENS, FOV_CAM3, "#0060d0"), ("Thermal-90", tl, FOV_THERM, "#c000c0"))
        wp = lambda p: world_tilt(p, 0.0, 0.0)                    # noqa: E731
        # a) von vorne
        img, proj = cr.render({k: P[k] for k in keys}, [1.0, 0.0, 0.0], W=520, H=520, zoom=0.95)
        ax = fig.add_axes([0.0, 0.2, 0.33, 0.72]); ax.imshow(img); ax.set_axis_off(); ax.set_title("von vorne", fontsize=10)
        for nm, (yy, zz), fov, col in lenses:
            u, v = proj(wp((pt.HX1 + 1, yy, zz)))
            ax.plot([u], [v], "o", mfc="none", color=col, ms=14, mew=2.5)
            ax.annotate(nm, (u, v), (u + (10 if col == "#0060d0" else -90), v - 110), fontsize=8.5, color=col, arrowprops=dict(arrowstyle="-", color=col, lw=0.8))
        (u0, v0), (u1, v1) = proj(wp((pt.HX1 + 1, -40, 0))), proj(wp((pt.HX1 + 1, 40, 0)))
        ax.plot([u0, u1], [v0, v1], color="k", lw=0.8, ls=":")
        u, v = proj(wp((pt.HX1 + 1, 30, 0))); ax.text(u + 4, v - 6, "Höhe Kippachse", fontsize=8)
        (ua, va), (ub, vb) = proj(wp((pt.HX1 + 1, tl[0], -20))), proj(wp((pt.HX1 + 1, R2_CAM3_LENS[0], -20)))
        ax.annotate("", (ua, va), (ub, vb), arrowprops=dict(arrowstyle="<->", color="k", lw=1))
        ax.text((ua + ub) / 2, va + 16, "%.1f mm" % (R2_CAM3_LENS[0] - tl[0]), ha="center", fontsize=9)
        # b) von oben (waagrechte Sichtkegel), c) von der Seite (senkrechte Sichtkegel)
        for i, (view, plane, ttl) in enumerate((([0.02, 0.0, 1.0], 0, "von oben: Sichtkegel waagrecht"),
                                                ([0.0, 1.0, 0.0], 1, "von der Seite (Arm 1): Sichtkegel senkrecht"))):
            img, proj = cr.render({k: P[k] for k in keys}, view, W=520, H=520, zoom=0.75)
            ax = fig.add_axes([0.335 + i * 0.333, 0.2, 0.33, 0.72]); ax.imshow(img); ax.set_axis_off(); ax.set_title(ttl, fontsize=10)
            L = 120.0
            for nm, (yy, zz), fov, col in lenses:
                o = wp((pt.HX1 + 0.6, yy, zz)); h = math.radians(fov[plane] / 2)
                for sgn in (-1, 1):
                    dvec = [math.cos(h), sgn * math.sin(h), 0.0] if plane == 0 else [math.cos(h), 0.0, sgn * math.sin(h)]
                    (u0, v0), (u1, v1) = proj(o), proj(o + np.array(dvec) * L)
                    ax.plot([u0, u1], [v0, v1], color=col, lw=1.5, ls="--")
                (u0, v0), (u1, v1) = proj(o), proj(o + np.array([L, 0, 0]))
                ax.plot([u0, u1], [v0, v1], color=col, lw=1.0)
            u, v = proj(wp((0, 40 if plane == 1 else 0, 0)))
            ax.plot([u], [v], "+", color="k", ms=20, mew=2); ax.plot([u], [v], "o", mfc="none", color="k", ms=11, mew=1.4)
            ax.set_xlim(0, img.shape[1]); ax.set_ylim(img.shape[0], 0)
        head_txt(fig, "6 · Kopfkameras neu: beide Linsen auf Höhe der Kippachse, nebeneinander, Achsen parallel")
        ax = fig.axes[0]; ax.set_xlim(0, 520); ax.set_ylim(520, 0)
        notes = ["Sichtkegel (gestrichelt): Kamera %g° × %g°, Wärmebild %g° × %g° (H × V, Hersteller); Achsen parallel. Runde 1 / v5: Kamera y −13,5 / z +13,5, Wärmebild y −18,6 / z −12,5 (26,5 mm). Neu: beide z 0, %.1f mm." % (*FOV_CAM3, *FOV_THERM, R2_CAM3_LENS[0] - tl[0]),
                 "Parallaxe in 2 m %.2f° (Wärmebild-Pixel ca. 1,1°), in 8 m %.2f°. Kamera-Platine liegt vor der Wärmebild-Platine, neben dem Linsenblock." % (math.degrees(math.atan((R2_CAM3_LENS[0] - tl[0]) / 2000)), math.degrees(math.atan((R2_CAM3_LENS[0] - tl[0]) / 8000))),
                 "Sicht geprüft (Strahlen, Kippen 0 / ±40° / −70°): Halter, LED, Lampen und Arme verdecken nichts; ab ca. 40° nach unten sieht man das eigene Gehäuse, bei 70° die Gabel (wie v5).",
                 "Kabel kurz: Kamera-Flachkabel unten aus der Platine, Wärmebild-Stecker MX1.25 rechts, beide zum Kabelschlitz hinten unten; Lampen + LED kommen durch das Rohr der Achse."]
        for i, t in enumerate(notes):
            fig.text(0.01, 0.17 - i * 0.037, t, fontsize=9, va="top")
        fig.savefig(f"{out}/r2_6_Kopfkameras_Sichtkegel.png"); plt.close(fig); print("6", flush=True)


def bilder_r3(sel=()):
    """Bilder der Runde 3 (Ziel: V6_OUT, Standard out_v6_r3)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle, FancyBboxPatch, Circle
    import concept_render as cr
    out = os.environ.get("V6_OUT", "out_v6_r3")
    os.makedirs(out, exist_ok=True)
    cr.COL.update({"holder": (0.95, 0.55, 0.15), "servo2": (0.15, 0.25, 0.6), "horn1": (0.9, 0.9, 0.9), "horn2": (0.9, 0.9, 0.9),
                   "feet": (0.2, 0.2, 0.2), "probe": (0.75, 0.75, 0.78), "cage": (0.95, 0.75, 0.1), "wcam": (0.1, 0.55, 0.2),
                   "irled": (0.75, 0.1, 0.1), "diff": (0.97, 0.97, 0.92), "cells": (0.25, 0.55, 0.95), "x1206": (0.12, 0.12, 0.14),
                   "tube": (0.78, 0.78, 0.8), "bearing": (0.6, 0.6, 0.65), "gasket": (0.12, 0.12, 0.12), "tpu": (0.2, 0.2, 0.22),
                   "half_a": (0.95, 0.55, 0.15), "half_b": (0.98, 0.7, 0.35), "cables": (0.15, 0.15, 0.15),
                   "usba": (0.8, 0.8, 0.82), "pwrin": (0.05, 0.05, 0.05), "xh": (0.95, 0.92, 0.8), "x12parts": (0.6, 0.6, 0.6),
                   "pi_ports": (0.82, 0.82, 0.85), "gpio": (0.1, 0.1, 0.1), "csi": (0.85, 0.5, 0.1), "free": (0.0, 0.75, 0.2),
                   "hub": (0.4, 0.4, 0.45), "pam": (0.85, 0.3, 0.6), "pca": (0.1, 0.3, 0.7)})
    AUSSEN = ("tub", "lid", "gasket", "half_a", "half_b", "tpu", "turntable", "yoke", "arm2", "head", "side", "holder", "diff",
              "lens_w", "lens_ir", "tube", "bearing", "feet", "wcam", "irled", "cage")
    W, H = 900, 680
    MW = "ENTWURF v6 Runde 3 – grob; (F) = Lage aus dem Foto geschätzt"
    wt = lambda p, tilt=0.0, pan=180.0: world_tilt_r3(p, tilt, pan)     # noqa: E731

    def head_txt(fig, title):
        fig.text(0.01, 0.985, title, fontsize=11, weight="bold", va="top")
        fig.text(0.99, 0.985, MW, fontsize=8, color="#b00", ha="right", va="top")

    def lab(ax, proj, labels, fs=8):
        for txt, p, dx, dy in labels:
            u, v = proj(p)
            ax.annotate(txt, (u, v), (u + dx, v + dy), fontsize=fs, color="k", arrowprops=dict(arrowstyle="-", color="0.3", lw=0.7),
                        bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="0.6", lw=0.5))

    def lim(ax, img):
        ax.set_xlim(0, img.shape[1]); ax.set_ylim(img.shape[0], 0)

    def notes(fig, lines, y0=0.075, dy=0.026, fs=8.5):
        for i, t in enumerate(lines):
            fig.text(0.01, y0 - i * dy, t, fontsize=fs, va="top")

    x0f, x1f, y0f, y1f, z0f, z1f = R3_FREE
    xr = R3_LX + R3_WALL_REAR
    if not sel or "1" in sel:
        P = placed_r3(-10, 180, intern=False)
        fig = plt.figure(figsize=(W / 100, H / 100 + 0.9), dpi=100)
        img, proj = cr.render({k: P[k] for k in AUSSEN if k in P}, [1.3, -1.0, 0.55], W=W, H=H)
        ax = fig.add_axes([0, 0.9 / (H / 100 + 0.9), 1, H / (H + 90)]); ax.imshow(img); ax.set_axis_off()
        cs = [(xr + 0.2, y0f, z0f), (xr + 0.2, y1f, z0f), (xr + 0.2, y1f, z1f), (xr + 0.2, y0f, z1f), (xr + 0.2, y0f, z0f)]
        uv = [proj(c) for c in cs]
        ax.plot([u for u, v in uv], [v for u, v in uv], color="#00a030", lw=2.2, ls="--")
        lim(ax, img)
        lab(ax, proj, [("Bohrfläche 60 × 40 mm, Wand %.0f mm eben;\ndahinter 30 mm frei (grüner Raum in Bild 2 / 3)" % R3_WALL_REAR, (xr, y0f + 5, z0f + 5), -330, 120),
                       ("Rückwand glatt, keine Löcher", (xr, R3_LY - 20, 30), 40, 80),
                       ("Kammklemme (Variante B)", (R3_PORT_C[0], R3_PORT_C[1], R3_LIDTOP + PORT_H + 4), 80, -60),
                       ("Auslass + Regendach (links)", ((R3_OUT[0] + R3_OUT[1]) / 2, -R3_WALL - 3, R3_OUT[3]), -200, -60)])
        head_txt(fig, "1 · Runde 3 schräg hinten: Rückseite glatt, Bohrfläche markiert")
        notes(fig, ["Aussen %.1f × %.1f × %.0f mm (Unterteil + Deckel, mit Füssen +6). Tastenfeld und Ladebuchse vorerst weg." % (R3_OUT_W, R3_OUT_D, R3_LIDTOP),
                    "Trennfuge bei z %.0f: die ganze Bohrfläche liegt im Unterteil." % R3_SPLIT])
        fig.savefig(f"{out}/r3_1_schraeg_hinten_Rueckwand.png"); plt.close(fig); print("1", flush=True)
    if not sel or "2" in sel:
        P = placed_r3(0, 180, intern=True)
        keys_top = ("tub", "cells", "x1206", "usba", "pwrin", "xh", "x12parts", "pi", "pi_ports", "gpio", "cooler", "csi", "speaker",
                    "wcam", "irled", "free", "probe", "cage")
        keys = keys_top + ("hub", "pam", "pca", "pir", "mic", "servo1")
        clip = box(-30, R3_LX + 30, -30, R3_LY + 30, -10, R3_SPLIT - 0.5)
        fig = plt.figure(figsize=(15, 8.4), dpi=100)
        img, proj = cr.render({k: I(P[k], clip) if k == "tub" else P[k] for k in keys_top}, [0.03, 0.0, 1.0], W=680, H=680, zoom=0.98)
        ax = fig.add_axes([0.0, 0.12, 0.5, 0.8]); ax.imshow(img); ax.set_axis_off(); lim(ax, img)
        ax.set_title("von oben, nur X1206 + Pi 5 + Lautsprecher (vorne = oben)", fontsize=10)
        t = R3_X12_TOP; px, py = R3_PI_X0, R3_PI_Y0
        lab(ax, proj, [("X1206 108 × 85", (R3_X12_X0 + 70, R3_X12_Y0 + 20, t), 30, 120),
                       ("Pi 5 rechte Hälfte (F)", (px + 40, py + 25, R3_PI_Z + 2), 60, 30),
                       ("2 × USB-A (F)", (R3_X12_X0 + 9, R3_X12_Y0, t + 7), 30, -40),
                       ("PWR IN (F)", (R3_X12_X0 + 3, R3_X12_Y0 + 27, t + 11), 40, -60),
                       ("5V Out ×2, PSW, Jumper (F)", (R3_X12_X0 + 53, R3_X12_Y0 + 20, t + 6), 60, 20),
                       ("USB / Ethernet nach vorne (F)", (px - 3, py + 30, R3_PI_Z + 16), 30, -70),
                       ("Active Cooler (F)", (px + 65, py + 28, R3_COOL_TOP), -40, 90),
                       ("CAM/DISP + Flachkabel (F)", (px + 29, R3_LY - 4, R3_PI_Z + 3), -150, 60),
                       ("Lautsprecher", (R3_SPK[0], R3_SPK[1] + 10, 30), -40, 60),
                       ("frei 30 × 60 × 40", ((x0f + x1f) / 2, (y0f + y1f) / 2, z1f), 60, -30)], fs=7.5)
        img, proj = cr.render({k: I(P[k], clip) if k == "tub" else P[k] for k in keys}, [1.1, -0.9, 0.8], W=680, H=680, zoom=0.98)
        ax = fig.add_axes([0.5, 0.12, 0.5, 0.8]); ax.imshow(img); ax.set_axis_off(); lim(ax, img)
        ax.set_title("schräg hinten links, alles (Deckel ab)", fontsize=10)
        lab(ax, proj, [("freier Raum hinter der Rückwand\n30 tief × 60 breit × 40 hoch (z %.0f–%.0f)" % (z0f, z1f), (x1f, y0f + 10, z1f), 30, -120),
                       ("Stiftleiste + Dupont (F): 3 mm daneben", (px + 60, py + 3, R3_PI_Z + 20), -60, -110),
                       ("PCA9685 flach", (70, 28, 65.6), -160, -40), ("Pan-Servo", (R3_AX, R3_AY, R3_TOPZ - 10), 60, -150)], fs=8)
        head_txt(fig, "2 · Innenleben Runde 3: X1206 + Pi 5 wie auf dem Foto, freier Raum hinten")
        notes(fig, ["Lage Pi ↔ X1206, Buchsen, Stecker, Cooler, CAM/DISP aus dem Foto geschätzt (±2 mm, Massstab über die 108-mm-Kante). Höhe Akkuhalter 28 mm und Abstand X1206 ↔ Pi 10 mm: ANNAHME.",
                    "Vorne 44 mm: Lautsprecher (Boden), darüber USB-Stecker des Pi an Winkeladaptern und PWR IN, ganz oben die Sensoren der Stirnwand. Rechts 10 mm für das Kamera-Flachkabel."], y0=0.085)
        fig.savefig(f"{out}/r3_2_Innenleben_oben.png"); plt.close(fig); print("2", flush=True)
    if not sel or "3" in sel:
        P = placed_r3(0, 180, intern=True)
        fig = plt.figure(figsize=(15, 7.2), dpi=100)
        keys = ("tub", "lid", "cells", "x1206", "usba", "pwrin", "xh", "x12parts", "pi", "pi_ports", "gpio", "cooler", "csi", "speaker",
                "hub", "pam", "pca", "wcam", "irled", "pir", "mic", "servo1", "free", "probe", "cage", "feet", "turntable")
        for i, (ycut, ttl) in enumerate(((36.0, "Scheibe y %.0f–%.0f: linke X1206-Hälfte + freier Raum"), (95.0, "Scheibe y %.0f–%.0f: Pi 5 + Cooler"))):
            bx = box(-30, R3_LX + 30, ycut, ycut + 26.0, -30, 200)
            ttl = ttl % (ycut, ycut + 26.0)
            def _hit(n, lo2=np.array([-30, ycut, -30]), hi2=np.array([R3_LX + 30, ycut + 26.0, 200])):
                lo, hi = n.bbox(); return bool(np.all(np.asarray(lo) < hi2) and np.all(np.asarray(hi) > lo2))
            img, proj = cr.render({k: I(P[k], bx) for k in keys if _hit(P[k])}, [0.0, -1.0, 0.05], W=700, H=520, zoom=0.8)
            ax = fig.add_axes([i * 0.47, 0.2, 0.45, 0.72]); ax.imshow(img); ax.set_axis_off(); lim(ax, img); ax.set_title(ttl, fontsize=10)
            if i == 0:
                cs = [(x0f, ycut, z0f), (x1f, ycut, z0f), (x1f, ycut, z1f), (x0f, ycut, z1f), (x0f, ycut, z0f)]
                uv = [proj(c) for c in cs]
                ax.plot([u for u, v in uv], [v for u, v in uv], color="#00a030", lw=2.2, ls="--")
                u, v = proj(((x0f + x1f) / 2, ycut, (z0f + z1f) / 2)); ax.text(u, v, "frei\n30 × 40\n(60 breit)", ha="center", va="center", fontsize=8, color="#007020")
            zs = [("Akkus + X1206 oben z %.0f (ANNAHME)" % R3_X12_TOP, R3_X12_TOP), ("Pi z %.0f / Cooler oben %.0f" % (R3_PI_Z, R3_COOL_TOP), R3_COOL_TOP),
                  ("Trennfuge z %.0f" % R3_SPLIT, R3_SPLIT), ("Deckel oben z %.0f" % R3_LIDTOP, R3_LIDTOP)]
            for j, (txt, z) in enumerate(zs):
                u, v = proj((R3_LX + R3_WALL_REAR, ycut, z))
                ax.plot([u, u + 20], [v, v], color="0.3", lw=0.8); ax.text(u + 22, v, txt, fontsize=7.5, ha="left", va="center")
        head_txt(fig, "3 · Schnitte Runde 3: Höhen, freier Raum hinten (grün)")
        notes(fig, ["Der freie Raum liegt über der linken (Pi-freien) X1206-Hälfte: dort ist die Platine nur ca. 6 mm hoch bestückt (F). Darum ist das Gerät höher als Runde 2.",
                    "Ohne Höhe: freier Raum hinter dem X1206 -> Grundfläche %.0f × %.0f mm bei %.0f mm Höhe (nur gerechnet, Variante «flach», siehe ENTWURF.md)." % (R3_OUT_W + 30, R3_OUT_D, LIDTOP)], y0=0.15)
        fig.savefig(f"{out}/r3_3_Schnitte_Hoehen.png"); plt.close(fig); print("3", flush=True)
    if not sel or "4" in sel:
        fig = plt.figure(figsize=(15, 7.0), dpi=100)
        ax = fig.add_axes([0.03, 0.22, 0.6, 0.7]); ax.set_aspect("equal"); ax.set_axis_off()
        vs = [("v5.3 / 5.4", 183.0, 97.0, 71.5, "#999999"), ("Runde 2", OUT_W, OUT_D, LIDTOP, "#4a7fc1"),
              ("Runde 3", R3_OUT_W, R3_OUT_D, R3_LIDTOP, "#e07b18"), ("Runde 3 «flach» (gerechnet)", R3_OUT_W + 30, R3_OUT_D, LIDTOP, "#7a3fb0")]
        xo = 0
        for nm, w, d, h, col in vs:
            ax.add_patch(FancyBboxPatch((xo, 0), w, d, boxstyle="round,pad=0,rounding_size=6", fc=col, ec="k", alpha=0.35, lw=1.2))
            ax.text(xo + w / 2, d + 8, nm, ha="center", fontsize=10, weight="bold")
            ax.text(xo + w / 2, d / 2 - 25, "%.0f × %.0f\nHöhe %.0f\n(Verhältnis %.2f)" % (w, d, h, w / d), ha="center", va="center", fontsize=9,
                    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.8))
            xo += w + 20
        ax.add_patch(Rectangle((R3_X12_X0 + R3_WALL + 183 + 20 + OUT_W + 20, R3_X12_Y0 + R3_WALL), 85, 108, fc="none", ec="k", ls=":", lw=1.2))
        ax.text(183 + 20 + OUT_W + 20 + R3_X12_X0 + R3_WALL + 42.5, R3_X12_Y0 + R3_WALL + 100, "X1206 108 × 85 (gepunktet)", ha="center", fontsize=7)
        ax.set_xlim(-5, xo); ax.set_ylim(-10, 160)
        ax.set_title("Grundfläche von oben, gleicher Massstab (vorne = links)", fontsize=10)
        ax2 = fig.add_axes([0.66, 0.25, 0.32, 0.62]); ax2.set_axis_off()
        rows = [["", "v5.3/5.4", "Runde 2", "Runde 3"],
                ["Grundfläche", "183 × 97", "%.0f × %.0f" % (OUT_W, OUT_D), "%.1f × %.1f" % (R3_OUT_W, R3_OUT_D)],
                ["Höhe Unterteil + Deckel", "71,5", "%.0f" % LIDTOP, "%.0f" % R3_LIDTOP],
                ["Kippachse über Boden", "126", "123", "%.0f" % (R3_PAN_Z0 + pt.AXZ)],
                ["Kopf (B × H)", "58 × 58", "58 × 58", "%.0f × %.0f" % (R3_HW, R3_HH)],
                ["höchster Punkt", "ca. 155", "156", "%.0f" % (R3_PAN_Z0 + pt.AXZ + max(pt.HH / 2, LH_TOP + v52.DIFF_H))],
                ["Breite Kopf + Halter", "127", "102", "%.0f" % (ARM2_OUT - (LH_Y - CUP_OD / 2))],
                ["Volumen (Kasten)", "1,27 l", "%.2f l" % (OUT_W * OUT_D * LIDTOP / 1e6), "%.2f l" % (R3_OUT_W * R3_OUT_D * R3_LIDTOP / 1e6)]]
        tb = ax2.table(cellText=rows, loc="center", cellLoc="center", colWidths=[0.4, 0.2, 0.2, 0.2]); tb.auto_set_font_size(False); tb.set_fontsize(9); tb.scale(1, 1.6)
        head_txt(fig, "4 · Vergleich der Aussenmasse: v5.4 / Runde 2 / Runde 3")
        notes(fig, ["Runde 3 ist fast quadratisch (137,5 × 137), aber höher: der freie Raum für die Rückwand (30 × 60 × 40) liegt über der linken X1206-Hälfte.",
                    "Variante «flach» (nur gerechnet): freier Raum hinter dem X1206, Höhe wie Runde 2 -> 167,5 × 137, Verhältnis 1,22."], y0=0.14)
        fig.savefig(f"{out}/r3_4_Vergleich_Aussenmasse.png"); plt.close(fig); print("4", flush=True)
    if not sel or "5" in sel:
        fig = plt.figure(figsize=(16, 8.6), dpi=100)
        cols = {"Kamera-Platine": "#3b78c4", "Kamera-Stecker + Flachkabel-Bogen": "#9cc3f0", "Wärmebild-Platine": "#7a2f8f",
                "Wärmebild-Linsenblock": "#c070d0", "MX1.25-Stecker": "#f0d000", "MX1.25 Kabel (8 mm)": "#f7ea80"}
        for i, key in enumerate(("v5", "R2", "R3")):
            op = kopf_optionen()[key]; bx = kopf_boxen(op); res = kopf_pruefung(key, verbose=False)
            bad = [r for r in res if r[1] < 1.0]
            ax = fig.add_axes([i / 3 + 0.01, 0.36, 0.31, 0.56]); ax.set_aspect("equal")
            hw, hh = op["hw"], op["hh"]
            ax.add_patch(FancyBboxPatch((-hw / 2, -hh / 2), hw, hh, boxstyle="round,pad=0,rounding_size=7", fc="#eeeeee", ec="k", lw=1.5))
            wi, hi = hw / 2 - pt.SHELL_T, hh / 2 - pt.SHELL_T
            ax.add_patch(FancyBboxPatch((-wi, -hi), 2 * wi, 2 * hi, boxstyle="round,pad=0,rounding_size=4.5", fc="white", ec="0.4", lw=0.8))
            for k, q in bx.items():
                y0, y1, z0, z1 = q[:4]
                # Ansicht von vorne: y nach links (Blick auf den Kopf), darum -y
                ax.add_patch(Rectangle((-y1, z0), y1 - y0, z1 - z0, fc=cols.get(k, "#bbbbbb"), ec="k", lw=0.6, alpha=0.75 if "Platine" in k else 0.9))
            for k in bad:
                pass
            cy, cz = op["cam"]; ax.plot([-cy], [cz], "o", mfc="none", mec="#0050c0", ms=10, mew=2)
            ly, lz = op["tl"] + 7.4, op["tt"] - 10.5; ax.plot([-ly], [lz], "s", mfc="none", mec="#a000a0", ms=10, mew=2)
            ax.axhline(0, color="k", lw=0.6, ls=":")
            ax.set_xlim(-hw / 2 - 4, hw / 2 + 4); ax.set_ylim(-hh / 2 - 4, hh / 2 + 4); ax.set_xticks([]); ax.set_yticks([])
            ax.set_title(op["name"] + ("  ✔" if not bad else "  ✘"), fontsize=10, color="#007000" if not bad else "#b00000")
            txt = "\n".join("%+.2f mm  %s" % (g, n) for n, g in res[:5])
            fig.text(i / 3 + 0.01, 0.34, "knappste Stellen (Quader, von vorne + Tiefe):\n" + txt, fontsize=7.6, va="top", family="DejaVu Sans")
        head_txt(fig, "5 · Kopf geschnitten von vorne: passen Camera Module 3 und Thermal-90? (Platinen massstäblich)")
        notes(fig, ["Blau Kamera 25 × 24 (+ Stecker / Flachkabel-Bogen hellblau), violett Wärmebild 45 × 22 (Linsenblock hell), gelb MX1.25 + 8 mm Kabel; Kreise / Quadrate = Linsen; Punkte = Höhe Kippachse.",
                    "v5 / Runde 1: Flachkabel der Kamera hat keinen Platz (Bogen liegt in der Wärmebild-Platine). Runde 2: Kamera-Platine 0 mm vor dem MX1.25-Stecker, Dome überschneiden sich -> geht nicht.",
                    "Empfehlung Runde 3: übereinander, Linsen genau übereinander (30 mm), Kopf 66 × 64 (+8 / +6 mm). Nebeneinander in einer Ebene bräuchte der Kopf mind. %.0f mm Breite (+30)." % kopf_breite_nebeneinander()],
              y0=0.115, dy=0.03, fs=8.5)
        fig.savefig(f"{out}/r3_5_Kopf_Platinen_vorne.png"); plt.close(fig); print("5", flush=True)
    if not sel or "6" in sel:
        fig = plt.figure(figsize=(15, 7.4), dpi=100)
        P = placed_r3(0.0, 0.0, intern=False)
        keys = ("yoke", "arm2", "head", "side", "holder", "diff", "lens_w", "lens_ir", "cam3", "therm", "tube", "bearing", "turntable", "servo2")
        wp = lambda p: world_tilt_r3(p, 0.0, 0.0)     # noqa: E731
        bx = box(-200, 200, R3_LENS_Y + 3.0 + R3_AY, 400, -100, 400)          # Schnitt von oben bei y = Linse
        img, proj = cr.render({k: I(P[k], box(-200, 400, -200, 400, -100, R3_PAN_Z0 + pt.AXZ + R3_CAM_Z - 3)) for k in keys}, [0.02, 0.0, 1.0], W=600, H=600, zoom=0.9)
        ax = fig.add_axes([0.0, 0.2, 0.5, 0.72]); ax.imshow(img); ax.set_axis_off(); lim(ax, img)
        ax.set_title("von oben, geschnitten unter der Kamera: Wärmebild, Servo, Sichtkegel (waagrecht)", fontsize=10)
        for nm, z, fov, col in (("Kamera 66°", R3_CAM_Z, FOV_CAM3, "#0060d0"), ("Wärmebild 90°", R3_THERM_LENS_Z, FOV_THERM, "#c000c0")):
            o = wp((pt.HX1 + 0.6, R3_LENS_Y, z)); h = math.radians(fov[0] / 2)
            for sg in (-1, 1):
                (u0, v0), (u1, v1) = proj(o), proj(o + np.array([math.cos(h), sg * math.sin(h), 0]) * 120)
                ax.plot([u0, u1], [v0, v1], color=col, lw=1.4, ls="--")
        lab(ax, proj, [("Wärmebild-Platine", wp((pt.FB - 6, R3_LENS_Y + 15, R3_THERM_LENS_Z)), 120, -120), ("Tilt-Servo", wp((0, 19, 0)), 120, -60),
                       ("Halter + Lampen", wp((LH_XC, LH_Y, 0)), -60, -120)], fs=8)
        img, proj = cr.render({k: P[k] for k in keys}, [0.0, 1.0, 0.0], W=600, H=600, zoom=0.9)
        ax = fig.add_axes([0.5, 0.2, 0.5, 0.72]); ax.imshow(img); ax.set_axis_off(); lim(ax, img)
        ax.set_title("von der Seite (Arm 1): senkrechte Sichtkegel", fontsize=10)
        for nm, z, fov, col in (("Kamera", R3_CAM_Z, FOV_CAM3, "#0060d0"), ("Wärmebild", R3_THERM_LENS_Z, FOV_THERM, "#c000c0")):
            o = wp((pt.HX1 + 0.6, R3_LENS_Y, z)); h = math.radians(fov[1] / 2)
            for sg in (-1, 1):
                (u0, v0), (u1, v1) = proj(o), proj(o + np.array([math.cos(h), 0, sg * math.sin(h)]) * 120)
                ax.plot([u0, u1], [v0, v1], color=col, lw=1.4, ls="--")
        u, v = proj(wp((0, 45, 0))); ax.plot([u], [v], "+", color="k", ms=20, mew=2); ax.plot([u], [v], "o", mfc="none", color="k", ms=11, mew=1.4)
        head_txt(fig, "6 · Kopf Runde 3 (66 × 64): Kamera über Wärmebild, Linsen übereinander auf der Mitte der Kippachse")
        notes(fig, ["Linsen y %.1f, z %+.1f / %+.1f (Abstand 30 mm; Parallaxe 2 m 0,86°, 8 m 0,21°; Wärmebild-Pixel ca. 1,1°). Sicht geprüft (Neigung 0 / −40 / +30 / −70°): nichts verdeckt." % (R3_LENS_Y, R3_CAM_Z, R3_THERM_LENS_Z),
                    "Kippachse 43 statt 40 mm über dem Drehteller (sonst streift der höhere Kopf den Gabelboden). Lampen ILS Ø20 (scheinwerfer.md), 2 mm Luft zwischen den Bechern."], y0=0.15)
        fig.savefig(f"{out}/r3_6_Kopf_oben_seitlich.png"); plt.close(fig); print("6", flush=True)
    if not sel or "7" in sel:
        P = placed_r3(-10, 160, intern=False)
        fig = plt.figure(figsize=(W / 100, H / 100 + 0.9), dpi=100)
        img, proj = cr.render({k: P[k] for k in AUSSEN if k in P}, [-1.7, 0.75, 0.6], W=W, H=H)
        ax = fig.add_axes([0, 0.9 / (H / 100 + 0.9), 1, H / (H + 90)]); ax.imshow(img); ax.set_axis_off(); lim(ax, img)
        lab(ax, proj, [("Status-LED", wt((LH_XC - 1.5, LH_Y, LH_TOP + 6), -10, 160), -60, -60),
                       ("weiss (ILS Ø20 + Linse)", wt((LH_XC + CUP_LEN / 2, LH_Y, LH_ZW), -10, 160), -190, -30),
                       ("IR 850 nm (ILS Ø20)", wt((LH_XC + CUP_LEN / 2, LH_Y, LH_ZI), -10, 160), -190, 20),
                       ("Weitwinkel", (-R3_WALL, R3_WC[0], R3_WC[1]), 40, 90)])
        head_txt(fig, "7 · Runde 3 schräg vorne")
        notes(fig, ["Aussen %.1f × %.1f × %.0f mm, Kopf 66 × 64, Halter an der Kippachse (Schwerpunkt auf der Achse, Gewichte geschätzt)." % (R3_OUT_W, R3_OUT_D, R3_LIDTOP)])
        fig.savefig(f"{out}/r3_7_schraeg_vorne.png"); plt.close(fig); print("7", flush=True)


def huelle_r4(prange=PAN_LIMIT_R4, zmax=55.0):
    """Grösster Radius (um die Pan-Achse) der bewegten Teile je 2°-Sektor, bis zmax über dem Deckel, über Pan ±prange
    und Neigung ±70°. Rückgabe: Array mit 180 Werten (Sektor i = Winkel 2i..2i+2°, 0° = nach hinten +x, 90° = +y)."""
    def pts(node, step=1.5):
        lo, hi = node.bbox()
        g = np.stack(np.meshgrid(*[np.arange(lo[i], hi[i], step) for i in range(3)], indexing="ij"), -1).reshape(-1, 3)
        d = node.sdf(g); return g[(d < 0) & (d > -1.6)]
    tilt_parts = U(part_head_r3(), part_sidecover_r2(), part_lamp_holder(), *lamp_holder_dummies().values())
    pan_parts = U(yoke_part(), arm2_part(), pt.part_turntable(), *([part_support_r7()] if V6_RUNDE == 7 else []))
    Tp, Pp = pts(tilt_parts), pts(pan_parts)
    dz = R3_PAN_Z0 - R3_LIDTOP
    env = np.zeros(180)
    for p in np.arange(180 - prange, 180 + prange + 1, 5):
        for t in np.arange(-70, 71, 10):
            A = (csg.rotm([0, t, 0]) @ Tp.T).T + [0, 0, pt.AXZ]
            Wp = (csg.rotm([0, 0, p]) @ np.vstack([A, Pp]).T).T
            m = Wp[:, 2] + dz < zmax
            r = np.hypot(Wp[m, 0], Wp[m, 1])
            th = np.clip((np.degrees(np.arctan2(Wp[m, 1], Wp[m, 0])) % 360) // 2, 0, 179).astype(int)
            np.maximum.at(env, th, r)
    return env


def bilder_r4(sel=()):
    """Bilder der Runde 4 / 5 (Ziel: V6_OUT, Standard out_v6_r<n>)."""
    rn = V6_RUNDE
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import concept_render as cr
    out = os.environ.get("V6_OUT", "out_v6_r%d" % rn)
    os.makedirs(out, exist_ok=True)
    cr.COL.update({"holder": (0.95, 0.55, 0.15), "servo2": (0.15, 0.25, 0.6), "horn1": (0.9, 0.9, 0.9), "horn2": (0.9, 0.9, 0.9),
                   "feet": (0.2, 0.2, 0.2), "cage": (0.95, 0.75, 0.1), "wcam": (0.1, 0.55, 0.2), "irled": (0.75, 0.1, 0.1),
                   "diff": (0.97, 0.97, 0.92), "tube": (0.78, 0.78, 0.8), "bearing": (0.6, 0.6, 0.65), "gasket": (0.12, 0.12, 0.12),
                   "tpu": (0.2, 0.2, 0.22), "half_a": (0.95, 0.55, 0.15), "half_b": (0.98, 0.7, 0.35), "cables": (0.15, 0.15, 0.15),
                   "hs_w": (0.12, 0.12, 0.14), "hs_ir": (0.12, 0.12, 0.14), "support": (0.2, 0.55, 0.3), "pin": (0.7, 0.72, 0.78),
                   "bearing2": (0.35, 0.35, 0.4)})
    AUSSEN = ("tub", "lid", "gasket", "half_a", "half_b", "tpu", "cables", "turntable", "yoke", "arm2", "support", "pin", "bearing2", "head", "side", "holder", "hs_w", "hs_ir",
              "diff", "lens_w", "lens_ir", "tube", "bearing", "feet", "wcam", "irled", "cage")
    W, H = 900, 680
    MW = "ENTWURF v6 Runde %d – grob, Masse X1206 / Akkus angenommen" % rn
    L, lmin, lmax = loop_length_r4()
    env = huelle_r4()
    chk = None

    def head_txt(fig, title):
        fig.text(0.01, 0.985, title, fontsize=11, weight="bold", va="top")
        fig.text(0.99, 0.985, MW, fontsize=8, color="#b00", ha="right", va="top")

    def lab(ax, proj, labels, fs=8):
        for txt, p, dx, dy in labels:
            u, v = proj(p)
            ax.annotate(txt, (u, v), (u + dx, v + dy), fontsize=fs, color="k", arrowprops=dict(arrowstyle="-", color="0.3", lw=0.7),
                        bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="0.6", lw=0.5))

    def lim(ax, img):
        ax.set_xlim(0, img.shape[1]); ax.set_ylim(img.shape[0], 0)

    def loops(ax, proj, pans=(90, 135, 180, 225, 270), lw=2.0):
        cols = {90: "#1f77b4", 135: "#17becf", 180: "#2ca02c", 225: "#bcbd22", 270: "#d62728"}
        for p in pans:
            Q, amp = loop_points_r4(p, L)
            uv = np.array([proj(q) for q in Q])
            ax.plot(uv[:, 0], uv[:, 1], color=cols[p], lw=lw, label="Schlaufe bei Pan %+d°" % (p - 180))
            u, v = proj(Q[0]); ax.plot([u], [v], "o", color=cols[p], ms=5)

    zl = R3_LIDTOP + 0.5
    if not sel or "1" in sel:
        P = placed_r3(0, 180, intern=False)
        keys = ("tub", "lid", "gasket", "half_a", "half_b", "tpu", "turntable", "yoke", "arm2", "head", "side", "holder", "diff", "lens_w", "lens_ir")
        keys = keys + tuple(k for k in ("hs_w", "hs_ir", "support") if k in P)
        fig = plt.figure(figsize=(15, 9.2), dpi=100)
        img, proj = cr.render({k: P[k] for k in keys}, [0.0, -0.0001, 1.0], W=820, H=820, zoom=0.62)
        ax = fig.add_axes([0.0, 0.13, 0.58, 0.8]); ax.imshow(img); ax.set_axis_off()
        ang = np.radians(np.arange(0, 360, 2) + 1.0)
        for add, col, ls, nm in ((0.0, "#c00000", "-", "Schwenk- und Kippbereich Kopf + Halter (Pan ±%d°, bis 55 mm über dem Deckel)" % PAN_LIMIT_R4),
                                 (10.0, "#c00000", ":", "+ 10 mm Luft")):
            rr = env + add
            uv = np.array([proj((R3_AX + r * math.cos(a), R3_AY + r * math.sin(a), zl)) for r, a in zip(rr, ang)])
            uv = np.vstack([uv, uv[:1]])
            ax.plot(uv[:, 0], uv[:, 1], color=col, ls=ls, lw=1.6, label=nm)
        rr = np.full(180, max(env))
        uv = np.array([proj((R3_AX + r * math.cos(a), R3_AY + r * math.sin(a), zl)) for r, a in zip(rr, ang)])
        ax.plot(uv[:, 0], uv[:, 1], color="0.5", ls="--", lw=1.0, label="Kreis r %.0f mm (grösste Ausladung)" % max(env))
        loops(ax, proj)
        u, v = proj((R3_AX, R3_AY, zl)); ax.plot([u], [v], "+", color="k", ms=16, mew=2)
        lim(ax, img)
        fig.legend(*ax.get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(0.6, 0.37), fontsize=8, framealpha=0.95)
        lab(ax, proj, [("Kammklemme B (hinten %s)" % ("mittig" if rn >= 5 else "links"), (R3_PORT_C[0], R3_PORT_C[1] + 31, zl + 10), 30, -60),
                       ("Pan-Achse", (R3_AX, R3_AY, zl), -110, -40),
                       ("Lampenhalter (Pan 0°)", (R3_AX, R3_AY + 60, zl + 30), 40, 40)], fs=8)
        fig.text(0.01, 0.955, "Deckel von oben: vorne = links, rechte Seite des Geräts = oben; Kopf in Grundstellung", fontsize=9.5)
        ax2 = fig.add_axes([0.6, 0.5, 0.39, 0.42]); ax2.set_axis_off()
        rows = [["", "Runde 3", "Runde %d" % rn],
                ["Grundfläche aussen", "137,5 × 137", "%.1f × %.0f" % (R3_OUT_W, R3_OUT_D)],
                ["Höhe Unterteil + Deckel", "88", "%.0f" % R3_LIDTOP],
                ["Pan-Achse (x / y innen)", "66 / 66", "%.0f / %.0f" % (R3_AX, R3_AY)],
                ["Kippachse über Boden", "145", "%.0f" % (R3_PAN_Z0 + pt.AXZ)],
                ["Klemme ↔ Bereich Kopf/Halter", "überschneidet", "≥ 10 mm"],
                ["Kabelschlaufe Länge", "–", "%.0f mm" % L],
                ["Reserve Höhe X1206 + Akkus", "0", "%.0f mm" % HOEHE_RESERVE]]
        tb = ax2.table(cellText=rows, loc="upper center", cellLoc="center", colWidths=[0.48, 0.26, 0.26]); tb.auto_set_font_size(False)
        tb.set_fontsize(9); tb.scale(1, 1.6)
        fig.text(0.6, 0.47, ("Lampenhalter + Stütze reichen" if rn >= 7 else "Der Lampenhalter reicht") + " bei Pan ±90° nach hinten bis r %.0f mm\n(Halter zeigt dann nach hinten). Die Klemme samt stehenden\n"
                 "Kabeln muss ausserhalb + 10 mm liegen -> Kasten %.0f mm länger als\nRunde 3, Pan-Achse %.0f mm nach vorne, %s." % (
                     max(env), R3_OUT_W - 137.5, 66 - R3_AX, "auf der Mittellinie" if abs(R3_AY - R3_LY / 2) < 0.1 else "%.0f mm nach rechts" % (R3_AY - 66)),
                 fontsize=9, va="top")
        head_txt(fig, "1 · Runde %d: Deckel von oben mit Schwenkbereich, Kammklemme und Kabelschlaufe" % rn)
        fig.text(0.01, 0.1, "Schlaufe: Haken am Drehteller (dreht mit, r %.0f) -> auf dem Deckel -> Kammklemme. Länge %.0f mm (längster Weg %.0f + 10 %%); kürzester Weg %.0f -> der Rest liegt als Bogen nach hinten auf dem Deckel." % (R4_LOOP_HOOK[1], L, lmax, lmin), fontsize=9)
        fig.text(0.01, 0.07, "Linien = Lage der Schlaufe (vereinfacht) bei Pan −90 / −45 / 0 / +45 / +90°. Bereich gerechnet aus dem Modell (Kopf 66 × 64, Halter, Gabel, Arm 2, Drehteller; Neigung ±70°).", fontsize=9)
        fig.savefig(f"{out}/r{rn}_1_Deckel_oben_Schwenkbereich.png"); plt.close(fig); print("1", flush=True)
    if not sel or "2" in sel:
        P = placed_r3(-10, 180, intern=False)
        fig = plt.figure(figsize=(W / 100, H / 100 + 0.9), dpi=100)
        img, proj = cr.render({k: P[k] for k in AUSSEN if k in P}, [1.3, -1.0, 0.75], W=W, H=H)
        ax = fig.add_axes([0, 0.9 / (H / 100 + 0.9), 1, H / (H + 90)]); ax.imshow(img); ax.set_axis_off()
        loops(ax, proj, pans=(180,), lw=3.0)
        x0f, x1f, y0f, y1f, z0f, z1f = R3_FREE
        xr = R3_LX + R3_WALL_REAR
        cs = [(xr + 0.2, y0f, z0f), (xr + 0.2, y1f, z0f), (xr + 0.2, y1f, z1f), (xr + 0.2, y0f, z1f), (xr + 0.2, y0f, z0f)]
        uv = [proj(c) for c in cs]
        ax.plot([u for u, v in uv], [v for u, v in uv], color="#00a030", lw=2.2, ls="--")
        lim(ax, img)
        lab(ax, proj, [("Kammklemme B hinten %s" % ("mittig" if rn >= 5 else "links"), (R3_PORT_C[0] + 15, R3_PORT_C[1] - 25, R3_LIDTOP + PORT_H + 4), 90, -90),
                       ("Kabelschlaufe auf dem Deckel (%.0f mm)" % L, tuple(loop_points_r4(180, L)[0][30]), -300, 60),
                       ("Bohrfläche 60 × 40, hinten %s;\ndahinter 30 mm frei (hinter dem X1206)" % ("links" if y0f < 30 else "rechts"), (xr, (y0f + y1f) / 2, z0f), 40, 110)])
        head_txt(fig, "2 · Runde %d schräg hinten: Klemme hinter dem Schwenkbereich" % rn)
        fig.text(0.01, 0.06, "Aussen %.1f × %.0f × %.0f mm (Füsse +6). Rückwand glatt. %s" % (R3_OUT_W, R3_OUT_D, R3_LIDTOP,
                 "Die Kabel aus der Klemme laufen unter dem Deckel (z 80–90) nach vorne, über dem freien Raum." if rn >= 5 else
                 "Die Bohrfläche liegt rechts, weil die Kabel der Klemme links nach unten gehen."), fontsize=8.5)
        fig.savefig(f"{out}/r{rn}_2_schraeg_hinten.png"); plt.close(fig); print("2", flush=True)
    if not sel or "3" in sel:
        P = placed_r3(-10, 140, intern=False)
        fig = plt.figure(figsize=(W / 100, H / 100 + 0.9), dpi=100)
        img, proj = cr.render({k: P[k] for k in AUSSEN if k in P}, [-1.5, -0.9, 0.7], W=W, H=H)
        ax = fig.add_axes([0, 0.9 / (H / 100 + 0.9), 1, H / (H + 90)]); ax.imshow(img); ax.set_axis_off()
        lim(ax, img)
        head_txt(fig, "3 · Runde %d Gesamtansicht (Kopf geschwenkt)" % rn)
        fig.text(0.01, 0.06, "Kasten %.1f × %.0f × %.0f mm, Kopf 66 × 64, Kippachse %.0f mm über Boden, höchster Punkt ca. %.0f mm." % (
            R3_OUT_W, R3_OUT_D, R3_LIDTOP, R3_PAN_Z0 + pt.AXZ, R3_PAN_Z0 + pt.AXZ + max(pt.HH / 2, LH_TOP + v52.DIFF_H)), fontsize=8.5)
        fig.savefig(f"{out}/r{rn}_3_Gesamtansicht.png"); plt.close(fig); print("3", flush=True)
    if rn >= 5 and (not sel or "4" in sel):
        d = lamp_holder_dummies()
        parts = {"holder": part_lamp_holder(), "diff": d["diff"], "lens_w": d["lens_w"], "lens_ir": d["lens_ir"],
                 "tube": d["tube"], "hs_w": d["hs_w"], "hs_ir": d["hs_ir"]}
        fig = plt.figure(figsize=(14, 7.4), dpi=100)
        for i, view in enumerate(([1.0, -1.1, 0.55], [-1.0, -0.9, 0.4])):
            img, proj = cr.render(parts, view, W=640, H=600, zoom=0.95)
            ax = fig.add_axes([i * 0.5, 0.2, 0.5, 0.72]); ax.imshow(img); ax.set_axis_off(); lim(ax, img)
            ax.set_title(("vorne aussen", "hinten aussen: Kühlkörper")[i], fontsize=10)
            if i == 1:
                xk = LH_XR - HS_GAP - HS_L / 2
                lab(ax, proj, [("Kühlkörper Fischer ICK LED R 23,5 × 14 G\n(weiss)", (xk, LH_Y - 12, LH_ZW), -60, -110),
                               ("Kühlkörper (IR)", (xk, LH_Y - 12, LH_ZI), -60, 90)], fs=9)
        mi = mass_items_r3(); m, c, J, M0, Mmax = moment_table(mi)
        tt = lampen_temperatur()
        head_txt(fig, "4 · Lampenhalter Runde %d: Kühlkörper hinter den Bechern%s, Halter ausgeglichen" % (rn, ", Aussenplatte mit Stift" if rn >= 7 else ""))
        lines = ["Wärme je Lampe ca. %.2f W (1,05 W bei 350 mA, davon ca. 75 %% Wärme – ANNAHME). Nur Alu-Scheibe Ø20 × 2: ca. %.0f K/W -> ca. %.0f °C bei 35 °C Luft – viel zu heiss." % (tt["q"], tt["r_disc"], tt["t_disc"]),
                 "Mit Kühlkörper (19,2 K/W laut Fischer, +50 %% weil halb verdeckt und waagrecht, + Pad / Stern): ca. %.0f K/W -> ca. %.0f °C bei 35 °C Luft (Nennwert: %.0f °C)." % (tt["r_hs"], tt["t_hs"], tt["t_hs_nenn"]),
                 "Gewicht je Kühlkörper %.0f g (ANNAHME). Kippend gesamt %.0f g, Schwerpunkt x %+.1f / z %+.1f mm, Haltemoment max %.1f mNm (MG90S ca. 177 mNm), Trägheit %.0f kg·mm²." % (G_HS, m, c[0], c[2], Mmax * 1000, J * 1e6),
                 "Becher dafür %.1f mm nach vorne (Mitte x %+.1f): die schweren Kühlkörper hinten gleichen den Kopf aus. Kühlkörper hinten offen, Rippen frei in der Luft." % (LH_XC + 11.2, LH_XC)]
        for i, t in enumerate(lines):
            fig.text(0.01, 0.17 - i * 0.035, t, fontsize=9, va="top")
        fig.savefig(f"{out}/r{rn}_4_Lampenhalter_Kuehlkoerper.png"); plt.close(fig); print("4", flush=True)


def bilder_r6(sel=()):
    """Bilder der Runde 6: Achse des Lampenhalters (Ziel: V6_OUT, Standard out_v6_r6)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import concept_render as cr
    out = os.environ.get("V6_OUT", "out_v6_r6")
    os.makedirs(out, exist_ok=True)
    cr.COL.update({"holder": (0.95, 0.55, 0.15), "servo2": (0.15, 0.25, 0.6), "diff": (0.97, 0.97, 0.92), "tube": (0.7, 0.72, 0.78),
                   "bearing": (0.35, 0.35, 0.4), "hs_w": (0.12, 0.12, 0.14), "hs_ir": (0.12, 0.12, 0.14), "arm2": (0.85, 0.45, 0.1)})
    MW = "ENTWURF v6 Runde 6 – grob, Lasten und Werte geschätzt"
    r = festigkeit_r6()

    def head_txt(fig, title):
        fig.text(0.01, 0.985, title, fontsize=11, weight="bold", va="top")
        fig.text(0.99, 0.985, MW, fontsize=8, color="#b00", ha="right", va="top")

    def lab(ax, proj, labels, fs=8.5):
        for txt, p, dx, dy in labels:
            u, v = proj(p)
            ax.annotate(txt, (u, v), (u + dx, v + dy), fontsize=fs, color="k", arrowprops=dict(arrowstyle="-", color="0.3", lw=0.7),
                        bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="0.6", lw=0.5))
    wt = lambda p: world_tilt_r3(p, 0.0, 180.0)   # noqa: E731
    keys = ("turntable", "yoke", "arm2", "head", "side", "holder", "diff", "lens_w", "lens_ir", "tube", "bearing", "hs_w", "hs_ir", "servo2", "cam3", "therm")
    if not sel or "1" in sel:
        P = placed_r3(0.0, 180.0, intern=False)
        clip = box(R3_AX, 400, -200, 400, -100, 400)              # Schnitt durch die Kippachse (Blick von vorne)
        fig = plt.figure(figsize=(14, 8.2), dpi=100)
        img, proj = cr.render({k: I(P[k], clip) for k in keys if k in P}, [-1.0, 0.0, 0.0], W=900, H=640, zoom=1.0)
        ax = fig.add_axes([0.0, 0.2, 0.64, 0.74]); ax.imshow(img); ax.set_axis_off(); ax.set_xlim(0, img.shape[1]); ax.set_ylim(img.shape[0], 0)
        yb = -(pt.A1 + pt.ARM_T / 2)
        cy = yb - r["a"]
        (u0, v0), (u1, v1) = proj(wt((0, yb, -36))), proj(wt((0, cy, -36)))
        ax.annotate("", (u0, v0), (u1, v1), arrowprops=dict(arrowstyle="<->", color="#c00000", lw=1.5))
        ax.text((u0 + u1) / 2, v0 + 16, "Hebel a = %.1f mm" % r["a"], color="#c00000", ha="center", fontsize=9)
        (u, v) = proj(wt((0, cy, 0)))
        ax.annotate("", (u, v + 70), (u, v), arrowprops=dict(arrowstyle="->", color="#c00000", lw=2))
        ax.text(u + 6, v + 60, "F = m·g·n\n(m %.0f g)" % (r["m"] * 1000), color="#c00000", fontsize=9)
        lab(ax, proj, [("Rohr Edelstahl 10 × 1 (Kabel Ø 8)", wt((0, -42.0, 5.0)), 60, -140),
                       ("Kugellager 61800-2RS (10 × 19 × 5)", wt((0, yb, 9.0)), -40, -190),
                       ("Lagerauge Ø 28 in Arm 2", wt((0, yb, -13.0)), -240, 60),
                       ("Nabe des Halters = Sollbruchstelle\n(gibt vor dem Rohr nach)", wt((0, LH_Y0 - 3.0, -12.0)), 40, 120),
                       ("Rohr im Seitendeckel eingeklebt", wt((0, -30.0, -6.0)), -260, -40)])
        head_txt(fig, "1 · Runde 6: Schnitt durch die Kippachse (Blick von vorne): Rohr, Lager, Nabe")
        ax2 = fig.add_axes([0.66, 0.25, 0.33, 0.65]); ax2.set_axis_off()
        rows = [["", "Runde 5", "Runde 6"], ["Rohr", "Alu 8 × 1", "Edelstahl 10 × 1"], ["Lager", "688 (8×16×5)", "61800 (10×19×5)"],
                ["Kabel-Durchlass", "Ø 6", "Ø 8"], ["Arm 2 um das Lager", "Wand 4", "Auge Ø 28, Wand 4,5"],
                ["Rohr: Sicherheit bei Sturz", "1,4–1,6", "3,1–3,8"], ["Gewicht Rohr", "ca. 1,4 g", "ca. 4,9 g (auf der Achse)"]]
        tb = ax2.table(cellText=rows, loc="upper center", cellLoc="center", colWidths=[0.42, 0.29, 0.29]); tb.auto_set_font_size(False)
        tb.set_fontsize(8.5); tb.scale(1, 1.7)
        notes = ["Last: Halter + 2 Lampen + 2 Kühlkörper + LED = %.0f g, Schwerpunkt %.1f mm neben der Lagermitte; Rohr im Seitendeckel eingespannt (%.1f mm neben dem Lager)." % (r["m"] * 1000, r["a"], r["span"]),
                 "Biegemoment am Lager M = F · a, Spannung σ = M / W (Rohr), Nabe: Lochleibung p = 6 M / (d L²), Klemmlänge L = %.0f mm. Schwerpunkt und Moment am Kipp-Servo unverändert (Rohr liegt auf der Achse)." % r["L_hub"]]
        for i, t in enumerate(notes):
            fig.text(0.01, 0.16 - i * 0.035, t, fontsize=9, va="top")
        fig.savefig(f"{out}/r6_1_Schnitt_Kippachse.png"); plt.close(fig); print("1", flush=True)
    if not sel or "2" in sel:
        fig = plt.figure(figsize=(15, 8.6), dpi=100)
        ax = fig.add_axes([0.01, 0.06, 0.98, 0.86]); ax.set_axis_off()
        hdr = ["Lastfall", "Kraft F", "Moment M", "Rohr", "σ Rohr", "Sicherheit Rohr", "p Nabe", "Sicherheit Nabe PETG / ASA", "Lagerkraft"]
        rows = []
        for x in r["rows"]:
            rows.append([x["fall"], "%.2f N" % x["F"], "%.0f Nmm" % x["M"], x["rohr"], "%.1f MPa" % x["sig"],
                         " / ".join("%s %.1f" % (k.replace("Edelstahl ", "").replace("Stahl ", "").replace("Alu ", ""), v) for k, v in x["sf"].items()),
                         "%.1f MPa" % x["p_hub"], "%.1f / %.1f" % tuple(x["sf_hub"].values()), "%.0f N" % x["R"]])
        tb = ax.table(cellText=rows, colLabels=hdr, loc="upper center", cellLoc="center",
                      colWidths=[0.17, 0.06, 0.07, 0.14, 0.06, 0.19, 0.06, 0.13, 0.07])
        tb.auto_set_font_size(False); tb.set_fontsize(8); tb.scale(1, 1.55)
        for i, x in enumerate(r["rows"]):
            mn = min(x["sf"].values())
            tb[(i + 1, 5)].set_facecolor("#c8f0c8" if mn >= 3 else "#fff2a8" if mn >= 1.5 else "#f6b8b8")
            mh = min(x["sf_hub"].values())
            tb[(i + 1, 7)].set_facecolor("#c8f0c8" if mh >= 3 else "#fff2a8" if mh >= 1.5 else "#f6b8b8")
        so = "   ".join("%s: Nabe gibt bei M ≈ %.0f Nmm nach, Rohr dann σ %.0f MPa (Sicherheit %.1f), Lager %.0f N" % (
            x["rohr"], x["M_hub"], x["sig"], min(x["sf"].values()), x["R"]) for x in r["soll"][::2])
        head_txt(fig, "2 · Runde 6: Festigkeit Rohr / Nabe / Lager – Lastfälle und Sicherheiten (grob)")
        lines = ["Grün ≥ 3, gelb 1,5–3, rot < 1,5. Rp0,2: Alu 6060-T6 150, 6063-T6 170, Stahl E235 235, Edelstahl 1.4301 190 MPa; gedruckt (Lochleibung, ANNAHME) PETG 40, ASA 35 MPa.",
                 "Sturz: 300 g ist eine Schätzung (Tischhöhe 0,75 m auf harten Boden, ca. 2,5 mm Bremsweg); je nach Boden 150–500 g.",
                 "Sollbruch: " + so,
                 "Lager: statische Tragzahl ca. 570–590 N (688 / 61800). Beim harten Sturz (880 N) kann das Lager Dellen bekommen – auch mit dem Edelstahlrohr. Austauschteil, billig.",
                 "Wind: Fläche des Halters von vorne %.0f mm², Cw 1,2. Eigengewicht, 5 g und Wind sind für alle Rohre unkritisch (Sicherheit > 40)." % r["A_front"]]
        for i, t in enumerate(lines):
            fig.text(0.01, 0.30 - i * 0.04, t, fontsize=9, va="top")
        fig.savefig(f"{out}/r6_2_Festigkeit_Tabelle.png"); plt.close(fig); print("2", flush=True)
    if not sel or "3" in sel:
        P = placed_r3(-15.0, 200.0, intern=False)
        keys3 = ("turntable", "yoke", "arm2", "head", "side", "holder", "diff", "lens_w", "lens_ir", "tube", "bearing", "hs_w", "hs_ir")
        fig = plt.figure(figsize=(11, 8.0), dpi=100)
        img, proj = cr.render({k: P[k] for k in keys3}, [0.4, 1.2, 0.5], W=900, H=640, zoom=1.0)
        ax = fig.add_axes([0.0, 0.12, 1.0, 0.82]); ax.imshow(img); ax.set_axis_off(); ax.set_xlim(0, img.shape[1]); ax.set_ylim(img.shape[0], 0)
        wt2 = lambda p: world_tilt_r3(p, -15.0, 200.0)   # noqa: E731
        lab(ax, proj, [("Lagerauge Ø 28 (Arm 2)", wt2((0, -(pt.A1 + pt.ARM_T / 2), -14.0)), -220, 60),
                       ("Kühlkörper", wt2((LH_XR - HS_L / 2, LH_Y - 12.0, LH_ZW)), 60, -80),
                       ("Nabe Ø 30 auf dem Rohr", wt2((0, LH_Y0 - 3.0, 15.0)), 40, -120)])
        head_txt(fig, "3 · Runde 6: Halter an Arm 2 (schräg, Kopf leicht geschwenkt)")
        fig.text(0.01, 0.08, "Halter, Kopf und Lampen wie Runde 5; nur Rohr, Lager, Lagerauge, Seitendeckel-Dom (Ø 16) und Bund (Ø 13) sind grösser.", fontsize=9)
        fig.savefig(f"{out}/r6_3_Halter_Arm2.png"); plt.close(fig); print("3", flush=True)


def bilder_r7(sel=()):
    """Runde 7: Bilder 1–4 wie Runde 5 (mit Stütze), 5 Schnitt / Stütze, 6 Festigkeit."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import concept_render as cr
    out = os.environ.get("V6_OUT", "out_v6_r7")
    sel4 = [s_ for s_ in sel if s_ in ("1", "2", "3", "4")]
    if not sel or sel4:
        bilder_r4(sel4)
    cr.COL.update({"holder": (0.95, 0.55, 0.15), "servo2": (0.15, 0.25, 0.6), "diff": (0.97, 0.97, 0.92), "tube": (0.7, 0.72, 0.78),
                   "bearing": (0.35, 0.35, 0.4), "bearing2": (0.35, 0.35, 0.4), "pin": (0.7, 0.72, 0.78), "hs_w": (0.12, 0.12, 0.14),
                   "hs_ir": (0.12, 0.12, 0.14), "arm2": (0.85, 0.45, 0.1), "support": (0.2, 0.55, 0.3)})
    MW = "ENTWURF v6 Runde 7 – grob, Lasten und Werte geschätzt"
    r = festigkeit_r7()

    def head_txt(fig, title):
        fig.text(0.01, 0.985, title, fontsize=11, weight="bold", va="top")
        fig.text(0.99, 0.985, MW, fontsize=8, color="#b00", ha="right", va="top")

    def lab(ax, proj, labels, fs=8.5):
        for txt, p, dx, dy in labels:
            u, v = proj(p)
            ax.annotate(txt, (u, v), (u + dx, v + dy), fontsize=fs, color="k", arrowprops=dict(arrowstyle="-", color="0.3", lw=0.7),
                        bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="0.6", lw=0.5))
    keys = ("turntable", "yoke", "arm2", "support", "head", "side", "holder", "diff", "lens_w", "lens_ir", "tube", "bearing", "bearing2", "pin",
            "hs_w", "hs_ir", "servo2", "cam3", "therm")
    ys0, ys1 = _sup_y()
    if not sel or "5" in sel:
        fig = plt.figure(figsize=(15, 8.2), dpi=100)
        P = placed_r3(0.0, 180.0, intern=False)
        wt = lambda p_: world_tilt_r3(p_, 0.0, 180.0)   # noqa: E731
        clip = box(R3_AX, 400, -200, 400, -100, 400)
        img, proj = cr.render({k: I(P[k], clip) for k in keys if k in P}, [-1.0, 0.0, 0.0], W=760, H=640, zoom=1.0)
        ax = fig.add_axes([0.0, 0.17, 0.52, 0.77]); ax.imshow(img); ax.set_axis_off(); ax.set_xlim(0, img.shape[1]); ax.set_ylim(img.shape[0], 0)
        ax.set_title("Schnitt durch die Kippachse (Blick von vorne)", fontsize=10)
        lab(ax, proj, [("Rohr Edelstahl 10 × 1 in 61800", wt((0, -37.0, 5.0)), 40, -150),
                       ("Stift Ø5 in 685-2RS (Stütze)", wt((0, (ys0 + ys1) / 2, 5.0)), 30, -170),
                       ("Aussenplatte am Halter", wt((0, _holder_outer_y() - 1.5, -10.0)), -230, 90)])
        P2 = placed_r3(-20.0, 200.0, intern=False)
        k2 = ("turntable", "yoke", "arm2", "support", "head", "side", "holder", "diff", "lens_w", "lens_ir", "tube", "bearing2", "pin", "hs_w", "hs_ir")
        img, proj = cr.render({k: P2[k] for k in k2}, [-0.6, 1.2, 0.35], W=760, H=640, zoom=1.0)
        ax = fig.add_axes([0.5, 0.17, 0.5, 0.77]); ax.imshow(img); ax.set_axis_off(); ax.set_xlim(0, img.shape[1]); ax.set_ylim(img.shape[0], 0)
        ax.set_title("Stütze (grün) von hinten aussen, Kopf 20° nach oben", fontsize=10)
        wt2 = lambda p_: world_tilt_r3(p_, -20.0, 200.0)   # noqa: E731
        pw = lambda p_: np.array([R3_AX, R3_AY, R3_PAN_Z0]) + csg.rotm([0, 0, 200.0]) @ np.asarray(p_, float)   # noqa: E731
        lab(ax, proj, [("Balken 12 × 12 hinter / unter dem Kippbereich", pw(((SUP_BEAM[0] + SUP_BEAM[1]) / 2, -60.0, SUP_BEAM[3])), 40, 120),
                       ("Wange mit Lagerauge (685)", pw((0, ys0, pt.AXZ + 10)), 60, -100),
                       ("Anschluss hinten an Arm 2", pw((-20.0, -37.0, 10.0)), -260, 60)])
        head_txt(fig, "5 · Runde 7: Stütze vom Gabelboden – Halter zwischen zwei Lagern")
        notes = ["Stütze: Anschluss hinten an Arm 2 / Gabelboden, Balken 12 × 12 quer hinter dem Halter (Ecke 41 mm von der Kippachse, Halter mit Kühlkörpern dreht bis r 39), Wange 4 × 16 mit Lagerauge.",
                 "Stift Ø5 (Stahl, eingepresst in die Aussenplatte des Halters) läuft in 685-2RS (5 × 11 × 5). Stütze ca. %.0f g (PETG, dreht nur beim Schwenken mit)." % (vol_props(part_support_r7())[0] * RHO_PETG),
                 "Abstand Halter ↔ Stütze ≥ 1,5 mm (axial am Lagerauge), Kopf ↔ Stütze ≥ 3 mm, über Neigung ±70°."]
        for i, t in enumerate(notes):
            fig.text(0.01, 0.13 - i * 0.035, t, fontsize=9, va="top")
        fig.savefig(f"{out}/r7_5_Stuetze_Schnitt.png"); plt.close(fig); print("5", flush=True)
    if not sel or "6" in sel:
        fig = plt.figure(figsize=(15, 8.4), dpi=100)
        ax = fig.add_axes([0.01, 0.1, 0.98, 0.82]); ax.set_axis_off()
        hdr = ["Lastfall", "Stütze", "F", "Lager aussen", "Lager innen", "Rohr (1.4301)", "Nabe (PETG)", "Stift Ø5", "Wange (PETG)", "Balken (PETG)", "685 / 61800"]
        rows, cols = [], []
        for x in r["rows"]:
            rows.append([x["fall"], x["modus"], "%.0f N" % x["F"], "%.0f N" % x["R_out"], "%.0f N" % x["R_in"],
                         *["%.1f" % min(x[k], 999) for k in ("sf_rohr", "sf_nabe", "sf_stift", "sf_wange", "sf_balken")],
                         "%.1f / %.1f" % (min(x["sf_lager_aus"], 999), min(x["sf_lager_in"], 999))])
            cols.append([x[k] for k in ("sf_rohr", "sf_nabe", "sf_stift", "sf_wange", "sf_balken")] + [min(x["sf_lager_aus"], x["sf_lager_in"])])
        tb = ax.table(cellText=rows, colLabels=hdr, loc="upper center", cellLoc="center",
                      colWidths=[0.15, 0.12, 0.06, 0.08, 0.08, 0.08, 0.08, 0.07, 0.08, 0.08, 0.1])
        tb.auto_set_font_size(False); tb.set_fontsize(8.5); tb.scale(1, 1.7)
        for i, c in enumerate(cols):
            for j, v_ in enumerate(c):
                tb[(i + 1, 5 + j)].set_facecolor("#c8f0c8" if v_ >= 3 else "#fff2a8" if v_ >= 1.5 else "#f6b8b8")
        head_txt(fig, "6 · Runde 7: Sicherheiten mit Stütze (grob) – grün ≥ 3, gelb 1,5–3, rot < 1,5")
        lines = ["Last: Halter + Aussenplatte + Lampen + Kühlkörper + LED = %.0f g, Schwerpunkt %.1f mm neben dem inneren Lager; Lagerabstand innen ↔ aussen %.1f mm -> aussen %.0f %% der Last." % (r["m"] * 1000, r["a"], r["S"], r["f_out"] * 100),
                 "«Stütze steif»: Halter starr zwischen zwei Lagern, das Rohr trägt nur noch die Querkraft (Moment = Kraft × %.0f mm Nabe -> Lager). «Stütze federt»: vorsichtig nur die halbe Entlastung." % r["e_hub"],
                 "Zum Vergleich Runde 6 (ohne Stütze), Sturz: Rohr 3,1, Nabe 0,9, Lager innen ca. 0,7 (880 N). Mit Stütze: Rohr ≥ 5,6, Nabe ≥ 1,7, Lager innen ≥ 1,1, aussen ≥ 3.",
                 "Rp0,2 / Tragzahl: Edelstahl 190 MPa, PETG gedruckt 40 MPa (ANNAHME), 61800 ca. 585 N, 685 ca. 280 N (Richtwerte). Sturz 300 g geschätzt (150–500 g je nach Boden)."]
        for i, t in enumerate(lines):
            fig.text(0.01, 0.3 - i * 0.045, t, fontsize=9, va="top")
        fig.savefig(f"{out}/r7_6_Festigkeit.png"); plt.close(fig); print("6", flush=True)


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "festigkeit":
    import pprint
    pprint.pprint(festigkeit_r7() if V6_RUNDE >= 7 else festigkeit_r6())
    sys.exit(0)
if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "kabel":
    print(kabel_pruefung_r4())
    sys.exit(0)
if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "masse_r3":
    masse_r3()
    sys.exit(0)
if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "kopf":
    for k in ("v5", "R2", "R3"):
        kopf_pruefung(k)
    print("nebeneinander in einer Ebene: Kopf mind. %.0f mm breit" % kopf_breite_nebeneinander())
    sys.exit(0)
if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] in ("masse", "balance"):
    masse() if sys.argv[1] == "masse" else balance_r2()
    sys.exit(0)
if __name__ == "__main__":
    print("Unterteil + Deckel aussen: %.1f × %.1f × %.1f mm (mit Füssen +6)" % (OUT_W, OUT_D, LIDTOP))
    print("Trennfuge z %.1f, Deckel innen z %.1f, Pi unten z %.1f, Cooler oben z %.1f" % (SPLIT_Z, TOPZ, PI_Z, COOL_TOP))
    print("Kippachse z %.1f, Kopf oben z %.1f, Lampenbrücke oben z %.1f" % (PAN_Z0 + pt.AXZ, PAN_Z0 + pt.AXZ + pt.HH / 2,
                                                                            PAN_Z0 + pt.AXZ + LAMP_Z + CUP_OD / 2))
    for s in (1, -1):
        c, d, p, y = lamp_dir(s)
        print("Lampe", "weiss" if s > 0 else "IR", "Mitte", c.round(1), "nach unten %.2f°, seitlich %.2f°" % (p, y))
    print("Öffnungen v5.4:", len(OEFFNUNGEN_V54), " v6:", len(OEFFNUNGEN_V6))
    print("Runde 2: Halter y %.1f, weiss z %.1f, IR z %.1f, LED oben z %.1f (Welt %.1f), Breite Kopf + Halter %.0f mm"
          % (LH_Y, LH_ZW, LH_ZI, LH_TOP, PAN_Z0 + pt.AXZ + LH_TOP + v52.DIFF_H, ARM2_OUT - (LH_Y - CUP_OD / 2)))
    for s in (1, -1):
        c, d, p, y = lamp_dir_r2(s)
        print("Runde 2 Lampe", "weiss" if s > 0 else "IR", "nach unten %.2f°, seitlich %.2f°" % (p, y))
    if len(sys.argv) > 1 and sys.argv[1] == "bilder":
        bilder_r7(sys.argv[2:]) if V6_RUNDE >= 7 else bilder_r6(sys.argv[2:]) if V6_RUNDE >= 6 else bilder_r4(sys.argv[2:]) if V6_RUNDE >= 4 else bilder_r3(sys.argv[2:])
    elif len(sys.argv) > 1 and sys.argv[1] == "bilder_r3":
        bilder_r3(sys.argv[2:])
    elif len(sys.argv) > 1 and sys.argv[1] == "bilder_r2":
        bilder_r2(sys.argv[2:])
    elif len(sys.argv) > 1 and sys.argv[1] == "bilder_r1":
        bilder_r1(sys.argv[2:])
