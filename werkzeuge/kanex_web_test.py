#!/usr/bin/env python3
"""Test «Kanex steuert MoveEye», Weg der Webseite (Teil 639zzzzzzzzxt, Freigabe moveeye-14, Besitzer 31.12.2026).

Startet MoveEye ohne Fenster mit der Demo (eigener Ordner, freier Port). Der Controller ist nachgestellt (navigator.getGamepads); Lampe, Wärmebild,
Lautsprecher und Kopf sind in der Antwort von /api/state nachgestellt. Geprüft wird mit Playwright:
  1. RUHE: nie ein Druck, bevor die Ruhelage gemessen ist – auch mit dem rechten Stick auf B6 / B7 (je 0.50, Menu = B17, wie am Laptop beobachtet) und mit gehaltener Taste
  2. TASTEN auf der Live-Seite: Kopf, Kopf fein, Foto, Mitte, Folgen, Video, Zoom; Graues löst nichts aus und sagt warum
  3. RAD: 8 Felder, Zeigen + Loslassen, ohne Richtung passiert nichts; danach dreht der Kopf erst, wenn der Stick in der Mitte war
  4. BELEGUNGSBILD: Menu lang, gedrückte Tasten leuchten, ×; Handy hoch / quer, iPad: ganz im Bild, nichts läuft über
  5. WELCHER CONTROLLER: der PS5-Controller behält seine Belegung, die neue ist wählbar und gemerkt; SpaceMouse nie; Spiel und «An PS5» = wie bisher; Controller-Ansicht (538)
  6. MENÜS: Menu öffnet und schliesst, wählen, A, B, Reiter, rollen, Regler, Rahmen-Seiten; Not-Halt der Servos ist erreichbar
  8. NOT-AUS (Nr. moveeye-15): Menu + B zusammen 1 s, in jeder Lage; kürzer, allein oder in einem Spiel nicht; lösen geht mit dem Controller nie
  7. SCHUTZ: jede Seite des Menüs, jeder Knopf, den der Controller drücken kann, wird gedrückt: keine Anfrage ändert Schutz, Alarm oder Sirene, der Stand bleibt gleich;
     auch ein Knopf, der dem Rahmen entgeht, wird am Klick-Weg und im Server aufgehalten; «Neustart» nur mit Rückfrage

  python3 werkzeuge/kanex_web_test.py [--datei X.py] [--bilder ORDNER] [--port N]
"""
import argparse
import base64
import glob
import json
import os
import re
import shutil
import sys
import tempfile
import urllib.error
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import durchklicken as DK  # noqa: E402

FEHLER = []
# unabhängig von der Tabelle im Programm: was der Controller nie senden darf
BOESE = re.compile(r"^/api/(arm|protect|night|nachtstart|mode|camping|audio|schedule|zones|weit/zones|transport|fleet|pushpause|campause|zentral|simintern|notify_test|walktest|storm_test|factory|lock|"
                   r"users|password|settings/import|rec/delete|relay|wake|rest|alarmlabel|simprofile|testversion|update|tunnel|guest)$")
BOESE_KEY = re.compile(r"alarm|siren|armed|protect|deter|tamper|notify|escal|presence|camping|detection_on|sim_on|push", re.I)
PAD = """window.__p=[];Object.defineProperty(navigator,'getGamepads',{value:()=>window.__p});
window.padNeu=(id,o)=>{o=o||{};const g={connected:true,index:o.index||0,id:id,mapping:o.mapping==null?'standard':o.mapping,axes:[0,0,0,0],buttons:Array.from({length:18},()=>({pressed:false,value:0}))};
 if(o.quer){g.buttons[6]={pressed:true,value:.5};g.buttons[7]={pressed:true,value:.5};g.axes=[0,0]}window.__p[g.index]=g;return 1};
window.padWeg=()=>{window.__p=[]};window.taste=(i,v,n)=>{window.__p[n||0].buttons[i]={pressed:!!v,value:+v}};window.achse=(i,v,n)=>{window.__p[n||0].axes[i]=v};"""
KANEX, PS5 = "Gamepad (Vendor: 0ec2 Product: 1140)", "DualSense Wireless Controller (STANDARD GAMEPAD Vendor: 054c Product: 0ce6)"
A, B, X, Y, L1, R1, L2, R2, START = 0, 1, 2, 3, 4, 5, 6, 7, 9


def ok(c, was):
    print(("  ok    " if c else "  FEHLER ") + was, flush=True)
    if not c:
        FEHLER.append(was)
    return c


def holen(base, pfad, daten=None, kopf=None):
    h = {"Content-Type": "application/json", "Authorization": "Basic " + base64.b64encode(("admin:" + DK.PASSWORT).encode()).decode()}
    r = urllib.request.Request(base + pfad, data=None if daten is None else json.dumps(daten).encode(), headers=dict(h, **(kopf or {})))
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(r, timeout=20) as a:
            return a.status, json.loads(a.read() or b"{}")
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


class Seite:
    """eine Seite mit nachgestelltem Controller; posts = was sie senden wollte (nichts davon kommt am Server an, ausser echt=True)"""

    def __init__(self, br, base, w=390, h=844, voll=True, echt=False):
        self.base, self.posts, self.js, self.dialoge, self.voll, self.zusatz, self.ohne = base, [], [], [], voll, {}, False
        self.c = br.new_context(viewport={"width": w, "height": h}, screen={"width": w, "height": h}, has_touch=True, locale="de-CH", http_credentials={"username": "admin", "password": DK.PASSWORT})
        self.c.add_init_script(PAD + "try{localStorage.setItem('mw-lang','de');localStorage.setItem('mw-tours-seen','[\"live\",\"protect\",\"history\",\"settings\",\"sim\",\"more\",\"cams\",\"tools\"]')}catch(e){}")
        p = self.p = self.c.new_page(); p.on("pageerror", lambda e: self.js.append(str(e)[:300]))
        p.on("dialog", lambda d: (self.dialoge.append(d.message), d.dismiss()))
        if voll:
            p.route(re.compile(r"/api/state(\?|$)"), self._state)
            p.route(re.compile(r"/api/radio\?on=1"), lambda r: r.fulfill(json={"ok": True, "on": False}))
        if not echt:
            p.route("**/api/**", self._post)

    def _state(self, r):
        a = r.fetch(); j = a.json(); s = j.setdefault("state", {}); s.setdefault("audio", {}).update(spk=True)
        s["light_cfg"] = dict(s.get("light_cfg") or {}, white_out="relay", ir_out=""); j.setdefault("cfg", {})["thermal_source"] = "" if self.ohne else "demo"
        s.update({"servo_backend": "pca9685"}, **self.zusatz); r.fulfill(response=a, json=j)

    def _post(self, r):
        if r.request.method != "POST":
            return r.fallback()
        try:
            d = json.loads(r.request.post_data or "{}")
        except ValueError:
            d = {}
        self.posts.append((r.request.url[len(self.base):].split("?")[0], d if isinstance(d, dict) else {}, r.request.headers.get("x-mw-pad")))
        r.fulfill(json={"ok": True})

    def geh(self, u="/", warte=1500):
        self.p.goto("about:blank"); self.p.goto(self.base + u, wait_until="domcontentloaded"); self.bereit(warte)

    def bereit(self, warte=1500):
        self.p.wait_for_function("() => window.MWKNX && !document.documentElement.classList.contains('mw-bau')", timeout=40000); self.p.wait_for_timeout(warte)

    def js_(self, x, *a):
        return self.p.evaluate(x, *a)

    def stand(self):
        return self.js_("() => MWKNX.stand()")

    def taste(self, i, ms=110, n=0):
        self.js_("([i,n,ms]) => { taste(i,1,n); setTimeout(() => { if (window.__p[n]) taste(i,0,n) }, ms) }", [i, n, ms]); self.p.wait_for_timeout(ms + 130)      # (loslassen in der Seite: sie kann dabei wechseln)

    def stick(self, x, y, i=0):
        self.js_("([x,y,i]) => { achse(i,x); achse(i+1,y) }", [x, y, i])

    def pad(self, name=KANEX, warte=550, **o):
        self.js_("([n,o]) => { padNeu(n,o) }", [name, o]); self.p.wait_for_timeout(warte)

    def weg(self, pfad, key=None):
        return [d for u, d, _ in self.posts if u == pfad and (key is None or d.get("action") == key or d.get("key") == key)]


def ruhe(br, base):
    print("1 Ruhe"); s = Seite(br, base); s.geh(); s.p.wait_for_function("() => typeof QSJ !== 'undefined' && !!QSJ", timeout=20000); s.p.wait_for_timeout(800); s.posts.clear()
    s.pad("Gamepad", quer=True, mapping=""); s.p.wait_for_timeout(1800); st = s.stand()
    ok(st["da"] and st["l"] == [0, 0] and st["r"] == [0, 0] and not st["b"] and st["trig"] is False, "rechter Stick auf B6 / B7 (je 0.50): in Ruhe nichts gedrückt, nichts ausgelenkt %s" % st)
    ok(not [u for u, d, _ in s.posts if u in ("/api/stick", "/api/quick", "/api/move", "/api/lupe")], "und nichts gesendet"); s.posts.clear()
    s.js_("() => taste(6,.98)"); s.p.wait_for_timeout(500); d = s.weg("/api/stick"); ok(d and 0.15 < d[-1]["x"] <= 0.26 and abs(d[-1]["y"]) < .03, "B6 = rechter Stick nach rechts: Kopf fein (%s)" % (d[-1:],))
    s.js_("() => taste(6,.5)"); s.p.wait_for_timeout(300); d = s.weg("/api/stick"); ok(d[-1]["x"] == 0 == d[-1]["y"], "losgelassen: der Kopf steht"); n = len(d); s.p.wait_for_timeout(400); ok(len(s.weg("/api/stick")) == n, "und es kommt nichts mehr")
    s.taste(17, 1000); ok(s.stand()["bild"] and "meldet die Taste nicht" in s.p.inner_text("#knx-b"), "Menu = B17: lang zeigt die Belegung; L2 / R2 sind grau mit Grund"); s.taste(17, 1000); ok(not s.stand()["bild"], "nochmals lang: weg")
    # Taste beim Erscheinen gehalten, Stick ausgelenkt, Auslöser halb gezogen
    s.js_("() => padWeg()"); s.p.wait_for_timeout(200); s.posts.clear(); s.js_("([n]) => { padNeu(n); taste(0,1); taste(9,1); achse(0,.9); taste(7,.7) }", [KANEX]); s.p.wait_for_timeout(1500); st = s.stand()
    ok(not st["b"] and st["l"] == [0, 0] and not s.posts_wichtig(), "Taste, Stick und Auslöser beim Verbinden gehalten: nichts passiert %s" % st)
    s.js_("() => { taste(0,0); taste(9,0); achse(0,0); taste(7,0) }"); s.p.wait_for_timeout(300); ok(not s.posts_wichtig(), "auch nicht beim Loslassen"); s.taste(A); ok(len(s.weg("/api/quick", "photo")) == 1, "danach gilt die Taste")
    s.js_("() => achse(0,.05)"); s.p.wait_for_timeout(400); ok(not s.weg("/api/stick"), "kleine Abweichung in der Mitte: Totzone"); fertig(s)


def fertig(s):
    ok(not s.js, "keine JavaScript-Fehler %s" % s.js[:3])
    s.p.unroute_all(behavior="ignoreErrors"); s.c.close()          # eine Abfrage kann noch unterwegs sein: sie zählt nicht mehr


Seite.posts_wichtig = lambda self: [x for x in self.posts if x[0] in ("/api/stick", "/api/quick", "/api/move", "/api/light", "/api/follow", "/api/radio", "/api/set")]


def tasten(br, base, bild):
    print("2 Tasten"); s = Seite(br, base); s.geh(); s.p.wait_for_function("() => typeof QSJ !== 'undefined' && QSJ && QSJ.state && QSJ.state.light_cfg.white_out", timeout=20000); s.pad(); s.posts.clear()
    s.stick(.8, 0); s.p.wait_for_timeout(420); s.stick(0, 0); s.p.wait_for_timeout(200); d = s.weg("/api/stick"); ok(3 <= len(d) <= 7 and d[0]["x"] > .6 and d[-1]["x"] == 0, "linker Stick dreht den Kopf, höchstens 10 × pro Sekunde, danach Halt (%d)" % len(d))
    s.posts.clear(); s.stick(0, -1); s.p.wait_for_timeout(200); s.stick(0, 0); s.p.wait_for_timeout(150); ok(s.weg("/api/stick")[0]["y"] == 1, "Stick nach oben = Kopf nach oben")
    s.posts.clear(); s.stick(0, 1, 2); s.p.wait_for_timeout(250); s.stick(0, 0, 2); s.p.wait_for_timeout(150); ok(abs(s.weg("/api/stick")[0]["y"] + .25) < .01, "rechter Stick: fein (%s)" % s.weg("/api/stick")[0]["y"])
    for i, was, f in ((A, "A Foto", lambda: s.weg("/api/quick", "photo")), (B, "B Kopf zur Mitte", lambda: [d for d in s.weg("/api/move") if d.get("dir") == "center"]), (X, "X Folgen", lambda: s.weg("/api/follow")),
                      (Y, "Y Video", lambda: s.weg("/api/quick", "rec"))):
        s.posts.clear(); s.taste(i, 500); ok(len(f()) == 1 and len(s.posts_wichtig()) == 1, was + ": genau einmal, auch gehalten")
    v = "() => mwView3.cur()"; v0 = s.js_(v); s.posts.clear(); s.taste(R1); ok(s.js_(v) != v0, "R1 wechselt die Kamera-Ansicht (%s → %s)" % (v0, s.js_(v)))
    s.ohne = True; s.p.wait_for_function("() => !QSJ.cfg.thermal_source", timeout=15000); s.posts.clear(); s.taste(R1); ok(not s.posts_wichtig() and "nur eine Ansicht" in s.p.inner_text("body"), "R1 mit nur einer Ansicht: nichts, mit Grund")
    s.ohne = False; s.p.wait_for_function("() => !!QSJ.cfg.thermal_source", timeout=15000)
    s.js_("() => taste(7,1)"); s.p.wait_for_timeout(900); z = s.js_("() => { const v = mwLupe.state(); return [v.on, 1 / v.view[2], v.view[0], v.view[2]]; }"); s.js_("() => taste(7,0)")
    ok(z[0] and 1.8 < z[1] < 6 and abs(z[2] * 2 + z[3] - 1) < .01, "R2 zoomt heran, Mitte bleibt Mitte (×%.1f)" % z[1]); s.p.wait_for_timeout(300); z2 = s.js_("() => 1 / mwLupe.state().view[2]"); s.p.wait_for_timeout(400); ok(abs(s.js_("() => 1 / mwLupe.state().view[2]") - z2) < .01, "losgelassen: der Zoom bleibt")
    s.js_("() => taste(6,1)"); s.p.wait_for_timeout(2600); s.js_("() => taste(6,0)"); ok(not s.js_("() => mwLupe.state().on"), "L2 zoomt zurück, bei 1:1 ist die Lupe zu")

    print("3 Rad"); s.posts.clear(); s.js_("() => taste(4,1)"); s.p.wait_for_timeout(300); f = s.js_("() => [...document.querySelectorAll('#knx-r g[data-k]')].map(g => [g.dataset.k, g.getAttribute('class') || ''])")
    ok([k for k, _ in f] == ["light", "ir", "nv", "thermal", "marks", "patrol", "listen", "radio"], "8 Felder in der Reihenfolge der Tabelle"); D = dict(f); ok("na" in D["ir"] and "na" not in D["light"] and "na" not in D["radio"], "ohne Infrarot ist sein Feld grau")
    s.stick(0, -1); s.p.wait_for_timeout(250); ok(s.stand()["sel"] == "light" and not s.weg("/api/stick"), "nach oben = Licht; der Kopf bleibt dabei still"); bild(s.p, "rad_hoch")
    s.js_("() => taste(4,0)"); s.p.wait_for_timeout(200); ok(s.weg("/api/light") == [{"light": "white", "mode": "on"}] and s.js_("() => document.querySelector('#knx-r').hidden"), "loslassen: Licht an")
    s.p.wait_for_timeout(300); ok(not s.weg("/api/stick"), "Stick noch ausgelenkt: der Kopf fährt nicht los"); s.stick(0, 0); s.p.wait_for_timeout(120); s.stick(.9, 0); s.p.wait_for_timeout(200); ok(s.weg("/api/stick"), "nach der Mitte wieder"); s.stick(0, 0); s.p.wait_for_timeout(200)
    W = {"light": (0, -1), "ir": (.7, -.7), "nv": (1, 0), "thermal": (.7, .7), "marks": (0, 1), "patrol": (-.7, .7), "listen": (-1, 0), "radio": (-.7, -.7)}
    gut = {"nv": lambda: s.weg("/api/set", "nightvision"), "thermal": lambda: s.weg("/api/set", "thermal_on"), "marks": lambda: s.weg("/api/set", "show_objects"), "patrol": lambda: s.weg("/api/quick", "patrol"), "radio": lambda: s.weg("/api/radio", "toggle")}
    for k, (x, y) in W.items():
        s.posts.clear(); s.js_("() => taste(4,1)"); s.p.wait_for_timeout(100); s.stick(x, y); s.p.wait_for_timeout(120); sel = s.stand()["sel"]
        s.js_("() => { taste(4,0); achse(0,0); achse(1,0) }"); s.p.wait_for_timeout(180)
        ok(sel == k and (k not in gut or len(gut[k]()) == 1) and (k != "ir" or not s.posts_wichtig()), "Feld %s, Stick und L1 zugleich losgelassen: %s" % (k, [d for _, d, _ in s.posts_wichtig()] or "nichts (nicht da)"))
    s.posts.clear(); s.js_("() => taste(4,1)"); s.p.wait_for_timeout(100); s.stick(0, -1); s.p.wait_for_timeout(150); s.stick(0, 0); s.p.wait_for_timeout(300); s.js_("() => taste(4,0)"); s.p.wait_for_timeout(200); ok(not s.posts_wichtig(), "Stick vorher in der Mitte: nichts passiert")
    s.js_("() => { taste(4,1) }"); s.p.wait_for_timeout(100); s.stick(0, -1); s.p.wait_for_timeout(150); s.js_("() => padWeg()"); s.p.wait_for_timeout(250); ok(not s.posts_wichtig() and s.js_("() => document.querySelector('#knx-r').hidden"), "Controller weg bei offenem Rad: Rad zu, nichts passiert"); fertig(s)


MASS = """() => { const b = document.querySelector('#knx-b'), r = b.getBoundingClientRect(), x = b.querySelector('.kx').getBoundingClientRect(), t = document.elementFromPoint(x.left + 22, x.top + 22);
  return {l: r.left, t: r.top, r: r.right, u: r.bottom, w: innerWidth, h: innerHeight, x: x.width, frei: !!t && t.matches('.kx'), ueber: [...b.querySelectorAll('.kr')].filter(e => e.scrollWidth > e.clientWidth + 1 || e.getBoundingClientRect().right > r.right + 1).map(e => e.textContent),
    schrift: Math.min(...[...b.querySelectorAll('.kr span')].map(e => parseFloat(getComputedStyle(e).fontSize))), zeilen: b.querySelectorAll('.kr').length}; }"""


def belegung(br, base, bild):
    print("4 Belegungsbild")
    for n, w, h in (("hoch", 390, 844), ("quer", 844, 390), ("ipad", 1180, 820), ("ipad_hoch", 820, 1180)):
        s = Seite(br, base, w, h); s.geh(); s.pad(); s.posts.clear(); s.taste(START, 1000); m = s.js_(MASS)
        ok(m["l"] >= 0 and m["t"] >= 0 and m["r"] <= w and m["u"] <= h and m["x"] >= 44 and m["frei"] and m["zeilen"] == 12 and not m["ueber"] and m["schrift"] >= 12, "%s: ganz im Bild, × antippbar, 11 Tasten und Not-Aus, nichts läuft über %s" % (n, m if m["ueber"] or m["t"] < 0 else ""))
        ok("/settings" not in s.p.url, "lang öffnet nicht auch noch das Menü"); s.js_("() => { taste(0,1); achse(0,.9) }"); s.p.wait_for_timeout(200)
        ok(s.js_("() => [...document.querySelectorAll('#knx-b .kr.dn')].map(e => e.dataset.t).sort().join()") == "a,ls" and s.js_("() => document.querySelectorAll('#knx-b svg .dn').length") == 2, "gedrückte Tasten leuchten"); bild(s.p, "belegung_" + n)
        s.js_("() => { taste(0,0); achse(0,0) }"); s.js_("() => taste(4,1)"); s.stick(1, 0); s.p.wait_for_timeout(250); r = s.js_("() => { const r = document.querySelector('#knx-r svg').getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; }"); bild(s.p, "rad_" + n)
        ok(r[0] >= 0 and r[1] >= 0 and r[2] <= w and r[3] <= h, "das Rad ist ganz im Bild (%d px)" % (r[2] - r[0])); s.stick(0, 0); s.p.wait_for_timeout(250); s.js_("() => taste(4,0)"); s.p.wait_for_timeout(150)
        s.p.click("#knx-b .kx"); ok(not s.stand()["bild"], "× schliesst"); fertig(s)
    s = Seite(br, base)
    for L in ("fr", "it", "rm", "en"):
        s.c.add_init_script("try{localStorage.setItem('mw-lang','%s')}catch(e){}" % L); s.geh("/", 2200); s.pad(); s.taste(START, 1000); m = s.js_(MASS); t = s.p.inner_text("#knx-b"); ok(not m["ueber"] and m["t"] >= 0 and ("Foto" not in t or L == "rm" or L == "it"), "%s: %s" % (L, " · ".join(t.split("\n")[1:6])))
    fertig(s)


def welcher(br, base, bild):
    print("5 Welcher Controller"); s = Seite(br, base); s.geh(); s.pad(PS5); s.posts.clear(); s.taste(A); s.taste(START, 1000); st = s.stand(); ok(not st["da"] and not st["bild"] and not s.weg("/api/quick"), "PS5-Controller: die neue Belegung ist aus")
    ok(s.js_("""() => [['DualSense Wireless Controller Extended Gamepad',1],['Wireless Controller (STANDARD GAMEPAD Vendor: 054c Product: 09cc)',1],['054c-0ce6-Sony Interactive Entertainment DualSense',1],['Wireless Controller',1],['DUALSHOCK 4 Wireless Controller',1],
      ['Xbox Wireless Controller Extended Gamepad',0],['Gamepad',0],['Pro Controller',0]].every(([n,p]) => MWKNX.ps5({id:n}) === !!p && MWKNX.neu({id:n}) === !p)"""), "PS5 / PS4 werden erkannt, Xbox und andere nicht verwechselt")
    ok(s.js_("() => ['3Dconnexion SpaceMouse Pro (Vendor: 046d Product: c62b)','256f-c652-SpaceNavigator','Logitech G29 Driving Force Racing Wheel'].every(n => !MWKNX.neu({id:n}))"), "SpaceMouse und Lenkrad nie")
    s.js_("() => pvOpen(true)"); s.p.wait_for_timeout(900); s.js_("() => { const h = document.querySelector('#pv-help'); if (h.hidden) document.querySelector('#pv button[data-id=help]').click(); }"); s.p.wait_for_timeout(300)
    ok("Neue Tastenbelegung" in s.p.inner_text("#pv-help") and "Bilder / Ansichten tauschen" in s.p.inner_text("#pv-help"), "Hilfe der Controller-Ansicht: seine Tasten und der Schalter für die neue Belegung"); bild(s.p, "ps5_hilfe")
    s.js_("() => document.querySelector('#pv-help .knx-wahl input').click()"); s.p.wait_for_timeout(700); s.js_("() => document.querySelector('#pv-help').click()"); s.p.wait_for_timeout(500); s.posts.clear(); s.taste(A); ok(len(s.weg("/api/quick", "photo")) == 1 and not s.weg("/api/light"), "gewählt: A = Foto statt Licht, auch in der Controller-Ansicht")
    s.geh(); s.pad(PS5); s.posts.clear(); ok(s.js_("() => !document.querySelector('#pv').hidden"), "(die Controller-Ansicht ist noch offen)"); s.taste(Y); ok(len(s.weg("/api/quick", "rec")) == 1, "auf diesem Gerät gemerkt"); ok("mw-kanex" not in json.dumps(holen(base, "/api/ui")[1]), "und nur dort")
    s.js_("() => { localStorage.removeItem('mw-kanex') }"); s.geh(); s.pad(PS5); s.posts.clear(); s.taste(A); ok(len(s.weg("/api/light")) == 1 and not s.weg("/api/quick"), "ohne Wahl in der Controller-Ansicht: A = Licht wie bisher")
    s.js_("([n]) => { padNeu(n, {index: 1}) }", [KANEX]); s.p.wait_for_timeout(600); s.posts.clear(); s.taste(A, n=1); a = len(s.weg("/api/quick", "photo")), len(s.weg("/api/light")); s.posts.clear(); s.taste(A, n=0); ok(a == (1, 0) and len(s.weg("/api/light")) == 1 and not s.weg("/api/quick"), "beide zugleich: jeder mit seiner Belegung")
    s.js_("() => { window.__p[0] = null; pvOpen(false); window.__so = false; Object.defineProperty(SIMV, 'open', {configurable: true, get: () => window.__so, set: () => {}}); }"); s.p.wait_for_timeout(500); s.js_("() => { window.__so = true }"); s.p.wait_for_timeout(300); s.taste(START, 1000, n=1); ok(not s.stand()["bild"], "in der Sim-Ansicht ruht die neue Belegung"); s.posts.clear(); s.taste(A, 250, n=1); ok([d for d in s.weg("/api/sim", "pad") if d["bt"][0] == 1] and not s.weg("/api/quick"), "dort gehen die Tasten roh an den Simulator wie bisher")
    s.js_("() => { window.__so = false }"); s.p.wait_for_timeout(700); s.posts.clear(); s.taste(A, 250, n=1); ok(not s.weg("/api/sim", "pad") and len(s.weg("/api/quick", "photo")) == 1, "auf der Live-Seite nie roh an den Simulator")
    # «An PS5»: die Seite fragt den Server jede Sekunde, ob es noch läuft – auch diese Antwort ist nachgestellt, sonst schaltet sie mitten in der Prüfung ab
    an = {"mine": True}; s.p.route(re.compile(r"/api/ps5in\?"), lambda q: (lambda a: q.fulfill(response=a, json={**a.json(), "on": an["mine"], "mine": an["mine"]}))(q.fetch()))
    s.js_("() => { mwPs5.on = mwPs5.mine = true }"); s.p.wait_for_timeout(2500); s.posts.clear(); s.taste(X, n=1); ok(s.js_("() => mwPs5.on && mwPs5.mine") and not s.weg("/api/follow"), "«An PS5» läuft: die neue Belegung ruht")
    an["mine"] = False; s.p.wait_for_function("() => !mwPs5.on", timeout=15000); s.p.wait_for_timeout(400); s.posts.clear(); s.taste(X, n=1); ok(len(s.weg("/api/follow")) == 1, "«An PS5» ist zu Ende: die neue Belegung gilt wieder"); s.p.unroute_all(behavior="ignoreErrors"); fertig(s)


def zum(s, was, max_=40):
    """mit dem Stick nach unten, bis der Rahmen auf einer Zeile mit diesem Text steht"""
    for _ in range(max_):
        if was in s.js_("() => { const z = MWKNX.ziel(); return z ? (z.innerText || z.getAttribute('aria-label') || '') : ''; }"):
            return True
        s.stick(0, 1); s.p.wait_for_timeout(70); s.stick(0, 0); s.p.wait_for_timeout(70)
    return False


def stick_wert(s, sel, vorher):
    """Stick nach rechts halten, bis der Regler sich bewegt (höchstens 3 s): bei voller Last kommen 150 ms sonst zu keiner Abfrage"""
    s.stick(1, 0)
    try:
        s.p.wait_for_function("([q, v]) => document.querySelector(q).value !== v", arg=[sel, str(vorher)], timeout=3000)
    except Exception:
        pass                                                   # bleibt der Wert stehen, wird die Prüfung danach rot
    s.stick(0, 0); s.p.wait_for_timeout(150)


def menues(br, base, bild):
    print("6 Menüs"); s = Seite(br, base); s.geh(); s.pad(); s.taste(START); s.p.wait_for_url("**/settings*", timeout=15000); s.bereit(); s.pad(); st = s.stand(); ok(st["menue"], "Menu kurz öffnet das Menü (Einstellungen)")
    s.p.wait_for_timeout(400); z = s.js_("() => { const f = document.querySelector('#knx-f').getBoundingClientRect(), z = MWKNX.ziel().getBoundingClientRect(); return [document.querySelector('#knx-f').hidden, Math.abs(f.left + 3 - z.left) + Math.abs(f.top + 3 - z.top), z.top]; }"); ok(not z[0] and z[1] < 6, "ein Rahmen steht um die erste Zeile %s" % z)
    s.posts.clear(); ok(zum(s, "Kamera & Kopf"), "linker Stick wählt"); bild(s.p, "menue_hoch"); s.taste(A); s.p.wait_for_timeout(500); ok(s.js_("() => (MWSG.zeigt() || [])[0]") is not None, "A öffnet die Gruppe"); ok(zum(s, "Mehr Kamera"), "weiter zu «Mehr …»"); s.taste(A); s.p.wait_for_timeout(500)
    ok(zum(s, "Sicherheit"), "zur Zeile «Sicherheit»"); s.taste(A); s.p.wait_for_timeout(1200); ok(s.js_("() => (document.querySelector('#ms-bar > b') || {}).textContent") == "Sicherheit", "A öffnet ihre Seite"); bild(s.p, "menue_seite")
    tiefe = 0
    while "/settings" in s.p.url and tiefe < 6:
        s.taste(B); s.p.wait_for_timeout(1200); tiefe += 1
    ok(s.p.url.split("#")[0].rstrip("/") == base and tiefe == 4, "B: Schritt für Schritt zurück, zuletzt zu Live (%d Schritte)" % tiefe)

    # Not-Halt der Servos: der Kanex hat kein Select, der Weg geht über das Menü
    s.geh("/more"); s.pad(); s.stick(0, -1); s.p.wait_for_timeout(1500); s.stick(0, 0); weg = []
    for was in ("Werkzeuge",):
        s.js_("() => scrollTo(0, 0)"); w = s.js_("() => { const a = MWKNX.liste().find(e => e.matches('.subnav a') && /Werkzeuge/.test(e.textContent)); return a ? MWKNX.klick(a) : false; }"); weg.append(w)
    s.p.wait_for_url("**/tools*", timeout=15000); s.bereit(); s.pad(); ok(all(weg) and zum(s, "Geräte-Tests"), "Not-Halt: Mehr › Werkzeuge › Geräte-Tests"); s.taste(A); s.p.wait_for_timeout(700); ok(zum(s, "Servo"), "› Servos"); s.taste(A); s.p.wait_for_timeout(3000); bild(s.p, "menue_servo")
    s.posts.clear(); ok(zum(s, "Not-Aus"), "› Not-Aus"); s.taste(A); s.p.wait_for_timeout(300); ok([d["op"] for d in s.weg("/api/servo")] == ["estop"], "A löst ihn aus %s" % s.weg("/api/servo"))

    s.geh("/more"); s.pad(); s.taste(R2); s.p.wait_for_timeout(1500); u1 = s.p.url; s.bereit(); s.pad(); s.taste(L2); s.p.wait_for_timeout(1500); s.bereit(); ok("/more" not in u1 and "/more" in s.p.url, "R2 / L2 wechseln den Reiter (%s)" % u1[len(base):])
    s.pad(); y0 = s.js_("() => scrollY"); s.stick(0, 1, 2); s.p.wait_for_timeout(500); s.stick(0, 0, 2); y1 = s.js_("() => scrollY"); s.p.wait_for_timeout(200); ok(y1 > y0 + 40, "rechter Stick rollt (%d → %d)" % (y0, y1)); s.js_("() => scrollTo(0, 0)"); s.p.wait_for_timeout(300)
    ok(zum(s, "Wetter"), "Zeile Wetter"); s.taste(A); s.p.wait_for_timeout(3000); f = s.js_("() => { const z = MWKNX.ziel(), f = document.querySelector('#fx-frame iframe'); return [!!f, !!z && z.ownerDocument !== document]; }"); ok(f == [True, True], "eine Seite von «Mehr» im Rahmen: der Controller bedient sie dort"); bild(s.p, "menue_rahmen")
    s.taste(B); s.p.wait_for_timeout(900); ok(s.js_("() => !document.querySelector('.fx-win:not(.fx-out) iframe')") and "/more" in s.p.url, "B schliesst sie"); s.taste(START); s.p.wait_for_timeout(1500); ok(s.p.url.rstrip("/") == base, "Menu kurz: zurück zu Live"); s.bereit(); s.pad(); s.taste(START); s.p.wait_for_url("**/more*", timeout=15000); ok(True, "und öffnet beim nächsten Mal den letzten Reiter")

    s.geh("/settings?setting=led_bright", 2500); s.pad(); s.posts.clear(); g = s.js_("() => { const x = MWKNX.liste().find(e => e.type === 'range' && (e.closest('[data-key]') || {dataset: {}}).dataset.key === 'led_bright'); if (!x) return null; MWKNX.klick(x); return [x.value, MWKNX.stand().edit]; }")
    if ok(g and g[1], "Regler «Helligkeit der LED»: A hält ihn fest %s" % g):
        reg = "[data-key=led_bright] input[type=range]"; stick_wert(s, reg, g[0]); v = s.js_("() => document.querySelector('[data-key=led_bright] input[type=range]').value"); s.taste(A); s.p.wait_for_timeout(700); d = s.weg("/api/set", "led_bright"); ok(float(v) > float(g[0]) and d and float(d[-1]["value"]) == float(v) and not s.stand()["edit"], "Stick ändert, A behält (%s → %s)" % (g[0], v))
        v = s.js_("() => { const x = document.querySelector('[data-key=led_bright] input[type=range]'), v = x.value; MWKNX.klick(x); return v; }"); stick_wert(s, reg, v); s.taste(B); s.p.wait_for_timeout(300); ok(s.js_("() => document.querySelector('[data-key=led_bright] input[type=range]').value") == v, "B stellt zurück")
    fertig(s)
    s = Seite(br, base, 1180, 820); s.geh("/settings"); s.pad(); s.stick(1, 0); s.p.wait_for_timeout(100); s.stick(0, 0); s.p.wait_for_timeout(200); bild(s.p, "menue_ipad"); s.taste(START, 1000); ok("Wählen" in s.p.inner_text("#knx-b") and s.stand()["bild"], "Menu lang zeigt im Menü die Tasten des Menüs"); bild(s.p, "menue_belegung_ipad"); fertig(s)


def notaus(br, base, bild):
    print("8 Not-Aus"); s = Seite(br, base); s.geh(); s.p.wait_for_timeout(500); s.pad()
    an, aus = (lambda i: s.js_("(i) => taste(i,1)", i)), (lambda i: s.js_("(i) => taste(i,0)", i)); w = lambda ms: s.p.wait_for_timeout(ms); stop = lambda: [d.get("op") for d in s.weg("/api/servo")]

    def neu(u=None):
        aus(START), aus(B), aus(L1), s.stick(0, 0); w(250); s.posts.clear()
    neu(); an(START); w(1500); ok(s.stand()["bild"] and not stop(), "Menu allein lang: Belegung, kein Not-Aus"); aus(START); w(1200); ok("/settings" not in s.p.url, "und danach kein Menü")
    neu(); an(START); w(150); an(B); w(150); ok(s.js_("() => document.querySelector('#knx-b .kr[data-t=notaus]').classList.contains('dn')") and "Not-Aus" in s.p.inner_text("#knx-b"), "der Not-Aus steht auf dem Bild und leuchtet mit"); bild(s.p, "notaus_belegung"); neu(); s.js_("() => MWKNX.bild(false)")
    neu(); an(START); w(200); an(B); w(600); aus(B); w(900); ok(not stop() and not s.stand()["bild"], "Menu + B unter 1 s: kein Not-Aus, auch keine Belegung"); aus(START); w(1200); ok("/settings" not in s.p.url and not s.weg("/api/move"), "danach kein Menü, der Kopf fuhr nicht zur Mitte")
    neu(); an(START); w(200); an(B); w(1350); ok(stop() == ["estop"], "Menu + B 1 s: Not-Aus %s" % stop()); ok("Not-Aus: der Kopf steht" in s.p.inner_text("body"), "mit einer Meldung"); w(1200); ok(stop() == ["estop"], "länger gehalten: genau einmal"); aus(START); w(100); aus(B); w(1200)
    ok("/settings" not in s.p.url and not s.stand()["bild"] and not s.weg("/api/move"), "danach weder Menü noch Belegung noch Mitte")
    neu(); an(START); w(1000); an(B); w(1300); ok(stop() == ["estop"], "auch wenn die Belegung schon da ist"); neu(); s.js_("() => MWKNX.bild(false)")
    neu(); an(B); w(250); n = len(s.weg("/api/move")); an(START); w(1300); ok(n == 1 and stop() == ["estop"] and len(s.weg("/api/move")) == 1, "B zuerst, dann Menu: Not-Aus nach 1 s zusammen (B allein war vorher schon die Mitte)"); aus(B); aus(START); w(1000); ok("/settings" not in s.p.url, "danach kein Menü")
    neu(); an(L1); w(150); s.stick(0, -1); w(200); an(START); an(B); w(1350); ok(stop() == ["estop"] and not s.stand()["rad"] and not s.weg("/api/light"), "bei offenem Rad: Not-Aus, das Rad geht ohne Wirkung zu"); neu(); w(200); ok(not s.weg("/api/light"), "auch beim Loslassen nichts")
    s.js_("() => { Object.defineProperty(SIMV, 'open', {configurable: true, get: () => true, set: () => {}}) }"); neu(); an(START); an(B); w(1400); ok(not stop(), "im Spiel gilt die Belegung des Simulators"); fertig(s)
    s = Seite(br, base); s.geh(); s.pad(PS5); s.posts.clear(); an(START); an(B); w(1400); ok(not stop(), "PS5-Controller mit seiner Belegung: unverändert"); s.c.close()
    s = Seite(br, base); s.geh("/settings"); s.pad(); an(START); w(150); an(B); w(400); aus(B); w(100); aus(START); w(1200); ok("/settings" in s.p.url and not stop(), "im Menü, unter 1 s: das Menü geht nicht zurück und nicht zu")
    ok(zum(s, "Kamera & Kopf"), "eine Gruppe öffnen"); s.taste(A); s.p.wait_for_timeout(500); z = s.js_("() => MWSG.zeigt()"); an(START); w(150); an(B); w(1350); aus(B); aus(START); w(900); ok(stop() == ["estop"] and z and s.js_("() => MWSG.zeigt()") == z and "/settings" in s.p.url, "im Menü 1 s: Not-Aus, die Seite bleibt stehen (%s)" % z); s.c.close()
    # lösen: echt am Server auslösen, dann mit dem Controller versuchen
    holen(base, "/api/servo", {"op": "estop"}); s = Seite(br, base); s.zusatz = {"servo": dict((holen(base, "/api/state")[1]["state"].get("servo") or {}), blocked="estop")}
    for u, sel in (("/", "#srv-bar button"), ("/servo", "#sv-release")):
        s.geh(u, 2500); s.pad(); s.posts.clear(); s.dialoge.clear(); r = s.js_("(q) => { const e = document.querySelector(q); return [!!e && e.getClientRects().length > 0, MWKNX.sperrt(e), MWKNX.klick(e), MWKNX.liste().includes(e)]; }", sel); w(400)
        ok(r == [True, True, False, False] and not s.dialoge and not stop(), "%s: «Lösen» überspringt der Rahmen, direkt gedrückt passiert nichts %s" % (u, r))
        s.p.click(sel); w(400); ok(len(s.dialoge) == 1, "mit dem Finger kommt die Rückfrage")
    c, j = holen(base, "/api/servo", {"op": "release"}, {"X-MW-Pad": "1"}); ok(c == 403 and holen(base, "/api/servo")[1].get("blocked") == "estop", "Server: lösen mit der Kopfzeile des Controllers = 403, der Not-Aus bleibt")
    holen(base, "/api/servo", {"op": "release"}); fertig(s)


SAMMELN = """() => MWKNX.liste().map(e => [0, e.tagName, (e.innerText || e.getAttribute("aria-label") || e.type || "").trim().replace(/\\s+/g, " ").slice(0, 60)])"""
# alles, was der Rahmen erreicht, einmal drücken – über denselben Weg wie die Taste A; jede Klappe öffnen (sie ist eine eigene Seite) und dort weiter, dann zurück
RUNDGANG = """async () => { const w = ms => new Promise(r => setTimeout(r, ms)), war = new WeakSet(), out = {seiten: 0, da: 0, gedrueckt: 0, namen: [], keys: [], fehler: [], fenster: 0};
  // ein Knopf hat ein Fenster über die Seite gelegt: weg damit, sonst verdeckt es den Rest des Rundgangs
  const raeumen = () => { for (let i = 0; i < 4; i++) { let x = document.elementFromPoint(innerWidth / 2, innerHeight / 2), o = null; for (; x && x !== document.body; x = x.parentElement) if (getComputedStyle(x).position === 'fixed') o = x;
    if (!o || o.id === 'ms-page' || o.matches('header,#ls') || o.querySelector('#ms-page')) return; out.fenster++; const z = o.matches('.fx-win') && o.querySelector('.fx-x'); if (z && i < 2) z.click(); else o.style.setProperty('display', 'none', 'important'); } };
  const ebene = async tief => { out.seiten++; const L = MWKNX.liste(); out.da += L.length;
    for (const e of L) { if (war.has(e) || !e.isConnected || e.matches('a,summary,.fx-x,.sg-z,.mi,.sg-mehr,.ms-aus,[type=file]')) continue; war.add(e); const k = e.closest('[data-key]'); if (k) out.keys.push(k.dataset.key);
      try { if (!MWKNX.klick(e)) continue; out.gedrueckt++; out.namen.push((e.id || '') + ' ' + (e.innerText || e.getAttribute('aria-label') || e.type || '').trim().slice(0, 40));
        if (e.tagName === 'SELECT' && e.options.length > 1) { e.selectedIndex = (e.selectedIndex + 1) % e.options.length; e.dispatchEvent(new Event('change', {bubbles: true})); }
        else if (e.type === 'range') { e.value = e.max; ['input', 'change'].forEach(n => e.dispatchEvent(new Event(n, {bubbles: true}))); } } catch (x) { out.fehler.push(String(x)); } await w(8); raeumen(); }
    if (tief > 2) return;
    for (const u of L.filter(e => e.tagName === 'SUMMARY')) { const d = u.parentElement; if (war.has(d) || !d.isConnected || (d.closest('#ms-list') && !d.closest('#ms-page'))) continue; war.add(d); await w(120); raeumen(); if (!d.open) MWKNX.klick(u); await w(220); await ebene(tief + 1);
      if (d.classList.contains('sg-on') && document.querySelector('#ms-back')) document.querySelector('#ms-back').click(); else d.open = false; await w(200); raeumen(); } };
  await ebene(0); await w(500); return out; }"""


def schutz(br, base, haelfte=0):
    """haelfte 0 = alles; 1 / 2 = jede zweite Seite, zusammen wieder alles (im CI zwei Zeilen, weil ein Durchgang dort über 11 Min. dauert)"""
    print("7 Schutz" + (", Hälfte %d von 2" % haelfte if haelfte else "")); s = Seite(br, base); s.c.grant_permissions(["clipboard-read", "clipboard-write"]); boese, namen, n, gesamt, seiten, fest = [], [], 0, 0, 0, {"an": False}; gesendet, fenster = set(), [0]
    W = lambda j: [j["state"].get("arm_state"), holen(base, "/api/protect")[1].get("level")] + [bool(j["state"].get("camping"))] + [j["cfg"].get(k) for k in ("siren_on", "detection_on")]
    vorher = W(holen(base, "/api/state")[1])
    s.p.route("**/*", lambda r: r.fulfill(status=204, body="") if fest["an"] and r.request.is_navigation_request() else r.fallback())      # beim Drücken bleibt die Seite stehen

    def pruefe(wo):
        for u, d, kopf in s.posts:
            gesendet.add(u)
            if BOESE.match(u) or (u in ("/api/set", "/api/text") and BOESE_KEY.search(str(d.get("key") or ""))) or (u == "/api/sim" and "on" in d):
                boese.append((wo, u, d))
        s.posts.clear()

    def druecken(wo):
        nonlocal n, gesamt, seiten
        s.pad(warte=400); fest["an"] = True; r = s.js_(RUNDGANG); fest["an"] = False; seiten += r["seiten"]; gesamt += r["da"]; n += r["gedrueckt"]; fenster[0] += r["fenster"]; namen.extend(r["namen"])
        boese.extend((wo, "Rahmen erreicht", k) for k in r["keys"] if BOESE_KEY.search(k)); boese.extend((wo, "Fehler", x) for x in r["fehler"]); pruefe(wo)
    alle, mein = [], []

    def dran(wo):
        alle.append(wo); ja = not haelfte or len(alle) % 2 == haelfte % 2
        if ja:
            mein.append(wo)
        return ja
    for u in ("/fav", "/protect", "/zones", "/lastnight", "/recordings", "/timeline", "/diary", "/messages", "/log", "/more", "/tools", "/help"):
        if dran(u):
            s.geh(u, 1000); druecken(u)
    for u in ("/settings", "/protect"):
        s.geh(u); T = s.js_("() => [...document.querySelectorAll('#ms-list .mi[data-ms]')].filter(e => e.tagName === 'BUTTON').map(e => e.dataset.ms)")
        for ms in sorted(set(T)):
            if not dran(u + " › " + ms):
                continue
            if not s.js_("(m) => { const z = document.querySelector('#ms-page'), r = [...document.querySelectorAll('#ms-list .mi[data-ms]')].find(e => e.dataset.ms === m); if (z && z.getClientRects().length || !r) return false; r.click(); return true; }", ms):
                s.geh(u, 500); s.js_("(m) => { const r = [...document.querySelectorAll('#ms-list .mi[data-ms]')].find(e => e.dataset.ms === m); if (r) r.click(); }", ms)
            s.p.wait_for_timeout(450); druecken(u + " › " + ms); s.js_("() => { const b = document.querySelector('#ms-back'); if (b) b.click(); }"); s.p.wait_for_timeout(300)
        print("        %s: %d Themen, %d gedrückt" % (u, len(set(T)), n), flush=True)
    ok(seiten > 40 and n > 150, "%d Seiten des Menüs, %d Knöpfe und Zeilen erreichbar, %d gedrückt, %d Fenster dabei aufgegangen" % (seiten, gesamt, n, fenster[0])); ok(not boese, "keine Anfrage und kein Knopf für Schutz, Alarm, Sirene %s" % boese[:8])
    neu = holen(base, "/api/state")[1]
    ok(vorher == W(neu) and None not in vorher, "der Stand des Schutzes ist gleich geblieben %s" % W(neu)); q = [d.split("?")[0] for d in s.dialoge]
    ok("/settings › system" in alle and not [x for x in gesendet if x in ("/api/power", "/api/pause")], "nirgends ein Neustart, Herunterfahren oder Pause ausgelöst (%d von %d Seiten in diesem Durchgang)" % (len(mein), len(alle)))
    if "/settings › system" in mein:                            # dort stehen die drei Knöpfe; in der anderen Hälfte gibt es sie nicht
        ok(any(x.startswith("pw-off") for x in namen) and any("herunterfahren" in d for d in q) and any("neu starten" in d for d in q) and not [x for x in gesendet if x in ("/api/power", "/api/pause")], "Neustart, Herunterfahren und Pause nur mit der Rückfrage (%d Rückfragen, z. B. %s)" % (len(q), sorted(set(q))[:3]))
    fertig(s)

    s = Seite(br, base); s.geh("/protect"); s.pad(); L = [x[2] for x in s.js_(SAMMELN)]; ok(not [t for t in L if re.search(r"^(⚪|🟡|🛡) |Heute Nacht|⛺|🔕", t)] and [t for t in L if "Bei Alarm" in t], "Seite «Schutz»: die Stufen, Modi und «Heute Nacht» überspringt der Rahmen, die Zeilen nicht")
    r = s.js_("() => [...document.querySelectorAll('.prt-b,#pr-night,#mode-grid button')].map(e => MWKNX.klick(e))"); s.p.wait_for_timeout(500); ok(r and not any(r) and not [x for x in s.posts if BOESE.match(x[0])], "direkt gedrückt: abgelehnt (%d Knöpfe)" % len(r))
    ok("nicht mit dem Controller" in s.p.inner_text("body"), "mit einem Satz dazu"); s.posts.clear()
    s.js_("() => { const b = document.createElement('button'); b.id = 'fremd'; b.textContent = 'Neu'; b.style.cssText = 'position:fixed;top:40%;left:10px;width:120px;height:44px;z-index:5'; b.onclick = async () => { await new Promise(r => setTimeout(r, 300)); window.__r = (await fetch('/api/arm', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: '{\"action\":\"disarm\"}'})).status; }; document.body.append(b); history.replaceState(null, '', '/settings'); }")
    ok(s.js_("() => MWKNX.klick(document.querySelector('#fremd'))"), "ein unbekannter Knopf lässt sich drücken …"); s.p.wait_for_timeout(700); ok(s.js_("() => window.__r") == 403 and not s.weg("/api/arm"), "… seine Anfrage an den Schutz geht nicht hinaus, auch nicht verspätet"); ok(s.js_("() => MWKNX.sperrt(document.querySelector('#fremd'))"), "und der Rahmen überspringt ihn ab jetzt")
    s.p.click("#fremd"); s.p.wait_for_timeout(700); ok(len(s.weg("/api/arm")) == 1, "mit dem Finger geht derselbe Knopf"); fertig(s)
    for p, d in (("/api/arm", {"action": "disarm"}), ("/api/protect", {"action": "level", "level": "off"}), ("/api/set", {"key": "siren_on", "value": "off"}), ("/api/audio", {"action": "siren"}), ("/api/neu_und_unbekannt", {})):
        c, j = holen(base, p, d, {"X-MW-Pad": "1"}); ok(c == 403 and j.get("pad") is True, "Server: %s mit der Kopfzeile des Controllers = 403" % p)
    c, j = holen(base, "/api/set", {"key": "show_objects", "value": True}, {"X-MW-Pad": "1"}); ok(c == 200, "Server: Markierungen sind frei")


def main():
    ap = argparse.ArgumentParser(description="Kanex steuert MoveEye: Webseite")
    ap.add_argument("--datei", default=""); ap.add_argument("--bilder", default=""); ap.add_argument("--port", type=int, default=0); ap.add_argument("--nur", default="12345678", help="nur diese Teile, z. B. 23"); ap.add_argument("--haelfte", type=int, default=0, choices=(0, 1, 2), help="Teil 7 in zwei Hälften")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei) if a.datei else max(glob.glob(os.path.join(DK.REPO, "webcam_bewegung_*_*_*.py")), key=lambda p: [int(x) for x in re.findall(r"(\d+)_(\d+)_(\d+)\.py$", p)[0]])
    tmp = tempfile.mkdtemp(prefix="mw_kanex_"); proc, base = DK.starten(datei, tmp, a.port or DK.freier_port())

    def bild(p, n):
        if a.bilder:
            os.makedirs(a.bilder, exist_ok=True); p.screenshot(path=os.path.join(a.bilder, n + ".png"))
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])
            for n, f in (("1", lambda: ruhe(br, base)), ("2", lambda: tasten(br, base, bild)), ("4", lambda: belegung(br, base, bild)), ("5", lambda: welcher(br, base, bild)), ("6", lambda: menues(br, base, bild)), ("8", lambda: notaus(br, base, bild)), ("7", lambda: schutz(br, base, a.haelfte))):
                if n in a.nur:
                    f()
            br.close()
    finally:
        proc.terminate()
        try:
            proc.wait(10)
        except Exception:
            proc.kill()
        shutil.rmtree(tmp, ignore_errors=True)
    print("Kanex-Web-Test " + ("OK" if not FEHLER else "FEHLGESCHLAGEN (%d)" % len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
