#!/usr/bin/env python3
"""Test «Status fürs Büro ablegen» (MoveEye Teil 639sc, Besitzer 24.12.2026, Codewort 17:03) – ohne Browser, ohne Netz:

  1. Inhalt: GENAU die abgemachten Schlüssel, echte true / false / Zahl / null, Unbekanntes = null, alle vier Alarm-Zustände;
     nichts Privates (Gerätename, Ort, Adressen, Passwort, ntfy-Thema) in der Datei, MQTT aus und nie benutzt
  2. Schreiben: Rechte 0600 (auch bei umask 0), Umbenennen statt Überschreiben, Ordner angelegt, ein Link am Ziel wird nicht verfolgt,
     Reste bleiben nicht liegen; kein Schreibrecht / volle Karte = still (eine Zeile im Protokoll), der alte Stand bleibt ganz
  3. Takt: jede Minute, bei Änderung sofort, nie öfter als der Schreibabstand; Akku / Temperatur allein schreiben nicht
  4. ab Werk aus (nichts wird angelegt), Ausschalten genau einmal «an»: false, sauberes Ende auch, Testversion daneben und Host aus
  5. Schalter in Web (Schema, 5 Sprachen) und Pi-Fenster (Ersatz-tkinter)
  6. echter Lauf ohne Fenster: über die Webseite ein, aus, wieder ein, sauber beenden

  python3 werkzeuge/buero_status_test.py [--datei X.py] [--ohne-lauf]
"""
import argparse
import base64
import errno
import glob
import json
import os
import re
import shutil
import socket
import stat
import subprocess
import sys
import tempfile
import time
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
FEHLER = []
ABGEMACHT = ["schema", "t", "an", "version", "alarm", "person", "bewegung", "tier", "aufnahme", "akku", "temperatur"]
GUTHABEN = ["guthaben", "guthaben_stufe", "guthaben_neu"]           # nur mit Monatsbudget (Besitzer 24.12.2026, 22:24)
AUS = ["schema", "t", "an"]
PRIVAT = {"device_name": "Geraetename-4711", "notify_url": "http://127.0.0.1:9/thema-4711", "web_password": "passwort-4711",
          "mqtt_host": "server-4711", "latitude": "12.4711", "longitude": "13.4711"}


def ok(cond, what):
    if not cond:
        FEHLER.append(what)
    print(("  ✓ " if cond else "  ✗ ") + what, flush=True)


def neueste():
    return sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                  key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1]


def lesen(pfad):
    with open(pfad, encoding="utf-8") as f:
        return json.load(f)


def lade(datei, heim, name="mw_buero_test"):
    os.environ["HOME"] = heim
    os.environ["MOTIONWATCH_HOME"] = os.path.join(heim, "mw")
    ns = {"__name__": name, "__file__": os.path.abspath(datei)}
    exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
    ns["save_settings"] = lambda *a, **k: None
    return ns


def teil_inhalt(g):
    print("1) Inhalt", flush=True)
    S, C, A = g["STATE"], g["CFG"], g["ARM"]
    C.update({k: v for k, v in PRIVAT.items() if k in C})
    C["mqtt_on"] = False; C["cloud_budget_usd"] = 0
    A["pk_state"] = "armed"
    S.update(arm_state="disarmed", persons=0, present=[], recording=False, battery={"on": True, "pct": 86}, cpu_temp=52.34)
    vor = int(time.time() * 1000)
    d = g["buero_status"]()
    ok(list(d) == ABGEMACHT, "genau die abgemachten Schlüssel, in dieser Reihenfolge (%s)" % list(d))
    ok(d["schema"] == 1 and type(d["t"]) is int and vor <= d["t"] <= vor + 60000 and d["an"] is True and d["version"] == g["APP_VERSION"],
       "schema 1, t in Millisekunden, an true, Version")
    ok((d["alarm"], d["person"], d["bewegung"], d["tier"], d["aufnahme"]) == ("aus", False, False, False, False)
       and d["akku"] == 86 and type(d["akku"]) is int and d["temperatur"] == 52.3, "echte false und Zahlen: Akku 86, Temperatur 52.3")
    for arm, personen, soll in (("disarmed", 0, "aus"), ("arming", 0, "wird scharf"), ("armed", 0, "scharf"), ("armed", 2, "ausgeloest"),
                                ("armed", 0, "scharf"), ("disarmed", 1, "aus"), ("arming", 1, "wird scharf")):
        S.update(arm_state=arm, persons=personen)
        d = g["buero_status"]()
        ok(d["alarm"] == soll and d["person"] is bool(personen), "Alarm: %s mit %d Person(en) = «%s»" % (arm, personen, soll))
    S.update(present=["animal", "cat", "motion"], recording=True)
    d = g["buero_status"]()
    ok(d["bewegung"] is True and d["tier"] is True and d["aufnahme"] is True, "Bewegung, Tier, Aufnahme = echte true")
    S.update(arm_state=None, persons=None, present=None, recording=None, battery={"on": False}, cpu_temp=None)
    d = g["buero_status"]()
    ok(list(d) == ABGEMACHT and all(d[k] is None for k in ABGEMACHT[4:]), "Unbekanntes = null, der Schlüssel bleibt (%s)" % json.dumps(d))
    S.update(battery=None, cpu_temp=float("nan"))
    ok(g["buero_status"]()["temperatur"] is None and g["buero_status"]()["akku"] is None, "ohne Akku-Eintrag und mit ungültiger Temperatur: null")
    A.pop("pk_state"); S.update(arm_state="armed", persons=0)
    ok(g["buero_status"]()["alarm"] is None, "gleich nach dem Start, bevor der Schutz-Zustand feststeht: null")
    A["pk_state"] = "armed"
    S.update(present=[], recording=False, battery={"on": True, "pct": 86}, cpu_temp=52.3)
    ok(list(g["buero_status"](False)) == AUS and g["buero_status"](False)["an"] is False, "aus: nur schema, t, an = false")
    # Claude-Guthaben: Rest vom Monatsbudget in Prozent, Stufe, «wieder voll ab»; nie Beträge, ohne Budget gar nicht
    summe = g["ck_sum"]
    try:
        C["cloud_budget_usd"] = 47.11
        for verbraucht, soll in ((0.0, (100, "g")), (17.9018, (62, "g")), (34.0, (28, "y")), (44.0, (7, "r")), (99.0, (0, "r"))):
            g["ck_sum"] = lambda a, b, v=verbraucht: {"chat": v, "blinki": 0.0, "code": 0.0, "unk": 0, "n": 1, "all": v}
            d = g["buero_status"]()
            ok(list(d) == ABGEMACHT + GUTHABEN and (d["guthaben"], d["guthaben_stufe"]) == soll and type(d["guthaben"]) is int, "Guthaben %d %%, Stufe %s" % soll)
        ok(d["guthaben_neu"] == g["ck_status"]()["next"] and re.fullmatch(r"\d{4}-\d\d-\d\d", d["guthaben_neu"]), "«wieder voll ab» als JJJJ-MM-TT (%s)" % d["guthaben_neu"])
        ok("47.1" not in json.dumps(d) and "99" not in json.dumps({k: d[k] for k in ("guthaben", "guthaben_stufe")}), "weder Budget noch Betrag in der Datei")
        ok(list(g["buero_status"](False)) == AUS, "aus: auch mit Budget nur schema, t, an")
        def kaputt(*a):
            raise ValueError("Probe")
        g["ck_sum"] = kaputt
        ok(list(g["buero_status"]()) == ABGEMACHT, "Rechnung nicht möglich: Felder fehlen, der Rest steht da")
    finally:
        g["ck_sum"] = summe; C["cloud_budget_usd"] = 0
    ok(list(g["buero_status"]()) == ABGEMACHT, "ohne Budget: die drei Felder fehlen")


def teil_schreiben(g, heim):
    print("2) Schreiben", flush=True)
    ordner = os.path.join(heim, "Public"); ziel = os.path.join(ordner, "moveeye-status.json")
    protokoll = []
    g["log_event"] = lambda k, t: protokoll.append(t)
    ok(not os.path.exists(ordner), "Ordner Public fehlt am Anfang")
    alt = os.umask(0)
    try:
        ok(g["bst_write"](g["buero_status"]()) and list(lesen(ziel)) == ABGEMACHT, "Ordner angelegt, Datei ist gültiges JSON mit genau den Schlüsseln")
    finally:
        os.umask(alt)
    ok(stat.S_IMODE(os.stat(ziel).st_mode) == 0o600, "Rechte 0600, auch bei umask 0 (%o)" % stat.S_IMODE(os.stat(ziel).st_mode))
    roh = open(ziel, encoding="utf-8").read()
    ok("4711" not in roh and heim not in roh and socket.gethostname() not in roh, "nichts Privates in der Datei")
    # umbenennen statt überschreiben: wer die alte Datei offen hat, liest sie ganz zu Ende
    ino = os.stat(ziel).st_ino
    ersetzt = []
    echt = os.replace

    def spion(a, b):
        ersetzt.append((a, b, stat.S_IMODE(os.stat(a).st_mode), lesen(a)["an"]))
        return echt(a, b)
    with open(ziel, encoding="utf-8") as offen:
        os.replace = spion
        try:
            g["bst_write"](g["buero_status"](False))
        finally:
            os.replace = echt
        ok(offen.read() == roh and os.stat(ziel).st_ino != ino, "eine offene alte Datei bleibt ganz, am Ziel liegt eine neue")
    ok(len(ersetzt) == 1 and ersetzt[0][1] == ziel and os.path.dirname(ersetzt[0][0]) == ordner and ersetzt[0][2:] == (0o600, False),
       "zuerst fertig daneben im selben Ordner (0600), dann umbenannt")
    ok(os.listdir(ordner) == ["moveeye-status.json"], "nichts bleibt daneben liegen")
    # Links: am Ziel und an der Nachbardatei
    fremd = os.path.join(heim, "fremd.txt")
    with open(fremd, "w") as f:
        f.write("unberührt")
    os.unlink(ziel); os.symlink(fremd, ziel); os.symlink(fremd, ersetzt[0][0])
    ok(g["bst_write"](g["buero_status"]()) and not os.path.islink(ziel) and open(fremd).read() == "unberührt" and lesen(ziel)["an"] is True,
       "ein Link am Ziel und an der Nachbardatei wird ersetzt, nicht verfolgt")
    # Fehler: volle Karte, kein Recht, ein Ordner im Weg
    vorher = open(ziel, encoding="utf-8").read()
    echt_open = os.open
    for nr, was in ((errno.ENOSPC, "volle Karte"), (errno.EACCES, "kein Schreibrecht")):
        def kaputt(p, *a, **k):
            if "moveeye-status" in str(p):
                raise OSError(nr, os.strerror(nr), p)
            return echt_open(p, *a, **k)
        os.open = kaputt
        try:
            r = g["bst_write"](g["buero_status"]())
        finally:
            os.open = echt_open
        ok(r is False and open(ziel, encoding="utf-8").read() == vorher, was + ": kein Absturz, der alte Stand bleibt ganz")

    def voll(*a, **k):
        raise OSError(errno.ENOSPC, "No space left on device")
    os.replace = voll
    try:
        r = g["bst_write"](g["buero_status"]())
    finally:
        os.replace = echt
    ok(r is False and os.listdir(ordner) == ["moveeye-status.json"], "Fehler beim Umbenennen: die Nachbardatei wird aufgeräumt")
    ok(len(protokoll) == 1 and "buero.status" in protokoll[0], "Protokoll: eine Zeile für alle Fehler, nicht mehr (%s)" % protokoll)
    shutil.rmtree(ordner)
    with open(ordner, "w") as f:
        f.write("x")
    ok(g["bst_write"](g["buero_status"]()) is False, "«Public» ist eine Datei: kein Absturz")
    os.unlink(ordner)


def teil_takt(g, heim):
    print("3) Takt und 4) ab Werk aus, Ausschalten, Ende", flush=True)
    C, S, B, tick = g["CFG"], g["STATE"], g["BST"], g["bst_tick"]
    ziel = os.path.join(heim, "Public", "moveeye-status.json")
    n = []
    echt = g["bst_write"]
    g["bst_write"] = lambda d: (n.append(d), echt(d))[1]
    ok(g["DEFAULTS"]["buero_status_on"] is False and C["buero_status_on"] is False, "ab Werk aus")
    t = 1000.0
    for i in range(200):
        tick(t + i)
    ok(n == [] and not os.path.exists(os.path.dirname(ziel)), "aus: nichts geschrieben, kein Ordner angelegt")
    C["buero_status_on"] = True
    t = 2000.0
    for i in range(180):
        S["battery"] = {"on": True, "pct": 80 - i // 10}; S["cpu_temp"] = 50.0 + i / 10
        tick(t + i)
    ok(len(n) == 3, "ruhig: jede Minute einmal, Akku und Temperatur allein schreiben nicht (%d in 3 Minuten)" % len(n))
    n.clear(); S["persons"] = 1; tick(t + 185)
    ok(len(n) == 1 and lesen(ziel)["alarm"] == "ausgeloest" and lesen(ziel)["person"] is True, "Änderung: sofort geschrieben")
    n.clear()
    for i in range(60):
        S["persons"] = i % 2; tick(t + 186 + i)
    ok(2 <= len(n) <= 60 / g["BST_GAP"] + 1, "flackernde Erkennung: höchstens alle %g s (%d in 60 s)" % (g["BST_GAP"], len(n)))
    S["persons"] = 0; tick(t + 300)
    n.clear(); C["buero_status_on"] = False
    for i in range(200):
        tick(t + 301 + i)
    ok(len(n) == 1 and list(n[0]) == AUS and lesen(ziel)["an"] is False, "Ausschalten: genau einmal «an»: false (%d)" % len(n))
    ok(stat.S_IMODE(os.stat(ziel).st_mode) == 0o600, "auch dann 0600")
    n.clear(); C["buero_status_on"] = True; tick(t + 502)
    ok(len(n) == 1 and lesen(ziel)["an"] is True, "wieder ein: sofort geschrieben")
    # Ausschalten bei voller Karte: später nachgeholt, dann Ruhe
    n.clear(); C["buero_status_on"] = False
    g["bst_write"] = lambda d: (n.append(d), False)[1]
    for i in range(30):
        tick(t + 510 + i)
    ok(len(n) == 1, "Ausschalten geht nicht (volle Karte): nicht jede Sekunde ein Versuch")
    g["bst_write"] = lambda d: (n.append(d), echt(d))[1]
    n.clear()
    for i in range(200):
        tick(t + 560 + i)
    ok(len(n) == 1 and lesen(ziel)["an"] is False, "… nach einer Minute nachgeholt, genau einmal")
    C["buero_status_on"] = True; tick(t + 800); n.clear()
    g["bst_end"](); tick(t + 900)
    ok(len(n) == 1 and lesen(ziel)["an"] is False and B["stop"], "sauberes Ende: einmal «an»: false, danach schreibt nichts mehr")
    B.update(stop=False, on=False, last=None); n.clear(); C["buero_status_on"] = False
    g["bst_end"]()
    ok(n == [], "sauberes Ende mit ausgeschaltetem Status: nichts geschrieben")
    B["stop"] = False
    g["DEMO"]["on"] = True; g["bst_start"](); a = B["started"]; g["DEMO"]["on"] = False
    ok(a is False, "Demo: der Ablauf startet nicht")
    side = g["testv_fixed"]("side", heim, False) if "testv_fixed" in g else {}
    ok(side.get("buero_status_on") is False, "Testversion neben der richtigen: schreibt nicht")
    ok(g["_host_fixed"]().get("buero_status_on") is False, "Homepage-Host: immer aus")


def teil_schalter(datei, g, heim):
    print("5) Schalter in Web und Pi-Fenster", flush=True)
    schluessel = [x for x in g["TOGGLES"] if x[1] == "buero_status_on"]
    ok(len(schluessel) == 1 and schluessel[0][0] == "Web stream", "ein Schalter, Abschnitt «Web-Stream»")
    ok(g["tr"](schluessel[0][2], "de") == "Status fürs Büro ablegen", "Deutsch genau «Status fürs Büro ablegen»")
    for lang in ("fr", "it", "rm"):
        ok(g["TRX"][lang].get(schluessel[0][2]) and g["TRX"][lang].get(g["BST_HELP"]), "Text und Hilfe in " + lang)
    ok("buero_status_on" in g["web_specs"]() and g["set_cfg"]("buero_status_on", True) == (True, "") and g["CFG"]["buero_status_on"] is True,
       "die Webseite kann ihn schalten")
    g["CFG"]["buero_status_on"] = False
    src = open(os.path.join(HIER, "lupe_test.py"), encoding="utf-8").read()
    exec(re.search(r'FAKE_TK = r"""(.*?)"""', src, re.S).group(1), {})
    w = lade(datei, heim, "mw_buero_tk")
    gebaut, gesetzt = [], []

    class Schalter:
        def __init__(self, master, text, wert, cb):
            self.text, self.wert, self.cb = text, wert, cb; gebaut.append(self)

        def __getattr__(self, n):
            return lambda *a, **k: None
    w["Toggle"] = Schalter
    for einfach in (False, True):
        gebaut.clear()
        w["CFG"].update(lang="de", ui_simple=einfach)
        a = object.__new__(w["App"])
        a.status_labels, a.vars, a.value_labels, a.open_secs = {}, {}, {}, set()
        a._g2_q = lambda *x, **k: None
        a._build_texts = lambda *x, **k: None
        a._set = lambda k, v: gesetzt.append((k, v))
        a.root = sys.modules["tkinter"].Frame()
        a._build_section("Web stream", sys.modules["tkinter"].Frame())
        meine = [x for x in gebaut if x.text == "Status fürs Büro ablegen"]
        ok(len(meine) == 1 and meine[0].wert is False, "Pi-Fenster (%s): Schalter da, aus" % ("Einfach" if einfach else "Experte"))
    if meine:
        meine[0].cb(True)
    ok(gesetzt == [("buero_status_on", True)], "Pi-Fenster: ein Klick setzt dieselbe Einstellung")


def teil_lauf(datei):
    print("6) echter Lauf ohne Fenster", flush=True)
    heim = tempfile.mkdtemp(prefix="mw_buero_lauf_")
    cfg = os.path.join(heim, "mw"); os.makedirs(cfg)
    ziel = os.path.join(heim, "Public", "moveeye-status.json")
    st = {"source": "demo", "extra_cams": [], "sim_on": False, "sim_url": "http://127.0.0.1:9", "sim_auto": False, "sim_autostart": False,
          "sim_autostart_v2": False, "sim_autoupd": False, "update_url": "", "lang": "de", "desktop_notice": False, "setup_done": True,
          "https_extra": False, "armed": False, "device_name": PRIVAT["device_name"], "mqtt_on": False}
    with open(os.path.join(cfg, "motionwatch_settings.json"), "w") as f:
        json.dump({"cfg": st}, f)
    with socket.socket() as sk:
        sk.bind(("127.0.0.1", 0)); port = sk.getsockname()[1]
    log = open(os.path.join(heim, "log.txt"), "w")
    p = subprocess.Popen([sys.executable, datei, "--headless", "--port", str(port), "--bind", "127.0.0.1", "--config", cfg, "--web-password", "pw-4711"],
                         stdout=log, stderr=subprocess.STDOUT, cwd=heim, env=dict(os.environ, HOME=heim))
    op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    kopf = {"Authorization": "Basic " + base64.b64encode(b"admin:pw-4711").decode(), "Content-Type": "application/json"}

    def schalte(v):
        r = op.open(urllib.request.Request("http://127.0.0.1:%d/api/set" % port, data=json.dumps({"key": "buero_status_on", "value": v}).encode(),
                                           headers=kopf), timeout=15)
        return json.loads(r.read()).get("ok")

    def warte(bed, sek=20):
        ende = time.time() + sek
        while time.time() < ende:
            try:
                d = lesen(ziel)
                if bed(d):
                    return d
            except (OSError, ValueError):
                pass
            time.sleep(0.2)
        return None
    try:
        for _i in range(180):
            if p.poll() is not None:
                break
            try:
                op.open("http://127.0.0.1:%d/manifest.webmanifest" % port, timeout=2); break
            except Exception:
                time.sleep(1)
        ok(p.poll() is None, "MoveEye läuft")
        time.sleep(3)
        ok(not os.path.exists(os.path.dirname(ziel)), "ab Werk: kein Ordner, keine Datei")
        ok(schalte(True) is not False, "über die Webseite eingeschaltet")
        d = warte(lambda x: x["an"] and x.get("alarm") is not None)
        ok(d is not None and list(d) == ABGEMACHT and d["alarm"] == "aus", "Datei da, genau die Schlüssel, Schutz aus (%s)" % json.dumps(d))
        ok(d is not None and stat.S_IMODE(os.stat(ziel).st_mode) == 0o600 and "4711" not in open(ziel).read(), "0600, kein Gerätename")
        schalte(False)
        d = warte(lambda x: not x["an"])
        t0 = (d or {}).get("t"); time.sleep(4)
        ok(d is not None and list(d) == AUS and lesen(ziel)["t"] == t0, "ausgeschaltet: einmal «an»: false, danach unverändert")
        schalte(True)
        ok(warte(lambda x: x["an"]) is not None, "wieder ein")
        p.terminate()
        try:
            p.wait(30)
        except subprocess.TimeoutExpired:
            pass
        ok(p.poll() == 0 and list(lesen(ziel)) == AUS and lesen(ziel)["an"] is False, "sauber beendet (SIGTERM): «an»: false")
        ok(os.listdir(os.path.dirname(ziel)) == ["moveeye-status.json"], "nichts daneben")
    except Exception as e:
        ok(False, "Lauf: %s: %s" % (type(e).__name__, e))
    finally:
        if p.poll() is None:
            p.kill(); p.wait(10)
        log.close()
        text = open(os.path.join(heim, "log.txt"), errors="replace").read()
        if "Traceback (most recent call last)" in text or p.returncode != 0:
            print(text[-3000:])
        ok("Traceback (most recent call last)" not in text, "kein Traceback im Protokoll")
        shutil.rmtree(heim, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser(description="Status fürs Büro")
    ap.add_argument("--datei", default="")
    ap.add_argument("--ohne-lauf", action="store_true")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or neueste())
    heim0, heim = os.environ.get("HOME"), tempfile.mkdtemp(prefix="mw_buero_")
    try:
        g = lade(datei, heim)
        ok(isinstance(g.get("bst_selftest", lambda: None)(), str), "bst_selftest")
        teil_inhalt(g)
        teil_schreiben(g, heim)
        teil_takt(g, heim)
        teil_schalter(datei, g, heim)
    finally:
        if heim0 is not None:
            os.environ["HOME"] = heim0
        os.environ.pop("MOTIONWATCH_HOME", None)
        shutil.rmtree(heim, ignore_errors=True)
    if not a.ohne_lauf:
        teil_lauf(datei)
    print("\n%s" % ("alles gut" if not FEHLER else "FEHLER (%d):\n  - " % len(FEHLER) + "\n  - ".join(FEHLER)))
    sys.exit(1 if FEHLER else 0)


if __name__ == "__main__":
    main()
