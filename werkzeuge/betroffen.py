#!/usr/bin/env python3
"""Welche Tests betrifft diese Änderung? – die betroffenen ZUERST, die grosse Prüfung einmal am Schluss (Besitzer 23.12.2026,
Fragebogen 11:33 bis 11:45: «Neue Reihenfolge»).

  python3 werkzeuge/betroffen.py                      # der Zweig gegenüber origin/main (auch noch nicht Committetes)
  python3 werkzeuge/betroffen.py --basis 1a2b3c4      # gegenüber einem Commit, z. B. dem letzten geprüften Stand
  python3 werkzeuge/betroffen.py --dateien a b c      # als wären genau diese Dateien geändert (ohne Textsuche in den Zeilen)
  python3 werkzeuge/betroffen.py --befehle            # nur die Befehle, zum lokalen Laufenlassen
  python3 werkzeuge/betroffen.py --warum ansichten    # nur Tests mit diesem Wort im Namen, mit allen Gründen
  python3 werkzeuge/betroffen.py --selbsttest
  python3 werkzeuge/vorlauf.py                        # GitHub lässt genau diese Tests laufen (Workflow «Vorlauf», vorlauf.yml)

Ersetzt nichts: der Vorlauf zählt nie für eine Veröffentlichung (eigener Workflow, release.py und ci_status.sh sehen ihn
nicht). MoveEye braucht weiter das volle CI.

Ein Test ist betroffen, wenn einer dieser Gründe zutrifft (steht bei jedem Test dabei):
  Test      er selbst oder eine Hilfsdatei, die er einbindet, ist geändert
  Datei     er nennt eine geänderte Datei beim Namen (auch Godot: res://scripts/x.gd)
  Teil      die Landkarte ordnet ihn einem geänderten Teil von quelle/ zu (Kopf «#@ Tests», «Teil 639x» im Test)
  Adresse   er ruft eine Adresse auf, die ein geänderter Teil bedient (/wandern/video, /api/folge …)
  Kennung   er benutzt eine id / Klasse / data-Kennung / Funktion aus einer geänderten Zeile
  Titel     er sucht einen Text, der in einer geänderten Zeile steht (sichtbare Titel, Knöpfe, Meldungen)
  Warteschlange  er räumt Rundgang / «Neu in dieser Version» selbst weg, und deren Zeitpunkt ist geändert (639zzs, 639zzsa)
  Quelltext er liest alle Teile von quelle/ (stille Fehler, gleiche Seiten …)
  Rundgang  er geht durch viele Seiten (tote Links, Sprachen, Schliessen-Knopf …) und eine Seite ist geändert
  Thema     nur wo die Textsuche nicht greift (Spiele, USB, HP, Karten-Daten, Modelle …): Themen wie ci_auswahl.py
Zu allgemeine Kennungen und Titel (in mehr als HAEUFIG Tests) zählen nicht; die Liste nennt sie, damit nichts still wegfällt.
"""
import argparse
import ast
import fnmatch
import glob
import json
import os
import re
import subprocess
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import ci_auswahl  # noqa: E402
import ci_lauf  # noqa: E402

HAEUFIG = 12                  # a word of a changed line that more tests than this contain says nothing about one test
WARTESCHLANGE = ("quelle/639zzs_erststart.py", "quelle/639zzsa_neu_fenster_web.py")   # which window opens when, on every main page
FENSTER_WEG = re.compile(r"g2-ov|g2-bub|\.nws")          # a test that clears these windows away itself depends on their moment
RUNDGANG_AB = 14              # a test that opens at least so many different pages goes «through everything»
# built / generated files: they change with every change and never say which test is meant
GEBAUT = ["webcam_bewegung_*.py", "moveeye_daten_*.zip", "LANDKARTE.md", "quelle/THEMEN.md", "versions.json",
          "simulator3d/version.json", "quelle/000_kopf_aenderungen.py"]
# always part of a pre-run (seconds, and they catch what every branch can get wrong)
IMMER = ["werkzeuge/bauen.py --pruefen", "werkzeuge/ci_auswahl.py --selbsttest", "werkzeuge/geheimnis_scan.py",
         "werkzeuge/landkarte_test.py"]
# files whose change can move everything: the text search cannot tell - every test that starts MoveEye would be meant
OHNE_AUSSAGE = ["quelle/010_*", "quelle/012_*"]

ADRESSE = re.compile(r"""["'`(= ](/[a-z][A-Za-z0-9_\-]*(?:/[A-Za-z0-9_\-.]+)*)""")
ROUTE = re.compile(r"""\.route\(\s*["']([^"'<]+)|add_url_rule\(\s*["']([^"'<]+)|ROUTE_HOOKS[^\n]*["'](/[^"'<]+)""")
KENNUNG = [re.compile(p) for p in (
    r"""\bid\s*=\s*\\?["']([A-Za-z][\w-]{2,})""", r"""getElementById\(\\?["']([\w-]{3,})""", r"""["'`\s,>(]#([A-Za-z][\w-]{2,})""",
    r"""["'`\s,>(\w]\.([a-z][\w]*-[\w-]+)\b""", r"""\bclass(?:Name)?\s*=\s*\\?["']([^"'<>]{3,80})""", r"""\b(data-[a-z][\w-]+)""",
    r"""classList\.\w+\(\\?["']([\w-]{3,})""")]
NAME = [re.compile(p) for p in (r"^\s*(?:async\s+)?(?:def|class|func|function|signal)\s+([A-Za-z_]\w{4,})",
                                r"^([A-Z][A-Z0-9_]{4,})\s*[:=]", r"window\.([A-Za-z_]\w{4,})\s*=",
                                r"^\s*(?:const|var|static var)\s+([A-Za-z_]\w{5,})")]
TEXT = [re.compile(p) for p in (r""">\s*([^<>{}\\`"']{4,70}?)\s*<""", r'"((?:[^"\\]|\\.){4,90})"', r"'((?:[^'\\]|\\.){4,90})'")]
QUELLTEXT = re.compile(r"""quelle.{0,12}\*\.py|listdir\([^)]*quelle""")
WORT = re.compile(r"[A-Za-zÄÖÜäöüéèà]{3,}")


def git(*a, ok=False):
    r = subprocess.run(["git", "-C", REPO] + list(a), capture_output=True, text=True, errors="replace")
    if r.returncode and not ok:
        raise RuntimeError("git %s: %s" % (" ".join(a[:3]), r.stderr.strip()[-200:]))
    return r.stdout if r.returncode == 0 else ""


def lesen(pfad):
    try:
        with open(os.path.join(REPO, pfad), encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def ist_gebaut(p):
    return any(fnmatch.fnmatchcase(p, m) for m in GEBAUT)


# ---- the change ------------------------------------------------------------------------------------------------------------
def aenderung(basis):
    """({file: [changed lines, old and new]}, base commit) of the working tree against the merge base with «basis»"""
    mb = git("merge-base", basis, "HEAD", ok=True).strip() or git("rev-parse", basis).strip()
    namen = [x for x in git("diff", "--name-only", "--no-renames", mb).splitlines() if x]
    namen += [x for x in git("ls-files", "--others", "--exclude-standard").splitlines() if x]
    out = {n: [] for n in dict.fromkeys(namen)}
    text = [n for n in out if re.search(r"\.(py|gd|js|css|html|sh|md|txt|json|tscn|yml)$", n) and not ist_gebaut(n)]
    datei = None
    for i in range(0, len(text), 200):
        for ln in git("diff", "-U0", "--no-renames", mb, "--", *text[i:i + 200]).split("\n"):
            if ln.startswith("+++ b/") or ln.startswith("--- a/"):
                datei = ln[6:].rstrip("\t")
            elif ln.startswith("@@"):
                m = re.search(r"@@ .*? @@ ?(.*)", ln)            # git names the function around the hunk
                if m and m.group(1) and datei in out:
                    out[datei].append(m.group(1))
            elif ln[:1] in "+-" and datei in out and not ln.startswith(("+++", "---")):
                out[datei].append(ln[1:])
    return out, mb


# ---- the tests -------------------------------------------------------------------------------------------------------------
def inventar():
    """every test: {key, art («liste» | «gd»), t (line of ci_tests.txt), dateien, text}"""
    out = []
    for t in ci_lauf.lesen():
        dateien = list(dict.fromkeys(re.findall(r"(?:werkzeuge|druckstudio)/[\w./-]+\.(?:py|sh)", t["befehl"])))
        out.append({"key": t["befehl"], "art": "liste", "t": t, "dateien": dateien})
    for n in ci_auswahl.gd_tests():
        out.append({"key": n, "art": "gd", "t": None, "dateien": ["werkzeuge/%s.gd" % n] if n != "parse" else []})
    for x in out:
        hilfen = []
        for d in x["dateien"]:
            tx = lesen(d)
            for m in re.finditer(r"^\s*(?:from\s+(\w+)\s+import|import\s+([\w, ]+))", tx, re.M):
                for w in re.split(r"[,\s]+", m.group(1) or m.group(2)):
                    p = "werkzeuge/%s.py" % w
                    if w and os.path.isfile(os.path.join(REPO, p)):
                        hilfen.append(p)
            hilfen += [("werkzeuge/" + m) for m in re.findall(r"werkzeuge/(\w+\.gd)", tx) if d.endswith(".gd")]
        x["hilfen"] = [h for h in dict.fromkeys(hilfen) if h not in x["dateien"]]
        x["text"] = "\n".join(lesen(d) for d in x["dateien"])
        if x["art"] == "liste" and x["dateien"] and all(os.path.basename(d) in ("bauen.py", "versionen.py", "landkarte.py") for d in x["dateien"]):
            x["text"] = ""                                       # a tool as its own check: its source is no test text
        x["seiten"] = {a for a in ADRESSE.findall(x["text"]) if not a.startswith(("/api", "/tmp", "/home", "/usr", "/dev", "/proc", "/etc"))}
    return out


def kommentar(ln, datei):
    s = ln.strip()
    return not s or (s.startswith("#") and datei.endswith((".py", ".gd", ".sh", ".txt"))) or s.startswith(("//", "/*", "* "))


def woerter(datei, zeilen):
    """(ids / names, visible texts) of the changed lines of one file"""
    ken, tit = set(), set()
    for ln in zeilen:
        if kommentar(ln, datei) or len(ln) > 60000:
            continue
        for r in KENNUNG:
            for m in r.findall(ln):
                ken.update(w for w in m.split() if len(w) > 2)
        for r in NAME:
            ken.update(r.findall(ln))
        for r in TEXT:
            for m in r.findall(ln):
                m = m.strip()
                if (len(m) >= 9 or (" " in m and len(m) >= 5)) and WORT.search(m) and not re.fullmatch(r"[a-z0-9_\-./:#%;, ]*", m):
                    tit.add(m)
    return ken, tit


def schluss(wort):
    """regex: the word as a whole (ids may contain «-»)"""
    return re.compile(r"(?<![\w-])%s(?![\w-])" % re.escape(wort))


def betroffene(dateien, tests=None):
    """dateien {path: changed lines} -> ({key: [reasons]}, notes). Pure apart from reading the working tree."""
    tests = tests or inventar()
    gr = {x["key"]: [] for x in tests}
    hinweise = []

    def dazu(x, grund):
        if grund not in gr[x["key"]]:
            gr[x["key"]].append(grund)

    echte = [d for d in dateien if not ist_gebaut(d)]
    quelle = [d for d in echte if d.startswith("quelle/") and d.endswith(".py")]
    allg = []

    def suche(grund, wort, regex, grenze):
        """the tests whose text has this word - none when it is in too many of them (then it says nothing; noted)"""
        hit = [x for x in tests if wort in x["text"] and regex.search(x["text"])]
        if len(hit) > grenze:
            allg.append(wort)
            return
        for x in hit:
            dazu(x, "%s: %s" % (grund, wort[:50]))
    # 1 · the test itself, its helpers, files named in it
    for d in echte:
        name = os.path.basename(d)
        for x in tests:
            if d in x["dateien"]:
                dazu(x, "Test geändert")
            elif d in x["hilfen"]:
                dazu(x, "Test: Hilfsdatei %s" % name)
        if not re.search(r"(LIESMICH|README|CLAUDE)", name) and "." in name:
            suche("Datei", name, re.compile(r"(?<![\w-])%s(?![\w])" % re.escape(name)), HAEUFIG)
    # 2 · the map of the program: parts -> tests, addresses
    adressen = set()
    if quelle:
        try:
            import landkarte
            lt = landkarte.daten()["tests"]
        except Exception as e:                                   # the map cannot be made (a part does not parse): say so
            lt = {}
            hinweise.append("Landkarte nicht lesbar (%s) – Zuordnung über die Teile fehlt" % str(e)[:80])
        for d in quelle:
            n = os.path.basename(d)
            ziel = set((lt.get(n) or {}).get("dateien", []))
            for m in re.findall(r"^#@ Tests:(.*)$", lesen(d), re.M):
                ziel.update(os.path.basename(w) for w in re.findall(r"[\w/]+_test\.(?:py|gd|sh)", m))
            for x in tests:
                if any(os.path.basename(f) in ziel for f in x["dateien"]):
                    dazu(x, "Teil: %s" % n[:-3])
            for m in ROUTE.findall(lesen(d)):
                a = next(w for w in m if w).rstrip("/")
                if len(a) > 2:
                    adressen.add(a)
    for a in sorted(adressen):                                   # (/api/state, /tools … open half of all tests: no information)
        suche("Adresse", a, re.compile(r"%s(?![\w-])" % re.escape(a)), HAEUFIG)
    # 3 · words of the changed lines
    ken, tit = set(), set()
    for d in echte:
        if d.startswith(("quelle/", "simulator3d/scripts/", "games/", "simulator3d/ui_gemeinsam")) and d.endswith((".py", ".gd", ".js", ".json")):
            k, t = woerter(d, dateien[d])
            ken |= k; tit |= t
    alles = "\n".join(x["text"] for x in tests)
    for art, menge in (("Kennung", ken), ("Titel", tit)):
        for w in sorted(menge):
            if w not in alles:
                continue
            r = schluss(w) if art == "Kennung" else re.compile(re.escape(w))
            suche(art, w, r, HAEUFIG)
    if allg:
        hinweise.append("zu allgemein (in mehr als %d Tests, zählt nicht): %s" % (HAEUFIG, ", ".join(allg[:12]) + (" …" if len(allg) > 12 else "")))
    # 3b · when the windows of the queue open (news, tour): the tests that clear them away once and then tap (25.12.2026: four red ones)
    if any(d in WARTESCHLANGE for d in quelle):
        for x in tests:
            if FENSTER_WEG.search(x["text"]):
                dazu(x, "Warteschlange: räumt Fenster selbst weg")
    # 4 · tests that walk through many pages, as soon as something visible of a page changed
    sichtbar = [d for d in quelle if re.search(r"<\w+[ >]|_CSS|_JS|\bstyle\b|hx_register|class=", "\n".join(dateien[d]) or lesen(d))]
    if sichtbar:
        for x in tests:
            if len(x["seiten"]) >= RUNDGANG_AB and x["art"] == "liste" and x["t"]["gruppe"] not in ci_lauf.IMMER:
                dazu(x, "Rundgang: %d Seiten" % len(x["seiten"]))
    if quelle:                                                   # tests that read all of quelle/ (stille_fehler, tote_links …)
        for x in tests:
            if QUELLTEXT.search(x["text"]):
                dazu(x, "Quelltext: liest alle Teile")
    if "quelle/000_kopf_aenderungen.py" in dateien:              # the list of changes grows with every release and drops old lines
        suche("Teil", "Neuerung", re.compile("Neuerung"), HAEUFIG)
    # 5 · where text cannot tell: the themes of the CI (never «everything»)
    for d in echte:
        if d in quelle or re.search(r"_test\.(py|gd)$", d) or d.startswith("simulator3d/scripts/") or ci_auswahl.passt(d, ci_auswahl.CI_DATEIEN):
            continue
        th = ci_auswahl.themen_datei(d)
        if th is None:
            hinweise.append("%s: keine sichere Zuordnung – nur Tests, die sie nennen; das volle CI entscheidet" % d)
        for x in tests:
            tt = ci_auswahl.thema_gd(x["key"]) if x["art"] == "gd" else set(x["t"]["themen"]) - {"basis"}
            if th and th & tt:
                dazu(x, "Thema: %s" % ", ".join(sorted(th & tt)))
    if any(d.startswith("simulator3d/") and d.endswith((".gd", ".tscn")) for d in echte):
        for x in tests:
            if x["key"] == "parse":
                dazu(x, "Datei: Skripte des Simulators laden")
    for d in echte:
        if any(fnmatch.fnmatchcase(d, m) for m in OHNE_AUSSAGE):
            hinweise.append("%s: Grundlage von allem – der Vorlauf kann hier nur einen Teil zeigen" % d)
        if ci_auswahl.passt(d, ci_auswahl.CI_DATEIEN):
            hinweise.append("%s: das CI selbst – nur das volle CI prüft das ganz" % d)
    # 6 · always
    if echte:
        for x in tests:
            if any(i in x["key"] for i in IMMER):
                dazu(x, "immer")
    return {k: v for k, v in gr.items() if v}, hinweise


# ---- the pre-run on GitHub -------------------------------------------------------------------------------------------------
JOBS_WEB = 10                 # at most so many web jobs in a pre-run (the real CI may run beside it: ~20 places in all)


def entscheidung(gr, tests=None, kurz="", dateien=()):
    """the affected tests as a decision of ci_auswahl.py (same outputs, so ci.yml runs them with its own jobs): art «vorlauf»"""
    tests = tests or inventar()
    nur = [x for x in tests if x["key"] in gr]
    zeilen = [x["t"] for x in nur if x["art"] == "liste" and x["t"]["gruppe"] != "hand"]
    gd = [x["key"] for x in nur if x["art"] == "gd"]
    th = set().union(*[ci_auswahl.themen_datei(d) or set() for d in dateien if not d.startswith("quelle/")])   # (jobs without a test line)
    return ci_auswahl.entscheidung_nur([t["zeile"] for t in zeilen], gd, "vorlauf", kurz or "Vorlauf: %d betroffene Tests" % len(nur),
                                       "kein betroffener Test (betroffen.py)", hp="hp" in th, usb="usb" in th)


def minuten(gr, tests):
    s = 0.0
    for x in tests:
        if x["key"] in gr:
            s += ci_auswahl.gd_netto(x["key"]) if x["art"] == "gd" else ci_auswahl.test_sekunden(x["t"]) if x["t"]["gruppe"] != "hand" else 0
    return s / 60.0


def zeigen(gr, hinweise, tests, nur_wort="", alle_gruende=False):
    n_l = [x for x in tests if x["key"] in gr and x["art"] == "liste"]
    n_g = [x for x in tests if x["key"] in gr and x["art"] == "gd"]
    if nur_wort:
        n_l = [x for x in n_l if nur_wort in x["key"]]
        n_g = [x for x in n_g if nur_wort in x["key"]]
    letzte = None
    for x in n_l:
        g = x["t"]["gruppe"]
        if g != letzte:
            print("\n%s%s" % (g, "  (läuft nicht auf GitHub, von Hand)" if g == "hand" else ""))
            letzte = g
        r = gr[x["key"]]
        print("  %-52s %s" % (x["t"]["befehl"].replace("python3 ", "").replace("werkzeuge/", "")[:52],
                              " · ".join(r if alle_gruende or nur_wort else r[:3]) + ("" if alle_gruende or nur_wort or len(r) <= 3 else " (+%d)" % (len(r) - 3))))
    if n_g:
        print("\nGodot")
        for x in n_g:
            r = gr[x["key"]]
            print("  %-52s %s" % (x["key"], " · ".join(r if alle_gruende or nur_wort else r[:3]) + ("" if alle_gruende or nur_wort or len(r) <= 3 else " (+%d)" % (len(r) - 3))))
    print()
    for h in hinweise:
        print("Hinweis: " + h)
    e = entscheidung(gr, tests)
    print("%d von %d Tests betroffen (%d Godot), zusammen ~%.0f Min. Rechenzeit; auf GitHub geschätzt ~%.0f Min. Wanduhr (volles CI: ~%.0f)"
          % (len(gr), len(tests), len([x for x in tests if x["key"] in gr and x["art"] == "gd"]), minuten(gr, tests),
             ci_auswahl.schaetzen(e)[0], ci_auswahl.schaetzen(ci_auswahl.entscheiden("refs/heads/main"))[0]))


# ---- self-test -------------------------------------------------------------------------------------------------------------
def selbsttest():
    f = []
    T = inventar()
    hat = lambda gr, w: any(w in k for k in gr)

    def fall(was, dateien, soll=(), nie=(), hoechstens=None):
        gr, _h = betroffene(dateien, T)
        for w in soll:
            if not hat(gr, w):
                f.append("%s: %s fehlt" % (was, w))
        for w in nie:
            if hat(gr, w):
                f.append("%s: %s ist dabei (%s)" % (was, w, [v for k, v in gr.items() if w in k][0][:2]))
        if hoechstens is not None and len(gr) > hoechstens:
            f.append("%s: %d Tests (höchstens %d erwartet)" % (was, len(gr), hoechstens))
        return gr
    # a changed test = itself; a helper = the tests that import it
    fall("Test selbst", {"werkzeuge/ansichten_test.py": []}, ["ansichten_test.py"], ["wandern_highlights", "roboter_test"], 12)
    fall("Hilfsdatei", {"werkzeuge/bildstrom_test.py": []}, ["bildstrom_test.py", "ansichten_test.py"])
    fall("Godot-Test selbst", {"werkzeuge/kit_figur_test.gd": []}, ["kit_figur_test"], ["roboter_test", "ansichten_test"], 10)
    # a page: head of the part + address; a title that a test clicks; the tests that walk through all pages
    fall("Seite Tour-Video", {"quelle/639zzzzzzx_wandern_highlights.py": ['<div id="wh-hl" class="wh-tile">Highlights</div>']},
         ["wandern_highlights_test.py", "tote_links_test.py"], ["roboter_test"])
    g = fall("Kennung", {"quelle/540_web_einstellungen_seite.py": ['+ <span class="wh-tile">x</span>']}, ["wandern_highlights_test.py"])
    if not any("Kennung: wh-tile" in v for v in g.get(next((k for k in g if "wandern_highlights_test" in k), ""), [])):
        f.append("Kennung: Grund «Kennung: wh-tile» fehlt")
    fall("Warteschlange", {"quelle/639zzsa_neu_fenster_web.py": []}, ["kopf_scroll_test.py", "wetter_zoom_test.py", "wetter_vorhersage_test.py", "wetter_ch_test.py",
                                                                      "werkstatt_knoepfe_test.py", "erststart_test.py"], ["roboter_test"])
    # a script of the simulator: the tests that name it, not every Godot test
    g = fall("Simulator-Skript", {"simulator3d/scripts/kit_figur.gd": []}, ["parse"], [])
    if len([k for k in g if k.endswith("_test")]) > 60:
        f.append("Simulator-Skript: fast alle Godot-Tests")
    fall("Kapitel-Daten", {"simulator3d/scripts/kit_k2_daten.gd": []}, ["kit_figur_test"], ["werkstatt_solo"])
    # built files and texts alone: nothing but the checks that always run / nothing
    fall("gebaut", {"webcam_bewegung_9_9_9.py": [], "LANDKARTE.md": [], "versions.json": []}, [], ["_test"], 0)
    fall("Regeltext", {"docs/regeln/Testen_CI.md": ["Text"]}, ["bauen.py --pruefen"], ["ansichten_test", "roboter_test"], 12)
    fall("Spiel", {"games/wasnun/spiel.js": []}, ["spiele_test.py"], ["roboter_test"])
    # comments never count, common words neither
    k, t = woerter("quelle/x.py", ['# id="wh-hl"', '  x = "Ganz neuer Titel hier"', 'd = "a_b-c"', "<b id='neu-da'>Los geht es</b>"])
    if k != {"neu-da"} or t != {"Ganz neuer Titel hier", "Los geht es"}:
        f.append("woerter: %s / %s" % (sorted(k), sorted(t)))
    # the decision for GitHub: every affected test exactly once, nothing else, never an art that counts for a release
    gr, _ = betroffene({"werkzeuge/ansichten_test.py": [], "werkzeuge/kit_figur_test.gd": []}, T)
    e = entscheidung(gr, T)
    zeilen = {x["t"]["zeile"] for x in T if x["art"] == "liste" and x["key"] in gr and x["t"]["gruppe"] != "hand"}
    if set(e["nur"]) != zeilen or e["art"] != "vorlauf" or "live" not in e["gruppen"] or "kit_figur_test" not in " ".join(p["tests"] for p in e["pakete"]).split():
        f.append("entscheidung: %s" % {k: e[k] for k in ("nur", "art", "gruppen")})
    import release
    if any("vorlauf" in v for v in release.ZAEHLT.values()):
        f.append("release.py zählt einen Vorlauf")
    for x in f:
        print("FEHLER: " + x)
    print("betroffen Selbsttest: %s" % ("OK" if not f else "%d Fehler" % len(f)))
    return 1 if f else 0


def main():
    ap = argparse.ArgumentParser(description="Welche Tests betrifft diese Änderung?")
    ap.add_argument("--basis", default="origin/main")
    ap.add_argument("--dateien", nargs="*", default=None)
    ap.add_argument("--befehle", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--gruende", action="store_true", help="alle Gründe je Test")
    ap.add_argument("--warum", default="", metavar="WORT")
    ap.add_argument("--selbsttest", action="store_true")
    a = ap.parse_args()
    if a.selbsttest:
        return selbsttest()
    tests = inventar()
    if a.dateien is not None:
        dateien, mb = {d: [] for d in a.dateien}, ""
    else:
        dateien, mb = aenderung(a.basis)
    gr, hinweise = betroffene(dateien, tests)
    if a.json:
        print(json.dumps({"basis": mb, "tests": gr, "hinweise": hinweise}, ensure_ascii=False, indent=1))
        return 0
    if a.befehle:
        for x in tests:
            if x["key"] in gr:
                print(x["key"] if x["art"] == "liste" else
                      "cd simulator3d && godot --headless --path . %s" % ("--quit-after 30" if x["key"] == "parse" else "-s ../werkzeuge/%s.gd" % x["key"]))
        return 0
    print("%d Dateien geändert%s" % (len(dateien), " gegenüber %s (%s)" % (a.basis, mb[:10]) if mb else ""))
    zeigen(gr, hinweise, tests, a.warum, a.gruende)
    return 0


if __name__ == "__main__":
    sys.exit(main())
