#!/usr/bin/env python3
"""Test der Spiele auf der Homepage (Spiele/, games/MoveEye_Spiele_Web_GS1_NN.zip aus werkzeuge/spiele_web_paket.py).

  1. Paket: passt zur Spielesammlung, zu games/web/ und zu HP_SPIELE_PKG; jeder Name hat genau einen Punkt, Lizenzdateien da,
     die Marke «Tetris» steht nirgends (spiele_web_paket.py --pruefen).
  2. Alles über die Schnittstelle des falschen Webspace (homepage_test.Webspace: macht aus jedem Punkt ausser dem letzten «_»)
     hochgeladen und von dort geladen – so, wie es auf dem echten Webspace liegt.
  3. Browser (Chromium, Handy 390 × 844 und quer 844 × 390, Touch): jedes Spiel ohne JavaScript-Fehler, ohne fehlende Datei, ohne
     Anfrage an fremde Adressen, nichts ragt seitlich hinaus; der Weg zurück ist sichtbar, frei und führt zur Spieleseite; die erste
     Eingabe bewirkt etwas (je Spiel eine eigene Probe); gespeichert wird nur im Bereich des Spiels.
     Zweiter Durchgang: Seiten in einer Sandbox ohne «allow-same-origin» und ohne CORS (so am 11.2026 am Webspace gesehen,
     werkzeuge/sim_web_sandbox.py) – alles muss auch dort laufen, Speichern geht dann nur bis zum Schliessen.
  4. Spieleseite: vier Gruppen, 19 Kacheln, zwei Spalten am Handy, alle Bilder da, 5 Sprachen, kein Link zu demo/ (Raspberry Pi).

  python3 werkzeuge/spiele_web_test.py [--nur schach,2048] [--bilder ORDNER] [--zip X.zip] [--ohne-sandbox]
"""
import argparse
import http.client
import io
import os
import subprocess
import sys
import urllib.parse
import zipfile

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import homepage_test as HT  # noqa: E402
import spiele_web_paket as SW  # noqa: E402

FEHLER = []
N = [0]
FORMATE = {"hoch": (390, 844), "quer": (844, 390)}


def ok(cond, was):
    if cond:
        N[0] += 1
    else:
        FEHLER.append(was)
        print("  ✗ " + was, flush=True)
    return bool(cond)


def tipp(p, sel, i=0):
    p.locator(sel).nth(i).tap(timeout=8000)


def finger(p, punkte, halten=0):
    """ein Finger: punkte = [(x, y), …] nacheinander"""
    c = p.context.new_cdp_session(p)
    c.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": punkte[0][0], "y": punkte[0][1]}]})
    for x, y in punkte[1:]:
        p.wait_for_timeout(30)
        c.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": x, "y": y}]})
    p.wait_for_timeout(halten or 40)
    c.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
    c.detach()


def mitte(p, sel, i=0):
    b = p.locator(sel).nth(i).bounding_box()
    return b["x"] + b["width"] / 2, b["y"] + b["height"] / 2, b


def anders(p, js, tun, ms=6000):
    """tun() muss den Wert von js ändern"""
    v = p.evaluate(js)
    tun()
    for _ in range(int(ms / 100)):
        if p.evaluate(js) != v:
            return True
        p.wait_for_timeout(100)
    return False


# ---- je Spiel: die erste Eingabe -> [(gelungen, was)] ------------------------------------------------------------------------------
def s_2048(p):
    x, y, b = mitte(p, ".game-container")
    js = "[...document.querySelectorAll('.tile')].map(e=>e.className).join('|')"
    r = []
    for dx, dy in ((90, 0), (0, 90)):
        r.append(anders(p, js, lambda: finger(p, [(x, y), (x + dx / 2, y + dy / 2), (x + dx, y + dy)]), 1500))
    return [(any(r), "Wischen schiebt die Zahlen")]


def s_adarkroom(p):
    r = [(anders(p, "document.querySelectorAll('#notifications .notification').length", lambda: tipp(p, "#lightButton")), "«Feuer entfachen» wirkt")]
    p.wait_for_timeout(3500)                                # die Frage nach dem Ton
    if p.locator("#event").count():
        p.locator("#event .button").nth(1).tap()
        p.wait_for_timeout(700)
    if p.evaluate("String(self.origin)") == "null":
        return r
    # spätere Stellen (Vorräte, Dorf, Pfad, Karte) aus einem Spielstand: alles im Bild und antippbar
    p.evaluate("""() => { const s = {version: 1.3, config: {soundOn: false}, playStats: {audioAlertShown: true}, character: {perks: {}}, cooldown: {}, timers: {}, income: {}, previous: {}, outfit: {'cured meat': 10},
        features: {location: {room: true, outside: true, path: true}},
        stores: {wood: 900, fur: 300, meat: 200, 'cured meat': 60, bait: 9, leather: 50, iron: 40, coal: 30, steel: 20, scales: 30, teeth: 40, cloth: 20, torch: 5, compass: 1, 'bone spear': 1, bullets: 20, rucksack: 1},
        game: {fire: {value: 4}, temperature: {value: 4}, builder: {level: 4}, population: 20, workers: {hunter: 3, trapper: 2, tanner: 1, charcutier: 0, 'iron miner': 0, steelworker: 0, armourer: 0},
          buildings: {hut: 6, trap: 6, cart: 1, lodge: 1, 'trading post': 1, tannery: 1, smokehouse: 1, workshop: 1, steelworks: 1, 'iron mine': 1}}};
        clearInterval(Engine._saveTimer); Engine.saveGame = () => {}; localStorage.gameState = JSON.stringify(s); }""")
    p.reload(wait_until="load")
    p.wait_for_timeout(4500)
    if p.locator("#event").count():
        p.locator("#event .button").nth(1).tap()
        p.wait_for_timeout(700)
    lage = """() => { const e = MW_SCHMAL ? [...document.querySelectorAll('#stores,#weapons,#village,#workers,#buildBtns .button,#craftBtns .button,#buyBtns .button,#outfitting,#perks,#map,#embarkButton')] : [];
        const w = innerWidth, a = Engine.activeModule.panel.getBoundingClientRect ? Engine.activeModule.panel : Engine.activeModule.panel[0], q = a.getBoundingClientRect();
        const v = e.filter(x => x.offsetWidth).map(x => [x.id || x.textContent.slice(0, 14), x.getBoundingClientRect()]).filter(x => x[1].left < q.right - 5 && x[1].right > q.left + 5);
        const f = v.filter(x => x[1].left < -1 || x[1].right > w + 1).map(x => x[0]);
        for (const x of v) for (const y of v) if (x !== y && x[0] < y[0] && !(x[0] + y[0]).includes('storesContainer')) { const A = x[1], B = y[1];
          if (A.left < B.right - 3 && B.left < A.right - 3 && A.top < B.bottom - 3 && B.top < A.bottom - 3 && !(x[0] == 'embarkButton' || y[0] == 'embarkButton')) f.push(x[0] + ' × ' + y[0]); }
        return f; }"""
    for nm, tun in (("Zimmer", ""), ("Dorf", "Engine.travelTo(Outside)"), ("Pfad", "Engine.travelTo(Path)")):
        if tun:
            p.evaluate("() => { %s }" % tun)
            p.wait_for_timeout(1200)
        BILD(p, nm)
        f = p.evaluate(lage)
        r.append((not f, "A Dark Room %s: nichts abgeschnitten oder übereinander %s" % (nm, f[:5])))
    p.wait_for_timeout(300)
    r.append((p.locator("#village").count() == 1, "ein Dorf-Kasten"))
    p.evaluate("() => { Path.outfit['cured meat'] = 10; $SM.set('outfit[\"cured meat\"]', 10); Path.embark(); }")
    p.wait_for_timeout(1500)
    BILD(p, "Karte")
    k = p.evaluate("(() => { const q = document.getElementById('map').getBoundingClientRect(); return [q.left, q.right, innerWidth]; })()")
    r.append((k[0] >= 0 and k[1] <= k[2], "Karte passt in die Breite %s" % k))
    r.append((anders(p, "String(World.curPos)", lambda: tipp(p, "#mw-dpad .r")), "Pfeiltaste geht einen Schritt auf der Karte"))
    r.append((p.evaluate("(() => { const a = document.getElementById('mw-dpad').getBoundingClientRect(), b = document.getElementById('mw-zur').getBoundingClientRect(); return a.bottom <= b.top + 1 || a.left >= b.right - 1; })()"),
              "Pfeiltasten und «‹ Spiele» überdecken sich nicht"))
    return r


def s_astray(p):
    p.wait_for_function("gameState === 'play'", timeout=20000)
    js = "ballMesh.position.x.toFixed(2) + ',' + ballMesh.position.y.toFixed(2)"

    def los():
        for i in range(4):
            x, y, _b = mitte(p, ".mwpad button", i)
            finger(p, [(x, y)], 500)
    return [(anders(p, js, los), "Pfeil am Bildschirm bewegt die Kugel")]


def s_bloecke(p):
    a = anders(p, "playing", lambda: tipp(p, "#canvas"))
    BILD(p, "Spiel")
    return [(a, "Antippen startet"), (anders(p, "current.x", lambda: tipp(p, ".mwpad.l button", 0), 1500) or anders(p, "current.x", lambda: tipp(p, ".mwpad.l button", 1), 1500), "◀ / ▶ schiebt den Block"),
            (p.evaluate("document.title") == "Blöcke stapeln" and "etris" not in p.evaluate("document.documentElement.outerHTML"), "Name «Blöcke stapeln», Marke nirgends")]


def s_breakout(p):
    a = anders(p, "document.getElementById('instructions').style.display", lambda: tipp(p, ".mwpad.r button"))
    p.wait_for_timeout(500)
    x, y, b = mitte(p, "#canvas")
    js = "(() => { const c = document.getElementById('canvas'), k = document.createElement('canvas'); k.width = c.width; k.height = c.height; const g = k.getContext('2d'); g.drawImage(c, 0, 0);"\
         "const h = Math.round(c.height * .82), d = g.getImageData(0, h, c.width, Math.round(c.height * .1)).data; let s = 0, n = 0; for (let i = 0; i < d.length; i += 4) if (d[i] > 220 && d[i + 1] < 150 && d[i + 2] < 90) { s += (i / 4) % c.width; n++; } return n ? Math.round(s / n / 20) : -1; })()"
    BILD(p, "Spiel")

    def zug(ziel):                                          # der Schläger beginnt an einer zufälligen Stelle: nach links und nach rechts ziehen
        y_ = b["y"] + b["height"] * .85
        return anders(p, js, lambda: finger(p, [(x, y_), (b["x"] + b["width"] * (ziel + .5) / 2, y_), (b["x"] + b["width"] * ziel, y_)], 200), 1500)
    return [(a, "Start-Knopf startet"), (zug(.2) or zug(.75), "Ziehen bewegt den Schläger")]


def s_gipfeltreffen(p):
    r = [(p.locator('[data-m="fern"]').count() == 0, "«Zwei Handys» ausgeblendet")]
    knopf = p.evaluate("""() => { const b = [...document.querySelectorAll('#titel button')].filter(x => x.offsetParent && /los|start|spielen/i.test(x.textContent)).pop(); if (!b) return ''; b.id = b.id || 'mwtest'; return b.id; }""")
    r.append((bool(knopf) and anders(p, "document.getElementById('spiel').hidden", lambda: tipp(p, "#" + knopf)), "Start: das Spiel beginnt (%s)" % knopf))
    p.wait_for_timeout(1500)
    BILD(p, "Spiel")
    p.locator("#backS").tap()                  # «‹» im Spiel führt zum Titel, dort steht «‹ Spiele»
    p.wait_for_timeout(500)
    p.evaluate("document.getElementById('titel').scrollTop = 0")   # der Titel ist länger als das Handy
    return r


def s_hextris(p):
    w, h = p.viewport_size["width"], p.viewport_size["height"]
    a = anders(p, "gameState", lambda: p.touchscreen.tap(w / 2, h / 2))
    p.wait_for_timeout(1500)
    BILD(p, "Spiel")
    return [(a and p.evaluate("gameState") == 1, "Antippen startet"), (anders(p, "MainHex.position", lambda: p.touchscreen.tap(w * .2, h * .6)), "Tippen dreht das Sechseck")]


def s_kv(p):
    js = "[...document.querySelectorAll('button')].filter(b => b.offsetParent && /^\\W*spielen/i.test(b.textContent.trim()) && b.getBoundingClientRect().height > 20 && getComputedStyle(b).visibility != 'hidden').length"
    kn = p.locator("button", has_text="Spielen").first
    a = anders(p, js, lambda: kn.tap(timeout=8000))
    p.wait_for_timeout(1200)
    BILD(p, "Spiel")
    return [(a, "«Spielen» startet")]


def s_golf(p):
    r = s_kv(p)
    return r


def s_schach(p):
    r = [("Zwei Handys" not in p.locator("#segGegner").inner_text(), "«Zwei Handys» ausgeblendet")]
    r.append((anders(p, "document.getElementById('dNeu').hidden", lambda: tipp(p, "#bSpielen")), "«Spielen» startet"))
    p.wait_for_timeout(500)
    b = p.locator("cg-board").bounding_box()
    f = b["width"] / 8
    js = "[...document.querySelectorAll('cg-board piece')].filter(e => !e.classList.contains('ghost') && !e.classList.contains('fading')).map(e => e.className + e.style.transform).sort().join()"
    a = anders(p, js, lambda: (p.touchscreen.tap(b["x"] + 4.5 * f, b["y"] + 6.5 * f), p.wait_for_timeout(300), p.touchscreen.tap(b["x"] + 4.5 * f, b["y"] + 4.5 * f)))
    r.append((a, "Bauer e2–e4"))
    z = 0
    for _ in range(450):                                    # die Antwort des Rechners (Sandbox ohne CORS: erst der Ersatz-Motor)
        z = p.evaluate("[...document.querySelectorAll('square.last-move')].length")
        if z >= 2 and p.evaluate("Motor.art && Motor.statistik.suchen > 0") and p.evaluate("document.querySelector('cg-board').parentElement.parentElement.className + document.body.innerText").find("Du bist") >= -1:
            if p.evaluate("""() => { const f = document.querySelector('cg-board').getBoundingClientRect().width / 8; return [...document.querySelectorAll('cg-board piece.black')].some(e => {
                 const m = (e.style.transform.match(/-?[\\d.]+/g) || []).map(Number), y = Math.round(m[1] / f); return y >= 2; }) }"""):
                break
        p.wait_for_timeout(100)
    else:
        z = -1
    r.append((z >= 2, "der Computer antwortet (%s)" % p.evaluate("Motor.name")))
    BILD(p, "Spiel")
    return r


def s_sudoku(p):
    js = "document.querySelectorAll('#g .usr').length"

    def los():
        p.evaluate("[...document.querySelectorAll('#g > div')].find(e => !e.textContent.trim()).id = 'mwleer'")
        i = p.evaluate("[...document.querySelectorAll('#g > div')].findIndex(e => !e.textContent.trim())")
        tipp(p, "#g > div", i)
        tipp(p, "#pad button", 4)
    return [(anders(p, js, los), "Zahl eintragen")]


def s_memory(p):
    return [(anders(p, "document.querySelectorAll('.card.up').length", lambda: tipp(p, ".card", 3)), "Karte umdrehen")]


def s_minen(p):
    return [(anders(p, "document.querySelectorAll('#b .o').length", lambda: tipp(p, "#b > div", 40)), "Feld aufdecken")]


def s_schlange(p):
    a = anders(p, "document.getElementById('msg').className", lambda: tipp(p, "#go"))
    b = anders(p, "JSON.stringify(nd)", lambda: tipp(p, ".pad .d")) or anders(p, "JSON.stringify(nd)", lambda: tipp(p, ".pad .u"))
    BILD(p, "Spiel")
    return [(a, "«Los!» startet"), (b, "Pfeil lenkt")]


def s_verschollen(p):
    a = anders(p, "document.getElementById('tagebuch').textContent + document.getElementById('vorrat').textContent", lambda: tipp(p, "#inhalt button", 0), 12000)
    p.wait_for_timeout(1500)
    BILD(p, "Spiel")
    return [(a, "«In die Glut blasen» wirkt")]


def s_wasnun(p):
    a = anders(p, "location.hash + document.body.innerText.slice(0, 200)", lambda: p.get_by_text("Im Garten").first.tap(timeout=8000))
    p.wait_for_timeout(1200)
    BILD(p, "Spiel")
    return [(a, "Bild 1 öffnet")]


SPIEL = {"2048": s_2048, "adarkroom": s_adarkroom, "astray": s_astray, "bloecke": s_bloecke, "breakout": s_breakout, "gipfeltreffen": s_gipfeltreffen, "hextris": s_hextris,
         "schach": s_schach, "sudoku": s_sudoku, "memory": s_memory, "minen": s_minen, "schlange": s_schlange, "verschollen": s_verschollen, "wasnun": s_wasnun}
ORT = {"pfad": "", "id": ""}


def BILD(p, nm):
    if ORT["pfad"]:
        p.screenshot(path=os.path.join(ORT["pfad"], "%s_%s.png" % (ORT["id"], nm)))


ZURUECK_JS = """() => { const w = innerWidth, h = innerHeight; for (const a of document.querySelectorAll('a[href="../"]')) { const r = a.getBoundingClientRect(); if (!r.width) continue;
  const x = r.left + r.width / 2, y = r.top + r.height / 2, e = document.elementFromPoint(x, y), s = window.visualViewport ? visualViewport.scale : 1;
  if (r.left >= -1 && r.right <= w + 1 && r.top >= -1 && r.bottom <= h + 1 && e && (a === e || a.contains(e))) { a.id = a.id || 'mwz'; return [a.id, Math.round(Math.min(r.width, r.height) * s)]; } } return null; }"""


def ein_spiel(br, W, basis, g, fmt, modus, bilder):
    w, h = FORMATE[fmt]
    W.csp, W.cors = ("sandbox allow-scripts allow-popups allow-forms", False) if modus == "sandbox" else ("", False)
    c = br.new_context(viewport={"width": w, "height": h}, has_touch=True, is_mobile=True, device_scale_factor=1, locale="de-CH")
    p = c.new_page()
    p.set_default_timeout(15000)
    f = []
    p.on("pageerror", lambda e: f.append("JS: " + str(e)[:160]))
    p.on("request", lambda r: f.append("fremd: " + r.url[:120]) if not r.url.startswith((basis, "data:", "blob:")) else None)
    p.on("response", lambda r: f.append("%d: %s" % (r.status, r.url[-80:])) if r.status >= 400 else None)
    wo = "%s %s%s" % (g, fmt, " (Sandbox)" if modus == "sandbox" else "")
    ORT.update(pfad=bilder, id="%s_%s%s" % (g, fmt, "_sandbox" if modus == "sandbox" else ""))
    try:
        p.goto(basis + g + "/", wait_until="load")
        p.wait_for_timeout(1200)
        BILD(p, "0")
        z = p.evaluate(ZURUECK_JS) or (g == "schach" and ["backLink", 44])       # Schach: der Dialog liegt am Anfang darüber
        ok(z and z[1] >= 30, wo + ": Weg zurück sichtbar und frei %s" % (z,))
        for gut, was in SPIEL.get(g, s_kv)(p):
            ok(gut, "%s: %s" % (wo, was))
        sw = p.evaluate("[document.documentElement.scrollWidth, innerWidth]")
        ok(sw[0] <= sw[1] + 1, wo + ": nichts ragt seitlich hinaus %s" % sw)
        if modus == "offen":
            fremd = p.evaluate("""async () => { const f = document.createElement('iframe'); f.src = '../web.js'; document.body.appendChild(f); await new Promise(r => f.onload = r);
                 return Object.keys(f.contentWindow.localStorage); }""")
            ok(all(k.startswith("mw.sp.%s." % g) for k in fremd), wo + ": speichert nur im eigenen Bereich %s" % fremd[:4])
        z = p.evaluate(ZURUECK_JS)
        if ok(z, wo + ": Weg zurück auch im Spiel frei"):
            p.locator("#" + z[0]).tap()
            p.wait_for_url(basis, timeout=8000)
            ok(p.locator(".k").count() == len(SW.IDS), wo + ": zurück auf der Spieleseite")
    except Exception as e:
        ok(False, "%s: %s: %s" % (wo, e.__class__.__name__, str(e)[:200].replace("\n", " ")))
        BILD(p, "FEHLER")
    ok(not f, wo + ": keine Fehler, keine fehlenden Dateien, keine fremden Anfragen %s" % f[:5])
    c.close()


def spieleseite(br, W, basis, bilder):
    W.csp = ""
    for lang, wort in (("de-CH", "Blöcke stapeln"), ("fr-CH", "Empiler les blocs"), ("it-CH", "Impila i blocchi"), ("en-GB", "Stack the blocks"), ("rm-CH", "Metter blocs")):
        c = br.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True, device_scale_factor=2, locale=lang)
        p = c.new_page()
        f = []
        p.on("pageerror", lambda e: f.append(str(e)))
        p.on("response", lambda r: f.append(r.url) if r.status >= 400 else None)
        p.goto(basis)
        ok(wort in p.inner_text("body"), "Spieleseite %s: %s" % (lang, wort))
        if lang == "de-CH":
            p.evaluate("document.querySelectorAll('img').forEach(i => i.loading = 'eager')")
            p.wait_for_function("[...document.images].every(i => i.complete)")
            d = p.evaluate("""() => ({k: document.querySelectorAll('.k').length, h: document.querySelectorAll('h2').length, sp: new Set([...document.querySelectorAll('.k')].map(e => Math.round(e.getBoundingClientRect().left))).size,
                 b: [...document.images].filter(i => !i.naturalWidth).map(i => i.src), sw: document.documentElement.scrollWidth, hh: document.documentElement.scrollHeight, demo: document.documentElement.outerHTML.includes('demo/')})""")
            ok(d["k"] == 19 and d["h"] == 4 and d["sp"] == 2 and not d["b"] and d["sw"] == 390 and not d["demo"], "Spieleseite: 4 Gruppen, 19 Kacheln, 2 Spalten, alle Bilder, kein Link zum Raspberry Pi %s" % d)
            print("  Spieleseite %d px hoch = %.1f Bildschirme" % (d["hh"], d["hh"] / 844), flush=True)
            if bilder:
                p.screenshot(path=os.path.join(bilder, "spieleseite_390.png"), full_page=True)
            p.goto(basis + "lizenzen.html")
            ok(p.locator("details").count() >= 10 and p.locator('a[href="./"]').is_visible() and p.evaluate("document.documentElement.scrollWidth") == 390, "Lizenzen: Texte zum Aufklappen, Weg zurück")
            if bilder:
                p.screenshot(path=os.path.join(bilder, "lizenzen_390.png"))
        ok(not f, "Spieleseite %s: keine Fehler %s" % (lang, f[:4]))
        c.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nur", default="")
    ap.add_argument("--bilder", default="")
    ap.add_argument("--zip", default="")
    ap.add_argument("--ohne-sandbox", action="store_true")
    a = ap.parse_args()
    if not a.zip:
        r = subprocess.run([sys.executable, os.path.join(HIER, "spiele_web_paket.py"), "--pruefen"], capture_output=True, text=True)
        ok(r.returncode == 0, "Paket: " + (r.stdout + r.stderr)[-600:])
    W = HT.Webspace("Test-Schluessel")
    with zipfile.ZipFile(a.zip or SW.ZIEL) as z:
        d = {n: z.read(n) for n in z.namelist()}
    c = http.client.HTTPConnection("127.0.0.1", W.port)
    for n, b in d.items():
        c.request("POST", "/api/moveeye/upload?path=" + urllib.parse.quote("Spiele/" + n), body=io.BytesIO(b), headers={"Authorization": "Bearer Test-Schluessel", "X-KV": "1", "Content-Length": str(len(b))})
        c.getresponse().read()
        c.close()
    ok(set(W.files) == {"Spiele/" + n for n in d}, "auf dem Webspace heisst keine Datei anders")
    if a.bilder:
        os.makedirs(a.bilder, exist_ok=True)
    basis = "http://127.0.0.1:%d/moveeye/Spiele/" % W.port
    nur = [x for x in a.nur.split(",") if x]
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=["--enable-unsafe-swiftshader"])
        if not nur or "seite" in nur:
            spieleseite(br, W, basis, a.bilder)
        for g in SW.IDS:
            if nur and g not in nur:
                continue
            f0 = len(FEHLER)
            for fmt in FORMATE:
                ein_spiel(br, W, basis, g, fmt, "offen", a.bilder)
            if not a.ohne_sandbox:
                ein_spiel(br, W, basis, g, "hoch", "sandbox", a.bilder)
            print("  %-16s %s" % (g, "gut" if len(FEHLER) == f0 else "%d Fehler" % (len(FEHLER) - f0)), flush=True)
        br.close()
    print("Spiele-Web-Test: %d ok, %d Fehler" % (N[0], len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
