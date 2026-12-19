#!/usr/bin/env python3
"""Test «Tipps & Tricks ausblenden» (Besitzer 07.12.2026).

Die Karten «💡 Tipps & Tricks (N)» oben auf den Seiten (Teil 516 paintTT) lassen sich ausblenden:
  * ✕ rechts in der Kopfzeile der Karte (mind. 40 × 40 px, klappt die Karte nicht auf / zu) = Einstellung tips_cards aus
    (auf dem Pi gespeichert: alle Seiten, alle Geräte), kurze Meldung «Tipps ausgeblendet – zurückholen unter Name, Tipps & Hilfe»
  * «Erklärungen beim ersten Öffnen» = «Aus» (tips_level off) blendet die Karten ebenfalls aus
  * zurück mit dem Schalter unter Einstellungen → Name, Tipps & Hilfe
Startet MoveEye ohne Fenster mit der Demo (eigener Ordner, freier Port) und prüft mit Playwright, Handy 390 × 844 und PC:
  1. /cams: Karte da, Tipp auf den Titel klappt auf / zu, das ✕ ist gross genug und im Bild
  2. ✕ auf /zones: Karte weg, Meldung sichtbar, die Karte klappt dabei nicht auf; auf /cams (andere Seite) und in einem
     zweiten Browser (anderes Gerät) auch weg
  3. Einstellungen → Name, Tipps & Hilfe: Schalter «Karten «Tipps & Tricks» auf den Seiten» aus; wieder an → die Karten sind da
  4. tips_level «off» → keine Karten; zurück auf «normal» → wieder da
  5. Anleitung de / en / fr / it / rm, «?»-Erklärung; keine JavaScript-Fehler

  python3 werkzeuge/tipps_ausblenden_test.py [--datei X.py] [--bilder ORDNER]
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

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
PASSWORT = "Tipps-" + base64.b16encode(os.urandom(5)).decode().lower()
FEHLER = []
MELDUNG = "Tipps ausgeblendet – zurückholen unter Name, Tipps & Hilfe"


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


KARTE = """() => { const d = document.getElementById('g2-tt'); if (!d || !d.getClientRects().length) return null;
  const x = d.querySelector('summary .g2-ttx'); const r = x ? x.getBoundingClientRect() : null;
  return {open: d.open, title: (d.querySelector('summary .g2-ttt') || {}).textContent || '', x: !!x,
          w: r ? r.width : 0, h: r ? r.height : 0, right: r ? r.right : 0, vw: innerWidth, label: x ? x.getAttribute('aria-label') : ''}; }"""
GELADEN = "() => !!window._g2 && !!document.querySelector('main')"


def seite(pg, base, path):
    pg.goto(base + path, wait_until="domcontentloaded")
    warte(pg, GELADEN, 15)
    warte(pg, "() => !!document.getElementById('g2-tt')", 4)
    pg.wait_for_timeout(400)
    return pg.evaluate(KARTE)


def api(pg, path, body):
    return pg.evaluate("""([p, b]) => fetch(p, {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(b)})
                          .then(r => r.json()).catch(e => ({ok: false, error: String(e)}))""", [path, body])


def teil(br, base, a, name, dev, jsf, seen):
    ctx = br.new_context(http_credentials={"username": "admin", "password": PASSWORT}, color_scheme="dark", **dev)
    ctx.add_init_script("try{localStorage.setItem('mw-lang','de');" + seen + "}catch(e){}")
    pg = ctx.new_page()
    pg.on("pageerror", lambda e: jsf.append(str(e)[:300]))
    # 1. the card on /cams
    k = seite(pg, base, "/cams")
    pruef(bool(k) and k["x"] and "Tipps & Tricks" in k["title"] and k["w"] >= 40 and k["h"] >= 40 and k["right"] <= k["vw"] + 1
          and k["label"] == "Tipps ausblenden", "%s /cams: Karte mit ✕ (gross genug, im Bild, %s)" % (name, k))
    if k:
        pg.locator("#g2-tt summary .g2-ttt").click(); pg.wait_for_timeout(300)
        o1 = pg.evaluate("() => document.getElementById('g2-tt').open")
        pg.locator("#g2-tt summary .g2-ttt").click(); pg.wait_for_timeout(300)
        o2 = pg.evaluate("() => document.getElementById('g2-tt').open")
        pruef(o1 is True and o2 is False, "%s Tipp auf den Titel klappt auf und zu" % name)
        if a.bilder:
            pg.screenshot(path=os.path.join(a.bilder, "karte_%s.png" % name))
    # 2. ✕ on /zones
    k = seite(pg, base, "/zones")
    pruef(bool(k) and k["x"], "%s /zones: Karte mit ✕ da" % name)
    if k:
        auf = []
        pg.evaluate("() => document.getElementById('g2-tt').addEventListener('toggle', () => window._ttToggled = true)")
        pg.locator("#g2-tt summary .g2-ttx").click()
        weg = warte(pg, "() => !document.getElementById('g2-tt')", 6)
        msg = pg.evaluate("() => { const m = document.getElementById('g2-ttmsg'); return m && m.getClientRects().length ? m.textContent : ''; }")
        auf = pg.evaluate("() => !!window._ttToggled")
        pruef(weg and MELDUNG in msg and not auf, "%s ✕ blendet die Karte aus, Meldung «%s», klappt nicht auf (%s)" % (name, msg, auf))
        if a.bilder:
            pg.screenshot(path=os.path.join(a.bilder, "ausgeblendet_%s.png" % name))
    pruef(seite(pg, base, "/zones") is None and seite(pg, base, "/cams") is None, "%s nach dem ✕: keine Karte auf /zones und /cams" % name)
    ctx2 = br.new_context(http_credentials={"username": "admin", "password": PASSWORT}, viewport={"width": 1280, "height": 800})
    ctx2.add_init_script("try{localStorage.setItem('mw-lang','de');" + seen + "}catch(e){}")
    pg2 = ctx2.new_page(); pg2.on("pageerror", lambda e: jsf.append(str(e)[:300]))
    pruef(seite(pg2, base, "/tools") is None, "%s anderes Gerät (zweiter Browser): keine Karte auf /tools" % name)
    ctx2.close()
    # 3. the switch under Settings → Device & help
    pg.goto(base + "/settings?open=sec%3ADevice%20%26%20help", wait_until="domcontentloaded")
    ok = warte(pg, "() => { const c = document.querySelector('[data-key=\"tips_cards\"] input[type=checkbox], input[type=checkbox][data-key=\"tips_cards\"]'); return !!c; }", 15)
    st = pg.evaluate("""() => { const c = document.querySelector('[data-key="tips_cards"] input[type=checkbox], input[type=checkbox][data-key="tips_cards"]');
        if (!c) return null; const row = c.closest('[data-key]') || c.parentElement; return {checked: c.checked, label: row.textContent.trim().slice(0, 80)}; }""")
    pruef(ok and st and st["checked"] is False and "Karten «Tipps & Tricks» auf den Seiten" in st["label"],
          "%s Einstellungen: Schalter «Karten «Tipps & Tricks» auf den Seiten» ist aus (%s)" % (name, st))
    if ok:
        pg.evaluate("""() => { const c = document.querySelector('[data-key="tips_cards"] input[type=checkbox], input[type=checkbox][data-key="tips_cards"]');
            c.scrollIntoView({block: 'center'}); c.click(); }""")
        pg.wait_for_timeout(1500)
    k = seite(pg, base, "/cams")
    if not k:                                          # the switch did not reach the Pi: back over the API (the test goes on)
        pruef(False, "%s Schalter wieder an → Karte auf /cams da" % name)
        api(pg, "/api/set", {"key": "tips_cards", "value": True}); k = seite(pg, base, "/cams")
    else:
        pruef(True, "%s Schalter wieder an → Karte auf /cams da" % name)
    pruef(bool(seite(pg, base, "/zones")), "%s … und auf /zones" % name)
    # 4. tips_level off
    r = api(pg, "/api/text", {"key": "tips_level", "value": "off"})
    pruef(r.get("ok") is not False and seite(pg, base, "/cams") is None and seite(pg, base, "/zones") is None,
          "%s «Erklärungen beim ersten Öffnen» = Aus: keine Karten (%s)" % (name, r))
    api(pg, "/api/text", {"key": "tips_level", "value": "normal"})
    pruef(bool(seite(pg, base, "/cams")), "%s Erklärungen wieder «Normal»: Karte da" % name)
    ctx.close()


def main():
    ap = argparse.ArgumentParser(description="Tipps & Tricks ausblenden")
    ap.add_argument("--datei", default="")
    ap.add_argument("--port", type=int, default=5197)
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
    tmp = tempfile.mkdtemp(prefix="mw_ttaus_")
    cfg = os.path.join(tmp, "mw"); os.makedirs(cfg)
    st = {"source": "demo", "extra_cams": [], "sim_on": False, "sim_url": "http://127.0.0.1:9", "sim_auto": False, "sim_autostart": False,
          "sim_autostart_v2": False, "sim_autoupd": False, "update_url": "", "lang": "de", "desktop_notice": False, "setup_done": True,
          "https_extra": False, "ui_simple": False, "tours_auto": False, "tip_of_day": False, "patrol": False}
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
        # 5. manual and «?» help
        h = get("/help")
        pruef("Tipps & Tricks ausblenden:" in h and "Hide tips & tricks:" in h, "Anleitung Deutsch / Englisch: «Tipps & Tricks ausblenden»")
        for L, w in (("fr", "Masquer les trucs & astuces"), ("it", "Nascondere consigli e trucchi"), ("rm", "Zuppentar cussegls e trics")):
            pruef(w in get("/i18n/%s.js?h=1" % L), "Anleitung %s: «%s»" % (L, w))
        src = open(datei, encoding="utf-8").read()
        pruef('"tips_level", "tips_cards"' in src and '"tips_cards": (' in src, "Einstellung tips_cards in «Name, Tipps & Hilfe» (Web und Fenster, 639c) mit «?»-Erklärung (586)")
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])
            seen = "localStorage.setItem('mw-tours-seen','[\"live\",\"protect\",\"history\",\"settings\",\"sim\",\"more\",\"cams\",\"zones\",\"tools\",\"place\"]');"
            jsf = []
            for name, dev in (("handy", dict(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)),
                              ("pc", dict(viewport={"width": 1366, "height": 900}))):
                teil(br, base, a, name, dev, jsf, seen)
            # «?» help of the setting in French (g2 data)
            ctx = br.new_context(http_credentials={"username": "admin", "password": PASSWORT})
            pg = ctx.new_page()
            pg.goto(base + "/manifest.webmanifest")
            x = pg.evaluate("() => fetch('/g2/ui.js?lang=fr').then(r => r.text())")
            pruef("Masquer les astuces" in x and "Astuces masquées" in x and "Le ✕ sur la carte" in x, "Französisch: ✕-Text, Meldung und «?»-Erklärung")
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
    print("Tipps-ausblenden-Test " + ("OK" if not FEHLER else "FEHLGESCHLAGEN (%d)" % len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
