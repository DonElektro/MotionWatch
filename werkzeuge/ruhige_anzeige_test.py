#!/usr/bin/env python3
"""Test «Ruhige Anzeige» (MoveEye 5.12.0, Besitzer 20.12.2026): mit dem Simulator schwankten die Chips oben und die
Schnellschalter (🎧 Mithören kam und ging, alle Knöpfe rutschten).

Prüft auf der Live-Seite (iPad 1180 × 820 und Handy 390 × 844), mit einer gestellten Uhr und gestellten Antworten von /api/state:
  - ein Schnellschalter, der gerade nicht geht (Mikrofon liefert keinen Ton), bleibt grau AN SEINEM PLATZ; Antippen = Hinweis
  - das Mikrofon flackert 2 s weg -> 🎧 bleibt (grau), kein Knopf rutscht; 12 s weg -> 🎧 bleibt grau
    (seit 02.01.2027, Besitzer, Nr. moveeye-19: «Graue Tasten bleiben stehen»; vorher verschwand er)
  - Chip «🎤 –» ist 2 s weg -> bleibt sichtbar; 12 s weg -> verschwindet; Erscheinen sofort
  - ein kürzerer Text behält 10 s seine Breite (3 → 1 Hinweis), danach die eigene
  - die neuen Texte in fr / it / rm (/i18n/<sprache>.js)

  python3 werkzeuge/ruhige_anzeige_test.py [--datei X.py]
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
PASSWORT = "Ruhig-" + base64.b16encode(os.urandom(5)).decode().lower()

# stellt Uhr und /api/state: window.__rz.off (ms dazu), window.__rz.mod(j) ändert jede Antwort
VORBEREITEN = """() => {
  if (window.__rz) return true;
  const real = Date.now.bind(Date), rz = window.__rz = {off: 0, mod: null};
  Date.now = () => real() + rz.off;
  const f0 = window.fetch.bind(window);
  window.fetch = async (u, o) => { const r = await f0(u, o);
    if (typeof u === 'string' && u.indexOf('/api/state') === 0 && rz.mod) { const j = await r.json(); rz.mod(j);
      return new Response(JSON.stringify(j), {headers: {'Content-Type': 'application/json'}}); }
    return r; };
  return true;
}"""
MIC = """(mic) => { window.__rz.mod = j => { j.state = j.state || {};
  j.state.audio = Object.assign({}, j.state.audio || {}, mic === null ? {mic: false, status: 'off', level: null}
    : {mic: true, status: mic ? 'simulated' : 'off', level: mic ? -40 : null}); }; return true; }"""
QS = """() => [...document.querySelectorAll('#qsw > button')].filter(b => b.id !== 'lv-more' && getComputedStyle(b).display !== 'none')
  .map(b => b.id + (b.classList.contains('qsdis') ? ':grau' : ''))"""
CHIP = """() => { const b = document.getElementById('b-audio'); return {hidden: b.hidden, shown: getComputedStyle(b).display !== 'none', text: b.textContent}; }"""


def main():
    ap = argparse.ArgumentParser(description="Ruhige Anzeige: Schnellschalter und Chips schwanken nicht")
    ap.add_argument("--datei", default="")
    ap.add_argument("--port", type=int, default=5143)
    a = ap.parse_args()
    datei = os.path.abspath(a.datei) if a.datei else sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                              key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1]
    with socket.socket() as sk:
        try:
            sk.bind(("127.0.0.1", a.port))
        except OSError:
            sk.bind(("127.0.0.1", 0)); a.port = sk.getsockname()[1]
    tmp = tempfile.mkdtemp(prefix="mw_ruhig_")
    cfg = os.path.join(tmp, "mw"); os.makedirs(cfg)
    st = {"source": "demo", "sim_on": False, "sim_url": "http://127.0.0.1:9", "sim_auto": False, "sim_autostart": False,
          "sim_autostart_v2": False, "sim_autoupd": False, "update_url": "", "lang": "de", "desktop_notice": False,
          "setup_done": True, "https_extra": False}
    with open(os.path.join(cfg, "motionwatch_settings.json"), "w") as f:
        json.dump({"cfg": st}, f)
    logf = open(os.path.join(tmp, "log.txt"), "w")
    p = subprocess.Popen([sys.executable, datei, "--headless", "--demo", "--port", str(a.port), "--bind", "127.0.0.1",
                          "--config", cfg, "--web-password", PASSWORT], stdout=logf, stderr=subprocess.STDOUT, cwd=tmp)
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
        for lang in ("fr", "it", "rm"):
            js = op.open(base + "/i18n/%s.js" % lang, timeout=10).read().decode("utf-8", "replace")
            pruef(all('"%s":' % k in js for k in ("the detection is off", "the microphone delivers no sound just now",
                                                   "only while the simulator is connected")), "neue Texte in %s" % lang)
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])
            for name, vp, mob in (("iPad", {"width": 1180, "height": 820}, True), ("Handy", {"width": 390, "height": 844}, True)):
                ctx = br.new_context(viewport=vp, is_mobile=mob, has_touch=True, device_scale_factor=2,
                                     http_credentials={"username": "admin", "password": PASSWORT})
                pg = ctx.new_page()
                jsf = []
                pg.on("pageerror", lambda e: jsf.append(str(e)[:300]))
                lauf(pg, name, pruef, base)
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
    print("Ruhige-Anzeige-Test " + ("OK" if not fehler else "FEHLGESCHLAGEN (%d)" % len(fehler)))
    return 1 if fehler else 0


def lauf(pg, name, pruef, base):
    pg.add_init_script("try { localStorage.setItem('mw-lang', 'de'); } catch (e) {}")
    pg.goto(base + "/", wait_until="domcontentloaded")
    t_ = time.time() + 40
    while time.time() < t_ and not pg.evaluate("() => typeof qsPaint === 'function' && !!document.querySelector('#qsw > button') && !!window.mwChipPass"):
        pg.wait_for_timeout(300)
    pg.evaluate("() => { ['g2-ov', 'g2-spot', 'g2-bub', 'gd-card'].forEach(i => { const e = document.getElementById(i); if (e) e.remove(); }); }")
    pg.evaluate(VORBEREITEN)
    # alle Schnellschalter zeigen (… mehr), damit die Reihenfolge ganz sichtbar ist
    pg.evaluate("() => { const q = document.getElementById('qsw'); const m = document.getElementById('lv-more'); if (q && m && !q.classList.contains('lvopen')) m.click(); }")
    pg.evaluate(MIC, True); pg.wait_for_timeout(1600)
    pg.evaluate("() => { window.__rz.off += 11000; }"); pg.wait_for_timeout(1600)        # Mikrofon «da» ist das Urteil
    a = pg.evaluate(QS)
    pruef("qs-listen" in a and "qs-listen:grau" not in a, "%s: Mikrofon liefert Ton -> 🎧 sichtbar, nicht grau (%s)" % (name, a))
    # das Mikrofon flackert: 2 s kein Ton und als «nicht da» gemeldet
    pg.evaluate(MIC, None); pg.wait_for_timeout(1500)
    pg.evaluate("() => { window.__rz.off += 2000; }"); pg.wait_for_timeout(1000)
    b = pg.evaluate(QS)
    pruef("qs-listen:grau" in b, "%s: 2 s weg -> 🎧 bleibt grau an seinem Platz (%s)" % (name, b))
    pruef([x.split(":")[0] for x in a] == [x.split(":")[0] for x in b], "%s: kein Knopf rutscht (vorher %s, nachher %s)" % (name, a, b))
    # Antippen eines grauen Knopfs: kurzer Hinweis mit Grund
    pg.evaluate("() => { const b = document.getElementById('qs-listen'); b.scrollIntoView(); b.click(); }")
    pg.wait_for_timeout(250)
    ts = pg.evaluate("() => { const t = document.getElementById('toast'); return t ? t.textContent : ''; }")
    pruef("Mikrofon" in ts and "keinen Ton" in ts, "%s: Antippen zeigt den Grund («%s»)" % (name, ts))
    # zurück: Ton da -> sofort wieder hell, gleicher Platz
    pg.evaluate(MIC, True); pg.wait_for_timeout(1600)
    c = pg.evaluate(QS)
    pruef(c == a, "%s: Ton wieder da -> wie vorher (%s)" % (name, c))
    # 12 s ohne Mikrofon -> 🎧 bleibt grau an seinem Platz
    pg.evaluate(MIC, None); pg.wait_for_timeout(1500)
    pg.evaluate("() => { window.__rz.off += 12000; }"); pg.wait_for_timeout(1600)
    d = pg.evaluate(QS)
    pruef("qs-listen:grau" in d and [x.split(":")[0] for x in a] == [x.split(":")[0] for x in d], "%s: 12 s ohne Mikrofon -> 🎧 grau am gleichen Platz (%s)" % (name, d))
    # ---- Chip «🎤 –» oben (iPad: Chips sichtbar; am Handy nur mit «alle Werte») ----
    if name == "Handy":
        pg.evaluate("() => { const S = document.getElementById('mwb-sum'); if (S && !document.body.classList.contains('mwb-sum-open')) S.click(); }")
    pg.evaluate("() => { document.body.classList.remove('mwb-chips-off'); }")
    pg.evaluate(MIC, False); pg.wait_for_timeout(1600)
    e = pg.evaluate(CHIP)
    pruef(e["shown"] and "🎤" in e["text"], "%s: Chip «🎤 –» erscheint sofort (%s)" % (name, e))
    pg.evaluate(MIC, None); pg.wait_for_timeout(1500)
    pg.evaluate("() => { window.__rz.off += 2000; window.mwChipPass(); }")
    f = pg.evaluate(CHIP)
    pruef(f["hidden"] and f["shown"], "%s: Grund 2 s weg -> Chip bleibt (%s)" % (name, f))
    pg.evaluate("() => { window.__rz.off += 10500; window.mwChipPass(); }")
    g = pg.evaluate(CHIP)
    pruef(not g["shown"], "%s: Grund 12 s weg -> Chip weg (%s)" % (name, g))
    # ---- Breite: «3 Hinweise» -> «1 Hinweis» springt nicht, nach 10 s die eigene Breite ----
    BREITE = ("""() => { const b = document.getElementById('b-wind'); b.hidden = false; b.classList.remove('q', 'vh'); b.classList.add('yel');
        b.textContent = 'CPU 100 % · 88 °C'; window.mwChipPass(); const w0 = b.offsetWidth;
        b.textContent = 'CPU 9 %'; window.mwChipPass(); const w1 = b.offsetWidth;
        window.__rz.off += 10500; b.textContent = 'CPU 9 % '; window.mwChipPass(); const w2 = b.offsetWidth; return [w0, w1, w2]; }""")
    w = pg.evaluate(BREITE)
    pruef(w[0] > 0 and abs(w[1] - w[0]) <= 1 and w[2] < w[0] - 10, "%s: kürzerer Text behält 10 s die Breite, danach die eigene (%s)" % (name, w))


if __name__ == "__main__":
    sys.exit(main())
