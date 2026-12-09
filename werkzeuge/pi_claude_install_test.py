#!/usr/bin/env python3
"""Test «⬇ Claude Code installieren» und die Suche nach `claude` (Teil 639zzzzzzzt_pi_claude).

Nie das echte Installationsskript, nie claude.ai: ein lokaler HTTP-Ersatz liefert ein nachgestelltes install.sh
(MW_TEST_PC_INSTALL_URL, nur 127.0.0.1). HOME ist ein eigener Temp-Ordner; `claude` wird nur dort gesucht
(MW_TEST_CLAUDE_HOME_ONLY: auch der Login-PATH zählt nur innerhalb von HOME – nie das claude des Testrechners).

  Rückfrage, Host / Alarm / andere Installation / kein Internet / root-Regel, Download (kein Skript, zu gross, HTTP-Fehler),
  Skript-Fehler (kein Internet, kein Platz, claude fehlt danach), Zeitlimit (Prozessgruppe beendet), Erfolg (Version, Pfad,
  claude-api zeigt genau darauf, als dieser Benutzer, ohne sudo, ohne Schlüssel in der Umgebung, Protokoll ohne Geheimnisse),
  Pfad aus der Ausgabe des Skripts, Suche in ~/.local/bin, ~/.claude/local, ~/.npm-global/bin und im Login-PATH
  (bash -lc), Aufträge und claude-api benutzen genau diesen Pfad.

  python3 werkzeuge/pi_claude_install_test.py [--datei X.py]
"""
import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import ki_test as K  # noqa: E402
import entwickler_kopie_test as X  # noqa: E402

FEHLER = K.FEHLER

# the stand-in of install.sh: what it does depends on the file $INST_MODE; it logs uid, argv, env names
FAKE_INSTALL = r'''#!/bin/bash
MODE="$(cat "$INST_MODE" 2>/dev/null)"
echo "{\"uid\": $(id -u), \"home\": \"$HOME\", \"keys\": \"$(env | grep -c -i -E '^[A-Z_]*(KEY|TOKEN)=')\", \"pid\": $$}" >> "$INST_LOG"
echo "Setting up Claude Code..."
mk() { mkdir -p "$(dirname "$1")"; printf '#!/bin/sh\nif [ "$1" = "--version" ]; then echo "2.1.300 (Claude Code)"; exit 0; fi\necho "$0 $*" >> "%s"\n' "$CLAUDE_RUNLOG" > "$1"; chmod 755 "$1"; }
case "$MODE" in
  ok) mk "$HOME/.local/bin/claude"; echo "✔ Claude Code successfully installed!"; echo "  Version: 2.1.300"; echo "  Location: ~/.local/bin/claude"; echo "token sk-ant-api03-GEHEIMGEHEIMGEHEIM";;
  alt) mk "$HOME/.claude/versions/bin/claude"; echo "  Location: ~/.claude/versions/bin/claude";;
  fail) echo "curl: (6) Could not resolve host: storage.googleapis.com" >&2; exit 1;;
  nospace) echo "write error: No space left on device" >&2; exit 1;;
  none) echo "done (but nothing)";;
  sleep) echo $$ > "$INST_PID"; sleep 120;;
esac
'''

TEIL = r'''
import http.server, json, os, sys, threading, time, signal, tempfile, shutil, subprocess
sys.path.insert(0, os.environ["KI_HIER"])
import ki_test as K
import pi_claude_install_test as T
src = open(sys.argv[1], encoding="utf-8").read()
i = src.rfind('\nif __name__ == "__main__":')
ns = {"__name__": "mw_pci", "__file__": os.path.abspath(sys.argv[1])}
exec(compile(src[:i], sys.argv[1], "exec"), ns)
ok = K.ok
C, PC = ns["CFG"], ns["PC"]
HOME = os.environ["HOME"]; TMP = os.environ["KI_TMP"]
MODE, ILOG, RUNLOG, PIDF = os.environ["INST_MODE"], os.environ["INST_LOG"], os.environ["CLAUDE_RUNLOG"], os.environ["INST_PID"]
SRV = {"body": T.FAKE_INSTALL.encode(), "code": 200, "n": 0}

class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        SRV["n"] += 1
        self.send_response(SRV["code"]); self.send_header("Content-Type", "text/plain"); self.end_headers()
        self.wfile.write(SRV["body"] if SRV["code"] == 200 else b"nope")
    def log_message(self, *a):
        pass
httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
threading.Thread(target=httpd.serve_forever, daemon=True).start()
os.environ["MW_TEST_PC_INSTALL_URL"] = "http://127.0.0.1:%d/install.sh" % httpd.server_address[1]
logs = []
_lg = ns["log_event"]
def lg(kind, text):
    logs.append(str(text)); return _lg(kind, text)
ns["log_event"] = lg
quiet = {"v": True}
ns["hp_quiet"] = lambda: quiet["v"]
C["lang"] = "de"; C["armed"] = False
os.environ["ANTHROPIC_API_KEY"] = "sk-ant-api03-UMGEBUNGGEHEIM-0123456789"      # must never reach the script
def mode(m):
    open(MODE, "w").write(m)
def ilog():
    return [json.loads(x) for x in open(ILOG)] if os.path.exists(ILOG) else []
def inst(m, **kw):
    mode(m); PC["inst"] = {"state": "", "step": "", "t0": 0.0}; PC.update(msg="", err="")
    return ns["pc_api"](dict({"action": "install", "confirm": True, "wait": True}, **kw), "de")
st = lambda: ns["pc_state"]("de")
P = ns["pc_paths"]()
# a fake sudo first in PATH: it must never be called
SB = os.path.join(TMP, "sudobin"); os.makedirs(SB, exist_ok=True)
open(os.path.join(SB, "sudo"), "w").write("#!/bin/sh\necho SUDO >> %s\nexit 1\n" % os.path.join(TMP, "sudo.log")); os.chmod(os.path.join(SB, "sudo"), 0o755)
os.environ["PATH"] = SB + ":/usr/bin:/bin"
root = os.geteuid() == 0

# ---- 1. not installed: the button, the question
s = st()
ok(not s["setup"]["claude"] and (s["can_install"] or root) and s["t"]["install"] == "⬇ Claude Code installieren", "nicht installiert: Knopf «⬇ Claude Code installieren»")
q = s["t"]["iconfirm"]
ok("https://claude.ai/install.sh" in q and "ohne sudo" in q and ns["pc_user"]() in q and "offizielle" in q, "Rückfrage nennt Skript, Benutzer, ohne sudo (%s)" % q[:120])
r = ns["pc_api"]({"action": "install"}, "de")
ok(not r["ok"] and "bestätigen" in r["error"] and SRV["n"] == 0, "ohne Bestätigung: nichts geladen")
if root:
    r = inst("ok")
    ok(not r["ok"] and "root" in r["error"] and SRV["n"] == 0 and not st()["can_install"], "MoveEye als root: kein Knopf, Hinweis")
    os.geteuid = lambda: 4242                                  # the rest as if MoveEye were not root (the test machine runs as root)
ns["HOST"]["on"] = True
r = inst("ok"); s = st()
ok(not r["ok"] and "Webspace" in r["error"] and not s["can_install"] and SRV["n"] == 0, "Webspace: nur Hinweis, kein Knopf (%s)" % r["error"][:80])
ns["HOST"]["on"] = False
quiet["v"] = False
r = inst("ok")
ok(not r["ok"] and "Alarm" in r["error"] and SRV["n"] == 0, "nie während eines Alarms")
quiet["v"] = True
ns["PDFT"]["busy"] = True
r = inst("ok")
ok(not r["ok"] and "andere Installation" in r["error"] and SRV["n"] == 0, "nicht neben einer anderen Installation (PDF)")
ns["PDFT"]["busy"] = False
ns["STATE"]["net"] = {"online": False}
r = inst("ok")
ok(not r["ok"] and "Kein Internet" in r["error"] and SRV["n"] == 0, "ohne Internet: nicht gestartet")
ns["STATE"]["net"] = {"online": True}

# ---- 2. the download
SRV["body"] = b"<html>Fehler</html>"
r = inst("ok"); s = st()
ok(r["ok"] and "kein Skript" in s["err"] and not ilog(), "Download ist kein Skript: nichts ausgeführt (%s)" % s["err"])
SRV["body"] = b"#!/bin/bash\n" + b"#" * (600 * 1024)
r = inst("ok"); s = st()
ok("zu gross" in s["err"] and not ilog(), "Download zu gross: nichts ausgeführt")
SRV["body"], SRV["code"] = T.FAKE_INSTALL.encode(), 404
r = inst("ok"); s = st()
ok("nicht geliefert" in s["err"] and not ilog(), "HTTP-Fehler: freundliche Meldung (%s)" % s["err"])
SRV["code"] = 200

# ---- 3. the script fails
r = inst("fail"); s = st()
ok("Kein Internet oder claude.ai" in s["err"] and len(ilog()) == 1, "Skript ohne Netz: freundliche Meldung (%s)" % s["err"])
r = inst("nospace"); s = st()
ok("freier Platz" in s["err"], "kein Platz: freundliche Meldung (%s)" % s["err"])
r = inst("none"); s = st()
ok("nicht gefunden" in s["err"] and not s["setup"]["claude"], "Skript lief, claude fehlt: gesagt (%s)" % s["err"])
ok(any("installation failed" in x and "exit" in x for x in logs), "Fehler im Protokoll (mit Ausgabe, gekürzt)")
ns["PC_INST_S"] = 3.0
t0 = time.time(); r = inst("sleep"); s = st()
pid = int(open(PIDF).read().strip()) if os.path.exists(PIDF) else 0
alive = False
try:
    os.kill(pid, 0); alive = True
except OSError:
    pass
ok("10 Minuten" in s["err"] and time.time() - t0 < 30 and pid and not alive, "Zeitlimit: abgebrochen, Skript beendet (%s)" % s["err"])
ns["PC_INST_S"] = 600.0

# ---- 4. set up claude-api before, then install: works, the shortcut uses exactly this claude
C.update(blinki_cloud_key="sk-ant-api03-SCHLUESSELGEHEIM-0123456789", blinki_cloud_fmt="anthropic", blinki_cloud_url="https://api.anthropic.com")
r = ns["pc_api"]({"action": "setup", "confirm": True}, "de")
ok(r["ok"] and ns["pc_short_ok"](), "Kurzbefehl vorher eingerichtet")
r = inst("ok"); s = st()
cl = os.path.join(HOME, ".local", "bin", "claude")
ok(r["ok"] and s["setup"]["claude"] and "Claude Code installiert (Version 2.1.300" in s["msg"] and "~/.local/bin/claude" in s["msg"]
   and "claude-api benutzt es" in s["msg"], "installiert: Version, Pfad, claude-api (%s)" % (s["msg"] or s["err"]))
ok("Claude Code: installiert (2.1.300" in " ".join(s["lines"]) and not s["can_install"], "Stand: installiert, kein Knopf mehr")
ok(ns["pc_api_target"]() == os.path.realpath(cl) and 'MW_CLAUDE="%s"' % cl in open(P["bin"]).read(), "claude-api zeigt genau auf ~/.local/bin/claude (%s)" % ns["pc_api_target"]())
L = ilog()[-1]
ok(L["uid"] == os.getuid() and L["home"] == HOME and L["keys"] == "0", "Skript als dieser Benutzer, HOME richtig, keine Schlüssel in der Umgebung (%s)" % L)
ok(not os.path.exists(os.path.join(TMP, "sudo.log")), "kein sudo")
ok(not [d for d in os.listdir(tempfile.gettempdir()) if d.startswith("mw-claude-install-")], "Temp-Ordner des Skripts aufgeräumt")
alltxt = json.dumps(logs) + json.dumps(s)
ok("GEHEIMGEHEIM" not in alltxt and "UMGEBUNGGEHEIM" not in alltxt and "SCHLUESSELGEHEIM" not in alltxt and any("installed with the official script" in x for x in logs),
   "Protokoll: Ergebnis, ohne Geheimnisse")
r = ns["pc_api"]({"action": "install", "confirm": True, "wait": True}, "de")
ok(not r["ok"] and "schon installiert" in r["error"], "zweites Mal: schon installiert")
env = dict(os.environ, PATH="/usr/bin:/bin", HOME=HOME); env.pop("ANTHROPIC_API_KEY", None)
pr = subprocess.run([P["bin"], "--hallo"], cwd=TMP, env=env, capture_output=True, text=True, timeout=30)
ok(pr.returncode == 0 and open(RUNLOG).read().strip().splitlines()[-1] == cl + " --hallo", "claude-api mit knappem PATH startet genau dieses claude")

# ---- 5. where MoveEye finds claude (service with a short PATH) - and tasks / claude-api use exactly that path
os.remove(cl)
def found(p, what):
    PC.pop("login", None); PC["inst_bin"] = ""
    c = ns["pc_claude"]()
    s = st()
    ok(c == p and s["setup"]["claude"] and ns["pc_api_target"]() == os.path.realpath(p), "%s: gefunden, claude-api zeigt darauf (%s)" % (what, c))
    why = ns["pa_check_start"]({})
    ok("nicht installiert" not in ns["tr"](why, "de"), "%s: Aufträge sehen claude (%s)" % (what, why[:60]))
    return c
for sub in ((".claude", "local"), (".npm-global", "bin")):
    p = os.path.join(HOME, *sub, "claude"); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w").write("#!/bin/sh\necho 2.1.300\n"); os.chmod(p, 0o755)
    found(p, "~/" + "/".join(sub) + "/claude")
    os.remove(p)
eb = os.path.join(HOME, "eigen", "bin"); os.makedirs(eb, exist_ok=True)
p = os.path.join(eb, "claude"); open(p, "w").write("#!/bin/sh\necho 2.1.300\n"); os.chmod(p, 0o755)
PC.pop("login", None)
ok(ns["pc_claude"]() == "", "nicht im PATH des Dienstes und nicht im Login-PATH: nicht gefunden")
open(os.path.join(HOME, ".profile"), "a").write('\nPATH="$HOME/eigen/bin:$PATH"\n')
found(p, "Login-PATH (bash -lc)")
import inspect
ok("args = [pc_claude()," in inspect.getsource(ns["pa_run_claude"]) and ns["pc_claude"]() == p, "Auftrag startet genau dieses claude (pc_claude): %s" % p)
os.remove(p)
# the path the installer names in its output (not a standard place)
PC.pop("login", None)
r = inst("alt"); s = st()
alt = os.path.join(HOME, ".claude", "versions", "bin", "claude")
ok(s["setup"]["claude"] and ns["pc_claude"]() == alt and "~/.claude/versions/bin/claude" in s["msg"], "Pfad aus der Ausgabe des Skripts (%s)" % (s["msg"] or s["err"]))
ok(ns["pi_claude_selftest"](), "Selbsttest des Teils")
httpd.shutdown()
print("RESULT " + json.dumps(K.FEHLER))
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                               key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1])
    print("Claude Code installieren · " + os.path.basename(datei), flush=True)
    if not shutil.which("git") or not shutil.which("bash"):
        print("git / bash fehlt"); return 1
    tmp = tempfile.mkdtemp(prefix="mw_pci_")
    try:
        env = dict(X.env_a(tmp, "i"), MW_TEST_CLAUDE_HOME_ONLY="1", PYTHONPATH=HIER, INST_MODE=os.path.join(tmp, "mode"),
                   INST_LOG=os.path.join(tmp, "inst.log"), CLAUDE_RUNLOG=os.path.join(tmp, "run.log"), INST_PID=os.path.join(tmp, "pid"),
                   NO_PROXY="127.0.0.1,localhost", no_proxy="127.0.0.1,localhost",
                   TMPDIR=os.path.join(tmp, "tmpdir"))       # eigener Temp-Ordner: «aufgeräumt» sieht nur die Ordner dieses Laufs
        os.makedirs(env["TMPDIR"], exist_ok=True)              # (im gemeinsamen /tmp sah er die eines anderen Tests, der gleichzeitig lief)
        for k in ("MW_TEST_CLAUDE_PATH", "http_proxy", "HTTP_PROXY"):
            env.pop(k, None)
        p = subprocess.run([sys.executable, "-c", TEIL, datei], capture_output=True, text=True, env=env, cwd=tmp, timeout=600)
        print("\n".join(x for x in p.stdout.splitlines() if x.startswith("  ")), flush=True)
        m = re.search(r"^RESULT (.*)$", p.stdout, re.M)
        if not m:
            FEHLER.append("abgebrochen"); print((p.stdout or "")[-2000:], (p.stderr or "")[-4000:])
        else:
            FEHLER.extend(json.loads(m.group(1)))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("Claude Code installieren: " + ("OK" if not FEHLER else "%d FEHLER" % len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
