#!/usr/bin/env python3
"""Test «Stil Klassisch / Apple» (Teil 639zzzzzzzzzzzzzv, Besitzer 21.12.2026).

Startet MoveEye ohne Fenster mit der Demo (wie werkzeuge/durchklicken.py) und prüft mit Playwright (dunkel):
  1. ohne Browser: der Stil kommt nur auf die Hauptseiten mit Reitern (Seiten mit eigenem Stil – Karte, Gästeseite – bleiben
     klassisch), das Skript für die Klasse steht im <head> (kein Aufblitzen)
  2. ab Werk «Klassisch»: keine Klasse mw-apple, kein Seitentitel; der Schalter unter Einstellungen › Darstellung & Sprache › Stil
     (Zeile «Stil» in der Liste, zwei Knöpfe, «Klassisch» gewählt, ✕ sichtbar)
  3. «Apple» antippen: die Seite wechselt sofort, der Wert geht an den Pi (web_ui «mw-stil») und gilt damit für ein anderes Gerät
  4. beide Stile × Handy 390 px und iPad 820 px × Seiten /, /more, /settings, /protect, /recordings: kein seitliches Scrollen, keine
     JavaScript-Fehler; Apple: grosser Seitentitel (nicht auf Live), Emojis auf grauem Quadrat 30 × 30 / Rundung 7 px, Aus / Wachsam /
     Voll als Segment; ein Untermenü hat sein ✕
  5. fünf Sprachen: Titel, Knöpfe und Erklärung der Karte «Stil»
  6. zurück auf «Klassisch»: die Klasse ist wieder weg

  python3 werkzeuge/stil_apple_test.py [--datei X.py]
"""
import argparse
import glob
import json
import os
import re
import sys
import tempfile
import time
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import durchklicken as dk                                          # noqa: E402  (starten, freier_port, PASSWORT)

FEHLER = []
SEITEN = ["/", "/more", "/settings", "/protect", "/recordings"]
GERAETE = {"handy": (390, 844, True), "ipad": (820, 1180, False)}
TEXTE = {"de": ("Stil", "Klassisch", "Apple"), "en": ("Style", "Classic", "Apple"), "fr": ("Style", "Classique", "Apple"),
         "it": ("Stile", "Classico", "Apple"), "rm": ("Stil", "Classic", "Apple")}
TOURS = '["live","protect","history","settings","sim","more","cams","tools","play"]'


def pruef(ok, text):
    print(("  ok    " if ok else "  FEHLER ") + text, flush=True)
    if not ok:
        FEHLER.append(text)


def holen(base, pfad):
    pw = urllib.request.HTTPPasswordMgrWithDefaultRealm()
    pw.add_password(None, base, "admin", dk.PASSWORT)
    op = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPBasicAuthHandler(pw))
    return op.open(base + pfad, timeout=30).read().decode("utf-8", "replace")


ZUSTAND = """() => { const D = document.documentElement, W = innerWidth, lt = document.querySelector('.ap-lt');
  const ic = [...document.querySelectorAll('.mgl > .mi > i')].find(i => i.getClientRects().length && i.textContent.trim());
  const cs = ic ? getComputedStyle(ic) : null, seg = document.querySelector('#sk-top .prt-seg');
  return {apple: D.classList.contains('mw-apple'), breit: D.scrollWidth - W,
          titel: lt && lt.getClientRects().length ? lt.textContent : '',
          ic: cs ? [Math.round(ic.getBoundingClientRect().width), Math.round(ic.getBoundingClientRect().height), cs.borderTopLeftRadius, cs.backgroundColor] : null,
          seg: seg && seg.getClientRects().length ? getComputedStyle(seg).backgroundColor : ''}; }"""
KARTE = """() => { const c = document.getElementById('st-card'); if (!c || !c.checkVisibility({visibilityProperty: true})) return null;
  const x = [...document.querySelectorAll('.fx-win .fx-x, #ms-bar .fx-x')].filter(e => e.getClientRects().length && getComputedStyle(e).visibility !== 'hidden');
  return {h: c.querySelector('h3').textContent, b: [...c.querySelectorAll('.fx-pick button')].map(b => [b.textContent, b.getAttribute('aria-checked')]),
          p: c.querySelector('p').textContent, x: x.length}; }"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or os.environ.get("MW") or max(glob.glob(os.path.join(REPO, "webcam_bewegung_*_*_*.py")),
                            key=lambda p: [int(x) for x in re.findall(r"(\d+)_(\d+)_(\d+)\.py$", p)[0]]))
    print("Stil Klassisch / Apple: %s" % os.path.basename(datei), flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_stil_")
    proc, base = dk.starten(datei, tmp, dk.freier_port())
    try:
        print("1. ohne Browser")
        s = holen(base, "/settings")
        pruef(s.count('id="st-css"') == 1 and "window.MWST" in s, "Einstellungen: Stil-CSS und -Skript einmal")
        pruef(s.find("getItem('mw-stil')") < s.find("</head>"), "die Klasse wird im <head> gesetzt (kein Aufblitzen)")
        for u in ("/more", "/protect", "/recordings"):
            pruef('id="st-css"' in holen(base, u), "Hauptseite %s folgt dem Stil" % u)
        for u in ("/info/", "/karte"):
            try:
                h = holen(base, u)
            except Exception:
                h = ""
            pruef('id="st-css"' not in h, "Seite mit eigenem Stil %s bleibt klassisch" % u)

        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])

            def kontext(g, lang="de"):
                w, h, mob = GERAETE[g]
                ctx = br.new_context(viewport={"width": w, "height": h}, is_mobile=mob, has_touch=True, locale="de-CH", color_scheme="dark",
                                     http_credentials={"username": "admin", "password": dk.PASSWORT})
                ctx.add_init_script("try{if(!sessionStorage.getItem('st-t')){sessionStorage.setItem('st-t','1');localStorage.setItem('mw-lang','%s');"
                                    "localStorage.setItem('mw-sheet','full');localStorage.setItem('mw-tours-seen','%s');}}catch(e){}" % (lang, TOURS))
                pg = ctx.new_page(); pg.set_default_timeout(15000)
                fe = []
                pg.on("pageerror", lambda e: fe.append(str(e)[:200]))
                pg.on("dialog", lambda d: d.dismiss())
                return ctx, pg, fe

            def laden(pg, pfad, warten=2.5):
                if "#" in pfad:                                    # (only the address after «#» changes: no new page - load it anew)
                    pg.goto("about:blank")
                pg.goto(base + pfad, wait_until="domcontentloaded"); pg.wait_for_timeout(int(warten * 1000))

            print("2. ab Werk Klassisch, der Schalter")
            ctx, pg, fe = kontext("handy")
            laden(pg, "/settings")
            z = pg.evaluate(ZUSTAND)
            pruef(not z["apple"] and not z["titel"], "ab Werk: keine Klasse mw-apple, kein Seitentitel")
            pruef(pg.evaluate("() => [...document.querySelectorAll('#ms-list .mi')].some(r => r.dataset.ms === '#st-card')"),
                  "Zeile «Stil» unter Darstellung & Sprache")
            laden(pg, "/settings#s=%23st-card", 3.5)
            k = pg.evaluate(KARTE)
            pruef(bool(k) and k["h"] == "Stil" and [b[0] for b in k["b"]] == ["Klassisch", "Apple"] and k["b"][0][1] == "true",
                  "Karte «Stil»: Klassisch / Apple, Klassisch gewählt %s" % (k and k["b"],))
            pruef(bool(k) and k["x"] == 1, "das Untermenü «Stil» hat genau ein sichtbares ✕")

            print("3. Apple wählen")
            pg.click("#st-card .fx-pick button[data-v=apple]")
            pg.wait_for_timeout(1500)
            pruef(pg.evaluate("() => document.documentElement.classList.contains('mw-apple')"), "die Seite wechselt sofort")
            ui = json.loads(holen(base, "/api/ui"))
            pruef(ui.get("mw-stil") == "apple", "der Wert ist auf dem Pi (web_ui mw-stil = %r)" % ui.get("mw-stil"))
            pruef(not fe, "keine JavaScript-Fehler %s" % fe[:2])
            ctx.close()
            ctx, pg, fe = kontext("ipad")                          # another device: a fresh browser
            laden(pg, "/more")
            pruef(pg.evaluate("() => document.documentElement.classList.contains('mw-apple')"), "ein anderes Gerät zeigt auch Apple")
            ctx.close()

            print("4. beide Stile, Handy und iPad")
            for stil in ("apple", "classic"):
                urllib_set(base, stil)
                for g in GERAETE:
                    ctx, pg, fe = kontext(g)
                    for u in SEITEN:
                        fe.clear(); laden(pg, u)
                        z = pg.evaluate(ZUSTAND)
                        n = "%s %s %s" % (stil, g, u)
                        pruef(z["apple"] == (stil == "apple"), n + ": Klasse")
                        pruef(z["breit"] <= 1, n + ": kein seitliches Scrollen (%d px)" % z["breit"])
                        pruef(not fe, n + ": keine JavaScript-Fehler %s" % fe[:2])
                        if stil == "apple":
                            pruef(bool(z["titel"]) == (u != "/"), n + ": grosser Seitentitel %r" % z["titel"])
                            if z["ic"]:
                                pruef(z["ic"][:3] == [30, 30, "7px"] and z["ic"][3] == "rgb(44, 44, 46)", n + ": Emoji auf grauem Quadrat %s" % z["ic"])
                            if u == "/protect":
                                pruef(bool(z["seg"]) and z["seg"] != "rgba(0, 0, 0, 0)", n + ": Aus / Wachsam / Voll als Segment (%s)" % z["seg"])
                        else:
                            pruef(not z["titel"], n + ": kein Seitentitel")
                    ctx.close()

            print("5. fünf Sprachen")
            urllib_set(base, "apple")
            for L, (h, k1, k2) in TEXTE.items():
                urllib_set(base, "apple", L)                       # (the language is in web_ui too: every page copies it from the Pi)
                ctx, pg, fe = kontext("handy", L)
                laden(pg, "/settings#s=%23st-card", 3.5)
                k = pg.evaluate(KARTE)
                pruef(bool(k) and k["h"] == h and [b[0] for b in k["b"]] == [k1, k2] and len(k["p"]) > 40 and k["x"] == 1,
                      "%s: %s / %s / %s, Erklärung, ✕ (%s)" % (L, h, k1, k2, k and (k["h"], k["b"])))
                pruef(not fe, "%s: keine JavaScript-Fehler %s" % (L, fe[:2]))
                if L == "de":
                    print("6. zurück auf Klassisch")
                    pg.click("#st-card .fx-pick button[data-v=classic]"); pg.wait_for_timeout(1200)
                    pruef(not pg.evaluate("() => document.documentElement.classList.contains('mw-apple')"), "Klassisch: Klasse weg")
                    pruef(json.loads(holen(base, "/api/ui")).get("mw-stil") == "classic", "Klassisch auf dem Pi")
                    urllib_set(base, "apple")
                ctx.close()
            urllib_set(base, "classic", "de")
            br.close()
    finally:
        proc.terminate()
        try:
            proc.wait(10)
        except Exception:
            proc.kill()
    print("\n%s" % ("ALLES GRÜN" if not FEHLER else "%d FEHLER:\n  - " % len(FEHLER) + "\n  - ".join(FEHLER)))
    sys.exit(1 if FEHLER else 0)


def urllib_set(base, stil, lang=None):
    """the value on the Pi (like a tap on another device): every page copies it into the browser"""
    pw = urllib.request.HTTPPasswordMgrWithDefaultRealm()
    pw.add_password(None, base, "admin", dk.PASSWORT)
    op = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPBasicAuthHandler(pw))
    rq = urllib.request.Request(base + "/api/ui", data=json.dumps({"set": dict({"mw-stil": stil}, **({"mw-lang": lang} if lang else {}))}).encode(), headers={"Content-Type": "application/json"})
    op.open(rq, timeout=30).read()


if __name__ == "__main__":
    main()
