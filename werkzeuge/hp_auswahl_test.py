#!/usr/bin/env python3
"""Test: die Auswahl «Gamen» / «MoveEye testen» auf der Startseite der Homepage (Besitzer 02.01.2027, Nr. moveeye-17, Teile
639zzzh, 639zzzh_bilder, 639zzzzf).

Was der Webspace bekäme (hp_fixed_items, schlichte Seite und Varianten A / B mit erzeugten Fotos), liefert ein kleiner Server auf
localhost aus; geprüft im Browser (Playwright):
  * Inhalt: alle alten Adressen noch da ausser der Kachel Funk/ (ADRESSEN), Funk/ wird weiter hochgeladen; sieben Bilder unter
    Startbilder/hp-…, jedes wird von der Seite genannt und geladen, auch in der Vorschau-Adresse;
  * Auswahl: ab Werk «Gamen», Antippen, Tastatur (links / rechts, Fokus sichtbar), gemerkt nach dem Neuladen, #testen / #gamen,
    gesperrter Speicher, «weniger Bewegung», ohne JavaScript beide Gruppen; ein Bild fehlt: die Kachel geht trotzdem;
  * Platz in allen fünf Sprachen und beiden Welten, schlicht, A und B: ohne Scrollen auf 390 × 664, 375 × 553, 1280 × 720, 1280 × 650;
    nichts ragt hinaus bei 320 px; Auswahl, «Testen» und Besucherseite mindestens 44 px hoch.

  python3 werkzeuge/hp_auswahl_test.py [--datei webcam_bewegung_X_Y_Z.py] [--bilder ORDNER]
"""
import argparse
import http.server
import io
import os
import re
import shutil
import sys
import tempfile
import threading

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
from hp_nur_text_test import laden, neueste  # noqa: E402

FEHLER = []
N = {"ok": 0}
WELT = {"gamen": ["Grossvater/"] + ["Grossvater/?kapitel=%d" % n for n in range(1, 9)] + ["Spiele/"], "testen": ["demo/testen", "demo/", "Sim/", "Roboter/"]}
ADRESSEN = sorted(WELT["gamen"] + WELT["testen"] + ["Info/"])   # die Startseite bis 5.50.0 hatte genau diese und die Kachel Funk/
SPRACHEN = (("de", "de-CH"), ("fr", "fr-CH"), ("it", "it-CH"), ("rm", "rm-CH"), ("en", "en-GB"))
KNOPF = {"de": ("🎮 Gamen", "📷 MoveEye testen"), "fr": ("🎮 Jouer", "📷 Tester MoveEye"), "it": ("🎮 Gioca", "📷 Prova MoveEye"),
         "rm": ("🎮 Giugar", "📷 Testar MoveEye"), "en": ("🎮 Play", "📷 Test MoveEye")}
MASS = """() => { const r = e => e.getBoundingClientRect(), vis = e => r(e).height > 0 && r(e).width > 0, q = s => [...document.querySelectorAll(s)];
  const t = q('main .tile, main .testb').filter(vis), s = q('.wahl .s'), w = r(document.querySelector('.wahl'));
  return {unten: Math.round(Math.max(...t.map(e => r(e).bottom))), hoch: innerHeight, ganz: document.documentElement.scrollHeight, breit: document.documentElement.scrollWidth, w: innerWidth,
    rechts: Math.max(...q('main *, .kopf h1, .kopf p').filter(vis).filter(e => !e.closest('.hb')).map(e => r(e).right)), titel: r(document.querySelector('h1')).top,
    links: q('main a').filter(vis).map(e => e.getAttribute('href')), welt: q('.wahl button').filter(b => b.getAttribute('aria-selected') === 'true').map(b => b.dataset.w),
    wahl: Math.round(w.height), flach: Math.round(Math.min(...s.map(e => r(e).height), ...t.filter(e => e.matches('.testb, .t-i')).map(e => r(e).height))),
    drin: s.every(e => r(e).left >= w.left && r(e).right <= w.right && r(e).top >= w.top) && r(s[0]).right <= r(s[1]).left,
    eng: q('.chip, .wahl .s, .kopf h1').filter(vis).filter(e => e.scrollWidth > e.clientWidth + 1 && !e.querySelector('.kw')).map(e => e.textContent),
    knopf: s.map(e => e.textContent), lang: document.documentElement.lang,
    leer: q('img').filter(vis).filter(i => i.complete && !i.naturalWidth).map(i => i.getAttribute('src')), bilder: q('main img').filter(vis).length}; }"""


def ok(cond, what):
    if cond:
        N["ok"] += 1
    else:
        FEHLER.append(what)
        print("  ✗ " + what, flush=True)


def foto(w, h, c):
    from PIL import Image
    b = io.BytesIO()
    Image.new("RGB", (w, h), c).save(b, "JPEG")
    return b.getvalue()


def seiten(ns):
    """{name: {path: bytes}} - what goes to the web space as with every package released"""
    for k in ("SIM3D_WEB", "SIM3D_ROBOTER", "SIM3D_GROSSVATER"):
        ns[k].update(version="3.159.0", size=1, sha256="0" * 64)
    ns["sim_manifest_load"] = lambda *a, **k: None
    ns["_HP_TL"].tile = True
    ns["CFG"].update(hp_start_on=True, hp_funk_on=True, hp_sim_on=True, hp_info_on=False, hp_spiele_on=0)
    ns["hp_spiele_tile"] = lambda: True
    inhalt = lambda: {it["path"]: it["get"]().read() for it in ns["hp_fixed_items"]()}
    out = {"schlicht": inhalt()}
    for k, w, h in (("titel", 1600, 1200), ("pano", 2600, 700), ("leiste1", 900, 700), ("lager", 1600, 1200)):
        ns["sb_set"](k, foto(w, h, (90, 110, 80)))
    for v in ("A", "B"):
        ns["CFG"]["hp_start_variant"] = v
        out[v] = inhalt()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default=None)
    ap.add_argument("--bilder", default=None, help="Ordner für Bildschirmfotos")
    a = ap.parse_args()
    datei = a.datei or neueste()
    print("Datei:", os.path.basename(datei), flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_hp_wahl_")
    try:
        ns = laden(datei, os.path.join(tmp, "home"))
        S = seiten(ns)
        for nm, f in S.items():
            h = f["index.html"].decode("utf-8")
            hp = sorted(p for p in f if p.startswith("Startbilder/hp-"))
            ok(sorted(re.findall(r'<a [^>]*?href="([^"]+)"', h)) == ADRESSEN, "%s: alle alten Adressen noch da, nur die Kachel Funk/ weg" % nm)
            ok("Funk/index.html" in f and "Funk/sw.js" in f and "Handy-Funkgerät" not in h and ns["CFG"]["hp_funk_on"] is True, "%s: Funk/ wird weiter hochgeladen" % nm)
            ok(len(hp) == 7 and all(p in h for p in hp) and len(h) < 120000 and "data:image" not in h.split("<main", 1)[1], "%s: 7 eigene Bilddateien, Seite %d KB" % (nm, len(h) // 1024))
            ok(all(m in h for m in ns["HS_MARKS"]), "%s: Erkennungszeichen des Homepage-Ordners" % nm)

        class Web(http.server.BaseHTTPRequestHandler):
            def log_message(self, *x):
                pass

            def do_GET(self):
                nm, _, p = self.path.split("?")[0].lstrip("/").partition("/")
                b = S.get(nm, {}).get(p or "index.html")
                self.send_response(200 if b else 404)
                self.send_header("Content-Type", "image/webp" if p.endswith(".webp") else "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(b or b"")))
                self.end_headers()
                try:
                    self.wfile.write(b or b"")
                except OSError:                                  # the page was left while a picture was loading
                    pass
        srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Web)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        base = "http://127.0.0.1:%d/" % srv.server_address[1]
        if a.bilder:
            os.makedirs(a.bilder, exist_ok=True)
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            br = pw.chromium.launch()
            browser(br, base, a.bilder)
            br.close()
        srv.shutdown()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("%d Prüfungen in Ordnung, %d Fehler" % (N["ok"], len(FEHLER)), flush=True)
    if FEHLER:
        print("FEHLER:\n  " + "\n  ".join(FEHLER))
        sys.exit(1)
    print("OK – Startseite mit Auswahl")


def browser(br, base, bilder):
    def neu(w, h, loc="de-CH", mob=True, **kw):
        cx = br.new_context(viewport={"width": w, "height": h}, device_scale_factor=2 if mob else 1, is_mobile=mob, has_touch=mob, locale=loc, **kw)
        pg = cx.new_page()
        pg.es = []
        pg.on("pageerror", lambda e: pg.es.append(str(e)))
        pg.on("console", lambda m: pg.es.append(m.text) if m.type == "error" else None)
        return cx, pg

    print("1) Auswahl bedienen", flush=True)
    for nm in ("schlicht", "A", "B"):
        for mob, (w, h) in ((True, (390, 664)), (False, (1280, 720))):
            cx, pg = neu(w, h, mob=mob)
            pg.goto(base + nm + "/", wait_until="load")
            m = pg.evaluate(MASS)
            ok(m["welt"] == ["gamen"] and m["links"] == WELT["gamen"] + ["Info/"], "%s %d px: ab Werk «Gamen», nur seine Kacheln %s" % (nm, w, m["links"]))
            (pg.locator("#wt-testen").tap if mob else pg.locator("#wt-testen").click)()
            m = pg.evaluate(MASS)
            ok(m["welt"] == ["testen"] and m["links"] == WELT["testen"] + ["Info/"], "%s %d px: «MoveEye testen» angetippt %s" % (nm, w, m["links"]))
            pg.reload(wait_until="load")
            ok(pg.evaluate(MASS)["welt"] == ["testen"], "%s %d px: Wahl gemerkt" % (nm, w))
            pg.goto(base + nm + "/#gamen", wait_until="load")
            ok(pg.evaluate(MASS)["welt"] == ["gamen"] and pg.evaluate("scrollY") == 0, "%s %d px: #gamen wählt direkt" % (nm, w))
            pg.evaluate("location.hash = 'testen'"); pg.wait_for_timeout(100)
            ok(pg.evaluate(MASS)["welt"] == ["testen"] and pg.evaluate("scrollY") == 0, "%s %d px: #testen wählt direkt, nichts rollt" % (nm, w))
            pg.locator("#wt-testen").focus()
            pg.keyboard.press("ArrowLeft")
            f = pg.evaluate("() => [document.activeElement.id, document.activeElement.matches(':focus-visible') && getComputedStyle(document.activeElement.querySelector('.s')).boxShadow !== 'none', location.hash, "
                            "[...document.querySelectorAll('.wahl button')].map(b => b.tabIndex)]")
            ok(pg.evaluate(MASS)["welt"] == ["gamen"] and f == ["wt-gamen", True, "#gamen", [0, -1]], "%s %d px: Pfeil links, Fokus sichtbar %s" % (nm, w, f))
            pg.keyboard.press("ArrowRight")
            ok(pg.evaluate(MASS)["welt"] == ["testen"], "%s %d px: Pfeil rechts" % (nm, w))
            pg.wait_for_timeout(400)
            ok(not pg.es and not pg.evaluate(MASS)["leer"], "%s %d px: keine Fehler, alle Bilder geladen %s" % (nm, w, pg.es[:2]))
            # the picture of the game opens the whole game, a chapter its chapter
            pg.locator("#wt-gamen").click()
            z = pg.evaluate("() => { const at = e => { const r = e.getBoundingClientRect(), x = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2).closest('a'); return x && x.getAttribute('href'); }; "
                            "return [at(document.querySelector('.b-g')), ...[...document.querySelectorAll('.chip')].map(at)]; }")
            ok(z == ["Grossvater/"] + WELT["gamen"][:9], "%s %d px: Bild und Kapitel führen ins Spiel %s" % (nm, w, z))
            cx.close()
    cx, pg = neu(390, 664, java_script_enabled=False)
    pg.goto(base + "schlicht/", wait_until="load")
    ok(all(pg.locator('main a[href="%s"]' % x).first.is_visible() for x in ADRESSEN), "ohne JavaScript: beide Gruppen sichtbar")
    cx.close()
    cx, pg = neu(390, 664, reduced_motion="reduce")
    pg.add_init_script("Object.defineProperty(window, 'localStorage', {get() { throw new Error('gesperrt'); }})")
    pg.route("**/Startbilder/**", lambda r: r.abort())
    pg.goto(base + "schlicht/", wait_until="load")
    pg.locator("#wt-testen").tap()
    m = pg.evaluate(MASS)
    ok(m["welt"] == ["testen"] and m["unten"] <= m["hoch"] and not [e for e in pg.es if "ERR_FAILED" not in e], "Speicher gesperrt, Bilder fehlen: Auswahl und Kacheln gehen trotzdem %s" % pg.es[:2])
    an = pg.evaluate("() => [getComputedStyle(document.querySelector('.g-testen')).animationName, getComputedStyle(document.querySelector('.hb')).transitionDuration, getComputedStyle(document.querySelector('.b-m')).backgroundImage.slice(0, 15)]")
    ok(an == ["none", "0s", "linear-gradient"], "«weniger Bewegung»: nichts bewegt sich; ohne Bild ein Farbverlauf %s" % an)
    cx.close()

    print("2) Platz in fünf Sprachen", flush=True)
    for w, h, mob in ((390, 664, True), (375, 553, True), (390, 844, True), (1280, 720, False), (1280, 650, False), (820, 1180, True), (320, 568, True), (844, 390, True)):
        frei = (w, h) in ((320, 568), (844, 390))                 # here only: nothing sticks out
        for lg, loc in SPRACHEN:
            cx, pg = neu(w, h, loc, mob)
            for nm in ("schlicht", "A", "B"):
                for welt in ("gamen", "testen"):
                    pg.goto("about:blank"); pg.goto(base + nm + "/#" + welt, wait_until="load")
                    pg.wait_for_function("() => [...document.images].every(i => i.complete || i.loading === 'lazy')", timeout=10000)
                    m = pg.evaluate(MASS)
                    wie = "%s %s %s %d × %d" % (nm, welt, lg, w, h)
                    ok(m["welt"] == [welt] and m["lang"] == lg and tuple(m["knopf"]) == KNOPF[lg], "%s: Sprache %s" % (wie, m["knopf"]))
                    ok(m["breit"] <= m["w"] and m["rechts"] <= m["w"] + .5 and not m["eng"] and m["drin"], "%s: nichts ragt hinaus (%s, %s, %s)" % (wie, m["breit"], m["rechts"], m["eng"]))
                    ok(m["flach"] >= 44, "%s: Auswahl, «Testen», Besucherseite ≥ 44 px (%d)" % (wie, m["flach"]))
                    ok(frei or m["titel"] >= 0 and m["unten"] <= m["hoch"] and (nm != "schlicht" or m["ganz"] <= m["hoch"]), "%s: ohne Scrollen (unten %d ≤ %d)" % (wie, m["unten"], m["hoch"]))
                    if nm == "schlicht":
                        print("   %-32s unten %4d / %4d, Auswahl %3d" % (wie, m["unten"], m["hoch"], m["wahl"]), flush=True)
                    if bilder and lg in ("de", "rm", "fr"):
                        pg.wait_for_timeout(250)
                        pg.screenshot(path=os.path.join(bilder, "%s_%s_%s_%dx%d.png" % (nm, welt, lg, w, h)))
            ok(not pg.es, "%s %d × %d: keine JS-Fehler %s" % (lg, w, h, pg.es[:2]))
            cx.close()


if __name__ == "__main__":
    main()
