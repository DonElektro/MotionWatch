#!/usr/bin/env python3
"""Test «Chatten mit Claude» im Vollbild, ohne Auto-Blättern, mit Live-Vorschau (Teil 639zzzzk_claude_chat / _seite) – ohne echten
Cloud-Dienst, ohne Internet. Ein eigener Ersatz-Cloud-Dienst (Anthropic Messages, Stream) schickt Markdown, eine nackte Adresse, ein
SVG über das Datei-Werkzeug (backpack_write, input_json_delta in Stücken), ein SVG / HTML als ```-Block und eine lange Antwort.

  A) über HTTP: /claude/voll und /claude/voll.webmanifest nur für den Administrator (Gast, Kind, App-Schlüssel: 403); die Seite
     zeigt auf das eigene Manifest (start_url /claude/voll); Mehr: «Chatten mit Claude» in «Unterwegs» direkt nach «Wetter» (Reihenfolge Besitzer 20.12.2026).
  B) --browser: Handy hoch 390 × 844, Handy quer 844 × 390, PC 1280 × 900: ⛶ blendet Kopf / Menüleisten aus, der Chat füllt den
     Bildschirm (Kopf des Chats oben, Eingabe unten, keine waagrechte Bildlaufleiste), Frage und Antwort gehen im Vollbild,
     × / ⛶ / Esc zurück, Neuladen bleibt im Vollbild; /claude/voll startet im Vollbild, × führt zu /claude; Mehr-Zeile in
     «Unterwegs» nach «Wetter»; keine JS-Fehler. Kein Auto-Blättern: nur das eigene Senden springt ans Ende, «↓ Neue Antwort»
     solange unten Neues ist (auch im Vollbild). 👁 Live-Vorschau: das SVG wächst Stück für Stück (Werkzeug und ```svg), am Ende
     das fertige Bild, nur als <img> aus einem Blob (kein Skript), HTML nur im iframe sandbox="", 👁 aus = gemerkt. Eingabe
     (Besitzer 08.12.2026): Textzeile in voller Breite über der Knopfreihe 📎 🎙 🙂 👁 ⛶ … ➤, wächst bis 5 Zeilen, dann blättert sie;
     ⛶ unten schaltet Vollbild; über der iPhone-Tastatur (visualViewport); Roboter (Gesicht-Modus) gleich. --bilder ORDNER.

  python3 werkzeuge/claude_vollbild_test.py [--datei X.py] [--browser] [--bilder ORDNER]
"""
import argparse
import base64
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
import urllib.error
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import ki_test as K  # noqa: E402
import claude_chat_test as C  # noqa: E402

FEHLER = K.FEHLER
ok = K.ok
SVG = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" width="200" height="200" onload="window.__svgx=1">'
       '<rect x="0" y="0" width="200" height="200" fill="#cfe8ff"/><rect x="92" y="120" width="16" height="70" fill="#7a4b22"/>'
       + "".join('<circle cx="%d" cy="%d" r="9" fill="#2a8f3a"/>' % (100 + (k % 9 - 4) * 11, 40 + (k // 9) * 16) for k in range(45))
       + '<script>window.__svgx=2</script><text x="10" y="195" font-size="14">Baum &amp; Wald</text></svg>')
LANG = "".join("Zeile %d: ein langer Satz, damit die Antwort weit nach unten reicht.\n\n" % k for k in range(90))


class Cloud:
    """a stand-in for the cloud service (Anthropic Messages, always with a stream); a plan per question"""
    def __init__(self):
        self.reqs = []
        me = self

        class H(http.server.BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *x):
                pass

            def do_POST(self):
                raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
                body = json.loads(raw or b"{}")
                me.reqs.append({"path": self.path, "raw": raw, "body": body})
                msgs = body.get("messages") or []
                qi = max([k for k, m in enumerate(msgs) if m.get("role") == "user" and isinstance(m.get("content"), str)] or [0])
                q = str(msgs[qi].get("content") if msgs else "")
                rnd = sum(1 for m in msgs[qi + 1:] if m.get("role") == "assistant")
                if "SVGWERKZEUG" in q:
                    plan = [("text", "Ich zeichne einen Baum.", 0.01), ("tool", "backpack_write", {"path": "baum.svg", "content": SVG}, 24, 0.05)] if rnd == 0 \
                        else [("text", "Fertig: baum.svg", 0.01)]
                elif "SVGTEXT" in q:
                    plan = [("text", "Hier der Baum:\n\n```svg\n" + SVG + "\n```\n\nEnde.", 0.04, 16)]
                elif "HTMLTEXT" in q:
                    plan = [("text", "So:\n\n```html\n<!doctype html><html><body><h1 id=\"h\">Hallo Seite</h1><script>parent.__h=1</script></body></html>\n```\n", 0.02, 12)]
                elif "LANGSAM" in q:
                    plan = [("text", LANG, 0.03, 30)]
                elif "MARKDOWN" in q:
                    plan = [("text", C.MARKDOWN, 0.005)]
                elif "NACKT" in q:
                    plan = [("text", "Siehe https://example.org/nackt/seite und **https://example.org/fett** fertig.", 0.005)]
                else:
                    plan = [("text", "Hallo.", 0.01)]
                self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.send_header("Transfer-Encoding", "chunked"); self.end_headers()

                def ev(d):
                    b = ("event: %s\ndata: %s\n\n" % (d["type"], json.dumps(d))).encode(); self.wfile.write(b"%x\r\n%s\r\n" % (len(b), b)); self.wfile.flush()
                try:
                    ev({"type": "message_start", "message": {"id": "m"}})
                    stop = "end_turn"
                    for i, it in enumerate(plan):
                        if it[0] == "text":
                            ev({"type": "content_block_start", "index": i, "content_block": {"type": "text", "text": ""}})
                            n = it[3] if len(it) > 3 else 7
                            for k in range(0, len(it[1]), n):
                                ev({"type": "content_block_delta", "index": i, "delta": {"type": "text_delta", "text": it[1][k:k + n]}}); time.sleep(it[2])
                        else:
                            ev({"type": "content_block_start", "index": i, "content_block": {"type": "tool_use", "id": "toolu_%d" % i, "name": it[1], "input": {}}})
                            js = json.dumps(it[2])
                            for k in range(0, len(js), it[3]):
                                ev({"type": "content_block_delta", "index": i, "delta": {"type": "input_json_delta", "partial_json": js[k:k + it[3]]}}); time.sleep(it[4])
                            stop = "tool_use"
                        ev({"type": "content_block_stop", "index": i})
                    ev({"type": "message_delta", "delta": {"stop_reason": stop}})
                    ev({"type": "message_stop"})
                    self.wfile.write(b"0\r\n\r\n"); self.wfile.flush()
                except (BrokenPipeError, ConnectionResetError):
                    pass
        self.httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.httpd.daemon_threads = True
        self.url = "http://127.0.0.1:%d/v1" % self.httpd.server_address[1]
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()


def start(datei, tmp, cl):
    import hashlib
    cfg = {"blinki_cloud_on": False, "blinki_cloud_fmt": "anthropic", "blinki_cloud_url": cl.url, "blinki_cloud_model": "claude-test-1",
           "blinki_cloud_key": C.KEY, "claude_files_on": True, "tausch_on": True, "claude_code_on": False, "claude_web_on": False,
           "app_keys": [{"id": "abc123", "name": "test", "h": hashlib.sha256(("mw-appkey|" + C.APPKEY).encode()).hexdigest(), "scope": ""}]}
    return K.start_mw(datei, tmp, "ccvfg", cfg, model=False)


def raw(op, base, path, user="admin", pw=K.PW, headers=None):
    h = dict(headers or {})
    if user:
        h["Authorization"] = "Basic " + base64.b64encode((user + ":" + pw).encode()).decode()
    try:
        with op.open(urllib.request.Request(base + path, headers=h), timeout=60) as x:
            return x.status, x.read().decode("utf-8", "replace"), x.headers.get("Content-Type") or ""
    except urllib.error.HTTPError as e:
        return e.code, (e.read() or b"").decode("utf-8", "replace"), ""


def teil_a(op, base):
    print("A) über HTTP: Adresse /claude/voll, Manifest, Rechte, Mehr", flush=True)
    c, html, _ct = raw(op, base, "/claude/voll")
    ok(c == 200 and 'id="cc-full-in"' in html and 'id="cc-full-x"' in html, "Administrator: /claude/voll (%d)" % c)
    ok('href="/claude/voll.webmanifest" crossorigin="use-credentials"' in html and 'href="/manifest.webmanifest"' not in html,
       "/claude/voll: eigenes Manifest für den Home-Bildschirm")
    ok('apple-mobile-web-app-title" content="Claude"' in html, "/claude/voll: Name auf dem iPhone-Home-Bildschirm «Claude»")
    c, txt, ct = raw(op, base, "/claude/voll.webmanifest")
    m = json.loads(txt) if c == 200 else {}
    ok(c == 200 and "manifest" in ct and m.get("start_url") == "/claude/voll" and m.get("display") == "standalone" and m.get("icons"),
       "Manifest: start_url /claude/voll, standalone, Symbole (%d %s)" % (c, m.get("start_url")))
    c, html2, _ct = raw(op, base, "/claude")
    ok(c == 200 and 'href="/manifest.webmanifest"' in html2 and 'id="cc-full-in"' in html2 and 'id="cc-full"' not in html2, "/claude: ⛶-Knopf unten (oben keiner mehr), normales Manifest")
    for who, pw in (("gast", "gast-pw-123"), ("kind", "kind-pw-123")):
        for p in ("/claude/voll", "/claude/voll.webmanifest"):
            c, _t, _ct = raw(op, base, p, who, pw)
            ok(c in (401, 403), "%s: %s gesperrt (%d)" % (who, p, c))
    for p in ("/claude/voll", "/claude/voll.webmanifest"):
        c, _t, _ct = raw(op, base, p, user="", headers={"X-MoveEye-Key": C.APPKEY})
        ok(c in (401, 403), "App-Schlüssel: %s gesperrt (%d)" % (p, c))
        c, _t, _ct = raw(op, base, p, user="")
        ok(c == 401, "ohne Anmeldung: %s gesperrt (%d)" % (p, c))
    c, more, _ct = raw(op, base, "/more")
    sec = re.search(r'<section class="mg mg-travel">(.*?)</section>', more, re.S)
    ids = re.findall(r'<a class="mi"[^>]*\bhref="([^"]+)"', sec.group(1)) if sec else []
    ok("/wetter" in ids and "/claude" in ids and ids.index("/claude") == ids.index("/wetter") + 1,   # Besitzer 20.12.2026: neue Reihenfolge
       "Mehr: «Chatten mit Claude» in «Unterwegs» direkt nach «Wetter» %s" % ids)
    hl = re.search(r'<section class="mg mg-help">(.*?)</section>', more, re.S)
    dv = re.search(r'<section class="mg mg-device">(.*?)</section>', more, re.S)
    ok(hl and dv and 'href="/claude"' not in hl.group(1) and 'href="/claude"' not in dv.group(1), "Mehr: nicht mehr unter «Hilfe & Drucken» / «Gerät»")


def zustand(pg):
    return pg.evaluate("""() => { const v = e => !!e && getComputedStyle(e).display !== 'none' && e.getBoundingClientRect().height > 0;
        const top = document.querySelector('.cc-top').getBoundingClientRect(), inp = document.querySelector('.cc-in').getBoundingClientRect();
        return {full: document.documentElement.classList.contains('cc-full'), hdr: v(document.querySelector('header')), back: v(document.getElementById('cc-back')),
                tools: v(document.querySelector('.cc-tools')), x: v(document.getElementById('cc-full-x')), fb: v(document.getElementById('cc-full-in')),
                pressed: document.getElementById('cc-full-in').getAttribute('aria-pressed'), title: document.getElementById('cc-full-in').title,
                topbtn: [...document.querySelectorAll('.cc-top button')].filter(v).map(b => b.textContent.trim()),
                top: Math.round(top.top), inb: Math.round(inp.bottom), h: innerHeight, sw: document.documentElement.scrollWidth, w: innerWidth,
                path: location.pathname}; }""")


def fragen(pg, q):
    n0 = pg.locator(".cc-ai").count()
    pg.locator("#cc-q").fill(q)
    pg.locator("#cc-go").click()
    pg.wait_for_function("n => document.querySelectorAll('.cc-ai').length > n", arg=n0, timeout=20000)


def fertig(pg, s=60):
    pg.wait_for_function("() => document.getElementById('cc-go').textContent === '➤'", timeout=s * 1000)


def live(pg, name, q, bilder, form):
    """the preview grows piece by piece while the answer comes; at the end the whole picture"""
    fragen(pg, q)
    seen, t0, shot = [], time.time(), False
    while time.time() - t0 < 40:
        r = pg.evaluate("""() => { const b = document.getElementById('cc-live-b'), im = b.querySelector('img');
            return {n: +b.dataset.n, fin: b.dataset.final, vis: !document.getElementById('cc-live').hidden, w: im ? im.naturalWidth : 0,
                    blob: im ? im.src.startsWith('blob:') : false, run: document.getElementById('cc-go').textContent !== '➤'}; }""")
        if r["vis"] and r["n"] and (not seen or seen[-1]["n"] != r["n"]):
            seen.append(r)
            if not shot and len(seen) >= 3 and r["fin"] != "1":
                shot = True; pg.screenshot(path=os.path.join(bilder, "claude_live_%s_%s_waechst.png" % (form, name)))
        if r["fin"] == "1" and not r["run"]:
            break
        pg.wait_for_timeout(120)
    fertig(pg)
    pg.wait_for_function("() => document.getElementById('cc-live-b').dataset.final === '1'", timeout=10000)
    end = pg.evaluate("""() => { const b = document.getElementById('cc-live-b'), im = b.querySelector('img');
        return {n: +b.dataset.n, w: im ? im.naturalWidth : 0, blob: im ? im.src.startsWith('blob:') : false, x: window.__svgx === undefined,
                s: document.getElementById('cc-live-s').textContent, t: document.getElementById('cc-live-t').textContent,
                scr: b.querySelectorAll('script,svg').length}; }""")
    grow = [x["n"] for x in seen if x["fin"] != "1"]
    ok(len(grow) >= 3 and grow == sorted(grow) and all(x["w"] > 0 and x["blob"] for x in seen),
       "%s %s: Vorschau wächst Stück für Stück, jedes Teilbild gültig (%s)" % (form, name, grow[:8]))
    ok(end["n"] == len(SVG) and end["w"] == 200 and end["blob"] and end["x"] and end["scr"] == 0 and "fertig" in end["s"],
       "%s %s: am Ende das fertige Bild als <img> aus Blob, kein Skript %s" % (form, name, end))
    pg.screenshot(path=os.path.join(bilder, "claude_live_%s_%s_fertig.png" % (form, name)))
    return end


def blaettern(pg, name):
    """no automatic scrolling: sending jumps down once, then the view stays; «↓ Neue Antwort» goes there"""
    fragen(pg, "LANGSAM bitte")
    pg.wait_for_timeout(400)
    r = pg.evaluate("""() => { const m = [...document.querySelectorAll('.cc-me')].pop().getBoundingClientRect();
        return {top: m.top, bot: m.bottom, h: innerHeight}; }""")
    ok(r["bot"] <= r["h"] and r["bot"] > 0, "%s: Senden springt ans Ende, eigene Nachricht sichtbar %s" % (name, r))
    pg.wait_for_function("() => document.querySelector('.cc-ai:last-of-type .cc-md') && [...document.querySelectorAll('.cc-ai')].pop().textContent.includes('Zeile 12')", timeout=20000)
    pg.evaluate("() => window.scrollTo(0, 0)"); pg.wait_for_timeout(300)
    y0 = pg.evaluate("() => scrollY")
    pg.wait_for_timeout(2500)
    r = pg.evaluate("() => ({y: scrollY, nb: !document.getElementById('cc-newbtn').hidden, txt: document.getElementById('cc-newbtn').textContent, run: document.getElementById('cc-go').textContent !== '➤'})")
    ok(r["y"] == y0 and r["nb"] and r["txt"] == "↓ Neue Antwort", "%s: neuer Text, die Ansicht bleibt stehen, «↓ Neue Antwort» da %s" % (name, r))
    pg.screenshot(path=os.path.join(bilder_g[0], "claude_blaettern_%s.png" % name))
    hz = pg.evaluate("() => document.documentElement.scrollHeight - innerHeight")
    pg.locator("#cc-newbtn").click(); pg.wait_for_timeout(2000)
    r = pg.evaluate("() => ({y: scrollY, nb: !document.getElementById('cc-newbtn').hidden})")
    ok(r["y"] >= hz - 80, "%s: «↓ Neue Antwort» springt ans Ende (%d, Ziel ≥ %d)" % (name, r["y"], hz - 80))
    fertig(pg)
    pg.wait_for_timeout(400)
    r = pg.evaluate("() => ({rest: document.documentElement.scrollHeight - (innerHeight + scrollY), nb: !document.getElementById('cc-newbtn').hidden})")
    ok(r["rest"] > 120 and r["nb"] or r["rest"] <= 120 and not r["nb"], "%s: Knopf nur, solange unten Neues ist %s" % (name, r))
    if r["nb"]:
        pg.locator("#cc-newbtn").click(); pg.wait_for_timeout(900)
    ok(pg.evaluate("() => document.getElementById('cc-newbtn').hidden"), "%s: unten = kein Knopf" % name)


def eingabe_mass(pg):
    return pg.evaluate("""() => { const v = e => !!e && !e.hidden && getComputedStyle(e).display !== 'none' && e.getBoundingClientRect().width > 0;
        const q = document.getElementById('cc-q'), row = document.getElementById('cc-row'), w = document.querySelector('.cc-in-w'), cin = document.querySelector('.cc-in');
        const qr = q.getBoundingClientRect(), rr = row.getBoundingClientRect(), wr = w.getBoundingClientRect(), cs = getComputedStyle(w), ir = cin.getBoundingClientRect();
        const btn = [...row.querySelectorAll('button')].filter(v).map(b => b.id), unten = [...document.querySelectorAll('#cc-form > *')].filter(v).map(b => b.id), fi = document.getElementById('cc-full-in');
        const inner = wr.width - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
        return {btn: btn, unten: unten, rbot: Math.round(rr.bottom), qtop: Math.round(qr.top), qw: Math.round(qr.width), inner: Math.round(inner), rw: Math.round(rr.width), qbot: Math.round(qr.bottom), rtop: Math.round(rr.top),
                qh: Math.round(qr.height), ov: getComputedStyle(q).overflowY, sh: q.scrollHeight, ch: q.clientHeight, fin: v(fi), inrow: !!fi && fi.parentNode === row,
                fip: fi ? fi.getAttribute('aria-pressed') : '', fit: fi ? fi.title : '', fil: fi ? fi.getAttribute('aria-label') : '',
                inb: Math.round(ir.bottom), inr: Math.round(ir.right), h: innerHeight, w: innerWidth, sw: document.documentElement.scrollWidth,
                full: document.documentElement.classList.contains('cc-full'), face: document.documentElement.classList.contains('cc-face-on')}; }""")


def eingabe(pg, name, bilder, wo):
    """the input (owner 23.12.2026, sketch B): the switches 🙂 👁 ⛶ 🌐 with their names above, below one line ＋, text, 🎙, ➤; grows up to 5 lines"""
    m = eingabe_mass(pg)
    b = m["btn"]
    u = m["unten"]
    ok(m["fin"] and m["inrow"] and {"cc-live-btn", "cc-full-in"} <= set(b) and b == [x for x in ("cc-face-in", "cc-live-btn", "cc-full-in", "cc-web-in") if x in b],
       "%s %s: Knöpfe über dem Text 🙂 👁 ⛶ 🌐 %s" % (name, wo, b))
    ok(u == [x for x in ("cc-clip", "cc-q", "cc-mic", "cc-go") if x in u] and {"cc-clip", "cc-q", "cc-go"} <= set(u), "%s %s: Textzeile ＋, Text, 🎙, ➤ %s" % (name, wo, u))
    lv = pg.evaluate("""() => { const b = document.getElementById('cc-live-btn'), f = document.getElementById('cc-face-in');
        return {inrow: !!b.closest('#cc-row'), prev: (b.previousElementSibling || {}).id, top: !!document.querySelector('.cc-top #cc-live-btn'),
                vis: !!b.offsetParent, on: b.getAttribute('aria-pressed'), bg: getComputedStyle(b).backgroundColor,
                blu: getComputedStyle(document.documentElement).getPropertyValue('--blu').trim()}; }""")
    ok(lv["inrow"] and lv["prev"] == "cc-face-in" and not lv["top"] and lv["vis"], "%s %s: 👁 zwischen 🙂 und ⛶, oben weg %s" % (name, wo, lv))
    ok(m["qw"] >= 180 and abs(m["rw"] - m["inner"]) <= 2 and m["rbot"] <= m["qtop"], "%s %s: Knopfreihe in voller Breite über der Textzeile %s" % (name, wo, m))
    ok(m["sw"] <= m["w"] and m["inr"] <= m["w"] and abs(m["inb"] - m["h"]) <= 2, "%s %s: kein Überlauf, Eingabe unten %s" % (name, wo, m))
    hs = []
    for n in (1, 2, 3, 5, 9):
        pg.locator("#cc-q").fill("\n".join("Zeile %d" % k for k in range(1, n + 1)))
        pg.wait_for_timeout(80)
        hs.append(eingabe_mass(pg))
    h = [x["qh"] for x in hs]
    ok(h[0] <= 50 and h[0] < h[1] < h[2] < h[3] and abs(h[4] - h[3]) <= 2 and hs[3]["ov"] == "hidden",
       "%s %s: Textzeile wächst bis 5 Zeilen %s" % (name, wo, h))
    ok(hs[4]["ov"] == "auto" and hs[4]["sh"] > hs[4]["ch"] + 20, "%s %s: ab 6 Zeilen blättert man im Feld %s" % (name, wo, hs[4]))
    ok(hs[4]["rbot"] <= hs[4]["qtop"] and abs(hs[4]["inb"] - hs[4]["h"]) <= 2, "%s %s: die grosse Textzeile bleibt unter den Knöpfen" % (name, wo))
    pg.screenshot(path=os.path.join(bilder, "claude_eingabe_%s_%s_5zeilen.png" % (name, wo)))
    pg.locator("#cc-q").fill("")
    pg.wait_for_timeout(80)
    ok(eingabe_mass(pg)["qh"] == h[0], "%s %s: leer = wieder eine Zeile" % (name, wo))
    # iPhone keyboard (visualViewport, as far as testable): the input stays above it
    r = pg.evaluate("""() => { const kb = MWCC.kbFix({height: innerHeight - 300, offsetTop: 0}), a = document.querySelector('.cc-in').getBoundingClientRect().bottom;
        const k0 = MWCC.kbFix({height: innerHeight, offsetTop: 0}), b = document.querySelector('.cc-in').getBoundingClientRect().bottom;
        return {kb: kb, a: Math.round(a), k0: k0, b: Math.round(b), h: innerHeight}; }""")
    ok(r["kb"] == 300 and abs(r["a"] - (r["h"] - 300)) <= 2 and r["k0"] == 0 and abs(r["b"] - r["h"]) <= 2,
       "%s %s: über der Tastatur (visualViewport) %s" % (name, wo, r))


def eingabe_alle(pg, name, bilder):
    """normal, ⛶ below = full screen, robot (face mode): the same layout"""
    pg.evaluate("() => window.scrollTo(0, 0)")
    eingabe(pg, name, bilder, "normal")
    pg.screenshot(path=os.path.join(bilder, "claude_eingabe_%s_normal.png" % name))
    pg.locator("#cc-full-in").click(); pg.wait_for_timeout(500)
    m = eingabe_mass(pg)
    ok(m["full"] and m["fip"] == "true" and m["fit"] == "Vollbild verlassen" and m["fil"] == "Vollbild verlassen"
       and pg.locator("#cc-full-in").get_attribute("aria-pressed") == "true", "%s: ⛶ unten → Vollbild, «Vollbild verlassen» %s" % (name, m))
    eingabe(pg, name, bilder, "voll")
    pg.screenshot(path=os.path.join(bilder, "claude_eingabe_%s_vollbild.png" % name))
    pg.locator("#cc-full-in").click(); pg.wait_for_timeout(500)
    m = eingabe_mass(pg)
    ok(not m["full"] and m["fip"] == "false" and m["fit"] == "Vollbild", "%s: ⛶ unten nochmals → zurück %s" % (name, m))
    pg.wait_for_function("() => !document.getElementById('cc-face-in').hidden", timeout=10000)
    pg.locator("#cc-face-in").click(); pg.wait_for_timeout(700)
    ok(eingabe_mass(pg)["face"], "%s: 🙂 → Roboter (Gesicht-Modus)" % name)
    eingabe(pg, name, bilder, "roboter")
    pg.screenshot(path=os.path.join(bilder, "claude_eingabe_%s_roboter.png" % name))
    pg.locator("#cc-full-in").click(); pg.wait_for_timeout(500)
    ok(eingabe_mass(pg)["full"], "%s: Roboter – ⛶ unten schaltet Vollbild" % name)
    pg.screenshot(path=os.path.join(bilder, "claude_eingabe_%s_roboter_vollbild.png" % name))
    pg.locator("#cc-full-in").click(); pg.wait_for_timeout(400)
    pg.locator("#cc-face-in").click(); pg.wait_for_timeout(500)
    ok(not eingabe_mass(pg)["face"] and not eingabe_mass(pg)["full"], "%s: zurück zum Chat" % name)


bilder_g = [""]


def teil_b(base, cl, bilder):
    print("B) Browser: ⛶ Vollbild Handy hoch / quer + PC, /claude/voll, Mehr", flush=True)
    from playwright.sync_api import sync_playwright
    os.makedirs(bilder, exist_ok=True)
    bilder_g[0] = bilder
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=["--no-proxy-server"])
        for name, vp, mob in (("handy", {"width": 390, "height": 844}, True), ("quer", {"width": 844, "height": 390}, True),
                              ("pc", {"width": 1280, "height": 900}, False)):
            ctx = br.new_context(viewport=vp, device_scale_factor=2 if mob else 1, is_mobile=mob, has_touch=mob, color_scheme="dark",
                                 http_credentials={"username": "admin", "password": K.PW}, locale="de-CH")
            ctx.route(re.compile(r"^https?://(?!127\.0\.0\.1).*"), lambda r: r.abort())          # never the real internet
            pg = ctx.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e) + " @ " + pg.url + " " + (e.stack or "")[:600]))
            pg.goto(base + "/claude", wait_until="domcontentloaded")
            pg.wait_for_function("() => document.getElementById('cc-chip-t').textContent.includes('Geht an')", timeout=30000)
            K.weg(pg)
            z = zustand(pg)
            ok(not z["full"] and z["hdr"] and z["fb"] and not z["x"] and z["title"] == "Vollbild", "%s: normal mit Kopf, ⛶ «Vollbild» %s" % (name, z))
            eingabe_alle(pg, name, bilder)
            pg.locator("#cc-full-in").click(); pg.wait_for_timeout(500)
            z = zustand(pg)
            ok(z["full"] and not z["hdr"] and not z["back"] and not z["tools"] and z["x"] and z["pressed"] == "true"
               and "⛶" not in z["topbtn"] and "🙂" not in z["topbtn"] and "👁" not in z["topbtn"], "%s: ⛶ → Vollbild ohne Menüleisten, × da, oben kein ⛶ / 🙂 / 👁 %s" % (name, z))
            ok(z["top"] <= 2 and abs(z["inb"] - z["h"]) <= 2 and z["sw"] <= z["w"], "%s: Chat-Kopf oben, Eingabe unten, keine waagrechte Bildlaufleiste %s" % (name, z))
            pg.locator("#cc-q").fill("Bitte MARKDOWN zeigen")
            pg.locator("#cc-go").click()
            pg.wait_for_function("() => [...document.querySelectorAll('.cc-ai .cc-act button')].length >= 1", timeout=30000)
            pg.wait_for_timeout(300)
            ok(pg.locator(".cc-ai .cc-md table").count() >= 1 and zustand(pg)["full"], "%s: Frage und Antwort im Vollbild" % name)
            if name == "handy":
                pg.locator("#cc-q").fill("NACKT bitte")
                pg.locator("#cc-go").click()
                pg.wait_for_function("() => [...document.querySelectorAll('.cc-ai .cc-act button')].length >= 2", timeout=30000)
                pg.wait_for_timeout(300)
                pg.wait_for_function("() => [...document.querySelectorAll('.cc-ai .cc-md')].pop().textContent.includes('fertig')", timeout=20000)
                r = pg.evaluate("() => [...[...document.querySelectorAll('.cc-ai .cc-md')].pop().querySelectorAll('a')].map(a => a.href + '|' + a.textContent)")
                ok(r == ["https://example.org/nackt/seite|https://example.org/nackt/seite", "https://example.org/fett|https://example.org/fett"] and not errs,
                   "handy: nackte Adresse als Link, ohne endlose Schleife %s %s" % (r, errs[:1]))
            pg.evaluate("() => window.scrollTo(0, document.documentElement.scrollHeight)"); pg.wait_for_timeout(300)
            pg.screenshot(path=os.path.join(bilder, "claude_voll_%s.png" % name))
            z = zustand(pg)
            ok(z["top"] <= 2 and z["sw"] <= z["w"], "%s: nach dem Blättern bleibt der Chat-Kopf oben %s" % (name, z))
            pg.reload(wait_until="domcontentloaded"); pg.wait_for_timeout(1500)
            ok(zustand(pg)["full"], "%s: Neuladen bleibt im Vollbild" % name)
            pg.locator("#cc-full-x").click(); pg.wait_for_timeout(400)
            z = zustand(pg)
            ok(not z["full"] and z["hdr"] and z["back"] and not z["x"], "%s: × zurück mit Kopf %s" % (name, z))
            pg.locator("#cc-full-in").click(); pg.wait_for_timeout(400)
            pg.locator("#cc-full-in").click(); pg.wait_for_timeout(400)
            ok(not zustand(pg)["full"], "%s: ⛶ nochmals = zurück" % name)
            if not mob:
                pg.locator("#cc-full-in").click(); pg.wait_for_timeout(400)
                pg.locator("body").click(position={"x": 5, "y": 300}); pg.keyboard.press("Escape"); pg.wait_for_timeout(400)
                ok(not zustand(pg)["full"], "pc: Esc = zurück")
            # 👁 live preview and no automatic scrolling
            if name == "handy":
                blaettern(pg, "handy")
                live(pg, "werkzeug", "SVGWERKZEUG bitte", bilder, name)
                ok(pg.locator(".cc-xf", has_text="baum.svg").count() >= 1, "handy: die Datei baum.svg ist geschrieben")
            if name == "pc":
                pg.locator("#cc-full-in").click(); pg.wait_for_timeout(400)
                blaettern(pg, "pc-vollbild")
                live(pg, "text", "SVGTEXT bitte", bilder, name)
                fragen(pg, "HTMLTEXT bitte"); fertig(pg)
                pg.wait_for_function("() => document.querySelector('#cc-live-b iframe')", timeout=10000); pg.wait_for_timeout(800)
                r = pg.evaluate("""() => { const f = document.querySelector('#cc-live-b iframe'); return {sb: f.getAttribute('sandbox'), blob: f.src.startsWith('blob:'),
                    h: window.__h === undefined, t: document.getElementById('cc-live-t').textContent}; }""")
                ok(r["sb"] == "" and r["blob"] and r["h"], "pc: HTML nur im iframe sandbox=\"\" ohne Skript %s" % r)
                pg.locator("#cc-live-btn").click(); pg.wait_for_timeout(300)
                ok(pg.locator("#cc-live").is_hidden() and pg.evaluate("() => localStorage.getItem('mw-cc-live')") == "0", "pc: 👁 aus – Vorschau weg, gemerkt")
                pg.reload(wait_until="domcontentloaded"); pg.wait_for_timeout(1500)
                ok(pg.locator("#cc-live-btn").get_attribute("aria-pressed") == "false", "pc: 👁 bleibt nach Neuladen aus")
                fragen(pg, "SVGTEXT nochmals"); fertig(pg); pg.wait_for_timeout(400)
                ok(pg.locator("#cc-live").is_hidden(), "pc: 👁 aus – keine Vorschau")
                pg.locator("#cc-live-btn").click(); pg.wait_for_function("() => document.getElementById('cc-live-b').dataset.final === '1' && !document.getElementById('cc-live').hidden", timeout=10000)
                ok(True, "pc: 👁 wieder an – das Bild ist da")
                pg.locator("#cc-live-x").click(); pg.wait_for_timeout(200)
                ok(pg.locator("#cc-live").is_hidden() and pg.locator("#cc-live-btn").get_attribute("aria-pressed") == "true", "pc: × schliesst die Vorschau, 👁 bleibt an")
                bg = pg.evaluate("() => [getComputedStyle(document.getElementById('cc-live-btn')).backgroundColor, getComputedStyle(document.getElementById('cc-clip')).backgroundColor]")
                ok(bg[0] != bg[1], "pc: 👁 an = blau hervorgehoben (unten in der Reihe) %s" % bg)
                pg.locator("#cc-full-x").click(); pg.wait_for_timeout(300)
            if name == "quer":
                live(pg, "werkzeug", "SVGWERKZEUG quer", bilder, name)
            # its own address
            pg.goto(base + "/claude/voll", wait_until="domcontentloaded")
            pg.wait_for_function("() => document.getElementById('cc-chip-t').textContent.includes('Geht an')", timeout=30000)
            pg.wait_for_timeout(500)
            z = zustand(pg)
            ok(z["full"] and not z["hdr"] and z["x"] and z["sw"] <= z["w"], "%s: /claude/voll startet im Vollbild %s" % (name, z))
            ok(pg.locator(".cc-ai .cc-md table").count() >= 1, "%s: /claude/voll zeigt das letzte Gespräch" % name)
            pg.screenshot(path=os.path.join(bilder, "claude_voll_adresse_%s.png" % name))
            pg.locator("#cc-full-x").click(); pg.wait_for_timeout(400)
            z = zustand(pg)
            ok(not z["full"] and z["hdr"] and z["path"] == "/claude", "%s: × auf /claude/voll → /claude mit Kopf %s" % (name, z))
            # Mehr: the row in «Unterwegs»
            pg.goto(base + "/more", wait_until="domcontentloaded")
            pg.wait_for_function("() => { const e = document.getElementById('m-claude'); return e && !e.hidden; }", timeout=20000)
            r = pg.evaluate("""() => { const e = document.getElementById('m-claude'), g = e.closest('section.mg');
                const rows = [...g.querySelectorAll('a.mi')].map(a => a.getAttribute('href'));
                return {g: g.className, rows: rows, hd: g.querySelector('.mgh').textContent}; }""")
            ok("mg-travel" in r["g"] and r["hd"] == "Unterwegs" and r["rows"].index("/claude") == r["rows"].index("/wetter") + 1,
               "%s: Mehr → Unterwegs → nach «Wetter» %s" % (name, r))
            K.weg(pg)
            pg.locator("#m-claude").scroll_into_view_if_needed(); pg.wait_for_timeout(300)
            pg.screenshot(path=os.path.join(bilder, "claude_voll_mehr_%s.png" % name))
            ok(not errs, "%s: keine JS-Fehler %s" % (name, errs[:2]))
            ctx.close()
        br.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--browser", action="store_true")
    ap.add_argument("--bilder", default=os.path.join(tempfile.gettempdir(), "claude_vollbild_bilder"))
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                               key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1])
    print("Chatten mit Claude im Vollbild · " + os.path.basename(datei), flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_ccv_")
    cl = Cloud()
    p = None
    try:
        p, base, op = start(datei, tmp, cl)
        teil_a(op, base)
        if a.browser:
            teil_b(base, cl, a.bilder)
    finally:
        if p is not None:
            p.terminate()
            try:
                p.wait(20)
            except subprocess.TimeoutExpired:
                p.kill()
        cl.httpd.shutdown()
        shutil.rmtree(tmp, ignore_errors=True)
    print("Chatten mit Claude im Vollbild: " + ("OK" if not FEHLER else "%d FEHLER" % len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
