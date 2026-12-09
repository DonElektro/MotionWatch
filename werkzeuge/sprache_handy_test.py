#!/usr/bin/env python3
"""Test Vorlesen am Handy (iPhone / Safari) und «Jetzt am Gerät zuhören (Test)» ohne Popup – Besitzer 03.12.2026 (MoveEye 4.37.0).

  A) im eigenen Prozess: «Jetzt am Gerät zuhören» zweimal -> statt «already running» sagt blinki_listen_busy(), WAS zuhört
     (Test der Seite / Gespräch mit Claude / mit Blinki …), in de / fr / it / rm / en; «⏹ Zuhören beenden» (blinki_listen_stop)
     beendet das Zuhören sofort; ein Gespräch mit Claude am Gerät wird dabei beendet. Ohne Stimme am Gerät schickt
     /api/claude/say bzw. /api/ki/say den Text des Stücks («plain»), damit das Handy ihn mit der eigenen Stimme liest.
  B) über HTTP + Browser (Chromium, Handy 390 × 844, Berührung): Safari-Regel nachgestellt – ein Audio-Element darf nur
     spielen, wenn es einmal in einem Tippen gestartet wurde (Init-Skript; Chromium selbst ohne Sperre, WebKit fehlt hier).
       /claude «Antwort vorlesen: Handy»: Senden tippen -> die Antwort wird nach dem fetch abgespielt (Element im Tippen frei).
       Strenger (Freischalten klappt nicht): «🔊 Antwort anhören» erscheint an der Nachricht, ein Tippen spielt sie.
       Ohne Stimme am Gerät: die Stimme des Handys (speechSynthesis, Ersatz) liest.
       /blinki: «🔊 Antworten vorlesen» spielt nach dem Tippen; «Jetzt am Gerät zuhören (Test)» ohne alert(), die Meldung steht
       neben dem Knopf (bei «läuft schon» mit «⏹ Zuhören beenden»); der Knopf heisst «Schlüssel entfernen» statt «Clear».
     Keine JS-Fehler, kein Popup, keine waagrechte Bildlaufleiste. --bilder ORDNER.

  python3 werkzeuge/sprache_handy_test.py [--datei X.py] [--nur a,b] [--bilder ORDNER]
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
import claude_sprache_test as CS  # noqa: E402

FEHLER = K.FEHLER
ok = K.ok

TEIL_A = r'''
import json, os, sys, time
sys.path.insert(0, os.environ["KI_HIER"])
import ki_test as K
src = open(sys.argv[1], encoding="utf-8").read()
i = src.rfind('\nif __name__ == "__main__":')
ns = {"__name__": "mw_sph_a", "__file__": os.path.abspath(sys.argv[1])}
exec(compile(src[:i], sys.argv[1], "exec"), ns)
ok = K.ok
C, LI, CCV, SOUND = ns["CFG"], ns["LISTEN"], ns["CCV"], ns["SOUND"]
C.update(lang="de", audio_in="hw:1", blinki_clap=False, clap_on=False)
class A_: mute_until = 0.0; sim_t = 0.0
ns["AUDIO"] = A_()
ns["WAKE"]["state"] = "off"
ns["blinki_stt_engine"] = lambda: ("whisper", "x")
ns["sound_play"] = lambda *a, **k: None
def wait(f, s):
    t = time.time()
    while time.time() - t < s:
        if f(): return True
        time.sleep(0.05)
    return False
r1 = ns["blinki_listen"]("web test")
ok(r1 == (True, "") and LI["on"], "«Jetzt am Gerät zuhören (Test)»: hört zu %s" % (r1,))
r2 = ns["blinki_listen"]("web test")
ok(r2[0] is False and r2[1] == "already running", "zweimal: der Kern meldet «already running» %s" % (r2,))
b = ns["blinki_listen_busy"]("de")
ok(b and b["why"] == "web test" and "den Test auf dieser Seite" in b["text"] and "hört zu" in b["text"] and "beenden" in b["text"],
   "statt «läuft schon»: was zuhört und wie man es beendet: %s" % (b and b["text"]))
for L, w in (("fr", "le test de cette page"), ("it", "il test di questa pagina"), ("rm", "il test da questa pagina"), ("en", "the test from this page")):
    x = ns["blinki_listen_busy"](L)["text"]
    ok(w in x and "%s" not in x, "Meldung auf %s: %s" % (L, x))
t0 = time.time()
ok(ns["blinki_listen_stop"]("test") and wait(lambda: not LI["on"], 2), "«⏹ Zuhören beenden» beendet das Zuhören (%.1f s)" % (time.time() - t0))
ok(ns["blinki_listen_busy"]("de") is None, "danach hört nichts mehr zu")
r3 = ns["blinki_listen"]("web test")
ok(r3[0] and not LI["stop"], "danach geht der Test wieder (der Stopp bleibt nicht hängen)")
ns["blinki_listen_stop"]("test"); wait(lambda: not LI["on"], 2)
# a conversation with Claude at the device: the page names it, the stop ends it
CCV["on"] = True
b = ns["blinki_listen_busy"]("de")
ok(b and b["why"] == "claude" and "Sprach-Gespräch mit Claude" in b["text"], "Gespräch mit Claude: %s" % (b and b["text"]))
ended = []
ns["claude_voice_end"] = lambda why="button": (ended.append(why), CCV.update(on=False))[0] is None or True
ok(ns["blinki_listen_stop"]("page") and ended == ["page"] and not CCV["on"], "«⏹ Zuhören beenden» beendet das Gespräch mit Claude")
# no voice on the device: the phone gets the plain text of the piece
ns["tts_make"] = lambda text, L, path: (False, "no voice")
okk, err, x = ns["ccv_phone_piece"]("Erster Satz.\n\nZweiter Satz.", True, 0, "de")
ok(okk is False and x.get("plain") == "Erster Satz." and x.get("more") is True, "Claude ohne Stimme am Gerät: Text für das Handy %s" % (x,))
j = {"id": "abc", "text": "Hallo du. Wie geht es?", "lang": "de", "state": "done"}
ns["BLINKI"]["jobs"]["abc"] = j
okk, err, x = ns["blinki_say"]("abc", "browser", 0, "de")
ok(okk is False and x.get("plain") and "plain" in x, "Blinki ohne Stimme am Gerät: Text für das Handy %s" % (x,))
DEW = ns["_BKFRAG_DE"]
ok(DEW.get("Remove the key") == "Schlüssel entfernen" and all(DEW.get(k) for k in ("Stop listening", "Listen to the answer", "Listening stopped.")),
   "neue Texte stehen im Deutsch der Seite /blinki")
ok(all(ns["_CC_DE"].get(k) for k in ("Listen to the answer", "The phone blocked the sound - tap «Listen to the answer».")), "… und der Seite /claude")
print("RESULT " + json.dumps(K.FEHLER))
'''


def teil_a(datei, tmp):
    print("A) im eigenen Prozess: «läuft schon» verständlich, beenden, Text für die Handy-Stimme", flush=True)
    env = dict(K.env_for(tmp, os.path.join(tmp, "ahome")), KI_HIER=HIER, KI_TMP=tmp)
    p = subprocess.run([sys.executable, "-c", TEIL_A, datei], capture_output=True, text=True, env=env, cwd=tmp, timeout=600)
    print("\n".join(x for x in p.stdout.splitlines() if x.startswith("  ")), flush=True)
    m = re.search(r"^RESULT (.*)$", p.stdout, re.M)
    if not m:
        FEHLER.append("Teil A abgebrochen"); print((p.stdout or "")[-2000:]); print((p.stderr or "")[-4000:]); return
    FEHLER.extend(json.loads(m.group(1)))


# Safari's rule, nachgestellt: play() only in a tap, or on an element that once started in a tap ("ios"); "noauto": the unlock with
# the short silence does not count (worst case) - then only «🔊 Listen to the answer» helps. speechSynthesis: a stand-in.
IOS_JS = r'''(() => {
  const MODE = %s;
  let G = false; const on = () => { G = true; setTimeout(() => { G = false; }, 0); };
  ["touchend", "click", "keydown", "pointerup"].forEach(e => window.addEventListener(e, on, true));
  window.__ev = []; ["touchstart", "touchend", "click"].forEach(e => window.addEventListener(e, ev => window.__ev.push([e, (ev.target && ev.target.className) || "", Math.round(performance.now())]), true));
  const P = HTMLMediaElement.prototype.play; window.__plays = [];
  HTMLMediaElement.prototype.play = function () {
    const data = /^data:/.test(this.src || ""), mark = G && (MODE === "ios" || !data), okp = mark || this.__ok;
    window.__plays.push({data: data, ok: !!okp, tap: G, t: Math.round(performance.now()), src: data ? "data" : (this.src || "").slice(-12)});
    if (!okp) return Promise.reject(new DOMException("test: like iPhone Safari", "NotAllowedError"));
    if (mark) this.__ok = true;
    return P.call(this);
  };
  // Web Audio (ab 4.55.0 spielt die Antwort darüber, Auftrag «Roboter-Stimme flüssiger»): dieselbe Safari-Regel - der AudioContext läuft
  // nur, wenn er in einem Tippen entsteht oder resume() in einem Tippen kommt ("noauto": auch das zählt nicht, schlimmster Fall);
  // jedes gestartete Stück steht in __plays wie ein Element-play (ok = der Kontext war wirklich frei)
  const AC = window.AudioContext || window.webkitAudioContext;
  if (AC) {
    class SafariAC extends AC {
      constructor(...a) { super(...a); this.__run = G && MODE === "ios"; if (!this.__run) { const p = super.suspend(); if (p && p.catch) p.catch(() => {}); } }
      get state() { return this.__run ? super.state : "suspended"; }
      resume() { if (G && MODE === "ios") { this.__run = true; return super.resume(); } return Promise.resolve(); }
    }
    window.AudioContext = SafariAC; if (window.webkitAudioContext) window.webkitAudioContext = SafariAC;
    const ST = AudioBufferSourceNode.prototype.start;
    AudioBufferSourceNode.prototype.start = function (...a) {
      if (this.buffer && this.buffer.length > 1)
        window.__plays.push({data: false, ok: this.context.state === "running", tap: G, t: Math.round(performance.now()), src: "webaudio"});
      return ST.apply(this, a);
    };
  }
  const said = window.__said = [];
  window.SpeechSynthesisUtterance = function (t) { this.text = t; this.lang = ""; this.volume = 1; };
  const SS = {speaking: false, pending: false, getVoices: () => [{lang: "de-CH", name: "Test"}], addEventListener() {}, cancel() {},
    speak(u) { if (String(u.text).trim()) said.push(u.text); setTimeout(() => u.onend && u.onend({}), 30); }};
  Object.defineProperty(window, "speechSynthesis", {value: SS, configurable: true});
})();'''


def ctx_for(br, mode):
    ctx = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True, color_scheme="dark",
                         http_credentials={"username": "admin", "password": K.PW}, locale="de-CH")
    ctx.route(re.compile(r"^https?://(?!127\.0\.0\.1).*"), lambda r: r.abort())
    ctx.add_init_script("try{localStorage.setItem('mw-cc-top-open','1')}catch(e){}")   # 4.55: the upper block of the chat open (closed by default)
    ctx.add_init_script(IOS_JS % json.dumps(mode))
    pg = ctx.new_page(); errs, dialogs = [], []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("dialog", lambda d: (dialogs.append(d.message), d.dismiss()))
    pg.net = []                                     # for the report when it stays silent: failed requests, console, say / WAV answers
    pg.on("requestfailed", lambda r: pg.net.append(("FAILED", r.url[-30:], r.failure, round(time.time() % 1000, 2))))
    pg.on("console", lambda m: pg.net.append(("CONSOLE", m.type, m.text[:200], round(time.time() % 1000, 2))))
    pg.on("response", lambda r: pg.net.append(("RESP", r.url[-30:], r.status, round(time.time() % 1000, 2))) if "/say" in r.url or ".wav" in r.url else None)
    return ctx, pg, errs, dialogs


def claude_ask(pg, q):
    pg.goto(pg.base + "/claude", wait_until="domcontentloaded")
    pg.wait_for_function("() => document.getElementById('cc-chip-t').textContent.includes('Geht an')", timeout=30000)
    K.weg(pg)
    pg.evaluate("() => { localStorage.setItem('mw-cc-read', 'phone'); }")
    pg.locator("#cc-new").tap()
    pg.select_option("#cc-read", "phone")
    pg.locator("#cc-q").fill(q)
    pg.locator("#cc-go").tap()


def teil_b(datei, tmp, bilder):
    print("B) über HTTP + Browser (Handy 390 px, Safari-Regel nachgestellt)", flush=True)
    from playwright.sync_api import sync_playwright
    os.makedirs(bilder, exist_ok=True)
    cl = CS.Cloud()
    b_ = os.path.join(tmp, "bin"); os.makedirs(b_, exist_ok=True)
    with open(os.path.join(b_, "espeak-ng"), "w") as f:
        f.write(CS.FAKE_ESPEAK % sys.executable)
    os.chmod(os.path.join(b_, "espeak-ng"), 0o755)
    cfg = {"blinki_cloud_on": False, "blinki_cloud_fmt": "anthropic", "blinki_cloud_url": cl.url, "blinki_cloud_model": "claude-test-1",
           "blinki_cloud_key": CS.KEY, "claude_files_on": False, "claude_code_on": False}
    p, base, op = K.start_mw(datei, tmp, "bcfg", cfg, model=True)
    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server", "--autoplay-policy=no-user-gesture-required"])
            # 1) Safari: the element unlocked by the tap on «send» plays the answer after the fetch
            ctx, pg, errs, dialogs = ctx_for(br, "ios"); pg.base = base
            claude_ask(pg, "Bitte SAETZE vorlesen")
            pg.wait_for_function("() => (window.MWCC.played || 0) >= 2", timeout=40000)
            pl = pg.evaluate("() => window.__plays")
            ok(any(x["tap"] and x["data"] for x in pl) and any(not x["tap"] and not x["data"] and x["ok"] for x in pl),
               "/claude: Senden tippen schaltet frei, die Antwort spielt danach (nach dem fetch) %s" % pl[:4])
            ok(pg.locator(".cc-listen").count() == 0, "/claude: kein «Antwort anhören» nötig")
            pg.screenshot(path=os.path.join(bilder, "sprache_handy_claude_vorlesen.png"))
            pg.wait_for_selector(".cc-ai .cc-act", timeout=40000)            # the answer is complete (one job at a time)
            pg.evaluate("() => { const b = document.getElementById('cc-hush'); if (b && b.offsetParent) b.click(); }")   # nur wenn noch sichtbar: das Vorlesen kann zwischen Prüfen und Klick enden (dann wartete der Klick 30 s auf einen versteckten Knopf)
            ok(not errs and not dialogs, "/claude: keine JS-Fehler, kein Popup %s %s" % (errs[:2], dialogs[:2]))
            ctx.close()
            # 2) worst case: unlocking does not count -> «🔊 Listen to the answer» at the message, a tap plays it
            ctx, pg, errs, dialogs = ctx_for(br, "noauto"); pg.base = base
            claude_ask(pg, "Bitte SAETZE vorlesen")
            try:
                pg.wait_for_selector(".cc-ai .cc-listen", timeout=40000)
            except Exception:
                print("DEBUG", pg.evaluate("() => [window.__plays, window.MWCC.played, window.MWCC.blocked, document.getElementById('cc-hint').textContent, window.MWVoice.st]")); raise
            ok("Antwort anhören" in pg.locator(".cc-listen").inner_text() and "gesperrt" in pg.locator("#cc-hint").inner_text(),
               "/claude gesperrt: Knopf «🔊 Antwort anhören» an der Nachricht und Hinweis: %s" % pg.locator("#cc-hint").inner_text())
            pg.locator(".cc-listen").scroll_into_view_if_needed()
            pg.screenshot(path=os.path.join(bilder, "sprache_handy_claude_gesperrt.png"))
            pg.locator(".cc-listen").tap()
            try:
                pg.wait_for_function("() => (window.MWCC.played || 0) >= 2", timeout=40000)
            except Exception:                        # rare on main (4.39.x): what the page did after the tap, for the cause
                print("ZUSTAND", pg.evaluate("() => [window.__plays.filter(x => !x.data), window.__ev.slice(-8), window.MWCC.played, window.MWCC.blocked, window.MWCC.spoken, "
                      "window.MWVoice.st, document.querySelectorAll('.cc-listen').length, !!document.querySelector('.cc-ai .cc-act'), document.getElementById('cc-hint').textContent, "
                      "Math.round(performance.now())]"))
                print("NETZ", pg.net[-40:])
                print("SERVER", open(os.path.join(tmp, "bcfg.log"), errors="replace").read()[-4000:])
                raise
            ok(pg.locator(".cc-listen").count() == 0, "/claude gesperrt: ein Tippen spielt die Antwort (%d Stücke)" % pg.evaluate("() => window.MWCC.played"))
            pg.wait_for_selector(".cc-ai .cc-act", timeout=40000)
            ok(not errs and not dialogs, "/claude gesperrt: keine JS-Fehler, kein Popup %s %s" % (errs[:2], dialogs[:2]))
            ctx.close()
            # 3) no voice on the device: the phone's own voice reads the plain pieces
            ctx, pg, errs, dialogs = ctx_for(br, "ios"); pg.base = base
            pg.route(re.compile(r".*/api/claude/say$"), lambda r: r.fulfill(status=400, content_type="application/json", body=json.dumps(
                {"ok": False, "error": "keine Stimme", "plain": "Hallo vom Handy.", "more": False} if json.loads(r.request.post_data or "{}").get("n", 0) == 0
                else {"ok": True, "end": True})))
            claude_ask(pg, "Hallo")
            pg.wait_for_function("() => (window.MWCC.spoken || 0) >= 1", timeout=40000)
            pg.wait_for_selector(".cc-ai .cc-act", timeout=40000)
            ok(pg.evaluate("() => window.__said") == ["Hallo vom Handy."], "/claude ohne Stimme am Gerät: die Handy-Stimme liest %s" % pg.evaluate("() => window.__said"))
            ok(not errs and not dialogs, "/claude Handy-Stimme: keine JS-Fehler %s" % errs[:2])
            ctx.close()
            # 4) /blinki: reading aloud after the tap; the speech test inline, «Remove the key»
            ctx, pg, errs, dialogs = ctx_for(br, "ios"); pg.base = base
            pg.goto(base + "/blinki", wait_until="domcontentloaded")
            pg.evaluate("() => { localStorage.setItem('mw-bk-read', '1'); localStorage.setItem('mw-bk-adm', '1'); }")
            pg.reload(wait_until="domcontentloaded")
            pg.wait_for_function("() => document.getElementById('bk-chip-t').textContent.length > 2", timeout=30000)
            K.weg(pg)
            pg.locator("#bk-q").fill("Wie laut ist die Sirene?")
            pg.locator("#bk-go").tap()
            pg.wait_for_function("() => window.MWVoice.st.played >= 1", timeout=60000)
            ok(True, "/blinki: «Antworten vorlesen» spielt nach dem Tippen (%d)" % pg.evaluate("() => window.MWVoice.st.played"))
            pg.wait_for_selector("#bk-set", state="attached")
            ok(pg.locator("#bk-set button", has_text="Schlüssel entfernen").count() == 1 and pg.locator("#bk-set button", has_text=re.compile(r"^Clear$")).count() == 0,
               "/blinki: «Schlüssel entfernen» statt «Clear»")
            lb = pg.locator("#bk-set button", has_text="Jetzt am Gerät zuhören")
            ok(lb.count() == 1, "/blinki: Knopf «🎙 Jetzt am Gerät zuhören (Test)»")
            if lb.count():
                lb.scroll_into_view_if_needed(); lb.tap()
                pg.wait_for_selector("#bk-sp-msg", timeout=10000)
                msg = pg.locator("#bk-sp-msg").inner_text()
                ok(not dialogs and pg.locator("#bk-sp-msg").is_visible() and "Mikrofon" in msg and "not now" not in msg,
                   "/blinki: Meldung des Tests neben dem Knopf (ohne Mikrofon: verständlich), kein Popup: %s" % msg)
                # «already running» (the server can not listen here: no microphone) - the answer of a busy device, then stop
                pg.route(re.compile(r".*/api/ki/speech$"), lambda r: r.fulfill(status=409 if json.loads(r.request.post_data or "{}").get("action") == "listen" else 200,
                         content_type="application/json", body=json.dumps({"ok": False, "busy": {"why": "claude"}, "error": "MoveEye hört am Gerät schon zu – gestartet durch "
                         "ein Sprach-Gespräch mit Claude (gerade: hört zu). Es hört nach kurzer Stille von selbst auf – oder hier beenden."}
                         if json.loads(r.request.post_data or "{}").get("action") == "listen" else {"ok": True})))
                pg.locator("#bk-set button", has_text="Jetzt am Gerät zuhören").tap()
                pg.wait_for_selector("#bk-sp-stop", timeout=10000)
                msg = pg.locator("#bk-sp-msg").inner_text()
                ok("Gespräch mit Claude" in msg and "Zuhören beenden" in msg and not dialogs, "/blinki «läuft schon»: was läuft + «⏹ Zuhören beenden»: %s" % msg.replace("\n", " · "))
                pg.locator("#bk-sp-msg").scroll_into_view_if_needed()
                pg.screenshot(path=os.path.join(bilder, "sprache_handy_blinki_laeuft_schon.png"))
                pg.locator("#bk-sp-stop").tap()
                pg.wait_for_function("() => ((document.getElementById('bk-sp-msg') || {}).textContent || '').includes('Zuhören beendet')", timeout=10000)
                ok(True, "/blinki: «⏹ Zuhören beenden» -> «Zuhören beendet.»")
            w = pg.evaluate("() => document.documentElement.scrollWidth")
            ok(w <= 390, "/blinki: keine waagrechte Bildlaufleiste (%d)" % w)
            ok(not errs and not dialogs, "/blinki: keine JS-Fehler, kein Popup %s %s" % (errs[:2], dialogs[:2]))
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
    ap.add_argument("--nur", default="a,b")
    ap.add_argument("--bilder", default=os.path.join(tempfile.gettempdir(), "sprache_handy_bilder"))
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                               key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1])
    print("Vorlesen am Handy / Zuhören ohne Popup · " + os.path.basename(datei), flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_sph_")
    try:
        if "a" in a.nur:
            teil_a(datei, tmp)
        if "b" in a.nur:
            teil_b(datei, tmp, a.bilder)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("Vorlesen am Handy: " + ("OK" if not FEHLER else "%d FEHLER" % len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
