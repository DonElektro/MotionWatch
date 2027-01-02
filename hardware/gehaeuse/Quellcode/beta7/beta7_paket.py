"""MoveEye Gehäuse v7 BETA-4 – Druckpaket. Beta-4 (gehaeuse-6, 02.01.2027): 01 mit Loch für die Ladebuchse, Halter der Lade-LED und Mulde der
Folientastatur, Einlass rechts 15 mm tiefer, 43 neu (Haube über der Ladebuchse), 20 und 21 entfallen (SSD-Karte mit zwei Lüftern).

Beta-3 (Freigabe Besitzer 29.12.2026 23:58): Weitwinkel-Kamera 12° nach unten, Tablar K2
weiter hinten, Bandhaken 42 und U-Teil 45 stärker, Deckelfuge 0,3, Loch Ø 10 im Tablar K3, Rippen unter den Lüftungshauben, Kammklemme
10 / 11 und Dichtung 13 mit engeren Ecken, Innenhalter 16 mit breiteren Lippen, Rippe der Transporthaube 34 1 mm kürzer; 08 (Form wie v6)
und 43 anders gedreht, 07 und 42 mit Stützen, Schraubenliste vollständig. NICHT gedruckt, NICHT erprobt.

Vorher: Beta-2 (Besitzer 15.12.2026 08:45 «Beta-2 gleich wie Beta-1 … veröffentlichen bei grünem CI», 09:16
Freigabe mit Codewort). NICHT gedruckt, NICHT erprobt. Beta-1 (14.12.2026 21:48) war dasselbe ohne Regenhaube 42.

Beta-2 = alle v7-Beta-Teile aus beta7_teile.py MIT Teil 42 Regenhaube und Teil 45 U-Teil vorne (Form: beta7_haube.py, vom Besitzer
freigegebene Endfassung 15.12.2026 08:41, real-gehaeuse-beta 2430ae0 – hier nichts an der Form geändert):
  neu / geändert  01 Unterteil (Lüftung Z-Labyrinth + Gaze, Tropfleisten, Taster-Rohr Rückwand, K1–K4 + Dome der Deckel-Einsätze fest,
                  Abtropflöcher; OHNE Dome / Schrauben für die Regenhaube 42 – Besitzer 14.12.2026 22:21: nie freigegeben), 02 Deckel FT90M,
                  06 Kopf SG90, 07 Seitendeckel SG90, 15 Käfig DS18B20 (kürzer), 16 Innenhalter (RJ45 / USB-A frei),
                  34 Transporthaube Beta (ohne Laschen, vorne 1,5 mm kürzer), 43 Regenhaube klein (Platzhalter),
                  42 Regenhaube (Gummiband in den Bandhaken), 45 U-Teil vorne (4 Kunststoffschrauben 3 × 10 an 42)
  Beta-3 dazu     10, 11, 13 (engere Ecken), 08 (Form wie v6, auf der Rückseite liegend)
  wie v6          03, 04, 05, 12, 14, 17–19, 35, 36, 37 (Bytes aus dem v6-Beta-ZIP, nur umbenannt)
  aus Spezialteile 44 Taster-Stopfen (Dokumente/Nachruesten/Taster_Stopfen.stl)
  entfallen       38–41 Klebehalter (fest im Unterteil), Taster-Führung, Kopf / Seitendeckel SG90 provisorisch, Dreh-Adapter

Texte (LIESMICH, Teile + Einkauf, Montage, Nachmessen) kommen aus simulator3d/inhalte/gehaeuse/v7_beta.json (Deutsch) – EINE Quelle
für die Werkstatt in MoveEye / Simulator und das ZIP. Das ZIP ist bei gleichen Quellen Byte für Byte gleich (feste Datumsangaben).

    python3 beta7_paket.py ZIEL.zip [--v6zip DATEI] [--ohne-bilder] [--ohne-pruefung]
"""
import io
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import zipfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import beta7_teile as bt                                    # noqa: E402

REPO = bt.REPO
sys.path.insert(0, os.path.join(REPO, "werkzeuge"))
import platte_packen as pp                                   # noqa: E402

ORDNER = "MoveEye_Gehaeuse_v7_Beta"
PREFIX = "MoveEye_v7-Beta_"
DATEN = os.path.join(REPO, "simulator3d", "inhalte", "gehaeuse", "v7_beta.json")
V6ZIP = os.path.join(REPO, "hardware", "gehaeuse_v6_beta", "MoveEye_Gehaeuse_v6_Beta.zip")
TASTER_STOPFEN = os.path.join(REPO, "hardware", "gehaeuse", "Dokumente", "Nachruesten", "Taster_Stopfen.stl")
DATUM = (2027, 1, 2, 0, 0, 0)
BETA = "Beta-4"
BETT_EINE_DUESE = (256.0, 256.0)                     # Bambu X2D mit einer Düse (für Teile, die nur so passen)

BETA_NEU = ["01", "02", "06", "07", "08", "10", "11", "13", "15", "16", "34", "43", "45"]     # aus beta7_teile.TEILE (Funktion + Drucklage dort)
HAUBE_NR = "42"                                                         # Regenhaube: beta7_haube.teil_regenhaube, Drucklage DRUCK_DREHUNG
V6_GLEICH = ["03", "04", "05", "12", "14", "17", "18", "19", "35", "36", "37"]


def stl_bytes(v, f, name):
    tri = np.asarray(v, np.float64)[np.asarray(f)]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-20)
    a = np.zeros(len(tri), dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("c", "<u2")]))
    a["n"], a["v"] = n, tri
    kopf = ("MoveEye v7 " + BETA + " " + name).encode("ascii", "replace")[:80].ljust(80, b" ")
    return kopf + struct.pack("<I", len(tri)) + a.tobytes()


def druck_netz(m, drehung):
    """Manifold -> (v, f) in Drucklage: gedreht, unten z 0, Mitte x / y bei 0 (wie die v6-STL)"""
    if any(drehung):
        m = m.rotate(list(map(float, drehung)))
    v, f = bt.netz(m)
    lo, hi = v.min(0), v.max(0)
    v = v - np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]])
    return v, f


def v6_stl_namen(z):
    """Nummer -> (Name im ZIP, Name ohne Präfix) der v6-Beta-STL"""
    out = {}
    for n in z.namelist():
        b = os.path.basename(n)
        if n.endswith(".stl") and b.startswith("MoveEye_v6-Test_"):
            rest = b[len("MoveEye_v6-Test_"):]
            out[rest[:2]] = (n, rest)
    return out


def teile_stl(v6zip):
    """-> {nr: (Dateiname im ZIP «STL/…», bytes)}"""
    out = {}
    import beta7_haube as bh
    for nr in BETA_NEU + [HAUBE_NR]:
        name, fn, dreh = bt.TEILE[nr][0], bt.TEILE[nr][1], bt.TEILE[nr][2]
        if nr == HAUBE_NR:                                   # TEILE["42"] nennt keine Funktion: die Haube steht in beta7_haube
            fn, dreh = bh.teil_regenhaube, bh.DRUCK_DREHUNG
        v, f = druck_netz(fn(), dreh)
        out[nr] = ("STL/%s%s_%s.stl" % (PREFIX, nr, name), stl_bytes(v, f, nr + " " + name))
        print("  %s %-34s %7d Dreiecke" % (nr, name, len(f)), flush=True)
    with zipfile.ZipFile(v6zip) as z:
        alt = v6_stl_namen(z)
        for nr in V6_GLEICH:
            n, rest = alt[nr]
            out[nr] = ("STL/" + PREFIX + rest, z.read(n))
    with open(TASTER_STOPFEN, "rb") as fh:
        out["44"] = ("STL/%s44_Taster_Stopfen.stl" % PREFIX, fh.read())
    return out


def platten(D, stl):
    """-> {Datei «Platten/…3mf»: bytes} nach v7_beta.json «platten» (eine Platte je Eintrag, sonst Abbruch)"""
    stueck = {t["nr"]: int(t.get("stueck_platte", t["stueck"])) for t in D["teile"]}
    out = {}
    for p in D["platten"]:
        tl = []
        for nr in p["teile"]:
            fn, b = stl[nr]
            tl.append({"name": os.path.basename(fn)[len(PREFIX):-4], "tri": pp.wp_stl_lesen(b), "menge": stueck[nr]})
        r = pp.wp_verteilen(tl)
        if r["zu_gross"] and len(tl) == 1 and tl[0]["menge"] == 1:
            # Beta-2: die Regenhaube 42 (249 × 232) passt nicht in die Fläche beider Düsen (235,5 × 256, Rand 5) – allein auf das
            # ganze Bett einer Düse (256 × 256, Rand 2; beta7_pruefen: «Druckbett 256 × 256 × 260: OK»)
            r = pp.wp_verteilen(tl, bett=BETT_EINE_DUESE, rand=2.0)
            if not r["zu_gross"]:
                print("  Platte %s: ganzes Bett einer Düse (256 × 256)" % p["id"], flush=True)
        if r["zu_gross"] or len(r["platten"]) != 1:
            sys.exit("Platte %s passt nicht auf eine Platte X2D: %s" % (p["id"], r))
        out[p["datei"]] = pp.wp_3mf(tl, r["platten"][0])
        print("  Platte %s: %s" % (p["id"], ", ".join(p["teile"])), flush=True)
    return out


# ---------------------------------------------------------------------------------------------------------------- Texte (de)
def _de(x):
    return x.get("de", "") if isinstance(x, dict) else str(x)


def texte(D, pruef_txt):
    """-> {Datei: str} LIESMICH.md, Teile_und_Einkauf_v7_Beta.md, Montage_v7_Beta.md, Nachmessen_v7_Beta.md, Pruefung_v7_Beta.txt"""
    L = ["# MoveEye Gehäuse v7 – %s (ungetestet)" % BETA, "", "**%s**" % _de(D["hinweis"]), "", _de(D["masse"]), "",
         "Gehäuse v6 bleibt der Standard. v7 Beta ist eine eigene Linie (Release `geh7-beta-N`): ansehen, Probedruck, nachmessen.", "",
         "## Vor dem Druck nachmessen", ""]
    L += ["- " + _de(n) for n in D["nachmessen"]]
    L += ["", "## Was neu ist (gegenüber v6)", ""] + ["- " + _de(x) for x in D.get("neu", [])]
    L += ["", "## Nicht in %s" % BETA, "", "- " + _de(D.get("nicht_dabei", "")), "",
          "## Inhalt", "", "- `STL/` alle Druckteile (Drucklage), `Platten/` Druckplatten (3MF, Bambu Lab X2D 256 × 256 × 260; "
          "Platten auf 235,5 × 256 für beide Düsen verteilt; die Regenhaube 42 braucht die ganze Platte)",
          "- `Teile_und_Einkauf_v7_Beta.md`, `Montage_v7_Beta.md`, `Nachmessen_v7_Beta.md`, `Pruefung_v7_Beta.txt`, `Bilder/`", "",
          _de(D["druck_hinweis"]), "", _de(D["ersetzt_nicht"]), ""]
    T = ["# Teile und Einkauf – Gehäuse v7 %s (ungetestet)" % BETA, "", "| Nr | Teil | Stück | Material | Füllung | Stützen | liegt | ca. g | ca. h | Datei |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for t in D["teile"]:
        T.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s | `%s` |" % (t["nr"], _de(t["name"]), t["stueck"], t["material"], t["fuellung"],
                                                                       "ja" if t["stuetzen"] else "nein", _de(t["liegt"]), t["g"], t["h"], t["datei"]))
    T += ["", "## Druckplatten", ""] + ["- Platte %s (%s): %s – `%s`" % (p["id"], p["material"], ", ".join(p["teile"]), p["datei"]) for p in D["platten"]]
    T += ["", "## Einkauf (nur was bei v7 Beta neu oder anders ist; die vollständige Liste je Paket zeigt «Bauen» → Einkauf)", "",
          _de(D["einkauf_hinweis"]), "", "| Menge | Was | Preis CHF |", "|---|---|---|"]
    for b in D["einkauf"]:
        T.append("| %s | %s | %s%s |" % (b["menge"], _de(b["name"]), "≈ " if b.get("schaetzung") else "", "%.2f" % b["preis"] if b.get("preis") is not None else ""))
    M = ["# Montage – Gehäuse v7 %s (ungetestet)" % BETA, "", _de(D["hinweis"]), ""]
    for s in D["schritte"]:
        M += ["## %d. %s" % (s["nr"], _de(s["titel"])), "", _de(s["text"]), ""]
    N = ["# Nachmessen – Gehäuse v7 %s" % BETA, "", "Alle Masse unten sind Annahmen oder aus dem Modell. Vor dem Druck messen; was nicht "
         "stimmt, dem Besitzer / Claude melden (dann Beta-N+1).", ""] + ["%d. %s" % (i + 1, _de(n)) for i, n in enumerate(D["nachmessen"])]
    return {"LIESMICH.md": "\n".join(L) + "\n", "Teile_und_Einkauf_v7_Beta.md": "\n".join(T) + "\n", "Montage_v7_Beta.md": "\n".join(M) + "\n",
            "Nachmessen_v7_Beta.md": "\n".join(N) + "\n", "Pruefung_v7_Beta.txt": pruef_txt}


# ---------------------------------------------------------------------------------------------------------------- Prüfung
def pruefung():
    """beta7_pruefen.py ganz (A ohne Regenhaube, B / D mit Regenhaube 42, C feste Teile, E U-Teil 45 + Gummiband, Druckbett / Überhang
    je Teil) – das Paket enthält die Haube, darum nichts weggefiltert"""
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, BETA7_OUT=os.path.join(tmp, "STL"))
        r = subprocess.run([sys.executable, os.path.join(HERE, "beta7_pruefen.py")], cwd=HERE, env=env, capture_output=True, text=True)
        if r.returncode:
            sys.exit("beta7_pruefen.py: " + r.stderr[-2000:])
        txt = open(os.path.join(tmp, "Pruefung_Beta7.txt"), encoding="utf-8").read()
    return pruefung_filtern(txt)


def pruefung_filtern(txt):
    out = [z.replace("MoveEye Gehäuse v7 BETA – Prüfung", "MoveEye Gehäuse v7 %s – Prüfung" % BETA) for z in txt.splitlines()]
    out += ["", "%s: mit Teil 42 Regenhaube und Teil 45 U-Teil vorne (4 Kunststoffschrauben 3 × 10); keine Dome / Schrauben im "
            "Unterteil für die Haube (Besitzer 14.12.2026 22:21) – die Haube hält mit dem Gummiband." % BETA]
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------------------------------------------------------- Bilder
def bilder(ziel):
    """die Bilder wie Beta-1 (beta7_vorschau.py 00 und 04–09) und dazu die Bilder der Regenhaube 42 / U-Teil 45 (haube_bilder)"""
    import beta7_vorschau as bv
    import matplotlib.pyplot as plt
    bv.TITEL = "MoveEye Gehäuse v7 %s – nicht gedruckt, ungetestet" % BETA
    vf, GRAU, HELL, ORANGE = bv.vf, bv.GRAU, bv.HELL, bv.ORANGE
    tub, lid = bt.teil_unterteil(), bt.teil_deckel()
    T, L = vf(tub), vf(lid)
    P_, K_, B_ = vf(bt.v6_manifold("g_pan")), vf(bt.v6_manifold("g_tilt")), vf(bt.v6_manifold("g_base"))
    import beta7_transport as btr
    H34 = vf(btr.teil_transporthaube())
    ges = [(T[0], T[1], GRAU), (L[0], L[1], HELL), (P_[0], P_[1], HELL), (K_[0], K_[1], ORANGE), (B_[0], B_[1], GRAU)]
    bb = ([-80, -52, -3], [172, 184, 215])
    bv.bilder_reihe(ziel, "v7_Beta4_1_Gesamtansicht.png", "Gehäuse v7 Beta-4 – Gesamtansicht (ohne Regenhaube)",
                    [(ges, -150, 22, "vorne links", bb), (ges, -30, 22, "vorne rechts", bb), (ges, 60, 25, "hinten rechts", bb)],
                    "Neu: Z-Labyrinth links (Auslass) und rechts (Einlass, seit Beta-4 15 mm tiefer), Tropfleiste über der Stirnwand, "
                    "Tropfnase über dem Taster (Rückwand), Kopf SG90 / Deckel FT90M. Regenhaube 42 + U-Teil 45: Bilder «Haube_…» "
                    "(keine Befestigung am Unterteil, nur Gummiband).")
    bv.bilder_reihe(ziel, "v7_Beta4_2_Transporthaube_34.png", "Teil 34 Beta Transporthaube (ohne Laschen) aufgesetzt",
                    [(ges + [(H34[0], H34[1], bv.HAUBE)], -150, 22, "vorne links", bb), (ges + [(H34[0], H34[1], bv.HAUBE)], 30, 22, "hinten rechts", bb)],
                    "Wie v6 34 ohne Laschen; Rand nur vorne 1,5 mm kürzer (steht nicht auf der Tropfleiste). Vorderer TPU-Streifen beim "
                    "Einkleben 1,5 mm schmaler zuschneiden (5,7 statt 7,2 mm). Gummiband rechts nur ca. 2 mm auf der Lüftungshaube – beim Test beobachten.")
    bv.bilder_reihe(ziel, "v7_Beta4_3_Unterteil_01.png", "Teil 01 Unterteil (Beta-4)",
                    [([(T[0], T[1], GRAU)], -140, 25, "vorne links: Tropfleiste, Auslass links"),
                     ([(T[0], T[1], GRAU)], 40, 25, "hinten rechts: Einlass, Taster"),
                     ([(T[0], T[1], GRAU)], -60, 62, "innen: K1–K4, Rippen, Deckel-Dome")],
                    "K1 Mikrofon-Rahmen, K2 Konsole USB-Soundkarte (Tablar, Beta-3 rund 9 mm weiter hinten, 2 Kabelbinder), K3 Tablar PCA9685 (Loch Ø 10 über der Schraube des Innenhalters), K4 Bock PAM8403 fest; "
                    "Dome der Deckel-Einsätze mit 45°-Keil; DS18B20-Tasche kürzer (x 8–35); Taster-Rohr an der Rückwand (24 mm, Höhe 33 = Annahme); "
                    "Abtropflöcher Ø 4 mit Gaze-Falz.")
    R43 = vf(bt.haube43_am_geraet())
    H = vf(bt.D(tub, bt.B(-30, 105, -40, 180, -10, 120)))            # nur die hintere Hälfte
    hinten = ([100, -12, -1], [186, 143, 95])
    bv.bilder_reihe(ziel, "v7_Beta4_8_Rueckwand.png", "Beta-4: Rückwand mit Ladebuchse, Lade-LED und Folientastatur",
                    [([(H[0], H[1], GRAU)], 0, 8, "ohne Haube 43", hinten), ([(H[0], H[1], GRAU), (R43[0], R43[1], bv.HAUBE)], 25, 20, "mit Haube 43", hinten),
                     ([(H[0], H[1], GRAU)], -150, 35, "innen: Halter der Lade-LED, Taster-Rohr", hinten)],
                    "Loch Ø 12 für die Ladebuchse, 2 Löcher Ø 2,5 für Haube 43, Öffnung Ø 5,2 für die RGB-Lade-LED, Mulde 71 × 21 × 1 mm und Schlitz 15 × 4 mm "
                    "für die Folientastatur. Masse der Zukaufteile angenommen: vor dem Druck nachmessen.")
    # Lüftung, Deckel, Kopf, Innenhalter, Kleinteile: die Funktionen von beta7_vorschau.main ohne Haube 42 (Bilder 05–09)
    import numpy as np_
    fig, axs = plt.subplots(1, 3, figsize=(15, 5.6))
    for ax, (x, titel_, ylim) in zip(axs, ((60.0, "Auslass links (Schnitt x 60)", (-14, 16)), (95.0, "Einlass rechts (Schnitt x 95)", (118, 148)),
                                            (40.0, "Stirnwand: Tropfleiste (Schnitt y 40)", None))):
        if ylim is None:
            for pg in bt._perm(tub, (0, 2, 1)).slice(40.0).to_polygons():
                pg = np_.array(pg); ax.fill(pg[:, 0], pg[:, 1], color="#9aa0a6", ec="k", lw=0.6)
            ax.set_xlim(-12, 25); ax.set_ylim(55, 92)
        else:
            for pg in bt._perm(tub, (1, 2, 0)).slice(x).to_polygons():
                pg = np_.array(pg); ax.fill(pg[:, 0], pg[:, 1], color="#9aa0a6", ec="k", lw=0.6)
            ax.set_xlim(*ylim); ax.set_ylim(30, 90)
        ax.set_aspect("equal"); ax.set_title(titel_); ax.grid(alpha=0.3)
    fig.suptitle("Z-Labyrinth: Luft aussen nach unten offen, innen hoch; Gaze innen eingeklebt – Schnitte durch das Unterteil", fontsize=12)
    bv.speichern(fig, ziel, "v7_Beta4_4_Lueftung_Schnitte.png")
    cut_bb = ([0, 30, 85], [80, 102, 102])
    bv.bilder_reihe(ziel, "v7_Beta4_5_Deckel_02_FT90M.png", "Teil 02 Deckel: Sitz FT90M (Laschen 2,5 mm höher – Dreh-Adapter entfällt)",
                    [([(L[0], L[1], HELL)], -120, 35, "oben: Sockel", cut_bb), ([(L[0], L[1], HELL)], -120, -40, "unten: Tasche für die Laschen", cut_bb)],
                    "FeeTech FT90M (Masse des Besitzers 13.12.2026).")
    K, S = vf(bt.teil_kopf()), vf(bt.teil_seitendeckel())
    bv.bilder_reihe(ziel, "v7_Beta4_6_Kopf_06_Seitendeckel_07_SG90.png", "Teile 06 Kopf + 07 Seitendeckel für SG90",
                    [([(K[0], K[1], ORANGE)], -40, 20, "Kopf 06 SG90"), ([(S[0], S[1], ORANGE)], 60, 20, "Seitendeckel 07 SG90 (mit Stützen drucken)")],
                    "Wie die Spezialteile 6.3.6 (provisorisch), jetzt fest in der Beta. Seitendeckel 07 druckt mit Stützen (liegt nur auf rund 50 mm² auf).")
    inn = bt.teil_innenhalter()
    I_ = vf(inn)
    pp_ = vf(bt.v6_manifold("i_pi_ports").translate([0, 0, bt.PI_Z - 49.0])); x12 = vf(bt.v6_manifold("i_x1206"))
    bv.bilder_reihe(ziel, "v7_Beta4_7_Innenhalter_16.png", "Teil 16 Innenhalter X1206: Aussparungen RJ45 (Pi) und USB-A (X1206)",
                    [([(I_[0], I_[1], bv.WEISS), (pp_[0], pp_[1], bv.BLAU), (x12[0], x12[1], (0.2, 0.45, 0.25))], -130, 35, "Beta-4",
                      ([30, 0, 0], [140, 135, 70]))], "Rahmen 16 wie gebaut (Besitzer 14.12. 20:59: «Es reicht»); Beta-3: breitere Ecklippen, Schrauben M3 × 8.")
    # Regenhaube 42 + U-Teil 45 + Gummiband: die Bilder von beta7_vorschau.haube_bilder (ohne Vergleich mit Skizzen / Fotos)
    with tempfile.TemporaryDirectory() as tmp:
        for n, pf in sorted(bv.haube_bilder(tmp).items()):
            if n.startswith(("Haube_", "U_Teil_")) and n.endswith(".png"):
                shutil.copyfile(pf, os.path.join(ziel, "v7_Beta4_" + n))
    print("  Bilder fertig", flush=True)


# ---------------------------------------------------------------------------------------------------------------- ZIP
def _zip_schreiben(pfad, dateien):
    with zipfile.ZipFile(pfad, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for n in sorted(dateien):
            zi = zipfile.ZipInfo(ORDNER + "/" + n, DATUM)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            z.writestr(zi, dateien[n])


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("ziel")
    ap.add_argument("--v6zip", default=V6ZIP)
    ap.add_argument("--ohne-bilder", action="store_true")
    ap.add_argument("--ohne-pruefung", action="store_true")
    ap.add_argument("--bilder-aus", help="fertige Bilder aus diesem Ordner nehmen (schneller)")
    ap.add_argument("--pruefung-aus", help="fertige Pruefung_Beta7.txt nehmen (schneller)")
    ap.add_argument("--nur-texte", action="store_true", help="nur Anleitungen neu, alle anderen Dateien Byte für Byte aus dem vorhandenen ZIP")
    a = ap.parse_args(argv)
    D = json.load(open(DATEN, encoding="utf-8"))
    if a.nur_texte:
        with zipfile.ZipFile(a.ziel) as z:
            dateien = {n[len(ORDNER) + 1:]: z.read(n) for n in z.namelist()}
        for n, s in texte(D, dateien["Pruefung_v7_Beta.txt"].decode("utf-8")).items():
            dateien[n] = s.encode("utf-8")
        _zip_schreiben(a.ziel, dateien)
        print("Texte neu: %s (%d Dateien)" % (a.ziel, len(dateien)))
        return
    print("STL …", flush=True)
    stl = teile_stl(a.v6zip)
    for t in D["teile"]:
        if stl[t["nr"]][0] != t["datei"]:
            sys.exit("v7_beta.json: Teil %s heisst %s, das Paket schreibt %s" % (t["nr"], t["datei"], stl[t["nr"]][0]))
    if set(stl) != {t["nr"] for t in D["teile"]}:
        sys.exit("v7_beta.json «teile» passt nicht zu den Teilen des Pakets: %s" % sorted(set(stl) ^ {t["nr"] for t in D["teile"]}))
    dateien = {fn: b for fn, b in stl.values()}
    print("Platten …", flush=True)
    dateien.update(platten(D, stl))
    if a.pruefung_aus:
        pt = pruefung_filtern(open(a.pruefung_aus, encoding="utf-8").read())
    elif a.ohne_pruefung:
        pt = "(Prüfung nicht gerechnet)\n"
    else:
        print("Prüfung (beta7_pruefen.py, einige Minuten) …", flush=True)
        pt = pruefung()
    for n, s in texte(D, pt).items():
        dateien[n] = s.encode("utf-8")
    if not a.ohne_bilder:
        bd = a.bilder_aus
        if not bd:
            bd = tempfile.mkdtemp(prefix="beta7_bilder_")
            print("Bilder …", flush=True)
            bilder(bd)
        for n in sorted(os.listdir(bd)):
            if n.endswith(".png"):
                dateien["Bilder/" + n] = open(os.path.join(bd, n), "rb").read()
    for n in D.get("dokumente", []):
        if n not in dateien:
            sys.exit("v7_beta.json «dokumente»: %s fehlt im Paket" % n)
    _zip_schreiben(a.ziel, dateien)
    print("geschrieben: %s (%d Dateien, %.1f MB)" % (a.ziel, len(dateien), os.path.getsize(a.ziel) / 1e6))


if __name__ == "__main__":
    main(sys.argv[1:])
