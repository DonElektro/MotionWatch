#!/usr/bin/env python3
"""Vorlauf starten, immer mit Probe-Version (Besitzer 25.12.2026, 01:51, Codewort: «Neues immer an einer Probe-Version prüfen. Das baue
ich in ein Skript ein, damit es niemand vergessen kann.»)

  python3 werkzeuge/vorlauf.py                  # im Arbeitsordner des Zweigs: wip-abc / real-abc -> vor-abc
  python3 werkzeuge/vorlauf.py --ziel vor-xyz   # anderer Name
  python3 werkzeuge/vorlauf.py --probe          # nur zeigen, was es täte (baut und pusht nichts)

Warum: die Tests auf GitHub nehmen die neueste GEBAUTE Datei. Ohne neuen Bau prüfen sie die letzte Version statt der neuen Quelle.
  - quelle/ geändert, noch nicht gebaut: Probe-Bau mit freier Nummer (X.Y+1.0) samt Probe-Eintrag «neu_punkte» in einem Wegwerf-Ordner
  - quelle/ geändert, eigene neue Nummer schon gebaut (real-*): kein zweiter Bau, nur «bauen.py --pruefen»
  - der Zweig setzt auf einer gebauten, noch nicht veröffentlichten Version auf (Vorgänger, sein Zweig real-XYZ liegt auf origin) und
    quelle/ ist seither geändert: Probe-Bau mit der nächsten Nummer, der Vorgänger bleibt unberührt
  - quelle/ nicht geändert (Werkzeuge, Simulator, Gehäuse …): kein Bau
Gepusht wird immer EIN eigener Commit «Nur Vorlauf: …» (nie mit [skip ci]) und nur auf vor-*. Dein Zweig und dein Ordner bleiben, wie sie
sind. Den Probe-Commit nie übernehmen. Ein älterer Stand auf vor-<name> wird ersetzt, wenn er auch «Nur Vorlauf» heisst oder im Zweig enthalten ist.

Beim ersten Fehler Schluss, gepusht wird dann nichts. Exit: 0 gut · 1 abgebrochen · 3 gepusht, aber nicht bestätigt oder kein Lauf gefunden.
Die Wache dazu (wache) ruft ci_auswahl.py am Anfang jedes Vorlaufs auf. Test: werkzeuge/vorlauf_test.py."""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

REPO_GH = os.environ.get("CI_REPO", "DonElektro/MotionWatch")
ZIEL_RE = re.compile(r"vor-[A-Za-z0-9][A-Za-z0-9._-]*")
DATEI_RE = re.compile(r"webcam_bewegung_(\d{1,3})_(\d{1,3})_(\d{1,3})\.py")
KENNWORT = "Nur Vorlauf"
UIG = "simulator3d/ui_gemeinsam.json"
KLEIN = {"de": "Probe-Version, nur für die Tests.", "en": "Trial version, only for the tests.", "fr": "Version d’essai, seulement pour les tests.",
         "it": "Versione di prova, solo per i test.", "rm": "Versiun d’emprova, mo per ils tests."}


class Stopp(Exception):
    pass


# ---- the guard (also used by ci_auswahl.py) ----------------------------------------------------------------------------------
def quelle_geaendert(dateien):
    return any(d.startswith("quelle/") and d != "quelle/THEMEN.md" for d in dateien)


def app_version(text):
    m = re.search(r'^APP_VERSION = "(\d+\.\d+\.\d+)"', text, re.M)
    return m.group(1) if m else ""


def dateiname(v):
    return "webcam_bewegung_%s.py" % v.replace(".", "_")


def wache(dateien, text010, baum):
    """dateien = files changed against main, text010 = quelle/010_grundlagen.py, baum = file names in the root of the commit
    -> "" or the red message: quelle/ is changed, but the program file of its number is not a new one of this branch"""
    v = app_version(text010)
    if not quelle_geaendert(dateien) or (v and dateiname(v) in dateien and dateiname(v) in baum):
        return ""
    return ("quelle/ ist geändert, aber es ist keine Probe-Version dabei: die Tests würden die alte Version %s prüfen. "
            "Richtig, im Arbeitsordner des Zweigs: python3 werkzeuge/vorlauf.py" % (v or "?"))


# ---- the start ---------------------------------------------------------------------------------------------------------------
def ruf(cwd, *cmd):
    """a list, never a shell -> (exit code, output, errors)"""
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, errors="replace")
    except OSError as e:
        return 127, "", str(e)
    return r.returncode, r.stdout, r.stderr


def git(cwd, *a):
    rc, out, err = ruf(cwd, "git", *a)
    if rc != 0:
        raise Stopp("git %s: %s" % (" ".join(a[:3]), (err or out).strip()[-400:]))
    return out.strip()


def ziel_name(zweig, ziel):
    if not ziel:
        if zweig in ("", "HEAD", "main", "integration"):
            raise Stopp("auf «%s» gibt es keinen Namen für den Vorlauf – --ziel vor-<name> angeben" % (zweig or "?"))
        ziel = "vor-" + re.sub(r"^(wip|real|vor)-", "", zweig).replace("/", "-")
    if not ZIEL_RE.fullmatch(ziel) or ".." in ziel or ziel.endswith((".", ".lock")):
        raise Stopp("Ziel «%s» abgelehnt: gepusht wird nur auf vor-<name>, nie auf main, real-* oder wip-*" % ziel)
    return ziel


def probenummer(namen, v):
    """a free number X.Y+1.0 above every program file in «namen» and above v"""
    alle = [tuple(map(int, m.groups())) for m in map(DATEI_RE.fullmatch, namen) if m] + [tuple(map(int, v.split(".")))]
    return "%d.%d.0" % (max(alle)[0], max(alle)[1] + 1)


def neuerung(text, nummer):
    """ui_gemeinsam.json with a trial entry «neu_punkte» / «moveeye» for this number (unchanged when there is one)"""
    if nummer in json.loads(text)["neu_punkte"]["moveeye"]:
        return text
    m = re.search(r'"neu_punkte"\s*:\s*\{.*?\n(\s*)"moveeye"\s*:\s*\{\n', text, re.S)
    if not m:
        raise Stopp("%s: Stelle «neu_punkte» / «moveeye» nicht gefunden" % UIG)
    zeile = '%s "%s": %s,\n' % (m.group(1), nummer, json.dumps({"keine": "Probe-Version für den Vorlauf", "klein": KLEIN}, ensure_ascii=False))
    neu = text[:m.end()] + zeile + text[m.end():]
    if nummer not in json.loads(neu)["neu_punkte"]["moveeye"]:
        raise Stopp("%s: Probe-Eintrag steht am falschen Ort" % UIG)
    return neu


def vorgaenger(root, zweig, sha, v):
    """the built program file of number v is not on main: does it belong to another branch (real-5360 for 5.36.0), and has quelle/ changed
    since? -> name of that branch or "" (own number: an outdated build stays a stop)"""
    name = "real-" + v.replace(".", "")
    if zweig == name or not git(root, "ls-remote", "origin", "refs/heads/" + name):
        return ""
    git(root, "fetch", "-q", "origin", "refs/heads/" + name)
    kopf = git(root, "rev-parse", "FETCH_HEAD")
    bau = git(root, "log", "-1", "--format=%H", sha, "--", dateiname(v))         # the commit that built this file, here in the branch
    if not bau or ruf(root, "git", "merge-base", "--is-ancestor", bau, kopf)[0] != 0:
        return ""
    seither = git(root, "diff", "--name-only", "--no-renames", bau, sha, "--", "quelle").split("\n")
    return name if quelle_geaendert(seither) else ""


def bauen(root, sha, nummer):
    """trial build in a throw-away worktree -> tree of the result"""
    tmp = tempfile.mkdtemp(prefix="moveeye_vorlauf_")
    w = os.path.join(tmp, "w")
    try:
        git(root, "worktree", "add", "-q", "--detach", w, sha)
        p = os.path.join(w, *UIG.split("/"))
        with open(p, encoding="utf-8", newline="") as f:
            text = f.read()
        with open(p, "w", encoding="utf-8", newline="") as f:
            f.write(neuerung(text, nummer))
        for args in (["--version", nummer, "--neue-version", "Probe-Version, nur für den Vorlauf"], ["--pruefen"]):
            rc, out, err = ruf(w, sys.executable, os.path.join(w, "werkzeuge", "bauen.py"), *args)
            if rc != 0:
                raise Stopp("bauen.py %s ist rot (Exit %d):\n%s" % (args[0], rc, (out + err).strip()[-1500:]))
        git(w, "add", "-A")
        weg = git(w, "diff", "--cached", "--name-only", "--no-renames", "--diff-filter=D", sha)
        if weg:
            raise Stopp("der Probe-Bau würde Dateien entfernen: " + weg.replace("\n", ", "))
        if dateiname(nummer) not in git(w, "diff", "--cached", "--name-only", "--no-renames", "--diff-filter=A", sha).split("\n"):
            raise Stopp("der Probe-Bau hat %s nicht geschrieben" % dateiname(nummer))
        return git(w, "write-tree")
    finally:
        ruf(root, "git", "worktree", "remove", "--force", w)
        shutil.rmtree(tmp, ignore_errors=True)
        ruf(root, "git", "worktree", "prune")


def starten(a, cwd=None, pause=5):
    root = git(cwd or os.getcwd(), "rev-parse", "--show-toplevel")
    zweig = git(root, "rev-parse", "--abbrev-ref", "HEAD")
    ziel = ziel_name(zweig, a.ziel)
    if git(root, "status", "--porcelain"):
        raise Stopp("Arbeitsstand nicht sauber: zuerst committen (geprüft wird nur, was committet ist)")
    git(root, "fetch", "-q", "origin", "refs/heads/main:refs/remotes/origin/main")
    sha, main = git(root, "rev-parse", "HEAD"), git(root, "rev-parse", "origin/main")
    dateien = [x for x in git(root, "diff", "--name-only", "--no-renames", git(root, "merge-base", main, sha), sha).split("\n") if x]
    if not dateien:
        raise Stopp("der Zweig ist gleich wie main – nichts zu prüfen")
    baum, baum_main = (git(root, "ls-tree", "--name-only", x).split("\n") for x in (sha, main))
    text010 = git(root, "show", sha + ":quelle/010_grundlagen.py")
    v, nummer, vor = app_version(text010), "", ""
    if not v:
        raise Stopp("APP_VERSION in quelle/010_grundlagen.py nicht gefunden")
    if not quelle_geaendert(dateien):
        was = "ohne Bau (quelle/ ist nicht geändert)"
    elif dateiname(v) in baum and dateiname(v) not in baum_main and not (vor := vorgaenger(root, zweig, sha, v)):
        was = "mit der schon gebauten Version %s (kein zweiter Bau)" % v
    else:
        nummer = probenummer(baum + baum_main, v)
        was = "mit Probe-Version %s" % nummer + (" (setzt auf der gebauten %s von %s auf)" % (v, vor) if vor else "")
    print("Vorlauf %s @ %s -> %s, %s" % (zweig, sha[:10], ziel, was), flush=True)

    alt = git(root, "ls-remote", "origin", "refs/heads/" + ziel).split("\t")[0]
    if alt:                                                  # replaced only when it is a pre-run commit or part of this branch
        git(root, "fetch", "-q", "origin", "refs/heads/" + ziel)
        if not git(root, "log", "-1", "--format=%s", alt).startswith(KENNWORT) and ruf(root, "git", "merge-base", "--is-ancestor", alt, sha)[0] != 0:
            raise Stopp("auf %s liegt fremde Arbeit (%s) – anderen Namen nehmen: --ziel vor-<name>" % (ziel, alt[:10]))
    if a.probe:
        print("PROBE: nichts gebaut, nichts gepusht" + (" (%s auf %s würde ersetzt)" % (alt[:10], ziel) if alt else ""))
        return 0
    if nummer:
        baum_sha = bauen(root, sha, nummer)
    else:
        if quelle_geaendert(dateien):
            rc, out, err = ruf(root, sys.executable, os.path.join(root, "werkzeuge", "bauen.py"), "--pruefen")
            if rc != 0:
                raise Stopp("die gebaute Version %s passt nicht zu quelle/ – zuerst bauen:\n%s" % (v, (out + err).strip()[-1500:]))
        baum_sha = git(root, "rev-parse", sha + "^{tree}")
    neu = git(root, "commit-tree", baum_sha, "-p", sha, "-m", "%s: %s @ %s, %s (nicht übernehmen)" % (KENNWORT, zweig, sha[:10], was))
    rc, out, err = ruf(root, "git", "push", "--force-with-lease=refs/heads/%s:%s" % (ziel, alt), "origin", "%s:refs/heads/%s" % (neu, ziel))
    if rc != 0:
        raise Stopp("Push auf %s abgelehnt: %s" % (ziel, err.strip()[-400:]))
    if git(root, "ls-remote", "origin", "refs/heads/" + ziel).split("\t")[0] != neu:
        print("ROT: gepusht, aber %s steht nicht auf %s" % (neu[:10], ziel))
        return 3
    print("gepusht: %s auf %s" % (neu, ziel), flush=True)
    for _ in range(24):
        rc, out, _err = ruf(root, "gh", "run", "list", "-R", REPO_GH, "--workflow", "vorlauf.yml", "--commit", neu, "-L", "1", "--json", "databaseId")
        try:
            lauf = json.loads(out)[0]["databaseId"] if rc == 0 else None
        except (ValueError, LookupError, TypeError):
            lauf = None
        if lauf:
            print("GESTARTET: Vorlauf #%s – warten: CI_NAME=Vorlauf werkzeuge/ci_status.sh %s --warten --fehler" % (lauf, neu[:10]))
            return 0
        time.sleep(pause)
    print("ROT: gepusht, aber kein Lauf gefunden – nachsehen: CI_NAME=Vorlauf werkzeuge/ci_status.sh " + ziel)
    return 3


def argumente(argv=None):
    ap = argparse.ArgumentParser(description="Vorlauf mit Probe-Version starten")
    ap.add_argument("--ziel", default="", help="vor-<name> (sonst aus dem Namen des Zweigs)")
    ap.add_argument("--probe", action="store_true", help="nur zeigen, was es täte")
    return ap.parse_args(argv)


def main(argv=None, **k):
    try:
        return starten(argumente(argv), **k)
    except Stopp as e:
        print("ABBRUCH, nichts gepusht: %s" % e)
        return 1


if __name__ == "__main__":
    sys.exit(main())
