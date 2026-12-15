#!/usr/bin/env python3
"""Test «Kopf fährt beim Scrollen als Ganzes weg» (Teil 639tb, Besitzer 12.12.2026, Variante B).

Beim Runterscrollen verschwindet alles bis unter die Unterreiter-Zeile zusammen (Logo/Version, Reiterleiste, Statusleiste,
Unterreiter-Zeile mit Suche); beim kleinsten Hochscrollen kommt alles zusammen zurück; am Seitenanfang immer da.
Ersetzt die alte Zeile «hdr-small» (nur ein Teil verschwand, der Inhalt sprang).

Startet MoveEye ohne Fenster mit der Demo und prüft mit Playwright:
  - Handy 390 × 844, /settings (das Fenster scrollt): weg -> Oberkante Inhalt = 0, Kopf ganz oben draussen; hoch -> ganz da;
    der Inhalt springt beim Wegfahren nicht; Zustand der Statusleiste / Reiterleiste bleibt; am Seitenanfang da.
  - PC 1280 × 800, /settings (eine Spalte scrollt selbst): weg -> Kopf draussen, «main» füllt das Fenster; hoch -> da.
  - PC 1280 × 800, /help (das Fenster scrollt, eine Seite über render_page).
  - «Bewegung reduzieren»: ohne Animation. Keine JavaScript-Fehler.

  python3 werkzeuge/kopf_scroll_test.py [--datei X.py] [--bilder ORDNER]   # Bildschirmfotos kopfscroll_*.png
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
PASSWORT = "Kopfscroll-" + base64.b16encode(os.urandom(5)).decode().lower()

# Lage des Kopfs und was ganz oben im Fenster liegt (x = Mitte); sc = der Scroller (Fenster oder Spalte)
LAGE = """(sel) => { const H = document.querySelector('header'), r = H.getBoundingClientRect(), m = document.querySelector('main');
  const sc = sel ? document.querySelector(sel) : null;
  const x = sel ? Math.round(sc.getBoundingClientRect().left + 40) : Math.round(innerWidth / 2);
  const oben = document.elementFromPoint(x, 3);
  const bar = document.getElementById('mwbar'), nav = document.querySelector('header .nav');
  return {top: Math.round(r.top), bottom: Math.round(r.bottom), h: Math.round(r.height), away: document.body.classList.contains('mwk-away'),
    obenImKopf: !!(oben && H.contains(oben)), obenTag: oben ? oben.tagName + (oben.id ? '#' + oben.id : '') : '',
    mainBottom: m ? Math.round(m.getBoundingClientRect().bottom) : null, mainTop: m ? Math.round(m.getBoundingClientRect().top) : null, ih: innerHeight,
    barBottom: bar && bar.getClientRects().length ? Math.round(bar.getBoundingClientRect().bottom) : null,
    navBottom: nav && nav.getClientRects().length ? Math.round(nav.getBoundingClientRect().bottom) : null,
    y: sel ? Math.round(sc.scrollTop) : Math.round(scrollY),
    dyn: [...H.querySelectorAll('.chips')].filter(e => e.getClientRects().length).reduce((a, e) => a + Math.round(e.getBoundingClientRect().height), 0),
    cls: [...document.body.classList].filter(c => /^mwb-|^mws-|nav|tabs/.test(c)).sort().join(' ')}; }"""

WEG = """() => { for (let i = 0; i < 3; i++) [...document.querySelectorAll('button')].filter(b => b.offsetParent && ['OK', 'Überspringen', 'Verstanden', 'Später', 'Schliessen'].includes(b.textContent.trim().replace(/ ?›$/, ''))).forEach(b => b.click());
  ['gd-card', 'g2-ov', 'g2-spot', 'g2-bub'].forEach(i => { const e = document.getElementById(i); if (e) e.remove(); }); }"""


def main():
    ap = argparse.ArgumentParser(description="Kopf fährt beim Scrollen als Ganzes weg")
    ap.add_argument("--datei", default="")
    ap.add_argument("--port", type=int, default=5147)
    ap.add_argument("--bilder", default="", help="Ordner für Bildschirmfotos (kopfscroll_*.png)")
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
    tmp = tempfile.mkdtemp(prefix="mw_kopfscroll_")
    cfg = os.path.join(tmp, "mw"); os.makedirs(cfg)
    st = {"source": "demo", "sim_on": False, "sim_url": "http://127.0.0.1:9", "sim_auto": False, "sim_autostart": False,
          "sim_autostart_v2": False, "sim_autoupd": False, "update_url": "", "lang": "de", "desktop_notice": False,
          "setup_done": True, "https_extra": False}
    with open(os.path.join(cfg, "motionwatch_settings.json"), "w") as f:
        json.dump({"cfg": st}, f)
    logf = open(os.path.join(tmp, "log.txt"), "w")
    p = subprocess.Popen([sys.executable, datei, "--headless", "--demo", "--port", str(a.port), "--bind", "127.0.0.1",
                          "--config", cfg, "--web-password", PASSWORT], stdout=logf, stderr=subprocess.STDOUT, cwd=tmp)
    base = "http://127.0.0.1:%d" % a.port
    fehler = []

    def pruef(ok, text):
        print(("  ok    " if ok else "  FEHLER ") + text, flush=True)
        if not ok:
            fehler.append(text)

    try:
        op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        for _i in range(240):
            if p.poll() is not None:
                sys.exit("MoveEye hat sich beendet:\n" + open(os.path.join(tmp, "log.txt"), errors="replace").read()[-3000:])
            try:
                op.open(base + "/manifest.webmanifest", timeout=2); break
            except Exception:
                time.sleep(1)
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])
            jsf = []
            for name, vp, pfad, sel in (("handy", (390, 844), "/settings", ""),
                                        ("pc", (1280, 800), "/settings", "[data-ks]"),
                                        ("pc_hilfe", (1280, 800), "/help", "")):
                mobil = vp[0] < 700
                ctx = br.new_context(viewport={"width": vp[0], "height": vp[1]}, is_mobile=mobil, has_touch=mobil,
                                     device_scale_factor=2 if mobil else 1,
                                     http_credentials={"username": "admin", "password": PASSWORT})
                ctx.add_init_script(LK_AUF); pg = ctx.new_page()
                pg.on("pageerror", lambda e: jsf.append(str(e)[:300]))
                lauf(pg, a, pruef, base, name, pfad, sel)
                ctx.close()
            # «Bewegung reduzieren»: keine Animation
            ctx = br.new_context(viewport={"width": 390, "height": 844}, reduced_motion="reduce",
                                 http_credentials={"username": "admin", "password": PASSWORT})
            ctx.add_init_script(LK_AUF); pg = ctx.new_page()
            pg.on("pageerror", lambda e: jsf.append(str(e)[:300]))
            pg.goto(base + "/settings", wait_until="domcontentloaded")
            warte(pg, "() => !!window.MWKS")
            dur = pg.evaluate("() => getComputedStyle(document.querySelector('header')).transitionDuration")
            pruef(all(float(x.strip().rstrip("s") or 0) == 0 for x in dur.split(",")), "Bewegung reduzieren: Kopf ohne Animation (%s)" % dur)
            ctx.close()
            br.close()
            pruef(not jsf, "keine JavaScript-Fehler %s" % jsf[:3])
        if p.poll() is not None:
            fehler.append("MoveEye ist während des Tests abgestürzt")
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
    print("Kopf-Scroll-Test " + ("OK" if not fehler else "FEHLGESCHLAGEN (%d)" % len(fehler)))
    return 1 if fehler else 0


def warte(pg, js, arg=None, s=20):
    t = time.time() + s
    while time.time() < t:
        if pg.evaluate(js, arg):
            return True
        pg.wait_for_timeout(150)
    return False


def lauf(pg, a, pruef, base, name, pfad, sel):
    def foto(n):
        if a.bilder:
            pg.screenshot(path=os.path.join(a.bilder, "kopfscroll_%s_%s.png" % (name, n)))

    def lage():
        return pg.evaluate(LAGE, sel)

    def ruhig():
        # 4.80.0: auf den Zustand warten statt einmal messen – der Kopf gleitet (0.28 s) und die Statusleiste kann eine Zeile
        # dazubekommen oder verlieren (neuer Wert vom Gerät); erst messen, wenn Lage und Höhe 0.45 s gleich bleiben
        a, t = lage(), time.time() + 6
        while time.time() < t:
            pg.wait_for_timeout(150)
            b = lage()
            if all(a[k] == b[k] for k in ("top", "h", "away", "cls", "dyn")):
                pg.wait_for_timeout(300)
                c = lage()
                if all(b[k] == c[k] for k in ("top", "h", "away", "cls", "dyn")):
                    return c
                b = c
            a = b
        return lage()

    pg.goto(base + pfad, wait_until="domcontentloaded")
    pruef(warte(pg, "() => !!window.MWKS && !!document.querySelector('header')"), "%s: Kopf-Scroll geladen (window.MWKS)" % name)
    pg.wait_for_timeout(1500)
    pg.evaluate(WEG)
    pg.wait_for_timeout(300)
    if sel:                                                      # die Spalte, die am meisten scrollt (Einstellungen: aside)
        pruef(warte(pg, """() => { const k = [...document.querySelectorAll('main>section,main>aside')].filter(e => e.clientHeight > 100)
            .sort((x, y) => (y.scrollHeight - y.clientHeight) - (x.scrollHeight - x.clientHeight))[0];
            if (!k || k.scrollHeight - k.clientHeight < 600) return false; k.setAttribute('data-ks', ''); return true; }"""),
              "%s: die Spalte ist lang genug zum Scrollen" % name)
        pg.evaluate("(s) => document.querySelector(s).scrollTop = 0", sel)
        box = pg.evaluate("(s) => { const r = document.querySelector(s).getBoundingClientRect(); return [r.left + 60, Math.min(innerHeight - 40, r.top + 200)]; }", sel)
    else:
        pg.evaluate("() => scrollTo(0, 0)")
        box = [pg.viewport_size["width"] / 2, pg.viewport_size["height"] / 2]
    if name == "handy" and pg.evaluate("() => !!document.getElementById('mwb-g-chips')"):
        pg.click("#mwb-g-chips")                                 # Statusleiste kompakt -> offen: der Zustand muss bleiben
        pg.wait_for_timeout(300)
    o = ruhig()
    if name == "handy":
        pruef("mwb-sum-open" in o["cls"], "%s: Statusleiste vor dem Scrollen offen (%r)" % (name, o["cls"]))
    pruef(o["top"] == 0 and not o["away"] and o["obenImKopf"], "%s: oben ist der ganze Kopf da (%s)" % (name, o))
    foto("1_oben")
    pg.mouse.move(box[0], box[1])
    # runter: in kleinen Schritten wie ein Finger / Mausrad
    for _ in range(8):
        pg.mouse.wheel(0, 120)
        pg.wait_for_timeout(60)
    pruef(warte(pg, "() => document.body.classList.contains('mwk-away')", s=5), "%s: beim Runterscrollen fährt der Kopf weg" % name)
    w = ruhig()                                                  # Animation fertig
    pruef(w["bottom"] <= 2 and not w["obenImKopf"], "%s: der ganze Block ist weg, Oberkante Inhalt = 0 (%s)" % (name, w))
    pruef(w["barBottom"] is None or w["barBottom"] <= 2, "%s: auch die Unterreiter-Zeile mit Suche ist weg (%s)" % (name, w["barBottom"]))
    pruef(w["navBottom"] is None or w["navBottom"] <= 2, "%s: auch die Reiterleiste ist weg (%s)" % (name, w["navBottom"]))
    pruef(w["cls"] == o["cls"], "%s: Zustand Statusleiste / Reiterleiste unverändert (%r -> %r)" % (name, o["cls"], w["cls"]))
    if sel:
        pruef(w["mainTop"] is not None and w["mainTop"] <= 2 and abs(w["mainBottom"] - w["ih"]) <= 2,
              "%s: die Spalten füllen das Fenster (main %s..%s, Fenster %s)" % (name, w["mainTop"], w["mainBottom"], w["ih"]))
    foto("2_gescrollt")
    # der Inhalt springt beim Wegfahren nicht: die Lage eines Elements in der Mitte bleibt (ohne zu scrollen)
    if not sel:
        r = pg.evaluate("""() => { const e = document.elementFromPoint(innerWidth / 2, innerHeight / 2), a = e.getBoundingClientRect().top;
            MWKS.show(); const b = e.getBoundingClientRect().top; return [Math.round(a), Math.round(b)]; }""")
        pruef(abs(r[0] - r[1]) <= 1, "%s: der Inhalt springt beim Ein-/Ausfahren nicht (%s)" % (name, r))
        pg.mouse.wheel(0, 120); pg.mouse.wheel(0, 120)
        warte(pg, "() => document.body.classList.contains('mwk-away')", s=5)
        pg.wait_for_timeout(500)
    # das kleinste Hochscrollen: alles zusammen zurück
    pg.mouse.wheel(0, -20)
    pruef(warte(pg, "() => !document.body.classList.contains('mwk-away')", s=5), "%s: kurz hochscrollen holt den Kopf zurück" % name)
    h = ruhig()
    pruef(h["top"] == 0 and h["obenImKopf"] and h["y"] > 200, "%s: der ganze Kopf ist wieder da, mitten in der Seite (%s)" % (name, h))
    # gleich hoch ohne die Statuswerte (.chips): deren Zeilenzahl hängt an den Werten des Geräts, nicht am Scrollen
    pruef(abs((h["h"] - h["dyn"]) - (o["h"] - o["dyn"])) <= 2 and h["cls"] == o["cls"],
          "%s: gleich hoch und im selben Zustand wie oben (%s / %s, Statuswerte %s / %s)" % (name, h["h"], o["h"], h["dyn"], o["dyn"]))
    if sel:
        pruef(abs(h["mainBottom"] - h["ih"]) <= 2, "%s: die Spalten reichen wieder genau bis unten (%s / %s)" % (name, h["mainBottom"], h["ih"]))
    foto("3_hochgescrollt")
    # ganz nach oben: da (und bleibt da)
    if sel:
        pg.evaluate("(s) => document.querySelector(s).scrollTop = 0", sel)
    else:
        pg.evaluate("() => scrollTo(0, 0)")
    e = ruhig()
    pruef(e["top"] == 0 and not e["away"], "%s: am Seitenanfang ist der Kopf da (%s)" % (name, e))


# 639wl (4.96.0): long pages are folded at the first visit (Einstellungen, Morse, Blinki, Gästeseite) - this test needs their content visible
LK_AUF = ("addEventListener('DOMContentLoaded', () => { const f = () => document.querySelectorAll('#ms-list details.lkm:not([open]), details[data-lk]:not([open]),"
          " details.lki:not([open]), details.bks-g:not([open])').forEach(d => { d.open = true; });"
          " f(); new MutationObserver(f).observe(document.body, {childList: true, subtree: true}); })")


if __name__ == "__main__":
    sys.exit(main())
