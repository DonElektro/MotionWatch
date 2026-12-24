#!/usr/bin/env python3
"""Test für werkzeuge/gross_start.py und ausgelassen.py (Startschutz, Besitzer 24.12.2026, 22:35) – ohne Netz.

    python3 werkzeuge/gross_start_test.py

Je Fall ein Wegwerf-Repository mit lokalem «origin»; «gh» und release.py --probe sind kleine Stellvertreter, git ist echt.
Bei jedem Rot darf der Zweig auf origin NICHT entstehen. Am Schluss einmal mit dem echten release.py (nur die Probe)."""
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import gross_start  # noqa: E402
from release_skript_test import git, schreiben  # noqa: E402

GH = '''#!%s
import os, sys
d = os.environ["FAKE_GH"]
name = "api" if sys.argv[1] == "api" else sys.argv[2]        # api · view (log) · list (started run)
p = os.path.join(d, name)
if not os.path.exists(p):
    sys.exit(1)
print(open(p, encoding="utf-8").read())
''' % sys.executable
PROBE = '''import os, sys
open(os.environ["FAKE_GH"] + "/probe_args", "w").write(" ".join(sys.argv[1:]))
print("Probe-Ausgabe")
sys.exit(int(os.environ.get("FAKE_PROBE", "0")))
'''


class Fall:
    def __init__(self):
        self.tmp = tempfile.mkdtemp(prefix="gross_start_")
        self.origin, self.rep, self.wz, self.gh = (os.path.join(self.tmp, x) for x in ("origin.git", "repo", "wz", "gh"))
        schreiben(os.path.join(self.gh, "gh"), GH)
        os.chmod(os.path.join(self.gh, "gh"), 0o755)
        schreiben(os.path.join(self.wz, "release.py"), PROBE)
        os.environ["FAKE_GH"] = self.gh
        os.environ["FAKE_PROBE"] = "0"
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", self.origin], check=True)
        subprocess.run(["git", "init", "-q", "-b", "main", self.rep], check=True)
        git(self.rep, "remote", "add", "origin", self.origin)
        self.commit("main", "a")
        git(self.rep, "push", "-q", "origin", "main")
        git(self.rep, "checkout", "-q", "-b", "arbeit")
        self.commit("Neu [voll]", "b")
        self.gh_sagt("list", [{"databaseId": 777}])
        schreiben(os.path.join(self.gh, "view"), "Job\tSchritt\t2026-12-24T18:46:42.1Z AUSGELASSEN: Pi-Fenster (tkinter fehlt)\n"
                  "Job\tSchritt\t2026-12-24T18:46:42.2Z nur ein Text mit AUSGELASSEN: mittendrin\n")
        self.vorlauf()

    def commit(self, meldung, text):
        schreiben(os.path.join(self.rep, "datei.txt"), text)
        git(self.rep, "add", "-A")
        git(self.rep, "commit", "-q", "--allow-empty", "-m", meldung)
        self.sha, self.baum = git(self.rep, "rev-parse", "HEAD"), git(self.rep, "rev-parse", "HEAD^{tree}")

    def gh_sagt(self, was, daten):
        schreiben(os.path.join(self.gh, was), json.dumps(daten))

    def lauf_(self, **k):
        return dict({"id": 5, "head_sha": self.sha, "head_commit": {"tree_id": self.baum}, "head_branch": "vor-x", "status": "completed",
                     "conclusion": "success", "created_at": "2026-12-24T10:00:00Z"}, **k)

    def vorlauf(self, *laeufe):
        self.gh_sagt("api", {"workflow_runs": list(laeufe) or [self.lauf_()]})

    def start(self, *mehr, wz=None):
        s = gross_start.Start(gross_start.argumente(["--zweig", "real-x"] + list(mehr)), root=self.rep, wz=wz or self.wz, pause=0)
        aus = io.StringIO()
        with contextlib.redirect_stdout(aus):
            rc = s.ausfuehren()
        self.text = aus.getvalue()
        return rc

    def auf_origin(self):
        return git(self.origin, "for-each-ref", "--format=%(objectname)", "refs/heads/real-x")

    def rot(self, wort, *mehr):
        vorher = self.auf_origin()
        rc = self.start(*mehr)
        assert rc == 1 and wort in self.text and "HALT" in self.text, (rc, self.text)
        assert self.auf_origin() == vorher, "trotz Rot gepusht"


def t_gruen(f):
    assert f.start("--nur-pruefen") == 0 and not f.auf_origin(), f.text
    assert f.start() == 0 and f.auf_origin() == f.sha and "#777" in f.text, f.text
    assert f.text.count("AUSGELASSEN: ") == 1 and "Pi-Fenster (tkinter fehlt)" in f.text, f.text
    args = open(os.path.join(f.gh, "probe_args")).read()
    assert "--commit " + f.sha in args and "--probe --vor-push" in args and "schluessel" not in args, args
    f.rot("steht schon auf")


def t_gleicher_baum(f):
    alt = f.lauf_()
    git(f.rep, "commit", "-q", "--amend", "-m", "andere Meldung")
    f.sha = git(f.rep, "rev-parse", "HEAD")
    assert alt["head_sha"] != f.sha
    f.vorlauf(alt)
    assert f.start() == 0 and f.auf_origin() == f.sha and "gleicher Inhalt" in f.text and "ohne «[voll]»" in f.text, f.text


def t_vorlauf_fehlt(f):
    f.gh_sagt("api", {"workflow_runs": []})
    f.rot("kein Vorlauf")
    f.vorlauf(f.lauf_(conclusion="cancelled"))
    f.rot("kein Vorlauf")
    f.vorlauf(f.lauf_(status="in_progress", conclusion=None))
    f.rot("noch nicht fertig")
    os.remove(os.path.join(f.gh, "api"))
    f.rot("nicht abfragbar")


def t_vorlauf_rot(f):
    f.vorlauf(f.lauf_(conclusion="failure"))
    f.rot("ist ROT")
    f.vorlauf(f.lauf_(), f.lauf_(id=6, conclusion="failure", created_at="2026-12-24T11:00:00Z"))
    f.rot("#6")                                              # the newest one counts


def t_vorlauf_anders(f):
    f.vorlauf(f.lauf_(head_sha="0" * 40, head_commit={"tree_id": "1" * 40}))
    f.rot("kein Vorlauf")


def t_probe_rot(f):
    os.environ["FAKE_PROBE"] = "1"
    f.rot("--probe ist rot")
    assert "Probe-Ausgabe" in f.text


def t_stand(f):
    schreiben(os.path.join(f.rep, "datei.txt"), "nicht committet")
    f.rot("nicht sauber")
    git(f.rep, "checkout", "--", "datei.txt")
    f.rot("ausgecheckt ist nicht", "--commit", git(f.rep, "rev-parse", "main"))
    f.commit("Neu [skip ci]", "c")
    f.vorlauf()
    f.rot("skip ci")


def t_landkarte(f):
    schreiben(os.path.join(f.rep, "LANDKARTE.md"), "alt\n")
    schreiben(os.path.join(f.rep, "quelle", "THEMEN.md"), "alt\n")
    schreiben(os.path.join(f.rep, "werkzeuge", "landkarte.py"), "open('LANDKARTE.md', 'w').write('neu')\n")
    f.commit("Neu", "d")
    f.vorlauf()
    f.rot("veraltet")


def t_push(f):
    schreiben(os.path.join(f.origin, "hooks", "pre-receive"), "#!/bin/sh\nexit 1\n")
    os.chmod(os.path.join(f.origin, "hooks", "pre-receive"), 0o755)
    assert f.start() == 3 and "steht nach dem Push nicht" in f.text and "GESTARTET" not in f.text, f.text
    os.remove(os.path.join(f.origin, "hooks", "pre-receive"))
    f.gh_sagt("list", [])
    assert f.start() == 3 and "kein Lauf" in f.text, f.text


def t_echte_probe(f):
    """the real release.py: starts with these switches and is red here (no new number) -> no push"""
    f.wz = os.path.join(f.rep, "werkzeuge")                  # a copy: release.py works in the repository it lies in
    os.makedirs(f.wz)
    for n in ("release.py", "ci_kurz.py"):
        shutil.copy(os.path.join(HIER, n), f.wz)
    f.commit("Neu [voll]", "e")
    f.vorlauf()
    f.rot("--probe ist rot")
    assert "PROBE:" in f.text and "(vor dem Push)" in f.text and "keine Spur hat eine neue Nummer" in f.text, f.text


def t_ausgelassen(f):
    for ende, rc in (("print('OK')", 0), ("print('OK'); sys.exit(1)", 1)):
        r = subprocess.run([sys.executable, "-c", "import sys, ausgelassen as a; a.melden('Teil', 'x fehlt'); a.melden('Teil', 'x fehlt'); " + ende],
                           env=dict(os.environ, PYTHONPATH=HIER), capture_output=True, text=True)
        z = r.stdout.strip().splitlines()
        assert r.returncode == rc and len(z) == 2 and z[1].startswith("AUSGELASSEN: Teil (x fehlt)"), (r.returncode, r.stdout, r.stderr)


def main():
    os.environ.update({"GIT_AUTHOR_NAME": "Test", "GIT_AUTHOR_EMAIL": "test@example.invalid", "GIT_COMMITTER_NAME": "Test",
                       "GIT_COMMITTER_EMAIL": "test@example.invalid", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"})
    pfad, fehler = os.environ["PATH"], 0
    for name, fn in (("grün: --nur-pruefen pusht nie, sonst Push + Lauf-Nummer, AUSGELASSEN gezeigt", t_gruen),
                     ("Vorlauf mit gleichem Git-Baum zählt", t_gleicher_baum), ("Vorlauf fehlt / abgebrochen / läuft / nicht abfragbar", t_vorlauf_fehlt),
                     ("Vorlauf rot, der neueste zählt", t_vorlauf_rot), ("Vorlauf für anderen Inhalt", t_vorlauf_anders), ("Probe rot", t_probe_rot),
                     ("unsauberer Stand, anderer Commit, [skip ci]", t_stand), ("Landkarte veraltet", t_landkarte),
                     ("Push abgelehnt / kein Lauf: laut, Exit 3", t_push), ("echte Probe von release.py", t_echte_probe),
                     ("ausgelassen.py: letzte Zeile, Exit-Code bleibt", t_ausgelassen)):
        f = Fall()
        os.environ["PATH"] = f.gh + os.pathsep + pfad
        try:
            fn(f)
            print("ok  " + name)
        except AssertionError as e:
            fehler += 1
            print("ROT " + name + ": " + str(e)[:1500])
        finally:
            os.environ["PATH"] = pfad
            shutil.rmtree(f.tmp, ignore_errors=True)
    print("gross_start_test: %s" % ("alles grün" if not fehler else "%d rot" % fehler))
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main())
