#!/usr/bin/env python3
"""Test Guthaben-Balken (Teil 639zzzzk_claude_zz_kosten, Besitzer 07.12.2026) – Ersatz-Cloud, nie das echte Internet.

  Chat «Chatten mit Claude»: «💰 $3.20 von $4.00 · 80 %» mit Balken, gut lesbar (Schrift = Textfarbe, nicht Link-Blau) in Hell und Dunkel.
  Statusleiste der Hauptseite: Feld «💰 80 %» mit Mini-Balken, antippen öffnet den Chat, nur für den Administrator, ohne Budget nicht da.
  100 % = Monatsbudget (Besitzer 08.12.2026): «$3.20 von $4.00 übrig · 80 %»; Farben: grün ≥ 30 %, gelb < 30 %, rot < 10 %
  (80 / 30 / 29 / 10 / 9 %); höheres Budget = Balken folgt sofort (keine «Aufladung» mehr). 61.42 von 190 = 32 %: Selbsttest von ck_gauge.
  Handy 390 × 844: kein waagrechter Überlauf.

  python3 werkzeuge/claude_guthaben_test.py [--datei X.py] [--bilder ORDNER]
"""
import argparse
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import ki_test as K  # noqa: E402
import claude_kosten_test as T  # noqa: E402

FEHLER = K.FEHLER
ok = K.ok

# what the page computes: the bar colour (and the colour it should have), the text colour against --txt
JS_CHIP = """() => { const c = document.getElementById('ck-chip'); if (!c) return null;
  const b = c.querySelector('.ck-gb b'), pr = document.createElement('span'); document.body.appendChild(pr);
  const col = v => { pr.style.color = 'var(' + v + ')'; return getComputedStyle(pr).color; };
  const r = {txt: c.textContent, cls: c.className, bar: b ? b.style.width : '', bg: b ? getComputedStyle(b).backgroundColor : '',
             grn: col('--grn'), yel: col('--yel'), red: col('--red'), fg: getComputedStyle(c.querySelector('.ck-gt') || c).color, want: col('--txt'),
             href: c.getAttribute('href'), sw: document.documentElement.scrollWidth};
  pr.remove(); return r; }"""
JS_HEAD = """() => { const b = document.getElementById('b-ck'); if (!b) return null; const m = b.querySelector('.ck-mb b'), ch = document.querySelector('header>.chips');
  const pr = document.createElement('span'); document.body.appendChild(pr); const col = v => { pr.style.color = 'var(' + v + ')'; return getComputedStyle(pr).color; };
  const r = b.getBoundingClientRect();
  const o = {vis: !b.hidden && getComputedStyle(b).display !== 'none' && r.width > 0, txt: b.textContent, cls: b.className, bar: m ? m.style.width : '', title: b.title,
          fg: getComputedStyle(b).color, grn: col('--grn'), yel: col('--yel'), red: col('--red'), right: r.right,
          sw: document.documentElement.scrollWidth, chipsH: ch ? ch.getBoundingClientRect().height : 0}; pr.remove(); return o; }"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--bilder", default=os.path.join(tempfile.gettempdir(), "claude_guthaben_bilder"))
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                               key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1])
    print("Guthaben-Balken · " + os.path.basename(datei), flush=True)
    os.makedirs(a.bilder, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="mw_gh_")
    cl = T.Cloud()
    cfg = {"blinki_cloud_fmt": "anthropic", "blinki_cloud_url": cl.url, "blinki_cloud_model": "claude-sonnet-5-5", "blinki_cloud_key": T.KEY,
           "claude_files_on": False, "claude_code_on": False, "claude_web_on": False, "cloud_budget_usd": 0.0}
    p, base, op = K.start_mw(datei, tmp, "gcfg", cfg, model=False)
    try:
        api = lambda path, d=None, u="admin", pw=K.PW: K.http_api(op, base, path, d, u, pw)
        budget = lambda b: api("/api/cloud/kosten", {"action": "set", "budget": b})
        c, r = api("/api/claude/ask", {"q": "TEUER bitte"})                     # 0.80 USD spent
        for _i in range(150):
            c, v = api("/api/cloud/kosten?kurz=1")
            if v.get("ck", {}).get("spent", 0) > 0:
                break
            K.time.sleep(0.2)
        ok(abs(v["ck"]["spent"] - 0.8) < 1e-6 and v["ck"]["full"] is None, "ohne Budget: kein Guthaben bekannt (%s)" % v.get("ck"))
        budget(4.8)
        v = api("/api/cloud/kosten?kurz=1")[1]["ck"]
        ok(v["full"] == 4.8 and v["gpct"] == 83 and v["lvl"] == "g", "100 %% = Budget: $4.00 von $4.80 = 83 %% (%s)" % v)
        for b, pct, lv in ((0.8 / 0.7, 30, "g"), (0.8 / 0.71, 29, "y"), (0.8 / 0.9, 10, "y"), (0.8 / 0.91, 9, "r")):
            budget(round(b, 4))
            v = api("/api/cloud/kosten?kurz=1")[1]["ck"]
            ok(v["gpct"] == pct and v["lvl"] == lv and v["full"] == round(b, 4), "Grenze %d %% → %s (%s)" % (pct, lv, v))
        c, g = api("/api/cloud/kosten?kurz=1", None, "gast", "gast-pw-123")
        ok(c == 403 and "full" not in g, "Gast: Guthaben gesperrt (%d)" % c)
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])

            def ctx_for(user, upw, scheme="dark"):
                ctx = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True, color_scheme=scheme,
                                     http_credentials={"username": user, "password": upw}, locale="de-CH")
                ctx.route(re.compile(r"^https?://(?!127\.0\.0\.1).*"), lambda r: r.abort())
                ctx.add_init_script("try{localStorage.setItem('mw-cc-top-open','1')}catch(e){}")   # 4.55: the upper block of the chat open (closed by default)
                # the coach-mark tour (516, #g2-ov over everything) can start after K.weg() and would catch the taps: seen from the start
                ctx.add_init_script("try{localStorage.setItem('mw-tours-seen','[\"live\",\"more\",\"guest\",\"settings\",\"rec\",\"history\","
                                    "\"sim\",\"protect\",\"zones\",\"cams\",\"place\",\"tools\"]')}catch(e){}")
                pg = ctx.new_page(); errs = []
                pg.on("pageerror", lambda e: errs.append(str(e)))
                return ctx, pg, errs

            def chat(pg, want_txt):
                pg.goto(base + "/claude", wait_until="domcontentloaded")
                pg.wait_for_function("(w) => { const c = document.getElementById('ck-chip'); return c && c.textContent.includes(w); }", arg=want_txt, timeout=30000)
                K.weg(pg)
                return pg.evaluate(JS_CHIP)

            def head(pg, want_txt):
                pg.goto(base + "/", wait_until="domcontentloaded")
                pg.wait_for_function("(w) => { const b = document.getElementById('b-ck'); return b && !b.hidden && b.textContent.includes(w); }", arg=want_txt, timeout=40000)
                K.weg(pg)
                return pg.evaluate(JS_HEAD)

            ctx, pg, errs = ctx_for("admin", K.PW)
            # 80 % (green), 20 % (yellow), 9 % (red): 100 % = the budget per month, 0.80 spent
            for b, left, pct, lv, cls in ((4.0, "$3.20", 80, "grn", "badge ck-g"), (1.0, "$0.20", 20, "yel", "badge ck-y"), (0.88, "$0.08", 9, "red", "badge ck-r")):
                budget(b)
                x = chat(pg, "%s von $%.2f übrig · %d %%" % (left, b, pct))
                ok(x["bar"] == "%d%%" % pct and x["bg"] == x[lv] and x["fg"] == x["want"] and x["href"] == "/claude/kosten" and x["sw"] <= 390,
                   "Chat %d %%: «%s», Balken %s, Farbe %s, Schrift = Textfarbe" % (pct, x["txt"][:60], x["bar"], lv))
                if pct == 9:
                    ok("Über 80 %" in x["txt"], "rot: bestehende Warnung «Über 80 % des Budgets verbraucht» dabei")
                if pct == 80:
                    pg.screenshot(path=os.path.join(a.bilder, "guthaben_chat_handy_dunkel.png"))
                    pg.evaluate("() => { document.body.classList.add('light'); }")
                    y = pg.evaluate(JS_CHIP)
                    ok(y["fg"] == y["want"] and y["fg"] != x["fg"], "Hell: Schrift = Textfarbe (%s)" % y["fg"])
                    pg.screenshot(path=os.path.join(a.bilder, "guthaben_chat_handy_hell.png"))
                if pct == 9:
                    pg.screenshot(path=os.path.join(a.bilder, "guthaben_chat_handy_rot.png"))
                h = head(pg, "💰\u202f%d\u202f%%" % pct)
                ok(h["vis"] and h["cls"].startswith(cls) and h["fg"] == h[lv] and h["bar"] == "%d%%" % pct and ("$%.2f übrig" % b) in h["title"] and h["sw"] <= 390
                   and h["right"] <= 390 and h["chipsH"] < 70,
                   "Statusleiste %d %%: «%s» %s, Mini-Balken %s, kein Überlauf (%d px) %s" % (pct, h["txt"].strip(), h["cls"], h["bar"], h["sw"], {k: h[k] for k in ("fg", lv, "right", "chipsH", "vis")}))
                if pct == 80:
                    pg.screenshot(path=os.path.join(a.bilder, "guthaben_statusleiste_handy.png"), clip={"x": 0, "y": 0, "width": 390, "height": 200})
                    o = pg.evaluate("() => { const n = document.querySelector('#b-ck .ck-n'); return !!n && getComputedStyle(n).display !== 'none'; }")
                    ok(o, "Statusleiste kompakt (Handy 390 px): «💰 80 %» mit Zahl neben dem Balken (4.77)")
                    if pg.evaluate("() => !!document.getElementById('mwb-sum')"):          # the phone: one status line, a tap shows all chips
                        pg.click("#mwb-sum"); pg.wait_for_function("() => document.body.classList.contains('mwb-sum-open')", timeout=5000)
                        o = pg.evaluate("""() => { const b = document.getElementById('b-ck'), n = b.querySelector('.ck-n'), r = b.getBoundingClientRect();
                            return {num: getComputedStyle(n).display !== 'none', w: r.width, sw: document.documentElement.scrollWidth}; }""")
                        ok(o["num"] and o["w"] > 0 and o["sw"] <= 390, "Statusleiste aufgeklappt: «💰 80 %%» mit Zahl, kein Überlauf %s" % o)
                        pg.screenshot(path=os.path.join(a.bilder, "guthaben_statusleiste_offen_handy.png"), clip={"x": 0, "y": 0, "width": 390, "height": 260})
                        # 4.77: the one fold knob (#mwb-g-chips): open -> folded; folded the line still shows «💰 80 %» (the chip itself)
                        pg.click("#mwb-g-chips"); pg.wait_for_function("() => !document.body.classList.contains('mwb-sum-open') && document.body.classList.contains('mwb-chips-off')", timeout=5000)
                        o = pg.evaluate("""() => { const b = document.getElementById('b-ck'), n = b.querySelector('.ck-n');
                            return {vis: getComputedStyle(b).display !== 'none', num: getComputedStyle(n).display !== 'none', txt: b.textContent}; }""")
                        ok(o["vis"] and o["num"], "Statusleiste zugeklappt: «💰 80 %%» bleibt mit Zahl sichtbar %s" % o)
                    pg.click("#b-ck"); pg.wait_for_url("**/claude", timeout=10000)
                    ok(True, "Statusleiste: antippen öffnet den Chat")
            # a higher budget: the bar follows at once (no «top-up» any more)
            budget(10.8)
            x = chat(pg, "$10.00 von $10.80 übrig · 93 %")
            ok(x["bar"] == "93%" and x["bg"] == x["grn"], "höheres Budget: 93 %% grün («%s»)" % x["txt"][:50])
            budget(1.0)
            x = chat(pg, "$0.20 von $1.00 übrig · 20 %")
            ok(x["bar"] == "20%" and x["bg"] == x["yel"], "tieferes Budget: 20 %% gelb, nichts gemerkt («%s»)" % x["txt"][:50])
            # no budget -> no known credit: no field in the status bar, no bar in the chat
            budget(0)
            pg.goto(base + "/", wait_until="domcontentloaded")
            pg.wait_for_function("() => typeof HDR_STATE !== 'undefined' && document.getElementById('b-ok') && !document.getElementById('b-conn').textContent.includes('…')", timeout=30000)
            K.time.sleep(2)
            h = pg.evaluate(JS_HEAD)
            ok(h and not h["vis"], "ohne Budget: kein Feld in der Statusleiste")
            ok(not errs, "Admin: keine JS-Fehler %s" % errs[:2])
            ctx.close()
            budget(10.2)
            # not the administrator: no field, no request for the credit
            ctx, pg, errs = ctx_for("gast", "gast-pw-123")
            asked = []
            pg.on("request", lambda r: asked.append(r.url) if "/api/cloud/kosten" in r.url else None)
            pg.goto(base + "/", wait_until="domcontentloaded")
            pg.wait_for_function("() => { const c = document.getElementById('b-conn'); return c && /verbunden|connected/.test(c.textContent); }", timeout=30000)
            K.time.sleep(3)
            h = pg.evaluate(JS_HEAD)
            ok(h is not None and not h["vis"] and not asked, "Gast: kein Feld in der Statusleiste, keine Abfrage (%s)" % asked[:1])
            ok(not errs, "Gast: keine JS-Fehler %s" % errs[:2])
            ctx.close()
            br.close()
    finally:
        p.terminate()
        try:
            p.wait(20)
        except subprocess.TimeoutExpired:
            p.kill()
        cl.httpd.shutdown()
        shutil.rmtree(tmp, ignore_errors=True)
    print("Bilder: " + a.bilder)
    print("Guthaben-Balken: " + ("OK" if not FEHLER else "%d FEHLER" % len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
