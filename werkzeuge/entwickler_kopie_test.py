#!/usr/bin/env python3
"""Test «Entwickler-Kopie» (Teil 639zzzzzzzt): git clone des Repositorys für Claude Code, Auffrischen ohne Überschreiben.

Nie GitHub: das Repository ist ein lokales Ersatz-Repository (file://, MW_TEST_DEVCOPY_URL), git darf nur «file»
(GIT_ALLOW_PROTOCOL), git wird nur in MW_TEST_DEVCOPY_PATH gesucht (ein Ordner mit einem Link auf das echte git, für «git fehlt»
leer). HOME ist ein eigener Ordner.

  A) im eigenen Prozess: Pfad-Prüfung (Ausbruch, versteckt, Programm / Daten, fremde Dateien), git fehlt, Host, Alarm, zu wenig
     Platz; Anlegen (flach, Stand, «eigene Änderungen: 0»), «main ist neuer» (ls-remote, höchstens 1× pro Stunde), Auffrischen
     sauber (ff), mit eigenen Änderungen (nichts überschrieben, Frage), Behalten / Später / Sichern und auffrischen (Zweig
     sicherung-…, nichts verloren), eigene Commits; nach einem Update von MoveEye: sauber -> von selbst frisch, mit Änderungen ->
     Frage + Push, nichts angefasst, einmal pro Version.
  B) über HTTP (+ --browser): Rechte (Gast / Kind / App-Schlüssel 403), Anlegen über /api/devcopy, Karte unter
     Einstellungen › System (Handy 390 px + PC), Balken oben bei offener Frage, keine JS-Fehler.

  python3 werkzeuge/entwickler_kopie_test.py [--datei X.py] [--browser] [--bilder ORDNER]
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

FEHLER = K.FEHLER
ok = K.ok
APPKEY = "me_dktest_0123456789abcdef"
GENV = dict(GIT_AUTHOR_NAME="Test", GIT_AUTHOR_EMAIL="t@example.invalid", GIT_COMMITTER_NAME="Test", GIT_COMMITTER_EMAIL="t@example.invalid",
            GIT_CONFIG_NOSYSTEM="1", GIT_TERMINAL_PROMPT="0")


def git(args, cwd):
    e = dict(os.environ, **GENV)
    r = subprocess.run(["git"] + args, cwd=cwd, capture_output=True, text=True, env=e)
    if r.returncode != 0:
        raise RuntimeError("git %s: %s" % (args, r.stderr))
    return r.stdout.strip()


def make_src(tmp):
    """the stand-in for GitHub: a repository with a branch main and a few commits"""
    src = os.path.join(tmp, "src")
    os.makedirs(src)
    git(["init", "-q", "-b", "main"], src)
    for i in range(3):
        with open(os.path.join(src, "LIESMICH.md"), "a") as f:
            f.write("Zeile %d\n" % i)
        os.makedirs(os.path.join(src, "quelle"), exist_ok=True)
        with open(os.path.join(src, "quelle", "teil_%d.py" % i), "w") as f:
            f.write("print(%d)\n" % i)
        git(["add", "-A"], src); git(["commit", "-q", "-m", "Stand %d" % i], src)
    return src


def make_bin(d, with_git=True):
    os.makedirs(d, exist_ok=True)
    if with_git:
        os.symlink(shutil.which("git"), os.path.join(d, "git"))
    return d


TOKEN = "github_pat_TESTGEHEIM_1234567890abcdef"
READ = "github_pat_NURLESEN_0987654321fedcba"


class FakeGitHub:
    """a stand-in for api.github.com (Git Data API): refs, commits, blobs, trees; records every request"""
    def __init__(self):
        import http.server, threading as th
        me = self
        self.reqs, self.blobs, self.trees, self.commits = [], {}, {}, {}
        self.refs = {"heads/main": "c0ffee0000000000000000000000000000000001", "heads/einsendung/schon-da": "c0ffee01"}
        self.commits["c0ffee0000000000000000000000000000000001"] = {"tree": {"sha": "t0"}}
        self.contents = set()
        self.mode = "ok"
        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a): pass
            def _send(self, code, obj):
                b = json.dumps(obj).encode(); self.send_response(code); self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
            def _do(self, method):
                n = int(self.headers.get("Content-Length") or 0)
                body = json.loads(self.rfile.read(n)) if n else None
                me.reqs.append({"m": method, "p": self.path, "auth": self.headers.get("Authorization"), "body": body})
                if self.headers.get("Authorization") not in ("Bearer " + TOKEN, "Bearer " + READ) or me.mode == "401":
                    return self._send(401, {"message": "Bad credentials"})
                if method != "GET" and self.headers.get("Authorization") == "Bearer " + READ:
                    return self._send(403, {"message": "Resource not accessible by personal access token"})
                pre = "/repos/DonElektro/MotionWatch"
                if not self.path.startswith(pre):
                    return self._send(404, {})
                p_ = self.path[len(pre):]
                if method == "GET" and p_ == "":
                    return self._send(200, {"full_name": "DonElektro/MotionWatch", "permissions": {"push": me.mode != "readonly"}})
                if method == "GET" and p_.startswith("/git/ref/"):
                    r = p_[len("/git/ref/"):]
                    return self._send(200, {"object": {"sha": me.refs[r]}}) if r in me.refs else self._send(404, {})
                if method == "GET" and p_.startswith("/contents/"):
                    return self._send(200 if p_.split("?")[0][len("/contents/"):] in me.contents else 404, {})
                if method == "GET" and p_.startswith("/git/commits/"):
                    c = me.commits.get(p_[len("/git/commits/"):])
                    return self._send(200, c) if c else self._send(404, {})
                if method == "POST" and p_ == "/git/blobs":
                    sha = "b%d" % len(me.blobs); me.blobs[sha] = base64.b64decode(body["content"]); return self._send(201, {"sha": sha})
                if method == "POST" and p_ == "/git/trees":
                    sha = "t%d" % (len(me.trees) + 1); me.trees[sha] = body; return self._send(201, {"sha": sha})
                if method == "POST" and p_ == "/git/commits":
                    sha = "k%d" % len(me.commits); me.commits[sha] = body; return self._send(201, {"sha": sha})
                if method == "POST" and p_ == "/git/refs":
                    r = body["ref"][len("refs/"):]
                    if r in me.refs:
                        return self._send(422, {"message": "Reference already exists"})
                    me.refs[r] = body["sha"]; return self._send(201, {"ref": body["ref"]})
                return self._send(405, {})
            def do_GET(self): self._do("GET")
            def do_POST(self): self._do("POST")
            def do_PATCH(self): self._do("PATCH")
            def do_PUT(self): self._do("PUT")
            def do_DELETE(self): self._do("DELETE")
        self.httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.url = "http://127.0.0.1:%d" % self.httpd.server_address[1]
        th.Thread(target=self.httpd.serve_forever, daemon=True).start()


TEIL_C = r'''
import json, os, sys, time, base64
sys.path.insert(0, os.environ["KI_HIER"])
import ki_test as K
import entwickler_kopie_test as X
src = open(sys.argv[1], encoding="utf-8").read()
i = src.rfind('\nif __name__ == "__main__":')
ns = {"__name__": "mw_dk_c", "__file__": os.path.abspath(sys.argv[1])}
exec(compile(src[:i], sys.argv[1], "exec"), ns)
ok = K.ok
C, DK = ns["CFG"], ns["DK"]
HOME = os.environ["HOME"]
GH = X.FakeGitHub()
TOKEN = X.TOKEN
os.environ["MW_TEST_GH_API"] = GH.url
logs = []
_lg = ns["log_event"]
def lg(kind, text):
    logs.append(str(text)); return _lg(kind, text)
ns["log_event"] = lg
ns["hp_quiet"] = lambda: True
pushes = []
ns["dk_push"] = lambda t: pushes.append(t) or True
C["lang"] = "de"
COPY = os.path.join(HOME, "Desktop", "Claude", "MotionWatch")
ns["dk_start"]("create", wait=True)
ok(os.path.isdir(os.path.join(COPY, ".git")), "Kopie für das Einsenden angelegt")
g = lambda a: X.git(a, COPY)
open(os.path.join(COPY, "LIESMICH.md"), "a").write("MEINE ÄNDERUNG\n")
os.makedirs(os.path.join(COPY, "games", "neu"), exist_ok=True)
open(os.path.join(COPY, "games", "neu", "spiel.html"), "w").write("<p>neu</p>\n")
os.remove(os.path.join(COPY, "quelle", "teil_0.py"))
before = g(["status", "--porcelain"]), g(["rev-parse", "HEAD"]), g(["branch", "-a"])
r = ns["dk_api"]({"action": "changes"}, "de")
ch = {c["path"]: c["st"] for c in r.get("changes") or []}
ok(ch == {"LIESMICH.md": "changed", "games/neu/spiel.html": "new", "quelle/teil_0.py": "deleted"}, "Dateiliste gegen die Grundlage: %s" % ch)
FILES = ["LIESMICH.md", "games/neu/spiel.html", "quelle/teil_0.py"]
SUB = {"action": "submit", "name": "Mein Schach!", "what": "Tasten grösser", "wish": "so übernehmen", "files": FILES, "push": True}
# no key
r = ns["dk_api"](dict(SUB), "de")
ok(not r["ok"] and "Noch kein GitHub-Schlüssel" in r["error"] and not GH.reqs, "ohne Schlüssel: freundlich, nichts gesendet (%s)" % r.get("error"))
# the key of the updates: only after a click, the write test tells «only read»
C["update_token"] = X.READ
s = ns["dk_state"]("de", check=False)
ok(s["token_update"] and not s["token_set"] and not C["devcopy_gh_token"], "Update-Schlüssel da: nur angeboten, nicht still übernommen")
r = ns["dk_api"]({"action": "token_use_update"}, "de")
ok(r["ok"] and r["token_set"] and not r["token_update"] and C["devcopy_gh_token"] == X.READ, "nach Klick übernommen")
r = ns["dk_api"]({"action": "token_test"}, "de")
ok(not r["ok"] and "darf nur lesen" in r["error"], "Schlüssel testen: nur Lesen klar gemeldet (%s)" % r.get("error"))
ok(X.READ not in json.dumps(logs) + json.dumps(r) and "NURLESEN" not in json.dumps(ns["dk_state"]("de")), "Update-Schlüssel nie im Protokoll / in Antworten")
ok(not any(q["p"].endswith("/git/refs") for q in GH.reqs), "Schreibtest legt keinen Zweig an")
C["update_token"] = ""; C["devcopy_gh_token"] = ""
r = ns["dk_api"]({"action": "token", "token": "falsch mit leerzeichen"}, "de")
ok(not r["ok"] and not C["devcopy_gh_token"], "Unsinn als Schlüssel abgelehnt")
# wrong key -> 401
ns["dk_api"]({"action": "token", "token": "github_pat_FALSCH"}, "de")
r = ns["dk_api"]({"action": "token_test"}, "de")
ok(not r["ok"] and "nimmt den Schlüssel nicht an" in r["error"], "Schlüssel testen: 401 freundlich (%s)" % r.get("error"))
nq = len(GH.reqs)
r = ns["dk_api"](dict(SUB), "de"); t0 = time.time()
while DK["busy"] and time.time() - t0 < 30: time.sleep(0.05)
s = ns["dk_state"]("de", check=False)
ok("nimmt den Schlüssel nicht an" in s["err"] and not any(q["m"] == "POST" for q in GH.reqs[nq:]), "Einsenden mit falschem Schlüssel: freundlich, nichts angelegt (%s)" % s["err"])
# right key
r = ns["dk_api"]({"action": "token", "token": TOKEN}, "de")
ok(r["ok"] and r["token_set"] and TOKEN not in json.dumps(r), "Schlüssel gespeichert, nie in der Antwort")
r = ns["dk_api"]({"action": "token_test"}, "de")
ok(r["ok"] and r["msg"] == "Der Schlüssel funktioniert.", "Schlüssel testen: ok")
# name already taken (branch exists)
GH.refs["heads/einsendung/" + time.strftime("%Y-%m-%d") + "_schon-da"] = "x"
r = ns["dk_api"](dict(SUB, name="schon da"), "de"); t0 = time.time()
while DK["busy"] and time.time() - t0 < 30: time.sleep(0.05)
s = ns["dk_state"]("de", check=False)
ok("schon vergeben" in s["err"] and not any(q["p"].endswith("/git/refs") for q in GH.reqs), "Name schon vergeben: freundlich (%s)" % s["err"])
# success
n0 = len(GH.reqs)
r = ns["dk_api"](dict(SUB), "de"); t0 = time.time()
while DK["busy"] and time.time() - t0 < 30: time.sleep(0.05)
s = ns["dk_state"]("de", check=False)
folder = time.strftime("%Y-%m-%d") + "_mein-schach"
ref = "heads/einsendung/" + folder
ok(ref in GH.refs and s["msg"].startswith("Gesendet: Zweig «einsendung/" + folder) and s["link"].endswith("/tree/einsendung/" + folder), "Zweig einsendung/%s angelegt (%s)" % (folder, s["msg"] or s["err"]))
mine = GH.reqs[n0:]
tree = [q["body"] for q in mine if q["p"].endswith("/git/trees")][-1]
paths = sorted(x["path"] for x in tree["tree"])
ok(paths == sorted(["eingang/%s/LIESMICH.md" % folder, "eingang/%s/games/neu/spiel.html" % folder, "eingang/%s/notiz.md" % folder]), "nur Dateien unter eingang/%s/ (%s)" % (folder, paths))
com = [q["body"] for q in mine if q["p"].endswith("/git/commits") and q["m"] == "POST"][-1]
ok(com["parents"] == [GH.refs["heads/main"]] and GH.refs["heads/main"] == "c0ffee0000000000000000000000000000000001", "ab main, main unverändert")
refs_made = [q["body"]["ref"] for q in GH.reqs if q["p"].endswith("/git/refs")]
ok(all(x.startswith("refs/heads/einsendung/") for x in refs_made) and not any(q["m"] in ("PATCH", "PUT", "DELETE") for q in GH.reqs), "nie main, nie ein bestehender Zweig (%s)" % refs_made)
blobs = {x["path"]: GH.blobs[x["sha"]] for x in tree["tree"]}
nz = blobs["eingang/%s/notiz.md" % folder].decode()
ok(nz.startswith("# Einsendung: mein-schach") and "- **Grundlage:** MoveEye " + ns["APP_VERSION"] in nz and "Tasten grösser" in nz and "so übernehmen" in nz
   and "`games/neu/spiel.html`" in nz and "quelle/teil_0.py` (gelöscht" in nz, "notiz.md wie die Vorlage, mit Grundlage und Dateiliste")
ok(b"MEINE \xc3\x84NDERUNG" in blobs["eingang/%s/LIESMICH.md" % folder], "Inhalt der geänderten Datei")
ok((g(["status", "--porcelain"]), g(["rev-parse", "HEAD"]), g(["branch", "-a"])) == before, "die Kopie bleibt unverändert")
ok(len(pushes) == 1 and "einsendung/" + folder in pushes[0], "Push an den Besitzer (gewählt)")
ok(any("submission sent: branch einsendung/" + folder in x for x in logs), "Protokoll")
alltxt = json.dumps(logs) + json.dumps(pushes) + json.dumps(ns["dk_state"]("de"))
ok(TOKEN not in alltxt and "TESTGEHEIM" not in alltxt, "Schlüssel nie im Protokoll / Push / Zustand")
ok("devcopy_gh_token" in ns["USER_SETTINGS_DENY"] and "devcopy_gh_token" in ns["APPKEY_DENY_KEYS"] and "devcopy_gh_token" in ns["LOCK_DENY_KEYS"], "Schlüssel nur für den Administrator")
r = ns["dk_api"](dict(SUB, name="///"), "de")
ok(not r["ok"] and "kurzen Namen" in r["error"], "leerer Name abgelehnt")
r = ns["dk_api"](dict(SUB, name="x", files=["../../etc/passwd", "/etc/passwd"]), "de")
ok(not r["ok"] and "Mindestens eine Datei" in r["error"], "nur Dateien aus der Liste (kein Ausbruch)")
print("RESULT " + json.dumps(K.FEHLER))
'''


def teil_c(datei, tmp):
    print("C) Einsenden über eine nachgestellte GitHub-API", flush=True)
    src = os.path.join(tmp, "src")
    if not os.path.isdir(src):
        make_src(tmp)
    env = dict(env_a(tmp, "c"), MW_TEST_DEVCOPY_URL="file://" + src)
    p = subprocess.run([sys.executable, "-c", TEIL_C, datei], capture_output=True, text=True, env=env, cwd=tmp, timeout=600)
    print("\n".join(x for x in p.stdout.splitlines() if x.startswith("  ")), flush=True)
    m = re.search(r"^RESULT (.*)$", p.stdout, re.M)
    if not m:
        FEHLER.append("Teil C abgebrochen"); print((p.stdout or "")[-2000:], (p.stderr or "")[-4000:]); return
    FEHLER.extend(json.loads(m.group(1)))


TEIL_A = r'''
import json, os, sys, time, subprocess
sys.path.insert(0, os.environ["KI_HIER"])
import ki_test as K
import entwickler_kopie_test as X
src = open(sys.argv[1], encoding="utf-8").read()
i = src.rfind('\nif __name__ == "__main__":')
ns = {"__name__": "mw_dk_a", "__file__": os.path.abspath(sys.argv[1])}
exec(compile(src[:i], sys.argv[1], "exec"), ns)
ok = K.ok
C, DK = ns["CFG"], ns["DK"]
SRC = os.environ["DK_SRC"]
HOME = os.environ["HOME"]
logs = []
_lg = ns["log_event"]
def lg(kind, text):
    logs.append(str(text)); return _lg(kind, text)
ns["log_event"] = lg
QUIET = {"alarm": False}
ns["hp_quiet"] = lambda: not QUIET.get("alarm")
pushes = []
ns["dk_push"] = lambda t: pushes.append(t) or True
C["lang"] = "de"
T = lambda p: os.path.join(HOME, p)
def wait():
    t0 = time.time()
    while (DK["busy"] or DK["rbusy"]) and time.time() - t0 < 60:
        time.sleep(0.05)
def st():
    return ns["dk_state"]("de", check=False)
def g(args, cwd):
    return X.git(args, cwd)

# ---- 1. the folder: strict
chk = ns["dk_check_dir"]
for bad, why in (("", "Pfad"), ("relativ/x", "Pfad"), ("/etc/mw", "Home"), ("/tmp/mw", "Home"), ("~", "Home"), ("~/../x", "Home"),
                 ("~/a/../../x", "Home"), ("~/.ssh/mw", "versteckt"), ("~/.config/motionwatch/x", "versteckt"), ("~/Desktop/.x/mw", "versteckt"),
                 ("~/x\ty", "Pfad")):
    p_, w_ = chk(bad)
    ok(not p_ and w_, "Pfad abgelehnt: %r (%s)" % (bad, w_))
os.makedirs(T("Desktop"), exist_ok=True)
os.symlink("/etc", T("Desktop/ausbruch"))
ok(chk("~/Desktop/ausbruch/mw")[1] == "Folder: only inside your home folder", "Verknüpfung aus dem Home hinaus: abgelehnt")
dd = ns["DATA_DIR"]
ns["DATA_DIR"] = T("mwdaten")
ok("never the folder" in chk("~/mwdaten/kopie")[1] and "never the folder" in chk("~/mwdaten")[1], "DATA_DIR (und darin) abgelehnt")
ns["DATA_DIR"] = dd
ok(chk("~/Desktop/Claude/MotionWatch") == (os.path.realpath(T("Desktop/Claude/MotionWatch")), ""), "Standard ~/Desktop/Claude/MotionWatch erlaubt")
os.makedirs(T("Desktop/voll"), exist_ok=True); open(T("Desktop/voll/x.txt"), "w").write("x")
C["devcopy_dir"] = "~/Desktop/voll"
s_, w_ = ns["dk_start"]("create")
ok(not s_ and "other files" in w_ and open(T("Desktop/voll/x.txt")).read() == "x", "Ordner mit fremden Dateien: nichts angelegt (%s)" % w_)
r = ns["dk_api"]({"action": "dir", "dir": "/etc/mw"}, "de")
ok(not r["ok"] and "Home" in r["error"] and C["devcopy_dir"] == "~/Desktop/voll", "Ordner speichern: Ausbruch abgelehnt, Einstellung bleibt (%s)" % r.get("error"))
r = ns["dk_api"]({"action": "dir", "dir": "~/Desktop/Claude/MotionWatch"}, "de")
ok(r["ok"] and C["devcopy_dir"] == "~/Desktop/Claude/MotionWatch", "Ordner gespeichert")
COPY = T("Desktop/Claude/MotionWatch")

# ---- 2. git missing, host, alarm, space
B = os.environ["MW_TEST_DEVCOPY_PATH"]
os.environ["MW_TEST_DEVCOPY_PATH"] = os.environ["DK_LEER"]
s_, w_ = ns["dk_start"]("create"); s = st()
ok(not s_ and "sudo apt install git" in w_ and not s["can"] and "sudo apt install git" in s["lines"][0], "git fehlt: freundliche Meldung (%s)" % s["lines"][0])
os.environ["MW_TEST_DEVCOPY_PATH"] = B
ns["HOST"]["on"] = True
s_, w_ = ns["dk_start"]("create"); s = st()
ok(not s_ and "web space" in w_ and "Webspace" in s["lines"][0] and not s["can"], "Host: nur Hinweis")
ns["HOST"]["on"] = False
QUIET["alarm"] = True
s_, w_ = ns["dk_start"]("create"); ok(not s_ and "alarm" in w_, "nie während eines Alarms")
QUIET["alarm"] = False
fr = ns["dk_free"]; ns["dk_free"] = lambda p: 1024 ** 3
r = ns["dk_api"]({"action": "create"}, "de")
ok(not r["ok"] and "Zu wenig freier Platz" in r["error"] and not os.path.exists(COPY), "zu wenig Platz: nichts angelegt (%s)" % r["error"])
ns["dk_free"] = fr
ok(not os.path.exists(COPY) and not any(".unfertig" in n for n in os.listdir(T("Desktop"))), "nichts liegen geblieben")

# ---- 3. create
ns["DK_DEPTH"] = 2
s_, w_ = ns["dk_start"]("create", wait=True)
s = st()
head = g(["rev-parse", "HEAD"], SRC)
ok(s_ and s["exists"] and g(["rev-parse", "HEAD"], COPY) == head and s["short"] == head[:len(s["short"])], "Kopie angelegt, Stand = Quelle (%s)" % (DK["err"] or s["msg"]))
ok(g(["rev-parse", "--is-shallow-repository"], COPY) == "true", "flach (--depth)")
ok("eigene Änderungen: 0 Dateien" in s["lines"] and any(x.startswith("Stand: ") for x in s["lines"]) and s["msg"].startswith("Kopie angelegt"), "Anzeige: Pfad, Stand, eigene Änderungen (%s)" % s["lines"])
ok(s["cmd"] == "cd ~/Desktop/Claude/MotionWatch && claude", "Hinweis Claude Code: %s" % s["cmd"])
ok(any("Developer copy created" in x for x in logs), "Protokoll: angelegt")
s_, w_ = ns["dk_start"]("create"); ok(not s_ and "already there" in w_, "zweimal anlegen: Hinweis")
ok(not any(".unfertig" in n for n in os.listdir(T("Desktop/Claude"))), "kein halber Ordner")

# ---- 4. «main is newer»: ls-remote at most once an hour
open(os.path.join(SRC, "neu.txt"), "w").write("neu\n"); g(["add", "-A"], SRC); g(["commit", "-q", "-m", "neu"], SRC)
ok(not ns["dk_remote_tick"](wait=True) and not st()["newer"], "nach dem Anlegen: innert einer Stunde nicht nochmals gefragt")
DK["rt"] = 0.0
ok(ns["dk_remote_tick"](wait=True) and st()["newer"] and any("neuer als die Kopie" in x for x in st()["lines"]), "main neuer: Hinweis")
ok(not ns["dk_remote_tick"](wait=True), "höchstens 1× pro Stunde")

# ---- 5. refresh clean
s_, _w = ns["dk_start"]("refresh", wait=True); s = st()
ok(s_ and os.path.exists(os.path.join(COPY, "neu.txt")) and not s["newer"] and s["msg"].startswith("Kopie aufgefrischt"), "Auffrischen sauber: ff (%s)" % (s["msg"] or s["err"]))

# ---- 6. own changes: nothing overwritten, the question
open(os.path.join(COPY, "LIESMICH.md"), "a").write("MEINE ZEILE\n")
open(os.path.join(COPY, "eigen.txt"), "w").write("eigen\n")
open(os.path.join(SRC, "neu2.txt"), "w").write("neu2\n"); g(["add", "-A"], SRC); g(["commit", "-q", "-m", "neu2"], SRC)
h0 = g(["rev-parse", "HEAD"], COPY)
ns["dk_start"]("refresh", wait=True); s = st()
ok("Du hast eigene Änderungen (2 Dateien) – nicht überschrieben." == s["err"] and "MEINE ZEILE" in open(os.path.join(COPY, "LIESMICH.md")).read()
   and os.path.exists(os.path.join(COPY, "eigen.txt")) and g(["rev-parse", "HEAD"], COPY) == h0 and not os.path.exists(os.path.join(COPY, "neu2.txt")),
   "eigene Änderungen: nichts überschrieben (%s)" % s["err"])
ok(s["ask"] and "Was soll geschehen" in s["ask_text"] and "eigene Änderungen: 2 Dateien" in s["lines"], "Frage mit Anzahl")
ok(not pushes, "von Hand: kein Push")
# «later» hides it (24 h), «keep» closes it
ns["dk_choice"]("later"); ok(not st()["ask"] and ns["dk_mem"]()["ask"].get("later"), "Später fragen: versteckt")
ok(ns["dk_ask"](time.time() + 25 * 3600), "nach 24 h wieder da")
ns["dk_choice"]("keep"); ok(not st()["ask"] and "MEINE ZEILE" in open(os.path.join(COPY, "LIESMICH.md")).read(), "Behalten: Frage weg, Änderungen bleiben")

# ---- 7. save own changes and refresh: branch sicherung-…, nothing lost
ns["dk_start"]("refresh", wait=True)
ok(st()["ask"], "wieder gefragt")
s_, _w = ns["dk_choice"]("backup"); wait(); s = st()
br = [b.strip("* ").strip() for b in g(["branch", "--list", "sicherung-*"], COPY).splitlines()]
ok(s_ and len(br) == 1 and g(["rev-parse", "--abbrev-ref", "HEAD"], COPY) == "main" and os.path.exists(os.path.join(COPY, "neu2.txt")) and not s["ask"],
   "Sichern und auffrischen: Zweig %s, main frisch (%s)" % (br, s["msg"] or s["err"]))
saved = g(["show", br[0] + ":LIESMICH.md"], COPY) if br else ""
ok("MEINE ZEILE" in saved and "eigen" in (g(["show", br[0] + ":eigen.txt"], COPY) if br else ""), "nichts verloren: beide Dateien im Sicherungszweig")
ok("MEINE ZEILE" not in open(os.path.join(COPY, "LIESMICH.md")).read() and st()["dirty"] == 0 and "Zweig «sicherung-" in s["msg"], "main sauber, Meldung nennt den Zweig")

# ---- 8. own commits on main: not overwritten; backup keeps them
open(os.path.join(COPY, "commit.txt"), "w").write("c\n"); g(["add", "-A"], COPY); g(["commit", "-q", "-m", "mein commit"], COPY)
open(os.path.join(SRC, "neu3.txt"), "w").write("neu3\n"); g(["add", "-A"], SRC); g(["commit", "-q", "-m", "neu3"], SRC)
mine = g(["rev-parse", "HEAD"], COPY)
ns["dk_start"]("refresh", wait=True); s = st()
ok("eigene Commits" in s["err"] and g(["rev-parse", "HEAD"], COPY) == mine and s["ask"], "eigene Commits: nichts überschrieben, Frage (%s)" % s["err"])
ns["dk_choice"]("backup"); wait()
br2 = [b.strip("* ").strip() for b in g(["branch", "--list", "sicherung-*"], COPY).splitlines()]
ok(os.path.exists(os.path.join(COPY, "neu3.txt")) and not os.path.exists(os.path.join(COPY, "commit.txt")) and
   any(b.strip("* ").strip().startswith("sicherung-") for b in g(["branch", "--contains", mine], COPY).splitlines()), "Sichern: mein Commit im Sicherungszweig, main = Quelle")

# ---- 9. after an update of MoveEye: clean -> refreshed by itself
ns["dk_mem_set"](ver="0.0.1")
open(os.path.join(SRC, "neu4.txt"), "w").write("neu4\n"); g(["add", "-A"], SRC); g(["commit", "-q", "-m", "neu4"], SRC)
QUIET["alarm"] = True
ok(ns["dk_auto_due"]() and ns["dk_auto_tick"]() == "", "nach dem Update fällig, wartet während eines Alarms")
QUIET["alarm"] = False
r = ns["dk_auto_tick"]()
ok(r == "ok" and os.path.exists(os.path.join(COPY, "neu4.txt")) and ns["dk_mem"]()["ver"] == ns["APP_VERSION"] and any("(after the update)" in x for x in logs),
   "neue Version, Kopie sauber: von selbst aufgefrischt + Protokoll (%s)" % r)
ok(not ns["dk_auto_due"]() and ns["dk_auto_tick"]() == "not needed", "einmal pro Version")
# with own changes -> the question + push, nothing touched
ns["dk_mem_set"](ver="0.0.2")
open(os.path.join(COPY, "LIESMICH.md"), "a").write("NACH DEM UPDATE\n")
open(os.path.join(SRC, "neu5.txt"), "w").write("neu5\n"); g(["add", "-A"], SRC); g(["commit", "-q", "-m", "neu5"], SRC)
h1 = g(["rev-parse", "HEAD"], COPY)
r = ns["dk_auto_tick"]()
ok(r == "asked" and g(["rev-parse", "HEAD"], COPY) == h1 and "NACH DEM UPDATE" in open(os.path.join(COPY, "LIESMICH.md")).read() and not os.path.exists(os.path.join(COPY, "neu5.txt")),
   "neue Version, eigene Änderungen: nichts angefasst (%s)" % r)
ok(len(pushes) == 1 and "1 Dateien" in pushes[0] and "Entwickler-Kopie" in pushes[0], "Push mit der Frage (%s)" % pushes)
ok(st()["ask"] and not ns["dk_auto_due"](), "Frage offen, nicht nochmals von selbst")
ns["dk_choice"]("backup"); wait()
ok(os.path.exists(os.path.join(COPY, "neu5.txt")) and any("NACH DEM UPDATE" in g(["show", b + ":LIESMICH.md"], COPY)
   for b in [b.strip("* ").strip() for b in g(["branch", "--list", "sicherung-*"], COPY).splitlines()]), "danach gesichert und frisch, nichts verloren")
# no copy: nothing to do, marked
C["devcopy_dir"] = "~/Desktop/keine"
ns["dk_mem_set"](ver="0.0.3", ask=None)
ok(ns["dk_auto_tick"]() == "not needed" and ns["dk_mem"]()["ver"] == ns["APP_VERSION"] and not os.path.exists(T("Desktop/keine")), "ohne Kopie: nichts angelegt")
C["devcopy_dir"] = "~/Desktop/Claude/MotionWatch"

# ---- 10. a different repository in the folder: never touched
other = T("Desktop/anders"); os.makedirs(other); g(["init", "-q", "-b", "main"], other)
open(os.path.join(other, "a.txt"), "w").write("a\n"); g(["add", "-A"], other); g(["commit", "-q", "-m", "a"], other)
C["devcopy_dir"] = "~/Desktop/anders"
ns["dk_start"]("refresh", wait=True)
ok("anderes git-Repository" in st()["err"] and g(["log", "--format=%s"], other) == "a", "fremdes Repository: nichts geändert")
C["devcopy_dir"] = "~/Desktop/Claude/MotionWatch"
ok(ns["dk_selftest"](), "Selbsttest des Teils")
print("RESULT " + json.dumps(K.FEHLER))
'''


def env_a(tmp, name):
    home = os.path.join(tmp, name + "_home")
    e = dict(K.env_for(tmp, os.path.join(tmp, name + "_mw")), KI_HIER=HIER, KI_TMP=tmp, HOME=home, GIT_ALLOW_PROTOCOL="file",
             MW_TEST_DEVCOPY_PATH=make_bin(os.path.join(tmp, name + "_bin")), DK_LEER=make_bin(os.path.join(tmp, name + "_leer"), False),
             GIT_CONFIG_NOSYSTEM="1", XDG_CONFIG_HOME=os.path.join(home, ".config"))
    os.makedirs(home, exist_ok=True)
    return e


def teil_a(datei, tmp):
    print("A) im eigenen Prozess: Pfade, Anlegen, Auffrischen, eigene Änderungen, nach dem Update", flush=True)
    src = make_src(tmp)
    env = dict(env_a(tmp, "a"), DK_SRC=src, MW_TEST_DEVCOPY_URL="file://" + src)
    p = subprocess.run([sys.executable, "-c", TEIL_A, datei], capture_output=True, text=True, env=env, cwd=tmp, timeout=600)
    print("\n".join(x for x in p.stdout.splitlines() if x.startswith("  ")), flush=True)
    m = re.search(r"^RESULT (.*)$", p.stdout, re.M)
    if not m:
        FEHLER.append("Teil A abgebrochen"); print((p.stdout or "")[-2000:], (p.stderr or "")[-4000:]); return
    FEHLER.extend(json.loads(m.group(1)))


def teil_b(datei, tmp, browser, bilder):
    print("B) über HTTP" + (" + Browser 390 px / PC" if browser else ""), flush=True)
    src = os.path.join(tmp, "src")
    keep = dict(os.environ)
    os.environ.update(env_a(tmp, "b"), MW_TEST_DEVCOPY_URL="file://" + src)      # K.start_mw passes os.environ on
    cfg = {"app_keys": [{"id": "abc123", "name": "test", "h": hashlib.sha256(("mw-appkey|" + APPKEY).encode()).hexdigest(), "scope": ""}]}
    try:
        p, base, op = K.start_mw(datei, tmp, "bcfg", cfg, model=False)
    finally:
        os.environ.clear(); os.environ.update(keep)
    home = os.path.join(tmp, "b_home")
    copy = os.path.join(home, "Desktop", "Claude", "MotionWatch")
    try:
        api = lambda path, d=None, u="admin", pw=K.PW: K.http_api(op, base, path, d, u, pw)
        c, r = api("/api/devcopy?lang=de")
        ok(c == 200 and r.get("ok") and r["can"] and not r["exists"] and "noch nicht angelegt" in r["lines"][0], "GET /api/devcopy: noch nicht angelegt (%s)" % r.get("lines"))
        c1, _r = api("/api/devcopy", {"action": "create"}, "gast", "gast-pw-123")
        c2, _r = api("/api/devcopy?lang=de", None, "kind", "kind-pw-123")
        import urllib.request as ur
        rq = ur.Request(base + "/api/devcopy", data=b'{"action": "create"}', headers={"X-MoveEye-Key": APPKEY, "Content-Type": "application/json"})
        try:
            c3 = op.open(rq, timeout=20).status
        except ur.HTTPError as e:
            c3 = e.code
        c4, _r = api("/api/set", {"key": "devcopy_dir", "value": "/etc"}, "gast", "gast-pw-123")
        ok(c1 == 403 and c2 == 403 and c3 == 403 and c4 in (401, 403) and not os.path.exists(copy), "Gast / Kind / App-Schlüssel: gesperrt (%d %d %d %d)" % (c1, c2, c3, c4))
        c, r = api("/api/devcopy", {"action": "dir", "dir": "~/../../etc/x", "lang": "de"})
        ok(c == 400 and "Home" in r.get("error", ""), "Pfad-Ausbruch über HTTP abgelehnt")
        c, r = api("/api/devcopy", {"action": "create", "lang": "de"})
        t0 = time.time()
        while time.time() - t0 < 60:
            c, r = api("/api/devcopy?lang=de")
            if not r.get("busy"):
                break
            time.sleep(0.3)
        ok(r.get("exists") and os.path.isdir(os.path.join(copy, ".git")) and r["msg"].startswith("Kopie angelegt"), "Anlegen über HTTP (%s)" % (r.get("msg") or r.get("err")))
        c, r = api("/api/schema?lang=de")
        secs = [s.get("id") for s in (r if isinstance(r, list) else r.get("sections") or [])] if c == 200 else []
        ok("Developer copy" in secs or c != 200, "Abschnitt im Schema des Administrators")
        if browser:
            open(os.path.join(copy, "LIESMICH.md"), "a").write("x\n")
            K.http_api(op, base, "/api/devcopy", {"action": "refresh", "lang": "de"})
            time.sleep(2)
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
                    pg.add_init_script("try{localStorage.setItem('mw-tours-seen','[\"live\",\"settings\",\"protect\",\"more\"]')}catch(e){}")
                    pg.goto(base + "/settings", wait_until="domcontentloaded")
                    K.weg(pg)
                    pg.wait_for_function("() => !!document.getElementById('dk-bar')", timeout=30000)
                    ok("eigene Änderungen" in pg.inner_text("#dk-bar"), "%s: Balken oben bei offener Frage" % name)
                    pg.wait_for_function("() => typeof window.dkPanel === 'function'", timeout=30000)
                    pg.wait_for_function("() => !!document.querySelector('#settings #dkpanel')", timeout=30000)
                    pg.wait_for_selector('.mi[data-ms="sec:Developer copy"]', state="attached", timeout=30000)
                    row = pg.locator('.mi[data-ms="sec:Developer copy"]').first
                    found = row.count() > 0
                    if found:
                        row.scroll_into_view_if_needed(); row.click(); pg.wait_for_timeout(500)
                    pg.evaluate("() => { let e = document.getElementById('dkpanel'); while (e) { if (e.tagName === 'DETAILS') e.open = true; e = e.parentElement; } }")
                    pg.wait_for_function("() => { const b = document.getElementById('dkpanel'); return b && b.offsetParent !== null; }", timeout=15000)
                    pg.wait_for_function("() => /Stand:/.test((document.querySelector('#dkpanel .dk-lines') || {}).textContent || '')", timeout=30000)
                    txt = pg.inner_text("#dkpanel")
                    ok("Kopie auffrischen" in txt and "eigene Änderungen: 1 Dateien" in txt and "Eigene Änderungen sichern und auffrischen" in txt and "claude" in txt,
                       "%s: Karte Entwickler-Kopie (Zeile im Menü: %s) %s" % (name, found, txt[:300].replace("\n", " | ")))
                    pg.locator("#dkpanel .dk-subbtn").click()
                    pg.wait_for_function("() => document.querySelectorAll('#dkpanel .dk-files input[type=checkbox]').length >= 1", timeout=20000)
                    ok("LIESMICH.md" in pg.inner_text("#dkpanel .dk-files") and "Wunsch an Claude" in pg.inner_text("#dkpanel .dk-form"), "%s: Einsenden: Dateiliste mit Häkchen + Formular" % name)
                    pg.locator("#dkpanel .dk-form").scroll_into_view_if_needed()
                    pg.screenshot(path=os.path.join(bilder, "entwickler_kopie_einsenden_%s.png" % name))
                    pg.locator("#dkpanel .dk-cancel").click()
                    pg.locator("#dkpanel").scroll_into_view_if_needed()
                    pg.screenshot(path=os.path.join(bilder, "entwickler_kopie_%s.png" % name))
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
    ap.add_argument("--nur", default="a,b,c")
    ap.add_argument("--bilder", default=os.path.join(tempfile.gettempdir(), "entwickler_kopie_bilder"))
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                               key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1])
    print("Entwickler-Kopie · " + os.path.basename(datei), flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_dk_")
    try:
        if "a" in a.nur:
            teil_a(datei, tmp)
        if "b" in a.nur:
            if not os.path.isdir(os.path.join(tmp, "src")):
                make_src(tmp)
            teil_b(datei, tmp, a.browser, a.bilder)
        if "c" in a.nur:
            teil_c(datei, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("Entwickler-Kopie: " + ("OK" if not FEHLER else "%d FEHLER" % len(FEHLER)))
    return 1 if FEHLER else 0


# 639wl (4.96.0): the groups of rows in Einstellungen are folds (closed at first) - this test needs the rows visible
LK_AUF = ("addEventListener('DOMContentLoaded', () => { const f = () => { document.querySelectorAll('#ms-list details.lkm:not([open])').forEach(d => { d.open = true; });"
          " document.querySelectorAll('#ms-list .ms-aus[aria-expanded=false]').forEach(h => h.click()); };"   # 639zzzg: the drawer «Ausgeschaltet» of each group
          " f(); new MutationObserver(f).observe(document.body, {childList: true, subtree: true}); })")


if __name__ == "__main__":
    sys.exit(main())
