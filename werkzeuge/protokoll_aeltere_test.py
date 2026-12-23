#!/usr/bin/env python3
"""MoveEye: Protokoll (/log) – die neusten Zeilen, ältere hinter «Ältere anzeigen» (Teil 520; Besitzer 23.12.2026 12:55, 5.26.0).

  python3 werkzeuge/protokoll_aeltere_test.py [--datei X.py] [--messen]

Echte Seite im Browser (Handy 390 × 844 und iPad), die Antwort von /api/log ist erfunden (300 Zeilen, 7 Archiv-Tage):
  * höchstens 3 Bildschirme hoch, neuste Zeile oben, Knopf mit der Zahl der älteren; ein Tipp zeigt alle (nichts gelöscht)
  * Suche und Filter zeigen jede gefundene Zeile auch ohne Tipp; das Nachladen alle 10 s lässt den Stand, ein anderer Tag beginnt neu
  * beide Stile, fünf Sprachen, Tippfläche ab 44 px
--messen: nur die Höhe (auch für ein altes Programm).
"""
import argparse
import glob
import json
import os
import re
import shutil
import sys
import tempfile
import urllib.parse

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import durchklicken as dk                                # noqa: E402
FEHLER = []
KNOPF = {"de": "Ältere anzeigen", "fr": "Afficher les plus anciens", "it": "Mostra i precedenti", "rm": "Mussar ils pli vegls", "en": "Show older"}
ZEILEN = [{"d": "2026-12-23", "t": "%02d:%02d:%02d" % (23 - i // 60, 59 - i % 60, i % 60), "kind": ("web", "status", "sys", "person")[i % 4],
           "text": "line %03d of the test, a little longer so that it needs two rows on a phone" % i} for i in range(300)]


def ok(c, what):
    print(("  ✓ " if c else "  ✗ ") + what, flush=True)
    if not c:
        FEHLER.append(what)


def antwort(url):
    q = {k: v[0] for k, v in urllib.parse.parse_qs(urllib.parse.urlparse(url).query).items()}
    z = [x for x in ZEILEN if (not q.get("kind") or x["kind"] == q["kind"]) and q.get("q", "").lower() in x["text"]]
    return {"lines": z[:int(q.get("limit", 300))], "archive": {"keep_days": 60, "current": {"size": 48000},
            "files": [{"name": "motionwatch_2026-12-%02d.log.gz" % d, "day": "2026-12-%02d" % d, "size": 9000} for d in range(22, 15, -1)]}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--messen", action="store_true")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or os.environ.get("MW") or max(glob.glob(os.path.join(REPO, "webcam_bewegung_*_*_*.py")),
                            key=lambda p: [int(x) for x in re.findall(r"(\d+)_(\d+)_(\d+)\.py$", p)[0]]))
    print("Protokoll, ältere Zeilen: %s" % os.path.basename(datei), flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_plog_")
    proc, base = dk.starten(datei, tmp, dk.freier_port())
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])

            def seite(stil, lang, vp=(390, 844), echt=False):
                ctx = br.new_context(viewport={"width": vp[0], "height": vp[1]}, is_mobile=True, has_touch=True, locale="de-CH",
                                     http_credentials={"username": "admin", "password": dk.PASSWORT})
                ctx.add_init_script("try{const L=localStorage;L.setItem('mw-lang','%s');L.setItem('mw-stil','%s');L.setItem('mw-theme','dark');L.setItem('mw-sheet','page')}catch(e){}" % (lang, stil))
                ctx.request.post(base + "/api/ui", data={"set": {"mw-stil": stil, "mw-lang": lang}}, headers={"Origin": base})      # these hold for every device
                pg = ctx.new_page(); pg.fehler = []
                pg.on("pageerror", lambda e: pg.fehler.append(str(e)[:200]))
                if not echt:
                    pg.route("**/api/log?*", lambda r: r.fulfill(status=200, content_type="application/json", body=json.dumps(antwort(r.request.url))))
                pg.goto(base + "/log"); pg.wait_for_selector("#lines .ln", state="attached", timeout=30000); pg.wait_for_timeout(700)
                return ctx, pg
            hoch = "() => Math.max(document.documentElement.scrollHeight, document.body.scrollHeight) / innerHeight"
            for stil in ("classic", "apple"):
                for echt in (True, False):
                    ctx, pg = seite(stil, "de", echt=echt)
                    h = pg.evaluate(hoch); n = pg.evaluate("() => [...document.querySelectorAll('#lines .ln')].filter(d => d.offsetHeight).length")
                    print("  %s, %s: %.1f Bildschirme, %d Zeilen zu sehen" % (stil, "echtes Protokoll" if echt else "300 Zeilen", h, n), flush=True)
                    if not a.messen:
                        ok(h <= 3.0, "%s, %s: höchstens 3 Bildschirme (%.1f)" % (stil, "echtes Protokoll" if echt else "300 Zeilen", h))
                    ctx.close()
            if a.messen:
                return
            sicht = "() => [...document.querySelectorAll('#lines .ln')].filter(d => d.offsetHeight).map(d => d.querySelector('.tx').textContent.slice(5, 8))"
            for stil in ("classic", "apple"):
                ctx, pg = seite(stil, "de"); K = pg.locator("#older")
                v = pg.evaluate(sicht); t = K.inner_text()
                ok(8 <= len(v) < 40 and v == ["%03d" % i for i in range(len(v))] and t == "Ältere anzeigen (%d)" % (300 - len(v)), "%s: die %d neusten Zeilen, Knopf «%s»" % (stil, len(v), t))
                ok(K.bounding_box()["height"] >= 44 and "300 Einträge" in pg.inner_text("#cnt"), "%s: Tippfläche ab 44 px, die Zahl aller Einträge steht da" % stil)
                pg.evaluate("() => load()"); pg.wait_for_timeout(500); ok(pg.evaluate(sicht) == v, "%s: Nachladen lässt den Stand" % stil)
                pg.fill("#q", "line 287"); pg.wait_for_timeout(900)
                ok(pg.evaluate(sicht) == ["287"] and not K.is_visible(), "%s: Suche findet eine ältere Zeile ohne Tipp" % stil)
                pg.fill("#q", ""); pg.select_option("#kind", "person"); pg.wait_for_timeout(900)
                ok(len(pg.evaluate(sicht)) == 75 and not K.is_visible(), "%s: Filter «Person» zeigt alle 75" % stil)
                pg.select_option("#kind", ""); pg.wait_for_timeout(700); K.tap()
                ok(len(pg.evaluate(sicht)) == 300 and not K.is_visible(), "%s: ein Tipp zeigt alle 300 Zeilen" % stil)
                pg.evaluate("() => load()"); pg.wait_for_timeout(500); ok(len(pg.evaluate(sicht)) == 300, "%s: Nachladen klappt sie nicht wieder zu" % stil)
                pg.locator("#arch a").nth(1).tap(); pg.wait_for_timeout(700); ok(len(pg.evaluate(sicht)) == len(v) and K.is_visible(), "%s: ein anderer Tag beginnt wieder mit den neusten" % stil)
                ok(not pg.fehler, "%s: keine JS-Fehler %s" % (stil, pg.fehler[:2])); ctx.close()
            for lang, soll in KNOPF.items():
                ctx, pg = seite("apple", lang, (820, 1180)); t = pg.inner_text("#older")
                ok(t.startswith(soll + " (") and pg.evaluate("() => document.documentElement.scrollWidth <= innerWidth + 1"), "iPad %s: «%s»" % (lang, t)); ctx.close()
            br.close()
    finally:
        proc.terminate()
        try:
            proc.wait(20)
        except Exception:
            proc.kill()
        shutil.rmtree(tmp, ignore_errors=True)
    print("\n%s: %d Fehler" % ("OK" if not FEHLER else "FEHLER", len(FEHLER)))
    sys.exit(1 if FEHLER else 0)


if __name__ == "__main__":
    main()
