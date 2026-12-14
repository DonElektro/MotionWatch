#!/usr/bin/env python3
"""Test «Bauen»: einklappbare Bereiche der Werkstatt (Teil 639wa + 639w / 639wd / 639we / 639wf; real-werkstatt-klappen 14.12.2026).

Entscheide des Besitzers (wörtlich / bestätigt): «Kannst du gewisse Bereiche ein klappbar machen» (21:47); DRUCKEN «Drucker passt»
(22:00): offen = ZIP-Knopf / Status / Druckhinweis, «Platten 3MF (11)», Spezialteile-Überschrift + ⚠-Hinweis + Platten-Knopf; ZU =
«Einzeldateien (28)» (+ SHA-256), «Dokumente (8)», die 4 Gruppen der Spezialteile (je einzeln), «Platte zusammenstellen»; VERKABELN
«Ja» (22:01): ZU = Tabelle der Verbindungen (Titel mit Anzahl); MONTAGE «Ja» (22:01): nur Titel, Antippen klappt EINEN Schritt auf
(der zuletzt gewählte), das 3D zeigt die Teile; oberer Hinweis-Kasten (22:03): nur der erste Satz, Rest + «Vor dem Druck nachmessen
(N)» ZU; leeres Feld in Übersicht (22:06) weg bei v6. Plan (22:07): beim Drucken / PDF alles offen, der Browser merkt sich auf / zu
(übersteht gRender). EINKAUF (22:40 «Ja»): Umschalter Basis / Komplett / Autark bleibt, die Gruppen der Liste + «Optional»
je einzeln zu, Titel mit Anzahl, Gesamt-Zeile immer sichtbar.

  python3 werkzeuge/werkstatt_klappen_test.py [--datei X.py] [--bilder ORDNER] [--ohne-browser]

A) ohne Browser: Baustein im Kopf der Seite vor allen anderen Skripten, «Connections» in de / fr / it / rm, statische Teile da
   (#g-wire-f, #wp-fold), Offline-Datei ohne Fehler.
B) Browser (Playwright: Handy 390 × 844 DPR 2, iPad 820 × 1180, PC 1280 × 800; frischer Speicher): alle Punkte oben, Zustand
   gemerkt (gRender und neu laden), Druck-Ansicht (@media print) und beforeprint / afterprint = alles offen und danach wie vorher,
   Französisch, keine JS-Fehler. Simulator: werkzeuge/werkstatt_klappen_test.gd.
"""
import argparse
import base64
import glob
import os
import re
import shutil
import sys
import tempfile
import threading
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
PW = "Klappen-" + base64.b16encode(os.urandom(4)).decode().lower()


def neueste_datei():
    c = sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")), key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])
    return c[-1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--bilder", default="")
    ap.add_argument("--ohne-browser", action="store_true")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or neueste_datei())
    fehler = []

    def ok(c, what):
        print(("  ✓ " if c else "  ✗ ") + what, flush=True)
        if not c:
            fehler.append(what)
        return c
    print("Werkstatt: Bereiche einklappbar · " + os.path.basename(datei), flush=True)
    home = tempfile.mkdtemp(prefix="mw_klappen_")
    os.environ["MOTIONWATCH_HOME"] = home
    try:
        ns = {"__name__": "mw_klappen_test", "__file__": datei}
        exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
        ns["DATA_DIR"] = home
        ns["log_event"] = lambda *x, **k: None
        ok(ns["DE"].get("Connections") == "Verbindungen" and all(ns["TRX"][L].get("Connections") for L in ("fr", "it", "rm"))
           and "Connections" in ns["GEH_KEYS"], "Text «Connections» = Verbindungen in de / fr / it / rm, auf der Seite")
        html = ns["geh_page"]()
        i_wk = html.find("/*WKFOLD*/")
        i_sc = [m.start() for m in re.finditer(r"<script", html)]
        ok(i_wk > 0 and i_wk < html.find("<script type=\"importmap\">") and i_sc and i_sc[0] < i_wk and
           all(i >= i_sc[0] for i in i_sc) and i_wk < html.find("<body"), "Baustein wkFold im Kopf der Seite, vor allen anderen Skripten")
        ok('id="g-wire-f"' in html and 'id="wp-fold"' in html and "details.wk" in html and "@media print" in html and "beforeprint" in html,
           "Verkabeln (#g-wire-f), Platte (#wp-fold), CSS und Drucken da")
        off = ns["geh_offline_html"]() if "geh_offline_html" in ns else ""
        ok(not off or ("/*WKFOLD*/" in off and 'id="g-wire-f"' in off), "Offline-Datei: Baustein und Verkabeln da")
        if a.ohne_browser:
            return fertig(fehler)
        CFG = ns["CFG"]
        CFG.update(https_extra=False, lang="de", tausch_free_gb=0.05, setup_done=True)
        assert ns["web_pw_set"](PW)[0]
        zp = os.path.join(REPO, "hardware", "gehaeuse_v6_beta", "MoveEye_Gehaeuse_v6_Beta.zip")
        if os.path.isfile(zp):
            os.makedirs(os.path.dirname(ns["geh6_path"]()), exist_ok=True)
            shutil.copy(zp, ns["geh6_path"]())
        ws = ns["WebStream"](None)
        ws._serve = lambda app, ctx: None
        ws.start()
        browser(ws, a, ok, ns)
    finally:
        shutil.rmtree(home, ignore_errors=True)
    return fertig(fehler)


def fertig(fehler):
    if fehler:
        print("Werkstatt-Klappen-Test: %d Fehler" % len(fehler))
        return 1
    print("Werkstatt-Klappen-Test OK")
    return 0


JS_ZU = "id => { const d = document.getElementById(id); return d ? !d.open : null; }"
JS_SUM = "id => { const d = document.getElementById(id); const s = d && d.querySelector(':scope>summary'); return s ? s.textContent.replace(/\\s+/g, ' ').trim() : ''; }"
JS_SICHT = ("sel => { const e = document.querySelector(sel); if (!e) return false; const r = e.getBoundingClientRect();"
            " return r.height > 0 && (e.checkVisibility ? e.checkVisibility({contentVisibilityAuto: true, visibilityProperty: true}) : getComputedStyle(e).visibility !== 'hidden'); }")


def browser(ws, a, ok, ns):
    from werkzeug.serving import make_server
    httpd = make_server("127.0.0.1", 0, ws.app, threaded=True)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:%d" % httpd.server_port
    if a.bilder:
        os.makedirs(a.bilder, exist_ok=True)
    D = ns["GEH6_BETA"]
    n_teile, n_platten, n_doku, n_mess = len(D["teile"]), len(D["platten"]), len(D["dokumente"]), len(D["nachmessen"])
    N = ns["GEH_BAU"].get("nachruesten", {})
    gruppen = [(g.get("id"), len(g.get("teile", []))) for g in N.get("gruppen", [])]
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=["--no-proxy-server", "--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        for name, kw in (("handy", dict(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=2)),
                         ("ipad", dict(viewport={"width": 820, "height": 1180}, is_mobile=True, has_touch=True, device_scale_factor=2)),
                         ("pc", dict(viewport={"width": 1280, "height": 800}))):
            ctx = br.new_context(http_credentials={"username": "admin", "password": PW}, **kw)
            ctx.add_init_script("try { if (!sessionStorage.getItem('kl')) { localStorage.clear(); sessionStorage.setItem('kl', '1');"
                                " localStorage.setItem('mw-lang', 'de'); localStorage.setItem('mw-sheet', 'full'); } } catch (e) {}")
            # «Meine Ansicht» (639r) keeps the folds per user ON THE PI: every device starts from the same clean view
            # (the page key is the active menu of the bar – «more» for /build – so both)
            rr = [ctx.request.post(base + "/api/ansicht", data={"seite": k, "offen": [], "zu": []}, headers={"Origin": base, "Referer": base + "/build"})
                  for k in ("build", "more")]
            ok(all(r.ok for r in rr), name + ": «Meine Ansicht» der Seite geleert (%s)" % [r.status for r in rr])
            pg = ctx.new_page()
            fe = []
            pg.on("pageerror", lambda e: fe.append(str(e)[:300]))
            pg.on("console", lambda m: fe.append("console: " + m.text[:200]) if m.type == "error" and "favicon" not in m.text and "WebGL" not in m.text
                  and "5180" not in m.text else None)
            laden(pg, base)
            # oberer Hinweis-Kasten: nur der erste Satz, der Rest + Liste zu
            b = pg.locator("#g6-warn > b").inner_text().strip()
            ok(b == "⚠ Gehäuse v6 ist der Standard.", name + ": Hinweis oben zeigt nur den ersten Satz (%s)" % b)
            ok(pg.evaluate(JS_ZU, "wk-g6-warn") is True and pg.evaluate(JS_SUM, "wk-g6-warn") == "Vor dem Druck nachmessen (%d)" % n_mess
               and not pg.evaluate(JS_SICHT, "#wk-g6-warn ul"), name + ": «Vor dem Druck nachmessen (%d)» zu, Liste unsichtbar" % n_mess)
            pg.click("#wk-g6-warn > summary")
            pg.wait_for_timeout(150)
            ok(pg.evaluate(JS_SICHT, "#wk-g6-warn ul") and pg.locator("#wk-g6-warn li").count() == n_mess
               and "Noch kein Teil" in pg.locator("#wk-g6-warn").inner_text(), name + ": Antippen = Rest des Hinweises + Liste sichtbar")
            pg.click("#wk-g6-warn > summary")
            pg.wait_for_timeout(150)
            # Übersicht: kein leerer Rahmen (5.4-Zusammenfassung)
            tab(pg, "uebersicht")
            leer = pg.evaluate("() => { const s = document.getElementById('g-sum'); return s ? s.parentNode.getBoundingClientRect().height : 0; }")
            ok(leer == 0 and pg.evaluate(JS_SICHT, "#g6-sum"), name + ": Übersicht – leerer Rahmen weg (%s px), v6-Zusammenfassung da" % leer)
            # Drucken
            tab(pg, "drucken")
            ok(pg.evaluate(JS_SICHT, "#g6-zip") and pg.evaluate(JS_SICHT, "#g6-st"), name + ": Drucken – ZIP-Knopf und Status sichtbar")
            ok(pg.evaluate(JS_ZU, "wk-g6-platten") is False and pg.evaluate(JS_SUM, "wk-g6-platten") == "Druckplatten (3MF) (%d)" % n_platten
               and pg.locator("#wk-g6-platten a.fl").count() == n_platten and pg.evaluate(JS_SICHT, "#wk-g6-platten a.fl"),
               name + ": «Druckplatten (3MF) (%d)» offen" % n_platten)
            ok(pg.evaluate(JS_ZU, "wk-g6-einzel") is True and pg.evaluate(JS_SUM, "wk-g6-einzel") == "Einzelne Dateien aus dem ZIP (%d)" % n_teile
               and not pg.evaluate(JS_SICHT, "#wk-g6-einzel table") and not pg.evaluate(JS_SICHT, "#wk-g6-einzel code"),
               name + ": «Einzelne Dateien aus dem ZIP (%d)» zu (Tabelle + SHA-256)" % n_teile)
            ok(pg.evaluate(JS_ZU, "wk-g6-doku") is True and pg.evaluate(JS_SUM, "wk-g6-doku") == "Anleitungen (%d)" % n_doku,
               name + ": «Anleitungen (%d)» zu" % n_doku)
            ok(pg.evaluate(JS_SICHT, "#wu-nr > h2") and pg.evaluate(JS_SICHT, "#wu-nr > .nrh") and pg.evaluate(JS_SICHT, "#wu-nr-platte"),
               name + ": Spezialteile – Überschrift, ⚠-Hinweis und Platten-Knopf sichtbar")
            g_ok = all(pg.evaluate(JS_ZU, "wk-wu-nr-" + gid) is True and pg.evaluate(JS_SUM, "wk-wu-nr-" + gid).endswith("(%d)" % n)
                       for gid, n in gruppen)
            ok(len(gruppen) == 4 and g_ok and not pg.evaluate(JS_SICHT, "#wu-nr table"),
               name + ": die %d Gruppen der Spezialteile je einzeln zu, Titel mit Anzahl" % len(gruppen))
            h_dr = pg.evaluate("() => document.getElementById('p-drucken').getBoundingClientRect().height")
            ok(h_dr < 2600, name + ": Drucken kurz (%d px statt ~8300)" % h_dr)
            klick(pg, "wk-wu-nr-" + gruppen[1][0])
            pg.wait_for_timeout(150)
            ok(pg.evaluate(JS_ZU, "wk-wu-nr-" + gruppen[1][0]) is False and pg.evaluate(JS_ZU, "wk-wu-nr-" + gruppen[0][0]) is True
               and pg.evaluate(JS_SICHT, "#wk-wu-nr-%s table" % gruppen[1][0]), name + ": eine Gruppe aufklappen – nur diese offen")
            nwp = len([p for p in ns["wp_teile"]() if p["quelle"] in ("v6", "sp")])   # v6 is chosen (a v7 line has its own parts)
            ok(pg.evaluate(JS_ZU, "wp-fold") is True and pg.evaluate(JS_SUM, "wp-fold") == "🧩 Platte zusammenstellen (%d)" % nwp
               and not pg.evaluate(JS_SICHT, "#wp-liste") and not pg.evaluate(JS_SICHT, "#wp-bauen"),
               name + ": «🧩 Platte zusammenstellen (%d)» ganz zu" % nwp)
            shot(pg, a, name + "_drucken")
            # gemerkt: gRender zeichnet neu, Neuladen
            klick(pg, "wk-g6-einzel")
            pg.wait_for_timeout(150)
            klick(pg, "wk-g6-platten")
            pg.wait_for_timeout(150)
            pg.evaluate("() => gRender()")
            pg.wait_for_timeout(200)
            ok(pg.evaluate(JS_ZU, "wk-g6-einzel") is False and pg.evaluate(JS_ZU, "wk-g6-platten") is True,
               name + ": Zustand übersteht das Neuzeichnen (gRender) – %s" % pg.evaluate("() => localStorage.getItem('mwbau-zu')"))
            laden(pg, base)
            tab(pg, "drucken")
            ok(pg.evaluate(JS_ZU, "wk-g6-einzel") is False and pg.evaluate(JS_ZU, "wk-g6-platten") is True
               and pg.evaluate(JS_ZU, "wk-wu-nr-" + gruppen[1][0]) is False and pg.evaluate(JS_ZU, "wk-g6-doku") is True,
               name + ": Zustand nach dem Neuladen gemerkt (localStorage «mwbau-zu»)")
            # Drucken / PDF: alles offen
            pg.emulate_media(media="print")
            ok(pg.evaluate(JS_SICHT, "#wk-g6-doku a.fl") and pg.evaluate(JS_SICHT, "#wk-wu-nr-%s table" % gruppen[0][0])
               and pg.evaluate(JS_SICHT, "#wk-g6-platten a.fl"), name + ": Druck-Ansicht (@media print) – zugeklappte Bereiche sichtbar")
            pg.emulate_media(media="screen")
            pg.evaluate("() => window.dispatchEvent(new Event('beforeprint'))")
            alle = pg.evaluate("() => [...document.querySelectorAll('details.wk')].every(d => d.open)")
            pg.evaluate("() => window.dispatchEvent(new Event('afterprint'))")
            pg.wait_for_timeout(200)
            ok(alle and pg.evaluate(JS_ZU, "wk-g6-doku") is True and pg.evaluate(JS_ZU, "wk-g6-einzel") is False
               and pg.evaluate("() => JSON.parse(localStorage.getItem('mwbau-zu'))['g6-doku']") in (None, False),
               name + ": beforeprint öffnet alles, afterprint wieder wie vorher (gemerkter Zustand unverändert)")
            # Verkabeln
            tab(pg, "verkabeln")
            nv = pg.evaluate("() => document.querySelectorAll('#g-wire tr').length")
            ok(pg.evaluate(JS_ZU, "g-wire-f") is True and pg.evaluate(JS_SUM, "g-wire-f") == "Verbindungen (%d)" % nv and nv > 20
               and not pg.evaluate(JS_SICHT, "#g-wire") and pg.evaluate(JS_SICHT, "#wu-b-pinout") and pg.evaluate(JS_SICHT, "#wu-offen")
               and pg.evaluate(JS_SICHT, "#plan"), name + ": Verkabeln – Knöpfe, «Offen», Plan sichtbar, «Verbindungen (%d)» zu (%s)" % (nv, pg.evaluate(JS_SUM, "g-wire-f")))
            pg.click("#g-wire-f > summary")
            pg.wait_for_timeout(150)
            ok(pg.evaluate(JS_SICHT, "#g-wire tr"), name + ": Verbindungen aufklappen = Tabelle sichtbar")
            # Einkauf (Besitzer 22:40 «Ja»): Umschalter bleibt, die Gruppen + «Optional» je einzeln zu, Titel mit Anzahl, Gesamt sichtbar
            tab(pg, "einkauf")
            ek = pg.evaluate("""() => { const P = G6.pak.find(p => document.getElementById('g6-pak-' + p.id).classList.contains('on'));
                const f = [...document.querySelectorAll('#g6-einkauf details.wk')];
                return {n: f.length, zu: f.every(d => !d.open), t: f.map(d => d.querySelector('summary').textContent),
                        sum: f.reduce((a, d) => a + d.querySelectorAll('tr').length - 1, 0), want: P.zeilen.length + P.extras.length,
                        nopt: f.filter(d => d.dataset.wk === 'g6-buy-optional').length, ext: P.extras.length}; }""")
            ok(ek["n"] >= 10 and ek["zu"] and ek["sum"] == ek["want"] and all(re.search(r"\(\d+\)$", x) for x in ek["t"]) and ek["nopt"] == (1 if ek["ext"] else 0),
               name + ": Einkauf – %d Gruppen je einzeln zu, Titel mit Anzahl (%s), alle %d Zeilen drin" % (ek["n"], ", ".join(ek["t"][:3]) + " …", ek["sum"]))
            ok(pg.evaluate(JS_SICHT, "#g6-buy-sum") and "CHF" in pg.locator("#g6-buy-sum").inner_text() and pg.evaluate(JS_SICHT, "#g6-pak")
               and not pg.evaluate(JS_SICHT, "#g6-einkauf details.wk table"), name + ": Einkauf – Umschalter und Gesamt sichtbar, Tabellen zu")
            g_id = pg.evaluate("() => document.querySelector('#g6-einkauf details.wk').dataset.wk")
            klick(pg, "wk-" + g_id)
            pg.wait_for_timeout(150)
            pg.click("#g6-pak-basis")
            pg.wait_for_timeout(200)
            ok(pg.evaluate(JS_ZU, "wk-" + g_id) is False and pg.evaluate("() => [...document.querySelectorAll('#g6-einkauf details.wk[open]')].length") == 1,
               name + ": Einkauf – eine Gruppe offen, bleibt nach dem Paketwechsel offen")
            # Montage: nur Titel, ein Schritt offen
            tab(pg, "montage")
            zu = pg.evaluate("() => [...document.querySelectorAll('#g6-montage li.c6 .tx>small')].filter(s => s.getBoundingClientRect().height > 0 && s.checkVisibility()).length")
            n_s = pg.locator("#g6-montage li.c6").count()
            ok(n_s >= 20 and zu == 0 and pg.evaluate(JS_SICHT, "#g6-s1 .tx>b"), name + ": Montage – %d Schritte, nur Titel" % n_s)
            pg.click("#g6-s3 .tx>b")
            pg.wait_for_timeout(300)
            pg.click("#g6-s5 .tx>b")
            pg.wait_for_timeout(300)
            offen = pg.evaluate("() => [...document.querySelectorAll('#g6-montage li.c6')].filter(li => { const s = li.querySelector('.tx>small'); return s.getBoundingClientRect().height > 0 && s.checkVisibility(); }).map(li => li.id)")
            ok(offen == ["g6-s5"] and pg.evaluate("() => BV.step6") == 5, name + ": Schritt antippen = nur dieser offen (zuletzt gewählter), 3D zeigt Schritt 5 (%s)" % offen)
            shot(pg, a, name + "_montage")
            pg.emulate_media(media="print")
            vis = pg.evaluate("() => [...document.querySelectorAll('#g6-montage li.c6 .tx>small')].filter(s => s.getBoundingClientRect().height > 0 && s.checkVisibility()).length")
            pg.emulate_media(media="screen")
            ok(vis == n_s, name + ": Druck-Ansicht – alle %d Schritte mit Text (%d)" % (n_s, vis))
            if name == "pc":                                # Französisch
                pg.evaluate("() => { localStorage.setItem('mw-lang', 'fr'); }")
                laden(pg, base, "fr")
                tab(pg, "verkabeln")
                ok(pg.evaluate(JS_SUM, "g-wire-f").startswith("Connexions (") and pg.evaluate(JS_SUM, "wk-g6-warn").startswith("Mesurer avant d'imprimer ("),
                   name + ": Französisch – %s · %s" % (pg.evaluate(JS_SUM, "g-wire-f"), pg.evaluate(JS_SUM, "wk-g6-warn")))
            ok(not fe, name + ": keine JS-Fehler" + ("" if not fe else " – " + " | ".join(fe[:3])))
            pg.close()                                      # «Meine Ansicht» sends its last state when the page goes (pagehide)
            time.sleep(0.8)
            ctx.close()
        br.close()
    httpd.shutdown()


def klick(pg, did):
    """tap the title of a fold (DOM click on <summary>, no coordinates: the page may still move while 3D loads)"""
    pg.evaluate("id => document.querySelector('#' + id + ' > summary').click()", did)
    pg.wait_for_timeout(150)


def laden(pg, base, lang="de"):
    pg.goto(base + "/build", wait_until="domcontentloaded")
    pg.wait_for_function("l => typeof gRender === 'function' && window.wkFold && document.getElementById('g6-druck') && document.getElementById('wk-g6-warn')"
                         " && typeof LANG !== 'undefined' && LANG === l", arg=lang, timeout=60000)
    pg.wait_for_timeout(300)


def tab(pg, t):
    pg.evaluate("t => gTab(t)", t)
    pg.wait_for_timeout(250)


def shot(pg, a, n):
    if a.bilder:
        pg.screenshot(path=os.path.join(a.bilder, n + ".png"), full_page=False)


if __name__ == "__main__":
    sys.exit(main())
