#!/usr/bin/env python3
"""Test «Claude als Gesicht» (Teil 639zzzzk_claude_zz_gesicht) – Ersatz-Cloud, nie das echte Internet, Browser Handy 390 × 844.

  - Umschalter 🙂 ⇄ 💬 im Chat-Kopf: Gesicht statt Nachrichten, gemerkt; Vorlesen mindestens «Handy», zurück wieder «aus».
  - alle 12 Ausdrücke zeichnen (verschieden), Antennen-Farben (hört zu, Alarm, schläft), prefers-reduced-motion ohne Wiegen.
  - Frage im Gesicht-Modus: Claude bekommt die Anweisung zur Markierung (nur dann), die Markierung (auch in Stücken) erscheint nie
    im Chat, im gespeicherten Gespräch, beim Vorlesen; der Ausdruck kommt an; Zustände «denkt» und «spricht» (Mund nach dem
    Pegel der WAV); Untertitel; Tippen aufs Gesicht zeigt die letzte Antwort.
  - keine JS-Fehler, kein Popup, keine waagrechte Bildlaufleiste. Bildschirmfotos mit --bilder ORDNER.

  python3 werkzeuge/claude_gesicht_test.py [--datei X.py] [--bilder ORDNER]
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
import claude_sprache_test as CS  # noqa: E402

FEHLER = K.FEHLER
ok = K.ok
MOODS = ["happy", "thinking", "worried", "surprised", "tired", "talking", "proud", "embarrassed", "laughing", "love", "sleeping", "confused"]


class Cloud:
    """Ersatz für Anthropic Messages (Stream): «MOOD=x» in der Frage -> Antwort mit «[face:x]», die Markierung in Stücken"""
    def __init__(self):
        self.reqs = []
        me = self

        class H(http.server.BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *x):
                pass

            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
                me.reqs.append(body)
                last = body.get("messages", [{}])[-1].get("content")
                q = last if isinstance(last, str) else " ".join(c.get("text") or "" for c in last if isinstance(c, dict))
                m = re.search(r"MOOD=(\w+)", q)
                parts = ["[fa", "ce:" + (m.group(1) if m else "happy"), "] ", "Hallo aus der Ersatz-Cloud.\n"] + \
                        ["Das ist Satz %d.\n" % k for k in range(1, 7)]
                self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.send_header("Transfer-Encoding", "chunked"); self.end_headers()

                def chunk(s):
                    b = s.encode(); self.wfile.write(b"%x\r\n%s\r\n" % (len(b), b)); self.wfile.flush()
                try:
                    for p in parts:
                        chunk("event: content_block_delta\ndata: " + json.dumps({"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": p}}) + "\n\n")
                        time.sleep(0.25)
                    chunk("event: message_delta\ndata: " + json.dumps({"type": "message_delta", "delta": {"stop_reason": "end_turn"}}) + "\n\n")
                    chunk("event: message_stop\ndata: {\"type\": \"message_stop\"}\n\n")
                    self.wfile.write(b"0\r\n\r\n"); self.wfile.flush()
                except (BrokenPipeError, ConnectionResetError):
                    pass
        self.httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.httpd.daemon_threads = True
        self.url = "http://127.0.0.1:%d/v1" % self.httpd.server_address[1]
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()


# the phone's voice: a stand-in that fires «boundary» (no real speech in the test)
SS_JS = r'''(() => {
  window.SpeechSynthesisUtterance = function (t) { this.text = t; this.lang = ""; this.volume = 1; this._l = {};
    this.addEventListener = (n, f) => { (this._l[n] = this._l[n] || []).push(f); }; };
  const SS = {speaking: false, pending: false, getVoices: () => [{lang: "de-CH", name: "Test"}], addEventListener() {}, cancel() {},
    speak(u) { const b = u._l.boundary || []; [60, 160, 260].forEach(ms => setTimeout(() => b.forEach(f => f({})), ms)); setTimeout(() => u.onend && u.onend({}), 400); }};
  Object.defineProperty(window, "speechSynthesis", {value: SS, configurable: true});
  window.__sts = []; setInterval(() => { try { const i = window.MWFACE.info(); window.__sts.push([i.st, i.mood, i.env, i.speak]); } catch (e) {} }, 60);
})();'''


def ctx_for(br, reduced=False):
    ctx = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True, color_scheme="dark",
                         http_credentials={"username": "admin", "password": K.PW}, locale="de-CH", reduced_motion="reduce" if reduced else "no-preference")
    ctx.route(re.compile(r"^https?://(?!127\.0\.0\.1).*"), lambda r: r.abort())
    ctx.add_init_script(SS_JS)
    pg = ctx.new_page(); errs, dialogs = [], []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("dialog", lambda d: (dialogs.append(d.message), d.dismiss()))
    return ctx, pg, errs, dialogs


def open_claude(pg, base):
    pg.goto(base + "/claude", wait_until="domcontentloaded")
    pg.wait_for_function("() => document.getElementById('cc-chip-t').textContent.includes('Geht an')", timeout=30000)
    K.weg(pg)


def ask(pg, q):
    pg.locator("#cc-q").fill(q)
    pg.locator("#cc-go").tap()
    pg.wait_for_function("() => document.getElementById('cc-go').classList.contains('stop')", timeout=20000)
    pg.wait_for_function("() => !document.getElementById('cc-go').classList.contains('stop')", timeout=60000)


def teil_b(datei, tmp, bilder):
    from playwright.sync_api import sync_playwright
    os.makedirs(bilder, exist_ok=True)
    cl = Cloud()
    b_ = os.path.join(tmp, "bin"); os.makedirs(b_, exist_ok=True)
    with open(os.path.join(b_, "espeak-ng"), "w") as f:
        f.write(CS.FAKE_ESPEAK % sys.executable)
    os.chmod(os.path.join(b_, "espeak-ng"), 0o755)
    cfg = {"blinki_cloud_on": False, "blinki_cloud_fmt": "anthropic", "blinki_cloud_url": cl.url, "blinki_cloud_model": "claude-test-1",
           "blinki_cloud_key": CS.KEY, "claude_files_on": False, "claude_code_on": False, "claude_web_on": False}
    p, base, op = K.start_mw(datei, tmp, "gcfg", cfg, model=True)
    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server", "--autoplay-policy=no-user-gesture-required"])
            ctx, pg, errs, dialogs = ctx_for(br)
            open_claude(pg, base)
            pg.locator("#cc-new").tap()
            fb = pg.locator("#cc-face-btn")
            ok(fb.is_visible() and pg.locator("#cc-face").is_hidden() and pg.locator("#cc-read").input_value() == "off",
               "Umschalter 🙂 sichtbar, ab Werk Chat, Vorlesen aus")
            fb.tap()
            pg.wait_for_selector("#cc-face", state="visible")
            ok(pg.evaluate("() => document.documentElement.classList.contains('cc-face-on')") and pg.locator("#cc-chat").is_hidden()
               and pg.locator("#cc-read").input_value() == "phone" and fb.inner_text().strip() == "💬" and "Chat" in (fb.get_attribute("aria-label") or ""),
               "🙂 -> Gesicht statt Chat, Vorlesen «Handy», Knopf 💬 «Chat zeigen» (%s)" % fb.get_attribute("aria-label"))
            # the 12 expressions
            seen = {}
            ok(pg.locator(".cc-tools").is_hidden() and pg.evaluate("() => document.getElementById('mf-btn').getBoundingClientRect().bottom") < 844 - 80,
               "Gesicht ganz sichtbar über der Eingabe-Leiste (Einstellungen im Chat)")
            pg.add_style_tag(content=".cc-in{visibility:hidden}")          # only for the pictures of the faces
            for m in MOODS:
                pg.evaluate("m => window.MWFACE.show(m)", m)
                pg.wait_for_function("m => document.getElementById('mf-svg').getAttribute('data-mood') === m", arg=m, timeout=3000)
                seen[m] = pg.evaluate("() => document.getElementById('mf-face').innerHTML")
                pg.locator("#mf-btn").screenshot(path=os.path.join(bilder, "gesicht_%02d_%s.png" % (MOODS.index(m) + 1, m)))
            ok(len(set(seen.values())) == 12 and all(len(v) > 80 for v in seen.values()), "12 Ausdrücke gezeichnet, alle verschieden")
            ok("mf-zz" in seen["sleeping"] and ">?<" in seen["confused"] and "ff7aa8" in seen["love"] and "ff7aa8" in seen["embarrassed"],
               "schläft mit zz, verwirrt mit ?, verliebt mit Herzaugen, verlegen mit Wangen")
            pg.add_style_tag(content=".cc-in{visibility:visible}")
            # antenna colours
            col = lambda: pg.evaluate("() => [document.getElementById('mf-svg').getAttribute('data-state'), document.getElementById('mf-ball').getAttribute('fill'), window.MWFACE.info().mood]")
            pg.evaluate("() => window.MWFACE.test({alarm: true})"); a = col()
            pg.evaluate("() => window.MWFACE.test({alarm: false, idle: 300000})"); s = col()
            pg.screenshot(path=os.path.join(bilder, "gesicht_schlaeft_390.png"))
            pg.evaluate("() => { window.MWFACE.test({idle: 0}); window.MWFACE.show('happy'); }"); li = col()
            ok(a[:2] == ["alarm", "#ff4d4d"] and s[0] == "sleep" and s[1] == "#7a8496" and s[2] == "sleeping" and li[:2] == ["listen", "#4fa3ff"],
               "Antenne: rot Alarm %s, grau schläft (Ausdruck schläft) %s, blau hört zu %s" % (a, s, li))
            st = pg.evaluate("() => fetch('/api/claude/state').then(r => r.json())")
            ok(st.get("state", {}).get("face") == {"alarm": False}, "Zustand nennt den Alarm für die rote Antenne: %s" % st.get("state", {}).get("face"))
            # a question in the face mode
            n0 = len(cl.reqs)
            pg.evaluate("() => { window.__sts = []; }")
            ask(pg, "MOOD=proud Wie war der Tag?")
            pg.wait_for_function("() => window.MWFACE.info().mood === 'proud'", timeout=20000)
            sysm = cl.reqs[n0].get("system") or ""
            ok("[face:happy]" in sysm and "plain spoken sentences" in sysm, "Claude bekommt die Anweisung zur Markierung (und kurz, gesprochen)")
            txt = pg.evaluate("() => [...document.querySelectorAll('#cc-chat .cc-ai .cc-md')].map(e => e.textContent).join('|')")
            ok(txt.startswith("Hallo aus der Ersatz-Cloud") and "[" not in txt and "face" not in txt, "Markierung nie im Chat: %r" % txt[:60])
            try:
                pg.wait_for_function("() => window.__sts.some(s => s[0] === 'talk' && s[2])", timeout=30000)
            except Exception:
                pass
            sts = pg.evaluate("() => window.__sts")
            ok(any(x[0] == "think" for x in sts) and any(x[0] == "think" and x[1] == "thinking" for x in sts), "gelb: denkt nach (Ausdruck nachdenklich)")
            ok(any(x[0] == "talk" for x in sts) and any(x[0] == "talk" and x[2] for x in sts), "grün: spricht, der Mund folgt dem Pegel der WAV")
            sub = pg.locator("#mf-sub")
            ok(sub.is_visible() and "Hallo aus der Ersatz-Cloud" in sub.inner_text(), "Untertitel zeigen die Antwort")
            pg.screenshot(path=os.path.join(bilder, "gesicht_antwort_390.png"))
            pg.locator("#mf-subbtn").tap()
            ok(sub.is_hidden() and pg.evaluate("() => localStorage.getItem('mw-cc-face-sub')") == "0", "📝 blendet die Untertitel aus (gemerkt)")
            pg.locator("#mf-subbtn").tap()
            pg.locator("#mf-btn").tap()
            pg.wait_for_selector("#mf-text", state="visible")
            ok("Das ist Satz 6." in pg.locator("#mf-text-b").inner_text() and "face" not in pg.locator("#mf-text-b").inner_text(), "Tippen aufs Gesicht: letzte Antwort als Text")
            pg.screenshot(path=os.path.join(bilder, "gesicht_letzte_antwort_390.png"))
            pg.locator("#mf-text-x").tap()
            ok(pg.locator("#mf-text").is_hidden(), "✕ schliesst die Antwort")
            cid = pg.evaluate("() => localStorage.getItem('mw-cc-cur')")
            code, j = K.http_api(op, base, "/api/claude/conv", {"action": "get", "id": cid})
            am = [m for m in (j.get("conv") or {}).get("msgs", []) if m.get("role") == "assistant"]
            ok(code == 200 and am and am[-1]["text"].startswith("Hallo") and am[-1].get("face") == "proud", "gespeichertes Gespräch ohne Markierung, mit Ausdruck")
            code, j = K.http_api(op, base, "/api/claude/say", {"cid": cid, "mi": len(j["conv"]["msgs"]) - 1, "where": "phone", "n": 0})
            ok("face" not in json.dumps(j) and "proud" not in json.dumps(j), "Vorlesen ohne Markierung: %s" % json.dumps(j)[:120])
            w = pg.evaluate("() => document.documentElement.scrollWidth")
            ok(w <= 390, "keine waagrechte Bildlaufleiste (%d)" % w)
            # back to the chat: no tag instruction
            pg.reload(wait_until="domcontentloaded")
            pg.wait_for_selector("#cc-face", state="visible")
            ok(True, "nach dem Neuladen wieder das Gesicht (gemerkt)")
            pg.locator("#cc-face-btn").tap()
            ok(pg.locator("#cc-face").is_hidden() and pg.locator("#cc-chat").is_visible() and pg.locator("#cc-read").input_value() == "off",
               "💬 -> wieder der Chat, Vorlesen wieder «aus»")
            n1 = len(cl.reqs)
            ask(pg, "MOOD=love Und jetzt?")
            ok("face:" not in (cl.reqs[n1].get("system") or ""), "im Chat-Modus keine Anweisung zur Markierung")
            last = pg.evaluate("() => { const a = document.querySelectorAll('#cc-chat .cc-ai .cc-md'); return a[a.length - 1].textContent; }")
            ok(last.startswith("Hallo") and "[" not in last, "eine Markierung im Chat-Modus wird trotzdem entfernt")
            pg.screenshot(path=os.path.join(bilder, "gesicht_zurueck_chat_390.png"))
            ok(not errs and not dialogs, "keine JS-Fehler, kein Popup %s %s" % (errs[:2], dialogs[:2]))
            ctx.close()
            # reduced motion
            ctx, pg, errs, dialogs = ctx_for(br, reduced=True)
            open_claude(pg, base)
            pg.locator("#cc-face-btn").tap()
            pg.wait_for_selector("#cc-face", state="visible", timeout=15000)
            an = pg.evaluate("() => getComputedStyle(document.getElementById('mf-body')).animationName")
            ok(an == "none" and not errs, "prefers-reduced-motion: kein Wiegen (%s) %s" % (an, errs[:2]))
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
    ap.add_argument("--bilder", default=os.path.join(tempfile.gettempdir(), "claude_gesicht_bilder"))
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                               key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1])
    print("Claude als Gesicht · " + os.path.basename(datei), flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_ccg_")
    try:
        teil_b(datei, tmp, a.bilder)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("Claude als Gesicht: " + ("OK" if not FEHLER else "%d FEHLER" % len(FEHLER)) + " · Bilder: " + a.bilder)
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
