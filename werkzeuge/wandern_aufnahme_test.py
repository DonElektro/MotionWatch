#!/usr/bin/env python3
"""Test «🥾 Wandern / Tour» (Teil 639zzzzzzw, Zweig W1) – ohne echte Kameras, ohne echte GoPro.

  A  im Prozess (eigener Unterprozess mit leerem HOME): nachgestellte Kameras – Kopfkamera (frame_clean wie 410), Weitwinkel und
     GoPro als Zusatzkameras (über den echten Haken an ExtraCam._process), Wärmebild (THERMAL), eine Kamera ohne Verbindung –
     und eine nachgestellte GoPro HERO8 (Weg hero8_ble: h8_cmd zeichnet auf, Dateiliste /gp/gpMediaList und MP4 mit Range
     über HTTP, zwei Kapitel GX01 / GX02 + eine alte Aufnahme). Prüft: Kamerawahl (nur verbundene), Modus «hike» schaltet den
     Schutz aus, GoPro-Aufnahme an / aus, Zeitraffer-Bilder + Video je Kamera, Hand-Marken (Taste «Quittieren» kurz, 2×
     Klatschen, QR-Karte «W», Handy) mit Clips je Kamera (vor + nach), Index tour.json, Spur (GPS-Modul + Handy), Speicher-
     Warnung und -Grenze (keine neuen Clips, Push), Abschnitte von der GoPro-Karte (auch über die Kapitelgrenze), Haken für W2,
     Modus verlassen beendet die Tour.
  B  MoveEye (Demo, ohne Fenster) über HTTP + Playwright: Kachel «Wandern / Tour» nach «Eigene Einstellungen» (Schutz-Seite, Handy
     390 px + PC), Seite /wandern: Tour starten, Handy-GPS (Playwright-Geolocation), Marke per Knopf, beenden; keine JS-Fehler.

  python3 werkzeuge/wandern_aufnahme_test.py [--datei X.py] [--bilder ORDNER] [--nur innen|web]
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
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request

import ausgelassen

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
PASSWORT = "Wandern-" + base64.b16encode(os.urandom(5)).decode().lower()
GID = "1a2b3c4d"
FEHLER = []


def pruef(ok, text):
    print(("  ok    " if ok else "  FEHLER ") + text, flush=True)
    if not ok:
        FEHLER.append(text)


def neueste():
    return sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                  key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1]


def warte(cond, s=20.0, step=0.1):
    end = time.time() + s
    while time.time() < end:
        try:
            if cond():
                return True
        except Exception:
            pass
        time.sleep(step)
    return False


def dauer(p):
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True, timeout=30)
        return float(r.stdout.strip())
    except Exception:
        return -1.0


# =============================================================================================== nachgestellte GoPro (HTTP)
class GoProFake:
    """Dateiliste wie /gp/gpMediaList und /videos/DCIM/100GOPRO/<datei> mit Range (wie die Kamera); Aufnahme = MP4 aus testsrc"""

    def __init__(self, ordner):
        self.ordner = ordner; os.makedirs(ordner, exist_ok=True)
        self.files = []; self.cmds = []; self.rec_t = None; self.ranges = 0
        self._mp4("GX010001.MP4", 3.0)                   # eine alte Aufnahme liegt schon auf der Karte
        fake = self

        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_GET(self):
                if self.path == "/gp/gpMediaList":
                    b = json.dumps({"id": "1", "media": [{"d": "100GOPRO", "fs": [{"n": n, "cre": "1700000000", "mod": "1700000000", "s": "1"} for n in fake.files]}]}).encode()
                    self.send_response(200); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b); return
                m = re.match(r"^/videos/DCIM/100GOPRO/(GX\d{6}\.MP4)$", self.path)
                if not m or m.group(1) not in fake.files:
                    self.send_error(404); return
                data = open(os.path.join(fake.ordner, m.group(1)), "rb").read()
                rg = self.headers.get("Range")
                if rg:
                    fake.ranges += 1
                    a, _s, b_ = rg.replace("bytes=", "").partition("-")
                    a = int(a or 0); b_ = int(b_) if b_ else len(data) - 1
                    part = data[a:b_ + 1]
                    self.send_response(206); self.send_header("Content-Range", "bytes %d-%d/%d" % (a, a + len(part) - 1, len(data)))
                else:
                    part = data; self.send_response(200)
                self.send_header("Accept-Ranges", "bytes"); self.send_header("Content-Type", "video/mp4"); self.send_header("Content-Length", str(len(part)))
                self.end_headers()
                try:
                    self.wfile.write(part)
                except OSError:
                    pass

        self.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.port = self.srv.server_address[1]
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()

    def _mp4(self, name, secs, start=0.0):
        p = os.path.join(self.ordner, name)
        # testsrc zeigt die Zeit im Bild; Ton dabei wie bei der GoPro; moov am Ende (kein faststart) -> ffmpeg muss mit Range springen
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=640x360:rate=30:duration=%.2f" % secs,
                        "-f", "lavfi", "-i", "sine=frequency=440:duration=%.2f" % secs, "-c:v", "libx264", "-preset", "ultrafast", "-g", "30",
                        "-c:a", "aac", "-shortest", p], check=True, timeout=120)
        self.files.append(name)

    def cmd(self, dev_id, c):
        self.cmds.append((time.time(), dev_id, c))
        if c == "rec_on":
            self.rec_t = time.time()
        elif c == "rec_off" and self.rec_t:
            total = time.time() - self.rec_t
            k1 = min(6.0, total)                          # Kapitel 1: 6 s, Kapitel 2: der Rest (wie GX01xxxx / GX02xxxx)
            self._mp4("GX010002.MP4", k1)
            if total - k1 > 0.5:
                self._mp4("GX020002.MP4", total - k1)
            self.rec_t = None
        return True, ""


# =============================================================================================== A. im Prozess
def innen(datei):
    import runpy
    from types import SimpleNamespace
    import numpy as np
    import cv2
    g = runpy.run_path(datei, run_name="wandern_test")
    G = g["wandern_start"].__globals__
    CFG, STATE = G["CFG"], G["STATE"]
    home = os.environ["HOME"]
    rec = os.path.join(home, "rec"); os.makedirs(rec, exist_ok=True)
    CFG.update(record_dir=rec, sim_on=False, armed=True, lang="de", clap_on=False, wandern_zr_s=1.0, wandern_clip_vor=2.0, wandern_clip_nach=2.0,
               kopf_ov="sim:1", gpsmod_on=True, wh_live=False, latitude=46.8, longitude=9.5, thermal_on=True, qrk_on=True, blinki_clap=False)
    G["save_settings"] = lambda *a, **k: None
    G["save_settings_flush"] = lambda *a, **k: None
    G["WD_FREI_S"] = 0.5; G["WD_SAVE_S"] = 0.5; G["WD_SPUR_S"] = 0.5
    pushes = []

    class Notifier:
        def info(self, text, title="", **k):
            pushes.append(text)

        def configured(self):
            return True

    stop = {"on": False}
    w = SimpleNamespace(frame_out=None, frame_clean=None, frame_clean_t=0.0, clean_until=0.0, notifier=Notifier(), rec_name="")
    G["WATCH_REF"]["w"] = w
    STATE.update(source_status="connected", source_label="Kopf (Test)", source_id="demo")

    class Cam:                                           # wie ExtraCam, nur der Haken an _process ist echt
        def __init__(self, spec, label, status="connected"):
            self.spec, self.label, self.status = spec, label, status

    cams = [Cam("sim:1", "Weitwinkel (Test)"), Cam("gopro:" + GID, "GoPro (Test)"), Cam("usb:3", "USB weg", "failed: no camera")]
    G["CAMS"][:] = cams
    G["_wd_extracam_process"] = lambda self, frame, bg: None    # der echte Rest von ExtraCam._process braucht hier nichts
    th = SimpleNamespace(frame=None, t=0.0)
    G["THERMAL"] = th

    def bild(n, farbe):
        im = np.zeros((360, 640, 3), np.uint8); im[:] = farbe
        cv2.putText(im, str(n), (40 + (n * 7) % 500, 200), cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 255), 3)
        return im

    def feeder():
        n = 0
        while not stop["on"]:
            n += 1; now = time.time()
            w.frame_out = w.frame_clean = bild(n, (40, 90, 30)); w.frame_clean_t = now
            for c, f in ((cams[0], (90, 40, 30)), (cams[1], (30, 40, 90))):
                G["ExtraCam"]._process(c, bild(n, f), None)
            th.frame = (np.random.rand(62, 80) * 30 + 10).astype(np.float32); th.t = now
            time.sleep(0.05)

    threading.Thread(target=feeder, daemon=True).start()
    gp = GoProFake(os.path.join(home, "gopro_karte"))
    G["H8_NET"]["ip"] = "127.0.0.1"; G["H8_NET"]["media"] = gp.port
    G["h8_cmd"] = gp.cmd
    G["gopro_dev"] = lambda gid: {"id": GID, "name": "Hero 8", "weg": "hero8_ble", "modell": "hero8", "copy": False} if gid == GID else None
    ende_haken = []
    G["WANDERN_BEI_ENDE"].append(lambda t: ende_haken.append(t["id"]))
    bilder_haken = []
    G["WANDERN_BEI_BILD"].append(lambda cam, t, b: bilder_haken.append(cam))

    time.sleep(0.6)
    ks = {k["id"]: k for k in G["wandern_kameras"]()}
    pruef(set(ks) >= {"kopf", "weit", "gopro-" + GID, "waerme", "cam3"}, "Kameras: Kopf, Weitwinkel, GoPro, Wärmebild, weitere (%s)" % sorted(ks))
    pruef(all(ks[k]["ok"] for k in ("kopf", "weit", "gopro-" + GID, "waerme")) and not ks["cam3"]["ok"], "nur verbundene sind wählbar")
    ok, err = G["wandern_start"](["cam3"], "test")
    pruef(not ok and "connected" in err, "nur die getrennte Kamera: abgelehnt (%s)" % err)
    ok, err = G["wandern_start"](["kopf", "weit", "gopro-" + GID, "waerme", "cam3"], "test", "Test-Gipfel")
    pruef(ok, "Tour gestartet (%s)" % err)
    t = G["wandern_tour"]()
    pruef([k["id"] for k in t["kameras"]] == ["kopf", "weit", "gopro-" + GID, "waerme"], "die getrennte Kamera ist nicht dabei")
    pruef(CFG.get("mode") == "hike" and not CFG.get("armed"), "Modus «Wandern / Tour», Schutz aus (ruhig wie Transport)")
    pruef(not G["is_armed"](), "kein Alarm")
    pruef(warte(lambda: G["wandern_tour"]()["gopro"][0].get("karte"), 10), "GoPro nimmt auf ihrer Karte auf (h8_cmd rec_on)")
    pruef([c[2] for c in gp.cmds] == ["rec_on"], "rec_on genau einmal (%s)" % gp.cmds)
    tid = t["id"]; d = G["wandern_dir"](tid)
    time.sleep(3.0)
    # ---- Hand-Marken --------------------------------------------------------------------------------------------------------
    G["LED"]["alarm"] = False
    G["led_button_event"]("ack", "short", "test")
    time.sleep(1.0)
    G["clap_action"](2)
    time.sleep(1.0)
    r = G["qrk_exec"]({"cmd": "W", "p": "", "name": "Gipfelkarte", "id": "ABCDE"}, None)
    pruef(r[0], "QR-Karte «W» setzt eine Marke (%s)" % (r,))
    G["GPSMOD"].update(lat=46.81, lon=9.51, t=time.time(), status="fix")
    pruef(warte(lambda: (G["wandern_tour"]().get("letzter_punkt") or {}).get("quelle") == "gps", 5), "Spurpunkt vom GPS-Modul (ohne Handy)")
    pruef(G["wandern_spur"](46.812, 9.512, 2150.5, 5.0, "handy")[0], "Spurpunkt vom Handy")
    time.sleep(1.5)
    t = G["wandern_tour"]()
    qs = [m["quelle"] for m in t["marken"]]
    pruef(qs == ["knopf", "klatschen", "qr"], "Marken: Taste, Klatschen, QR (%s)" % qs)
    # ---- Speicher ------------------------------------------------------------------------------------------------------------
    CFG.update(wandern_warn_mb=2000, wandern_stop_mb=500)
    G["WD"]["frei_test"] = 1500
    pruef(warte(lambda: G["wandern_tour"]()["speicher"].get("warn"), 5), "Speicher knapp: Warnung")
    pruef(warte(lambda: any("wenig Speicher" in p or "little memory" in p for p in pushes), 3), "Push «wenig Speicher» (%s)" % pushes[-1:])
    G["WD"]["frei_test"] = 300
    pruef(warte(lambda: G["wandern_tour"]()["speicher"].get("voll"), 5), "Speicher voll")
    n_zr = sum(v["bilder"] for v in G["wandern_tour"]()["zeitraffer"].values())
    ok, err, nr_voll = G["wandern_marke"]("handy")
    time.sleep(2.0)
    t = G["wandern_tour"]()
    pruef(ok and not t["ereignisse"][nr_voll]["clips"], "Speicher voll: die Marke steht im Index, aber keine neuen Clips")
    pruef(sum(v["bilder"] for v in t["zeitraffer"].values()) == n_zr, "Speicher voll: keine neuen Zeitraffer-Bilder")
    pruef(G["wandern_start"](["kopf"], "test")[0] is False, "zweite Tour wird abgelehnt")
    G["WD"]["frei_test"] = 50000
    pruef(warte(lambda: not G["wandern_tour"]()["speicher"].get("voll"), 5), "Speicher wieder frei: es geht weiter")
    time.sleep(2.5)
    ok, err, nr_last = G["wandern_ereignis"]("aussicht", "w2-test", "Weitblick")
    time.sleep(3.0)
    # ---- Modus verlassen = Tour beenden --------------------------------------------------------------------------------------
    ok, err = G["mode_set"]("", "test")
    pruef(ok and not G["wandern_tour"]()["laeuft"], "Modus verlassen beendet die Tour")
    pruef(warte(lambda: G["wandern_tour"]()["abschluss"] == "done", 120, 0.3), "Abschluss fertig (Zeitraffer, GoPro-Abschnitte)")
    pruef([c[2] for c in gp.cmds] == ["rec_on", "rec_off"], "GoPro: rec_on, rec_off")
    t = json.load(open(os.path.join(d, "tour.json")))
    pruef(t["format"] == 1 and t["name"] == "Test-Gipfel" and t["ende"] and not t["laeuft"], "tour.json: Kopf-Daten")
    for cid in ("kopf", "weit", "gopro-" + GID, "waerme"):
        zi = t["zeitraffer"][cid]
        jp = glob.glob(os.path.join(d, "zr", cid, "*.jpg"))
        vid = os.path.join(d, zi["video"] or "-")
        pruef(zi["bilder"] >= 5 and len(jp) == zi["bilder"] and os.path.isfile(vid) and dauer(vid) > 0,
              "Zeitraffer %s: %d Bilder, Video %.2f s" % (cid, zi["bilder"], dauer(vid) if os.path.isfile(vid) else -1))
        cl = [c for c in t["clips"] if c["cam"] == cid]
        ds = [round(dauer(os.path.join(d, c["datei"])), 1) for c in cl]
        pruef(len(cl) == 4 and all(2.5 <= x <= 5.5 for x in ds) and all(os.path.isfile(os.path.join(d, c["datei"][:-4] + ".jpg")) for c in cl),
              "Clips %s: 4 × ~4 s (2 s vor + 2 s nach) mit Vorschaubild: %s" % (cid, ds))
    pruef(len(t["ereignisse"]) == 5 and t["ereignisse"][-1]["art"] == "aussicht", "Index: 5 Ereignisse (3 Marken, 1 bei vollem Speicher, 1 von W2)")
    sp = [json.loads(x) for x in open(os.path.join(d, "spur.jsonl"))]
    qn = {p["quelle"] for p in sp}
    pruef("handy" in qn and "gps" in qn and any(p.get("alt") == 2150.5 for p in sp), "Spur: Handy (mit Höhe) und GPS-Modul (%s, %d Punkte)" % (sorted(qn), len(sp)))
    gpe = t["gopro"][0]
    pruef(gpe["karte"] and gpe["holen"] and [f["name"] for f in gpe["dateien"]] == ["GX010002.MP4", "GX020002.MP4"],
          "GoPro: die neue Aufnahme in 2 Kapiteln erkannt, die alte nicht (%s)" % [f["name"] for f in gpe["dateien"]])
    ab = gpe.get("abschnitte") or []
    pruef(len(ab) >= 4 and all(os.path.isfile(os.path.join(d, a["datei"])) for a in ab), "GoPro-Abschnitte der Ereignisse geholt (%d)" % len(ab))
    lens = [round(dauer(os.path.join(d, a["datei"])), 1) for a in ab]
    pruef(all(3.0 <= x <= 5.5 for x in lens), "Abschnitte ~4 s (2 s vor + 2 s nach): %s" % lens)
    pruef(gp.ranges > 0, "ffmpeg liest die Karte mit Range (%d)" % gp.ranges)
    rec_an = gpe["rec_an"]
    ok, rel = G["wandern_gopro_abschnitt"](tid, "gopro-" + GID, rec_an + 4.0, rec_an + 8.5)
    lk = dauer(os.path.join(d, rel)) if ok else -1
    pruef(ok and 3.8 <= lk <= 5.2, "Abschnitt über die Kapitelgrenze (6 s): %.2f s" % lk)
    ok, err = G["wandern_gopro_abschnitt"](tid, "gopro-" + GID, rec_an - 50, rec_an - 40)
    pruef(not ok, "Zeit vor der Aufnahme: klare Meldung (%s)" % err)
    pruef(ende_haken == [tid] and bilder_haken, "Haken für W2: am Ende und pro Bild")
    pruef(G["wandern_touren"]()[0]["id"] == tid, "Liste der Touren")
    # ---- «GoPro hinzufügen» (Besitzer 29.11.2026): WLAN-Name vorausgefüllt, Hinweise in 5 Sprachen ---------------------------------
    STATE["wifi"] = {"connected": True, "ssid": "Heimnetz-Test", "iface": "wlan0"}
    G["_GP_SSID"]["t"] = 0.0
    G["wifi_ip"] = lambda *a: "192.168.1.75"
    n0 = (G["gopro_netze"]() or [{}])[0]
    pruef(G["gopro_lan_ssid"]() == "Heimnetz-Test" and n0.get("ssid") == "Heimnetz-Test" and n0.get("ip") == "192.168.1.75",
          "GoPro: WLAN-Name des eigenen Netzes vorausgefüllt (%s)" % n0)
    for k in ("Requirement: GoPro Labs firmware on the GoPro",
              "Your Wi-Fi that MoveEye is in too (home network or MoveEye hotspot). If the GoPro does not connect: choose a 2.4 GHz network."):
        pruef(G["DE"].get(k) and all(G["TRX"][L].get(k) for L in ("fr", "it", "rm")) and k in G["GOPRO_PAGE"], "GoPro-Hinweis in 5 Sprachen auf der Seite: %s" % k[:40])
    # ---- Fenster (Xvfb) --------------------------------------------------------------------------------------------------------
    try:
        import tkinter as tk
    except ImportError:
        tk = None
    if os.environ.get("DISPLAY") and tk is not None:
        root = tk.Tk(); root.withdraw()
        app = SimpleNamespace(root=root, _status=lambda *a: None)
        top = G["wandern_tk_dialog"](app)
        root.update(); time.sleep(0.3); root.update()
        txt = [w_.cget("text") for w_ in top.winfo_children()[0].winfo_children() if w_.winfo_class() == "TLabel"]
        pruef(any("Kameras" in x or "Kamera" in x for x in txt), "Fenster: Dialog «Wandern / Tour» (%s)" % txt[:1])
        root.destroy()
    else:
        print("  (Fenster übersprungen: kein DISPLAY oder kein tkinter)")
        ausgelassen.melden("Pi-Fenster", "tkinter oder DISPLAY fehlt")
    stop["on"] = True
    time.sleep(0.2); G["CAMS"][:] = []
    print("Innen-Test " + ("OK" if not FEHLER else "FEHLGESCHLAGEN (%d)" % len(FEHLER)), flush=True)
    return 1 if FEHLER else 0


# =============================================================================================== B. Programm + Browser
def starte(datei, cfg, port, tmp, nr):
    logf = open(os.path.join(tmp, "log%d.txt" % nr), "w")
    p = subprocess.Popen([sys.executable, datei, "--headless", "--demo", "--port", str(port), "--bind", "127.0.0.1", "--config", cfg,
                          "--web-password", PASSWORT], stdout=logf, stderr=subprocess.STDOUT, cwd=tmp, env=dict(os.environ, HOME=tmp))
    p.logf = logf
    return p


def stoppe(p):
    p.terminate()
    try:
        p.wait(15)
    except subprocess.TimeoutExpired:
        p.kill()
    p.logf.close()


WEG = """() => { ['g2-ov', 'g2-spot', 'g2-bub', 'gd-card'].forEach(i => { const e = document.getElementById(i); if (e) e.remove(); });
  document.querySelectorAll('.g2m, #fx-card, #news-ov').forEach(e => e.remove()); }"""


def web(datei, bilder):
    with socket.socket() as sk:
        sk.bind(("127.0.0.1", 0)); port = sk.getsockname()[1]
    tmp = tempfile.mkdtemp(prefix="mw_wandern_")
    cfg = os.path.join(tmp, "mw"); os.makedirs(cfg)
    st = {"source": "demo", "sim_on": False, "sim_url": "http://127.0.0.1:9", "sim_auto": False, "sim_autostart": False, "sim_autostart_v2": False,
          "sim_autoupd": False, "update_url": "", "lang": "de", "desktop_notice": False, "setup_done": True, "https_extra": False, "arm_delay": 0,
          "record_dir": os.path.join(tmp, "rec"), "wandern_zr_s": 1.0, "ui_simple": False, "wh_live": False}
    with open(os.path.join(cfg, "motionwatch_settings.json"), "w") as f:
        json.dump({"cfg": st}, f)
    base = "http://127.0.0.1:%d" % port
    op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    hdr = {"Authorization": "Basic " + base64.b64encode(("admin:" + PASSWORT).encode()).decode(), "Content-Type": "application/json"}

    def req(path, d=None):
        r = urllib.request.Request(base + path, data=None if d is None else json.dumps(d).encode(), headers=hdr, method="GET" if d is None else "POST")
        try:
            with op.open(r, timeout=20) as f:
                return f.status, json.loads(f.read().decode() or "{}")
        except urllib.error.HTTPError as e:
            try:
                return e.code, json.loads(e.read().decode() or "{}")
            except ValueError:
                return e.code, {}

    p = starte(datei, cfg, port, tmp, 1)
    try:
        pruef(warte(lambda: req("/api/wandern")[0] == 200, 240, 1.0), "MoveEye (Demo) läuft, /api/wandern antwortet")
        pruef(warte(lambda: any(k["id"] == "kopf" and k["ok"] for k in req("/api/wandern")[1].get("kams") or []), 60, 1.0), "Kopfkamera (Demo) verbunden")
        time.sleep(6.0)                                  # the demo arms itself 3 s after the start (640) - only then switch
        c, j = req("/api/mode", {"mode": "hike", "lang": "de"})
        pruef(c == 200 and j["mode"]["id"] == "hike", "Modus «hike» über /api/mode")
        time.sleep(3.0)
        c, j2 = req("/api/state?lang=de")
        pruef((j2.get("state") or {}).get("arm_state") == "disarmed", "Modus «hike»: Schutz aus, kein Alarm (%s)" % (j2.get("state") or {}).get("arm_state"))
        ids = [x["id"] for x in j["mode"]["list"]]
        pruef("hike" in ids and next(x for x in j["mode"]["list"] if x["id"] == "hike").get("after"), "Kachel «Wandern / Tour» hinter «Eigene Einstellungen»")
        from playwright.sync_api import sync_playwright
        errs = []
        with sync_playwright() as pw:
            br = pw.chromium.launch()
            for nm, vp, dpr in (("handy", {"width": 390, "height": 844}, 2), ("pc", {"width": 1280, "height": 900}, 1)):
                ctx = br.new_context(viewport=vp, device_scale_factor=dpr, http_credentials={"username": "admin", "password": PASSWORT},
                                     geolocation={"latitude": 46.6, "longitude": 8.1, "accuracy": 8}, permissions=["geolocation"], locale="de-CH")
                ctx.add_init_script("try{localStorage.setItem('mw-lang','de');localStorage.setItem('mw-theme','dark')}catch(e){}")
                pg = ctx.new_page()
                pg.on("pageerror", lambda e, nm=nm: errs.append("%s: %s" % (nm, e)))
                pg.on("dialog", lambda dlg: dlg.accept())
                pg.goto(base + "/protect", wait_until="domcontentloaded")
                ok = warte(lambda: pg.evaluate("() => [...document.querySelectorAll('#mode-grid button')].map(b => b.dataset.m).join(',')").endswith(",hike"), 20, 0.3)
                order = pg.evaluate("() => [...document.querySelectorAll('#mode-grid button')].map(b => b.dataset.m)")
                pruef(ok and order[-2:] == ["", "hike"], "%s: Kacheln %s – «Wandern» nach «Eigene Einstellungen»" % (nm, order))
                pruef(warte(lambda: pg.evaluate("() => !!document.querySelector('#mode-wandern')"), 10, 0.3), "%s: Knopf «Tour starten» beim Modus" % nm)
                lab = pg.evaluate("() => (document.querySelector('#mode-grid button[data-m=hike]') || {}).textContent || ''")
                pruef("Wandern / Tour" in lab, "%s: Kachel auf Deutsch («%s»)" % (nm, lab))
                c, j2 = req("/api/state?lang=de")
                pruef((j2.get("state") or {}).get("arm_state") == "disarmed", "%s: nach dem Laden der Seite weiter Schutz aus (%s)" % (nm, (j2.get("state") or {}).get("arm_state")))
                if bilder:
                    try:
                        pg.locator("#mode-grid").scroll_into_view_if_needed(timeout=5000)
                    except Exception:
                        pass
                    pg.evaluate(WEG); pg.screenshot(path=os.path.join(bilder, "wandern_kachel_%s.png" % nm))
                pg.goto(base + "/wandern", wait_until="domcontentloaded")
                pruef(warte(lambda: pg.locator("#wd-start").count() == 1, 20, 0.3), "%s: Seite /wandern mit «Tour starten»" % nm)
                if bilder:
                    pg.evaluate(WEG); pg.screenshot(path=os.path.join(bilder, "wandern_start_%s.png" % nm), full_page=True)
                pg.evaluate(WEG); pg.click("#wd-start")
                pruef(warte(lambda: pg.locator("#wd-mark").count() == 1, 20, 0.3), "%s: Tour läuft (Knopf «Marke setzen»)" % nm)
                pruef(warte(lambda: (req("/api/wandern")[1].get("tour") or {}).get("spur_quelle") == "phone", 25, 0.5), "%s: Spur vom Handy-GPS" % nm)
                pg.evaluate(WEG); pg.click("#wd-mark")
                pruef(warte(lambda: (req("/api/wandern")[1].get("tour") or {}).get("marken") == 1, 10, 0.3), "%s: Marke vom Handy" % nm)
                time.sleep(2.5)
                if bilder:
                    pg.evaluate(WEG); pg.screenshot(path=os.path.join(bilder, "wandern_laeuft_%s.png" % nm), full_page=True)
                pg.evaluate(WEG); pg.click("#wd-end")
                pruef(warte(lambda: (req("/api/wandern")[1].get("tour") or {}).get("abschluss") == "done", 60, 0.5), "%s: Tour beendet und fertig" % nm)
                t = req("/api/wandern")[1]
                pruef(t["touren"] and t["touren"][0]["videos"], "%s: Zeitraffer-Video in der Liste" % nm)
                v = t["touren"][0]["videos"][0]["datei"]
                r = urllib.request.Request(base + "/wandern/datei/%s/%s" % (t["touren"][0]["id"], v), headers=hdr)
                with op.open(r, timeout=20) as f:
                    pruef(f.status == 200 and len(f.read()) > 1000, "%s: Video über /wandern/datei/… abrufbar" % nm)
                c, _j = req("/wandern/datei/%s/../../motionwatch_settings.json" % t["touren"][0]["id"])
                pruef(c == 404, "%s: kein Weg aus dem Tour-Ordner hinaus (%d)" % (nm, c))
                time.sleep(1.2)                            # the next tour id is a new second
                ctx.close()
            br.close()
        pruef(not errs, "keine JS-Fehler (%s)" % errs[:3])
        c, j = req("/api/wandern", {"action": "marke", "lang": "de"})
        pruef(c == 400 and "keine Tour" in (j.get("error") or ""), "Marke ohne Tour: «keine Tour läuft» (%s)" % j.get("error"))
    finally:
        stoppe(p)
        log = "".join(open(os.path.join(tmp, f), errors="replace").read() for f in os.listdir(tmp) if f.startswith("log"))
        if "Traceback" in log:
            i = log.find("Traceback")
            print(log[i:i + 2500])
            pruef("wandern" not in log[i:i + 2500].lower(), "kein Traceback aus dem Teil Wandern im Protokoll")
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei"); ap.add_argument("--bilder"); ap.add_argument("--nur", choices=("innen", "web")); ap.add_argument("--innen", action="store_true")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or neueste())
    if a.innen:
        rc = innen(datei)
        ausgelassen.schluss()                                # os._exit below: no normal end of Python
        sys.stdout.flush(); sys.stderr.flush()
        os._exit(rc)                                         # the camera threads of MoveEye still run: a normal end of Python sometimes aborts in OpenCV («terminate called …») after «OK»
    if shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None:
        print("ffmpeg / ffprobe fehlen"); return 1
    if a.bilder:
        os.makedirs(a.bilder, exist_ok=True)
    if a.nur != "web":
        print("A. im Prozess (nachgestellte Kameras + GoPro)", flush=True)
        home = tempfile.mkdtemp(prefix="mw_wandern_innen_")
        env = dict(os.environ, HOME=home)
        xv = None
        if not env.get("DISPLAY") and shutil.which("Xvfb"):
            n = 90 + os.getpid() % 50
            xv = subprocess.Popen(["Xvfb", ":%d" % n, "-screen", "0", "1024x768x24"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            time.sleep(1.0); env["DISPLAY"] = ":%d" % n
        try:
            rc = subprocess.run([sys.executable, os.path.abspath(__file__), "--innen", "--datei", datei], env=env, timeout=900).returncode
        finally:
            if xv is not None:
                xv.terminate()
            shutil.rmtree(home, ignore_errors=True)
        if rc:
            FEHLER.append("Innen-Test")
    if a.nur != "innen":
        print("B. Programm (Demo) + Browser", flush=True)
        web(datei, a.bilder)
    print("\nWandern / Tour: " + ("OK" if not FEHLER else "FEHLGESCHLAGEN: " + "; ".join(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
