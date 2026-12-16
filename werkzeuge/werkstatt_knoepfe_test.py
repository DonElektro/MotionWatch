#!/usr/bin/env python3
"""Test «Bauen › Verkabeln»: die Knöpfe «📌 Pin-Belegung (Pi 5)» und «⚡ Stromlaufplan» (Teil 639we, MoveEye 5.1.0).

Besitzer 16.12.2026: «in der Werkstatt zwei Knöpfe nicht funktionieren» – auf dem iPhone (Mehr › Bauen, Gehäuse v7 Beta-3, Reiter
«Verkabeln») passiert beim Tippen gar nichts, auf dem iPad geht es. In Chromium nicht nachstellbar; vermutete Ursache: die Reiterleiste
scrollte nur auf dem Handy seitlich und klebt oben (eigene Scroll-Ebene in WebKit) – ab 5.1.0 bricht sie überall um. Dazu robuster:
Klick-Zuhörer statt onclick, zuerst gebunden, eigenes Fenster mit ×, wenn die Hülle ablehnt, Hinweis, wenn das Bild nicht lädt.

  python3 werkzeuge/werkstatt_knoepfe_test.py [--datei X.py] [--bilder ORDNER]

Browser (Playwright): iPhone-Grösse 390 × 844 (Touch, DPR 3, iPhone-Kennung) und iPad 820 × 1180, aus Mehr im Fenster (Hülle) und
direkt, v6 und v7: Reiterleiste ohne seitliches Scrollen; an 15 Punkten jedes Knopfes liegt der Knopf oben; Tippen öffnet das Bild in
der Hülle (Titel, ×), × schliesst; Hülle lehnt ab -> eigenes Fenster mit sichtbarem ×, × schliesst; Bild lädt nicht -> Hinweis, Antippen
lädt nochmals; ein Fehler beim Aufbau der «Spezialteile» nimmt den Knöpfen die Funktion nicht; keine Knöpfe mit onclick-Attribut.
"""
import argparse, base64, glob, os, re, sys, tempfile, threading, shutil

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
PW = "Knoepfe-" + base64.b16encode(os.urandom(4)).decode().lower()
FAIL = []
IPHONE_UA = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1"
WEG = "() => { const g = document.getElementById('gd-card'); if (g) g.style.display = 'none'; ['g2-ov', 'g2-spot', 'g2-bub'].forEach(i => { const e = document.getElementById(i); if (e) e.remove(); }); }"
TOP = """b => { const e = document.getElementById('wu-b-' + b); if (!e) return ['fehlt']; const r = e.getBoundingClientRect(), bad = [];
  for (const fx of [0.08, 0.3, 0.5, 0.7, 0.92]) for (const fy of [0.15, 0.5, 0.85]) { const h = document.elementFromPoint(r.x + r.width * fx, r.y + r.height * fy);
    if (!h || !(h === e || e.contains(h))) bad.push(h ? (h.id || h.tagName) : 'null'); }
  return bad; }"""


def ok(c, what):
    print(("  ✓ " if c else "  ✗ ") + what, flush=True)
    if not c:
        FAIL.append(what)
    return c


def neueste():
    c = sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")), key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])
    return [p for p in c if not p.endswith("3_0_2.py")][-1]


def bar_title(pg):
    return pg.evaluate("() => { const w = document.querySelector('.fx-win'); const b = w && w.querySelector(':scope > .fx-bar > b'); return b ? b.textContent.trim() : ''; }")


def oeffnen(pg, base, huelle, linie):
    if huelle:
        pg.goto(base + "/more", wait_until="domcontentloaded")
        pg.wait_for_function("() => window.MWFX && document.getElementById('m-build')", timeout=30000)
        pg.wait_for_timeout(600); pg.evaluate(WEG)
        pg.click("#m-build")
        pg.wait_for_function("() => { const f = document.querySelector('.fx-win iframe'); try { return f && f.contentWindow.wuOpen && f.contentWindow.WU_API; } catch (e) { return false; } }", timeout=60000)
        fw = [f for f in pg.frames if "/build" in f.url][0]
    else:
        pg.goto(base + "/build", wait_until="domcontentloaded")
        pg.wait_for_function("() => typeof wuOpen === 'function' && window.WU_API", timeout=60000)
        fw = pg.main_frame
    fw.evaluate(WEG)
    if linie == "v7" and fw.query_selector("#g-case-v7"):
        fw.evaluate("() => document.getElementById('g-case-v7').click()")
        fw.wait_for_function("() => window.G6L && G6L.k === 'v7'", timeout=30000)
    fw.evaluate("() => gTab('verkabeln')")
    fw.wait_for_function("() => document.getElementById('p-verkabeln').classList.contains('on')", timeout=10000)
    pg.wait_for_timeout(400)
    return fw


def browser(base, a):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=["--no-proxy-server"])
        for name, kw in (("iphone", dict(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=3, user_agent=IPHONE_UA)),
                         ("ipad", dict(viewport={"width": 820, "height": 1180}, is_mobile=True, has_touch=True, device_scale_factor=2))):
            for huelle, linie in ((True, "v7"), (True, "v6"), (False, "v7")):
                tag = "%s · %s · %s" % (name, "Hülle" if huelle else "direkt", linie)
                ctx = br.new_context(http_credentials={"username": "admin", "password": PW}, **kw)
                ctx.add_init_script("try { localStorage.setItem('mw-lang', 'de'); localStorage.setItem('mw-sheet', 'full'); } catch (e) {}")
                pg = ctx.new_page(); fe = []
                pg.on("pageerror", lambda e: fe.append(str(e)[:300]))
                fw = oeffnen(pg, base, huelle, linie)
                tb = fw.evaluate("() => { const t = document.getElementById('g-tabs'), c = getComputedStyle(t); return [t.scrollWidth - t.clientWidth, c.flexWrap, c.overflowX]; }")
                ok(tb[0] <= 1 and tb[1] == "wrap" and tb[2] == "visible", tag + ": Reiterleiste bricht um, scrollt nicht seitlich (%s)" % tb)
                ok(fw.evaluate("() => !document.querySelector('[onclick*=\"wuOpen\"]') && document.querySelectorAll('.wu-bar button[data-wu]').length >= 2"),
                   tag + ": Knöpfe ohne onclick-Attribut, mit data-wu")
                for b in ("pinout", "strom"):
                    fw.evaluate("b => document.getElementById('wu-b-' + b).scrollIntoView({block: 'center'})", b)
                    pg.wait_for_timeout(150)
                    bad = fw.evaluate(TOP, b)
                    ok(not bad, tag + ": %s – an 15 Punkten liegt der Knopf oben%s" % (b, "" if not bad else " – darüber: " + ", ".join(sorted(set(bad)))))
                    if a.bilder:
                        pg.screenshot(path=os.path.join(a.bilder, "%s_%s_vor.jpg" % (tag.replace(" · ", "_"), b)), type="jpeg", quality=60)
                    fw.locator("#wu-b-" + b).tap()
                    fw.wait_for_function("b => WU_API.state().cur === b && WU_API.state().loaded", arg=b, timeout=15000)
                    st = fw.evaluate("() => WU_API.state()")
                    tt = bar_title(pg) if huelle else fw.evaluate("() => { const b = document.querySelector('#wu-view .fx-bar > b'); return b ? b.textContent.trim() : ''; }")
                    ok(st["shell"] and not st["solo"] and tt in ("Pin-Belegung (Pi 5)", "Stromlaufplan"), tag + ": %s – Tippen öffnet das Bild in der Hülle («%s»)" % (b, tt))
                    x = pg.locator(".fx-win .fx-x").first if huelle else fw.locator("#wu-view .fx-bar button").first
                    ok(x.is_visible(), tag + ": × sichtbar")
                    x.click()
                    fw.wait_for_function("() => !WU_API.state().cur && document.getElementById('wu-view').hidden && !document.getElementById('fx-dim')", timeout=5000)
                    pg.wait_for_timeout(300)                     # the window fades out
                    if huelle:
                        ok(pg.locator(".fx-win").count() == 1 and fw.locator("#p-verkabeln").is_visible(), tag + ": × = zurück zu Verkabeln")
                if huelle and linie == "v7":
                    # the shell refuses (the case «nothing happens» before 5.1.0): own window with ×
                    pg.evaluate("() => { window.__lv = MWFX.level; MWFX.level = () => null; }")
                    fw.evaluate("() => document.getElementById('wu-b-strom').scrollIntoView({block: 'center'})")
                    fw.locator("#wu-b-strom").tap()
                    fw.wait_for_function("() => WU_API.state().solo && WU_API.state().loaded", timeout=15000)
                    xs = fw.locator("#wu-solo-x")
                    ok(xs.is_visible() and fw.inner_text("#wu-solo-bar b").strip() == "Stromlaufplan" and fw.locator("#wu-zoom").is_visible(),
                       tag + ": Hülle lehnt ab → eigenes Fenster mit Titel und ×")
                    if a.bilder:
                        pg.screenshot(path=os.path.join(a.bilder, "%s_solo.jpg" % tag.replace(" · ", "_")), type="jpeg", quality=60)
                    xs.tap()
                    fw.wait_for_function("() => !WU_API.state().cur && document.getElementById('wu-view').hidden", timeout=5000)
                    ok(fw.locator("#p-verkabeln").is_visible() and fw.locator("#wu-solo-bar").is_hidden(), tag + ": × des eigenen Fensters schliesst")
                    pg.evaluate("() => { MWFX.level = window.__lv; }")
                ok(not fe, tag + ": keine JS-Fehler" + ("" if not fe else " – " + " | ".join(fe[:3])))
                ctx.close()
        # the picture does not load (fresh browser, nothing in the cache): a hint, tapping loads again
        ctx = br.new_context(http_credentials={"username": "admin", "password": PW}, viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=3, user_agent=IPHONE_UA)
        ctx.add_init_script("try { localStorage.setItem('mw-lang', 'de'); localStorage.setItem('mw-sheet', 'full'); } catch (e) {}")
        pg = ctx.new_page()
        pg.route("**/build/unterlagen/pinout.jpg*", lambda r: r.fulfill(status=404, body="no"))
        fw = oeffnen(pg, base, True, "v7")
        fw.evaluate("() => document.getElementById('wu-b-pinout').scrollIntoView({block: 'center'})")
        fw.locator("#wu-b-pinout").tap()
        fw.wait_for_function("() => !document.getElementById('wu-err').hidden", timeout=10000)
        ok(fw.locator("#wu-err").is_visible() and "nicht geladen" in fw.inner_text("#wu-err") and "bild" in fw.evaluate("() => WU_API.state().fehler"),
           "iphone · Hülle: Bild lädt nicht → Hinweis «… nicht geladen werden – antippen …», × bleibt" if pg.locator(".fx-win .fx-x").is_visible() else "× fehlt")
        pg.unroute("**/build/unterlagen/pinout.jpg*")
        fw.locator("#wu-err").tap()
        fw.wait_for_function("() => WU_API.state().loaded && document.getElementById('wu-err').hidden", timeout=10000)
        ok(True, "iphone · Hülle: Antippen lädt das Bild nochmals")
        ctx.close()
        # an error while building «Spezialteile» (wkFold throws) must not take the buttons' function
        ctx = br.new_context(http_credentials={"username": "admin", "password": PW}, viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
        ctx.add_init_script("try { localStorage.setItem('mw-lang', 'de'); } catch (e) {} Object.defineProperty(window, 'wkFold', {get() { return () => { throw new Error('Test'); }; }, set() {}, configurable: false});")
        pg = ctx.new_page()
        fw = oeffnen(pg, base, False, "v6")
        fw.evaluate("() => document.getElementById('wu-b-pinout').scrollIntoView({block: 'center'})")
        fw.locator("#wu-b-pinout").tap()
        fw.wait_for_function("() => WU_API.state().cur === 'pinout'", timeout=15000)
        ok("spezialteile" in fw.evaluate("() => WU_API.state().fehler"), "Fehler in «Spezialteile» → Knöpfe gehen trotzdem (Grund gemerkt)")
        ctx.close()
        br.close()


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--datei", default=""); ap.add_argument("--bilder", default="")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or neueste())
    if a.bilder:
        os.makedirs(a.bilder, exist_ok=True)
    print("Werkstatt: Knöpfe Pin-Belegung / Stromlaufplan · " + os.path.basename(datei), flush=True)
    home = tempfile.mkdtemp(prefix="mw_knoepfe_")
    os.environ["MOTIONWATCH_HOME"] = home
    try:
        ns = {"__name__": "mw_knoepfe_test", "__file__": datei}
        exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
        ns["DATA_DIR"] = home; ns["log_event"] = lambda *x, **k: None
        ns["CFG"].update(https_extra=False, lang="de", tausch_free_gb=0.05, setup_done=True)
        assert ns["web_pw_set"](PW)[0]
        for k, de in (("The picture could not be loaded – tap to try again.", "Das Bild konnte nicht geladen werden – antippen, um es nochmals zu versuchen."), ("Close", "Schliessen")):
            ok(ns["DE"].get(k) == de and all(ns["TRX"][L].get(k) for L in ("fr", "it", "rm")), "Text de/fr/it/rm: " + de)
        ws = ns["WebStream"](None); ws._serve = lambda app, ctx: None; ws.start()
        from werkzeug.serving import make_server
        httpd = make_server("127.0.0.1", 0, ws.app, threaded=True)
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        try:
            browser("http://127.0.0.1:%d" % httpd.server_port, a)
        finally:
            httpd.shutdown()
    finally:
        shutil.rmtree(home, ignore_errors=True)
    print("Werkstatt Knöpfe: " + ("OK" if not FAIL else "FEHLGESCHLAGEN (%d)" % len(FAIL)))
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
