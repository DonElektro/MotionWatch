#!/usr/bin/env python3
"""Test «🎬 Videos von GitHub» (Teil 639zzzzzzzzv): fertige Videos aus dem Repository Videos in den Rucksack «Nur für mich».

Nie GitHub: eine nachgestellte GitHub-API (lokaler Server) mit Läufen von video.yml, Artefakten und dem ZIP-Download über eine
Weiterleitung (wie bei GitHub: 302 auf eine Speicher-Adresse, die den Schlüssel NICHT bekommen darf).

  A) im eigenen Prozess: ohne Schlüssel / falscher Schlüssel (401) / Schlüssel ohne Zugriff -> klare Meldung, Schalter erst nach
     «Zugriff prüfen», neue Läufe geholt (MP4 + Bericht in «Für alle › 🎬 Videos › Gus / Robi», Name aus dem MP4), Push + Protokoll,
     nochmals holen -> nichts doppelt, neuer Lauf -> nur dieser, abgelaufenes Artefakt übersprungen, Platz zu klein -> Meldung
     und später nochmals, während eines Alarms nicht, Webspace nur Hinweis, Schlüssel nie im Protokoll / in Antworten.
     639zzzzzzzzw «🎬 Neues Video»: «Zugriff prüfen» prüft das Starten ohne Lauf (Probe 422), dispatch 204 mit Standard-Zweig und
     den Eingaben aus video.yml, Alarm / falsche Eingaben -> kein Start, Abruf ausser der Reihe nach 15 Min., Schlüssel ohne
     «Actions: Read and write» -> 403 mit den Schritten, Liste «Bereits gemacht» (Pfad aus video.yml / gesucht), 3 Vorschläge
     ohne gemachte Themen (Cloud nachgestellt), Claude-Werkzeug video_starten nur nach «So sei es».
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

# 639wl (4.96.0): the groups of rows in Einstellungen are folds (closed at first) - this test needs the rows visible
LK_AUF = ("addEventListener('DOMContentLoaded', () => { const f = () => { document.querySelectorAll('#ms-list details.lkm:not([open])').forEach(d => { d.open = true; });"
          " document.querySelectorAll('#ms-list .ms-aus[aria-expanded=false]').forEach(h => h.click()); };"   # 639zzzg: the drawer «Ausgeschaltet» of each group
          " f(); new MutationObserver(f).observe(document.body, {childList: true, subtree: true}); })")

FEHLER = K.FEHLER
ok = K.ok
APPKEY = "me_vhtest_0123456789abcdef"
GOOD = "github_pat_VIDEOSLESEN_1234567890abcdef"
NOACC = "github_pat_NURMOTIONWATCH_0987654321"
BAD = "github_pat_FALSCH_000000000000"
NOWRITE = "github_pat_NURLESEN_VIDEOS_5555555555"      # 639zzzzzzzzw: reads Videos, but no «Actions: Read and write»
NOCONT = "github_pat_OHNECONTENTS_7777777777"        # 08.12.2026: sees Videos, Actions read + write, but no «Contents» (the case of the owner)
WF = """name: Video erstellen
on:
  workflow_dispatch:
    inputs:
      reihe:
        description: "Gus oder Robi"
        type: choice
        options:
          - gus
          - robi
      thema:
        required: true
        type: string
      details:
        required: false
        default: ""
      budget:
        default: "2"   # USD
jobs:
  video:
    runs-on: ubuntu-latest
    steps:
      - run: echo "- $THEMA" >> themen/bereits_gemacht.md
"""
SKILL_GUS = """---
name: gus-videos
---
# Gus-Videos
## Stil
- Gus spricht Englisch
## Bereits gemacht (nicht wiederholen)
| Titel | Zähler | Pointe |
|---|---|---|
| What if you actually read the Terms and Conditions? | PAGES READ | Accept. |
| What if your fridge could talk? | DAYS | Close the door. |

## Ablauf
| Schritt | Was |
|---|---|
| 1 | Skript |
"""
SKILL_ROBI = """# Robi-Videos
## Bereits gemacht (nicht wiederholen)
- Robi repairs the toaster
- Robi learns to dance
## Regeln
- nie länger als 60 Sekunden
"""
LISTE = """# Bereits gemacht
## Gus
- 2026-12-01 Der Regenschirm
- Gus und der Schneemann
## Robi
- Robi kocht
"""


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
        self.dispatches = []    # 639zzzzzzzzw: started runs {ref, inputs, auth}
        self.probes = 0
        self.files = {".github/workflows/video.yml": WF, "themen/bereits_gemacht.md": LISTE}
        self.big = set()        # paths answered like a file over 1 MB (encoding none)
        self.nocont_code = 403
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
                if a not in ("Bearer " + GOOD, "Bearer " + NOACC, "Bearer " + NOWRITE, "Bearer " + NOCONT):
                    return self._send(401, {"message": "Bad credentials"})
                pre = "/repos/DonElektro/Videos"
                if not self.path.startswith(pre) or a == "Bearer " + NOACC:
                    return self._send(404, {"message": "Not Found"})
                p_ = self.path[len(pre):]
                if p_ == "":
                    return self._send(200, {"full_name": "DonElektro/Videos", "private": True, "default_branch": "main"})
                if p_ == "/contents" or p_.startswith("/contents/"):
                    import base64, urllib.parse
                    path = urllib.parse.unquote(p_[len("/contents"):].lstrip("/"))
                    me.reqs[-1]["accept"] = self.headers.get("Accept")
                    if a == "Bearer " + NOCONT:                  # GitHub: a fine-grained key without «Contents» (403, or 404 = hidden)
                        return self._send(me.nocont_code, {"message": "Resource not accessible by personal access token" if me.nocont_code == 403 else "Not Found"})
                    if path in me.big:                           # over 1 MB: the Contents API sends no «content» (encoding none) - only «raw» has it
                        if (self.headers.get("Accept") or "") == "application/vnd.github.raw":
                            b = me.files[path].encode(); self.send_response(200); self.send_header("Content-Type", "application/vnd.github.raw")
                            self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b); return
                        return self._send(200, {"type": "file", "path": path, "name": path.split("/")[-1], "encoding": "none", "content": "",
                                                "size": len(me.files[path].encode())})
                    if path in me.files:
                        return self._send(200, {"type": "file", "path": path, "name": path.split("/")[-1],
                                                "content": base64.encodebytes(me.files[path].encode()).decode()})
                    pre_ = path + "/" if path else ""
                    kids = sorted({(k[len(pre_):].split("/")[0], "/" in k[len(pre_):]) for k in me.files if k.startswith(pre_)})
                    if not kids:
                        return self._send(404, {"message": "Not Found"})
                    return self._send(200, [{"name": n, "path": pre_ + n, "type": "dir" if d else "file"} for n, d in kids])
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
            def do_POST(self):                                   # 639zzzzzzzzw: workflow_dispatch
                n = int(self.headers.get("Content-Length") or 0)
                try:
                    d = json.loads(self.rfile.read(n) or b"{}")
                except ValueError:
                    d = {}
                a = self.headers.get("Authorization")
                me.reqs.append({"p": "POST " + self.path, "auth": a})
                if a not in ("Bearer " + GOOD, "Bearer " + NOACC, "Bearer " + NOWRITE, "Bearer " + NOCONT):
                    return self._send(401, {"message": "Bad credentials"})
                if self.path != "/repos/DonElektro/Videos/actions/workflows/video.yml/dispatches" or a == "Bearer " + NOACC:
                    return self._send(404, {"message": "Not Found"})
                if getattr(me, "post_code", 0):                  # e.g. 404: the key sees the repository, but not the workflow
                    return self._send(me.post_code, {"message": "Not Found"})
                if a == "Bearer " + NOWRITE:
                    return self._send(403, {"message": "Resource not accessible by personal access token"})
                if str(d.get("ref") or "").startswith("moveeye-probe-"):
                    me.probes += 1
                    return self._send(422, {"message": "No ref found for: " + str(d.get("ref"))})
                if d.get("ref") != "main":
                    return self._send(422, {"message": "No ref found for: " + str(d.get("ref"))})
                bad = [k for k in (d.get("inputs") or {}) if k not in ("reihe", "thema", "details", "budget")]
                if bad:
                    return self._send(422, {"message": "Unexpected inputs provided: " + json.dumps(bad)})
                me.dispatches.append({"ref": d.get("ref"), "inputs": d.get("inputs"), "auth": a})
                self.send_response(204); self.end_headers()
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
# ---- 639zzzzzzzzw: start a new video (dispatch), rights, list «already made», suggestions
T_ = lambda m, f: ns["_vh_t"](m, "de", dict(f or {}, repo="DonElektro/Videos"))
v = ns["vh_state"]("de")["vs"]
ok(v["start_ok"] is True and any("Videos starten: erlaubt" in l for l in v["lines"]) and GH.probes == 1 and not GH.dispatches,
   "Zugriff prüfen: Starten erlaubt, geprüft ohne Lauf (Probe auf einen fehlenden Zweig) (%s)" % v["lines"])
r = api({"action": "vs_start", "reihe": "gus", "thema": "x"})
ok(not r["ok"] and "Thema: 2 bis 120" in r.get("error", "") and not GH.dispatches, "Thema zu kurz: Meldung (%s)" % r.get("error"))
r = api({"action": "vs_start", "reihe": "gus", "thema": "Gus fliegt", "budget": "50"})
ok(not r["ok"] and "Budget" in r.get("error", ""), "Budget ausserhalb 0.5–10: Meldung")
QUIET["alarm"] = True
ok1, m, f = ns["vs_start"]({"reihe": "gus", "thema": "Gus und der Mond"})
ok(not ok1 and "Alarms" in T_(m, f) and not GH.dispatches and not ns["vh_state"]("de")["vs"]["can"], "während eines Alarms kein Start (%s)" % T_(m, f))
QUIET["alarm"] = False
C["video_fetch_on"] = False                       # the early fetch comes also with «Fetch automatically» off
ok1, m, f = ns["vs_start"]({"reihe": "gus", "thema": "Gus und der Mond", "details": "Gus fliegt zum Mond.", "budget": ""})
d = GH.dispatches[-1] if GH.dispatches else {}
ok(ok1 and d.get("ref") == "main" and d.get("inputs") == {"reihe": "gus", "thema": "Gus und der Mond", "details": "Gus fliegt zum Mond.", "budget": "2"}
   and d.get("auth") == "Bearer " + X.GOOD, "dispatch 204: Standard-Zweig + Eingaben aus video.yml, Budget ab Werk 2 (%s)" % d)
ok("10–20 Min." in T_(m, f), "Hinweis «gestartet – kommt in ca. 10–20 Min.» (%s)" % T_(m, f))
ok(not ns["vh_due"]() and ns["vh_due"](time.time() + 16 * 60) and not ns["vh_due"](time.time() + 5 * 60), "ein Abruf ausser der Reihe nach 15 Min. (auch mit «Automatisch holen» aus)")
s = ns["vh_state"]("de")
ok(any("Zuletzt gestartet" in l and "Gus und der Mond" in l for l in s["vs"]["lines"]) and any("Nächster Abruf" in l for l in s["vs"]["lines"]), "Zeilen: zuletzt gestartet, nächster Abruf")
ok(any("new video started by admin - Gus «Gus und der Mond»" in l for l in logs), "Protokollzeile zum Start")
r = api({"action": "vs_start", "reihe": "robi", "thema": "Robi im Schnee"})
t0 = time.time()
while time.time() - t0 < 20 and (ns["VS"]["busy"] or ns["VS"].get("pend")):
    time.sleep(0.05)
s = ns["vh_state"]("de")
ok(r["ok"] and s["vs"]["msg"].startswith("Gestartet") and GH.dispatches[-1]["inputs"]["reihe"] == "robi", "«▶ Erstellen» über die Seite (im Hintergrund): gestartet (%s %s)" % (s["vs"]["msg"], s["vs"]["err"]))
C["video_fetch_on"] = True
# list «already made»: path named in video.yml
lst = ns["vs_list_get"](True)
ok(lst["ok"] and lst["path"] == "themen/bereits_gemacht.md" and {"reihe": "gus", "thema": "Der Regenschirm"} in lst["items"]
   and {"reihe": "robi", "thema": "Robi kocht"} in lst["items"] and len(lst["items"]) == 3, "Liste «Bereits gemacht» gelesen (Pfad aus video.yml): %s" % lst)
r = api({"action": "vs_list"})
t0 = time.time()
while time.time() - t0 < 20 and ns["VS"]["list_busy"]:
    time.sleep(0.05)
s = ns["vh_state"]("de")
ok(s["vs"]["list"]["loaded"] and len(s["vs"]["list"]["items"]) == 3 and "3 Themen" in s["vs"]["list"]["line"], "Liste auf der Seite (%s)" % s["vs"]["list"].get("line"))
# … and searched when video.yml does not name it
GH.files = {".github/workflows/video.yml": X.WF.replace("themen/bereits_gemacht.md", "$GITHUB_STEP_SUMMARY"), "daten/bereits_gemacht.md": X.LISTE + "- Robi tanzt\n"}
ns["VS"]["wf"] = {}; ns["vh_mem_set"](vs_list_path=None)
lst = ns["vs_list_get"](True)
ok(lst["ok"] and lst["path"] == "daten/bereits_gemacht.md" and len(lst["items"]) == 4, "Liste im Repository gesucht (Contents-API): %s" % lst.get("path"))
try:
    _st = ns["vs_selftest"]()
    ok(bool(_st), "Selbsttest des Teils 639zzzzzzzzw (%s)" % _st[:60])
except AssertionError as _e:
    ok(False, "Selbsttest des Teils 639zzzzzzzzw: %s" % str(_e)[:200])
# 07.12.2026: the list is a section in the skill files .claude/skills/<reihe>-videos/SKILL.md (read first, the own file is the fallback)
SG, SR = ".claude/skills/gus-videos/SKILL.md", ".claude/skills/robi-videos/SKILL.md"
GH.files = {".github/workflows/video.yml": X.WF, "themen/bereits_gemacht.md": X.LISTE, SG: X.SKILL_GUS, SR: X.SKILL_ROBI}
ns["VS"]["wf"] = {}; ns["vh_mem_set"](vs_list_path=None)
lst = ns["vs_list_get"](True)
ok(lst["ok"] and lst["path"] == SG + ", " + SR and lst["items"] == [
    {"reihe": "gus", "thema": "What if you actually read the Terms and Conditions?"}, {"reihe": "gus", "thema": "What if your fridge could talk?"},
    {"reihe": "robi", "thema": "Robi repairs the toaster"}, {"reihe": "robi", "thema": "Robi learns to dance"}],
   "Liste aus den Skill-Dateien: Tabelle (erste Spalte, ohne Kopf/Trennzeile/Ablauf) + Listenpunkte bei Robi: %s" % lst)
r = api({"action": "vs_list"})
t0 = time.time()
while time.time() - t0 < 20 and ns["VS"]["list_busy"]:
    time.sleep(0.05)
s = ns["vh_state"]("de")
ok(s["vs"]["list"]["loaded"] and len(s["vs"]["list"]["items"]) == 4 and s["vs"]["list"]["items"][0]["reihe"] == "Gus" and "gus-videos" in s["vs"]["list"]["line"]
   and "4 Themen" in s["vs"]["list"]["line"], "Skill-Liste auf der Seite (%s)" % s["vs"]["list"].get("line"))
GH.files[SR] = "# Robi-Videos\n## Regeln\n- kurz\n"
lst = ns["vs_list_get"](True)
ok(lst["ok"] and lst["path"] == SG and len(lst["items"]) == 2, "Robi ohne Abschnitt: nur die Liste von Gus (%s)" % lst.get("path"))
GH.files[SG] = "# Gus-Videos\n## Stil\n- x\n"
lst = ns["vs_list_get"](True)
ok(lst["ok"] and lst["path"] == "themen/bereits_gemacht.md" and len(lst["items"]) == 3, "kein Abschnitt «Bereits gemacht»: Rückfall auf die eigene Datei (%s)" % lst.get("path"))
GH.files = {".github/workflows/video.yml": X.WF.replace("themen/bereits_gemacht.md", "$GITHUB_STEP_SUMMARY"), SG: "# Gus\n"}
ns["VS"]["wf"] = {}; ns["vh_mem_set"](vs_list_path=None)
lst = ns["vs_list_get"](True)
e = T_(lst.get("err"), {})
ok(not lst["ok"] and "Keine Liste «Bereits gemacht» in DonElektro/Videos" in e and ".claude/skills/gus-videos/SKILL.md" in e, "nichts gefunden: klare Meldung (%s)" % e)
# 08.12.2026 (owner: «Keine Liste … gefunden», although gus-videos/SKILL.md has the section): the key sees the repository and may
# start runs, but has no «Contents» -> GitHub answers 403 (or 404) for every file; MoveEye said «no section» - now «no access (HTTP …)»
GH.files = {".github/workflows/video.yml": X.WF, SG: X.SKILL_GUS, SR: "# Robi-Videos\n## Regeln\n- kurz\n"}
GH.big = {SG}
ns["VS"]["wf"] = {}; ns["vh_mem_set"](vs_list_path=None)
n_req = len(GH.reqs)
lst = ns["vs_list_get"](True)
raw_ = [r for r in GH.reqs[n_req:] if r.get("accept") == "application/vnd.github.raw" and r["p"].endswith("gus-videos/SKILL.md")]
ok(lst["ok"] and lst["path"] == SG and len(lst["items"]) == 2 and raw_, "Skill-Datei über 1 MB (encoding none, ohne content): nochmals als «raw» geholt (%s)" % lst.get("path"))
GH.big = set()
for code_ in (403, 404):
    GH.nocont_code = code_
    C["video_gh_token"] = X.NOCONT
    r = api({"action": "check"})
    ok(r["ok"] and r["vs"]["start_ok"] is True, "Schlüssel ohne Contents (HTTP %d): Zugriff geprüft, Videos starten erlaubt" % code_)
    ns["VS"]["wf"] = {}; ns["vh_mem_set"](vs_list_path=None)
    lst = ns["vs_list_get"](True)
    e = T_(lst.get("err"), {"code": lst.get("code")})
    ok(not lst["ok"] and lst.get("code") == code_ and "Kein Zugriff" in e and "HTTP %d" % code_ in e and "Contents: Read-only" in e and "kein Abschnitt" not in e,
       "kein Recht «Contents» (HTTP %d): Meldung «Kein Zugriff …» statt «kein Abschnitt» (%s)" % (code_, e[:120]))
    ok(lst["t"] == 0, "Fehler wird nicht 10 Min. gemerkt (der nächste Aufruf fragt GitHub wieder)")
    s_ = ns["vh_state"]("de")
    ok("HTTP %d" % code_ in s_["vs"]["list"]["err"] and "Kein Zugriff" in s_["vs"]["list"]["err"], "Seite: Meldung mit HTTP %d (%s)" % (code_, s_["vs"]["list"]["err"][:80]))
    if "ccvs_run" in ns:                                    # the way of the chat tool video_starten (action list)
        jx = {"lang": "de", "acts": []}
        out, bad = ns["ccvs_run"](jx, {"action": "list"})
        ok(bad and out.startswith("FAILED: No access") and "HTTP %d" % code_ in out and "Contents: Read-only" in out
           and any("Kein Zugriff" in a_.get("msg", "") and "HTTP %d" % code_ in a_.get("msg", "") for a_ in jx["acts"]),
           "Chat-Werkzeug: «No access … (HTTP %d)» an Claude, «Kein Zugriff» in der Zeile (%s)" % (code_, out[:100]))
ok(not any(X.NOCONT in str(r_.get("p")) for r_ in GH.reqs), "Schlüssel nie in einer Adresse")
GH.nocont_code = 403
C["video_gh_token"] = X.GOOD
api({"action": "check"})
GH.files = {".github/workflows/video.yml": X.WF, SG: X.SKILL_GUS}
ns["VS"]["wf"] = {}; ns["vh_mem_set"](vs_list_path=None)
lst = ns["vs_list_get"](True)
ok(lst["ok"] and len(lst["items"]) == 2, "Recht wieder da: Liste sofort gelesen (kein gemerkter Fehler)")
GH.files[SG] = "# Gus\n"
lst = ns["vs_list_get"](True)
e = T_(lst.get("err"), {"code": lst.get("code")})
ok(not lst["ok"] and "kein Abschnitt" in e and "Kein Zugriff" not in e, "Datei lesbar, Abschnitt fehlt: weiter «kein Abschnitt» (%s)" % e[:80])
GH.files ={".github/workflows/video.yml": X.WF, "themen/bereits_gemacht.md": X.LISTE}
ns["VS"]["wf"] = {}; ns["vh_mem_set"](vs_list_path=None); ns["vs_list_get"](True)
# suggestions over the cloud (nachgestellt)
asked = []
ns["cc_cloud_ok"] = lambda: True
ns["vs_cloud_ask"] = lambda system, prompt, L: (asked.append(prompt), json.dumps({"gus": [{"thema": "Der Regenschirm", "details": "alt"}, {"thema": "Gus am Meer", "details": "Gus baut eine Sandburg."},
    {"thema": "Gus und die Eule"}, {"thema": "Gus im Zoo"}, {"thema": "Gus zu viel"}], "robi": ["Robi kocht", "Robi repariert das Velo"]}))[1]
items, why = ns["vs_ideas"]("de")
ok(not why and [i["thema"] for i in items] == ["Gus am Meer", "Gus und die Eule", "Gus im Zoo", "Robi repariert das Velo"] and items[0]["details"] == "Gus baut eine Sandburg.",
   "3 Vorschläge je Reihe, keine aus «Bereits gemacht»: %s" % [i["thema"] for i in items])
ok(asked and "Der Regenschirm" in asked[-1] and "DATA" in asked[-1], "die Liste geht als Daten an die Cloud")
r = api({"action": "vs_ideas"})
t0 = time.time()
while time.time() - t0 < 20 and ns["VS"]["ideas"]["busy"]:
    time.sleep(0.05)
s = ns["vh_state"]("de")
ok(len(s["vs"]["ideas"]["items"]) == 4 and s["vs"]["ideas"]["items"][0]["name"] == "Gus", "Vorschläge auf der Seite (zum Antippen)")
# the Claude tool video_starten (only when the data zip with the Claude parts is there)
if "ccvs_run" in ns:
    ns["CC"]["dir"] = os.path.join(os.environ["KI_TMP"], "cc")
    C.update(blinki_cloud_url="http://127.0.0.1:9", blinki_cloud_key="sk-test-123", blinki_cloud_model="claude-test", blinki_cloud_fmt="anthropic")
    ok(C.get("claude_video_on") is True and "claude_video_on" in ns["USER_SETTINGS_DENY"], "Claude-Werkzeug ab Werk an, nur Administrator")
    ok(any(t.get("name") == "video_starten" for t in ns["ccf_tool_defs"]("anthropic")), "Werkzeug video_starten in der Liste")
    ok(any(x.get("key") == "claude_video_on" for x in ns["ccf_view"]().get("more") or []), "Schalter unter ⚙️ Werkzeuge")
    conv, _e = ns["cc_new"]("claude-test")
    cid = conv["id"]
    j = {"cid": cid, "lang": "de", "acts": []}
    out, bad = ns["ccf_run_tool"](j, "video_starten", {"action": "list"}, "anthropic")
    ok(not bad and "Der Regenschirm" in out and "DATA" in out, "Claude liest die Liste (als Daten)")
    nd0 = len(GH.dispatches)
    j = {"cid": cid, "lang": "de", "acts": []}
    out, bad = ns["ccf_run_tool"](j, "video_starten", {"action": "start", "reihe": "robi", "thema": "Robi pflanzt Tomaten", "budget": 3}, "anthropic")
    ok(not bad and out.startswith("NEEDS CONFIRMATION") and len(GH.dispatches) == nd0 and any(a.get("op") == "vid_ask" and "schreib" in a.get("t", "") for a in j["acts"]),
       "Claude: Start nur mit Rückfrage, noch nichts gestartet (%s)" % out[:80])
    out2, bad2 = ns["ccf_run_tool"](j, "video_starten", {"action": "start", "reihe": "gus", "thema": "Noch eins"}, "anthropic")
    ok(bad2 and "one confirmation" in out2, "nur eine Rückfrage aufs Mal")
    jj, e = ns["cc_ask"](cid, "So sei es", None, "", "de")
    ok(jj is not None and "gestartet" in jj["text"] and len(GH.dispatches) == nd0 + 1 and GH.dispatches[-1]["inputs"] == {"reihe": "robi", "thema": "Robi pflanzt Tomaten", "budget": "3"},
       "nach «So sei es»: genau dieses Video gestartet (%s)" % ((jj or {}).get("text") or e))
    j = {"cid": cid, "lang": "de", "acts": []}
    ns["ccf_run_tool"](j, "video_starten", {"action": "start", "reihe": "gus", "thema": "Gus wartet"}, "anthropic")
    ns["cc_delete"](cid)
    ok(not ns["CCVS"]["pending"].get(cid) and len(GH.dispatches) == nd0 + 1, "Gespräch gelöscht: Rückfrage weg, nichts gestartet")
    C["claude_video_on"] = False
    out, bad = ns["ccf_run_tool"]({"cid": "x", "lang": "de", "acts": []}, "video_starten", {"action": "list"}, "anthropic")
    ok(bad and "switched off" in out and not any(t.get("name") == "video_starten" for t in ns["ccf_tool_defs"]("anthropic")), "Schalter aus: Werkzeug fehlt und wird abgelehnt")
    C["claude_video_on"] = True
else:
    print("  (Claude-Teile ohne Zusatzdatei nicht geladen - Werkzeug video_starten nicht geprüft)")
# a new run + an expired one
GH.add_run(104, 4, "robi", "Robi tanzt.mp4", b"\x00\x00\x00\x18ftypmp42" + b"C" * 100)
GH.add_run(105, 5, "gus", "alt.mp4", b"\x00\x00\x00\x18ftypmp42", expired=True)
ns["vh_fetch"](manual=True, wait=True)
ok(len(mine()) == 6 and ROBI + " / Robi tanzt.mp4" in mine() and pushes == ["🎬 Video im Rucksack: Robi tanzt"] and GH.zip_gets() == n0 + 1,
   "neuer Lauf: nur dieser geholt, abgelaufener übersprungen (%s)" % pushes)
ok(ns["vh_done"]("DonElektro/Videos") == {101, 102, 104, 105}, "abgelaufener Lauf gemerkt (nicht immer wieder gefragt)")
ok(not ns["vh_mem"]().get("vs_early"), "ein Video kam: kein Abruf ausser der Reihe mehr")
# 639zzzzzzzzw: a key that reads Videos but may not start runs (403)
C["video_gh_token"] = X.NOWRITE
r = api({"action": "check"})
ok(r["ok"] and r["vs"]["start_ok"] is False and any("nicht erlaubt" in l for l in r["vs"]["lines"]), "Schlüssel ohne «Actions: Read and write»: «Zugriff prüfen» zeigt «nicht erlaubt» (%s)" % r["vs"]["lines"])
nd = len(GH.dispatches)
ok1, m, f = ns["vs_start"]({"reihe": "robi", "thema": "Robi baut ein Haus"})
ok(not ok1 and "Actions: Read and write" in T_(m, f) and "Fine-grained tokens" in T_(m, f) and len(GH.dispatches) == nd, "Start ohne Recht (403): Meldung mit den Schritten auf GitHub (%s)" % T_(m, f)[:90])
C["video_gh_token"] = X.GOOD
api({"action": "check"})
# video.yml not readable: exactly the names of VS_INPUT_NAMES (one place); another name there -> GitHub 422 -> clear message
GH.files = {"themen/bereits_gemacht.md": X.LISTE}
ns["VS"]["wf"] = {}
nd = len(GH.dispatches)
ok1, m, f = ns["vs_start"]({"reihe": "gus", "thema": "Gus ohne Workflow-Datei", "budget": "1.5"})
ok(ok1 and len(GH.dispatches) == nd + 1 and GH.dispatches[-1]["inputs"] == {"reihe": "gus", "thema": "Gus ohne Workflow-Datei", "details": "", "budget": "1.5"},
   "video.yml nicht lesbar: Eingaben nach VS_INPUT_NAMES (%s)" % (GH.dispatches[-1] if len(GH.dispatches) > nd else T_(m, f)))
ns["VS_INPUT_NAMES"]["thema"] = "topic"
ns["VS"]["wf"] = {}
ok1, m, f = ns["vs_start"]({"reihe": "gus", "thema": "Gus mit falschem Namen"})
ok(not ok1 and len(GH.dispatches) == nd + 1 and "GitHub hat den Start abgelehnt" in T_(m, f) and "Unexpected inputs" in T_(m, f) and X.GOOD not in T_(m, f),
   "anderer Eingabe-Name in VS_INPUT_NAMES geht an GitHub; 422 -> klare Meldung ohne Schlüssel (%s)" % T_(m, f))
ns["VS_INPUT_NAMES"]["thema"] = "thema"
GH.files = {".github/workflows/video.yml": X.WF, "themen/bereits_gemacht.md": X.LISTE}
ns["VS"]["wf"] = {}
ns["vh_mem_set"](vs_early=None)
# GitHub answers the start with 404 (the key sees the repository, but may not start / see the workflow): the same clear message
GH.post_code = 404
GH404 = len(GH.dispatches)
ok1, m, f = ns["vs_start"]({"reihe": "robi", "thema": "Robi und der 404"})
ok(not ok1 and "Actions: Read and write" in T_(m, f) and "Fine-grained tokens" in T_(m, f) and len(GH.dispatches) == GH404 and ns["vs_start_ok"]() is False,
   "Start mit 404: dieselbe Meldung mit den Schritten, «nicht erlaubt» gemerkt (%s)" % T_(m, f)[:80])
GH.post_code = 0
api({"action": "check"})
ok(ns["vs_start_ok"]() is True, "nach dem Beheben: «Zugriff prüfen» zeigt wieder «erlaubt»")
# the switch of the tool in the central settings (Menü-Umbau 639zzzzzzzzz)
if "MZ_ITEMS" in ns:
    ok(any(x["key"] == "claude_video_on" and x["sub"] == "tools" for x in ns["MZ_ITEMS"]), "Schalter «Videos starten» in Einstellungen › Claude › Werkzeuge")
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
ok(not any(t in blob for t in (X.GOOD, X.NOACC, X.BAD, X.NOWRITE, X.NOCONT, "OHNECONTENTS", "VIDEOSLESEN", "NURMOTIONWATCH", "NURLESEN")), "Schlüssel nie im Protokoll / in Antworten")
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
                    ctx.add_init_script(LK_AUF)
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
                    pg.wait_for_function("() => /Erstellen/.test((document.querySelector('#vhpanel .vs-go') || {}).textContent || '')", timeout=30000)
                    vt = pg.inner_text("#vhpanel .vs-box")
                    ok("Neues Video" in vt and "Reihe" in vt and "Thema" in vt and "Budget" in vt and "Bereits gemacht" in vt and pg.is_disabled("#vhpanel .vs-go")
                       and pg.input_value("#vhpanel .vs-budget") == "2", "%s: Feld «🎬 Neues Video» (Erstellen gesperrt bis zur Prüfung, Budget 2)" % name)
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
