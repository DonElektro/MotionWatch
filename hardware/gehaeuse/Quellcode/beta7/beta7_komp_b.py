"""MoveEye Gehäuse v7 BETA – Zukaufteile fürs 3D-Modell, Teil B (gehaeuse-2, Punkte 2, 3 und 5): Anschlüsse an Pi und X1206,
Pi- und Servo-Platine mit richtiger Dicke, Schrauben, Gewindeeinsätze, Moosgummi und Kabel. Nur zum Ansehen und Prüfen, keine
Druckteile. Teil A (Sensoren, Ton, Strom, Lüfter, Geplantes): beta7_komp_a.py.

    teile() -> {id: dict(name, stuecke=[(Manifold, "#rrggbb"), …], bezug, art, masse, lage, notiz)}

Koordinaten wie beta7_teile.py (Unterteil, mm), Kopf in Grundstellung. «pi» und «pca» ersetzen die gleichnamigen Teile im Modell
(dort viel zu dünn: cluster_qem fasst mit Zellen von 3 mm Ober- und Unterseite der 1,6 mm dicken Platte zusammen).
Passt etwas nicht, bleibt es an seinem richtigen Platz und steht in der Notiz – nichts wird verschoben, um einen Zusammenstoss
zu verstecken.
"""
import math

import numpy as np
import manifold3d as mf

import beta7_teile as bt

B, CZ, CX, CY, U, D = bt.B, bt.CZ, bt.CX, bt.CY, bt.U, bt.D

STAHL, MESSING = "#c0c4c8", "#c9a24a"
SCHWARZ, WEISS, METALL, BLAU, GOLD = "#1f2226", "#eeeeea", "#b8bcc0", "#2a62c8", "#d8b04a"
PLATINE_PI, PLATINE_PCA = "#2f8a4a", "#3b5bb8"

def _menge(l):
    return U(*l)


# ======================= NORMTEILE (Kopfmasse ISO: Normwerte aus dem Kopf, nicht aus dem Projekt = angenommen) =======
#        Gewinde Ø, Kopf Ø, Kopfhöhe, Schlüsselweite
KOPF = {"M3": (3.0, 5.5, 3.0, 2.5),          # Zylinderkopf ISO 4762 (Senkungen Ø 6,5 im Projekt sind dafür gerechnet)
        "M3L": (3.0, 5.7, 1.65, 2.0),        # Linsenkopf ISO 7380 (1,65 steht in v6_entwurf STERN_KOPF_H)
        "M2": (2.0, 3.8, 2.0, 1.5),
        "M2.5": (2.5, 4.5, 1.8, 1.6),
        "M2S": (2.0, 3.8, 1.4, 1.2),         # Servo-Schraube (liegt dem Servo bei)
        "K3": (3.0, 5.6, 2.5, 2.0)}          # Kunststoffschraube 3 × 10 (beta7_haube.schrauben_modell: Kopf Ø 5,6 × 2,5)
EINSATZ_L, EINSATZ_D = 5.7, 4.2              # M3 × 5,7 (v6_druck INS_L; Loch Ø 4,0, aussen gerändelt etwas grösser: angenommen)


def _richten(m, sitz, richtung):
    """Schraube entlang -z (Kopf oben, Auflage bei z 0) -> Auflage bei «sitz», Schaft zeigt nach «richtung»."""
    r = np.asarray(richtung, float)
    r = r / np.linalg.norm(r)
    a = np.array([0.0, 0.0, -1.0])
    v, c = np.cross(a, r), float(a @ r)
    if c < -0.999999:
        R = np.diag([1.0, -1.0, -1.0])
    else:
        K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
        R = np.eye(3) + K + K @ K / (1.0 + c)
    return m.transform(np.column_stack([R, np.asarray(sitz, float)]))


def schraube(typ, laenge, sitz, richtung, kopf_da=True):
    d, dk, hk, sw = KOPF[typ]
    kopf = mf.Manifold.cylinder(hk, dk / 2, dk / 2 if typ != "M3L" else dk / 2 * 0.62, 12)
    innen = mf.Manifold.cylinder(hk, sw / math.sqrt(3), sw / math.sqrt(3), 6).translate([0, 0, hk * 0.45])
    schaft = mf.Manifold.cylinder(laenge + 0.05, d / 2, d / 2, 10).translate([0, 0, -laenge])
    return _richten((U(kopf, schaft) - innen) if kopf_da else schaft, sitz, richtung)


def einsatz(oben, richtung):
    """Gewindeeinsatz M3 × 5,7, bündig bei «oben», sitzt in «richtung»."""
    m = mf.Manifold.cylinder(EINSATZ_L, EINSATZ_D / 2, EINSATZ_D / 2, 12) - mf.Manifold.cylinder(EINSATZ_L + 2, 1.5, 1.5, 8).translate([0, 0, -1])
    return _richten(m.translate([0, 0, -EINSATZ_L]), oben, richtung)


UNTEN, OBEN, VORNE, HINTEN = (0, 0, -1), (0, 0, 1), (-1, 0, 0), (1, 0, 0)

# ======================= LAGE DER LÖCHER (v6_druck / v6_entwurf / beta7_teile, an den v7-STL nachgemessen) ==========
RAHMEN = [(40.0, 10.0), (133.0, 10.0), (40.0, 126.0), (133.0, 126.0)]                     # Innenhalter 16 (x12_frame_corners)
KLEMME = [(119.5, 40.5), (119.5, 91.5), (152.5, 40.5), (152.5, 91.5)]                     # Kammklemme 10 / 11
TELLER = [(bt.AX + sx * 8.0, bt.AY + sy * yy) for sy in (-1, 1) for yy in (10.0, 18.0) for sx in (-1, 1)]   # 04 / 05 auf 03
PCA = (38.0, 100.5, 16.0, 41.4, 64.0, 65.6)
PCA_LOCH = [(69.25 + sx * 27.95, 28.7 + sy * 9.5) for sx in (-1, 1) for sy in (-1, 1)]
STATIV = (30.0, 55.0)
KIPP_Y, KIPP_Z = bt.AY - bt.TILT_O[1], bt.PAN_Z0 + bt.TILT_O[2]                            # Kippachse (y 44,55 / z 156,3)

SCHRAUBEN = {                                   # Gruppe -> [(Zweck, Typ, Länge, [Sitze], Richtung, Quelle der Länge)]
    "base": [
        ("Deckel 02 auf Unterteil 01", "M3", 10, [(x, y, 92.2) for x, y in bt.LID_SCREWS], UNTEN, "Montage 17"),
        ("Innenhalter 16", "M3", 8, [(x, y, 11.5) for x, y in RAHMEN], UNTEN, "Montage 4"),
        ("Kammklemme 10 / 11", "M3L", 8, [(x, y, 102.3) for x, y in KLEMME], UNTEN, "Montage 16"),
        ("PCA9685 auf K3", "M2.5", 6, [(x, y, PCA[5]) for x, y in PCA_LOCH], UNTEN, "Montage 3 / Einkauf m25x6"),
        ("Dreh-Servo FT90M im Deckel", "M2S", 6, [(20.1, 66.0, 89.0), (48.5, 66.0, 89.0)], OBEN, "liegt dem Servo bei, Länge angenommen"),
    ],
    "pan": [
        ("Bügel 04 / 05 auf Drehteller 03", "M3", 8, [(x, y, 105.3) for x, y in TELLER], OBEN, "Montage 12 / 13"),
        ("Mittelschraube Dreh-Servo", "M2S", 6, [(40.0, 66.0, 104.4)], UNTEN, "liegt dem Servo bei, Länge angenommen"),
    ],
    "tilt": [
        ("Klotz im Lampenhalter 08", "M3", 8, [(60.1, 107.7, 176.35), (60.1, 107.7, 136.35)], VORNE, "Montage 10"),
        ("LED-Sterne auf Klotz (mit Scheibe)", "M3L", 6, [(38.55, 104.7, z) for z in (131.8, 146.8, 165.8, 180.8)], HINTEN, "Montage 10"),
        ("Deckel 19", "M2", 8, [(29.4, 115.2, 191.3), (29.4, 94.0, 191.3), (57.8, 111.8, 191.0)], UNTEN, "Montage 10"),
        ("Seitendeckel 07 am Kopf 06", "M3L", 10, [(44.0, 76.3, 129.85), (44.0, 76.3, 182.8), (29.5, 76.3, 182.8)], (0, -1, 0),
         "LIESMICH v5.1 (M3 × 10 ISO 7380), fehlt in der v7-Montage"),
        ("Camera Module 3", "M2", 4, [(26.0, y, z) for y in (50.55, 71.55) for z in (165.85, 178.35)], VORNE,
         "LIESMICH v5.1 (M2 × 4), fehlt in der v7-Montage"),
        ("Thermal-90", "M2", 6, [(29.6, 66.7, 131.1), (29.6, 66.7, 149.6)], VORNE, "Länge angenommen, fehlt in der v7-Montage"),
        ("Neige-Servo SG90 im Kopf", "M2S", 8, [(40.0, 24.75, 136.9), (40.0, 24.75, 164.4)], (0, -1, 0), "liegt dem Servo bei, Länge angenommen"),
        ("Klemmschraube Rohr im Lampenhalter 08", "M3", 10, [(40.0, 87.1, 171.5)], UNTEN, "Montage 13 nennt keine Länge, 10 angenommen"),
    ],
    "regen": [
        ("U-Teil 45 an Regenhaube 42", "K3", 10, [(77.0, -8.1, 101.0), (87.0, -6.6, 98.0)], (0, 1, 0), "Montage 23"),
        ("U-Teil 45 an Regenhaube 42", "K3", 10, [(77.0, 140.1, 101.0), (87.0, 138.6, 98.0)], (0, -1, 0), "Montage 23"),
    ],
}
EINSAETZE = {
    "base": [("Deckel, im Unterteil", [(x, y, bt.SPLIT) for x, y in bt.LID_SCREWS], UNTEN),
             ("Innenhalter, im Boden", [(x, y, 8.5) for x, y in RAHMEN], UNTEN),
             ("Kammklemme, im Kragen des Deckels", [(x, y, 99.0) for x, y in KLEMME], UNTEN)],
    "pan": [("Boden der Bügel 04 / 05", [(x, y, 107.3) for x, y in TELLER], OBEN)],
}


def weitwinkel_schrauben():
    """4 × M2 × 4 der Weitwinkel-Kamera: mit der Platine 12° nach unten geneigt (Beta-3: beta7_teile.WC_LAGE / WC_KIPP, 1 mm dick)."""
    a = math.radians(bt.WC_KIPP)
    c, s = math.cos(a), math.sin(a)
    out = []
    for dy in (-10.5, 10.5):
        for dz in (7.5, -5.0):
            p = (bt.WC_LAGE[0] + c * 1.0 + s * dz, bt.WC_LAGE[1] + dy, bt.WC_LAGE[2] - s * 1.0 + c * dz)
            out.append(schraube("M2", 4, p, (-c, 0.0, s)))
    return out


# ======================= SCHLÄUCHE UND FLACHKABEL ==================================================================
def _glatt(p, n=5):
    """Catmull-Rom durch die Stützpunkte."""
    p = np.asarray(p, float)
    if len(p) < 3:
        return p
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1:i + 3]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack([out, p[-1]])


def schlauch(p, d, n=6, glatt=4):
    """Rundes Kabel Ø d entlang der Stützpunkte (n Ecken, drehungsarm geführt)."""
    p = _glatt(p, glatt)
    p = p[np.r_[True, np.linalg.norm(np.diff(p, axis=0), axis=1) > 0.05]]
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    u = np.cross(t[0], [0, 0, 1.0] if abs(t[0][2]) < 0.9 else [1.0, 0, 0])
    ringe = []
    for i in range(len(p)):
        u = u - t[i] * (u @ t[i])
        u /= np.linalg.norm(u)
        w = np.cross(t[i], u)
        ringe.append([p[i] + d / 2 * (math.cos(k) * u + math.sin(k) * w) for k in np.arange(n) * 2 * math.pi / n])
    v = np.vstack(ringe + [[p[0]], [p[-1]]])
    m, a, b = len(p), len(p) * n, len(p) * n + 1
    f = []
    for i in range(m - 1):
        for k in range(n):
            q, r = i * n + k, i * n + (k + 1) % n
            f += [(q, r, r + n), (q, r + n, q + n)]
    for k in range(n):
        f += [(a, (k + 1) % n, k), (b, (m - 1) * n + k, (m - 1) * n + (k + 1) % n)]
    man = bt.aus_netz(v, np.array(f))
    return man if man.volume() > 0 else bt.aus_netz(v, np.array(f)[:, ::-1])


def flachkabel(kanten, t=0.4):
    """Flachkabel als Kette dünner Stücke: jede Kante = (Punkt links, Punkt rechts) über die Breite."""
    def stab(k):
        a, b = map(np.asarray, k)
        return U(*[mf.Manifold.cube([t, t, t], True).translate(list(map(float, q))) for q in (a, b)])
    return U(*[mf.Manifold.batch_hull([stab(k0), stab(k1)]) for k0, k1 in zip(kanten, kanten[1:])])


# ======================= PI 5: Hüllen der Stecker (v6_entwurf PI5_OBEN: Zeichnung RP-008347-DS-1 + STEP) =============
PI_O = bt.PI_Z + 1.6
PI5 = {"usbc": (6.80, 15.60, -1.35, 6.00, 3.2), "hdmi0": (22.50, 29.10, -1.70, 6.90, 3.4), "hdmi1": (35.90, 42.50, -1.70, 6.90, 3.4),
       "rtc_bat": (16.96, 20.98, 3.30, 6.20, 4.4), "uart": (29.64, 34.96, 2.30, 5.50, 4.4),
       "cam_disp0": (47.19, 50.15, 0.70, 16.20, 4.1), "cam_disp1": (53.39, 56.31, 0.70, 16.20, 4.1),
       "poe": (59.0, 64.0, 7.0, 12.0, 8.5), "gpio": (7.08, 57.82, 49.96, 54.93, 8.56), "fan_hdr": (65.30, 69.70, 40.30, 47.70, 4.3),
       "pcie_fpc": (1.24, 5.40, 24.74, 35.24, 4.1), "ethernet": (66.37, 88.05, 2.22, 18.22, 13.88),
       "usb3": (70.47, 88.30, 21.74, 36.33, 16.42), "usb2": (70.33, 88.30, 39.67, 54.25, 16.42)}


def _pi_box(k, dz=0.0):
    """Hülle in Unterteil-Koordinaten: Buchsen nach vorne (-x), GPIO links (-y)."""
    a, b, c, d, h = PI5[k]
    return bt.PI_X0 + 85 - b, bt.PI_X0 + 85 - a, bt.PI_Y0 + 56 - d, bt.PI_Y0 + 56 - c, PI_O + dz, PI_O + h


def pi_platine():
    ecken = [CZ(x, y, bt.PI_Z, PI_O, 6.0, 16) for x in (45.0, 124.0) for y in (69.0, 119.0)]
    loch = [CZ(bt.PI_X0 + 85 - xp, bt.PI_Y0 + 56 - yp, bt.PI_Z - 1, PI_O + 1, 2.7, 12) for xp in (3.5, 61.5) for yp in (3.5, 52.5)]
    loch += [CZ(bt.PI_X0 + 85 - xp, bt.PI_Y0 + 56 - yp, bt.PI_Z - 1, PI_O + 1, 3.0, 12) for xp, yp in ((3.5, 9.5), (61.5, 46.5))]
    return bt.hull(*ecken) - U(*loch)


def pca_platine():
    return B(*PCA) - U(*[CZ(x, y, PCA[4] - 1, PCA[5] + 1, 2.5, 12) for x, y in PCA_LOCH])


def pi_buchsen():
    out = []
    for k, farbe in (("usb2", SCHWARZ), ("usb3", BLAU)):
        x0, x1, y0, y1, z0, z1 = _pi_box(k)
        fach = [B(x0 - 1, x0 + 9, y0 + 0.8, y1 - 0.8, z0 + a, z0 + a + 5.4) for a in (1.6, 9.6)]
        out.append((B(x0, x1, y0, y1, z0, z1) - U(*fach), METALL))
        out += [(B(x0 + 0.6, x0 + 9, y0 + 1.6, y1 - 1.6, z0 + a + 3.0, z0 + a + 4.8), farbe) for a in (1.6, 9.6)]
    x0, x1, y0, y1, z0, z1 = _pi_box("ethernet")
    out.append((B(x0, x1, y0, y1, z0, z1) - U(B(x0 - 1, x0 + 10, y0 + 2.2, y1 - 2.2, z0 + 1.6, z0 + 8.6),
                                              B(x0 - 1, x0 + 10, y0 + 5.0, y1 - 5.0, z0 + 8.5, z0 + 11.4)), METALL))
    return out


def _seitenbuchse(k, w, h, farbe=METALL):
    x0, x1, y0, y1, z0, z1 = _pi_box(k)
    m, zm = (x0 + x1) / 2, (z0 + z1) / 2
    return [(B(x0, x1, y0, y1, z0, z1) - B(m - w / 2, m + w / 2, y1 - 5, y1 + 1, zm - h / 2, zm + h / 2), farbe),
            (B(m - w / 2 + 0.8, m + w / 2 - 0.8, y1 - 5, y1 - 0.8, zm - 0.35, zm + 0.35), SCHWARZ)]


def stiftleiste():
    x0, x1, y0, y1, z0, z1 = _pi_box("gpio")
    pins = [B(x0 + 0.95 + 2.54 * i, x0 + 1.6 + 2.54 * i, y0 + a, y0 + a + 0.64, z0 + 2.5, z1) for i in range(20) for a in (0.9, 3.44)]
    return [(B(x0, x1, y0, y1, z0, z0 + 2.54), SCHWARZ), (U(*pins), GOLD)]


def csi_stecker():
    out = []
    for k in ("cam_disp0", "cam_disp1"):
        x0, x1, y0, y1, z0, z1 = _pi_box(k)
        out += [(B(x0, x1, y0, y1, z0, z1 - 1.2), WEISS), (B(x0 + 0.3, x1 - 0.3, y0 + 0.4, y1 - 0.4, z1 - 1.2, z1), SCHWARZ)]
    return out


def pi_kleinstecker():
    return [(B(*_pi_box(k)), f) for k, f in (("uart", WEISS), ("rtc_bat", WEISS), ("poe", SCHWARZ), ("pcie_fpc", SCHWARZ))]


# ======================= X1206 (v6_entwurf internals_r3: Lage aus dem Foto geschätzt) ===============================
def _x(x0, x1, y0, y1, h, dz=0.0):
    return B(bt.X12_X0 + x0, bt.X12_X0 + x1, bt.X12_Y0 + y0, bt.X12_Y0 + y1, bt.X12_TOP + dz, bt.X12_TOP + h)


def x_usba():
    out = []
    for a, b in ((2, 16), (27, 42)):
        m = (a + b) / 2
        out += [(_x(a, b, -2.3, 12, 7) - _x(m - 6.0, m + 6.0, -4, 7, 6.0, 1.0), METALL), (_x(m - 5.4, m + 5.4, -1.6, 7, 5.4, 3.6), BLAU)]
    return out


def x_dc():
    y, z = bt.X12_Y0 + 27.5, bt.X12_TOP + 6.0
    return [(_x(-1.0, 12, 21, 34, 11) - CX(y, z, bt.X12_X0 - 2, bt.X12_X0 + 9, 6.4, 20), SCHWARZ),
            (CX(y, z, bt.X12_X0 - 0.5, bt.X12_X0 + 9.5, 2.1, 10), METALL)]


XH = {"XH-Eingang": (12, 17, 35, 44), "5 V aus 1": (50, 57, 7, 16), "5 V aus 2": (50, 57, 18.5, 27.5), "PSW": (50, 57, 30, 39),
      "PSW (Taster) unten": (75, 82, 27, 36)}


def x_xh():
    out = []
    for a, b, c, d in XH.values():
        laengs = (d - c) >= (b - a)
        innen = _x(a + 0.8, b - 0.8, c + 0.8, d - 0.8, 8, 1.2)
        out.append((_x(a, b, c, d, 6) - innen, WEISS))
        mx, my = (a + b) / 2, (c + d) / 2
        for s in (-1.27, 1.27):
            px, py = (mx, my + s) if laengs else (mx + s, my)
            out.append((_x(px - 0.32, px + 0.32, py - 0.32, py + 0.32, 5.0, 1.0), GOLD))
    out.append((_x(48, 55, 42, 47, 2.5), SCHWARZ))                                # Jumper AUTO POWER ON
    out.append((_x(48.6, 54.4, 43.2, 45.8, 5.0, 2.5), GOLD))
    return out


def pca_stecker():
    """Servo-Leiste 16 × 3 vorne-rechts an der langen Kante, Schraubklemme V+ in der Mitte, Steckleiste 6-polig (I2C) am Ende."""
    x0, x1, y0, y1, _, z = PCA
    leiste = B(x0 + 6.2, x1 - 6.2, y1 - 8.6, y1 - 1.0, z, z + 2.5)
    pins = [B(x0 + 7.8 + 3.09 * i, x0 + 8.4 + 3.09 * i, y1 - 7.8 + 2.54 * j, y1 - 7.2 + 2.54 * j, z + 2.5, z + 8.5) for i in range(16) for j in range(3)]
    return [(leiste, SCHWARZ), (U(*pins), GOLD), (B(x0 + 27, x0 + 35, y0 + 0.5, y0 + 7.5, z, z + 8.5), "#2f7bd0"),
            (B(x0 + 0.6, x0 + 3.1, y0 + 5.5, y0 + 19.9, z, z + 2.5), SCHWARZ)]


# ======================= MOOSGUMMI ================================================================================
def moosgummi():
    """Streifen 8 mm zwischen Platine X1206 (z 31) und Lippe des Innenhalters (z 39,4) an den Ecken, die noch eine Lippe haben."""
    z0, z1 = bt.X12_TOP, 39.4
    def ecke(p):
        return mf.CrossSection([p]).extrude(z1 - z0).translate([0, 0, z0])
    return [B(44.0, 45.0, 14.0, 23.5, z0, z1), ecke([(123.0, 14.0), (129.0, 14.0), (129.0, 20.0)]), ecke([(129.0, 117.5), (129.0, 122.0), (124.5, 122.0)])]


# ======================= KABEL (Stützpunkte; Enden an den Steckern, dazwischen vereinfacht) ==========================
ROT, SW, GELB, GRUEN, ORANGE, GRAU, BRAUN, LILA = "#c03028", "#202020", "#e0b020", "#3a9a4a", "#e08030", "#8a8f94", "#6a4a30", "#7a50a8"
HAKEN = (84.0, 66.0, 105.3)                    # Kabelhaken am Drehteller (R4_LOOP_HOOK 180°, r 44)
KLEMME_Y = {"d4a": 50.0, "d4b": 56.0, "d6": 63.0}


def _versatz(p, d):
    return [tuple(np.add(q, d)) for q in p]


def _kamera_weg():
    """Kamerakabel (flach, 16 breit), Beta-4: vom Stecker am Pi unter der SSD-Karte nach hinten, hinter dem Pi schräg hoch, zur Klemme"""
    zk = PI_O + 4.4
    kx = (_pi_box("cam_disp0")[0] + _pi_box("cam_disp0")[1]) / 2
    q = lambda x, y, z, dy=0.0, dz=0.0: ((x, y - 8 + dy, z - dz), (x, y + 8 - dy, z + dz))
    # am Pi 12 breit (22-poliger Stecker), dann 16; vor dem Abstandhalter der Karte bei (123,5 / 118,5) 6 mm nach links
    return [q(kx, 113.5, zk, 2), q(kx, 113.5, 49.2, 2), q(kx + 0.8, 113.5, 50.6, 2), q(kx + 2.5, 113.2, 51.2, 2), q(112.0, 107.3, 51.2, 0.3), q(128.5, 107.3, 51.2), q(131.0, 107.3, 51.8),
            q(132.4, 107.0, 54.0), q(132.6, 102.0, 61.0, 2.2, 5.4), q(133.2, 84.0, 84.0, 2.2, 5.4), q(134.5, 78.0, 91.0), q(136, 78.0, 94.0), q(136, 78.0, 106)]


KAMERA_WEG = _kamera_weg()


def kamera_laenge():
    """Mittellinie des Kamerakabels im Gehäuse in mm (für die Bilanz in beta7_kabel.py)"""
    m = [(np.asarray(a, float) + np.asarray(b, float)) / 2 for a, b in KAMERA_WEG]
    return float(sum(np.linalg.norm(q - p) for p, q in zip(m, m[1:])))


def kabel():
    K = {}
    x5 = lambda n: (bt.X12_X0 + (XH[n][0] + XH[n][1]) / 2, bt.X12_Y0 + (XH[n][2] + XH[n][3]) / 2, bt.X12_TOP + 7.0)
    # Kopf-Bündel: Klemme -> Deckel -> Haken (v6 loop_points_r4, 190 mm: Überschuss als Bogen auf dem Deckel)
    K["kabel_schlaufe"] = ("Kabelschlaufe Kopf (Spiralband, 190 mm)", "base", "projekt",
        "Weg und Länge aus v6_entwurf loop_points_r4 / Montage 15, Bündel Ø 7 dort angenommen. Steht in Grundstellung, dreht im Modell nicht mit.",
        [(schlauch([HAKEN, (94, 65, 99.5), (97.8, 61.8, 98.0), (99.2, 67, 98.0), (101.6, 78, 98.0), (104, 89.2, 98.0), (107.2, 102.9, 98.0),
                    (108.5, 113, 98.0), (110.1, 115, 98.0), (110.5, 109.5, 98.0), (109.9, 97.2, 98.0), (108.8, 81.7, 98.0), (108, 68, 98.4),
                    (108, 59, 101.5), (113, 56, 107.0), (124, 56, 109.8), (133, 56.5, 109.5), (136, 57, 104.5)], 7.0, 8, 3), SW)])
    unten = [(136, 57, 104), (136, 57, 92), (135, 55, 82), (127, 47, 78)]
    K["kabel_kopf"] = ("Kabel vom Kopf durch die Kammklemme zur Servo-Platine", "base", "angenommen",
        "Montage 15 / 16: durch die Kerben der Kammklemme. Weg darunter zur PCA9685 angenommen (hinter dem X1206 herum).",
        [(schlauch(_versatz(unten, (0, -8, 0)) + [(108, 38, 76), (98, 37, 75)], 3.6), GRAU),
         (schlauch(_versatz(unten, (0, 5, 0)) + [(120, 54, 73), (110, 58, 66), (102, 62, 59.5), (100, 66, 57.3), (100, 69.5, 52)], 3.6), LILA)])
    K["kabel_kopf_innen"] = ("Kabel Kopf bis Haken am Drehteller", "pan", "angenommen",
        "Montage 9 / 15: hinten unten aus dem Schlitz des Kopfs direkt zum Haken. Biegt sich beim Neigen, hier Grundstellung.",
        [(schlauch([(44.5, 49, 133), (51, 50, 133), (57, 54.5, 125), (69, 61.5, 115.5), (79, 65.5, 110), HAKEN], 5.8, 8), SW)])
    K["kabel_lampen"] = ("Litzen der Lampen durchs Rohr in den Kopf", "tilt", "projekt",
        "Montage 10: Rille hinten am Schacht, durchs Rohr (Kippachse) in den Kopf. Litzen Ø 1,6 angenommen.",
        [(schlauch([(57.0, 98.5, z), (57.2, 95.4, (z + 156.3) / 2), (55.5, 92.8, 156.3 + d), (47, 92.3, 156.3 + d), (41, 88, 156.3 + d), (40, 80, 156.3 + d), (40, 67, 156.6 + d),
                    (44.5, 60, 156), (45.8, 52, 147), (44.5, 49, 136)], 1.6), f) for z, d, f in ((160.8, 1.2, ROT), (151.8, -1.2, SW))])
    zk = PI_O + 4.4
    K["kabel_kamera"] = ("Flachkabel Camera Module 3 (Pi bis Kammklemme)", "base", "angenommen",
        "Beta-4: zwischen Pi und SSD-Karte nach hinten, hinter dem Pi schräg hoch zur Kammklemme, rund 125 mm (Beta-3: 120 mm gerade "
        "hoch, dort sitzt jetzt die Karte). Breite 16. Setzt voraus, dass die Karte dort frei ist: an der Karte prüfen.",
        [(flachkabel(KAMERA_WEG), WEISS)])
    kx1 = (_pi_box("cam_disp1")[0] + _pi_box("cam_disp1")[1]) / 2
    K["kabel_weitwinkel"] = ("Flachkabel Weitwinkel-Kamera (CAM1)", "base", "angenommen",
        "bau.json cam1: 200 mm an CAM1. Beta-4: flach zwischen Netzwerkbuchse und SSD-Karte nach vorne, dann über Soundkarte und USB-Stecker zur Kamera.",
        [(flachkabel([((9.7, 55.5, 50), (9.7, 71.5, 50)), ((13.2, 55.5, 49.2), (13.2, 71.5, 49.2)), ((13.8, 55.5, 58), (13.8, 71.5, 58)), ((16, 60, 62.5), (16, 76, 62.5)),
                      ((22, 78, 63.0), (25, 93.5, 63.0)), ((31, 99, 61.5), (32, 115, 61.5)), ((38, 101.5, 59.4), (38, 117.5, 59.4)), ((60, 102.5, 59.4), (60, 115.0, 59.4)), ((69.5, 103.3, 59.0), (69.5, 115.3, 59.0)),
                      ((kx1 - 0.5, 104.0, 57.0), (kx1 - 0.5, 116.0, 57.0)), ((kx1, 107.0, 50), (kx1, 119.0, 50)), ((kx1, 107.5, zk), (kx1, 119.5, zk))]), WEISS)])
    gx = lambda pin: bt.PI_X0 + 85 - (7.08 + 0.95 + 0.32 + 2.54 * ((pin - 1) // 2))           # Pin 1 am Rand mit der microSD (hinten)
    gy = lambda pin: bt.PI_Y0 + 56 - (49.96 + (0.9 + 0.32 if pin % 2 else 3.44 + 0.32))
    g = lambda pin: [(gx(pin), gy(pin), PI_O + 6.5), (gx(pin), gy(pin), PI_O + 12.0), (gx(pin), 63.0, PI_O + 15.2)]   # unter der SSD-Karte links hinaus
    K["kabel_i2c"] = ("I2C und 3,3 V vom Pi zur Servo-Platine", "base", "projekt", "bau.json pca_i2c: Pin 1, 3, 5, 6. Weg angenommen.",
        [(schlauch(g(p) + [(gx(p) - 8, 56, 72 + i), (70 - i, 46, 80 + i), (46, 24 + 2.5 * i, 78), (39.8, 22.5 + 2.54 * i, 69)], 1.4, 5), f)
         for i, (p, f) in enumerate(((1, ROT), (3, GELB), (5, GRUEN), (6, SW)))])
    K["kabel_sensoren"] = ("Kabel zu PIR und Temperaturfühler", "base", "projekt",
        "bau.json pir (Pin 29) und ds18 (Pin 7), je mit Versorgung als ein Bündel. Weg angenommen.",
        [(schlauch(g(29) + [(70, 59, 62), (52, 57, 67), (38, 62, 69), (31, 84, 69.0), (31, 96, 70.5), (28, 100, 70.5), (24, 100, 70)], 2.4), GRAU),
         (schlauch(g(7) + [(104, 58, 60), (70, 54, 45), (40, 48, 42), (36, 30, 24), (33.8, 22, 14)], 2.4), SW)])
    K["kabel_strom5v"] = ("5,1 V vom X1206 zu Servo-Platine und Verstärker", "base", "projekt",
        "bau.json akku_buck / akku_buck2 / pam_strom_x12: XH-Ausgang, Flachsicherung 5 A (fliegend), V+ der PCA9685, PAM8403. Weg angenommen.",
        [(schlauch(_versatz([x5("5 V aus 1"), (99, 30, 46), (102.5, 39, 54), (103.5, 38, 66), (101, 33, 74), (94, 27, 77), (78, 21, 80), (69, 20, 79), (69, 20, 75.2)], (d, 0, 0)), 1.9, 6), f)
         for d, f in ((-1.1, ROT), (1.1, SW))]
        + [(schlauch(_versatz([x5("5 V aus 2"), (92, 38, 46), (60, 46, 44), (36, 42, 42), (27, 40, 39)], (0, d, 0)), 1.6, 6), f) for d, f in ((-1, ROT), (1, SW))])
    K["kabel_laden"] = ("Laden: Buchse hinten, Sicherung, DC-Eingang X1206", "base", "angenommen",
        "bau.json laden / laden3. Buchse in der Bohrfläche hinten (Lage frei wählbar), Eingang vorne am X1206: Weg über den X1206 angenommen, weil die Beine von K3 links an der Wand im Weg stehen.",
        [(schlauch(_versatz([(141, 18, 49), (137, 22, 54), (129, 29, 59), (108, 44, 59), (98, 46, 52), (70, 35, 48.5), (54, 31, 45), (40, 32, 42), (38.5, 38, 38), (39.5, 41.5, 37), (42.5, 41.5, 37)], (0, 0, d)), 2.0, 6), f)
         for d, f in ((-1.1, ROT), (1.1, SW))])
    K["kabel_taster"] = ("Kabel Taster PSW", "base", "angenommen",
        "bau.json psw: XH-Buchse PSW zum Taster 12 mm in der Rückwand (Loch bohrt der Besitzer). In v7 zusätzlich Zahnstocher-Loch zum Taster auf der Platine.",
        [(schlauch(_versatz([x5("PSW (Taster) unten"), (128, 52, 48), (135, 57, 58), (143, 57, 71)], (0, d, 0)), 1.5, 6), f) for d, f in ((-0.9, GELB), (0.9, SW))])
    # Beta-4: Verlängerung mit 5 Adern von der Folientastatur zu Pin 22 / 38 / 40 / 35 (GPIO 25 / 20 / 21 / 19) und Pin 39 (GND)
    ym = (bt.FOLIE_SCHLITZ[0] + bt.FOLIE_SCHLITZ[1]) / 2
    bogen = [(141, ym, 61.5), (140.5, ym + 1, 66), (135, ym + 4, 68), (122, 49, 64), (108, 51, 65), (92, 53, 66)]
    K["kabel_tastatur"] = ("Verlängerung Folientastatur (5 Adern)", "base", "angenommen",
        "Taste 1–4 = GPIO 25 / 20 / 21 / 19 (Pin 22 / 38 / 40 / 35), gemeinsame Leitung an GND (Pin 39) laut LIESMICH. Länge rund 15 cm, Weg angenommen.",
        [(schlauch([(x, y + 2.54 * i - 5.08, z) for x, y, z in bogen[:2]] + [(x, y + 1.1 * i - 2.2, z) for x, y, z in bogen[2:]]
                   + [(gx(p) + (3 if p != 22 else -1), 60.5, 62.0), (gx(p), 65.0, 57.8), (gx(p), gy(p), 55.5), (gx(p), gy(p), PI_O + 6.5)], 1.2, 5), f)
         for i, (p, f) in enumerate(((22, GELB), (38, GRUEN), (40, ORANGE), (35, LILA), (39, SW)))])
    K["kabel_audio"] = ("Ton: Soundkarte, Verstärker, Lautsprecher", "base", "projekt",
        "bau.json pam_in / spk: Klinke zum Eingang, Ausgang L zum Lautsprecher. Weg angenommen.",
        [(schlauch([(21, 116.8, 54.1), (21, 122.5, 53.0), (27, 124, 47.5), (32.5, 117, 42), (33, 100, 41), (33, 78, 41), (28, 60, 40.5), (21, 47.5, 38)], 2.6), SW)]
        + [(schlauch(_versatz([(12, 46, 38), (10, 56, 40), (14, 72, 34), (18, 86, 31.5), (20, 92, 30.5)], (d, 0, 0)), 1.3, 5), f) for d, f in ((-0.8, ROT), (0.8, SW))])
    K["kabel_usb"] = ("USB vom Pi zur Soundkarte und zum Mikrofon", "base", "angenommen",
        "bau.json hub / sound / mic (dort über Hub, der Hub ist nur geplant). Weg angenommen.",
        [(schlauch([(38.6, 93, 56.4), (33.5, 88, 56.0), (31.5, 77, 55.4), (28.5, 69.8, 55.0), (23.5, 68.4, 54.6), (21, 71.6, 54.1)], 3.6), SW),
         (schlauch([(38.6, 75, 56.4), (34, 70, 57.5), (31, 56, 64), (29, 46, 76), (22, 38, 83), (13, 28, 84.5), (6, 21, 83), (6, 20, 78.2)], 3.6), SW)])
    fx = _pi_box("fan_hdr")
    K["kabel_luefter"] = ("Lüfterkabel der SSD-Karte zum FAN-Stecker des Pi", "base", "angenommen",
        "Beta-4: CPU-Lüfter der SSD-Karte an FAN. Ob die Karte so angeschlossen wird, ist offen (Lüfter nach Temperatur: erst mit der Karte in der Hand).",
        [(schlauch([((fx[0] + fx[1]) / 2, (fx[2] + fx[3]) / 2, PI_O + 5), (63, 78.5, 50.5), (76, 79.5, 51.0), (84, 80.0, 54.0), (86, 81.4, 57.5)], 2.2), GRAU)])
    K["kabel_ir"] = ("Kabel IR-Modul vorne", "base", "angenommen", "bau.json ir_breit: PCA9685 Kanal 4 über MOSFET. Weg angenommen, MOSFET hier nicht berücksichtigt.",
        [(schlauch(_versatz([(14, 40, 64), (22, 40, 66), (30, 38, 74), (42, 37, 78), (48, 37, 75)], (0, d, 0)), 1.3, 5), f) for d, f in ((-0.8, ROT), (0.8, SW))])
    return K


# ======================= ALLES ====================================================================================
def teile():
    T = {}

    def neu(id_, name, stuecke, bezug, art, masse, lage, notiz):
        T[id_] = dict(name=name, stuecke=stuecke, bezug=bezug, art=art, masse=masse, lage=lage, notiz=notiz)
    pi_q = "Hülle aus v6_entwurf PI5_OBEN (Zeichnung RP-008347-DS-1 und STEP). Innenform vereinfacht."
    neu("pi", "Raspberry Pi 5", [(pi_platine(), PLATINE_PI)], "base", "verbaut", "projekt", "projekt",
        "1,6 mm wie im Projekt (echt 1,34–1,41 laut v6_entwurf). Beta-4: 7 mm tiefer als v6 (z 42), 11 mm über dem X1206: am Gerät nachmessen.")
    neu("pca", "Servo-Platine PCA9685", [(pca_platine(), PLATINE_PCA)], "base", "verbaut", "projekt", "projekt",
        "62,5 × 25,4 × 1,6, Lochbild 55,9 × 19 (klebehalter6), auf den Zapfen von K3.")
    neu("pca_stecker", "Stiftleisten und Klemme der Servo-Platine", pca_stecker(), "base", "anschluss", "angenommen", "angenommen",
        "Übliche Bauform des Adafruit-815-Boards, im Projekt nicht vermasst. Welche lange Kante zur Wand zeigt, ist offen.")
    neu("pi_ports", "USB 2, USB 3 und Netzwerk am Pi", pi_buchsen(), "base", "anschluss", "datenblatt", "projekt",
        pi_q + " Buchsen stehen 3,3 mm über die Platine (das v6-Modell zeichnete 6 mm nach Foto).")
    neu("pi_usbc", "USB-C am Pi (bleibt frei)", _seitenbuchse("usbc", 7.6, 2.0), "base", "anschluss", "datenblatt", "projekt",
        pi_q + " Strom kommt über die Pogo-Pins des X1206.")
    neu("pi_hdmi", "2 × Micro-HDMI am Pi", _seitenbuchse("hdmi0", 5.6, 2.2) + _seitenbuchse("hdmi1", 5.6, 2.2), "base", "anschluss", "datenblatt", "projekt",
        pi_q + " Zeigen zur rechten Wand, dort 10 mm Platz: ein Stecker geht nur bei ausgebautem Pi.")
    neu("gpio", "Stiftleiste 40-polig am Pi", stiftleiste(), "base", "anschluss", "datenblatt", "projekt", pi_q)
    neu("csi", "Kamera-Anschlüsse CAM/DISP 0 und 1", csi_stecker(), "base", "anschluss", "datenblatt", "projekt", pi_q)
    neu("pi_kleinstecker", "Kleine Stecker am Pi (UART, Uhr, PoE, PCIe)", pi_kleinstecker(), "base", "anschluss", "datenblatt", "projekt",
        pi_q + " Der Lüfterstecker FAN steht schon als «fanplug» im Modell.")
    foto = "Lage und Masse aus v6_entwurf, dort aus einem Foto geschätzt: am Gerät nachmessen."
    neu("usba", "2 × USB-A am X1206", x_usba(), "base", "anschluss", "angenommen", "angenommen", foto + " Ragt 2,3 mm über die Platine.")
    neu("pwrin", "DC-Eingang 5,5 / 2,1 am X1206", x_dc(), "base", "anschluss", "angenommen", "angenommen", foto)
    neu("xh", "XH-Buchsen und Jumper am X1206", x_xh(), "base", "anschluss", "angenommen", "angenommen", foto + " " + " · ".join(XH))
    neu("x12parts", "Spule auf dem X1206", [(_x(23, 35, 33, 44, 6), "#505458")], "base", "anschluss", "angenommen", "angenommen", foto)
    for gr, name in (("base", "Schrauben am Gehäuse"), ("pan", "Schrauben am Drehteller"), ("tilt", "Schrauben am Kopf und Lampenhalter"),
                     ("regen", "Schrauben Regenhaube (4 × 3 × 10)")):
        m = [schraube(t, l, p, r, "LED-Sterne" not in z) for z, t, l, ps, r, _ in SCHRAUBEN[gr] for p in ps]
        st = [(_menge(m), "#8a8f94" if gr == "regen" else STAHL)]
        if gr == "base":
            st.append((_menge(weitwinkel_schrauben()), STAHL))
        text = " · ".join("%d × %s × %g %s (%s)" % (len(ps), {"M3L": "M3 Linse", "M2S": "Servo Ø 2", "K3": "Kunststoff 3"}.get(t, t), l, z, q)
                          for z, t, l, ps, _, q in SCHRAUBEN[gr])
        if gr == "base":
            text += " · 4 × M2 × 4 Weitwinkel-Kamera (Montage 6)"
        if gr == "tilt":
            text += " · Köpfe und Kunststoff-Scheiben der Sternschrauben sind im Teil «klotz» schon gezeichnet, hier nur die Schäfte"
        neu("schrauben_" + gr, name, st, "base" if gr == "regen" else gr, "kleinteil", "angenommen", "projekt",
            text + ". Kopfmasse nach ISO-Norm, nicht im Projekt belegt. Ohne Gewinde gezeichnet.")
    for gr, name in (("base", "Gewindeeinsätze im Unterteil und Deckel (14)"), ("pan", "Gewindeeinsätze in den Bügeln (8)")):
        neu("einsaetze_" + gr, name, [(_menge([einsatz(p, r) for _, ps, r in EINSAETZE[gr] for p in ps]), MESSING)], gr, "kleinteil",
            "projekt", "projekt", "M3 × 5,7 (Einkauf). " + " · ".join("%d × %s" % (len(ps), z) for z, ps, _ in EINSAETZE[gr]) + ". Aussen Ø 4,2 angenommen.")
    neu("stativmutter", "Stativmutter 1/4\" im Boden",
        [(CZ(*STATIV, bt.ZF + 0.2, bt.ZF + 5.7, 11.1 / math.cos(math.pi / 6), 6) - CZ(*STATIV, 0, 12, 6.35, 12), STAHL)], "base", "kleinteil",
        "angenommen", "projekt", "Tasche SW 11,3 aus v6_entwurf. Mutter SW 11,1, Höhe 5,5 angenommen.")
    neu("schraube_stativ", "Rändelschraube 1/4\"-20 × 16 (nur mit Halter)",
        [(U(CZ(*STATIV, -8.0 - 6.0, -8.0, 16.0, 16), CZ(*STATIV, -8.05, 8.0, 6.35, 12)), STAHL)], "base", "kleinteil", "angenommen", "projekt",
        "Einkauf stativ. Gehört zum Halter 18 / 37 und soll mit ihm ein- und ausgeblendet werden. Rändelkopf 16 × 6 angenommen.")
    neu("abstand_pi", "Abstandsbolzen X1206 bis Pi", [(_menge([
        CZ(bt.PI_X0 + 85 - xp, bt.PI_Y0 + 56 - yp, bt.X12_TOP, bt.PI_Z, 5.0, 6) for xp in (3.5, 61.5) for yp in (3.5, 52.5)]), MESSING)],
        "base", "kleinteil", "angenommen", "angenommen",
        "Im Modell 11 mm hoch (Beta-4; Beta-3 18 mm), ANGENOMMEN: die Pogo-Pins des X1206 verlangen am Gerät ein festes Mass, beiliegende Abstandhalter nehmen.")
    neu("moosgummi", "Moosgummi 8 mm auf dem X1206", [(_menge(moosgummi()), "#2e3136")], "base", "kleinteil", "projekt", "projekt",
        "Einkauf 8 mm, zwischen Platine und Lippe des Innenhalters 16. Vorne rechts fehlt die Lippe (Ausschnitt RJ45). Beta-3: hinten links 18 mm² Auflage, hinten rechts 10 mm², vorne links nur 1,0 mm breit (USB-A-Buchse).")
    for k, (name, bezug, lage, notiz, st) in kabel().items():
        neu(k, name, st, bezug, "kabel", "angenommen", lage, notiz)
    return T


if __name__ == "__main__":
    summe = 0
    for k, t in teile().items():
        n = sum(m.num_tri() for m, _ in t["stuecke"])
        summe += n
        g = [m.bounding_box() for m, _ in t["stuecke"]]
        lo, hi = np.min([b[:3] for b in g], 0), np.max([b[3:] for b in g], 0)
        schlecht = [i for i, (m, _) in enumerate(t["stuecke"]) if m.status() != mf.Error.NoError or m.is_empty()]
        print("%-18s %-5s %-9s %-10s %6d  %s  x %.1f … %.1f  y %.1f … %.1f  z %.1f … %.1f %s" % (
            k, t["bezug"], t["art"], t["masse"], n, " × ".join("%.1f" % d for d in hi - lo), lo[0], hi[0], lo[1], hi[1], lo[2], hi[2],
            "DEFEKT %s" % schlecht if schlecht else ""))
    print("Dreiecke gesamt", summe)
