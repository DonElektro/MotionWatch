#!/usr/bin/env python3
"""Test «Status fürs Büro ablegen» (MoveEye Teil 639sc, Besitzer 24.12.2026, Codewort 17:03) – ohne Browser, ohne Netz:

  1. Inhalt: GENAU die abgemachten Schlüssel, echte true / false / Zahl / null, Unbekanntes = null, alle vier Alarm-Zustände;
     nichts Privates (Gerätename, Ort, Adressen, Passwort, ntfy-Thema) in der Datei, MQTT aus und nie benutzt
  2. Schreiben: Rechte 0600 (auch bei umask 0), Umbenennen statt Überschreiben, Ordner angelegt, ein Link am Ziel wird nicht verfolgt,
     Reste bleiben nicht liegen; kein Schreibrecht / volle Karte = still (eine Zeile im Protokoll), der alte Stand bleibt ganz
     dazu Stufe, Probleme (nur die Anzahl), letzter Alarm, freier Speicher, Strom, läuft seit (Besitzer 26.12.2026, 02:18); die elf
     bisherigen Felder bleiben gleich, egal was in den neuen steht
  3. Takt: jede Minute, bei Änderung sofort, nie öfter als der Schreibabstand; Akku, Temperatur, freier Speicher, letzter Alarm und
     «seit» allein schreiben nicht; die Selbstdiagnose läuft einmal pro Minute, nur wenn eingeschaltet, und hält das Ende nicht auf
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
BISHER = ["schema", "t", "an", "version", "alarm", "person", "bewegung", "tier", "aufnahme", "akku", "temperatur"]
NEU = ["stufe", "probleme", "letzter_alarm", "frei_gb", "strom", "seit"]                   # Besitzer 26.12.2026, 02:18
ABGEMACHT = BISHER + NEU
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
    ok(list(d) == ABGEMACHT and all(d[k] is None for k in BISHER[4:]), "Unbekanntes = null, der Schlüssel bleibt (%s)" % json.dumps(d))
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


def teil_neu(g):
    print("1b) Stufe, Probleme, letzter Alarm, freier Speicher, Strom, läuft seit", flush=True)
    S, C, B, L, st = g["STATE"], g["CFG"], g["BST"], g["LED"], g["buero_status"]
    merk = {k: C[k] for k in ("armed", "protect_level")}
    echt_health, echt_zeit = g["health_check"], time.time
    try:
        B["probleme"] = None; L["alarm_last"] = None
        S.update(arm_state="disarmed", persons=0, disk={}, supply={"known": False, "uv_now": False}); C["armed"] = False
        d = st()
        ok([d[k] for k in ("stufe", "probleme", "frei_gb", "strom")] == [None] * 4, "Unbekanntes = null (Stufe, Probleme, Speicher, Strom)")
        ok(d["letzter_alarm"] == 0 and type(d["letzter_alarm"]) is int, "letzter Alarm: 0 = noch keiner")
        # Stufe
        for armed, arm, wahl, soll in ((False, "disarmed", "full", None), (True, "arming", "watch", "wachsam"), (True, "arming", "full", "voll"),
                                       (True, "armed", "watch", "wachsam"), (True, "armed", "full", "voll"), (True, "armed", "off", "wachsam")):
            C.update(armed=armed, protect_level=wahl); S["arm_state"] = arm
            ok(st()["stufe"] == soll, "Stufe: %s, gewählt %s = %s" % (arm, wahl, soll))
        C["protect_level"] = "full"; S["persons"] = 1
        ok((st()["alarm"], st()["stufe"]) == ("ausgeloest", "voll"), "Stufe steht auch bei «ausgeloest»")
        S["persons"] = 0
        # Probleme: nur die Anzahl, nie Texte
        g["health_check"] = lambda lang=None: {"items": [{"id": "x", "level": lv, "text": "geheim-4711"} for lv in ("bad", "warn", "warn", "ok", "off")]}
        B["look_t"] = None; g["bst_look"](50.0); d = st()
        ok(d["probleme"] == 3 and type(d["probleme"]) is int and "4711" not in json.dumps(d), "Probleme und Hinweise zählen, nur die Zahl (3)")
        g["health_check"] = lambda lang=None: {"items": [{"id": "x", "level": "ok"}, {"id": "y", "level": "off"}]}
        g["bst_look"](109.0); ok(st()["probleme"] == 3, "vor Ablauf der Minute wird nicht neu geschaut")
        g["bst_look"](110.0); ok(st()["probleme"] == 0 and st()["probleme"] is not False, "alles ok = 0")

        def kaputt(lang=None):
            raise RuntimeError("Probe")
        g["health_check"] = kaputt; g["bst_look"](170.0)
        ok(st()["probleme"] is None and list(st()) == ABGEMACHT, "Selbstdiagnose geht nicht: null, der Rest steht da")
        # freier Speicher, Strom
        S["disk"] = {"free_mb": 52326}
        ok(st()["frei_gb"] == 51.1, "freier Speicher in GB, eine Stelle (%s)" % st()["frei_gb"])
        S["disk"] = {"free_mb": 0}; ok(st()["frei_gb"] == 0.0 and st()["frei_gb"] is not None, "Karte voll = 0, nicht null")
        for sup, soll in (({"known": True, "uv_now": False, "uv_boot": True}, True), ({"known": True, "uv_now": True}, False), (None, None)):
            S["supply"] = sup; ok(st()["strom"] is soll, "Strom %s = %s" % (sup, soll))
        # läuft seit
        d = st()
        ok(type(d["seit"]) is int and abs(d["seit"] - g["START"] * 1000) < 1000 and st()["seit"] == d["seit"], "läuft seit = Start von MoveEye, bleibt gleich")
        # letzter Alarm über den echten Weg (push_alert -> Status-LED)
        C.update(armed=False); g["ARM"]["at"] = 0.0
        g["push_alert"]("person", "Probe"); ok(st()["letzter_alarm"] == 0, "Schutz aus: eine Person ist kein Alarm")
        C.update(armed=True, protect_level="watch", escalate_on=False)
        g["push_alert"]("prealarm", "Probe"); g["push_alert"]("armed", "armed")
        ok(st()["letzter_alarm"] == 0, "Voralarm und «Schutz an» zählen nicht")
        vor = int(time.time() * 1000); g["push_alert"]("person", "Probe"); a = st()["letzter_alarm"]
        ok(type(a) is int and vor - 50 <= a <= time.time() * 1000 + 50, "Person bei scharfem Schutz: Zeit in ms")
        g["led_ack"]("test"); time.sleep(0.05)
        ok(st()["letzter_alarm"] == a, "nach dem Quittieren bleibt die Zeit, ohne zu wandern")
        g["push_alert"]("noise", "Probe"); b = st()["letzter_alarm"]
        ok(b >= a + 40, "der nächste Alarm rückt sie nach")
        # die Uhr des Pi wird gestellt (keine Uhrenbatterie): beide Zeiten wandern mit
        time.time = lambda: echt_zeit() + 7200.0
        e = st()
        time.time = echt_zeit
        ok(abs(e["letzter_alarm"] - b - 7200000) < 1000 and abs(e["seit"] - d["seit"] - 7200000) < 1000, "Uhr um 2 h gestellt: letzter Alarm und «seit» stimmen weiter")
        st()
        # Übung, Simulator, Test-Postfach: kein echter Alarm
        g["SANDBOX"]["force"] += 1; time.sleep(0.05); g["push_alert"]("person", "Probe"); g["SANDBOX"]["force"] -= 1
        ok(st()["letzter_alarm"] == b, "Test-Alarm (Test-Postfach) zählt nicht")
        C["sim_on"] = True; g["push_alert"]("tamper", "Probe"); C["sim_on"] = False
        ok(st()["letzter_alarm"] == b, "Alarm aus dem Simulator zählt nicht")
        # die bisherigen Felder sind unabhängig von den neuen
        S.update(arm_state="armed", persons=2, present=["motion"], recording=True, battery={"on": True, "pct": 86}, cpu_temp=52.34)
        soll = ["scharf und Person", None]
        for i, (disk, sup, pr, la) in enumerate((({}, {}, None, None), ({"free_mb": 100}, {"known": True, "uv_now": True}, 9, time.monotonic()))):
            S.update(disk=disk, supply=sup); B["probleme"] = pr; L["alarm_last"] = la
            d = st(); soll[i] = {k: d[k] for k in BISHER if k != "t"}
        ok(list(d)[:len(BISHER)] == BISHER and soll[0] == soll[1] == {"schema": 1, "an": True, "version": g["APP_VERSION"], "alarm": "ausgeloest", "person": True,
           "bewegung": True, "tier": False, "aufnahme": True, "akku": 86, "temperatur": 52.3}, "die elf bisherigen Felder: gleiche Reihenfolge, gleiche Werte")
        # die echte Selbstdiagnose
        g["health_check"] = echt_health
        zeiten = []
        for _i in range(3):
            B["look_t"] = None; t0 = time.monotonic(); g["bst_look"](0.0); zeiten.append(time.monotonic() - t0)
        ok(type(B["probleme"]) is int and B["probleme"] == sum(1 for x in echt_health("fr")["items"] if x["level"] in ("bad", "warn")),
           "echte Selbstdiagnose: %s Probleme / Hinweise, Dauer %s ms" % (B["probleme"], " / ".join("%.0f" % (z * 1000) for z in zeiten)))
    finally:
        time.time = echt_zeit
        g["health_check"] = echt_health; C.update(merk); C["armed"] = False
        L.update(alarm=False, alarm_last=None); B.update(probleme=None, look_t=None)
        S.update(arm_state="disarmed", persons=0, present=[], recording=False, disk={}, supply={})


MERKEN = r"""
import json, os, sys, time
datei, was = sys.argv[1:3]
g = {"__name__": "mw_merken", "__file__": datei}
exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), g)
g["save_settings"] = g["log_event"] = lambda *a, **k: None
C, S = g["CFG"], g["STATE"]; C.update(sim_on=False, buero_status_on=False, armed=True, protect_level="watch", escalate_on=False); g["ARM"]["at"] = 0.0
n = []; echt = os.replace
os.replace = lambda a, b, *r, **k: (n.append(os.path.basename(str(b))), echt(a, b, *r, **k))[1]
t = 1000.0
for i in range(30): g["bst_tick"](t + i)
start = g["buero_status"]()["letzter_alarm"]; ruhig = list(n)
if was == "alarm":
    g["push_alert"]("person", "Geheim-4711"); g["bst_tick"](t + 31)
    for i in range(20): g["bst_tick"](t + 32 + i)
elif was == "test":
    g["SANDBOX"]["force"] += 1; g["push_alert"]("person", "x"); g["SANDBOX"]["force"] -= 1; C["sim_on"] = True; g["push_alert"]("person", "x"); C["sim_on"] = False
    for i in range(100): g["bst_tick"](t + 31 + i)
    g["bst_end"]()
elif was == "viele":                                       # an alarm every 5 s for 3 minutes; the clock of the alarms runs with the ticks
    for i in range(180):
        if i % 5 == 0: g["LED"]["alarm_last"] = time.monotonic() - 3600 + i
        g["bst_tick"](t + 31 + i)
    zwischen = n.count("letzter_alarm.json"); g["bst_end"]()
print("ERG " + json.dumps({"start": start, "ruhig": ruhig, "ende": g["buero_status"]()["letzter_alarm"], "n": n.count("letzter_alarm.json"), "jetzt": int(time.time() * 1000)}))
sys.stdout.flush(); os._exit(0)
"""


def teil_merken(datei):
    print("1c) der letzte Alarm bleibt über einen Neustart (je ein eigener Prozess)", flush=True)
    d = tempfile.mkdtemp(prefix="mw_merken_")

    def lauf(was):
        r = subprocess.run([sys.executable, "-c", MERKEN, datei, was], capture_output=True, text=True, timeout=240, cwd=d, env=dict(os.environ, HOME=d, MOTIONWATCH_HOME=os.path.join(d, "mw")))
        z = [x for x in r.stdout.splitlines() if x.startswith("ERG ")]
        return json.loads(z[0][4:]) if z else sys.exit("Lauf brach ab:\n" + (r.stdout + r.stderr)[-2500:])
    try:
        e = lauf("nichts"); ok(e["start"] == e["ende"] == 0 and e["n"] == 0, "noch nie ein Alarm: 0, nichts geschrieben")
        e = lauf("test"); ok(e["ende"] == 0 and e["n"] == 0, "Test-Alarm und Simulator: 0, nichts geschrieben")
        a = lauf("alarm"); ok(a["start"] == 0 and 0 <= a["jetzt"] - a["ende"] < 60000 and a["n"] == 1, "Alarm: Zeitpunkt da, genau einmal geschrieben (%s)" % a["n"])
        e = lauf("nichts"); ok(abs(e["start"] - a["ende"]) <= 5000 and e["start"] == e["ende"] and e["n"] == 0, "nach dem Neustart noch da, ohne neu zu schreiben (%s / %s)" % (a["ende"], e["start"]))
        p = [os.path.join(w, f) for w, _d, fs in os.walk(d) for f in fs if f == "letzter_alarm.json"]
        ok(len(p) == 1 and list(lesen(p[0])) == ["t"] and lesen(p[0])["t"] == e["start"], "die Datei enthält nur den Zeitpunkt")
        e = lauf("viele"); ok(2 <= e["n"] <= 5, "Alarm alle 5 s, 3 Minuten lang: höchstens einmal pro Minute und beim Beenden geschrieben (%d)" % e["n"])
        f = lauf("nichts"); ok(abs(f["start"] - e["ende"]) <= 5000, "beim Beenden steht der letzte darin")
        if p:
            open(p[0], "w").write('{"t": '); f = lauf("nichts"); ok(f["start"] == 0, "beschädigte Datei: 0, kein Absturz")
    finally:
        shutil.rmtree(d, ignore_errors=True)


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
    n = []; schau = []; fund = [0]
    echt, echt_health = g["bst_write"], g["health_check"]
    g["health_check"] = lambda lang=None: (schau.append(B["lock"].locked()), {"items": [{"level": "warn"}] * fund[0]})[1]
    S.update(arm_state="armed"); B.update(look_t=None)
    g["bst_write"] = lambda d: (n.append(d), echt(d))[1]
    ok(g["DEFAULTS"]["buero_status_on"] is False and C["buero_status_on"] is False, "ab Werk aus")
    t = 1000.0
    for i in range(200):
        tick(t + i)
    ok(n == [] and not os.path.exists(os.path.dirname(ziel)), "aus: nichts geschrieben, kein Ordner angelegt")
    ok(schau == [], "aus: auch die Selbstdiagnose wird nicht gerufen")
    C["buero_status_on"] = True
    t = 2000.0
    for i in range(180):
        S["battery"] = {"on": True, "pct": 80 - i // 10}; S["cpu_temp"] = 50.0 + i / 10
        S["disk"] = {"free_mb": 50000 - i * 200}; g["LED"]["alarm_last"] = time.monotonic(); B["start"] -= 10.0
        tick(t + i)
    ok(len(n) == 3, "ruhig: jede Minute einmal, Akku, Temperatur, freier Speicher, letzter Alarm und «seit» allein schreiben nicht (%d in 3 Minuten)" % len(n))
    ok(len({(x["frei_gb"], x["letzter_alarm"], x["seit"]) for x in n}) == 3, "… stehen aber jede Minute neu darin")
    ok(len(schau) == 3 and not any(schau), "Selbstdiagnose: einmal pro Minute und nie in der Sperre (%d in 3 Minuten)" % len(schau))
    n.clear(); S["persons"] = 1; tick(t + 185)
    ok(len(n) == 1 and lesen(ziel)["alarm"] == "ausgeloest" and lesen(ziel)["person"] is True, "Änderung: sofort geschrieben")
    n.clear()
    for i in range(60):
        S["persons"] = i % 2; tick(t + 186 + i)
    ok(2 <= len(n) <= 60 / g["BST_GAP"] + 1, "flackernde Erkennung: höchstens alle %g s (%d in 60 s)" % (g["BST_GAP"], len(n)))
    S["persons"] = 0; tick(t + 260)
    n.clear(); S["supply"] = {"known": True, "uv_now": True}; tick(t + 266)
    ok(len(n) == 1 and lesen(ziel)["strom"] is False, "Unterspannung: sofort geschrieben")
    n.clear(); g["CFG"].update(armed=True, protect_level="full"); tick(t + 272); g["CFG"].update(armed=False)
    ok(len(n) == 1 and lesen(ziel)["stufe"] == "voll", "andere Stufe: sofort geschrieben")
    fund[0] = 2; tick(t + 278); tick(t + 300); tick(t + 330)
    ok(lesen(ziel)["probleme"] == 2, "neue Probleme: beim nächsten Blick darin")
    S.update(supply={}, disk={}); g["LED"]["alarm_last"] = None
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
    B["stop"] = False; g["health_check"] = echt_health; S.update(arm_state="disarmed")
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
        ok(d is not None and d["stufe"] is None and type(d["probleme"]) is int and d["letzter_alarm"] == 0 and type(d["frei_gb"]) is float
           and 0 <= d["t"] - d["seit"] < 600000, "die neuen Felder im echten Lauf (Schutz aus: Stufe null)")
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
        teil_neu(g)
        teil_merken(datei)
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
