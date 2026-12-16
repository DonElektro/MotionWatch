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
    python3 werkzeuge/gehaeuse_v7_beta.py --pruefen       # passt alles zusammen? (Exit 1)
"""
import argparse
import hashlib
import json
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
    "cage": ("15", "teil_kaefig", "unterteil", 0.0),
    "innen": ("16", "teil_innenhalter", "unterteil", 1.2),
    "haube": ("34", "transport", "unterteil", 0.0),
}
WEG = ("kleb_mic", "kleb_usb", "kleb_pca", "kleb_pam")    # Klebehalter K1–K4: fest im Unterteil (Teil 01)
# Beta-2 (Besitzer 15.12.2026 08:45 / 09:16): Teile, die das v6-Modell nicht hat -> (Nummer, Funktion in beta7_haube, Farbe, Explosion
# (Godot, m), Zellgrösse). Eigener Knopf «Regenhaube» (UMSCHALT, MoveEye 639wd TG6 «regen», Sim werkstatt_v6.gd TG «regen»), höchstens
# eine Haube aufs Mal; Farbe anders als die Transporthaube 34 (#5b7fa6), damit man sie unterscheidet.
NEU_TEILE = {
    "regenhaube": ("42", "teil_regenhaube", "#3f8f8a", [0.0, 0.2, 0.0], 1.2),
    "u_teil": ("45", "teil_u_vorne", "#4fa860", [0.0, 0.2, 0.0], 1.2),
    "gummiband": ("", "band", "#2a2a2a", [0.0, 0.0, 0.0], 0.0),
}
UMSCHALT_REGEN = ("regenhaube", "u_teil", "gummiband")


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
        if name in BETA_TEILE:
            nr, fn, ks, h = BETA_TEILE[name]
            man = btr.teil_transporthaube() if fn == "transport" else getattr(bt, fn)()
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
        man = bh.band_modell()[0] if fn == "band" else getattr(bh, fn)()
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
    gb.schreibe_glb(GLB, teile)
    with open(GLB + ".import", "w") as fh:
        fh.write('[remap]\n\nimporter="keep"\n')
    man = {"_hinweis": "Erzeugt von werkzeuge/gehaeuse_v7_beta.py --modell: das v6-Modell (gehaeuse_v6_beta.glb) mit den Teilen der v7 Beta "
                       "(hardware/gehaeuse/Quellcode/beta7/: 01, 02, 06, 07, 15, 16, 34; Beta-2 dazu Regenhaube 42, U-Teil 45, Gummiband) – "
                       "nicht von Hand ändern. BETA-2, ungetestet. Zugekaufte Teile wie v6 (Servos als MG90S gezeichnet). Koordinaten wie gehaeuse_v6_beta.glb.",
           "glb_sha256": sha_datei(GLB), "dreiecke": sum(m["dreiecke"] for m in meta),
           "kippachse_ueber_boden_m": M6["kippachse_ueber_boden_m"], "fuesse_m": M6.get("fuesse_m", 0.0), "teile": meta}
    schreibe_json(MODELL, man)
    print(f"v7 Beta: {man['dreiecke']} Dreiecke, {os.path.getsize(GLB) // 1024} KB")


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
         "release_hinweis": "**Gehäuse v7 Beta-3 (BETA – ungetestet, noch nicht gedruckt).** Gehäuse v6 bleibt der Standard. Neu gegenüber "
                            "Beta-2: nur das 3D-Modell der Werkstatt feiner (keine Knitter mehr), Beta-ZIP und Druckdateien Byte für Byte gleich. Beta-2 gegenüber "
                            "Beta-1: **Regenhaube 42** (Gummiband in den Bandhaken, keine Schrauben am Gehäuse) und **U-Teil vorne 45** (4 "
                            "Kunststoffschrauben 3 × 10 an die Haube). Sonst wie Beta-1: Lüftung als Z-Labyrinth mit Edelstahl-Gaze, Tropfleisten, "
                            "Taster PSW fest an der Rückwand (Höhe 33 mm = Annahme), K1–K4 fest im Unterteil, Innenhalter mit RJ45 / USB-A frei, "
                            "Kopf + Seitendeckel SG90, Deckel für FT90M, Transporthaube 34 Beta ohne Laschen, Regenhaube klein 43 (Platzhalter). "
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
          "teile": [{k: m[k] for k in ("id", "nr", "gruppe", "aussen", "druck", "mitte", "groesse", "explosion", "farbe")} for m in M["teile"]]}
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


def schreibe_mw():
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
    a = ap.parse_args()
    if a.modell:
        baue_modell()
    if a.paket:
        baue_paket(a.paket_arg)
    if a.pin:
        setze_pin()
    if a.daten:
        schreibe_mw()
    if a.pruefen:
        D = lade(DATEN)
        M = lade(MODELL) if os.path.isfile(MODELL) else None
        p = pruefe_daten(D, M)
        if M is None:
            p.append("gehaeuse_v7_beta_modell.json fehlt (--modell)")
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
        print("\n".join(p) if p else "v7 Beta: Daten, Modell, ZIP, Pin und 639vg passen zusammen")
        if p:
            sys.exit(1)
    if not (a.modell or a.paket or a.pin or a.daten or a.pruefen):
        ap.print_help()


if __name__ == "__main__":
    main()
