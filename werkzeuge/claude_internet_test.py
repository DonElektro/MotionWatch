#!/usr/bin/env python3
"""Test «Chatten mit Claude»: Internetzugang (Teil 639zzzzk_claude_y_internet) – ohne echten Dienst, nie das echte Internet.

Die Ersatz-Cloud spricht «Anthropic Messages» mit Stream: thinking (signature), server_tool_use web_search / web_fetch,
web_search_tool_result (encrypted_content), web_fetch_tool_result, Text mit citations (citations_delta, encrypted_index), Fehler im
Ergebnis (max_uses_exceeded), dazu wie die echte API: abgelehnte neuere Fassung, «allowed_callers» verlangt, Websuche in der Console
aus. In der nächsten Anfrage derselben Antwort muss alles unverändert zurück sein, sonst 400.

  A) im eigenen Prozess: Werkzeuge (Fassung, max_uses, Sperrliste, kein Beta-Kopf), Quellen (zitiert zuerst, nur http(s)),
     Verlauf mit Werkzeug danach, web_fetch mit char_location, Fehler 5 Sprachen, ältere Fassung, direct, aus in der Console,
     Schalter aus / OpenAI = keine Web-Werkzeuge, per Sprache dieselben Werkzeuge und keine Links im vorgelesenen Text.
  B) über HTTP + --browser (390 px + PC): Rechte, Sperrliste prüfen, Seite: Quellen-Liste, «🌐 Gesucht», Schalter, Einstellungen.

  python3 werkzeuge/claude_internet_test.py [--datei X.py] [--browser] [--bilder ORDNER]
"""
import argparse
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

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import ki_test as K  # noqa: E402

FEHLER = K.FEHLER
ok = K.ok
KEY = "sk-test-GEHEIM-1234567890abcdef"
APPKEY = "me_ccwtest_0123456789abcdef"
R1 = {"type": "web_search_result", "url": "https://wetter.example.ch/zermatt", "title": "Wetter Zermatt", "encrypted_content": "ENC-A1", "page_age": "3. Dez. 2026"}
R2 = {"type": "web_search_result", "url": "https://news.example.org/x", "title": "Bergnews", "encrypted_content": "ENC-B2"}
R3 = {"type": "web_search_result", "url": "javascript:alert(1)", "title": "böse", "encrypted_content": "ENC-C3"}
CIT = {"type": "web_search_result_location", "url": R1["url"], "title": R1["title"], "encrypted_index": "IDX-1", "cited_text": "Morgen sonnig, 5 Grad."}
SCRIPT = {
    "SUCHE": [[("search", "wetter zermatt", [R1, R2, R3]), ("text", "Laut Bericht wird es "), ("cite", "morgen sonnig.", [CIT])]],
    "DANACH": [[("search", "wetter zermatt", [R1, R2]), ("cite", "Sonnig.", [CIT]), ("tool", "backpack_list", {"path": ""})], [("text", "Fertig.")]],
    "HOLE": [[("fetch", "https://wetter.example.ch/zermatt"), ("cite", "Die Seite sagt sonnig.", [{"type": "char_location", "document_index": 0, "document_title": "Wetter",
                                                                                                    "start_char_index": 0, "end_char_index": 5, "cited_text": "sonnig"}])]],
    "LIMIT": [[("searcherr", "zu viel", "max_uses_exceeded"), ("text", "Ging nicht mehr.")]],
    "NICHTS": [[("search", "berge", [R1, R2]), ("text", "Ohne Zitat.")]],
}


class Cloud:
    def __init__(self):
        self.reqs, self.errors, self.sent = [], [], {}
        self.refuse, self.need_direct, self.disabled = set(), False, False
        me = self

        class H(http.server.BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *x):
                pass

            def send_json(self, code, obj):
                b = json.dumps(obj).encode()
                self.send_response(code); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

            def do_GET(self):
                self.send_json(404, {"error": {"type": "not_found_error"}})

            def do_DELETE(self):
                self.send_json(200, {})

            def bad(self, body):
                tl = body.get("tools") or []
                for n, t in enumerate(tl):
                    if t.get("type") in me.refuse:
                        return "tools.%d: Input tag '%s' found using 'type' does not match any of the expected tags" % (n, t["type"])
                    if me.disabled and str(t.get("type", "")).startswith("web_search"):
                        return "Web search is not enabled for this organization."
                    if me.need_direct and str(t.get("type", "")).startswith(("web_search_2026", "web_fetch_2026")) and t.get("allowed_callers") != ["direct"]:
                        return "tools.%d: this model does not support programmatic tool calling; set allowed_callers to [\"direct\"]" % n
                for n, m in enumerate(body.get("messages") or []):
                    if m.get("role") != "assistant" or not isinstance(m.get("content"), list):
                        continue
                    for k, b in enumerate(m["content"]):
                        if b.get("type") == "thinking" and not b.get("signature"):
                            return "messages.%d.content.%d.thinking: each thinking block must contain thinking" % (n, k)
                        res_ = str(b.get("type", "")).endswith("_tool_result") and b.get("type") != "tool_result"
                        key = (str(b.get("tool_use_id")) + "_r") if res_ else (b.get("id") or (b.get("type") == "text" and b.get("text")))
                        if key in me.sent and me.sent[key] != b:
                            return "messages.%d.content.%d: blocks must be passed back unchanged (encrypted_content / encrypted_index)" % (n, k)
                return ""

            def do_POST(self):
                raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
                body = json.loads(raw or b"{}")
                me.reqs.append({"body": body, "h": {k.lower(): v for k, v in self.headers.items()}})
                err = self.bad(body)
                if err:
                    me.errors.append(err)
                    return self.send_json(400, {"type": "error", "error": {"type": "invalid_request_error", "message": err}})
                msgs = body.get("messages") or []
                qi = max([k for k, m in enumerate(msgs) if m.get("role") == "user" and (isinstance(m.get("content"), str) or not any(
                    isinstance(b, dict) and b.get("type") == "tool_result" for b in m.get("content") or []))] or [0])
                q = msgs[qi].get("content") if msgs else ""
                q = q if isinstance(q, str) else json.dumps(q)
                plan = next((v for k, v in SCRIPT.items() if k in q), [[("text", "Hallo.")]])
                rnd = sum(1 for m in msgs[qi + 1:] if m.get("role") == "assistant")
                items = plan[min(rnd, len(plan) - 1)]
                self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.send_header("Transfer-Encoding", "chunked"); self.end_headers()

                def ev(d):
                    s = "event: %s\ndata: %s\n\n" % (d["type"], json.dumps(d)); b = s.encode(); self.wfile.write(b"%x\r\n%s\r\n" % (len(b), b)); self.wfile.flush()
                ev({"type": "message_start", "message": {"id": "m"}})
                sig = "sig-" + os.urandom(5).hex()
                ev({"type": "content_block_start", "index": 0, "content_block": {"type": "thinking", "thinking": "", "signature": ""}})
                ev({"type": "content_block_delta", "index": 0, "delta": {"type": "thinking_delta", "thinking": ""}})
                ev({"type": "content_block_delta", "index": 0, "delta": {"type": "signature_delta", "signature": sig}})
                ev({"type": "content_block_stop", "index": 0})
                i, stop = 1, "end_turn"
                for it in items:
                    if it[0] in ("search", "searcherr", "fetch"):
                        sid = "srvtoolu_%s" % os.urandom(4).hex()
                        name = "web_fetch" if it[0] == "fetch" else "web_search"
                        inp = {"url": it[1]} if it[0] == "fetch" else {"query": it[1]}
                        ev({"type": "content_block_start", "index": i, "content_block": {"type": "server_tool_use", "id": sid, "name": name}})
                        ev({"type": "content_block_delta", "index": i, "delta": {"type": "input_json_delta", "partial_json": json.dumps(inp)}})
                        ev({"type": "content_block_stop", "index": i}); i += 1
                        me.sent[sid] = {"type": "server_tool_use", "id": sid, "name": name, "input": inp}
                        if it[0] == "search":
                            res = {"type": "web_search_tool_result", "tool_use_id": sid, "content": it[2]}
                        elif it[0] == "searcherr":
                            res = {"type": "web_search_tool_result", "tool_use_id": sid, "content": {"type": "web_search_tool_result_error", "error_code": it[2]}}
                        else:
                            res = {"type": "web_fetch_tool_result", "tool_use_id": sid, "content": {"type": "web_fetch_result", "url": it[1], "content": {
                                "type": "document", "source": {"type": "text", "media_type": "text/plain", "data": "sonnig <script>x</script>"}, "title": "Wetter Zermatt",
                                "citations": {"enabled": True}}, "retrieved_at": "2026-12-03T10:00:00Z"}}
                        ev({"type": "content_block_start", "index": i, "content_block": res}); ev({"type": "content_block_stop", "index": i}); i += 1
                        me.sent[sid + "_r"] = res
                    elif it[0] in ("text", "cite"):
                        ev({"type": "content_block_start", "index": i, "content_block": {"type": "text", "text": ""}})
                        for c in (it[2] if it[0] == "cite" else []):
                            ev({"type": "content_block_delta", "index": i, "delta": {"type": "citations_delta", "citation": c}})
                        ev({"type": "content_block_delta", "index": i, "delta": {"type": "text_delta", "text": it[1]}})
                        ev({"type": "content_block_stop", "index": i}); i += 1
                        blk = {"type": "text", "text": it[1]}
                        if it[0] == "cite":
                            blk["citations"] = it[2]
                        me.sent[it[1]] = blk
                    elif it[0] == "tool":
                        ev({"type": "content_block_start", "index": i, "content_block": {"type": "tool_use", "id": "toolu_%d" % i, "name": it[1], "input": {}}})
                        ev({"type": "content_block_delta", "index": i, "delta": {"type": "input_json_delta", "partial_json": json.dumps(it[2])}})
                        ev({"type": "content_block_stop", "index": i}); i += 1
                        stop = "tool_use"
                ev({"type": "message_delta", "delta": {"stop_reason": stop}})
                ev({"type": "message_stop"})
                self.wfile.write(b"0\r\n\r\n"); self.wfile.flush()
        self.httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.httpd.daemon_threads = True
        self.url = "http://127.0.0.1:%d/v1" % self.httpd.server_address[1]
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()


TEIL_A = r'''
import json, os, sys, time
sys.path.insert(0, os.environ["KI_HIER"])
import ki_test as K
import claude_internet_test as T
src = open(sys.argv[1], encoding="utf-8").read()
i = src.rfind('\nif __name__ == "__main__":')
ns = {"__name__": "mw_ccw_a", "__file__": os.path.abspath(sys.argv[1])}
exec(compile(src[:i], sys.argv[1], "exec"), ns)
ok = K.ok
C = ns["CFG"]
cl = T.Cloud()
C.update(lang="de", blinki_cloud_url=cl.url, blinki_cloud_key=T.KEY, blinki_cloud_model="claude-sonnet-5-5", blinki_cloud_fmt="anthropic", tausch_on=True)
ns["CC"]["dir"] = os.path.join(os.environ["KI_TMP"], "cc")
ns["tausch_rate"] = lambda *a, **k: True
def ask(q, cid="", voice=False):
    j, e = ns["cc_ask"](cid, q, None, "", "de", voice)
    if j is None:
        return None, e
    t = time.time()
    while time.time() - t < 60 and not j.get("fin"):
        time.sleep(0.05)
    return j, e
def webtools(b):
    return {t["name"]: t for t in b.get("tools") or [] if t.get("name") in ("web_search", "web_fetch")}
ok(C["claude_web_on"] is True and C["claude_web_max"] == 5 and C["claude_web_block"] == "" and "claude_web_block" in ns["USER_SETTINGS_DENY"], "ab Werk: an, 5 Suchen, keine Sperrliste, nur Administrator")
# ---- a search with a citation
n0 = len(cl.reqs)
j, e = ask("SUCHE das Wetter")
b0 = cl.reqs[n0]["body"]; w = webtools(b0)
ok(w.get("web_search", {}).get("type") == "web_search_20260318" and w["web_search"].get("max_uses") == 5 and w.get("web_fetch", {}).get("type") == "web_fetch_20260318"
   and w["web_fetch"].get("citations") == {"enabled": True} and "anthropic-beta" not in cl.reqs[n0]["h"], "Werkzeuge: neueste Fassung, max_uses 5, Zitate beim Abrufen, kein Beta-Kopf")
ok("blocked_domains" not in w["web_search"] and "allowed_domains" not in w["web_search"], "ohne Sperrliste keine Domain-Liste")
ok("search the web" in b0.get("system", ""), "Systemanweisung nennt die Websuche")
src = [a for a in j["acts"] if a["k"] == "src"]
web = [a for a in j["acts"] if a["k"] == "web"]
ok(j["state"] == "done" and j["text"] == "Laut Bericht wird es morgen sonnig." and not j["err"], "Antwort fertig: %s" % (j.get("err") or j.get("text")))
ok(len(src) == 1 and src[0]["url"] == T.R1["url"] and src[0]["cited"] and src[0]["title"] == "Wetter Zermatt", "Quelle: die zitierte Seite (%s)" % src)
ok(len(web) == 1 and web[0]["op"] == "search" and web[0]["q"] == "wetter zermatt" and web[0]["n"] == 3 and not web[0]["err"], "Suche im Chat: Begriff und Treffer")
ok(not any(a["k"] == "code" for a in j["acts"]), "Websuche ist kein «Code»")
c = ns["cc_load"](j["cid"])
ok(any(a.get("k") == "src" for a in c["msgs"][-1]["acts"]) and "http" not in c["msgs"][-1]["text"], "Quellen gespeichert, nicht im Text (beim Vorlesen nie dabei)")
# ---- nothing cited: the first results (never javascript:)
j, e = ask("NICHTS zitiert")
src = [a for a in j["acts"] if a["k"] == "src"]
ok([a["url"] for a in src] == [T.R1["url"], T.R2["url"]] and not any(a["cited"] for a in src), "ohne Zitat: die ersten Treffer als Quellen, nur http(s)")
# ---- search, then a tool of MoveEye: everything back unchanged
n0 = len(cl.reqs)
j, e = ask("DANACH im Ordner schauen")
rq = cl.reqs[n0:]
blk = rq[-1]["body"]["messages"][-2]["content"]
ty = [b["type"] for b in blk]
ok(j["state"] == "done" and len(rq) == 2 and ty == ["thinking", "server_tool_use", "web_search_tool_result", "text", "tool_use"], "Verlauf: %s" % ty)
ok(blk[2]["content"][0]["encrypted_content"] == "ENC-A1" and blk[3]["citations"][0]["encrypted_index"] == "IDX-1" and blk[1]["input"] == {"query": "wetter zermatt"},
   "encrypted_content, encrypted_index und Suchbegriff unverändert zurück")
ok(not cl.errors, "kein 400: %s" % cl.errors[:2])
# ---- web_fetch with char_location
j, e = ask("HOLE die Seite")
src = [a for a in j["acts"] if a["k"] == "src"]; web = [a for a in j["acts"] if a["k"] == "web"]
ok(web and web[0]["op"] == "fetch" and web[0]["url"] == "https://wetter.example.ch/zermatt" and src and src[0]["url"] == "https://wetter.example.ch/zermatt" and src[0]["cited"],
   "Seite abgerufen, Zitat zeigt auf die Seite")
# ---- an error in the result: in 5 languages
j, e = ask("LIMIT erreicht")
web = [a for a in j["acts"] if a["k"] == "web"]
ok(web and web[0]["err"] == "max_uses_exceeded" and j["state"] == "done", "Fehler im Ergebnis: max_uses_exceeded, die Antwort geht weiter")
k = ns["CCW_ERR"]["max_uses_exceeded"]
ok(all(ns["TRX"][L].get(k) for L in ("fr", "it", "rm")) and ns["DE"].get(k) and all(ns["DE"].get(v) for v in ns["CCW_ERR"].values()), "Fehlertexte in 5 Sprachen")
# ---- the service refuses the newest version / wants «direct» / web search off in the console
cl.refuse = {"web_search_20260318", "web_fetch_20260318"}; n0 = len(cl.reqs)
j, e = ask("SUCHE nochmals")
w = webtools(cl.reqs[-1]["body"])
ok(j["state"] == "done" and w["web_search"]["type"] == "web_search_20260209" and w["web_fetch"]["type"] == "web_fetch_20260309", "abgelehnte Fassung: die nächste (%s, %s)" % (w["web_search"]["type"], w["web_fetch"]["type"]))
ok(any(t.get("type") == "code_execution_20260521" for t in cl.reqs[-1]["body"]["tools"]), "Code-Ausführung bleibt dabei unverändert")
cl.refuse = set(); cl.need_direct = True
j, e = ask("SUCHE direkt")
w = webtools(cl.reqs[-1]["body"])
ok(j["state"] == "done" and w["web_search"].get("allowed_callers") == ["direct"], "Modell ohne dynamisches Filtern: allowed_callers direct")
cl.need_direct = False; cl.disabled = True
j, e = ask("SUCHE ohne Console")
ok(j["state"] == "done" and "web_search" not in webtools(cl.reqs[-1]["body"]) and any(a["k"] == "note" and "Console" in a["msg"] for a in j["acts"]),
   "Websuche in der Console aus: ohne, mit Hinweis")
cl.disabled = False
# ---- settings: max_uses, blocked domains
C["claude_web_max"] = 3; C["claude_web_block"] = ns["ccw_domains"]("https://www.Boese.example, spam.example/x")
n0 = len(cl.reqs); ask("Hallo")
w = webtools(cl.reqs[n0]["body"])
ok(w["web_search"]["max_uses"] == 3 and w["web_search"]["blocked_domains"] == ["www.boese.example", "spam.example/x"] and w["web_fetch"]["blocked_domains"] == w["web_search"]["blocked_domains"],
   "max_uses und Sperrliste gehen mit")
ok(ns["ccw_domains"]("a b") is None and ns["ccw_domains"]("javascript:x") is None, "falsche Sperrliste abgelehnt")
C["claude_web_max"] = 5; C["claude_web_block"] = ""
# ---- off / OpenAI / other tools off / voice
C["claude_web_on"] = False; n0 = len(cl.reqs); ask("Hallo ohne Web")
ok(not webtools(cl.reqs[n0]["body"]) and "search the web" not in cl.reqs[n0]["body"].get("system", ""), "Schalter aus: keine Web-Werkzeuge")
C["claude_web_on"] = True; C.update(claude_files_on=False, claude_code_on=False, claude_info_on=False, claude_cam_on=False, claude_rec_on=False, claude_remind_on=False, claude_radio_on=False, claude_ctl_on=False, claude_log_on=False, claude_alm_on=False, claude_map_on=False, claude_diag_on=False, claude_pack_on=False, claude_show_on=False, claude_form_on=False, claude_term_on=False, claude_knowledge_on=False); n0 = len(cl.reqs); ask("Hallo nur Web")
ok(sorted(webtools(cl.reqs[n0]["body"])) == ["web_fetch", "web_search"] and len(cl.reqs[n0]["body"]["tools"]) == 2, "nur Web an: genau die zwei Werkzeuge")
C.update(claude_files_on=True, claude_code_on=True, claude_info_on=True)
C["blinki_cloud_fmt"] = "openai"
ok(not any(t.get("function", {}).get("name", "").startswith("web") for t in ns["ccf_tool_defs"]("openai")) and not ns["ccw_on"](), "OpenAI-Format: keine Websuche")
C["blinki_cloud_fmt"] = "anthropic"
n0 = len(cl.reqs); j, e = ask("SUCHE per Sprache", "", True)
ok(webtools(cl.reqs[n0]["body"]) and "read aloud" in cl.reqs[n0]["body"]["system"], "per Sprache: dieselben Web-Werkzeuge")
say = ns["ccv_clean"]("Siehe [Wetter](https://wetter.example.ch/zermatt) und https://news.example.org/x", "de")
ok("http" not in say and "example" not in say, "Vorlesen: Links werden nicht vorgelesen (%s)" % say)
ok(T.KEY not in json.dumps([r["body"] for r in cl.reqs]), "der Schlüssel nie im Inhalt")
print("RESULT " + json.dumps(K.FEHLER))
'''


def teil_a(datei, tmp):
    print("A) im eigenen Prozess: Web-Werkzeuge, Quellen, Verlauf, Fehler, Fassungen, Schalter, Sprache", flush=True)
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
    cl = Cloud()
    cfg = {"blinki_cloud_fmt": "anthropic", "blinki_cloud_url": cl.url, "blinki_cloud_model": "claude-sonnet-5-5", "blinki_cloud_key": KEY,
           "app_keys": [{"id": "abc123", "name": "test", "h": hashlib.sha256(("mw-appkey|" + APPKEY).encode()).hexdigest(), "scope": ""}]}
    p, base, op = K.start_mw(datei, tmp, "bcfg", cfg, model=False)
    try:
        api = lambda path, d=None, u="admin", pw=K.PW: K.http_api(op, base, path, d, u, pw)
        c, r = api("/api/claude/tools", {"action": "set", "key": "claude_web_on", "value": False}, "gast", "gast-pw-123")
        ok(c == 403, "Gast: Internet-Schalter gesperrt (%d)" % c)
        c, r = api("/api/claude/tools", {"action": "set", "key": "claude_web_block", "value": "javascript:alert(1)"})
        c2, r2 = api("/api/claude/tools", {"action": "set", "key": "claude_web_block", "value": "https://Spam.example, b.example/x"})
        c3, r3 = api("/api/claude/tools", {"action": "set", "key": "claude_web_max", "value": 99})
        ok(c == 400 and "Domains" in (r.get("error") or "") and c2 == 200 and r2["tools"]["web_block"] == "spam.example, b.example/x" and c3 == 400,
           "Sperrliste geprüft (Fehler auf Deutsch), max_uses 1–20 (%s)" % (r.get("error")))
        api("/api/claude/tools", {"action": "set", "key": "claude_web_block", "value": ""})
        c, r = api("/api/claude/ask", {"q": "SUCHE das Wetter"})
        cid = r.get("cid"); wait_job(api, cid)
        c, r = api("/api/claude/ask", {"q": "LIMIT erreicht", "cid": cid}); wait_job(api, cid)
        c, r = api("/api/claude/ask", {"q": "NICHTS zitiert", "cid": cid}); conv = wait_job(api, cid)
        ok(conv and sum(1 for m in conv["msgs"] for a in m.get("acts") or [] if a.get("k") == "src") == 3, "über HTTP: Quellen im Gespräch")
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
                    pg.wait_for_function("() => document.querySelectorAll('.cc-src li').length >= 3", timeout=30000)
                    K.weg(pg)
                    v = pg.evaluate("""() => ({src: [...document.querySelectorAll('.cc-src a')].map(a => [a.getAttribute('href'), a.target, a.rel, a.textContent]),
                        web: [...document.querySelectorAll('.cc-xf')].map(x => x.textContent), chk: document.getElementById('cc-web').checked,
                        lbl: document.getElementById('cc-web-l').textContent, js: document.querySelectorAll('.cc-src a[href^="javascript"]').length})""")
                    ok(v["src"][0][0] == "https://wetter.example.ch/zermatt" and all(x[1] == "_blank" and "noopener" in x[2] for x in v["src"]) and v["js"] == 0,
                       "%s: Quellen als Links (neuer Reiter, noopener), nie javascript:" % name)
                    ok(any("Gesucht: «wetter zermatt» · 3 Treffer" in x for x in v["web"]) and any("Grenze der Websuchen" in x for x in v["web"]),
                       "%s: «🌐 Gesucht» und Fehler auf Deutsch" % name)
                    ok(v["chk"] and "Im Internet suchen" in v["lbl"], "%s: Schalter «🌐 Im Internet suchen» an" % name)
                    pg.locator(".cc-src").first.scroll_into_view_if_needed()
                    pg.screenshot(path=os.path.join(bilder, "internet_quellen_%s.png" % name))
                    pg.evaluate("() => window.scrollTo(0, 0)")
                    pg.locator("#cc-tl > summary").click(); pg.wait_for_timeout(300)
                    ok(pg.locator("#cc-tl .tg:not([data-ccs])").count() == 5 and pg.locator("#cc-wmax").count() == 1 and pg.locator("#cc-wblock").count() == 1
                       and pg.locator("#cc-tl a[target=_blank]").count() == 2, "%s: «⚙️ Werkzeuge»: Internet, Suchen pro Frage, Sperrliste, Kosten-Link" % name)
                    pg.fill("#cc-wblock", "a b"); pg.locator("#cc-wblock").dispatch_event("change"); pg.wait_for_timeout(600)
                    ok("Domains" in pg.evaluate("() => document.getElementById('cc-hint').textContent"), "%s: falsche Sperrliste: Hinweis" % name)
                    pg.locator("#cc-tl").scroll_into_view_if_needed()
                    pg.screenshot(path=os.path.join(bilder, "internet_einstellungen_%s.png" % name))
                    w = pg.evaluate("() => document.documentElement.scrollWidth")
                    ok(w <= vp["width"], "%s: keine waagrechte Bildlaufleiste (%d)" % (name, w))
                    ok(not errs, "%s: keine JS-Fehler %s" % (name, errs[:2]))
                    ctx.close()
                api("/api/ki/set", {"key": "blinki_cloud_fmt", "value": "openai"})
                ctx = br.new_context(viewport={"width": 390, "height": 844}, http_credentials={"username": "admin", "password": K.PW}, locale="de-CH")
                pg = ctx.new_page()
                pg.goto(base + "/claude", wait_until="domcontentloaded")
                pg.wait_for_function("() => !document.getElementById('cc-wx').hidden", timeout=20000)
                ok(pg.evaluate("() => document.getElementById('cc-web').disabled") is True, "OpenAI-Format: «Im Internet suchen» ausgegraut")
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
    ap.add_argument("--bilder", default=os.path.join(tempfile.gettempdir(), "claude_internet_bilder"))
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                               key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1])
    print("Claude: Internet · " + os.path.basename(datei), flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_ccw_")
    try:
        if "a" in a.nur:
            teil_a(datei, tmp)
        if "b" in a.nur:
            teil_b(datei, tmp, a.browser, a.bilder)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("Claude: Internet: " + ("OK" if not FEHLER else "%d FEHLER" % len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
