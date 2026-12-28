#!/usr/bin/env python3
"""Direktlinks auf langsamen Geräten (MoveEye 5.38.0, Teile 530 / 639zzzg / 639zzzzzzzzzzz): /settings#s=batt öffnete ein leeres Fenster «Akku».

Der Link-Öffner von 639zzzg hängte die Karte ins Fenster, bevor die Einstellungen gebaut waren; regroup() (530) holte sie danach wieder heraus.
Browser (Handy 390 px), Prozessor mit CDP Emulation.setCPUThrottlingRate gebremst (1x, 3x, 6x); mit Bremse antwortet auch
/api/triggers 1,5 s später (ein langsamer Pi rechnet auch die Antworten langsam; ohne das hing es vom Rechner ab, ob der Link zu früh war):
  1. Direktlinks #s=… und alte Anker (#sec:…) auf Karten in Gruppen (Einstellungen und Schutz): das Fenster ist offen, die Karte liegt darin und ihr
     Inhalt ist sichtbar - auch noch, nachdem die Seite fertig gebaut ist
  2. die Unterabschnitte «Name ▸» (details.msub, 639zzzzzzzzz) sind bei jeder Bremse gleich viele wie ohne Bremse
  3. ohne Bremse, aber /api/triggers antwortet erst nach 8 s: Inhalt sichtbar (Karten, die build() erst macht, gingen gar nicht auf)
     ebenso, wenn die Seite schon vor dem Bau gezeigt wurde (Rückfall von MWBAU, sonst 2 s, hier 50 ms): wartet() stimmt auch dann
  4. wer während des Wartens selbst etwas antippt, behält es: der Link geht danach nicht mehr auf
  5. (haupt-42, Besitzer 27.12.2026) eine Karte antippen, bevor die Seite gebaut ist: nie ein leeres Fenster - sofort etwas zu sehen, nach dem
     Bau der Inhalt da, «×» schliesst, nochmals antippen zeigt ihn wieder (mit 5.42.0 rot)
Mit dem Stand vor der Behebung rot (1, 3 und 4).

  python3 werkzeuge/direktlink_langsam_test.py --datei webcam_bewegung_X_Y_Z.py [--bremsen 1,3,6]"""
import argparse
import os
import shutil
import sys
import tempfile
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import durchklicken as DK  # noqa: E402  (starts MoveEye in the test mode, the same way as the tour)

FEHLER = []
# address, data-view of the card
LINKS = [("/settings#s=batt", "batt"), ("/settings#s=system", "system"), ("/settings#s=sec%3ALights", "sec:Lights"),
         ("/settings#sec:Recording", "sec:Recording"), ("/protect#sec:Notifications", "sec:Notifications")]

# 5.39.0 (owner 25.12.2026, «Verbindung»): the row «WLAN / Hotspot» and its old link open the page «Verbindung» in the window of the page, no card any more
WLAN = "/settings#s=wifi"
RAHMEN = """() => { const w = [...document.querySelectorAll('.fx-win.fx-fr')].pop(), f = w && w.querySelector('iframe'); let n = 0, wo = '';
  try { wo = f.contentWindow.location.pathname; n = [...f.contentDocument.querySelectorAll('body *')].filter(e => !e.children.length && e.textContent.trim() && e.checkVisibility() && e.getBoundingClientRect().height > 8).length; } catch (e) {}
  return [((w && w.querySelector('.fx-bar b')) || {}).textContent || '', wo, n, document.body.classList.contains('ms-sub'), location.hash]; }"""

# the answers of /api/triggers come later (sessionStorage «lahm» = ms); «rueckfall» = ms until MWBAU shows the page anyway
LAHM = """(() => { let ms = 0; try { ms = +sessionStorage.getItem('lahm') || 0; window.MW_BAU_MAX_MS = +sessionStorage.getItem('rueckfall') || 0; } catch (e) {} if (!ms) return; const f0 = window.fetch.bind(window);
  window.fetch = async (u, o) => { if (String(u && u.url || u).startsWith('/api/triggers')) await new Promise(r => setTimeout(r, ms)); return f0(u, o); }; })();"""
GEBAUT = "() => document.readyState === 'complete' && !!document.querySelector('details.grp[data-view]') && !(window.MWBAU && (MWBAU.wartet('seite') || MWBAU.wartet('ms')))"
# what the user sees in the window: [open, title, the card is in it, visible settings / texts of the card, sub-sections «Name ▸» of the page]
STAND = """v => { const b = document.querySelector('#ms-page>.ms-body'), k = b && b.querySelector('[data-view="' + CSS.escape(v) + '"]');
  const n = k ? [...k.querySelectorAll(':scope>:not(summary)')].filter(e => e.checkVisibility() && e.getBoundingClientRect().height > 8 && e.innerText.trim()).length : 0;
  return [document.body.classList.contains('ms-sub'), ((document.querySelector('#ms-bar b') || {}).textContent || ''), !!k, n, document.querySelectorAll('details.msub').length]; }"""


# 5: page, row (data-ms)
FRUEH = [("/settings", "source"), ("/settings", "batt"), ("/settings", "guest"), ("/settings", "system"), ("/settings", "#fx-card"), ("/protect", "report"), ("/protect", "schedule"),
         ("/protect", "#sk-v-tools"), ("/protect", "#sk-v-siren")]
# the window: [open, title, characters to be seen, visible parts of the card]
INHALT = """() => { const k = document.querySelector('#ms-page>.ms-body>*'); return [document.body.classList.contains('ms-sub'), (document.querySelector('#ms-bar b') || {}).textContent || '',
  k ? k.innerText.trim().length : 0, k ? [...k.querySelectorAll(':scope>:not(summary)')].filter(e => e.checkVisibility() && e.getBoundingClientRect().height > 8 && e.innerText.trim()).length : 0]; }"""


def ok(c, was):
    print(("  ✓ " if c else "  ✗ ") + was, flush=True)
    if not c:
        FEHLER.append(was)
    return c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", required=True)
    ap.add_argument("--bremsen", default="1,3,6")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei)
    print("Direktlinks auf langsamen Geräten mit %s" % os.path.basename(datei), flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_direktlink_")
    proc, base = DK.starten(datei, tmp, DK.freier_port())
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])
            ctx = br.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, locale="de-CH",
                                 http_credentials={"username": "admin", "password": DK.PASSWORT})
            ctx.route("**/*", lambda r: r.continue_() if r.request.url.startswith(base) else r.abort())
            ctx.add_init_script("try{localStorage.setItem('mw-lang','de');localStorage.setItem('mw-tours-seen','[\"live\",\"protect\",\"settings\",\"more\"]')}catch(e){}" + LAHM)
            pg = ctx.new_page(); pg.set_default_timeout(90000)
            err = []
            pg.on("pageerror", lambda e: err.append(str(e)[:200]))
            cdp = ctx.new_cdp_session(pg)

            def laden(url, bremse, lahm=0):
                cdp.send("Emulation.setCPUThrottlingRate", {"rate": 1})
                pg.goto(base + "/manifest.webmanifest")          # a new page each time (only another # would not load again)
                pg.evaluate("ms => sessionStorage.setItem('lahm', ms)", lahm)
                cdp.send("Emulation.setCPUThrottlingRate", {"rate": bremse})
                pg.goto(base + url, wait_until="commit")

            def pruefen(url, v, bremse, lahm=0, soll=1):
                t0 = time.time(); laden(url, bremse, lahm)
                pg.wait_for_function(GEBAUT)
                z = None
                for _ in range(40):                              # the page is built: the window must come (a link tries for ~5 s, slower with the brake)
                    z = pg.evaluate(STAND, v)
                    if z[0]:
                        break
                    pg.wait_for_timeout(300)
                pg.wait_for_timeout(1500)                        # … and keep its content
                try:                                             # the cards of /api/zentral bring some of the sub-sections, later on a slow device
                    pg.wait_for_function("n => document.querySelectorAll('details.msub').length >= n", arg=soll, timeout=20000)
                except Exception:
                    pass
                z = pg.evaluate(STAND, v)
                ok(z[0] and z[2] and z[3] > 0, "%s, Bremse %dx%s: Fenster «%s» %s, %d Teile sichtbar (%.1f s)" % (
                    url, bremse, ", /api/triggers nach %.1f s" % (lahm / 1000) if lahm else "", z[1], "mit Inhalt" if z[3] else ("LEER" if z[0] else "NICHT OFFEN"), z[3], time.time() - t0))
                return z[4]

            def rahmen(was, n0=5):
                t0 = time.time()
                for _ in range(100):
                    z = pg.evaluate(RAHMEN)
                    if z[2] > n0:
                        break
                    pg.wait_for_timeout(300)
                pg.wait_for_timeout(1500); z = pg.evaluate(RAHMEN)      # … and it stays
                ok(z[0] == "Verbindung" and z[1] == "/settings/verbindung" and z[2] > n0 and not z[3] and z[4] == "#f=%2Fsettings%2Fverbindung",
                   "%s: Seite «%s» im Fenster, %d Texte sichtbar, keine andere Karte offen (%.1f s) %s" % (was, z[0], z[2], time.time() - t0, z[1:2] + z[3:]))

            pg.goto(base + "/more"); pg.wait_for_timeout(1500)    # warm up (first request of the server)
            print("1./2. Prozessor gebremst", flush=True)
            unter = {}
            for b in [int(x) for x in a.bremsen.split(",")]:
                for url, v in LINKS:
                    s = url.split("#")[0]; n = pruefen(url, v, b, 1500 if b > 1 else 0, unter.get(s, 1)); soll = unter.setdefault(s, n)
                    ok(n > 0 and n == soll, "%s, Bremse %dx: Unterabschnitte «Name ▸» da (%d, erwartet %d)" % (s, b, n, soll))
                laden(WLAN, b, 1500 if b > 1 else 0); pg.wait_for_function(GEBAUT); rahmen("%s, Bremse %dx" % (WLAN, b))
            print("3. späte Antwort", flush=True)
            for url, v in (LINKS[0], LINKS[3]):
                pruefen(url, v, 1, 8000)
            pg.evaluate("sessionStorage.setItem('rueckfall', 50)")   # the page is shown before its parts say that they wait (639zzzzzzzzzzz)
            pruefen(LINKS[0][0], LINKS[0][1], 1, 2500)
            ok(pg.evaluate("document.documentElement.dataset.mwBau") == "rueckfall", "die Seite wurde vor dem Bau gezeigt (Rückfall)")
            pg.evaluate("sessionStorage.removeItem('rueckfall')")
            print("4. selbst etwas angetippt", flush=True)
            laden(LINKS[0][0], 1, 6000)
            pg.wait_for_selector('#ms-list .mi[data-ms="wifi"]', state="attached")
            pg.wait_for_function("() => !document.documentElement.classList.contains('mw-bau')"); pg.wait_for_timeout(300)
            zu = pg.evaluate("() => !document.body.classList.contains('ms-sub')")
            ok(zu, "solange die Seite baut, ist noch kein Fenster offen")
            if zu:
                pg.evaluate("() => { const r = document.querySelector('#ms-list .mi[data-ms=\"wifi\"]'); for (let p = r.parentElement; p; p = p.parentElement) if (p.tagName === 'DETAILS') p.open = true; }")
                pg.tap('#ms-list .mi[data-ms="wifi"]')
                pg.wait_for_function(GEBAUT); pg.wait_for_timeout(2500)
                rahmen("das selbst geöffnete Fenster bleibt, «Akku» geht nicht mehr auf")
            print("5. Karte angetippt, bevor die Seite gebaut ist", flush=True)
            for url, v in FRUEH:
                pg.evaluate("sessionStorage.setItem('rueckfall', 50)"); laden(url, 1, 3000)
                q = '#ms-list .mi[data-ms="%s"]' % v
                pg.wait_for_selector(q, state="attached"); pg.wait_for_function("() => !document.documentElement.classList.contains('mw-bau')"); pg.wait_for_timeout(200)
                auf = "q => { for (let p = document.querySelector(q).parentElement; p; p = p.parentElement) if (p.tagName === 'DETAILS') p.open = true; }"
                pg.evaluate(auf, q); frueh = pg.evaluate("() => MWBAU.wartet('seite')"); pg.tap(q); a0 = pg.evaluate(INHALT)
                ok(frueh and a0[0] and a0[2] > 0, "%s «%s» zu früh angetippt: Fenster offen, sofort etwas zu sehen (%d Zeichen)" % (url, a0[1] or v, a0[2]))
                pg.wait_for_function(GEBAUT); pg.wait_for_timeout(2000); z = pg.evaluate(INHALT)
                ok(z[0] and z[3] > 0 and z[1] == a0[1], "%s «%s»: Seite gebaut, Fenster %s, %d Teile sichtbar" % (url, z[1], "mit Inhalt" if z[3] else "LEER", z[3]))
                pg.tap("#ms-page .fx-x, #ms-back >> visible=true"); pg.wait_for_timeout(900); zu = not pg.evaluate(INHALT)[0]
                pg.evaluate(auf, q); pg.tap(q); pg.wait_for_timeout(600); z = pg.evaluate(INHALT)
                ok(zu and z[0] and z[3] > 0, "%s «%s»: «×» schliesst, nochmals angetippt wieder mit Inhalt" % (url, z[1]))
            pg.evaluate("sessionStorage.removeItem('rueckfall')")
            ok(not err, "keine JS-Fehler %s" % err[:2])
            br.close()
    finally:
        proc.terminate()
        try:
            proc.wait(10)
        except Exception:
            proc.kill()
        shutil.rmtree(tmp, ignore_errors=True)
    print("\n%s" % ("ROT: %d Fehler\n  " % len(FEHLER) + "\n  ".join(FEHLER) if FEHLER else "GRÜN: alles in Ordnung"))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
