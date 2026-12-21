#!/usr/bin/env python3
"""Test «Chatten mit Claude»: Kamera, Aufnahmen, Erinnerungen, Radio, MoveEye steuern (Teil 639zzzzk_claude_zzz_steuern) – Ersatz-Cloud, nie das echte Internet.

  A) im eigenen Prozess: Kamerabild ohne Frage abgelehnt (kein Bild an die Cloud), mit Frage ein Bild; Aufnahmen suchen (Person, Tier aus
     Sichtungen, Kamera), Vorschaubild bei Schalter aus NICHT gesendet, an = Bild; Erinnerung anlegen (0600) → Push zur Zeit, löschen nur
     nach «So sei es»; Radio starten / leiser; Steuern mit der Rechte-Liste von Blinki: frei sofort, «nie» fehlt + abgelehnt, «Rückfrage»
     erst nach der Formel (ohne Cloud), «+ PIN» nur mit PIN aus dem Feld, Formel + Ziffern geht nie an die Cloud, nach gelesenen Daten
     blockiert; Schalter aus = keine Werkzeuge; OpenAI ohne Bild-Werkzeuge.
  B) über HTTP (+ --browser 390 px / PC): PIN-Feld nur Administrator, Schalter in «⚙️ Werkzeuge», Zeile 🔦 im Chat, keine JS-Fehler.

  python3 werkzeuge/claude_steuern_test.py [--datei X.py] [--browser] [--bilder ORDNER]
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
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import ki_test as K  # noqa: E402
import claude_internet_test as T  # noqa: E402  (die Ersatz-Cloud mit tool_use)

FEHLER = K.FEHLER
ok = K.ok
KEY = T.KEY
T.SCRIPT.update({
    "XCAMNO": [[("tool", "camera_picture", {})], [("text", "Ging nicht.")]],
    "XCAMJA": [[("tool", "camera_picture", {})], [("text", "Ich sehe ein Zelt.")]],
    "XRECP": [[("tool", "recordings_search", {"what": "person"})], [("text", "Eine Person.")]],
    "XRECT": [[("tool", "recordings_search", {"what": "Fuchs"})], [("text", "Ein Fuchs.")]],
    "XRECK": [[("tool", "recordings_search", {"camera": "weitwinkel"})], [("text", "Eine.")]],
    "XPIC": [[("tool", "recording_picture", {"name": "20261206_101500_alarm.jpg"})], [("text", "Bild.")]],
    "XREMADD": [[("tool", "reminder_add", {"in_minutes": 1, "text": "Zelt abbauen"})], [("text", "Gemacht.")]],
    "XRADIO": [[("tool", "radio", {"action": "play", "station": "pilatus"}), ("tool", "radio", {"action": "volume", "change": -10})], [("text", "Läuft leiser.")]],
    "XLICHT": [[("tool", "mw_light", {"light": "white", "on": True})], [("text", "Licht an.")]],
    "XPATROL": [[("tool", "mw_patrol", {"on": True})], [("text", "Schreib die Formel.")]],
    "XTAINT": [[("tool", "recordings_search", {})], [("tool", "mw_light", {"light": "white", "on": True})], [("text", "Ging nicht.")]],
})

TEIL_A = r'''
import json, os, sys, time, types
sys.path.insert(0, os.environ["KI_HIER"])
import ki_test as K
import claude_steuern_test as S
T = S.T
src = open(sys.argv[1], encoding="utf-8").read()
i = src.rfind('\nif __name__ == "__main__":')
ns = {"__name__": "mw_ccs_a", "__file__": os.path.abspath(sys.argv[1])}
exec(compile(src[:i], sys.argv[1], "exec"), ns)
ok = K.ok
C = ns["CFG"]
cl = T.Cloud()
rec = os.path.join(os.environ["KI_TMP"], "rec"); os.makedirs(rec, exist_ok=True)
C.update(lang="de", blinki_cloud_url=cl.url, blinki_cloud_key=T.KEY, blinki_cloud_model="claude-sonnet-5-5", blinki_cloud_fmt="anthropic", tausch_on=True,
         claude_web_on=False, claude_code_on=False, claude_files_on=False, claude_mem_on=False, claude_info_on=False, record_dir=rec, blinki_rights={})
ns["CC"]["dir"] = os.path.join(os.environ["KI_TMP"], "cc")
logs = []
_le = ns["log_event"]
ns["log_event"] = lambda kind, msg, *a, **k: (logs.append(str(msg)), _le(kind, msg, *a, **k))[1]
pushes = []
class N:
    @staticmethod
    def configured():
        return True
    def info(self, text, title="", **k):
        pushes.append((title, text))
ns["WATCH_REF"]["w"] = types.SimpleNamespace(notifier=N(), frame_out=None, frame_raw=None, rec_name="")
ns["blinki_cloud_image"] = lambda: "QUJDRA=="
radio = []
ns["radio_play"] = lambda sid=None, who="web", wake=False, vol=None: (radio.append(("play", sid, who)), (True, ""))[1]
def ask(q, cid="", voice=False):
    j, e = ns["cc_ask"](cid, q, None, "", "de", voice)
    if j is None:
        return None, e
    t = time.time()
    while time.time() - t < 60 and not j.get("fin"):
        time.sleep(0.05)
    return j, e
def has_img(reqs):
    return '"type": "image"' in json.dumps([r["body"].get("messages") for r in reqs])
def names(b):
    return [t.get("name") for t in b.get("tools") or []]
def last_result(n0):
    for r in cl.reqs[n0:][::-1]:
        m = (r["body"].get("messages") or [])[-1]
        if isinstance(m.get("content"), list) and any(b.get("type") == "tool_result" for b in m["content"]):
            return [b for b in m["content"] if b.get("type") == "tool_result"]
    return []
ok(C["claude_rec_pics"] is False and C["claude_cam_on"] is True and C["claude_ctl_on"] is True and "claude_rec_pics" in ns["USER_SETTINGS_DENY"], "ab Werk: Bilder aus Aufnahmen AUS, sonst an, nur Administrator")
# ---- camera
n0 = len(cl.reqs); j, e = ask("XCAMNO bitte das Licht prüfen")
b = cl.reqs[n0]["body"]
ok("camera_picture" in names(b) and "ONLY when the user's CURRENT message" in b["system"], "Werkzeug + Systemtext: Kamerabild nur auf Frage")
r = last_result(n0)
ok(r and r[0].get("is_error") and "REFUSED" in json.dumps(r) and not has_img(cl.reqs[n0:]), "Kamerabild ohne Frage abgelehnt, kein Bild an die Cloud")
ok(any(a.get("k") == "dev" and a.get("op") == "cam_no" and not a["ok"] for a in j["acts"]) and any("camera picture refused" in x for x in logs), "Zeile im Chat + Protokoll (abgelehnt)")
n0 = len(cl.reqs); j, e = ask("XCAMJA was siehst du gerade?")
ok(has_img(cl.reqs[n0:]) and "QUJDRA==" in json.dumps(cl.reqs[-1]["body"]["messages"]), "mit Frage: ein Bild im Werkzeug-Ergebnis")
ok(any(a.get("op") == "cam" and a["ok"] and "📷" == a.get("ic") for a in j["acts"]) and any("camera picture sent" in x for x in logs), "📷 Zeile + Protokoll")
n0 = len(cl.reqs); ask("Hallo nochmals")
ok(not has_img(cl.reqs[n0:]), "das Bild geht nicht mit dem Verlauf wieder mit")
# ---- recordings
import cv2, numpy as np
for nm, meta in (("20261206_101500_alarm.jpg", {"persons": 1, "source": "Kopfkamera", "duration": 10}),
                 ("20261205_090000_fuchs.jpg", {"persons": 0, "source": "Weitwinkel", "duration": 10})):
    cv2.imwrite(os.path.join(rec, nm), np.full((120, 160, 3), 90, np.uint8))
    json.dump(meta, open(os.path.join(rec, nm[:-4] + ".json"), "w"))
ns["SIGHT"]["loaded"] = True
ns["SIGHT"]["list"] = [{"id": "a1", "label": "fox", "kind": "animal", "start": "2026-12-05T09:00:02", "end": "2026-12-05T09:00:08", "dur": 6}]
n0 = len(cl.reqs); j, e = ask("XRECP wer war da?")
t = json.dumps(last_result(n0))
ok("20261206_101500_alarm.jpg" in t and "20261205_090000_fuchs.jpg" not in t and "DATA" in t, "Aufnahmen: Person gefunden, Fuchs nicht (%s)" % t[:200])
ok(not has_img(cl.reqs[n0:]) and "recording_picture" not in names(cl.reqs[n0]["body"]), "Schalter Bilder aus: kein Vorschau-Werkzeug, kein Bild")
ok(any(a.get("op") == "rec" and a.get("ic") == "🎞" for a in j["acts"]), "🎞 Zeile im Chat")
n0 = len(cl.reqs); ask("XRECT Fuchs?"); t = json.dumps(last_result(n0))
ok("20261205_090000_fuchs.jpg" in t and "fox" in t and "alarm.jpg" not in t, "Art aus den Sichtungen (Fuchs)")
n0 = len(cl.reqs); ask("XRECK nur Weitwinkel"); t = json.dumps(last_result(n0))
ok("fuchs.jpg" in t and "alarm.jpg" not in t, "Filter Kamera")
n0 = len(cl.reqs); j, e = ask("XPIC zeig das Bild")
ok(not has_img(cl.reqs[n0:]) and "REFUSED" in json.dumps(last_result(n0)), "Vorschaubild bei Schalter aus NICHT gesendet (auch bei einem Aufruf)")
C["claude_rec_pics"] = True
n0 = len(cl.reqs); j, e = ask("XPIC zeig das Bild")
ok(has_img(cl.reqs[n0:]) and "recording_picture" in names(cl.reqs[n0]["body"]) and any(a.get("op") == "pic" for a in j["acts"]), "Schalter an: Vorschaubild gesendet")
C["claude_rec_pics"] = False
# ---- reminders
j, e = ask("XREMADD erinnere mich")
f = os.path.join(ns["DATA_DIR"], "claude_erinnerungen.json")
lst = json.load(open(f))
ok(len(lst) == 1 and lst[0]["text"] == "Zelt abbauen" and oct(os.stat(f).st_mode & 0o777) == "0o600", "Erinnerung gespeichert (0600)")
ok(any(a.get("op") == "rem" and a.get("ic") == "⏰" for a in j.get("acts") or []), "⏰ Zeile im Chat (%s)" % str(((j or {}).get("err"), e, (j or {}).get("text"))))
ok(ns["ccs_rem_due"](time.time()) == 0 and not pushes, "vor der Zeit: kein Push")
ok(ns["ccs_rem_due"](time.time() + 120) == 1 and pushes and "Zelt abbauen" in pushes[-1][1] and "⏰" in pushes[-1][0], "zur Zeit: Push über den vorhandenen Weg (%s)" % pushes)
ok(ns["ccs_rem_due"](time.time() + 240) == 0 and len(pushes) == 1, "nur einmal gesendet")
rid = lst[0]["id"]
T.SCRIPT["XREMDEL"] = [[("tool", "reminder_delete", {"id": rid})], [("text", "Schreib die Formel.")]]
j, e = ask("XREMDEL weg damit"); cid = j["cid"]
ok(any(x["id"] == rid for x in ns["ccs_rem_load"]()) and any(a.get("op") == "rem_ask" for a in j["acts"]), "löschen: noch nichts gelöscht")
ask("nein doch nicht", cid)
ok(any(x["id"] == rid for x in ns["ccs_rem_load"]()), "andere Antwort: nicht gelöscht")
ask("XREMDEL weg damit", cid); n1 = len(cl.reqs); j, e = ask("So sei es", cid)
ok(not any(x["id"] == rid for x in ns["ccs_rem_load"]()) and len(cl.reqs) == n1 and "gelöscht" in j["text"], "nach «So sei es» gelöscht, ohne Cloud (%s)" % j["text"])
# ---- radio
C["radio_volume"] = 40
j, e = ask("XRADIO Radio Pilatus leiser")
ok(radio and radio[-1][1] == "pilatus" and C["radio_volume"] == 30 and sum(1 for a in j["acts"] if a.get("ic") == "📻") == 2, "📻 Radio gestartet und leiser (%s, %s)" % (radio, C["radio_volume"]))
# ---- control: free, never, ask, pin
C["light_white"] = "off"
j, e = ask("XLICHT mach Licht")
ok(C["light_white"] == "on" and any(a.get("op") == "ctl" and a["ok"] and a.get("ic") == "🔦" for a in j["acts"]) and any("Chat with Claude control" in x and "light" in x for x in logs),
   "frei: Licht sofort an, 🔦 Zeile + Protokoll")
C["light_white"] = "off"; C["blinki_rights"] = {"light": "never"}
n0 = len(cl.reqs); j, e = ask("XLICHT mach Licht")
ok("mw_light" not in names(cl.reqs[n0]["body"]) and C["light_white"] == "off" and "REFUSED" in json.dumps(last_result(n0)), "«nie»: Werkzeug fehlt, Aufruf abgelehnt, Licht bleibt aus")
C["blinki_rights"] = {"patrol": "ask"}; C["patrol"] = False
n0 = len(cl.reqs); j, e = ask("XPATROL bitte"); cid = j["cid"]
ok(C["patrol"] is False and "NEEDS CONFIRMATION" in json.dumps(last_result(n0)) and any(a.get("op") == "ask" for a in j["acts"]), "«Rückfrage»: noch nichts")
n1 = len(cl.reqs); j, e = ask("So sei es", cid)
ok(C["patrol"] is True and len(cl.reqs) == n1 and "Erledigt" in j["text"], "nach «So sei es» ausgeführt, ohne Cloud (%s)" % j["text"])
C["patrol"] = False
j, e = ask("XPATROL bitte", cid); ask("nein", cid)
ok(C["patrol"] is False, "ohne Formel: nichts")
C["blinki_rights"] = {"patrol": "pin"}; C["protect_pin"] = ""
ns["protect_pin_set"]("4711")
j, e = ask("XPATROL bitte", cid)
ok(any(a.get("op") == "ask_pin" for a in j["acts"]), "«+ PIN»: Zeile mit PIN-Feld")
n1 = len(cl.reqs); j, e = ask("So sei es 4711", cid)
conv = ns["cc_load"](cid)
ok(len(cl.reqs) == n1 and C["patrol"] is False and not K.ziffern_in("4711", conv, *logs), "Formel + Ziffern: nie an die Cloud, nicht gespeichert, nichts gemacht")
j, e = ask("XPATROL bitte", cid)
j, e = ask("So sei es", cid)
ok(C["patrol"] is False and "PIN" in j["text"], "ohne PIN aus dem Feld: noch nicht")
ok(ns["ccs_pin"](cid, "1234")[0], "PIN aus dem Feld angenommen")
j, e = ask("So sei es", cid)
ok(C["patrol"] is False and "falsch" in j["text"].lower(), "falsche PIN: nicht gemacht (%s)" % j["text"])
j, e = ask("XPATROL bitte", cid); ns["ccs_pin"](cid, "4711"); j, e = ask("So sei es", cid)
ok(C["patrol"] is True and not K.ziffern_in("4711", ns["cc_load"](cid), *logs), "richtige PIN aus dem Feld + Formel: gemacht")
ns["PROTECT"]["pin_fails"] = []
# ---- after reading data no action
C["blinki_rights"] = {}; C["light_white"] = "off"
n0 = len(cl.reqs); j, e = ask("XTAINT suche und Licht")
ok(C["light_white"] == "off" and "BLOCKED" in json.dumps(last_result(n0)), "nach gelesenen Daten in derselben Antwort: keine Aktion")
# ---- switches, OpenAI
for k in ("claude_cam_on", "claude_rec_on", "claude_remind_on", "claude_radio_on", "claude_ctl_on", "claude_log_on", "claude_alm_on", "claude_map_on", "claude_diag_on", "claude_pack_on",
          "claude_show_on", "claude_form_on", "claude_term_on", "claude_knowledge_on"):
    C[k] = False
n0 = len(cl.reqs); ask("Hallo ohne alles")
ok("tools" not in cl.reqs[n0]["body"], "alle Schalter aus: keine Werkzeuge")
for k in ("claude_cam_on", "claude_rec_on", "claude_remind_on", "claude_radio_on", "claude_ctl_on"):
    C[k] = True
C["claude_rec_pics"] = True
on = [t["function"]["name"] for t in ns["ccf_tool_defs"]("openai")]
ok("radio" in on and "reminder_add" in on and "mw_light" in on and "camera_picture" not in on and "recording_picture" not in on, "OpenAI: ohne Bild-Werkzeuge")
ok(T.KEY not in "".join(logs), "Schlüssel nie im Protokoll")
print("RESULT " + json.dumps(K.FEHLER))
'''


def teil_a(datei, tmp):
    print("A) im eigenen Prozess: Kamera, Aufnahmen, Erinnerungen, Radio, Steuern", flush=True)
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


def teil_b(datei, tmp, browser, bilder):
    print("B) über HTTP" + (" + Browser 390 px / PC" if browser else ""), flush=True)
    cl = T.Cloud()
    cfg = {"blinki_cloud_fmt": "anthropic", "blinki_cloud_url": cl.url, "blinki_cloud_model": "claude-sonnet-5-5", "blinki_cloud_key": KEY,
           "blinki_rights": {"patrol": "ask"}}
    p, base, op = K.start_mw(datei, tmp, "bcfg", cfg, model=False)
    try:
        api = lambda path, d=None, u="admin", pw=K.PW: K.http_api(op, base, path, d, u, pw)
        c, r = api("/api/claude/pin", {"cid": "x", "pin": "1234"}, "gast", "gast-pw-123")
        ok(c == 403, "Gast: PIN-Feld gesperrt (%d)" % c)
        c, r = api("/api/claude/pin", {"cid": "x", "pin": "1234"})
        ok(c == 400 and r.get("error"), "Administrator: ohne wartende Aktion abgelehnt")
        c, r = api("/api/claude/tools", {"action": "set", "key": "claude_rec_pics", "value": True})
        c2, r2 = api("/api/claude/tools", {"action": "set", "key": "claude_rec_pics", "value": False})
        more = {x["key"]: x for x in (r2.get("tools") or {}).get("more") or []}
        ok(c == 200 and c2 == 200 and set(more) >= {"claude_cam_on", "claude_rec_on", "claude_rec_pics", "claude_remind_on", "claude_radio_on", "claude_ctl_on"}
           and more["claude_rec_pics"]["on"] is False, "Schalter über /api/claude/tools")
        c, r = api("/api/claude/ask", {"q": "XPATROL bitte"})
        cid = r.get("cid"); conv = wait_job(api, cid)
        acts = [a for m in (conv or {}).get("msgs") or [] for a in m.get("acts") or []]
        ok(any(a.get("k") == "dev" and a.get("op") == "ask" for a in acts), "über HTTP: Rückfrage als Zeile")
        if browser:
            from playwright.sync_api import sync_playwright
            os.makedirs(bilder, exist_ok=True)
            with sync_playwright() as pw:
                br = pw.chromium.launch(args=["--no-proxy-server"])
                for name, vp, mob in (("handy", {"width": 390, "height": 844}, True), ("pc", {"width": 1280, "height": 900}, False)):
                    ctx = br.new_context(viewport=vp, device_scale_factor=2 if mob else 1, is_mobile=mob, has_touch=mob, color_scheme="dark",
                                         http_credentials={"username": "admin", "password": K.PW}, locale="de-CH")
                    ctx.route(re.compile(r"^https?://(?!127\.0\.0\.1).*"), lambda r: r.abort())
                    ctx.add_init_script("try{localStorage.setItem('mw-cc-top-open','1')}catch(e){}")   # 4.55: the upper block of the chat open (closed by default)
                    pg = ctx.new_page(); errs = []
                    pg.on("pageerror", lambda e: errs.append(str(e)))
                    pg.add_init_script("try { localStorage.setItem('mw-cc-cur', %s); } catch (e) {}" % json.dumps(cid))
                    pg.goto(base + "/claude", wait_until="domcontentloaded")
                    pg.wait_for_function("() => [...document.querySelectorAll('.cc-xf')].some(x => x.textContent.includes('🔦'))", timeout=30000)
                    K.weg(pg)
                    rows = pg.evaluate("() => [...document.querySelectorAll('.cc-xf')].map(x => x.textContent)")
                    ok(any("🔦" in x and "So sei es" in x for x in rows), "%s: Zeile 🔦 mit der Formel (%s)" % (name, rows[:3]))
                    pg.locator(".cc-xf").first.scroll_into_view_if_needed()
                    pg.screenshot(path=os.path.join(bilder, "steuern_chat_%s.png" % name))
                    pg.evaluate("() => window.scrollTo(0, 0)")
                    pg.locator("#cc-tl > summary").click(); pg.wait_for_timeout(300)
                    txt = pg.evaluate("() => document.getElementById('cc-tl').textContent")
                    ok(pg.locator("#cc-tl .tg[data-ccs]").count() == 16 and "Projektwissen" in txt and "Kamerabild ansehen" in txt and "Zugriff auf ganzen Rucksack" in txt and "Videos starten" in txt and "Bilder aus Aufnahmen an Claude" in txt
                       and "MoveEye steuern" in txt and "Fragebogen-Karten" in txt and pg.locator('#cc-tl a[href="/blinki/kann"]').count() == 1,
                       "%s: «⚙️ Werkzeuge»: 16 Schalter (mit 📚 Projektwissen, 639zzzzk_claude_zzzzzzzzz_wissen, 🎒 ganzer Rucksack, 639zzzzk_claude_zzzzzzz_rucksack, 🎬 Videos starten, 639zzzzk_claude_zzzz_video, 5 «nur lesen», 639zzzzk_claude_zzzz_lesen, "
                       "🖼 zeigen + 📋 Fragebogen, 639zzzzk_claude_zzzzz_zeigen) + Rechte-Liste" % name)
                    ok(not pg.locator('#cc-tl .tg[data-ccs="claude_rec_pics"] input').is_checked(), "%s: Bilder aus Aufnahmen ab Werk aus" % name)
                    pg.locator("#cc-tl .tg[data-ccs]").last.scroll_into_view_if_needed()
                    pg.screenshot(path=os.path.join(bilder, "steuern_werkzeuge_%s.png" % name))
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
        cl.httpd.shutdown()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--browser", action="store_true")
    ap.add_argument("--nur", default="a,b")
    ap.add_argument("--bilder", default=os.path.join(tempfile.gettempdir(), "claude_steuern_bilder"))
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                               key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1])
    print("Claude: Kamera, Aufnahmen, Erinnerungen, Radio, Steuern · " + os.path.basename(datei), flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_ccs_")
    try:
        if "a" in a.nur:
            teil_a(datei, tmp)
        if "b" in a.nur:
            teil_b(datei, tmp, a.browser, a.bilder)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("Claude: Kamera, Aufnahmen, Erinnerungen, Radio, Steuern: " + ("OK" if not FEHLER else "%d FEHLER" % len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
