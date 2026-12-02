#!/usr/bin/env python3
"""Test «🔄 Homepage (Host)» (Teil 639zzzzw_hp_selbst): die MoveEye beim Host schreibt signierte Pakete selbst in den
Homepage-Ordner – gegen lokale Server, nie gegen GitHub oder den echten Webspace.

Ein falsches GitHub auf 127.0.0.1 (versions.json mit ETag / 304, Dateien im «Repository», Release-Assets
/releases/download/<tag>/<name>) und ein Test-Schlüssel (erzeugt, nie der echte; UPDATE_PUBKEY nur im Test-Namensraum ersetzt).
Geprüft:
  A) gute Signatur: MoveEye (Programm + Zusatz-ZIP), Simulator Windows / Linux / Pi, Sim/ Roboter/ Grossvater/ ausgepackt,
     Kartenpakete mit den Pins der geladenen MoveEye-Datei; Pakete/stand.json + versions.json; keine Teil-Dateien übrig;
     zweite Prüfung mit 304: nichts geladen
  B) falsche SHA (Datei auf dem Server verändert) -> abgelehnt, die alte Version bleibt
  C) alte Nummer (richtig signiert, aber älter als geschrieben) -> nicht benutzt
  D) falsche Adresse (Anhang-URL zeigt anderswohin) / falsche Signatur / unsignierter Eintrag -> nie benutzt, nie angefragt
  E) fehlende Schreibrechte (Ordner ist eine Datei; ohne root auch chmod 0500) -> nichts geschrieben, klare Meldung, kein Absturz
  F) Pi-Weg dazwischen: gleiche Bytes = keine Änderung; ältere Bytes in Sim/ -> die neuste signierte Version wieder hergestellt,
     höchstens einmal in 24 h; Löschen (ab Werk an) nur eigene ältere MoveEye-Dateien, aus = nichts gelöscht;
     Webspace voll = Meldung, nichts geschrieben, 1 Push (bestehender Weg feedback_send) höchstens in 24 h
  G) Host-Sperren: nur der Faden «hp-selbst» darf im Homepage-Ordner schreiben und zu GitHub
  H) Seite + API: nur der Admin, «Jetzt prüfen» höchstens einmal pro Minute, Texte in 5 Sprachen, JS der Seite (node --check)

  python3 werkzeuge/hp_selbst_test.py [--datei webcam_bewegung_X_Y_Z.py]
"""
import argparse
import base64
import glob
import hashlib
import http.server
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import zipfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
FEHLER = []
N = {"ok": 0}


def ok(cond, what):
    if cond:
        N["ok"] += 1
    else:
        FEHLER.append(what)
        print("  ✗ " + what, flush=True)


def neueste():
    return sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                  key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1]


class GH:
    """falsches GitHub: files[path] = bytes; ETag für versions.json; hits = angefragte Pfade"""

    def __init__(self):
        self.files, self.tamper, self.hits = {}, set(), []
        me = self

        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_GET(self):
                path = self.path.split("?")[0]
                me.hits.append(path)
                data = me.files.get(path)
                if data is None:
                    self.send_response(404); self.end_headers(); return
                if path in me.tamper:
                    data = data[:-1] + bytes([data[-1] ^ 1])
                et = '"%s"' % hashlib.sha1(data).hexdigest()[:16]
                if path.endswith("versions.json") and self.headers.get("If-None-Match") == et:
                    self.send_response(304); self.end_headers(); return
                self.send_response(200)
                self.send_header("Content-Length", str(len(data)))
                self.send_header("ETag", et)
                self.end_headers()
                self.wfile.write(data)
        self.httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.url = "http://127.0.0.1:%d/" % self.httpd.server_address[1]
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()


def lade(datei, home):
    os.environ["MOTIONWATCH_HOME"] = home
    ns = {"__name__": "mw_hs_test", "__file__": os.path.abspath(datei)}
    exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
    ns["DATA_DIR"] = home
    return ns


def web_zip(tag):
    """ein kleines Web-Paket wie sim_web_paket.py (Namen mit einem Punkt, index.js lädt index_audio_worklet.js)"""
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("index.html", "<html>%s</html>" % tag)
        z.writestr("index.js", "function locate(p){return `${loadPath}_audio_worklet.js`;} // " + tag)
        z.writestr("index.wasm", b"\0asm" + tag.encode() + os.urandom(2000))
        z.writestr("index.pck", os.urandom(5000))
        z.writestr("index_audio_worklet.js", "class W{} // " + tag)
    return b.getvalue()


class Welt:
    """baut die Dateien und eine signierte versions.json für den falschen Server"""

    def __init__(self, ns, gh, seed):
        self.ns, self.gh, self.seed = ns, gh, seed
        self.sign = ns["_ED"][1] if ns["_ED"] else ns["_ed25519_impl"]()[1]

    def sig(self, v, f, sha, seed=None):
        return self.sign(seed or self.seed, self.ns["_sig_msg"](v, f, sha)).hex()

    def put(self, path, data):
        self.gh.files["/" + path] = data
        return hashlib.sha256(data).hexdigest()

    def programm(self, ver, osm):
        sfx = ver.replace(".", "_")
        zd = b"PK-daten-" + ver.encode() + os.urandom(3000)
        zsha = hashlib.sha256(zd).hexdigest()
        tags = {k: k + "-1" for k in osm}
        files = {k: {"name": v[0], "size": len(v[1]), "sha256": hashlib.sha256(v[1]).hexdigest(), "unpacked": 1, "datum": "2026-11-29"}
                 for k, v in osm.items()}
        for k, v in osm.items():
            self.put("rel/" + tags[k] + "/" + v[0], v[1])
        txt = ('APP_VERSION = "%s"\nZD_FILE = "moveeye_daten_%s.zip"\nZD_SHA256 = "%s"\nOP_TAGS = %s\nOP_FILES = {\n%s\n}\n# %s\n'
               % (ver, sfx, zsha, json.dumps(tags), "\n".join("\t%s: %s," % (json.dumps(k), json.dumps(v)) for k, v in files.items()),
                  "x" * 20000))
        prog = txt.encode()
        psha = self.put("main/webcam_bewegung_%s.py" % sfx, prog)
        self.put("main/moveeye_daten_%s.zip" % sfx, zd)
        return {"version": ver, "file": "webcam_bewegung_%s.py" % sfx, "url": "", "sha256": psha, "size": len(prog),
                "sig": self.sig(ver, "webcam_bewegung_%s.py" % sfx, psha),
                "data": {"file": "moveeye_daten_%s.zip" % sfx, "url": "", "sha256": zsha, "size": len(zd),
                         "sig": self.sig(ver, "moveeye_daten_%s.zip" % sfx, zsha)}}

    def anhang(self, key, ver, data, url=None, seed=None):
        name = self.ns["SIM3D_ANHANG"][key][1]
        sha = self.put("rel/sim-%s/%s" % (ver, name), data)
        f = self.ns["SIM3D_ANHANG"][key][0]
        return {"ver": ver, "file": f, "size": len(data), "sha256": sha, "url": url or self.gh.url + "rel/sim-%s/%s" % (ver, name),
                "sig": self.sig(ver, f, sha, seed)}

    def liste(self, versions, sim):
        raw = json.dumps({"app": "Motion Watch", "generated": time.strftime("%Y-%m-%d %H:%M:%S"), "versions": versions,
                          "sim": sim}, indent=1).encode()
        self.gh.files["/main/versions.json"] = raw
        return raw


def main():
    ap = argparse.ArgumentParser(description="Homepage (Host) gegen lokale Server")
    ap.add_argument("--datei", default="")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei) if a.datei else neueste()
    tmp = tempfile.mkdtemp(prefix="mw_hs_")
    try:
        lauf(datei, tmp)
    finally:
        os.environ.pop("MW_HP_ORDNER", None)
        for dp, dn, _fn in os.walk(tmp):
            for d in dn:
                try:
                    os.chmod(os.path.join(dp, d), 0o700)
                except OSError:
                    pass
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"Homepage-Host-Test: {N['ok']} ok, {len(FEHLER)} Fehler")
    return 1 if FEHLER else 0


def lauf(datei, tmp):
    home = os.path.join(tmp, "daten")
    hp = os.path.join(tmp, "homepage")
    os.makedirs(home)
    os.makedirs(hp)
    ns = lade(datei, home)
    logs = []
    ns["log_event"] = lambda k, t: logs.append(t)
    ok("hs_run" in ns and "hp_selbst_selftest" in ns, "Teil geladen (ZIP-Literal HS_PY)")
    ok(bool(ns["hp_selbst_selftest"]()), "Selbsttest 639zzzzw_hp_selbst")
    gh = GH()
    impl = ns["_ed25519_impl"]()
    ns["_ED"][:] = list(impl)
    seed = os.urandom(32)
    ns["UPDATE_PUBKEY"] = impl[0](seed).hex()               # nur im Test-Namensraum
    ns.update(HS_TEST_HTTP=True, HS_QUELLE=gh.url + "main/", SIM3D_ANHANG_BASE=gh.url + "rel/", HS_FREE_MIN=1)
    ns["SIM3D_PI_URL_RE"] = re.compile(r"^" + re.escape(gh.url) + r"rel/sim-\d{1,3}\.\d{1,3}\.\d{1,3}/MoveEyeSim3D_Pi\.zip$")
    ns["OP_BASE"]["url"] = gh.url + "rel/"
    ns["HOST"]["on"] = True                                   # Host-Modus ohne die Sperren im Testprozess (die prüft G)
    os.makedirs(os.path.join(tmp, "leer", "a", "b", "c"))
    ns["HS_SCAN_FROM"] = os.path.join(tmp, "leer", "a", "b", "c")   # die Suche (ohne MW_HP_ORDNER) nur in einem leeren Baum (hp_ordner_test.py)
    w = Welt(ns, gh, seed)
    os.environ["MW_HP_ORDNER"] = hp

    print("A) gute Signatur", flush=True)
    osm = {"trinkwasser": ("trinkwasser-ch-1.zip", b"PK-tw1" + os.urandom(800)), "draussen": ("draussen-ch-1.zip", b"PK-dr1" + os.urandom(900))}
    mw1 = w.programm("9.1.0", osm)
    win_alt = b"PK-win-alt" + os.urandom(1000)
    wsha = w.put("main/simulator3d/MotionWatch3D_Simulator.zip", win_alt)
    lin = b"PK-linux" + os.urandom(1000)
    pi = b"PK-pi" + os.urandom(1000)
    pisha = w.put("rel/sim-3.90.0/MoveEyeSim3D_Pi.zip", pi)
    sim = {"ver": "3.90.0", "win": {"ver": "3.67.2", "file": "simulator3d/MotionWatch3D_Simulator.zip", "size": len(win_alt), "sha256": wsha,
                                    "sig": w.sig("3.67.2", "simulator3d/MotionWatch3D_Simulator.zip", wsha)},
           "pi": {"ver": "3.90.0", "file": "simulator3d/MoveEyeSim3D_Pi.zip", "size": len(pi), "sha256": pisha,
                  "url": gh.url + "rel/sim-3.90.0/MoveEyeSim3D_Pi.zip", "sig": w.sig("3.90.0", "simulator3d/MoveEyeSim3D_Pi.zip", pisha)},
           "anhang": {"ver": "3.90.0", "win": w.anhang("win", "3.90.0", b"PK-win-neu" + os.urandom(1200)),
                      "linux": w.anhang("linux", "3.90.0", lin), "web": w.anhang("web", "3.90.0", web_zip("web-3.90")),
                      "roboter": w.anhang("roboter", "3.90.0", web_zip("rob-3.90")), "grossvater": w.anhang("grossvater", "3.90.0", web_zip("gv-3.90"))}}
    bridge = dict(w.programm("3.0.2", {}), bridge=True)
    raw1 = w.liste([mw1, bridge], sim)
    st = ns["hs_run"]()
    notes = st.get("notes") or {}
    ok(st.get("err") is None, f"ohne Fehler ({st.get('err')}, {notes})")
    ok(all((notes.get(k) or [""])[0] == "updated" for k in ns["HS_SLOTS"]), f"jedes Paket geschrieben: {notes}")
    pk = os.path.join(hp, "Pakete")
    rd = lambda *p: open(os.path.join(hp, *p), "rb").read()
    ok(rd("Pakete", "webcam_bewegung_9_1_0.py") == gh.files["/main/webcam_bewegung_9_1_0.py"]
       and rd("Pakete", "moveeye_daten_9_1_0.zip") == gh.files["/main/moveeye_daten_9_1_0.zip"], "MoveEye: Programm + Zusatz-ZIP")
    ok(not os.path.exists(os.path.join(pk, "webcam_bewegung_3_0_2.py")), "die Brücke kommt nicht auf die Homepage")
    ok(rd("Pakete", "MotionWatch3D_Simulator.zip") == gh.files["/rel/sim-3.90.0/MotionWatch3D_Simulator.zip"],
       "Windows: der neuere Anhang gewinnt gegen das eingefrorene Feld")
    ok(rd("Pakete", "MoveEyeSim3D_Linux.zip") == lin and rd("Pakete", "MoveEyeSim3D_Pi.zip") == pi, "Linux + Pi")
    for sub, key in (("Sim", "web"), ("Roboter", "roboter"), ("Grossvater", "grossvater")):
        with zipfile.ZipFile(io.BytesIO(gh.files["/rel/sim-3.90.0/" + ns["SIM3D_ANHANG"][key][1]])) as z:
            ok(all(rd(sub, n) == z.read(n) for n in z.namelist()), f"{sub}/ ausgepackt wie das Paket")
    ok(rd("Pakete", "trinkwasser-ch-1.zip") == osm["trinkwasser"][1] and rd("Pakete", "draussen-ch-1.zip") == osm["draussen"][1],
       "Kartenpakete mit den Pins der geladenen MoveEye-Datei")
    stand = json.loads(rd("Pakete", "stand.json"))
    ok({x["slot"] for x in stand["items"]} == set(ns["HS_SLOTS"]) and rd("Pakete", "versions.json") == raw1, "stand.json + Kopie der Liste")
    ok(not [f for _d, _n, fs in os.walk(hp) for f in fs if f.endswith((".hs-part", ".tmp"))], "keine Teil- / Probe-Dateien übrig")
    stt = ns["hs_status"]()
    ok(stt["t_check"] and stt["t_update"] and stt["dir_ok"] and stt["dir_name"] == "homepage" and hp not in json.dumps(stt),
       "Status: zuletzt geprüft / aktualisiert, nur der Ordnername")
    n0 = len(gh.hits)
    st = ns["hs_run"]()
    ok(gh.hits[n0:] == ["/main/versions.json"] and all((st["notes"][k] or [""])[0] == "up to date" for k in ns["HS_SLOTS"]),
       f"zweite Prüfung: nur versions.json (304), nichts geladen ({gh.hits[n0:]})")

    print("B) falsche SHA", flush=True)
    mw2 = w.programm("9.2.0", osm)
    w.liste([mw2, mw1], sim)
    gh.tamper.add("/main/webcam_bewegung_9_2_0.py")
    st = ns["hs_run"]()
    ok(st["notes"]["mw"][0] == "checksum wrong" and os.path.isfile(os.path.join(pk, "webcam_bewegung_9_1_0.py"))
       and not os.path.exists(os.path.join(pk, "webcam_bewegung_9_2_0.py")) and st["err"] and st["err"][1] == "1",
       f"veränderte Datei abgelehnt, 9.1.0 bleibt ({st['notes']['mw']}, {st['err']})")
    gh.tamper.clear()
    gh.tamper.add("/main/moveeye_daten_9_2_0.zip")
    st = ns["hs_run"]()
    ok(st["notes"]["mw"][0] == "checksum wrong" and not os.path.exists(os.path.join(pk, "webcam_bewegung_9_2_0.py")),
       "veränderte Zusatz-ZIP: auch das Programm wird nicht benutzt")
    gh.tamper.clear()
    st = ns["hs_run"]()
    ok(st["notes"]["mw"][0] == "updated" and os.path.isfile(os.path.join(pk, "webcam_bewegung_9_2_0.py"))
       and not os.path.exists(os.path.join(pk, "webcam_bewegung_9_1_0.py")) and not os.path.exists(os.path.join(pk, "moveeye_daten_9_1_0.zip")),
       "danach richtig: 9.2.0; Schalter «löschen» ab Werk an: die eigene 9.1.0 weg, eine Fassung bleibt")

    print("C) alte Nummer", flush=True)
    sim_alt = json.loads(json.dumps(sim))
    sim_alt["anhang"]["linux"] = w.anhang("linux", "3.89.0", b"PK-linux-alt" + os.urandom(500))
    w.liste([mw1], sim_alt)                                    # 9.2.0 fehlt in der Liste, 9.1.0 ist älter
    st = ns["hs_run"](force=True)
    ok(st["notes"]["mw"][0].startswith("older") and st["notes"]["linux"][0].startswith("older")
       and os.path.isfile(os.path.join(pk, "webcam_bewegung_9_2_0.py")) and rd("Pakete", "MoveEyeSim3D_Linux.zip") == lin,
       f"richtig signiert, aber älter: nicht benutzt ({st['notes']['mw']}, {st['notes']['linux']})")

    print("D) falsche Adresse / Signatur", flush=True)
    sim_d = json.loads(json.dumps(sim))
    ev = b"PK-evil" + os.urandom(500)
    w.put("evil/sim-3.91.0/MoveEyeSim3D_Linux.zip", ev)
    e = w.anhang("linux", "3.91.0", ev, url=gh.url + "evil/sim-3.91.0/MoveEyeSim3D_Linux.zip")
    sim_d["anhang"]["linux"] = e
    sim_d["anhang"]["roboter"] = w.anhang("roboter", "3.91.0", web_zip("rob-fremd"), seed=os.urandom(32))
    mw3 = w.programm("9.3.0", osm)
    mw3["sig"] = "00" * 64
    mw4 = w.programm("9.4.0", osm)
    mw4.pop("sig")
    mw5 = w.programm("9.5.0", osm)
    mw5["url"] = gh.url + "evil/webcam_bewegung_9_5_0.py"
    w.liste([mw5, mw4, mw3, mw2], sim_d)
    n0 = len(gh.hits)
    st = ns["hs_run"](force=True)
    ok(not any("/evil/" in h or "9_3_0" in h or "9_4_0" in h or "9_5_0" in h for h in gh.hits[n0:]), f"nie angefragt: {gh.hits[n0:]}")
    nt = st["notes"]
    ok(all((nt.get(k) or [""])[0].startswith("a newer entry has a wrong signature") for k in ("linux", "roboter", "mw"))
       and (nt["mw"][1], nt["linux"][1], nt["roboter"][1]) == ("9.5.0", "3.91.0", "3.91.0") and nt["web"][0] == "up to date"
       and rd("Pakete", "MoveEyeSim3D_Linux.zip") == lin and os.path.isfile(os.path.join(pk, "webcam_bewegung_9_2_0.py")),
       f"falsche Adresse / Signatur / unsigniert: nie benutzt, gemeldet ({nt})")
    ok(st["err"] and st["err"][1] == "3", "drei Pakete mit Problemen")

    print("E) fehlende Schreibrechte", flush=True)
    w.liste([mw2], sim)
    hp2 = os.path.join(tmp, "homepage2")
    os.makedirs(hp2)
    with open(os.path.join(hp2, "Pakete"), "w") as f:
        f.write("eine Datei statt eines Ordners")
    os.environ["MW_HP_ORDNER"] = hp2
    st = ns["hs_run"](force=True)
    ok(st["err"] and st["err"][0].startswith("No write permission") and "Pakete/" in st["err"][1] and st["probs"],
       f"Ordner nicht beschreibbar: klare Meldung ({st['err']})")
    ok(sorted(os.listdir(hp2)) == ["Grossvater", "Pakete", "Roboter", "Sim"] and not any(os.listdir(os.path.join(hp2, d)) for d in ("Sim", "Roboter", "Grossvater")),
       "nichts geschrieben (nur leere Ordner der Probe)")
    if os.geteuid() != 0:
        hp3 = os.path.join(tmp, "homepage3")
        os.makedirs(os.path.join(hp3, "Sim"))
        os.chmod(os.path.join(hp3, "Sim"), 0o500)
        os.environ["MW_HP_ORDNER"] = hp3
        st = ns["hs_run"](force=True)
        ok(st["err"] and "Sim/" in st["err"][1] and "EACCES" in st["err"][1] and not os.path.exists(os.path.join(hp3, "Pakete", "stand.json")),
           f"chmod 0500: EACCES, nichts geschrieben ({st['err']})")
    else:
        print("  (als root: chmod-Fall übersprungen, der Datei-statt-Ordner-Fall prüft dasselbe)")
    os.environ["MW_HP_ORDNER"] = os.path.join(tmp, "gibt-es-nicht")
    st = ns["hs_run"]()
    ok(st["err"][0].startswith("Homepage folder not found"), "Ordner fehlt: Meldung")
    os.environ.pop("MW_HP_ORDNER")
    st = ns["hs_run"]()
    ok(st["err"][0] == "no_dir" and not ns["hs_status"]()["dir_set"], "nicht eingestellt: Meldung mit der Umgebungsvariable")
    os.environ["MW_HP_ORDNER"] = hp

    print("F) Pi-Weg dazwischen", flush=True)
    st = ns["hs_run"](force=True)
    p = os.path.join(hp, "Sim", "index.pck")
    data = open(p, "rb").read()
    with open(p, "wb") as f:                                   # der Pi lädt dieselben Bytes hoch (neue Zeit)
        f.write(data)
    os.utime(p, (time.time() + 5, time.time() + 5))
    n0 = len(gh.hits)
    st = ns["hs_run"]()
    ok(st["notes"]["web"][0] == "up to date" and gh.hits[n0:] == ["/main/versions.json"], "gleiche Bytes vom Pi: keine Änderung")
    with open(p, "wb") as f:                                   # der Pi lädt eine ältere Version hoch
        f.write(b"aeltere Version vom Pi")
    st = ns["hs_run"]()
    ok(st["notes"]["web"][0].startswith("restored") and open(p, "rb").read() == data, f"ältere Bytes: neuste signierte zurück ({st['notes']['web']})")
    with open(p, "wb") as f:
        f.write(b"nochmals")
    st = ns["hs_run"]()
    ok(st["notes"]["web"][0].startswith("changed by another way") and open(p, "rb").read() == b"nochmals", "höchstens einmal in 24 h")
    st = ns["hs_run"](now=time.time() + 25 * 3600)
    ok(st["notes"]["web"][0].startswith("restored") and open(p, "rb").read() == data, "nach 24 h wieder")

    ok(ns["DEFAULTS"].get("hs_old_del") is True and ns["CFG"].get("hs_old_del") is True, "Schalter «löschen»: ab Werk an")
    fremd = os.path.join(pk, "webcam_bewegung_1_0_0.py")       # nicht von hier geschrieben (z. B. von Hand): bleibt immer
    with open(fremd, "w") as f:
        f.write("fremd")
    mwf = lambda: sorted(x for x in os.listdir(pk) if x.startswith(("webcam_bewegung", "moveeye_daten")))
    ns["CFG"]["hs_old_del"] = False
    w.liste([w.programm("9.6.0", osm)], sim)
    st = ns["hs_run"]()
    ok(st["notes"]["mw"][0] == "updated" and "webcam_bewegung_9_2_0.py" in mwf() and "webcam_bewegung_9_6_0.py" in mwf(),
       f"Schalter aus: nichts gelöscht ({mwf()})")
    ns["CFG"]["hs_old_del"] = True
    w.liste([w.programm("9.7.0", osm)], sim)
    st = ns["hs_run"]()
    ok(st["notes"]["mw"][0] == "updated" and mwf() == ["moveeye_daten_9_7_0.zip", "webcam_bewegung_1_0_0.py", "webcam_bewegung_9_7_0.py"],
       f"Schalter an: alle eigenen älteren MoveEye-Dateien weg, fremde bleiben, die neuste bleibt ({mwf()})")

    print("F2) Webspace voll: Meldung + 1 Push in 24 h", flush=True)
    pushes = []
    ns["feedback_send"] = lambda kind, text, *a, **k: (pushes.append((kind, text, a)), (True, ""))[1]
    ns["HS_TOTAL_MAX"] = ns["_hs_used"](hp) + 1000            # nur noch 1 KB Platz
    w.liste([w.programm("9.8.0", osm)], sim)
    st = ns["hs_run"]()
    ok(st["notes"]["mw"][0] == "the web space is full (500 MB)" and "webcam_bewegung_9_8_0.py" not in mwf()
       and "webcam_bewegung_9_7_0.py" in mwf() and st["err"], f"voll: gemeldet, nichts geschrieben, 9.7.0 bleibt ({st['notes']['mw']})")
    ok(len(pushes) == 1 and "voll" in pushes[0][1] and "mw" in pushes[0][1] and hp not in pushes[0][1] and pushes[0][2][3] == "Homepage-Host",
       f"eine Push-Nachricht über den bestehenden Weg (feedback_send), ohne Pfad ({pushes})")
    ns["hs_run"]()
    ns["hs_run"](now=time.time() + 3600)
    ok(len(pushes) == 1, "höchstens 1 Push in 24 h")
    ns["hs_run"](now=time.time() + 25 * 3600)
    ok(len(pushes) == 2, "nach 24 h wieder eine")
    ns["HS_TOTAL_MAX"] = 500 * 1024 * 1024
    st = ns["hs_run"](now=time.time() + 26 * 3600)
    ok(st["notes"]["mw"][0] == "updated" and len(pushes) == 2, "wieder Platz: geschrieben, kein Push")

    print("G) Host-Sperren", flush=True)
    ns["HOST"]["roots"] = (os.path.realpath(home),)
    res = {}

    def im_faden():
        res["in"] = ns["_host_path_ok"](os.path.join(hp, "Pakete", "x.zip"))
        res["aus"] = ns["_host_path_ok"](os.path.join(tmp, "anderswo", "x"))
        res["kind"] = ns["_host_dl_kind"]()
    t = threading.Thread(target=im_faden, name="hp-selbst")
    t.start(); t.join()
    ok(res == {"in": True, "aus": False, "kind": "gh_ips"}, f"Faden hp-selbst: Homepage-Ordner ja, anderswo nein, GitHub ja ({res})")
    ok(not ns["_host_path_ok"](os.path.join(hp, "Pakete", "x.zip")) and ns["_host_path_ok"](os.path.join(home, "x")) and ns["_host_dl_kind"]() == "",
       "andere Fäden: nicht im Homepage-Ordner, kein GitHub")

    print("H) Seite und API", flush=True)
    ns["CFG"].update(https_extra=False, lang="de", setup_done=True)
    PW = "Admin-" + base64.b16encode(os.urandom(6)).decode().lower()
    assert ns["web_pw_set"](PW)[0]
    okk, err = ns["users_action"]({"action": "add", "name": "Anna", "password": "anna-pass-1", "role": "family"})
    assert okk, err
    ns["HS"]["run"] = True                                     # kein Faden im Test (hs_run wird oben direkt gerufen)
    ws = ns["WebStream"](None); ws._serve = lambda app, ctx: None; ws.start()
    c = ws.app.test_client(use_cookies=False)
    hd = lambda u, pw: {"Authorization": "Basic " + base64.b64encode(f"{u}:{pw}".encode()).decode()}
    H, HA = hd("admin", PW), hd("Anna", "anna-pass-1")
    ok(c.get("/api/hp_selbst", headers=HA).status_code == 403 and c.get("/hp-selbst", headers=HA).status_code == 403, "nur der Admin")
    r = c.get("/api/hp_selbst", headers=H)
    j = r.get_json()
    ok(r.status_code == 200 and j["host"] and len(j["rows"]) == 9 and j["t_check"], "API: Zustand")
    ns["HS"]["t_manual"] = 0
    r1 = c.post("/api/hp_selbst", json={"action": "check"}, headers=H)
    r2 = c.post("/api/hp_selbst", json={"action": "check", "lang": "fr"}, headers=H)
    ok(r1.status_code == 200 and r2.status_code == 400 and "minute" in (r2.get_json() or {}).get("error", "").lower()
       and ns["HS"]["wake"].is_set(), f"«Jetzt prüfen»: weckt den Faden, dann eine Minute warten ({r2.get_json().get('error')})")
    r3 = c.post("/api/hp_selbst", json={"action": "old_del", "on": True}, headers=H)
    r4 = c.post("/api/hp_selbst", json={"action": "old_del", "on": True}, headers=HA)
    ok(r3.status_code == 200 and r3.get_json()["old_del"] is True and r4.status_code == 403, "Schalter über die API: nur der Admin")
    c.post("/api/hp_selbst", json={"action": "old_del", "on": False}, headers=H)
    c.post("/api/hp_selbst", json={"action": "old_del", "on": True}, headers=H)
    ok(ns["CFG"]["hs_old_del"] is True, "Schalter aus / wieder an")
    pg = c.get("/hp-selbst", headers=H)
    html = pg.get_data(as_text=True)
    ok(pg.status_code == 200 and "Hält die Homepage selbst aktuell" in html and "hsRow" in html, "Seite /hp-selbst")
    more = c.get("/more", headers=H).get_data(as_text=True)
    ok('href="/hp-selbst"' in more and 'href="/hp-selbst"' not in c.get("/more", headers=HA).get_data(as_text=True), "Eintrag unter «Mehr» nur für den Admin")
    js = "\n".join(re.findall(r"<script>(.*?)</script>", html, re.S))
    f = os.path.join(tmp, "seite.js")
    with open(f, "w") as fh:
        fh.write(js)
    if shutil.which("node"):
        rr = subprocess.run(["node", "--check", f], capture_output=True, text=True)
        ok(rr.returncode == 0, "JS der Seite: node --check " + rr.stderr[-300:])
        D = {k: ns["tr"](k, "fr") for k in ns["HS_TEXTS"]}
        code = ns["HS_FMT_JS"] + "\nconst D=" + json.dumps(D) + ",t=k=>D[k]||k,j=" + json.dumps(ns["hs_status"]()) + ";\n" \
            "console.log(JSON.stringify({e:hsErr({err:['no_dir',''],env:'MW_HP_ORDNER'},t),r:j.rows.map(r=>hsRow(r,t))}));"
        rr = subprocess.run(["node", "-e", code], capture_output=True, text=True)
        out = json.loads(rr.stdout or "{}")
        ok("MW_HP_ORDNER" in out.get("e", "") and "variable d’environnement" in out.get("e", "") and len(out.get("r", [])) == 9, "Formatierung (fr) in node")
    for L in ("de", "fr", "it", "rm"):
        ok(all(ns["tr"](k, L) != k or L == "it" and k == "Homepage (host)" for k in ns["HS_TEXTS"]), f"Texte {L}")
    hl = ns["HELP_PAGE"]
    ok(hl.count("🔄 Homepage (Host)") == 1 and "🔄 Homepage (host)" in hl and all("MW_HP_ORDNER" in ns["HELP_X"][L] for L in ("fr", "it", "rm") if ns["HELP_X"].get(L)),
       "Anleitung in 5 Sprachen")
    ok(not any(PW in x for x in logs), "kein Passwort im Protokoll")


if __name__ == "__main__":
    sys.exit(main())
