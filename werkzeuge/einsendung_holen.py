#!/usr/bin/env python3
"""Ergebnis einer früheren Einsendung in die Arbeitskopie holen (für Ketten von Pi-Aufträgen).

    python3 werkzeuge/einsendung_holen.py <auftrags-ordner>      z. B. 2026-12-06_menue-web-1
    python3 werkzeuge/einsendung_holen.py --zweig <zweig> <datei> …   Dateien aus einem gewöhnlichen Zweig

Holt den Zweig einsendung/<datum>_auftrag-<ordner> (git fetch), prüft, dass notiz.md «Ergebnis: fertig» meldet,
und kopiert jede Datei unter eingang/<…>/ an ihren eigentlichen Ort (ohne notiz.md, berichte/, auftraege/).
Exit 1, wenn die Einsendung fehlt oder nicht fertig ist – dann den Auftrag NICHT weiterführen, nur berichten.
Löscht nichts, pusht nichts.
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def git(*a, binary=False):
    r = subprocess.run(["git", "-C", ROOT] + list(a), capture_output=True)
    if r.returncode:
        raise SystemExit("git %s: %s" % (" ".join(a), r.stderr.decode("utf-8", "replace").strip()))
    return r.stdout if binary else r.stdout.decode("utf-8", "replace")


def schreiben(pfad, daten):
    ziel = os.path.normpath(os.path.join(ROOT, pfad))
    if not ziel.startswith(ROOT + os.sep) or os.sep + ".git" + os.sep in ziel + os.sep:
        raise SystemExit("unerlaubter Pfad: " + pfad)
    os.makedirs(os.path.dirname(ziel), exist_ok=True)
    with open(ziel, "wb") as f:
        f.write(daten)
    print("  ←", pfad)


def holen(zweig):
    """fetch exactly this branch into refs/remotes/origin/<zweig> – also in a single-branch clone (Entwickler-Kopie on the Pi)"""
    git("fetch", "-q", "origin", "+refs/heads/%s:refs/remotes/origin/%s" % (zweig, zweig))


def aus_zweig(zweig, dateien):
    holen(zweig)
    for d in dateien:
        schreiben(d, git("show", "origin/%s:%s" % (zweig, d), binary=True))


def aus_einsendung(ordner):
    namen = [z.split("refs/heads/", 1)[1] for z in git("ls-remote", "origin", "refs/heads/einsendung/*_auftrag-" + ordner).split("\n")
             if "refs/heads/" in z]
    if not namen:
        print("Keine Einsendung für «%s» gefunden." % ordner)
        return 1
    for n in namen:
        holen(n)
    refs = ["origin/" + n for n in namen]
    if not refs:
        print("Keine Einsendung für «%s» gefunden." % ordner)
        return 1
    ref = sorted(refs)[-1]
    namen = [n for n in git("ls-tree", "-r", "--name-only", ref).split("\n") if n.startswith("eingang/")]
    pre = None
    for n in namen:
        if n.endswith("_auftrag-%s/notiz.md" % ordner) and n.count("/") == 2:
            pre = n[:-len("notiz.md")]
    if not pre:
        print("Einsendung %s ohne notiz.md." % ref)
        return 1
    notiz = git("show", "%s:%snotiz.md" % (ref, pre))
    if "**Ergebnis:** fertig" not in notiz:
        print("Einsendung %s ist nicht «fertig» – Kette anhalten." % ref)
        return 1
    print("Hole", ref)
    for n in namen:
        if not n.startswith(pre):
            continue
        rel = n[len(pre):]
        if rel == "notiz.md" or rel.startswith("berichte/") or (rel.startswith("auftraege/") and rel.count("/") >= 2 and not rel.startswith("auftraege/_vorlage/")) or rel in ("LANDKARTE.md", "moveeye_start.json", "moveeye_start.py") or rel.split("/")[-1].startswith(".") \
                or rel.startswith(("webcam_bewegung_", "moveeye_daten_")):
            continue
        schreiben(rel, git("show", "%s:%s" % (ref, n), binary=True))
    return 0


def main(argv):
    if len(argv) >= 3 and argv[0] == "--zweig":
        aus_zweig(argv[1], argv[2:])
        return 0
    if len(argv) == 1 and not argv[0].startswith("-"):
        return aus_einsendung(argv[0])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
