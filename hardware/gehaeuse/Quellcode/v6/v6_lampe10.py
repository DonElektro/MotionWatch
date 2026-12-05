"""Gehäuse v6 Runde 10 / 11: Scheinwerfer mit Alu-Klotz – Bilder, Mass-Zeichnung des Klotzes, Zahlen.

    Runde 11 (Standard): Sterne geschraubt (M3 + Wärmeleitpad), Linse auch vor IR, Klotz hinten mit 4 Taschen.
    Runde 10: V6_RUNDE=10 python3 v6_lampe10.py …

    python3 v6_lampe10.py zahlen                 # Masse, Gewichte, Schwerpunkt, Servo, Wärme
    python3 v6_lampe10.py bilder [ordner] [nr …]  # Bilder 1–5 (Standard ../../Entwurf_v6/lampe<Runde>)

Die Geometrie steht in v6_entwurf.py (Abschnitt «RUNDE 10»), die Druckteile in v6_druck.py (08 Schacht, 19 Deckel).
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("V6_RUNDE", "11")
import v6_entwurf as e                     # noqa: E402
import v6_druck as d                       # noqa: E402
import csg                                 # noqa: E402
from csg import I, R, T, box               # noqa: E402
import pantilt as pt                       # noqa: E402

RN = e.V6_RUNDE
ZIEL = os.path.normpath(os.path.join(HERE, "..", "..", "Entwurf_v6", "lampe%d" % RN))
MW = "ENTWURF v6 Runde %d – Alu-Klotz, Gewichte geschätzt, ungetestet" % RN
BLAU, BLAU2 = (0.22, 0.45, 0.85), (0.45, 0.65, 0.95)


def zahlen(drucken=True):
    g = e.kl_geo()
    km = e.kl_masse()
    items = e.mass_items_r3()
    m, c, J, M0, Mmax = e.moment_table(items)
    halter = [it for it in items if it[0].startswith(("Lampenhalter", "Kühl-Klotz", "Lampe ", "Status", "Rohr", "Schrauben Halter", "Sternschrauben"))]
    mh = sum(it[1] for it in halter)
    th = e.lampen_temperatur_r10()
    a_acc = J * 524.0                                     # Anfahren 60° in ca. 0,1 s (wie Runde 2)
    pan_r = max(math.hypot(x, g["y_out"] + e.bg_shift()[1]) for x in (g["xr"], g["xf"]))
    r_xz = max(math.hypot(x, z) for x in (g["xr"], g["xf"]) for z in (g["zb"], g["zt"] + 3.0))
    res = dict(g=g, km=km, m=m, c=c, J=J, Mmax=Mmax, mh=mh, th=th, a_acc=a_acc, items=items, pan_r=pan_r, r_xz=r_xz,
               breite=-g["y_out"] - (pt.A1 + pt.ARM_T) + e.SUP_LUFT, buegel=e.bg_y_lr()[0] - e.bg_y_lr()[1])
    if drucken:
        print("Klotz %.0f × %.0f × %.0f mm (B × T × H), Volumen %.1f cm³, %.1f g Alu" % (e.KL_B, e.KL_T, e.KL_H, km["v_klotz"], km["klotz"][0]))
        print("Schacht x %.1f … %.1f (Tiefe %.1f), y %.1f … %.1f (Breite %.1f), z %.1f … %.1f (+ Deckel bis %.1f, LED-Sockel %.1f)"
              % (g["xr"], g["xf"], g["xf"] - g["xr"], g["y_out"], g["y_in"], g["y_in"] - g["y_out"], g["zb"], g["zw"], g["zt"], g["zt"] + 3))
        print("Schacht %.1f g, Deckel %.1f g (gedruckt, Dichte %.2f)" % (km["schacht"][0], km["deckel"][0], e.RHO_PETG))
        for n2, gg, cc, _ in items:
            print(f"  {n2:36s} {gg:6.1f} g   x {cc[0]:6.1f}  y {cc[1]:6.1f}  z {cc[2]:6.1f}")
        print("Halter-Gruppe %.1f g; kippend gesamt %.1f g; Schwerpunkt x %+.2f z %+.2f mm" % (mh, m, c[0], c[2]))
        print("Haltemoment max (±70°) %.2f mNm = %.1f %% von %.0f mNm (MG90S 4,8 V); Trägheit %.1f kg·mm²; Anfahren %.1f mNm (%.1f %%)"
              % (Mmax * 1e3, Mmax / e.MG90S_STALL[0] * 100, e.MG90S_STALL[0] * 1e3, J * 1e6, a_acc * 1e3, a_acc / e.MG90S_STALL[0] * 100))
        print("Lampenfach %.1f mm, Bügel gesamt %.1f mm, Halter r %.1f um die Kippachse, Pan-Radius Halter (waagrecht) %.1f"
              % (res["breite"], res["buegel"], r_xz, pan_r))
        if e.stern_loecher():
            xs0 = g["kx1"] + e.STERN_PAD
            print("Sterne: %d × %s, Lochabstand %.1f (ANNAHME, nachmessen), %s; Pad %.2f; Kopf + Scheibe %.2f -> Oberkante x %.2f, "
                  "Linse ab x %.2f: Luft %.2f mm; IR-Stern %.2f hoch: Luft zur Linse %.2f mm"
                  % (len(e.stern_loecher()), e.STERN_SCHRAUBE, e.STERN_LOCH_ABST, "übereinander" if e.STERN_LOCH_WINKEL == 90 else "nebeneinander",
                     e.STERN_PAD, e.STERN_KOPF_H, xs0 + e.STERN_PCB + e.STERN_KOPF_H, g["xl0"], g["xl0"] - (xs0 + e.STERN_PCB + e.STERN_KOPF_H),
                     e.STERN_H_IR, g["xl0"] - (xs0 + e.STERN_H_IR)))
            print("Taschen hinten: %d × %.0f tief, Vorderplatte %.0f mm voll; Gewinde vorne %.0f tief -> Steg zur Tasche %.1f mm"
                  % (len(e.KL_TASCHEN), e.KL_TASCHE_TIEF, e.KL_T - e.KL_TASCHE_TIEF, e.STERN_GEW_TIEF, e.KL_T - e.STERN_GEW_TIEF - 0.5 - e.KL_TASCHE_TIEF))
        print("Wärme: Klotz %.1f g, %.1f J/K" % (th["m"], th["C"]))
        for k, v in th["faelle"].items():
            print("  %-22s Wärme %.2f W: 5 Min. ohne Abgabe +%.1f K, mit Abgabe +%.1f K; Dauer +%.0f K (tau %.0f Min.)"
                  % (k, v["q"], v["dT_adiabat"], v["dT_5min"], v["dT_dauer"], v["tau_min"]))
    return res


def _cr():
    import concept_render as cr
    cr.COL.update({"holder": BLAU, "lhdeckel": BLAU2, "klotz": (0.78, 0.79, 0.82), "star_w": (0.95, 0.95, 0.9), "star_ir": (0.3, 0.3, 0.32),
                   "lens_w": (0.85, 0.93, 1.0), "lens_ir": (0.6, 0.15, 0.15), "diff": (0.97, 0.97, 0.92), "tube": (0.7, 0.72, 0.78),
                   "bearing": (0.35, 0.35, 0.4), "bearing2": (0.35, 0.35, 0.4), "pin": (0.7, 0.72, 0.78), "servo2": (0.15, 0.25, 0.6),
                   "arm2": (0.95, 0.55, 0.15), "yoke": (0.95, 0.55, 0.15), "turntable": (0.85, 0.45, 0.1), "head": (0.95, 0.6, 0.2),
                   "side": (0.9, 0.55, 0.2), "lid": (0.55, 0.58, 0.62), "tub": (0.45, 0.48, 0.52),
                   "horn2": (0.95, 0.95, 0.95)})
    return cr


KIPP = ("head", "side", "holder", "lhdeckel", "klotz", "star_w", "star_ir", "lens_w", "lens_ir", "diff", "tube", "bearing", "pin",
        "bearing2", "servo2", "cam3", "therm")
PAN = ("turntable", "yoke", "arm2", "horn2")


def _head(fig, title):
    fig.text(0.01, 0.985, title, fontsize=12, weight="bold", va="top")
    fig.text(0.99, 0.985, MW, fontsize=8, color="#b00", ha="right", va="top")


def _lab(ax, proj, labels, fs=8.5):
    for txt, p, dx, dy in labels:
        u, v = proj(p)
        ax.annotate(txt, (u, v), (u + dx, v + dy), fontsize=fs, color="k", arrowprops=dict(arrowstyle="-", color="0.3", lw=0.7),
                    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="0.6", lw=0.5))


def _ax(fig, rect, img, title=None):
    ax = fig.add_axes(rect)
    ax.imshow(img); ax.set_axis_off(); ax.set_xlim(0, img.shape[1]); ax.set_ylim(img.shape[0], 0)
    if title:
        ax.set_title(title, fontsize=10)
    return ax


def _kopfgruppe(tilt=0.0, pan=180.0, mit_kasten=False):
    P = e.placed_r3(tilt, pan, intern=False)
    keys = KIPP + PAN + (("lid", "tub") if mit_kasten else ())
    return {k: P[k] for k in keys if k in P}


def bild1(ziel, cr, plt):
    """Gesamtansicht mit Kopf, Bügel, Drehteller (+ Deckel des Kastens), schräg vorne / hinten, Kippen ±70°."""
    fig = plt.figure(figsize=(16, 10), dpi=100)
    wt = lambda p_, t=0.0, pn=180.0: e.world_tilt_r3(p_, t, pn)   # noqa: E731
    g = e.kl_geo()
    P = _kopfgruppe(0.0, 180.0, mit_kasten=True)
    P = {k: (I(v, box(-500, 500, -500, 500, e.R3_SPLIT - 2, 500)) if k == "tub" else v) for k, v in P.items()}
    img, proj = cr.render(P, [-1.0, 1.1, 0.75], W=900, H=640, zoom=1.0)
    ax = _ax(fig, [0.0, 0.41, 0.5, 0.52], img, "Gesamtansicht schräg vorne (Neigung 0°)")
    _lab(ax, proj, [("Alu-Klotz (im Schacht)", wt((g["kx0"], g["ky"], 20.0)), -200, -60),
                    ("Linse weiss (Carclo 10196)", wt((g["xf"], g["ky"], g["zs_w"])), -230, 40),
                    ("Linse IR", wt((g["xf"], g["ky"], g["zs_ir"])), -150, 60),
                    ("Status-LED (Deckel)", wt((g["led"][0], g["led"][1], g["zt"] + 6)), -60, -70),
                    ("Kopf", wt((20.0, 10.0, 32.0)), 60, -60)])
    P2 = _kopfgruppe(-20.0, 200.0, mit_kasten=False)
    img, proj = cr.render(P2, [1.0, 1.1, 0.6], W=900, H=640, zoom=1.0)
    ax = _ax(fig, [0.5, 0.41, 0.5, 0.52], img, "schräg hinten links, Kopf 20° nach oben, Pan +20°")
    _lab(ax, proj, [("Deckel: 3 × M2, klemmt den Klotz", wt((g["kx0"], g["ky"], g["zt"]), -20.0, 200.0), -60, -80),
                    ("2 × M3 in den Klotz", wt((g["xr"], g["py0"] + 9.2, -12.0), -20.0, 200.0), -210, 40),
                    ("Ablauf hinten unten", wt((g["xr"], g["py1"] - 2.5, g["zb"] + 3.5), -20.0, 200.0), -150, 70),
                    ("Stift Ø5 in 685 (linke Lasche)", wt((0.0, g["y_out"] - 3.0, 0.0), -20.0, 200.0), 60, 90)])
    for i, t in enumerate((70.0, -70.0)):
        P3 = _kopfgruppe(t, 180.0)
        img, proj = cr.render(P3, [0.0, 1.0, 0.0001], W=620, H=430, zoom=1.0)
        _ax(fig, [0.0 + i * 0.33, 0.02, 0.33, 0.38], img,
            "Blick von links (Halter-Seite), Neigung %+.0f° (%s)" % (-t, "nach oben" if t < 0 else "nach unten"))
    ax = fig.add_axes([0.67, 0.02, 0.32, 0.36]); ax.set_axis_off()
    z = zahlen(False)
    txt = ["Halter wie bisher links am Bügel (blau), gleiche Kippachse wie der Kopf.",
           "Klotz %.0f × %.0f × %.0f, Schacht %.1f tief × %.1f breit × %.1f hoch (mit Deckel)." % (e.KL_B, e.KL_T, e.KL_H, g["xf"] - g["xr"], g["y_in"] - g["y_out"], g["zt"] - g["zb"]),
           "Lampenfach %.1f mm (Runde 9: 36,4), Bügel %.1f breit (Runde 9: 120,4)." % (z["breite"], z["buegel"]),
           "Kippend %.0f g (Runde 10: 200 g), Schwerpunkt x %+.2f / z %+.2f mm," % (z["m"], z["c"][0], z["c"][2]),
           "Haltemoment %.1f mNm = %.1f %% des MG90S." % (z["Mmax"] * 1e3, z["Mmax"] / e.MG90S_STALL[0] * 100),
           "Kollision (check6, ±70°): siehe Pruefung_v6.txt."]
    for i, t_ in enumerate(txt):
        ax.text(0.0, 0.95 - i * 0.13, t_, fontsize=9.5, va="top", wrap=True)
    _head(fig, "1 · Runde %d: Scheinwerfer mit Alu-Klotz am Bügel – Gesamtansicht" % RN)
    fig.savefig(os.path.join(ziel, "lampe%d_1_Gesamtansicht.png" % RN)); plt.close(fig)


def _halter_teile(explo=False):
    dm = e.lamp_holder_dummies()
    P = {"holder": e.part_lamp_holder(), "lhdeckel": dm["lhdeckel"], "klotz": dm["klotz"], "star_w": dm["star_w"],
         "star_ir": dm["star_ir"], "lens_w": dm["lens_w"], "lens_ir": dm["lens_ir"], "diff": dm["diff"]}
    if explo:
        for k in ("klotz", "star_w", "star_ir"):
            P[k] = T([0, 0, 100.0], P[k])
        for k in ("lhdeckel", "diff"):
            P[k] = T([0, 0, 190.0], P[k])
    return P


def bild2(ziel, cr, plt):
    """Explosion: Linsen von innen in die Fassungen, Klotz von oben einschieben, Deckel drauf."""
    g = e.kl_geo()
    fig = plt.figure(figsize=(15, 10), dpi=100)
    P = _halter_teile(True)
    img, proj = cr.render(P, [1.0, -0.9, 0.35], W=760, H=900, zoom=1.0)
    ax = _ax(fig, [0.0, 0.0, 0.52, 0.95], img, "Explosion (Blick vorne aussen)")
    _lab(ax, proj, [("Deckel 19 (Status-LED, Diffusor)", (g["kx0"], g["ky"], g["zt"] + 190), 80, -20),
                    ("Alu-Klotz mit 2 ILS-Sternen\n(von oben einschieben)", (g["kx1"], g["ky"], 100.0), 100, 40),
                    ("Linsen Ø20 × 10 in den Fassungen\n(vorher von innen eingelegt)", (g["xf"], g["ky"], g["zs_w"]), 90, 40),
                    ("Schacht 08", (g["xf"], g["y_out"], -20.0), 60, 80)])
    for zz0, zz1 in ((100.0 + g["kz0"] - 3, g["zw"] + 4), (190.0 + g["zw"] - 3, 100.0 + g["kz1"] + 4)):
        a0 = proj((g["kx0"] - 6, g["py0"] - 6, zz0)); a1 = proj((g["kx0"] - 6, g["py0"] - 6, zz1))
        ax.annotate("", a1, a0, arrowprops=dict(arrowstyle="-|>", color="#c00", lw=2.5))
    P2 = _halter_teile(False)
    img, proj = cr.render(P2, [-0.8, 1.0, 0.6], W=640, H=560, zoom=1.0)
    _ax(fig, [0.52, 0.47, 0.47, 0.48], img, "zusammengebaut (Blick hinten innen: Nabe, Rohr-Loch, Klemmschraube)")
    ax = fig.add_axes([0.53, 0.02, 0.46, 0.43]); ax.set_axis_off()
    steps = ["Montage (Vorschlag):",
             ("1. Wärmeleitpad (0,25) + Stern auf den Klotz, je 2 × M3 × 6 Linsenkopf mit Kunststoff-Scheibe (weiss oben,"
              if e.stern_loecher() else "1. Sterne mit Wärmeleitkleber auf den Klotz (weiss oben, IR unten), Litzen durch die 2 Löcher Ø3 nach hinten."),
             ("   IR unten; Lochbild am echten Stern nachmessen!), Litzen durch die 2 Löcher Ø3 nach hinten." if e.stern_loecher() else ""),
             "2. Schacht auf die Vorderseite legen, beide Linsen von innen in die Fassungen (Schulter Ø18 hält sie vorne).",
             "3. Klotz von oben einschieben – die Sterne laufen in der Rinne vorne, bis über den Linsen (0,25 mm Luft).",
             "4. 2 × M3 × 8 von hinten durch die Rückwand in den Klotz.",
             "5. Litzen in der Rille hinten (innen) nach unten bis zur Achse, durch die Rille innen ins Rohr 10 × 1.",
             "6. Status-LED in den Deckel, Beine im Kanal unter dem Deckel in die Rille; Deckel mit 3 × M2 × 8 –",
             "   der Zapfen drückt 0,1 mm auf den Klotz (bei Spiel: Pad 0,5 mm).",
             "7. Halter auf das Rohr (Klemmschraube M3 von oben), Stift Ø5 von aussen durch das 685 (kleben).",
             "Ablauf Ø4 hinten unten: Wasser; als Kabelauslass möglich,",
             "   aber ein Kabel aussen um die Mittellasche stösst beim Kippen (nicht empfohlen)."]
    steps = [x for x in steps if x]
    for i, t_ in enumerate(steps):
        ax.text(0.0, 0.98 - i * 0.082, t_, fontsize=9.2, va="top", weight="bold" if i == 0 else None)
    _head(fig, "2 · Explosion: Klotz von oben einschieben")
    fig.savefig(os.path.join(ziel, "lampe%d_2_Explosion_Klotz_von_oben.png" % RN)); plt.close(fig)


def bild3(ziel, cr, plt):
    """Halter allein: vorne, aussen, oben, hinten, Schnitt durch die Mitte."""
    g = e.kl_geo()
    fig = plt.figure(figsize=(16, 9.5), dpi=100)
    P = _halter_teile(False)
    P["tube"] = e.lamp_holder_dummies()["tube"]
    P["pin"] = e.support_dummies()["pin"]
    views = [([1, 0, 0], "vorne"), ([0, -1, 0], "aussen (links)"), ([0, 0, 1], "oben"), ([-1, 0.0, 0], "hinten"), ([0, 1, 0], "innen (Nabe)")]
    for i, (v, nm) in enumerate(views):
        vv = np.array(v, float) + np.array([0.001, 0.001, 0.0])
        if v[2] == 1:
            vv = np.array([0.0, -0.001, 1.0])
        img, proj = cr.render(P, vv, W=420, H=520, zoom=0.92)
        _ax(fig, [i * 0.2, 0.47, 0.2, 0.47], img, nm)
    clip = box(-200, 200, g["ky"], 200, -200, 200)
    Pc = {k: I(v, clip) for k, v in P.items() if k not in ("pin",)}
    img, proj = cr.render(Pc, [0.0, -1.0, 0.0001], W=560, H=520, zoom=1.0)
    ax = _ax(fig, [0.0, 0.0, 0.34, 0.47], img, "Schnitt durch die Mitte des Klotzes (Blick von aussen)")
    _lab(ax, proj, [("Stern 3,85 in der Rinne", (g["kx1"] + 2, g["ky"], g["zs_w"] + 6), 40, -40),
                    ("Linse 10 + Schulter %.1f" % e.LINSE_LIP, (g["xf"] - 4, g["ky"], g["zs_ir"] - 8), 30, 50),
                    ("Rückwand 4 (2 × M3)", (g["kx0"] - 1.5, g["ky"], 10.0), -130, 0)], fs=8)
    clip2 = box(-200, 200, -200, 200, -200, 0.0)
    Pc2 = {k: I(v, clip2) for k, v in {**P, "tube": e.lamp_holder_dummies()["tube"]}.items()}
    img, proj = cr.render(Pc2, [0.0, -0.001, 1.0], W=560, H=520, zoom=1.0)
    ax = _ax(fig, [0.34, 0.0, 0.33, 0.47], img, "Schnitt auf Höhe der Kippachse (Blick von oben)")
    _lab(ax, proj, [("Rohr 10 × 1", (0.0, -42.0, 0.0), 60, -40), ("Stift Ø5", (0.0, g["y_out"] - 2, 0.0), 50, 40),
                    ("Rille innen -> Rohr", (g["kx0"] + 3, g["py1"] + 0.8, 0.0), -150, -30)], fs=8)
    ax = fig.add_axes([0.68, 0.0, 0.31, 0.46]); ax.set_axis_off()
    z = zahlen(False)
    rows = [("Schacht (08)", "%.1f × %.1f × %.1f mm" % (g["xf"] - g["xr"], g["y_in"] - g["y_out"], g["zw"] - g["zb"])),
            ("mit Deckel (19) + LED-Sockel", "Höhe %.1f / %.1f mm" % (g["zt"] - g["zb"], g["zt"] + 3 - g["zb"])),
            ("Wände", "hinten %.1f, innen %.1f, aussen %.1f, Boden %.1f, Deckel %.1f" % (e.SH_HINTEN, e.SH_INNEN, e.SH_AUSSEN, e.SH_BODEN, e.SH_DECKEL)),
            ("Tasche", "%.1f × %.1f (Spiel %.1f je Seite)" % (e.KL_T + 2 * e.SH_SPIEL, e.KL_B + 2 * e.SH_SPIEL, e.SH_SPIEL)),
            ("Linsenfassung", "Ø%.1f × %.1f, Öffnung Ø%.0f, Schulter %.1f" % (e.LINSE_D + 0.3, e.LINSE_H, e.LINSE_LIP_D, e.LINSE_LIP)),
            ("Rundungen", "Profil R %.0f (oben R %.0f), Kanten R %.0f, aussen R %.0f" % (e.SH_R_PROFIL, e.SH_R_PROFIL_OBEN, e.SH_R_KANTE, e.SH_R_AUSSEN)),
            ("Gedruckt (Schätzung)", "Schacht %.0f g, Deckel %.0f g" % (z["km"]["schacht"][0], z["km"]["deckel"][0])),
            ("Material", "ASA (Wärme), nicht PLA")]
    if e.stern_loecher():
        rows.insert(5, ("Sterne (Runde 11)", "%d × %s geschraubt + Pad %.2f; Linse vor weiss UND IR" % (len(e.stern_loecher()), e.STERN_SCHRAUBE, e.STERN_PAD)))
    for i, (a, b) in enumerate(rows):
        ax.text(0.0, 0.97 - i * 0.105, a, fontsize=9.5, weight="bold", va="top")
        ax.text(0.0, 0.92 - i * 0.105, b, fontsize=9.5, va="top")
    _head(fig, "3 · Lampenhalter Runde %d (Schacht 08 + Deckel 19): Ansichten und Schnitte" % RN)
    fig.savefig(os.path.join(ziel, "lampe%d_3_Halter_Ansichten.png" % RN)); plt.close(fig)


def bild4(ziel, plt):
    """Mass-Zeichnung des Alu-Klotzes (drei Ansichten, Masse in mm)."""
    import matplotlib.patches as mp
    B, Tt, H = e.KL_B, e.KL_T, e.KL_H
    zs = (H / 2 - e.KL_STERN_ABST / 2, H / 2 + e.KL_STERN_ABST / 2)
    fig = plt.figure(figsize=(16.5, 11.7), dpi=100)                 # A3 quer
    ax = fig.add_axes([0.02, 0.05, 0.96, 0.88]); ax.set_aspect("equal"); ax.set_axis_off()
    kw = dict(fc="#e4e6ea", ec="k", lw=1.4)

    def dim(p0, p1, off, txt, horiz=True, fs=10):
        (x0, y0), (x1, y1) = p0, p1
        if horiz:
            yy = y0 + off
            ax.plot([x0, x0], [y0, yy], "k-", lw=0.5); ax.plot([x1, x1], [y1, yy], "k-", lw=0.5)
            ax.annotate("", (x1, yy), (x0, yy), arrowprops=dict(arrowstyle="<->", lw=0.8))
            ax.text((x0 + x1) / 2, yy + (1.2 if off > 0 else -1.2), txt, ha="center", va="bottom" if off > 0 else "top", fontsize=fs)
        else:
            xx = x0 + off
            ax.plot([x0, xx], [y0, y0], "k-", lw=0.5); ax.plot([x1, xx], [y1, y1], "k-", lw=0.5)
            ax.annotate("", (xx, y1), (xx, y0), arrowprops=dict(arrowstyle="<->", lw=0.8))
            ax.text(xx + (1.0 if off > 0 else -1.0), (y0 + y1) / 2, txt, ha="left" if off > 0 else "right", va="center", fontsize=fs, rotation=90)

    def axis_cross(x, y, r):
        ax.plot([x - r - 2, x + r + 2], [y, y], "k-.", lw=0.5); ax.plot([x, x], [y - r - 2, y + r + 2], "k-.", lw=0.5)
    # Vorderansicht (Sterne) bei x 0
    X0 = 0.0
    ax.add_patch(mp.Rectangle((X0, 0), B, H, **kw))
    for z_, nm in zip(zs, ("IR 850 nm", "weiss")):
        ax.add_patch(mp.Circle((X0 + B / 2, z_), e.STERN_D / 2, fc="none", ec="#36c", lw=1.0, ls="--"))
        axis_cross(X0 + B / 2, z_, e.STERN_D / 2)
        ax.text(X0 + B / 2, z_ - 3.5, "Stern Ø20\n" + nm, ha="center", va="top", fontsize=7.5, color="#36c")
    for y_, z_ in e.KL_DRAHT:
        ax.add_patch(mp.Circle((X0 + y_, z_), e.KL_DRAHT_D / 2, fc="white", ec="k", lw=1.0))
    SL = e.stern_loecher()
    kern = e.stern_kern() if SL else 0
    for y_, z_ in SL:                                   # Runde 11: Gewinde für die Sterne
        ax.add_patch(mp.Circle((X0 + y_, z_), kern / 2, fc="white", ec="#c00", lw=1.0))
        ax.add_patch(mp.Circle((X0 + y_, z_), {"M3": 1.5, "M2": 1.0}[e.STERN_SCHRAUBE], fc="none", ec="#c00", lw=0.6))
    if SL:
        z_a, z_b = SL[0][1], SL[1][1]
        dim((X0 + B, z_a), (X0 + B, z_b), 23, "%.1f*" % abs(z_b - z_a), horiz=False)
        ax.annotate("4 × %s, %.0f tief (*Lochabstand am\nechten Stern nachmessen!)" % (e.STERN_SCHRAUBE, e.STERN_GEW_TIEF),
                    (X0 + SL[3][0] + 1.5, SL[3][1]), (X0 + B + 1.5, H - 15), fontsize=8, color="#c00",
                    arrowprops=dict(arrowstyle="-", lw=0.6, color="#c00"))
    ax.text(X0 + B / 2, H + 9, "Vorderseite (Sterne)\nBlick von vorne", ha="center", fontsize=11, weight="bold")
    dim((X0, H), (X0 + B, H), 4, "%.0f" % B)
    dim((X0, 0), (X0, H), -6, "%.0f" % H, horiz=False)
    dim((X0 + B, zs[0]), (X0 + B, zs[1]), 9, "%.0f" % e.KL_STERN_ABST, horiz=False)
    dim((X0 + B, 0), (X0 + B, zs[0]), 16, "%.0f" % zs[0], horiz=False)
    dim((X0, -2), (X0 + B / 2, -2), -4, "%.0f" % (B / 2))
    dim((X0, -2), (X0 + e.KL_DRAHT[0][0], -2), -11, "%.0f" % e.KL_DRAHT[0][0])
    ax.annotate("2 × Ø3 durch (Litzen)", (X0 + e.KL_DRAHT[1][0] + 1.5, e.KL_DRAHT[1][1] + 1.0), (X0 + B + 1.5, H - 6),
                fontsize=8, arrowprops=dict(arrowstyle="-", lw=0.6))
    ax.text(X0 - 12, -23, "links = aussen (zur linken Lasche), rechts = innen (zum Kopf)", fontsize=8, color="0.3")
    # Seitenansicht (x = Tiefe) bei x 55
    X1 = 55.0
    ax.add_patch(mp.Rectangle((X1, 0), Tt, H, **kw))
    for y_, z_ in e.KL_M3:
        ax.plot([X1, X1 + 6.0], [z_ + 1.25, z_ + 1.25], "k--", lw=0.7); ax.plot([X1, X1 + 6.0], [z_ - 1.25, z_ - 1.25], "k--", lw=0.7)
        ax.plot([X1 + 6.0, X1 + 6.0], [z_ - 1.25, z_ + 1.25], "k--", lw=0.7)
    for y_, z_ in e.KL_DRAHT:
        ax.plot([X1, X1 + Tt], [z_ + 1.5, z_ + 1.5], "k--", lw=0.5); ax.plot([X1, X1 + Tt], [z_ - 1.5, z_ - 1.5], "k--", lw=0.5)
    for z_ in zs:
        ax.add_patch(mp.Rectangle((X1 + Tt, z_ - 10), 1.6, 20, fc="none", ec="#36c", lw=0.8, ls="--"))
    for y_, z_ in SL:
        ax.add_patch(mp.Rectangle((X1 + Tt - e.STERN_GEW_TIEF, z_ - kern / 2), e.STERN_GEW_TIEF, kern, fc="none", ec="#c00", lw=0.7, ls="--"))
    for (y0, y1, z0, z1) in e.KL_TASCHEN:
        ax.add_patch(mp.Rectangle((X1, z0), e.KL_TASCHE_TIEF, z1 - z0, fc="none", ec="#080", lw=0.8, ls="--"))
    if e.KL_TASCHEN:
        dim((X1, -2), (X1 + e.KL_TASCHE_TIEF, -2), -4, "%.0f" % e.KL_TASCHE_TIEF)
    ax.text(X1 + Tt / 2, H + 9, "Seite\n(links hinten, rechts vorne)", ha="center", fontsize=11, weight="bold")
    dim((X1, H), (X1 + Tt, H), 4, "%.0f" % Tt)
    dim((X1, 0), (X1, e.KL_M3[0][1]), -5, "%.0f" % e.KL_M3[0][1], horiz=False)
    dim((X1, e.KL_M3[0][1]), (X1, e.KL_M3[1][1]), -11, "%.0f" % (e.KL_M3[1][1] - e.KL_M3[0][1]), horiz=False)
    ax.text(X1 + 7, e.KL_M3[1][1] + 3, "M3, 6 tief", fontsize=8)
    # Rückansicht bei x 90
    X2 = 90.0
    ax.add_patch(mp.Rectangle((X2, 0), B, H, **kw))
    for y_, z_ in e.KL_M3:
        yb = B - y_                                        # Blick von hinten: gespiegelt
        ax.add_patch(mp.Circle((X2 + yb, z_), 1.25, fc="white", ec="k", lw=1.0)); ax.add_patch(mp.Circle((X2 + yb, z_), 1.5, fc="none", ec="k", lw=0.6))
        axis_cross(X2 + yb, z_, 1.5)
    for y_, z_ in e.KL_DRAHT:
        ax.add_patch(mp.Circle((X2 + B - y_, z_), e.KL_DRAHT_D / 2, fc="white", ec="k", lw=1.0))
    for (y0, y1, z0, z1) in e.KL_TASCHEN:               # Runde 11: Taschen (Blick von hinten: gespiegelt)
        ax.add_patch(mp.FancyBboxPatch((X2 + B - y1 + e.KL_TASCHE_R, z0 + e.KL_TASCHE_R), y1 - y0 - 2 * e.KL_TASCHE_R, z1 - z0 - 2 * e.KL_TASCHE_R,
                                       boxstyle="round,pad=%.1f" % e.KL_TASCHE_R, fc="#cfe8cf", ec="#080", lw=0.9))
    if e.KL_TASCHEN:
        t0 = e.KL_TASCHEN[0]
        dim((X2 + B - t0[1], t0[2]), (X2 + B - t0[0], t0[2]), -5, "%.0f" % (t0[1] - t0[0]))
        dim((X2 + B, t0[2]), (X2 + B, t0[3]), 22, "%.0f" % (t0[3] - t0[2]), horiz=False)
        t2 = e.KL_TASCHEN[2]
        dim((X2 + B - t2[1], t2[3]), (X2 + B - t2[0], t2[3]), 3, "%.1f" % (t2[1] - t2[0]))
        ax.text(X2, -12, "4 Taschen %.0f tief, R %.0f\n(Lage in der Tabelle)" % (e.KL_TASCHE_TIEF, e.KL_TASCHE_R), fontsize=8, color="#080")
    ax.text(X2 + B / 2, H + 9, "Rückseite\nBlick von hinten", ha="center", fontsize=11, weight="bold")
    dim((X2, H), (X2 + B - e.KL_M3[0][0], H), 4, "%.0f" % (B - e.KL_M3[0][0]))
    dim((X2 + B, e.KL_DRAHT[0][1]), (X2 + B, e.KL_DRAHT[1][1]), 6, "%.0f" % (e.KL_DRAHT[1][1] - e.KL_DRAHT[0][1]), horiz=False)
    dim((X2 + B, 0), (X2 + B, e.KL_DRAHT[0][1]), 14, "%.1f" % e.KL_DRAHT[0][1], horiz=False)
    ax.text(X2 + B - e.KL_M3[0][0] + 2, e.KL_M3[0][1] - 4, "2 × M3\n6 tief", fontsize=8)
    # Draufsicht klein bei x 130
    X3 = 150.0
    ax.add_patch(mp.Rectangle((X3, H - Tt), B, Tt, **kw))
    ax.text(X3 + B / 2, H + 9, "oben", ha="center", fontsize=11, weight="bold")
    ax.text(X3 + B / 2, H - Tt - 2, "vorne", ha="center", va="top", fontsize=8)
    dim((X3 + B, H - Tt), (X3 + B, H), 4, "%.0f" % Tt, horiz=False)
    notes = ["Werkstoff: Alu EN AW-6060 oder 6082 (AlMgSi), blank oder natur eloxiert (Gewinde vor dem Eloxieren schneiden).",
             "Toleranzen: Breite 24 und Tiefe 15 −0,1/−0,2 (Schacht 24,4 × 15,4), Höhe 64 ±0,1; alle Kanten 0,5 × 45° gebrochen.",
             ("Vorderseite plan (Ebenheit 0,05, Ra ≤ 1,6) – Wärmeübergang zu den Sternen; Sterne geschraubt (%d × %s, %.0f tief) mit Wärmeleitpad %.2f."
              % (len(SL), e.STERN_SCHRAUBE, e.STERN_GEW_TIEF, e.STERN_PAD) if SL else
              "Vorderseite plan (Ebenheit 0,05, Ra ≤ 1,6) – Wärmeübergang zu den Sternen; Sterne mit Wärmeleitkleber (Annahme)."),
             ("Gewinde Sterne: y 12, z %s – LOCHABSTAND %.0f IST EINE ANNAHME (Datenblatt nur «M3»): AM ECHTEN STERN NACHMESSEN, dann bohren."
              % (" / ".join("%g" % z for _y, z in SL), e.STERN_LOCH_ABST) if SL else ""),
             ("Taschen hinten %.0f tief (Fräser R %.0f), y/z: %s – Vorderplatte %.0f mm bleibt voll." % (e.KL_TASCHE_TIEF, e.KL_TASCHE_R,
              "; ".join("%g–%g / %g–%g" % t for t in e.KL_TASCHEN), e.KL_T - e.KL_TASCHE_TIEF) if e.KL_TASCHEN else ""),
             "Sterne: Mitte bei y 12 (Mitte Breite), z 15 (IR) und 49 (weiss), Mitte–Mitte 34. Litzenlöcher Ø3 durch: y 18 / z 27,5 und 36,5.",
             "Rückseite: 2 × M3, 6 tief (Kernloch Ø2,5 × 7), bei y 9 (von aussen) / z 12 und 52 – Schrauben M3 × 8 durch die Rückwand 4.",
             "Volumen ca. %.1f cm³ -> ca. %.0f g (Dichte 2,70). Koordinaten: y ab der Aussenseite (Seite zur linken Lasche), z ab unten." % (e.kl_masse()["v_klotz"], e.kl_masse()["klotz"][0])]
    notes = [x for x in notes if x]
    for i, t_ in enumerate(notes):
        ax.text(-12, -30 - i * 4.6, t_, fontsize=10, va="top")
    ax.set_xlim(-14, 182); ax.set_ylim(-30 - len(notes) * 4.6 - 4, H + 18)
    fig.text(0.01, 0.985, "4 · Alu-Klotz für die Scheinwerfer – Mass-Zeichnung (mm), 1 Stück, Runde %d" % RN, fontsize=13, weight="bold", va="top")
    fig.text(0.99, 0.985, MW, fontsize=8, color="#b00", ha="right", va="top")
    fig.savefig(os.path.join(ziel, "lampe%d_4_Alu_Klotz_Masszeichnung.png" % RN)); plt.close(fig)


def bild5(ziel, cr, plt):
    """Klotz allein (3D) mit Sternen – für den Fertiger."""
    fig = plt.figure(figsize=(12, 7), dpi=100)
    k = e.part_klotz_r10(lokal=True)
    for i, (v, nm) in enumerate((([1.0, -0.6, 0.5], "vorne"), ([-1.0, 0.6, 0.4], "hinten"))):
        img, proj = cr.render({"klotz": k}, v, W=520, H=620, zoom=0.95)
        _ax(fig, [i * 0.5, 0.02, 0.5, 0.9], img, nm)
    _head(fig, "5 · Alu-Klotz 24 × 15 × 64 (3D)" + (", Runde 11: Gewinde vorne, 4 Taschen hinten" if e.KL_TASCHEN else ""))
    fig.savefig(os.path.join(ziel, "lampe%d_5_Alu_Klotz_3D.png" % RN)); plt.close(fig)


def bilder(ziel=None, sel=()):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ziel = ziel or ZIEL
    os.makedirs(ziel, exist_ok=True)
    cr = _cr()
    if not sel or "4" in sel:
        bild4(ziel, plt); print("4", flush=True)
    if not sel or "5" in sel:
        bild5(ziel, cr, plt); print("5", flush=True)
    if not sel or "2" in sel:
        bild2(ziel, cr, plt); print("2", flush=True)
    if not sel or "3" in sel:
        bild3(ziel, cr, plt); print("3", flush=True)
    if not sel or "1" in sel:
        bild1(ziel, cr, plt); print("1", flush=True)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "zahlen"
    if cmd == "zahlen":
        zahlen()
    elif cmd == "bilder":
        a = sys.argv[2:]
        z = a[0] if a and not a[0].isdigit() else None
        bilder(z, [x for x in a if x.isdigit()])
