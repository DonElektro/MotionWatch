#!/usr/bin/env python3
"""Test «Spurlos» mit mehreren Handys und Monitor (MoveEye Teil 639zzrb + games/spurlos/), immer gegen die ECHTE Vermittlung.

  1. Vermittlung (gebaute Datei geladen, Flask-Testclient und der echte Spiele-Port): die vier Wege, Grössen, Plätze, Themen
     (nur der Wirt sendet «bild», die Markierungen der Jäger gehen nie an ihn), wartende Anfragen begrenzt.
  2. Browser (Playwright) gegen ein echtes MoveEye (--headless --demo): 4 Handys und ein Monitor spielen ganze Partien in der
     kleinen und der grossen Stadt, dazwischen laden zwei neu und kommen zurück; ein Handy tritt über die QR-Adresse bei.
  3. Sicherheit: ein veränderter Wirt schickt HTML und Unsinn in allen Feldern, ebenso ein veränderter Gast -> nichts davon läuft
     oder erscheint, kein JavaScript-Fehler; der Ort des Agenten steht nie zu früh im Bild.

  python3 werkzeuge/spurlos_fern_test.py [--datei webcam_bewegung_X.py] [--ohne-browser] [--ms 40]
"""
import argparse
import base64
import json
import os
import random
import re
import shutil
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
from schach_fern_test import FEHLER, frei_port, lan_ip, neueste, ok  # noqa: E402

BOESE = '<img src=x onerror="window.__xss=1"><b class=eingeschleust>x</b>'


def vermittlung_pruefen(ns):
    print("1. Vermittlung (Flask-Testclient und echter Spiele-Port)", flush=True)
    CFG, SL, G_ = ns["CFG"], ns["SL"], ns["SL_GRENZEN"]
    CFG.update(https_extra=False, lang="de")
    PW = "Fern-Admin-" + base64.b16encode(os.urandom(4)).decode().lower()
    assert ns["web_pw_set"](PW)[0]
    for name, role, perms in (("Kim", "kid", None), ("Cus", "custom", [])):
        d = {"action": "add", "name": name, "password": name.lower() + "-pass-1", "role": role}
        if perms is not None:
            d["perms"] = perms
        okk, err = ns["users_action"](d)
        assert okk, err
    ws = ns["WebStream"](None)
    ws._serve = lambda app, ctx: None
    ws.start()
    auth = lambda u, p: {"Authorization": "Basic " + base64.b64encode(f"{u}:{p}".encode()).decode()}
    H, HK, HC = auth("admin", PW), auth("Kim", "kim-pass-1"), auth("Cus", "cus-pass-1")
    LAN, TS = "192.168.1.20", "100.101.102.103"

    def api(op, d=None, args=None, pre="/spurlosfern", h=None, ip=LAN):
        h = H if h is None else h
        k = ws.app.test_client(use_cookies=False)
        r = k.post(pre + "/" + op, json=d, headers=h, environ_base={"REMOTE_ADDR": ip}) if d is not None \
            else k.get(pre + "/" + op, query_string=args or {}, headers=h, environ_base={"REMOTE_ADDR": ip})
        return r.status_code, (r.get_json(silent=True) or {})

    st, A = api("neu", {})
    ok(st == 200 and re.fullmatch("[%s]{4}" % ns["SL_ABC"], A.get("code", "")) and len(A.get("token", "")) >= 20, f"Raum eröffnen: Code {A.get('code')}")
    code, ta = A["code"], A["token"]
    st, B = api("beitreten", {"code": code.lower()}, h=HK)
    ok(st == 200 and B.get("token") not in (None, "", ta), "Kind (Recht «Spiele») tritt bei, eigener Schlüssel")
    ok(api("info", h={})[0] == 401, "ohne Anmeldung: 401 (Hauptadresse)")
    ok(api("info", h=HC)[0] == 403 and api("neu", {}, h=HC)[0] == 403, "eigene Rechte ohne «Spiele»: 403")
    ok(api("info", pre="/spiele/spurlosfern", h={})[0] == 200 and api("info", pre="/spiele/spurlosfern", h={}, ip=TS)[0] == 404, "/spiele: nur im eigenen WLAN")
    ok(api("info", pre="/p/falsch/spurlosfern", h={}, ip=TS)[0] == 404, "/p/<falsch>: zu")
    ns["party_open"](1.0)
    key = ns["PARTY"]["key"]
    ok(api("senden", {"code": code, "token": B["token"], "t": "bef", "d": {}}, pre=f"/p/{key}/spurlosfern", h={}, ip=TS)[0] == 200, "Gast über den Spieler-Link, «Spiele freigeben» an: senden ja")
    ns["party_close"]()
    st, j = api("info", pre=f"/p/{key}/spurlosfern", h={}, ip=TS)
    ok(st == 404 and j.get("fehler") == "zu", "«Spiele freigeben» aus: zu")
    ok(api("neu")[0] == 404, "GET/POST vertauscht: 404")
    r = ws.app.test_client(use_cookies=False).post("/spurlosfern/neu", json={}, headers=dict(H, Origin="http://evil.example"), environ_base={"REMOTE_ADDR": LAN})
    ok(r.status_code == 403, f"Hauptadresse: fremde Seite (Origin) abgelehnt ({r.status_code})")
    ok(api("senden", {"code": code, "token": B["token"], "t": "bild", "d": {}})[0] == 400, "ein Jäger kann kein «bild» senden")
    api("senden", {"code": code, "token": B["token"], "t": "mark", "d": {"m": [1]}})
    ok(all(m[1] != "mark" for m in api("holen", args={"code": code, "token": ta, "nr": 0})[1]["m"]), "Markierungen gehen nie an das Gerät des Agenten")
    ok(api("senden", {"code": code, "token": ta, "t": "bild", "d": {"x": "y" * 7000}})[0] == 200 and api("senden", {"code": code, "token": ta, "t": "bild", "d": {"x": "y" * 9000}})[0] == 413
       and api("senden", {"code": code, "token": ta, "t": "bild", "d": {"x": "y" * 13000}})[0] == 413, "Grössen: 7 KB ja, 9 KB und 13 KB nein")
    ok(all(api("beitreten", {"code": code})[0] == 200 for _ in range(G_["plaetze"] - 2)) and api("beitreten", {"code": code})[1].get("fehler") == "besetzt", f"{G_['plaetze']} Plätze, dann besetzt")
    nr = api("holen", args={"code": code, "token": ta, "nr": 0})[1]["nr"]; fertig = []
    fs = [threading.Thread(target=lambda: fertig.append(api("holen", args={"code": code, "token": ta, "nr": nr})[0]), daemon=True) for _ in range(10)]
    for f in fs:
        f.start(); time.sleep(.05)
    time.sleep(1.0)
    ok(SL["warter"] == 1 and len(fertig) == 9, f"10 Anfragen eines Platzes: es wartet nur die neuste ({SL['warter']})")
    t0 = time.time(); ok(api("info")[0] == 200 and time.time() - t0 < 1, "andere Anfragen antworten dabei sofort")
    api("senden", {"code": code, "token": B["token"], "t": "bef", "d": {}}); fs[-1].join(3)
    ok(len(fertig) == 10 and SL["warter"] == 0, "eine Nachricht weckt die wartende Anfrage")
    lan = lan_ip()
    if not lan:
        ns["lan_guest_ip"] = lambda ip, fwd="": not fwd
        lan = "127.0.0.1"
    CFG["web_port"] = frei_port() - 2; ns["GAMESRV"]["port"] = 0; ns["games_server_start"]()
    gp = ns["GAMESRV"]["port"]; op = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def port(pfad, d=None, hdr=None):
        rq = urllib.request.Request(f"http://{lan}:{gp}{pfad}", data=None if d is None else json.dumps(d).encode(), headers=dict({"Content-Type": "application/json"} if d is not None else {}, **(hdr or {})))
        try:
            with op.open(rq, timeout=30) as x:
                return x.status, x.read()
        except urllib.error.HTTPError as e:
            return e.code, e.read()
    st, b = port("/spurlosfern/neu", {}, {"Origin": f"http://{lan}:{gp}"})
    ok(st == 200 and json.loads(b).get("code") and json.loads(port("/spurlosfern/info")[1]).get("port") == gp, f"Spiele-Port {gp}: Raum von der eigenen Seite")
    ok(port("/spurlosfern/neu", {}, {"Origin": "http://evil.example"})[0] == 403 and port("/spurlosfern/neu", {}, {"X-Forwarded-For": "1.2.3.4"})[0] == 403, "Spiele-Port: fremde Seite und Tunnel 403")
    ok(port("/spurlosfern/../api/state")[0] == 404, "Spiele-Port: keine anderen MoveEye-Adressen")


def zug(pg, rnd):
    """ein Schritt auf einem Handy, nur mit Antippen; True, wenn etwas getan wurde"""
    t = pg.inner_text("#frage")
    if "verbunden" in t or "schaust" in t:
        return False
    if "Wohin" in t or "beginnt" in t or "Bis wohin" in t:
        z = pg.evaluate("SP.ziele")
        if z:
            pg.wait_for_function("SP.ruht"); x, y = pg.evaluate("i => SP.px(i)", rnd.choice(z)); pg.touchscreen.tap(x, y); pg.wait_for_timeout(120)
        if "beginnt" in t or "Bis" in t:
            return True
        k = pg.locator("#kn button")
        if k.count():
            k.first.tap(); return True
        return False
    k = pg.locator("#kn button"); n = k.count()
    if n:
        k.nth(0 if n == 1 or rnd.random() < .65 else 1).tap(); return True
    return False


def partie(handys, monitor, gross, rnd, neu_laden):
    a = handys[0]; leck = 0
    a.bring_to_front(); a.locator("#lobby .stadtw button").nth(1 if gross else 0).tap(); a.wait_for_timeout(400); a.tap("#los")
    for pg in handys + [monitor]:
        pg.wait_for_function("SP.P && SP.P.ph !== 'lobby'", timeout=15000)
    ende = time.time() + 300; n = 0
    while time.time() < ende and a.evaluate("SP.S.ph") != "ende":
        for i, pg in enumerate(handys):
            pg.bring_to_front()
            if i or a.evaluate("SP.S.ph") == "agent":
                zug(pg, rnd)
            if a.evaluate("SP.S.ph") == "ende":
                break
            leck += monitor.evaluate("SP.S !== null || (SP.P.ph !== 'ende' && SP.P.weg !== null)")
        n += 1
        if n == 3 and neu_laden and a.evaluate("SP.S.ph") != "ende":
            neu_laden = False
            for pg in (handys[1], a):
                pg.bring_to_front(); pg.reload(); pg.tap("#weiter"); pg.wait_for_function("SP.P && SP.P.ph !== 'lobby'", timeout=15000)
    if gross:
        ok(not neu_laden, "Jäger und Agent laden mitten im Spiel neu: «Weiterspielen» geht")
    a.wait_for_timeout(1500)
    alle = [pg.evaluate("SP.P.ph + SP.P.grund + SP.P.r") for pg in handys + [monitor]]
    ok(len(set(alle)) == 1 and alle[0].startswith("ende"), f"{'grosse' if gross else 'kleine'} Stadt: Partie fertig, auf allen fünf Geräten gleich ({alle[0]})")
    ok(not leck, "der Ort des Agenten steht nie zu früh im Bild")


def browser_pruefen(datei, ms):
    print(f"2. Vier Handys und ein Monitor gegen ein echtes MoveEye (--headless --demo), {ms} ms Verzögerung", flush=True)
    from rechte_schutz_test import Geraet, PASSWORT
    from playwright.sync_api import sync_playwright
    port = frei_port(); g = Geraet(datei, port); gd = os.path.join(g.cfg, "games"); q = os.path.join(REPO, "games", "spurlos")
    shutil.copytree(q, os.path.join(gd, "spurlos"), ignore=shutil.ignore_patterns("kachel.json"))
    k = json.load(open(os.path.join(q, "kachel.json"), encoding="utf-8")); k.pop("lizenz", None)
    json.dump({"version": "test", "games": [k]}, open(os.path.join(gd, "games.json"), "w"))
    lan = lan_ip(); g.start(demo=True); rnd = random.Random(7)
    haupt = f"http://127.0.0.1:{port}/games/spurlos/"; spiele = f"http://{lan}:{port + 2}/g/spurlos/" if lan else haupt
    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"], **({"executable_path": os.environ["CHROME"]} if os.environ.get("CHROME") else {}))

            def seite(name, url, vp=(390, 780), langsam=ms):
                c = br.new_context(viewport={"width": vp[0], "height": vp[1]}, has_touch=True, is_mobile=True, http_credentials={"username": "admin", "password": PASSWORT})
                c.add_init_script("if (!localStorage.getItem('spurlos-ich')) localStorage.setItem('spurlos-ich', JSON.stringify({tipps: true, av: -1}))")
                pg = c.new_page(); pg.fehler = []; pg.set_default_timeout(10000)
                pg.on("pageerror", lambda e: pg.fehler.append(f"{name}: {str(e)[:300]}"))
                if langsam:
                    s = c.new_cdp_session(pg); s.send("Network.enable")
                    s.send("Network.emulateNetworkConditions", {"offline": False, "latency": langsam, "downloadThroughput": -1, "uploadThroughput": -1})
                pg.goto(url, wait_until="load", timeout=30000); pg.wait_for_function("window.SP && SP.art === 'pi'", timeout=20000); return pg
            a = seite("Agent", spiele); a.tap("#mehr summary"); a.tap("#neu"); a.wait_for_selector("#lQr svg"); code = a.inner_text("#code")
            adr = a.evaluate("c => SP.raumAdresse(c)", code)
            ok(adr == spiele + "#raum-" + code.lower(), f"QR-Code: {adr}")
            js = []
            for i in range(3):
                j = seite(f"Jäger {i + 1}", adr if i < 2 else haupt)
                if i < 2:
                    ok(code in j.inner_text("#raumT"), "Adresse aus dem QR-Code: Raum schon ausgefüllt"); j.tap("#raumJ")
                else:
                    j.tap("#mehr summary"); j.fill("#ein", code); j.tap("#bei")
                j.locator("#rollen button").first.tap(); j.wait_for_selector("text=Du ✓"); js.append(j)
            m = seite("Monitor", adr, (1180, 820)); m.tap("#raumM"); m.wait_for_function("SP.P")
            h = [a] + js
            partie(h, m, False, rnd, True)
            a.bring_to_front(); a.locator("#kn button").nth(1).tap(); a.wait_for_selector("#lobby:not([hidden])")
            partie(h, m, True, rnd, True)
            f = [x for p in h + [m] for x in p.fehler]; ok(not f, "keine JavaScript-Fehler" + "".join(" " + x for x in f[:3]))
            # 3. veränderte Geräte
            print("3. Sicherheit", flush=True)
            st, A = g.req("/spurlosfern/neu", {}); opfer = seite("Opfer", haupt + "#raum-" + A["code"].lower()); opfer.tap("#raumJ"); opfer.wait_for_timeout(500)
            gut = {"sid": "abcdefgh", "ph": "jagd", "n": 5, "r": 1, "jp": [1, 8, 15], "via": ["f"], "wer": ["abcdefgh", None, None], "da": [True] * 3}
            for i, d in enumerate([{"sid": BOESE, "ph": BOESE}, dict(gut, via=[BOESE, "f"], na=[BOESE] * 4, zeig={"3": BOESE}, sperr=[BOESE, 1], ans=[{"r": BOESE}] * 3, av=[BOESE, 99, -5, 2], grund=BOESE, vor={"jp": BOESE}, q={"x": BOESE}),
                                   dict(gut, n=6, jp=[BOESE, 2, 3]), dict(gut, n=7, ph="ende", weg=[BOESE, 1, 999], jh=[[BOESE] * 3], grund="zeit", sieg="a"), {"sid": "abcdefgh"}, dict(gut, n=1e300, g=BOESE)]):
                g.req("/spurlosfern/senden", {"code": A["code"], "token": A["token"], "t": "bild", "d": d}); opfer.wait_for_timeout(250)
            ok(not opfer.fehler and not opfer.evaluate("window.__xss || document.querySelectorAll('.eingeschleust, img[src=x]').length"), "veränderter Wirt: beim Jäger läuft nichts Fremdes" + "".join(" " + x for x in opfer.fehler[:2]))
            w = seite("Wirt", haupt); w.tap("#mehr summary"); w.tap("#neu"); w.wait_for_selector("#lQr svg"); st, B = g.req("/spurlosfern/beitreten", {"code": w.inner_text("#code")})
            for d in ({"id": BOESE}, {"id": "hunter01", "sid": "", "name": BOESE, "av": BOESE, "bef": [{"a": "nimm", "i": BOESE, "n": 1}, {"a": "nimm", "i": 0, "n": 2}, {"a": "zug", "z": BOESE, "i": 0, "n": 3}, BOESE, None]}):
                g.req("/spurlosfern/senden", {"code": w.inner_text("#code"), "token": B["token"], "t": "bef", "d": d}); w.wait_for_timeout(300)
            ok(not w.fehler and not w.evaluate("window.__xss || document.querySelectorAll('.eingeschleust, img[src=x]').length") and "<" not in w.inner_text("#rollen"), "veränderter Jäger: beim Wirt läuft nichts Fremdes" + "".join(" " + x for x in w.fehler[:2]))
            br.close()
        ok(g.log().lower().count("spurlos") <= 3, "Protokoll sparsam")
    finally:
        g.stop()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--datei", default=""); ap.add_argument("--ohne-browser", action="store_true"); ap.add_argument("--ms", type=int, default=40)
    a = ap.parse_args(); datei = os.path.abspath(a.datei or neueste()); print("Datei:", os.path.basename(datei), flush=True)
    home = tempfile.mkdtemp(prefix="mw_spurlosfern_"); os.environ["MOTIONWATCH_HOME"] = home
    ns = {"__name__": "mw_spurlosfern_test", "__file__": datei}
    exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
    ns["DATA_DIR"] = home; ns["log_event"] = lambda *x, **k: None
    ok(ns["sl_selftest"]().startswith("Spurlos"), "Selbsttest 639zzrb")
    vermittlung_pruefen(ns)
    if not a.ohne_browser:
        try:
            browser_pruefen(datei, a.ms)
        except Exception as e:
            ok(False, f"Browser: {e.__class__.__name__} {str(e)[:500]}")
    shutil.rmtree(home, ignore_errors=True)
    for f in FEHLER:
        print("FEHLER:", f)
    print("Spurlos-mehrere-Handys-Test:", "OK" if not FEHLER else f"{len(FEHLER)} Fehler"); sys.stdout.flush()
    os._exit(1 if FEHLER else 0)                                  # (Spiele-Port und Web-Fäden laufen als Hintergrund-Fäden)


if __name__ == "__main__":
    main()
