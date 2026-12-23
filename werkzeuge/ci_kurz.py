#!/usr/bin/env python3
"""Zweite grosse Prüfung kurz (Besitzer 23.12.2026, Fragebogen 11:33 bis 11:45: «Doppelte grosse Prüfung kürzen», Sicherheit: «Kurz mit
gemeinsamen Tests: Grundprüfungen und alle Tests, in denen MoveEye und Simulator zusammenarbeiten»).

Der Fall: MoveEye hat sein grünes VOLLES CI (Commit G). Bevor sie veröffentlicht ist, kommt ein Simulator auf main; der Zweig mischt
main ein (Commit H) und müsste nochmals alles prüfen, obwohl an MoveEye nichts anders ist. Dann genügt ein kurzer Lauf (Art «kurz»).
Die ERSTE grosse Prüfung bleibt für jede MoveEye-Version Pflicht, der Nachtlauf prüft weiter alles.

Kurz nur, wenn ALLES davon stimmt, sonst alles (im Zweifel alles):
  1. G hat ein grünes volles CI (Art «voll», nicht «kurz») und ist ein Vorfahre von H, origin/main ist in H enthalten
  2. zwischen G und H hat sich nur geändert, was allein dem Simulator gehört (nur_simulator: eine Liste des Erlaubten, nicht des Verbotenen);
     eine gemeinsame Datei (GEMEINSAM) geändert = alles
  3. in versions.json ist nur der Block «sim» anders
  4. jede dieser Dateien ist gleich wie auf main: es ist der veröffentlichte Simulator, nichts Eigenes
Benutzt von ci_auswahl.py (GitHub) und release.py (prüft vor dem Veröffentlichen selber nochmals nach, mit git).

  python3 werkzeuge/ci_kurz.py --selbsttest
  python3 werkzeuge/ci_kurz.py G H                # lokal: ginge es kurz? (ohne zu prüfen, ob G grün ist)
"""
import fnmatch
import json
import os
import re
import subprocess
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

# DER SCHALTER. False = die Regel gilt noch nicht: auch das zweite Mal läuft alles. Auf True erst, wenn der Haupt-Chat die Freigabe
# des Besitzers für den Regel-Satz weitergeleitet hat (Briefkasten pruefungen/AN.md).
AN = False

# exchanged between MoveEye and the simulator, or built into MoveEye: a change here is never «only the simulator»
GEMEINSAM = ["simulator3d/ui_gemeinsam.json", "simulator3d/schnittstelle.json", "simulator3d/fehler_katalog.json",
             "simulator3d/project.godot",
             "simulator3d/inhalte/gehaeuse/*", "simulator3d/beilagen/*", "simulator3d/beilagen_linux/*", "simulator3d/pruefnaechte/*",
             "simulator3d/scripts/schnittstelle.gd", "simulator3d/scripts/abgleich.gd", "simulator3d/scripts/versionen.gd",
             "simulator3d/scripts/net.gd", "simulator3d/scripts/web_moveeye.gd", "simulator3d/scripts/mover_folge.gd",
             "simulator3d/scripts/padmap.gd", "simulator3d/scripts/werkstatt_daten.gd",
             "simulator3d/scripts/update.gd", "simulator3d/scripts/smalltv*.gd", "simulator3d/scripts/mikrofon.gd"]
# belongs to the simulator alone, but the self-test of MoveEye compares it with its own data: the self-test is one of the basic checks
# and those run whole in a short run too (UEBERGABE.md: text for the developer chat, claude_chat_wissen_test.py runs too)
GELESEN = ["simulator3d/i18n/texte.json", "simulator3d/export_presets.cfg", "simulator3d/scripts/mehr.gd", "simulator3d/scripts/bergtal_ei.gd",
           "simulator3d/UEBERGABE.md"]
# made from other files by the tools, checked by the basic checks (bauen.py --pruefen)
# (ci_dauer.json: measured times, only for the order of the tests)
ERZEUGT = ["LANDKARTE.md", "quelle/THEMEN.md", "werkzeuge/ci_dauer.json"]


def passt(p, muster):
    return any(fnmatch.fnmatchcase(p, m) for m in muster)


def test_laeuft_kurz(pfad):
    """a changed Python test is no reason for everything when it runs in the short run itself and no other test uses it"""
    import ci_lauf
    zeilen, _gd = gemeinsame_tests()
    r_ = re.compile(r"(?<![\w/])%s(?![\w.])" % re.escape(pfad))
    seine = [t for t in ci_lauf.lesen() if r_.search(t["befehl"]) and t["gruppe"] != "hand"]
    stamm = os.path.basename(pfad)[:-3]
    helfer = any(re.search(r"^\s*(?:from|import)\s+[\w, ]*\b%s\b" % re.escape(stamm), lesen(os.path.join(HIER, n)), re.M)
                 for n in os.listdir(HIER) if n.endswith(".py"))
    return bool(seine) and all(t["zeile"] in zeilen for t in seine) and not helfer


def nur_simulator(pfad, test_kurz=None):
    """True only for a file that belongs to the simulator alone"""
    if passt(pfad, GEMEINSAM):
        return False
    if pfad.startswith("simulator3d/") or pfad in ERZEUGT or pfad == "versions.json":      # (versions.json: its content is checked too)
        return True
    if re.fullmatch(r"werkzeuge/\w+\.gd", pfad):               # Godot tests and picture tools
        return True
    if re.fullmatch(r"werkzeuge/\w+_test\.py", pfad):
        return bool((test_kurz or test_laeuft_kurz)(pfad))
    return False


def nur_sim_block(alt, neu):
    """versions.json: nothing but the block «sim» differs (texts of both states)"""
    try:
        a, b = json.loads(alt), json.loads(neu)
        if not isinstance(a, dict) or not isinstance(b, dict) or not a.get("versions"):
            return False
        for k in ("sim", "generated"):                       # («generated» = time of signing)
            a.pop(k, None); b.pop(k, None)
        return a == b
    except (TypeError, ValueError):
        return False


def kurz_moeglich(geaendert, anders_als_main, versions_alt=None, versions_neu=None, test_kurz=None):
    """geaendert = files changed G..H (with old names of renames), anders_als_main = files of H that differ from main; None = not
    known. -> (True, reason) or (False, reason)"""
    if geaendert is None or anders_als_main is None:
        return False, "Vergleich nicht möglich"
    if not geaendert:
        return False, "nichts geändert seit der grossen Prüfung – das ist derselbe Inhalt"
    fremd = [d for d in geaendert if not nur_simulator(d, test_kurz)]
    if fremd:
        gem = [d for d in fremd if passt(d, GEMEINSAM)]
        return False, "%s geändert: %s%s" % ("gemeinsame Datei" if gem else "nicht nur der Simulator", ", ".join((gem or fremd)[:3]),
                                              " …" if len(gem or fremd) > 3 else "")
    if not any(d.startswith("simulator3d/") for d in geaendert):
        return False, "kein neuer Simulator, nur Beiwerk geändert"
    eigen = [d for d in geaendert if d in set(anders_als_main) and d not in ERZEUGT and d != "versions.json"]
    if eigen:
        return False, "nicht der veröffentlichte Simulator (anders als main): %s" % ", ".join(eigen[:3])
    if "versions.json" in geaendert and not nur_sim_block(versions_alt, versions_neu):
        return False, "versions.json: mehr als der Block «sim» geändert"
    return True, "seit der grossen Prüfung nur der veröffentlichte Simulator geändert (%d Dateien)" % len(geaendert)


# ---- which tests a short run has -------------------------------------------------------------------------------------------
# a Godot test works together with MoveEye when it reads something of MoveEye or something both share
GD_ZUSAMMEN = re.compile(r"quelle/|webcam_bewegung|ui_gemeinsam|schnittstelle|fehler_katalog|abgleich|mw_min|sim_min|mover_folge|smalltv|/info\b|folge_test")
PY_ZUSAMMEN = re.compile(r"""["']simulator3d["']|simulator3d/""")


def lesen(p):
    try:
        with open(p, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def gemeinsame_tests():
    """(lines of ci_tests.txt, Godot tests): all basic checks and every test in which MoveEye and the simulator work together"""
    import ci_auswahl
    import ci_lauf
    zeilen = []
    for t in ci_lauf.lesen():
        if t["gruppe"] == "hand":
            continue
        text = "\n".join(lesen(os.path.join(REPO, d)) for d in re.findall(r"werkzeuge/[\w./-]+\.py", t["befehl"]))
        if t["gruppe"] in ci_lauf.IMMER or t["gruppe"] == "simlive" or "simulator" in t["themen"] or PY_ZUSAMMEN.search(text):
            zeilen.append(t["zeile"])
    gd = [n for n in ci_auswahl.gd_tests() if n == "parse" or GD_ZUSAMMEN.search(lesen(os.path.join(HIER, n + ".gd")))]
    return zeilen, gd


# ---- with git (release.py, by hand) ---------------------------------------------------------------------------------------
def git(root, *a):
    r = subprocess.run(["git", "-C", root] + list(a), capture_output=True, text=True, errors="replace")
    return r.stdout if r.returncode == 0 else None


def pruefen_git(g, h, main="origin/main", root=REPO, test_kurz=None):
    """the conditions 1 (without the CI of G) to 4 with git, for release.py -> (bool, reason)"""
    for vor, was in ((g, "die grosse Prüfung %s" % g[:10]), (main, "main")):
        if git(root, "merge-base", "--is-ancestor", vor, h) is None:
            return False, "%s ist nicht in diesem Commit enthalten" % was
    ge = git(root, "diff", "--name-only", "--no-renames", g, h)
    am = git(root, "diff", "--name-only", "--no-renames", main, h)
    return kurz_moeglich(None if ge is None else ge.splitlines(), None if am is None else am.splitlines(),
                         git(root, "show", g + ":versions.json"), git(root, "show", h + ":versions.json"), test_kurz)


# ---- self-test -------------------------------------------------------------------------------------------------------------
def selbsttest():
    import ci_auswahl
    f = []
    V1 = json.dumps({"app": "x", "versions": [{"version": "5.24.0"}], "sim": {"ver": "1"}})
    V2 = json.dumps({"app": "x", "versions": [{"version": "5.24.0"}], "sim": {"ver": "2"}})
    V3 = json.dumps({"app": "x", "versions": [{"version": "5.24.1"}], "sim": {"ver": "2"}})
    tt = lambda p: p == "werkzeuge/sim_wahl_test.py"
    sim = ["simulator3d/scripts/main.gd", "simulator3d/version.json", "versions.json", "LANDKARTE.md", "werkzeuge/kit_k7_test.gd"]

    def fall(was, soll, geaendert, anders=("quelle/010_grundlagen.py", "LANDKARTE.md"), alt=V1, neu=V2):
        k, grund = kurz_moeglich(geaendert, anders, alt, neu, tt)
        if k != soll:
            f.append("%s: %s (%s)" % (was, "kurz" if k else "alles", grund))
    fall("nur Simulator", True, sim)
    fall("Texte des Simulators", True, sim + ["simulator3d/i18n/texte.json", "simulator3d/export_presets.cfg"])
    fall("Simulator + sein Python-Test", True, sim + ["werkzeuge/sim_wahl_test.py"])
    # counterexamples: everything
    for g in ("simulator3d/ui_gemeinsam.json", "simulator3d/schnittstelle.json", "simulator3d/fehler_katalog.json",
              "simulator3d/scripts/abgleich.gd", "simulator3d/inhalte/gehaeuse/v6.json", "simulator3d/beilagen/ps5_bruecke/a.py"):
        fall("gemeinsame Datei " + g, False, sim + [g])
    for g in ("quelle/010_grundlagen.py", "webcam_bewegung_5_25_0.py", "moveeye_daten_5_25_0.zip", "werkzeuge/ansichten_test.py",
              "werkzeuge/gemischt_test.py", "werkzeuge/unbekannt_test.py", "werkzeuge/bauen.py", "werkzeuge/ci_tests.txt",
              ".github/workflows/ci.yml", "hardware/gehaeuse/bau.json", "games/x.js", "docs/Sensoren.md", "vorstufe.json", "neue_datei"):
        fall("dazu " + g, False, sim + [g])
    fall("Simulator anders als main", False, sim, ["simulator3d/scripts/main.gd"])
    fall("versions.json: auch MoveEye", False, sim, neu=V3)
    fall("versions.json unlesbar", False, sim, neu="{")
    fall("versions.json fehlt", False, sim, neu=None)
    fall("Vergleich unbekannt", False, None)
    fall("main unbekannt", False, sim, None)
    fall("nichts geändert", False, [])
    fall("nur Beiwerk", False, ["LANDKARTE.md", "werkzeuge/kit_k7_test.gd"])
    if not test_laeuft_kurz("werkzeuge/sim_wahl_test.py") or not test_laeuft_kurz("werkzeuge/folge_mir_sim_test.py") or \
            any(test_laeuft_kurz("werkzeuge/" + x) for x in ("ansichten_test.py", "karten_test.py", "gibt_es_nicht_test.py")):
        f.append("test_laeuft_kurz falsch")
    # the tests of a short run
    z, gd = gemeinsame_tests()
    T = ci_auswahl.tests_liste()
    import ci_lauf
    fehlt = [t["name"][:40] for t in T if (t["gruppe"] in ci_lauf.IMMER + ["simlive"] or ("simulator" in t["themen"] and t["gruppe"] != "hand")) and t["zeile"] not in z]
    if fehlt:
        f.append("kurzer Lauf ohne: %s" % fehlt[:4])
    namen = " ".join(t["befehl"] for t in T if t["zeile"] in z)
    if "--self-test" not in namen or "claude_chat_wissen_test.py" not in namen:
        f.append("kurzer Lauf ohne Selbsttest / claude_chat_wissen_test (GELESEN braucht sie)")
    if not {"parse", "ui_gemeinsam_test", "folge_mir_test", "sim_anhang_test"} <= set(gd):
        f.append("kurzer Lauf: Godot-Tests %s" % gd)
    # every file of the simulator that MoveEye reads or builds in is in GEMEINSAM (a new link must not slip through). Checked where
    # quelle/ is there (basis; the job «Auswahl» has only werkzeuge/)
    q = os.path.join(REPO, "quelle")
    if os.path.isdir(q):
        for n in sorted(os.listdir(q)):
            for m in re.findall(r'"simulator3d"((?:,\s*"[^"]+")+)', lesen(os.path.join(q, n))) if n.endswith(".py") else []:
                p = "/".join(["simulator3d"] + re.findall(r'"([^"]+)"', m))
                if "." in os.path.basename(p) and p != "simulator3d/version.json" and not passt(p, GEMEINSAM + GELESEN):
                    f.append("quelle/%s liest %s – gehört in GEMEINSAM (oder, nur im Selbsttest, in GELESEN)" % (n, p))
    for x in f:
        print("FEHLER: " + x)
    print("ci_kurz Selbsttest: %s (Schalter: %s, kurzer Lauf: %d Tests + %d Godot)" % ("OK" if not f else "%d Fehler" % len(f), "an" if AN else "aus", len(z), len(gd)))
    return 1 if f else 0


if __name__ == "__main__":
    if sys.argv[1:2] == ["--selbsttest"]:
        sys.exit(selbsttest())
    if len(sys.argv) == 3:
        ok_, grund_ = pruefen_git(sys.argv[1], sys.argv[2])
        print("%s: %s%s" % ("kurz möglich" if ok_ else "alles", grund_, "" if AN else " (Schalter aus: es läuft trotzdem alles)"))
        sys.exit(0 if ok_ else 1)
    print(__doc__)
    sys.exit(2)
