#!/usr/bin/env python3
"""Test Seiten-Tempo (Besitzer 18.12.2026 19:10): /settings und /protect schneller sichtbar, Verhalten gleich.

Auftrag: «Seiten schneller machen – /settings und /protect unter 1 s, andere nicht langsamer; Verhalten und Aussehen gleich.»
Gemessen vorher (MoveEye 5.1.1, Testumgebung, Handy): /settings ~1,3–1,7 s, /protect ~1,0–1,3 s bis sichtbar (MWBAU.ms).
Geändert:
  540 web_schema: web_texts() einmal pro Aufruf statt einmal pro Abschnitt (~30×) – /api/schema ~210 ms -> ~10 ms
  530 build(): Auslöser, Zeitplan, Einfach/Experte gleichzeitig abfragen (vorher nacheinander), dann das Schema
  639o items(): Sichtbarkeit der Eltern einmal pro Durchgang (Merkliste)
  639zzzg paint(): zuerst lesen (sichtbar?), dann schreiben – nicht mehr abwechselnd
  639zzze: «header:has(>nav.nav)~main» statt «body:has(nav.nav) main» (gleiches <main>, kein :has() über die ganze Seite)

  python3 werkzeuge/seiten_tempo_test.py [--datei X.py] [--grenze-ms 2500]

Prüft (Grenzen grosszügig, damit ein belasteter Rechner nicht wackelt – es geht um grobe Rückschritte):
  1. Server: /api/schema (de, Einfach und Experte) im Mittel unter 120 ms (vorher ~210 ms, jetzt ~10 ms);
     (web_texts() läuft pro web_schema()-Aufruf nur einmal)
  2. Browser (Handy 390 × 844, wie der Rundgang): /settings und /protect – Median aus 3 Aufrufen bis sichtbar (MWBAU «fertig»,
     nicht Rückfall; der kommt im Test erst nach 12 s statt 2 s, sonst deckt er die Messung) unter --grenze-ms; build() fragt Auslöser / Zeitplan / Einfach gleichzeitig (alle drei gestartet, bevor die
     erste Antwort da ist); die Seite hat ihre Zeilen (Mehr-Stil) und Karten; alle Zeilen schon beim Erscheinen da (keine
     kommt später: «Unterseiten» 639zzzzx, Karten von /api/zentral 639zzzzzzzzz); keine JS-Fehler
  3. Seiten-Einblenden: <main> hat auf Seiten mit Reitern die Animation mwPageIn wie vorher (header:has(>nav.nav)~main)
"""
import argparse
import base64
import glob
import os
import re
import statistics
import sys
import tempfile
import time
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import durchklicken as DK  # noqa: E402  (starts MoveEye in the test mode, the same way as the tour)

FEHLER = []
# The limit under load (23.12.2026): 4 busy programs on 2 cores made 1000 ms into 2600 ms - the page was not slower, the computer was
# shared. So the foreign load is measured right after each call and taken out; on a free computer nothing changes (×1.0).
RUECKFALL_MS = 12000      # (MW_BAU_MAX_MS, only for tests; normal 2000)


def ok(c, was):
    print(("  ✓ " if c else "  ✗ ") + was, flush=True)
    if not c:
        FEHLER.append(was)
    return c


def last_faktor(sek=0.15):
    """how much slower this computer is right now because others compute too: the same small work, time on the clock / time it
    really got the processor (1.0 = nobody else; 4 busy programs on 2 cores ~2.5). At most 3: beyond that nothing can be measured"""
    t0, c0 = time.perf_counter(), time.thread_time()
    while time.thread_time() - c0 < sek:
        pass
    return min(3.0, max(1.0, (time.perf_counter() - t0) / sek))


def neueste():
    return max(glob.glob(os.path.join(DK.REPO, "webcam_bewegung_*_*_*.py")),
               key=lambda p: [int(x) for x in re.findall(r"(\d+)_(\d+)_(\d+)\.py$", p)[0]])


# every fetch of the page: [url, start ms, end ms] (build() of 530 must start its three questions before the first answer is back)
FETCH_LOG = r"""
(function () { const f = window.fetch; window.__ft = [];
  window.fetch = function (u, o) { const e = [String(u && u.url || u), Math.round(performance.now()), -1]; __ft.push(e);
    const p = f.apply(this, arguments); p.then(() => { e[2] = Math.round(performance.now()); }, () => { e[2] = Math.round(performance.now()); }); return p; };
})();
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--grenze-ms", type=int, default=2500)
    a = ap.parse_args()
    datei = os.path.abspath(a.datei) if a.datei else neueste()
    print("Seiten-Tempo mit %s" % os.path.basename(datei), flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_tempo_")
    proc, base = DK.starten(datei, tmp, DK.freier_port())
    op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    auth = "Basic " + base64.b64encode(("admin:" + DK.PASSWORT).encode()).decode()

    def holen(u):
        t = time.time()
        b = op.open(urllib.request.Request(base + u, headers={"Authorization": auth}), timeout=30).read()
        return (time.time() - t) * 1000, b

    try:
        # 1. server
        time.sleep(2)
        for simple in (0, 1):
            u = "/api/schema?lang=de&simple=%d" % simple
            holen(u)
            ts = [holen(u)[0] for _ in range(5)]
            ok(statistics.median(ts) < 120, "%s: Server im Mittel %.0f ms (Grenze 120, vorher ~210)" % (u, statistics.median(ts)))

        # 2. browser
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])
            ctx = br.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, locale="de-CH",
                                 http_credentials={"username": "admin", "password": DK.PASSWORT}, color_scheme="dark")
            ctx.add_init_script("try{localStorage.setItem('mw-lang','de');localStorage.setItem('mw-sheet','full');"
                                "localStorage.setItem('mw-tours-seen','[\"live\",\"protect\",\"history\",\"settings\",\"sim\",\"more\",\"cams\",\"tools\",\"play\"]')}catch(e){}"
                                # the pages show themselves after 2 s even when a part is still working (639zzzzzzzzzzz «Rückfall»).
                                # That hid both checks: on a full computer the first call was «rueckfall» (CI 21.12.2026: 2048, 1302,
                                # 1209 ms), and a page slower than --grenze-ms could never be measured. The test waits longer: «fertig»
                                # now says that every part reported, the time alone says how fast
                                + "window.MW_BAU_MAX_MS=%d;" % RUECKFALL_MS + FETCH_LOG)
            pg = ctx.new_page(); pg.set_default_timeout(20000)
            err = []
            pg.on("pageerror", lambda e: err.append(str(e)[:200]))
            pg.goto(base + "/more"); pg.wait_for_timeout(1500)            # warm up (first request of the server)
            for s in ("/settings", "/protect"):
                del err[:]
                ms, art, roh, last = [], [], [], []
                for i in range(3):
                    pg.goto(base + s, wait_until="commit")
                    pg.wait_for_function("() => document.documentElement.dataset.mwBau", timeout=15000)
                    r = pg.evaluate("() => ({ms: MWBAU.ms, art: document.documentElement.dataset.mwBau})")
                    f_ = last_faktor()                                    # right after it, under the same foreign load
                    ms.append(int(r["ms"] / f_)); art.append(r["art"]); roh.append(r["ms"]); last.append(round(f_, 1))
                    pg.wait_for_timeout(600)
                med = statistics.median(ms)
                ok(all(x == "fertig" for x in art), "%s: gezeigt, weil alle Teile «fertig» meldeten (nicht Rückfall): %s" % (s, art))
                ok(med < a.grenze_ms, "%s: sichtbar nach %d ms (Median aus %s; Grenze %d ms, vorher ~1300–1700 ms hier; Uhr %s, fremde Last ×%s)"
                   % (s, med, ms, a.grenze_ms, roh, last))
                ft = pg.evaluate("window.__ft")
                # (/api/ui_simple?page= also asks the bar 639o: the one of build() is the one that starts nearest after the triggers)
                tr_ = next((x for x in ft if x[0].startswith("/api/triggers?")), None)
                fe_ = next((x for x in ft if x[0].startswith("/api/schedule?")), None)
                ui_ = min((x for x in ft if x[0].startswith("/api/ui_simple?page=") and tr_ and x[1] >= tr_[1]), key=lambda x: x[1], default=None)
                drei = [tr_, fe_, ui_]
                if ok(all(drei), "%s: build() fragt Auslöser, Zeitplan und Einfach/Experte" % s):
                    erst_ende = min([x[2] for x in drei if x[2] >= 0] or [1e9])
                    ok(max(x[1] for x in drei) <= erst_ende, "%s: die drei Fragen gleichzeitig gestartet (Start %s, erste Antwort %s ms)"
                       % (s, [x[1] for x in drei], erst_ende))
                sch = [x for x in ft if x[0].startswith("/api/schema?")]
                ok(bool(sch), "%s: Schema geholt" % s)
                st = pg.evaluate("() => ({rows: document.querySelectorAll('#ms-list .mi:not([hidden])').length,"
                                 " cards: document.querySelectorAll('#settings details.card').length,"
                                 " anim: getComputedStyle(document.querySelector('body>main')).animationName})")
                ok(st["rows"] > 5, "%s: Zeilen des Mehr-Stils da (%d sichtbar)" % (s, st["rows"]))
                ok(st["cards"] > 5, "%s: Karten der Einstellungen gebaut (%d)" % (s, st["cards"]))
                ok(st["anim"] == "mwPageIn", "%s: <main> blendet ein wie vorher (animation %s)" % (s, st["anim"]))
                # no row comes later than the page (before: «Unterseiten» up to 1.5 s, Blinki / Claude / Cloud / Homepage ~1 s later)
                pg.goto(base + s, wait_until="commit")
                pg.wait_for_function("() => document.documentElement.dataset.mwBau", timeout=15000)
                R = "() => [...document.querySelectorAll('#ms-list .mi')].filter(r => !r.hidden).map(r => r.dataset.ms)"
                z0 = pg.evaluate(R); pg.wait_for_timeout(3500); z1 = pg.evaluate(R)
                ok(z0 == z1, "%s: alle Zeilen schon da, wenn die Seite erscheint (%d; später dazu: %s, weg: %s)"
                   % (s, len(z0), [x for x in z1 if x not in z0], [x for x in z0 if x not in z1]))
                ok(not err, "%s: keine JS-Fehler %s" % (s, err[:2]))
            # 3. a page with tabs other than the main page: the same fade-in
            pg.goto(base + "/more"); pg.wait_for_timeout(800)
            ok(pg.evaluate("getComputedStyle(document.querySelector('body>main')).animationName") == "mwPageIn", "/more: <main> blendet ein wie vorher")
            br.close()
    finally:
        proc.kill()
    print("\n%s" % ("ALLES OK" if not FEHLER else "%d FEHLER:\n  - " % len(FEHLER) + "\n  - ".join(FEHLER)), flush=True)
    sys.exit(1 if FEHLER else 0)


if __name__ == "__main__":
    main()
