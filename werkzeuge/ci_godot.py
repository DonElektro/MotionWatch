#!/usr/bin/env python3
"""CI: die Godot-Tests eines Pakets (Job «Simulator · <Paket>» in .github/workflows/ci.yml), wie bisher die Schleife in ci.yml.

  python3 werkzeuge/ci_godot.py            # Umgebung: TESTS (durch Leerzeichen), SPUREN («a b|c|d» = Spuren, sonst TESTS
                                           # nacheinander), PAKET, T_JOB (Startzeit des Jobs), GODOT_BIN

18.12.2026 (Besitzer: «volles CI schneller, ohne weniger zu prüfen»): die Godot-Tests warten fast nur (CPU ~10 %), darum laufen
die Spuren eines Pakets gleichzeitig, jede Spur nacheinander - jede in eigenem Netz und /tmp (werkzeuge/ci_spur.sh, wie
ci_lauf.py --spuren). Sonst genau wie vorher in ci.yml (06.12.2026): ein roter Test hält die anderen nicht an; jeder Test hat
ein eigenes HOME unter /tmp (hospiz_test besteht darauf); bis 3 Versuche; grün = Exit 0 und kein «SCRIPT ERROR»; was der
Test meldet (FEHL / FEHLT / FEHLER / SCRIPT ERROR) geht sofort als ::error:: hoch; jeder Versuch bekommt nur die Restzeit des
Jobs (43 der 45 Min. ab T_JOB) - ein Test ohne Restzeit ist rot, nie still übersprungen. Ohne sudo / netns (lokal): eine Spur
nach der anderen, laut gemeldet.
"""
import os
import re
import subprocess
import sys
import tempfile
import threading
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
SIM = os.path.join(REPO, "simulator3d")
sys.path.insert(0, HIER)
import ci_lauf  # noqa: E402  (spuren_bereit, spur_argv, spur_aufraeumen - die Spuren sind dieselben wie bei den Web-Tests)

JOB_S = 43 * 60
MELD = re.compile(rb"^(FEHL|FEHLT|FEHLER)\b|FEHLER|SCRIPT ERROR", re.M)


def mmss(s):
    return "%d:%02d" % (int(s) // 60, int(s) % 60)


def takt(name):
    """Kopfzeile «## CI: --fixed-fps N» im Test: fester Takt, der Test rechnet so schnell er kann statt in Echtzeit
    (roboter_fahrzeug_test 22.12.2026: über 15 Min. in Echtzeit, rund 5 Min. mit festem Takt)"""
    try:
        with open(os.path.join(SIM, "..", "werkzeuge", name + ".gd"), encoding="utf-8") as f:
            m = re.search(r"^## CI: --fixed-fps (\d{2,3})$", f.read(6000), re.M)
    except OSError:
        return []
    return ["--fixed-fps", m.group(1)] if m else []


class Lauf:
    def __init__(self, godot, t_job, gh, rtemp):
        self.godot, self.t_job, self.gh, self.rtemp = godot, t_job, gh, rtemp
        self.sperre = threading.Lock()
        self.zeilen = {}
        self.rot = 0

    def godot_lauf(self, spur, argv, home, log, limit):
        """one Godot process (limit s); in a lane: netns + own /tmp. -> exit code (124 = time over, as «timeout»)"""
        env = dict(os.environ, HOME=home)
        befehl = "rm -rf \"$HOME\"; mkdir -p \"$HOME\"; cd %s && exec %s" % (
            subprocess.list2cmdline([SIM]), " ".join("'%s'" % a.replace("'", "'\\''") for a in argv))
        with open(log, "wb") as f:
            if spur:
                p = subprocess.Popen(ci_lauf.spur_argv(spur, befehl, env), cwd=SIM, stdout=f, stderr=subprocess.STDOUT,
                                     stdin=subprocess.DEVNULL, start_new_session=True)
            else:
                p = subprocess.Popen(["bash", "-c", befehl], cwd=SIM, env=env, stdout=f, stderr=subprocess.STDOUT,
                                     stdin=subprocess.DEVNULL, start_new_session=True)
            try:
                return p.wait(timeout=limit)
            except subprocess.TimeoutExpired:
                if spur:
                    ci_lauf.spur_aufraeumen(spur)
                else:
                    try:
                        os.killpg(p.pid, 9)
                    except OSError:
                        pass
                try:
                    p.wait(timeout=20)
                except subprocess.TimeoutExpired:
                    pass
                return 124

    def parse(self, spur, out):
        """main scene without picture: every script must load, schnittstelle.gd writes «Schnittstelle: OK …» after 2 s"""
        log = os.path.join(self.rtemp, "parse.log")
        home = "/tmp/ci_home_parse"
        env = dict(os.environ, HOME=home)
        befehl = "rm -rf \"$HOME\"; mkdir -p \"$HOME\"; cd %s && exec timeout 180 %s --headless --path . -- --no-update --no-tour --port 9447" % (
            subprocess.list2cmdline([SIM]), subprocess.list2cmdline([self.godot]))
        with open(log, "wb") as f:
            argv = ci_lauf.spur_argv(spur, befehl, env) if spur else ["bash", "-c", befehl]
            p = subprocess.Popen(argv, cwd=SIM, env=None if spur else env, stdout=f, stderr=subprocess.STDOUT,
                                 stdin=subprocess.DEVNULL, start_new_session=True)
            for _ in range(170):
                t = open(log, "rb").read()
                if re.search(rb"Schnittstelle: OK|SCRIPT ERROR", t) or p.poll() is not None:
                    break
                time.sleep(1)
            if spur:
                ci_lauf.spur_aufraeumen(spur)
            else:
                subprocess.run(["pkill", "-f", "Godot_v4.3-stable_linux.x86_64 --headless --path . -- --no-update --no-tour --port 9447"])
                try:
                    os.killpg(p.pid, 15)                  # its «timeout» / bash too (same process group)
                except OSError:
                    pass
            try:
                p.wait(timeout=20)
            except subprocess.TimeoutExpired:
                pass
        t = open(log, "rb").read()
        out += [l for l in t.splitlines() if re.search(rb"Schnittstelle|SCRIPT ERROR|Parse Error|Failed to load script", l)][:40]
        if re.search(rb"SCRIPT ERROR|Parse Error|Failed to load script", t):
            out.append(b"::error title=parse::Skript-Fehler (siehe Protokoll)")
            return False
        if b"Schnittstelle: OK" not in t:
            out += t.splitlines()[-60:] + [b"::error title=parse::kein \xc2\xabSchnittstelle: OK\xc2\xbb"]
            return False
        out.append(b"Parse-Check OK")
        return True

    def test(self, spur, name):
        out = [b"::group::" + name.encode() + ((" [Spur %d]" % spur).encode() if spur else b"")]
        t0 = time.time()
        ok, tries, rc = False, 0, 0
        log = os.path.join(self.rtemp, name + ".log")
        if name == "parse":
            tries = 1
            ok = self.parse(spur, out)
        else:
            for versuch in (1, 2, 3):
                rest = JOB_S - (time.time() - self.t_job)
                if versuch > 1 and rest < 120:
                    out.append(("::warning title=%s::kein weiterer Versuch (nur noch %d s Zeit im Job)" % (name, rest)).encode())
                    break
                if rest < 60:
                    out.append(("::error title=%s::nicht gestartet – keine Zeit mehr im Job (Paket zu lang?)" % name).encode())
                    rc = 124
                    break
                lim = int(min(rest, 900))
                tries = versuch
                rc = self.godot_lauf(spur, [self.godot, "--headless"] + takt(name) + ["--path", ".", "-s", os.path.join(SIM, "..", "werkzeuge", name + ".gd"),
                                            "--", "--no-update", "--no-tour"], "/tmp/ci_home_" + name, log, lim)
                t = open(log, "rb").read()
                if rc == 0 and b"SCRIPT ERROR" not in t:
                    ok = True
                    break
                out.append(("::warning::%s: Versuch %d fehlgeschlagen (Exit-Code %d%s)" % (
                    name, versuch, rc, ", Zeit um nach %d s" % lim if rc == 124 else "")).encode())
                meld = [l for l in t.splitlines() if MELD.search(l)][:40]
                out += meld
                if versuch == 1 and meld:
                    out += [("::error title=%s::" % name).encode() + z[:300] for z in meld[:8]]
                out += t.splitlines()[-40:]
            if os.path.exists(log):
                out += open(log, "rb").read().splitlines()[-40:]
            if not spur:
                subprocess.run(["pkill", "-f", "werkzeuge/%s.gd" % name])   # nothing of this test may run into the next one
        out.append(b"::endgroup::")
        s = time.time() - t0
        if ok:
            erg = "✅ grün"
            if tries > 1:
                erg = "⚠️ grün im Versuch %d" % tries
                out.append(("::warning::%s: erst im Versuch %d grün" % (name, tries)).encode())
            out.append(("OK      %s  %s" % (mmss(s), name)).encode())
        else:
            erg = "❌ rot (%d Versuch(e), Exit-Code %d)" % (tries, rc)
            out.append(("::error::%s: %d Versuch(e) fehlgeschlagen (Exit-Code %d)" % (name, tries, rc)).encode())
            out.append(("FEHLER  %s  %s" % (mmss(s), name)).encode())
        with self.sperre:
            if not ok:
                self.rot += 1
            self.zeilen[name] = (s, erg)
            sys.stdout.buffer.write(b"\n".join(out) + b"\n")
            sys.stdout.flush()

    def spur(self, k, tests):
        for name in tests:
            self.test(k, name)
            if k:                                         # nothing of this test may run into the next one (its lane only)
                ci_lauf.spur_aufraeumen(k)


def main():
    tests = os.environ.get("TESTS", "").split()
    spuren = [s.split() for s in os.environ.get("SPUREN", "").split("|") if s.split()]
    if not spuren or sorted(sum(spuren, [])) != sorted(tests):
        spuren = [tests]                                  # no lanes (or they do not match TESTS): one after the other
    gh = bool(os.environ.get("GITHUB_ACTIONS"))
    godot = os.environ.get("GODOT_BIN") or "godot"
    rtemp = os.environ.get("RUNNER_TEMP") or tempfile.gettempdir()
    t_job = float(os.environ.get("T_JOB") or time.time())
    L = Lauf(godot, t_job, gh, rtemp)
    if len(spuren) > 1 and not ci_lauf.spuren_bereit(len(spuren)):
        print(("::warning title=Spuren::" if gh else "") + "Spuren nicht möglich (sudo / netns) - die Spuren laufen nacheinander", flush=True)
        spuren = [sum(spuren, [])]
    if len(spuren) > 1:
        print("%d Spuren gleichzeitig (je eigenes Netz und /tmp): %s" % (len(spuren), " | ".join(" ".join(s) for s in spuren)), flush=True)
        fs = [threading.Thread(target=L.spur, args=(k + 1, s), daemon=True) for k, s in enumerate(spuren)]
        for f in fs:
            f.start()
        for f in fs:
            f.join()
    else:
        L.spur(0, spuren[0])
    tab = "".join("| %s | %s | %s |\n" % (n, mmss(L.zeilen[n][0]), L.zeilen[n][1]) for n in tests if n in L.zeilen)
    zus = os.environ.get("GITHUB_STEP_SUMMARY")
    if zus:
        with open(zus, "a", encoding="utf-8") as f:
            f.write("### Simulator · Paket %s%s\n\n| Test | Dauer | Ergebnis |\n|---|---:|---|\n%s\n" % (
                os.environ.get("PAKET", ""), " (%d Spuren)" % len(spuren) if len(spuren) > 1 else "", tab))
    return 1 if L.rot else 0


if __name__ == "__main__":
    sys.exit(main())
