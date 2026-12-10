#!/usr/bin/env python3
"""Test Cloud-Kosten (Teil 639zzzzk_claude_zz_kosten) – mit Ersatz-Cloud, nie das echte Internet.

Die Ersatz-Cloud spricht «Anthropic Messages» (Stream mit usage in message_start / message_delta, ohne Stream für bks_cloud) und
«OpenAI-kompatibel» (Stream, usage im letzten Stück nur mit stream_options.include_usage; auf Wunsch lehnt sie stream_options ab).

  A) im eigenen Prozess: usage -> richtige Kosten (Cache 5 Min. / 1 Std., Websuche, OpenAI mit cached_tokens, ohne Stream),
     Modell ohne Preis = «unbekannt», stream_options abgelehnt, 80 %-Push, Sperre bei 0 (Chat freundlich, Blinki offline,
     keine Anfrage an die Cloud), einmal übersteuern, Stichtag-Wechsel, Einstellungen geprüft, Datei 0600.
  B) über HTTP (+ --browser 390 px / PC): Rechte, API, Fehler auf Deutsch, Übersteuern; Seite /claude/kosten, Anzeige im Chat-Kopf.

  python3 werkzeuge/claude_kosten_test.py [--datei X.py] [--browser] [--bilder ORDNER]
"""
import argparse
import glob
import http.server
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import ki_test as K  # noqa: E402

FEHLER = K.FEHLER
ok = K.ok
KEY = "sk-test-GEHEIM-kosten-1234567890"
# question keyword -> usage of the answer
USAGE = {
    "CACHE": ({"input_tokens": 1000, "cache_creation_input_tokens": 1000, "cache_creation": {"ephemeral_5m_input_tokens": 600, "ephemeral_1h_input_tokens": 400},
               "cache_read_input_tokens": 2000, "output_tokens": 1}, {"output_tokens": 500, "server_tool_use": {"web_search_requests": 1}}),
    "TEUER": ({"input_tokens": 400000, "output_tokens": 1}, {"output_tokens": 1}),
}


class Cloud:
    def __init__(self):
        self.reqs, self.no_so = [], False
        me = self

        class H(http.server.BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *x):
                pass

            def send_json(self, code, obj):
                b = json.dumps(obj).encode()
                self.send_response(code); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
                me.reqs.append({"path": self.path, "body": body})
                q = json.dumps(body.get("messages") or [], ensure_ascii=False)
                if self.path.endswith("/chat/completions"):
                    if me.no_so and "stream_options" in body:
                        return self.send_json(400, {"error": {"message": "Unrecognized request argument supplied: stream_options"}})
                    self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.send_header("Connection", "close"); self.end_headers()
                    self.wfile.write(b'data: {"choices":[{"delta":{"content":"Hallo OpenAI."}}]}\n\n')
                    self.wfile.write(b'data: {"choices":[{"delta":{},"finish_reason":"stop"}]}\n\n')
                    if (body.get("stream_options") or {}).get("include_usage"):
                        self.wfile.write(b'data: {"choices":[],"usage":{"prompt_tokens":1000,"completion_tokens":100,"prompt_tokens_details":{"cached_tokens":200}}}\n\n')
                    self.wfile.write(b"data: [DONE]\n\n"); self.wfile.flush(); return
                u0, u1 = next((v for k, v in USAGE.items() if k in q), ({"input_tokens": 100, "output_tokens": 1}, {"output_tokens": 50}))
                if not body.get("stream"):
                    u = dict(u0, **u1)
                    return self.send_json(200, {"content": [{"type": "text", "text": "Ohne Stream."}], "usage": u, "stop_reason": "end_turn"})
                self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.send_header("Connection", "close"); self.end_headers()

                def ev(d):
                    self.wfile.write(("event: %s\ndata: %s\n\n" % (d["type"], json.dumps(d))).encode()); self.wfile.flush()
                ev({"type": "message_start", "message": {"id": "m", "model": body.get("model"), "usage": u0}})
                ev({"type": "content_block_start", "index": 0, "content_block": {"type": "text", "text": ""}})
                ev({"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": "Antwort."}})
                ev({"type": "content_block_stop", "index": 0})
                ev({"type": "message_delta", "delta": {"stop_reason": "end_turn"}, "usage": u1})
                ev({"type": "message_stop"})
        self.httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.httpd.daemon_threads = True
        self.url = "http://127.0.0.1:%d" % self.httpd.server_address[1]
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()


TEIL_A = r'''
import json, os, sys, time
from datetime import date
sys.path.insert(0, os.environ["KI_HIER"])
import ki_test as K
import claude_kosten_test as T
src = open(sys.argv[1], encoding="utf-8").read()
i = src.rfind('\nif __name__ == "__main__":')
ns = {"__name__": "mw_ck_a", "__file__": os.path.abspath(sys.argv[1])}
exec(compile(src[:i], sys.argv[1], "exec"), ns)
ok = K.ok
C = ns["CFG"]
cl = T.Cloud()
C.update(lang="de", blinki_cloud_url=cl.url, blinki_cloud_key=T.KEY, blinki_cloud_model="claude-sonnet-5-5", blinki_cloud_fmt="anthropic", blinki_cloud_on=True,
         claude_files_on=False, claude_code_on=False, claude_web_on=False)
ns["CC"]["dir"] = os.path.join(os.environ["KI_TMP"], "cc")
ns["CK"]["file"] = os.path.join(os.environ["KI_TMP"], "kosten.json")
PUSH, LOG = [], []
ns["ck_push"] = lambda t: PUSH.append(t)
_lg = ns["log_event"]
def lg(kind, text):
    LOG.append(text); return _lg(kind, text)
ns["log_event"] = lg
ok(C["cloud_budget_usd"] == 0 and C["cloud_budget_day"] == 1 and "cloud_prices" in ns["USER_SETTINGS_DENY"] and "cloud_budget_usd" in ns["APPKEY_DENY_KEYS"],
   "ab Werk: ohne Grenze, Stichtag 1, nur Administrator")
def ask(q, cid=""):
    j, e = ns["cc_ask"](cid, q, None, "", "de")
    if j is None:
        return None, e
    t = time.time()
    while time.time() - t < 30 and not j.get("fin"):
        time.sleep(0.05)
    return j, e
def bask(q, mode="plaudern"):
    j, e = ns["blinki_ask"](mode, q, "de", None, "test", "c1", {})
    if j is None:
        return None, e
    t = time.time()
    while time.time() - t < 30 and j["state"] in ("wait", "think", "write"):
        time.sleep(0.05)
    return j, e
def day():
    return ns["ck_load"]()["days"].get(date.today().isoformat(), {})
# ---- Anthropic: cache 5 min / 1 h, web search
j, e = ask("CACHE bitte")
x = day().get("chat", {}).get("claude-sonnet-5-5", {})
want = (1000 * 2 + 500 * 10 + 600 * 2.5 + 400 * 4 + 2000 * 0.1) / 1e6 + 0.01
ok(j and j["state"] == "done" and x.get("n") == 1 and abs(x["usd"] - want) < 1e-9 and x["ws"] == 1 and x["cw1h"] == 400 and not x.get("unk"),
   "Anthropic: Kosten %.6f = %.6f (Eingabe, Ausgabe, Cache 5 Min. / 1 Std., Cache lesen, 1 Websuche)" % (x.get("usd", -1), want))
ok("stream_options" not in cl.reqs[-1]["body"], "Anthropic: kein stream_options")
# ---- Anthropic without stream (bks_cloud, Blinki steuern)
r = ns["bks_cloud"]("sys", [{"role": "user", "content": "TEUER ohne Stream"}], [], 100, lang="de")
x = day().get("blinki", {}).get("claude-sonnet-5-5", {})
ok(r["text"] == "Ohne Stream." and abs(x.get("usd", 0) - (400000 * 2 + 1 * 10) / 1e6) < 1e-9, "ohne Stream (bks_cloud): Kosten bei Blinki %.4f" % x.get("usd", -1))
# ---- unknown model: counted, never 0 silently
C["blinki_cloud_model"] = "claude-sonnet-9-9"
j, e = ask("Hallo")
C["blinki_cloud_model"] = "claude-sonnet-5-5"
st = ns["ck_status"]()
ok(st["unk"] == 1 and any("cost unknown" in l and "claude-sonnet-9-9" in l for l in LOG) and "claude-sonnet-9-9" in ns["ck_models_unpriced"](),
   "neues Modell ohne Preis: «unbekannt» gezählt, Hinweis im Protokoll und auf der Seite")
ok(ns["ck_price_for"]("claude-sonnet-5-5-20261201") and ns["ck_price_for"]("claude-opus-5-5") and ns["ck_price_for"]("claude-opus-5-55") is None,
   "Name mit Datum gefunden, ähnlicher Name nicht geraten")
# ---- OpenAI-compatible: stream_options, cached tokens, own price
ok(ns["ck_set"]({"prices": "gpt-test 1 2 0 0.5"})[0], "eigene Preisliste gespeichert")
C.update(blinki_cloud_fmt="openai", blinki_cloud_model="gpt-test")
n0 = len(cl.reqs)
j, e = bask("Hallo OpenAI")
x = day().get("blinki", {}).get("gpt-test", {})
ok(j and j.get("engine") == "cloud" and cl.reqs[n0]["body"].get("stream_options") == {"include_usage": True} and abs(x.get("usd", 0) - (800 * 1 + 200 * 0.5 + 100 * 2) / 1e6) < 1e-12,
   "OpenAI: include_usage gesendet, Kosten mit cached_tokens %.6f" % x.get("usd", -1))
cl.no_so = True; n0 = len(cl.reqs)
j, e = bask("Hallo nochmals")
x = day().get("blinki", {}).get("gpt-test", {})
ok(j and j["state"] == "done" and len(cl.reqs) - n0 == 2 and "stream_options" not in cl.reqs[-1]["body"] and x.get("unk") == 1, "stream_options abgelehnt: einmal ohne, Kosten «unbekannt»")
n0 = len(cl.reqs); bask("Hallo drittes Mal")
ok(len(cl.reqs) - n0 == 1 and "stream_options" not in cl.reqs[-1]["body"], "danach für diese Adresse nie mehr stream_options")
cl.no_so = False
ok(ns["ck_set"]({"prices": "gpt 1 2"})[0] is False and ns["ck_set"]({"day": 29})[0] is False and ns["ck_set"]({"budget": "-1"})[0] is False, "falsche Einstellungen abgelehnt")
ok(ns["ck_reason_tr"](ns["ck_set"]({"prices": "gpt 1 2"})[1], "de").startswith("Preisliste: Zeile 1"), "Fehler der Preisliste auf Deutsch")
ok(ns["ck_set"]({"prices": ns["CK_PRICES_DEFAULT"]})[0] and C["cloud_prices"] == "", "Standardpreise = leer gespeichert (künftige Standardwerte gelten)")
C.update(blinki_cloud_fmt="anthropic", blinki_cloud_model="claude-sonnet-5-5")
# ---- 80 %: one push
spent = ns["ck_status"]()["spent"]["all"]
ns["ck_set"]({"budget": round(spent + 1.0, 4)})
ok(not PUSH, "unter 80 %: kein Push")
j, e = ask("TEUER eins")          # 0.80 USD
st = ns["ck_status"]()
ok(st["warn"] and not st["out"] and len(PUSH) == 1 and "% verbraucht" in PUSH[0] and "übrig bis 1." in PUSH[0], "80 %%: Push «%s»" % (PUSH[-1] if PUSH else ""))
ok(ns["ck_brief"]()["warn"], "80 %: Anzeige im Chat-Kopf (warn)")
ask("Hallo klein")
ok(len(PUSH) == 1, "80 %: nur einmal pro Zeitraum")
# ---- 0: blocked
jt, _ = ask("TEUER zwei")
st = ns["ck_status"]()
ok(st["out"] and len(PUSH) == 2 and "aufgebraucht" in PUSH[1], "Budget aufgebraucht: Push")
n0 = len(cl.reqs)
j, e = ask("Hallo gesperrt")
ok(j is None and "aufgebraucht" in e and "Administrator" in e, "Chat: freundliche Meldung «%s»" % e)
j, e = ns["cc_ask"]("", "x", None, "", "fr")
ok(j is None and "épuisé" in e, "Meldung auf Französisch")
# 4.40: «So sei es» for open actions in the folder costs nothing - also when used up (no cloud)
ns["CCF"]["pending"][jt["cid"]] = [{"op": "write", "path": "k.md", "content": "x", "t": time.time()}]
j, e = ask("So sei es", jt["cid"])
ok(j is not None and len(cl.reqs) == n0 and jt["cid"] not in ns["CCF"]["pending"], "gesperrt: «So sei es» für offene Aktionen geht ohne Cloud (%s)" % (e or (j or {}).get("text", "")[:60]))
j, e = ask("So sei es", jt["cid"])
ok(j is None and "aufgebraucht" in e, "ohne offene Aktion: «So sei es» bleibt gesperrt")
jb, eb = bask("Hallo Blinki gesperrt")
ok(jb is not None and jb.get("engine") != "cloud" and len(cl.reqs) == n0, "Blinki: keine Cloud-Anfrage (Motor %s)" % (jb or {}).get("engine"))
pst = ns["blinki_page_state"]("de", "view")
ok(pst.get("ck", {}).get("out") and "aufgebraucht" in pst["ck"]["msg"] and "budget" not in pst["ck"], "Blinki-Seite: Hinweis für alle, Zahlen nur für den Administrator")
try:
    ns["bks_cloud"]("sys", [{"role": "user", "content": "x"}], [], 100, lang="de"); bad = False
except RuntimeError as e_:
    bad = "aufgebraucht" in str(e_)
ok(bad and len(cl.reqs) == n0, "Blinki steuert: gesperrt mit Meldung")
# ---- override once
ok(ns["ck_arm"]("admin")[0] and ns["ck_status"]()["armed"], "Administrator erlaubt eine Anfrage")
j, e = ask("Hallo erlaubt")
ok(j is not None and j["state"] == "done" and j.get("ck_ovr") and len(cl.reqs) == n0 + 1, "die nächste Frage geht in die Cloud")
j, e = ask("Hallo wieder gesperrt")
ok(j is None and len(cl.reqs) == n0 + 1, "danach wieder gesperrt")
ok(any("allows one more" in l for l in LOG) and any("one request allowed by admin (chat)" in l for l in LOG) and ns["ck_load"]()["ovr"][-1]["src"] == "chat",
   "Übersteuern im Protokoll")
ns["ck_arm"]("admin")
jb, eb = bask("Hallo Blinki erlaubt")
ok(jb.get("engine") == "cloud" and jb["state"] == "done" and len(cl.reqs) == n0 + 2, "Blinki: eine Frage erlaubt (%s)" % jb.get("engine"))
jb, eb = bask("Hallo Blinki wieder")
ok(jb.get("engine") != "cloud" and len(cl.reqs) == n0 + 2, "Blinki: danach wieder offline")
# ---- the budget day: a new period is full again
C["cloud_budget_day"] = 15
d0 = date(2026, 3, 14)
ns["ck_record"]("chat", "claude-sonnet-5-5", {"seen": True, "input_tokens": 1000000}, today=d0)     # 2 USD on 14.3.
C["cloud_budget_usd"] = 2.0
s1, s2 = ns["ck_status"](today=d0), ns["ck_status"](today=date(2026, 3, 15))
ok(s1["out"] and s1["start"] == "2026-02-15" and s1["next"] == "2026-03-15" and not s2["out"] and s2["spent"]["all"] == 0 and s2["left"] == 2.0,
   "Stichtag 15: am 14.3. aufgebraucht, ab 15.3. wieder voll")
ok(ns["ck_period"](date(2026, 1, 3))[0] == date(2025, 12, 15), "Stichtag über den Jahreswechsel")
ok(oct(os.stat(ns["ck_file"]()).st_mode & 0o777) == "0o600", "Kostendatei 0600")
ok(T.KEY not in open(ns["ck_file"]()).read() and not any(T.KEY in l for l in LOG), "der Schlüssel nie in Datei / Protokoll")
f = next(f for n, f in ns["SELFTEST_EXTRA"] if "Cloud costs" in n)
try:
    ok(bool(f()), "Selbsttest-Funktion")
except AssertionError as e_:
    ok(False, "Selbsttest-Funktion: %s" % e_)
print("RESULT " + json.dumps(K.FEHLER))
'''


def teil_a(datei, tmp):
    print("A) im eigenen Prozess: Kosten, 80 %, Sperre, Übersteuern, Stichtag", flush=True)
    env = dict(K.env_for(tmp, os.path.join(tmp, "ahome")), KI_HIER=HIER, KI_TMP=tmp)
    p = subprocess.run([sys.executable, "-c", TEIL_A, datei], capture_output=True, text=True, env=env, cwd=tmp, timeout=600)
    print("\n".join(x for x in p.stdout.splitlines() if x.startswith("  ")), flush=True)
    m = re.search(r"^RESULT (.*)$", p.stdout, re.M)
    if not m:
        FEHLER.append("Teil A abgebrochen"); print((p.stderr or "")[-4000:]); return
    FEHLER.extend(json.loads(m.group(1)))


def teil_b(datei, tmp, browser, bilder):
    print("B) über HTTP" + (" + Browser 390 px / PC" if browser else ""), flush=True)
    cl = Cloud()
    cfg = {"blinki_cloud_fmt": "anthropic", "blinki_cloud_url": cl.url, "blinki_cloud_model": "claude-sonnet-5-5", "blinki_cloud_key": KEY,
           "claude_files_on": False, "claude_code_on": False, "claude_web_on": False, "cloud_budget_usd": 1.0}
    p, base, op = K.start_mw(datei, tmp, "bcfg", cfg, model=False)
    try:
        api = lambda path, d=None, u="admin", pw=K.PW: K.http_api(op, base, path, d, u, pw)
        c, r = api("/api/cloud/kosten", None, "gast", "gast-pw-123")
        c2, r2 = api("/api/cloud/kosten", {"action": "override"}, "kind", "kind-pw-123")
        ok(c == 403 and c2 == 403, "Gast / Kind: gesperrt (%d, %d)" % (c, c2))
        c, r = api("/api/cloud/kosten", {"action": "set", "prices": "x 1"})
        ok(c == 400 and "Preisliste" in (r.get("error") or ""), "falsche Preisliste: Fehler auf Deutsch (%s)" % r.get("error"))
        c, r = api("/api/cloud/kosten", {"action": "override"})
        ok(c == 400 and "nicht aufgebraucht" in (r.get("error") or ""), "Übersteuern nur, wenn aufgebraucht")
        c, r = api("/api/claude/ask", {"q": "TEUER bitte"})
        cid = r.get("cid")
        for _i in range(100):
            c, v = api("/api/cloud/kosten?kurz=1")
            if v.get("ck", {}).get("spent", 0) > 0:
                break
            K.time.sleep(0.2)
        ok(v["ck"]["warn"] and abs(v["ck"]["left"] - 0.2) < 1e-6, "über HTTP: 0.80 USD verbraucht, 0.20 übrig (%s)" % v.get("ck"))
        c, r = api("/api/cloud/kosten")
        ok(c == 200 and r["view"]["hist"] and r["view"]["hist"][0]["rows"][0]["model"] == "claude-sonnet-5-5" and "claude-opus-5-5" in r["view"]["set"]["prices"],
           "Verlauf pro Tag und Modell, Standardpreise")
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
                    pg.goto(base + "/claude/kosten", wait_until="domcontentloaded")
                    pg.wait_for_function("() => document.querySelectorAll('.ck-tab tr').length >= 2", timeout=30000)
                    K.weg(pg)
                    tx = pg.evaluate("() => document.getElementById('ck-now').textContent")
                    ok("übrig" in tx and "Über 80 %" in tx and "Chatten mit Claude" in tx, "%s: Seite auf Deutsch, Rest und 80 %%-Hinweis" % name)
                    pg.screenshot(path=os.path.join(bilder, "kosten_%s.png" % name), full_page=True)
                    w = pg.evaluate("() => document.documentElement.scrollWidth")
                    ok(w <= vp["width"], "%s: keine waagrechte Bildlaufleiste (%d)" % (name, w))
                    pg.goto(base + "/claude", wait_until="domcontentloaded")
                    pg.wait_for_function("() => document.getElementById('ck-chip') && / von \\$/.test(document.getElementById('ck-chip').textContent)", timeout=30000)
                    ok(pg.evaluate("() => document.getElementById('ck-chip').getAttribute('href')") == "/claude/kosten", "%s: Chat «$0.20 von $1.00» führt zur Seite" % name)
                    # ⛶ full screen (4.40; 4.55: ⛶ and 🙂 only in the row below): 💰 in the head before ×, nothing runs out of the row
                    pg.click("#cc-full-in"); pg.wait_for_function("() => document.documentElement.classList.contains('cc-full')", timeout=5000)
                    kopf = pg.evaluate("""() => { const top = document.querySelector('.cc-top').getBoundingClientRect(), h = document.getElementById('ck-head');
                        const bs = [...document.querySelectorAll('.cc-top > *')].filter(e => getComputedStyle(e).display !== 'none').map(e => e.getBoundingClientRect());
                        const pc = h && h.querySelector('.ck-hp'), ch = (document.getElementById('ck-chip').textContent.match(/· (\\d+) %/) || [])[1];
                        return {vis: !!h && getComputedStyle(h).display !== 'none', txt: h ? h.firstChild.textContent : '', pct: pc ? pc.textContent : '', chip: ch ? ch + ' %' : '?',
                                below: !!pc && pc.getBoundingClientRect().top >= h.firstChild.getBoundingClientRect().bottom - 2, right: Math.max(...bs.map(r => r.right)), w: top.right,
                                rows: Math.max(...bs.map(r => r.top)) < Math.min(...bs.map(r => r.bottom)) ? 1 : 2, sw: document.documentElement.scrollWidth}; }""")
                    pg.screenshot(path=os.path.join(bilder, "kosten_vollbild_%s.png" % name))
                    ok(kopf["pct"] == kopf["chip"] and kopf["below"], "%s: unter 💰 die Prozentzahl, was vom Monatsbudget übrig ist (4.66.0) %s" % (name, kopf))
                    ok(kopf["vis"] and kopf["txt"] == "💰" and kopf["right"] <= kopf["w"] + 1 and kopf["rows"] == 1 and kopf["sw"] <= vp["width"],
                       "%s: Vollbild-Kopf mit 💰, eine Zeile, kein Überlauf %s" % (name, kopf))
                    pg.click("#ck-head"); pg.wait_for_url("**/claude/kosten", timeout=10000)
                    ok(True, "%s: 💰 im Kopf öffnet die Kosten-Seite" % name)
                    ok(not errs, "%s: keine JS-Fehler %s" % (name, errs[:2]))
                    ctx.close()
                api("/api/claude/ask", {"q": "TEUER nochmals", "cid": cid}); K.time.sleep(2)
                ctx = br.new_context(viewport={"width": 390, "height": 844}, http_credentials={"username": "admin", "password": K.PW}, locale="de-CH")
                pg = ctx.new_page(); errs = []
                pg.on("pageerror", lambda e: errs.append(str(e)))
                pg.goto(base + "/claude/kosten", wait_until="domcontentloaded")
                pg.wait_for_selector("#ck-ovr", timeout=30000); K.weg(pg)
                pg.click("#ck-ovr")
                pg.wait_for_function("() => document.getElementById('ck-ovr').disabled", timeout=10000)
                ok(api("/api/cloud/kosten?kurz=1")[1]["ck"]["armed"], "Seite: «Eine Anfrage erlauben» wirkt")
                pg.screenshot(path=os.path.join(bilder, "kosten_gesperrt_handy.png"), full_page=True)
                ok(not errs, "gesperrt: keine JS-Fehler %s" % errs[:2])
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
    ap.add_argument("--bilder", default=os.path.join(tempfile.gettempdir(), "claude_kosten_bilder"))
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                               key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1])
    print("Cloud-Kosten · " + os.path.basename(datei), flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_ck_")
    try:
        if "a" in a.nur:
            teil_a(datei, tmp)
        if "b" in a.nur:
            teil_b(datei, tmp, a.browser, a.bilder)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("Cloud-Kosten: " + ("OK" if not FEHLER else "%d FEHLER" % len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
