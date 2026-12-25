#!/usr/bin/env python3
"""MoveEye: Test Ebenen-Knopf und «📌 Setzen» auf /karte (Teil 639zzzzzzzzzzzzzvd; Besitzer 23.12.2026).

  python3 werkzeuge/karte_menue_test.py [--web karte-web-2.zip] [--bilder ORDNER] [--datei X.py]

Schweiz (Test-Dateien von karten_test.py) und Bergtal (erfundenes Tal von bergkarte_test.py) in einem MoveEye:
  * ein Knopf statt der alten Umschalter, Kacheln nur für das, was da ist, Kartenwahl und 2D / 3D wirken wie bisher
  * «Höhe» ohne die Funktionen der Höhenansicht: keine Kachel; mit einem Ersatz (K.hoeheDa, K.hoeheArt …): Kachel, «Linien | Fläche»,
    das Ereignis «kq-ansicht» führt das Menü nach
  * Tipp auf die Karte und Esc schliessen nur: kein Punkt gewählt, keine Route und kein «Setzen» verändert, Vollbild bleibt
  * «📌 Setzen» unter der Karte, im Vollbild als Knopf auf der Karte
  * Handy und iPad hoch / quer, Liste (apple), Klassisch und Kacheln, hell / dunkel, Nacht-Rot, fünf Sprachen: im Kasten, Tippflächen ab 44 px
"""
import argparse
import base64
import json
import os
import shutil
import socket
import sys
import tempfile
import time
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import karten_test as KA                                 # noqa: E402  (Test-Karte Schweiz)
import bergkarte_test as BG                              # noqa: E402  (erfundenes Tal)
from karte_vollbild_test import OHNE_FS                  # noqa: E402
FEHLER = []
ERSATZ = """() => { const K = KQ; let art = 'linien'; const p = K.pref, s = K.setPref; let h = false; window.HA = [];
  const ev = () => document.dispatchEvent(new CustomEvent('kq-ansicht'));
  K.hoeheDa = () => true; K.pref = () => h ? 'hoehe' : p(); K.hoeheArt = () => art; K.setHoeheArt = v => { art = v; HA.push(v); ev(); };
  K.setPref = v => { h = v === 'hoehe'; HA.push(v); if (!h) s(v); ev(); }; ev(); }"""
LAGE = """() => { const R = e => e.getBoundingClientRect(), m = R(document.getElementById('kq-map')), p = R(document.getElementById('kbm')), n = document.querySelector('#kq-map .maplibregl-ctrl-top-right');
  const c = [...n.querySelectorAll('button')].map(R), b = [...document.querySelectorAll('#kbm button')];
  const tief = b.map(x => { const r = R(x), z = getComputedStyle(x, '::after'); return r.height + (z.content !== 'none' ? 6 : 0); });
  return {innen: p.left >= m.left && p.right <= m.right && p.top >= m.top && p.bottom <= m.bottom + 0.5, frei: c.every(r => r.left >= p.right - 0.5 || r.top >= p.bottom || r.bottom <= p.top),
    tipp: Math.min(...tief, ...c.map(r => Math.min(r.width, r.height)), R(document.getElementById('kbm-b')).width), breit: b.every(x => x.scrollWidth <= x.clientWidth + 1 && R(x).width >= 44),
    seite: document.documentElement.scrollWidth <= innerWidth + 1, rollt: document.getElementById('kbm').scrollHeight - document.getElementById('kbm').clientHeight, hoch: p.height}; }"""


def ok(c, what):
    print(("  ✓ " if c else "  ✗ ") + what, flush=True)
    if not c:
        FEHLER.append(what)
    return c


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--datei")
    ap.add_argument("--web")
    ap.add_argument("--bilder")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or KA.neueste_datei())
    print(f"Karte: Ebenen-Knopf · {os.path.basename(datei)}", flush=True)
    from playwright.sync_api import sync_playwright
    from piper_test import Srv
    tmp = tempfile.mkdtemp(prefix="mw_kmenue_")
    p = None
    try:
        web = BG.web_zip(a.web, tmp)
        _P, rel, pins, _tiles = KA.dateien_bauen(tmp, web)
        _zp, data, unp = BG.paket_bauen(BG.erfundenes_tal(os.path.join(tmp, "exp")), web, os.path.join(tmp, "out"))
        srv = Srv()
        for f in pins.values():
            srv.files["/" + f["tag"] + "/" + f["name"]] = open(os.path.join(rel, f["name"]), "rb").read()
        srv.files["/%s/%s" % (BG.BP.TAG, BG.BP.NAME)] = data
        t1, t2 = os.path.join(tmp, "p1"), os.path.join(tmp, "run")
        os.makedirs(t1); os.makedirs(t2)
        d2 = BG.gepatcht(KA.gepatcht(datei, t1, pins, srv.url), t2, data, unp, srv.url)
        shutil.rmtree(t1, ignore_errors=True)
        with socket.socket() as sk:
            sk.bind(("127.0.0.1", 0)); port = sk.getsockname()[1]
        PW = "Menue-" + os.urandom(4).hex()
        p, _cfg = KA.starte(d2, t2, port, PW, {"latitude": KA.SEON[0], "longitude": KA.SEON[1]})
        base = f"http://127.0.0.1:{port}"
        op = urllib.request.build_opener(urllib.request.ProxyHandler({}))

        def req(path, d=None):
            hd = {"Authorization": "Basic " + base64.b64encode(f"admin:{PW}".encode()).decode(), "Content-Type": "application/json", "Origin": base}
            r = urllib.request.Request(base + path, data=json.dumps(d).encode() if d is not None else None, headers=hd)
            try:
                with op.open(r, timeout=120) as x:
                    return x.status, json.loads(x.read() or b"{}")
            except urllib.error.HTTPError as e:
                return e.code, {}
        for _i in range(240):
            if p.poll() is not None:
                sys.exit("MoveEye beendet:\n" + open(os.path.join(t2, "log.txt")).read()[-3000:])
            try:
                if req("/api/karte")[0] == 200:
                    break
            except Exception:
                pass
            time.sleep(1)
        for api in ("/api/karte", "/api/karte/berg"):
            req(api, {"action": "install"})
            for _i in range(240):
                if req(api)[1].get("on"):
                    break
                time.sleep(0.5)
            ok(req(api)[1].get("on"), f"{api}: Test-Karte installiert")
        time.sleep(2.5)
        if a.bilder:
            os.makedirs(a.bilder, exist_ok=True)
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=KA.ARGS)
            aussen, errs = [], []

            def seite(vp, stil="apple", theme="dark", lang="de", nacht=False, welt="ch", echt_fs=False):
                mob = min(vp) < 900
                req("/api/ui", {"set": {"mw-stil": stil, "mw-lang": lang, "mw-theme": theme, "mw-night": "1" if nacht else "0"}})   # these hold for every device
                ctx = br.new_context(viewport={"width": vp[0], "height": vp[1]}, is_mobile=mob, has_touch=mob, device_scale_factor=2 if mob else 1,
                                     http_credentials={"username": "admin", "password": PW}, locale="de-CH")
                ctx.add_init_script("try{const L=localStorage;L.setItem('mw-lang','%s');L.setItem('mw-theme','%s');L.setItem('mw-stil','%s');L.setItem('mw-sheet','page');%s"
                                    "L.setItem('mw-tours-seen','[\"live\",\"more\",\"guest\",\"settings\",\"rec\",\"history\",\"sim\",\"protect\",\"zones\",\"cams\",\"place\",\"tools\"]')}catch(e){}"
                                    % (lang, theme, stil, "L.setItem('mw-night','1');" if nacht else "") + ("" if echt_fs else OHNE_FS))
                ctx.route("**/*", lambda r: r.continue_() if r.request.url.startswith((base, "data:", "blob:")) else (aussen.append(r.request.url[:120]), r.abort()))
                pg = ctx.new_page()
                pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
                pg.goto(base + "/karte?welt=" + welt + ("&z=13" if welt == "ch" else ""))
                pg.wait_for_function("() => window.KQMAP && KQMAP.loaded() && window.BK && BK.mode === '%s'" % welt, timeout=90000)
                pg.wait_for_selector("#kq-setz:not([hidden]) #eo-bar" if welt == "ch" else "#kbm-b", state="attached", timeout=20000)
                pg.evaluate("() => document.getElementById('kq-map').scrollIntoView({block: 'center'})"); pg.wait_for_timeout(500)
                return ctx, pg, (lambda s: pg.tap(s)) if mob else (lambda s: pg.click(s))

            def bild(pg, name):
                if a.bilder:                                                   # without the names of the test data
                    pg.evaluate("() => KQMAP.getStyle().layers.forEach(l => { if (l.type === 'symbol') KQMAP.setLayoutProperty(l.id, 'visibility', 'none'); })"); pg.wait_for_timeout(400)
                    pg.screenshot(path=os.path.join(a.bilder, name + ".png"))

            def karte(pg):                                                     # a real tap on the map, low in the middle, beside the menu and the buttons
                r = pg.evaluate("() => { const r = document.getElementById('kq-map').getBoundingClientRect(); return [r.left + r.width * .82, r.top + r.height * .9]; }")
                pg.touchscreen.tap(*r); pg.wait_for_timeout(450)
            offen = "() => !document.getElementById('kbm').hidden"
            stand = "() => JSON.stringify([document.getElementById('kq-info').textContent, document.getElementById('kq-btns').hidden, document.querySelectorAll('.kt-pt').length, !!document.getElementById('eo-hint'), document.querySelectorAll('.eo-m').length])"
            kacheln = "() => [...document.querySelectorAll('#kbm-maps button')].map(b => b.dataset.v + (b.getAttribute('aria-pressed') === 'true' ? '*' : ''))"

            # ---- Switzerland on the phone
            ctx, pg, tap = seite((390, 844))
            ok(pg.locator(".kq-sw,#kq-3d,#kq-map>#eo-bar").count() == 0 and pg.locator("#kbm-b").is_visible() and not pg.evaluate(offen), "Schweiz: ein Ebenen-Knopf, die alten Umschalter und die Leiste auf der Karte sind weg, Menü zu")
            bild(pg, "handy_apple_dunkel_zu")
            print("  Seitenlänge am Handy: %.1f Bildschirme" % pg.evaluate("() => document.documentElement.scrollHeight / innerHeight"), flush=True)
            if pg.evaluate("() => typeof KQ.hoeheDa === 'function' && KQ.hoeheDa()"):      # the part of the height map is there: once with the real one
                tap("#kbm-b"); tap("#kbm-maps [data-v=hoehe]"); pg.wait_for_timeout(1500)
                e1 = pg.evaluate("() => KQ.pref() === 'hoehe' && localStorage.getItem('mw-kq-style') === 'hoehe' && KQ.hoeheArt()"); tap("#kbm-art-flaeche"); pg.wait_for_timeout(500)
                ok(e1 == "linien" and pg.evaluate("() => KQ.hoeheArt()") == "flaeche" and pg.get_attribute("#kbm-art-flaeche", "aria-pressed") == "true", "echte Höhenansicht: Höhe, Linien, Fläche über das Menü")
                bild(pg, "handy_apple_dunkel_hoehe_echt"); tap("#kbm-art-linien"); tap("#kbm-maps [data-v=topo]"); pg.keyboard.press("Escape"); pg.wait_for_timeout(800)
            pg.evaluate("() => { if (KQ.hoeheDa) KQ.hoeheDa = () => false; }")                                       # from here without it, later with the stand-in
            s0 = pg.evaluate(stand); tap("#kbm-b")
            ok(pg.evaluate(kacheln) == ["std", "topo*"] and pg.get_attribute("#kbm-b", "aria-expanded") == "true", f"Kacheln nur, was da ist: {pg.evaluate(kacheln)} (keine Höhe, kein swisstopo)")
            ok(pg.inner_text("#kbm").split("\n") == ["Karte", "Standard", "Topo", "Ansicht", "2D", "3D"], "Texte des Menüs deutsch")
            tap("#kbm-maps [data-v=std]")
            ok(pg.evaluate("() => KQ.cur() === 'std' && localStorage.getItem('mw-kq-style') === 'std'") and pg.evaluate(kacheln)[0] == "std*" and pg.evaluate(offen), "Standard gewählt und gemerkt, Menü bleibt offen")
            tap("#kbm-maps [data-v=topo]")
            karte(pg)
            ok(not pg.evaluate(offen) and pg.evaluate(stand) == s0, "Tipp auf die Karte schliesst nur, kein Punkt gewählt")
            karte(pg)
            ok(pg.evaluate("() => !document.getElementById('kq-btns').hidden"), "der nächste Tipp wählt wieder einen Punkt")
            tap("#kbm-b"); s1 = pg.evaluate(stand); pg.keyboard.press("Escape"); pg.wait_for_timeout(200)
            ok(not pg.evaluate(offen) and pg.evaluate(stand) == s1 and pg.evaluate("() => document.activeElement.id === 'kbm-b'"), "Esc schliesst, der Knopf hat den Fokus")
            tap("#kbm-b")
            r = pg.evaluate("() => { const r = document.getElementById('kq-map').getBoundingClientRect(); return [r.left + r.width * .8, r.top + r.height * .8, KQMAP.getCenter().lng]; }")
            pg.evaluate("""([x, y]) => { const s = document.getElementById('kbm-scrim'), o = (t, d) => s.dispatchEvent(new PointerEvent(t, {bubbles: true, pointerType: 'touch', clientX: x - d, clientY: y})); o('pointerdown', 0); o('pointerup', 60); }""", r[:2])
            ok(not pg.evaluate(offen) and pg.evaluate("() => KQMAP.getCenter().lng") == r[2], "Wischen auf der Karte schliesst auch, die Karte bleibt stehen")
            # drawing a route
            pg.evaluate("() => document.getElementById('kt-new').click()"); pg.wait_for_selector("#kt-bar", timeout=10000)
            pg.evaluate("() => document.getElementById('kq-map').scrollIntoView({block: 'center'})"); pg.wait_for_timeout(400)
            karte(pg); n1 = pg.locator(".kt-pt").count(); tap("#kbm-b"); karte(pg)
            z = pg.evaluate("() => [document.querySelectorAll('.kt-pt').length, KT.busy, !!document.getElementById('kt-bar'), document.getElementById('kbm').hidden]")
            ok(n1 == 1 and z == [1, True, True, True], f"Route zeichnen: der Tipp zum Schliessen setzt keinen Punkt ({n1} → {z[0]})")
            tap("#kbm-b"); pg.keyboard.press("Escape"); ok(pg.evaluate("() => KT.busy && document.querySelectorAll('.kt-pt').length === 1"), "Route zeichnen: Esc ändert nichts")
            pg.evaluate("() => document.getElementById('kt-dback').click()"); pg.wait_for_timeout(300)
            # 3D
            tap("#kbm-b"); tap("#kbm-view-3d"); ok(pg.evaluate("() => K3.d3 && localStorage.getItem('mw-kq-3d') === '1'") and pg.get_attribute("#kbm-view-3d", "aria-pressed") == "true", "3D ein, gemerkt")
            tap("#kbm-view-2d"); ok(pg.evaluate("() => !K3.d3") and pg.get_attribute("#kbm-view-2d", "aria-pressed") == "true", "zurück auf 2D")
            pg.evaluate("() => { K3._s = K3.src; K3.src = () => null; }"); tap("#kbm-view-3d")
            ok(pg.locator("#kq-3dhint").is_visible() and not pg.evaluate(offen) and pg.evaluate("() => !K3.d3"), "3D ohne Höhendaten: der Hinweis ist zu sehen, das Menü geht zu")
            pg.evaluate("() => { K3.src = K3._s; document.getElementById('kq-3dhint').hidden = true; }")
            # the height map (stand-in) and swisstopo
            tap("#kbm-b"); pg.evaluate("() => { KQ.sw = true; }"); pg.evaluate(ERSATZ); pg.wait_for_timeout(150)
            ok(pg.evaluate(kacheln) == ["std", "topo*", "hoehe", "swt"] and pg.locator("#kbm-art").count() == 0, "mit Ersatz: vier Kacheln, «Linien | Fläche» noch nicht")
            tap("#kbm-maps [data-v=hoehe]"); pg.wait_for_timeout(150)
            ok(pg.evaluate(kacheln)[2] == "hoehe*" and pg.locator("#kbm-art button").all_inner_texts() == ["Linien", "Fläche"] and pg.get_attribute("#kbm-art-linien", "aria-pressed") == "true", "Höhe gewählt: «Höhe zeigen als Linien | Fläche»")
            bild(pg, "handy_apple_dunkel_offen")
            tap("#kbm-art-flaeche"); ok(pg.evaluate("() => HA.join()") == "hoehe,flaeche" and pg.get_attribute("#kbm-art-flaeche", "aria-pressed") == "true", "Fläche: K.setHoeheArt gerufen")
            pg.evaluate("() => KQ.setHoeheArt('linien')"); ok(pg.get_attribute("#kbm-art-linien", "aria-pressed") == "true", "Ereignis «kq-ansicht»: das Menü folgt")
            lg = pg.evaluate(LAGE); ok(lg["innen"] and lg["frei"] and lg["tipp"] >= 44 and lg["breit"] and lg["seite"], f"Handy hoch: Menü im Kasten, rechte Knöpfe frei, Tippflächen ab 44 px ({lg})")
            tap("#kbm-maps [data-v=topo]"); ok(pg.locator("#kbm-art").count() == 0, "Topo: «Linien | Fläche» wieder weg"); pg.keyboard.press("Escape")
            # «Setzen» under the map
            n0 = pg.locator(".eo-m").count()
            ok(pg.evaluate("() => { const m = document.getElementById('kq-map').getBoundingClientRect(), s = document.getElementById('kq-setz').getBoundingClientRect(); return s.top >= m.bottom; }")
               and not pg.locator("#eo-bar").is_visible() and pg.inner_text("#kq-setz summary").replace("\n", " ").startswith("📌 Setzen: Zelt, Velo, Feuerstelle"), "«📌 Setzen» liegt unter der Karte, zugeklappt")
            tap("#kq-setz summary"); pg.wait_for_timeout(300)
            ok(pg.locator("#eo-bar button").count() == 10 and pg.locator("#eo-bar button[data-sym=tent]").is_visible(), "aufgeklappt: alle 9 Symbole und das eigene")
            pg.evaluate("() => document.getElementById('kq-setz').scrollIntoView({block: 'center'})"); pg.wait_for_timeout(200); bild(pg, "handy_apple_dunkel_setzen")
            tap("#eo-bar button[data-sym=tent]"); pg.wait_for_selector("#eo-hint", timeout=5000); pg.wait_for_timeout(900)
            ok(pg.evaluate("() => { const r = document.getElementById('eo-hint').getBoundingClientRect(), b = document.getElementById('kbm-b').getBoundingClientRect(); const h = document.querySelector('header'); return r.top >= (h ? h.getBoundingClientRect().bottom : 0) && r.bottom < innerHeight && r.left >= b.right; }"), "Symbol gewählt: Karte mit Hinweis im Bild, neben dem Knopf"); bild(pg, "handy_apple_dunkel_hinweis")
            s1 = pg.evaluate(stand); tap("#kbm-b"); karte(pg)
            ok(pg.evaluate(stand) == s1 and not pg.evaluate(offen), "Setzen läuft: der Tipp zum Schliessen setzt nichts")
            karte(pg); pg.wait_for_selector("#eo-card", timeout=10000); pg.wait_for_timeout(500)
            ok(pg.locator(".eo-m").count() == n0 + 1, "der nächste Tipp setzt das Zelt"); pg.evaluate("() => document.getElementById('eo-cx').click()")
            # full screen (fixed over the page like the iPhone)
            tap("#kq-full"); pg.wait_for_function("() => document.getElementById('kq-map').classList.contains('kq-fsp')", timeout=10000); pg.wait_for_timeout(700)
            ok(pg.locator("#kbm-setz").is_visible() and not pg.locator("#eo-bar").is_visible(), "Vollbild: Knopf 📌, Symbole noch zu"); bild(pg, "handy_apple_dunkel_vollbild")
            tap("#kbm-setz"); ok(pg.locator("#kq-map>#eo-bar button").count() == 10 and pg.locator("#eo-bar button[data-sym=custom]").is_visible(), "Vollbild: 📌 öffnet die Symbole auf der Karte"); bild(pg, "handy_apple_dunkel_vollbild_setzen")
            tap("#kbm-b"); ok(pg.evaluate(offen) and not pg.locator("#eo-bar").is_visible(), "Vollbild: nur eines von beiden offen"); bild(pg, "handy_apple_dunkel_vollbild_offen")
            pg.keyboard.press("Escape"); ok(not pg.evaluate(offen) and pg.evaluate("() => document.getElementById('kq-map').classList.contains('kq-fsp')"), "Vollbild: Esc schliesst zuerst nur das Menü")
            tap("#kbm-setz"); tap("#eo-bar button[data-sym=fire]"); pg.wait_for_selector("#eo-hint", timeout=5000)
            ok(not pg.locator("#eo-bar").is_visible(), "Vollbild: Symbol gewählt, die Karte ist frei"); karte(pg); pg.wait_for_selector("#eo-card", timeout=10000); pg.wait_for_timeout(500)
            ok(pg.locator(".eo-m").count() == n0 + 2, "Vollbild: Feuerstelle gesetzt"); pg.evaluate("() => document.getElementById('eo-cx').click()")
            pg.keyboard.press("Escape"); pg.wait_for_timeout(500)
            ok(pg.evaluate("() => !document.getElementById('kq-map').classList.contains('kq-fs') && !!document.querySelector('#kq-setz-in>#eo-bar')") and not pg.locator("#kbm-setz").is_visible(), "Vollbild zu: «Setzen» wieder unter der Karte")
            ctx.close()

            # ---- Bergtal
            ctx, pg, tap = seite((390, 844), welt="berg")
            pg.evaluate("() => { if (KQ.hoeheDa) KQ.hoeheDa = () => false; }"); s0 = pg.evaluate("() => document.getElementById('kq-info').textContent"); tap("#kbm-b")
            ok(pg.locator("#kbm-maps").count() == 0 and pg.locator("#kbm-view button").count() == 2, "Bergtal: nur «Ansicht» (eine Karte)")
            tap("#kbm-view-3d"); ok(pg.evaluate("() => BK.d3 && !!KQMAP.getTerrain() && localStorage.getItem('mw-bk-3d') === '1'") and pg.get_attribute("#kbm-view-3d", "aria-pressed") == "true", "Bergtal: 3D ein")
            tap("#kbm-view-2d"); ok(pg.evaluate("() => !BK.d3 && !KQMAP.getTerrain()"), "Bergtal: 2D")
            pg.evaluate(ERSATZ); pg.wait_for_timeout(150); ok(pg.evaluate(kacheln) == ["topo*", "hoehe"], "Bergtal mit Ersatz: Topo und Höhe")
            tap("#kbm-maps [data-v=hoehe]"); ok(pg.locator("#kbm-art").count() == 1, "Bergtal: «Linien | Fläche»"); bild(pg, "handy_apple_dunkel_bergtal")
            karte(pg); ok(not pg.evaluate(offen) and pg.evaluate("() => document.getElementById('kq-info').textContent") == s0, "Bergtal: Tipp auf die Karte schliesst nur")
            ctx.close()

            # ---- sizes, looks, languages (menu with everything in it)
            for name, vp, stil, theme, lang, nacht in (("handy_quer", (844, 390), "apple", "dark", "de", False), ("handy_klassisch_hell", (390, 844), "classic", "light", "fr", False),
                                                       ("handy_apple_hell", (390, 844), "apple", "light", "it", False), ("handy_klassisch_dunkel", (390, 844), "classic", "dark", "rm", False),
                                                       ("handy_nacht", (390, 844), "apple", "dark", "en", True), ("ipad_hoch", (820, 1180), "apple", "light", "de", False),
                                                       ("ipad_quer", (1180, 820), "classic", "dark", "fr", False), ("pc", (1366, 900), "apple", "dark", "de", False),
                                                       ("handy_kacheln_dunkel", (390, 844), "kacheln", "dark", "de", False), ("ipad_kacheln_hell", (820, 1180), "kacheln", "light", "rm", False)):
                ctx, pg, tap = seite(vp, stil, theme, lang, nacht)
                pg.evaluate("() => { KQ.sw = true; }"); pg.evaluate(ERSATZ); pg.evaluate("() => KQ.setPref('hoehe')"); tap("#kbm-b"); pg.wait_for_timeout(300)
                lg = pg.evaluate(LAGE); tx = pg.locator("#kbm .u-sub").all_inner_texts() + pg.locator("#kbm-art button").all_inner_texts()
                soll = {"de": "Fläche", "fr": "Surfaces", "it": "Superfici", "rm": "Surfatschas", "en": "Areas"}[lang]
                ok(lg["innen"] and lg["frei"] and lg["tipp"] >= 44 and lg["breit"] and lg["seite"] and tx[-1] == soll, f"{name} {vp} {lang}: Menü passt, Text «{tx[-1]}» ({lg})")
                bild(pg, name)
                if name in ("handy_quer", "ipad_quer"):
                    pg.keyboard.press("Escape"); tap("#kq-full"); pg.wait_for_timeout(900); tap("#kbm-b"); lg = pg.evaluate(LAGE)
                    ok(lg["innen"] and lg["frei"] and lg["tipp"] >= 44, f"{name} Vollbild: Menü passt ({lg})"); bild(pg, name + "_vollbild")
                ctx.close()
            ctx, pg, tap = seite((1366, 900), echt_fs=True)                      # the real Fullscreen API
            tap("#kq-full"); pg.wait_for_function("() => document.fullscreenElement && document.fullscreenElement.id === 'kq-map'", timeout=10000); pg.wait_for_timeout(500)
            tap("#kbm-b"); a1 = pg.locator("#kbm").is_visible(); tap("#kbm-b"); tap("#kbm-setz")
            ok(a1 and pg.locator("#kq-map>#eo-bar").is_visible(), "Fullscreen API: Menü und Symbole auf der Karte")
            ctx.close()
            ok(not errs, "keine JS-Fehler" + (f" ({errs[:3]})" if errs else ""))
            ok(not aussen, "keine Anfrage nach aussen" + (f" ({aussen[:3]})" if aussen else ""))
            br.close()
    finally:
        if p:
            p.terminate()
            try:
                p.wait(20)
            except Exception:
                p.kill()
        shutil.rmtree(tmp, ignore_errors=True)
    FEHLER.extend(BG.FEHLER + KA.FEHLER)
    print("\n%s: %d Fehler" % ("OK" if not FEHLER else "FEHLER", len(FEHLER)), flush=True)
    for f in FEHLER:
        print("  ✗", f)
    sys.exit(1 if FEHLER else 0)


if __name__ == "__main__":
    main()
