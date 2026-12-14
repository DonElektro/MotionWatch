"""MoveEye Gehäuse v7 BETA-1 – Druckpaket (Besitzer 14.12.2026 21:48: «Beta-1 ohne Haube 42 … Bau-Infos in 5 Sprachen, mit Hinweis
«Beta – ungetestet» und den Punkten zum Nachmessen»). NICHT gedruckt, NICHT erprobt.

Beta-1 = alle v7-Beta-Teile aus beta7_teile.py OHNE Teil 42 Regenhaube (kommt als Beta-2 nach dem OK des Besitzers):
  neu / geändert  01 Unterteil (Lüftung Z-Labyrinth + Gaze, Tropfleisten, Taster-Rohr Rückwand, K1–K4 + Dome der Deckel-Einsätze fest,
                  Abtropflöcher; OHNE Dome / Schrauben für die Regenhaube 42 – Besitzer 14.12.2026 22:21: nie freigegeben), 02 Deckel FT90M,
                  06 Kopf SG90, 07 Seitendeckel SG90, 15 Käfig DS18B20 (kürzer), 16 Innenhalter (RJ45 / USB-A frei),
                  34 Transporthaube Beta (ohne Laschen, vorne 1,5 mm kürzer), 43 Regenhaube klein (Platzhalter)
  wie v6          03, 04, 05, 08, 10–14, 17–21, 35, 36, 37 (Bytes aus dem v6-Beta-ZIP, nur umbenannt)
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
DATUM = (2026, 12, 14, 0, 0, 0)

BETA1_NEU = ["01", "02", "06", "07", "15", "16", "34", "43"]           # aus beta7_teile.TEILE (ohne 42)
V6_GLEICH = ["03", "04", "05", "08", "10", "11", "12", "13", "14", "17", "18", "19", "20", "21", "35", "36", "37"]
NICHT_IN_BETA1 = ["42"]                                                 # Regenhaube: Beta-2 nach OK des Besitzers


def stl_bytes(v, f, name):
    tri = np.asarray(v, np.float64)[np.asarray(f)]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-20)
    a = np.zeros(len(tri), dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("c", "<u2")]))
    a["n"], a["v"] = n, tri
    kopf = ("MoveEye v7 Beta-1 " + name).encode("ascii", "replace")[:80].ljust(80, b" ")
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
    for nr in BETA1_NEU:
        name, fn, dreh = bt.TEILE[nr][0], bt.TEILE[nr][1], bt.TEILE[nr][2]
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
    L = ["# MoveEye Gehäuse v7 – Beta-1 (ungetestet)", "", "**%s**" % _de(D["hinweis"]), "", _de(D["masse"]), "",
         "Gehäuse v6 bleibt der Standard. v7 Beta ist eine eigene Linie (Release `geh7-beta-N`): ansehen, Probedruck, nachmessen.", "",
         "## Vor dem Druck nachmessen", ""]
    L += ["- " + _de(n) for n in D["nachmessen"]]
    L += ["", "## Was neu ist (gegenüber v6)", ""] + ["- " + _de(x) for x in D.get("neu", [])]
    L += ["", "## Nicht in Beta-1", "", "- " + _de(D.get("nicht_dabei", "")), "",
          "## Inhalt", "", "- `STL/` alle Druckteile (Drucklage), `Platten/` Druckplatten (3MF, Bambu Lab X2D 256 × 256 × 260; "
          "Platten auf 235,5 × 256 für beide Düsen verteilt)",
          "- `Teile_und_Einkauf_v7_Beta.md`, `Montage_v7_Beta.md`, `Nachmessen_v7_Beta.md`, `Pruefung_v7_Beta.txt`, `Bilder/`", "",
          _de(D["druck_hinweis"]), "", _de(D["ersetzt_nicht"]), ""]
    T = ["# Teile und Einkauf – Gehäuse v7 Beta-1 (ungetestet)", "", "| Nr | Teil | Stück | Material | Füllung | Stützen | liegt | ca. g | ca. h | Datei |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for t in D["teile"]:
        T.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s | `%s` |" % (t["nr"], _de(t["name"]), t["stueck"], t["material"], t["fuellung"],
                                                                       "ja" if t["stuetzen"] else "nein", _de(t["liegt"]), t["g"], t["h"], t["datei"]))
    T += ["", "## Druckplatten", ""] + ["- Platte %s (%s): %s – `%s`" % (p["id"], p["material"], ", ".join(p["teile"]), p["datei"]) for p in D["platten"]]
    T += ["", "## Einkauf (nur was bei v7 Beta neu oder anders ist; die vollständige Liste je Paket zeigt «Bauen» → Einkauf)", "",
          _de(D["einkauf_hinweis"]), "", "| Menge | Was | Preis CHF |", "|---|---|---|"]
    for b in D["einkauf"]:
        T.append("| %s | %s | %s%s |" % (b["menge"], _de(b["name"]), "≈ " if b.get("schaetzung") else "", "%.2f" % b["preis"] if b.get("preis") is not None else ""))
    M = ["# Montage – Gehäuse v7 Beta-1 (ungetestet)", "", _de(D["hinweis"]), ""]
    for s in D["schritte"]:
        M += ["## %d. %s" % (s["nr"], _de(s["titel"])), "", _de(s["text"]), ""]
    N = ["# Nachmessen – Gehäuse v7 Beta-1", "", "Alle Masse unten sind Annahmen oder aus dem Modell. Vor dem Druck messen; was nicht "
         "stimmt, dem Besitzer / Claude melden (dann Beta-N+1).", ""] + ["%d. %s" % (i + 1, _de(n)) for i, n in enumerate(D["nachmessen"])]
    return {"LIESMICH.md": "\n".join(L) + "\n", "Teile_und_Einkauf_v7_Beta.md": "\n".join(T) + "\n", "Montage_v7_Beta.md": "\n".join(M) + "\n",
            "Nachmessen_v7_Beta.md": "\n".join(N) + "\n", "Pruefung_v7_Beta.txt": pruef_txt}


# ---------------------------------------------------------------------------------------------------------------- Prüfung
def pruefung():
    """beta7_pruefen.py (A ohne Regenhaube, C feste Teile, Druckbett / Überhang je Teil) – OHNE die Teile zur Regenhaube 42
    (Abschnitte B, D, Kurzfassung 42 und die Zeilen «Regenhaube ∩ …»: die Haube gehört nicht zu Beta-1)"""
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, BETA7_OUT=os.path.join(tmp, "STL"))
        r = subprocess.run([sys.executable, os.path.join(HERE, "beta7_pruefen.py")], cwd=HERE, env=env, capture_output=True, text=True)
        if r.returncode:
            sys.exit("beta7_pruefen.py: " + r.stderr[-2000:])
        txt = open(os.path.join(tmp, "Pruefung_Beta7.txt"), encoding="utf-8").read()
    return pruefung_filtern(txt)


def pruefung_filtern(txt):
    out, weg = [], False
    for z in txt.splitlines():
        if z.startswith(("B – ", "D – ", "Regenhaube 42")):
            weg = True
        elif z.startswith(("A – ", "C – ")):
            weg = False
        if weg or z.startswith("42 ") or "Regenhaube ∩" in z:
            continue
        out.append(z.replace("MoveEye Gehäuse v7 BETA – Prüfung", "MoveEye Gehäuse v7 Beta-1 – Prüfung"))
    out += ["", "Nicht in Beta-1: Teil 42 Regenhaube (Beta-2) und keine Dome / Schrauben im Unterteil für ihre Befestigung (Besitzer 14.12.2026 22:21)."]
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------------------------------------------------------- Bilder
def bilder(ziel):
    """die Bilder ohne Regenhaube (wie beta7_vorschau.py 00 und 04–09; 01–03 zeigen Teil 42 und gehören zu Beta-2)"""
    import beta7_vorschau as bv
    import matplotlib.pyplot as plt
    bv.TITEL = "MoveEye Gehäuse v7 Beta-1 – nicht gedruckt, ungetestet"
    vf, GRAU, HELL, ORANGE = bv.vf, bv.GRAU, bv.HELL, bv.ORANGE
    tub, lid = bt.teil_unterteil(), bt.teil_deckel()
    T, L = vf(tub), vf(lid)
    P_, K_, B_ = vf(bt.v6_manifold("g_pan")), vf(bt.v6_manifold("g_tilt")), vf(bt.v6_manifold("g_base"))
    import beta7_transport as btr
    H34 = vf(btr.teil_transporthaube())
    ges = [(T[0], T[1], GRAU), (L[0], L[1], HELL), (P_[0], P_[1], HELL), (K_[0], K_[1], ORANGE), (B_[0], B_[1], GRAU)]
    bb = ([-80, -52, -3], [172, 184, 215])
    bv.bilder_reihe(ziel, "v7_Beta1_1_Gesamtansicht.png", "Gehäuse v7 Beta-1 – Gesamtansicht",
                    [(ges, -150, 22, "vorne links", bb), (ges, -30, 22, "vorne rechts", bb), (ges, 60, 25, "hinten rechts", bb)],
                    "Neu: Z-Labyrinth links (Auslass) und rechts (Einlass, gleiche Stelle wie v6), Tropfleiste über der Stirnwand, "
                    "Tropfnase über dem Taster (Rückwand), Kopf SG90 / Deckel FT90M. Ohne Regenhaube 42 und ohne "
                    "Befestigung dafür.")
    bv.bilder_reihe(ziel, "v7_Beta1_2_Transporthaube_34.png", "Teil 34 Beta Transporthaube (ohne Laschen) aufgesetzt",
                    [(ges + [(H34[0], H34[1], bv.HAUBE)], -150, 22, "vorne links", bb), (ges + [(H34[0], H34[1], bv.HAUBE)], 30, 22, "hinten rechts", bb)],
                    "Wie v6 34 ohne Laschen; Rand nur vorne 1,5 mm kürzer (steht nicht auf der Tropfleiste). Vorderer TPU-Streifen beim "
                    "Einkleben 1,5 mm schmaler zuschneiden (5,7 statt 7,2 mm). Gummiband rechts nur ca. 2 mm auf der Lüftungshaube – beim Test beobachten.")
    bv.bilder_reihe(ziel, "v7_Beta1_3_Unterteil_01.png", "Teil 01 Unterteil (Beta-1)",
                    [([(T[0], T[1], GRAU)], -140, 25, "vorne links: Tropfleiste, Auslass links"),
                     ([(T[0], T[1], GRAU)], 40, 25, "hinten rechts: Einlass, Taster"),
                     ([(T[0], T[1], GRAU)], -60, 62, "innen: K1–K4, Rippen, Deckel-Dome")],
                    "K1 Mikrofon-Rahmen, K2 Konsole USB-Soundkarte (Tablar 21 mm, 2 Kabelbinder), K3 Tablar PCA9685, K4 Bock PAM8403 fest; "
                    "Dome der Deckel-Einsätze mit 45°-Keil; DS18B20-Tasche kürzer (x 8–35); Taster-Rohr an der Rückwand (24 mm, Höhe 33 = Annahme); "
                    "Abtropflöcher Ø 4 mit Gaze-Falz.")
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
    bv.speichern(fig, ziel, "v7_Beta1_4_Lueftung_Schnitte.png")
    cut_bb = ([0, 30, 85], [80, 102, 102])
    bv.bilder_reihe(ziel, "v7_Beta1_5_Deckel_02_FT90M.png", "Teil 02 Deckel: Sitz FT90M (Laschen 2,5 mm höher – Dreh-Adapter entfällt)",
                    [([(L[0], L[1], HELL)], -120, 35, "oben: Sockel", cut_bb), ([(L[0], L[1], HELL)], -120, -40, "unten: Tasche für die Laschen", cut_bb)],
                    "FeeTech FT90M (Masse des Besitzers 13.12.2026).")
    K, S = vf(bt.teil_kopf()), vf(bt.teil_seitendeckel())
    bv.bilder_reihe(ziel, "v7_Beta1_6_Kopf_06_Seitendeckel_07_SG90.png", "Teile 06 Kopf + 07 Seitendeckel für SG90",
                    [([(K[0], K[1], ORANGE)], -40, 20, "Kopf 06 SG90"), ([(S[0], S[1], ORANGE)], 60, 20, "Seitendeckel 07 SG90 (Stützen nötig?)")],
                    "Wie die Spezialteile 6.3.6 (provisorisch), jetzt fest in der Beta. Seitendeckel 07: ob er Stützen braucht, beim Probedruck prüfen.")
    inn = bt.teil_innenhalter()
    I_ = vf(inn)
    pp_ = vf(bt.v6_manifold("i_pi_ports")); x12 = vf(bt.v6_manifold("i_x1206"))
    bv.bilder_reihe(ziel, "v7_Beta1_7_Innenhalter_16.png", "Teil 16 Innenhalter X1206: Aussparungen RJ45 (Pi) und USB-A (X1206)",
                    [([(I_[0], I_[1], bv.WEISS), (pp_[0], pp_[1], bv.BLAU), (x12[0], x12[1], (0.2, 0.45, 0.25))], -130, 35, "Beta-1",
                      ([30, 0, 0], [140, 135, 70]))], "Rahmen 16 wie gebaut (Besitzer 14.12. 20:59: «Es reicht»).")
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
    a = ap.parse_args(argv)
    D = json.load(open(DATEN, encoding="utf-8"))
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
