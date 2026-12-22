#!/usr/bin/env python3
"""Test «🔏 Verstecktes im Kanal» (Digitaler Rucksack, Teil 639zzzzzzzzzzzzzm_rucksack_versteck, Besitzer 22.12.2026).

  1) Format in node: das ausgelieferte VK_CORE_JS gegen den Leser der Vorlage des Besitzers (VORLAGE_JS, wörtlich) und gegen einen
     nachgebauten iPhone-Kurzbefehl (Python) – hin und zurück, Bereichsgrenzen, führende Nullen, kaputte / fremde Nachrichten,
     Nullbreite-Zeichen aus Emojis (U+200D), Einfügestelle nie in einem Emoji.
  2) MoveEye im Prozess: nur der Administrator (Zeile, Seite, Weiterleitung), gesperrte Adressen (kein https, fremde Server, private
     Adressen, gemischte Namen), echte TLS-Verbindung zu einem Test-Server (Lesen, Senden, keine Umleitung, falsches Zertifikat),
     nichts davon in Protokoll, Einstellungen oder Dateien.
  3) Browser (390 px, iPad; nicht mit --ohne-browser): Zeile im Rucksack, Kanal eintragen, direkt lesen, Ausweichen über MoveEye,
     fremdes HTML bleibt Text, Karte, Einfügen, Senden mit Vorschau (genau einmal), Geheimes nur im Browser (kein /api/ui, keine Adresse).
Alle Kanäle, Server und Zahlen hier sind erfunden.

  python3 -W ignore werkzeuge/versteck_test.py [--ohne-browser] [--datei X.py] [--bilder ORDNER]
"""
import argparse
import base64
import glob
import http.server
import json
import os
import re
import shutil
import socket
import ssl
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HIER)
sys.path.insert(0, HIER)
FEHLER = []
KANAL, SERVER = "erfunden-kanal-4711", "https://ntfy.erfunden.example"
GA, GB = 12.3456, 41.9876                                   # erfundene «geheime Zahlen»
SEON = (47.3465, 8.1586)                                    # in der Testkarte von karten_test.py


def ok(c, what):
    print(("  ✓ " if c else "  ✗ ") + what, flush=True)
    if not c:
        FEHLER.append(what)
    return c


def kurzbefehl(la, lo, a=GA, b=GB, vor="Alles gut bei mir, bis spä", nach="ter!"):
    """der Kurzbefehl am iPhone: rechnen, runden, 12 Ziffern, je 4 Bit, 0 -> U+200B, 1 -> U+200C"""
    z = "%d%d" % (round((la + a) * 10000), round((lo + b) * 10000))
    return vor + "".join(format(int(c), "04b") for c in z).replace("0", "\u200b").replace("1", "\u200c") + nach


# die Funktion lesen() aus der Vorlage des Besitzers (Standort-Versteck.html), unverändert
VORLAGE_JS = r"""function lesen(t,a,b){let s="";for(const c of t){if(c==="\u200b")s+="0";else if(c==="\u200c")s+="1"}
 if(!s)return{f:"Keine versteckten Zeichen gefunden."};if(s.length!==48)return{f:"Unvollständig: "+s.length+" von 48 Zeichen gefunden."};
 const z=s.match(/.{4}/g).map(x=>parseInt(x,2));if(z.some(x=>x>9))return{f:"Die versteckten Zeichen passen nicht zusammen."};
 const y=z.join("");if(!isFinite(a)||!isFinite(b))return{f:"Bitte beide geheimen Zahlen eingeben."};
 const la=+(y.slice(0,6)/1e4-a).toFixed(4),lo=+(y.slice(6)/1e4-b).toFixed(4);if(Math.abs(la)>90||Math.abs(lo)>180)return{f:"Die geheimen Zahlen passen nicht."};return{la,lo}}
"""
NODE_JS = r"""
const J = JSON.parse(require("fs").readFileSync(0, "utf8")), V = globalThis.VK;
const out = {num: J.num.map(x => { const n = V.num(x); return isFinite(n) ? n : null; }),
  read: J.read.map(([t, a, b]) => [V.read(t, a === null ? NaN : a, b === null ? NaN : b), lesen(t, a === null ? NaN : a, b === null ? NaN : b)]),
  hide: J.hide.map(([t, la, lo, a, b]) => { const h = V.hide(t, la, lo, a, b); return Object.assign({}, h, h.text ? {r: V.read(h.text, a, b), v: lesen(h.text, a, b)} : {}); })};
let s = 7, bad = 0; const R = () => (s = (s * 1103515245 + 12345) % 2147483648) / 2147483648;
for (let i = 0; i < 20000; i++) { const a = +(1 + R() * 24).toFixed(4), b = +(25 + R() * 35).toFixed(4), la = +(45 + R() * 3).toFixed(4), lo = +(5 + R() * 6).toFixed(4);
  const h = V.hide("Alles gut bei mir!", la, lo, a, b), r = h.text && lesen(h.text, a, b); if (!r || Math.abs(r.la - la) > 1e-9 || Math.abs(r.lo - lo) > 1e-9) bad++; }
out.bad = bad; process.stdout.write(JSON.stringify(out));
"""


def teil_1(ns):
    print("1) Format (node): ausgelieferter Kern gegen Vorlage und Kurzbefehl", flush=True)
    voll = kurzbefehl(*SEON)
    b48 = re.search("[\u200b\u200c]{48}", voll).group(0)
    read = [[voll, GA, GB], [kurzbefehl(46.5, 7.7, nach="ter 👨\u200d👩\u200d👧 🏳️\u200d🌈!"), GA, GB], ["Hallo zusammen", GA, GB], ["", GA, GB], ["👨\u200d👩\u200d👧", GA, GB],
            [voll.replace("\u200c", "", 1), GA, GB], ["a" + "\u200c" * 48 + "b", GA, GB], [voll, None, GB], [voll, -70.0, GB], ["a" + "\u200b" * 48 + "b", 3.1, 33.4],
            ["a" + b48[:20] + "👍" + b48[20:] + "b", GA, GB]]
    hide = [["Alles gut", 46.9999, 7.0001, GA, GB], ["Null", -3.1, -33.4, 3.1, 33.4], ["klein", -3.0999, -33.3999, 3.1, 33.4], ["Rand", 87.6543, 58.0123, 12.3456, 41.9876],
            ["zu gross", 90, 58.0123, 12.3456, 41.9876], ["negativ", -3.1001, 0, 3.1, 33.4], ["👨\u200d👩\u200d👧", 46, 8, GA, GB], ["x", 46, 8, GA, GB], ["", 46, 8, GA, GB],
            ["👨\u200d👩\u200d👧 ja 🇨🇭🇨🇭", 46, 8, GA, GB], [voll, 46, 8, GA, GB], ["🇨🇭🇨🇭", 46, 8, GA, GB], ["ab", 46, 200, GA, GB], ["Zoe\u0308", 46, 8, GA, GB]]
    nums = ["3,1234", " 33.4321 ", "-1.5", "3.12abc", "", None, "1e3", "3.1.2"]
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "t.js")
        open(p, "w", encoding="utf-8").write(ns["VK_CORE_JS"] + VORLAGE_JS + NODE_JS)
        r = subprocess.run(["node", p], input=json.dumps({"num": nums, "read": read, "hide": hide}), capture_output=True, text=True, timeout=120)
    if not ok(r.returncode == 0, "node läuft " + r.stderr[-300:]):
        return
    o = json.loads(r.stdout)
    ok(o["num"] == [3.1234, 33.4321, -1.5, None, None, None, None, None], "Zahlen mit Punkt und Komma, Unsinn abgelehnt")
    R = o["read"]
    ok(R[0] == [{"la": SEON[0], "lo": SEON[1]}] * 2, "Nachricht des Kurzbefehls gelesen, gleich wie die Vorlage")
    ok(R[1] == [{"la": 46.5, "lo": 7.7}] * 2, "Emojis mit U+200D daneben stören nicht")
    ok(all(R[i][0] == {"none": True} for i in (2, 3, 4)), "ohne Verstecktes (auch nur Emojis): nichts")
    ok(R[5][0] == {"err": "incomplete", "n": 47} and "47 von 48" in R[5][1]["f"], "unvollständig: 47 von 48")
    ok(R[6][0] == {"err": "digits"} and R[7][0] == {"err": "secret"} and R[8][0] == {"err": "range"}, "keine Ziffern / ohne geheime Zahlen / falsche Zahlen erkannt")
    ok(all(("la" in x) == ("la" in y) and x.get("la") == y.get("la") and x.get("lo") == y.get("lo") for x, y in R), "jede Nachricht: gleiches Ergebnis wie die Vorlage")
    ok(R[9][0] == {"la": -3.1, "lo": -33.4} and R[10][0] == {"la": SEON[0], "lo": SEON[1]}, "führende Nullen (000000), geteilte Zeichenfolge")
    H = o["hide"]
    ok(all(H[i].get("r") == H[i].get("v") == {"la": hide[i][1], "lo": hide[i][2]} for i in (0, 1, 2, 3, 9, 10, 13)), "verstecken → lesen (Kern und Vorlage), mit Grenzen 000000, 000001, 999999")
    ok([H[i].get("err") for i in (4, 5, 6, 7, 8, 11, 12)] == ["numbers", "numbers", "short", "short", "short", None, "place"], "ausserhalb 0 … 99.9999, zu kurzer Text, falscher Ort: abgelehnt")
    sicht = [re.sub("[\u200b\u200c]", "", H[i]["text"]) == re.sub("[\u200b\u200c]", "", hide[i][0]) for i in (0, 9, 10, 11, 13)]
    ok(all(sicht) and "🇨🇭" + "\u200b" in H[11]["text"] and "👨\u200d👩\u200d👧" in H[9]["text"] and "e\u0308" in H[13]["text"], "sichtbarer Text unverändert, nie mitten in Emoji / Flagge / ë; alte versteckte Zeichen ersetzt")
    ok(o["bad"] == 0, "20 000 zufällige Orte und Zahlen: alle genau zurück")


# ---- 2: MoveEye im Prozess --------------------------------------------------------------------------------------------------------------
class Ntfy(http.server.BaseHTTPRequestHandler):
    inhalt, anfragen = [], []

    def log_message(self, *a):
        pass

    def antwort(self, code, data=b"", extra=()):
        self.send_response(code)
        for k, v in extra:
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self.anfragen.append(("GET", self.path, ""))
        if self.path.startswith("/umleitung"):
            return self.antwort(302, extra=[("Location", "/%s/json?poll=1" % KANAL)])
        if self.path.startswith("/gross"):
            return self.antwort(200, b"x" * 5000)
        self.antwort(200, "\n".join(json.dumps(x) for x in self.inhalt).encode())

    def do_POST(self):
        tx = self.rfile.read(int(self.headers["Content-Length"])).decode()
        self.anfragen.append(("POST", self.path, tx))
        self.antwort(200, b"{}")


def teil_2(datei, ns, home):
    print("2) MoveEye im Prozess: Rechte und Weiterleitung", flush=True)
    logs = []
    ns["log_event"] = lambda *x, **k: logs.append(" ".join(str(v) for v in x))
    ns["CFG"].update(https_extra=False, lang="de", tausch_on=True)
    ok(bool(ns["vk_selftest"]()), "Selbsttest des Teils")
    PW = "Admin-Versteck-123"
    assert ns["web_pw_set"](PW)[0]
    for nm, role in (("Anna", "family"), ("Kim", "kid"), ("Ida", "custom")):
        k, err = ns["users_action"]({"action": "add", "name": nm, "password": nm.lower() + "-pass-12", "role": role})
        assert k, err
    ns["users_action"]({"action": "update", "name": "Ida", "perms": ["files_view", "files_admin", "settings"]})
    ws = ns["WebStream"](None)
    ws._serve = lambda app, ctx: None
    ws.start()
    c = ws.app.test_client(use_cookies=False)
    H = {n: {"Authorization": "Basic " + base64.b64encode(f"{n}:{p}".encode()).decode()}
         for n, p in (("Anna", "anna-pass-12"), ("Kim", "kim-pass-12"), ("Ida", "ida-pass-12"), ("admin", PW))}
    post = lambda who, d: c.post("/api/versteck", json=dict(d, lang="de"), headers=H.get(who, {}))
    lese = {"action": "poll", "server": SERVER, "topic": KANAL}
    pg = c.get("/tausch/versteck", headers=H["admin"])
    ok(pg.status_code == 200 and "window.KQ =" in pg.get_data(as_text=True) and "/*VK" not in pg.get_data(as_text=True), "Administrator: Seite da, mit dem Karten-Skript")
    ok(all(c.get(p, headers=H[n]).status_code == 403 for n in ("Anna", "Kim", "Ida") for p in ("/tausch/versteck", "/tausch/versteck/")) and c.get("/tausch/versteck").status_code in (401, 302),
       "Seite: Familie, Kind, eigene Rechte (Dateien: alles verwalten) 403, ohne Anmeldung nichts")
    ok(all(post(n, lese).status_code == 403 for n in ("Anna", "Kim", "Ida")) and post("", lese).status_code in (401, 302) and c.get("/api/versteck", headers=H["admin"]).status_code == 405,
       "Weiterleitung: nur der Administrator, nur POST")
    ok("tz-versteck" in c.get("/tausch", headers=H["admin"]).get_data(as_text=True) and not any(w in c.get("/tausch", headers=H["Anna"]).get_data(as_text=True) for w in ("tz-versteck", "/tausch/versteck")),
       "Zeile im Rucksack nur beim Administrator")
    # adresses: every name must be public
    echt = socket.getaddrinfo
    def aufl(*ips):
        ns["socket"].getaddrinfo = lambda h, p, *a, **k: [(socket.AF_INET6 if ":" in i else socket.AF_INET, socket.SOCK_STREAM, 6, "", (i, p)) for i in ips]
    verb = []
    echt_cc = socket.create_connection
    socket.create_connection = lambda a, *x, **k: (verb.append(a), (_ for _ in ()).throw(OSError("test")))[1]
    try:
        for ips in (("127.0.0.1",), ("10.0.0.5",), ("192.168.1.1",), ("169.254.169.254",), ("100.64.0.9",), ("::1",), ("fd00::1",), ("::ffff:192.168.1.1",), ("0.0.0.0",), ("9.9.9.9", "10.0.0.5"), ("224.0.0.1",)):
            aufl(*ips)
            if not (post("admin", lese).status_code == 400 and not verb):
                ok(False, "private Adresse nicht abgelehnt: %s" % (ips,))
        aufl("9.9.9.9")
        r = post("admin", lese)
        ok(r.status_code == 400 and verb == [("9.9.9.9", 443)], "private, gemischte, lokale Adressen abgelehnt ohne Verbindung; öffentliche: genau die geprüfte Adresse, Port 443")
        verb.clear()
        for s in ("http://ntfy.erfunden.example", "https://erfunden.example", "https://ntfy.erfunden.example:8443", "https://x@ntfy.erfunden.example", "https://ntfy.erfunden.example/a", "https://127.0.0.1"):
            if post("admin", dict(lese, server=s)).status_code != 400:
                ok(False, "Server nicht abgelehnt: " + s)
        ok(all(post("admin", dict(lese, topic=t)).status_code == 400 for t in ("", "a/b", "a?b", "a b", "x" * 65, "a\r\nX: y")) and not verb, "nur https-ntfy-Server und gültige Kanäle")
        ok(all(post("admin", dict(lese, action="send", text=t)).status_code == 400 for t in ("", "  ", None, "x" * 3801)) and post("admin", dict(lese, action="x")).status_code == 400 and not verb, "leerer / zu langer Text, unbekannte Aktion")
    finally:
        socket.create_connection = echt_cc
        ns["socket"].getaddrinfo = echt
    # a real TLS connection to a test server (only here: its address and certificate are let in)
    crt, key = os.path.join(home, "t.crt"), os.path.join(home, "t.key")
    subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "2", "-keyout", key, "-out", crt, "-subj", "/CN=ntfy.erfunden.example",
                    "-addext", "subjectAltName=DNS:ntfy.erfunden.example"], check=True, capture_output=True)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Ntfy)
    cx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); cx.load_cert_chain(crt, key)
    srv.socket = cx.wrap_socket(srv.socket, server_side=True)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    ns["vk_ips"], ns["VK_PORT"] = (lambda h: ["127.0.0.1"]), srv.server_address[1]
    echt_ssl = ns["vk_ssl"]
    geheim = kurzbefehl(*SEON)
    Ntfy.inhalt[:] = [{"event": "open"}, {"event": "message", "id": "a", "time": 1766400000, "message": "erste"}, {"event": "message", "id": "b", "time": 1766400100, "title": "T", "message": geheim, "topic": KANAL}]
    ok(post("admin", lese).status_code == 400 and not Ntfy.anfragen, "unbekanntes Zertifikat: keine Anfrage")
    ns["vk_ssl"] = lambda: ssl.create_default_context(cafile=crt)
    j = post("admin", lese).get_json()
    ok(j.get("ok") and [m["message"] for m in j["messages"]] == [geheim, "erste"] and set(j["messages"][0]) == {"id", "time", "title", "message"}, "Lesen über MoveEye: neuste zuerst, versteckte Zeichen unversehrt, Kanal steht nicht in der Antwort")
    j = post("admin", dict(lese, action="send", text=geheim)).get_json()
    ok(j == {"ok": True} and Ntfy.anfragen[-1] == ("POST", "/" + KANAL, geheim), "Senden über MoveEye: Text genau gleich")
    n = len(Ntfy.anfragen)
    ok(post("admin", dict(lese, topic="umleitung")).status_code == 400 and len(Ntfy.anfragen) == n + 1, "Umleitung wird nicht befolgt")
    ns["VK_MAX"] = 1000
    ok(post("admin", dict(lese, topic="gross")).status_code == 400, "zu grosse Antwort abgelehnt")
    ok(post("admin", dict(lese, server="https://ntfy.andere.example")).status_code == 400, "Zertifikat für einen anderen Namen abgelehnt")
    ns["vk_ssl"] = echt_ssl
    srv.shutdown()
    ns["save_settings_now"]()
    spur = " ".join(logs) + json.dumps(ns["CFG"], default=str)
    for w, _d, fs in os.walk(home):
        for f in fs:
            spur += open(os.path.join(w, f), "rb").read().decode("utf-8", "replace") if not f.startswith("t.") else ""
    ok(KANAL not in spur and "erfunden.example" not in spur and "\u200c" not in spur, "Kanal, Server und Nachrichten nirgends: Protokoll, Einstellungen, Dateien")


# ---- 3: Browser ------------------------------------------------------------------------------------------------------------------------
def teil_3(datei, bilder):
    from playwright.sync_api import sync_playwright
    from piper_test import Srv
    import karten_test as KA
    print("3) im Browser (390 px und iPad)", flush=True)
    os.makedirs(bilder, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="mw_versteck_b_")
    _P, rel, pins, _t = KA.dateien_bauen(tmp, "")
    srv = Srv()
    for f in pins.values():
        srv.files["/" + f["tag"] + "/" + f["name"]] = open(os.path.join(rel, f["name"]), "rb").read()
    d2 = KA.gepatcht(datei, tmp, pins, srv.url)
    with socket.socket() as sk:
        sk.bind(("127.0.0.1", 0)); port = sk.getsockname()[1]
    PW = "Versteck-" + os.urandom(4).hex()
    p, cfg = KA.starte(d2, tmp, port, PW, {"latitude": SEON[0], "longitude": SEON[1]})
    base = f"http://127.0.0.1:{port}"
    op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    auth = "Basic " + base64.b64encode(f"admin:{PW}".encode()).decode()

    def req(path, data=None):
        r = urllib.request.Request(base + path, data=json.dumps(data).encode() if data is not None else None, headers={"Authorization": auth, "Origin": base, "Content-Type": "application/json"})
        with op.open(r, timeout=60) as x:
            return json.loads(x.read() or b"{}")
    now = int(time.time())
    M = [{"event": "open"}, {"event": "message", "id": "1", "time": now - 900, "title": "<b>Titel</b>", "message": "<img src=x onerror=\"window.BOESE=1\"> kein Ort 👨\u200d👩\u200d👧"},
         {"event": "message", "id": "2", "time": now - 600, "message": kurzbefehl(*SEON)[:-20]}, {"event": "message", "id": "3", "time": now - 300, "message": kurzbefehl(48.8584, 2.2945)},
         {"event": "message", "id": "4", "time": now - 60, "message": kurzbefehl(*SEON)}]
    try:
        for _i in range(240):
            if p.poll() is not None:
                sys.exit("MoveEye beendet:\n" + open(os.path.join(tmp, "log.txt")).read()[-3000:])
            try:
                req("/api/karte"); break
            except (OSError, ValueError):
                time.sleep(1)
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=KA.ARGS)

            def seite(vp, mob, weg, lang="de", merk=None):
                """weg: direkt | pi (the server does not allow foreign pages) -> page + what was asked"""
                st = {"direkt": [], "pi": [], "ui": [], "urls": [], "aussen": [], "err": [], "msg": list(M)}
                ctx = br.new_context(viewport=vp, is_mobile=mob, has_touch=mob, device_scale_factor=2 if mob else 1, http_credentials={"username": "admin", "password": PW}, locale="de-CH")
                ctx.add_init_script("try{localStorage.setItem('mw-lang','%s');localStorage.setItem('mw-theme','dark');localStorage.setItem('mw-tours-seen','[\"live\",\"more\",\"settings\"]');%s}catch(e){}" % (
                    lang, "localStorage.setItem('versteck-kanal',%s)" % json.dumps(json.dumps(merk)) if merk else ""))
                raw = lambda: "\n".join(json.dumps(x) for x in st["msg"])

                def weiche(r):
                    q = r.request; u = q.url
                    if u.startswith(SERVER + "/"):
                        st["direkt"].append((q.method, u, q.post_data))
                        if weg != "direkt":
                            return r.abort()
                        if q.method == "POST":
                            st["msg"].append({"event": "message", "id": "neu", "time": int(time.time()), "message": q.post_data})
                        return r.fulfill(status=200, headers={"Access-Control-Allow-Origin": "*"}, content_type="application/x-ndjson; charset=utf-8", body=raw())
                    if u.startswith(base):
                        st["urls"].append(u)
                        if "/api/versteck" in u:
                            d = json.loads(q.post_data); st["pi"].append(d)
                            if d["action"] == "send":
                                st["msg"].append({"event": "message", "id": "neu", "time": int(time.time()), "message": d["text"]})
                                return r.fulfill(json={"ok": True})
                            return r.fulfill(json={"ok": True, "messages": [m for m in reversed(st["msg"]) if m["event"] == "message"]})
                        if u.endswith("/api/ui") and q.method == "POST":
                            st["ui"].append(q.post_data or "")
                        return r.continue_()
                    if not u.startswith(("data:", "blob:")):
                        st["aussen"].append(u); return r.abort()
                    r.continue_()
                ctx.route("**/*", weiche)
                pg = ctx.new_page(); pg.on("pageerror", lambda e: st["err"].append(str(e)[:200]))
                return ctx, pg, st
            eintrag = {"server": SERVER, "topic": KANAL, "a": str(GA), "b": str(GB)}
            handy, ipad = {"width": 390, "height": 844}, {"width": 820, "height": 1180}
            breit = "() => document.documentElement.scrollWidth <= innerWidth + 1"
            # without the offline map first
            ctx, pg, st = seite(handy, True, "direkt", merk=eintrag)
            pg.goto(base + "/tausch/versteck"); pg.wait_for_selector(".vk-m", timeout=20000)
            ok("Offline-Karte ist nicht installiert" in pg.inner_text("#vk-map") and pg.locator(".vk-m").count() == 4 and not st["err"], "ohne Offline-Karte: Hinweis statt Karte, die Orte stehen trotzdem da")
            ctx.close()
            req("/api/karte", {"action": "install"})
            for _i in range(240):
                if req("/api/karte").get("on"):
                    break
                time.sleep(0.5)
            # from the backpack, first entry, directly
            ctx, pg, st = seite(handy, True, "direkt")
            pg.goto(base + "/tausch"); pg.wait_for_selector("#tz-versteck", timeout=20000)
            ok("Verstecktes im Kanal" in pg.inner_text("#tz-versteck"), "Zeile «Verstecktes im Kanal» im Rucksack")
            pg.screenshot(path=os.path.join(bilder, "rucksack_390.png"))
            pg.tap("#tz-versteck"); pg.wait_for_selector(".fx-win iframe[src*='/tausch/versteck']", timeout=15000)
            fr = pg.frame_locator(".fx-win iframe"); fr.locator("#vk-top").wait_for(timeout=20000)
            pg.wait_for_timeout(700)
            pg.screenshot(path=os.path.join(bilder, "huelle_leer_390.png"))
            ok(pg.locator(".fx-bar:visible").count() == 1 and "Verstecktes im Kanal" in pg.inner_text(".fx-bar") and "Trage zuerst" in fr.locator("#vk-st").inner_text(), "öffnet in der gemeinsamen Hülle mit Titel und ×, zuerst den Kanal eintragen")
            ok(not st["direkt"] and not st["pi"], "ohne Kanal keine Anfrage")
            fr.locator("#vk-top").fill(SERVER + "/" + KANAL); fr.locator("#vk-a").fill(str(GA).replace(".", ",")); fr.locator("#vk-b").fill("x"); fr.locator("#vk-save").tap()
            ok("beide geheimen Zahlen" in fr.locator("#vk-smsg").inner_text() and not st["direkt"], "falsche Zahl: Hinweis, nichts gespeichert")
            fr.locator("#vk-b").fill(str(GB)); fr.locator("#vk-save").tap(); fr.locator(".vk-m").first.wait_for(timeout=15000)
            tx = fr.locator("#vk-list").inner_text()
            ok("47.3465, 8.1586" in tx and "unvollständig" in tx and "ausserhalb" in tx and "48.8584, 2.2945" in tx and "direkt vom Server" in fr.locator("#vk-st").inner_text(), "Liste: Ort, unvollständig, ausserhalb der Karte, «direkt vom Server»")
            ok("<b>Titel</b>" in tx and "<img src=x" in tx and fr.locator("#vk-list img").count() == 0 and not pg.frames[-1].evaluate("() => window.BOESE"), "fremdes HTML bleibt Text")
            fr.locator("#vk-map .maplibregl-marker").wait_for(timeout=30000)
            ok(not st["pi"] and all(m == "GET" for m, *_ in st["direkt"]), "direkt vom Browser: MoveEye wird nicht gefragt")
            pg.wait_for_timeout(1200)
            pg.screenshot(path=os.path.join(bilder, "huelle_liste_390.png"))
            ok(not any("versteck-kanal" in x or KANAL in x for x in st["ui"]) and not any(KANAL in u or str(GA) in u for u in st["urls"]) and not st["aussen"] and not st["err"],
               "Kanal und Zahlen nie an MoveEye (kein /api/ui, keine Adresse), nichts nach aussen, keine Fehler " + str(st["err"] + st["aussen"]))
            ctx.close()
            # own page: paste, send (map / device), exactly once
            for name, vp, mob, weg in (("390", handy, True, "direkt"), ("ipad", ipad, False, "pi")):
                ctx, pg, st = seite(vp, mob, weg, merk=eintrag)
                tap = pg.tap if mob else pg.click
                pg.goto(base + "/tausch/versteck"); pg.wait_for_selector("#vk-map .maplibregl-marker", timeout=30000)
                ok(("von MoveEye geholt" if weg == "pi" else "direkt vom Server") in pg.inner_text("#vk-st") and pg.evaluate(breit), f"{name}: Weg «{weg}» angezeigt, nichts ragt hinaus")
                ok(all(set(d) <= {"server", "topic", "lang", "action", "text"} for d in st["pi"]), f"{name}: die geheimen Zahlen gehen nie an MoveEye")
                ok(pg.locator(".vk-back").is_visible(), f"{name}: «‹ Digitaler Rucksack» sichtbar")
                pg.wait_for_timeout(800); pg.screenshot(path=os.path.join(bilder, f"seite_{name}.png"), full_page=True)
                ok(pg.evaluate("() => [...document.querySelectorAll('#vk details')].every(d => !d.open)"), f"{name}: mit Kanal sind alle Klappbereiche zu")
                tap("#vk-paste summary"); pg.fill("#vk-in", kurzbefehl(47.35, 8.16)); tap("#vk-go")
                pg.wait_for_selector("#vk-map3 .maplibregl-marker", timeout=30000)
                ok("47.3500, 8.1600" in pg.inner_text("#vk-out"), f"{name}: kopierte Nachricht gelesen, Punkt auf der Karte")
                pg.fill("#vk-in", "nur Text"); tap("#vk-go")
                ok("Nichts Verstecktes" in pg.inner_text("#vk-out") and pg.locator("#vk-map3").is_hidden(), f"{name}: Text ohne Verstecktes")
                tap("#vk-paste summary"); tap("#vk-send summary")
                tap("#vk-look"); ok("Wähle zuerst einen Ort" in pg.inner_text("#vk-smg"), f"{name}: ohne Ort keine Vorschau")
                ok(pg.locator('#vk-how [data-v="me"]').count() == 1, f"{name}: «Mein Standort» im sicheren Kontext (localhost)")
                if mob:
                    tap('#vk-how [data-v="map"]'); pg.wait_for_selector("#vk-map2 canvas", timeout=30000); pg.wait_for_timeout(800)
                    pg.locator("#vk-map2").scroll_into_view_if_needed(); bx = pg.locator("#vk-map2").bounding_box()
                    pg.touchscreen.tap(bx["x"] + bx["width"] / 2, bx["y"] + bx["height"] / 2)
                else:
                    tap('#vk-how [data-v="dev"]')
                pg.wait_for_function("() => /^📍 \\d+\\.\\d{4}, \\d+\\.\\d{4}/.test(document.getElementById('vk-place').textContent)", timeout=15000)
                ort = re.search(r"(\d+\.\d{4}), (\d+\.\d{4})", pg.inner_text("#vk-place")).groups()
                ok(mob or (float(ort[0]), float(ort[1])) == SEON, f"{name}: Ort gewählt ({'Karte' if mob else 'MoveEye-Gerät'})")
                gesendet = lambda: [x for x in st["direkt"] if x[0] == "POST"] + [d for d in st["pi"] if d["action"] == "send"]
                tap("#vk-look"); pg.wait_for_selector("#vk-yes")
                pre = re.sub("[\u200b\u200c]", "", pg.inner_text("#vk-pre"))
                ok(", ".join(ort) in pre and KANAL in pre and "Alles gut bei mir" in pre and not gesendet(), f"{name}: Vorschau mit Text, Ort und Kanal, noch nichts gesendet")
                pg.wait_for_timeout(500); pg.screenshot(path=os.path.join(bilder, f"senden_{name}.png"), full_page=True)
                pg.fill("#vk-txt", "Heute wird es schön"); ok(pg.locator("#vk-pre").is_hidden(), f"{name}: geänderter Text schliesst die Vorschau")
                tap("#vk-look"); pg.wait_for_selector("#vk-yes"); tap("#vk-yes")
                pg.wait_for_function("() => document.getElementById('vk-smg').textContent.includes('Gesendet')", timeout=15000)
                pg.wait_for_function("() => document.querySelectorAll('.vk-m').length === 5", timeout=15000)
                s = gesendet(); t = (s[0][2] if weg == "direkt" else s[0]["text"]) if s else ""
                ok(len(s) == 1 and re.sub("[\u200b\u200c]", "", t) == "Heute wird es schön" and len(re.findall("[\u200b\u200c]", t)) == 48 and ", ".join(ort) in pg.inner_text(".vk-m >> nth=0"),
                   f"{name}: genau einmal gesendet, in der Liste gleich wieder gelesen")
                tap("#vk-set summary"); tap("#vk-del")
                ok(pg.evaluate("() => localStorage.getItem('versteck-kanal')") is None and pg.locator(".vk-m").count() == 0 and pg.input_value("#vk-a") == "", f"{name}: «In diesem Browser löschen» räumt alles weg")
                ok(not st["err"] and not st["aussen"], f"{name}: keine Fehler, nichts nach aussen " + str(st["err"] + st["aussen"]))
                ctx.close()
            for lang, wort in (("en", "Hidden in the channel"), ("fr", "Caché dans le canal"), ("it", "Nascosto nel canale"), ("rm", "Zuppà en il chanal")):
                ctx, pg, st = seite(handy, True, "direkt", lang=lang, merk=eintrag)
                pg.goto(base + "/tausch/versteck"); pg.wait_for_selector(".vk-m", timeout=20000)
                for s in ("#vk-set", "#vk-paste", "#vk-send"):
                    if not pg.evaluate("s => document.querySelector(s).open", s):
                        pg.tap(s + " summary")
                tx = pg.inner_text("main")
                ok(wort in tx and "vk-note" not in tx and pg.evaluate(breit) and not st["err"] and not any(w in tx for w in (("Vorschau", "Geheime Zahl", "Secret number") if lang != "en" else ("Vorschau", "Geheime Zahl"))), f"{lang}: Texte da, 390 px passt")
                pg.screenshot(path=os.path.join(bilder, f"seite_{lang}.png"), full_page=True)
                ctx.close()
            br.close()
        spur = open(os.path.join(tmp, "log.txt"), encoding="utf-8", errors="replace").read()
        for w, _d, fs in os.walk(cfg):
            for f in fs:
                if os.path.getsize(os.path.join(w, f)) < 5_000_000:
                    spur += open(os.path.join(w, f), "rb").read().decode("utf-8", "replace")
        ok(KANAL not in spur and "versteck-kanal" not in spur and str(GA) not in spur, "auf dem Gerät keine Spur von Kanal und Zahlen")
    finally:
        p.terminate()
        try:
            p.wait(10)
        except subprocess.TimeoutExpired:
            p.kill()
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--bilder", default="")
    ap.add_argument("--ohne-browser", action="store_true")
    a = ap.parse_args()
    c = sorted(glob.glob(os.path.join(ROOT, "webcam_bewegung_*.py")), key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])
    datei = os.path.abspath(a.datei or c[-1])
    print("Verstecktes im Kanal · " + os.path.basename(datei), flush=True)
    home = tempfile.mkdtemp(prefix="mw_versteck_")
    os.environ["MOTIONWATCH_HOME"] = home
    ns = {"__name__": "mw_versteck_test", "__file__": datei}
    exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
    ns["DATA_DIR"] = home
    teil_1(ns)
    teil_2(datei, ns, home)
    if not a.ohne_browser:
        teil_3(datei, a.bilder or tempfile.mkdtemp(prefix="versteck_bilder_"))
    shutil.rmtree(home, ignore_errors=True)
    print("Versteck-Test:", "OK" if not FEHLER else "%d Fehler: %s" % (len(FEHLER), " · ".join(FEHLER)))
    sys.stdout.flush()
    os._exit(1 if FEHLER else 0)


if __name__ == "__main__":
    main()
