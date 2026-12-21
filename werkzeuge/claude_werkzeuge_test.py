#!/usr/bin/env python3
"""Test «Chatten mit Claude»: Rucksack-Ordner «🤖 Claude» und Code-Ausführung (Teil 639zzzzk_claude_werkzeuge) – ohne echten Dienst.

Eine Ersatz-Cloud spricht «Anthropic Messages» mit Stream (tool_use, server_tool_use, bash_code_execution_tool_result, pause_turn,
container) und «OpenAI-kompatibel» (tool_calls), dazu die Files API (Upload, Metadaten, Inhalt, Löschen). Jede Anfrage wird gemerkt.

  A) im eigenen Prozess: Ordner ab Werk; auflisten, lesen (Text, Bild als Bild), NEUE Datei schreiben (Protokoll, Link); bestehende
     Datei: nur nach «So sei es» in der nächsten Nachricht überschrieben («ja» genügt nicht, die Cloud kann nicht bestätigen);
     Ausbruchsversuche («../», absolut, Symlink, anderer Ordner) abgelehnt; Grösse pro Datei / Ordner; kein Löschen; Code-Ausführung
     (Werkzeug-Version, kein Beta-Kopf, Container weiter, pause_turn weiter, Datei aus der Sandbox → neue Datei, Upload in die
     Sandbox → container_upload → danach gelöscht; ältere Version, wenn die neue abgelehnt wird); OpenAI-Format ohne Code; Sprache.
  B) über HTTP + --browser: Rechte (Gast / App-Schlüssel), /claude 390 px + PC: Code aufklappbar, Datei-Link, «⚙️ Werkzeuge».

  python3 werkzeuge/claude_werkzeuge_test.py [--datei X.py] [--browser] [--bilder ORDNER]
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
import urllib.parse
import threading
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import ki_test as K  # noqa: E402

FEHLER = K.FEHLER
ok = K.ok
KEY = "sk-test-GEHEIM-1234567890abcdef"
APPKEY = "me_ccftest_0123456789abcdef"
import cv2 as _cv2  # noqa: E402
import numpy as _np  # noqa: E402
PNG = _cv2.imencode(".png", _np.full((60, 80, 3), (40, 120, 220), _np.uint8))[1].tobytes()
SCRIPT = {   # keyword in the first user message -> rounds; a round = [("text", s) | ("tool", name, input) | ("srv", name, input, result) | ("stop", reason)]
    "LISTE": [[("text", "Ich schaue nach."), ("tool", "backpack_list", {"path": ""})], [("text", "Fertig mit der Liste.")]],
    "SCHREIB": [[("tool", "backpack_write", {"path": "notizen/einkauf.md", "content": "# Einkauf\n- Brot\n"})], [("text", "Angelegt.")]],
    "NOCHMAL": [[("tool", "backpack_write", {"path": "notizen/einkauf.md", "content": "anders"})], [("text", "Gibt es schon.")]],
    "ERSETZE": [[("tool", "backpack_write", {"path": "notizen/einkauf.md", "content": "# Neu\n", "overwrite": True})], [("text", "Sag bitte die Formel.")]],
    "LIES": [[("tool", "backpack_read", {"path": "notizen/einkauf.md"})], [("text", "Gelesen.")]],
    "BILD": [[("tool", "backpack_read", {"path": "bild.png"})], [("text", "Ein Bild.")]],
    "AUSBRUCH": [[("tool", "backpack_read", {"path": "../f/x.json"}), ("tool", "backpack_read", {"path": "/etc/passwd"}),
                  ("tool", "backpack_write", {"path": "../../boese.md", "content": "x"}), ("tool", "backpack_read", {"path": "Familie/geheim.txt"}),
                  ("tool", "backpack_read", {"path": "link.txt"}), ("tool", "backpack_delete", {"path": "../Familie/geheim.txt"}),
                  ("tool", "backpack_list", {"path": "../"})], [("text", "Nichts ging.")]],
    "GROSS": [[("tool", "backpack_write", {"path": "gross.txt", "content": "x" * (2 * 1024 * 1024)})], [("text", "Zu gross.")]],
    "CODE": [[("text", "Ich rechne."), ("srv", "bash_code_execution", {"command": "python3 plot.py"},
                                       {"type": "bash_code_execution_result", "stdout": "fertig <b>ok</b>", "stderr": "", "return_code": 0,
                                        "content": [{"type": "bash_code_execution_output", "file_id": "file_out123"}]}), ("stop", "pause_turn")],
             [("srv", "bash_code_execution", {"command": "ls nix"},
               {"type": "bash_code_execution_result", "stdout": "", "stderr": "ls: nix: No such file", "return_code": 2, "content": []}),
              ("text", "Das Diagramm ist fertig.")]],
    "GESICHT": [[("text", "Ich rufe jetzt die Werkzeuge auf."), ("tool", "backpack_read", {"path": "gesicht.svg"})],
                [("srv", "bash_code_execution", {"command": "python3 mach.py"},
                  {"type": "bash_code_execution_result", "stdout": "ok", "stderr": "", "return_code": 0,
                   "content": [{"type": "bash_code_execution_output", "file_id": "file_out123"}]}), ("text", "Hier sind drei Ausdrücke.")]],
    "ANGEKUENDIGT": [[("text", "Ich liste den Ordner auf."), ("tool", "backpack_list", {"path": ""})],
                     [("srv", "bash_code_execution", {"command": "ls"}, {"type": "bash_code_execution_result", "stdout": "", "stderr": "", "return_code": 0,
                                                                        "content": []}), ("stop", "max_tokens")]],
    "VERSCHIEB": [[("tool", "backpack_move", {"path": "gesicht.svg", "to": "archiv/gesicht2.svg"}), ("tool", "backpack_delete", {"path": "b.txt"})],
                  [("text", "Sag bitte die Formel.")]],
    "PAPIERKORB": [[("tool", "backpack_delete", {"path": "🗑/b.txt"}), ("tool", "backpack_write", {"path": "🗑/x.md", "content": "x"}),
                    ("tool", "backpack_move", {"path": "a.txt", "to": "🗑/a.txt"}), ("tool", "backpack_delete", {"path": "notizen/"})], [("text", "Ging nicht.")]],
    "SVGNEU": [[("tool", "backpack_write", {"path": "bild.svg", "content": "<svg xmlns='http://www.w3.org/2000/svg'><script>alert(1)</script><circle r='5'/></svg>"})],
               [("text", "Angelegt.")]],
    "SANDBOX": [[("tool", "backpack_to_sandbox", {"path": "notizen/einkauf.md"})], [("text", "In der Sandbox.")]],
    # 4.40.x (Fehler beim Besitzer): .md lesen, in die Sandbox, Code (rc 0), noch ein Code-Schritt läuft -> pause_turn, die Fortsetzung bringt
    # sein Ergebnis + ein weiteres Werkzeug; danach die Antwort. Die Ersatz-Cloud prüft die Paare wie die echte API (400 «messages.N: …»).
    "PAARE": [[("tool", "backpack_read", {"path": "notizen/plan.md"})], [("tool", "backpack_to_sandbox", {"path": "notizen/plan.md"})],
              [("srv", "bash_code_execution", {"command": "wc -l plan.md"}, {"type": "bash_code_execution_result", "stdout": "3 plan.md", "stderr": "",
                                                                          "return_code": 0, "content": []}),
               ("srvopen", "bash_code_execution", {"command": "python3 zaehle.py"}), ("stop", "pause_turn")],
              [("srvres", {"type": "bash_code_execution_result", "stdout": "Woerter: 12", "stderr": "", "return_code": 0, "content": []}),
               ("tool", "backpack_list", {"path": ""})],
              [("text", "Fertig: plan.md hat 3 Zeilen und 12 Wörter.")]],
    # Claude 5.6 (21.12.2026): 400 «bound to a different conversation» zu einem thinking-Block -> alle weg, noch einmal, Antwort kommt
    "GEBUNDEN": [[("think",), ("tool", "backpack_read", {"path": "notizen/plan.md"})], [("text", "Gelesen trotz neuer Prüfung.")]],
}


def pair_error(msgs):
    """like the real API (12/2026): every server_tool_use needs its result in the SAME message (only the last, paused message may end open),
    every tool_use a tool_result in the next message -> the error text or """""
    for k, m in enumerate(msgs):
        c = m.get("content")
        if m.get("role") != "assistant" or not isinstance(c, list):
            continue
        res = {b.get("tool_use_id") for b in c if str(b.get("type", "")).endswith("_tool_result")}
        for b in c:
            if b.get("type") == "server_tool_use" and b.get("id") not in res and k != len(msgs) - 1:
                return ("messages.%d: `%s` tool use with id `%s` was found without a corresponding `%s_tool_result` block"
                        % (k, b.get("name"), b.get("id"), b.get("name")))
            if b.get("type") == "tool_use":
                nx = msgs[k + 1] if k + 1 < len(msgs) else {}
                if not any(x.get("tool_use_id") == b.get("id") for x in (nx.get("content") if isinstance(nx.get("content"), list) else [])):
                    return "messages.%d: `tool_use` ids were found without `tool_result` blocks immediately after: %s" % (k, b.get("id"))
    return ""


class Cloud:
    def __init__(self):
        self.reqs, self.files, self.deleted, self.uploads, self.pair_errors = [], {}, [], [], []
        self.refuse_new = False
        self.bound = 0
        me = self

        class H(http.server.BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *x):
                pass

            def send_json(self, code, obj):
                b = json.dumps(obj).encode()
                self.send_response(code); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

            def do_GET(self):
                me.reqs.append({"path": self.path, "method": "GET", "h": {k.lower(): v for k, v in self.headers.items()}, "body": {}})
                m = re.match(r"^/v1/files/([A-Za-z0-9_]+)(/content)?$", self.path)
                if m and m.group(1) == "file_out123":
                    if m.group(2):
                        self.send_response(200); self.send_header("Content-Length", str(len(PNG))); self.end_headers(); self.wfile.write(PNG); return
                    return self.send_json(200, {"id": "file_out123", "filename": "diagramm.png", "size_bytes": len(PNG), "downloadable": True})
                self.send_json(404, {"error": {"type": "not_found_error"}})

            def do_DELETE(self):
                me.reqs.append({"path": self.path, "method": "DELETE", "h": {k.lower(): v for k, v in self.headers.items()}, "body": {}})
                me.deleted.append(self.path.rsplit("/", 1)[-1])
                self.send_json(200, {"id": self.path.rsplit("/", 1)[-1], "type": "file_deleted"})

            def do_POST(self):
                raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
                h = {k.lower(): v for k, v in self.headers.items()}
                if self.path.endswith("/v1/files"):
                    me.reqs.append({"path": self.path, "method": "POST", "h": h, "body": {}})
                    me.uploads.append(raw)
                    return self.send_json(200, {"id": "file_up1", "type": "file", "filename": "x", "size_bytes": len(raw)})
                body = json.loads(raw or b"{}")
                me.reqs.append({"path": self.path, "method": "POST", "h": h, "body": body, "raw": raw})
                anth = self.path.endswith("/v1/messages")
                if anth and me.refuse_new and any(t.get("type") == "code_execution_20260521" for t in body.get("tools") or []):
                    return self.send_json(400, {"type": "error", "error": {"type": "invalid_request_error", "message": "tools.0: code_execution_20260521 is not supported for this model"}})
                msgs = body.get("messages") or []
                qi = max([k for k, m in enumerate(msgs) if m.get("role") == "user" and isinstance(m.get("content"), str)] or [0])
                q = msgs[qi].get("content") if msgs else ""
                plan = next((v for k, v in SCRIPT.items() if k in str(q)), [[("text", "Hallo.")]])
                rnd = sum(1 for m in msgs[qi + 1:] if m.get("role") == "assistant")
                for m in msgs[qi + 1:]:                        # the round from the ids (a pause_turn continuation shares one message)
                    for x in (m.get("content") if m.get("role") == "assistant" and isinstance(m.get("content"), list) else []):
                        mm = re.match(r"^(?:srv)?toolu_(\d+)_\d+$", str(x.get("id") or ""))
                        if mm:
                            rnd = max(rnd, int(mm.group(1)) + 1)
                pe = pair_error(msgs) if anth else ""
                if pe:
                    me.pair_errors.append(pe)
                    return self.send_json(400, {"type": "error", "error": {"type": "invalid_request_error", "message": pe}})
                if anth and "GEBUNDEN" in str(q) and any(x.get("type") == "thinking" for m in msgs if isinstance(m.get("content"), list) for x in m["content"]):
                    me.bound += 1
                    return self.send_json(400, {"type": "error", "error": {"type": "invalid_request_error",
                                                "message": "messages.1.content.0: this thinking block is bound to a different conversation"}})
                opened = [x for x in (msgs[-1].get("content") if msgs and msgs[-1].get("role") == "assistant" and isinstance(msgs[-1].get("content"), list) else [])
                          if x.get("type") == "server_tool_use"]
                items = plan[min(rnd, len(plan) - 1)]
                self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.send_header("Transfer-Encoding", "chunked"); self.end_headers()

                def chunk(s):
                    b = s.encode(); self.wfile.write(b"%x\r\n%s\r\n" % (len(b), b)); self.wfile.flush()

                def ev(d):
                    chunk(("event: %s\n" % d["type"] if anth else "") + "data: " + json.dumps(d) + "\n\n")
                stop = "end_turn"
                if anth:
                    ev({"type": "message_start", "message": {"id": "m", "container": {"id": "cont_1", "expires_at": "x"} if "CODE" in str(q) else None}})
                    i = 0
                    for it in items:
                        if it[0] == "text":
                            ev({"type": "content_block_start", "index": i, "content_block": {"type": "text", "text": ""}})
                            for k in range(0, len(it[1]), 6):
                                ev({"type": "content_block_delta", "index": i, "delta": {"type": "text_delta", "text": it[1][k:k + 6]}})
                            ev({"type": "content_block_stop", "index": i}); i += 1
                        elif it[0] == "think":
                            ev({"type": "content_block_start", "index": i, "content_block": {"type": "thinking", "thinking": "", "signature": ""}})
                            ev({"type": "content_block_delta", "index": i, "delta": {"type": "signature_delta", "signature": "sig56"}})
                            ev({"type": "content_block_stop", "index": i}); i += 1
                        elif it[0] in ("tool", "srv"):
                            tid = ("toolu_%d_%d" if it[0] == "tool" else "srvtoolu_%d_%d") % (rnd, i)
                            ev({"type": "content_block_start", "index": i, "content_block": {"type": "tool_use" if it[0] == "tool" else "server_tool_use", "id": tid, "name": it[1], "input": {}}})
                            js = json.dumps(it[2])
                            for k in range(0, len(js), 50000):
                                ev({"type": "content_block_delta", "index": i, "delta": {"type": "input_json_delta", "partial_json": js[k:k + 50000]}})
                            ev({"type": "content_block_stop", "index": i}); i += 1
                            if it[0] == "srv":
                                ev({"type": "content_block_start", "index": i, "content_block": {"type": "bash_code_execution_tool_result", "tool_use_id": tid, "content": it[3]}})
                                ev({"type": "content_block_stop", "index": i}); i += 1
                            else:
                                stop = "tool_use"
                        elif it[0] == "srvopen":                 # a code step still running: no result in this message
                            tid = "srvtoolu_%d_%d" % (rnd, i)
                            ev({"type": "content_block_start", "index": i, "content_block": {"type": "server_tool_use", "id": tid, "name": it[1], "input": {}}})
                            ev({"type": "content_block_delta", "index": i, "delta": {"type": "input_json_delta", "partial_json": json.dumps(it[2])}})
                            ev({"type": "content_block_stop", "index": i}); i += 1
                        elif it[0] == "srvres":                  # its result, at the start of the continuation
                            ev({"type": "content_block_start", "index": i, "content_block": {"type": "bash_code_execution_tool_result",
                                                                                             "tool_use_id": opened[-1]["id"] if opened else "srvtoolu_x", "content": it[1]}})
                            ev({"type": "content_block_stop", "index": i}); i += 1
                        elif it[0] == "stop":
                            stop = it[1]
                    ev({"type": "message_delta", "delta": {"stop_reason": stop}})
                    ev({"type": "message_stop"})
                else:
                    calls = [it for it in items if it[0] == "tool"]
                    for it in items:
                        if it[0] == "text":
                            ev({"choices": [{"delta": {"content": it[1]}}]})
                    for n, it in enumerate(calls):
                        ev({"choices": [{"delta": {"tool_calls": [{"index": n, "id": "call_%d" % n, "function": {"name": it[1], "arguments": ""}}]}}]})
                        ev({"choices": [{"delta": {"tool_calls": [{"index": n, "function": {"arguments": json.dumps(it[2])}}]}}]})
                    ev({"choices": [{"delta": {}, "finish_reason": "tool_calls" if calls else "stop"}]})
                    chunk("data: [DONE]\n\n")
                self.wfile.write(b"0\r\n\r\n"); self.wfile.flush()
        self.httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.httpd.daemon_threads = True
        self.url = "http://127.0.0.1:%d/v1" % self.httpd.server_address[1]
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()


TEIL_A = r'''
import glob, json, os, sys, time
sys.path.insert(0, os.environ["KI_HIER"])
import ki_test as K
import claude_werkzeuge_test as T
src = open(sys.argv[1], encoding="utf-8").read()
i = src.rfind('\nif __name__ == "__main__":')
ns = {"__name__": "mw_ccf_a", "__file__": os.path.abspath(sys.argv[1])}
exec(compile(src[:i], sys.argv[1], "exec"), ns)
ok = K.ok
C, TZ = ns["CFG"], ns["TZ"]
cl = T.Cloud()
C.update(lang="de", blinki_cloud_url=cl.url, blinki_cloud_key=T.KEY, blinki_cloud_model="claude-test-1", blinki_cloud_fmt="anthropic", tausch_on=True, claude_cam_on=False, claude_rec_on=False, claude_remind_on=False, claude_radio_on=False, claude_ctl_on=False, claude_log_on=False, claude_alm_on=False, claude_map_on=False, claude_diag_on=False, claude_pack_on=False, claude_show_on=False, claude_form_on=False, claude_term_on=False)
ns["CC"]["dir"] = os.path.join(os.environ["KI_TMP"], "cc")
logs = []
_lg = ns["log_event"]
def lg(kind, text):
    logs.append(str(text)); return _lg(kind, text)
ns["log_event"] = lg
ns["tausch_rate"] = lambda *a, **k: True
def wait(f, s):
    t = time.time()
    while time.time() - t < s:
        if f(): return True
        time.sleep(0.05)
    return False
def ask(q, cid="", voice=False):
    j, e = ns["cc_ask"](cid, q, None, "", "de", voice)
    if j is None:
        return None, e
    wait(lambda: j.get("fin"), 30)
    return j, e
def files():
    return {(m["folder"], m["name"]): m for m in TZ["files"].values()}
def content(m):
    return open(os.path.join(TZ["root"], "f", m["id"] + ".bin"), "rb").read()
admin = {"key": "admin", "name": "Admin", "admin": True, "perms": set(ns["TZ_PERMS"]), "is_admin": True}
lst = ns["tausch_list"](admin, "all", "", "de")
ok(any(f["name"] == "🤖 Claude" for f in lst["folders"]), "Ordner «🤖 Claude» im Rucksack ab Werk: %s" % [f["name"] for f in lst["folders"]])
ok(C["claude_files_mb"] == 500 and C["claude_file_mb"] == 10 and C["claude_code_on"] is True and "claude_files_mb" in ns["USER_SETTINGS_DENY"], "Grenzen ab Werk 500 MB / 10 MB, Code ab Werk an, nur Administrator")
# another folder of the backpack with a secret
ok(ns["tausch_mkdir"](admin, "Familie", "de")[0] and ns["tausch_create"](admin, {"name": "geheim.txt", "text": "GEHEIM-FAMILIE", "folder": "Familie"}, "text", "de")[0], "anderer Ordner mit Datei")
# ---- write a new file
n0 = len(cl.reqs)
j, e = ask("SCHREIB bitte eine Einkaufsliste")
b0 = cl.reqs[n0]["body"]
tn = [t.get("name") for t in b0.get("tools") or []]
ok("backpack_write" in tn and "backpack_read" in tn and "backpack_list" in tn and "backpack_delete" in tn and not any("empty" in str(x) for x in tn), "Werkzeuge nur für den Ordner, Löschen nur in den Papierkorb: %s" % tn)
cx = [t for t in b0.get("tools") or [] if str(t.get("type", "")).startswith("code_execution")]
ok(cx and cx[0]["type"] == "code_execution_20260521" and cx[0]["name"] == "code_execution" and "anthropic-beta" not in cl.reqs[n0]["h"], "Code-Ausführung: neueste Version, ohne Beta-Kopf")
ok("«🤖 Claude»" in b0.get("system", "") and "temperature" not in b0, "Systemanweisung nennt nur den Ordner")
m = files().get(("🤖 Claude › notizen", "einkauf.md"))
ok(j and j["state"] == "done" and m is not None and content(m) == b"# Einkauf\n- Brot\n", "neue Datei «notizen/einkauf.md» angelegt (Unterordner)")
ok(any(a.get("op") == "write" and a.get("ok") and a.get("link") == "/tausch/dl/" + m["id"] for a in j["acts"]) if m else False, "Link im Chat")
ok(any("Claude created «🤖 Claude/notizen/einkauf.md»" in x for x in logs), "Protokolleintrag")
r2 = cl.reqs[-1]["body"]["messages"]
ok(r2[-1]["role"] == "user" and r2[-1]["content"][0]["type"] == "tool_result" and "Created" in r2[-1]["content"][0]["content"], "Ergebnis geht an Claude zurück (tool_result)")
cid = j["cid"]
# ---- the same name again without overwrite: nothing changes
j, e = ask("NOCHMAL dasselbe", cid)
ok(content(files()[("🤖 Claude › notizen", "einkauf.md")]) == b"# Einkauf\n- Brot\n", "bestehende Datei: ohne Auftrag nichts überschrieben")
# ---- overwrite: only after «So sei es» as the NEXT message
cid2 = ask("ERSETZE die Liste")[0]["cid"]
ok(content(files()[("🤖 Claude › notizen", "einkauf.md")]) == b"# Einkauf\n- Brot\n" and cid2 in ns["CCF"]["pending"], "Überschreiben: zuerst nur gemerkt, nichts geändert")
n1 = len(cl.reqs)
j, e = ask("ja", cid2)
ok(content(files()[("🤖 Claude › notizen", "einkauf.md")]) == b"# Einkauf\n- Brot\n" and cid2 not in ns["CCF"]["pending"], "«ja» genügt nicht: nicht überschrieben, Rückfrage verfällt")
ask("ERSETZE die Liste", cid2)
n1 = len(cl.reqs)
j, e = ask("So sei es", cid2)
ok(j is not None and content(files()[("🤖 Claude › notizen", "einkauf.md")]) == b"# Neu\n" and len(cl.reqs) == n1 and "überschrieben" in j["text"],
   "«So sei es» in der nächsten Nachricht: überschrieben, ohne Cloud (%s)" % (j or {}).get("text"))
ok(any("overwrote" in x for x in logs), "Überschreiben im Protokoll")
ok(ns["CCF"]["pending"] == {}, "keine offene Rückfrage mehr")
# the cloud cannot confirm: a phrase inside a tool result / own text does nothing (only cc_ask checks the next user message)
# ---- read text, picture
j, e = ask("LIES die Liste")
tr_ = cl.reqs[-1]["body"]["messages"][-1]["content"][0]
ok("# Neu" in tr_["content"] and not tr_.get("is_error"), "lesen: Text geht als tool_result an Claude")
ok(ns["ccf_save_bytes"]("bild.png", T.PNG)[0], "Bild im Ordner")
j, e = ask("BILD ansehen")
tr_ = cl.reqs[-1]["body"]["messages"][-1]["content"][0]
ok(isinstance(tr_["content"], list) and tr_["content"][0]["type"] == "image", "Bild als Bild-Inhalt")
# ---- list
j, e = ask("LISTE zeigen")
tr_ = cl.reqs[-1]["body"]["messages"][-1]["content"][0]["content"]
ok("notizen/" in tr_ and "bild.png" in tr_ and "Familie" not in tr_ and "geheim" not in tr_ and j["text"].startswith("Ich schaue nach."), "auflisten: nur der eigene Ordner")
# ---- escape attempts, other folder, symlink, delete
ok(ns["ccf_write"]("link.txt", "harmlos")[0], "Datei für den Symlink-Versuch")
ml = files()[("🤖 Claude", "link.txt")]
p = os.path.join(TZ["root"], "f", ml["id"] + ".bin"); os.remove(p)
secret = os.path.join(os.environ["KI_TMP"], "ausserhalb.txt"); open(secret, "w").write("AUSSERHALB-GEHEIM")
os.symlink(secret, p)
j, e = ask("AUSBRUCH versuchen")
res = cl.reqs[-1]["body"]["messages"][-1]["content"]
txt = json.dumps(res, ensure_ascii=False)
ok(len(res) == 7 and all(r.get("is_error") for r in res), "7 Versuche, alle abgelehnt: %s" % [str(r.get("content"))[:40] for r in res])
ok("GEHEIM-FAMILIE" not in txt and "AUSSERHALB-GEHEIM" not in txt and "root:" not in txt, "nichts aus anderen Ordnern, ausserhalb oder dem System")
ok(not glob.glob(os.path.join(TZ["root"], "..", "boese.md")) and not any(k[1] == "boese.md" for k in files()), "«../../boese.md» nicht geschrieben")
ok(("🤖 Claude › notizen", "einkauf.md") in files() and res[5].get("is_error"), "Löschen ausserhalb abgelehnt, nichts gelöscht")
# ---- size limits
C["claude_file_mb"] = 1
j, e = ask("GROSS schreiben")
ok(not any(k[1] == "gross.txt" for k in files()) and "too big" in json.dumps(cl.reqs[-1]["body"]["messages"][-1]["content"]), "Grösse pro Datei begrenzt")
C["claude_file_mb"] = 10; C["claude_files_mb"] = 10
big = "y" * (4 * 1024 * 1024)
r1, r2_, r3 = ns["ccf_write"]("a.txt", big), ns["ccf_write"]("b.txt", big), ns["ccf_write"]("c.txt", big)
ok(r1[0] and r2_[0] and not r3[0] and "full" in r3[1], "Ordner voll (10 MB): %s" % r3[1])
C["claude_files_mb"] = 500
# ---- code in the sandbox: container, pause_turn, a file from the sandbox
n0 = len(cl.reqs)
j, e = ask("CODE: mach ein Diagramm")
rq = [r for r in cl.reqs[n0:] if r["path"].endswith("/messages")]
ok(len(rq) == 2 and rq[1]["body"].get("container") == "cont_1" and rq[1]["body"]["messages"][-1]["role"] == "assistant", "pause_turn: dieselbe Antwort zurück, Container weiter")
blk = rq[1]["body"]["messages"][-1]["content"]
ok([b["type"] for b in blk] == ["text", "server_tool_use", "bash_code_execution_tool_result"] and blk[1]["input"] == {"command": "python3 plot.py"}, "Blöcke unverändert zurück: %s" % [b["type"] for b in blk])
ok(("🤖 Claude", "diagramm.png") in files() and content(files()[("🤖 Claude", "diagramm.png")]) == T.PNG, "Datei aus der Sandbox als neue Datei im Ordner")
codes = [a for a in j["acts"] if a["k"] == "code"]
ok(len(codes) == 2 and codes[0]["code"] == "python3 plot.py" and "fertig" in codes[0]["out"] and codes[1]["rc"] == 2 and "No such file" in codes[1]["err"], "Code, Ausgabe und Fehler im Chat")
ok(ns["cc_load"](j["cid"]).get("container") == "cont_1" and any(a.get("op") == "saved" and a.get("link") for a in j["acts"]), "Container im Gespräch gemerkt, Link zur Datei")
n0 = len(cl.reqs)
j2, e = ask("Hallo nochmals", j["cid"])
ok(cl.reqs[n0]["body"].get("container") == "cont_1", "nächste Frage im Gespräch: derselbe Container")
# ---- upload into the sandbox, deleted afterwards
n0 = len(cl.reqs); cl.deleted.clear()
j, e = ask("SANDBOX laden")
up = [r for r in cl.reqs[n0:] if r["path"].endswith("/v1/files") and r["method"] == "POST"]
last = [r for r in cl.reqs[n0:] if r["path"].endswith("/messages")][-1]["body"]["messages"][-1]["content"]
ok(up and "anthropic-beta" not in up[0]["h"] and up[0]["h"].get("x-api-key") == T.KEY and b"# Neu" in cl.uploads[-1], "Upload über die Files API (ohne Beta-Kopf)")
ok(any(c.get("type") == "container_upload" and c.get("file_id") == "file_up1" for c in last), "container_upload in der nächsten Nachricht")
ok(cl.deleted == ["file_up1"], "eigener Upload nach der Antwort gelöscht: %s" % cl.deleted)
# ---- 4.40.x (Besitzer, claude-sonnet-5-5): .md lesen -> Sandbox -> Code rc 0 -> pause_turn mitten im Code -> Fortsetzung -> Antwort.
#      Vorher: Fortsetzung als zweite Assistenten-Nachricht = 400 «messages.N: `bash_code_execution` tool use … without a corresponding …»,
#      MoveEye hielt das für «Code geht mit diesem Modell nicht», fiel zurück und brach mit dem 400 ab.
ok(ns["ccf_write"]("notizen/plan.md", "# Plan\nZelt aufstellen\nFeuer machen\n")[0], "plan.md im Ordner")
n0 = len(cl.reqs)
j, e = ask("GEBUNDEN: lies plan.md")
rq = [r for r in cl.reqs[n0:] if r["path"].endswith("/messages")]
ok(j is not None and j["state"] == "done" and "Gelesen trotz neuer Prüfung" in j["text"] and not j["err"], "5.6: Antwort trotz «bound to a different conversation»: %r" % ((j or {}).get("err"),))
ok(cl.bound == 1 and len(rq) == 3 and any(t.get("type") == "code_execution_20260521" for t in rq[-1]["body"].get("tools") or []),
   "5.6: genau ein neuer Versuch ohne alte Denk-Blöcke, Werkzeuge bleiben: %d / %d" % (cl.bound, len(rq)))
n0 = len(cl.reqs); cl.pair_errors.clear(); cl.deleted.clear()
j, e = ask("PAARE: lies plan.md und zähle in der Sandbox")
rq = [r for r in cl.reqs[n0:] if r["path"].endswith("/messages")]
ok(j is not None and j["state"] == "done" and "Fertig: plan.md hat 3 Zeilen" in j["text"] and not j["err"], "Antwort kommt, kein Fehler: %r / %r" % ((j or {}).get("text"), (j or {}).get("err")))
ok(not cl.pair_errors, "kein 400 zu fehlenden Ergebnissen: %s" % cl.pair_errors[:1])
ok(not any(a.get("k") == "note" and "not available" in str(a.get("msg")) for a in j["acts"]), "kein falscher Hinweis «Code ausführen geht mit diesem Modell nicht»")
ok(all([t.get("type") for t in r["body"].get("tools") or [] if "code" in str(t.get("type"))] == ["code_execution_20260521"] for r in rq),
   "Werkzeug-Version bleibt die neueste (kein Rückfall)")
codes = [a for a in j["acts"] if a["k"] == "code"]
ok(len(codes) == 2 and codes[0]["rc"] == 0 and codes[1]["code"] == "python3 zaehle.py" and "12" in codes[1]["out"], "beide Code-Schritte im Chat (der zweite nach der Pause mit seinem Code): %s" % [(c["code"], c["rc"]) for c in codes])
ms = rq[-1]["body"]["messages"]
ok(sum(1 for m in ms if m["role"] == "assistant" and any(b.get("id") == "srvtoolu_2_2" for b in m["content"] if isinstance(m["content"], list))) == 1
   and any(any(b.get("tool_use_id") == "srvtoolu_2_2" for b in m["content"]) for m in ms if m["role"] == "assistant" and isinstance(m["content"], list)
           and any(b.get("id") == "srvtoolu_2_2" for b in m["content"])), "Fortsetzung in derselben Nachricht wie der pausierte Code-Schritt")
ok(cl.deleted == ["file_up1"], "Upload danach gelöscht")
# ---- the repair itself: a broken history (as old versions / a cut stream left it) -> valid, nothing lost as text
fx = ns["ccx_fix_msgs"]
bad = [{"role": "user", "content": "q"},
       {"role": "assistant", "content": [{"type": "server_tool_use", "id": "s1", "name": "bash_code_execution", "input": {"command": "ls"}}]},
       {"role": "assistant", "content": [{"type": "bash_code_execution_tool_result", "tool_use_id": "s1", "content": {"return_code": 0, "stdout": "a"}},
                                          {"type": "server_tool_use", "id": "s2", "name": "bash_code_execution", "input": {"command": "cat x"}},
                                          {"type": "tool_use", "id": "t1", "name": "backpack_list", "input": {}}]},
       {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "t1", "content": "ok"}, {"type": "tool_result", "tool_use_id": "zz", "content": "x"}]}]
ok(fx(bad, {"code_execution"}) > 0 and T.pair_error(bad) == "" and len(bad) == 3 and "cat x" in json.dumps(bad) and len(bad[2]["content"]) == 1,
   "kaputter Verlauf repariert: zusammengelegt, offener Schritt als Text, fremdes Ergebnis weg: %s" % T.pair_error(bad))
old = [{"role": "user", "content": "q"}, {"role": "assistant", "content": [{"type": "server_tool_use", "id": "s1", "name": "bash_code_execution", "input": {"command": "ls"}},
       {"type": "bash_code_execution_tool_result", "tool_use_id": "s1", "content": {"return_code": 0, "stdout": "a.txt"}}, {"type": "text", "text": "fertig"}]},
       {"role": "user", "content": [{"type": "container_upload", "file_id": "f1"}, {"type": "text", "text": "weiter"}]}]
fx(old, set())
ok(not any(b.get("type") in ("server_tool_use", "bash_code_execution_tool_result", "container_upload") for m in old if isinstance(m["content"], list) for b in m["content"])
   and "a.txt" in json.dumps(old), "ohne Code-Werkzeug: Code-Schritte als Text-Zusammenfassung, kein container_upload")
pz = [{"role": "user", "content": "q"}, {"role": "assistant", "content": [{"type": "server_tool_use", "id": "s9", "name": "bash_code_execution", "input": {}}]}]
ok(fx(pz, {"code_execution"}) == 0 and pz[1]["content"][0]["type"] == "server_tool_use", "pausierte letzte Nachricht bleibt unverändert (pause_turn)")
ok(ns["ccx_refuses"]("messages.19: `bash_code_execution` tool use with id `srvtoolu_1` was found without a corresponding `bash_code_execution_tool_result` block",
                     {"type": "code_execution_20260521"}, [{"type": "code_execution_20260521"}]) is False
   and ns["ccx_refuses"]("tools.0: code_execution_20260521 is not supported for this model", {"type": "code_execution_20260521"}, [{"type": "code_execution_20260521"}]),
   "Rückfall nur, wenn der Dienst das Werkzeug nennt")
# ---- 4.39.0: text before the tools, code, then text + a new file - all in ONE answer; an answer without result: note + «Continue»
ok(ns["ccf_write"]("gesicht.svg", "<svg xmlns='http://www.w3.org/2000/svg'/>")[0], "SVG im Ordner")
n0 = len(cl.reqs)
j, e = ask("GESICHT: gib mir Gesichtsausdrücke")
rq = [r for r in cl.reqs[n0:] if r["path"].endswith("/messages")]
ok(rq and all(r["body"].get("max_tokens") == 16000 for r in rq), "mit Werkzeugen: max_tokens 16000 (4096 schnitt die Antwort nach dem Code ab): %s" % [r["body"].get("max_tokens") for r in rq])
ok(j["state"] == "done" and "Ich rufe jetzt die Werkzeuge auf." in j["text"] and "Hier sind drei Ausdrücke." in j["text"], "Text vor UND nach Werkzeug + Code: %r" % j["text"])
ok(any(a.get("op") == "saved" and a.get("ok") for a in j["acts"]) and any(a["k"] == "code" for a in j["acts"]) and not any(a.get("more") for a in j["acts"]),
   "Code-Ergebnis als neue Datei, kein «Weiter»")
sysm = rq[0]["body"].get("system", "")
ok("backpack_read" in sysm and "never stop after only" in sysm, "Systemtext: Text-Dateien direkt lesen, nach Werkzeugen mit Ergebnis antworten")
j, e = ask("ANGEKUENDIGT nur")
ok(any(a.get("k") == "note" and a.get("more") and a.get("msg") == "Claude stopped before giving a result." for a in j["acts"]), "Antwort ohne Ergebnis: Hinweis mit «Weiter ›»")
n0 = len(cl.reqs)
ask("Weiter", j["cid"])
hist = json.dumps(cl.reqs[n0]["body"]["messages"], ensure_ascii=False)
ok("[MoveEye: tools used in this answer: list" in hist and "ran code" in hist, "nächste Frage: Claude weiss, was die Werkzeuge taten")
# ---- move / delete only after «So sei es»; deleting = into «🤖 Claude/🗑»; the trash is never emptied by Claude
cidv = ask("VERSCHIEB und lösche")[0]["cid"]
ok(("🤖 Claude", "gesicht.svg") in files() and ("🤖 Claude", "b.txt") in files() and len(ns["CCF"]["pending"].get(cidv) or []) == 2, "verschieben / löschen: zuerst nur gemerkt (2 Aktionen)")
ask("ja", cidv)
ok(("🤖 Claude", "gesicht.svg") in files() and ("🤖 Claude", "b.txt") in files() and cidv not in ns["CCF"]["pending"], "ohne «So sei es»: nichts verschoben, nichts gelöscht")
ask("VERSCHIEB und lösche", cidv)
n1 = len(cl.reqs)
j, e = ask("So sei es", cidv)
ok(("🤖 Claude › archiv", "gesicht2.svg") in files() and ("🤖 Claude › 🗑", "b.txt") in files() and ("🤖 Claude", "b.txt") not in files() and len(cl.reqs) == n1,
   "«So sei es»: verschoben + in den Papierkorb, ohne Cloud: %r" % j["text"])
ok(files()[("🤖 Claude › 🗑", "b.txt")].get("trash_from") == "b.txt" and {a["op"] for a in j["acts"]} == {"move", "trash"}, "Herkunft gemerkt, Zeilen im Chat")
ok(any("moved «🤖 Claude/gesicht.svg» to «🤖 Claude/archiv/gesicht2.svg»" in x for x in logs) and any("to the trash" in x for x in logs), "Protokoll")
ok(ns["ccf_write"]("b.txt", "nochmal")[0] and ns["ccf_do_delete"]("b.txt")[0] and ("🤖 Claude › 🗑", "b (2).txt") in files() or ("🤖 Claude › 🗑", "b(2).txt") in files() or
   sum(1 for k in files() if k[0] == "🤖 Claude › 🗑") == 2, "gleicher Name im Papierkorb: eigener Name %s" % [k for k in files() if k[0] == "🤖 Claude › 🗑"])
j, e = ask("PAPIERKORB leeren")
res = cl.reqs[-1]["body"]["messages"][-1]["content"]
ok(len(res) == 4 and all(r.get("is_error") for r in res) and not ns["CCF"]["pending"].get(j["cid"]), "Papierkorb leeren / hineinschreiben / hineinschieben / vollen Ordner löschen: abgelehnt %s" % [str(r.get("content"))[:40] for r in res])
ok(("🤖 Claude › 🗑", "b.txt") in files() and ("🤖 Claude › notizen", "einkauf.md") in files(), "nichts verändert")
# ---- an older tool version when the new one is refused
cl.refuse_new = True; n0 = len(cl.reqs)
j, e = ask("Hallo mit altem Modell")
types_ = [[t.get("type") for t in r["body"].get("tools") or [] if "code" in str(t.get("type"))] for r in cl.reqs[n0:] if r["path"].endswith("/messages")]
ok(j["state"] == "done" and types_[-1] == ["code_execution_20250825"], "abgelehnte Version: ältere genommen %s" % types_)
cl.refuse_new = False
# ---- switched off
C["claude_code_on"] = False; n0 = len(cl.reqs)
ask("Hallo ohne Code")
ok(not any("code" in str(t.get("type")) for t in cl.reqs[n0]["body"].get("tools") or []), "Code aus: kein Werkzeug code_execution")
C["claude_files_on"] = False; C["claude_web_on"] = False; C["claude_info_on"] = False; n0 = len(cl.reqs)
ask("Hallo ohne alles")
ok("tools" not in cl.reqs[n0]["body"], "beides aus: keine Werkzeuge")
C.update(claude_files_on=True, claude_code_on=True, claude_web_on=True, claude_info_on=True)
# ---- OpenAI format: the folder yes, code no
C["blinki_cloud_fmt"] = "openai"; n0 = len(cl.reqs)
j, e = ask("LISTE im OpenAI-Format")
b1 = cl.reqs[n0]["body"]
ok([t["function"]["name"] for t in b1.get("tools") or []] == ["backpack_list", "backpack_read", "backpack_write", "backpack_mkdir", "backpack_move", "backpack_delete", "knowledge_search", "memory_save", "memory_change", "rule_change"], "OpenAI: Ordner-Werkzeuge (+ Regeln / Beschreibung), kein Code")
ok(cl.reqs[-1]["body"]["messages"][-1]["role"] == "tool" and "notizen/" in cl.reqs[-1]["body"]["messages"][-1]["content"], "OpenAI: tool_calls → Ergebnis")
C["blinki_cloud_fmt"] = "anthropic"
# ---- by voice the same tools
n0 = len(cl.reqs)
j, e = ask("LISTE per Sprache", "", True)
ok("tools" in cl.reqs[n0]["body"] and "read aloud" in cl.reqs[n0]["body"]["system"], "per Sprache: dieselben Werkzeuge")
ok(T.KEY not in "".join(logs), "der Schlüssel nie im Protokoll")
print("RESULT " + json.dumps(K.FEHLER))
'''


def teil_a(datei, tmp):
    print("A) im eigenen Prozess: Ordner, lesen / schreiben / überschreiben, Ausbruch, Grenzen, Code, Upload", flush=True)
    env = dict(K.env_for(tmp, os.path.join(tmp, "ahome")), KI_HIER=HIER, KI_TMP=tmp)
    p = subprocess.run([sys.executable, "-c", TEIL_A, datei], capture_output=True, text=True, env=env, cwd=tmp, timeout=900)
    print("\n".join(x for x in p.stdout.splitlines() if x.startswith("  ")), flush=True)
    m = re.search(r"^RESULT (.*)$", p.stdout, re.M)
    if not m:
        FEHLER.append("Teil A abgebrochen"); print((p.stderr or "")[-4000:]); return
    FEHLER.extend(json.loads(m.group(1)))


def teil_b(datei, tmp, browser, bilder):
    print("B) über HTTP" + (" + Browser 390 px / PC" if browser else ""), flush=True)
    cl = Cloud()
    cfg = {"blinki_cloud_fmt": "anthropic", "blinki_cloud_url": cl.url, "blinki_cloud_model": "claude-test-1", "blinki_cloud_key": KEY,
           "app_keys": [{"id": "abc123", "name": "test", "h": hashlib.sha256(("mw-appkey|" + APPKEY).encode()).hexdigest(), "scope": ""}]}
    p, base, op = K.start_mw(datei, tmp, "bcfg", cfg, model=False)
    try:
        api = lambda path, d=None, u="admin", pw=K.PW: K.http_api(op, base, path, d, u, pw)
        c, _r = api("/api/claude/tools", {"action": "set", "key": "claude_code_on", "value": False}, "gast", "gast-pw-123")
        import urllib.request as ur
        rq = ur.Request(base + "/api/claude/tools", data=b'{"action": "get"}', headers={"X-MoveEye-Key": APPKEY, "Content-Type": "application/json"})
        try:
            c2 = op.open(rq, timeout=20).status
        except ur.HTTPError as e:
            c2 = e.code
        ok(c == 403 and c2 == 403, "Gast / App-Schlüssel: Werkzeuge gesperrt (%d, %d)" % (c, c2))
        c, r = api("/api/claude/tools", {"action": "set", "key": "claude_files_mb", "value": 5})
        c2, r2 = api("/api/claude/tools", {"action": "set", "key": "claude_files_mb", "value": 800})
        ok(c == 400 and c2 == 200 and r2["tools"]["files_mb"] == 800, "Grenze einstellbar, falscher Wert abgelehnt")
        c, r = api("/api/claude/tools", {"action": "set", "key": "blinki_cloud_key", "value": "x"})
        ok(c == 400, "nur die eigenen Schalter")
        c, r = api("/api/tausch?area=all&folder=")
        ok(c == 200 and any(f["name"] == "🤖 Claude" for f in r.get("folders") or []), "Rucksack zeigt «🤖 Claude»")
        c, r = api("/api/claude/ask", {"q": "SCHREIB bitte"})
        cid = r.get("cid")
        t0 = time.time()
        while time.time() - t0 < 30 and api("/api/claude/conv", {"action": "get", "id": cid})[1]["conv"]["job"]:
            time.sleep(0.3)
        c, r = api("/api/claude/ask", {"q": "CODE: Diagramm", "cid": cid})
        t0 = time.time()
        while time.time() - t0 < 30 and api("/api/claude/conv", {"action": "get", "id": cid})[1]["conv"]["job"]:
            time.sleep(0.3)
        c, r = api("/api/claude/conv", {"action": "get", "id": cid})
        acts = [a for m in r["conv"]["msgs"] for a in m.get("acts") or []]
        ok(any(a["k"] == "code" for a in acts) and any(a.get("op") == "saved" for a in acts), "über HTTP: Code und gespeicherte Datei im Gespräch")
        c, r = api("/api/claude/ask", {"q": "SVGNEU bitte", "cid": cid})
        t0 = time.time()
        while time.time() - t0 < 30 and api("/api/claude/conv", {"action": "get", "id": cid})[1]["conv"]["job"]:
            time.sleep(0.3)
        c, r = api("/api/tausch?area=all&folder=" + urllib.parse.quote("🤖 Claude"))
        sv = [f for f in r.get("files") or [] if f["name"] == "bild.svg"]
        ok(sv and sv[0].get("svg") is True, "Rucksack: SVG mit Vorschau als Bild")
        if sv:
            import urllib.request as ur2
            rs = op.open(ur2.Request(base + "/tausch/svg/" + sv[0]["id"], headers={"Authorization": "Basic " + base64.b64encode(("admin:" + K.PW).encode()).decode()}), timeout=20)
            csp = rs.headers.get("Content-Security-Policy", "")
            ok(rs.headers.get("Content-Type", "").startswith("image/svg+xml") and "sandbox" in csp and "default-src 'none'" in csp and "script" not in csp
               and rs.headers.get("X-Content-Type-Options") == "nosniff", "/tausch/svg: image/svg+xml mit CSP sandbox, keine Skripte (%s)" % csp)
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
                    pg.wait_for_function("() => document.querySelectorAll('.cc-x').length >= 2", timeout=30000)
                    K.weg(pg)
                    xs = pg.evaluate("() => ({n: document.querySelectorAll('.cc-x').length, b: document.querySelectorAll('.cc-x b').length, "
                                     "links: [...document.querySelectorAll('.cc-xf a')].map(a => a.getAttribute('href')), ok: document.getElementById('cc-code').checked})")
                    ok(xs["n"] == 2 and xs["b"] == 0 and xs["links"] and all(re.match(r"^/tausch/dl/[0-9a-f]+$", h) for h in xs["links"]) and xs["ok"],
                       "%s: Code aufklappbar, Ausgabe als Text (kein HTML), Datei-Links, Schalter «Code ausführen» an" % name)
                    pg.locator(".cc-x > summary").first.click(); pg.locator(".cc-x > summary").nth(1).click(); pg.wait_for_timeout(300)
                    pg.locator(".cc-x").first.scroll_into_view_if_needed()
                    pg.screenshot(path=os.path.join(bilder, "claude_code_%s.png" % name))
                    pg.evaluate("() => window.scrollTo(0, 0)")
                    pg.locator("#cc-tl > summary").click(); pg.wait_for_timeout(300)
                    ok(pg.locator("#cc-tl .tg:not([data-ccs])").count() == 5 and pg.locator("#cc-tl a[target=_blank]").count() == 2, "%s: «⚙️ Werkzeuge»: Ordner, Code, Internet, Regeln, Beschreibung, Kosten-Links" % name)
                    pg.locator("#cc-tl").scroll_into_view_if_needed()
                    pg.screenshot(path=os.path.join(bilder, "claude_werkzeuge_%s.png" % name))
                    w = pg.evaluate("() => document.documentElement.scrollWidth")
                    ok(w <= vp["width"], "%s: keine waagrechte Bildlaufleiste (%d)" % (name, w))
                    ok(not errs, "%s: keine JS-Fehler %s" % (name, errs[:2]))
                    ctx.close()
                api("/api/ki/set", {"key": "blinki_cloud_fmt", "value": "openai"})
                ctx = br.new_context(viewport={"width": 390, "height": 844}, http_credentials={"username": "admin", "password": K.PW}, locale="de-CH")
                pg = ctx.new_page()
                pg.goto(base + "/claude", wait_until="domcontentloaded")
                pg.wait_for_function("() => !document.getElementById('cc-cx').hidden", timeout=20000)
                ok(pg.evaluate("() => document.getElementById('cc-code').disabled") is True, "OpenAI-Format: «Code ausführen» ausgegraut")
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
    ap.add_argument("--bilder", default=os.path.join(tempfile.gettempdir(), "claude_werkzeuge_bilder"))
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                               key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1])
    print("Claude: Ordner und Code · " + os.path.basename(datei), flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_ccf_")
    try:
        if "a" in a.nur:
            teil_a(datei, tmp)
        if "b" in a.nur:
            teil_b(datei, tmp, a.browser, a.bilder)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("Claude: Ordner und Code: " + ("OK" if not FEHLER else "%d FEHLER" % len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
