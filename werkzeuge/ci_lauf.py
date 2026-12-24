#!/usr/bin/env python3
"""CI-Läufer: führt die Tests einer Gruppe aus werkzeuge/ci_tests.txt nacheinander aus (Workflow .github/workflows/ci.yml).

  python3 werkzeuge/ci_lauf.py --gruppe kern        # alle Tests der Gruppe, Zeit je Test, Exit 1 wenn einer rot ist
  python3 werkzeuge/ci_lauf.py --gruppe kern --themen web,push   # nur die Tests dieser Themen (im CI: Umgebung CI_THEMEN)
  python3 werkzeuge/ci_lauf.py --pruefen            # die Liste stimmt: jede werkzeuge/*_test.py steht drin, jede Datei gibt es
  python3 werkzeuge/ci_lauf.py --liste              # Gruppen und Tests anzeigen

Pro Test: eigenes Zeitlimit (danach Abbruch = rot), bei «1x» genau EIN zweiter Versuch (ein Erfolg erst im zweiten Versuch
wird als Warnung gemeldet, nie verschwiegen). Nach einem roten Test laufen die übrigen der Gruppe weiter, damit ein Lauf alle
Fehler zeigt. Am Schluss eine Tabelle «Test · Dauer · Ergebnis» im Protokoll und in der Zusammenfassung des Laufs auf GitHub.
Läuft auch lokal (ohne GitHub) genau gleich.

Themen (Besitzer 06.12.2026): CI_THEMEN (oder --themen) = Komma-Liste der Themen, die die Änderung betrifft (Job «Auswahl»,
werkzeuge/ci_auswahl.py). Leer oder «alle» = jeder Test der Gruppe (so auch lokal und wenn die Auswahl nicht weiss, was
geändert ist). Die Gruppen basis / basis-2 laufen immer ganz. Übersprungene Tests stehen mit «übersprungen, weil …» in der Tabelle.
"""
import argparse
import glob
import os
import re
import signal
import json
import shutil
import subprocess
import sys
import tempfile
import threading
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
LISTE = os.path.join(HIER, "ci_tests.txt")
# 13.12.2026 (Besitzer: «Langsamste Tests aufteilen»): neu verteilt, Ziel kein Job > ~10 Min. (kern-6, kern-7, rechte-3,
# rechte-4, live-3, daten-4, spiele-3 neu; Zeiten in ci_dauer.json)
GRUPPEN = ["basis", "basis-2", "kern", "kern-2", "kern-3", "kern-4", "kern-5", "kern-6", "kern-7", "rechte", "rechte-2",
           "rechte-3", "rechte-4", "live", "live-2", "live-3", "daten", "daten-2", "daten-3", "daten-4", "daten-5", "spiele-1",
           "spiele-2", "spiele-3", "simlive", "pidienst", "hand"]
IMMER = ["basis", "basis-2"]                                  # groups that always run whole (Grundprüfungen)
# 18.12.2026: tests that only pass with the job to themselves (timing in the browser: double tap, animations, «nothing lies on
# top» while a sheet slides in, map rendering with WebGL) - with --spuren they run alone after the lanes, exactly as before (no
# lane, nothing else at the same time). Each one went red at least once in a full run with lanes (runs 50365564674,
# 50368842186, 50372463824, 50383197769, 50406131804, probe 50358963784) and is green alone. A new such test: add it here (do not switch the lanes off).
ALLEIN = ["werkzeuge/werkstatt_solo_test.py", "werkzeuge/mehrstil_test.py", "werkzeuge/animation_test.py",
          "werkzeuge/untermenues_wie_radio_test.py", "werkzeuge/dateimanager_test.py", "werkzeuge/bergkarte_test.py",
          "werkzeuge/sim_intern_test.py", "werkzeuge/claude_sprechmodus_test.py", "werkzeuge/karte_3d_test.py"]


# Besitzer 19.12.2026 00:50 (Weg B): whole groups without lanes - their tests run one after the other, alone, as before
# (daten-2 = map tests with WebGL: in lanes over the time limit / red, runs 50406131804, 50408584695)
# 24.12.2026 (Besitzer): daten-2 took 25-36 min, split into daten-2 + daten-5 (about half each) - both without lanes
OHNE_SPUREN = ["daten-2", "daten-5"]


def allein(t):
    """True = this test runs alone after the lanes (ALLEIN, or its group is in OHNE_SPUREN)"""
    return t["gruppe"] in OHNE_SPUREN or any(re.search(r"(^|\s)%s(\s|$)" % re.escape(a), t["befehl"]) for a in ALLEIN)
# themes of the tests (column 4 of ci_tests.txt) - the meaning of each is in the head of ci_tests.txt
THEMEN = ["basis", "programm", "web", "fenster", "erkennung", "hardware", "push", "medien", "wandern", "rechte", "funk", "karte",
          "rucksack", "homepage", "blinki", "pi-claude", "gehaeuse", "update", "simulator", "sim-bewegung", "spiele", "pidienst",
          "hp", "usb", "druckstudio"]


def lesen(pfad=LISTE):
    """[{gruppe, limit (min), nochmal (bool), themen [..], befehl, name, zeile}] - a broken line is an error, never ignored"""
    out = []
    with open(pfad, encoding="utf-8") as f:
        for nr, ln in enumerate(f, 1):
            ln = ln.strip()
            if not ln or ln.startswith("#"):
                continue
            t = [x.strip() for x in ln.split(" | ", 5)]
            if len(t) != 6 or t[0] not in GRUPPEN or t[2] not in ("1x", "-") or not t[3] or not t[4] or not t[5]:
                sys.exit("%s Zeile %d: erwartet «Gruppe | Limit | Nochmal | Themen | Befehl | Name» (Gruppen: %s)" % (os.path.basename(pfad), nr, ", ".join(GRUPPEN)))
            if t[0] != "hand" and not re.fullmatch(r"\d{1,3}", t[1]):
                sys.exit("%s Zeile %d: Limit in Minuten fehlt" % (os.path.basename(pfad), nr))
            themen = [] if t[3] == "-" else t[3].split(",")
            falsch = [x for x in themen if x not in THEMEN]
            if falsch or (t[0] != "hand" and not themen):
                sys.exit("%s Zeile %d: Themen «%s» - erlaubt (durch Komma, ohne Leerzeichen): %s" % (os.path.basename(pfad), nr, t[3], ", ".join(THEMEN)))
            out.append({"gruppe": t[0], "limit": int(t[1]) if t[1].isdigit() else 0, "nochmal": t[2] == "1x", "themen": themen,
                        "befehl": t[4], "name": t[5], "zeile": nr})
    return out


def neueste_datei():
    """the newest webcam_bewegung_X_Y_Z.py of the repository (by number, as «sort -V»)"""
    best = None
    for p in glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")):
        m = re.search(r"webcam_bewegung_(\d+)_(\d+)_(\d+)\.py$", p)
        if m and (best is None or tuple(map(int, m.groups())) > best[0]):
            best = (tuple(map(int, m.groups())), os.path.basename(p))
    return best[1] if best else ""


def pruefen(tests):
    """the list is complete: no *_test.py outside it (that is how tests dropped out of the CI before), every file exists"""
    fehler = []
    alle = " \n".join(t["befehl"] for t in tests)
    for p in sorted(glob.glob(os.path.join(HIER, "*_test.py"))):
        if not re.search(r"werkzeuge/%s(?![\w.])" % re.escape(os.path.basename(p)), alle):
            fehler.append("werkzeuge/%s steht nicht in werkzeuge/ci_tests.txt (in eine Gruppe eintragen, oder in «hand» mit Grund)" % os.path.basename(p))
    for t in tests:
        for m in re.finditer(r"werkzeuge/[\w./-]+\.(?:py|sh)", t["befehl"]):
            if not os.path.isfile(os.path.join(REPO, m.group(0))):
                fehler.append("Zeile %d: %s gibt es nicht" % (t["zeile"], m.group(0)))
    for t in tests:
        if t["gruppe"] in IMMER and t["themen"] != ["basis"]:
            fehler.append("Zeile %d: in «%s» ist das Thema immer «basis» (die Grundprüfungen laufen immer)" % (t["zeile"], t["gruppe"]))
        elif t["gruppe"] not in IMMER and "basis" in t["themen"]:
            fehler.append("Zeile %d: Thema «basis» nur in den Gruppen %s" % (t["zeile"], ", ".join(IMMER)))
    da = {t["gruppe"] for t in tests}
    for g in GRUPPEN:
        if g != "hand" and g not in da:
            fehler.append("Gruppe «%s» hat keinen Test" % g)
    for f in fehler:
        print("FEHLER: " + f)
        if os.environ.get("GITHUB_ACTIONS"):
            print("::error title=Testliste::" + f)
    n_hand = sum(1 for t in tests if t["gruppe"] == "hand")
    print("Testliste: %d Tests in %d Gruppen, %d nur von Hand – %s" % (len(tests) - n_hand, len(da - {"hand"}), n_hand, "OK" if not fehler else "%d Fehler" % len(fehler)))
    for t in tests:
        if t["gruppe"] == "hand":
            print("  nicht im CI: %s  (%s)" % (t["befehl"], t["name"]))
    return 1 if fehler else 0


def spur_argv(spur, befehl, env):
    """the command in lane «spur» (werkzeuge/ci_spur.sh): own network namespace (own localhost / ports), own /tmp, same user,
    the same environment (passed explicitly, sudo would reset it)"""
    tmp = os.path.join(tempfile.gettempdir(), "mw_spur%d" % spur)
    os.makedirs(os.path.join(tmp, ".X11-unix"), exist_ok=True)
    os.chmod(tmp, 0o1777)
    os.chmod(os.path.join(tmp, ".X11-unix"), 0o1777)
    return (["sudo", "-n", "ip", "netns", "exec", "mw-spur%d" % spur, "unshare", "--mount", "--propagation", "private",
             "sh", "-c", 'mount --bind "$0" /tmp && exec "$@"', tmp,
             "setpriv", "--reuid", str(os.getuid()), "--regid", str(os.getgid()), "--init-groups",
             "env", "-i"] + ["%s=%s" % (k, v) for k, v in env.items()] + ["bash", "-c", "cd \"$0\" && exec bash -c \"$1\"", REPO, befehl])


def spur_aufraeumen(spur):
    """after a time limit in a lane: everything still running in its network namespace is stopped (sudo: root processes)"""
    subprocess.run("sudo -n ip netns pids mw-spur%d 2>/dev/null | xargs -r sudo -n kill -9 2>/dev/null" % spur, shell=True)


def einmal(befehl, limit_min, env, spur=0, log=None):
    """run one command in its own process group (spur > 0: in that lane, output into «log»); (ok, seconds, reason)"""
    t0 = time.time()
    if spur:
        p = subprocess.Popen(spur_argv(spur, befehl, env), cwd=REPO, start_new_session=True, stdout=log, stderr=subprocess.STDOUT,
                             stdin=subprocess.DEVNULL)
        try:
            rc = p.wait(timeout=limit_min * 60)
            return rc == 0, time.time() - t0, "" if rc == 0 else "Exit-Code %d" % rc
        except subprocess.TimeoutExpired:
            spur_aufraeumen(spur)
            try:
                p.wait(timeout=20)
            except subprocess.TimeoutExpired:
                pass
            return False, time.time() - t0, "Zeitlimit %d min" % limit_min
    p = subprocess.Popen(["bash", "-c", befehl], cwd=REPO, env=env, start_new_session=True)
    try:
        rc = p.wait(timeout=limit_min * 60)
        return rc == 0, time.time() - t0, "" if rc == 0 else "Exit-Code %d" % rc
    except subprocess.TimeoutExpired:
        for sig in (signal.SIGTERM, signal.SIGKILL):       # the whole group: the test may have started MoveEye / a browser
            try:
                os.killpg(p.pid, sig)
            except OSError:
                pass
            try:
                p.wait(timeout=10)
                break
            except subprocess.TimeoutExpired:
                pass
        return False, time.time() - t0, "Zeitlimit %d min" % limit_min


def dauer(s):
    return "%d:%02d" % (int(s) // 60, int(s) % 60)


def themen_lesen(text):
    """CI_THEMEN / --themen -> set of themes, None = all"""
    w = [x for x in re.split(r"[\s,]+", text or "") if x]
    return None if not w or "alle" in w else set(w)


def dauer_s(t):
    """measured seconds of a test (werkzeuge/ci_dauer.json, «web»), for distributing the tests onto the lanes"""
    global _DAUER
    if _DAUER is None:
        try:
            with open(os.path.join(HIER, "ci_dauer.json"), encoding="utf-8") as f:
                d = json.load(f)
            _DAUER = dict(d.get("web") or {})
            _DAUER.update(d.get("web_spur") or {})             # measured in lanes (18.12.2026) - closer to what the lanes do
        except (OSError, ValueError):
            _DAUER = {}
    return float(_DAUER.get(t["befehl"], 120))


_DAUER = None


def spuren_bereit(n):
    """set up n lanes (werkzeuge/ci_spur.sh, needs sudo without password, as on GitHub) - False = not possible here"""
    if n <= 1 or not shutil.which("sudo") or not shutil.which("ip") or not shutil.which("setpriv") or not shutil.which("unshare"):
        return False
    r = subprocess.run(["sudo", "-n", "bash", os.path.join(HIER, "ci_spur.sh"), "einrichten", str(n)], capture_output=True, text=True)
    print((r.stdout + r.stderr).strip(), flush=True)
    return r.returncode == 0


def spuren_verteilen(laufen, n):
    """the tests onto n lanes: longest first into the emptiest lane (LPT, times from ci_dauer.json); in a lane they keep the
    order of the list"""
    spuren = [[] for _ in range(n)]
    last = [0.0] * n
    for i, t in sorted(enumerate(laufen), key=lambda x: (-dauer_s(x[1]), x[0])):
        k = min(range(n), key=lambda j: (last[j], j))
        spuren[k].append((i, t))
        last[k] += dauer_s(t)
    return [[t for _i, t in sorted(sp, key=lambda x: x[0])] for sp in spuren], last


def spuren_laufen(laufen, n, env, gh, zeilen):
    """the tests in n lanes at the same time (each lane one after the other, as before: same limit, same «1x»); the output of
    a test comes in one piece when it has ended (never mixed). Returns the number of red tests."""
    teile, sek = spuren_verteilen(laufen, n)
    print("%d Spuren (je eigenes Netz und /tmp, werkzeuge/ci_spur.sh), geschätzt: %s" % (
        n, " · ".join("Spur %d %s (%d Tests)" % (k + 1, dauer(s), len(teile[k])) for k, s in enumerate(sek))), flush=True)
    sperre = threading.Lock()
    rot = [0]
    logs = tempfile.mkdtemp(prefix="mw_spurlog_")

    def spur(k):
        for t in teile[k]:
            versuche, gesamt = 0, 0.0
            while True:
                versuche += 1
                lp = os.path.join(logs, "%d_%d.log" % (k, versuche))
                with open(lp, "wb") as log:
                    ok, s, grund = einmal(t["befehl"], t["limit"], env, spur=k + 1, log=log)
                gesamt += s
                with sperre:
                    print(("::group::" if gh else "\n===== ") + "%s%s  [Spur %d]" % (t["name"], " (zweiter Versuch)" if versuche == 2 else "", k + 1), flush=True)
                    print("$ " + t["befehl"], flush=True)
                    with open(lp, "rb") as f:
                        sys.stdout.buffer.write(f.read())
                    sys.stdout.flush()
                    if gh:
                        print("::endgroup::", flush=True)
                    print("%s  %s  %s%s" % ("OK    " if ok else "FEHLER", dauer(s), t["name"], "" if ok else "  (" + grund + ")"), flush=True)
                    if not ok and t["nochmal"] and versuche == 1 and gh:
                        print("::warning title=Zweiter Versuch::%s: erster Versuch rot (%s) - genau ein zweiter Versuch" % (t["name"][:80], grund), flush=True)
                if ok or not t["nochmal"] or versuche == 2:
                    break
            with sperre:
                if ok and versuche == 2 and gh:
                    print("::warning title=Wackelt::%s: erst im zweiten Versuch grün" % t["name"][:80], flush=True)
                if not ok:
                    rot[0] += 1
                    if gh:
                        print("::error title=Test rot::%s (%s%s) - Befehl: %s" % (t["name"][:80], grund, ", auch im zweiten Versuch" if versuche == 2 else "", t["befehl"]), flush=True)
                zeilen.append((t["name"], gesamt, "✅ grün" if ok and versuche == 1 else "⚠️ grün im 2. Versuch" if ok else "❌ rot (%s)" % grund, t["limit"]))

    fs = [threading.Thread(target=spur, args=(k,), daemon=True) for k in range(n)]
    for f in fs:
        f.start()
    for f in fs:
        f.join()
    shutil.rmtree(logs, ignore_errors=True)
    return rot[0]


def nur_lesen(text):
    """CI_NUR (pre-run «Vorlauf», betroffen.py): line numbers of ci_tests.txt -> set, None = no restriction"""
    w = [int(x) for x in re.findall(r"\d+", text or "")]
    return set(w) if w else None


def gruppe_laufen(tests, gruppe, themen=None, spuren=1, nur=None):
    gh = bool(os.environ.get("GITHUB_ACTIONS"))
    env = dict(os.environ, PYTHONUNBUFFERED="1", MW=neueste_datei())
    env.setdefault("CI_STRENG", "--streng" if os.environ.get("GITHUB_REF") == "refs/heads/main" else "")
    zeilen, rot = [], 0
    t_start = time.time()
    weg, laufen = [], []
    gruppen = gruppe.split(",")                                  # 18.12.2026: several groups in one job («kern,kern-2»)
    for t in [x for x in tests if x["gruppe"] in gruppen]:
        if nur is not None:                                      # pre-run: exactly the affected tests, also of the basic checks
            if t["zeile"] in nur:
                laufen.append(t)
            else:
                weg.append(t)
                zeilen.append((t["name"], 0.0, "⏭️ von der Änderung nicht betroffen", t["limit"]))
        elif themen is not None and t["gruppe"] not in IMMER and not (set(t["themen"]) & themen):
            weg.append(t)
            print("übersprungen  %s  (übersprungen, weil die Änderung keines seiner Themen betrifft: %s)" % (t["name"][:90], ",".join(t["themen"])), flush=True)
            zeilen.append((t["name"], 0.0, "⏭️ übersprungen, weil kein Thema betroffen (%s)" % ",".join(t["themen"]), t["limit"]))
        else:
            laufen.append(t)
    spuren = max(1, min(spuren, len(laufen)))
    if spuren > 1 and not spuren_bereit(spuren):
        print(("::warning title=Spuren::" if gh else "") + "Spuren nicht möglich (sudo / netns) - die Tests laufen nacheinander", flush=True)
        spuren = 1
    allein_ = [t for t in laufen if allein(t)] if spuren > 1 else []
    if spuren > 1 and len(laufen) - len(allein_) < 2:
        spuren, allein_ = 1, []
    if spuren > 1:
        rot = spuren_laufen([t for t in laufen if t not in allein_], spuren, env, gh, zeilen)
        if allein_:
            print("allein (nach den Spuren, nichts anderes gleichzeitig - wie bisher): %s" % " · ".join(t["name"][:50] for t in allein_), flush=True)
    for t in (laufen if spuren == 1 else allein_):
        versuche, gesamt = 0, 0.0
        while True:
            versuche += 1
            print(("::group::" if gh else "\n===== ") + "%s%s" % (t["name"], " (zweiter Versuch)" if versuche == 2 else ""), flush=True)
            print("$ " + t["befehl"], flush=True)
            ok, sek, grund = einmal(t["befehl"], t["limit"], env)
            gesamt += sek
            sys.stdout.flush()
            if gh:
                print("::endgroup::", flush=True)
            print("%s  %s  %s%s" % ("OK    " if ok else "FEHLER", dauer(sek), t["name"], "" if ok else "  (" + grund + ")"), flush=True)
            if ok or not t["nochmal"] or versuche == 2:
                break
            if gh:
                print("::warning title=Zweiter Versuch::%s: erster Versuch rot (%s) - genau ein zweiter Versuch" % (t["name"][:80], grund), flush=True)
        if ok and versuche == 2 and gh:
            print("::warning title=Wackelt::%s: erst im zweiten Versuch grün" % t["name"][:80], flush=True)
        if not ok:
            rot += 1
            if gh:
                print("::error title=Test rot::%s (%s%s) - Befehl: %s" % (t["name"][:80], grund, ", auch im zweiten Versuch" if versuche == 2 else "", t["befehl"]), flush=True)
        zeilen.append((t["name"], gesamt, "✅ grün" if ok and versuche == 1 else "⚠️ grün im 2. Versuch" if ok else "❌ rot (%s)" % grund, t["limit"]))
    if not zeilen:
        sys.exit("Gruppe «%s» hat keinen Test (werkzeuge/ci_tests.txt)" % gruppe)
    reihe = {t["name"]: i for i, t in enumerate(tests)}
    zeilen.sort(key=lambda z: reihe.get(z[0], 0))                 # the table in the order of the list (also with lanes)
    kopf = "Gruppe%s «%s»: %d Tests%s, %s%s%s" % ("n" if len(gruppen) > 1 else "", gruppe, len(zeilen) - len(weg), " in %d Spuren" % spuren if spuren > 1 else "",
                                             dauer(time.time() - t_start),
                                             " (%d übersprungen, Themen: %s)" % (len(weg), ",".join(sorted(themen or [])) or "Vorlauf") if weg else "",
                                             "" if not rot else " – %d ROT" % rot)
    print("\n" + kopf)
    for name, sek, erg, _lim in zeilen:
        print("  %6s  %-24s %s" % (dauer(sek), erg, name))
    zus = os.environ.get("GITHUB_STEP_SUMMARY")
    if zus:
        with open(zus, "a", encoding="utf-8") as f:
            f.write("### %s\n\n| Test | Dauer | Limit | Ergebnis |\n|---|---:|---:|---|\n" % kopf)
            for name, sek, erg, lim in zeilen:
                f.write("| %s | %s | %d min | %s |\n" % (name.replace("|", "/"), dauer(sek), lim, erg))
            f.write("\n")
    return 1 if rot else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gruppe", default="")
    ap.add_argument("--pruefen", action="store_true")
    ap.add_argument("--liste", action="store_true")
    ap.add_argument("--spuren", type=int, default=int(os.environ.get("CI_SPUREN") or 1),
                    help="so viele Tests gleichzeitig, jeder in eigener Spur (Netz + /tmp, werkzeuge/ci_spur.sh; Standard: CI_SPUREN oder 1)")
    ap.add_argument("--themen", default=None, help="Komma-Liste (Standard: Umgebung CI_THEMEN; leer / «alle» = alles)")
    a = ap.parse_args()
    tests = lesen()
    if a.pruefen:
        return pruefen(tests)
    if a.liste or not a.gruppe:
        for g in GRUPPEN:
            print(g)
            for t in tests:
                if t["gruppe"] == g:
                    print("   %s%s  %-28s %s" % ("%2d min " % t["limit"] if t["limit"] else "       ", "1x" if t["nochmal"] else "  ", ",".join(t["themen"]) or "-", t["befehl"]))
        return 0
    if any(g not in GRUPPEN or g == "hand" for g in a.gruppe.split(",")):
        sys.exit("unbekannte Gruppe «%s» (%s)" % (a.gruppe, ", ".join(g for g in GRUPPEN if g != "hand")))
    th = themen_lesen(a.themen if a.themen is not None else os.environ.get("CI_THEMEN", ""))
    return gruppe_laufen(tests, a.gruppe, th, a.spuren, nur_lesen(os.environ.get("CI_NUR", "")))


if __name__ == "__main__":
    sys.exit(main())
