#!/usr/bin/env python3
"""Test «Chatten mit Claude»: Bilder / Videos im Chat zeigen und Fragebogen-Karten (Teil 639zzzzk_claude_zzzzz_zeigen) – Ersatz-Cloud,
nie das echte Internet.

  A) im eigenen Prozess: show_media find (Rucksack «Für alle» + eigene des Administrators, nie «Nur für mich» anderer; Aufnahmen),
     show (Video aus «🎬 Videos › Gus» über den Pfad, Galerie Rucksack + Aufnahme + Kamerabild), Pfade ausserhalb («../», «/etc», Datei
     «Nur für mich» anderer) abgelehnt; question_card: Fragen erst nach «Los», höchstens 4 pro Runde, 2–4 Möglichkeiten, empfohlene
     zuerst, eine Karte pro Antwort, Systemtext mit den Regeln, Vermerk im Verlauf; Schalter aus; OpenAI-Format; Selbsttest des Teils.
  B) über HTTP: Video im Chat (Adresse /tausch/view mit video/mp4), Gast / Kind gesperrt (/api/claude/form, /api/claude/conv),
     Fragebogen mit 2 Runden + Schlussfrage über POST /api/claude/form: jede Antwort kommt bei Claude an, Karte bleibt beantwortet,
     zweimal beantworten abgelehnt.
     --browser: Handy 390 × 844 und PC 1280: Video mit playsinline, Galerie-Kacheln, gross ansehen + ‹ Zurück, Fragebogen durchklicken
     (Los → Runde 1 → Runde 2 → ✅ OK), beantwortete Karten grau, keine JS-Fehler, keine waagrechte Bildlaufleiste.

  python3 werkzeuge/claude_zeigen_test.py [--datei X.py] [--nur a,b] [--browser] [--bilder ORDNER]
"""
import argparse
import base64
import glob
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
import claude_internet_test as T  # noqa: E402  (die Ersatz-Cloud mit tool_use)

FEHLER = K.FEHLER
ok = K.ok
KEY = T.KEY
VID = "1" * 16                                   # 🎬 Videos › Gus / Gus_Scraping_Car_Windows.mp4 («Für alle»)
FOTO = "2" * 16                                  # Ferien / See.jpg («Für alle»)
GEHEIM = "3" * 16                                # Ferien / Geheim.jpg («Nur für mich» von anna)
MEIN = "4" * 16                                  # Mein.jpg («Nur für mich» des Administrators)
REC = "20261207_101500_alarm.jpg"
GUS = "🎬 Videos › Gus"
Q1 = [{"text": "Wo zelten?", "options": [{"label": "Am Fluss"}, {"label": "Am See", "recommended": True}]},
      {"text": "Was mitnehmen?", "multi": True, "options": [{"label": "Zelt", "recommended": True}, {"label": "Kocher"}, {"label": "Karte"}]},
      {"text": "Wer macht es?", "options": [{"label": "Pi-Claude", "recommended": True}, {"label": "Koordinator"}, {"label": "Ich selbst"}]}]
Q2 = [{"text": "Wann los?", "options": [{"label": "Morgen", "recommended": True}, {"label": "Übermorgen"}]}]
T.SCRIPT.update({
    "XFIND": [[("tool", "show_media", {"action": "find", "source": "backpack", "query": "gus"})], [("text", "Gefunden.")]],
    "XALLE": [[("tool", "show_media", {"action": "find", "source": "backpack"})], [("text", "Alles.")]],
    "XRECF": [[("tool", "show_media", {"action": "find", "source": "recordings"})], [("text", "Aufnahmen.")]],
    "zur Verfügung stellen": [[("tool", "show_media", {"action": "show", "items": [GUS + "/Gus_Scraping_Car_Windows.mp4"]})], [("text", "Hier ist das Video.")]],
    "XGAL": [[("tool", "show_media", {"action": "show", "items": ["bp:" + FOTO, "rec:" + REC, "camera"], "caption": "Die letzten Bilder"})], [("text", "Galerie.")]],
    "XBAD": [[("tool", "show_media", {"action": "show", "items": ["../../etc/passwd", "/etc/passwd", "bp:" + GEHEIM, "Geheim.jpg", "rec:../x.jpg"]})], [("text", "Nichts.")]],
    "XMEIN": [[("tool", "show_media", {"action": "show", "items": ["bp:" + MEIN]})], [("text", "Deins.")]],
    "XZUVIEL": [[("tool", "show_media", {"action": "show", "items": ["camera"] * 7})], [("text", "Zu viel.")]],
    "XFRUEH": [[("tool", "question_card", {"stage": "questions", "title": "Ferien", "questions": Q2})], [("text", "Erst ankündigen.")]],
    "XANN": [[("tool", "question_card", {"stage": "announce", "title": "Ferien", "rounds": 2, "questions_total": 4, "intro": "Kurz planen."})],
             [("text", "Tippe «Los».")]],
    "📋 Los": [[("tool", "question_card", {"stage": "questions", "title": "Ferien", "round": 1, "questions": Q1})], [("text", "Runde 1.")]],
    "Runde 1/2": [[("tool", "question_card", {"stage": "questions", "title": "Ferien", "round": 2, "questions": Q2})], [("text", "Runde 2.")]],
    "Runde 2/2": [[("tool", "question_card", {"stage": "final", "title": "Ferien", "summary": "Zelt am See, morgen, Pi-Claude macht es."})], [("text", "Passt es?")]],
    "🏁 Schlussfrage": [[("text", "Gut, dann baue ich es.")]],
    "XFUENF": [[("tool", "question_card", {"stage": "questions", "title": "Ferien", "questions": Q1 + Q2 + Q2})], [("text", "Zu viele.")]],
    "XZWEI": [[("tool", "question_card", {"stage": "announce", "title": "A", "rounds": 1, "questions_total": 2}),
               ("tool", "question_card", {"stage": "announce", "title": "B", "rounds": 1, "questions_total": 2})], [("text", "Eine.")]],
})


def rucksack(root):
    """the test files of the backpack (no thumbnails: thumb False)"""
    os.makedirs(os.path.join(root, "f"), exist_ok=True)

    def put(fid, name, area, owner, folder, data):
        open(os.path.join(root, "f", fid + ".bin"), "wb").write(data)
        json.dump({"id": fid, "name": name, "area": area, "owner": owner, "owner_name": owner.title(), "size": len(data), "folder": folder,
                   "t": int(time.time()), "thumb": False}, open(os.path.join(root, "f", fid + ".json"), "w"))
    put(VID, "Gus_Scraping_Car_Windows.mp4", "all", "admin", GUS, MP4)
    put(FOTO, "See.jpg", "all", "admin", "Ferien", JPG)
    put(GEHEIM, "Geheim.jpg", "mine", "anna", "Ferien", JPG)
    put(MEIN, "Mein.jpg", "mine", "admin", "", JPG)
    json.dump([{"name": "🎬 Videos", "by": "admin", "by_name": "Admin", "t": 1}, {"name": GUS, "by": "admin", "by_name": "Admin", "t": 1},
               {"name": "Ferien", "by": "admin", "by_name": "Admin", "t": 1}], open(os.path.join(root, "ordner.json"), "w"))


def _jpg():
    try:
        import cv2
        import numpy as np
        img = np.zeros((90, 160, 3), np.uint8); img[:, :80] = (40, 160, 220); img[30:60, 100:140] = (240, 240, 240)
        return cv2.imencode(".jpg", img)[1].tobytes()
    except Exception:                            # a tiny valid JPEG (1 × 1)
        return base64.b64decode("/9j/4AAQSkZJRgABAQEASABIAAD/2wBDAP//////////////////////////////////////////////////////////////////////////////////////"
                                "wgALCAABAAEBAREA/8QAFBABAAAAAAAAAAAAAAAAAAAAAP/aAAgBAQABPxA=")


JPG = _jpg()
MP4 = b"\x00\x00\x00\x18ftypmp42\x00\x00\x00\x00mp42isom" + b"\x00" * 200      # only the head: the type counts, not the content

TEIL_A = r'''
import json, os, sys, time, types
sys.path.insert(0, os.environ["KI_HIER"])
import ki_test as K
import claude_zeigen_test as S
T = S.T
src = open(sys.argv[1], encoding="utf-8").read()
i = src.rfind('\nif __name__ == "__main__":')
ns = {"__name__": "mw_ccz_a", "__file__": os.path.abspath(sys.argv[1])}
exec(compile(src[:i], sys.argv[1], "exec"), ns)
ok = K.ok
C, TZ = ns["CFG"], ns["TZ"]
cl = T.Cloud()
rec = os.path.join(os.environ["KI_TMP"], "rec"); os.makedirs(rec, exist_ok=True)
C.update(lang="de", blinki_cloud_url=cl.url, blinki_cloud_key=T.KEY, blinki_cloud_model="claude-sonnet-5-5", blinki_cloud_fmt="anthropic", tausch_on=True,
         claude_web_on=False, claude_code_on=False, claude_files_on=False, claude_mem_on=False, claude_info_on=False, claude_cam_on=False,
         claude_rec_on=False, claude_remind_on=False, claude_radio_on=False, claude_ctl_on=False, claude_video_on=False, record_dir=rec, blinki_rights={})
ns["CC"]["dir"] = os.path.join(os.environ["KI_TMP"], "cc")
ns["WATCH_REF"]["w"] = types.SimpleNamespace(notifier=None, frame_out=None, frame_raw=None, rec_name="")
logs = []
_le = ns["log_event"]
ns["log_event"] = lambda kind, msg, *a, **k: (logs.append(str(msg)), _le(kind, msg, *a, **k))[1]
def ask(q, cid=""):
    j, e = ns["cc_ask"](cid, q, None, "", "de", False)
    if j is None:
        return None, e
    t = time.time()
    while time.time() - t < 60 and not j.get("fin"):
        time.sleep(0.05)
    return j, e
def names(b):
    return [t.get("name") for t in b.get("tools") or []]
def last_result(n0):
    for r in cl.reqs[n0:][::-1]:
        m = (r["body"].get("messages") or [])[-1]
        if isinstance(m.get("content"), list) and any(b.get("type") == "tool_result" for b in m["content"]):
            return [b for b in m["content"] if b.get("type") == "tool_result"]
    return []
def res(q, cid=""):
    n0 = len(cl.reqs); j, e = ask(q, cid)
    return j, last_result(n0), n0
ok(C.get("claude_show_on") is True and C.get("claude_form_on") is True and "claude_show_on" in ns["USER_SETTINGS_DENY"], "ab Werk an, nur Administrator")
root = ns["_tz_load"]()
ok(bool(root), "Rucksack da")
S.rucksack(root)
TZ["files"] = None
open(os.path.join(rec, S.REC), "wb").write(S.JPG)
# ---- 🖼 find
j, r, n0 = res("XFIND gibt es Videos von Gus?")
b = cl.reqs[n0]["body"]; t = json.dumps(r, ensure_ascii=False)
ok("show_media" in names(b) and "question_card" in names(b) and "show_media shows pictures" in b["system"] and "Who does it?" in b["system"]
   and "ask the questions only after «Go»" in b["system"], "Werkzeuge + Systemtext (Regeln: ankündigen, Los, Wer, Schlussfrage)")
ok("bp:" + S.VID in t and "Gus_Scraping_Car_Windows.mp4" in t and "See.jpg" not in t, "find: Gus-Video mit Kennung (%s)" % t[:240])
j, r, n0 = res("XALLE alle Bilder"); t = json.dumps(r, ensure_ascii=False)
ok("See.jpg" in t and "Mein.jpg" in t and "Geheim" not in t and S.GEHEIM not in t, "find: «Für alle» + eigene, nie «Nur für mich» anderer (%s)" % t[:300])
j, r, n0 = res("XRECF letzte Alarm-Fotos"); t = json.dumps(r, ensure_ascii=False)
ok("rec:" + S.REC in t, "find: Aufnahmen (%s)" % t[:200])
# ---- 🖼 show
j, r, n0 = res("Kannst du mir das Video hier im Chat zur Verfügung stellen?")
sh = [a for a in j.get("acts") or [] if a.get("k") == "show"]
it = sh[0]["items"][0] if sh and sh[0].get("items") else {}
ok(it.get("kind") == "video" and it.get("raw") == "/tausch/view/" + S.VID and it.get("dl") == "/tausch/dl/" + S.VID and not r[0].get("is_error"),
   "Video über den Pfad «🎬 Videos › Gus/…» gezeigt, Adresse /tausch/view (%s)" % it)
j, r, n0 = res("XGAL zeig die letzten Bilder")
sh = [a for a in j.get("acts") or [] if a.get("k") == "show"]
its = sh[0]["items"] if sh else []
ok(len(its) == 3 and its[0]["big"] == "/tausch/dl/" + S.FOTO and its[1]["big"] == "/rec/file/" + S.REC and its[1]["small"] == "/rec/thumb/" + S.REC
   and its[2]["big"].startswith("/snapshot.jpg?t=") and sh[0]["cap"] == "Die letzten Bilder", "Galerie: Rucksack + Aufnahme + Kamerabild (%s)" % its)
ok("Galerie" in j["text"] and "showed in the chat" in ns["ccf_acts_note"](j["acts"]), "Vermerk im Verlauf")
j, r, n0 = res("XBAD zeig /etc/passwd"); t = json.dumps(r, ensure_ascii=False)
ok(not any(a.get("k") == "show" for a in j.get("acts") or []) and r and r[0].get("is_error") and "REFUSED: no paths" in t and "root:" not in t,
   "Pfade ausserhalb / «Nur für mich» anderer abgelehnt (%s)" % t[:300])
j, r, n0 = res("XMEIN mein Bild")
ok(any(a.get("k") == "show" for a in j.get("acts") or []), "eigene Datei des Administrators gezeigt")
j, r, n0 = res("XZUVIEL")
ok(r and r[0].get("is_error") and "at most 6" in json.dumps(r), "höchstens 6 pro Karte")
# ---- 📋 question cards
j, r, n0 = res("XFRUEH frag mich")
cid0 = j["cid"]
ok(r and r[0].get("is_error") and "announce" in json.dumps(r) and not any(a.get("k") == "form" for a in j.get("acts") or []), "Fragen ohne Ankündigung abgelehnt")
j, r, n0 = res("XANN plane die Ferien")
cid = j["cid"]
f = [a for a in j.get("acts") or [] if a.get("k") == "form"]
ok(f and f[0]["stage"] == "announce" and f[0]["rounds"] == 2 and f[0]["n"] == 4 and f[0]["ans"] is None, "Ankündigung: 2 Runden, 4 Fragen")
j2, r, n0 = res("XFRUEH los geht noch nicht", cid)
ok(r and r[0].get("is_error") and "Go" in json.dumps(r), "Fragen vor «Los» abgelehnt")
txt, keep, why = ns["ccq_answer"](cid, f[0]["id"], {"go": True}, "de")
ok(txt and txt.startswith("📋 Los") and keep["go"] is True, "Antwort «Los» (%s)" % txt)
ok(ns["ccq_mark"](cid, f[0]["id"], keep) and ns["ccq_answer"](cid, f[0]["id"], {"go": True}, "de")[2] == "This card was already answered.", "Karte merkt die Antwort, zweimal nicht")
j, r, n0 = res(txt, cid)
q = [a for a in j.get("acts") or [] if a.get("k") == "form"]
ok(q and q[0]["stage"] == "questions" and len(q[0]["qs"]) == 3 and q[0]["qs"][0]["opts"][0]["t"] == "Am See" and q[0]["qs"][0]["opts"][0]["rec"]
   and q[0]["qs"][1]["multi"] and q[0]["round"] == 1 and q[0]["rounds"] == 2, "Runde 1: 3 Fragen, empfohlene zuerst, Mehrfachauswahl")
bad = ns["ccq_answer"](cid, q[0]["id"], {"sel": [[0, 1], [0], [0]], "own": ["", "", ""]}, "de")
ok(bad[0] is None, "einfache Auswahl: zwei Antworten abgelehnt")
bad = ns["ccq_answer"](cid, q[0]["id"], {"sel": [[0], [], [0]], "own": ["", "", ""]}, "de")
ok(bad[0] is None, "jede Frage braucht eine Antwort")
txt, keep, why = ns["ccq_answer"](cid, q[0]["id"], {"sel": [[0], [0, 2], []], "own": ["", "", "Mein Bruder"]}, "de")
ok(txt and "Runde 1/2" in txt and "Wo zelten? → Am See" in txt and "Zelt; Karte" in txt and "✏️ Mein Bruder" in txt, "Antwort Runde 1 als Text (%s)" % txt)
j, r, n0 = res("XFUENF", cid)
ok(r and r[0].get("is_error") and "at most 4" in json.dumps(r), "höchstens 4 Fragen pro Runde")
j, r, n0 = res("XZWEI", cid0)
ok(sum(1 for a in j.get("acts") or [] if a.get("k") == "form") == 1 and "one question card per answer" in json.dumps(r, ensure_ascii=False), "eine Karte pro Antwort")
ok("question card" in ns["ccf_acts_note"](q), "Vermerk der Karte im Verlauf")
# ---- switches, OpenAI, texts
C["claude_show_on"] = False; C["claude_form_on"] = False
on = [x["name"] for x in ns["ccf_tool_defs"]("anthropic")]
ok("show_media" not in on and "question_card" not in on, "Schalter aus: keine Werkzeuge")
j, r, n0 = res("XFIND trotzdem")
ok(r and "REFUSED" in json.dumps(r), "Schalter aus: Aufruf abgelehnt")
C["claude_show_on"] = True; C["claude_form_on"] = True
on = [x["function"]["name"] for x in ns["ccf_tool_defs"]("openai")]
ok("show_media" in on and "question_card" in on, "OpenAI: Werkzeuge da")
v = ns["ccf_view"]()
ok({"claude_show_on", "claude_form_on"} <= {x["key"] for x in v["more"]}, "2 Schalter in «⚙️ Werkzeuge»")
ok(ns["ccz_selftest"]().startswith("show_media"), "Selbsttest des Teils")
for fn in ("cc_selftest", "ccp_selftest", "ccg_selftest", "ccs_selftest", "ccvs_selftest"):   # the parts whose page / tools this part extends
    try:
        ns[fn](); ok(True, "Selbsttest %s" % fn)
    except Exception as e:
        ok(False, "Selbsttest %s: %s %s" % (fn, type(e).__name__, str(e)[:200]))
ok(T.KEY not in "".join(logs), "Schlüssel nie im Protokoll")
print("RESULT " + json.dumps(K.FEHLER))
'''


def teil_a(datei, tmp):
    print("A) im eigenen Prozess: zeigen, Fragebogen-Karten", flush=True)
    env = dict(K.env_for(tmp, os.path.join(tmp, "ahome")), KI_HIER=HIER, KI_TMP=tmp)
    p = subprocess.run([sys.executable, "-c", TEIL_A, datei], capture_output=True, text=True, env=env, cwd=tmp, timeout=900)
    print("\n".join(x for x in p.stdout.splitlines() if x.startswith("  ")), flush=True)
    m = re.search(r"^RESULT (.*)$", p.stdout, re.M)
    if not m:
        FEHLER.append("Teil A abgebrochen"); print((p.stderr or "")[-4000:]); return
    FEHLER.extend(json.loads(m.group(1)))


def wait_job(api, cid):
    t0 = time.time()
    while time.time() - t0 < 60:
        c, r = api("/api/claude/conv", {"action": "get", "id": cid})
        if c == 200 and not r["conv"]["job"]:
            return r["conv"]
        time.sleep(0.3)
    return None


def raw_get(op, url, user="admin", pw=K.PW, extra=None):
    import urllib.request as ur
    h = {"Authorization": "Basic " + base64.b64encode((user + ":" + pw).encode()).decode()}
    h.update(extra or {})
    try:
        with op.open(ur.Request(url, headers=h), timeout=30) as x:
            return x.status, dict(x.headers), x.read()
    except ur.HTTPError as e:
        return e.code, dict(e.headers), e.read()


def forms(conv):
    return [a for m in conv["msgs"] for a in m.get("acts") or [] if a.get("k") == "form"]


def user_sent(cl, n0, s):
    """the answer arrived at Claude: a request after n0 whose newest user message contains s"""
    for rq in cl.reqs[n0:]:
        for m in rq["body"].get("messages") or []:
            if m.get("role") == "user" and s in (m["content"] if isinstance(m.get("content"), str) else json.dumps(m.get("content"), ensure_ascii=False)):
                return True
    return False


def teil_b(datei, tmp, browser, bilder):
    print("B) über HTTP" + (" + Browser 390 px / PC" if browser else ""), flush=True)
    cl = T.Cloud()
    store = os.path.join(tmp, "store"); rec = os.path.join(tmp, "brec")
    os.makedirs(rec, exist_ok=True)
    S_root = os.path.join(store, "MotionWatch", "tausch")
    rucksack(S_root)
    open(os.path.join(rec, REC), "wb").write(JPG)
    cfg = {"blinki_cloud_fmt": "anthropic", "blinki_cloud_url": cl.url, "blinki_cloud_model": "claude-sonnet-5-5", "blinki_cloud_key": KEY,
           "storage_path": store, "record_dir": rec, "tausch_on": True, "claude_web_on": False, "claude_code_on": False}
    p, base, op = K.start_mw(datei, tmp, "bcfg", cfg, model=False)
    try:
        api = lambda path, d=None, u="admin", pw=K.PW: K.http_api(op, base, path, d, u, pw)
        # the recordings folder MoveEye really uses (storage_path / demo mode decide it, not record_dir): the alarm photo goes there too
        rd = (api("/api/storage")[1] or {}).get("rec_dir") or rec
        if os.path.abspath(rd) != os.path.abspath(rec):
            os.makedirs(rd, exist_ok=True); shutil.copy(os.path.join(rec, REC), os.path.join(rd, REC))
        # ---- the video of the owner's example
        c, r = api("/api/claude/ask", {"q": "Kannst du mir das Video hier im Chat zur Verfügung stellen?"})
        cid_v = r.get("cid")
        conv = wait_job(api, cid_v)
        sh = [a for m in (conv or {}).get("msgs", []) for a in m.get("acts") or [] if a.get("k") == "show"]
        ok(sh and sh[0]["items"][0].get("raw") == "/tausch/view/" + VID, "Video im Chat (%s)" % (sh[0]["items"] if sh else conv))
        st, h, b = raw_get(op, base + "/tausch/view/" + VID, extra={"Range": "bytes=0-99"})
        ok(st in (200, 206) and h.get("Content-Type", "").startswith("video/mp4"), "Video: video/mp4 über /tausch/view (%d, %s)" % (st, h.get("Content-Type")))
        c, r = api("/api/claude/ask", {"q": "XGAL zeig mir die letzten Alarm-Fotos", "cid": cid_v})
        conv = wait_job(api, cid_v)
        c, r = api("/api/claude/ask", {"q": "XBAD zeig /etc/passwd", "cid": cid_v})
        conv = wait_job(api, cid_v)
        last = conv["msgs"][-1]
        ok(not any(a.get("k") == "show" for a in last.get("acts") or []), "Pfade ausserhalb: nichts gezeigt")
        # ---- not the administrator: nothing
        for u, pw in (("gast", "gast-pw-123"), ("kind", "kind-pw-123")):
            c1, _r = api("/api/claude/form", {"cid": cid_v, "id": "0" * 10, "answer": {"go": True}}, u, pw)
            c2, _r = api("/api/claude/conv", {"action": "get", "id": cid_v}, u, pw)
            ok(c1 in (401, 403) and c2 in (401, 403), "%s: Karte / Gespräch gesperrt (%d, %d)" % (u, c1, c2))
        c, r = api("/api/claude/form", {"cid": cid_v, "id": "../../etc", "answer": {"go": True}})
        ok(c == 400, "unbekannte Karte abgelehnt (%d)" % c)
        # ---- questionnaire: 2 rounds + final question, every answer arrives at Claude
        c, r = api("/api/claude/ask", {"q": "XANN plane die Ferien"})
        cid = r.get("cid"); conv = wait_job(api, cid)
        f = forms(conv)
        ok(f and f[-1]["stage"] == "announce", "Ankündigung als Karte")
        n0 = len(cl.reqs)
        c, r = api("/api/claude/form", {"cid": cid, "id": f[-1]["id"], "answer": {"go": True}})
        ok(c == 200 and r.get("q", "").startswith("📋 Los") and r.get("ans", {}).get("go") is True, "«Los» gesendet (%d %s)" % (c, r.get("error")))
        conv = wait_job(api, cid); f = forms(conv)
        ok(user_sent(cl, n0, "📋 Los") and f[0]["ans"] and f[-1]["stage"] == "questions" and f[-1]["round"] == 1, "«Los» kam an, Runde 1 als Karte")
        c, r = api("/api/claude/form", {"cid": cid, "id": f[0]["id"], "answer": {"go": True}})
        ok(c == 400, "zweimal beantworten abgelehnt (%d)" % c)
        n0 = len(cl.reqs)
        c, r = api("/api/claude/form", {"cid": cid, "id": f[-1]["id"], "answer": {"sel": [[1], [0, 1], [0]], "own": ["", "", ""]}})
        conv = wait_job(api, cid); f = forms(conv)
        ok(c == 200 and user_sent(cl, n0, "Wo zelten? → Am Fluss") and f[-1]["stage"] == "questions" and f[-1]["round"] == 2, "Runde 1 kam an, Runde 2 als Karte (%d %s %s)" % (c, r.get("error"), [(x.get("stage"), x.get("round"), bool(x.get("ans"))) for x in f or []]))
        n0 = len(cl.reqs)
        c, r = api("/api/claude/form", {"cid": cid, "id": f[-1]["id"], "answer": {"sel": [[]], "own": ["Am Freitag"]}})
        conv = wait_job(api, cid); f = forms(conv)
        ok(c == 200 and user_sent(cl, n0, "✏️ Am Freitag") and f[-1]["stage"] == "final", "eigene Antwort kam an, Schlussfrage als Karte (%d %s %s)" % (c, r.get("error"), [(x.get("stage"), x.get("round"), bool(x.get("ans"))) for x in f or []]))
        n0 = len(cl.reqs)
        c, r = api("/api/claude/form", {"cid": cid, "id": f[-1]["id"], "answer": {"v": "more", "note": ""}})
        ok(c == 400, "✏️ Ergänzen ohne Text abgelehnt")
        c, r = api("/api/claude/form", {"cid": cid, "id": f[-1]["id"], "answer": {"v": "ok", "note": ""}})
        conv = wait_job(api, cid); f = forms(conv)
        ok(c == 200 and user_sent(cl, n0, "🏁 Schlussfrage: ✅ OK") and all(x.get("ans") for x in f) and "baue ich" in conv["msgs"][-1]["text"],
           "✅ OK kam an, alle Karten beantwortet, Claude antwortet")
        if browser:
            browser_teil(base, api, cl, cid_v, bilder)
    finally:
        p.terminate()
        try:
            p.wait(20)
        except subprocess.TimeoutExpired:
            p.kill()
        cl.httpd.shutdown()


# Claude has finished the answer (➤ instead of ⏹): the card stands already while the answer still runs, a tap then only says «wait»
FERTIG = "!document.getElementById('cc-go').classList.contains('stop')"


def browser_teil(base, api, cl, cid_v, bilder):
    from playwright.sync_api import sync_playwright
    os.makedirs(bilder, exist_ok=True)
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=["--no-proxy-server"])
        for name, vp, mob in (("handy", {"width": 390, "height": 844}, True), ("pc", {"width": 1280, "height": 900}, False)):
            c, r = api("/api/claude/ask", {"q": "XANN plane die Ferien (%s)" % name})
            cid = r.get("cid"); wait_job(api, cid)
            ctx = br.new_context(viewport=vp, device_scale_factor=2 if mob else 1, is_mobile=mob, has_touch=mob, color_scheme="dark",
                                 http_credentials={"username": "admin", "password": K.PW}, locale="de-CH")
            ctx.route(re.compile(r"^https?://(?!127\.0\.0\.1).*"), lambda r: r.abort())
            pg = ctx.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            # the open conversation (mw-cc-cur) is kept on the Pi too (/api/ui, ui_seed_script in Teil 470 writes it into the page first):
            # set it there, else the conversation of the last page (handy) or a late send of the old page wins
            api("/api/ui", {"set": {"mw-cc-cur": cid_v}})
            pg.add_init_script("try { localStorage.setItem('mw-sheet', 'full'); } catch (e) {}")
            pg.goto(base + "/claude", wait_until="domcontentloaded")
            # only the chat: the robot (639zzzzk_claude_zzzzzz_roboter) mirrors the newest pictures / cards into #mf-x (hidden outside the face mode)
            pg.wait_for_selector("#cc-chat .ccx-one video", timeout=30000)
            K.weg(pg)
            info = pg.evaluate("""() => { const v = document.querySelector('#cc-chat .ccx-one video');
              return {src: v.getAttribute('src'), pi: v.hasAttribute('playsinline'), tiles: document.querySelectorAll('#cc-chat .ccx-grid .ccx-tile').length,
                      shows: document.querySelectorAll('#cc-chat .ccx-show').length, scripts: document.querySelectorAll('#cc-chat script, #cc-chat iframe').length}; }""")
            ok(info["src"] == "/tausch/view/" + VID and info["pi"] and info["tiles"] == 3 and info["shows"] == 2 and info["scripts"] == 0,
               "%s: Video mit playsinline, Galerie 3 Kacheln, nichts aus «XBAD» (%s)" % (name, info))
            pg.locator("#cc-chat .ccx-one").first.scroll_into_view_if_needed()
            pg.screenshot(path=os.path.join(bilder, "zeigen_video_%s.png" % name))
            pg.locator("#cc-chat .ccx-grid .ccx-tile").first.click()
            pg.wait_for_function("() => !document.getElementById('cc-view').hidden && document.querySelector('#cc-vbody img')", timeout=10000)
            ok(pg.evaluate("() => document.getElementById('cc-vname').textContent") == "See.jpg", "%s: Kachel antippen = gross" % name)
            pg.click("#cc-vback")                                   # «Back» goes history.back(): wait for it, else it lands after the reload below
            pg.wait_for_function("() => document.getElementById('cc-view').hidden && !(history.state && history.state.ccv)", timeout=10000)
            pg.locator("#cc-chat .ccx-grid").first.scroll_into_view_if_needed()
            pg.screenshot(path=os.path.join(bilder, "zeigen_galerie_%s.png" % name))
            # ---- the questionnaire in the browser
            api("/api/ui", {"set": {"mw-cc-cur": cid}})
            pg.reload(wait_until="domcontentloaded")
            pg.wait_for_selector("#cc-chat .ccq .ccq-go", timeout=30000)
            pg.screenshot(path=os.path.join(bilder, "fragen_ankuendigen_%s.png" % name))
            n0 = len(cl.reqs)
            pg.click("#cc-chat .ccq .ccq-go")
            pg.wait_for_function("() => document.querySelector('#cc-chat .ccq[data-stage=questions]:not(.done) .ccq-send') && " + FERTIG, timeout=30000)
            ok(pg.evaluate("() => document.querySelector('#cc-chat .ccq[data-stage=announce]').classList.contains('done')") and user_sent(cl, n0, "📋 Los"),
               "%s: «Los» → Karte grau, Antwort kam an" % name)
            pg.locator("#cc-chat .ccq[data-stage=questions]:not(.done) .ccq-send").scroll_into_view_if_needed()
            pg.screenshot(path=os.path.join(bilder, "fragen_runde1_%s.png" % name))
            card = pg.locator("#cc-chat .ccq[data-stage=questions]:not(.done)")
            card.locator(".ccq-send").click()                     # nothing chosen: a hint, nothing sent
            pg.wait_for_timeout(300)
            ok("Bitte jede Frage" in pg.evaluate("() => document.getElementById('cc-hint').textContent"), "%s: ohne Antwort ein Hinweis" % name)
            card.locator("fieldset").nth(0).locator("label.opt").nth(0).click()
            card.locator("fieldset").nth(1).locator("label.opt").nth(1).click()
            card.locator("fieldset").nth(1).locator("label.opt").nth(2).click()
            card.locator("fieldset").nth(2).locator("input.own").fill("Mein Bruder")
            n0 = len(cl.reqs)
            card.locator(".ccq-send").click()
            pg.wait_for_function("() => document.querySelectorAll('#cc-chat .ccq[data-stage=questions]').length >= 2 && document.querySelector('#cc-chat .ccq[data-stage=questions]:not(.done)') && "
                                 + FERTIG, timeout=30000)
            ok(user_sent(cl, n0, "Wo zelten? → Am See") and user_sent(cl, n0, "Kocher; Karte") and user_sent(cl, n0, "✏️ Mein Bruder"), "%s: Runde 1 kam an" % name)
            card = pg.locator("#cc-chat .ccq[data-stage=questions]:not(.done)")
            card.locator("label.opt").nth(0).click(); card.locator(".ccq-send").click()
            pg.wait_for_function("() => document.querySelector('#cc-chat .ccq[data-stage=final]:not(.done) .ccq-ok') && " + FERTIG, timeout=30000)
            pg.locator("#cc-chat .ccq[data-stage=final]").scroll_into_view_if_needed()
            pg.screenshot(path=os.path.join(bilder, "fragen_schluss_%s.png" % name))
            n0 = len(cl.reqs)
            pg.click("#cc-chat .ccq[data-stage=final] .ccq-ok")
            pg.wait_for_function("() => document.querySelector('#cc-chat .ccq[data-stage=final]').classList.contains('done')", timeout=30000)
            pg.wait_for_function("() => [...document.querySelectorAll('.cc-ai .cc-md')].some(x => x.textContent.includes('baue ich'))", timeout=30000)
            ok(user_sent(cl, n0, "✅ OK") and pg.evaluate("() => document.querySelectorAll('#cc-chat .ccq:not(.done)').length") == 0, "%s: ✅ OK kam an, alle Karten grau" % name)
            pg.reload(wait_until="domcontentloaded")
            pg.wait_for_selector("#cc-chat .ccq", timeout=30000)
            ok(pg.evaluate("() => document.querySelectorAll('#cc-chat .ccq').length === document.querySelectorAll('#cc-chat .ccq.done').length"), "%s: nach dem Neuladen bleiben die Karten beantwortet" % name)
            w = pg.evaluate("() => document.documentElement.scrollWidth")
            ok(w <= vp["width"], "%s: keine waagrechte Bildlaufleiste (%d)" % (name, w))
            ok(not errs, "%s: keine JS-Fehler %s" % (name, errs[:2]))
            ctx.close()
        br.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--browser", action="store_true")
    ap.add_argument("--nur", default="a,b")
    ap.add_argument("--bilder", default=os.path.join(tempfile.gettempdir(), "claude_zeigen_bilder"))
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                               key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1])
    print("Claude: Bilder / Videos zeigen und Fragebogen-Karten · " + os.path.basename(datei), flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_ccz_")
    try:
        if "a" in a.nur:
            teil_a(datei, tmp)
        if "b" in a.nur:
            teil_b(datei, tmp, a.browser, a.bilder)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("Claude: Bilder / Videos zeigen und Fragebogen-Karten: " + ("OK" if not FEHLER else "%d FEHLER" % len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
