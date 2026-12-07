#!/usr/bin/env python3
"""Ergebnis einer früheren Einsendung in die Arbeitskopie holen (für Ketten von Pi-Aufträgen).

    python3 werkzeuge/einsendung_holen.py <auftrags-ordner>      z. B. 2026-12-06_menue-web-1
    python3 werkzeuge/einsendung_holen.py einsendung/<zweig>      eine ganze Einsendung (auch ohne Auftrag; ersetzt merge3.sh)
    python3 werkzeuge/einsendung_holen.py --zweig <zweig> <datei> …   Dateien aus einem Zweig einsendung/… oder real-…

Holt den Zweig einsendung/<datum>_auftrag-<ordner> (git fetch) und prüft den KOPF von notiz.md (bis zur ersten «## »):
nur «- **Ergebnis:** fertig» zählt – ein zitiertes «Ergebnis: fertig» im Bericht darunter nie (Übergaben Nr 8). Meldet der
Kopf «teilweise» oder der Bericht eine Zeile «Ergebnis: teilweise / partially», hält die Kette an (Nr 9).
Übernommen wird mit 3 Wegen (Übergaben P1, Nr 1 / 10): Basis = der Commit aus «**Grundlage:** … Commit <sha>», ours = die
Datei im Arbeitsstand, theirs = die Datei der Einsendung (`git merge-file`). Eine parallele Änderung im Arbeitsstand bleibt
so erhalten. Konflikte (auch: Datei im Arbeitsstand gelöscht, in der Grundlage da; neu in der Einsendung, im Arbeitsstand
schon anders da; Binärdatei auf beiden Seiten geändert) → Liste, Exit 1, NICHTS geschrieben (nie halb).
Ohne Grundlage-Commit (oder nicht auffindbar) → Exit 1 mit Hinweis, nichts geschrieben.
Exit 1 auch, wenn die Einsendung fehlt oder nicht fertig ist – dann den Auftrag NICHT weiterführen, nur berichten.
Löscht nichts, pusht nichts.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def git(*a, binary=False):
    r = subprocess.run(["git", "-C", ROOT] + list(a), capture_output=True)
    if r.returncode:
        raise SystemExit("git %s: %s" % (" ".join(a), r.stderr.decode("utf-8", "replace").strip()))
    return r.stdout if binary else r.stdout.decode("utf-8", "replace")


def pfad_pruefen(pfad):
    ziel = os.path.normpath(os.path.join(ROOT, pfad))
    if not ziel.startswith(ROOT + os.sep) or os.sep + ".git" + os.sep in ziel + os.sep:
        raise SystemExit("unerlaubter Pfad: " + pfad)
    return ziel


def schreiben(pfad, daten):
    ziel = pfad_pruefen(pfad)
    os.makedirs(os.path.dirname(ziel), exist_ok=True)
    with open(ziel, "wb") as f:
        f.write(daten)
    print("  ←", pfad)


def holen(zweig):
    """fetch exactly this branch into refs/remotes/origin/<zweig> – also in a single-branch clone (Entwickler-Kopie on the Pi)"""
    git("fetch", "-q", "origin", "+refs/heads/%s:refs/remotes/origin/%s" % (zweig, zweig))


def aus_zweig(zweig, dateien):
    # Nr 19: only submissions and helper branches, never workflow files
    if not re.fullmatch(r"(einsendung|real)[-/][A-Za-z0-9._/-]+", zweig) or ".." in zweig:
        print("Zweig «%s» nicht erlaubt – nur einsendung/… oder real-…" % zweig)
        return 1
    weg = [d for d in dateien if os.path.normpath(d).split(os.sep)[0] == ".github"]
    if weg:
        print("nicht erlaubt (.github/ nur von Hand): " + ", ".join(weg))
        return 1
    holen(zweig)
    for d in dateien:
        schreiben(d, git("show", "origin/%s:%s" % (zweig, d), binary=True))
    return 0


def notiz_kopf(notiz):
    """head of notiz.md (up to the first «## …») - as pa_notiz_head on the Pi (Teil 639zzzzzzzt)"""
    return re.split(r"\n##\s", notiz, maxsplit=1)[0]


def ergebnis(notiz):
    """-> (ok, text): ok only for «- **Ergebnis:** fertig» in the head, and no «Ergebnis: teilweise» in the report"""
    kopf = notiz_kopf(notiz)
    m = re.search(r"^- \*\*Ergebnis:\*\*\s*(.*?)\s*$", kopf, re.M)
    st = m.group(1) if m else ""
    if re.match(r"(?i)(teilweise|partially|partial)\b", st):
        return False, "teilweise laut Kopf («%s») – Kette anhalten, Rest offen" % st[:120]
    if st != "fertig":
        return False, "nicht «fertig» laut Kopf («%s») – Kette anhalten" % (st[:120] or "kein «Ergebnis:» im Kopf")
    rest = notiz[len(kopf):]
    t = re.search(r"(?im)^[\s>*_#-]*\**\s*(Ergebnis|Result)\s*:?\**\s*:?\s*\**\s*(teilweise|partially|partial)\b[^\n]*", rest)
    if t:
        return False, ("Kopf «fertig», aber der Bericht meldet «%s» – als «teilweise» behandelt, Kette anhalten "
                       "(→ Pi: pa_verdict soll das im Kopf melden)" % " ".join(t.group(0).replace("*", "").split())[:120])
    return True, "fertig"


def grundlage(notiz):
    """the commit from «- **Grundlage:** … Commit <sha>» in the head of notiz.md ("" if missing)"""
    m = re.search(r"^- \*\*Grundlage:\*\*[^\n]*?\bCommit\s+([0-9a-f]{7,40})\b", notiz_kopf(notiz), re.M)
    return m.group(1) if m else ""


def commit_finden(kurz, ref):
    """full sha of the base commit (fetches main once if this clone does not have it yet) - "" if not found / ambiguous"""
    for versuch in range(2):
        r = subprocess.run(["git", "-C", ROOT, "rev-parse", "-q", "--verify", kurz + "^{commit}"], capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip():
            voll = r.stdout.strip()
            anc = subprocess.run(["git", "-C", ROOT, "merge-base", "--is-ancestor", voll, ref], capture_output=True)
            return voll if anc.returncode == 0 else ""
        if versuch == 0:
            subprocess.run(["git", "-C", ROOT, "fetch", "-q", "origin", "main"], capture_output=True)
    return ""


def blob(ref, pfad):
    r = subprocess.run(["git", "-C", ROOT, "show", "%s:%s" % (ref, pfad)], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def drei_wege(rel, base, ours, theirs):
    """-> (bytes | None, problem): None = keep the work state as it is; problem = conflict text"""
    if theirs == ours:
        return None, ""                                    # already the same
    if base is None:
        if ours is None:
            return theirs, ""                              # new file
        return None, "neu in der Einsendung, im Arbeitsstand aber schon anders da"
    if ours is None:
        if theirs == base:
            return None, ""                                # unchanged by the Pi, deleted here: stays deleted
        return None, "im Arbeitsstand gelöscht / umbenannt (in der Grundlage da), von der Einsendung geändert"
    if theirs == base:
        return None, ""                                    # the Pi did not change it: the work state wins
    if ours == base:
        return theirs, ""                                  # only the Pi changed it
    if b"\0" in base + ours + theirs:
        return None, "Binärdatei auf beiden Seiten geändert"
    tmp = tempfile.mkdtemp(prefix="einsendung_3w_")
    try:
        pf = {}
        for k, d in (("ours", ours), ("base", base), ("theirs", theirs)):
            pf[k] = os.path.join(tmp, k)
            with open(pf[k], "wb") as f:
                f.write(d)
        r = subprocess.run(["git", "merge-file", "-p", "-L", "Arbeitsstand", "-L", "Grundlage", "-L", "Einsendung",
                            pf["ours"], pf["base"], pf["theirs"]], capture_output=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if r.returncode == 0:
        return r.stdout, ""
    if r.returncode > 0:
        return None, "%d Konflikt(e) im Text (beide Seiten haben dieselbe Stelle geändert)" % r.returncode
    return None, "git merge-file: " + r.stderr.decode("utf-8", "replace").strip()[:120]


def aus_einsendung(ordner):
    direkt = ordner.startswith("einsendung/")             # a whole branch (also submissions without a task, as merge3.sh did)
    if direkt and (not re.fullmatch(r"einsendung/[A-Za-z0-9._-]+", ordner)):
        print("Zweig «%s» nicht erlaubt." % ordner)
        return 1
    muster = "refs/heads/" + ordner if direkt else "refs/heads/einsendung/*_auftrag-" + ordner
    namen = [z.split("refs/heads/", 1)[1] for z in git("ls-remote", "origin", muster).split("\n") if "refs/heads/" in z]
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
        if n.endswith("/notiz.md") and n.count("/") == 2 and (direkt or n.endswith("_auftrag-%s/notiz.md" % ordner)):
            pre = n[:-len("notiz.md")]
    if not pre:
        print("Einsendung %s ohne notiz.md." % ref)
        return 1
    notiz = git("show", "%s:%snotiz.md" % (ref, pre))
    ok, warum = ergebnis(notiz)
    if direkt and "**Ergebnis:**" not in notiz_kopf(notiz):
        ok = True                                          # a submission by hand (Entwickler-Kopie) has no «Ergebnis»
    if not ok:
        print("Einsendung %s: %s." % (ref, warum))
        return 1
    kurz = grundlage(notiz)
    if not kurz:
        print("Einsendung %s ohne «Grundlage … Commit <sha>» in notiz.md – 3-Wege-Übernahme nicht möglich, nichts übernommen.\n"
              "  Von Hand: Dateien unter %s mit dem Arbeitsstand vergleichen." % (ref, pre))
        return 1
    basis = commit_finden(kurz, ref)
    if not basis:
        print("Grundlage-Commit %s der Einsendung %s nicht gefunden (flacher Klon? kein Vorfahre der Einsendung?) – nichts übernommen.\n"
              "  Abhilfe: git fetch --unshallow origin (oder --deepen=200), dann nochmals." % (kurz, ref))
        return 1
    print("Hole %s (3 Wege, Grundlage %s)" % (ref, basis[:10]))
    plan, konflikte = [], []
    for n in namen:
        if not n.startswith(pre):
            continue
        rel = n[len(pre):]
        if rel == "notiz.md" or rel.startswith("berichte/") or (rel.startswith("auftraege/") and rel.count("/") >= 2 and not rel.startswith("auftraege/_vorlage/")) or rel in ("LANDKARTE.md", "moveeye_start.json", "moveeye_start.py") or rel.split("/")[-1].startswith(".") \
                or rel.startswith(("webcam_bewegung_", "moveeye_daten_")):
            continue
        ziel = pfad_pruefen(rel)
        ours = open(ziel, "rb").read() if os.path.isfile(ziel) else None
        daten, problem = drei_wege(rel, blob(basis, rel), ours, git("show", "%s:%s" % (ref, n), binary=True))
        if problem:
            konflikte.append((rel, problem))
        elif daten is not None:
            plan.append((rel, daten))
        else:
            print("  =  %s (Arbeitsstand bleibt)" % rel)
    if konflikte:
        print("KONFLIKT – nichts übernommen (%d Datei(en)), Kette anhalten:" % len(konflikte))
        for rel, problem in konflikte:
            print("  ✗ %s: %s" % (rel, problem))
        print("  Von Hand zusammenführen (Grundlage %s, Einsendung %s:%s…)." % (basis[:10], ref, pre))
        return 1
    for rel, daten in plan:                                # only now: everything merged cleanly
        schreiben(rel, daten)
    return 0


def main(argv):
    if len(argv) >= 3 and argv[0] == "--zweig":
        return aus_zweig(argv[1], argv[2:])
    if len(argv) == 1 and not argv[0].startswith("-"):
        return aus_einsendung(argv[0])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
