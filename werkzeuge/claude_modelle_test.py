#!/usr/bin/env python3
"""Test «Chatten mit Claude»: Modell aus einer Liste wählen (Teil 639zzzzk_claude_zzz_modelle) – mit Ersatz-Cloud, nie das echte Internet.

Die Ersatz-Cloud kennt GET /v1/models (Anthropic, zwei Seiten mit has_more / after_id), GET …/models (OpenAI, Bearer) und
POST /v1/messages (Stream, merkt das Modell). Auf Wunsch antwortet /v1/models mit 500.

  A) im eigenen Prozess: Liste im Hintergrund geholt (Kopf x-api-key / anthropic-version), Name / Preis / 🧪🌐, 24 h gemerkt (keine
     zweite Anfrage), Datei 0600 ohne Schlüssel, nach 24 h neu, Ausfall -> alte Liste bzw. bekannte Namen (Kostentabelle), anderer
     Schlüssel = neu holen, OpenAI-Format, Texte 5 Sprachen.
  B) über HTTP (+ --browser 390 px / PC): Auswahl im Chat mit Preis, Wahl pro Gespräch, «Anderes …» -> eigenes Textfeld, neues
     Gespräch = Modell der Einstellungen, die Frage geht mit dem gewählten Modell; Eingabezeile: 🙂 zwischen 🎙 und 👁 ⛶ (Textzeile darüber, 08.12.2026; 👁 ab 4.61.1) schaltet
     das Gesicht (synchron mit 🙂 im Kopf), 390 px ohne Überlauf; keine JS-Fehler.

  python3 werkzeuge/claude_modelle_test.py [--datei X.py] [--browser] [--bilder ORDNER]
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
import time
import threading

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import ki_test as K  # noqa: E402

FEHLER = K.FEHLER
ok = K.ok
KEY = "sk-test-GEHEIM-modelle-1234567890"
PAGE1 = [{"type": "model", "id": "claude-sonnet-5-5", "display_name": "Claude Sonnet 5.5"}, {"type": "model", "id": "claude-opus-5-5", "display_name": "Claude Opus 5.5"}]
PAGE2 = [{"type": "model", "id": "claude-haiku-5-5-20261120", "display_name": ""}, {"type": "model", "id": "claude-neu-9", "display_name": "Claude Neu 9"}]


class Cloud:
    def __init__(self):
        self.reqs, self.gets, self.fail = [], [], False
        me = self

        class H(http.server.BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *x):
                pass

            def send_json(self, code, obj):
                b = json.dumps(obj).encode()
                self.send_response(code); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

            def do_GET(self):
                me.gets.append({"path": self.path, "h": {k.lower(): v for k, v in self.headers.items()}})
                if me.fail:
                    return self.send_json(500, {"error": {"type": "api_error", "message": "down"}})
                if self.path.startswith("/v1/models"):
                    if "after_id=claude-opus-5-5" in self.path:
                        return self.send_json(200, {"data": PAGE2, "has_more": False, "last_id": "claude-neu-9"})
                    return self.send_json(200, {"data": PAGE1, "has_more": True, "last_id": "claude-opus-5-5"})
                if self.path.startswith("/oa/models"):
                    return self.send_json(200, {"object": "list", "data": [{"id": "gpt-test-1", "object": "model"}, {"id": "bad model!", "object": "model"}]})
                self.send_json(404, {"error": {"type": "not_found_error"}})

            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
                me.reqs.append({"path": self.path, "body": body})
                self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.send_header("Connection", "close"); self.end_headers()

                def ev(d):
                    self.wfile.write(("event: %s\ndata: %s\n\n" % (d["type"], json.dumps(d))).encode()); self.wfile.flush()
                ev({"type": "message_start", "message": {"id": "m", "model": body.get("model"), "usage": {"input_tokens": 10, "output_tokens": 1}}})
                ev({"type": "content_block_start", "index": 0, "content_block": {"type": "text", "text": ""}})
                ev({"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": "Antwort von " + str(body.get("model"))}})
                ev({"type": "content_block_stop", "index": 0})
                ev({"type": "message_delta", "delta": {"stop_reason": "end_turn"}, "usage": {"output_tokens": 5}})
                ev({"type": "message_stop"})
        self.httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.httpd.daemon_threads = True
        self.url = "http://127.0.0.1:%d" % self.httpd.server_address[1]
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()


TEIL_A = r'''
import json, os, sys, time
sys.path.insert(0, os.environ["KI_HIER"])
import ki_test as K
import claude_modelle_test as T
src = open(sys.argv[1], encoding="utf-8").read()
i = src.rfind('\nif __name__ == "__main__":')
ns = {"__name__": "mw_ccm_a", "__file__": os.path.abspath(sys.argv[1])}
exec(compile(src[:i], sys.argv[1], "exec"), ns)
ok = K.ok
C, CCM = ns["CFG"], ns["CCML"]
cl = T.Cloud()
C.update(lang="de", blinki_cloud_url=cl.url, blinki_cloud_key=T.KEY, blinki_cloud_model="claude-sonnet-5-5", blinki_cloud_fmt="anthropic", blinki_cloud_on=True)
CCM["file"] = os.path.join(os.environ["KI_TMP"], "modelle.json")
ns["CC"]["dir"] = os.path.join(os.environ["KI_TMP"], "cc")
def wait_idle():
    t = time.time()
    while time.time() - t < 20 and CCM["busy"]:
        time.sleep(0.05)
v = ns["ccml_view"]()
ok(v["src"] in ("wait", "known") and any(e["id"] == "claude-sonnet-5-5" for e in v["list"]), "zuerst: bekannte Namen, die Liste kommt im Hintergrund (%s)" % v["src"])
wait_idle()
v = ns["ccml_view"]()
ids = [e["id"] for e in v["list"]]
ok(v["src"] == "api" and ids[:4] == ["claude-sonnet-5-5", "claude-opus-5-5", "claude-haiku-5-5-20261120", "claude-neu-9"], "Liste des Dienstes, beide Seiten: %s" % ids)
g = cl.gets
ok(len(g) == 2 and g[0]["h"].get("x-api-key") == T.KEY and g[0]["h"].get("anthropic-version") == "2023-06-01" and "limit=100" in g[0]["path"] and "after_id=claude-opus-5-5" in g[1]["path"],
   "GET /v1/models mit Schlüssel, Seite 2 mit after_id: %s" % [x["path"] for x in g])
E = {e["id"]: e for e in v["list"]}
ok(E["claude-sonnet-5-5"]["name"] == "Sonnet 5.5" and E["claude-sonnet-5-5"]["price"] == "$2/$10" and E["claude-sonnet-5-5"]["code"] is True and E["claude-sonnet-5-5"]["web"] is True,
   "Sonnet 5.5 · $2/$10 · 🧪🌐: %s" % E["claude-sonnet-5-5"])
ok(E["claude-haiku-5-5-20261120"]["name"] == "Haiku 5.5" and E["claude-haiku-5-5-20261120"]["price"] == "$0.1/$0.5", "Name aus der Kennung, Preis mit Datum: %s" % E["claude-haiku-5-5-20261120"])
ok(E["claude-neu-9"]["price"] == "" and E["claude-neu-9"]["code"] is None, "neues Modell: kein Preis, Code unbekannt (nie geraten)")
n = len(cl.gets); ns["ccml_view"](); ns["ccml_view"](); wait_idle()
ok(len(cl.gets) == n, "24 h gemerkt: keine weitere Anfrage")
raw = open(CCM["file"], encoding="utf-8").read()
ok(oct(os.stat(CCM["file"]).st_mode & 0o777) == "0o600" and T.KEY not in raw and "claude-neu-9" in raw, "Datei 0600, ohne Schlüssel")
CCM["data"] = None
ok(ns["ccml_view"]()["src"] == "api" and len(cl.gets) == n, "nach Neustart aus der Datei")
# ---- older than 24 h: fetched again; the service fails -> the old list stays
cl.fail = True
d = ns["ccml_load"](); d["t"] = time.time() - 25 * 3600
v = ns["ccml_view"](); wait_idle()
ok(len(cl.gets) == n + 1 and ns["ccml_view"]()["src"] == "old" and len(ns["ccml_view"]()["list"]) >= 4, "nach 24 h neu geholt; Ausfall -> alte Liste bleibt")
# ---- another key: the old list does not count; failure -> known names
C["blinki_cloud_key"] = T.KEY + "x"; CCM["fail"] = (0.0, "")
ns["ccml_view"](); wait_idle()
v = ns["ccml_view"]()
ok(v["src"] == "known" and "claude-opus-5-5" in [e["id"] for e in v["list"]] and "claude-neu-9" not in [e["id"] for e in v["list"]], "anderer Schlüssel + Ausfall: bekannte Namen aus der Kostentabelle")
n2 = len(cl.gets); ns["ccml_view"](); wait_idle()
ok(len(cl.gets) == n2, "nach einem Ausfall nicht gleich wieder (10 Min.)")
# ---- the model the service really refuses code for: no 🧪
ns["CCX_NOCODE"].add("claude-opus-5-5")
ok({e["id"]: e for e in ns["ccml_view"]()["list"]}["claude-opus-5-5"]["code"] is False, "Code wirklich abgelehnt: ohne 🧪")
# ---- OpenAI: /models with Bearer, invalid names left out
cl.fail = False; CCM["fail"] = (0.0, "")
C.update(blinki_cloud_fmt="openai", blinki_cloud_url=cl.url + "/oa", blinki_cloud_model="gpt-test-1")
ns["ccml_view"](); wait_idle()
v = ns["ccml_view"]()
g = cl.gets[-1]
ok(v["src"] == "api" and [e["id"] for e in v["list"]] == ["gpt-test-1"] and g["path"] == "/oa/models" and g["h"].get("authorization") == "Bearer " + T.KEY + "x",
   "OpenAI: GET …/models mit Bearer, ungültiger Name weggelassen: %s" % [e["id"] for e in v["list"]])
ok(v["list"][0]["code"] is False, "OpenAI: Code geht nicht")
st = ns["cc_state"]()
ok(st.get("mlist") and st.get("msrc") == "api", "im Zustand des Chats (mlist, msrc)")
for k in ns["CCML_TX"]:
    ok(all(ns["TRX"][L].get(k) for L in ("fr", "it", "rm")) and ns["DE"].get(k), "Text in 5 Sprachen: %s" % k)
ok("Modell wählen" in ns["HELP_PAGE"] and 'id="claude-modelle"' in ns["HELP_X"]["rm"], "Anleitung de / en / fr / it / rm")
print("RESULT " + json.dumps(K.FEHLER))
'''


def teil_a(datei, tmp):
    print("A) im eigenen Prozess: Liste holen, 24 h, Ausfall, OpenAI", flush=True)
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
           "claude_files_on": False, "claude_code_on": False, "claude_web_on": False}
    p, base, op = K.start_mw(datei, tmp, "bcfg", cfg, model=False)
    try:
        api = lambda path, d=None, u="admin", pw=K.PW: K.http_api(op, base, path, d, u, pw)
        st = {}
        for _i in range(100):
            st = api("/api/claude/state?lang=de")[1].get("state") or {}
            if st.get("msrc") == "api":
                break
            K.time.sleep(0.2)
        ok(st.get("msrc") == "api" and [e["id"] for e in st.get("mlist") or []][:2] == ["claude-sonnet-5-5", "claude-opus-5-5"], "über HTTP: Liste im Zustand")
        c, r = api("/api/claude/state?lang=de", None, "gast", "gast-pw-123")
        ok(c == 403, "Gast: gesperrt (%d)" % c)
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
                    pg.add_init_script("try { localStorage.removeItem('mw-cc-cur'); localStorage.removeItem('mw-cc-face'); } catch (e) {}")
                    pg.goto(base + "/claude", wait_until="domcontentloaded")
                    pg.wait_for_function("() => document.querySelectorAll('#cc-model-sel option').length >= 5", timeout=30000)
                    K.weg(pg)
                    o = pg.evaluate("() => [...document.querySelectorAll('#cc-model-sel option')].map(o => [o.value, o.textContent])")
                    sel = pg.evaluate("() => document.getElementById('cc-model-sel').value")
                    ok(any(v == "claude-sonnet-5-5" and t_.startswith("Sonnet 5.5 · $2/$10 · 🧪🌐 · Standard") for v, t_ in o) and sel == "claude-sonnet-5-5",
                       "%s: Auswahl «Sonnet 5.5 · $2/$10 · 🧪🌐 · Standard», gewählt: %s" % (name, o[:2]))
                    ok(o[-1][1] == "Anderes …" and pg.evaluate("() => document.getElementById('cc-model').hidden"), "%s: «Anderes …» am Schluss, Textfeld versteckt" % name)
                    try:
                        pg.select_option("#cc-model-sel", "claude-opus-5-5", timeout=15000)
                    except Exception:
                        print("DEBUG", pg.evaluate("""() => { const h = []; for (let e = document.getElementById('cc-model-sel'); e; e = e.parentElement) {
                            const cs = getComputedStyle(e); if (e.hidden || cs.display === 'none' || cs.visibility === 'hidden') h.push((e.id || e.tagName) + '.' + e.className); }
                            return JSON.stringify({html: document.documentElement.className, hid: h, ls: localStorage.getItem('mw-cc-top-open')}); }"""), flush=True)
                        raise
                    n0 = len(cl.reqs)
                    pg.fill("#cc-q", "Hallo"); pg.click("#cc-go")
                    pg.wait_for_function("() => /Antwort von/.test(document.getElementById('cc-chat').textContent)", timeout=30000)
                    ok(cl.reqs[n0]["body"]["model"] == "claude-opus-5-5", "%s: Frage geht mit dem gewählten Modell" % name)
                    cid = pg.evaluate("() => localStorage.getItem('mw-cc-cur')")
                    pg.select_option("#cc-model-sel", "\u0001")
                    ok(pg.evaluate("() => !document.getElementById('cc-model').hidden && document.activeElement.id === 'cc-model'"), "%s: «Anderes …» öffnet das Textfeld" % name)
                    pg.fill("#cc-model", "mein-modell-1"); pg.dispatch_event("#cc-model", "change")
                    pg.wait_for_function("() => document.getElementById('cc-model-sel').value === 'mein-modell-1'", timeout=10000)
                    K.time.sleep(0.5)
                    cv = api("/api/claude/conv", {"action": "get", "id": cid})[1].get("conv") or {}
                    ok(cv.get("model") == "mein-modell-1" and pg.evaluate("() => document.getElementById('cc-model').hidden"), "%s: eigener Name pro Gespräch gemerkt (%s)" % (name, cv.get("model")))
                    pg.click("#cc-new")
                    ok(pg.evaluate("() => document.getElementById('cc-model-sel').value") == "claude-sonnet-5-5", "%s: neues Gespräch = Modell der Einstellungen" % name)
                    pg.reload(wait_until="domcontentloaded")
                    pg.wait_for_function("() => document.querySelectorAll('#cc-model-sel option').length >= 5", timeout=30000); K.weg(pg)
                    pg.screenshot(path=os.path.join(bilder, "modelle_%s.png" % name))
                    # ---- 🙂 in the row of buttons below the text line (08.12.2026): between 🎙 and ⛶, synchronous with 🙂 in the head, no overflow at 390 px
                    pg.evaluate("() => { document.getElementById('cc-mic').hidden = false; }")
                    row = pg.evaluate("""() => { const f = document.getElementById('cc-row'), ids = [...f.children].filter(e => !e.hidden && getComputedStyle(e).display !== 'none').map(e => e.id);
                        const q = document.getElementById('cc-q').getBoundingClientRect(), b = document.getElementById('cc-face-in').getBoundingClientRect(),
                              c = document.getElementById('cc-clip').getBoundingClientRect();
                        return {ids: ids, qw: q.width, bw: b.width, bh: b.height, cw: c.width, ch: c.height, right: Math.max(...[...f.children].map(e => e.getBoundingClientRect().right)),
                                fr: f.getBoundingClientRect().right, sw: document.documentElement.scrollWidth}; }""")
                    ok(row["ids"][:5] == ["cc-clip", "cc-mic", "cc-face-in", "cc-live-btn", "cc-full-in"] and abs(row["bw"] - row["cw"]) < 1 and abs(row["bh"] - row["ch"]) < 1,
                       "%s: 🙂 zwischen 🎙 und 👁 ⛶ (👁 ab 4.61.1 rechts neben 🙂), gleich gross wie 📎: %s" % (name, row))
                    ok(row["right"] <= row["fr"] + 1 and row["sw"] <= vp["width"] and row["qw"] >= 100, "%s: Zeile ohne Überlauf, Textfeld %d px" % (name, row["qw"]))
                    pg.click("#cc-face-in")
                    pg.wait_for_function("() => document.documentElement.classList.contains('cc-face-on')", timeout=5000)
                    s1 = pg.evaluate("() => [document.getElementById('cc-face-in').getAttribute('aria-pressed'), document.getElementById('cc-face-in').textContent]")
                    pg.screenshot(path=os.path.join(bilder, "modelle_gesicht_%s.png" % name))
                    pg.click("#cc-face-in")
                    pg.wait_for_function("() => !document.documentElement.classList.contains('cc-face-on')", timeout=5000)
                    s2 = pg.evaluate("() => [document.getElementById('cc-face-in').getAttribute('aria-pressed'), document.getElementById('cc-face-in').textContent]")
                    ok(s1 == ["true", "💬"] and s2 == ["false", "🙂"] and pg.locator("#cc-face-btn").count() == 0, "%s: 🙂 unten schaltet das Gesicht (4.55: oben keiner mehr) %s %s" % (name, s1, s2))
                    ok(not errs, "%s: keine JS-Fehler %s" % (name, errs[:2]))
                    # «mw-cc-face» geht (wie alle mw-…-Schlüssel ausser WEB_UI_LOCAL) nach 0.7 s an /api/ui und wird jeder Seite
                    # beim Laden mitgegeben. Erst schliessen, wenn das letzte «0» angekommen ist - sonst blieb unter Last das «1»
                    # vom Einschalten stehen und die PC-Seite startete im Gesicht (Chat-Knöpfe versteckt, 09.12.2026)
                    t0 = time.time()
                    while time.time() - t0 < 20 and api("/api/ui")[1].get("mw-cc-face") != "0":
                        time.sleep(0.2)
                    ok(api("/api/ui")[1].get("mw-cc-face") == "0", "%s: Gesicht aus ist gespeichert" % name)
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
    ap.add_argument("--bilder", default=os.path.join(tempfile.gettempdir(), "claude_modelle_bilder"))
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                               key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1])
    print("Claude: Modelle · " + os.path.basename(datei), flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_ccm_")
    try:
        if "a" in a.nur:
            teil_a(datei, tmp)
        if "b" in a.nur:
            teil_b(datei, tmp, a.browser, a.bilder)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("Claude: Modelle: " + ("OK" if not FEHLER else "%d FEHLER" % len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
