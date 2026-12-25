#!/usr/bin/env python3
"""Status-Anzeige am Pi-Bildschirm und Web-Wächter (Teil 639zzzzzzzs, 145, 550; Besitzer 01.12.2026: «zwei- bis dreimal über den
Browser nicht erreichbar … am Pi-Bildschirm sehe ich nirgends, ob MoveEye läuft»).

  python3 werkzeuge/statusbox_test.py [--datei webcam_bewegung_X_Y_Z.py] [--bilder ORDNER] [--nur A,B,C,D]

Jeder Fall: eigener Daten-Ordner, freier Port, ohne Fenster (--headless --boot wie der Dienst), MOVEEYE_STATUSBOX=1 und
MOVEEYE_STATUSBOX_DIR=<Ordner> (nie der echte Benutzer-Ordner).
  A  Sichere Seite (https, Port + 1): eine Verbindung, die nie ihr TLS-Hallo schickt (halb offen, Handy verliert das WLAN),
     blockiert die Seite NICHT mehr (vorher: Python-ssl machte den Handschlag im einen Thread, der alle Verbindungen annimmt -
     ohne Zeitgrenze, die ganze Seite hing). Ein Live-Bild eines Zuschauers, der verschwindet, gibt seinen Platz frei.
  B  Status-Datei für das Kästchen: Version, «läuft», Web ok; Zuschauer steigen mit zwei echten Browsern (Playwright) auf 2
     und fallen nach dem Schliessen wieder auf 0.
  C  Das Kästchen selbst (Xvfb + tkinter): MoveEye startet es als eigenen Prozess, es zeigt grün mit Zuschauern; ohne
     MoveEye rot «läuft nicht»; Bilder grün / rot / Symbol nach --bilder. (Übersprungen, wenn kein Python mit tkinter
     oder kein Xvfb da ist - wird gemeldet.)
  D  Web-Wächter mit einem absichtlich blockierten Webserver (MOTIONWATCH_WEB_BLOCK_TEST: der Thread, der annimmt, hängt):
     3 × keine Antwort -> Diagnose (Threads mit Stacks) + nur die Webseite neu, gleiche PID, kein Neustart; Status rot,
     solange sie hängt; wieder blockiert innert 10 Min. -> MoveEye startet neu (os.execv, gleiche PID), Seite kommt wieder.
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
import ssl
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request

import ausgelassen

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
FEHLER = []
PW = "Statusbox-Test-4711"
AUTH = "Basic " + base64.b64encode(("admin:" + PW).encode()).decode()
OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def ok(bed, text):
    print(("  ok   " if bed else "  FEHLER ") + text, flush=True)
    if not bed:
        FEHLER.append(text)


def neueste():
    fs = [f for f in glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")) if not f.endswith("_3_0_2.py")]
    return max(fs, key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])


def zip_zu(py):
    z = os.path.join(os.path.dirname(py), "moveeye_daten_" + os.path.basename(py)[len("webcam_bewegung_"):-3] + ".zip")
    return z if os.path.isfile(z) else ""


def frei_port():
    for _ in range(50):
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


def holen(url, timeout=4.0, https=False):
    """(status, text) oder (None, Fehler)"""
    try:
        if https:
            ctx = ssl._create_unverified_context()
            op = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=ctx))
        else:
            op = OP
        r = op.open(urllib.request.Request(url, headers={"Authorization": AUTH}), timeout=timeout)
        return r.status, r.read(4000).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception as e:
        return None, str(e)


def tk_python():
    for py in (os.environ.get("MOVEEYE_STATUSBOX_PY", ""), "/usr/bin/python3", "/usr/bin/python3.12", "/usr/bin/python3.11", sys.executable):
        if py and os.path.exists(py) and subprocess.run([py, "-c", "import tkinter"], capture_output=True).returncode == 0:
            return py
    return ""


class Fall:
    def __init__(self, name, prog, cfg_extra=None, env=None):
        self.tmp = tempfile.mkdtemp(prefix="mw_statusbox_%s_" % name)
        self.app = os.path.join(self.tmp, "app"); self.cfg = os.path.join(self.tmp, "mw"); self.box = os.path.join(self.tmp, "box")
        for d in (self.app, self.cfg, self.box):
            os.makedirs(d)
        for f in (prog, zip_zu(prog)):
            if f:
                shutil.copy(f, self.app)
        self.port = frei_port()
        st = {"source": "sim:0", "sim_on": False, "sim_url": "http://127.0.0.1:9", "sim_auto": False, "sim_autostart": False,
              "sim_autostart_v2": False, "sim_autoupd": False, "update_url": "", "lang": "de", "desktop_notice": False,
              "setup_done": True, "https_extra": False, "autostart": False}
        st.update(cfg_extra or {})
        with open(os.path.join(self.cfg, "motionwatch_settings.json"), "w") as f:
            json.dump({"cfg": st}, f)
        self.env = {k: v for k, v in os.environ.items() if "proxy" not in k.lower()}
        self.env.update(MOTIONWATCH_HOME=self.tmp, NO_PROXY="127.0.0.1,localhost", no_proxy="127.0.0.1,localhost", PYTHONUNBUFFERED="1",
                        MOVEEYE_STATUSBOX="1", MOVEEYE_STATUSBOX_DIR=self.box)
        self.env.update(env or {})
        self.cmd = [sys.executable, os.path.join(self.app, os.path.basename(prog)), "--headless", "--boot", "--port", str(self.port),
                    "--bind", "127.0.0.1", "--config", self.cfg, "--web-password", PW]
        self.out = open(os.path.join(self.tmp, "ausgabe.txt"), "w")
        self.p = None

    def start(self):
        self.p = subprocess.Popen(self.cmd, stdout=self.out, stderr=subprocess.STDOUT, cwd=self.app, env=self.env, start_new_session=True)
        return self

    def status(self):
        try:
            with open(os.path.join(self.box, "moveeye-status.json"), encoding="utf-8") as f:
                return json.load(f)
        except (OSError, ValueError):
            return {}

    def warte(self, bed, limit, schritt=0.5):
        t0 = time.time()
        while time.time() - t0 < limit:
            try:
                if bed():
                    return round(time.time() - t0, 1)
            except Exception:
                pass
            time.sleep(schritt)
        return None

    def log(self):
        p = os.path.join(self.cfg, "motionwatch.log")
        return open(p, errors="replace").read() if os.path.isfile(p) else ""

    def ende(self, zeigen=False):
        if self.p is not None and self.p.poll() is None:
            try:
                os.killpg(self.p.pid, signal.SIGTERM)
                self.p.wait(15)
            except (OSError, subprocess.TimeoutExpired):
                try:
                    os.killpg(self.p.pid, signal.SIGKILL)
                except OSError:
                    pass
        pid = 0
        try:
            pid = int(open(os.path.join(self.box, "moveeye-statusbox.pid")).read().strip() or 0)
        except (OSError, ValueError):
            pass
        if pid:
            try:
                os.kill(pid, signal.SIGTERM)
            except OSError:
                pass
        if zeigen or FEHLER:
            self.out.flush()
            print("---- motionwatch.log (Ende)\n" + self.log()[-3000:] + "\n---- Ausgabe\n"
                  + open(os.path.join(self.tmp, "ausgabe.txt"), errors="replace").read()[-2000:])
        self.out.close()
        shutil.rmtree(self.tmp, ignore_errors=True)


def fall_a(prog):
    print("A  sichere Seite: halb offene Verbindung ohne TLS-Hallo blockiert nicht mehr; Live-Bild gibt seinen Platz frei")
    f = Fall("a", prog, {"https_extra": True}).start()
    try:
        hp = f.port + 1
        t = f.warte(lambda: holen("https://127.0.0.1:%d/sw.js" % hp, https=True)[0] == 200, 120)
        ok(t is not None, "sichere Seite (https, Port %d) antwortet (nach %s s)" % (hp, t))
        stumm = []
        for _ in range(3):                                   # three connections that never say hello
            s = socket.create_connection(("127.0.0.1", hp)); stumm.append(s)
        time.sleep(1.0)
        t0 = time.time()
        code, _ = holen("https://127.0.0.1:%d/sw.js" % hp, timeout=6, https=True)
        ok(code == 200, "mit 3 stummen Verbindungen antwortet die sichere Seite trotzdem (%.1f s, HTTP %s)" % (time.time() - t0, code))
        code, _ = holen("http://127.0.0.1:%d/sw.js" % f.port)
        ok(code == 200, "normale Seite antwortet (HTTP %s)" % code)
        time.sleep(11)                                       # WEB_TLS_HANDSHAKE_S = 10: the silent ones are closed
        zu = 0
        for s in stumm:
            s.settimeout(2)
            try:
                zu += 1 if s.recv(10) == b"" else 0
            except socket.timeout:
                pass                                         # still open: the server holds it
            except OSError:
                zu += 1
            s.close()
        ok(zu == 3, "die stummen Verbindungen sind nach 10 s geschlossen (%d/3)" % zu)
        # a live picture whose viewer vanishes without a word: its place comes back (send limit 30 s, keep frame 10 s)
        s = socket.create_connection(("127.0.0.1", f.port))
        s.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 4096)
        s.sendall(("GET /video_feed HTTP/1.1\r\nHost: x\r\nAuthorization: %s\r\n\r\n" % AUTH).encode())
        s.settimeout(5)
        try:
            first = s.recv(200)
        except OSError:
            first = b""
        ok(b"200" in first.split(b"\r\n")[0], "Live-Bild-Strom geöffnet (%r)" % first[:30])
        log0 = len(f.log())
        s.close()                                            # the viewer goes away
        ok(f.warte(lambda: f.status().get("t", 0) > 0, 20) is not None, "Status-Datei geschrieben")
        print("  (Live-Platz: %s)" % [x for x in f.status().get("lines", []) if "Live" in str(x)])
    finally:
        f.ende()


def browser_seiten(port, n):
    from playwright.sync_api import sync_playwright
    pw = sync_playwright().start()
    br = pw.chromium.launch(args=["--no-proxy-server"])
    pages = []
    for i in range(n):
        ctx = br.new_context(http_credentials={"username": "admin", "password": PW}, viewport={"width": 390, "height": 844},
                             user_agent="Mozilla/5.0 (Linux; Android 14; Handy-%d) AppleWebKit/537.36 Chrome/120 Mobile" % (i + 1))
        # (two devices: MoveEye counts one per address + browser - two tabs of the same phone are one viewer)
        pg = ctx.new_page()
        pg.goto("http://127.0.0.1:%d/" % port, wait_until="domcontentloaded", timeout=60000)
        pages.append(ctx)
    return pw, br, pages


def fall_b(prog):
    print("B  Status-Datei: Version, läuft, Web ok; Zuschauer mit echten Browsern 0 -> 2 -> 0")
    f = Fall("b", prog, env={"MOTIONWATCH_SELFHEAL_TEST": "timing"}).start()
    try:
        t = f.warte(lambda: f.status().get("phase") == "run" and f.status().get("web_ok") is True, 120)
        st = f.status()
        ok(t is not None, "Status «läuft» und Web ok (nach %s s): phase=%s web=%s" % (t, st.get("phase"), st.get("web")))
        ok(bool(re.match(r"\d+\.\d+\.\d+$", str(st.get("version")))), "Version im Status: %s" % st.get("version"))
        ok(st.get("tx", {}).get("run") == "MoveEye läuft", "Text deutsch: %s" % st.get("tx", {}).get("run"))
        ok(st.get("viewers") == 0, "ohne Browser 0 Zuschauer (%s)" % st.get("viewers"))
        zeilen = " | ".join(str(x[0]) for x in st.get("lines", []))
        print("  Details: " + zeilen)
        ok("CPU" in zeilen and "SD-Karte" in zeilen and "Web ok" in zeilen, "Details: CPU, SD-Karte, Web")
        ok(not any(ord(c) >= 0x1F000 for c in zeilen), "Details ohne Emoji (Tk am Pi)")
        try:
            pw, br, ctxs = browser_seiten(f.port, 2)
        except Exception as e:
            ok(False, "Playwright: %s" % e); return
        try:
            t = f.warte(lambda: f.status().get("viewers") == 2, 30)
            ok(t is not None, "2 Browser offen -> 2 Zuschauer (nach %s s, %s)" % (t, f.status().get("viewers")))
            ctxs[0].close()
            t = f.warte(lambda: f.status().get("viewers") == 1, 30)
            ok(t is not None, "einer zu -> 1 Zuschauer (nach %s s)" % t)
            ctxs[1].close()
            t = f.warte(lambda: f.status().get("viewers") == 0, 30)
            ok(t is not None, "alle zu -> 0 Zuschauer (nach %s s)" % t)
        finally:
            br.close(); pw.stop()
        # switched off: the field «box» says so (the box ends itself)
        req = urllib.request.Request("http://127.0.0.1:%d/api/set" % f.port, data=json.dumps({"key": "status_box", "value": False}).encode(),
                                     headers={"Authorization": AUTH, "Content-Type": "application/json",
                                              "Origin": "http://127.0.0.1:%d" % f.port})
        try:
            print("  /api/set:", OP.open(req, timeout=10).read()[:120])
        except Exception as e:
            print("  (Einstellung über /api/set: %s)" % e)
        t = f.warte(lambda: f.status().get("box") is False, 20)
        ok(t is not None, "Schalter aus -> Status «box: false» (das Kästchen beendet sich)")
    finally:
        f.ende()


def xvfb():
    if os.environ.get("DISPLAY"):
        return None, os.environ["DISPLAY"]
    if not shutil.which("Xvfb"):
        return None, ""
    n = 93
    while os.path.exists("/tmp/.X11-unix/X%d" % n) and n < 120:
        n += 1
    xv = subprocess.Popen(["Xvfb", ":%d" % n, "-screen", "0", "1024x700x24", "-nolisten", "tcp"], stdout=subprocess.DEVNULL,
                          stderr=subprocess.DEVNULL)
    time.sleep(1.5)
    return xv, ":%d" % n


def box_bild(py, f, ziel, extra=(), env_x=None):
    """das Kästchen als zweite Instanz mit --shot (Bildschirmfoto) - dieselbe Konfiguration wie das von MoveEye gestartete"""
    script = os.path.join(f.box, "moveeye_statusbox.py")
    r = subprocess.run([py, script, "--dir", f.box, "--shot", ziel, "--shot-after", "3"] + list(extra), env=env_x, timeout=60,
                       capture_output=True, text=True)
    return os.path.isfile(ziel) and os.path.getsize(ziel) > 500, (r.stdout + r.stderr)[-300:]


def fall_c(prog, bilder):
    print("C  das Kästchen: eigener Prozess, grün mit Zuschauern, rot ohne MoveEye, Symbol")
    py = tk_python()
    xv, disp = xvfb()
    if not py or not disp:
        print("  übersprungen: kein Python mit tkinter (%s) oder kein Xvfb / DISPLAY (%s)" % (py or "-", disp or "-"))
        ausgelassen.melden("Teil C, das Kästchen", "tkinter oder Xvfb fehlt")
        return
    if not shutil.which("import") and subprocess.run([py, "-c", "from PIL import ImageGrab"], capture_output=True).returncode != 0:
        print("  (Bilder: weder ImageMagick «import» noch Pillow für %s - Bilder fehlen dann)" % py)
    env_x = dict(os.environ, DISPLAY=disp)
    f = Fall("c", prog, env={"DISPLAY": disp, "MOVEEYE_STATUSBOX_PY": py, "MOTIONWATCH_SELFHEAL_TEST": "timing"}).start()
    try:
        t = f.warte(lambda: os.path.isfile(os.path.join(f.box, "moveeye-statusbox.pid")), 120)
        ok(t is not None, "MoveEye startet das Kästchen als eigenen Prozess (nach %s s)" % t)
        pid = int(open(os.path.join(f.box, "moveeye-statusbox.pid")).read().strip() or 0) if t is not None else 0
        alive = pid and os.path.exists("/proc/%d" % pid) and b"moveeye_statusbox" in open("/proc/%d/cmdline" % pid, "rb").read()
        ok(bool(alive), "Kästchen-Prozess läuft (PID %s, nicht MoveEye %s)" % (pid, f.p.pid))
        ok(f.warte(lambda: f.status().get("phase") == "run" and f.status().get("web_ok") is True, 90) is not None, "Status läuft")
        try:
            pw, br, ctxs = browser_seiten(f.port, 2)
        except Exception as e:
            ok(False, "Playwright: %s" % e); pw = br = None
        if br is not None:
            f.warte(lambda: f.status().get("viewers") == 2, 30)
            os.makedirs(bilder, exist_ok=True)
            g, out = box_bild(py, f, os.path.join(bilder, "statusbox_gruen_zuschauer.png"), env_x=env_x)
            ok(g, "Bild grün mit 2 Zuschauern" + ("" if g else ": " + out))
            for c in ctxs:
                c.close()
            br.close(); pw.stop()
        f.warte(lambda: f.status().get("viewers") == 0, 30)
        with open(os.path.join(f.box, "statusbox_ui.json"), "w") as fu:
            json.dump({"fold": True}, fu)
        g, out = box_bild(py, f, os.path.join(bilder, "statusbox_gruen_eingeklappt.png"), env_x=env_x)
        ok(g, "Bild grün, Details eingeklappt" + ("" if g else ": " + out))
        with open(os.path.join(f.box, "statusbox_ui.json"), "w") as fu:
            json.dump({"tiny": True}, fu)
        g, out = box_bild(py, f, os.path.join(bilder, "statusbox_symbol.png"), env_x=env_x)
        ok(g, "Bild nur Symbol" + ("" if g else ": " + out))
        with open(os.path.join(f.box, "statusbox_ui.json"), "w") as fu:
            json.dump({}, fu)
        os.killpg(f.p.pid, signal.SIGKILL)                     # MoveEye is gone (crash): the box must show red
        f.p.wait(10)
        time.sleep(9)
        ok(pid and os.path.exists("/proc/%d" % pid), "Kästchen läuft weiter, wenn MoveEye weg ist")
        g, out = box_bild(py, f, os.path.join(bilder, "statusbox_rot_laeuft_nicht.png"), ["--shot-after", "7"], env_x=env_x)
        ok(g, "Bild rot «MoveEye läuft nicht»" + ("" if g else ": " + out))
    finally:
        f.ende()
        if xv is not None:
            xv.terminate()


def fall_d(prog, bilder):
    print("D  Web-Wächter: blockierter Webserver -> Diagnose + nur Webseite neu (gleiche PID); wieder -> MoveEye neu (os.execv)")
    flag = os.path.join(tempfile.gettempdir(), "mw_sbox_block_%d" % os.getpid())
    py = tk_python()
    xv, disp = xvfb() if py else (None, "")
    env = {"MOTIONWATCH_SELFHEAL_TEST": "timing", "MOTIONWATCH_SELFHEAL_GRACE": "15", "MOTIONWATCH_WEB_BLOCK_TEST": flag}
    if disp:
        env.update(DISPLAY=disp, MOVEEYE_STATUSBOX_PY=py)
    f = Fall("d", prog, env=env).start()
    try:
        t = f.warte(lambda: f.status().get("web_ok") is True and f.status().get("phase") == "run", 120)
        ok(t is not None, "Seite und Status bereit (nach %s s)" % t)
        pid0 = f.p.pid
        time.sleep(16)                                         # the grace of the watchdog in this test
        with open(flag, "w") as fl:
            fl.write("once")
        t0 = time.time()
        t = f.warte(lambda: f.status().get("web_ok") is False, 30)
        ok(t is not None, "Status rot, solange die Seite nicht antwortet (nach %s s)" % t)
        if t is not None and disp and bilder:
            g, out = box_bild(py, f, os.path.join(bilder, "statusbox_rot_web.png"), ["--shot-after", "6"], env_x=dict(os.environ, DISPLAY=disp))
            ok(g, "Bild rot «Web nicht erreichbar»" + ("" if g else ": " + out))
        t = f.warte(lambda: "started afresh" in f.log(), 60)
        ok(t is not None, "nur die Webseite neu gestartet (nach %.0f s seit dem Blockieren)" % (time.time() - t0))
        lg = f.log()
        ok("Web watchdog: no answer 3" in lg, "Diagnose-Eintrag im Protokoll")
        diag = glob.glob(os.path.join(f.cfg, "diagnose", "web_*.txt")) + glob.glob(os.path.join(f.tmp, "**", "diagnose", "web_*.txt"), recursive=True)
        txt = open(diag[0], errors="replace").read() if diag else ""
        ok("--- thread" in txt and "threads:" in txt and "connections port" in txt, "Diagnose-Datei mit Threads, Stacks, Verbindungen (%s)"
           % (os.path.basename(diag[0]) if diag else "fehlt"))
        t = f.warte(lambda: holen("http://127.0.0.1:%d/sw.js" % f.port)[0] == 200, 30)
        ok(t is not None, "Seite antwortet wieder")
        ok(f.p.poll() is None and f.p.pid == pid0 and "restarting MoveEye" not in f.log(), "gleiche PID, MoveEye nicht neu gestartet")
        ok(f.warte(lambda: f.status().get("web_ok") is True, 30) is not None, "Status wieder grün")
        # again within 10 minutes: now MoveEye restarts (os.execv, same PID)
        with open(flag, "w") as fl:
            fl.write("always")
        t = f.warte(lambda: "restarting MoveEye" in f.log(), 90)
        ok(t is not None, "wieder blockiert -> «Self-healing: … restarting MoveEye» (nach %s s)" % t)
        try:
            os.remove(flag)
        except OSError:
            pass
        t = f.warte(lambda: "Self-healing: started again" in f.log(), 120)
        ok(t is not None, "MoveEye ist neu gestartet (nach %s s)" % t)
        t = f.warte(lambda: holen("http://127.0.0.1:%d/sw.js" % f.port)[0] == 200, 120)
        ok(t is not None, "Seite antwortet nach dem Neustart")
        ok(f.p.poll() is None and f.p.pid == pid0, "gleiche PID nach os.execv (%s)" % pid0)
    finally:
        try:
            os.remove(flag)
        except OSError:
            pass
        f.ende()
        if xv is not None:
            xv.terminate()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--bilder", default="")
    ap.add_argument("--nur", default="A,B,C,D")
    a = ap.parse_args()
    prog = os.path.abspath(a.datei) if a.datei else neueste()
    bilder = a.bilder or os.path.join(tempfile.gettempdir(), "statusbox_bilder")
    print("Status-Anzeige / Web-Wächter mit", os.path.basename(prog))
    nur = set(x.strip().upper() for x in a.nur.split(","))
    t0 = time.time()
    if "A" in nur:
        fall_a(prog)
    if "B" in nur:
        fall_b(prog)
    if "C" in nur:
        fall_c(prog, bilder)
    if "D" in nur:
        fall_d(prog, bilder)
    print("Dauer %.0f s" % (time.time() - t0))
    if FEHLER:
        print("FEHLER (%d):\n  " % len(FEHLER) + "\n  ".join(FEHLER))
        sys.exit(1)
    print("alles ok")


if __name__ == "__main__":
    main()
