#!/usr/bin/env python3
"""Test «Chatten mit Claude»: Vollbild aus dem Fenster von «Mehr» und zurück (4.66.0, Besitzer 09.12.2026) und die Prozentzahl unter 💰.

Fehler vorher: Mehr → «Chatten mit Claude» öffnet den Chat im Fenster (Symbol + Titel + rundes ×). ⛶ → Vollbild (/claude/voll im
ganzen Reiter), × im Vollbild → die nackte Seite /claude ohne Fenster, ohne Titel und ohne × (nur oben «‹ Mehr»).
Jetzt: × (oder ⛶) im Vollbild führt zurück nach «Mehr» und öffnet den Chat wieder im Fenster mit Titel und rundem ×; das × schliesst.
Ohne Fenster (Chat direkt geöffnet) bleibt alles wie bisher (× → /claude).

Wünsche 09.12.2026: unter 💰 die Prozentzahl, was vom Monatsbudget übrig ist (im Vollbild und im Gesicht-Modus auch im Fenster),
ohne Budget keine Zahl. Unterseiten ab Werk «Ganze Seite» (nichts gespeichert = «full»).
Ohne Cloud, ohne Internet. Browser Handy 390 × 844 (iPhone 13), Bildschirmfotos mit --bilder.

  python3 werkzeuge/claude_vollbild_zurueck_test.py [--datei X.py] [--bilder ORDNER]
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

FEHLER = K.FEHLER
ok = K.ok
WIN = """() => { const w = [...document.querySelectorAll('.fx-win')].find(x => x.getClientRects().length && !x.closest('.fx-park'));
  const f = w && w.querySelector('iframe'), b = w && w.querySelector('.fx-bar'), x = w && w.querySelector('.fx-x');
  let fp = ''; try { fp = f ? f.contentWindow.location.pathname : ''; } catch (e) {}
  return {open: !!w, path: location.pathname, frame: fp, title: b && b.querySelector('b') ? b.querySelector('b').textContent : '',
          ic: b && b.querySelector('.fx-ic') ? b.querySelector('.fx-ic').textContent : '', x: !!x && x.getBoundingClientRect().width >= 40,
          cls: w ? [...w.classList].filter(c => /^fx-(bottom|mid|side|full|seite)$/.test(c)).join('') : '', mode: window.MWFX ? MWFX.mode() : ''}; }"""
HEAD = """() => { const h = document.getElementById('ck-head'); if (!h || getComputedStyle(h).display === 'none') return null;
  const p = h.querySelector('.ck-hp'), e = h.firstChild, r = h.getBoundingClientRect();
  return {em: e ? e.textContent : '', pct: p ? p.textContent : '', below: !!p && !!p.textContent && p.getBoundingClientRect().top >= e.getBoundingClientRect().bottom - 2,
          right: r.right, w: innerWidth}; }"""


def frame(pg):
    for f in pg.frames:
        if "/claude" in f.url and "fenster=1" in f.url:
            return f
    return None


def teil(datei, tmp, bilder, budget):
    from playwright.sync_api import sync_playwright
    os.makedirs(bilder, exist_ok=True)
    cfg = {"blinki_cloud_fmt": "anthropic", "blinki_cloud_url": "http://127.0.0.1:9", "blinki_cloud_model": "claude-sonnet-5-5",
           "blinki_cloud_key": "sk-ant-test-0000000000000000", "claude_web_on": False, "claude_code_on": False}
    if budget:
        cfg["cloud_budget_usd"] = 10.0
    p, base, op = K.start_mw(datei, tmp, "ccvz" + ("b" if budget else "o"), cfg, model=False)
    tag = "mit Budget" if budget else "ohne Budget"
    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])
            dev = dict(pw.devices["iPhone 13"]); dev.pop("default_browser_type", None)
            ctx = br.new_context(http_credentials={"username": "admin", "password": K.PW}, color_scheme="dark", locale="de-CH", **dev)
            ctx.route(re.compile(r"^https?://(?!127\.0\.0\.1).*"), lambda rt: rt.abort())
            ctx.add_init_script("try { localStorage.setItem('mw-lang', 'de'); localStorage.setItem('mw-cc-face', '1');"
                                "localStorage.setItem('mw-tours-seen', '[\"live\",\"protect\",\"history\",\"settings\",\"sim\",\"more\",\"cams\"]') } catch (e) {}")
            pg = ctx.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
            pg.goto(base + "/more", wait_until="domcontentloaded")
            pg.wait_for_selector("#m-claude:not([hidden])", timeout=30000)
            K.weg(pg)
            ok(pg.evaluate("() => MWFX.mode()") == "full" and pg.evaluate("() => localStorage.getItem('mw-sheet')") is None,
               "%s: Unterseiten ab Werk «Ganze Seite» (4.66.0)" % tag)
            pg.locator("#m-claude").scroll_into_view_if_needed(); pg.locator("#m-claude").click()
            pg.wait_for_function("() => { const f = document.querySelector('.fx-win iframe'); try { return f && f.contentDocument && f.contentDocument.getElementById('cc-face') && !f.contentDocument.getElementById('cc-face').hidden; } catch (e) { return false; } }", timeout=30000)
            pg.wait_for_timeout(1500)
            w0 = pg.evaluate(WIN)
            ok(w0["open"] and w0["frame"] == "/claude" and w0["x"] and "Claude" in w0["title"] and w0["cls"] == "fx-seite",
               "%s: Mehr → Chat als Seite unter den Reitern mit Titel und «‹ Zurück» (%s)" % (tag, w0))
            f = frame(pg)
            hd = f.evaluate(HEAD) if f else None
            if budget:
                ok(hd and hd["em"] == "💰" and hd["pct"] == "100 %" and hd["below"], "%s: im Fenster (Gesicht-Modus) 💰 mit «100 %%» darunter (%s)" % (tag, hd))
            else:
                ok(hd and hd["em"] == "💰" and hd["pct"] == "", "%s: im Fenster 💰 ohne Zahl (%s)" % (tag, hd))
            ok(f is not None and not f.evaluate("() => !!document.getElementById('mf-mic')"), "%s: keine eigene 🎙 neben dem Gesicht" % tag)
            cg = pg.evaluate("() => { const b = document.getElementById('cgd-btn'); return b ? getComputedStyle(b).display : 'fehlt'; }")
            ok(cg in ("none", "fehlt"), "%s: 🤖 Claude-Führer deckt über dem Chat-Fenster nichts zu (%s)" % (tag, cg))
            pg.screenshot(path=os.path.join(bilder, "vz_1_fenster_%s.png" % ("budget" if budget else "ohne")))
            # ⛶ in the window: the whole tab, /claude/voll
            f.locator("#cc-full-in").click()
            pg.wait_for_url("**/claude/voll", timeout=15000)
            pg.wait_for_function("() => document.documentElement.classList.contains('cc-full') && document.getElementById('cc-full-x')", timeout=15000)
            pg.wait_for_timeout(1500)
            hv = pg.evaluate(HEAD)
            if budget:
                ok(hv and hv["pct"] == "100 %" and hv["below"] and hv["right"] <= hv["w"], "%s: Vollbild: 💰 mit «100 %%» darunter, kein Überlauf (%s)" % (tag, hv))
            pg.screenshot(path=os.path.join(bilder, "vz_2_vollbild_%s.png" % ("budget" if budget else "ohne")))
            # × in the full screen: back into the window of «Mehr» (title + round ×), not the bare page without ×
            pg.locator("#cc-full-x").click()
            pg.wait_for_url(re.compile(r".*/more(\?.*)?(#.*)?$"), timeout=15000)
            pg.wait_for_function("() => { const f = document.querySelector('.fx-win iframe'); try { return f && f.contentWindow.location.pathname === '/claude'; } catch (e) { return false; } }", timeout=20000)
            pg.wait_for_timeout(1500)
            w1 = pg.evaluate(WIN)
            ok(w1["open"] and w1["path"] == "/more" and w1["frame"] == "/claude" and w1["x"] and w1["title"] == "Chatten mit Claude",
               "%s: × im Vollbild → zurück im Fenster von «Mehr» mit Titel und rundem × (%s)" % (tag, w1))
            f = frame(pg)
            ok(f is not None and not f.evaluate("() => document.documentElement.classList.contains('cc-full')"), "%s: im Fenster nicht mehr Vollbild" % tag)
            pg.screenshot(path=os.path.join(bilder, "vz_3_zurueck_%s.png" % ("budget" if budget else "ohne")))
            pg.locator(".fx-win .fx-x").first.click(); pg.wait_for_timeout(900)
            ok(not pg.evaluate(WIN)["open"] and pg.evaluate("() => location.pathname") == "/more", "%s: × schliesst das Fenster, «Mehr» bleibt" % tag)
            # without the window (chat opened directly): as before, × → /claude
            pg.goto(base + "/claude/voll", wait_until="domcontentloaded")
            pg.wait_for_function("() => document.documentElement.classList.contains('cc-full')", timeout=15000)
            pg.locator("#cc-full-x").click(); pg.wait_for_timeout(800)
            ok(pg.evaluate("() => location.pathname") == "/claude" and not pg.evaluate("() => document.documentElement.classList.contains('cc-full')"),
               "%s: Vollbild direkt geöffnet: × → /claude wie bisher" % tag)
            ok(not errs, "%s: keine JS-Fehler %s" % (tag, errs[:2]))
            ctx.close(); br.close()
    finally:
        p.terminate()
        try:
            p.wait(20)
        except subprocess.TimeoutExpired:
            p.kill()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--bilder", default=os.path.join(tempfile.gettempdir(), "claude_vollbild_zurueck_bilder"))
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                               key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1])
    print("Chat: Vollbild aus dem Fenster und zurück, 💰 % · " + os.path.basename(datei), flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_ccvz_")
    try:
        teil(datei, tmp, a.bilder, True)
        teil(datei, tmp, a.bilder, False)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("Chat: Vollbild zurück: " + ("OK" if not FEHLER else "%d FEHLER" % len(FEHLER)) + " · Bilder: " + a.bilder)
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
