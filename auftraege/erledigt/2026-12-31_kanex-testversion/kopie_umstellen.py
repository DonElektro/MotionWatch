#!/usr/bin/env python3
"""Stellt die Entwickler-Kopie auf die Testversion mit der Controller-Steuerung (feste Fassung) oder zurück auf main.
Ändert nie Eigenes: gibt es dort eigene Änderungen, hört es auf. Startet nichts.
  python3 kopie_umstellen.py            # auf die Testversion
  python3 kopie_umstellen.py --zurueck  # zurück auf main"""
import os, subprocess, sys
ZWEIG, SOLL, VERSION = "vor-kanex-4", "acb698d7f80a15ac7c36d57e7a9b629c053cc6aa", "5.50.0"


def git(ordner, *a, zeit=900):
    r = subprocess.run(["git", "-C", ordner, *a], capture_output=True, text=True, timeout=zeit)
    return r.returncode, (r.stdout + r.stderr).strip()


def ende(text, code=1):
    print(text); sys.exit(code)


hier = os.path.dirname(os.path.abspath(__file__))
rc, liste = git(hier, "worktree", "list", "--porcelain")
if rc or not liste.startswith("worktree "):
    ende("FEHLER: keine Entwickler-Kopie gefunden")
kopie = liste.splitlines()[0][len("worktree "):]                    # the first entry is always the main copy, not the folder of the task
if not os.path.isfile(os.path.join(kopie, "werkzeuge", "bauen.py")):
    ende("FEHLER: das ist keine Entwickler-Kopie von MoveEye")
rc, stand = git(kopie, "status", "--porcelain")
if rc:
    ende("FEHLER: git status ging nicht")
if stand:
    ende("STOPP: %d eigene Änderungen in der Entwickler-Kopie, nichts angefasst" % len(stand.splitlines()))
rc, zweig = git(kopie, "rev-parse", "--abbrev-ref", "HEAD")
rc2, kopf = git(kopie, "rev-parse", "HEAD")
if "--zurueck" in sys.argv:
    rc, aus = git(kopie, "switch", "main")
    ende("FERTIG: die Entwickler-Kopie steht wieder auf main", 0) if rc == 0 else ende("FEHLER beim Zurückstellen: " + aus[-200:])
if kopf == SOLL:
    ende("FERTIG: die Entwickler-Kopie stand schon auf der Testversion %s" % VERSION, 0)
if zweig != "main":
    ende("STOPP: die Entwickler-Kopie steht nicht auf main, nichts angefasst")
rc, aus = git(kopie, "fetch", "--no-tags", "--depth", "50", "origin", ZWEIG)
if rc:
    ende("FEHLER beim Holen, nichts geändert: " + aus[-200:])
rc, neu = git(kopie, "rev-parse", "FETCH_HEAD")
if neu != SOLL:
    ende("STOPP: auf GitHub liegt nicht die erwartete Fassung, nichts geändert")
rc, aus = git(kopie, "switch", "--detach", SOLL)
if rc:
    ende("FEHLER beim Umstellen: " + aus[-200:])
with open(os.path.join(kopie, "quelle", "010_grundlagen.py"), encoding="utf-8") as f:
    if 'APP_VERSION = "%s"' % VERSION not in f.read():
        git(kopie, "switch", "main"); ende("FEHLER: falsche Version, zurück auf main")
print("FERTIG: die Entwickler-Kopie steht auf der Testversion %s (%s)" % (VERSION, SOLL[:10]))
