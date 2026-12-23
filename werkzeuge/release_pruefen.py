#!/usr/bin/env python3
"""Tor vor dem Push auf main (Übergaben Nr 11 / 12 / 13, docs/Uebergaben_Pruefung.md) – ersetzt die Prüfungen, die bisher nur in
den Release-Skripten ausserhalb des Repositorys standen (rel_mw.sh, rel_sim.sh, pub.sh; nach einem Neustart der Umgebung weg).

    python3 werkzeuge/release_pruefen.py                  # alles, dazu das CI GENAU dieses Commits (ci_status.sh --sha HEAD --warten)
    python3 werkzeuge/release_pruefen.py --ohne-ci        # nur die lokalen Prüfungen (z. B. vor dem Signieren)
    python3 werkzeuge/release_pruefen.py --hook           # als git pre-push hook einrichten (nur in DIESER Kopie, .git/hooks)

Prüft der Reihe nach und hält beim ersten Fehler an (Exit 1, «NICHT pushen»):
  1. nichts halb: keine ungespeicherten Änderungen, keine unversionierte Programmdatei / Zusatz-ZIP / versions.json
     (02.12.: «git add» scheiterte, der Push lief trotzdem – Nr 12)
     Dazu: kein signierter Simulator-Eintrag geht verloren – jeder Eintrag mit Signatur in versions.json «sim» (win, linux, pi, alle
     unter anhang), den origin/main hat, muss im neuen Stand auch da sein (23.12.2026: «sim.pi» fehlte ab 5.26.0 still).
     Ausnahme nur bewusst: MW_SIM_IM_REPO=1 («Zurück ins Repository», docs/regeln/Versionierung.md) lässt «anhang» weg.
  2. update_uebergang_test.py --nur stand --streng --ohne-netz (versions.json, Signaturen, Dateien wie auf main)
  3. versionen.py --pruefen (drei Spuren, Brücke, Grösse)
  4. geheimnis_scan.py (kein Schlüssel im Repository, Nr 15)
  5. ohne --ohne-ci: CI-Lauf dieses Commits grün (Nr 13: der zusammengeführte Stand selbst, nicht seine Teile).
     Ist der Commit ein Signier-Commit (genau ein Elternteil, ändert nur SIGNIER_DATEIEN), zählt das CI seines
     Inhalts-Commits (Besitzer 09.12.2026: der Signier-Commit kann erst auf main getestet werden – nie ohne grünes CI des
     Inhalts-Commits). Veröffentlicht wird nur über werkzeuge/release.py (prüft dort auch die Art des CI: MoveEye VOLL, nur
     Sim / Gehäuse / Werkzeuge / Texte nach Thema - Besitzer 13.12.2026). Auf main läuft für den Signier-Commit nur
     Grundprüfungen + Job «Signatur» (ci_auswahl.py erkennt ihn an derselben Dateiliste, SIGNIER_DATEIEN).
Der Hook prüft nur Pushes auf main (refs/heads/main); andere Zweige gehen ohne Prüfung.
"""
import json
import os
import re
import subprocess
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HIER)
GEBAUT = re.compile(r"^(webcam_bewegung_\d+_\d+_\d+\.py|moveeye_daten_\d+_\d+_\d+\.zip|versions\.json|vorstufe\.json)$")
HOOK = """#!/bin/sh
# MoveEye: Tor vor dem Push auf main (werkzeuge/release_pruefen.py --hook)
while read lref lsha rref rsha; do
  if [ "$rref" = "refs/heads/main" ]; then
    exec python3 "$(git rev-parse --show-toplevel)/werkzeuge/release_pruefen.py" --sha "$lsha"
  fi
done
exit 0
"""


SIGNIER_DATEIEN = ("versions.json", "simulator3d/version.json")   # what signing writes (bauen.py --signieren / --nur-signieren,
                                                                   # versionen.py --anhang-json) - nothing else


def signier_eltern(sha):
    """sha is a signing commit (exactly one parent, changes only SIGNIER_DATEIEN) -> the content commit (its parent), else None"""
    r = subprocess.run(["git", "-C", ROOT, "rev-list", "--parents", "-n", "1", sha], capture_output=True, text=True)
    teile = r.stdout.split()
    if r.returncode != 0 or len(teile) != 2:
        return None
    d = subprocess.run(["git", "-C", ROOT, "diff", "--name-only", teile[1], teile[0]], capture_output=True, text=True)
    namen = [x for x in d.stdout.splitlines() if x.strip()]
    if d.returncode != 0 or not namen or any(n not in SIGNIER_DATEIEN for n in namen):
        return None
    return teile[1]


def lauf(cmd, titel, env=None):
    print("· %s …" % titel, flush=True)
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, env=dict(os.environ, **(env or {})))
    if r.returncode != 0:
        print((r.stdout + r.stderr).strip()[-1500:])
        print("✗ %s (Exit %d) – NICHT pushen." % (titel, r.returncode))
        return False
    print("  ok")
    return True


def nichts_halb():
    r = subprocess.run(["git", "-C", ROOT, "status", "--porcelain", "--untracked-files=normal"], capture_output=True, text=True)
    if r.returncode != 0:
        print("✗ git status: " + r.stderr.strip())
        return False
    offen, neu = [], []
    for z in r.stdout.splitlines():
        st, pfad = z[:2], z[3:].strip().strip('"')
        if st == "??":
            if GEBAUT.match(os.path.basename(pfad)) and "/" not in pfad:
                neu.append(pfad)
        else:
            offen.append(pfad)
    if offen or neu:
        print("✗ Halber Stand – NICHT pushen (Übergaben Nr 12):")
        for p in offen:
            print("  nicht committet: " + p)
        for p in neu:
            print("  nicht in git (git add fehlt?): " + p)
        return False
    print("· nichts halb: ok")
    return True


def signierte_eintraege(text):
    """{name: number} of every signed simulator entry of a versions.json («win», «linux», «pi», «anhang.win», …)"""
    sim = json.loads(text).get("sim")
    sim = sim if isinstance(sim, dict) else {}
    ah = sim.get("anhang") if isinstance(sim.get("anhang"), dict) else {}
    alle = [(k, e) for k, e in sim.items() if k != "anhang"] + [("anhang." + k, e) for k, e in ah.items()]
    return {k: str(e.get("ver") or "?") for k, e in alle if isinstance(e, dict) and e.get("sig")}


def git_datei(ref, pfad):
    r = subprocess.run(["git", "-C", ROOT, "show", "%s:%s" % (ref, pfad)], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def nichts_verloren(sha):
    """every signed simulator entry of origin/main is still there (any number) - unreadable = red, never «nothing to compare»"""
    if subprocess.run(["git", "-C", ROOT, "rev-parse", "-q", "--verify", "origin/main^{commit}"], capture_output=True).returncode != 0:
        print("✗ origin/main ist hier nicht bekannt (git fetch origin main) – signierte Einträge nicht vergleichbar, NICHT pushen.")
        return False
    alt, neu = git_datei("origin/main", "versions.json"), git_datei(sha, "versions.json")
    try:
        a, n = signierte_eintraege(alt or "{}"), signierte_eintraege(neu or "{}")
    except (ValueError, AttributeError) as e:
        print("✗ versions.json nicht lesbar (%s) – NICHT pushen." % e)
        return False
    weg = sorted(k for k in a if k not in n)
    if weg and os.environ.get("MW_SIM_IM_REPO") == "1":
        print("  ⚠ MW_SIM_IM_REPO=1: ohne Anhang gewollt – %s" % (", ".join(k for k in weg if k.startswith("anhang.")) or "-"))
        weg = [k for k in weg if not k.startswith("anhang.")]
    if weg:
        print("✗ versions.json: signierte Einträge von origin/main fehlen im neuen Stand – NICHT pushen:")
        for k in weg:
            print("  sim.%s (auf main: %s)%s" % (k, a[k], " – zuerst: python3 werkzeuge/%s holen %s, dann nochmals signieren"
                                                % ("pi_asset.py" if k == "pi" else "sim_anhang.py", a[k]) if k == "pi" or k.startswith("anhang.") else ""))
        return False
    print("· signierte Simulator-Einträge: %d auf main, alle noch da: ok" % len(a))
    return True


def hook_einrichten():
    gd = subprocess.run(["git", "-C", ROOT, "rev-parse", "--git-common-dir"], capture_output=True, text=True).stdout.strip()
    if not gd:
        print("kein git-Ordner")
        return 1
    hd = os.path.join(gd if os.path.isabs(gd) else os.path.join(ROOT, gd), "hooks")
    os.makedirs(hd, exist_ok=True)
    p = os.path.join(hd, "pre-push")
    if os.path.exists(p) and "release_pruefen.py" not in open(p, encoding="utf-8", errors="replace").read():
        print("Es gibt schon einen anderen pre-push hook (%s) – nichts geändert." % p)
        return 1
    with open(p, "w", encoding="utf-8") as f:
        f.write(HOOK)
    os.chmod(p, 0o755)
    print("pre-push hook eingerichtet: %s (prüft nur Pushes auf main)" % p)
    return 0


def main(argv):
    if argv[:1] == ["--hook"]:
        return hook_einrichten()
    ohne_ci = "--ohne-ci" in argv
    sha = argv[argv.index("--sha") + 1] if "--sha" in argv and argv.index("--sha") + 1 < len(argv) else "HEAD"
    sha = subprocess.run(["git", "-C", ROOT, "rev-parse", sha], capture_output=True, text=True).stdout.strip() or sha
    schritte = [
        lambda: nichts_halb(),
        lambda: nichts_verloren(sha),
        lambda: lauf([sys.executable, os.path.join(HIER, "update_uebergang_test.py"), "--nur", "stand", "--streng", "--ohne-netz"],
                     "update_uebergang_test --nur stand --streng"),
        lambda: lauf([sys.executable, os.path.join(HIER, "versionen.py"), "--pruefen"], "versionen.py --pruefen"),
        lambda: lauf([sys.executable, os.path.join(HIER, "geheimnis_scan.py")], "geheimnis_scan"),
    ]
    if not ohne_ci:
        ci_sha = signier_eltern(sha) or sha
        if ci_sha != sha:
            print("· %s ist ein Signier-Commit (nur %s) – es zählt das CI des Inhalts-Commits %s; der Signier-Commit selbst wird "
                  "auf main getestet" % (sha[:10], " / ".join(SIGNIER_DATEIEN), ci_sha[:10]))
        schritte.append(lambda: lauf(["bash", os.path.join(HIER, "ci_status.sh"), ci_sha, "--warten", "--fehler", "--sha", ci_sha],
                                     "CI genau des Commits %s" % ci_sha[:10]))
    for s in schritte:
        if not s():
            return 1
    print("Alles grün – %s darf auf main%s." % (sha[:10], "" if not ohne_ci else " (CI nicht geprüft: --ohne-ci)"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
