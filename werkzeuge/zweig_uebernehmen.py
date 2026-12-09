#!/usr/bin/env python3
"""Ergebnis eines Helfers übernehmen – genau den GEMELDETEN Commit (Übergaben Nr 17, docs/Uebergaben_Pruefung.md).

    python3 werkzeuge/zweig_uebernehmen.py real-xyz <commit>        # git merge --no-ff <commit> in den ausgecheckten Zweig
    python3 werkzeuge/zweig_uebernehmen.py real-xyz <commit> --nur-pruefen

Holt den Zweig (git fetch origin <zweig>), prüft: der Commit gehört zum Zweig (Vorfahre seines Kopfs); ist der Kopf NEUER als
der gemeldete Commit (der Helfer hat danach noch gepusht), wird das gemeldet und trotzdem nur der gemeldete Commit gemergt –
die neueren Commits bleiben draussen (Liste). Arbeitsstand muss sauber sein. Exit 1 bei Problem oder Merge-Konflikt
(dann ist der Merge abgebrochen, nichts halb). Pusht nichts.
"""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def git(*a, ok=(0,)):
    r = subprocess.run(["git", "-C", ROOT] + list(a), capture_output=True, text=True)
    if r.returncode not in ok:
        raise SystemExit("git %s: %s" % (" ".join(a), (r.stderr or r.stdout).strip()[-400:]))
    return r


def main(argv):
    if len(argv) < 2 or not re.fullmatch(r"[A-Za-z0-9._/-]+", argv[0]) or not re.fullmatch(r"[0-9a-f]{7,40}", argv[1]):
        print(__doc__)
        return 2
    zweig, kurz, nur = argv[0], argv[1], "--nur-pruefen" in argv
    if zweig in ("main", "integration") or ".." in zweig:
        print("Zweig «%s» nicht erlaubt – nur Arbeitszweige (real-…, einsendung/…)." % zweig)
        return 1
    git("fetch", "-q", "origin", "+refs/heads/%s:refs/remotes/origin/%s" % (zweig, zweig))
    kopf = git("rev-parse", "origin/" + zweig).stdout.strip()
    r = git("rev-parse", "-q", "--verify", kurz + "^{commit}", ok=(0, 1))
    sha = r.stdout.strip()
    if not sha:
        print("Commit %s nicht gefunden (auch nicht im Zweig %s)." % (kurz, zweig))
        return 1
    if git("merge-base", "--is-ancestor", sha, kopf, ok=(0, 1)).returncode != 0:
        print("Commit %s gehört nicht zum Zweig %s (Kopf %s) – nichts übernommen." % (sha[:10], zweig, kopf[:10]))
        return 1
    if kopf != sha:
        mehr = git("log", "--oneline", "%s..%s" % (sha, kopf)).stdout.strip().splitlines()
        print("ACHTUNG: der Zweig %s ist weiter als gemeldet (%d Commit(s) nach %s) – sie werden NICHT übernommen:" % (zweig, len(mehr), sha[:10]))
        for z in mehr[:20]:
            print("  · " + z)
    else:
        print("Zweigkopf = gemeldeter Commit %s." % sha[:10])
    if nur:
        return 0
    if git("status", "--porcelain", "--untracked-files=no").stdout.strip():
        print("Arbeitsstand nicht sauber – zuerst committen; nichts übernommen.")
        return 1
    m = git("merge", "--no-ff", "--no-edit", "-m", "Übernommen: %s bei %s (gemeldeter Commit)" % (zweig, sha[:10]), sha, ok=(0, 1))
    if m.returncode != 0:
        git("merge", "--abort", ok=(0, 1, 128))
        print("Merge-Konflikt – abgebrochen, nichts halb übernommen:\n" + m.stdout.strip()[-800:])
        return 1
    print("Übernommen: %s (%s)." % (sha[:10], zweig))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
