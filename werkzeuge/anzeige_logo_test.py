#!/usr/bin/env python3
"""Test «Anzeige»: 3× schnell auf das MoveEye-Logo tippen (Teil 639sb, Besitzer 23.12.2026 23:26, Codewort).

Startet MoveEye mit der Demo-Kamera und prüft mit Playwright; die Zielseite ist gestellt (https://example.org):
  1. ohne Adresse: Meldung mit Link zur Einstellung, der Link öffnet und zeigt sie; × schliesst
  2. Einstellung: Hinweis sichtbar, falsche Adressen / Zugangsdaten abgelehnt, gespeicherte Adresse kommt nie zurück
  3. mehrere Seiten: 3× = Zielseite im gleichen Tab, «Zurück» = wieder MoveEye; 1, 2, 4 und langsame 3 Tipper: nichts; 7× = Murmeltier;
     Versionsnummer 1× = «Über MoveEye»; langer Druck = Entwickler-Bereich
  4. ohne Netz: Meldung, die Seite bleibt
  5. Rollen: Familie ja (ändern nein), Kind / Freund / «Nur ansehen» / eigene Rechte / ohne Anmeldung nein
     (App-Schlüssel und Bedienermodus gehen in der Demo nicht: anzeige_selftest)
  6. die Adresse steht in keiner Seite, nicht in /api/schema, /api/state, Diagnose-Paket, Protokoll und Ausgabe
  7. Pi-Fenster (Zählen und Öffnen mit Ersatz-Fenster und Ersatz-Browser); das Feld «Adresse der Anzeige» steht in «Einfach» und
     «Experte» genau einmal, in der Webseite in beiden als Hauptzeile (nicht unter «Feineinstellungen»)
  8. ab 5.42.0 eigene Ansicht (Besitzer 27.12.2026, haupt-37): Einfügen (Zwischenablage oder Feld) und Löschen in den Einstellungen, klare
     Meldungen; 3× = kleines Fenster unten auf jeder Seite mit Logo, auch ohne Internet, nie doppelt, × / Esc / «Ganz öffnen»; Seite dahinter
     bedienbar; Kopf, Meldung, Wecker, Untermenü liegen darüber; Handy hoch und quer, iPad, PC ganz im Bild
  9. Abschottung: kein Zugriff auf die Seite / Cookies / Speicher, kein Abruf, kein Wegnavigieren (Fenster geht zu), auch im Tab;
     Rollen, Grösse, fremde Seiten, nicht in Seiten / Diagnose-Paket / Protokoll / Testversion

  python3 werkzeuge/anzeige_logo_test.py [--datei X.py] [--bilder ORDNER]
"""
import argparse
import base64
import glob
import http.server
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
MARKE = "ansicht-probe-0815"
ANSICHT = """<!doctype html><html lang="de"><head><meta charset="utf-8"><style>body{font:16px sans-serif;margin:12px}</style></head><body>
<h1>%s</h1><label><input type="checkbox" id="h"> Haken</label> <a id="weg" href="https://weg.example/link?d=1">weg</a> <a id="oben" target="_top" href="https://weg.example/top">oben</a>
<img alt="" src="https://weg.example/bild.png"><link rel="stylesheet" href="https://weg.example/a.css"><script src="https://weg.example/a.js"></script>
<script>window.lief = 1;</script></body></html>""" % MARKE

# wie die Taste «Ansicht kopieren» sie liefert: eigenes CSP-Meta, ein Skript setzt gespeicherte Feldwerte ein und meldet Änderungen per postMessage
KOPIE = """<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src data:; font-src data:">
<title>Kopie</title></head><body><h1>Kopie</h1><input id="a"><input type="checkbox" id="b"><select id="c"><option>eins</option><option>zwei</option></select><textarea id="d"></textarea>
<script>(function () { var z = ["Wert A", true, "zwei", "Zeile 1\\nZeile 2"], f = [].slice.call(document.querySelectorAll("input,select,textarea"));
  f.forEach(function (e, i) { if (e.type === "checkbox") e.checked = z[i]; else e.value = z[i]; });
  addEventListener("input", function () { window.gemeldet = (window.gemeldet || 0) + 1;
    parent.postMessage({zustand: f.map(function (e) { return e.type === "checkbox" ? e.checked : e.value; })}, "*"); }); window.lief = 1; })();</script></body></html>"""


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


FELD = r"""
import json, os, re, sys
exec(re.search(r'FAKE_TK = r\"\"\"(.*?)\"\"\"', open(sys.argv[2], encoding="utf-8").read(), re.S).group(1), {})
ns = {"__name__": "mw_anz_feld", "__file__": os.path.abspath(sys.argv[1])}
exec(compile(open(sys.argv[1], encoding="utf-8").read(), sys.argv[1], "exec"), ns)
tk, L, r = sys.modules["tkinter"], [], {}
alt = ns["ttk"].Label
ns["ttk"].Label = lambda *a, **k: (L.append(str(k.get("text") or "")), alt(*a, **k))[1]
for einfach in (True, False):
    ns["CFG"].update(lang="de", ui_simple=einfach)
    a = object.__new__(ns["App"])
    a.status_labels, a.vars, a.value_labels, a.open_secs, a.subs = {}, {}, {}, set(), {}
    a._g2_q = lambda *x, **k: None
    a.root = tk.Frame()
    L.clear()
    a._build_section("Device & help", tk.Frame())
    web = [x for s in ns["web_schema"]("de") if s["id"] == "Device & help" for x in s["texts"] if x["key"] == "anzeige_url"]
    r["Einfach" if einfach else "Experte"] = [sum(t.startswith("Adresse der Anzeige") for t in L), len(web), any(x.get("fine") for x in web)]
print("FELD " + json.dumps(r))
"""


def feld(datei):
    """das Eingabefeld im Pi-Fenster (echter Fenster-Code, Ersatz-tkinter) und in der Webseite, «Einfach» und «Experte»"""
    heim = tempfile.mkdtemp(prefix="mw_anz_feld_")
    try:
        p = subprocess.run([sys.executable, "-c", FELD, datei, os.path.join(HIER, "lupe_test.py")], capture_output=True, text=True,
                           timeout=300, env=dict(os.environ, MOTIONWATCH_HOME=heim, DISPLAY=":99"))
    finally:
        shutil.rmtree(heim, ignore_errors=True)
    m = re.search(r"^FELD (.*)$", p.stdout, re.M)
    r = json.loads(m.group(1)) if m else {}
    for w in ("Einfach", "Experte"):
        n = r.get(w) or [None] * 3
        ok(n[0] == 1, "Pi-Fenster «%s»: Feld «Adresse der Anzeige» genau einmal (%s)%s" % (w, n[0], "" if m else " " + (p.stdout + p.stderr)[-600:]))
        ok(n[1:] == [1, False], "Webseite «%s»: eine Hauptzeile (%s)" % (w, n[1:]))


ZU = r"""async () => { const o = {}, zu = async (n, f) => { try { const v = await f(); o[n] = v === undefined ? "offen" : "offen: " + String(v).slice(0, 60); } catch (e) { o[n] = "zu"; } };
  await zu("Seite", () => parent.document.title); await zu("oberste Seite", () => top.document.body.innerHTML); await zu("Cookies", () => document.cookie);
  await zu("localStorage", () => localStorage.length); await zu("sessionStorage", () => sessionStorage.length);
  await zu("Abruf MoveEye", () => fetch("/api/state").then(r => r.status)); await zu("Abruf aussen", () => fetch("https://weg.example/f", {mode: "no-cors"}).then(() => 1));
  await zu("Bild aussen", () => new Promise((a, b) => { const i = new Image(); i.onload = () => a(1); i.onerror = b; i.src = "https://weg.example/i.png"; }));
  await zu("neuer Tab", () => { if (!window.open("https://weg.example/t")) throw 0; return 1; }); await zu("oberste Adresse", () => { top.location.href = "https://weg.example/top2"; });
  return [o, window.lief, origin]; }"""
OBEN = r"""(sel) => { const e = document.querySelector(sel), w = document.getElementById("anz-win"); if (!e || !w) return "fehlt: " + sel; const alt = e.style.pointerEvents; e.style.pointerEvents = "auto";
  const a = e.getBoundingClientRect(), b = w.getBoundingClientRect(), l = Math.max(a.left, b.left), r = Math.min(a.right, b.right), t = Math.max(a.top, b.top), u = Math.min(a.bottom, b.bottom);
  if (r - l < 2 || u - t < 2) { e.style.pointerEvents = alt; return "kein Überlapp"; }
  const x = document.elementFromPoint((l + r) / 2, (t + u) / 2); e.style.pointerEvents = alt; return !!x && (e === x || e.contains(x)); }"""
LAGE = r"""() => { const r = document.getElementById("anz-win").getBoundingClientRect(), h = document.querySelector("header").getBoundingClientRect(), k = [...document.querySelectorAll("#anz-win button")].map(b => b.getBoundingClientRect());
  const g = [...document.querySelectorAll("#anz-win button")].every(b => { const q = b.getBoundingClientRect(), x = document.elementFromPoint(q.left + q.width / 2, q.top + q.height / 2); return x === b; });
  return {l: r.left, r: innerWidth - r.right, u: innerHeight - r.bottom, w: r.width, h: r.height, frei: r.top >= h.bottom - 1, tipp: Math.min(...k.map(q => Math.min(q.width, q.height))), antippbar: g}; }"""


def ansicht(p):
    """8) und 9): die eigene Ansicht im kleinen Fenster (p = die Helfer aus web())"""
    hole, seite, auf, leute, base, bilder, admin = (p[k] for k in ("http", "seite", "auf", "leute", "base", "bilder", "admin"))
    sende = lambda text, wer=admin, kopf=None, pfad="/api/anzeige/ansicht": p["roh"](pfad, wer, text.encode() if isinstance(text, str) else text, kopf)
    rahmen = lambda pg: next((f for f in pg.frames if f.url.endswith("/api/anzeige/ansicht")), None)

    def fenster_auf(pg):
        tipp(pg, 3); pg.wait_for_selector("#anz-win", timeout=20000)
        for _ in range(100):
            f = rahmen(pg)
            try:
                if f and f.evaluate("() => window.lief") == 1:
                    return f
            except Exception:                              # der Rahmen lädt noch
                pass
            pg.wait_for_timeout(100)
        return None
    print("8) eigene Ansicht: einfügen", flush=True)
    ctx, pg = seite(); raus = []

    class Fremd(http.server.BaseHTTPRequestHandler):       # ein echter fremder Server zählt, was wirklich ankommt (Browser-Ereignisse melden auch Gesperrtes)
        def do_GET(self):
            raus.append(self.path); self.send_response(200); self.send_header("Content-Type", "text/html"); self.end_headers(); self.wfile.write(b"weg")

        def log_message(self, *a):
            pass
    fremd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Fremd); threading.Thread(target=fremd.serve_forever, daemon=True).start()
    FREMD = "http://127.0.0.1:%d" % fremd.server_address[1]
    ANSICHT, ZU = (x.replace("https://weg.example", FREMD) for x in (globals()["ANSICHT"], globals()["ZU"]))
    urllib.request.build_opener(urllib.request.ProxyHandler({})).open(FREMD + "/kontrolle", timeout=20).read()
    ok(raus == ["/kontrolle"], "Kontrolle: der fremde Server zählt mit")
    pg.on("dialog", lambda d: d.accept())

    def einst():
        pg.goto(base + "/settings?setting=anzeige_url", wait_until="domcontentloaded")
        pg.wait_for_function("() => window.msFind && msFind('sec:Device & help')", timeout=90000); pg.wait_for_timeout(800)
        pg.evaluate("() => keyOpen('anzeige_url')"); pg.wait_for_selector("#anz-view .anz-in", state="visible", timeout=20000)
    try:
        einst(); da = True
    except Exception:
        da = False
    if not ok(da, "«Ansicht einfügen» steht bei der Adresse der Anzeige"):
        ctx.close(); return
    ok("Keine Ansicht" in pg.inner_text(".anz-st") and pg.is_disabled(".anz-del"), "noch keine gespeichert, «Löschen» gesperrt")
    pg.click(".anz-in"); pg.wait_for_selector(".anz-f textarea", state="visible", timeout=20000)
    ok(True, "Zwischenablage nicht freigegeben: Feld zum Einsetzen")
    for text, soll in (("", "nichts da"), ("nur Text", "keine ganze HTML-Seite"), (ANSICHT + " " * 300 * 1024, "höchstens 300 KB")):
        pg.fill(".anz-f textarea", text); pg.click(".anz-f button")
        pg.wait_for_function("(t) => document.querySelector('#anz-view .err').textContent.includes(t)", arg=soll, timeout=20000)
    ok(json.loads(hole("/api/anzeige")[1])["view"] is None, "leer, falsch, zu gross: verständliche Meldung, nichts gespeichert")
    if bilder:
        pg.screenshot(path=os.path.join(bilder, "ansicht_feld.png"))
    pg.fill(".anz-f textarea", ANSICHT); pg.click(".anz-f button")
    pg.wait_for_function("() => /Gespeichert: \\d\\d\\.\\d\\d\\.\\d{4}, \\d\\d:\\d\\d, \\d+ KB/.test(document.querySelector('.anz-st').textContent)", timeout=20000)
    ok(pg.is_hidden(".anz-f") and pg.is_enabled(".anz-del"), "gespeichert: «%s»" % pg.inner_text(".anz-st"))
    r = pg.evaluate("() => ['.anz-in', '.anz-del'].map(s => { const q = document.querySelector(s).getBoundingClientRect(); return [Math.round(q.top), q.height, q.right <= innerWidth]; })")
    ok(r[0][0] == r[1][0] and min(r[0][1], r[1][1]) >= 44 and r[0][2] and r[1][2], "beide Tasten nebeneinander, mindestens 44 px (%s)" % r)
    if bilder:
        pg.locator("#anz-view").scroll_into_view_if_needed(); pg.wait_for_timeout(2500); pg.screenshot(path=os.path.join(bilder, "ansicht_einstellung.png"))
    ctx.grant_permissions(["clipboard-read", "clipboard-write"], origin=base)
    pg.evaluate("(t) => navigator.clipboard.writeText(t)", ANSICHT + "<!-- zwei -->"); pg.click(".anz-in")
    for _ in range(100):
        if b"zwei" in hole("/api/anzeige/ansicht")[1]:
            break
        pg.wait_for_timeout(100)
    ok(hole("/api/anzeige/ansicht")[1] == (ANSICHT + "<!-- zwei -->").encode(), "Zwischenablage freigegeben: ein Tipp genügt, der Inhalt bleibt Byte für Byte gleich")

    print("   Fenster", flush=True)
    for pfad in ("/", "/settings", "/more", "/recordings", "/help", "/radio"):
        auf(pg, pfad); f = fenster_auf(pg); g = pg.evaluate(LAGE)
        ok(f and pg.url.split("#")[0] == base + pfad and abs(g["l"] - 8) < 1 and abs(g["r"] - 8) < 1 and abs(g["u"] - 8) < 1 and abs(g["h"] - 422) < 2 and g["tipp"] >= 44 and g["antippbar"],
           "%s: Fenster unten, halbe Höhe, MoveEye bleibt offen %s" % (pfad, g))
    auf(pg, "/more"); f = fenster_auf(pg); f.check("#h"); tipp(pg, 3); pg.wait_for_timeout(1500)
    ok(pg.locator("#anz-win").count() == 1 and rahmen(pg).is_checked("#h"), "nochmals 3×: bleibt ein Fenster, nichts neu geladen")
    if bilder:
        pg.screenshot(path=os.path.join(bilder, "ansicht_handy.png"))
    vor = pg.evaluate("() => scrollY"); pg.mouse.move(195, 250); pg.mouse.wheel(0, 300); pg.wait_for_timeout(500)
    ok(pg.evaluate("() => scrollY") > vor and pg.evaluate("() => { const a = [...document.querySelectorAll('main a[href]')].find(x => { const r = x.getBoundingClientRect(); return r.height && r.top > 150 && r.bottom < 400; }); if (!a) return false; const r = a.getBoundingClientRect(); return a.contains(document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2)); }"),
       "Seite dahinter rollt und lässt sich antippen")
    pg.click("#anz-win .anz-x"); ok(pg.locator("#anz-win").count() == 0 and pg.evaluate("() => document.activeElement === document.querySelector('header h1')"), "× schliesst, Fokus zurück")
    f = fenster_auf(pg); ok(not f.is_checked("#h"), "Eingaben sind nach dem Schliessen weg")
    pg.keyboard.press("Escape"); ok(pg.locator("#anz-win").count() == 0, "Esc schliesst")
    pg.evaluate("() => Object.defineProperty(navigator, 'onLine', {get: () => false, configurable: true})")
    ok(fenster_auf(pg) and pg.locator("#anz-msg").count() == 0, "Gerät ohne Internet: die Ansicht kommt vom Pi")
    pg.click("#anz-win .anz-o"); ok("kein Netz" in pg.inner_text("#anz-msg") and pg.locator("#anz-win").count() == 1, "«Ganz öffnen» ohne Netz: Meldung wie bisher")
    auf(pg, "/more"); fenster_auf(pg); pg.click("#anz-win .anz-o"); pg.wait_for_url(ZIEL, timeout=20000); ok(True, "«Ganz öffnen»: die Adresse im gleichen Tab")

    print("   Alarm liegt darüber", flush=True)
    auf(pg, "/"); fenster_auf(pg)
    probe = "document.body.classList.add('alarmflash'); toast('🔔 Person erkannt'); wakePaint({wake: {state: 'ring', text: 'Probe'}});"
    a, b = pg.evaluate("() => { const oben = %s; %s const a = oben('#wk-ban'); document.getElementById('wk-ban').remove(); return [a, oben('#toast')]; }" % (OBEN, probe))   # (in einem Zug: der nächste Stand vom Gerät räumt den Wecker weg)
    if bilder:
        pg.evaluate("() => { %s }" % probe); pg.wait_for_timeout(300); pg.screenshot(path=os.path.join(bilder, "ansicht_alarm.png"))
    ok(a is True and b is True, "Wecker (%s) und Alarm-Meldung (%s) liegen über dem Fenster" % (a, b))
    z = pg.evaluate("""() => { const zi = e => +getComputedStyle(e).zIndex || 0, w = zi(document.getElementById('anz-win')), d = (id, c) => { const e = document.createElement('div'); e.id = id || ''; e.className = c || ''; document.body.appendChild(e); const v = zi(e); e.remove(); return v; };
      return [w, zi(document.querySelector('header')), zi(document.getElementById('pip')), d('', 'sndpop'), d('fx-dim'), d('updbar'), d('langmenu')]; }""")
    ok(all(x > z[0] for x in z[1:]), "tiefer als Kopf, kleines Live-Bild, Glocke, Untermenüs, Update, Sprache %s" % z)
    pg.evaluate("() => document.body.classList.add('videoonly')"); ok(pg.is_hidden("#anz-win"), "Vollbild: das Fenster deckt nichts zu")

    print("9) Abschottung", flush=True)
    auf(pg, "/more"); raus.clear(); f = fenster_auf(pg); o, lief, urspr = f.evaluate(ZU)
    ok(lief == 1 and urspr == "null" and all(v == "zu" for k, v in o.items() if k != "oberste Adresse"), "alles zu: %s" % o)
    pg.wait_for_timeout(700); ok(not raus and pg.url == base + "/more", "nichts nach aussen geladen, MoveEye bleibt stehen %s" % raus)
    pg.evaluate("() => { window.__n = 0; addEventListener('message', () => { window.__n++; }); }"); f.evaluate("() => { top.postMessage({a: 1}, '*'); parent.postMessage('anzWeg', '*'); }"); pg.wait_for_timeout(500)
    ok(pg.evaluate("() => window.__n") == 1 and pg.locator("#anz-win").count() == 1, "Nachrichten aus der Ansicht bewirken nichts")
    for was, js in (("location", "() => { setTimeout(() => { location.href = '%s/raus?d=geheim'; }, 0); }" % FREMD), ("Link", "() => { setTimeout(() => document.getElementById('weg').click(), 0); }"),
                    ("meta refresh", "() => { const m = document.createElement('meta'); m.httpEquiv = 'refresh'; m.content = '0;url=%s/meta?d=geheim'; document.head.appendChild(m); }" % FREMD),
                    ("Formular", "() => { const f = document.createElement('form'); f.action = '%s/form'; document.body.appendChild(f); setTimeout(() => f.submit(), 0); }" % FREMD),
                    ("MoveEye im Rahmen", "() => { setTimeout(() => { location.href = '/more'; }, 0); }")):
        if pg.locator("#anz-win").count():
            pg.click("#anz-win .anz-x")
        raus.clear(); f = fenster_auf(pg); f.evaluate(js); pg.wait_for_timeout(2500); weg = pg.locator("#anz-win").count() == 0
        ok(not raus and pg.url == base + "/more" and (weg or was == "Formular"), "Wegnavigieren (%s): nichts geht hinaus%s %s" % (was, ", Fenster zu" if weg else "", raus))
    tab = ctx.new_page(); raus.clear(); tab.goto(base + "/api/anzeige/ansicht"); tab.wait_for_timeout(1000); f = next((x for x in tab.frames if x != tab.main_frame), None)
    ok(f and MARKE in f.inner_text("body") and f.evaluate("() => origin") == "null" and tab.is_visible("#top a") and not raus, "im Tab ebenso abgeschottet, mit ×")
    f.evaluate("() => { setTimeout(() => { location.href = '%s/tab?d=geheim'; }, 0); }" % FREMD); tab.wait_for_timeout(2000)
    ok(not raus and tab.url.startswith(base), "im Tab: auch von dort geht nichts hinaus"); tab.close()

    print("   Dokument von «Ansicht kopieren»", flush=True)
    ok(sende(KOPIE)[0] == 200, "mit eigenem CSP-Meta angenommen"); auf(pg, "/more"); f = fenster_auf(pg)
    werte = "() => [a.value, b.checked, c.value, d.value]"; soll = ["Wert A", True, "zwei", "Zeile 1\nZeile 2"]; zust = "() => JSON.stringify([Object.entries(localStorage).filter(e => /anz|zustand|ansicht/i.test(e[0])), Object.keys(sessionStorage)])"
    ok(f and f.evaluate(werte) == soll and f.evaluate("() => origin") == "null", "gespeicherte Feldwerte erscheinen im abgeschotteten Rahmen %s" % (f and f.evaluate(werte)))
    if bilder:
        pg.screenshot(path=os.path.join(bilder, "ansicht_kopie.png"))
    vor = pg.evaluate(zust), hole("/api/anzeige/ansicht")[1]; f.fill("#a", "geändert"); f.uncheck("#b"); pg.wait_for_timeout(500)
    ok(f.evaluate("() => window.gemeldet") >= 2 and (pg.evaluate(zust), hole("/api/anzeige/ansicht")[1]) == vor and pg.locator("#anz-win").count() == 1 and pg.url == base + "/more", "Meldungen {zustand: […]} wertet MoveEye nicht aus")
    pg.click("#anz-win .anz-x"); f = fenster_auf(pg); ok(f and f.evaluate(werte) == soll, "nach dem Schliessen gelten wieder die gespeicherten Werte"); pg.click("#anz-win .anz-x")
    sende(ANSICHT + "<!-- zwei -->")

    print("   Rollen, Grösse, privat", flush=True)
    s_, t_, k_ = p["roh"]("/api/anzeige/ansicht", admin)
    csp = k_.get("Content-Security-Policy", "")
    ok(s_ == 200 and csp.startswith("sandbox allow-scripts; default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src data:; font-src data:; media-src data:; form-action 'none'; base-uri 'none'; frame-ancestors 'self'")
       and "same-origin" not in csp and k_.get("X-Frame-Options") == "SAMEORIGIN" and k_.get("Cache-Control") == "no-store" and k_.get("X-Content-Type-Options") == "nosniff", "Kopfzeilen der Ansicht")
    s_, t_, k_ = p["roh"]("/api/anzeige/ansicht", leute["family"])
    ok(s_ == 200 and t_ == (ANSICHT + "<!-- zwei -->").encode(), "Familie bekommt sie unverändert (keine Einschübe von MoveEye)")
    ok(sende(ANSICHT, leute["family"])[0] == 403 and sende("", leute["family"], pfad="/api/anzeige/loeschen")[0] == 403, "Familie: einfügen und löschen abgelehnt")
    for r in ("kid", "friend", "view", "custom"):
        c = [hole(q, leute[r]) for q in ("/api/anzeige/ansicht", "/api/anzeige/rahmen")] + [sende(ANSICHT, leute[r]), sende("", leute[r], pfad="/api/anzeige/loeschen")]
        ok(all(x[0] == 403 and MARKE.encode() not in x[1] for x in c), "%s: nichts lesen, nichts ändern" % r)
    ok([hole(q, None)[0] for q in ("/api/anzeige/ansicht", "/api/anzeige/rahmen")] == [401, 401] and sende(ANSICHT, None)[0] == 401, "ohne Anmeldung: nichts")
    ok(sende(ANSICHT, kopf={"Origin": "https://fremd.example"})[0] == 403 and sende("", kopf={"Origin": "null"}, pfad="/api/anzeige/loeschen")[0] == 403, "fremde Seite (auch die Ansicht selbst): abgelehnt")
    ok(p["nur_kopf"](50 * 1024 * 1024) == 413 and p["nur_kopf"](None) in (411, 413), "zu gross oder ohne Länge: abgelehnt, bevor etwas gelesen ist")
    ok(sende(b"\xff\xfe<html></html>")[0] == 400 and hole("/api/anzeige/ansicht")[1].endswith(b"<!-- zwei -->"), "kein Text: abgelehnt, die alte Ansicht bleibt")
    ctx2, p2 = seite(leute["family"]); auf(p2, "/more"); ok(fenster_auf(p2) and "anz-in" not in p2.content(), "Familie: Fenster ja, Einfügen nein"); ctx2.close()
    funde = [q for q in ("/", "/settings", "/more", "/help", "/api/schema?lang=de", "/api/state", "/api/ui", "/api/zentral", "/api/anzeige", "/info/", "/spiele/") if MARKE.encode() in hole(q)[1]]
    z = zipfile.ZipFile(io.BytesIO(hole("/tools/diag.zip")[1]))
    ok(not funde and not [n for n in z.namelist() if MARKE.encode() in z.read(n) or "ansicht" in n], "in keiner anderen Antwort und nicht im Diagnose-Paket %s" % funde)
    orte = [(n, oct(os.stat(os.path.join(o, n)).st_mode & 0o777)) for o, _d, nn in os.walk(p["tmp"]) for n in nn if MARKE.encode() in open(os.path.join(o, n), "rb").read()]
    ok(orte == [("anzeige_ansicht.html", "0o600")], "auf der Karte nur in der eigenen Datei, nur für MoveEye lesbar %s" % orte)

    print("   Grössen und Stile", flush=True)
    for name, w, h, soll in (("handyquer", 844, 390, (420, None)), ("handyklein", 667, 375, (420, None)), ("ipad", 820, 1180, (420, 520)), ("pc", 1440, 900, (420, 520))):
        ctx2, p2 = seite(w=w, h=h); auf(p2, "/more"); f = fenster_auf(p2); g = p2.evaluate(LAGE)
        ok(f and abs(g["r"] - 8) < 1 and abs(g["u"] - 8) < 1 and g["l"] >= 0 and g["w"] == soll[0] and (g["h"] == soll[1] if soll[1] else 150 <= g["h"] <= 520) and g["frei"] and g["antippbar"], "%s: unten rechts, ganz im Bild %s" % (name, g))
        if bilder:
            p2.screenshot(path=os.path.join(bilder, "ansicht_%s.png" % name))
        ctx2.close()
    farben = set()
    for stil in ("classic", "apple", "kacheln"):
        for hell in ("light", "dark"):
            pg.goto(base + "/more", wait_until="domcontentloaded"); pg.evaluate("([s, h]) => { localStorage.setItem('mw-stil', s); localStorage.setItem('mw-theme', h); }", [stil, hell])
            auf(pg, "/more"); f = fenster_auf(pg); g = pg.evaluate(LAGE); farben.add(pg.evaluate("() => { const c = getComputedStyle(document.querySelector('#anz-win .anz-x')), k = getComputedStyle(document.querySelector('#anz-win>div')); return c.color + ' / ' + k.backgroundColor; }"))
            if not (f and g["antippbar"] and g["tipp"] >= 44 and g["frei"]):
                ok(False, "Stil %s %s: %s" % (stil, hell, g))
            if bilder:
                pg.screenshot(path=os.path.join(bilder, "ansicht_stil_%s_%s.png" % (stil, hell)))
    ok(len(farben) == 1, "drei Stile, hell und dunkel: Kopfzeile immer dunkel, Tasten 44 px %s" % farben)

    print("   löschen", flush=True)
    hole("/api/text", daten={"key": "anzeige_url", "value": " ", "lang": "de"}); auf(pg, "/more"); fenster_auf(pg)
    ok(pg.locator("#anz-win .anz-o").count() == 0 and pg.locator("#anz-win .anz-x").count() == 1, "ohne Adresse: kein «Ganz öffnen»")
    hole("/api/text", daten={"key": "anzeige_url", "value": ZIEL, "lang": "de"})
    einst(); pg.click(".anz-del"); pg.wait_for_function("() => /Keine Ansicht/.test(document.querySelector('.anz-st').textContent)", timeout=20000)
    ok(hole("/api/anzeige/ansicht")[0] == 404 and not os.path.exists(os.path.join(p["cfg"], "anzeige_ansicht.html")), "«Löschen» (mit Rückfrage): Datei weg")
    auf(pg, "/more"); tipp(pg, 3); pg.wait_for_url(ZIEL, timeout=20000); ok(True, "ohne Ansicht: 3× öffnet die Adresse wie bisher"); ctx.close()
    log = json.dumps(json.loads(hole("/api/log?lang=de")[1]), ensure_ascii=False) if hole("/api/log?lang=de")[0] == 200 else ""
    ok(MARKE not in log, "Protokoll ohne Inhalt")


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
    def roh(pfad, wer=None, daten=None, kopf=None):
        """wie http, der Körper geht unverändert hinaus (HTML); (Zahl, Inhalt, Kopfzeilen)"""
        h = dict({"Content-Type": "text/html; charset=utf-8"} if daten is not None else {}, **(kopf or {}))
        if wer:
            h["Authorization"] = "Basic " + base64.b64encode(("%s:%s" % wer).encode()).decode()
        try:
            r = op.open(urllib.request.Request(base + pfad, data=daten, headers=h, method="GET" if daten is None else "POST"), timeout=60)
            return r.status, r.read(), dict(r.headers)
        except urllib.error.HTTPError as e:
            return e.code, e.read(), dict(e.headers)

    def nur_kopf(laenge):
        """nur die Kopfzeilen eines POST senden: kommt die Antwort, ohne dass der Körper je da war?"""
        with socket.create_connection(("127.0.0.1", port), 20) as c:
            c.sendall(("POST /api/anzeige/ansicht HTTP/1.1\r\nHost: 127.0.0.1:%d\r\nAuthorization: Basic %s\r\nContent-Type: text/html\r\n%s\r\n" % (
                port, base64.b64encode(("admin:" + pw_).encode()).decode(), "Transfer-Encoding: chunked\r\n" if laenge is None else "Content-Length: %d\r\n" % laenge)).encode())
            return int(c.recv(200).split()[1])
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
            pg.click("#ms-bar .sg-i")                      # 31.12.2026 (moveeye-9): lange Erklärungen stehen hinter dem ⓘ der Seite
            ok(pg.is_visible("#ms-page .sg-itx") and "Push-Nachrichten kommen weiter" in pg.inner_text("#ms-page .sg-itx"), "der Hinweis steht hinter dem ⓘ")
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
            print("6) die Adresse bleibt privat", flush=True)
            funde = [q for q in ("/", "/settings", "/more", "/help", "/api/schema?lang=de", "/api/schema?simple=0&lang=de", "/api/state", "/api/ui", "/api/zentral")
                     for w in (("admin", pw_), leute["family"], leute["kid"]) if ZIEL.encode() in http(q, w)[1]]
            ok(not funde, "in keiner Seite und keiner Antwort %s" % funde)
            s_, zb = http("/tools/diag.zip"); z = zipfile.ZipFile(io.BytesIO(zb))
            ok(s_ == 200 and not [n for n in z.namelist() if b"anzeige-probe" in z.read(n)] and '"anzeige_url": "***"' in z.read("settings_without_secrets.json").decode(), "Diagnose-Paket: «***»")
            rest = [os.path.relpath(os.path.join(o, n), tmp) for o, _d, nn in os.walk(tmp) for n in nn if b"anzeige-probe" in open(os.path.join(o, n), "rb").read()]
            ok(all("settings" in n for n in rest), "auf der Karte nur in den Einstellungen: %s" % rest)
            ansicht({"http": http, "roh": roh, "nur_kopf": nur_kopf, "seite": seite, "auf": auf, "leute": leute, "base": base, "bilder": bilder, "admin": ("admin", pw_), "tmp": tmp, "cfg": cfg})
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
    feld(datei)
    web(datei, a.bilder)
    print("Anzeige-Test " + ("OK" if not FEHLER else "FEHLGESCHLAGEN (%d)\n  - %s" % (len(FEHLER), "\n  - ".join(FEHLER))))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
