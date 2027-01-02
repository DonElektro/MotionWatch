#!/usr/bin/env python3
"""Test «Menüs, Variante A» (Besitzer 29.12.2026, Freigabe moveeye-1; Teil 639zzzg): Fach «Ausgeschaltet», kurz wenn aus, ein Zustand,
zusammengelegte Zeilen.

Startet MoveEye ohne Fenster mit der Demo (eigener Ordner, freier Port) und prüft mit Playwright (iPhone 13), in allen drei Stilen:
  1. FACH: jede Gruppe von Einstellungen und Schutz mit etwas Ausgeschaltetem hat zuunterst das Fach mit der richtigen Anzahl, zu beim Öffnen;
     Antippen zeigt genau die Zeilen, die «aus» sind; keine gelbe und keine grüne Zeile im Fach
  2. AUS HEISST KURZ: im Fenster nur der Hauptschalter und ein Satz; Einschalten klappt den Rest auf, die Werte sind noch da
  3. NICHTS SPRINGT: die Zeile bleibt beim Schalten am Ort, erst nach dem Neuladen wandert sie
  4. EIN ZUSTAND: jede Zeile und das Wort auf ihrer Karte (.mst) sagen dasselbe; jede Zeile mit Hauptschalter hat einen Zustand
  5. ZUSAMMENGELEGT: Wärmebild, Regen/Wind/Schwachlicht, Status-/Lade-LED je eine Zeile; die alten Links (#s=, ?open=, ?setting=) führen hin,
     auch zu einer Einstellung, die die kurze Ansicht versteckt
  6. SUCHE zeigt auch, was im Fach liegt, und öffnet das Thema ganz
  7. die gemeinsame Menüliste (MS_PAGES) hat die zusammengelegten Zeilen noch (Pi-Fenster und Simulator lesen sie)

  python3 werkzeuge/menue_aus_test.py [--datei X.py] [--bilder ORDNER]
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
import urllib.parse
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
PASSWORT = "Stil-" + base64.b16encode(os.urandom(5)).decode().lower()
FEHLER = []


def pruef(ok, text):
    print(("  ok    " if ok else "  FEHLER ") + text, flush=True)
    if not ok:
        FEHLER.append(text)


# what the page says about every row, read in one go
ZEILEN = """() => [...document.querySelectorAll('#ms-list .mg')].filter(g => !g.hidden).map(g => { const m = [...g.querySelectorAll('.mi:not(.sg-mehr)')].filter(x => !x.hidden), h = m.findIndex(x => x.classList.contains('ms-aus'));
  return {g: g.querySelector('.mgh').textContent, fach: h, n: h < 0 ? 0 : +m[h].querySelector('.ms-st').textContent, auf: !!g.querySelector('.ms-auf'),
    z: m.filter(x => !x.classList.contains('ms-aus')).map((x, i) => ({id: x.dataset.ms, st: x.querySelector('.ms-st').textContent, k: x.querySelector('.ms-st').className.replace('ms-st', '').trim(),
      f: x.classList.contains('ms-fach'), v: !!x.getClientRects().length, nach: h >= 0 && m.indexOf(x) > h}))}; })"""
FENSTER = """() => { const vis = e => !!e.getClientRects().length; return {auf: document.body.classList.contains('ms-sub'), titel: document.querySelector('#ms-bar b').textContent, st: (document.querySelector('.ms-bst') || {}).textContent || '',
  satz: [...document.querySelectorAll('#ms-page .ms-satz')].filter(vis).length, keys: [...new Set([...document.querySelectorAll('#ms-page [data-key]')].filter(vis).map(e => e.dataset.key))],
  teile: [...document.querySelectorAll('#ms-page .ms-th')].filter(vis).length}; }"""
# topic, main switch, one setting that must be hidden while it is off (or None)
KURZ = [("sec:Patrol", "patrol", "patrol_dwell"), ("sec:Timelapse", "timelapse_on", "timelapse_interval"), ("sec:MQTT / Home Assistant", "mqtt_on", "mqtt_host"), ("sec:GPS module", "gpsmod_on", "gpsmod_port"),
        ("sec:Clap switch", "clap_on", "clap_sens"), ("sec:Solar panel", "solar_on", "solar_addr"), ("sec:Power saving", "eco_on", "eco_wake"), ("sec:Flipper Zero", "flipper_on", "flipper_addr")]
OFFEN_GRUPPEN = "() => document.querySelectorAll('#ms-list details.lkm:not([open])').forEach(d => { d.open = true; })"


def laden(pg, url):
    pg.goto("about:blank"); pg.goto(url, wait_until="domcontentloaded")
    pg.wait_for_selector("#ms-list .mi", state="attached", timeout=30000)
    pg.wait_for_function("() => typeof MAINJ !== 'undefined' && MAINJ && !document.documentElement.classList.contains('mw-bau')", timeout=30000)
    pg.wait_for_timeout(1800)


def oeffnen(pg, v):
    pg.evaluate("v => msOpen(v)", v); pg.wait_for_timeout(500)
    return pg.evaluate(FENSTER)


def warte_kurz(pg, kurz):
    """after a tap on the main switch: until the window is short / whole again, at most 8 s (30.12.2026: a fixed 600 ms was too short on a busy
    computer - measured 0.13 s, with a processor slowed down four times 0.7-3.3 s; the page itself is unchanged since 5.45.0)"""
    for _ in range(80):
        f = pg.evaluate(FENSTER)
        if (f["satz"] == 1) == kurz and (len(f["keys"]) == 1) == kurz:
            break
        pg.wait_for_timeout(100)
    return pg.evaluate(FENSTER)


def zu(pg):
    pg.locator("#ms-back").click(); pg.wait_for_function("() => !document.body.classList.contains('ms-sub')", timeout=8000)


def tippe_schalter(pg, kurz):
    """tap «Patrouille», then one state that was asked for AFTER the tap: an answer that was still on its way shows the old value for a moment
    (31.12.2026, seen on GitHub) - what counts is what the page shows with the new state"""
    with pg.expect_response(lambda r: "/api/set" in r.url and r.request.method == "POST", timeout=30000):
        pg.locator('#ms-page [data-key="patrol"] input').click()
    pg.evaluate("() => refresh()")
    return warte_kurz(pg, kurz)


def teil_fach(pg, base, stil):
    for seite in ("settings", "protect"):
        laden(pg, base + "/" + seite); pg.evaluate(OFFEN_GRUPPEN); pg.wait_for_timeout(300)
        G = pg.evaluate(ZEILEN); mit = [g for g in G if g["fach"] >= 0]
        aus = [z for g in G for z in g["z"] if z["k"] == "off"]; falsch = [z["id"] for g in G for z in g["z"] if (z["k"] == "off") != z["f"]]
        pruef(len(mit) >= 3 and aus and not falsch, "%s /%s: genau die Zeilen «aus» liegen im Fach (%d Fächer, %d Zeilen) %s" % (stil, seite, len(mit), len(aus), falsch))
        pruef(all(g["n"] == sum(z["f"] for z in g["z"]) and not g["auf"] for g in mit) and all(z["nach"] == z["f"] for g in mit for z in g["z"]),
              "%s /%s: Anzahl stimmt, das Fach steht zuunterst und ist zu" % (stil, seite))
        pruef(not any(z["v"] for g in G for z in g["z"] if z["f"]) and all(z["v"] for g in G for z in g["z"] if not z["f"]), "%s /%s: zu = nur die anderen Zeilen sichtbar" % (stil, seite))
        pg.locator("#ms-list .ms-aus:visible").first.click(); pg.wait_for_timeout(300)
        g = pg.evaluate(ZEILEN)[G.index(mit[0])]
        pruef(g["auf"] and all(z["v"] for z in g["z"]), "%s /%s: Antippen zeigt alles, was aus ist (%s)" % (stil, seite, g["g"]))


def teil_kurz(pg, base, req):
    laden(pg, base + "/settings")
    for v, haupt, rest in KURZ:
        f = oeffnen(pg, v); da = pg.evaluate("k => !!document.querySelector('#ms-page [data-key=\"' + k + '\"]')", rest)
        pruef(f["auf"] and f["st"] == "aus" and f["keys"] == [haupt] and f["satz"] == 1 and da, "aus = kurz: %s zeigt nur %s und einen Satz (%s)" % (v, haupt, f["keys"])); zu(pg)
    oeffnen(pg, "sec:Power saving"); pruef(pg.locator("#pr-turbo").is_visible(), "Stromsparen aus: der eigene Schalter «Powermodus» bleibt da"); zu(pg)
    for v, k in (("sec:Loudspeaker", "voice_mode"), ("z:cloud", "blinki_cloud_key")):
        f = oeffnen(pg, v); pruef(k in f["keys"], "%s ist auch aus ganz da (wirkt ohne den Schalter)" % v); zu(pg)
    # a state that was asked for before the tap and comes after it: the switch stays where the finger put it (31.12.2026)
    req("/api/set", {"key": "patrol", "value": False, "lang": "de"}); laden(pg, base + "/settings"); oeffnen(pg, "sec:Patrol"); alt = []
    pg.route("**/api/state**", lambda r: alt.append((r, r.fetch())))
    for _ in range(100):
        if alt:
            break
        pg.wait_for_timeout(100)
    with pg.expect_response(lambda r: "/api/set" in r.url and r.request.method == "POST", timeout=30000):
        pg.locator('#ms-page [data-key="patrol"] input').click()
    da = len(alt); alt[0][0].fulfill(response=alt[0][1]); pg.wait_for_timeout(250); f = pg.evaluate(FENSTER); an = pg.evaluate("() => ctrl.patrol.input.checked")
    pruef(da == 1 and f["satz"] == 0 and "patrol_dwell" in f["keys"] and an, "eine alte Antwort nach dem Tippen stellt den Schalter nicht zurück (%d, %s)" % (da, f["keys"][:3])); pg.unroute("**/api/state**"); zu(pg)
    req("/api/set", {"key": "patrol", "value": False, "lang": "de"})
    # the values stay, the row stays under the finger
    req("/api/set", {"key": "patrol_dwell", "value": 9, "lang": "de"}); laden(pg, base + "/settings"); oeffnen(pg, "sec:Patrol")
    f = tippe_schalter(pg, False)
    wert = pg.evaluate("() => +ctrl.patrol_dwell.input.value")
    pruef(f["satz"] == 0 and "patrol_dwell" in f["keys"] and f["st"] == "an" and wert == 9, "Einschalten klappt den Rest auf, der Wert ist noch da (%s, %s)" % (f["keys"], wert)); zu(pg)
    IM = "() => { const m = document.querySelector('#ms-list .mi[data-ms=\"sec:Patrol\"]'); return [m.classList.contains('ms-fach'), m.querySelector('.ms-st').textContent]; }"
    pruef(pg.evaluate(IM) == [True, "an"], "eingeschaltet: die Zeile bleibt am Ort (%s)" % pg.evaluate(IM))
    laden(pg, base + "/settings"); pruef(pg.evaluate(IM) == [False, "an"], "nach dem Neuladen steht sie oben (%s)" % pg.evaluate(IM))
    oeffnen(pg, "sec:Patrol"); f = tippe_schalter(pg, True); zu(pg)
    pruef(f["keys"] == ["patrol"] and pg.evaluate(IM) == [False, "aus"], "ausgeschaltet: sofort kurz, die Zeile springt nicht weg (%s)" % pg.evaluate(IM))
    laden(pg, base + "/settings"); pruef(pg.evaluate(IM) == [True, "aus"], "nach dem Neuladen liegt sie im Fach (%s)" % pg.evaluate(IM))


def teil_zustand(pg, base):
    for seite in ("settings", "protect"):
        laden(pg, base + "/" + seite)
        r = pg.evaluate("""() => { mainPaint(); return [...document.querySelectorAll('#ms-list .mi[data-ms]')].filter(m => !m.hidden).map(m => { const id = m.dataset.ms; if (/^[@#~]/.test(id) || id === 'sec:Rain' || id === 'system' || id === 'sec:Status LED') return null;
            const e = document.querySelector('[data-view="' + CSS.escape(id) + '"]'), w = e && e.querySelector(':scope > summary > .mst'), h = e && [...e.querySelectorAll('[data-key]')].some(x => /_on$/.test(x.dataset.key));
            return w ? [id, m.querySelector('.ms-st').textContent, w.textContent] : null; }).filter(Boolean); }""")
        pruef(len(r) >= 5 and all(a == b for _i, a, b in r), "/%s: Zeile und Karte sagen dasselbe (%d) %s" % (seite, len(r), [x for x in r if x[1] != x[2]]))
    laden(pg, base + "/settings")
    ohne = pg.evaluate("ids => ids.filter(i => !(MS_ZUSTAND(i) || [])[0])", ["sec:Status LED", "sec:Charge LED", "sec:Extra display", "sec:Buttons", "sec:Game controller", "sec:QR command cards", "sec:Marker cards",
                                                                              "sec:Flipper Zero", "applehome", "sec:Guide", "z:cloud", "sec:Automatic head movement"])
    pruef(not ohne, "jede Zeile mit Hauptschalter hat einen Zustand %s" % ohne)
    # the table itself: what is really there decides about green / yellow / grey
    Z = lambda k, c, s, j=None: pg.evaluate("([k, c, s, j]) => (MS_ST[k](c, s, j || {}) || []).slice(0, 2)", [k, c, s, j])
    det, spk, mic = {"detection_on": True}, {"audio": {"spk": True}}, {"audio": {"mic": True}}
    for name, ist, soll in (
            ("WLAN verbunden, kein Hotspot", Z("wifi", {}, {"wifi": {"connected": True}, "hotspot": {"on": False}}), "on"), ("Hotspot an", Z("wifi", {}, {"hotspot": {"on": True}}), "on"),
            ("Lautsprecher da, Sirene aus", Z("spk", {"siren_on": "off"}, spk), "on"), ("Sirene an, kein Lautsprecher", Z("spk", {"siren_on": "person"}, {}), "warn"), ("kein Lautsprecher, nichts will tönen", Z("spk", {"siren_on": "off"}, {}), "off"),
            ("Klatschen mit Mikrofon", Z("clap", {"clap_on": True}, mic), "on"), ("Klatschen ohne Mikrofon", Z("clap", {"clap_on": True}, {}), "warn"),
            ("Patrouille ohne Kopf", Z("patrol", {"patrol": True}, {"servo_backend": "none"}), "warn"), ("Wärmebild-Alarm ohne Kamera", Z("thalarm", {"thermal_alarm": True}, {"thermal": "off"}), "warn"),
            ("Wärmebild-Alarm mit Kamera", Z("thalarm", {"thermal_alarm": True}, {"thermal": "connected"}), "on"),
            ("Regen, Erkennung aus", Z("rain", {"rain_auto": True}, {}), "warn"), ("Regen, Erkennung an", Z("rain", dict(det, rain_auto=True), {}), "on"), ("Fahrzeugfilter, Erkennung aus", Z("car", {"car_filter": True}, {}), "warn"),
            ("Relais an, keines eingestellt", Z("relay", {"relays_on": True}, {}, {"relays": [{"mode": "off"}]}), "warn"), ("Relais an, eines eingestellt", Z("relay", {"relays_on": True}, {}, {"relays": [{"mode": "alarm"}]}), "on"),
            ("Solar ohne Messgerät", Z("solar", {"solar_on": True}, {"solar": {"on": True, "ok": False}}), "warn"), ("Solar misst", Z("solar", {"solar_on": True}, {"solar": {"on": True, "ok": True}}), "on"),
            ("Sturm ohne Fühler", Z("storm", {"storm_on": True}, {"storm": {"p": None, "meter_ok": False}}), "warn"), ("Sturm mit Druck", Z("storm", {"storm_on": True}, {"storm": {"p": 950}}), "on"),
            ("Diebstahl: nur «Strom weg»", Z("theft", {"tamper_power": True}, {}), "on"), ("Diebstahl: Anheben ohne Fühler", Z("theft", {"tamper_motion": True}, {"tamper": {"sensor": False}}), "warn"), ("Diebstahl: alles aus", Z("theft", {}, {}), "off")):
        pruef(ist[1:] == [soll], "Zustand «%s»: %s" % (name, ist))


def teil_symbol(pg, base, stil):
    """moveeye-4: in «Kacheln» stand im Titel eines Fensters neben dem Linien-Symbol noch das Emoji (z. B. Status-LED: zwei Symbole)"""
    laden(pg, base + "/settings"); r = []
    for v in ("sec:Status LED", "sec:Patrol", "sec:Rain", "batt"):
        oeffnen(pg, v)
        r.append([v] + pg.evaluate("""() => { const i = document.querySelector('#ms-bar > .fx-ic'), b = getComputedStyle(i, '::before'), n = i.querySelector('[data-ks]') || i;
          const strich = n.dataset.ks ? parseFloat(getComputedStyle(n, '::before').width) > 10 : false, text = i.textContent.trim() !== '' && parseFloat(getComputedStyle(n).fontSize) > 0, bild = !!i.querySelector('svg, img');
          return [+strich + +text + +bild]; }""")); zu(pg)
    pruef(all(x[1] == 1 for x in r), "%s: im Titel des Fensters steht genau ein Symbol %s" % (stil, r))


def teil_zusammen(pg, base):
    laden(pg, base + "/settings")
    s = pg.evaluate("""() => Object.fromEntries([...document.querySelectorAll('#ms-list .mi[data-ms]')].filter(m => !m.hidden).map(m => [m.dataset.ms, m.querySelector('b').textContent]))""")
    weg = ["th:alarm", "th:view", "th:cam", "sec:Wind", "sec:Low light", "sec:Charge LED"]
    pruef(not [x for x in weg if x in s] and s.get("sec:Rain") == "Regen, Wind, Nacht" and s.get("sec:Status LED") == "Status- & Lade-LED" and "sec:Thermal camera" in s, "je eine Zeile (%s)" % [s.get(k) for k in ("sec:Thermal camera", "sec:Rain", "sec:Status LED")])
    liste = pg.evaluate("() => MS_CONF.settings.flatMap(g => g[1].map(x => x[0]))"); pruef(not [x for x in weg if x not in liste], "die gemeinsame Menüliste ist unverändert")
    f = oeffnen(pg, "sec:Rain"); pruef(f["teile"] == 3 and all(k in f["keys"] for k in ("rain_auto", "wind_auto", "lowlight_auto")), "ein Fenster mit drei Teilen (%s)" % f["keys"]); zu(pg)
    pruef(pg.evaluate("() => ['sec:Rain', 'sec:Wind', 'sec:Low light'].every(v => document.querySelector('[data-view=\"' + v + '\"]').closest('#settings')) && !document.querySelector('.ms-teile, #ms-page .ms-satz')"), "danach liegt jede Karte wieder an ihrem Platz")
    for v in ("th:view", "th:cam", "sec:Wind", "sec:Low light", "sec:Charge LED"):
        for u in ("/settings#s=" + urllib.parse.quote(v, safe=""), "/settings?open=" + urllib.parse.quote(v, safe=":")):
            laden(pg, base + u); pg.wait_for_timeout(700)
            pruef(pg.evaluate("v => { const e = document.querySelector('#ms-page [data-view=\"' + v + '\"]'); return !!e && !!e.getClientRects().length; }", v), "alter Link %s führt hin" % u)
    for k in ("wind_threshold", "thermal_map", "cled_bright", "mqtt_host", "patrol_dwell"):
        laden(pg, base + "/settings?setting=" + k); pg.wait_for_timeout(1200)
        pruef(pg.evaluate("k => { const e = document.querySelector('#ms-page [data-key=\"' + k + '\"]'); return !!e && !!e.getClientRects().length; }", k), "?setting=%s zeigt die Einstellung, auch wenn das Thema aus ist" % k)


def teil_suche(pg, base):
    laden(pg, base + "/settings"); pg.locator("#ms-find").click(); pg.fill("#ms-qi", "mqtt"); pg.wait_for_timeout(600)
    n = pg.evaluate("() => [...document.querySelectorAll('#ms-list .mi')].filter(m => m.getClientRects().length).map(m => m.dataset.ms || 'FACH')")
    pruef("sec:MQTT / Home Assistant" in n and "FACH" not in n, "Suche zeigt, was im Fach liegt (%s)" % n)
    pg.locator('#ms-list .mi[data-ms="sec:MQTT / Home Assistant"]').click(); pg.wait_for_timeout(500); f = pg.evaluate(FENSTER)
    pruef("mqtt_host" in f["keys"], "aus der Suche geöffnet: das Thema ganz (%s)" % f["keys"][:4])


def main():
    ap = argparse.ArgumentParser(description="Menüs, Variante A")
    ap.add_argument("--datei", default="")
    ap.add_argument("--port", type=int, default=5197)
    ap.add_argument("--bilder", default="")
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
    tmp = tempfile.mkdtemp(prefix="mw_aus_")
    cfg = os.path.join(tmp, "mw"); os.makedirs(cfg)
    st = {"source": "demo", "extra_cams": [], "sim_on": False, "sim_url": "http://127.0.0.1:9", "sim_auto": False, "sim_autostart": False,
          "sim_autostart_v2": False, "sim_autoupd": False, "update_url": "", "lang": "de", "desktop_notice": False, "setup_done": True,
          "https_extra": False, "ui_simple": False, "tours_auto": False, "patrol": False, "tausch_on": True}
    with open(os.path.join(cfg, "motionwatch_settings.json"), "w") as f:
        json.dump({"cfg": st}, f)
    logf = open(os.path.join(tmp, "log.txt"), "w")
    p = subprocess.Popen([sys.executable, datei, "--headless", "--demo", "--port", str(a.port), "--bind", "127.0.0.1", "--config", cfg,
                          "--web-password", PASSWORT], stdout=logf, stderr=subprocess.STDOUT, cwd=tmp)
    base = "http://127.0.0.1:%d" % a.port
    try:
        op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        H = {"Authorization": "Basic " + base64.b64encode(("admin:" + PASSWORT).encode()).decode(), "Content-Type": "application/json"}
        for _i in range(240):
            if p.poll() is not None:
                sys.exit("MoveEye hat sich beendet:\n" + open(os.path.join(tmp, "log.txt"), errors="replace").read()[-3000:])
            try:
                op.open(base + "/manifest.webmanifest", timeout=2); break
            except Exception:
                time.sleep(1)
        req = lambda path, d=None: json.loads(op.open(urllib.request.Request(base + path, data=json.dumps(d).encode() if d is not None else None,
                                                                              headers=H), timeout=15).read() or b"{}")
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])
            dev = dict(pw.devices["iPhone 13"]); dev.pop("default_browser_type", None)
            jsf = []
            for stil in ("classic", "apple", "kacheln"):
                ctx = br.new_context(http_credentials={"username": "admin", "password": PASSWORT}, **dev)
                ctx.add_init_script("try{localStorage.setItem('mw-lang','de');localStorage.setItem('mw-stil','%s')}catch(e){}" % stil)
                pg = ctx.new_page(); pg.on("pageerror", lambda e: jsf.append(str(e)[:300]))
                teil_fach(pg, base, stil); teil_symbol(pg, base, stil)
                if a.bilder:
                    pg.screenshot(path=os.path.join(a.bilder, "menue_aus_%s.png" % stil), full_page=True)
                if stil == "classic":
                    teil_kurz(pg, base, req); teil_zustand(pg, base); teil_zusammen(pg, base); teil_suche(pg, base)
                ctx.close()
            pruef(not jsf, "keine JavaScript-Fehler %s" % jsf[:3])
            br.close()
        if p.poll() is not None:
            FEHLER.append("MoveEye ist während des Tests abgestürzt")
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
    print("Menü-Aus-Test " + ("OK" if not FEHLER else "FEHLGESCHLAGEN (%d)" % len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
