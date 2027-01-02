#!/usr/bin/env python3
"""Test MoveEye 5.1.1: Seiten ruhig zeigen (Teil 639zzzzzzzzzzz, Besitzer 17.12.2026 13:44).

Entscheid des Besitzers (Codewort 17.12.2026 13:44): «Auf den meisten Seiten dauert es einen Moment, bis die Darstellung richtig ist»
  – einfachste Lösung, für alle Seiten: im gemeinsamen Seitenkopf jede Seite unsichtbar halten, bis ihr Umbau fertig ist, dann ohne
  Flackern zeigen; Rückfall spätestens nach 2 s (auch bei JS-Fehler); die Umbau-Teile melden «fertig»; Seiten ohne Umbau sofort;
  nur Inhalt verstecken, Kopfzeile / × sofort sichtbar; Drucken / PDF unverändert; kein Verhalten ändern, nichts entfernen.

  python3 werkzeuge/ruhig_zeigen_test.py [--datei X.py] [--seiten /a,/b]

Browser (Playwright, Handy 390 × 844, MoveEye im Testmodus wie der Rundgang durchklicken.py):
  1. je Seite (/settings /protect /more /recordings /help /build /wetter; Rückfall hier erst nach 8 s, damit ein langsamer Rechner das
     «fertig» der Teile prüft): alle 50 ms Höhe der Seite, Zahl der Karten (details.lkm)
     und ob der Inhalt sichtbar ist – solange er sichtbar ist, nie ein Zwischenzustand mit dem alten Aufbau (Höhe wie am Schluss,
     ± 15 % / 150 px; gleich viele Karten); die Kopfzeile ist sichtbar, sobald es sie gibt; <style id=mw-bau-css> steht zuerst in <head>
  2. Rückfall: ein Teil meldet nie «fertig» -> nach 2 s doch sichtbar (data-mw-bau=rueckfall, der Wartende steht in data-mw-bau-offen);
     währenddessen Kopfzeile sichtbar, Inhalt nicht; Drucken (media print) zeigt den Inhalt auch dann
  3. JS-Fehler beim Laden -> die Seite erscheint trotzdem
  4. Hülle (MWFX.openFrame aus «Mehr»): × der Hülle sofort sichtbar, die Seite im Rahmen erscheint
  5. (18.12.2026) ein Untermenü-Fenster öffnet, während die Seite noch baut (Sprung /settings#s=…): sein × ist sofort sichtbar und
     antippbar (body.fx-open zeigt den Inhalt) – CI-Nachtlauf 18.12.2026 «Radio › ⚙ (neue Hülle): × antippbar» war rot
"""
import argparse
import glob
import os
import re
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import durchklicken as DK  # noqa: E402  (starts MoveEye in the test mode, the same way as the tour)

FEHLER = []
SEITEN = "/settings,/protect,/more,/recordings,/help,/build,/wetter"


def ok(c, was):
    print(("  ✓ " if c else "  ✗ ") + was, flush=True)
    if not c:
        FEHLER.append(was)
    return c


def neueste():
    return max(glob.glob(os.path.join(DK.REPO, "webcam_bewegung_*_*_*.py")),
               key=lambda p: [int(x) for x in re.findall(r"(\d+)_(\d+)_(\d+)\.py$", p)[0]])


# every 50 ms: [ms, content hidden?, page height, number of cards, header visible?] - the tip card (#gd-card) is hidden like in the tour
MESSEN = r"""
window.__rz = [];
document.addEventListener("DOMContentLoaded", () => { const s = document.createElement("style");
  s.textContent = "#gd-card,#g2-ov,#g2-spot,#g2-bub{display:none!important}"; document.head.appendChild(s); });
(function s() {
  const H = document.documentElement, b = document.body, m = b && document.querySelector("body>main"), h = b && document.querySelector("body>header");
  if (m) { const hc = h && getComputedStyle(h), mc = getComputedStyle(m);
    __rz.push([Math.round(performance.now()), mc.visibility === "hidden" || +mc.opacity === 0, H.scrollHeight,
               document.querySelectorAll("details.lkm").length, !h || (hc.visibility !== "hidden" && +hc.opacity > 0 && h.getBoundingClientRect().height > 0)]); }
  if (performance.now() < 9000) setTimeout(s, 50);
})();
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--seiten", default=SEITEN)
    a = ap.parse_args()
    datei = os.path.abspath(a.datei) if a.datei else neueste()
    print("Seiten ruhig zeigen mit %s" % os.path.basename(datei), flush=True)
    src = open(datei, encoding="utf-8", errors="replace").read()
    ok("PAGE_FILTERS.append(_pf_rz)" in src, "Teil 639zzzzzzzzzzz eingetragen (PAGE_FILTERS)")
    tmp = tempfile.mkdtemp(prefix="mw_ruhig_")
    proc, base = DK.starten(datei, tmp, DK.freier_port())
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])

            def kontext(extra=""):
                ctx = br.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, locale="de-CH",
                                     http_credentials={"username": "admin", "password": DK.PASSWORT}, color_scheme="dark")
                ctx.add_init_script("try{localStorage.setItem('mw-lang','de');localStorage.setItem('mw-sheet','full');"
                                    "localStorage.setItem('mw-tours-seen','[\"live\",\"protect\",\"history\",\"settings\",\"sim\",\"more\",\"cams\",\"tools\",\"play\"]')}catch(e){}"
                                    + MESSEN + extra)
                pg = ctx.new_page(); pg.set_default_timeout(60000)   # only how long to wait for a page (/settings is the slowest); nothing is measured with it
                err = []
                pg.on("pageerror", lambda e: err.append(str(e)[:200]))
                return ctx, pg, err

            # 1. every page: never visible with the old layout - the fallback later than 2 s (window.MW_BAU_MAX_MS), so that a slow
            #    runner tests the «fertig» of the parts and not the fallback (that one: step 2)
            ctx, pg, err = kontext("window.MW_BAU_MAX_MS = 8000;")
            pg.goto(base + "/more"); pg.wait_for_timeout(1500)            # warm up (first request of the server)
            for s in [x for x in a.seiten.split(",") if x]:
                print(s, flush=True)
                del err[:]
                pg.goto(base + s, wait_until="commit")
                pg.wait_for_timeout(6200)
                pg.wait_for_function("() => !document.documentElement.classList.contains('mw-bau')", timeout=9000)
                pg.wait_for_timeout(1500)
                log = pg.evaluate("window.__rz")
                info = pg.evaluate("() => ({bau: document.documentElement.dataset.mwBau || '', offen: document.documentElement.dataset.mwBauOffen || '',"
                                   " ms: window.MWBAU ? MWBAU.ms : -1, erst: (document.head.firstElementChild || {}).id || ''})")
                ok(info["erst"] == "mw-bau-css", "%s: <style id=mw-bau-css> steht zuerst in <head>" % s)
                ok(info["bau"] == "fertig", "%s: Seite gezeigt, sobald die Teile «fertig» melden (%s %s, nach %s ms)" % (s, info["bau"], info["offen"], info["ms"]))
                end_h, end_k = log[-1][2], log[-1][3]
                sicht = [x for x in log if not x[1]]
                falsch = [x for x in sicht if abs(x[2] - end_h) > max(150, 0.15 * end_h) or x[3] != end_k]
                ok(bool(sicht), "%s: Inhalt am Schluss sichtbar" % s)
                ok(not falsch, "%s: nie ein sichtbarer Zwischenzustand (Schluss %d px = %.1f Bildschirme, %d Karten)%s"
                   % (s, end_h, end_h / 844.0, end_k, (" – sichtbar anders: " + str([(x[0], x[2], x[3]) for x in falsch[:5]])) if falsch else ""))
                ok(all(x[4] for x in log), "%s: Kopfzeile immer sichtbar (auch solange der Inhalt wartet)" % s)
                vorher = [x for x in log if x[1]]
                print("    sichtbar ab %s ms (Seitenanfang), unsichtbar gemessen: %d × 50 ms" % (sicht[0][0] if sicht else "–", len(vorher)), flush=True)
                ok(not err, "%s: keine JS-Fehler %s" % (s, err[:2]))
            ctx.close()

            # 2. fallback: a part never says «fertig»; printing shows the content anyway
            # The waiting part registers in the very moment MWBAU is created - not at DOMContentLoaded: on a busy computer that came after
            # the 2 s, the page was shown already and «test-nie» was refused. What holds «while it waits» is looked at with 60 s (the same
            # switch as in 1.), so that a slow computer cannot be late; the 2 s themselves are checked after that on a fresh page.
            nie = ("let mwb; Object.defineProperty(window, 'MWBAU', {configurable: true, get: () => mwb, set: v => { mwb = v; v.warte('test-nie');"
                   " const t0 = Date.now(); setTimeout(() => { window.__uhr2s = Date.now() - t0; }, 2000); }});")
            ctx, pg, err = kontext("if (location.pathname === '/settings') window.MW_BAU_MAX_MS = 60000; " + nie)
            pg.goto(base + "/more"); pg.goto(base + "/settings", wait_until="domcontentloaded")
            pg.wait_for_timeout(300)
            st = pg.evaluate("() => { const m = document.querySelector('body>main'), h = document.querySelector('body>header');"
                             " return {an: document.documentElement.classList.contains('mw-bau'), main: getComputedStyle(m).opacity, pe: getComputedStyle(m).pointerEvents,"
                             " kopf: getComputedStyle(h).visibility, kh: h.getBoundingClientRect().height,"
                             " x: [...h.querySelectorAll('a,button')].some(e => e.getBoundingClientRect().height > 0)}; }")
            ok(st["an"] and st["main"] == "0" and st["pe"] == "none", "Rückfall: solange ein Teil wartet, ist der Inhalt unsichtbar (opacity 0) und nicht antippbar")
            ok(pg.evaluate("document.querySelector('body>main').innerText.trim().length") > 0, "Rückfall: innerText des Inhalts lesbar, auch solange er wartet (kein visibility:hidden)")
            ok(st["kopf"] == "visible" and st["kh"] > 0 and st["x"], "Rückfall: Kopfzeile mit ihren Knöpfen sofort sichtbar")
            pg.emulate_media(media="print")
            ok(pg.evaluate("getComputedStyle(document.querySelector('body>main')).opacity") == "1", "Drucken / PDF: Inhalt sichtbar (auch während des Wartens)")
            pg.emulate_media(media="screen")
            ctx.close()
            ctx, pg, err = kontext(nie)                                   # now with the real 2 s
            pg.goto(base + "/more"); pg.wait_for_timeout(2500)
            pg.goto(base + "/settings", wait_until="domcontentloaded")
            pg.wait_for_function("() => !document.documentElement.classList.contains('mw-bau') && window.__uhr2s", timeout=20000)
            pg.wait_for_timeout(500)                                      # (a fade of the page itself may still run)
            info = pg.evaluate("() => ({bau: document.documentElement.dataset.mwBau, offen: document.documentElement.dataset.mwBauOffen || '', ms: MWBAU.ms, uhr: window.__uhr2s || 0})")
            ok(info["bau"] == "rueckfall" and "test-nie" in info["offen"].split(), "Rückfall gegriffen (%s, wartete: %s)" % (info["bau"], info["offen"]))
            # measured against a 2.000 s timer of the test in the same page (started in the same moment): a stalled computer delays both alike,
            # a wrong time in MoveEye only one of them
            ok(info["ms"] >= 1800 and abs(info["ms"] - info["uhr"]) <= 300,
               "Rückfall nach ~2 s (%d ms nach dem Seitenanfang, die Uhr des Tests für 2 s: %d ms)" % (info["ms"], info["uhr"]))
            ok(pg.evaluate("getComputedStyle(document.querySelector('body>main')).opacity") == "1", "Rückfall: Inhalt danach sichtbar")
            ctx.close()

            # 3. a JS error while loading: the page shows anyway
            ctx, pg, err = kontext("document.addEventListener('DOMContentLoaded', () => { throw new Error('Testfehler ruhig_zeigen'); });")
            pg.goto(base + "/help", wait_until="domcontentloaded")
            pg.wait_for_function("() => !document.documentElement.classList.contains('mw-bau')", timeout=6000)
            pg.wait_for_timeout(500)                                      # (a fade of the page itself may still run)
            ok(any("Testfehler" in e for e in err), "JS-Fehler beim Laden ausgelöst")
            ok(pg.evaluate("getComputedStyle(document.querySelector('body>main')).opacity") == "1", "JS-Fehler: Seite trotzdem sichtbar")
            ctx.close()

            # 5. (CI-Nachtlauf 18.12.2026, Untermenü-Test «Radio › ⚙»: × nicht antippbar) a sub-menu window opens while the page still
            #    builds (a jump /settings#s=…): its × is visible and can be tapped at once - body.fx-open shows the content
            ctx, pg, err = kontext("window.MW_BAU_MAX_MS = 60000; if (location.pathname === '/settings') document.addEventListener('DOMContentLoaded', () => MWBAU.warte('test-halt'));")
            pg.goto(base + "/more"); pg.wait_for_timeout(1500)
            pg.goto(base + "/settings", wait_until="domcontentloaded")
            pg.wait_for_function("() => document.querySelectorAll('#ms-list button.mi').length > 3", timeout=15000)
            pg.evaluate("() => { const r = [...document.querySelectorAll('#ms-list button.mi')].find(x => !x.hidden) || document.querySelector('#ms-list button.mi'); r.click(); }")
            pg.wait_for_timeout(900)                                      # (the window slides in)
            st = pg.evaluate("""() => { const w = [...document.querySelectorAll('.fx-win')].find(e => e.getClientRects().length && !e.classList.contains('fx-park'));
                const x = w && w.querySelector('.fx-x'); if (!x) return {x: false}; const r = x.getBoundingClientRect(), h = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2);
                return {x: true, bau: document.documentElement.classList.contains('mw-bau'), hit: !!(h && (h === x || x.contains(h))), was: h ? h.tagName + '#' + h.id : '',
                        op: getComputedStyle(document.querySelector('body>main')).opacity}; }""")
            ok(st.get("x") and st.get("bau"), "Untermenü offen, während die Seite noch baut (%s)" % st)
            ok(st.get("hit") and st.get("op") == "1", "Untermenü während des Umbaus: × sichtbar und antippbar (oben: %s, Deckkraft %s)" % (st.get("was"), st.get("op")))
            ctx.close()

            # 4. in the hull of MoveEye: its × at once, the page inside appears
            ctx, pg, err = kontext()
            pg.goto(base + "/more"); pg.wait_for_function("() => !!window.MWFX && !!MWFX.openFrame")
            pg.evaluate("() => MWFX.openFrame('/settings')")
            pg.wait_for_timeout(150)
            xs = pg.evaluate(r"""() => [...document.querySelectorAll('button, a')].filter(e => /^(×|✕|‹ .+)$/.test((e.textContent || '').trim())
                 && e.getBoundingClientRect().height > 0 && getComputedStyle(e).visibility !== 'hidden').length""")
            ok(xs >= 1, "Hülle: × bzw. «‹ Zurück» sofort sichtbar")
            # wait for the page in the frame itself instead of a fixed 4 s (a busy computer needs longer for /settings)
            da = "() => !!document.querySelector('body>main') && !document.documentElement.classList.contains('mw-bau') && getComputedStyle(document.querySelector('body>main')).opacity === '1'"
            for _i in range(120):
                fr = [f for f in pg.frames if f != pg.main_frame and "/settings" in f.url]
                try:
                    if fr and fr[0].evaluate(da):
                        break
                except Exception:
                    pass                                                  # (the frame is just loading)
                pg.wait_for_timeout(500)
            ok(bool(fr), "Hülle: /settings im Rahmen geladen")
            if fr:
                ok(fr[0].evaluate("() => !document.documentElement.classList.contains('mw-bau') && getComputedStyle(document.querySelector('body>main')).opacity === '1'"),
                   "Hülle: Seite im Rahmen erscheint (%s)" % fr[0].evaluate("document.documentElement.dataset.mwBau || ''"))
            ok(not err, "Hülle: keine JS-Fehler %s" % err[:2])
            ctx.close()
            br.close()
    finally:
        proc.kill()
    print("\n%s" % ("ALLES OK" if not FEHLER else "%d FEHLER:\n  - " % len(FEHLER) + "\n  - ".join(FEHLER)), flush=True)
    sys.exit(1 if FEHLER else 0)


if __name__ == "__main__":
    main()
