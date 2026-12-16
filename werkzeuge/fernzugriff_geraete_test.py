#!/usr/bin/env python3
"""Test «Wer schaut zu?» und Geräteliste (MoveEye Teil 042, Besitzer 15.12.2026) – ohne Netz, ohne Tailscale, Temp-Ordner.

  Teil A (im Prozess, gebaute Datei geladen, Flask-Testclient):
    Umzug       alte Einträge in «trusted» ohne «dev» bekommen ihr Gerät, nichts geht verloren (CFG_MIGRATIONS)
    Tailscale   iPhone / iPad melden HostName «localhost» -> Name aus DNSName («dons-iphone»)
    Meldetext   Zugriff über Tailscale mit Anmeldung -> «Fernzugriff: Don · Dons iPhone …» (eigener Name nach Umbenennen)
    Programm    am Pi selbst (127.0.0.1) ohne Browser-Anmeldung / mit X-MoveEye-Intern -> keine Meldung, nur Zeile «Programme am Pi»
    Mensch      am Pi selbst mit Browser-Anmeldung -> Meldung, höchstens 1 pro Stunde (auch nach Neustart: Datei)
    Weiterleitung 127.0.0.1 mit X-Forwarded-For (Tailscale serve) zählt als die echte Adresse, nicht als «am Pi»
    Umbenennen  nur Administrator, Name gesäubert (<, >, " weg, höchstens 40 Zeichen)
    Zusammenfassen  nur als Vorschlag; ohne confirm abgelehnt; mit confirm ein Gerät mit beiden Benutzern, beide Cookies gültig;
                «Nein» = kein Vorschlag mehr; «Wieder trennen»
    Alt         über 30 Tage nicht benutzt -> old
    Filter      Gruppen tragen Benutzer und Gerät (die Seite filtert danach)
    Karten      4.97.1: pro Benutzer + Geräteart EINE Vorschlags-Karte («5 × Mac · Safari (Don)»), Zusammenfassen der angehakten
                (ids, nur mit confirm), «Nein» merkt sich jedes Paar der Karte, ein neues gleiches Gerät = wieder eine Karte
  Mit --browser (Playwright): Karte bei 390 px und 820 px – kein seitliches Scrollen, Filter, Umbenennen, Zusammenfassen mit Rückfrage,
    alte Geräte grau, Gerätename mit <b> wird als Text gezeigt.

  python3 werkzeuge/fernzugriff_geraete_test.py [--datei X.py] [--browser]
"""
import argparse
import base64
import glob
import json
import os
import sys
import tempfile
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
FEHLER = []
PW = "Fern-" + base64.b16encode(os.urandom(5)).decode().lower()


def ok(cond, was):
    print(("  ok    " if cond else "  FEHLER ") + was, flush=True)
    if not cond:
        FEHLER.append(was)


def basic(user, pw):
    return {"Authorization": "Basic " + base64.b64encode(f"{user}:{pw}".encode()).decode()}


def neueste():
    fs = glob.glob(os.path.join(REPO, "webcam_bewegung_*.py"))
    key = lambda p: tuple(int(x) for x in os.path.basename(p)[16:-3].split("_"))
    return max((f for f in fs if os.path.basename(f) != "webcam_bewegung_3_0_2.py"), key=key)


def laden(datei):
    os.environ["MOTIONWATCH_HOME"] = tempfile.mkdtemp(prefix="mw_fern_home_")
    ns = {"__name__": "mw_fern_test", "__file__": os.path.abspath(datei)}
    exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
    return ns


class Notifier:
    def __init__(self):
        self.sent = []

    def info(self, text, title="", **k):
        self.sent.append(str(text))


class W:
    def __init__(self):
        self.notifier = Notifier()


def teil_a(datei, browser=False):
    print("Teil A (im Prozess)", flush=True)
    ns = laden(datei)
    CFG = ns["CFG"]
    CFG.update(lang="de", notify_remote=True, https_extra=False)
    w = W(); ns["WATCH_REF"]["w"] = w
    assert ns["web_pw_set"](PW)[0]
    for n in ("Kevin",):
        okk, err = ns["users_action"]({"action": "add", "name": n, "password": "kevin-pass-1", "role": "family"})
        assert okk, err

    # ---- Umzug ----
    old = [{"h": "a" * 64, "user": "Don", "role": "admin", "name": "iPhone · Safari", "t0": 1, "seen": int(time.time()), "ip": "100.101.1.2"},
           {"h": "b" * 64, "user": "Don", "role": "admin", "name": "iPhone · Safari", "t0": 2, "seen": int(time.time()) - 40 * 86400, "ip": "192.168.1.5"}]
    CFG["trusted"] = [dict(e) for e in old]
    ns["_um_042"](None)
    ok(all(e.get("dev") == e["h"][:12] for e in CFG["trusted"]) and len(CFG["trusted"]) == 2
       and all(CFG["trusted"][i][k] == old[i][k] for i in range(2) for k in old[i]), "Umzug: jedes Gerät hat «dev», nichts verloren")
    ok(ns["_um_042"] in ns["CFG_MIGRATIONS"], "Umzug ist in CFG_MIGRATIONS eingetragen")

    # ---- Tailscale-Name ----
    class P:
        stdout = json.dumps({"BackendState": "Running", "Self": {"TailscaleIPs": ["100.64.0.1"], "DNSName": "pi.tail.ts.net."},
                             "Peer": {"x": {"HostName": "localhost", "DNSName": "dons-iphone.tail.ts.net.", "TailscaleIPs": ["100.101.1.2"]},
                                      "y": {"HostName": "dons-pc", "DNSName": "dons-pc.tail.ts.net.", "TailscaleIPs": ["100.101.1.3"]}}})

    class SP:
        SubprocessError = Exception

        @staticmethod
        def run(*a, **k):
            return P()

    class SH:
        @staticmethod
        def which(x):
            return "/usr/bin/tailscale"

    sp0, sh0 = ns["subprocess"], ns["shutil"]
    ns["subprocess"], ns["shutil"] = SP, SH
    try:
        ts = ns["tailscale_status"]()
    finally:
        ns["subprocess"], ns["shutil"] = sp0, sh0
    ok(ts["peers"].get("100.101.1.2") == "dons-iphone" and ts["peers"].get("100.101.1.3") == "dons-pc",
       f"Tailscale: «localhost» -> Name im Tailnet ({ts['peers']})")

    # ---- Web ----
    ws = ns["WebStream"](None)
    ws._serve = lambda app, ctx: None
    ws.start()
    app = ws.app
    REMOTE, RL = ns["REMOTE"], ns["REMOTE_LOCAL"]
    mon = ns["RemoteMonitor"].__new__(ns["RemoteMonitor"])
    mon._ts_t = time.time() + 10 ** 6; mon._prev = set(); mon._labels = {}
    REMOTE["names"] = dict(ts["peers"])

    # Tailscale + Anmeldung im Browser (Cookie)
    ph = app.test_client()
    IPH = "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) Version/17.0 Mobile/15E148 Safari/604.1"
    r = ph.get("/", headers=basic("Don", PW), environ_base={"REMOTE_ADDR": "100.101.1.2", "HTTP_USER_AGENT": IPH})
    ok(r.status_code == 200, f"Anmeldung über Tailscale: {r.status_code}")
    mine = [e for e in CFG["trusted"] if e.get("ip") == "100.101.1.2" and e["h"] != "a" * 64]
    ok(len(mine) == 1 and mine[0].get("dev") == mine[0]["h"][:12], "neues Vertrauens-Gerät mit eigenem «dev»")
    mon.tick()
    ok(any("Don · iPhone · Safari" in s for s in w.notifier.sent), f"Meldetext Benutzer + Gerät: {w.notifier.sent}")
    ok(not any("localhost" in s for s in w.notifier.sent), "kein «localhost» in der Meldung")
    # umbenennen über die API (Administrator)
    adm = ph
    j = adm.post("/api/trusted", json={"action": "rename", "dev": mine[0]["dev"], "name": 'Dons <b>iPhone</b> "x"' + "y" * 60},
                 environ_base={"REMOTE_ADDR": "100.101.1.2"}).get_json()
    lab = next((g["label"] for g in j["groups"] if g["id"] == mine[0]["dev"]), "")
    ok(j["ok"] and "<" not in lab and '"' not in lab and len(lab) <= 40 and lab.startswith("Dons biPhone/b x"), f"Umbenennen gesäubert: «{lab}»")
    adm.post("/api/trusted", json={"action": "rename", "dev": mine[0]["dev"], "name": "Dons iPhone"}, environ_base={"REMOTE_ADDR": "100.101.1.2"})
    w.notifier.sent.clear(); REMOTE["seen"].clear(); REMOTE["who"].clear(); mon.tick()       # Gerät weg
    ph.get("/api/state", environ_base={"REMOTE_ADDR": "100.101.1.2"}); mon.tick()
    ok(w.notifier.sent and w.notifier.sent[-1].endswith("Don · Dons iPhone schaut gerade zu"), f"Meldung mit eigenem Namen: {w.notifier.sent}")

    # Kevin (nicht Administrator) darf nicht umbenennen
    kv = app.test_client()
    r = kv.post("/api/trusted", json={"action": "rename", "dev": mine[0]["dev"], "name": "x"}, headers=basic("Kevin", "kevin-pass-1"),
                environ_base={"REMOTE_ADDR": "192.168.1.9"})
    ok(r.status_code == 403, f"Benutzer ohne Administrator: Umbenennen verboten ({r.status_code})")

    # ---- am Pi selbst ----
    w.notifier.sent.clear()
    prog = app.test_client(use_cookies=False)
    n0 = RL["prog_n"]
    prog.get("/api/state", headers=basic("admin", PW), environ_base={"REMOTE_ADDR": "127.0.0.1"})
    prog.get("/api/state", headers=dict(basic("admin", PW), **{"X-MoveEye-Intern": "update"}), environ_base={"REMOTE_ADDR": "127.0.0.1"})
    ok(RL["prog_n"] >= n0 + 2 and not w.notifier.sent, f"Programm am Pi: keine Meldung, nur Zeile ({RL['prog_n'] - n0}×)")
    j = adm.get("/api/trusted", environ_base={"REMOTE_ADDR": "100.101.1.2"}).get_json()
    ok(j["local"]["prog_t"] > 0, "Zeile «Programme am Pi» in der Liste")
    pi = app.test_client()
    pi.get("/", headers=basic("Don", PW), environ_base={"REMOTE_ADDR": "127.0.0.1", "HTTP_USER_AGENT": "Mozilla/5.0 (X11; Linux aarch64) Chrome/120"})
    ok(len(w.notifier.sent) == 1 and ("Don · Linux · Chrome (" + ns["tr"]("on the Pi") + ")") in w.notifier.sent[0], f"Mensch am Pi: eine Meldung {w.notifier.sent}")
    for _ in range(3):
        pi.get("/api/state", environ_base={"REMOTE_ADDR": "127.0.0.1"})
    ok(len(w.notifier.sent) == 1, "Mensch am Pi: höchstens 1 pro Stunde")
    pi.get("/api/state", headers={"X-MoveEye-Intern": "1"}, environ_base={"REMOTE_ADDR": "127.0.0.1"})
    ok(len(w.notifier.sent) == 1, "Kopf X-MoveEye-Intern = Programm")
    f = os.path.join(ns["DATA_DIR"], "remote_local.json")
    ok(os.path.isfile(f) and json.load(open(f)).get("push_t", 0) > 0, "Zeit der letzten Meldung in remote_local.json")
    RL["push_t"] = None                                     # «Neustart»: Zeit kommt aus der Datei
    pi.get("/api/state", environ_base={"REMOTE_ADDR": "127.0.0.1"})
    ok(len(w.notifier.sent) == 1, "nach Neustart: weiter gedrosselt")
    json.dump({"push_t": time.time() - 3601}, open(f, "w")); RL["push_t"] = None
    pi.get("/api/state", environ_base={"REMOTE_ADDR": "127.0.0.1"})
    ok(len(w.notifier.sent) == 2, "nach über einer Stunde wieder eine Meldung")
    # Weiterleitung (Tailscale serve)
    REMOTE["seen"].clear(); REMOTE["who"].clear()
    pi.get("/api/state", headers={"X-Forwarded-For": "100.101.1.3"}, environ_base={"REMOTE_ADDR": "127.0.0.1"})
    ok("100.101.1.3" in REMOTE["seen"] and len(w.notifier.sent) == 2, "127.0.0.1 mit X-Forwarded-For = echte Adresse, nicht «am Pi»")

    # ---- Vorschläge / Zusammenfassen ----
    j = adm.get("/api/trusted", environ_base={"REMOTE_ADDR": "100.101.1.2"}).get_json()
    sug = [s for s in j["suggest"] if {"a" * 12, "b" * 12} <= {d["id"] for d in s["devs"]}]   # 4.97.1: one card with all of them
    ok(len(sug) == 1 and sug[0]["why"] == "same user" and len(j["suggest"]) == 1, f"Vorschlag: die «iPhone · Safari» von Don in EINER Karte ({j['suggest']})")
    n_before = len(CFG["trusted"])
    r = adm.post("/api/trusted", json={"action": "merge", "a": "a" * 12, "b": "b" * 12}, environ_base={"REMOTE_ADDR": "100.101.1.2"})
    # nur genau die beiden Test-Einträge «a…» / «b…»: früher «h[0] und h[1] in "ab"» - das traf auch ein zufälliges Cookie
    # (z. B. «ab3f…» des iPhone-Logins, ~1.6 % der Läufe) und machte den Test wacklig (CI 15.12.2026)
    ok(r.status_code == 400 and len({e["dev"] for e in CFG["trusted"] if e["h"] in ("a" * 64, "b" * 64)}) == 2,
       "Zusammenfassen ohne Bestätigung abgelehnt")
    old_g = next(g for g in j["groups"] if g["id"] == "b" * 12)
    ok(old_g["old"] and not next(g for g in j["groups"] if g["id"] == "a" * 12)["old"], "über 30 Tage nicht benutzt = alt")
    j = adm.post("/api/trusted", json={"action": "merge", "a": "a" * 12, "b": "b" * 12, "confirm": True}, environ_base={"REMOTE_ADDR": "100.101.1.2"}).get_json()
    ok(j["ok"] and len(CFG["trusted"]) == n_before and all(e["dev"] == "a" * 12 for e in CFG["trusted"] if e["h"] in ("a" * 64, "b" * 64)),
       "Zusammenfassen mit Bestätigung: ein Gerät, nichts gelöscht")
    ok(ns["trust_find"]("x" * 30) is None and all(e["h"] in [x["h"] for x in CFG["trusted"]] for e in old), "beide Cookies bleiben")
    # Kevin auf Dons PC: mehrere Benutzer pro Gerät
    pc = app.test_client()
    pc.get("/", headers=basic("Don", PW), environ_base={"REMOTE_ADDR": "192.168.1.20", "HTTP_USER_AGENT": "Windows NT 10.0 Chrome/120"})
    pc2 = app.test_client()
    pc2.get("/", headers=basic("Kevin", "kevin-pass-1"), environ_base={"REMOTE_ADDR": "192.168.1.20", "HTTP_USER_AGENT": "Windows NT 10.0 Chrome/120"})
    j = adm.get("/api/trusted", environ_base={"REMOTE_ADDR": "100.101.1.2"}).get_json()
    s2 = [s for s in j["suggest"] if s["why"] == "same address"]
    ok(len(s2) == 1, f"Vorschlag gleiche Adresse (Don + Kevin am PC): {j['suggest']}")
    j = adm.post("/api/trusted", json=dict(action="merge", a=s2[0]["a"], b=s2[0]["b"], confirm=True), environ_base={"REMOTE_ADDR": "100.101.1.2"}).get_json()
    g = next(g for g in j["groups"] if g["id"] == s2[0]["a"])
    ok(g["users"] == ["Don", "Kevin"], f"ein Gerät, zwei Benutzer: {g['name']}: {', '.join(g['users'])}")
    adm.post("/api/trusted", json={"action": "rename", "dev": g["id"], "name": "Dons PC"}, environ_base={"REMOTE_ADDR": "100.101.1.2"})
    j = adm.get("/api/trusted", environ_base={"REMOTE_ADDR": "100.101.1.2"}).get_json()
    ok(any(x["name"] == "Dons PC" and x["users"] == ["Don", "Kevin"] for x in j["groups"]), "«Dons PC: Don, Kevin»")
    ok(any(d["name"] == "Dons PC" for d in ns["users_public"]()[0]["devices"]) if ns["users_public"]() else False,
       "Benutzerliste zeigt den eigenen Gerätenamen")
    # Filter-Daten
    ok(all({"id", "name", "users", "old", "entries"} <= set(x) for x in j["groups"]), "Gruppen tragen Gerät + Benutzer (Filter)")
    # «Nein» und trennen
    e_k = next(e for e in CFG["trusted"] if e["user"] == "Kevin")
    j = adm.post("/api/trusted", json={"action": "split", "id": e_k["h"][:12]}, environ_base={"REMOTE_ADDR": "100.101.1.2"}).get_json()
    ok(j["ok"] and e_k["dev"] == e_k["h"][:12], "Wieder trennen")
    s3 = [s for s in j["suggest"] if e_k["dev"] in (s["a"], s["b"])]
    ok(len(s3) == 1, "nach dem Trennen wieder als Vorschlag")
    j = adm.post("/api/trusted", json={"action": "nomerge", "a": s3[0]["a"], "b": s3[0]["b"]}, environ_base={"REMOTE_ADDR": "100.101.1.2"}).get_json()
    ok(not [s for s in j["suggest"] if e_k["dev"] in (s["a"], s["b"])], "«Nein, verschiedene Geräte» = kein Vorschlag mehr")
    # Entfernen per id
    n = len(CFG["trusted"])
    j = adm.post("/api/trusted", json={"action": "remove", "id": e_k["h"][:12]}, environ_base={"REMOTE_ADDR": "100.101.1.2"}).get_json()
    ok(j["ok"] and len(CFG["trusted"]) == n - 1, "Entfernen eines Eintrags (nur nach Rückfrage der Seite)")
    # ---- 4.97.1: eine Karte pro Benutzer + Geräteart (Besitzer 15.12.2026) ----
    now_ = int(time.time())
    mac = [{"h": c * 64, "user": "Don", "role": "admin", "name": "Mac · Safari", "t0": now_ - 9000 + i, "seen": now_ - 100 * i,
            "ip": "192.168.1.%d" % (30 + i), "dev": c * 12} for i, c in enumerate("56789")]
    CFG["trusted"] = [e for e in CFG["trusted"] if e["name"] != "Mac · Safari"] + mac
    j = adm.get("/api/trusted", environ_base={"REMOTE_ADDR": "100.101.1.2"}).get_json()
    km = [s for s in j["suggest"] if s.get("auto") == "Mac · Safari"]
    ok(len(km) == 1 and len(km[0]["devs"]) == 5 and km[0]["why"] == "same user" and km[0]["user"] == "Don",
       f"5 × Mac · Safari (Don) = EINE Karte mit 5 Geräten (vorher 10 Paare): {[(s['auto'], len(s['devs'])) for s in km]}")
    ok(km and [d["seen"] for d in km[0]["devs"]] == sorted([d["seen"] for d in km[0]["devs"]], reverse=True), "Karte: zuletzt gebrauchtes Gerät zuerst")
    ok(len(j["suggest"]) == len({(s["why"], s["auto"], s.get("user") or s.get("ip")) for s in j["suggest"]}), "keine doppelte Karte")
    r = adm.post("/api/trusted", json={"action": "merge", "ids": ["5" * 12, "6" * 12]}, environ_base={"REMOTE_ADDR": "100.101.1.2"})
    ok(r.status_code == 400, "Karte: Zusammenfassen ohne Bestätigung abgelehnt")
    j = adm.post("/api/trusted", json={"action": "merge", "ids": ["5" * 12, "6" * 12, "7" * 12], "confirm": True},
                 environ_base={"REMOTE_ADDR": "100.101.1.2"}).get_json()
    ok(j["ok"] and {e["dev"] for e in CFG["trusted"] if e["name"] == "Mac · Safari"} == {"5" * 12, "8" * 12, "9" * 12}
       and sum(e["name"] == "Mac · Safari" for e in CFG["trusted"]) == 5, "Karte: 3 angehakte Geräte zu einem, 2 abgewählte bleiben, nichts gelöscht")
    km = [s for s in j["suggest"] if s.get("auto") == "Mac · Safari"]
    ok(len(km) == 1 and len(km[0]["devs"]) == 3, "danach: noch eine Karte mit 3 Geräten")
    j = adm.post("/api/trusted", json={"action": "nomerge", "ids": [d["id"] for d in km[0]["devs"]]}, environ_base={"REMOTE_ADDR": "100.101.1.2"}).get_json()
    ok(j["ok"] and not [s for s in j["suggest"] if s.get("auto") == "Mac · Safari"], "«Nein, verschiedene Geräte» merkt sich die ganze Karte (jedes Paar)")
    CFG["trusted"].append({"h": "4" * 64, "user": "Don", "role": "admin", "name": "Mac · Safari", "t0": now_, "seen": now_, "ip": "192.168.1.40", "dev": "4" * 12})
    j = adm.get("/api/trusted", environ_base={"REMOTE_ADDR": "100.101.1.2"}).get_json()
    km = [s for s in j["suggest"] if s.get("auto") == "Mac · Safari"]
    ok(len(km) == 1 and "4" * 12 in [d["id"] for d in km[0]["devs"]] and len(km[0]["devs"]) == 4,
       f"ein neues gleiches Gerät: wieder EINE Karte (das neue + die gemerkten) {[len(s['devs']) for s in km]}")
    ok(ns["TRUST_NOMERGE_MAX"] >= 60 and all(len(e.get("nomerge") or []) <= ns["TRUST_NOMERGE_MAX"] for e in CFG["trusted"]), "nomerge begrenzt")
    CFG["trusted"] = [e for e in CFG["trusted"] if e["name"] != "Mac · Safari"]
    # keine Geheimnisse in der Antwort
    raw = json.dumps(j)
    ok(not any(e["h"] in raw for e in CFG["trusted"]) and PW not in raw, "Antwort ohne ganze Cookie-Hashes und ohne Passwort")
    # Sprachen
    for k in ("Same device?", "merge all?", "Merge", "Rename", "All users", "not used for over 30 days", "Programs on the Pi itself (no message)", "on the Pi"):
        ok(all(ns["TRX"][l].get(k) for l in ("fr", "it", "rm")) and ns["DE"].get(k), f"Text in 5 Sprachen: {k}")
    page = ph.get("/", environ_base={"REMOTE_ADDR": "100.101.1.2"}).get_data(as_text=True)
    ok("/*TRUSTDE*/" not in page and '"Same device?": "Dasselbe Gerät?"' in page, "Deutsch der Karte in der Seite")
    if browser:
        teil_browser(ns, app, CFG)


def teil_browser(ns, app, CFG):
    print("Browser (Playwright)", flush=True)
    import threading
    from werkzeug.serving import make_server
    srv = make_server("127.0.0.1", 0, app, threaded=True)
    port = srv.server_port
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    # ein Gerät mit HTML im alten Namen
    CFG["trusted"].append({"h": "c" * 64, "user": "Don", "role": "admin", "name": "<b>fett</b>", "t0": 3, "seen": int(time.time()), "ip": "10.0.0.9", "dev": "c" * 12})
    for i, c in enumerate("56789"):                      # 4.97.1: five times «Mac · Safari» of Don = one card with five ticks
        CFG["trusted"].append({"h": c * 64, "user": "Don", "role": "admin", "name": "Mac · Safari", "t0": 10 + i, "seen": int(time.time()) - 3600 * i,
                               "ip": "10.0.1.%d" % i, "dev": c * 12})
    CFG["trusted"].append({"h": "d" * 64, "user": "Kevin", "role": "user", "name": "Android · Chrome", "t0": 4, "seen": int(time.time()) - 50 * 86400, "ip": "10.0.0.7", "dev": "d" * 12})
    from playwright.sync_api import sync_playwright
    bild = os.environ.get("MW_BILDER") or tempfile.mkdtemp(prefix="fern_bilder_")
    with sync_playwright() as p:
        b = p.chromium.launch()
        for name, vw, vh in (("handy", 390, 844), ("ipad", 820, 1180)):
            ctx = b.new_context(viewport={"width": vw, "height": vh}, http_credentials={"username": "Don", "password": PW})
            pg = ctx.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.on("dialog", lambda d: d.accept())
            pg.goto(f"http://127.0.0.1:{port}/", wait_until="domcontentloaded")
            pg.wait_for_function("typeof trustLoad === 'function'", timeout=30000)
            pg.evaluate("""() => { const st = document.createElement('style'); st.textContent = '#g2w,.g2m{display:none!important}'; document.head.appendChild(st);
                const tb = document.createElement('div'); tb.id = 'tb'; tb.style.cssText = 'position:fixed;inset:0;z-index:99999;overflow:auto;padding:10px;background:var(--bg,#fff)';
                document.body.appendChild(tb); window.TRUSTF = {u: '', d: ''}; trustLoad(document.getElementById('tb')); }""")   # 4.94.0: the settings have their own card (fold 639wh) - only the one in #tb counts
            pg.wait_for_selector("#tb #trust-box .trust-dev", timeout=15000)
            errs.clear()                                    # only errors of the card (the page behind it has no camera here)
            n_all = pg.locator("#tb #trust-box .trust-dev").count()
            ok(n_all >= 3, f"{name}: {n_all} Geräte gezeigt")
            ok(pg.evaluate("document.getElementById('tb').scrollWidth <= document.getElementById('tb').clientWidth + 1"), f"{name}: kein seitliches Scrollen")
            ok(pg.locator("#tb #trust-box b", has_text="<b>fett</b>").count() == 1 and pg.locator("#tb #trust-box b b").count() == 0,
               f"{name}: Gerätename mit HTML als Text")
            ok(pg.locator("#tb #trust-box .trust-old").count() >= 1, f"{name}: alte Geräte grau markiert")
            sels = pg.locator("#tb #trust-box .trust-filter select")
            sels.nth(0).select_option("Kevin")
            pg.wait_for_timeout(600)
            n_k = pg.locator("#tb #trust-box .trust-dev").count()
            ok(0 < n_k < n_all, f"{name}: Filter Benutzer Kevin {n_k} von {n_all}")
            pg.locator("#tb #trust-box .trust-filter select").nth(0).select_option("")
            pg.wait_for_timeout(600)
            pg.screenshot(path=os.path.join(bild, f"geraete_{name}.png"), full_page=True)
            kk = pg.locator("#tb #trust-box .trust-sug", has_text="Mac · Safari")
            ok(kk.count() == 1 and "5 × Mac · Safari (Don)" in kk.first.inner_text() and "alle zusammenfassen?" in kk.first.inner_text(),
               f"{name}: EINE Karte «5 × Mac · Safari (Don) – alle zusammenfassen?» ({kk.count()})")
            cbs = kk.first.locator("input[type=checkbox]")
            ok(cbs.count() == 5 and all(cbs.nth(i).is_checked() for i in range(5)) and "zuletzt" in kk.first.inner_text().lower(),
               f"{name}: 5 Häkchen, alle vorgewählt, mit «zuletzt gebraucht»")
            if name == "ipad":                              # the last device: the page of the phone saw the five ticks first
                for i in (1, 2, 3, 4):
                    cbs.nth(i).uncheck()
                ok(kk.first.locator("button", has_text="Zusammenfassen").is_disabled(), "ipad: nur 1 Häkchen = «Zusammenfassen» gesperrt")
                cbs.nth(1).check(); cbs.nth(2).check()
                before = len({e['dev'] for e in CFG['trusted']})
                kk.first.locator("button", has_text="Zusammenfassen").click()
                pg.wait_for_timeout(1200)
                ok(len({e['dev'] for e in CFG['trusted']}) == before - 2, "ipad: 3 angehakte Geräte zusammengefasst (Rückfrage bestätigt)")
                kk = pg.locator("#tb #trust-box .trust-sug", has_text="Mac · Safari")
                ok(kk.count() == 1 and "3 × Mac · Safari" in kk.first.inner_text(), "ipad: danach «3 × Mac · Safari»")
                kk.first.locator("button", has_text="Nein, verschiedene Geräte").click()
                pg.wait_for_timeout(1200)
                ok(pg.locator("#tb #trust-box .trust-sug", has_text="Mac · Safari").count() == 0, "ipad: «Nein» – Karte weg (gemerkt)")
            if name == "handy":
                pg.locator("#tb #trust-box .trust-dev[data-dev='" + "d" * 12 + "'] button[title]").first.click()
                pg.locator("#tb #trust-box .trust-dev input").fill("Handy Test")
                pg.locator("#tb #trust-box button", has_text="✓").click()
                pg.wait_for_function("document.querySelector('#tb #trust-box') && document.querySelector('#tb #trust-box').textContent.includes('Handy Test')", timeout=10000)
                ok(True, "handy: Umbenennen in der Karte")
                andere = pg.locator("#tb #trust-box .trust-sug").filter(has_not_text="Mac · Safari")
                if andere.count():
                    before = len({e['dev'] for e in CFG['trusted']})
                    andere.first.locator("button", has_text="Zusammenfassen").click()
                    pg.wait_for_timeout(1200)
                    ok(len({e['dev'] for e in CFG['trusted']}) == before - 1, "handy: Zusammenfassen nach Rückfrage")
            ok(not errs, f"{name}: keine JS-Fehler {errs[:2]}")
            ctx.close()
        b.close()
    print("  Bilder:", bild)
    srv.shutdown()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--browser", action="store_true")
    a = ap.parse_args()
    datei = a.datei or neueste()
    print("Datei:", os.path.basename(datei))
    teil_a(datei, a.browser)
    print("FEHLER:" if FEHLER else "Alles ok.", len(FEHLER) if FEHLER else "")
    for f in FEHLER:
        print("  -", f)
    sys.exit(1 if FEHLER else 0)


if __name__ == "__main__":
    main()
