#!/usr/bin/env python3
"""Test «Netzwerk-Kamera löschen = überall weg» (Teil 639zzzzzzzzzzzzzn, Besitzer 20.12.2026).

Startet MoveEye ohne Fenster (Demo) mit echten Prozessen und prüft über die Web-Schnittstelle und die Einstellungsdatei:

  1. Einmalig: eine Einstellungsdatei einer älteren Version (ohne Marke «ipcam_wipe_515_done») mit 2 Netzwerk-Kameras und
     Verweisen (extra_cams, extra_cams_off, cam_paused, cam_names, cam_turn, sim_prev_cams, kopf_ov, source) - nach dem Start
     sind alle weg, Quelle «auto», Marke gesetzt, Protokoll «network cameras removed once (2)» ohne Adressen.
  2. Danach neu eingerichtete Netzwerk-Kameras (wie Einstellungen › Kameras: /api/source add + /api/cams add) bleiben nach einem
     Neustart (die Migration läuft nur einmal).
  3. Löschen über den ✕ der Karte (/api/cams remove, 440 cams_remove): weg aus ip_sources, extra_cams, Namen, Pause - und aus
     «Alle Kameras» der Kamerawahl (639zzi, /api/cams kw).
  4. Löschen über «Netzwerk-Kamera entfernen» (/api/source remove, 210 source_remove): auch aus extra_cams; war sie die
     Hauptkamera, wird die Quelle «auto».

  python3 werkzeuge/netzkamera_loeschen_test.py [--datei X.py]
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
PASSWORT = "Netzkam-" + base64.b16encode(os.urandom(5)).decode().lower()


def main():
    ap = argparse.ArgumentParser(description="Netzwerk-Kamera löschen")
    ap.add_argument("--datei", default="")
    ap.add_argument("--port", type=int, default=5149)
    a = ap.parse_args()
    datei = os.path.abspath(a.datei) if a.datei else sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                              key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1]
    with socket.socket() as sk:
        try:
            sk.bind(("127.0.0.1", a.port))
        except OSError:
            sk.bind(("127.0.0.1", 0)); a.port = sk.getsockname()[1]
    tmp = tempfile.mkdtemp(prefix="mw_netzkam_")
    cfg = os.path.join(tmp, "mw"); os.makedirs(cfg)
    sfile = os.path.join(cfg, "motionwatch_settings.json")
    st = {"source": "url:aa000001", "kopf_ov": "url:bb000002", "thermal_source": "", "thermal_on": False,
          "ip_sources": [{"id": "aa000001", "name": "Tor", "url": "rtsp://192.0.2.10:554/a"},
                         {"id": "bb000002", "name": "Weg", "url": "rtsp://192.0.2.11:554/b"}],
          "extra_cams": ["url:bb000002", "url:cc000003"], "extra_cams_off": ["url:bb000002"], "cam_paused": ["url:cc000003"],
          "cam_names": {"url:bb000002": "Weg 2"}, "cam_turn": {"url:bb000002": {"rot": "90"}},
          "sim_prev_cams": {"cams": ["url:bb000002"], "off": []},
          "sim_on": False, "sim_url": "http://127.0.0.1:9", "sim_auto": False, "sim_autostart": False, "sim_autostart_v2": False,
          "sim_autoupd": False, "update_url": "", "lang": "de", "desktop_notice": False, "setup_done": True, "https_extra": False}
    with open(sfile, "w") as f:
        json.dump({"cfg": st}, f)
    base = "http://127.0.0.1:%d" % a.port
    auth = urllib.request.HTTPPasswordMgrWithDefaultRealm()
    auth.add_password(None, base, "admin", PASSWORT)
    op = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPBasicAuthHandler(auth))
    fehler = []
    proc = {"p": None, "log": None}

    def pruef(ok, text):
        print(("  ok    " if ok else "  FEHLER ") + text, flush=True)
        if not ok:
            fehler.append(text)

    def get(path):
        return json.loads(op.open(base + path, timeout=20).read().decode())

    def post(path, d):
        try:
            return json.loads(op.open(urllib.request.Request(base + path, data=json.dumps(d).encode(), method="POST",
                                                             headers={"Content-Type": "application/json"}), timeout=30).read().decode())
        except urllib.error.HTTPError as e:
            return json.loads(e.read().decode() or "{}")

    def start():
        proc["log"] = open(os.path.join(tmp, "log.txt"), "a")
        proc["p"] = subprocess.Popen([sys.executable, datei, "--headless", "--demo", "--port", str(a.port), "--bind", "127.0.0.1",
                                      "--config", cfg, "--web-password", PASSWORT], stdout=proc["log"], stderr=subprocess.STDOUT, cwd=tmp)
        for _i in range(240):
            if proc["p"].poll() is not None:
                sys.exit("MoveEye hat sich beendet:\n" + open(os.path.join(tmp, "log.txt"), errors="replace").read()[-3000:])
            try:
                get("/api/sources"); return
            except Exception:
                time.sleep(1)
        sys.exit("MoveEye startet nicht")

    def stop():
        proc["p"].terminate()
        try:
            proc["p"].wait(20)
        except subprocess.TimeoutExpired:
            proc["p"].kill()
        proc["log"].close()

    def datei_cfg(warte=None):                             # the settings on the card (saved at most every 15 s)
        t_ = time.time() + 25
        while True:
            try:
                c = json.load(open(sfile))["cfg"]
            except Exception:
                c = {}
            if not warte or warte(c) or time.time() > t_:
                return c
            time.sleep(0.5)

    def kw_keys():
        cams = get("/api/cams")["cams"]
        return [x["k"] for x in (cams[0].get("kw") or [])]

    def ids():
        return [i["id"] for i in get("/api/sources")["items"] if i["kind"] == "url"]

    try:
        # ---- 1. once: an older settings file loses every network camera ----
        start()
        c = datei_cfg(lambda c: c.get("ipcam_wipe_515_done") is True)
        pruef(c.get("ipcam_wipe_515_done") is True and c.get("ip_sources") == [], "einmalig: Marke gesetzt, ip_sources leer (%s)" % c.get("ip_sources"))
        rest = {k: c.get(k) for k in ("extra_cams", "extra_cams_off", "cam_paused", "cam_names", "cam_turn", "sim_prev_cams", "kopf_ov", "source")}
        pruef("url:" not in json.dumps(rest) and c.get("source") in ("auto", "demo"), "einmalig: kein Verweis auf eine Netzwerk-Kamera mehr, Quelle auto (--demo: demo) (%s)" % rest)
        pruef(ids() == [] and not [k for k in kw_keys() if k.startswith("url:")], "einmalig: keine Netzwerk-Kamera in der Liste und in «Alle Kameras»")
        lg = "\n".join(str(x) for x in get("/api/log?limit=2000&q=network")["lines"])
        pruef("network cameras removed once (2)" in lg, "Protokoll: «network cameras removed once (2)»")
        pruef("192.0.2" not in lg and "rtsp" not in lg, "Protokoll ohne Adressen")
        # ---- 2. a new camera stays after a restart ----
        r = post("/api/source", {"action": "add", "name": "Neu", "url": "rtsp://192.0.2.20:554/n", "select": False})
        pruef(r.get("ok"), "neue Netzwerk-Kamera eingerichtet (%s)" % r.get("error"))
        nid = r.get("id", "")
        r2 = post("/api/cams", {"action": "add", "id": nid})
        pruef(r2.get("ok"), "neue Kamera als Zusatzkamera (%s)" % r2.get("error"))
        datei_cfg(lambda c: nid in (c.get("extra_cams") or []))
        stop(); start()
        c = datei_cfg()
        pruef([x["id"] for x in c.get("ip_sources") or []] == [nid[4:]] and nid in (c.get("extra_cams") or []),
              "zweiter Start: neue Kamera bleibt (%s, %s)" % (c.get("ip_sources"), c.get("extra_cams")))
        pruef(nid in ids() and nid in kw_keys(), "zweiter Start: in der Kamera-Liste")
        # ---- 3. ✕ on the card (/api/cams remove) = gone everywhere ----
        r = post("/api/campause", {"spec": nid, "name": "Neu umbenannt"})    # own name (cam_names) and paused (cam_paused)
        r2 = post("/api/campause", {"spec": nid, "pause": True})
        c = datei_cfg(lambda c: nid in (c.get("cam_names") or {}) and nid in (c.get("cam_paused") or []))
        pruef(r.get("ok") and r2.get("ok") and nid in (c.get("cam_names") or {}) and nid in (c.get("cam_paused") or []),
              "Name und Pause gesetzt (%s / %s)" % (r.get("error"), r2.get("error")))
        r = post("/api/cams", {"action": "remove", "id": nid})
        pruef(r.get("ok"), "✕ auf der Karte: ok (%s)" % r.get("error"))
        pruef(nid not in ids(), "✕ auf der Karte: nicht mehr in den Quellen")
        pruef(nid not in kw_keys(), "✕ auf der Karte: nicht mehr in «Alle Kameras» (%s)" % kw_keys())
        c = datei_cfg(lambda c: not c.get("ip_sources"))
        pruef(not c.get("ip_sources") and nid not in json.dumps({k: c.get(k) for k in ("extra_cams", "extra_cams_off", "cam_paused", "cam_names")}),
              "✕ auf der Karte: aus allen Listen in der Datei")
        # ---- 4. «remove network camera» (/api/source remove) = also the extra camera; the main camera -> auto ----
        r = post("/api/source", {"action": "add", "name": "Zwei", "url": "rtsp://192.0.2.21:554/z", "select": True})
        zid = r.get("id", "")
        r = post("/api/source", {"action": "add", "name": "Drei", "url": "rtsp://192.0.2.22:554/d", "select": False})
        did = r.get("id", "")
        post("/api/cams", {"action": "add", "id": did})
        datei_cfg(lambda c: did in (c.get("extra_cams") or []))
        r = post("/api/source", {"action": "remove", "id": did[4:]})
        pruef(r.get("ok"), "Netzwerk-Kamera entfernen: ok (%s)" % r.get("error"))
        cams = [x.get("id") for x in get("/api/cams")["cams"][1:]]
        pruef(did not in cams and did not in kw_keys(), "Netzwerk-Kamera entfernen: keine Zusatzkamera mehr, nicht in «Alle Kameras» (%s)" % cams)
        r = post("/api/source", {"action": "remove", "id": zid[4:]})
        c = datei_cfg(lambda c: not c.get("ip_sources"))
        pruef(r.get("ok") and not c.get("ip_sources") and c.get("source") == "auto" and did not in (c.get("extra_cams") or []),
              "Hauptkamera entfernt: Quelle auto, Datei sauber (%s, %s)" % (c.get("source"), c.get("extra_cams")))
        if proc["p"].poll() is not None:
            fehler.append("MoveEye ist während des Tests abgestürzt")
    finally:
        if proc["p"] and proc["p"].poll() is None:
            stop()
        log = open(os.path.join(tmp, "log.txt"), errors="replace").read()
        if "Traceback (most recent call last)" in log:
            print(log[-3000:])
        shutil.rmtree(tmp, ignore_errors=True)
    print("Netzwerk-Kamera-löschen-Test " + ("OK" if not fehler else "FEHLGESCHLAGEN (%d)" % len(fehler)))
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main())
