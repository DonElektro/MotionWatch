#!/usr/bin/env python3
"""Test «Chatten mit Claude»: thinking in der Werkzeug-Schleife (Teil 639zzzzk_claude_werkzeuge) und Vorschau / grosse Ansicht der
Dateien (Teil 639zzzzk_claude_x_vorschau) – ohne echten Dienst.

Die Ersatz-Cloud verhält sich wie die echte API (Doku 12/2026, «Preserving thinking blocks»): jede Antwort beginnt mit einem
thinking-Block (Text leer wie display «omitted», oder mit Text), dessen Inhalt nur als signature_delta kommt; dazu redacted_thinking.
In der nächsten Anfrage derselben Antwort muss jeder Block vollständig und unverändert zurück sein, sonst HTTP 400 mit dem echten
Wortlaut «messages.N.content.M.thinking: each thinking block must contain thinking» bzw. «Expected thinking … but found tool_use».

  A) im eigenen Prozess: 7 Runden Werkzeuge (messages.21 wie im Test des Besitzers), redacted_thinking, Text im thinking,
     ein abgebrochener Block (ohne signature) → alle thinking-Blöcke dieser Nachricht weg, gespeicherte kaputte Blöcke repariert.
  B) über HTTP + --browser (390 px + PC): Vorschau im Chat (Bild, SVG mit Skript nur als <img>, PDF erste Seite, Markdown, CSV,
     JSON, Text / HTML nur als Text, Ton, Video, sonst Karte), «Öffnen ›» → Ansicht mit ‹ Zurück (Knopf, Zurück des Browsers),
     Herunterladen, Anhänge (Bild gross, Markdown), im Fenster von «Mehr»; Rechte (Gast, App-Schlüssel), nur «🤖 Claude», Kopfzeilen.

  python3 werkzeuge/claude_vorschau_test.py [--datei X.py] [--browser] [--bilder ORDNER]
"""
import argparse
import base64
import glob
import hashlib
import http.server
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import wave

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import ki_test as K  # noqa: E402

FEHLER = K.FEHLER
ok = K.ok
KEY = "sk-test-GEHEIM-1234567890abcdef"
APPKEY = "me_ccvtest_0123456789abcdef"
import cv2 as _cv2  # noqa: E402
import numpy as _np  # noqa: E402


def _jpg():
    a = _np.zeros((300, 400, 3), _np.uint8); a[:] = (230, 200, 140)
    _cv2.rectangle(a, (185, 170), (215, 290), (40, 70, 110), -1); _cv2.circle(a, (200, 130), 80, (60, 160, 60), -1)
    return _cv2.imencode(".jpg", a)[1].tobytes()


def _wav():
    b = io.BytesIO()
    with wave.open(b, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000); w.writeframes(b"\x00\x10" * 4000)
    return b.getvalue()


def _pdf():
    objs = ["<< /Type /Catalog /Pages 2 0 R >>", "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
            "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 200] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
            None, "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    st = b"BT /F1 24 Tf 30 100 Td (Seite 1) Tj ET"
    out = b"%PDF-1.4\n"; offs = []
    for k, o in enumerate(objs):
        offs.append(len(out))
        body = (b"<< /Length %d >>\nstream\n" % len(st) + st + b"\nendstream") if o is None else o.encode()
        out += b"%d 0 obj\n" % (k + 1) + body + b"\nendobj\n"
    x = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1) + b"".join(b"%010d 00000 n \n" % o for o in offs)
    out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objs) + 1, x)
    return out


JPG = _jpg()
FILES = {   # what the sandbox «makes»: file_id -> (name, bytes)
    "file_baum": ("baum.jpg", JPG),
    "file_svg": ("bild.svg", b'<svg xmlns="http://www.w3.org/2000/svg" width="80" height="60"><script>parent.PWNED=1;top.PWNED=1</script>'
                             b'<rect width="80" height="60" fill="#3a7"/></svg>'),
    "file_pdf": ("doku.pdf", _pdf()),
    "file_json": ("daten.json", json.dumps({"a": 1, "liste": [1, 2, 3], "text": "<b>fett</b>"}).encode()),
    "file_html": ("seite.html", b"<h1>Titel</h1><script>window.PWNED=1;parent.PWNED=1</script><img src=x onerror=\"parent.PWNED=2\">"),
    "file_wav": ("ton.wav", _wav()),
    "file_mp4": ("film.mp4", b"\x00\x00\x00\x18ftypmp42" + b"\x00" * 200),
    "file_bin": ("archiv.dat", b"\x01\x02\x03" * 50),
}
SCRIPT = {   # keyword in the question -> rounds
    "RUNDEN": [[("tool", "backpack_list", {"path": ""})]] * 7 + [[("text", "Fertig nach sieben Runden.")]],
    "REDACT": [[("redacted",), ("tool", "backpack_list", {"path": ""})], [("text", "Mit redacted fertig.")]],
    "DENKTEXT": [[("tool", "backpack_list", {"path": ""})], [("text", "Mit Denktext fertig.")]],
    "ABBRUCH": [[("cut",), ("tool", "backpack_list", {"path": ""})], [("text", "Trotz Abbruch fertig.")]],
    "PAUSE": [[("text", "Rechne."), ("stop", "pause_turn")], [("text", "Weiter nach Pause.")]],
    "SCHREIB": [[("tool", "backpack_write", {"path": "notizen/liste.md", "content": "# Einkauf\n\n- **Brot**\n- Milch\n\n<script>parent.PWNED=3</script>\n"}),
                 ("tool", "backpack_write", {"path": "tabelle.csv", "content": 'Name,Menge,Notiz\nBrot,2,"frisch, warm"\nMilch,1,\nÄpfel,6,"Sorte ""Gala"""\n'}),
                 ("tool", "backpack_write", {"path": "lang.txt", "content": "\n".join("Zeile %d" % k for k in range(400))})],
                [("tool", "backpack_read", {"path": "notizen/liste.md"})], [("text", "Drei Dateien angelegt.")]],
    "DATEIEN": [[("srv", list(FILES)), ("text", "Alles gemacht.")]],
}


class Cloud:
    def __init__(self):
        self.reqs, self.errors, self.sent_sig = [], [], {}
        self.thinking_text = False
        me = self

        class H(http.server.BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *x):
                pass

            def send_json(self, code, obj):
                b = json.dumps(obj).encode()
                self.send_response(code); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

            def do_GET(self):
                m = re.match(r"^/v1/files/([A-Za-z0-9_]+)(/content)?$", self.path)
                if m and m.group(1) in FILES:
                    nm, data = FILES[m.group(1)]
                    if m.group(2):
                        self.send_response(200); self.send_header("Content-Length", str(len(data))); self.end_headers(); self.wfile.write(data); return
                    return self.send_json(200, {"id": m.group(1), "filename": nm, "size_bytes": len(data), "downloadable": True})
                self.send_json(404, {"error": {"type": "not_found_error"}})

            def do_DELETE(self):
                self.send_json(200, {"type": "file_deleted"})

            def check(self, msgs):
                """the rules of the real API for thinking in a tool-use turn"""
                for n, m in enumerate(msgs):
                    if m.get("role") != "assistant" or not isinstance(m.get("content"), list):
                        continue
                    for k, b in enumerate(m["content"]):
                        if b.get("type") == "thinking":
                            if not b.get("signature") or not isinstance(b.get("thinking"), str):
                                return "messages.%d.content.%d.thinking: each thinking block must contain thinking" % (n, k)
                            if b["signature"] not in me.sent_sig or me.sent_sig[b["signature"]] != b["thinking"]:
                                return "messages.%d.content.%d: thinking blocks in the latest assistant message cannot be modified" % (n, k)
                        if b.get("type") == "redacted_thinking" and not b.get("data"):
                            return "messages.%d.content.%d.data: Field required" % (n, k)
                        if b.get("type") == "text" and not b.get("text"):
                            return "messages.%d.content.%d.text: text content blocks must be non-empty" % (n, k)
                    tu = [b for b in m["content"] if b.get("type") == "tool_use"]
                    if tu and me.full.get(tu[0].get("id")) and m["content"][0].get("type") not in ("thinking", "redacted_thinking"):
                        return "messages.%d.content.0.type: Expected `thinking` or `redacted_thinking`, but found `tool_use`." % n
                return ""

            def do_POST(self):
                raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
                if self.path.endswith("/v1/files"):
                    return self.send_json(200, {"id": "file_up1", "type": "file"})
                body = json.loads(raw or b"{}")
                me.reqs.append(body)
                msgs = body.get("messages") or []
                err = self.check(msgs)
                if err:
                    me.errors.append(err)
                    return self.send_json(400, {"type": "error", "error": {"type": "invalid_request_error", "message": err}})
                qi = max([k for k, m in enumerate(msgs) if m.get("role") == "user" and (isinstance(m.get("content"), str) or not any(
                    isinstance(b, dict) and b.get("type") == "tool_result" for b in m.get("content") or []))] or [0])
                q = msgs[qi].get("content") if msgs else ""
                q = q if isinstance(q, str) else json.dumps(q)
                plan = next((v for k, v in SCRIPT.items() if k in q), [[("text", "Hallo.")]])
                rnd = sum(1 for m in msgs[qi + 1:] if m.get("role") == "assistant")
                items = plan[min(rnd, len(plan) - 1)]
                self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.send_header("Transfer-Encoding", "chunked"); self.end_headers()

                def chunk(s):
                    b = s.encode(); self.wfile.write(b"%x\r\n%s\r\n" % (len(b), b)); self.wfile.flush()

                def ev(d):
                    chunk("event: %s\ndata: %s\n\n" % (d["type"], json.dumps(d)))
                ev({"type": "message_start", "message": {"id": "m", "container": {"id": "cont_v", "expires_at": "x"}}})
                i = 0
                complete = "cut" not in [it[0] for it in items]
                # every answer starts with thinking (Claude 5: on by default)
                sig = "sig-%d-%s" % (rnd, os.urandom(6).hex())
                txt = "Ich überlege kurz." if me.thinking_text or "DENKTEXT" in q else ""
                ev({"type": "content_block_start", "index": i, "content_block": {"type": "thinking", "thinking": "", "signature": ""}})
                ev({"type": "content_block_delta", "index": i, "delta": {"type": "thinking_delta", "thinking": txt[:6]}})
                if txt[6:]:
                    ev({"type": "content_block_delta", "index": i, "delta": {"type": "thinking_delta", "thinking": txt[6:]}})
                if complete:
                    ev({"type": "content_block_delta", "index": i, "delta": {"type": "signature_delta", "signature": sig}})
                    me.sent_sig[sig] = txt
                ev({"type": "content_block_stop", "index": i}); i += 1
                stop = "end_turn"
                for it in items:
                    if it[0] == "redacted":
                        ev({"type": "content_block_start", "index": i, "content_block": {"type": "redacted_thinking", "data": "ENC-" + os.urandom(8).hex()}})
                        ev({"type": "content_block_stop", "index": i}); i += 1
                    elif it[0] == "text":
                        ev({"type": "content_block_start", "index": i, "content_block": {"type": "text", "text": ""}})
                        for k in range(0, len(it[1]), 7):
                            ev({"type": "content_block_delta", "index": i, "delta": {"type": "text_delta", "text": it[1][k:k + 7]}})
                        ev({"type": "content_block_stop", "index": i}); i += 1
                    elif it[0] == "tool":
                        tid = "toolu_%d_%d_%s" % (rnd, i, os.urandom(3).hex())
                        me.full[tid] = complete
                        ev({"type": "content_block_start", "index": i, "content_block": {"type": "tool_use", "id": tid, "name": it[1], "input": {}}})
                        ev({"type": "content_block_delta", "index": i, "delta": {"type": "input_json_delta", "partial_json": json.dumps(it[2])}})
                        ev({"type": "content_block_stop", "index": i}); i += 1
                        stop = "tool_use"
                    elif it[0] == "srv":
                        tid = "srvtoolu_%d" % i
                        ev({"type": "content_block_start", "index": i, "content_block": {"type": "server_tool_use", "id": tid, "name": "bash_code_execution", "input": {}}})
                        ev({"type": "content_block_delta", "index": i, "delta": {"type": "input_json_delta", "partial_json": json.dumps({"command": "python3 mach.py"})}})
                        ev({"type": "content_block_stop", "index": i}); i += 1
                        res = {"type": "bash_code_execution_result", "stdout": "ok", "stderr": "", "return_code": 0,
                               "content": [{"type": "bash_code_execution_output", "file_id": f} for f in it[1]]}
                        ev({"type": "content_block_start", "index": i, "content_block": {"type": "bash_code_execution_tool_result", "tool_use_id": tid, "content": res}})
                        ev({"type": "content_block_stop", "index": i}); i += 1
                    elif it[0] == "stop":
                        stop = it[1]
                ev({"type": "message_delta", "delta": {"stop_reason": stop}})
                ev({"type": "message_stop"})
                self.wfile.write(b"0\r\n\r\n"); self.wfile.flush()
        self.full = {}
        self.httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.httpd.daemon_threads = True
        self.url = "http://127.0.0.1:%d/v1" % self.httpd.server_address[1]
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()


TEIL_A = r'''
import json, os, sys, time
sys.path.insert(0, os.environ["KI_HIER"])
import ki_test as K
import claude_vorschau_test as T
src = open(sys.argv[1], encoding="utf-8").read()
i = src.rfind('\nif __name__ == "__main__":')
ns = {"__name__": "mw_ccv_a", "__file__": os.path.abspath(sys.argv[1])}
exec(compile(src[:i], sys.argv[1], "exec"), ns)
ok = K.ok
C = ns["CFG"]
cl = T.Cloud()
C.update(lang="de", blinki_cloud_url=cl.url, blinki_cloud_key=T.KEY, blinki_cloud_model="claude-sonnet-5-5", blinki_cloud_fmt="anthropic", tausch_on=True)
ns["CC"]["dir"] = os.path.join(os.environ["KI_TMP"], "cc")
ns["tausch_rate"] = lambda *a, **k: True
def ask(q, cid=""):
    j, e = ns["cc_ask"](cid, q, None, "", "de", False)
    if j is None:
        return None, e
    t = time.time()
    while time.time() - t < 60 and not j.get("fin"):
        time.sleep(0.05)
    return j, e
# ---- 7 rounds of tools: the request of round 8 has 16 messages, all thinking blocks complete
j, e = ask("RUNDEN bitte")
last = cl.reqs[-1]["messages"]
th = [b for m in last if m["role"] == "assistant" for b in m["content"] if b.get("type") == "thinking"]
ok(j and j["state"] == "done" and not j["err"] and "sieben Runden" in j["text"], "7 Runden Werkzeuge mit thinking: fertig, kein 400 (%s)" % ((j or {}).get("err") or e))
ok(len(th) == 7 and all(b["signature"].startswith("sig-") and b["thinking"] == "" for b in th) and not cl.errors, "jede Runde: thinking mit signature unverändert zurück (%d Blöcke, Fehler %s)" % (len(th), cl.errors[:1]))
ok(all(m["content"][0]["type"] == "thinking" for m in last if m["role"] == "assistant"), "thinking steht vor tool_use (Reihenfolge wie geliefert)")
ok(len(last) >= 15, "Verlauf so lang wie im Test des Besitzers (%d Nachrichten)" % len(last))
cid = j["cid"]
# ---- the next question: earlier answers only as text (allowed), no thinking of the finished answer
j, e = ask("Hallo nochmals", cid)
first = cl.reqs[-1]["messages"]
ok(j["state"] == "done" and all(isinstance(m["content"], str) for m in first if m["role"] == "assistant"), "abgeschlossene Antworten: nur Text, ohne thinking")
# ---- redacted_thinking and thinking with text
j, e = ask("REDACT bitte")
blk = cl.reqs[-1]["messages"][-2]["content"]
ok(j["state"] == "done" and [b["type"] for b in blk] == ["thinking", "redacted_thinking", "tool_use"] and blk[1]["data"].startswith("ENC-"), "redacted_thinking unverändert zurück: %s" % [b["type"] for b in blk])
j, e = ask("DENKTEXT bitte")
blk = cl.reqs[-1]["messages"][-2]["content"]
ok(j["state"] == "done" and blk[0]["thinking"] == "Ich überlege kurz." and "Ich überlege" not in j["text"], "thinking mit Text: ganz zurück, nicht in der Antwort")
# ---- a block without signature (cut stream): never sent, the whole thinking of that message goes
j, e = ask("ABBRUCH bitte")
blk = cl.reqs[-1]["messages"][-2]["content"]
ok(j["state"] == "done" and [b["type"] for b in blk] == ["tool_use"] and not any("each thinking" in x for x in cl.errors), "unvollständiger Block: weggelassen statt leer gesendet (%s)" % [b["type"] for b in blk])
# ---- pause_turn with thinking
j, e = ask("PAUSE bitte")
blk = cl.reqs[-1]["messages"][-1]["content"]
ok(j["state"] == "done" and blk[0]["type"] == "thinking" and blk[0]["signature"], "pause_turn: thinking mit zurück")
# ---- the cleaner itself
cb = ns["ccf_clean_blocks"]
x = cb([{"type": "thinking", "thinking": "", "signature": "s1"}, {"type": "thinking", "thinking": "", "signature": ""}, {"type": "text", "text": ""}, {"type": "tool_use", "id": "t", "name": "n", "input": {}}])
ok([b["type"] for b in x] == ["tool_use"], "ein Block kaputt: alle thinking-Blöcke dieser Nachricht weg, leerer Text weg")
x = cb([{"type": "redacted_thinking", "data": ""}, {"type": "text", "text": "a"}])
ok([b["type"] for b in x] == ["text"], "redacted ohne data weg")
ok(cb([{"type": "thinking", "thinking": "", "signature": "s"}, {"type": "text", "text": "a"}])[0] == {"type": "thinking", "thinking": "", "signature": "s"}, "vollständiger Block unverändert")
# ---- a saved conversation with broken blocks: repaired when loaded
p = os.path.join(ns["CC"]["dir"], cid + ".json")
c = json.load(open(p, encoding="utf-8"))
c["msgs"].append({"role": "assistant", "text": "alt", "content": [{"type": "thinking", "thinking": ""}, {"type": "text", "text": "alt"}]})
json.dump(c, open(p, "w", encoding="utf-8"))
c2 = ns["cc_load"](cid)
ok(c2["msgs"][-1]["content"] == [{"type": "text", "text": "alt"}], "gespeichertes Gespräch: leerer thinking-Block beim Laden entfernt")
ms = [{"role": "user", "content": "x"}, {"role": "assistant", "content": [{"type": "thinking", "thinking": "", "signature": ""}, {"type": "tool_use", "id": "a", "name": "b", "input": {}}]}]
ok(ns["ccf_clean_msgs"](ms) == 1 and ms[1]["content"][0]["type"] == "tool_use", "vor jeder Anfrage geprüft")
ok(not any("each thinking block" in x for x in cl.errors), "nie «each thinking block must contain thinking»: %s" % cl.errors[:2])
# ---- the preview: kinds by extension only, only «🤖 Claude»
k = ns["ccp_kind"]
ok(k("a.png")[0] == "image" and k("a.svg") == ("svg", "image/svg+xml") and k("a.html") == ("text", "") and k("a.md")[0] == "md" and k("a.exe") == ("file", ""), "Vorschau-Art nur nach Endung, HTML nur als Text")
ok(ns["ccf_write"]("v/notiz.md", "# Hallo")[0], "Datei im Ordner")
fid = next(m["id"] for m in ns["TZ"]["files"].values() if m["name"] == "notiz.md")
inf = ns["ccp_info"](fid)
ok(inf and inf["kind"] == "md" and inf["text"] == "# Hallo" and inf["path"] == "v/notiz.md" and "raw" not in inf, "Angaben: Text, Pfad, kein /raw für Text")
admin = {"key": "admin", "name": "Admin", "admin": True, "perms": set(ns["TZ_PERMS"]), "is_admin": True}
ns["tausch_mkdir"](admin, "Familie", "de")
okc, _e, r_ = ns["tausch_create"](admin, {"name": "geheim.txt", "text": "GEHEIM", "folder": "Familie"}, "text", "de")
gid = (r_ or {}).get("id") or next(m["id"] for m in ns["TZ"]["files"].values() if m["name"] == "geheim.txt")
ok(ns["ccp_info"](gid) is None and ns["ccp_file"]("../" + fid) == (None, None), "anderer Ordner / falsche Kennung: nichts")
print("RESULT " + json.dumps(K.FEHLER))
'''


def teil_a(datei, tmp):
    print("A) im eigenen Prozess: thinking in der Werkzeug-Schleife, Reparatur, Vorschau-Angaben", flush=True)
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


def teil_b(datei, tmp, browser, bilder):
    print("B) über HTTP" + (" + Browser 390 px / PC" if browser else ""), flush=True)
    cl = Cloud()
    cfg = {"blinki_cloud_fmt": "anthropic", "blinki_cloud_url": cl.url, "blinki_cloud_model": "claude-sonnet-5-5", "blinki_cloud_key": KEY,
           "app_keys": [{"id": "abc123", "name": "test", "h": hashlib.sha256(("mw-appkey|" + APPKEY).encode()).hexdigest(), "scope": ""}]}
    p, base, op = K.start_mw(datei, tmp, "bcfg", cfg, model=False)
    try:
        api = lambda path, d=None, u="admin", pw=K.PW: K.http_api(op, base, path, d, u, pw)
        c, r = api("/api/claude/ask", {"q": "SCHREIB drei Dateien"})
        cid = r.get("cid")
        conv = wait_job(api, cid)
        c, r = api("/api/claude/ask", {"q": "DATEIEN bitte", "cid": cid})
        conv = wait_job(api, cid)
        md_b64 = base64.b64encode("## Anhang\n\n| a | b |\n|---|---|\n| 1 | 2 |\n".encode()).decode()
        c, r = api("/api/claude/ask", {"q": "Hier meine Anhänge", "cid": cid, "files": [
            {"name": "anhang.md", "type": "text/markdown", "data": md_b64},
            {"name": "foto.jpg", "type": "image/jpeg", "data": base64.b64encode(JPG).decode()}]})
        conv = wait_job(api, cid)
        acts = [a for m in conv["msgs"] for a in m.get("acts") or []]
        fids = {a["path"].split("/")[-1]: a.get("fid") for a in acts if a.get("k") == "file" and a.get("fid")}
        ok(all(n in fids for n in ("liste.md", "tabelle.csv", "lang.txt", "baum.jpg", "bild.svg", "doku.pdf", "seite.html", "ton.wav")) and not cl.errors,
           "Dateien angelegt / gelesen / gespeichert, jede mit Kennung, kein 400 (%s)" % sorted(fids))
        ok(any(a.get("op") == "read" and a.get("fid") == fids.get("liste.md") for a in acts), "gelesene Datei hat eine Kennung (Vorschau)")
        # ---- the addresses: rights, only «🤖 Claude», headers
        c, r = api("/api/claude/file?id=" + fids["tabelle.csv"])
        ok(c == 200 and r["file"]["kind"] == "csv" and "Brot" in r["file"]["text"] and r["file"]["dl"] == "/tausch/dl/" + fids["tabelle.csv"], "Angaben CSV mit Text")
        c, r = api("/api/claude/file?id=" + fids["tabelle.csv"], None, "gast", "gast-pw-123")
        import urllib.request as ur
        try:
            c2 = op.open(ur.Request(base + "/api/claude/file?id=" + fids["tabelle.csv"], headers={"X-MoveEye-Key": APPKEY}), timeout=20).status
        except ur.HTTPError as e:
            c2 = e.code
        st3, _h, _b = raw_get(op, base + "/api/claude/raw?id=" + fids["baum.jpg"], "gast", "gast-pw-123")
        ok(c == 403 and c2 == 403 and st3 == 403, "Gast / App-Schlüssel: gesperrt (%s, %s, %s)" % (c, c2, st3))
        st, h, b = raw_get(op, base + "/api/claude/raw?id=" + fids["bild.svg"])
        ok(st == 200 and h.get("Content-Type", "").startswith("image/svg+xml") and "sandbox" in h.get("Content-Security-Policy", "") and h.get("X-Content-Type-Options") == "nosniff",
           "SVG: image/svg+xml, CSP sandbox, nosniff")
        st, h, b = raw_get(op, base + "/api/claude/raw?id=" + fids["seite.html"])
        ok(st == 404, "HTML nie als Datei ausgeliefert (nur als Text in der Vorschau): %d" % st)
        st, h, b = raw_get(op, base + "/api/claude/raw?id=" + fids["doku.pdf"])
        ok(st == 200 and h.get("Content-Type") == "application/pdf" and "attachment" not in h.get("Content-Disposition", "") and h.get("X-Content-Type-Options") == "nosniff", "PDF inline, nosniff")
        st, h, b = raw_get(op, base + "/api/claude/raw?id=" + fids["ton.wav"], extra={"Range": "bytes=0-99"})
        ok(st == 206 and len(b) == 100, "Ton: Teil-Anfragen (Range) für den Spieler (%d)" % st)
        # (another folder of the backpack: Teil A - the demo of MoveEye does not store files over HTTP)
        user_mi = max(k for k, m in enumerate(conv["msgs"]) if m["role"] == "user")
        st, h, b = raw_get(op, base + "/api/claude/att?cid=%s&mi=%d&k=1" % (cid, user_mi))
        c, r = api("/api/claude/att?cid=%s&mi=%d&k=0" % (cid, user_mi))
        ok(st == 200 and b[:3] == b"\xff\xd8\xff" and c == 200 and "| a | b |" in r["text"], "eigene Anhänge: Bild ganz, Text als JSON")
        if browser:
            from playwright.sync_api import sync_playwright
            os.makedirs(bilder, exist_ok=True)
            with sync_playwright() as pw:
                br = pw.chromium.launch(args=["--no-proxy-server"])
                for name, vp, mob in (("handy", {"width": 390, "height": 844}, True), ("pc", {"width": 1280, "height": 900}, False)):
                    ctx = br.new_context(viewport=vp, device_scale_factor=2 if mob else 1, is_mobile=mob, has_touch=mob, color_scheme="dark",
                                         http_credentials={"username": "admin", "password": K.PW}, locale="de-CH", accept_downloads=True)
                    ctx.route(re.compile(r"^https?://(?!127\.0\.0\.1).*"), lambda r: r.abort())
                    pg = ctx.new_page(); errs = []
                    pg.on("pageerror", lambda e: errs.append(str(e)))
                    pg.add_init_script("try { localStorage.setItem('mw-cc-cur', %s); localStorage.setItem('mw-sheet', 'full'); } catch (e) {}" % json.dumps(cid))
                    pg.goto(base + "/claude", wait_until="domcontentloaded")
                    pg.wait_for_function("() => document.querySelectorAll('.cc-pv').length >= 10", timeout=30000)
                    pg.wait_for_timeout(1500)
                    K.weg(pg)
                    info = pg.evaluate("""() => { const cards = [...document.querySelectorAll('.cc-ai .cc-pv')];
                      const by = n => cards.find(c => c.querySelector('.cc-pv-h b').textContent === n);
                      const im = c => { const i = c && c.querySelector('img'); return i ? i.naturalWidth : -1; };
                      return {n: cards.length, baum: im(by('baum.jpg')), svg: im(by('bild.svg')), pdf: im(by('doku.pdf')), pdfcard: !!(by('doku.pdf') && by('doku.pdf').querySelector('.cc-pv-m')),
                        md: !!(by('liste.md') && by('liste.md').querySelector('.cc-md h3')), mdscript: !!(by('liste.md') && by('liste.md').querySelector('script')),
                        csv: by('tabelle.csv') ? [...by('tabelle.csv').querySelectorAll('th,td')].map(x => x.textContent) : [],
                        json: by('daten.json') ? by('daten.json').querySelector('pre').textContent : '',
                        html: by('seite.html') ? by('seite.html').querySelector('pre').textContent : '', htmlimg: by('seite.html') ? by('seite.html').querySelectorAll('img,script,h1').length : -1,
                        audio: !!(by('ton.wav') && by('ton.wav').querySelector('audio')), video: !!(by('film.mp4') && by('film.mp4').querySelector('video')),
                        bin: by('archiv.dat') ? by('archiv.dat').textContent : '', lang: by('lang.txt') ? by('lang.txt').querySelector('pre').textContent.split('\\n').length : 0,
                        scripts: document.querySelectorAll('main script, #cc-chat script, #cc-chat iframe, #cc-chat object, #cc-chat embed').length,
                        pwned: window.PWNED || 0, mdcard: !!document.querySelector('.cc-me .cc-pv .cc-md table'), meimg: document.querySelectorAll('.cc-me .cc-files img').length,
                        claude2: [...document.querySelectorAll('.cc-xf')].some(x => x.textContent.includes('Claude//')) }; }""")
                    ok(info["baum"] > 0 and info["svg"] > 0, "%s: Bild und SVG als <img> geladen (%s, %s)" % (name, info["baum"], info["svg"]))
                    if shutil.which("pdftoppm"):
                        ok(info["pdf"] > 0, "%s: PDF erste Seite als Bild (%s)" % (name, info["pdf"]))
                    else:                                    # without poppler (CI runner): the card instead of a picture
                        ok(info["pdf"] == -1 and info["pdfcard"], "%s: PDF ohne pdftoppm: Karte statt Bild" % name)
                    ok(info["md"] and not info["mdscript"] and "frisch, warm" in info["csv"] and 'Sorte "Gala"' in info["csv"], "%s: Markdown gerendert ohne Skript, CSV-Tabelle mit Anführungszeichen" % name)
                    ok('"liste": [' in info["json"] and "\n  " in info["json"] and info["lang"] <= 14, "%s: JSON formatiert, langer Text gekürzt (%d Zeilen)" % (name, info["lang"]))
                    ok("<script>" in info["html"] and info["htmlimg"] == 0, "%s: HTML nur als Text" % name)
                    ok(info["audio"] and info["video"] and "Keine Vorschau" in info["bin"], "%s: Ton- / Video-Spieler, sonst Karte" % name)
                    ok(info["scripts"] == 0 and info["pwned"] == 0, "%s: kein Skript aus einer Datei ausgeführt (PWNED=%s)" % (name, info["pwned"]))
                    ok(info["mdcard"] and info["meimg"] >= 1 and not info["claude2"], "%s: Anhänge (Markdown-Karte, Bild), kein «Claude//»" % name)
                    pg.locator(".cc-ai .cc-pv").filter(has_text="baum.jpg").first.scroll_into_view_if_needed()
                    pg.screenshot(path=os.path.join(bilder, "vorschau_chat_%s.png" % name))
                    pg.locator(".cc-ai .cc-pv").filter(has_text="tabelle.csv").first.scroll_into_view_if_needed()
                    pg.screenshot(path=os.path.join(bilder, "vorschau_chat2_%s.png" % name))
                    # «Öffnen ›» -> the view with ‹ Back, not the download
                    url0 = pg.url
                    pg.locator(".cc-xf", has_text="baum.jpg").locator("a").first.click()
                    pg.wait_for_function("() => !document.getElementById('cc-view').hidden && document.querySelector('#cc-vbody img') && document.querySelector('#cc-vbody img').naturalWidth > 0", timeout=10000)
                    v = pg.evaluate("() => ({u: location.pathname, back: document.getElementById('cc-vback').textContent, dl: document.getElementById('cc-vdl').getAttribute('href'), "
                                    "dla: document.getElementById('cc-vdl').hasAttribute('download'), n: document.getElementById('cc-vname').textContent})")
                    ok(v["u"] == "/claude" and v["back"] == "‹ Zurück" and v["dl"] == "/tausch/dl/" + fids["baum.jpg"] and v["dla"] and v["n"] == "baum.jpg",
                       "%s: «Öffnen ›» zeigt die Ansicht mit ‹ Zurück und Herunterladen (%s)" % (name, v))
                    pg.screenshot(path=os.path.join(bilder, "ansicht_bild_%s.png" % name))
                    with pg.expect_download(timeout=15000) as d:
                        pg.click("#cc-vdl")
                    ok(d.value.suggested_filename == "baum.jpg", "%s: Herunterladen gibt baum.jpg" % name)
                    pg.click("#cc-vback"); pg.wait_for_timeout(400)
                    ok(pg.evaluate("() => document.getElementById('cc-view').hidden") and pg.url == url0, "%s: ‹ Zurück schliesst, Seite bleibt" % name)
                    # back of the browser closes the view
                    pg.locator(".cc-ai .cc-pv").filter(has_text="liste.md").first.click()
                    pg.wait_for_function("() => !document.getElementById('cc-view').hidden && document.querySelector('#cc-vbody .cc-md h3')", timeout=10000)
                    pg.screenshot(path=os.path.join(bilder, "ansicht_markdown_%s.png" % name))
                    pg.go_back(); pg.wait_for_timeout(500)
                    ok(pg.evaluate("() => document.getElementById('cc-view').hidden") and pg.url.endswith("/claude"), "%s: Zurück des Browsers schliesst die Ansicht" % name)
                    for nm, sel, shot in (("tabelle.csv", "#cc-vbody table td", "ansicht_csv"), ("doku.pdf", "#cc-vbody a[target=_blank]", "ansicht_pdf"),
                                          ("seite.html", "#cc-vbody pre", ""), ("film.mp4", "#cc-vbody video", ""), ("archiv.dat", "#cc-vbody .cc-vcard", "")):
                        pg.locator(".cc-ai .cc-pv").filter(has_text=nm).first.locator(".cc-pv-h").click()
                        try:
                            pg.wait_for_selector(sel, timeout=10000)
                        except Exception:
                            ok(False, "%s: Ansicht %s zeigt nicht %s (%s)" % (name, nm, sel, pg.evaluate("() => document.getElementById('cc-vbody').innerHTML.slice(0, 300)")))
                        if shot:
                            pg.screenshot(path=os.path.join(bilder, "%s_%s.png" % (shot, name)))
                        pg.keyboard.press("Escape"); pg.wait_for_timeout(300)
                    ok(pg.evaluate("() => document.getElementById('cc-view').hidden && !document.querySelector('#cc-vbody script')"), "%s: CSV / PDF / HTML / Video / Datei gross, Esc schliesst" % name)
                    # attachments: picture big from /api/claude/att, Markdown full
                    pg.locator(".cc-me .cc-files img").last.click()
                    pg.wait_for_function("() => { const i = document.querySelector('#cc-vbody img'); return i && i.naturalWidth >= 400; }", timeout=10000)
                    pg.click("#cc-vback"); pg.wait_for_timeout(300)
                    pg.locator(".cc-me .cc-pv").last.click()
                    pg.wait_for_function("() => document.querySelector('#cc-vbody .cc-md table') && !document.getElementById('cc-vdl').hidden", timeout=10000)
                    pg.screenshot(path=os.path.join(bilder, "ansicht_anhang_%s.png" % name))
                    pg.click("#cc-vback"); pg.wait_for_timeout(300)
                    ok(True, "%s: Anhänge gross (Bild ganz, Markdown mit Download)" % name)
                    w = pg.evaluate("() => document.documentElement.scrollWidth")
                    ok(w <= vp["width"], "%s: keine waagrechte Bildlaufleiste (%d)" % (name, w))
                    ok(pg.evaluate("() => window.PWNED || 0") == 0, "%s: auch nach der Ansicht kein Skript aus einer Datei" % name)
                    ok(not errs, "%s: keine JS-Fehler %s" % (name, errs[:2]))
                    ctx.close()
                # ---- in the window of «Mehr» (639zzzzx): «Öffnen ›» stays in the frame, ‹ Back closes only the view
                ctx = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True, color_scheme="dark",
                                     http_credentials={"username": "admin", "password": K.PW}, locale="de-CH")
                ctx.route(re.compile(r"^https?://(?!127\.0\.0\.1).*"), lambda r: r.abort())
                pg = ctx.new_page(); errs = []
                pg.on("pageerror", lambda e: errs.append(str(e)))
                pg.add_init_script("try { localStorage.setItem('mw-cc-cur', %s); localStorage.setItem('mw-sheet', 'mid'); } catch (e) {}" % json.dumps(cid))
                pg.goto(base + "/more", wait_until="domcontentloaded")
                pg.wait_for_selector("#m-claude:not([hidden])", timeout=20000)
                K.weg(pg)
                pg.locator("#m-claude").scroll_into_view_if_needed(); pg.evaluate("() => document.getElementById('m-claude').click()")
                fr = None
                for _n in range(60):
                    fr = next((f for f in pg.frames if f.url.split("?")[0].endswith("/claude")), None)
                    if fr:
                        break
                    pg.wait_for_timeout(250)
                if fr is None:
                    ok(False, "Fenster: /claude im Rahmen nicht gefunden")
                else:
                    fr.wait_for_function("() => document.querySelectorAll('.cc-pv').length >= 10", timeout=30000)
                    u0 = pg.url
                    pg.wait_for_timeout(800)                     # the window opens with an animation
                    fr.evaluate("() => { const x = [...document.querySelectorAll('.cc-xf')].find(x => x.textContent.includes('baum.jpg')); x.scrollIntoView(); x.querySelector('a').click(); }")
                    fr.wait_for_function("() => !document.getElementById('cc-view').hidden && document.querySelector('#cc-vbody img') && document.querySelector('#cc-vbody img').naturalWidth > 0", timeout=10000)
                    ok(pg.url == u0 and "/tausch/dl" not in pg.url, "Fenster: «Öffnen ›» bleibt im Fenster (kein schwarzes Bild): %s" % pg.url)
                    pg.screenshot(path=os.path.join(bilder, "fenster_ansicht_handy.png"))
                    fr.evaluate("() => document.getElementById('cc-vback').click()")
                    try:                                         # auf den Zustand warten statt fester 500 ms (wackelte unter Last)
                        fr.wait_for_function("() => document.getElementById('cc-view').hidden", timeout=10000)
                        zu = True
                    except Exception as e:                       # Rahmen weg = ‹ Zurück hat das ganze Fenster geschlossen
                        zu = False; print("    (%s)" % str(e).splitlines()[0][:160])
                    ok(zu and any(f.url.split("?")[0].endswith("/claude") for f in pg.frames),
                       "Fenster: ‹ Zurück schliesst nur die Ansicht, der Chat bleibt offen")
                    pg.screenshot(path=os.path.join(bilder, "fenster_chat_handy.png"))
                ok(not errs, "Fenster: keine JS-Fehler %s" % errs[:2])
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
    ap.add_argument("--bilder", default=os.path.join(tempfile.gettempdir(), "claude_vorschau_bilder"))
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                               key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1])
    print("Claude: thinking und Vorschau · " + os.path.basename(datei), flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_ccv_")
    try:
        if "a" in a.nur:
            teil_a(datei, tmp)
        if "b" in a.nur:
            teil_b(datei, tmp, a.browser, a.bilder)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("Claude: thinking und Vorschau: " + ("OK" if not FEHLER else "%d FEHLER" % len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
