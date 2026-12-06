#!/usr/bin/env python3
"""Test «🎬 Videos von GitHub» (Teil 639zzzzzzzzv): fertige Videos aus dem Repository Videos in den Rucksack «Nur für mich».

Nie GitHub: eine nachgestellte GitHub-API (lokaler Server) mit Läufen von video.yml, Artefakten und dem ZIP-Download über eine
Weiterleitung (wie bei GitHub: 302 auf eine Speicher-Adresse, die den Schlüssel NICHT bekommen darf).

  A) im eigenen Prozess: ohne Schlüssel / falscher Schlüssel (401) / Schlüssel ohne Zugriff -> klare Meldung, Schalter erst nach
     «Zugriff prüfen», neue Läufe geholt (MP4 + Bericht in «Für alle › 🎬 Videos › Gus / Robi», Name aus dem MP4), Push + Protokoll,
     nochmals holen -> nichts doppelt, neuer Lauf -> nur dieser, abgelaufenes Artefakt übersprungen, Platz zu klein -> Meldung
     und später nochmals, während eines Alarms nicht, Webspace nur Hinweis, Schlüssel nie im Protokoll / in Antworten.
  B) über HTTP (+ --browser): Rechte (Gast / Kind / App-Schlüssel 403), Karte unter Einstellungen › System (390 px + PC).

  python3 werkzeuge/videos_holen_test.py [--datei X.py] [--browser] [--bilder ORDNER]
"""
import argparse
import glob
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import ki_test as K  # noqa: E402

FEHLER = K.FEHLER
ok = K.ok
APPKEY = "me_vhtest_0123456789abcdef"
GOOD = "github_pat_VIDEOSLESEN_1234567890abcdef"
NOACC = "github_pat_NURMOTIONWATCH_0987654321"
BAD = "github_pat_FALSCH_000000000000"


def make_zip(mp4_name, mp4_bytes, with_report=True):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr(mp4_name, mp4_bytes)
        if with_report:
            z.writestr("bericht.md", "# Bericht\nalles gut\n")
        z.writestr("claude_log.txt", "log\n")
    return b.getvalue()


class FakeGitHub:
    """api.github.com for the repository DonElektro/Videos: runs, artifacts, ZIP via a redirect; records every request"""
    def __init__(self):
        import http.server, threading as th
        me = self
        self.reqs = []
        self.runs = []          # [{id, run_number, conclusion}]
        self.arts = {}          # run id -> [{id, name, size_in_bytes, expired}]
        self.zips = {}          # artifact id -> bytes
        self.blob_auth = []
        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a): pass
            def _send(self, code, obj, extra=None):
                b = json.dumps(obj).encode(); self.send_response(code); self.send_header("Content-Type", "application/json")
                for k, v in (extra or {}).items():
                    self.send_header(k, v)
                self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
            def do_GET(self):
                me.reqs.append({"p": self.path, "auth": self.headers.get("Authorization")})
                if self.path.startswith("/blob/"):
                    me.blob_auth.append(self.headers.get("Authorization"))
                    aid = int(self.path[len("/blob/"):].split("?")[0])
                    b = me.zips.get(aid, b"")
                    self.send_response(200); self.send_header("Content-Type", "application/zip"); self.send_header("Content-Length", str(len(b)))
                    self.end_headers(); self.wfile.write(b); return
                a = self.headers.get("Authorization")
                if a not in ("Bearer " + GOOD, "Bearer " + NOACC):
                    return self._send(401, {"message": "Bad credentials"})
                pre = "/repos/DonElektro/Videos"
                if not self.path.startswith(pre) or a == "Bearer " + NOACC:
                    return self._send(404, {"message": "Not Found"})
                p_ = self.path[len(pre):]
                if p_ == "":
                    return self._send(200, {"full_name": "DonElektro/Videos", "private": True})
                if p_.startswith("/actions/workflows/video.yml/runs"):
                    runs = [dict(r, status="completed") for r in me.runs]
                    if "status=success" in p_:
                        runs = [r for r in runs if r["conclusion"] == "success"]
                    if "per_page=1" in p_ and "per_page=1" + "0" not in p_:
                        runs = runs[-1:]
                    return self._send(200, {"total_count": len(runs), "workflow_runs": list(reversed(runs))})
                m = re.match(r"^/actions/runs/(\d+)/artifacts", p_)
                if m:
                    lst = [dict(x, archive_download_url="%s%s/actions/artifacts/%d/zip" % (me.url, pre, x["id"])) for x in me.arts.get(int(m.group(1)), [])]
                    return self._send(200, {"total_count": len(lst), "artifacts": lst})
                m = re.match(r"^/actions/artifacts/(\d+)/zip$", p_)
                if m:
                    aid = int(m.group(1))
                    if any(x["id"] == aid and x.get("expired") for v in me.arts.values() for x in v):
                        return self._send(410, {"message": "Artifact has expired"})
                    return self._send(302, {}, {"Location": "%s/blob/%d?sig=abc" % (me.url, aid)})
                return self._send(404, {})
        self.httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.url = "http://127.0.0.1:%d" % self.httpd.server_address[1]
        th.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def add_run(self, rid, nr, reihe, mp4, data, concl="success", expired=False, report=True):
        self.runs.append({"id": rid, "run_number": nr, "conclusion": concl})
        z = make_zip("out/" + mp4, data, report)
        aid = rid * 10
        self.arts[rid] = [{"id": aid, "name": "video-%s-%d" % (reihe, nr), "size_in_bytes": len(z), "expired": expired}]
        self.zips[aid] = z

    def zip_gets(self):
        return sum(1 for r in self.reqs if r["p"].startswith("/blob/"))


TEIL_A = r'''
import json, os, sys, time
sys.path.insert(0, os.environ["KI_HIER"])
import ki_test as K
import videos_holen_test as X
src = open(sys.argv[1], encoding="utf-8").read()
i = src.rfind('\nif __name__ == "__main__":')
ns = {"__name__": "mw_vh_a", "__file__": os.path.abspath(sys.argv[1])}
exec(compile(src[:i], sys.argv[1], "exec"), ns)
ok = K.ok
C, VH, TZ = ns["CFG"], ns["VH"], ns["TZ"]
GH = X.FakeGitHub()
os.environ["MW_TEST_GH_API"] = GH.url
root = os.path.join(os.environ["KI_TMP"], "rucksack")
os.makedirs(root, exist_ok=True)
TZ["root_test"] = root
logs = []
_lg = ns["log_event"]
def lg(kind, text):
    logs.append(str(text)); return _lg(kind, text)
ns["log_event"] = lg
QUIET = {"alarm": False}
ns["hp_quiet"] = lambda: not QUIET["alarm"]
pushes = []
ns["vh_push"] = lambda t: pushes.append(t) or True
ns["save_settings"] = lambda *a, **k: None
C["lang"] = "de"; C["update_token"] = ""; C["devcopy_gh_token"] = ""; C["video_gh_token"] = ""
api = lambda d: ns["vh_api"](d, "de")
GUS, ROBI = "🎬 Videos › Gus", "🎬 Videos › Robi"
def mine():
    # only the videos: other parts (e.g. 639zzzzk_blinki_namen, «🤖 Claude › 📏 Regeln / Namen.md») put files of their own in «Für alle»
    return sorted(m["folder"] + " / " + m["name"] for m in TZ["files"].values()
                  if m["area"] == "all" and m["owner"] == "admin" and (m["folder"] or "").startswith("🎬 Videos"))
GH.add_run(101, 1, "gus", "Der Regenschirm.mp4", b"\x00\x00\x00\x18ftypmp42" + b"A" * 5000)
GH.add_run(102, 2, "robi", "Robi kocht.mp4", b"\x00\x00\x00\x18ftypmp42" + b"B" * 3000)
GH.add_run(103, 3, "gus", "kaputt.mp4", b"x", concl="failure")

s = ns["vh_state"]("de")
ok(not s["on"] and not s["checked"] and "noch nicht geprüft" in s["lines"][0], "ab Werk aus, Zugriff nicht geprüft (%s)" % s["lines"][0])
r = api({"action": "on", "on": True})
ok(not r["ok"] and not C["video_fetch_on"] and "Zuerst den Zugriff prüfen" in r["error"], "Schalter geht erst nach «Zugriff prüfen» (%s)" % r.get("error"))
r = api({"action": "check"})
ok(not r["ok"] and "Noch kein GitHub-Schlüssel" in r["error"] and not GH.reqs, "ohne Schlüssel: Meldung, nichts gesendet (%s)" % r.get("error"))
r = api({"action": "fetch"})
ok(not r["ok"] and not GH.reqs, "Jetzt holen ohne Schlüssel: nichts gesendet")
# the key of the updates is used, but it cannot see Videos
C["update_token"] = X.NOACC
s = ns["vh_state"]("de")
ok(s["key_src"] == "update" and "Schlüssel der Updates" in s["key_text"], "vorhandener Update-Schlüssel wird verwendet (%s)" % s["key_text"])
r = api({"action": "check"})
ok(not r["ok"] and "sieht das Repository DonElektro/Videos nicht" in r["error"] and not r["checked"], "Update-Schlüssel ohne Zugriff: klare Meldung (%s)" % r.get("error"))
ok(not r["checked"] and r["t"]["guide"].startswith("1. github.com") and "Actions: Read-only" in r["t"]["guide"], "Anleitung für einen Lese-Schlüssel da")
# wrong own key
r = api({"action": "token", "token": "kein schlüssel!"})
ok(not r["ok"] and not C["video_gh_token"], "Unsinn als Schlüssel abgelehnt")
r = api({"action": "token", "token": X.BAD})
ok(r["ok"] and r["own_key"] and r["key_src"] == "own" and "jetzt «Zugriff prüfen»" in r["msg"], "eigener Schlüssel gespeichert, hat Vorrang (%s)" % r.get("msg"))
r = api({"action": "check"})
ok(not r["ok"] and "nimmt den Schlüssel nicht an" in r["error"], "falscher Schlüssel (401): Meldung (%s)" % r.get("error"))
# right key
api({"action": "token", "token": X.GOOD})
r = api({"action": "check"})
ok(r["ok"] and r["checked"] and "Zugriff geprüft" in r["msg"], "richtiger Schlüssel: Zugriff geprüft (%s)" % (r.get("msg") or r.get("error")))
r = api({"action": "on", "on": True})
ok(r["ok"] and C["video_fetch_on"], "danach lässt sich «Automatisch holen» einschalten")
ok(ns["vh_due"](), "fällig (noch nie geholt)")
# alarm: not now
QUIET["alarm"] = True
r = api({"action": "fetch"})
ok(not r["ok"] and "Nicht während eines Alarms" in r["error"] and GH.zip_gets() == 0, "während eines Alarms: nicht geholt (%s)" % r.get("error"))
ok(not ns["vh_due"](), "während eines Alarms nicht fällig")
QUIET["alarm"] = False
# room too small
C["tausch_free_gb"] = 1e6
ok1, why = ns["vh_fetch"](manual=True, wait=True)
s = ns["vh_state"]("de")
ok(ok1 and "Zu wenig Platz" in s["err"] and GH.zip_gets() == 0 and not mine(), "Platz zu klein: Meldung, nichts geladen (%s)" % s["err"])
ok(not ns["vh_done"]("DonElektro/Videos"), "Platz zu klein: Lauf nicht als geholt gemerkt (später nochmals)")
C["tausch_free_gb"] = 0.0
# fetch
ok1, why = ns["vh_fetch"](manual=True, wait=True)
s = ns["vh_state"]("de")
names = mine()
ok(ok1 and s["msg"] == "2 neue Videos im Rucksack.", "Jetzt holen: 2 neue Videos (%s %s)" % (s["msg"], s["err"]))
ok(names == [GUS + " / Der Regenschirm · Bericht.md", GUS + " / Der Regenschirm.mp4", ROBI + " / Robi kocht · Bericht.md", ROBI + " / Robi kocht.mp4"],
   "in «Für alle › 🎬 Videos › Gus / Robi», Name aus dem MP4: %s" % names)
fo = sorted(x["name"] for x in TZ["folders"])
ok(fo == ["🎬 Videos", GUS, ROBI], "Ordner angelegt (echte Unterordner): %s" % fo)
anna = {"key": "anna", "name": "Anna", "admin": False, "is_admin": False, "perms": {"files_view"}}
lst = ns["tausch_list"](anna, "all", GUS, "de")
ok(lst.get("ok") and sorted(f["name"] for f in lst["files"]) == ["Der Regenschirm · Bericht.md", "Der Regenschirm.mp4"], "im Rucksack in «🎬 Videos › Gus» sichtbar (%s)" % [f["name"] for f in lst.get("files") or []])
top = ns["tausch_list"](anna, "all", "", "de")
ok(any(f["name"] == "🎬 Videos" for f in top.get("folders") or []), "«🎬 Videos» oben in «Für alle»")
ok(not any(m["name"].endswith("claude_log.txt") for m in TZ["files"].values()), "claude_log.txt nicht übernommen")
vid = next(m for m in TZ["files"].values() if m["name"].endswith("Regenschirm.mp4"))
ok(open(os.path.join(root, "f", vid["id"] + ".bin"), "rb").read().startswith(b"\x00\x00\x00\x18ftypmp42") and vid["kind"] == "video", "Inhalt + Art stimmen")
ok(not [f for f in os.listdir(os.path.join(root, "up")) if f.startswith("vh_")], "keine ZIP liegen geblieben")
ok(pushes == ["🎬 Video im Rucksack: Der Regenschirm", "🎬 Video im Rucksack: Robi kocht"], "Push pro Video: %s" % pushes)
ok(any("video-gus-1" in l and "Für alle › 🎬 Videos › Gus" in l for l in logs), "Protokollzeile")
ok(GH.blob_auth and all(a is None for a in GH.blob_auth), "Schlüssel NICHT an die Weiterleitung (Speicher-Adresse) gesendet")
ok(ns["vh_done"]("DonElektro/Videos") == {101, 102}, "geholte Läufe gemerkt (DATA_DIR)")
ok(os.path.isfile(os.path.join(ns["DATA_DIR"], "videos_holen.json")) and X.GOOD not in open(os.path.join(ns["DATA_DIR"], "videos_holen.json")).read(), "Merkdatei ohne Schlüssel")
# again: nothing twice
n0 = GH.zip_gets(); pushes.clear()
ns["vh_fetch"](manual=True, wait=True)
s = ns["vh_state"]("de")
ok(GH.zip_gets() == n0 and len(mine()) == 4 and not pushes and s["msg"] == "Nichts Neues.", "nochmals holen: nichts doppelt (%s)" % s["msg"])
ok(not ns["vh_due"](), "nach dem Holen 15 Min. nicht fällig")
ok(ns["vh_due"](time.time() + 16 * 60), "nach 15 Min. wieder fällig")
# a new run + an expired one
GH.add_run(104, 4, "robi", "Robi tanzt.mp4", b"\x00\x00\x00\x18ftypmp42" + b"C" * 100)
GH.add_run(105, 5, "gus", "alt.mp4", b"\x00\x00\x00\x18ftypmp42", expired=True)
ns["vh_fetch"](manual=True, wait=True)
ok(len(mine()) == 6 and ROBI + " / Robi tanzt.mp4" in mine() and pushes == ["🎬 Video im Rucksack: Robi tanzt"] and GH.zip_gets() == n0 + 1,
   "neuer Lauf: nur dieser geholt, abgelaufener übersprungen (%s)" % pushes)
ok(ns["vh_done"]("DonElektro/Videos") == {101, 102, 104, 105}, "abgelaufener Lauf gemerkt (nicht immer wieder gefragt)")
# the key changed -> check again
C["video_gh_token"] = X.BAD
s = ns["vh_state"]("de")
ok(not s["checked"] and not ns["vh_due"](), "anderer Schlüssel: neu prüfen, automatisch holen ruht")
C["video_gh_token"] = X.GOOD
# web space
ns["HOST"]["on"] = True
r = api({"action": "fetch"})
ok(not r["ok"] and "Webspace" in r["error"] and r["host"], "Webspace: nur Hinweis (%s)" % r.get("error"))
ns["HOST"]["on"] = False
# repository field
r = api({"action": "repo", "repo": "../../etc"})
ok(not r["ok"] and C["video_fetch_repo"] == "DonElektro/Videos", "Unsinn als Repository abgelehnt")
r = api({"action": "repo", "repo": "https://github.com/DonElektro/Andere"})
ok(r["ok"] and C["video_fetch_repo"] == "DonElektro/Andere" and not r["checked"] and not C["video_fetch_on"], "anderes Repository: neu prüfen, Schalter aus")
blob = json.dumps(logs) + json.dumps(ns["vh_state"]("de")) + json.dumps(r)
ok(not any(t in blob for t in (X.GOOD, X.NOACC, X.BAD, "VIDEOSLESEN", "NURMOTIONWATCH")), "Schlüssel nie im Protokoll / in Antworten")
for L_ in ("fr", "it", "rm", "en"):
    s = ns["vh_state"](L_)
    ok(s["t"]["check"] and s["t"]["guide"], "Texte %s da" % L_)
print("RESULT " + json.dumps(K.FEHLER))
'''


def env_a(tmp, name):
    home = os.path.join(tmp, name + "_home")
    e = dict(K.env_for(tmp, os.path.join(tmp, name + "_mw")), KI_HIER=HIER, KI_TMP=tmp, HOME=home, XDG_CONFIG_HOME=os.path.join(home, ".config"))
    os.makedirs(home, exist_ok=True)
    return e


def teil_a(datei, tmp):
    print("A) im eigenen Prozess: Schlüssel, Zugriff, Holen, nichts doppelt, Platz, Alarm", flush=True)
    p = subprocess.run([sys.executable, "-c", TEIL_A, datei], capture_output=True, text=True, env=env_a(tmp, "a"), cwd=tmp, timeout=600)
    print("\n".join(x for x in p.stdout.splitlines() if x.startswith("  ")), flush=True)
    m = re.search(r"^RESULT (.*)$", p.stdout, re.M)
    if not m:
        FEHLER.append("Teil A abgebrochen"); print((p.stdout or "")[-2000:], (p.stderr or "")[-4000:]); return
    FEHLER.extend(json.loads(m.group(1)))


def teil_b(datei, tmp, browser, bilder):
    print("B) über HTTP" + (" + Browser 390 px / PC" if browser else ""), flush=True)
    keep = dict(os.environ)
    os.environ.update(env_a(tmp, "b"), MW_TEST_VH_START="3600")
    cfg = {"app_keys": [{"id": "abc123", "name": "test", "h": hashlib.sha256(("mw-appkey|" + APPKEY).encode()).hexdigest(), "scope": ""}]}
    try:
        p, base, op = K.start_mw(datei, tmp, "bcfg", cfg, model=False)
    finally:
        os.environ.clear(); os.environ.update(keep)
    try:
        api = lambda path, d=None, u="admin", pw=K.PW: K.http_api(op, base, path, d, u, pw)
        c, r = api("/api/videos?lang=de")
        ok(c == 200 and r.get("ok") and not r["on"] and not r["checked"], "GET /api/videos: ab Werk aus (%s)" % r.get("lines"))
        c1, _r = api("/api/videos", {"action": "check"}, "gast", "gast-pw-123")
        c2, _r = api("/api/videos?lang=de", None, "kind", "kind-pw-123")
        import urllib.request as ur
        rq = ur.Request(base + "/api/videos", data=b'{"action": "fetch"}', headers={"X-MoveEye-Key": APPKEY, "Content-Type": "application/json"})
        try:
            c3 = op.open(rq, timeout=20).status
        except ur.HTTPError as e:
            c3 = e.code
        c4, _r = api("/api/set", {"key": "video_gh_token", "value": "github_pat_x"}, "gast", "gast-pw-123")
        ok(c1 == 403 and c2 == 403 and c3 == 403 and c4 in (401, 403), "Gast / Kind / App-Schlüssel: gesperrt (%d %d %d %d)" % (c1, c2, c3, c4))
        c, r = api("/api/videos", {"action": "on", "on": True, "lang": "de"})
        ok(c == 400 and "Zuerst den Zugriff prüfen" in r.get("error", ""), "Schalter über HTTP erst nach der Prüfung")
        if browser:
            from playwright.sync_api import sync_playwright
            os.makedirs(bilder, exist_ok=True)
            with sync_playwright() as pw:
                br = pw.chromium.launch(args=["--no-proxy-server"])
                for name, vp, mob in (("handy", {"width": 390, "height": 844}, True), ("pc", {"width": 1280, "height": 900}, False)):
                    ctx = br.new_context(viewport=vp, device_scale_factor=2 if mob else 1, is_mobile=mob, has_touch=mob, color_scheme="dark",
                                         http_credentials={"username": "admin", "password": K.PW}, locale="de-CH")
                    ctx.route(re.compile(r"^https?://(?!127\.0\.0\.1).*"), lambda r: r.abort())
                    pg = ctx.new_page(); errs = []
                    pg.on("pageerror", lambda e: errs.append(str(e)))
                    pg.add_init_script("try{localStorage.setItem('mw-tours-seen','[\"live\",\"settings\",\"protect\",\"more\"]')}catch(e){}")
                    pg.goto(base + "/settings", wait_until="domcontentloaded")
                    K.weg(pg)
                    pg.wait_for_function("() => typeof window.vhPanel === 'function'", timeout=30000)
                    pg.wait_for_function("() => !!document.querySelector('#settings #vhpanel')", timeout=30000)
                    pg.wait_for_selector('.mi[data-ms="sec:Videos from GitHub"]', state="attached", timeout=30000)
                    row = pg.locator('.mi[data-ms="sec:Videos from GitHub"]').first
                    found = row.count() > 0
                    if found:
                        row.scroll_into_view_if_needed(); row.click(); pg.wait_for_timeout(500)
                    pg.evaluate("() => { let e = document.getElementById('vhpanel'); while (e) { if (e.tagName === 'DETAILS') e.open = true; e = e.parentElement; } }")
                    pg.wait_for_function("() => { const b = document.getElementById('vhpanel'); return b && b.offsetParent !== null; }", timeout=15000)
                    pg.wait_for_function("() => /geprüft/.test((document.querySelector('#vhpanel .vh-lines') || {}).textContent || '')", timeout=30000)
                    txt = pg.inner_text("#vhpanel")
                    ok("Zugriff prüfen" in txt and "Jetzt holen" in txt and "Automatisch holen" in txt and "Actions: Read-only" in txt,
                       "%s: Karte «Videos von GitHub» (Zeile im Menü: %s) %s" % (name, found, txt[:200].replace("\n", " | ")))
                    ok(pg.is_disabled("#vhpanel .vh-on") and pg.is_disabled("#vhpanel .vh-fetch"), "%s: Schalter + Jetzt holen gesperrt bis zur Prüfung" % name)
                    pg.locator("#vhpanel").scroll_into_view_if_needed()
                    pg.screenshot(path=os.path.join(bilder, "videos_holen_%s.png" % name))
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
    ap.add_argument("--bilder", default=os.path.join(tempfile.gettempdir(), "videos_holen_bilder"))
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                               key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1])
    print("Videos von GitHub · " + os.path.basename(datei), flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_vh_")
    try:
        if "a" in a.nur:
            teil_a(datei, tmp)
        if "b" in a.nur:
            teil_b(datei, tmp, a.browser, a.bilder)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("Videos von GitHub: " + ("OK" if not FEHLER else "%d FEHLER" % len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
