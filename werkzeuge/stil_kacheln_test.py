#!/usr/bin/env python3
"""Test Stil «Kacheln» der Webseite (Teil 639zzzzzzzzzzzzzv, Besitzer 25.12.2026, Vorlage F; Paket 1: Hauptseiten mit Reitern).

Startet MoveEye ohne Fenster mit der Demo (wie werkzeuge/durchklicken.py) und prüft mit Playwright:
  1. ohne Browser: Regeln und Symbole von «Kacheln» einmal in den Hauptseiten, Klasse im <head>, jede Regel nur unter
     html.mw-apple.mw-kacheln, keine Unschärfe und nichts Durchsichtiges in den Regeln
  2. Karte «Stil»: drei Knöpfe Klassisch / Liste / Kacheln in fünf Sprachen; «Kacheln» antippen: die Seite wechselt sofort (beide
     Klassen), der Wert «kacheln» geht an den Pi und gilt für ein anderes Gerät; zurück auf «Liste» und «Klassisch»
  3. Menü «Mehr» (Handy 390 px, dunkel und hell): dieselben Punkte in derselben Reihenfolge wie in «Klassisch»; Felder in zwei
     Spalten, rund (22 px), deckend, mindestens 44 px; an jedem Symbol-Platz ein Linien-Symbol (kein Emoji bleibt stehen);
     Unterzeile höchstens zwei Zeilen und nie abgeschnitten (gemessen: scrollHeight / clientHeight; Handy 390 und 360 px, fünf Sprachen,
     Mehr / Kameras / Sim), der lange Text als Tipp (title) und weiter in der Seite; bei ungerader Zahl füllt das letzte
     Feld die Zeile (keine Lücke); Kopf ohne Unschärfe; alle Gruppen aufgeklappt
  4. Einstellungen: alle Bereiche mit Linien-Symbol; deutsche Titel auch, wenn die Seite ihre späten Skripte erst nach den
     Einstellungen bekommt (25.12.2026: «Window to the past», «Detection profile» blieben englisch); Fenster «Zeitraffer»: Schalter als Felder in zwei Spalten, ein einzelner
     letzter Schalter über die ganze Breite, antippen schaltet um, genau ein sichtbares ✕
  5. Kontrast am gerenderten Bild (WCAG, schlechtester Bildpunkt unter jedem Text) mindestens 4,5 : 1 auf «Mehr», «Einstellungen»
     und im Fenster «Zeitraffer», dunkel und hell (ausgeschaltete Knöpfe zählen nicht)
  6. alle Hauptseiten × Handy 390 / iPad 820: Klassen, kein seitliches Scrollen, keine JavaScript-Fehler, kein Symbol-Platz mit
     Emoji; iPad: drei Spalten, PC 1280: vier Spalten
  7. mit --teil unterseiten: Unterseiten (Teil 639zzzzzzzzzzzzzvb, Paket 2): jede Unterseite mit beiden Klassen, Regeln einmal, Linien-Symbol an jedem Symbol-Platz mit
     Zeichnung, Weg hinaus sichtbar, kein seitliches Scrollen, Kontrast mindestens 4,5 (Handy dunkel und hell, iPad dunkel), Titel und Knöpfe mit
     demselben Text wie in «Klassisch»; Menüs aus Zeilen als Felder ohne Lücke; ein Knopf, den ein Skript neu beschriftet, bekommt sein Symbol
     wieder und behält seinen Text; Wechsel des Stils in einem anderen Reiter; Seiten ohne «Liste» bleiben bei «Liste» klassisch; Live ohne
  8. «Liste» und «Klassisch» bleiben: ohne die Klasse mw-kacheln greift keine Regel von «Kacheln» (Felder wieder Zeilen)

  python3 werkzeuge/stil_kacheln_test.py [--datei X.py] [--bilder ORDNER] [--teil unterseiten]
"""
import argparse
import glob
import io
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
TOURS = '["live","protect","history","settings","sim","more","cams","tools","play"]'
SEITEN = ["/more", "/tools", "/settings", "/cams", "/protect", "/zones", "/recordings", "/timeline", "/diary", "/messages", "/log", "/sim", "/fav", "/"]
UNTER = ["/tausch", "/karte", "/wetter", "/radio", "/claude", "/build", "/help", "/play", "/protect/warum", "/settings/verbindung", "/blinki", "/blinki/steuern", "/claude/kosten", "/vorlesen",
         "/startbilder", "/folge", "/place", "/nacht", "/wandern", "/wandern/video", "/tausch/tresor", "/tausch/packlisten", "/tausch/versteck", "/tausch/geheim", "/morse",
         "/morse/funk", "/servo", "/thermal_align", "/gopro", "/qr", "/karten", "/homepage", "/hp-selbst", "/hp", "/vnc", "/terminal", "/produktbilder", "/sim/trailer",
         "/sim/vorfuehrung", "/party", "/hilfe/fehler/", "/almanach/"]
OHNE_LISTE = ["/help", "/protect/warum", "/sim/vorfuehrung", "/hilfe/fehler/"]          # (these pages do not know «Liste»: there they look like «Klassisch»)
TEXTE = {"de": ("Stil", "Klassisch", "Liste", "Kacheln"), "en": ("Style", "Classic", "List", "Tiles"), "fr": ("Style", "Classique", "Liste", "Tuiles"),
         "it": ("Stile", "Classico", "Elenco", "Riquadri"), "rm": ("Stil", "Classic", "Glista", "Quadrels")}


def pruef(ok, text):
    print("  %s %s" % ("ok    " if ok else "FEHLER", text), flush=True)
    if not ok:
        FEHLER.append(text)


def oeffner(base):
    pw = urllib.request.HTTPPasswordMgrWithDefaultRealm()
    pw.add_password(None, base, "admin", dk.PASSWORT)
    return urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPBasicAuthHandler(pw))


def holen(base, pfad):
    return oeffner(base).open(base + pfad, timeout=30).read().decode("utf-8", "replace")


def setzen(base, **werte):
    """the values on the Pi (like a tap on another device): every page copies them into the browser"""
    rq = urllib.request.Request(base + "/api/ui", data=json.dumps({"set": werte}).encode(), headers={"Content-Type": "application/json"})
    oeffner(base).open(rq, timeout=30).read()


def einschalten(base, key):
    """29.12.2026 (moveeye-1): a topic that is off shows only its main switch - the fields of its window need it on"""
    rq = urllib.request.Request(base + "/api/set", data=json.dumps({"key": key, "value": True, "lang": "de"}).encode(), headers={"Content-Type": "application/json"})
    oeffner(base).open(rq, timeout=30).read()


PUNKTE = """() => [...document.querySelectorAll('main .mgl > .mi')].map(m => (m.getAttribute('href') || m.id || m.dataset.ms || '') + ' | ' +
  ((m.querySelector('b') || {}).textContent || '').trim() + ' | ' + ((m.querySelector('small') || {}).textContent || '').trim() + (m.hidden ? ' | versteckt' : ''))"""
ZUSTAND = """() => { const D = document.documentElement, vis = e => e.getClientRects().length > 0;
  const slots = [...document.querySelectorAll('.mi > i, .mi > div > i, .mi > i > .ie, .gi > .ie, #ms-bar > .fx-ic, .fx-bar > .fx-ic, .fx-ic > .ie')].filter(vis)
    .filter(e => !(e.children.length && !e.dataset.ks));
  const hd = document.querySelector('header'), hc = hd ? getComputedStyle(hd) : null;
  return {apple: D.classList.contains('mw-apple'), kacheln: D.classList.contains('mw-kacheln'), breit: D.scrollWidth - innerWidth,
    emoji: slots.filter(e => !e.dataset.ks && e.textContent.trim()).map(e => e.textContent.trim() + ' ' + ((e.closest('.mi, summary') || {}).textContent || '').trim().slice(0, 24)),
    sym: slots.filter(e => e.dataset.ks).length,
    symklein: slots.filter(e => e.dataset.ks).filter(e => { const b = getComputedStyle(e, '::before'); return parseFloat(getComputedStyle(e).fontSize) !== 0 || parseFloat(b.width) < 18 || !/url\\(/.test(b.maskImage || b.webkitMaskImage || ''); }).length,
    kopf: hc ? [hc.backdropFilter || hc.webkitBackdropFilter || 'none', hc.backgroundColor] : null,
    titel: (document.querySelector('.ap-lt') || {}).textContent || ''}; }"""
FELDER = """() => { const out = [];
  document.querySelectorAll('main .mgl').forEach(g => { if (!g.getClientRects().length) return; const c = getComputedStyle(g);
    const cols = c.display === 'grid' ? c.gridTemplateColumns.split(' ').length : 0, gr = g.getBoundingClientRect();
    const F = [...g.children].filter(m => !m.hidden && m.getClientRects().length && m.matches('a.mi, button.mi'));
    const R = F.map(m => { const r = m.getBoundingClientRect(), s = getComputedStyle(m), sm = m.querySelector('small'), b = m.querySelector('b');
      const lh = sm ? parseFloat(getComputedStyle(sm, sm.dataset.kurz && getComputedStyle(sm).fontSize === '0px' ? '::before' : null).lineHeight) : 0, ar = m.querySelector('.ar');
      return {name: b ? b.textContent.trim() : '', w: Math.round(r.width), h: Math.round(r.height), x: Math.round(r.left - gr.left), y: Math.round(r.top - gr.top),
        rund: s.borderTopLeftRadius, bg: s.backgroundColor, zeilen: sm && lh ? Math.round(sm.getBoundingClientRect().height / lh * 10) / 10 : 0,
        ganz: sm ? sm.textContent.trim() : '', kurz: sm ? sm.dataset.kurz || '' : '', id: m.id || m.dataset.ms || '', tipp: sm ? sm.title : '', gekuerzt: sm ? sm.scrollHeight > sm.clientHeight + 1 : false,
        nameganz: b ? b.scrollWidth <= b.clientWidth + 1 && b.scrollHeight <= b.clientHeight + 1 : true,
        pfeil: !!ar && ar.getClientRects().length > 0, breit: m.classList.contains('k-breit')}; });
    // a gap = a row of fields that does not reach the right edge of the grid
    const zeilen = {}; R.forEach(f => { zeilen[f.y] = Math.max(zeilen[f.y] || 0, f.x + f.w); });
    out.push({cols, breite: Math.round(gr.width), felder: R, luecke: Object.values(zeilen).filter(v => v < gr.width - 3).length, bg: c.backgroundColor}); });
  return out; }"""
# every lower line of a field that is cut (the long text put in on purpose must be found: the measuring itself is checked)
SCHNITT = """(probe) => { const S = [...document.querySelectorAll('main .mgl > :is(a.mi, button.mi) small')].filter(s => s.getClientRects().length && getComputedStyle(s.closest('.mgl')).display === 'grid');
  const cut = s => s.scrollHeight > s.clientHeight + 1 || s.scrollWidth > s.clientWidth + 1;
  if (probe) { const s = S.find(x => x.dataset.kurz); if (!s) return null; const v = s.dataset.kurz; s.dataset.kurz = s.textContent + ' ' + s.textContent; const r = cut(s); s.dataset.kurz = v; return r; }
  return {n: S.length, ab: S.filter(cut).map(s => (s.closest('.mi').querySelector('b') || {}).textContent + ': ' + (s.dataset.kurz || s.textContent.trim())),
    kurz: S.filter(s => s.dataset.kurz).map(s => [s.closest('.mi').id || s.closest('.mi').dataset.ms, s.dataset.kurz])}; }"""
TITEL = """() => [...document.querySelectorAll('#ms-list .lks, #ms-list .mi b, #settings summary .sn')].map(e => e.textContent.trim()).filter(x => /Window to the past|Detection profile/.test(x))"""
FENSTER = """() => { const P = document.getElementById('ms-page'); if (!P || !P.getClientRects().length) return null;
  const B = [...P.querySelectorAll('.blk')].filter(b => b.getClientRects().length), b = B[0]; if (!b) return {blk: 0};
  const T = [...b.children].filter(e => e.matches('label.row.tg') && e.getClientRects().length), gr = b.getBoundingClientRect();
  const x = [...document.querySelectorAll('.fx-win .fx-x, #ms-bar .fx-x')].filter(e => e.getClientRects().length && getComputedStyle(e).visibility !== 'hidden');
  const ic = document.querySelector('#ms-bar > .fx-ic[data-ks], #ms-bar > .fx-ic > [data-ks]');
  return {blk: B.length, cols: getComputedStyle(b).gridTemplateColumns.split(' ').length, breite: Math.round(gr.width),
    schalter: T.map(t => { const r = t.getBoundingClientRect(), s = getComputedStyle(t); return [Math.round(r.width), Math.round(r.height), s.borderTopLeftRadius, s.backgroundColor, t.querySelector('input').checked, t.classList.contains('k-breit')]; }),
    regler: [...b.children].filter(e => e.matches('div.sl') && e.getClientRects().length).map(e => [Math.round(e.getBoundingClientRect().width), getComputedStyle(e).borderTopLeftRadius]),
    x: x.length, sym: !!(ic && ic.dataset.ks), seite: document.documentElement.scrollWidth - innerWidth}; }"""
TEXT_JS = """() => { const o = []; const w = document.createTreeWalker(document.body, 4);
  const tops = [...document.querySelectorAll('.fx-win')].filter(e => e.getClientRects().length), top = tops[tops.length - 1];
  while (w.nextNode()) { const n = w.currentNode; if (!n.textContent.trim()) continue; const e = n.parentElement;
    if (e.closest('script,style,svg,option,[data-ks],.ks-t,:disabled,[aria-disabled=true]') || (top && !top.contains(e))) continue;
    if (!e.checkVisibility()) continue; const c = getComputedStyle(e); if (c.visibility === 'hidden' || (parseFloat(c.fontSize) < 2 && !e.dataset.kurz)) continue;
    if (e.dataset.kurz && parseFloat(c.fontSize) < 2) { const b = e.getBoundingClientRect();              // (the short line of a field is drawn by ::before)
      if (b.top >= 0 && b.bottom <= innerHeight && b.width > 2 && e.contains(document.elementFromPoint(b.x + 5, b.y + b.height / 2))) o.push([e.dataset.kurz, getComputedStyle(e, '::before').color, [b.x, b.y, b.width, b.height], 1]); continue; }
    if (/^\\p{Extended_Pictographic}\\uFE0F?$/u.test(n.textContent.trim())) continue;          // (an emoji has its own colours)
    const r = document.createRange(); r.selectNodeContents(n);
    for (const b of r.getClientRects()) { if (b.width < 3 || b.height < 3 || b.top < 0 || b.bottom > innerHeight || b.left < 0 || b.right > innerWidth) continue;
      if ([.5, .05, .95].some(f => { const h = document.elementFromPoint(b.x + b.width * f, b.y + b.height / 2); return !h || !(h === e || e.contains(h) || h.contains(e)); })) continue;   // (covered, also partly by a floating button)
      let op = 1; for (let x = e; x; x = x.parentElement) op *= parseFloat(getComputedStyle(x).opacity);
      if (op < .05) continue;                                          // (faded out: not shown)
      o.push([n.textContent.trim().slice(0, 30), c.color, [b.x, b.y, b.width, b.height], op]); } }
  return o; }"""


UNTER_JS = """() => { const D = document.documentElement, vis = e => e.checkVisibility() && getComputedStyle(e).visibility !== 'hidden';
  const slots = [...document.querySelectorAll('.u-ic, .u-e, #vk .ic, main.app .rw > .ic')].filter(e => vis(e) && !e.children.length && /\\p{Extended_Pictographic}/u.test(e.textContent));
  const weg = [...document.querySelectorAll('a, button')].filter(vis).some(e => /^(×|✕|‹|←|Zurück)/.test(e.textContent.trim())) || [...document.querySelectorAll('header nav.nav')].some(vis);
  return {klassen: [D.classList.contains('mw-apple'), D.classList.contains('mw-kacheln')], css: document.querySelectorAll('#ku-css').length, js: !!window.MWKU, breit: D.scrollWidth - innerWidth,
    offen: slots.filter(e => !e.dataset.ks).map(e => e.textContent.trim()), sym: document.querySelectorAll('[data-ks], .ks-t').length, weg,
    falsch: [...document.querySelectorAll('.ks-t')].filter(e => e.textContent !== e.dataset.kt).length,
    unscharf: [...document.querySelectorAll('header, main, .u-bl, .card')].filter(e => (getComputedStyle(e).backdropFilter || 'none') !== 'none').length,
    luecke: [...document.querySelectorAll('.k-felder')].filter(vis).filter(g => { const V = [...g.children].filter(vis), l = V[V.length - 1]; return l && l.getBoundingClientRect().right < g.getBoundingClientRect().right - 3; }).length,
    felder: document.querySelectorAll('.k-felder').length}; }"""
# (#g-open, Bauen «Offene Punkte»: steht je nach Ladezeit der Liste da oder nicht, in jedem Stil)
WORTE_JS = """() => [...document.querySelectorAll('main :is(h1, h2, h3, button, summary, a.btn, .u-row, .u-tile)')].filter(e => e.checkVisibility() && !e.matches('.ap-lt') && !e.closest('#gd-card') && e.id !== 'g-open')
  .map(e => e.textContent.replace(/\\s+/g, ' ').replace(/[0-9]+/g, '#').trim())"""


def kontrast(pg):
    """[(Verhältnis, Text)] sorted: the text is hidden, under every text the worst pixel counts (WCAG 2.x)"""
    import numpy as np
    from PIL import Image

    def lum(c):
        c = np.asarray(c, float) / 255
        return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4) @ np.array([.2126, .7152, .0722])
    T = pg.evaluate(TEXT_JS)
    pg.evaluate("() => { const s = document.createElement('style'); s.id = 'kx'; s.textContent = '*,*::before,*::after{color:transparent!important;"
                "-webkit-text-fill-color:transparent!important;transition:none!important;caret-color:transparent!important}'; document.head.append(s); }")
    pg.wait_for_timeout(300)
    im = np.array(Image.open(io.BytesIO(pg.screenshot())).convert("RGB"))
    pg.evaluate("() => document.getElementById('kx').remove()")
    R = []
    for t, c, (x, y, w, h), op in T:
        v = [float(z) for z in re.findall(r"[\d.]+", c)]
        f, a = v[:3], (v[3] if len(v) > 3 else 1) * op
        B = im[int(y):int(y + h) + 1, int(x):int(x + w) + 1].reshape(-1, 3)
        if not len(B):
            continue
        F = np.array(f) * a + B * (1 - a)
        l1, l2 = lum(F), lum(B)
        R.append((round(float(((np.maximum(l1, l2) + .05) / (np.minimum(l1, l2) + .05)).min()), 2), t))
    return sorted(set(R))


# the fields of a sub-page: texts that are cut or stick out of their field, and the colours of the line symbols in fields and rows
# (probe: a much longer text in the first field must be found - the measuring itself is checked)
FELD_U = """(probe) => { const vis = e => e.checkVisibility() && getComputedStyle(e).visibility !== 'hidden';
  const K = [...document.querySelectorAll('.u-tile, .k-felder > *, main .mgl > .mi')].filter(vis);
  const ab = () => { const o = []; K.forEach(k => [k, ...k.querySelectorAll('*')].forEach(e => { if (!vis(e) || e.closest('svg, select, [data-ks], .ks-t')) return;
    if (![...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) return; const c = getComputedStyle(e);
    const zu = /hidden|clip/.test(c.overflowX + c.overflowY) && (e.scrollHeight > e.clientHeight + 1 || e.scrollWidth > e.clientWidth + 1);
    const r = document.createRange(); r.selectNodeContents(e); const a = r.getBoundingClientRect(), b = k.getBoundingClientRect();
    if (zu || (a.width > 0 && (a.right > b.right + 1 || a.bottom > b.bottom + 1))) o.push(e.textContent.trim().slice(0, 60)); })); return o; };
  if (probe) { const t = K.map(k => k.querySelector('.u-t, b')).find(Boolean); if (!t) return null; const h = t.innerHTML; t.textContent = 'Donaudampfschifffahrtsgesellschaftskapitaensmuetzen'; t.style.cssText = 'white-space:nowrap;overflow:hidden';
    const r = ab().length > 0; t.innerHTML = h; t.style.cssText = ''; return r; }
  const soll = document.createElement('i'); soll.style.color = 'var(--k-sym-farbe)'; document.body.append(soll); const f = getComputedStyle(soll).color; soll.remove();
  const sym = [...document.querySelectorAll('.u-tile > [data-ks], .u-row > .u-ic[data-ks]')].filter(vis).filter(e => !e.closest('[aria-pressed=true], .red, :disabled'));
  // lower lines of more than two lines (owner 25.12.2026: at most two)
  const lang = K.map(k => k.querySelector('small, .u-v')).filter(s => s && vis(s) && (s.dataset.kurz || s.textContent.trim())).filter(s => {
    const lh = parseFloat(getComputedStyle(s, s.dataset.kurz ? '::before' : null).lineHeight); return !(lh > 0) || s.getBoundingClientRect().height > lh * 2.4 || s.scrollWidth > s.clientWidth + 1; }).map(s => s.dataset.kurz || s.textContent.trim());
  return {n: K.length, ab: ab().concat(lang.map(x => 'mehr als 2 Zeilen: ' + x)), sym: sym.length, farbe: sym.filter(e => getComputedStyle(e, '::before').backgroundColor !== f || parseFloat(getComputedStyle(e).opacity) < 1)
    .map(e => (e.closest('.u-tile, .u-row').textContent || '').trim().slice(0, 24) + ' ' + getComputedStyle(e, '::before').backgroundColor)}; }"""


def unterseiten(base, kontext, laden):
    """part 7: the sub-pages (own run: --teil unterseiten)"""
    print("7. Unterseiten")
    for u in UNTER + ["/more", "/settings"]:
        h = holen(base, u)
        pruef(h.count('id="ku-css"') == 1 and h.count('id="ku-js"') == 1 and h.count('id="st-css"') == 1, u + ": Regeln und Skript der Unterseiten einmal")
    pruef('id="ku-js"' not in holen(base, "/"), "Live: ohne die Regeln der Unterseiten")
    worte = {}
    setzen(base, **{"mw-stil": "classic", "mw-lang": "de", "mw-theme": "dark"})
    ctx, pg, fe = kontext()
    for u in UNTER:
        laden(pg, u, 1.6); worte[u] = pg.evaluate(WORTE_JS); z = pg.evaluate(UNTER_JS)
        pruef(z["klassen"] == [False, False] and z["sym"] == 0, "Klassisch %s: keine Klasse, kein Linien-Symbol" % u)
    ctx.close()
    setzen(base, **{"mw-stil": "apple"})
    ctx, pg, fe = kontext()
    for u in OHNE_LISTE + ["/tausch", "/almanach/", "/tausch/versteck", "/party"]:
        laden(pg, u, 1.4); z = pg.evaluate(UNTER_JS)
        pruef(z["klassen"] == [u not in OHNE_LISTE, False] and z["sym"] == 0, "Liste %s: %s wie bisher, kein Linien-Symbol" % (u, "klassisch" if u in OHNE_LISTE else "«Liste»"))
    ctx.close()
    setzen(base, **{"mw-stil": "kacheln"})
    mit_feldern = []
    for n, w, h, hell in (("dunkel", 390, 1500, False), ("hell", 390, 1500, True), ("iPad", 820, 1180, False)):
        setzen(base, **{"mw-theme": "light" if hell else "dark"})
        ctx, pg, fe = kontext(w, h, hell=hell)
        for u in UNTER:
            fe.clear(); laden(pg, u, 1.8); z = pg.evaluate(UNTER_JS); t = "%s %s" % (n, u)
            pruef(z["klassen"] == [True, True] and z["js"] and z["breit"] <= 1 and z["weg"] and not fe and not z["unscharf"], t + ": Klassen, Weg hinaus, kein seitliches Scrollen (%s px), keine Unschärfe, keine JavaScript-Fehler %s" % (z["breit"], fe[:2]))
            pruef(not z["offen"] and not z["falsch"] and not z["luecke"], t + ": %d Linien-Symbole, kein Emoji am Symbol-Platz %s, Felder ohne Lücke" % (z["sym"], z["offen"][:4]))
            if n == "dunkel":
                neu = pg.evaluate(WORTE_JS); weg_ = [x for x in worte[u] if x not in neu]
                if weg_:                                   # (a page that is still loading: once more)
                    pg.wait_for_timeout(2500); neu = pg.evaluate(WORTE_JS); weg_ = [x for x in worte[u] if x not in neu]
                pruef(not weg_ and (len(neu) > 0 or not worte[u]), t + ": dieselben Titel, Zeilen und Knöpfe wie «Klassisch» (%d) %s" % (len(neu), weg_[:3]))
            q = pg.evaluate(FELD_U, False)
            pruef(not q["farbe"], t + ": %d Symbole in Feldern und Zeilen, alle in derselben Farbe %s" % (q["sym"], q["farbe"][:3]))
            if n == "dunkel" and q["n"]:
                mit_feldern.append(u)
            K = kontrast(pg)
            pruef(len(K) > 3 and K[0][0] >= 4.5, t + ": Kontrast mindestens 4,5 (%d Texte, kleinster %s)" % (len(K), K[:3]))
        ctx.close()
    setzen(base, **{"mw-theme": "dark"})
    pruef(len(mit_feldern) >= 8, "%d Unterseiten mit Feldern: %s" % (len(mit_feldern), " ".join(mit_feldern)))
    for L in TEXTE:                                            # nothing cut: five languages, 390 and 360 px (owner 25.12.2026)
        setzen(base, **{"mw-lang": L})
        ctx, pg, fe = kontext(lang=L); probe = False
        for u in mit_feldern:
            laden(pg, u, 1.4); ab = []
            for w in (390, 360):
                pg.set_viewport_size({"width": w, "height": 844}); pg.wait_for_timeout(300)
                ab += ["%d px: %s" % (w, x) for x in pg.evaluate(FELD_U, False)["ab"]]
            pruef(not ab, "%s %s: kein Text in den Feldern abgeschnitten, untere Zeile höchstens zweizeilig %s" % (L, u, ab[:4]))
            probe = probe or pg.evaluate(FELD_U, True) is True
        pruef(probe, "%s: Gegenprobe – ein zu langer Text wird erkannt" % L)
        ctx.close()
    setzen(base, **{"mw-lang": "de"})
    ctx, pg, fe = kontext()
    laden(pg, "/morse")
    z = pg.evaluate(UNTER_JS)
    pruef(z["felder"] >= 1, "Morse: ein Menü aus Zeilen erscheint als Felder (%d)" % z["felder"])
    q = pg.evaluate("""async () => { const b = document.createElement('button'), P = () => new Promise(r => setTimeout(r, 80)), o = []; b.textContent = '📋 Kopieren'; document.querySelector('main').append(b);
      for (const t of ['', '🔎 Suchen', 'Fertig']) { if (t) b.textContent = t; await P(); o.push([b.textContent, b.querySelectorAll('.ks-t').length]); } b.remove(); return o; }""")
    pruef(q == [["📋 Kopieren", 1], ["🔎 Suchen", 1], ["Fertig", 0]], "ein neu beschrifteter Knopf: Symbol folgt, der Text bleibt %s" % q)
    p2 = ctx.new_page(); p2.goto(base + "/hilfe/fehler/", wait_until="domcontentloaded")
    for v, soll in (("apple", [True, False]), ("classic", [False, False]), ("kacheln", [True, True])):
        p2.evaluate("v => localStorage.setItem('mw-stil', v)", v); pg.wait_for_timeout(500); z = pg.evaluate(UNTER_JS)
        pruef(z["klassen"] == soll and (z["sym"] > 0) == (v == "kacheln"), "Stil in einem anderen Reiter auf %s: die offene Unterseite folgt (%s, %d Symbole)" % (v, z["klassen"], z["sym"]))
    ctx.close()


def schluss():
    print("\n%s" % ("ALLES GRÜN" if not FEHLER else "%d FEHLER:\n  - " % len(FEHLER) + "\n  - ".join(FEHLER)))
    sys.exit(1 if FEHLER else 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--bilder", default="", help="Ordner für Bilder «Mehr» und «Einstellungen» (dunkel / hell, 390 px)")
    ap.add_argument("--teil", default="", choices=["", "unterseiten"], help="unterseiten = nur Teil 7 (eigene Zeile im CI); leer = Teile 1 bis 6 und 8")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or os.environ.get("MW") or max(glob.glob(os.path.join(REPO, "webcam_bewegung_*_*_*.py")),
                            key=lambda p: [int(x) for x in re.findall(r"(\d+)_(\d+)_(\d+)\.py$", p)[0]]))
    print("Stil «Kacheln»: %s" % os.path.basename(datei), flush=True)
    if a.bilder:
        os.makedirs(a.bilder, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="mw_kacheln_")
    # /vnc shows «Installieren» only while there is an X screen on this computer: always one here, so that the button is compared in every style
    x11 = os.path.join(tmp, "x11"); os.makedirs(x11); open(os.path.join(x11, "X0"), "w").close(); os.environ["MW_TEST_VNC_X11"] = x11
    proc, base = dk.starten(datei, tmp, dk.freier_port())
    try:
        print("1. ohne Browser")
        s = holen(base, "/settings")
        pruef(s.count('id="st-kcss"') == 1 and s.count('id="st-css"') == 1 and "/*STKIC*/" not in s, "Einstellungen: Regeln und Symbole von «Kacheln» einmal")
        kopf = s.split("</head>", 1)[0]
        pruef("'kacheln'" in kopf and "mw-kacheln" in kopf, "die Klassen werden im <head> gesetzt (kein Aufblitzen)")
        k = re.sub(r"/\*.*?\*/", "", s.split('id="st-kcss">', 1)[1].split("</style>", 1)[0], flags=re.S)
        k2 = re.sub(r"@media[^{]*\{((?:[^{}]*\{[^{}]*\})*)\}", r"\1", k)
        sel = []
        for r in re.findall(r"([^{}]+)\{[^{}]*\}", k2):          # split at the commas outside of :is( … ) / :not( … )
            tiefe, cur = 0, ""
            for ch in r + ",":
                tiefe += (ch == "(") - (ch == ")")
                if ch == "," and tiefe == 0:
                    sel.append(cur.strip()); cur = ""
                else:
                    cur += ch
        sel = [x for x in sel if x]
        pruef(len(sel) > 60 and all(x.startswith("html.mw-apple.mw-kacheln") for x in sel), "jede Regel nur unter html.mw-apple.mw-kacheln (%d Regeln)" % len(sel))
        pruef("blur(" not in k and "rgba(" not in k and "backdrop-filter:none" in k, "Regeln ohne Unschärfe, ohne durchsichtige Farben")
        m = re.search(r"mw-kacheln:not\(\.sxnight\) body\{([^}]*)\}", s)
        pruef(bool(m) and "--k-karte:#" in m.group(1) and "rgba" not in m.group(1), "Werte --k-… deckend (ST_CSS 1k)")
        for u in ("/more", "/protect", "/recordings", "/cams", "/zones", "/sim", "/tools", "/fav"):
            pruef('id="st-kcss"' in holen(base, u), "Hauptseite %s hat die Regeln" % u)

        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])

            def kontext(w=390, h=844, lang="de", hell=False, mobil=None):
                ctx = br.new_context(viewport={"width": w, "height": h}, is_mobile=(w < 700) if mobil is None else mobil, has_touch=True, locale="de-CH",
                                     color_scheme="dark", http_credentials={"username": "admin", "password": dk.PASSWORT})
                ctx.add_init_script("try{if(!sessionStorage.getItem('st-t')){sessionStorage.setItem('st-t','1');localStorage.setItem('mw-lang','%s');"
                                    "localStorage.setItem('mw-theme','%s');localStorage.setItem('mw-sheet','full');localStorage.setItem('mw-tours-seen','%s');}}catch(e){}"
                                    "document.addEventListener('DOMContentLoaded',()=>{const s=document.createElement('style');"
                                    "s.textContent='#g2-ov,#g2-spot,#g2-bub,#gd-card,.g2-tt,[class*=g2-tt]{display:none!important}';document.head.appendChild(s);});"
                                    % (lang, "light" if hell else "dark", TOURS))
                pg = ctx.new_page(); pg.set_default_timeout(15000)
                fe = []
                pg.on("pageerror", lambda e: fe.append(str(e)[:200]))
                pg.on("dialog", lambda d: d.dismiss())
                return ctx, pg, fe

            def laden(pg, pfad, warten=2.5):
                if "#" in pfad:
                    pg.goto("about:blank")
                try:
                    pg.goto(base + pfad, wait_until="domcontentloaded", timeout=30000)
                except Exception:                                  # (a busy computer: once more, with more time)
                    pg.wait_for_timeout(3000); pg.goto(base + pfad, wait_until="domcontentloaded", timeout=60000)
                pg.wait_for_timeout(int(warten * 1000))

            if a.teil == "unterseiten":
                unterseiten(base, kontext, laden)
                setzen(base, **{"mw-stil": "classic", "mw-lang": "de", "mw-theme": "dark"})
                br.close()
                return schluss()                                   # (finally stops MoveEye)

            print("2. Karte «Stil»: drei Namen, fünf Sprachen, Wahl")
            for L, (h, k1, k2, k3) in TEXTE.items():
                setzen(base, **{"mw-stil": "classic", "mw-lang": L, "mw-theme": "dark"})
                ctx, pg, fe = kontext(lang=L)
                laden(pg, "/settings#s=%23st-card", 3.5)
                c = pg.evaluate("""() => { const c = document.getElementById('st-card'); if (!c || !c.checkVisibility()) return null;
                  const B = [...c.querySelectorAll('.fx-pick button')];
                  return {h: c.querySelector('h3').textContent, b: B.map(b => [b.textContent, b.getAttribute('aria-checked'), b.dataset.v, Math.round(b.getBoundingClientRect().height),
                    b.scrollWidth <= b.clientWidth + 1]), y: new Set(B.map(b => Math.round(b.getBoundingClientRect().top))).size, p: c.querySelector('p').textContent,
                    breit: document.documentElement.scrollWidth - innerWidth}; }""")
                pruef(bool(c) and c["h"] == h and [b[0] for b in c["b"]] == [k1, k2, k3] and [b[2] for b in c["b"]] == ["classic", "apple", "kacheln"]
                      and c["b"][0][1] == "true", "%s: %s – %s / %s / %s (%s)" % (L, h, k1, k2, k3, c and c["b"]))
                pruef(bool(c) and c["y"] == 1 and all(b[3] >= 44 and b[4] for b in c["b"]) and c["breit"] <= 1 and k2 in c["p"] and k3 in c["p"] and "Apple" not in c["p"],
                      "%s: drei Knöpfe nebeneinander, mindestens 44 px, Name ganz lesbar, Erklärung nennt die Namen" % L)
                if L == "de":
                    laden(pg, "/settings?stil=1", 4.0)               # the link of «Neu in dieser Version»
                    pruef(pg.evaluate("() => { const c = document.querySelector('#ms-page #st-card'); return !!c && c.checkVisibility() && c.getBoundingClientRect().top < innerHeight; }"),
                          "/settings?stil=1 öffnet die Karte «Stil»")
                    pg.click("#st-card .fx-pick button[data-v=kacheln]"); pg.wait_for_timeout(1500)
                    z = pg.evaluate(ZUSTAND)
                    pruef(z["apple"] and z["kacheln"], "«Kacheln» antippen: die Seite wechselt sofort (mw-apple + mw-kacheln)")
                    ui = json.loads(holen(base, "/api/ui"))
                    pruef(ui.get("mw-stil") == "kacheln", "der Wert ist auf dem Pi (web_ui mw-stil = %r)" % ui.get("mw-stil"))
                    c2, p2, f2 = kontext(820, 1180)                 # another device: a fresh browser
                    laden(p2, "/more")
                    z2 = p2.evaluate(ZUSTAND)
                    pruef(z2["apple"] and z2["kacheln"] and not f2, "ein anderes Gerät zeigt auch «Kacheln» %s" % f2[:1])
                    c2.close()
                    pg.keyboard.press("ArrowLeft"); pg.wait_for_timeout(900)
                    z = pg.evaluate(ZUSTAND)
                    pruef(z["apple"] and not z["kacheln"] and json.loads(holen(base, "/api/ui")).get("mw-stil") == "apple", "Pfeil links: «Liste» (Wert apple), Klasse mw-kacheln weg")
                    pg.click("#st-card .fx-pick button[data-v=classic]"); pg.wait_for_timeout(900)
                    z = pg.evaluate(ZUSTAND)
                    pruef(not z["apple"] and not z["kacheln"], "«Klassisch»: beide Klassen weg")
                pruef(not fe, "%s: keine JavaScript-Fehler %s" % (L, fe[:2]))
                ctx.close()

            print("3. Menü «Mehr»")
            setzen(base, **{"mw-stil": "classic", "mw-lang": "de"})
            ctx, pg, fe = kontext()
            laden(pg, "/more")
            alt = pg.evaluate(PUNKTE)
            ctx.close()
            setzen(base, **{"mw-stil": "kacheln"})
            for hell in (False, True):
                n = "hell" if hell else "dunkel"
                setzen(base, **{"mw-theme": "light" if hell else "dark"})
                ctx, pg, fe = kontext(hell=hell)
                laden(pg, "/more")
                pruef(pg.evaluate(PUNKTE) == alt and len(alt) >= 20, "%s: dieselben %d Punkte in derselben Reihenfolge wie «Klassisch»" % (n, len(alt)))
                if a.bilder:
                    pg.screenshot(path=os.path.join(a.bilder, "kacheln_mehr_%s_390.png" % n))
                pg.evaluate("() => document.querySelectorAll('main .kmc details').forEach(d => d.open = true)"); pg.wait_for_timeout(900)
                z, G = pg.evaluate(ZUSTAND), pg.evaluate(FELDER)
                F = [f for g in G for f in g["felder"]]
                pruef(z["apple"] and z["kacheln"] and z["titel"] == "Mehr", "%s: Klassen und Seitentitel" % n)
                pruef(len(G) >= 4 and all(g["cols"] == 2 for g in G), "%s: Felder in zwei Spalten %s" % (n, [g["cols"] for g in G]))
                pruef(len(F) >= 18 and all(f["rund"] == "22px" and f["h"] >= 44 and f["w"] >= 150 for f in F), "%s: %d Felder rund 22 px, gross (kleinstes %s)" % (n, len(F), min((f["w"], f["h"]) for f in F) if F else ""))
                erw = "rgb(255, 255, 255)" if hell else "rgb(35, 35, 38)"
                pruef({f["bg"] for f in F} == {erw}, "%s: Felder deckend %s %s" % (n, erw, {f["bg"] for f in F}))
                pruef(not z["emoji"] and z["sym"] >= 20 and not z["symklein"], "%s: an jedem Symbol-Platz ein Linien-Symbol (%d), kein Emoji %s" % (n, z["sym"], z["emoji"][:4]))
                pruef(all(f["zeilen"] <= 2.1 for f in F), "%s: Unterzeile höchstens zwei Zeilen %s" % (n, [(f["name"], f["zeilen"]) for f in F if f["zeilen"] > 2.1][:3]))
                pruef(not [f for f in F if f["gekuerzt"]], "%s: keine Unterzeile abgeschnitten %s" % (n, [(f["name"], f["kurz"] or f["ganz"]) for f in F if f["gekuerzt"]][:4]))
                kurz = [f for f in F if f["kurz"]]
                pruef(len(kurz) >= 10 and all(f["tipp"] == f["ganz"] for f in F if f["ganz"]) and all(len(f["ganz"]) > len(f["kurz"]) for f in kurz), "%s: %d kurze Unterzeilen, der lange Text als Tipp und in der Seite" % (n, len(kurz)))
                pruef(all(f["nameganz"] and f["pfeil"] for f in F), "%s: Name ganz lesbar, Pfeil sichtbar %s" % (n, [f["name"] for f in F if not (f["nameganz"] and f["pfeil"])][:3]))
                pruef(all(g["luecke"] == 0 for g in G), "%s: keine Lücke bei ungerader Zahl %s" % (n, [g["luecke"] for g in G]))
                ung = [g for g in G if len(g["felder"]) % 2]
                pruef(bool(ung) and all(g["felder"][-1]["breit"] and g["felder"][-1]["w"] >= g["breite"] - 2 for g in ung), "%s: %d Gruppen mit ungerader Zahl – das letzte Feld über beide Spalten" % (n, len(ung)))
                pruef(z["kopf"] and z["kopf"][0] == "none" and "rgba" not in z["kopf"][1], "%s: Kopf deckend, ohne Unschärfe %s" % (n, z["kopf"]))
                pruef(z["breit"] <= 1 and not fe, "%s: kein seitliches Scrollen, keine JavaScript-Fehler %s" % (n, fe[:2]))
                pg.evaluate("() => scrollTo(0, 0)")
                pg.set_viewport_size({"width": 390, "height": 2600}); pg.wait_for_timeout(500)
                K = kontrast(pg)
                pruef(len(K) > 40 and K[0][0] >= 4.5, "%s: Kontrast mindestens 4,5 (%d Texte, kleinster %s)" % (n, len(K), K[:3]))
                ctx.close()

            print("3b. Unterzeilen ganz lesbar: fünf Sprachen, 390 und 360 px")
            setzen(base, **{"mw-theme": "dark"})
            alle = {}
            for L in TEXTE:
                setzen(base, **{"mw-lang": L})
                ctx, pg, fe = kontext(lang=L)
                for u in ("/more", "/cams", "/sim"):
                    laden(pg, u)
                    pg.evaluate("() => document.querySelectorAll('main .kmc details').forEach(d => d.open = true)")
                    for w in (390, 360):
                        pg.set_viewport_size({"width": w, "height": 844}); pg.wait_for_timeout(500)
                        r = pg.evaluate(SCHNITT, False)
                        pruef(r["n"] >= 1 and not r["ab"], "%s %s %d px: %d Unterzeilen, keine abgeschnitten %s" % (L, u, w, r["n"], r["ab"][:4]))
                    if u == "/more":                                 # 31.12.2026 (moveeye-9): the later entries of «Unterwegs» are a page of their own
                        pg.evaluate("() => MWSG.auf(document.querySelector('.mg-travel'), 'mehr')"); pg.wait_for_timeout(400); r2 = pg.evaluate(SCHNITT, False)
                        pruef(r2["n"] >= 2 and r["n"] + r2["n"] >= 18 and not r2["ab"], "%s «Mehr Unterwegs»: %d + %d Unterzeilen, keine abgeschnitten %s" % (L, r["n"], r2["n"], r2["ab"][:4])); r["kurz"] += r2["kurz"]
                        pg.go_back(); pg.wait_for_timeout(400)
                    for i, v in r["kurz"]:
                        alle.setdefault(i, {})[L] = v
                    if u == "/more":
                        pruef(pg.evaluate(SCHNITT, True) is True, "%s: Gegenprobe – ein zu langer Text wird als abgeschnitten erkannt" % L)
                pruef(not fe, "%s: keine JavaScript-Fehler %s" % (L, fe[:2]))
                ctx.close()
            pruef(len(alle) >= 13 and all(len(v) == 5 and len(set(v.values())) == 5 for v in alle.values()), "%d kurze Texte, je in fünf Sprachen eigener Wortlaut %s"
                  % (len(alle), [k for k, v in alle.items() if len(set(v.values())) != 5]))
            setzen(base, **{"mw-lang": "de"})

            print("4. Einstellungen und Fenster «Zeitraffer»")
            ctx, pg, fe = kontext()

            def spaet(r):                                          # the rest of the page comes 4 s after the script that builds the settings
                x = r.fetch(); t = x.text(); i = t.find("</script>", t.index("function regroup()")) + 9
                r.fulfill(response=x, body=t[:i] + '<script src="/spaet.js"></script>' + t[i:])
            pg.route("**/settings", spaet)
            pg.route("**/spaet.js", lambda r: (time.sleep(4), r.fulfill(body="", content_type="text/javascript")))
            laden(pg, "/settings", 4.0)
            e = pg.evaluate(TITEL)
            g = pg.evaluate("() => [...document.querySelectorAll('#ms-list .lks')].map(x => x.textContent).join(' | ')")
            pruef(not e and "Zeitfenster" in g and "Erkennungsprofil" in g, "langsames Laden: Titel und graue Zeilen deutsch %s" % (e[:3] or g[:120]))
            ctx.close()
            for hell in (False, True):
                n = "hell" if hell else "dunkel"
                setzen(base, **{"mw-theme": "light" if hell else "dark"})
                ctx, pg, fe = kontext(hell=hell)
                laden(pg, "/settings", 3.0)
                if a.bilder:
                    pg.screenshot(path=os.path.join(a.bilder, "kacheln_einstellungen_%s_390.png" % n))
                z = pg.evaluate(ZUSTAND)
                b = pg.evaluate("""() => [...document.querySelectorAll('#ms-list > section.mg.lkc')].filter(s => s.getClientRects().length).map(s => {
                    const e = s.querySelector('summary .ie'), c = getComputedStyle(s); return [!!(e && e.dataset.ks), c.backgroundColor, s.querySelector('.mgh').textContent.trim()]; })""")
                pruef(len(b) == 11 and all(x[0] for x in b), "%s: 11 Bereiche, jeder mit Linien-Symbol %s" % (n, [x[2] for x in b if not x[0]]))
                pruef(not z["emoji"] and z["breit"] <= 1, "%s: kein Emoji an einem Symbol-Platz, kein seitliches Scrollen %s" % (n, z["emoji"][:3]))
                pg.set_viewport_size({"width": 390, "height": 1500}); pg.wait_for_timeout(400)
                K = kontrast(pg)
                pruef(len(K) > 20 and K[0][0] >= 4.5, "%s Einstellungen: Kontrast mindestens 4,5 (%d Texte, kleinster %s)" % (n, len(K), K[:3]))
                pg.set_viewport_size({"width": 390, "height": 844})
                einschalten(base, "timelapse_on")
                laden(pg, "/settings#s=sec%3ATimelapse", 3.5)
                try:
                    pg.wait_for_function("() => { const P = document.getElementById('ms-page'); return !!P && P.querySelectorAll('.blk label.row.tg.k-breit').length > 0 && !!document.querySelector('#ms-bar [data-ks]'); }", timeout=8000)
                except Exception:
                    pass
                pg.wait_for_timeout(600)
                f = pg.evaluate(FENSTER)
                pruef(bool(f) and f.get("blk", 0) >= 1 and f["x"] == 1 and f["sym"], "%s Zeitraffer: Fenster offen, genau ein ✕, Linien-Symbol im Titel %s" % (n, f and (f.get("blk"), f.get("x"))))
                if f and f.get("schalter"):
                    S = f["schalter"]
                    pruef(f["cols"] == 2 and len(S) == 3 and all(s[2] == "22px" for s in S), "%s: drei Schalter als runde Felder in zwei Spalten %s" % (n, S))
                    pruef(S[0][0] < f["breite"] / 2 and S[1][0] < f["breite"] / 2 and S[2][5] and S[2][0] >= f["breite"] - 2, "%s: der einzelne letzte Schalter über die ganze Breite" % n)
                    pruef(len({s[3] for s in S if s[4]}) == 1 and (hell or {s[3] for s in S if s[4]} != {s[3] for s in S if not s[4]}), "%s: «an» als helles Feld %s" % (n, [(s[3], s[4]) for s in S]))
                    pruef(len(f["regler"]) >= 5 and all(r[0] >= f["breite"] - 2 and r[1] == "22px" for r in f["regler"]), "%s: Regler als ganze Zeilen (%d)" % (n, len(f["regler"])))
                    pruef(f["seite"] <= 1, "%s: Fenster ohne seitliches Scrollen" % n)
                    if not hell:
                        vor = S[0][4]
                        pg.click("#ms-page .blk > label.row.tg >> nth=0"); pg.wait_for_timeout(900)
                        f2 = pg.evaluate(FENSTER)
                        pruef(bool(f2) and f2["schalter"][0][4] != vor, "Feld antippen schaltet um (%s -> %s)" % (vor, f2 and f2["schalter"][0][4]))
                        pg.click("#ms-page .blk > label.row.tg >> nth=0", position={"x": 16, "y": 16})   # (off = one wide field, its middle is the «?»)
                        pg.wait_for_timeout(900)
                        pruef(pg.evaluate(FENSTER)["schalter"][0][4] == vor, "nochmals antippen: wieder wie vorher")
                    pg.set_viewport_size({"width": 390, "height": 1700}); pg.wait_for_timeout(500)
                    K = kontrast(pg)
                    pruef(len(K) > 10 and K[0][0] >= 4.5, "%s Zeitraffer: Kontrast mindestens 4,5 (%d Texte, kleinster %s)" % (n, len(K), K[:3]))
                else:
                    pruef(False, "%s: Fenster «Zeitraffer» ohne Schalter %s" % (n, f))
                pruef(not fe, "%s: keine JavaScript-Fehler %s" % (n, fe[:2]))
                ctx.close()

            print("5. alle Hauptseiten, Handy und iPad; Spalten auf iPad und PC")
            setzen(base, **{"mw-theme": "dark"})
            for g, (w, h) in (("handy", (390, 844)), ("ipad", (820, 1180))):
                ctx, pg, fe = kontext(w, h)
                for u in SEITEN:
                    fe.clear(); laden(pg, u)
                    z = pg.evaluate(ZUSTAND)
                    n = "%s %s" % (g, u)
                    pruef(z["apple"] and z["kacheln"] and z["breit"] <= 1 and not fe, n + ": Klassen, kein seitliches Scrollen (%d px), keine JavaScript-Fehler %s" % (z["breit"], fe[:2]))
                    pruef(not z["emoji"] and not z["symklein"], n + ": kein Emoji an einem Symbol-Platz %s" % z["emoji"][:3])
                    pruef(bool(z["titel"]) == (u != "/"), n + ": grosser Seitentitel %r" % z["titel"])
                    if u == "/more":
                        G = pg.evaluate(FELDER)
                        pruef(bool(G) and G[0]["cols"] == (2 if g == "handy" else 3) and all(x["luecke"] == 0 for x in G), n + ": %s Spalten, keine Lücke" % (G and G[0]["cols"]))
                ctx.close()
            ctx, pg, fe = kontext(1280, 800, mobil=False)
            laden(pg, "/more")
            pg.evaluate("() => document.querySelectorAll('main .kmc details').forEach(d => d.open = true)"); pg.wait_for_timeout(900)
            G, z = pg.evaluate(FELDER), pg.evaluate(ZUSTAND)
            pruef(bool(G) and G[0]["cols"] == 4 and all(x["luecke"] == 0 for x in G) and z["breit"] <= 1 and not fe, "PC 1280: vier Spalten, keine Lücke %s" % [(x["cols"], x["luecke"]) for x in G])
            ctx.close()

            print("6. «Liste» und «Klassisch» bleiben")
            for stil in ("apple", "classic"):
                setzen(base, **{"mw-stil": stil})
                ctx, pg, fe = kontext()
                laden(pg, "/more")
                z, G = pg.evaluate(ZUSTAND), pg.evaluate(FELDER)
                pruef(z["apple"] == (stil == "apple") and not z["kacheln"] and z["sym"] == 0, "%s: keine Klasse mw-kacheln, kein Linien-Symbol gesetzt" % stil)
                pruef(all(g["cols"] == 0 for g in G) and all(f["w"] > 300 for g in G for f in g["felder"]), "%s: «Mehr» wieder als Zeilen" % stil)
                pruef(pg.evaluate(PUNKTE) == alt, "%s: dieselben Punkte" % stil)
                k = pg.evaluate("() => [...document.querySelectorAll('main .mgl > .mi small')].filter(s => parseFloat(getComputedStyle(s).fontSize) < 11 || !/^(none|normal)$/.test(getComputedStyle(s, '::before').content)).length")
                pruef(k == 0, "%s: die langen Unterzeilen wie bisher (kein kurzer Text) %d" % (stil, k))
                if stil == "apple":
                    ic = pg.evaluate("() => { const i = [...document.querySelectorAll('.mgl > .mi > i')].find(i => i.getClientRects().length); const c = getComputedStyle(i); return [Math.round(i.getBoundingClientRect().width), c.borderTopLeftRadius, c.backgroundColor, c.fontSize]; }")
                    pruef(ic == [30, "7px", "rgb(44, 44, 46)", "18px"], "Liste: Emoji auf grauem Quadrat wie bisher %s" % ic)
                ctx.close()
            setzen(base, **{"mw-stil": "classic", "mw-lang": "de", "mw-theme": "dark"})
            br.close()
    finally:
        proc.terminate()
        try:
            proc.wait(10)
        except Exception:
            proc.kill()
    schluss()


if __name__ == "__main__":
    main()
