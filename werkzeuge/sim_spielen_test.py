#!/usr/bin/env python3
"""Test «Spielen in der Sim-Ansicht mit dem Controller» (Teile 639zt, 639zzzzzzzzxr; Besitzer 30.12.2026, Nr. moveeye-7, Teil B).

Ein laufendes MoveEye mit dem nachgebauten Simulator aus sim_ansicht_test.py, im Browser an Handy und iPad:
  1. «Spielen» zeigt alle Spiele, Geschichten und Orte des Simulators, gesperrte sind gesperrt
  2. eine Geschichte antippen: sie startet, das Bild wird gross, die Knöpfe sind weg, nur die Sticks bleiben; ✕ führt zurück, die Karte wieder hinein
  3. ein Controller am Browser: die Sticks auf dem Schirm verschwinden, seine Tasten gehen roh an den Simulator (auch Start), nie an MoveEye
  4. eine Spielrunde mit Controller: nur das Bild und die Zeile oben, ohne Controller die Spielknöpfe
  5. der Pi erfährt, was die Ansicht zeigt (/api/simplay); mit einem Controller am Pi verschwinden die Sticks auch
  6. mehr als 10 Bilder pro Sekunde fragt die Seite nur beim Spielen und nur, wenn der Simulator sie zeichnet
  7. nirgends eine Anfrage, die den Schutz schaltet

  python3 werkzeuge/sim_spielen_test.py [--datei X.py] [--bilder ORDNER]
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sim_ansicht_test as A

ok, bis = A.ok, A.bis
SPIEL = {"laeuft": False, "fragt": True, "fps": 25}
GESTARTET, ROH, FRAGEN, ANDERE = [], [], [], []
BEREICH = {"ok": True, "level": None, "blinki": None, "badges": [], "current": "camping", "scene": "camping", "slot": None, "kids": False, "resume": {},
           "stories": [{"id": "maggie", "title": "Maggie sucht den Ball", "short": "Eine kurze Geschichte", "pct": 40, "where": "Am Bach", "started": True, "last": True, "done": False, "pic": True},
                       {"id": "grossvater", "title": "Die Karte des Grossvaters", "short": "Acht Kapitel", "pct": 0, "started": False, "done": False, "pic": False},
                       {"id": "teil2", "title": "Noch zu", "short": "", "pct": 0, "locked": True}, {"id": "spaeter", "title": "Später", "short": "", "pct": 0, "soon": True}],
           "chapters": [{"id": "camping", "n": 1, "name": "Camping-Platz", "short": "Am See", "state": "open", "current": True, "found": 2, "total": 5},
                        {"id": "bergtal", "n": 2, "name": "Bergtal", "short": "", "state": "locked", "found": 0, "total": 9}]}


class Sim(A.Sim):
    def do_GET(self):
        w, _, q = self.path.partition("?")
        if w == "/view.jpg":
            if "clean=1" in q:                       # nur die Sim-Ansicht; das verdeckte Simulator-Fenster der Live-Seite fragt gar nicht
                FRAGEN.append(q)
            elif "fps=" in q:
                ANDERE.append((time.time(), q))
        if w == "/info" and SPIEL["fps"]:
            return self._aus({"v": 1, "name": "MoveEye Sim 3.160.0", "version": "3.160.0", "host": "LAPTOP", "sensors": [], "view": {"input": True, "fps": SPIEL["fps"]},
                              "cameras": [{"id": 0, "name": "Kopf", "w": 640, "h": 360, "fps": 10, "fov_h": 66.0, "fov_v": 41.0}]})
        if w.startswith("/story_pic/"):
            return self._aus(A.JPG_KAM, "image/jpeg")
        return super().do_GET()

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0); b = self.rfile.read(n); d = json.loads(b or b"{}"); a = d.get("action")
        if self.path.startswith("/control") and a in ("spielbereich", "gamewiz", "pad"):
            if a == "pad":
                ROH.append(d); return self._aus({"ok": True})
            if a == "gamewiz":
                return self._aus({"ok": True, "step": 0, "quick": [{"v": "schleichen", "title": "Schleichen", "text": "Ungesehen zum Ziel", "icon": "🏃"},
                                                                  {"v": "duell", "title": "Wächter-Duell", "text": "Zwei gegen zwei", "icon": "👮"}]})
            if d.get("do") in ("story", "start"):
                GESTARTET.append(d); SPIEL["laeuft"] = d["do"] == "story" and not SPIEL["fragt"]
            return self._aus(dict(BEREICH, playing=SPIEL["laeuft"]))
        import io
        self.rfile = io.BytesIO(b); return super().do_POST()


PAD_JS = """window.__pad=null;Object.defineProperty(navigator,'getGamepads',{value:()=>window.__pad?[window.__pad]:[null]});
window.padAn=on=>{window.__pad=on?{connected:true,index:0,id:'Test Controller (Vendor: 0)',mapping:'standard',axes:[0,0,0,0],buttons:Array.from({length:17},()=>({pressed:false,value:0}))}:null};
window.padTaste=(i,v)=>{window.__pad.buttons[i]={pressed:!!v,value:v}}"""
SICHT = """()=>{const v=s=>{const e=document.querySelector(s);if(!e)return null;const r=e.getBoundingClientRect(),c=getComputedStyle(e);return r.width>1&&c.visibility!='hidden'&&c.display!='none'?[r.left,r.top,r.right,r.bottom]:null};
  return {bild:v('#sv-stage'),low:v('#sv-low'),wide:v('#sv-wide'),btns:v('#sv-btns'),kopf:v('#sv-stick'),mover:v('#sv-mst'),pip:v('#sv-pip'),zu:v('#sv-quit'),geh:v('#sv .stp .stk.l'),gb:v('#sv-gb'),gl:v('#sv-gl')}}"""


def ablauf(br, base, bilder):
    js, posts = [], []

    def seite(w, h):
        c = br.new_context(viewport={"width": w, "height": h}, is_mobile=True, has_touch=True, http_credentials={"username": "admin", "password": A.PW})
        c.add_init_script(PAD_JS); pg = c.new_page(); pg.on("pageerror", lambda e: js.append(str(e)[:300]))
        pg.on("request", lambda r: posts.append((r.url[len(base):], json.loads(r.post_data or "{}") if (r.post_data or "").startswith("{") else {})) if r.method == "POST" else None)
        pg.goto(base + "/", wait_until="domcontentloaded")
        pg.wait_for_selector("#sv:not([hidden])", timeout=60000); pg.wait_for_function("document.querySelector('#sv-img').naturalWidth>0", timeout=30000); pg.wait_for_timeout(1300)
        return pg

    def foto(pg, n):
        if bilder:
            os.makedirs(bilder, exist_ok=True); pg.screenshot(path=os.path.join(bilder, n + ".png"))

    def sicht(pg, was, da, weg, s=8):
        S = bis(lambda: pg.wait_for_timeout(150) or (lambda s: s if all(s[k] for k in da) and not any(s[k] for k in weg) else None)(pg.evaluate(SICHT)), s) or pg.evaluate(SICHT)
        return ok(all(S[k] for k in da) and not any(S[k] for k in weg), f"{was}: da {[k for k in da if S[k]]}, weg {[k for k in weg if not S[k]]}")

    print("1 «Spielen» zeigt alles")
    pg = seite(390, 844); pg.click("#sv-play"); pg.wait_for_selector("#sv-pick [data-story=maggie]", timeout=20000)
    t = pg.inner_text("#sv-pick"); ok("Was willst du spielen?" in t and "Anpassen" in t, "schon beim ersten Besuch alles in der Sprache von MoveEye")
    ok(all(x in t for x in ("Schleichen", "Wächter-Duell", "Maggie sucht den Ball", "Die Karte des Grossvaters", "Camping-Platz", "Bergtal")), "Spiele, Geschichten und Orte in einer Auswahl")
    ok(pg.evaluate("['spaeter','teil2','maggie'].map(i=>document.querySelector('[data-story='+i+']').disabled).join()") == "true,false,false" and pg.locator("[data-place=bergtal]").is_disabled(), "«Kommt bald» und gesperrte Orte lassen sich nicht starten")
    ok(pg.evaluate("(()=>{const e=document.querySelector('#sv-pick .sv-sb');return e.scrollWidth<=e.clientWidth})()"), "nichts ragt seitlich hinaus"); foto(pg, "auswahl")

    print("2 Geschichte ohne Controller")
    pg.click("[data-story=maggie]"); ok(bis(lambda: [d for d in GESTARTET if d["do"] == "story" and d["id"] == "maggie" and d["what"] == "weiter"], 8), "die Geschichte startet, wo sie war")
    pg.wait_for_timeout(9000); sicht(pg, "der Simulator fragt noch nach dem Spielstand", ("bild", "zu"), ("wide", "btns", "kopf", "geh"))
    SPIEL.update(laeuft=True, fragt=False)
    sicht(pg, "Geschichte hoch", ("bild", "zu", "geh"), ("wide", "btns", "kopf", "mover", "pip")); foto(pg, "geschichte_hoch")
    pg.set_viewport_size({"width": 844, "height": 390}); pg.wait_for_timeout(700); S = pg.evaluate(SICHT); ok(S["bild"] == [0, 0, 844, 390], f"quer: das Bild über den ganzen Schirm {S['bild']}"); foto(pg, "geschichte_quer")
    ok(bis(lambda: [d for u, d in posts if u == "/api/simplay" and d.get("m") == "play"], 6), "MoveEye weiss: hier wird gespielt")
    pg.route("**/api/play", lambda r: r.fulfill(status=200, content_type="application/json", body='{"ok":true,"offline":true,"chapters":[]}')); pg.wait_for_timeout(9500)
    ok(pg.is_visible("#sv-quit") and not pg.is_visible("#sv-wide"), "der Simulator antwortet kurz nicht (Szene wird gebaut): die Geschichte bleibt gross"); pg.unroute("**/api/play")
    pg.click("#sv-quit"); sicht(pg, "nach ✕", ("wide", "btns", "pip"), ("zu",))
    ok(SPIEL["laeuft"] and bis(lambda: posts and [d for u, d in posts if u == "/api/simplay"][-1].get("m") == "view", 6), "die Geschichte läuft im Simulator weiter, MoveEye weiss: nur Ansicht")
    pg.set_viewport_size({"width": 390, "height": 844}); n = len(GESTARTET); pg.click("#sv-play"); pg.wait_for_selector("#sv-pick [data-story=maggie]", timeout=20000); pg.click("[data-story=maggie]")
    sicht(pg, "über die Karte wieder hinein", ("zu",), ("wide",)); ok(len(GESTARTET) == n, "ohne die Geschichte neu zu starten")

    print("3 Controller am Browser")
    pg.evaluate("padAn(true)"); sicht(pg, "Geschichte mit Controller", ("bild", "zu"), ("wide", "btns", "geh", "low")); foto(pg, "geschichte_controller")
    posts.clear(); ROH.clear(); pg.evaluate("padTaste(9,1)")
    ok(bis(lambda: pg.wait_for_timeout(100) or [d for d in ROH if d["bt"][9] == 1], 6), "Start geht roh an den Simulator (dort Pause)")
    pg.evaluate("padTaste(9,0)"); ok(bis(lambda: pg.wait_for_timeout(100) or (ROH and ROH[-1]["bt"][9] == 0), 6), "und wird losgelassen")
    ok(not [u for u, d in posts if u.startswith(("/api/stick", "/api/mover", "/api/light", "/api/follow"))], "keine Taste wirkt dabei in MoveEye")
    SPIEL["laeuft"] = False; pg.click("#sv-quit"); sicht(pg, "Ansicht mit Controller", ("wide", "btns"), ("kopf", "mover", "zu")); foto(pg, "ansicht_controller")
    pg.evaluate("padAn(false)"); sicht(pg, "Controller weg", ("wide", "btns", "kopf"), (), 30); pg.context.close()

    print("4 Spielrunde")
    A.RUNDE["an"] = True
    for n, w, h in (("runde_hoch", 390, 844), ("runde_quer", 844, 390), ("runde_ipad", 1180, 820)):
        pg = seite(w, h); sicht(pg, n + " ohne Controller", ("gl", "gb", "zu"), ("wide", "btns"))
        pg.evaluate("padAn(true)"); sicht(pg, n + " mit Controller", ("bild", "zu"), ("wide", "btns", "gl", "gb")); foto(pg, n); pg.context.close()
    A.RUNDE["an"] = False

    print("5 Controller am Pi")
    pg = seite(390, 844); pg.route("**/api/simplay", lambda r: r.fulfill(status=200, content_type="application/json", body='{"ok":true,"pi":true}'))
    sicht(pg, "Controller am Pi", ("wide", "btns"), ("kopf",)); pg.unroute("**/api/simplay"); sicht(pg, "wieder weg", ("kopf",), ())
    r = pg.request.post(base + "/api/simplay", data={"m": "view"}); ok(r.json() == {"ok": True, "pi": False}, f"/api/simplay antwortet {r.json()}")

    print("6 Bilder pro Sekunde")
    f = lambda: {dict(x.split("=") for x in q.split("&") if "=" in x).get("fps") for q in FRAGEN[-4:]}
    ok(f() == {"10"}, f"Ansicht: {f()}")
    pg.click("#sv-play"); pg.click("[data-story=grossvater]")                    # (der Knopf ist da, sobald die Auswahl geladen ist)
    ok(bis(lambda: pg.wait_for_timeout(300) or f() == {"25"}, 10), f"Simulator zeichnet 25, beim Spielen: {f()}")
    t0, n = time.time(), len(FRAGEN); pg.wait_for_timeout(3000); fps = (len(FRAGEN) - n) / (time.time() - t0); print("        gemessen hier: %.1f Bilder/s" % fps); ok(fps > 12, "spürbar mehr als 10")
    pg.click("#sv-quit"); ok(bis(lambda: pg.wait_for_timeout(300) or f() == {"10"}, 10), "danach wieder 10")
    # 31.12.2026: ✕ gleich nach dem Start, bevor die Seite die laufende Geschichte bemerkt hat (sie fragt alle 4 s): das grosse Bild kam zurück
    pg.wait_for_timeout(4500); SPIEL["laeuft"] = False; pg.wait_for_timeout(8500); pg.click("#sv-play"); pg.click("[data-story=grossvater]"); pg.wait_for_timeout(300); pg.click("#sv-quit")
    pg.wait_for_timeout(9000); ok(SPIEL["laeuft"] and pg.is_visible("#sv-wide") and not pg.is_visible("#sv-quit"), "✕ gleich nach dem Start: es bleibt bei der Ansicht, auch wenn die Geschichte dann läuft")

    def alt(r):                                     # ein älterer Simulator sagt nichts über seine Bilder pro Sekunde
        a = r.fetch(); d = a.json(); ((d.get("state") or d).get("sim") or {}).update(view_fps=0); r.fulfill(response=a, json=d)
    pg.route("**/api/state*", alt); pg.wait_for_timeout(2500); pg.click("#sv-play"); pg.wait_for_selector("[data-story=maggie]", timeout=20000); pg.click("[data-story=grossvater]")
    pg.wait_for_timeout(2500); ok(f() == {"10"}, f"älterer Simulator, beim Spielen: {f()}"); pg.unroute("**/api/state*"); pg.context.close()

    ok(not [q for t, q in ANDERE if t > t0], f"kein zweites, verdecktes Bild daneben {[q for t, q in ANDERE if t > t0][:2]}")

    print("7 Schutz")
    ok(not [u for u, d in posts if u.startswith(("/api/arm", "/api/protect"))], "nichts hat den Schutz geschaltet")
    ok(not js, f"keine Fehler im Browser {js[:3]}")


if __name__ == "__main__":
    A.Sim, A.ablauf = Sim, ablauf
    sys.exit(A.main())
