#!/usr/bin/env python3
"""Test: die zwei Knöpfe «QR-Code zeigen» in den Einstellungen (Push-Adresse, Adresse für Links) sind bei JEDEM Aufruf da (Teil 587).

Fehler bis 5.36.0: der Beobachter der Seite begann die Wartezeit (250 ms) bei jeder Änderung neu. Die Einstellungen ändern sich
ständig (LED-Vorschau, Statuszeilen), die Wartezeit lief nie ab, die Knöpfe fehlten bei den meisten Aufrufen.

  python3 werkzeuge/qr_knoepfe_test.py [--datei X.py] [--aufrufe 6]

Browser (Playwright, Handy 390 × 844, MoveEye im Testmodus wie durchklicken.py), in den Stilen Klassisch, Liste und Kacheln:
  1. gewöhnliche Aufrufe (--aufrufe je Stil): beide Knöpfe nach höchstens 4 s da
  2. ein Aufruf mit künstlicher Unruhe (alle 60 ms eine Änderung, sicher unter 250 ms): beide Knöpfe da (alte Fassung: meistens rot)
     Dasselbe Muster an drei weiteren Stellen (ab 5.37.0), beim selben Aufruf: «?»-Hilfen (516), Beschriftung und Kasten «Ferien vorbei»
     (578); die LED-Punkte (639zzzzzzzzzzzzzw) schreiben ihren Text nur, wenn er sich ändert (sonst hält das alle Beobachter in Gang)
  4. das «✕» im Adressfeld sitzt in der Mitte des Feldes, auch wenn der QR-Knopf da ist (bis 5.36.0 zu tief)
  3. Feld leeren: Knopf weg; wieder füllen: Knopf da; leeres Feld: keine Endlos-Schleife am Knopf; Antippen öffnet den QR-Code
Nur erfundene Adressen auf 127.0.0.1, es geht nichts nach aussen.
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
WERTE = {"notify_url": "http://127.0.0.1:9/qr-test", "public_url": "http://127.0.0.1:9/seite"}
UNRUHE = """document.addEventListener('DOMContentLoaded', () => { const s = document.createElement('i'); s.hidden = true; document.body.appendChild(s);
  const q = document.createElement('i'); q.hidden = true;      // 516 watches only #settings
  let n = 0; setInterval(() => { s.textContent = q.textContent = String(++n); const st = document.getElementById('settings'); if (st && q.parentNode !== st) st.appendChild(q); }, 60); });"""
MEHR = """() => ({hilfe: document.querySelectorAll('#settings .g2-q').length, ferien: document.querySelectorAll('#settings .sx-wipe button').length,
  namen: [...document.querySelectorAll('#settings button.pxx, #settings button.g2-q')].filter(b => !b.getAttribute('aria-label')).length,
  probe: (document.getElementById('probe-x') || {getAttribute: () => ''}).getAttribute('aria-label') || ''})"""
RUHE = """async () => { const m = [...document.querySelectorAll('.lp-w .lp-m')]; if (!m.length) return -1; let n = 0;
  const o = new MutationObserver(x => { n += x.length; }); m.forEach(e => o.observe(e, {childList: true, characterData: true, subtree: true})); await new Promise(f => setTimeout(f, 5000)); o.disconnect(); return n; }"""
KREUZ = """() => { const r = document.querySelector('.sl[data-key="notify_url"]'), i = r.querySelector('input').getBoundingClientRect(), x = r.querySelector('.pxx').getBoundingClientRect(), q = r.querySelector('button.qr-auto').getBoundingClientRect();
  return {feld: i.height, ab: Math.abs((x.top + x.height / 2) - (i.top + i.height / 2)), drin: x.left >= i.left && x.right <= i.right + 1, qr: q.height, frei: q.right <= x.left || q.left >= x.right || q.top >= x.bottom || q.bottom <= x.top}; }"""
DA = """() => ['notify_url', 'public_url'].map(k => { const r = document.querySelector('.sl[data-key="' + k + '"]');
  const b = r && r.querySelector('button.qr-auto'); return !!b && !b.hidden; })"""


def ok(c, was):
    print(("  ✓ " if c else "  ✗ ") + was, flush=True)
    if not c:
        FEHLER.append(was)
    return c


def neueste():
    return max(glob.glob(os.path.join(DK.REPO, "webcam_bewegung_*_*_*.py")),
               key=lambda p: [int(x) for x in re.findall(r"(\d+)_(\d+)_(\d+)\.py$", p)[0]])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--aufrufe", type=int, default=6)
    a = ap.parse_args()
    datei = os.path.abspath(a.datei) if a.datei else neueste()
    print("QR-Knöpfe der Einstellungen mit %s" % os.path.basename(datei), flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_qrknoepfe_")
    proc, base = DK.starten(datei, tmp, DK.freier_port())
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])

            def seite(stil, extra=""):
                ctx = br.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, locale="de-CH",
                                     http_credentials={"username": "admin", "password": DK.PASSWORT})
                ctx.add_init_script("try{localStorage.setItem('mw-lang','de');localStorage.setItem('mw-stil','%s');"
                                    "localStorage.setItem('mw-tours-seen','[\"live\",\"settings\",\"more\"]')}catch(e){}" % stil + extra)
                pg = ctx.new_page(); pg.set_default_timeout(15000)
                return ctx, pg

            def da(pg):
                """opens the settings, True / True as soon as both buttons are there (4 s at most after the fields)"""
                pg.goto(base + "/settings", wait_until="domcontentloaded")
                pg.wait_for_selector('.sl[data-key="notify_url"] input', state="attached")
                for _ in range(20):
                    r = pg.evaluate(DA)
                    if all(r):
                        break
                    pg.wait_for_timeout(200)
                return r

            ctx, pg = seite("classic")
            pg.goto(base + "/settings", wait_until="domcontentloaded")
            pg.wait_for_selector('.sl[data-key="notify_url"] input', state="attached")
            r = pg.evaluate("async w => { const o = []; for (const k in w) o.push((await post('/api/text', {key: k, value: w[k], lang: 'de'})).ok); return o; }", WERTE)
            ok(r == [True, True], "erfundene Adressen gespeichert")
            ctx.close()
            for stil in ("classic", "apple", "kacheln"):
                ctx, pg = seite(stil)
                errs = []
                pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
                n = [da(pg) for _ in range(a.aufrufe)]
                kl = pg.evaluate("() => [document.documentElement.classList.contains('mw-apple'), document.documentElement.classList.contains('mw-kacheln')]")
                ok(kl == [stil != "classic", stil == "kacheln"], "%s: Stil ist aktiv" % stil)
                ok(all(all(x) for x in n), "%s: Knöpfe da bei %d (Push) / %d (Links) von %d Aufrufen" % (stil, sum(x[0] for x in n), sum(x[1] for x in n), len(n)))
                if stil == "classic":
                    z = pg.evaluate(RUHE)
                    ok(z == 0, "LED-Punkte: der Text wird nur bei einer Änderung geschrieben (%d Änderungen in 5 s)" % z)
                    # 3. follows the field, no endless loop, opens the code
                    setz = """v => { const i = document.querySelector('.sl[data-key="public_url"] input'); i.value = v; i.dispatchEvent(new Event('input', {bubbles: true})); }"""
                    pg.evaluate(setz, ""); pg.wait_for_timeout(700)
                    ok(pg.evaluate(DA) == [True, False], "Feld leer: nur dieser Knopf ist weg")
                    z = pg.evaluate("""async () => { let n = 0; const b = document.querySelector('.sl[data-key="public_url"] button.qr-auto'); if (!b) return -1;
                      const m = new MutationObserver(x => { n += x.length; }); m.observe(b, {attributes: true}); await new Promise(f => setTimeout(f, 2000)); m.disconnect(); return n; }""")
                    ok(z == 0, "leeres Feld: der Knopf bleibt ruhig (%d Änderungen in 2 s)" % z)
                    pg.evaluate(setz, WERTE["public_url"]); pg.wait_for_timeout(700)
                    ok(pg.evaluate(DA) == [True, True], "Feld gefüllt: Knopf wieder da")
                    for k in WERTE:
                        pg.evaluate("""k => { const b = document.querySelector('.sl[data-key="' + k + '"] button.qr-auto'); if (b) b.click(); }""", k)
                        try:
                            pg.wait_for_selector("#qr-ov .qr-img[data-ok] svg", timeout=5000); auf = True
                        except Exception:
                            auf = False
                        ok(auf, "%s: Antippen zeigt den QR-Code" % k)
                        pg.evaluate("() => window.qrClose && qrClose()")
                ok(not errs, "%s: keine Fehler auf der Seite %s" % (stil, errs[:2] or ""))
                ctx.close()
                ctx, pg = seite(stil, UNRUHE)
                r = da(pg)
                ok(all(r), "%s: Knöpfe da, auch wenn sich die Seite dauernd ändert %s" % (stil, r))
                pg.evaluate("() => { const b = document.createElement('button'); b.id = 'probe-x'; b.type = 'button'; b.textContent = '🗑'; document.querySelector('main').appendChild(b); }")
                for _ in range(20):
                    m = pg.evaluate(MEHR)
                    if m["hilfe"] > 20 and m["ferien"] == 1 and m["probe"]:
                        break
                    pg.wait_for_timeout(200)
                ok(m["hilfe"] > 20, "%s, dauernde Änderungen: «?»-Hilfen da (%d)" % (stil, m["hilfe"]))
                ok(m["ferien"] == 1, "%s, dauernde Änderungen: «Ferien vorbei: Aufnahmen löschen» da" % stil)
                ok(m["probe"] == "Löschen" and m["namen"] == 0, "%s, dauernde Änderungen: ein später gezeichneter Knopf bekommt seinen Namen (%r)" % (stil, m["probe"]))
                pg.goto(base + "/settings?setting=notify_url", wait_until="domcontentloaded")
                try:
                    # only in the opened window (#ms-page): before that the row lies in the hidden list, on slow machines longer than 800 ms
                    pg.wait_for_function("() => { const b = document.querySelector('.sl[data-key=\"notify_url\"] button.qr-auto'), x = document.querySelector('.sl[data-key=\"notify_url\"] .pxx'); return !!b && !!x && !!b.closest('#ms-page') && b.getClientRects().length > 0 && x.getClientRects().length > 0; }", timeout=20000)
                    pg.wait_for_timeout(800); k = pg.evaluate(KREUZ)
                except Exception as e:
                    k = {"ab": 99, "drin": False, "frei": False, "fehler": str(e)[:120]}
                ok(k["ab"] <= 1.5 and k["drin"] and k["frei"], "%s: «✕» sitzt in der Mitte des Adressfelds, der QR-Knopf daneben oder darunter %s" % (stil, k))
                ctx.close()
            br.close()
    finally:
        proc.terminate()
        try:
            proc.wait(10)
        except Exception:
            proc.kill()
        shutil.rmtree(tmp, ignore_errors=True)
    print("\n%s" % ("✗ %d Fehler" % len(FEHLER) if FEHLER else "✓ alles in Ordnung"), flush=True)
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
