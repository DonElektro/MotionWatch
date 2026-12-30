#!/usr/bin/env python3
"""Test «Verbindung» (MoveEye Teil 639zzzzzzzzzzzzzzx, Besitzer 25.12.2026) – mit erfundenem nmcli / iw / ip, nie mit dem echten Netz.

  A) Logik (gebaute Datei geladen): der Weg ins Netz (WLAN, Handy per WLAN / USB-Kabel, eigenes WLAN, Repeater, «Kein WLAN, Internet
     geht», kein Netz), die drei Karten in 5 Sprachen, der Text jeder Rückfrage (wohin MoveEye wirklich zurückfällt), «Wieder
     einschalten», Rechte, nie ein Passwort im Zustand.
  B) Browser (MoveEye Demo): alte Wege (Einstellungen-Zeile, ?open=wifi, /tools#dual …, Schutz) führen auf die Seite, vor JEDEM
     Wechsel kommt die Rückfrage – «Abbrechen» schickt nichts und stellt den Schalter zurück, «Wechseln» genau eine Anfrage; jede
     Funktion der alten Karten ist da; 3 Stile hell / dunkel ohne seitliches Scrollen. «Powermodus» und «Autostart» (Besitzer
     26.12.2026, «Umziehen»): je genau einmal, sichtbar unter Akku & Strom › Stromsparen und System & Updates › Pi-System, schalten,
     die Suche findet sie, alte Links öffnen sie. --bilder ORDNER: Bilder zum Ansehen.
  C) Pi-Fenster (echtes tkinter unter Xvfb, sonst übersprungen): drei Karten, jede WLAN-Aktion fragt zuerst.

  python3 werkzeuge/verbindung_test.py [--datei X.py] [--teile abc] [--bilder ORDNER]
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
sys.path.insert(0, HIER)
import hotspot_bevorzugen_test as H                                            # the made-up nmcli / iw / ip  # noqa: E402

FEHLER = []
PW = "cn-test-pw-1"
EIGEN = "Testwort-77"
ART = ("connect", "own_on", "own_off", "mode", "prefer", "repeater_on", "repeater_off", "swap_on", "swap_off", "forget")


def ok(b, text):
    print(("  ok   " if b else "  ROT  ") + text, flush=True)
    if not b:
        FEHLER.append(text)


def laden(datei):
    ns = {"__name__": "mw_cn_test", "__file__": datei}
    exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
    ns["save_settings"] = lambda *a, **k: None
    if "save_settings_now" in ns:
        ns["save_settings_now"] = ns["save_settings"]
    ns["log_event"] = lambda *a, **k: None
    return ns


def zustand(ns, wlan="", pct=72, netz=True, eigen=False, geraete=0, usb="", handy="Mein Handy", von_selbst=True, hsp="not in range", modus="auto", pause=False, scan=()):
    ns["CFG"].update(lang="de", hotspot_ssid="MoveEye", hotspot_password=EIGEN, hs_prefer_ssid=handy, hs_prefer=von_selbst, net_mode=modus, wifi_guard=False)
    ns["STATE"].update(wifi={"connected": bool(wlan), "ssid": wlan, "pct": pct if wlan else 0, "dbm": -64}, net={"online": netz}, netauto="",
                       hotspot={"on": eigen, "ssid": "MoveEye" if eigen else "", "clients": geraete, "available": True},
                       tether={"on": bool(usb), "ready": usb == "da", "kind": "iPhone", "iface": "eth1"})
    ns["HSPREF"].update(state=hsp, n=2); ns["NETAUTO"]["paused"] = pause
    ns["WIFI"].update(busy=False, hs_busy=False, hs_msg="", job="", job_ok=None, scan=[{"ssid": s} for s in scan], scan_time=time.time() if scan else 0.0)


def teil_a(datei, tmp):
    print("A) Logik, Rückfragen, Rechte", flush=True)
    os.environ["MOTIONWATCH_HOME"] = os.path.join(tmp, "a")
    ns = laden(datei); V, A = ns["cn_view"], ns["cn_ask"]
    for name, z, weg, satz, pillen in (
            ("WLAN", dict(wlan="Zuhause"), "wifi", "MoveEye ist im WLAN «Zuhause» und hat Internet.", ["aktiv", "nicht in Reichweite", "aus"]),
            ("WLAN ohne Internet", dict(wlan="Zuhause", netz=False), "wifi", "MoveEye ist im WLAN «Zuhause», hat aber kein Internet.", ["aktiv", "nicht in Reichweite", "aus"]),
            ("Handy im WLAN", dict(wlan="Mein Handy", hsp="connected"), "phone", "MoveEye ist im WLAN «Mein Handy» und hat Internet.", ["nicht verbunden", "aktiv", "aus"]),
            ("Handy am USB-Kabel", dict(usb="da"), "phone", "MoveEye hat Internet vom Handy per USB-Kabel.", ["nicht verbunden", "aktiv", "aus"]),
            ("USB-Kabel und WLAN", dict(usb="da", wlan="Zuhause"), "phone", "MoveEye hat Internet vom Handy per USB-Kabel.", ["verbunden", "aktiv", "aus"]),
            ("eigenes WLAN", dict(eigen=True, geraete=1, netz=False), "own", "MoveEye macht sein eigenes WLAN «MoveEye», ohne Internet.", ["nicht verbunden", "nicht in Reichweite", "aktiv"]),
            ("Repeater", dict(eigen=True, wlan="Zuhause"), "wifi", "MoveEye ist im WLAN «Zuhause» und hat Internet.", ["aktiv", "nicht in Reichweite", "an"]),
            ("LAN-Kabel", dict(), "", "Kein WLAN, Internet geht.", ["nicht verbunden", "nicht in Reichweite", "aus"]),
            ("kein Netz", dict(netz=False, handy=""), "", "MoveEye ist in keinem Netz.", ["nicht verbunden", "nicht gewählt", "aus"])):
        zustand(ns, **z); v = V("de")
        ok(v["way"] == weg and v["say"] == satz and [k["pill"] for k in v["cards"]] == pillen, "%s: «%s» %s" % (name, v["say"], [k["pill"] for k in v["cards"]]))
        ok([k["id"] for k in v["cards"] if k["on"]] == ([weg] if weg else []), "   hervorgehoben: %s" % (weg or "keine Karte"))
        ok(EIGEN not in json.dumps(v), "   kein Passwort im Zustand")
    zustand(ns, wlan="Zuhause"); v = V("de")
    ok(v["cards"][0]["txt"] == "«Zuhause» · Signal gut, 72 %" and v["cards"][1]["txt"] == "«Mein Handy» · Internet vom Handy, auch per USB-Kabel"
       and v["cards"][2]["txt"] == "«MoveEye» · das Handy verbindet sich direkt, auch ohne Internet" and v["mode_txt"] == "bekannte Netze, sonst eigenes WLAN"
       and v["ads"] == "ein WLAN-Adapter" and v["guard"] == "aus", "Wortlaut wie in der Skizze")
    ok(not v["cards"][1]["go"] and v["addr"] == "http://%s.local:%s" % (socket.gethostname(), ns["CFG"]["web_port"]), "«Jetzt wechseln» gesperrt, Adresse mit Namen (%s)" % v["addr"])
    zustand(ns, wlan="Zuhause", hsp="found - waiting for the alarm to end"); k = V("de")["cards"][1]
    ok(k["pill"] == "in Reichweite" and k["go"] and "wartet" in k["st"], "Handy in Reichweite, wartet: «%s»" % k["st"])
    zustand(ns, wlan="Zuhause", von_selbst=False, scan=("Mein Handy",)); ok(V("de")["cards"][1]["pill"] == "in Reichweite", "Schalter aus, aber in der Suche gesehen: in Reichweite")
    zustand(ns, eigen=True, netz=False, geraete=2); v = V("de"); ok("2 Geräte" in v["cards"][2]["txt"] and v["addr"].startswith("http://10.42.0.1:"), "eigenes WLAN: Geräte und seine Adresse")
    zustand(ns, wlan="Zuhause"); ok(len({V(L)["say"] for L in ("de", "fr", "it", "rm", "en")}) == 5, "der Satz in 5 Sprachen")

    ok(tuple(ns["CN_KINDS"]) == ART, "alle Arten von Rückfragen bekannt")
    q = A("connect", "Mein Handy", "de")
    ok([q[x] for x in ("title", "bold", "text", "tail", "go")] == ["Zu «Mein Handy» wechseln?", "Du könntest die Verbindung zu MoveEye verlieren.",
       "Danach: Handy ins gleiche Netz bringen und diese Adresse öffnen:", "Klappt der Wechsel nicht, geht MoveEye nach etwa einer Minute zurück zu «Zuhause».", "Wechseln"]
       and q["addr"] == V("de")["addr"] and not q["pw"], "Rückfrage «Wechseln» wörtlich wie in der Skizze")
    zustand(ns, eigen=True); ok("schaltet MoveEye sein eigenes WLAN wieder ein" in A("connect", "Zuhause", "de")["tail"], "aus dem eigenen WLAN: der Rückweg ist das eigene WLAN")
    zustand(ns); ok("kein Netz zum Zurückgehen" in A("connect", "Zuhause", "de")["tail"], "ohne Netz: kein Rückweg versprochen")
    zustand(ns, wlan="Zuhause"); q = A("own_on", "", "de")
    ok("«MoveEye»" in q["text"] and q["pw"] == EIGEN and q["addr"].startswith("http://10.42.0.1:") and "nicht sicher von selbst zurück" in q["tail"] and EIGEN in q["plain"],
       "eigenes WLAN ein: Name, Passwort, Adresse und kein versprochener Rückweg")
    q = A("own_off", "", "de"); ok("nicht sicher von selbst wieder ein" in q["tail"] and not q["pw"], "eigenes WLAN aus: ehrlich, ohne Passwort")
    ok("nie von selbst ein" in A("mode", "client", "de")["tail"] and A("mode", "auto", "de")["pw"] and "Zuhause" in A("forget", "Zuhause", "de")["title"]
       and "gerade damit verbunden" in A("forget", "Zuhause", "de")["tail"] and not A("forget", "Alt", "de")["bold"], "Netzwerk-Art und Vergessen")
    for art in ART:
        t = {L: A(art, "client" if art == "mode" else "Netz-7", L)["plain"] for L in ("de", "fr", "it", "rm", "en")}
        ok(len(set(t.values())) == 5 and not any("{" in x for x in t.values()), "Rückfrage %s: 5 Sprachen" % art)
    ok(A("mode", "quatsch") is None and A("connect", "") is None and A("hallo") is None, "Unbekanntes: keine Rückfrage")

    zustand(ns, wlan="Zuhause", pause=True); ok(V("de")["paused"], "Automatik pausiert: gemeldet")
    ns["HSPREF"]["hand"] = time.monotonic(); ns["cn_resume"]()
    ok(not V("de")["paused"] and ns["CFG"]["net_mode"] == "auto" and ns["HSPREF"]["hand"] < 0, "«Wieder einschalten»: Automatik läuft, Netzwerk-Art bleibt")
    zustand(ns, wlan="Zuhause", pause=True, modus="client"); ok(not V("de")["paused"], "andere Netzwerk-Art: keine Pause-Meldung")
    for p in ("/settings/verbindung", "/api/verbindung"):
        ok(all(ns["role_allows"](r, p, "GET", {}, ["arm", "live"]) == ns["role_allows"](r, "/api/wifi", "GET", {}, ["arm", "live"]) for r in ("admin", "family", "kid", "custom"))
           and not ns["role_allows"]("kid", p, "GET", {}, []), "Rechte %s wie /api/wifi" % p)
    ok("/api/verbindung" in ns["LOCK_DENY_PATHS"] and "/api/verbindung" in ns["APPKEY_DENY_PATHS"] and "/api/verbindung" in ns["DEMO_BLOCK"], "Bedienmodus, App-Schlüssel, Demo: gesperrt")


# ---- B ---------------------------------------------------------------------------------------------------------------------------------------
WRAP = r'''
import json, os, sys
D = sys.argv[1]
src = open(D, encoding="utf-8").read()
i = src.rfind('\nif __name__ == "__main__":')
patch = """
# the demo blocks these paths (210); here nmcli / iw / ip are invented (PATH), so the test lets them through
DEMO_BLOCK = tuple(x for x in DEMO_BLOCK if x not in ("/api/wifi", "/api/hotspot", "/api/verbindung", "/api/autostart"))
# Autostart / power mode: never the real systemd or the processor clock of the test computer
autostart_refresh = lambda: STATE["autostart"]
def autostart_set(on):
    if os.path.exists(os.path.join(os.environ["MOTIONWATCH_HOME"], "as_fehler")): return False, "autostart needs systemd (Raspberry Pi OS)"
    STATE["autostart"] = dict(AUTOSTART, on=bool(on), msg=""); return True, ""
_governor = lambda want=None: ""
STATE["autostart"] = dict(AUTOSTART, on=False, msg="")
hspref_online = lambda secs=40: True
HSPREF["state"] = "not in range"
_wifi_ifaces = lambda: ["wlan0"]
_proc_wireless = lambda: {"wlan0": (60, -64)}
NetMonitor.online_loop = lambda self: STATE.update(net={"online": True, "ms": 12, "t": time.time()})
def speed_test(): TOOLS["speed"]["hist"].append({"t": time.time(), "down_mbit": 42, "up_mbit": 11, "ping_ms": 18, "dns_ms": 9, "loss": 0})
def wifi_survey(): TOOLS["wifi"].update(t=time.time(), nets=[{"ssid": "Zuhause", "ch": 6, "mhz": 2437, "signal": 72, "sec": "WPA2", "own": True}], channels={6: 1}, best=11)
"""
src = src[:i] + patch + src[i:]
sys.argv = [D] + sys.argv[2:]
exec(compile(src, D, "exec"), {"__name__": "__main__", "__file__": D})
'''
# scan with all columns: the shared made-up nmcli only knows the short list of the phone hotspot
SUCHE = '''    elif a[:3] == ["-t", "-f", "IN-USE,SSID,SIGNAL,SECURITY,CHAN"]:
        cur = [byid[u]["ssid"] for u in st["active"]]
        out = "".join(("*" if s in cur else "") + ":" + esc(s) + ":" + str(v) + ":WPA2:6\\n" for s, v in st["visible"].items())
'''


def starten(datei, tb, **netz):
    alt = H.FAKE
    H.FAKE = alt.replace('    elif a[:2] == ["connection", "up"]:\n', SUCHE + '    elif a[:2] == ["connection", "up"]:\n', 1)
    n = H.netz(saved=[{"name": "Zuhause", "uuid": "u-home", "ssid": "Zuhause", "prio": 20}, {"name": "Mein Handy", "uuid": "u-phone", "ssid": "Mein Handy"},
                      {"name": "Ferienhaus", "uuid": "u-fer", "ssid": "Ferienhaus"}, {"name": "MotionWatch-Hotspot", "uuid": "u-ap", "ssid": "MoveEye", "mode": "ap"}],
               active=["u-home"], visible={"Zuhause": 72, "Nachbar": 40}, **netz)
    b = H.fake_bin(tb, n); H.FAKE = alt
    cfg = os.path.join(tb, "mw"); os.makedirs(cfg)
    st = {"source": "demo", "sim_on": False, "sim_url": "http://127.0.0.1:9", "sim_auto": False, "sim_autostart": False, "sim_autostart_v2": False, "sim_autoupd": False,
          "update_url": "", "lang": "de", "desktop_notice": False, "setup_done": True, "https_extra": False, "news_popup": False, "tours_auto": False, "ui_simple": False,
          "detection_on": False, "track_person": False, "track_motion": False, "patrol": False, "net_mode": "auto", "hs_prefer": True, "hs_prefer_ssid": "Mein Handy",
          "hotspot_ssid": "MoveEye", "hotspot_password": EIGEN, "web_port": 5000}
    json.dump({"cfg": st}, open(os.path.join(cfg, "motionwatch_settings.json"), "w"))
    wrap = os.path.join(tb, "wrap.py"); open(wrap, "w").write(WRAP)
    with socket.socket() as sk:
        sk.bind(("127.0.0.1", 0)); port = sk.getsockname()[1]
    env = dict(os.environ, MW_FAKE_NET=os.path.join(tb, "net.json"), PATH=b + os.pathsep + os.environ.get("PATH", ""), MOTIONWATCH_HOME=cfg)
    p = subprocess.Popen([sys.executable, wrap, datei, "--headless", "--demo", "--port", str(port), "--bind", "127.0.0.1", "--config", cfg, "--web-password", PW],
                         stdout=open(os.path.join(tb, "log.txt"), "w"), stderr=subprocess.STDOUT, cwd=tb, env=env)
    op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    for _ in range(240):
        if p.poll() is not None:
            sys.exit("MoveEye beendet:\n" + open(os.path.join(tb, "log.txt"), errors="replace").read()[-3000:])
        try:
            op.open("http://127.0.0.1:%d/manifest.webmanifest" % port, timeout=2); return p, "http://127.0.0.1:%d" % port
        except Exception:
            time.sleep(1)
    p.kill(); sys.exit("MoveEye antwortet nicht")


def schalter(seite, base, cfg, bilder):
    """«Powermodus» in Akku & Strom › Stromsparen, «Autostart» in System & Updates › Pi-System (in «Einfach» notfalls Akku)"""
    for w, h in ((390, 844), (820, 1180)):
        ctx, pg = seite("classic", "dark", w, h)
        fehlt = False
        auf = lambda ziel: (pg.goto("about:blank"), pg.goto(base + "/settings" + ziel), pg.wait_for_selector("#ms-list .mi", state="attached"), pg.wait_for_function("() => window.__lastState && window.msOpen"))
        for kid, gruppe, thema, wort, pfad in (("pr-turbo", "Akku & Strom", "sec:Power saving", "Powermodus", "turbo"), ("pr-as", "System & Updates", "system", "Autostart", "autostart")):
            auf(""); mi = '#ms-list .mi[data-ms="%s"]' % thema
            pg.evaluate("m => { const x = document.querySelector(m), d = x.closest('details'); if (d) d.open = true;"
                        " const h = x.classList.contains('ms-fach') && x.parentNode.querySelector('.ms-aus[aria-expanded=false]'); if (h) h.click(); }", mi)   # 639zzzg: off = in the drawer «Ausgeschaltet»
            ok(gruppe in pg.evaluate("m => document.querySelector(m).closest('.mg').textContent", mi), "%d px %s: Thema in «%s»" % (w, wort, gruppe))
            pg.click(mi); pg.wait_for_timeout(700)
            da = pg.evaluate("k => { const e = document.querySelectorAll('#' + k), l = e[0] && e[0].closest('label'), r = l && l.getBoundingClientRect(); return [e.length, !!(l && l.closest('#ms-page') && l.checkVisibility({visibilityProperty: true}) && r.width > 100 && r.left >= 0 && r.right <= innerWidth)]; }", kid)
            ok(da == [1, True], "%d px %s: genau einmal da und sichtbar %s" % (w, wort, da))
            if da != [1, True]:
                fehlt = True; continue
            if bilder:
                pg.screenshot(path=os.path.join(bilder, "schalter_%s_%d.png" % (kid, w)))
            for an in (True, False):
                with pg.expect_response(lambda r: r.url.endswith("/api/" + pfad) and r.request.method == "POST") as a:
                    pg.click("#" + kid)
                j = a.value.json(); pg.wait_for_timeout(3500)          # longer than the pause of the painter: the state of the device counts
                ok(j.get("ok") and j[pfad]["on"] == an and pg.is_checked("#" + kid) == an, "%d px %s: %s, bleibt so" % (w, wort, "ein" if an else "aus"))
        if w < 700 and not fehlt:
            f = os.path.join(cfg, "as_fehler"); open(f, "w").close(); pg.click("#pr-as"); pg.wait_for_function("() => document.querySelector('#pr-as-err').textContent.length > 5")
            ok(pg.is_visible("#pr-as-err") and not pg.is_checked("#pr-as"), "Autostart klappt nicht: Grund steht beim Schalter, Schalter zurück"); os.remove(f)
            for wort, thema in (("Powermodus", "sec:Power saving"), ("Autostart", "system")):
                auf(""); pg.click("#ms-find"); pg.fill("#ms-qi", wort); pg.wait_for_timeout(400)
                tr_ = pg.evaluate("() => [...document.querySelectorAll('#ms-list .mi')].filter(m => !m.hidden).map(m => m.dataset.ms)"); ok(thema in tr_, "Suche «%s» findet das Thema %s" % (wort, tr_))
            for ziel, kid in (("#s=pr-turbo", "pr-turbo"), ("#s=pr-as", "pr-as"), ("?open=system", "pr-as"), ("?open=sec%3APower%20saving", "pr-turbo")):
                auf(ziel)
                try:
                    pg.wait_for_function("k => { const e = document.getElementById(k); return e && e.closest('#ms-page') && e.closest('label').checkVisibility({visibilityProperty: true}); }", arg=kid, timeout=20000); g = True
                except Exception:
                    g = False
                ok(g, "Link /settings%s zeigt den Schalter" % ziel)
        ok(not pg.fehler, "%d px Schalter: keine JS-Fehler %s" % (w, pg.fehler[:3])); ctx.close()


def teil_ohne(datei, tmp):
    """ohne Zusatz-ZIP (Zustand, Rückfragen und Karten stehen darin): das Pi-Fenster fragt trotzdem vor jedem Wechsel, nichts stürzt ab"""
    print("A2) ohne Zusatz-ZIP", flush=True)
    import types
    os.environ["MOTIONWATCH_HOME"] = os.path.join(tmp, "ohne"); d = os.path.join(tmp, "nur_py"); os.makedirs(d)
    ns = laden(shutil.copy(datei, d)); ns["CFG"]["lang"] = "de"
    ok("cn_view" not in ns and "cn_ask" not in ns, "die ausgelagerten Funktionen fehlen wirklich")
    fragen, getan, ja = [], [], [False]
    mb = types.ModuleType("tkinter.messagebox"); mb.askyesno = lambda t, x, parent=None: (fragen.append(x), ja[0])[1]
    tk = types.ModuleType("tkinter"); tk.messagebox = mb
    ns.update(hotspot_password=lambda *a: "", netauto_pause=lambda *a: None, hotspot_switch_later=lambda *a: getan.append(a))
    alt = {k: sys.modules.get(k) for k in ("tkinter", "tkinter.messagebox")}
    sys.modules.update({"tkinter": tk, "tkinter.messagebox": mb})
    try:
        app = types.SimpleNamespace(root=None)
        ns["cn_tk_own"](app, True); ok(len(fragen) == 1 and not getan, "«Nein»: nichts geschaltet")
        ja[0] = True; ns["cn_tk_own"](app, False); ok([a[0] for a in getan] == [False], "«Ja»: geschaltet")
        ok(ns["cn_tk_ask"](app, "connect", "Netz-7") and "Netz-7" in fragen[-1] and "Du könntest die Verbindung zu MoveEye verlieren." in fragen[-1], "die Frage ist verständlich, auf Deutsch: %r" % fragen[-1])
        ns["cn_tk_top"](app, None); ok(True, "Karten im Pi-Fenster: ausgelassen, kein Absturz")
    finally:
        for k, v in alt.items():
            sys.modules.pop(k, None) if v is None else sys.modules.__setitem__(k, v)


def teil_b(datei, tmp, bilder):
    print("B) Seite im Browser (Demo, erfundenes nmcli)", flush=True)
    from playwright.sync_api import sync_playwright
    if bilder:
        os.makedirs(bilder, exist_ok=True)
    tb = os.path.join(tmp, "b"); os.makedirs(tb); p, base = starten(datei, tb)
    netz_p = os.path.join(tb, "net.json"); auth = {"username": "admin", "password": PW}
    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])

            def seite(stil="kacheln", th="light", w=390, h=844, lang="de"):
                ctx = br.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, is_mobile=w < 700, has_touch=True, color_scheme=th, http_credentials=auth, locale="de-CH")
                ctx.add_init_script("try{localStorage.setItem('mw-lang','%s');localStorage.setItem('mw-stil','%s');localStorage.setItem('mw-theme','%s');localStorage.setItem('mw-sheet','full');"
                                    "localStorage.setItem('mw-tours-seen','[\"live\",\"protect\",\"history\",\"settings\",\"sim\",\"more\",\"cams\",\"tools\",\"play\"]')}catch(e){}"
                                    "document.addEventListener('DOMContentLoaded',()=>{const s=document.createElement('style');s.textContent='#g2-ov,#g2-spot,#g2-bub,#gd-card,.g2-tt{display:none!important}';"
                                    "document.head.appendChild(s)})" % (lang, stil, th))
                pg = ctx.new_page(); pg.set_default_timeout(20000); pg.fehler, pg.posts, pg.fragen = [], [], []
                pg.on("pageerror", lambda e: pg.fehler.append(str(e)[:200]))

                def req(r):
                    if r.method == "POST" and re.search(r"/api/(wifi|hotspot|text|set|tools|verbindung)$", r.url):
                        d = json.loads(r.post_data or "{}")
                        (pg.fragen if d.get("action") in ("ask", "own") and r.url.endswith("verbindung") else pg.posts).append((r.url.rsplit("/", 1)[1], d))
                pg.on("request", req)
                return ctx, pg

            def auf(pg, pfad="/settings/verbindung"):
                pg.goto(base + pfad, wait_until="domcontentloaded")
                pg.wait_for_function("() => document.querySelector('#cn-say span').textContent.length > 5 && V")

            ctx, pg = seite(); auf(pg)
            pg.wait_for_function("() => document.querySelector('#cn-wifi').classList.contains('on')")
            ok(pg.inner_text("#cn-say").strip() == "MoveEye ist im WLAN «Zuhause» und hat Internet.", "oben: " + pg.inner_text("#cn-say").strip())
            ok(pg.evaluate("() => [...document.querySelectorAll('.cn-k')].map(e => e.id + (e.classList.contains('on') ? '*' : ''))") == ["cn-wifi*", "cn-phone", "cn-own"], "drei Karten, WLAN hervorgehoben")
            rahmen = pg.evaluate("() => ['cn-wifi', 'cn-phone'].map(i => getComputedStyle(document.getElementById(i)).borderTopColor)")
            ok(rahmen[0] == "rgb(31, 111, 235)" and rahmen[1] != rahmen[0], "aktiver Weg blau umrandet %s" % rahmen)
            ok(pg.locator("#cn-wifi #cn-url").count() == 1 and ".local:" in pg.inner_text("#cn-url") and pg.get_attribute("#cn-qr", "href") == "/qr", "Adresse und QR in der aktiven Karte")
            ok(pg.evaluate("() => [...document.querySelectorAll('details.u-fold')].map(d => d.id + d.open)") == ["wachefalse", "testsfalse", "adapterfalse"], "Wächter, Tests, Adapter eingeklappt")
            ok(pg.is_disabled("#cn-hgo") and pg.is_checked("#hsp-on"), "Handy nicht in Reichweite: «Jetzt wechseln» gesperrt, Schalter an")

            def wechsel(name, tippen, soll, zurueck=None):
                """tap -> the question, nothing sent; Cancel -> still nothing (switch back where it was); once more, yes -> exactly this request"""
                pg.posts.clear(); pg.fragen.clear(); tippen(); pg.wait_for_selector(".cn-dlg")
                text = pg.inner_text(".cn-dlg"); vorher = list(pg.posts); pg.click("#cn-no"); pg.wait_for_selector(".cn-dlg", state="detached"); pg.wait_for_timeout(250)
                ok(len(pg.fragen) == 1 and not vorher and not pg.posts and (zurueck is None or zurueck()), "%s: Rückfrage, «Abbrechen» ändert nichts" % name)
                tippen(); pg.wait_for_selector(".cn-dlg"); pg.click("#cn-yes"); pg.wait_for_selector(".cn-dlg", state="detached"); pg.wait_for_timeout(700)
                got = [(u, {k: d.get(k) for k in soll[1]}) for u, d in pg.posts]
                ok(got == [soll], "%s: danach genau eine Anfrage %s" % (name, got if got != [soll] else ""))
                return text
            # own Wi-Fi on, then off
            t = wechsel("eigenes WLAN ein", lambda: pg.click("#cn-ogo"), ("hotspot", {"on": True}))
            ok("Eigenes WLAN einschalten?" in t and EIGEN in t and "10.42.0.1" in t, "   so kommt man wieder hinein")
            pg.wait_for_function("() => V && V.way === 'own' && !V.busy", timeout=30000)
            ok(pg.locator("#cn-own #cn-url").count() == 1 and "10.42.0.1" in pg.inner_text("#cn-url"), "eigenes WLAN aktiv: Karte und Adresse gewechselt")
            ok(pg.is_visible("#cn-pau"), "Automatik pausiert nach dem Handgriff: angezeigt")
            if bilder:
                pg.wait_for_timeout(300); pg.screenshot(path=os.path.join(bilder, "eigenes_wlan_aktiv.png"), full_page=True)
            pg.click("#cn-res"); pg.wait_for_selector("#cn-pau", state="hidden"); ok(True, "«Wieder einschalten»: Hinweis weg")
            wechsel("eigenes WLAN aus", lambda: pg.click("#cn-ogo"), ("hotspot", {"on": False}))
            H.netz_aendern(netz_p, active=["u-home"]); pg.wait_for_function("() => V && V.way === 'wifi' && !V.busy", timeout=40000)
            # by itself: on asks, off does not
            pg.posts.clear(); pg.fragen.clear(); pg.locator("#hsp-on").click(); pg.wait_for_timeout(700)
            ok(not pg.fragen and [d.get("on") for _u, d in pg.posts] == [False], "«Von selbst wechseln» aus: ohne Rückfrage")
            wechsel("«Von selbst wechseln» ein", lambda: pg.locator("#hsp-on").click(), ("wifi", {"action": "prefer", "on": True}), lambda: not pg.is_checked("#hsp-on"))
            # other network: search, connect, save, forget
            pg.click("#cn-nb"); pg.wait_for_selector("#wf-saved .wf-saved"); pg.posts.clear(); pg.click("#wf-scan"); pg.wait_for_selector(".wf-item .wf-head")
            ok("Nachbar" in pg.inner_text("#wf-list") and [d["action"] for _u, d in pg.posts] == ["scan"], "Netze suchen")
            ok("192.168.77.23" in pg.inner_text("#wf-status") and pg.locator("#wf-saved .wf-saved").count() == 3 and "Mein Handy-Hotspot" in pg.inner_text("#wf-saved"), "IP, gespeicherte Netze, Handy markiert")

            def verbinden():
                pg.evaluate("() => { wfOpenSsid = 'Nachbar'; document.activeElement.blur(); wfRender(); }"); pg.fill(".wf-form input[type=password]", "nachbar-pw"); pg.click(".wf-form .btns button:first-child")
            t = wechsel("Netz verbinden", verbinden, ("wifi", {"action": "connect", "ssid": "Nachbar", "password": "nachbar-pw"}))
            ok("Zu «Nachbar» wechseln?" in t and "zurück zu «Zuhause»" in t and "nachbar-pw" not in t, "   Rückfrage nennt das alte Netz, nie das Passwort")
            pg.wait_for_function("() => V && !V.busy", timeout=60000)
            wechsel("Netz vergessen", lambda: pg.locator("#wf-saved .wf-saved", has_text="Ferienhaus").locator("button").click(), ("wifi", {"action": "forget", "id": "u-fer"}))
            pg.evaluate("() => { wfOpenSsid = '\\u0000other'; document.activeElement.blur(); wfRender(); }")
            ok(pg.locator("#wf-list input[placeholder='Netzwerkname (SSID)'], #wf-list input[type=text]").count() == 1 and pg.locator(".wf-form button", has_text="Nur speichern").count() == 1, "verstecktes Netz, nur speichern")

            def zu():
                pg.go_back() if False else pg.locator(".fx-x:visible, .u-back:visible").last.click(); pg.wait_for_timeout(400)
            zu(); ok(pg.is_visible("#cn-say"), "× zurück auf die Seite")
            # which phone
            pg.click("#cn-hb"); pg.wait_for_selector("#cn-hl [role=radio]"); pg.wait_for_function("() => document.querySelector('#cn-teth').textContent"); ok("USB" in pg.inner_text("#cn-teth"), "Internet per USB-Kabel: Anleitung / Zustand da")
            wechsel("anderer Handy-Hotspot", lambda: pg.click('#cn-hl [data-v="Zuhause"]'), ("wifi", {"action": "prefer", "ssid": "Zuhause"}), lambda: pg.get_attribute('#cn-hl [data-v="Mein Handy"]', "aria-checked") == "true")
            pg.wait_for_selector('#cn-hl [data-v="Zuhause"][aria-checked=true]'); pg.click('#cn-hl [data-v="Mein Handy"]'); pg.wait_for_selector(".cn-dlg"); pg.click("#cn-yes"); pg.wait_for_timeout(500); zu()
            # name and password
            pg.click("#cn-ob"); pg.wait_for_selector("#cn-on"); ok(pg.input_value("#cn-on") == "MoveEye" and pg.get_attribute("#cn-op", "type") == "password", "Name da, Passwort verdeckt")
            pg.posts.clear(); pg.fill("#cn-on", "MoveEye Zelt"); pg.click("#cn-osv"); pg.wait_for_timeout(500)
            ok([d["key"] for _u, d in pg.posts] == ["hotspot_ssid", "hotspot_password"], "Name und Passwort gespeichert"); zu()
            # automatic
            pg.click("#cn-mb"); pg.wait_for_selector("#cn-ml [role=radio]")
            wechsel("Netzwerk-Art", lambda: pg.click('#cn-ml [data-v="client"]'), ("text", {"key": "net_mode", "value": "client"}), lambda: pg.get_attribute('#cn-ml [data-v="auto"]', "aria-checked") == "true")
            pg.wait_for_function("() => V.mode === 'client'"); pg.click('#cn-ml [data-v="auto"]'); pg.wait_for_selector(".cn-dlg"); pg.click("#cn-yes"); pg.wait_for_function("() => V.mode === 'auto'")
            pg.wait_for_selector("#cn-wr", state="visible"); ok(pg.locator("#cn-rr").is_visible() and pg.locator("#cn-auto a[href*=notify_network]").count() == 1, "Wartezeit, Suche, Meldung"); zu()
            # guard, tests, adapters
            for d, ids in (("wache", ["#du-wifi_guard", "#du-wifi_guard_thr", "#du-wifi_presence", "#du-wifi_count", "#gu-st"]), ("tests", ["#b-speed", "#b-wifi", "a[href$='#net']", "a[href$='#nettest']"]),
                           ("adapter", ["#du-wifi_repeater", "#du-wifi_swap", "#du-net_inet_notify", "#du-st"])):
                pg.click("#%s > summary" % d); pg.wait_for_function("() => S"); pg.wait_for_timeout(200)
                ok(all(pg.is_visible(i) for i in ids), "%s: alles da" % d)
            wechsel("Repeater ein", lambda: pg.locator("#du-wifi_repeater").click(), ("tools", {"action": "dual", "key": "wifi_repeater", "value": True}), lambda: not pg.is_checked("#du-wifi_repeater"))
            wechsel("Repeater aus", lambda: pg.locator("#du-wifi_repeater").click(), ("tools", {"action": "dual", "key": "wifi_repeater", "value": False}), lambda: pg.is_checked("#du-wifi_repeater"))
            wechsel("Internet über den USB-Stick", lambda: pg.locator("#du-wifi_swap").click(), ("tools", {"action": "dual", "key": "wifi_swap", "value": True}), lambda: not pg.is_checked("#du-wifi_swap"))
            pg.click("#b-speed"); pg.wait_for_function("() => document.querySelector('#speed-now').textContent.includes('42')", timeout=15000)
            pg.click("#b-wifi"); pg.wait_for_function("() => document.querySelector('#wifi-tab').textContent.includes('Zuhause')", timeout=15000); ok(True, "Internet-Test und WLAN-Umgebung laufen")
            ok(not pg.fehler, "keine JS-Fehler %s" % pg.fehler[:3]); ctx.close()

            # old ways lead here
            ctx, pg = seite("classic", "dark")

            def rahmen_da():
                pg.wait_for_function("() => { if (location.pathname === '/settings/verbindung') return document.querySelector('#cn-say span').textContent.length > 5; const f = document.querySelector('.fx-win iframe'); return f && f.contentDocument && f.contentDocument.querySelector('#cn-say span') && f.contentDocument.querySelector('#cn-say span').textContent.length > 5; }", timeout=40000)
                pg.wait_for_timeout(300)
                if "/settings/verbindung" == pg.evaluate("() => location.pathname"):                      # the rows were not there yet: the page itself, with «‹ Einstellungen»
                    return pg.inner_text("h2.u-h").replace("📶", "").strip(), pg.locator(".cn-back:visible").count()
                return pg.evaluate("() => [...document.querySelectorAll('.fx-win .fx-bar b')].map(b => b.textContent).pop()"), pg.locator(".fx-win .fx-x:visible").count()
            pg.goto(base + "/settings"); pg.wait_for_selector('#ms-list details .mi[data-ms="wifi"]', state="attached")      # (the group is folded: open it)
            pg.evaluate("() => { document.querySelector('#ms-list .mi[data-ms=wifi]').closest('details').open = true; }"); pg.wait_for_selector('#ms-list .mi[data-ms="wifi"]', state="visible")
            ok(pg.inner_text('#ms-list .mi[data-ms="wifi"] b') == "WLAN / Hotspot", "Menüpunkt «WLAN / Hotspot» bleibt"); pg.click('#ms-list .mi[data-ms="wifi"]')
            r = rahmen_da(); ok(r == ("Verbindung", 1), "Einstellungen › WLAN / Hotspot öffnet «Verbindung» mit × %s" % (r,))
            for alt in ("/settings?open=wifi", "/settings#s=wifi"):
                pg.goto("about:blank"); pg.goto(base + alt); r = rahmen_da(); ok(r == ("Verbindung", 1), "%s öffnet «Verbindung» %s" % (alt, r))
            for k, z in (("dual", "adapter"), ("guard", "wache"), ("speed", "tests"), ("wifi", "tests")):
                pg.goto("about:blank"); pg.goto(base + "/tools#" + k); pg.wait_for_url("**/settings/verbindung?auf=*"); pg.wait_for_selector("#%s[open]" % z)
                ok(True, "/tools#%s öffnet «Verbindung» bei «%s»" % (k, z))
            pg.goto(base + "/tools"); pg.wait_for_selector('.tli[data-k="guard"]', state="attached")
            ok(pg.evaluate("() => ['dual','guard','speed','wifi'].every(k => document.querySelector('.tli[data-k=' + k + '][href^=\"/settings/verbindung\"]'))"), "Werkzeuge: alle vier Punkte noch da, als Links")
            pg.evaluate("() => { document.querySelector('.tli[data-k=speed]').closest('details').open = true; }"); pg.click('.tli[data-k="speed"]'); rahmen_da()
            f = pg.frame_locator(".fx-win iframe"); f.locator("#tests[open]").wait_for(); f.locator("a[href$='#nettest']").click()      # from the page back to a tool: its own window, not only the list
            pg.wait_for_function("() => location.pathname === '/tools' && document.querySelector('#c-nettest.fx-win, .fx-win #c-nettest')", timeout=40000); ok(True, "Werkzeuge › Internet-Test › Netz-Check öffnet in der Hülle")
            pg.locator(".fx-x:visible").last.click(); pg.wait_for_function("() => !document.querySelector('.fx-win')"); ok(True, "   × geht zurück zu den Werkzeugen")
            pg.goto(base + "/protect?setting=net_mode"); pg.wait_for_function("() => { const s = document.querySelector('#ms-page select[data-key=net_mode]'); return s && s.getClientRects().length; }", timeout=40000)
            fragen = []; pg.on("dialog", lambda d: (fragen.append(d.message), d.dismiss())); pg.posts.clear()
            pg.select_option("#ms-page select[data-key=net_mode]", "client"); pg.wait_for_timeout(900)
            ok(len(fragen) == 1 and "Nur bekannte Netze" in fragen[0] and not pg.posts and pg.input_value("#ms-page select[data-key=net_mode]") == "auto", "Schutz › Netzwerk: Rückfrage, «Abbrechen» stellt zurück")
            ok(pg.locator('#ms-page a[href="/settings/verbindung"]').count() == 1, "Schutz › Einschalten und eigenes WLAN: Weg zu «Verbindung»")
            ok(not pg.fehler, "keine JS-Fehler %s" % pg.fehler[:3]); ctx.close()

            schalter(seite, base, os.path.join(tb, "mw"), bilder)
            # look: 3 styles, light / dark, phone and iPad; 5 languages without sideways scrolling
            for stil in ("classic", "apple", "kacheln"):
                for th in ("light", "dark"):
                    for w, h in ((390, 844), (820, 1180)):
                        ctx, pg = seite(stil, th, w, h); auf(pg); pg.wait_for_timeout(500)
                        eng = pg.evaluate("() => [document.documentElement.scrollWidth - innerWidth, ...[...document.querySelectorAll('.cn-k button, .cn-k a.cn-qr, .u-row, #cn-res')].filter(e => e.getClientRects().length && e.getBoundingClientRect().height < 43.5).map(e => e.id || e.textContent.slice(0, 20))]")
                        ok(eng == [0], "%s %s %d px: kein seitliches Scrollen, Tippflächen ab 44 %s" % (stil, th, w, eng if eng != [0] else ""))
                        if bilder:
                            pg.screenshot(path=os.path.join(bilder, "%s_%s_%d.png" % (stil, th, w)), full_page=True)
                            if stil == "kacheln" or w == 390:
                                pg.evaluate("() => { cnAsk('connect', 'Mein Handy'); }"); pg.wait_for_selector(".cn-dlg"); pg.wait_for_timeout(200)
                                pg.screenshot(path=os.path.join(bilder, "frage_%s_%s_%d.png" % (stil, th, w)))
                        ctx.close()
            for L in ("fr", "it", "rm", "en"):
                ctx, pg = seite("kacheln", "light", 360, 780, L)
                pg.request.post(base + "/api/ui", data={"set": {"mw-lang": L}}); auf(pg); pg.wait_for_timeout(400)
                de = pg.evaluate("() => /Wächter|Anderes Netz|Einschalten|Weg ins|Signal gut/.test(document.querySelector('main').textContent)")
                ok(not de and pg.evaluate("() => document.documentElement.scrollWidth <= innerWidth"), "%s: übersetzt, kein seitliches Scrollen (%s)" % (L, pg.inner_text("#cn-say").strip()))
                if bilder:
                    pg.screenshot(path=os.path.join(bilder, "sprache_%s.png" % L), full_page=True)
                ctx.close()
            br.close()
    finally:
        p.terminate()
        try:
            p.wait(10)
        except Exception:
            p.kill()


# ---- C ---------------------------------------------------------------------------------------------------------------------------------------
def innen(datei, bilder):
    from unittest.mock import MagicMock
    import tkinter as tk
    from tkinter import ttk, messagebox
    ns = laden(datei); App, C = ns["App"], ns["C"]; zustand(ns, wlan="Zuhause", pause=True)
    ns["CFG"].update(ui_simple=False, news_popup=False, hs_prefer=False); ns["WIFI"].update(backend="nm", iface="wlan0", scan=[{"ssid": "Nachbar", "signal": 40, "bars": 2, "secure": True, "active": False}])
    netz = [{"ssid": "Zuhause", "id": "a"}, {"ssid": "Mein Handy", "id": "b"}, {"ssid": "Nachbar", "id": "c"}]; ns["_hsp_saved"] = lambda fresh=False: netz; ns["_nm_saved"] = lambda: netz
    rief, fragen, antwort = [], [], [False]
    for n_ in ("wifi_connect", "wifi_forget", "wifi_save"):
        ns[n_] = lambda *a, n_=n_: (rief.append((n_,) + a[:1]), (True, ""))[1]
    ns["hotspot_switch_later"] = lambda on, *a: rief.append(("hotspot", on)); ns["hspref_set"] = lambda on=None, ssid=None: (rief.append(("prefer", on, ssid)), (True, ""))[1]
    ns["set_text"] = lambda k, v: (rief.append((k, v)), (True, ""))[1]
    messagebox.askyesno = lambda t, m, **k: (fragen.append((t, m)), antwort[0])[1]
    App._update_video = App._update_state = App._news = lambda *a, **k: None
    ns["apply_theme"](); app = App(MagicMock(), web=MagicMock()); root = app.root; root.geometry("1360x900+0+0")

    def up(n=5):
        for _ in range(n):
            root.update(); root.update_idletasks(); time.sleep(0.05)

    def alle(w):
        return [w] + [y for c in w.winfo_children() for y in alle(c)]
    txt = lambda w: str(w.cget("text")) if "text" in w.keys() else ""

    def thema(sec):
        app.tab = "protect" if sec == "Camping / protection" else "settings"; app._ms_cur = sec; app._rebuild(); up(8)
        return [w for w in alle(root) if w.winfo_ismapped()]

    def zweimal(name, tun, soll):
        """no -> nothing happens; yes -> exactly this"""
        for ja in (False, True):
            antwort[0] = ja; rief.clear(); fragen.clear(); tun(); up(3)
            ok(len(fragen) == 1 and rief == ([soll] if ja else []), "%s: Rückfrage, %s %s" % (name, "Ja schaltet" if ja else "Nein ändert nichts", "" if len(fragen) == 1 else (fragen, rief)))
    for stil in ("classic", "apple", "kacheln"):
        ns["CFG"]["web_ui"] = dict(ns["CFG"].get("web_ui") or {}, **{"mw-stil": stil}); ns["apply_theme"]()
        for th in ("dark", "light"):
            ns["CFG"]["theme"] = th; ns["apply_theme"](); W = thema("Wi-Fi / hotspot"); T = [txt(w) for w in W]
            ok("MoveEye ist im WLAN «Zuhause» und hat Internet." in T and all(any(t.startswith(n) for t in T) for n in ("WLAN · aktiv", "Handy-Hotspot · ", "Eigenes WLAN · aus")), "%s %s: Satz und drei Karten" % (stil, th))
            rand = [w.cget("highlightbackground") for w in W if isinstance(w, tk.Frame) and str(w.cget("highlightthickness")) == "2"][:3]
            ok(rand == [C["acc"], C["line"], C["line"]], "%s %s: aktiver Weg umrandet" % (stil, th))
            if bilder:
                os.makedirs(bilder, exist_ok=True); subprocess.run(["import", "-window", "root", os.path.join(bilder, "fenster_%s_%s.png" % (stil, th))], check=False)
    ns["CFG"]["web_ui"] = {}; ns["CFG"]["theme"] = "dark"; ns["apply_theme"](); W = thema("Wi-Fi / hotspot")
    knopf = lambda t: next(w for w in alle(root) if isinstance(w, ttk.Button) and w.winfo_ismapped() and txt(w) == t)
    ok(any("Pause" in txt(w) for w in W), "Automatik pausiert: angezeigt"); knopf("Wieder einschalten").invoke(); up(2); ok(not ns["NETAUTO"]["paused"], "«Wieder einschalten» wirkt")
    zweimal("Eigenes WLAN", lambda: knopf("Einschalten").invoke(), ("hotspot", True))
    app.wf_cb.current(0)
    zweimal("Jetzt verbinden", lambda: knopf(ns["tr"]("Connect now")).invoke(), ("wifi_connect", "Nachbar"))
    zweimal("Netz vergessen", lambda: knopf(ns["tr"]("Forget network")).invoke(), ("wifi_forget", "c"))
    ch = next(w for w in W if w.winfo_class() == "TCheckbutton" and "Handy-Hotspot bevorzugen" in txt(w))
    antwort[0] = False; rief.clear(); fragen.clear(); ch.invoke(); up(2); ok(len(fragen) == 1 and not rief and "selected" not in ch.state(), "Handy bevorzugen: Nein lässt den Schalter aus %s" % ((fragen, rief, ch.state()),))
    antwort[0] = True; rief.clear(); fragen.clear(); ch.invoke(); up(2); ok(len(fragen) == 1 and rief == [("prefer", True, None)], "Handy bevorzugen: Ja")
    thema("Camera / Servos")
    zweimal("Kamera / Servos › Eigenes WLAN AN", lambda: knopf(ns["tr"]("Own Wi-Fi ON")).invoke(), ("hotspot", True))
    zweimal("Kamera / Servos › Eigenes WLAN AUS", lambda: knopf(ns["tr"]("Own Wi-Fi OFF")).invoke(), ("hotspot", False))
    zweimal("Netzwerk-Art", lambda: app._text_set("net_mode", "client", ttk.Label(root)), ("net_mode", "client"))
    root.destroy()
    return 1 if FEHLER else 0


def teil_c(datei, bilder):
    print("C) Pi-Fenster", flush=True)
    if subprocess.run([sys.executable, "-c", "import tkinter"], capture_output=True).returncode or not (os.environ.get("DISPLAY") or shutil.which("Xvfb")):
        print("  übersprungen: kein tkinter oder kein Xvfb"); return
    env, xv = dict(os.environ), None
    if not env.get("DISPLAY"):
        n = 60 + os.getpid() % 30
        xv = subprocess.Popen(["Xvfb", ":%d" % n, "-screen", "0", "1360x900x24"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1.0); env["DISPLAY"] = ":%d" % n
    try:
        rc = subprocess.run([sys.executable, os.path.abspath(__file__), "--innen", "--datei", datei, "--bilder", bilder], env=env, timeout=400).returncode
    finally:
        if xv:
            xv.terminate()
    ok(rc == 0, "Pi-Fenster")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default=""); ap.add_argument("--teile", default="abc"); ap.add_argument("--bilder", default=""); ap.add_argument("--innen", action="store_true")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or max(glob.glob(os.path.join(REPO, "webcam_bewegung_*_*_*.py")), key=lambda p: [int(x) for x in re.findall(r"(\d+)_(\d+)_(\d+)\.py$", p)[0]]))
    tmp = tempfile.mkdtemp(prefix="mw_cn_")
    try:
        if a.innen:
            os.environ["MOTIONWATCH_HOME"] = tmp
            return innen(datei, a.bilder)
        print("Verbindung-Test · " + os.path.basename(datei), flush=True)
        if "a" in a.teile:
            teil_a(datei, tmp); teil_ohne(datei, tmp)
        if "b" in a.teile:
            teil_b(datei, tmp, a.bilder)
        if "c" in a.teile:
            teil_c(datei, a.bilder)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("Verbindung-Test: " + ("OK" if not FEHLER else "%d FEHLER\n  - " % len(FEHLER) + "\n  - ".join(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
