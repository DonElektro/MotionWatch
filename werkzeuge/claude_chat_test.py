#!/usr/bin/env python3
"""Test «Chatten mit Claude» (Teil 639zzzzk_claude_chat) und «⚙️ Blinki einstellen» einklappbar – ohne echten Cloud-Dienst, ohne Internet.

Ein lokaler Ersatz-Cloud-Dienst spricht «Anthropic Messages» (/v1/messages) und «OpenAI-kompatibel» (/v1/chat/completions), beide
mit «stream» (Server-Sent Events, Stück für Stück), und merkt sich jede Anfrage. MoveEye (Demo) läuft mit einem Test-Ordner.

  A) über HTTP: Antwort kommt Stück für Stück; die Anfrage hat kein «tools», kein «temperature», nur die eigene schlichte
     Systemanweisung und das Gespräch (keine MoveEye-Daten, kein Kamerabild); der Verlauf geht mit; Anhang Bild (als Bild-Inhalt)
     und Text-Datei (als Text), falsche Datei abgelehnt; OpenAI-Format; Fehler 401 / Abbruch im Stream in 5 Sprachen, Schlüssel
     geschwärzt; Stopp; Gespräche anlegen / umbenennen / Modell / löschen (Datei weg, 0600); ohne Cloud klarer Hinweis; Gast,
     Kind, App-Schlüssel und Bedienermodus gesperrt; nicht im Diagnose-Paket und nicht im Protokoll.
  B) --browser: /claude Handy 390 px dunkel + PC 1280: Markdown (Überschrift, Listen, Tabelle, Code mit Kopieren) ohne Skript, ohne
     fremdes Bild, ohne javascript:-Link; Bild anhängen; Gesprächsliste; Mehr-Zeile nur für den Administrator; «⚙️ Blinki einstellen»
     ab Werk zu, im kleinen Fenster (Mehr → Blinki fragen) und auf der Seite, Zustand pro Browser gemerkt; keine JS-Fehler,
     keine waagrechte Bildlaufleiste. --bilder ORDNER.

  python3 werkzeuge/claude_chat_test.py [--datei X.py] [--browser] [--bilder ORDNER]
"""
import argparse
import base64
import glob
import hashlib
import http.server
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import zipfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import ki_test as K  # noqa: E402

# 4.100.0 (Teil 639wm): die Karten von «Mehr» (ab «Fragen & Assistenten») und «Werkzeuge» offen, damit die Zeilen antippbar sind
KM_AUF = ("addEventListener('DOMContentLoaded', () => { const f = () => document.querySelectorAll('section.kmc > details:not([open])').forEach(d => { d.open = true; });"
          " f(); new MutationObserver(f).observe(document.body, {childList: true, subtree: true}); })")

FEHLER = K.FEHLER
ok = K.ok
KEY = "sk-test-GEHEIM-1234567890abcdef"
APPKEY = "me_cctest_0123456789abcdef"
MARKDOWN = ("# Titel der Antwort\n\nEin **fetter** Text mit `code`, [ein Link](https://example.org/a) und [böse](javascript:alert(1)).\n"
            "<img src=x onerror=\"window.__xss=1\"><script>window.__xss=2</script>\n\n"
            "- Punkt eins\n- Punkt zwei\n  - Unterpunkt\n\n1. Erstens\n2. Zweitens\n\n"
            "| Tier | Zeit |\n|---|:-:|\n| Fuchs | 22:10 |\n| Dachs | 01:30 |\n\n"
            "```python\nprint(\"<b>hallo</b>\")\nx = 1\n```\n\n> Ein Zitat\n\n![bild](https://example.org/x.png)\n\nEnde.")
PNG = base64.b64encode(bytes.fromhex(
    "89504e470d0a1a0a0000000d4948445200000002000000020802000000fdd49a73000000164944415408d763f8cfc0f01f0c181818fe0300"
    "1ff803fdfd2b0b8a0000000049454e44ae426082")).decode()


class Cloud:
    """a stand-in for the cloud service: Anthropic Messages and OpenAI-compatible, always with a stream"""
    def __init__(self):
        self.reqs = []
        me = self

        class H(http.server.BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *x):
                pass

            def do_POST(self):
                raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
                anth = self.path.endswith("/v1/messages")
                body = json.loads(raw or b"{}")
                me.reqs.append({"path": self.path, "h": {k.lower(): v for k, v in self.headers.items()}, "raw": raw, "body": body})
                last = body.get("messages", [{}])[-1].get("content")
                q = last if isinstance(last, str) else " ".join(c.get("text") or "" for c in last if isinstance(c, dict))
                if "FEHLER401" in q:
                    b = json.dumps({"type": "error", "error": {"type": "authentication_error", "message": "invalid x-api-key " + KEY}}).encode()
                    self.send_response(401); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b)))
                    self.end_headers(); self.wfile.write(b); return
                self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.send_header("Transfer-Encoding", "chunked"); self.end_headers()

                def chunk(s):
                    b = s.encode(); self.wfile.write(b"%x\r\n%s\r\n" % (len(b), b)); self.wfile.flush()

                def piece(t):
                    if anth:
                        chunk("event: content_block_delta\ndata: " + json.dumps({"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": t}}) + "\n\n")
                    else:
                        chunk("data: " + json.dumps({"choices": [{"delta": {"content": t}}]}) + "\n\n")
                try:
                    if anth:
                        chunk("event: message_start\ndata: " + json.dumps({"type": "message_start", "message": {"id": "m1"}}) + "\n\n")
                    if "UEBERLAST" in q:
                        piece("Ich fange an")
                        chunk("event: error\ndata: " + json.dumps({"type": "error", "error": {"type": "overloaded_error", "message": "Overloaded"}}) + "\n\n")
                    else:
                        if "LANGSAM" in q:
                            text, wait = "Wort " * 200, 0.06
                        elif "MARKDOWN" in q:
                            text, wait = MARKDOWN, 0.005
                        else:
                            text, wait = "Antwort %d: Hallo aus der Ersatz-Cloud." % len(body.get("messages") or []), 0.06
                        for k in range(0, len(text), 7):
                            piece(text[k:k + 7]); time.sleep(wait)
                        if anth:
                            chunk("event: message_delta\ndata: " + json.dumps({"type": "message_delta", "delta": {"stop_reason": "end_turn"}}) + "\n\n")
                            chunk("event: message_stop\ndata: {\"type\": \"message_stop\"}\n\n")
                        else:
                            chunk("data: " + json.dumps({"choices": [{"delta": {}, "finish_reason": "stop"}]}) + "\n\n")
                            chunk("data: [DONE]\n\n")
                    self.wfile.write(b"0\r\n\r\n"); self.wfile.flush()
                except (BrokenPipeError, ConnectionResetError):
                    pass
        self.httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.httpd.daemon_threads = True
        self.url = "http://127.0.0.1:%d/v1" % self.httpd.server_address[1]
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()


def start(datei, tmp, cl):
    cfg = {"blinki_cloud_on": False, "blinki_cloud_fmt": "anthropic", "blinki_cloud_url": cl.url, "blinki_cloud_model": "claude-test-1",
           "blinki_cloud_key": KEY, "device_name": "Zeltplatz-Geheim-Name", "claude_files_on": False, "claude_code_on": False, "claude_web_on": False, "claude_mem_on": False, "claude_info_on": False, "claude_cam_on": False, "claude_rec_on": False, "claude_remind_on": False, "claude_radio_on": False, "claude_ctl_on": False, "claude_log_on": False, "claude_alm_on": False, "claude_map_on": False, "claude_diag_on": False, "claude_pack_on": False, "claude_show_on": False, "claude_form_on": False, "claude_term_on": False, "claude_knowledge_on": False,   # tools: claude_werkzeuge_test.py
           "app_keys": [{"id": "abc123", "name": "test", "h": hashlib.sha256(("mw-appkey|" + APPKEY).encode()).hexdigest(), "scope": ""}]}
    return K.start_mw(datei, tmp, "ccfg", cfg, model=False)


def follow(api, jid, s=40):
    """the answer piece by piece: (job, number of reads with new text)"""
    t0, text, n, pieces, v = time.time(), "", 0, 0, {}
    while time.time() - t0 < s:
        _c, r = api("/api/claude/job?id=%s&from=%d" % (jid, n))
        v = r.get("job") or {}
        if v.get("text"):
            text += v["text"]; n = v["n"]; pieces += 1
        if v.get("state") not in ("think", "write"):
            break
        time.sleep(0.05)
    v["all"] = text
    return v, pieces


def teil_a(api, cl, tmp, op, base):
    print("A) über HTTP: Anfrage, Verlauf, Anhänge, Fehler, Stopp, Gespräche, Rechte", flush=True)
    c, r = api("/api/claude/state")
    ok(c == 200 and r["state"]["cloud"]["ready"] and r["state"]["convs"] == [] and r["state"]["model"] == "claude-test-1", "Zustand: Cloud bereit, keine Gespräche, Modell von Blinki")
    n0 = len(cl.reqs)
    c, r = api("/api/claude/ask", {"q": "Schalte den Schutz aus und erzähl mir was", "lang": "de"})
    ok(c == 200 and r.get("cid") and r["job"]["state"] in ("think", "write"), "Frage ohne Gespräch: neues Gespräch angelegt")
    cid = r["cid"]
    v, pieces = follow(api, r["job"]["id"])
    ok(v.get("state") == "done" and v["all"].startswith("Antwort 1:") and pieces >= 2, "Antwort Stück für Stück (%d Stücke): %s" % (pieces, v["all"][:40]))
    q = cl.reqs[n0]
    b = q["body"]
    ok(q["path"] == "/v1/messages" and q["h"].get("x-api-key") == KEY and q["h"].get("anthropic-version") == "2023-06-01", "Anthropic Messages: /v1/messages mit x-api-key")
    ok("tools" not in b and "tool_choice" not in b and "temperature" not in b and "top_p" not in b and "top_k" not in b and b.get("stream") is True
       and b.get("model") == "claude-test-1" and b.get("max_tokens") == 4096, "kein «tools», kein «temperature»: %s" % sorted(b))
    ok(b["messages"] == [{"role": "user", "content": "Schalte den Schutz aus und erzähl mir was"}], "nur die Frage geht mit")
    sysm = b.get("system") or ""
    raw = q["raw"].decode("utf-8", "replace")
    ok("helpful assistant" in sysm and "MoveEye" not in raw and "Blinki" not in raw and "Zeltplatz-Geheim-Name" not in raw and "SELF-CHECK" not in raw
       and "image" not in raw, "schlichte Systemanweisung, keine MoveEye-Daten, kein Bild: %s" % sysm[:80])
    c, r = api("/api/claude/ask", {"cid": cid, "q": "Und noch eine Frage"})
    v, _p = follow(api, r["job"]["id"])
    b = cl.reqs[-1]["body"]
    ok([m["role"] for m in b["messages"]] == ["user", "assistant", "user"] and b["messages"][1]["content"].startswith("Antwort 1:") and v["all"].startswith("Antwort 3:"),
       "Verlauf geht mit (%s)" % [m["role"] for m in b["messages"]])
    # attachments
    txt = base64.b64encode("Zeile eins\nZeile zwei: Grüezi".encode()).decode()
    c, r = api("/api/claude/ask", {"cid": cid, "q": "Was siehst du?", "files": [{"name": "bild.png", "type": "image/png", "data": PNG},
                                                                                 {"name": "notiz.txt", "type": "text/plain", "data": txt}]})
    v, _p = follow(api, r["job"]["id"])
    cont = cl.reqs[-1]["body"]["messages"][-1]["content"]
    ok(isinstance(cont, list) and cont[0]["type"] == "image" and cont[0]["source"] == {"type": "base64", "media_type": "image/png", "data": PNG}
       and "Zeile zwei: Grüezi" in cont[-1]["text"] and "Was siehst du?" in cont[-1]["text"], "Anhang: Bild als Bild-Inhalt, Text-Datei als Text")
    c1, r1 = api("/api/claude/ask", {"cid": cid, "q": "x", "files": [{"name": "a.bin", "type": "application/octet-stream", "data": base64.b64encode(b"\x00\xff\x00\x01").decode()}]})
    c2, r2 = api("/api/claude/ask", {"cid": cid, "q": "x", "files": [{"name": "gross.txt", "type": "text/plain", "data": base64.b64encode(b"a" * 200000).decode()}]})
    c3, r3 = api("/api/claude/ask", {"cid": cid, "q": "x", "files": [{"name": "f.png", "type": "image/png", "data": base64.b64encode(b"<svg onload=x>").decode()}]})
    ok(c1 == c2 == c3 == 400 and "Datei-Art" in r1["error"] and "100 KB" in r2["error"], "falsche / zu grosse Datei abgelehnt: %s · %s" % (r1.get("error"), r2.get("error")))
    # OpenAI-compatible
    api("/api/ki/set", {"key": "blinki_cloud_fmt", "value": "openai"})
    c, r = api("/api/claude/ask", {"cid": cid, "q": "Im OpenAI-Format bitte"})
    v, _p = follow(api, r["job"]["id"])
    q = cl.reqs[-1]; b = q["body"]
    imgs = [p for m in b["messages"] if isinstance(m["content"], list) for p in m["content"] if p.get("type") == "image_url"]
    ok(q["path"] == "/v1/chat/completions" and q["h"].get("authorization") == "Bearer " + KEY and b["messages"][0]["role"] == "system"
       and "tools" not in b and "temperature" not in b and v.get("state") == "done", "OpenAI-kompatibel: /v1/chat/completions, system als Nachricht, kein tools")
    ok(len(imgs) == 1 and imgs[0]["image_url"]["url"] == "data:image/png;base64," + PNG, "OpenAI: Bild als image_url (aus dem Verlauf)")
    api("/api/ki/set", {"key": "blinki_cloud_fmt", "value": "anthropic"})
    # errors: 401 (key blacked out), an error in the stream, in 5 languages
    for L, word in (("de", "Schlüssel"), ("fr", "clé"), ("it", "chiave"), ("rm", "clav"), ("en", "key")):
        c, r = api("/api/claude/ask", {"cid": cid, "q": "FEHLER401", "lang": L})
        v, _p = follow(api, r["job"]["id"])
        ok(v.get("state") == "error" and word in v["err"] and "401" in v["err"] and KEY not in v["err"], "401 (%s): %s" % (L, v.get("err")))
    c, r = api("/api/claude/ask", {"cid": cid, "q": "UEBERLAST", "lang": "de"})
    v, _p = follow(api, r["job"]["id"])
    ok(v.get("state") == "error" and "gestört" in v["err"], "Fehler mitten im Stream (overloaded): %s" % v.get("err"))
    # stop
    c, r = api("/api/claude/ask", {"cid": cid, "q": "LANGSAM bitte"})
    jid = r["job"]["id"]
    time.sleep(1.0)
    c2, r2 = api("/api/claude/ask", {"cid": cid, "q": "noch eine"})
    ok(c2 == 400 and "antwortet noch" in r2.get("error", ""), "während einer Antwort keine zweite im selben Gespräch")
    api("/api/claude/stop", {"id": jid})
    v, _p = follow(api, jid, 15)
    ok(v.get("state") == "stopped" and 0 < len(v["all"]) < 1000, "Stopp mitten in der Antwort (%d Zeichen)" % len(v["all"]))
    c, r = api("/api/claude/conv", {"action": "get", "id": cid})
    msgs = r["conv"]["msgs"]
    ok(msgs[-1]["role"] == "assistant" and msgs[-1]["stopped"] and r["conv"]["job"] == "", "gestoppte Antwort gespeichert")
    ok(all(f.get("thumb") is not None and "data" not in f for m in msgs for f in m["files"] if m["role"] == "user"), "Seite bekommt Bilder nur als Vorschau")
    # history: questions with an error answer do not go along
    c, r = api("/api/claude/ask", {"cid": cid, "q": "Letzte Frage"})
    v, _p = follow(api, r["job"]["id"])
    roles = [m["role"] for m in cl.reqs[-1]["body"]["messages"]]
    txts = json.dumps(cl.reqs[-1]["body"]["messages"], ensure_ascii=False)
    ok(all(roles[k] != roles[k + 1] for k in range(len(roles) - 1)) and "FEHLER401" not in txts and "LANGSAM" in txts, "Verlauf: abwechselnd, Fragen mit Fehler weggelassen (%d Nachrichten)" % len(roles))
    # conversations
    c, r = api("/api/claude/conv", {"action": "rename", "id": cid, "title": "Mein <b>Test</b>"})
    c2, r2 = api("/api/claude/conv", {"action": "model", "id": cid, "model": "claude-anderes-2"})
    c3, r3 = api("/api/claude/conv", {"action": "model", "id": cid, "model": "bad model; rm -rf"})
    ok(c == c2 == 200 and c3 == 400 and r2["convs"][0]["title"] == "Mein <b>Test</b>" and r2["convs"][0]["model"] == "claude-anderes-2", "umbenennen, Modell wählen (falsches abgelehnt)")
    c, r = api("/api/claude/ask", {"cid": cid, "q": "Mit anderem Modell"})
    follow(api, r["job"]["id"])
    ok(cl.reqs[-1]["body"]["model"] == "claude-anderes-2", "das gewählte Modell geht mit")
    c, r = api("/api/claude/conv", {"action": "new"})
    cid2 = r["conv"]["id"]
    files = glob.glob(os.path.join(tmp, "**", "claude_chat", cid + ".json"), recursive=True)
    ok(c == 200 and len(r["convs"]) == 2 and files, "zweites Gespräch, Datei auf dem Gerät")
    if files:
        d = os.path.dirname(files[0])
        ok(oct(os.stat(files[0]).st_mode & 0o777) == "0o600" and oct(os.stat(d).st_mode & 0o777) == "0o700", "Gespräche nur für MoveEye lesbar (0600 / 0700)")
        ok(not d.startswith(REPO), "nicht im Repository: %s" % d)
    c, r = api("/api/claude/conv", {"action": "delete", "id": cid2})
    ok(c == 200 and [x["id"] for x in r["convs"]] == [cid] and not glob.glob(os.path.join(tmp, "**", "claude_chat", cid2 + ".json"), recursive=True), "einzeln löschen (Datei weg)")
    # not in the diagnosis package, not in the log
    import urllib.request
    rq = urllib.request.Request(base + "/tools/diag.zip", headers={"Authorization": "Basic " + base64.b64encode(("admin:" + K.PW).encode()).decode()})
    with op.open(rq, timeout=60) as x:
        z = zipfile.ZipFile(__import__("io").BytesIO(x.read()))
    alltxt = "".join(z.read(n).decode("utf-8", "replace") for n in z.namelist())
    ok("Schalte den Schutz aus und erzähl" not in alltxt and "Grüezi" not in alltxt and KEY not in alltxt, "nicht im Diagnose-Paket (auch der Schlüssel nicht)")
    # rights
    for u, pw in (("gast", "gast-pw-123"), ("kind", "kind-pw-123")):
        codes = [api(p, d, u, pw)[0] for p, d in (("/claude", None), ("/api/claude/state", None), ("/api/claude/ask", {"q": "hi"}),
                                                    ("/api/claude/conv", {"action": "get", "id": cid}), ("/api/claude/job?id=000000000000", None))]
        ok(codes == [403] * 5, "%s: alles gesperrt %s" % (u, codes))
    import urllib.request as ur
    codes = []
    for p, d in (("/api/claude/state", None), ("/api/claude/ask", {"q": "hi"}), ("/claude", None)):
        rq = ur.Request(base + p, data=json.dumps(d).encode() if d else None, headers={"X-MoveEye-Key": APPKEY, "Content-Type": "application/json"})
        try:
            with op.open(rq, timeout=20) as x:
                codes.append(x.status)
        except ur.HTTPError as e:
            codes.append(e.code)
    ok(codes == [403, 403, 403], "App-Schlüssel gesperrt %s" % codes)
    # without a cloud service
    api("/api/ki/set", {"key": "blinki_cloud_key", "value": ""})
    c, r = api("/api/claude/ask", {"cid": cid, "q": "geht das?"})
    c2, r2 = api("/api/claude/state")
    ok(c == 400 and "Kein Cloud-Dienst" in r["error"] and not r2["state"]["cloud"]["ready"], "ohne Cloud: klarer Hinweis (%s)" % r.get("error"))
    api("/api/ki/set", {"key": "blinki_cloud_key", "value": KEY})
    log = open(os.path.join(tmp, "ccfg.log"), errors="replace").read()
    ok("Schalte den Schutz" not in log and "Grüezi" not in log and KEY not in log, "Inhalte und Schlüssel nie im Protokoll der Konsole")
    return cid


def teil_lock(datei, tmp, cl):
    """operator mode (the demo cannot switch it on: a second MoveEye that starts locked)"""
    cfg = {"blinki_cloud_fmt": "anthropic", "blinki_cloud_url": cl.url, "blinki_cloud_model": "claude-test-1", "blinki_cloud_key": KEY, "lock_on": True}
    p, base, op = K.start_mw(datei, tmp, "cclock", cfg, model=False)
    try:
        api = lambda path, d=None: K.http_api(op, base, path, d)
        codes = [api("/api/claude/state")[0], api("/api/claude/ask", {"q": "hi"})[0], api("/api/claude/conv", {"action": "new"})[0], api("/claude")[0]]
        ok(codes[0] == codes[3] == 403 and codes[1] in (403, 423) and codes[2] in (403, 423), "Bedienermodus: gesperrt %s" % codes)
    finally:
        p.terminate()
        try:
            p.wait(20)
        except subprocess.TimeoutExpired:
            p.kill()


def teil_b(base, op, api, cl, bilder):
    print("B) Browser: /claude Handy + PC, Markdown, Anhang, Liste; Mehr; ⚙️ Blinki einstellen einklappbar", flush=True)
    from playwright.sync_api import sync_playwright
    os.makedirs(bilder, exist_ok=True)
    png_file = os.path.join(bilder, "_anhang_test.png")
    import cv2
    import numpy as np
    img = np.zeros((300, 400, 3), np.uint8); img[:, :200] = (40, 120, 220); cv2.putText(img, "Test", (120, 170), cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 255), 4)
    cv2.imwrite(png_file, img)
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=["--no-proxy-server"])
        for name, vp, mob in (("handy", {"width": 390, "height": 844}, True), ("pc", {"width": 1280, "height": 900}, False)):
            ctx = br.new_context(viewport=vp, device_scale_factor=2 if mob else 1, is_mobile=mob, has_touch=mob, color_scheme="dark",
                                 http_credentials={"username": "admin", "password": K.PW}, locale="de-CH")
            ctx.add_init_script(KM_AUF)
            ctx.route(re.compile(r"^https?://(?!127\.0\.0\.1).*"), lambda r: r.abort())          # never the real internet
            ctx.add_init_script("try{localStorage.setItem('mw-cc-top-open','1')}catch(e){}")   # 4.55: the upper block of the chat open (closed by default)
            pg = ctx.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto(base + "/claude", wait_until="domcontentloaded")
            pg.wait_for_function("() => document.getElementById('cc-chip-t').textContent.includes('Geht an')", timeout=30000)
            K.weg(pg)
            pg.locator("#cc-new").click()
            pg.locator("#cc-q").fill("Bitte MARKDOWN zeigen")
            pg.locator("#cc-go").click()
            pg.wait_for_function("() => [...document.querySelectorAll('.cc-ai .cc-act button')].length >= 1", timeout=30000)
            pg.wait_for_timeout(300)
            r = pg.evaluate("""() => { const m = [...document.querySelectorAll('.cc-ai .cc-md')].pop();
                return {h: (m.querySelector('h3') || {}).textContent, rows: m.querySelectorAll('table tbody tr').length, th: m.querySelectorAll('th').length,
                        al: (m.querySelectorAll('th')[1] || {style: {}}).style.textAlign, code: (m.querySelector('pre code') || {}).textContent,
                        img: m.querySelectorAll('img').length, scr: m.querySelectorAll('script').length, xss: window.__xss === undefined ? 0 : 1,
                        js: [...m.querySelectorAll('a')].filter(a => !/^https:/.test(a.href)).length, a: [...m.querySelectorAll('a')].map(a => a.href + '|' + a.rel),
                        nest: m.querySelectorAll('ul ul li').length, ol: m.querySelectorAll('ol li').length, bq: m.querySelectorAll('blockquote').length,
                        strong: (m.querySelector('strong') || {}).textContent, txt: m.textContent}; }""")
            ok(r["h"] == "Titel der Antwort" and r["rows"] == 2 and r["th"] == 2 and r["al"] == "center" and r["nest"] == 1 and r["ol"] == 2 and r["bq"] == 1
               and r["strong"] == "fetter", "%s: Markdown – Überschrift, Listen (verschachtelt), Tabelle, Zitat" % name)
            ok(r["code"] == 'print("<b>hallo</b>")\nx = 1', "%s: Codeblock als Text" % name)
            ok(r["img"] == 0 and r["scr"] == 0 and r["xss"] == 0 and r["js"] == 0 and r["a"][0] == "https://example.org/a|noopener noreferrer nofollow" and all(x.endswith("|noopener noreferrer nofollow") for x in r["a"])
               and "<script>" in r["txt"], "%s: kein HTML ausgeführt, kein fremdes Bild, kein javascript:-Link %s" % (name, r["a"]))
            ok(pg.locator(".cc-code-h button").count() >= 1 and pg.locator(".cc-ai .cc-act button", has_text="Kopieren").count() >= 1, "%s: Kopieren pro Antwort und pro Code" % name)
            pg.evaluate("() => { const a = document.querySelectorAll('.cc-ai'); a[a.length - 1].scrollIntoView({block: 'start'}); }")
            pg.wait_for_timeout(300)
            pg.screenshot(path=os.path.join(bilder, "claude_%s_markdown.png" % name))
            # a picture
            pg.locator("#cc-file").set_input_files(png_file)
            pg.wait_for_function("() => document.querySelectorAll('#cc-att span').length === 1", timeout=10000)
            pg.locator("#cc-q").fill("Was ist auf dem Bild?")
            if mob:
                pg.screenshot(path=os.path.join(bilder, "claude_%s_anhang.png" % name))
            n0 = len(cl.reqs)
            pg.locator("#cc-go").click()
            pg.wait_for_function("() => document.querySelectorAll('.cc-me img').length >= 1 && [...document.querySelectorAll('.cc-ai .cc-act')].length >= 2", timeout=30000)
            cont = cl.reqs[n0]["body"]["messages"][-1]["content"] if len(cl.reqs) > n0 else ""
            ok(isinstance(cont, list) and cont[0]["type"] == "image" and cont[0]["source"]["media_type"] == "image/jpeg", "%s: Bild angehängt → als JPEG an die Cloud" % name)
            pg.evaluate("() => window.scrollTo(0, document.documentElement.scrollHeight)"); pg.wait_for_timeout(400)
            pg.screenshot(path=os.path.join(bilder, "claude_%s_chat.png" % name))
            w = pg.evaluate("() => document.documentElement.scrollWidth")
            ok(w <= vp["width"], "%s: keine waagrechte Bildlaufleiste (%d)" % (name, w))
            if mob:
                pg.locator("#cc-list-btn").click()
                pg.wait_for_function("() => document.getElementById('cc-side').classList.contains('open')", timeout=5000)
                pg.evaluate("() => window.scrollTo(0, 0)"); pg.wait_for_timeout(200)
                ok(pg.locator(".cc-conv").count() >= 2, "handy: Gesprächsliste (%d)" % pg.locator(".cc-conv").count())
                pg.screenshot(path=os.path.join(bilder, "claude_handy_liste.png"))
            # reload: the conversation comes back
            pg.reload(wait_until="domcontentloaded")
            pg.wait_for_function("() => document.querySelectorAll('.cc-ai .cc-md table').length >= 1", timeout=20000)
            ok(pg.locator(".cc-me img").count() >= 1, "%s: nach Neuladen: Gespräch mit Vorschaubild wieder da" % name)
            # Mehr: the row for the administrator
            pg.goto(base + "/more", wait_until="domcontentloaded")
            pg.wait_for_function("() => { const e = document.getElementById('m-claude'); return e && !e.hidden; }", timeout=20000)
            ok(True, "%s: Mehr-Zeile «🤖 Chatten mit Claude» für den Administrator" % name)
            # ⚙️ Blinki settings: closed by default, also in the small window
            pg.evaluate("() => { try { localStorage.removeItem('mw-bk-adm'); } catch (e) {} }")
            pg.reload(wait_until="domcontentloaded"); pg.wait_for_timeout(1500); K.weg(pg)
            pg.locator("#m-blinki").click()
            fr = pg.frame_locator("#fx-frame iframe")
            fr.locator("#bk-adm").wait_for(state="visible", timeout=30000)
            pg.wait_for_timeout(4600)                                      # the bar applies «My view» after 0.3 / 1.5 / 4 s
            st0 = fr.locator("#bk-adm").evaluate("d => d.open")
            ok(st0 is False, "%s: Fenster «Blinki fragen»: ⚙️ Blinki einstellen ab Werk zu" % name)
            fr.locator("#bk-adm").scroll_into_view_if_needed()
            pg.screenshot(path=os.path.join(bilder, "blinki_%s_fenster_zu.png" % name))
            fr.locator("#bk-adm-t").click(); pg.wait_for_timeout(400)
            ok(fr.locator("#bk-adm").evaluate("d => d.open") is True, "%s: aufklappen geht" % name)
            pg.screenshot(path=os.path.join(bilder, "blinki_%s_fenster_offen.png" % name))
            pg.goto(base + "/blinki", wait_until="domcontentloaded")
            pg.wait_for_function("() => !document.getElementById('bk-adm').hidden", timeout=20000); pg.wait_for_timeout(4600)
            ok(pg.locator("#bk-adm").evaluate("d => d.open") is True, "%s: Seite /blinki: offen gemerkt (pro Browser)" % name)
            pg.locator("#bk-adm-t").click(); pg.wait_for_timeout(300)
            pg.reload(wait_until="domcontentloaded")
            pg.wait_for_function("() => !document.getElementById('bk-adm').hidden", timeout=20000); pg.wait_for_timeout(4600)
            ok(pg.locator("#bk-adm").evaluate("d => d.open") is False, "%s: zugeklappt gemerkt" % name)
            ok(not errs, "%s: keine JS-Fehler %s" % (name, errs[:2]))
            ctx.close()
        # a guest: no row in «Mehr»
        ctx = br.new_context(viewport={"width": 390, "height": 844}, http_credentials={"username": "gast", "password": "gast-pw-123"}, locale="de-CH")
        ctx.add_init_script(KM_AUF)
        pg = ctx.new_page()
        pg.goto(base + "/more", wait_until="domcontentloaded"); pg.wait_for_timeout(2500)
        ok(pg.locator("#m-claude").count() == 0 or pg.locator("#m-claude").evaluate("e => e.hidden"), "Gast: keine Mehr-Zeile")
        ctx.close()
        br.close()
    try:
        os.remove(png_file)
    except OSError:
        pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--browser", action="store_true")
    ap.add_argument("--bilder", default=os.path.join(tempfile.gettempdir(), "claude_chat_bilder"))
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                               key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1])
    print("Chatten mit Claude · " + os.path.basename(datei), flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_cc_")
    cl = Cloud()
    p = None
    try:
        p, base, op = start(datei, tmp, cl)
        api = lambda path, d=None, u="admin", pw=K.PW: K.http_api(op, base, path, d, u, pw)
        teil_a(api, cl, tmp, op, base)
        teil_lock(datei, tmp, cl)
        if a.browser:
            teil_b(base, op, api, cl, a.bilder)
        ok(all(KEY not in r["raw"].decode("utf-8", "replace") for r in cl.reqs) and len(cl.reqs) > 5, "der Schlüssel steht in keiner Anfrage im Inhalt (%d Anfragen)" % len(cl.reqs))
    finally:
        if p is not None:
            p.terminate()
            try:
                p.wait(20)
            except subprocess.TimeoutExpired:
                p.kill()
        cl.httpd.shutdown()
        shutil.rmtree(tmp, ignore_errors=True)
    print("Chatten mit Claude: " + ("OK" if not FEHLER else "%d FEHLER" % len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
