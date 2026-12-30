#!/usr/bin/env python3
"""«Testversion» (Teil 639zzzzzzzu) mit echten Prozessen: neben dem echten MoveEye und «Auf Testversion wechseln» mit Rückweg.

  python3 werkzeuge/testversion_test.py [--datei X.py] [--nur a,b,c,d,e,f,g,h] [--browser] [--bilder ORDNER]

Aufbau: ein eigenes Home (HOME) mit einer nachgestellten Entwickler-Kopie ~/Desktop/Claude/MotionWatch (quelle/010_grundlagen.py,
werkzeuge/bauen.py als Ersatz, der nur «gebaut» meldet, daneben die geprüfte Datei + ZIP als «gebaute» Testversion), ein
Datenordner des echten MoveEye (Demo-Kamera, Web-Passwort auf der Befehlszeile, ein geheimer Update-Schlüssel, Taste «Alarm
quittieren» GPIO 26). Zeiten verkürzt: Bestätigung 25 s, Blick 1 s, 3 Fehlblicke. Die Taste ist eine Datei (MW_TEST_TESTV_BTN).
  A  neben: Start über /api/testversion, eigener Port (testv_port; +1 = https von MoveEye abgelehnt), Antwort, Balken «🧪», gesperrte Adresse (/api/update 403), Datenkopie
     (Schlüssel leer, Passwort als Hash, Push aus, Aufnahmen im eigenen Ordner), Standbild kommt, Umgebung MW_TESTV=side, Stopp.
  B  Wechsel ohne «ja» abgelehnt; Wechsel: gleiche PID (Wächter), Testversion auf dem normalen Port mit Hardware-Modus «switch»,
     Seite des Wächters auf dem Port der Testversion, echte Einstellungen in dieser Zeit unberührt; ohne Bestätigung nach 25 s zurück (gleiche PID).
  C  bestätigt («läuft gut»): nach 25 s noch Testversion; dann Absturz (kill -9) -> sofort zurück.
  D  «↩ Zurück zu normal» in der Testversion.   E  «Zurück» auf der Seite des Wächters.
  F  Testversion hängt (SIGSTOP) -> keine Antwort -> zurück, die Testversion ist weg.
  G  Taste «Alarm quittieren» 5 s gehalten -> zurück.
  H  Strom weg / Dienst neu (ganze Gruppe kill -9) während der Testversion: die Testversion endet von selbst, der nächste Start
     ist normal und meldet «neu gestartet».
  I  Dienst gestoppt (SIGTERM an den Wächter): Ende mit Code 0, Testversion weg, nächster Start meldet «gestoppt».
Am Ende: echte Daten unberührt (Merkdatei, Update-Schlüssel, nichts von der Testversion im echten Ordner).
"""
import argparse
import base64
import glob
import json
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

import ausgelassen

# 639wl (4.96.0): the groups of rows in Einstellungen are folds (closed at first) - this test needs the rows visible
LK_AUF = ("addEventListener('DOMContentLoaded', () => { const f = () => { document.querySelectorAll('#ms-list details.lkm:not([open])').forEach(d => { d.open = true; });"
          " document.querySelectorAll('#ms-list .ms-aus[aria-expanded=false]').forEach(h => h.click()); };"   # 639zzzg: the drawer «Ausgeschaltet» of each group
          " f(); new MutationObserver(f).observe(document.body, {childList: true, subtree: true}); })")

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
FEHLER = []
PW = "Testversion-Test-1234"
OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
GEHEIM = "geheim-update-schluessel-123"


def ok(bed, text):
    print(("  ok   " if bed else "  FEHLER ") + text, flush=True)
    if not bed:
        FEHLER.append(text)


def frei_port():
    for _ in range(80):
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]
        if p > 60000:
            continue
        try:
            for q in (p, p + 1, p + 2):
                with socket.socket() as s:
                    s.bind(("127.0.0.1", q))
            return p
        except OSError:
            continue
    raise SystemExit("kein freier Port")


def api(port, path, data=None, auth=True, timeout=20):
    h = {"Content-Type": "application/json"}
    if auth:
        h["Authorization"] = "Basic " + base64.b64encode(("admin:" + PW).encode()).decode()
    r = urllib.request.Request("http://127.0.0.1:%d%s" % (port, path), data=json.dumps(data).encode() if data is not None else None, headers=h)
    try:
        with OP.open(r, timeout=timeout) as x:
            b = x.read()
            try:
                return x.status, json.loads(b)
            except ValueError:
                return x.status, {"_text": b.decode("utf-8", "replace")}
    except urllib.error.HTTPError as e:
        b = e.read() or b"{}"
        try:
            return e.code, json.loads(b)
        except ValueError:
            return e.code, {"_text": b.decode("utf-8", "replace")}
    except Exception as e:
        return -1, {"_err": repr(e)}


def warte(bed, limit, schritt=0.5):
    t0 = time.time()
    while time.time() - t0 < limit:
        try:
            r = bed()
            if r:
                return r
        except Exception:
            pass
        time.sleep(schritt)
    return None


def kinder(pid):
    out = []
    for d in os.listdir("/proc"):
        if d.isdigit():
            try:
                st = open("/proc/%s/stat" % d).read().rsplit(")", 1)[1].split()
                if int(st[1]) == pid:
                    out.append(int(d))
            except (OSError, IndexError, ValueError):
                pass
    return out


def cmdline(pid):
    try:
        return open("/proc/%d/cmdline" % pid, "rb").read().replace(b"\0", b" ").decode("utf-8", "replace")
    except OSError:
        return ""


def lebt(pid):
    try:
        st = open("/proc/%d/stat" % pid).read().rsplit(")", 1)[1].split()[0]
        return st not in ("Z", "X")
    except (OSError, IndexError):
        return False


def port_frei(p):
    try:
        with socket.socket() as s:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            s.bind(("127.0.0.1", p))
        return True
    except OSError:
        return False


class Welt:
    def __init__(self, datei):
        self.tmp = tempfile.mkdtemp(prefix="mw_testv_")
        self.home = os.path.join(self.tmp, "home")
        self.copy = os.path.join(self.home, "Desktop", "Claude", "MotionWatch")
        self.app = os.path.join(self.tmp, "app"); self.data = os.path.join(self.tmp, "mw")
        self.base = self.data + "-testversion"
        self.btn = os.path.join(self.tmp, "taste")
        for d in (self.app, self.data, os.path.join(self.copy, "quelle"), os.path.join(self.copy, "werkzeuge")):
            os.makedirs(d, exist_ok=True)
        v = ".".join(re.findall(r"\d+", os.path.basename(datei))[:3])
        z = os.path.join(os.path.dirname(datei), "moveeye_daten_%s.zip" % v.replace(".", "_"))
        for dst in (self.app, self.copy):
            shutil.copy(datei, dst)
            if os.path.isfile(z):
                shutil.copy(z, dst)
        self.prog = os.path.join(self.app, os.path.basename(datei))
        open(os.path.join(self.copy, "quelle", "010_grundlagen.py"), "w").write('APP_VERSION = "%s"\n' % v)
        open(os.path.join(self.copy, "werkzeuge", "bauen.py"), "w").write('print("gebaut (Ersatz)")\n')
        self.port = frei_port()
        self.tp = frei_port()
        while abs(self.tp - self.port) <= 2:
            self.tp = frei_port()
        st = {"source": "demo", "sim_on": False, "sim_url": "http://127.0.0.1:9", "sim_auto": False, "sim_autostart": False, "sim_autostart_v2": True,
              "sim_autoupd": False, "update_url": "", "update_token": GEHEIM, "lang": "de", "desktop_notice": False, "setup_done": True,
              "https_extra": False, "news_popup": False, "autostart": False, "devcopy_dir": "~/Desktop/Claude/MotionWatch", "btn_on": True,
              "btn_gpio_ack": "26", "detection_on": False, "notify_on": False, "testv_push": False, "testv_port": self.tp}
        json.dump({"cfg": st}, open(os.path.join(self.data, "motionwatch_settings.json"), "w"))
        open(os.path.join(self.data, "merkdatei.txt"), "w").write("echt\n")
        self.env = {k: v for k, v in os.environ.items() if "proxy" not in k.lower() and k not in ("MOTIONWATCH_HOME",)}
        self.env.update(HOME=self.home, NO_PROXY="127.0.0.1,localhost", no_proxy="127.0.0.1,localhost", PYTHONUNBUFFERED="1",
                        XDG_CONFIG_HOME=os.path.join(self.home, ".config"), MW_TEST_TESTV_CONFIRM="25", MW_TEST_TESTV_CHECK="1",
                        MW_TEST_TESTV_FAILS="3", MW_TEST_TESTV_FIRST="150", MW_TEST_TESTV_BTN=self.btn)
        self.p = None
        self.out = open(os.path.join(self.tmp, "ausgabe.txt"), "a")

    def start(self):
        self.p = subprocess.Popen([sys.executable, self.prog, "--headless", "--port", str(self.port), "--bind", "127.0.0.1", "--config", self.data,
                                   "--web-password", PW], stdout=self.out, stderr=subprocess.STDOUT, cwd=self.app, env=self.env, start_new_session=True)
        t = warte(lambda: api(self.port, "/api/testversion?lang=de")[0] == 200, 180)
        ok(t is not None, "echtes MoveEye antwortet (PID %d)" % self.p.pid)
        return self.p.pid

    def state(self):
        return api(self.port, "/api/testversion?lang=de")[1]

    def log(self):
        p = os.path.join(self.data, "motionwatch.log")
        return open(p, errors="replace").read() if os.path.isfile(p) else ""

    def kind(self):
        """the test version (child of the real process / the watcher)"""
        ks = [k for k in kinder(self.p.pid) if "--config" in cmdline(k) and self.base in cmdline(k)]
        return ks[0] if ks else 0

    def ende(self, zeigen=False):
        if self.p is not None and self.p.poll() is None:
            try:
                os.killpg(self.p.pid, signal.SIGTERM)
            except OSError:
                pass
            try:
                self.p.wait(25)
            except subprocess.TimeoutExpired:
                os.killpg(self.p.pid, signal.SIGKILL)
        if zeigen or FEHLER:
            print("---- motionwatch.log\n" + self.log()[-3000:])
            self.out.flush()
            print("---- Ausgabe\n" + open(os.path.join(self.tmp, "ausgabe.txt"), errors="replace").read()[-3000:])
            for n in ("ausgabe-wechsel.txt", "ausgabe-seite.txt", "bauen.txt"):
                p = os.path.join(self.base, n)
                if os.path.isfile(p):
                    print("---- " + n + "\n" + open(p, errors="replace").read()[-2000:])
        self.out.close()


def teil_a(w, browser, bilder):
    print("A) Testversion neben dem echten MoveEye", flush=True)
    c, r = api(w.port, "/api/testversion?lang=de")
    ok(c == 200 and r.get("can") and not r.get("running") and r.get("port") == w.tp, "Zustand: möglich, läuft nicht, eigener Port (%s)" % r.get("port"))
    c, r = api(w.port, "/api/testversion", {"action": "set", "port": w.port + 1, "hours": 4, "push": False, "lang": "de"})
    ok(c == 400 and w.state().get("port") == w.tp, "Port +1 (https von MoveEye) als Port der Testversion abgelehnt (%d)" % c)
    c, r = api(w.port, "/api/testversion", {"action": "start", "lang": "de"}, auth=False)
    ok(c in (401, 403), "ohne Anmeldung: kein Start (%d)" % c)
    c, r = api(w.port, "/api/testversion", {"action": "start", "lang": "de"})
    ok(c == 200 and r.get("busy"), "Start angenommen (%s)" % (r.get("busy_text") or r.get("error")))
    st = warte(lambda: (lambda s: s if s.get("running") and not s.get("busy") else None)(w.state()), 120)
    ok(bool(st) and "läuft auf Port %d" % w.tp in " ".join(st.get("lines") or []), "läuft (%s)" % ((st or {}).get("lines")))
    tp = w.tp
    t = warte(lambda: api(tp, "/api/testv_child?lang=de")[0] == 200, 120)
    c, r = api(tp, "/api/testv_child?lang=de")
    ok(t is not None and r.get("mode") == "side" and "TESTVERSION neben MoveEye" in r.get("text", ""), "Testversion antwortet auf ihrem Port, Modus «side» (%s)" % r.get("text"))
    c, r = api(tp, "/settings")
    ok(c == 200 and 'id="testv-banner"' in r.get("_text", ""), "Balken 🧪 auf den Seiten der Testversion")
    c, _r = api(tp, "/api/update")
    c2, _r = api(tp, "/api/devcopy")
    ok(c == 403 and c2 == 403, "in der Testversion gesperrt: /api/update %d, /api/devcopy %d" % (c, c2))
    k = w.kind()
    env = open("/proc/%d/environ" % k, "rb").read().split(b"\0") if k else []
    ok(b"MW_TESTV=side" in env and b"NOTIFY_SOCKET" not in b" ".join(env), "Kind-Prozess mit MW_TESTV=side, ohne NOTIFY_SOCKET")
    sd = os.path.join(w.base, "seite")
    cfg = json.load(open(os.path.join(sd, "motionwatch_settings.json")))["cfg"]
    ok(cfg.get("update_token") == "" and cfg.get("notify_on") is False and cfg.get("update_mode") == "off" and cfg.get("web_pw_hash", "").startswith("pbkdf2$")
       and cfg.get("record_dir") == os.path.join(sd, "recordings") and cfg.get("btn_on") is False and cfg.get("devcopy_dir") == "",
       "Datenkopie: Schlüssel leer, Passwort als Hash, Push aus, Update aus, Aufnahmen im eigenen Ordner, Tasten aus")
    ok(os.path.isfile(os.path.join(sd, "merkdatei.txt")) and not os.path.exists(os.path.join(sd, "motionwatch.log.x")), "kleine Dateien kopiert")
    ok(warte(lambda: os.path.isfile(os.path.join(w.base, "standbild.jpg")), 20) is not None, "Standbild vom echten MoveEye kommt")
    c, r = api(tp, "/api/state")
    ok(c == 200, "Testversion: /api/state %d (angemeldet mit dem echten Passwort)" % c)
    if browser:
        bild(w, tp, bilder, "seite")
        bild_karte(w, bilder)
    c, r = api(w.port, "/api/testversion", {"action": "stop", "lang": "de"})
    ok(c == 200 and not r.get("running"), "Stopp (%s)" % r.get("msg"))
    ok(warte(lambda: port_frei(tp) and not w.kind(), 30) is not None, "Testversion weg, Port frei")


def bild(w, port, bilder, name):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("  (kein Playwright – Bild übersprungen)"); ausgelassen.melden("Bild im Browser", "Playwright fehlt"); return
    os.makedirs(bilder, exist_ok=True)
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=["--no-proxy-server"])
        for nm, vp, mob in (("handy", {"width": 390, "height": 844}, True), ("pc", {"width": 1280, "height": 800}, False)):
            ctx = br.new_context(viewport=vp, is_mobile=mob, has_touch=mob, color_scheme="dark", locale="de-CH",
                                 http_credentials={"username": "admin", "password": PW})
            ctx.route(re.compile(r"^https?://(?!127\.0\.0\.1).*"), lambda r: r.abort())
            ctx.add_init_script(LK_AUF)
            pg = ctx.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.add_init_script("try{localStorage.setItem('mw-tours-seen','[\"live\",\"settings\",\"protect\",\"more\"]')}catch(e){}")
            pg.goto("http://127.0.0.1:%d/" % port, wait_until="domcontentloaded")
            try:
                pg.wait_for_function("() => /TESTVERSION/.test((document.querySelector('#testv-banner .testv-t') || {}).textContent || '')", timeout=30000)
            except Exception as e:
                ok(False, "%s %s: Balken nicht sichtbar (%s)" % (name, nm, str(e)[:80]))
            pg.wait_for_timeout(800)
            sicht = pg.evaluate("() => { const B = document.getElementById('testv-banner'); if (!B) return false; const r = B.getBoundingClientRect();"
                                " const e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return r.height > 20 && r.bottom <= innerHeight + 1 && B.contains(e); }")
            ok(sicht, "%s %s: Balken 🧪 sichtbar (zuoberst gezeichnet, im Bild)" % (name, nm))
            pg.screenshot(path=os.path.join(bilder, "testversion_%s_%s.png" % (name, nm)))
            ok(pg.evaluate("() => document.documentElement.scrollWidth") <= vp["width"], "%s %s: keine waagrechte Bildlaufleiste" % (name, nm))
            ok(not errs, "%s %s: keine JS-Fehler %s" % (name, nm, errs[:2]))
            ctx.close()
        br.close()


def bild_karte(w, bilder):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=["--no-proxy-server"])
        for nm, vp, mob in (("handy", {"width": 390, "height": 844}, True), ("pc", {"width": 1280, "height": 900}, False)):
            ctx = br.new_context(viewport=vp, is_mobile=mob, has_touch=mob, color_scheme="dark", locale="de-CH",
                                 http_credentials={"username": "admin", "password": PW})
            ctx.route(re.compile(r"^https?://(?!127\.0\.0\.1).*"), lambda r: r.abort())
            ctx.add_init_script(LK_AUF)
            pg = ctx.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.add_init_script("try{localStorage.setItem('mw-tours-seen','[\"live\",\"settings\",\"protect\",\"more\"]')}catch(e){}")
            pg.goto("http://127.0.0.1:%d/settings" % w.port, wait_until="domcontentloaded")
            try:
                pg.wait_for_function("() => typeof window.testvPanel === 'function' && !!document.querySelector('#testvpanel')", timeout=30000)
                pg.wait_for_selector('.mi[data-ms="sec:Developer copy"]', state="attached", timeout=30000)
                row = pg.locator('.mi[data-ms="sec:Developer copy"]').first
                if row.count():
                    row.scroll_into_view_if_needed(); row.click(); pg.wait_for_timeout(500)
                pg.evaluate("() => { let e = document.getElementById('testvpanel'); while (e) { if (e.tagName === 'DETAILS') e.open = true; e = e.parentElement; } }")
                pg.wait_for_function("() => { const b = document.getElementById('testvpanel'); return b && b.offsetParent !== null && /Testversion stoppen/.test(b.innerText); }", timeout=20000)
                pg.locator("#testvpanel").scroll_into_view_if_needed(); pg.wait_for_timeout(500)
                txt = pg.inner_text("#testvpanel")
                ok("Testversion stoppen" in txt and "Auf Testversion wechseln" in txt and "Testversion öffnen" in txt, "%s: Karte Testversion (%s)" % (nm, txt[:300].replace("\n", " | ")))
                pg.screenshot(path=os.path.join(bilder, "testversion_karte_%s.png" % nm))
            except Exception as e:
                ok(False, "%s: Karte Testversion nicht gefunden (%s)" % (nm, repr(e)[:300]))
            ok(pg.evaluate("() => document.documentElement.scrollWidth") <= vp["width"], "Karte %s: keine waagrechte Bildlaufleiste" % nm)
            ok(not errs, "Karte %s: keine JS-Fehler %s" % (nm, errs[:2]))
            ctx.close()
        br.close()


def wechsel(w, pid0):
    """switch, wait for the test version on the normal port; -> pid of the test version"""
    c, r = api(w.port, "/api/testversion", {"action": "switch", "lang": "de", "yes": True})
    ok(c == 200, "Wechsel angenommen (%s)" % (r.get("busy_text") or r.get("error")))
    t = warte(lambda: api(w.port, "/api/testv_child?lang=de")[1].get("mode") == "switch", 150)
    ok(t is not None, "Testversion läuft auf dem normalen Port (Modus «switch»)")
    ok(lebt(pid0) and w.p.pid == pid0 and w.p.poll() is None and os.path.basename(w.prog) in cmdline(pid0), "gleiche PID %d = Wächter (echte Datei)" % pid0)
    k = warte(w.kind, 20)
    ok(bool(k) and "wechsel" in cmdline(k), "Testversion ist Kind des Wächters (PID %s)" % k)
    return k or 0


def zurueck(w, pid0, grund, limit=90):
    t = warte(lambda: (lambda s: s if s.get("back") else None)(w.state()), limit)
    s = t or {}
    ok(bool(t) and grund in s.get("back", ""), "zurück zu normal: «%s» (%s)" % (grund, s.get("back")))
    ok(w.p.poll() is None and w.p.pid == pid0 and "MW_TESTV" not in cmdline(pid0), "wieder das echte MoveEye, gleiche PID %d" % pid0)
    ok(warte(lambda: not w.kind(), 30) is not None, "keine Testversion mehr")
    return s


def teil_b(w, pid0, browser, bilder):
    print("B) Wechsel ohne Bestätigung -> nach 25 s zurück", flush=True)
    c, r = api(w.port, "/api/testversion", {"action": "switch", "lang": "de"})
    ok(c == 400 and "Warnung" in r.get("error", ""), "ohne «ja» zur Warnung: abgelehnt (%s)" % r.get("error"))
    sp = os.path.join(w.data, "motionwatch_settings.json")
    wechsel(w, pid0)
    m0 = os.path.getmtime(sp)
    c, r = api(w.tp, "/")
    ok(c == 200 and "Testversion läuft" in r.get("_text", "") and "Zurück zu normal" in r.get("_text", ""), "Seite des Wächters auf dem Port der Testversion")
    c, r = api(w.port, "/api/testv_child?lang=de")
    ok("bis" in r.get("text", "") and not r.get("confirmed"), "Balken: «läuft gut» bestätigen bis … (%s)" % r.get("text"))
    c, r = api(w.port, "/api/update")
    ok(c == 403, "Testversion: Update gesperrt (%d)" % c)
    if browser:
        bild(w, w.port, bilder, "wechsel")
    time.sleep(3)
    ok(os.path.getmtime(sp) == m0, "echte Einstellungen in dieser Zeit nicht geschrieben")
    zurueck(w, pid0, "Niemand hat innert", 80)
    ok("SWITCH to the test version" in w.log() and "Nobody confirmed" in w.log(), "Protokoll: Wechsel und Grund")


def teil_c(w, pid0):
    print("C) bestätigt, dann Absturz", flush=True)
    k = wechsel(w, pid0)
    c, r = api(w.port, "/api/testv_child", {"action": "ok", "lang": "de"})
    ok(c == 200, "«Testversion läuft gut» (%d)" % c)
    time.sleep(32)
    c, r = api(w.port, "/api/testv_child?lang=de")
    ok(r.get("mode") == "switch" and r.get("confirmed"), "nach 32 s noch die Testversion (bestätigt)")
    if k:
        os.kill(k, signal.SIGKILL)
    zurueck(w, pid0, "hat sich beendet", 60)


def teil_d(w, pid0):
    print("D) «Zurück zu normal» in der Testversion", flush=True)
    wechsel(w, pid0)
    c, r = api(w.port, "/api/testv_child", {"action": "back", "lang": "de"})
    ok(c == 200, "Knopf in der Testversion (%d)" % c)
    zurueck(w, pid0, "in der Testversion", 60)


def teil_e(w, pid0):
    print("E) «Zurück» auf der Seite des Wächters", flush=True)
    wechsel(w, pid0)
    c, _r = api(w.tp, "/back", {})
    ok(c == 200, "POST /back am Wächter (%d)" % c)
    zurueck(w, pid0, "Seite des Wächters", 60)


def teil_f(w, pid0):
    print("F) Testversion hängt (SIGSTOP)", flush=True)
    k = wechsel(w, pid0)
    c, r = api(w.port, "/api/testv_child", {"action": "ok", "lang": "de"})       # confirmed: only «no answer» may bring it back
    ok(c == 200, "bestätigt (%d)" % c)
    time.sleep(2)
    if k:
        os.kill(k, signal.SIGSTOP)
    zurueck(w, pid0, "nicht mehr geantwortet", 60)
    ok(not k or not lebt(k), "die hängende Testversion ist beendet")


def teil_g(w, pid0):
    print("G) Taste «Alarm quittieren» 5 s", flush=True)
    wechsel(w, pid0)
    c, r = api(w.port, "/api/testv_child", {"action": "ok", "lang": "de"})
    open(w.btn, "w").write("1")
    time.sleep(2.5)
    os.remove(w.btn)                                     # 2.5 s is too short
    time.sleep(3)
    c, r = api(w.port, "/api/testv_child?lang=de")
    ok(r.get("mode") == "switch", "2.5 s gedrückt: bleibt bei der Testversion")
    open(w.btn, "w").write("1")
    s = zurueck(w, pid0, "5 s gehalten", 40)
    os.remove(w.btn)
    return s


def teil_h(w, pid0):
    print("H) Strom weg / Dienst neu während der Testversion", flush=True)
    k = wechsel(w, pid0)
    os.killpg(pid0, signal.SIGKILL)                     # the whole group, like systemd; the test version has its own session
    w.p.wait(10)
    ok(warte(lambda: not lebt(k), 30) is not None, "die Testversion endet von selbst (Wächter weg)")
    ok(warte(lambda: port_frei(w.port), 30) is not None, "Port frei")
    pid1 = w.start()
    s = w.state()
    ok("neu gestartet" in s.get("back", ""), "nächster Start normal, meldet «neu gestartet» (%s)" % s.get("back"))
    c, r = api(w.port, "/api/testv_child?lang=de")
    ok(c != 200 or r.get("mode") != "switch", "kein Testversions-Modus")
    return pid1


def teil_i(w, pid0):
    print("I) Dienst gestoppt (SIGTERM an den Wächter)", flush=True)
    k = wechsel(w, pid0)
    os.kill(pid0, signal.SIGTERM)
    try:
        rc = w.p.wait(60)
    except subprocess.TimeoutExpired:
        rc = None
    ok(rc == 0, "Wächter endet mit Code 0 (kein Rückweg in den Dienst hinein) (%s)" % rc)
    ok(warte(lambda: not lebt(k), 30) is not None, "die Testversion ist beendet")
    w.start()
    s = w.state()
    ok("gestoppt" in s.get("back", ""), "nächster Start normal, meldet «gestoppt» (%s)" % s.get("back"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--nur", default="a,b,c,d,e,f,g,h,i")
    ap.add_argument("--browser", action="store_true")
    ap.add_argument("--bilder", default=os.path.join(tempfile.gettempdir(), "testversion_bilder"))
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                               key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1])
    if not shutil.which("git"):
        print("Testversion: git fehlt – übersprungen"); return 0
    print("Testversion · " + os.path.basename(datei), flush=True)
    w = Welt(datei)
    t0 = time.time()
    try:
        pid0 = w.start()
        nur = a.nur.split(",")
        if "a" in nur:
            teil_a(w, a.browser, a.bilder)
        for x, f in (("b", lambda: teil_b(w, pid0, a.browser, a.bilder)), ("c", lambda: teil_c(w, pid0)), ("d", lambda: teil_d(w, pid0)),
                     ("e", lambda: teil_e(w, pid0)), ("f", lambda: teil_f(w, pid0)), ("g", lambda: teil_g(w, pid0))):
            if x in nur and not FEHLER:
                f()
        if "h" in nur and not FEHLER:
            pid0 = teil_h(w, pid0)
        if "i" in nur and not FEHLER:
            teil_i(w, pid0)
        print("Echte Daten", flush=True)
        ok(open(os.path.join(w.data, "merkdatei.txt")).read() == "echt\n", "Merkdatei unverändert")
        cfg = json.load(open(os.path.join(w.data, "motionwatch_settings.json")))["cfg"]
        ok(cfg.get("update_token") == GEHEIM and cfg.get("devcopy_dir") == "~/Desktop/Claude/MotionWatch" and cfg.get("btn_gpio_ack") == "26",
           "echte Einstellungen: Schlüssel, Kopie-Ordner, Taste wie vorher")
        rec = cfg.get("record_dir") or ""
        ok(not rec.startswith(w.base), "echter Aufnahme-Ordner nicht der Testversion (%s)" % rec)
        ok(not os.path.exists(os.path.join(w.data, "seite")) and not os.path.exists(os.path.join(w.data, "wechsel")), "nichts von der Testversion im echten Ordner")
        if any(x in nur for x in "bcdefghi") and not FEHLER:
            ok(os.path.isfile(os.path.join(w.base, "wechsel", "motionwatch.log")), "die Testversion schrieb in ihre Kopie")
    finally:
        w.ende(zeigen=bool(FEHLER))
        shutil.rmtree(w.tmp, ignore_errors=True)
    print("Testversion: %s (%.0f s)" % ("OK" if not FEHLER else "%d FEHLER" % len(FEHLER), time.time() - t0))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
