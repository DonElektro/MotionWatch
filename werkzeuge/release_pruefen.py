#!/usr/bin/env python3
"""Tor vor dem Push auf main (Übergaben Nr 11 / 12 / 13, docs/Uebergaben_Pruefung.md) – ersetzt die Prüfungen, die bisher nur in
den Release-Skripten ausserhalb des Repositorys standen (rel_mw.sh, rel_sim.sh, pub.sh; nach einem Neustart der Umgebung weg).

    python3 werkzeuge/release_pruefen.py                  # alles, dazu das CI GENAU dieses Commits (ci_status.sh --sha HEAD --warten)
    python3 werkzeuge/release_pruefen.py --ohne-ci        # nur die lokalen Prüfungen (z. B. vor dem Signieren)
    python3 werkzeuge/release_pruefen.py --hook           # als git pre-push hook einrichten (nur in DIESER Kopie, .git/hooks)

Prüft der Reihe nach und hält beim ersten Fehler an (Exit 1, «NICHT pushen»):
  1. nichts halb: keine ungespeicherten Änderungen, keine unversionierte Programmdatei / Zusatz-ZIP / versions.json
     (02.12.: «git add» scheiterte, der Push lief trotzdem – Nr 12)
  2. update_uebergang_test.py --nur stand --streng --ohne-netz (versions.json, Signaturen, Dateien wie auf main)
  3. versionen.py --pruefen (drei Spuren, Brücke, Grösse)
  4. geheimnis_scan.py (kein Schlüssel im Repository, Nr 15)
  5. ohne --ohne-ci: CI-Lauf dieses Commits grün (Nr 13: der zusammengeführte Stand selbst, nicht seine Teile)
Der Hook prüft nur Pushes auf main (refs/heads/main); andere Zweige gehen ohne Prüfung.
"""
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
        lambda: lauf([sys.executable, os.path.join(HIER, "update_uebergang_test.py"), "--nur", "stand", "--streng", "--ohne-netz"],
                     "update_uebergang_test --nur stand --streng"),
        lambda: lauf([sys.executable, os.path.join(HIER, "versionen.py"), "--pruefen"], "versionen.py --pruefen"),
        lambda: lauf([sys.executable, os.path.join(HIER, "geheimnis_scan.py")], "geheimnis_scan"),
    ]
    if not ohne_ci:
        schritte.append(lambda: lauf(["bash", os.path.join(HIER, "ci_status.sh"), sha, "--warten", "--fehler", "--sha", sha],
                                     "CI genau dieses Commits %s" % sha[:10]))
    for s in schritte:
        if not s():
            return 1
    print("Alles grün – %s darf auf main%s." % (sha[:10], "" if not ohne_ci else " (CI nicht geprüft: --ohne-ci)"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
