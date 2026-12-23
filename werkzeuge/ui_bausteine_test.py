#!/usr/bin/env python3
"""Test «Bausteine der Unterseiten» (Teil 639zzzzzzzzzzzzzva, Besitzer 23.12.2026): eine Musterseite mit jedem Baustein.

  1) ohne Browser: die Bausteine kommen nur auf Seiten aus UI_PAGES, genau einmal, mit den Werten des Stils; ui_selftest
  2) Browser, Klassisch und Apple, je dunkel und hell, dazu Nacht rot, 320 / 390 / 820 px: kein seitliches Scrollen, keine
     JavaScript-Fehler, Zeilen 50 px, Hauptknopf 50 px, Symbol 30 × 30, Tippflächen mindestens 44 px, derselbe Aufbau in beiden Stilen,
     Farben des Stils (Block, Akzent), in der Nacht-Ansicht kein Blau und kein Weiss
  3) Bedienen: Segment, Schalter, Häkchen, Suche, Fortschritt, Schritte; fremder Text bleibt Text; Ebene öffnen und schliessen – als
     Fenster (Hülle 639zzzzx), ohne Hülle mit «‹ Titel», zweimal tippen öffnet nur einmal, danach ist die Seite wie vorher

  python3 werkzeuge/ui_bausteine_test.py [--datei X.py] [--bilder ORDNER]
"""
import argparse
import glob
import os
import re
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HIER)
FEHLER = []
MUSTER = """<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Muster</title><style>/*BASECSS*/</style></head><body><main class="ui" id="muster">
<h2 class="u-h"><span class="u-ic">🧪</span>Muster</h2><div id="ziel"></div>
<section id="mehr" hidden><p class="u-sub">Zusatz</p><div class="u-bl"><button type="button" class="u-row u-go" data-u-open="tief"><span class="u-ic">🔧</span><span class="u-t">Noch tiefer</span></button></div></section>
<section id="tief" hidden><p class="u-sub">Ganz unten</p></section>
</main><script>/*COMMON*/</script></body></html>"""
BAU = r"""() => { const U = window.UI, Z = document.getElementById("ziel"), W = window.W = {};
  const bl = (...k) => { const b = U.el("div", "u-bl"); b.append(...k); Z.append(b); return b; }, gr = (...k) => { const g = U.el("div", "u-grid"); g.append(...k); Z.append(g); };
  Z.append(U.search({ph: "Suchen", id: "s", fn: v => W.s = v}));
  bl(U.row({ic: "⭐", t: "Mehr davon", v: "3 an", open: "mehr", id: "auf"}), U.row({ic: "🔗", t: "<b>fremd</b>", sub: "Zweite Zeile", href: "#x", id: "fremd"}), U.sw({ic: "🔔", t: "Schalter", checked: true, id: "sw", fn: v => W.sw = v}),
     U.tick({t: "Stirnlampe", v: "120 g", fn: v => W.tick = v}), U.row({t: "Nur ein Wert mit einem sehr langen Namen, der umbricht", v: "0.34"}));
  const s = U.el("div"); s.id = "seg"; Z.append(s); W.set = U.seg(s, [["a", "Senden"], ["b", "Empfangen"], ["c", "Rätoromanisch"]], "a", v => W.seg = v, "Wahl");
  const r = U.el("button", "u-round", "▶"); r.type = "button"; r.id = "rund"; r.setAttribute("aria-label", "Abspielen"); Z.append(r);
  gr(U.tile({ic: "📻", t: "Sender eins", sub: "läuft", on: () => {}, pressed: true, id: "k1"}), U.tile({ic: "🎻", t: "Sender zwei", on: () => {}, pressed: false}), U.num({n: "12", t: "erkannt", color: "grn"}), U.pic({ic: "♟", t: "Schach", sub: "Brett", on: () => {}}));
  const p = U.el("div"); p.id = "prog"; const b = bl(p); b.classList.add("u-pad"); U.prog(p, 140, "Fortschritt"); U.prog(p, 40);
  const st = U.el("ol"); st.id = "st"; Z.append(st); U.steps(st, ["Umsehen", "Markieren", "Fertig"], 1);
  const w = U.el("div", "u-warn", "Während es dir folgt, bewacht MoveEye nicht."); Z.append(w);
  const h = U.el("button", "u-btn", "Hauptknopf"); h.type = "button"; h.id = "haupt"; Z.append(h); const z = U.el("div", "u-two"), n = U.el("button", "u-btn u-red", "Not-Aus"), l = U.el("button", "u-btn u-2", "Leiser Knopf"); n.type = l.type = "button"; z.append(n, l); Z.append(z); }"""
MASS = r"""() => { const q = s => document.querySelector(s), r = e => { const b = e.getBoundingClientRect(); return [Math.round(b.width), Math.round(b.height)]; }, c = (s, k) => getComputedStyle(q(s))[k];
  return {quer: document.documentElement.scrollWidth - innerWidth, zeile: r(q("#auf")), ic: r(q("#auf .u-ic")), haupt: r(q("#haupt")), rund: r(q("#rund")), klein: [...document.querySelectorAll("#ziel :is(button,a,label,input[type=search])")].filter(e => !e.closest(".u-seg")).map(e => [e.id || e.textContent.slice(0, 16), ...r(e)]).filter(x => x[1] < 44 || x[2] < 44),
    seg: r(q("#seg"))[1], block: c(".u-bl", "backgroundColor"), akz: c("#haupt", "backgroundColor"), txt: c("#haupt", "color"), an: c("#seg button[aria-pressed=true]", "backgroundColor"), farben: [...document.querySelectorAll("#ziel *")].flatMap(e => [getComputedStyle(e).backgroundColor, getComputedStyle(e).color]),
    folge: [...document.querySelectorAll("#ziel > *")].map(e => e.className + ":" + Math.round(e.getBoundingClientRect().height))}; }"""


def ok(c, what):
    print(("  ✓ " if c else "  ✗ ") + what, flush=True)
    if not c:
        FEHLER.append(what)
    return c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--bilder", default="")
    a = ap.parse_args()
    c = sorted(glob.glob(os.path.join(ROOT, "webcam_bewegung_*.py")), key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])
    datei = os.path.abspath(a.datei or c[-1])
    os.environ["MOTIONWATCH_HOME"] = tempfile.mkdtemp(prefix="mw_ui_")
    ns = {"__name__": "mw_ui_test", "__file__": datei}
    exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
    print("Bausteine der Unterseiten · " + os.path.basename(datei), flush=True)
    voll = MUSTER.replace("<main", "<header><h1>MoveEye</h1><!--NAV--></header><main")      # with tabs: gets the shell (639zzzzx)
    ohne = ns["render_page"](voll, "more")
    ok('id="ui-css"' not in ohne, "eine Seite, die nicht in UI_PAGES steht, bleibt wie sie ist")
    ns["UI_MUSTER"] = voll
    ns["UI_PAGES"].append("UI_MUSTER")
    seite = ns["render_page"](voll, "more")
    ok(seite.count('id="ui-css"') == 1 and seite.count('id="ui-js"') == 1 and seite.count('id="st-css"') == 1, "Seite aus UI_PAGES: Bausteine und Stil genau einmal")
    nackt = ns["ui_look"](re.sub(r"<script>/\*COMMON\*/</script>", "", MUSTER).replace("/*BASECSS*/", ns["BASE_CSS"]))
    seiten = {"/seite": seite, "/nackt": nackt}
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=["--no-sandbox"])

        def neu(pfad, stil="classic", hell=False, rot=False, breite=390, hoch=844):
            ctx = br.new_context(viewport={"width": breite, "height": hoch}, has_touch=breite < 800, reduced_motion="reduce")
            ctx.add_init_script("localStorage.setItem('mw-stil','%s');localStorage.setItem('mw-theme','%s');localStorage.setItem('mw-lang','de')" % (stil, "light" if hell else "dark"))
            pg = ctx.new_page()
            pg.fehler = []
            pg.on("pageerror", lambda e: pg.fehler.append(str(e)[:200]))
            ctx.route("**/*", lambda r: r.fulfill(status=200, content_type="text/html; charset=utf-8", body=seiten[r.request.url.split("muster.test", 1)[1].split("?")[0].split("#")[0]])
                      if r.request.url.split("muster.test", 1)[-1].split("?")[0].split("#")[0] in seiten else r.fulfill(status=200, content_type="application/json", body="{}"))
            pg.goto("http://muster.test" + pfad)
            pg.evaluate("([s, h, r]) => { document.documentElement.classList.toggle('mw-apple', s === 'apple'); document.documentElement.classList.toggle('sxnight', r); document.body.classList.toggle('light', h); }", [stil, hell, rot])
            pg.evaluate(BAU)
            return pg

        aufbau = {}
        for stil in ("classic", "apple"):
            for hell in (False, True):
                for breite in (320, 390, 820):
                    pg = neu("/nackt", stil, hell, breite=breite)
                    m, n = pg.evaluate(MASS), "%s %s %d px" % (stil, "hell" if hell else "dunkel", breite)
                    ok(m["quer"] <= 0 and not m["klein"] and not pg.fehler, n + ": kein seitliches Scrollen, Tippflächen ab 44 px, keine Fehler %s" % ([m["quer"], m["klein"], pg.fehler] if m["quer"] > 0 or m["klein"] or pg.fehler else ""))
                    ok(m["zeile"][1] >= 50 and m["ic"] == [30, 30] and m["haupt"][1] == 50 and m["rund"] == [72, 72] and m["seg"] >= 44, n + ": Masse der Bausteine %s" % ([m["zeile"], m["ic"], m["haupt"], m["seg"]],))
                    if breite == 390:
                        aufbau[(stil, hell)] = [x.split(":")[0] for x in m["folge"]]
                        soll = {("apple", False): ("rgb(28, 28, 30)", "rgb(10, 132, 255)"), ("apple", True): ("rgb(255, 255, 255)", "rgb(0, 122, 255)"),
                                ("classic", False): ("rgb(17, 24, 34)", "rgb(59, 140, 255)"), ("classic", True): ("rgb(255, 255, 255)", "rgb(31, 111, 235)")}[(stil, hell)]
                        ok((m["block"], m["akz"]) == soll and m["an"] == m["akz"], n + ": Farben des Stils %s" % ((m["block"], m["akz"]),))
                        if a.bilder:
                            os.makedirs(a.bilder, exist_ok=True)
                            pg.screenshot(path=os.path.join(a.bilder, "bausteine_%s_%s.png" % (stil, "hell" if hell else "dunkel")), full_page=True)
                    pg.context.close()
        ok(len({tuple(x) for x in aufbau.values()}) == 1, "derselbe Aufbau in Klassisch und Apple, dunkel und hell")
        for stil in ("classic", "apple"):
            pg = neu("/seite", stil, rot=True)
            f = pg.evaluate(MASS)["farben"]
            rgb = [[float(v) for v in re.findall(r"[\d.]+", x)[:3]] for x in f if x.startswith("rgb") and not x.endswith(", 0)")]
            boese = sorted({tuple(x) for x in rgb if x[2] > 90 or x[1] > 120})
            ok(not boese, "Nacht rot (%s): kein Blau, kein Weiss %s" % (stil, boese or ""))
            if a.bilder:
                pg.screenshot(path=os.path.join(a.bilder, "bausteine_%s_nacht.png" % stil), full_page=True)
            pg.context.close()

        pg = neu("/nackt", "apple")
        ok(pg.locator("#fremd b").count() == 0 and "<b>fremd</b>" in pg.locator("#fremd").inner_text(), "fremder Text bleibt Text")
        pg.locator("#seg button").nth(1).click()
        pg.locator("#seg button").nth(1).click()
        ok(pg.evaluate("W.seg") == "b" and pg.locator("#seg [aria-pressed=true]").count() == 1, "Segment: ein Tipp wählt, genau eines ist gewählt")
        pg.evaluate("W.seg = 0, W.set('c')")
        ok(pg.evaluate("W.seg") == 0 and pg.locator("#seg [aria-pressed=true]").inner_text() == "Rätoromanisch", "Segment: von aussen setzen meldet nichts")
        pg.locator("#sw").click()
        pg.locator("[role=checkbox]").click()
        pg.fill("#s", " Maus ")
        ok(pg.evaluate("[W.sw, W.tick, W.s]") == [False, True, "Maus"], "Schalter, Häkchen und Suche melden den Wert")
        ok(pg.locator("#prog").get_attribute("aria-valuenow") == "40" and pg.locator("#prog i").count() == 1 and pg.locator("#st .on").count() == 2 and pg.locator("#st [aria-current=step]").inner_text() == "Markieren", "Fortschritt und Schritte")
        # ohne Hülle
        pg.locator("#auf").click()
        ok(pg.locator("#mehr").is_visible() and not pg.locator("#ziel").is_visible() and pg.locator("#mehr .u-back").inner_text() == "‹ Mehr davon", "ohne Hülle: Ebene mit «‹ Titel»")
        pg.locator("[data-u-open=tief]").click()
        ok(pg.locator("#tief").is_visible() and not pg.locator("#mehr").is_visible(), "ohne Hülle: zweite Ebene")
        pg.locator("#tief .u-back").click()
        ok(pg.locator("#mehr").is_visible() and not pg.locator("#ziel").is_visible(), "ohne Hülle: ein Schritt zurück")
        pg.locator("#mehr .u-back").click()
        ok(pg.locator("#ziel").is_visible() and not pg.locator("#mehr").is_visible() and pg.locator(".u-back,.u-off").count() == 0, "ohne Hülle: danach wie vorher")
        ok(not pg.fehler, "keine JavaScript-Fehler %s" % (pg.fehler or ""))
        pg.context.close()
        # in der Hülle
        pg = neu("/seite", "apple")
        pg.locator("#auf").click()
        pg.wait_for_timeout(400)
        t = pg.locator("#mehr.fx-win > .fx-bar")
        ok(t.count() == 1 and "Mehr davon" in t.inner_text() and pg.locator("#mehr .u-back").count() == 0, "mit Hülle: Fenster mit Titel, keine zweite Zeile zurück")
        pg.evaluate("document.querySelector('#auf').click()")
        ok(pg.locator("#mehr > .fx-bar").count() == 1, "zweimal tippen öffnet nur einmal")
        pg.locator("[data-u-open=tief]").click()
        pg.wait_for_timeout(300)
        ok(pg.locator("#tief").is_visible(), "mit Hülle: zweite Ebene sichtbar")
        ok(pg.evaluate("(() => { const a = document.querySelector('#s'), c = getComputedStyle(a); return parseFloat(c.paddingLeft); })()") >= 36, "Suche: der Text beginnt neben der Lupe")
        if a.bilder:
            pg.screenshot(path=os.path.join(a.bilder, "bausteine_ebene.png"))
        pg.evaluate("UI.close('tief')")
        pg.wait_for_timeout(300)
        pg.evaluate("UI.close('mehr')")
        pg.wait_for_timeout(500)
        ok(not pg.locator("#mehr").is_visible() and pg.locator("#ziel").is_visible() and pg.locator("#mehr .fx-bar").count() == 0 and not pg.locator("#fx-dim").is_visible(), "mit Hülle: danach wie vorher")
        ok(not pg.fehler, "keine JavaScript-Fehler %s" % (pg.fehler or ""))
        br.close()
    print("Bausteine-Test:", "OK" if not FEHLER else "%d Fehler: %s" % (len(FEHLER), " · ".join(FEHLER)))
    sys.stdout.flush()
    os._exit(1 if FEHLER else 0)


if __name__ == "__main__":
    main()
