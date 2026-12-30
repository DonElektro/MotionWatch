#!/usr/bin/env python3
"""Test «🔄 Pi-System aktualisieren» (Teil 639zzzzzzzzzzu): Betriebssystem-Pakete des Pi (apt) prüfen und installieren.

Nie das echte apt / sudo: MoveEye ruft im Test das Hilfsskript aus MW_TEST_SYSUPD_HELPER (ein nachgestelltes Python-Skript) und sudo
aus MW_TEST_SYSUPD_PATH (nachgestellt, verlangt «-n»); das Protokoll liegt unter MW_TEST_SYSUPD_LOG, «Neustart nötig» unter
MW_TEST_SYSUPD_REBOOT. Das falsche Hilfsskript verhält sich nach einer Modus-Datei: ok, aktuell, netz, lock, kaputt, neustart.

  A) im eigenen Prozess: nicht eingerichtet -> Meldung mit dem einen Befehl, sudo will Passwort -> Meldung, prüfen (Anzahl, Grösse,
     nur über «sudo -n … check»), Bedingungen hart (Schutz an / Countdown, Alarm, Aufnahme, Akku ≤ 30 % / unbekannt; am Strom ok),
     installieren (Zeilen live, nie zwei gleichzeitig, auch nicht prüfen daneben), «Neustart nötig» + Knopf (power_action), Fehler
     (kein Netz, apt belegt, apt-Fehler), ein laufendes Update nach einem Neustart von MoveEye wird erkannt, wöchentliche Meldung
     (aus / nicht fällig / Alarm / nur bei Updates, Thema «Gerät»), --allow-apt (Hilfsskript 0755, sudoers 0440 mit genau zwei Befehlen).
  B) über HTTP (+ --browser): Rechte (Familie / Gast / Kind / App-Schlüssel 403), prüfen -> installieren -> Neustart-Hinweis,
     Karte unter Einstellungen › System & Updates (Handy 390 px + PC).

  python3 werkzeuge/pi_systemupdate_test.py [--datei X.py] [--browser] [--bilder ORDNER]
"""
import argparse
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import ki_test as K  # noqa: E402

FEHLER = K.FEHLER
ok = K.ok
APPKEY = "me_sutest_0123456789abcdef"

FAKE_HELPER = r'''#!PY
import os, sys, time
d = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(d, "calls.log"), "a") as f:
    f.write(" ".join(sys.argv[1:]) + "\n")
try:
    mode = open(os.path.join(d, "mode")).read().strip()
except OSError:
    mode = "ok"
args = sys.argv[1:]
if len(args) != 1 or args[0] not in ("check", "upgrade"):
    sys.stderr.write("usage: moveeye-apt check|upgrade\n"); sys.exit(2)
if mode == "netz":
    sys.stderr.write("E: Failed to fetch http://deb.debian.org/x  Temporary failure resolving 'deb.debian.org'\n"); sys.exit(100)
if mode == "lock":
    sys.stderr.write("E: Could not get lock /var/lib/dpkg/lock-frontend. It is held by process 1234 (apt)\n"); sys.exit(100)
if args[0] == "check":
    print("Hit:1 http://deb.debian.org/debian bookworm InRelease")
    print("MOVEEYE-LIST")
    print("Listing...")
    if mode != "aktuell":
        for p in ("libc6/stable 2.36-9+deb12u9 arm64 [upgradable from: 2.36-9+deb12u8]",
                  "openssl/stable 3.0.15-1 arm64 [upgradable from: 3.0.14-1]",
                  "raspi-firmware/stable 1:1.20241126 all [upgradable from: 1:1.20241008]"):
            print(p)
    print("MOVEEYE-SIZE")
    if mode != "aktuell":
        print("Need to get 45.6 MB of archives.")
    sys.exit(0)
log = os.environ["MW_TEST_SYSUPD_LOG"]
with open(log, "w") as f:
    f.write("MOVEEYE-START %d\n" % time.time())
for i in range(6):
    with open(log, "a") as f:
        f.write("Unpacking paket-%d (1.%d) over (1.0) ...\n" % (i, i))
    time.sleep(0.4)
rc = 100 if mode == "kaputt" else 0
with open(log, "a") as f:
    if rc:
        f.write("E: Sub-process /usr/bin/dpkg returned an error code (1)\n")
    else:
        f.write("Setting up libc6 (2.36-9+deb12u9) ...\n")
    f.write("MOVEEYE-END %d %d\n" % (rc, 0 if rc == 0 else 3))
if mode == "neustart" and rc == 0:
    open(os.environ["MW_TEST_SYSUPD_REBOOT"], "w").write("*** System restart required ***\n")
sys.exit(rc)
'''
FAKE_SUDO = r'''#!PY
import os, sys
d = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(d, "sudo.log"), "a") as f:
    f.write(" ".join(sys.argv[1:]) + "\n")
if sys.argv[1:2] != ["-n"]:
    sys.stderr.write("sudo ohne -n im Test\n"); sys.exit(1)
if os.path.exists(os.path.join(d, "sudo_pw")):
    sys.stderr.write("sudo: a password is required\n"); sys.exit(1)
os.execv(sys.argv[2], sys.argv[2:])
'''


def make_bin(d):
    """the fake sudo + helper; returns (bin folder, helper path, log, reboot file)"""
    os.makedirs(d, exist_ok=True)
    for name, src in (("sudo", FAKE_SUDO), ("moveeye-apt", FAKE_HELPER)):
        p = os.path.join(d, name)
        with open(p, "w") as f:
            f.write(src.replace("#!PY", "#!" + sys.executable, 1))
        os.chmod(p, 0o755)
    return d, os.path.join(d, "moveeye-apt"), os.path.join(d, "moveeye-apt.log"), os.path.join(d, "reboot-required")


def env_su(b, helper, log, reboot):
    return {"MW_TEST_SYSUPD_PATH": b, "MW_TEST_SYSUPD_HELPER": helper, "MW_TEST_SYSUPD_LOG": log, "MW_TEST_SYSUPD_REBOOT": reboot}


TEIL_A = r'''
import json, os, subprocess, sys, time
sys.path.insert(0, os.environ["KI_HIER"])
import ki_test as K
src = open(sys.argv[1], encoding="utf-8").read()
i = src.rfind('\nif __name__ == "__main__":')
ns = {"__name__": "mw_su_a", "__file__": os.path.abspath(sys.argv[1])}
exec(compile(src[:i], sys.argv[1], "exec"), ns)
ok = K.ok
C, SU, ST, LED = ns["CFG"], ns["SU"], ns["STATE"], ns["LED"]
B = os.environ["MW_TEST_SYSUPD_PATH"]; H = os.environ["MW_TEST_SYSUPD_HELPER"]
LOG = os.environ["MW_TEST_SYSUPD_LOG"]; RB = os.environ["MW_TEST_SYSUPD_REBOOT"]
C.update(lang="de", armed=False)
ST["battery"] = {}; ST["recording"] = False; LED["alarm"] = False
ns["_su_root"] = lambda: False
logs = []
_lg = ns["log_event"]
def lg(kind, text):
    logs.append(str(text)); return _lg(kind, text)
ns["log_event"] = lg
def rd(n):
    try:
        return open(os.path.join(B, n)).read().splitlines()
    except OSError:
        return []
def reset(m="ok"):
    for n in ("calls.log", "sudo.log", "sudo_pw"):
        try:
            os.remove(os.path.join(B, n))
        except OSError:
            pass
    for p in (LOG, RB):
        try:
            os.remove(p)
        except OSError:
            pass
    open(os.path.join(B, "mode"), "w").write(m)
    SU.update(busy="", msg="", err="", fmt={}, shown=False)
def wait_idle(s=30):
    t0 = time.time()
    while SU["busy"] and time.time() - t0 < s:
        time.sleep(0.05)
st = lambda: ns["su_state"]("de")
reset()
# ---- 1. not set up: clear message with the one command
os.environ["MW_TEST_SYSUPD_HELPER"] = os.path.join(B, "fehlt")
s = st()
ok(not s["ready"] and not s["can_check"] and not s["can_install"] and "Noch nicht eingerichtet" in s["why_check"]
   and s["setup_cmd"].startswith("sudo ") and s["setup_cmd"].endswith(" --allow-apt") and os.path.basename(sys.argv[1]) in s["setup_cmd"],
   "nicht eingerichtet: Knöpfe grau, ein Befehl (%s)" % s["setup_cmd"])
started, why, _f = ns["su_check"](wait=True)
ok(not started and not rd("calls.log"), "nicht eingerichtet: kein Aufruf")
os.environ["MW_TEST_SYSUPD_HELPER"] = H
# ---- 2. sudo wants a password -> message
open(os.path.join(B, "sudo_pw"), "w").close()
ns["su_check"](wait=True)
s = st()
ok("einmal einrichten" in s["err"] and not rd("calls.log") and rd("sudo.log")[0].startswith("-n "), "sudo will Passwort: Meldung «einmal einrichten» (%s)" % s["err"])
os.remove(os.path.join(B, "sudo_pw"))
# ---- 3. check: number + size, only «sudo -n <helper> check»
reset()
s = st()
ok(s["ready"] and s["can_check"] and not s["can_install"] and "Zuerst prüfen" in s["why"], "eingerichtet: Prüfen geht, Installieren erst nach dem Prüfen")
started, why, _f = ns["su_check"](wait=True)
s = st()
ok(started and s["n"] == 3 and s["size"] == "45.6 MB" and any("3 Updates verfügbar · Download 45.6 MB" in x for x in s["lines"]) and s["can_install"],
   "Prüfen: 3 Updates, 45.6 MB (%s)" % s["lines"])
ok(rd("sudo.log") == ["-n %s check" % H] and rd("calls.log") == ["check"], "nur «sudo -n …/moveeye-apt check» (%s)" % rd("sudo.log"))
ok(any("3 updates available (45.6 MB)" in x for x in logs), "Protokoll: Anzahl + Grösse")
# ---- 4. the conditions (owner: «Nur wenn Schutz aus», «Kein Alarm, keine Aufnahme», «Akku über 30 % oder am Strom»)
def blocked(word):
    s = st()
    r = ns["su_install"](wait=True)
    return (not s["can_install"]) and word in s["why"] and not r[0] and "upgrade" not in rd("calls.log"), s["why"]
C["armed"] = True
b, w = blocked("Schutz ist an"); ok(b, "Schutz an: grau mit Grund (%s)" % w)
C["armed"] = False; LED["alarm"] = True
b, w = blocked("Alarm"); ok(b, "Alarm: grau mit Grund (%s)" % w)
LED["alarm"] = False; ST["recording"] = True
b, w = blocked("Aufnahme"); ok(b, "Aufnahme: grau mit Grund (%s)" % w)
ST["recording"] = False
ST["battery"] = {"on": True, "src": "ups", "pct": 30, "on_battery": True}
b, w = blocked("Akku bei 30 %"); ok(b, "Akku 30 %% auf Akku: grau (%s)" % w)
ST["battery"] = {"on": True, "src": "estimate", "pct": None}
b, w = blocked("Akkustand unbekannt"); ok(b, "Akkustand unbekannt: grau (%s)" % w)
ST["battery"] = {"on": True, "src": "ups", "pct": 12, "on_battery": False}
ok(st()["can_install"], "Akku 12 % aber am Strom: geht")
ST["battery"] = {"on": True, "src": "ups", "pct": 31, "on_battery": True}
ok(st()["can_install"], "Akku 31 % auf Akku: geht")
ST["battery"] = {}
ok(st()["can_install"] and not st()["why"], "ohne Akku-Überwachung (Netzteil): geht")
# ---- 5. install: live lines, never two at the same time, restart hint
reset("neustart"); ns["su_check"](wait=True); open(os.path.join(B, "calls.log"), "w").close()
started, why, _f = ns["su_install"]()
ok(started, "Installieren gestartet")
time.sleep(0.15)
s2 = ns["su_install"](); s3 = ns["su_check"]()
s = st()
ok(not s2[0] and not s3[0] and "läuft schon" in ns["_su_t"](s2[1], "de") and s["busy"] == "upgrade" and not s["can_check"] and not s["can_install"],
   "nie zwei gleichzeitig (auch nicht Prüfen daneben)")
t0 = time.time(); seen = []
while SU["busy"] and time.time() - t0 < 30:
    seen.append(len(st()["log"])); time.sleep(0.2)
ok(len(set(seen)) >= 2 and max(seen) >= 2, "Zeilen kommen live (%s)" % sorted(set(seen)))
s = st()
ok(not s["busy"] and s["msg"] == "Updates installiert." and s["reboot"] and s["n"] == 0 and any("Setting up libc6" in x for x in s["log"])
   and not any(x.startswith("MOVEEYE-") for x in s["log"]), "fertig: «Updates installiert.», Neustart nötig, Zeilen ohne Marken (%s)" % s["msg"])
ok(rd("calls.log") == ["upgrade"] and rd("sudo.log")[-1] == "-n %s upgrade" % H, "nur «sudo -n …/moveeye-apt upgrade»")
ok(any("installing 3 updates" in x for x in logs) and any("updates installed, restart needed" in x for x in logs), "Protokoll: Start + Ende + Neustart nötig")
ok(s["t"]["reboot"] == "↻ Pi neu starten" and "Neustart nötig" in s["t"]["reboot_text"], "Knopf «Pi neu starten»")
calls = []
ns["power_action"] = lambda a, delay=3.0, source="": (calls.append((a, source)), (True, ""))[1]
r = ns["su_api"]({"action": "reboot"}, "de")
ok(r["ok"] and calls == [("reboot", "Pi system update")], "Neustart über die bestehende power_action (%s)" % calls)
ok("Nichts zu installieren" in st()["why"], "nach dem Installieren: nichts mehr zu installieren")
# ---- 6. errors
reset("kaputt"); ns["su_check"](wait=True); ns["su_install"](wait=True)
s = st(); ok("apt meldet einen Fehler" in s["err"] and any("E: Sub-process" in x for x in s["log"]) and not s["reboot"], "apt-Fehler: Meldung + Zeilen (%s)" % s["err"])
reset("netz"); ns["su_check"](wait=True)
ok("kein Internet" in st()["err"], "kein Netz: Meldung (%s)" % st()["err"])
reset("lock"); ns["su_check"](wait=True)
ok("beschäftigt" in st()["err"], "apt belegt: Meldung (%s)" % st()["err"])
# ---- 7. an upgrade still running after MoveEye restarted (log without the last line, fresh)
reset(); ns["su_check"](wait=True)
open(LOG, "w").write("MOVEEYE-START 1\nUnpacking x ...\n")
s = st(); r = ns["su_install"](wait=True)
ok(s["busy"] == "upgrade" and not s["can_install"] and not s["can_check"] and not r[0], "laufendes Update nach Neustart erkannt: gesperrt")
os.utime(LOG, (time.time() - 3600, time.time() - 3600))
ok(not st()["busy"] and st()["can_install"], "altes Protokoll ohne Schluss (1 h): nicht mehr gesperrt")
# ---- 8. weekly message
class N:
    sent = []
    def info(self, text, link="", title="", jpg=None, fname="", topic=""):
        N.sent.append((text, topic)); return True
class W:
    notifier = N()
ns["WATCH_REF"]["w"] = W()
reset(); json.dump({}, open(os.path.join(ns["DATA_DIR"], "pi_systemupdate.json"), "w"))
C["sysupd_weekly"] = False
ok(ns["su_auto_tick"]() == "off" and not rd("calls.log"), "wöchentlich: abgeschaltet -> nichts")
C["sysupd_weekly"] = True; LED["alarm"] = True; C["armed"] = True
ok(ns["su_auto_tick"]() == "waiting" and not rd("calls.log"), "wöchentlich: wartet während eines Alarms")
LED["alarm"] = False
r = ns["su_auto_tick"]()
ok(r == "pushed" and rd("calls.log") == ["check"] and N.sent and "3 Updates verfügbar (45.6 MB)" in N.sent[-1][0] and N.sent[-1][1] == "geraet",
   "wöchentlich: zählt (auch mit Schutz an), Meldung «3 Updates verfügbar» im Thema Gerät (%s)" % (N.sent[-1:],))
ok(ns["su_auto_tick"]() == "not due" and len(N.sent) == 1, "wöchentlich: erst in 7 Tagen wieder")
ok(ns["su_auto_tick"](time.time() + 8 * 86400) == "pushed" and len(N.sent) == 2, "wöchentlich: nach 7 Tagen wieder")
reset("aktuell"); m = json.load(open(os.path.join(ns["DATA_DIR"], "pi_systemupdate.json"))); m["t"] = 0; m["try_t"] = 0
json.dump(m, open(os.path.join(ns["DATA_DIR"], "pi_systemupdate.json"), "w"))
ok(ns["su_auto_tick"]() == "none" and len(N.sent) == 2, "wöchentlich: keine Updates -> keine Meldung")
reset("netz"); m = json.load(open(os.path.join(ns["DATA_DIR"], "pi_systemupdate.json"))); m["t"] = 0; m["try_t"] = 0
json.dump(m, open(os.path.join(ns["DATA_DIR"], "pi_systemupdate.json"), "w"))
ok("internet" in ns["su_auto_tick"]() and ns["su_auto_tick"]() == "not due" and ns["su_auto_tick"](time.time() + 7 * 3600) != "not due",
   "wöchentlich: ohne Netz nach 6 h nochmals")
C["armed"] = False
# ---- 9. --allow-apt: helper 0755, sudoers 0440 with exactly two commands
pre = os.path.join(os.environ["KI_TMP"], "root"); os.environ["MW_TEST_SYSUPD_PREFIX"] = pre; os.environ["SUDO_USER"] = "elektro"
rc = ns["su_allow_apt"]()
h = pre + "/usr/local/sbin/moveeye-apt"; r_ = pre + "/etc/sudoers.d/moveeye-apt"
rule = open(r_).read()
ok(rc == 0 and oct(os.stat(h).st_mode & 0o777) == "0o755" and oct(os.stat(r_).st_mode & 0o777) == "0o440", "--allow-apt: Hilfsskript 0755, Regel 0440")
ok("elektro ALL=(root) NOPASSWD: /usr/local/sbin/moveeye-apt check, /usr/local/sbin/moveeye-apt upgrade\n" in rule and rule.count("NOPASSWD") == 1,
   "sudoers: genau zwei Befehle für den Benutzer (%s)" % rule.splitlines()[-1])
sc = open(h).read()
ok("apt-get -y" in sc and "--force-confold upgrade" in sc and "DEBIAN_FRONTEND=noninteractive" in sc and "systemd-run --scope" in sc and "apt list --upgradable" in sc
   and not os.path.exists(pre + "/etc/sudoers.d/.moveeye-apt.tmp"), "Hilfsskript: noninteractive, force-confold, eigener Bereich, keine halbe Datei")
r = subprocess.run(["sh", "-n", h], capture_output=True, text=True)
ok(r.returncode == 0, "Hilfsskript: sh -n ohne Fehler %s" % r.stderr[:200])
r = subprocess.run(["sh", h, "rm", "-rf"], capture_output=True, text=True)
ok(r.returncode == 2 and "usage" in r.stderr, "Hilfsskript: andere Argumente -> abgelehnt")
os.environ["SUDO_USER"] = "root;rm"
ok(ns["su_allow_apt"]() == 1, "seltsamer Benutzername: abgelehnt")
del os.environ["MW_TEST_SYSUPD_PREFIX"]
print("RESULT " + json.dumps(K.FEHLER))
'''


def teil_a(datei, tmp):
    print("A) im eigenen Prozess: einrichten, prüfen, Bedingungen, installieren, Neustart, Fehler, wöchentlich, --allow-apt", flush=True)
    b, h, log, rb = make_bin(os.path.join(tmp, "abin"))
    env = dict(K.env_for(tmp, os.path.join(tmp, "ahome")), KI_HIER=HIER, KI_TMP=tmp, **env_su(b, h, log, rb))
    p = subprocess.run([sys.executable, "-c", TEIL_A, datei], capture_output=True, text=True, env=env, cwd=tmp, timeout=600)
    print("\n".join(x for x in p.stdout.splitlines() if x.startswith("  ")), flush=True)
    m = re.search(r"^RESULT (.*)$", p.stdout, re.M)
    if not m:
        FEHLER.append("Teil A abgebrochen"); print((p.stdout or "")[-2000:], (p.stderr or "")[-4000:]); return
    FEHLER.extend(json.loads(m.group(1)))


def to_jpg(png, jpg):
    try:
        from PIL import Image
        Image.open(png).convert("RGB").save(jpg, "JPEG", quality=85)
        os.remove(png)
        return jpg
    except Exception:
        return png


def teil_b(datei, tmp, browser, bilder):
    print("B) über HTTP" + (" + Browser 390 px / PC" if browser else ""), flush=True)
    b, h, log, rb = make_bin(os.path.join(tmp, "bbin"))
    with open(os.path.join(b, "mode"), "w") as f:
        f.write("neustart")
    keep = dict(os.environ)
    os.environ.update(env_su(b, h, log, rb))                  # K.start_mw passes os.environ on
    cfg = {"armed": False,
           "users": [{"name": "gast", "hash": K.pwhash("gast-pw-123"), "role": "view"}, {"name": "kind", "hash": K.pwhash("kind-pw-123"), "role": "kid"},
                     {"name": "familie", "hash": K.pwhash("familie-pw-123"), "role": "family"}],
           "app_keys": [{"id": "abc123", "name": "test", "h": hashlib.sha256(("mw-appkey|" + APPKEY).encode()).hexdigest(), "scope": ""}]}
    try:
        p, base, op = K.start_mw(datei, tmp, "bcfg", cfg, model=False)
    finally:
        os.environ.clear(); os.environ.update(keep)
    try:
        api = lambda path, d=None, u="admin", pw=K.PW: K.http_api(op, base, path, d, u, pw)
        c, r = api("/api/sysupdate?lang=de")
        ok(c == 200 and r.get("ok") and r["ready"] and r["can_check"] and not r["can_install"], "GET /api/sysupdate: eingerichtet, Prüfen geht (%s)" % r.get("why"))
        c1, _r = api("/api/sysupdate", {"action": "install"}, "familie", "familie-pw-123")
        c2, _r = api("/api/sysupdate?lang=de", None, "familie", "familie-pw-123")
        c3, _r = api("/api/sysupdate", {"action": "check"}, "gast", "gast-pw-123")
        c4, _r = api("/api/sysupdate?lang=de", None, "kind", "kind-pw-123")
        import urllib.request as ur
        rq = ur.Request(base + "/api/sysupdate", data=b'{"action": "check"}', headers={"X-MoveEye-Key": APPKEY, "Content-Type": "application/json"})
        try:
            c5 = op.open(rq, timeout=20).status
        except ur.HTTPError as e:
            c5 = e.code
        c6, _r = api("/api/set", {"key": "sysupd_weekly", "value": False}, "familie", "familie-pw-123")
        calls = open(os.path.join(b, "calls.log")).read() if os.path.exists(os.path.join(b, "calls.log")) else ""
        ok(c1 == 403 and c2 == 403 and c3 == 403 and c4 == 403 and c5 == 403 and c6 in (401, 403) and not calls,
           "Familie / Gast / Kind / App-Schlüssel: gesperrt, kein Aufruf (%d %d %d %d %d %d)" % (c1, c2, c3, c4, c5, c6))
        c, r = api("/api/sysupdate", {"action": "install", "lang": "de"})
        ok(c == 400 and "Zuerst prüfen" in r.get("error", ""), "Installieren vor dem Prüfen: 400 mit Grund")
        c, r = api("/api/sysupdate", {"action": "check", "lang": "de"})
        t0 = time.time()
        while time.time() - t0 < 30 and (r.get("busy") or r.get("n") is None):
            time.sleep(0.3); c, r = api("/api/sysupdate?lang=de")
        ok(r.get("n") == 3 and r["can_install"], "Prüfen über HTTP: 3 Updates, Installieren frei (%s)" % r.get("lines"))
        c, r = api("/api/sysupdate", {"action": "install", "lang": "de"})
        c2, r2 = api("/api/sysupdate", {"action": "install", "lang": "de"})
        ok(c == 200 and r.get("busy") == "upgrade" and c2 == 400 and "läuft schon" in r2.get("error", ""), "Installieren über HTTP, zweiter Start abgelehnt")
        t0 = time.time()
        while time.time() - t0 < 30 and r.get("busy"):
            time.sleep(0.3); c, r = api("/api/sysupdate?lang=de")
        ok(not r.get("busy") and r.get("reboot") and r.get("msg") == "Updates installiert." and r.get("log"), "fertig über HTTP: Neustart nötig, Zeilen da")
        if browser:
            from playwright.sync_api import sync_playwright
            os.makedirs(bilder, exist_ok=True)
            with sync_playwright() as pw:
                br = pw.chromium.launch(args=["--no-proxy-server"])
                for name, vp, mob in (("handy", {"width": 390, "height": 844}, True), ("pc", {"width": 1280, "height": 900}, False)):
                    ctx = br.new_context(viewport=vp, device_scale_factor=2 if mob else 1, is_mobile=mob, has_touch=mob, color_scheme="dark",
                                         http_credentials={"username": "admin", "password": K.PW}, locale="de-CH")
                    ctx.route(re.compile(r"^https?://(?!127\.0\.0\.1).*"), lambda r: r.abort())
                    ctx.add_init_script(LK_AUF)
                    pg = ctx.new_page(); errs = []
                    pg.on("pageerror", lambda e: errs.append(str(e)))
                    pg.on("dialog", lambda d: d.dismiss())
                    pg.add_init_script("try{localStorage.setItem('mw-tours-seen','[\"live\",\"settings\",\"protect\",\"more\"]')}catch(e){}")
                    pg.goto(base + "/settings", wait_until="domcontentloaded")
                    K.weg(pg)
                    pg.wait_for_function("() => typeof window.suPanel === 'function'", timeout=30000)
                    pg.wait_for_function("() => !!document.querySelector('#settings #supanel')", timeout=30000)
                    pg.wait_for_selector('.mi[data-ms="sec:Pi system update"]', state="attached", timeout=30000)
                    row = pg.locator('.mi[data-ms="sec:Pi system update"]').first
                    found = row.count() > 0
                    rowtxt = row.inner_text() if found else ""
                    if found:
                        row.scroll_into_view_if_needed(); row.click(); pg.wait_for_timeout(500)
                    pg.evaluate("() => { let e = document.getElementById('supanel'); while (e) { if (e.tagName === 'DETAILS') e.open = true; e = e.parentElement; } }")
                    pg.wait_for_function("() => { const b = document.getElementById('supanel'); return b && b.offsetParent !== null; }", timeout=15000)
                    pg.wait_for_function("() => /Zuletzt geprüft/.test((document.querySelector('#supanel .su-lines') || {}).textContent || '')", timeout=30000)
                    txt = pg.inner_text("#supanel")
                    ok("Pi-System aktualisieren" in rowtxt and "Prüfen" in txt and "Jetzt installieren" in txt and "nicht MoveEye selbst" in txt
                       and "Neustart nötig" in txt and "Pi neu starten" in txt,
                       "%s: Zeile «Pi-System aktualisieren» unter System & Updates, Karte mit Knöpfen + Neustart-Hinweis (%s)" % (name, txt[:160].replace("\n", " | ")))
                    ok("Wöchentlich melden «Updates verfügbar»" in pg.inner_text("body"), "%s: Schalter «Wöchentlich melden»" % name)
                    pg.locator("#supanel").scroll_into_view_if_needed()
                    png = os.path.join(bilder, "pi_systemupdate_%s.png" % name)
                    pg.screenshot(path=png)
                    to_jpg(png, png[:-4] + ".jpg")
                    w = pg.evaluate("() => document.documentElement.scrollWidth")
                    ok(w <= vp["width"], "%s: keine waagrechte Bildlaufleiste (%d)" % (name, w))
                    ok(not errs, "%s: keine JS-Fehler %s" % (name, errs[:2]))
                    ctx.close()
                br.close()
    finally:
        p.terminate()
        try:
            p.wait(20)
        except subprocess.TimeoutExpired:
            p.kill()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--browser", action="store_true")
    ap.add_argument("--nur", default="a,b")
    ap.add_argument("--bilder", default=os.path.join(tempfile.gettempdir(), "pi_systemupdate_bilder"))
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                               key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1])
    print("Pi-System aktualisieren · " + os.path.basename(datei), flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_su_")
    try:
        if "a" in a.nur:
            teil_a(datei, tmp)
        if "b" in a.nur:
            teil_b(datei, tmp, a.browser, a.bilder)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("Pi-System aktualisieren: " + ("OK" if not FEHLER else "%d FEHLER" % len(FEHLER)))
    return 1 if FEHLER else 0


# 639wl (4.96.0): the groups of rows in Einstellungen are folds (closed at first) - this test needs the rows visible
LK_AUF = ("addEventListener('DOMContentLoaded', () => { const f = () => { document.querySelectorAll('#ms-list details.lkm:not([open])').forEach(d => { d.open = true; });"
          " document.querySelectorAll('#ms-list .ms-aus[aria-expanded=false]').forEach(h => h.click()); };"   # 639zzzg: the drawer «Ausgeschaltet» of each group
          " f(); new MutationObserver(f).observe(document.body, {childList: true, subtree: true}); })")


if __name__ == "__main__":
    sys.exit(main())
