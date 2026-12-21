#!/usr/bin/env python3
"""Test «Chatten mit Claude» per Sprache (Teil 639zzzzk_claude_sprache) – ohne echten Cloud-Dienst, ohne Mikrofon, ohne Lautsprecher.

  A) im eigenen Prozess (Ersatz-Cloud mit Stream, Ersatz-Spracherkennung, Ersatz-Stimme, Mikrofon als Zahlen): QR-Karte «🤖 Gespräch
     mit Claude» startet die Sitzung (eigenes Gespräch «Sprache …», Status-LED «hört zu»), Frage → Antwort → Vorlesen vereinfacht
     (Tabelle als Satz, Code nie, keine Markdown-Zeichen; voller Text im Chat), danach wieder zuhören; Unterbrechen mit «Alarm
     quittieren» (ohne Alarm) und mit 2× klatschen; Alarm bricht ab (Sirene bleibt, keine Ansage); «Tschüss Claude»; Ende nach Stille;
     Blinki wartet; in keiner Anfrage «tools»; nur der Administrator.
  B) über HTTP + --browser: Gast / Kind / App-Schlüssel gesperrt; Vorlesen am Handy Stück für Stück (Piper-WAV über /api/ki/voice);
     /claude Handy 390 px + PC: 🎙 gedrückt halten (Browser-Aufnahme, Ersatz-Mikrofon von Chromium) → Frage, Schalter «Antwort
     vorlesen» (Handy spielt die Stücke), 🔊 pro Antwort, Karte «🎙 Sprache am Gerät»; keine JS-Fehler. --bilder ORDNER.

  python3 werkzeuge/claude_sprache_test.py [--datei X.py] [--browser] [--bilder ORDNER]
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
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import ki_test as K  # noqa: E402

FEHLER = K.FEHLER
ok = K.ok
KEY = "sk-test-GEHEIM-1234567890abcdef"
APPKEY = "me_ccvtest_0123456789abcdef"
PIECE_S = 0.35
MARKDOWN = ("# Titel der Antwort\n\nEin **fetter** Text mit `code` und [ein Link](https://example.org/a).\n\n- Punkt eins\n- Punkt zwei\n\n"
            "| Tier | Zeit |\n|---|:-:|\n| Fuchs | 22:10 |\n| Dachs | 01:30 |\n\n```python\nprint(\"hallo\")\n```\n\nEnde der Antwort.")


class Cloud:
    """a stand-in for the cloud service (Anthropic Messages / OpenAI-compatible, stream); remembers every request"""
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
                me.reqs.append({"path": self.path, "raw": raw, "body": body})
                last = body.get("messages", [{}])[-1].get("content")
                q = last if isinstance(last, str) else " ".join(c.get("text") or "" for c in last if isinstance(c, dict))
                self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.send_header("Transfer-Encoding", "chunked"); self.end_headers()

                def chunk(s):
                    b = s.encode(); self.wfile.write(b"%x\r\n%s\r\n" % (len(b), b)); self.wfile.flush()

                def piece(t):
                    if anth:
                        chunk("event: content_block_delta\ndata: " + json.dumps({"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": t}}) + "\n\n")
                    else:
                        chunk("data: " + json.dumps({"choices": [{"delta": {"content": t}}]}) + "\n\n")
                try:
                    if "SAETZE" in q:
                        parts, wait = ["Das ist Satz %d von vielen.\n" % k for k in range(1, 26)], 0.12
                    elif "MARKDOWN" in q:
                        parts, wait = [MARKDOWN[k:k + 9] for k in range(0, len(MARKDOWN), 9)], 0.01
                    else:
                        parts, wait = ["Antwort %d: " % len(body.get("messages") or []), "Hallo aus der Ersatz-Cloud."], 0.05
                    for p in parts:
                        piece(p); time.sleep(wait)
                    if anth:
                        chunk("event: message_delta\ndata: " + json.dumps({"type": "message_delta", "delta": {"stop_reason": "end_turn"}}) + "\n\n")
                        chunk("event: message_stop\ndata: {\"type\": \"message_stop\"}\n\n")
                    else:
                        chunk("data: [DONE]\n\n")
                    self.wfile.write(b"0\r\n\r\n"); self.wfile.flush()
                except (BrokenPipeError, ConnectionResetError):
                    pass
        self.httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.httpd.daemon_threads = True
        self.url = "http://127.0.0.1:%d/v1" % self.httpd.server_address[1]
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()


TEIL_A = r'''
import json, os, sys, time, threading
import numpy as np
sys.path.insert(0, os.environ["KI_HIER"])
import ki_test as K
import claude_sprache_test as T
src = open(sys.argv[1], encoding="utf-8").read()
i = src.rfind('\nif __name__ == "__main__":')
ns = {"__name__": "mw_ccv_a", "__file__": os.path.abspath(sys.argv[1])}
exec(compile(src[:i], sys.argv[1], "exec"), ns)
ok = K.ok
C, CCV, LI, SOUND, LED = ns["CFG"], ns["CCV"], ns["LISTEN"], ns["SOUND"], ns["LED"]
cl = T.Cloud()
C.update(lang="de", blinki_cloud_url=cl.url, blinki_cloud_key=T.KEY, blinki_cloud_model="claude-test-1", blinki_cloud_fmt="anthropic", audio_in="hw:1",
         qrk_on=True, blinki_clap=False, clap_on=False, sneeze_on=False, claude_files_on=False, claude_code_on=False, claude_web_on=False, claude_mem_on=False, claude_info_on=False, claude_cam_on=False, claude_rec_on=False, claude_remind_on=False, claude_radio_on=False, claude_ctl_on=False, claude_log_on=False, claude_alm_on=False, claude_map_on=False, claude_diag_on=False, claude_pack_on=False, claude_show_on=False, claude_form_on=False, claude_term_on=False, claude_knowledge_on=False)   # tools: claude_werkzeuge_test.py
ns["CC"]["dir"] = os.path.join(os.environ["KI_TMP"], "cc")
class A_: mute_until = 0.0; sim_t = 0.0
ns["AUDIO"] = A_()
ns["WAKE"]["state"] = "off"
ns["blinki_stt_engine"] = lambda: ("whisper", "x")
said, logs, QUEUE, SPEAK, RUN = [], [], [], [False], [True]
_lg = ns["log_event"]
def lg(kind, text):
    logs.append(str(text)); return _lg(kind, text)
ns["log_event"] = lg
def fake_tts(t, L=None, save=False):
    said.append(t)
    with ns["_SOUND_LOCK"]:
        SOUND["gen"] += 1; g = SOUND["gen"]; SOUND.update(playing=True, kind="tts")
    def done():
        time.sleep(T.PIECE_S)
        with ns["_SOUND_LOCK"]:
            if SOUND["gen"] == g:
                SOUND["playing"] = False
    threading.Thread(target=done, daemon=True).start()
    return True, ""
ns["tts_say"] = fake_tts
ns["blinki_stt_pcm"] = lambda pcm, L=None: ((QUEUE.pop(0), "") if QUEUE and len(pcm) > 16000 else ("", "nothing understood"))
sr = 16000
def tone(sec, amp=0.3, f=300.0):
    t = np.arange(int(sec * sr)) / sr
    return (amp * np.sin(2 * np.pi * f * t) * 32767).astype("<i2")
def quiet(sec):
    return (np.random.RandomState(1).randn(int(sec * sr)) * 30).astype("<i2")
def mic():
    while RUN[0]:
        if LI["on"] and LI["phase"] in ("beep", "listen"):
            if SPEAK[0] and LI["phase"] == "listen" and time.time() - LI["t0"] > 0.3:
                for _k in range(10):
                    ns["blinki_mic_feed"](tone(0.1), time.time()); time.sleep(0.1)
                SPEAK[0] = False
            ns["blinki_mic_feed"](quiet(0.1), time.time()); time.sleep(0.1)
        else:
            time.sleep(0.05)
threading.Thread(target=mic, daemon=True).start()
def wait(f, s):
    t = time.time()
    while time.time() - t < s:
        if f(): return True
        time.sleep(0.05)
    return False
def speak(q):
    QUEUE.append(q); SPEAK[0] = True
def listening():
    return LI["on"] and LI["why"] == "claude" and LI["phase"] == "listen"
def conv():
    return ns["cc_load"](CCV["cid"]) if CCV["cid"] else None

# ---- rights
ra = ns["role_allows"]
ok(not any(ra(r, p, "POST", {}) for r in ("view", "family", "kid", "custom") for p in ("/api/claude/voice", "/api/claude/say", "/api/claude/hush"))
   and ra("admin", "/api/claude/voice", "POST", {}) and all(p in ns["APPKEY_DENY_PATHS"] and p in ns["LOCK_DENY_PATHS"] for p in ns["CCV_PATHS"]),
   "nur der Administrator (kein App-Schlüssel, nicht im Bedienermodus)")
ok("claude_voice_idle" in ns["USER_SETTINGS_DENY"] and C["claude_voice_idle"] == 60, "Ende nach Stille: ab Werk 60 s, nur Administrator")
# ---- QR card C
card, e = ns["qrk_create"]({"cmd": "C", "name": "Claude"})
ok(card is not None and ns["qrk_check"](ns["qrk_payload"](card))[0] == "ok" and "Gespräch mit Claude" in ns["qrk_what"](card, "de"), "QR-Karte «🤖 Gespräch mit Claude» erstellt und gültig")
LED["alarm"] = True
r = ns["qrk_exec"](card, None)
ok(r[0] is False and "alarm" in r[1] and not CCV["on"], "Alarm: die Karte startet nichts (%s)" % (r,))
LED["alarm"] = False
r = ns["qrk_exec"](card, None)
ok(r[0] and CCV["on"], "QR-Karte startet die Sitzung: %s" % (r,))
c = conv()
ok(c is not None and c["title"].startswith("Sprache "), "eigenes Gespräch in der Chat-Liste: «%s»" % (c or {}).get("title"))
ok(ns["led_signals"]()["listen"], "Status-LED «hört zu» (wie Blinki)")
ok(wait(lambda: "Claude hört zu." in said, 5) and wait(listening, 8), "Ansage «Claude hört zu.», dann zuhören")
ok(ns["blinki_listen"]("test")[0] is False and ns["claude_voice_start"]("device", "x")[0] is False, "während der Sitzung: kein Blinki-Zuhören, keine zweite Sitzung")
# ---- question -> answer -> read aloud (simple) -> listen again
n0, s0 = len(cl.reqs), len(said)
speak("Bitte MARKDOWN zeigen")
ok(wait(lambda: len(cl.reqs) > n0, 20), "Frage geht an Claude")
b = cl.reqs[n0]["body"] if len(cl.reqs) > n0 else {}
ok("tools" not in b and "tool_choice" not in b and "temperature" not in b and "read aloud" in (b.get("system") or "") and "MoveEye" not in json.dumps(b),
   "Anfrage: keine Werkzeuge, keine MoveEye-Daten, «kurz und gesprochen» in der Systemanweisung")
ok(b.get("messages", [{}])[-1].get("content") == "Bitte MARKDOWN zeigen", "die erkannte Frage geht mit")
ok(wait(lambda: any("Ende der Antwort" in x for x in said[s0:]), 30), "Antwort vorgelesen (%d Stücke)" % (len(said) - s0))
sp = said[s0:]
ok(sp and sp[0] == "Titel der Antwort." and any("Fuchs: Zeit 22:10." in x for x in sp) and "Code – siehe Chat." in sp, "vereinfacht: Überschrift als Satz, Tabelle als Satz, Code nur als Hinweis: %s" % sp)
ok(not any(ch in "".join(sp) for ch in ("|", "**", "```", "print(", "https://", "#")), "keine Markdown-Zeichen, kein Code, keine Adresse vorgelesen")
ok(wait(lambda: conv()["msgs"][-1].get("text") == T.MARKDOWN, 10), "der volle Text bleibt im Chat gespeichert")
ok(wait(listening, 10) and not CCV["talking"], "danach wieder zuhören")
# ---- interrupt with the button «acknowledge alarm» (no alarm)
s0 = len(said); acks = []
_la = ns["led_ack"]
ns["led_ack"] = lambda src="web": (acks.append(src), _la(src))[1]
speak("SAETZE bitte")
ok(wait(lambda: CCV["talking"] and len(said) - s0 >= 2, 30), "lange Antwort: Claude spricht")
n1 = len(said)
w_ = ns["led_button_event"]("ack", "short", "GPIO")
ok(wait(lambda: not CCV["talking"], 3) and acks and "siren stopped" not in str(w_), "Taste «Alarm quittieren»: quittiert wie immer und Claude schweigt (%s)" % w_)
time.sleep(1.5)
ok(len(said) <= n1 + 1 and any("stopped speaking (button)" in x for x in logs), "nach dem Unterbrechen kein weiterer Satz (%d → %d)" % (n1, len(said)))
ok(wait(lambda: len(conv()["msgs"]) and "Satz 25" in (conv()["msgs"][-1].get("text") or ""), 15), "die Antwort schreibt im Chat fertig")
ok(wait(listening, 10), "nach dem Unterbrechen wieder zuhören")
ns["led_ack"] = _la
# ---- interrupt with 2× clapping
s0 = len(said)
speak("SAETZE nochmal")
ok(wait(lambda: CCV["talking"] and len(said) - s0 >= 2, 30), "Claude spricht wieder")
se = ns["SoundEvents"]()
t = time.time()
for k in range(30):
    a = (np.random.RandomState(k).randn(1600) * 600).astype(np.int16)      # Claude's voice in the room
    if k in (8, 13):
        a[300:620] = 24000
    se.feed(a, t); t += 0.1
ok(wait(lambda: not CCV["talking"], 3) and any("2× clapped" in x for x in logs), "2× klatschen: Claude schweigt")
ok(wait(listening, 15), "wieder zuhören")
# one clap only, or speech: nothing
s0 = len(said)
speak("SAETZE ein drittes Mal")
ok(wait(lambda: CCV["talking"] and len(said) - s0 >= 2, 30), "Claude spricht")
t = time.time()
for k in range(30):
    a = (np.random.RandomState(k + 50).randn(1600) * 600).astype(np.int16)
    if k == 8:
        a[300:620] = 24000
    se.feed(a, t); t += 0.1
ok(CCV["talking"], "ein einzelner Klatscher unterbricht nicht")
# ---- an alarm comes first: the session ends at once, the siren stays, no announcement
s1 = len(said)
LED["alarm"] = True
with ns["_SOUND_LOCK"]:
    SOUND["gen"] += 1; SOUND.update(playing=True, kind="siren")
ok(wait(lambda: not CCV["on"], 3), "Alarm: Sitzung sofort beendet")
time.sleep(0.8)
ok(SOUND["playing"] and SOUND["kind"] == "siren", "die Sirene läuft weiter (Lautsprecher frei für den Alarm)")
ok(len(said) <= s1 and not ns["led_signals"]()["listen"], "keine Ansage nach dem Alarm, LED «hört zu» aus")
ok(ns["claude_voice_start"]("device", "x")[0] is False, "während des Alarms keine neue Sitzung")
LED["alarm"] = False
with ns["_SOUND_LOCK"]:
    SOUND["gen"] += 1; SOUND["playing"] = False
def busy():
    return any(not j.get("fin") for j in ns["CC"]["jobs"].values())
wait(lambda: not busy(), 20)
# ---- «Tschüss Claude»
ok(ns["claude_voice_start"]("device", "test")[0], "neue Sitzung")
ok(wait(listening, 10), "hört zu")
speak("Tschüss, Claude!")
# MoveEye schaltet die Sitzung erst aus, schreibt ins Protokoll und sagt dann «Tschüss!» (Ende nach Stille ebenso): auf beides warten,
# nicht nur auf «aus» - sonst liest der Test die Ansage zu früh (im CI unter Last 3× rot am 14.12.2026)
ok(wait(lambda: not CCV["on"] and "Tschüss!" in said[-2:], 15), "«Tschüss Claude» beendet die Sitzung: %s" % said[-1:])
n_req = len(cl.reqs)
time.sleep(0.5)
ok(len(cl.reqs) == n_req, "«Tschüss Claude» geht nicht an die Cloud")
# ---- silence
_idle = ns["ccv_idle"]
ns["ccv_idle"] = lambda: 2
ok(ns["claude_voice_start"]("device", "test")[0], "Sitzung für die Stille")
ok(wait(lambda: not CCV["on"] and "Claude hört nicht mehr zu." in said[-2:], 20), "Ende nach Stille (Ansage «Claude hört nicht mehr zu.»)")
ns["ccv_idle"] = _idle
# ---- no microphone / no speech recognition / no cloud
ns["blinki_stt_engine"] = lambda: ("", "")
ok(ns["claude_voice_start"]("device", "x")[1].startswith("no speech recognition"), "ohne Spracherkennung keine Sitzung")
ns["blinki_stt_engine"] = lambda: ("whisper", "x")
C["blinki_cloud_key"] = ""
ok(ns["claude_voice_start"]("device", "x")[0] is False, "ohne Cloud keine Sitzung")
C["blinki_cloud_key"] = T.KEY
# ---- reading aloud on the loudspeaker for the phone (a finished answer)
s0 = len(said)
th = threading.Thread(target=ns["ccv_say_text"], args=("Erstens.\n\n```\ncode\n```\n\nZweitens.", "de")); th.start(); th.join(10)
ok(said[s0:] == ["Erstens.", "Code – siehe Chat.", "Zweitens."], "Vorlesen am Lautsprecher: %s" % said[s0:])
ok(all("tools" not in r["body"] for r in cl.reqs) and len(cl.reqs) >= 4, "in keiner Anfrage «tools» (%d Anfragen)" % len(cl.reqs))
ok(T.KEY not in "".join(logs), "der Schlüssel nie im Protokoll")
RUN[0] = False
print("RESULT " + json.dumps(K.FEHLER))
'''


def teil_a(datei, tmp):
    print("A) im eigenen Prozess: QR-Karte, Frage → Antwort → Vorlesen, Unterbrechen (Taste, Klatschen), Alarm, Tschüss, Stille", flush=True)
    env = dict(K.env_for(tmp, os.path.join(tmp, "ahome")), KI_HIER=HIER, KI_TMP=tmp)
    p = subprocess.run([sys.executable, "-c", TEIL_A, datei], capture_output=True, text=True, env=env, cwd=tmp, timeout=900)
    print("\n".join(x for x in p.stdout.splitlines() if x.startswith("  ") or x.startswith("DEBUG")), flush=True)
    m = re.search(r"^RESULT (.*)$", p.stdout, re.M)
    if not m:
        FEHLER.append("Teil A abgebrochen"); print((p.stdout or "")[-2000:]); print((p.stderr or "")[-4000:]); return
    FEHLER.extend(json.loads(m.group(1)))


FAKE_ESPEAK = r'''#!%s
import sys, wave, struct, math
a = sys.argv[1:]
p = a[a.index("-w") + 1]
with wave.open(p, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000)
    w.writeframes(b"".join(struct.pack("<h", int(3000 * math.sin(i / 8.0))) for i in range(4000)))
'''


def teil_b(datei, tmp, browser, bilder):
    print("B) über HTTP" + (" + Browser 390 px / PC" if browser else ""), flush=True)
    import hashlib
    cl = Cloud()
    b_ = os.path.join(tmp, "bin"); os.makedirs(b_, exist_ok=True)
    with open(os.path.join(b_, "espeak-ng"), "w") as f:
        f.write(FAKE_ESPEAK % sys.executable)
    os.chmod(os.path.join(b_, "espeak-ng"), 0o755)
    cfg = {"blinki_cloud_on": False, "blinki_cloud_fmt": "anthropic", "blinki_cloud_url": cl.url, "blinki_cloud_model": "claude-test-1", "blinki_cloud_key": KEY,
           "claude_files_on": False, "claude_code_on": False, "claude_web_on": False, "claude_mem_on": False, "claude_info_on": False, "claude_cam_on": False, "claude_rec_on": False, "claude_remind_on": False, "claude_radio_on": False, "claude_ctl_on": False, "claude_log_on": False, "claude_alm_on": False, "claude_map_on": False, "claude_diag_on": False, "claude_pack_on": False, "claude_show_on": False, "claude_form_on": False, "claude_term_on": False, "claude_knowledge_on": False,
           "app_keys": [{"id": "abc123", "name": "test", "h": hashlib.sha256(("mw-appkey|" + APPKEY).encode()).hexdigest(), "scope": ""}]}
    p, base, op = K.start_mw(datei, tmp, "bcfg", cfg, model=True)
    try:
        api = lambda path, d=None, u="admin", pw=K.PW: K.http_api(op, base, path, d, u, pw)
        for u, pw in (("gast", "gast-pw-123"), ("kind", "kind-pw-123")):
            codes = [api(pa, d, u, pw)[0] for pa, d in (("/api/claude/voice", {"action": "start"}), ("/api/claude/say", {"job": "x"}), ("/api/claude/hush", {}))]
            ok(codes == [403] * 3, "%s: Sprache gesperrt %s" % (u, codes))
        import urllib.request as ur
        rq = ur.Request(base + "/api/claude/voice", data=b'{"action": "start"}', headers={"X-MoveEye-Key": APPKEY, "Content-Type": "application/json"})
        try:
            code = op.open(rq, timeout=20).status
        except ur.HTTPError as e:
            code = e.code
        ok(code == 403, "App-Schlüssel: keine Sitzung (%d)" % code)
        c, r = api("/api/claude/state")
        v = r["state"].get("voice") or {}
        ok(c == 200 and v.get("stt") and not v.get("on") and v.get("idle") == 60, "Zustand: Spracherkennung bereit, keine Sitzung")
        c, r = api("/api/claude/voice", {"action": "idle", "value": 5})
        c2, r2 = api("/api/claude/voice", {"action": "idle", "value": 90})
        ok(c == 400 and c2 == 200 and r2["voice"]["idle"] == 90, "Ende nach Stille einstellbar (20 – 600 s)")
        c, r = api("/api/claude/ask", {"q": "Bitte MARKDOWN zeigen"})
        jid = r["job"]["id"]
        sids, n, t0 = [], 0, time.time()
        while time.time() - t0 < 40:
            c, r = api("/api/claude/say", {"job": jid, "n": n})
            if not r.get("ok") or r.get("end"):
                break
            if r.get("wait"):
                time.sleep(0.2); continue
            sids.append(r["sid"]); n += 1
        ok(c == 200 and len(sids) >= 5, "Handy: Stück für Stück vorlesen, sobald die Antwort kommt (%d Stücke) %s" % (len(sids), r.get("error") or ""))
        code = 0
        if sids:
            try:
                x = op.open(ur.Request(base + "/api/ki/voice/%s.wav" % sids[0], headers={"Authorization": "Basic " + __import__("base64").b64encode(("admin:" + K.PW).encode()).decode()}), timeout=20)
                code, head = x.status, x.read(4)
            except ur.HTTPError as e:
                code, head = e.code, b""
        ok(code == 200 and head == b"RIFF", "das Stück ist eine WAV-Datei (%s)" % code)
        c, r = api("/api/claude/conv", {"action": "get", "id": api("/api/claude/state")[1]["state"]["convs"][0]["id"]})
        mi = len(r["conv"]["msgs"]) - 1
        c, r = api("/api/claude/say", {"cid": r["conv"]["id"], "mi": mi, "n": 0})
        ok(c == 200 and r.get("sid"), "🔊 eine gespeicherte Antwort vorlesen")
        if browser:
            teil_browser(base, cl, bilder)
    finally:
        p.terminate()
        try:
            p.wait(20)
        except subprocess.TimeoutExpired:
            p.kill()
        cl.httpd.shutdown()
    ok(all("tools" not in r["body"] for r in cl.reqs), "HTTP / Browser: in keiner Anfrage «tools»")


def teil_browser(base, cl, bilder):
    from playwright.sync_api import sync_playwright
    os.makedirs(bilder, exist_ok=True)
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=["--no-proxy-server", "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream", "--autoplay-policy=no-user-gesture-required"])
        for name, vp, mob in (("handy", {"width": 390, "height": 844}, True), ("pc", {"width": 1280, "height": 900}, False)):
            ctx = br.new_context(viewport=vp, device_scale_factor=2 if mob else 1, is_mobile=mob, has_touch=mob, color_scheme="dark",
                                 http_credentials={"username": "admin", "password": K.PW}, locale="de-CH", permissions=["microphone"])
            ctx.route(re.compile(r"^https?://(?!127\.0\.0\.1).*"), lambda r: r.abort())
            ctx.add_init_script("try{localStorage.setItem('mw-cc-top-open','1')}catch(e){}")   # 4.55: the upper block of the chat open (closed by default)
            pg = ctx.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto(base + "/claude", wait_until="domcontentloaded")
            pg.wait_for_function("() => document.getElementById('cc-chip-t').textContent.includes('Geht an')", timeout=30000)
            K.weg(pg)
            pg.wait_for_function("() => !document.getElementById('cc-mic').hidden", timeout=10000)
            ok(True, "%s: 🎙 im Chat (Spracherkennung bereit)" % name)
            opts = pg.evaluate("() => [...document.querySelectorAll('#cc-read option')].map(o => o.textContent)")
            ok(opts == ["aus", "Handy", "MoveEye-Lautsprecher"], "%s: Schalter «Antwort vorlesen»: %s" % (name, opts))
            pg.locator("#cc-new").click()
            pg.select_option("#cc-read", "phone")
            pg.locator("#cc-q").fill("Bitte MARKDOWN zeigen")
            pg.locator("#cc-go").click()
            pg.wait_for_function("() => (window.MWCC.played || 0) >= 3", timeout=40000)
            ok(True, "%s: Antwort wird am Handy Stück für Stück gespielt" % name)
            ok(pg.locator("#cc-hush").is_visible(), "%s: «🔇 Vorlesen stoppen» sichtbar, solange gelesen wird" % name)
            pg.wait_for_function("() => [...document.querySelectorAll('.cc-ai .cc-act button.cc-say')].length >= 1", timeout=30000)
            pg.evaluate("() => { const a = document.querySelectorAll('.cc-ai'); a[a.length - 1].scrollIntoView({block: 'start'}); }")
            pg.wait_for_timeout(300)
            pg.screenshot(path=os.path.join(bilder, "claude_sprache_%s_vorlesen.png" % name))
            pg.evaluate("() => { const b = document.getElementById('cc-hush'); if (b && b.offsetParent) b.click(); }")   # nur wenn noch sichtbar: das Vorlesen kann zwischen Prüfen und Klick enden (dann wartete der Klick 30 s auf einen versteckten Knopf)
            pg.select_option("#cc-read", "off")
            # 🎙 hold: Chromium's stand-in microphone (a beep) -> the stand-in whisper -> the question
            n0 = len(cl.reqs)
            box = pg.locator("#cc-mic").bounding_box()
            pg.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
            pg.mouse.down(); pg.wait_for_timeout(300)
            if mob:
                pg.screenshot(path=os.path.join(bilder, "claude_sprache_handy_mikrofon.png"))
            pg.wait_for_timeout(1500); pg.mouse.up()
            pg.wait_for_function("() => [...document.querySelectorAll('.cc-me')].some(e => e.textContent.includes('Wie laut ist die Sirene?'))", timeout=40000)
            pg.wait_for_function("() => [...document.querySelectorAll('.cc-ai .cc-act')].length >= 2", timeout=30000)
            b = cl.reqs[n0]["body"] if len(cl.reqs) > n0 else {}
            ok(b.get("messages", [{}])[-1].get("content") == "Wie laut ist die Sirene?" and "read aloud" in (b.get("system") or "") and "tools" not in b,
               "%s: 🎙 gedrückt halten → Frage an Claude (gesprochen: kurz antworten)" % name)
            # the card «Voice at the device»
            pg.evaluate("() => window.scrollTo(0, 0)")
            ok(pg.locator("#cc-vc").is_visible(), "%s: Karte «🎙 Sprache am Gerät»" % name)
            pg.locator("#cc-vc > summary").click(); pg.wait_for_timeout(300)
            vt = pg.locator("#cc-vc-go").inner_text() if pg.locator("#cc-vc-go").is_visible() else "(unsichtbar)"
            ok("Am Gerät zuhören" in vt, "%s: Knopf «Am Gerät zuhören»: %s" % (name, vt))
            pg.screenshot(path=os.path.join(bilder, "claude_sprache_%s_karte.png" % name))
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
    ap.add_argument("--bilder", default=os.path.join(tempfile.gettempdir(), "claude_sprache_bilder"))
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                               key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1])
    print("Chatten mit Claude per Sprache · " + os.path.basename(datei), flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_ccv_")
    try:
        if "a" in a.nur:
            teil_a(datei, tmp)
        if "b" in a.nur:
            teil_b(datei, tmp, a.browser, a.bilder)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("Chatten mit Claude per Sprache: " + ("OK" if not FEHLER else "%d FEHLER" % len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
