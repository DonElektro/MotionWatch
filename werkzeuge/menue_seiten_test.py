#!/usr/bin/env python3
"""Test «Menüs als Seiten» (Besitzer 30.12.2026, Freigabe moveeye-9, Teil A; Teil 639zzzzzzzzzzzzzzyb).

Startet MoveEye ohne Fenster mit der Demo (eigener Ordner, freier Port) und prüft mit Playwright, Handy 390 × 844, in allen drei Stilen:
  1. JEDE GRUPPE EINE SEITE (Einstellungen, Schutz): «‹ Zurück», grosser Titel, Reiter sichtbar, nichts seitlich; zuerst genau das Wichtige (SG_WICHTIG),
     «Mehr …» und «Ausgeschaltet» sind eigene Seiten – zusammen steht jede Zeile genau einmal da, keine fehlt
  2. THEMA: Seite an derselben Stelle unter den Reitern, Klappen darin («Grenzen & Richtung» …) öffnen als weitere Seite; «‹ Zurück», Esc und Zurück des
     Browsers gehen je eine Ebene zurück, am Schluss steht die Übersicht wie vorher und kein Rest der Klassen
  3. ⓘ: feste lange Texte und der lange Teil langer Namen sind ausgeblendet, ein Tipp zeigt sie; Warnungen und Zustände bleiben sichtbar
  4. DIREKTE LINKS: #s=…, ?setting=… (auch in einer Klappe), #g=…/mehr, neu laden; darunter liegt die richtige Gruppe
  5. SUCHE findet auch, was unter «Mehr …» liegt, und lange Namen; FAVORITEN ☆ gehen auf der Seite einer Gruppe
  6. VERLAUF (Statistik, Filter), MEHR (Seite im Rahmen unter den Reitern), quer 844 × 390 und iPad 1180 × 820; der Simulator-Reiter behält seine Fenster

  python3 werkzeuge/menue_seiten_test.py [--datei X.py]
"""
import argparse
import glob
import os
import re
import shutil
import sys
import tempfile
import urllib.parse

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import durchklicken as DK  # noqa: E402

FEHLER = []


def ok(c, was):
    print(("  ok    " if c else "  FEHLER ") + was, flush=True)
    if not c:
        FEHLER.append(was)


# the page as it stands: what is visible, where the header ends, what is left of the classes
SICHT = r"""() => { const v = e => !!e && e.getClientRects().length > 0 && e.checkVisibility() && getComputedStyle(e).visibility !== 'hidden', Q = s => [...document.querySelectorAll(s)];
  const H = document.querySelector('header').getBoundingClientRect(), n = document.querySelector('header nav.nav a.on').getBoundingClientRect(), w = document.querySelector('.fx-win'), k = document.querySelector('.sg-kopf');
  const kopf = w ? w.querySelector(':scope > .fx-bar, :scope > #ms-bar') : k, t = kopf && kopf.querySelector(':scope > b'), z = kopf && kopf.querySelector('.fx-x, .sg-z'), q = z && z.getBoundingClientRect();
  return {zeigt: MWSG.zeigt(), titel: t ? t.textContent.trim() : '', gross: t ? parseFloat(getComputedStyle(t).fontSize) : 0, zurueck: z ? z.textContent.trim() : '', zhit: !!q && z.contains(document.elementFromPoint(q.x + q.width / 2, q.y + q.height / 2)),
    leiste: n.height > 10 && n.top >= 0 && !!document.elementFromPoint(n.x + n.width / 2, n.y + n.height / 2).closest('header'), fenster: w ? [...w.classList].filter(c => /^fx-(seite|full|mid|side|bottom)$/.test(c)).join() : '',
    oben: w ? Math.round(w.getBoundingClientRect().top - H.bottom) : 0, breit: Math.max(document.documentElement.scrollWidth - innerWidth, w ? w.scrollWidth - w.clientWidth : 0),
    zeilen: Q('#ms-list .mi[data-ms]').filter(v).map(m => m.dataset.ms), mehr: v(document.querySelector('.sg-on .sg-mehr')), aus: v(document.querySelector('.sg-on .ms-aus')),
    gruppen: Q('#ms-list > section.lkc').filter(v).length, reste: Q('.sg-pfad, .sg-on, .sg-kopf, .sg-itx').length + (/\b(sg-auf|fx-sp|fx-open|ms-sub)\b/.test(document.body.className) ? 1 : 0), hash: location.hash}; }"""


def seite(x, titel, was):
    ok((not titel or x["titel"] == titel) and x["titel"] and x["gross"] >= 20 and x["zurueck"].startswith("‹ ") and x["zhit"] and x["leiste"] and x["breit"] <= 1 and x["fenster"] in ("", "fx-seite") and abs(x["oben"]) <= 1,
       "%s: Seite «%s» mit «‹ Zurück», Reiter sichtbar%s" % (was, x["titel"], "" if x["breit"] <= 1 and x["zhit"] and x["leiste"] and x["titel"] == titel else " " + str(x)[:600]))


def lauf(datei):
    tmp = tempfile.mkdtemp(prefix="mw_mseiten_")
    proc, base = DK.starten(datei, tmp, DK.freier_port())
    js = []
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])

            def neu(stil="apple", w=390, h=844):
                c = br.new_context(viewport={"width": w, "height": h}, is_mobile=w < 1100, has_touch=True, locale="de-CH", http_credentials={"username": "admin", "password": DK.PASSWORT})
                c.add_init_script("try{localStorage.setItem('mw-lang','de');localStorage.setItem('mw-stil','%s');localStorage.setItem('mw-tours-seen','[\"live\",\"protect\",\"history\",\"settings\",\"sim\",\"more\",\"cams\",\"tools\"]')}catch(e){}" % stil)
                p = c.new_page(); p.on("pageerror", lambda e: js.append(str(e)[:300])); return c, p

            def laden(p, u):
                p.goto("about:blank"); p.goto(base + u, wait_until="domcontentloaded")
                p.wait_for_function("() => !document.documentElement.classList.contains('mw-bau') && (!!window.MWSG || location.pathname === '/sim')", timeout=30000); p.wait_for_timeout(2500)
            S = lambda p: (p.wait_for_timeout(450), p.evaluate(SICHT))[1]

            for stil in ("classic", "apple", "kacheln"):
                print("Stil", stil); c, p = neu(stil)
                for u in ("/settings", "/protect"):
                    laden(p, u); W = p.evaluate("() => { const m = /const TX = .*?, W = (\\{.*?\\}), NU/.exec(document.getElementById('sg-js').textContent); return JSON.parse(m[1])[MS_PAGE]; }")
                    N = p.evaluate("() => MS_CONF[MS_PAGE].map(g => [g[0], g[1].map(i => i[0])])"); alle = set(p.evaluate("() => [...document.querySelectorAll('#ms-list .mi[data-ms]')].filter(m => !m.hidden).map(m => m.dataset.ms)"))
                    n = p.locator("#ms-list > section.lkc:visible").count(); x = S(p); gesehen = []; gut = True
                    ok(x["zeigt"] is None and x["gruppen"] == n >= 4 and not x["zeilen"], "%s: die Übersicht zeigt nur die %d Gruppen" % (u, n))
                    for i in range(n):
                        p.locator("#ms-list > section.lkc:visible").nth(i).locator("summary").click(); x = S(p); teile = list(x["zeilen"]); gr = next((g for g, ids in N if set(ids) & set(teile)), "")
                        gut = gut and x["gruppen"] == 1 and x["titel"] and x["zurueck"].startswith("‹ ") and x["leiste"] and x["zhit"] and x["breit"] <= 0 and x["gross"] >= 20
                        if x["mehr"]:
                            gut = gut and set(teile) <= set(W.get(gr, [])); t0 = x["titel"]
                            p.click(".sg-on .sg-mehr"); y = S(p); gut = gut and len(y["zeilen"]) >= 2 and not set(y["zeilen"]) & set(teile) and y["titel"].startswith("Mehr ") and "/mehr" in y["hash"]; teile += y["zeilen"]
                            p.click("#sg-back"); y = S(p); gut = gut and y["titel"] == t0 and y["zeigt"][1] == ""
                        if x["aus"]:
                            p.click(".sg-on .ms-aus"); y = S(p); gut = gut and y["zeilen"] and y["titel"] == "Ausgeschaltet" and not set(y["zeilen"]) & set(teile); teile += y["zeilen"]
                            p.go_back(); p.wait_for_timeout(250)
                        gesehen += teile; p.click("#sg-back"); x = S(p); gut = gut and x["zeigt"] is None and x["reste"] == 0 and not x["hash"]
                    ok(gut, "%s: jede Gruppe eine Seite, zuerst das Wichtige, «Mehr …» und «Ausgeschaltet» als eigene Seiten, zurück ohne Reste" % u)
                    ok(len(gesehen) == len(set(gesehen)) and set(gesehen) == alle, "%s: jede Zeile genau einmal (%d) %s" % (u, len(alle), sorted(alle ^ set(gesehen))))
                laden(p, "/settings"); p.locator("#ms-list > section.lkc:visible").first.locator("summary").click(); p.click(".sg-on .mi[data-ms='sec:Camera / Servos']"); x = S(p); seite(x, "Kopf", stil + " Thema")
                if stil == "apple":
                    ok(p.is_visible("#ms-bar .sg-i") and p.evaluate("() => { const t = [...document.querySelectorAll('#ms-page .sg-txt')]; return t.length > 0 && t.every(e => !e.getClientRects().length); }"), "lange Erklärungen hinter dem ⓘ")
                    p.click("#ms-bar .sg-i"); p.wait_for_timeout(200); ok(p.is_visible("#ms-page .sg-itx") and len(p.inner_text("#ms-page .sg-itx")) > 150, "ⓘ antippen zeigt sie"); p.click("#ms-bar .sg-i")
                k = p.locator("#ms-page details.ffold > summary:visible").first; name = re.sub(r"\s*\(\d+\)\s*$", "", k.inner_text().strip()); k.click(); x = S(p)
                seite(x, name, stil + " Klappe im Thema"); ok(p.evaluate("() => { const e = document.querySelector('.ms-body .sg-on'); return e.open && [...e.querySelectorAll('[data-key]')].some(x => x.getClientRects().length) && MWFX.levels() === 1; }"), "%s: ihr Inhalt ist da" % stil)
                p.go_back(); x = S(p); ok(x["titel"] == "Kopf" and x["fenster"] == "fx-seite", "%s: Zurück des Browsers geht eine Ebene zurück (%s)" % (stil, x["titel"]))
                p.locator("#ms-page details.ffold > summary:visible").first.click(); p.wait_for_timeout(300); p.keyboard.press("Escape"); x = S(p); ok(x["titel"] == "Kopf", "%s: Esc auch" % stil)
                p.click("#ms-back"); x = S(p); ok(x["titel"] == "Kamera & Kopf" and not x["fenster"], "%s: «‹ Zurück» zeigt die Gruppe (%s)" % (stil, x["titel"])); p.click("#sg-back"); x = S(p); ok(x["zeigt"] is None and x["reste"] == 0 and not x["hash"], "%s: dann die Übersicht, keine Reste (%s)" % (stil, x["reste"]))
                c.close()

            print("Links, ⓘ, Suche, Favoriten"); c, p = neu()
            for v, t, unter, sicht in (("sec:Walking recognition", "Geh-Erkennung", "Mehr Erkennung", "mehr"), ("sec:Detection profile", "Erkennungsprofil", "Erkennung", ""), ("sec:MQTT / Home Assistant", "MQTT / Home Assistant", "Ausgeschaltet", "aus")):
                laden(p, "/settings#s=" + urllib.parse.quote(v, safe="")); x = S(p); seite(x, t, "#s=" + v); p.click("#ms-back"); x = S(p)
                ok(x["titel"] == unter and x["zeigt"][1] == sicht and v in x["zeilen"], "darunter liegt die Seite, auf der die Zeile steht (%s, %s, %s)" % (x["titel"], x["zeigt"], x["zeilen"])); p.click("#sg-back"); x = S(p); p.wait_for_timeout(100)
                if sicht:
                    p.click("#sg-back"); x = S(p)
                ok(x["zeigt"] is None and "/settings" in p.url, "und dann die Übersicht")
            laden(p, "/settings?setting=pan_servo_range"); x = S(p); da = p.evaluate("() => { const e = document.querySelector('#ms-page [data-key=\"pan_servo_range\"]'); return !!e && e.checkVisibility(); }")
            ok(da and x["fenster"] == "fx-seite", "?setting=… in einer Klappe: die Einstellung ist zu sehen (%s)" % x["titel"])
            laden(p, "/settings#g=ms-tune/mehr"); x = S(p); seite(x, "Mehr Erkennung", "#g=…/mehr"); p.reload(wait_until="domcontentloaded"); p.wait_for_timeout(3500); x = S(p); ok(x["titel"] == "Mehr Erkennung", "neu laden bleibt auf der Seite")
            laden(p, "/settings#s=sec%3AStatus%20LED"); L = p.evaluate("""() => [...document.querySelectorAll('#ms-page .sg-lg')].map(e => [e.parentElement.firstChild.data, e.getClientRects().length, e.parentElement.textContent.length])""")
            ok(len(L) >= 2 and all(not a[1] and len(a[0]) <= 42 and a[2] > 44 for a in L), "lange Namen kurz, der ganze Text bleibt in der Seite (%s)" % [a[0] for a in L])
            p.locator("#ms-page .sg-lg").first.evaluate("e => (e.parentElement.querySelector('.sg-q') || e.closest('label,.sl,.row').querySelector('.g2-q')).click()"); p.wait_for_timeout(200); ok(p.locator("#ms-page .sg-lg").first.is_visible(), "ihr ⓘ zeigt den Rest")
            laden(p, "/settings"); p.click("#ms-find"); p.fill("#ms-qi", "fahrzeugfilter"); x = S(p); ok("sec:Vehicle filter" in x["zeilen"], "🔍 findet, was unter «Mehr …» liegt (%s)" % x["zeilen"][:4])
            p.fill("#ms-qi", "Zusatz-Bildschirm"); x = S(p); ok("sec:Extra display" in x["zeilen"], "🔍 findet auch den langen Namen von «SmallTV»")
            p.click("#ms-list .mi[data-ms='sec:Extra display']"); x = S(p); seite(x, "SmallTV", "aus der Suche"); p.click("#ms-back"); x = S(p); ok("sec:Extra display" in x["zeilen"], "zurück zu den Treffern")
            laden(p, "/settings"); p.locator("#ms-list > section.lkc:visible").first.locator("summary").click(); p.wait_for_timeout(400); s = p.locator(".sg-on .mi[data-ms='source'] .fv-star"); v = s.inner_text(); s.click(); p.wait_for_timeout(400)
            x = S(p); ok(s.inner_text() != v and not x["fenster"] and x["zeigt"], "☆ merkt eine Zeile, die Seite bleibt"); s.click(); p.wait_for_timeout(300)

            print("Verlauf, Mehr, Simulator"); laden(p, "/recordings")
            for i, t in (("statcard", "Statistik"), ("flt-d", "Filter")):
                p.click("#%s > summary" % i); x = S(p); seite(x, t, "Verlauf"); p.click("#sg-back"); x = S(p); ok(x["reste"] == 0 and p.is_visible("#statcard > summary") and p.is_visible("#flt-d > summary"), "zurück zu den Aufnahmen")
            laden(p, "/more"); p.click("main a.mi[href='/karte']"); p.wait_for_timeout(2500); x = S(p); seite(x, "Karte", "Mehr"); r = p.evaluate("() => { const f = document.querySelector('.fx-win iframe').getBoundingClientRect(); return [f.width >= innerWidth - 2, f.bottom >= innerHeight - 2]; }")
            ok(all(r), "die Seite füllt den Platz unter dem Titel"); p.click(".fx-x"); p.wait_for_timeout(700); ok(p.evaluate(SICHT)["reste"] == 0 and p.is_visible("main a.mi[href='/karte']"), "zurück auf Mehr")
            laden(p, "/sim"); p.locator("#ms-list .mi:visible").first.click(); p.wait_for_timeout(700); ok(p.evaluate("() => { const w = document.querySelector('.fx-win'); return !!w && w.classList.contains('fx-full') && w.querySelector('.fx-x').textContent === '✕'; }"), "der Reiter Simulator behält seine Fenster (✕)"); c.close()
            for w, h in ((844, 390), (1180, 820)):
                c, p = neu("apple", w, h); laden(p, "/settings"); p.locator("#ms-list > section.lkc:visible").nth(2).locator("summary").click(); x = S(p); seite(x, "Erkennung", "%d × %d Gruppe" % (w, h))
                p.click(".sg-on .mi[data-ms='sec:Detection profile']"); x = S(p); seite(x, "Erkennungsprofil", "%d × %d Thema" % (w, h)); hoch = p.evaluate("() => { const w = document.querySelector('.fx-win'), b = w.querySelector('.ms-body').getBoundingClientRect(); return innerHeight - b.top; }")
                ok(hoch > h * .5, "%d × %d: mehr als der halbe Bildschirm für den Inhalt (%d px)" % (w, h, hoch)); c.close()
            ok(not js, "keine JavaScript-Fehler %s" % js[:3]); br.close()
    finally:
        proc.terminate()
        try:
            proc.wait(10)
        except Exception:
            proc.kill()
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser(description="Menüs als Seiten")
    ap.add_argument("--datei", default="")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei) if a.datei else max(glob.glob(os.path.join(DK.REPO, "webcam_bewegung_*_*_*.py")), key=lambda p: [int(x) for x in re.findall(r"(\d+)_(\d+)_(\d+)\.py$", p)[0]])
    lauf(datei)
    print("Menüs-als-Seiten-Test " + ("OK" if not FEHLER else "FEHLGESCHLAGEN (%d)" % len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
