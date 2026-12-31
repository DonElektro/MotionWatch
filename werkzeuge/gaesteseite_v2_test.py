#!/usr/bin/env python3
"""Test «Gästeseite» – ab 19.12.2026 nur noch Version 2 (Besitzer 19.12.2026; vorher zwei Versionen mit Abstimmung, 13.12.2026;
Teile 620, 620a, 639zzzze, 639zzzzea, Schalter in 639zzzzzzzzz).

MoveEye (gebaute Datei, --demo --headless, eigener Daten-Ordner, Passwort, ein Benutzer «Nur ansehen») läuft auf 127.0.0.1:
  * /info/ zeigt v2 (Sprachwahl, Wörterbuch); «?v=1» / «?v=2» wirken nicht mehr (dieselbe Seite); kein Umschalter, keine
    Abstimmung (/info/vote und /api/info_versionen weg); eine alte Datei gaesteseite/stimmen.json bleibt liegen.
  * Schalter «Besucherseite: Version 1 verwenden» (/api/zentral, Karte Homepage in Entwickler, nur Administrator): an → /info/
    zeigt v1, aus → wieder v2 (gespeichert als info_standard 2).
  * Anfrage-Formular in v2 (statt Link auf v1): Senden an /info/ask, Kontaktadresse (info_mail) auf dem Gerät.
  * Bilder: die Beispiele von v2 sind die neuen Bilder (andere als in v1); ein eigenes Foto für v2 erscheint auf /info/
    (/info/bild2/…); «Zurück zum Beispiel».
  * --browser (Playwright, Handy 390 × 844 und PC 1280 × 900): v2 ohne JS-Fehler und ohne waagrechte Bildlaufleiste, «✕» da,
    5 Sprachen (Überschriften, Fenster «Technik», «Alle Funktionen», Anfrage-Formular, kein deutscher Text übrig), Anfrage
    senden (Handy), kein Umschalter / keine Abstimmung, die Karte in Werkzeuge ohne Abstimmung. --bilder ORDNER: Bildschirmfotos als JPG.
  * 4.85.1 Titelbild (Besitzer 13.12.2026: «da war am Anfang noch ein Bild, wo ich drauf tippen konnte. Wo ist das?»): der Hero
    «Hier wacht MoveEye.» ist sichtbar (Höhe > 200 px, Bild > 200 px, h1 sichtbar) – direkt /info/ und in der Hülle (Mehr → «Infoseite
    für Gäste», Rahmen ?fenster=1, 639zzzzx blendet sonst jeden <header> aus); Antippen geht (Mond 5× → Nordlicht, lang drücken auf
    die Kamera → Nachtsicht / IR).
  * 4.85.1 Breite (Besitzer 13.12.2026, iPad: «Ich möchte, dass du den Platz auf der Seite hier auch ausnutzt»): iPad quer 1180 × 820,
    hoch 820 × 1180 und PC 1280 × 900 – Kartenreihen ohne seitliches Scrollen, alle Karten ganz sichtbar, Inhalt ≥ 80 % der Breite;
    Handy 390 bleibt wie bisher (Reihen zum Wischen).
  * 4.85.1 Almanach in der Hülle (Besitzer 13.12.2026 «Ja»): Mehr → Almanach im Rahmen – die eigene Leiste bleibt (Suche, ☰, A+, ◐, 🔊),
    ohne eigenes ✕ und ohne «‹ Mehr» (die Hülle hat ihr ×); in einem Kapitel ist «‹ Zurück» da.

  * 30.12.2026 (Besitzer, moveeye-10): Reihe «Neu dazugekommen» nach den Highlights (Wetter, Karte und Touren, Panorama, Tresor,
    Letzte Nacht, Spurlos), jede Karte öffnet ihr Fenster, fünf Sprachen; Karte «Alle … Funktionen» mit der Zahl der Liste und der
    Anzahl «neu» (Teil 639zzzzeb).

  python3 werkzeuge/gaesteseite_v2_test.py [--datei X.py] [--browser] [--bilder ORDNER]
"""
import argparse
import base64
import glob
import hashlib
import io
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
FEHLER = []
PW = "gv-test-pw-1"
LANGS = ("de", "fr", "it", "rm", "en")
H2_WAS = {"de": "Ein Auge für die Nacht.", "fr": "Un œil pour la nuit.", "it": "Un occhio per la notte.", "rm": "In egl per la notg.",
          "en": "An eye for the night."}
TECHNIK = {"de": "Technik für Neugierige", "fr": "La technique pour les curieux", "it": "Tecnica per curiosi", "rm": "Tecnica per curius",
           "en": "Tech for the curious"}
GRUPPE1 = {"de": "Erkennung", "fr": "Détection", "it": "Rilevamento", "rm": "Identificaziun", "en": "Detection"}
ASK_L = {"de": "Deine Nachricht", "fr": "Ton message", "it": "Il tuo messaggio", "rm": "Tia messadi", "en": "Your message"}   # 19.12.2026: form in v2


def ok(bed, text):
    print(("  ok     " if bed else "  FEHLER ") + text, flush=True)
    if not bed:
        FEHLER.append(text)


def pwhash(pw):
    salt = os.urandom(16)
    return "pbkdf2$200000$%s$%s" % (salt.hex(), hashlib.pbkdf2_hmac("sha256", pw.encode(), salt, 200000).hex())


def foto_jpeg(w=1600, h=900):
    from PIL import Image
    im = Image.new("RGB", (w, h), (30, 160, 60))
    b = io.BytesIO(); im.save(b, "JPEG", quality=90)
    return b.getvalue()


def hero_pruefen(pg, f, wo):
    """the title picture of v2 (header.hero) in page / frame f: visible, big, h1 visible, tapping works (moon, IR)"""
    d = f.evaluate("""() => { const h = document.querySelector('header.hero'); if (!h) return null;
        const c = document.getElementById('sky'), t = h.querySelector('h1'), cs = getComputedStyle(h);
        return {h: h.getBoundingClientRect().height, sky: c ? c.getBoundingClientRect().height : 0, disp: cs.display,
                h1: !!t && t.checkVisibility() && t.getBoundingClientRect().height > 20, txt: t ? t.textContent.trim() : ''}; }""")
    ok(bool(d) and d["disp"] != "none" and d["h"] > 200 and d["sky"] > 200 and d["h1"] and "MoveEye" in d["txt"],
       "%s: Titelbild «Hier wacht MoveEye.» sichtbar %s" % (wo, d))
    if not d or d["h"] <= 200:
        return
    f.locator("header.hero").scroll_into_view_if_needed(); pg.wait_for_timeout(300)
    bx = f.locator("#sky").bounding_box()
    W, H = bx["width"], bx["height"]
    for _ in range(5):                                        # the moon (W * .8, H * .15; phone .9 / .07) 5×: northern lights (4.86.1: no hints in between)
        mx, my = (.9, .07) if W < 600 else (.8, .15)          # 4.86.1: on the phone the moon sits top right
        pg.mouse.click(bx["x"] + W * mx, bx["y"] + H * my); pg.wait_for_timeout(200)
    e1 = f.locator("#egg").inner_text()
    ok("🌌" in e1 and "gone" in (f.locator("#tipH").get_attribute("class") or ""), "%s: Antippen – Mond 5× «%s», Tipp-Hinweis weg" % (wo, e1))
    pg.mouse.move(bx["x"] + W * .55, bx["y"] + H * .86 - 30); pg.mouse.down(); pg.wait_for_timeout(900); pg.mouse.up(); pg.wait_for_timeout(300)
    ok(f.evaluate("document.querySelector('header.hero').classList.contains('ir')"), "%s: lang drücken auf die Kamera → Nachtsicht (IR)" % wo)


BREITE_JS = """() => { const W = document.documentElement.clientWidth;
  const rails = [...document.querySelectorAll('.rail')].map(r => { const rr = r.getBoundingClientRect(), t = [...r.querySelectorAll('.tile')];
    return {n: t.length, scroll: r.scrollWidth > r.clientWidth + 1,
            out: t.filter(x => { const b = x.getBoundingClientRect(); return b.width < 40 || b.left < rr.left - 1 || b.right > rr.right + 1; }).length}; });
  const ws = [...document.querySelectorAll('main .wrap')].map(w => w.getBoundingClientRect().width);
  return {W, page: document.documentElement.scrollWidth > innerWidth + 1, anteil: Math.max(...ws) / W, rails}; }"""


NEU_DAZU = {"de": ("Neu dazugekommen", ["Wetter", "Karte und Touren", "Panorama", "Tresor", "Letzte Nacht", "Spurlos"]),
            "fr": ("Nouveautés", ["Météo", "Carte et randonnées", "Panorama", "Coffre-fort", "La nuit dernière", "Sans laisser de trace"]),
            "it": ("Novità", ["Meteo", "Carta ed escursioni", "Panorama", "Cassaforte", "La notte scorsa", "Senza traccia"]),
            "rm": ("Nov vegnì latiers", ["Aura", "Charta e turas", "Panorama", "Tresor", "La notg passada", "Senza fastiz"]),
            "en": ("Newly added", ["Weather", "Map and tours", "Panorama", "Vault", "Last night", "Without a trace"])}


def neu_pruefen(pg, dev, L):
    """30.12.2026: the row «Neu dazugekommen» with its windows, the numbers on the card «Alle … Funktionen»"""
    row = pg.locator("#neu-dazu + .rail")
    d = [pg.locator("#neu-dazu h3").inner_text().strip(), [x.strip() for x in row.locator(".tile b").all_inner_texts()]]
    ok(tuple(d) == NEU_DAZU[L], "%s: Reihe «%s» auf %s %s" % (dev, d[0], L, d[1]))
    tx = []
    for i in range(6):
        t = row.locator(".tile").nth(i); t.scroll_into_view_if_needed(); t.click()
        pg.wait_for_selector("#sh.open"); pg.wait_for_timeout(150)
        tx.append([pg.locator("#sh-t").inner_text().strip(), pg.locator("#sh-b p").count(), pg.locator("#sh-b").inner_text()])
        pg.locator(".sh-x").click(); pg.wait_for_selector("#sh", state="hidden")
    ok([x[0] for x in tx] == NEU_DAZU[L][1] and all(x[1] == 3 for x in tx), "%s: sechs Fenster öffnen auf %s, je drei Absätze" % (dev, L))
    ok(("nternet" in tx[0][2]) and (L == "de" or "Regen" not in tx[0][2]), "%s: Wetter nennt das Internet (%s)" % (dev, L))
    z = pg.evaluate("""() => { const a = JSON.parse(document.getElementById('af-data').textContent), t = document.querySelector('.tile[data-t="alle"]');
        return [a.f.length, a.f.filter(f => f[3]).length, a.x.f.length, t.querySelector('.t').textContent, document.getElementById('tp-alle').dataset.title]; }""")
    ok(z[0] == z[2] > 473 and z[1] >= 89 and str(z[1]) in z[3] and str(z[0]) in z[4], "%s: «Alle Funktionen» %d, davon %d neu (%s)" % (dev, z[0], z[1], z[3]))
    pg.wait_for_function("n => document.querySelector('.tile[data-t=\"alle\"] b').textContent.includes(String(n))", arg=z[0], timeout=5000)


def breite_pruefen(b, base, out):
    """4.85.1: wide screens use the width (cards as a grid), the phone keeps its rows to swipe"""
    for dev, vp, mob in (("handy", (390, 844), True), ("ipad_quer", (1180, 820), True), ("ipad_hoch", (820, 1180), True), ("pc", (1280, 900), False)):
        ctx = b.new_context(viewport={"width": vp[0], "height": vp[1]}, device_scale_factor=1, is_mobile=mob, has_touch=mob, locale="de-CH")
        ctx.add_init_script(LK_AUF); pg = ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(base + "/info/"); pg.wait_for_selector("#lng2"); pg.wait_for_timeout(800)
        d = pg.evaluate(BREITE_JS)
        ok(len(d["rails"]) >= 4 and not d["page"], "%s: Breite – %d Kartenreihen, keine waagrechte Bildlaufleiste" % (dev, len(d["rails"])))
        if dev == "handy":
            ok(any(r["scroll"] for r in d["rails"]), "handy: Kartenreihen zum Wischen wie bisher")
        else:
            ok(d["anteil"] >= .8, "%s: Inhalt nutzt %d %% der Breite (≥ 80 %%)" % (dev, d["anteil"] * 100))
            ok(not any(r["scroll"] or r["out"] for r in d["rails"]), "%s: Kartenreihen ohne seitliches Scrollen, alle Karten sichtbar %s" % (dev, d["rails"]))
        if out:
            pg.locator(".rail").first.scroll_into_view_if_needed(); pg.evaluate("scrollBy(0, -140)"); pg.wait_for_timeout(700)
            pg.screenshot(path=os.path.join(out, "v2_%s_karten.jpg" % dev), type="jpeg", quality=72)
        ok(not errs, "%s: Breite – keine JS-Fehler %s" % (dev, errs[:3]))
        ctx.close()


def browser(base, out, req):
    from playwright.sync_api import sync_playwright
    if out:
        os.makedirs(out, exist_ok=True)

    def shot(pg, name):
        if out:
            pg.screenshot(path=os.path.join(out, name + ".jpg"), type="jpeg", quality=72, full_page=False)

    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for dev, vp in (("handy", {"width": 390, "height": 844}), ("pc", {"width": 1280, "height": 900})):
            ctx = b.new_context(viewport=vp, device_scale_factor=1, is_mobile=dev == "handy", has_touch=dev == "handy", locale="de-CH")
            ctx.add_init_script(LK_AUF); pg = ctx.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.on("console", lambda m: errs.append(m.text) if m.type == "error" and "favicon" not in m.text else None)
            pg.goto(base + "/info/"); pg.wait_for_selector("#lng2"); pg.wait_for_timeout(800)
            ok(pg.evaluate("document.documentElement.lang") == "de" and pg.locator("#was h2").inner_text().strip() == H2_WAS["de"],
               "%s: /info/ zeigt v2 auf Deutsch" % dev)
            ok(pg.locator("#close2").is_visible() and pg.locator("#close2[data-mw-exit]").count() == 1, "%s: «✕» sichtbar (data-mw-exit)" % dev)
            ok(pg.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), "%s: keine waagrechte Bildlaufleiste" % dev)
            src2 = pg.evaluate("document.getElementById('img-day').currentSrc.slice(0, 200)")
            ok(src2.startswith("data:image/"), "%s: v2 zeigt die eingebetteten neuen Bilder" % dev)
            shot(pg, "v2_%s_de_oben" % dev)
            hero_pruefen(pg, pg, "%s direkt /info/" % dev)
            pg.reload(); pg.wait_for_selector("#lng2"); pg.wait_for_timeout(800)   # the hints of the taps («📷 …») would stay in German
            for L in LANGS:
                pg.select_option("#lng2", L); pg.wait_for_timeout(250)
                h2 = pg.locator("#was h2").inner_text().strip()
                left = pg.evaluate("""(L) => { if (L === 'de') return []; const D = (window.MW2TX || {})[L] || {}, out = [];
                    const w = document.createTreeWalker(document.body, 4); let n;
                    while ((n = w.nextNode())) { const s = n.nodeValue.trim(); const p = n.parentElement;
                      if (s && p && !p.closest('script,style,#note,#mail') && D[s] && D[s] !== s) out.push(s); }
                    document.querySelectorAll('template').forEach(t => { const w2 = document.createTreeWalker(t.content, 4); let m;
                      while ((m = w2.nextNode())) { const s = m.nodeValue.trim(), q = m.parentElement;   // .af: drawn anew when it opens
                        if (s && !(q && q.closest('.af,.af-n')) && D[s] && D[s] !== s) out.push(s); } });
                    return out.slice(0, 5); }""", L)
                ok(h2 == H2_WAS[L] and not left and pg.evaluate("document.documentElement.lang") == L,
                   "%s: Sprache %s – Überschrift «%s», kein deutscher Text übrig %s" % (dev, L, h2, left))
                ok(pg.locator('label[for="f-msg"]').text_content().strip() == ASK_L[L], "%s: Anfrage-Formular auf %s" % (dev, L))
                if dev == "handy" or L == "de":
                    neu_pruefen(pg, dev, L)
                if dev == "handy" or L in ("de", "rm"):
                    pg.locator('.tile[data-t="technik"]').scroll_into_view_if_needed(); pg.locator('.tile[data-t="technik"]').click()
                    pg.wait_for_selector("#sh.open"); pg.wait_for_timeout(350)
                    ok(pg.locator("#sh-t").inner_text().strip() == TECHNIK[L], "%s: Fenster «Technik» auf %s" % (dev, L))
                    if L == "rm":
                        shot(pg, "v2_%s_rm_technik" % dev)
                    pg.locator(".sh-x").click(); pg.wait_for_timeout(400)
                    pg.locator('.tile[data-t="alle"]').scroll_into_view_if_needed(); pg.locator('.tile[data-t="alle"]').click()
                    pg.wait_for_selector("#sh.open .af summary"); pg.wait_for_timeout(300)
                    g1 = pg.locator("#sh .af summary").first.inner_text()
                    ok(GRUPPE1[L] in g1, "%s: «Alle Funktionen» auf %s («%s»)" % (dev, L, g1.strip()[:40]))
                    pg.locator(".sh-x").click(); pg.wait_for_timeout(400)
            pg.select_option("#lng2", "de"); pg.wait_for_timeout(200)
            # 19.12.2026: only v2 - no switch, no vote; «?v=1» shows the same page; the enquiry form in v2
            ok(pg.locator("#gv, #gv-top, #gv-sw, #gv-ta").count() == 0, "%s: kein Umschalter, keine Abstimmung" % dev)
            ok(pg.locator("#pakete").count() == 1 and pg.locator("#anfrage #ask").count() == 1 and pg.locator('a[href*="?v="]').count() == 0,
               "%s: Pakete und Anfrage-Formular in v2 (kein Link auf v1)" % dev)
            pg.locator("#anfrage").scroll_into_view_if_needed(); pg.wait_for_timeout(300)
            ok(pg.locator("#f-msg").is_visible() and pg.locator("#ask button[type=submit]").is_visible() and pg.locator("#f-pack-row").is_visible(),
               "%s: Formular sichtbar (Nachricht, Paket, Senden)" % dev)
            pg.select_option("#f-topic", "q"); pg.wait_for_timeout(100)
            ok(pg.locator("#f-pack-row").is_hidden(), "%s: «Ich habe eine Frage» → ohne Paket" % dev)
            pg.select_option("#f-topic", "order"); pg.wait_for_timeout(100)
            shot(pg, "v2_%s_anfrage" % dev)
            if dev == "handy":
                pg.locator("#ask button[type=submit]").click(); pg.wait_for_timeout(300)
                ok("Nachricht" in pg.locator("#note").inner_text(), "%s: leer senden → Hinweis «%s»" % (dev, pg.locator("#note").inner_text()))
                pg.fill("#f-name", "Browser-Test"); pg.fill("#f-msg", "Browser-Anfrage v2"); pg.locator("#ask button[type=submit]").click(); pg.wait_for_timeout(900)
                ok("Danke" in pg.locator("#note").inner_text() and pg.locator("#f-msg").input_value() == "",
                   "%s: Anfrage gesendet (%s)" % (dev, pg.locator("#note").inner_text()))
            pg.goto(base + "/info/?v=1"); pg.wait_for_selector("#lng2"); pg.wait_for_timeout(500)
            ok(pg.locator("#lng2").count() == 1 and pg.locator("#gv").count() == 0, "%s: /info/?v=1 zeigt dieselbe Seite (v2)" % dev)
            ok(not errs, "%s: keine JS-Fehler %s" % (dev, errs[:3]))
            ctx.close()
        breite_pruefen(b, base, out)
        # 4.85.1: in the window (Mehr → «Infoseite für Gäste», frame ?fenster=1) the title picture stays, v1 keeps its bar
        for dev, vp in (("handy", {"width": 390, "height": 844}), ("pc", {"width": 1280, "height": 900})):
            ctx = b.new_context(viewport=vp, device_scale_factor=1, is_mobile=dev == "handy", has_touch=dev == "handy", locale="de-CH",
                                http_credentials={"username": "admin", "password": PW})
            ctx.add_init_script(LK_AUF); pg = ctx.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto(base + "/more"); pg.wait_for_selector("#m-info"); pg.wait_for_timeout(1500)
            pg.evaluate("document.querySelectorAll('#g2-ov,#g2-spot,#g2-bub').forEach(e => e.remove())")   # the guide of the first start
            pg.locator("#m-info").scroll_into_view_if_needed(); pg.locator("#m-info").click(); pg.wait_for_timeout(2500)
            fr = [x for x in pg.frames if "/info" in x.url and "fenster=1" in x.url]
            ok(len(fr) == 1, "%s Hülle: «Infoseite für Gäste» öffnet im Rahmen (%s)" % (dev, [x.url for x in pg.frames]))
            if fr:
                f = fr[0]; f.wait_for_selector("#lng2"); pg.wait_for_timeout(500)
                ok(f.evaluate("document.documentElement.classList.contains('mw-fenster')"), "%s Hülle: Rahmen vorbereitet (mw-fenster)" % dev)
                shot(pg, "v2_%s_huelle_titelbild" % dev)
                hero_pruefen(pg, f, "%s Hülle" % dev)
                shot(pg, "v2_%s_huelle_ir" % dev)
                ok(f.locator("#gv-top, #gv").count() == 0 and not f.locator("#close2").is_visible(),
                   "%s Hülle: keine Leiste «Version 1 / 2», kein zweites ✕ (19.12.2026: nur v2)" % dev)
            # the almanac in the window: its own bar stays, without its ✕ / «‹ Mehr»
            pg.goto(base + "/more"); pg.wait_for_selector('a.mi[href="/almanach"]'); pg.wait_for_timeout(1200)
            pg.evaluate("document.querySelectorAll('#g2-ov,#g2-spot,#g2-bub').forEach(e => e.remove())")
            pg.locator("section.mg-travel .sg-mehr").click(); pg.wait_for_timeout(500)          # moveeye-9: sechs Zeilen, der Rest unter «Mehr Unterwegs»
            pg.locator('a.mi[href="/almanach"]').scroll_into_view_if_needed(); pg.locator('a.mi[href="/almanach"]').click(); pg.wait_for_timeout(2500)
            fa = [x for x in pg.frames if "/almanach" in x.url and "fenster=1" in x.url]
            ok(len(fa) == 1, "%s Hülle: Almanach öffnet im Rahmen" % dev)
            if fa:
                fa = fa[0]; fa.wait_for_selector(".chp"); pg.wait_for_timeout(400)
                vis = {k: fa.locator(k).is_visible() for k in ("header", "#q", "#b-home", "#b-big", "#b-theme", "#b-read", "#b-x", "#b-back")}
                ok(fa.evaluate("document.documentElement.classList.contains('mw-fenster')") and all(vis[k] for k in ("header", "#q", "#b-big", "#b-theme", "#b-read"))
                   and not vis["#b-x"] and not vis["#b-back"], "%s Hülle: Almanach-Leiste da (Suche, A+, ◐, 🔊), ohne eigenes ✕ / «‹ Mehr» %s" % (dev, vis))
                # 5.25.0: «☰ Inhalt» fehlt nur im Inhalt selbst; aus Kapitel, Artikel und Suche führt es dorthin zurück
                ziel = "() => document.querySelectorAll('.chp').length > 5 && !document.querySelector('article')"
                wege = {}
                for weg_, hin in (("Kapitel", lambda: fa.locator(".chp").nth(2).click()), ("Artikel", lambda: (fa.locator(".chp").nth(2).click(), fa.locator(".it").first.click(), fa.wait_for_selector("article"))),
                                  ("Suche", lambda: fa.locator("#q").fill("wasser"))):
                    hin(); pg.wait_for_timeout(400); da = fa.locator("#b-home").is_visible() and not (weg_ != "Suche" and fa.evaluate(ziel))
                    if da:
                        fa.locator("#b-home").click(); pg.wait_for_timeout(400)
                    wege[weg_] = da and fa.evaluate(ziel) and fa.locator("#q").input_value() == ""
                ok(all(wege.values()), "%s Hülle: «☰ Inhalt» führt aus Kapitel, Artikel und Suche zum Inhalt %s" % (dev, wege))
                shot(pg, "almanach_%s_huelle" % dev)
                fa.locator(".chp").first.click(); pg.wait_for_timeout(600)
                ok(fa.locator("#b-back").is_visible() and "Zurück" in fa.locator("#b-back").inner_text() and not fa.locator("#b-x").is_visible(),
                   "%s Hülle: im Kapitel «‹ Zurück» da, ✕ weiter nur von der Hülle" % dev)
                fa.locator("#b-back").click(); pg.wait_for_timeout(500)
                ok(fa.locator(".chp").count() > 0 and not fa.locator("#b-back").is_visible(), "%s Hülle: «‹ Zurück» führt zum Inhalt, «‹ Mehr» bleibt weg" % dev)
                big = pg.locator(".fx-win button.sec").last
                ok(big.is_visible(), "%s Hülle: das × der Hülle ist da" % dev)
            ok(not errs, "%s Hülle: keine JS-Fehler %s" % (dev, errs[:3]))
            ctx.close()
        # the admin card (Werkzeuge → Produktseite für Gäste)
        ctx = b.new_context(viewport={"width": 390, "height": 844}, http_credentials={"username": "admin", "password": PW})
        ctx.add_init_script(LK_AUF); pg = ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(base + "/tools"); pg.wait_for_timeout(1500)
        pg.evaluate("typeof pick === 'function' && pick('info')"); pg.wait_for_selector("#info-box", state="attached", timeout=15000); pg.wait_for_timeout(1500)
        txt = pg.locator("#info-box").inner_text()
        ok(pg.locator("#gv-box, #gv-std").count() == 0 and "Browser-Anfrage v2" in txt,
           "Werkzeuge: Karte ohne Abstimmung / Standard-Version, «Fragen von der Seite» mit der Anfrage aus dem Browser")
        pg.locator("#info-box").scroll_into_view_if_needed(); shot(pg, "admin_werkzeuge_handy")
        ok(not errs, "Werkzeuge: keine JS-Fehler %s" % errs[:3])
        ctx.close(); b.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--browser", action="store_true")
    ap.add_argument("--bilder", default="")
    a = ap.parse_args()
    ver = lambda f: tuple(int(x) for x in re.findall(r"(\d+)_(\d+)_(\d+)\.py$", f)[0])
    datei = os.path.abspath(a.datei or max(glob.glob(os.path.join(REPO, "webcam_bewegung_*_*_*.py")), key=ver))
    tmp = tempfile.mkdtemp(prefix="mw_gvtest_")
    cfg = os.path.join(tmp, "mw"); os.makedirs(cfg)
    st = {"source": "demo", "sim_on": False, "sim_url": "http://127.0.0.1:9", "sim_auto": False, "sim_autostart": False, "sim_autostart_v2": False,
          "sim_autoupd": False, "update_url": "", "lang": "de", "desktop_notice": False, "setup_done": True, "https_extra": False, "news_popup": False,
          "theme": "dark", "detection_on": False, "info_page": True,
          "users": [{"name": "gast", "hash": pwhash("gast-pw-123"), "role": "view"}]}
    json.dump({"cfg": st}, open(os.path.join(cfg, "motionwatch_settings.json"), "w"))
    os.makedirs(os.path.join(cfg, "gaesteseite"))                 # 19.12.2026: the stored votes of the old vote stay where they are
    STIMMEN = json.dumps([{"t": 1.0, "v": 2, "c": "alte Stimme"}])
    open(os.path.join(cfg, "gaesteseite", "stimmen.json"), "w", encoding="utf-8").write(STIMMEN)
    with socket.socket() as sk:
        sk.bind(("127.0.0.1", 0)); port = sk.getsockname()[1]
    env = dict(os.environ, MOTIONWATCH_HOME=os.path.join(tmp, "home"), NO_PROXY="127.0.0.1,localhost", no_proxy="127.0.0.1,localhost")
    for k in ("HTTPS_PROXY", "https_proxy", "HTTP_PROXY", "http_proxy"):
        env[k] = "http://127.0.0.1:9"
    logf = open(os.path.join(tmp, "log.txt"), "w")
    p = subprocess.Popen([sys.executable, datei, "--headless", "--demo", "--port", str(port), "--bind", "127.0.0.1", "--config", cfg, "--web-password", PW],
                         stdout=logf, stderr=subprocess.STDOUT, cwd=tmp, env=env)
    base = "http://127.0.0.1:%d" % port
    op = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def req(path, data=None, user="admin", pw=PW, ctype="application/json", auth=True):
        h = {"Content-Type": ctype, "Origin": base}
        if auth:
            h["Authorization"] = "Basic " + base64.b64encode((user + ":" + pw).encode()).decode()
        r = urllib.request.Request(base + path, data=data, headers=h, method="POST" if data is not None else "GET")
        try:
            with op.open(r, timeout=60) as x:
                return x.status, x.headers.get("Content-Type", ""), x.read()
        except urllib.error.HTTPError as e:
            return e.code, e.headers.get("Content-Type", ""), e.read()

    def js(r):
        try:
            return json.loads(r[2] or b"{}")
        except ValueError:
            return {}
    try:
        for _i in range(240):
            if p.poll() is not None:
                sys.exit("MoveEye beendet:\n" + open(os.path.join(tmp, "log.txt"), errors="replace").read()[-3000:])
            try:
                op.open(base + "/manifest.webmanifest", timeout=2); break
            except Exception:
                time.sleep(1)
        time.sleep(2)
        # which page
        h = req("/info/", auth=False)[2].decode()
        ok("window.MW2TX=" in h and 'id="lng2"' in h and 'id="gv' not in h and "/info/vote" not in h and "/info/?v=" not in h,
           "/info/ ohne Anmeldung: v2 (Sprachen), ohne Umschalter und Abstimmung")
        h1 = req("/info/?v=1", auth=False)[2].decode()
        ok("window.MW2TX=" in h1 and 'id="gv' not in h1, "/info/?v=1: wirkt nicht mehr – dieselbe Seite (v2)")
        ok("window.MW2TX=" in req("/info/?v=2", auth=False)[2].decode(), "/info/?v=2: v2")
        ok('id="pakete"' in h and 'id="anfrage"' in h and h.count('id="ask"') == 1 and "/info/ask" in h,
           "v2: Pakete und Anfrage-Formular (Senden an /info/ask)")
        ok("Diese Seite sammelt nichts über dich – ausser dem, was du selbst ins Anfrage-Formular schreibst." in h and "Abstimmung angibst" not in h,
           "Fusszeile v2 ohne Abstimmung")
        cs = [req("/info/vote", json.dumps({"v": 2}).encode(), auth=False)[0], req("/api/info_versionen")[0]]
        ok(all(c in (401, 404, 405) for c in cs), "/info/vote und /api/info_versionen ausgebaut %s" % cs)
        bad = [k for k in ("/video_feed", "/snapshot", "/api/state", "/api/gps", "gps_lat", "/stream") if k in h]
        ok(not bad, "v2 öffentlich ohne Live-Bild, Zustand oder Standort %s" % bad)
        # pictures: v2 examples are the new ones, own pictures apart
        t1 = req("/api/produktbilder/bild/tag?ver=1"); t2 = req("/api/produktbilder/bild/tag?ver=2")
        ok(t1[0] == 200 and t2[0] == 200 and t1[2] != t2[2] and t2[1].startswith("image/"), "Beispiel «tag»: v2 = neues Bild, v1 = bisheriges")
        st2 = js(req("/api/produktbilder?ver=2"))
        ok(st2.get("ver") == 2 and st2.get("has_v2") and st2.get("standard") == 2 and len(st2.get("slots", [])) == 9, "Bilder-Zustand v2 (9 Plätze, Standard 2)")
        c = req("/api/produktbilder?ver=2&action=set&slot=tag&pos=50", foto_jpeg(), ctype="application/octet-stream")[0]
        ok(c == 200 and os.path.isfile(os.path.join(cfg, "produktseite_v2", "tag.webp")) and not os.path.isdir(os.path.join(cfg, "produktseite")),
           "eigenes Foto für v2 in produktseite_v2/ (v1 unberührt)")
        h = req("/info/", auth=False)[2].decode()
        ok('src="/info/bild2/tag.webp?v=' in h and "/info/bild/tag" not in h, "eigenes Foto auf v2")
        ok(req("/info/bild2/tag.webp", auth=False)[0] == 200 and req("/info/bild/tag.webp", auth=False)[0] == 404, "/info/bild2/ öffentlich, v1 ohne")
        req("/api/produktbilder?ver=2&action=reset", json.dumps({"slot": "tag"}).encode())
        ok("/info/bild2/" not in req("/info/", auth=False)[2].decode(), "v2 «Zurück zum Beispiel»")
        # the enquiry form of v2: contact address (device only) and sending to /info/ask
        ok(js(req("/api/info", json.dumps({"mail": "anfrage-test@example.invalid"}).encode())).get("mail") == "anfrage-test@example.invalid", "Kontaktadresse gesetzt")
        h = req("/info/", auth=False)[2].decode()
        ok('id="ask-mail"' in h and "anfrage-test@example.invalid" in h, "v2 zeigt die Kontaktadresse beim Formular")
        r = req("/info/ask", json.dumps({"name": "Test", "topic": "Anfrage fertiges Gerät", "msg": "[Basis – Kopf + Wärmebild] Test-Anfrage"}).encode(), auth=False)
        ok(r[0] == 200 and any("Test-Anfrage" in m.get("msg", "") for m in js(req("/api/info")).get("msgs", [])), "Anfrage kommt beim Administrator an")
        if a.browser:
            browser(base, a.bilder, req)
        # the switch «Besucherseite: Version 1 verwenden» (Einstellungen › System & Updates › Entwickler, card Homepage)
        z = js(req("/api/zentral"))
        it = [x for c in z.get("cards", []) if c.get("id") == "homepage" for x in c.get("items", []) if x.get("key") == "info_standard"]
        ok(len(it) == 1 and it[0].get("value") is False and it[0].get("kind") == "bool" and it[0].get("label") == "Besucherseite: Version 1 verwenden"
           and [c.get("group") for c in z["cards"] if c.get("id") == "homepage"] == ["dev"], "Schalter in Entwickler › Homepage, ab Werk aus %s" % it)
        ok(req("/api/zentral", json.dumps({"key": "info_standard", "value": True}).encode(), user="gast", pw="gast-pw-123")[0] == 403
           and "window.MW2TX=" in req("/info/", auth=False)[2].decode(), "Gast «Nur ansehen» kann den Schalter nicht stellen")
        r = req("/api/zentral", json.dumps({"key": "info_standard", "value": True}).encode())
        h = req("/info/", auth=False)[2].decode()
        ok(r[0] == 200 and "window.MW2TX=" not in h and 'id="ask"' in h and "Interesse? Frag unverbindlich an." in h and 'id="gv' not in h,
           "Schalter an: /info/ zeigt Version 1 (ohne Abstimmung)")
        ok("window.MW2TX=" not in req("/info/?v=2", auth=False)[2].decode(), "Schalter an: auch «?v=2» zeigt Version 1")
        def gespeichert(want):                                # save_settings writes later (at most once every 15 s, 040)
            for _i in range(100):
                try:
                    if json.load(open(os.path.join(cfg, "motionwatch_settings.json"))).get("cfg", {}).get("info_standard") == want:
                        return True
                except ValueError:
                    pass
                time.sleep(0.25)
            return False
        ok(gespeichert(1), "gespeichert: info_standard 1")
        r = req("/api/zentral", json.dumps({"key": "info_standard", "value": False}).encode())
        ok(r[0] == 200 and "window.MW2TX=" in req("/info/", auth=False)[2].decode() and gespeichert(2), "Schalter aus: wieder Version 2 (info_standard 2)")
        ok(open(os.path.join(cfg, "gaesteseite", "stimmen.json"), encoding="utf-8").read() == STIMMEN, "alte Stimmen bleiben liegen (nicht gelöscht, nicht geändert)")
    finally:
        p.terminate()
        try:
            p.wait(20)
        except Exception:
            p.kill()
        shutil.rmtree(tmp, ignore_errors=True)
    print("\n%s" % ("ALLES OK" if not FEHLER else "%d FEHLER:\n  " % len(FEHLER) + "\n  ".join(FEHLER)))
    sys.exit(1 if FEHLER else 0)


# 639wl (4.96.0): long pages are folded at the first visit (Einstellungen, Morse, Blinki, Gästeseite) - this test needs their content visible
# 4.100.0 (Teil 639wm): dazu die Karten von «Mehr» (ab «Fragen & Assistenten») und «Werkzeuge» (section.kmc) – offen, damit die Zeilen antippbar sind
LK_AUF = ("addEventListener('DOMContentLoaded', () => { const f = () => document.querySelectorAll('section.kmc > details:not([open]), #ms-list details.lkm:not([open]), details[data-lk]:not([open]),"
          " details.lki:not([open]), details.bks-g:not([open])').forEach(d => { d.open = true; });"
          " f(); new MutationObserver(f).observe(document.body, {childList: true, subtree: true}); })")


if __name__ == "__main__":
    main()
