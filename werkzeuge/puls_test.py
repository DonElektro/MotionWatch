#!/usr/bin/env python3
"""Test «Puls»: Linie unter der Versionsnummer und Punkt bei LIVE (Teile 510 / 530, Besitzer 26. / 27.12.2026).

Der Puls schlägt nur, wenn wirklich neue Daten ankommen (gute Antwort von /api/state); nichts läuft von selbst weiter.
Startet MoveEye ohne Fenster mit der Demo und prüft im Browser (Handy 390 × 844), das Programm wird dafür echt angehalten (SIGSTOP):
  1. läuft: grün, ein Schlag je Antwort, höchstens eine offene Abfrage, keine endlose Animation; ein Aufruf mitten in einer Abfrage
     (nach einem Knopfdruck) wird nicht verschluckt
  2. angehalten: orange nach rund 3 s, rot nach rund 8 s, Sekunden statt Versionsnummer, LIVE nicht mehr grün, kein Schlag;
     weiter: sofort wie vorher
  3. Antworten 1,5 s später: bleibt grün; 2 bis 5 s später: nur gemessen; Fehler 500 / 401 zählen nicht als Daten
  4. Tab versteckt und zurück, Handy geschlafen (Zeitsprung): nie kurz rot
  5. «Bewegung reduzieren»: nur die Farbe
  6. 390 und 393 px: eine Zeile mit und ohne Radio in Klassisch, Liste, Kacheln, hell und dunkel; «120 s» verschiebt nichts;
  8. ab 5.41.0 (haupt-35): jede Seite mit der Versionsnummer im Kopf hat den Puls – alle Reiter und Unterreiter (aus der Leiste gelesen) in
     drei Stilen, 390 und 393 px, mit und ohne Radio, dazu jede Seite aus «Mehr» und «Werkzeuge» im HTML
  9. eine Seite ohne /api/state (Mehr): Schlag je Antwort von /api/version, rund eine Abfrage pro Sekunde, nie zwei zugleich, auch bei
     langsamen Antworten; angehalten orange / rot mit Sekunden; 401 / 500 sind keine Daten; versteckt, im Fenster von «Mehr» und unter
     einem Fenster über den ganzen Schirm keine Abfrage

  python3 werkzeuge/puls_test.py [--datei X.py] [--bilder ORDNER] [--ohne-messung] [--nur start|seiten]
"""
import argparse
import glob
import json
import os
import re
import shutil
import signal
import sys
import tempfile
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import durchklicken as dk  # noqa: E402

FEHLER = []
INIT = """try{if(!sessionStorage.getItem('pt')){sessionStorage.setItem('pt','1');localStorage.setItem('mw-lang','de');localStorage.setItem('mw-sheet','full');}}catch(e){}
(() => { const F = window.fetch, N = performance.now.bind(performance); window.__verz = 0; window.__code = 0; window.__off = 0; window.__v = 1; window.__log = []; window.__auf = 0; window.__max = 0;
  let a0 = N(), b0 = a0; window.__tempo = v => { const n = N(); b0 += (n - a0) * window.__v; a0 = n; window.__v = v; };      // the clock of the page runs v times as fast
  // («DEMO» beside the version is only in the demo and takes the place of the buttons on a phone: hidden here)
  performance.now = () => b0 + (N() - a0) * window.__v + window.__off;
  // open questions counted in the page itself, from the call until answer / body / abort (the browser reports an abort outside a moment late: 27.12.2026)
  // the question of the pulse on the pages without /api/state: /api/version with a time limit (the check for a new version has none)
  window.__vn = 0; window.__vauf = 0; window.__vmax = 0;
  window.fetch = function (u, o) { if (String(u) === '/api/version' && o && o.signal) {
      window.__vn++; window.__vmax = Math.max(window.__vmax, ++window.__vauf); let zu = () => { window.__vauf--; zu = () => {}; };
      return holen(u, o).then(r => { if (!r.ok) zu(); const J = r.json.bind(r); r.json = () => J().finally(() => zu()); return r; }, x => { zu(); throw x; }); }
    if (!String(u).startsWith('/api/state?lang=')) return F.apply(this, arguments);
    window.__max = Math.max(window.__max, ++window.__auf); let zu = () => { window.__auf--; zu = () => {}; };
    return holen(u, o).then(r => { const J = r.json.bind(r); r.json = () => J().finally(() => zu()); return r; }, x => { zu(); throw x; }); };
  const holen = async function (u, o) { {
      if (window.__verz) await new Promise((r, x) => { const t = setTimeout(r, window.__verz); if (o && o.signal) o.signal.addEventListener('abort', () => { clearTimeout(t); x(new DOMException('', 'AbortError')); }); });
      if (window.__code) return new Response('{"error":"x"}', {status: window.__code, headers: {'Content-Type': 'application/json'}}); }
    return F(u, o); };
  document.addEventListener('DOMContentLoaded', () => { const B = document.body;
    new MutationObserver(L => L.forEach(m => window.__log.push([Math.round(N()), m.attributeName === 'data-mb' ? 'schlag' : B.dataset.mp]))).observe(B, {attributes: true, attributeFilter: ['data-mp', 'data-mb']});
    const s = document.createElement('style'); s.textContent = '#g2-ov,#g2-spot,#g2-bub,#gd-card,.g2-tt,[class*=g2-tt],header h1 .badge,header h1 .mwk-chips{display:none!important}'; document.head.appendChild(s); });
})();"""
LAGE = """() => { const q = s => document.querySelector(s), r = e => { if (!e || !e.getClientRects().length) return null; const b = e.getBoundingClientRect(); return [b.left, b.top, b.right, b.bottom].map(x => Math.round(x * 10) / 10); };
  const v = q('header h1 .ver'), L = q('.vtag .live'), P = L && getComputedStyle(L, '::before'), sv = q('.mpv svg'), S = q('.mpv .mps'), T = q('.mpv .mpt'), z = q('.mpz'), f = q('.mpf');
  const vis = e => !!e && getComputedStyle(e).visibility === 'visible';
  return {mp: document.body.dataset.mp, ver: r(v), svg: r(sv), h1: r(q('header h1')), kopf: r(q('header')), radio: r(q('#mwk-radio')),
    knoepfe: [...document.querySelectorAll('.hdr-ctl > *')].map(r).filter(Boolean), breit: document.documentElement.scrollWidth - innerWidth,
    zahl: vis(T) ? T.textContent : '', sek: vis(S) ? S.textContent : '', puls: vis(z), flach: vis(f), farbe: sv && getComputedStyle(sv).color, live: P && P.backgroundColor,
    dauer: P && P.animationIterationCount, anim: [P && P.animationName, z && getComputedStyle(z).animationName], label: sv && sv.getAttribute('aria-label'), conn: q('#b-conn') && q('#b-conn').textContent}; }"""


def ok(gut, text):
    print(("  ok    " if gut else "  FEHLER ") + text, flush=True)
    if not gut:
        FEHLER.append(text)


def farbe(s):
    r, g, b = [float(x) for x in re.findall(r"[\d.]+", s or "0,0,0")[:3]]
    return "gruen" if g > r * 1.3 and g > b * 1.2 else "rot" if r > g * 1.6 and r > b * 1.5 and g < r * .66 and g - b < r * .2 else "orange" if r > g > b else "grau"


ZWEI_ZEILEN = {"/sim"}         # the symbols of the bar stand among the buttons there: two lines since before the pulse (measured with 5.40.0, 27.12.2026)


def eine_zeile(z, zwei=False):
    """the pulse sits under the number, the buttons stand beside it on the same line, nothing overlaps or sticks out
    (zwei: the buttons stand on their own line below)"""
    if not (z["ver"] and z["svg"] and z["knoepfe"]):
        return False
    v, m = z["ver"], (z["h1"][1] + z["h1"][3]) / 2
    if zwei:
        m, v = (z["knoepfe"][0][1] + z["knoepfe"][0][3]) / 2, [v[0], v[1], 0, v[3]]
        if any(k[1] < v[3] for k in z["knoepfe"]):
            return False
    return (z["breit"] <= 0 and all(abs((k[1] + k[3]) / 2 - m) < 12 and k[0] >= v[2] - .5 and k[2] <= 394 for k in z["knoepfe"])
            and z["svg"][0] >= v[0] - 1 and z["svg"][2] <= z["ver"][2] + 1 and v[1] >= z["kopf"][1] and v[3] <= z["kopf"][3])


RADIO = "h => { const r = document.querySelector('#mwk-radio'); if (r) { Object.defineProperty(r, 'hidden', {configurable: true, get: () => !h, set: () => {}}); r.toggleAttribute('hidden', !h); } }"
SICHT = """() => { window.__sicht = v => { Object.defineProperty(document, 'hidden', {configurable: true, get: () => !v}); Object.defineProperty(document, 'visibilityState', {configurable: true, get: () => v ? 'visible' : 'hidden'});
  document.dispatchEvent(new Event('visibilitychange')); }; }"""


def andere_seiten(seite, setzen, op, base, proc, bild):
    """8. and 9.: the pages besides Live / Schutz / Einstellungen"""
    def holen(p):
        try:
            with op.open(base + p, timeout=60) as r:
                return r.read().decode("utf-8", "replace") if "text/html" in (r.headers.get("Content-Type") or "") else ""
        except Exception as e:
            print("     (%s: %s)" % (p, str(e)[:80])); return ""

    print("8. alle Seiten mit der Versionsnummer")
    leiste, html = ["/"], {"/": holen("/")}
    for p in leiste:                                             # the tabs and their sub tabs, read from the bar itself
        html.setdefault(p, holen(p))
        for nav in re.findall(r'<nav class="(?:sub)?nav">.*?</nav>', html[p], re.S):
            leiste += [h for h in dict.fromkeys(re.findall(r'<a href="(/[a-z0-9_/-]*)"', nav)) if h not in leiste]
    ok(len(leiste) >= 12 and {"/zones", "/cams", "/more", "/help", "/lastnight"} <= set(leiste), "%d Reiter und Unterreiter: %s" % (len(leiste), " ".join(leiste)))
    mehr = [h for q in ("/more", "/tools") for h in re.findall(r'href="(/[a-z0-9_/-]+)"', html.get(q) or holen(q)) if not re.match(r"/(api|tv|k|g|p|x|na|l|game|static|i18n|app-icon|logout)(/|$)", h)]
    for p in dict.fromkeys(mehr):
        html.setdefault(p, holen(p))
    kopf = [p for p, h in html.items() if '<span class="ver">' in h]; ohne = [p for p in kopf if html[p].count("window.MWP = {") != 1]
    ok(len(kopf) >= len(leiste) and not ohne, "%d Seiten zeigen die Versionsnummer, jede hat den Puls genau einmal%s" % (len(kopf), ", ohne: " + " ".join(ohne) if ohne else ""))
    for stil, th in (("classic", "dark"), ("apple", "light"), ("kacheln", "dark")):
        setzen(**{"mw-stil": stil, "mw-theme": th}); ctx, pg = seite("/more")
        for p in leiste:
            if p in ("/", "/protect", "/settings"):
                continue                                         # (parts 1 to 7)
            pg.goto(base + p, wait_until="domcontentloaded"); fehlt = []
            try:
                pg.wait_for_function("() => document.body.dataset.mp === 'ok'", timeout=3000 if ohne else 15000)
            except Exception:
                ok(False, "%s, %s: %s kein Puls" % (stil, th, p)); continue
            pg.wait_for_timeout(700)
            for w in (390, 393):
                pg.set_viewport_size({"width": w, "height": 844})
                for radio in (False, True):
                    pg.evaluate(RADIO, radio); pg.wait_for_timeout(120); z = pg.evaluate(LAGE)
                    if not (eine_zeile(z, p in ZWEI_ZEILEN) and bool(z["radio"]) == radio and farbe(z["farbe"]) == "gruen" and z["puls"] and z["label"] == "Pi verbunden"):
                        fehlt.append("%d px %s Radio %s" % (w, "mit" if radio else "ohne", json.dumps({k: z[k] for k in ("ver", "svg", "h1", "kopf", "radio", "knoepfe", "breit", "farbe", "label")})))
            bild(pg, "seite_%s_%s" % (stil, p.strip("/").replace("/", "_"))); ok(not fehlt, "%s, %s: %s %s, grün %s" % (stil, th, p, "Knöpfe wie bisher in der zweiten Zeile" if p in ZWEI_ZEILEN else "eine Zeile", "; ".join(fehlt)))
        ctx.close()
    setzen(**{"mw-stil": "classic", "mw-theme": "dark"})

    print("9. Mehr: fragt selbst")
    ctx, pg = seite("/more"); log = lambda: pg.evaluate("() => window.__log.splice(0)"); vn = lambda: pg.evaluate("() => window.__vn")
    try:
        pg.wait_for_function("() => document.body.dataset.mp === 'ok'", timeout=15000)
    except Exception:
        ok(False, "Mehr: kein Puls"); ctx.close(); return
    pg.wait_for_timeout(2500); log(); a0 = vn(); pg.wait_for_timeout(10000); S, k = sum(x[1] == "schlag" for x in log()), vn() - a0; z = pg.evaluate(LAGE)
    ok(7 <= k <= 11 and abs(S - k) <= 1 and "none" not in z["anim"][1], "rund eine Abfrage pro Sekunde, ein Schlag je Antwort (%d Abfragen, %d Schläge in 10 s)" % (k, S))
    pg.wait_for_timeout(3000); os.kill(proc.pid, signal.SIGSTOP)
    try:
        pg.wait_for_timeout(5500); zo = pg.evaluate(LAGE); pg.wait_for_timeout(6500); zr = pg.evaluate(LAGE); L = log(); bild(pg, "mehr_rot")
    finally:
        os.kill(proc.pid, signal.SIGCONT)
    letzte = max([x[0] for x in L if x[1] == "schlag"] or [0]); t = {k: next((x[0] - letzte for x in L if x[1] == k and x[0] >= letzte), -1) for k in ("alt", "aus")}
    print("     MESSWERT: orange nach %d ms, rot nach %d ms seit den letzten Daten" % (t["alt"], t["aus"]))
    ok(2900 <= t["alt"] <= 3700 and 7900 <= t["aus"] <= 8700 and zo["mp"] == "alt" and farbe(zo["farbe"]) == "orange" and zo["zahl"] == z["zahl"], "angehalten: orange nach rund 3 s, rot nach rund 8 s")
    ok(zr["mp"] == "aus" and farbe(zr["farbe"]) == "rot" and zr["flach"] and not zr["puls"] and not zr["zahl"] and re.match(r"^1[0-3] s$", zr["sek"]) and zr["ver"] == z["ver"], "rot, flach, «%s» statt der Versionsnummer, nichts verschoben" % zr["sek"])
    pg.wait_for_timeout(3000); ok(pg.evaluate(LAGE)["mp"] == "ok", "weiter: wieder grün")
    pg.evaluate("() => { window.__verz = 1500; }"); pg.wait_for_timeout(3000); log(); pg.wait_for_timeout(9000); L = log()
    ok(not any(x[1] in ("alt", "aus") for x in L) and sum(x[1] == "schlag" for x in L) >= 4, "1,5 s Verzögerung: bleibt grün")
    pg.evaluate("() => { window.__verz = 9000; }"); pg.wait_for_timeout(14000); pg.evaluate("() => { window.__verz = 0; }"); pg.wait_for_timeout(7000)
    for c in (401, 500):
        pg.evaluate("c => { window.__code = c; }", c); pg.wait_for_timeout(1000); log(); pg.wait_for_timeout(3500)
        ok(pg.evaluate("() => document.body.dataset.mp") == "alt" and not any(x[1] == "schlag" for x in log()), "Antwort %d zählt nicht als Daten" % c)
        pg.evaluate("() => { window.__code = 0; }"); pg.wait_for_timeout(2500)
    pg.evaluate(SICHT); pg.evaluate("() => __sicht(false)"); pg.wait_for_timeout(300); a0 = vn(); log(); pg.wait_for_timeout(10000); k = vn() - a0; L = log()
    pg.evaluate("() => __sicht(true)"); pg.wait_for_timeout(2500); L += log()
    ok(k == 0, "versteckt: keine Abfrage in 10 s (%d)" % k)
    ok(not any(x[1] in ("alt", "aus") for x in L) and pg.evaluate("() => document.body.dataset.mp") == "ok", "zurück: nie rot, nie orange, gleich wieder grün")
    pg.evaluate("() => MWFX.openFrame('/radio', 'Radio')"); pg.wait_for_timeout(4000); a0 = vn(); log(); pg.wait_for_timeout(4000)
    f = pg.evaluate("() => { const w = document.querySelector('#fx-frame iframe'); return w && w.contentWindow.__vn; }")
    ok(vn() == a0 and f == 0, "Fenster über dem ganzen Schirm: weder die Seite dahinter noch die im Fenster fragt (%s, %s)" % (vn() - a0, f))
    pg.go_back(); pg.wait_for_timeout(3000); L = log()
    ok(not any(x[1] in ("alt", "aus") for x in L) and pg.evaluate("() => document.body.dataset.mp") == "ok", "Fenster zu: gleich wieder grün")
    mx = pg.evaluate("() => window.__vmax"); ok(mx == 1, "nie mehr als eine offene Abfrage (höchstens %d)" % mx); ctx.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--bilder", default="")
    ap.add_argument("--ohne-messung", action="store_true", help="die Messung mit 2 bis 5 s Verzögerung auslassen")
    ap.add_argument("--nur", choices=("start", "seiten"), default="", help="nur die Startseite (1–7) oder nur die übrigen Seiten (8–9)")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or os.environ.get("MW") or max(glob.glob(os.path.join(REPO, "webcam_bewegung_*_*_*.py")),
                            key=lambda p: [int(x) for x in re.findall(r"(\d+)_(\d+)_(\d+)\.py$", p)[0]]))
    print("Puls: %s" % os.path.basename(datei), flush=True)
    if a.bilder:
        os.makedirs(a.bilder, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="mw_puls_")
    proc, base = dk.starten(datei, tmp, dk.freier_port())
    pwm = urllib.request.HTTPPasswordMgrWithDefaultRealm(); pwm.add_password(None, base, "admin", dk.PASSWORT)
    op = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPBasicAuthHandler(pwm))

    def setzen(**w):
        op.open(urllib.request.Request(base + "/api/ui", data=json.dumps({"set": w}).encode(), headers={"Content-Type": "application/json"}), timeout=30).read()
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"]); js = []

            def seite(pfad="/", w=390, **k):
                ctx = br.new_context(viewport={"width": w, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=2, locale="de-CH",
                                     http_credentials={"username": "admin", "password": dk.PASSWORT}, **k)
                ctx.add_init_script(INIT); pg = ctx.new_page(); pg.on("pageerror", lambda e: js.append(str(e)[:200]))
                pg.goto(base + pfad, wait_until="domcontentloaded")
                return ctx, pg

            def bereit(pg):
                pg.wait_for_function("() => document.body.dataset.mp === 'ok'", timeout=60000)

            def bild(pg, name):
                if a.bilder:
                    pg.screenshot(path=os.path.join(a.bilder, name + ".png"), clip={"x": 0, "y": 0, "width": 390, "height": 150})
            log = lambda pg: pg.evaluate("() => window.__log.splice(0)")
            setzen(**{"mw-stil": "classic", "mw-lang": "de", "mw-theme": "dark"})
            if a.nur == "seiten":
                andere_seiten(seite, setzen, op, base, proc, bild); br.close()
                ok(not js, "keine JavaScript-Fehler %s" % js[:3]); return schluss()
            ctx, pg = seite()
            n = {"max": 0, "alle": 0}; offen = set()

            def auf(r):
                if "/api/state?lang=" in r.url:
                    offen.add(r); n["alle"] += 1; n["max"] = max(n["max"], len(offen))

            def zu(r):
                offen.discard(r)
            pg.on("request", auf); pg.on("requestfinished", zu); pg.on("requestfailed", zu)

            print("1. läuft")
            try:
                bereit(pg)
            except Exception:
                ok(False, "kein Puls auf der Startseite"); return schluss()
            pg.wait_for_timeout(5000); log(pg); n0 = n["alle"]; pg.wait_for_timeout(6000)
            L, z = log(pg), pg.evaluate(LAGE); S = [x for x in L if x[1] == "schlag"]
            ok(z["mp"] == "ok" and farbe(z["farbe"]) == "gruen" and farbe(z["live"]) == "gruen" and z["puls"] and not z["flach"] and z["zahl"].count(".") == 2 and not z["sek"],
               "grün, Pulslinie, Versionsnummer %s, LIVE grün" % z["zahl"])
            ok(len(S) >= 4 and abs(len(S) - (n["alle"] - n0)) <= 1, "ein Schlag je Antwort (%d Schläge, %d Abfragen in 6 s)" % (len(S), n["alle"] - n0))
            ok(z["dauer"] == "1", "keine Animation, die von selbst weiterläuft (LIVE: %s)" % z["dauer"])
            ok(eine_zeile(z), "Kopf in einer Zeile (%s)" % z["ver"])
            ok(z["label"] == "Pi verbunden", "Text für Vorleser: %s" % z["label"])
            bild(pg, "laeuft")
            m = pg.evaluate("""async () => { window.__verz = 600; await refresh(); let k = 0; const F = window.fetch; window.fetch = function (u) { if (String(u).startsWith('/api/state?lang=')) k++; return F.apply(this, arguments); };
              const a = refresh(); const k1 = k; const b = refresh(), c = refresh(); const gleich = b === c; await a; await b; const r = [k1, gleich, k]; window.fetch = F; window.__verz = 0; return r; }""")
            ok(m[1] and m[2] == m[0] + 1, "Aufrufe während einer Abfrage: danach genau eine weitere %s" % m)

            print("2. angehalten")
            log(pg); pg.wait_for_timeout(3000); os.kill(proc.pid, signal.SIGSTOP)
            try:
                pg.wait_for_timeout(5500); zo = pg.evaluate(LAGE); bild(pg, "orange"); pg.wait_for_timeout(6500); zr = pg.evaluate(LAGE); bild(pg, "rot")
                L = log(pg); letzte = max([x[0] for x in L if x[1] == "schlag"] or [0]); t = {k: next((x[0] - letzte for x in L if x[1] == k and x[0] >= letzte), -1) for k in ("alt", "aus")}
            finally:
                os.kill(proc.pid, signal.SIGCONT)
            print("     MESSWERT: orange nach %d ms, rot nach %d ms seit den letzten Daten" % (t["alt"], t["aus"]))
            ok(2900 <= t["alt"] <= 3700 and 7900 <= t["aus"] <= 8700, "orange nach rund 3 s, rot nach rund 8 s")
            ok(zo["mp"] == "alt" and farbe(zo["farbe"]) == "orange" and farbe(zo["live"]) == "orange" and zo["puls"] and "none" in zo["anim"][1] and zo["zahl"] == z["zahl"], "orange, steht still, Versionsnummer bleibt")
            ok(zr["mp"] == "aus" and farbe(zr["farbe"]) == "rot" and farbe(zr["live"]) == "rot" and zr["flach"] and not zr["puls"] and not zr["zahl"] and re.match(r"^1[0-3] s$", zr["sek"]),
               "rot, flach, «%s» statt der Versionsnummer, LIVE nicht mehr grün" % zr["sek"])
            ok(zr["conn"] == "Pi nicht erreichbar", "Chip: %s" % zr["conn"])
            ok(n["max"] == 1, "nie mehr als eine offene Abfrage (höchstens %d)" % n["max"])
            pg.wait_for_timeout(3000); z2 = pg.evaluate(LAGE); L = log(pg)
            ok(z2["mp"] == "ok" and z2["zahl"] == z["zahl"] and not z2["sek"] and z2["ver"] == z["ver"], "weiter: alles wie vorher")

            print("3. langsame und schlechte Antworten")
            for v in (1500,) + (() if a.ohne_messung else (2000, 2500, 3000, 4000, 5000)):
                pg.evaluate("v => { window.__verz = v; }", v); pg.wait_for_timeout(v + 1500); log(pg); pg.wait_for_timeout(20000); L = log(pg)
                o, r = sum(x[1] == "alt" for x in L), sum(x[1] == "aus" for x in L)
                if v == 1500:
                    ok(o == 0 and r == 0 and sum(x[1] == "schlag" for x in L) >= 6, "1,5 s Verzögerung: bleibt grün")
                else:
                    print("     MESSWERT: %.1f s Verzögerung: %d-mal orange, %d-mal rot, %d Schläge in 20 s" % (v / 1000, o, r, sum(x[1] == "schlag" for x in L)))
            for c in (500, 401):
                pg.evaluate("c => { window.__verz = 0; window.__code = 0; }", c); pg.wait_for_timeout(3000); pg.evaluate("c => { window.__code = c; }", c); pg.wait_for_timeout(1000); log(pg); pg.wait_for_timeout(3500)
                ok(pg.evaluate("() => document.body.dataset.mp") == "alt" and not any(x[1] == "schlag" for x in log(pg)), "Antwort %d zählt nicht als Daten" % c)
            pg.evaluate("() => { window.__code = 0; }"); pg.wait_for_timeout(2500)

            print("4. Vordergrund")
            pg.evaluate("""() => { window.__sicht = v => { Object.defineProperty(document, 'hidden', {configurable: true, get: () => !v}); Object.defineProperty(document, 'visibilityState', {configurable: true, get: () => v ? 'visible' : 'hidden'});
              document.dispatchEvent(new Event('visibilitychange')); }; }"""); log(pg)
            pg.evaluate("() => __sicht(false)"); os.kill(proc.pid, signal.SIGSTOP); pg.wait_for_timeout(10000); L1 = log(pg)
            pg.evaluate("() => __sicht(true)"); pg.wait_for_timeout(1500); L2 = log(pg); os.kill(proc.pid, signal.SIGCONT); pg.wait_for_timeout(2000); L3 = log(pg)
            ok(not any(x[1] == "aus" for x in L1 + L2 + L3) and L3 and pg.evaluate("() => document.body.dataset.mp") == "ok", "10 s versteckt (ohne Antworten) und zurück: nie rot, danach grün")
            mx = pg.evaluate("() => window.__max"); ok(mx == 1, "auch beim Zurückkommen nie mehr als eine offene Abfrage (höchstens %d)" % mx)
            pg.evaluate("() => { window.__off += 600000; }"); pg.wait_for_timeout(1500); L = log(pg)
            ok(not any(x[1] in ("aus", "alt") for x in L) and pg.evaluate("() => document.body.dataset.mp") == "ok", "10 Min. geschlafen ohne Meldung des Browsers: nie rot, nie orange")

            print("5. langes Alter")
            pg.evaluate("() => { window.__code = 500; __tempo(6); }"); pg.wait_for_function("() => /^1[2-9]\\d s$/.test(document.querySelector('.mps').textContent)", timeout=60000)
            zl = pg.evaluate(LAGE); bild(pg, "rot_lang"); pg.evaluate("() => { window.__code = 0; __tempo(1); }")
            ok(zl["ver"] == z["ver"] and zl["h1"] == z["h1"] and zl["kopf"][3] == z["kopf"][3], "«%s» verschiebt nichts" % zl["sek"])
            ctx.close()

            print("6. Bewegung reduzieren")
            ctx, pg = seite(reduced_motion="reduce"); bereit(pg); pg.wait_for_timeout(2500); z = pg.evaluate(LAGE)
            ok(z["anim"] == ["none", "none"] and farbe(z["farbe"]) == "gruen", "nur die Farbe, keine Bewegung %s" % z["anim"]); ctx.close()

            print("7. Stile")
            for stil in ("classic", "apple", "kacheln"):
                for th in ("dark", "light"):
                    setzen(**{"mw-stil": stil, "mw-theme": th})
                    ctx, pg = seite(); bereit(pg); pg.wait_for_timeout(1500)
                    for w in (390, 393):
                        pg.set_viewport_size({"width": w, "height": 844})
                        for radio in (False, True):
                            pg.evaluate("h => { const r = document.querySelector('#mwk-radio'); if (r) { Object.defineProperty(r, 'hidden', {configurable: true, get: () => !h, set: () => {}}); r.toggleAttribute('hidden', !h); } }", radio); pg.wait_for_timeout(250); z = pg.evaluate(LAGE)
                            ok(eine_zeile(z) and bool(z["radio"]) == radio and farbe(z["farbe"]) == "gruen", "%s, %s, %d px, %s Radio: eine Zeile, grün" % (stil, th, w, "mit" if radio else "ohne"))
                            if w == 390:
                                bild(pg, "%s_%s_%s" % (stil, th, "radio" if radio else "ohne"))
                    f = {}
                    for s in ("alt", "aus"):
                        f[s] = farbe(pg.evaluate("s => { document.body.dataset.mp = s; return getComputedStyle(document.querySelector('.mpv svg')).color; }", s))
                    ok(f == {"alt": "orange", "aus": "rot"}, "%s, %s: Farben %s" % (stil, th, f))
                    ctx.close()
            setzen(**{"mw-stil": "classic", "mw-theme": "dark"})
            if a.nur != "start":
                andere_seiten(seite, setzen, op, base, proc, bild)
            br.close()
            ok(not js, "keine JavaScript-Fehler %s" % js[:3])
        return schluss()
    finally:
        try:
            os.kill(proc.pid, signal.SIGCONT)
        except OSError:
            pass
        proc.terminate()
        try:
            proc.wait(15)
        except Exception:
            proc.kill()
        shutil.rmtree(tmp, ignore_errors=True)


def schluss():
    print("\nPuls-Test " + ("OK" if not FEHLER else "FEHLGESCHLAGEN (%d):\n  - " % len(FEHLER) + "\n  - ".join(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
