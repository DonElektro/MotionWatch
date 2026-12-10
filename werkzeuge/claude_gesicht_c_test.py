#!/usr/bin/env python3
"""Test «Roboter-Gespräch: Anordnung C» (Teil 639zzzzk_claude_zzzzzz_roboter, Gesicht v3 aus 639zzzzk_claude_zz_gesicht) – Ersatz-Cloud
(dieselbe wie claude_zeigen_test.py: show_media mit Rucksack-Foto, Aufnahme, Kamerabild), nie das echte Internet.

  - ab 4.66.0 (Besitzer 09.12.2026): keine eigene 🎙, «📝 Untertitel» unter dem Kopf, die Sprechblase beginnt oben neben dem Kopf und
    läuft darunter über die ganze Breite bis zum Eingabefeld (langer Text fliesst um den Kopf, die Seite blättert).
  - Handy hoch 390 × 844: Anordnung C immer (ab 4.61.1): mit Bildern (Galerie der letzten Antwort) Kopf klein (~30 %) links oben,
    Untertitel als Sprechblase daneben, Inhalt darunter in voller Breite; kein waagrechter Überlauf; ✕ schliesst -> Kopf bleibt klein,
    Sprechblase daneben (kein Umschalten), auch quer / PC ohne Inhalt kein Überlauf und gleicher Kopf.
  - Gefühl wechselt (MWFACE.show: traurig, freudig) – data-mood und Brauen ändern sich.
  - Handy quer 844 × 390 und PC 1280 × 800: Kopf links, Inhalt rechts, kein Überlauf. Keine JS-Fehler. Bildschirmfotos mit --bilder.

  python3 werkzeuge/claude_gesicht_c_test.py [--datei X.py] [--bilder ORDNER]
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
import claude_zeigen_test as Z  # noqa: E402  (Rucksack, Bilder, Ersatz-Cloud mit «XGAL»)

FEHLER = K.FEHLER
ok = K.ok
MASS = """() => { const r = s => { const e = document.querySelector(s); if (!e || e.hidden || !e.offsetParent) return null;
  const q = e.getBoundingClientRect(); return {x: q.left, y: q.top, w: q.width, h: q.height}; };
  const sb = document.getElementById('mf-sub'), tn = sb && sb.firstChild, ch = i => { if (!tn || !tn.length) return null; const g = document.createRange();
    g.setStart(tn, i); g.setEnd(tn, i + 1); const q = g.getClientRects()[0]; return q ? {x: q.left, y: q.top, h: q.height} : null; };
  const inb = document.querySelector('.cc-in'), cb = r('#mf-col');
  let lo = null; if (tn && cb) for (let i = 0; i < tn.length; i += 3) { const q = ch(i); if (q && q.y > cb.y + cb.h && (lo == null || q.x < lo)) lo = q.x; }
  return {sw: document.documentElement.scrollWidth, cls: document.getElementById('cc-face').className, head: r('#mf-btn'), sub: r('#mf-sub'),
          col: r('#mf-col'), btn: r('#mf-subbtn'), mic: !!document.getElementById('mf-mic'), c0: ch(0), lo: lo, cN: tn && tn.length ? ch(tn.length - 1) : null,
          inTop: inb ? inb.getBoundingClientRect().top : innerHeight, sy: scrollY,
          x: r('#mf-x'), mood: document.getElementById('mf-svg').getAttribute('data-mood'), bl: document.getElementById('mf-bL').getAttribute('d')}; }"""
LANG = ("Das ist ein langer Untertitel, damit man sieht, wie der Text um den Kopf des Roboters fliesst. " * 9).strip()


def teil_b(datei, tmp, bilder):
    from playwright.sync_api import sync_playwright
    os.makedirs(bilder, exist_ok=True)
    cl = Z.T.Cloud()
    store = os.path.join(tmp, "store"); rec = os.path.join(tmp, "brec")
    os.makedirs(rec, exist_ok=True)
    Z.rucksack(os.path.join(store, "MotionWatch", "tausch"))
    open(os.path.join(rec, Z.REC), "wb").write(Z.JPG)
    cfg = {"blinki_cloud_fmt": "anthropic", "blinki_cloud_url": cl.url, "blinki_cloud_model": "claude-sonnet-5-5", "blinki_cloud_key": Z.KEY,
           "storage_path": store, "record_dir": rec, "tausch_on": True, "claude_web_on": False, "claude_code_on": False}
    p, base, op = K.start_mw(datei, tmp, "ccfg", cfg, model=False)
    try:
        api = lambda path, d=None: K.http_api(op, base, path, d)
        c, r = api("/api/claude/ask", {"q": "XGAL zeig mir die letzten Bilder"})
        cid = r.get("cid")
        conv = Z.wait_job(api, cid)
        ok(conv and any(a.get("k") == "show" for m in conv["msgs"] for a in m.get("acts") or []), "Antwort mit Bildern (Galerie)")
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])
            for name, vp, mob in (("handy", {"width": 390, "height": 844}, True), ("quer", {"width": 844, "height": 390}, True),
                                  ("pc", {"width": 1280, "height": 800}, False)):
                api("/api/ui", {"set": {"mw-cc-cur": cid}})
                ctx = br.new_context(viewport=vp, device_scale_factor=2 if mob else 1, is_mobile=mob, has_touch=mob, color_scheme="dark",
                                     http_credentials={"username": "admin", "password": K.PW}, locale="de-CH")
                ctx.route(re.compile(r"^https?://(?!127\.0\.0\.1).*"), lambda rt: rt.abort())
                ctx.add_init_script("try { localStorage.setItem('mw-cc-face', '1'); localStorage.setItem('mw-sheet', 'full'); } catch (e) {}")
                pg = ctx.new_page(); errs = []
                pg.on("pageerror", lambda e: errs.append(str(e)))
                pg.goto(base + "/claude", wait_until="domcontentloaded")
                pg.wait_for_selector("#mf-x .ccx-show", state="visible", timeout=30000)
                K.weg(pg)
                pg.evaluate("() => window.MWFACE.job({id: 'c-test', text: 'Hier sind die letzten Bilder vom See und von der Kamera.', state: 'done'})")
                pg.wait_for_timeout(900)                                   # the soft change (0.45 s) is over
                m = pg.evaluate(MASS)
                w = vp["width"]
                hd, sb, bx = m["head"] or {}, m["sub"] or {}, m["x"] or {}
                ok("mf-has-x" in m["cls"] and m["sw"] <= w, "%s: Anordnung C aktiv, kein waagrechter Überlauf (%d)" % (name, m["sw"]))
                ok(not m["mic"], "%s: keine eigene 🎙 neben dem Gesicht (4.66.0, die 🎙 der Leiste unten bleibt)" % name)
                bt = m["btn"] or {}
                ok(bt and bt["y"] >= hd["y"] + hd["h"] - 2 and bt["x"] < hd["x"] + hd["w"], "%s: «📝 Untertitel» unter dem Kopf (%s | %s)" % (name, hd, bt))
                c0 = m["c0"] or {}
                ok(sb and abs(sb["y"] - hd["y"]) <= 12 and c0.get("x", 0) >= hd["x"] + hd["w"] and c0.get("y", 9999) < hd["y"] + hd["h"],
                   "%s: Sprechblase beginnt oben neben dem Kopf (%s, erstes Zeichen %s)" % (name, sb, c0))
                if name == "handy":
                    ok(.22 * w <= hd.get("w", 0) <= .34 * w and hd.get("x", 99) < 30, "%s: Kopf klein links oben (%s)" % (name, hd))
                    ok(sb and sb["w"] >= .85 * w and sb["x"] <= hd["x"] + 2 and sb["y"] + sb["h"] >= m["col"]["y"] + m["col"]["h"],
                       "%s: Sprechblase über die ganze Breite, läuft unter dem Kopf weiter (%s)" % (name, sb))
                    ok(bx and bx["y"] >= sb["y"] + sb["h"] - 2 and bx["w"] >= .85 * w, "%s: Inhalt darunter in voller Breite (%s)" % (name, bx))
                else:
                    ok(bx and hd and bx["x"] >= hd["x"] + hd["w"], "%s: Kopf links, Inhalt rechts (%s | %s)" % (name, hd, bx))
                pg.screenshot(path=os.path.join(bilder, "anordnung_c_%s.png" % name))
                if name == "handy":
                    b0 = m["bl"]
                    pg.evaluate("() => window.MWFACE.show('sad')"); pg.wait_for_timeout(700); s1 = pg.evaluate(MASS)
                    pg.evaluate("() => window.MWFACE.show('happy')"); pg.wait_for_timeout(700); s2 = pg.evaluate(MASS)
                    ok(s1["mood"] == "sad" and s2["mood"] == "happy" and len({b0, s1["bl"], s2["bl"]}) == 3, "Gefühl wechselt: traurig, freudig (Brauen bewegen sich)")
                pg.locator("#mf-x .mf-x-close").click()                # ab 4.61.1: C immer – ohne Inhalt bleibt der Kopf klein
                pg.wait_for_timeout(900)
                m2 = pg.evaluate(MASS)
                h2, s2b = m2["head"] or {}, m2["sub"] or {}
                ok("mf-has-x" not in m2["cls"] and not m2["x"] and m2["sw"] <= w, "%s ✕: Inhalt weg, kein waagrechter Überlauf (%d)" % (name, m2["sw"]))
                ok(abs(h2.get("w", 0) - hd.get("w", 0)) <= 2 and abs(h2.get("x", 0) - hd.get("x", 0)) <= 2,
                   "%s ✕: Kopf bleibt gleich (kein Umschalten: %s -> %s)" % (name, hd, h2))
                if name == "handy":
                    ok(.22 * w <= h2.get("w", 0) <= .34 * w and h2.get("x", 99) < 30 and h2.get("y", 9999) < .5 * vp["height"],
                       "handy ✕: Anordnung C auch ohne Inhalt, Kopf klein links oben (%s)" % h2)
                    ok(s2b and abs(s2b["y"] - h2["y"]) <= 12 and s2b["w"] >= .85 * w, "handy ✕: Sprechblase oben neben dem Kopf, ganze Breite (%s)" % s2b)
                    ok(m2["inTop"] - 60 <= s2b["y"] + s2b["h"] <= m2["inTop"] + 2,
                       "handy ✕: Sprechblase reicht bis zum Eingabefeld (unten %d, Eingabe %d)" % (s2b["y"] + s2b["h"], m2["inTop"]))
                    pg.screenshot(path=os.path.join(bilder, "roboter_kurz_handy.png"))
                    # long text: it flows around the head - beside it at the top, below it over the whole width; the page scrolls
                    pg.evaluate("t => window.MWFACE.job({id: 'c-lang', text: t, state: 'done'})", LANG)
                    pg.wait_for_timeout(1300)
                    m3 = pg.evaluate(MASS); h3, s3, c3, n3 = m3["head"] or {}, m3["sub"] or {}, m3["c0"] or {}, m3["cN"] or {}
                    colb = m3["col"]["y"] + m3["col"]["h"]
                    ok(c3.get("x", 0) >= h3["x"] + h3["w"] and n3.get("y", 0) > colb and m3["lo"] is not None and m3["lo"] < h3["x"] + h3["w"] / 2 and m3["sw"] <= w,
                       "handy lang: Text fliesst um den Kopf (erstes Zeichen %s, unter der Spalte ab x=%s, Spalte bis %d)" % (c3, m3["lo"], colb))
                    pg.screenshot(path=os.path.join(bilder, "roboter_lang_handy.png"))
                    pg.evaluate("() => window.scrollTo(0, document.documentElement.scrollHeight)"); pg.wait_for_timeout(300)
                    ok(pg.evaluate("() => scrollY") > 0 or s3["y"] + s3["h"] <= m3["inTop"], "handy lang: langer Text – die Seite blättert (scrollY %s)" % pg.evaluate("() => scrollY"))
                    pg.screenshot(path=os.path.join(bilder, "roboter_lang_handy_unten.png"))
                    pg.evaluate("() => window.scrollTo(0, 0)")
                ok(not errs, "%s: keine JS-Fehler %s" % (name, errs[:2]))
                ctx.close()
            br.close()
    finally:
        p.terminate()
        try:
            p.wait(20)
        except subprocess.TimeoutExpired:
            p.kill()
        cl.httpd.shutdown()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--bilder", default=os.path.join(tempfile.gettempdir(), "claude_gesicht_c_bilder"))
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                               key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1])
    print("Roboter-Gespräch: Anordnung C · " + os.path.basename(datei), flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_ccc_")
    try:
        teil_b(datei, tmp, a.bilder)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("Roboter-Gespräch: Anordnung C: " + ("OK" if not FEHLER else "%d FEHLER" % len(FEHLER)) + " · Bilder: " + a.bilder)
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
