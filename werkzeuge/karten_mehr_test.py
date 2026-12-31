#!/usr/bin/env python3
"""Test Paket «Karten» (Teil 639wm, Besitzer 15.12.2026 23:18): offene Karten heben sich ab, «Mehr» und «Werkzeuge» als Karten.

Entscheide des Besitzers (wörtlich bzw. am Beispielbild bestätigt, Codewort 15.12.2026 23:18):
  1. «Variante A + C»: offene Karte 2 px Rahmen in Akzentblau, Titel und ▾ in Akzentblau; die Zeilen auf einer dunkleren Fläche (eine
     Stufe dunkler als die Karte), 8 px Abstand zum Kartenrand, abgerundet, 3 px blauer Strich links. Geschlossene Karten wie 4.97.1.
     Gilt für Einstellungen, Schutz (Karten ab «Bei Alarm») und Sim.
  2. «ich möchte, dass du das auch unter Mehr übernimmst … aber nur ab dem Bereich Fragen und Assistenten. Also Unterwegs kannst du sein
     lassen.»
  3. «Die Werkzeugleiste» → Mehr › Werkzeuge: Gruppen als Karten wie in 2.

  python3 werkzeuge/karten_mehr_test.py [--datei X.py] [--bilder ORDNER]

Browser (Playwright, Handy 390 × 844 und iPad 820 × 1180, frischer Speicher; MoveEye im Testmodus wie der Rundgang durchklicken.py):
  /more: «Unterwegs» unverändert (keine Karte), ab «Fragen & Assistenten» jede Gruppe eine Karte (Rahmen, Symbol, Titel fett, graue Zeile
    = erste Einträge, ▸), beim ersten Aufruf zu, alle Einträge noch da (gleiche Zahl, gleiche Reihenfolge); Antippen öffnet, offen =
    Rahmen 2 px in Akzentblau, Titel blau, Zeilen auf --field mit 8 px Abstand und 3 px Strich links; nach Neuladen gemerkt.
  /tools: jede Überschrift eine Karte mit ihren Werkzeugen (gleiche Zahl), «Volle Leistung» bleibt oben, zu beim ersten Aufruf;
    ein Werkzeug antippen (Handy) öffnet es weiter wie bisher; iPad: die gewählte Zeile ist sichtbar (Karte geht auf).
  /settings: offene Karte und «Selbstdiagnose» offen heben sich gleich ab; geschlossene wie 4.97.1 (1 px Rahmen, Linie).
  /protect: hat die Seite Karten (ab 4.99.0), gilt dasselbe. Anleitung: Absatz «Karten» in de / en (fr / it / rm in HELP_X). Keine JS-Fehler.
"""
import argparse
import glob
import os
import re
import shutil
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import durchklicken as DK  # noqa: E402  (starts MoveEye in the test mode, the same way as the tour)

FEHLER = []


def ok(c, was):
    print(("  ✓ " if c else "  ✗ ") + was, flush=True)
    if not c:
        FEHLER.append(was)
    return c


def neueste():
    return max(glob.glob(os.path.join(DK.REPO, "webcam_bewegung_*_*_*.py")),
               key=lambda p: [int(x) for x in re.findall(r"(\d+)_(\d+)_(\d+)\.py$", p)[0]])


# the look of a card (closed or open): border, colours, the area of the rows
LOOK = r"""(sel) => {
  const cs = e => getComputedStyle(e), px = v => parseFloat(v) || 0;
  const vis = e => !!e && e.getClientRects().length > 0 && cs(e).display !== "none" && cs(e).visibility !== "hidden";
  const probe = v => { const d = document.createElement("div"); d.style.color = "var(" + v + ")"; document.body.appendChild(d);
    const c = cs(d).color; d.remove(); return c; };
  const bg = v => { const d = document.createElement("div"); d.style.background = "var(" + v + ")"; document.body.appendChild(d);
    const c = cs(d).backgroundColor; d.remove(); return c; };
  const acc = probe("--acc"), field = bg("--field");
  return [...document.querySelectorAll(sel)].filter(vis).map(c => {
    const d = c.matches("details") ? c : c.querySelector(":scope > details"), sm = d && d.querySelector(":scope > summary");
    const ti = sm && (sm.querySelector(".kmt > :first-child") || sm.querySelector(".lkt > .mgh") || sm.querySelector(".lkt > span[data-i18n]"));
    const sub = sm && sm.querySelector(".kms, .lks, #h-sum"), gi = sm && sm.querySelector(":scope > .gi");
    const body = d && (d.querySelector(":scope > .kmb") || d.querySelector(":scope > .mgl"));
    const r = c.getBoundingClientRect(), b = body && vis(body) ? body.getBoundingClientRect() : null, cc = cs(c);
    return {id: c.className, offen: !!d && d.open, rahmenFarbe: cc.borderTopColor, rahmen: px(cc.borderTopWidth),
      schatten: cc.boxShadow, acc, field, titel: ti ? ti.textContent.trim() : "", titelFarbe: ti ? cs(ti).color : "",
      fett: ti ? +cs(ti).fontWeight >= 600 : false, sub: sub ? sub.textContent.trim() : "", subGrau: sub && ti ? cs(sub).color !== cs(ti).color : false,
      sym: !!gi && vis(gi), pfeil: sm ? getComputedStyle(sm, "::after").content : "", pfeilFarbe: sm ? getComputedStyle(sm, "::after").color : "",
      bodyBg: body ? cs(body).backgroundColor : "", strich: body ? px(cs(body).borderLeftWidth) : 0, strichFarbe: body ? cs(body).borderLeftColor : "",
      abstand: b ? [Math.round(b.left - r.left), Math.round(r.right - b.right), Math.round(r.bottom - b.bottom)] : null,
      rund: body ? px(cs(body).borderTopLeftRadius) : 0};
  });
}"""


# 31.12.2026 (moveeye-9, part A): a group opens as a page at the same place (639zzzzzzzzzzzzzzyb) - before, the card unfolded where it stood
SEITE = r"""(sel) => { const vis = e => !!e && e.getClientRects().length > 0 && getComputedStyle(e).visibility !== "hidden", c = document.querySelector(sel), k = document.querySelector(".sg-kopf");
  const d = c.matches("details") ? c : c.querySelector(":scope > details"), nav = document.querySelector("header nav.nav a.on"), n = nav && nav.getBoundingClientRect(), b = k && k.querySelector("b");
  return {kopf: vis(k), zurueck: k ? k.querySelector("#sg-back").textContent.trim() : "", titel: b ? b.textContent.trim() : "", gross: b ? parseFloat(getComputedStyle(b).fontSize) : 0,
    offen: d.open && vis(d.querySelector(":scope > .mgl, :scope > .kmb, :scope > :not(summary)")), summary: vis(d.querySelector(":scope > summary")),
    andere: [...document.querySelectorAll("#ms-list > section.mg, main > section.mg, nav.tlist > section, #tm, #sk-top")].filter(e => e !== c && !e.contains(c) && vis(e)).length,
    leiste: !!n && n.height > 10 && n.bottom <= innerHeight && !!document.elementFromPoint(n.x + n.width / 2, n.y + n.height / 2).closest("header"), breit: document.documentElement.scrollWidth - innerWidth}; }"""


def seite_gut(pg, sel, titel, was):
    x = pg.evaluate(SEITE, sel)
    ok(x["kopf"] and x["zurueck"].startswith("‹ ") and x["titel"] == titel and x["gross"] >= 20, "%s: eigene Seite mit «‹ Zurück» und grossem Titel (%s)" % (was, x))
    ok(x["offen"] and not x["summary"] and x["andere"] == 0, "%s: nur diese Gruppe ist zu sehen, ganz offen" % was)
    ok(x["leiste"] and x["breit"] <= 0, "%s: die Reiter bleiben sichtbar, nichts seitlich zu scrollen" % was)


def zurueck_gut(pg, sel, was):
    pg.click("#sg-back"); pg.wait_for_timeout(500)
    ok(pg.evaluate("s => { const c = document.querySelector(s), d = c.matches('details') ? c : c.querySelector(':scope > details'); return !document.querySelector('.sg-kopf, .sg-on, .sg-pfad') && !d.open && c.getClientRects().length > 0; }", sel),
       "%s: «‹ Zurück» führt zur Übersicht, die Karte ist wieder zu" % was)


def zu_gut(x, was, dreh=False):          # dreh: «Selbstdiagnose» draws ▾ turned by -90° (450 details.card) = ▸
    ok(not x["offen"] and x["rahmen"] == 1 and x["rahmenFarbe"] != x["acc"] and ("▸" in x["pfeil"] or dreh) and x["titelFarbe"] != x["acc"],
       "%s zu: wie 4.97.1 (1 px Rahmen, ▸, Titel nicht blau) %s" % (was, "" if not x["offen"] and x["rahmen"] == 1 and ("▸" in x["pfeil"] or dreh) and x["titelFarbe"] != x["acc"] else x))


def browser(datei, bilder):
    tmp = tempfile.mkdtemp(prefix="mw_kartenmehr_")
    proc, base = DK.starten(datei, tmp, DK.freier_port())
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])

            def kontext(w=390, h=844, mobil=True):
                ctx = br.new_context(viewport={"width": w, "height": h}, is_mobile=mobil, has_touch=mobil, locale="de-CH",
                                     http_credentials={"username": "admin", "password": DK.PASSWORT})
                ctx.add_init_script("try{localStorage.setItem('mw-lang','de');localStorage.setItem('mw-sheet','full');"
                                    "localStorage.setItem('mw-tours-seen','[\"live\",\"protect\",\"history\",\"settings\",\"sim\",\"more\",\"cams\",\"tools\",\"play\"]');"
                                    "}catch(e){}")
                return ctx
            ctx = kontext()
            pg = ctx.new_page()
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)[:200]))

            def laden(u, warte=2500):
                pg.goto(base + u, wait_until="domcontentloaded"); pg.wait_for_timeout(warte)

            def bild(n):
                if bilder:
                    pg.screenshot(path=os.path.join(bilder, n + ".png"), full_page=True)

            # ---- /more ---------------------------------------------------------------------------------------------
            t0 = ctx.request.get(base + "/more").text()
            ohne = re.findall(r'<(?:a|button)\b[^>]*\bclass="mi"[^>]*>', t0)
            kenn = lambda h: (re.findall(r'\bid="([^"]+)"', h) or re.findall(r'\bhref="([^"]+)"', h) or [h])[0]
            laden("/more")
            m = pg.evaluate("""() => ({gruppen: [...document.querySelectorAll('main > section.mg')].map(s => [s.className, s.hidden]),
              mi: [...document.querySelectorAll('main .mi')].map(m => m.id || m.getAttribute('href') || ''), travelMi: [...document.querySelectorAll('main > section.mg-travel > .mgl > .mi')].length,
              h: document.documentElement.scrollHeight / innerHeight})""")
            kl = dict((c.split()[1], c) for c, _h in m["gruppen"])
            ok("kmc" not in kl.get("mg-travel", "kmc") and m["travelMi"] >= 4, "/more: «Unterwegs» bleibt wie es war (keine Karte, %d Einträge)" % m["travelMi"])
            ok("kmc" not in kl.get("mg-play", ""), "/more: «Spielen» (vor «Fragen & Assistenten») bleibt")
            ok(all("kmc" in kl.get(g, "") for g in ("mg-ask", "mg-help", "mg-device")), "/more: ab «Fragen & Assistenten» jede Gruppe eine Karte")
            fehlt = [kenn(h) for h in ohne if kenn(h) not in m["mi"]]
            reihe = [x for x in m["mi"] if x in [kenn(h) for h in ohne]]
            ok(len(ohne) >= 15 and not fehlt and reihe == [kenn(h) for h in ohne if kenn(h) in reihe],
               "/more: alle %d Einträge der Seite noch da, gleiche Reihenfolge %s" % (len(ohne), fehlt))
            K = pg.evaluate(LOOK, "main > section.kmc")
            ok(len(K) >= 3 and all(x["sym"] and x["fett"] and x["sub"] and x["subGrau"] for x in K),
               "/more: Karten mit Symbol, Titel fett, grauer Zeile («%s»)" % (K and K[0]["sub"]))
            for x in K:
                zu_gut(x, "/more «%s»" % x["titel"])
            ok(m["h"] <= 3.0, "/more: %.2f Bildschirme" % m["h"])
            bild("more_zu")
            pg.click("main > section.mg-help > details > summary"); pg.wait_for_timeout(400)
            seite_gut(pg, "main > section.mg-help", next(k["titel"] for k in K if "mg-help" in k["id"]), "/more «Hilfe & Drucken»")
            bild("more_offen")
            zurueck_gut(pg, "main > section.mg-help", "/more «Hilfe & Drucken»")
            laden("/more")
            ok(not pg.evaluate("() => [...document.querySelectorAll('main > section.kmc > details')].some(d => d.open)"), "/more: nach dem Neuladen die Übersicht, alle Karten zu")
            # «Unterwegs»: the first six, the rest under «Mehr Unterwegs»
            U = "() => [...document.querySelectorAll('.mg-travel > .mgl > .mi:not(.sg-mehr)')].filter(m => m.getClientRects().length).map(m => m.getAttribute('href'))"
            erst = pg.evaluate(U); pg.click(".mg-travel .sg-mehr"); pg.wait_for_timeout(400); rest = pg.evaluate(U)
            ok(len(erst) == 6 and len(rest) >= 2 and not set(erst) & set(rest), "/more: «Unterwegs» zeigt zuerst 6 Einträge, «Mehr Unterwegs» die anderen (%s | %s)" % (erst, rest))
            pg.go_back(); pg.wait_for_timeout(500); ok(pg.evaluate(U) == erst and "/more" in pg.url, "/more: «Zurück» des Browsers führt zur Übersicht")

            # ---- /tools --------------------------------------------------------------------------------------------
            t0 = ctx.request.get(base + "/tools").text()
            ohne = [t0.count('class="tli"'), t0.count('class="tlg"')]
            laden("/tools")
            t = pg.evaluate("""() => ({tli: document.querySelectorAll('nav.tlist .tli').length, karten: document.querySelectorAll('nav.tlist > section.kmc').length,
              lose: document.querySelectorAll('nav.tlist > .tli, nav.tlist > .tlg').length, tm: !!document.querySelector('nav.tlist > .tm'),
              tmOben: (document.querySelector('nav.tlist').firstElementChild || {}).id === 'tm'})""")
            ok(t["tli"] == ohne[0] and t["karten"] == ohne[1] and t["lose"] == 0, "/tools: %d Karten mit allen %d Werkzeugen" % (t["karten"], t["tli"]))
            ok(t["tm"] and t["tmOben"], "/tools: «Volle Leistung» bleibt oben")
            K = pg.evaluate(LOOK, "nav.tlist > section.kmc")
            ok(all(x["sym"] and x["fett"] and x["sub"] for x in K), "/tools: Karten mit Symbol, Titel, grauer Zeile («%s»)" % (K and K[0]["sub"]))
            for x in K:
                zu_gut(x, "/tools «%s»" % x["titel"])
            bild("tools_zu")
            pg.click("nav.tlist > section.kmc >> nth=0 >> summary"); pg.wait_for_timeout(400)
            seite_gut(pg, "nav.tlist > section.kmc", K[0]["titel"], "/tools «%s»" % K[0]["titel"])
            bild("tools_offen")
            pg.click("nav.tlist .tli[data-k='net']"); pg.wait_for_timeout(800)
            ok(pg.evaluate("() => { const s = document.getElementById('c-net'); return !!s && !s.hidden && s.getClientRects().length > 0; }"),
               "/tools: ein Werkzeug antippen öffnet es wie bisher")
            pg.click(".fx-win .fx-x"); pg.wait_for_timeout(600)
            ok(pg.evaluate("() => { const t = document.querySelector('.sg-kopf b'); return !!t && t.getClientRects().length > 0 && !document.querySelector('.fx-win'); }"), "/tools: «‹ Zurück» im Werkzeug führt in seine Gruppe")
            zurueck_gut(pg, "nav.tlist > section.kmc", "/tools")

            # ---- /settings -----------------------------------------------------------------------------------------
            laden("/settings")
            K = pg.evaluate(LOOK, "#ms-list > section.lkc")
            ok(len(K) >= 9, "/settings: %d Karten" % len(K))
            for x in K[:2]:
                zu_gut(x, "/settings «%s»" % x["titel"])
            pg.click("#ms-list section.mg >> nth=0 >> summary"); pg.wait_for_timeout(400)
            seite_gut(pg, "#ms-list > section.lkc", K[0]["titel"], "/settings «%s»" % K[0]["titel"]); zurueck_gut(pg, "#ms-list > section.lkc", "/settings")
            if pg.evaluate("() => !!document.querySelector('#hcard.lkc')"):
                if not pg.evaluate("() => document.getElementById('hcard').open"):     # (open at first when it has something to say)
                    zu_gut(pg.evaluate(LOOK, "#hcard.lkc")[0], "/settings «Selbstdiagnose»", True)
                    pg.click("#hcard > summary"); pg.wait_for_timeout(400)
                seite_gut(pg, "#hcard", "Selbstdiagnose", "/settings «Selbstdiagnose»")
            bild("settings_offen")

            # ---- /protect (cards from 4.99.0 on) -------------------------------------------------------------------
            laden("/protect")
            K = pg.evaluate(LOOK, "#ms-list > section.lkc")
            if K:
                zu_gut(K[0], "/protect «%s»" % K[0]["titel"])
                pg.click("#ms-list > section.lkc >> nth=0 >> summary"); pg.wait_for_timeout(400)
                seite_gut(pg, "#ms-list > section.lkc", K[0]["titel"], "/protect «%s»" % K[0]["titel"])
                bild("protect_offen")
            else:
                print("  · /protect: noch ohne Karten (kommen mit 4.99.0)")

            # ---- the manual --------------------------------------------------------------------------------------
            laden("/help")
            tx = pg.evaluate("() => [...document.querySelectorAll('#start-km')].map(p => p.textContent)")
            ok(tx and "Mehr" in tx[0] and "Werkzeuge" in tx[0], "Anleitung: Absatz «Karten» («%s…»)" % (tx and tx[0][:40]))
            ok(not errs, "keine JS-Fehler %s" % errs[:3])
            ctx.close()

            # (25.12.2026: «WLAN-Umgebung» is a link to «Verbindung» now, so another tool in a folded card)
            # ---- iPad: the list beside the tool, the picked tool's card opens -----------------------------------------
            ctx = kontext(820, 1180, False)
            pg = ctx.new_page()
            pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
            pg.goto(base + "/tools", wait_until="domcontentloaded"); pg.wait_for_timeout(2500)
            pg.evaluate("() => { const r = document.querySelector('.tli[data-k=\"audio\"]'); if (typeof pick === 'function') pick('audio'); }")
            pg.wait_for_timeout(600)
            ok(pg.evaluate("() => { const w = document.querySelector('.fx-win.fx-seite'), s = document.getElementById('c-audio'); return !!w && w.contains(s) && s.getClientRects().length > 0; }"),
               "iPad /tools: das gewählte Werkzeug öffnet als Seite")
            pg.goto(base + "/more", wait_until="domcontentloaded"); pg.wait_for_timeout(2000)
            ok(pg.evaluate("() => getComputedStyle(document.querySelector('main > section.mg-travel > .mgl')).display === 'grid'"),
               "iPad /more: «Unterwegs» weiter als Kacheln")
            if bilder:
                pg.screenshot(path=os.path.join(bilder, "ipad_more.png"), full_page=True)
            ok(not errs, "keine JS-Fehler (iPad) %s" % errs[:3])
            br.close()
    finally:
        proc.terminate()
        try:
            proc.wait(10)
        except Exception:
            proc.kill()
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--datei", default="")
    ap.add_argument("--bilder", default="")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei) if a.datei else neueste()
    if a.bilder:
        os.makedirs(a.bilder, exist_ok=True)
    print("Karten (Teil 639wm) mit %s" % os.path.basename(datei), flush=True)
    src = open(os.path.join(DK.REPO, "quelle", "639wm_karten_mehr.py"), encoding="utf-8").read()
    ok(all(("\n    \"%s\":" % L) in src for L in ("de", "en", "fr", "it", "rm")), "Anleitung «Karten» in 5 Sprachen")
    ok("PAGE_FILTERS.append(_pf_km)" in src and "zd_exec(KM_PY" in src, "Listen statt Hüllen (PAGE_FILTERS), Programmtext in der ZIP")
    browser(datei, a.bilder)
    print("\n%s: %d Fehler" % ("OK" if not FEHLER else "FEHLER", len(FEHLER)))
    sys.exit(1 if FEHLER else 0)


if __name__ == "__main__":
    main()
