#!/usr/bin/env python3
"""Code-Landkarte: schreibt LANDKARTE.md im Wurzelordner und quelle/THEMEN.md (Besitzer 05.12.2026 «mobile Entwicklung»,
Phase 1 10.12.2026 «sauber dokumentiert, Helfer finden die Stellen einfach»).

Für Claude (auch Claude Code auf dem Pi, CLAUDE_PI.md): wo steht was? Pro Teil in quelle/: Kurztext (Kopfzeile «#@»), Funktionen /
Klassen (auch im Programmtext-Literal «…_PY», Teil 639zzzzk_blinki_kern), Flask-Routen, Einstellungs-Schlüssel (CFG, …_DEF,
DEFAULTS, TOGGLES / SLIDERS / TEXTS), welche anderen Teile er aufruft und wie viele Teile ihn aufrufen. Dazu (Phase 1):
  * «überschreibt» / «wird überschrieben von»: Namen, die schon ein früherer Teil definiert (def / class, Klasse.methode = …),
    und welcher spätere Teil sie neu definiert; oben in LANDKARTE.md der Abschnitt «Ketten» (jeder mehrfach definierte Name
    in Bau-Reihenfolge, welche Fassung am Schluss gilt) – Hülle = ruft die frühere Fassung auf, Ersatz = ersetzt sie ganz.
  * «startet beim Laden»: threading.Thread(...).start() / threading.Timer / atexit.register auf oberster Ebene.
  * «Themen (CI)» (werkzeuge/ci_auswahl.py: KERN_QUELLE, THEMA_WORT) und «Tests» (werkzeuge/*_test.py / .gd und Zeilen in
    werkzeuge/ci_tests.txt, die den Teil nennen; Selbsttests «…_selftest» des Teils oder mit seiner Nummer).
  * Abschnitt «Abläufe»: Start, Alarm / Push, Update, Web / Seiten, Einstellungen, Selbsttest – Schritte mit den Namen, die Teile
    werden hier aus quelle/ gesucht (ABLAEUFE unten; ein Name, den es nicht mehr gibt, steht als «FEHLT» und macht
    werkzeuge/landkarte_test.py rot).
  * Kopf-Pflichtfelder (quelle/LIESMICH.md «Kopf eines Teils»): «#@ Thema: … / Einstieg: … / Überschreibt: … / Startet: … /
    Tests: … / Entscheide: …». Fehlende Felder und Köpfe, die nicht mehr zum Code passen, meldet «--pruefen» nur als WARNUNG.
quelle/THEMEN.md: Thema → Teile (mit Kurztext und Einstieg) und Tests.

Deterministisch: gleiche Eingabe -> Byte für Byte gleiche Dateien (sortiert, keine Zeit, kein Rechnername). werkzeuge/bauen.py
schreibt sie bei jedem Bau; «bauen.py --pruefen» bricht ab, wenn der Teil «quelle/» von LANDKARTE.md nicht mehr stimmt oder
THEMEN.md einen Teil nicht kennt, und gibt nur einen Hinweis, wenn sich bloss Angaben aus werkzeuge/ geändert haben (Zeilen
«Themen (CI)» / «Tests», die Kurzübersicht games/ werkzeuge/ simulator3d/, die Zuordnung in THEMEN.md) – so bleibt ein reiner
Werkzeug- oder Test-Commit grün.

  python3 werkzeuge/landkarte.py            # LANDKARTE.md + quelle/THEMEN.md schreiben
  python3 werkzeuge/landkarte.py --pruefen  # Exit 1, wenn der strenge Teil nicht aktuell ist (sonst Exit 0, evtl. Hinweis)
  python3 werkzeuge/landkarte.py --koepfe 000 410   # Vorschlag für die Kopf-Pflichtfelder der Teile 000…410 (schreibt nichts)
"""
import ast
import glob
import os
import re
import subprocess
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
DATEI = "LANDKARTE.md"
THEMEN_DATEI = os.path.join("quelle", "THEMEN.md")
TRENNER = "<!-- ab hier: Kurzübersicht (bauen.py --pruefen warnt nur) -->"
MAX_NAMEN = 80               # functions / classes listed per part
MAX_EINST = 60               # settings keys listed per part
MAX_ROUTEN = 40
UEBERALL = 25                # a function that more than this many parts call is «everywhere» (tr, log_event …): not listed per part
MAX_NUTZT = 8                # parts listed under «nutzt»
MAX_NUTZT_NAMEN = 4
MAX_TESTS = 12               # test files listed per part
# lines of a part block that come from werkzeuge/ (not from quelle/): a difference there is only a hint in --pruefen
LOCKER = ("- Themen (CI):", "- Tests:")
# tests that name many parts only as examples (not tests of these parts)
OHNE_TESTZUORDNUNG = {"landkarte_test.py"}
# the mandatory fields of the head of a part (quelle/LIESMICH.md «Kopf eines Teils»); «–» = nothing
KOPF_FELDER = ("Thema", "Einstieg", "Überschreibt", "Startet", "Tests", "Entscheide")

_KOPF = re.compile(r"^#@\s*(?:Motion Watch|MoveEye)\s*[–-]\s*Teil\s+[^:]+:\s*")
_FUSS = re.compile(r"\s*Wird von werkzeuge/bauen\.py.*$")
_FELD = re.compile(r"^#@\s*(%s):\s*(.*)$" % "|".join(KOPF_FELDER))
_ROUTE = re.compile(r"""@\w+\.route\(\s*["']([^"']+)["'](?:\s*,\s*methods\s*=\s*[\[(]([^\])]*)[\])])?""")
_URLRULE = re.compile(r"""add_url_rule\(\s*["']([^"']+)["']""")
_EINST_LISTEN = ("TOGGLES", "SLIDERS", "TEXTS")
_ERWEITER_LISTEN = ("PAGE_FILTERS", "CFG_MIGRATIONS", "TEXT_CHOICE_HOOKS", "TEXT_CHOICE_FILTERS", "ROLE_HOOKS")      # Phase 2: Listen, an die spätere Teile anhängen (statt Hüllen) - «(+N Teile ändern es)»
_EINST_DICT = re.compile(r"^(CFG|DEFAULTS|FACTORY_CFG|_?[A-Z0-9_]*_DEF|_[A-Z0-9_]*_KEYS)$")
_KEY = re.compile(r"^[a-z][a-z0-9_]{1,60}$")
_WRAPS = re.compile(r"#\s*wraps:\s*([A-Za-z_][A-Za-z0-9_.]*)")
_TESTNAME = re.compile(r"(?:werkzeuge/)?(?:[\w-]+/)*([A-Za-z0-9_]+_test\.(?:py|gd|sh))")

# ---- Abläufe: (Titel, Einleitung, [(Schritt, [Namen])]) - the parts are looked up in quelle/ (last version wins) ---------
ABLAEUFE = [
    ("Start", "`python3 webcam_bewegung_X_Y_Z.py` – alles im Block `if __name__ == \"__main__\":` von Teil 640.", [
        ("Befehlszeile; Signieren und Selbsttest steigen hier schon aus", ["make_manifest", "self_test"]),
        ("Datenordner, Start-Wächter (die Webseite muss kommen)", ["set_data_dir", "start_watchdog_arm"]),
        ("Einstellungsdatei vorbereiten und laden (Umzüge alter Schlüssel: zuerst Teil 040, dann die Liste der späteren Teile statt Hüllen)", ["prepare_settings_file", "load_settings", "_settings_migrations", "CFG_MIGRATIONS"]),
        ("erste Hintergrund-Threads: Uhr, Postausgang, Wächter", ["clock_guard_loop", "outbox_loop", "guard_watch_loop"]),
        ("nur eine MoveEye aufs Mal", ["instance_lock", "instance_takeover"]),
        ("nach einem Update: zurück, wenn die neue Version abstürzt; Zusatzdaten (ZIP) da oder nachladen", ["start_guard", "zusatz_start", "run_guard_start"]),
        ("Aufnahme-Ring, Kamera und Erkennung", ["LoopRecorder", "MotionWatch"]),
        ("Webserver (Flask) und Schutz-Zustand", ["WebStream", "WebStream.start", "arm_tick"]),
        ("Netz und eigenes WLAN, Autostart nachführen", ["NetAuto", "boot_hotspot", "autostart_follow_version"]),
        ("Kamera-Schleife im eigenen Thread, danach das Fenster (oder headless warten)", ["MotionWatch.run", "App"]),
    ]),
    ("Alarm / Push", "Vom Kamerabild bis zur Nachricht aufs Handy.", [
        ("Bild holen, Bewegung finden, einordnen (Wärmebild, KI)", ["MotionWatch._run_loop", "MotionWatch.foreground", "MotionWatch.classify", "AIDetector.detect"]),
        ("Ist es ein Alarm? Schutz an, «Bist du's?», doppelte Bestätigung, Platz, Weitwinkel-Wache", ["MotionWatch.handle_recording", "is_armed", "alarm_gate"]),
        ("Bild und Rahmen für «Was war das?» und die Knöpfe in der Nachricht", ["alarm_ctx_note"]),
        ("Push über ntfy / Telegram / Webhook (eigener Thread, ohne Netz in den Postausgang)", ["Notifier.person", "Notifier._dispatch", "Notifier._send_main", "outbox_add"]),
        ("Alarm im Browser, Schutz-Eskalation, LED, Vorlesen, Licht und Sirene", ["push_alert", "protect_on_alert", "light_alarm", "siren_alarm"]),
        ("die Webseite holt die Alarme ab (`/api/alerts`) und zeigt sie (ALERT_JS); Protokoll", ["ALERTS", "ALERT_JS", "log_event"]),
    ]),
    ("Update", "Neue Version holen, prüfen, wechseln – und zurück, wenn sie nicht läuft.", [
        ("Liste holen (versions.json) und Version wählen (Brücke 3.0.2, «needs»)", ["update_check", "local_versions", "update_pick"]),
        ("selbst nachsehen (Update-Modus «auto» / «dev»)", ["UpdateWatcher"]),
        ("laden, Grösse / SHA-256 / Signatur prüfen, ablegen", ["update_install", "_verify_program", "sig_ok", "update_unsigned_ok"]),
        ("neu starten (os.execv), beim nächsten Start prüfen und notfalls zurück", ["update_restart", "start_guard"]),
        ("Zusatzdaten-ZIP: prüfen, fehlt sie, über dieselbe Quelle nachladen", ["_zd", "zusatz_start"]),
        ("Gegenseite beim Veröffentlichen: versions.json schreiben und signieren", ["make_manifest"]),
    ]),
    ("Web / Seiten", "Flask-App in `WebStream.start`; die Routen späterer Teile tragen sich mit einer eigenen Funktion in die Liste "
                     "`ROUTE_HOOKS` ein (Phase 2, statt Hüllen um `smalltv_routes`).", [
        ("Server, Anmeldung, die Routen", ["WebStream.start", "web_serve", "web_make_server"]),
        ("Rechte der Benutzer mit Rolle (alle ausser Administrator, `role_guard`): Liste der späteren Teile statt Hüllen (der zuletzt eingetragene fragt zuerst, `ROLE_NEXT` = weiter), sonst Teil 040", ["role_allows", "ROLE_HOOKS", "ROLE_NEXT"]),
        ("Routen späterer Teile: Liste, in Teil-Reihenfolge aufgerufen (zuerst der SmallTV, 552)", ["ROUTE_HOOKS", "smalltv_routes"]),
        ("Seiten-Vorlagen", ["WEB_PAGE", "HELP_PAGE"]),
        ("gemeinsame Teile einer Seite (`/*COMMON*/`, `/*ALERTS*/`, `<!--NAV-->`) über render_page, danach die Filter der späteren Teile (Liste statt Hüllen)", ["render_page", "PAGE_FILTERS", "COMMON_JS", "HEADER_JS", "ALERT_JS", "nav_html"]),
        ("Unterseiten-Hülle «MWFX» (Mehr, Unterseiten)", ["UF_JS"]),
        ("Texte und Sprachen (Schlüssel = englischer Text)", ["tr", "DE", "TRX", "hx_register", "web_texts"]),
    ]),
    ("Einstellungen", "Schema-basiert: Standardwerte, Listen der Schalter / Regler / Texte, Abschnitte.", [
        ("Standardwerte und Werkseinstellungen", ["CFG", "DEFAULTS", "FACTORY_CFG"]),
        ("Schalter / Regler / Texte, Abschnitte, Fenster-Gruppen", ["TOGGLES", "SLIDERS", "TEXTS", "SECTIONS", "TK_GROUPS"]),
        ("Auswahl einer Text-Einstellung (enum): Liste der späteren Teile statt Hüllen (der zuletzt eingetragene fragt zuerst, sonst Teil 030), danach die Filter", ["text_choice_pairs", "TEXT_CHOICE_HOOKS", "TEXT_CHOICE_FILTERS"]),
        ("Schema fürs Web (Menü, Gruppen) und gültige Werte", ["web_schema", "web_specs"]),
        ("ändern übers Web (`/api/set`) und Import", ["set_cfg", "apply_settings"]),
        ("speichern und laden (Umzüge alter Einstellungen über `CFG_MIGRATIONS`); nur der Administrator / gesperrt", ["save_settings", "save_settings_now", "load_settings", "CFG_MIGRATIONS", "USER_SETTINGS_DENY", "LOCK_DENY_KEYS"]),
        ("im Fenster", ["App._build_section"]),
    ]),
    ("Selbsttest", "`python3 webcam_bewegung_X_Y_Z.py --self-test .` (im CI ohne Signaturen).", [
        ("Einstieg und die festen Prüfungen", ["self_test"]),
        ("weitere Prüfungen: jeder Teil hängt seine `…_selftest` an", ["SELFTEST_EXTRA"]),
        ("die `…_selftest` stehen als Quelltext in der Zusatz-ZIP", ["_zd_fn"]),
        ("Signaturen in versions.json (nur mit Ordner)", ["sig_ok"]),
    ]),
]


def teile():
    q = os.path.join(REPO, "quelle")
    return sorted(f for f in os.listdir(q) if f.endswith(".py") and f[:3].isdigit())


def _lesen(p):
    with open(p, encoding="utf-8", newline="") as f:
        return f.read()


def thema(text):
    z = text.split("\n", 1)[0]
    if not z.startswith("#@"):
        return ""
    z = _FUSS.sub("", _KOPF.sub("", z)).strip()
    return z if len(z) <= 400 else z[:399].rstrip() + "…"


def kopf_felder(text):
    """the fields of the head (lines «#@ Feld: wert», continued by «#@   …»): {Feld: wert}"""
    out, akt = {}, None
    for z in text.split("\n"):
        if not z.startswith("#@"):
            break
        m = _FELD.match(z)
        if m:
            akt = m.group(1)
            out[akt] = m.group(2).strip()
        elif akt and re.match(r"^#@\s{2,}\S", z):
            out[akt] = (out[akt] + " " + z[2:].strip()).strip()
        else:
            akt = None
    return out


def _baeume(text, name):
    """[(tree, line offset)] of the part and of every top-level program literal NAME_PY = r'''…''' (zd_exec)"""
    try:
        t = ast.parse(text, name)
    except SyntaxError:
        return []
    out = [(t, 0)]
    for nd in t.body:
        if isinstance(nd, ast.Assign) and len(nd.targets) == 1 and isinstance(nd.targets[0], ast.Name) and nd.targets[0].id.endswith("_PY") \
                and isinstance(nd.value, ast.Constant) and isinstance(nd.value.value, str):
            try:
                out.append((ast.parse(nd.value.value, name + ":" + nd.targets[0].id), nd.lineno - 1))
            except SyntaxError:
                pass
    return out


def _oben(tree):
    """top-level statements, also inside if / try / for at the top (parts guard definitions like that)"""
    st = list(tree.body)
    while st:
        nd = st.pop(0)
        yield nd
        if isinstance(nd, (ast.If, ast.Try, ast.For, ast.While, ast.With)):
            for feld in ("body", "orelse", "finalbody"):
                st[0:0] = list(getattr(nd, feld, []) or [])
            for h in getattr(nd, "handlers", []) or []:
                st[0:0] = list(h.body)


def _str(nd):
    return nd.value if isinstance(nd, ast.Constant) and isinstance(nd.value, str) else None


def _flach(nd):
    """all nodes below nd, but not inside functions / classes / lambdas (what runs when the statement runs)"""
    st = [nd]
    while st:
        x = st.pop()
        yield x
        for c in ast.iter_child_nodes(x):
            if not isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
                st.append(c)


def _namen_von(nd):
    """names (and «X.y» attributes of a name) used below nd"""
    out = set()
    for x in ast.walk(nd):
        if isinstance(x, ast.Name):
            out.add(x.id)
        elif isinstance(x, ast.Attribute) and isinstance(x.value, ast.Name):
            out.add(x.value.id + "." + x.attr)
    return out


def _ziel(call):
    """name of what a Thread / Timer runs"""
    fn = call.func.attr if isinstance(call.func, ast.Attribute) else getattr(call.func, "id", "")
    for kw in call.keywords:
        if kw.arg == "target":
            return ast.unparse(kw.value)
    if fn == "Timer" and len(call.args) > 1:
        return ast.unparse(call.args[1])
    if fn == "Thread" and len(call.args) > 1:
        return ast.unparse(call.args[1])
    return "?"


def _ist_thread(c):
    return isinstance(c, ast.Call) and ((isinstance(c.func, ast.Attribute) and c.func.attr in ("Thread", "Timer"))
                                        or (isinstance(c.func, ast.Name) and c.func.id in ("Thread", "Timer")))


def _kurz_ziel(s):
    s = re.sub(r"^lambda\s*[^:]*:\s*", "", s)
    s = re.sub(r"\(.*$", "", s)
    return s[:60]


def analyse(name, text):
    """{thema, kopf, zeilen, defs [names], klassen {name: n methods}, routen, einst, aufrufe {name},
    eintraege [(key, line, kind)], aliase {variable: name it keeps}, wraps {name}, rumpf {def: names used}, startet [..], selftests [..],
    st_extra [(label, fn)], konst [names assigned at the top]}"""
    a = {"thema": thema(text), "kopf": kopf_felder(text), "erzeugt": "Erzeugt von werkzeuge/" in text.split("\n", 1)[0], "zeilen": text.count("\n") + (0 if text.endswith("\n") else 1), "defs": [],
         "klassen": {}, "routen": [], "einst": [], "aufrufe": set(), "eintraege": [], "aliase": {}, "wraps": set(), "rumpf": {},
         "startet": [], "selftests": [], "st_extra": [], "konst": [], "haken": []}
    seen_d, seen_e, seen_k = set(), set(), set()
    lines = text.split("\n")

    def einst(k):
        if isinstance(k, str) and _KEY.match(k) and k not in seen_e:
            seen_e.add(k); a["einst"].append(k)

    def eintrag(key, line, kind):
        if key not in seen_k:
            seen_k.add(key); a["eintraege"].append((key, line, kind))

    def startet(s):
        if s not in a["startet"]:
            a["startet"].append(s)

    for z in lines:
        m = _WRAPS.search(z)
        if m:
            a["wraps"].add(m.group(1))
    for tree, off in _baeume(text, name):
        threads = {}                                              # name = threading.Thread(...) at the top -> its target
        for nd in _oben(tree):
            if isinstance(nd, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if nd.name not in seen_d:
                    seen_d.add(nd.name); a["defs"].append(nd.name)
                    a["rumpf"][nd.name] = _namen_von(nd)
                    if nd.name.endswith("_selftest"):
                        a["selftests"].append(nd.name)
                eintrag(nd.name, nd.lineno + off, "def")
                for d in nd.decorator_list:
                    if ast.unparse(d) == "atexit.register":
                        startet("atexit `%s`" % nd.name)
                continue
            if isinstance(nd, ast.ClassDef):
                if nd.name not in a["klassen"]:
                    a["klassen"][nd.name] = sum(isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef)) for x in nd.body)
                eintrag(nd.name, nd.lineno + off, "class")
                for m_ in nd.body:
                    if isinstance(m_, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        eintrag(nd.name + "." + m_.name, m_.lineno + off, "methode")
                continue
            if isinstance(nd, ast.Assign) and len(nd.targets) == 1:
                tg = nd.targets[0]
                if isinstance(tg, ast.Name):
                    n = tg.id
                    if isinstance(nd.value, (ast.Name, ast.Attribute)):
                        a["aliase"][n] = ast.unparse(nd.value)
                    if _ist_thread(nd.value):
                        threads[n] = _ziel(nd.value)
                    if n not in a["konst"]:
                        a["konst"].append(n)
                    eintrag("=" + n, nd.lineno + off, "=")
                    a["rumpf"].setdefault("=" + n, set()).update(_namen_von(nd.value))
                    if _EINST_DICT.match(n) and isinstance(nd.value, ast.Dict):
                        for k in nd.value.keys:
                            einst(_str(k))
                    elif n in _EINST_LISTEN and isinstance(nd.value, (ast.List, ast.Tuple)):
                        for e in nd.value.elts:
                            if isinstance(e, ast.Tuple) and len(e.elts) > 1:
                                einst(_str(e.elts[1]))
                elif isinstance(tg, ast.Attribute) and isinstance(tg.value, ast.Name):
                    if isinstance(nd.value, (ast.Name, ast.Attribute)):
                        a["aliase"][ast.unparse(tg)] = ast.unparse(nd.value)
                    eintrag(tg.value.id + "." + tg.attr, nd.lineno + off, "attr")
                    a["rumpf"].setdefault("=" + tg.value.id + "." + tg.attr, set()).update(_namen_von(nd.value))
            elif isinstance(nd, ast.AugAssign) and isinstance(nd.target, ast.Name) and nd.target.id not in a["konst"]:
                a["konst"].append(nd.target.id)
            if isinstance(nd, (ast.If, ast.Try, ast.For, ast.While, ast.With)):
                continue                                          # their body comes from _oben one by one
            for x in _flach(nd):
                if not isinstance(x, ast.Call):
                    continue
                f = x.func
                if isinstance(f, ast.Attribute) and f.attr == "start":
                    if _ist_thread(f.value):
                        startet("%s `%s`" % ("Timer" if ast.unparse(f.value.func).endswith("Timer") else "Thread", _kurz_ziel(_ziel(f.value))))
                    elif isinstance(f.value, ast.Name) and f.value.id in threads:
                        startet("Thread `%s`" % _kurz_ziel(threads[f.value.id]))
                elif isinstance(f, ast.Attribute) and ast.unparse(f) == "atexit.register" and x.args:
                    startet("atexit `%s`" % _kurz_ziel(ast.unparse(x.args[0])))
                elif isinstance(f, ast.Attribute) and f.attr == "append" and isinstance(f.value, ast.Name) \
                        and (f.value.id.endswith("_HOOKS") or f.value.id in _ERWEITER_LISTEN) and len(x.args) == 1:
                    a["haken"].append((f.value.id, ast.unparse(x.args[0])))     # Phase 2: «ROUTE_HOOKS.append(fn)» - a list to enter into
                elif isinstance(f, ast.Attribute) and ast.unparse(f) == "SELFTEST_EXTRA.append" and x.args \
                        and isinstance(x.args[0], ast.Tuple) and len(x.args[0].elts) > 1:
                    lab = x.args[0].elts[0]
                    lab = lab.value if isinstance(lab, ast.Constant) else ast.unparse(lab)
                    a["st_extra"].append((str(lab), ast.unparse(x.args[0].elts[1])))
        for nd in ast.walk(tree):
            if isinstance(nd, ast.Call) and isinstance(nd.func, ast.Attribute) and isinstance(nd.func.value, ast.Name):
                obj, meth = nd.func.value.id, nd.func.attr
                if obj in ("CFG", "DEFAULTS", "FACTORY_CFG") and meth == "setdefault" and nd.args:
                    einst(_str(nd.args[0]))
                elif obj in _ERWEITER_LISTEN and meth in ("append", "insert", "extend") and obj not in a["konst"]:
                    a["konst"].append(obj)
                elif obj in _EINST_LISTEN and meth in ("append", "insert", "extend"):
                    for arg in nd.args:
                        for e in (arg.elts if isinstance(arg, (ast.List, ast.Tuple)) and not (len(arg.elts) > 1 and _str(arg.elts[0]) is not None
                                                                                              and _str(arg.elts[1]) is not None) else [arg]):
                            if isinstance(e, ast.Tuple) and len(e.elts) > 1:
                                einst(_str(e.elts[1]))
            elif isinstance(nd, ast.Assign) and len(nd.targets) == 1 and isinstance(nd.targets[0], ast.Subscript) \
                    and isinstance(nd.targets[0].value, ast.Name) and nd.targets[0].value.id in ("DEFAULTS", "FACTORY_CFG"):
                einst(_str(nd.targets[0].slice))
            elif isinstance(nd, ast.Name) and isinstance(nd.ctx, ast.Load):
                a["aufrufe"].add(nd.id)
    for m in _ROUTE.finditer(text):
        meth = ",".join(sorted({x.strip().strip("'\"").upper() for x in (m.group(2) or "").split(",") if x.strip()} - {"GET"}))
        r = m.group(1) + (" (" + meth + ")" if meth else "")
        if r not in a["routen"]:
            a["routen"].append(r)
    for m in _URLRULE.finditer(text):
        if m.group(1) not in a["routen"]:
            a["routen"].append(m.group(1))
    return a


def _liste(xs, cap):
    xs = list(xs)
    return ", ".join("`%s`" % x for x in xs[:cap]) + (" … (+%d)" % (len(xs) - cap) if len(xs) > cap else "")


def nummer(teil):
    return teil.split("_", 1)[0]


# ---- the whole picture: parts, chains, tests, themes ----------------------------------------------------------------------
_CACHE = {}


def daten():
    """everything the outputs need (computed once per run)"""
    if "d" in _CACHE:
        return _CACHE["d"]
    namen = teile()
    A = {n: analyse(n, _lesen(os.path.join(REPO, "quelle", n))) for n in namen}
    nums = {}
    for n in namen:
        nums.setdefault(nummer(n), []).append(n)
    kurz = {n: nummer(n) if len(nums[nummer(n)]) == 1 else n[:-3] for n in namen}
    klassen = {k for n in namen for k in A[n]["klassen"]}
    funcs = {e[0] for n in namen for e in A[n]["eintraege"] if e[2] in ("def", "class", "methode")}
    kette = {}                                                # key -> [(part, line, kind, art)]
    ergaenzt = {}                                             # part -> [Klasse.attr] new methods by assignment
    for n in namen:
        a = A[n]
        for key, line, kind in a["eintraege"]:
            if kind == "=":
                key = key[1:]
                if key not in funcs or key not in kette:
                    continue                                  # a constant, not a rebound function
            if kind == "attr" and key.split(".")[0] not in klassen:
                continue
            k = kette.setdefault(key, [])
            if k and k[-1][0] == n:
                continue                                      # try: def a … except: def a (one part, one choice)
            if not k:
                if kind == "attr":
                    ergaenzt.setdefault(n, []).append(key)
                k.append((n, line, kind, ""))
                continue
            kurzname = key.split(".")[-1]
            body = a["rumpf"].get(key if kind not in ("attr", "=") else "=" + key, set())
            if kind in ("attr", "="):
                for fn in list(body):
                    body = body | a["rumpf"].get(fn, set())
            huelle = any(a["aliase"].get(x) == key for x in body) or any(kurzname in x and x != kurzname for x in body)
            k.append((n, line, kind, "Hülle" if huelle else "Ersatz"))
    ketten = {k: v for k, v in kette.items() if len({x[0] for x in v}) > 1}
    konst = {}                                                # constant -> parts that assign it (first = origin)
    for n in namen:
        for c in A[n]["konst"]:
            if c not in konst or konst[c][-1] != n:
                konst.setdefault(c, []).append(n)
    d = {"namen": namen, "A": A, "kurz": kurz, "nums": nums, "kette": kette, "ketten": ketten, "ergaenzt": ergaenzt, "konst": konst,
         "tests": tests_je_teil(namen, A, nums), "themen": themen_je_teil(namen)}
    _CACHE["d"] = d
    return d


def _ci_module():
    """werkzeuge/ci_auswahl.py and ci_lauf.py (None in a stripped copy of the tools)"""
    if "ci" not in _CACHE:
        try:
            if HIER not in sys.path:
                sys.path.insert(0, HIER)
            import ci_auswahl as _ca                           # noqa: E402
            import ci_lauf as _cl                              # noqa: E402
            _CACHE["ci"] = (_ca, _cl)
        except Exception:
            _CACHE["ci"] = None
    return _CACHE["ci"]


def themen_je_teil(namen):
    """part -> sorted themes, or ["alle (Kern)"] / ["alle (keine sichere Zuordnung)"]; {} without ci_auswahl.py"""
    ci = _ci_module()
    if ci is None:
        return {}
    ca = ci[0]
    out = {}
    for n in namen:
        th = ca.themen_quelle("quelle/" + n)
        if th is None:
            out[n] = ["alle (Kern)"] if re.match(ca.KERN_QUELLE, n[:-3]) else ["alle (keine sichere Zuordnung)"]
        else:
            out[n] = sorted(th)
    return out


def ci_testliste():
    ci = _ci_module()
    if ci is None or not os.path.isfile(ci[1].LISTE):
        return []
    try:
        return ci[1].lesen()
    except SystemExit:
        return []


def _testdateien():
    """{basename: text} of werkzeuge/*_test.py / *_test.gd"""
    out = {}
    for p in sorted(glob.glob(os.path.join(HIER, "*_test.py")) + glob.glob(os.path.join(HIER, "*_test.gd"))):
        try:
            out[os.path.basename(p)] = _lesen(p)
        except (OSError, UnicodeDecodeError):
            pass
    return out


_ERWAEHNT = re.compile(r"(?<![\w.])(\d{3}[a-z]*)((?:_[A-Za-z0-9]+)*)")
_TEIL_NR = re.compile(r"Teile?\s+(\d{3}[a-z]*)(?![\w])")


def erwaehnte_teile(text, namen, nums):
    """parts a text names: the full name («070_hardware_servos_licht»), «Teil 070», or a number with letters («639zzp»)"""
    stems = {n[:-3] for n in namen}
    hit = set()
    for num, rest in _ERWAEHNT.findall(text):
        s = num + rest
        if s in stems:
            hit.add(s + ".py")
            continue
        for st in stems:
            if rest and s.startswith(st + "_"):
                hit.add(st + ".py")
        if re.search(r"[a-z]", num) and num in nums and not rest:
            hit.update(nums[num])
    for num in _TEIL_NR.findall(text):
        hit.update(nums.get(num, []))
    return hit


def tests_je_teil(namen, A, nums):
    """part -> {"dateien": [test files], "selbst": [selftest functions (part)]}"""
    out = {n: {"dateien": set(), "selbst": []} for n in namen}
    for fn, text in _testdateien().items():
        if fn in OHNE_TESTZUORDNUNG:
            continue
        for n in erwaehnte_teile(text, namen, nums):
            out[n]["dateien"].add(fn)
    for t in ci_testliste():
        for n in erwaehnte_teile(t["name"] + " " + t["befehl"], namen, nums):
            for m in _TESTNAME.finditer(t["befehl"]):
                out[n]["dateien"].add(m.group(1))
    wo = {}
    for n in namen:
        for s in A[n]["selftests"]:
            wo.setdefault(s, n)
    for n in namen:
        for lab, fn in A[n]["st_extra"]:
            ziele = {n}
            for num in re.findall(r"(?<![\w.])(\d{3}[a-z]*)(?![\w])", lab):
                ziele.update(nums.get(num, []))
            for z in ziele:
                if fn not in [x for x, _ in out[z]["selbst"]]:
                    out[z]["selbst"].append((fn, wo.get(fn, n)))
    return {n: {"dateien": sorted(v["dateien"]), "selbst": sorted(v["selbst"])} for n, v in out.items()}


# ---- per part: overrides, start, tests --------------------------------------------------------------------------------
def ueberschreibt(d, n):
    """[(key, previous part, art)] - names of this part that an earlier part already defined"""
    out = []
    for key, k in d["kette"].items():
        for i, (p, _l, _kind, art) in enumerate(k):
            if p == n and i > 0:
                out.append((key, k[i - 1][0], art))
    return sorted(out)


def ueberschrieben_von(d, n):
    """[(key, [(later part, art)])] - names this part defines and later parts define again"""
    out = []
    for key, k in d["kette"].items():
        idx = [i for i, x in enumerate(k) if x[0] == n]
        if idx and idx[0] < len(k) - 1:
            out.append((key, [(x[0], x[3]) for x in k[idx[0] + 1:]]))
    return sorted(out)


def _art(art):
    return "" if art == "Hülle" else ", Ersatz"


def zeilen_ueberschreibt(d, n):
    xs = ueberschreibt(d, n)
    return "; ".join("`%s` (%s%s)" % (k, d["kurz"][p], _art(art)) for k, p, art in xs)


def zeilen_ueberschrieben(d, n):
    xs = ueberschrieben_von(d, n)
    def folge(v):
        xs_ = [d["kurz"][p] + ("" if art == "Hülle" else " (Ersatz)") for p, art in v]
        return ", ".join(xs_) if len(xs_) <= 3 else "%s … (%d Teile, zuletzt %s)" % (", ".join(xs_[:2]), len(xs_), xs_[-1])
    return "; ".join("`%s` → %s" % (k, folge(v)) for k, v in xs)


def text_tests(d, n, cap=MAX_TESTS):
    t = d["tests"].get(n) or {"dateien": [], "selbst": []}
    teile_ = []
    if t["dateien"]:
        teile_.append(_liste(["werkzeuge/" + x for x in t["dateien"]], cap))
    if t["selbst"]:
        teile_.append("Selbsttest " + ", ".join("`%s`%s" % (f, "" if p == n else " (%s)" % d["kurz"][p]) for f, p in t["selbst"][:cap])
                      + (" … (+%d)" % (len(t["selbst"]) - cap) if len(t["selbst"]) > cap else ""))
    return " · ".join(teile_)


# ---- LANDKARTE.md -----------------------------------------------------------------------------------------------------
def _kette_text(d, key, fett=True):
    k = d["kette"].get(key)
    if not k:
        return None
    xs = []
    for i, (p, _l, _kind, art) in enumerate(k):
        s = d["kurz"][p]
        if fett and i == len(k) - 1 and len(k) > 1:
            s = "**%s**" % s
        if art == "Ersatz":
            s += " (Ersatz)"
        xs.append(s)
    return " → ".join(xs)


def aufloesen(d, key):
    """where a name of ABLAEUFE lives: «070 → 163 → **163a**», «530 (+12 Teile ändern es)» or None"""
    t = _kette_text(d, key)
    if t:
        return t
    ps = d["konst"].get(key)
    if ps:
        hk = haken_liste(d).get(key)
        if hk:                                                # Phase 2: a list the parts enter into (ROUTE_HOOKS …)
            return d["kurz"][ps[0]] + " (%d Einträge aus %d Teilen, Liste unten)" % (len(hk), len({n for n, _f in hk}))
        return d["kurz"][ps[0]] + (" (+%d Teile ändern es)" % (len(ps) - 1) if len(ps) > 1 else "")
    return None


def haken_liste(d):
    """Phase 2: {LIST_HOOKS: [(part, function), …]} in build order = the order the program calls them"""
    out = {}
    for n in d["namen"]:
        for liste, fn in d["A"][n]["haken"]:
            out.setdefault(liste, []).append((n, fn))
    return out


def haken_text(d):
    hl = haken_liste(d)
    if not hl:
        return ""
    L = ["## Listen zum Eintragen (statt Hüllen)", "",
         "Phase 2: ein späterer Teil hängt sich nicht mehr mit einer Hülle ein, sondern trägt eine eigene Funktion in eine Liste ein "
         "(`ROUTE_HOOKS.append(fn)`, `PAGE_FILTERS.append(fn)`, `CFG_MIGRATIONS.append(fn)`, `TEXT_CHOICE_HOOKS.append(fn)`, `TEXT_CHOICE_FILTERS.append(fn)`, `ROLE_HOOKS.append(fn)`). Das Programm ruft die Einträge in dieser Reihenfolge auf (= Bau-Reihenfolge der Teile; Teile im "
         "Literal `…_PY` tragen sich ein, wenn `zd_exec` sie an ihrer Stelle ausführt). Ausnahmen `TEXT_CHOICE_HOOKS` und `ROLE_HOOKS`: der zuletzt eingetragene fragt zuerst, "
         "die erste Antwort ausser None (bei `ROLE_HOOKS` ausser `ROLE_NEXT`) gilt (wie früher die äusserste Hülle).", ""]
    for liste in sorted(hl):
        es = hl[liste]
        L.append("- `%s` (%s, %d Einträge): %s" % (liste, aufloesen(d, liste).split(" (")[0] if d["konst"].get(liste) else "FEHLT",
                                                  len(es), " → ".join("%s `%s`" % (d["kurz"][n], fn) for n, fn in es)))
    L.append("")
    return "\n".join(L)


def ablaeufe_text(d):
    L = ["## Abläufe – wo man einsteigt", "",
         "Die wichtigsten Wege durchs Programm, Schritt für Schritt. Hinter jedem Namen die Teile, die ihn definieren (in Bau-Reihenfolge, "
         "**fett** = diese Fassung gilt am Schluss; ein späterer Teil ist meist eine Hülle, die die frühere Fassung aufruft). "
         "Die Schritte stehen in `werkzeuge/landkarte.py` (`ABLAEUFE`); «FEHLT» = den Namen gibt es nicht mehr – dort nachführen.", ""]
    for titel, einl, schritte in ABLAEUFE:
        L += ["### %s" % titel, "", einl, ""]
        for i, (txt, keys) in enumerate(schritte, 1):
            L.append("%d. %s – %s" % (i, txt, ", ".join("`%s` (%s)" % (k, aufloesen(d, k) or "FEHLT") for k in keys)))
        L.append("")
    return "\n".join(L)


def ketten_text(d):
    ks = d["ketten"]
    L = ["## Ketten – mehrfach definierte Namen (%d)" % len(ks), "",
         "Ein späterer Teil definiert denselben Namen noch einmal (gewollt, markiert mit `_<name>_base = <name>` oder `# wraps:`, "
         "siehe `quelle/LIESMICH.md`). Reihenfolge = Bau-Reihenfolge; **fett** = diese Fassung gilt am Schluss. "
         "«Ersatz» = ruft die frühere Fassung nicht auf (ersetzt sie ganz), sonst Hülle. Wer etwas ändern will, sucht die Stelle in der "
         "**letzten** Fassung und prüft die Hüllen davor.", ""]
    for key in sorted(ks, key=lambda x: (x.lower(), x)):
        L.append("- `%s`: %s" % (key, _kette_text(d, key)))
    L.append("")
    return "\n".join(L)


def quelle_teil():
    """the part «quelle/» of the map (checked strictly, except the lines LOCKER)"""
    d = daten()
    namen, A = d["namen"], d["A"]
    wo = {}                                                   # function / class -> first part that defines it
    for n in namen:
        for x in A[n]["defs"] + list(A[n]["klassen"]):
            wo.setdefault(x, n)
    wer = {}                                                  # name -> parts that use it (not the defining one)
    for n in namen:
        for x in A[n]["aufrufe"]:
            if x in wo and wo[x] != n:
                wer.setdefault(x, set()).add(n)
    ueberall = sorted(x for x, s in wer.items() if len(s) > UEBERALL)
    benutzt = {}                                              # part -> number of other parts that use one of its names
    for x, s in wer.items():
        benutzt.setdefault(wo[x], set()).update(s)
    L = ["## quelle/ – %d Teile" % len(namen), "",
         "Reihenfolge = Reihenfolge in der gebauten Datei. «nutzt» = Funktionen / Klassen aus anderen Teilen (ohne die überall "
         "gebrauchten), «genutzt von» = so viele andere Teile rufen etwas aus diesem Teil auf. «überschreibt» = Namen, die ein "
         "früherer Teil schon definiert (in Klammern der direkte Vorgänger), «wird überschrieben von» = spätere Teile mit demselben "
         "Namen (ganze Kette oben unter «Ketten»), «ergänzt» = neue Methoden einer Klasse aus einem anderen Teil (`App._x = …`), "
         "«startet beim Laden» = Threads / atexit auf oberster Ebene. «Themen (CI)» = welche Tests eine Änderung hier auslöst "
         "(`werkzeuge/ci_auswahl.py`), «Tests» = Tests, die den Teil nennen (Datei, `ci_tests.txt`, Selbsttest).", "",
         "Überall gebraucht (mehr als %d Teile): %s" % (UEBERALL, _liste(ueberall, 200)), ""]
    for n in namen:
        a = A[n]
        L.append("### `%s` · %d Zeilen" % (n, a["zeilen"]))
        if a["thema"]:
            L.append(a["thema"])
        for feld in ("Einstieg", "Entscheide"):
            v = a["kopf"].get(feld, "")
            if v and v != "–":
                L.append("- %s (Kopf): %s" % (feld, v))
        if a["defs"]:
            L.append("- Funktionen: " + _liste(a["defs"], MAX_NAMEN))
        if a["klassen"]:
            L.append("- Klassen: " + ", ".join("`%s` (%d Methoden)" % (k, v) for k, v in a["klassen"].items()))
        if a["routen"]:
            L.append("- Routen: " + _liste(a["routen"], MAX_ROUTEN))
        if a["einst"]:
            L.append("- Einstellungen: " + _liste(a["einst"], MAX_EINST))
        u = zeilen_ueberschreibt(d, n)
        if u:
            L.append("- überschreibt: " + u)
        u = zeilen_ueberschrieben(d, n)
        if u:
            L.append("- wird überschrieben von: " + u)
        if d["ergaenzt"].get(n):
            L.append("- ergänzt: " + _liste(d["ergaenzt"][n], 30))
        if a["startet"]:
            L.append("- startet beim Laden: " + ", ".join(a["startet"]))
        if a["haken"]:
            L.append("- trägt ein: " + ", ".join("`%s` ← `%s`" % (li, fn) for li, fn in a["haken"]))
        nutzt = {}
        for x in a["aufrufe"]:
            if x in wo and wo[x] != n and x not in ueberall:
                nutzt.setdefault(wo[x], []).append(x)
        if nutzt:
            top = sorted(nutzt.items(), key=lambda kv: (-len(kv[1]), kv[0]))[:MAX_NUTZT]
            L.append("- nutzt: " + "; ".join("%s (%s)" % (t[:-3], ", ".join(sorted(xs)[:MAX_NUTZT_NAMEN]) + (" …" if len(xs) > MAX_NUTZT_NAMEN else ""))
                                             for t, xs in top) + (" · +%d Teile" % (len(nutzt) - MAX_NUTZT) if len(nutzt) > MAX_NUTZT else ""))
        if benutzt.get(n):
            L.append("- genutzt von: %d Teilen" % len(benutzt[n]))
        if d["themen"].get(n):
            L.append("- Themen (CI): " + ", ".join(d["themen"][n]))
        t = text_tests(d, n)
        if t:
            L.append("- Tests: " + t)
        L.append("")
    return "\n".join(L)


def _erste_zeile_py(p):
    try:
        t = ast.parse(_lesen(p))
        d = ast.get_docstring(t) or ""
    except (SyntaxError, ValueError, OSError, UnicodeDecodeError):
        d = ""
    if not d:
        try:
            for z in _lesen(p).splitlines()[:12]:
                if z.startswith("#") and not z.startswith("#!") and len(z.strip("# -=")) > 3:
                    return z.lstrip("# ").strip()
        except (OSError, UnicodeDecodeError):
            pass
    return d.strip().split("\n", 1)[0].strip()


def _erste_zeile_kommentar(p, zeichen=("#", "##")):
    try:
        for z in _lesen(p).splitlines()[:15]:
            s = z.strip()
            if s.startswith("#!") or s.startswith("extends") or s.startswith("class_name") or not s:
                continue
            if s.startswith(zeichen) and len(s.strip("# -=")) > 3:
                return s.lstrip("#").strip()
    except (OSError, UnicodeDecodeError):
        pass
    return ""


def _kurz(s, n=160):
    s = " ".join(str(s).split())
    return s if len(s) <= n else s[:n - 1].rstrip() + "…"


def _ordner(basis):
    """the entries of a folder of the repository, without the folders Git ignores: a left-over such as simulator3d/anhang/ is not part of the
    repository, but it changed the map and stopped the signing of 5.34.0 (25.12.2026). Without Git (a copy) nothing is left out."""
    if not os.path.isdir(basis):
        return []
    namen = sorted(os.listdir(basis)); dirs = [n for n in namen if os.path.isdir(os.path.join(basis, n))]
    try:
        r = subprocess.run(["git", "-C", basis, "check-ignore", "-z", "--stdin"], input="\0".join(dirs).encode(), capture_output=True, timeout=30)
        weg = set(r.stdout.decode("utf-8", "replace").split("\0")) if r.returncode == 0 else set()
    except (OSError, subprocess.SubprocessError):
        weg = set()
    return [n for n in namen if n not in weg]


def uebersicht():
    L = ["## games/ – Spiele (eigene Ordner, nicht in quelle/)", ""]
    g = os.path.join(REPO, "games")
    for n in _ordner(g):
        p = os.path.join(g, n)
        if os.path.isdir(p):
            k = len([x for x in _ordner(p) if not x.startswith(".")])
            L.append("- `games/%s/` (%d Einträge)" % (n, k))
        elif not n.startswith("."):
            L.append("- `games/%s`" % n)
    L += ["", "## werkzeuge/ – Bauen, Prüfen, Tests (Tests stehen in `werkzeuge/ci_tests.txt`)", ""]
    w = os.path.join(REPO, "werkzeuge")
    for n in _ordner(w):
        p = os.path.join(w, n)
        if os.path.isdir(p):
            if not n.startswith(".") and n != "__pycache__":
                L.append("- `werkzeuge/%s/` (Ordner)" % n)
            continue
        if n.endswith(".py"):
            L.append("- `%s` – %s" % (n, _kurz(_erste_zeile_py(p)) or "–"))
        elif n.endswith((".sh", ".gd")):
            L.append("- `%s` – %s" % (n, _kurz(_erste_zeile_kommentar(p)) or "–"))
    L += ["", "## simulator3d/ – MoveEye Sim (Godot)", "",
          "Ordner: " + ", ".join("`%s/`" % n for n in _ordner(os.path.join(REPO, "simulator3d"))
                                if os.path.isdir(os.path.join(REPO, "simulator3d", n)) and not n.startswith(".")) if os.path.isdir(os.path.join(REPO, "simulator3d")) else "–",
          "", "### simulator3d/scripts/", ""]
    s = os.path.join(REPO, "simulator3d", "scripts")
    for n in sorted(os.listdir(s)) if os.path.isdir(s) else []:
        if n.endswith(".gd"):
            L.append("- `%s` – %s" % (n, _kurz(_erste_zeile_kommentar(os.path.join(s, n))) or "–"))
    L.append("")
    return "\n".join(L)


def erzeugen():
    d = daten()
    kopf = ["# LANDKARTE – wo steht was in MoveEye", "",
            "_Automatisch erzeugt von `werkzeuge/landkarte.py` bei jedem Bau (`python3 werkzeuge/bauen.py`) – nicht von Hand ändern._", "",
            "Bearbeitet wird in `quelle/` (nie die gebaute Datei `webcam_bewegung_X_Y_Z.py`). Alle Teile sind zusammen *ein* "
            "Programm (gemeinsame Namen, keine Importe). Suchen: `grep -n \"def name\" quelle/*.py`. Regeln: `CLAUDE.md` "
            "(Pi-Claude: `CLAUDE_PI.md`), Regeln für die Teile und ihre Köpfe: `quelle/LIESMICH.md`, nach Thema: `quelle/THEMEN.md`.", "",
            "Inhalt: **Abläufe** (Start, Alarm / Push, Update, Web / Seiten, Einstellungen, Selbsttest) · **Ketten** (wer überschreibt "
            "wen) · **Listen zum Eintragen** (ROUTE_HOOKS, PAGE_FILTERS, CFG_MIGRATIONS, TEXT_CHOICE_HOOKS, TEXT_CHOICE_FILTERS, ROLE_HOOKS) · **quelle/** (jeder Teil) · Kurzübersicht games/, werkzeuge/, simulator3d/.", ""]
    ht = haken_text(d)
    return "\n".join(kopf) + "\n" + ablaeufe_text(d) + "\n" + ketten_text(d) + "\n" + (ht + "\n" if ht else "") + quelle_teil() + "\n" + TRENNER + "\n\n" + uebersicht()


def _teile_von(text):
    i = text.find(TRENNER)
    return (text, "") if i < 0 else (text[:i], text[i:])


def _streng(text):
    """the strict part: without the lines that come from werkzeuge/ (LOCKER)"""
    return "\n".join(z for z in text.split("\n") if not z.startswith(LOCKER))


# ---- quelle/THEMEN.md ---------------------------------------------------------------------------------------------------
def themen_beschreibung():
    """{theme: description} from the head of werkzeuge/ci_tests.txt («#   name   text   name2   text2»)"""
    out = {}
    ci = _ci_module()
    if ci is None or not os.path.isfile(ci[1].LISTE):
        return out
    bekannt = set(ci[1].THEMEN)
    for z in _lesen(ci[1].LISTE).split("\n"):
        if not z.startswith("#"):
            continue
        for m in re.finditer(r"(?:^#\s{2,}|\s{3,})([a-z][a-z-]+)\s{2,}(.+?)(?=\s{3,}[a-z][a-z-]+\s{2,}|$)", z):
            if m.group(1) in bekannt and m.group(1) not in out:
                out[m.group(1)] = m.group(2).strip()
    return out


def _einstieg(d, n):
    a = d["A"][n]
    v = a["kopf"].get("Einstieg", "")
    if v and v != "–":
        return v
    if a["routen"]:
        return "Routen " + _liste(a["routen"], 3)
    return ""


def _teil_zeile(d, n):
    a = d["A"][n]
    s = "- `%s` – %s" % (n, _kurz(a["thema"] or "–", 150))
    e = _einstieg(d, n)
    if e:
        s += " · Einstieg: " + _kurz(e, 120)
    return s


def themen_erzeugen():
    d = daten()
    namen = d["namen"]
    beschr = themen_beschreibung()
    tests = ci_testliste()
    L = ["# THEMEN – MoveEye nach Thema", "",
         "_Automatisch erzeugt von `werkzeuge/landkarte.py` bei jedem Bau – nicht von Hand ändern._", "",
         "Die Themen sind die des CI (`werkzeuge/ci_auswahl.py`: `KERN_QUELLE`, `THEMA_WORT` nach den Wörtern im Teil-Namen; "
         "`werkzeuge/ci_tests.txt`: Themen der Tests). Ein Teil kann mehrere Themen haben; eine Änderung an ihm lässt auf einem "
         "Arbeitszweig die Tests seiner Themen laufen (dazu immer «basis»). Mehr pro Teil (Funktionen, Routen, wer überschreibt wen, "
         "Tests): `LANDKARTE.md`. «Einstieg» kommt aus dem Kopf des Teils (sonst seine Routen).", ""]
    if not d["themen"]:
        L += ["_(ohne werkzeuge/ci_auswahl.py – keine Zuordnung)_", ""]
        L += [_teil_zeile(d, n) for n in namen] + [""]
        return "\n".join(L)
    je = {}
    for n in namen:
        for th in d["themen"][n]:
            je.setdefault(th, []).append(n)
    kern = [n for n in namen if d["themen"][n] == ["alle (Kern)"]]
    ohne = [n for n in namen if d["themen"][n] == ["alle (keine sichere Zuordnung)"]]
    reihe = [th for th in (_ci_module()[1].THEMEN if _ci_module() else []) if th in je] + sorted(th for th in je if th not in beschr and not th.startswith("alle"))
    reihe = list(dict.fromkeys(reihe))
    L += ["## Übersicht", "", "| Thema | Teile | Tests im CI |", "|---|---:|---:|",
          "| Kern (jede Änderung = alle Tests) | %d | alle |" % len(kern)]
    for th in reihe:
        L.append("| [%s](#thema-%s) – %s | %d | %d |" % (th, th, beschr.get(th, ""), len(je[th]), sum(1 for t in tests if th in t["themen"] and t["gruppe"] != "hand")))
    L.append("| Ohne sichere Zuordnung (= alle Tests) | %d | alle |" % len(ohne))
    L += ["", "## Kern", "", "Von sehr vielen Teilen gebraucht oder Rahmen des Programms: eine Änderung lässt **alle** Tests laufen.", ""]
    L += [_teil_zeile(d, n) for n in kern] + [""]
    for th in reihe:
        L += ["## Thema %s" % th, "", beschr.get(th, "") or "–", ""]
        if th == "programm":
            L.append("Alle %d Teile ausser «Kern» und «Ohne sichere Zuordnung» (Liste: die anderen Themen). Nur dieses Thema:" % len(je[th]))
            L += [""] + [_teil_zeile(d, n) for n in je[th] if d["themen"][n] == ["programm"]]
        else:
            L += ["Teile (%d):" % len(je[th]), ""] + [_teil_zeile(d, n) for n in je[th]]
        tt = [t for t in tests if th in t["themen"]]
        if tt:
            L += ["", "Tests (`werkzeuge/ci_tests.txt`, Thema %s):" % th, ""]
            for t in tt:
                f = [m.group(1) for m in _TESTNAME.finditer(t["befehl"])]
                L.append("- %s (%s) – %s" % (", ".join("`werkzeuge/%s`" % x for x in f) or "`%s`" % _kurz(t["befehl"], 80),
                                             "von Hand" if t["gruppe"] == "hand" else "Gruppe " + t["gruppe"], _kurz(t["name"], 140)))
        L.append("")
    L += ["## Ohne sichere Zuordnung", "", "Kein Wort des Namens ist in `THEMA_WORT`: eine Änderung lässt **alle** Tests laufen "
          "(ein passendes Wort in `werkzeuge/ci_auswahl.py` eintragen macht es schneller).", ""]
    L += [_teil_zeile(d, n) for n in ohne] + [""]
    return "\n".join(L)


def _teile_in(text):
    return set(re.findall(r"^- `(\d{3}[a-z]*_[\w]+\.py)`", text, re.M))


# ---- heads: mandatory fields --------------------------------------------------------------------------------------------
def _namen_in(feld):
    """names in a head field «a (070), b.c (163); d» -> {a, b.c, d}"""
    if not feld or feld.strip() in ("–", "-"):
        return set()
    return {m.group(1) for m in re.finditer(r"`?([A-Za-z_][\w.]*)`?\s*(?:\(|,|;|$)", feld)}


def kopf_warnungen(d=None):
    """[text] - parts without all mandatory head fields, heads that no longer match the code"""
    d = d or daten()
    fehlt, falsch = [], []
    for n in d["namen"]:
        k = d["A"][n]["kopf"]
        miss = [f for f in KOPF_FELDER if f not in k]
        if miss and d["A"][n].get("erzeugt"):   # data parts written whole by a tool (639v, 639vb, 639vd, 639wb): no fields, the tool compares them exactly
            continue
        if miss:
            fehlt.append(n)
            continue
        ist = {key for key, _p, _a in ueberschreibt(d, n)}
        if _namen_in(k["Überschreibt"]) != ist:
            falsch.append("%s «Überschreibt» (Code: %s)" % (n, ", ".join(sorted(ist)) or "–"))
        st = {re.sub(r"^(Thread|Timer|atexit) `(.*)`$", r"\2", s) for s in d["A"][n]["startet"]}
        if _namen_in(k["Startet"]) != {s for s in st}:
            falsch.append("%s «Startet» (Code: %s)" % (n, ", ".join(sorted(st)) or "–"))
    out = []
    if fehlt:
        out.append("%d Teile ohne alle Kopf-Pflichtfelder (%s), z. B. %s" % (len(fehlt), " · ".join(KOPF_FELDER), ", ".join(fehlt[:5])))
    for f in falsch:
        out.append("Kopf passt nicht mehr: " + f)
    return out


def genannte_tests(d=None):
    """[(where, test name, exists)] - every test a head, quelle/LIESMICH.md, CLAUDE.md, CLAUDE_PI.md or docs/regeln/*.md names"""
    d = d or daten()
    alle = set()
    for root, _dirs, files in os.walk(HIER):
        alle.update(files)
    selbst = {s for n in d["namen"] for s in d["A"][n]["selftests"]}
    out = []
    for n in d["namen"]:
        v = d["A"][n]["kopf"].get("Tests", "")
        for m in _TESTNAME.finditer(v):
            out.append(("quelle/" + n, m.group(1), m.group(1) in alle))
        for s in re.findall(r"\b(\w+_selftest)\b", v):
            out.append(("quelle/" + n, s, s in selbst))
    regeln = os.path.join(REPO, "docs", "regeln")             # the details of CLAUDE.md (12.12.2026)
    extra = sorted("docs/regeln/" + x for x in os.listdir(regeln) if x.endswith(".md")) if os.path.isdir(regeln) else []
    for f in ["quelle/LIESMICH.md", "CLAUDE.md", "CLAUDE_PI.md"] + extra:
        p = os.path.join(REPO, f)
        if os.path.isfile(p):
            for m in _TESTNAME.finditer(_lesen(p)):
                out.append((f, m.group(1), m.group(1) in alle))
    return out


def kopf_vorschlag(d, n):
    """the mandatory fields of a part, from the code (a proposal: Einstieg / Entscheide are checked by hand)"""
    a = d["A"][n]
    th = d["themen"].get(n) or ["–"]
    ue = ueberschreibt(d, n)
    st = [re.sub(r"^(Thread|Timer|atexit) `(.*)`$", r"\2", s) for s in a["startet"]]
    t = d["tests"][n]
    tests = ["werkzeuge/" + x for x in t["dateien"][:6]] + [f for f, _p in t["selbst"][:4]]
    return {"Thema": ", ".join(th), "Einstieg": a["kopf"].get("Einstieg", ""),
            "Überschreibt": ", ".join("%s (%s)" % (k, d["kurz"][p]) for k, p, _a in ue) or "–",
            "Startet": ", ".join(st) or "–", "Tests": ", ".join(tests) or "–", "Entscheide": a["kopf"].get("Entscheide", "")}


# ---- write / check --------------------------------------------------------------------------------------------------
def _schreib(p, neu):
    try:
        alt = _lesen(p)
    except OSError:
        alt = None
    if alt != neu:
        with open(p, "w", encoding="utf-8", newline="") as f:
            f.write(neu)
        return True
    return False


def schreiben(nur_pruefen=False, still=False):
    """(ok, text) - nur_pruefen: compare only; the strict part must match, everything from werkzeuge/ only gives a hint"""
    _CACHE.clear()
    neu = erzeugen()
    tneu = themen_erzeugen()
    p, tp = os.path.join(REPO, DATEI), os.path.join(REPO, THEMEN_DATEI)
    warn = ["WARNUNG: " + w for w in kopf_warnungen()]
    if nur_pruefen:
        try:
            alt = _lesen(p)
        except OSError:
            return False, "FEHLT: %s – python3 werkzeuge/bauen.py (oder werkzeuge/landkarte.py) laufen lassen" % DATEI
        try:
            talt = _lesen(tp)
        except OSError:
            return False, "FEHLT: %s – python3 werkzeuge/bauen.py (oder werkzeuge/landkarte.py) laufen lassen" % THEMEN_DATEI
        a1, a2 = _teile_von(alt)
        n1, n2 = _teile_von(neu)
        if _streng(a1) != _streng(n1):
            return False, "UNTERSCHIED: %s passt nicht zu quelle/ – python3 werkzeuge/bauen.py laufen lassen und LANDKARTE.md mitcommitten" % DATEI
        if _teile_in(talt) != _teile_in(tneu):
            return False, "UNTERSCHIED: %s nennt nicht genau die Teile von quelle/ – python3 werkzeuge/bauen.py laufen lassen und mitcommitten" % THEMEN_DATEI
        msg = []
        if a1 != n1:
            msg.append("Hinweis: %s – Themen / Tests (aus werkzeuge/) sind veraltet; beim nächsten Bau neu" % DATEI)
        if a2 != n2:
            msg.append("Hinweis: %s – die Kurzübersicht (games/, werkzeuge/, simulator3d/) ist veraltet; beim nächsten Bau neu" % DATEI)
        if talt != tneu:
            msg.append("Hinweis: %s – Zuordnung / Tests (aus werkzeuge/) veraltet; beim nächsten Bau neu" % THEMEN_DATEI)
        return True, "\n".join((msg or ["ok: %s und %s aktuell" % (DATEI, THEMEN_DATEI)]) + warn)
    w1, w2 = _schreib(p, neu), _schreib(tp, tneu)
    return True, "\n".join(["Landkarte: %s %s (%d KB), %s %s" % (DATEI, "neu geschrieben" if w1 else "unverändert", len(neu.encode()) // 1024,
                                                                  THEMEN_DATEI, "neu geschrieben" if w2 else "unverändert")] + warn)


def koepfe(von, bis):
    d = daten()
    for n in d["namen"]:
        if von <= nummer(n)[:3] <= bis:
            v = kopf_vorschlag(d, n)
            print(n)
            for f in KOPF_FELDER:
                print("#@ %s: %s" % (f, v[f]))


def main():
    a = sys.argv[1:]
    if "--koepfe" in a:
        i = a.index("--koepfe")
        koepfe(a[i + 1], a[i + 2])
        return 0
    ok_, msg = schreiben(nur_pruefen="--pruefen" in a)
    print(msg)
    return 0 if ok_ else 1


if __name__ == "__main__":
    sys.exit(main())
