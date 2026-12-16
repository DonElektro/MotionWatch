#!/usr/bin/env python3
"""Test «Gästeseite in zwei Versionen» (Besitzer 13.12.2026; Teile 620, 620a, 639zzzze, 639zzzzea).

MoveEye (gebaute Datei, --demo --headless, eigener Daten-Ordner, Passwort, ein Benutzer «Nur ansehen») läuft auf 127.0.0.1:
  * /info/ zeigt ab Werk v2 (Sprachwahl, Wörterbuch), /info/?v=1 die bisherige Seite (Formular), /info/?v=2 wieder v2;
    der Administrator stellt den Standard um (Werkzeuge → Produktseite für Gäste, /api/info_versionen) – dann zeigt /info/ v1.
  * Bilder: die Beispiele von v2 sind die neuen Bilder (andere als in v1); ein eigenes Foto für v2 erscheint nur auf v2
    (/info/bild2/…), nie auf v1; «Zurück zum Beispiel».
  * Abstimmung: /info/vote ohne Anmeldung (v1 / v2 + Kommentar), falsche Wahl → 400, eine Stimme pro Gerät (4.86.1: zweite → 429, ändern mit «t»); gespeichert
    nur Zeit, Wahl, Kommentar (keine IP); Ergebnis nur für den Administrator (Gast «Nur ansehen» → 403, ohne Anmeldung → 401),
    die Gästeseite zeigt nie einen Kommentar; 🗑 löscht nur den Kommentar (die Stimme zählt weiter), «alle löschen».
  * --browser (Playwright, Handy 390 × 844 und PC 1280 × 900): v2 ohne JS-Fehler und ohne waagrechte Bildlaufleiste, «✕» da,
    5 Sprachen (Überschriften, Fenster «Technik», «Alle Funktionen», kein deutscher Text übrig), Umschalter v2 → v1 → v2,
    Abstimmung zugeklappt → aufklappen → abstimmen (bleibt offen), die Karte in Werkzeuge zeigt Zähler und Kommentar. --bilder ORDNER: Bildschirmfotos als JPG.
  * 4.85.1 Titelbild (Besitzer 13.12.2026: «da war am Anfang noch ein Bild, wo ich drauf tippen konnte. Wo ist das?»): der Hero
    «Hier wacht MoveEye.» ist sichtbar (Höhe > 200 px, Bild > 200 px, h1 sichtbar) – direkt /info/ und in der Hülle (Mehr → «Infoseite
    für Gäste», Rahmen ?fenster=1, 639zzzzx blendet sonst jeden <header> aus); Antippen geht (Mond 5× → Nordlicht, lang drücken auf
    die Kamera → Nachtsicht / IR); v1 in der Hülle behält ihre Leiste (Sprachen, header.bar).
  * 4.85.1 Breite (Besitzer 13.12.2026, iPad: «Ich möchte, dass du den Platz auf der Seite hier auch ausnutzt»): iPad quer 1180 × 820,
    hoch 820 × 1180 und PC 1280 × 900 – Kartenreihen ohne seitliches Scrollen, alle Karten ganz sichtbar, Inhalt ≥ 80 % der Breite;
    Handy 390 bleibt wie bisher (Reihen zum Wischen).
  * 4.85.1 Almanach in der Hülle (Besitzer 13.12.2026 «Ja»): Mehr → Almanach im Rahmen – die eigene Leiste bleibt (Suche, ☰, A+, ◐, 🔊),
    ohne eigenes ✕ und ohne «‹ Mehr» (die Hülle hat ihr ×); in einem Kapitel ist «‹ Zurück» da.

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
GV_H = {"de": "Welche Version gefällt dir besser?", "fr": "Quelle version préfères-tu ?", "it": "Quale versione ti piace di più?",
        "rm": "Tge versiun ta plascha meglier?", "en": "Which version do you like better?"}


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
                      if (s && p && !p.closest('script,style,#gv,#gv-top') && D[s] && D[s] !== s) out.push(s); }
                    document.querySelectorAll('template').forEach(t => { const w2 = document.createTreeWalker(t.content, 4); let m;
                      while ((m = w2.nextNode())) { const s = m.nodeValue.trim(), q = m.parentElement;   // .af: drawn anew when it opens
                        if (s && !(q && q.closest('.af,.af-n')) && D[s] && D[s] !== s) out.push(s); } });
                    return out.slice(0, 5); }""", L)
                ok(h2 == H2_WAS[L] and not left and pg.evaluate("document.documentElement.lang") == L,
                   "%s: Sprache %s – Überschrift «%s», kein deutscher Text übrig %s" % (dev, L, h2, left))
                ok(pg.locator("#gv-h").text_content().strip() == GV_H[L], "%s: Abstimmung (Kopfzeile) auf %s" % (dev, L))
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
            # switch v2 -> v1 -> v2
            pg.locator("#gv-ta").click(); pg.wait_for_load_state(); pg.wait_for_timeout(1000)
            ok("v=1" in pg.url and pg.locator("#ask").count() == 1 and pg.locator("#gv").count() == 1, "%s: Umschalter → v1 (Formular, Abstimmung)" % dev)
            for L, w in (("fr", "sauf ce que tu indiques librement"), ("it", "tranne ciò che indichi"), ("en", "except what you choose"), ("de", "ausser dem, was du freiwillig")):
                pg.locator('.langs button[data-lang="%s"]' % L).click(); pg.wait_for_timeout(150)
                ok(w in pg.locator("footer").inner_text(), "%s: v1 Fusszeile auf %s nennt die Abstimmung" % (dev, L))
            src1 = pg.evaluate("(document.getElementById('img-day')||{}).currentSrc||''")[:200]
            ok(src1 and src1 != src2, "%s: v1 zeigt ihre bisherigen Bilder (andere als v2)" % dev)
            pg.locator("#gv").scroll_into_view_if_needed(); pg.wait_for_timeout(300)
            ok(pg.locator("#gv-bd").is_hidden() and pg.locator("#gv-hd").get_attribute("aria-expanded") == "false" and pg.locator("#gv-sw").is_visible(),
               "%s: v1 – Abstimmung ab Werk zugeklappt, Umschalt-Link sichtbar" % dev)
            shot(pg, "v1_%s_abstimmung_zu" % dev)
            pg.locator("#gv-hd").click(); pg.wait_for_timeout(350)
            ok(pg.locator("#gv-bd").is_visible() and pg.locator("#gv-hd").get_attribute("aria-expanded") == "true", "%s: v1 – Kopfzeile klappt auf" % dev)
            shot(pg, "v1_%s_abstimmung" % dev)
            pg.locator("#gv-ta").click(); pg.wait_for_load_state(); pg.wait_for_timeout(800)
            ok("v=2" in pg.url and pg.locator("#lng2").count() == 1, "%s: Umschalter → zurück zu v2" % dev)
            ok(pg.locator("#pakete").count() == 1 and pg.locator('a[href="/info/?v=1#kontakt"]').count() == 1 and pg.locator('a[href="#pakete"]').count() >= 1,
               "%s: Pakete in v2 (4.86.1), «Anfrage senden» öffnet das Formular in v1" % dev)
            pg.locator("#gv").scroll_into_view_if_needed(); pg.wait_for_timeout(300)
            ok(pg.locator("#gv-bd").is_hidden() and pg.locator("#gv-hd").get_attribute("aria-expanded") == "false"
               and pg.locator("#gv-sw").is_visible() and pg.locator("#gv-h").is_visible(), "%s: v2 – Abstimmung ab Werk zugeklappt (nur Kopfzeile + Umschalt-Link)" % dev)
            shot(pg, "v2_%s_abstimmung_zu" % dev)
            pg.locator("#gv-hd").click(); pg.wait_for_timeout(350)
            ok(pg.locator("#gv-bd").is_visible() and pg.locator("#gv-hd").get_attribute("aria-expanded") == "true", "%s: v2 – Kopfzeile klappt auf" % dev)
            pg.locator("#gv-hd").click(); pg.wait_for_timeout(350)
            ok(pg.locator("#gv-bd").is_hidden(), "%s: v2 – und wieder zu" % dev)
            if dev == "handy":
                pg.locator("#gv-hd").click(); pg.wait_for_timeout(350)
                pg.locator('#gv .gv-b button[data-v="2"]').click()
                pg.fill("#gv-c", "Browser-Kommentar v2 gefällt"); pg.locator("#gv-go").click(); pg.wait_for_timeout(800)
                ok("Danke" in pg.locator("#gv-n").inner_text() and pg.locator("#gv-bd").is_visible(),
                   "%s: Abstimmung im Browser angekommen, Kasten bleibt offen (%s)" % (dev, pg.locator("#gv-n").inner_text()))
                ok(pg.locator("#gv-go").inner_text().strip() == "Stimme ändern", "%s: danach «Stimme ändern» (eine Stimme pro Gerät)" % dev)
                pg.locator('#gv .gv-b button[data-v="2"]').click(); pg.fill("#gv-c", "Browser-Kommentar v2 gefällt")
                pg.locator("#gv-go").click(); pg.wait_for_timeout(800)
                ok("geändert" in pg.locator("#gv-n").inner_text(), "%s: Stimme ändern – «%s» (keine zweite Stimme)" % (dev, pg.locator("#gv-n").inner_text()))
                shot(pg, "v2_%s_abstimmung" % dev)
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
                ok(not f.locator("#gv-top").is_visible() if f.locator("#gv-top").count() else True, "%s Hülle: Leiste «Version 1 / 2» ausgeblendet" % dev)
                f.locator("#gv").scroll_into_view_if_needed(); f.locator("#gv-sw").click(); pg.wait_for_timeout(2000)   # 4.86.1: in der Hülle ist die Leiste «Version 1 / 2» aus (Besitzer 13.12.2026) – Wechsel über die Abstimmung
                f1 = [x for x in pg.frames if "/info" in x.url]
                f1 = f1[0] if f1 else None
                bar = f1.evaluate("(() => { const h = document.querySelector('header.bar'); return h ? h.getBoundingClientRect().height : 0; })()") if f1 else 0
                ok(f1 is not None and "v=1" in f1.url and bar > 30 and f1.locator('.langs button[data-lang="fr"]').is_visible(),
                   "%s Hülle: v1 behält ihre Leiste mit den Sprachen (%s px)" % (dev, bar))
                if f1:
                    f1.evaluate("scrollTo(0, 0)"); pg.wait_for_timeout(300); shot(pg, "v1_%s_huelle_leiste" % dev)
            # the almanac in the window: its own bar stays, without its ✕ / «‹ Mehr»
            pg.goto(base + "/more"); pg.wait_for_selector('a.mi[href="/almanach"]'); pg.wait_for_timeout(1200)
            pg.evaluate("document.querySelectorAll('#g2-ov,#g2-spot,#g2-bub').forEach(e => e.remove())")
            pg.locator('a.mi[href="/almanach"]').scroll_into_view_if_needed(); pg.locator('a.mi[href="/almanach"]').click(); pg.wait_for_timeout(2500)
            fa = [x for x in pg.frames if "/almanach" in x.url and "fenster=1" in x.url]
            ok(len(fa) == 1, "%s Hülle: Almanach öffnet im Rahmen" % dev)
            if fa:
                fa = fa[0]; fa.wait_for_selector(".chp"); pg.wait_for_timeout(400)
                vis = {k: fa.locator(k).is_visible() for k in ("header", "#q", "#b-home", "#b-big", "#b-theme", "#b-read", "#b-x", "#b-back")}
                ok(fa.evaluate("document.documentElement.classList.contains('mw-fenster')") and all(vis[k] for k in ("header", "#q", "#b-home", "#b-big", "#b-theme", "#b-read"))
                   and not vis["#b-x"] and not vis["#b-back"], "%s Hülle: Almanach-Leiste da (Suche, ☰, A+, ◐, 🔊), ohne eigenes ✕ / «‹ Mehr» %s" % (dev, vis))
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
        pg.evaluate("typeof pick === 'function' && pick('info')"); pg.wait_for_selector("#gv-box h3", timeout=15000); pg.wait_for_timeout(600)
        txt = pg.locator("#gv-box").inner_text()
        ok("Browser-Kommentar v2 gefällt" in txt and pg.locator("#gv-std").count() == 1 and pg.locator("#gv-n2").count() == 1,
           "Werkzeuge: Karte mit Standard-Version, Zählern und Kommentar")
        pg.locator("#gv-box").scroll_into_view_if_needed(); shot(pg, "admin_werkzeuge_handy")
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
        ok("window.MW2TX=" in h and 'id="lng2"' in h and "var VER = 2" in h, "/info/ ohne Anmeldung: ab Werk v2 (Sprachen, Abstimmung)")
        h1 = req("/info/?v=1", auth=False)[2].decode()
        ok('id="ask"' in h1 and "window.MW2TX=" not in h1 and "var VER = 1" in h1 and 'id="gv-css"' in h1, "/info/?v=1: bisherige Seite mit Abstimmung")
        ok("var VER = 2" in req("/info/?v=2", auth=False)[2].decode(), "/info/?v=2: neue Seite")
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
        h = req("/info/", auth=False)[2].decode(); h1 = req("/info/?v=1", auth=False)[2].decode()
        ok('src="/info/bild2/tag.webp?v=' in h and "/info/bild2/" not in h1 and "/info/bild/tag" not in h1, "eigenes Foto nur auf v2")
        ok(req("/info/bild2/tag.webp", auth=False)[0] == 200 and req("/info/bild/tag.webp", auth=False)[0] == 404, "/info/bild2/ öffentlich, v1 ohne")
        req("/api/produktbilder?ver=2&action=reset", json.dumps({"slot": "tag"}).encode())
        ok("/info/bild2/" not in req("/info/", auth=False)[2].decode(), "v2 «Zurück zum Beispiel»")
        if a.browser:                                         # first: the browser votes once (the limit counts per device)
            browser(base, a.bilder, req)
            s = js(req("/api/info_versionen"))
            ok(s.get("counts", {}).get("2") == 1 and s["comments"][0]["c"] == "Browser-Kommentar v2 gefällt", "Stimme aus dem Browser beim Administrator")
        nb = 1 if a.browser else 0
        # vote
        if nb:                                                # 4.86.1: one vote per device - the browser has voted (same IP)
            t0 = (js(req("/api/info_versionen")).get("comments") or [{}])[0].get("t")
        else:
            r0 = req("/info/vote", json.dumps({"v": 1, "c": ""}).encode(), auth=False)
            t0 = js(r0).get("t")
            ok(r0[0] == 200 and t0, "Abstimmen ohne Anmeldung (Antwort mit «t» zum Ändern)")
        r = [req("/info/vote", json.dumps({"v": 2}).encode(), auth=False)[0], req("/info/vote", json.dumps({"v": 5}).encode(), auth=False)[0]]
        ok(r == [429, 400], "eine Stimme pro Gerät: zweite neue Stimme → 429, falsche Wahl → 400 (%s)" % r)
        rc = req("/info/vote", json.dumps({"v": 2, "c": "Neue Seite ist <b>schöner</b>", "t": t0}).encode(), auth=False)
        ok(rc[0] == 200 and js(rc).get("changed") and js(rc).get("t") == t0, "die eigene Stimme ändern (mit «t»): dieselbe Stimme, neue Wahl")
        raw = open(os.path.join(cfg, "gaesteseite", "stimmen.json"), encoding="utf-8").read()
        ok("127.0.0.1" not in raw and '"ip"' not in raw and "<b>" not in raw and all(set(x) == {"t", "v", "c"} for x in json.loads(raw)),
           "gespeichert nur Zeit, Wahl, Kommentar (keine IP, kein HTML)")
        s = js(req("/api/info_versionen"))
        ok(s.get("counts") == {"1": 0, "2": 1} and s.get("total") == 1 and [x["c"] for x in s.get("comments", [])][0] == "Neue Seite ist bschöner/b", "Administrator sieht Zähler und Kommentar")
        ok(req("/api/info_versionen", user="gast", pw="gast-pw-123")[0] == 403 and req("/api/info_versionen", auth=False)[0] == 401, "Gast «Nur ansehen» 403, ohne Anmeldung 401")
        ok(req("/api/info_versionen", json.dumps({"action": "clear"}).encode(), user="gast", pw="gast-pw-123")[0] == 403, "Gast kann nicht löschen")
        ok("schöner" not in req("/info/", auth=False)[2].decode() and "schöner" not in req("/info/?v=1", auth=False)[2].decode(), "Gästeseiten zeigen keinen Kommentar")
        # standard
        s = js(req("/api/info_versionen", json.dumps({"action": "standard", "v": 1}).encode()))
        ok(s.get("standard") == 1 and "var VER = 1" in req("/info/", auth=False)[2].decode(), "Standard auf v1 → /info/ zeigt v1")
        s = js(req("/api/info_versionen", json.dumps({"action": "standard", "v": 2}).encode()))
        ok(s.get("standard") == 2 and "var VER = 2" in req("/info/", auth=False)[2].decode(), "Standard zurück auf v2")
        set_ = json.load(open(os.path.join(cfg, "motionwatch_settings.json")))
        ok(set_.get("cfg", {}).get("info_standard") == 2, "Standard gespeichert")
        s0 = js(req("/api/info_versionen")); t = (s0.get("comments") or [{}])[0].get("t")
        ok(t is not None, "ein Kommentar zum Löschen da")
        if t:
            s1 = js(req("/api/info_versionen", json.dumps({"action": "uncomment", "t": t}).encode()))
            ok(s1.get("total") == s0["total"] and s1.get("counts") == s0["counts"] and len(s1.get("comments", [])) == len(s0["comments"]) - 1,
               "🗑 löscht nur den Kommentar, die Stimme zählt weiter")
        ok(req("/api/info_versionen", json.dumps({"action": "uncomment", "t": t or 1}).encode(), user="gast", pw="gast-pw-123")[0] == 403,
           "Gast kann keinen Kommentar löschen")
        ok("ausser dem, was du freiwillig bei der Abstimmung angibst" in req("/info/", auth=False)[2].decode(), "Fusszeile v2 nennt die Abstimmung")
        h1 = req("/info/?v=1", auth=False)[2].decode()
        ok(all(x in h1 for x in ("Diese Seite sammelt nichts über dich – ausser dem, was du freiwillig bei der Abstimmung angibst (ohne Name, ohne IP). Nur die gewählte Sprache",
                                 "except what you choose to give in the vote (no name, no IP). Only", "sauf ce que tu indiques librement lors du vote (sans nom, sans IP). Seule",
                                 "tranne ciò che indichi liberamente nella votazione (senza nome, senza IP). Solo")),
           "Fusszeile v1 nennt die Abstimmung (de, en, fr, it), der Satz zur Sprache bleibt")
        ok(js(req("/api/info_versionen", json.dumps({"action": "clear"}).encode())).get("total") == 0, "alle Stimmen löschen")
        log = open(os.path.join(cfg, "motionwatch.log"), errors="replace").read() if os.path.isfile(os.path.join(cfg, "motionwatch.log")) else ""
        ok("schöner" not in log and "Browser-Kommentar" not in log, "kein Kommentar im Protokoll")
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
