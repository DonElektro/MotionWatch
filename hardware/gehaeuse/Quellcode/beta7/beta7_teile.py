"""MoveEye Gehäuse v7 BETA – Teile (Entwurf, 14.12.2026, NICHT gedruckt, NICHT freigegeben).

Grundlage ist das Gehäuse v6 (Runde 12, Quellcode/v6/, bleibt Byte für Byte). Die Beta nimmt die v6-Teile als Netz
(gleiche SDF-Quelle wie v6_druck.py) und ändert nur, was der Besitzer am 14.12.2026 19:16 freigegeben hat (Umfang 19:15):

  1 Lüftung     seitlich durch (Einlass rechts, Auslass links), Z-Labyrinth: aussen Haube nach unten offen, innen Rippe
                (Auslass) bzw. Luftkanal 21 (Einlass); Fenster für eingeklebte Edelstahl-Gaze (Falz 0,6 innen); Fensterbank
                aussen schräg; 2 Abtropflöcher Ø4 im Boden mit Gaze. Sicht auf die Akku-LEDs entfällt (Besitzer 13.12. 15:51).
                Bis Beta-3 blieb der Einlass an derselben Stelle (Lüfterhalter 20, Luftkanal 21); Beta-4 siehe unten.
  2 Regen       Tropfleiste über allen Öffnungen der Stirnwand, Tropfnase über dem Taster; Regenhaube klein (Platzhalter,
                eigenes Teil) für Buchsen weiter unten (Ladestecker) – Details später.
  3 Rahmen      Innenhalter 16: Aussparung für RJ45 des Pi; Aufnahme Temperaturfühler (DS18B20-Tasche) bleibt fest im
                Unterteil, aber kürzer (endet vor der Rahmen-Ecke); Käfig 15 passend dazu.
  4 Taster PSW  Bohrung Ø3,2 (aussen angesenkt) + Führungsrohr fest im Unterteil (Rückwand, siehe TASTER_*).
  5 Servos      Kopf 06 + Seitendeckel 07 für SG90 (wie die provisorischen Teile), Deckel 02 mit Sitz für FeeTech FT90M:
                Laschen 2,5 mm höher (Tasche unten + Sockel oben) -> der Dreh-Servo-Adapter 2,5 mm entfällt.
  6 Halter      Klebehalter K1–K4 fest im Unterteil (ohne Stützen druckbar, Rippen 45°), Dome der Deckel-Einsätze mit
                45°-Keil zur Wand.
  7 Regenhaube  eigenes Teil: beta7_haube.py.

Beta-3 (freigegeben 29.12.2026 23:58), Innenteile:
  Weitwinkel 12° nach UNTEN (v6 und Beta-2 schauten nach oben), 2,5 mm weiter innen, 4 neue Dome, Fenster neu; Tablar K2 9 mm
  nach hinten · Deckelfuge 0,3 rundum · Loch Ø 10 in K3 über der Schraube (40/10) · 45°-Rippen unter den Lüftungshauben ·
  Kammklemme 10/11 + Dichtung 13 mit engeren Ecken (beta7_klemme.py), Kragen im Deckel passend · breitere Lippen am Innenhalter.

Beta-4 (gehaeuse-6, freigegeben 02.01.2027): Rückwand mit Loch Ø 12 für die Ladebuchse + 2 Kernlöchern für die kleine Regenhaube 43,
  Öffnung + Halter der RGB-Lade-LED, Mulde und Schlitz für die 1×4-Folientastatur (rueckwand_teile) · Pi 7 mm tiefer, damit über ihm
  29 mm für die SSD-Karte mit zwei Lüftern frei sind · Einlass rechts 15 mm tiefer, Lüfterhalter 20 und Luftkanal 21 entfallen ·
  Haube 43 schmaler, oben verschraubt (die alte ragte an dieser Stelle über die linke Gehäusekante).

Koordinaten wie v6 (Unterteil): x ab Stirnwand innen nach hinten, y ab linker Wand innen, z ab Boden aussen; mm.

    python3 beta7_teile.py netze          # v6-Netze erzeugen (Cache, Unterteil ca. 10 Min.)
    python3 beta7_teile.py stl [nr …]     # STL der Beta-Teile nach $BETA7_OUT (Standard ../../../gehaeuse_v7_beta/STL)
"""
import math
import os
import subprocess
import sys

import numpy as np
import manifold3d as mf

HERE = os.path.dirname(os.path.abspath(__file__))
Q = os.path.dirname(HERE)                                   # hardware/gehaeuse/Quellcode
V6 = os.path.join(Q, "v6")
REPO = os.path.normpath(os.path.join(Q, "..", "..", ".."))
CACHE = os.environ.get("BETA7_CACHE", os.path.join(os.path.expanduser("~"), ".cache", "moveeye_beta7"))
OUT = os.environ.get("BETA7_OUT", os.path.join(REPO, "hardware", "gehaeuse_v7_beta", "STL"))

# ======================= MASSE AUS V6 (Runde 12, zur Kontrolle von beta7_teile.py netze geprüft) ==========
ZF = 2.5                       # Innenboden
LX, LY = 160.0, 132.0          # innen
WALL, WALL_REAR = 2.5, 3.0
SPLIT, LIDTOP, TOPZ = 86.0, 94.0, 91.0
AX, AY = 40.0, 66.0            # Pan-Achse
PAN_Z0 = 108.3
X12_X0, X12_Y0, X12_TOP = 44.0, 14.0, 31.0
PI_X0, PI_Y0, PI_Z = 42.0, 66.0, 42.0    # Beta-4: Pi 7 mm tiefer als v6 (49; von den 8 mm Reserve bleibt 1 mm über den Lippen des Rahmens 16)
LID_SCREWS = [(5.0, 5.0), (155.0, 5.0), (5.0, 127.0), (155.0, 127.0), (80.0, 3.5), (80.0, 128.5)]
V6_IN = (78.0, 118.0, 66.0, 74.0)      # Einlass rechts (x0, x1, z0, z1)
V6_OUT = (50.0, 92.0, 42.0, 54.0)      # Auslass links
V6_DS = (8.0, 40.0, 22.0)              # DS18B20-Tasche x0, x1, y (Breite 12, Tiefe 9, Block +2 rundum bis z 11)

# ======================= BETA-PARAMETER ==============================================================
GAZE_FALZ, GAZE_RAND = 0.6, 3.0        # Falz innen für die Edelstahl-Gaze (Tiefe, Rand um das Fenster)
HAUBE_D, HAUBE_T = 8.0, 2.0            # Lüftungs-Haube aussen: Abstand Wand -> aussen, Wandstärke
Z_LAB = 7.0                            # Z-Labyrinth: Unterkante Haube so tief unter dem Fenster
# Auslass links (y = -WALL … 0): 2 Fenster, Steg in der Mitte (dort Rippe 2 von K3)
AUS_FENSTER = [(52.0, 67.5), (70.5, 90.0)]
AUS_Z = (46.0, 54.0)
AUS_HAUBE_X = (48.0, 94.0)
AUS_RIPPE = (2.5, 1.6, 42.0, 50.0)     # innere Rippe: Abstand zur Wand, Dicke, z unten, z oben (Wanne darunter 45°)
# Einlass rechts (y = LY … LY + WALL): Beta-4 15 mm tiefer (Beta-3: z 68 … 74,5) -> auf Höhe der Lüfter zwischen Pi und SSD-Karte
EIN_FENSTER = [(87.5, 100.5), (102.5, 115.5)]
EIN_Z = (53.0, 59.5)
EIN_HAUBE_X = (83.0, 120.0)
EIN_HAUBE_D = 5.7                      # Beta-4: rechts flacher als HAUBE_D, sonst stiesse die tiefere Haube in die Platte des Halters 18 (ab y 140,5)
ABTROPF = [(8.0, 66.0), (150.0, 66.0)]  # Abtropflöcher Ø4 im Boden (Gaze innen in einem Falz Ø10)
ABTROPF_D = 4.0
# Tropfleiste Stirnwand (über Weitwinkel, IR, PIR, Mikrofon)
TROPF_Y = (6.0, 126.0)
TROPF_Z_WAND, TROPF_VOR = 77.0, 3.5    # Unterkante an der Wand, Vorsprung (45° darunter)
# Temperaturfühler: Tasche kürzer (v6: x 8 … 40 -> Block bis 42 stiess an die Rahmen-Ecke bei x 40 / y 10)
DS_X0, DS_X1, DS_Y, DS_W, DS_TIEF = 8.0, 35.0, 22.0, 12.0, 9.0
# Taster PSW (X1206): ANNAHMEN – siehe Bericht (Wand, Höhe nachmessen)
TASTER_WAND = "hinten"                 # Rückwand (x = LX … LX + 3); Besitzer schrieb «vordere Wand», siehe Frage
TASTER_Y = 52.0                        # ~52 mm von der linken Wand (Besitzer)
TASTER_Z = 33.0                        # ANNAHME: Mitte Taster = Oberkante X1206 (31) + 2 -> NACHMESSEN
TASTER_ABST = 24.0                     # Wand innen -> Taster (Besitzer, ca.)
TASTER_LUFT = 2.0                      # Rohr endet so weit vor dem Taster
TASTER_BOHR, TASTER_ROHR_D = 3.2, 7.0
# Rückwand, Beta-4 (y ab linker Wand innen, z ab Boden aussen; Lage nach der Skizze des Besitzers vom 02.01.2027)
BUCHSE_YZ, BUCHSE_D = (18.0, 49.0), 12.0       # Ladebuchse Hohlstecker 5,5 / 2,1 (ANNAHME Ø 12, Bund Ø 15, Mutter SW 14,7)
LED_YZ, LED_BOHR = (42.0, 49.0), 5.2           # RGB-Lade-LED 5 mm; Bund Ø 5,8 liegt innen auf
LED_BUND_X, LED_ENDE_X = LX - 3.6, LX - 5.6    # Auflage des Bundes, hinteres Ende des Halters (Kuppe steht rund 1 mm vor)
H43 = dict(w=27.0, h=30.0, tief=22.0, t=2.0, mitte=16.0, lasche=8.0, loch_y=6.0)   # kleine Regenhaube 43: Mitte Buchse über der Unterkante
H43_Z0 = BUCHSE_YZ[1] - H43["mitte"]
H43_LOCH = [(BUCHSE_YZ[0] + s * H43["loch_y"], H43_Z0 + H43["h"] + H43["lasche"] / 2) for s in (-1, 1)]
FOLIE = (10.0, 80.0, 8.5, 28.5)                # Folientastatur 1 × 4, 70 × 20 (ANNAHME aus Foto): y0, y1, z0, z1
FOLIE_LUFT, FOLIE_TIEF = 0.5, 1.0
FOLIE_SCHLITZ = (35.0, 50.0, 25.0, 29.0)       # Schlitz fürs Kabel: y0, y1, z0, z1 (y 52,5 ginge in den Steg des Taster-Rohrs)
# Platz über dem Pi für die SSD-Karte mit zwei Lüftern (ANNAHME: 85 × 56, mindestens 28 mm hoch)
SSD_HOCH = 28.0
# Deckel: FeeTech FT90M (Masse des Besitzers 13.12.2026)
FT = dict(A=32.5, B=23.4, C=19.0, D=6.0, E=28.5, G=12.3, H=28.4)
FT_HOCH = 2.5                          # Laschen so viel höher als MG90S (gemessener Spalt am Drehteller 2,5)
FT_LOCH = 2.4                          # wie v6 (SV_HOLE_D)
SPIEL = 0.4
# Innenhalter 16: Aussparung RJ45 (Pi-Buchse ragt vorne 6 mm über, y 104 … 124, ab Oberkante Pi)
RJ45 = (36.0, 61.0, 104.0, 124.0)
RJ45_LUFT = 1.5
# Beta-3: Weitwinkel-Kamera. Nullpunkt = Linsenachse auf der Vorderseite der Platine, Drehung um y (minus = nach unten)
WC_LAGE, WC_KIPP = (3.5, 66.0, 64.0), -12.0
WC_LOCH = [(dy, dz) for dy in (-10.5, 10.5) for dz in (7.5, -5.0)]   # Camera Module 3 Wide, Löcher zur Linse (v6_druck WC_HOLES)
WC_DOM_D, WC_KERN = 4.5, 1.6
K2_NACH_HINTEN = 9.0                   # Tablar K2 mit der USB-Soundkarte: so viel weiter hinten als in Beta-2
FUGE = 0.3                             # Spiel rundum zwischen Deckel 02 und dem Falz des Unterteils 01
K3_LOCH = (40.0, 10.0, 10.0)           # Loch im Tablar K3 über der Schraube des Innenhalters (x, y, Ø)
HAUBE_RIPPE, HAUBE_RIPPE_ABST = 1.2, 15.0   # 45°-Rippen unter den Lüftungshauben: Dicke, grösster Abstand Mitte–Mitte
SCHRAUBE_16_FREI = 6.5                 # Innenhalter: freier Ø über der Schraube 40/10
LIPPE_16 = 7.0                         # Innenhalter: Schenkel der dreieckigen Ecklippen (rund 3 × 3 mm Auflage auf der X1206)
USBA_X1206 = (46.0, 60.0, 11.7, 26.0)   # vordere USB-A-Buchse der X1206 (Modell v6, ragt 2,3 über die Platine): stiess an die Ecke


# ======================= MANIFOLD-HILFEN ============================================================
def B(x0, x1, y0, y1, z0, z1):
    x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
    return mf.Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def CZ(x, y, z0, z1, d, n=48):
    return mf.Manifold.cylinder(z1 - z0, d / 2, d / 2, n).translate([x, y, z0])


def CX(y, z, x0, x1, d, n=48):
    return mf.Manifold.cylinder(x1 - x0, d / 2, d / 2, n).rotate([0, 90, 0]).translate([x0, y, z])


def CY(x, z, y0, y1, d, n=48):
    return mf.Manifold.cylinder(y1 - y0, d / 2, d / 2, n).rotate([-90, 0, 0]).translate([x, y0, z])


def U(*a):
    a = [m for m in a if m is not None]
    return mf.Manifold.batch_boolean(a, mf.OpType.Add) if len(a) > 1 else a[0]


def D(a, *b):
    b = [m for m in b if m is not None]
    return a - U(*b) if b else a


def _prisma(poly, a0, a1, achse):
    """Extrusion eines 2D-Umrisses: achse «x»: Umriss (y, z); «y»: Umriss (x, z); «z»: Umriss (x, y)."""
    poly = [list(map(float, p)) for p in poly]
    ar = 0.0
    for i in range(len(poly)):
        x1_, y1_ = poly[i]; x2_, y2_ = poly[(i + 1) % len(poly)]
        ar += x1_ * y2_ - x2_ * y1_
    if ar < 0:
        poly = poly[::-1]
    cs = mf.CrossSection([poly])
    m = mf.Manifold.extrude(cs, a1 - a0)                    # Umriss (u, v) in xy, Höhe in z
    if achse == "z":
        return m.translate([0, 0, a0])
    if achse == "x":                                        # (u, v, w) -> (w, u, v)
        return _perm(m, (2, 0, 1)).translate([a0, 0, 0])
    return _perm(m, (0, 2, 1)).translate([0, a0, 0])         # «y»: (u, v, w) -> (u, w, v)


def _perm(m, idx):
    me = m.to_mesh()
    v = np.array(me.vert_properties, dtype=np.float64)[:, :3]
    f = np.array(me.tri_verts, dtype=np.int64)
    w = np.zeros_like(v)
    for neu, alt in enumerate(idx):
        w[:, neu] = v[:, alt]
    perm = [list(idx).index(i) for i in range(3)]
    det = np.linalg.det(np.eye(3)[:, idx])
    if det < 0:
        f = f[:, ::-1]
    return aus_netz(w, f)


def aus_netz(v, f):
    me = mf.Mesh(vert_properties=np.ascontiguousarray(v, dtype=np.float32), tri_verts=np.ascontiguousarray(f, dtype=np.uint32))
    try:
        return mf.Manifold(me)
    except Exception:
        me.merge()
        return mf.Manifold(me)


def netz(m):
    me = m.to_mesh()
    return np.array(me.vert_properties, dtype=np.float64)[:, :3], np.array(me.tri_verts, dtype=np.int64)


def hull(*a):
    return mf.Manifold.batch_hull(list(a))


# ======================= V6-NETZE (Cache) ===========================================================
V6_TEILE = {                                   # Name -> (Ausdruck in v6_druck, Auflösung wie v6_druck.stl)
    "01_tub": ("d.teil_unterteil()", 0.35),
    "02_lid": ("d.teil_deckel()", 0.3),
    "16_innen": ("d.teil_innenhalter()", 0.25),
    "21_lk": ("d.e.part_luftkanal_r12()", 0.2),
}
V6_BEWEGT = {                                  # grob, nur für Prüfung / Bilder (Pan 180 = Grundstellung, Kippen 0)
    "g_tilt": "U(*[P[k] for k in ['head','side','holder','diff','cam3','therm','servo2','pin','lens_w','lens_ir','klotz','star_w','star_ir','lhdeckel','tube'] if k in P])",
    "g_pan": "U(*[P[k] for k in ['turntable','yoke','arm2','horn1','horn2','bearing2'] if k in P])",
    "g_base": "U(*[P[k] for k in ['half_a','half_b','tpu','gasket','cables','feet','servo1','balls'] if k in P])",
    "g_base_rest": "U(*[P[k] for k in ['tpu','cables','feet','servo1','balls'] if k in P])",   # ohne Kammklemme 10 / 11 / 13 (Beta-3 eigen)
    "g_innen": "U(*[P[k] for k in ['cells','x1206','usba','pwrin','xh','x12parts','pi','pi_ports','gpio','cooler','fanplug','fanholder','duct','csi','speaker','hub','pam','pca','wcam','irled','pir','mic','probe'] if k in P])",
}
_SKRIPT = r'''
import os, sys, numpy as np
sys.path.insert(0, %(v6)r); os.chdir(%(v6)r); os.environ["V6_RUNDE"] = "12"
import v6_druck as d
e = d.e
from csg import U
from export import mesh
from decimate import cluster_qem_manifold, cluster_qem
P = e.placed_r3(0.0, 180.0, intern=True) if %(bewegt)r else None
node = %(ausdruck)s
v, f = mesh(node, %(h)r)
if %(bewegt)r:
    v, f, nb = cluster_qem_manifold(v, f, %(h)r * 2.0)
else:
    v, f, nb = cluster_qem_manifold(v, f, 0.8 if %(h)r <= 0.25 else 1.1)
np.savez_compressed(%(ziel)r, v=v, f=f)
'''


def _erzeuge(name, ausdruck, h, bewegt):
    os.makedirs(CACHE, exist_ok=True)
    ziel = os.path.join(CACHE, name + ".npz")
    if not os.path.isfile(ziel):
        print("  v6-Netz", name, "…", flush=True)
        subprocess.run([sys.executable, "-c", _SKRIPT % dict(v6=V6, ausdruck=ausdruck, h=h, ziel=ziel, bewegt=bewegt)], check=True)
    return ziel


_SKRIPT_SG90 = r'''
import os, sys, numpy as np
sys.path.insert(0, %(nach)r)
import kopf_sg90 as k                                       # provisorischer Kopf + Seitendeckel SG90 (Masse des Besitzers)
from export import mesh
from decimate import cluster_qem_manifold
node = k.teil_kopf() if %(was)r == "kopf" else k.teil_sd()
v, f = mesh(node, 0.2)
v, f, nb = cluster_qem_manifold(v, f, 0.8)
np.savez_compressed(%(ziel)r, v=v, f=f)
'''
NACHRUESTEN = os.path.join(Q, "..", "Dokumente", "Nachruesten")


def sg90_netz(was):
    """Kopf («kopf») oder Seitendeckel («sd») für den SG90 in Kipp-Koordinaten (wie kopf_sg90.py, Spezialteile 6.3.6)."""
    os.makedirs(CACHE, exist_ok=True)
    ziel = os.path.join(CACHE, "sg90_%s.npz" % was)
    if not os.path.isfile(ziel):
        print("  SG90-Netz", was, "…", flush=True)
        subprocess.run([sys.executable, "-c", _SKRIPT_SG90 % dict(nach=os.path.normpath(NACHRUESTEN), was=was, ziel=ziel)],
                       check=True, cwd=V6)
    z = np.load(ziel)
    return z["v"], z["f"]


TILT_O = (0.0, 21.45, 48.0)                                 # v6 tilt_o() (Runde 12)


def kipp_nach_welt(v, kippen=0.0, schwenk=0.0):
    """Kipp-Koordinaten -> Unterteil (Grundstellung Pan 180 + schwenk, kippen um die Kippachse)."""
    a = math.radians(kippen)
    c, s_ = math.cos(a), math.sin(a)
    x, y, z = v[:, 0], v[:, 1], v[:, 2]
    xr, zr = c * x + s_ * z, -s_ * x + c * z
    p = np.column_stack([xr + TILT_O[0], y + TILT_O[1], zr + TILT_O[2]])
    b = math.radians(180.0 + schwenk)
    cb, sb = math.cos(b), math.sin(b)
    return np.column_stack([AX + cb * p[:, 0] - sb * p[:, 1], AY + sb * p[:, 0] + cb * p[:, 1], PAN_Z0 + p[:, 2]])


def teil_kopf():
    v, f = sg90_netz("kopf")
    return aus_netz(v, f)


def teil_seitendeckel():
    v, f = sg90_netz("sd")
    return aus_netz(v, f)


def v6_netz(name):
    """v6-Teil als (v, f) in Einbau-Koordinaten (Unterteil-Koordinaten, Kopf in Grundstellung)."""
    if name in V6_TEILE:
        p = _erzeuge(name, V6_TEILE[name][0], V6_TEILE[name][1], False)
    elif name.startswith("i_"):                              # ein einzelnes Teil aus placed_r3 (Innenleben), grob
        p = _erzeuge(name, "P[%r]" % name[2:], 0.5, True)
    else:
        p = _erzeuge(name, V6_BEWEGT[name], 0.7, True)
    z = np.load(p)
    return z["v"], z["f"]


def v6_manifold(name):
    v, f = v6_netz(name)
    m = aus_netz(v, f)
    if m.status() != mf.Error.NoError or m.is_empty():
        raise RuntimeError("v6-Netz nicht geschlossen: " + name)
    return m


# ======================= BAUSTEINE ==================================================================
def keil_wand_y(x0, x1, y_wand, y_aussen, z_oben):
    """45°-Keil (Stütze) von der Wand y_wand bis y_aussen, oben waagrecht bei z_oben, unten 45° (ohne Stützen druckbar)."""
    t = abs(y_aussen - y_wand)
    return _prisma([(y_wand, z_oben - t), (y_aussen, z_oben), (y_wand, z_oben)], x0, x1, "x")


def keil_wand_x(y0, y1, x_wand, x_aussen, z_oben):
    t = abs(x_aussen - x_wand)
    return _prisma([(x_wand, z_oben - t), (x_aussen, z_oben), (x_wand, z_oben)], y0, y1, "y")


def lueftungshaube(seite, x0, x1, fenster_z):
    """Z-Labyrinth aussen: Dach 45° von der Wand nach aussen unten, Aussenplatte senkrecht bis Z_LAB unter das Fenster, Wangen
    an den Enden; unten offen (Unterkante = Tropfkante). seite -1 = linke Wand (aussen -y), +1 = rechte Wand (aussen +y)."""
    zf0, zf1 = fenster_z
    tief = HAUBE_D if seite < 0 else EIN_HAUBE_D
    yw = -WALL if seite < 0 else LY + WALL                      # Aussenfläche der Wand
    s = -1.0 if seite < 0 else 1.0
    zr = zf1 + 1.5 + HAUBE_T * math.sqrt(2) + 0.5              # Dach oben an der Wand (Unterseite 2 mm über dem Fenster)
    zp = zr - tief                                          # Aussenplatte oben (aussen)
    zb = zf0 - Z_LAB                                           # Unterkante
    ya, yi = yw + s * tief, yw + s * (tief - HAUBE_T)    # Aussenplatte aussen / innen
    rein = 0.3                                                 # in die Wand hinein (Verbindung)
    yw_in = yw - s * rein
    aussen = [(yw_in, zr), (ya, zp), (ya, zb), (yi, zb), (yi, zp + HAUBE_T * (math.sqrt(2) - 1)),
              (yw_in, zr - HAUBE_T * math.sqrt(2))]
    dach_platte = _prisma(aussen, x0, x1, "x")
    zk = zb - tief - rein                                   # Beta-3: unten 45° zur Wand, die Platte beginnt nicht in der Luft
    wange_poly = [(yw_in, zr), (ya, zp), (ya, zb), (yw_in, zk)]
    wangen = [_prisma(wange_poly, x0, x0 + HAUBE_T, "x"), _prisma(wange_poly, x1 - HAUBE_T, x1, "x")]
    rippe_poly = [(yw_in, zb + 0.6), (ya, zb + 0.6), (ya, zb), (yw_in, zk)]
    rippen = [_prisma(rippe_poly, xm - HAUBE_RIPPE / 2, xm + HAUBE_RIPPE / 2, "x") for xm in haube_rippen_x(x0, x1)]
    return U(dach_platte, *wangen, *rippen)


def haube_rippen_x(x0, x1):
    """Mitten der 45°-Rippen zwischen den Wangen (Abstand höchstens HAUBE_RIPPE_ABST, gemessen ab Mitte Wange)."""
    a, b = x0 + HAUBE_T / 2, x1 - HAUBE_T / 2
    n = math.ceil((b - a) / HAUBE_RIPPE_ABST - 0.05)           # 15,0 bis 15,7 gilt noch als 15
    return [a + (b - a) * i / n for i in range(1, n)]


def fenster_schnitt(seite, fenster, fz):
    """Fenster durch die Wand + Fensterbank aussen schräg (1,5 mm nach aussen abfallend) + Falz innen für die Gaze."""
    zf0, zf1 = fz
    s = -1.0 if seite < 0 else 1.0
    y_in = 0.0 if seite < 0 else LY
    y_out = -WALL if seite < 0 else LY + WALL
    cut = []
    for x0, x1 in fenster:
        cut.append(B(x0, x1, y_in - s * 1.0, y_out + s * 1.0, zf0, zf1))
        cut.append(_prisma([(y_in - s * 0.3, zf0), (y_out + s * 0.5, zf0 - 1.5), (y_out + s * 0.5, zf0 + 0.01),
                            (y_in - s * 0.3, zf0 + 0.01)], x0, x1, "x"))
    xa = min(a for a, _ in fenster) - GAZE_RAND
    xb = max(b for _, b in fenster) + GAZE_RAND
    cut.append(B(xa, xb, y_in + s * 0.01 - s * 1.0, y_in + s * GAZE_FALZ, zf0 - GAZE_RAND, zf1 + GAZE_RAND))
    return cut


def wand_fuellen(seite, x0, x1, z0, z1):
    """altes v6-Lüftungsfeld zu (Wand neu, bündig) und das alte Regendach aussen weg."""
    if seite < 0:
        fill = B(x0, x1, -WALL - 0.05, 0.05, z0, z1)
        weg = B(x0 - 5, x1 + 5, -WALL - 12, -WALL - 0.06, z0, z1 + 8)
    else:
        fill = B(x0, x1, LY - 0.05, LY + WALL + 0.05, z0, z1)
        weg = B(x0 - 5, x1 + 5, LY + WALL + 0.06, LY + WALL + 12, z0, z1 + 8)
    return fill, weg


# ---------------- Klebehalter K1–K4 fest (aus klebehalter6.py, angepasst: Druck stehend im Unterteil) ----------------
def _kh():
    sys.path.insert(0, V6)
    import klebehalter6 as kh                                  # noqa: E402  (nur lesen; Masse und Teile)
    return kh


def k1_mikrofon():
    """K1 wie klebehalter6 + 45°-Keil unter dem Boden (stehend gedruckt hing der Boden 15 mm frei)."""
    kh = _kh()
    m = kh.teil_mikrofon()
    x0, x1, y0, y1, z0, z1 = kh.MIC
    ya, yb = y0 - kh.LUFT - 2.0, y1 + kh.LUFT + 2.0
    zb = z0 - kh.LUFT - 3.0                                    # Unterseite Boden
    xl = x1 + kh.LUFT + 2.0 + 2.0                              # hinten (Lippe aussen)
    keil = keil_wand_x(ya, yb, -0.3, xl, zb + 0.01)
    ring = mf.Manifold.cylinder(8.6, 13.0, 13.0, 64).rotate([0, 90, 0]).translate([-1.0, kh.IRW[0], kh.IRW[1]])
    return U(m, keil) - ring


def _keil_x_lokal(x_wand, x_aussen, y0, y1, z_oben):
    return keil_wand_x(y0, y1, x_wand, x_aussen, z_oben)


def k2_konsole_usb():
    """K2: Wandplatte + Tablar für die USB-Soundkarte (2 Kabelbinder). Beta-3: Karte und Tablar K2_NACH_HINTEN weiter hinten, damit
    der USB-Stecker frei an der Weitwinkel-Kamera vorbeigeht. Die zwei äusseren Rippen gehen dafür seitlich am Magneten des
    Lautsprechers (Ø 30, bis z 29,5) vorbei tiefer an die Wand und tragen mit 45° bis zur Vorderkante; die mittlere bleibt über dem
    Magneten (z ≥ 31) und trägt bis x 19,6. Davor spannt das Tablar als Brücke, verkürzt durch 45°-Keile an den äusseren Rippen."""
    kh = _kh()
    x0, x1, y0, y1, z0, z1 = kh.HUB
    ya, yb = 84.0, 116.0
    zt = z0 - kh.LUFT
    t = 3.0
    z_unten = 31.0                                             # über dem Lautsprecher (Magnet bis z 29,5)
    x_mitte = t + (zt - t - z_unten) + 1.0                     # so weit trägt die mittlere Rippe
    x_tab = x_mitte + K2_NACH_HINTEN
    br = 2.2                                                   # äussere Rippen: schmal, damit der Lautsprecher darunter hineingeht
    wand = B(0, t, ya, yb, z_unten, zt)
    tablar = B(-0.3, x_tab, ya, yb, zt - t, zt)
    mitte = D(_keil_x_lokal(t - 0.3, x_mitte, (ya + yb) / 2 - 1.5, (ya + yb) / 2 + 1.5, zt - t + 0.01),
              B(-1, 100, ya - 1, yb + 1, -10, z_unten))
    aussen = [_keil_x_lokal(-0.3, x_tab, a, a + br, zt - t + 0.01) for a in (ya, yb - br)]
    huelle = _keil_x_lokal(-0.3, x_tab, ya, yb, zt - t + 0.01) ^ B(x_mitte - 6.0, x_tab, ya, yb, z_unten, zt)
    k = 7.0
    zk = zt - t + 0.01
    keile = [_prisma([(ya + br - 0.1, zk - k), (ya + br - 0.1 + k, zk), (ya + br - 0.1, zk)], 0, x_tab, "x") ^ huelle,
             _prisma([(yb - br + 0.1, zk - k), (yb - br + 0.1 - k, zk), (yb - br + 0.1, zk)], 0, x_tab, "x") ^ huelle]
    body = U(wand, tablar, mitte, *aussen, *keile)
    for xs in (6.5 + K2_NACH_HINTEN, x_tab - 3.0):
        for ys in (90.0, 110.0):
            body = body - B(xs - 1.25, xs + 1.25, ys - 3.0, ys + 3.0, zt - t - 9.0, zt + 1)
    return body, x_tab


# ---------------- Weitwinkel-Kamera (Beta-3) ----------------
def wc_lage(m):
    """Kamera-Koordinaten (x von der Platine nach hinten, Linse nach -x) -> Unterteil."""
    return m.rotate([0, WC_KIPP, 0]).translate(list(WC_LAGE))


def wc_fenster():
    """Fenster: um das Objektiv (Ø 8, bis 5 mm vor der Platine) Ø 9,2, davor Trichter: seitlich 55°, oben 57° (gibt schräg nach
    unten geneigt eine 45°-Decke, druckt ohne Stützen), unten 45°. Blickfeld der Kamera 102° × 67° (diagonal 120°)."""
    r, d0, d1 = 4.6, 4.0, 12.0
    n = 72
    def ring(d, a, o, u):
        t = [2 * math.pi * i / n for i in range(n)]
        return [(-d, a * math.cos(w), (o if math.sin(w) >= 0 else u) * math.sin(w)) for w in t]
    l = d1 - d0
    kegel = mf.Manifold.hull_points(ring(d0, r, r, r) + ring(d1, r + 1.45 * l, r + 1.54 * l, r + 1.0 * l))
    zyl = mf.Manifold.cylinder(d0 + 0.05, r, r, n).rotate([0, -90, 0])
    return wc_lage(U(zyl, kegel))


def wc_umbau(tub):
    """v6-Halterung der Weitwinkel-Kamera (Dome und Fenster nach oben gerichtet) weg, Wand zu, neu: Fenster und 4 Dome mit
    45°-Keil zur Wand, Kernloch M2 von innen (aussen bleibt die Wand zu)."""
    y, z = WC_LAGE[1], WC_LAGE[2]
    tub = D(tub, B(0.0, 12.0, 52.6, 79.4, 46.0, 80.5))         # rechts beginnt der PIR-Halter (y 91,5), links der IR-Ring (y 52,4)
    tub = U(tub, B(-WALL, 0.01, 52.6, 79.4, 47.0, 80.0))
    add, loch = [], []
    halb = B(-1.5, 30.0, -500, 500, -500, 500)
    for dy, dz in WC_LOCH:
        zyl = mf.Manifold.cylinder(9.0, WC_DOM_D / 2, WC_DOM_D / 2, 40).rotate([0, -90, 0]).translate([0, dy, dz])
        dom = wc_lage(zyl) ^ halb
        scheibe = wc_lage(mf.Manifold.cylinder(0.05, WC_DOM_D / 2, WC_DOM_D / 2, 40).rotate([0, -90, 0]).translate([0, dy, dz]))
        b = scheibe.bounding_box()                             # tiefster Punkt vorne -> 45° zur Wand
        fuss = B(-0.5, 0.0, y + dy - 1.6, y + dy + 1.6, b[2] - b[3], b[5])
        add.append(U(dom, hull(scheibe, fuss)))
        loch.append(wc_lage(mf.Manifold.cylinder(9.0, WC_KERN / 2, WC_KERN / 2, 24).rotate([0, -90, 0]).translate([0.5, dy, dz]))
                    ^ B(-1.4, 30.0, -500, 500, -500, 500))
    return D(U(tub, *add), wc_fenster(), *loch)


def k3_tablar_pca():
    """K3: Tablar über dem Auslass, getragen von 3 Rippen 45° an der linken Wand (vorne ab z 17, Mitte und hinten ab z 22: über
    der X1206-Platine). Füsse und Zapfen wie klebehalter6."""
    kh = _kh()
    x0, x1, y0, y1, z0, z1 = kh.PCA
    zt = z0 - 3.0
    t = 2.5
    ty = y1 + 2.0
    lx, ly, ld = K3_LOCH                                       # Beta-3: Loch über der Schraube des Innenhalters
    xr = lx - ld / 2 - 0.2                                     # vordere Rippe bis hier (Beta-2: x 37,5, stand im Weg der Schraube)
    tab = B(xr - 3.0, x1 + 2.5, -0.3, ty, zt - t, zt)
    rippen = [keil_wand_y(xr - 3.0, xr, -0.3, ty, zt - t + 0.01)]               # vorne: vor der X1206 (x < 41)
    for xm in (69.0, 104.75):                                                    # Mitte (Steg im Auslass), hinten
        y_end = (zt - t) - (X12_TOP + 2.0 - 11.0)               # 45°-Linie bei y 11 (Rahmen / X1206) noch 2 mm über der Platine
        rippen.append(keil_wand_y(xm - 1.5, xm + 1.5, -0.3, min(ty, y_end), zt - t + 0.01))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    hl, hw = kh.PCA_HOLES
    pegs, holes = [], []
    for dx in (-hl / 2, hl / 2):
        for dy in (-hw / 2, hw / 2):
            pegs.append(CZ(cx + dx, cy + dy, zt - 0.1, z0, 5.0))
            holes.append(CZ(cx + dx, cy + dy, zt - t - 1, z0 + 1, 2.2))
    holes.append(CZ(lx, ly, zt - t - 1, zt + 1, ld, 64))
    return D(U(tab, *rippen, *pegs), *holes)


def k4_bock_pam():
    return _kh().teil_bock_pam()


def dom_keile():
    """45°-Keile unter den Domen der Deckel-Einsätze (v6: Kegel unten, Besitzer: «zur Wand auslaufen, ohne Support»)."""
    out = []
    z0 = SPLIT - 10.0
    for x, y in LID_SCREWS:
        disc = CZ(x, y, z0 - 0.01, z0 + 0.5, 8.0)
        teile = [disc]
        if y < 10:
            teile.append(B(x - 4, x + 4, -0.6, 0.0, z0 - (y + 4), z0 - (y + 4) + 0.1))
        if y > LY - 10:
            teile.append(B(x - 4, x + 4, LY, LY + 0.6, z0 - (LY - y + 4), z0 - (LY - y + 4) + 0.1))
        if x < 10:
            teile.append(B(-0.6, 0.0, y - 4, y + 4, z0 - (x + 4), z0 - (x + 4) + 0.1))
        if x > LX - 10:
            teile.append(B(LX, LX + 0.6, y - 4, y + 4, z0 - (LX - x + 4), z0 - (LX - x + 4) + 0.1))
        out.append(hull(*teile))
    return out


def tropfleiste_stirn():
    """Tropfleiste über Weitwinkel, IR, PIR, Mikrofon: unten 45°, oben leicht nach aussen fallend, vorne Kante."""
    zw, v = TROPF_Z_WAND, TROPF_VOR
    xw = -WALL + 0.3
    poly = [(xw, zw), (-WALL - v, zw + v), (-WALL - v, zw + v + 0.8), (xw, zw + v + 1.8)]
    leiste = _prisma(poly, TROPF_Y[0], TROPF_Y[1], "y")
    return leiste


def taster_teile():
    """Taster PSW: Bohrung durch die Wand (aussen 45° angesenkt), Führungsrohr innen mit Tropfenform (Spitze unten) und Steg
    bis zum Boden -> ohne Stützen. Tropfnase aussen über der Bohrung."""
    y, z = TASTER_Y, TASTER_Z
    r = TASTER_ROHR_D / 2
    if TASTER_WAND == "hinten":
        xw, xa, s = LX, LX + WALL_REAR, -1.0                   # Wand innen, aussen, Richtung nach innen
    else:
        xw, xa, s = 0.0, -WALL, 1.0
    x_end = xw + s * (TASTER_ABST - TASTER_LUFT)
    xs0, xs1 = sorted((xw - s * 0.3, x_end))
    rohr = U(CX(y, z, xs0, xs1, TASTER_ROHR_D, 40),
             _prisma([(y - r * 0.7071, z - r * 0.7071), (y, z - r * 1.4142), (y + r * 0.7071, z - r * 0.7071), (y, z)], xs0, xs1, "x"),
             B(xs0, xs1, y - 1.0, y + 1.0, ZF - 0.3, z - r * 1.3))
    rb = TASTER_BOHR / 2
    bohr = U(CX(y, z, min(xs0, xa) - 1, max(xs1, xa) + 1, TASTER_BOHR, 32),
             _prisma([(y - rb * 0.7071, z + rb * 0.7071), (y, z + rb * 1.4142), (y + rb * 0.7071, z + rb * 0.7071), (y, z)],
                     min(xs0, xa) - 1, max(xs1, xa) + 1, "x"))
    if s < 0:                                                  # Senkung aussen: Ø 6,2 an der Aussenfläche -> Ø 3,2
        senk = mf.Manifold.cylinder(1.6, rb, rb + 1.5, 40).rotate([0, 90, 0]).translate([xa - 1.5, y, z])
    else:
        senk = mf.Manifold.cylinder(1.6, rb, rb + 1.5, 40).rotate([0, -90, 0]).translate([xa + 1.5, y, z])
    # Tropfnase aussen über der Bohrung (45° unten)
    if TASTER_WAND == "hinten":
        nase = _prisma([(xa - 0.3, z + 5.0), (xa + 3.0, z + 8.3), (xa + 3.0, z + 9.0), (xa - 0.3, z + 10.0)], y - 8, y + 8, "y")
    else:
        nase = _prisma([(xa + 0.3, z + 5.0), (xa - 3.0, z + 8.3), (xa - 3.0, z + 9.0), (xa + 0.3, z + 10.0)], y - 8, y + 8, "y")
    return U(rohr, nase), [bohr, senk]


def rueckwand_teile():
    """Beta-4: Ladebuchse, Kernlöcher der Haube 43, Halter und Öffnung der Lade-LED, Mulde + Schlitz der Folientastatur.
    Ohne Stützen: LED-Halter mit 45°-Keil, alle Löcher rund (Ø ≤ 12) bzw. Brücke 15 mm am Schlitz."""
    xa = LX + WALL_REAR
    y, z = LED_YZ
    r = 4.8
    hals = hull(CX(y, z, LED_ENDE_X, LX + 0.3, 2 * r, 40), B(LX, LX + 0.3, y - 3.0, y + 3.0, z - r - 5.6, z - r))
    nase = _prisma([(xa - 0.3, z + 4.5), (xa + 3.0, z + 7.8), (xa + 3.0, z + 8.5), (xa - 0.3, z + 9.5)], y - 6, y + 6, "y")
    led = [CX(y, z, LED_ENDE_X - 1, xa + 1, LED_BOHR, 40), CX(y, z, LED_ENDE_X - 1, LED_BUND_X, 6.3, 40),
           mf.Manifold.cylinder(0.81, LED_BOHR / 2, LED_BOHR / 2 + 0.8, 40).rotate([0, 90, 0]).translate([xa - 0.8, y, z])]   # Fase für die Dichtung
    by, bz = BUCHSE_YZ
    cut = [CX(by, bz, LX - 1, xa + 1, BUCHSE_D, 64)] + [CX(a, b, LX - 1, xa + 1, 2.5, 24) for a, b in H43_LOCH] + led
    y0, y1, z0, z1 = FOLIE
    l = FOLIE_LUFT
    cut.append(B(xa - FOLIE_TIEF, xa + 1, y0 - l, y1 + l, z0 - l, z1 + l))
    s0, s1, s2, s3 = FOLIE_SCHLITZ
    cut.append(B(LX - 1, xa + 1, s0, s1, s2, s3))
    return U(hals, nase), cut


def ds_tasche_umbau():
    """v6-Tasche (x 8 … 40, Block bis 42) -> x DS_X0 … DS_X1, Block bis DS_X1 + 2; Kabelloch neu bei DS_X1 - 4."""
    x0o, x1o, yo = V6_DS
    fill = [B(DS_X1, x1o + 0.3, yo - DS_W / 2 - 0.3, yo + DS_W / 2 + 0.3, 0.0, DS_TIEF + 0.2),
            B(DS_X1 - 3.0, x1o + 0.3, yo - DS_W / 2 - 2.0, yo + DS_W / 2 + 2.0, DS_TIEF - 0.5, DS_TIEF + 2.0)]
    cut = [B(DS_X1 + 2.0, x1o + 2.6, yo - DS_W / 2 - 2.3, yo + DS_W / 2 + 2.3, ZF + 0.08, DS_TIEF + 2.5),
           CZ(DS_X1 - 4.0, DS_Y, DS_TIEF - 1.0, DS_TIEF + 3.0, 4.5)]
    return fill, cut


# ======================= TEILE ======================================================================
def teil_unterteil(mit_klebe=True):
    tub = v6_manifold("01_tub")
    add, cut = [], []
    # 1 Lüftung: alte Felder zu, alte Regendächer weg
    x0, x1, z0, z1 = V6_OUT
    f, w = wand_fuellen(-1, x0 - 1.0, x1 + 1.0, z0 - 1.0, z1 + 1.0)
    f2, w2 = wand_fuellen(+1, V6_IN[0] - 1.0, V6_IN[1] + 1.0, V6_IN[2] - 1.0, V6_IN[3] + 1.0)
    tub = U(D(tub, w, w2), f, f2)
    add += [lueftungshaube(-1, *AUS_HAUBE_X, AUS_Z), lueftungshaube(+1, *EIN_HAUBE_X, EIN_Z)]
    cut += fenster_schnitt(-1, AUS_FENSTER, AUS_Z) + fenster_schnitt(+1, EIN_FENSTER, EIN_Z)
    # innere Rippe Auslass + Wanne 45° zur Wand + 2 Abläufe Ø2 aus der Wanne unter die Haube
    ry, rt, rz0, rz1 = AUS_RIPPE
    xa, xb = AUS_FENSTER[0][0] - 1.0, AUS_FENSTER[-1][1] + 1.0
    add.append(B(xa, xb, ry, ry + rt, rz0, rz1))
    add.append(_prisma([(-0.3, rz0 - ry - rt - 1.2), (ry + rt, rz0), (ry + rt, rz0 + 1.2), (-0.3, rz0 - ry - rt + 0.4)], xa, xb, "x"))
    add += [B(xa - 1.6, xa, -0.3, ry + rt, rz0 - ry - rt - 1.2, rz1), B(xb, xb + 1.6, -0.3, ry + rt, rz0 - ry - rt - 1.2, rz1)]
    for xd in (xa + 6.0, xb - 6.0):
        cut.append(CY(xd, rz0 - ry - rt + 0.6, -WALL - 1, 0.5, 2.0, 24))
    # Abtropflöcher im Boden + Falz für Gaze
    for x, y in ABTROPF:
        cut += [CZ(x, y, -1, ZF + 1, ABTROPF_D), CZ(x, y, ZF - GAZE_FALZ, ZF + 1, 10.0)]
    # 2 Regen: Tropfleiste Stirnwand
    add.append(tropfleiste_stirn())
    # Beta-3: Weitwinkel-Kamera nach unten
    tub = wc_umbau(tub)
    # 3 Temperaturfühler
    fill, c = ds_tasche_umbau()
    tub = U(tub, *fill)
    cut_ds = c
    # 4 Taster
    t_add, t_cut = taster_teile()
    add.append(t_add)
    # Beta-4: Ladebuchse, Lade-LED, Folientastatur
    r_add, r_cut = rueckwand_teile()
    add.append(r_add)
    # 6 Dome + Klebehalter
    add += dom_keile()
    if mit_klebe:
        k2, _ = k2_konsole_usb()
        add += [k1_mikrofon(), k2, k3_tablar_pca(), k4_bock_pam()]
    # 7 Regenhaube: Befestigung mit Gummiband, keine Dome / Schrauben im Unterteil (Besitzer 14.12.2026 22:21 / 22:23)
    tub = D(tub, *cut_ds)
    tub = U(tub, *add)
    tub = D(tub, *cut, *t_cut, *r_cut)
    # DS-Tasche (unten offen, Käfig) nach allen Anbauten nochmals frei
    tub = D(tub, B(DS_X0, DS_X1, DS_Y - DS_W / 2, DS_Y + DS_W / 2, -1, DS_TIEF))
    # Beta-3 Deckelfuge: Falz über der Trennebene aussen genau auf die Innenwand (v6-Netz steht bis 0,08 vor), an den Domen des
    # Deckels (Ø 8) rundum FUGE frei (v6: 0,25)
    ueber = D(B(-9, LX + 9, -9, LY + 9, SPLIT + 0.03, SPLIT + 4.0), rrechteck(0, LX, 0, LY, SPLIT - 1, SPLIT + 5.0, 3.5))
    return D(tub, ueber, *[CZ(x, y, SPLIT + 0.03, SPLIT + 4.0, 8.0 + 2 * FUGE + 0.2, 64) for x, y in LID_SCREWS])


def rrechteck(x0, x1, y0, y1, z0, z1, r, n=48):
    return hull(*[CZ(x, y, z0, z1, 2 * r, n) for x in (x0 + r, x1 - r) for y in (y0 + r, y1 - r)])


def deckel_fuge():
    """Beta-3: Innenseite des Deckels am Falz (z 86 … 88,5) rundum FUGE zurück; die Dome der 6 Schrauben bleiben."""
    s_ = FUGE + 0.02                                           # 0,02 = Reserve fürs Netz
    ring = rrechteck(-s_, LX + s_, -s_, LY + s_, SPLIT - 1.0, SPLIT + 2.5, 3.5 + s_)
    return D(ring, *[CZ(x, y, SPLIT - 2, SPLIT + 4, 8.0, 64) for x, y in LID_SCREWS])


def teil_deckel():
    """v6-Deckel, Sitz MG90S -> FT90M: Laschen FT_HOCH höher (Tasche unten, Sockel oben innerhalb des Laufrings r 23),
    Löcher auf Lochabstand H, Durchbruch nach B × G."""
    lid = v6_manifold("02_lid")
    A, Bm, Dm, G, H = FT["A"], FT["B"], FT["D"], FT["G"], FT["H"]
    bc = AX - (Bm / 2 - Dm)                                    # Mitte Servo-Körper (Welle auf der Pan-Achse)
    sv_l_mg, sv_off_mg, dl_mg = 22.8, 6.0, 27.8                # v6 (MG90S)
    bc_mg = AX - (sv_l_mg / 2 - sv_off_mg)
    fuell = [CZ(bc_mg + dx, AY, TOPZ - 0.5, LIDTOP + 0.05, FT_LOCH + 0.4, 24) for dx in (-dl_mg / 2, dl_mg / 2)]
    lid = U(lid, *fuell)
    lx0, lx1 = bc - A / 2 - SPIEL, bc + A / 2 + SPIEL
    ly = G / 2 + SPIEL
    sockel = B(lx0 - 1.6, lx1 + 1.6, AY - ly - 1.6, AY + ly + 1.6, LIDTOP - 0.3, LIDTOP + FT_HOCH)
    sockel = D(sockel, D(B(lx0 - 5, lx1 + 5, AY - 30, AY + 30, LIDTOP - 1, LIDTOP + 10), CZ(AX, AY, LIDTOP - 2, LIDTOP + 12, 2 * 23.0 - 0.2, 96)))
    lid = U(lid, sockel)
    cut = [B(lx0, lx1, AY - ly, AY + ly, TOPZ - 1.0, TOPZ + FT_HOCH),                         # Tasche für die Laschen
           B(AX - (Bm - Dm) - SPIEL, AX + Dm + SPIEL, AY - ly, AY + ly, TOPZ - 3, LIDTOP + FT_HOCH + 1)]
    cut += [CZ(bc + dx, AY, TOPZ - 1, LIDTOP + FT_HOCH + 1, FT_LOCH, 24) for dx in (-H / 2, H / 2)]
    import beta7_klemme as bk                                  # Beta-3: Kragen der Kabeldurchführung mit engeren Ecken
    kragen, k_cut = bk.kragen_deckel()
    return D(U(lid, kragen), *cut, *k_cut, deckel_fuge())


def lippen_innenhalter():
    """Beta-3: Ecklippen über der X1206 als Dreieck zwischen den Schenkeln (druckt als Brücke, ohne Stützen) statt 2 × 2 mm.
    Vorne links ist nur bis x 45 Platz (USB-A-Buchse), dafür läuft die Lippe dort am Schenkel entlang; vorne rechts steht die
    RJ45-Buchse des Pi (keine Lippe). Hinten rechts kleiner wegen des Abstandhalters des Pi (123,5 / 118,5)."""
    x0, y0, x1, y1 = X12_X0 - 0.5, X12_Y0 - 0.5, X12_X0 + 85.5, X12_Y0 + 108.5
    z0, z1, e, a = 39.4, 41.0, 0.5, LIPPE_16
    b = a - 1.5
    return [_prisma([(x1 + e, y0 - e), (x1 + e, y0 + a), (x1, y0 + a), (x1 - a, y0), (x1 - a, y0 - e)], z0, z1, "z"),
            _prisma([(x1 + e, y1 + e), (x1 + e, y1 - b), (x1, y1 - b), (x1 - b, y1), (x1 - b, y1 + e)], z0, z1, "z"),
            B(x0 - e, x0 + 1.5, y0 - e, y0 + 10.0, z0, z1)]


def teil_innenhalter():
    m = U(v6_manifold("16_innen"), *lippen_innenhalter())
    x0, x1, y0, y1 = RJ45
    ux0, ux1, uy0, uy1 = USBA_X1206
    sx, sy, _ = K3_LOCH                                        # Beta-3: Platz für Kopf (Ø 5,5) und Schlüssel der Schraube 40/10; der
    # alle vier Eckpfosten standen 1,2 mm im Kopf (schon in v6), es bleiben dort rund 1,7 mm Wand
    m = D(m, *[CZ(x, y, 11.55, 60.0, SCHRAUBE_16_FREI, 48) for x, y in ((sx, sy), (133.0, 10.0), (40.0, 126.0), (133.0, 126.0))])
    return D(m, B(x0 - RJ45_LUFT, x1 + RJ45_LUFT, y0 - RJ45_LUFT, y1 + RJ45_LUFT, X12_TOP + 2.0, 80.0),
             B(ux0 - 1.0, ux1 + 1.0, uy0 - 1.0, uy1 + 1.0, X12_TOP - 0.5, 80.0))


def teil_kaefig():
    """DS18B20-Käfig wie v6 (part_ds_cage), Länge passend zur neuen Tasche (v6: Käfig 56 lang, Tasche 32 – Fund)."""
    tol = 0.3
    plate = B(DS_X0 + tol, DS_X1 - tol, DS_Y - DS_W / 2 + tol, DS_Y + DS_W / 2 - tol, 0.0, 1.6)
    ww = 1.6
    walls = [B(DS_X0 + tol, DS_X1 - tol, yy, yy + ww, 1.6, 4.0) for yy in (DS_Y - DS_W / 2 + tol, DS_Y + DS_W / 2 - tol - ww)]
    cut = [B(x, x + 2.2, DS_Y - DS_W / 2 + 2, DS_Y + DS_W / 2 - 2, -1, 3) for x in np.arange(DS_X0 + 4, DS_X1 - 4, 4.4)]
    return D(U(plate, *walls), *cut)


def teil_regenhaube_klein():
    """Haube 43 über der Ladebuchse (Beta-4; bis Beta-3 ein Platzhalter mit seitlichem Flansch): 27 breit, 30 hoch, 22 tief, unten offen,
    Ausschnitt 14 mm für den geraden Stecker, Tropfkante, oben eine Lasche mit 2 Löchern Ø 3,4 (2 × M3 selbstschneidend in die Kernlöcher Ø 2,5 der Rückwand).
    Seitlich kein Flansch: links wäre er über die Gehäusekante hinaus, rechts sitzt die Lade-LED.
    Koordinaten: Wand bei x 0, Haube nach -x, y 0 = Mitte der Buchse, z 0 = Unterkante."""
    w, h, tief, t = H43["w"], H43["h"], H43["tief"], H43["t"]
    vorn = h - 5.0                                             # Dach fällt 13° nach hinten ab, innen bleiben 23 mm über der Unterkante
    aussen = hull(B(-0.01, 0.0, -w / 2, w / 2, 0, h), B(-tief, -tief + 0.01, -w / 2, w / 2, 0, vorn))
    innen = hull(B(-0.02, 1.0, -w / 2 + t, w / 2 - t, -1, h - t), B(-tief + t, -tief + t + 0.01, -w / 2 + t, w / 2 - t, -1, vorn - t))
    lasche = B(-3.0, 0.0, -w / 2, w / 2, h - t - 1.0, h + H43["lasche"])
    nase = B(-tief, -tief + t, -w / 2, w / 2, -2.0, 0.01)                  # Tropfkante vorne
    cut = [CX(s_ * H43["loch_y"], h + H43["lasche"] / 2, -4, 1, 3.4, 24) for s_ in (-1, 1)]
    cut.append(B(-tief - 1, -tief + t + 1, -7.0, 7.0, -3.0, H43["mitte"] + 6.0))    # Ausschnitt: gerader Stecker bis Ø 12 samt Kabel geht durch
    return D(U(D(aussen, innen), lasche, nase), *cut)


def haube43_am_geraet():
    """Haube 43 an ihrem Platz an der Rückwand (Unterteil-Koordinaten)"""
    return teil_regenhaube_klein().rotate([0, 0, 180]).translate([LX + WALL_REAR, BUCHSE_YZ[0], H43_Z0])


def teil_lampenhalter():
    """Teil 08: Form aus dem v6-Beta-ZIP, in v7 nur anders gedreht (Beta-3: Rückseite unten)."""
    import zipfile
    with zipfile.ZipFile(os.path.join(REPO, "hardware", "gehaeuse_v6_beta", "MoveEye_Gehaeuse_v6_Beta.zip")) as z:
        b = z.read(next(n for n in z.namelist() if "_08_" in n and n.endswith(".stl")))
    d = np.frombuffer(b, np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("c", "<u2")]), offset=84)
    v, f = np.unique(d["v"].reshape(-1, 3), axis=0, return_inverse=True)
    return aus_netz(v, f.reshape(-1, 3))


# ======================= TEILELISTE =================================================================
# Nr: (Name, Funktion, Drehung für den Druck, Anzahl, Material, Stützen, Bemerkung)
TEILE = {
    "01": ("Unterteil", teil_unterteil, [0, 0, 0], 1, "PETG / ASA", "nein", "offen nach oben"),
    "02": ("Deckel_FT90M", teil_deckel, [0, 0, 0], 1, "PETG / ASA", "JA, wie v6 (nur innen unter der Deckelplatte)",
           "Laufring oben; Sitz FT90M"),
    "06": ("Kopf_SG90", teil_kopf, [-90, 0, 0], 1, "PETG / ASA (schwarz)", "nein", "offene Seite unten"),
    "07": ("Seitendeckel_SG90", teil_seitendeckel, [90, 0, 0], 1, "PETG / ASA",
           "JA (unter der Platte, liegt nur auf rund 50 mm² auf)", "Rohr 10 × 1 einkleben"),
    "08": ("Lampenhalter", teil_lampenhalter, [180, 0, 0], 1, "ASA", "nein", "Form wie v6; auf der Rückseite, Linsenfenster oben"),
    "10": ("Kammklemme_Haelfte_A", lambda: __import__("beta7_klemme").teil_klemme(-1), [180, 0, 0], 1, "PETG", "nein",
           "umgedreht; Beta-3: Ecken enger, passt nur zum Deckel 02 und zur Dichtung 13 der Beta-3"),
    "11": ("Kammklemme_Haelfte_B", lambda: __import__("beta7_klemme").teil_klemme(+1), [180, 0, 0], 1, "PETG", "nein",
           "umgedreht; Beta-3: Ecken enger"),
    "13": ("Flachdichtung_TPU", lambda: __import__("beta7_klemme").teil_dichtung(), [0, 0, 0], 1, "TPU 95A", "nein",
           "Beta-3: Ecken passend zu 10 / 11 und zum Kragen des Deckels"),
    "15": ("DS18B20_Kaefig", teil_kaefig, [0, 0, 0], 1, "PETG", "nein", "kürzer, passend zur Tasche"),
    "16": ("Innenhalter_X1206", teil_innenhalter, [0, 0, 0], 1, "PETG", "nein", "Aussparung RJ45; Beta-3: breitere Ecklippen"),
    "34": ("Transporthaube_ohne_Laschen", lambda: __import__("beta7_transport").teil_transporthaube(), [180, 0, 0], 1, "PETG",
           "nein", "wie v6 34 ohne Laschen (Besitzer 14.12. 20:48); Dach unten; Stopfen 35 / TPU 36 aus v6"),
    "42": ("Regenhaube", None, [0, 178, 0], 1, "PETG", "JA (unter den Fingern der Bandhaken und unter der Verstärkung)",
           "Dachfläche unten aufs Bett (umgedreht, 2° gekippt = beta7_haube.DRUCK_DREHUNG)"),
    "43": ("Regenhaube_klein", teil_regenhaube_klein, [0, 90, 0], 1, "PETG / ASA", "nein", "Rückseite (Wandseite) unten; oben Brücke 23 mm"),
    "45": ("Regenhaube_U_Teil_vorne", lambda: __import__("beta7_haube").teil_u_vorne(), [0, -90, 0], 1, "PETG", "nein",
           "auf der Stirnfläche liegend; mit 4 Kunststoffschrauben 3 × 10 an Haube 42 (Besitzer 14.12. 23:26)"),
}
# Einkauf (nur Beta v7, zusätzlich zur v6-Liste): (Anzahl, Teil, Zweck)
EINKAUF_BETA7 = [
    (4, "Kunststoffschraube 3 × 10 (selbstformend für Kunststoff, z. B. PT / Delta PT, Linsen- oder Flachkopf)",
     "U-Teil vorne 45 an Regenhaube 42 (Kernloch Ø 2,5, Besitzer 14.12.2026 23:26)"),
    (15, "Schrauben, die in Beta-2 fehlten: 3 × M3 × 10 Linsenkopf (Seitendeckel 07), 4 × M2 × 4 (Camera Module 3), 2 × M2 × 6 "
         "(Wärmebild), 1 × M3 × 10 (Klemmschraube 08), 5 Servo-Schrauben (liegen den Servos bei)", "Längen Wärmebild und Klemmschraube angenommen"),
    (4, "Abstandhalter M2.5 × 11 mm", "zwischen X1206 und Pi (Beta-4: 7 mm kürzer), Länge und Gewinde ANGENOMMEN"),
    (4, "Schraube M3 × 8", "Innenhalter 16 (statt M3 × 10)"),
]
# unverändert aus v6 (Beta nimmt die v6-Datei): 03, 04, 05, 12, 14, 17, 18, 19, 35–37; entfallen: 20, 21 (Beta-4: SSD-Karte mit Lüftern), 38–41 (fest im
# Unterteil), Spezialteile (Taster-Führung, Kopf + Seitendeckel SG90, Dreh-Servo-Adapter). Taster-Stopfen bleibt (Teil 44).
V6_UEBERNOMMEN = ["03", "04", "05", "12", "14", "17", "18", "19"]


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "netze":
        for n in list(V6_TEILE) + list(V6_BEWEGT):
            v6_netz(n)
        print("ok")
