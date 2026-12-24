#!/usr/bin/env python3
"""Test für werkzeuge/release.py (Veröffentlichen nur über das Release-Skript, Besitzer 09.12.2026 17:30) – ohne Netz.

    python3 werkzeuge/release_skript_test.py

Baut je Fall ein Wegwerf-Repository mit einem lokalen «origin» (bare), ersetzt die Werkzeuge (bauen.py, geheimnis_scan.py,
release_pruefen.py …) durch kleine Stellvertreter und GitHub durch ein Ersatz-CI. Prüft:
  · jeder rote Schritt hält HART an (Exit ≠ 0, danach läuft kein Werkzeug mehr, origin/main bleibt wie er war)
  · MoveEye: ohne grünes VOLLES CI des Inhalts-Commits wird nie gepusht (Lauf nach Thema zählt nicht; Voll-Lauf wird gestartet)
  · nur Sim / Gehäuse / Werkzeuge / Texte (Besitzer 13.12.2026): ein grüner Lauf NACH THEMA genügt (ein voller auch); «doppelt» /
    «probe» zählen nie; fehlt er, wird ein Lauf nach den Regeln gestartet (nicht --voll); MoveEye + Gehäuse braucht weiter VOLL
  · zweite grosse Prüfung kurz (Besitzer 23.12.2026): nur mit Schalter, früherer grüner grosser Prüfung und nur dem veröffentlichten Sim
  · kein fast-forward (main weiter) -> Stopp statt ungeprüftem Merge-Stand
  · Signieren ändert mehr als versions.json -> Stopp
  · nur eine Version unterwegs, Spur-Erkennung (MoveEye / Sim / Gehäuse), «Zuletzt veröffentlicht: …»
  · der Schlüssel (Pfad und Inhalt) erscheint nie in Ausgabe oder Log – auch nicht, wenn ein Werkzeug ihn ausgibt
  · --probe schreibt nichts; rotes CI auf main nach dem Push = laut, Exit 4
  · --probe --vor-push (gross_start.py): Commit nur lokal, ohne Schlüssel; alles andere bleibt rot; ohne --probe verweigert
  · release_pruefen.signier_eltern: ein Signier-Commit zählt mit dem CI seines Inhalts-Commits
"""
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import types

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import release  # noqa: E402
import release_pruefen  # noqa: E402

SCHLUESSEL_INHALT = "a1b2c3d4" * 8                  # 64 hex, a test key only
FAKE_KOPF = '''import json, os, re, sys
name = os.path.basename(sys.argv[0])
with open(os.environ["FAKE_PROTOKOLL"], "a") as f:
    f.write(name + " " + " ".join(sys.argv[1:]) + "\\n")
rot = [x for x in os.environ.get("FAKE_ROT", "").split(",") if x]
if name in rot:
    print("%s: rot (Ersatz)" % name)
    sys.exit(1)
'''
FAKE_BAUEN = FAKE_KOPF + '''
key = sys.argv[2]
print("signiere mit " + key)                         # a careless tool: shows path and content
print("Schluessel: " + open(key).read().strip())
if os.environ.get("FAKE_BAUEN_SCHLUESSEL_ROT"):
    print("Fehler beim Lesen von " + os.path.abspath(key))
    sys.exit(1)
app = re.search(r'APP_VERSION = "([^"]+)"', open("quelle/010_grundlagen.py").read()).group(1)
man = json.load(open("versions.json"))
if sys.argv[1] == "--signieren":
    man["versions"].insert(0, {"version": app, "file": "webcam_bewegung_%s.py" % app.replace(".", "_"), "sig": "x"})
else:
    sim = re.search(r'VERSION := "([^"]+)"', open("simulator3d/scripts/main.gd").read()).group(1)
    man["sim"]["anhang"] = {"ver": sim}
json.dump(man, open("versions.json", "w"), indent=1)
if os.environ.get("FAKE_BAUEN_FREMD"):
    open("quelle/010_grundlagen.py", "a").write("# neu gebaut\\n")
print("Selbsttest: ok (mit Signaturen)")
'''
FAKE_VERSIONEN = FAKE_KOPF + '''
if sys.argv[1:2] == ["--anhang-json"]:
    vj = "simulator3d/version.json"
    d = json.load(open(vj)) if os.path.exists(vj) else {}
    d["anhang"] = {"ver": sys.argv[2], "notes": sys.argv[3]}
    json.dump(d, open(vj, "w"))
'''
WERKZEUGE = {"geheimnis_scan.py": FAKE_KOPF, "release_pruefen.py": FAKE_KOPF, "bau_pruefen.py": FAKE_KOPF,
             "sim_anhang.py": FAKE_KOPF, "pi_asset.py": FAKE_KOPF, "bauen.py": FAKE_BAUEN, "versionen.py": FAKE_VERSIONEN}


def git(cwd, *a):
    r = subprocess.run(["git", "-C", cwd] + list(a), capture_output=True, text=True)
    assert r.returncode == 0, (a, r.stderr)
    return r.stdout.strip()


def schreiben(pfad, text):
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with open(pfad, "w", encoding="utf-8") as f:
        f.write(text)


class ErsatzCI:
    """GitHub stand-in: runs per commit, a full run can be «started»"""
    def __init__(self, laeufe=None, nach_start=None, main_rc=0, gross=()):
        self.gross = list(gross)                            # commits with a green full run (newest first)
        self.runs = laeufe or []
        self.nach_start = nach_start
        self.main_rc = main_rc
        self.aufrufe = []

    def laeufe(self, sha):
        self.aufrufe.append(("laeufe", sha))
        return [dict(r) for r in self.runs]

    def volle_gruene(self, zweig):
        return list(self.gross)

    def warten(self, sha):
        self.aufrufe.append(("warten", sha))
        return self.main_rc

    def voll_starten(self, zweig, sha):
        self.aufrufe.append(("voll_starten", zweig, sha))
        if self.nach_start:
            self.runs.append(self.nach_start)
        return 0 if self.nach_start else 2

    def thema_starten(self, zweig, sha):
        self.aufrufe.append(("thema_starten", zweig, sha))
        if self.nach_start:
            self.runs.append(self.nach_start)
        return 0 if self.nach_start else 2

    def sim_pakete(self, ver):
        self.aufrufe.append(("sim_pakete", ver))
        return 0


VOLL_GRUEN = {"id": 11, "status": "completed", "conclusion": "success", "voll": True, "createdAt": "2026-12-09T10:00:00Z", "zweig": "real-x"}
TEIL_GRUEN = {"id": 10, "status": "completed", "conclusion": "success", "voll": False, "createdAt": "2026-12-09T09:00:00Z", "zweig": "real-x"}
VOLL_ROT = dict(VOLL_GRUEN, id=12, conclusion="failure", createdAt="2026-12-09T11:00:00Z")
THEMA_GRUEN = dict(TEIL_GRUEN, id=13, art="thema")                  # with the line «Art: thema» (from 13.12.2026)
THEMA_ROT = dict(THEMA_GRUEN, id=14, conclusion="failure", createdAt="2026-12-09T12:00:00Z")
DOPPELT_GRUEN = dict(TEIL_GRUEN, id=15, art="doppelt")              # same commit as main: only the basic checks - never counts
PROBE_GRUEN = dict(TEIL_GRUEN, id=16, art="probe")


class Fall:
    """a throw-away world: origin (bare), a checkout with main, a branch real-x with the content, fake tools, a key"""
    def __init__(self, inhalt="mw", extra=None):
        self.tmp = tempfile.mkdtemp(prefix="release_test_")
        self.origin = os.path.join(self.tmp, "origin.git")
        self.rep = os.path.join(self.tmp, "repo")
        self.wz = os.path.join(self.tmp, "wz")
        self.prot = os.path.join(self.tmp, "protokoll.txt")
        self.key = os.path.join(self.tmp, "geheim", "MotionWatch_Signierschluessel_TEST.txt")
        schreiben(self.key, SCHLUESSEL_INHALT + "\n")
        open(self.prot, "w").close()
        for n, t in WERKZEUGE.items():
            schreiben(os.path.join(self.wz, n), t)
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", self.origin], check=True)
        subprocess.run(["git", "init", "-q", "-b", "main", self.rep], check=True)
        git(self.rep, "remote", "add", "origin", self.origin)
        self.stand("1.0.0", "1.0.0", "1.0")
        man = {"app": "Motion Watch", "versions": [{"version": "1.0.0"}], "sim": {"ver": "1.0.0"}}
        schreiben(os.path.join(self.rep, "versions.json"), json.dumps(man))
        schreiben(os.path.join(self.rep, "webcam_bewegung_1_0_0.py"), "# 1.0.0\n")
        git(self.rep, "add", "-A")
        git(self.rep, "commit", "-q", "-m", "1.0.0")
        git(self.rep, "tag", "geh-1.0")
        git(self.rep, "push", "-q", "origin", "main", "geh-1.0")
        git(self.rep, "checkout", "-q", "-b", "real-x")
        if inhalt == "mw":
            self.stand("1.1.0", "1.0.0", "1.0")
            schreiben(os.path.join(self.rep, "webcam_bewegung_1_1_0.py"), "# 1.1.0\n")
        elif inhalt == "sim":
            self.stand("1.0.0", "1.1.0", "1.0")
        elif inhalt == "geh":
            self.stand("1.0.0", "1.0.0", "1.1")
        elif inhalt == "mwgeh":
            self.stand("1.1.0", "1.0.0", "1.1")
            schreiben(os.path.join(self.rep, "webcam_bewegung_1_1_0.py"), "# 1.1.0\n")
        elif inhalt == "text":
            schreiben(os.path.join(self.rep, "docs", "Anleitung.md"), "Nur Text\n")
        for pfad, text in (extra or {}).items():
            schreiben(os.path.join(self.rep, pfad), text)
        git(self.rep, "add", "-A")
        git(self.rep, "commit", "-q", "-m", "Inhalt")
        self.sha = git(self.rep, "rev-parse", "HEAD")
        git(self.rep, "push", "-q", "origin", "real-x")
        git(self.rep, "checkout", "-q", "main")
        self.main_vorher = self.origin_main()

    def stand(self, app, sim, geh):
        schreiben(os.path.join(self.rep, "quelle", "010_grundlagen.py"), 'APP_VERSION = "%s"\n' % app)
        schreiben(os.path.join(self.rep, "simulator3d", "scripts", "main.gd"), 'const VERSION := "%s"\n' % sim)
        schreiben(os.path.join(self.rep, "hardware", "gehaeuse", "bau.json"), json.dumps({"version": geh}))

    def origin_main(self):
        return git(self.origin, "rev-parse", "main")

    def lauf(self, ci, **arg):
        a = types.SimpleNamespace(zweig="real-x", commit=self.sha, spur="auto", schluessel=self.key, notiz="Notiz", probe=False,
                                  mehrere_spuren=False, nicht_beobachten=False, ohne_sim_pakete=False)
        for k, v in arg.items():
            setattr(a, k, v)
        aus = io.StringIO()
        r = release.Release(a, root=self.rep, wz=self.wz, ci=ci, ausgabe=aus)
        rc = r.ausfuehren()
        self.text = aus.getvalue()
        return rc

    def protokoll(self):
        return open(self.prot).read()

    def log(self):
        p = os.path.join(self.rep, ".git", "moveeye_release.log")
        return open(p, encoding="utf-8").read() if os.path.exists(p) else ""

    def weg(self):
        shutil.rmtree(self.tmp, ignore_errors=True)


FAELLE = []


def fall(name):
    def deko(fn):
        FAELLE.append((name, fn))
        return fn
    return deko


def kein_schluessel(f):
    for t in (f.text, f.log()):
        assert SCHLUESSEL_INHALT not in t, "Schlüssel-Inhalt sichtbar"
        assert f.key not in t and os.path.dirname(f.key) not in t, "Schlüssel-Pfad sichtbar"


def gestoppt(f, rc, nicht_aufgerufen=("bauen.py",)):
    assert rc == 1, (rc, f.text[-1500:])
    assert f.origin_main() == f.main_vorher, "trotz Rot gepusht"
    assert "HALT" in f.text, f.text[-800:]
    for w in nicht_aufgerufen:
        assert w not in f.protokoll(), "%s lief nach dem Rot" % w
    kein_schluessel(f)


@fall("MoveEye: alles grün -> Inhalt ff nach main, signiert, Signier-Commit gepusht, Zuletzt veröffentlicht")
def t_ok(f):
    ci = ErsatzCI([TEIL_GRUEN, VOLL_GRUEN])
    rc = f.lauf(ci)
    assert rc == 0, f.text[-2000:]
    kopf = f.origin_main()
    assert git(f.origin, "rev-parse", "main^") == f.sha, "Eltern des Signier-Commits = Inhalts-Commit"
    assert git(f.origin, "diff", "--name-only", f.sha, kopf) == "versions.json"
    assert "Zuletzt veröffentlicht: MoveEye 1.1.0 · Sim 1.0.0 · Gehäuse 1.0" in f.text, f.text[-600:]
    assert ("warten", kopf) in ci.aufrufe, "CI des Signier-Commits beobachtet"
    assert not any(x[0] == "voll_starten" for x in ci.aufrufe)
    assert "release_pruefen.py --ohne-ci" in f.protokoll() and "geheimnis_scan.py --commit " + f.sha in f.protokoll()
    kein_schluessel(f)
    assert "<Schlüsseldatei>" in f.text and "<Schlüsseldatei>" in f.log()


@fall("Geheimnis-Scan rot -> Stopp, nichts weiter")
def t_geheimnis(f):
    os.environ["FAKE_ROT"] = "geheimnis_scan.py"
    gestoppt(f, f.lauf(ErsatzCI([VOLL_GRUEN])), ("bauen.py", "release_pruefen.py"))


@fall("Commit gehört nicht zum Zweig auf origin -> Stopp")
def t_fremder_commit(f):
    gestoppt(f, f.lauf(ErsatzCI([VOLL_GRUEN]), commit="0" * 40), ("geheimnis_scan.py", "bauen.py"))


@fall("volles CI rot -> Stopp")
def t_ci_rot(f):
    gestoppt(f, f.lauf(ErsatzCI([VOLL_GRUEN, VOLL_ROT])))
    assert "ROT" in f.text


@fall("nur Lauf nach Thema grün, Voll-Lauf bringt nichts -> NIE pushen")
def t_nur_teil(f):
    ci = ErsatzCI([TEIL_GRUEN])
    gestoppt(f, f.lauf(ci))
    assert [x for x in ci.aufrufe if x[0] == "voll_starten"] == [("voll_starten", "real-x", f.sha)], ci.aufrufe


@fall("nur Lauf nach Thema grün, Voll-Lauf gestartet und grün -> veröffentlicht")
def t_voll_gestartet(f):
    ci = ErsatzCI([TEIL_GRUEN], nach_start=VOLL_GRUEN)
    assert f.lauf(ci) == 0, f.text[-1500:]
    assert f.origin_main() != f.main_vorher


KURZ_GRUEN = dict(TEIL_GRUEN, id=17, art="kurz", createdAt="2026-12-09T13:00:00Z")


def sim_dazwischen(f, extra=None):
    """the case of the short second check: the full run of f.sha was green, then a simulator was published on main and merged in"""
    gross = f.sha
    schreiben(os.path.join(f.rep, "simulator3d", "scripts", "main.gd"), 'const VERSION := "1.1.0"\n')
    man = json.load(open(os.path.join(f.rep, "versions.json")))
    man["sim"] = {"ver": "1.1.0"}
    schreiben(os.path.join(f.rep, "versions.json"), json.dumps(man))
    for pfad, text in (extra or {}).items():
        schreiben(os.path.join(f.rep, pfad), text)
    git(f.rep, "add", "-A")
    git(f.rep, "commit", "-q", "-m", "Sim 1.1.0")
    git(f.rep, "push", "-q", "origin", "main")
    git(f.rep, "checkout", "-q", "real-x")
    git(f.rep, "merge", "-q", "--no-edit", "main")
    git(f.rep, "push", "-q", "origin", "real-x")
    f.sha = git(f.rep, "rev-parse", "HEAD")
    git(f.rep, "checkout", "-q", "main")
    f.main_vorher = f.origin_main()
    return gross


class mit_kurz:
    """the switch of ci_kurz.py for one test"""
    def __init__(self, an):
        self.an = an

    def __enter__(self):
        self.alt, release.ci_kurz.AN = release.ci_kurz.AN, self.an

    def __exit__(self, *a):
        release.ci_kurz.AN = self.alt


@fall("zweite grosse Prüfung kurz: nur der veröffentlichte Sim dazu, Regel an -> veröffentlicht")
def t_kurz(f):
    gross = sim_dazwischen(f)
    with mit_kurz(True):
        ci = ErsatzCI([KURZ_GRUEN], gross=[gross])
        assert f.lauf(ci) == 0, f.text[-1500:]
    assert f.origin_main() != f.main_vorher and "zweite Prüfung kurz: ja" in f.text
    assert not any(x[0] == "voll_starten" for x in ci.aufrufe)


@fall("zweite grosse Prüfung kurz, aber die Regel ist aus -> Stopp")
def t_kurz_aus(f):
    gross = sim_dazwischen(f)
    with mit_kurz(False):
        gestoppt(f, f.lauf(ErsatzCI([KURZ_GRUEN], gross=[gross])))


@fall("Lauf «kurz», aber eine gemeinsame Datei ist geändert -> Stopp (alles nötig)")
def t_kurz_gemeinsam(f):
    gross = sim_dazwischen(f, {"simulator3d/ui_gemeinsam.json": "{}"})
    with mit_kurz(True):
        gestoppt(f, f.lauf(ErsatzCI([KURZ_GRUEN], gross=[gross])))
    assert "gemeinsame Datei geändert" in f.text


@fall("Lauf «kurz» ohne frühere grüne grosse Prüfung -> Stopp (die erste grosse bleibt Pflicht)")
def t_kurz_ohne_gross(f):
    sim_dazwischen(f)
    with mit_kurz(True):
        gestoppt(f, f.lauf(ErsatzCI([KURZ_GRUEN])))


@fall("Lauf «kurz» grün, danach ein voller Lauf rot -> Stopp")
def t_kurz_dann_rot(f):
    gross = sim_dazwischen(f)
    with mit_kurz(True):
        gestoppt(f, f.lauf(ErsatzCI([KURZ_GRUEN, dict(VOLL_ROT, createdAt="2026-12-09T14:00:00Z")], gross=[gross])))


@fall("Zweig auf origin weiter als der gemeldete Commit, kein voller Lauf -> Stopp (Voll-Lauf würde den Kopf prüfen)")
def t_kopf_weiter(f):
    git(f.rep, "checkout", "-q", "real-x")
    schreiben(os.path.join(f.rep, "neu.txt"), "x")
    git(f.rep, "add", "-A")
    git(f.rep, "commit", "-q", "-m", "danach")
    git(f.rep, "push", "-q", "origin", "real-x")
    git(f.rep, "checkout", "-q", "main")
    ci = ErsatzCI([TEIL_GRUEN], nach_start=VOLL_GRUEN)
    gestoppt(f, f.lauf(ci))
    assert not any(x[0] == "voll_starten" for x in ci.aufrufe)


@fall("main ist weiter (kein fast-forward) -> Stopp statt ungeprüftem Merge-Stand")
def t_kein_ff(f):
    schreiben(os.path.join(f.rep, "anderes.txt"), "y")
    git(f.rep, "add", "-A")
    git(f.rep, "commit", "-q", "-m", "main weiter")
    git(f.rep, "push", "-q", "origin", "main")
    f.main_vorher = f.origin_main()
    gestoppt(f, f.lauf(ErsatzCI([VOLL_GRUEN])))
    assert "fast-forward" in f.text


@fall("Signieren rot (Werkzeug gibt Schlüssel aus) -> Stopp, Schlüssel geschwärzt")
def t_signieren_rot(f):
    os.environ["FAKE_BAUEN_SCHLUESSEL_ROT"] = "1"
    gestoppt(f, f.lauf(ErsatzCI([VOLL_GRUEN])), ("release_pruefen.py",))
    assert "signiere mit <Schlüsseldatei>" in f.text


@fall("Signieren ändert mehr als versions.json -> Stopp")
def t_signieren_fremd(f):
    os.environ["FAKE_BAUEN_FREMD"] = "1"
    gestoppt(f, f.lauf(ErsatzCI([VOLL_GRUEN])), ("release_pruefen.py",))
    assert "quelle/010_grundlagen.py" in f.text


@fall("release_pruefen rot -> Stopp vor dem Push")
def t_release_pruefen(f):
    os.environ["FAKE_ROT"] = "release_pruefen.py"
    gestoppt(f, f.lauf(ErsatzCI([VOLL_GRUEN])), ())


@fall("zweite unsignierte MoveEye-Datei -> Stopp (nur eine Version unterwegs)")
def t_zwei_versionen(f):
    pass


@fall("Schlüsseldatei falsch (Format / im Repository / fehlt) -> Stopp")
def t_schluessel(f):
    schreiben(f.key, "kein schluessel\n")
    gestoppt(f, f.lauf(ErsatzCI([VOLL_GRUEN])), ("bauen.py",))
    assert "kein schluessel" not in f.text
    im_repo = os.path.join(f.rep, "k.txt")
    schreiben(im_repo, SCHLUESSEL_INHALT)
    gestoppt(f, f.lauf(ErsatzCI([VOLL_GRUEN]), schluessel=im_repo))
    os.remove(im_repo)
    gestoppt(f, f.lauf(ErsatzCI([VOLL_GRUEN]), schluessel=None))


@fall("CI des Signier-Commits auf main rot -> gepusht (Inhalt war voll grün), aber LAUT und Exit 4")
def t_main_rot(f):
    rc = f.lauf(ErsatzCI([VOLL_GRUEN], main_rc=1))
    assert rc == 4, (rc, f.text[-800:])
    assert f.origin_main() != f.main_vorher
    assert "!!  ROT: CI von" in f.text
    kein_schluessel(f)


@fall("--probe: schreibt nichts, zeigt alle Schritte")
def t_probe(f):
    lokal = git(f.rep, "rev-parse", "main")
    ci = ErsatzCI([TEIL_GRUEN])
    rc = f.lauf(ci, probe=True)
    assert rc == 0, f.text[-1500:]
    assert f.origin_main() == f.main_vorher and git(f.rep, "rev-parse", "main") == lokal
    assert "bauen.py" not in f.protokoll() and not any(x[0] in ("voll_starten", "warten") for x in ci.aufrufe)
    assert "würde: Voll-Lauf starten" in f.text and "[14]" not in f.text and "Push auf main" in f.text
    assert not git(f.rep, "status", "--porcelain")
    assert not f.log(), "Probe schreibt kein Log"
    kein_schluessel(f)
    os.environ["FAKE_ROT"] = "geheimnis_scan.py"
    assert f.lauf(ErsatzCI([VOLL_GRUEN]), probe=True) == 1
    assert "✗ [4]" in f.text and "[11]" in f.text, "Probe läuft nach Rot weiter"


@fall("--probe --vor-push: Commit nur lokal, ohne Schlüssel grün; sonst nichts abgeschwächt, ohne --probe verweigert")
def t_vor_push(f):
    git(f.origin, "branch", "-D", "real-x")
    vp = dict(probe=True, vor_push=True, schluessel=None)
    assert f.lauf(ErsatzCI(), **vp) == 1 and "ausgecheckt ist nicht" in f.text      # main is checked out
    git(f.rep, "checkout", "-q", "real-x")
    assert f.lauf(ErsatzCI(), **vp) == 0, f.text[-1500:]
    assert f.origin_main() == f.main_vorher and not git(f.origin, "branch", "--list", "real-x") and "bauen.py" not in f.protokoll()
    assert f.lauf(ErsatzCI([VOLL_ROT]), **vp) == 1 and "ROT (Lauf" in f.text
    os.environ["FAKE_ROT"] = "geheimnis_scan.py"
    assert f.lauf(ErsatzCI(), **vp) == 1
    os.environ.pop("FAKE_ROT")
    schreiben(os.path.join(f.rep, "versions.json"), "{}")
    assert f.lauf(ErsatzCI(), **vp) == 1 and "nicht sauber" in f.text
    git(f.rep, "checkout", "--", "versions.json")
    git(f.rep, "push", "-q", "origin", "real-x")                                     # the branch on origin is further
    git(f.rep, "reset", "-q", "--hard", "main")
    git(f.rep, "commit", "-q", "--allow-empty", "-m", "anders")
    assert f.lauf(ErsatzCI(), **dict(vp, commit=git(f.rep, "rev-parse", "HEAD"))) == 1 and "zuerst einmischen" in f.text
    assert f.lauf(ErsatzCI([VOLL_GRUEN]), vor_push=True) == 2 and f.origin_main() == f.main_vorher
    assert f.lauf(ErsatzCI([VOLL_GRUEN]), probe=True, schluessel=None) == 1, "ohne --vor-push bleibt der fehlende Schlüssel rot"


@fall("Gehäuse: kein Schlüssel nötig, bau_pruefen, Inhalt nach main")
def t_geh(f):
    rc = f.lauf(ErsatzCI([VOLL_GRUEN]), schluessel=None)
    assert rc == 0, f.text[-1500:]
    assert f.origin_main() == f.sha and "bau_pruefen.py" in f.protokoll() and "bauen.py" not in f.protokoll()
    assert "Gehäuse 1.1 (Release geh-1.1 folgt" in f.text


@fall("Sim: Inhalt nach main, Sim-Pakete, anhang-json, nur-signieren, Signier-Commit")
def t_sim(f):
    ci = ErsatzCI([VOLL_GRUEN])
    rc = f.lauf(ci)
    assert rc == 0, f.text[-2000:]
    assert ("sim_pakete", "1.1.0") in ci.aufrufe
    p = f.protokoll()
    assert "bauen.py --nur-signieren" in p and "versionen.py --anhang-json 1.1.0 Notiz" in p
    assert git(f.origin, "rev-parse", "main^") == f.sha
    assert set(git(f.origin, "diff", "--name-only", f.sha, "main").split()) == {"versions.json", "simulator3d/version.json"}
    assert "Sim 1.1.0" in f.text.split("Zuletzt veröffentlicht:")[-1]
    kein_schluessel(f)


@fall("Gehäuse: nur Lauf nach Thema grün -> genügt (Besitzer 13.12.2026), kein Voll-Lauf")
def t_geh_thema(f):
    ci = ErsatzCI([THEMA_GRUEN])
    rc = f.lauf(ci, schluessel=None)
    assert rc == 0, f.text[-1500:]
    assert f.origin_main() == f.sha and not any(x[0] in ("voll_starten", "thema_starten") for x in ci.aufrufe), ci.aufrufe
    assert "nötig: CI nach Thema" in f.text


@fall("Gehäuse: alter Lauf nach Thema (ohne «Art») grün -> genügt")
def t_geh_teil_alt(f):
    assert f.lauf(ErsatzCI([TEIL_GRUEN]), schluessel=None) == 0, f.text[-1500:]


@fall("Gehäuse: Lauf nach Thema ROT (neuester) -> Stopp, auch wenn ein älterer grün war")
def t_geh_thema_rot(f):
    gestoppt(f, f.lauf(ErsatzCI([THEMA_GRUEN, THEMA_ROT]), schluessel=None), ("bau_pruefen.py",))


@fall("Gehäuse: nur «doppelt» / «probe» grün -> zählt nie, Lauf nach Regeln gestartet, grün -> veröffentlicht")
def t_geh_doppelt(f):
    ci = ErsatzCI([DOPPELT_GRUEN, PROBE_GRUEN], nach_start=dict(THEMA_GRUEN, createdAt="2026-12-09T13:00:00Z"))
    assert f.lauf(ci, schluessel=None) == 0, f.text[-1500:]
    assert [x[0] for x in ci.aufrufe if x[0].endswith("_starten")] == ["thema_starten"], ci.aufrufe


@fall("Gehäuse: nur «doppelt» grün, Lauf nach Regeln bringt nichts -> NIE pushen")
def t_geh_doppelt_nichts(f):
    ci = ErsatzCI([DOPPELT_GRUEN])
    gestoppt(f, f.lauf(ci, schluessel=None), ("bau_pruefen.py",))
    assert ("thema_starten", "real-x", f.sha) in ci.aufrufe and not any(x[0] == "voll_starten" for x in ci.aufrufe)


@fall("Sim: nur Lauf nach Thema grün -> genügt, Inhalt + Signier-Commit")
def t_sim_thema(f):
    ci = ErsatzCI([THEMA_GRUEN])
    assert f.lauf(ci) == 0, f.text[-2000:]
    assert git(f.origin, "rev-parse", "main^") == f.sha and not any(x[0].endswith("_starten") for x in ci.aufrufe)


@fall("Text: --spur keine, nur Lauf nach Thema grün -> Inhalt nach main")
def t_text_thema(f):
    rc = f.lauf(ErsatzCI([THEMA_GRUEN]), spur="keine", schluessel=None)
    assert rc == 0, f.text[-1500:]
    assert f.origin_main() == f.sha and "bauen.py" not in f.protokoll()


@fall("MoveEye + Gehäuse: Lauf nach Thema genügt NICHT (MoveEye: voller Test ist Pflicht)")
def t_mwgeh_thema(f):
    ci = ErsatzCI([THEMA_GRUEN])
    gestoppt(f, f.lauf(ci, mehrere_spuren=True))
    assert ("voll_starten", "real-x", f.sha) in ci.aufrufe and "nötig: volles CI" in f.text


def t_reine_teile():
    """pure parts: spuren_pruefen, ci_bewerten, the push guard"""
    leer = {"app": "1.0.0", "signiert": ["1.0.0"], "sim": "1.0.0", "sim_signiert": "1.0.0", "geh": "1.0", "mw_dateien": ["1.0.0"], "vorstufe": ""}
    i = dict(leer, app="1.1.0", mw_dateien=["1.0.0", "1.1.0"])
    assert release.spuren_pruefen(i, leer, "1.0") == (["mw"], False, [])
    s, v, p = release.spuren_pruefen(dict(i, mw_dateien=["1.0.0", "1.0.5", "1.1.0"]), leer, "1.0")
    assert p and "1.0.5" in p[0], p
    s, v, p = release.spuren_pruefen(i, dict(leer, app="1.0.9"), "1.0")
    assert any("wartet schon MoveEye 1.0.9" in x for x in p), p
    s, v, p = release.spuren_pruefen(dict(i, sim="1.1.0"), leer, "1.0")
    assert s == ["mw", "sim"] and any("mehrere Spuren" in x for x in p) and any("MoveEye und Sim" in x for x in p), p
    s, v, p = release.spuren_pruefen(dict(i, geh="1.1"), leer, "1.0", mehrere=True)
    assert s == ["mw", "geh"] and not p, p
    assert release.spuren_pruefen(i, leer, "1.0", "sim")[2], "--spur passt nicht"
    assert release.spuren_pruefen(leer, leer, "1.0")[2], "nichts zu veröffentlichen"
    assert release.spuren_pruefen(leer, leer, "1.0", "keine") == ([], False, [])
    alt = dict(leer, app="1.1.0", signiert=["1.0.0"], mw_dateien=["1.0.0", "1.1.0"])     # a branch from before the signing on main
    assert release.spuren_pruefen(alt, dict(leer, app="1.1.0", signiert=["1.0.0", "1.1.0"]), "1.0", "keine") == ([], False, []), \
        "schon auf main signiert = keine neue Nummer"
    s, v, p = release.spuren_pruefen(dict(i, vorstufe="1.1.0"), leer, "1.0")
    assert v and not p
    assert release.spuren_pruefen(dict(i, vorstufe="1.2.0"), leer, "1.0")[2]
    assert release.spuren_pruefen(dict(leer, sim="1.1.0"), dict(leer, sim="1.0.5"), "1.0")[2], "Sim unterwegs auf main"
    assert release.spuren_pruefen(dict(leer, geh="1.2"), dict(leer, geh="1.1"), "1.0")[2], "Gehäuse ohne Release auf main"
    b = release.ci_bewerten
    assert b([])[0] == "fehlt" and b([TEIL_GRUEN])[0] == "fehlt"
    assert b([TEIL_GRUEN, VOLL_GRUEN])[0] == "gruen" and b([VOLL_GRUEN, VOLL_ROT])[0] == "rot"
    assert b([dict(VOLL_GRUEN, status="in_progress", conclusion=None, voll=None)])[0] == "laeuft"
    assert b([dict(VOLL_GRUEN, conclusion="cancelled")])[0] == "fehlt"
    assert b([dict(TEIL_GRUEN, status="in_progress", voll=False)])[0] == "fehlt", "ein Teil-Lauf ist nie das volle CI"
    assert b([THEMA_GRUEN])[0] == "fehlt" and b([THEMA_GRUEN], "thema")[0] == "gruen" and b([VOLL_GRUEN], "thema")[0] == "gruen"
    assert b([TEIL_GRUEN], "thema")[0] == "gruen", "alter Lauf ohne «Art» (voll False) = nach Thema"
    assert b([DOPPELT_GRUEN, PROBE_GRUEN], "thema")[0] == "fehlt", "«doppelt» / «probe» zählen nie"
    assert b([dict(VOLL_GRUEN, art="signier")], "thema")[0] == "fehlt" and b([dict(VOLL_GRUEN, art="geprueft")], "voll")[0] == "fehlt"
    assert b([THEMA_GRUEN, THEMA_ROT], "thema")[0] == "rot" and b([THEMA_ROT, VOLL_GRUEN], "thema")[0] == "rot"
    assert b([dict(THEMA_GRUEN, status="in_progress", art=None, voll=None)], "thema")[0] == "laeuft"
    assert b([dict(DOPPELT_GRUEN, status="in_progress")], "thema")[0] == "fehlt"
    a = release.art_aus_log
    assert a("## CI-Auswahl: x\n\nThemen: **web**\n\nArt: **thema**") == "thema" and a("Themen: **alle**") == "voll"
    assert a("Themen: **keine**\n\nArt: **signier**") == "signier" and a("## CI-Auswahl: gleicher Commit wie main\nThemen: **keine**") == "zaehlt-nicht"
    assert a("## CI-Auswahl: PROBE (von Hand, als wären …)\nThemen: **web**") == "zaehlt-nicht" and a("Themen: **web**") == "thema"
    assert a("") is None and a("nichts") is None
    st = release.stand_aus({"quelle/010_grundlagen.py": 'APP_VERSION = "4.1.0"\n', "_namen": ["webcam_bewegung_4_1_0.py", "x.py"],
                            "versions.json": json.dumps({"versions": [{"version": "4.0.0"}], "sim": {"ver": "3.67.2", "anhang": {"ver": "3.9.0"}}}),
                            "simulator3d/scripts/main.gd": 'const VERSION := "3.9.1"\n', "hardware/gehaeuse/bau.json": '{"version": "6.1.1"}',
                            "vorstufe.json": None})
    assert st == {"app": "4.1.0", "signiert": ["4.0.0"], "sim": "3.9.1", "sim_signiert": "3.9.0", "geh": "6.1.1",
                  "mw_dateien": ["4.1.0"], "vorstufe": ""}, st


def t_push_waechter(f):
    """Release.push without a green full CI is refused - whatever the caller did before"""
    a = types.SimpleNamespace(zweig="real-x", commit=f.sha, spur="auto", schluessel=None, notiz="", probe=False, mehrere_spuren=False,
                              nicht_beobachten=False, ohne_sim_pakete=False)
    r = release.Release(a, root=f.rep, wz=f.wz, ci=ErsatzCI(), ausgabe=io.StringIO())
    r.sha = f.sha
    git(f.rep, "merge", "-q", "--ff-only", f.sha)
    try:
        r.push("Test")
        raise AssertionError("Push ohne grünes CI ging durch")
    except release.Stopp:
        pass
    r.inhalt_ci_gruen = f.sha
    schreiben(os.path.join(f.rep, "quelle", "010_grundlagen.py"), 'APP_VERSION = "9.9.9"\n')
    git(f.rep, "commit", "-q", "-am", "anderer Inhalt")
    try:
        r.push("Test")
        raise AssertionError("Push eines ungeprüften Inhalts ging durch")
    except release.Stopp:
        pass
    assert f.origin_main() == f.main_vorher


def t_signier_eltern(f):
    """release_pruefen.signier_eltern: only versions.json (+ simulator3d/version.json) changed -> the content commit counts"""
    alt = release_pruefen.ROOT
    try:
        release_pruefen.ROOT = f.rep
        git(f.rep, "merge", "-q", "--ff-only", f.sha)
        schreiben(os.path.join(f.rep, "versions.json"), "{}")
        git(f.rep, "commit", "-q", "-am", "signiert")
        assert release_pruefen.signier_eltern("HEAD") == f.sha
        schreiben(os.path.join(f.rep, "quelle", "010_grundlagen.py"), 'APP_VERSION = "1.1.1"\n')
        git(f.rep, "commit", "-q", "-am", "Inhalt")
        assert release_pruefen.signier_eltern("HEAD") is None
    finally:
        release_pruefen.ROOT = alt


def main():
    os.environ.update({"GIT_AUTHOR_NAME": "Test", "GIT_AUTHOR_EMAIL": "test@example.invalid", "GIT_COMMITTER_NAME": "Test",
                       "GIT_COMMITTER_EMAIL": "test@example.invalid", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"})
    fehler = 0
    t_reine_teile()
    print("ok  reine Teile (Spuren, nur eine Version unterwegs, volles CI, Stand lesen)")
    extra_faelle = {"zweite unsignierte MoveEye-Datei -> Stopp (nur eine Version unterwegs)": {"webcam_bewegung_1_0_5.py": "# 1.0.5\n"}}
    welche = {"Gehäuse": "geh", "Sim:": "sim", "Text:": "text", "MoveEye + Gehäuse": "mwgeh"}
    for name, fn in FAELLE + [("Push-Wächter: ohne grünes nötiges CI / mit anderem Inhalt nie", t_push_waechter),
                              ("release_pruefen: Signier-Commit zählt mit dem CI des Inhalts-Commits", t_signier_eltern)]:
        inhalt = next((v for k, v in welche.items() if name.startswith(k)), "mw")
        f = Fall(inhalt, extra_faelle.get(name))
        os.environ["FAKE_PROTOKOLL"] = f.prot
        for k in ("FAKE_ROT", "FAKE_BAUEN_FREMD", "FAKE_BAUEN_SCHLUESSEL_ROT"):
            os.environ.pop(k, None)
        try:
            if fn is t_zwei_versionen:
                gestoppt(f, f.lauf(ErsatzCI([VOLL_GRUEN])), ("bauen.py",))
                assert "1.0.5" in f.text
            else:
                fn(f)
            print("ok  " + name)
        except AssertionError as e:
            fehler += 1
            print("ROT " + name + ": " + str(e)[:1500])
        finally:
            f.weg()
    print("release_skript_test: %s" % ("alles grün" if not fehler else "%d rot" % fehler))
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main())
