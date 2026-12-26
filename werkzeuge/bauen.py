#!/usr/bin/env python3
"""Setzt Motion Watch aus den Teilen in quelle/ zu der einen Datei webcam_bewegung_X_Y_Z.py zusammen.

Der Pi, die Update-Funktion und die Signatur arbeiten weiter mit dieser einen Datei; bearbeitet wird in quelle/.

  python3 werkzeuge/bauen.py                       # baut die Datei der aktuellen Version (APP_VERSION in quelle/010_grundlagen.py)
  python3 werkzeuge/bauen.py --pruefen             # nur vergleichen: passt die Datei im Repository zu quelle/? (GitHub-Prüfung)
                                                   # Beide prüfen auch: keine Funktion / Klasse in zwei Teilen (doppelte())
  python3 werkzeuge/bauen.py --neue-version "Text" --stufe fehler # nächste Version (X.Y.Z+1; ohne --stufe/--version: Abbruch): Nummer an allen Stellen, Zeile in der
                                                   #   Änderungsliste, Simulator-Version aus simulator3d/version.json, bauen
  python3 werkzeuge/bauen.py --neue-version "Text" --version 2.96.0     # eine bestimmte Nummer
  python3 werkzeuge/bauen.py --neue-version "Text" --stufe funktion      # ab 3.0.0: neue Funktion X.Y+1.0 (fehler = X.Y.Z+1,
                                                                         #   gross = X+1.0.0), siehe docs/regeln/Versionierung.md
  python3 werkzeuge/bauen.py --signieren SCHLUESSELDATEI                 # danach: versions.json schreiben, signieren, Selbsttest
  python3 werkzeuge/bauen.py --nur-signieren SCHLUESSELDATEI             # Drei Spuren: OHNE zu bauen (Sim- oder Gehäuse-Release:
                                                                         #   die veröffentlichte MoveEye-Datei bleibt Byte für Byte)
                                                                         #   versions.json mit Block «sim» neu signieren, Selbsttest
  python3 werkzeuge/bauen.py --groessen                                  # was braucht am meisten Platz? (Teile, Literale,
                                                                         #   und was mit welchem Grund in der Hauptdatei bleibt)

Zusatzdaten (31.10.2026, Paket «MoveEye-Datei verkleinern»): grosse Literale (Web-Seiten, JavaScript, Bilder als base64,
Übersetzungen) und der ältere Teil der Änderungsliste kommen beim Bauen in moveeye_daten_X_Y_Z.zip neben der Datei
(Geräte bis 2.98.x nehmen nur Programmdateien bis 8 MiB an). quelle/ bleibt unverändert; die grosse Datei lädt die ZIP
beim Start (Teil 012) und kennt ihre Prüfsumme (ZD_SHA256). Beide Dateien gehören zusammen ins Repository.

Schlank (07.11.2026, für 3.59.0): zusätzlich kommen kleinere statische Inhalte ab 1 KiB (Übersetzungen, Anleitung, Web-Seiten /
JS / CSS) in die ZIP, die Tabellen _HX… behalten nur Deutsch, und die Hauptdatei hat keine Kommentare und Docstrings von
Funktionen / Klassen und ist mit Tabs eingerückt (gleiche Zeilennummern; die Originalzeilen stehen in der ZIP, zd_source()
setzt sie wieder ein). Grenze der Hauptdatei: Warnung ab 4 MiB, Abbruch ab 5 MiB.

Hauptdatei kleiner (12.11.2026): Folgezeilen mit Tabs (ZD_FOLGEZEILEN), der Prüf-Code «…_selftest» als Quelltext in der ZIP
(ZD_PRUEFCODE, _zd_fn in Teil 012), kleine Anleitungs-Texte (ZD_KLEIN_NAMEN). Jeder Bau zeigt die Grösse und die Luft bis zur
Warnung; werkzeuge/hauptdatei_groesse_test.py (CI «basis») wird rot, wenn weniger als GROESSE_LUFT (150 KiB) bleiben.

Zweite Runde (13.11.2026): Hilfsfunktionen nur des Prüf-Codes (pruefhelfer_namen), fr / it / rm ab ZD_MIN_TR, Tabellen _HX…
mit Namen als Schlüssel (_zd_hxk in Teil 012), Ergänzungen der Anleitung (ZD_ANLEITUNG, anleitung_namen). Deutsch bleibt.

Dritte Runde (14.11.2026): das Deutsch der Tabellen _HX… in die ZIP, die englischen Schlüssel bleiben (ZD_HX_DE_ZIP; Alarm,
Push, Schutz, Sicherheit … behalten Deutsch: ZD_HX_DE_BLEIBT), und keine unnötigen Leerzeichen in eingerückten Anweisungen
(ZD_LEERZEICHEN; die Plätze stehen in der ZIP, «luecken»). Die obere Ebene bleibt Zeichen für Zeichen.

Vierte Runde (24.12.2026, Besitzer, Codewort 18:03): Tabellen _HX…, die nur mit hx_register(…) eingetragen werden, kommen samt
den englischen Schlüsseln in die ZIP (ZD_HX_GANZ, hx_nur_eingetragen) - ohne ZIP zeigt tr() den englischen Text wie vorher.

Den Schlüssel nie ins Repository legen.
"""
import argparse
import ast
import glob
import hashlib
import json
import os
import re
import subprocess
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
QUELLE = os.path.join(REPO, "quelle")


def teile():
    return sorted(f for f in os.listdir(QUELLE) if f.endswith(".py") and f[:3].isdigit())


def lesen(name):
    with open(os.path.join(QUELLE, name), encoding="utf-8", newline="") as f:
        t = f.read()
    while t.startswith("#@"):                                  # the head line of the part is not part of the program
        t = t.split("\n", 1)[1] if "\n" in t else ""
    return t


def schreiben(name, text):
    with open(os.path.join(QUELLE, name), encoding="utf-8", newline="") as f:
        alt = f.read()
    head = ""
    while alt.startswith("#@"):
        line, alt = alt.split("\n", 1)
        head += line + "\n"
    with open(os.path.join(QUELLE, name), "w", encoding="utf-8", newline="") as f:
        f.write(head + text)


WRAPS_RE = re.compile(r"#\s*wraps:\s*([A-Za-z_][A-Za-z0-9_.]*)")


def _namen(name, text):
    """the top-level names of one part: [(name, line, kind, marked)] - def / class, and assignments to a name
    (only the ones that rebind a function: checked by the caller). marked = an intended wrapper (see doppelte())."""
    tree = ast.parse(text, name)
    lines = text.split("\n")
    alias = {}                                                  # _x_base = x  -> x may be redefined below in this part
    out = []

    def nodes(body, inner):
        for nd in body:
            if isinstance(nd, (ast.If, ast.Try)) and not inner:     # try: def a ... except: def a  (one part, one choice)
                subs = list(nd.body) + list(getattr(nd, "orelse", [])) + list(getattr(nd, "finalbody", []))
                for h in getattr(nd, "handlers", []):
                    subs += h.body
                yield from ((x, True) for x, _i in nodes(subs, True))
            else:
                yield nd, inner

    seen_inner = set()
    for nd, inner in nodes(tree.body, False):
        first = min([nd.lineno] + [d.lineno for d in getattr(nd, "decorator_list", [])])
        above = ""
        for j in range(first - 2, -1, -1):
            if lines[j].strip():
                above = lines[j].strip()
                break
        m = WRAPS_RE.search(above) or WRAPS_RE.search(lines[nd.lineno - 1])
        if isinstance(nd, ast.ClassDef):                         # its methods (Klasse.methode = … later replaces one)
            for m_ in nd.body:
                if isinstance(m_, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    out.append((nd.name + "." + m_.name, m_.lineno, "method", False))
        if (isinstance(nd, ast.Assign) and len(nd.targets) == 1 and isinstance(nd.targets[0], ast.Attribute)
                and isinstance(nd.targets[0].value, ast.Name)):
            out.append((nd.targets[0].value.id + "." + nd.targets[0].attr, nd.lineno, "=",
                        bool(m and m.group(1) in (nd.targets[0].attr, nd.targets[0].value.id + "." + nd.targets[0].attr))))
            continue
        if isinstance(nd, ast.Assign) and len(nd.targets) == 1 and isinstance(nd.targets[0], ast.Name):
            tg = nd.targets[0].id
            if isinstance(nd.value, ast.Name) and tg.startswith("_") and nd.value.id in tg:
                alias[nd.value.id] = nd.lineno
                continue
            out.append((tg, nd.lineno, "=", bool(m and m.group(1) == tg)))
        elif isinstance(nd, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if inner:
                if nd.name in seen_inner:
                    continue
                seen_inner.add(nd.name)
            kind = "class" if isinstance(nd, ast.ClassDef) else "def"
            marked = bool(m and m.group(1) == nd.name) or alias.get(nd.name, 10 ** 9) < nd.lineno
            out.append((nd.name, nd.lineno, kind, marked))
    return out


UIG_TEIL = "639p_ui_gemeinsam.py"                         # P1: die gemeinsame Menü-Datei, eingebettet als UI_GEMEINSAM
UIG_JSON = os.path.join(REPO, "simulator3d", "ui_gemeinsam.json")
UIG_RE = re.compile(r'(UI_GEMEINSAM = json\.loads\(r""")(.*?)("""\))', re.S)


def eingebettet_text(daten):
    """UI_GEMEINSAM und FEHLER_KATALOG bleiben in der Hauptdatei (ZD_KEEP_NAMES), darum ohne Einrückung und ohne Leerzeichen zwischen den
    Werten (5.29.0: rund 20 KiB weniger). Weiter ein Wert pro Zeile, damit git und der Vergleich Änderungen zeigen. Die JSON-Dateien in
    simulator3d/ bleiben, wie sie sind. Was sich nicht genau gleich zurücklesen lässt, wird nie eingebettet."""
    t = json.dumps(daten, ensure_ascii=False, indent=0, separators=(",", ":"))
    if json.dumps(json.loads(t), ensure_ascii=False) != json.dumps(daten, ensure_ascii=False):      # (auch die Reihenfolge)
        raise ValueError("eingebettete Daten lesen sich nicht gleich zurück")
    return t


def ui_gemeinsam_einbetten(nur_pruefen=False):
    """P1 (Besitzer 31.10.2026): simulator3d/ui_gemeinsam.json als UI_GEMEINSAM in quelle/639p_ui_gemeinsam.py schreiben (eine
    Quelle für MoveEye und den Simulator; die Signatur der Hauptdatei deckt sie mit ab). nur_pruefen: nur melden, ob es passt."""
    if not os.path.isfile(os.path.join(QUELLE, UIG_TEIL)) or not os.path.isfile(UIG_JSON):
        return True
    with open(UIG_JSON, encoding="utf-8") as f:
        neu = eingebettet_text(json.load(f))
    if '"""' in neu or neu.endswith("\\"):
        print("FEHLER: simulator3d/ui_gemeinsam.json enthält \"\"\" – so nicht einbettbar")
        return False
    t = lesen(UIG_TEIL)
    m = UIG_RE.search(t)
    if not m:
        print("FEHLER: %s ohne «UI_GEMEINSAM = json.loads(r\"\"\"…\"\"\")»" % UIG_TEIL)
        return False
    if m.group(2) == neu:
        return True
    if nur_pruefen:
        print("UNTERSCHIED: quelle/%s passt nicht zu simulator3d/ui_gemeinsam.json – werkzeuge/bauen.py laufen lassen" % UIG_TEIL)
        return False
    schreiben(UIG_TEIL, t[:m.start(2)] + neu + t[m.end(2):])
    print("eingebettet: simulator3d/ui_gemeinsam.json -> quelle/%s" % UIG_TEIL)
    return True


FXK_TEIL = "639u_fehler_hilfe.py"                          # Fehler-QR: der gemeinsame Fehler-Katalog, eingebettet als FEHLER_KATALOG
FXK_JSON = os.path.join(REPO, "simulator3d", "fehler_katalog.json")
FXK_RE = re.compile(r'(FEHLER_KATALOG = json\.loads\(r""")(.*?)("""\))', re.S)


def fehler_katalog_einbetten(nur_pruefen=False):
    """Fehler-QR (Besitzer 01.11.2026): simulator3d/fehler_katalog.json als FEHLER_KATALOG in quelle/639u_fehler_hilfe.py (wie
    ui_gemeinsam_einbetten). Bleibt in der Hauptdatei (ZD_KEEP_NAMES): die Hilfe zu Fehlern geht auch ohne Zusatzdaten."""
    if not os.path.isfile(os.path.join(QUELLE, FXK_TEIL)) or not os.path.isfile(FXK_JSON):
        return True
    with open(FXK_JSON, encoding="utf-8") as f:
        neu = eingebettet_text(json.load(f))
    if '"""' in neu or neu.endswith("\\"):
        print("FEHLER: simulator3d/fehler_katalog.json enthält \"\"\" – so nicht einbettbar")
        return False
    t = lesen(FXK_TEIL)
    m = FXK_RE.search(t)
    if not m:
        print("FEHLER: %s ohne «FEHLER_KATALOG = json.loads(r\"\"\"…\"\"\")»" % FXK_TEIL)
        return False
    if m.group(2) == neu:
        return True
    if nur_pruefen:
        print("UNTERSCHIED: quelle/%s passt nicht zu simulator3d/fehler_katalog.json – werkzeuge/bauen.py laufen lassen" % FXK_TEIL)
        return False
    schreiben(FXK_TEIL, t[:m.start(2)] + neu + t[m.end(2):])
    print("eingebettet: simulator3d/fehler_katalog.json -> quelle/%s" % FXK_TEIL)
    return True


def unterlagen_einbetten(nur_pruefen=False):
    """real-werkstatt-unterlagen (Besitzer 13.12.2026): Pin-Belegung, Stromlaufplan, offene Punkte der Verkabelung und die Dokumente
    «Einrichtung Raspberry Pi» / «SSD statt Speicherkarte» für «Bauen» – werkzeuge/werkstatt_unterlagen.py schreibt daraus
    quelle/639ve_daten_unterlagen.py und die Dateien des Simulators (simulator3d/inhalte/gehaeuse/unterlagen*). Ändert sich eine
    Quelle, bettet jeder Bau sie neu ein (wie ui_gemeinsam_einbetten); nur_pruefen: nur melden, ob alles passt."""
    hier = os.path.dirname(os.path.abspath(__file__))     # (a copy of bauen.py alone - tests build quelle/ elsewhere - leaves 639ve as it is)
    if not (os.path.isfile(os.path.join(QUELLE, "639ve_daten_unterlagen.py")) and os.path.isfile(os.path.join(hier, "werkstatt_unterlagen.py"))
            and os.path.isfile(os.path.join(REPO, "hardware", "gehaeuse", "bau.json"))):
        return True
    sys.path.insert(0, hier)
    import werkstatt_unterlagen as wu
    # only the MoveEye part (quelle/639ve, the plate in hardware/) is written / checked strictly here; the copies in simulator3d/
    # belong to the Sim track (its own release, may run ahead of MoveEye) – a difference there is a warning, and a build of MoveEye
    # never writes them (python3 werkzeuge/werkstatt_unterlagen.py does)
    D = wu.daten()
    falsch, sim = [], []
    for p, b in wu.ziele(D).items():
        rel = os.path.relpath(p, REPO).replace(os.sep, "/")
        alt = open(p, "rb").read() if os.path.isfile(p) else None
        if alt == b:
            continue
        if rel.startswith("simulator3d/"):
            sim.append(rel)
            continue
        if nur_pruefen:
            falsch.append(rel)
            continue
        with open(p, "wb") as fh:
            fh.write(b)
        print("eingebettet: " + rel)
    if sim:
        print("WARNUNG: Unterlagen im Simulator weichen ab (%s) – werkzeuge/werkstatt_unterlagen.py, kommt mit dem Sim-Release"
              % ", ".join(sim))
    if falsch:
        print("UNTERSCHIED: Unterlagen der Werkstatt passen nicht zur Quelle (%s) – werkzeuge/bauen.py laufen lassen" % ", ".join(falsch))
        return False
    return True


FAP_TEIL = "639zzzzzzzzzzs_flipper_fap.py"                # Flipper-App: flipper/dist/moveeye.fap, eingebettet als FLIPPER_FAP_B64
FAP_DATEI = os.path.join(REPO, "flipper", "dist", "moveeye.fap")
FAP_RE = re.compile(r'(# >>> FAP \(bauen\.py\)\n)(.*?)(# <<< FAP\n)', re.S)


def fap_block(data):
    """the generated block: size, SHA-256 (stay in the main file) and the base64 (moves to the data zip, > 4 KiB)"""
    import base64
    b = base64.b64encode(data).decode("ascii")
    rows = "".join('    "%s"\n' % b[i:i + 100] for i in range(0, len(b), 100))
    return ('FLIPPER_FAP_SIZE = %d\nFLIPPER_FAP_SHA256 = "%s"\nFLIPPER_FAP_B64 = (\n%s)\n'
            % (len(data), hashlib.sha256(data).hexdigest(), rows or '    ""\n'))


def fap_einbetten(nur_pruefen=False):
    """Flipper-App (Besitzer 12.12.2026 «Wann kommt die App?»): flipper/dist/moveeye.fap als FLIPPER_FAP_B64 in
    quelle/639zzzzzzzzzzs_flipper_fap.py (wie ui_gemeinsam_einbetten). Die App kommt so mit der Zusatz-ZIP auf den Pi – die ZIP
    ist über ZD_SHA256 durch die Signatur der Hauptdatei gedeckt. nur_pruefen: nur melden, ob es passt."""
    if not os.path.isfile(os.path.join(QUELLE, FAP_TEIL)) or not os.path.isfile(FAP_DATEI):
        return True
    with open(FAP_DATEI, "rb") as f:
        neu = fap_block(f.read())
    t = lesen(FAP_TEIL)
    m = FAP_RE.search(t)
    if not m:
        print("FEHLER: %s ohne Block «# >>> FAP (bauen.py)» … «# <<< FAP»" % FAP_TEIL)
        return False
    if m.group(2) == neu:
        return True
    if nur_pruefen:
        print("UNTERSCHIED: quelle/%s passt nicht zu flipper/dist/moveeye.fap – werkzeuge/bauen.py laufen lassen" % FAP_TEIL)
        return False
    schreiben(FAP_TEIL, t[:m.start(2)] + neu + t[m.end(2):])
    print("eingebettet: flipper/dist/moveeye.fap -> quelle/%s" % FAP_TEIL)
    return True


def doppelte():
    """2.98.18: every top-level function / class defined in more than one part (or twice in one part) - the later one silently
    replaces the earlier one (2.98.17: bt_scan of 300 replaced the loudspeaker search of 250). Allowed only for an intended
    wrapper, marked in the later part by
        _<name>_base = <name>        (any name with a leading «_» that contains <name>, above the new def), or
        # wraps: <name>              (comment on the line before the def / its decorator, or at the end of the def line)
    Also a plain assignment «<name> = …» to a function of another part, or «Klasse.methode = …» to a method the class
    already has, needs «# wraps: <name>».
    Returns the list of problems (empty = ok)."""
    defs, probs = {}, []
    alle = [(n, _namen(n, lesen(n))) for n in teile()]
    funcs = {nm for _n, xs in alle for nm, _l, k, _m in xs if k != "="}
    for n, xs in alle:
        for nm, ln, kind, marked in xs:
            if kind == "=" and nm not in funcs:
                continue
            if kind == "method":
                if nm not in defs:
                    defs[nm] = (n, ln)
                continue
            if nm in defs and not marked:
                tip = ("«# wraps: %s» davor" % nm) if "." in nm else ("«_%s_base = %s» oder «# wraps: %s» davor" % (nm, nm, nm))
                probs.append("%s:%d %s %s – schon in %s:%d (Wrapper? %s)" % (n, ln, kind, nm, defs[nm][0], defs[nm][1], tip))
            if kind != "=" and not (kind == "method" and nm in defs):
                defs.setdefault(nm, (n, ln))
    return probs


def doppelte_melden():
    p = doppelte()
    for x in p:
        print("DOPPELT: " + x)
    if p:
        print("%d doppelte Namen: der spätere Teil ersetzt den früheren still. Umbenennen oder als Wrapper markieren." % len(p))
    return not p


def zusammensetzen():
    return "".join(lesen(n) for n in teile())


# ---------------------------------------------------------------------------- Zusatzdaten (moveeye_daten_X_Y_Z.zip)
ZD_MIN = 4096                       # literals from this size (bytes of source) are moved out
ZD_MIN_KLEIN = 1024                 # 3.59.0: pure static content (translations, manual, web pages / JS / CSS) from this size
ZD_NEU = 20                         # the list of changes in the file keeps the entries of the newest 20 versions (owner 15.12.2026: was 30, the main file needs room)
ZD_KEEP_PARTS = ("000_", "010_", "012_", "020_")   # head, basics, loader, settings: always in the file
# tables the core needs (settings schema, German texts, menu structure, guides with index access) stay in the file
ZD_KEEP_NAMES = {"CFG", "TOGGLES", "SLIDERS", "TEXTS", "SECTIONS", "DE", "QUICK_GUIDE", "MENU_SHORT", "GUIDE_TIPS", "_DETAIL",
                 "G2_UI", "SET_HELP", "GONL_DE", "ALMANAC", "PAUSE_PAGE", "LANGS",
                 "FEHLER_KATALOG",                 # Fehler-QR: die Hilfe zu Fehlern geht auch ohne Zusatzdaten (639u)
                 "UI_GEMEINSAM"}                   # Schlank: Menü-Datei (Fenster, Kopf 639t) - ohne Zusatzdaten startete 3.58.0 nicht
# Hauptdatei kleiner (Nov. 2026): kleine Texte der Anleitung, die schon ab ZD_MIN_KLEIN in die ZIP dürfen. Nur Namen
# eintragen, die nachgeprüft sind: ein Dict {Sprache: Text}, gelesen nur als NAME[lang] in einer Funktion, die die Anleitung
# zusammensetzt (ohne ZIP gibt _ZDDict "" zurück, die Anleitung selbst steckt auch in der ZIP). Nie Tabellen, die beim
# Laden des Programms ausgepackt oder indiziert werden (dann stürzt der Start ohne ZIP ab).
ZD_KLEIN_NAMEN = {"_HELP_FOTAQ", "_HELP_VERLAUF", "_HELP_FUNNEL", "_HELP_LVK", "_HELP_SIMPI", "_HELP_KW", "_HELP_BLINKI", "_HELP_LN",
                  "INFO_TEXT"}     # 4.97.1: texts of «Über MoveEye» (584) - read only with .get(…) or [] (ohne ZIP: nichts gezeigt)
ZD_KEEP_PREFIX = ("_HX",)          # the translation tables _HX… also carry the German texts (DE) that the start needs
# Hauptdatei kleiner, zweite Runde (13.11.2026): Übersetzungen fr / it / rm schon ab ZD_MIN_TR in die ZIP - Tabellen _HX…
# {Englisch: (de, fr, it, rm)} (das Deutsch bleibt wie bisher in der Datei, _zd_hx) und TRX[…].update({…}) (nur fr / it / rm).
# Auch Tabellen _HX…, deren Schlüssel Namen sind (PL_HEIC_MSG: …, SET_HELP['x'][0]: …): Schlüssel und Deutsch bleiben in der
# Datei, fr / it / rm kommen aus der ZIP (_zd_hxk, Teil 012; ohne ZIP wie _zd_hx). Deutsche Texte bleiben immer in der Datei.
ZD_MIN_TR = 256
# Ergänzungen der Anleitung per Ersetzen («for _a, _b in ((alt, neu), …): HELP_PAGE = HELP_PAGE.replace(…)»): die Anleitung
# selbst steckt in der ZIP (ohne ZIP ist HELP_PAGE die Seite «Zusatzdaten fehlen»), also auch die Paare. Nur Schleifen auf
# oberster Ebene, die nichts anderes tun, als diese Namen neu zu setzen; ohne ZIP läuft die Schleife nicht (Ersatz «()»).
ZD_ANLEITUNG = ("HELP_PAGE", "HELP_X")
# Schlank (3.59.0): a table _HX… {English: (de, fr, it, rm)} keeps only {English: de} in the file (fallback _zd_hx, 012);
# the whole table with fr / it / rm goes to the zip. Tables {English: (fr, it, rm)} (no German) go to the zip as a whole.
ZD_DATE = (2026, 1, 1, 0, 0, 0)     # fixed time stamp in the zip
# Ablage entlasten (Review Nov. 2026): daten.json steht UNGEPACKT in der ZIP (ZIP_STORED). Der Inhalt ändert sich von Version
# zu Version nur zu wenigen Prozent; ungepackt speichert git dafür nur den Unterschied (gemessen 3.69.2 - 3.77.0: 0.06 - 0.11 MB
# pro Version statt 4.9 MB), gepackt war jede ZIP für git ein ganz neuer Block. Preis: die Geräte laden rund 10 MB statt
# 4.9 MB (Grenze der Geräte: 64 MiB, ZD_MAX_BYTES in Teil 397 seit der ersten Zusatzdatei; die Programme lesen jede ZIP,
# gepackt oder nicht). Abbruch weit vor der Grenze der Geräte: ZD_GRENZE. Zurück auf gepackt: ZD_GEPACKT = True - eine schon
# gebaute ZIP wird nur bei anderem INHALT neu geschrieben (veröffentlichte Dateien bleiben Byte für Byte).
ZD_GEPACKT = False
ZD_GRENZE = 32 * 1024 * 1024        # the data zip never gets bigger than half of what the devices accept


# Hauptdatei kleiner (Nov. 2026): Prüf-Code. Die Funktionen «…_selftest» laufen nur bei «--self-test» (Integrator, GitHub),
# nie im Betrieb eines Geräts - sie waren rund 280 KB der Hauptdatei. Ihr Quelltext steht jetzt als Eintrag «Teil/name()» in
# der Zusatzdatei; in der Hauptdatei bleibt an derselben Zeile «name = _zd_fn('Teil/name()')» und darunter leere Zeilen
# (gleiche Zeilennummern). _zd_fn (012) übersetzt den Text erst beim ersten Aufruf, mit den Zeilennummern der Hauptdatei.
# Ohne Zusatzdatei meldet der Selbsttest diese Prüfungen als Fehler «Zusatzdaten fehlen»; der Betrieb braucht sie nicht.
# Ausgelagert wird eine Funktion nur, wenn sie ausschliesslich vom Selbsttest benutzt wird (pruefcode_namen()).
ZD_PRUEFCODE = True                 # False: der Prüf-Code bleibt in der Hauptdatei (dann rund 280 KB grösser)
ZD_PRUEF_RE = re.compile(r"_self_?test$")
ZD_PRUEF_VON = ("self_test",)       # these functions (the self-test itself) may use a moved-out check
ZD_PRUEF_LISTE = "SELFTEST_EXTRA"   # … and module-level statements that fill this list
_PRUEF = {"namen": None}


def pruefcode_namen(neu=False):
    """the top-level functions «…_selftest» that only the self-test uses: referenced only inside one another, inside
    self_test() and in statements «SELFTEST_EXTRA…»; no decorator, only constants as default values, not in a part of
    ZD_KEEP_PARTS. Everything else stays in the program file."""
    if _PRUEF["namen"] is not None and not neu:
        return _PRUEF["namen"]
    if not ZD_PRUEFCODE:
        _PRUEF["namen"] = frozenset()
        return _PRUEF["namen"]
    cand, bad, trees = {}, set(), []
    for n in teile():
        tree = ast.parse(lesen(n), n)
        trees.append(tree)
        for st in tree.body:
            if isinstance(st, ast.FunctionDef) and ZD_PRUEF_RE.search(st.name):
                dflt = [d for d in st.args.defaults + st.args.kw_defaults if d is not None]
                if (st.name in cand or n.startswith(ZD_KEEP_PARTS) or st.decorator_list or st.col_offset
                        or not all(isinstance(d, ast.Constant) for d in dflt)):
                    bad.add(st.name)
                cand[st.name] = n

    def refs(nd, wo):
        if isinstance(nd, ast.Name) and nd.id in cand and not wo:
            bad.add(nd.id)
        for c in ast.iter_child_nodes(nd):
            refs(c, wo)

    def stmts(body, top):
        for st in body:
            if isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef)) and top:
                refs(st, st.name in cand or st.name in ZD_PRUEF_VON)
            elif isinstance(st, (ast.If, ast.Try, ast.With)) and top:
                for c in ast.iter_child_nodes(st):
                    if not isinstance(c, ast.stmt) and not isinstance(c, ast.ExceptHandler):
                        refs(c, False)
                stmts(st.body, top); stmts(getattr(st, "orelse", []), top); stmts(getattr(st, "finalbody", []), top)
                for h in getattr(st, "handlers", []):
                    stmts(h.body, top)
            else:
                refs(st, top and ast.unparse(st).startswith(ZD_PRUEF_LISTE))
    for tree in trees:
        stmts(tree.body, True)
    namen = set(cand) - bad
    namen |= pruefhelfer_namen(trees, namen)
    _PRUEF["namen"] = frozenset(namen)
    return _PRUEF["namen"]


# Hauptdatei kleiner, zweite Runde (13.11.2026): auch die Hilfsfunktionen, die NUR der Prüf-Code benutzt (Vergleiche mit der
# Schnittstelle, ein nachgebauter Server für den Test …), kommen als Quelltext in die ZIP. Streng: eine Funktion auf oberster
# Ebene, nur einmal definiert, ohne Dekorator, nur Konstanten als Vorgabewerte, nicht in ZD_KEEP_PARTS; jeder Name, der sie
# nennt (auch als Attribut), steht in einer Prüf-Funktion, in self_test() oder in «SELFTEST_EXTRA…»; ihr Name steht in keinem
# Text des Programms (getattr / globals() / Tabellen von Adressen) und in keinem Werkzeug ausserhalb von quelle/ (die Werkzeuge
# laden die Hauptdatei und rufen Funktionen beim Namen).
ZD_PRUEF_HELFER = True
ZD_WERKZEUG_ORDNER = ("werkzeuge", ".github", "pruefstand", "simulator", "simulator_python", "games", "hp")
ZD_WERKZEUG_NICHT = ("bauen.py", "hauptdatei_groesse_test.py")   # the build and its test only name them, they never call them


def _werkzeug_woerter():
    """all words in the tools outside quelle/ (Python, shell, workflows): a function named there stays in the program file"""
    w = set()
    for d in ZD_WERKZEUG_ORDNER:
        for root, _dirs, files in os.walk(os.path.join(REPO, d)):
            for f in files:
                if f.endswith((".py", ".sh", ".yml", ".yaml", ".txt", ".js", ".gd")) and f not in ZD_WERKZEUG_NICHT:
                    try:
                        with open(os.path.join(root, f), encoding="utf-8", errors="replace") as fh:
                            w.update(re.findall(r"[A-Za-z_]\w+", fh.read()))
                    except OSError:
                        pass
    return w


def pruefhelfer_namen(trees, pruef):
    if not (ZD_PRUEFCODE and ZD_PRUEF_HELFER):
        return set()
    defs, nodes = {}, {}
    for n, tree in zip(teile(), trees):
        for st in tree.body:
            if isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                defs.setdefault(st.name, []).append((n, st))
    wer, woerter = {}, set()                              # name -> {who mentions it}; words inside texts

    def sammeln(nd, who):
        for x in ast.walk(nd):
            if isinstance(x, ast.Name):
                wer.setdefault(x.id, set()).add(who)
            elif isinstance(x, ast.Attribute):
                wer.setdefault(x.attr, set()).add(who)
            elif isinstance(x, ast.Constant) and isinstance(x.value, str):
                woerter.update(re.findall(r"[A-Za-z_]\w+", x.value))
    for tree in trees:
        for st in tree.body:
            if isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for d in st.decorator_list + st.args.defaults + [x for x in st.args.kw_defaults if x is not None]:
                    sammeln(d, "<oben>")
                for b in st.body:
                    sammeln(b, st.name)
            else:
                sammeln(st, "<prüf>" if ast.unparse(st).startswith(ZD_PRUEF_LISTE) else "<oben>")
    aussen = _werkzeug_woerter()
    test = set(pruef) | set(ZD_PRUEF_VON)
    neu, weiter = set(), True
    while weiter:
        weiter = False
        for name, dl in defs.items():
            if name in test or name in neu or len(dl) != 1:
                continue
            n, st = dl[0]
            if not isinstance(st, ast.FunctionDef):
                continue
            dflt = [d for d in st.args.defaults + st.args.kw_defaults if d is not None]
            if (n.startswith(ZD_KEEP_PARTS) or st.decorator_list or st.col_offset
                    or not all(isinstance(d, ast.Constant) for d in dflt) or name in woerter or name in aussen):
                continue
            von = wer.get(name, set()) - {name}
            if von and all(x in test or x in neu or x == "<prüf>" for x in von):
                neu.add(name)
                weiter = True
    return neu


def zd_name(v):
    return "moveeye_daten_%s.zip" % v.replace(".", "_")


def zd_pfad(v):
    return os.path.join(REPO, zd_name(v))


def _zd_lit(n):
    if isinstance(n, ast.Constant):
        return True
    if isinstance(n, ast.Dict):
        return all(k is not None and _zd_lit(k) for k in n.keys) and all(_zd_lit(v) for v in n.values)
    if isinstance(n, (ast.List, ast.Tuple, ast.Set)):
        return all(_zd_lit(e) for e in n.elts)
    if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.USub, ast.UAdd)) and isinstance(n.operand, ast.Constant):
        return True
    return False


def _zd_ctx(st):
    if isinstance(st, ast.Assign):
        return ast.unparse(st.targets[0])
    if isinstance(st, (ast.AugAssign, ast.AnnAssign)):
        return ast.unparse(st.target)
    if isinstance(st, ast.Expr) and isinstance(st.value, ast.Call):
        return ast.unparse(st.value.func)
    return type(st).__name__


def _zd_hx_art(nd):
    """a translation table _HX…: 4 = {English: (de, fr, it, rm)} (tuple or list), 3 = {English: (fr, it, rm)}, else 0 (stays)"""
    if not isinstance(nd, ast.Dict) or not nd.values:
        return 0
    lens = set()
    for k, v in zip(nd.keys, nd.values):
        if not (isinstance(k, ast.Constant) and isinstance(k.value, str) and isinstance(v, (ast.Tuple, ast.List))
                and all(isinstance(e, ast.Constant) and isinstance(e.value, str) for e in v.elts)):
            return 0
        lens.add((len(v.elts), type(v)))
    return 4 if lens in ({(4, ast.Tuple)}, {(4, ast.List)}) else 3 if lens in ({(3, ast.Tuple)}, {(3, ast.List)}) else 0


def _zd_statisch(nd, base, hx):
    """pure static content that the core does not need (moved out from ZD_MIN_KLEIN on): a translation table _HX…, a table
    TRX[…] / HELP_… (fr / it / rm, manual), a text <NAME>_PAGE / _HTML / _JS / _CSS (web). Never a list / dict of other
    data (labels of the AI, menu groups of the window, keys for the factory reset …): those stay from ZD_MIN on."""
    if hx:
        return True
    if base == "TRX" or base.startswith("HELP_") or base in ZD_KLEIN_NAMEN:
        return isinstance(nd, ast.Dict)
    return isinstance(nd, ast.Constant) and isinstance(nd.value, str) and bool(re.search(r"_(PAGE|HTML|JS|CSS)$", base))


def _zd_hx_fallback(seg):
    """the German part of a table {English: (de, fr, it, rm)} as source: _zd_hx({English: de, …}, list?) (012)"""
    d = ast.literal_eval("(" + seg + "\n)")
    rows = "".join("    %r: %r,\n" % (k, v[0]) for k, v in d.items())
    return "_zd_hx({\n%s}%s)" % (rows, ", True" if isinstance(next(iter(d.values())), list) else "")


def _zd_trx_fremd(ctx):
    """TRX['fr'|'it'|'rm'].update / TRX['fr'] …: a table of French / Italian / Romansh only (never German)"""
    return bool(re.match(r"""TRX\[['"](fr|it|rm)['"]\]""", ctx))


def _zd_schluessel_einfach(k):
    """a key of a table that is safe to evaluate in the program file: a text, a name, NAME.attr, NAME[text / number]"""
    if isinstance(k, ast.Constant):
        return isinstance(k.value, str)
    if isinstance(k, ast.Name):
        return True
    if isinstance(k, ast.Attribute):
        return _zd_schluessel_einfach(k.value) and not isinstance(k.value, ast.Constant)
    if isinstance(k, ast.Subscript):
        return (_zd_schluessel_einfach(k.value) and not isinstance(k.value, ast.Constant)
                and isinstance(k.slice, ast.Constant) and isinstance(k.slice.value, (str, int)))
    return False


def _zd_hx_schluessel(nd):
    """a table _HX… {key: (de, fr, it, rm)} whose keys are (partly) names - True when every key is simple (_zd_schluessel_einfach),
    at least one key is not a text and every value is a tuple (or every value a list) of four texts"""
    if not nd.values or not all(k is not None and _zd_schluessel_einfach(k) for k in nd.keys):
        return False
    if all(isinstance(k, ast.Constant) for k in nd.keys):
        return False                                       # a plain table: _zd_hx_art / _zd_hx_fallback
    arten = {type(v) for v in nd.values}
    return arten in ({ast.Tuple}, {ast.List}) and all(
        len(v.elts) == 4 and all(isinstance(x, ast.Constant) and isinstance(x.value, str) for x in v.elts) for v in nd.values)


def _zd_hxk_platzhalter(key, nd):
    """_zd_hxk(key, [(key source, German), …], list?) - keys and German stay in the file (012)"""
    rows = "".join("    (%s, %r),\n" % (ast.unparse(k), v.elts[0].value) for k, v in zip(nd.keys, nd.values))
    return "_zd_hxk(%r, [\n%s]%s)" % (key, rows, ", True" if isinstance(nd.values[0], ast.List) else "")


def _zd_anleitung_for(st):
    """a loop on the top level that only sets the pages of the manual (ZD_ANLEITUNG) again: the name it sets, else "" """
    if not isinstance(st, ast.For) or st.orelse:
        return ""
    gesetzt = set()
    for x in ast.walk(ast.Module(body=st.body, type_ignores=[])):
        if isinstance(x, (ast.Assign, ast.AugAssign, ast.AnnAssign)):
            for t in (x.targets if isinstance(x, ast.Assign) else [x.target]):
                if isinstance(t, ast.Name):
                    gesetzt.add(t.id)
                elif isinstance(t, ast.Subscript) and isinstance(t.value, ast.Name):
                    gesetzt.add(t.value.id)
                else:
                    return ""
        elif isinstance(x, (ast.Expr, ast.Delete, ast.Global, ast.Nonlocal, ast.FunctionDef, ast.ClassDef, ast.Lambda,
                            ast.Import, ast.ImportFrom, ast.Return, ast.Yield, ast.NamedExpr, ast.With, ast.Try, ast.Raise)):
            return ""                                      # anything with an effect of its own stays as it is
        elif isinstance(x, ast.Call) and not (isinstance(x.func, ast.Attribute) and x.func.attr in
                                             ("replace", "find", "rfind", "count", "index", "get", "strip", "startswith")):
            return ""
    for t in ast.walk(st.target):
        if isinstance(t, ast.Name) and t.id in ZD_ANLEITUNG:
            return ""
    return "_".join(sorted(gesetzt)) if gesetzt and gesetzt <= set(ZD_ANLEITUNG) else ""


# Hauptdatei kleiner, dritte Runde (14.11.2026): auch das Deutsch der Tabellen _HX… {Englisch: (de, fr, it, rm)} kommt in
# die ZIP. In der Hauptdatei bleiben nur die englischen Schlüssel: _zd_hx_en((Englisch, …)) (012) gibt ohne ZIP
# {Englisch: (Englisch, Englisch, Englisch, Englisch)} - jeder Schlüssel ist da, jeder Wert hat die gleiche Form (kein
# KeyError, auch nicht bei DE[k] / v[0] auf den eingetragenen Texten), die Texte erscheinen nur englisch. Mit ZIP ist alles
# wie vorher. Was ohne Zusatzdatei auf Deutsch bleiben muss (Alarm, Push, Schutz, Sicherheit, Anmelden, Speicherkarte /
# Selbstheilung, Transport, Glut, LED), steht in ZD_HX_DE_BLEIBT und behält sein Deutsch (_zd_hx wie bisher).
# ZD_HX_DE_ZIP = False: alles Deutsch bleibt wie bisher in der Hauptdatei.
ZD_HX_DE_ZIP = True
ZD_HX_DE_BLEIBT = {"_HX_ALARM", "_HX_PUSH", "_HX_NOSSID", "_HX_FP", "_HX_ROBUST", "_HX_SICHER", "_HX_KISICHER",
                   "_HX_sicher3", "_HX_USERS", "_HX_TRANSPORT", "_HX_GLUT", "_HX_LED", "_HX_CHARGELED"}


def _zd_hx_en_fallback(seg):
    """the English keys of a table {English: (de, fr, it, rm)} as source: _zd_hx_en((English, …), list?) (012)"""
    d = ast.literal_eval("(" + seg + "\n)")
    rows = "".join("    %r,\n" % k for k in d)
    return "_zd_hx_en((\n%s)%s)" % (rows, ", True" if isinstance(next(iter(d.values())), list) else "")


# Hauptdatei kleiner, vierte Runde (Besitzer 24.12.2026 18:03, Codewort): die englischen Schlüssel dieser Tabellen waren noch rund
# 180 KB der Hauptdatei - ohne ZIP trugen sie nur «Englisch = Englisch» ein, und genau das gibt tr() für einen Text, der gar nicht
# eingetragen ist. Eine Tabelle, die das Programm NUR mit hx_register(NAME) auf oberster Ebene benutzt (hx_nur_eingetragen), kommt darum
# ganz in die ZIP, der Ersatz ist {}. Jede andere (.items(), NAME[…], tuple(NAME), in einem Text genannt …) behält ihre Schlüssel.
# Folge für quelle/: ein Text aus so einer Tabelle steht ohne ZIP nicht in DE - beim Laden immer DE.get(k, k), nie DE[k]
# (hauptdatei_groesse_test.py lädt ohne ZIP und vergleicht die Texte). ZD_HX_DE_BLEIBT gilt weiter. ZD_HX_GANZ = False: wie vorher.
ZD_HX_GANZ = True
_HXN = {"namen": None}


def hx_nur_eingetragen(neu=False):
    """names of the tables _HX… that are set once on the top level and used exactly once, as «hx_register(NAME)» on the top level
    (the Prüf-Code does not count: it is in the zip itself and never runs without it)"""
    if _HXN["namen"] is not None and not neu:
        return _HXN["namen"]
    zuw, eintrag, nutz = {}, {}, {}
    pruef = pruefcode_namen(neu) if ZD_PRUEFCODE else ()
    for n in teile():
        tree = ast.parse(lesen(n), n)
        tree.body = [st for st in tree.body if not (isinstance(st, ast.FunctionDef) and st.name in pruef)]
        for st in tree.body:
            if (isinstance(st, ast.Expr) and isinstance(st.value, ast.Call) and ast.unparse(st.value.func) == "hx_register"
                    and len(st.value.args) == 1 and not st.value.keywords and isinstance(st.value.args[0], ast.Name)):
                eintrag[st.value.args[0].id] = eintrag.get(st.value.args[0].id, 0) + 1
            if isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name):
                zuw[st.targets[0].id] = zuw.get(st.targets[0].id, 0) + 1
        for x in ast.walk(tree):                           # every mention counts, also inside a text (globals()[…], …_PY)
            if isinstance(x, ast.Name):
                nutz[x.id] = nutz.get(x.id, 0) + 1
            elif isinstance(x, ast.Attribute):
                nutz[x.attr] = nutz.get(x.attr, 0) + 1
            elif isinstance(x, ast.Constant) and isinstance(x.value, str) and "_HX" in x.value:
                for w in re.findall(r"[A-Za-z_]\w+", x.value):
                    nutz[w] = nutz.get(w, 0) + 1
    _HXN["namen"] = frozenset(k for k, c in zuw.items() if k.startswith(ZD_KEEP_PREFIX) and c == 1 and eintrag.get(k) == 1 and nutz.get(k) == 2)
    return _HXN["namen"]


_ANL = {"namen": None}


def anleitung_namen(neu=False):
    """names NAME = ((old, new), …) on the top level that the program uses ONLY as «for … in NAME:» of a supplement of the
    manual (_zd_anleitung_for) - their pairs go into the zip like the manual itself"""
    if _ANL["namen"] is not None and not neu:
        return _ANL["namen"]
    zuw, nutz = {}, {}
    for n in teile():
        if n.startswith(ZD_KEEP_PARTS):
            continue
        tree = ast.parse(lesen(n), n)
        # id() only within the same tree: the trees of earlier parts are freed, Python reuses their addresses - a set across
        # all parts let a name of a later part count as «only in for … in NAME» by chance (main CI 4.4.0 red, rerun green)
        schl = set()
        for st in tree.body:
            if isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name):
                zuw[st.targets[0].id] = zuw.get(st.targets[0].id, 0) + 1
            if isinstance(st, ast.For) and isinstance(st.iter, ast.Name) and _zd_anleitung_for(st):
                schl.add(id(st.iter))
        for x in ast.walk(tree):
            if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Load):
                nutz.setdefault(x.id, []).append(id(x) in schl)
            elif isinstance(x, ast.Attribute):
                nutz.setdefault(x.attr, []).append(False)
            elif isinstance(x, ast.Constant) and isinstance(x.value, str):
                for w in re.findall(r"[A-Za-z_]\w+", x.value):
                    nutz.setdefault(w, []).append(False)
    _ANL["namen"] = frozenset(k for k, c in zuw.items() if c == 1 and nutz.get(k) and all(nutz[k]))
    return _ANL["namen"]


def _zd_fallback(nd, ctx):
    if isinstance(nd, ast.Dict):
        return "_ZDDict()"
    if isinstance(nd, ast.List):
        return "[]"
    if isinstance(nd, ast.Tuple):
        return "()"
    if isinstance(nd, ast.Set):
        return "set()"
    if isinstance(nd.value, bytes):
        return 'b""'
    if isinstance(nd.value, str) and getattr(nd, "_zd_json", False):
        return repr("[]" if nd.value.lstrip().startswith("[") else "{}")
    if isinstance(nd.value, str):
        return "ZD_PAGE" if re.search(r"_(PAGE|HTML)$", ctx) else '""'
    return repr(nd.value)


def _zd_kopf(text):
    """the head part: the module docstring keeps the entries of the newest ZD_NEU versions -> (new text, [(key, ph, seg)])"""
    tree = ast.parse(text)
    st = tree.body[0] if tree.body else None
    if not (isinstance(st, ast.Expr) and isinstance(st.value, ast.Constant) and isinstance(st.value.value, str)):
        return text, []
    nd = st.value
    lines = text.split("\n")
    a = sum(len(x) + 1 for x in lines[:nd.lineno - 1]) + len(lines[nd.lineno - 1].encode()[:nd.col_offset].decode())
    e = sum(len(x) + 1 for x in lines[:nd.end_lineno - 1]) + len(lines[nd.end_lineno - 1].encode()[:nd.end_col_offset].decode())
    seg = text[a:e]
    rx = re.compile(r"^  \* (\d+\.\d+\.\d+): ")
    vers = sorted({tuple(int(x) for x in m.group(1).split(".")) for m in map(rx.match, seg.split("\n")) if m}, reverse=True)
    keep = set(vers[:ZD_NEU])
    out, cur, gone, note = [], None, 0, False
    for ln in seg.split("\n"):
        m = rx.match(ln)
        if m:
            cur = tuple(int(x) for x in m.group(1).split(".")) in keep
        elif not ln.startswith("    ") or not ln.strip():
            cur = None
        if cur is False:
            gone += 1
            if not note:
                out.append("  (Ältere Einträge: in der Zusatzdatei moveeye_daten_X_Y_Z.zip; vollständig in quelle/000_kopf_aenderungen.py)")
                note = True
            continue
        out.append(ln)
    if not gone:
        return text, []
    ph = "\n".join(out)
    return text[:a] + ph + text[e:], [("000_kopf_aenderungen/__doc__", ph, seg)]


def auslagern(name, text):
    """one part -> (text with _zd() calls, [(key, placeholder, original source)]) - see the head of this file"""
    if name.startswith("000_"):
        return _zd_kopf(text)
    if name.startswith(ZD_KEEP_PARTS):
        return text, []
    tree = ast.parse(text, name)
    b = text.encode()
    off = [0]
    for ln in b.split(b"\n"):
        off.append(off[-1] + len(ln) + 1)
    found = []
    stop = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda, ast.ListComp, ast.DictComp, ast.SetComp,
            ast.GeneratorExp, ast.For, ast.AsyncFor, ast.While, ast.JoinedStr, ast.FormattedValue)

    def walk(nd, ctx):
        if isinstance(nd, stop):
            return
        base = re.split(r"[.\[]", ctx, maxsplit=1)[0]
        if (isinstance(nd, ast.Dict) and base.startswith(ZD_KEEP_PREFIX) and base not in ZD_KEEP_NAMES
                and _zd_hx_schluessel(nd)):                # _HX… with names as keys: keys and German stay (_zd_hxk)
            a = off[nd.lineno - 1] + nd.col_offset
            e = off[nd.end_lineno - 1] + nd.end_col_offset
            if e - a >= ZD_MIN_TR:
                found.append((a, e, nd, ctx, 5))
                return
        if isinstance(nd, ast.expr) and _zd_lit(nd) and not isinstance(nd, ast.UnaryOp):
            a = off[nd.lineno - 1] + nd.col_offset
            e = off[nd.end_lineno - 1] + nd.end_col_offset
            hx = _zd_hx_art(nd) if base.startswith(ZD_KEEP_PREFIX) else 0
            stat = _zd_statisch(nd, base, hx)
            grenze = ZD_MIN_TR if stat and (hx in (3, 4) or (base == "TRX" and _zd_trx_fremd(ctx))) else (
                ZD_MIN_KLEIN if stat else ZD_MIN)
            if e - a >= grenze and base not in ZD_KEEP_NAMES and (hx or not base.startswith(ZD_KEEP_PREFIX)):
                found.append((a, e, nd, ctx, hx))
            return
        js = isinstance(nd, ast.Call) and ast.unparse(nd.func) == "json.loads"
        for c in ast.iter_child_nodes(nd):
            if js and isinstance(c, ast.Constant) and isinstance(c.value, str):
                c._zd_json = True                          # json.loads(<text>): without the zip an empty JSON, never ""
            walk(c, ctx)

    anl = anleitung_namen()

    def body(stmts, oben=False):
        for st in stmts:
            if isinstance(st, (ast.If, ast.Try, ast.With)):
                if isinstance(st, ast.If):
                    walk(st.test, _zd_ctx(st))
                body(st.body); body(getattr(st, "orelse", []))
                for h in getattr(st, "handlers", []):
                    body(h.body)
                body(getattr(st, "finalbody", []))
            elif oben and isinstance(st, ast.For) and _zd_anleitung_for(st) and _zd_lit(st.iter):
                a = off[st.iter.lineno - 1] + st.iter.col_offset          # the pairs of a supplement of the manual
                e = off[st.iter.end_lineno - 1] + st.iter.end_col_offset
                if e - a >= ZD_MIN_KLEIN and isinstance(st.iter, (ast.Tuple, ast.List)):
                    found.append((a, e, st.iter, "anleitung_" + _zd_anleitung_for(st), 0))
            elif (oben and isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name)
                  and st.targets[0].id in anl and _zd_lit(st.value) and isinstance(st.value, (ast.Tuple, ast.List))):
                a = off[st.value.lineno - 1] + st.value.col_offset        # a named list of such pairs (_KIH_HELP …)
                e = off[st.value.end_lineno - 1] + st.value.end_col_offset
                if e - a >= ZD_MIN_KLEIN:
                    found.append((a, e, st.value, st.targets[0].id, 0))
                else:
                    walk(st, _zd_ctx(st))
            else:
                walk(st, _zd_ctx(st))
    body(tree.body, True)
    pruef = pruefcode_namen()
    for st in tree.body:                                   # Prüf-Code: the whole function «…_selftest» (see ZD_PRUEFCODE)
        if isinstance(st, ast.FunctionDef) and st.name in pruef:
            found.append((off[st.lineno - 1], off[st.end_lineno - 1] + st.end_col_offset, None, st.name, 0))
    if not found:
        return text, []
    stem = name[:-3]
    out, ents, pos, used = [], [], 0, {}
    for a, e, nd, ctx, hx in sorted(found, key=lambda x: x[0]):
        if nd is None:                                     # the stub on the line of the «def», empty lines below it
            key = "%s/%s()" % (stem, ctx)
            ph = "%s = _zd_fn(%r)" % (ctx, key) + "\n" * b[a:e].count(b"\n")
            out.append(b[pos:a]); out.append(ph.encode()); pos = e
            ents.append((key, ph, b[a:e].decode()))
            continue
        k = re.sub(r"[^A-Za-z0-9_]+", "_", ctx).strip("_") or "x"
        used[k] = used.get(k, 0) + 1
        key = "%s/%s" % (stem, k) + ("~%d" % used[k] if used[k] > 1 else "")
        if hx == 5:
            ph = _zd_hxk_platzhalter(key, nd)
        else:
            if hx == 4 and ZD_HX_DE_ZIP and re.split(r"[.\[]", ctx, maxsplit=1)[0] not in ZD_HX_DE_BLEIBT:
                fb = ("{}" if ZD_HX_GANZ and ctx in hx_nur_eingetragen() else   # only registered: the whole table into the zip
                      _zd_hx_en_fallback(b[a:e].decode()))   # German too into the zip, English keys stay
            else:
                fb = _zd_hx_fallback(b[a:e].decode()) if hx == 4 else _zd_fallback(nd, ctx)
            ph = "_zd(%r, %s)" % (key, fb)
        out.append(b[pos:a]); out.append(ph.encode()); pos = e
        ents.append((key, ph, b[a:e].decode()))
    out.append(b[pos:])
    return b"".join(out).decode(), ents


ZD_SCHLANK = True                   # 3.59.0: comments, docstrings of functions / classes, indentation as tabs (_schlank)
ZD_FOLGEZEILEN = True               # Hauptdatei kleiner: also the continuation lines with tabs (_schlank)


def _schlank(text):
    """Schlank (3.59.0): the program without comments and without the docstrings of functions and classes - every line
    stays at its place (same line numbers in tracebacks and logs), only its text gets shorter. -> (new text, [[line,
    original line], …]); the original lines go into the zip ("zeilen"), zd_source() (012) puts them back. Kept: the first
    line (#!), the module docstring (list of changes), every string literal that is not a docstring."""
    import io
    import tokenize
    lines = text.split("\n")
    new = list(lines)

    def put(row, a, e, rep):                               # row 1-based; a / e = character columns on that row
        ln = new[row - 1]
        new[row - 1] = ln[:a] + rep + ln[e:]

    tree = ast.parse(text)
    docs = []
    for nd in ast.walk(tree):
        if isinstance(nd, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and nd.body:
            st = nd.body[0]
            if isinstance(st, ast.Expr) and isinstance(st.value, ast.Constant) and isinstance(st.value.value, str):
                docs.append(st.value)
    for c in sorted(docs, key=lambda c: (c.lineno, c.col_offset), reverse=True):
        a = len(lines[c.lineno - 1].encode()[:c.col_offset].decode())          # ast: byte offsets -> characters
        e = len(lines[c.end_lineno - 1].encode()[:c.end_col_offset].decode())
        if c.lineno == c.end_lineno:
            put(c.lineno, a, e, '""')
        else:                                              # «"""» … «"""»: the empty lines keep the line numbers
            put(c.end_lineno, 0, e, '"""')
            for r in range(c.lineno + 1, c.end_lineno):
                new[r - 1] = ""
            put(c.lineno, a, len(new[c.lineno - 1]), '"""')
    mid = "\n".join(new)
    # indentation: a level of four more spaces becomes one tab, any other step stays spaces (the new indentation of a
    # level always starts with the one of its parent - Python sees the same blocks with tabs of any width)
    cm, starts, stack, prev_end, at_start = {}, [], [("", "")], 0, True
    im_text, fs_tief, fs_start = set(), 0, 0               # rows that begin inside a string of several lines: never touched
    t_fs_a, t_fs_e = getattr(tokenize, "FSTRING_START", -1), getattr(tokenize, "FSTRING_END", -1)
    for tok in tokenize.generate_tokens(io.StringIO(mid).readline):
        tt = tok.type
        if tt == tokenize.STRING:
            im_text.update(range(tok.start[0] + 1, tok.end[0] + 1))
        elif tt == t_fs_a:                                 # Python 3.12+: an f-string comes in pieces - the same rows as before
            fs_tief += 1
            if fs_tief == 1:
                fs_start = tok.start[0]
        elif tt == t_fs_e:
            fs_tief -= 1
            if fs_tief == 0:
                im_text.update(range(fs_start + 1, tok.end[0] + 1))
        if tt == tokenize.COMMENT:
            if not (tok.start[0] == 1 and tok.string.startswith("#!")):
                cm[tok.start[0]] = tok.start[1]
            continue
        if tt == tokenize.INDENT:
            old, neu = stack[-1]
            d = tok.string[len(old):]
            if not tok.string.startswith(old) or d.strip(" "):
                raise SystemExit("Schlank: Einrückung mit Tabs in quelle/ (Zeile %d) – nur Leerzeichen verwenden" % tok.start[0])
            stack.append((tok.string, neu + ("\t" if d == "    " else d)))
            continue
        if tt == tokenize.DEDENT:
            stack.pop()
            continue
        if tt in (tokenize.NL, tokenize.NEWLINE, tokenize.ENDMARKER):
            at_start = at_start or tt == tokenize.NEWLINE
            prev_end = tok.end[0]
            continue
        if at_start:                                       # the first token of a logical line
            if len(stack) > 1 and prev_end < tok.start[0]:
                starts.append((tok.start[0], tok.start[1]) + stack[-1])
            at_start = False
        prev_end = tok.end[0]
    for row, col in cm.items():
        new[row - 1] = new[row - 1][:col].rstrip()
    kopf = set()
    for row, col, old, neu in starts:
        ln = new[row - 1]
        kopf.add(row)
        if ln[:col] == old:
            new[row - 1] = neu + ln[col:]
    if ZD_FOLGEZEILEN:
        # Hauptdatei kleiner (Nov. 2026): continuation lines (inside brackets, aligned with spaces) - every four leading
        # spaces become one tab, the rest stays. Python ignores the indentation of such a line; zd_source() (012) turns
        # leading tabs back into four spaces each, so these lines need no entry in "zeilen". Lines that begin inside a
        # string of several lines are content and stay as they are.
        for i, ln in enumerate(new):
            if (i + 1) in im_text or (i + 1) in kopf or not ln.startswith("    "):
                continue
            n = len(ln) - len(ln.lstrip(" "))
            if n < len(ln):
                new[i] = "\t" * (n // 4) + ln[n - n % 4:]
    out = "\n".join(new)
    luecken = {}
    if ZD_LEERZEICHEN:
        out, luecken = _ohne_leerzeichen(out)
        new = out.split("\n")
    if len(new) != len(lines):
        raise SystemExit("Schlank: Zeilenzahl geändert – Fehler in bauen.py")
    compile(out, "schlank", "exec")                        # TabError / SyntaxError: stop here, never write such a file
    zeilen, kurz = [], []
    for i, (a, b) in enumerate(zip(lines, new)):
        lu = luecken.get(i + 1)
        if lu and _zd_tabs_aus(_zd_luecken_zu(b, _zd_luecken_lesen(_zd_luecken_text(i + 1, lu))[1])) == a:
            kurz.append(_zd_luecken_text(i + 1, lu))       # only spaces were taken out: their places are enough
        elif _zd_tabs_aus(b) != a:
            zeilen.append([i + 1, a])
    return out, zeilen + ([["luecken", kurz]] if kurz else [])


# Hauptdatei kleiner, dritte Runde (14.11.2026): Leerzeichen zwischen zwei Zeichen des Programms, die Python nicht braucht
# («a = f(x, y)» -> «a=f(x,y)»), fallen weg - nur in eingerückten Anweisungen (in Funktionen / Klassen / Blöcken) und
# ihren Folgezeilen. Anweisungen auf oberster Ebene bleiben Zeichen für Zeichen (APP_VERSION = …, ZD_FILE = … /
# ZD_SHA256 = …, SIM3D… = {…}: Updates, Werkzeuge und ältere Geräte lesen sie als Text). Nie angefasst: Texte (auch
# f-Texte samt ihren {…}), der Anfang einer Zeile, ein Leerzeichen, das zwei Wörter / Zahlen trennt. Die Zeilen bleiben
# an ihrem Platz; die Originalzeilen stehen in der ZIP («zeilen», zd_source() setzt sie zurück). Der Bau bricht ab, wenn
# der Syntaxbaum danach nicht genau derselbe ist. Folge für den Prüf-Code: wer den Quelltext des laufenden Programms
# sucht (inspect.getsource, open(__file__)), sucht ohne Leerzeichen oder nimmt zd_source(). ZD_LEERZEICHEN = False: aus.
ZD_LEERZEICHEN = True


def _ohne_leerzeichen(text):
    import io
    import tokenize
    lines = text.split("\n")

    def wort(ch):
        return ch.isalnum() or ch == "_" or ord(ch) > 127
    t_fs_a, t_fs_e = getattr(tokenize, "FSTRING_START", -1), getattr(tokenize, "FSTRING_END", -1)
    t_ts_a, t_ts_e = getattr(tokenize, "TSTRING_START", -1), getattr(tokenize, "TSTRING_END", -1)
    leer = (tokenize.NL, tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT, tokenize.ENDMARKER, tokenize.COMMENT)
    cuts, tief, oben, erstes, prev = {}, 0, True, True, None
    for tok in tokenize.generate_tokens(io.StringIO(text).readline):
        tt = tok.type
        if tt in (t_fs_a, t_ts_a):                         # Python 3.12+: an f-string comes in pieces - one block here
            if tief == 0:
                anfang = tok
            tief += 1
            continue
        if tt in (t_fs_e, t_ts_e):
            tief -= 1
            if tief:
                continue
            tok = tokenize.TokenInfo(tokenize.STRING, "", anfang.start, tok.end, "")
            tt = tokenize.STRING
        elif tief:
            continue
        if tt == tokenize.NEWLINE:
            erstes, prev = True, None
            continue
        if tt in leer:
            continue
        if erstes:                                         # the first token of a statement: on the top level?
            oben, erstes = tok.start[1] == 0, False
        if prev is not None and not oben and prev.end[0] == tok.start[0] and tok.start[1] > prev.end[1]:
            row = tok.start[0]
            ln = lines[row - 1]
            a, e = prev.end[1], tok.start[1]
            if ln[a:e].strip(" ") == "":
                links, rechts = ln[a - 1], ln[e]
                noetig = (wort(links) and (wort(rechts) or rechts in "\"'")) or (
                    prev.type == tokenize.NUMBER and rechts == ".") or (links == "." and tt == tokenize.NUMBER)
                if not noetig:
                    cuts.setdefault(row, []).append((a, e))
                elif e - a > 1:
                    cuts.setdefault(row, []).append((a + 1, e))
        prev = tok
    luecken = {}
    for row, cs in cuts.items():
        ln, lu, weg = lines[row - 1], [], 0
        for a, e in sorted(cs):
            lu += [a - weg, e - a]                         # place in the new line, number of spaces
            weg += e - a
        for a, e in sorted(cs, reverse=True):
            ln = ln[:a] + ln[e:]
        lines[row - 1] = ln
        luecken[row] = lu
    out = "\n".join(lines)
    if ast.dump(ast.parse(out)) != ast.dump(ast.parse(text)):
        raise SystemExit("Schlank: ohne Leerzeichen ist der Syntaxbaum anders – Fehler in bauen.py (ZD_LEERZEICHEN = False)")
    return out, luecken


def _zd_luecken_text(row, lu):
    """one row of "luecken" in the zip: «row d,d,d.n» - d = place minus the place before (in the line without the spaces),
    .n = number of spaces when more than one"""
    out, vor = [], 0
    for k in range(0, len(lu), 2):
        out.append("%d" % (lu[k] - vor) + ("" if lu[k + 1] == 1 else ".%d" % lu[k + 1]))
        vor = lu[k]
    return "%d %s" % (row, ",".join(out))


def _zd_luecken_lesen(t):
    """«row d,d,d.n» -> (row, [place, number, …]) (the same as zd_source() in 012)"""
    row, rest = t.split(" ", 1)
    lu, vor = [], 0
    for x in rest.split(","):
        d, _p, n = x.partition(".")
        vor += int(d)
        lu += [vor, int(n) if n else 1]
    return int(row), lu


def _zd_luecken_zu(line, lu):
    """the spaces back into a line: lu = [place, number, place, number, …] in the line without them (the same as zd_source() in 012)"""
    for k in range(len(lu) - 2, -1, -2):
        line = line[:lu[k]] + " " * lu[k + 1] + line[lu[k]:]
    return line


def _zd_tabs_aus(line):
    """the leading tabs of a line back to four spaces each (the same as zd_source() in 012)"""
    n = len(line) - len(line.lstrip("\t"))
    return "    " * n + line[n:] if n else line


def zusammensetzen_klein(zd_sha=None):
    """(program text, entries of the data zip, version, original lines). zd_sha: the checksum written into the program
    (None = of the zip that these entries give, see zd_bytes)"""
    teile_ = teile()
    v = version()
    pruefcode_namen(neu=True)
    texts, ents = [], []
    for n in teile_:
        t, e = auslagern(n, lesen(n))
        texts.append(t); ents += e
    if not ents:
        return "".join(texts), ents, v, []
    for i, n in enumerate(teile_):
        if n.startswith("012_"):
            texts[i] = texts[i].replace('ZD_FILE = ""', 'ZD_FILE = "%s"' % zd_name(v), 1)
    text, zeilen = _schlank("".join(texts)) if ZD_SCHLANK else ("".join(texts), [])
    if zd_sha is None:
        zd_sha = hashlib.sha256(zd_bytes(v, ents, zeilen)).hexdigest()
    text, n = re.subn(r'^ZD_SHA256 = ""$', 'ZD_SHA256 = "%s"' % zd_sha, text, count=1, flags=re.M)
    if not n:
        raise SystemExit("Teil 012: Zeile «ZD_SHA256 = \"\"» fehlt")
    return text, ents, v, zeilen


def zd_json(v, ents, zeilen=()):
    d = {"app": "MoveEye", "version": v, "file": os.path.basename(dateiname(v)), "entries": [list(x) for x in ents]}
    zeilen = list(zeilen)
    luecken = zeilen.pop()[1] if zeilen and zeilen[-1][0] == "luecken" else []
    if zeilen:
        d["zeilen"] = [list(x) for x in zeilen]            # 3.59.0: original lines (comments, docstrings) for zd_source()
    if luecken:
        d["luecken"] = luecken                             # ZD_LEERZEICHEN: «row d,d,d.n» - the spaces taken out (012)
    return json.dumps(d, ensure_ascii=False, indent=0)


def zd_bytes(v, ents, zeilen=()):
    import io
    import zipfile
    bio = io.BytesIO()
    with zipfile.ZipFile(bio, "w") as z:
        zi = zipfile.ZipInfo("daten.json", ZD_DATE)
        zi.compress_type = zipfile.ZIP_DEFLATED if ZD_GEPACKT else zipfile.ZIP_STORED
        zi.external_attr = 0o644 << 16
        if ZD_GEPACKT:
            z.writestr(zi, zd_json(v, ents, zeilen).encode("utf-8"), compresslevel=9)
        else:
            z.writestr(zi, zd_json(v, ents, zeilen).encode("utf-8"))
    out = bio.getvalue()
    if len(out) > ZD_GRENZE:
        raise SystemExit("Zusatzdatei zu gross: %d Bytes (Grenze %d, die Geräte nehmen höchstens 64 MiB)" % (len(out), ZD_GRENZE))
    return out


def zd_inhalt(path):
    """daten.json of an existing zip (None if missing / unreadable)"""
    import zipfile
    try:
        with zipfile.ZipFile(path) as z:
            return z.read("daten.json").decode("utf-8")
    except (OSError, KeyError, zipfile.BadZipFile):
        return None


def groessen(n=15):
    """--groessen: what needs the most room - parts and the biggest literals"""
    roh = zusammensetzen()
    print("Ohne Auslagern: %d Bytes (%.2f MiB)" % (len(roh.encode()), len(roh.encode()) / 1048576))
    print("\nGrösste Teile:")
    for sz, nm in sorted(((len(lesen(x).encode()), x) for x in teile()), reverse=True)[:n]:
        print("  %8d  %s" % (sz, nm))
    rows = []
    for nm in teile():
        _t, es = auslagern(nm, lesen(nm))
        rows += [(len(seg.encode()), k) for k, _p, seg in es]
    print("\nGrösste ausgelagerte Literale:")
    for sz, k in sorted(rows, reverse=True)[:n]:
        print("  %8d  %s" % (sz, k))
    text, ents, v, zeilen = zusammensetzen_klein()
    print("\nGrösste Teile in der Hauptdatei (nach Auslagern und Schlank):")
    rows, pos = [], 0
    lines = text.split("\n")
    for nm in teile():                                     # every part starts on a new line: count its lines in the file
        t, _e = auslagern(nm, lesen(nm))
        k = t.count("\n")
        rows.append((len("\n".join(lines[pos:pos + k]).encode()) + 1, nm)); pos += k
    for sz, nm in sorted(rows, reverse=True)[:n]:
        print("  %8d  %s" % (sz, nm))
    print("\nAusgelagert: %d Literale, %d Bytes · %d Zeilen ohne Kommentare / Docstrings · Hauptdatei %d Bytes (%.2f MiB) · ZIP %d Bytes"
          % (len(ents), sum(len(x[2].encode()) for x in ents), len(zeilen), len(text.encode()), len(text.encode()) / 1048576,
             len(zd_bytes(v, ents, zeilen))))
    print()
    groessen_bericht(text)
    print("\nGrösste Literale, die in der Hauptdatei bleiben (mit Grund):")
    for sz, part, ctx, why in bleibt_literale(max(n, 40)):
        print("  %8d  %s/%s – %s" % (sz, part[:-3], ctx[:40], why))
    groesse_pruefen(text)
    return 0


def version(text=None):
    m = re.search(r'^APP_VERSION = "([0-9.]+)"', text or lesen("010_grundlagen.py"), re.M)
    if not m:
        sys.exit("APP_VERSION nicht gefunden")
    return m.group(1)


def dateiname(v):
    return os.path.join(REPO, "webcam_bewegung_%s.py" % v.replace(".", "_"))


def naechste(alt, stufe="fehler"):
    """die nächste Nummer nach den Regeln des Besitzers (31.10.2026): fehler = X.Y.Z+1, funktion = X.Y+1.0, gross = X+1.0.0"""
    a = [int(x) for x in alt.split(".")]
    if stufe == "gross":
        return "%d.0.0" % (a[0] + 1)
    if stufe == "funktion":
        return "%d.%d.0" % (a[0], a[1] + 1)
    return "%d.%d.%d" % (a[0], a[1], a[2] + 1)


def neue_version(text_aenderung, ziel="", stufe="fehler"):
    alt = version()
    neu = ziel or naechste(alt, stufe)
    if not re.match(r"^\d{1,3}\.\d{1,3}\.\d{1,3}$", neu):              # VER_RE / VFILE_RE of the update (380): else no device finds it
        sys.exit("Nummer %s passt nicht zum Schema X.Y.Z (je 1-3 Ziffern)" % neu)
    for name in teile():                                       # the number at every place (title, build, help, file name)
        t = lesen(name)
        # Versionierung 3.0.0: only these exact places - with short numbers (3.1.0) a plain «3_1_0» / «MoveEye 3.1.0» could
        # also be a word or a note about an older version («ab MoveEye 3.1.0») and must stay
        t2 = (t.replace("webcam_bewegung_" + alt.replace(".", "_") + ".py", "webcam_bewegung_" + neu.replace(".", "_") + ".py")
              .replace('APP_VERSION = "%s"' % alt, 'APP_VERSION = "%s"' % neu)
              .replace('root.title("MoveEye %s")' % alt, 'root.title("MoveEye %s")' % neu).replace('root.title("Motion Watch %s")' % alt, 'root.title("Motion Watch %s")' % neu)
              .replace("{tr('Build')} %s ·" % alt, "{tr('Build')} %s ·" % neu))
        if name.startswith("300_"):                            # the 3D simulator that belongs to this version
            try:
                d = json.load(open(os.path.join(REPO, "simulator3d", "version.json")))
                sv = d.get("ver") or d["version"]               # Versionierung 3.0.0: «ver» = X.Y.Z, «version» = for old simulators
                t2 = re.sub(r'SIM3D = \{"version": "(?:3D-)?[0-9.]+".*?"\}', lambda m: 'SIM3D = {"version": "%s", "file": "simulator3d/MotionWatch3D_Simulator.zip", "size": %d,\n         "sha256": "%s"}' % (sv, d["size"], d["sha256"]), t2, count=1, flags=re.S)
                lx = d.get("linux")                              # the Linux package (versionen.py --linux-json) - same way
                if isinstance(lx, dict) and lx.get("sha256"):
                    t2 = re.sub(r'(SIM3D_LINUX = \{"version": )"[0-9.]+"(, "file": "[^"]+", "size": )\d+(,\s*"sha256": )"[0-9a-f]+"',
                                lambda m: '%s"%s"%s%d%s"%s"' % (m.group(1), lx.get("ver") or sv, m.group(2), lx["size"], m.group(3), lx["sha256"]),
                                t2, count=1)
            except (OSError, ValueError, KeyError):
                pass
        t2 = re.sub(r"^INFO_PARTS = \d+", "INFO_PARTS = %d" % len(teile()), t2, count=1, flags=re.M)   # «About MoveEye» (584)
        if name.startswith("000_"):                            # the line in the list of changes (above the newest one)
            words, lines, cur = text_aenderung.split(), [], "  * %s:" % neu
            for w in words:
                if len(cur) + 1 + len(w) > 128:
                    lines.append(cur)
                    cur = "    " + w
                else:
                    cur += " " + w
            lines.append(cur)
            i = t2.find("\n  * %s:" % alt)
            if i < 0:
                sys.exit("Änderungsliste: Zeile der Version %s nicht gefunden" % alt)
            t2 = t2[:i + 1] + "\n".join(lines) + "\n" + t2[i + 1:]
        if t2 != t:
            schreiben(name, t2)
    return alt, neu


def git(*a):
    return subprocess.run(["git"] + list(a), cwd=REPO, capture_output=True, text=True)


# Code-Prüfung K9: Geräte bis 2.98.x nehmen nur Programmdateien bis 8 MiB an (UPD_MAX_BYTES damals, Teil 390) und holen die
# NEUESTE Version aus versions.json - darum muss jede angebotene Version darunter bleiben, solange es solche Geräte gibt.
# Schlank (3.59.0): die Hauptdatei bleibt klein (Platz für neue Pakete, schnelleres Update): Warnung ab 4 MiB, Abbruch ab
# 5 MiB - dann mehr in die Zusatzdatei (ZD_MIN_KLEIN / _zd_statisch, ZD_KEEP_NAMES). Die 8 MiB der alten Geräte bleiben die
# äussere Grenze (versionen.py MAX_ALT).
GROESSE_MAX = 5 * 1024 * 1024                 # darüber: Abbruch (die Datei wird nicht geschrieben)
GROESSE_WARN = 4 * 1024 * 1024                # darüber: Warnung


# Hauptdatei kleiner (Nov. 2026): die Hauptdatei war bis 2.6 KB an die Warnung herangewachsen, ohne dass es jemand merkte.
# Darum (1) bei jedem Bau ein kurzer Grössen-Bericht (groessen_bericht) und (2) ein Test in der CI-Gruppe «basis»
# (werkzeuge/hauptdatei_groesse_test.py), der rot wird, wenn weniger als GROESSE_LUFT bis zur Warnung bleiben.
GROESSE_LUFT = 150 * 1024                     # so viel Platz bis zur Warnung muss bleiben (Test «Hauptdatei-Grösse»)


def bleibt_literale(n=5):
    """the biggest literals that stay in the program file after moving out: [(bytes, part, name, reason)], biggest first"""
    stop = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)
    rows = []
    for name in teile():
        if name.startswith("000_"):
            continue                                       # the list of changes (newest ZD_NEU versions stay on purpose)
        t, _e = auslagern(name, lesen(name))
        b = t.encode()
        off = [0]
        for ln in b.split(b"\n"):
            off.append(off[-1] + len(ln) + 1)

        def walk(nd, ctx, wo):
            if isinstance(nd, ast.expr) and _zd_lit(nd) and not isinstance(nd, ast.UnaryOp):
                sz = off[nd.end_lineno - 1] + nd.end_col_offset - off[nd.lineno - 1] - nd.col_offset
                if sz >= ZD_MIN_KLEIN:
                    base = re.split(r"[.\[]", ctx, maxsplit=1)[0]
                    if name.startswith(ZD_KEEP_PARTS):
                        why = "Teil bleibt immer (ZD_KEEP_PARTS)"
                    elif wo == "_zd_hx":
                        why = "Deutsch der Tabelle (Start ohne ZIP)"
                    elif wo:
                        why = "in %s (nur Literale auf oberster Ebene werden ausgelagert)" % wo
                    elif base in ZD_KEEP_NAMES:
                        why = "festgehalten (ZD_KEEP_NAMES)"
                    elif base.startswith(ZD_KEEP_PREFIX):
                        why = "Tabelle _HX… in anderer Form"
                    else:
                        why = "kleiner als %d Bytes" % (ZD_MIN_KLEIN if _zd_statisch(nd, base, 0) else ZD_MIN)
                    rows.append((sz, name, ctx, why))
                return
            if isinstance(nd, ast.Call) and isinstance(nd.func, ast.Name) and nd.func.id in ("_zd_hx", "_zd_hxk", "_zd_hx_en") and not wo:
                wo = "_zd_hx"
            elif isinstance(nd, stop) and not wo:
                wo = "Funktion / Klasse %s" % getattr(nd, "name", "")
            elif isinstance(nd, (ast.For, ast.While, ast.ListComp, ast.DictComp, ast.SetComp, ast.GeneratorExp, ast.JoinedStr)) and not wo:
                wo = "Schleife / f-Text"
            for c in ast.iter_child_nodes(nd):
                walk(c, ctx, wo)

        def body(stmts):
            for st in stmts:
                if isinstance(st, (ast.If, ast.Try, ast.With)):
                    body(st.body); body(getattr(st, "orelse", [])); body(getattr(st, "finalbody", []))
                    for h in getattr(st, "handlers", []):
                        body(h.body)
                else:
                    walk(st, _zd_ctx(st) if not hasattr(st, "name") else st.name, "")
        body(ast.parse(t, name).body)
    return sorted(rows, reverse=True)[:n]


def groessen_bericht(text, mit_literalen=True):
    """a short report on every build: size of the program file, room up to the warning, the biggest literals that stay"""
    n = len(text.encode("utf-8"))
    luft = GROESSE_WARN - n
    print("Grösse: Hauptdatei %d Bytes (%.2f MiB) · Luft bis zur Warnung (4 MiB): %d KiB%s"
          % (n, n / 1048576.0, luft // 1024, "" if luft >= GROESSE_LUFT else
             " – WENIGER ALS %d KiB: grosse Daten als Literal auf oberster Ebene schreiben (dann lagert bauen.py sie aus), "
             "siehe docs/regeln/Versionierung.md «Zusatzdatei» und «bauen.py --groessen»" % (GROESSE_LUFT // 1024)))
    if mit_literalen:
        print("        Grösste Literale, die in der Hauptdatei bleiben:")
        for sz, part, ctx, why in bleibt_literale(5):
            print("        %7d  %s/%s – %s" % (sz, part[:-3], ctx[:40], why))
    return luft


def groesse_pruefen(text):
    """False = zu gross (Meldung ausgegeben); Warnung ab GROESSE_WARN"""
    n = len(text.encode("utf-8"))
    mib = n / 1048576.0
    if n > GROESSE_MAX:
        print("ZU GROSS: Hauptdatei %.2f MiB (%d Bytes) – höchstens 5 MiB. Mehr in die Zusatzdatei auslagern (bauen.py "
              "ZD_MIN_KLEIN / _zd_statisch) oder Teile verkleinern; «bauen.py --groessen» zeigt, was Platz braucht." % (mib, n))
        return False
    if n > GROESSE_WARN:
        print("WARNUNG: Hauptdatei %.2f MiB (%d Bytes) – noch %d KiB bis zur 5-MiB-Grenze («bauen.py --groessen»)"
              % (mib, n, (GROESSE_MAX - n) // 1024))
    return True


def landkarte(nur_pruefen=False):
    """LANDKARTE.md + quelle/THEMEN.md (werkzeuge/landkarte.py): bei jedem Bau neu; --pruefen: der Teil quelle/ muss stimmen und
    THEMEN.md jeden Teil nennen (Angaben aus werkzeuge/ nur Hinweis, fehlende Kopf-Pflichtfelder nur WARNUNG)"""
    if not os.path.isfile(os.path.join(HIER, "landkarte.py")):     # a stripped copy of the tools (tests with a throwaway repository)
        print("Landkarte: werkzeuge/landkarte.py fehlt – übersprungen")
        return True
    sys.path.insert(0, HIER)
    import landkarte as _lk
    ok_, msg = _lk.schreiben(nur_pruefen=nur_pruefen)
    print(msg)
    return ok_


def veroeffentlichte_veraendert():
    """files of versions.json (program file + data zip) that exist here but no longer match their signed sha256
    (owner 07.12.2026: a merged helper branch had rebuilt the published 4.44.2 / 4.45.0 three times – a new version
    is only started from the published state)"""
    out = []
    try:
        d = json.load(open(os.path.join(REPO, "versions.json"), encoding="utf-8"))
    except Exception:
        return out
    for e in d.get("versions", []):
        for ent in (e, e.get("data") or {}):
            fn, sha = ent.get("file"), ent.get("sha256")
            p = os.path.join(REPO, fn or "")
            if fn and sha and os.path.isfile(p) and hashlib.sha256(open(p, "rb").read()).hexdigest() != sha:
                out.append(fn)
    return out


def veroeffentlicht_shas():
    """{file name: signed sha256} of every file in versions.json (program files and data zips) - published, never rebuilt"""
    out = {}
    try:
        d = json.load(open(os.path.join(REPO, "versions.json"), encoding="utf-8"))
    except Exception:
        return out
    for e in d.get("versions", []) if isinstance(d, dict) else []:
        for ent in (e, (e.get("data") or {}) if isinstance(e, dict) else {}):
            if isinstance(ent, dict) and ent.get("file") and ent.get("sha256"):
                out[os.path.basename(str(ent["file"]))] = str(ent["sha256"])
    return out


AUSNAHME = "MW_BAU_VEROEFFENTLICHT"


def ausnahme():
    """the deliberate exception (owner: emergencies only) - loud, never silent"""
    if os.environ.get(AUSNAHME) == "1":
        print("WARNUNG: %s=1 – der Schutz für veröffentlichte Dateien ist für diesen Lauf AUS" % AUSNAHME)
        return True
    return False


def schutz_veraendert(wozu):
    """abort (False) when a published file already differs from versions.json (P2, Übergaben Nr 2/6)"""
    falsch = veroeffentlichte_veraendert()
    if not falsch or ausnahme():
        return True
    print("ABBRUCH (%s): schon signiert veröffentlichte Dateien sind verändert (passen nicht mehr zu versions.json):" % wozu)
    for x in falsch:
        print("  " + x)
    print("  Meist hat ein Helfer-Zweig die damals aktuelle Version neu gebaut. Zurückholen und neu starten:\n"
          "  git checkout origin/main -- " + " ".join(falsch) + "\n  (nur für Notfälle: %s=1)" % AUSNAHME)
    return False


def schutz_neu(neu):
    """neu = {path: bytes to write}: abort (False) when one of them is a published file and would get other content"""
    pub = veroeffentlicht_shas()
    falsch = [os.path.basename(pf) for pf, data in neu.items()
              if os.path.basename(pf) in pub and hashlib.sha256(data).hexdigest() != pub[os.path.basename(pf)]]
    if not falsch or ausnahme():
        return True
    print("ABBRUCH: %s ist schon signiert veröffentlicht (versions.json) – ein Bau aus quelle/ würde den Inhalt ändern:" % " + ".join(falsch))
    print("  Geräte hätten sonst unter derselben Nummer verschiedene Programme. Änderungen in quelle/ brauchen eine NEUE\n"
          "  Nummer: python3 werkzeuge/bauen.py --neue-version \"Was neu ist\" (Integrator). Nichts geschrieben.\n"
          "  (nur für Notfälle: %s=1)" % AUSNAHME)
    return False


def signier_pruefung(app_v):
    """before «--make-manifest» (Teil 390 signs EVERY webcam_bewegung_X_Y_Z.py of the folder): only numbers that already stand
    in versions.json - with exactly their signed content - or the APP_VERSION from quelle/; file name and APP_VERSION in the
    file agree (Übergaben P2, Nr 3 / 7 / 20). -> list of problems (empty = ok)"""
    pub = {}
    try:
        for e in json.load(open(os.path.join(REPO, "versions.json"), encoding="utf-8")).get("versions", []):
            if isinstance(e, dict):
                pub[str(e.get("version"))] = e
    except Exception:
        pass
    fehler, geaendert = [], []
    for n in sorted(os.listdir(REPO)):
        m = re.match(r"^webcam_bewegung_(\d{1,3})_(\d{1,3})_(\d{1,3})\.py$", n)
        if not m:
            continue
        p = os.path.join(REPO, n)
        nv = ".".join(m.groups())                          # as local_versions (380) names it
        with open(p, encoding="utf-8", errors="replace") as fh:
            mv = re.search(r'^APP_VERSION = "(\d+\.\d+\.\d+)"', fh.read(400000), re.M)
        if mv and mv.group(1) != nv:
            fehler.append("%s: im Namen %s, in der Datei APP_VERSION %s (Name und Nummer müssen gleich sein)" % (n, nv, mv.group(1)))
            continue
        if nv in pub:
            e = pub[nv]
            if os.path.basename(str(e.get("file"))) != n:
                fehler.append("%s: versions.json nennt für %s die Datei %s" % (n, nv, e.get("file")))
            elif hashlib.sha256(open(p, "rb").read()).hexdigest() != str(e.get("sha256")):
                geaendert.append("%s: veröffentlicht mit anderer Prüfsumme – würde mit neuem Inhalt NEU signiert" % n)
            zd = e.get("data") if isinstance(e.get("data"), dict) else {}
            zp = os.path.join(REPO, os.path.basename(str(zd.get("file") or "")))
            if zd.get("sha256") and os.path.isfile(zp) and hashlib.sha256(open(zp, "rb").read()).hexdigest() != str(zd["sha256"]):
                geaendert.append("%s: veröffentlicht mit anderer Prüfsumme – würde mit neuem Inhalt NEU signiert" % zd.get("file"))
        elif nv != app_v:
            fehler.append("%s: fremde Nummer – weder in versions.json noch APP_VERSION %s aus quelle/ (aus einem anderen Zweig?)"
                          % (n, app_v))
    if geaendert and not ausnahme():
        fehler += geaendert
    return fehler


def signier_ausgabe(text):
    """the last line, before it every «Note: …» / «WARNUNG: …» of the signing (e. g. an entry that was left out - 5.26.0 and 5.27.0
    lost «sim.pi» without a word, because only the last line was shown)"""
    z = text.strip().splitlines()
    for x in z[:-1]:
        if x.startswith(("Note:", "WARNUNG:")):
            print("  ⚠ " + x)
    print(z[-1] if z else "")


def signier_abbruch(app_v):
    """True (= abort) when the folder holds something make_manifest must not sign; prints why"""
    fehler = signier_pruefung(app_v)
    if fehler:
        print("ABBRUCH vor dem Signieren (nichts signiert, versions.json unverändert):")
        for x in fehler:
            print("  " + x)
        print("  Veröffentlichte Dateien: git checkout origin/main -- <datei>; fremde Dateien aus dem Ordner nehmen.")
    return bool(fehler)


def main():
    ap = argparse.ArgumentParser(description="Motion Watch aus quelle/ zusammensetzen")
    ap.add_argument("--pruefen", action="store_true", help="nur prüfen, ob die Datei im Repository zu quelle/ passt")
    ap.add_argument("--neue-version", metavar="TEXT", default=None, help="nächste Version mit dieser Zeile in der Änderungsliste")
    ap.add_argument("--version", default="", help="mit --neue-version: diese Nummer statt X.Y.Z+1")
    ap.add_argument("--stufe", choices=("fehler", "funktion", "gross"), default=None,
                    help="mit --neue-version: fehler = X.Y.Z+1, funktion = X.Y+1.0, gross = X+1.0.0 (ab 12.12.2026 Pflicht ohne --version)")
    ap.add_argument("--groessen", action="store_true", help="was braucht am meisten Platz?")
    ap.add_argument("--signieren", metavar="SCHLUESSEL", default="", help="versions.json schreiben und signieren, Selbsttest")
    ap.add_argument("--nur-signieren", metavar="SCHLUESSEL", default="",
                    help="Drei Spuren: nicht bauen, nur versions.json (mit «sim») mit der vorhandenen Datei signieren, Selbsttest")
    a = ap.parse_args()
    if a.nur_signieren:
        if not schutz_veraendert("--nur-signieren"):
            return 1
        f = dateiname(version())
        if not os.path.isfile(f):
            print("FEHLT: %s – zuerst die MoveEye-Spur veröffentlichen" % os.path.basename(f))
            return 1
        sha = hashlib.sha256(open(zd_pfad(version()), "rb").read()).hexdigest() if os.path.isfile(zd_pfad(version())) else ""
        if open(f, encoding="utf-8", newline="").read() != zusammensetzen_klein(sha)[0]:
            print("Hinweis: quelle/ ist weiter als %s (unveröffentlichte MoveEye-Änderungen) – signiert wird die Datei, wie sie ist"
                  % os.path.basename(f))
        if signier_abbruch(version()):
            return 1
        for cmd in ([sys.executable, f, "--make-manifest", ".", "--sign-key", a.nur_signieren], [sys.executable, f, "--self-test", "."]):
            r = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True)
            signier_ausgabe(r.stdout + r.stderr)
            if r.returncode != 0:
                return 1
        return 0
    if a.groessen:
        return groessen()
    if a.pruefen:
        if (not doppelte_melden() or not ui_gemeinsam_einbetten(nur_pruefen=True) or not fehler_katalog_einbetten(nur_pruefen=True)
                or not fap_einbetten(nur_pruefen=True) or not unterlagen_einbetten(nur_pruefen=True)):
            return 1
        v = version()
        f, zf = dateiname(v), zd_pfad(v)
        if not os.path.isfile(f):
            print("FEHLT: %s – zuerst bauen" % os.path.basename(f))
            return 1
        falsch = veroeffentlichte_veraendert()             # P2 / Nr 6: red on every branch, not only on main
        if falsch:
            print("UNTERSCHIED: veröffentlichte Datei(en) passen nicht mehr zu versions.json (neu gebaut?): %s\n"
                  "  zurückholen: git checkout origin/main -- %s – Änderungen in quelle/ brauchen eine neue Nummer"
                  % (", ".join(falsch), " ".join(falsch)))
            return 1
        sha = hashlib.sha256(open(zf, "rb").read()).hexdigest() if os.path.isfile(zf) else ""
        text, ents, _v, zeilen = zusammensetzen_klein(sha)
        if not groesse_pruefen(text):                      # the program file (without the data zip) counts
            return 1
        if ents and zd_inhalt(zf) != zd_json(v, ents, zeilen):
            print("UNTERSCHIED: %s fehlt oder passt nicht zu quelle/ – werkzeuge/bauen.py laufen lassen" % os.path.basename(zf))
            return 1
        if open(f, encoding="utf-8", newline="").read() != text:
            if os.path.basename(f) in veroeffentlicht_shas():
                print("UNTERSCHIED: %s passt nicht zu quelle/ – und %s ist schon veröffentlicht: Änderungen in quelle/ brauchen "
                      "eine neue Nummer (bauen.py --neue-version), nie einen Neubau der veröffentlichten Datei" % (os.path.basename(f), v))
            else:
                print("UNTERSCHIED: %s passt nicht zu quelle/ – werkzeuge/bauen.py laufen lassen (nie die grosse Datei von Hand ändern)" % os.path.basename(f))
            return 1
        print("ok: %s = quelle/ (%d Teile)%s" % (os.path.basename(f), len(teile()),
                                              (" + %s (%d Literale)" % (os.path.basename(zf), len(ents))) if ents else ""))
        if not landkarte(nur_pruefen=True):
            return 1
        groessen_bericht(text, mit_literalen=False)
        return 0
    if not schutz_veraendert("--neue-version" if a.neue_version is not None else "--signieren" if a.signieren else "Bau"):
        return 1                                           # every way that writes (P2): not only --neue-version
    if a.neue_version is not None and not a.version and not a.stufe:   # 12.12.2026: no silent default (a helper got X.Y.Z+1 instead of X.Y+1.0)
        alt = version()
        print("ABBRUCH: --neue-version braucht --stufe fehler|funktion|gross oder --version X.Y.Z (jetzt %s: fehler = %s, "
              "funktion = %s, gross = %s). Nichts geschrieben." % (alt, naechste(alt, "fehler"), naechste(alt, "funktion"), naechste(alt, "gross")))
        return 1
    if a.neue_version is not None:
        if not groesse_pruefen(zusammensetzen_klein("")[0]):   # vor dem Hochzählen: nichts ändern, wenn es zu gross wird
            return 1
        alt, neu = neue_version(a.neue_version, a.version, a.stufe or "fehler")
        print("Version %s → %s" % (alt, neu))
        fa, fn = dateiname(alt), dateiname(neu)
        brucke = alt in ("3.0.2", "3.80.0")              # Brücke + Referenz (versionen.py BRUECKE, REFERENZ): never removed
        if os.path.isfile(fa) and alt.split(".")[:2] == neu.split(".")[:2] and not brucke:   # only the newest file of a main version stays
            if git("rm", "-q", os.path.basename(fa)).returncode != 0:
                os.remove(fa)
            za = zd_pfad(alt)
            if os.path.isfile(za) and git("rm", "-q", os.path.basename(za)).returncode != 0:
                os.remove(za)
    if (not doppelte_melden() or not ui_gemeinsam_einbetten() or not fehler_katalog_einbetten() or not fap_einbetten()
            or not unterlagen_einbetten()):
        return 1
    v = version()
    f, zf = dateiname(v), zd_pfad(v)
    text, ents, _v, zeilen = zusammensetzen_klein("")
    zneu = None
    if ents:
        if zd_inhalt(zf) != zd_json(v, ents, zeilen):      # only a changed content gives a new zip (stable checksum)
            zneu = zd_bytes(v, ents, zeilen)
            sha = hashlib.sha256(zneu).hexdigest()
        else:
            sha = hashlib.sha256(open(zf, "rb").read()).hexdigest()
        text, ents, _v, zeilen = zusammensetzen_klein(sha)
    if not groesse_pruefen(text):
        return 1
    neu = {f: text.encode("utf-8")}
    if zneu is not None:
        neu[zf] = zneu
    if not schutz_neu(neu):                                # P2: a published file is never written with other content
        return 1
    if zneu is not None:
        with open(zf, "wb") as fh:
            fh.write(zneu)
    with open(f, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)
    r = subprocess.run([sys.executable, "-m", "py_compile", f], capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr)
        return 1
    print("gebaut: %s (%d Zeilen aus %d Teilen, %.2f MiB)" % (os.path.basename(f), text.count("\n"), len(teile()),
                                                             len(text.encode()) / 1048576))
    if ents:
        print("        %s (%d Literale ausgelagert, %.2f MiB)" % (os.path.basename(zf), len(ents), os.path.getsize(zf) / 1048576))
    groessen_bericht(text)
    landkarte()
    if a.signieren:
        if signier_abbruch(v):
            return 1
        for cmd in ([sys.executable, f, "--make-manifest", ".", "--sign-key", a.signieren], [sys.executable, f, "--self-test", "."]):
            r = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True)
            signier_ausgabe(r.stdout + r.stderr)
            if r.returncode != 0:
                return 1
    for d in glob.glob(os.path.join(REPO, "__pycache__")):
        subprocess.run(["rm", "-rf", d])
    return 0


if __name__ == "__main__":
    sys.exit(main())
