#!/usr/bin/env python3
"""Gehäuse v7 BETA in der Werkstatt «Bauen» (MoveEye /build und Simulator Mehr → Bauen), Besitzer 14.12.2026 19:16: «… dass alles in
der Werkstatt von MoveEye landet als Beta Version d.h. das jetzige Modell bleibt nach wie vor auf der Homepage». Fragebogen 21:44:
Auswahl «v6 (Standard) · v7 Beta · 5.4 (ältere)», 3D-Modell «alle wie v6», Platte zusammenstellen mit den v7-Teilen.

Eigene Linie neben v6 (v6 bleibt Byte für Byte, werkzeuge/gehaeuse_v6_beta.py unverändert): Daten simulator3d/inhalte/gehaeuse/v7_beta.json
(von Hand, 5 Sprachen), Modell gehaeuse_v7_beta.glb + gehaeuse_v7_beta_modell.json, Druck-ZIP hardware/gehaeuse_v7_beta/
MoveEye_Gehaeuse_v7_Beta.zip (hardware/gehaeuse/Quellcode/beta7/beta7_paket.py), Release «geh7-beta-N» (Workflow geh7_beta.yml, nie latest),
MoveEye-Teil quelle/639vg_daten_v7_beta.py (GEH7_PIN / GEH7_GLB in der signierten Hauptdatei).

    python3 werkzeuge/gehaeuse_v7_beta.py --modell        # 3D-Modell: v6-Modell + die Beta-Teile (01, 02, 06, 07, 15, 16, 34), ohne K1–K4 einzeln,
                                                          #   dazu (Beta-2) Regenhaube 42, U-Teil 45 und das Gummiband (Knopf «Regenhaube»)
    python3 werkzeuge/gehaeuse_v7_beta.py --paket         # Druck-ZIP neu (beta7_paket.py, einige Minuten), dann --pin
    python3 werkzeuge/gehaeuse_v7_beta.py --pin           # Grösse + SHA-256 von ZIP und Modell in v7_beta.json «download» und erwartet.json
    python3 werkzeuge/gehaeuse_v7_beta.py --daten         # quelle/639vg_daten_v7_beta.py neu
    python3 werkzeuge/gehaeuse_v7_beta.py --geraet        # Gerät in der Szene (Sim): gehaeuse_v7_lite.glb (grob) + geraet_v7.json
                                                          #   (Teile, Prüfsummen, Lage von Kameras / Lampen / Status-LED); nach --modell
    python3 werkzeuge/gehaeuse_v7_beta.py --pruefen       # passt alles zusammen? (Exit 1)
"""
import argparse
import hashlib
import json
import math
import os
import re
import subprocess
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
SIMDIR = os.path.join(REPO, "simulator3d", "inhalte", "gehaeuse")
DATEN = os.path.join(SIMDIR, "v7_beta.json")
GLB = os.path.join(SIMDIR, "gehaeuse_v7_beta.glb")
MODELL = os.path.join(SIMDIR, "gehaeuse_v7_beta_modell.json")
GLB6 = os.path.join(SIMDIR, "gehaeuse_v6_beta.glb")
MODELL6 = os.path.join(SIMDIR, "gehaeuse_v6_beta_modell.json")
ORDNER = os.path.join(REPO, "hardware", "gehaeuse_v7_beta")
ZIP = os.path.join(ORDNER, "MoveEye_Gehaeuse_v7_Beta.zip")
ERWARTET = os.path.join(ORDNER, "erwartet.json")
MW_OUT = os.path.join(REPO, "quelle", "639vg_daten_v7_beta.py")
KABEL_OUT = os.path.join(REPO, "quelle", "639vh_daten_kabel.py")   # gehaeuse-5: kabel_v7.json für 639wga
BETA7 = os.path.join(REPO, "hardware", "gehaeuse", "Quellcode", "beta7")
LANGS = ("de", "en", "fr", "it", "rm")
TAG_RE = re.compile(r"^geh7-beta-\d{1,3}$")
# Modell-Teil -> (Nummer, Funktion in beta7_teile / beta7_transport, Koordinaten «unterteil» | «kopf», Zellgrösse fürs Vereinfachen mm,
# 0 = genau). Vorschau feiner (Besitzer 16.12.2026 10:15): alle 1,2 mm – grössere Zellen als die halbe Wandstärke (Regenhaube 2,4 mm)
# geben zerknitterte Dreiecke; 1,2 mm: Modell ca. 6,3 statt 4,6 MB. Nur die Vorschau – die Druckdateien kommen aus beta7_paket.py.
BETA_TEILE = {
    "tub": ("01", "teil_unterteil", "unterteil", 1.2),
    "lid": ("02", "teil_deckel", "unterteil", 1.2),
    "head": ("06", "teil_kopf", "kopf", 1.2),
    "side": ("07", "teil_seitendeckel", "kopf", 1.2),
    "half_a": ("10", "klemme_a", "unterteil", 0.0),
    "half_b": ("11", "klemme_b", "unterteil", 0.0),
    "gasket": ("13", "dichtung", "unterteil", 0.0),
    "cage": ("15", "teil_kaefig", "unterteil", 0.0),
    "innen": ("16", "teil_innenhalter", "unterteil", 1.2),
    "haube": ("34", "transport", "unterteil", 0.0),
}
WEG = ("kleb_mic", "kleb_usb", "kleb_pca", "kleb_pam",   # Klebehalter K1–K4: fest im Unterteil (Teil 01)
       "cooler", "fanholder", "duct")                     # Beta-4: Lüfter 30 × 30, Halter 20, Luftkanal 21 -> SSD-Karte mit zwei Lüftern (beta7_komp_a)
PI_TIEFER_MM = 7.0                                        # Beta-4: so viel sitzt der Pi tiefer als in v6 (beta7_teile.PI_Z), für Teile aus dem v6-Modell
# Beta-2 (Besitzer 15.12.2026 08:45 / 09:16): Teile, die das v6-Modell nicht hat -> (Nummer, Funktion in beta7_haube, Farbe, Explosion
# (Godot, m), Zellgrösse). Eigener Knopf «Regenhaube» (UMSCHALT, MoveEye 639wd TG6 «regen», Sim werkstatt_v6.gd TG «regen»), höchstens
# eine Haube aufs Mal; Farbe anders als die Transporthaube 34 (#5b7fa6), damit man sie unterscheidet.
NEU_TEILE = {
    "regenhaube": ("42", "teil_regenhaube", "#3f8f8a", [0.0, 0.2, 0.0], 1.2),
    "u_teil": ("45", "teil_u_vorne", "#4fa860", [0.0, 0.2, 0.0], 1.2),
    "gummiband": ("", "band", "#2a2a2a", [0.0, 0.0, 0.0], 0.0),
    "haube_klein": ("43", "haube43", "#3f8f8a", [0.0, 0.03, 0.06], 0.0),   # Beta-4: über der Ladebuchse, kein Umschalter
}
UMSCHALT_REGEN = ("regenhaube", "u_teil", "gummiband")
# Alle Komponenten (Besitzer 29.12.2026): Bauteile, Anschlüsse, Kleinteile und Kabel aus beta7_komp_a.py / beta7_komp_b.py. Web und Sim
# färben je Modell-Teil eine Farbe, darum je weitere Farbe ein eigenes Teil «<id>_2», «<id>_3» … mit «teil_von». «art»: verbaut | anschluss |
# geplant (noch nicht verbaut) | kleinteil | kabel; «masse» / «lage»: woher (angenommen = nicht nachgemessen). pi und pca ersetzen die
# v6-Fassung (dort beim Vereinfachen auf 0,3 mm zusammengefallen, 3-mm-Zellen). Kein cluster_qem: die Körper sind schon einfach.
KOMP_MODULE = ("beta7_komp_a", "beta7_komp_b")
KOMP_ARTEN = ("verbaut", "anschluss", "geplant", "kleinteil", "kabel")


def lade(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def sha_datei(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def schreibe_json(p, d):
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(d, ensure_ascii=False, indent=1) + "\n")


# ---------------------------------------------------------------------------------------------------------------- 3D-Modell
def komp_explosion(bezug, mitte):
    """wie v6: seitlich 0,35 (Unterteil) bzw. 0,6 (Kopf) der Lage, Höhe nach der Schicht im Gerät"""
    import numpy as np
    if bezug == "base":
        y = float(np.interp(mitte[1], (-0.1365, -0.1017, -0.0867, -0.05), (0.005, 0.02, 0.03, 0.062)))
        return [round(mitte[0] * 0.35, 4), round(y, 4), round((mitte[2] - 0.0403) * 0.35, 4)]
    return [round(mitte[0] * 0.6, 4), 0.095 if bezug == "pan" else 0.14, round(mitte[2] * 0.6, 4)]


def baue_komponenten(teile, meta, gb, bt, org):
    """Bauteile, Anschlüsse, Kleinteile, Kabel an das Modell hängen (pi, pca am Platz ersetzen)"""
    import importlib
    import numpy as np
    import manifold3d as mf
    platz = {t[0]: i for i, t in enumerate(teile)}
    for mod in KOMP_MODULE:
        for kid, k in importlib.import_module(mod).teile().items():
            if k["art"] not in KOMP_ARTEN or k["bezug"] not in ("base", "pan", "tilt"):
                sys.exit("%s: art / bezug unbekannt" % kid)
            farben = {}
            for man, col in k["stuecke"]:
                farben.setdefault(col.lower(), []).append(man)
            gross = sorted(farben, key=lambda c: -sum(m.volume() for m in farben[c]))   # Hauptfarbe = grösstes Volumen
            netze = [(c, mf.Manifold.batch_boolean(farben[c], mf.OpType.Add) if len(farben[c]) > 1 else farben[c][0]) for c in gross]
            alle = None
            for nr, (col, man) in enumerate(netze, 1):
                vv, ff = bt.netz(man)
                g = gb.zu_godot(vv, org)
                v, n, f = gb.normalen(g, ff)
                alle = [np.minimum(alle[0], g.min(0)), np.maximum(alle[1], g.max(0))] if alle else [g.min(0), g.max(0)]
                name = kid if nr == 1 else "%s_%d" % (kid, nr)
                m = {"id": name, "nr": "", "gruppe": k["bezug"], "farbe": col, "aussen": False, "druck": False, "dreiecke": int(len(f)),
                     "mitte": [round(float(x), 4) for x in (g.min(0) + g.max(0)) / 2],
                     "groesse": [round(float(x), 4) for x in g.max(0) - g.min(0)], "art": k["art"], "masse": k["masse"], "lage": k["lage"]}
                if nr > 1:
                    m["teil_von"] = kid
                eintrag = (name, v, n, f, col)
                if name in platz:
                    if name not in ("pi", "pca"):
                        sys.exit("Komponente %s: Name schon vergeben" % name)
                    m["explosion"] = meta[platz[name]]["explosion"]
                    teile[platz[name]], meta[platz[name]] = eintrag, m
                else:
                    platz[name] = len(teile)
                    teile.append(eintrag)
                    meta.append(m)
            ex = komp_explosion(k["bezug"], [float(x) for x in (alle[0] + alle[1]) / 2])
            for m in meta:                                       # alle Farben eines Bauteils bleiben beisammen
                if (m["id"] == kid or m.get("teil_von") == kid) and kid not in ("pi", "pca"):
                    m["explosion"] = ex
    n = [m for m in meta if m.get("art")]
    print("  Komponenten: %d Bauteile, %d Modell-Teile, %d Dreiecke" % (sum(1 for m in n if not m.get("teil_von")), len(n), sum(m["dreiecke"] for m in n)))


def neige_horn(bt):
    """Horn des Neige-Servos in der Tasche der rechten Lasche (Teil 04), Beta-3: das v6-Modell zeichnet es 5 mm unter der Kippachse und
    mitten im Servo. Einarmig, Arm nach unten (Montage 11), Welle auf der Kippachse. Nabe Ø 7, Arm 15 lang, 2 dick: angenommen,
    passt in die Tasche (y 8,5 … 10, z 138,9 … 160,5)."""
    y, z = 8.6, bt.PAN_Z0 + bt.TILT_O[2]                         # Taschenboden + 0,1; Kippachse
    return bt.hull(bt.CY(bt.AX, z, y, y + 2.0, 7.0, 32), bt.CY(bt.AX, z - 15.0, y, y + 2.0, 4.0, 32))


def weitwinkel_kamera(bt):
    """Weitwinkel-Kamera in der Lage der Beta-3 (12° nach unten, 2,5 mm weiter innen); Masse wie v6_entwurf d["wcam"]."""
    return bt.wc_lage(bt.U(bt.B(0, 1.0, -12.5, 12.5, -14.5, 9.5), bt.CX(0, 0, -5.0, 0.5, 8.0, 32)))


def baue_modell():
    """das v6-Modell (Bytes der unveränderten Teile) + die Beta-Teile in denselben Koordinaten (Ursprung Kippachse, Godot X = y,
    Y = z, Z = x); K1–K4 fallen als eigene Teile weg (fest im Unterteil). Explosion wie v6."""
    import numpy as np
    sys.path.insert(0, HIER)
    sys.path.insert(0, BETA7)
    import gehaeuse_bauen as gb                                  # nur lesend: zu_godot, normalen, schreibe_glb
    import gehaeuse_v6_beta as g6                                # nur lesend: lies_glb
    import beta7_teile as bt                                     # noqa: E402
    import beta7_transport as btr                                # noqa: E402
    import beta7_klemme as bk                                    # noqa: E402
    q = os.path.join(REPO, "hardware", "gehaeuse", "Quellcode")
    os.environ["V6_RUNDE"] = "12"
    sys.path.insert(0, q)
    sys.path.insert(0, os.path.join(q, "v6"))
    import v6_entwurf as e                                       # noqa: E402
    import pantilt as pt                                         # noqa: E402
    from decimate import cluster_qem                             # noqa: E402
    org = np.array([e.R3_AX, e.R3_AY, e.R3_PAN_Z0 + pt.AXZ], float)
    M6 = lade(MODELL6)
    alt = g6.lies_glb(GLB6)
    meta6 = {m["id"]: m for m in M6["teile"]}
    if [t[0] for t in alt] != [m["id"] for m in M6["teile"]]:
        sys.exit("gehaeuse_v6_beta.glb und gehaeuse_v6_beta_modell.json passen nicht zusammen")
    teile, meta = [], []
    for name, v, n, f, col in alt:
        if name in WEG:
            continue
        m = dict(meta6[name])
        if name in ("horn2", "wcam"):
            vv, ff = bt.netz(neige_horn(bt) if name == "horn2" else weitwinkel_kamera(bt))
            g = gb.zu_godot(vv, org)
            v, n, f = gb.normalen(g, ff)
            m.update(dreiecke=int(len(f)), mitte=[round(float(x), 4) for x in (g.min(0) + g.max(0)) / 2],
                     groesse=[round(float(x), 4) for x in g.max(0) - g.min(0)])
        if name == "fanplug":                                    # Stecker an FAN: sitzt mit dem Pi tiefer
            v = np.asarray(v, np.float32).copy()
            v[:, 1] -= PI_TIEFER_MM / 1000.0
            m["mitte"] = [m["mitte"][0], round(m["mitte"][1] - PI_TIEFER_MM / 1000.0, 4), m["mitte"][2]]
        if name in BETA_TEILE:
            nr, fn, ks, h = BETA_TEILE[name]
            sonder = {"transport": btr.teil_transporthaube, "klemme_a": lambda: bk.teil_klemme(-1), "klemme_b": lambda: bk.teil_klemme(+1),
                      "dichtung": bk.teil_dichtung}
            man = sonder[fn]() if fn in sonder else getattr(bt, fn)()
            vv, ff = bt.netz(man)
            if ks == "kopf":
                vv = bt.kipp_nach_welt(vv)
            if h:
                vv, ff = cluster_qem(vv, ff, h)
            g = gb.zu_godot(vv, org)
            v, n, f = gb.normalen(g, ff)
            alt_mitte = m["mitte"]
            m.update(dreiecke=int(len(f)), mitte=[round(float(x), 4) for x in (g.min(0) + g.max(0)) / 2],
                     groesse=[round(float(x), 4) for x in g.max(0) - g.min(0)])
            d = max(abs(a - b) for a, b in zip(alt_mitte, m["mitte"])) * 1000
            print(f"  {name:8s} {nr} Beta: {len(f):6d} Dreiecke, Mitte {d:.1f} mm neben v6", flush=True)
            if d > 15:
                sys.exit("Teil %s liegt %.1f mm neben v6 – Koordinaten prüfen" % (name, d))
        teile.append((name, v, n, f, col))
        meta.append(m)
    import beta7_haube as bh                                     # noqa: E402
    for name, (nr, fn, col, ex, h) in NEU_TEILE.items():         # Beta-2: Regenhaube 42, U-Teil 45, Gummiband
        man = bh.band_modell()[0] if fn == "band" else bt.haube43_am_geraet() if fn == "haube43" else getattr(bh, fn)()
        vv, ff = bt.netz(man)
        if h:
            vv, ff = cluster_qem(vv, ff, h)
        g = gb.zu_godot(vv, org)
        v, n, f = gb.normalen(g, ff)
        teile.append((name, v, n, f, col))
        meta.append({"id": name, "nr": nr, "gruppe": "base", "farbe": col, "aussen": True, "druck": bool(nr), "dreiecke": int(len(f)),
                     "mitte": [round(float(x), 4) for x in (g.min(0) + g.max(0)) / 2],
                     "groesse": [round(float(x), 4) for x in g.max(0) - g.min(0)], "explosion": ex})
        print(f"  {name:10s} {nr or '–':2s} Beta-2: {len(f):6d} Dreiecke", flush=True)
    baue_komponenten(teile, meta, gb, bt, org)
    gb.schreibe_glb(GLB, teile)
    with open(GLB + ".import", "w") as fh:
        fh.write('[remap]\n\nimporter="keep"\n')
    man = {"_hinweis": "Erzeugt von werkzeuge/gehaeuse_v7_beta.py --modell: das v6-Modell (gehaeuse_v6_beta.glb) mit den Teilen der v7 Beta "
                       "(hardware/gehaeuse/Quellcode/beta7/: 01, 02, 06, 07, 10, 11, 13, 15, 16, 34; seit Beta-2 dazu Regenhaube 42, U-Teil 45, Gummiband) – "
                       "nicht von Hand ändern. BETA-4, ungetestet. Zugekaufte Teile wie v6 (Servos als MG90S gezeichnet). Koordinaten wie gehaeuse_v6_beta.glb.",
           "glb_sha256": sha_datei(GLB), "dreiecke": sum(m["dreiecke"] for m in meta),
           "kippachse_ueber_boden_m": M6["kippachse_ueber_boden_m"], "fuesse_m": M6.get("fuesse_m", 0.0), "teile": meta}
    schreibe_json(MODELL, man)
    print(f"v7 Beta: {man['dreiecke']} Dreiecke, {os.path.getsize(GLB) // 1024} KB")


# ---------------------------------------------------------------------------------------------------------------- Gerät in der Szene
# sim-v7-geraet (Besitzer 19.12.2026 21:35 / 21:38 «Wie vorgeschlagen, so sei es», Ergänzung 21:39 / 21:40): im Spiel und in allen
# Szenen zeigt das Gerät v7 Beta-2 (simulator3d/scripts/gehaeuse.gd). Die feinen Teile kommen aus gehaeuse_v7_beta.glb (Byte für Byte),
# die groben (Ferne, Lite, Gerät 2) aus gehaeuse_v7_lite.glb (cluster_qem wie gehaeuse_lite.glb, nur die Teile am Gerät). Dazu die
# Lage der Kameras, Lampen und der Status-LED aus dem Modell des Besitzers (v6_entwurf.py Runde 3 / 12, v7 übernimmt Kopf-Lage,
# Lampenhalter und Weitwinkel-Fenster), alles in Kipp-Koordinaten (Ursprung Kippachse auf der Pan-Achse = main.head_pitch).
GERAET = os.path.join(SIMDIR, "geraet_v7.json")
LITE = os.path.join(SIMDIR, "gehaeuse_v7_lite.glb")
LITE_ZELLE_MM = 4.0                                              # grob: Zellen 4 mm (fern ab 6 m, Lite, Gerät 2)
LITE_ZELLE_GROSS_MM = 6.0                                        # grosse dünne Teile (Regenhaube 42): gröber, sonst zu viele Dreiecke (3 mm: 31 600 statt 9 600)
NICHT_AM_GERAET = ("haube", "stopfen", "halter", "halter_hinten")   # Transporthaube 34 + Stopfen 35, Halter 18 / 37 (Mast statt Baum)
SICHTBAR_INNEN = ("lens_w", "lens_ir", "cam3", "therm")          # innen, aber von aussen zu sehen (Linsen leuchten, Kamera im Fenster)
NUR_FEIN = ("cam3", "therm")                                     # zu klein für die Ferne


def geraet_teile(M):
    E = {m["id"]: m for m in M["teile"]}
    teile = [i for i in E if (E[i].get("aussen") or i in SICHTBAR_INNEN) and i not in NICHT_AM_GERAET and i not in UMSCHALT_REGEN]
    return teile, [i for i in UMSCHALT_REGEN if i in E]


def geraet_lage(M):
    """Kameras, Lampen, Status-LED, Achsen: Kipp-Koordinaten (m, Godot X, Y, Z; vorne = −Z)"""
    q = os.path.join(REPO, "hardware", "gehaeuse", "Quellcode")
    os.environ["V6_RUNDE"] = "12"
    for p in (q, os.path.join(q, "v6")):
        if p not in sys.path:
            sys.path.insert(0, p)
    import v6_entwurf as e                                       # noqa: E402
    import pantilt as pt                                         # noqa: E402
    E = {m["id"]: m for m in M["teile"]}
    org = (e.R3_AX, e.R3_AY, e.R3_PAN_Z0 + pt.AXZ)               # Ursprung des Modells (Koordinaten wie gehaeuse_v6_beta.glb)

    def g(x, y, z):                                              # Modell mm -> Godot m (X = y, Y = z, Z = x)
        return [(y - org[1]) / 1000.0, (z - org[2]) / 1000.0, (x - org[0]) / 1000.0]
    pan = E["balls"]["mitte"]                                    # wie werkstatt_kopf.gd: Kugeln = Pan-Achse
    ax = [E[i]["mitte"] for i in ("bearing", "bearing2", "pin", "tube") if i in E]
    kipp = [0.0, sum(a[1] for a in ax) / len(ax), sum(a[2] for a in ax) / len(ax)]   # Lager / Stift / Rohr = Kippachse (entlang X)
    if abs(pan[0]) > 0.0005 or abs(pan[2] - kipp[2]) > 0.0005:
        sys.exit("v7: Pan-Achse liegt nicht über der Kippachse (%s / %s)" % (pan, kipp))
    r = lambda v: [round(float(a - b), 4) for a, b in zip(v, kipp)]
    # Kopf: Linsen von Kamera und Wärmebild übereinander (v6_entwurf R3_LENS_Y, R3_CAM_Z / R3_THERM_LENS_Z, Front pt.HX1 + 0,6 mm),
    # Kipp-Koordinaten -> Grundstellung (Pan 180°, beta7_teile.kipp_nach_welt): x = AX − kx, y = AY − (ky + 21,45), z = PAN_Z0 + 48 + kz
    to = (0.0, 21.45, 48.0)                                      # beta7_teile.TILT_O / v6 tilt_o() (Runde 12)

    def kopf(kx, ky, kz):
        return g(e.R3_AX - (kx + to[0]), e.R3_AY - (ky + to[1]), e.R3_PAN_Z0 + to[2] + kz)
    cam0 = kopf(pt.HX1 + 0.6, e.R3_LENS_Y, e.R3_CAM_Z)
    therm = kopf(pt.HX1 + 0.6, e.R3_LENS_Y, e.R3_THERM_LENS_Z)
    for nm, p, part in (("Kamera", cam0, "cam3"), ("Wärmebild", therm, "therm")):
        m, s = E[part]["mitte"], E[part]["groesse"]
        if any(abs(p[k] - m[k]) > s[k] / 2 + 0.006 for k in (0, 1)):
            sys.exit("v7: %s-Linse %s liegt nicht bei Teil %s %s" % (nm, p, part, m))
    lens = {}
    for i in ("lens_w", "lens_ir"):
        m, s = E[i]["mitte"], E[i]["groesse"]
        lens[i] = r([m[0], m[1], m[2] - s[2] / 2])               # Mitte der Linse vorne
    d, ds = E["diff"]["mitte"], E["diff"]["groesse"]
    led = r([d[0], d[1] + ds[1] / 2, d[2]])                      # Diffusor der Status-LED, oben
    # Weitwinkel in der Stirnwand (Beta-3: beta7_teile WC_LAGE / WC_KIPP, 12° nach unten, Linse 5 mm vor der Platine), IR-Modul R3_IRW daneben
    if BETA7 not in sys.path:
        sys.path.insert(0, BETA7)
    import beta7_teile as bt                                     # noqa: E402
    a = math.radians(bt.WC_KIPP)
    wc = g(bt.WC_LAGE[0] - 5.0 * math.cos(a), bt.WC_LAGE[1], bt.WC_LAGE[2] + 5.0 * math.sin(a))
    irw = g(-0.5, e.R3_IRW[0], e.R3_IRW[1])
    boden = min(E[i]["mitte"][1] - E[i]["groesse"][1] / 2 for i in ("feet", "tub"))
    return {"pan_achse": [round(pan[0], 4), round(pan[2], 4)], "kippachse": [round(x, 4) for x in kipp],
            "kamera": r(cam0), "waermebild": r(therm), "lampe_weiss": lens["lens_w"], "lampe_ir": lens["lens_ir"], "status_led": led,
            "weitwinkel": r(wc), "weitwinkel_neigung_grad": float(bt.WC_KIPP), "ir_weitwinkel": [round(irw[k] - wc[k], 4) for k in range(3)],
            "kippachse_ueber_boden_m": round(kipp[1] - boden, 4)}


def baue_geraet():
    """gehaeuse_v7_lite.glb (grob) + geraet_v7.json (Teile, Prüfsummen, Lage) für das Gerät in der Szene"""
    import numpy as np
    sys.path.insert(0, HIER)
    import gehaeuse_bauen as gb                                  # nur lesend: normalen, schreibe_glb
    import gehaeuse_v6_beta as g6                                # nur lesend: lies_glb
    sys.path.insert(0, os.path.join(REPO, "hardware", "gehaeuse", "Quellcode"))
    from decimate import cluster_qem                             # noqa: E402
    M = lade(MODELL)
    if sha_datei(GLB) != M.get("glb_sha256"):
        sys.exit("gehaeuse_v7_beta.glb passt nicht zu gehaeuse_v7_beta_modell.json (--modell)")
    fein, regen = geraet_teile(M)
    E = {m["id"]: m for m in M["teile"]}
    teile, tris = [], {}
    for name, v, n, f, col in g6.lies_glb(GLB):
        if name not in fein + regen or name in NUR_FEIN:
            continue
        gross = max(E[name]["groesse"]) > 0.2
        c = (LITE_ZELLE_GROSS_MM if gross else LITE_ZELLE_MM) / 1000.0
        v2, f2 = cluster_qem(np.asarray(v, float), np.asarray(f, np.int64), c)
        if len(f2) == 0:
            continue
        lv, ln, lf = gb.normalen(v2.astype(np.float32), f2)
        teile.append((name, lv, ln, lf, col))
        tris[name] = int(len(lf))
    gb.schreibe_glb(LITE, teile)
    with open(LITE + ".import", "w") as fh:
        fh.write('[remap]\n\nimporter="keep"\n')
    lage = geraet_lage(M)
    D = {"_hinweis": "Erzeugt von werkzeuge/gehaeuse_v7_beta.py --geraet aus gehaeuse_v7_beta.glb / gehaeuse_v7_beta_modell.json und dem "
                     "Modell des Besitzers (v6_entwurf.py, Runde 12) – nicht von Hand ändern. Gehäuse v7 Beta-4 am Gerät in der Szene "
                     "(gehaeuse.gd): fein = gehaeuse_v7_beta.glb, grob = gehaeuse_v7_lite.glb. Lage in Kipp-Koordinaten (m, Ursprung "
                     "Kippachse auf der Pan-Achse = main.head_pitch, vorne = −Z); «verschiebung» = so weit liegt das Modell (Ursprung) "
                     "neben der Kippachse.",
         "fein": {"datei": os.path.basename(GLB), "sha256": M["glb_sha256"]},
         "grob": {"datei": os.path.basename(LITE), "sha256": sha_datei(LITE), "groesse": os.path.getsize(LITE),
                  "dreiecke": sum(tris.values()), "zelle_mm": LITE_ZELLE_MM, "zelle_gross_mm": LITE_ZELLE_GROSS_MM},
         "teile": fein, "regenhaube": regen, "nur_fein": [i for i in NUR_FEIN if i in fein],
         "dreiecke_fein": sum(E[i]["dreiecke"] for i in fein), "dreiecke_grob": tris,
         "pan_servo": "ft90m", "verschiebung": [round(-x, 4) + 0.0 for x in lage["kippachse"]]}
    D.update(lage)
    schreibe_json(GERAET, D)
    print("Gerät v7: %d Teile (+ Regenhaube %d), fein %d, grob %d Dreiecke, %s %d KB" % (
        len(fein), len(regen), D["dreiecke_fein"], D["grob"]["dreiecke"], os.path.basename(LITE), os.path.getsize(LITE) // 1024))


def pruefe_geraet(M):
    p = []
    if not os.path.isfile(GERAET) or not os.path.isfile(LITE):
        return ["geraet_v7.json / gehaeuse_v7_lite.glb fehlt (--geraet)"]
    D = lade(GERAET)
    if D.get("fein", {}).get("sha256") != M.get("glb_sha256"):
        p.append("geraet_v7.json: gehört zu einem anderen gehaeuse_v7_beta.glb (--geraet)")
    if D.get("grob", {}).get("sha256") != sha_datei(LITE):
        p.append("gehaeuse_v7_lite.glb passt nicht zu geraet_v7.json (--geraet)")
    if (D.get("teile"), D.get("regenhaube")) != tuple(geraet_teile(M)):
        p.append("geraet_v7.json: Teile passen nicht zum Modell (--geraet)")
    kabel = os.path.join(SIMDIR, "kabel_v7.json")                # biegsame Kabel am Kopf (beta7_kabel.py)
    if not os.path.isfile(kabel) or lade(kabel).get("modell_sha256") != M.get("glb_sha256"):
        p.append("kabel_v7.json fehlt oder gehört zu einem anderen gehaeuse_v7_beta.glb (hardware/gehaeuse/Quellcode/beta7/beta7_kabel.py)")
    return p


# ---------------------------------------------------------------------------------------------------------------- Paket + Pin
def baue_paket(extra=()):
    os.makedirs(ORDNER, exist_ok=True)
    subprocess.run([sys.executable, os.path.join(BETA7, "beta7_paket.py"), ZIP] + list(extra), cwd=BETA7, check=True)


def setze_pin():
    D = lade(DATEN)
    tag = D["download"]["tag"]
    D["download"].update(groesse=os.path.getsize(ZIP), sha256=sha_datei(ZIP),
                         url="https://github.com/DonElektro/MotionWatch/releases/download/%s/%s" % (tag, os.path.basename(ZIP)))
    schreibe_json(DATEN, D)
    E = {"_hinweis": "Erwartete Assets der Vorabversion «geh7-beta-N» (Workflow «Gehäuse v7 Beta», .github/workflows/geh7_beta.yml). Gleiche Werte "
                     "wie der Pin in simulator3d/inhalte/gehaeuse/v7_beta.json «download» und GEH7_GLB in quelle/639vg_daten_v7_beta.py (signierte "
                     "MoveEye). Nie latest, keine Nummer der Gehäuse-Spur; v6 (geh6-beta-N) bleibt daneben. Eine Änderung dieser Datei auf main "
                     "startet den Workflow von selbst (Release schon da = nichts zu tun).",
         "tag": tag,
         "release_hinweis": "**Gehäuse v7 Beta-4 (BETA – ungetestet, noch nicht gedruckt).** Gehäuse v6 bleibt der Standard. Neu gegenüber "
                            "Beta-3: Loch für die Ladebuchse mit kleiner Regenhaube 43, Halter für die RGB-Lade-LED, Mulde für die Folientastatur, Platz für eine "
                            "SSD-Karte mit zwei Lüftern über dem Pi (Masse angenommen), Einlass rechts 15 mm tiefer, Lüfterhalter 20 und Luftkanal 21 entfallen, "
                            "Kabel am Kopf im 3D-Modell, die sich mitbiegen. Beta-3 gegenüber "
                            "Beta-2: Weitwinkel-Kamera schaut 12° nach unten, Tablar K2 weiter hinten, Bandhaken und U-Teil kräftiger, Mulden für die Deckelschrauben, "
                            "Deckelfuge 0,3 mm, Kammklemme 10 / 11 mit Dichtung 13 und Deckel 02 neu (nur zusammen verwenden), Lüftungshauben mit Rippen, "
                            "Druckangaben und Schraubenliste berichtigt, alle Komponenten im 3D-Modell. Beta-2 gegenüber "
                            "Beta-1: **Regenhaube 42** (Gummiband in den Bandhaken, keine Schrauben am Gehäuse) und **U-Teil vorne 45** (4 "
                            "Kunststoffschrauben 3 × 10 an die Haube). Sonst wie Beta-1: Lüftung als Z-Labyrinth mit Edelstahl-Gaze, Tropfleisten, "
                            "Taster PSW fest an der Rückwand (Höhe 33 mm = Annahme), K1–K4 fest im Unterteil, Innenhalter mit RJ45 / USB-A frei, "
                            "Kopf + Seitendeckel SG90, Deckel für FT90M, Transporthaube 34 Beta ohne Laschen. "
                            "Vor dem Druck: `Nachmessen_v7_Beta.md` im ZIP.",
         "dateien": [{"name": os.path.basename(p), "pfad": os.path.relpath(p, REPO), "groesse": os.path.getsize(p), "sha256": sha_datei(p)} for p in (ZIP, GLB)]}
    schreibe_json(ERWARTET, E)
    print("Pin: %s %d Bytes %s" % (tag, E["dateien"][0]["groesse"], E["dateien"][0]["sha256"][:12]))


# ---------------------------------------------------------------------------------------------------------------- Prüfungen
def pruefe_daten(D, M=None):
    p = []
    dl = D.get("download") or {}
    if not TAG_RE.match(str(dl.get("tag", ""))):
        p.append("download.tag muss geh7-beta-N sein")
    if dl.get("url") != "https://github.com/DonElektro/MotionWatch/releases/download/%s/%s" % (dl.get("tag"), dl.get("datei")):
        p.append("download.url muss genau …/releases/download/<tag>/<datei> sein")
    if not (isinstance(dl.get("groesse"), int) and 1000 < dl["groesse"] <= 64 * 1024 * 1024):
        p.append("download.groesse fehlt oder > 64 MiB (--pin)")
    if not re.fullmatch(r"[0-9a-f]{64}", str(dl.get("sha256", ""))) or set(str(dl.get("sha256", ""))) == {"0"}:
        p.append("download.sha256 fehlt (--pin)")
    for k in ("titel", "hinweis", "masse", "ersetzt_nicht", "nicht_dabei", "druck_hinweis", "einkauf_hinweis"):
        if not all(str((D.get(k) or {}).get(L, "")).strip() for L in LANGS):
            p.append(k + ": nicht in allen 5 Sprachen")
    if "ungetestet" not in D["hinweis"]["de"].lower():
        p.append("hinweis: «Beta – ungetestet» fehlt (Besitzer 14.12.2026 21:48)")
    for i, n in enumerate((D.get("nachmessen") or []) + (D.get("neu") or [])):
        if not all(str(n.get(L, "")).strip() for L in LANGS):
            p.append("nachmessen / neu %d: Sprache fehlt" % i)
    nm = " ".join(n["de"] for n in D.get("nachmessen") or [])
    for w in ("Taster", "Moosgummi", "Rastmasse", "PETG-Brücken", "Gaze", "X1206", "Gummiband", "Seitendeckel 07",
              "Bandzug", "Schraubhalt", "U-Teil", "Lampe weiss", "Lichtkegel"):              # Beta-2: Regenhaube 42 / U-Teil 45
        if w not in nm:
            p.append("nachmessen: «%s» fehlt (Liste des Besitzers)" % w)
    nrs = set()
    for t in D.get("teile") or []:
        nrs.add(t["nr"])
        if not all(str(t["name"].get(L, "")).strip() and str((t.get("liegt") or {}).get(L, "")).strip() for L in LANGS):
            p.append("teil %s: Name / liegt nicht in allen Sprachen" % t["nr"])
        if not re.fullmatch(r"STL/MoveEye_v7-Beta_%s_[A-Za-z0-9_]+\.stl" % t["nr"], t.get("datei", "")):
            p.append("teil %s: datei" % t["nr"])
    if not {"42", "45"} <= nrs:
        p.append("Beta-2: Teil 42 Regenhaube und Teil 45 U-Teil vorne gehören dazu (Besitzer 15.12.2026 09:16)")
    ek = " ".join(b["name"]["de"] for b in D.get("einkauf") or [])
    if "3 × 10" not in ek or "Gummiband" not in ek:
        p.append("einkauf: 4 Kunststoffschrauben 3 × 10 und das Gummiband (Regenhaube 42) fehlen")
    for pl in D.get("platten") or []:
        if not re.fullmatch(r"Platten/MoveEye_v7-Beta_Platte_[A-Z]_[A-Za-z_]+\.3mf", pl.get("datei", "")):
            p.append("platte " + str(pl.get("id")))
        if not set(pl.get("teile") or []) <= nrs:
            p.append("platte %s: unbekannte Teile" % pl.get("id"))
    for s in D.get("schritte") or []:
        if not all(str(s["titel"].get(L, "")).strip() and str(s["text"].get(L, "")).strip() for L in LANGS):
            p.append("schritt %s: Sprache fehlt" % s.get("nr"))
    if [s["nr"] for s in D.get("schritte") or []] != list(range(1, len(D.get("schritte") or []) + 1)):
        p.append("schritte: Nummern 1..N")
    for b in D.get("einkauf") or []:
        if not all(str((b.get("name") or {}).get(L, "")).strip() for L in LANGS):
            p.append("einkauf %s: Sprache fehlt" % b.get("id"))
    try:
        bom = {b["id"] for b in lade(os.path.join(REPO, "hardware", "gehaeuse", "bau.json")).get("bom") or []}
    except (OSError, ValueError):
        bom = set()
    for i in D.get("einkauf_ohne") or []:
        if bom and i not in bom:
            p.append("einkauf_ohne: %s steht nicht in bau.json «bom»" % i)
    for b in D.get("einkauf") or []:
        if b.get("ersetzt") and (b["ersetzt"] not in (D.get("einkauf_ohne") or []) or (bom and b["ersetzt"] not in bom)):
            p.append("einkauf %s: «ersetzt» %s muss in bau.json «bom» und in «einkauf_ohne» stehen" % (b.get("id"), b["ersetzt"]))
    for k, t in (D.get("pakete_text") or {}).items():
        if not all(str(t.get(L, "")).strip() for L in LANGS):
            p.append("pakete_text %s: nicht in allen 5 Sprachen" % k)
    if M is not None:
        ids = {m["id"] for m in M.get("teile") or []}
        for t in D.get("teile") or []:
            if t.get("modell") and t["modell"] not in ids:
                p.append("teil %s: Modell-Teil %s fehlt im 3D-Modell" % (t["nr"], t["modell"]))
        for s in D.get("schritte") or []:
            for i in s.get("teile") or []:
                if i not in ids:
                    p.append("schritt %s: Modell-Teil %s fehlt" % (s["nr"], i))
        named = {t.get("modell") for t in D.get("teile") or []} | set(D.get("modell_namen") or {})
        for m in M.get("teile") or []:                           # weitere Farben eines Bauteils heissen wie das Bauteil
            if m.get("teil_von"):
                named.add(m["id"])
                if m["teil_von"] not in ids:
                    p.append("Modell-Teil %s: teil_von %s fehlt" % (m["id"], m["teil_von"]))
            if m.get("art") and (m["art"] not in KOMP_ARTEN or not m.get("masse") or not m.get("lage")):
                p.append("Modell-Teil %s: art / masse / lage" % m["id"])
            if m["id"] in ("pi", "pca") and not 0.0014 <= m["groesse"][1] <= 0.0018:
                p.append("Modell-Teil %s: Platine %.1f mm dick statt 1,6 mm" % (m["id"], m["groesse"][1] * 1000))
        for i in sorted(ids - named):
            p.append("Modell-Teil %s ohne Namen (teile.modell oder modell_namen)" % i)
        if os.path.isfile(GLB) and sha_datei(GLB) != M.get("glb_sha256"):
            p.append("gehaeuse_v7_beta.glb passt nicht zu gehaeuse_v7_beta_modell.json (--modell)")
    if os.path.isfile(ERWARTET):
        E = lade(ERWARTET)
        F = {f["name"]: f for f in E.get("dateien") or []}
        z = F.get(dl.get("datei")) or {}
        if E.get("tag") != dl.get("tag") or z.get("groesse") != dl.get("groesse") or z.get("sha256") != dl.get("sha256"):
            p.append("hardware/gehaeuse_v7_beta/erwartet.json: tag / ZIP passt nicht zum Pin in v7_beta.json (--pin)")
        for f in F.values():
            q = os.path.join(REPO, f.get("pfad", ""))
            if not os.path.isfile(q) or os.path.getsize(q) != f.get("groesse") or sha_datei(q) != f.get("sha256"):
                p.append("hardware/gehaeuse_v7_beta/erwartet.json: %s fehlt oder hat andere Grösse / SHA-256 (--pin)" % f.get("pfad"))
    else:
        p.append("hardware/gehaeuse_v7_beta/erwartet.json fehlt (--pin)")
    return p


def zip_namen(D):
    return [t["datei"] for t in D.get("teile") or []] + [p["datei"] for p in D.get("platten") or []] + list(D.get("dokumente") or [])


def pruefe_zip(D, pfad):
    import zipfile
    p = []
    dl = D["download"]
    if os.path.getsize(pfad) != dl["groesse"] or sha_datei(pfad) != dl["sha256"]:
        p.append("Grösse / SHA-256 passt nicht zum Pin in v7_beta.json")
    with zipfile.ZipFile(pfad) as z:
        ns = set(z.namelist())
    top = D.get("zip_ordner", "") + "/"
    for n in zip_namen(D):
        if top + n not in ns:
            p.append("fehlt im ZIP: " + top + n)
    if not any("_42_Regenhaube" in n for n in ns) or not any("_45_" in n for n in ns):
        p.append("Teil 42 / 45 fehlt im ZIP (Beta-2)")
    if any("vergleich" in n.lower() or "skizze" in n.lower() for n in ns):
        p.append("Skizzen / Vergleichsbilder gehören nicht ins ZIP")
    return p


# ---------------------------------------------------------------------------------------------------------------- MoveEye-Teil
def mw_text():
    D = lade(DATEN)
    M = lade(MODELL)
    mt = {"kippachse_ueber_boden_m": M["kippachse_ueber_boden_m"], "fuesse_m": M.get("fuesse_m", 0.0),
          "teile": [{k: m[k] for k in ("id", "nr", "gruppe", "aussen", "druck", "mitte", "groesse", "explosion", "farbe")}
                    | {k: m[k] for k in ("art", "teil_von") if m.get(k)} for m in M["teile"]]}
    J = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"))
    dl = D["download"]
    glb_url = dl["url"].rsplit("/", 1)[0] + "/" + os.path.basename(GLB)
    return ("#@ MoveEye – Teil 639vg: Daten Gehäuse v7 BETA-2 (ungetestet) für «Bauen» (639wd, Linie «v7» neben v6): Texte in 5 Sprachen, Teile, "
            "Platten, Einkauf, Montage, Nachmessen, Download-Pins des Beta-ZIP und des 3D-Modells (Release «geh7-beta-N», Grösse + SHA-256). "
            "Erzeugt von werkzeuge/gehaeuse_v7_beta.py --daten aus simulator3d/inhalte/gehaeuse/v7_beta.json und gehaeuse_v7_beta.glb – NICHT "
            "VON HAND ÄNDERN. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.\n"
            "#@ Thema: gehaeuse\n"
            "#@ Einstieg: GEH7_PIN, GEH7_GLB, GEH7_BETA, GEH7_M3 (gelesen von 639wd: Linie «v7»)\n"
            "#@ Überschreibt: –\n"
            "#@ Startet: –\n"
            "#@ Tests: werkzeuge/werkstatt_v7_test.py, werkzeuge/werkstatt_v7_test.gd\n"
            "#@ Entscheide: v7 Beta in die Werkstatt, v6 bleibt Standard (Besitzer 14.12.2026 19:16); dritte Wahl, alle Knöpfe wie v6, Platte "
            "zusammenstellen mit v7 (Fragebogen 21:44); Beta-1 ohne Regenhaube 42 (21:48); Beta-2 mit Regenhaube 42 + U-Teil 45, "
            "Knopf «Regenhaube» (15.12.2026 08:45 / 09:16)\n"
            "# ----------------------------------------------------------------------------\n"
            "# GEH7_PIN / GEH7_GLB stehen AUSSERHALB der Zusatz-ZIP in der signierten Hauptdatei (Grösse + SHA-256 + Adresse): MoveEye nimmt\n"
            "# nur genau diese Dateien (wie GEH6_PIN / GEH6_GLB, 639vd). GEH7_BETA: v7_beta.json ohne Kommentare.\n"
            "# ----------------------------------------------------------------------------\n"
            "GEH7_PIN = " + repr({k: dl[k] for k in ("tag", "datei", "groesse", "sha256", "url")}) + "\n"
            "GEH7_GLB = " + repr({"datei": os.path.basename(GLB), "groesse": os.path.getsize(GLB), "sha256": M["glb_sha256"], "url": glb_url}) + "\n"
            "GEH7_BETA = json.loads(r\"\"\"" + J({k: v for k, v in D.items() if not k.startswith("_")}) + "\"\"\")\n"
            "GEH7_M3 = json.loads(r\"\"\"" + J(mt) + "\"\"\")\n")


def kabel_text():
    """gehaeuse-5: die Zahlen der Kabel am Kopf (kabel_v7.json) für MoveEye, Teil 639wga"""
    K = lade(os.path.join(SIMDIR, "kabel_v7.json"))
    return ("#@ MoveEye – Teil 639vh: Zahlen der Kabel am Kamerakopf (Gehäuse v7) für «Bauen» (639wga): Lagen je Stellung und Netze. Erzeugt von "
            "werkzeuge/gehaeuse_v7_beta.py --daten aus simulator3d/inhalte/gehaeuse/kabel_v7.json (hardware/gehaeuse/Quellcode/beta7/"
            "beta7_kabel.py) – NICHT VON HAND ÄNDERN. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.\n"
            "#@ Thema: gehaeuse\n"
            "#@ Einstieg: GEH7_KABEL (JSON-Text, gelesen von 639wga)\n"
            "#@ Überschreibt: –\n"
            "#@ Startet: –\n"
            "#@ Tests: werkzeuge/werkstatt_v7_test.py, werkzeuge/werkstatt_kabel_test.gd\n"
            "#@ Entscheide: Kabel länger und ausblendbar (Besitzer 30.12.2026, freigegeben, Nr. gehaeuse-5)\n"
            "# ----------------------------------------------------------------------------\n"
            "GEH7_KABEL = r\"\"\"" + json.dumps({k: v for k, v in K.items() if not k.startswith("_")}, ensure_ascii=False, separators=(",", ":"))
            + "\"\"\"\n")


def schreibe_mw():
    with open(KABEL_OUT, "w", encoding="utf-8") as f:
        f.write(kabel_text())
    t = mw_text()
    with open(MW_OUT, "w", encoding="utf-8") as f:
        f.write(t)
    print("geschrieben:", os.path.relpath(MW_OUT, REPO), "(%d KB)" % (len(t) // 1024))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--modell", action="store_true")
    ap.add_argument("--paket", action="store_true")
    ap.add_argument("--paket-arg", action="append", default=[], help="an beta7_paket.py weitergeben (z. B. --bilder-aus=DIR)")
    ap.add_argument("--pin", action="store_true")
    ap.add_argument("--daten", action="store_true")
    ap.add_argument("--pruefen", action="store_true")
    ap.add_argument("--geraet", action="store_true", help="gehaeuse_v7_lite.glb + geraet_v7.json (Gerät in der Szene, gehaeuse.gd)")
    a = ap.parse_args()
    if a.modell:
        baue_modell()
    if a.paket:
        baue_paket(a.paket_arg)
    if a.pin:
        setze_pin()
    if a.daten:
        schreibe_mw()
    if a.geraet:
        baue_geraet()
    if a.pruefen:
        D = lade(DATEN)
        M = lade(MODELL) if os.path.isfile(MODELL) else None
        p = pruefe_daten(D, M)
        if M is None:
            p.append("gehaeuse_v7_beta_modell.json fehlt (--modell)")
        else:
            p += pruefe_geraet(M)
        if os.path.isfile(ZIP):
            p += pruefe_zip(D, ZIP)
        else:
            p.append("Beta-ZIP fehlt (--paket)")
        if not os.path.isfile(MW_OUT):
            p.append("quelle/639vg_daten_v7_beta.py fehlt (--daten)")
        elif M is not None:
            with open(MW_OUT, encoding="utf-8") as f:
                alt = f.read()
            if alt != mw_text():
                m = re.search(r"^GEH7_PIN = .*'tag': '(geh7-beta-\d+)'", alt, re.M)
                if m and m.group(1) != D["download"]["tag"]:
                    # Übergang (Besitzer: Sim / Gehäuse zuerst, MoveEye danach): 639vg = die veröffentlichte MoveEye mit dem älteren
                    # Release – nur Warnung; mit dem nächsten MoveEye-Release kommt --daten
                    print("WARNUNG: quelle/639vg_daten_v7_beta.py hat noch %s (Daten %s) – kommt mit dem nächsten MoveEye-Release (--daten)"
                          % (m.group(1), D["download"]["tag"]))
                else:
                    p.append("quelle/639vg_daten_v7_beta.py passt nicht zu v7_beta.json / dem Modell – --daten")
        kab = open(KABEL_OUT, encoding="utf-8").read() if os.path.isfile(KABEL_OUT) else ""
        if kab != kabel_text():
            p.append("quelle/639vh_daten_kabel.py passt nicht zu kabel_v7.json – --daten")
        print("\n".join(p) if p else "v7 Beta: Daten, Modell, ZIP, Pin und 639vg passen zusammen")
        if p:
            sys.exit(1)
    if not (a.modell or a.paket or a.pin or a.daten or a.pruefen or a.geraet):
        ap.print_help()


if __name__ == "__main__":
    main()
