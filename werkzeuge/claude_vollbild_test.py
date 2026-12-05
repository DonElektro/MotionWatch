#!/usr/bin/env python3
"""Test «Chatten mit Claude» im Vollbild (Teil 639zzzzk_claude_chat / _seite) – ohne echten Cloud-Dienst, ohne Internet.

  A) über HTTP: /claude/voll und /claude/voll.webmanifest nur für den Administrator (Gast, Kind, App-Schlüssel: 403); die Seite
     zeigt auf das eigene Manifest (start_url /claude/voll); Mehr: «Chatten mit Claude» in «Unterwegs» direkt nach «Karte».
  B) --browser: Handy hoch 390 × 844, Handy quer 844 × 390, PC 1280 × 900: ⛶ blendet Kopf / Menüleisten aus, der Chat füllt den
     Bildschirm (Kopf des Chats oben, Eingabe unten, keine waagrechte Bildlaufleiste), Frage und Antwort gehen im Vollbild,
     × / ⛶ / Esc zurück, Neuladen bleibt im Vollbild; /claude/voll startet im Vollbild, × führt zu /claude; Mehr-Zeile in
     «Unterwegs» nach «Karte»; keine JS-Fehler. --bilder ORDNER.

  python3 werkzeuge/claude_vollbild_test.py [--datei X.py] [--browser] [--bilder ORDNER]
"""
import argparse
import base64
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import ki_test as K  # noqa: E402
import claude_chat_test as C  # noqa: E402

FEHLER = K.FEHLER
ok = K.ok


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
    ok(c == 200 and 'id="cc-full"' in html and 'id="cc-full-x"' in html, "Administrator: /claude/voll (%d)" % c)
    ok('href="/claude/voll.webmanifest" crossorigin="use-credentials"' in html and 'href="/manifest.webmanifest"' not in html,
       "/claude/voll: eigenes Manifest für den Home-Bildschirm")
    ok('apple-mobile-web-app-title" content="Claude"' in html, "/claude/voll: Name auf dem iPhone-Home-Bildschirm «Claude»")
    c, txt, ct = raw(op, base, "/claude/voll.webmanifest")
    m = json.loads(txt) if c == 200 else {}
    ok(c == 200 and "manifest" in ct and m.get("start_url") == "/claude/voll" and m.get("display") == "standalone" and m.get("icons"),
       "Manifest: start_url /claude/voll, standalone, Symbole (%d %s)" % (c, m.get("start_url")))
    c, html2, _ct = raw(op, base, "/claude")
    ok(c == 200 and 'href="/manifest.webmanifest"' in html2 and 'id="cc-full"' in html2, "/claude: ⛶-Knopf, normales Manifest")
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
    ok("/karte" in ids and "/claude" in ids and ids.index("/claude") == ids.index("/karte") + 1,
       "Mehr: «Chatten mit Claude» in «Unterwegs» direkt nach «Karte» %s" % ids)
    hl = re.search(r'<section class="mg mg-help">(.*?)</section>', more, re.S)
    dv = re.search(r'<section class="mg mg-device">(.*?)</section>', more, re.S)
    ok(hl and dv and 'href="/claude"' not in hl.group(1) and 'href="/claude"' not in dv.group(1), "Mehr: nicht mehr unter «Hilfe & Drucken» / «Gerät»")


def zustand(pg):
    return pg.evaluate("""() => { const v = e => !!e && getComputedStyle(e).display !== 'none' && e.getBoundingClientRect().height > 0;
        const top = document.querySelector('.cc-top').getBoundingClientRect(), inp = document.querySelector('.cc-in').getBoundingClientRect();
        return {full: document.documentElement.classList.contains('cc-full'), hdr: v(document.querySelector('header')), back: v(document.getElementById('cc-back')),
                tools: v(document.querySelector('.cc-tools')), x: v(document.getElementById('cc-full-x')), fb: v(document.getElementById('cc-full')),
                pressed: document.getElementById('cc-full').getAttribute('aria-pressed'), title: document.getElementById('cc-full').title,
                top: Math.round(top.top), inb: Math.round(inp.bottom), h: innerHeight, sw: document.documentElement.scrollWidth, w: innerWidth,
                path: location.pathname}; }""")


def teil_b(base, cl, bilder):
    print("B) Browser: ⛶ Vollbild Handy hoch / quer + PC, /claude/voll, Mehr", flush=True)
    from playwright.sync_api import sync_playwright
    os.makedirs(bilder, exist_ok=True)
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
            pg.locator("#cc-full").click(); pg.wait_for_timeout(500)
            z = zustand(pg)
            ok(z["full"] and not z["hdr"] and not z["back"] and not z["tools"] and z["x"] and z["pressed"] == "true",
               "%s: ⛶ → Vollbild ohne Menüleisten, × da %s" % (name, z))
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
            pg.locator("#cc-full").click(); pg.wait_for_timeout(400)
            pg.locator("#cc-full").click(); pg.wait_for_timeout(400)
            ok(not zustand(pg)["full"], "%s: ⛶ nochmals = zurück" % name)
            if not mob:
                pg.locator("#cc-full").click(); pg.wait_for_timeout(400)
                pg.locator("body").click(position={"x": 5, "y": 300}); pg.keyboard.press("Escape"); pg.wait_for_timeout(400)
                ok(not zustand(pg)["full"], "pc: Esc = zurück")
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
            ok("mg-travel" in r["g"] and r["hd"] == "Unterwegs" and r["rows"].index("/claude") == r["rows"].index("/karte") + 1,
               "%s: Mehr → Unterwegs → nach «Karte» %s" % (name, r))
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
    cl = C.Cloud()
    p = None
    try:
        p, base, op = C.start(datei, tmp, cl)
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
