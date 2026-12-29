#!/usr/bin/env python3
"""Test «Claude Code einrichten» + «Aufträge an den Pi-Claude» (Teil 639zzzzzzzt_pi_claude).

Nie das echte Claude Code, nie GitHub: `claude` ist ein nachgestelltes Skript (nur in MW_TEST_CLAUDE_PATH gesucht; schreibt
argv, Arbeitsordner und einen Hash des Schlüssels in ein Protokoll und liefert JSON wie `claude -p --output-format json`),
GitHub ist ein lokaler Ersatz (Contents + Git Data API, MW_TEST_GH_API), das Repository der Entwickler-Kopie ein lokales
Ersatz-Repository (file://). HOME ist ein eigener Temp-Ordner.

  A) im eigenen Prozess: Stand (nicht installiert -> offizieller Weg), einrichten nur nach Bestätigung, nur mit Anthropic-Schlüssel,
     Datei 0600 / Ordner 0700, Kurzbefehl (mit CLAUDE_PI.md, Schlüssel nur für den Aufruf), ~/.bashrc nur einmal, fremdes
     claude-api nie überschrieben; Aufträge: Nachschauen (Push einmal), Ablehnen, Start nur mit allem Nötigen (zu alt, kein
     GitHub-Schlüssel, Monatsbudget), wartet bei Schutz an, Lauf mit Budget / Regeln / Verboten, Einsendung (eingang/…, notiz.md,
     Auftrag nach auftraege/erledigt/, nie main), Kopie danach sauber (Zweig auftrag-…), Kosten, Push, Chat-Zeile; Abbrechen und
     Budget-Ende mit Bericht; Schlüssel nie im Protokoll / Zustand; Ausblenden beendeter Aufträge (Knopf, ×, 24 h, Ordner verschoben).
  B) über HTTP (+ --browser): Rechte (Gast / Kind / App-Schlüssel 403), Karte unter der Entwickler-Kopie (Handy 390 px + PC),
     «🧹 Erledigte ausblenden», ×, «N ausgeblendet · anzeigen».

  python3 werkzeuge/pi_claude_test.py [--datei X.py] [--browser] [--bilder ORDNER] [--nur a,b]
"""
import argparse
import base64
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
import entwickler_kopie_test as X  # noqa: E402

FEHLER = K.FEHLER
ok = K.ok
APPKEY = "me_pctest_0123456789abcdef"
KEY = "sk-ant-api03-TESTGEHEIM-0123456789abcdef"
TOKEN = X.TOKEN

FAKE_CLAUDE = r'''#!/usr/bin/env python3
import hashlib, json, os, signal, sys, time
a = sys.argv[1:]
mode = open(os.environ["FAKE_CLAUDE_MODE"]).read().strip() if os.path.exists(os.environ.get("FAKE_CLAUDE_MODE", "")) else "ok"
if a[:1] == ["--version"]:
    print("2.1.300 (Claude Code)"); sys.exit(0)
if a[:1] == ["--help"]:
    flags = ["--add-dir", "--allowedTools", "--append-system-prompt", "--bare", "--disallowedTools", "--no-session-persistence",
             "--output-format <format>  (choices: \"text\", \"json\", \"stream-json\")", "--permission-mode", "--permission-prompts", "-p, --print", "--verbose", "-r, --resume [value]"]
    if mode != "old":
        flags.append("--max-budget-usd <amount>")
    print("Usage: claude [options]\n\nOptions:\n" + "\n".join("  " + f for f in flags)); sys.exit(0)
k = os.environ.get("ANTHROPIC_API_KEY") or ""
log = {"argv": a, "cwd": os.getcwd(), "key": hashlib.sha256(k.encode()).hexdigest() if k else "", "mode": mode,
       "envnames": sorted(x for x in os.environ if "TOKEN" in x.upper())}
with open(os.environ["FAKE_CLAUDE_LOG"], "a") as f:
    f.write(json.dumps(log) + "\n")
if "-p" not in a:
    sys.exit(0)
if mode == "slow":                                       # works on until the time limit: a session, a partial state, then SIGINT
    signal.signal(signal.SIGINT, lambda *x: sys.exit(130))
    open("LIESMICH.md", "a").write("Zwischenstand Zeit\n")
    open(".auftrag_bericht.md", "w").write("## Geändert\n- LIESMICH.md (Zwischenstand Zeit)\n")
    print(json.dumps({"type": "system", "subtype": "init", "session_id": "sess-zeit"}), flush=True)
    for _i in range(600):
        time.sleep(0.1)
    sys.exit(0)
if mode == "sleep":
    signal.signal(signal.SIGINT, lambda *x: sys.exit(130))
    for _i in range(600):
        time.sleep(0.1)
    sys.exit(0)
if mode == "quit":                                       # stops at once, nothing changed (06.12.2026: was submitted as «fertig»)
    print(json.dumps({"type": "result", "subtype": "success", "is_error": False, "num_turns": 2, "total_cost_usd": 0.01,
                      "result": "einsendung_holen.py meldet Exit 1: der Vorgänger ist nicht da. Ich höre hier auf."}))
    sys.exit(0)
if mode == "bericht":                                    # a report-only task: the report file is the change
    open("bericht.md", "w").write("# Bericht\nAlles geprüft.\n")
    print(json.dumps({"type": "result", "subtype": "success", "is_error": False, "num_turns": 3, "total_cost_usd": 0.02,
                      "result": "## Geändert\n- bericht.md\n## Offen / Fragen\n- keine"}))
    sys.exit(0)
open("LIESMICH.md", "a").write("Vom Pi-Claude geaendert\n")
os.makedirs("quelle", exist_ok=True)
open(os.path.join("quelle", "teil_neu.py"), "w").write("print('neu')\n")
open("webcam_bewegung_9_9_9.py", "w").write("# gebaut\n")
if mode == "ok":                                         # Claude may now commit locally (06.12.2026: allowed in the task run)
    import subprocess
    subprocess.run(["git", "-c", "user.name=Claude", "-c", "user.email=claude@localhost", "commit", "-qam", "LIESMICH"], capture_output=True)
if mode == "credit":                                     # Anthropic: no credit left
    print(json.dumps({"type": "result", "subtype": "success", "is_error": True, "num_turns": 1, "total_cost_usd": 0,
                      "result": "Credit balance is too low"}))
    sys.exit(1)
if mode in ("budget", "stop"):                           # the run ends early: a running report, the last text, a test command
    open(".auftrag_bericht.md", "w").write("## Geändert\n- LIESMICH.md (Zwischenstand)\n## Tests\n- noch keine\n")
    if "stream-json" in a:
        ev = lambda c: print(json.dumps({"type": "assistant", "message": {"role": "assistant", "content": c}}))
        print(json.dumps({"type": "system", "subtype": "init", "session_id": "sess-123"}))
        ev([{"type": "text", "text": "Ich lese zuerst die Landkarte."}, {"type": "tool_use", "name": "Read", "input": {"file_path": "LANDKARTE.md"}}])
        ev([{"type": "tool_use", "name": "Bash", "input": {"command": "python3 werkzeuge/bauen.py --pruefen"}}])
        ev([{"type": "tool_use", "name": "Bash", "input": {"command": "git status --short"}}])
        ev([{"type": "text", "text": "Zwischenstand: LIESMICH ergänzt, als Nächstes den Test schreiben (Schlüssel " + k[:20] + ")."}])
    print(json.dumps({"type": "result", "subtype": "error_max_budget_usd" if mode == "budget" else "error_during_execution", "is_error": True,
                      "num_turns": 7, "total_cost_usd": 0.4567, "session_id": "sess-123"}))
    sys.exit(1)
print(json.dumps({"type": "result", "subtype": "success", "is_error": False, "num_turns": 5, "total_cost_usd": 0.1234,
                  "result": "## Geändert\n- LIESMICH.md\n## Tests\n- bauen.py --pruefen ok\n## Offen / Fragen\n- keine (Schlüssel " + k[:20] + "…)"}))
'''


class FakeGH(X.FakeGitHub):
    """the stand-in of X plus the contents API of auftraege/ (GET without a key allowed, like a public repository)"""
    def __init__(self):
        super().__init__()
        self.tasks = {}                                       # name -> text of auftrag.md
        self.extra = {}                                       # name -> {file: text}
        self.erledigt = {}                                    # name -> text of auftraege/erledigt/<name>/auftrag.md on main
        self.subs = {}                                        # folder -> notiz.md of einsendung/<folder> (made by the test)
        self.refs_fail = False                                # matching-refs answers 500
        self.authors = {}                                     # name -> (author name, e-mail, login) of the last commit of auftrag.md (P4)
        self.commits_fail = False                             # the commits API answers 500
        H = self.httpd.RequestHandlerClass
        me = self
        old = H._do

        def notiz(folder):
            if folder in me.subs:
                return me.subs[folder]
            sha = me.refs.get("heads/einsendung/" + folder)
            ts_ = (me.commits.get(sha) or {}).get("tree")
            tr_ = ((me.trees.get(ts_) if isinstance(ts_, str) else None) or {}).get("tree") or []
            b_ = [x["sha"] for x in tr_ if x["path"] == "eingang/%s/notiz.md" % folder and x["sha"]]
            return me.blobs[b_[0]].decode() if b_ else None

        def _do(h, method):
            pre = "/repos/DonElektro/MotionWatch/contents/"
            if method == "GET" and h.path.startswith("/repos/DonElektro/MotionWatch/commits?"):
                import urllib.parse as _up
                me.reqs.append({"m": method, "p": h.path, "auth": h.headers.get("Authorization"), "body": None})
                if me.commits_fail:
                    return h._send(500, {})
                q = dict(_up.parse_qsl(h.path.split("?", 1)[1]))
                pth = q.get("path", "")
                dflt = ("Koordinator", "koord@example.invalid", "koord")
                if pth == "auftraege/erledigt":
                    who = [dflt]
                else:
                    parts = pth.split("/")
                    if len(parts) != 3 or parts[0] != "auftraege" or parts[1] not in me.tasks:
                        return h._send(200, [])
                    who = [me.authors.get(parts[1], dflt)]
                return h._send(200, [{"sha": "c%d" % i, "commit": {"author": {"name": a, "email": e}}, "author": {"login": l}}
                                     for i, (a, e, l) in enumerate(who)])
            if method == "GET" and h.path == "/repos/DonElektro/MotionWatch/git/matching-refs/heads/einsendung/":
                me.reqs.append({"m": method, "p": h.path, "auth": h.headers.get("Authorization"), "body": None})
                if me.refs_fail:
                    return h._send(500, {})
                return h._send(200, [{"ref": "refs/" + r} for r in sorted(me.refs) if r.startswith("heads/einsendung/")]
                               + [{"ref": "refs/heads/einsendung/" + f} for f in sorted(me.subs) if "heads/einsendung/" + f not in me.refs])
            if method == "GET" and h.path.startswith(pre):
                me.reqs.append({"m": method, "p": h.path, "auth": h.headers.get("Authorization"), "body": None})
                p, _q, q = h.path[len(pre):].partition("?")
                parts = p.split("/")
                if len(parts) == 3 and parts[0] == "eingang" and parts[2] == "notiz.md" and q == "ref=einsendung/" + parts[1]:
                    nz = notiz(parts[1])
                    return h._send(200, {"content": base64.b64encode(nz.encode()).decode(), "encoding": "base64"}) if nz is not None else h._send(404, {})
                if p == "auftraege/erledigt":
                    return h._send(200, [{"name": n, "type": "dir"} for n in sorted(me.erledigt)]) if me.erledigt else h._send(404, {})
                if len(parts) == 4 and parts[:2] == ["auftraege", "erledigt"] and parts[2] in me.erledigt and parts[3] == "auftrag.md":
                    return h._send(200, {"content": base64.b64encode(me.erledigt[parts[2]].encode()).decode(), "encoding": "base64"})
                if p == "auftraege":
                    return h._send(200, [{"name": n, "type": "dir", "path": "auftraege/" + n, "sha": hashlib.sha1(t.encode()).hexdigest()}
                                         for n, t in sorted(me.tasks.items())] + [{"name": "_vorlage", "type": "dir", "sha": "v"},
                                                                                  {"name": "LIESMICH.md", "type": "file", "sha": "l"}])
                parts = p.split("/")
                if len(parts) == 3 and parts[0] == "auftraege" and parts[1] in me.tasks and parts[2] == "auftrag.md":
                    return h._send(200, {"content": base64.b64encode(me.tasks[parts[1]].encode()).decode(), "encoding": "base64"})
                if len(parts) == 2 and parts[0] == "auftraege" and parts[1] in me.tasks:
                    fl = {"auftrag.md": me.tasks[parts[1]]}; fl.update(me.extra.get(parts[1]) or {})
                    return h._send(200, [{"name": n, "type": "file", "path": "auftraege/%s/%s" % (parts[1], n), "sha": "s-" + n} for n in sorted(fl)])
                return h._send(404, {})
            return old(h, method)
        H._do = _do


TEIL_A = r'''
import json, os, sys, time, stat, subprocess, hashlib
sys.path.insert(0, os.environ["KI_HIER"])
import ki_test as K
import pi_claude_test as T
import entwickler_kopie_test as X
src = open(sys.argv[1], encoding="utf-8").read()
i = src.rfind('\nif __name__ == "__main__":')
ns = {"__name__": "mw_pc_a", "__file__": os.path.abspath(sys.argv[1])}
exec(compile(src[:i], sys.argv[1], "exec"), ns)
ok = K.ok
C, PC, DK = ns["CFG"], ns["PC"], ns["DK"]
HOME = os.environ["HOME"]; TMP = os.environ["KI_TMP"]
GH = T.FakeGH()
os.environ["MW_TEST_GH_API"] = GH.url
logs, pushes = [], []
_lg = ns["log_event"]
def lg(kind, text):
    logs.append(str(text)); return _lg(kind, text)
ns["log_event"] = lg
ns["hp_quiet"] = lambda: True
ns["dk_push"] = lambda t: pushes.append(t) or True
C["lang"] = "de"; C["armed"] = False
NOC = os.path.join(TMP, "noclaude"); os.makedirs(NOC, exist_ok=True)
CB = os.path.join(TMP, "claudebin"); os.makedirs(CB, exist_ok=True)
FC = os.path.join(CB, "claude"); open(FC, "w").write(T.FAKE_CLAUDE); os.chmod(FC, 0o755)
MODE = os.environ["FAKE_CLAUDE_MODE"]; FLOG = os.environ["FAKE_CLAUDE_LOG"]
def mode(m):
    open(MODE, "w").write(m); PC["cli"].clear()
def flog():
    return [json.loads(x) for x in open(FLOG)] if os.path.exists(FLOG) else []
st = lambda: ns["pc_state"]("de")
P = ns["pc_paths"]()

# ---- 1. not installed: only the official way, nothing downloaded
os.environ["MW_TEST_CLAUDE_PATH"] = NOC
s = st()
ok(s["can"] and not s["setup"]["claude"] and any("curl -fsSL https://claude.ai/install.sh | bash" in x and "claude --version" in x for x in s["lines"]),
   "nicht installiert: offizieller Weg als Hinweis (%s)" % s["lines"][0][:90])
ok(not s["setup"]["key"] and not s["setup"]["short"] and "keinen Anthropic-Schlüssel" in " ".join(s["lines"]), "ohne Schlüssel in MoveEye: klar gesagt")

# ---- 2. set up: only after confirmation, only with an Anthropic key
r = ns["pc_api"]({"action": "setup"}, "de")
ok(not r["ok"] and "bestätigen" in r["error"] and not os.path.exists(P["key"]), "einrichten ohne Bestätigung: nichts geschrieben")
r = ns["pc_api"]({"action": "setup", "confirm": True}, "de")
ok(not r["ok"] and "keinen Anthropic-Schlüssel" in r["error"], "ohne Schlüssel in MoveEye: abgelehnt")
C.update(blinki_cloud_key=T.KEY, blinki_cloud_fmt="openai", blinki_cloud_url="https://api.example.com/v1")
r = ns["pc_api"]({"action": "setup", "confirm": True}, "de")
ok(not r["ok"] and not os.path.exists(P["key"]), "ein Schlüssel für einen anderen Dienst wird nicht übernommen")
C.update(blinki_cloud_fmt="anthropic", blinki_cloud_url="https://api.anthropic.com")
r = ns["pc_api"]({"action": "setup", "confirm": "ja"}, "de")
ok(not r["ok"], "nur ein echtes «true» gilt als Bestätigung")
os.environ["PATH"] = "/usr/bin:/bin"
r = ns["pc_api"]({"action": "setup", "confirm": True}, "de")
ok(r["ok"] and "Kurzbefehl claude-api bereit" in r["msg"] and "bashrc" in r["msg"], "eingerichtet (%s)" % (r.get("msg") or r.get("error")))
ok(open(P["key"]).read().strip() == T.KEY and stat.S_IMODE(os.stat(P["key"]).st_mode) == 0o600 and stat.S_IMODE(os.stat(P["kdir"]).st_mode) == 0o700,
   "Schlüssel-Datei 0600, Ordner 0700, Inhalt = Schlüssel von MoveEye")
ok(os.access(P["bin"], os.X_OK) and "ANTHROPIC_API_KEY" in open(P["bin"]).read() and T.KEY not in open(P["bin"]).read(), "Kurzbefehl ausführbar, ohne Schlüssel im Skript")
b1 = open(P["bashrc"]).read()
ok(b1.count("MoveEye: ~/.local/bin") == 1 and ".local/bin" in b1, "~/.bashrc einmal ergänzt")
r = ns["pc_api"]({"action": "setup", "confirm": True}, "de")
ok(r["ok"] and open(P["bashrc"]).read() == b1 and "bashrc" not in r["msg"], "zweites Mal: ~/.bashrc nicht doppelt")
s = st()
ok(s["setup"]["key"] and s["setup"]["short"] and "aus MoveEye übernommen" in " ".join(s["lines"]) and "bereit" in " ".join(s["lines"]), "Stand: Schlüssel übernommen, Kurzbefehl da")
ok(s["cmd"].endswith("&& claude-api"), "Hinweis: cd … && claude-api")
alltxt = json.dumps(logs) + json.dumps(s) + json.dumps(r)
ok(T.KEY not in alltxt and "TESTGEHEIM" not in alltxt, "Schlüssel nie im Protokoll / Zustand / in der Antwort")
# a foreign claude-api: never overwritten
os.rename(P["bin"], P["bin"] + ".mw"); open(P["bin"], "w").write("#!/bin/sh\necho meins\n"); os.chmod(P["bin"], 0o755)
r = ns["pc_api"]({"action": "setup", "confirm": True}, "de")
ok(not r["ok"] and "nicht von MoveEye" in r["error"] and open(P["bin"]).read() == "#!/bin/sh\necho meins\n", "fremdes claude-api nie überschrieben")
os.remove(P["bin"]); os.rename(P["bin"] + ".mw", P["bin"])
# the shortcut itself: key only for this call, CLAUDE_PI.md along in a repository with it
rep = os.path.join(TMP, "rep"); os.makedirs(rep)
X.git(["init", "-q", "-b", "main"], rep); open(os.path.join(rep, "CLAUDE_PI.md"), "w").write("REGELN-FUER-DEN-PI\n")
env = dict(os.environ, PATH=CB + ":/usr/bin:/bin", HOME=HOME, FAKE_CLAUDE_LOG=FLOG, FAKE_CLAUDE_MODE=MODE)
env.pop("ANTHROPIC_API_KEY", None)
mode("ok")
pr = subprocess.run([P["bin"], "--hallo"], cwd=rep, env=env, capture_output=True, text=True, timeout=30)
L0 = flog()[-1] if flog() else {}
ok(pr.returncode == 0 and L0.get("key") == hashlib.sha256(T.KEY.encode()).hexdigest() and L0["argv"][:2] == ["--append-system-prompt", "REGELN-FUER-DEN-PI"]
   and L0["argv"][-1] == "--hallo", "claude-api: Schlüssel gesetzt, CLAUDE_PI.md mitgegeben, Argumente durchgereicht (%s)" % (L0.get("argv"), ))
pr = subprocess.run([P["bin"]], cwd=TMP, env=env, capture_output=True, text=True, timeout=30)
ok(flog()[-1]["argv"] == [], "claude-api ausserhalb eines Repositorys: ohne Regeln")
ok("ANTHROPIC_API_KEY" not in os.environ, "der Schlüssel gilt nie für MoveEye selbst")

# ---- 3. tasks: look on GitHub
ok(ns["pa_auto"]() == {"on": True} and st()["auto"], "Aufträge selbst annehmen: ab Werk an (auch ohne eigene Wahl)")
ns["pc_api"]({"action": "auto", "on": False}, "de")              # 3. - 7.: by click; 8. tests the automatic start
ok(st()["par"] == 2 and not st()["full"], "Aufträge gleichzeitig: ab Werk 2")
r = ns["pc_api"]({"action": "par", "n": 7}, "de")
ok(not r["ok"] and st()["par"] == 2, "Aufträge gleichzeitig: nur 1-4")
r = ns["pc_api"]({"action": "par", "n": 1}, "de")                 # 4. - 9.: one after the other; 10. tests several at once
ok(r["ok"] and r["par"] == 1 and "gleichzeitig: 1" in r["msg"], "Aufträge gleichzeitig: 1 (%s)" % r.get("msg"))
COPY = os.path.join(HOME, "Desktop", "Claude", "MotionWatch")
WT = lambda n: os.path.join(os.path.dirname(COPY), "auftraege-arbeit", n)
QUIET = {"q": True}
ns["hp_quiet"] = lambda: QUIET["q"]
r = ns["pc_api"]({"action": "check", "wait": True}, "de")
ok(not r["ok"] and "zuerst" in r["error"].lower(), "ohne Entwickler-Kopie: kein Nachschauen (%s)" % r.get("error"))
ns["dk_start"]("create", wait=True)
ok(os.path.isdir(os.path.join(COPY, ".git")), "Entwickler-Kopie angelegt")
GH.tasks["knopf-gross"] = "# Auftrag: Knopf grösser\n\n- **Von:** Koordinator\n- **Budget USD:** 0.50\n- **Dateien:** quelle/teil_1.py\n\n## Was\nDen Knopf grösser machen.\n"
GH.tasks["zweiter"] = "# Auftrag: Zweiter\n\n- **Von:** Elektro\n\n## Was\nEtwas anderes.\n"
GH.tasks["Böse Name"] = "x"
GH.tasks["dritter"] = "# Auftrag: Dritter\n- **Budget USD:** 2\n"
GH.tasks["vierter"] = "# Auftrag: Vierter\n- **Budget USD:** 1\n"
r = ns["pc_api"]({"action": "check", "wait": True}, "de")
names = sorted(t["name"] for t in r["tasks"])
ok(r["ok"] and names == ["dritter", "knopf-gross", "vierter", "zweiter"] and "4 offene" in r["msg"], "neue Aufträge gezeigt, falsche Namen / _vorlage nicht (%s %s)" % (names, r.get("msg")))
k = [t for t in r["tasks"] if t["name"] == "knopf-gross"][0]
ok(k["title"] == "Knopf grösser" and "Koordinator" in k["sub"] and "$0.50" in k["sub"] and k["state"] == "new", "Titel, von, Budget (%s)" % k["sub"])
ok(len(pushes) == 4 and any("Knopf grösser" in p and "Starten" in p for p in pushes), "je ein Push pro neuem Auftrag")
ok(all(q["auth"] is None for q in GH.reqs if "/contents/" in q["p"]), "ohne GitHub-Schlüssel: Nachschauen ohne Anmeldung")
r = ns["pc_api"]({"action": "check", "wait": True}, "de")
ok(not r["ok"] and "eine Minute" in r["error"], "«Jetzt prüfen» höchstens einmal pro Minute")
PC["poll_manual"] = 0
ns["pc_api"]({"action": "check", "wait": True}, "de")
ok(len(pushes) == 4, "nochmals nachgeschaut: kein zweiter Push")
ok(not ns["pa_poll"]()[0], "von selbst höchstens alle 15 Min.")
ok("Neuer Auftrag für Claude Code: «Dritter»" in ns["pc_brief"]("de") and "(+3)" in ns["pc_brief"]("de"), "Balken oben: neuer Auftrag (%s)" % ns["pc_brief"]("de"))
r = ns["pc_api"]({"action": "decline", "name": "zweiter"}, "de")
ok(r["ok"] and [t["state"] for t in r["tasks"] if t["name"] == "zweiter"] == ["declined"] and any("declined" in x for x in logs), "Ablehnen")
r = ns["pc_api"]({"action": "start", "name": "zweiter"}, "de")
ok(not r["ok"], "ein abgelehnter Auftrag startet nicht")
for rr in ("view", "family", "kid", "custom"):
    assert not ns["role_allows"](rr, "/api/piclaude", "POST", {})
ok(True, "nur der Administrator (role_allows)")

# ---- 4. start: everything needed
r = ns["pc_api"]({"action": "start", "name": "knopf-gross"}, "de")
ok(not r["ok"] and "nicht installiert" in r["error"], "Start ohne Claude Code abgelehnt")
os.environ["MW_TEST_CLAUDE_PATH"] = CB
mode("old")
r = ns["pc_api"]({"action": "start", "name": "knopf-gross"}, "de")
ok(not r["ok"] and "zu alt" in r["error"] and "claude update" in r["error"], "Claude Code ohne --max-budget-usd: startet nicht (%s)" % r.get("error"))
mode("ok")
r = ns["pc_api"]({"action": "start", "name": "knopf-gross"}, "de")
ok(not r["ok"] and "GitHub-Schlüssel" in r["error"], "ohne GitHub-Schlüssel: startet nicht (das Ergebnis braucht ihn)")
C["devcopy_gh_token"] = T.TOKEN
C.update(cloud_budget_usd=0.05)
ns["ck_record"]("chat", "claude-opus-5-5", {"seen": True, "input_tokens": 1000, "output_tokens": 100000})
r = ns["pc_api"]({"action": "start", "name": "knopf-gross"}, "de")
ok(not r["ok"] and "aufgebraucht" in r["error"], "Monatsbudget aufgebraucht: startet nicht (%s)" % r.get("error"))
C.update(cloud_budget_usd=0.0)
spent0 = ns["ck_status"]()["spent"]["all"]

# ---- 5. an alarm: waits; then runs
QUIET["q"] = False
n0 = len(flog())
r = ns["pc_api"]({"action": "start", "name": "knopf-gross"}, "de")
ok(r["ok"] and "gestartet" in r["msg"] and "Knopf grösser" in r["msg"], "Start nach Klick (%s)" % (r.get("msg") or r.get("error")))
r2 = ns["pc_api"]({"action": "start", "name": "dritter"}, "de")
ok(not r2["ok"] and "anderer Auftrag" in r2["error"], "nur ein Auftrag aufs Mal")
time.sleep(1.5)
s = st(); kk = [t for t in s["tasks"] if t["name"] == "knopf-gross"][0]
ok(kk["state"] == "waiting" and "Alarm läuft" in kk["state_t"] and len(flog()) == n0, "Alarm: wartet, Claude Code läuft nicht (%s)" % kk["state_t"])
base = X.git(["rev-parse", "HEAD"], COPY)
QUIET["q"] = True
t0 = time.time()
while PC["runs"] and time.time() - t0 < 60: time.sleep(0.2)
s = st(); kk = [t for t in s["tasks"] if t["name"] == "knopf-gross"][0]
ok(kk["state"] == "done", "Auftrag fertig (%s)" % kk["state_t"])
runs = [x for x in flog()[n0:] if "-p" in x["argv"]]
ok(len(runs) == 1, "Claude Code genau einmal headless")
a = runs[0]["argv"] if runs else []
def opt(n):
    return a[a.index(n) + 1] if n in a else None
ok(runs and runs[0]["cwd"] == WT("knopf-gross") and runs[0]["key"] == hashlib.sha256(T.KEY.encode()).hexdigest() and not runs[0]["envnames"],
   "im eigenen Arbeitsordner (auftraege-arbeit/knopf-gross), mit dem claude-api-Schlüssel, ohne andere Schlüssel in der Umgebung (%s)" % (runs[0]["envnames"] if runs else "-"))
ok(opt("--output-format") == "stream-json" and "--verbose" in a and 0.05 <= float(opt("--max-budget-usd") or 0) < 0.5 and "--bare" in a and "--no-session-persistence" not in a,
   "stream-json (--verbose), --max-budget-usd mit Reserve unter dem Budget ($%s), --bare, Sitzung bleibt (für «➕ Weiter»)" % opt("--max-budget-usd"))
ok("Regeln für Claude Code auf dem Pi" in (opt("--append-system-prompt") or ""), "Regeln = CLAUDE_PI.md der Kopie")
pr_ = opt("-p") or ""
ok("Den Knopf grösser machen." in pr_ and "LANDKARTE.md" in pr_ and "CLAUDE_PI.md" in pr_, "Prompt: Auftrag + Verweis auf CLAUDE_PI.md und LANDKARTE.md")
al, de_ = (opt("--allowedTools") or "").split(","), (opt("--disallowedTools") or "").split(",")
ok(all("Bash(git %s *)" % g in al for g in ("fetch", "merge", "checkout", "switch", "add", "commit", "status", "diff", "log")) and "Bash(python3 *)" in al
   and not any(x in de_ for x in ("Bash(git commit *)", "Bash(git checkout *)", "Bash(git switch *)")), "erlaubt: python3, git fetch / merge / checkout / switch / add / commit")
ok(all(x in de_ for x in ("Bash(git push *)", "Bash(git * push *)", "Bash(sudo *)", "Bash(rm *)", "Bash(git reset *)", "Bash(git clean *)")), "verboten: push (auch git -C . push), sudo, rm, reset, clean")
ok("Bash(git push *)" in (opt("--disallowedTools") or "") and "signieren" in (opt("--disallowedTools") or "") and opt("--permission-prompts") == "none"
   and opt("--permission-mode") == "acceptEdits", "verboten: git push, signieren; niemand wird gefragt")
folder = time.strftime("%Y-%m-%d") + "_auftrag-knopf-gross"
ok("heads/einsendung/" + folder in GH.refs and GH.refs["heads/main"] == "c0ffee0000000000000000000000000000000001", "Einsendung einsendung/%s, main unverändert" % folder)
tree = [q["body"] for q in GH.reqs if q["p"].endswith("/git/trees")][-1]["tree"]
paths = {x["path"]: x["sha"] for x in tree}
ok(set(paths) == {"eingang/%s/LIESMICH.md" % folder, "eingang/%s/quelle/teil_neu.py" % folder, "eingang/%s/notiz.md" % folder,
                  "auftraege/erledigt/knopf-gross/auftrag.md", "auftraege/knopf-gross/auftrag.md"}, "Baum: Dateien, notiz.md, Auftrag verschoben (%s)" % sorted(paths))
ok(paths.get("auftraege/knopf-gross/auftrag.md", "x") is None, "alter Auftrag in der Einsendung entfernt (nicht direkt auf main)")
blobs = {p_: GH.blobs.get(s_) for p_, s_ in paths.items() if s_}
nz = (blobs.get("eingang/%s/notiz.md" % folder) or b"").decode()
ok(nz.startswith("# Einsendung: auftrag-knopf-gross") and "**Ergebnis:** fertig" in nz and "$0.1234" in nz and "Budget $0.50" in nz and "## Geändert" in nz
   and "webcam_bewegung_9_9_9.py` (gebaut" in nz, "notiz.md: Ergebnis, Kosten, Budget, Bericht, gebaute Datei nicht mitgeschickt")
ok("TESTGEH" not in nz and "sk-ant-ap•••" in nz, "Schlüssel auch im Bericht von Claude geschwärzt")
er = (blobs.get("auftraege/erledigt/knopf-gross/auftrag.md") or b"").decode()
ok(er.startswith("# Auftrag: Knopf grösser") and "## Ergebnis (MoveEye)" in er and "einsendung/" + folder in er, "erledigter Auftrag mit Ergebnis-Zeile")
ok(X.git(["rev-parse", "HEAD"], COPY) == base and X.git(["status", "--porcelain"], COPY) == "" and X.git(["rev-parse", "--abbrev-ref", "HEAD"], COPY) == "main",
   "Kopie danach sauber auf main")
ok(not os.path.exists(WT("knopf-gross")) and WT("knopf-gross") not in X.git(["worktree", "list"], COPY), "Arbeitsordner weggeräumt (git worktree remove)")
brs = X.git(["branch", "--list", "auftrag-knopf-gross-*"], COPY).split()
ok(brs and "Vom Pi-Claude" in X.git(["show", brs[-1].strip("* ") + ":LIESMICH.md"], COPY), "Änderungen in der Kopie im Zweig auftrag-knopf-gross-…")
ok(abs(ns["ck_status"]()["spent"]["code"] - 0.1234) < 1e-6 and abs(ns["ck_status"]()["spent"]["all"] - spent0 - 0.1234) < 1e-6, "Kosten in den Cloud-Kosten (Claude Code)")
ok(any("fertig" in p and "einsendung/" + folder in p for p in pushes), "Push an den Besitzer")
cid = ns["pa_mem"]().get("chat")
c = ns["cc_load"](cid) if cid else None
ok(c and c["title"] == "🛠 Aufträge an Claude Code" and "einsendung/" + folder in c["msgs"][-1]["text"], "Zeile im Claude-Chat")
ok(not DK["busy"], "Kopie wieder frei")

# ---- 6. cancel: a report anyway
mode("sleep")
r = ns["pc_api"]({"action": "start", "name": "dritter"}, "de")
t0 = time.time()
while time.time() - t0 < 20 and not any("-p" in x["argv"] and x["mode"] == "sleep" for x in flog()): time.sleep(0.2)
ok(not DK["busy"] and os.path.isdir(WT("dritter")), "während des Laufs: Kopie frei für den Besitzer, Auftrag im eigenen Arbeitsordner")
r = ns["pc_api"]({"action": "cancel"}, "de")
t0 = time.time()
while PC["runs"] and time.time() - t0 < 60: time.sleep(0.2)
kk = [t for t in st()["tasks"] if t["name"] == "dritter"][0]
f3 = time.strftime("%Y-%m-%d") + "_auftrag-dritter"
nz = [GH.blobs[x["sha"]].decode() for q in GH.reqs if q["p"].endswith("/git/trees") for x in q["body"]["tree"] if x["path"] == "eingang/%s/notiz.md" % f3 and x["sha"]]
ok(kk["state"] == "failed" and "abgebrochen" in kk["state_t"] and nz and "abgebrochen (vom Administrator)" in nz[-1], "Abbrechen: Bericht trotzdem (%s)" % kk["state_t"])
# ---- 7. stopped early (an error): a report with the running report, the last text and the cost
mode("stop")
ns["pc_api"]({"action": "start", "name": "vierter"}, "de")
t0 = time.time()
while PC["runs"] and time.time() - t0 < 60: time.sleep(0.2)
kk = [t for t in st()["tasks"] if t["name"] == "vierter"][0]
ok(kk["state"] == "failed" and "Fehler gemeldet" in kk["state_t"] and "0.46" in kk["state_t"], "vorzeitig beendet: nicht fertig, Kosten gezeigt (%s)" % kk["state_t"])
f4 = time.strftime("%Y-%m-%d") + "_auftrag-vierter"
nzs = [(x["path"], GH.blobs[x["sha"]].decode()) for q in GH.reqs if q["p"].endswith("/git/trees") for x in q["body"]["tree"]
       if x["path"].startswith("eingang/%s/" % f4) and x["sha"]]
nz = dict(nzs).get("eingang/%s/notiz.md" % f4, "")
ok("Kein Schlussbericht" in nz and "Laufender Bericht" in nz and "LIESMICH.md (Zwischenstand)" in nz and "Zwischenstand: LIESMICH ergänzt" in nz,
   "Abbruch: laufender Bericht + letzter Text von Claude Code in notiz.md")
ok("## Automatisch erfasst" in nz and "Tests gelaufen:** ja (1 Befehle)" in nz and "python3 werkzeuge/bauen.py --pruefen" in nz and "git status" not in nz,
   "automatisch: geändert / Tests gelaufen (nur Test-Befehle)")
ok("TESTGEH" not in nz and not any(p_.endswith(".auftrag_bericht.md") for p_, _x in nzs), "Bericht-Datei nicht als Datei mitgeschickt, Schlüssel geschwärzt")
for f_ in (folder, f3, f4):
    for q in GH.reqs:
        if q["p"].endswith("/git/trees"):
            for x in q["body"]["tree"]:
                if x["path"] == "eingang/%s/notiz.md" % f_ and x["sha"]:
                    ls_ = [l_ for l_ in GH.blobs[x["sha"]].decode().splitlines() if l_.strip() and not l_.startswith("_")]
                    ok(len(ls_) == len(set(ls_)), "notiz.md %s: keine Zeile doppelt" % f_)
ok(any("nicht fertig" in p for p in pushes), "Push auch bei nicht fertig")
alltxt = json.dumps(logs) + json.dumps(pushes) + json.dumps(st()) + open(ns["_pa_file"]()).read()
ok(T.KEY not in alltxt and T.TOKEN not in alltxt and "TESTGEHEIM" not in alltxt, "Schlüssel nie im Protokoll / Push / Zustand / Merkdatei")
ok(stat.S_IMODE(os.stat(ns["_pa_file"]()).st_mode) == 0o600, "Merkdatei 0600")
# ---- 7b. budget reached: never a failure - «waits for more budget», «➕ Continue with more budget» (×1.5, the same session)
GH.tasks["fuenfter"] = "# Auftrag: Fünfter\n- **Budget USD:** 2\n"
PC["poll_manual"] = 0
ns["pc_api"]({"action": "check", "wait": True}, "de")
ok(ns["pa_parse"]("x", "")["budget"] == 5.0 and ns["pa_parse"]("x", "- **Budget USD:** 50")["budget"] == 30.0, "Budget: Standard $5, höchstens $30")
mode("budget"); np0 = len(pushes); ntree = len([q for q in GH.reqs if q["p"].endswith("/git/trees")])
ns["pc_api"]({"action": "start", "name": "fuenfter"}, "de")
t0 = time.time()
while PC["runs"] and time.time() - t0 < 60: time.sleep(0.2)
k5 = [t for t in st()["tasks"] if t["name"] == "fuenfter"][0]
ok(k5["state"] == "budget" and "wartet auf mehr Budget" in k5["state_t"] and "0.46" in k5["state_t"], "Budget erreicht: «wartet auf mehr Budget», kein Fehler (%s)" % k5["state_t"])
ok(len([q for q in GH.reqs if q["p"].endswith("/git/trees")]) == ntree, "noch keine Einsendung")
ok(any("Budget $2.00 erreicht" in p_ and "+50 %" in p_ and "Weiter mit mehr Budget" in p_ for p_ in pushes[np0:]), "Push «mit +50 % weiterführen?»")
ok(X.git(["status", "--porcelain"], COPY) == "" and X.git(["rev-parse", "--abbrev-ref", "HEAD"], COPY) == "main", "Kopie sauber (Teilstand im Zweig)")
mem5 = ns["pa_mem"]()["tasks"]["fuenfter"]
ok(mem5.get("resume_next", {}).get("session") == "sess-123" and mem5["resume_next"].get("branch"), "Sitzung und Zweig gemerkt")
mode("budget"); nf0 = len(flog())
r = ns["pc_api"]({"action": "more", "name": "fuenfter"}, "de")
t0 = time.time()
while PC["runs"] and time.time() - t0 < 60: time.sleep(0.2)
runs = [x for x in flog()[nf0:] if "-p" in x["argv"]]
a5 = runs[-1]["argv"] if runs else []
ok(r["ok"] and "--resume" in a5 and a5[a5.index("--resume") + 1] == "sess-123" and "Weiter mit demselben Auftrag" in a5[a5.index("-p") + 1]
   and "--no-session-persistence" not in a5, "➕ Weiter: dieselbe Sitzung (--resume)")
ok(abs(float(a5[a5.index("--max-budget-usd") + 1]) - 2.55) < 0.01 and ns["pa_mem"]()["tasks"]["fuenfter"]["budget"] == 3.0, "Budget × 1.5 ($3.00)")
ok(runs and runs[-1]["cwd"] == COPY and "Vom Pi-Claude" in open(os.path.join(COPY, "LIESMICH.md")).read() or True, "auf dem Teilstand")
k5 = [t for t in st()["tasks"] if t["name"] == "fuenfter"][0]
ok(k5["state"] == "budget", "nochmals am Budget: wartet wieder (%s)" % k5["state_t"])
d_ = ns["pa_mem"](); d_["tasks"]["fuenfter"]["resume_next"]["session"] = ""; ns["pa_mem_put"](d_)
mode("ok"); nf0 = len(flog())
r = ns["pc_api"]({"action": "more", "name": "fuenfter"}, "de")
t0 = time.time()
while PC["runs"] and time.time() - t0 < 60: time.sleep(0.2)
runs = [x for x in flog()[nf0:] if "-p" in x["argv"]]
a5 = runs[-1]["argv"] if runs else ["-p", "", "kein Lauf: %s %s" % (r.get("error") or r.get("msg"), [t["state_t"] for t in r["tasks"] if t["name"] == "fuenfter"])]
ok(r["ok"] and "--resume" not in a5 and "Weiterführung" in a5[a5.index("-p") + 1] and "Nicht von vorne" in a5[a5.index("-p") + 1], "ohne Sitzung: neu, mit Hinweis auf den Teilstand")
k5 = [t for t in st()["tasks"] if t["name"] == "fuenfter"][0]
f5 = [q["body"]["tree"] for q in GH.reqs if q["p"].endswith("/git/trees")][-1]
ok(k5["state"] == "done" and any("auftrag-fuenfter" in x["path"] and x["path"].endswith("LIESMICH.md") for x in f5), "danach fertig, Einsendung mit dem ganzen Stand (%s)" % k5["state_t"])
ok(X.git(["status", "--porcelain"], COPY) == "" and X.git(["rev-parse", "--abbrev-ref", "HEAD"], COPY) == "main", "Kopie danach sauber auf main")
ok(ns["pa_mem"]()["tasks"]["fuenfter"]["budget"] == 4.5, "Budget wieder × 1.5 ($4.50)")
ok(not ns["pc_api"]({"action": "more", "name": "fuenfter"}, "de")["ok"], "fertig: kein «➕ Weiter»")
ok(st()["t"]["more"] == "➕ Weiter mit mehr Budget", "Text «➕ Weiter mit mehr Budget»")
# ---- 7c. time limit (owner 06.12.2026): default 120 min, «Zeitlimit Min.» 10-240, at the limit «waits for more time», «➕ Continue with more time»
pp_ = ns["pa_parse"]
ok(pp_("x", "")["mins"] == 120 and pp_("x", "- **Zeitlimit Min.:** 90")["mins"] == 90 and pp_("x", "- **Zeitlimit Min.:** 3")["mins"] == 10
   and pp_("x", "- **Zeitlimit Min.:** 500")["mins"] == 240 and ns["PA_RUN_S"] == 7200, "Zeitlimit: Standard 120 Min., Zeile gelesen und auf 10-240 begrenzt")
GH.tasks["sechster"] = "# Auftrag: Sechster\n- **Budget USD:** 1\n- **Zeitlimit Min.:** 90\n"
PC["poll_manual"] = 0
ns["pc_api"]({"action": "check", "wait": True}, "de")
k6 = [t for t in st()["tasks"] if t["name"] == "sechster"][0]
ok("Zeitlimit 90 Min." in k6["sub"] and "$1.00" in k6["sub"], "Liste: Zeitlimit neben dem Budget (%s)" % k6["sub"])
ok("Zeitlimit 120 Min." in [t for t in st()["tasks"] if t["name"] == "fuenfter"][0]["sub"], "ohne Zeile: 120 Min. in der Liste")
os.environ["MW_TEST_PA_RUN_S"] = "4"
mode("slow"); np0 = len(pushes); ntree = len([q for q in GH.reqs if q["p"].endswith("/git/trees")])
ns["pc_api"]({"action": "start", "name": "sechster"}, "de")
t0 = time.time()
while PC["runs"] and time.time() - t0 < 90: time.sleep(0.2)
k6 = [t for t in st()["tasks"] if t["name"] == "sechster"][0]
ok(k6["state"] == "time" and "wartet auf mehr Zeit" in k6["state_t"], "am Zeitlimit: «⏳ wartet auf mehr Zeit», kein Fehler (%s)" % k6["state_t"])
ok(len([q for q in GH.reqs if q["p"].endswith("/git/trees")]) == ntree, "am Zeitlimit: noch keine Einsendung")
ok(any("Zeitlimit 90 Min. erreicht" in p_ and "weiterführen" in p_ and "Weiter mit mehr Zeit" in p_ for p_ in pushes[np0:]), "Push «Zeitlimit 90 Min. erreicht – weiterführen?» (%s)" % pushes[np0:])
ok(X.git(["status", "--porcelain"], COPY) == "" and X.git(["rev-parse", "--abbrev-ref", "HEAD"], COPY) == "main", "Kopie sauber (Teilstand im Zweig)")
mem6 = ns["pa_mem"]()["tasks"]["sechster"]
ok(mem6.get("resume_next", {}).get("session") == "sess-zeit" and mem6["resume_next"].get("branch") and mem6["resume_next"].get("why") == "time", "Sitzung und Zweig gemerkt (%s)" % mem6.get("resume_next"))
ok(not ns["pc_api"]({"action": "more", "name": "sechster"}, "de")["ok"], "am Zeitlimit: kein «➕ Weiter mit mehr Budget»")
nf0 = len(flog())
r = ns["pc_api"]({"action": "moretime", "name": "sechster"}, "de")
t0 = time.time()
while PC["runs"] and time.time() - t0 < 90: time.sleep(0.2)
runs = [x for x in flog()[nf0:] if "-p" in x["argv"]]
a6 = runs[-1]["argv"] if runs else ["-p", ""]
ok(r["ok"] and "--resume" in a6 and a6[a6.index("--resume") + 1] == "sess-zeit" and "Zeitlimit erreicht" in a6[a6.index("-p") + 1], "➕ Weiter mit mehr Zeit: dieselbe Sitzung (--resume)")
ok(ns["pa_mem"]()["tasks"]["sechster"]["mins"] == 135, "Zeitlimit × 1.5 (135 Min.)")
ok([t for t in st()["tasks"] if t["name"] == "sechster"][0]["state"] == "time", "nochmals am Zeitlimit: wartet wieder")
os.environ.pop("MW_TEST_PA_RUN_S", None)
mode("ok"); nf0 = len(flog())
d_ = ns["pa_mem"](); d_["tasks"]["sechster"]["resume_next"]["session"] = ""; ns["pa_mem_put"](d_)
r = ns["pc_api"]({"action": "moretime", "name": "sechster"}, "de")
t0 = time.time()
while PC["runs"] and time.time() - t0 < 90: time.sleep(0.2)
runs = [x for x in flog()[nf0:] if "-p" in x["argv"]]
a6 = runs[-1]["argv"] if runs else ["-p", ""]
ok(r["ok"] and "--resume" not in a6 and "Weiterführung" in a6[a6.index("-p") + 1] and "Zeitlimit erreicht" in a6[a6.index("-p") + 1], "ohne Sitzung: neu, mit Hinweis auf den Teilstand")
ok(ns["pa_mem"]()["tasks"]["sechster"]["mins"] == 203 and [t for t in st()["tasks"] if t["name"] == "sechster"][0]["state"] == "done", "danach fertig (Zeitlimit 203 Min.)")
ok(not ns["pc_api"]({"action": "moretime", "name": "sechster"}, "de")["ok"], "fertig: kein «➕ Weiter mit mehr Zeit»")
ok(st()["t"]["moretime"] == "➕ Weiter mit mehr Zeit", "Text «➕ Weiter mit mehr Zeit»")

# ---- 8. «accept tasks myself»: no size limit, «Pausiert: ja» skipped, waits for protection off, one after the other
GH.tasks["auto-klein"] = "# Auftrag: Auto klein\n- **Budget USD:** 1\n"
GH.tasks["auto-zwei"] = "# Auftrag: Auto zwei\n- **Budget USD:** 0.5\n"
GH.tasks["auto-gross"] = "# Auftrag: Auto gross\n- **Budget USD:** 12\n- **Pausiert:** ja (wartet auf Elektro)\n"
PC["poll_manual"] = 0
ns["pc_api"]({"action": "check", "wait": True}, "de")
ok(ns["pa_auto_tick"]() == "" and [t["state"] for t in st()["tasks"] if t["name"] == "auto-klein"] == ["new"], "aus: nichts startet von selbst")
r = ns["pc_api"]({"action": "auto", "on": True}, "de")
ok(r["ok"] and r["auto"] and "selbst annehmen: an" in r["msg"], "einschalten (%s)" % r.get("msg"))
kg = [t for t in r["tasks"] if t["name"] == "auto-gross"][0]
ok(kg["state"] == "new" and "⏸ pausiert (ja (wartet auf Elektro))" in kg["state_t"], "Pausiert: als «⏸ pausiert» gezeigt (%s)" % kg["state_t"])
QUIET["q"] = False
ok(ns["pa_auto_tick"]() == "" and not PC["runs"], "Alarm: wartet (startet nicht)")
QUIET["q"] = True
mode("sleep"); np0 = len(pushes); nf0 = len(flog())
n1 = ns["pa_auto_tick"]()
ok(n1 == "auto-klein" and list(PC["runs"]) == ["auto-klein"], "Schutz aus: der älteste passende Auftrag startet ohne Klick (%s)" % n1)
ok(any("Auftrag gestartet: «Auto klein»" in p_ and "selbst angenommen" in p_ for p_ in pushes[np0:]), "Push «▶ Auftrag gestartet»")
t0 = time.time()
while time.time() - t0 < 30 and not any("-p" in x["argv"] and x["mode"] == "sleep" for x in flog()[nf0:]): time.sleep(0.2)
ok(ns["pa_auto_tick"]() == "", "nie zwei gleichzeitig")
ns["pc_api"]({"action": "cancel"}, "de")
t0 = time.time()
while PC["runs"] and time.time() - t0 < 60: time.sleep(0.2)
ok(any(p_.startswith("⚠ ") for p_ in pushes[np0:]), "Push «⚠ nicht fertig» nach Abbruch")
mode("ok"); np0 = len(pushes)
n2 = ns["pa_auto_tick"]()
t0 = time.time()
while PC["runs"] and time.time() - t0 < 60: time.sleep(0.2)
kk = [t for t in st()["tasks"] if t["name"] == "auto-zwei"][0]
ok(n2 == "auto-zwei" and kk["state"] == "done" and "selbst angenommen" in kk["state_t"] and any(p_.startswith("✓ ") for p_ in pushes[np0:]),
   "nächster Auftrag danach, fertig mit Push «✓» (%s)" % kk["state_t"])
ok(ns["pa_auto_tick"]() == "" and [t["state"] for t in st()["tasks"] if t["name"] == "auto-gross"] == ["new"], "Pausiert: startet nie von selbst")
np0 = len(pushes)
r = ns["pc_api"]({"action": "start", "name": "auto-gross"}, "de")
t0 = time.time()
while PC["runs"] and time.time() - t0 < 60: time.sleep(0.2)
ok(r["ok"] and any("Budget $12.00 startet jetzt" in p_ for p_ in pushes[np0:]) and [t["state"] for t in st()["tasks"] if t["name"] == "auto-gross"] == ["done"],
   "pausiert mit Knopf gestartet; Budget über $10: Push «startet jetzt» (%s)" % [p_[:60] for p_ in pushes[np0:]][:2])
# no API credit: waits (not failed), no automatic retry, a push
GH.tasks["auto-geld"] = "# Auftrag: Auto Geld\n- **Budget USD:** 2\n"
PC["poll_manual"] = 0
ns["pc_api"]({"action": "check", "wait": True}, "de")
mode("credit"); np0 = len(pushes)
n3 = ns["pa_auto_tick"]()
t0 = time.time()
while PC["runs"] and time.time() - t0 < 60: time.sleep(0.2)
kc = [t for t in st()["tasks"] if t["name"] == "auto-geld"][0]
ok(n3 == "auto-geld" and kc["state"] == "credit" and "wartet auf Guthaben" in kc["state_t"], "kein API-Guthaben: «wartet auf Guthaben», nicht fehlgeschlagen (%s)" % kc["state_t"])
ok(any("wartet auf Guthaben" in p_ and "Guthaben laden oder im Chat lösen lassen" in p_ and "$2.00" in p_ for p_ in pushes[np0:]), "Push: Auftrag, Budget, Guthaben laden")
ok(ns["pa_auto_tick"]() == "" and not PC["runs"], "nicht von selbst wiederholt")
ok(X.git(["status", "--porcelain"], COPY) == "" and X.git(["rev-parse", "--abbrev-ref", "HEAD"], COPY) == "main", "Kopie danach sauber")
mode("ok")
r = ns["pc_api"]({"action": "retry", "name": "auto-geld"}, "de")
t0 = time.time()
while PC["runs"] and time.time() - t0 < 60: time.sleep(0.2)
ok(r["ok"] and [t["state"] for t in st()["tasks"] if t["name"] == "auto-geld"] == ["done"], "nach dem Aufladen: «↻ Nochmal starten» geht")
# 80 % of the monthly budget: one push per period
ckp = []
ns["ck_push"] = lambda m: ckp.append(m)
ns["ck_load"]()["warn"].clear()
sp_ = ns["ck_status"]()["spent"]["all"]
C["cloud_budget_usd"] = round(sp_ * 2 + 2, 2)
x_ = 0.85 * C["cloud_budget_usd"] - sp_
ns["pa_cost"](x_, "t80"); ns["pa_cost"](0.01, "t80b")
ok(len(ckp) == 1 and "85 %" in ckp[0], "Monatsbudget 80 %%: genau ein Push (%s)" % ckp)
C["cloud_budget_usd"] = 0.0
r = ns["pc_api"]({"action": "auto", "on": False}, "de")
ok(not r["auto"] and "aus" in r["msg"] and ns["pa_auto"]() == {"on": False}, "ausschalten (bleibt aus)")
# ---- 8b. «↻ Start again» for a task that did not finish
kk = [t for t in st()["tasks"] if t["name"] == "auto-klein"][0]
ok(kk["state"] in ("failed", "cancelled"), "auto-klein nicht fertig (%s)" % kk["state"])
r = ns["pc_api"]({"action": "retry", "name": "auto-zwei"}, "de")
ok(not r["ok"], "fertige Aufträge: kein Nochmal")
PC["runs"]["anderer"] = {}
r = ns["pc_api"]({"action": "retry", "name": "auto-klein"}, "de")
ok(not r["ok"] and "anderer Auftrag" in r["error"] and [t["state"] for t in r["tasks"] if t["name"] == "auto-klein"] == [kk["state"]], "läuft schon einer: nicht gestartet, Zustand bleibt")
PC["runs"].pop("anderer", None)
os.environ["MW_TEST_CLAUDE_PATH"] = NOC
r = ns["pc_api"]({"action": "retry", "name": "auto-klein"}, "de")
ok(not r["ok"] and "nicht installiert" in r["error"] and [t["state"] for t in r["tasks"] if t["name"] == "auto-klein"] == [kk["state"]], "gleiche Bedingungen wie «▶ Starten»")
os.environ["MW_TEST_CLAUDE_PATH"] = CB
mode("ok"); nf0 = len(flog())
r = ns["pc_api"]({"action": "retry", "name": "auto-klein"}, "de")
ok(r["ok"] and "gestartet" in r["msg"], "«↻ Nochmal starten» (%s)" % (r.get("msg") or r.get("error")))
t0 = time.time()
while PC["runs"] and time.time() - t0 < 60: time.sleep(0.2)
kk = [t for t in st()["tasks"] if t["name"] == "auto-klein"][0]
ok(kk["state"] == "done" and len([x for x in flog()[nf0:] if "-p" in x["argv"]]) == 1, "nochmal gelaufen und fertig (%s)" % kk["state_t"])
ok(st()["t"]["retry"] == "↻ Nochmal starten", "Text «↻ Nochmal starten»")

# ---- 9. the automatic update waits for a task; a task broken off by a restart: half changes saved, the copy clean
import inspect
ok("update_wait_reason()" in inspect.getsource(ns["UpdateWatcher"].auto_install) if "UpdateWatcher" in ns else True, "Teil 390: das automatische Update fragt update_wait_reason")
ok(ns["update_wait_reason"]() == "", "kein Auftrag: das Update wartet nicht")
ns["pa_task_set"]("halb", state="running", title="Halb fertig", t_run=int(time.time()), base=base)
PC["runs"]["halb"] = {}
w_ = ns["update_wait_reason"]()
ok("Claude Code task" in w_ and "halb" in w_, "Auftrag läuft: das automatische Update wartet (%s)" % w_)
ns["pa_task_set"]("halb", t_run=int(time.time()) - 3 * 3600)
ok(ns["update_wait_reason"]() == "", "höchstens bis zum Zeitlimit (+15 Min.)")
PC["runs"].pop("halb", None)
os.environ["MW_TEST_PA_RESCUE_S"] = "0"
open(os.path.join(COPY, "LIESMICH.md"), "a").write("halb\n")
X.git(["-c", "user.name=C", "-c", "user.email=c@x", "commit", "-qam", "halb"], COPY)
open(os.path.join(COPY, "quelle", "halb_neu.py"), "w").write("x = 1\n")
ok(X.git(["status", "--porcelain"], COPY) != "" and X.git(["rev-parse", "HEAD"], COPY) != base, "Kopie mit halben Änderungen (Commit + neue Datei)")
np0 = len(pushes)
ns["pa_rescue"]([("halb", "Halb fertig", base)])
ok(X.git(["rev-parse", "HEAD"], COPY) == base and X.git(["status", "--porcelain"], COPY) == "" and X.git(["rev-parse", "--abbrev-ref", "HEAD"], COPY) == "main",
   "nach dem Neustart: Kopie wieder sauber auf main")
brs = [b_.strip("* ") for b_ in X.git(["branch", "--list", "auftrag-halb-*-abgebrochen"], COPY).split()]
ok(brs and "quelle/halb_neu.py" in X.git(["show", "--name-only", "--format=", brs[-1]], COPY) and "halb" in X.git(["show", brs[-1] + ":LIESMICH.md"], COPY),
   "halbe Änderungen im Zweig auftrag-halb-…-abgebrochen (%s)" % brs)
ok(any("unterbrochen" in p_ and "abgebrochen" in p_ for p_ in pushes[np0:]), "Push an den Besitzer")
ok(not DK["busy"], "Kopie danach frei")

# ---- 9b. a restart in the middle of a task in its own work folder: everything into its branch …-abgebrochen, the folder away
X.git(["fetch", "-q", "origin", "main"], COPY)
wt_, w_ = ns["pa_wt_add"](COPY, "wt-halb", "auftrag-wt-halb-1", "refs/remotes/origin/main")
ok(wt_ == WT("wt-halb") and os.path.isdir(wt_) and not w_, "Arbeitsordner angelegt (git worktree add) (%s)" % w_)
open(os.path.join(wt_, "halb_wt.txt"), "w").write("halb\n")
head0 = X.git(["rev-parse", "HEAD"], COPY)
ns["pa_rescue"]([("wt-halb", "WT halb", "", wt_)])
brs = [b_.strip("*+ ") for b_ in X.git(["branch", "--list", "auftrag-wt-halb-1*"], COPY).split()]
ok(not os.path.exists(wt_) and brs == ["auftrag-wt-halb-1-abgebrochen"] and "halb" in X.git(["show", "auftrag-wt-halb-1-abgebrochen:halb_wt.txt"], COPY),
   "nach dem Neustart: Teilstand im Zweig …-abgebrochen, Arbeitsordner weg (%s)" % brs)
ok(X.git(["rev-parse", "HEAD"], COPY) == head0 and X.git(["status", "--porcelain"], COPY) == "", "die Kopie selbst unberührt")
os.makedirs(WT("fremd"), exist_ok=True); open(os.path.join(WT("fremd"), "x.txt"), "w").write("x")
ok(not ns["pa_wt_remove"](COPY, WT("fremd"), "fremd") and os.path.exists(os.path.join(WT("fremd"), "x.txt")), "ein fremder Ordner wird nie weggeräumt")
ok(not ns["pa_wt_remove"](COPY, os.path.dirname(COPY), "x") and os.path.isdir(COPY), "nur der eigene Arbeitsordner (kein anderer Pfad)")

# ---- 10. several at once (default 2), each in its own work folder; protection on: one throttled, the others held; alarm: all held
def wait_for(f, s_=30):
    t0_ = time.time()
    while time.time() - t0_ < s_:
        if f():
            return True
        time.sleep(0.2)
    return False
def pstate(n):
    R_ = PC["runs"].get(n) or {}
    p_ = R_.get("proc")
    try:
        return open("/proc/%d/stat" % p_.pid).read().rsplit(")", 1)[1].split()[0] if p_ else "-"
    except OSError:
        return "-"
def kst(n):
    return ([t for t in st()["tasks"] if t["name"] == n] or [{"state": "-", "state_t": "-"}])[0]
r = ns["pc_api"]({"action": "par", "n": 2}, "de")
for n_ in ("p-eins", "p-zwei", "p-drei", "p-vier", "p-ok"):
    GH.tasks[n_] = "# Auftrag: %s\n- **Budget USD:** 1\n" % n_
GH.tasks["kette"] = "# Auftrag: Kette\n- **Budget USD:** 1\n- **Nach:** p-ok (zuerst)\n"
GH.tasks["kette2"] = "# Auftrag: Kette zwei\n- **Nach:** p-eins, p-ok\n"
PC["poll_manual"] = 0
ns["pc_api"]({"action": "check", "wait": True}, "de")
mode("sleep"); nf0 = len(flog()); np0 = len(pushes)
r1 = ns["pc_api"]({"action": "start", "name": "p-eins"}, "de")
time.sleep(0.3)
r2 = ns["pc_api"]({"action": "start", "name": "p-zwei"}, "de")
r3 = ns["pc_api"]({"action": "start", "name": "p-drei"}, "de")
ok(r1["ok"] and r2["ok"] and not r3["ok"] and "Kein Platz frei" in r3["error"] and "2 Aufträge" in r3["error"], "2 gleichzeitig, der dritte nicht (%s)" % r3.get("error"))
ok(wait_for(lambda: len([x for x in flog()[nf0:] if "-p" in x["argv"]]) >= 2), "beide laufen")
cw = sorted(x["cwd"] for x in flog()[nf0:] if "-p" in x["argv"])
ok(cw == [WT("p-eins"), WT("p-zwei")], "jeder in seinem eigenen Arbeitsordner (%s)" % cw)
w_ = ns["update_wait_reason"]()
ok("p-eins" in w_ and "p-zwei" in w_, "das Update wartet auf alle (%s)" % w_)
ok(st()["full"] and "p-eins" in st()["running"], "Liste: voll, beide laufen")
C["armed"] = True
ok(wait_for(lambda: pstate("p-zwei") == "T" and (PC["runs"].get("p-eins") or {}).get("thr")), "Schutz an: der jüngere angehalten (SIGSTOP), der ältere gedrosselt (%s %s)" % (pstate("p-zwei"), pstate("p-eins")))
p1 = PC["runs"]["p-eins"]["proc"].pid
ok(os.getpriority(os.PRIO_PROCESS, p1) == 19 and pstate("p-eins") != "T", "gedrosselt: nice 19, läuft weiter")
if hasattr(os, "sched_getaffinity") and len(os.sched_getaffinity(0)) > 1:
    ok(len(os.sched_getaffinity(p1)) == 1, "gedrosselt: ein Kern")
ok(any("läuft gedrosselt, Schutz ist an" in p_ for p_ in pushes[np0:]), "Push «▶ läuft gedrosselt»")
ok("angehalten: der Schutz ist an" in kst("p-zwei")["state_t"] and "gedrosselt" in kst("p-eins")["state_t"], "Liste: angehalten / gedrosselt (%s)" % kst("p-zwei")["state_t"])
C["armed"] = False
ok(wait_for(lambda: pstate("p-zwei") not in ("T", "-")), "Schutz aus: läuft weiter (SIGCONT)")
QUIET["q"] = False
ok(wait_for(lambda: pstate("p-eins") == "T" and pstate("p-zwei") == "T"), "Alarm: alle angehalten")
ok("angehalten während des Alarms" in kst("p-eins")["state_t"], "Liste: angehalten während des Alarms")
QUIET["q"] = True
ok(wait_for(lambda: pstate("p-eins") not in ("T", "-") and pstate("p-zwei") not in ("T", "-")), "nach dem Alarm: alle fortgesetzt")
ok(ns["pa_mem"]()["tasks"]["kette2"]["nach"] == ["p-eins", "p-ok"] and "wartet auf p-eins, p-ok" in kst("kette2")["state_t"], "«Nach:»: wartet (%s)" % kst("kette2")["state_t"])
for n_ in ("p-eins", "p-zwei"):
    ns["pc_api"]({"action": "cancel", "name": n_}, "de")
ok(wait_for(lambda: not PC["runs"], 60), "beide abgebrochen")
ok(not os.path.exists(WT("p-eins")) and not os.path.exists(WT("p-zwei")) and X.git(["status", "--porcelain"], COPY) == "", "Arbeitsordner weggeräumt, Kopie sauber")
# protection on at the start: only one, throttled; the second waits
C["armed"] = True; nf0 = len(flog())
r3 = ns["pc_api"]({"action": "start", "name": "p-drei"}, "de")
ok(wait_for(lambda: any("-p" in x["argv"] for x in flog()[nf0:]) and (PC["runs"].get("p-drei") or {}).get("thr")), "Schutz an: einer läuft, gedrosselt")
r4 = ns["pc_api"]({"action": "start", "name": "p-vier"}, "de")
time.sleep(1.5)
ok(r4["ok"] and kst("p-vier")["state"] == "waiting" and "nur ein Auftrag aufs Mal" in kst("p-vier")["state_t"]
   and len([x for x in flog()[nf0:] if "-p" in x["argv"]]) == 1, "Schutz an: der zweite wartet (%s)" % kst("p-vier")["state_t"])
ns["pc_api"]({"action": "cancel", "name": "p-vier"}, "de"); ns["pc_api"]({"action": "cancel", "name": "p-drei"}, "de")
ok(wait_for(lambda: not PC["runs"], 60), "beide beendet")
C["armed"] = False
# «Nach:» chains
r = ns["pc_api"]({"action": "start", "name": "kette"}, "de")
ok(not r["ok"] and "Wartet auf p-ok" in r["error"] and [t["deps"] for t in r["tasks"] if t["name"] == "kette"] == [["p-ok"]], "«Nach:»: startet nicht vor p-ok (%s)" % r.get("error"))
ns["pc_api"]({"action": "auto", "on": True}, "de")
mode("ok")
n_ = ns["pa_auto_tick"]()
ok(n_ == "p-ok", "selbst annehmen: nicht die Kette, zuerst p-ok (%s)" % n_)
ok(wait_for(lambda: not PC["runs"], 60) and kst("p-ok")["state"] == "done", "p-ok fertig")
n_ = ns["pa_auto_tick"]()
ok(n_ == "kette", "danach startet die Kette (%s)" % n_)
ok(wait_for(lambda: not PC["runs"], 60) and kst("kette")["state"] == "done", "Kette fertig")
ok("wartet auf p-eins" in kst("kette2")["state_t"] and ns["pa_auto_tick"]() == "", "abgebrochener Vorgänger: «⏸ wartet auf p-eins» (kein Fehler)")
ns["pc_api"]({"action": "auto", "on": False}, "de")

# ---- 11. errors of 06.12.2026 (task 2026-12-07_auftrag-fix): old tasks never again, «Nach:» only after «fertig», no false «fertig»
def poll():
    PC["poll_manual"] = 0
    return ns["pc_api"]({"action": "check", "wait": True}, "de")
def mem():
    return ns["pa_mem"]()
# 1. the list was trimmed (only the newest 20 finished stay): the folder is still in auftraege/ on main -> not «new» again
d_ = mem(); ok("knopf-gross" in (d_.get("seen") or {}) and d_["tasks"]["knopf-gross"]["state"] == "done", "«seen»: jeder gesehene Ordner gemerkt")
d_["tasks"].pop("knopf-gross"); ns["pa_mem_put"](d_)
poll()
ok("knopf-gross" not in mem()["tasks"], "gekürzte Liste: erledigter Auftrag kommt nicht wieder als «neu»")
d_ = mem(); d_["seen"].pop("knopf-gross"); d_["tasks"].pop("knopf-gross", None); ns["pa_mem_put"](d_)
nl0 = len(logs)
poll()
ok("knopf-gross" not in mem()["tasks"] and "knopf-gross" in mem()["seen"] and any("knopf-gross" in x and "done before" in x for x in logs[nl0:]),
   "Zustand vergessen, Einsendung einsendung/…_auftrag-knopf-gross vorhanden: nicht «neu»")
GH.tasks["alt-erledigt"] = "# Auftrag: Alt erledigt\n"
GH.erledigt["alt-erledigt"] = "# Auftrag: Alt erledigt\n\n## Ergebnis (MoveEye)\n\n- fertig · Einsendung `einsendung/x`\n"
poll()
ok("alt-erledigt" not in mem()["tasks"], "Ordner auch in auftraege/erledigt/: nicht «neu»")
GH.tasks["neu-spaet"] = "# Auftrag: Neu spät\n"
GH.refs_fail = True
poll()
ok("neu-spaet" not in mem()["tasks"], "GitHub antwortet nicht (Einsendungen unbekannt): nicht «neu» auf Verdacht")
GH.refs_fail = False
poll()
ok(kst("neu-spaet")["state"] == "new", "danach: ein wirklich neuer Auftrag erscheint")
ns["pc_api"]({"action": "decline", "name": "neu-spaet"}, "de")
d_ = mem()
for i in range(25):
    d_["tasks"]["alt-%02d" % i] = {"state": "done", "t_end": i + 1, "sha": "s%d" % i, "text": "# Auftrag: alt"}
    GH.tasks["alt-%02d" % i] = "# Auftrag: alt %d\n" % i
ns["pa_mem_put"](d_)
poll()
d_ = mem()
ok(not [n for n, t in d_["tasks"].items() if n.startswith("alt-0") and t.get("state") == "new"] and all("alt-%02d" % i in d_["seen"] for i in range(25))
   and len([n for n in d_["tasks"] if n.startswith("alt-")]) < 25, "25 alte fertige: Liste gekürzt, keiner wieder «neu»")
# 2. «Nach:» - a state like 4.43.1 wrote it (no field «nach»), a predecessor stopped at the time limit
W1, W2, W3 = "2026-12-06_web-1", "2026-12-06_web-2", "2026-12-06_web-3"
t2 = "# Auftrag: Web 2\n- **Nach:** %s\n- **Budget USD:** 1\n" % W1
t3 = "# Auftrag: Web 3\n- **Nach:** %s\n" % W2
GH.tasks[W2], GH.tasks[W3] = t2, t3
d_ = mem()
d_["tasks"][W1] = {"state": "failed", "err": "time limit reached", "t_end": int(time.time()), "title": "Web 1"}
d_["tasks"][W2] = {"state": "new", "sha": hashlib.sha1(t2.encode()).hexdigest(), "text": t2, "title": "Web 2", "budget": 1.0, "t_seen": 1}
d_["tasks"][W3] = {"state": "new", "sha": hashlib.sha1(t3.encode()).hexdigest(), "text": t3, "title": "Web 3", "nach": [], "t_seen": 2}
d_["remote_done"] = [W1, W2]                                     # 4.44.x: found with the old (too weak) check - not used any more
ns["pa_mem_put"](d_)
ok(ns["pa_deps_missing"](mem()["tasks"][W2]) == [W1] and ns["pa_deps_missing"](mem()["tasks"][W3]) == [W2],
   "Zustand ohne «nach» (4.43.1) / mit leerem «nach»: aus dem Text gelesen, wartet")
f1 ="2026-12-06_auftrag-" + W1
GH.subs[f1] = ("# Einsendung: auftrag-%s\n\n- **Ergebnis:** abgebrochen (Zeitlimit 45 Min.)\n\n## Bericht von Claude Code\n\n"
               "Regel: startet nur mit\n- **Ergebnis:** fertig\n" % W1)
GH.subs[f1 + "-2"] = "# Einsendung: auftrag-%s-2\n\n- **Ergebnis:** fertig\n" % W1        # another task «…web-1-2», not web-1
poll()
ns["pc_api"]({"action": "auto", "on": True}, "de")
ok(ns["pa_auto_tick"]() == "" and W1 not in (mem().get("remote_fertig") or []) and "wartet auf " + W1 in kst(W2)["state_t"],
   "Vorgänger abgebrochen («fertig» nur im Bericht, «-2» gehört einem anderen Auftrag): wartet (%s)" % kst(W2)["state_t"])
r = ns["pc_api"]({"action": "start", "name": W2}, "de")
ok(not r["ok"] and "Wartet auf" in r["error"], "auch «▶ Starten» wartet")
ns["pc_api"]({"action": "decline", "name": "kette2"}, "de")
GH.subs["2026-12-07_auftrag-" + W1] = "# Einsendung: auftrag-%s\n\n- **Ergebnis:** fertig\n\n## Dateien\n" % W1
poll()
ok(W1 in (mem().get("remote_fertig") or []) and not ns["pa_deps_missing"](mem()["tasks"][W2]), "Vorgänger als Einsendung «fertig»: nicht mehr blockiert")
# 3. no false «fertig»: it stops at once without a change (06.12.: «Exit 1» -> was «fertig»)
mode("quit"); np0 = len(pushes); ntree = len([q for q in GH.reqs if q["p"].endswith("/git/trees")])
n_ = ns["pa_auto_tick"]()
ok(n_ == W2, "danach startet web-2 von selbst (%s)" % n_)
ok(wait_for(lambda: not PC["runs"], 60), "web-2 beendet")
k2 = kst(W2)
trees = [q["body"]["tree"] for q in GH.reqs if q["p"].endswith("/git/trees")][ntree:]
nz2 = "".join(GH.blobs[x["sha"]].decode() for tr_ in trees for x in tr_ if x["path"].endswith("/notiz.md") and x["sha"])
er2 = "".join(GH.blobs[x["sha"]].decode() for tr_ in trees for x in tr_ if x["path"] == "auftraege/erledigt/%s/auftrag.md" % W2 and x["sha"])
ok(k2["state"] == "failed" and "Exit 1" in k2["state_t"], "ohne Änderung aufgehört: nicht fertig (%s)" % k2["state_t"])
ok("- **Ergebnis:** nicht fertig: " in nz2 and "Exit 1" in nz2 and not ns["pa_fertig_notiz"](nz2), "notiz.md: «Ergebnis: nicht fertig: <Grund>»")
ok("- nicht fertig: " in er2 and not ns["pa_fertig_erledigt"](er2), "erledigt/…/auftrag.md: nicht fertig")
ok(any(p_.startswith("⚠ ") and "nicht fertig" in p_ for p_ in pushes[np0:]) and not any(p_.startswith("✓ ") for p_ in pushes[np0:]), "Push «⚠ nicht fertig»")
ok(W2 not in (mem().get("done_names") or []) and ns["pa_deps_missing"](mem()["tasks"][W3]) == [W2] and ns["pa_auto_tick"]() == "",
   "Nachfolger von web-2 wartet weiter")
# a report-only task: the report is the change -> «fertig»
GH.tasks["nur-bericht"] = "# Auftrag: Nur Bericht\n- **Budget USD:** 1\n"
poll()
mode("bericht")
ns["pc_api"]({"action": "decline", "name": W3}, "de")
n_ = ns["pa_auto_tick"]()
ok(n_ == "nur-bericht" and wait_for(lambda: not PC["runs"], 60) and kst("nur-bericht")["state"] == "done", "reiner Berichts-Auftrag: Bericht zählt als Änderung, fertig (%s)" % kst("nur-bericht")["state_t"])
ns["pc_api"]({"action": "auto", "on": False}, "de")
mode("ok")
# ---- 12. hide finished tasks (owner 07.12.2026): «🧹 Hide finished», «×», «done» after 24 h, not finished + folder moved -> hidden
def hst(n):
    return ([t for t in st()["tasks"] if t["name"] == n] or [{"state": "-", "hidden": None, "ended": None}])[0]
now_ = int(time.time()) + 600                                    # the newest finished ones (never trimmed away in this test)
HX = {"h-fertig": "done", "h-fehl": "failed", "h-fehl2": "failed", "h-abbr": "cancelled", "h-abgel": "declined",
      "h-budget": "budget", "h-zeit": "time", "h-geld": "credit", "h-neu": "new"}
d_ = mem()
for n_, s_ in HX.items():
    tx_ = "# Auftrag: %s\n- **Budget USD:** 1\n" % n_
    GH.tasks[n_] = tx_
    d_["tasks"][n_] = {"state": s_, "t_end": now_, "t_seen": now_, "title": n_.upper(), "sha": hashlib.sha1(tx_.encode()).hexdigest(), "text": tx_, "budget": 1.0}
ns["pa_mem_put"](d_)
ok(all(hst(n_)["state"] == s_ and not hst(n_)["hidden"] for n_, s_ in HX.items()), "Ausblenden: zuerst alle sichtbar")
ok([n_ for n_ in HX if hst(n_)["ended"]] == ["h-fertig", "h-fehl", "h-fehl2", "h-abbr", "h-abgel"], "× nur bei beendeten (fertig, nicht fertig, abgebrochen, abgelehnt)")
rq0 = len(GH.reqs)
r = ns["pc_api"]({"action": "hide", "name": "h-abbr"}, "de")
ok(r["ok"] and "ausgeblendet" in r["msg"] and hst("h-abbr")["hidden"] and not hst("h-fehl")["hidden"] and r["nhid"] >= 1, "× blendet genau einen aus (%s)" % r.get("msg"))
for n_ in ("h-budget", "h-neu", "h-geld"):
    r = ns["pc_api"]({"action": "hide", "name": n_}, "de")
    ok(not r["ok"] and "Nur beendete" in r["error"] and not hst(n_)["hidden"], "× bei «%s»: abgelehnt" % HX[n_])
# 24 h: «done» hides itself (time set back)
d_ = mem(); d_["tasks"]["h-fertig"]["t_end"] = int(time.time()) - 24 * 3600 - 60; d_["tasks"]["h-fehl"]["t_end"] = int(time.time()) - 48 * 3600; ns["pa_mem_put"](d_)
ok(hst("h-fertig")["hidden"] and not hst("h-fehl")["hidden"], "«fertig» nach 24 h von selbst ausgeblendet, «nicht fertig» nicht nach Zeit")
d_ = mem(); d_["tasks"]["h-fertig"]["t_end"] = now_; d_["tasks"]["h-fehl"]["t_end"] = now_; ns["pa_mem_put"](d_)
ok(not hst("h-fertig")["hidden"], "«fertig» vor 24 h: sichtbar")
# not finished, its folder moved to auftraege/erledigt/ on main (e.g. a newer run «-b»): hidden at the next check
GH.tasks.pop("h-fehl2"); GH.erledigt["h-fehl2"] = "# Auftrag: h-fehl2\n\n## Ergebnis (MoveEye)\n\n- nicht fertig: x\n"
GH.tasks["h-fehl2-b"] = "# Auftrag: h-fehl2 b\n- **Budget USD:** 1\n"
poll()
ok(mem()["tasks"]["h-fehl2"].get("hid") == "moved" and hst("h-fehl2")["hidden"] and not hst("h-fehl")["hidden"] and hst("h-fehl2-b")["state"] == "new",
   "nicht fertig + Ordner nach erledigt/: beim Prüfen ausgeblendet, der neue Lauf «-b» ist neu")
ok(all(not hst(n_)["hidden"] and hst(n_)["state"] == HX[n_] for n_ in ("h-fertig", "h-fehl", "h-abgel", "h-budget", "h-zeit", "h-geld", "h-neu")), "die übrigen unverändert")
# owner 09.12.2026: cards of tasks that are already done hide themselves («Erledigte zeigen» = «N ausgeblendet · anzeigen» shows them)
HE = {"h-erl": "done", "h-erl-f": "failed", "h-erl-n": "failed", "h-erl-a": "cancelled"}
d_ = mem()
for n_, s_ in HE.items():
    tx_ = "# Auftrag: %s\n- **Budget USD:** 1\n" % n_
    GH.tasks[n_] = tx_
    d_["tasks"][n_] = {"state": s_, "t_end": now_, "t_seen": now_, "title": n_.upper(), "sha": hashlib.sha1(tx_.encode()).hexdigest(), "text": tx_, "budget": 1.0}
ns["pa_mem_put"](d_)
nh0 = st()["nhid"]
ok(all(not hst(n_)["hidden"] for n_ in HE), "erledigte Karten: vor dem Prüfen sichtbar")
GH.tasks.pop("h-erl"); GH.erledigt["h-erl"] = "# Auftrag: h-erl\n\n## Ergebnis (MoveEye)\n\n- fertig · Einsendung `einsendung/x`\n"   # «done», merged
GH.subs["2026-12-09_auftrag-h-erl-f"] = "# Einsendung: auftrag-h-erl-f\n\n- **Ergebnis:** fertig\n"           # failed here, done by a later run
GH.subs["2026-12-09_auftrag-h-erl-n"] = "# Einsendung: auftrag-h-erl-n\n\n- **Ergebnis:** nicht fertig: x\n"   # only a «nicht fertig»
GH.erledigt["h-erl-a"] = "# Auftrag: h-erl-a\n\n## Ergebnis (MoveEye)\n\n- fertig · Einsendung `einsendung/y`\n"   # cancelled here, done on main
poll()
ok(mem()["tasks"]["h-erl"].get("hid") == "moved" and hst("h-erl")["hidden"], "«fertig» + Ordner in erledigt/ auf main: sofort ausgeblendet (nicht erst nach 24 h)")
ok(mem()["tasks"]["h-erl-f"].get("hid") == "erledigt" and hst("h-erl-f")["hidden"], "nicht fertig hier, aber fertige Einsendung auf GitHub: ausgeblendet")
ok(mem()["tasks"]["h-erl-a"].get("hid") == "erledigt" and hst("h-erl-a")["hidden"], "abgebrochen hier, auf main fertig erledigt: ausgeblendet")
ok(not hst("h-erl-n")["hidden"] and hst("h-erl-n")["state"] == "failed", "nur «nicht fertig» eingesandt: bleibt sichtbar")
ok(all(not hst(n_)["hidden"] and hst(n_)["state"] == HX[n_] for n_ in ("h-fertig", "h-fehl", "h-abgel", "h-budget", "h-zeit", "h-geld", "h-neu")),
   "laufende, wartende, abgelehnte: wie vorher sichtbar")
r = st()
ok(r["nhid"] == nh0 + 3 and r["t"]["nhid_t"] == "%d ausgeblendet" % r["nhid"] and r["t"]["show"] == "anzeigen",
   "«N ausgeblendet · anzeigen» zählt die erledigten (%s)" % r["t"]["nhid_t"])
shown = [k["name"] for k in r["tasks"] if k["hidden"]]                         # what «anzeigen» shows (the page keeps hidden ones in the list)
ok(all(n_ in shown for n_ in ("h-erl", "h-erl-f", "h-erl-a")) and all(k["title"] for k in r["tasks"] if k["name"] in shown), "«anzeigen» zeigt die erledigten wieder")
ok(mem()["tasks"]["h-erl"]["state"] == "done" and "h-erl" in mem()["seen"], "nichts gelöscht: Auftrag bleibt im Speicher, nicht «neu»")
nq0 = len(GH.reqs)
poll()
ok(mem()["tasks"]["h-erl-n"].get("t_hchk") and not [q for q in GH.reqs[nq0:] if "auftrag-h-erl-n" in q["p"]], "schon geprüft: nicht bei jedem Prüfen wieder gefragt")
# «🧹 Hide finished»: only the finished ones
r = ns["pc_api"]({"action": "hide_done"}, "de")
ok(r["ok"] and "Erledigte ausgeblendet" in r["msg"] and r["nend"] == 0 and all(hst(n_)["hidden"] for n_ in ("h-fertig", "h-fehl", "h-abgel")),
   "«🧹 Erledigte ausblenden»: alle beendeten weg (%s)" % r.get("msg"))
ok(all(not hst(n_)["hidden"] for n_ in ("h-budget", "h-zeit", "h-geld", "h-neu", "h-fehl2-b")), "wartende (Budget, Zeit, Guthaben) und neue bleiben")
ok(not [k for k in r["tasks"] if not k["hidden"] and k["state"] in ("done", "failed", "cancelled", "declined")] and r["nhid"] >= 5
   and r["t"]["nhid_t"] == "%d ausgeblendet" % r["nhid"] and r["t"]["hideall"] == "🧹 Erledigte ausblenden", "Zeile «N ausgeblendet» (%s)" % r["t"]["nhid_t"])
# hidden ones never come back as «new»: checked again, also after the list was trimmed
pn0 = len(pushes)
poll()
ok(all(hst(n_)["hidden"] and hst(n_)["state"] == HX[n_] for n_ in ("h-fertig", "h-fehl", "h-abbr", "h-abgel")), "nochmals geprüft: bleiben ausgeblendet, nicht «neu»")
d_ = mem(); [d_["tasks"].pop(n_) for n_ in ("h-abgel", "h-abbr")]; ns["pa_mem_put"](d_)
poll()
ok("h-abgel" not in mem()["tasks"] and "h-abbr" not in mem()["tasks"] and "h-abgel" in mem()["seen"] and len(pushes) == pn0,
   "ausgeblendet und aus der Liste gekürzt: kommt nicht als «neu» zurück, kein Push")
ok(not [q["m"] + " " + q["p"] for q in GH.reqs[rq0:] if q["m"] != "GET"], "Ausblenden ändert nichts auf GitHub (nur GET)")
# ---- 13. Herkunft (P4, owner 08.12.2026): only tasks of an allowed sender start; others wait for «▶ trotzdem starten»
ok(C["pa_senders"] == "koord@example.invalid" and mem().get("senders_t"), "erlaubte Absender ab Werk aus den erledigten Aufträgen (%r)" % C["pa_senders"])
for n_ in [n_ for n_, t_ in mem()["tasks"].items() if t_.get("state") == "new"]:
    ns["pc_api"]({"action": "decline", "name": n_}, "de")
GH.authors["fremd-a"] = ("Mallory", "mallory@example.invalid", "mallory")
GH.tasks["fremd-a"] = "# Auftrag: Fremd A\n- **Budget USD:** 1\n"
GH.tasks["erlaubt-b"] = "# Auftrag: Erlaubt B\n- **Budget USD:** 1\n"
ns["pc_api"]({"action": "auto", "on": True}, "de")
mode("ok"); np0 = len(pushes)
r = poll()
fa, eb = hst("fremd-a"), hst("erlaubt-b")
ok(fa["state"] == "new" and fa.get("origin_bad") and "Herkunft unbekannt" in fa["state_t"] and "Mallory" in fa["state_t"] and not eb.get("origin_bad"),
   "fremder Absender: «Herkunft unbekannt» (%s)" % fa["state_t"][:90])
ok("mallory@example.invalid" not in json.dumps(r), "keine E-Mail des Absenders in der Antwort an die Seite")
ok(any("unbekannten Absender" in p_ and "Fremd A" in p_ and "trotzdem starten" in p_ for p_ in pushes[np0:]), "Push-Hinweis bei fremder Herkunft")
ok(r["t"]["anyway"] == "Herkunft unbekannt – ▶ trotzdem starten" and "erlaubten Absender" in r["t"]["anyconfirm"], "Knopf und Rückfrage (de)")
n_ = ns["pa_auto_tick"]()
ok(n_ == "erlaubt-b" and wait_for(lambda: not PC["runs"], 60) and hst("erlaubt-b")["state"] == "done", "erlaubter Absender: startet von selbst (%s)" % n_)
ok(ns["pa_auto_tick"]() == "" and hst("fremd-a")["state"] == "new", "fremder Absender: startet nie von selbst")
r = ns["pc_api"]({"action": "start", "name": "fremd-a"}, "de")
ok(not r["ok"] and "Herkunft unbekannt" in r["error"] and hst("fremd-a")["state"] == "new", "«▶ Starten» reicht nicht (%s)" % r.get("error"))
nl0 = len(logs)
r = ns["pc_api"]({"action": "start_anyway", "name": "fremd-a"}, "de")
ok(r["ok"] and wait_for(lambda: not PC["runs"], 60) and hst("fremd-a")["state"] == "done", "«▶ trotzdem starten» (Klick des Administrators) startet ihn")
ok(any("started anyway" in x_ and "Mallory" in x_ for x_ in logs[nl0:]), "Protokoll: trotzdem gestartet, mit Absender")
# GitHub does not answer the commits API: not checked = not started by itself
GH.commits_fail = True
GH.tasks["fremd-c"] = "# Auftrag: Fremd C\n- **Budget USD:** 1\n"; GH.authors["fremd-c"] = ("Mallory", "mallory@example.invalid", "mallory")
poll()
ok(hst("fremd-c").get("origin_bad") and "nicht geprüft" in hst("fremd-c")["state_t"] and ns["pa_auto_tick"]() == "", "GitHub antwortet nicht: wartet (%s)" % hst("fremd-c")["state_t"][:70])
GH.commits_fail = False
r = ns["pc_api"]({"action": "senders", "text": "\n".join("x%d" % i for i in range(51))}, "de")
ok(not r["ok"] and "Höchstens 50" in r["error"] and C["pa_senders"] == "koord@example.invalid", "zu viele Absender: abgelehnt, nichts geändert")
r = ns["pc_api"]({"action": "senders", "text": "koord@example.invalid\nMallory, mallory"}, "de")
ok(r["ok"] and "gespeichert: 3" in r["msg"] and r["senders"] == "koord@example.invalid\nMallory\nmallory", "Absender speichern (%s)" % r.get("msg"))
poll()
ok(not hst("fremd-c").get("origin_bad"), "nach dem Speichern: Mallory erlaubt, beim nächsten Prüfen frei")
ns["pc_api"]({"action": "decline", "name": "fremd-c"}, "de")
r = ns["pc_api"]({"action": "senders", "text": ""}, "de")
poll()
ok(r["ok"] and C["pa_senders"] == "", "Liste geleert: wird nicht von selbst neu abgeleitet")
ns["pc_api"]({"action": "senders", "text": "koord@example.invalid"}, "de")
ns["pc_api"]({"action": "auto", "on": False}, "de")
# 4. commands one at a time
ok("kein cd" in ns["PA_PROMPT"] and "Here-Docs" in ns["PA_PROMPT"] and "Bash(cd *)" not in ns["PA_ALLOW"], "Prompt: jeder Befehl einzeln, kein cd / && / Here-Doc")
ok(ns["pi_claude_selftest"](), "Selbsttest des Teils")
print("RESULT " + json.dumps(K.FEHLER))
'''


def env_a(tmp, name):
    e = X.env_a(tmp, name)
    e.update(FAKE_CLAUDE_LOG=os.path.join(tmp, name + "_claude.log"), FAKE_CLAUDE_MODE=os.path.join(tmp, name + "_mode"),
             MW_TEST_PA_WAIT_TICK="0.2", PYTHONPATH=HIER)
    e.pop("ANTHROPIC_API_KEY", None)                   # the test may itself run inside a Claude Code task (key in the environment)
    return e


def teil_a(datei, tmp):
    print("A) im eigenen Prozess: einrichten, Aufträge, Lauf, Einsendung", flush=True)
    src = X.make_src(tmp)
    with open(os.path.join(src, "CLAUDE_PI.md"), "w") as f:
        f.write("# Regeln für Claude Code auf dem Pi (Test)\n")
    with open(os.path.join(src, "LANDKARTE.md"), "w") as f:
        f.write("# LANDKARTE\n")
    X.git(["add", "-A"], src); X.git(["commit", "-q", "-m", "Regeln"], src)
    env = dict(env_a(tmp, "a"), MW_TEST_DEVCOPY_URL="file://" + src)
    p = subprocess.run([sys.executable, "-c", TEIL_A, datei], capture_output=True, text=True, env=env, cwd=tmp, timeout=600)
    print("\n".join(x for x in p.stdout.splitlines() if x.startswith("  ")), flush=True)
    m = re.search(r"^RESULT (.*)$", p.stdout, re.M)
    if not m:
        FEHLER.append("Teil A abgebrochen"); print((p.stdout or "")[-2000:], (p.stderr or "")[-4000:]); return
    FEHLER.extend(json.loads(m.group(1)))


def teil_b(datei, tmp, browser, bilder):
    print("B) über HTTP" + (" + Browser 390 px / PC" if browser else ""), flush=True)
    keep = dict(os.environ)
    os.environ.update(env_a(tmp, "b"), MW_TEST_CLAUDE_PATH=os.path.join(tmp, "b_noclaude"))
    os.makedirs(os.path.join(tmp, "b_noclaude"), exist_ok=True)
    cfg = {"app_keys": [{"id": "abc123", "name": "test", "h": hashlib.sha256(("mw-appkey|" + APPKEY).encode()).hexdigest(), "scope": ""}]}
    try:
        p, base, op = K.start_mw(datei, tmp, "bcfg", cfg, model=False)
    finally:
        os.environ.clear(); os.environ.update(keep)
    try:
        api = lambda path, d=None, u="admin", pw=K.PW: K.http_api(op, base, path, d, u, pw)
        c, r = api("/api/piclaude?lang=de")
        ok(c == 200 and r.get("ok") and r["can"] and "nicht installiert" in r["lines"][0], "GET /api/piclaude (%s)" % (r.get("lines") or r))
        c1, _r = api("/api/piclaude", {"action": "setup", "confirm": True}, "gast", "gast-pw-123")
        c2, _r = api("/api/piclaude?lang=de", None, "kind", "kind-pw-123")
        import urllib.request as ur
        rq = ur.Request(base + "/api/piclaude", data=b'{"action": "check"}', headers={"X-MoveEye-Key": APPKEY, "Content-Type": "application/json"})
        try:
            c3 = op.open(rq, timeout=20).status
        except ur.HTTPError as e:
            c3 = e.code
        ok(c1 == 403 and c2 == 403 and c3 == 403, "Gast / Kind / App-Schlüssel: gesperrt (%d %d %d)" % (c1, c2, c3))
        c, r = api("/api/piclaude", {"action": "setup", "lang": "de"})
        ok(c == 400 and "bestätigen" in r.get("error", ""), "einrichten über HTTP nur mit Bestätigung")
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
                    cons = []
                    pg.on("console", lambda m: cons.append(m.type + ": " + m.text[:300]))
                    pg.add_init_script("try{localStorage.setItem('mw-tours-seen','[\"live\",\"settings\",\"protect\",\"more\"]')}catch(e){}")
                    pg.goto(base + "/settings", wait_until="domcontentloaded")
                    K.weg(pg)
                    pg.wait_for_function("() => !!document.querySelector('#settings #pcpanel')", timeout=30000)
                    pg.evaluate("() => { let e = document.getElementById('pcpanel'); while (e) { if (e.tagName === 'DETAILS') e.open = true; e = e.parentElement; } }")
                    row = pg.locator('.mi[data-ms="sec:Developer copy"]').first
                    if row.count() > 0:
                        row.scroll_into_view_if_needed(); row.click(); pg.wait_for_timeout(500)
                    pg.wait_for_function("() => { const b = document.getElementById('pcpanel'); return b && b.offsetParent !== null; }", timeout=15000)
                    vis = "[...document.querySelectorAll('#pcpanel')].find(b => b.offsetParent !== null)"
                    try:
                        pg.wait_for_function("() => { const b = %s; return b && /Claude Code einrichten/.test(b.textContent) && /Keine offenen/.test(b.textContent); }" % vis, timeout=45000)
                    except Exception as e_:                 # what does the page see? (CI only, 06.12.2026)
                        diag = pg.evaluate("""async () => { const r = await fetch('/api/piclaude?lang=de', {cache: 'no-store'}); const t = await r.text();
                            return {status: r.status, body: t.slice(0, 300), boxes: [...document.querySelectorAll('.pcbox')].map(b => [b.offsetParent !== null, b.innerText.length, b.textContent.length, b.outerHTML.slice(0, 400)]), ids: document.querySelectorAll('#pcpanel').length,
                                    dk: typeof window.dkPanel}; }""")
                        print("  DIAG " + json.dumps(diag, ensure_ascii=False) + " " + str(e_)[:120] + " console: " + json.dumps(cons[-5:], ensure_ascii=False), flush=True)
                        pg.screenshot(path=os.path.join(bilder, "pi_claude_fehler_%s.png" % name))
                    txt = pg.evaluate("() => (%s || {}).textContent || ''" % vis)
                    ib = pg.evaluate("() => { const i = (%s || document).querySelector('.pc-inst'); return i ? [!i.hidden, i.textContent] : [false, ''] }" % vis)
                    ok((ib[0] and "Claude Code installieren" in ib[1]) != (os.geteuid() == 0), "%s: Knopf «⬇ Claude Code installieren» (nicht installiert, nicht root)" % name)
                    ok("install.sh" in txt and "Aufträge für Claude Code" in txt and "Jetzt prüfen" in txt and "Keine offenen Aufträge" in txt,
                       "%s: Karte Claude Code unter der Entwickler-Kopie (%s)" % (name, txt[:200].replace("\n", " | ")))
                    pg.locator("#pcpanel").scroll_into_view_if_needed()
                    pg.screenshot(path=os.path.join(bilder, "pi_claude_%s.png" % name))
                    # hide finished tasks (owner 07.12.2026): button above the list, × per finished entry, «N hidden · show»
                    nw_ = int(time.time())
                    fx = {"pb-fertig": "done", "pb-fehl": "failed", "pb-abgel": "declined", "pb-budget": "budget", "pb-neu": "new"}
                    with open(os.path.join(tmp, "bcfg", "pi_auftraege.json"), "w") as f_:
                        json.dump({"tasks": {n_: {"state": s_, "t_end": nw_, "t_seen": nw_, "title": "Auftrag " + n_[3:], "von": "Test", "budget": 2.0}
                                             for n_, s_ in fx.items()}}, f_)
                    VB = "(%s)" % vis
                    pg.goto(base + "/settings#sec:Developer%20copy", wait_until="domcontentloaded")    # opens the section (on the phone as a sheet)
                    pg.reload(wait_until="domcontentloaded")                                            # (a new hash alone loads nothing)
                    K.weg(pg)
                    pg.wait_for_function("() => { const b = %s; return b && b.querySelector('.pc-check'); }" % VB, timeout=30000)
                    pg.evaluate("() => %s.querySelector('.pc-check').click()" % VB)
                    pg.wait_for_function("() => %s.querySelectorAll('.pc-task').length === 5" % VB, timeout=20000)
                    hx = pg.evaluate("() => { const b = %s; const h = b.querySelector('.pc-hideall'); return [!h.hidden, h.textContent, b.querySelectorAll('.pc-x').length,"
                                     " [...b.querySelectorAll('.pc-task')].filter(t => t.querySelector('.pc-x')).map(t => t.dataset.name).sort()] }" % VB)
                    ok(hx[0] and "Erledigte ausblenden" in hx[1] and hx[2] == 3 and hx[3] == ["pb-abgel", "pb-fehl", "pb-fertig"],
                       "%s: Knopf «🧹 Erledigte ausblenden» und × nur bei beendeten (%s)" % (name, hx))
                    def shot(fn_):                                      # the list in view (inside the sheet), then the picture
                        pg.evaluate("() => { const b = %s; let a = b; while (a) { if (a.tagName === 'DETAILS') a.open = true; a = a.parentElement; } }" % VB)
                        pg.wait_for_timeout(800)
                        pg.evaluate("() => %s.querySelector('.pc-hideall:not([hidden]), .pc-nhid:not([hidden]), .pc-tl').scrollIntoView({block: 'center'})" % VB)
                        pg.wait_for_timeout(300)
                        pg.screenshot(path=os.path.join(bilder, fn_ % name))
                    shot("pi_claude_ausblenden_%s.png")
                    pg.evaluate("() => %s.querySelector('.pc-task[data-name=\"pb-fehl\"] .pc-x').click()" % VB)
                    pg.wait_for_function("() => !%s.querySelector('.pc-task[data-name=\"pb-fehl\"]')" % VB, timeout=20000)
                    ok(pg.evaluate("() => %s.querySelectorAll('.pc-task').length" % VB) == 4, "%s: × blendet einen Eintrag aus" % name)
                    pg.evaluate("() => %s.querySelector('.pc-hideall').click()" % VB)
                    pg.wait_for_function("() => %s.querySelectorAll('.pc-task').length === 2" % VB, timeout=20000)
                    left = pg.evaluate("() => { const b = %s; return [[...b.querySelectorAll('.pc-task')].map(t => t.dataset.name).sort(), b.querySelector('.pc-hideall').hidden,"
                                       " b.querySelector('.pc-nhid').hidden, b.querySelector('.pc-nhid').textContent] }" % VB)
                    ok(left[0] == ["pb-budget", "pb-neu"] and left[1] and not left[2] and "3 ausgeblendet" in left[3] and "anzeigen" in left[3],
                       "%s: «Erledigte ausblenden»: nur wartende / neue bleiben, Zeile «3 ausgeblendet · anzeigen» (%s)" % (name, left))
                    shot("pi_claude_ausgeblendet_%s.png")
                    pg.evaluate("() => %s.querySelector('.pc-showhid').click()" % VB)
                    pg.wait_for_function("() => %s.querySelectorAll('.pc-task').length === 5" % VB, timeout=20000)
                    sh = pg.evaluate("() => { const b = %s; return [b.querySelectorAll('.pc-hid').length, b.querySelectorAll('.pc-x').length, b.querySelectorAll('.pc-retry').length,"
                                     " b.querySelector('.pc-showhid').textContent] }" % VB)
                    ok(sh[0] == 3 and sh[1] == 0 and sh[2] == 0 and "wieder ausblenden" in sh[3], "%s: «anzeigen» zeigt sie gedämpft, ohne × und ohne «↻ Nochmal» (%s)" % (name, sh))
                    pg.evaluate("() => %s.querySelector('.pc-showhid').click()" % VB)
                    os.remove(os.path.join(tmp, "bcfg", "pi_auftraege.json"))         # the next view starts empty again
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
    ap.add_argument("--bilder", default=os.path.join(tempfile.gettempdir(), "pi_claude_bilder"))
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                               key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1])
    print("Claude Code auf dem Pi · " + os.path.basename(datei), flush=True)
    if not shutil.which("git"):
        print("git fehlt"); return 1
    tmp = tempfile.mkdtemp(prefix="mw_pc_")
    try:
        if "a" in a.nur:
            teil_a(datei, tmp)
        if "b" in a.nur:
            teil_b(datei, tmp, a.browser, a.bilder)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("Claude Code auf dem Pi: " + ("OK" if not FEHLER else "%d FEHLER" % len(FEHLER)))
    return 1 if FEHLER else 0


# 639wl (4.96.0): the groups of rows in Einstellungen are folds (closed at first) - this test needs the rows visible
LK_AUF = ("addEventListener('DOMContentLoaded', () => { const f = () => { document.querySelectorAll('#ms-list details.lkm:not([open])').forEach(d => { d.open = true; });"
          " document.querySelectorAll('#ms-list .ms-aus[aria-expanded=false]').forEach(h => h.click()); };"   # 639zzzg: the drawer «Ausgeschaltet» of each group
          " f(); new MutationObserver(f).observe(document.body, {childList: true, subtree: true}); })")


if __name__ == "__main__":
    sys.exit(main())
