#!/usr/bin/env python3
"""Test «Livebild als Spalte» (Besitzer 30.12.2026, Freigabe moveeye-9, Teil B; Teil 639zzzzzzzzzzzzzzyc).

Startet MoveEye ohne Fenster mit der Demo (eigener Ordner, freier Port) und prüft mit Playwright:
  1. DABEI / OHNE: Favoriten, Schutz, Verlauf (alle Seiten), Einstellungen, Mehr haben das Livebild; Live, Simulator, Zonen, Platz einrichten, Kameras, Spielecke
     nicht – auch nicht, wenn eine davon im Rahmen von «Mehr» offen ist
  2. iPad quer 1180 × 820: links unter der Kopfzeile, neben dem Inhalt (nichts verdeckt, nichts seitlich), auch neben der Seite eines Themas; ⇄ rechts, ✕ weg,
     «📷 Livebild» holt es zurück; alles gemerkt (neu laden, andere Seite), nichts davon geht auf den Pi; Tippen öffnet «Live»
  3. PERSON: roter Rahmen, danach wieder weg; bei einer Störung kein altes Bild und kein roter Rahmen
  4. LAST: höchstens rund 2 Anfragen pro Sekunde, kleine Bilder, der grosse Strom läuft nicht; keine Anfrage bei versteckter Seite, nach ✕ und unter einem Fenster
  5. SCHMAL (iPad hoch, schmales Fenster) = kleines Bild in der Ecke; HANDY (hoch, quer) = keines, keine Anfrage
  6. RECHTE: ein Gast ohne «Live» bekommt weder Karte noch Bild (403), mit «Live» beides

  python3 werkzeuge/live_spalte_test.py [--datei X.py]
"""
import argparse
import base64
import glob
import json
import os
import re
import shutil
import sys
import tempfile
import time
import urllib.error
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import durchklicken as DK  # noqa: E402

FEHLER = []
BILD = "/cam_snap/spalte"
DABEI = ["/fav", "/protect", "/lastnight", "/recordings", "/timeline", "/diary", "/messages", "/log", "/settings", "/more", "/help", "/tools"]
OHNE = ["/", "/sim", "/zones", "/place", "/cams", "/party"]
LAGE = """() => { const q = s => document.querySelector(s), r = e => { if (!e || !e.getClientRects().length) return null; const b = e.getBoundingClientRect(); return [b.left, b.top, b.right, b.bottom].map(Math.round); };
  const b = q('#ls'), k = q('#ls .ls-k'); return Object.assign(MWLS.stand(), {box: r(b), auf: r(q('#ls-auf')), kopf: r(q('header')), main: r(q('main')), fenster: r(q('.fx-win')), schrift: b.innerText.trim(), klasse: b.className,
    rahmen: getComputedStyle(k).borderTopColor, rot: getComputedStyle(b).getPropertyValue('--red').trim(), bild: q('#ls img').naturalWidth, breit: document.documentElement.scrollWidth - innerWidth, w: innerWidth, h: innerHeight}); }"""


def ok(c, was):
    print(("  ok    " if c else "  FEHLER ") + was, flush=True)
    if not c:
        FEHLER.append(was)


def holen(base, pfad, wer="admin", pw=None, daten=None):
    r = urllib.request.Request(base + pfad, data=None if daten is None else json.dumps(daten).encode(), headers={"Content-Type": "application/json",
                               "Authorization": "Basic " + base64.b64encode((wer + ":" + (pw or DK.PASSWORT)).encode()).decode()})
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(r, timeout=20) as a:
            return a.status, a.read(), a.headers
    except urllib.error.HTTPError as e:
        return e.code, e.read(), e.headers


def lauf(datei):
    tmp = tempfile.mkdtemp(prefix="mw_lspalte_")
    proc, base = DK.starten(datei, tmp, DK.freier_port())
    js = []
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])

            def neu(w, h, wer="admin", passwort=None):
                c = br.new_context(viewport={"width": w, "height": h}, screen={"width": w, "height": h}, has_touch=True, locale="de-CH", http_credentials={"username": wer, "password": passwort or DK.PASSWORT})
                c.add_init_script("try{localStorage.setItem('mw-lang','de');localStorage.setItem('mw-tours-seen','[\"live\",\"protect\",\"history\",\"settings\",\"sim\",\"more\",\"cams\",\"tools\"]')}catch(e){}")
                p = c.new_page(); p.on("pageerror", lambda e: js.append(str(e)[:300])); p.anfragen = []
                p.on("request", lambda r: p.anfragen.append(time.time()) if BILD in r.url else None); return c, p

            def laden(p, u, ms=1800):
                p.goto("about:blank"); p.goto(base + u, wait_until="domcontentloaded")
                p.wait_for_function("() => !document.documentElement.classList.contains('mw-bau')", timeout=30000); p.wait_for_timeout(ms)
            X = lambda p: p.evaluate(LAGE)

            def zaehl(p, s):
                p.wait_for_timeout(300); p.anfragen.clear(); p.wait_for_timeout(int(s * 1000)); return len(p.anfragen)

            print("Dabei / ohne"); c, p = neu(1180, 820); gut = []
            for u in DABEI:
                laden(p, u); x = X(p)
                r = x["art"] == "spalte" and x["zeigt"] and x["holt"] and x["box"][0] >= 0 and x["box"][2] <= x["main"][0] and 0 <= x["box"][1] - x["kopf"][3] <= 24 and x["kopf"][0] == 0 and x["kopf"][2] == 1180 and x["breit"] <= 0
                gut.append(u) if r else print("       ", u, x)
            ok(gut == DABEI, "das Livebild steht links neben dem Inhalt, unter der ganzen Kopfzeile: %s" % " ".join(gut))
            da = []
            for u in OHNE:
                laden(p, u, 900); da += [u] if p.evaluate("() => !!window.MWLS || !!document.querySelector('#ls,#ls-auf')") else []
            ok(not da, "ohne: %s %s" % (" ".join(OHNE), da))

            print("Spalte"); laden(p, "/settings"); x = X(p); ok("LIVE" in x["schrift"] and x["bild"] == 480, "angeschrieben mit «LIVE», kleines Bild (%s px)" % x["bild"])
            p.evaluate("() => { location.hash = ''; }"); p.locator("#ms-list > section.lkc:visible").first.locator("summary").click(); p.click(".sg-on .mi[data-ms='sec:Camera / Servos']"); p.wait_for_timeout(1500); x = X(p)
            ok(x["fenster"] and x["fenster"][0] >= x["box"][2] and x["fenster"][2] == 1180 and x["holt"] and 0 <= x["box"][1] - x["kopf"][3] <= 24, "neben der Seite eines Themas läuft es weiter (%s, %s)" % (x["box"], x["fenster"]))
            rand = p.evaluate("() => document.querySelector('#ms-bar > b').getBoundingClientRect().left - document.querySelector('.fx-win').getBoundingClientRect().left"); ok(0 < rand < 90, "ihr Titel beginnt am Rand der Seite (%d px)" % rand)
            laden(p, "/settings"); p.click("#ls-seite"); p.wait_for_timeout(300); x = X(p); ok(x["seite"] == "r" and x["box"][0] >= x["main"][2] and x["box"][2] <= 1180 and x["breit"] <= 0, "⇄ stellt es nach rechts (%s, Inhalt bis %s)" % (x["box"], x["main"][2]))
            laden(p, "/protect"); x = X(p); ok(x["seite"] == "r" and x["zeigt"], "rechts gemerkt, auch auf einer anderen Seite")
            p.click("#ls-zu"); p.wait_for_timeout(300); x = X(p); ok(not x["box"] and x["auf"] and x["auf"][2] <= 1180 and x["main"][0] < 200, "✕ blendet es aus, der Inhalt hat wieder den ganzen Platz, der Knopf zum Zurückholen ist da (%s)" % x["auf"])
            ok(zaehl(p, 2) == 0, "ausgeblendet: keine Anfrage"); laden(p, "/more"); x = X(p); ok(not x["box"] and x["auf"] and "Livebild" in p.inner_text("#ls-auf"), "auch das ist gemerkt")
            p.click("#ls-auf"); p.wait_for_timeout(1500); x = X(p); ok(x["box"] and x["seite"] == "r" and x["holt"] and x["bilder"] > 0 and not x["auf"], "«📷 Livebild» holt es zurück, wieder rechts"); p.click("#ls-seite"); p.wait_for_timeout(1200)
            ok(X(p)["seite"] == "l" and b"mw-livespalte" not in holen(base, "/api/ui")[1], "die Wahl gilt nur für dieses Gerät")
            c2, p2 = neu(1180, 820); laden(p2, "/more"); ok(X(p2)["seite"] == "l" and X(p2)["zeigt"], "ein anderes Gerät beginnt links"); c2.close()
            p.click("#ls-bild"); p.wait_for_function("() => document.body.dataset.tab === 'live'", timeout=15000); ok(p.url.split("#")[0] == base + "/", "Tippen öffnet «Live»")

            print("Mehr: Rahmen"); laden(p, "/more"); p.click("main a.mi[href='/karte']"); p.wait_for_timeout(2500); x = X(p); ok(x["zeigt"] and x["fenster"][0] >= x["box"][2], "neben einer Seite von «Mehr» (Karte) läuft es weiter")
            p.evaluate("() => { document.querySelector('#fx-frame iframe').src = '/party?fenster=1'; }"); p.wait_for_timeout(2000); f = p.evaluate("() => { const f = document.querySelector('#fx-frame iframe'); return f ? f.contentWindow.location.pathname : location.pathname; }")
            ok(f == "/party" and p.evaluate("() => !window.MWLS || !MWLS.stand().zeigt"), "neben der Spielecke nicht (%s)" % f)

            print("Last"); laden(p, "/recordings"); n = zaehl(p, 6); ok(6 <= n <= 13, "%d Anfragen in 6 s (höchstens rund 2 pro Sekunde)" % n)
            s, b, k = holen(base, BILD); ok(s == 200 and b[:2] == b"\xff\xd8" and len(b) < 60000 and k.get("X-Persons") == "0", "ein Bild hat %.1f KB, also rund %.0f KB pro Sekunde" % (len(b) / 1024, len(b) / 1024 * n / 6))
            z = json.loads(holen(base, "/api/state")[1]); z = z.get("state", z); ok(int(z.get("web_viewers") or 0) == 0, "der grosse Strom läuft dafür nicht (%s Zuschauer)" % z.get("web_viewers"))
            p.evaluate("() => { Object.defineProperty(document, 'hidden', {configurable: true, get: () => true}); document.dispatchEvent(new Event('visibilitychange')); }"); n = zaehl(p, 3); ok(n == 0, "versteckte Seite: keine Anfrage (%d)" % n)
            p.evaluate("() => { delete document.hidden; document.dispatchEvent(new Event('visibilitychange')); }"); n = zaehl(p, 3); ok(n >= 2, "wieder sichtbar: es geht weiter (%d)" % n)
            p.evaluate("() => { const d = document.createElement('div'); d.id = 'deckel'; d.style.cssText = 'position:fixed;inset:0;z-index:300;background:#000'; document.body.append(d); }"); p.wait_for_timeout(1300); n = zaehl(p, 3); x = X(p)
            ok(n == 0 and "ls-halt" in x["klasse"], "unter einem Fenster: keine Anfrage, nicht als LIVE angeschrieben (%d)" % n); p.evaluate("() => document.getElementById('deckel').remove()"); ok(zaehl(p, 3) >= 2, "danach geht es weiter")

            print("Person, Störung"); jpg = holen(base, BILD)[1]; wer = {"n": "1", "s": 200}
            p.route("**" + BILD + "*", lambda r: r.fulfill(status=wer["s"], body=jpg if wer["s"] == 200 else b"", headers={"Content-Type": "image/jpeg", "X-Persons": wer["n"]}))
            p.wait_for_timeout(1300); x = X(p); rot = p.evaluate("() => { const d = document.createElement('i'); d.style.color = 'var(--red)'; document.body.append(d); const c = getComputedStyle(d).color; d.remove(); return c; }")
            ok(x["person"] and x["rahmen"] == rot, "eine Person im Bild: roter Rahmen (%s)" % x["rahmen"]); wer["n"] = "0"; p.wait_for_timeout(2900); x = X(p); ok(not x["person"] and x["rahmen"] != rot, "niemand mehr: Rahmen weg")
            wer["n"] = "1"; p.wait_for_timeout(1300); wer["s"] = 500; p.wait_for_timeout(4500); x = X(p); ok("ls-weg" in x["klasse"] and not x["person"] and p.evaluate("() => getComputedStyle(document.querySelector('#ls img')).visibility") == "hidden", "Störung: kein altes Bild, kein roter Rahmen")
            c.close()

            print("Schmal, Handy")
            for w, h in ((820, 1180), (700, 900)):
                c, p = neu(w, h); laden(p, "/settings"); x = X(p); ok(x["art"] == "ecke" and x["holt"] and x["bilder"] > 0 and x["box"][2] - x["box"][0] <= w * .42 and abs(x["box"][3] - h) <= 14 and x["box"][0] <= 14 and x["breit"] <= 0, "%d × %d: kleines Bild in der Ecke (%s)" % (w, h, x["box"]))
                p.evaluate("() => scrollTo(0, 99999)"); p.wait_for_timeout(300); u = p.evaluate("() => Math.max(...[...document.querySelectorAll('#ms-list > section.lkc')].filter(e => e.getClientRects().length).map(e => e.getBoundingClientRect().bottom))"); ok(u <= X(p)["box"][1], "die letzte Zeile lässt sich darüber schieben (%d)" % u)
                p.click("#ls-seite"); p.wait_for_timeout(300); x = X(p); ok(x["box"][2] >= w - 14, "⇄ in die andere Ecke"); p.click("#ls-zu"); p.wait_for_timeout(300); ok(not X(p)["box"] and X(p)["auf"], "✕"); c.close()
            for w, h in ((390, 844), (844, 390)):
                c, p = neu(w, h); laden(p, "/settings"); x = X(p); ok(x["art"] == "" and not x["box"] and not x["auf"] and not p.anfragen, "Handy %d × %d: keines, keine Anfrage" % (w, h)); c.close()

            print("Rechte")
            for name, rechte in (("Ohnelive", ["rec", "arm", "settings"]), ("Mitlive", ["live", "rec", "arm"])):
                holen(base, "/api/users", daten={"action": "add", "name": name, "password": name.lower() + "-pass-1", "role": "custom"}); holen(base, "/api/users", daten={"action": "update", "name": name, "perms": rechte})
                s = holen(base, BILD, name, name.lower() + "-pass-1")[0]; c, p = neu(1180, 820, name, name.lower() + "-pass-1"); laden(p, "/recordings"); hat = p.evaluate("() => !!window.MWLS"); ohne = p.evaluate("() => !document.querySelector('#ls,#ls-auf')")
                ok((hat and s == 200) if "live" in rechte else (s == 403 and not hat and ohne and not p.anfragen), "Gast %s Recht «Live»: %s, Bild %d" % ("mit" if "live" in rechte else "ohne", "sieht es" if hat else "sieht nichts", s)); c.close()
            ok(not js, "keine JavaScript-Fehler %s" % js[:3]); br.close()
    finally:
        proc.terminate()
        try:
            proc.wait(10)
        except Exception:
            proc.kill()
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser(description="Livebild als Spalte")
    ap.add_argument("--datei", default="")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei) if a.datei else max(glob.glob(os.path.join(DK.REPO, "webcam_bewegung_*_*_*.py")), key=lambda p: [int(x) for x in re.findall(r"(\d+)_(\d+)_(\d+)\.py$", p)[0]])
    lauf(datei)
    print("Livebild-Spalte-Test " + ("OK" if not FEHLER else "FEHLGESCHLAGEN (%d)" % len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
