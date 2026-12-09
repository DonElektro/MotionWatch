#!/usr/bin/env python3
"""Geheimnis-Scan (Übergaben Nr 15, docs/Uebergaben_Pruefung.md): kein Schlüssel im Repository.

    python3 werkzeuge/geheimnis_scan.py            # alle Dateien, die git kennt (git grep, schnell) – so läuft es im CI «basis»
    python3 werkzeuge/geheimnis_scan.py --zweig X  # nur die Dateien, die der ausgecheckte Stand gegenüber main ändert (X = Zweig)
    python3 werkzeuge/geheimnis_scan.py --commit SHA   # alle Dateien GENAU dieses Commits (ohne Auschecken; release.py)
    python3 werkzeuge/geheimnis_scan.py --selbsttest

Sucht nur ECHTE Formate (GitHub-Schlüssel github_pat_ / ghp_ …, Anthropic sk-ant-…, private Schlüssel-Blöcke mit Inhalt,
AWS AKIA…) und den Signierschlüssel als Datei. Die Tests benutzen kurze Platzhalter («github_pat_TEST…») – die zählen nicht.
Ein privates ntfy-Thema hat kein Format: das prüft MoveEye auf dem Gerät vor jeder Einsendung (dk_secret_hit, Teil 639zzzzzzzt).
Gibt nie den gefundenen Wert aus, nur Datei und Zeile. Exit 1 bei einem Fund.
"""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MUSTER = [
    ("GitHub-Schlüssel (fein)", r"github_pat_[A-Za-z0-9]{22}_[A-Za-z0-9]{59}"),
    ("GitHub-Schlüssel (klassisch)", r"gh[pousr]_[A-Za-z0-9]{36}([^A-Za-z0-9]|$)"),
    ("Anthropic-Schlüssel", r"sk-ant-[a-z]{3,6}[0-9]{2}-[A-Za-z0-9_-]{80,}"),
    ("AWS-Schlüssel", r"AKIA[0-9A-Z]{16}([^0-9A-Z]|$)"),
    ("privater Schlüssel", r"-----BEGIN [A-Z ]*PRIVATE KEY-----[A-Za-z0-9+/=]{0,8}$"),
]
DATEI_VERBOTEN = re.compile(r"(^|/)(MotionWatch_Signierschluessel[^/]*|[^/]*_signierschluessel[^/]*\.txt|id_(rsa|ed25519|ecdsa))$", re.I)


def git(*a, ok=(0,)):
    r = subprocess.run(["git", "-C", ROOT] + list(a), capture_output=True, text=True)
    if r.returncode not in ok:
        raise SystemExit("git %s: %s" % (" ".join(a), r.stderr.strip()))
    return r.stdout


def privater_block_mit_inhalt(datei, zeile, commit=None):
    """a «BEGIN … PRIVATE KEY» line counts only when real base64 follows (not «CCC» or «…» in a test)"""
    if commit:
        r = subprocess.run(["git", "-C", ROOT, "show", "%s:%s" % (commit, datei)], capture_output=True)
        z = r.stdout.decode("utf-8", "replace").splitlines() if r.returncode == 0 else []
        return len(re.sub(r"[^A-Za-z0-9+/=]", "", "".join(z[zeile:zeile + 4]).strip())) >= 100
    try:
        with open(os.path.join(ROOT, datei), encoding="utf-8", errors="replace") as f:
            z = f.read().splitlines()
    except OSError:
        return False
    rest = "".join(z[zeile:zeile + 4]).strip()
    return len(re.sub(r"[^A-Za-z0-9+/=]", "", rest)) >= 100


def scan(dateien=None, commit=None):
    """commit = scan exactly this commit (git grep in its tree, nothing checked out); otherwise the checked-out files"""
    funde = []
    for name, m in MUSTER:
        args = ["grep", "-n", "-I", "-E", "-e", m] + ([commit] if commit else []) + ["--"] + (dateien or ["."]) + [":!*.zip"]
        for z in git(*args, ok=(0, 1)).splitlines():
            if commit:
                z = z[len(commit) + 1:] if z.startswith(commit + ":") else z
            datei, nr = z.split(":", 2)[:2]
            if name == "privater Schlüssel" and not privater_block_mit_inhalt(datei, int(nr), commit):
                continue
            funde.append("%s:%s: %s" % (datei, nr, name))
    for d in (dateien or (git("ls-tree", "-r", "--name-only", commit) if commit else git("ls-files")).splitlines()):
        if DATEI_VERBOTEN.search(d):
            funde.append("%s: Datei darf nie ins Repository (Signier- / privater Schlüssel)" % d)
    return funde


def selbsttest():
    import tempfile
    import shutil
    global ROOT
    alt = ROOT
    tmp = tempfile.mkdtemp(prefix="geheimnis_scan_")
    try:
        ROOT = tmp
        subprocess.run(["git", "init", "-q", tmp], check=True)
        teile = {"a.py": 'T = "%s"\n' % ("github_pat_" + "A1" * 11 + "_" + "b" * 59),
                 "b.py": 'K = "%s"\n' % ("sk-ant-" + "api03-" + "x9" * 45),
                 "c.py": 'TOKEN = "github_pat_TESTGEHEIM_1234567890abcdef"\nKEY = "sk-ant-api03-TESTGEHEIM-0123456789"\n',
                 "d.pem": "-----BEGIN EC PRIVATE KEY-----\n" + "QUJD" * 30 + "\n-----END EC PRIVATE KEY-----\n",
                 "e.py": '"-----BEGIN EC PRIVATE KEY-----\\nCCC\\n-----END EC PRIVATE KEY-----\\n"\n',
                 "MotionWatch_Signierschluessel.txt": "0" * 64 + "\n"}
        for n, t in teile.items():
            with open(os.path.join(tmp, n), "w") as f:
                f.write(t)
        subprocess.run(["git", "-C", tmp, "add", "-A"], check=True)
        f = scan()
        dateien = {x.split(":", 1)[0] for x in f}
        assert dateien == {"a.py", "b.py", "d.pem", "MotionWatch_Signierschluessel.txt"}, f
        assert not any("x9x9" in x or "A1A1" in x for x in f), "never print the value"
        subprocess.run(["git", "-C", tmp, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "x"], check=True)
        sha = git("rev-parse", "HEAD").strip()
        for n in teile:                                   # the commit counts, not the (now empty) checkout
            os.remove(os.path.join(tmp, n))
        fc = scan(commit=sha)
        assert {x.split(":", 1)[0] for x in fc} == dateien, fc
        assert not any("x9x9" in x or "A1A1" in x or sha in x for x in fc), fc
    finally:
        ROOT = alt
        shutil.rmtree(tmp, ignore_errors=True)
    print("geheimnis_scan --selbsttest: ok (echte Formate gefunden, Platzhalter der Tests nicht, Wert nie ausgegeben)")
    return 0


def main(argv):
    if argv[:1] == ["--selbsttest"]:
        return selbsttest()
    dateien = None
    if argv[:1] == ["--commit"] and len(argv) == 2:
        sha = git("rev-parse", "--verify", argv[1] + "^{commit}").strip()
        funde = scan(commit=sha)
        if funde:
            print("GEHEIMNIS-VERDACHT in Commit %s (%d) – nie veröffentlichen:" % (sha[:10], len(funde)))
            for x in funde:
                print("  ✗ " + x)
            return 1
        print("geheimnis_scan: kein Schlüssel gefunden (Commit %s)" % sha[:10])
        return 0
    if argv[:1] == ["--zweig"] and len(argv) == 2:
        dateien = [d for d in git("diff", "--name-only", "--diff-filter=AM", "origin/main..." + argv[1]).splitlines() if d]
        if not dateien:
            print("geheimnis_scan: keine geänderten Dateien")
            return 0
    funde = scan(dateien)
    if funde:
        print("GEHEIMNIS-VERDACHT (%d) – nie committen / pushen; Schlüssel sofort ungültig machen, wenn er schon draussen ist:" % len(funde))
        for x in funde:
            print("  ✗ " + x)
        return 1
    print("geheimnis_scan: kein Schlüssel gefunden (%s)" % ("%d Dateien" % len(dateien) if dateien else "alle Dateien"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
