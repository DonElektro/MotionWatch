#!/usr/bin/env python3
"""Test MoveEye 4.97.1: Einstellungen als Gruppen-Karten, Gästeseite /info wieder offen (Teil 639wl + 639zzzg, Besitzer 15.12.2026).

Entscheide des Besitzers (Codewort 15.12.2026 17:39–17:40, einzeln freigegeben):
  1. «/info (Gästeseite, Version 2 und /info/): Das Einklappen aus 4.96.0 für /info wieder zurücknehmen – Seite wieder wie in 4.95.1.
     Die anderen Seiten bleiben unverändert. /info bleibt damit bewusst über 3 Bildschirme.»
  2. «Einstellungen: Gruppen-Köpfe als Karten wie in der bestätigten Skizze: jede Gruppe = Karte mit Rahmen, links ein Symbol, Titel
     fett, darunter eine kurze graue Zeile, was drin ist, rechts ▸/▾. Aufgeklappt: Karte umrahmt Kopf + die bisherigen Zeilen.
     «Selbstdiagnose» gleiches Aussehen. Weniger Abstand zwischen den Karten. Symbole folgen «Symbole: farbig / einfach».
     Verhalten bleibt: zu beim ersten Aufruf, Browser merkt sich auf/zu, 🔍 öffnet Treffer-Gruppen, Drucken alles offen.
     Desktop-Fenster: gleiches Aussehen, wenn sinnvoll machbar (Rahmen + Symbol).»
  (3. «Dasselbe Gerät?» als eine Karte pro Benutzer + Geräteart: werkzeuge/fernzugriff_geraete_test.py)

  python3 werkzeuge/einst_karten_test.py [--datei X.py] [--bilder ORDNER]

Browser (Playwright, Handy 390 × 844, frischer Speicher; MoveEye im Testmodus wie der Rundgang durchklicken.py):
  1. /info und /info/: keine Klappen (kein details.lki, kein LKFOLD), alle Abschnitte mit Titel offen sichtbar, länger als 3 Bildschirme
     (gewollt, in durchklicken_grenzen.json «laenge_ausnahmen»); die Anleitung nennt die Gästeseite nicht mehr als eingeklappt
  2. /settings: jede Gruppe eine Karte (Rahmen, Rundung, Symbol, Titel fett, graue Zeile mit den ersten Einträgen, ▸), alle zu, Abstand
     kleiner als 4.96.0 (Karte zu Karte höchstens 52 px statt 56 px), Seite unter 3 Bildschirmen; «Selbstdiagnose» gleich (Symbol,
     Titel ohne 🩺, graue Zeile ohne «· »); offen: Karte umrahmt Kopf + Zeilen (Zeilen wie vorher); gemerkt nach Neuladen; beforeprint
     alles offen; Symbole «einfach» = Linien-Symbole (svg) statt Emoji, auch bei «Selbstdiagnose»; graue Zeile = Titel der ersten Zeilen
  2b. /protect (4.99.0, Besitzer 15.12.2026 20:59: «die ersten zwei Bereiche, den Schutz und den Modus belassen und erst ab bei Alarm
     klappbar machen»): Karten ab «Bei Alarm» (Symbol, graue Zeile, zu, gemerkt), «Schutz» / «Modus» / Leiste oben unverändert offen
Fenster (echtes tkinter unter Xvfb, sonst «übersprungen»): jede Gruppe eine Karte mit Rahmen, Symbol (farbig = Akzent, einfach = grau),
  Titel und grauer Zeile; Zeilen darunter wie vorher.
"""
import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

import ausgelassen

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


KARTEN = r"""() => {
  const px = v => parseFloat(v) || 0, cs = e => getComputedStyle(e);
  const vis = e => !!e && e.getClientRects().length > 0 && cs(e).display !== "none" && cs(e).visibility !== "hidden";
  const secs = [...document.querySelectorAll("#ms-list > section.mg")].filter(vis);
  const one = (box, sm, ti, sub) => { const gi = sm && sm.querySelector(":scope > .gi"), c = cs(box), r = box.getBoundingClientRect();
    const ie = gi && gi.querySelector(".ie"), is = gi && gi.querySelector(".is");
    return {rahmen: px(c.borderTopWidth) >= 1 && c.borderTopStyle !== "none", rund: px(c.borderTopLeftRadius), top: r.top, h: r.height,
            sym: !!gi && vis(gi) && gi.getBoundingClientRect().left < r.left + 60, ie: !!ie && vis(ie), is: !!is && vis(is),
            titel: ti ? ti.textContent.trim() : "", fett: ti ? +cs(ti).fontWeight >= 600 : false, sub: sub ? sub.textContent.trim() : "",
            grau: sub ? cs(sub).color !== cs(ti).color : false, pfeil: sm ? getComputedStyle(sm, "::after").content : "",
            offen: box.tagName === "DETAILS" ? box.open : !!box.querySelector("details[open]")}; };
  const g = secs.map(s => one(s, s.querySelector("details.lkm > summary"), s.querySelector(".lkt > .mgh"), s.querySelector(".lkt > .lks")));
  const hc = document.getElementById("hcard"), hs = hc && hc.querySelector(":scope > summary");
  const h = hc && vis(hc) ? one(hc, hs, hs && hs.querySelector(".lkt > span[data-i18n]"), hs && hs.querySelector("#h-sum")) : null;
  return {g, h, hlkc: !!hc && hc.classList.contains("lkc"), screens: document.documentElement.scrollHeight / innerHeight};
}"""


def browser(datei, bilder):
    tmp = tempfile.mkdtemp(prefix="mw_einstkarten_")
    proc, base = DK.starten(datei, tmp, DK.freier_port())
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])

            def kontext(extra=""):
                ctx = br.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, locale="de-CH",
                                     http_credentials={"username": "admin", "password": DK.PASSWORT})
                ctx.add_init_script("try{localStorage.setItem('mw-lang','de');localStorage.setItem('mw-sheet','full');"
                                    "localStorage.setItem('mw-tours-seen','[\"live\",\"protect\",\"history\",\"settings\",\"sim\",\"more\",\"cams\",\"tools\",\"play\"]');"
                                    + extra + "}catch(e){}")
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

            # 1. /info: open again (as 4.95.1)
            for u in ("/info", "/info/"):
                laden(u)
                html = pg.content()
                z = pg.evaluate("""() => ({lki: document.querySelectorAll('details.lki, details[data-wk^="info-"]').length,
                  h2: [...document.querySelectorAll('main > section[id] h2')].filter(h => h.getClientRects().length && !h.closest('details:not([open])')).length,
                  alle: document.querySelectorAll('main > section[id] h2').length, h: document.documentElement.scrollHeight / innerHeight})""")
                ok(z["lki"] == 0 and "/*LKFOLD*/" not in html and "LK_INFO" not in html, "%s: keine Klappen mehr (wie 4.95.1)" % u)
                ok(z["alle"] >= 3 and z["h2"] == z["alle"], "%s: alle %d Abschnitte offen sichtbar" % (u, z["alle"]))
                ok(z["h"] > 3.0, "%s: %.1f Bildschirme – bewusst über 3 (Besitzer)" % (u, z["h"]))
            bild("info")
            import json
            G = json.load(open(os.path.join(HIER, "durchklicken_grenzen.json"), encoding="utf-8"))
            ok("/info" in (G.get("laenge_ausnahmen") or {}), "durchklicken_grenzen.json: /info als gewollte Ausnahme")
            laden("/help")
            t = pg.evaluate("() => (document.getElementById('start-lk') || {}).textContent || ''")
            ok(t and "Gästeseite" not in t and "Einstellungen" in t, "Anleitung: Einklappen ohne Gästeseite («%s…»)" % t[:40])

            # 2. /settings: the cards
            laden("/settings")
            k = pg.evaluate(KARTEN)
            g = k["g"]
            ok(len(g) >= 9, "/settings: %d Gruppen-Karten" % len(g))
            ok(all(x["rahmen"] and x["rund"] >= 10 for x in g), "jede Gruppe = Karte mit Rahmen und Rundung")
            ok(all(x["sym"] and x["ie"] and not x["is"] for x in g), "jede Karte: Symbol links (farbig)")
            ok(all(x["titel"] and x["fett"] for x in g), "Titel fett (%s)" % ", ".join(x["titel"] for x in g[:3]))
            ok(all(x["sub"] and x["grau"] for x in g), "graue Zeile mit den ersten Einträgen («%s»)" % g[0]["sub"])
            ok(all("▸" in x["pfeil"] for x in g) and not any(x["offen"] for x in g), "beim ersten Aufruf alle zu, ▸ rechts")
            ab = [g[i + 1]["top"] - g[i]["top"] for i in range(len(g) - 1)]
            ok(max(ab) <= 52, "weniger Abstand: Karte zu Karte %.0f–%.0f px (4.96.0: 56 px)" % (min(ab), max(ab)))
            ok(k["screens"] <= 3.0, "Seite zugeklappt %.2f Bildschirme (unter 3)" % k["screens"])
            h = k["h"]
            ok(k["hlkc"] and h and h["rahmen"] and h["sym"] and h["fett"] and abs(h["h"] - g[0]["h"]) <= 3 and abs(h["rund"] - g[0]["rund"]) <= 2,
               "«Selbstdiagnose» gleiches Aussehen (Höhe %s / %s px)" % (h and round(h["h"]), round(g[0]["h"])))
            ok(h and h["titel"] and "🩺" not in h["titel"] and (not h["sub"] or h["sub"].isdigit()), "«Selbstdiagnose»: «%s», daneben höchstens eine Zahl («%s»)" % (h and h["titel"], h and h["sub"]))
            # 02.01.2027 (Besitzer, moveeye-20): nur der Link, ohne Text darunter; eine rote Zahl erscheint nur bei Problemen
            zahl = lambda bad: pg.evaluate("""bad => { __health = bad; return new Promise(r => setTimeout(() => { const e = document.getElementById('h-sum'), t = document.querySelector('#hcard .lkt > span'), c = getComputedStyle(e),
              a = e.getBoundingClientRect(), b = t.getBoundingClientRect(); r({da: e.getClientRects().length > 0, tx: e.textContent, rot: c.backgroundColor, rechts: a.left >= b.right - 1 && a.top < b.bottom && a.bottom > b.top}); }, 3500)); }""", bad)
            pg.evaluate("""() => { window.__health = 0; const f = window.fetch; window.fetch = async (u, o) => { const r = await f(u, o); if (typeof u !== 'string' || u.indexOf('/api/state') !== 0) return r;
              const j = await r.json(); j.state.health = {bad: window.__health, warn: 2, ok: 9}; return new Response(JSON.stringify(j), {headers: {'Content-Type': 'application/json'}}); }; }""")
            n0, n3 = zahl(0), zahl(3)
            ok(not n0["da"] and not n0["tx"], "ohne Problem: keine Zahl, auch nicht bei Hinweisen")
            ok(n3["da"] and n3["tx"] == "3" and n3["rechts"] and n3["rot"] == "rgb(217, 45, 32)", "3 Probleme: rote «3» rechts vom Titel, nichts darunter %s" % n3)
            bild("settings_diagnose_3"); pg.reload(wait_until="domcontentloaded"); pg.wait_for_selector("#ms-list section.mg.lkc", timeout=40000); pg.wait_for_timeout(1200)
            bild("settings_zu")
            # 31.12.2026 (moveeye-9, part A): a tap opens the group as a page of its own (#g=…); nothing is remembered as «open» any more
            pg.click("#ms-list section.mg >> nth=0 >> summary"); pg.wait_for_timeout(400)
            o = pg.evaluate("""() => { const s = document.querySelector('#ms-list section.mg'), r = s.getBoundingClientRect();
              const ms = [...s.querySelectorAll('.mgl > .mi')].filter(m => !m.hidden && m.getClientRects().length);
              return {n: ms.length, drin: ms.every(m => { const q = m.getBoundingClientRect(); return q.top >= r.top && q.bottom <= r.bottom + 1 && q.left >= r.left; }),
                      hoch: ms.length ? Math.round(ms[0].getBoundingClientRect().height) : 0, zu: JSON.parse(localStorage.getItem('mwbau-zu') || '{}'),
                      wk: s.querySelector('details.lkm').dataset.wk}; }""")
            ok(o["n"] >= 3 and o["drin"], "offen: die Seite zeigt %d Zeilen" % o["n"])
            ok(o["hoch"] >= 56, "Zeilen-Aussehen unverändert (Zeile %d px hoch)" % o["hoch"])
            ok(o["wk"] not in o["zu"] and pg.evaluate("() => MWSG.zeigt()") == [o["wk"], ""] and "#g=" in pg.url, "die Gruppe ist eine Seite mit eigener Adresse, nicht als «offen» gemerkt (%s)" % pg.url)
            bild("settings_offen")
            pg.reload(wait_until="domcontentloaded"); pg.wait_for_timeout(3500)
            ok(pg.evaluate("() => MWSG.zeigt()") == [o["wk"], ""], "neu geladen mit dieser Adresse: dieselbe Seite (%s)" % pg.url)
            pg.click("#sg-back"); pg.wait_for_timeout(500)
            ok(pg.evaluate("() => MWSG.zeigt()") is None and "#" not in pg.url and pg.evaluate("() => [...document.querySelectorAll('#ms-list details.lkm')].every(d => !d.open)"), "«‹ Zurück»: die Übersicht, alle Karten zu (%s)" % pg.url)
            pg.evaluate("() => window.dispatchEvent(new Event('beforeprint'))")
            ok(pg.evaluate("() => [...document.querySelectorAll('#ms-list details.lkm')].every(d => d.open)"), "Drucken: alles offen")
            pg.evaluate("() => window.dispatchEvent(new Event('afterprint'))")
            ok(pg.evaluate("() => [...document.querySelectorAll('#ms-list details.lkm')].every(d => !d.open)"), "nach dem Drucken wieder wie vorher")
            # what older versions remembered as open (in the browser and on the MoveEye) opens no card any more; a page opened early stays when the kept view answers late
            pg.evaluate("wk => fetch('/api/ansicht', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({seite: 'settings', offen: ['wk:' + wk], zu: []})})", o["wk"])
            ctx2 = kontext("localStorage.setItem('mwbau-zu',JSON.stringify({[%s]:true,'ms-sec:Recording':true}));" % json.dumps(o["wk"]))
            ctx2.add_init_script("(() => { const f = window.fetch; window.SPAET = 0; window.fetch = (u, p) => { const g = f(u, p); return String(u).includes('/api/ansicht') && !(p && p.method === 'POST')"
                                 " ? g.then(r => new Promise(k => setTimeout(() => { window.SPAET = 1; k(r); }, 5000))) : g; }; })()")
            p2 = ctx2.new_page(); p2.goto(base + "/settings", wait_until="domcontentloaded"); p2.wait_for_timeout(2500)
            G_ = "() => [...document.querySelectorAll('#ms-list section.mg')].filter(s => s.querySelector('details.lkm').open).length"
            a_ = p2.evaluate(G_); frueh = p2.evaluate("SPAET") == 0
            p2.click("#ms-list section.mg >> nth=1 >> summary"); p2.wait_for_timeout(300); b_ = p2.evaluate("() => MWSG.zeigt()")
            p2.wait_for_function("() => SPAET === 1", timeout=20000); p2.wait_for_timeout(1000); c_ = p2.evaluate("() => MWSG.zeigt()")
            ok(frueh and a_ == 0 and b_ and b_ == c_ and p2.evaluate(G_) == 1, "früher Gemerktes öffnet keine Karte, die späte Antwort ändert nichts an der offenen Seite (%s, %s, %s)" % (a_, b_, c_))
            ctx2.close(); laden("/settings")
            pg.click("#ms-find"); pg.wait_for_timeout(300); pg.fill("#ms-qi", "akku"); pg.wait_for_timeout(600)
            ok(pg.evaluate("() => { const v = [...document.querySelectorAll('#ms-list section.mg')].filter(s => s.getClientRects().length);"
                           " return v.length > 0 && v.every(s => s.querySelector('details.lkm').open); }"), "🔍 «akku»: Treffer-Gruppen offen")
            # 2b. /protect (4.99.0, Besitzer 15.12.2026 20:59): «Schutz» und «Modus» oben bleiben wie sie sind, Karten ab «Bei Alarm»
            laden("/protect")
            pk = pg.evaluate("""() => { const L = document.getElementById('ms-list'), top = document.getElementById('sk-top');
              const cs = [...document.querySelectorAll('#ms-list > section.lkc')];
              return {n: cs.length, erste: cs.length ? cs[0].querySelector('.lkt > .mgh').textContent.trim() : '',
                      sym: cs.every(c => c.querySelector('summary > .gi')), sub: cs.every(c => (c.querySelector('.lks') || {}).textContent),
                      zu: cs.every(c => !c.querySelector('details.lkm').open),
                      oben: !!top && !top.closest('details') && top.getClientRects().length > 0,
                      modus: [...document.querySelectorAll('#sk-mode .mode-grid button')].filter(e => e.getClientRects().length && !e.closest('details')).length,
                      leiste: [...document.querySelectorAll('a,button')].filter(e => /Zonen/.test(e.textContent) && e.getClientRects().length).length}; }""")
            ok(pk["n"] >= 4 and pk["erste"] == "Bei Alarm", "/protect: %d Karten, die erste «%s»" % (pk["n"], pk["erste"]))
            ok(pk["sym"] and pk["sub"] and pk["zu"], "/protect: Karten mit Symbol + grauer Zeile, beim ersten Aufruf zu")
            ok(pk["oben"] and pk["modus"] >= 4 and pk["leiste"] >= 1, "/protect: «Schutz» und «Modus» offen wie bisher (%d Modus-Kacheln), Leiste oben bleibt" % pk["modus"])
            bild("protect_zu")
            pg.click("#ms-list section.lkc >> nth=0 >> summary"); pg.wait_for_timeout(400)
            w = pg.evaluate("() => document.querySelector('#ms-list section.lkc details.lkm').dataset.wk")
            laden("/protect")
            ok(not pg.evaluate("id => document.querySelector('details[data-wk=\"' + id + '\"]').open", w), "/protect: neu geladen wieder die Übersicht (%s)" % w)
            ok(not errs, "keine JS-Fehler %s" % (errs[:3] if errs else ""))
            ctx.close()
            # symbols «einfach» (plain)
            ctx = kontext("localStorage.setItem('mw-icons','plain');")
            pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
            laden("/settings")
            k = pg.evaluate(KARTEN)
            ok(all(x["sym"] and x["is"] and not x["ie"] for x in k["g"]) and k["h"] and k["h"]["is"],
               "Symbole «einfach»: Linien-Symbole in jeder Karte und bei «Selbstdiagnose»")
            bild("settings_einfach")
            ctx.close()
            # the grey line = the titles of the first rows the page shows (so it is in every language what the rows say)
            ctx = kontext()
            pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
            laden("/settings")
            gl = pg.evaluate("""() => [...document.querySelectorAll('#ms-list > section.lkc')].map(s => { const m0 = [...s.querySelectorAll('.mgl > .mi')]
              .filter(m => !m.hidden && !m.classList.contains('ms-fach') && !m.classList.contains('sg-mehr')), an = m0.filter(m => !m.classList.contains('ms-aus'));   // not what lies in the drawer «Ausgeschaltet» (29.12.2026)
              const ns = (an.length ? an : m0).map(m => m.querySelector(':scope > span > b').textContent.trim()).filter(Boolean);
              return [s.querySelector('.lks').textContent, ns.slice(0, 3).join(', ') + (ns.length > 3 ? ' …' : '')]; })""")
            ok(gl and all(x[0] == x[1] for x in gl), "graue Zeile = Titel der ersten Zeilen, ohne das Fach «Ausgeschaltet» (folgt Sprache, Einfach / Experte)")
            ok(not errs, "keine JS-Fehler (einfach) %s" % (errs[:3] if errs else ""))
            ctx.close()
            br.close()
    finally:
        proc.terminate()
        try:
            proc.wait(10)
        except Exception:
            proc.kill()
        shutil.rmtree(tmp, ignore_errors=True)


def fenster_innen(datei, bilder):
    os.environ["MOTIONWATCH_HOME"] = tempfile.mkdtemp(prefix="mw_einstkarten_tk_")
    ns = {"__name__": "mw_einstkarten_tk", "__file__": os.path.abspath(datei)}
    exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
    ok(ns["GUI_OK"], "tkinter geladen (GUI_OK)")
    import tkinter as tk
    App, CFG, C, tr = ns["App"], ns["CFG"], ns["C"], ns["tr"]
    ns["save_settings"] = ns["save_settings_now"] = lambda *a, **k: None
    root = tk.Tk(); root.geometry("440x1400")
    try:
        ns["apply_theme"]()
    except Exception:
        pass
    a = object.__new__(App); a.root = root; a.status_labels = {}; a.tab = "settings"
    a.search_var = tk.StringVar(value=""); a.search_ph = tk.Label(root)
    a.is_shown = lambda v: True
    a._panel = lambda parent: tk.Frame(parent, bg=C["panel"])
    a._build_section = lambda sec, body: None
    a._rebuild = lambda: None
    CFG["lang"] = "de"
    for modus in ("color", "plain"):
        CFG["web_ui"] = dict(CFG.get("web_ui") or {}, **{"mw-icons": modus})
        for w in root.winfo_children():
            if w is not a.search_ph:
                w.destroy()
        inner = tk.Frame(root, bg=C["bg"]); inner.pack(fill="both", expand=True, padx=8, pady=8)
        groups = ns["mf_groups"]("settings", [list(g) for g in ns["TK_GROUPS"]])
        ok(a._ms_tk_rows(inner, "settings", groups) is True, "[%s] Fenster: Einstellungen als Zeilen" % modus)
        root.update()
        karten = [c for c in a._ms_box.winfo_children() if c.winfo_class() == "Frame"]
        ok(len(karten) >= 9 and all(int(c.cget("highlightthickness")) == 1 for c in karten), "[%s] Fenster: %d Gruppen-Karten mit Rahmen" % (modus, len(karten)))
        kopf = [c.winfo_children()[0] for c in karten]
        sym = [k_.winfo_children()[0] for k_ in kopf]
        col = C["mut"] if modus == "plain" else C["acc"]
        ok(all(s_.cget("text") and s_.cget("text") != "•" and s_.cget("fg") == col for s_ in sym),
           "[%s] Fenster: Symbol links (%s), Farbe nach «Symbole»" % (modus, " ".join(s_.cget("text") for s_ in sym)))
        tx = [[w.cget("text") for w in k_.winfo_children()[1].winfo_children()] for k_ in kopf]
        ok(all(len(t_) == 2 and t_[0] and t_[1] for t_ in tx), "[%s] Fenster: Titel + graue Zeile («%s» / «%s»)" % (modus, tx[0][0], tx[0][1]))
        ok(len(a._ms_rows) >= 15, "[%s] Fenster: Zeilen wie vorher (%d)" % (modus, len(a._ms_rows)))
        if bilder:
            try:
                from PIL import ImageGrab
                root.update(); time.sleep(0.3); root.update()
                x, y = root.winfo_rootx(), root.winfo_rooty()
                ImageGrab.grab(bbox=(x, y, x + 440, y + 1400)).save(os.path.join(bilder, "fenster_%s.png" % modus))
            except Exception as e:
                print("  (kein Bild: %s)" % e)
        inner.destroy()
    root.destroy()
    return 1 if FEHLER else 0


def fenster(datei, bilder):
    if subprocess.run([sys.executable, "-c", "import tkinter"], capture_output=True).returncode != 0:
        print("Fenster übersprungen: dieses Python hat kein tkinter")
        ausgelassen.melden("Pi-Fenster", "tkinter fehlt")
        return
    env = dict(os.environ)
    xv = None
    if not env.get("DISPLAY"):
        if not shutil.which("Xvfb"):
            print("Fenster übersprungen: kein DISPLAY und kein Xvfb")
            ausgelassen.melden("Pi-Fenster", "Xvfb fehlt")
            return
        n = 70 + os.getpid() % 30
        xv = subprocess.Popen(["Xvfb", ":%d" % n, "-screen", "0", "1024x1500x24"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1.0); env["DISPLAY"] = ":%d" % n
    try:
        rc = subprocess.run([sys.executable, os.path.abspath(__file__), "--innen", "--datei", datei] + (["--bilder", bilder] if bilder else []),
                            env=env, timeout=600).returncode
    finally:
        if xv is not None:
            xv.terminate()
    ok(rc == 0, "Fenster (tkinter unter Xvfb)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--bilder", default="")
    ap.add_argument("--innen", action="store_true")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or neueste())
    if a.bilder:
        os.makedirs(a.bilder, exist_ok=True)
    if a.innen:
        return fenster_innen(datei, a.bilder)
    print("Einstellungen als Karten, /info offen · " + os.path.basename(datei), flush=True)
    browser(datei, a.bilder)
    fenster(datei, a.bilder)
    print("\n%s" % ("OK" if not FEHLER else "FEHLER: %d\n  - %s" % (len(FEHLER), "\n  - ".join(FEHLER))))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
