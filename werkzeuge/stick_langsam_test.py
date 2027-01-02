#!/usr/bin/env python3
"""Test «Stick bei langsamer Verbindung» und «Graue Tasten bleiben stehen» (Besitzer 02.01.2027, Codewort, Nr. moveeye-19).

Ein laufendes MoveEye (Demo), die Live-Seite im Browser. Die Leitung wird in der Seite nachgestellt: jeder Befehl an /api/stick
braucht hin und zurück zusammen so lange wie angegeben, mit Schwankung (Befehle überholen sich).
  1. Stick 3 s ganz nach rechts: der Kopf dreht mit 1 s Verzögerung fast so weit wie ohne (früher rund ein Zehntel);
     überholen sich die Befehle stark, zählen die überholten nicht, dann mindestens ein Viertel
  2. Loslassen: danach bewegt kein verspäteter Befehl den Kopf mehr
  3. Ohne neuen Befehl läuft der Kopf nicht weiter (Leitung mitten im Drehen weg)
  4. Ein neuer Griff nach einer Pause beginnt ohne Sprung; Sender ohne Nummern gehen wie bisher
  5. Tasten ohne Gerät: auch 30 s nach dem Öffnen grau an ihrem Platz, Antippen nennt den Grund, die Reihenfolge lässt sich ändern

  python3 werkzeuge/stick_langsam_test.py [--datei X.py]
"""
import argparse, base64, glob, json, os, re, shutil, socket, subprocess, sys, tempfile, time, urllib.request

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PW = "Stick-" + base64.b16encode(os.urandom(5)).decode().lower()
LEITUNG = """() => { const f0 = window.fetch.bind(window), L = window.__L = {ms: 0, jit: 0, tot: false, weg: 0, n: 0, last: 0};
  const w = ms => new Promise(r => setTimeout(r, ms));
  window.fetch = async (u, o) => { if (typeof u !== 'string' || u.indexOf('/api/stick') !== 0) return f0(u, o);
    L.weg++; L.n++; const d = L.ms / 2 + (L.jit ? (L.n % 3) * L.jit : 0);
    try { await w(d); if (L.tot) { await w(4000); throw new Error('weg'); } const r = await f0(u, o); await w(L.ms / 2); L.last = Date.now(); return r; } finally { L.weg--; } }; }"""
fehler = []


def ok(b, t):
    print(("  ok    " if b else "  FEHLER ") + t, flush=True)
    if not b:
        fehler.append(t)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--datei", default=""); a = ap.parse_args()
    datei = os.path.abspath(a.datei) if a.datei else sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                                         key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1]
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]
    tmp = tempfile.mkdtemp(prefix="mw_stick_"); cfg = os.path.join(tmp, "mw"); os.makedirs(cfg)
    st = {"source": "demo", "sim_on": False, "sim_url": "http://127.0.0.1:9", "sim_auto": False, "sim_autostart": False, "sim_autostart_v2": False,
          "sim_autoupd": False, "update_url": "", "lang": "de", "desktop_notice": False, "setup_done": True, "https_extra": False}
    json.dump({"cfg": st}, open(os.path.join(cfg, "motionwatch_settings.json"), "w"))
    log = open(os.path.join(tmp, "log.txt"), "w"); base = "http://127.0.0.1:%d" % port
    p = subprocess.Popen([sys.executable, datei, "--headless", "--demo", "--port", str(port), "--bind", "127.0.0.1", "--config", cfg,
                          "--web-password", PW], stdout=log, stderr=subprocess.STDOUT, cwd=tmp)
    try:
        op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        for _ in range(240):
            if p.poll() is not None:
                sys.exit("MoveEye hat sich beendet:\n" + open(os.path.join(tmp, "log.txt"), errors="replace").read()[-3000:])
            try:
                op.open(base + "/manifest.webmanifest", timeout=2); break
            except Exception:
                time.sleep(1)
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])
            pg = br.new_context(viewport={"width": 1180, "height": 820}, http_credentials={"username": "admin", "password": PW}).new_page()
            js = []; pg.on("pageerror", lambda e: js.append(str(e)[:300]))
            lauf(pg, base); ok(not js, "keine Fehler im Browser %s" % js[:3]); br.close()
    finally:
        p.terminate()
        try:
            p.wait(15)
        except subprocess.TimeoutExpired:
            p.kill()
        log.close(); tx = open(os.path.join(tmp, "log.txt"), errors="replace").read()
        if "Traceback (most recent call last)" in tx:
            print(tx[-3000:])
        shutil.rmtree(tmp, ignore_errors=True)
    print("Stick-Test " + ("OK" if not fehler else "FEHLGESCHLAGEN (%d)" % len(fehler)))
    return 1 if fehler else 0


def lauf(pg, base):
    pg.add_init_script("try { localStorage.setItem('mw-lang', 'de'); if (!localStorage.getItem('mw-live-view')) localStorage.setItem('mw-live-view', '{\"joy\":\"on\"}'); } catch (e) {}")
    pg.goto(base + "/", wait_until="domcontentloaded")
    pg.wait_for_function("() => typeof qsPaint === 'function' && typeof QSJ !== 'undefined' && QSJ && document.querySelector('#qsw > button')", timeout=40000)
    pg.evaluate("() => { ['g2-ov', 'g2-spot', 'g2-bub', 'gd-card'].forEach(i => { const e = document.getElementById(i); if (e) e.remove(); }); }")
    pg.wait_for_function("() => document.getElementById('stick').clientWidth > 20", timeout=20000)      # «Joystick: immer» (die Demo hat keinen Kopf)
    pg.evaluate(LEITUNG)
    post = lambda u, d: pg.request.post(base + u, data=json.dumps(d), headers={"Content-Type": "application/json", "X-Requested-With": "fetch"}).json()
    lage = lambda: post("/api/stick", {"x": 0, "y": 0})["pan"]

    def links():
        for _ in range(12):
            r = post("/api/move", {"dir": "left", "step": 25})
        time.sleep(1.6); return r["pan"]
    pg.evaluate("() => { const s = document.getElementById('stick'); s.scrollIntoView({block: 'center'}); document.getElementById('stick-speed').value = '30'; }")
    fingerweg = """(an) => { const s = document.getElementById('stick'), r = s.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2;
      const e = (t, dx) => s.dispatchEvent(new PointerEvent(t, {pointerId: 1, clientX: x + dx, clientY: y, bubbles: true, cancelable: true}));
      s.setPointerCapture = () => {}; if (an) { e('pointerdown', 0); e('pointermove', r.width); } else e('pointerup', 0); }"""

    def fahrt(ms, jit=0, dauer=2500):
        v = links(); pg.evaluate("([m, j]) => { window.__L.ms = m; window.__L.jit = j; }", [ms, jit])
        pg.evaluate(fingerweg, True); pg.wait_for_timeout(dauer); pg.evaluate(fingerweg, False)
        pg.wait_for_timeout(ms // 2 + 120); los = lage_still(pg); pg.wait_for_function("() => window.__L.weg === 0", timeout=20000); pg.wait_for_timeout(300)
        return los - v, lage_still(pg) - v

    def lage_still(pg):          # nur lesen: ein Stick-Befehl von hier aus würde den Kopf anhalten
        return pg.request.get(base + "/api/state").json()["cfg"]["pan"]
    print("1 drehen, 2 loslassen")
    schnell, _ = fahrt(0); ok(schnell > 25, "ohne Verzögerung: %.1f %% in 2,5 s" % schnell)
    for ms, jit, anteil in ((400, 0, .7), (1000, 0, .55), (1000, 250, .25)):
        los, ende = fahrt(ms, jit)
        ok(ende >= anteil * schnell, "%d ms%s: %.1f %% in 2,5 s, das sind %d %% von normal (mindestens %d)" % (ms, " mit Überholen" if jit else "", ende, 100 * ende / schnell, 100 * anteil))
        ok(ende <= 1.15 * schnell, "%d ms: nicht weiter als normal" % ms)
        ok(abs(ende - los) < .6, "%d ms%s: nach dem Loslassen bewegt kein verspäteter Befehl den Kopf (%.2f)" % (ms, " mit Überholen" if jit else "", ende - los))
    print("3 Leitung weg")
    links(); pg.evaluate("() => { window.__L.ms = 200; window.__L.jit = 0; }"); pg.evaluate(fingerweg, True); pg.wait_for_timeout(1200)
    pg.evaluate("() => { window.__L.tot = true; }"); pg.wait_for_timeout(500); a = lage_still(pg); pg.wait_for_timeout(1500); b = lage_still(pg)
    ok(a == b, "ohne neuen Befehl steht der Kopf (%.2f → %.2f)" % (a, b))
    pg.evaluate("() => { window.__L.tot = false; window.__L.ms = 0; }"); pg.evaluate(fingerweg, False); pg.wait_for_function("() => window.__L.weg === 0", timeout=20000)
    print("4 Nummern")
    v = links(); post("/api/stick", {"x": 1, "y": 0, "speed": 20, "p": "test", "n": 5, "g": 1}); time.sleep(.8)
    x = post("/api/stick", {"x": 1, "y": 0, "speed": 20, "p": "test", "n": 6, "g": 2})["pan"]
    ok(x - v < 5, "neuer Griff nach einer Pause: kein Sprung (%.1f)" % (x - v))
    r = post("/api/stick", {"x": 1, "y": 0, "speed": 20, "p": "test", "n": 4, "g": 1}); ok(r.get("late") and r["pan"] == x, "überholter Befehl zählt nicht")
    r = post("/api/stick", {"x": 1, "y": 0, "speed": 20}); ok(r["ok"] and r["pan"] > x, "Sender ohne Nummer wie bisher"); lage()
    ok(post("/api/stick", {"x": 0, "y": 0, "p": {"a": 1}, "n": "x", "g": []})["ok"], "Unsinn in den Nummern stört nicht")
    print("5 graue Tasten")
    QS = """() => [...document.querySelectorAll('#qsw > button')].filter(b => b.id !== 'lv-more' && getComputedStyle(b).display !== 'none').map(b => b.id.slice(3) + (b.classList.contains('qsdis') ? ':grau' : ''))"""
    pg.evaluate("() => { const q = document.getElementById('qsw'), m = document.getElementById('lv-more'); if (!q.classList.contains('lvopen')) m.click(); const r = Date.now.bind(Date); window.__off = 0; Date.now = () => r() + window.__off; }")
    pg.evaluate("() => { const o = window.qsPaint; window.__ohne = j => { j.state.audio = {mic: false, status: 'off'}; j.state.light_cfg = {}; j.state.sim = {}; }; window.qsPaint = j => { window.__ohne(j); return o(j); }; }")
    pg.evaluate("() => { const f = window.fetch; window.fetch = async (u, o) => { const r = await f(u, o); if (typeof u === 'string' && u.indexOf('/api/state') === 0) { const j = await r.json(); window.__ohne(j); return new Response(JSON.stringify(j), {headers: {'Content-Type': 'application/json'}}); } return r; }; }")
    pg.wait_for_function("() => document.getElementById('qs-white').classList.contains('qsdis')", timeout=15000); a = pg.evaluate(QS)
    for _ in range(3):
        pg.evaluate("() => { window.__off += 11000; }"); pg.wait_for_timeout(1700)
    b = pg.evaluate(QS); ok(a == b, "30 s später steht jede Taste am gleichen Platz (%s)" % b)
    ok(all(x + ":grau" in b for x in ("white", "ir", "listen", "demo")), "Lampe, IR-Licht, Mithören und Demo grau")
    for i, grund in (("white", "nicht"), ("demo", "Simulator"), ("listen", "Mikrofon")):
        pg.evaluate("(i) => document.getElementById('qs-' + i).click()", i); pg.wait_for_timeout(250)
        t = pg.evaluate("() => document.getElementById('toast').textContent"); ok(grund in t, "Antippen nennt den Grund («%s»)" % t)
    pg.evaluate("() => window.lvQsMove('white', -1)"); pg.wait_for_timeout(500); c = pg.evaluate(QS)
    ok(c.index("white:grau") == b.index("white:grau") - 1, "graue Taste eins nach vorne geschoben")
    pg.reload(wait_until="domcontentloaded"); pg.wait_for_function("() => typeof QSJ !== 'undefined' && QSJ && document.querySelector('#qsw > button')", timeout=40000); pg.wait_for_timeout(800)
    i = pg.evaluate("() => [...document.querySelectorAll('#qsw > button')].map(b => b.id.slice(3))")
    ok(i.index("white") < i.index([x.split(":")[0] for x in b][b.index("white:grau") - 1]), "die Reihenfolge bleibt nach dem Neuladen")


if __name__ == "__main__":
    sys.exit(main())
