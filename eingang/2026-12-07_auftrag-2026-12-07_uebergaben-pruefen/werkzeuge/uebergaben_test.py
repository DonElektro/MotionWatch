#!/usr/bin/env python3
"""Schwachstellen-Test «Übergaben» (Auftrag 2026-12-07_uebergaben-pruefen): Auftrag → Runner → Claude Code → Einsendung → Übernahme.

Prüft das GEWÜNSCHTE Verhalten. Rot = die Schwachstelle ist (noch) da – so gewollt, bis sie behoben ist (darum in ci_tests.txt
unter «hand»). Kein MoveEye-Start, kein Netz, kein echtes Claude Code: die Funktionen werden mit ast aus
quelle/639zzzzzzzt_pi_claude.py geholt; einsendung_holen.py läuft gegen ein lokales Ersatz-Repository (git, Temp-Ordner).

  python3 werkzeuge/uebergaben_test.py [--nur urteil,notiz,schwaerzen,rechte,holen]

Nur erfundene Test-Geheimnisse (keine echten Schlüssel / Themen).
"""
import argparse
import ast
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
TEIL = os.path.join(REPO, "quelle", "639zzzzzzzt_pi_claude.py")
ROT = []


def ok(bed, was):
    print(("  ok   " if bed else "  ROT  ") + was)
    if not bed:
        ROT.append(was)


def teil_laden(namen):
    """die genannten Funktionen / Konstanten des Teils in einen eigenen Namensraum (mit kleinen Ersatz-Helfern)"""
    src = open(TEIL, encoding="utf-8").read()
    tree = ast.parse(src)
    for n in tree.body:                                              # der Programmtext steht in EINEM Literal PI_CLAUDE_PY (Zusatz-ZIP)
        if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id == "PI_CLAUDE_PY":
            tree = ast.parse(n.value.value)
    body, hat = [], set()
    for n in ast.walk(tree):                                         # die Teile stehen in «if …:»-Blöcken
        if isinstance(n, ast.FunctionDef) and n.name in namen and n.name not in hat:
            body.append(n)
            hat.add(n.name)
        elif isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) \
                and n.targets[0].id in namen and n.targets[0].id not in hat:
            body.append(n)
            hat.add(n.targets[0].id)
    fehlt = set(namen) - hat
    if fehlt:
        raise SystemExit("nicht gefunden in %s: %s" % (TEIL, ", ".join(sorted(fehlt))))
    body.sort(key=lambda n: n.lineno)
    ns = {"re": re, "time": time, "os": os, "DE": {}, "APP_VERSION": "0.0.0", "_dk_date": lambda ct: "?"}
    exec(compile(ast.Module(body=body, type_ignores=[]), TEIL, "exec"), ns)
    return ns


def t_urteil(P):
    print("urteil – «fertig» nur, wenn es stimmt (pa_verdict)")
    files = ["quelle/x.py"]
    # Fall 07.12.2026: der Kopf sagte «fertig», der Bericht «teilweise»
    rep = "## Ergebnis\n**Ergebnis:** teilweise – Teil B fehlt noch.\n"
    ok(P["pa_verdict"]({"result": rep, "report": "", "last": ""}, files) != "",
       "Bericht «**Ergebnis:** teilweise» + geänderte Datei -> nicht «fertig»")
    # der Prompt verlangt «nicht fertig: <Grund>» – genau in diesen Anführungszeichen zählt es als Zitat und wird übersehen
    rep2 = "Ergebnis: «nicht fertig: der Vorgänger fehlt (Exit 1)»"
    ok(P["pa_verdict"]({"result": rep2, "report": "", "last": ""}, files) != "",
       "Bericht genau nach Prompt-Vorgabe «nicht fertig: <Grund>» (in «…») + geänderte Datei -> nicht «fertig»")
    ok("«nicht fertig" not in P["PA_PROMPT"],
       "Prompt verlangt «nicht fertig» nicht in «…» (die der Runner als Zitat überliest)")
    # Kontrolle: das, was schon geht
    ok(P["pa_verdict"]({"result": "Ich bin nicht fertig: Zeit fehlt.", "report": "", "last": ""}, files) != "",
       "(Kontrolle) nicht fertig ohne Anführungszeichen -> nicht «fertig»")


def t_notiz(P):
    print("notiz – Text der Einsendung (pa_notiz)")
    nz = P["pa_notiz"]("x", {"title": "X"}, {"why": "", "result": "Bericht", "secs": 60, "turns": 3, "cost": 0.1},
                       ["quelle/x.py"], [], ["quelle/alt.py"], "abc1234", 0, 5.0)
    ok("nach Freigabe des Besitzers" not in nz,
       "kein veralteter Satz «nach Freigabe des Besitzers» (seit 07.12.2026 übernimmt der Koordinator ohne Freigabe)")
    ok("gelöscht – nicht mitgeschickt" not in nz,
       "gelöschte Dateien werden mitgeschickt (sonst geht das Löschen beim Übernehmen verloren)")
    ok(re.search(r"(?i)patch|diff|unterschied", nz) is not None,
       "Einsendung enthält den Unterschied (Patch) zur Grundlage, nicht nur ganze Dateien")


def t_schwaerzen(P):
    print("schwaerzen – Geheimnisse in Bericht / Notiz (_pa_scrub)")
    s = P["_pa_scrub"]
    ant = "sk-ant-api03-" + "ERFUNDEN0123456789abcdef"
    ok(ant not in s("x " + ant, "anderer-schluessel"), "(Kontrolle) Anthropic-Schlüssel geschwärzt")
    gh = "ghp_" + "ERFUNDEN0123456789abcdefABCDEF012345"
    ok(gh not in s("Token: " + gh, ""), "GitHub-Schlüssel (ghp_…) wird geschwärzt")
    pat = "github_pat_" + "11ERFUNDEN0_" + "a" * 40
    ok(pat not in s("Token: " + pat, ""), "GitHub-Schlüssel (github_pat_…) wird geschwärzt")
    nt = "https://ntfy.sh/" + "erfundenes-thema-1234"
    ok(nt not in s("Push an " + nt, ""), "ntfy-Adresse mit Thema wird geschwärzt")


def t_rechte(P):
    print("rechte – was Claude Code im Auftrag darf (PA_ALLOW / PA_DENY)")
    allow = P["PA_ALLOW"].split(",")
    deny = P["PA_DENY"]
    ok("Bash(python3 *)" not in allow,
       "kein freies «python3 *» (python3 -c umgeht jedes Verbot: rm, curl, Netz, Dateien ausserhalb)")
    ok("Read" not in allow or "Read(" in P["PA_ALLOW"],
       "Read nur in der Kopie (sonst lesbar: Einstellungen mit GitHub-Schlüssel / ntfy-Thema)")
    ok(any(a.startswith("Bash(journalctl") for a in allow),
       "Protokolle lesen erlaubt (journalctl, nur lesend) – heute blind gesucht (Homebridge)")
    ok("git branch -D" in deny or "Bash(git branch -D *)" in deny,
       "git branch -D verboten (sonst löscht ein Auftrag geparkte Zweige anderer Aufträge)")


def git(cwd, *a):
    r = subprocess.run(["git", "-C", cwd] + list(a), capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError("git %s: %s" % (" ".join(a), r.stderr.strip()))
    return r.stdout


def einsendung(arbeit, ordner, notiz, dateien):
    git(arbeit, "checkout", "-q", "-B", "tmp-" + ordner, "main")
    for rel, txt in list(dateien.items()) + [("notiz.md", notiz)]:
        p = os.path.join(arbeit, "eingang", ordner, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w", encoding="utf-8").write(txt)
    git(arbeit, "add", "-A")
    git(arbeit, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", ordner)
    git(arbeit, "push", "-q", "origin", "HEAD:refs/heads/einsendung/" + ordner)
    git(arbeit, "checkout", "-q", "main")


def holen_lauf(tmp, auftrag):
    kopie = os.path.join(tmp, "kopie-" + auftrag)
    git(tmp, "clone", "-q", os.path.join(tmp, "origin.git"), kopie)
    os.makedirs(os.path.join(kopie, "werkzeuge"), exist_ok=True)
    shutil.copy(os.path.join(HIER, "einsendung_holen.py"), os.path.join(kopie, "werkzeuge"))
    r = subprocess.run([sys.executable, os.path.join(kopie, "werkzeuge", "einsendung_holen.py"), auftrag], capture_output=True, text=True, timeout=60)
    return r.returncode, r.stdout + r.stderr, kopie


def t_holen(P):
    print("holen – einsendung_holen.py (Kette «Nach:»)")
    if not shutil.which("git"):
        ok(False, "git fehlt")
        return
    tmp = tempfile.mkdtemp(prefix="uebergaben_")
    try:
        org, arbeit = os.path.join(tmp, "origin.git"), os.path.join(tmp, "arbeit")
        git(tmp, "init", "-q", "--bare", "-b", "main", org)
        git(tmp, "clone", "-q", org, arbeit)
        open(os.path.join(arbeit, "LIESMICH.md"), "w").write("x\n")
        git(arbeit, "add", "-A")
        git(arbeit, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "start")
        git(arbeit, "branch", "-M", "main")
        git(arbeit, "push", "-q", "origin", "main")
        kopf = "# Einsendung: auftrag-%s\n\n- **Ergebnis:** %s\n\n## Bericht von Claude Code\n\n%s\n"
        # 1) Kopf «nicht fertig», der Bericht darunter enthält «**Ergebnis:** fertig» (wie es Aufträge verlangen)
        einsendung(arbeit, "2026-12-07_auftrag-a", kopf % ("a", "nicht fertig: Teil B fehlt", "**Ergebnis:** fertig"), {"quelle/a.py": "a\n"})
        rc, out, _k = holen_lauf(tmp, "a")
        ok(rc == 1, "Kopf «nicht fertig», Bericht mit «**Ergebnis:** fertig» -> Exit 1 (heute: %d)" % rc)
        # 2) erste Einsendung nicht fertig, zweite am selben Tag («-2») fertig
        einsendung(arbeit, "2026-12-07_auftrag-b", kopf % ("b", "nicht fertig: Zeitlimit", "-"), {"quelle/b.py": "alt\n"})
        einsendung(arbeit, "2026-12-07_auftrag-b-2", kopf % ("b", "fertig", "-"), {"quelle/b.py": "neu\n"})
        rc, out, k = holen_lauf(tmp, "b")
        neu = os.path.exists(os.path.join(k, "quelle", "b.py")) and open(os.path.join(k, "quelle", "b.py")).read() == "neu\n"
        ok(rc == 0 and neu, "zweite Einsendung «…_auftrag-b-2» (fertig) wird gefunden und geholt (heute: Exit %d)" % rc)
        # 3) Kontrolle: einfacher Fall geht
        einsendung(arbeit, "2026-12-07_auftrag-c", kopf % ("c", "fertig", "-"), {"quelle/c.py": "c\n"})
        rc, out, _k = holen_lauf(tmp, "c")
        ok(rc == 0, "(Kontrolle) eine fertige Einsendung wird geholt")
    except (RuntimeError, OSError, subprocess.SubprocessError) as e:
        ok(False, "Ersatz-Repository: " + str(e)[:200])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nur", default="")
    a = ap.parse_args()
    P = teil_laden({"pa_verdict", "_pa_unquote", "PA_STOP_HARD", "PA_STOP_SOFT", "PA_PROMPT", "pa_notiz", "pa_mins", "PA_RUN_S",
                    "PA_MIN_RUN_M", "PA_MAX_RUN_M", "PA_REPORT", "_pa_scrub", "PA_ALLOW", "PA_DENY"})
    teile = {"urteil": t_urteil, "notiz": t_notiz, "schwaerzen": t_schwaerzen, "rechte": t_rechte, "holen": t_holen}
    nur = [x for x in a.nur.split(",") if x] or list(teile)
    for n in nur:
        teile[n](P)
    print("\n%d rot (= Schwachstelle noch da)" % len(ROT) if ROT else "\nalles grün")
    return 1 if ROT else 0


if __name__ == "__main__":
    sys.exit(main())
