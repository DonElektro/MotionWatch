#!/usr/bin/env python3
"""Test «Passwort & Benutzer» einklappbar (Teil 639wh + 573 / 547 / 530; real-benutzer-klappen 15.12.2026).

Entscheide des Besitzers (wörtlich / bestätigt): «Das neue Benutzermenü ist viel zu lange, bitte die einzelnen Unterteile einklappbar
machen.» (09:49). Plan (Codewort 09:51): JEDER Unterteil einklappbar (Passwort, Benutzer, Vertrauenswürdige Geräte und alle übrigen
Karten) wie in der Werkstatt – Titel mit Anzahl (z. B. «Vertrauenswürdige Geräte (11) ▸»), ab Werk ALLES ZU, Browser merkt sich
auf / zu (überlebt Neuzeichnen und Neuladen; mit «Meine Ansicht» nicht widersprechen), beim Drucken / PDF alles offen.

  python3 werkzeuge/sicherheit_klappen_test.py [--datei X.py] [--bilder ORDNER]

MoveEye im Testmodus (--demo, Web-Passwort), 3 Benutzer, mehrere Geräte (Anmeldung mit verschiedenen Browsern), 2 App-Schlüssel;
Browser (Playwright, Handy 390 × 844 und iPad 820 × 1180, frischer Speicher), Einstellungen › Passwort & Benutzer:
  1. sechs Klappen (Verbindung, Web-Passwort, Benutzer, Vertrauenswürdige Geräte, App-Schlüssel, Sicherheits-Check), ab Werk alle zu
  2. Titel mit Anzahl: Benutzer (3), Vertrauenswürdige Geräte (n wie /api/trusted), App-Schlüssel (2); kein doppelter Titel im Inhalt
  3. Antippen öffnet; gemerkt (localStorage «mwbau-zu») – Neuzeichnen (usersLoad / trustLoad) und Neuladen lassen sie offen
  4. «Meine Ansicht»-Weg (d.open von aussen) wird übernommen; beforeprint = alles offen, afterprint = wie vorher, @media print offen
  5. zu: das Fenster ist auf dem Handy höchstens 3 Bildschirme hoch; nichts entfernt (Inhalt der Teile noch da); keine JS-Fehler
"""
import argparse
import base64
import json
import os
import re
import shutil
import sys
import tempfile
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import durchklicken as DK  # noqa: E402  (starts MoveEye in the test mode, the same way as the tour)

FEHLER = []
IDS = ["sec-conn", "sec-pw", "sec-users", "sec-trust", "sec-keys", "sec-check"]


def ok(c, was):
    print(("  ✓ " if c else "  ✗ ") + was, flush=True)
    if not c:
        FEHLER.append(was)
    return c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--bilder", default="")
    a = ap.parse_args()
    import glob
    datei = os.path.abspath(a.datei) if a.datei else max(glob.glob(os.path.join(DK.REPO, "webcam_bewegung_*_*_*.py")),
                                                          key=lambda p: [int(x) for x in re.findall(r"(\d+)_(\d+)_(\d+)\.py$", p)[0]])
    print("Passwort & Benutzer einklappbar · " + os.path.basename(datei), flush=True)
    if a.bilder:
        os.makedirs(a.bilder, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="mw_secklappen_")
    proc, base = DK.starten(datei, tmp, DK.freier_port())
    op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    hdr = {"Authorization": "Basic " + base64.b64encode(("admin:" + DK.PASSWORT).encode()).decode(), "Content-Type": "application/json"}

    def api(path, body=None, ua="Mozilla/5.0 Test"):
        rq = urllib.request.Request(base + path, data=json.dumps(body).encode() if body is not None else None, headers=dict(hdr, **{"User-Agent": ua}))
        try:
            r = op.open(rq, timeout=20)
            t = r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            t = e.read().decode("utf-8", "replace")
        try:
            return json.loads(t)
        except Exception:
            return {"_text": t}
    try:
        for n in ("Anna", "Ben", "Chris"):
            r = api("/api/users", {"action": "add", "name": n, "password": "pass-" + n.lower() + "-1", "role": "family", "lang": "de"})
            ok(r.get("ok"), "Benutzer %s angelegt" % n)
        for ua in ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) Safari/604.1", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120",
                   "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) Firefox/121", "Mozilla/5.0 (X11; Linux x86_64) Chrome/119"):
            api("/", ua=ua)                                   # a login with a browser = a trusted device (550 trust_add)
        nk = sum(1 for n in ("Home Assistant", "Kurzbefehle") if api("/api/appkeys", {"action": "create", "name": n, "lang": "de"}).get("ok"))
        tj = api("/api/trusted")
        ntr = len(tj.get("groups") or [])
        ok(ntr >= 1, "es gibt vertrauenswürdige Geräte (%d)" % ntr)
        akj = api("/api/appkeys")
        nkeys = len(akj.get("keys") or [])
        print("  (App-Schlüssel angelegt: %d, Liste: %d)" % (nk, nkeys), flush=True)

        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])
            for gname, vp, mob in (("handy", (390, 844), True), ("ipad", (820, 1180), False)):
                print("– " + gname, flush=True)
                ctx = br.new_context(viewport={"width": vp[0], "height": vp[1]}, is_mobile=mob, has_touch=True, locale="de-CH",
                                     http_credentials={"username": "admin", "password": DK.PASSWORT})
                ctx.add_init_script("try{localStorage.setItem('mw-lang','de');localStorage.setItem('mw-sheet','full');"
                                    "localStorage.setItem('mw-tours-seen','[\"live\",\"protect\",\"history\",\"settings\",\"sim\",\"more\",\"cams\",\"tools\",\"play\"]')}catch(e){}")
                pg = ctx.new_page()
                errs = []
                pg.on("pageerror", lambda e: errs.append(str(e)[:200]))

                def oeffnen():
                    pg.goto(base + "/settings?open=grp:security", wait_until="domcontentloaded")
                    pg.wait_for_function("() => document.querySelector('#wk-sec-users') && /\\(\\d+\\)/.test(document.querySelector('#wk-sec-users > summary').textContent)"
                                         " && document.querySelector('#wk-sec-keys') && /\\(\\d+\\)/.test(document.querySelector('#wk-sec-keys > summary').textContent)"
                                         " && document.querySelector('#wk-sec-trust') && !document.querySelector('#wk-sec-trust').hidden", timeout=20000)
                    try:   # 21.12.2026: the German titles come in after the counts (slow CI) - wait for them, the check below stays
                        pg.wait_for_function("() => ['conn', 'pw', 'check'].every(i => { const d = document.querySelector('#wk-sec-' + i + ' > summary');"
                                             " return d && /Verbindung|Web-Passwort|Sicherheits-Check/.test(d.textContent); })", timeout=10000)
                    except Exception:
                        pass
                    pg.wait_for_timeout(500)

                def zustand():
                    return pg.evaluate("ids => ids.map(i => { const d = document.getElementById('wk-' + i); return d ? {id: i, open: d.open, hidden: d.hidden,"
                                       " vis: !!d.getClientRects().length, t: d.querySelector(':scope>summary').textContent} : {id: i, fehlt: true}; })",
                                       IDS)
                oeffnen()
                z = zustand()
                ok(all(not x.get("fehlt") for x in z), "alle 6 Klappen da: " + ", ".join(x["id"] for x in z if not x.get("fehlt")))
                ok(all(x.get("vis") for x in z), "alle Klappen sichtbar")
                ok(all(x.get("open") is False for x in z), "ab Werk alle zu")
                tt = {x["id"]: x.get("t", "") for x in z}
                ntr = pg.evaluate("async () => ((await (await fetch('/api/trusted', {cache: 'no-store'})).json()).groups || []).length")   # this browser too
                ok("Benutzer (3)" in tt["sec-users"], "Titel «%s» mit Anzahl 3" % tt["sec-users"])
                ok("Vertrauenswürdige Geräte (%d)" % ntr in tt["sec-trust"], "Titel «%s» mit Anzahl %d" % (tt["sec-trust"], ntr))
                ok("App-Schlüssel (%d)" % nkeys in tt["sec-keys"], "Titel «%s» mit Anzahl %d" % (tt["sec-keys"], nkeys))
                ok("Verschlüsselte Verbindung" in tt["sec-conn"] and "Web-Passwort" in tt["sec-pw"] and "Sicherheits-Check" in tt["sec-check"],
                   "Titel Verbindung / Web-Passwort / Sicherheits-Check auf Deutsch %s" % [tt.get(k) for k in ("sec-conn", "sec-pw", "sec-check")])
                pf = pg.evaluate("() => getComputedStyle(document.querySelector('#wk-sec-users > summary'), '::after').content")
                ok("▸" in pf, "zu: ▸ am Titel")
                # nothing removed: the contents are still there (closed)
                inh = pg.evaluate("() => ({us: document.querySelectorAll('#wk-sec-users .us-card').length, add: !!document.querySelector('#wk-sec-users #us-add'),"
                                  " tr: document.querySelectorAll('#wk-sec-trust .trust-dev').length, ak: !!document.querySelector('#wk-sec-keys #ak-add'),"
                                  " sc: !!document.querySelector('#wk-sec-check .sc-btn'), pw: !!document.querySelector('#wk-sec-pw #pw-info'),"
                                  " dup: [...document.querySelectorAll('#secpanel details.wk')].some(d => [...d.querySelectorAll(':scope > *:not(summary) b, :scope > *:not(summary) div')]"
                                  ".slice(0, 3).some(x => x.children.length === 0 && x.textContent.trim() === d.querySelector(':scope>summary').textContent.replace(/\\s*\\(\\d+\\).*$/, '').trim()))})")
                ok(inh["us"] == 3 and inh["add"] and inh["tr"] >= 1 and inh["ak"] and inh["sc"] and inh["pw"], "nichts entfernt (Inhalt in den Klappen): %s" % inh)
                ok(not inh["dup"], "kein doppelter Titel im Inhalt")
                if gname == "handy":
                    h = pg.evaluate("() => { const w = document.getElementById('ms-page'); return w ? w.scrollHeight / innerHeight : 99; }")
                    ok(h <= 3.0, "zu: Fenster %.1f Bildschirme hoch (höchstens 3)" % h)
                    if a.bilder:
                        pg.screenshot(path=os.path.join(a.bilder, "zu_handy.png"))
                # tap: open + remembered
                pg.click("#wk-sec-users > summary")
                pg.click("#wk-sec-trust > summary")
                pg.wait_for_timeout(300)
                m = pg.evaluate("() => JSON.parse(localStorage.getItem('mwbau-zu') || '{}')")
                ok(m.get("sec-users") is True and m.get("sec-trust") is True, "Antippen öffnet und wird gemerkt: %s" % m)
                pg.evaluate("() => { usersLoad(); }")                     # redraw (also redraws the trusted devices)
                pg.wait_for_timeout(1500)
                z = {x["id"]: x for x in zustand()}
                ok(z["sec-users"]["open"] and z["sec-trust"]["open"] and not z["sec-keys"]["open"], "nach dem Neuzeichnen noch offen (die anderen zu)")
                oeffnen()
                z = {x["id"]: x for x in zustand()}
                ok(z["sec-users"]["open"] and z["sec-trust"]["open"] and not z["sec-pw"]["open"], "nach dem Neuladen noch offen")
                pg.click("#wk-sec-trust > summary")
                pg.wait_for_timeout(300)
                ok(pg.evaluate("() => JSON.parse(localStorage.getItem('mwbau-zu') || '{}')['sec-trust']") is False, "wieder zu – gemerkt")
                # «My view» opens / closes from outside (d.open): kept in the same memory
                pg.evaluate("() => { document.getElementById('wk-sec-keys').open = true; }")
                pg.wait_for_timeout(300)
                ok(pg.evaluate("() => JSON.parse(localStorage.getItem('mwbau-zu') || '{}')['sec-keys']") is True, "von aussen geöffnet («Meine Ansicht») = gemerkt")
                pg.evaluate("() => { document.getElementById('wk-sec-keys').open = false; }")
                pg.wait_for_timeout(300)
                # print: everything open, afterwards as before
                pg.evaluate("() => window.dispatchEvent(new Event('beforeprint'))")
                ok(all(x["open"] for x in zustand()), "beforeprint: alles offen")
                pg.evaluate("() => window.dispatchEvent(new Event('afterprint'))")
                z = {x["id"]: x for x in zustand()}
                ok(z["sec-users"]["open"] and not z["sec-trust"]["open"] and not z["sec-keys"]["open"], "afterprint: wie vorher")
                m = pg.evaluate("() => JSON.parse(localStorage.getItem('mwbau-zu') || '{}')")
                ok(m.get("sec-users") is True and m.get("sec-trust") is False and m.get("sec-keys") is False, "Drucken ändert das Gemerkte nicht")
                pg.emulate_media(media="print")
                ok(pg.evaluate("() => { const b = document.querySelector('#wk-sec-keys #ak-add'); return !!b && b.getClientRects().length > 0; }"),
                   "@media print: Inhalt einer zugeklappten Klappe sichtbar")
                pg.emulate_media(media="screen")
                ok(not errs, "keine JS-Fehler %s" % (errs[:3] if errs else ""))
                ctx.close()
            br.close()
    finally:
        proc.terminate()
        try:
            proc.wait(10)
        except Exception:
            proc.kill()
        shutil.rmtree(tmp, ignore_errors=True)
    print("\n%s" % ("OK" if not FEHLER else "FEHLER: %d\n  - %s" % (len(FEHLER), "\n  - ".join(FEHLER))))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
