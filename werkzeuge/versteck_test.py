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
  4) Teil 2 (Besitzer 22.12.2026 17:17): kurze Antworten (Akku, fester Text), geheimer Text gegen das Python-Paket «cryptography» mit und
     ohne WebCrypto, Satz der Knöpfe, Schleifen-Schutz, Listen von aussen; Lese-Seite: Familie und Kind ja, Freund / Ansehen / Gast nein;
     Browser: Knöpfe, Doppel-Tipp, Warten mit Hervorheben und Ende, geheimer Text hin und zurück, Lese-Seite über http ohne WebCrypto.
  5) Umbau nach der freigegebenen Vorlage (Besitzer 22.12.2026 22:03): Kanalleiste (Mein Kanal, Alarm, Info, Gerät, Claude), Knöpfe und
     Gruppen nur bei «Mein Kanal», Mehr / Weniger, Ausblenden mit Rückgängig (auch nach dem Neuladen, nie eine Anfrage), eine Karte offen,
     Push-Themen: nur der Administrator, der Name des Themas nirgends, Stil Klassisch / Apple, Start ohne Zusatz-ZIP.
Alle Kanäle, Server, Zahlen und Passwörter hier sind erfunden.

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
THEMA = "erfunden-thema-0815"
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


KERN2_JS = r"""
(async () => { const V = globalThis.VK, S = globalThis.VKS, J = JSON.parse(require("fs").readFileSync(0, "utf8")), o = {};
  const hex = b => Buffer.from(b).toString("hex"), un = h => new Uint8Array(Buffer.from(h, "hex"));
  o.seal = []; o.open = []; o.ms = 0;
  for (const own of [true, false]) { globalThis.VKS_OWN = own;
    for (const [p, t, salt] of J.seal) o.seal.push(hex(await S.seal(p, t, un(salt))));
    for (const [p, h] of J.open) { const t0 = Date.now(); o.open.push(await S.unseal(p, un(h))); if (own) o.ms = Math.max(o.ms, Date.now() - t0); } }
  const vis = "Alles gut bei mir, bis später!", R = S.room(vis); o.room = R;
  const voll = await S.hide(vis, "pw", "x".repeat(R)), zu = await S.hide(vis, "pw", "x".repeat(R + 1)); o.bytes = S.bytes(voll.text).length; o.zu = zu; o.voll = await S.unseal("pw", S.find(voll.text).data) === "x".repeat(R);
  o.sicht = S.strip(voll.text) === vis; o.cut = S.cut(voll.text) === vis; o.nfc = voll.text.normalize("NFKC") === voll.text; o.ort = V.read(voll.text, 1, 1); o.halb = S.find(voll.text.slice(0, 400)); o.nix = [S.find(vis), S.find("a\u2060b\u2063c"), S.find(J.ort)];
  const a = await S.hide(vis, "pw", "gleich"), b = await S.hide(vis, "pw", "gleich"); o.neu = a.text !== b.text; o.falsch = await S.unseal("pW", S.find(a.text).data);
  const d = S.find(a.text).data; o.kaputt = []; for (const i of [0, 1, 5, 20, d.length - 1]) { const e = d.slice(); e[i] ^= 1; o.kaputt.push(await S.unseal("pw", e)); }
  o.err = [await S.hide("x", "pw", "a"), await S.hide(vis, "", "a"), await S.hide(vis, "pw", " ")];
  o.kurz = [0, 64, 100, 101, 199, 200, 999].map(n => V.read(V.short("Alles klar", n).text, NaN, NaN).n);
  const Z = JSON.parse(V.digits()), B = JSON.parse(V.battery()); o.tab = [Object.keys(Z).length, Object.keys(B).length, V.read("Alles kl" + B["64"] + "ar", NaN, NaN), V.read("Alles kl" + "473465081586".split("").map(c => Z[c]).join("") + "ar", 0, 0)];
  const b2 = (s, to) => V.sentence({s, to}); o.satz = [b2("Wo bist du gerade?", ""), b2("Wo bist du gerade?", "Anna"), b2("Licht ein", ""), b2("Anna, wo bist du?", "anna"), b2("Annas Licht an!!", "Anna"), b2("  ", "Anna")];
  const D = x => V.clean(x), m = (message, id) => ({id: id || "f", message}), k = [{s: "Wo bist du gerade?"}, {s: "Wo bist du gerade?", to: "Anna"}];
  o.loop = [V.loops(D({k}), [m("Wo bist du gerade?"), m("Wo bist du gerade, Anna?"), m("Alles gut")], new Set()), V.loops(D({k}), [m(V.short("Wo bist du gerade?", 50).text)], new Set()).map(x => x[0]),
    V.loops(D({k}), [m("Du fragst: wo  bist du gerade? Hier!", "ich")], new Set(["ich"])), V.loops(D({k}), [m("Du fragst: wo  bist du gerade? Hier!")], new Set()).map(x => x[0]),
    V.loops(D({k: [{s: "Licht ein"}, {s: "Kein Licht ein"}], a: {101: "Mache Licht ein."}, c: "gut"}), [], new Set()).map(x => x[0]).sort()];
  o.clean = [D(null), D([]), D({k: "x"}), D({k: [null, 5, {s: ""}, {s: "a\u200bb", n: 7, i: "<b>", w: 0}], a: {100: "x", 101: " y ", 200: "z", 150: {}}, fremd: 1})];
  process.stdout.write(JSON.stringify(o)); })();
"""


def teil_1b(ns):
    print("1b) kurze Antworten, geheimer Text, Knöpfe (node)", flush=True)
    import hashlib
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM

    def py(pw, tx, salt):
        k, m = hashlib.pbkdf2_hmac("sha256", pw.encode(), b"MoveEye-Kanal-v1" + salt, 200000, 32), tx.encode()
        n = len(m).to_bytes(2, "big")
        return (n + salt + AESGCM(k).encrypt(b"MoveEyeKanal", m, n)).hex()
    F = [("erfunden-Passwort", "Treffpunkt 07:00 am Brunnen", bytes(range(16))), ("Zürich 😀 " * 9, "Grüsse äöü 🏔 " * 12, bytes(range(100, 116))), ("a", "x" * 32, b"\xff" * 16), ("b", "y", b"\0" * 16)]
    soll = [py(*x) for x in F]
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "t.js")
        open(p, "w", encoding="utf-8").write(ns["VK_SECRET_JS"] + ns["VK_CORE_JS"] + KERN2_JS)
        # (one password typed with a combining accent: the same key)
        r = subprocess.run(["node", p], input=json.dumps({"ort": kurzbefehl(*SEON), "seal": [[a, b, c.hex()] for a, b, c in F], "open": [[a, h] for (a, _b, _c), h in zip(F, soll)] + [["Zu\u0308rich 😀 " * 9, soll[1]], ["A", soll[2]]]}),
                           capture_output=True, text=True, timeout=300)
    if not ok(r.returncode == 0, "node läuft " + r.stderr[-400:]):
        return
    o = json.loads(r.stdout)
    ok(o["seal"] == soll * 2, "geheimer Text: eigener Weg (ohne WebCrypto), WebCrypto und Python rechnen bitgleich (AES-256-GCM, PBKDF2)")
    klar = [x[1] for x in F] + [F[1][1], None]
    ok(o["open"] == klar * 2, "beide Wege öffnen ihn, ü zusammengesetzt = gleiches Passwort, falsches Passwort = nichts (längstens %d ms)" % o["ms"])
    ok(o["room"] >= 250 and o["bytes"] <= 3800 and o["voll"] and o["zu"] == {"err": "long"}, "Platz: %d Zeichen neben einem Satz, ganze Nachricht %d Bytes, eines mehr abgelehnt" % (o["room"], o["bytes"]))
    ok(o["sicht"] and o["cut"] and o["nfc"], "sichtbarer Satz unverändert, übersteht Unicode-Normalisierung")
    ok(o["ort"] == {"none": True} and o["halb"] == {"err": "incomplete"} and o["nix"] == [{"none": True}] * 3, "nie mit Ort / kurzer Antwort verwechselt, abgeschnitten erkannt, einzelne fremde Zeichen stören nicht")
    ok(o["neu"] and o["falsch"] is None and o["kaputt"] == [None] * 5, "gleicher Text sieht jedes Mal anders aus; jede Änderung (auch Länge, Salz, Prüfwert) fällt auf")
    ok([x.get("err") for x in o["err"]] == ["short", "empty", "empty"], "zu kurzer Satz, ohne Passwort, ohne Text")
    ok(o["kurz"] == [0, 64, 100, 101, 199, 200, 999], "kurze Antwort: 000 … 999 hin und zurück, ohne geheime Zahlen lesbar")
    ok(o["tab"] == [10, 101, {"n": 64}, {"la": 47.3465, "lo": 8.1586}], "Tabellen zum Kopieren: Akku 0–100 und Ziffern geben gültige Zeichen")
    ok(o["satz"] == ["Wo bist du gerade?", "Wo bist du gerade, Anna?", "Licht ein.", "Anna, wo bist du?", "Annas Licht an, Anna!!", ""], "Satz der Knöpfe: Name vor dem Satzzeichen, immer mit Satzzeichen")
    L = o["loop"]
    ok(L[0] == [] and L[1] == ["answer"] and L[2] == [] and L[3] == ["answer"] and L[4] == ["both", "fixed"], "Schleifen-Schutz: eigene Fragen nicht, Antworten mit dem Satz schon, überlappende Sätze, feste Texte " + str(L[4]))
    C = o["clean"]
    ok(C[:3] == [None] * 3 and C[3] == {"k": [{"i": "<b>", "n": "ab", "s": "ab", "to": "", "w": True}], "a": {"101": "y"}, "c": ""}, "fremde Listen werden geprüft und gesäubert")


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
        open(p, "w", encoding="utf-8").write(ns["VK_SECRET_JS"] + ns["VK_CORE_JS"] + VORLAGE_JS + NODE_JS)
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
        self.antwort(200, json.dumps({"id": "neu1", "time": 1766400200, "event": "message", "topic": self.path[1:], "message": tx}).encode() if self.path != "/alt" else b"{}")


def teil_2(datei, ns, home):
    print("2) MoveEye im Prozess: Rechte und Weiterleitung", flush=True)
    logs = []
    ns["log_event"] = lambda *x, **k: logs.append(" ".join(str(v) for v in x))
    ns["CFG"].update(https_extra=False, lang="de", tausch_on=True)
    ok(bool(ns["vk_selftest"]()), "Selbsttest des Teils")
    PW = "Admin-Versteck-123"
    assert ns["web_pw_set"](PW)[0]
    for nm, role in (("Anna", "family"), ("Kim", "kid"), ("Ida", "custom"), ("Fritz", "friend"), ("Vera", "view"), ("Otto", "custom")):
        k, err = ns["users_action"]({"action": "add", "name": nm, "password": nm.lower() + "-pass-12", "role": role})
        assert k, err
    ns["users_action"]({"action": "update", "name": "Ida", "perms": ["files_view", "files_admin", "settings"]})
    ns["users_action"]({"action": "update", "name": "Otto", "perms": ["live"]})
    ws = ns["WebStream"](None)
    ws._serve = lambda app, ctx: None
    ws.start()
    c = ws.app.test_client(use_cookies=False)
    H = {n: {"Authorization": "Basic " + base64.b64encode(f"{n}:{p}".encode()).decode()}
         for n, p in (("Anna", "anna-pass-12"), ("Kim", "kim-pass-12"), ("Ida", "ida-pass-12"), ("Fritz", "fritz-pass-12"), ("Vera", "vera-pass-12"), ("Otto", "otto-pass-12"), ("admin", PW))}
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
    lies = {n: c.get("/tausch/geheim", headers=H[n]) for n in H}
    ok({n: r.status_code for n, r in lies.items()} == {"Anna": 200, "Kim": 200, "Ida": 200, "Fritz": 403, "Vera": 403, "Otto": 403, "admin": 200} and c.get("/tausch/geheim").status_code in (401, 302)
       and c.get("/tausch/geheim/", headers=H["Vera"]).status_code == 403 and c.post("/tausch/geheim", headers=H["Anna"]).status_code in (403, 405), "Lese-Seite: Familie, Kind, eigene Rechte mit Rucksack; Freund, Ansehen, ohne Rucksack, ohne Anmeldung nicht")
    tx = lies["Anna"].get_data(as_text=True)
    ok("VKS.unseal" in tx and "/*VK" not in tx and not any(w in tx for w in ("api/versteck", "root.VK =", 'id="vk-top"', "versteck-kanal")), "Lese-Seite kennt weder Kanal noch Orte noch die Weiterleitung")
    ok('"/more"' in lies["Kim"].get_data(as_text=True) and "if (!false)" in lies["Kim"].get_data(as_text=True) and "if (!true)" in tx, "Kind ohne Rucksack: Zurück führt zu «Mehr»")
    zeile = {n: "tz-geheim" in c.get("/tausch", headers=H[n]).get_data(as_text=True) for n in ("admin", "Anna", "Ida", "Fritz", "Vera")}
    ok(zeile == {"admin": True, "Anna": True, "Ida": True, "Fritz": False, "Vera": False}, "Zeile «Geheimen Text lesen» nur bei der Familie " + str(zeile))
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
    ns["VkError"].status == 0 or ok(False, "status ab Werk 0")
    ok(j == {"ok": True, "id": "neu1", "time": 1766400200} and Ntfy.anfragen[-1] == ("POST", "/" + KANAL, geheim), "Senden über MoveEye: Text genau gleich")
    ok(post("admin", dict(lese, action="send", topic="alt", text="x")).get_json() == {"ok": True}, "Server ohne Angaben zur Nachricht: trotzdem gesendet")
    seit = []
    for v in (1766400100, "1&x=1", True, -5, 1.5):
        post("admin", dict(lese, since=v)); seit.append(Ntfy.anfragen[-1][1].split("since=")[1])
    ok(seit == ["1766400100"] + ["all"] * 4, "«nur neuere» nimmt nur eine ganze Zahl")
    # the four push topics: MoveEye knows the names, the browser gets only the texts
    alt = {k: ns["CFG"].get(k) for k in ("notify_url", "notify_type", "ntfy_topics_on")}
    thema = lambda who, k: post(who, {"action": "topic", "k": k})
    ns["CFG"].update(notify_url=SERVER + "/" + THEMA, notify_type="ntfy", ntfy_topics_on=True)
    wege, n0 = [], len(Ntfy.anfragen)
    for k in ("alarm", "info", "geraet", "claude"):
        a = thema("admin", k); wege.append(Ntfy.anfragen[-1][:2])
        if not (a.status_code == 200 and a.get_json()["messages"][0]["message"] == geheim and THEMA not in a.get_data(as_text=True)):
            ok(False, "Push-Thema %s: %s" % (k, a.get_data(as_text=True)[:200]))
    ok(wege == [("GET", "/%s%s/json?poll=1&since=all" % (THEMA, x)) for x in ("", "-info", "-geraet", "-claude")], "Push-Themen Alarm, Info, Gerät, Claude: nur gelesen, der Name steht nicht in der Antwort")
    n0 = len(Ntfy.anfragen)
    ok(all(thema(n, "alarm").status_code == 403 for n in ("Anna", "Kim", "Ida", "Fritz", "Vera", "Otto")) and thema("", "alarm").status_code in (401, 302) and all(thema("admin", k).status_code == 400 for k in ("", None, "feedback", 5, ["alarm"], THEMA)) and len(Ntfy.anfragen) == n0,
       "Push-Themen: andere Rollen und unbekannte Kennungen bekommen nichts")
    ok(THEMA not in c.get("/tausch/versteck", headers=H["admin"]).get_data(as_text=True), "Name des Themas nicht in der Seite")
    texte = []
    for aend in ({"ntfy_topics_on": False}, {"ntfy_topics_on": True, "notify_url": ""}, {"notify_url": "http://ntfy.erfunden.example/" + THEMA}):
        ns["CFG"].update(aend); a = thema("admin", "info"); texte.append(a.get_json()["error"] if a.status_code == 400 else "?")
    ok("ausgeschaltet" in texte[0] and "nicht eingerichtet" in texte[1] and "https" in texte[2] and len(Ntfy.anfragen) == n0 and THEMA not in str(texte), "Themen aus / kein ntfy / ohne https: kurze Meldung, keine Anfrage " + str(texte))
    ns["CFG"].update(alt)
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
    ok(KANAL not in spur and THEMA not in spur and "erfunden.example" not in spur and "\u200c" not in spur, "Kanal, Server und Nachrichten nirgends: Protokoll, Einstellungen, Dateien")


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
                st.update(uhr=[])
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
                        if q.method == "POST" and st.get("sendet") in (403, 429):       # 5.22.1: the server refuses
                            return r.fulfill(status=st["sendet"], headers={"Access-Control-Allow-Origin": "*"}, content_type="application/json", body='{"error":"x"}')
                        if q.method == "POST" and st.get("sendet") == "weg":
                            return r.abort()
                        if q.method == "POST":
                            n = {"event": "message", "id": "neu%d" % len(st["msg"]), "time": int(time.time()), "message": q.post_data}
                            st["msg"].append(n)
                            if st.get("sendet") == "stumm":                              # it arrived, the answer did not
                                return r.abort()
                            return r.fulfill(status=200, headers={"Access-Control-Allow-Origin": "*"}, content_type="application/json", body=json.dumps(n))
                        return r.fulfill(status=200, headers={"Access-Control-Allow-Origin": "*"}, content_type="application/x-ndjson; charset=utf-8", body=raw())
                    if u.startswith(base):
                        st["urls"].append(u)
                        if "/api/versteck" in u:
                            d = json.loads(q.post_data); st["pi"].append(d)
                            if d["action"] == "topic":
                                if d["k"] == "claude":
                                    return r.fulfill(status=400, json={"ok": False, "error": "Die Push-Themen sind ausgeschaltet (Schutz → Push-Nachrichten).", "status": 0, "sure": True})
                                return r.fulfill(json={"ok": True, "messages": [{"id": "%s%d" % (d["k"], i), "time": now - 500 * i, "title": "Titel %s %d" % (d["k"], i), "message": x} for i, x in enumerate((kurzbefehl(*SEON), "<b>zwei</b>", "drei", "vier", "fünf")[:2 if d["k"] == "info" else 5])]})
                            if d["action"] == "send" and st.get("pi_sendet", st.get("sendet")) in (403, 429):
                                return r.fulfill(status=400, json={"ok": False, "error": "Der Server hat es abgelehnt.", "status": st.get("pi_sendet", st.get("sendet")), "sure": True})
                            if d["action"] == "send" and st.get("pi_sendet") == "weg":
                                return r.fulfill(status=400, json={"ok": False, "error": "Der Server ist nicht erreichbar.", "status": 0, "sure": False})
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
            pg.goto(base + "/tausch/versteck"); pg.wait_for_selector(".nw", timeout=20000)
            ok("Offline-Karte ist nicht installiert" in pg.inner_text("#vk-map") and pg.locator(".nw").count() == 3 and not st["err"], "ohne Offline-Karte: Hinweis statt Karte, die Orte stehen trotzdem da")
            ctx.close()
            req("/api/karte", {"action": "install"})
            for _i in range(240):
                if req("/api/karte").get("on"):
                    break
                time.sleep(0.5)
            # 5.22.1 (owner 22.12.2026: «Unsicher …» and no reason): the page says why, or looks into the channel itself
            for weg, faelle in (("direkt", ((429, 429, "Tageslimit", 0), (403, 403, "nur lesen", 0), ("weg", "weg", "nicht im Kanal", 0), ("stumm", 429, "Gesendet", 1), ("weg", "", "Gesendet", 1), (429, "", "Gesendet", 1))), ("pi", ((429, 429, "Tageslimit", 0), (403, 403, "nur lesen", 0)))):
                ctx, pg, st = seite(handy, True, weg, merk=eintrag)
                pg.goto(base + "/tausch/versteck"); pg.wait_for_selector(".nw", timeout=20000); auf(pg, "vk-send")
                for wie, pi_wie, wort, da in faelle:
                    satz = "Probe %s %s" % (wie, pi_wie or "gut"); st["sendet"], st["pi_sendet"] = wie, pi_wie; pg.wait_for_timeout(400)
                    if pg.locator("#vk-txt").is_hidden():
                        auf(pg, "vk-send")
                    pg.fill("#vk-txt", satz); pg.tap("#vk-look"); pg.tap("#vk-yes")
                    pg.wait_for_function("() => { const e = document.getElementById('vk-smg'); return e.textContent && !e.textContent.startsWith('…'); }", timeout=25000)
                    tx = pg.inner_text("#vk-smg"); ok(wort in tx and "Unsicher" not in tx, f"Senden {weg} {wie} / Pi {pi_wie or 'gut'}: «{tx}»")
                    n = sum(m.get("message") == satz for m in st["msg"]); ok(n == da, f"… {n}-mal im Kanal (soll {da}), nie doppelt")
                ok(not st["err"], f"Senden {weg}: keine Fehler " + str(st["err"])); ctx.close()
            # from the backpack, first entry, directly
            ctx, pg, st = seite(handy, True, "direkt")
            pg.goto(base + "/tausch"); pg.wait_for_selector("#tz-versteck", timeout=20000)
            ok("Verstecktes im Kanal" in pg.inner_text("#tz-versteck"), "Zeile «Verstecktes im Kanal» im Rucksack")
            pg.screenshot(path=os.path.join(bilder, "rucksack_390.png"))
            pg.tap("#tz-versteck"); pg.wait_for_selector(".fx-win iframe[src*='/tausch/versteck']", timeout=15000)
            fr = pg.frame_locator(".fx-win iframe"); fr.locator("#vk-list .bu").wait_for(timeout=20000)
            pg.wait_for_timeout(700)
            pg.screenshot(path=os.path.join(bilder, "huelle_leer_390.png"))
            ok(pg.locator(".fx-bar:visible").count() == 1 and "Verstecktes im Kanal" in pg.inner_text(".fx-bar") and "Trage zuerst" in fr.locator("#vk-list").inner_text() and fr.locator("#vk-top").is_hidden(), "öffnet in der gemeinsamen Hülle mit Titel und ×, zuerst den Kanal eintragen")
            ok(not st["direkt"] and not st["pi"], "ohne Kanal keine Anfrage")
            fr.locator("#vk-list .bu").tap(); ok(fr.locator("#vk-top").is_visible(), "«Einrichten» in der Liste öffnet Kanal und geheime Zahlen")
            fr.locator("#vk-top").fill(SERVER + "/" + KANAL); fr.locator("#vk-a").fill(str(GA).replace(".", ",")); fr.locator("#vk-b").fill("x"); fr.locator("#vk-save").tap()
            ok("beide geheimen Zahlen" in fr.locator("#vk-smsg").inner_text() and not st["direkt"], "falsche Zahl: Hinweis, nichts gespeichert")
            fr.locator("#vk-b").fill(str(GB)); fr.locator("#vk-save").tap(); fr.locator(".nw").first.wait_for(timeout=15000); ok(fr.locator(".nw").count() == 3, "zuerst die drei neusten"); fr.locator("#vk-more").tap()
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
                ok(pg.evaluate("() => document.querySelectorAll('#vk details[open]').length === 0"), f"{name}: alle Gruppen zu Beginn zu")
                auf(pg, "vk-paste"); pg.fill("#vk-in", kurzbefehl(47.35, 8.16)); tap("#vk-go")
                pg.wait_for_selector("#vk-map3 .maplibregl-marker", timeout=30000)
                ok("47.3500, 8.1600" in pg.inner_text("#vk-out"), f"{name}: kopierte Nachricht gelesen, Punkt auf der Karte")
                pg.fill("#vk-in", "nur Text"); tap("#vk-go")
                ok("Nichts Verstecktes" in pg.inner_text("#vk-out") and pg.locator("#vk-map3").is_hidden(), f"{name}: Text ohne Verstecktes")
                auf(pg, "vk-paste"); auf(pg, "vk-send")
                tap('#vk-mode [data-v="place"]')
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
                pg.wait_for_function("() => document.querySelectorAll('.nw').length === 3 && document.querySelector('.nw').textContent.includes('Heute')", timeout=15000)
                s = gesendet(); t = (s[0][2] if weg == "direkt" else s[0]["text"]) if s else ""
                ok(len(s) == 1 and re.sub("[\u200b\u200c]", "", t) == "Heute wird es schön" and len(re.findall("[\u200b\u200c]", t)) == 48 and ", ".join(ort) in pg.inner_text(".nw >> nth=0"),
                   f"{name}: genau einmal gesendet, in der Liste gleich wieder gelesen")
                auf(pg, "vk-set"); tap("#vk-del")
                ok(pg.evaluate("() => localStorage.getItem('versteck-kanal')") is None and pg.locator(".nw").count() == 0 and pg.input_value("#vk-a") == "", f"{name}: «In diesem Browser löschen» räumt alles weg")
                ok(not st["err"] and not st["aussen"], f"{name}: keine Fehler, nichts nach aussen " + str(st["err"] + st["aussen"]))
                ctx.close()
            for lang, wort in (("en", "Hidden in the channel"), ("fr", "Caché dans le canal"), ("it", "Nascosto nel canale"), ("rm", "Zuppà en il chanal")):
                ctx, pg, st = seite(handy, True, "direkt", lang=lang, merk=eintrag)
                pg.goto(base + "/tausch/versteck"); pg.wait_for_selector(".nw", timeout=20000)
                pg.evaluate("() => document.querySelectorAll('#vk details').forEach(d => { d.open = true; })")
                pg.tap("#vk-kn"); pg.tap('#vk-mode [data-v="secret"]')
                tx = pg.inner_text("main")
                ok(wort in tx and "vk-note" not in tx and "vk-g-" not in tx and pg.evaluate(breit) and not st["err"] and not any(w in tx for w in (("Vorschau", "Geheime Zahl", "Secret number") if lang != "en" else ("Vorschau", "Geheime Zahl"))), f"{lang}: Texte da, 390 px passt")
                pg.screenshot(path=os.path.join(bilder, f"seite_{lang}.png"), full_page=True)
                ctx.close()
            teil_4(pg_neu=seite, base=base, st_m=M, bilder=bilder, breit=breit, handy=handy, ipad=ipad, eintrag=eintrag, req=req, br=br)
            teil_5(pg_neu=seite, base=base, bilder=bilder, breit=breit, handy=handy, eintrag=eintrag)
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


GEHEIM_PW = "Erfunden-Langes-Passwort"


def auf(pg, name):
    """einen Bereich in seiner Gruppe öffnen (Gruppen sind zu Beginn zu)"""
    pg.evaluate("n => { document.getElementById(n).closest('.gr').open = true; }", name)
    pg.locator("#%s > summary" % name).click()


def teil_4(pg_neu, base, st_m, bilder, breit, handy, ipad, eintrag, req, br):
    print("4) Knöpfe, Antwort, geheimer Text, Lese-Seite", flush=True)
    now = int(time.time())
    hoch = "() => document.documentElement.scrollHeight / innerHeight"
    for name, vp, mob, weg in (("390", handy, True, "direkt"), ("ipad", ipad, False, "pi")):
        ctx, pg, st = pg_neu(vp, mob, weg, merk=eintrag)
        tap = pg.tap if mob else pg.click
        gesendet = lambda: [x[2] for x in st["direkt"] if x[0] == "POST"] + [d["text"] for d in st["pi"] if d["action"] == "send"]
        abrufe = lambda: len([1 for x in st["direkt"] if x[0] == "GET"]) + len([1 for d in st["pi"] if d["action"] == "poll"])
        pg.clock.install()
        pg.goto(base + "/tausch/versteck"); pg.wait_for_selector(".nw", timeout=30000)
        ok("Noch keine Knöpfe" in pg.inner_text("#vk-quick"), f"{name}: ohne Knöpfe ein Hinweis und Beispiele")
        tap("#vk-ex"); ok(pg.locator(".vk-k").count() == 4 and not gesendet(), f"{name}: Beispiele eingefügt, nichts gesendet")
        auf(pg, "vk-edit"); tap("#vk-kn")
        pg.fill("#vk-ki", "📺"); pg.fill("#vk-kname", "<i>TV</i>"); pg.fill("#vk-ksz", "Zeit für einen Film"); pg.fill("#vk-kto", "Gast")
        ok(pg.inner_text("#vk-kpre") == "Zeit für einen Film, Gast.", f"{name}: zeigt genau, was gesendet wird"); tap("#vk-kw")
        pg.locator("#vk-edit").scroll_into_view_if_needed(); pg.screenshot(path=os.path.join(bilder, f"knopf_{name}.png"))
        tap("#vk-ks1"); ok(pg.locator(".vk-k").count() == 5 and "<i>TV</i>" in pg.inner_text(".vk-k >> nth=4") and "→ Gast" in pg.inner_text(".vk-k >> nth=4"), f"{name}: neuer Knopf, fremdes HTML bleibt Text")
        tap("#vk-kl .vk-r >> nth=4 >> button >> nth=0"); ok("TV" in pg.inner_text(".vk-k >> nth=3"), f"{name}: sortiert")
        tap("#vk-kl .vk-r >> nth=4 >> button >> nth=2"); ok(pg.locator(".vk-k").count() == 5, f"{name}: Löschen fragt einmal nach")
        tap("#vk-kl .vk-r >> nth=4 >> button >> nth=2"); ok(pg.locator(".vk-k").count() == 4, f"{name}: gelöscht")
        tap("#vk-io"); liste = pg.input_value("#vk-iot"); ok("Zeit für einen Film" in liste and KANAL not in liste and str(GA) not in liste, f"{name}: Liste als Text ohne Kanal und Zahlen")
        pg.fill("#vk-iot", "[1"); tap("#vk-ioi"); ok("keine Knopf-Liste" in pg.inner_text("#vk-iom"), f"{name}: Unsinn abgelehnt")
        zwei = json.loads(liste); zwei["a"] = {"105": "Bin unterwegs"}; pg.fill("#vk-iot", json.dumps(zwei)); tap("#vk-ioi"); tap("#vk-ioi")
        ok("Gespeichert" in pg.inner_text("#vk-iom") or "gespeichert" in pg.inner_text("#vk-iom"), f"{name}: Liste übernommen"); auf(pg, "vk-edit")
        ok(pg.evaluate("() => JSON.parse(localStorage.getItem('versteck-knoepfe')).a['105']") == "Bin unterwegs", f"{name}: Knöpfe und feste Texte im Browser gespeichert")
        # one tap sends at once, a second one does nothing, then the answer
        pg.evaluate("() => { const b = document.querySelector('.vk-k'); b.click(); b.click(); }")
        pg.wait_for_function("() => document.getElementById('vk-ws').textContent.includes('warte auf Antwort')", timeout=15000)
        ok(gesendet() == ["Wo bist du gerade?"] and pg.locator(".vk-k:disabled").count() == 4, f"{name}: ein Tipp sendet sofort, Doppel-Tipp genau einmal")
        pg.clock.run_for(2500); ok(pg.locator(".vk-k:disabled").count() == 0, f"{name}: nach 2 Sekunden wieder frei")
        t = int(time.time()) + 1
        st["msg"] += [{"event": "message", "id": "r1", "time": t, "message": kurzbefehl(47.35, 8.16)}, {"event": "message", "id": "r2", "time": t, "message": zahl(64)}, {"event": "message", "id": "r3", "time": t + 1, "message": zahl(105)}, {"event": "message", "id": "r4", "time": t + 1, "message": zahl(250)}]
        pg.clock.run_for(6000); pg.wait_for_function("() => document.querySelectorAll('.vk-new').length === 3", timeout=15000); tap("#vk-more"); ok(pg.locator(".vk-new").count() == 4, f"{name}: vier neue Antworten, drei gleich sichtbar, der Rest mit «Mehr zeigen»")
        neu = pg.inner_text("#vk-list")
        ok("🔋 Akku 64 %" in neu and "💬 Bin unterwegs" in neu and "unbekannt (250)" in neu and "47.3500, 8.1600" in neu and "Neue Antworten: 4" in pg.inner_text("#vk-ws"), f"{name}: Ort, Akku, fester Text und Unbekanntes hervorgehoben, wartet weiter")
        ok("enthält" not in pg.inner_text("#vk-loop"), f"{name}: keine falsche Schleifen-Warnung")
        pg.evaluate("() => scrollTo(0, 0)"); pg.wait_for_timeout(700); pg.screenshot(path=os.path.join(bilder, f"antwort_{name}.png"), full_page=True)
        h = pg.evaluate(hoch); ok(h <= 3, f"{name}: Seite {h:.2f} Bildschirme lang (höchstens 3)")
        pg.evaluate("() => { Object.defineProperty(document, 'hidden', {value: true, configurable: true}); }"); a0 = abrufe(); pg.clock.run_for(20000)
        ok(abrufe() == a0, f"{name}: unsichtbar kein Abruf")
        pg.evaluate("() => { Object.defineProperty(document, 'hidden', {value: false, configurable: true}); }")
        for _i in range(24):
            pg.clock.run_for(5000); pg.wait_for_timeout(60)
        a1 = abrufe(); ok(a0 < a1 <= a0 + 24 and "⏳" not in pg.inner_text("#vk-ws"), f"{name}: nach 2 Minuten fertig ({a1 - a0} Abrufe)")
        pg.clock.run_for(60000); pg.wait_for_timeout(200); ok(abrufe() == a1, f"{name}: danach keine Dauerabfrage")
        # loop
        st["msg"].append({"event": "message", "id": "s1", "time": t + 5, "message": "Wo bist du gerade? Hier" + zahl(5)}); tap("#vk-re"); pg.wait_for_function("() => document.getElementById('vk-loop').textContent.includes('immer wieder')", timeout=15000)
        ok("Wo bist du gerade?" in pg.inner_text("#vk-loop"), f"{name}: Schleifen-Warnung, wenn eine Antwort den Satz enthält")
        tap("#vk-more"); ok(pg.locator(".nw").count() == 3, f"{name}: «Weniger zeigen»")
        # secret text
        auf(pg, "vk-send"); tap('#vk-mode [data-v="secret"]'); pg.fill("#vk-txt", "Heute gibt es Suppe"); pg.fill("#vk-geh", "Schlüssel liegt unter dem Stein 🪨"); tap("#vk-look")
        ok("Passwort" in pg.inner_text("#vk-smg"), f"{name}: ohne Passwort keine Vorschau")
        ok("passt noch ca. 2" in pg.inner_text("#vk-left"), f"{name}: Zähler «{pg.inner_text('#vk-left')}»")
        pg.fill("#vk-pw", GEHEIM_PW); tap("#vk-wt"); tap("#vk-look"); pg.wait_for_selector("#vk-yes", timeout=20000)
        pg.locator("#vk-pre").scroll_into_view_if_needed(); pg.screenshot(path=os.path.join(bilder, f"geheim_senden_{name}.png"), full_page=True)
        h = pg.evaluate(hoch); ok(h <= 3, f"{name}: auch beim Schreiben {h:.2f} Bildschirme")
        n0 = len(gesendet()); tap("#vk-yes"); pg.wait_for_function("() => document.getElementById('vk-smg').textContent.includes('Gesendet')", timeout=15000)
        g = gesendet()[-1]; ok(len(gesendet()) == n0 + 1 and re.sub("[\u200b\u200c\u2060\u2063]", "", g) == "Heute gibt es Suppe" and "Stein" not in g and len(g.encode()) <= 3800, f"{name}: geheimer Text gesendet, sichtbar nur der Satz")
        ok(pg.evaluate("() => localStorage.getItem('versteck-passwort')") is None and pg.locator("#vk-w").is_hidden(), f"{name}: Passwort ohne Häkchen nicht gespeichert, ohne Häkchen nicht gewartet")
        ok(pg.locator("#vk-list").is_visible(), f"{name}: nach dem Senden sind die Nachrichten offen")
        auf(pg, "vk-guide"); tap("#vk-gl details >> nth=1 >> summary"); pg.wait_for_timeout(300); h = pg.evaluate(hoch); pg.evaluate("() => scrollTo(0, 0)"); pg.screenshot(path=os.path.join(bilder, f"anleitung_{name}.png"), full_page=True)
        ok(h <= 3 and pg.locator("#vk-gp .it[open]").count() == 1, f"{name}: Anleitung {h:.2f} Bildschirme, nur ein Bereich offen")
        auf(pg, "vk-paste"); pg.fill("#vk-in", g); tap("#vk-go"); tap("#vk-out button"); pg.wait_for_function("() => document.getElementById('vk-out').textContent.includes('unter dem Stein')", timeout=20000)
        ok(not any(GEHEIM_PW in json.dumps(d) or "Stein" in json.dumps(d, ensure_ascii=False) for d in st["pi"]) and not any(GEHEIM_PW in x for x in st["ui"]), f"{name}: Passwort und geheimer Text gehen nie an MoveEye")
        ok(pg.evaluate(breit) and not st["err"] and not st["aussen"], f"{name}: passt, keine Fehler " + str(st["err"] + st["aussen"]))
        ctx.close()
        # the reading page, without WebCrypto (http in the home network)
        ctx, pg, st = pg_neu(vp, mob, weg); tap = pg.tap if mob else pg.click
        pg.add_init_script("Object.defineProperty(Crypto.prototype, 'subtle', {get: () => undefined});")
        pg.goto(base + "/tausch"); pg.wait_for_selector("#tz-geheim", timeout=20000); tap("#tz-geheim"); pg.wait_for_selector(".fx-win iframe[src*='/tausch/geheim']", timeout=15000)
        fr = pg.frame_locator(".fx-win iframe"); fr.locator("#vg-go").wait_for(timeout=20000); pg.wait_for_timeout(700)
        lies = lambda tx, pw: (fr.locator("#vg-in").fill(tx), fr.locator("#vg-pw").fill(pw), fr.locator("#vg-go").click(), fr.locator("#vg-go:enabled").wait_for(timeout=30000), pg.wait_for_timeout(150), fr.locator("#vg-out").inner_text())[-1]
        ok(pg.locator(".fx-bar:visible").count() == 1, f"{name}: Lese-Seite in der gemeinsamen Hülle mit ×")
        ok("Kein geheimer Text" in lies(kurzbefehl(*SEON), "x") and "47." not in fr.locator("main").inner_text(), f"{name}: ein Ort wird dort nicht angezeigt, auch nicht erwähnt")
        ok("unvollständig" in lies(g[:-60], GEHEIM_PW) and "Falsches Passwort" in lies(g, "falsch"), f"{name}: abgeschnitten / falsches Passwort")
        ok("🔓 Schlüssel liegt unter dem Stein 🪨" == lies(g, GEHEIM_PW), f"{name}: Lese-Seite liest ihn, auch ohne WebCrypto (http)")
        pg.screenshot(path=os.path.join(bilder, f"lesen_{name}.png"))
        ok(not st["pi"] and not st["direkt"] and not st["err"] and not st["aussen"] and not any(GEHEIM_PW in x for x in st["ui"] + st["urls"]), f"{name}: Lese-Seite fragt niemanden " + str(st["err"]))
        ctx.close()


def teil_5(pg_neu, base, bilder, breit, handy, eintrag):
    print("5) Kanalleiste, Mehr / Weniger, Ausblenden, eine Karte, Gruppen, Stil", flush=True)
    now = int(time.time())
    M = [{"event": "message", "id": "v%d" % i, "time": now - 700 * i, "message": x} for i, x in enumerate((kurzbefehl(*SEON), "Alles gut hier", zahl(82), kurzbefehl(47.35, 8.16), "Bis später!", "Bin unterwegs", zahl(64)))]
    stil = lambda ctx, s, th: ctx.add_init_script("try{localStorage.setItem('mw-stil','%s');localStorage.setItem('mw-theme','%s');}catch(e){}" % (s, th))
    knoepfe = {"k": [{"i": "📍", "n": "Wo bist du?", "s": "Wo bist du gerade?", "w": True}, {"i": "🔋", "n": "Akku?", "s": "Wie voll ist dein Akku?", "w": True}], "a": {}, "c": ""}
    ctx, pg, st = pg_neu(handy, True, "direkt", merk=eintrag); st["msg"] = M
    ctx.add_init_script("try{localStorage.setItem('versteck-knoepfe',%s)}catch(e){}" % json.dumps(json.dumps(knoepfe)))
    zeilen = lambda: pg.evaluate("() => [...document.querySelectorAll('.nw')].map(x => x.dataset.id)")
    karten = lambda: pg.evaluate("() => [...document.querySelectorAll('.nw')].filter(x => x.querySelector('.vk-map')).map(x => x.dataset.id)")
    knopf = lambda i, wort: pg.locator(".nw[data-id=%s] .bu" % i, has_text=wort).tap()
    kanal = lambda k: pg.tap("#vk-ch [data-k=%s]" % k)
    pg.goto(base + "/tausch/versteck"); pg.wait_for_selector("#vk-map .maplibregl-marker", timeout=30000)
    ok([x.split("\n")[-1] for x in pg.locator("#vk-ch button").all_inner_texts()][0].endswith("Mein Kanal") and pg.locator("#vk-ch button").count() == 5 and pg.get_attribute("#vk-ch [data-k=mein]", "aria-pressed") == "true", "fünf Kanäle, «Mein Kanal» gewählt")
    ok("0px 0px 14px 2px" in pg.evaluate("() => getComputedStyle(document.querySelector('#vk-ch [aria-pressed=true]')).boxShadow"), "der gewählte Kanal leuchtet")
    ok(zeilen() == ["v0", "v1", "v2"] and karten() == ["v0"] and "Mein Kanal (7)" in pg.inner_text("#vk-ub"), "drei neuste, Karte des neusten Ortes offen, Anzahl oben")
    ok("📍 Ort gefunden" in pg.inner_text(".nw[data-id=v0]") and "47.3465, 8.1586" in pg.inner_text(".nw[data-id=v0]") and "Alles gut bei mir" in pg.inner_text(".nw[data-id=v0]"), "Ort: Meldung, Koordinaten und sichtbarer Satz")
    ok(pg.locator("#vk-gp .gr").count() == 3 and pg.locator("#vk-gp details[open]").count() == 0 and pg.locator("#vk-gp .it, #vk-gp a.rw").count() == 7, "drei Gruppen mit sieben Bereichen, alle zu")
    pg.tap("#vk-more"); ok(len(zeilen()) == 7 and pg.inner_text("#vk-more") == "Weniger zeigen", "«Mehr zeigen» zeigt alle")
    knopf("v3", "Karte"); ok(karten() == ["v3"] and "Karte zu" in pg.inner_text(".nw[data-id=v3]") and "Karte zu" not in pg.inner_text(".nw[data-id=v0]"), "ältere Karte direkt unter ihrer Nachricht, nur eine offen")
    knopf("v3", "Karte zu"); ok(karten() == [], "«Karte zu» schliesst sie"); knopf("v0", "Karte"); ok(karten() == ["v0"], "und wieder auf")
    pg.tap("#vk-more"); ok(len(zeilen()) == 3 and pg.inner_text("#vk-more") == "Mehr zeigen", "«Weniger zeigen» schliesst sie wieder")
    n0 = len(st["direkt"]) + len(st["pi"])
    knopf("v1", "Ausblenden"); ok(zeilen() == ["v0", "v2", "v3"] and "Ausgeblendet" in pg.inner_text("#vk-un") and "(6)" in pg.inner_text("#vk-ub"), "einzelne Nachricht ausgeblendet, die nächste rückt nach")
    pg.locator("#vk-un button").tap(); ok(zeilen() == ["v0", "v1", "v2"] and pg.inner_text("#vk-un") == "", "«Rückgängig» holt sie zurück")
    knopf("v1", "Ausblenden"); pg.wait_for_timeout(5000); ok("Rückgängig" in pg.inner_text("#vk-un"), "nach 5 s noch da"); pg.wait_for_timeout(1700); ok(pg.inner_text("#vk-un") == "", "nach 6 s weg")
    ok(len(st["direkt"]) + len(st["pi"]) == n0, "Ausblenden fragt den Server nicht")
    pg.reload(); pg.wait_for_selector(".nw", timeout=20000); ok(zeilen() == ["v0", "v2", "v3"], "nach dem Neuladen immer noch ausgeblendet")
    ok(not any("ausgeblendet" in x for x in st["ui"]), "die Liste der ausgeblendeten bleibt in diesem Browser")
    # the limit of the list and the old ones
    pg.evaluate("() => { const j = Math.round(Date.now() / 1000), l = [['uralt', j - 9 * 86400], ['v2', j - 9 * 86400]]; for (let i = 0; i < 400; i++) l.push(['x' + i, j]); localStorage.setItem('versteck-ausgeblendet', JSON.stringify({mein: l})); }")
    pg.reload(); pg.wait_for_selector(".nw", timeout=20000); l = pg.evaluate("() => JSON.parse(localStorage.getItem('versteck-ausgeblendet')).mein.map(x => x[0])")
    ok(len(l) == 300 and "uralt" not in l, "Liste begrenzt (300), alte von selbst entfernt")
    pg.evaluate("() => localStorage.setItem('versteck-ausgeblendet', '[1')"); pg.reload(); pg.wait_for_selector(".nw", timeout=20000); ok(len(zeilen()) == 3, "kaputte Liste stört nicht")
    # the four other channels
    for k, wort, n in (("alarm", "Alarm (5)", 5), ("info", "Info (2)", 2), ("geraet", "Gerät (5)", 5)):
        kanal(k); pg.wait_for_function("w => document.getElementById('vk-ub').textContent.includes(w)", arg=wort, timeout=10000)
        ok(pg.locator("#vk-quick").is_hidden() and pg.locator("#vk-gp").is_hidden() and len(zeilen()) == min(n, 3) and pg.locator("#vk-more").is_visible() == (n > 3) and karten() == [] and "Ort gefunden" not in pg.inner_text("#vk-list"), f"{k}: nur die Nachrichten, ohne Knöpfe, Gruppen, Karte")
    ok("<b>zwei</b>" in pg.inner_text("#vk-list") and pg.locator("#vk-list b").count() == 0, "fremder Text bleibt Text")
    knopf("geraet0", "Ausblenden"); ok("geraet0" not in zeilen(), "auch dort einzeln ausblenden"); pg.locator("#vk-un button").tap()
    pg.tap("#vk-re"); pg.wait_for_timeout(400); ok(st["pi"][-1] == {"action": "topic", "k": "geraet", "lang": "de"} and all(d["action"] == "topic" for d in st["pi"]), "Aktualisieren holt nur diesen Kanal, der Browser nennt nur die Kennung")
    pg.wait_for_timeout(300); pg.screenshot(path=os.path.join(bilder, "kanal_geraet_390.png"), full_page=True)
    kanal("claude"); pg.wait_for_function("() => document.getElementById('vk-list').textContent.includes('ausgeschaltet')", timeout=10000); ok(len(zeilen()) == 0, "Themen aus: klare Meldung")
    kanal("mein"); ok(len(zeilen()) == 3 and karten() == ["v0"] and pg.locator("#vk-quick").is_visible() and pg.locator("#vk-gp").is_visible(), "zurück bei «Mein Kanal»: alles wieder da")
    ok(pg.evaluate(breit) and not [e for e in st["err"]] and not st["aussen"], "passt, keine Fehler " + str(st["err"] + st["aussen"]))
    ctx.close()
    # the three looks (compared with the approved draft by eye): in the shell, 390 px
    for name, s, th in (("apple_dunkel", "apple", "dark"), ("apple_hell", "apple", "light"), ("klassisch", "classic", "dark"), ("klassisch_hell", "classic", "light")):
        ctx, pg, st = pg_neu(handy, True, "direkt", merk=eintrag); st["msg"] = M; stil(ctx, s, th)
        ctx.add_init_script("try{localStorage.setItem('versteck-knoepfe',%s)}catch(e){}" % json.dumps(json.dumps(knoepfe)))
        pg.goto(base + "/more"); pg.wait_for_selector("a[href='/tausch']", timeout=20000); pg.wait_for_timeout(1500); pg.evaluate("() => document.querySelector(\"a[href='/tausch']\").click()")
        fr = pg.frame_locator(".fx-win iframe"); fr.locator("#tz-versteck").wait_for(timeout=20000); pg.wait_for_timeout(800); fr.locator("#tz-versteck").tap()          # the way of the owner: Mehr -> Rucksack
        fr.locator("#vk-map .maplibregl-marker").wait_for(timeout=30000); pg.wait_for_timeout(2500)
        fv = [f for f in pg.frames if "/tausch/versteck" in f.url][0]
        ok(fv.evaluate("() => document.documentElement.classList.contains('mw-apple')") == (s == "apple") and pg.locator(".fx-x:visible").count() == 1 and fr.locator("#vk h2").is_hidden() and fr.locator(".vk-back").is_hidden(), f"{name}: Stil folgt dem Schalter, genau ein ×, Titel nur einmal")
        pg.screenshot(path=os.path.join(bilder, f"vergleich_{name}.png"))
        fv.evaluate("() => { document.querySelectorAll('#vk-gp .gr').forEach(d => { d.open = true; }); document.getElementById('vk-gp').scrollIntoView(); }"); pg.wait_for_timeout(500)
        pg.screenshot(path=os.path.join(bilder, f"vergleich_{name}_gruppen.png"))
        fr.locator("#vk-read").tap(); fr.locator("#vg-go").wait_for(timeout=20000); pg.wait_for_timeout(900); fg = [f for f in pg.frames if "/tausch/geheim" in f.url][0]      # one level deeper: the reading page
        fr.locator("#vg-in").fill("Heute gibt es Suppe"); fr.locator("#vg-go").tap(); pg.wait_for_timeout(200)
        ok(fg.evaluate("() => document.documentElement.classList.contains('mw-apple')") == (s == "apple") and pg.locator(".fx-x:visible").count() == 1 and fr.locator("#vk h2").is_hidden() and fr.locator(".vk-back").is_hidden() and fg.evaluate(breit) and "Kein geheimer Text" in fr.locator("#vg-out").inner_text(),
           f"{name}: Lese-Seite im gleichen Stil, genau ein ×")
        pg.screenshot(path=os.path.join(bilder, f"geheim_{name}.png"))
        ok(fg.evaluate(breit) and not st["err"], f"{name}: passt, keine Fehler " + str(st["err"])); ctx.close()


def ohne_zip(datei):
    """ohne Zusatz-ZIP: MoveEye lädt trotzdem, die Weiterleitung bleibt gesperrt für andere"""
    d = tempfile.mkdtemp(prefix="mw_versteck_z_"); z = os.path.join(d, os.path.basename(datei)); shutil.copy(datei, z)
    prog = ("import sys; ns = {'__name__': 'x', '__file__': sys.argv[1]}; exec(compile(open(sys.argv[1], encoding='utf-8').read(), sys.argv[1], 'exec'), ns); "
            "assert not ns['role_allows']('family', '/api/versteck', 'POST', {}); print('GUT', bool(ns['VK_PAGE']))")
    r = subprocess.run([sys.executable, "-W", "ignore", "-c", prog, z], capture_output=True, text=True, timeout=300, cwd=d, env=dict(os.environ, MOTIONWATCH_HOME=d, HOME=d))
    ok("GUT" in r.stdout, "Start ohne Zusatz-ZIP " + (r.stdout.strip()[-40:] if "GUT" in r.stdout else r.stderr[-400:]))
    shutil.rmtree(d, ignore_errors=True)


def zahl(n, vor="Alles in Ord", nach="nung hier"):
    return vor + "".join(format(int(c), "04b") for c in "%03d" % n).replace("0", "\u200b").replace("1", "\u200c") + nach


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
    teil_1b(ns)
    teil_2(datei, ns, home)
    ohne_zip(datei)
    if not a.ohne_browser:
        teil_3(datei, a.bilder or tempfile.mkdtemp(prefix="versteck_bilder_"))
    shutil.rmtree(home, ignore_errors=True)
    print("Versteck-Test:", "OK" if not FEHLER else "%d Fehler: %s" % (len(FEHLER), " · ".join(FEHLER)))
    sys.stdout.flush()
    os._exit(1 if FEHLER else 0)


if __name__ == "__main__":
    main()
