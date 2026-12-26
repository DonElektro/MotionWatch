#!/usr/bin/env python3
"""Test «Letzte Nacht» (Teile 639zzzzzzzzzzzzzzx / …xa / …xb; Besitzer 25.12.2026 12:18, Codewort, Skizze Variante B und Sonderfälle).

  python3 werkzeuge/letzte_nacht_test.py [--datei X.py] [--ohne-browser] [--bilder ORDNER]

A Daten (die gebaute Datei in einem eigenen Prozess, Beispiel-Nächte im Temp-Ordner, dieselben Dateien wie im Betrieb):
  Ruhig mit Fuchs · nichts gesehen · Alarm · MoveEye aus (Absturz / ausgeschaltet) · Schutz nicht an · Tagebuch aus · nach Mitternacht.
  Ehrlich: nie «ruhig», wenn das Tagebuch aus war (auch wenn es am Morgen wieder an ist), der Schutz nicht an war, MoveEye zeitweise aus
  war oder die Kamera nichts sah; ein Sabotage-Alarm und ein Alarm ohne eingerichtete Push zählen, «disarmed - no alarm» im Protokoll nicht.
  Der Merker: Lücke = aus, Änderung = neue Spanne, falsche Uhr; vor dem Merker gilt das Protokoll. Alle Sätze in fünf Sprachen.
B Seite im Browser (Testmodus mit der Fuchs-Nacht): Reiter «Verlauf» öffnet «Letzte Nacht», Aufbau in der Reihenfolge der Skizze, alle sechs
  Wege, die alten Unterreiter in alter Reihenfolge, × führt auf Live, Nachtbericht als Fenster mit ×, Bild fehlt → Feld mit Symbol,
  drei Stile × hell / dunkel × Handy 390 / iPad 820 ohne seitliches Scrollen und ohne JS-Fehler, fünf Sprachen, Rechte."""
import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)

LAUF = r'''
import json, os, sys, time
from datetime import datetime, timedelta
ns = {"__name__": "mw_letzte_nacht_test", "__file__": os.path.abspath(sys.argv[1])}
exec(compile(open(sys.argv[1], encoding="utf-8").read(), sys.argv[1], "exec"), ns)
root, aus = sys.argv[2], sys.argv[3]
C, S, LN = ns["CFG"], ns["STATE"], ns["LN"]
erg, saetze = [], {}
def ok(b, t):
    erg.append([bool(b), t])
ns["log_event"] = lambda *a, **k: None
D0 = datetime(2026, 12, 24)                                    # Donnerstag auf Freitag
def T(h, m=0):
    return (D0 + timedelta(days=1 if h < 12 else 0, hours=h, minutes=m)).timestamp()
N = {"n": 0}
def nacht(besuche=(), prot=((22, 4, 7, 0),), seg=None, msgs=(), tracks=(), bat=True, log="", recs=(), bericht=False, **cfg):
    """eine Beispiel-Nacht: schreibt die Dateien, die auch das Gerät schreibt, und lässt sie neu laden"""
    N["n"] += 1; d = os.path.join(root, "n%d" % N["n"]); r = os.path.join(d, "recordings"); os.makedirs(os.path.join(r, "diary")); os.makedirs(os.path.join(d, "climate")); os.makedirs(os.path.join(d, "nachrichten"))
    ns["DATA_DIR"] = d; ns["LOG_FILE"] = os.path.join(d, "motionwatch.log")
    C.update(record_dir=r, diary_on=True, armed=True, sim_on=False, detection_on=True, report_hour=7, report_from=20, report_on=True, env_on=True, lang="de"); C.update(cfg)
    S["source_status"] = "connected"; S["report_last"] = {"t": "2026-12-25T07:00:21", "text": "Bericht", "img": "", "sent": True} if bericht else {}
    jpg = ns["cv2"].imencode(".jpg", ns["np"].full((180, 320, 3), 60, ns["np"].uint8))[1].tobytes()
    lst = []
    for i, (lab, h, m, dur, bild) in enumerate(besuche):
        t = datetime.fromtimestamp(T(h, m)); name = t.strftime("%Y%m%d_%H%M%S") + "_" + lab + "_%06x.jpg" % i if bild else ""
        if bild:
            open(os.path.join(r, "diary", name), "wb").write(jpg)
        lst.append({"id": "%06x" % i, "label": lab, "kind": ns["sight_kind"](lab) if lab != "fox" else "animal", "start": t.isoformat(timespec="seconds"),
                    "end": (t + timedelta(seconds=dur)).isoformat(timespec="seconds"), "dur": dur, "conf": 0.9, "img": name, "fav": False})
    json.dump(lst, open(os.path.join(d, "sightings.json"), "w")); ns["SIGHT"].update(list=[], loaded=False)
    with open(os.path.join(d, "nachrichten", "index.jsonl"), "w") as f:
        for i, (ev, h, m, status) in enumerate(msgs):
            f.write(json.dumps({"id": str(1790000000000 + i), "t": T(h, m) + 4, "title": "⚠ Lager: Sabotage" if ev == "tamper" else "Person", "text": "", "ev": ev, "status": status, "where": "ntfy"}) + "\n")
    ns["MSGLOG"]["items"] = None
    json.dump([{"id": "x%d" % i, "t": T(h, m), "kind": "person", "samples": [], "sim": sim} for i, (h, m, sim) in enumerate(tracks)], open(os.path.join(d, "alarm_tracks.json"), "w"))
    ns["ALARM_TRACKS"].clear(); ns["_ATR"].update(open=None, loaded=False)
    if seg is None:
        p = sorted([T(a, b), T(c, e)] for a, b, c, e in prot); seg = []; x = T(18)
        for a, b in p:
            seg += [[x, a, 0, 1, 1, ""], [a, b, 1, 1, 1, ""]]; x = b
        seg.append([x, T(9), 0, 1, 1, ""])
    seg = [s for s in seg if s[1] > s[0]]
    if seg:
        json.dump({"seg": seg}, open(os.path.join(d, "lastnight.json"), "w"))
    LN.update(seg=None, on=False)
    for day, hs in (("2026-12-24", range(18, 24)), ("2026-12-25", range(0, 9))):
        rows = []
        for h in hs:
            for m in range(0, 60, 10):
                k = (T(h, m) - T(20)) / 39600.0
                rows.append(["%02d:%02d" % (h, m), round(8 + 8 * abs(k - 0.85), 1) if bat else None, None, None, 50, round(86 - 15 * k) if bat else None])
        json.dump(rows, open(os.path.join(d, "climate", day + ".json"), "w"))
    open(ns["LOG_FILE"], "w").write(log)
    for name in recs:
        open(os.path.join(r, name), "wb").write(jpg if name.endswith(".jpg") else b"\0" * 4000)
    return d
MORGEN = datetime(2026, 12, 25, 8, 0)
def bau(now=MORGEN, name="", lang="de", admin=True):
    r = ns["ln_build"](now, lang, admin)
    if name:
        saetze[name] = {L: ns["ln_build"](now, L, admin) for L in ("de", "en", "fr", "it", "rm")}
    return r
def z(r):
    return (r["st"]["title"] + " | " + r["st"]["sub"]).replace("\u00a0", " ")
RUHIG = ("ruhig", "quiet", "calme", "tranquill", "quiet")
def nie_ruhig(r, was):
    ok(r["st"]["kind"] not in ("quiet", "seen") and "ruhige nacht" not in z(r).lower() and "bisher ruhig" not in z(r).lower(), "nie «Ruhige Nacht»: " + was + " → " + z(r))

FUCHS = ("fox", 3, 12, 18, True)
# --- die Skizze ---------------------------------------------------------------------------------------------------
nacht([FUCHS], recs=["person_20261225_031200.mp4"], bericht=True); r = bau(name="fuchs")
ok(r["tiles"]["report"] == "kam um 07:00" and r["report"] == "Bericht", "Nachtbericht kam um 07:00 (%s)" % r["tiles"]["report"])
ok(z(r).startswith("Ruhige Nacht, ein Fuchs um 03:12 |") and r["pic"] and r["pic"]["t"] == "03:12" and not r["pic"]["alarm"], "Fuchs-Nacht: Satz und Bild (%s)" % z(r))
ok(r["night"] == "Donnerstag auf Freitag" and r["span"] == "20 bis 07 Uhr", "Datum und Zeitfenster (%s, %s)" % (r["night"], r["span"]))
ok(r["alarms"] == 0 and r["bat"] == [86, 71] and r["temp"] == 8, "Alarme 0 · Akku 86 → 71 · Tiefste 8 (%s %s %s)" % (r["alarms"], r["bat"], r["temp"]))
ok([t["h"] for t in r["band"]["ticks"]] == ["20", "22", "00", "02", "04", "07"], "Stunden am Band wie in der Skizze (%s)" % [t["h"] for t in r["band"]["ticks"]])
ok(len(r["band"]["prot"]) == 1 and abs(r["band"]["prot"][0][0] - 124 / 660) < 0.01 and r["band"]["prot"][0][1] == 1.0 and [(q["k"], q["t"], q["n"]) for q in r["band"]["dots"]] == [("animal", "03:12", "Fuchs")], "Band: Schutz ab 22:04, Punkt Fuchs 03:12 (%s)" % r["band"])
ok(r["tiles"]["diary"] == "1 Tier" and r["tiles"]["rec"] == "1 Video" and r["tiles"]["msgs"] == "Meldungen aufs Handy", "Felder: 1 Tier, 1 Video (%s)" % r["tiles"])
nacht(bat=False, env_on=False); r = bau(name="nichts")
ok(z(r) == "Ruhige Nacht, nichts gesehen | Schutz war an von 22:04 bis 07:00." and r["st"]["tone"] == "grn" and not r["pic"], "nichts passiert (%s)" % z(r))
ok(r["bat"] is None and r["temp"] is None, "ohne Akku und Temperatur keine Angabe")
nacht([("person", 2, 41, 9, True)], msgs=[("person", 2, 41, "sent")], tracks=[(2, 41, False)], recs=["person_20261225_024100.mp4"], bericht=True); r = bau(name="alarm")
ok(z(r) == "Alarm um 02:41, eine Person | 9 s im Bild. Nachricht gesendet." and r["alarms"] == 1 and r["pic"]["alarm"] and r["pic"]["t"] == "02:41", "Alarm (%s, %d)" % (z(r), r["alarms"]))
ok(r["rec"] and r["rec"]["href"] == "/recordings?open=person_20261225_024100.mp4&day=2026-12-25", "«Aufnahme ansehen» führt zur Aufnahme (%s)" % r["rec"])
AUS = [[T(18), T(22, 4), 0, 1, 1, ""], [T(22, 4), T(1, 30), 1, 1, 1, "cut"], [T(2, 50), T(7), 1, 1, 1, ""], [T(7), T(9), 0, 1, 1, ""]]
nacht([FUCHS], seg=AUS); r = bau(name="aus")
ok(z(r) == "MoveEye war 1 h 20 min aus | 01:30 bis 02:50, Strom weg oder Absturz. Was da war, fehlt. Sonst ruhig, ein Fuchs um 03:12.", "zeitweise aus (%s)" % z(r))
ok(len(r["band"]["off"]) == 1 and len(r["band"]["prot"]) == 2, "Band: Lücke, dort kein Schutz (%s)" % r["band"])
nie_ruhig(r, "zeitweise aus")
AUS[1][5] = "clean"; nacht(seg=AUS); r = bau(name="aus2")
ok("ausgeschaltet." in z(r) and "Absturz" not in z(r) and "Sonst ruhig, nichts gesehen." in z(r), "sauber ausgeschaltet ist kein Absturz (%s)" % z(r)); nie_ruhig(r, "ausgeschaltet")
nacht([("person", 23, 18, 5, True), FUCHS], prot=(), armed=False); r = bau(name="ohne")
ok(z(r) == "Schutz war nicht an | Es gab keinen Alarm. Gesehen: eine Person um 23:18, ein Fuchs um 03:12." and not r["pic"], "Schutz war nicht an (%s)" % z(r)); nie_ruhig(r, "Schutz nicht an")
nacht(prot=(), armed=False); nie_ruhig(bau(), "Schutz nicht an, niemand gesehen")
TAG = [[T(18), T(22, 4), 0, 1, 0, ""], [T(22, 4), T(7), 1, 1, 0, ""], [T(7), T(9), 0, 1, 0, ""]]
nacht(seg=TAG, diary_on=False); r = bau(name="tagebuch")
ok(z(r) == "Keine Angaben zu dieser Nacht | Das Tagebuch ist aus. Darum weiss MoveEye nicht, wer da war." and r["st"]["diary"], "Tagebuch aus (%s)" % z(r)); nie_ruhig(r, "Tagebuch aus")
ok(r["tiles"]["diary"] == "ausgeschaltet", "Feld Tagebuch: ausgeschaltet")
nacht(seg=TAG, diary_on=True); r = bau(name="tagebuch2")
ok("Das Tagebuch war aus." in z(r) and not r["st"]["diary"], "Tagebuch erst am Morgen eingeschaltet (%s)" % z(r)); nie_ruhig(r, "Tagebuch war aus, jetzt ein")
nacht(); r = bau(datetime(2026, 12, 25, 1, 15), name="bisher") if not LN.update(seg=None) else None
ok(r["st"]["title"] == "Bisher ruhig" and r["st"]["sub"].startswith("Stand 01:15.") and r["part"] and r["st"]["icon"] == "moon", "nach Mitternacht (%s)" % z(r))
ok("Schutz ist an." in z(r), "Schutz jetzt an (%s)" % z(r))
r = bau(datetime(2026, 12, 25, 23, 50)); ok(not r["part"] and r["night"] == "Donnerstag auf Freitag", "bis Mitternacht die letzte Nacht (%s)" % r["night"])
nacht(prot=(), armed=False); r = bau(datetime(2026, 12, 25, 1, 15), name="bisher2"); ok(r["st"]["title"] == "Schutz ist nicht an", "nach Mitternacht ohne Schutz (%s)" % z(r)); nie_ruhig(r, "jetzt nicht an")

# --- ehrlich, weitere Fälle -----------------------------------------------------------------------------------------
nacht(seg=[[T(18), T(22, 4), 0, 1, 1, ""], [T(22, 4), T(23), 1, 1, 1, ""], [T(23), T(9), 1, 0, 1, ""]]); r = bau(name="blind"); nie_ruhig(r, "Kamera ohne Bild / Erkennung aus / Simulator")
nacht(seg=[[T(18), T(22, 4), 0, 1, 1, ""], [T(22, 4), T(1), 1, 1, 0, ""], [T(1), T(9), 1, 1, 1, ""]]); r = bau(name="teil"); nie_ruhig(r, "Tagebuch einen Teil der Nacht aus")
nacht(prot=((22, 0, 23, 0),)); r = bau(name="kurz"); nie_ruhig(r, "Schutz nur eine Stunde an"); ok("Nicht die ganze Nacht bewacht" in z(r), z(r))
nacht([("person", 23, 18, 5, True)]); r = bau(name="person"); ok(z(r).startswith("Kein Alarm, eine Person um 23:18"), "Person bei Schutz ohne Alarm heisst nicht ruhig (%s)" % z(r))
nacht([("person", 20, 30, 60, True)]); r = bau(name="vorher")
ok(z(r).startswith("Ruhige Nacht |") and "nichts gesehen" not in z(r) and "Ohne Schutz gesehen: eine Person um 20:30." in z(r) and not r["pic"], "Person vor dem Schutz: genannt, ohne Bild (%s)" % z(r))
nacht([], msgs=[("tamper", 4, 0, "failed"), ("person", 5, 0, "none")]); r = bau(name="alarme"); ok(r["alarms"] == 2 and r["st"]["kind"] == "alarm" and "Lager: Sabotage" in z(r) and "nicht gleich gesendet" in z(r) and "noch ein Alarm" in z(r), "Sabotage zählt, zwei Alarme (%s)" % z(r))
nacht([("person", 2, 41, 9, False)], tracks=[(2, 41, False)]); r = bau(name="stumm"); ok(r["alarms"] == 1 and "Keine Nachricht gesendet." in z(r) and not r["pic"] and not r["rec"], "Alarm ohne eingerichtete Push zählt auch (%s)" % z(r))
nacht([], msgs=[("person", 2, 41, "test"), ("prealarm", 2, 50, "sent"), ("info", 3, 0, "sent")], tracks=[(2, 41, True)],
      log="2026-12-25 02:00:00  [person]  Thermal alarm: warm body in the zone (disarmed - no alarm)\n2026-12-25 02:10:00  [person]  Person counter reset (web)\n")
r = bau(); ok(r["alarms"] == 0 and r["st"]["kind"] == "quiet", "Test-Postfach, Simulator, Voralarm und Protokollzeilen sind kein Alarm (%d)" % r["alarms"])
nacht(seg=TAG, diary_on=False, msgs=[("person", 2, 41, "sent")]); r = bau(name="alarm3"); ok(r["st"]["kind"] == "alarm" and "Tagebuch war aus" in z(r), "Alarm geht auch dem Tagebuch vor (%s)" % z(r))
nacht([(x, 1, i, 5, False) for i, x in enumerate(["fox", "cat", "person", "fox", "fox"])]); r = bau(name="viele"); ok("4 Tiere" in z(r) and "eine Person" in z(r), "viele Besuche gezählt (%s)" % z(r))

# --- der Nachtbericht (Nachricht am Morgen) sagt dasselbe wie die Seite (Besitzer 26.12.2026 «Angleichen») --------------
def bericht(lang="de"):
    """(Text des Berichts, Satz der Nachricht aufs Handy) für dieselbe Nacht wie bau()"""
    C["lang"] = lang; b = ns["report_build"](lang, datetime(2026, 12, 24, 20), datetime(2026, 12, 25, 7)); return b["text"].replace("\u00a0", " "), ns["alx_morning"](b, lang)[0].replace("\u00a0", " ")
def gleich(was, **kw):
    for L in ("de", "en", "fr", "it", "rm"):
        nacht(**kw); r = bau(lang=L); satz = z(r).replace(" | ", ". "); b, h = bericht(L)
        ok(b.startswith(satz + " (20–07 ") and h.startswith(satz + " (20–07 "), "Nachtbericht und Nachricht wie die Seite, %s, %s: %s || %s" % (was, L, b, h))
        kurz = ns["push_short"]({"event": "info", "text": h, "info_title": "{name}: " + ns["tr"]("night report")})["text"]      # the phone shows one line: the title of the page
        ok(kurz == r["st"]["title"].replace("\u00a0", " "), "Zeile auf dem Handy = Titel der Seite, %s, %s: %s" % (was, L, kurz))
gleich("Schutz nicht an", prot=(), armed=False)
gleich("Tagebuch aus", seg=TAG, diary_on=False)
gleich("Tagebuch war aus, am Morgen ein", seg=TAG)
gleich("Schutz nicht an und Tagebuch aus", seg=[[T(18), T(9), 0, 1, 0, ""]], armed=False, diary_on=False)
gleich("MoveEye war aus", seg=[[T(18), T(22, 4), 0, 1, 1, ""], [T(22, 4), T(1, 30), 1, 1, 1, "cut"], [T(2, 50), T(9), 1, 1, 1, ""]])
S["battery"] = {"on": True, "pct": 71}; nacht(prot=(), armed=False); b, h = bericht(); ok(h.endswith("Uhr) Akku 71 %."), "der Akku steht weiter dabei (%s)" % h); S["battery"] = {"on": False}
nacht(); b, h = bericht(); ok(b == "Ruhige Nacht – nichts erkannt (20–07 Uhr)." and h == "Nacht 20–07 Uhr: 0 Tiere, 0 Personen.", "wirklich ruhig: die Sätze bleiben (%s || %s)" % (b, h))
nacht([FUCHS], prot=(), armed=False); b, h = bericht(); ok("1× (03:12)" in b and h == "Nacht 20–07 Uhr: 1 Tier, 0 Personen.", "Tagebuch hat etwas: Liste wie bisher (%s || %s)" % (b, h))
nacht(seg=[[T(8), T(9), 0, 1, 1, ""]], armed=False); b, h = bericht(); ok(b.startswith("Ruhige Nacht"), "Nacht vor dem ersten Merker: wie bisher (%s)" % b)
C["lang"] = "de"

# --- vor dem Merker: das Protokoll ------------------------------------------------------------------------------------
nacht(seg=[], log="2026-12-24 22:03:00  [sys]  Armed in 60 s\n2026-12-24 22:04:00  [sys]  Armed now - alarms are active\n2026-12-25 07:00:00  [sys]  Disarmed - no alarms\n")
r = bau(); ok(z(r) == "Ruhige Nacht, nichts gesehen | Schutz war an von 22:04 bis 07:00.", "ohne Merker aus dem Protokoll (%s)" % z(r))
ok(r["tiles"]["report"] == "nicht gesendet", "Nachtbericht nicht gesendet (%s)" % r["tiles"]["report"])
nacht(log="2026-12-25 07:00:31  [web]  Night report sent: Quiet night\n"); r = bau(); ok(r["tiles"]["report"] == "kam um 07:00", "nach einem Neustart steht der Bericht nur im Protokoll (%s)" % r["tiles"]["report"])
nacht(seg=[], armed=False, log="2026-12-23 09:00:00  [sys]  Disarmed - no alarms\n"); r = bau(); ok(r["st"]["kind"] == "unarmed", "Protokoll: aus seit gestern (%s)" % z(r))
nacht(seg=[], log="2026-12-24 21:00:00  [sys]  Armed\n2026-12-25 02:50:45  [sys]  Back after an unexpected end: MoveEye was off for 80 min. (power cut / crash) – now Watchful again\n")
r = bau(); ok("MoveEye war 1 h 20 min aus" in z(r) and "01:30 bis 02:50" in z(r), "Protokoll: Absturz (%s)" % z(r))
# ab 5.39.0 nennt die Zeile die Zeiten (578) und kann viel später kommen, wenn die Uhr zuerst falsch ging: es zählt «bis», nicht die Zeit der Zeile
for zeile, soll in (("04:10:20  [sys]  Back after an unexpected end: MoveEye was off from 01:30 to 02:50 (80 min., power cut / crash) – now Watchful again", "01:30 bis 02:50"),
                    ("04:10:20  [sys]  Back after an unexpected end: MoveEye was off from 24.12. 23:30 to 25.12. 02:45 (3 h 15 min., power cut / crash) – now Watchful again", "23:30 bis 02:45")):
    nacht(seg=[], log="2026-12-24 21:00:00  [sys]  Armed\n2026-12-25 " + zeile + "\n"); r = bau(); ok(soll in z(r) and r["st"]["kind"] == "off", "Protokoll ab 5.39.0: %s (%s)" % (soll, z(r)))
nacht(seg=[], log="2026-12-24 21:00:00  [sys]  Armed\n2026-12-25 04:10:20  [sys]  Back after an unexpected end: MoveEye was off (power cut / crash, duration unknown) – now Watchful again\n")
r = bau(); ok("01:" not in z(r), "Protokoll ab 5.39.0: Dauer unbekannt, keine erfundene Zeit (%s)" % z(r))
d = nacht(seg=[]); p = os.path.join(d, "climate", "2026-12-25.json"); json.dump([x for x in json.load(open(p)) if not "03:00" < x[0] < "04:30"], open(p, "w"))
r = bau(); ok(r["st"]["kind"] == "off" and "ausgeschaltet" in z(r), "10-Minuten-Werte: Lücke ohne Protokoll = ausgeschaltet (%s)" % z(r))

d = nacht(seg=[]); [os.remove(p) for p in __import__("glob").glob(os.path.join(d, "climate", "*"))]; r = bau(name="neu")
ok(z(r) == "MoveEye war 11 h aus | 20:00 bis 07:00. Was da war, fehlt." and not r["band"]["prot"], "neues Gerät, lief in dieser Nacht gar nicht (%s)" % z(r)); nie_ruhig(r, "gar nicht gelaufen")

# --- der Merker --------------------------------------------------------------------------------------------------------
d = nacht(); LN.update(seg=[], m0=time.monotonic() - 9999); t0 = 1700000000.0
for i in range(31):
    ns["ln_mark"](t0 + 20 * i, (True, True, True))
ok(len(LN["seg"]) == 1 and LN["seg"][0][1] == t0 + 600, "gleich geblieben = eine Spanne (%s)" % LN["seg"])
ns["ln_mark"](t0 + 620, (True, True, False)); ok(len(LN["seg"]) == 2 and LN["seg"][0][1] == t0 + 620, "Tagebuch aus = neue Spanne ohne Lücke (%s)" % LN["seg"])
ns["ln_prev_run"]({"start": t0, "up": 660, "clean": False}); ns["ln_mark"](t0 + 5000, (True, True, True))
ok(LN["seg"][1][1] == t0 + 660 and LN["seg"][1][5] == "cut" and len(LN["seg"]) == 3, "Absturz: Ende aus run_state.json, danach neue Spanne (%s)" % LN["seg"])
s = ns["ln_spans"](t0, t0 + 5000); ok([o[2] for o in s["off"]] == ["cut"] and s["off"][0][0] == t0 + 660, "Lücke = aus (%s)" % s["off"])
LN["m0"] = time.monotonic(); ns["ln_mark"](t0 + 100, (True, True, True)); ok(LN["seg"][-1][1] == t0 + 5000, "Uhr geht nach (Start ohne Internet): warten, nichts verlieren")
LN["m0"] = time.monotonic() - 9999; ns["ln_mark"](t0 + 1000, (True, True, True)); ok(LN["seg"][-1][1] == t0 + 1000 and all(x[0] <= t0 + 1000 for x in LN["seg"]), "Uhr war falsch gestellt: Spannen der Zukunft weg (%s)" % LN["seg"])
ok(json.load(open(os.path.join(d, "lastnight.json")))["seg"], "Merker liegt auf der Karte")

# --- Rechte und Verweise -----------------------------------------------------------------------------------------------
RA = ns["role_allows"]
for p in ("/lastnight", "/api/lastnight"):
    ok(RA("family", p, "GET", {}) and RA("admin", p, "GET", {}) and not RA("kid", p, "GET", {}) and not RA("friend", p, "GET", {}), "Rechte wie die Aufnahmen: " + p)
ok('nav.nav a[href="/lastnight"]' in ns["USER_UI_HIDE"]["rec"], "ohne Recht «Aufnahmen» ist der Reiter ausgeblendet")
nacht([], msgs=[("person", 2, 41, "sent")]); ns["MSGLOG"]["items"] = None
sub = [x[1] for x in ns["NAV_SUB"]["history"]]; ok(sub == ["/lastnight", "/recordings", "/timeline", "/diary", "/messages", "/log"], "Unterreiter: alle alten in alter Reihenfolge, «Letzte Nacht» zuerst (%s)" % sub)
ok(ns["HELP_PAGE"].count("Letzte Nacht:</b>") == 1 and ns["HELP_PAGE"].count("Last night:</b>") == 1 and all("🌙 " in ns["HELP_X"][L] and "MoveEye" in ns["HELP_X"][L] for L in ("fr", "it", "rm")), "Anleitung in fünf Sprachen")
json.dump({"erg": erg, "saetze": saetze}, open(aus, "w"), ensure_ascii=False)
'''


def neueste():
    return max(glob.glob(os.path.join(REPO, "webcam_bewegung_*_*_*.py")), key=lambda p: [int(x) for x in re.findall(r"(\d+)_(\d+)_(\d+)\.py$", p)[0]])


WEGE = ["/diary", "/timeline", "/log", "/messages", "/recordings"]
PASSWORT = "Nacht-" + os.urandom(5).hex()
BREIT = "() => document.documentElement.scrollWidth - innerWidth"


def bild_svg(tier):
    """a drawn example picture (never a real photo): the night of the sketch with a fox or a person"""
    berge = ('<rect width="334" height="176" fill="#26313c"/><circle cx="282" cy="32" r="13" fill="#c9d3db"/><path d="M0 104 L28 62 L50 98 L80 48 L110 100 L142 66 L170 104 L206 56 L238 102 L268 70 L300 104 '
             'L334 74 V176 H0z" fill="#1b252e"/><path d="M0 118 Q90 98 180 116 T334 110 V176 H0z" fill="#3b4a45"/><path d="M0 146 Q120 128 334 148 V176 H0z" fill="#46574f"/>')
    fuchs = ('<g transform="translate(118,82)"><path d="M10 44 Q-22 48 -30 22 Q-12 24 -4 30 Q4 26 14 30z" fill="#c8763a"/><path d="M-30 22 Q-29 32 -21 38 Q-21 28 -18 25z" fill="#efe6da"/><path d="M8 30 Q30 20 58 26 '
             'L66 30 V46 Q36 52 10 46z" fill="#c8763a"/><path d="M12 42h7l-1 26h-5zM24 44h6l-1 24h-5zM50 44h6v24h-5zM60 42h6l1 26h-5z" fill="#8d4d22"/><path d="M56 30 L62 8 L70 15 L80 13 L86 4 L89 20 L104 31 '
             'Q90 40 74 38 L62 42z" fill="#c8763a"/><circle cx="86" cy="22" r="1.8" fill="#1b1b1d"/></g><rect x="80" y="76" width="152" height="82" rx="2" fill="none" stroke="#ffc850" stroke-width="2"/>')
    mensch = ('<g transform="translate(150,52)" fill="#8b98a3"><circle cx="18" cy="11" r="10"/><path d="M4 26 Q18 18 32 26 L35 62 H28 L27 98 H20 L18 68 L16 98 H9 L8 62 H1z"/></g>'
              '<rect x="138" y="46" width="60" height="110" rx="2" fill="none" stroke="#ffc850" stroke-width="2"/>')
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 334 176" width="1280" height="674">' + berge + (fuchs if tier else mensch) + "</svg>"


def starten(datei, tmp):
    """MoveEye in the test mode with one real example night in its folder (the night before now)"""
    import datetime as dt
    import socket
    import time
    import urllib.request
    cfg = os.path.join(tmp, "mw"); rec = os.path.join(cfg, "recordings", "diary"); os.makedirs(rec)
    json.dump({"cfg": {"source": "demo", "sim_on": False, "sim_url": "http://127.0.0.1:9", "sim_auto": False, "sim_autostart": False, "sim_autostart_v2": False, "sim_autoupd": False, "update_url": "",
                       "lang": "de", "desktop_notice": False, "setup_done": True, "https_extra": False, "tours_auto": False, "news_popup": False, "detection_on": False, "diary_on": True}},
              open(os.path.join(cfg, "motionwatch_settings.json"), "w"))
    n = dt.datetime.now(); e = n.replace(hour=7, minute=0, second=0, microsecond=0); a = e - dt.timedelta(hours=11)
    f = min(a + dt.timedelta(hours=7, minutes=12), a + (min(n, e) - a) / 2); name = f.strftime("%Y%m%d_%H%M%S") + "_fox_0000aa.jpg"
    import cv2
    import numpy as np
    cv2.imwrite(os.path.join(rec, name), np.full((180, 320, 3), 60, np.uint8))
    json.dump([{"id": "0000aa", "label": "fox", "kind": "animal", "start": f.isoformat(timespec="seconds"), "end": (f + dt.timedelta(seconds=18)).isoformat(timespec="seconds"),
                "dur": 18, "conf": 0.9, "img": name, "fav": False}], open(os.path.join(cfg, "sightings.json"), "w"))
    json.dump({"seg": [[a.timestamp() - 7200, a.timestamp() + 60, 0, 1, 1, ""], [a.timestamp() + 60, n.timestamp() + 7200, 1, 1, 1, ""]]}, open(os.path.join(cfg, "lastnight.json"), "w"))
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]
    env = dict(os.environ, MOTIONWATCH_HOME=os.path.join(tmp, "home2"), NO_PROXY="127.0.0.1,localhost", no_proxy="127.0.0.1,localhost")
    p = subprocess.Popen([sys.executable, datei, "--headless", "--demo", "--port", str(port), "--bind", "127.0.0.1", "--config", cfg, "--web-password", PASSWORT],
                         stdout=open(os.path.join(tmp, "log.txt"), "w"), stderr=subprocess.STDOUT, cwd=tmp, env=env)
    op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    for _ in range(240):
        if p.poll() is not None:
            raise SystemExit("MoveEye hat sich beendet:\n" + open(os.path.join(tmp, "log.txt"), errors="replace").read()[-2000:])
        try:
            op.open("http://127.0.0.1:%d/manifest.webmanifest" % port, timeout=2); return p, "http://127.0.0.1:%d" % port, f.strftime("%H:%M")
        except Exception:
            time.sleep(1)
    p.kill(); raise SystemExit("MoveEye antwortet nicht")


def seite(datei, saetze, ok, bilder, tmp):
    from playwright.sync_api import sync_playwright
    proc, base, uhr = starten(datei, tmp)
    fall = {"n": None, "bild404": False}
    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])

            def neu(breite, hoch, stil="kacheln", hell=True, lang="de"):
                ctx = br.new_context(viewport={"width": breite, "height": hoch}, is_mobile=breite < 700, has_touch=True, device_scale_factor=2 if bilder and breite < 700 else 1,
                                     http_credentials={"username": "admin", "password": PASSWORT}, locale="de-CH")
                ctx.add_init_script("try{if(!sessionStorage.getItem('ln')){sessionStorage.setItem('ln','1');localStorage.setItem('mw-lang','%s');localStorage.setItem('mw-stil','%s');localStorage.setItem('mw-theme','%s');"
                                    "localStorage.setItem('mw-tours-seen','[\"live\",\"protect\",\"history\",\"settings\",\"sim\",\"more\",\"cams\",\"tools\",\"play\"]')}}catch(e){}"
                                    "document.addEventListener('DOMContentLoaded',()=>{const s=document.createElement('style');s.textContent='#g2-ov,#g2-spot,#g2-bub,#gd-card,.g2-tt{display:none!important}';"
                                    "document.head.appendChild(s)});" % (lang, stil, "light" if hell else "dark"))
                pg = ctx.new_page(); pg.set_default_timeout(15000); fehler = []
                pg.on("pageerror", lambda e: fehler.append(str(e)[:200]))

                def antwort(route):                               # the examples of part A (made by ln_build itself), the real answer without one
                    if not fall["n"]:
                        return route.continue_()
                    L = re.search(r"lang=(\w+)", route.request.url).group(1); j = json.loads(json.dumps(saetze[fall["n"]][L]))
                    if j["pic"]:
                        j["pic"].pop("file", None)
                    route.fulfill(content_type="application/json", body=json.dumps(j))

                def bild(route):
                    if not fall["n"]:
                        return route.continue_()
                    if fall["bild404"]:
                        return route.fulfill(status=404, body="")
                    route.fulfill(content_type="image/svg+xml", body=bild_svg("fox" in route.request.url))
                pg.route(re.compile(r"/api/lastnight\?"), antwort); pg.route(re.compile(r"/(diary/img|rec/thumb|api/messages/img)/"), bild)
                return ctx, pg, fehler

            def auf(pg, n=None):
                fall["n"] = n; pg.goto(base + "/lastnight", wait_until="domcontentloaded"); pg.wait_for_selector("#ln-c .ln-hero"); pg.wait_for_timeout(700)

            def txt(pg, sel):
                return [x.replace("\u00a0", " ") for x in pg.eval_on_selector_all(sel, "l => l.map(e => e.textContent)")]
            # --- 1: the real way on the phone: the tab, the page, every way on, back to Live
            ctx, pg, fehler = neu(390, 844)
            pg.goto(base + "/more", wait_until="domcontentloaded"); pg.wait_for_timeout(900)
            pg.eval_on_selector('header nav.nav a[href="/lastnight"]', "a => a.click()"); pg.wait_for_selector("#ln-c .ln-hero")
            ok(pg.url.endswith("/lastnight") and "Fuchs um " + uhr in txt(pg, ".ln-hero h3")[0], "Reiter «Verlauf» öffnet «Letzte Nacht» mit den echten Daten (%s)" % txt(pg, ".ln-hero h3"))
            ok(txt(pg, "#ln-t") == ["Letzte Nacht"], "Titel")
            ok(pg.eval_on_selector(".ln-pic img", "i => i.complete && i.naturalWidth > 0"), "das Bild aus dem Tagebuch ist da")
            subs = pg.eval_on_selector_all("header nav.subnav > a", "l => l.map(a => a.getAttribute('href'))")
            ok(subs == ["/lastnight", "/recordings", "/timeline", "/diary", "/messages", "/log"], "Unterreiter: alle bisherigen Wege da (%s)" % subs)
            ok(pg.eval_on_selector_all("a.ln-k", "l => l.map(a => a.getAttribute('href'))") == WEGE, "«Alles ansehen»: fünf Wege")
            for w in WEGE:
                auf(pg); pg.click('a.ln-k[href="%s"]' % w); pg.wait_for_url("**" + w); ok(True, "Feld führt auf " + w)
            auf(pg); pg.click("#ln-rep"); pg.wait_for_selector(".fx-win .ln-rep"); pg.wait_for_timeout(400)
            ok("Nachtbericht" in txt(pg, ".fx-win .fx-bar b")[0] and pg.is_visible(".fx-win .fx-x"), "Nachtbericht als Fenster mit ×")
            pg.click(".fx-win .fx-x"); pg.wait_for_selector(".fx-win", state="detached"); ok(True, "× schliesst den Nachtbericht")
            r = pg.eval_on_selector("#ln-x", "e => { const r = e.getBoundingClientRect(); return [r.width, r.height]; }"); ok(min(r) >= 44, "× ist 44 px gross (%s)" % r)
            pg.click("#ln-x"); pg.wait_for_url(base + "/"); ok(True, "× führt auf Live")
            ok(not fehler, "keine JS-Fehler %s" % fehler[:2]); ctx.close()
            # --- 2: every example
            ctx, pg, fehler = neu(390, 844)
            for n in saetze:
                auf(pg, n); s = saetze[n]["de"]
                ok(txt(pg, ".ln-hero h3")[0] == s["st"]["title"].replace("\u00a0", " ") and pg.evaluate(BREIT) <= 0 and bool(pg.query_selector(".ln-pic")) == bool(s["pic"]), "Beispiel «%s»: Satz, Bild, Breite" % n)
                if bilder:
                    pg.screenshot(path=os.path.join(bilder, "fall_%s.png" % n), full_page=True)
            auf(pg, "fuchs")
            folge = pg.evaluate("""() => [".ln-h", ".ln-pic", ".ln-hero .t", ".ln-s", ".ln-band", ".ln-d", ".ln-g"].map(s => document.querySelector(s).getBoundingClientRect().top)""")
            ok(folge == sorted(folge) and len(set(folge)) == 7, "Reihenfolge wie die Skizze: Titel, Bild, Satz, Band, drei Felder, Alles ansehen")
            ok(txt(pg, ".ln-g b") == ["Nachtbericht", "Tagebuch", "Zeitleiste", "Protokoll", "Nachrichten", "Aufnahmen"], "sechs Felder in der Reihenfolge der Skizze")
            ok(txt(pg, ".ln-leg span") == ["Schutz an", "Tier", "Alarm"] and txt(pg, ".ln-lbs span") == ["03:12 Fuchs"], "Legende und Beschriftung am Band")
            ok(txt(pg, ".ln-d small") == ["Alarme", "Akku", "Tiefste"] and txt(pg, ".ln-d b") == ["0", "86 → 71 %", "8 °C"], "drei Felder (%s)" % txt(pg, ".ln-d b"))
            auf(pg, "nichts"); ok(txt(pg, ".ln-d small") == ["Alarme"], "ohne Akku und Temperatur nur «Alarme»")
            auf(pg, "alarm"); ok(pg.get_attribute(".ln-b.bl", "href").startswith("/recordings?open=person_"), "«Aufnahme ansehen» öffnet die Aufnahme")
            auf(pg, "tagebuch"); ges = []; pg.on("request", lambda q: ges.append(q.post_data) if q.url.endswith("/api/set") else None); fall["n"] = "tagebuch2"
            pg.click("#ln-dia"); pg.wait_for_selector("#ln-dia", state="detached")
            ok(any("diary_on" in (x or "") and "true" in x for x in ges) and "war aus" in txt(pg, ".ln-hero p")[0], "«Tagebuch einschalten» schaltet ein, die Nacht bleibt ohne Angaben (%s)" % ges)
            fall["bild404"] = True; auf(pg, "fuchs"); pg.wait_for_selector(".ln-rund"); ok(not pg.query_selector(".ln-pic") and "Fuchs" in txt(pg, ".ln-hero h3")[0], "Bild fehlt: Feld mit Symbol statt kaputtem Bild"); fall["bild404"] = False
            ok(not fehler, "keine JS-Fehler %s" % fehler[:2]); ctx.close()
            # --- 3: styles, light / dark, phone / iPad, languages
            for stil in ("classic", "apple", "kacheln"):
                for hell in (True, False):
                    for b, h in ((390, 844), (820, 1180)):
                        ctx, pg, fehler = neu(b, h, stil, hell); schlecht = []
                        for n in ("fuchs", "alarm", "aus"):
                            auf(pg, n); br_ = pg.evaluate(BREIT)
                            kon = pg.evaluate("""() => { const lum = c => { const v = c.match(/[\\d.]+/g).slice(0, 3).map(x => { x /= c.startsWith("color(") ? 1 : 255; return x <= .03928 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4; });
                                return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; }; const bg = e => { for (; e; e = e.parentElement) { const c = getComputedStyle(e).backgroundColor; if (!/, 0\\)$|transparent/.test(c)) return c; } return "rgb(0,0,0)"; };
                                return [...document.querySelectorAll(".ln-hero h3,.ln-hero p,.ln-d b,.ln-d small,.ln-k b,.ln-k small,.ln-tk span,.ln-leg span,.ln-s,.ln-b")].map(e => { const a = lum(getComputedStyle(e).color), b = lum(bg(e));
                                return [(Math.max(a, b) + .05) / (Math.min(a, b) + .05), e.textContent.slice(0, 20)]; }).filter(x => x[0] < 4.4); }""")
                            if br_ > 0 or kon:
                                schlecht.append((n, br_, kon[:3]))
                            if bilder:
                                pg.screenshot(path=os.path.join(bilder, "%s_%s_%d_%s.png" % (stil, "hell" if hell else "dunkel", b, n)), full_page=True)
                        ok(not schlecht and not fehler, "%s %s %d px: Breite, Kontrast, keine JS-Fehler %s %s" % (stil, "hell" if hell else "dunkel", b, schlecht, fehler[:2])); ctx.close()
            for L in ("en", "fr", "it", "rm"):
                ctx, pg, fehler = neu(390, 844); zu = []
                for n in ("aus", "alarm", "bisher"):
                    auf(pg, n)
                    if n == "aus":                                # as the language menu does it: the sentences follow without a reload
                        pg.evaluate("(L) => { LANG = L; localStorage.setItem('mw-lang', L); applyI18n(); }", L); pg.wait_for_timeout(700)
                    if pg.evaluate(BREIT) > 0 or txt(pg, ".ln-hero h3")[0] != saetze[n][L]["st"]["title"].replace("\u00a0", " "):
                        zu.append(n)
                ok(not zu and not fehler and txt(pg, "#ln-t")[0] not in ("Letzte Nacht", ""), "%s: Seite in der Sprache, passt in die Breite %s" % (L, zu)); ctx.close()
            br.close()
    finally:
        proc.terminate()
        try:
            proc.wait(10)
        except Exception:
            proc.kill()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--ohne-browser", action="store_true")
    ap.add_argument("--bilder", default="")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei) if a.datei else neueste()
    print("Letzte Nacht mit %s" % os.path.basename(datei), flush=True)
    rot = [0, 0]

    def ok(b, t):
        rot[1] += 1
        if not b:
            rot[0] += 1
        print(("  ok   " if b else "  ROT  ") + t, flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_letztenacht_")
    try:
        lauf, aus = os.path.join(tmp, "lauf.py"), os.path.join(tmp, "aus.json")
        open(lauf, "w", encoding="utf-8").write(LAUF)
        env = dict(os.environ, MOTIONWATCH_HOME=os.path.join(tmp, "home"), TZ="Europe/Zurich")
        p = subprocess.run([sys.executable, lauf, datei, os.path.join(tmp, "naechte"), aus], env=env, cwd=tmp, capture_output=True, text=True, timeout=300)
        if p.returncode or not os.path.isfile(aus):
            print(p.stdout[-1500:], p.stderr[-3000:]); print("ROT: der Lauf brach ab"); return 1
        j = json.load(open(aus, encoding="utf-8"))
        for b, t in j["erg"]:
            ok(b, t)
        de = {n: v["de"]["st"]["title"] + v["de"]["st"]["sub"] for n, v in j["saetze"].items()}
        for L in ("en", "fr", "it", "rm"):                       # no sentence stays German or English, no open {placeholder}
            t = {n: v[L]["st"]["title"] + v[L]["st"]["sub"] for n, v in j["saetze"].items()}
            gleich = [n for n in t if t[n] == de[n] or "{" in t[n] or (L != "en" and t[n] == j["saetze"][n]["en"]["st"]["title"] + j["saetze"][n]["en"]["st"]["sub"])]
            ok(not gleich, "%s: alle %d Sätze übersetzt %s" % (L, len(t), gleich))
        if not a.ohne_browser:
            seite(datei, j["saetze"], ok, a.bilder, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("\n%s: %d Prüfungen, %d rot" % ("ROT" if rot[0] else "GRÜN", rot[1], rot[0]))
    return 1 if rot[0] else 0


if __name__ == "__main__":
    sys.exit(main())
