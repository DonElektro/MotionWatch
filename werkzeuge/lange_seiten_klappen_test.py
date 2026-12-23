#!/usr/bin/env python3
"""Test «lange Seiten einklappbar» (Teil 639wl + 540 / 639zzz / 639zzzzk_blinki_zzz_steuern / 639zzzg / 639wd / 639o; Besitzer 15.12.2026).

Entscheide des Besitzers (Auftrag, Codewort 15.12.2026 12:18): «/help, /info (auch /info/), /blinki/steuern, /settings, /morse, /build
einklappbar machen; /karten und /protect bleiben wie sie sind». 4.97.1 (Codewort 17:39): /info wieder wie 4.95.1 (ohne Klappen). Vorbild «Passwort & Benutzer» 4.94.0 (▸ / ▾, Zustand im Browser gemerkt,
Druck / PDF alles offen, Zähler nur bei Listen). Beim ersten Aufruf alle Bereiche zu. /help: Suchfeld oben öffnet passende Kapitel und
markiert Treffer; Anker-Links (#…) öffnen das Ziel-Kapitel. Nichts entfernen.

  python3 werkzeuge/lange_seiten_klappen_test.py [--datei X.py] [--bilder ORDNER]

MoveEye im Testmodus (--demo, Web-Passwort, wie der Rundgang durchklicken.py), Browser (Playwright, Handy 390 × 844, frischer Speicher):
  0. /morse (5.25.0): «Senden» | «Empfangen» und Ebenen statt Klappen
  1. jede Seite beim ersten Aufruf: alle Klappen zu, die Seite höchstens 3 Bildschirme hoch (Handy), /protect: «Schutz» / «Modus» ohne Klappen, ab «Bei Alarm» Karten (4.99.0)
  2. Antippen öffnet, gemerkt (localStorage «mwbau-zu») – auch nach dem Neuladen; nichts entfernt (Inhalt in den Klappen)
  3. /help: «Inhalt (n)», Suche öffnet nur Treffer + <mark>, Leeren = wie gemerkt (Suche merkt nichts); /help#alarm und ein Link #…
  4. /settings: 🔍 öffnet alle Gruppen, Leeren wieder zu; beforeprint alles offen, afterprint wie vorher; keine JS-Fehler
"""
import argparse
import glob
import os
import re
import shutil
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import durchklicken as DK  # noqa: E402  (starts MoveEye in the test mode, the same way as the tour)

FEHLER = []
# /info (Gästeseite): 4.97.1 wieder ohne Klappen wie 4.95.1 (Besitzer 15.12.2026) - geprüft in werkzeuge/einst_karten_test.py
SEITEN = {"/help": "#hbody details.hsec, details[data-lk]", "/blinki/steuern": "details[data-lk]",
          "/settings": "#ms-list details.lkm", "/build": "details.wk"}


def ok(c, was):
    print(("  ✓ " if c else "  ✗ ") + was, flush=True)
    if not c:
        FEHLER.append(was)
    return c


ZU = """sel => { const ds = [...document.querySelectorAll(sel)].filter(d => d.getClientRects().length);
  return {n: ds.length, offen: ds.filter(d => d.open).map(d => d.id || d.dataset.wk || d.dataset.lk || '?'),
          h: document.documentElement.scrollHeight / innerHeight}; }"""
MERK = "() => JSON.parse(localStorage.getItem('mwbau-zu') || '{}')"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--bilder", default="")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei) if a.datei else max(glob.glob(os.path.join(DK.REPO, "webcam_bewegung_*_*_*.py")),
                                                          key=lambda p: [int(x) for x in re.findall(r"(\d+)_(\d+)_(\d+)\.py$", p)[0]])
    print("Lange Seiten einklappbar · " + os.path.basename(datei), flush=True)
    if a.bilder:
        os.makedirs(a.bilder, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="mw_lkklappen_")
    proc, base = DK.starten(datei, tmp, DK.freier_port())
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])
            ctx = br.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, locale="de-CH",
                                 http_credentials={"username": "admin", "password": DK.PASSWORT})
            ctx.add_init_script("try{localStorage.setItem('mw-lang','de');localStorage.setItem('mw-sheet','full');"
                                "localStorage.setItem('mw-tours-seen','[\"live\",\"protect\",\"history\",\"settings\",\"sim\",\"more\",\"cams\",\"tools\",\"play\"]')}catch(e){}")
            pg = ctx.new_page()
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)[:200]))

            def laden(u, warte=2500):
                pg.goto(base + u, wait_until="domcontentloaded"); pg.wait_for_timeout(warte)

            # 1. first visit: everything closed, at most 3 screens
            for u, sel in SEITEN.items():
                laden(u)
                z = pg.evaluate(ZU, sel)
                ok(z["n"] >= (2 if u == "/build" else 3) and not z["offen"], "%s: %d Klappen, alle zu %s" % (u, z["n"], z["offen"] or ""))
                ok(z["h"] <= 3.0, "%s: %.1f Bildschirme hoch (höchstens 3)" % (u, z["h"]))
                if a.bilder:
                    pg.screenshot(path=os.path.join(a.bilder, "zu_" + u.strip("/").replace("/", "_") + ".png"), full_page=True)
            laden("/protect")
            # 4.99.0 (Besitzer 15.12.2026 20:59): «Schutz» und «Modus» oben ohne Klappen wie bisher, ab «Bei Alarm» Karten (einst_karten_test 2b)
            ok(pg.evaluate("() => { const t = document.getElementById('sk-top'); return !!t && !t.closest('details') && !document.querySelector('#sk-mode details.lkm')"
                           " && document.querySelectorAll('#ms-list > section.lkc details.lkm').length >= 4; }"),
               "/protect: «Schutz» / «Modus» ohne Klappen, ab «Bei Alarm» Karten (4.99.0)")

            # 2. tap = open + remembered, nothing removed
            laden("/morse")
            ok(pg.evaluate("() => document.documentElement.scrollHeight / innerHeight") <= 2.0 and pg.locator("#mo-text").is_visible() and not pg.locator("#mo-recv").is_visible(),
               "/morse: höchstens 2 Bildschirme, «Senden» gewählt")
            pg.locator("#mo-view button").nth(1).click(); pg.wait_for_timeout(200)
            ok(pg.locator("#mo-recv").is_visible() and not pg.locator("#mo-text").is_visible(), "/morse: «Empfangen» antippen")
            laden("/morse")
            ok(pg.locator("#mo-recv").is_visible(), "/morse: nach dem Neuladen noch «Empfangen»")
            zu = []
            for r_, lv in (("#mo-r-chk", "#mo-lv-chk"), ("#mo-r-fmt", "#mo-fmt"), ("#mo-r-file", "#mo-lv-file"), ("#mo-r-peer", "#mo-peer"), ("#mo-r-how", "#mo-lv-how"), ("#mo-r-dl", "#mo-lv-dl")):
                pg.locator(r_).click(); pg.wait_for_timeout(400)
                if not pg.locator(lv).is_visible():
                    zu.append(lv + " öffnet nicht")
                pg.locator(lv + " .fx-x").click(); pg.wait_for_timeout(500)
                if pg.locator(lv).is_visible():
                    zu.append(lv + " schliesst nicht")
            ok(not zu, "/morse: jede Zeile öffnet ihre Ebene, × führt zurück %s" % (zu or ""))
            laden("/blinki/steuern")
            pg.click("#bks-r-f > summary"); pg.wait_for_timeout(300)
            g = pg.locator("#bks-rights details.bks-g").first
            ok(g.count() == 1 and not g.evaluate("d => d.open"), "/blinki/steuern: Rechte-Liste offen, ihre Gruppen zu")
            g.locator(":scope > summary > span").click(); pg.wait_for_timeout(300)
            gid = g.evaluate("d => d.dataset.wk")
            ok(pg.evaluate(MERK).get(gid) is True, "/blinki/steuern: Gruppe gemerkt (%s)" % gid)
            laden("/blinki/steuern")
            ok(pg.evaluate("id => { const d = document.querySelector('details[data-wk=\"' + id + '\"]'); return !!d && d.open; }", gid),
               "/blinki/steuern: nach dem Neuladen (Liste neu gezeichnet) Gruppe noch offen")

            # 3. the manual: contents, search, jumps
            laden("/help")
            ts = pg.evaluate("() => document.querySelector('#toc-s').textContent")
            n = pg.evaluate("() => document.querySelectorAll('#hbody details.hsec').length")
            ok(("Inhalt (%d)" % n) in ts and n > 20, "/help: «%s» (%d Kapitel)" % (ts, n))
            pg.click("#h-live > summary"); pg.wait_for_timeout(300)
            ok(pg.evaluate(MERK).get("help-live") is True, "/help: Kapitel antippen = gemerkt")
            pg.fill("#q", "ntfy"); pg.wait_for_timeout(700)
            s = pg.evaluate("""() => { const ds = [...document.querySelectorAll('#hbody details.hsec')];
              const sh = ds.filter(d => !d.classList.contains('nohit')); return {hits: sh.length, open: sh.every(d => d.open), mark: document.querySelectorAll('#hbody mark').length,
              alle: ds.length}; }""")
            ok(0 < s["hits"] < s["alle"] and s["open"] and s["mark"] > 0, "/help: Suche «ntfy» öffnet nur Treffer (%d von %d) und markiert (%d)" % (s["hits"], s["alle"], s["mark"]))
            m = pg.evaluate(MERK)
            ok(not any(k.startswith("help-") and v for k, v in m.items() if k != "help-live"), "/help: die Suche merkt nichts")
            pg.fill("#q", ""); pg.wait_for_timeout(700)
            s = pg.evaluate("() => [...document.querySelectorAll('#hbody details.hsec')].filter(d => d.open).map(d => d.id)")
            ok(s == ["h-live"], "/help: Suche leeren = wieder wie gemerkt (%s)" % s)
            pg.click("#h-live > summary"); pg.wait_for_timeout(300)                      # (closed again)
            laden("/help#alarm")
            ok(pg.evaluate("() => document.getElementById('h-alarm').open"), "/help#alarm: Ziel-Kapitel offen")
            pg.evaluate("() => { location.hash = 'notify'; }"); pg.wait_for_timeout(500)
            ok(pg.evaluate("() => document.getElementById('h-notify').open"), "/help: Sprung #notify öffnet das Kapitel")
            pg.evaluate("() => window.dispatchEvent(new Event('beforeprint'))")
            ok(pg.evaluate("() => [...document.querySelectorAll('#hbody details.hsec')].every(d => d.open)"), "/help: beforeprint alles offen")
            pg.evaluate("() => window.dispatchEvent(new Event('afterprint'))")
            ok(pg.evaluate("() => !document.getElementById('h-start').open"), "/help: afterprint wie vorher")

            # 4. settings: search opens all groups, empty = as remembered
            laden("/settings")
            pg.click("#ms-find"); pg.wait_for_timeout(300)
            pg.fill("#ms-qi", "akku"); pg.wait_for_timeout(600)
            s = pg.evaluate("() => [...document.querySelectorAll('#ms-list details.lkm')].filter(d => d.getClientRects().length).every(d => d.open)")
            ok(s, "/settings: 🔍 «akku» – die Gruppen mit Treffern offen")
            pg.fill("#ms-qi", ""); pg.wait_for_timeout(600)
            ok(pg.evaluate("() => [...document.querySelectorAll('#ms-list details.lkm')].every(d => !d.open)"), "/settings: Suche leeren = wieder zu")
            pg.click("#ms-list details.lkm >> nth=0 >> summary"); pg.wait_for_timeout(300)
            ok(pg.locator("#ms-list details.lkm >> nth=0 >> .mi >> nth=0").is_visible(), "/settings: Gruppe antippen zeigt die Zeilen")
            ok(not errs, "keine JS-Fehler %s" % (errs[:3] if errs else ""))
            ctx.close()
            br.close()
    finally:
        proc.terminate()
        try:
            proc.wait(10)
        except Exception:
            proc.kill()
        shutil.rmtree(tmp, ignore_errors=True)
    print("\n%s" % ("OK" if not FEHLER else "FEHLER: %d\n  - %s" % (len(FEHLER), "\n  - ".join(FEHLER))))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
