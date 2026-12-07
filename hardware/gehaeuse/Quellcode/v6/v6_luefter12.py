"""Gehäuse v6 Runde 12: Lüfterhalter (20) + Luftkanal (21) für den Lüfter 30 × 30 × 7,5 des Besitzers – Bilder und Zahlen.

    python3 v6_luefter12.py zahlen                 # Lage, Höhen, Abstände
    python3 v6_luefter12.py bilder [ordner]        # Bilder 1–4 (Standard ../../Entwurf_v6/luefter12)

Die Geometrie steht in v6_entwurf.py (Abschnitt «RUNDE 12»), die Druckteile in v6_druck.py (20, 21), die Prüfung in
check6.py (luefter).
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("V6_RUNDE", "12")
import v6_entwurf as e                     # noqa: E402
import v6_druck as d                       # noqa: E402
from csg import I, R, T, U, box, cyl_z     # noqa: E402

ZIEL = os.path.normpath(os.path.join(HERE, "..", "..", "Entwurf_v6", "luefter12"))
MW = "ENTWURF v6 Runde 12 – Lüfterhalter + Luftkanal, ungetestet"


def zahlen(drucken=True):
    g = e.l12_geo()
    z = dict(
        luefter_mitte=(round(g["cx"], 1), round(g["cy"], 1)),
        luefter_unten_ueber_platine=round(g["fb"] - g["pz"], 1),
        luft_luefter_soc=e.FAN_LUFT_SOC,
        platte_oben=round(g["pl1"], 1),
        kanal_oben=round(g["zt"], 1),
        luft_bis_deckel=round(e.R3_TOPZ - g["zt"], 1),
        kluefter_loecher_gehaeuse=[tuple(round(v, 1) for v in p) for p in g["posts"]],
        kanal_innen_hoehe=round(g["zt_in"] - g["boden1"], 1),
        einlass=e.R3_IN,
    )
    if drucken:
        for k, v in z.items():
            print(f"{k:28s} {v}")
    return z


def _cr():
    import concept_render as cr
    cr.COL.update({"fanholder": (0.95, 0.55, 0.15), "duct": (0.35, 0.65, 0.95), "fan": (0.12, 0.12, 0.14),
                   "fanplug": (0.9, 0.9, 0.9), "gpio": (0.1, 0.1, 0.1), "x1206": (0.2, 0.42, 0.25), "tubcut": (0.55, 0.62, 0.72),
                   "pi_teile": (0.75, 0.75, 0.78), "soc": (0.5, 0.5, 0.55)})
    return cr


def _szene(mit_kanal=True, mit_wand=True):
    g = e.l12_geo()
    ii = e.internals_r3()
    hu = e.pi_huellen_r12()
    P = {"pi": ii["pi"], "soc": hu["soc"],
         "pi_teile": U(*[v for k, v in hu.items() if k not in ("soc", "gpio")]), "gpio": hu["gpio"],
         "fan": ii["cooler"], "fanplug": ii["fanplug"], "fanholder": ii["fanholder"]}
    if mit_kanal:
        P["duct"] = ii["duct"]
    if mit_wand:   # rechte Wand mit dem Einlass (Ausschnitt)
        P["tubcut"] = I(d.teil_unterteil(), box(60, 135, e.R3_LY - 1, e.R3_LY + 12, 45, 84))
    return P, g


def _head(fig, t):
    fig.text(0.01, 0.985, t, fontsize=12, weight="bold", va="top")
    fig.text(0.99, 0.985, MW, fontsize=9, color="#b00", ha="right", va="top")


def _lab(ax, proj, labels, fs=8.5):
    for txt, p, dx, dy in labels:
        u, v = proj(p)
        ax.annotate(txt, (u, v), (u + dx, v + dy), fontsize=fs, arrowprops=dict(arrowstyle="-", color="#333", lw=0.7),
                    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#999", lw=0.5))


def bilder(ziel=None, nr=()):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    cr = _cr()
    ziel = ziel or ZIEL
    os.makedirs(ziel, exist_ok=True)
    # 1 Gesamtansicht: Pi, Lüfter im Halter, Kanal zur rechten Wand
    P, g = _szene()
    nr = set(nr or "1234")
    fig = plt.figure(figsize=(16, 9), dpi=100)
    _head(fig, "Runde 12: Lüfter 30 × 30 × 7,5 im Halter (20, orange) + Luftkanal (21, blau) – Gehäuse unverändert")
    img, proj = cr.render(P, [-0.45, -0.75, 0.85], W=900, H=760, zoom=1.0)
    ax = fig.add_axes([0.0, 0.02, 0.56, 0.92]); ax.imshow(img); ax.set_axis_off()
    _lab(ax, proj, [("rechte Wand mit Einlass (bestehend)", (70, e.R3_LY, 80), -40, -70),
                    ("21 Luftkanal (abziehbar)", (g["cx"] - 18, g["cy"], g["zt"]), -200, -60),
                    ("20 Lüfterhalter", (g["cx"] - 17, g["cy"] - 12, g["pl1"]), -200, 40),
                    ("Klipsfuss Kühler-Loch (3,5 / 9,5)", (*g["posts"][0], g["pl0"]), 60, -40),
                    ("Klipsfuss Kühler-Loch (61,5 / 46,5)", (*g["posts"][1], g["pz"] + 3), -230, 60),
                    ("GPIO-Leiste", (e.pi2w(20, 52.4)[0], e.pi2w(20, 52.4)[1], g["pz"] + 8.5), -60, 90),
                    ("Stecker FAN", (*e.pi2w(67.5, 44), g["pz"] + 6), -150, 110)])
    P2 = dict(P); P2.pop("duct"); P2.pop("tubcut")
    img2, proj2 = cr.render(P2, [-0.35, 0.45, 0.85], W=620, H=520, zoom=1.05)
    ax = fig.add_axes([0.56, 0.42, 0.43, 0.52]); ax.imshow(img2); ax.set_axis_off(); ax.set_title("ohne Kanal: Lüfter hängt unter der Platte", fontsize=9)
    z = zahlen(False)
    txt = ["Lüfter bläst nach unten; Unterseite %.1f mm über der Platine, %.1f mm über dem SoC (SoC 2,0 hoch: ANNAHME)."
           % (z["luefter_unten_ueber_platine"], e.FAN_LUFT_SOC),
           "Halter: Platte 34 × 34 × 2 (Öffnung Ø28) über dem Lüfter, 4 Klipsstifte Ø3 durch die Lüfterlöcher (24 mm);",
           "2 Arme mit Klipsfüssen (Ø2,8, Nase Ø3,6) in die 2 Kühler-Löcher Ø3 des Pi 5.",
           "Kanal: Schürze rastet unter der Platte ein (2 Nasen 0,35); Mündung x %.0f–%.0f vor dem Einlass." % e.LK12_MUND_X,
           "Kanal oben z %.1f, Deckel innen z %.1f: %.1f mm frei. Warme Luft frei zum Auslass links." % (g["zt"], e.R3_TOPZ, z["luft_bis_deckel"]),
           "Pi-Masse: Raspberry Pi 5 mechanical drawing (RP-008347),",
           "Auswertung Zeichnung + STEP: github.com/59psi/SporePrint (pi5_dims.scad)."]
    for i, t in enumerate(txt):
        fig.text(0.57, 0.40 - i * 0.055, t, fontsize=8.2, va="top", wrap=True)
    fig.savefig(os.path.join(ziel, "luefter12_1_Gesamtansicht.png")); plt.close(fig); print("1", flush=True)
    if nr == {"1"}:
        return

    # 2 Draufsicht mit Massen (2D, Pi-Zeichnung)
    import matplotlib.patches as mp
    fig = plt.figure(figsize=(14, 9), dpi=100)
    _head(fig, "Draufsicht Pi 5 (Koordinaten der offiziellen Zeichnung, mm): Lüfter, Halter, Klipsfüsse, Bauteile")
    ax = fig.add_axes([0.05, 0.06, 0.62, 0.86]); ax.set_aspect("equal")
    ax.add_patch(mp.FancyBboxPatch((0, 0), 85, 56, boxstyle="round,pad=0,rounding_size=3", fc="#2f8a4a", ec="k", alpha=0.35))
    for k, (x0, x1, y0, y1, h) in e.PI5_OBEN.items():
        ax.add_patch(mp.Rectangle((x0, y0), x1 - x0, y1 - y0, fc="#999" if k != "soc" else "#555", ec="k", lw=0.6, alpha=0.6))
        ax.text((x0 + x1) / 2, (y0 + y1) / 2, f"{k}\n{h:g}", fontsize=6.5, ha="center", va="center")
    for (x, y) in [(3.5, 3.5), (61.5, 3.5), (3.5, 52.5), (61.5, 52.5)]:
        ax.add_patch(mp.Circle((x, y), 1.35, fc="w", ec="k"))
    fx, fy = e.FAN_C_PI
    ax.add_patch(mp.Rectangle((fx - 15, fy - 15), 30, 30, fc="none", ec="#e07000", lw=2, ls="--"))
    ax.add_patch(mp.Rectangle((fx - 17, fy - 17), 34, 34, fc="#f5a040", ec="#e07000", alpha=0.25))
    for sx in (-1, 1):
        for sy in (-1, 1):
            ax.add_patch(mp.Circle((fx + sx * 12, fy + sy * 12), 1.5, fc="#e07000", ec="k", lw=0.5))
    for (x, y) in e.PI5_KUEHL_LOECHER:
        ax.plot([fx, x], [fy, y], color="#e07000", lw=6, alpha=0.35, solid_capstyle="butt")
        ax.add_patch(mp.Circle((x, y), e.LH12_POST_D / 2, fc="#f5a040", ec="#e07000"))
        ax.add_patch(mp.Circle((x, y), 1.5, fc="w", ec="r", lw=1.2))
        ax.annotate(f"Kühler-Loch Ø3\n({x:g} / {y:g})", (x, y), (x + (6 if x < 40 else -21), y + (5 if y < 30 else 3)), fontsize=8,
                    arrowprops=dict(arrowstyle="-", lw=0.6))
    ax.annotate("Lüfter 30 × 30, Mitte (%g / %g)\nSoC-Mitte (33,05 / 24,01)" % (fx, fy), (fx, fy), (fx - 27, fy + 19), fontsize=8,
                arrowprops=dict(arrowstyle="-", lw=0.6))
    ax.set_xlim(-6, 92); ax.set_ylim(-6, 62); ax.grid(alpha=0.3)
    ax.set_xlabel("x (mm) → Ethernet / USB (im Gehäuse: nach vorne)"); ax.set_ylabel("y (mm) → GPIO-Leiste (im Gehäuse: nach links)")
    t2 = ["Zahl unter dem Namen: Höhe über der Platine (mm).",
          "Kühler-Löcher: QUELLE Zeichnung RP-008347 «Ø3, 6 mm innen",
          "neben Loch 1 und Loch 4» -> (3,5 / 9,5), (61,5 / 46,5).",
          "Lüfter 2 mm Richtung microSD verschoben: Klipsstift",
          "unten rechts bleibt 2,3 mm vom Stecker CAM/DISP 0 weg.",
          "",
          "Abstände (check6.py luefter):"]
    try:
        import check6
        res = check6.luefter(drucken=False)
        t2 += ["  %-30s %5.1f mm" % (k, v) for k, v in sorted(res.items(), key=lambda r: r[1])[:12]]
    except Exception as ex:                       # Bild auch ohne Prüfung
        t2.append("  (Prüfung nicht gelaufen: %s)" % ex)
    for i, t in enumerate(t2):
        fig.text(0.69, 0.9 - i * 0.032, t, fontsize=8.8, va="top", family="monospace" if t.startswith("  ") else None)
    fig.savefig(os.path.join(ziel, "luefter12_2_Draufsicht_Masse.png")); plt.close(fig); print("2", flush=True)

    # 3 Schnitt durch den Kanal (y-z bei x = Lüftermitte)
    P, g = _szene()
    cut = box(g["cx"] - 200, g["cx"], -50, 300, -50, 300)
    Pc = {k: I(v, cut) for k, v in P.items()}
    fig = plt.figure(figsize=(14, 8), dpi=100)
    _head(fig, "Schnitt bei x = Lüftermitte: Frischluft vom Einlass durch den Kanal in den Lüfter, nach unten auf den SoC")
    img, proj = cr.render(Pc, [1.0, 0.0, 0.08], W=1300, H=640, zoom=1.0)
    ax = fig.add_axes([0.0, 0.0, 1.0, 0.93]); ax.imshow(img); ax.set_axis_off()
    _lab(ax, proj, [("Einlass (Schlitz, Regendach aussen)", (g["cx"], e.R3_LY + 1, 70), -90, -150),
                    ("Frischluft →", (g["cx"], 120, 71), -20, -5),
                    ("Kanalboden 1,6 (Brücke beim Druck)", (g["cx"], 125, g["boden1"]), -60, 80),
                    ("Lüfter (bläst nach unten)", (g["cx"], g["cy"] + 8, (g["fb"] + g["ft"]) / 2), 160, 70),
                    ("SoC", (g["cx"], e.pi2w(33, 24)[1], g["pz"] + 2), -60, 80)])
    fig.savefig(os.path.join(ziel, "luefter12_3_Schnitt_Luftweg.png")); plt.close(fig); print("3", flush=True)

    # 4 die beiden Teile in Druckrichtung
    fig = plt.figure(figsize=(14, 7), dpi=100)
    _head(fig, "Druckteile 20 + 21 in Druckrichtung (beide umgedreht, ohne Stützen)")
    for i, k in enumerate(("20", "21")):
        n, fn, h, rot, cnt, mat, inf, sup, bem = d.TEILE[k]
        img, proj = cr.render({"fanholder" if k == "20" else "duct": R(rot, fn())}, [-0.8, -1.0, 0.9], W=640, H=560, zoom=0.95)
        ax = fig.add_axes([i * 0.5, 0.06, 0.5, 0.84]); ax.imshow(img); ax.set_axis_off()
        ax.set_title(f"{k} {n}: {mat}\nFüllung {inf}, Stützen {sup}; {bem}", fontsize=9)
    fig.savefig(os.path.join(ziel, "luefter12_4_Druckteile.png")); plt.close(fig); print("4", flush=True)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "zahlen"
    if cmd == "zahlen":
        zahlen()
    elif cmd == "bilder":
        bilder(sys.argv[2] if len(sys.argv) > 2 else None, sys.argv[3:])
