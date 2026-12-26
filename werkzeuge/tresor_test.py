#!/usr/bin/env python3
"""Test «🔐 Tresor» im Digitalen Rucksack (Teile 639zzzzzzzzzzzzzma / mb / mc, Besitzer 24.12.2026 00:17).

  1) Verschlüsselung: Code vom Papier, Stücke, jede Änderung / Vertauschung / Kürzung fällt auf, nie eine Nonce zweimal, feste Prüfwerte.
  2) Rechte: alle Rollen sehen die geschlossene Kachel, Gäste nur den Hinweis; App-Schlüssel nie; ohne https nur am Gerät selbst; Einrichten nur
     der Administrator; eine Sitzung gilt nur für die Person, die geöffnet hat; der Administrator kommt ohne Passwort nicht hinein.
  3) Ablauf: Dateien in Stücken, Notizen, Zugänge, Papierkorb 30 Tage, Schliessen nach 5 Min., falsche Versuche (Wartezeit, Neustart, Push).
  4) Notfall-Code: Push, Protokoll, neuer Code erst nach der Bestätigung; Passwort ändern ohne Neuverschlüsseln.
  5) Sicherung: herunterladen, mit werkzeuge/tresor_oeffnen.py öffnen, einspielen, beschädigte Dateien ändern nichts.
  6) «MoveEye sichern»: Inhalt, nur bei Änderung, letzte 5, zurückspielen.
  7) Stromausfall an jeder Stelle des Schreibens: danach geht der Tresor auf, alt oder neu, nie halb.
  8) Nichts im Klartext: weder auf dem Laufwerk (auch während des Hochladens) noch in Protokoll, Einstellungen, Push oder Diagnose.
  10) Funde der Sicherheitsprüfung: beschädigte Liste löscht nie, getrennte Wartezeit für den Notfall-Code, Push, Namensvetter, Speicher, lange Namen.
  9) Browser (390 px, iPad; nicht mit --ohne-browser): einrichten, Papier, hochladen, ansehen, schliessen, Notfall, 5 Sprachen.
Alle Namen, Passwörter und Inhalte hier sind erfunden.

  python3 -W ignore werkzeuge/tresor_test.py [--ohne-browser] [--datei X.py] [--bilder ORDNER]
"""
import argparse
import base64
import glob
import io
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HIER)
sys.path.insert(0, HIER)
FEHLER = []
PW, PW2 = "erfunden Tresor äöü 42", "zweites-Erfundenes-77"
GEHEIM = "GEHEIMMARKE"                                       # steht in jedem Namen und Inhalt: darf nirgends im Klartext auftauchen
ADMIN = "Admin-Tresor-123"


def ok(c, what):
    print(("  ✓ " if c else "  ✗ ") + what, flush=True)
    if not c:
        FEHLER.append(what)
    return c


def wirft(fn, *a, **k):
    try:
        fn(*a, **k)
    except Exception as e:
        return getattr(e, "key", type(e).__name__)
    return ""


class Mw:
    """ein MoveEye im Prozess mit eigenem Datenordner"""
    def __init__(self, datei, home):
        os.environ["MOTIONWATCH_HOME"] = home
        self.home = home
        self.ns = ns = {"__name__": "mw_tresor_test", "__file__": datei}
        exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
        ns["DATA_DIR"] = home
        self.logs, self.push = [], []
        ns["log_event"] = lambda *x, **k: self.logs.append(" ".join(str(v) for v in x))
        ns["log_quiet"] = lambda *x, **k: self.logs.append("quiet " + " ".join(str(v) for v in x))
        ns["tausch_push_send"] = lambda txt, *a, **k: self.push.append(txt)
        ns["wifi_backend"] = lambda: ""
        ns["CFG"].update(https_extra=False, lang="de", tausch_on=True, tausch_free_gb=0.001, storage_path="")
        self.scrypt()

    def scrypt(self):
        self.ns["TRS_KDF"].update(n=1 << 14)                  # (schnell; die echten Werte prüft Teil 1)

    def web(self, leute=()):
        ns = self.ns
        assert ns["web_pw_set"](ADMIN)[0]
        for nm, role in leute:
            k, err = ns["users_action"]({"action": "add", "name": nm, "password": nm.lower() + "-pass-12", "role": role})
            assert k, err
        ws = ns["WebStream"](None)
        ws._serve = lambda app, ctx: None
        ws.start()
        self.c = ws.app.test_client(use_cookies=False)
        self.H = {n: {"Authorization": "Basic " + base64.b64encode(f"{n}:{p}".encode()).decode()}
                  for n, p in [(nm, nm.lower() + "-pass-12") for nm, _r in leute] + [("admin", ADMIN)]}
        return self

    def post(self, wer, d, tok="", **k):
        h = dict(self.H.get(wer, {}), **({"X-Tresor": tok} if tok else {}))
        h.update(k.pop("headers", {}))
        r = self.c.post("/api/tresor", json=dict({"lang": "de"}, **d), headers=h, **k)
        self.letzte = r                                      # (die ganze Antwort, für die Kopfzeilen)
        return dict(r.get_json(silent=True) or {}, _c=r.status_code)

    def hoch(self, wer, tok, name, data):
        s = self.post(wer, {"action": "up_start", "n": name, "size": len(data)}, tok)
        if not s.get("ok"):
            return s
        for a in range(0, len(data), s["chunk"]):
            r = self.c.post("/api/tresor/chunk?up=%s&off=%d" % (s["up"], a), data=data[a:a + s["chunk"]], headers=dict(self.H[wer], **{"X-Tresor": tok}))
            assert r.get_json()["ok"], r.data
        return self.post(wer, {"action": "up_finish", "up": s["up"]}, tok)

    def datei(self, wer, tok, fid):
        return self.c.get("/api/tresor/file/" + fid, headers=dict(self.H[wer], **{"X-Tresor": tok}))


def alles_lesen(ordner):
    out = b""
    for d, _x, fs in os.walk(ordner):
        for f in fs:
            out += f.encode() + b"\n" + open(os.path.join(d, f), "rb").read()
    return out


def teil_1(m):
    print("1) Verschlüsselung", flush=True)
    ns = m.ns
    ok(bool(ns["tresor_selftest"]()) and bool(ns["tresor_wege_selftest"]()) and bool(ns["tresor_seite_selftest"]()), "Selbsttests der drei Teile")
    quelle = open(glob.glob(os.path.join(ROOT, "quelle", "639zzzzzzzzzzzzzma_*.py"))[0], encoding="utf-8").read()
    ok('TRS_KDF = {"n": 1 << 17, "r": 8, "p": 1}' in quelle, "scrypt n = 131072, r = 8, p = 1 im Programm")
    import hashlib
    import hmac as hm
    from cryptography.hazmat.primitives.kdf.hkdf import HKDF
    from cryptography.hazmat.primitives import hashes
    mk, salt = bytes(range(32)), bytes(range(50, 82))
    ok(ns["trs_hkdf"](mk, salt, b"abc") == HKDF(hashes.SHA256(), 32, salt, b"abc").derive(mk), "HKDF gleich wie die Bibliothek «cryptography»")
    n0 = set()
    for _i in range(300):
        h = ns["trs_blob_head"](b"F", "11" * 16)
        n0.add(ns["trs_blob_key"](mk, "22" * 16, h))
    ok(len(n0) == 300, "jedes Schreiben hat einen eigenen Schlüssel (nie eine Nonce doppelt)")
    codes = {ns["trs_code_new"]() for _ in range(500)}
    ok(len(codes) == 500 and all(re.fullmatch(r"([0-9A-HJKMNP-TV-Z]{4}-){6}[0-9A-HJKMNP-TV-Z]{4}", c) for c in codes), "Notfall-Codes: 7 Gruppen zu 4 Zeichen, 130 Bit Zufall")
    c = codes.pop()
    faul = sum(1 for i in range(len(c)) if c[i] != "-" and ns["trs_code_clean"](c[:i] + ("7" if c[i] != "7" else "8") + c[i + 1:]))
    ok(faul <= 1, "Tippfehler im Code fallen auf (%d von 28 nicht)" % faul)
    CH = ns["TRS_CHUNK"]
    d = os.urandom(CH * 2 + 77)
    a, b = ns["trs_pack"](mk, "22" * 16, b"F", "aa" * 16, d), ns["trs_pack"](mk, "22" * 16, b"F", "bb" * 16, d)
    lies = lambda x, fid="aa" * 16, vid="22" * 16, k=mk, art=b"F": b"".join(ns["trs_stream"](io.BytesIO(x), len(x), k, vid, art, fid))
    ok(lies(a) == d, "hin und zurück (2 MB + 77 Bytes)")
    K, P = 56, CH + 16
    s = [a[K:K + P], a[K + P:K + 2 * P], a[K + 2 * P:]]
    boes = {"Stücke vertauscht": a[:K] + s[1] + s[0] + s[2], "letztes Stück weg": a[:K] + s[0] + s[1], "Stück verdoppelt": a[:K] + s[0] + s[0] + s[1] + s[2],
            "Stück aus anderer Datei": a[:K] + b[K:K + P] + s[1] + s[2], "etwas angehängt": a + b"x", "leer": b"", "nur Kopf": a[:K], "Salt geändert": a[:30] + bytes([a[30] ^ 1]) + a[31:]}
    boes.update({"Bit %d" % i: a[:i] + bytes([a[i] ^ 1]) + a[i + 1:] for i in (4, 8, K, K + CH, K + P + 5, len(a) - 1)})
    ok(not [k for k, x in boes.items() if not wirft(lies, x)], "jede Änderung fällt auf: " + ", ".join(boes))
    ok(all([wirft(lies, a, "bb" * 16), wirft(lies, b), wirft(lies, a, "aa" * 16, "33" * 16), wirft(lies, a, k=bytes(32)), wirft(lies, a, art=b"L")]), "falsche Nummer, falscher Tresor, falscher Schlüssel, falsche Art")


def teil_2_4(m, datei):
    ns, c = m.ns, m.c
    print("2) Rechte", flush=True)
    leute = ("Anna", "Kim", "Ida", "Fritz", "Vera")
    G = {"environ_base": {"REMOTE_ADDR": "192.0.2.7"}}
    ok(all(c.get("/tausch/tresor", headers=m.H[n]).status_code == 200 for n in leute + ("admin",)), "alle Rollen sehen die Seite (auch Kind, Freund, «Nur ansehen»)")
    ok(c.get("/tausch/tresor").status_code == 401 and c.post("/api/tresor", json={"action": "open"}).status_code == 401, "ohne Anmeldung nichts")
    ok("tz-tresor" in c.get("/tausch", headers=m.H["Anna"]).get_data(as_text=True), "Kachel im Rucksack")
    z = lambda wer, **k: c.get("/api/tresor", headers=dict(m.H[wer], **k.pop("h", {})), **k).get_json()
    ok(z("Anna")["ok"] and not z("Anna")["have"] and not z("Anna")["admin"], "Zustand: kein Tresor")
    r = z("admin", **G)
    ok(not r["ok"] and "https" in r["error"], "http aus dem Netz: abgewiesen mit Hinweis")
    ok(m.post("admin", {"action": "setup", "password": PW, "sure": True}, **G)["_c"] == 403, "http aus dem Netz: auch kein Einrichten")
    ok(z("admin", base_url="https://moveeye.example", **G)["ok"], "https aus dem Netz geht")
    ok(not z("admin", h={"X-Forwarded-For": "192.0.2.9", "X-Forwarded-Proto": "http"})["ok"] and not z("admin", h={"X-Forwarded-For": "192.0.2.9"})["ok"]
       and z("admin", h={"X-Forwarded-For": "192.0.2.9", "X-Forwarded-Proto": "https"})["ok"], "Weiterleitung auf dem Gerät nur, wenn sie https sagt")
    r = z("admin", h={"X-Forwarded-Proto": "https"}, **G)
    ok(not r["ok"], "eine Kopfzeile von aussen täuscht kein https vor")
    ok(m.post("Anna", {"action": "setup", "password": PW, "sure": True})["_c"] == 403, "Einrichten nur der Administrator")
    ok(m.post("admin", {"action": "setup", "password": "zu kurz", "sure": True})["_c"] == 400 and m.post("admin", {"action": "setup", "password": PW})["_c"] == 400
       and not z("Anna")["have"], "zu kurzes Passwort / ohne Bestätigung: kein Tresor")
    g = ns["tausch_guest_html"]("x")
    ok('id="g-tresor"' in g and "/tausch/tresor" not in g and "/api/tresor" not in g, "Gäste sehen nur, dass es ihn gibt")
    k_ = ns["appkey_create"]("Test")
    key = next(x for x in (k_ if isinstance(k_, tuple) else (k_,)) if isinstance(x, str) and len(x) > 15)
    KH = {"X-MoveEye-Key": key}
    ok(c.get("/api/state", headers=KH).status_code == 200 and all(c.open(p, method=me, headers=KH, json={"action": "open"} if me == "POST" else None).status_code == 403 for me, p in
       (("GET", "/tausch/tresor"), ("GET", "/api/tresor"), ("POST", "/api/tresor"), ("POST", "/api/tresor/chunk?up=x&off=0"), ("GET", "/api/tresor/file/" + "a" * 32), ("GET", "/api/tresor/sicherung/x"))), "App-Schlüssel: überall nein")

    print("3) Ablauf", flush=True)
    r = m.post("admin", {"action": "setup", "password": PW, "sure": True})
    ok(r["ok"] and r["code"] and "<svg" in r["qr"] and r["left"] == 300, "eingerichtet, Code und QR einmal gezeigt")
    A, CODE, kopf = r["token"], r["code"], m.letzte.headers
    warte(m)
    ok(m.post("admin", {"action": "setup", "password": PW, "sure": True})["_c"] == 409, "kein zweiter Tresor darüber")
    ok(kopf["Cache-Control"] == "no-store" and "Set-Cookie" not in kopf, "no-store, kein Cookie")
    ok(m.post("admin", {"action": "list"})["_c"] == 401 and m.post("Anna", {"action": "list"}, A)["_c"] == 401 and m.post("admin", {"action": "list"}, A)["ok"],
       "auch der Administrator nur mit dem Sitzungsschlüssel, der Schlüssel nur für diese Person")
    CH = ns["TRS_CHUNK"]
    D = {"%s_%d.bin" % (GEHEIM, n): ((GEHEIM.encode() * (n // 11 + 1))[:n]) for n in (0, 1, CH - 1, CH, CH + 1, 3 * CH + 500)}
    ids = {}
    for n, x in D.items():
        r = m.hoch("admin", A, n, x)
        ids[n] = r.get("id", "")
    gut = all((lambda q: q.status_code == 200 and q.data == x and int(q.headers["Content-Length"]) == len(x) and q.headers["Cache-Control"] == "no-store")(m.datei("admin", A, ids[n])) for n, x in D.items())
    ok(gut, "Dateien von 0 Byte bis 3 MB: Byte für Byte zurück")
    s = m.post("admin", {"action": "up_start", "n": "x.bin", "size": CH * 2 + 5}, A)
    st = lambda off, b, tok=A, up=None: c.post("/api/tresor/chunk?up=%s&off=%d" % (up or s["up"], off), data=b, headers=dict(m.H["admin"], **{"X-Tresor": tok}))
    q = b"q" * CH
    w = [st(CH, q).status_code, st(0, b"kurz").status_code, st(0, q).status_code, st(0, q).get_json()["have"], st(CH, q).status_code, st(CH * 2, b"q" * 9).status_code]
    ok(w == [400, 400, 200, CH, 200, 400] and m.post("admin", {"action": "up_finish", "up": s["up"]}, A)["_c"] == 409, "Stücke: falsche Reihenfolge / Länge nein, doppelt gesendet zählt einmal, unvollständig wird nicht fertig")
    ok(st(0, q, "falsch").status_code == 401 and c.post("/api/tresor/chunk?up=x&off=0", data=b"z" * (CH + 70000), headers=m.H["admin"]).status_code == 413, "Stücke nur mit offener Sitzung, zu grosse vor dem Lesen abgewiesen")
    m.post("admin", {"action": "up_abort", "up": s["up"]}, A)
    ok(not glob.glob(os.path.join(m.home, "tresor", "f", "*.teil")), "abgebrochener Upload: halbe Datei weg")
    n1 = m.post("admin", {"action": "save", "k": "note", "n": GEHEIM + " Notiz", "x": GEHEIM + "\nZeile 2"}, A)
    l1 = m.post("admin", {"action": "save", "k": "login", "n": GEHEIM + " Bank", "u": GEHEIM + "u", "p": GEHEIM + "p", "url": "https://bank.example", "x": ""}, A)
    L = m.post("admin", {"action": "list"}, A)
    lg = next(i for i in L["items"] if i["id"] == l1["id"])
    ok({i["n"] for i in L["items"] if i["k"] == "file"} == set(D) and m.post("admin", {"action": "up_start", "n": "../..", "size": 1}, A)["_c"] == 400, "Namen in der Liste, ein leerer Name wird abgewiesen")
    m.post("admin", {"action": "rename", "id": ids["%s_0.bin" % GEHEIM], "n": "a/b/%s_0.bin" % GEHEIM}, A)
    ok(any(i["n"] == GEHEIM + "_0.bin" for i in m.post("admin", {"action": "list"}, A)["items"]), "umbenennen: nur der letzte Teil eines Pfads")
    ok(lg["pw"] is True and GEHEIM + "p" not in json.dumps(L) and "Zeile 2" not in json.dumps(L), "Liste ohne Passwort und Notiztext")
    ok(m.post("admin", {"action": "get", "id": l1["id"]}, A)["p"] == GEHEIM + "p" and m.post("admin", {"action": "get", "id": n1["id"]}, A)["text"] == GEHEIM + "\nZeile 2", "einzeln auf Verlangen")
    m.post("admin", {"action": "save", "k": "note", "id": n1["id"], "n": GEHEIM + " Notiz", "x": "neu"}, A)
    ok(m.post("admin", {"action": "get", "id": n1["id"]}, A)["text"] == "neu" and m.post("admin", {"action": "save", "k": "note", "n": " ", "x": "a"}, A)["_c"] == 400, "Notiz ändern; ohne Namen nicht")
    gross = m.post("admin", {"action": "save", "k": "note", "n": "lang", "x": GEHEIM * 10000}, A)
    r = c.post("/api/tresor", json={"action": "get", "id": gross["id"]}, headers=dict(m.H["admin"], **{"X-Tresor": A, "Accept-Encoding": "gzip"}))
    ok(r.headers.get("Content-Encoding") == "identity" and GEHEIM.encode() in r.data and not any(GEHEIM.encode() in __import__("gzip").decompress(v) for v in ns["_GZ_CACHE"].values()), "grosse Antworten nie im Zwischenspeicher des Web-Servers")
    m.post("admin", {"action": "trash", "id": gross["id"]}, A)
    f1 = ids["%s_1.bin" % GEHEIM]
    m.post("admin", {"action": "trash", "id": f1}, A)
    ok(next(i for i in m.post("admin", {"action": "list"}, A)["items"] if i["id"] == f1).get("del") and m.datei("admin", A, f1).status_code == 200, "Papierkorb: noch da")
    m.post("admin", {"action": "untrash", "id": f1}, A)
    ok(m.post("admin", {"action": "purge", "id": f1}, A)["_c"] == 404, "endgültig löschen nur aus dem Papierkorb")
    m.post("admin", {"action": "trash", "id": f1}, A)
    with ns["TRS"]["lock"]:
        s_ = list(ns["TRS"]["ses"].values())[0]
        with ns["trs_change"](s_) as x:
            next(i for i in x["items"] if i["id"] == f1)["del"] -= 31 * 86400
    ns["_trs_tidy"](s_)
    ok(m.datei("admin", A, f1).status_code == 404 and not os.path.exists(os.path.join(m.home, "tresor", "f", f1 + ".mwt")) and any(i["id"] == gross["id"] for i in m.post("admin", {"action": "list"}, A)["items"]), "nach 30 Tagen weg, Jüngeres bleibt")
    ok(m.post("admin", {"action": "get", "id": "../../x"}, A)["_c"] == 404 and m.datei("admin", A, "..%2f..%2ftresor").status_code in (404, 400), "fremde Nummern / Pfade")
    s_["last"] -= 200
    v = m.post("admin", {"action": "left"}, A)["left"]
    ok(95 <= v <= 100 and m.post("admin", {"action": "touch"}, A)["left"] == 300, "Restzeit: Nachsehen verlängert nicht, Tun schon")
    s_["last"] -= 301
    ok(m.post("admin", {"action": "list"}, A).get("closed") is True and not ns["TRS"]["ses"] and ns["TRS"]["idx"] is None and not any(s_["mk"]), "nach 5 Min. zu: Schlüssel überschrieben, Liste vergessen")
    A = m.post("admin", {"action": "open", "password": PW})["token"]
    s_ = list(ns["TRS"]["ses"].values())[0]; s_["last"] -= 301
    time.sleep(4.5)
    ok(not ns["TRS"]["ses"] and ns["TRS"]["idx"] is None, "auch ohne Anfrage von selbst zu")
    A = m.post("admin", {"action": "open", "password": PW})["token"]
    c.post("/api/tresor", json={"action": "close", "token": A}, headers=m.H["admin"])
    ok(m.post("admin", {"action": "list"}, A)["_c"] == 401, "«Jetzt schliessen» / Verlassen der Seite")

    falsch = lambda wer: m.post(wer, {"action": "open", "password": "falsch-falsch-1"})
    r = [falsch("Anna") for _ in range(3)]
    ok([x["_c"] for x in r] == [403] * 3 and r[2]["wait"] == 5, "drei freie Versuche, dann 5 s warten")
    v0 = falsch("Anna")
    ok(v0["_c"] == 429 and m.post("Anna", {"action": "open", "password": PW})["_c"] == 429, "während der Wartezeit geht auch das richtige nicht")
    F = ns["TRS"]["fails"]["anna"]
    warten = []
    for _i in range(6):
        F["t"] -= 1000
        warten.append(falsch("Anna")["wait"])
    ok(warten == [10, 20, 40, 80, 160, 320], "Wartezeit steigt: %s" % warten)
    ok(sum("falsche Versuche" in p and "Anna" in p for p in m.push) == 1 and ns["trs_wait"]("@admin") == 0 and m.post("admin", {"action": "open", "password": PW})["ok"], "Push nach 5; die anderen sind nicht gesperrt")
    F["n"] = 90; F["t"] = time.time()
    ns["_trs_fails_save"](); ns["TRS"]["fails"] = None
    ok(890 <= ns["trs_wait"]("anna") <= 900, "übersteht einen Neustart, höchstens 15 Min.")
    ns["TRS"]["fails"]["anna"]["t"] += 1e6
    ok(ns["trs_wait"]("anna") <= 900, "verstellte Uhr sperrt nicht aus")
    ns["TRS"]["fails"]["anna"]["t"] = time.time() - 901
    erg = []
    th = [threading.Thread(target=lambda: erg.append(wirft(ns["trs_open"], "falsch-falsch-2", "", "anna", "Anna"))) for _ in range(5)]
    [t.start() for t in th]; [t.join() for t in th]
    ok(sum(e == "Wrong password or code." for e in erg) == 1, "fünf gleichzeitige Versuche: nur einer zählt")
    ns["TRS"]["fails"]["anna"]["t"] = time.time() - 901
    r = m.post("Anna", {"action": "open", "password": PW})
    ok(r["ok"] and ns["trs_wait"]("anna") == 0 and "anna" not in ns["TRS"]["fails"], "richtiges Passwort setzt alles zurück")
    m.post("Anna", {"action": "close"}, r["token"])

    print("4) Notfall-Code und Passwort", flush=True)
    vor = len(m.push)
    ok(m.post("Kim", {"action": "open", "code": CODE[:-1] + ("0" if CODE[-1] != "0" else "1")})["_c"] == 400 and ns["trs_wait"]("kim") == 0 and "kim" not in (ns["TRS"]["fails"] or {}), "Tippfehler zählt nicht als Versuch")
    r = m.post("Kim", {"action": "open", "code": " " + CODE.lower().replace("-", "  ")})
    N = r.get("token")
    ok(r["ok"] and len(m.push) == vor + 1 and "Notfall-Code" in m.push[-1] and "Kim" in m.push[-1] and any("EMERGENCY CODE" in x for x in m.logs), "Familie öffnet mit dem Papier: Push und Protokoll")
    L = m.post("Kim", {"action": "list"}, N)
    ok(L["used"] > 0 and L["mode"] == "nf" and any(e["a"] == "open_nf" for e in L["log"]) and m.datei("Kim", N, ids["%s_%d.bin" % (GEHEIM, CH)]).data == D["%s_%d.bin" % (GEHEIM, CH)], "alles lesbar, im Tresor vermerkt")
    neu = m.post("Kim", {"action": "code_new"}, N)["code"]
    ok(m.post("Anna", {"action": "open", "code": neu})["_c"] == 403 and m.post("Anna", {"action": "open", "code": CODE})["ok"], "neuer Code gilt erst nach der Bestätigung, bis dahin der alte")
    m.post("Kim", {"action": "code_ok"}, N)
    ok(m.post("Anna", {"action": "open", "code": CODE})["_c"] == 403 and m.post("Anna", {"action": "open", "code": neu})["ok"], "danach nur noch der neue")
    vorher = {p: os.path.getmtime(p) for p in glob.glob(os.path.join(m.home, "tresor", "f", "*.mwt"))}
    A = m.post("admin", {"action": "open", "password": PW})["token"]
    ok(m.post("admin", {"action": "password", "old": "falsch-falsch-3", "password": PW2}, A)["_c"] == 403 and m.post("admin", {"action": "password", "old": PW, "password": "kurz"}, A)["_c"] == 400, "Passwort ändern: altes muss stimmen, neues lang genug")
    r = m.post("admin", {"action": "password", "old": PW, "password": PW2}, A)
    ok(r["ok"] and m.post("Kim", {"action": "list"}, N)["_c"] == 401 and m.post("admin", {"action": "list"}, A)["ok"], "geändert, andere offene Sitzungen zu")
    ok(m.post("Vera", {"action": "open", "password": PW})["_c"] == 403 and m.post("Vera", {"action": "open", "password": PW2})["ok"], "nur noch das neue Passwort öffnet")
    ok({p: os.path.getmtime(p) for p in vorher} == vorher and not os.path.exists(os.path.join(m.home, "tresor", "tresor.json.alt")), "keine Datei neu geschrieben, die alte Einpackung ist weg")
    N = m.post("Kim", {"action": "open", "code": neu})["token"]
    ok(m.post("Kim", {"action": "password", "password": PW}, N)["ok"] and m.post("Anna", {"action": "open", "password": PW})["ok"], "mit dem Notfall-Code geht ein neues Passwort ohne das alte")
    for h in list(ns["TRS"]["ses"]):
        with ns["TRS"]["lock"]:
            ns["_trs_end"](h)
    ns["TRS"]["fails"].clear(); ns["_trs_fails_save"]()
    return neu, D, ids


def warte(m, s=15):
    t0 = time.time()
    while time.time() - t0 < s and any(t.name == "tresor-sichern" for t in threading.enumerate()):
        time.sleep(0.05)


def werkzeug(pfad, geheim, *arg):
    r = subprocess.run([sys.executable, os.path.join(HIER, "tresor_oeffnen.py"), pfad] + list(arg), input=geheim + "\n", capture_output=True, text=True, timeout=300, cwd=tempfile.gettempdir())
    return r.returncode, r.stdout + r.stderr


def teil_5(m, code, D, ids, datei):
    print("5) Sicherung", flush=True)
    ns = m.ns
    A = m.post("admin", {"action": "open", "password": PW})["token"]
    warte(m)
    m.post("admin", {"action": "save", "k": "login", "n": "../" + GEHEIM, "u": "ü", "p": GEHEIM + "pw", "x": ""}, A)
    u = m.post("admin", {"action": "backup"}, A)["url"]
    ok(m.c.get(u, headers=m.H["Anna"]).status_code == 404 and m.c.get(u).status_code == 401 and m.c.get("/api/tresor/sicherung/falsch", headers=m.H["admin"]).status_code == 404, "Adresse gilt nur für diese Person")
    r = m.c.get(u, headers=m.H["admin"])
    b = r.data
    ok(r.status_code == 200 and len(b) == int(r.headers["Content-Length"]) and ns["TRS"]["pin"] == 0 and "moveeye_tresor_" in r.headers["Content-Disposition"], "heruntergeladen (%d KB), Grösse stimmt" % (len(b) // 1024))
    ok(m.post("admin", {"action": "list"}, A)["backup"] > time.time() - 60, "Zeitpunkt vermerkt")
    ok(GEHEIM.encode() not in b, "nichts im Klartext in der Datei")
    tmp = tempfile.mkdtemp(prefix="mw_tresor_s_")
    p = os.path.join(tmp, "s.tar"); open(p, "wb").write(b)
    k, o = werkzeug(p, PW)
    ok(k == 0 and GEHEIM + "_0.bin" in o, "Hilfsprogramm zeigt die Liste (ohne MoveEye)")
    z = os.path.join(tmp, "ziel")
    k, o = werkzeug(p, code, "--code", "--ziel", z)
    ok(k == 0 and all(open(os.path.join(z, "Dateien", n), "rb").read() == x for n, x in D.items() if not n.endswith("_1.bin")), "Hilfsprogramm mit Notfall-Code: alle Dateien gleich" + ("" if k == 0 else " " + o[-300:]))
    ok(GEHEIM + "pw" in open(os.path.join(z, "Zugaenge.txt"), encoding="utf-8").read() and os.path.exists(os.path.join(z, "Notizen")) and not os.path.exists(os.path.join(tmp, GEHEIM)), "Zugänge und Notizen dabei, kein Name führt aus dem Ordner")
    ok(werkzeug(p, "falsch-falsch-1")[0] == 1 and werkzeug(os.path.join(m.home, "tresor"), PW)[0] == 0, "falsches Passwort nein; auch direkt der Ordner vom Laufwerk")

    # ein neues Gerät: einspielen
    m2 = Mw(datei, tempfile.mkdtemp(prefix="mw_tresor_neu_")).web([("Anna", "family")])

    def ein(mm, wer, data, geh, tok=""):
        s = mm.post(wer, {"action": "imp_start", "size": len(data)}, tok)
        if not s.get("ok"):
            return s
        for a in range(0, len(data), s["chunk"]):
            q = mm.c.post("/api/tresor/chunk?imp=1&up=%s&off=%d" % (s["up"], a), data=data[a:a + s["chunk"]], headers=dict(mm.H[wer], **({"X-Tresor": tok} if tok else {})))
            if q.status_code != 200:
                return dict(q.get_json(), _c=q.status_code)
        return mm.post(wer, dict({"action": "imp_open"}, **geh), tok)
    ok(ein(m2, "Anna", b, {"password": PW})["_c"] == 403, "einspielen ohne Tresor: nur der Administrator")
    ok(ein(m2, "admin", b, {"password": "falsch-falsch-1"})["_c"] == 403 and not m2.ns["trs_exists"](), "falsches Passwort: nichts geändert")
    kaputt = {"Bit gekippt": b[:len(b) // 2] + bytes([b[len(b) // 2] ^ 1]) + b[len(b) // 2 + 1:], "abgeschnitten": b[:len(b) - 40960], "kein Tar": os.urandom(5000)}
    t = tarfile.open(fileobj=io.BytesIO(b)); ohne = io.BytesIO(); w = tarfile.open(fileobj=ohne, mode="w")
    weg = next(x.name for x in t if x.name.startswith("f/") and x.size > 2000000)
    for x in t.getmembers():
        if x.name != weg:
            w.addfile(x, t.extractfile(x))
    w.close(); kaputt["eine Datei fehlt"] = ohne.getvalue()
    pf = io.BytesIO(); w = tarfile.open(fileobj=pf, mode="w")
    for x in t.getmembers():
        w.addfile(x, t.extractfile(x))
    x = tarfile.TarInfo("../../boese"); x.size = 3; w.addfile(x, io.BytesIO(b"xyz")); w.close(); kaputt["fremder Pfad"] = pf.getvalue()
    m2.ns["TRS"]["fails"] = {}
    r = {k: ein(m2, "admin", x, {"password": PW})["_c"] for k, x in kaputt.items()}
    ok(all(v in (400, 422) for v in r.values()) and not m2.ns["trs_exists"]() and not os.path.exists(os.path.join(m2.home, "..", "boese")), "beschädigte Sicherungen: abgelehnt, nichts geändert %s" % r)
    r = ein(m2, "admin", b, {"code": code})
    ok(r.get("ok") and not os.path.exists(os.path.join(m2.home, "tresor.ein")) and all(m2.datei("admin", r["token"], ids[n]).data == x for n, x in D.items() if not n.endswith("_1.bin")), "auf dem neuen Gerät eingespielt (Notfall-Code), alles gleich")
    ok(any("Notfall-Code" in x for x in m2.push), "auch dabei Push")
    m2.post("admin", {"action": "save", "k": "note", "n": "nur hier", "x": ""}, r["token"])
    ok(ein(m2, "admin", b, {"password": PW})["_c"] == 401, "über einen vorhandenen Tresor nur, wenn er offen ist")
    r2 = ein(m2, "admin", b, {"password": PW}, r["token"])
    alt = glob.glob(os.path.join(m2.home, "tresor.alt-*"))
    ok(r2.get("ok") and len(alt) == 1 and werkzeug(alt[0], PW)[1].count("nur hier") == 1, "der bisherige bleibt beiseitegelegt und lesbar")
    m2.post("admin", {"action": "aside", "sure": True})
    ok(not m2.ns["trs_exists"]() and m2.post("Anna", {"action": "aside", "sure": True})["_c"] == 403 and len(glob.glob(os.path.join(m2.home, "tresor.alt-*"))) == 2 and m2.post("admin", {"action": "setup", "password": PW, "sure": True})["ok"], "beide Codes verloren: beiseitelegen (nur Admin), neu beginnen, nichts gelöscht")
    # Stromausfall genau zwischen den zwei Umbenennungen
    warte(m2)                                                # «MoveEye sichern» schreibt nach dem Einrichten im Hintergrund: sonst läuft es mitten in die Umbenennung (Test-Wettlauf)
    d = os.path.join(m2.home, "tresor"); os.rename(d, os.path.join(m2.home, "tresor.bereit"))
    ok(m2.ns["trs_exists"]() and os.path.isdir(d), "Stromausfall beim Einspielen: der geprüfte neue Tresor rückt nach")
    shutil.rmtree(tmp, ignore_errors=True)
    warte(m2)
    return m2


def teil_6(m):
    print("6) «MoveEye sichern»", flush=True)
    ns = m.ns
    open(os.path.join(m.home, "motionwatch_key.pem"), "w").write("ERFUNDENER SCHLUESSEL " + GEHEIM)
    ns["CFG"].update(hotspot_password=GEHEIM + "-wlan", notify_url="https://ntfy.erfunden.example/" + GEHEIM)
    netze = [{"ssid": "Erfunden-Netz", "id": "u1", "prio": 20}]
    gespeichert = []
    ns.update(wifi_backend=lambda: "nm", _nm_saved=lambda: list(netze), wifi_save=lambda s, p="", v=True: (gespeichert.append((s, p, v)), (True, ""))[1],
              _run=lambda cmd, *a, **k: (0, GEHEIM + "-psk\n", ""))
    A = m.post("admin", {"action": "open", "password": PW})["token"]; warte(m)
    S = m.post("admin", {"action": "list"}, A)["snaps"]
    ok(S and S[0]["why"] == "auto", "beim Öffnen mit dem Passwort von selbst gesichert")
    m.post("admin", {"action": "close"}, A)
    A = m.post("admin", {"action": "open", "password": PW})["token"]; warte(m)
    ok(len(m.post("admin", {"action": "list"}, A)["snaps"]) == len(S), "nichts geändert: keine neue Sicherung")
    ns["CFG"]["hotspot_ssid"] = "Erfunden-neu"
    m.post("admin", {"action": "close"}, A)
    A = m.post("admin", {"action": "open", "password": PW})["token"]; warte(m)
    S2 = m.post("admin", {"action": "list"}, A)["snaps"]
    ok(len(S2) == len(S) + 1, "Einstellung geändert: neue Sicherung")
    i = m.post("admin", {"action": "snap_info", "id": S2[0]["id"]}, A)
    ok(i["wifi"] == 1 and i["files"] >= 1 and i["n"] > 300 and i["users"] >= 5 and GEHEIM not in json.dumps(i), "Übersicht ohne Geheimnisse: %d Einstellungen, %d Benutzer" % (i["n"], i["users"]))
    ns["CFG"].update(hotspot_ssid="Verstellt", hotspot_password="anders-1234", armed=True)
    os.remove(os.path.join(m.home, "motionwatch_key.pem")); netze.clear()
    h0 = ns["CFG"]["web_pw_hash"]; ns["CFG"]["web_pw_hash"] = ""
    ok(m.post("admin", {"action": "snap_restore", "id": S2[0]["id"]}, A)["_c"] == 400, "ohne Bestätigung nicht")
    r = m.post("admin", {"action": "snap_restore", "id": S2[0]["id"], "sure": True}, A)
    ok(r.get("ok") and ns["CFG"]["hotspot_ssid"] == "Erfunden-neu" and ns["CFG"]["hotspot_password"] == GEHEIM + "-wlan" and ns["CFG"]["web_pw_hash"] == h0 and ns["CFG"]["armed"] is True, "zurückgespielt: Einstellungen, Hotspot-Passwort, Anmelde-Hash; der Schutz bleibt, wie er ist")
    ns["CFG"]["armed"] = False
    ok(GEHEIM in open(os.path.join(m.home, "motionwatch_key.pem")).read() and gespeichert == [("Erfunden-Netz", GEHEIM + "-psk", True)], "Schlüsseldatei und WLAN mit Passwort zurück")
    A = m.post("admin", {"action": "open", "password": PW})["token"]
    warte(m)
    for _i in range(6):
        m.post("admin", {"action": "snap"}, A)
    L = m.post("admin", {"action": "list"}, A)
    fs = {os.path.basename(p)[:-4] for p in glob.glob(os.path.join(m.home, "tresor", "f", "*.mwt"))}
    ok(len(L["snaps"]) == 5 and fs == {x["id"] for x in L["snaps"]} | {x["id"] for x in L["items"] if x["k"] == "file"}, "die letzten 5 bleiben, keine Datei zu viel")
    ns["CFG"]["lock_on"] = True
    ok(m.post("admin", {"action": "snap_restore", "id": L["snaps"][0]["id"], "sure": True}, A)["_c"] == 423, "Bedienermodus: kein Zurückspielen")
    ns["CFG"]["lock_on"] = False
    f = os.path.join(m.home, "tresor", "stand.json")
    ns["trs_stand_set"](backup=int(time.time()) - 95 * 86400)
    n = len(m.push)
    ok(ns["trs_remind"]() and not ns["trs_remind"]() and len(m.push) == n + 1 and m.post("admin", {"action": "list"}, A)["due"], "Erinnerung nach 3 Monaten: ein Push, Hinweis im Tresor")
    m.post("admin", {"action": "later"}, A)
    ok(not ns["trs_due"](f) and ns["trs_due"](f, time.time() + 15 * 86400), "«Später» gibt zwei Wochen Ruhe")
    m.post("admin", {"action": "close"}, A)


def teil_7(m):
    print("7) Stromausfall an jeder Stelle", flush=True)
    ns, home = m.ns, m.home
    A = m.post("admin", {"action": "open", "password": PW})["token"]; warte(m)
    for x in range(3):
        m.hoch("admin", A, "basis%d.bin" % x, b"b" * 1000)
    m.post("admin", {"action": "close"}, A)
    basis = tempfile.mkdtemp(prefix="mw_tresor_basis_"); shutil.rmtree(basis); shutil.copytree(os.path.join(home, "tresor"), basis)

    class Strom(BaseException):
        pass
    osm = ns["os"]
    echt = {k: getattr(osm, k) for k in ("replace", "fsync", "remove", "rename")}
    schlecht, stellen = [], 0

    def tun(art, s):
        if art == "hoch":
            u = ns["trs_up_start"](s, "neu.bin", 5)["up"]; ns["trs_up_chunk"](s, u, 0, b"12345"); ns["trs_up_finish"](s, u)
        elif art == "notiz":
            ns["trs_entry"](s, {"k": "note", "n": "neu", "x": "y"})
        elif art == "leeren":
            i = next(i for i in ns["TRS"]["idx"]["items"] if i["n"] == "basis1.bin")
            ns["trs_trash"](s, i["id"]); ns["trs_purge"](s)
        elif art == "passwort":
            ns["trs_pw_change"](s, PW, PW2)
    for art in ("hoch", "notiz", "leeren", "passwort"):
        for k in range(1, 40):
            shutil.rmtree(os.path.join(home, "tresor")); shutil.copytree(basis, os.path.join(home, "tresor"))
            _t, s = ns["trs_open"](PW, "", "admin", "Admin")
            z = {"n": 0}

            def falle(name):
                def f(*a, **kw):
                    z["n"] += 1
                    if z["n"] == k:
                        raise Strom()
                    if z["n"] > k:
                        raise Strom()
                    return echt[name](*a, **kw)
                return f
            for n in echt:
                setattr(osm, n, falle(n))
            aus = False
            try:
                tun(art, s)
            except Strom:
                aus = True
            finally:
                for n, f in echt.items():
                    setattr(osm, n, f)
            with ns["TRS"]["lock"]:                               # der Arbeitsspeicher ist weg
                ns["TRS"]["ups"].clear(); ns["TRS"]["ses"].clear(); ns["TRS"].update(idx=None, idx_dir="", fails=None)
            auf = 0
            for pw in (PW, PW2):
                try:
                    _t, s = ns["trs_open"](pw, "", "admin%d" % k, "Admin"); auf += 1
                    for i in ns["TRS"]["idx"]["items"]:
                        if i["k"] == "file" and len(b"".join(ns["trs_read"](s, i["id"])[1])) != i["z"]:
                            schlecht.append((art, k, "Datei " + i["n"]))
                    if sum(i["n"].startswith("basis") for i in ns["TRS"]["idx"]["items"]) < (2 if art == "leeren" else 3):
                        schlecht.append((art, k, "verloren"))
                    with ns["TRS"]["lock"]:
                        ns["_trs_end"](s["h"])
                except ns["TrsErr"] as e:
                    if e.key != "Wrong password or code.":
                        schlecht.append((art, k, e.key))
            if auf != 1:
                schlecht.append((art, k, "Passwörter, die öffnen: %d" % auf))
            if not aus:
                break
            stellen += 1
    ok(not schlecht and stellen > 15, "%d Stellen: jedes Mal offen, nichts verloren, nichts halb %s" % (stellen, schlecht[:4]))
    shutil.rmtree(os.path.join(home, "tresor")); shutil.copytree(basis, os.path.join(home, "tresor"))
    ns["TRS"]["fails"] = {}; ns["_trs_fails_save"]()
    # Laufwerk voll: klare Meldung, die Liste bleibt wie sie war
    A = m.post("admin", {"action": "open", "password": PW})["token"]; warte(m)
    vor = [i["id"] for i in m.post("admin", {"action": "list"}, A)["items"]]
    osm.fsync = lambda *_a: (_ for _ in ()).throw(OSError(28, "voll"))
    r = m.post("admin", {"action": "save", "k": "note", "n": "geht nicht", "x": ""}, A)
    osm.fsync = echt["fsync"]
    ok(r["_c"] == 500 and "speichern" in r["error"] and [i["id"] for i in m.post("admin", {"action": "list"}, A)["items"]] == vor, "Laufwerk voll: Meldung, Liste unverändert")
    os.rename(os.path.join(home, "tresor", "liste.mwt"), os.path.join(home, "x")); open(os.path.join(home, "tresor", "liste.mwt"), "wb").write(b"kaputt")
    m.post("admin", {"action": "close"}, A)
    A = m.post("admin", {"action": "open", "password": PW})
    ok(A.get("ok"), "beschädigte Liste: die Fassung davor")
    m.post("admin", {"action": "close"}, A.get("token", ""))
    shutil.rmtree(basis, ignore_errors=True)


def teil_8(m, m2):
    print("8) Nichts im Klartext", flush=True)
    ns = m.ns
    A = m.post("admin", {"action": "open", "password": PW})["token"]; warte(m)
    s = m.post("admin", {"action": "up_start", "n": GEHEIM + ".txt", "size": 2 * ns["TRS_CHUNK"]}, A)
    m.c.post("/api/tresor/chunk?up=%s&off=0" % s["up"], data=(GEHEIM * 100000).encode()[:ns["TRS_CHUNK"]], headers=dict(m.H["admin"], **{"X-Tresor": A}))
    m.post("admin", {"action": "save", "k": "note", "n": GEHEIM, "x": GEHEIM}, A)
    t = [d for d in ("tresor", "tresor_versuche.json")]
    b = b"".join(alles_lesen(os.path.join(m.home, x)) if os.path.isdir(os.path.join(m.home, x)) else open(os.path.join(m.home, x), "rb").read() for x in t if os.path.exists(os.path.join(m.home, x)))
    mk = bytes(list(ns["TRS"]["ses"].values())[0]["mk"])
    ok(len(b) > 1 << 20 and GEHEIM.encode() not in b and b"basis1" not in b, "Tresor-Ordner, auch mitten im Hochladen")
    rest = b"".join(open(os.path.join(d, f), "rb").read() for h in (m.home, m2.home) for d, _x, fs in os.walk(h) for f in fs)
    gehe = [PW.encode(), PW2.encode(), mk, mk.hex().encode(), base64.b64encode(mk), A.encode()]
    ok(not any(g in rest for g in gehe), "Passwörter, Tresorschlüssel, Sitzung: in keiner Datei des Datenordners")
    alle = "\n".join(m.logs + m2.logs + m.push + m2.push) + json.dumps(ns["settings_data"](), default=str).replace(GEHEIM + "-wlan", "").replace("example/" + GEHEIM, "")
    ok(GEHEIM not in alle and PW not in alle and PW2 not in alle and not re.search(r"([0-9A-HJKMNP-TV-Z]{4}-){6}", alle), "Protokoll, Push, Einstellungen: keine Namen, Codes, Passwörter")
    ok(not [x for x in m.logs + m2.logs if x.startswith("quiet tresor") or "Vault: error" in x], "keine stillen Fehler im Protokoll")
    m.c.get("/api/tresor/file/" + "a" * 32, headers=dict(m.H["admin"], **{"X-Tresor": A}))
    r = m.c.get("/api/tresor", headers=m.H["Anna"]).get_json()
    ok(set(r) == {"ok", "have", "admin", "wait", "wait_nf", "push", "min", "idle", "ro", "pdf"}, "von aussen sichtbar: keine Namen, Anzahl oder Grösse")
    pdf = ns["trs_pdf"](b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj 2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj 3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 200 200]>>endobj\ntrailer<</Root 1 0 R>>", 1) if shutil.which("pdftoppm") else (b"\xff\xd8", 1)
    ok(pdf[0][:2] == b"\xff\xd8" and pdf[1] == 1 and wirft(ns["trs_pdf"], b"kein pdf", 1), "PDF-Seite über Röhren, ohne Datei")
    ok("tresor" in ns["TESTV_SKIP"] and "tresor" not in ns["FACTORY_DATA"], "nicht in der Kopie der Testversion; Werkseinstellungen lassen ihn stehen")
    m.post("admin", {"action": "close"}, A)


def ohne_zip(datei):
    d = tempfile.mkdtemp(prefix="mw_tresor_oz_")
    z = shutil.copy(datei, d)
    prog = ("import sys; ns = {'__name__': 'x', '__file__': sys.argv[1]}; exec(compile(open(sys.argv[1], encoding='utf-8').read(), sys.argv[1], 'exec'), ns); "
            "ws = ns['WebStream'](None); ws._serve = lambda a, c: None; ws.start(); c = ws.app.test_client(); print('ANTWORT', c.get('/tausch/tresor').status_code, c.get('/api/tresor').status_code)")
    r = subprocess.run([sys.executable, "-W", "ignore", "-c", prog, z], capture_output=True, text=True, timeout=300, cwd=d, env=dict(os.environ, MOTIONWATCH_HOME=d, HOME=d))
    ok("ANTWORT 404 404" in r.stdout, "ohne Zusatz-ZIP startet MoveEye, der Tresor fehlt einfach (%s)" % (r.stdout.strip()[-40:] or r.stderr[-200:]))
    shutil.rmtree(d, ignore_errors=True)


def teil_pruefung(datei):
    print("10) Funde der Sicherheitsprüfung (24.12.2026)", flush=True)
    m = Mw(datei, tempfile.mkdtemp(prefix="mw_tresor_p_")).web([("admin", "friend"), ("Anna", "family")])
    ns, TRS, td = m.ns, m.ns["TRS"], os.path.join(m.home, "tresor")
    m.H["Namensvetter"] = {"Authorization": "Basic " + base64.b64encode(b"admin:admin-pass-12").decode()}
    m.H["admin"] = {"Authorization": "Basic " + base64.b64encode(f"admin:{ADMIN}".encode()).decode()}
    r = m.post("admin", {"action": "setup", "password": PW, "sure": True}); warte(m)
    A, CODE = r["token"], r["code"]
    auf = lambda wer="admin", **k: m.post(wer, dict({"action": "open"}, **(k or {"password": PW})))
    zu = lambda tok: m.post("admin", {"action": "close"}, tok)

    def leer():
        TRS["fails"] = {}; ns["_trs_fails_save"]()

    # eine beschädigte Liste führt nie zum Löschen
    m.post("admin", {"action": "save", "k": "note", "n": "eins", "x": "y"}, A)
    fid = m.hoch("admin", A, "neu.txt", b"abc" * 100)["id"]; zu(A)
    fp, alt = os.path.join(td, "f", fid + ".mwt"), time.time() - 2 * 86400
    os.utime(fp, (alt, alt))
    basis = td + "_basis"; shutil.copytree(td, basis)

    def kippen():
        b = bytearray(open(td + "/liste.mwt", "rb").read()); b[100] ^= 1; open(td + "/liste.mwt", "wb").write(b)
    for was, fn in (("ein Bit gekippt", kippen), ("Liste leer", lambda: open(td + "/liste.mwt", "wb").close()), ("nur .alt da", lambda: os.remove(td + "/liste.mwt"))):
        shutil.rmtree(td); shutil.copytree(basis, td); fn()
        gut = []
        for i in range(3):                                   # (auch beim dritten Öffnen und nach Änderungen noch vermerkt)
            ns["CFG"]["hotspot_ssid"] = "Erfunden-%s-%d" % (was[:3], i)
            o = auf(); warte(m)
            m.post("admin", {"action": "save", "k": "note", "n": "n%d" % i, "x": ""}, o.get("token", ""))
            gut.append(bool(m.post("admin", {"action": "list"}, o.get("token", "")).get("old")) and os.path.exists(fp)); zu(o.get("token", ""))
        ok(gut == [True] * 3, "%s: Warnung bleibt, keine Datei gelöscht %s" % (was, gut))
    shutil.rmtree(td); shutil.copytree(basis, td)
    os.rename(td + "/liste.mwt", td + "/liste.mwt.neu")
    o = auf(); warte(m); L = m.post("admin", {"action": "list"}, o["token"])
    ok(not L["old"] and any(i["id"] == fid for i in L["items"]), "nur «.neu» da (Stromausfall beim Umbenennen): die neuste Liste, keine Warnung"); zu(o["token"])
    waise = os.path.join(td, "f", "ab" * 16 + ".mwt"); open(waise, "wb").write(b"x"); os.utime(waise, (alt, alt))
    zu(auf()["token"]); warte(m)
    ok(not os.path.exists(waise) and os.path.exists(fp), "bei heiler Liste wird weiter aufgeräumt")

    # Passwort und Notfall-Code warten getrennt
    leer()
    for _i in range(12):
        for e in TRS["fails"].values():
            e["t"] -= 1000
        r = auf(password="falsch-falsch-1")
    ok(r["wait"] == 900 and auf()["_c"] == 429, "laufende falsche Passwörter: Passwort gesperrt")
    r = auf(code=CODE)
    ok(r.get("ok"), "… der richtige Notfall-Code geht trotzdem"); zu(r.get("token", ""))
    ok(auf()["_c"] == 429, "… und setzt die Wartezeit des Passworts nicht zurück")
    leer(); FC = ns["trs_code_new"]()
    r = [auf(code=FC)["_c"] for _ in range(4)]
    TRS["fails"] = None
    ok(r == [403, 403, 403, 429] and auf(code=CODE)["_c"] == 429 and auf()["_c"] == 200, "falsche Notfall-Codes warten auch, nach einem Neustart weiter, und sperren das Passwort nicht %s" % r)
    leer(); erg = []
    th = [threading.Thread(target=lambda: erg.append(auf(code=FC)["_c"])) for _ in range(12)]
    [t.start() for t in th]; [t.join() for t in th]
    ok(sorted(erg) == [403] * 3 + [429] * 9, "zwölf gleichzeitige Notfall-Codes: nur drei zählen")
    leer(); pw_da = {k: ns["CFG"][k] for k in ("web_password", "web_pw_hash")}
    ns["CFG"].update(web_password="", web_pw_hash=""); S = {"base_url": "https://moveeye.example"}
    von = lambda ip, code, **h: m.post("ohne", {"action": "open", "code": code}, headers=h, environ_base={"REMOTE_ADDR": ip}, **S)["_c"]
    r = [von("192.0.2.66", FC, **{"X-Forwarded-For": "198.51.100.%d" % i}) for i in range(4)]
    ok(r == [403, 403, 403, 429] and von("192.0.2.7", CODE) == 200, "ohne Web-Passwort: ein anderes Gerät sperrt den Code nicht, eine Kopfzeile ändert die Adresse nicht %s" % r)
    r = [von("2001:db8:1:2::%d" % i, FC) for i in range(4)]
    ok(r == [403, 403, 403, 429], "IPv6: das ganze Netz zählt als eine Adresse")
    ns["CFG"].update(pw_da)
    for i in range(300):
        wirft(ns["trs_try"], "nf|x|10.0.%d.%d" % (i // 250, i % 250), lambda: None)
    wirft(ns["trs_try"], "anna", lambda: None); wirft(ns["trs_try"], "nf|x|10.9.9.9", lambda: None)
    ok(len(TRS["fails"]) < 80 and "anna" in TRS["fails"], "der Zähler bleibt klein (%d Einträge), Passwort-Zähler bleiben" % len(TRS["fails"])); leer()

    # Push und Protokoll
    A = auf()["token"]; warte(m); m.push.clear(); m.logs.clear()
    for _i in range(5):
        for e in TRS["fails"].values():
            e["t"] -= 1000
        m.post("admin", {"action": "password", "old": "falsch-falsch-2", "password": PW2}, A)
    ok(sum("falsche Versuche" in p for p in m.push) == 1 and any("5 wrong tries" in x for x in m.logs), "fünf falsche beim Passwortwechsel: Push und Protokoll")
    leer(); shutil.rmtree(basis); shutil.copytree(td, basis)
    with TRS["lock"]:
        for x in list(TRS["ses"]):
            ns["_trs_end"](x)
    for n in os.listdir(td):
        if n.startswith("liste"):
            open(os.path.join(td, n), "wb").write(b"x")
    m.push.clear(); m.logs.clear(); r = auf(code=CODE)
    ok(r["_c"] == 500 and len(m.push) == 1 and "Notfall-Code" in m.push[0] and any("EMERGENCY CODE" in x for x in m.logs), "richtiger Notfall-Code bei defekter Liste: Push und Protokoll")
    shutil.rmtree(td); shutil.copytree(basis, td)
    m.push.clear(); r = auf(code=CODE); zu(r["token"])
    ok(r["ok"] and len(m.push) == 1, "sonst genau eine Nachricht")
    z = lambda: m.c.get("/api/tresor", headers=m.H["admin"]).get_json().get("push")
    class N:
        configured = staticmethod(lambda: True)
    w0 = ns["WATCH_REF"]["w"]; ns["WATCH_REF"]["w"] = type("W", (), {"notifier": N})()
    an = ns["CFG"].get("notify_on"); ns["CFG"]["notify_on"] = True; r = [z()]; ns["CFG"]["notify_on"] = False; r.append(z())
    ns["CFG"]["notify_on"] = an; ns["WATCH_REF"]["w"] = w0
    ok(r == [True, False], "die Seite weiss, ob Push-Nachrichten ausgeschaltet sind %s" % r)

    # ein Benutzer, der «admin» heisst
    leer()
    for _i in range(4):
        auf("Namensvetter", password="falsch-falsch-3")
    r = auf(); ok(r["_c"] == 200 and auf("Namensvetter")["_c"] == 429, "Benutzer «admin» und Administrator warten getrennt")
    ok(m.post("Namensvetter", {"action": "list"}, r.get("token", ""))["_c"] == 401, "… und teilen keine Sitzung"); zu(r.get("token", "")); leer()

    # übrig gebliebenes tresor.bereit
    bereit = os.path.join(m.home, "tresor.bereit"); shutil.copytree(basis, bereit)
    r = m.post("admin", {"action": "aside", "sure": True})
    ok(r["ok"] and not ns["trs_exists"]() and not os.path.exists(bereit) and len(glob.glob(td + ".alt-*")) == 1, "nach dem Beiseitelegen taucht keine halb eingespielte Sicherung auf")

    for x in glob.glob(bereit) + glob.glob(td):
        shutil.rmtree(x)

    # präparierte Sicherung: kein riesiger Speicherbedarf
    h = json.load(open(basis + "/tresor.json"))
    echt, verlangt = ns["_trs_hash"].scrypt, []

    class Horch:                                             # (rechnet nicht, merkt sich nur, was verlangt wird)
        sha256 = staticmethod(ns["_trs_hash"].sha256)

        @staticmethod
        def scrypt(_g, salt, n, r, p, maxmem, dklen):
            verlangt.append(128 * n * r * p); return bytes(32)
    ns["_trs_hash"] = Horch
    import tresor_oeffnen as TO
    for n, r_, p_ in ((1 << 20, 8, 1), (1 << 17, 16, 1), (1 << 18, 8, 1), (1 << 17, 8, 4)):
        k = {"pw": dict(h["pw"], n=n, r=r_, p=p_)}
        wirft(ns["trs_unwrap"], dict(h, **k), "pw", b"pw|x")
        s0 = TO.hashlib.scrypt; TO.hashlib.scrypt = lambda _g, salt, n, r, p, maxmem, dklen: Horch.scrypt(_g, salt, n, r, p, maxmem, dklen)
        try:
            wirft(TO.schluessel, dict(h, **k), "pw", b"pw|x")
        finally:
            TO.hashlib.scrypt = s0
    boese = len(verlangt)
    ns["trs_unwrap"](dict(h, pw=dict(h["pw"], n=1 << 17, r=8, p=1)), "pw", b"pw|x")
    ok(boese == 0 and verlangt == [128 << 20], "zu grosse scrypt-Werte abgelehnt (auch im Hilfsprogramm), die eigenen gehen %s" % verlangt[:4])
    ns["_trs_hash"] = __import__("hashlib")
    kdf = dict(ns["TRS_KDF"]); ns["TRS_KDF"].update(n=1 << 17)
    k = {"id": "ab" * 16}; k["pw"] = ns["trs_wrap"](bytes(32), k["id"], "pw", ns["trs_pw"](PW))
    ok(ns["trs_unwrap"](k, "pw", ns["trs_pw"](PW)) == bytes(32) and TO.schluessel(k, "pw", b"pw|" + PW.encode()) == bytes(32), "mit den echten Werten gerechnet: MoveEye und Hilfsprogramm öffnen"); ns["TRS_KDF"].update(kdf)

    # Hilfsprogramm: sehr lange Namen, ein Eintrag geht nicht
    A = m.post("admin", {"action": "setup", "password": PW, "sure": True})["token"]; warte(m)
    for d in ({"k": "note", "n": "ж" * 150, "x": "lang eins"}, {"k": "note", "n": "ж" * 150, "x": "lang zwei"}, {"k": "note", "n": "a." + "😀" * 70, "x": "Endung"}, {"k": "login", "n": "Konto", "p": "erfunden-9"}):
        m.post("admin", dict(d, action="save"), A)
    m.hoch("admin", A, "ü" * 100 + ".txt", b"Datei"); ziel = os.path.join(m.home, "aus")
    k, o = werkzeug(td, PW, "--ziel", ziel)
    fs = {f: open(os.path.join(d, f), "rb").read() for d, _x, f_ in os.walk(ziel) for f in f_}
    ok(k == 0 and {b"lang eins", b"lang zwei", b"Endung", b"Datei"} <= set(fs.values()) and b"erfunden-9" in fs.get("Zugaenge.txt", b"") and all(f.endswith((".txt", ".json")) for f in fs),
       "Hilfsprogramm: sehr lange Namen gekürzt, alles da" + ("" if k == 0 else " " + o[-200:]))
    q, vid, mk, liste = TO.oeffnen(td, b"pw|" + PW.encode(), "pw"); z2, auf0 = os.path.join(m.home, "aus2"), os.open

    def sperr(p, *a, **kw):
        if "Notizen" in str(p):
            raise OSError(36, "erfundener Fehler")
        return auf0(p, *a, **kw)
    TO.os.open = sperr
    try:
        r = wirft(lambda: erg.append(TO.auspacken(q, vid, mk, liste, z2)))
    finally:
        TO.os.open = auf0
    ok(not r and len(erg[-1][1]) == 3 and os.path.exists(os.path.join(z2, "Zugaenge.txt")), "ein Eintrag geht nicht: die anderen trotzdem, am Schluss gemeldet %s" % r)
    zu(A); shutil.rmtree(m.home, ignore_errors=True)


# 4 s nach dem Herunterladen der Sicherung holt die Seite die Liste neu, und jede Antwort des Tresors stellt die 5 Minuten neu. Fällt das mit dem
# Uhrsprung des Tests zusammen, bleibt der Tresor zu Recht offen. Darum merkt sich der Test genau dieses Nachladen: __nachgeladen ist wahr, sobald die
# Seite die Antwort verarbeitet hat (oder nichts mehr holt, weil der Tresor schon zu ist).
NACHLADEN = """() => { const st = window.setTimeout, fe = window.fetch; window.__nachgeladen = false;
  window.setTimeout = (fn, ms, ...a) => { if (ms !== 4000) return st(fn, ms, ...a); window.setTimeout = st;
    return st(() => { let geholt = false; const fertig = () => st(() => { window.__nachgeladen = true; }, 0);
      window.fetch = (...x) => { geholt = true; const p = fe(...x); p.then(r => { const js = r.json.bind(r); r.json = () => { const j = js(); j.then(fertig, fertig); return j; }; }, fertig); return p; };
      try { fn(...a); } finally { window.fetch = fe; } if (!geholt) fertig(); }, ms); }; }"""


def teil_9(datei, bilder):
    from playwright.sync_api import sync_playwright
    import karten_test as KA
    print("9) im Browser (390 px und iPad)", flush=True)
    os.makedirs(bilder, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="mw_tresor_b_")
    with socket.socket() as sk:
        sk.bind(("127.0.0.1", 0)); port = sk.getsockname()[1]
    p, _cfg = KA.starte(datei, tmp, port, ADMIN, {})
    base = f"http://127.0.0.1:{port}"
    op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    H = {"Authorization": "Basic " + base64.b64encode(f"admin:{ADMIN}".encode()).decode()}
    try:
        for _i in range(240):
            if p.poll() is not None:
                sys.exit("MoveEye beendet:\n" + open(os.path.join(tmp, "log.txt")).read()[-3000:])
            try:
                op.open(urllib.request.Request(base + "/api/tresor", headers=H), timeout=20).read(); break
            except OSError:
                time.sleep(1)
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=KA.ARGS)
            fehl, urls = [], []

            def seite(vp, mob, lang="de"):
                ctx = br.new_context(viewport=vp, is_mobile=mob, has_touch=mob, device_scale_factor=2 if mob else 1, http_credentials={"username": "admin", "password": ADMIN}, locale="de-CH", accept_downloads=True)
                ctx.add_init_script("try{localStorage.setItem('mw-lang','%s');localStorage.setItem('mw-theme','dark');localStorage.setItem('mw-tours-seen','[\"live\",\"more\",\"settings\"]')}catch(e){}" % lang)
                pg = ctx.new_page(); pg.on("pageerror", lambda e: fehl.append(str(e)[:200])); pg.on("request", lambda r: urls.append(r.url))
                return ctx, pg
            breit = "() => document.documentElement.scrollWidth <= innerWidth + 1"
            handy, ipad = {"width": 390, "height": 844}, {"width": 820, "height": 1180}
            ctx, pg = seite(handy, True)
            pg.goto(base + "/tausch"); pg.wait_for_selector("#tz-tresor", timeout=60000)
            ok("Tresor" in pg.inner_text("#tz-tresor"), "Kachel im Rucksack")
            pg.goto(base + "/tausch/tresor"); pg.wait_for_selector("#tr-shut input[type=password]", timeout=30000)
            kn = lambda tx: pg.locator("#tr button:visible", has_text=tx).first
            kn("Tresor einrichten").click(); ok("mindestens 10" in pg.inner_text("#tr-shut .tr-err"), "ohne Passwort: klare Meldung")
            for i in range(2):
                pg.locator("#tr-shut input[type=password]").nth(i).fill(PW)
            kn("Tresor einrichten").click(); ok("Kästchen" in pg.inner_text("#tr-shut .tr-err"), "ohne «verstanden» geht es nicht")
            pg.locator("#tr-shut input[type=checkbox]").check(); kn("Tresor einrichten").click()
            pg.wait_for_selector("#tr-paper", timeout=60000)
            code = pg.inner_text("#tr-paper .c").strip()
            ok(bool(re.fullmatch(r"(\w{4}-){6}\w{4}", code)) and pg.locator("#tr-paper svg").count() == 1 and pg.evaluate(breit), "Notfall-Papier mit Code, QR und Anleitung")
            pg.screenshot(path=os.path.join(bilder, "1_papier.png"), full_page=True)
            pg.emulate_media(media="print")
            ok(pg.evaluate("() => getComputedStyle(document.querySelector('#tr-paper')).visibility === 'visible' && [...document.querySelectorAll('header,.tr-ck,.tr-bar')].every(e => !e.offsetParent || getComputedStyle(e).visibility === 'hidden')"), "gedruckt wird nur das Papier")
            pg.pdf(path=os.path.join(bilder, "papier.pdf")); pg.emulate_media(media="screen")
            kn("Fertig").click(); ok("Kästchen" in pg.inner_text("#tr-lvl .tr-err"), "erst nach dem Häkchen fertig")
            pg.locator("#tr-lvl input[type=checkbox]").check(); kn("Fertig").click()
            pg.wait_for_selector(".tr-bar .tr-left"); pg.wait_for_function("() => !document.querySelector('#tr-paper')")
            pg.wait_for_timeout(700)
            ok(re.fullmatch(r"[45]:\d\d", pg.inner_text(".tr-left")) and not pg.locator("#tr-open .u-warn").count(), "offen, Restzeit sichtbar, kein Hinweis mehr")
            import cv2
            import numpy as np
            jpg = cv2.imencode(".jpg", np.full((300, 400, 3), (40, 160, 220), np.uint8))[1].tobytes()
            pg.set_input_files("#tr-file", [{"name": "Ausweis erfunden.jpg", "mimeType": "image/jpeg", "buffer": jpg}, {"name": "gross.bin", "mimeType": "application/octet-stream", "buffer": os.urandom(2500000)},
                                            {"name": "boese.html", "mimeType": "text/html", "buffer": b"<script>window.BOESE=1</script>"}, {"name": "zettel.txt", "mimeType": "text/plain", "buffer": "Grüezi\n<b>x</b>".encode()}])
            pg.wait_for_function("() => document.querySelectorAll('#tr-open .u-bl .u-row').length >= 9", timeout=60000)
            ok("Ausweis erfunden.jpg" in pg.inner_text("#tr-open") and "2.4 MB" in pg.inner_text("#tr-open"), "vier Dateien hochgeladen")
            pg.screenshot(path=os.path.join(bilder, "2_offen.png"), full_page=True); ok(pg.evaluate(breit), "390 px: nichts ragt hinaus")
            pg.locator("#tr-open .u-row", has_text="Ausweis").click()
            pg.wait_for_function("() => { const i = document.querySelector('#tr-view img'); return i && i.naturalWidth === 400; }", timeout=20000)
            ok(pg.evaluate("() => document.querySelector('#tr-view img').src.startsWith('blob:')"), "Bild wird im Tresor angezeigt (nur im Arbeitsspeicher)")
            pg.screenshot(path=os.path.join(bilder, "3_bild.png"))
            zu = lambda: (pg.evaluate("() => UI.close('tr-lvl')"), pg.wait_for_timeout(400))
            zu(); pg.locator("#tr-open .u-row", has_text="zettel").click(); pg.wait_for_selector("#tr-view pre")
            ok(pg.inner_text("#tr-view pre") == "Grüezi\n<b>x</b>", "Text bleibt Text"); zu()
            pg.locator("#tr-open .u-row", has_text="boese").click(); pg.wait_for_function("() => /nur herunterladen/.test(document.querySelector('#tr-view').innerText)")
            ok(pg.evaluate("() => !window.BOESE && !document.querySelector('#tr-view iframe')"), "HTML-Datei: nur herunterladen"); zu()
            kn("Zugänge").click(); kn("Neuer Zugang").click(); pg.wait_for_timeout(300)
            f = pg.locator("#tr-lvl input"); f.nth(0).fill("Testbank"); f.nth(1).fill("ich"); f.nth(2).fill("Geheim-Erfunden"); kn("Speichern").click()
            pg.wait_for_function("() => /Testbank/.test(document.querySelector('#tr-open').innerText)")
            ok("Geheim-Erfunden" not in pg.inner_text("#tr-open"), "Zugang gespeichert, Passwort nicht in der Liste")
            pg.locator("#tr-open .u-row", has_text="Testbank").click(); pg.wait_for_selector("#tr-lvl .tr-pw")
            t0 = pg.get_attribute("#tr-lvl .tr-pw", "type"); pg.locator("#tr-lvl button[title=Anzeigen], #tr-lvl button[title=Zeigen]").first.click()
            ok(t0 == "password" and pg.get_attribute("#tr-lvl .tr-pw", "type") == "text" and pg.input_value("#tr-lvl .tr-pw") == "Geheim-Erfunden", "verdeckt bis zum Antippen")
            pg.screenshot(path=os.path.join(bilder, "4_zugang.png")); b = kn("In den Papierkorb"); b.click(); kn("Wirklich").click()
            pg.wait_for_function("() => !/Testbank/.test(document.querySelector('#tr-open').innerText)")
            pg.locator("#tr-open .u-row", has_text="Papierkorb").click(); pg.wait_for_function("() => /Testbank/.test(document.querySelector('#tr-lvl').innerText)"); ok(True, "Papierkorb zeigt den Zugang"); zu()
            pg.locator("#tr-open .u-row", has_text="zettel").count() or kn("Dateien").click()
            pg.wait_for_function("() => window.mwRucksack", timeout=20000); pg.wait_for_timeout(500)
            ok(pg.evaluate("async () => (await (await fetch('/api/tausch/io?lang=de')).json()).up"), "(dieser Benutzer dürfte in den Rucksack speichern)")
            pg.locator("#tr-open .u-row", has_text="zettel").click(); pg.wait_for_selector("#tr-view pre")
            pg.evaluate("() => { navigator.canShare = undefined; }")
            with pg.expect_download() as dl:
                kn("Auf diesem Gerät speichern").click()
            pg.wait_for_timeout(1200)
            ok(open(dl.value.path(), "rb").read() == "Grüezi\n<b>x</b>".encode() and not pg.locator("#rk-toast, #rk-ov, .rk-mini, .rk-btn").count(), "gespeichert auf dem Gerät, kein Angebot «In den Rucksack»"); zu()
            pg.evaluate("""async () => { const b = new Blob(["offene Datei"]), P = d => fetch("/api/tausch", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(d)}).then(r => r.json());
              const s = await P({action: "start", name: "offen.txt", size: b.size, area: "all", folder: "", lastmod: 1}); await fetch("/api/tausch/chunk?id=" + s.id + "&off=0", {method: "POST", headers: {"Content-Type": "application/octet-stream"}, body: b}); await P({action: "finish", id: s.id}); }""")
            kn("Dateien hinzufügen").click(); pg.locator("#rk-ov .rk-ch button", has_text="Aus dem Rucksack").click(); pg.locator("#rk-ov .rk-row", has_text="offen.txt").click()
            pg.locator("#rk-ov .rk-ft button").last.click(); pg.wait_for_function("() => /offen\\.txt/.test(document.querySelector('#tr-open').innerText)", timeout=20000)
            ok(True, "«Aus dem Rucksack» in den Tresor geht weiter")
            pg.evaluate("() => toast('⚠ Ausweis erfunden.jpg: Testbank')")
            for tx in ("MoveEye sichern", "Sicherungsdatei", "Passwort und Notfall", "Wer geöffnet"):
                pg.locator("#tr-open .u-row", has_text=tx).first.click(); pg.wait_for_timeout(400)
                ok(pg.evaluate("() => document.querySelector('#tr-lvl').innerText.length > 30") and pg.evaluate(breit), "Unterseite «%s»" % tx)
                pg.screenshot(path=os.path.join(bilder, "5_%s.png" % tx.split()[0])); zu()
            pg.locator("#tr-open .u-row", has_text="Sicherungsdatei").first.click(); pg.wait_for_timeout(300)
            pg.evaluate(NACHLADEN)
            with pg.expect_download() as dl:
                kn("Sicherungsdatei herunterladen").click()
            sich = os.path.join(tmp, "s.tar"); dl.value.save_as(sich)
            ok(werkzeug(sich, code, "--code")[1].count("Datei ") == 5, "Sicherung im Browser geladen, mit dem Hilfsprogramm geöffnet"); zu()
            kn("Jetzt schliessen").click(); pg.wait_for_selector("#tr-shut input[type=password]")
            ok("Ausweis" not in pg.content() and "Testbank" not in pg.content(), "geschlossen: nichts mehr auf der Seite")
            ok(not re.search("zettel|Grüezi|offen\\.txt|gross\\.bin", pg.content()), "auch keine Namen der gespeicherten Dateien, keine Meldung")
            pg.screenshot(path=os.path.join(bilder, "6_zu.png"), full_page=True)
            pg.locator("#tr-shut input[type=password]").fill("falsch-falsch-1"); kn("Tresor öffnen").click()
            pg.wait_for_function("() => /Falsches Passwort/.test(document.querySelector('#tr-shut').innerText)"); ok(True, "falsches Passwort: Meldung")
            kn("Notfall").click(); pg.locator("#tr-shut input[placeholder^=XXXX]").fill(code.lower()); kn("Tresor öffnen").click()
            pg.wait_for_selector("#tr-open .u-warn"); ok("Notfall-Code geöffnet" in pg.inner_text("#tr-open .u-warn"), "Notfall-Code öffnet, Hinweis auf neues Papier")
            pg.wait_for_function("() => window.__nachgeladen", timeout=60000)      # erst dann springt die Uhr (siehe NACHLADEN)
            pg.evaluate("() => { const o = Date.now; Date.now = () => o() + 301000; }"); pg.wait_for_selector("#tr-shut input[type=password]", timeout=10000)
            ok("5 Minuten" in pg.inner_text("#tr-shut"), "nach 5 Minuten von selbst zu, mit Hinweis")
            pg.reload(); pg.wait_for_selector("#tr-shut input[type=password]"); pg.locator("#tr-shut input[type=password]").fill(PW); kn("Tresor öffnen").click(); pg.wait_for_selector(".tr-bar")
            tok = []
            pg.on("request", lambda r: tok.append(r.post_data or "") if r.url.endswith("/api/tresor") and r.method == "POST" else None)
            pg.goto(base + "/tausch"); pg.wait_for_timeout(800)
            pg.go_back(); pg.wait_for_selector("#tr-shut input[type=password]", timeout=20000)
            ok(pg.locator("#tr-open:visible").count() == 0, "Seite verlassen und zurück: zu")
            ok(pg.evaluate("() => !JSON.stringify(Object.assign({}, localStorage, sessionStorage)).match(/Ausweis|Testbank|erfunden Tresor/) && !document.cookie.includes('resor')"), "nichts im Browser gespeichert")
            ctx.close()
            ctx, pg = seite(ipad, True); pg.goto(base + "/tausch/tresor"); pg.wait_for_selector("#tr-shut input[type=password]")
            pg.locator("#tr-shut input[type=password]").fill(PW); pg.locator("#tr button:visible", has_text="Tresor öffnen").first.click(); pg.wait_for_selector(".tr-bar")
            pg.wait_for_timeout(500); pg.screenshot(path=os.path.join(bilder, "7_ipad.png")); ok(pg.evaluate(breit), "iPad"); ctx.close()
            for lg, w in (("en", "Open the vault"), ("fr", "Ouvrir le coffre-fort"), ("it", "Aprire la cassaforte"), ("rm", "Avrir il tresor")):
                ctx, pg = seite(handy, True, lg); pg.goto(base + "/tausch/tresor"); pg.wait_for_selector("#tr-shut input[type=password]")
                ok(w in pg.inner_text("#tr-shut") and pg.evaluate(breit), "Sprache " + lg); ctx.close()
            ok(not fehl, "keine Fehler im Skript %s" % fehl[:3])
            ok(not [u for u in urls if code in u or PW in u or "erfunden%20Tresor" in u or "token" in u.split("?")[-1]], "keine Codes in Adressen")
            br.close()
        lt = open(os.path.join(tmp, "log.txt"), errors="replace").read() + alles_lesen(os.path.join(tmp, "mw")).decode("utf-8", "replace")
        ok(not any(x in lt for x in ("Ausweis erfunden", "Testbank", "Geheim-Erfunden", PW, code)), "echter Lauf: nichts im Klartext auf der Platte oder im Protokoll")
    finally:
        p.terminate()
        try:
            p.wait(20)
        except subprocess.TimeoutExpired:
            p.kill()
    shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei"); ap.add_argument("--bilder"); ap.add_argument("--ohne-browser", action="store_true"); ap.add_argument("--nur-browser", action="store_true")
    a = ap.parse_args()
    c = sorted(glob.glob(os.path.join(ROOT, "webcam_bewegung_*.py")), key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])
    datei = os.path.abspath(a.datei or c[-1])
    print("Tresor · " + os.path.basename(datei), flush=True)
    if not a.nur_browser:
        m = Mw(datei, tempfile.mkdtemp(prefix="mw_tresor_"))
        m.web([("Anna", "family"), ("Kim", "kid"), ("Ida", "custom"), ("Fritz", "friend"), ("Vera", "view")])
        teil_1(m)
        code, D, ids = teil_2_4(m, datei)
        m2 = teil_5(m, code, D, ids, datei)
        teil_6(m)
        teil_7(m)
        teil_8(m, m2)
        teil_pruefung(datei)
        ohne_zip(datei)
        shutil.rmtree(m.home, ignore_errors=True); shutil.rmtree(m2.home, ignore_errors=True)
    if not a.ohne_browser:
        teil_9(datei, a.bilder or tempfile.mkdtemp(prefix="tresor_bilder_"))
    print("Tresor-Test:", "OK" if not FEHLER else "%d Fehler: %s" % (len(FEHLER), " · ".join(FEHLER)))
    sys.stdout.flush()
    os._exit(1 if FEHLER else 0)


if __name__ == "__main__":
    main()
