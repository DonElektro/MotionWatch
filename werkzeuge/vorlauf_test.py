#!/usr/bin/env python3
"""Test für werkzeuge/vorlauf.py (Vorlauf immer mit Probe-Version, Besitzer 25.12.2026, 01:51) – ohne Netz.

    python3 werkzeuge/vorlauf_test.py

Je Fall ein Wegwerf-Repository mit lokalem «origin»; bauen.py und «gh» sind kleine Stellvertreter, git ist echt. Dazu die Wache am Anfang
des Vorlaufs (ci_auswahl.py) und der Probe-Eintrag mit der echten ui_gemeinsam.json."""
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import betroffen  # noqa: E402
import ci_auswahl  # noqa: E402
import vorlauf  # noqa: E402
from release_skript_test import git, schreiben  # noqa: E402

BAUEN = '''import os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
q = os.path.join(R, "quelle", "010_grundlagen.py")
t = open(q).read()
if os.path.exists(os.path.join(R, "quelle", "kaputt.py")):
    sys.exit("Bau kaputt")
if "--version" in sys.argv:
    t = re.sub(r'"[0-9.]+"', '"%s"' % sys.argv[sys.argv.index("--version") + 1], t, count=1)
    open(q, "w").write(t)
v = re.search(r'"([0-9.]+)"', t).group(1)
f = os.path.join(R, "webcam_bewegung_%s.py" % v.replace(".", "_"))
soll = "".join(open(os.path.join(R, "quelle", n)).read() for n in sorted(os.listdir(os.path.join(R, "quelle"))))
if "--pruefen" in sys.argv:
    sys.exit(0 if os.path.exists(f) and open(f).read() == soll else "passt nicht")
open(f, "w").write(soll)
'''
GH = '#!%s\nimport sys\nprint(\'[{"databaseId": 777}]\' if "vorlauf.yml" in sys.argv else "[]")\n' % sys.executable
UIG = '{\n "neu_punkte": {\n  "moveeye": {\n   "1.1.0": {"keine": "x"}\n  }\n }\n}\n'


class Fall:
    def __init__(self):
        self.tmp = tempfile.mkdtemp(prefix="vorlauf_test_")
        self.origin, self.rep = os.path.join(self.tmp, "origin.git"), os.path.join(self.tmp, "repo")
        schreiben(os.path.join(self.tmp, "bin", "gh"), GH)
        os.chmod(os.path.join(self.tmp, "bin", "gh"), 0o755)
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", self.origin], check=True)
        subprocess.run(["git", "init", "-q", "-b", "main", self.rep], check=True)
        git(self.rep, "remote", "add", "origin", self.origin)
        self.datei("quelle/010_grundlagen.py", 'APP_VERSION = "1.1.0"\n')
        self.datei("werkzeuge/bauen.py", BAUEN)
        self.datei("simulator3d/ui_gemeinsam.json", UIG)
        subprocess.run([sys.executable, os.path.join(self.rep, "werkzeuge", "bauen.py")], check=True)
        self.commit("main")
        git(self.rep, "push", "-q", "origin", "main")
        git(self.rep, "checkout", "-q", "-b", "wip-neu")

    def datei(self, pfad, text):
        schreiben(os.path.join(self.rep, *pfad.split("/")), text)

    def commit(self, meldung="Neu [skip ci]"):
        git(self.rep, "add", "-A")
        git(self.rep, "commit", "-q", "-m", meldung)

    def start(self, *a):
        aus = io.StringIO()
        with contextlib.redirect_stdout(aus):
            rc = vorlauf.main(list(a), cwd=self.rep, pause=0)
        self.text = aus.getvalue()
        return rc

    def zweige(self):
        return git(self.origin, "for-each-ref", "--format=%(refname:short)", "refs/heads").split("\n")

    def rot(self, wort, *a):
        vorher = git(self.origin, "for-each-ref")
        assert self.start(*a) == 1 and wort in self.text, self.text
        assert git(self.origin, "for-each-ref") == vorher, "trotz Abbruch gepusht"

    def oben(self, was="%s"):
        return git(self.origin, "log", "-1", "--format=" + was, "vor-neu")


def t_mit_bau(f):
    f.datei("quelle/020_neu.py", "neu = 1\n")
    f.commit()
    vorher = (git(f.rep, "rev-parse", "HEAD"), git(f.rep, "for-each-ref", "refs/heads"))
    assert f.start("--probe") == 0 and "Probe-Version 1.2.0" in f.text and f.zweige() == ["main"], f.text
    assert f.start() == 0 and "#777" in f.text and f.zweige() == ["main", "vor-neu"], f.text
    assert "skip ci" not in f.oben("%B") and f.oben().startswith("Nur Vorlauf") and f.oben("%P") == vorher[0], f.oben("%B")
    assert "neu = 1" in git(f.origin, "show", "vor-neu:webcam_bewegung_1_2_0.py")
    assert "1.2.0" in json.loads(git(f.origin, "show", "vor-neu:simulator3d/ui_gemeinsam.json"))["neu_punkte"]["moveeye"]
    assert (git(f.rep, "rev-parse", "HEAD"), git(f.rep, "for-each-ref", "refs/heads")) == vorher and not git(f.rep, "status", "--porcelain")
    assert len(git(f.rep, "worktree", "list").split("\n")) == 1, "Wegwerf-Ordner bleibt liegen"
    alt = f.oben("%H")
    f.datei("quelle/020_neu.py", "neu = 2\n")
    f.commit()
    assert f.start() == 0 and f.oben("%H") != alt, f.text       # its own older pre-run is replaced


def t_ohne_bau(f):
    f.datei("werkzeuge/x.py", "x = 1\n")
    f.commit()
    assert f.start() == 0 and "ohne Bau" in f.text and "skip ci" not in f.oben("%B"), f.text
    assert f.oben("%T") == git(f.rep, "rev-parse", "HEAD^{tree}")


def t_schon_gebaut(f):
    f.datei("quelle/010_grundlagen.py", 'APP_VERSION = "1.1.1"\n')
    subprocess.run([sys.executable, os.path.join(f.rep, "werkzeuge", "bauen.py")], check=True)
    f.commit()
    assert f.start() == 0 and "kein zweiter Bau" in f.text and f.oben("%T") == git(f.rep, "rev-parse", "HEAD^{tree}"), f.text
    f.datei("quelle/020_neu.py", "neu = 1\n")
    f.commit()
    f.rot("passt nicht zu quelle/")


def t_vorgaenger(f):
    """the branch stands on a built version that is not published yet (25.12.2026: 5.35.0 under the next package)"""
    def bau(v):
        f.datei("quelle/010_grundlagen.py", 'APP_VERSION = "%s"\n' % v)
        subprocess.run([sys.executable, os.path.join(f.rep, "werkzeuge", "bauen.py")], check=True)
        f.commit("Bau " + v)
    git(f.rep, "checkout", "-q", "-b", "real-120")
    f.datei("quelle/015_paket1.py", "paket1 = 1\n")
    bau("1.2.0")
    git(f.rep, "checkout", "-q", "-B", "wip-neu")
    f.datei("quelle/020_neu.py", "neu = 1\n")
    f.commit()
    f.rot("passt nicht zu quelle/")                          # nobody owns 1.2.0 on origin: could be the own, outdated build
    git(f.rep, "push", "-q", "origin", "real-120")
    alt = git(f.rep, "show", "HEAD:webcam_bewegung_1_2_0.py")
    assert f.start("--probe") == 0 and "Probe-Version 1.3.0 (setzt auf der gebauten 1.2.0 von real-120 auf)" in f.text, f.text
    assert f.start() == 0 and "#777" in f.text, f.text
    neu = git(f.origin, "show", "vor-neu:webcam_bewegung_1_3_0.py")
    assert "neu = 1" in neu and "paket1 = 1" in neu and git(f.origin, "show", "vor-neu:webcam_bewegung_1_2_0.py") == alt
    git(f.rep, "checkout", "-q", "-B", "wip-neu", "real-120")          # the tools only: the file of the predecessor is the right one
    f.datei("werkzeuge/x.py", "x = 1\n")
    f.commit()
    assert f.start() == 0 and "schon gebauten Version 1.2.0" in f.text and f.oben("%T") == git(f.rep, "rev-parse", "HEAD^{tree}"), f.text
    git(f.rep, "checkout", "-q", "real-120")                # the owner of the number itself: outdated build = stop, as before
    f.datei("quelle/020_neu.py", "neu = 2\n")
    f.commit()
    f.rot("passt nicht zu quelle/")
    git(f.rep, "checkout", "-q", "-B", "wip-neu")            # its own number built on top, then changed: stop as well
    bau("1.3.0")
    assert f.start() == 0 and "schon gebauten Version 1.3.0" in f.text, f.text
    f.datei("quelle/020_neu.py", "neu = 3\n")
    f.commit()
    f.rot("passt nicht zu quelle/")


def t_ziel(f):
    f.datei("quelle/020_neu.py", "neu = 1\n")
    f.commit()
    for z in ("main", "real-x", "wip-neu", "integration", "vor-", "vor-a/../main", "refs/heads/main", "vor-x:main", "vor-a..b"):
        f.rot("abgelehnt", "--ziel", z)
    git(f.rep, "checkout", "-q", "main")
    f.rot("keinen Namen")
    f.rot("gleich wie main", "--ziel", "vor-x")


def t_halt(f):
    f.datei("quelle/kaputt.py", "\n")
    f.rot("nicht sauber")
    f.commit()
    f.rot("Bau kaputt")
    assert len(git(f.rep, "worktree", "list").split("\n")) == 1, "Wegwerf-Ordner bleibt liegen"


def t_fremd(f):
    git(f.rep, "checkout", "-q", "-b", "anderer")
    f.datei("fremd.txt", "x")
    f.commit("fremde Arbeit")
    git(f.rep, "push", "-q", "origin", "HEAD:vor-neu")
    git(f.rep, "checkout", "-q", "wip-neu")
    f.datei("werkzeuge/x.py", "x = 1\n")
    f.commit()
    f.rot("fremde Arbeit")


def t_wache(f):
    t = 'APP_VERSION = "1.2.0"\n'
    neu = "webcam_bewegung_1_2_0.py"
    assert "werkzeuge/vorlauf.py" in vorlauf.wache(["quelle/020_neu.py"], t, [neu])          # built file is the one of main
    assert vorlauf.wache(["quelle/020_neu.py", neu], t, [])                                  # removed, not built
    assert not vorlauf.wache(["quelle/020_neu.py", neu], t, [neu])
    assert not vorlauf.wache(["werkzeuge/x.py", "quelle/THEMEN.md"], t, [neu])
    # the pre-run itself: red, and no other job is wanted
    aus = os.path.join(f.tmp, "out")
    alt = (ci_auswahl.api_mehrmals, ci_auswahl.subprocess.run, betroffen.aenderung, os.environ.get("GITHUB_OUTPUT"), os.environ.pop("GITHUB_STEP_SUMMARY", None))
    ci_auswahl.api_mehrmals = lambda *a, **k: {"merge_base_commit": {"sha": "a" * 40}}
    ci_auswahl.subprocess.run = lambda *a, **k: subprocess.CompletedProcess(a, 0, "", "")
    betroffen.aenderung = lambda b: ({"quelle/020_neu.py": []}, b)
    os.environ["GITHUB_OUTPUT"] = aus
    text = io.StringIO()
    try:
        with contextlib.redirect_stdout(text):
            rc = ci_auswahl.vorlauf("b" * 40)
    finally:
        ci_auswahl.api_mehrmals, ci_auswahl.subprocess.run, betroffen.aenderung = alt[:3]
        os.environ.pop("GITHUB_OUTPUT")
        for k, v in (("GITHUB_OUTPUT", alt[3]), ("GITHUB_STEP_SUMMARY", alt[4])):
            if v is not None:
                os.environ[k] = v
    with open(aus, encoding="utf-8") as fh:
        w = dict(z.split("=", 1) for z in fh.read().splitlines())
    assert rc == 1 and "::error title=Vorlauf ohne Probe-Version::" in text.getvalue(), text.getvalue()
    assert [w[k] for k in ("web", "sim", "simlive", "hp", "usb", "pidienst", "basis")] == ["false"] * 7 and w["art"] == "vorlauf", w


def t_echte_datei(_f):
    with open(os.path.join(REPO, *vorlauf.UIG.split("/")), encoding="utf-8", newline="") as fh:
        t = fh.read()
    neu = vorlauf.neuerung(t, "99.1.0")
    a, b = json.loads(t), json.loads(neu)
    assert set(b["neu_punkte"]["moveeye"].pop("99.1.0")["klein"]) == {"de", "en", "fr", "it", "rm"} and a == b
    assert vorlauf.neuerung(neu, "99.1.0") == neu
    assert vorlauf.probenummer(["webcam_bewegung_3_0_2.py", "webcam_bewegung_5_33_0.py", "x"], "5.32.1") == "5.34.0"


def main():
    os.environ.update({"GIT_AUTHOR_NAME": "Test", "GIT_AUTHOR_EMAIL": "test@example.invalid", "GIT_COMMITTER_NAME": "Test",
                       "GIT_COMMITTER_EMAIL": "test@example.invalid", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"})
    pfad, fehler = os.environ["PATH"], 0
    for name, fn in (("quelle/ geändert: Probe-Bau nur auf vor-*, eigener Zweig unverändert, --probe pusht nichts", t_mit_bau),
                     ("quelle/ nicht geändert: ohne Bau", t_ohne_bau), ("schon gebaut: kein zweiter Bau, veralteter Bau = Halt", t_schon_gebaut),
                     ("setzt auf gebauter, nicht veröffentlichter Version auf: Probe-Bau, eigener veralteter Bau = Halt", t_vorgaenger),
                     ("Ziel main / real-* / wip-* abgelehnt", t_ziel), ("unsauberer Stand, roter Bau: nichts gepusht", t_halt),
                     ("fremde Arbeit auf vor-* bleibt", t_fremd), ("Wache am Anfang des Vorlaufs", t_wache),
                     ("echte ui_gemeinsam.json, Probenummer", t_echte_datei)):
        f = Fall()
        os.environ["PATH"] = os.path.join(f.tmp, "bin") + os.pathsep + pfad
        try:
            fn(f)
            print("ok  " + name)
        except AssertionError as e:
            fehler += 1
            print("ROT " + name + ": " + str(e)[:1500])
        finally:
            os.environ["PATH"] = pfad
            shutil.rmtree(f.tmp, ignore_errors=True)
    print("vorlauf_test: %s" % ("alles grün" if not fehler else "%d rot" % fehler))
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main())
