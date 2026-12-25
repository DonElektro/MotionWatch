#!/usr/bin/env python3
"""Test «Stil Klassisch / Liste» (Teil 639zzzzzzzzzzzzzv, Besitzer 21.12.2026; der Stil «Apple» heisst sichtbar «Liste», Besitzer
25.12.2026 - interner Wert «apple» und Klasse mw-apple bleiben; der dritte Stil «Kacheln»: werkzeuge/stil_kacheln_test.py).

Startet MoveEye ohne Fenster mit der Demo (wie werkzeuge/durchklicken.py) und prüft mit Playwright (dunkel):
  1. ohne Browser: der Stil kommt nur auf die Hauptseiten mit Reitern (Seiten mit eigenem Stil – Karte, Gästeseite – bleiben
     klassisch), das Skript für die Klasse steht im <head> (kein Aufblitzen)
  2. ab Werk «Klassisch»: keine Klasse mw-apple, kein Seitentitel; der Schalter unter Einstellungen › Darstellung › Stil
     (Zeile «Stil» in der Liste, zwei Knöpfe, «Klassisch» gewählt, ✕ sichtbar)
  3. «Apple» antippen: die Seite wechselt sofort, der Wert geht an den Pi (web_ui «mw-stil») und gilt damit für ein anderes Gerät
  4. beide Stile × Handy 390 px und iPad 820 px × Seiten /, /more, /settings, /protect, /recordings: kein seitliches Scrollen, keine
     JavaScript-Fehler; Apple: grosser Seitentitel (nicht auf Live), Emojis auf grauem Quadrat 30 × 30 / Rundung 7 px, Aus / Wachsam /
     Voll als Segment; ein Untermenü hat sein ✕
  5. fünf Sprachen: Titel, Knöpfe und Erklärung der Karte «Stil»
  6. zurück auf «Klassisch»: die Klasse ist wieder weg
  7. (Besitzer 21.12.2026 08:45 «Ja, gruppiert», 09:06 «gleiche Position, gleicher Aufbau», 09:20 «Stil A», 09:21 / 09:22 aufgeklappt)
     Einstellungen im Stil Apple: die 10 Bereiche in heutiger Reihenfolge in Blöcken 3 / 2 / 2 / 2 + 1, «Selbstdiagnose» an ihrer
     Stelle darunter schliesst den 5. Block (mit System & Updates); in einem Block Abstand 0 px, zwischen Blöcken 22 px, #1c1c1e,
     Rundung 12 px nur aussen, Trennlinie 0,5 px #38383a bündig mit dem Text (nicht über der ersten Zeile eines Blocks), alle
     Emoji-Quadrate genau untereinander, Titel 16 px, Untertitel #8e8e93, ›
  8. aufgeklappt: «Kamera & Kopf», «Akku & Strom», «Darstellung» klappen an Ort und Stelle im Block auf: ⌄ blau, Zeilen
     eingerückt (Symbol 26 px), Trennlinien ab dem Text, auch zwischen der letzten Zeile und dem nächsten Bereich; nächste Ebene
     (Fenster «Kopf», Unterabschnitte «Name ▸» offen): Trennlinien zwischen den Einstellungen, › / ⌄ blau, ✕, kein seitliches Scrollen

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
TEXTE = {"de": ("Stil", "Klassisch", "Liste", "Kacheln"), "en": ("Style", "Classic", "List", "Tiles"), "fr": ("Style", "Classique", "Liste", "Tuiles"),
         "it": ("Stile", "Classico", "Elenco", "Riquadri"), "rm": ("Stil", "Classic", "Glista", "Quadrels")}   # (25.12.2026: «Apple» heisst «Liste», + «Kacheln»)
BLOCK = """() => { const L = document.getElementById('ms-list'); if (!L) return null;
  const S = [...L.querySelectorAll(':scope > section.mg.lkc')].filter(s => s.getClientRects().length);
  const R = S.map(s => s.getBoundingClientRect()), cs = S.map(s => getComputedStyle(s));
  const sep = S.map(s => { const b = getComputedStyle(s, '::before'); return [b.content, b.borderTopWidth, b.borderTopColor, b.left]; });
  const txt = S.map(s => Math.round(s.querySelector('.lkt').getBoundingClientRect().left - s.getBoundingClientRect().left));
  const icx = S.map(s => Math.round(s.querySelector('summary > .gi, summary > span').getBoundingClientRect().left));
  const ic = S.map(s => { const g = s.querySelector('summary > .gi, summary > span'); const r = g.getBoundingClientRect(), c = getComputedStyle(g);
    return [Math.round(r.width), Math.round(r.height), c.borderTopLeftRadius, c.backgroundColor]; });
  const t = S[0] && S[0].querySelector('.lkt > .mgh'), u = S[0] && S[0].querySelector('.lks');
  const h = document.getElementById('hcard'), hr = h && h.getClientRects().length ? h.getBoundingClientRect() : null;
  const ch = S[0] ? getComputedStyle(S[0].querySelector('summary'), '::after') : null;
  let sw = ''; for (const sh of document.styleSheets) { try { for (const r of sh.cssRules) if (r.selectorText && r.selectorText.includes('section.mg.lkc:not(.ap-bs)::before')) sw = r.style.borderTopWidth; } catch (e) {} }
  return {sw, dpr: devicePixelRatio, n: S.length, namen: S.map(s => s.querySelector('.lkt > .mgh').textContent.trim()),
    luecken: R.slice(1).map((r, i) => Math.round((r.top - R[i].bottom) * 10) / 10),
    bg: cs.map(c => c.backgroundColor), rund: cs.map(c => [c.borderTopLeftRadius, c.borderTopRightRadius, c.borderBottomLeftRadius, c.borderBottomRightRadius].join(' ')),
    sep, txt, ic, icx, titel: t ? [getComputedStyle(t).fontSize, getComputedStyle(t).fontWeight] : null, unter: u ? getComputedStyle(u).color : null,
    pfeil: ch ? [ch.content, ch.color] : null, diag: hr && R.length ? [Math.round(hr.top - R[R.length - 1].bottom), getComputedStyle(h).borderTopLeftRadius,
      getComputedStyle(h).backgroundColor, Math.round((h.querySelector('summary > .gi') || h).getBoundingClientRect().left), getComputedStyle(h.querySelector('summary'), '::after').content,
      getComputedStyle(h).borderBottomLeftRadius, getComputedStyle(h, '::before').left] : null,
    reihe: [...L.querySelectorAll(':scope > section.mg')].map(s => (s.querySelector('.mgh') || {}).textContent || '').map(x => x.trim()).filter(Boolean)}; }"""
OFFEN = """(id) => { const r = document.querySelector('#ms-list .mi[data-ms="' + id + '"]'); if (!r) return null;
  const d = r.closest('details.lkm'), sec = d.closest('section'), y0 = sec.getBoundingClientRect().top; d.open = true;
  const sm = d.querySelector('summary'), a = getComputedStyle(sm, '::after');
  const M = [...d.querySelectorAll('.mgl > .mi')].filter(m => !m.hidden && m.getClientRects().length), b0 = sec.getBoundingClientRect().left;
  const nx = [...sec.parentElement.querySelectorAll(':scope > section.lkc')].filter(s => s.getClientRects().length), k = nx.indexOf(sec);
  const nb = nx[k + 1] && !nx[k + 1].classList.contains('ap-bs') ? getComputedStyle(nx[k + 1], '::before').left : 'none-last';
  return {name: sm.querySelector('.mgh').textContent.trim(), zu: Math.round(sec.getBoundingClientRect().top - y0), pfeil: [a.content, a.color, a.transform],
    blau: a.color === 'rgb(10, 132, 255)',
    ic: M.map(m => Math.round(m.querySelector(':scope > i').getBoundingClientRect().width)),
    ein: M.map(m => Math.round(m.querySelector(':scope > i').getBoundingClientRect().left - b0)),
    sep: M.slice(1).map(m => [getComputedStyle(m, '::before').left, Math.round(m.querySelector(':scope > span').getBoundingClientRect().left - b0) + 'px']),
    kopf: getComputedStyle(sm).backgroundImage.includes('gradient') && getComputedStyle(sm).backgroundPosition.startsWith('54px'),
    naechst: nb, breit: document.documentElement.scrollWidth - innerWidth}; }"""
EBENE = """() => { const P = document.getElementById('ms-page'); if (!P || !P.getClientRects().length) return null;
  P.querySelectorAll('details.ffold').forEach(d => d.open = true);
  const x = [...P.querySelectorAll('.fx-x')].filter(e => e.getClientRects().length && getComputedStyle(e).visibility !== 'hidden').length;
  const rows = [...P.querySelectorAll(':is(.blk, details.ffold) > :is(label.row, div.sl, details.sub, div.row)')].filter(e => e.getClientRects().length);
  const inner = [...P.querySelectorAll('details.ffold > :is(label.row, div.sl, div.row)')].filter(e => e.getClientRects().length && getComputedStyle(e).borderTopWidth !== '0px').length;
  const ff = [...P.querySelectorAll('details.ffold')].filter(e => e.getClientRects().length);
  const sw = P.querySelector('input.sw'), sr = sw && sw.getBoundingClientRect();
  return {x, breit: document.documentElement.scrollWidth - innerWidth, linien: rows.filter(e => getComputedStyle(e).borderTopWidth !== '0px').length,
    inner, ff: ff.length, pf: ff.map(d => getComputedStyle(d.querySelector('summary'), '::after').content),
    pfo: ff.map(d => getComputedStyle(d.querySelector('summary'), '::after').color === 'rgb(10, 132, 255)'),
    sw: sr ? [Math.round(sr.width), Math.round(sr.height)] : null}; }"""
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
        pruef(re.search(r"section\.mg\.lkc:not\(\.ap-bs\)::before\{[^}]*border-top:\.5px solid var\(--line\)", s) is not None
              and "--line:#38383a" in s, "gruppierter Block: Trennlinie 0,5 px var(--line) = #38383a (Regel)")
        for u in ("/more", "/protect", "/recordings"):
            pruef('id="st-css"' in holen(base, u), "Hauptseite %s folgt dem Stil" % u)
        pruef('id="st-css"' in holen(base, "/karte") and 'id="ui-css"' in holen(base, "/karte"), "Unterseite /karte folgt dem Stil (5.25.0, Freigabe 23.12.2026)")
        pruef(holen(base, "/karte").count('id="kbm-b"') == 1, "/karte: Ebenen-Knopf genau einmal (5.26.0)")
        for u in ("/info/",):
            try:
                h = holen(base, u)
            except Exception:
                h = ""
            pruef('id="st-css"' not in h, "Seite mit eigenem Stil %s bleibt klassisch" % u)

        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])

            def kontext(g, lang="de", dpr=1):
                w, h, mob = GERAETE[g]
                ctx = br.new_context(viewport={"width": w, "height": h}, is_mobile=mob, has_touch=True, locale="de-CH", color_scheme="dark",
                                     device_scale_factor=dpr,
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
                  "Zeile «Stil» unter Darstellung")
            laden(pg, "/settings#s=%23st-card", 3.5)
            k = pg.evaluate(KARTE)
            pruef(bool(k) and k["h"] == "Stil" and [b[0] for b in k["b"]] == ["Klassisch", "Liste", "Kacheln"] and k["b"][0][1] == "true",
                  "Karte «Stil»: Klassisch / Liste / Kacheln, Klassisch gewählt %s" % (k and k["b"],))
            pruef(bool(k) and k["x"] == 1, "das Untermenü «Stil» hat genau ein sichtbares ✕")

            print("3. «Liste» (Wert apple) wählen")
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
                                gr = 26 if u in ("/settings", "/protect") else 30      # (rows of an open group: 26 px, preview 09:21)
                                pruef(z["ic"][:3] == [gr, gr, "7px"] and z["ic"][3] == "rgb(44, 44, 46)", n + ": Emoji auf grauem Quadrat %s" % z["ic"])
                            if u == "/protect":
                                pruef(bool(z["seg"]) and z["seg"] != "rgba(0, 0, 0, 0)", n + ": Aus / Wachsam / Voll als Segment (%s)" % z["seg"])
                        else:
                            pruef(not z["titel"], n + ": kein Seitentitel")
                    ctx.close()

            print("5. fünf Sprachen")
            urllib_set(base, "apple")
            for L, (h, k1, k2, k3) in TEXTE.items():
                urllib_set(base, "apple", L)                       # (the language is in web_ui too: every page copies it from the Pi)
                ctx, pg, fe = kontext("handy", L)
                laden(pg, "/settings#s=%23st-card", 3.5)
                k = pg.evaluate(KARTE)
                pruef(bool(k) and k["h"] == h and [b[0] for b in k["b"]] == [k1, k2, k3] and len(k["p"]) > 40 and k["x"] == 1,
                      "%s: %s / %s / %s / %s, Erklärung, ✕ (%s)" % (L, h, k1, k2, k3, k and (k["h"], k["b"])))
                pruef(not fe, "%s: keine JavaScript-Fehler %s" % (L, fe[:2]))
                if L == "de":
                    print("6. zurück auf Klassisch")
                    pg.click("#st-card .fx-pick button[data-v=classic]"); pg.wait_for_timeout(1200)
                    pruef(not pg.evaluate("() => document.documentElement.classList.contains('mw-apple')"), "Klassisch: Klasse weg")
                    pruef(json.loads(holen(base, "/api/ui")).get("mw-stil") == "classic", "Klassisch auf dem Pi")
                    urllib_set(base, "apple")
                ctx.close()
            print("7. Einstellungen: ein gruppierter Block (Apple)")
            for L in ("de", "en"):
                urllib_set(base, "apple", L)
                for g in GERAETE:
                    ctx, pg, fe = kontext(g, L, 2 if g == "handy" else 1)   # (the phone: 2 pixels per point like an iPhone)
                    laden(pg, "/settings", 3.0)
                    b = pg.evaluate(BLOCK)
                    n = "%s %s" % (L, g)
                    print("  ", n, b and b["namen"])
                    pruef(bool(b) and b["n"] == 11, n + ": 11 Bereiche (%s)" % (b and b["n"]))   # 21.12.2026: + «Aufnahme»
                    if not b or not b["n"]:
                        ctx.close(); continue
                    bl = [i for i in range(b["n"]) if i == 0 or b["luecken"][i - 1] > 1]          # the first row of each block
                    groesse = [(bl + [b["n"]])[k + 1] - bl[k] for k in range(len(bl))]
                    pruef(groesse == [4, 2, 2, 2, 1], n + ": Blöcke 4 / 2 / 2 / 2 / 1 + Selbstdiagnose im letzten %s" % groesse)
                    pruef(all(b["luecken"][i - 1] == 0 for i in range(1, b["n"]) if i not in bl), n + ": Abstand in einem Block 0 px %s" % b["luecken"])
                    pruef(all(21 <= b["luecken"][i - 1] <= 23 for i in bl[1:]), n + ": Abstand zwischen Blöcken 22 px %s" % [b["luecken"][i - 1] for i in bl[1:]])
                    pruef(set(b["bg"]) == {"rgb(28, 28, 30)"}, n + ": Hintergrund #1c1c1e %s" % set(b["bg"]))
                    ende = [i - 1 for i in bl[1:]] + [b["n"] - 1]
                    erw = [("12px 12px " if i in bl else "0px 0px ") + ("12px 12px" if i in ende[:-1] else "0px 0px") for i in range(b["n"])]   # (the last: Selbstdiagnose below)
                    pruef(b["rund"] == erw, n + ": Rundung 12 px nur aussen an jedem Block %s" % b["rund"])
                    pruef(all(b["sep"][i][0] == "none" for i in bl) and all(b["sep"][i][0] == '""' and b["sep"][i][1] in ("0.5px", "1px")
                          and b["sep"][i][2] == "rgb(56, 56, 58)" for i in range(b["n"]) if i not in bl),
                          n + ": Trennlinie #38383a zwischen den Zeilen, keine über einem Block %s (0,5 px: Regel in 1.; Chromium ohne Fenster rundet auf 1 px)" % (b["sep"][1],))
                    pruef(all(b["sep"][i][3] == "%dpx" % b["txt"][i] for i in range(b["n"]) if i not in bl), n + ": Trennlinie bündig mit dem Text (%s / %s)" % (b["sep"][1][3], b["txt"][1]))
                    pruef(len(set(b["icx"])) == 1, n + ": alle Emoji-Quadrate genau untereinander %s" % sorted(set(b["icx"])))
                    pruef(all(i == [30, 30, "7px", "rgb(44, 44, 46)"] for i in b["ic"]), n + ": Emoji-Quadrat 30 × 30, 7 px, #2c2c2e %s" % b["ic"][0])
                    pruef(b["titel"] and b["titel"][0] == "16px", n + ": Titel 16 px %s" % b["titel"])
                    pruef(b["unter"] == "rgb(142, 142, 147)", n + ": Untertitel #8e8e93 (%s)" % b["unter"])
                    pruef(b["pfeil"] and "›" in b["pfeil"][0], n + ": grauer › rechts %s" % b["pfeil"])
                    pruef(b["reihe"] == b["namen"], n + ": Reihenfolge wie die Seite")
                    pruef(bool(b["diag"]) and b["diag"][0] == 0 and b["diag"][1] == "0px" and b["diag"][2] == "rgb(28, 28, 30)" and b["diag"][5] == "12px"
                          and b["diag"][3] == b["icx"][0] and "›" in b["diag"][4] and b["diag"][6] == "54px",
                          n + ": «Selbstdiagnose» an ihrer Stelle, schliesst den Block mit System & Updates (Trennlinie, unten rund, Symbol in der Flucht) %s" % b["diag"])
                    pruef(not fe, n + ": keine JavaScript-Fehler %s" % fe[:2])
                    ctx.close()
            print("8. aufgeklappt und nächste Ebene (Apple)")
            urllib_set(base, "apple", "de")
            for g in GERAETE:
                ctx, pg, fe = kontext(g, "de", 2 if g == "handy" else 1)
                for grp in ("source", "batt", "#fx-card"):
                    laden(pg, "/settings", 3.0)
                    o = pg.evaluate(OFFEN, grp)
                    n = "%s %s" % (g, o and o["name"])
                    if not o:
                        pruef(False, "%s: Bereich mit %s nicht gefunden" % (g, grp)); continue
                    pruef(o["zu"] == 0 and o["blau"], n + ": klappt an Ort und Stelle auf, ⌄ blau (%s)" % o["pfeil"])
                    pruef(o["ic"] and set(o["ic"]) == {26}, n + ": Unterpunkte mit Symbol 26 px %s" % sorted(set(o["ic"] or [])))
                    pruef(o["ein"] and set(o["ein"]) == {24}, n + ": Unterpunkte eingerückt 24 px %s" % sorted(set(o["ein"] or [])))
                    pruef(o["sep"] and all(a == b for a, b in o["sep"]), n + ": Trennlinien ab dem Text %s" % o["sep"][:2])
                    pruef(o["kopf"], n + ": Trennlinie unter dem Kopf ab dem Text")
                    pruef(o["naechst"] in ("54px", "none-last"), n + ": Trennlinie zum nächsten Bereich (%s)" % o["naechst"])
                    pruef(o["breit"] <= 1, n + ": kein seitliches Scrollen")
                laden(pg, "/settings", 3.0)
                pg.evaluate("() => { const d = document.querySelector('#ms-list .mi[data-ms=\"source\"]').closest('details'); d.open = true; }")
                pg.wait_for_timeout(600)
                pg.click("#ms-list .mi[data-ms='sec:Camera / Servos'] > span"); pg.wait_for_timeout(1500)
                e = pg.evaluate(EBENE)
                pruef(bool(e) and e["x"] and e["breit"] <= 1, "%s Kopf: Fenster mit ✕, kein seitliches Scrollen %s" % (g, e and (e["x"], e["breit"])))
                pruef(bool(e) and e["linien"] >= 5 and e["inner"] >= 3, "%s Kopf: Trennlinien zwischen den Einstellungen, auch in offenen Unterabschnitten (%s / %s)" % (g, e and e["linien"], e and e["inner"]))
                pruef(bool(e) and e["ff"] >= 2 and all("›" in c for c in e["pf"]) and all(e["pfo"]), "%s Kopf: %d Unterabschnitte «Name ▸» mit ›, offen ⌄ blau %s" % (g, e and e["ff"], e and e["pfo"]))
                pruef(bool(e) and e["sw"] and e["sw"][:2] == [51, 31], "%s Kopf: iOS-Schalter 51 × 31 %s" % (g, e and e["sw"]))
                pruef(not fe, "%s: keine JavaScript-Fehler %s" % (g, fe[:2]))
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
