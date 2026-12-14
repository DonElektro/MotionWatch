#!/usr/bin/env python3
"""Unterlagen in der Werkstatt «Bauen» (real-werkstatt-unterlagen, Besitzer 13.12.2026): eine Quelle für MoveEye und den Simulator.

Entscheide des Besitzers (Fragebogen 13.12.2026): «Zwei Knöpfe oben im Reiter «Verkabeln»», «MoveEye und Simulator», dazu
verknüpft: «Pin-Belegung + Stromlaufplan (Verkabeln)», «Offene Punkte Verkabelung (Hinweis)», «Einrichtung Raspberry Pi
(Software)», «SSD statt Speicherkarte (Wartung)».

Quellen (nur lesen, nichts davon wird hier geändert):
  hardware/gehaeuse/Dokumente/Verkabelung/MoveEye_Pinout_Pi5.jpg, MoveEye_Stromlaufplan.jpg  -> Bilder (Bytes unverändert)
  hardware/gehaeuse/Dokumente/Verkabelung/LIESMICH.md, Abschnitt «OFFEN»                      -> welche Punkte offen sind
  hardware/gehaeuse/bau.json, verkabelung.verbindungen[id].unklar (5 Sprachen)               -> Text der offenen Punkte
  docs/Einrichtung_Raspberry_Pi.md, docs/SSD_am_Pi5.md                                       -> Dokumente (Markdown, deutsch)
  hardware/gehaeuse/bau.json «nachruesten» + hardware/gehaeuse/Dokumente/Nachruesten/        -> «Nachrüsten (provisorisch)» in
                                           Drucken (Besitzer 13.12.2026): die STL zum Laden und die Bilder (Vorschau, Skizze)
Daraus (NICHT VON HAND ÄNDERN):
  quelle/639ve_daten_unterlagen.py         MoveEye: WU_BILDER, WU_DATEIEN (base64), WU_DATEN (meta, HTML), WU_QUELLE_SHA – die grossen
                                           Literale legt bauen.py in die Zusatz-ZIP (über ZD_SHA256 mit signiert)
  simulator3d/inhalte/gehaeuse/unterlagen.json + unterlagen_pinout.jpg / unterlagen_strom.jpg (+ .import «keep»),
                                           nachruesten_<Datei> (STL, JPG; JPG mit .import «keep»)
                                           Simulator: werkstatt_unterlagen.gd (Texte als BBCode für RichTextLabel)

    python3 werkzeuge/werkstatt_unterlagen.py            # neu schreiben (macht auch werkzeuge/bauen.py bei jedem Bau)
    python3 werkzeuge/werkstatt_unterlagen.py --pruefen  # passt alles zur Quelle? (Exit 1 sonst; auch bauen.py --pruefen)

Ändert sich ein Bild, ein Dokument oder der Text eines offenen Punktes, bettet der nächste Bau (bauen.py) alles neu ein – dann
braucht es ein MoveEye-Release und (für die Dateien in simulator3d/) ein Sim-Release. Die Prüfsumme WU_QUELLE_SHA geht nur über
das, was hier wirklich benutzt wird (nicht über ganz bau.json): andere Änderungen an bau.json lösen nichts aus.
Dokumente: Deutsch (docs/NAME.md) und die Übersetzungen daneben (NAME.en.md / .fr.md / .it.md / .rm.md, ab 4.86.0) – MoveEye und der
Simulator zeigen die Sprache der Oberfläche. «Motion Watch» erscheint am Bildschirm als «MoveEye» (CLAUDE.md «Name»).
Spezialteile (bau.json «nachruesten», ab 4.86.0): kleine Dateien eingebettet, grosse (über EINBETTEN_MAX) holt MoveEye mit Grösse +
SHA-256 von GitHub; die Druckplatte «Zusatzteile» (3MF) baut dieses Werkzeug mit werkzeuge/platte_packen.py selbst (auch in den Ordner).
"""
import argparse
import base64
import hashlib
import html
import json
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
VERK = os.path.join(REPO, "hardware", "gehaeuse", "Dokumente", "Verkabelung")
BAU = os.path.join(REPO, "hardware", "gehaeuse", "bau.json")
MW_OUT = os.path.join(REPO, "quelle", "639ve_daten_unterlagen.py")
SIMDIR = os.path.join(REPO, "simulator3d", "inhalte", "gehaeuse")
SIM_JSON = os.path.join(SIMDIR, "unterlagen.json")
NR_DIR = os.path.join(REPO, "hardware", "gehaeuse", "Dokumente", "Nachruesten")
PACKEN = os.path.join(HIER, "platte_packen.py")              # Druckplatte verteilen + 3MF (eine Quelle, in MoveEye als WP_PACKEN_PY)
EINBETTEN_MAX = 300 * 1024                                   # bigger files: MoveEye fetches them from GitHub (size + SHA-256 pinned)
LANGS = ("de", "en", "fr", "it", "rm")

# id -> (Quelle, Datei im Simulator, Reiter, Symbol, Titel en/de/fr/it/rm)
BILDER = {
    "pinout": ("MoveEye_Pinout_Pi5.jpg", "unterlagen_pinout.jpg", "verkabeln", "📌",
               {"en": "Pin assignment (Pi 5)", "de": "Pin-Belegung (Pi 5)", "fr": "Brochage (Pi 5)", "it": "Piedinatura (Pi 5)",
                "rm": "Occupaziun dals pins (Pi 5)"}),
    "strom": ("MoveEye_Stromlaufplan.jpg", "unterlagen_strom.jpg", "verkabeln", "⚡",
              {"en": "Circuit diagram", "de": "Stromlaufplan", "fr": "Schéma électrique", "it": "Schema elettrico", "rm": "Schema electric"}),
}
DOKS = {
    "einrichtung": ("docs/Einrichtung_Raspberry_Pi.md", "software", "📘",
                    {"en": "Setting up the Raspberry Pi", "de": "Einrichtung Raspberry Pi", "fr": "Installation du Raspberry Pi",
                     "it": "Configurazione del Raspberry Pi", "rm": "Installaziun dal Raspberry Pi"}),
    "ssd": ("docs/SSD_am_Pi5.md", "wartung", "💾",
            {"en": "SSD instead of memory card", "de": "SSD statt Speicherkarte", "fr": "SSD au lieu de la carte mémoire",
             "it": "SSD invece della scheda di memoria", "rm": "SSD empè da la carta da memoria"}),
}
# Offene Punkte (LIESMICH «OFFEN»): Stichwort in der Zeile der Tabelle -> Verbindung in bau.json (deren Text «unklar» gilt)
OFFEN = (("Vorwiderstände", "lampen"), ("Wärmebild", "therm"))


def _lies(p, binaer=False):
    with open(p, "rb" if binaer else "r", **({} if binaer else {"encoding": "utf-8"})) as fh:
        return fh.read()


def offen_punkte():
    """die offenen Punkte: Zeilen der Tabelle unter «## OFFEN» in LIESMICH.md, Text aus bau.json «unklar» (5 Sprachen)"""
    lm = _lies(os.path.join(VERK, "LIESMICH.md"))
    m = re.search(r"^## OFFEN.*?$(.*?)(?=^## |\Z)", lm, re.S | re.M)
    if not m:
        sys.exit("LIESMICH.md (Verkabelung): Abschnitt «## OFFEN» fehlt")
    zeilen = [z for z in m.group(1).splitlines() if z.startswith("|") and "OFFEN" in z]
    bau = json.loads(_lies(BAU))
    V = {v["id"]: v for v in bau["verkabelung"]["verbindungen"]}
    out = []
    for z in zeilen:
        treffer = [vid for wort, vid in OFFEN if wort in z]
        if len(treffer) != 1:
            sys.exit("LIESMICH.md «OFFEN»: Zeile ohne Zuordnung zu bau.json – OFFEN in werkzeuge/werkstatt_unterlagen.py ergänzen:\n  " + z)
        v = V.get(treffer[0]) or {}
        u = v.get("unklar")
        if not (isinstance(u, dict) and all(u.get(L) for L in LANGS)):
            sys.exit("bau.json: verkabelung «%s» ohne «unklar» in 5 Sprachen" % treffer[0])
        out.append({"id": treffer[0], "text": {L: u[L] for L in LANGS}, "pins": {L: (v.get("pins") or {}).get(L, "") for L in LANGS}})
    if not out:
        sys.exit("LIESMICH.md «OFFEN»: keine offenen Punkte gefunden")
    return out


# ---- Markdown (nur was die Dokumente brauchen: Überschriften, Absätze, Listen, Code, Tabellen, fett, Code im Text) ----------
def _bloecke(md):
    """Markdown -> [(art, daten)]: h1 / h2 / h3, p, code, table, list (Einträge [(Tiefe, geordnet, Text)])"""
    md = md.replace("Motion Watch", "MoveEye")
    L = md.split("\n")
    out, i = [], 0
    while i < len(L):
        z = L[i]
        if not z.strip():
            i += 1
            continue
        if z.startswith("```"):
            j = i + 1
            while j < len(L) and not L[j].startswith("```"):
                j += 1
            out.append(("code", "\n".join(L[i + 1:j])))
            i = j + 1
            continue
        m = re.match(r"^(#{1,3})\s+(.*)$", z)
        if m:
            out.append(("h%d" % len(m.group(1)), m.group(2).strip()))
            i += 1
            continue
        if z.startswith("|"):
            rows = []
            while i < len(L) and L[i].startswith("|"):
                cells = [c.strip() for c in L[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            out.append(("table", rows))
            continue
        if re.match(r"^\s*(\d+\.|[-*])\s+", z):
            items = []
            while i < len(L) and L[i].strip() and not L[i].startswith("```"):
                m = re.match(r"^(\s*)(\d+\.|[-*])\s+(.*)$", L[i])
                if m:
                    items.append([len(m.group(1)) // 2, m.group(2)[0].isdigit(), m.group(3).strip()])
                elif items:
                    items[-1][2] += " " + L[i].strip()            # a continuation line of the item
                i += 1
            out.append(("list", items))
            continue
        p = []
        while (i < len(L) and L[i].strip() and not L[i].startswith(("```", "#", "|"))
               and not re.match(r"^\s*(\d+\.|[-*])\s+", L[i])):
            p.append(L[i].strip())
            i += 1
        out.append(("p", " ".join(p)))
    return out


def _inline_html(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<![\w*])\*([^*\s][^*]*?)\*(?![\w*])", r"<i>\1</i>", s)
    return s


def md_html(md):
    """Markdown -> HTML (für MoveEye; alles escaped, keine Links / Bilder / Skripte)"""
    o = []
    for art, d in _bloecke(md):
        if art in ("h1", "h2", "h3"):
            o.append("<%s>%s</%s>" % ({"h1": "h2", "h2": "h3", "h3": "h4"}[art], _inline_html(d), {"h1": "h2", "h2": "h3", "h3": "h4"}[art]))
        elif art == "p":
            o.append("<p>" + _inline_html(d) + "</p>")
        elif art == "code":
            o.append('<pre class="cmd">' + html.escape(d, quote=False) + "</pre>")
        elif art == "table":
            r = ["<table class=\"gb\">"]
            for k, row in enumerate(d):
                tag = "th" if k == 0 else "td"
                r.append("<tr>" + "".join("<%s>%s</%s>" % (tag, _inline_html(c), tag) for c in row) + "</tr>")
            o.append("".join(r) + "</table>")
        elif art == "list":
            stack, r = [], []
            for tiefe, geordnet, text in d:
                while len(stack) > tiefe + 1:
                    r.append("</li></%s>" % stack.pop())
                if len(stack) == tiefe + 1:
                    r.append("</li>")
                while len(stack) < tiefe + 1:
                    t = "ol" if geordnet else "ul"
                    stack.append(t)
                    r.append("<%s>" % t)
                r.append("<li>" + _inline_html(text))
            while stack:
                r.append("</li></%s>" % stack.pop())
            o.append("".join(r))
    return "\n".join(o)


def _bb_esc(s):
    return s.replace("[", "\x00lb\x00").replace("]", "[rb]").replace("\x00lb\x00", "[lb]")


def _inline_bb(s):
    s = _bb_esc(s)
    s = re.sub(r"`([^`]+)`", r"[code]\1[/code]", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"[b]\1[/b]", s)
    s = re.sub(r"(?<![\w*])\*([^*\s][^*]*?)\*(?![\w*])", r"[i]\1[/i]", s)
    return s


def md_bb(md):
    """Markdown -> BBCode für ein RichTextLabel (Godot 4: [lb] / [rb] für eckige Klammern)"""
    o = []
    for art, d in _bloecke(md):
        if art in ("h1", "h2", "h3"):
            o.append("[font_size=%d][b]%s[/b][/font_size]" % ({"h1": 22, "h2": 18, "h3": 16}[art], _inline_bb(d)))
        elif art == "p":
            o.append(_inline_bb(d))
        elif art == "code":
            o.append("[bgcolor=#0f141b][color=#d6e2ee][code]" + _bb_esc(d) + "[/code][/color][/bgcolor]")
        elif art == "table":
            n = max(len(r) for r in d)
            cells = "".join("[cell]%s%s%s[/cell]" % ("[b]" if k == 0 else "", _inline_bb(c), "[/b]" if k == 0 else "")
                            for k, row in enumerate(d) for c in (row + [""] * (n - len(row))))
            o.append("[table=%d]%s[/table]" % (n, cells))
        elif art == "list":
            r, nr = [], {}
            for tiefe, geordnet, text in d:
                nr[tiefe] = nr.get(tiefe, 0) + 1 if geordnet else 0
                for k in list(nr):
                    if k > tiefe:
                        del nr[k]
                r.append("    " * tiefe + ("%d. " % nr[tiefe] if geordnet else "•  ") + _inline_bb(text))
            o.append("\n".join(r))
    return "\n\n".join(o)


# ---- Daten --------------------------------------------------------------------------------------------------------------
def daten():
    """alles, was MoveEye und der Simulator brauchen, und die Prüfsumme darüber"""
    bilder = {}
    for bid, (src, simf, tab, ic, titel) in BILDER.items():
        b = _lies(os.path.join(VERK, src), True)
        if b[:3] != b"\xff\xd8\xff":
            sys.exit(src + ": kein JPG")
        w, h = _jpg_groesse(b)
        bilder[bid] = {"quelle": "hardware/gehaeuse/Dokumente/Verkabelung/" + src, "sim": simf, "reiter": tab, "ic": ic, "titel": titel,
                       "bytes": b, "sha256": hashlib.sha256(b).hexdigest(), "groesse": len(b), "w": w, "h": h}
    doks = {}
    for did, (src, tab, ic, titel) in DOKS.items():
        mds = {}                                         # de = src; translations next to it: name.en.md / .fr.md / .it.md / .rm.md
        for L in LANGS:
            pp = os.path.join(REPO, src if L == "de" else src[:-3] + "." + L + ".md")
            if os.path.isfile(pp):
                mds[L] = _lies(pp)
        doks[did] = {"quelle": src, "reiter": tab, "ic": ic, "titel": titel, "sprachen": sorted(mds),
                     "html": {L: md_html(m) for L, m in mds.items()}, "bb": {L: md_bb(m) for L, m in mds.items()},
                     "sha256": hashlib.sha256(json.dumps(mds, sort_keys=True, ensure_ascii=False).encode()).hexdigest()}
    offen = offen_punkte()
    nr = (json.loads(_lies(BAU)).get("nachruesten") or {})
    dateien = {}
    for g in nr.get("gruppen", []):
        for b in g.get("bilder", []):                    # Nachrüsten: Vorschau / Skizze – wie die Bilder in Verkabeln (Ansicht, Zoom)
            raw = _lies(os.path.join(NR_DIR, b["datei"]), True)
            if raw[:3] != b"\xff\xd8\xff":
                sys.exit(b["datei"] + ": kein JPG")
            w, hh = _jpg_groesse(raw)
            bilder[b["id"]] = {"quelle": os.path.relpath(os.path.join(NR_DIR, b["datei"]), REPO).replace(os.sep, "/"),
                               "sim": "nachruesten_" + os.path.basename(b["datei"]),
                               "reiter": "drucken", "ic": b.get("ic", "🖼"), "titel": b["titel"], "bytes": raw,
                               "sha256": hashlib.sha256(raw).hexdigest(), "groesse": len(raw), "w": w, "h": hh}
        for tl in g.get("teile", []):                    # the STL to download (K1–K4: from the v6 ZIP, not here)
            if tl.get("quelle", "repo") != "repo":
                continue
            raw = _lies(os.path.join(NR_DIR, tl["datei"]), True)
            if not re.fullmatch(r"[A-Za-z0-9_]+\.stl", tl["datei"]) or len(raw) < 84:
                sys.exit(tl["datei"] + ": keine STL / Name")
            dateien[tl["datei"]] = {"quelle": "hardware/gehaeuse/Dokumente/Nachruesten/" + tl["datei"], "sim": "nachruesten_" + tl["datei"],
                                    "bytes": raw, "sha256": hashlib.sha256(raw).hexdigest(), "groesse": len(raw), "abruf": len(raw) > EINBETTEN_MAX}
    packen = _lies(PACKEN).split('\nif __name__ == "__main__":')[0]
    pl = (nr.get("platte") or {}).get("datei")
    if pl:                                               # the plate «Zusatzteile» (3MF): built here from exactly these parts
        raw = platte_zusatzteile(nr, packen)
        pp = os.path.join(NR_DIR, pl)                    # the same model as the file in the repository = that file stays (zlib of
        if os.path.isfile(pp) and _modell(_lies(pp, True)) == _modell(raw):   # another Python packs other bytes – CI 4.86.0)
            raw = _lies(pp, True)
        dateien[pl] = {"quelle": "hardware/gehaeuse/Dokumente/Nachruesten/" + pl, "sim": "nachruesten_" + pl, "bytes": raw,
                       "sha256": hashlib.sha256(raw).hexdigest(), "groesse": len(raw), "abruf": len(raw) > EINBETTEN_MAX}
    h = hashlib.sha256()
    for bid in sorted(bilder):
        h.update(("bild:%s:%s\0" % (bid, bilder[bid]["sha256"])).encode())
    for did in sorted(doks):
        h.update(("dok:%s:%s\0" % (did, doks[did]["sha256"])).encode())
    h.update(json.dumps(offen, ensure_ascii=False, sort_keys=True).encode())
    for k in sorted(dateien):
        h.update(("datei:%s:%s\0" % (k, dateien[k]["sha256"])).encode())
    h.update(json.dumps(nr, ensure_ascii=False, sort_keys=True).encode())
    h.update(packen.encode())
    h.update(json.dumps([BILDER, DOKS], ensure_ascii=False, sort_keys=True).encode())
    h.update(_lies(os.path.abspath(__file__), True))      # this tool (converter) too: a new converter = new output
    return {"sha": h.hexdigest(), "bilder": bilder, "doks": doks, "offen": offen, "dateien": dateien, "packen": packen}


KLEB_DIR = os.path.join(REPO, "hardware", "gehaeuse_v6_beta", "klebehalter")


def _modell(b):
    """the model text of a 3MF (what counts; the zip bytes depend on the zlib of the Python that packed it)"""
    import io
    import zipfile
    try:
        return zipfile.ZipFile(io.BytesIO(b)).read("3D/3dmodel.model")
    except Exception:
        return None


def platte_zusatzteile(nr, packen):
    """the plate «Zusatzteile» (Besitzer 13.12.2026): all special parts once (repo STL + K1–K4 of the v6 data), X2D bed"""
    ns = {"__name__": "platte_packen"}
    exec(compile(packen, PACKEN, "exec"), ns)
    teile = []
    for g in nr.get("gruppen", []):
        for tl in g.get("teile", []):
            if tl.get("quelle", "repo") == "repo":
                p = os.path.join(NR_DIR, tl["datei"])
            else:                                        # K1–K4: the STL next to the v6 data (same file as in the v6 ZIP)
                k = re.search(r"_(3[89]|4[01])_", tl["datei"])
                kk = {"38": "K1", "39": "K2", "40": "K3", "41": "K4"}[k.group(1)] if k else ""
                c = [f for f in sorted(os.listdir(KLEB_DIR)) if f.startswith("MoveEye_v6_%s_" % kk) and f.endswith(".stl")] if kk else []
                if not c:
                    sys.exit("Zusatzteile: STL zu %s fehlt in %s" % (tl["id"], KLEB_DIR))
                p = os.path.join(KLEB_DIR, c[0])
            teile.append({"name": tl["id"], "tri": ns["wp_stl_lesen"](_lies(p, True)), "menge": int(tl.get("stueck", 1))})
    b, _fn, info = ns["wp_paket"](teile, "MoveEye_Zusatzteile")
    if info["platten"] != 1 or info["zu_gross"]:
        sys.exit("Zusatzteile: passen nicht auf eine Platte (%s)" % info)
    return b


def _jpg_groesse(b):
    i = 2
    while i < len(b) - 9:
        if b[i] != 0xFF:
            i += 1
            continue
        mk = b[i + 1]
        if mk in (0xC0, 0xC1, 0xC2):
            return int.from_bytes(b[i + 7:i + 9], "big"), int.from_bytes(b[i + 5:i + 7], "big")
        i += 2 + int.from_bytes(b[i + 2:i + 4], "big")
    return 0, 0


def _sortiert(o):
    """dict with sorted keys (stable repr)"""
    if isinstance(o, dict):
        return {k: _sortiert(o[k]) for k in sorted(o)}
    if isinstance(o, list):
        return [_sortiert(x) for x in o]
    return o


def mw_text(D):
    """quelle/639ve_daten_unterlagen.py"""
    meta = {"bilder": {k: {x: v[x] for x in ("quelle", "reiter", "ic", "titel", "sha256", "groesse", "w", "h")} for k, v in D["bilder"].items()},
            "doks": {k: {x: v[x] for x in ("quelle", "reiter", "ic", "titel", "sha256", "sprachen")} for k, v in D["doks"].items()},
            "offen": D["offen"], "dateien": {k: {x: v[x] for x in ("quelle", "sha256", "groesse", "abruf")} for k, v in D["dateien"].items()}}
    out = ['#@ MoveEye – Teil 639ve: Daten «Unterlagen» der Werkstatt «Bauen» (639we): Pin-Belegung und Stromlaufplan (JPG, base64), '
           'die Dokumente «Einrichtung Raspberry Pi» und «SSD statt Speicherkarte» (HTML) und die offenen Punkte der Verkabelung '
           '(5 Sprachen) und die Teile von «Nachrüsten (provisorisch)» (STL, Vorschau, Skizze). Erzeugt von werkzeuge/werkstatt_unterlagen.py (auch bei jedem Bau von werkzeuge/bauen.py) – NICHT VON HAND '
           'ÄNDERN. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt (die grossen Texte kommen ins Zusatz-ZIP).',
           "#@ Thema: gehaeuse, programm",
           "#@ Einstieg: WU_DATEN {meta, doks}, WU_BILDER, WU_DATEIEN (gelesen von 639we)",
           "#@ Überschreibt: –",
           "#@ Startet: –",
           "#@ Tests: werkzeuge/werkstatt_unterlagen_test.py, werkzeuge/werkstatt_unterlagen_test.gd",
           "#@ Entscheide: «Zwei Knöpfe oben im Reiter «Verkabeln»», «MoveEye und Simulator», Unterlagen verknüpfen (Besitzer 13.12.2026)",
           "# ----------------------------------------------------------------------------",
           "# Quellen: hardware/gehaeuse/Dokumente/Verkabelung/ (Bilder, LIESMICH «OFFEN»), hardware/gehaeuse/bau.json (verkabelung …",
           "# «unklar»), docs/Einrichtung_Raspberry_Pi.md, docs/SSD_am_Pi5.md. WU_QUELLE_SHA: Prüfsumme über genau diese Inhalte und das",
           "# Werkzeug; bauen.py --pruefen und der Selbsttest (639we) vergleichen sie im Repository mit der Quelle.",
           "# WU_BILDER: id -> [sha256, Grösse, base64] (Bytes der JPG unverändert); WU_DATEIEN: STL von «Nachrüsten» ebenso. WU_DATEN: meta (Titel, Symbole, Reiter, Grösse der",
           "# Bilder, offene Punkte) und doks (id -> HTML aus Markdown, escaped) – EIN Literal: es kommt ganz in die Zusatz-ZIP.",
           "# ----------------------------------------------------------------------------",
           "WU_QUELLE_SHA = %r" % D["sha"],
           "WU_DATEN = {",
           "    'meta': %r," % _sortiert(meta),
           "    'doks': {"]
    for k in sorted(D["doks"]):
        out.append("        %r: %r," % (k, D["doks"][k]["html"]))
    out += ["    },", "}", "WU_BILDER = {"]
    for k in sorted(D["bilder"]):
        v = D["bilder"][k]
        out.append("    %r: [%r, %d, %r]," % (k, v["sha256"], v["groesse"], base64.b64encode(v["bytes"]).decode()))
    out += ["}", "WU_DATEIEN = {"]
    for k in sorted(D["dateien"]):
        v = D["dateien"][k]
        if v["abruf"]:
            continue
        out.append("    %r: [%r, %d, %r]," % (k, v["sha256"], v["groesse"], base64.b64encode(v["bytes"]).decode()))
    out += ["}", "# Druckplatte verteilen + 3MF: der Text von werkzeuge/platte_packen.py (ohne den Teil für die Kommandozeile), 639we führt ihn aus",
            "WP_PACKEN_PY = %r" % D["packen"], ""]
    return "\n".join(out)


def sim_json_text(D):
    o = {"_hinweis": "Erzeugt von werkzeuge/werkstatt_unterlagen.py – nicht von Hand ändern (Quelle: hardware/gehaeuse/Dokumente/"
                     "Verkabelung, docs/, bau.json). Gelesen von scripts/werkstatt_unterlagen.gd; gleiche Daten wie MoveEye Teil 639ve.",
         "quelle_sha256": D["sha"],
         "bilder": {k: {"datei": v["sim"], "sha256": v["sha256"], "w": v["w"], "h": v["h"], "reiter": v["reiter"], "ic": v["ic"],
                        "titel": v["titel"], "quelle": v["quelle"]} for k, v in D["bilder"].items()},
         "doks": {k: {"bb": v["bb"], "sprachen": v["sprachen"], "reiter": v["reiter"], "ic": v["ic"], "titel": v["titel"], "quelle": v["quelle"]} for k, v in D["doks"].items()},
         "offen": D["offen"],
         "dateien": {k: {"datei": v["sim"], "sha256": v["sha256"], "groesse": v["groesse"], "quelle": v["quelle"]} for k, v in D["dateien"].items()}}
    return json.dumps(o, ensure_ascii=False, indent=1, sort_keys=True) + "\n"


def ziele(D):
    """Pfad -> erwarteter Inhalt (bytes)"""
    z = {MW_OUT: mw_text(D).encode(), SIM_JSON: sim_json_text(D).encode()}
    for v in D["bilder"].values():
        p = os.path.join(SIMDIR, v["sim"])
        z[p] = v["bytes"]
        z[p + ".import"] = b'[remap]\n\nimporter="keep"\n'
    for v in D["dateien"].values():
        z[os.path.join(SIMDIR, v["sim"])] = v["bytes"]
        if v["quelle"].endswith(".3mf"):                 # the plate «Zusatzteile» is written into the repository too
            z[os.path.join(REPO, v["quelle"])] = v["bytes"]
    return z


def einbetten(nur_pruefen=False, still=False):
    """schreiben bzw. prüfen; True = alles passt (oder ist jetzt geschrieben)"""
    D = daten()
    falsch = []
    for p, b in ziele(D).items():
        alt = _lies(p, True) if os.path.isfile(p) else None
        if alt == b:
            continue
        if nur_pruefen:
            falsch.append(os.path.relpath(p, REPO))
            continue
        with open(p, "wb") as fh:
            fh.write(b)
        if not still:
            print("Unterlagen: " + os.path.relpath(p, REPO) + " geschrieben")
    if falsch:
        print("UNTERSCHIED: Unterlagen der Werkstatt passen nicht zur Quelle (%s) – werkzeuge/werkstatt_unterlagen.py oder bauen.py laufen lassen"
              % ", ".join(falsch))
        return False
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--pruefen", action="store_true", help="nur prüfen (Exit 1, wenn etwas nicht zur Quelle passt)")
    a = ap.parse_args()
    ok = einbetten(nur_pruefen=a.pruefen)
    if ok:
        print("Unterlagen: passen zur Quelle (%s)" % daten()["sha"][:12])
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
