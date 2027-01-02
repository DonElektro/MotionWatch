#!/usr/bin/env python3
"""Test: die Startseite der Homepage zeigt nur die Ansicht «Text» (Besitzer 30.11.2026, Teil 639zzzh).

Die Startseite (hp_index_html, 5 und 6 Kacheln) wird von einem kleinen Server auf localhost ausgeliefert und im Browser
(Playwright, Handy 390 × 844 und PC 1366 × 768) geprüft:
  * ab Werk «Text»: Klasse v-t, kein Symbol (Bewegungs-Skizze) sichtbar, die Titel mit Emoji, alle Texte sichtbar;
  * der Schalter «Ansicht» ist ausgeblendet (steht aber noch im Code);
  * eine früher gemerkte Wahl (alter Schlüssel «mw.hp.ansicht» = «st» oder «s») gilt nicht mehr: weiter «Text»;
  * nur in der Vorschau des Admins (Pfad /startbilder/vorschau) erscheint der Schalter und wirkt noch;
  * keine JS-Fehler.

  python3 werkzeuge/hp_nur_text_test.py [--datei webcam_bewegung_X_Y_Z.py] [--bilder ORDNER]
"""
import argparse
import functools
import glob
import http.server
import os
import re
import shutil
import sys
import tempfile
import threading

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
FEHLER = []
N = {"ok": 0}


def ok(cond, what):
    if cond:
        N["ok"] += 1
    else:
        FEHLER.append(what)
        print("  ✗ " + what, flush=True)


def neueste():
    return sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                  key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1]


def laden(datei, home):
    os.environ["MOTIONWATCH_HOME"] = home
    ns = {"__name__": "mw_hp_nur_text_test", "__file__": os.path.abspath(datei)}
    exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
    return ns


ZUSTAND_JS = ("() => { const M = document.querySelector('main.tiles'), T = [...M.querySelectorAll('.tile')], "
              "vis = e => { if (!e) return false; const r = e.getBoundingClientRect(); return r.width > 4 && r.height > 4 && getComputedStyle(e).display !== 'none'; }; "
              "const sw = M.querySelector('.vsw'); return {cls: M.className, n: T.length, da: T.map(vis), sym: T.map(t => vis(t.querySelector('svg.sym'))), "
              "symda: M.querySelectorAll('svg.sym').length, tt: T.map(t => t.querySelector('.tt').textContent), ttv: T.map(t => vis(t.querySelector('.tt'))), "
              "sw: !!sw, swv: vis(sw), pressed: [...M.querySelectorAll('.vsw button')].filter(b => b.getAttribute('aria-pressed') === 'true').map(b => b.dataset.v), "
              "scroll: document.documentElement.scrollWidth, w: innerWidth}; }")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default=None)
    ap.add_argument("--bilder", default=None, help="Ordner für Bildschirmfotos")
    a = ap.parse_args()
    datei = a.datei or neueste()
    print("Datei:", os.path.basename(datei), flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_hp_text_")
    try:
        ns = laden(datei, os.path.join(tmp, "home"))
        web = os.path.join(tmp, "web")
        for unter in ("", "startbilder/vorschau"):
            os.makedirs(os.path.join(web, unter), exist_ok=True)
        bild = lambda k: "data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw=="      # (die echten Bilder prüft hp_auswahl_test.py)
        seiten = {"6": ns["hp_index_html"]([1, 2, 3, 4], True, False, True, bild), "5": ns["hp_index_html"]([], False, False, True, bild)}
        for k, h in seiten.items():
            ok('class="vsw" role="group" aria-labelledby="vsw-l" hidden>' in h and ' v-t">' in h and 'svg class="sym"' in h,
               "Seite %s: Schalter hidden, ab Werk v-t, Symbole noch im Code" % k)
            for unter in ("", "startbilder/vorschau"):
                with open(os.path.join(web, unter, "s%s.html" % k), "w", encoding="utf-8") as f:
                    f.write(h)
        if a.bilder:
            os.makedirs(a.bilder, exist_ok=True)
        class Still(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *x):
                pass
        hd = functools.partial(Still, directory=web)
        srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), hd)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        base = "http://127.0.0.1:%d/" % srv.server_address[1]
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            br = pw.chromium.launch()
            for w, h, mob, nm in ((390, 844, True, "handy"), (1366, 768, False, "pc")):
                cx = br.new_context(viewport={"width": w, "height": h}, device_scale_factor=2 if mob else 1, is_mobile=mob, has_touch=mob, locale="de-CH")
                pg = cx.new_page()
                es = []
                pg.on("pageerror", lambda e: es.append(str(e)))
                pg.on("console", lambda m: es.append(m.text) if m.type == "error" else None)
                for k, n in (("6", 6), ("5", 5)):
                    for alt in (None, "st", "s"):
                        pg.goto(base + "s%s.html" % k, wait_until="load")
                        if alt:
                            pg.evaluate("v => { localStorage.clear(); localStorage.setItem('mw.hp.ansicht', v); }", alt)
                            pg.reload(wait_until="load")
                        else:
                            pg.evaluate("() => localStorage.clear()")
                            pg.reload(wait_until="load")
                        pg.wait_for_function("() => document.querySelector('main.tiles').classList.contains('v-t') || "
                                             "document.querySelector('main.tiles').classList.contains('v-st')", timeout=10000)
                        s = pg.evaluate(ZUSTAND_JS)
                        pg.click("#wt-testen")                            # 02.01.2027: die zweite Welt der Auswahl, dann zurück
                        s2 = pg.evaluate(ZUSTAND_JS)
                        pg.click("#wt-gamen")
                        wie = "%s %d × %d, %d Kacheln, %s" % (nm, w, h, n, "ohne Speicher" if not alt else "alte Wahl «%s»" % alt)
                        ok(s["n"] == n and "v-t" in s["cls"].split() and "v-st" not in s["cls"] and "v-s" not in s["cls"].split(),
                           "%s: Ansicht «Text» (%s)" % (wie, s["cls"]))
                        ok(s["symda"] == n and not any(s["sym"]), "%s: kein Symbol sichtbar %s" % (wie, s["sym"]))
                        ok(s["ttv"] == s["da"] and s2["ttv"] == s2["da"] and not any(s2["sym"]) and all(x or y for x, y in zip(s["da"], s2["da"])) and sum(s["da"]) == 3
                           and "📷 MoveEye" in s["tt"] and s["tt"] == s2["tt"], "%s: Titel sichtbar, mit Emoji %s" % (wie, s["tt"]))
                        ok(s["sw"] and not s["swv"] and s["pressed"] == ["t"], "%s: Schalter ausgeblendet (im Code: %s)" % (wie, s["sw"]))
                        ok(s["scroll"] <= s["w"], "%s: keine waagrechte Bildlaufleiste" % wie)
                        if a.bilder and alt in (None, "st"):
                            pg.screenshot(path=os.path.join(a.bilder, "nachher_%s_%s%s.png" % (nm, k, "" if not alt else "_alt_st")))
                # admin preview: the switch is there and still works (stored under the new key)
                pg.goto(base + "startbilder/vorschau/s6.html", wait_until="load")
                pg.evaluate("() => localStorage.clear()")
                pg.reload(wait_until="load")
                pg.wait_for_function("() => !document.querySelector('.vsw').hidden", timeout=10000)
                s = pg.evaluate(ZUSTAND_JS)
                ok(s["swv"] and "v-t" in s["cls"].split() and s["pressed"] == ["t"], "%s Vorschau: Schalter sichtbar, ab Werk «Text»" % nm)
                pg.click('.vsw button[data-v="st"]')
                s = pg.evaluate(ZUSTAND_JS)
                ok("v-st" in s["cls"] and s["sym"] == s["da"] and sum(s["da"]) == 3, "%s Vorschau: «Symbol + Text» wirkt noch" % nm)
                ok(pg.evaluate("() => localStorage.getItem('mw.hp.ansicht.2')") == "st", "%s Vorschau: Wahl unter dem neuen Schlüssel" % nm)
                if a.bilder:
                    pg.screenshot(path=os.path.join(a.bilder, "nachher_%s_vorschau_admin_st.png" % nm))
                pg.evaluate("() => localStorage.clear()")
                ok(not es, "%s: keine JS-Fehler %s" % (nm, es[:3]))
                cx.close()
            br.close()
        srv.shutdown()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("%d Prüfungen in Ordnung, %d Fehler" % (N["ok"], len(FEHLER)), flush=True)
    if FEHLER:
        print("FEHLER:\n  " + "\n  ".join(FEHLER))
        sys.exit(1)
    print("OK – Homepage nur «Text»")


if __name__ == "__main__":
    main()
