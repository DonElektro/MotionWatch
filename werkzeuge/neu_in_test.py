#!/usr/bin/env python3
"""Test «Neu in …» nach einem Update (Teil 137 + 584, MoveEye 4.97.1, Besitzer 15.12.2026 19:04, Codewort).

Entscheid des Besitzers: «Nach einem Update erscheint das Fenster «Neu in …» seit einiger Zeit nicht mehr, obwohl «Nach Update zeigen,
was neu ist» (news_popup) an ist … EINE robuste gemeinsame Funktion für die Änderungsliste (für news_entries und info_numbers), Test:
nach Versionswechsel (news_seen_web = ältere Version) liefert news_state show=True mit Einträgen; Zähler > 0. Fenster (news_seen_tk)
mitprüfen.»
Ursache (nachgestellt mit 4.97.0): Teil 639we führt WP_PACKEN_PY mit zd_exec in den Globals aus; dessen eigener Docstring ersetzt das
Modul-__doc__ (die Änderungsliste) – news_entries() und info_numbers() fanden 0 Einträge.

  python3 werkzeuge/neu_in_test.py [--datei X.py]

Im Prozess (gebaute Datei mit Zusatz-ZIP):
  1. changes_doc() hat alle Versionen aus quelle/000 (auch wenn __doc__ überschrieben ist); news_entries() und info_numbers() > 0
  2. Web: news_seen_web = ältere Version -> show True mit Einträgen (neueste zuerst, die aktuelle dabei); gleiche Version -> nichts;
     news_popup aus -> show False
  3. Fenster: news_seen_tk gleich
Ab 5.27.0 (Besitzer 23.12.2026 15:24, Codewort: «Test wird rot, wenn einer grossen Neuerung der Link fehlt»):
  4. ui_gemeinsam.json «neu_punkte» / «moveeye»: jede X.Y.0 ab 5.26.0 in der Änderungsliste hat grosse Neuerungen mit Link oder ausdrücklich
     «keine» mit Grund; jedes Ziel gibt es (Seite, Abschnitt, Einstellung), alle Texte in 5 Sprachen. Gegenprobe mit kaputten Einträgen.
     (Wo man wirklich landet, prüft neu_fenster_test.py im Browser.)
     Dazu (27.12.2026): kein deutscher Titel der letzten zwei Versionen steht in Titel, Text oder Änderungsliste der anderen – das Pi-Fenster
     zeigt die Änderungsliste, neu_fenster_test.py verwechselt sonst die Zeilen
  5. ✓ pro Zeile, letzte Zeile = erledigt, gemeinsam für Web und Fenster, unbekannte Kennung zählt nicht, einmalige Hinweise bleiben, bis
     gesehen, 5.27.1 bringt die Zeilen von 5.27.0 mit
Ab 25.12.2026 (Besitzer 01:49, Codewort: «Das Fenster erscheint nach einem Update auf jeder Hauptseite, auch wenn du nur in die offene App
zurückkehrst. Dazu kommt ein Test, der genau das prüft, damit es nicht ein drittes Mal passiert. «Gesehen» gilt weiter für alle Geräte
zusammen.»), im Browser in Handy-Grösse (390 × 844) mit einem echten MoveEye:
  6. Update aus den Einstellungen: die echte Wartefunktion der Seite (updWait) lädt neu, das Fenster erscheint dort, auch über einem offenen
     Untermenü; es erscheint auf JEDER Seite der Reiter und Unterreiter; ein gezielter Sprung (?setting=, ?open=), «Platz einrichten»,
     Unterseiten und Rahmen bleiben frei
  7. Rückkehr in die offene App: die Seite ist älter als das Gerät (Nummer in der Seite ersetzt, Gerät neu gestartet) – das Fenster kommt ohne
     Laden, nie während jemand tippt, auch wenn das Banner «Platz einrichten» offen ist; «Später» gilt, bis die App neu
     geöffnet wird (Besitzer 25.12.2026 09:26): nicht bei jedem Reiterwechsel, eine neuere Version kommt trotzdem; OK gilt für alle Geräte
  8. Schon getippt oder gescrollt (Besitzer 25.12.2026 17:52, Codewort: «Hast du auf der Seite schon getippt oder gescrollt, bleibt das Fenster zu.
     Es kommt dann auf der nächsten Hauptseite, die du öffnest. […] Verloren geht es nicht: Es kommt wieder, bis du «OK» tippst oder alles
     abgehakt ist.»): echter Finger (wischen, antippen, tippen), solange das Gerät noch nicht geantwortet hat -> zu; der nächste Reiter
     zeigt es; rollt die Seite von selbst (Anker, Position), kommt es trotzdem; Rückkehr in die App zählt neu, auch im offenen Untermenü
  --nur kern | handy: nur Teil 1–5 bzw. 6–8
"""
import argparse
import glob
import os
import re
import shutil
import socket
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
FEHLER = []


def ok(c, was):
    print(("  ✓ " if c else "  ✗ ") + was, flush=True)
    if not c:
        FEHLER.append(was)
    return c


SPRACHEN = ("de", "en", "fr", "it", "rm")
AB = (5, 26)                                                  # ab hier ist der Eintrag Pflicht


def seiten():
    """alle Web-Adressen aus quelle/ (@app.route)"""
    return set(re.findall(r"""@app\.route\(["'](/[^"']*)["']""", "\n".join(open(p, encoding="utf-8").read() for p in glob.glob(os.path.join(REPO, "quelle", "*.py")))))


def quelltext():
    return "\n".join(open(p, encoding="utf-8").read() for p in glob.glob(os.path.join(REPO, "quelle", "*.py")))


def punkte_fehler(tab, versionen, keys, abschnitte, routen, code=""):
    """was an «neu_punkte» nicht stimmt (leer = gut)"""
    out = []
    voll = lambda d: isinstance(d, dict) and all(str(d.get(L) or "").strip() for L in SPRACHEN) and "ß" not in "".join(d.values())
    for v in sorted(versionen):
        z = tuple(int(x) for x in v.split("."))
        if z[2] == 0 and z[:2] >= AB and v not in tab:
            out.append("%s: grosse Neuerungen fehlen («punkte» mit Link oder «keine» mit Grund)" % v)
    for v, e in tab.items():
        ps = e.get("punkte") or []
        if not re.match(r"^\d+\.\d+\.0$", v):
            out.append("%s: nur X.Y.0" % v)
        if not ps and len(str(e.get("keine") or "").strip()) < 5:
            out.append("%s: keine Neuerung und kein Grund" % v)
        if e.get("klein") and not voll(e["klein"]):
            out.append("%s: «klein» nicht in 5 Sprachen" % v)
        if len({p.get("id") for p in ps}) != len(ps):
            out.append("%s: Kennung doppelt" % v)
        for p in ps:
            o = "%s:%s" % (v, p.get("id"))
            if not re.match(r"^[a-z0-9]{1,20}$", str(p.get("id"))):
                out.append(o + ": Kennung nur a-z 0-9")
            out += [o + ": «%s» nicht in 5 Sprachen" % k for k in ("name", "text", "link") if not voll(p.get(k))]
            t = p.get("ziel") or {}
            s, a, k = (str(t.get(x) or "") for x in ("seite", "anker", "einstellung"))
            if not (s or a or k):
                out.append(o + ": der Link fehlt")
            if s and re.split(r"[?#]", s)[0] not in routen:
                out.append(o + ": Seite %s gibt es nicht" % s)
            for q in re.findall(r"[?&]([a-z0-9_]+)=", s) if v in versionen and code else []:      # /karte?touren=1: liest die Seite das wirklich? (erst ab der gebauten Version)
                if not re.search(r"""get\(["']%s["']\)|\[\?&\]%s=""" % (q, q), code):
                    out.append(o + ": %s – «%s» liest keine Seite" % (s, q))
            if k and k not in keys:
                out.append(o + ": Einstellung %s gibt es nicht" % k)
            if a.startswith("sec:") and a[4:] not in abschnitte:
                out.append(o + ": Abschnitt %s gibt es nicht" % a)
    return out


def aenderungen(doc):
    """{Version: Text} aus der Änderungsliste (Zeilen «  * X.Y.Z: …»)"""
    return {m[1]: " ".join(m[2].split()) for m in re.finditer(r"^  \* (\d+\.\d+\.\d+): (.*(?:\n    .*\S.*)*)", doc, re.M)}


def titel_doppelt(tab, liste):
    """deutsche Titel der letzten zwei Versionen, die in Titel, Text oder Änderungsliste der anderen stehen (leer = gut)"""
    klar = lambda t: " ".join(str(t or "").split()).casefold()
    zwei = sorted((v for v in tab if tab[v].get("punkte")), key=lambda v: [int(x) for x in v.split(".")])[-2:]
    out = []
    for v, w in (zwei, zwei[::-1]) if len(zwei) == 2 else ():
        wo = [("Änderungsliste", liste.get(w, ""))] + [(k, p[f]["de"]) for p in tab[w]["punkte"] for k, f in (("Titel", "name"), ("Text", "text"))]
        out += ["%s «%s» steht in %s von %s" % (v, p["name"]["de"], k, w) for p in tab[v]["punkte"] for k, t in wo if klar(p["name"]["de"]) in klar(t)]
    return out


def neueste():
    return max(glob.glob(os.path.join(REPO, "webcam_bewegung_*_*_*.py")),
               key=lambda p: [int(x) for x in re.findall(r"(\d+)_(\d+)_(\d+)\.py$", p)[0]])


DA = "() => { const b = document.querySelector('.nws-card>button'); if (!b) return false; b.scrollIntoView({block: 'center'}); const r = b.getBoundingClientRect(), e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return r.height >= 44 && e === b; }"


def handy(datei):
    """6) und 7): ein echtes MoveEye, Handy 390 × 844 mit Touch"""
    sys.path.insert(0, HIER)
    from rechte_schutz_test import Geraet, PASSWORT           # (hier: rechte_schutz_test zieht nichts von diesem Test)
    from playwright.sync_api import sync_playwright
    cur = ".".join(re.findall(r"(\d+)_(\d+)_(\d+)\.py$", datei)[0])
    with socket.socket() as sk:
        sk.bind(("127.0.0.1", 0)); port = sk.getsockname()[1]
    G = Geraet(datei, port)

    def merker(v):                                            # zuletzt gesehen; einmalige Hinweise erledigt; «Experte» («Einfach» schaltet für «Updates» um und lädt neu)
        G.einst_aendern(lambda c: c.update(news_seen_web=v, news_seen_tk=v, news_ticks=[], ui_simple=False, heat_fus_seen=["web"], rec8_seen=["web"], tld_seen=["web"]))
    try:
        merker("5.26.0"); G.start()
        zeigt = lambda: G.req("/api/news?lang=de")[1]["show"]
        ok(zeigt(), "Gerät: Stand 5.26.0 gesehen, %s läuft" % cur)
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])

            def profil(alt=False):
                """alt: die Seite trägt eine ältere Nummer (sie war schon vor dem Update offen)"""
                ctx = br.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=2, locale="de-CH",
                                     http_credentials={"username": "admin", "password": PASSWORT})
                ctx.add_init_script("try{localStorage.setItem('mw-lang','de');localStorage.setItem('mw-tours-seen','[\"live\",\"settings\",\"protect\",\"history\",\"more\"]')}catch(e){}")
                pg = ctx.new_page(); pg.js = []
                pg.on("pageerror", lambda e: pg.js.append(pg.url + " " + str(e)[:200]))
                if alt:
                    def um(route):
                        if route.request.resource_type != "document":
                            return route.fallback()
                        a = route.fetch(); t = a.text(); n = t.replace('const PAGEVER = "%s"' % cur, 'const PAGEVER = "0.0.1"')
                        pg.ersetzt = n != t
                        route.fulfill(response=a, body=n)
                    pg.route("**/*", um)
                return pg

            def hin(pg, url):                                 # (das Live-Bild lädt ohne Ende: nicht auf «load» warten; belasteter Rechner)
                pg.goto(url, wait_until="domcontentloaded", timeout=90000)

            def da(pg, s=30):
                try:
                    pg.wait_for_selector(".nws", timeout=s * 1000); pg.wait_for_timeout(400)
                    return bool(pg.evaluate(DA))              # und OK ist frei (nichts liegt darüber)
                except Exception:
                    return False

            def zurueck(pg):
                pg.evaluate("() => { const g = document.querySelector('#gd-card button.ok'); if (g) g.click(); document.dispatchEvent(new Event('visibilitychange')); }")

            print("6) Update aus den Einstellungen (Handy)", flush=True)
            pg = profil()
            for wo in ("/settings", "/settings#s=sec%3AUpdates"):
                pg.goto("about:blank"); hin(pg, G.base + wo); pg.wait_for_function("typeof updWait === 'function' && LANG"); pg.wait_for_timeout(1500)
                pg.evaluate("v => { document.querySelectorAll('.nws').forEach(e => e.remove()); window.__vorher = 1; updWait(v); }", cur)
                try:
                    pg.wait_for_function("() => !window.__vorher", timeout=60000)
                    neu = True
                except Exception:
                    neu = False
                ok(neu and da(pg) and pg.evaluate("location.pathname") == "/settings", "Update aus %s: die Seite lädt dort neu, das Fenster ist da und frei" % wo)
            pg.context.close(); pg = profil()
            hin(pg, G.base + "/settings")
            reiter = pg.evaluate("() => [...document.querySelectorAll('header nav.nav a[href]')].map(a => new URL(a.href).pathname)")
            alle = list(reiter)
            for r in reiter:
                if r != "/":
                    hin(pg, G.base + r)
                    alle += [x for x in pg.evaluate("() => [...document.querySelectorAll('header nav.subnav a[href]')].map(a => new URL(a.href).pathname)") if x not in alle]
            ohne = {"/place", "/party"}                       # «Platz einrichten» = Einrichtung; die Spielecke hat keine Reiter
            soll = {"/", "/protect", "/settings", "/sim", "/more", "/recordings", "/timeline", "/diary", "/messages", "/log", "/zones", "/cams", "/tools"}
            ok(soll <= set(alle), "alle Hauptseiten stehen in den Reitern (%d) %s" % (len(alle), sorted(soll - set(alle)) or ""))
            for r in alle:
                if r not in ohne:
                    hin(pg, G.base + r)
                    ok(da(pg), "nach dem Update auf %s: das Fenster erscheint" % r)
            for r in ("/settings?setting=news_popup", "/settings?open=sec%3AUpdates", "/place", "/radio"):
                hin(pg, G.base + r); pg.wait_for_timeout(5000)
                ok(pg.locator(".nws").count() == 0, "%s bleibt frei (Sprung, Einrichtung, Unterseite)" % r)
            hin(pg, G.base + "/place")
            pg.evaluate("() => { const f = document.createElement('iframe'); f.src = '/settings'; f.style.cssText = 'width:380px;height:700px'; document.querySelector('main').prepend(f); }"); pg.wait_for_timeout(7000)
            ok(all(f.locator(".nws").count() == 0 for f in pg.frames) and len(pg.frames) > 1, "im Rahmen erscheint es nicht")

            print("8) schon getippt oder gescrollt (Handy, echter Finger)", flush=True)
            pg.context.close(); pg = profil(); cdp = pg.context.new_cdp_session(pg)
            LANGSAM = """(() => { const f = window.fetch; window.fetch = function (u, o) { const p = String(u && u.url || u); if (!p.includes('/api/news?') || window !== top) return f.apply(this, arguments);
                window.__gefragt = (window.__gefragt || 0) + 1; return new Promise(r => setTimeout(r, 3000)).then(() => f.call(window, u, o)); }; })();"""
            pg.add_init_script(LANGSAM)                       # a busy device: the answer comes after 3 s - time for the finger

            def bereit(url):                                  # the page is there, the question about the news is on its way
                hin(pg, G.base + url); pg.wait_for_function("window.__gefragt >= 1", timeout=30000)

            def wischen():
                cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": 195, "y": 600}]})
                for y in range(570, 290, -30):
                    cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": 195, "y": y}]}); pg.wait_for_timeout(16)
                cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})

            def zu(s=6500):
                pg.wait_for_timeout(s)
                return pg.locator(".nws").count() == 0

            def reiter_auf(r):                                # really tap the tab at the top, like the owner
                pg.evaluate("scrollTo(0, 0)"); pg.wait_for_timeout(300)
                pg.locator('header nav.nav a[href="%s"]' % r).first.tap(); pg.wait_for_url(lambda u: re.split(r"[?#]", u)[0] == G.base + r, wait_until="domcontentloaded", timeout=60000)
            bereit("/more"); y0 = pg.evaluate("scrollY"); wischen(); pg.wait_for_timeout(500)
            ok(pg.evaluate("scrollY") > y0 + 50, "der Finger rollt die Seite wirklich (%d → %d)" % (y0, pg.evaluate("scrollY")))
            ok(zu() and zeigt(), "/more gescrollt: das Fenster bleibt zu, nichts gilt als gesehen")
            reiter_auf("/settings"); ok(da(pg), "nächste Hauptseite (Reiter «Einstellungen» angetippt): das Fenster kommt")
            bereit("/settings"); pg.touchscreen.tap(195, 830); ok(zu() and zeigt(), "/settings nur angetippt: bleibt zu")
            reiter_auf("/more"); ok(da(pg), "nächste Hauptseite («Mehr»): das Fenster kommt")
            bereit("/log"); pg.locator("#q").tap(); pg.keyboard.type("ton"); pg.evaluate("document.activeElement.blur()")
            ok(zu(7500) and zeigt() and pg.input_value("#q") == "ton", "/log im Suchfeld getippt: bleibt zu, auch wenn das Feld schon verlassen ist")
            reiter_auf("/more"); ok(da(pg), "nächste Hauptseite: das Fenster kommt")
            bereit("/more"); pg.evaluate("scrollTo(0, 400)"); pg.wait_for_timeout(200)
            ok(pg.evaluate("scrollY") > 100 and da(pg), "die Seite rollt von selbst (Anker, Position): das Fenster kommt trotzdem")
            bereit("/more"); wischen(); ok(zu(), "/more gescrollt: bleibt zu"); pg.evaluate("window.__offen = 1"); zurueck(pg)
            ok(da(pg) and pg.evaluate("window.__offen === 1"), "danach zurück in die offene App: neu gezählt, das Fenster kommt ohne Laden")
            bereit("/more"); wischen(); ok(zu(), "/more gescrollt: bleibt zu"); zurueck(pg); pg.wait_for_timeout(500); wischen()
            ok(zu(), "zurück in der App gleich wieder gescrollt: bleibt zu")
            bereit("/more"); pg.evaluate("scrollTo(0, 0)"); pg.locator("main a.mi[href]").first.tap()
            rahmen = None
            for _ in range(40):
                rahmen = next((f for f in pg.frames if f != pg.main_frame and f.url.startswith(G.base)), None)
                if rahmen:
                    break
                pg.wait_for_timeout(250)
            if ok(rahmen is not None, "ein Untermenü ist offen (Rahmen)"):
                pg.wait_for_timeout(3500); zurueck(pg); pg.wait_for_timeout(400); pg.touchscreen.tap(195, 500)
                ok(zu(), "zurück in der App, im offenen Untermenü getippt: bleibt zu")
            ok(pg.evaluate("sessionStorage.getItem('nws-later')") is None and zeigt(), "nichts gemerkt: weder «Später» noch gesehen")

            print("7) Rückkehr in die offene App (Handy)", flush=True)
            G.stop(); merker(cur); G.start()
            live, ein, banner = profil(True), profil(True), profil(True)
            for x in (live, ein, banner):                     # nach der Rückkehr-Probe erst: 510 fragt sonst alle 20 s von selbst
                x.add_init_script("window.__si = window.setInterval; window.setInterval = (f, ms, ...a) => ms === 20000 && String(f).includes('PAGEVER') ? 0 : window.__si(f, ms, ...a)")
            banner.route("**/api/place*", lambda r: r.fulfill(status=200, content_type="application/json", body='{"ok": true, "offer": "new"}') if r.request.method == "GET" else r.fallback())
            hin(live, G.base + "/"); hin(ein, G.base + "/settings"); hin(banner, G.base + "/")
            bb = True
            try:
                banner.wait_for_selector("#pl-offer", timeout=30000)
            except Exception:
                bb = False
            ein.wait_for_timeout(3000)
            ok(all(x.ersetzt and x.locator(".nws").count() == 0 for x in (live, ein, banner)) and not zeigt(), "vorher: alles gesehen, kein Fenster (Seiten offen)")
            ok(bb, "das Banner «Platz einrichten» ist offen")
            live.touchscreen.tap(195, 700); live.wait_for_timeout(200)     # vor der Rückkehr benutzt: zählt danach nicht mehr
            G.stop(); merker("5.26.0"); G.start()
            for x in (live, ein, banner):
                x.evaluate("window.__offen = 1")
            zurueck(live); ok(da(live) and live.evaluate("window.__offen === 1"), "Live offen, zurück in die App: das Fenster kommt, ohne neu zu laden")
            ein.evaluate("() => { const i = document.createElement('input'); i.id = 'tippt'; document.querySelector('main').prepend(i); i.focus(); i.value = 'halb'; }")
            zurueck(ein); ein.wait_for_timeout(7000)
            ok(ein.locator(".nws").count() == 0 and ein.evaluate("window.__offen === 1 && document.querySelector('#tippt').value === 'halb'"), "Einstellungen offen, ein Feld ist noch aktiv: kein Fenster, nichts neu geladen")
            ein.evaluate("document.querySelector('#tippt').blur()")
            ok(da(ein) and ein.evaluate("window.__offen === 1"), "Feld verlassen, ohne die Seite zu berühren: das Fenster kommt")
            zurueck(banner)
            ok(da(banner) and not banner.locator("#pl-offer").is_visible(), "Banner offen: das Fenster kommt, das Banner tritt zurück (nie zwei)")
            banner.locator(".nws button", has_text="Später").tap(); banner.wait_for_timeout(2500)
            ok(zeigt() and banner.locator("#pl-offer").is_visible() and banner.locator(".nws").count() == 0, "«Später»: auf dem Gerät nichts gemerkt, das Banner ist wieder da")

            def ruhig(pg, r):
                hin(pg, G.base + r); pg.wait_for_timeout(5000)
                return pg.locator(".nws").count() == 0
            ok(all([ruhig(banner, r) for r in ("/settings", "/log", "/")]), "nach «Später» die Reiter wechseln: das Fenster kommt nicht wieder")
            neu = banner.context.new_page(); neu.js = []          # gleiches Handy, die App neu geöffnet (neue Sitzung)
            hin(neu, G.base + "/protect")
            ok(da(neu), "App neu geöffnet: das Fenster kommt wieder")
            neu.touchscreen.tap(195, 8); neu.wait_for_timeout(500)
            ok(neu.locator(".nws").count() == 0 and ruhig(neu, "/settings") and zeigt(), "daneben getippt: gilt gleich wie «Später»")
            neu.evaluate("sessionStorage.setItem('nws-later', '5.26.0')")     # «Später» galt einer älteren Version
            hin(neu, G.base + "/settings")
            ok(da(neu), "inzwischen eine neue Version: das Fenster kommt trotzdem")
            neu.close(); neu = banner.context.new_page(); n = [0]

            def einmal(route):
                n[0] += 1
                route.abort() if n[0] == 1 else route.fallback()
            neu.route("**/api/news*", einmal); hin(neu, G.base + "/settings")
            ok(da(neu) and n[0] == 2, "/api/news scheitert einmal: der zweite Versuch zeigt das Fenster (%d Abrufe)" % n[0])
            live.locator(".nws button", has_text="OK, alles gesehen").tap(); live.wait_for_timeout(1000)
            banner.evaluate("sessionStorage.clear()"); hin(banner, G.base + "/settings"); banner.wait_for_timeout(5000)
            ok(not zeigt() and banner.locator(".nws").count() == 0, "OK auf einem Gerät: auf dem anderen auch erledigt")
            js = [e for x in (pg, live, ein, banner) for e in x.js]
            ok(not js, "keine JavaScript-Fehler %s" % js[:3])
            br.close()
    finally:
        G.stop()
        ok("Traceback (most recent call last)" not in G.log(), "kein Traceback im Protokoll")
        shutil.rmtree(G.tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--nur", default="", choices=("", "kern", "handy"))
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or neueste())
    print("«Neu in …» · " + os.path.basename(datei), flush=True)
    if a.nur != "kern":
        handy(datei)
    if a.nur != "handy":
        kern(datei)
    print("\n%s" % ("OK" if not FEHLER else "FEHLER: %d\n  - %s" % (len(FEHLER), "\n  - ".join(FEHLER))))
    return 1 if FEHLER else 0


def kern(datei):
    """1) bis 5) im Prozess"""
    os.environ["MOTIONWATCH_HOME"] = tempfile.mkdtemp(prefix="mw_neuin_")
    ns = {"__name__": "mw_neuin_test", "__file__": datei}
    exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
    CFG, cur = ns["CFG"], ns["APP_VERSION"]
    soll = set(re.findall(r"^  \* (\d+\.\d+\.\d+): ", open(os.path.join(REPO, "quelle", "000_kopf_aenderungen.py"), encoding="utf-8").read(), re.M))
    have = set(re.findall(r"^  \* (\d+\.\d+\.\d+): ", ns["changes_doc"](), re.M))
    ok(have == soll and len(have) > 500, "changes_doc(): %d Versionen (quelle/000: %d)" % (len(have), len(soll)))
    print("    (Modul-__doc__ beginnt mit: %r)" % (ns.get("__doc__") or "")[:40], flush=True)
    ns["__doc__"] = "ein anderer Docstring"                    # what 639we's zd_exec does
    ok(len(ns["news_entries"]()) == len(soll), "news_entries() auch mit überschriebenem __doc__ (%d)" % len(ns["news_entries"]()))
    ok(ns["info_numbers"]()["versions"] == len(soll), "info_numbers(): %d Versionen (> 0)" % ns["info_numbers"]()["versions"])
    ok(cur in ns["news_entries"](), "die laufende Version %s steht in der Liste" % cur)
    CFG["news_popup"] = True; CFG["news_links"] = "on"
    st, seen, tick, P = ns["news_state"], ns["news_seen"], ns["news_tick"], ns["UI_GEMEINSAM"]["neu_punkte"]

    def auf(v, **k):
        CFG.update(news_seen_web=v, news_seen_tk=v, news_ticks=[]); CFG.update(k)
    for who in ("web", "tk"):
        auf("4.90.0")
        s = st(who)
        vs = [x["v"] for x in s["groups"]]
        ok(s["show"] and vs and vs[0] == cur and all(x["small"] and all(x["small"]) for x in s["groups"]),
           "[%s] nach Versionswechsel 4.90.0 → %s: show, %d Versionen (%s …)" % (who, cur, len(vs), ", ".join(vs[:3])))
        auf(cur)
        ok(not st(who)["show"], "[%s] schon gesehen: nichts" % who)
    auf("4.90.0", news_popup=False)
    ok(not st("web")["show"], "«Nach Update zeigen, was neu ist» aus: nichts")
    CFG["news_popup"] = True

    print("4) neu_punkte", flush=True)
    keys = {k for lst in (ns["TOGGLES"], ns["SLIDERS"], ns["TEXTS"]) for _s, k, *_r in lst}
    secs, routen, tab = set(ns["SECTIONS"]), seiten(), P["moveeye"]
    code = quelltext()
    f = punkte_fehler(tab, soll, keys, secs, routen, code)
    ok(not f, "jede X.Y.0 ab %d.%d.0 hat ihre grossen Neuerungen, jeder Link ein Ziel (%d Versionen) %s" % (AB + (len(tab), f or "")))
    gut = tab["5.26.0"]["punkte"][0]
    liste = aenderungen(open(os.path.join(REPO, "quelle", "000_kopf_aenderungen.py"), encoding="utf-8").read())
    d = titel_doppelt(tab, liste)
    ok(not d and max(tab, key=lambda v: [int(x) for x in v.split(".")]) in liste, "kein Titel der letzten zwei Versionen steht bei der anderen %s" % (d or ""))
    pr = {"5.26.0": {"punkte": [gut]}, "5.27.0": {"punkte": [dict(gut, name=dict(gut["name"], de="Etwas ganz anderes"), text=dict(gut["text"], de="Nichts davon"))]}}
    ok(not titel_doppelt(pr, {}) and titel_doppelt(pr, {"5.27.0": "Neu: " + gut["name"]["de"] + "."}), "Gegenprobe: Titel in der Änderungsliste der anderen Version → rot")
    for was, kaputt in (("Eintrag fehlt", {}), ("Link fehlt", {"5.26.0": {"punkte": [dict(gut, ziel={})]}}), ("Seite gibt es nicht", {"5.26.0": {"punkte": [dict(gut, ziel={"seite": "/gibtesnicht"})]}}),
                        ("Einstellung gibt es nicht", {"5.26.0": {"punkte": [dict(gut, ziel={"einstellung": "gibtesnicht"})]}}), ("Zusatz der Adresse gibt es nicht", {"5.26.0": {"punkte": [dict(gut, ziel={"seite": "/karte?gibtesnicht=1"})]}}), ("ohne Grund", {"5.26.0": {"keine": ""}}),
                        ("Romanisch fehlt", {"5.26.0": {"punkte": [dict(gut, name=dict(gut["name"], rm=""))]}})):
        ok(punkte_fehler(kaputt, {"5.26.0"}, keys, secs, routen, code), "Gegenprobe: %s → rot" % was)
    ok(not punkte_fehler({"5.26.0": {"keine": "nur Korrekturen"}}, {"5.26.0"}, keys, secs, routen), "Gegenprobe: «keine» mit Grund ist erlaubt")

    print("5) ✓ pro Zeile, gemeinsam", flush=True)
    ent = ns["news_entries"]()
    ns["news_entries"] = lambda: dict(ent, **{"9.1.0": "gross", "9.1.1": "Korrektur", "9.0.0": "davor"})
    alt, ns["APP_VERSION"] = ns["APP_VERSION"], "9.1.1"
    tab["9.1.0"] = {"punkte": [dict(gut, id="a"), dict(gut, id="b")], "klein": gut["text"]}; tab["9.0.0"] = {"punkte": [dict(gut, id="c")]}
    try:
        auf("8.0.0", news_seen_tk="")
        g = st("web", "de")["groups"]
        ok([x["v"] for x in g] == ["9.1.1", "9.0.0"] and [r["id"] for r in g[0]["rows"]] == ["9.1.0:a", "9.1.0:b"] and "Korrektur" in g[0]["small"],
           "9.1.1 bringt die Zeilen von 9.1.0 mit, 9.0.0 darunter")
        ok(not tick("9.9.9:x") and not tick("") and not CFG["news_ticks"], "unbekannte Kennung zählt nicht")
        ok(tick("9.1.0:a") and [r["ok"] for r in st("tk")["groups"][0]["rows"]] == [True, False] and st("tk")["show"], "im Browser ✓ = im Pi-Fenster auch ✓, Fenster kommt wieder")
        ok(all(r["href"] == "" for x in st("web", "de", False)["groups"] for r in x["rows"]), "wer nicht abhaken darf, bekommt keine Links")
        tick("9.1.0:b")
        ok(st("web")["show"], "ältere Version noch offen: Fenster kommt wieder")
        tick("9.0.0:c")
        ok(not st("web")["show"] and not st("tk")["show"] and CFG["news_ticks"] == [], "alle ✓: erledigt, überall")
        auf("8.0.0"); seen("tk")
        ok(not st("web")["show"] and CFG["news_seen_web"] == "9.1.1", "OK im Pi-Fenster gilt auch im Browser")
        auf("9.1.1", heat_fus_note="pending", heat_fus_seen=[])
        r = st("web", "de")["groups"][0]["rows"]
        ok(st("web")["show"] and r[0]["id"] == "note:heat" and r[0]["t"] and r[0]["href"], "einmaliger Hinweis allein: Fenster kommt")
        tick("note:heat")
        ok(not st("web")["show"] and not st("tk")["show"] and CFG["heat_fus_seen"], "Hinweis angetippt: erledigt")
        auf("5.10.0", news_seen_web="", news_seen_tk="9.1.1")
        ok(not st("web")["show"] and not st("web")["fresh"], "bisher nur das Pi-Fenster benutzt: im Browser nichts Altes")
    finally:
        ns["APP_VERSION"] = alt


if __name__ == "__main__":
    sys.exit(main())
