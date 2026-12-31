#!/usr/bin/env python3
"""Test «Spurlos» mit mehreren Handys und Monitor (MoveEye Teil 639zzrb + games/spurlos/), immer gegen die ECHTE Vermittlung.

  1. Vermittlung (gebaute Datei geladen, Flask-Testclient und der echte Spiele-Port): die vier Wege, Grössen, Plätze, Themen
     (nur der Wirt sendet «bild», die Markierungen der Jäger gehen nie an ihn), wartende Anfragen begrenzt.
  2. Browser (Playwright) gegen ein echtes MoveEye (--headless --demo): 4 Handys und ein Monitor spielen ganze Partien in der
     kleinen und der grossen Stadt, dazwischen laden zwei neu und kommen zurück; ein Handy tritt über die QR-Adresse bei.
     Danach dasselbe mit dem Monitor als Wirt («Raum als Monitor öffnen»): zwei tippen gleichzeitig auf «Agent», gestartet wird am Handy des
     Agenten und am Monitor, Monitor und Handy des Agenten laden mitten im Spiel neu; sein Ort stimmt immer und bleibt für die anderen geheim.
     Spielleiter «Funzel» (Besitzer 30.12.2026, moveeye-5): Empfang in drei Schritten, Sprechblase, Stimme, Leiste, Erklärung, Szenen, alles ganz
     im Bild in vier Grössen; er verrät nie den Ort des Agenten und nie eine Antwort an einen Jäger; die Jäger ziehen der Reihe nach.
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
    st, C = api("neu", {}); gs = [api("beitreten", {"code": C["code"]})[1]["token"] for _ in range(2)]
    api("senden", {"code": C["code"], "token": gs[0], "t": "mark", "d": {"m": [1]}}); api("senden", {"code": C["code"], "token": C["token"], "t": "bild", "d": {"agp": "g2"}})
    sicht = [[m[1] for m in api("holen", args={"code": C["code"], "token": t, "nr": 0})[1]["m"]] for t in gs]
    ok(sicht == [["bild"], ["bild"]], "Monitor als Wirt: der Agent an seinem Handy bekommt keine Markierungen")
    ok(all(api("senden", {"code": C["code"], "token": C["token"], "t": "bild", "d": {"agp": x}})[0] == 200 for x in (["g2"], {}, 5, "a", "g99")), "Unsinn als Platz des Agenten stört nicht")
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


def tippe(pg, k):
    """einen Knopf antippen. Verschwindet er dazwischen, weil der Zug eines anderen Geräts ankam, ist das kein Fehler (31.12.2026: rot
    nach 10 s Warten auf einen Knopf, den es nicht mehr gab); ist er noch da und lässt sich nicht antippen, schon"""
    text = k.inner_text() if k.count() else ""
    try:
        k.tap(timeout=2000); return True
    except Exception:
        if k.count() and k.inner_text(timeout=1000) == text and text:
            k.tap()                                          # still there: must work (10 s, otherwise red)
            return True
        return False


def ruhig(pg, was, bitte=1.2, laengstens=20):
    """warten, bis unterwegs nichts mehr ankommt: der Stand bleibt so lange gleich -> er"""
    alt, seit, ende = None, time.time(), time.time() + laengstens
    while time.time() < ende:
        x = pg.evaluate(was)
        if x != alt:
            alt, seit = x, time.time()
        elif time.time() - seit >= bitte:
            break
        pg.wait_for_timeout(100)
    return alt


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
            return tippe(pg, k.first)
        return False
    k = pg.locator("#kn button"); n = k.count()
    if n:
        return tippe(pg, k.nth(0 if n == 1 or rnd.random() < .65 else 1))
    return False


def erster_zug(h, rnd, phase):
    """nur der Agent zieht, die Jäger warten; danach sind sie dran"""
    h.bring_to_front(); ende = time.time() + 20
    while time.time() < ende and phase() == "agent":
        zug(h, rnd); h.wait_for_timeout(150)


def partie(handys, monitor, gross, rnd, neu_laden):
    a = handys[0]; leck = 0
    a.bring_to_front(); a.locator("#lobby .stadtw button").nth(1 if gross else 0).tap(); a.wait_for_timeout(400); a.tap("#los")
    for pg in handys + [monitor]:
        pg.wait_for_function("SP.P && SP.P.ph !== 'lobby'", timeout=15000)

    def laden():
        for pg in (handys[1], a):
            # zuerst in Ruhe: Der letzte Zug eines Jägers kann noch unterwegs sein, dann beginnt während des Neuladens zu Recht die nächste Runde
            ruhig(a, "JSON.stringify([SP.P, SP.S])"); pg.bring_to_front(); vor = a.evaluate("[SP.S.r, SP.S.via.length].join()"); pg.reload(); pg.tap("#weiter"); pg.wait_for_function("SP.P && SP.P.ph !== 'lobby'", timeout=15000)
            ok(a.evaluate("[SP.S.r, SP.S.via.length].join()") == vor, f"mitten im Spiel neu geladen: weiter mit Runde und Zügen {vor}")
    if neu_laden:                                        # immer nach dem ersten Zug des Agenten: Da läuft jede Partie noch, auch die kürzeste
        erster_zug(a, rnd, lambda: a.evaluate("SP.S.ph")); laden()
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
            laden()                                      # und später nochmals, wenn die Partie so lange dauert
    a.wait_for_timeout(1500)
    alle = [pg.evaluate("SP.P.ph + SP.P.grund + SP.P.r") for pg in handys + [monitor]]
    ok(len(set(alle)) == 1 and alle[0].startswith("ende"), f"{'grosse' if gross else 'kleine'} Stadt: Partie fertig, auf allen fünf Geräten gleich ({alle[0]})")
    ok(not leck, "der Ort des Agenten steht nie zu früh im Bild")


def monitor_partie(m, h, rnd, neu_laden):
    """Monitor ist der Wirt, h[0] das Handy des Agenten. Rot, wenn der Ort falsch oder bei anderen sichtbar war"""
    alle = [m] + h; schlecht = []; ende = time.time() + 300; n = 0
    for pg in alle:
        pg.wait_for_function("SP.P && SP.P.ph !== 'lobby' && (SP.rolle !== 'agent' || SP.S)", timeout=15000)

    def laden():
        for pg in (h[0], m, h[1]):
            ruhig(m, "JSON.stringify([SP.P, SP.S])"); pg.bring_to_front(); vor = pg.evaluate("SP.S && SP.hier(SP.S)"); pg.reload(); pg.tap("#weiter")
            pg.wait_for_function("SP.P && SP.P.ph !== 'lobby' && (SP.rolle !== 'agent' || SP.S)", timeout=15000)
            if vor is not None and pg.evaluate("SP.hier(SP.S)") != vor:
                schlecht.append("nach dem Neuladen ist der Ort anders")
    if neu_laden:                                        # gleich nach dem ersten Zug des Agenten, da läuft jede Partie noch
        erster_zug(h[0], rnd, lambda: m.evaluate("SP.S.ph")); laden()
    while time.time() < ende and m.evaluate("SP.S.ph") != "ende":
        for i, pg in enumerate(h):
            pg.bring_to_front()
            if i or m.evaluate("SP.S.ph") == "agent":
                zug(pg, rnd)
            if m.evaluate("SP.S.ph") == "ende":
                break
            w = m.evaluate("[SP.S.r, SP.S.via.length, SP.hier(SP.S)]"); a = h[0].evaluate("SP.S && [SP.S.r, SP.S.via.length, SP.hier(SP.S)]")
            if a and a[:2] == w[:2] and a[2] != w[2]:
                schlecht.append("Agent sieht den falschen Ort")
            for pg2 in h[1:] + [m]:
                x = pg2.evaluate("[SP.P.weg, SP.P.zeig, SP.P.via.length, SP.szene && SP.szene.agent, SP.P.ph, SP.rolle, SP.ZEIGT]")
                if x[4] != "ende" and (x[0] is not None or (x[3] is not None and x[2] not in x[6]) or any(int(r) > x[2] for r in x[1])) or x[5] == "agent":
                    schlecht.append("Ort zu früh sichtbar")
            v = m.evaluate("""() => { const P = SP.P, t = document.querySelector('#satz').textContent + ' | ' + document.querySelector('#fLeiste').textContent;
              return [t, P.ph === 'jagd' && !(P.via.length in P.zeig) && t.includes('«' + SP.NAMEN[SP.hier(SP.S)] + '»'), document.querySelectorAll('#fLeiste > div').length]; }""")
            if v[1] or "Ja, er" in v[0] or "Nein, " in v[0] or v[2] != 3:
                schlecht.append("Spielleiter verrät etwas: " + v[0][:120])
            f_ = m.evaluate("SP.P.fertig")
            if f_ != sorted(f_, reverse=True):
                schlecht.append("nicht der Reihe nach: %s" % f_)
            if any(pg2.evaluate("SP.S !== null || SP.ks !== ''") for pg2 in h[1:]):
                schlecht.append("Jäger hat Geheimes")
        n += 1
        if n == 3 and neu_laden and m.evaluate("SP.S.ph") != "ende":
            laden()
    m.wait_for_timeout(1500)
    e = [pg.evaluate("SP.P.ph + SP.P.grund + SP.P.r + SP.P.weg") for pg in alle]
    ok(len(set(e)) == 1 and e[0].startswith("ende"), f"Monitor als Wirt: Partie fertig, auf allen fünf Geräten gleich ({e[0][:16]})")
    ok(not schlecht, "Ort des Agenten: an seinem Handy richtig, bei allen anderen geheim " + " · ".join(sorted(set(schlecht))))


def stufe(m, n):
    """Empfang des Spielleiters: zu Schritt n (1 Anmelden, 2 Rollen, 3 Los) mit den Tasten «Weiter» / «Zurück»"""
    for _ in range(4):
        s = int(m.get_attribute("#lobby", "data-s"))
        if s == n:
            return
        m.tap("#lWei" if s < n else "#lZur"); m.wait_for_timeout(80)


def passt(m, wo):
    """nichts ragt hinaus, die Sprechblase und die Tasten sind ganz zu sehen (iPad quer, klein, hoch, gross)"""
    vor = m.viewport_size
    for b, h_ in ((1180, 820), (1024, 700), (834, 1112), (1366, 1024)):
        m.set_viewport_size({"width": b, "height": h_}); m.wait_for_timeout(250)
        r = m.evaluate("""() => { const W = innerWidth, H = innerHeight, aus = [], q = [...document.querySelectorAll('#leiter, #satz, #ton, #fLeiste > div, #fOben, #lPl > div, #lKopf, #lobby .reihe button, #fKn button, #rollen > div')].filter(e => e.offsetParent);
          for (const e of q) { const r = e.getBoundingClientRect(); if (r.left < -1 || r.right > W + 1 || r.top < -1 || r.bottom > H + 1) aus.push((e.id || e.className || e.tagName) + ' ' + Math.round(r.left) + '-' + Math.round(r.right) + ' ' + Math.round(r.top) + '-' + Math.round(r.bottom)); }
          const S = document.querySelector('#satz'); if (S.scrollHeight > S.clientHeight + 2) aus.push('Satz abgeschnitten'); if (document.documentElement.scrollWidth > W + 1) aus.push('seitlich'); return [q.length, aus]; }""")
        ok(r[0] >= 5 and not r[1], f"{wo}, {b} × {h_}: alles ganz im Bild {r[1][:4]}")
    m.set_viewport_size(vor); m.wait_for_timeout(200)


def monitor_wirt_pruefen(seite, spiele, haupt, rnd):
    m = seite("iPad", spiele, (1180, 820)); ok(m.is_visible("#neuM"), "«Dieses Gerät führt das Spiel» steht gleich auf der Startseite")
    ok("führt das Spiel" in m.inner_text("#neuM"), "die Taste heisst so")
    m.tap("#neuM"); m.wait_for_selector("#lQr svg"); code = m.inner_text("#code"); adr = m.evaluate("c => SP.raumAdresse(c)", code)
    ok(adr == spiele + "#raum-" + code.lower() + "-m" and m.evaluate("document.querySelector('#lQr').getBoundingClientRect().width") > 300, f"iPad: grosser QR-Code {adr}")
    m.wait_for_function("SP.satz.includes('Kamera')"); ok(m.locator("#lPl .leer").count() == 4, "Empfang: Funzel sagt, was zu tun ist, vier Plätze sind frei"); passt(m, "Anmelden")
    m.tap("#ton"); m.wait_for_function("SP.ton[1] && SP.ton[3] === 'scan0.mp3'"); ok(m.get_attribute("#ton", "aria-pressed") == "true", "ein Tipp: Die Stimme spricht (Aufnahme vom Pi, ohne Internet)")
    stufe(m, 3); m.tap("#los"); ok("kein Agent" in m.inner_text("#info"), "Start ohne Agent: Hinweis"); passt(m, "Los"); stufe(m, 1)
    h = [seite(f"Handy {i + 1}", adr) for i in range(4)]
    ok(h[0].is_visible("#raumAg") and h[0].is_visible("#raumJa") and not h[0].is_visible("#raumM"), "nach dem Scannen: «Ich bin der Agent» oder «Ich bin Jäger»")
    for pg in h[:2]:                                                      # zwei wollen Agent sein
        pg.evaluate("document.querySelector('#raumAg').click()")
    for pg in h[2:]:
        pg.bring_to_front(); pg.tap("#raumJa"); pg.wait_for_function("SP.P")
    for pg in h[:2]:
        pg.bring_to_front(); pg.wait_for_function("SP.P && SP.P.agda && (SP.rolle === 'agent' || SP.ks === '')")
    r = [pg.evaluate("SP.rolle") for pg in h]; ok(sorted(r) == ["agent", "jaeger", "jaeger", "jaeger"], f"zwei tippen «Agent»: genau einer ist es ({r[:2]})")
    zweiter = h[r[:2].index("jaeger")]; ok("schon jemand" in zweiter.inner_text("#info"), "der andere erfährt es und ist Jäger")
    h.sort(key=lambda pg: pg.evaluate("SP.rolle") != "agent"); m.bring_to_front(); m.wait_for_function("SP.P.jz === 3")
    m.wait_for_function("SP.gesagt.includes('scan4')"); ok(m.locator("#lPl > div:not(.leer)").count() == 4, "iPad: Alle vier Plätze sind besetzt, Funzel sagt es"); passt(m, "Vier da")
    stufe(m, 2); ok(m.locator("#rollen > .rolle").count() == 4, "Schritt 2: vier Rollen"); passt(m, "Rollen")
    h[0].bring_to_front(); h[0].tap("#rollen button"); h[0].wait_for_function("SP.rolle === 'jaeger'"); h[0].locator("#rollen button").first.tap(); h[0].wait_for_function("SP.rolle === 'agent'")
    ok(True, "Agent gibt die Rolle ab und nimmt sie wieder")
    m.bring_to_front(); stufe(m, 3); ok(m.is_checked("#erkl"), "ab Werk erklärt Funzel die erste Runde")
    h[0].bring_to_front(); h[0].tap("#los"); m.bring_to_front(); m.wait_for_function("SP.satz.startsWith('Ich erkläre')", timeout=15000); passt(m, "Erklärung")
    m.locator("#fKn button", has_text="überspringen").tap(); m.wait_for_function("SP.satz.startsWith('Der Agent flieht')"); ok(m.locator("#fKn button").count() == 0, "«Erklärung überspringen»: Funzel sagt nur noch das Nötige")
    # Der erste Zug in Ruhe: Nur der Agent zieht, die Jäger warten, bis Funzel es gesagt hat. Vorher las der Test die Sätze erst nach der ganzen
    # Partie: Bei schnellem Spiel fallen Sätze weg, das Neuladen leert die Liste, und nach einer Runde war manchmal schon Schluss.
    erster_zug(h[0], rnd, lambda: m.evaluate("SP.P.ph"))
    ok(m.evaluate("[SP.P.ph, SP.P.r, SP.P.via.length].join()") == "jagd,1,1", "Runde 1: Der Agent ist gezogen, die Jäger sind dran")
    m.bring_to_front(); m.wait_for_function("SP.gesagt.includes('dran0')", timeout=20000); G = m.evaluate("SP.gesagt")
    i_ = [i for i, x in enumerate(G) if x.startswith("weg") or x == "da"]; ok(len(i_) == 1 and i_[0] < G.index("dran0"), f"im Spiel: womit der Agent fuhr, danach wer dran ist ({G[-2:]})")
    monitor_partie(m, h, rnd, True)               # gestartet am Handy des Agenten
    m.bring_to_front(); g_ = m.evaluate("SP.P.grund"); m.wait_for_function("k => SP.gesagt.includes(k)", arg="entkommen" if g_ == "zeit" else g_); ok(True, f"Schluss: Funzel sagt, wer gewonnen hat ({g_})")
    passt(m, "Schluss")
    if m.is_visible("#szene"):
        m.tap("#szene")
    ok(not m.is_visible("#szene"), "ein Tipp schliesst die gezeichnete Szene")
    for s_ in ("da", "gefasst", "umzingelt", "entkommen"):
        m.evaluate("k => SP.zeigeSzene(k)", s_); ok(m.is_visible("#szene svg"), f"Szene «{s_}» ist da"); m.tap("#szene")
    m.locator("#fKn button").nth(1).tap(); m.wait_for_selector("#lobby:not([hidden])"); stufe(m, 3); m.locator("#lobby .stadtw button").nth(1).tap(); m.wait_for_timeout(300); m.tap("#los")
    monitor_partie(m, h, rnd, False); ok(True, "Agent, Monitor und Jäger haben mitten im Spiel neu geladen und weitergespielt")
    h[0].bring_to_front(); h[0].locator("#kn button").first.tap(); m.wait_for_function("SP.P.ph === 'agent' && SP.P.r === 1"); ok(True, "«Nochmals» am Handy des Agenten")
    m.bring_to_front(); m.tap("#menue3"); m.tap("#mRollen"); m.tap("#mRollen"); m.wait_for_selector("#lobby:not([hidden])"); h[0].wait_for_function("SP.P.ph === 'lobby'"); ok(True, "am Monitor abbrechen: alle sind wieder bei den Rollen")
    f = [x for p in h + [m] for x in p.fehler]; ok(not f, "Monitor als Wirt: keine JavaScript-Fehler" + "".join(" " + x for x in f[:3]))
    for p in h + [m]:
        p.context.close()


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
            for p in h + [m]:
                p.context.close()
            print("   Monitor als Wirt", flush=True); monitor_wirt_pruefen(seite, spiele, haupt, rnd)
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
            w = seite("Wirt-Monitor", haupt, (1180, 820)); w.tap("#neuM"); w.wait_for_selector("#lQr svg"); c = w.inner_text("#code"); KS, MK = "ab" * 16, "kennzei1"
            def gast(**d):
                g.req("/spurlosfern/senden", {"code": c, "token": T, "t": "bef", "d": d}); w.wait_for_timeout(300)
            T = g.req("/spurlosfern/beitreten", {"code": c})[1]["token"]; gast(id="agent001", sid="", ks=KS, bef=[{"a": "nimm", "i": 3, "mk": MK, "n": 1}])
            T = g.req("/spurlosfern/beitreten", {"code": c})[1]["token"]; gast(id="hunter01", sid="", ks="cd" * 16, bef=[{"a": "nimm", "i": 3, "mk": "kennzei2", "n": 1}])
            ok(w.evaluate("SP.P.ag") == MK, "veränderter Jäger kann dem Agenten die Rolle nicht wegnehmen")
            stufe(w, 3); w.tap("#los"); w.wait_for_function("SP.S.ph === 'agent'"); z = w.evaluate("SP.agentZuege(SP.S)[0]")
            for k in ({}, {"ks": "cd" * 16}, {"ks": BOESE}):              # fremder Zug unter dem Namen des Agenten
                gast(id="agent001", sid="", bef=[{"a": "flieh", "z": z["z"], "v": z["v"], "n": 50}], **k)
            gast(id="hunter01", sid="", bef=[{"a": "flieh", "z": z["z"], "v": z["v"], "n": 51}, {"a": "nimm", "i": 3, "mk": "kennzei2", "n": 52}, {"a": "lobby", "n": 53}, {"a": "start", "n": 54}], ks="cd" * 16)
            ok(w.evaluate("SP.S.ph === 'agent' && SP.S.via.length === 0 && SP.P.r === 1") and w.evaluate("SP.P.ag") == MK, "ohne den Schlüssel des Agenten geht kein Zug in seinem Namen")
            gast(id="agent001", sid="", ks=KS, bef=[{"a": "flieh", "z": BOESE, "v": BOESE, "n": 60}, {"a": "flieh", "z": 999, "v": "f", "n": 61}, {"a": "flieh", "z": z["z"], "v": [z["v"]], "n": 62}])
            ok(w.evaluate("SP.S.via.length") == 0, "unmögliche Züge des Agenten werden abgelehnt")
            gast(id="agent001", sid="", ks=KS, bef=[{"a": "flieh", "z": z["z"], "v": z["v"], "n": 63}])
            ok(w.evaluate("SP.S.via.length") == 1 and not w.fehler, "der echte Agent zieht" + "".join(" " + x for x in w.fehler[:2]))
            import hashlib
            ok(all(w.evaluate("t => SP.sha256(t).map(x => x.toString(16).padStart(8, '0')).join('')", t) == hashlib.sha256(t.encode()).hexdigest() for t in ("", "abc", "x" * 55, "y" * 56, "z" * 130)), "Schlüsselstrom: SHA-256 rechnet richtig")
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
    sys.path.insert(0, os.path.join(HIER, "stimmen")); import spurlos_stimme  # noqa: E402,E702
    f_ = spurlos_stimme.pruefen(); ok(not f_, f"Spielleiter: jeder Satz hat seine aktuelle Aufnahme {f_[:3]}")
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
