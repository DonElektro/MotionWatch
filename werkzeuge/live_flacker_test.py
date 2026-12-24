#!/usr/bin/env python3
"""Test «Live-Bild flackert nicht» (Besitzer 20.12.2026, Teile 639zzi Kamerawahl, 639zzzl Lupe fitTools, 639zzj Live-Bild sauber).

Fehler: Auf dem iPhone sprang die Anordnung im Live-Bild dauernd hin und her (Knöpfe als Zeile oben / 2er-Spalte rechts, kleine
Kamerabilder oben / Mitte / unten halb abgeschnitten): die Knopfleiste (639zzzl fitTools) richtete sich nach den Kacheln und die
Kacheln (639zzi paint) nach der Knopfleiste - jede schob die andere jede Sekunde weg.

Startet MoveEye ohne Fenster mit der Demo, Wärmebild (senxor), einer USB-Kamera und 8 Netzwerk-Kameras (viele Knöpfe + «⋯ Kameras +N»
wie auf dem Bildschirmfoto des Besitzers) und prüft mit Playwright (Touch) bei 390 × 844, 430 × 932 und quer 844 × 390:

  1. Vor dem Tippen 3 s und nach dem Tippen 10 s: Lage der Knopfleiste und jeder Kachel bleibt gleich (±1 px), gemessen ab der
     Unterkante des Seitenkopfs. Der Kopf darf seine Höhe nur ändern, wenn sich im selben Moment die Menge der Status-Chips ändert;
     sonst darf auch das Bild auf dem Bildschirm nicht springen (23.12.2026: quer kam im Vorlauf eine Zeile Chips weg = 36 Punkte).
     Gegenprobe in jedem Lauf: Kopf ohne neuen Chip höher = rot, Chip dazu = grün, Bild oder Kacheln verschoben = rot.
  2. Knöpfe als Spalte rechts (rechte Bildhälfte), Kacheln unten im Bild und ganz sichtbar, keine Kachel unter einem Knopf
     oder unter «LIVE» (.vtag).
  3. Tippen ins Bild = Knöpfe da, nochmals tippen = sofort weg, nochmals = wieder da.
  4. Keine JavaScript-Fehler.

  python3 werkzeuge/live_flacker_test.py [--datei X.py] [--bilder ORDNER]
"""
import argparse
import base64
import glob
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
PASSWORT = "Flacker-" + base64.b16encode(os.urandom(5)).decode().lower()

LAGE = """() => { const R = e => { if (!e || !e.getClientRects().length) return null; const b = e.getBoundingClientRect();
    return [Math.round(b.left), Math.round(b.top), Math.round(b.width), Math.round(b.height)]; };
  const row = document.getElementById('kw-row'), h = row && row.parentNode, H = document.querySelector('header'), k = H.getBoundingClientRect();
  return {kopf: {h: Math.round(k.height), unten: Math.round(k.bottom), chips: [...H.querySelectorAll('.chips .badge')].filter(b => b.getClientRects().length).map(b => b.id).sort()},
    tools: R(document.getElementById('lv-tools')), btn: [...document.querySelectorAll('#lv-tools > button')].filter(b => b.getClientRects().length).map(R),
    row: row && !row.hidden ? R(row) : null, tiles: row && !row.hidden ? [...row.children].map(R) : [], wrap: R(h),
    tag: [...((h && h.querySelectorAll('.vtag')) || [])].filter(e => e.getClientRects().length).map(R)}; }"""

FREI = """() => { const h = document.getElementById('kw-row').parentNode, b = h.getBoundingClientRect();
  for (const fy of [0.3, 0.45, 0.2, 0.55]) for (const fx of [0.4, 0.3, 0.5, 0.2]) {
    const x = b.left + b.width * fx, y = b.top + b.height * fy, e = document.elementFromPoint(x, y);
    if (e && h.contains(e) && !e.closest('#lv-tools, #kw-row, #v3-mini, #lv-joy, button, a, .vtag')) return [x, y]; }
  return [b.left + b.width * 0.4, b.top + b.height * 0.3]; }"""

ST = "() => window.mwLiveKnoepfe ? window.mwLiveKnoepfe.state() : null"


def main():
    ap = argparse.ArgumentParser(description="Live-Bild flackert nicht")
    ap.add_argument("--datei", default="")
    ap.add_argument("--port", type=int, default=5147)
    ap.add_argument("--bilder", default="", help="Ordner für Bildschirmfotos (live_flacker_*.png)")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei) if a.datei else sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                              key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1]
    if a.bilder:
        os.makedirs(a.bilder, exist_ok=True)
    with socket.socket() as sk:
        try:
            sk.bind(("127.0.0.1", a.port))
        except OSError:
            sk.bind(("127.0.0.1", 0)); a.port = sk.getsockname()[1]
    tmp = tempfile.mkdtemp(prefix="mw_liveflacker_")
    cfg = os.path.join(tmp, "mw"); os.makedirs(cfg)
    ips = [{"id": "c0ffee%02d" % i, "name": "Kam %d" % i, "url": "rtsp://192.0.2.%d:554/s" % (i + 2)} for i in range(8)]
    st = {"source": "demo", "extra_cams": [], "kopf_ov": "", "thermal_source": "senxor:0", "thermal_on": False, "ip_sources": ips,
          "sim_on": False, "sim_url": "http://127.0.0.1:9", "sim_auto": False, "sim_autostart": False, "sim_autostart_v2": False,
          "sim_autoupd": False, "update_url": "", "lang": "de", "desktop_notice": False, "setup_done": True, "https_extra": False,
          "ui_simple": False, "tours_auto": False, "ipcam_wipe_515_done": True}
    with open(os.path.join(cfg, "motionwatch_settings.json"), "w") as f:
        json.dump({"cfg": st}, f)
    logf = open(os.path.join(tmp, "log.txt"), "w")
    env = dict(os.environ, MW_TEST_V4L="4:Fake USB Cam")
    p = subprocess.Popen([sys.executable, datei, "--headless", "--demo", "--port", str(a.port), "--bind", "127.0.0.1",
                          "--config", cfg, "--web-password", PASSWORT], stdout=logf, stderr=subprocess.STDOUT, cwd=tmp, env=env)
    base = "http://127.0.0.1:%d" % a.port
    fehler = []

    def pruef(ok, text):
        print(("  ok    " if ok else "  FEHLER ") + text, flush=True)
        if not ok:
            fehler.append(text)

    try:
        op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        for _i in range(240):
            if p.poll() is not None:
                sys.exit("MoveEye hat sich beendet:\n" + open(os.path.join(tmp, "log.txt"), errors="replace").read()[-3000:])
            try:
                op.open(base + "/manifest.webmanifest", timeout=2); break
            except Exception:
                time.sleep(1)
        auth = urllib.request.HTTPPasswordMgrWithDefaultRealm()
        auth.add_password(None, base, "admin", PASSWORT)
        opa = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPBasicAuthHandler(auth))
        try:                                               # the camera scan of the first visit (530 loadSources) beforehand
            opa.open(urllib.request.Request(base + "/api/sources/scan", data=b"{}", method="POST",
                                            headers={"Content-Type": "application/json"}), timeout=60).read()
        except Exception as e:
            print("  (Kamerasuche vorweg: %s)" % str(e)[:200], flush=True)
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])
            i13 = dict(pw.devices["iPhone 13"]); i13.pop("default_browser_type", None)
            fälle = [("390", i13, None), ("430", i13, {"width": 430, "height": 932}), ("quer", i13, {"width": 844, "height": 390})]
            for name, dev, vp in fälle:
                d = dict(dev)
                if vp:
                    d["viewport"] = vp; d["screen"] = vp
                ctx = br.new_context(**d, http_credentials={"username": "admin", "password": PASSWORT})
                pg = ctx.new_page(); jsf = []
                pg.on("pageerror", lambda e: jsf.append(str(e)[:300]))
                fall(pg, base, name, a, pruef)
                pruef(not jsf, "%s: keine JavaScript-Fehler %s" % (name, jsf[:3]))
                ctx.close()
            br.close()
        if p.poll() is not None:
            fehler.append("MoveEye ist während des Tests abgestürzt")
    finally:
        p.terminate()
        try:
            p.wait(15)
        except subprocess.TimeoutExpired:
            p.kill()
        logf.close()
        log = open(os.path.join(tmp, "log.txt"), errors="replace").read()
        if "Traceback (most recent call last)" in log:
            print(log[-3000:])
        shutil.rmtree(tmp, ignore_errors=True)
    print("Live-Bild-flackert-Test " + ("OK" if not fehler else "FEHLGESCHLAGEN (%d)" % len(fehler)))
    return 1 if fehler else 0


def schnitt(a, b):
    return a and b and a[0] < b[0] + b[2] - 1 and b[0] < a[0] + a[2] - 1 and a[1] < b[1] + b[3] - 1 and b[1] < a[1] + a[3] - 1


def relativ(L):
    """die Lage gemessen ab der Unterkante des Seitenkopfs (Besitzer-Chat 23.12.2026): kommt im Kopf eine Zeile Status-Chips dazu oder
    fällt eine weg, rückt die ganze Seite um diese Zeile (quer 36 Punkte) - das ist kein Schieben von Knöpfen und Kacheln"""
    u = L["kopf"]["unten"]
    v = lambda x: x and [x[0], x[1] - u] + x[2:]
    # «LIVE / ● REC / Name» (.vtag) wird breiter / schmaler, wenn die Aufnahme läuft - das ist kein Sprung der Anordnung
    return {"tools": v(L["tools"]), "btn": [v(x) for x in L["btn"]], "row": v(L["row"]), "tiles": [v(x) for x in L["tiles"]], "wrap": v(L["wrap"]),
            "tag": [[t[0], t[1] - u, t[3]] for t in L.get("tag") or []]}


def gleich(a, b):
    sa, sb = json.dumps(relativ(a)), json.dumps(relativ(b))
    if sa == sb:
        return True
    fa, fb = re.findall(r"-?\d+", sa), re.findall(r"-?\d+", sb)
    return len(fa) == len(fb) and re.sub(r"-?\d+", "#", sa) == re.sub(r"-?\d+", "#", sb) and all(abs(int(x) - int(y)) <= 1 for x, y in zip(fa, fb))


def grundlos(reihe):
    """was sich von einer Messung zur nächsten ohne Grund bewegt (leer = gut): die Kopfhöhe darf sich nur ändern, wenn sich im selben
    Moment die Menge der Status-Chips ändert; das Bild darf auf dem Bildschirm nur springen, wenn sich die Kopfhöhe ändert"""
    out = []
    for a, b in zip(reihe, reihe[1:]):
        ka, kb = a["kopf"], b["kopf"]
        if abs(ka["h"] - kb["h"]) > 1:
            if ka["chips"] == kb["chips"]:
                out.append("Kopf %d -> %d Punkte hoch, Status-Chips gleich %s" % (ka["h"], kb["h"], kb["chips"]))
        elif a["wrap"] and b["wrap"] and abs(a["wrap"][1] - b["wrap"][1]) > 1:
            out.append("Bild springt von %d auf %d, Kopfhöhe gleich" % (a["wrap"][1], b["wrap"][1]))
    return out


def beobachten(pg, sek, schritt=250):
    """-> erste Lage, Lagen mit verschobenen Knöpfen / Kacheln, Bewegungen ohne Grund"""
    reihe = [pg.evaluate(LAGE)]
    t_ = time.time() + sek
    while time.time() < t_:
        pg.wait_for_timeout(schritt)
        reihe.append(pg.evaluate(LAGE))
    return reihe[0], [L for L in reihe[1:] if not gleich(L, reihe[0])], grundlos(reihe)


def gegenprobe(pg, name, pruef):
    """misst der Test noch, was er soll? Je zwei Messungen in einem Zug (nichts anderes kann dazwischenkommen)"""
    def probe(tun, zurueck):
        a, b = pg.evaluate("() => { const L = %s, a = L(); %s; const b = L(); %s; return [a, b]; }" % (LAGE, tun, zurueck))
        return gleich(b, a), grundlos([a, b]), b["kopf"]["h"] - a["kopf"]["h"]
    H = "document.querySelector('header')"
    g, o, d = probe(H + ".style.setProperty('transition', 'none', 'important'); " + H + ".style.setProperty('padding-bottom', (parseFloat(getComputedStyle(" + H + ").paddingBottom) + 36) + 'px', 'important')",
                    H + ".style.removeProperty('padding-bottom'); " + H + ".offsetHeight; " + H + ".style.removeProperty('transition')")
    pruef(d == 36 and len(o) == 1 and "Status-Chips gleich" in o[0], "%s: Gegenprobe: Kopf ohne neuen Chip 36 höher = rot (%+d, %s)" % (name, d, o))
    g, o, d = probe("const c = document.createElement('span'); c.className = 'badge'; c.id = 'b-gegenprobe'; c.style.flex = '0 0 100%'; c.textContent = 'Probe'; "
                    "document.querySelector('header .chips .badge').parentNode.appendChild(c)", "c.remove()")
    # (hochkant stehen die Chips in einer Zeile, die nicht umbricht: dort wird der Kopf nie höher)
    pruef(g and not o and (d > 10 if name == "quer" else d == 0), "%s: Gegenprobe: ein Chip dazu%s = grün (%+d, gleich %s, %s)" % (name, ", Kopf eine Zeile höher" if d else "", d, g, o))
    g, o, d = probe("const w = document.getElementById('kw-row').parentNode; w.style.position = 'relative'; w.style.top = '36px'", "w.style.top = ''; w.style.position = ''")
    pruef(not g and len(o) == 1 and "Kopfhöhe gleich" in o[0], "%s: Gegenprobe: Bild springt ohne den Kopf = rot (%s)" % (name, o))
    g, o, d = probe("const k = document.getElementById('kw-row'), t0 = k.style.top; k.style.top = (parseFloat(t0) - 20) + 'px'", "k.style.top = t0")
    pruef(not g, "%s: Gegenprobe: Kacheln 20 verschoben = rot" % name)


def fall(pg, base, name, a, pruef):
    pg.goto(base + "/", wait_until="domcontentloaded")
    pg.evaluate("() => { try { ['mw-kamwahl', 'mw-view3', 'mw-lv-knoepfe'].forEach(k => localStorage.removeItem(k)); } catch (e) {} }")
    pg.evaluate("() => fetch('/api/news', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({seen: true})})")
    pg.reload(wait_until="domcontentloaded")
    t_ = time.time() + 40
    while time.time() < t_:
        if pg.evaluate("() => { const v = document.getElementById('video'); return !!(v && v.naturalWidth > 0 && window.mwKamWahl && mwKamWahl.state().on && mwKamWahl.state().tiles.length >= 3 && window.mwLiveKnoepfe); }"):
            break
        pg.wait_for_timeout(300)
    for _ in range(2):
        pg.evaluate("""() => [...document.querySelectorAll('button')].filter(b => b.offsetParent && ['OK', 'Überspringen', 'Verstanden', 'Später', 'Schliessen'].includes(b.textContent.trim().replace(/ ?›$/, ''))).forEach(b => b.click())""")
        pg.evaluate("() => { const g = document.getElementById('gd-card'); if (g) g.style.display = 'none'; ['g2-ov', 'g2-spot', 'g2-bub'].forEach(i => { const e = document.getElementById(i); if (e) e.remove(); }); document.querySelectorAll('.nws').forEach(e => e.remove()); }")
        pg.wait_for_timeout(500)
    pg.evaluate("() => { const v = document.getElementById('video'); v.scrollIntoView({block: 'center'}); }")
    pg.wait_for_timeout(2500)                             # the parts settle once (fonts, first tiles)
    L0, w0, o0 = beobachten(pg, 3)
    pruef(not w0, "%s: vor dem Tippen 3 s ruhig (%d Wechsel%s)" % (name, len(w0), "" if not w0 else ", erst %s, dann %s" % (L0, w0[0])))
    pruef(not o0, "%s: vor dem Tippen bewegt sich nichts ohne Grund %s" % (name, o0[:3]))
    x, y = pg.evaluate(FREI)
    pg.touchscreen.tap(x, y); pg.wait_for_timeout(400)
    s = pg.evaluate(ST) or {}
    pruef(s.get("shown"), "%s: Tippen ins Bild zeigt die Knöpfe (%s)" % (name, s))
    if a.bilder:
        pg.screenshot(path=os.path.join(a.bilder, "live_flacker_%s.png" % name))
    L, w, o = beobachten(pg, 10)
    pruef(not w, "%s: nach dem Tippen 10 s ruhig (%d Wechsel%s)" % (name, len(w), "" if not w else ", erst %s, dann %s" % (L, w[0])))
    pruef(not o, "%s: nach dem Tippen bewegt sich nichts ohne Grund: Kopfhöhe nur mit den Status-Chips %s" % (name, o[:3]))
    W, T, R = L["wrap"], L["tools"], L["row"]
    pruef(bool(W and T and R and L["tiles"]), "%s: Bild, Knöpfe und Kacheln da (%s)" % (name, L))
    if not (W and T and R and L["tiles"]):
        return
    pruef(T[0] >= W[0] + W[2] / 2 and T[3] > T[2], "%s: Knöpfe als Spalte rechts (Leiste %s, Bild %s)" % (name, T, W))
    unten = all(t[1] + t[3] / 2 > W[1] + W[3] / 2 for t in L["tiles"])
    ganz = all(t[1] >= W[1] and t[1] + t[3] <= W[1] + W[3] and t[0] >= W[0] and t[0] + t[2] <= W[0] + W[2] for t in L["tiles"])
    pruef(unten and ganz, "%s: Kacheln unten im Bild und ganz sichtbar (Kacheln %s, Bild %s)" % (name, L["tiles"], W))
    deck = [(t, b) for t in L["tiles"] for b in L["btn"] + L["tag"] if schnitt(t, b)]
    pruef(not deck, "%s: keine Kachel unter einem Knopf oder «LIVE» (%s)" % (name, deck[:3]))
    # (after 10 s hidden again) tap = there, tap again = gone at once, once more = there
    res = []
    for _ in range(3):
        pg.touchscreen.tap(x, y); pg.wait_for_timeout(450)
        res.append(bool((pg.evaluate(ST) or {}).get("shown")))
    pruef(res == [True, False, True], "%s: Tippen schaltet um: da / weg / da (%s)" % (name, res))
    gegenprobe(pg, name, pruef)


if __name__ == "__main__":
    sys.exit(main())
