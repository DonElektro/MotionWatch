#!/usr/bin/env python3
"""Stand der Testrechner für das Büro (Nr. sim-54): eine kleine Datei je Gerät auf dem Zweig «testrechner-stand».

  testrechner_stand.py melden --repo OWNER/NAME --lauf RUN_ID --phase beginn|ende     (nur auf einem GitHub-Rechner, GH_TOKEN)
  testrechner_stand.py --selbsttest                                                    (ohne Netz, im CI Gruppe basis)

Aufgerufen von .github/workflows/testrechner_stand.yml, das jeder Ablauf mit einem Testrechner zweimal einbindet. Die Testrechner
selbst haben kein Schreibrecht. Geschrieben wird immer die Wahrheit laut GitHub (welcher Job rechnet gerade auf welchem Gerät), nicht
das Ereignis: So ist die Reihenfolge egal, wenn ein Lauf endet und der nächste schon begonnen hat.
Format: {"z": "frei" | "test" | "nebenbei", "was": höchstens 60 Zeichen, "seit": ms, "t": ms}. Datei fehlt = nicht eingerichtet.
«frei» heisst nur: kein Test. Ob das Gerät an ist, weiss GitHub hier nicht. Der Zweig ist öffentlich: nur Gerät, Zustand, Zeit, Testname.
"""
import argparse
import base64
import datetime
import json
import os
import re
import subprocess
import sys
import tempfile
import time

GERAETE = ("hp", "laptop", "tablet")
ZWEIG = "testrechner-stand"
TEST = re.compile(r"hp-test/([A-Za-z0-9._-]{1,60})(?![A-Za-z0-9._/-])")
NEBENBEI = {"dauer_hp": "Dauerrechnen", "erkennung_hp": "Erkennung", "pruefstand": "Prüfstand", "tiere_fps_hp": "Tiere Bilder/s",
            "hp_diagnose": "Diagnose"}
LIES_MICH = """# Stand der Testrechner
Eine kleine Datei je Gerät (`hp.json`, `laptop.json`, `tablet.json`), geschrieben von GitHub bei Beginn und Ende eines Tests. Keine Datei = nicht eingerichtet.
`{"z": "frei" | "test" | "nebenbei", "was": Testname (höchstens 60 Zeichen), "seit": ms, "t": ms}`. «frei» heisst nur: Es läuft kein Test. Ob das Gerät an ist, steht hier nicht.
Öffentlich: nur Gerät, Zustand, Zeit und Testname. Der Zweig hat keine Abläufe und startet kein CI.
"""


def ms(text):
    """«2026-12-28T15:56:03Z» -> ms, None if missing"""
    try:
        return int(datetime.datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc).timestamp() * 1000)
    except (TypeError, ValueError):
        return None


def geraet(job):
    n = job.get("runner_name") or ""
    return n[8:] if n.startswith("moveeye-") and n[8:] in GERAETE else None


def was(lauf):
    """-> (state, name) of a run; the name is never taken over unchecked (branch names are free text)"""
    datei = os.path.basename((lauf.get("path") or "").split("@")[0]).rsplit(".", 1)[0]
    if datei == "hp_helfer":
        m = TEST.search(lauf.get("display_title") or "")
        return "test", m.group(1) if m else "Test"
    return "nebenbei", NEBENBEI.get(datei, "anderer Ablauf")


def rechnen(alt, laeufe, eigener, phase, jetzt):
    """old files + running runs [(run, jobs)] -> files to write (only what changed)"""
    aktiv, zu_ende = {}, {}
    for lauf, jobs in laeufe:
        for j in jobs:
            g = geraet(j)
            if not g:
                continue
            meiner = str(lauf.get("id")) == str(eigener)
            if j.get("status") == "in_progress" and not (meiner and phase == "ende"):    # «ende»: needs says it is over
                z, name = was(lauf)
                aktiv[g] = {"z": z, "was": name, "seit": ms(j.get("started_at")) or jetzt}
            elif meiner:
                zu_ende[g] = max(zu_ende.get(g, 0), ms(j.get("completed_at")) or jetzt)
    neu = {}
    for g in GERAETE:
        a = alt.get(g)
        if g in aktiv:
            n = aktiv[g]
        elif g in zu_ende:
            n = {"z": "frei", "was": "", "seit": zu_ende[g]}
            if a and a.get("z") == "frei" and (a.get("seit") or 0) >= n["seit"]:
                continue
        elif a and a.get("z") != "frei":                 # left over from a run that never reported its end
            n = {"z": "frei", "was": "", "seit": jetzt}
        else:
            continue
        if not a or any(a.get(k) != n[k] for k in n):
            neu[g] = dict(n, t=jetzt)
    return neu


# ------------------------------------------------------------------ GitHub
def api(pfad):
    for i in range(4):
        r = subprocess.run(["gh", "api", pfad], capture_output=True, text=True)
        if r.returncode == 0:
            return json.loads(r.stdout)
        time.sleep(3 * (i + 1))
    raise RuntimeError("GitHub: " + r.stderr.strip()[:200])


def laeufe_holen(repo, eigener):
    ids = {str(x["id"]): x for x in api("repos/%s/actions/runs?status=in_progress&per_page=100" % repo)["workflow_runs"]}
    if str(eigener) not in ids:
        ids[str(eigener)] = api("repos/%s/actions/runs/%s" % (repo, eigener))
    out = []
    for i, lauf in ids.items():
        datei = os.path.basename((lauf.get("path") or "").split("@")[0]).rsplit(".", 1)[0]
        if i == str(eigener) or datei == "hp_helfer" or datei in NEBENBEI:       # the others never use a test machine
            out.append((lauf, api("repos/%s/actions/runs/%s/jobs?per_page=100" % (repo, i))["jobs"]))
    return out


def warten(repo, lauf, bis):
    """until a test machine has taken the job of this run -> True; False = nothing to report"""
    while time.time() < bis:
        jobs = api("repos/%s/actions/runs/%s/jobs?per_page=100" % (repo, lauf))["jobs"]
        if any(geraet(j) for j in jobs):
            return True
        time.sleep(30)
    return False


# ------------------------------------------------------------------ Zweig
def git(ordner, *a, env=None):
    return subprocess.run(["git", "-C", ordner, *a], capture_output=True, text=True, env=dict(os.environ, **(env or {})))


def schreiben(url, holen, env=None, versuche=6, pause=2.0):
    """clone the branch, work out the new files, push; somebody was faster -> again from the start. -> written devices"""
    for i in range(versuche):
        with tempfile.TemporaryDirectory() as d:
            git(d, "init", "-q")
            da = git(d, "fetch", "-q", "--depth=1", url, "refs/heads/" + ZWEIG, env=env).returncode == 0
            if da:
                git(d, "checkout", "-q", "-B", ZWEIG, "FETCH_HEAD")
            else:
                r = git(d, "ls-remote", "--heads", url, ZWEIG, env=env)
                if r.returncode or r.stdout.strip():     # no answer is not «no branch»
                    time.sleep(pause * (i + 1))
                    continue
                git(d, "checkout", "-q", "--orphan", ZWEIG)
            alt = {}
            for g in GERAETE:
                try:
                    with open(os.path.join(d, g + ".json"), encoding="utf-8") as f:
                        x = json.load(f)
                    alt[g] = x if isinstance(x, dict) else {}
                except (OSError, ValueError):
                    pass
            neu = holen(alt)
            if not neu:
                return {}
            for g, x in neu.items():
                with open(os.path.join(d, g + ".json"), "w", encoding="utf-8") as f:
                    f.write(json.dumps(x, ensure_ascii=False) + "\n")
            with open(os.path.join(d, "LIES_MICH.md"), "w", encoding="utf-8") as f:
                f.write(LIES_MICH)
            git(d, "add", "-A")
            git(d, "-c", "user.name=Testrechner", "-c", "user.email=testrechner@users.noreply.github.com", "commit", "-q", "-m",
                "Stand: %s [skip ci]" % ", ".join("%s %s" % (g, x["z"]) for g, x in sorted(neu.items())))
            if git(d, "push", "-q", url, "HEAD:refs/heads/" + ZWEIG, env=env).returncode == 0:
                return neu
        time.sleep(pause * (i + 1))
    raise RuntimeError("Zweig %s nicht geschrieben (%d Versuche)" % (ZWEIG, versuche))


def melden(a):
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", a.repo) or not a.lauf.isdigit():
        raise RuntimeError("--repo / --lauf unlesbar")
    if a.phase == "beginn" and not warten(a.repo, a.lauf, time.time() + a.max_min * 60):
        return "kein Testrechner hat den Auftrag übernommen"
    schluessel = base64.b64encode(("x-access-token:" + os.environ["GH_TOKEN"]).encode()).decode()
    env = {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "http.https://github.com/.extraheader",
           "GIT_CONFIG_VALUE_0": "AUTHORIZATION: basic " + schluessel, "GIT_TERMINAL_PROMPT": "0"}    # never on a command line
    neu = schreiben("https://github.com/%s.git" % a.repo,
                    lambda alt: rechnen(alt, laeufe_holen(a.repo, a.lauf), a.lauf, a.phase, int(time.time() * 1000)), env)
    return ", ".join("%s: %s %s" % (g, x["z"], x["was"]) for g, x in sorted(neu.items())) or "nichts Neues"


# ------------------------------------------------------------------ Selbsttest
def selbsttest():
    fehler = []

    def ok(name, bed):
        if not bed:
            fehler.append(name)
            print("FEHLER: " + name)

    def lauf(i, datei, titel="", **job):
        return ({"id": i, "path": ".github/workflows/%s.yml" % datei, "display_title": titel}, [{"runner_name": "GitHub Actions 5", "status": "in_progress"}, job])

    t0, t1 = "2026-12-28T15:52:06Z", "2026-12-28T15:56:03Z"
    j = ms(t1) + 5000
    an = lauf(1, "hp_helfer", "HP-Test hp-test/pflanzen-2 @abc", runner_name="moveeye-hp", status="in_progress", started_at=t0)
    aus = lauf(1, "hp_helfer", "HP-Test hp-test/pflanzen-2 @abc", runner_name="moveeye-hp", status="completed", started_at=t0, completed_at=t1)
    frei = {"hp": {"z": "frei", "was": "", "seit": 5, "t": 5}}
    test = {"hp": {"z": "test", "was": "pflanzen-2", "seit": ms(t0), "t": ms(t0)}}
    ok("Beginn", rechnen(frei, [an], 1, "beginn", j) == {"hp": {"z": "test", "was": "pflanzen-2", "seit": ms(t0), "t": j}})
    ok("Ende", rechnen(test, [aus], 1, "ende", j) == {"hp": {"z": "frei", "was": "", "seit": ms(t1), "t": j}})
    ok("Ende, GitHub zeigt den eigenen Job noch als laufend", rechnen(test, [an], 1, "ende", j)["hp"]["z"] == "frei")
    ok("noch einmal melden ändert nichts", rechnen(test, [an], 1, "beginn", j) == {} and rechnen({"hp": {"z": "frei", "was": "", "seit": ms(t1)}}, [aus], 1, "ende", j) == {})
    ok("kurzer Test, Beginn verpasst: «zuletzt» stimmt trotzdem", rechnen(frei, [aus], 1, "ende", j)["hp"]["seit"] == ms(t1))
    dauer = lauf(2, "dauer_hp", runner_name="moveeye-hp", status="in_progress", started_at=t1)
    ok("Ende, der nächste Lauf rechnet schon", rechnen(test, [aus, dauer], 1, "ende", j)["hp"] == {"z": "nebenbei", "was": "Dauerrechnen", "seit": ms(t1), "t": j})
    lap = lauf(3, "hp_helfer", "HP-Test hp-test/b @abc", runner_name="moveeye-laptop", status="in_progress", started_at=t1)
    ok("zwei Geräte", {g: x["z"] for g, x in rechnen(frei, [an, lap], 3, "beginn", j).items()} == {"hp": "test", "laptop": "test"})
    ok("liegen gebliebenes «belegt» wird zurückgesetzt", rechnen(test, [lap], 3, "beginn", j)["hp"]["z"] == "frei")
    ok("nie eingerichtet bleibt ohne Datei", "tablet" not in rechnen(frei, [an], 1, "beginn", j))
    for titel in ("HP-Test $(id) @a", "hp-test/a;rm -rf", "hp-test/" + "x" * 61, "hp-test/../../x", "", None):
        n = was({"path": ".github/workflows/hp_helfer.yml", "display_title": titel})[1]
        ok("Testname %r -> %r" % (titel, n), re.fullmatch(r"[A-Za-z0-9._-]{1,60}", n))
    ok("fremder Runner zählt nicht", rechnen(frei, [lauf(1, "hp_helfer", runner_name="moveeye-anderer", status="in_progress")], 1, "beginn", j) == {})

    with tempfile.TemporaryDirectory() as d:             # the branch: first write, somebody faster, no change
        url = os.path.join(d, "r.git")
        subprocess.run(["git", "init", "-q", "--bare", url], check=True)

        def lesen(g):
            r = subprocess.run(["git", "-C", url, "show", "%s:%s.json" % (ZWEIG, g)], capture_output=True, text=True)
            return json.loads(r.stdout) if r.returncode == 0 else None

        schreiben(url, lambda alt: rechnen(alt, [an], 1, "beginn", j), pause=0)
        ok("Zweig neu angelegt", lesen("hp") and lesen("hp")["was"] == "pflanzen-2" and lesen("laptop") is None)
        mal = []

        def holen(alt):
            mal.append(1)
            if len(mal) == 1:                            # another run writes between fetch and push
                schreiben(url, lambda x: rechnen(x, [an, lap], 3, "beginn", j), pause=0)
            return rechnen(alt, [aus, lap], 1, "ende", j)
        schreiben(url, holen, pause=0)
        ok("zwei gleichzeitig: keiner überschreibt den anderen", len(mal) == 2 and lesen("hp")["z"] == "frei" and lesen("laptop")["z"] == "test")
        ok("nichts Neues: kein Commit", schreiben(url, lambda alt: {}, pause=0) == {})
        try:
            schreiben(os.path.join(d, "gibt-es-nicht"), lambda alt: test, versuche=2, pause=0)
            ok("nicht erreichbar", False)
        except RuntimeError:
            pass

    wf = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".github", "workflows")
    for n in sorted(os.listdir(wf)) if os.path.isdir(wf) else []:      # every workflow with a test machine reports both ends
        with open(os.path.join(wf, n), encoding="utf-8") as f:
            text = f.read()
        if re.search(r"^\s+runs-on:.*(moveeye-|vorpruefung\.outputs\.labels)", text, re.M):
            ok(n + " meldet Beginn und Ende", re.search(r"phase: beginn", text) and re.search(r"phase: ende", text)
               and (n[:-4] in NEBENBEI or n == "hp_helfer.yml"))
    print("Selbsttest testrechner_stand.py: " + ("%d Fehler" % len(fehler) if fehler else "OK"))
    return 1 if fehler else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--selbsttest", action="store_true")
    sub = ap.add_subparsers(dest="befehl")
    m = sub.add_parser("melden")
    m.add_argument("--repo", required=True)
    m.add_argument("--lauf", required=True)
    m.add_argument("--phase", choices=["beginn", "ende"], required=True)
    m.add_argument("--max-min", type=int, default=340)
    a = ap.parse_args()
    if a.selbsttest:
        return selbsttest()
    if a.befehl != "melden":
        ap.print_help()
        return 2
    try:
        print(melden(a))
    except (RuntimeError, KeyError, ValueError, OSError) as e:       # the display must never turn a test red
        print("::warning title=Stand der Testrechner::nicht gemeldet: %s" % str(e).replace("\n", " ")[:200])
    return 0


if __name__ == "__main__":
    sys.exit(main())
