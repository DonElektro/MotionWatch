#!/usr/bin/env python3
"""Test «Gehtest & Tipps» weg von Live (Besitzer 30.11.2026).

Der Block «Gehtest & Tipps» (Zeilen «Gehtest» und «Tipps & Tricks» unten auf Live) ist umgezogen:
  * Gehtest -> Einstellungen › Erkennung › «Gehtest» (Unterseite) und Mehr › Gerät › «Gehtest»
  * Tipps & Tricks der Live-Seite -> das «?» oben auf Live («Hilfe zu dieser Seite»: zuerst die Tipps, darunter Rundgang und
    Anleitung) und Mehr › Hilfe & Drucken › «Tipps & Tricks» (/?tips=1)
Startet MoveEye ohne Fenster mit der Demo (eigener Ordner, freier Port) und prüft mit Playwright, Handy 390 × 844 und PC:
  1. Live: kein Block, keine Zeilen, keine Karte Gehtest / Tipps sichtbar; das Live-Bild ist da
  2. «?» auf Live: «Hilfe zu dieser Seite» mit «Tipps zu dieser Seite» (die Tipps), «Rundgang» startet den Rundgang, Esc / ✕ schliesst
  3. /?tips=1 öffnet die Hilfe (der Zusatz verschwindet aus der Adresse); Französisch
  4. Einstellungen: «Gehtest» unter «Erkennung», die Unterseite mit Start-Knopf; Gehtest starten und beenden
  5. Mehr: «Tipps & Tricks» unter «Hilfe & Drucken», «Gehtest» unter «Gerät»; beide führen hin; der Knopf «Gehtest» der
     Karte «Einrichten» auf Live führt zu Einstellungen › Gehtest
  6. Anleitung in fünf Sprachen nennt die neuen Orte; das Pi-Fenster hat den Gehtest-Knopf bei «Erkennung»
  7. keine JavaScript-Fehler

  python3 werkzeuge/live_tipps_test.py [--datei X.py] [--bilder ORDNER]
"""
import argparse
import base64
import glob
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request

# 4.100.0 (Teil 639wm): die Karten von «Mehr» (ab «Fragen & Assistenten») und «Werkzeuge» offen, damit die Zeilen antippbar sind
KM_AUF = ("addEventListener('DOMContentLoaded', () => { const f = () => document.querySelectorAll('section.kmc > details:not([open])').forEach(d => { d.open = true; });"
          " f(); new MutationObserver(f).observe(document.body, {childList: true, subtree: true}); })")

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
PASSWORT = "Tipps-" + base64.b16encode(os.urandom(5)).decode().lower()
FEHLER = []


def pruef(ok, text):
    print(("  ok    " if ok else "  FEHLER ") + text, flush=True)
    if not ok:
        FEHLER.append(text)


def warte(pg, js, t=20):
    t_ = time.time() + t
    while time.time() < t_:
        try:
            if pg.evaluate(js):
                return True
        except Exception:
            pass
        pg.wait_for_timeout(300)
    return False


LIVE = """() => { const vis = e => !!(e && e.getClientRects().length && getComputedStyle(e).visibility !== 'hidden');
  const txt = document.querySelector('main') ? document.querySelector('main').innerText : '';
  return {list: !!document.getElementById('ms-list'), wt: vis(document.getElementById('wt-card')), tt: !!document.getElementById('g2-tt'),
          block: /Gehtest & Tipps|Tipps & Tricks/.test(txt), video: vis(document.getElementById('video'))}; }"""
SHEET = """() => { const h = document.getElementById('g2-hs'); if (!h || !h.getClientRects().length) return null;
  const r = h.querySelector('.hw').getBoundingClientRect();
  return {title: h.querySelector('.hh b').textContent, h3: (h.querySelector('h3') || {}).textContent || '', n: h.querySelectorAll('#g2-hs-tips li').length,
          tour: !!document.getElementById('g2-hs-tour'), manual: !!h.querySelector('a[href="/help"]'), w: r.width, right: r.right, vw: innerWidth}; }"""


def teil(pg, base, a, name):
    # 1. Live
    pg.goto(base + "/", wait_until="domcontentloaded")
    warte(pg, "() => !!document.getElementById('wt-card') && !!document.getElementById('g2-help')")
    pg.wait_for_timeout(1500)
    s = pg.evaluate(LIVE)
    pruef(not s["list"] and not s["wt"] and not s["tt"] and not s["block"] and s["video"], "%s Live: kein Block «Gehtest & Tipps», das Live-Bild bleibt (%s)" % (name, s))
    if a.bilder:
        pg.screenshot(path=os.path.join(a.bilder, "live_%s.png" % name), full_page=True)
    # 2. the «?»
    pg.evaluate("() => document.getElementById('g2-help').click()")
    warte(pg, "() => !!document.getElementById('g2-hs')", 5)
    h = pg.evaluate(SHEET)
    pruef(bool(h) and h["title"].endswith("Hilfe zu dieser Seite") and "Tipps zu dieser Seite" in h["h3"] and h["n"] >= 2 and h["tour"] and h["manual"]
          and h["right"] <= h["vw"] + 1, "%s «?» auf Live: «Hilfe zu dieser Seite» mit den Tipps zuerst, Rundgang, Anleitung (%s)" % (name, h))
    if a.bilder:
        pg.screenshot(path=os.path.join(a.bilder, "hilfe_%s.png" % name))
    pg.keyboard.press("Escape"); pg.wait_for_timeout(300)
    pruef(not pg.evaluate("() => !!document.getElementById('g2-hs')"), "%s Esc schliesst die Hilfe" % name)
    pg.evaluate("() => document.getElementById('g2-help').click()"); pg.wait_for_timeout(300)
    pg.locator("#g2-hs-tour").click()
    pruef(warte(pg, "() => !!document.getElementById('g2-bub') && !document.getElementById('g2-hs')", 6), "%s «Rundgang durch diese Seite» startet den Rundgang" % name)
    pg.keyboard.press("Escape"); pg.wait_for_timeout(500)
    # 3. /?tips=1
    pg.goto(base + "/?tips=1", wait_until="domcontentloaded")
    ok = warte(pg, "() => !!document.getElementById('g2-hs')", 10)
    pruef(ok and "tips" not in pg.evaluate("() => location.search"), "%s /?tips=1 öffnet die Hilfe, die Adresse wird wieder sauber" % name)
    # 4. Einstellungen › Erkennung › Gehtest
    pg.goto(base + "/settings", wait_until="domcontentloaded")
    warte(pg, """() => { const r = document.querySelector('#ms-list .mi[data-ms="#wt-card"]'); return r && !r.hidden; }""")
    g = pg.evaluate("""() => { const r = document.querySelector('#ms-list .mi[data-ms="#wt-card"]');
        return r ? [r.closest('.mg').querySelector('.mgh').textContent, r.querySelector('b').textContent, r.querySelector('small').textContent] : null; }""")
    pruef(g == ["Erkennung", "Gehtest", "Wie weit sieht MoveEye dich?"], "%s Einstellungen: «Gehtest» unter «Erkennung» (%s)" % (name, g))
    pg.evaluate("""() => document.querySelector('#ms-list .mi[data-ms="#wt-card"]').click()""")
    ok = warte(pg, "() => { const b = document.querySelector('#ms-page #wt-body button'); return !!(b && b.getClientRects().length); }", 8)
    pruef(ok, "%s Einstellungen › Gehtest: Unterseite mit «Gehtest starten»" % name)
    if a.bilder:
        pg.screenshot(path=os.path.join(a.bilder, "gehtest_%s.png" % name))
    if name == "handy":
        pg.evaluate("() => document.querySelector('#ms-page #wt-body button').click()")
        ok = warte(pg, "() => /Beenden/.test((document.querySelector('#ms-page #wt-body') || {}).textContent || '')", 10)
        pruef(ok, "Gehtest startet in der Unterseite (Anzeige mit «Beenden»)")
        pg.evaluate("() => { const b = [...document.querySelectorAll('#ms-page #wt-body button')].find(x => /Beenden/.test(x.textContent)); if (b) b.click(); }")
        ok = warte(pg, "() => /Gehtest starten/.test((document.querySelector('#ms-page #wt-body') || {}).textContent || '')", 10)
        pruef(ok, "Gehtest beendet")
    # 5. Mehr
    pg.goto(base + "/more", wait_until="domcontentloaded"); warte(pg, "() => !!document.getElementById('m-walk')")
    pg.wait_for_timeout(800)
    m = pg.evaluate("""() => { const f = id => { const a = document.getElementById(id); return a ? [a.closest('.mg') ? a.closest('.mg').querySelector('.mgh').textContent : '',
        a.querySelector('b').textContent, a.querySelector('small').textContent, !!a.getClientRects().length] : null; }; return {tips: f('m-tips'), walk: f('m-walk')}; }""")
    pruef(m["tips"] == ["Fragen & Assistenten", "Tipps & Tricks", "Kurze Hilfen zur Live-Seite", True], "%s Mehr › Fragen & Assistenten › «Tipps & Tricks» (%s)" % (name, m["tips"]))
    pruef(m["walk"] == ["Werkzeuge & Gerät", "Gehtest", "→ Einstellungen › Erkennung", True], "%s Mehr › Werkzeuge & Gerät › «Gehtest» (Abkürzung, %s)" % (name, m["walk"]))
    if a.bilder:
        pg.screenshot(path=os.path.join(a.bilder, "mehr_%s.png" % name), full_page=True)
    pg.locator("#m-walk").click()
    ok = warte(pg, "() => location.pathname === '/settings' && !!document.querySelector('#ms-page #wt-card') && document.body.classList.contains('ms-sub')", 12)
    pruef(ok, "%s Mehr › Gehtest öffnet Einstellungen › Gehtest" % name)
    pg.goto(base + "/more", wait_until="domcontentloaded"); warte(pg, "() => !!document.getElementById('m-tips')"); pg.wait_for_timeout(500)
    pg.locator("#m-tips").click()
    ok = warte(pg, "() => location.pathname === '/' && !!document.getElementById('g2-hs')", 12)
    pruef(ok, "%s Mehr › Tipps & Tricks öffnet Live mit «Hilfe zu dieser Seite»" % name)
    # the button «Gehtest» of the card «Einrichten» (Live, preset «Einrichten»)
    pg.goto(base + "/", wait_until="domcontentloaded"); warte(pg, "() => !!document.getElementById('lv-setup')")
    pg.evaluate("() => { const b = [...document.querySelectorAll('#lv-setup button')].find(x => /Gehtest/.test(x.textContent)); b.click(); }")
    ok = warte(pg, "() => location.pathname === '/settings' && !!document.querySelector('#ms-page #wt-card')", 12)
    pruef(ok, "%s Live › Einrichten › «Gehtest» führt zu Einstellungen › Gehtest" % name)


def main():
    ap = argparse.ArgumentParser(description="Gehtest & Tipps weg von Live")
    ap.add_argument("--datei", default="")
    ap.add_argument("--port", type=int, default=5193)
    ap.add_argument("--bilder", default="")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei) if a.datei else sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                              key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1]
    if a.bilder:
        os.makedirs(a.bilder, exist_ok=True)
    with socket.socket() as sk:
        try:
            sk.bind(("127.0.0.1", a.port))
        except OSError:
            sk.bind(("127.0.0.1", 0)); a.port = sk.getsockname()[1]
    tmp = tempfile.mkdtemp(prefix="mw_tipps_")
    cfg = os.path.join(tmp, "mw"); os.makedirs(cfg)
    st = {"source": "demo", "extra_cams": [], "sim_on": False, "sim_url": "http://127.0.0.1:9", "sim_auto": False, "sim_autostart": False,
          "sim_autostart_v2": False, "sim_autoupd": False, "update_url": "", "lang": "de", "desktop_notice": False, "setup_done": True,
          "https_extra": False, "ui_simple": False, "tours_auto": False, "patrol": False}
    with open(os.path.join(cfg, "motionwatch_settings.json"), "w") as f:
        json.dump({"cfg": st}, f)
    logf = open(os.path.join(tmp, "log.txt"), "w")
    p = subprocess.Popen([sys.executable, datei, "--headless", "--demo", "--port", str(a.port), "--bind", "127.0.0.1", "--config", cfg,
                          "--web-password", PASSWORT], stdout=logf, stderr=subprocess.STDOUT, cwd=tmp)
    base = "http://127.0.0.1:%d" % a.port
    try:
        op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        H = {"Authorization": "Basic " + base64.b64encode(("admin:" + PASSWORT).encode()).decode()}
        for _i in range(240):
            if p.poll() is not None:
                sys.exit("MoveEye hat sich beendet:\n" + open(os.path.join(tmp, "log.txt"), errors="replace").read()[-3000:])
            try:
                op.open(base + "/manifest.webmanifest", timeout=2); break
            except Exception:
                time.sleep(1)
        get = lambda path: op.open(urllib.request.Request(base + path, headers=H), timeout=20).read().decode("utf-8", "replace")
        # 6. the manual (de / en in /help, fr / it / rm in /i18n/<l>.js)
        h = get("/help")
        pruef("Einstellungen → Erkennung → Gehtest" in h and "Tipps zur Live-Seite" in h and "Settings → Detection → Walk test" in h
              and "Tips for the live page" in h and "(Live oder Schutz)" not in h, "Anleitung Deutsch / Englisch: neue Orte von Gehtest und Tipps")
        for L, w1, w2 in (("fr", "Réglages → Détection → Test de passage", "Astuces pour la page Direct"),
                          ("it", "Impostazioni → Rilevamento → Test di passaggio", "Consigli per la pagina Live"),
                          ("rm", "Parameters → Identificaziun → Test da passar", "Cussegls per la pagina Live")):
            x = get("/i18n/%s.js?h=1" % L)
            pruef(w1 in x and w2 in x, "Anleitung %s: neue Orte" % L)
        src = open(datei, encoding="utf-8").read()
        pruef(re.search(r'sec\s*==\s*"Detection"\s*:', src) and re.search(r'tr\("How far does MoveEye see you\?"\),\s*command=self\._walktest', src),
              "Pi-Fenster: Gehtest-Knopf im Abschnitt «Erkennung»")
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])
            seen = "localStorage.setItem('mw-tours-seen','[\"live\",\"protect\",\"history\",\"settings\",\"sim\",\"more\",\"cams\"]');"
            jsf = []
            for name, dev in (("handy", dict(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)),
                              ("pc", dict(viewport={"width": 1366, "height": 900}))):
                ctx = br.new_context(http_credentials={"username": "admin", "password": PASSWORT}, color_scheme="dark", **dev)
                ctx.add_init_script(KM_AUF)
                ctx.add_init_script("try{localStorage.setItem('mw-lang','de');" + seen + "}catch(e){}")
                pg = ctx.new_page()
                pg.on("pageerror", lambda e: jsf.append(str(e)[:300]))
                teil(pg, base, a, name)
                ctx.close()
            # French: the texts of the help
            ctx = br.new_context(http_credentials={"username": "admin", "password": PASSWORT}, viewport={"width": 390, "height": 844})
            ctx.add_init_script(KM_AUF)
            ctx.add_init_script("try{" + seen + "}catch(e){}")
            pg = ctx.new_page(); pg.on("pageerror", lambda e: jsf.append(str(e)[:300]))
            pg.goto(base + "/more", wait_until="domcontentloaded"); warte(pg, "() => typeof langSet === 'function'")
            pg.evaluate("() => langSet('fr')"); pg.wait_for_timeout(2500)
            warte(pg, "() => fetch('/api/appearance').then(r => r.json()).then(j => j.lang === 'fr')", 10)
            pg.goto(base + "/?tips=1", wait_until="domcontentloaded"); warte(pg, "() => !!document.getElementById('g2-hs')", 12)
            h = pg.evaluate(SHEET)
            pruef(bool(h) and "Aide pour cette page" in h["title"] and "Astuces pour cette page" in h["h3"], "Français: «Aide pour cette page» / «Astuces pour cette page» (%s)" % h)
            pg.goto(base + "/more", wait_until="domcontentloaded"); warte(pg, "() => !!document.getElementById('m-walk')"); pg.wait_for_timeout(1500)
            m = pg.evaluate("() => [document.querySelector('#m-tips small').textContent, document.querySelector('#m-walk small').textContent]")
            pruef(m == ["Petites aides pour la page Direct", "→ Réglages › Détection"], "Français: Mehr-Einträge übersetzt (%s)" % m)
            pg.evaluate("() => langSet('de')"); pg.wait_for_timeout(2000)
            ctx.close()
            pruef(not jsf, "keine JavaScript-Fehler %s" % jsf[:3])
            br.close()
        if p.poll() is not None:
            FEHLER.append("MoveEye ist während des Tests abgestürzt")
    finally:
        p.terminate()
        try:
            p.wait(15)
        except subprocess.TimeoutExpired:
            p.kill()
        logf.close()
        log = open(os.path.join(tmp, "log.txt"), errors="replace").read()
        if "Traceback (most recent call last)" in log:
            print(log[-3000:])
        shutil.rmtree(tmp, ignore_errors=True)
    print("Live-Tipps-Test " + ("OK" if not FEHLER else "FEHLGESCHLAGEN (%d)" % len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
