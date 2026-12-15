"""Vorschaubilder Gehäuse v7 BETA (Gesamtansicht mit / ohne Regenhaube, neue / geänderte Teile, Schnitte).

    python3 beta7_vorschau.py ZIELORDNER
"""
import math
import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                              # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import beta7_teile as bt                                    # noqa: E402
import beta7_haube as bh                                    # noqa: E402
import beta7_bild as rb                                     # noqa: E402
import beta7_pruefen as bp                                  # noqa: E402

TITEL = "MoveEye Gehäuse v7 BETA – Entwurf, nicht gedruckt"
GRAU, HELL, WEISS, ORANGE, BLAU, ROT, GRUEN = (0.62, 0.64, 0.67), (0.75, 0.77, 0.8), (0.93, 0.93, 0.9), (0.91, 0.54, 0.16), \
    (0.35, 0.55, 0.85), (0.85, 0.2, 0.2), (0.3, 0.65, 0.35)
HAUBE = (0.55, 0.7, 0.85)


def vf(m):
    return bt.netz(m)


def speichern(fig, ziel, name):
    fig.text(0.99, 0.01, TITEL, ha="right", va="bottom", fontsize=8, color="#b00")
    p = os.path.join(ziel, name)
    fig.savefig(p, dpi=110)
    plt.close(fig)
    print(" ", p, flush=True)


def bilder_reihe(ziel, name, titel, szenen, unter=None, W=760, H=600):
    n = len(szenen)
    fig = plt.figure(figsize=(W * n / 100 / 1.1, H / 100 + 0.9))
    for i, (teile, az, el, txt, *bb) in enumerate(szenen):
        img = rb.render(teile, az, el, W=W, H=H, bbox=bb[0] if bb else None)
        ax = fig.add_axes([i / n, 0.07, 1 / n, 0.83]); ax.imshow(img); ax.set_axis_off()
        ax.set_title(txt, fontsize=10)
    fig.text(0.01, 0.985, titel, fontsize=13, weight="bold", va="top")
    if unter:
        fig.text(0.01, 0.035, unter, fontsize=8.5, va="bottom", wrap=True)
    speichern(fig, ziel, name)


def main(ziel):
    os.makedirs(ziel, exist_ok=True)
    tub, lid, inn = bt.teil_unterteil(), bt.teil_deckel(), bt.teil_innenhalter()
    haube = bh.teil_regenhaube()
    pan, tilt = bt.v6_manifold("g_pan"), bt.v6_manifold("g_tilt")
    base = bt.v6_manifold("g_base")
    T, L, I_, H_, P_, K_, B_ = vf(tub), vf(lid), vf(inn), vf(haube), vf(pan), vf(tilt), vf(base)
    gesamt_ohne = [(T[0], T[1], GRAU), (L[0], L[1], HELL), (P_[0], P_[1], HELL), (K_[0], K_[1], ORANGE), (B_[0], B_[1], GRAU)]
    gesamt_mit = gesamt_ohne + [(H_[0], H_[1], HAUBE)]
    bb = ([-80, -52, -3], [172, 184, 215])
    bilder_reihe(ziel, "00_Gesamt_ohne_Regenhaube.png", "Gesamtansicht ohne Regenhaube",
                 [(gesamt_ohne, -150, 22, "vorne links", bb), (gesamt_ohne, -30, 22, "vorne rechts", bb),
                  (gesamt_ohne, 60, 25, "hinten rechts", bb)],
                 "Neu: Z-Labyrinth links (Auslass) und rechts (Einlass, gleiche Stelle wie v6), Tropfleiste über der Stirnwand, "
                 "Tropfnase über dem Taster (Rückwand). Kopf SG90 / FT90M, Bügel, Lampen wie v6.")
    bbh = ([-80, -55, -3], [172, 187, 248])                  # mit Haube (Dach bis z 242)
    bilder_reihe(ziel, "01_Gesamt_mit_Regenhaube.png", "Gesamtansicht mit Regenhaube (Teil 42, nach Skizze A)",
                 [(gesamt_mit, -150, 22, "vorne links", bbh), (gesamt_mit, -30, 22, "vorne rechts", bbh),
                  (gesamt_mit, 40, 30, "hinten rechts", bbh)],
                 "Nach Skizze A: Dachrand rundum 115 mm um die Drehachse, hinten 5 mm über das Unterteil; vorne / seitlich offen "
                 "(vor x 68), hinten grosser Bogen. Dachkante ca. 20 mm über dem Kopf (Skizze 14.12. 21:29). "
                 "Befestigung: Gummiband quer übers Dach (Rille x 75–85), keine Schrauben.")
    # Schnitt: Haube in der Mitte (y = Achse) aufgeschnitten, Kopf in Grenzstellungen
    halb = haube - bt.B(-200, 300, bt.AY, 400, -10, 400)
    Hh = vf(halb)
    sz = []
    for s, k, txt in ((0, 0, "Grundstellung"), (45, 20, "Schwenken 45°, Neigen +20°"), (-45, -20, "Schwenken −45°, Neigen −20°")):
        mv = bp.bewegt(k, s)
        Mv = vf(mv)
        sz.append(([(T[0], T[1], GRAU), (L[0], L[1], HELL), (Mv[0], Mv[1], ORANGE), (Hh[0], Hh[1], HAUBE)], 90, 8, txt, bbh))
    bilder_reihe(ziel, "02_Regenhaube_Schnitt_Bewegung.png", "Regenhaube aufgeschnitten (von links): Kopf frei bis ±45° / ±20°",
                 sz, "Gerechnet (beta7_pruefen.py, Teil B / D): Kopf, Bügel, Lampen berühren die Haube nie; Sichtkegel von Kamera und "
                     "Wärmebild bei ±45° / −20 … +5° frei (Lampe weiss oben leicht angeschnitten). Ohne Haube: FT90M ±140°, Neigen ±70° wie v6.")
    # Regenhaube allein + Druckrichtung
    hd = bp.druck_lage(haube, bh.DRUCK_DREHUNG); Hd = vf(hd)
    bilder_reihe(ziel, "03_Regenhaube_Teil_42.png", "Teil 42 Regenhaube – Ansichten und Druckrichtung",
                 [([(H_[0], H_[1], HAUBE)], 180, 0, "vorne"), ([(H_[0], H_[1], HAUBE)], 90, 0, "Seite (vorne rechts)"),
                  ([(H_[0], H_[1], HAUBE)], -90, 89, "von oben"), ([(Hd[0], Hd[1], HAUBE)], -120, 30, "Druck: Dachfläche unten, ohne Stützen")],
                 "PETG / ASA, Wand 2,4 mm. Druck umgedreht, die ebene Dachfläche (2° nach hinten geneigt) liegt auf dem Bett; "
                 "alle anderen Flächen ≥ 45° (Massen und Überhang: beta7_pruefen.py).")
    # Unterteil
    bilder_reihe(ziel, "04_Unterteil_01.png", "Teil 01 Unterteil (Beta)",
                 [([(T[0], T[1], GRAU)], -140, 25, "vorne links: Tropfleiste, Auslass links"),
                  ([(T[0], T[1], GRAU)], 40, 25, "hinten rechts: Einlass, Taster"),
                  ([(T[0], T[1], GRAU)], -60, 62, "innen: K1–K4, Rippen, Dome")],
                 "K1 Mikrofon-Rahmen, K2 Konsole USB-Soundkarte, K3 Tablar PCA9685, K4 Bock PAM8403 fest; Dome der Deckel-Einsätze mit "
                 "45°-Keil; DS18B20-Tasche kürzer (x 8–35); Taster-Rohr an der Rückwand; Abtropflöcher Ø 4 mit Gaze-Falz.")
    # Detail Lüftung: Schnitte quer durch die Wände
    fig, axs = plt.subplots(1, 3, figsize=(15, 5.6))
    for ax, (x, titel_, ylim) in zip(axs, ((60.0, "Auslass links (Schnitt x 60)", (-14, 16)), (95.0, "Einlass rechts (Schnitt x 95)", (118, 148)),
                                            (40.0, "Stirnwand: Tropfleiste (Schnitt y 40)", None))):
        if ylim is None:
            poly = bt._perm(tub, (0, 2, 1)).slice(40.0).to_polygons()
            for pg in poly:
                pg = np.array(pg); ax.fill(pg[:, 0], pg[:, 1], color="#9aa0a6", ec="k", lw=0.6)
            ax.set_xlim(-12, 25); ax.set_ylim(55, 92)
        else:
            m2 = bt._perm(tub, (1, 2, 0))                # (x, y, z) -> (y, z, x): Schnitt bei x
            poly = m2.slice(x).to_polygons()
            for pg in poly:
                pg = np.array(pg); ax.fill(pg[:, 0], pg[:, 1], color="#9aa0a6", ec="k", lw=0.6)
            ax.set_xlim(*ylim); ax.set_ylim(30, 90)
        ax.set_aspect("equal"); ax.set_title(titel_); ax.grid(alpha=0.3)
    axs[0].annotate("Gaze (innen eingeklebt)", (0.3, 50), (5, 70), arrowprops=dict(arrowstyle="->"), fontsize=9)
    axs[0].annotate("Rippe innen + Wanne", (3.5, 46), (6, 36), arrowprops=dict(arrowstyle="->"), fontsize=9)
    axs[0].annotate("Haube: unten offen\n(Unterkante = Tropfkante)", (-9.5, 40), (-13.5, 32.5), arrowprops=dict(arrowstyle="->"), fontsize=9)
    axs[1].annotate("Luftkanal 21 (v6)\nschliesst innen an", (131, 72), (119, 82), arrowprops=dict(arrowstyle="->"), fontsize=9)
    axs[0].set_xlabel("y (mm, aussen links)"); axs[1].set_xlabel("y (mm, aussen rechts)"); axs[2].set_xlabel("x (mm, aussen links)")
    fig.suptitle("Z-Labyrinth (Skizze 1): Luft aussen nach unten offen, innen hoch – Schnitte durch das Unterteil", fontsize=12)
    speichern(fig, ziel, "05_Lueftung_Schnitte.png")
    # Deckel FT90M
    lid6 = bt.v6_manifold("02_lid")
    L6 = vf(lid6)
    cut_bb = ([0, 30, 85], [80, 102, 102])
    bilder_reihe(ziel, "06_Deckel_02_FT90M.png", "Teil 02 Deckel: Sitz FT90M (Laschen 2,5 mm höher – Dreh-Adapter entfällt)",
                 [([(L6[0], L6[1], HELL)], -120, 35, "v6 (MG90S)", cut_bb), ([(L[0], L[1], HELL)], -120, 35, "Beta: Sockel oben", cut_bb),
                  ([(L[0], L[1], HELL)], -120, -40, "Beta von unten: Tasche für die Laschen", cut_bb)],
                 "FT90M: A 32,5 · B 23,4 · C 19 · D ~6 · E 28,5 · G 12,3 · H 28,4 (Besitzer 13.12.). Welle über Lasche 9,5 statt "
                 "~12,6 (MG90S) -> Laschen 2,5 höher: Tasche 2,5 tief unten, Sockel 2,5 hoch oben (innerhalb Laufring r 23).")
    # Kopf + Seitendeckel SG90, Innenhalter, Käfig, kleine Haube
    K, S = vf(bt.teil_kopf()), vf(bt.teil_seitendeckel())
    bilder_reihe(ziel, "07_Kopf_06_Seitendeckel_07_SG90.png", "Teile 06 Kopf + 07 Seitendeckel für SG90 (aus den provisorischen Teilen)",
                 [([(K[0], K[1], ORANGE)], -40, 20, "Kopf 06 SG90"), ([(K[0], K[1], ORANGE)], 60, 10, "Kopf: Servo-Sitz (Seite)"),
                  ([(S[0], S[1], ORANGE)], 60, 20, "Seitendeckel 07 SG90")],
                 "SG90: A 32,4 · B 23,4 · C 20 · D 6 · E 31,3 · G 12 · H 27,5. Luft 0,5, Schlüsselloch, Kernlöcher Ø 1,6 auf H, "
                 "Stempel −0,7 (wie Spezialteile 6.3.6). Bügel 04 / 05 bleiben wie v6.")
    I6 = vf(bt.v6_manifold("16_innen"))
    pp = vf(bt.v6_manifold("i_pi_ports")); ub = vf(bt.v6_manifold("i_usba")); x12 = vf(bt.v6_manifold("i_x1206"))
    ibb = ([30, 0, 0], [140, 135, 70])
    bilder_reihe(ziel, "08_Innenhalter_16.png", "Teil 16 Innenhalter X1206: Aussparungen RJ45 (Pi) und USB-A (X1206)",
                 [([(I6[0], I6[1], WEISS), (pp[0], pp[1], BLAU), (ub[0], ub[1], GRUEN), (x12[0], x12[1], (0.2, 0.45, 0.25))], -130, 35, "v6", ibb),
                  ([(I_[0], I_[1], WEISS), (pp[0], pp[1], BLAU), (ub[0], ub[1], GRUEN), (x12[0], x12[1], (0.2, 0.45, 0.25))], -130, 35, "Beta", ibb)],
                 "Vorne rechts (RJ45 des Pi) und vorne links (USB-A der X1206): Ecke oberhalb X1206 + 2 mm frei (Foto 2 / 3). "
                 "Halt: die zwei hinteren Ecken + Lippe vorne links aussen + Moosgummi.")
    C, RK = vf(bt.teil_kaefig()), vf(bt.teil_regenhaube_klein())
    tbb = ([0, 5, -1], [45, 40, 16])
    bilder_reihe(ziel, "09_Kleinteile_15_43.png", "Teil 15 Käfig DS18B20 (kürzer) · Teil 43 Regenhaube klein (Platzhalter)",
                 [([(T[0], T[1], GRAU), (C[0], C[1], ORANGE)], -120, -35, "Tasche + Käfig von unten", tbb),
                  ([(RK[0], RK[1], HAUBE)], -150, 20, "Regenhaube klein: vorne"), ([(RK[0], RK[1], HAUBE)], -110, -30, "von unten (offen)")],
                 "DS18B20-Tasche x 8–35 statt 8–40: der Block stiess an die Rahmen-Ecke (Foto 3, «schwarzes Teil»). Käfig v6 war 56 lang "
                 "für eine 32er-Tasche (Fund) – jetzt 26,4. Regenhaube klein: nur Platzhalter (34 × 30 × 22, Details später).")
    print("fertig")


# ---------------- Regenhaube 42: Ansichten, Sichtkegel, Vergleich mit Skizze A ----------------
def _projektion(bbox, azim, elev, W, H, rand=0.06):
    """gleiche Abbildung wie beta7_bild.render (mit festem bbox) -> Funktion 3D -> Pixel"""
    d, right, up = rb.kamera(azim, elev)
    lo, hi = np.array(bbox[0]), np.array(bbox[1])
    ecken = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
    u, w = ecken @ right, ecken @ up
    s = min((W * (1 - 2 * rand)) / np.ptp(u), (H * (1 - 2 * rand)) / np.ptp(w))
    cu, cw = (u.max() + u.min()) / 2, (w.max() + w.min()) / 2
    return lambda p: ((np.asarray(p) @ right - cu) * s + W / 2, H / 2 - (np.asarray(p) @ up - cw) * s)


KEGEL_FARBEN = {"Kamera": "#0060d0", "Wärmebild": "#c000c0", "Lampe weiss": "#d09000", "Lampe IR": "#a03030"}


def _kegel_linien(ax, proj, name, schwenk, neigen, laenge=260.0):
    (x, y, z), (h, v), ap = bh.SENSOREN[name]
    th, tv = math.tan(math.radians(h / 2)), math.tan(math.radians(v / 2))
    ecken = [(x + laenge, y + sy * laenge * th, z + sz * laenge * tv) for sy, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    w = bt.kipp_nach_welt(np.array([(x, y, z)] + ecken), -neigen, schwenk)
    px, py = proj(w)
    col = KEGEL_FARBEN[name]
    for i in range(1, 5):
        ax.plot([px[0], px[i]], [py[0], py[i]], color=col, lw=1.1)
    ax.plot(list(px[1:]) + [px[1]], list(py[1:]) + [py[1]], color=col, lw=0.8, ls="--")


def haube_bilder(ziel, skizze=None, vergleich=None):
    """Einzelbilder der neuen Haube (Vorne, Seite, Oben, Schräg, Druckrichtung, Sichtkegel) und Vergleich mit Skizze A."""
    os.makedirs(ziel, exist_ok=True)
    haube = bh.teil_regenhaube()
    tub, lid = bt.v6_manifold("01_tub"), bt.v6_manifold("02_lid")
    H_, T, L = vf(haube), vf(tub), vf(lid)
    grund = vf(bp.bewegt(0, 0))
    Bd = vf(bh.band_modell()[0])                              # Gummiband (straff, schwarz)
    BAND = (0.12, 0.12, 0.12)
    Ut, Sc = vf(bh.teil_u_vorne()), vf(bh.schrauben_modell())  # U-Teil vorne 45 (grün), Schrauben
    UF, SF = (0.2, 0.65, 0.35), (0.25, 0.25, 0.25)
    szene = [(T[0], T[1], GRAU), (L[0], L[1], HELL), (grund[0], grund[1], ORANGE), (H_[0], H_[1], HAUBE), (Bd[0], Bd[1], BAND),
             (Ut[0], Ut[1], UF), (Sc[0], Sc[1], SF)]
    bb = ([-80, -55, -3], [172, 187, 248])
    W, Hh = 900, 900
    pfade = {}
    for name, az, el, titel in (("Haube_vorne.png", 180, 0, "Vorne"), ("Haube_seite.png", 90, 0, "Seite links (vorne rechts, wie Skizze A)"),
                                ("Haube_seite_rechts.png", -90, 0, "Seite rechts (vorne links)"),
                                ("Haube_hinten.png", 0, 0, "Hinten"), ("Haube_oben.png", 0, 89.5, "Oben"),
                                ("Haube_schraeg.png", 145, 22, "Schräg vorne"), ("Haube_schraeg_hinten.png", 40, 22, "Schräg hinten")):
        img = rb.render(szene, az, el, W=W, H=Hh, bbox=bb)
        fig = plt.figure(figsize=(W / 100, Hh / 100 + 0.6))
        ax = fig.add_axes([0, 0.02, 1, 0.9]); ax.imshow(img); ax.set_axis_off()
        fig.text(0.02, 0.97, "Regenhaube 42 neu – " + titel, fontsize=13, weight="bold", va="top")
        speichern(fig, ziel, name); pfade[name] = os.path.join(ziel, name)
    # Druckrichtung
    hd = bp.druck_lage(haube, bh.DRUCK_DREHUNG); Hd = vf(hd)
    lo = hd.bounding_box()
    img = rb.render([(Hd[0], Hd[1], HAUBE)], -120, 25, W=W, H=Hh)
    fig = plt.figure(figsize=(W / 100, Hh / 100 + 0.6))
    ax = fig.add_axes([0, 0.02, 1, 0.9]); ax.imshow(img); ax.set_axis_off()
    fig.text(0.02, 0.97, "Druckrichtung: Dachfläche unten auf dem Bett (umgedreht), ohne Stützen", fontsize=13, weight="bold", va="top")
    fig.text(0.02, 0.93, "Druckraum %.1f × %.1f × %.1f mm (Bambu X2D 256 × 256 × 260)" % (lo[3] - lo[0], lo[4] - lo[1], lo[5] - lo[2]), fontsize=10, va="top")
    speichern(fig, ziel, "Haube_druckrichtung.png"); pfade["Haube_druckrichtung.png"] = os.path.join(ziel, "Haube_druckrichtung.png")
    # Ansicht von unten / innen: 6 Auflagen (rot) und Gummiband
    Af = vf(bh.alle_auflagen())
    img = rb.render([(H_[0], H_[1], HAUBE), (Ut[0], Ut[1], UF), (Af[0], Af[1], (0.85, 0.15, 0.15)), (Bd[0], Bd[1], BAND),
                     (Sc[0], Sc[1], SF)], -150, -55, W=W, H=Hh, bbox=([-80, -55, -3], [172, 187, 248]))
    fig = plt.figure(figsize=(W / 100, Hh / 100 + 0.6))
    ax = fig.add_axes([0, 0.02, 1, 0.9]); ax.imshow(img); ax.set_axis_off()
    fig.text(0.02, 0.97, "Von unten / innen (ohne Gehäuse): 6 Auflagen rot, Gummiband schwarz (in den Bandhaken)", fontsize=13, weight="bold", va="top")
    fig.text(0.02, 0.935, "Auflagen 0,2 mm über dem Deckel: 2 hinten (Ecken), 2 an den Wangen vor dem Band, 2 vorne am U-Teil",
             fontsize=9, va="top")
    speichern(fig, ziel, "Haube_unten_Auflagen_Band.png"); pfade["Haube_unten_Auflagen_Band.png"] = os.path.join(ziel, "Haube_unten_Auflagen_Band.png")
    # U-Teil 45: Druckrichtung und Stossstelle
    ud = bp.druck_lage(bh.teil_u_vorne(), [0, -90, 0]); Ud = vf(ud); lo = ud.bounding_box()
    img1 = rb.render([(Ud[0], Ud[1], UF)], -120, 25, W=W, H=Hh)
    img2 = rb.render([(T[0], T[1], GRAU), (L[0], L[1], HELL), (H_[0], H_[1], HAUBE), (Ut[0], Ut[1], UF), (Sc[0], Sc[1], SF)],
                     -90, 0, W=W, H=Hh, bbox=([30, -20, 70], [110, 10, 130]))
    fig = plt.figure(figsize=(2 * W / 100, Hh / 100 + 0.6))
    for i, (im, t) in enumerate(((img1, "Druck: auf der Stirnfläche liegend, ohne Stützen (%.0f × %.0f × %.0f mm)"
                                  % (lo[3] - lo[0], lo[4] - lo[1], lo[5] - lo[2])),
                                 (img2, "Stoss links: geschäftet 1:1,3, U-Teil 20 mm hoch, 2 Schrauben 3 × 10 (x 72 / 82, z 105)"))):
        ax = fig.add_axes([i / 2, 0.02, 0.5, 0.9]); ax.imshow(im); ax.set_axis_off(); ax.set_title(t, fontsize=11)
    fig.text(0.01, 0.97, "U-Teil vorne 45 (grün) an Regenhaube 42", fontsize=13, weight="bold", va="top")
    speichern(fig, ziel, "U_Teil_druck_stoss.png"); pfade["U_Teil_druck_stoss.png"] = os.path.join(ziel, "U_Teil_druck_stoss.png")
    # Sichtkegel: Schwenken +45° / Neigen +20°
    for name, s, k, az, el, titel in (("Haube_sicht_schwenk45.png", 45, 0, 0, 89.5, "Schwenken +45°, Neigen 0 (von oben)"),
                                     ("Haube_sicht_neigen5.png", 0, 5, 90, 0, "Schwenken 0, Neigen +5° (Seite)"),
                                     ("Haube_sicht_neigen-20.png", 0, -20, 90, 0, "Schwenken 0, Neigen −20° (Seite)"),
                                     ("Haube_sicht_45_5.png", 45, 5, 150, 18, "Schwenken +45°, Neigen +5° (schräg)")):
        mv = vf(bp.bewegt(k, s))
        sz = [(T[0], T[1], GRAU), (L[0], L[1], HELL), (mv[0], mv[1], ORANGE), (H_[0], H_[1], HAUBE), (Bd[0], Bd[1], BAND),
              (Ut[0], Ut[1], UF), (Sc[0], Sc[1], SF)]
        bbk = ([-140, -120, 0], [190, 250, 280])
        img = rb.render(sz, az, el, W=W, H=Hh, bbox=bbk)
        fig = plt.figure(figsize=(W / 100, Hh / 100 + 0.6))
        ax = fig.add_axes([0, 0.02, 1, 0.9]); ax.imshow(img); ax.set_axis_off()
        proj = _projektion(bbk, az, el, W, Hh)
        for n in ("Kamera", "Wärmebild", "Lampe weiss"):
            _kegel_linien(ax, proj, n, s, k)
        ax.set_xlim(0, W); ax.set_ylim(Hh, 0)
        fig.text(0.02, 0.97, "Sichtkegel – " + titel, fontsize=13, weight="bold", va="top")
        fig.text(0.02, 0.935, "blau Kamera 66° × 41° · violett Wärmebild 90° × 66° · gelb Lampe weiss (ANNAHME 66° × 41°); "
                 "Linien laufen über die Haube hinweg, wo sie frei sind", fontsize=9, va="top")
        speichern(fig, ziel, name); pfade[name] = os.path.join(ziel, name)
    # Detail Bandhaken (Seite, nah) und Vergleich mit der Handskizze
    bbh = ([60, -40, 80], [150, 10, 160])
    img = rb.render([(T[0], T[1], GRAU), (L[0], L[1], HELL), (H_[0], H_[1], HAUBE), (Ut[0], Ut[1], UF), (Sc[0], Sc[1], SF),
                     (Bd[0], Bd[1], BAND)], -90, 0, W=W, H=Hh, bbox=bbh)
    img2 = rb.render([(H_[0], H_[1], HAUBE), (Ut[0], Ut[1], UF), (Sc[0], Sc[1], SF)], -90, 0, W=W, H=Hh, bbox=bbh)
    fig = plt.figure(figsize=(2 * W / 100, Hh / 100 + 0.6))
    for i, (im, t) in enumerate(((img2, "Haken ohne Band: Schlitz von vorne, hinten Mulde 5 mm tiefer (R 2,5)"),
                                 (img, "mit Band (schwarz) in der Mulde, U-Teil grün, 2 Schrauben versetzt"))):
        ax = fig.add_axes([i / 2, 0.02, 0.5, 0.9]); ax.imshow(im); ax.set_axis_off(); ax.set_title(t, fontsize=11)
    fig.text(0.01, 0.97, "Detail Bandhaken links (von der Seite, vorne = links)", fontsize=13, weight="bold", va="top")
    speichern(fig, ziel, "Haube_detail_haken.png"); pfade["Haube_detail_haken.png"] = os.path.join(ziel, "Haube_detail_haken.png")
    hand = "/mnt/user-data/uploads/4146fce8-image.jpg"
    if os.path.isfile(hand):
        import matplotlib.image as mpimg
        img3 = rb.render([(T[0], T[1], GRAU), (H_[0], H_[1], HAUBE), (Ut[0], Ut[1], UF), (Sc[0], Sc[1], SF), (Bd[0], Bd[1], BAND)],
                         -90, 0, W=W, H=Hh, bbox=([-20, -40, 70], [170, 10, 245]))
        fig = plt.figure(figsize=(22, 8.5))
        ax = fig.add_axes([0, 0.05, 0.55, 0.85]); ax.imshow(mpimg.imread(hand)); ax.set_axis_off(); ax.set_title("Handskizze Besitzer 15.12. 07:42", fontsize=13)
        ax = fig.add_axes([0.56, 0.05, 0.44, 0.85]); ax.imshow(img3); ax.set_axis_off()
        ax.set_title("neu: Seite rechts, vorne = links wie die Handskizze (nicht gespiegelt)", fontsize=13)
        p = os.path.join(ziel, "vergleich_handskizze.png"); fig.savefig(p, dpi=90); plt.close(fig); print(" ", p); pfade["vergleich_hand"] = p
    if skizze:
        import matplotlib.image as mpimg
        sk = mpimg.imread(skizze)
        vo = mpimg.imread(pfade["Haube_vorne.png"]); se = mpimg.imread(pfade["Haube_seite.png"])
        fig = plt.figure(figsize=(24, 9.5))
        ax = fig.add_axes([0.0, 0.08, 0.5, 0.82]); ax.imshow(sk); ax.set_axis_off(); ax.set_title("Skizze (freigegeben)", fontsize=13)
        ax = fig.add_axes([0.5, 0.04, 0.25, 0.88]); ax.imshow(vo); ax.set_axis_off(); ax.set_title("neu: Vorne", fontsize=13)
        ax = fig.add_axes([0.75, 0.04, 0.25, 0.88]); ax.imshow(se); ax.set_axis_off(); ax.set_title("neu: Seite (vorne rechts)", fontsize=13)
        fig.text(0.01, 0.03, "Wie Skizze: symmetrisch, Dachrand rundum R 115, Dachkante ca. 20 mm über dem Kopf, vorne weit vorstehend, "
                 "Seiten unter dem Dach offen, Wangen nach unten schmaler, hinten grosser Bogen, Tropfkanten am Dachrand und unten; "
                 "Dachfläche eben (Druck ohne Stützen).", fontsize=10)
        p = vergleich or os.path.join(os.path.dirname(skizze), "vergleich_skizzeA.png")
        fig.savefig(p, dpi=90); plt.close(fig); print(" ", p)
        pfade["vergleich"] = p
    return pfade


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--haube":
        haube_bilder(sys.argv[2] if len(sys.argv) > 2 else "/tmp/beta7_haube", sys.argv[3] if len(sys.argv) > 3 else None,
                     sys.argv[4] if len(sys.argv) > 4 else None)
    else:
        main(sys.argv[1] if len(sys.argv) > 1 else "/tmp/beta7_vorschau")
