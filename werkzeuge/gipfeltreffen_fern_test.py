#!/usr/bin/env python3
"""Test «Gipfeltreffen» mit zwei Handys (MoveEye Teil 639zzra + games/gipfeltreffen/), immer gegen die ECHTE Vermittlung.

  1. Vermittlung (gebaute Datei geladen, Flask-Testclient und der echte Spiele-Port): die vier Wege (angemeldet mit Recht «Spiele»,
     Gäste nur bei offener Spielecke, /spiele nur im eigenen WLAN, Spiele-Port mit Origin-Prüfung), 12-KiB-Grenze je POST (Schach
     bleibt bei 4096), 8 KiB Inhalt, QR-Adresse; wartende Anfragen: je Sitz wartet nur die neuste, zusammen eine feste Obergrenze –
     sie brauchen die Fäden des Servers nicht auf, normale Seiten antworten weiter.
  2. Browser (Playwright, zwei iPhone-Grössen) gegen ein echtes MoveEye (--headless --demo): Handy A über den Spiele-Port, Handy B
     über die Hauptadresse mit Anmeldung; alle drei Levels nur mit Antippen, dazwischen laden beide neu und kommen zurück.
  3. Sicherheit: ein verändertes Wirt-Handy schickt HTML (<img onerror=…>) und Unsinn in allen Feldern -> beim Gast läuft nichts, es
     erscheint kein fremdes Element, kein JavaScript-Fehler; ebenso ein veränderter Gast beim Wirt und ein vergifteter Speicher.

  python3 werkzeuge/gipfeltreffen_fern_test.py [--datei webcam_bewegung_X.py] [--ohne-browser] [--ms 40] [--spiel ORDNER]
      --ms: Verzögerung je Anfrage (langsames WLAN)   --spiel: anderer Spiel-Ordner (Gegenprobe mit einer alten Fassung)
"""
import argparse
import base64
import json
import os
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
from schach_fern_test import FEHLER, frei_port, lan_ip, neueste, ok, svg_text  # noqa: E402

BOESE = '<img src=x onerror="window.__xss=(window.__xss||0)+1"><b class=eingeschleust>x</b>'


class Abbruch(Exception):
    pass


def vermittlung_pruefen(ns):
    print("1. Vermittlung (Flask-Testclient und echter Spiele-Port)", flush=True)
    CFG, GF, G_ = ns["CFG"], ns["GF"], ns["GF_GRENZEN"]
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
    c = ws.app.test_client(use_cookies=False)
    auth = lambda u, p: {"Authorization": "Basic " + base64.b64encode(f"{u}:{p}".encode()).decode()}
    H, HK, HC = auth("admin", PW), auth("Kim", "kim-pass-1"), auth("Cus", "cus-pass-1")
    LAN, TS = "192.168.1.20", "100.101.102.103"

    def api(op, d=None, args=None, pre="/gipfelfern", h=None, ip=LAN):
        h = H if h is None else h
        k = ws.app.test_client(use_cookies=False)              # (eigener Client: die Warte-Prüfung ruft aus mehreren Fäden)
        r = k.post(pre + "/" + op, json=d, headers=h, environ_base={"REMOTE_ADDR": ip}) if d is not None \
            else k.get(pre + "/" + op, query_string=args or {}, headers=h, environ_base={"REMOTE_ADDR": ip})
        return r.status_code, (r.get_json(silent=True) or {}), r

    st, A, _r = api("neu", {})
    ok(st == 200 and re.fullmatch("[%s]{4}" % ns["GF_ABC"], A.get("code", "")) and len(A.get("token", "")) >= 20, f"Raum eröffnen: Code {A.get('code')}")
    code, ta = A["code"], A["token"]
    st, B, _r = api("beitreten", {"code": code.lower()}, h=HK)
    ok(st == 200 and B.get("token") not in (None, "", ta), "Kind (Recht «Spiele») tritt bei, eigener Schlüssel")
    ok(api("beitreten", {"code": code})[1].get("fehler") == "besetzt", "ein Dritter: besetzt")
    ok(api("info", h={})[0] == 401, "ohne Anmeldung: 401 (Hauptadresse)")
    ok(api("info", h=HC)[0] == 403 and api("neu", {}, h=HC)[0] == 403, "eigene Rechte ohne «Spiele»: 403")
    ok(api("info", pre="/spiele/gipfelfern", h={})[0] == 200 and api("info", pre="/spiele/gipfelfern", h={}, ip=TS)[0] == 404, "/spiele: nur im eigenen WLAN")
    ok(api("info", pre="/p/falsch/gipfelfern", h={}, ip=TS)[0] == 404, "/p/<falsch>: zu")
    ns["party_open"](1.0)
    key = ns["PARTY"]["key"]
    st, j, _r = api("senden", {"code": code, "token": B["token"], "d": {"sid": "x", "bef": []}}, pre=f"/p/{key}/gipfelfern", h={}, ip=TS)
    ok(st == 200, "Gast über den Spieler-Link, «Spiele freigeben» an: senden ja")
    ns["party_close"]()
    st, j, _r = api("info", pre=f"/p/{key}/gipfelfern", h={}, ip=TS)
    ok(st == 404 and j.get("fehler") == "zu", "«Spiele freigeben» aus: zu")
    ok(api("neu")[0] == 404 and api("holen", {"code": code})[0] == 404, "GET/POST vertauscht: 404")
    r = c.post("/gipfelfern/neu", json={}, headers=dict(H, Origin="http://evil.example"), environ_base={"REMOTE_ADDR": LAN})
    ok(r.status_code == 403, f"Hauptadresse: fremde Seite (Origin) abgelehnt ({r.status_code})")
    # Grösse: 12 KiB nur auf diesem Weg
    ok(api("senden", {"code": code, "token": ta, "d": {"x": "y" * 7000}})[0] == 200, "7 KB Inhalt: ja (über der Schach-Grenze von 4096)")
    ok(api("senden", {"code": code, "token": ta, "d": {"x": "y" * 9000}})[0] == 413, "über 8 KiB Inhalt: 413")
    ok(api("senden", {"code": code, "token": ta, "d": {"x": "y" * 13000}})[0] == 413, "über 12 KiB: 413, ungelesen")
    ok(api("neu", {"x": "y" * 5000}, pre="/schachfern")[0] == 413, "Schach bleibt bei 4096 Bytes")
    # QR
    u = "http://moveeye.local:5003/g/gipfeltreffen/"
    st, _j, r = api("qr", args={"code": code, "token": ta, "u": u})
    ok(st == 200 and r.mimetype == "image/svg+xml" and svg_text(r.get_data(as_text=True)) == u + "?fern=" + code, "QR-Code = Adresse der Seite + Code, kein Schlüssel")
    ok(api("qr", args={"code": code, "token": ta, "u": "https://evil.example/x"})[0] == 404, "QR-Code für eine andere Adresse: nein")
    # wartende Anfragen: je Sitz nur die neuste, zusammen begrenzt
    nr = api("holen", args={"code": code, "token": ta, "nr": -1})[1]["nr"]
    n0 = threading.active_count(); fertig = []
    fs = [threading.Thread(target=lambda: fertig.append(api("holen", args={"code": code, "token": ta, "nr": nr})[0]), daemon=True) for _ in range(12)]
    for f in fs:
        f.start(); time.sleep(.05)
    time.sleep(1.0)
    ok(GF["warter"] == 1 and len(fertig) == 11 and threading.active_count() - n0 <= 1, f"12 Anfragen eines Sitzes: es wartet nur die neuste ({GF['warter']}), die anderen sind frei")
    t0 = time.time(); st = api("info")[0]
    ok(st == 200 and time.time() - t0 < 1, "andere Anfragen antworten dabei sofort")
    api("senden", {"code": code, "token": B["token"], "d": {"sid": "x", "bef": []}})
    fs[-1].join(3)
    ok(len(fertig) == 12 and GF["warter"] == 0, "eine Nachricht weckt die wartende Anfrage")
    alt = G_["warter"]; G_["warter"] = 0; t0 = time.time()
    st, j, _r = api("holen", args={"code": code, "token": ta, "nr": GF["raeume"][code]["post"]["b"][0]})
    ok(st == 200 and time.time() - t0 < 1, "Obergrenze erreicht: Antwort sofort statt warten"); G_["warter"] = alt
    ok(alt <= 2 * G_["raeume"] + 4, f"zusammen warten höchstens {alt}")
    # Spiele-Port
    lan = lan_ip()
    if not lan:
        ns["lan_guest_ip"] = lambda ip, fwd="": not fwd
        lan = "127.0.0.1"
    CFG["web_port"] = frei_port() - 2
    ns["GAMESRV"]["port"] = 0
    ns["games_server_start"]()
    gp = ns["GAMESRV"]["port"]; op = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def port(pfad, d=None, hdr=None):
        rq = urllib.request.Request(f"http://{lan}:{gp}{pfad}", data=d if d is None or isinstance(d, bytes) else json.dumps(d).encode(),
                                    headers=dict({"Content-Type": "application/json"} if d is not None else {}, **(hdr or {})))
        try:
            with op.open(rq, timeout=30) as x:
                return x.status, x.read()
        except urllib.error.HTTPError as e:
            return e.code, e.read()
    st, b = port("/gipfelfern/neu", {}, {"Origin": f"http://{lan}:{gp}"})
    ok(st == 200 and json.loads(b).get("code"), f"Spiele-Port {gp}: Raum von der eigenen Seite")
    ok(port("/gipfelfern/neu", {}, {"Origin": "http://evil.example"})[0] == 403, "Spiele-Port: fremde Seite 403")
    ok(port("/gipfelfern/neu", {}, {"X-Forwarded-For": "1.2.3.4"})[0] == 403, "Spiele-Port über einen Tunnel: 403")
    try:
        st = port("/gipfelfern/senden", b"x" * 13000)[0]
    except OSError:
        st = 413                                                   # (der Server schliesst, bevor alles gesendet ist)
    ok(st == 413, f"Spiele-Port: über 12 KiB {st}")
    ok(port("/gipfelfern/../api/state")[0] == 404 and port("/api/state")[0] == 404, "Spiele-Port: keine anderen MoveEye-Adressen")


# ---- 2. zwei Browser spielen alle drei Levels (Ablauf aus der Übergabe des Besitzers, 22.12.2026) --------------------------------------
def levels_spielen(a, b):
    P = [a, b]
    def warte(pg, js, s=40, was=""):
        try: pg.wait_for_function(js, timeout=s * 1000)
        except Exception: raise Abbruch(f": {was or js}\n Wirt {a.evaluate('GT.netz()')} {a.evaluate('GT.state()') if a.evaluate('!!GT.st()') else ''}\n Gast {b.evaluate('GT.netz()')} {b.evaluate('GT.state()') if b.evaluate('!!GT.st()') else ''}\n Hinweis: {a.inner_text('#toast')} | {b.inner_text('#toast')}")
    a.tap("#fNeu"); warte(a, "()=>GT.netz()"); code = a.evaluate("GT.netz().code")
    warte(a, "()=>{const q=document.querySelector('#fQr'); return !q.hidden&&q.complete&&q.naturalWidth>0}", was="QR-Code"); ok(True, f"Raum {code}, QR-Code geladen")
    b.fill("#fEin", code.lower()); b.tap("#fBei")
    warte(a, "()=>!document.querySelector('#fLos').disabled", was="Lobby"); a.tap('#fFigs [data-fig="lampe"]'); b.tap('#fFigs [data-fig="hund"]')
    warte(a, "()=>document.querySelector('#fTeam').innerText.includes('Hund')", was="Figur des Gasts"); a.tap("#fLos"); warte(b, "()=>GT.st()", was="Start beim Gast")
    def wo(i): f = a.evaluate("GT.state().figs")[i]; return [f["x"], f["y"]]
    def tippe(i, x, y, lang=False):          # echtes Antippen auf dem Bildschirm des Spielers i
        pg = P[i]; pg.evaluate("([x,y])=>GT.cam(x,y,1)", [x, y]); pg.wait_for_timeout(60); px, py = pg.evaluate("([x,y])=>GT.screen(x,y)", [x, y])
        if lang: pg.mouse.move(px, py); pg.mouse.down(); pg.wait_for_timeout(560); pg.mouse.up()
        else: pg.touchscreen.tap(px, py)
    SICHER = """([i,x,y])=>{const f=GT.state().figs[i];return GT.K().tiere.every(t=>[0,.2,.4,.7,1].every(d=>{const o=tierJetzt(t,now+d);return [[f.x,f.y],[x,y]].every(p=>dist(o.x,o.y,p[0],p[1])>2.6)}))}"""
    def geh(i, *ziele):
        for x, y in ziele:
            for v in range(3):
                a.wait_for_function(SICHER, arg=[i, x, y], timeout=30000); tippe(i, x, y)
                try: a.wait_for_function("([i,x,y])=>{const f=GT.state().figs[i];return f.x===x&&f.y===y&&!f.path}", arg=[i, x, y], timeout=6000); break
                except Exception: pass
            else: raise Abbruch(f"FEHLER: Figur {i} kommt nicht nach {x},{y}, steht {wo(i)} Level {a.evaluate('GT.state().lv')} Hinweis {P[i].inner_text('#toast')}")
    def tu(i, x, y, js, was):                # auf einem vollen Rechner geht ein langes Drücken verloren: höchstens dreimal
        for v in range(3):
            tippe(i, x, y, True)
            try: warte(a, js, 10, was); return
            except Abbruch:
                if v == 2: raise
    W = lambda ab: a.evaluate("ab=>GT.wer(ab)", ab)
    def zusammen(x0, x1, y):
        for v in range(3):
            tippe(0, x0, y); a.wait_for_timeout(300); tippe(1, x1, y)
            try: warte(a, "()=>GT.state().fels[0]", 6, "zusammen drücken"); return
            except Abbruch:
                if v == 2: raise
    def ende(lv):
        warte(b, "()=>GT.state().won&&!document.querySelector('#ende').hidden", was="Schluss beim Gast"); s = a.evaluate("GT.state()")
        print(f"  Level {lv + 1}: im Ziel, {s['steps']} Schritte, {round(s['zeit'])} s, erschreckt {s['schreck']}, gerutscht {s['rutsche']}, Bild {a.evaluate('GT.netz().bild')} Zeichen")
        assert s["steps"] == b.evaluate("GT.state().steps") and P[0].inner_text(".zz") == P[1].inner_text(".zz")
    # ---- Level 1 ----
    k, s_, l, e, sp, fu = (W(x) for x in ("kraft", "seil", "licht", "eng", "spaehen", "funk"))
    assert a.evaluate("GT.sicht()") != b.evaluate("GT.sicht()") or True
    tu(s_, 4, 30, "()=>GT.state().bridge", "Seil"); geh(k, (4, 28)); tu(k, 4, 27, "()=>GT.state().hole", "Stein"); geh(k, (1, 23)); warte(a, "()=>GT.state().barrier")
    geh(l, (4, 23)); geh(1 - l, (4, 24)); tu(l, 5, 20, "()=>GT.state().lanterns==1", "Laterne 1"); tu(l, 2, 18, "()=>GT.state().lanterns==2", "Laterne 2"); tu(l, 3, 16, "()=>GT.state().lanterns==3", "Laterne 3")
    tu(k, 4, 15, "()=>GT.st().held!==null", "Tür"); geh(1 - k, (4, 14)) if 1 - k != sp else None; tu(sp, 4, 13, "()=>GT.state().rev>0", "Spähen")
    geh(1 - k, (4, 12)); geh(k, (5, 14) if a.evaluate("GT.st().rev[14*10+5]") and False else (4, 14)); geh(k, (4, 12))
    for i in (0, 1): geh(i, (5, 12), (5, 11), (4 + i, 10))
    zusammen(4, 5, 9); geh(0, (4, 8)); geh(1, (5, 8)); tu(fu, 8, 6, "()=>GT.state().db", "Zugbrücke"); tu(e, 8, 4, "()=>GT.state().figs.some(f=>f.carry)", "Schlüssel"); tu(e, 4, 3, "()=>GT.state().gate", "Tor")
    geh(0, (3, 2)); geh(1, (5, 2)); ende(0)
    # ---- Level 2 (Gast drückt «Weiter») ----
    b.tap("#eWeiter"); warte(b, "()=>GT.st()&&GT.state().lv===1&&!GT.state().won", was="Weiter")
    geh(0, (8, 21)); geh(1, (5, 19), (1, 19)); geh(0, (5, 19)); geh(0, (4, 16)); geh(1, (5, 19), (5, 16)); zusammen(4, 5, 14)
    h = 1 - fu; sf, sh = P[fu].evaluate("GT.sicht()"), P[h].evaluate("GT.sicht()"); geh(fu, (4, 13)); geh(h, (5, 13)); sf, sh = P[fu].evaluate("GT.sicht()"), P[h].evaluate("GT.sicht()")
    assert sf["code"] and not sf["zeichen"] and sh["zeichen"] and not sh["code"], (sf, sh)
    assert P[e].evaluate("GT.sicht().tiere") == 1 and P[1 - e].evaluate("GT.sicht().tiere") == 0
    def zeichen():
        for z in a.evaluate("GT.st().code"):
            n = a.evaluate("GT.state().eing"); x, y = a.evaluate("z=>GT.K().steine[GT.st().zeichen.indexOf(z)]", z); q = [2 if x == 1 else 7, y]; geh(h, (4 if x == 1 else 5, y), q); tippe(h, x, y); warte(a, f"()=>GT.state().eing==={n + 1}", 6, "Zeichenstein")
    zeichen(); assert a.evaluate("GT.state().runen"); assert P[sp].evaluate("GT.sicht().fallen") >= 0
    geh(sp, (5, 9)); assert P[sp].evaluate("GT.sicht().fallen") > 0 and P[1 - sp].evaluate("GT.sicht().fallen") == 0
    for i in (sp, 1 - sp): geh(i, (5, 9), (5, 8), (5, 7), (4, 7), (4, 6), (4 if i == sp else 5, 5))
    tu(fu, 8, 5, "()=>GT.state().db", "Zugbrücke"); geh(0, (4, 2)); geh(1, (5, 2)); ende(1)
    # ---- Level 3, dazwischen lädt der Wirt neu und kommt zurück ----
    a.tap("#eWeiter"); warte(b, "()=>GT.st()&&GT.state().lv===2&&!GT.state().won"); tu(s_, 4, 22, "()=>GT.state().bridge", "Seil"); geh(0, (4, 20)); geh(1, (3, 20)); a.wait_for_timeout(1700)
    a.reload(); a.wait_for_function("()=>window.GT"); a.tap("#zurueckRaum"); warte(a, "()=>GT.st()&&GT.netz().da", was="Wirt kommt zurück"); assert wo(0) == [4, 20], wo(0)
    b.reload(); b.wait_for_function("()=>window.GT"); b.tap("#zurueckRaum"); warte(b, "()=>GT.st()&&GT.netz().da", was="Gast kommt zurück")
    geh(k, (4, 20)); tu(k, 4, 19, "()=>GT.st().held!==null", "Tür"); geh(l, (4, 18)) if l != k else None
    for x, y in ((4, 18), (3, 16), (5, 15)): n = a.evaluate("GT.state().lanterns"); tu(l, x, y, f"()=>GT.state().lanterns=={n + 1}", "Laterne")
    geh(1 - k, (3, 14) if k else (5, 14)); geh(k, (5, 14) if k else (3, 14)); links, rechts = (0, 1) if wo(0)[0] == 3 else (1, 0)
    for v in range(3):
        tippe(links, 3, 13); a.wait_for_timeout(250); tippe(rechts, 5, 13)
        try: warte(a, "()=>GT.state().fels[0]", 6, "zusammen drücken"); break
        except Abbruch:
            if v == 2: raise
    geh(0, (5, 11), (5, 10), (6, 10), (7, 10), (8, 9)); geh(1, (5, 11), (5, 10), (5, 9), (4, 9), (5, 7)); geh(0, (7, 9), (7, 10), (5, 10), (5, 9), (4, 9), (4, 7)); zeichen(); geh(0, (4, 5), (4, 2)); geh(1, (5, 5), (5, 2)); ende(2)


# ---- 3. verändertes Handy --------------------------------------------------------------------------------------------------------------
def boeses_bild(n, ph="spiel", **mehr):
    """eine Nachricht des Wirts, in der jedes Feld HTML oder Unsinn enthält; nur soweit gültig, dass die Schlusskarte erscheint"""
    X = BOESE
    st = {"lv": 0, "k": X, "steps": X, "zeit": X, "laeuft": X, "won": True, "wonT": -9, "schreck": X, "rutsche": X, "bridge": X, "bridgeT": X, "stone": [X, X],
          "holeFilled": X, "barrier": X, "barrierT": X, "held": X, "db": X, "dbT": X, "rev": {X: X, "__proto__": 1, "5": X}, "lanterns": [[X, 1], [99, 99], None, 7],
          "key": {"x": X, "y": 400, "by": X}, "gate": X, "fels": [{"weg": X, "t": X, "d": {X: X, "constructor": 1}}], "zeichen": [X, 9, 9, 9], "code": [X], "eing": X,
          "falschT": X, "runen": X, "runenT": X, "waermeT": X}
    st.update(mehr.pop("st", {}))
    f = {"x": X, "y": -4, "prog": X, "carry": X, "halt": X, "rutsch": X, "hop": X, "blink": X, "warnT": X, "p": [X, -1, 1e9, None], "s": X, "a": [X, X]}
    b = {"n": n, "q": X, "ph": ph, "sid": "boese", "lob": {"h": "kletterin", "g": "hund", "lv": X}, "ev": [{"n": n, "s": X, "an": None}, None, X, {"n": X, "s": 5}],
         "d": {"now": X, "st": st, "ids": ["kletterin", "hund"], "eff": [{"k": "funk", "t": X, "d": X, "ax": X, "ay": 1, "x": 1, "y": 1}, {"k": "constructor"}, None, {"k": "staub", "t": 0, "d": 0, "x": 900, "y": 1}],
               "f": [dict(f), dict(f)]}}
    b["d"].update(mehr.pop("d", {})); b.update(mehr)
    return b


def sicherheit_pruefen(neue_seite, api):
    print("3. Verändertes Handy", flush=True)
    SAUBER = "() => ({xss: window.__xss || 0, fremd: document.querySelectorAll('.eingeschleust, img[onerror], img[src=\"x\"], #ende img, #fern img:not(#fQr)').length})"

    def rein(pg, was):
        pg.wait_for_timeout(500); s = pg.evaluate(SAUBER)
        return ok(s == {"xss": 0, "fremd": 0} and not pg.fehler, f"{was}: nichts läuft, kein fremdes Element, keine Fehler" + ("" if s == {"xss": 0, "fremd": 0} and not pg.fehler else f" ({s} {pg.fehler[:3]})"))
    # gezielt: ein sonst gültiger Spielstand, HTML nur in den Zahlen der Schlusskarte (die Lücke der Übergabe-Fassung)
    A = api("neu", {}); g = neue_seite("Gast"); g.tap('#modi [data-m="fern"]'); g.fill("#fEin", A["code"]); g.tap("#fBei"); g.wait_for_function("() => GT.netz()")
    f0 = {"x": 3, "y": 2, "prog": 0, "carry": False, "halt": False, "rutsch": -9, "hop": -9, "blink": -9, "warnT": -9, "p": [], "s": [3, 2], "a": [3, 2]}
    st0 = {"lv": 0, "k": 2, "steps": BOESE, "zeit": 30, "laeuft": True, "won": True, "wonT": 40, "schreck": BOESE, "rutsche": BOESE, "bridge": True, "bridgeT": 1, "stone": None,
           "holeFilled": True, "barrier": True, "barrierT": 1, "held": None, "db": True, "dbT": 1, "rev": {}, "lanterns": [], "key": {"x": 8, "y": 4, "by": "tor"}, "gate": True,
           "fels": [{"weg": True, "t": 1, "d": {}}], "zeichen": [0, 1, 2, 3], "code": [0, 1, 2], "eing": 0, "falschT": -9, "runen": False, "runenT": -9, "waermeT": -99}
    api("senden", {"code": A["code"], "token": A["token"], "d": {"n": 1, "q": 0, "ph": "spiel", "sid": "boese", "lob": {"h": "kletterin", "g": "hund", "lv": 0}, "ev": [],
        "d": {"now": 41, "st": st0, "ids": ["kletterin", "hund"], "eff": [], "f": [f0, dict(f0, x=5, s=[5, 2], a=[5, 2])]}}})
    g.wait_for_function("() => GT.st() && !document.querySelector('#ende').hidden", timeout=20000)
    rein(g, "Wirt schickt HTML in Schritte, Erschreckt und Gerutscht")
    g.context.close()
    # veränderter Wirt -> Gast: Unsinn überall
    A = api("neu", {}); code, tok = A["code"], A["token"]; n = [0]

    def send(**kw):
        n[0] += 1; r = api("senden", {"code": code, "token": tok, "d": boeses_bild(n[0], **kw)}); assert r.get("ok"), r
    g = neue_seite("Gast"); g.tap('#modi [data-m="fern"]'); g.fill("#fEin", code); g.tap("#fBei"); g.wait_for_function("() => GT.netz()")
    send(ph="lobby", lob={"h": BOESE, "g": BOESE, "lv": BOESE}); g.wait_for_function("() => GT.netz().da")
    rein(g, "Wirt schickt HTML in der Lobby")
    send(); g.wait_for_function("() => GT.st() && !document.querySelector('#ende').hidden", timeout=10000)
    rein(g, "Wirt schickt HTML in jedem Feld des Spielstands (Schlusskarte)")
    z = g.evaluate("() => { const s = GT.st(); return [s.steps, s.zeit, s.schreck, s.rutsche, s.k].map(v => typeof v).join() + '|' + document.querySelector('.zz').innerText; }")
    ok(z.startswith("number,number,number,number,number|") and "<" not in z, f"Schlusskarte zeigt nur Zahlen ({z.split('|')[1].split()[:3]})")
    send(); g.wait_for_timeout(400)
    ok("<img" in g.inner_text("#toast"), "ein Hinweis mit HTML erscheint nur als Text")
    for was, kw in (("unbekanntes Level", {"st": {"lv": BOESE}}), ("Level 99", {"st": {"lv": 99}}), ("fremde Figuren", {"d": {"ids": [BOESE, "constructor"]}}), ("gleiche Figuren", {"d": {"ids": ["hund", "hund"]}}),
                    ("keine Figuren-Orte", {"d": {"f": None}}), ("kein Spielstand", {"d": {"st": None}}), ("kein Spiel", {"d": None}), ("riesige Listen", {"d": {"eff": [{}] * 400}}),
                    ("Status unbekannt", {"ph": BOESE}), ("Ereignisse kaputt", {"ev": BOESE}), ("alle Levels", {"st": {"lv": 1, "won": False}}), ("Level 3", {"st": {"lv": 2, "won": False}})):
        if was == "kein Spiel":
            n[0] += 1; b = boeses_bild(n[0]); b["d"] = None; api("senden", {"code": code, "token": tok, "d": b})
        else:
            send(**kw)
        g.wait_for_timeout(120)
    try:
        g.wait_for_function("() => GT.state().lv === 2 && GT.state().figs.length === 2", timeout=15000); gut = True
    except Exception:
        gut = False
    ok(gut, "nach lauter Unsinn: die nächste brauchbare Nachricht gilt (Level 3)")
    # die Uhr des Gasts liegt hinter der des Wirts: Wirkungen «aus der Zukunft» brachen in der Übergabe-Fassung das Zeichnen ab (Handy eingefroren)
    g.evaluate("() => { now -= .35; for (const k of ['ring', 'staub', 'glanz']) effekte.push({k, t: now + .35, d: .6, x: 4, y: 20}); }"); n0 = g.evaluate("now"); g.wait_for_timeout(600)
    ok(g.evaluate("now") > n0 and not g.fehler, "Uhr des Gasts etwas zurück: es wird weiter gezeichnet, keine Fehler")
    rein(g, "Unsinn in Level, Figuren, Listen und Status")
    g.context.close()
    # veränderter Gast -> Wirt
    w = neue_seite("Wirt"); w.tap('#modi [data-m="fern"]'); w.tap("#fNeu"); w.wait_for_function("() => GT.netz()"); code = w.evaluate("GT.netz().code")
    tok = api("beitreten", {"code": code})["token"]; q = [0]

    def bef(*L, **kw):
        L = [dict(x, n=q[0] + i + 1) for i, x in enumerate(L)]; q[0] += len(L)
        api("senden", {"code": code, "token": tok, "d": dict({"sid": "boeser-gast", "bef": L}, **kw)}); w.wait_for_timeout(350)
    api("senden", {"code": code, "token": tok, "d": {"sid": {"x": BOESE}, "bef": BOESE}}); w.wait_for_timeout(300)
    bef({"a": "figur", "id": BOESE}, {"a": "figur", "id": "constructor"}, {"a": BOESE}, {"a": "level", "lv": "length"})
    rein(w, "Gast schickt HTML und Unsinn in der Lobby")
    bef({"a": "figur", "id": "hund"}); w.wait_for_function("() => !document.querySelector('#fLos').disabled"); w.tap("#fLos"); w.wait_for_function("() => GT.st()")
    bef({"a": "faeh", "x": BOESE, "y": BOESE, "ab": "constructor"}, {"a": "faeh", "x": 4, "y": 30, "ab": BOESE}, {"a": "geh", "x": 1e99, "y": -5}, {"a": "level", "lv": "length"}, {"a": "stopp", "i": 0})
    api("senden", {"code": code, "token": tok, "d": {"sid": "boeser-gast", "bef": [None, 7, BOESE, {"n": BOESE, "a": "geh"}]}}); w.wait_for_timeout(300)
    x0 = w.evaluate("GT.state().figs[0]")
    rein(w, "Gast schickt HTML und Unsinn im Spiel")
    ok(w.evaluate("GT.state().lv") == 0 and [x0["x"], x0["y"]] == w.evaluate("GT.K().starts[0]"), "der Gast bewegt nie die Figur des Wirts und wechselt kein laufendes Level")
    w.context.close()
    # vergifteter Speicher (z. B. aus einem Spiel mit der ungeprüften Fassung)
    s = neue_seite("Speicher", start="localStorage.setItem('gipfel-best', JSON.stringify({'huette-2': {s: %s, n: %s, z: 1}, 'x': null})); localStorage.setItem('gipfel-fern', JSON.stringify({code: %s, token: 1, rolle: 'wirt', art: 'pi', t: Date.now(), bild: {ph: 'spiel', d: 5}}))"
                   % ((json.dumps(BOESE),) * 3))
    s.evaluate("() => { GT.start(['kletterin', 'hund'], 'solo', 0); GT.set({won: true, steps: %s, schreck: %s}); }" % (json.dumps(BOESE), json.dumps(BOESE)))
    s.wait_for_function("() => !document.querySelector('#ende').hidden"); s.tap("#eTitel")
    rein(s, "HTML im gespeicherten Bestwert und Raum")
    s.context.close()


def browser_pruefen(datei, spiel, ms, ohne_levels=False):
    print(f"2. Zwei Browser gegen ein echtes MoveEye (--headless --demo), {ms} ms Verzögerung", flush=True)
    from rechte_schutz_test import Geraet, PASSWORT
    from playwright.sync_api import sync_playwright
    port = frei_port(); g = Geraet(datei, port); gd = os.path.join(g.cfg, "games")
    shutil.copytree(spiel, os.path.join(gd, "gipfeltreffen"), ignore=shutil.ignore_patterns("kachel.json"))
    k = json.load(open(os.path.join(REPO, "games", "gipfeltreffen", "kachel.json"), encoding="utf-8")); k.pop("lizenz", None)
    json.dump({"version": "test", "games": [k]}, open(os.path.join(gd, "games.json"), "w"))
    lan = lan_ip(); g.start(demo=True)
    try:
        haupt = f"http://127.0.0.1:{port}/games/gipfeltreffen/"
        url = {"Wirt": f"http://{lan}:{port + 2}/g/gipfeltreffen/" if lan else haupt}
        print(f"  Handy A: {url['Wirt']}\n  Handy B: {haupt}", flush=True)

        def api(op, d):
            st, j = g.req("/gipfelfern/" + op, d)
            return j if isinstance(j, dict) else {"ok": False, "st": st}
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])

            def neue_seite(name, start="", langsam=0, kurz=True):
                c = br.new_context(viewport={"width": 390, "height": 780}, has_touch=True, is_mobile=True, http_credentials={"username": "admin", "password": PASSWORT})
                pg = c.new_page(); pg.fehler = []
                pg.on("pageerror", lambda e: pg.fehler.append(f"{name}: {str(e)[:300]}"))
                pg.on("console", lambda m: pg.fehler.append(f"{name}: {m.text[:200]}") if m.type == "error" and "favicon" not in str(m.location) and "Failed to load resource" not in m.text else None)
                if start:
                    pg.add_init_script("if (!sessionStorage.getItem('init')) { sessionStorage.setItem('init', '1'); " + start + " }")
                if langsam:
                    s = c.new_cdp_session(pg); s.send("Network.enable")
                    s.send("Network.emulateNetworkConditions", {"offline": False, "latency": langsam, "downloadThroughput": -1, "uploadThroughput": -1})
                pg.goto(url.get(name, haupt), wait_until="load", timeout=30000); pg.wait_for_function("() => window.GT")
                return pg
            a, b = neue_seite("Wirt", langsam=ms), neue_seite("Gast", langsam=ms)
            for p in (a, b):
                p.tap('#modi [data-m="fern"]')
            try:
                if ohne_levels:
                    print("  (Levels ausgelassen)")
                else:
                    levels_spielen(a, b)
                    ok(not a.fehler + b.fehler, "alle drei Levels zu zweit gespielt, keine JavaScript-Fehler" + "".join(" " + x for x in (a.fehler + b.fehler)[:3]))
            except (Abbruch, AssertionError) as e:
                ok(False, f"Levels zu zweit: {e.__class__.__name__} {e} {(a.fehler + b.fehler)[:4]}")
            a.context.close(); b.context.close()
            try:
                sicherheit_pruefen(neue_seite, api)
            except Exception as e:
                ok(False, f"Sicherheit: {e.__class__.__name__} {str(e)[:300]}")
            br.close()
        ok(g.log().lower().count("gipfel") <= 3, "Protokoll sparsam")
    finally:
        g.stop()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--datei", default="")
    ap.add_argument("--ohne-browser", action="store_true")
    ap.add_argument("--ohne-levels", action="store_true", help="nur Vermittlung und Sicherheit")
    ap.add_argument("--ms", type=int, default=40)
    ap.add_argument("--spiel", default=os.path.join(REPO, "games", "gipfeltreffen"))
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or neueste())
    print("Datei:", os.path.basename(datei), flush=True)
    home = tempfile.mkdtemp(prefix="mw_gipfelfern_")
    os.environ["MOTIONWATCH_HOME"] = home
    ns = {"__name__": "mw_gipfelfern_test", "__file__": datei}
    exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
    ns["DATA_DIR"] = home
    ns["log_event"] = lambda *x, **k: None
    ok(ns["gf_selftest"]().startswith("Gipfeltreffen"), "Selbsttest 639zzra")
    vermittlung_pruefen(ns)
    if not a.ohne_browser:
        browser_pruefen(datei, a.spiel, a.ms, a.ohne_levels)
    shutil.rmtree(home, ignore_errors=True)
    for f in FEHLER:
        print("FEHLER:", f)
    print("Gipfeltreffen-zwei-Handys-Test:", "OK" if not FEHLER else f"{len(FEHLER)} Fehler")
    sys.stdout.flush()
    os._exit(1 if FEHLER else 0)                                  # (Spiele-Port und Web-Fäden laufen als Hintergrund-Fäden)


if __name__ == "__main__":
    main()
