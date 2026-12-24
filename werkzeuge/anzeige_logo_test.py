#!/usr/bin/env python3
"""Test «Anzeige»: 3× schnell auf das MoveEye-Logo tippen (Teil 639sb, Besitzer 23.12.2026 23:26, Codewort).

Startet MoveEye mit der Demo-Kamera und prüft mit Playwright; die Zielseite ist gestellt (https://example.org):
  1. ohne Adresse: Meldung mit Link zur Einstellung, der Link öffnet und zeigt sie; × schliesst
  2. Einstellung: Hinweis sichtbar, falsche Adressen / Zugangsdaten abgelehnt, gespeicherte Adresse kommt nie zurück
  3. mehrere Seiten: 3× = Zielseite im gleichen Tab, «Zurück» = wieder MoveEye; 1, 2, 4 und langsame 3 Tipper: nichts; 7× = Murmeltier;
     Versionsnummer 1× = «Über MoveEye»; langer Druck = Entwickler-Bereich
  4. ohne Netz: Meldung, die Seite bleibt
  5. Rollen: Familie ja (ändern nein), Kind / Freund / «Nur ansehen» / eigene Rechte / App-Schlüssel / ohne Anmeldung nein; Bedienermodus: niemand
  6. die Adresse steht in keiner Seite, nicht in /api/schema, /api/state, Diagnose-Paket, Protokoll und Ausgabe
  7. Pi-Fenster (Zählen und Öffnen mit Ersatz-Fenster und Ersatz-Browser)

  python3 werkzeuge/anzeige_logo_test.py [--datei X.py] [--bilder ORDNER]
"""
import argparse
import base64
import glob
import io
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
import zipfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
ZIEL = "https://example.org/anzeige-probe-4711"
FEHLER = []


def ok(b, text):
    print(("  ok    " if b else "  FEHLER ") + text, flush=True)
    if not b:
        FEHLER.append(text)
    return b


def geheim():
    return "Anz-" + base64.b16encode(os.urandom(5)).decode().lower()


# n Tipper mit festem Abstand direkt im Browser: unabhängig davon, wie schnell der Rechner gerade ist
TIPP = """([n, ms, sel]) => new Promise(res => { const h = document.querySelector(sel); let i = 0;
  const f = () => { h.dispatchEvent(new MouseEvent("click", {bubbles: true, cancelable: true})); if (++i < n) setTimeout(f, ms); else res(); }; f(); })"""


def tipp(pg, n, ms=130, sel="header h1"):
    pg.evaluate(TIPP, [n, ms, sel])


def fenster():
    """die Fenster-Funktionen aus der Quelle mit Ersatz für Fenster, Uhr und Browser (kein tkinter nötig)"""
    print("7) Pi-Fenster", flush=True)
    src = open(os.path.join(REPO, "quelle", "639sb_anzeige.py"), encoding="utf-8").read()
    i = src.index("if GUI_OK:  "); e = src.index("App._anzeige_open = _anzeige_open", i) + len("App._anzeige_open = _anzeige_open")
    uhr, jobs, auf, box = [10.0], {}, [], []

    class Zeit:
        monotonic = staticmethod(lambda: uhr[0])

    class Root:
        def after(self, ms, f):
            jobs[len(jobs) + 1] = [uhr[0] + ms / 1000, f]; return len(jobs)

        def after_cancel(self, j):
            jobs[j][1] = None

    class W:
        def __init__(self): self.b = []
        def bind(self, ev, f, add=None): self.b.append((ev, f, add))

    class Kopf:
        def __init__(self): self.k = [W(), W(), W()]
        def winfo_children(self): return self.k

    class App:
        tab = "live"
        def __init__(self): self.root, self.open_secs, self.reiter = Root(), set(), []
        def _build_header(self): self._title_box = Kopf()
        def _tab(self, t): self.reiter.append(t)

    class Netz:
        geht = True
        @staticmethod
        def create_connection(a, t):
            if not Netz.geht:
                raise OSError("aus")
            return io.BytesIO()
    mb = type(sys)("tkinter.messagebox")
    mb.askyesno = lambda t, x, parent=None: box.append(x) or True
    mb.showinfo = lambda t, x, parent=None: box.append(x)
    tk = type(sys)("tkinter"); tk.messagebox = mb
    wb = type(sys)("webbrowser"); wb.open = lambda u: auf.append(u) or True
    alt = {k: sys.modules.get(k) for k in ("tkinter", "tkinter.messagebox", "webbrowser")}
    sys.modules.update({"tkinter": tk, "tkinter.messagebox": mb, "webbrowser": wb})
    CFG = {"anzeige_url": ZIEL}
    ns = {"GUI_OK": True, "App": App, "CFG": CFG, "ANZEIGE_TAP_MS": 700, "ANZEIGE_WAIT_MS": 500, "time": Zeit, "threading": threading,
          "socket": Netz, "tr": lambda s: s, "anzeige_url_ok": lambda u: u.startswith("http")}
    try:
        exec(src[i:e], ns)
        a = App(); a._build_header()
        ok(all(len(w.b) == 1 and w.b[0][2] == "+" for w in a._title_box.k), "an Logo, Name und Version gebunden, vorhandenes Tippen bleibt")

        def los(n, ab):
            for _ in range(n):
                a._anzeige_tap(); uhr[0] += ab
            for _ in range(60):
                uhr[0] += 0.1
                for j in [x for x in jobs.values() if x[1] and x[0] <= uhr[0]]:
                    f, j[1] = j[1], None; f()
                time.sleep(0.002)
            uhr[0] += 5
            r = list(auf), list(box); auf.clear(); box.clear(); return r
        ok(los(3, 0.15) == ([ZIEL], []), "3×: der Browser des Pi öffnet die Seite")
        ok([los(n, t)[0] for n, t in ((1, 0.15), (2, 0.15), (4, 0.15), (7, 0.15), (3, 0.45))] == [[]] * 5, "1, 2, 4, 7 und langsame 3: nichts")
        Netz.geht = False; r = los(3, 0.15)
        ok(r[0] == [] and len(r[1]) == 1 and "example" not in r[1][0], "nicht erreichbar: Meldung ohne Adresse (%s)" % r[1]); Netz.geht = True
        CFG["anzeige_url"] = ""; r = los(3, 0.15)
        ok(r[0] == [] and a.reiter == ["settings"] and "sub:Device & help" in a.open_secs, "ohne Adresse: Frage, dann die Einstellung")
        CFG.update(anzeige_url=ZIEL, lock_on=True)
        ok(los(3, 0.15) == ([], []), "Bedienermodus: nichts")
    finally:
        for k, v in alt.items():
            if v is None:
                sys.modules.pop(k, None)
            else:
                sys.modules[k] = v


def web(datei, bilder):
    from playwright.sync_api import sync_playwright
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]
    tmp = tempfile.mkdtemp(prefix="mw_anzeige_"); cfg = os.path.join(tmp, "mw"); os.makedirs(cfg)
    st = {"source": "demo", "sim_on": False, "sim_url": "http://127.0.0.1:9", "sim_auto": False, "sim_autostart": False, "sim_autostart_v2": False, "sim_autoupd": False,
          "update_url": "", "lang": "de", "desktop_notice": False, "setup_done": True, "https_extra": False, "tours_auto": False, "news_popup": False, "dev_area": True}
    with open(os.path.join(cfg, "motionwatch_settings.json"), "w") as f:
        json.dump({"cfg": st}, f)
    pw_ = geheim(); base = "http://127.0.0.1:%d" % port; logp = os.path.join(tmp, "log.txt")
    logf = open(logp, "w")
    pr = subprocess.Popen([sys.executable, datei, "--headless", "--demo", "--port", str(port), "--bind", "127.0.0.1", "--config", cfg, "--web-password", pw_],
                          stdout=logf, stderr=subprocess.STDOUT, cwd=tmp)
    op = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def http(pfad, wer=("admin", pw_), daten=None, kopf=None):
        h = dict(kopf or {})
        if wer:
            h["Authorization"] = "Basic " + base64.b64encode(("%s:%s" % wer).encode()).decode()
        if daten is not None:
            h["Content-Type"] = "application/json"
        try:
            r = op.open(urllib.request.Request(base + pfad, data=None if daten is None else json.dumps(daten).encode(), headers=h), timeout=60)
            return r.status, r.read()
        except urllib.error.HTTPError as e:
            return e.code, e.read()
    setze = lambda v, wer=("admin", pw_): http("/api/text", wer, {"key": "anzeige_url", "value": v, "lang": "de"})
    try:
        for _i in range(240):
            if pr.poll() is not None:
                sys.exit("MoveEye hat sich beendet:\n" + open(logp, errors="replace").read()[-3000:])
            try:
                op.open(base + "/manifest.webmanifest", timeout=2); break
            except Exception:
                time.sleep(1)
        leute = {}
        for r in ("family", "kid", "friend", "view", "custom"):
            leute[r] = ("probe" + r, geheim())
            d = {"action": "add", "name": leute[r][0], "password": leute[r][1], "role": r, "lang": "de"}
            if r == "custom":
                d["perms"] = ["live", "settings"]
            z = json.loads(http("/api/users", daten=d)[1])
            if not z.get("ok"):
                ok(False, "Benutzer %s: %s" % (r, z))
        with sync_playwright() as p:
            br = p.chromium.launch(args=["--no-proxy-server"])
            jsf = []

            def seite(wer=("admin", pw_), w=390, h=844):
                ctx = br.new_context(viewport={"width": w, "height": h}, has_touch=True, is_mobile=True, device_scale_factor=2, locale="de-CH",
                                     http_credentials={"username": wer[0], "password": wer[1], "origin": base})
                ctx.route("https://example.org/**", lambda r: r.fulfill(status=200, content_type="text/html", body="<title>Ziel</title><h1>Ziel</h1>"))
                pg = ctx.new_page(); pg.on("pageerror", lambda e: jsf.append(str(e)[:300])); return ctx, pg

            def auf(pg, pfad):
                pg.goto(base + pfad, wait_until="domcontentloaded"); pg.wait_for_function("() => (document.querySelector('header h1') || {})._anz === true", timeout=60000)

            print("1) ohne Adresse", flush=True)
            ctx, pg = seite(); auf(pg, "/more"); tipp(pg, 3)
            pg.wait_for_selector("#anz-msg", timeout=20000)
            ok("Noch keine Adresse" in pg.inner_text("#anz-msg") and pg.locator("#anz-msg a").count() == 1, "Meldung mit Link: «%s»" % pg.inner_text("#anz-msg").replace("\n", " "))
            r = pg.evaluate("() => { const r = document.getElementById('anz-msg').getBoundingClientRect(); return [r.left, r.right, innerWidth]; }")
            ok(r[0] >= 0 and r[1] <= r[2], "Meldung im Bild (%s)" % r)
            if bilder:
                pg.screenshot(path=os.path.join(bilder, "anzeige_meldung.png"))
            pg.click("#anz-msg button"); ok(pg.locator("#anz-msg").count() == 0, "× schliesst")
            tipp(pg, 3); pg.wait_for_selector("#anz-msg a", timeout=20000); pg.click("#anz-msg a")

            print("2) Einstellung", flush=True)
            feld = "[data-key=anzeige_url] input"
            pg.wait_for_url("**/settings?setting=anzeige_url", timeout=20000)
            zu_sehen = "() => { const i = document.querySelector('#ms-page [data-key=anzeige_url] input'); return !!i && i.checkVisibility(); }"
            pg.wait_for_function("() => window.msFind && msFind('sec:Device & help')", timeout=90000)      # die Zeilen stehen
            try:
                pg.wait_for_function(zu_sehen, timeout=8000)
            except Exception:                              # ?setting= auf einem langsamen Gerät: Sache von 530 linkWarten (mehrstil_test), hier zählt das Feld
                print("  (Zeilen kamen später als der Sprung: nochmals gesprungen)"); pg.evaluate("() => { keyOpen('anzeige_url'); }")
                pg.wait_for_function(zu_sehen, timeout=20000)
            pg.wait_for_timeout(1500)
            ok(pg.evaluate(zu_sehen), "der Link zeigt die Einstellung")
            ok(pg.is_visible("#anz-hint") and "Push-Nachrichten kommen weiter" in pg.inner_text("#anz-hint"), "Hinweis steht darunter")
            if bilder:
                pg.locator(feld).scroll_into_view_if_needed(); pg.screenshot(path=os.path.join(bilder, "anzeige_einstellung_handy.png"))
            for bad in ("example.org", "javascript:alert(1)", "https://a:b@example.org/", "https://example.org/?token=abc"):
                ok(setze(bad)[0] == 400, "abgelehnt: " + bad)
            pg.fill(feld, "https://a:b@example.org/"); pg.locator(feld).press("Tab")
            pg.wait_for_function("() => /ohne Namen, Passwort/.test(document.querySelector('[data-key=anzeige_url] .err').textContent)", timeout=20000)
            ok(True, "Fehlertext auf Deutsch am Feld")
            pg.fill(feld, ZIEL); pg.locator(feld).press("Tab")
            pg.wait_for_function("() => { const i = document.querySelector('[data-key=anzeige_url] input'); return i.value === '' && /gesetzt/.test(i.placeholder); }", timeout=20000)
            ok(json.loads(http("/api/anzeige")[1])["url"] == ZIEL, "gespeichert; das Feld zeigt nur «gesetzt»")
            if bilder:
                pg.screenshot(path=os.path.join(bilder, "anzeige_einstellung_gesetzt.png"))

            print("3) Tippen", flush=True)
            for pfad in ("/", "/settings", "/more", "/recordings", "/help", "/radio"):
                auf(pg, pfad); tabs = len(ctx.pages); tipp(pg, 3)
                try:
                    pg.wait_for_url(ZIEL, timeout=20000); da = True
                except Exception:
                    da = False
                pg.go_back(wait_until="domcontentloaded") if da else None
                ok(da and len(ctx.pages) == tabs and pg.url.startswith(base) and pg.locator("header h1").count() == 1, "%s: 3× = Zielseite im gleichen Tab, Zurück = MoveEye" % pfad)
            auf(pg, "/more")
            for n, ms, was in ((1, 0, "1×"), (2, 130, "2×"), (4, 130, "4×"), (3, 420, "3× langsam")):
                tipp(pg, n, ms); pg.wait_for_timeout(1500)
                ok(pg.url.startswith(base) and pg.locator("#anz-msg").count() == 0, was + ": nichts")
            pg.evaluate("() => { window.__m = 0; window.marmot = () => { window.__m++; }; }")
            tipp(pg, 7); pg.wait_for_timeout(1500)
            ok(pg.evaluate("() => window.__m") == 1 and pg.url.startswith(base), "7×: Murmeltier, keine Anzeige")
            pg.evaluate("() => { window.__f = 0; const o = window.fetch; window.fetch = function (u) { if (String(u).startsWith('/fbx') || String(u).includes('/api/about')) window.__f++; return o.apply(this, arguments); }; }")
            vor = pg.evaluate("() => document.body.children.length"); pg.wait_for_timeout(3200); tipp(pg, 1, 0, "header h1 .ver")
            pg.wait_for_function("(v) => document.body.children.length > v", arg=vor, timeout=20000)
            ok(pg.url.startswith(base), "Versionsnummer 1×: «Über MoveEye» wie bisher")
            auf(pg, "/more"); b = pg.locator("header h1").bounding_box(); pg.mouse.move(b["x"] + 15, b["y"] + b["height"] / 2)
            pg.mouse.down(); pg.wait_for_timeout(1100); pg.mouse.up()
            pg.wait_for_url("**/settings?open=grp:dev", timeout=20000); ok(True, "langer Druck: Entwickler-Bereich wie bisher")
            ctx.close()
            ctx, pg = seite(w=820, h=1180); auf(pg, "/"); b = pg.locator("header h1").bounding_box()       # echte Berührungen, iPad
            for _ in range(3):
                pg.touchscreen.tap(b["x"] + 15, b["y"] + b["height"] / 2)
            try:
                pg.wait_for_url(ZIEL, timeout=20000); da = True
            except Exception:
                da = False
            ok(da, "iPad, echte Berührungen: 3× = Zielseite"); ctx.close()

            print("4) ohne Netz", flush=True)
            ctx, pg = seite(); auf(pg, "/more"); ctx.set_offline(True); tipp(pg, 3); pg.wait_for_selector("#anz-msg", timeout=20000)
            ok("kein Netz" in pg.inner_text("#anz-msg") and pg.url.startswith(base), "Meldung statt leerer Seite"); ctx.close()

            print("5) Rollen", flush=True)
            ctx, pg = seite(leute["family"]); auf(pg, "/more"); tipp(pg, 3); pg.wait_for_url(ZIEL, timeout=20000); ok(True, "Familie: 3× = Zielseite"); ctx.close()
            ok(setze("https://example.org/x", leute["family"])[0] == 403 and setze("https://example.org/x", leute["custom"])[0] == 403, "ändern: Familie und eigene Rechte (Einstellungen) abgelehnt")
            for r in ("kid", "friend", "view", "custom"):
                h = http("/more", leute[r]); a = http("/api/anzeige", leute[r])
                ok(h[0] == 200 and b"anz-css" not in h[1] and a[0] == 403 and ZIEL.encode() not in a[1], "%s: kein Code, keine Adresse (%s)" % (r, a[0]))
            for pfad in ("/info/", "/spiele/", "/almanach", "/api/anzeige", "/more"):
                s_, t_ = http(pfad, None)
                ok(b"anz-css" not in t_ and ZIEL.encode() not in t_ and (pfad.startswith("/api") is False or s_ == 401), "ohne Anmeldung %s: nichts (%s)" % (pfad, s_))
            z = json.loads(http("/api/appkeys", daten={"action": "create", "name": "probe"})[1]); k = z.get("key") or ""
            if ok(bool(k), "App-Schlüssel angelegt %s" % (z.get("error") or "")):
                ok(http("/api/anzeige", None, None, {"X-MoveEye-Key": k})[0] == 403, "App-Schlüssel: abgelehnt")

            print("6) die Adresse bleibt privat", flush=True)
            funde = [q for q in ("/", "/settings", "/more", "/help", "/api/schema?lang=de", "/api/schema?simple=0&lang=de", "/api/state", "/api/ui", "/api/alerts", "/api/zentral")
                     for w in (("admin", pw_), leute["family"], leute["kid"]) if ZIEL.encode() in http(q, w)[1]]
            ok(not funde, "in keiner Seite und keiner Antwort %s" % funde)
            s_, zb = http("/tools/diag.zip"); z = zipfile.ZipFile(io.BytesIO(zb))
            ok(s_ == 200 and not [n for n in z.namelist() if b"anzeige-probe" in z.read(n)] and '"anzeige_url": "***"' in z.read("settings_without_secrets.json").decode(), "Diagnose-Paket: «***»")
            rest = [os.path.relpath(os.path.join(o, n), tmp) for o, _d, nn in os.walk(tmp) for n in nn if b"anzeige-probe" in open(os.path.join(o, n), "rb").read()]
            ok(all("settings" in n for n in rest), "auf der Karte nur in den Einstellungen: %s" % rest)
            http("/api/set", daten={"key": "lock_on", "value": True})
            if json.loads(http("/api/state")[1]).get("state") is not None:
                a = http("/api/anzeige")[0]
                ok(a == 403, "Bedienermodus: niemand (%s)" % a)
            ok(not jsf, "keine JavaScript-Fehler %s" % jsf[:3])
            br.close()
    finally:
        pr.terminate()
        try:
            pr.wait(15)
        except subprocess.TimeoutExpired:
            pr.kill()
        logf.close()
        log = open(logp, errors="replace").read()
        if "Traceback (most recent call last)" in log:
            print(log[-3000:])
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser(description="3× aufs Logo = Anzeige")
    ap.add_argument("--datei", default=""); ap.add_argument("--bilder", default="")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei) if a.datei else sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                                              key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1]
    if a.bilder:
        os.makedirs(a.bilder, exist_ok=True)
    fenster()
    web(datei, a.bilder)
    print("Anzeige-Test " + ("OK" if not FEHLER else "FEHLGESCHLAGEN (%d)\n  - %s" % (len(FEHLER), "\n  - ".join(FEHLER))))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
