#!/usr/bin/env python3
"""LED-Farbpunkte (Teil 639zzzzzzzzzzzzzw) und kompakte Leiste (639o, 5.17.0, Besitzer 21.12.2026):
21 Farbauswahlen mit Punkt + Muster, Punkt folgt der Wahl, «aus» ohne Farbe; Leiste: 🎓 ohne Wort, Ring wenn an, 3 runde Knöpfe;
beide Stile, Handy 390, kein seitliches Scrollen, keine JS-Fehler.
Aufruf: python3 werkzeuge/led_punkte_test.py --datei webcam_bewegung_X_Y_Z.py"""
import argparse, os, sys, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import durchklicken as dk
from playwright.sync_api import sync_playwright

ap = argparse.ArgumentParser(); ap.add_argument("--datei", required=True); a = ap.parse_args()
fehler = []


def ok(b, t):
    print(("  ok     " if b else "  FEHLER ") + t)
    if not b:
        fehler.append(t)


p, base = dk.starten(os.path.abspath(a.datei), tempfile.mkdtemp(), dk.freier_port())
try:
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        for stil in ("classic", "apple"):
            print("Stil", stil)
            ctx = br.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, locale="de-CH",
                                 http_credentials={"username": "admin", "password": getattr(dk, "PASSWORD", None) or dk.PASSWORT})
            ctx.route("**/*", lambda r: r.abort() if not r.request.url.startswith(base) else r.continue_())
            pg = ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
            if stil == "apple":
                pg.goto(base + "/settings#st-card", wait_until="domcontentloaded"); time.sleep(2.5)
                pg.click("#st-card .fx-pick button[data-v=apple]"); time.sleep(1.5)
            pg.goto(base + "/settings", wait_until="domcontentloaded"); time.sleep(3)
            try:                                               # 21.12.2026: im CI unter Last kamen die Punkte im Apple-Stil später (0 nach 3 s)
                pg.wait_for_function("() => document.querySelectorAll('.lp-w > select[data-key]').length >= 21", timeout=20000)
            except Exception:
                pass
            n = pg.evaluate("() => document.querySelectorAll('.lp-w > select[data-key]').length")
            ok(n == 21, "%s: 21 Farbauswahlen mit Punkt (%d)" % (stil, n))
            z = pg.evaluate("""() => { const s = document.querySelector('select[data-key="cled_col_hi"]'), w = s.parentElement;
                return {d: w.querySelector('.lp-d').className, m: w.querySelector('.lp-m').textContent, bg: w.querySelector('.lp-d').style.background}; }""")
            ok("flash1_10" in z["d"] and z["m"] == "1 Blitz alle 10 s" and z["bg"], "%s: Akku hoch = Punkt + «1 Blitz alle 10 s» (%s)" % (stil, z))
            pg.evaluate("""() => { const s = document.querySelector('select[data-key="cled_col_hi"]'); s.value = 'off'; s.dispatchEvent(new Event('change')); }""")
            z2 = pg.evaluate("""() => { const w = document.querySelector('select[data-key="cled_col_hi"]').parentElement;
                return {d: w.querySelector('.lp-d').className, m: w.querySelector('.lp-m').textContent}; }""")
            ok("off" in z2["d"] and z2["m"] == "", "%s: «aus» = leerer Ring, kein Muster (%s)" % (stil, z2))
            b = pg.evaluate("""() => { const m = document.getElementById('mwb-mode'), l = m.querySelector('.l'), r = m.getBoundingClientRect();
                return {lv: l ? getComputedStyle(l).display : 'none', w: Math.round(r.width), h: Math.round(r.height),
                        f: Math.round(document.getElementById('ms-find').getBoundingClientRect().width), is: m.classList.contains('is'),
                        bw: getComputedStyle(m).borderTopWidth}; }""")
            ok(b["lv"] == "none" and abs(b["w"] - b["h"]) <= 2 and b["w"] <= 46 and b["f"] <= 46, "%s: 🎓 ohne Wort, rund, klein (%s)" % (stil, b))
            ok(not b["is"] or b["bw"] == "2px", "%s: Experte an = Ring 2 px (%s)" % (stil, b["bw"]))
            sw = pg.evaluate("() => document.documentElement.scrollWidth")
            ok(sw <= 390, "%s: kein seitliches Scrollen (%d)" % (stil, sw))
            ok(not errs, "%s: keine JS-Fehler %s" % (stil, errs[:2]))
            ctx.close()
        br.close()
finally:
    p.kill()
if fehler:
    print("FEHLER: %d" % len(fehler)); sys.exit(1)
print("LED-Punkte + Leiste: OK")
