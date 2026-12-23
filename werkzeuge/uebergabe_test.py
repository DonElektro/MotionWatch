#!/usr/bin/env python3
"""Übergaben («Handshakes») – Tests, die je eine Schwachstelle nachstellen (Auftrag des Besitzers 07.12.2026,
Bericht: docs/Uebergaben_Pruefung.md). Nur Standardbibliothek + git, alles in Wegwerf-Ordnern, kein Netz (ausser --netz).

  python3 werkzeuge/uebergabe_test.py                 # alle Fälle
  python3 werkzeuge/uebergabe_test.py --nur E1,R3     # nur diese
  python3 werkzeuge/uebergabe_test.py --liste         # Fälle zeigen
  python3 werkzeuge/uebergabe_test.py --netz          # dazu S1 (Branch-Schutz von main über gh api)

Jeder Fall prüft das GEWÜNSCHTE Verhalten. «SCHWACHSTELLE» = der Fall ist heute nachgestellt (rot), «ok» = abgesichert.
Exit 1, solange eine Schwachstelle besteht – darum in ci_tests.txt unter «hand», bis die Pakete aus dem Bericht behoben
sind; dann den Fall hier grün sehen und die Zeile in eine Gruppe schieben.
"""
import argparse
import hashlib
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import contextlib

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
FAELLE = []


def fall(kurz, titel):
    def deko(fn):
        FAELLE.append((kurz, titel, fn))
        return fn
    return deko


def run(cmd, cwd=None, env=None, ok=True, timeout=None):
    try:
        r = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired as e:                    # a hanging tool is a finding, not a hanging test
        return subprocess.CompletedProcess(cmd, 124, (e.stdout or b"").decode("utf-8", "replace") if isinstance(e.stdout, bytes)
                                           else (e.stdout or ""), "Zeitgrenze %ss" % timeout)
    if ok and r.returncode != 0:
        raise RuntimeError("%s: %s" % (" ".join(cmd), (r.stdout + r.stderr).strip()[-400:]))
    return r


def git(cwd, *a, ok=True):
    return run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "-c", "commit.gpgsign=false",
                "-c", "init.defaultBranch=main"] + list(a), cwd=cwd, ok=ok)


def schreiben(pfad, text):
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with open(pfad, "w", encoding="utf-8") as f:
        f.write(text)


def lesen(pfad):
    with open(pfad, encoding="utf-8") as f:
        return f.read()


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def neuester_programm():
    m = re.compile(r"^webcam_bewegung_(\d+)_(\d+)_(\d+)\.py$")
    best = max(((tuple(int(x) for x in mm.groups()), n) for n in os.listdir(REPO) for mm in [m.match(n)] if mm), default=None)
    return best[1] if best else ""


# ------------------------------------------------------------------ Einsendung (Pi -> Koordinator / Kette)
NOTIZ = """# Einsendung: auftrag-{name}

- **Was:** Ergebnis des Auftrags «Test» (`auftraege/{name}/auftrag.md`), bearbeitet von Claude Code auf dem Pi
- **Grundlage:** MoveEye 0.0.0 · Entwickler-Kopie auf Commit {base} (07.12.2026 10:00)
- **Ergebnis:** {ergebnis}
- **Wunsch an Claude:** prüfen, CI laufen lassen, nach Freigabe des Besitzers übernehmen

## Bericht von Claude Code

{bericht}
"""


class Einsendungs_Welt:
    """origin (bare) mit main; ein Pi-Klon schickt Einsendungen (Zweig einsendung/<datum>_auftrag-<name>, Dateien unter eingang/…);
    «arbeit» ist der Arbeitsordner, in dem werkzeuge/einsendung_holen.py läuft (eine Kopie des echten Werkzeugs)"""

    def __init__(self, tmp):
        self.tmp = tmp
        self.origin = os.path.join(tmp, "origin.git")
        git(tmp, "init", "-q", "--bare", self.origin)
        self.main = os.path.join(tmp, "main")
        git(tmp, "clone", "-q", self.origin, self.main)
        git(self.main, "checkout", "-q", "-b", "main")
        zeilen = "".join("zeile %d\n" % i for i in range(1, 21))
        schreiben(os.path.join(self.main, "quelle/x.py"), zeilen)
        schreiben(os.path.join(self.main, "quelle/alt.py"), "alt\n")
        git(self.main, "add", "-A")
        git(self.main, "commit", "-q", "-m", "Grundlage")
        git(self.main, "push", "-q", "origin", "main")
        self.base = git(self.main, "rev-parse", "HEAD").stdout.strip()

    def einsendung(self, name, dateien, ergebnis="fertig", bericht="Alles erledigt.", ohne_grundlage=False, grundlage_zeile=None,
                   extra=None, basis=None):
        """ein Zweig ab der Grundlage mit eingang/2026-12-07_auftrag-<name>/… (wie der Pi ihn hochlädt); grundlage_zeile: eigene
        Zeile «- **Grundlage:** …» ({sha} = kurzer Commit); extra: weitere Dateien im Zweig (z. B. eingang/_vorlage/notiz.md,
        auftraege/erledigt/<name>/auftrag.md); basis: Commit, ab dem der Pi gearbeitet hat (sonst die Grundlage)"""
        pi = os.path.join(self.tmp, "pi-" + name)
        git(self.tmp, "clone", "-q", self.origin, pi)
        b = basis or self.base
        git(pi, "checkout", "-q", "-b", "e", b)
        pre = "eingang/2026-12-07_auftrag-%s/" % name
        for rel, text in dateien.items():
            schreiben(os.path.join(pi, pre + rel), text)
        for rel, text in (extra or {}).items():
            schreiben(os.path.join(pi, rel), text)
        nz = NOTIZ.format(name=name, base=b[:7], ergebnis=ergebnis, bericht=bericht)
        if grundlage_zeile is not None:
            nz = re.sub(r"(?m)^- \*\*Grundlage:\*\*.*$", lambda _m: grundlage_zeile.format(sha=b[:7]), nz)
        if ohne_grundlage:
            nz = re.sub(r"(?m)^- \*\*Grundlage:\*\*.*\n", "", nz)
        schreiben(os.path.join(pi, pre + "notiz.md"), nz)
        git(pi, "add", "-A")
        git(pi, "commit", "-q", "-m", "Einsendung " + name)
        git(pi, "push", "-q", "origin", "HEAD:refs/heads/einsendung/2026-12-07_auftrag-" + name)

    def main_aendern(self, aenderung):
        aenderung(self.main)
        git(self.main, "add", "-A")
        git(self.main, "commit", "-q", "-m", "parallel auf main")
        git(self.main, "push", "-q", "origin", "main")

    def holen(self, name, *mehr):
        self.n_holen = getattr(self, "n_holen", 0) + 1
        arbeit = os.path.join(self.tmp, "arbeit-%d-%s" % (self.n_holen, name.replace("/", "_")))
        git(self.tmp, "clone", "-q", self.origin, arbeit)
        os.makedirs(os.path.join(arbeit, "werkzeuge"), exist_ok=True)
        shutil.copy(os.path.join(HIER, "einsendung_holen.py"), os.path.join(arbeit, "werkzeuge", "einsendung_holen.py"))
        r = run([sys.executable, "-I", os.path.join(arbeit, "werkzeuge", "einsendung_holen.py"), name] + list(mehr), cwd=arbeit, ok=False)
        return arbeit, r


@fall("E1", "einsendung_holen: parallele Änderung auf main bleibt erhalten (3-Wege mit der Grundlage statt ganze Datei)")
def e1(tmp):
    w = Einsendungs_Welt(tmp)
    pi_text = lesen(os.path.join(w.main, "quelle/x.py")).replace("zeile 3\n", "zeile 3 PI\n")
    w.einsendung("e1", {"quelle/x.py": pi_text})

    def parallel(d):                                        # nach der Grundlage: ein anderer Helfer ändert Zeile 18
        p = os.path.join(d, "quelle/x.py")
        schreiben(p, lesen(p).replace("zeile 18\n", "zeile 18 MAIN\n"))
    w.main_aendern(parallel)
    arbeit, r = w.holen("e1")
    if r.returncode != 0:
        return None, "einsendung_holen Exit %d: %s" % (r.returncode, r.stdout.strip()[-200:])
    t = lesen(os.path.join(arbeit, "quelle/x.py"))
    if "zeile 3 PI" in t and "zeile 18 MAIN" in t:
        return False, "beide Änderungen da"
    return True, "die parallele Änderung «zeile 18 MAIN» ist weg (Datei ganz überschrieben, Grundlage %s nicht benutzt)" % w.base[:7]


@fall("E2", "einsendung_holen: eine auf main inzwischen gelöschte Datei kommt nicht still zurück")
def e2(tmp):
    w = Einsendungs_Welt(tmp)
    w.einsendung("e2", {"quelle/alt.py": "alt, vom Pi geändert\n"})
    w.main_aendern(lambda d: os.remove(os.path.join(d, "quelle/alt.py")))
    arbeit, r = w.holen("e2")
    da = os.path.isfile(os.path.join(arbeit, "quelle/alt.py"))
    if da and r.returncode == 0 and "gelöscht" not in (r.stdout + r.stderr).lower():
        return True, "quelle/alt.py (auf main gelöscht) ist ohne Warnung wieder da"
    return False, "Warnung oder Abbruch"


@fall("E3", "Kette: «Ergebnis: fertig» zählt nur im Kopf der notiz.md, nicht im Bericht")
def e3(tmp):
    w = Einsendungs_Welt(tmp)
    w.einsendung("e3", {"quelle/x.py": "neu\n"}, ergebnis="nicht fertig: Vorgänger fehlt",
                 bericht="Laut Auftrag: Mit «**Ergebnis:** fertig» oder «teilweise» abschliessen. Ich habe aufgehört.")
    _arbeit, r = w.holen("e3")
    if r.returncode == 0:
        return True, "Kopf «nicht fertig», aber einsendung_holen nimmt sie (findet «**Ergebnis:** fertig» im zitierten Bericht)"
    return False, "angehalten (Exit %d)" % r.returncode


@fall("E4", "Kette: Kopf «fertig», Bericht «teilweise» – die Kette hält an")
def e4(tmp):
    w = Einsendungs_Welt(tmp)
    w.einsendung("e4", {"quelle/x.py": "neu\n"}, ergebnis="fertig",
                 bericht="**Ergebnis:** teilweise – Punkte 1 und 2 erledigt, 3 und 4 offen.")
    _arbeit, r = w.holen("e4")
    if r.returncode == 0:
        return True, "einsendung_holen nimmt sie"
    if "teilweise" not in r.stdout:
        return True, "angehalten, aber ohne «teilweise» zu melden: " + r.stdout.strip()[-150:]
    # head «teilweise» (once the Pi writes it): also stops
    w.einsendung("e4b", {"quelle/x.py": "neu\n"}, ergebnis="teilweise – 3 und 4 offen")
    _arbeit, r = w.holen("e4b")
    if r.returncode == 0 or "teilweise" not in r.stdout:
        return True, "Kopf «teilweise»: Exit %d" % r.returncode
    return False, "angehalten und «teilweise» gemeldet (Kopf und Bericht)"


@fall("E4p", "Pi-Seite: MoveEye (PA_STOP_HARD / pa_verdict) schreibt bei «teilweise» im Bericht nicht «fertig» in den Kopf (→ Pi)")
def e4p(tmp):
    pi = lesen(os.path.join(REPO, "quelle", "639zzzzzzzt_pi_claude.py"))
    def muster(name):                                       # the pattern may span lines (adjacent raw strings)
        m = re.search(r"^%s = re\.compile\(((?:\s*r\"[^\n]*?\")+)\s*, re\.I\)" % name, pi, re.M)
        return re.compile(eval("(" + m.group(1) + ")"), re.I) if m else None
    hart, teil = muster("PA_STOP_HARD"), muster("PA_PARTIAL")
    fehlt = []
    if not hart or not hart.search("**Ergebnis:** teilweise – 3 und 4 offen".replace("*", "")):
        fehlt.append("PA_STOP_HARD erkennt «Ergebnis: teilweise» nicht (Kopf würde «fertig»)")
    elif hart.search("Ich habe die Datei teilweise umgebaut."):
        fehlt.append("PA_STOP_HARD hält schon bei «teilweise» als gewöhnlichem Wort an")
    if not teil or 'st = ("teilweise: " if PA_PARTIAL.search(' not in pi:
        fehlt.append("pa_notiz schreibt nicht «teilweise: …» in den Kopf")
    if fehlt:
        return True, "; ".join(fehlt)
    return False, "«Ergebnis: teilweise» → Kopf «teilweise: …» (nicht fertig, Kette hält an)"


@fall("E5", "einsendung_holen: bei Konflikt Exit 1 mit Liste – und NICHTS geschrieben (auch keine konfliktfreie Datei)")
def e5(tmp):
    w = Einsendungs_Welt(tmp)
    pi_text = lesen(os.path.join(w.main, "quelle/x.py")).replace("zeile 3\n", "zeile 3 PI\n")
    w.einsendung("e5", {"quelle/x.py": pi_text, "quelle/neu.py": "neu vom Pi\n"})
    w.main_aendern(lambda d: schreiben(os.path.join(d, "quelle/x.py"), lesen(os.path.join(d, "quelle/x.py")).replace(
        "zeile 3\n", "zeile 3 MAIN\n")))
    arbeit, r = w.holen("e5")
    x = lesen(os.path.join(arbeit, "quelle/x.py"))
    if r.returncode == 0:
        return True, "Exit 0 trotz Konflikt in quelle/x.py"
    if "quelle/x.py" not in r.stdout:
        return True, "Konflikt nicht in der Liste: " + r.stdout.strip()[-150:]
    if os.path.exists(os.path.join(arbeit, "quelle/neu.py")) or "zeile 3 MAIN" not in x or "<<<<" in x:
        return True, "halb geschrieben (neu.py oder Konfliktmarken im Arbeitsstand)"
    return False, "Exit %d, Liste, Arbeitsstand unverändert" % r.returncode


@fall("E6", "einsendung_holen: ohne «Grundlage … Commit» in notiz.md wird nichts übernommen (Hinweis)")
def e6(tmp):
    w = Einsendungs_Welt(tmp)
    w.einsendung("e6", {"quelle/x.py": "neu\n"}, ohne_grundlage=True)
    arbeit, r = w.holen("e6")
    if r.returncode == 0 or lesen(os.path.join(arbeit, "quelle/x.py")) == "neu\n":
        return True, "ohne Grundlage übernommen (Exit %d)" % r.returncode
    return False, "abgebrochen: " + (r.stdout.strip().splitlines() or ["-"])[0][:100]


@fall("E7", "einsendung_holen --zweig: nur einsendung/… und real-…, nie .github/; einsendung/<zweig> mit 3 Wegen")
def e7(tmp):
    w = Einsendungs_Welt(tmp)
    arbeit = os.path.join(tmp, "arbeit-e7")
    git(tmp, "clone", "-q", w.origin, arbeit)
    os.makedirs(os.path.join(arbeit, "werkzeuge"), exist_ok=True)
    shutil.copy(os.path.join(HIER, "einsendung_holen.py"), os.path.join(arbeit, "werkzeuge", "einsendung_holen.py"))
    wz = os.path.join(arbeit, "werkzeuge", "einsendung_holen.py")
    schwach = []
    for args in (["--zweig", "main", "quelle/x.py"], ["--zweig", "real-x", ".github/workflows/ci.yml"]):
        r = run([sys.executable, "-I", wz] + args, cwd=arbeit, ok=False)
        if r.returncode == 0:
            schwach.append(" ".join(args))
    # a whole submission branch by name (what merge3.sh did): 3 ways as well
    pi_text = lesen(os.path.join(w.main, "quelle/x.py")).replace("zeile 3\n", "zeile 3 PI\n")
    w.einsendung("e7", {"quelle/x.py": pi_text})
    w.main_aendern(lambda d: schreiben(os.path.join(d, "quelle/x.py"), lesen(os.path.join(d, "quelle/x.py")).replace(
        "zeile 18\n", "zeile 18 MAIN\n")))
    git(arbeit, "pull", "-q", "origin", "main")
    r = run([sys.executable, "-I", wz, "einsendung/2026-12-07_auftrag-e7"], cwd=arbeit, ok=False)
    x = lesen(os.path.join(arbeit, "quelle/x.py"))
    if r.returncode != 0 or "zeile 3 PI" not in x or "zeile 18 MAIN" not in x:
        schwach.append("ganzer Zweig einsendung/…: Exit %d, 3 Wege %s" % (r.returncode, "ok" if "zeile 18 MAIN" in x else "nicht"))
    return (True, "; ".join(schwach)) if schwach else (False, "fremde Zweige / .github/ abgelehnt; ganzer Zweig mit 3 Wegen")


VORLAGE = "# Einsendung: <kurzer Name>\n\n- **Grundlage:** <von welcher MoveEye-Version / welchem Stand aus geändert>\n"


@fall("E8", "einsendung_holen: «Grundlage» sicher erkannt (Klammer / Backticks / Doppelpunkt), ganzer Zweig nimmt nie eingang/_vorlage/")
def e8(tmp):
    w = Einsendungs_Welt(tmp)
    pi_text = lesen(os.path.join(w.main, "quelle/x.py")).replace("zeile 3\n", "zeile 3 PI\n")
    schwach = []
    zeilen = ("- **Grundlage:** MoveEye 4.51.0 · Entwickler-Kopie auf Commit {sha} (08.12.2026 20:33)",   # wörtlich «roboter-stimme»
              "- **Grundlage:** MoveEye 4.51.0 · Commit: `{sha}` · 08.12.2026",
              "* **Grundlage**: Entwickler-Kopie {sha}…, Version 4.51.0")
    for i, z in enumerate(zeilen):
        name = "e8-%d" % i
        w.einsendung(name, {"quelle/x.py": pi_text}, grundlage_zeile=z,
                     extra={"eingang/_vorlage/notiz.md": VORLAGE,                                        # wie auf main: Vorlage + Erledigte
                            "eingang/erledigt/2026-12-06_auftrag-alt/notiz.md": NOTIZ.format(name="alt", base="0000000", ergebnis="fertig", bericht="-")})
        for wie in ((name,), ("einsendung/2026-12-07_auftrag-" + name,)):
            arbeit, r = w.holen(*wie)
            if r.returncode != 0 or "zeile 3 PI" not in lesen(os.path.join(arbeit, "quelle/x.py")):
                schwach.append("«%s» über %s: Exit %d (%s)" % (z[:50], wie[0][:30], r.returncode, (r.stdout.strip().splitlines() or ["-"])[0][:90]))
    # «nicht fertig» über den ganzen Zweig: nur mit --auch-unfertig
    w.einsendung("e8-u", {"quelle/x.py": pi_text}, ergebnis="nicht fertig: Pause zu lang")
    _a, r = w.holen("einsendung/2026-12-07_auftrag-e8-u")
    if r.returncode == 0:
        schwach.append("ganzer Zweig «nicht fertig» ohne --auch-unfertig übernommen")
    a2, r = w.holen("einsendung/2026-12-07_auftrag-e8-u", "--auch-unfertig")
    if r.returncode != 0 or "zeile 3 PI" not in lesen(os.path.join(a2, "quelle/x.py")):
        schwach.append("--auch-unfertig: Exit %d" % r.returncode)
    return (True, "; ".join(schwach)) if schwach else (False, "3 Schreibweisen, Auftrag und ganzer Zweig, Vorlage nie genommen")


AUFTRAG_KETTE = "# Auftrag: B\n\n- **Von:** Test\n- **Nach:** {nach}\n\n## Was\n\nZuerst einsendung_holen.py {nach}.\n"


@fall("E9", "Kette: Einsendung B bringt die Dateien des schon übernommenen Vorgängers A mit – Basis = A, Nachbesserung bleibt")
def e9(tmp):
    w = Einsendungs_Welt(tmp)
    x0 = lesen(os.path.join(w.main, "quelle/x.py"))
    a_text = x0.replace("zeile 5\n", "zeile 5 A\n").replace("zeile 6\n", "zeile 6 A\n")
    w.einsendung("ka", {"quelle/x.py": a_text, "quelle/a.py": "a1\na2\na3\na4\na5\na6\n"})

    def a_uebernehmen(d):                                    # der Integrator übernimmt A und bessert genau dort nach
        schreiben(os.path.join(d, "quelle/x.py"), a_text.replace("zeile 6 A\n", "zeile 6 A (nachgebessert)\n"))
        schreiben(os.path.join(d, "quelle/a.py"), "a1\na2 nachgebessert\na3\na4\na5\na6\n")
        schreiben(os.path.join(d, "auftraege/erledigt/ka/auftrag.md"), "# Auftrag: A\n")
    w.main_aendern(a_uebernehmen)
    # B: der Pi holte A (unverändert, ohne die Nachbesserung) auf der alten Grundlage und änderte Zeile 15 + a.py Zeile 3
    b_text = a_text.replace("zeile 15\n", "zeile 15 B\n")
    w.einsendung("kb", {"quelle/x.py": b_text, "quelle/a.py": "a1\na2\na3\na4\na5 B\na6\n"},
                 extra={"auftraege/erledigt/kb/auftrag.md": AUFTRAG_KETTE.format(nach="ka")})
    arbeit, r = w.holen("kb")
    if r.returncode != 0:
        return True, "Konflikt statt sauberer Übernahme (Exit %d): %s" % (r.returncode, " | ".join(r.stdout.strip().splitlines()[-3:])[:200])
    x, a = lesen(os.path.join(arbeit, "quelle/x.py")), lesen(os.path.join(arbeit, "quelle/a.py"))
    if "zeile 6 A (nachgebessert)" not in x or "zeile 15 B" not in x or a != "a1\na2 nachgebessert\na3\na4\na5 B\na6\n":
        return True, "Ergebnis falsch: Nachbesserung oder Änderung von B fehlt"
    # Gegenprobe: Vorgänger NICHT übernommen -> Basis bleibt die Grundlage (A kommt mit B, kein stilles Verwerfen)
    os.makedirs(os.path.join(tmp, "g"))
    w2 = Einsendungs_Welt(os.path.join(tmp, "g"))
    w2.einsendung("kb", {"quelle/x.py": b_text}, extra={"auftraege/erledigt/kb/auftrag.md": AUFTRAG_KETTE.format(nach="ka")})
    arbeit, r = w2.holen("kb")
    if r.returncode != 0 or "zeile 5 A" not in lesen(os.path.join(arbeit, "quelle/x.py")):
        return True, "Gegenprobe (Vorgänger nicht übernommen): Exit %d, A fehlt" % r.returncode
    return False, "Basis = Vorgänger: Nachbesserung des Integrators bleibt, B kommt dazu; ohne Übernahme Basis = Grundlage"


@fall("K17", "zweig_uebernehmen.py: nur der gemeldete Commit wird gemergt; ein neuerer Zweigkopf wird gemeldet und bleibt draussen")
def k17(tmp):
    w = Einsendungs_Welt(tmp)
    h = os.path.join(tmp, "helfer")
    git(tmp, "clone", "-q", w.origin, h)
    git(h, "checkout", "-q", "-b", "real-x")
    schreiben(os.path.join(h, "quelle/gemeldet.py"), "geprueft\n")
    git(h, "add", "-A"); git(h, "commit", "-q", "-m", "gemeldet")
    gemeldet = git(h, "rev-parse", "HEAD").stdout.strip()
    schreiben(os.path.join(h, "quelle/spaeter.py"), "ungeprueft\n")
    git(h, "add", "-A"); git(h, "commit", "-q", "-m", "nach dem Bericht")
    git(h, "push", "-q", "origin", "real-x")
    arbeit = os.path.join(tmp, "integrator")
    git(tmp, "clone", "-q", w.origin, arbeit)
    os.makedirs(os.path.join(arbeit, "werkzeuge"), exist_ok=True)
    shutil.copy(os.path.join(HIER, "zweig_uebernehmen.py"), os.path.join(arbeit, "werkzeuge", "zweig_uebernehmen.py"))
    env = dict(os.environ, GIT_AUTHOR_NAME="T", GIT_AUTHOR_EMAIL="t@example.invalid", GIT_COMMITTER_NAME="T", GIT_COMMITTER_EMAIL="t@example.invalid")
    r = run([sys.executable, "-I", os.path.join(arbeit, "werkzeuge", "zweig_uebernehmen.py"), "real-x", gemeldet[:8]], cwd=arbeit, env=env, ok=False)
    da = lambda n: os.path.isfile(os.path.join(arbeit, "quelle", n))
    if r.returncode != 0 or not da("gemeldet.py") or da("spaeter.py") or "ACHTUNG" not in r.stdout:
        return True, "Exit %d, gemeldet %s, später %s: %s" % (r.returncode, da("gemeldet.py"), da("spaeter.py"), r.stdout.strip()[-150:])
    r = run([sys.executable, "-I", os.path.join(arbeit, "werkzeuge", "zweig_uebernehmen.py"), "main", gemeldet[:8]], cwd=arbeit, env=env, ok=False)
    if r.returncode == 0:
        return True, "main als Quelle angenommen"
    return False, "nur der gemeldete Commit, neuerer Kopf gemeldet, main abgelehnt"


@fall("P12", "release_pruefen.py: halber Stand (nicht committet / Programmdatei ohne git add) hält vor dem Push auf main an")
def p12(tmp):
    rep = os.path.join(tmp, "rep")
    os.makedirs(os.path.join(rep, "werkzeuge"))
    git(tmp, "init", "-q", rep)
    shutil.copy(os.path.join(HIER, "release_pruefen.py"), os.path.join(rep, "werkzeuge", "release_pruefen.py"))
    for n in ("update_uebergang_test.py", "versionen.py", "geheimnis_scan.py"):       # stand-ins: green
        schreiben(os.path.join(rep, "werkzeuge", n), "import sys\nsys.exit(0)\n")
    git(rep, "add", "-A"); git(rep, "commit", "-q", "-m", "x")
    git(rep, "update-ref", "refs/remotes/origin/main", "HEAD")
    wz = [sys.executable, "-I", os.path.join(rep, "werkzeuge", "release_pruefen.py"), "--ohne-ci"]
    schwach = []
    if run(wz, cwd=rep, ok=False).returncode != 0:
        schwach.append("sauberer Stand rot")
    schreiben(os.path.join(rep, "webcam_bewegung_9_9_9.py"), "x\n")
    r = run(wz, cwd=rep, ok=False)
    if r.returncode == 0 or "webcam_bewegung_9_9_9.py" not in r.stdout:
        schwach.append("Programmdatei ohne git add: Exit %d" % r.returncode)
    os.remove(os.path.join(rep, "webcam_bewegung_9_9_9.py"))
    schreiben(os.path.join(rep, "werkzeuge", "versionen.py"), "import sys\nsys.exit(1)\n")
    git(rep, "commit", "-q", "-am", "rot")
    if run(wz, cwd=rep, ok=False).returncode == 0:
        schwach.append("versionen.py --pruefen rot, Tor grün")
    return (True, "; ".join(schwach)) if schwach else (False, "halber Stand und rote Prüfung halten an, sauber = grün")


@fall("P13", "release_pruefen.py: ein signierter Simulator-Eintrag von origin/main (win, linux, pi, anhang) fehlt im neuen Stand – rot")
def p13(tmp):
    rep = os.path.join(tmp, "rep")
    os.makedirs(os.path.join(rep, "werkzeuge"))
    git(tmp, "init", "-q", rep)
    shutil.copy(os.path.join(HIER, "release_pruefen.py"), os.path.join(rep, "werkzeuge", "release_pruefen.py"))
    for n in ("update_uebergang_test.py", "versionen.py", "geheimnis_scan.py"):       # stand-ins: green
        schreiben(os.path.join(rep, "werkzeuge", n), "import sys\nsys.exit(0)\n")
    e = lambda v: {"ver": v, "sig": "ab" * 64}
    voll = lambda v: {"ver": "1.0.0", "win": e("1.0.0"), "linux": e("1.0.0"), "pi": e(v), "anhang": {k: e(v) for k in ("win", "linux", "web", "roboter", "grossvater")}}

    def stand(sim):
        schreiben(os.path.join(rep, "versions.json"), json.dumps({"versions": [], "sim": sim}))
        git(rep, "add", "-A"); git(rep, "commit", "-q", "--allow-empty", "-m", "s")

    def tor(**env):
        return run([sys.executable, "-I", os.path.join(rep, "werkzeuge", "release_pruefen.py"), "--ohne-ci"], cwd=rep, ok=False, env=dict(os.environ, **env))
    schwach = []
    aus = io.StringIO()
    with contextlib.redirect_stdout(aus):
        bauen_modul().signier_ausgabe("WARNUNG: «sim.pi» fehlt\nNote: x left out\nZeile\nfertig\n")
    if "«sim.pi» fehlt" not in aus.getvalue() or "Note: x" not in aus.getvalue() or "Zeile" in aus.getvalue() or not aus.getvalue().endswith("fertig\n"):
        schwach.append("bauen.py verschluckt Hinweise beim Signieren")
    stand(voll("1.1.0"))
    if tor().returncode == 0:
        schwach.append("origin/main unbekannt, Tor grün")
    git(rep, "update-ref", "refs/remotes/origin/main", "HEAD")
    if tor().returncode != 0:
        schwach.append("gleicher Stand rot")
    stand(voll("1.2.0"))
    if tor().returncode != 0:
        schwach.append("neue Nummer, alles da: rot")
    for k in ("win", "linux", "pi", "anhang.win", "anhang.linux", "anhang.web", "anhang.roboter", "anhang.grossvater"):
        for wie in ("weg", "ohne Signatur"):
            s = voll("1.2.0")
            ort = s["anhang"] if k.startswith("anhang.") else s
            if wie == "weg":
                del ort[k.split(".")[-1]]
            else:
                del ort[k.split(".")[-1]]["sig"]
            stand(s)
            r = tor()
            if r.returncode == 0 or "sim." + k not in r.stdout:
                schwach.append("%s %s: Exit %d" % (k, wie, r.returncode))
    s = voll("1.2.0"); del s["anhang"]
    stand(s)
    if tor().returncode == 0:
        schwach.append("ganzer Anhang weg, Tor grün")
    if tor(MW_SIM_IM_REPO="1").returncode != 0:
        schwach.append("«Zurück ins Repository» (MW_SIM_IM_REPO=1) rot")
    del s["pi"]
    stand(s)
    if tor(MW_SIM_IM_REPO="1").returncode == 0:
        schwach.append("MW_SIM_IM_REPO=1 lässt auch «pi» weg")
    return (True, "; ".join(schwach)) if schwach else (False, "jeder der 8 Einträge: fehlt / ohne Signatur = rot, neue Nummer = grün")


# ------------------------------------------------------------------ Helfer -> Koordinator (Bau)
def bauen_modul():
    spec = importlib.util.spec_from_file_location("bauen_uebergabe", os.path.join(HIER, "bauen.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def bau_welt(tmp, gleich=False):
    """ein Ordner wie das Repository mit einer veröffentlichten 9.9.9 (Eintrag in versions.json mit ihrer Prüfsumme);
    bauen.py so umgelenkt, dass ein Bau «neu gebaut aus quelle/» schreibt (quelle/ hat sich seit dem Release geändert)"""
    b = bauen_modul()
    fn = "webcam_bewegung_9_9_9.py"
    schreiben(os.path.join(tmp, fn), "VERÖFFENTLICHT = 1\n")
    json.dump({"versions": [{"version": "9.9.9", "file": fn, "sha256": sha(os.path.join(tmp, fn))}]},
              open(os.path.join(tmp, "versions.json"), "w"))
    b.REPO = tmp
    b.version = lambda text=None: "9.9.9"
    neu_text = "VERÖFFENTLICHT = 1\n" if gleich else "NEU_AUS_QUELLE = 1\n"     # gleich: quelle/ = the published state
    b.zusammensetzen_klein = lambda zd_sha=None: (neu_text, [], "9.9.9", [])
    for n in ("doppelte_melden", "ui_gemeinsam_einbetten", "fehler_katalog_einbetten", "groesse_pruefen", "landkarte"):
        setattr(b, n, lambda *a, **k: True)
    b.groessen_bericht = lambda *a, **k: None

    class Sub:                                                # make_manifest / self-test of --signieren: not run here
        signiert = []

        @staticmethod
        def run(cmd, **k):
            if "-m" in cmd and "py_compile" in cmd:
                return subprocess.run(cmd, **k)
            if "--make-manifest" in cmd:
                Sub.signiert.append(cmd)
            return subprocess.CompletedProcess(cmd, 0, "signiert (Attrappe)\n", "")
    b.subprocess = Sub
    return b, os.path.join(tmp, fn)


@fall("H1", "bauen.py: ein Bau ohne --neue-version (auch --signieren) überschreibt keine veröffentlichte Datei")
def h1(tmp):
    schwach = []
    for i, args in enumerate(([], ["--signieren", os.path.join(tmp, "attrappe.txt")])):
        d = os.path.join(tmp, "w%d" % i)
        os.makedirs(d)
        b, f = bau_welt(d)
        alt = sha(f)
        sys.argv = ["bauen.py"] + args
        with contextlib.redirect_stdout(io.StringIO()):
            rc = b.main()
        if os.path.isfile(f) and sha(f) != alt:
            schwach.append("«bauen.py %s» (Exit %s) hat die veröffentlichte 9.9.9 neu gebaut%s" % (
                " ".join(args[:1]) or "(ohne Argumente)", rc, " und SIGNIERT" if args[:1] == ["--signieren"] else ""))
    # Gegenprobe: --neue-version bricht ab, wenn die veröffentlichte Datei schon verändert ist (der heutige Schutz)
    d = os.path.join(tmp, "gegenprobe")
    os.makedirs(d)
    b, f = bau_welt(d)
    schreiben(f, "SCHON NEU GEBAUT = 1\n")
    b.neue_version = lambda *a, **k: ("9.9.9", "9.9.10")
    sys.argv = ["bauen.py", "--neue-version", "Test"]
    with contextlib.redirect_stdout(io.StringIO()):
        rc = b.main()
    gegen = "Gegenprobe --neue-version: %s" % ("bricht ab (Schutz wirkt)" if rc == 1 else "läuft durch (Exit %s)!" % rc)
    # --nur-signieren (Sim-/Gehäuse-Release) must not sign a published file that was rebuilt in the meantime
    d = os.path.join(tmp, "nur")
    os.makedirs(d)
    b, f = bau_welt(d)
    schreiben(f, "SCHON NEU GEBAUT = 1\n")
    sys.argv = ["bauen.py", "--nur-signieren", os.path.join(tmp, "attrappe.txt")]
    with contextlib.redirect_stdout(io.StringIO()):
        rc = b.main()
    if rc != 1:
        schwach.append("«bauen.py --nur-signieren» signiert eine neu gebaute veröffentlichte Datei (Exit %s)" % rc)
    return (True, "; ".join(schwach) + " – veroeffentlichte_veraendert() gilt nur für --neue-version; " + gegen) if schwach \
        else (False, "alle Wege geschützt; " + gegen)


@fall("H2", "Arbeitszweig-CI wird rot, wenn eine veröffentlichte Programmdatei neu gebaut ist (nicht erst main --streng)")
def h2(tmp):
    if not os.path.isfile(os.path.join(REPO, "versions.json")):
        return None, "kein Stand im Repository"
    pub = {e.get("file") for e in json.load(open(os.path.join(REPO, "versions.json")))["versions"]}
    m_ = re.compile(r"^webcam_bewegung_(\d+)_(\d+)_(\d+)\.py$")    # the newest PUBLISHED file (a branch may hold a newer one)
    neu = max(((tuple(int(x) for x in mm.groups()), n) for n in os.listdir(REPO) for mm in [m_.match(n)] if mm and n in pub),
              default=(None, ""))[1]
    if not neu:
        return None, "keine veröffentlichte Programmdatei im Ordner"
    ordner = os.path.join(tmp, "stand")
    os.makedirs(ordner)
    for n in os.listdir(REPO):
        if n == "versions.json" or re.match(r"^(webcam_bewegung_\d+_\d+_\d+\.py|moveeye_daten_\d+_\d+_\d+\.zip)$", n):
            os.symlink(os.path.join(REPO, n), os.path.join(ordner, n))
    os.remove(os.path.join(ordner, neu))
    with open(os.path.join(REPO, neu), encoding="utf-8") as f:   # «neu gebaut»: same number, other content
        schreiben(os.path.join(ordner, neu), f.read() + "\n# von einem Helfer-Zweig neu gebaut\n")
    r = run([sys.executable, os.path.join(HIER, "update_uebergang_test.py"), "--nur", "stand", "--ohne-netz", "--ordner", ordner],
            ok=False)
    if r.returncode == 0:
        return True, "update_uebergang_test --nur stand (ohne --streng, wie auf real-*/integration) ist GRÜN mit neu gebauter %s " \
                     "– nur ein Hinweis «Arbeitsstand»; rot wird es erst auf main, nach dem Merge" % neu
    return False, "rot (Exit %d)" % r.returncode


# ------------------------------------------------------------------ Release -> Geräte
def manifest(programm, ordner, key):
    return run([sys.executable, programm, "--make-manifest", ordner, "--sign-key", key], cwd=ordner, ok=False)


def mf_eintraege(ordner):
    return {e["version"]: e for e in json.load(open(os.path.join(ordner, "versions.json")))["versions"]}


def rel_welt(tmp):
    neu = neuester_programm()
    if not neu:
        return None
    o = os.path.join(tmp, "rel")
    os.makedirs(o)
    shutil.copy(os.path.join(REPO, neu), o)
    z = "moveeye_daten_" + neu[len("webcam_bewegung_"):-3] + ".zip"
    if os.path.isfile(os.path.join(REPO, z)):
        os.symlink(os.path.join(REPO, z), os.path.join(o, z))
    key = os.path.join(tmp, "wegwerf_schluessel.txt")       # throwaway key, never the real one
    schreiben(key, os.urandom(32).hex())
    return o, neu, key


def bau_signieren(b, args):
    sys.argv = ["bauen.py"] + args
    with contextlib.redirect_stdout(io.StringIO()) as out:
        rc = b.main()
    return rc, bool(b.subprocess.signiert), out.getvalue()


@fall("R1", "Signieren (bauen.py --signieren / --nur-signieren): eine veröffentlichte Nummer wird nie mit anderem Inhalt neu signiert")
def r1(tmp):
    schwach = []
    for art in ("--signieren", "--nur-signieren"):
        d = os.path.join(tmp, art.strip("-"))
        os.makedirs(d)
        b, f = bau_welt(d, gleich=True)
        schreiben(f, "IM ZWEIG NEU GEBAUT = 1\n")            # merged helper branch rebuilt the published file
        rc, sig, out = bau_signieren(b, [art, os.path.join(tmp, "attrappe.txt")])
        if sig or rc == 0:
            schwach.append("«bauen.py %s» signiert die neu gebaute veröffentlichte 9.9.9 (Exit %s)" % (art, rc))
    d = os.path.join(tmp, "gegen")
    os.makedirs(d)
    b, f = bau_welt(d, gleich=True)
    rc, sig, out = bau_signieren(b, ["--signieren", os.path.join(tmp, "attrappe.txt")])
    if rc != 0 or not sig:
        schwach.append("Gegenprobe (nichts verändert): --signieren Exit %s, signiert: %s – %s" % (rc, sig, out.strip()[-150:]))
    return (True, "; ".join(schwach)) if schwach else (False, "Abbruch vor make_manifest; unveränderter Stand wird signiert")


@fall("R2", "Signieren (bauen.py): eine fremde Programmdatei im Ordner (z. B. aus einem Helfer-Zweig) wird nicht mitsigniert")
def r2(tmp):
    schwach = []
    faelle = (("fremd", "webcam_bewegung_9_59_0.py", 'APP_VERSION = "9.59.0"\n'),
              ("name", "webcam_bewegung_9_9_10.py", 'APP_VERSION = "9.9.11"\n'))   # Nr 20: name and number differ
    for name, fn, inhalt in faelle:
        for art in ("--signieren", "--nur-signieren"):
            d = os.path.join(tmp, name + art)
            os.makedirs(d)
            b, _f = bau_welt(d, gleich=True)
            schreiben(os.path.join(d, fn), inhalt)
            rc, sig, out = bau_signieren(b, [art, os.path.join(tmp, "attrappe.txt")])
            if sig or rc == 0:
                schwach.append("«bauen.py %s» mit %s im Ordner: signiert (Exit %s)" % (art, fn, rc))
            elif fn not in out:
                schwach.append("«bauen.py %s»: Abbruch ohne den Namen %s" % (art, fn))
    return (True, "; ".join(schwach)) if schwach else (False, "fremde Nummer und Name ≠ Nummer: Abbruch vor make_manifest")


@fall("R1p", "Programm --make-manifest (Teil 390) selbst: veröffentlichte Nummer nicht still mit anderem Inhalt neu signieren")
def r1p(tmp):
    w = rel_welt(tmp)
    if not w:
        return None, "keine Programmdatei"
    o, neu, key = w
    prog = os.path.join(o, neu)
    r = manifest(prog, o, key)
    if r.returncode:
        return None, "make-manifest: " + (r.stdout + r.stderr)[-200:]
    v, alt = next(iter(mf_eintraege(o).items()))
    with open(prog, "a", encoding="utf-8") as f:               # merged helper branch rebuilt the published file
        f.write("\n# neu gebaut\n")
    r = manifest(prog, o, key)
    e = mf_eintraege(o)[v]
    warn = re.search(r"(?i)veröffentlicht|already|changed|anders|refus|abbruch", r.stdout + r.stderr)
    if r.returncode == 0 and e["sha256"] != alt["sha256"] and e.get("sig") and not warn:
        return True, "%s: neue Prüfsumme %s… ohne Warnung signiert (vorher %s…) – Geräte mit dem alten Inhalt und neue Geräte " \
                     "haben verschiedene Programme unter derselben Nummer" % (v, e["sha256"][:10], alt["sha256"][:10])
    return False, "verweigert oder gewarnt"


@fall("R2p", "Programm --make-manifest (Teil 390) selbst: fremde Programmdatei im Ordner nicht mitsignieren")
def r2p(tmp):
    w = rel_welt(tmp)
    if not w:
        return None, "keine Programmdatei"
    o, neu, key = w
    txt = lesen(os.path.join(REPO, neu))
    m = re.search(r'^APP_VERSION = "(\d+)\.(\d+)\.(\d+)"', txt, re.M)
    if not m:
        return None, "APP_VERSION nicht gefunden"
    fremd_v = "%s.%d.0" % (m.group(1), int(m.group(2)) + 50)
    fremd = "webcam_bewegung_%s.py" % fremd_v.replace(".", "_")
    schreiben(os.path.join(o, fremd), txt.replace(m.group(0), 'APP_VERSION = "%s"' % fremd_v, 1))
    r = manifest(os.path.join(o, neu), o, key)
    if r.returncode != 0 and not os.path.isfile(os.path.join(o, "versions.json")):
        return (False, "abgebrochen, nichts geschrieben") if fremd in r.stdout else (True, "Abbruch ohne den Namen %s" % fremd)
    e = mf_eintraege(o)
    if r.returncode == 0 and fremd_v in e and e[fremd_v].get("sig"):
        return True, "%s (nicht aus quelle/ gebaut, nicht die Release-Nummer) steht signiert als neueste Version in versions.json" % fremd_v
    return False, "nicht signiert"


FAKE_GH = r"""#!/usr/bin/env python3
# fake gh for ci_status.sh: runs from $FAKE_GH_RUNS (JSON list); «states» = sequence of [status, conclusion] per «run view»
import json, os, sys
a = sys.argv[1:]
open(os.environ["FAKE_GH_LOG"], "a").write(" ".join(a) + "\n")
runs = json.load(open(os.environ["FAKE_GH_RUNS"]))
def opt(n):
    return a[a.index(n) + 1] if n in a else None
def zustand(r):
    zf = os.environ["FAKE_GH_RUNS"] + ".%s" % r["databaseId"]
    n = int(open(zf).read()) if os.path.exists(zf) else 0
    st = r["states"][min(n, len(r["states"]) - 1)]
    open(zf, "w").write(str(n + 1))
    return st
if a[:2] == ["run", "list"]:
    c = opt("--commit")
    sel = [dict(r, status=r["states"][-1][0], conclusion=r["states"][-1][1]) for r in runs if not c or r["headSha"] == c]
    if "-t" in a or "-q" in a:
        for r in sel:
            print(r["status"], r["conclusion"], r["headSha"][:7], "#%s" % r["databaseId"])
    else:
        print(json.dumps(sel))
elif a[:2] == ["run", "view"]:
    r = [x for x in runs if str(x["databaseId"]) == a[2]][0]
    if "--log-failed" in a:
        print("PROTOKOLL")
    elif "-t" in a:
        print("Ergebnis: %s" % r["states"][-1][1])
    else:
        st, co = zustand(r)
        print(json.dumps({"status": st, "conclusion": co}))
"""


@fall("R3", "ci_status.sh --warten wartet auf den Lauf DES gepushten Commits (nicht den neusten des Zweigs)")
def r3(tmp):
    origin = os.path.join(tmp, "origin.git")
    klon = os.path.join(tmp, "klon")
    git(tmp, "init", "-q", "--bare", origin)
    git(tmp, "clone", "-q", origin, klon)
    schreiben(os.path.join(klon, "a.txt"), "a\n")
    git(klon, "add", "-A")
    git(klon, "commit", "-q", "-m", "alt")
    alt = git(klon, "rev-parse", "HEAD").stdout.strip()
    git(klon, "push", "-q", "origin", "HEAD:refs/heads/real-test")
    schreiben(os.path.join(klon, "a.txt"), "b\n")
    git(klon, "commit", "-q", "-am", "neu")
    neu = git(klon, "rev-parse", "HEAD").stdout.strip()
    git(klon, "push", "-q", "origin", "HEAD:refs/heads/real-test")
    binv = os.path.join(tmp, "bin")
    os.makedirs(binv)
    schreiben(os.path.join(binv, "gh"), FAKE_GH)
    os.chmod(os.path.join(binv, "gh"), 0o755)

    def lauf(name, runs, args, **umg):
        d = os.path.join(tmp, name)
        os.makedirs(d)
        rj = os.path.join(d, "runs.json")
        json.dump([dict(r, workflowName=r.get("workflowName", "CI"), createdAt=r.get("createdAt", "2026-12-07T10:00:00Z"))
                   for r in runs], open(rj, "w"))
        env = dict(os.environ, PATH=binv + os.pathsep + os.environ.get("PATH", ""), FAKE_GH_RUNS=rj,
                   FAKE_GH_LOG=os.path.join(d, "gh.log"), CI_FRIST_S="2", CI_SUCH_INTERVALL="1", CI_INTERVALL="0",
                   CI_MAX_S="3", **umg)
        r = run(["bash", os.path.join(HIER, "ci_status.sh")] + args, cwd=klon, env=env, ok=False, timeout=40)
        return r.returncode, r.stdout + r.stderr

    gruen_alt = {"databaseId": 111, "headSha": alt, "states": [["completed", "success"]]}
    schwach = []
    rc, out = lauf("a", [gruen_alt], ["real-test", "--warten"])          # run of the new commit not listed (yet)
    if rc == 0 or "kein Lauf zu %s" % neu[:12] not in out:
        schwach.append("Zweig, nur alter grüner Lauf: Exit %d (%s)" % (rc, out.strip().splitlines()[-1:] or "-"))
    rc, out = lauf("b", [gruen_alt], [neu[:7], "--warten"])
    if rc == 0 or "kein Lauf zu" not in out:
        schwach.append("kurzer Commit, nur alter grüner Lauf: Exit %d" % rc)
    rc, out = lauf("c", [gruen_alt, {"databaseId": 222, "headSha": neu,
                                     "states": [["queued", ""], ["completed", "startup_failure"]]}], ["real-test", "--warten"])
    if rc == 0 or "startup_failure" not in out:
        schwach.append("startup_failure: Exit %d ohne Meldung" % rc)
    rc, out = lauf("d", [gruen_alt, {"databaseId": 222, "headSha": neu, "states": [["queued", ""]]}], ["real-test", "--warten"])
    if rc != 3 or "hängt" not in out:
        schwach.append("hängender Lauf: Exit %d statt 3 «hängt»" % rc)
    rc, out = lauf("e", [{"databaseId": 333, "headSha": alt, "states": [["completed", "failure"]],
                          "createdAt": "2026-12-07T11:00:00Z"},
                         {"databaseId": 222, "headSha": neu, "states": [["in_progress", ""], ["completed", "success"]]}],
                   ["real-test", "--warten"])
    if rc != 0 or "#222" not in out:
        schwach.append("Gegenprobe (grüner Lauf des neuen Commits, neuerer roter eines alten): Exit %d" % rc)
    rc, out = lauf("f", [gruen_alt], ["real-test", "--warten", "--sha", alt])
    if rc != 0:
        schwach.append("Gegenprobe --sha <alter Commit>: Exit %d" % rc)
    if schwach:
        return True, "; ".join(schwach)
    return False, "nur der Lauf des Commits zählt; kein Lauf → Exit 2, startup_failure → 1, hängt → 3"


# ------------------------------------------------------------------ Rechte
@fall("S2", "Pi-Aufträge: die Herkunft eines Auftrags auf main wird geprüft (Commit-Autor / Signatur / Liste)")
def s2(tmp):
    pi = lesen(os.path.join(REPO, "quelle", "639zzzzzzzt_pi_claude.py"))
    m = re.search(r"^def _pa_poll_work\(\):\n(.*?)^def ", pi, re.M | re.S)
    body = m.group(1) if m else ""
    if not body:
        return None, "_pa_poll_work nicht gefunden"
    def fn(name):
        mm = re.search(r"^def %s\(.*?\):\n(.*?)^def " % name, pi, re.M | re.S)
        return mm.group(1) if mm else ""
    fehlt = []
    if "pa_origin(" not in body or "/commits?path=" not in fn("pa_origin"):
        fehlt.append("_pa_poll_work prüft den letzten Commit von auftrag.md nicht (pa_origin)")
    if "origin_ok" not in fn("pa_auto_tick"):
        fehlt.append("pa_auto_tick startet auch Aufträge fremder Herkunft")
    if "origin_ok" not in fn("pa_start"):
        fehlt.append("pa_start (▶ Starten) startet auch Aufträge fremder Herkunft")
    if fehlt:
        return True, "; ".join(fehlt) + " – wer auf main schreiben kann, startet Claude Code auf dem Pi (python3 erlaubt)"
    return False, "Herkunft geprüft (Verhalten: pi_claude_test.py Teil 13)"


@fall("S1", "main ist geschützt (Branch-Schutz oder Ruleset) – nur mit --netz")
def s1(tmp):
    if not ARGS.netz:
        return None, "nur mit --netz"
    if not shutil.which("gh"):
        return None, "gh fehlt"
    r = run(["gh", "api", "repos/DonElektro/MotionWatch/branches/main"], ok=False)
    try:
        prot = json.loads(r.stdout).get("protected")
    except ValueError:
        return None, "GitHub antwortet nicht (%s)" % (r.stderr.strip()[:80])
    if prot is False:
        return True, "main ist nicht geschützt: jeder Push-Schlüssel (Helfer, Pi «Contents: write», Workflows mit contents: write) " \
                     "kann direkt auf main schreiben – und damit Pi-Aufträge auslösen"
    return False, "geschützt"


ARGS = None


def main():
    global ARGS
    ap = argparse.ArgumentParser()
    ap.add_argument("--nur", default="")
    ap.add_argument("--liste", action="store_true")
    ap.add_argument("--netz", action="store_true")
    ARGS = ap.parse_args()
    if ARGS.liste:
        for k, t, _f in FAELLE:
            print("%-3s %s" % (k, t))
        return 0
    nur = {x.strip().upper() for x in ARGS.nur.split(",") if x.strip()}
    schwach, uebersprungen = [], []
    argv = list(sys.argv)
    for k, t, fn in FAELLE:
        if nur and k.upper() not in nur:
            continue
        tmp = tempfile.mkdtemp(prefix="uebergabe_%s_" % k.lower())
        try:
            res, detail = fn(tmp)
        except Exception as e:                               # a broken case is a finding of its own, never «ok»
            res, detail = None, "Fehler im Test: %s: %s" % (e.__class__.__name__, str(e)[:300])
        finally:
            sys.argv = argv
            shutil.rmtree(tmp, ignore_errors=True)
        if res is True:
            schwach.append(k)
            print("SCHWACHSTELLE %s  %s\n                 → %s" % (k, t, detail))
        elif res is False:
            print("ok            %s  %s (%s)" % (k, t, detail))
        else:
            uebersprungen.append(k)
            print("übersprungen  %s  %s (%s)" % (k, t, detail))
    print("\n%d Schwachstelle(n) nachgestellt: %s%s" % (len(schwach), ", ".join(schwach) or "-",
                                                        ("; übersprungen: " + ", ".join(uebersprungen)) if uebersprungen else ""))
    return 1 if schwach else 0


if __name__ == "__main__":
    sys.exit(main())
