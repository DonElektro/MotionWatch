#!/usr/bin/env python3
"""Test «Seitenstreifen im Vollbild» (Teil 639zzzzzzzzzzzzzzs, Besitzer 23.12.2026, docs/seitenstreifen/AUFTRAG.md).

Startet MoveEye mit der Demo-Kamera (Testbild) und prüft mit Playwright; Werte (Akku, Wetter …) sind gestellt:
  1. iPhone quer (844 × 390, Aussparung über simulierte Ränder), beide Drehungen: Uhr, Akku links, Radio und ＋ rechts, alles im
     schwarzen Streifen; nichts verdeckt Stick / ◎ / 🎧 / ✕ / ⇆ / 🚜 / Lupe / Richtungspfeil oder liegt in der Aussparung; die Aussparung
     wechselt die Seite -> die Tasten weichen aus. Ohne «viewport-fit=cover» wäre der Streifen zu schmal: im Vollbild an, danach zurück.
  2. nach 3 s blasser (Uhr und Akku lesbar), Tipp aufs Bild, Doppeltipp und Stick wie bisher
  3. lange drücken = Bearbeiten, löst NIE den Schalter aus; ziehen ordnet, ✕ nimmt weg; Neuladen behält es; kaputter Speicher = ab Werk
  4. alles gelöscht: schwarz, ein Tipp zeigt ＋ 4 s; ＋ holt zurück; voll = Meldung, was nicht passt rückt auf die freie Seite
  5. kleine Fenster (jede Anzeige, Radio), das Vollbild bleibt offen, auch mit Esc; Radio: Sender, Lautstärke, ein / aus
  6. Nachfrage vor Schutz aus (mit PIN), Sirene, Relais; andere Schalter schalten sofort; nicht da = grau + Grund
  7. hoch, iPad beide Lagen, PC 16:9 (durchsichtig am Bildrand), Stick links, Mover-Stick, Lupe, Simulation an
  8. «Nur ansehen»: keine Schalter in der Auswahl, der Server lehnt ab; beide Stile; 5 Sprachen; keine JavaScript-Fehler

  python3 werkzeuge/seitenstreifen_test.py [--datei X.py] [--bilder ORDNER]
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
PASSWORT = "Streifen-" + base64.b16encode(os.urandom(5)).decode().lower()
ALLE = ["clock", "batt", "temp", "prot", "alarm", "cpu"]

# gestellte Antworten: /api/state (window.__mod), /api/radio, /api/voll/wetter; jede Anfrage mit POST wird gemerkt (window.__posts)
VOR = r"""(() => {
  const P = window.__posts = [], f0 = window.fetch.bind(window), R = window.__radio = {on: false, sid: "", vol: 40, may: true};
  const js = (o, s) => new Response(JSON.stringify(o), {status: s || 200, headers: {"Content-Type": "application/json"}});
  const rst = () => ({on: R.on, sid: R.sid, name: R.on ? "Testsender" : "", title: "", msg: "", held: "", vol: R.vol, last: "a", may: {play: R.may, edit: false},
    stations: [{id: "a", name: "Testsender", sub: "Ort"}, {id: "b", name: "Zweiter Sender", sub: ""}]});
  window.fetch = async (u, o) => { const url = String(u && u.url || u), post = o && o.method === "POST"; let b = {}; try { b = JSON.parse(o.body); } catch (e) {}
    if (post) P.push([url.split("?")[0], b]);
    if (url.startsWith("/api/radio")) { if (!post) return js(url.includes("on=1") ? {ok: true, on: R.on} : {ok: true, state: rst()});
      if (b.action === "play" || (b.action === "toggle" && !R.on)) { R.on = true; R.sid = b.id || "a"; } else if (b.action === "stop") R.on = false; else if (b.action === "volume") R.vol = b.v;
      return js({ok: true, state: rst()}); }
    if (url.startsWith("/api/voll/wetter") && window.__wx) return js({ok: true, w: window.__wx});
    if (post && window.__halt && window.__halt.some(x => url.startsWith(x))) return js({ok: true, level: null});
    const r = await f0(u, o);
    if (url.startsWith("/api/state") && window.__mod) { const j = await r.json(); try { window.__mod(j); } catch (e) {} return js(j, r.status); }
    return r; };
  window.__wx = {icon: "🌤", text: "leicht bewölkt", now: 3.6, tmax: 6.2, tmin: -1.1, rain: 0.4, gust: 31, sim: false};
  window.__mod = j => { const s = j.state; if (!s) return; s.battery = {on: true, pct: 78, src: "ups", model: "x12", on_battery: true, hours: 9.4, watts: 6.1, volt: 7.9};
    s.env = {t: 4.2, h: 71, p: 962, src: "BME280"}; s.cpu = 42; s.cpu_temp = 61.3; s.wake = {on: true, state: "", due: Math.floor(Date.now() / 1000) + 30000};
    s.alarm_tracks = [{id: "x", t: Date.now() / 1000 - 4000, kind: "person", n: 9, sec: 12.4, sim: false}];
    s.audio = Object.assign({}, s.audio, {mic: true, status: "listening", level: -40, spk: window.__spk !== false, playing: !!window.__siren});
    j.relays = [{name: "Lampe", mode: "auto", trigger: "person"}]; s.relay_states = [false]; if (window.__mehr) window.__mehr(j); };
})();"""
# alles, was im Vollbild schon da ist – auch ausgeblendet (Deckkraft 0) behält es seinen Platz
LAGE = r"""() => { const q = s => [...document.querySelectorAll(s)].filter(e => e.getClientRects().length).map(e => { const r = e.getBoundingClientRect(); return [s + (e.id ? "#" + e.id : ""), r.left, r.top, r.right, r.bottom]; });
  const v = document.getElementById("video"), R = v.parentNode.getBoundingClientRect(), k = Math.min(R.width / v.naturalWidth, R.height / v.naturalHeight), sx = (R.width - v.naturalWidth * k) / 2, sy = (R.height - v.naturalHeight * k) / 2;
  return {st: mwStreifen.state(), W: innerWidth, H: innerHeight, sx, sy, idle: document.getElementById("ss").classList.contains("idle"),
    t: [...document.querySelectorAll("#ss .ss-s:not([hidden])")].map(e => { const r = e.firstChild.getBoundingClientRect(); return [e.firstChild.dataset.k, r.left, r.top, r.right, r.bottom, +getComputedStyle(e.firstChild).opacity, e.innerText.replace(/\s+/g, " ").trim(), e.firstChild.scrollWidth - e.firstChild.clientWidth]; }),
    h: [].concat(q("#vo-exit"), q("#vo-side"), q("#vo-mv"), q("#vo-lupe"), q("#vo-ctl .stick"), q("#vo-ctl .vbtns button"), q("#vo-mctl .stick"), q("#vo-mgrip"), q("#lv-comp"), q("#kw-row"), q("#v3-mini"), q(".vtag"), q(".mwsimbar"))}; }"""


class T:
    def __init__(self, br, base, a, pruef):
        self.br, self.base, self.a, self.pruef, self.jsf = br, base, a, pruef, []

    def seite(self, w, h, handy=True, rand=None, winkel=None, user="admin", pw=PASSWORT, vor="", sp=None):
        ctx = self.br.new_context(viewport={"width": w, "height": h}, has_touch=handy, is_mobile=handy, device_scale_factor=2 if handy else 1,
                                  http_credentials={"username": user, "password": pw}, locale="de-CH", timezone_id="Europe/Zurich")
        ctx.add_init_script(VOR + vor)
        ctx.add_init_script("try { if (!localStorage.getItem('mw-live-view')) localStorage.setItem('mw-live-view', JSON.stringify({joy: 'on'})); } catch (e) {}")   # der Kopf ist da: Stick, ◎, Richtungspfeil
        if sp is not None:
            ctx.add_init_script("try { if (!sessionStorage.getItem('ss1')) { sessionStorage.setItem('ss1', '1'); localStorage.setItem('mw-vo-leisten', %s); } } catch (e) {}" % json.dumps(sp))
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: self.jsf.append(str(e)[:300]))
        pg.goto(self.base + "/", wait_until="domcontentloaded")
        pg.wait_for_function("() => window.mwStreifen && document.getElementById('video').naturalWidth > 0 && typeof MAINJ !== 'undefined' && MAINJ && MAINJ.state && window.mwFav", timeout=60000)
        pg.cd = ctx.new_cdp_session(pg)
        if rand:
            self.dreh(pg, w, h, rand, winkel)
        return ctx, pg

    def dreh(self, pg, w, h, rand, winkel):
        """simulierte Aussparung: echte env(safe-area-…) über CDP, sonst die überschreibbaren Variablen --ss-…"""
        o, r, u, l = rand
        if winkel is not None:
            pg.cd.send("Emulation.setDeviceMetricsOverride", {"width": w, "height": h, "deviceScaleFactor": 2, "mobile": True, "screenOrientation": {
                "type": {90: "landscapePrimary", -90: "landscapeSecondary", 0: "portraitPrimary"}[winkel], "angle": winkel % 360}})
        try:
            pg.cd.send("Emulation.setSafeAreaInsetsOverride", {"insets": {"top": o, "right": r, "bottom": u, "left": l}})
        except Exception as e:
            print("  (env(safe-area) nicht stellbar: %s)" % str(e)[:90])
        pg.evaluate("(x) => { const s = document.documentElement.style; ['t','r','b','l'].forEach((k, i) => s.setProperty('--ss-' + k, x[i] + 'px')); dispatchEvent(new Event('orientationchange')); }", [o, r, u, l])
        pg.wait_for_timeout(1100)

    def voll(self, pg, an=True):
        pg.evaluate("(x) => setVideoOnly(x)", an)
        pg.wait_for_timeout(1100)

    def lage(self, pg):
        pg.evaluate("() => mwStreifen.tick()")
        pg.wait_for_timeout(250)
        return pg.evaluate(LAGE)

    def frei(self, L, was, streifen=True):
        """nichts liegt übereinander, alles im Bild, Tippflächen ≥ 44, im Streifen"""
        funde = []
        for i, t in enumerate(L["t"]):
            if t[3] - t[1] < 44 or t[4] - t[2] < 44:
                funde.append("%s nur %d × %d" % (t[0], t[3] - t[1], t[4] - t[2]))
            if t[1] < -0.5 or t[2] < -0.5 or t[3] > L["W"] + 0.5 or t[4] > L["H"] + 0.5:
                funde.append("%s ausserhalb" % t[0])
            if t[7] > 1:
                funde.append("%s: Text abgeschnitten «%s»" % (t[0], t[6]))
            for h in L["h"] + L["t"][i + 1:]:
                if t[1] < h[3] - 0.5 and t[3] > h[1] + 0.5 and t[2] < h[4] - 0.5 and t[4] > h[2] + 0.5:
                    funde.append("%s auf %s" % (t[0], h[0]))
            if streifen and not (t[3] <= L["sx"] + 1 or t[1] >= L["W"] - L["sx"] - 1 or t[4] <= L["sy"] + 1 or t[2] >= L["H"] - L["sy"] - 1):
                funde.append("%s nicht im Streifen" % t[0])
        self.pruef(not funde and len(L["t"]) > 0, "%s: %d Tasten, nichts verdeckt %s" % (was, len(L["t"]), funde[:4]))

    def bild(self, pg, name):
        if self.a.bilder:
            pg.screenshot(path=os.path.join(self.a.bilder, "seitenstreifen_%s.png" % name))

    def mitte(self, pg, k):
        r = pg.evaluate("(k) => { const e = document.querySelector('#ss .ss-t[data-k=\"' + k + '\"]'); if (!e) return null; const r = e.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }", k)
        assert r, "Taste %s fehlt" % k
        return r

    def tipp(self, pg, k):
        pg.touchscreen.tap(*self.mitte(pg, k))
        pg.wait_for_timeout(450)

    def finger(self, pg, art, x=0, y=0):
        pg.cd.send("Input.dispatchTouchEvent", {"type": art, "touchPoints": [] if art == "touchEnd" else [{"x": x, "y": y}]})

    def lang(self, pg, k, ms=750, nach=None):
        x, y = self.mitte(pg, k)
        self.finger(pg, "touchStart", x, y)
        pg.wait_for_timeout(ms)
        if nach:
            for i in range(1, 11):
                self.finger(pg, "touchMove", x + (nach[0] - x) * i / 10, y + (nach[1] - y) * i / 10)
                pg.wait_for_timeout(25)
        self.finger(pg, "touchEnd")
        pg.wait_for_timeout(350)

    def fenster(self, pg):
        return pg.evaluate("""() => { const w = document.querySelector('.ss-win'); if (!w) return null; const r = w.getBoundingClientRect(), x = w.querySelector('.fx-x').getBoundingClientRect();
          return {b: Math.round(r.width), h: Math.round(r.height), text: w.innerText, x: x.width, vo: document.body.classList.contains('videoonly'), W: innerWidth, H: innerHeight, l: r.left, t: r.top}; }""")

    def zu(self, pg):
        pg.evaluate("() => { const x = document.querySelector('.ss-win .fx-x'); if (x) x.click(); }")
        pg.wait_for_timeout(350)

    def posts(self, pg, pfad=None):
        P = [p for p in pg.evaluate("() => window.__posts") if p[0] not in ("/api/ui", "/api/time", "/api/gps", "/api/fav", "/api/hp/zuschauer")]
        return [p for p in P if p[0] == pfad] if pfad else P


def ks(L):
    return [t[0] for t in L["t"]]


def seite_von(L, k):
    t = next(t for t in L["t"] if t[0] == k)
    return "l" if (t[1] + t[3]) / 2 < L["W"] / 2 else "r"


def quer(t):
    p = t.pruef
    ctx, pg = t.seite(844, 390, rand=(0, 47, 21, 47), winkel=90)
    mv = "() => document.querySelector('meta[name=viewport]').content"
    p("viewport-fit" not in pg.evaluate(mv), "vor dem Vollbild: Seite wie bisher (kein viewport-fit)")
    t.voll(pg)
    p("viewport-fit=cover" in pg.evaluate(mv), "im Vollbild: Seite bis zum Rand (viewport-fit=cover)")
    L = t.lage(pg)
    p(L["st"]["geo"]["nl"] and not L["st"]["geo"]["nr"], "Drehung 90°: Aussparung links erkannt")
    p(sorted(ks(L)) == ["+", "batt", "clock", "radio"], "ab Werk: Uhr, Akku, Radio und ＋ (%s)" % ks(L))
    p([seite_von(L, k) for k in ("clock", "batt", "radio", "+")] == ["l", "l", "r", "r"], "Uhr und Akku links, Radio und ＋ rechts wie in der Skizze")
    y = {x[0]: (x[2] + x[4]) / 2 for x in L["t"]}
    p(y["clock"] < 114 and y["batt"] > 276 and y["radio"] < 120 and y["+"] > 250, "Lage wie Skizze: Uhr über, Akku unter der Aussparung, Radio oben, ＋ unten (%s)" % {k: round(v) for k, v in y.items()})
    tx = {x[0]: x[6] for x in L["t"]}
    p(re.match(r"^\d\d:\d\d$", tx["clock"]) and tx["batt"] == "78 %", "Uhr und Akku zeigen ihren Wert (%s)" % tx)
    t.frei(L, "iPhone quer, Aussparung links")
    st = next(h for h in L["h"] if h[0].startswith("#vo-ctl .stick"))
    p(abs(844 - st[3] - 71) <= 1 and abs(390 - st[4] - 64) <= 5, "der Stick steht, wo er war (rechts %d, unten %d)" % (844 - st[3], 390 - st[4]))
    t.bild(pg, "quer_links")
    pg.wait_for_timeout(3300)
    op = {x[0]: x[5] for x in t.lage(pg)["t"]}
    p(op["radio"] < 0.5 and op["clock"] >= 0.7 and op["batt"] >= 0.7, "nach 3 s blasser, Uhr und Akku bleiben lesbar (%s)" % op)
    pg.touchscreen.tap(330, 200); pg.wait_for_timeout(800)
    op = {x[0]: x[5] for x in t.lage(pg)["t"]}
    p(op["radio"] == 1 and pg.evaluate("() => document.body.classList.contains('lvc-show')"), "Tipp aufs Bild: Tasten wieder hell, ✕ erscheint wie bisher")
    pg.touchscreen.tap(330, 200); pg.wait_for_timeout(300)
    p(not pg.evaluate("() => document.body.classList.contains('lvc-show')"), "nochmals tippen: ✕ weg wie bisher")
    # Richtung 180° gedreht
    t.dreh(pg, 844, 390, (0, 47, 21, 47), -90)
    L = t.lage(pg)
    p(L["st"]["geo"]["nr"] and not L["st"]["geo"]["nl"], "andere Drehung: Aussparung rechts erkannt")
    t.frei(L, "iPhone quer, Aussparung rechts")
    mitte = [x for x in L["t"] if x[1] > 780 and x[2] < 276 and x[4] > 114]
    p(not mitte, "in der Aussparung liegt keine Taste %s" % mitte)
    t.bild(pg, "quer_rechts")
    # 6 Anzeigen + 3: die Seite mit der Aussparung hat 2 Plätze, der Rest rückt auf die freie Seite
    pg.evaluate("() => { ['temp', 'prot', 'alarm'].forEach(k => mwStreifen.add(k)); }")
    a = t.lage(pg); t.frei(a, "6 Tasten, Aussparung rechts")
    t.dreh(pg, 844, 390, (0, 47, 21, 47), 90)
    b = t.lage(pg); t.frei(b, "6 Tasten, Aussparung links")
    p(set(ks(a)) >= {"clock", "batt", "radio", "temp", "prot", "alarm"} and set(ks(a)) - {"+"} == set(ks(b)) - {"+"}, "gedreht: alle Tasten noch da (%s / %s)" % (ks(a), ks(b)))
    p(sum(seite_von(b, k) == "l" for k in ks(b)) == 2, "neben der Aussparung 2 Plätze, der Rest auf der freien Seite")
    t.bild(pg, "quer_viele")
    pg.evaluate("() => mwStreifen.add('cpu')")
    vor = len(t.lage(pg)["st"]["L"]["a"]) + len(t.lage(pg)["st"]["L"]["b"])
    pg.evaluate("() => mwStreifen.add('siren')"); L = t.lage(pg)
    p(len(L["st"]["L"]["a"]) + len(L["st"]["L"]["b"]) == vor == 7 and "Kein Platz" in pg.evaluate("() => (document.getElementById('toast') || {}).textContent || ''"), "alles voll: Meldung statt still weglassen (%d Tasten)" % vor)
    t.frei(L, "voll belegt")
    # Stick links, Mover-Stick
    pg.evaluate("() => document.getElementById('vo-side').click()"); pg.wait_for_timeout(1200)
    t.frei(t.lage(pg), "Stick links (⇆)")
    pg.evaluate("() => { localStorage.setItem('mw-mover-show', '1'); window.__mehr = j => { j.state.mover = {avail: true, l: 0, r: 0, msg: ''}; }; }"); pg.wait_for_timeout(1800)
    L = t.lage(pg)
    p(any(h[0].startswith("#vo-mctl .stick") for h in L["h"]) and any(h[0].startswith("#vo-mv") for h in L["h"]), "Mover-Stick und 🚜 sind da")
    t.frei(L, "mit Mover-Stick")
    pg.evaluate("() => { window.__mehr = null; localStorage.removeItem('mw-mover-show'); document.getElementById('vo-side').click(); mwLupe.open('button'); }"); pg.wait_for_timeout(700)
    L = t.lage(pg); t.frei(L, "Lupe offen")
    p(pg.evaluate("() => { const o = document.getElementById('lupe-ov').getBoundingClientRect(); return [...document.querySelectorAll('#ss .ss-t')].every(e => { const r = e.getBoundingClientRect(); return !r.width || r.right <= o.left + 1 || r.left >= o.right - 1; }); }"), "die Lupe hat das ganze Bild für sich")
    pg.evaluate("() => mwLupe.close()")
    t.voll(pg, False)
    p("viewport-fit" not in pg.evaluate(mv) and not pg.evaluate("() => document.getElementById('ss').getClientRects().length"), "Vollbild aus: Seite wie vorher, keine Tasten")
    ctx.close()


def ordnen(t):
    p = t.pruef
    ctx, pg = t.seite(844, 390, rand=(0, 47, 21, 47), winkel=90, vor="window.__halt = ['/api/audio', '/api/quick', '/api/relay', '/api/set', '/api/light'];",
                      sp=json.dumps({"v": 1, "a": ["clock", "batt"], "b": ["radio", "qs:marks", "siren"]}))
    t.voll(pg); n = len(t.posts(pg))
    for k in ("radio", "qs:marks", "siren", "clock"):
        t.lang(pg, k)
        ok = pg.evaluate("() => mwStreifen.state().edit") and not t.fenster(pg) and len(t.posts(pg)) == n
        p(ok, "lange drücken auf %s: Bearbeiten, nichts geschaltet" % k)
        if k == "radio":
            x = pg.evaluate("() => [...document.querySelectorAll('#ss .ss-x')].filter(e => e.getClientRects().length).map(e => { const r = e.getBoundingClientRect(); return Math.min(r.width, r.height); })")
            p(len(x) == 5 and min(x) >= 44, "✕ an jeder Taste, Tippfläche 44 (%s)" % x)
            t.bild(pg, "bearbeiten")
            t.tipp(pg, "qs:marks"); t.tipp(pg, "radio")
            p(len(t.posts(pg)) == n and not t.fenster(pg), "im Bearbeiten schaltet ein Tipp nichts")
        pg.touchscreen.tap(330, 200); pg.wait_for_timeout(300)
        p(not pg.evaluate("() => mwStreifen.state().edit"), "Tipp ins Bild beendet das Bearbeiten")
    # in einem Zug: lange drücken, dann ziehen (Radio unter die Sirene)
    ziel = t.mitte(pg, "siren"); t.lang(pg, "radio", nach=ziel)
    L = t.lage(pg)["st"]["L"]
    p(L["b"] == ["qs:marks", "siren", "radio"] and len(t.posts(pg)) == n, "lange drücken und ziehen: neu geordnet (%s)" % L["b"])
    ziel = t.mitte(pg, "batt"); t.lang(pg, "clock", ms=60, nach=ziel)
    p(t.lage(pg)["st"]["L"]["a"] == ["batt", "clock"], "im Bearbeiten sofort ziehen: Uhr unter den Akku")
    pg.evaluate("() => document.getElementById('ss-ok').click()")
    p(not pg.evaluate("() => mwStreifen.state().edit"), "«Fertig» beendet")
    pg.reload(wait_until="domcontentloaded"); pg.wait_for_function("() => window.mwStreifen && window.MAINJ !== 0 && document.getElementById('video').naturalWidth > 0", timeout=60000)
    t.dreh(pg, 844, 390, (0, 47, 21, 47), 90); t.voll(pg)
    p(t.lage(pg)["st"]["L"] == {"a": ["batt", "clock"], "b": ["qs:marks", "siren", "radio"]}, "nach dem Neuladen gleich (auf diesem Gerät gemerkt)")
    # alles löschen
    t.lang(pg, "siren")
    for _ in range(5):
        r = pg.evaluate("() => { const e = [...document.querySelectorAll('#ss .ss-x')].filter(e => e.getClientRects().length)[0], r = e.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }")
        pg.touchscreen.tap(*r); pg.wait_for_timeout(300)
    L = t.lage(pg)
    p(L["st"]["L"] == {"a": [], "b": []} and len(t.posts(pg)) == 0, "✕ nimmt jede Taste weg, auch die letzte (%s %s)" % (L["st"]["L"], t.posts(pg)))
    pg.touchscreen.tap(330, 200); pg.wait_for_timeout(200)
    pg.evaluate("() => { if (document.body.classList.contains('lvc-show')) document.getElementById('video').click(); }")
    pg.wait_for_timeout(5200)
    plus = "() => { const e = document.querySelector('#ss .ss-add'); return e && !e.hidden ? +getComputedStyle(e).opacity : 0; }"
    p(pg.evaluate(plus) < 0.05, "alles gelöscht: der Streifen ist ganz schwarz")
    t.bild(pg, "leer")
    pg.touchscreen.tap(*[806, 322]); pg.wait_for_timeout(250)
    p(not t.fenster(pg), "ein Tipp auf den Platz des versteckten ＋ öffnet nichts, er zeigt es nur")
    pg.wait_for_timeout(300); a = pg.evaluate(plus); pg.wait_for_timeout(2300); b = pg.evaluate(plus); pg.wait_for_timeout(2700); c = pg.evaluate(plus)
    p(a > 0.3 and b > 0.3 and c < 0.05, "ein Tipp zeigt ＋ für 4 s (%.2f / %.2f / %.2f)" % (a, b, c))
    pg.touchscreen.tap(330, 200); pg.wait_for_timeout(400); t.tipp(pg, "+")
    F = t.fenster(pg)
    p(F and F["vo"] and "Uhrzeit" in F["text"] and "Sirene" in F["text"], "＋ öffnet die Auswahl, das Vollbild bleibt %s" % ("" if F and "Sirene" in F["text"] else F))
    t.bild(pg, "auswahl")
    for k in ("clock", "radio"):
        pg.locator('.ss-win .ss-l[data-k="%s"]' % k).click()
    t.zu(pg)
    p(t.lage(pg)["st"]["L"] == {"a": ["clock"], "b": ["radio"]}, "aus der Auswahl zurückgeholt")
    for kaputt in ("{", '"x"', '{"a": 5, "b": [1, "<img>", "clock", "clock"]}'):
        pg.evaluate("(x) => { localStorage.setItem('mw-vo-leisten', x); setVideoOnly(false); }", kaputt); pg.wait_for_timeout(200); t.voll(pg)
        L = t.lage(pg)["st"]["L"]
        p(L == ({"a": [], "b": ["clock"]} if "img" in kaputt else {"a": ["clock", "batt"], "b": ["radio"]}), "kaputter Speicher %s: läuft weiter (%s)" % (kaputt[:12], L))
    ctx.close()


def fenster(t):
    p = t.pruef
    ctx, pg = t.seite(844, 390, rand=(0, 47, 21, 47), winkel=90, vor="window.__halt = ['/api/audio', '/api/relay', '/api/set'];", sp=json.dumps({"a": ["clock", "batt"], "b": ["temp", "prot", "alarm", "cpu", "radio"]}))
    t.voll(pg)
    soll = {"clock": ["Nächster Wecker", "Datum"], "batt": ["78 %", "9", "6.1 W"], "temp": ["4.2 °C", "leicht bewölkt", "31 km/h"], "prot": ["Zustand"], "alarm": ["Person", "12 s"], "cpu": ["61.3 °C", "42 %"]}
    for k in ALLE:
        t.tipp(pg, k); F = t.fenster(pg)
        ok = F and all(x in F["text"] for x in soll[k]) and F["vo"] and F["b"] <= 384 and F["h"] < F["H"] and F["t"] >= 0 and F["x"] >= 44
        p(ok, "%s antippen: kleines Fenster mit Einzelheiten, Vollbild bleibt %s" % (k, "" if ok else F))
        if k == "batt":
            t.bild(pg, "fenster_akku")
        pg.keyboard.press("Escape"); pg.wait_for_timeout(400)
        p(not t.fenster(pg) and pg.evaluate("() => document.body.classList.contains('videoonly')"), "%s: Esc schliesst nur das Fenster" % k)
    t.tipp(pg, "radio"); pg.wait_for_timeout(500)
    F = t.fenster(pg)
    p(F and "Testsender" in F["text"] and "Lautstärke" in F["text"] and "Radio ein" in F["text"] and not t.posts(pg, "/api/radio"), "Radio antippen: Fenster mit Sender, Lautstärke, ein / aus – schaltet noch nichts")
    t.bild(pg, "fenster_radio")
    pg.locator('#ss-ra-list [data-id="b"]').click(); pg.wait_for_timeout(300)
    pg.evaluate("() => { const v = document.getElementById('ss-ra-vol'); v.value = 25; v.dispatchEvent(new Event('input')); v.dispatchEvent(new Event('change')); }"); pg.wait_for_timeout(300)
    P = [x[1] for x in t.posts(pg, "/api/radio")]
    p([(x.get("action"), x.get("id"), x.get("v")) for x in P] == [("play", "b", None), ("volume", None, 25)], "Sender wählen und Lautstärke gehen über /api/radio (%s)" % P)
    p("Radio aus" in t.fenster(pg)["text"], "der Knopf heisst jetzt «Radio aus»")
    t.zu(pg); p(pg.evaluate("() => document.querySelector('#ss .ss-t[data-k=radio]').classList.contains('on')"), "Radio-Taste leuchtet")
    t.tipp(pg, "radio"); pg.wait_for_timeout(400); pg.locator("#ss-ra-on").click(); pg.wait_for_timeout(300); t.zu(pg); t.lage(pg)
    p(not pg.evaluate("() => document.querySelector('#ss .ss-t[data-k=radio]').classList.contains('on')"), "ausgeschaltet: Taste dunkel")
    ctx.close()


def heikel(t):
    p = t.pruef
    ctx, pg = t.seite(844, 390, rand=(0, 47, 21, 47), winkel=90, vor="window.__halt = ['/api/audio', '/api/relay', '/api/set', '/api/protect'];",
                      sp=json.dumps({"a": ["pr:off", "clock"], "b": ["siren", "qs:rel0", "qs:marks", "qs:mask", "talk"]}))
    t.voll(pg)
    for k, pfad, frage in (("siren", "/api/audio", "Sirene jetzt auslösen?"), ("qs:rel0", "/api/relay", "«Lampe» schalten?"), ("pr:off", "/api/protect", "Schutz: Aus")):
        t.tipp(pg, k); F = t.fenster(pg)
        p(F and frage in F["text"] and (k != "pr:off" or "Schutz wirklich ausschalten?" in F["text"]) and not t.posts(pg, pfad), "%s fragt zuerst: «%s»" % (k, frage))
        if k == "pr:off":
            t.bild(pg, "nachfrage")
        pg.locator("#ss-nein").click(); pg.wait_for_timeout(400)
        p(not t.posts(pg, pfad), "%s: Abbrechen schaltet nichts" % k)
        t.tipp(pg, k); pg.locator("#ss-ja").click(); pg.wait_for_timeout(800)
        p(len(t.posts(pg, pfad)) == 1, "%s: Ja schaltet einmal (%s)" % (k, t.posts(pg, pfad)))
    p("Schutz aus" in pg.evaluate("() => document.getElementById('toast').textContent"), "Meldung danach: Schutz aus")
    pg.evaluate("() => { window.__mehr = j => { j.state.protect = Object.assign({}, j.state.protect, {pin: true}); }; }"); pg.wait_for_timeout(1500)
    t.tipp(pg, "pr:off"); pg.locator("#ss-ja").click(); pg.wait_for_timeout(700)
    p(pg.locator("#fv-pin").count() == 1 and len(t.posts(pg, "/api/protect")) == 1, "mit PIN: nach der Nachfrage die PIN, vorher nichts geschaltet")
    pg.keyboard.press("Escape"); pg.wait_for_timeout(200)
    p(pg.locator("#fv-pin").count() == 0 and pg.evaluate("() => document.body.classList.contains('videoonly')"), "Esc schliesst die PIN, das Vollbild bleibt")
    n = len(t.posts(pg, "/api/set")); t.tipp(pg, "qs:marks")
    p(len(t.posts(pg, "/api/set")) == n + 1 and not t.fenster(pg), "ein gewöhnlicher Schalter schaltet sofort")
    pg.evaluate("() => { window.__siren = true; window.__mehr = j => { j.cfg.detection_on = false; }; }"); pg.wait_for_timeout(1800)
    a = len(t.posts(pg, "/api/audio")); t.tipp(pg, "siren")
    p([x[1]["action"] for x in t.posts(pg, "/api/audio")[a:]] == ["stop"], "die Sirene läuft: ein Tipp stoppt sie ohne Nachfrage")
    n = len(t.posts(pg, "/api/set")); t.lage(pg); na = pg.evaluate("() => document.querySelector('#ss .ss-t[data-k=\"qs:mask\"]').classList.contains('na')"); t.tipp(pg, "qs:mask")
    p(na and len(t.posts(pg, "/api/set")) == n and "Erkennung ist aus" in pg.evaluate("() => document.getElementById('toast').textContent"), "nicht verfügbar: grau an seinem Platz, Antippen sagt warum")
    t.tipp(pg, "talk"); F = t.fenster(pg)
    p(F and pg.locator(".ss-talk").count() == 1, "Sprechen: Fenster mit dem Halte-Knopf (lange drücken bleibt frei fürs Ordnen)")
    t.zu(pg); ctx.close()


def lagen(t):
    p = t.pruef
    for name, w, h, rand, wk, modus in (("handy_hoch", 390, 844, (47, 0, 34, 0), 0, "row"), ("ipad_quer", 1180, 820, None, None, "row"), ("ipad_hoch", 820, 1180, None, None, "row"),
                                        ("pc", 1600, 900, None, None, "over"), ("pc_breit", 1700, 800, None, None, "side"), ("handy_16_9", 667, 375, None, None, "over")):
        ctx, pg = t.seite(w, h, handy=not name.startswith("pc"), rand=rand, winkel=wk, sp=json.dumps({"a": ["clock", "batt", "temp"], "b": ["radio", "qs:marks", "prot"]}))
        t.voll(pg); L = t.lage(pg)
        p(L["st"]["geo"]["mode"] == modus, "%s: Lage «%s» (%s)" % (name, modus, L["st"]["geo"]["mode"]))
        p(not L["st"]["rest"] and len(L["t"]) >= 6, "%s: alle Tasten haben Platz" % name)
        t.frei(L, name, modus != "over")
        t.bild(pg, name)
        if name == "pc":
            x, y = t.mitte(pg, "radio"); pg.mouse.click(x, y, button="right"); pg.wait_for_timeout(200)
            p(pg.evaluate("() => mwStreifen.state().edit") and not t.fenster(pg), "PC: rechte Maustaste = Bearbeiten")
            pg.keyboard.press("Escape"); pg.wait_for_timeout(200)
            p(not pg.evaluate("() => mwStreifen.state().edit") and pg.evaluate("() => document.body.classList.contains('videoonly')"), "PC: Esc beendet zuerst das Bearbeiten")
            pg.mouse.dblclick(500, 450); pg.wait_for_timeout(500)
            p(not pg.evaluate("() => document.body.classList.contains('videoonly')"), "PC: Doppelklick aufs Bild beendet das Vollbild wie bisher")
        if name == "handy_16_9":
            pg.evaluate("() => mwLupe.open('button')"); pg.wait_for_timeout(500)
            p(not pg.evaluate("() => document.getElementById('ss').getClientRects().length"), "ohne Streifen: während der Lupe ist das Bild frei")
        ctx.close()
    # Simulation an: Streifen oben, ◎ / ⇆ / 🚜 weg
    ctx, pg = t.seite(1180, 820)
    t.voll(pg); pg.evaluate("() => { document.body.classList.add('sim-on'); if (!document.querySelector('.mwsimbar')) { const b = document.createElement('div'); b.className = 'mwsimbar'; b.textContent = 'Simulation'; b.style.height = '26px'; document.body.prepend(b); } }")
    L = t.lage(pg); y = {x[0]: x[2] for x in L["t"]}
    p(y["clock"] < 100 and y["radio"] > 600, "Simulation an: Uhr und Akku bleiben oben, unter dem Simulations-Streifen (%s)" % y)
    t.frei(L, "Simulation an"); t.bild(pg, "simulation"); ctx.close()


def rollen(t, zuschauer):
    p = t.pruef
    ctx, pg = t.seite(844, 390, rand=(0, 47, 21, 47), winkel=90, user=zuschauer[0], pw=zuschauer[1], sp=json.dumps({"a": ["clock", "pr:off"], "b": ["radio"]}))
    pg.wait_for_function("() => document.body.classList.contains('role-view')", timeout=20000)
    pg.evaluate("() => { window.__radio.may = false; }"); t.voll(pg); t.lage(pg); t.tipp(pg, "+")
    ke = pg.evaluate("() => [...document.querySelectorAll('.ss-win .ss-l')].map(e => e.dataset.k)")
    p(set(ALLE + ["radio"]) <= set(ke) and not any(k.startswith(("qs:", "pr:")) or k == "siren" for k in ke), "«Nur ansehen»: Auswahl ohne Schalter (%s)" % ke)
    t.zu(pg); t.tipp(pg, "radio"); pg.wait_for_timeout(500)
    p(pg.evaluate("() => document.getElementById('ss-ra-on').disabled && document.getElementById('ss-ra-vol').disabled"), "«Nur ansehen»: Radio-Fenster zeigt, schaltet nicht")
    t.zu(pg); r = pg.evaluate("async () => (await fetch('/api/voll/wetter')).status")
    p(r == 200, "Wetter-Anzeige auch für Zuschauer (%s)" % r)
    t.tipp(pg, "pr:off"); pg.locator("#ss-ja").click(); pg.wait_for_timeout(1200)
    p("⚠" in pg.evaluate("() => document.getElementById('toast').textContent"), "eine alte Schalter-Taste: der Server lehnt ab, die Seite sagt es")
    ctx.close()


def sprachen(t):
    p = t.pruef
    for lang in ("fr", "it", "rm", "en", "de"):
        stil = "apple" if lang in ("fr", "en") else "classic"
        ctx, pg = t.seite(844, 390, rand=None, sp=json.dumps({"a": ["clock", "prot"], "b": ["alarm", "cpu", "radio", "batt"]}))
        pg.evaluate("async x => { await fetch('/api/ui', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({set: x})}); }", {"mw-lang": lang, "mw-stil": stil})
        pg.reload(wait_until="domcontentloaded")
        pg.wait_for_function("() => window.mwStreifen && document.getElementById('video').naturalWidth > 0 && typeof MAINJ !== 'undefined' && MAINJ && MAINJ.state", timeout=60000)
        t.dreh(pg, 844, 390, (0, 47, 21, 47), 90); t.voll(pg)
        p(pg.evaluate("() => document.documentElement.classList.contains('mw-apple')") == (stil == "apple"), "Stil %s" % stil)
        t.frei(t.lage(pg), "Sprache %s, Stil %s" % (lang, stil)); t.bild(pg, "sprache_" + lang); t.tipp(pg, "+"); F = t.fenster(pg)
        soll = {"de": "Pi-Wärme und CPU", "fr": "Chaleur du Pi et CPU", "it": "Calore del Pi e CPU", "rm": "Chalur dal Pi e CPU", "en": "Pi heat and CPU"}[lang]
        p(F and soll in F["text"] and F["vo"], "Auswahl auf %s" % lang)
        ctx.close()


def main():
    ap = argparse.ArgumentParser(description="Seitenstreifen im Vollbild")
    ap.add_argument("--datei", default="")
    ap.add_argument("--port", type=int, default=5177)
    ap.add_argument("--bilder", default="", help="Ordner für Bildschirmfotos (seitenstreifen_*.png)")
    ap.add_argument("--nur", default="", help="nur diese Teile, z. B. quer,ordnen")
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
    tmp = tempfile.mkdtemp(prefix="mw_streifen_")
    cfg = os.path.join(tmp, "mw"); os.makedirs(cfg)
    st = {"source": "demo", "sim_on": False, "sim_url": "http://127.0.0.1:9", "sim_auto": False, "sim_autostart": False, "sim_autostart_v2": False,
          "sim_autoupd": False, "update_url": "", "lang": "de", "desktop_notice": False, "setup_done": True, "https_extra": False, "ui_simple": False, "tours_auto": False}
    with open(os.path.join(cfg, "motionwatch_settings.json"), "w") as f:
        json.dump({"cfg": st}, f)
    logf = open(os.path.join(tmp, "log.txt"), "w")
    pr = subprocess.Popen([sys.executable, datei, "--headless", "--demo", "--port", str(a.port), "--bind", "127.0.0.1", "--config", cfg,
                           "--web-password", PASSWORT], stdout=logf, stderr=subprocess.STDOUT, cwd=tmp)
    base = "http://127.0.0.1:%d" % a.port
    fehler = []

    def pruef(ok, text):
        print(("  ok    " if ok else "  FEHLER ") + text, flush=True)
        if not ok:
            fehler.append(text)

    try:
        op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        for _i in range(240):
            if pr.poll() is not None:
                sys.exit("MoveEye hat sich beendet:\n" + open(os.path.join(tmp, "log.txt"), errors="replace").read()[-3000:])
            try:
                op.open(base + "/manifest.webmanifest", timeout=2); break
            except Exception:
                time.sleep(1)
        auth = urllib.request.HTTPPasswordMgrWithDefaultRealm(); auth.add_password(None, base, "admin", PASSWORT)
        opa = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPBasicAuthHandler(auth))
        zu = ("zuschauer", "Zu-" + base64.b16encode(os.urandom(5)).decode().lower())
        r = json.loads(opa.open(urllib.request.Request(base + "/api/users", data=json.dumps({"action": "add", "name": zu[0], "password": zu[1], "role": "view", "lang": "de"}).encode(),
                                                       method="POST", headers={"Content-Type": "application/json"}), timeout=20).read().decode())
        pruef(r.get("ok"), "Zuschauer angelegt %s" % ("" if r.get("ok") else r))
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])
            t = T(br, base, a, pruef)
            for name, fn in (("quer", quer), ("ordnen", ordnen), ("fenster", fenster), ("heikel", heikel), ("lagen", lagen), ("rollen", lambda x: rollen(x, zu)), ("sprachen", sprachen)):
                if a.nur and name not in a.nur.split(","):
                    continue
                print("== " + name, flush=True)
                try:
                    fn(t)
                except Exception as e:
                    pruef(False, "%s: abgebrochen: %s" % (name, str(e)[:400]))
                pruef(not t.jsf, "%s: keine JavaScript-Fehler %s" % (name, t.jsf[:3])); t.jsf = []
            br.close()
        if pr.poll() is not None:
            fehler.append("MoveEye ist während des Tests abgestürzt")
    finally:
        pr.terminate()
        try:
            pr.wait(15)
        except subprocess.TimeoutExpired:
            pr.kill()
        logf.close()
        log = open(os.path.join(tmp, "log.txt"), errors="replace").read()
        if "Traceback (most recent call last)" in log:
            print(log[-3000:])
        shutil.rmtree(tmp, ignore_errors=True)
    print("Seitenstreifen-Test " + ("OK" if not fehler else "FEHLGESCHLAGEN (%d)" % len(fehler)))
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main())
