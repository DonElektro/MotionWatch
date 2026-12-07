"""MoveEye Gehäuse v6 – druckreife TEST-Fassung (Beta, NICHT freigegeben, kein Release).

Grundlage: v6_entwurf.py, Stand Runde 8 = Doppelwand-Gabel C (Entscheide des Besitzers bis 01.12.2026). Diese Datei ergänzt
die Details, die zum Drucken fehlen (Gewindeeinsätze, Verschraubung von Arm 2 mit Aussenwand, Kabelhaken am Drehteller, Innenhalter für
X1206 + Pi, Halter Wand / Baum, Halteschrauben der Scheinwerfer, Kamera-Dome der Weitwinkel-Kamera) und legt fest, wie
jedes Teil gedruckt wird. v5.x und alle bestehenden Druckdateien bleiben unverändert.

    python3 v6_druck.py liste                 # Teile, Material, Ausrichtung
    python3 v6_druck.py stl [nr …]            # STL nach ../../Druckdateien_v6_Test/ (lange: Unterteil ca. 10 Min.)
    python3 v6_druck.py platten               # 3MF-Druckplatten aus den STL
    python3 check6.py                         # Prüfungen (Kollision, Wand, Überhang, Passungen, Bauraum)
"""
import math
import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("V6_RUNDE", "12")
import v6_entwurf as e                     # noqa: E402  (setzt auch den Pfad auf Quellcode/)
from csg import *                          # noqa: E402,F401,F403
import csg                                 # noqa: E402
import pantilt as pt                       # noqa: E402
import v5                                  # noqa: E402
import v52                                 # noqa: E402

OUT = os.path.normpath(os.path.join(HERE, "..", "..", "Druckdateien_v6_Test"))

# ======================= NORMTEILE / PASSUNGEN ===========================
INS_D, INS_L, INS_HOLE_L = 4.0, 5.7, 6.7   # Gewindeeinsatz M3 × 5,7 (ruthex): Loch Ø4,0, Tiefe 6,7 (wie v5.3)
M3_FREI, M3_KERN, M2_KERN = 3.4, 2.6, 1.6  # Durchgang M3, Kernloch M3 (selbstschneidend), Kernloch M2
NUT_M3 = 6.4                               # Sechskant M3 über Ecken + Spiel (Mutterfalle)
PRESS = 0.1                                # Pressitz Lager / Stift: Bohrung = Nennmass + 0,1 (gedruckt schrumpft Loch)
SPIEL_STUETZE = 4.6                        # Löcher der Stütze für M3: Ø4,6 -> ±0,6 mm zum Ausrichten beider Lager
FOAM_T = e.HOEHE_RESERVE                   # Moosgummi zwischen Innenhalter und X1206 (gleicht die Reserve aus)


# ======================= 01 UNTERTEIL ====================================
WC_HOLES = [(dy, dz) for dy in (-10.5, 10.5) for dz in (-2.0 + 9.5, -14.5 + 9.5)]   # Camera Module 3 Wide, Löcher zur Linse


def x12_frame_corners():
    x0, y0 = e.R3_X12_X0, e.R3_X12_Y0
    return [(x0 - 4.0, y0 - 4.0), (x0 + 85 + 4.0, y0 - 4.0), (x0 - 4.0, y0 + e.X12_L + 4.0), (x0 + 85 + 4.0, y0 + e.X12_L + 4.0)]


def teil_unterteil():
    """Unterteil Runde 7 + Gewindeeinsätze für den Deckel, 4 Dome mit Einsätzen für den Innenhalter, Dome der Weitwinkel-Kamera."""
    body = e.part_tub_r3()
    add, cut = [], []
    for cx, cy in x12_frame_corners():                                   # Dome Ø9 × 6 für den Innenhalter
        add.append(cyl_z(cx, cy, e.ZF - 0.5, e.ZF + 6.0, 9.0))
        cut.append(cyl_z(cx, cy, e.ZF + 6.0 - INS_HOLE_L + 1.5, e.ZF + 7.0, INS_D))
    wy, wz = e.R3_WC                                                      # Weitwinkel: 4 Dome M2 von der Stirnwand bis an die
    for dy, dz in WC_HOLES:                                               # Platine (diese sitzt 12° geneigt bei x 1, wie der Dummy)
        dome = T([1.0, wy, wz], R([0, e.WC_TILT, 0], cyl_x(dy, dz, -6.0, 0.0, 4.5)))
        hole = T([1.0, wy, wz], R([0, e.WC_TILT, 0], cyl_x(dy, dz, -6.0, 0.5, M2_KERN)))
        add.append(I(dome, box(-1.5, 20.0, -500, 500, -500, 500)))       # in die Wand hinein, aussen bleibt sie zu
        cut.append(I(hole, box(-1.0, 20.0, -500, 500, -500, 500)))
    body = U(body, *add)
    for x, y in e.R3_LID_SCREWS:                                          # Deckel: Einsätze M3 statt selbstschneidend
        cut.append(cyl_z(x, y, e.R3_SPLIT - INS_HOLE_L, e.R3_SPLIT + 1, INS_D))
    return D(body, *cut)


# ======================= 02 DECKEL =======================================
def teil_deckel():
    return e.part_lid_r3()


# ======================= 03 DREHTELLER MIT KABELHAKEN =====================
HOOK_R = e.R4_LOOP_HOOK[1]


def teil_drehteller():
    """Drehteller (pantilt) + Kabelhaken an einem Arm unter dem Rand (Pan-Koordinaten, Winkel 180° = hinten)."""
    a = math.radians(e.R4_LOOP_HOOK[0])
    c, s = math.cos(a), math.sin(a)
    arm = T([0, 0, 0], R([0, 0, e.R4_LOOP_HOOK[0]], box(pt.TT_R - 3.0, HOOK_R + 4.0, -4.0, 4.0, -pt.TT_T, -pt.TT_T + 3.0)))
    ring = T([HOOK_R * c, HOOK_R * s, 0], D(cyl_z(0, 0, -pt.TT_T, -pt.TT_T + 3.0, 10.0), cyl_z(0, 0, -pt.TT_T - 1, 0, 6.0),
                                             R([0, 0, e.R4_LOOP_HOOK[0]], box(2.0, 6.0, -1.2, 1.2, -pt.TT_T - 1, 0))))
    return U(e.turntable_part(), D(arm, cyl_z(HOOK_R * c, HOOK_R * s, -pt.TT_T - 1, 0, 6.0)), ring)


# ======================= 04 GABEL MIT LASCHE, 05 ARM 2 MIT AUSSENWAND (VARIANTE C) =====
TAB, TAB_BOLTS = e.TAB, e.TAB_BOLTS


def teil_gabel():
    """Runde 9: Bügel Teil 2 (rechte Lasche mit Servo-Horn + rechte Bodenhälfte), Pan-Koordinaten.
    Runde 8: Gabel v5 mit Lasche hinten."""
    if e.V6_RUNDE >= 9:
        return e.yoke_part()
    return e.part_yoke_r8()


def _tropfen_y(x, z, y0, y1, d, dach=1.0):
    """Bohrung entlang y, stehend gedruckt: Kreis + 45°-Dach, oben bei r + dach flach abgeschnitten (druckt ohne Stützen)."""
    r = d / 2
    dia = T([x, 0, z], R([0, 45, 0], box(-r, r, y0, y1, -r, r)))
    return U(cyl_y(x, z, y0, y1, d), I(dia, box(x - r, x + r, y0, y1, z, z + r + dach)))


def teil_arm2():
    """Arm 2 (61800-2RS) + Aussenwand (685-2RS) + Steg + Flansch + Klotz in EINEM Teil (Variante C); Lagersitze mit Pressitz
    und Tropfen-Dach (stehend gedruckt), Muttern M3 oben im Klotz."""
    if e.V6_RUNDE >= 9:                     # Runde 9: Bügel Teil 1 (linke + mittlere Lasche, Lagersitze schon im Modell)
        return e.arm2_part()
    a = e.part_arm2_r8()
    y0w, y1w = e._sup_y()
    cut = [_tropfen_y(0, pt.AXZ, -pt.A1 - pt.ARM_T - 1, -pt.A1 + 1, e.BRG_OD + PRESS),
           _tropfen_y(0, pt.AXZ, y0w - 1, y1w + 1, e.BRG2[1] + PRESS)]
    for x, y in TAB_BOLTS:
        cut.append(cyl_z(x, y, e.C_KLOTZ[2] - 3.0, e.C_KLOTZ[2] + 1, NUT_M3, fn=6))
    return D(a, *cut)


def teil_kopf():
    return e.part_head_r3()


def teil_seitendeckel():
    return e.part_sidecover_r2()


# ======================= 08 LAMPENHALTER ==================================
def teil_lampenhalter():
    """Lampenhalter Runde 7 + je 2 Madenschrauben M2 radial (halten Stern + Alu-Scheibe + Kühlkörper im Becher).
    Runde 10: Schacht für den Alu-Klotz (alles im Modell, v6_entwurf.part_schacht_r10)."""
    if e.V6_RUNDE >= 10:
        return e.part_schacht_r10()
    h = e.part_lamp_holder()
    cut = []
    for s in (1, -1):
        c, d, pitch, yaw = e.lamp_dir_r2(s)
        xd = -e.CUP_LEN / 2 + e.LAMP_RING + 1.0                          # Höhe der Alu-Scheibe im Becher
        for a in (60.0, 120.0):                                          # von oben, nicht zur Platte hin
            hole = R([a - 90.0, 0, 0], cyl_z(xd, 0, e.CUP_ID / 2 - 1.0, e.CUP_OD / 2 + 1.0, M2_KERN))
            cut.append(T(c, R([0, pitch, yaw], hole)))
    return D(h, *cut)


def teil_lampendeckel():
    """Runde 10: Deckel des Schachts (klemmt den Klotz, Status-LED + Diffusor)."""
    return e.part_schacht_deckel_r10()


# ======================= 09 STÜTZE (nur Runde 7, entfällt mit Variante C) ======
def teil_stuetze():
    """Stütze Runde 7 mit Anschlussklotz auf der Lasche der Gabel (2 × M3 mit Spiel ±0,6 zum Ausrichten, Muttern oben)
    und Lagerauge für 685-2RS (Pressitz)."""
    s = e.part_support_r7()
    bz1 = e.SUP_BEAM[3]
    conn = box(TAB[0] - 16.0, TAB[1] + 1.5, TAB[2], TAB[3], pt.BASE_T, bz1)     # breiter als in Runde 7 (Schrauben)
    body = U(s, conn)
    cut = []
    for x, y in TAB_BOLTS:
        cut.append(cyl_z(x, y, pt.BASE_T - 1, bz1 + 1, SPIEL_STUETZE))
        cut.append(cyl_z(x, y, bz1 - 3.0, bz1 + 1, NUT_M3 + 1.2, fn=6))     # Mutter oben, mit Spiel (Ausrichten)
    ys0, ys1 = e._sup_y()
    cut.append(cyl_y(0, pt.AXZ, ys0 - 1, ys1 + 1, e.BRG2[1] + PRESS))
    return D(body, *cut)


# ======================= 10 KAMMKLEMME, DICHTUNG ==========================
def teil_klemme(half):
    return e.part_closure_b(half)


def teil_tpu_streifen():
    return e.closure_b_tpu()


def teil_dichtung():
    return e.part_gasket()


def teil_diffusor():
    return v52.part_diffuser()


def teil_kaefig():
    return e.part_ds_cage()


def teil_fuss():
    return v5.part_feet()


# ======================= 16 INNENHALTER X1206 + PI ========================
POST_H = e.X12_H + e.HOEHE_RESERVE + 2.0    # bis über die (angenommene) Platine + Reserve, oben eine Lippe nach innen


def teil_innenhalter():
    """4 Eckpfosten (L-Form) um die X1206-Platine, verbunden durch Leisten links / rechts / hinten (vorne frei: Lautsprecher,
    PWR IN), mit Lippe oben. Zwischen Lippe und Platine Moosgummi (Dicke = HOEHE_RESERVE, wenn der X1206 28 mm hoch ist).
    Lokale Koordinaten = Unterteil (z 0 = Boden aussen); 4 × M3 in die Dome des Unterteils."""
    x0, y0 = e.R3_X12_X0 - 0.5, e.R3_X12_Y0 - 0.5
    x1, y1 = e.R3_X12_X0 + 85 + 0.5, e.R3_X12_Y0 + e.X12_L + 0.5
    zb, zt = e.ZF + 6.0, e.ZF + 0.5 + POST_H
    parts = []
    for (cx, cy), (sx, sy) in zip(x12_frame_corners(), ((-1, -1), (1, -1), (-1, 1), (1, 1))):
        px, py = (x0 if sx < 0 else x1), (y0 if sy < 0 else y1)
        ex0, ex1 = sorted([px, px + sx * 2.4])
        ey0, ey1 = sorted([py, py + sy * 2.4])
        parts.append(box(ex0, ex1, *sorted([py - sy * 10.0, py + sy * 2.4]), zb, zt))       # L-Schenkel
        parts.append(box(*sorted([px - sx * 10.0, px + sx * 2.4]), ey0, ey1, zb, zt))
        parts.append(box(*sorted([px - sx * 2.0, px + sx * 2.4]), *sorted([py - sy * 2.0, py + sy * 2.4]), zt - 1.6, zt))   # Lippe
        parts.append(cyl_z(cx, cy, zb, zb + 3.0, 9.0))                                    # Fuss auf dem Dom
        parts.append(box(*sorted([cx, px + sx * 1.0]), *sorted([cy, py + sy * 1.0]), zb, zb + 3.0))
    for yy in (y0 - 2.4, y1):                                                              # Leisten links / rechts (unten)
        parts.append(box(x0 + 8, x1 - 8, yy, yy + 2.4, zb, zb + 3.0))
    parts.append(box(x1, x1 + 2.4, y0 + 8, y1 - 8, zb, zb + 3.0))                         # hinten
    body = U(*parts)
    cut = [cyl_z(cx, cy, zb - 1, zb + 4, M3_FREI) for cx, cy in x12_frame_corners()]
    return D(body, *cut)


# ======================= 17 HALTER WAND / BAUM ============================
HOLD_T, HOLD_H = 5.0, 50.0


def teil_halter():
    """Halter für Wand und Baum v6: Plattform unter dem Gerät (Füsse in Mulden), Rückwand an der rechten Seite (y+), Schlitze
    für einen Gurt 25 mm, 4 Löcher Ø5, Loch für die Schraube 1/4"-20 in die Stativmutter. Koordinaten = Unterteil."""
    zt, zb = -3.0, -3.0 - HOLD_T
    yp = e.R3_LY + e.R3_WALL + 6.0
    xa, xb = -e.R3_WALL - 4.0, e.R3_LX + e.R3_WALL_REAR + 4.0
    plat = box(xa, xb, -e.R3_WALL - 4.0, yp + 0.01, zb, zt)
    plate = box(xa, xb, yp, yp + HOLD_T, zb, HOLD_H)
    gus = [I(box(x, x + 3.0, yp - 40.0, yp + 0.01, zt - 0.01, zt + 40.0), v5.Plane([0, -1, 1], -(yp - 40.0) + zt)) for x in (xa, xb - 3.0)]
    body = U(plat, plate, *gus)
    cut = [cyl_z(fx, fy, zt - 3.0, zt + 1, 14.8) for fx, fy in e.R3_FEET]
    cut.append(cyl_z(*e.R3_SPK, zb - 1, zt + 1, 42.0))
    cut.append(cyl_z(*e.R3_TRIPOD, zb - 1, zt + 1, 6.8))
    dx0, dx1, dy = e.R3_DS
    cut.append(box(dx0 - 3, dx1 + 3, dy - 9, dy + 9, zb - 1, zt + 1))                  # DS18B20-Käfig: Luft von unten
    for xs in (14.0, 30.0, e.R3_LX - 30.0, e.R3_LX - 14.0):
        cut.append(box(xs - 2.0, xs + 2.0, yp - 1, yp + HOLD_T + 1, 8.0, 36.0))        # Gurtschlitze (Gurt 25 mm)
    for x, z in ((50.0, 8.0), (e.R3_LX - 50.0, 8.0), (50.0, 40.0), (e.R3_LX - 50.0, 40.0)):
        cut.append(cyl_y(x, z, yp - 1, yp + HOLD_T + 1, 5.0))
    return D(body, *cut)


# ======================= TEILELISTE / DRUCK ===============================
# nr: (Name, Funktion, Auflösung mm, Drehung für den Druck, Anzahl, Material, Füllung, Stützen, Bemerkung)
TEILE = {
    "01": ("Unterteil", teil_unterteil, 0.35, [0, 0, 0], 1, "PETG", "15 %, 3 Wände", "nein", "offen nach oben; Rückwand glatt (Bohrfläche)"),
    "02": ("Deckel", teil_deckel, 0.3, [0, 0, 0], 1, "PETG / ASA", "15 %, 3 Wände", "JA (Baumstützen nur innen unter der Deckelplatte)", "Laufring und Kragen oben"),
    "03": ("Drehteller_mit_Mulde", teil_drehteller, 0.2, [0, 0, 0], 1, "PETG", "40 %, 4 Wände", "nein", "Rille + Horn-Tasche unten (kurze Brücken)"),
    "04": ("Buegel_rechts_Servo", teil_gabel, 0.2, [0, -90, 0], 1, "PETG / ASA, nicht PLA", "40 %, 5 Wände", "nein", "liegend auf der Rückseite; Bohrungen mit Tropfen-Dach"),
    "05": ("Buegel_links_Mitte", teil_arm2, 0.2, [0, -90, 0], 1, "PETG / ASA, nicht PLA", "40 %, 5 Wände", "nein", "liegend auf der Rückseite; 61800 + 685 einpressen"),
    "06": ("Kopf_66x64", teil_kopf, 0.2, [-90, 0, 0], 1, "PETG / ASA (schwarz)", "20 %", "nein", "offene Seite unten"),
    "07": ("Seitendeckel_Rohr10", teil_seitendeckel, 0.2, [90, 0, 0], 1, "PETG / ASA", "40 %", "nein", "Rohr 10 × 1 einkleben"),
    "08": (("Lampenhalter", teil_lampenhalter, 0.2, [0, 90, 0], 1, "ASA (Wärme), nicht PLA", "40 %, 4 Wände",
            "nein (Rückwand = Brücke 24,4 über der Tasche; hängt sie durch: Stützen nur in der Tasche)",
            "auf der Vorderseite (Linsenfenster unten); Runde 10: Schacht für den Alu-Klotz") if e.V6_RUNDE >= 10 else
           ("Lampenhalter", teil_lampenhalter, 0.2, [90, 0, 0], 1, "ASA (Wärme), nicht PLA", "40 %, 4 Wände", "JA (nur in den Becherbohrungen)", "Aussenplatte unten")),
    "10": ("Kammklemme_Haelfte_A", lambda: teil_klemme(-1), 0.2, [180, 0, 0], 1, "PETG", "30 %", "nein", "umgedreht"),
    "11": ("Kammklemme_Haelfte_B", lambda: teil_klemme(+1), 0.2, [180, 0, 0], 1, "PETG", "30 %", "nein", "umgedreht"),
    "12": ("Kammklemme_TPU_Streifen", teil_tpu_streifen, 0.15, [0, 0, 0], 1, "TPU 95A", "100 %", "nein", ""),
    "13": ("Flachdichtung_TPU", teil_dichtung, 0.15, [0, 0, 0], 1, "TPU 95A", "100 %", "nein", ""),
    "14": ("Diffusor_LED", teil_diffusor, 0.12, [0, 0, 0], 1, "PETG natur", "100 %", "nein", "wie v5.2"),
    "15": ("DS18B20_Kaefig", teil_kaefig, 0.15, [0, 0, 0], 1, "PETG", "100 %", "nein", ""),
    "16": ("Innenhalter_X1206", teil_innenhalter, 0.25, [0, 0, 0], 1, "PETG", "30 %", "nein", ""),
    "17": ("Fuss_4x", teil_fuss, 0.2, [0, 0, 0], 4, "TPU oder PETG", "100 %", "nein", "wie v5"),
    "18": ("Halter_Wand_Baum", teil_halter, 0.35, [0, 0, 0], 1, "PETG", "25 %, 4 Wände", "nein", "Plattform unten"),
}
if e.V6_RUNDE >= 10:
    TEILE["19"] = ("Lampenhalter_Deckel", teil_lampendeckel, 0.15, [0, 0, 0], 1, "ASA (Wärme), nicht PLA", "40 %, 4 Wände",
                   "JA (Baumstützen unter der Platte, Unterseite verdeckt)", "Zapfen unten; Status-LED + Diffusor oben")

if e.V6_RUNDE >= 12:                       # Runde 12 (Besitzer 07.12.2026): Lüfter 30 × 30 × 7,5 statt Active Cooler
    TEILE["20"] = ("Luefterhalter", e.part_luefterhalter_r12, 0.12, [180, 0, 0], 1, "ASA oder PETG, nicht PLA (Wärme über der CPU)",
                   "100 %", "nein", "umgedreht (Platte auf dem Bett), alle Stifte zeigen nach oben")
    TEILE["21"] = ("Luftkanal", e.part_luftkanal_r12, 0.2, [180, 0, 0], 1, "ASA oder PETG, nicht PLA",
                   "20 %, 3 Wände", "nein (Kanalboden = Brücke 30 mm)", "umgedreht (Dach auf dem Bett)")

# Druckplatten (Bambu Lab X2D, 256 × 256, Vorschlag; Bauraum-Ziel des Besitzers ca. 220 × 220)
PLATTEN = {
    "A_Unterteil": ["01"],
    "B_Deckel": ["02"],
    "C_Kopf_Gabel": ["03", "04", "05", "06", "07", "15"],
    "D_Halter_ASA": ["08", "14"] + (["19"] if e.V6_RUNDE >= 10 else []) + (["20", "21"] if e.V6_RUNDE >= 12 else []),
    "E_Kleinteile_PETG": ["10", "11", "16", "17"],
    "F_TPU": ["12", "13"],
    "G_Halter_Wand_Baum": ["18"],
}


def liste():
    for k, (n, fn, h, rot, cnt, mat, inf, sup, bem) in TEILE.items():
        print(f"{k} {n:28s} ×{cnt}  {mat:24s} Füllung {inf:16s} Stützen {sup:40s} {bem}")


def stl(sel=()):
    import time
    from export import mesh, orient, write_stl
    from decimate import cluster_qem_manifold
    os.makedirs(OUT, exist_ok=True)
    for k, (n, fn, h, rot, cnt, *_rest) in TEILE.items():
        if sel and k not in sel:
            continue
        t0 = time.time()
        node = fn()
        v, f = mesh(node, h)
        v, f, nbad = cluster_qem_manifold(v, f, 0.8 if h <= 0.25 else 1.1)   # gröber vereinfacht: Dateigrösse (Ablage)
        v, f = orient(v, f, rot)
        name = f"MoveEye_v6-Test_{k}_{n}.stl"
        write_stl(os.path.join(OUT, name), v, f)
        ext = v.max(0) - v.min(0)
        print(f"{name}: {len(f)} Dreiecke, offen {nbad}, {ext.round(1)} mm, {time.time() - t0:.0f}s", flush=True)


def _read_stl(fn):
    with open(fn, "rb") as fh:
        fh.read(80)
        n = int(np.frombuffer(fh.read(4), np.uint32)[0])
        dt = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
        arr = np.frombuffer(fh.read(n * 50), dt)
    tri = arr["v"].reshape(-1, 3).astype(np.float64)
    v, inv = np.unique(tri.round(4), axis=0, return_inverse=True)
    return v, inv.reshape(-1, 3)


def platten(bett=(220.0, 220.0), rand=6.0):
    """Einfache Platten-Anordnung (Reihen) aus den STL; schreibt 3MF je Platte."""
    from export import write_3mf
    res = {}
    for pn, ks in PLATTEN.items():
        objs, x, y, rowh = [], -bett[0] / 2 + rand, -bett[1] / 2 + rand, 0.0
        for k in ks:
            n, fn, h, rot, cnt, *_r = TEILE[k]
            v, f = _read_stl(os.path.join(OUT, f"MoveEye_v6-Test_{k}_{n}.stl"))
            ext = v.max(0) - v.min(0)
            for i in range(cnt):
                if x + ext[0] > bett[0] / 2 - rand:
                    x, y, rowh = -bett[0] / 2 + rand, y + rowh + rand, 0.0
                vv = v - v.min(0) + [x, y, 0]
                objs.append((f"{k}_{n}_{i + 1}", vv, f, (0, 0)))
                x += ext[0] + rand
                rowh = max(rowh, ext[1])
        ok = y + rowh <= bett[1] / 2 - rand + 1e-6
        write_3mf(os.path.join(OUT, f"MoveEye_v6-Test_Platte_{pn}.3mf"), objs)
        res[pn] = (ok, round(y + rowh + bett[1] / 2, 1))
        print(pn, "passt" if ok else "ZU GROSS", res[pn][1], "mm belegt (y)")
    return res


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "liste"
    if cmd == "liste":
        liste()
    elif cmd == "stl":
        stl(sys.argv[2:])
    elif cmd == "platten":
        platten()


def bilder(ziel=None):
    """Bilder der wichtigsten Teile (in Druckrichtung) und der Druckplatten (aus den STL) nach ziel."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection
    import concept_render as cr
    ziel = ziel or os.environ.get("V6_OUT", "out_v6_druck")
    cr.COL.setdefault("holder", (0.95, 0.55, 0.15))
    os.makedirs(ziel, exist_ok=True)
    MW = "MoveEye Gehäuse v6 – BETA, ungetestet"
    wahl = ["01", "02", "04", "05", "06", "08", "16", "18"]
    fig = plt.figure(figsize=(16, 9), dpi=100)
    for i, k in enumerate(wahl):
        n, fn, h, rot, cnt, mat, inf, sup, bem = TEILE[k]
        node = R(rot, fn())
        img, proj = cr.render({"holder": node}, [-0.9, -1.1, 0.8], W=420, H=340, zoom=0.95)
        ax = fig.add_axes([(i % 4) * 0.25, 0.5 - (i // 4) * 0.46, 0.25, 0.42]); ax.imshow(img); ax.set_axis_off()
        ax.set_title(f"{k} {n.replace('_', ' ')}\n{mat}, Stützen: {sup.split(' (')[0]}", fontsize=8.5)
    fig.text(0.01, 0.985, "v6 Test: wichtigste Teile in Druckrichtung", fontsize=12, weight="bold", va="top")
    fig.text(0.99, 0.985, MW, fontsize=9, color="#b00", ha="right", va="top")
    fig.savefig(os.path.join(ziel, "v6_Teile_Druckrichtung.png")); plt.close(fig)
    print("Teile", flush=True)
    for pn, ks in PLATTEN.items():
        fig = plt.figure(figsize=(7.5, 8.2), dpi=100)
        ax = fig.add_axes([0.05, 0.12, 0.9, 0.8]); ax.set_aspect("equal")
        ax.add_patch(matplotlib.patches.Rectangle((-128, -128), 256, 256, fc="#f4f4f4", ec="k"))
        ax.add_patch(matplotlib.patches.Rectangle((-110, -110), 220, 220, fc="none", ec="#c00", ls="--"))
        x, y, rowh, rand = -110 + 6, -110 + 6, 0.0, 6.0              # angeordnet im Ziel-Bauraum 220 × 220
        for k in ks:
            n, fn, h, rot, cnt, *_r = TEILE[k]
            v, f = _read_stl(os.path.join(OUT, f"MoveEye_v6-Test_{k}_{n}.stl"))
            ext = v.max(0) - v.min(0)
            for c_ in range(cnt):
                if x + ext[0] > 110 - rand:
                    x, y, rowh = -110 + rand, y + rowh + rand, 0.0
                vv = v - v.min(0) + [x, y, 0]
                sel = np.random.default_rng(0).choice(len(f), min(len(f), 20000), replace=False)
                ax.add_collection(PolyCollection(vv[f[sel]][:, :, :2], fc="#e8892a", ec="none", alpha=0.6))
                ax.text(x + ext[0] / 2, y + ext[1] / 2, k, ha="center", va="center", fontsize=9, weight="bold")
                x += ext[0] + rand; rowh = max(rowh, ext[1])
        ax.set_xlim(-132, 132); ax.set_ylim(-132, 132); ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(f"Platte {pn.replace('_', ' ')} (256 × 256, rot gestrichelt 220 × 220)", fontsize=10)
        fig.text(0.05, 0.07, ", ".join(f"{k} {TEILE[k][0].replace('_', ' ')}" for k in ks), fontsize=8, wrap=True)
        fig.text(0.05, 0.035, "Material: " + " / ".join(sorted({TEILE[k][5] for k in ks})), fontsize=8)
        fig.text(0.99, 0.985, MW, fontsize=8, color="#b00", ha="right", va="top")
        fig.savefig(os.path.join(ziel, f"v6_Platte_{pn}.png")); plt.close(fig)
        print("Platte", pn, flush=True)


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "bilder":
    bilder(sys.argv[2] if len(sys.argv) > 2 else None)
