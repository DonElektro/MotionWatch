#!/usr/bin/env python3
"""Test «🎒 Folge mir» (MoveEye Teil 639zzzzzzzzzzzzzzf, Besitzer 21.12.2026) – ohne Simulator, ohne Kamera:

  A) im eigenen Prozess (Programmdatei geladen, der Teil kommt aus der Zusatz-ZIP):
     1. fm_selftest (Spur ohne Abkürzung, 3 m warten, Schritttempo, verloren 20 m + Halt, Hindernis, steil / kippt / zu schwer,
        Warnung 15 m, andere Leute, Verdrahtung)
     2. kleine Welt (fm_drive_world): Haarnadel-Kurve (180°) ohne Abkürzung, du bleibst stehen = er wartet im Abstand (eingestellt
        2 / 6 m), du kommst zurück = er fährt nicht rückwärts, Tempo nie über fm_vmax
     3. Betrieb mit nachgemachtem Simulator (Lage + Sensoren wie mover_pose, Bilder mit Personen wie 415) – Prüfung 22.12.2026:
        R1 Start nur in der Simulation mit Mover (echter Mover: Knopf / API, QR-Karte, Markier-Karte, Pi-Fenster abgelehnt, kein
        Schalter daran vorbei), R2 Not-Aus / Transportmodus / Störung / Simulation aus während der Fahrt = ganz beendet, nach
        «Freigeben» kein Anfahren, G1 Kamera ohne Bild / Fehler in der Hindernis-Prüfung / Erkennung aus = Halt, G2 NaN / fehlende
        Sensorfelder = Halt (ein kaputtes Feld verwirft die anderen nicht), G4 fremde Person nach «verloren» nicht übernommen
        (andere Kleidung, zu weit weg, nachts, Wärmebild), G5 Schutz danach mit Countdown, G7 Hand-Fahrt pausiert bis «Weiter» /
        Karte, G8 Quad gesperrt, G9 reset gegen step, Totmann der echten Mover-Schleife (070) bei hängendem Faden
     3b. G3 verloren: nie näher als der Abstand an den letzten Ort; G6 20-m-Grenze ab Kilometerstand 0,0
     4. Rechte: Familie (Recht «head») ja, Kind / Gast nein; Pi-Fenster (nachgemachtes tkinter): Fenster, Start / Stopp, ×
  B) MoveEye ohne Fenster (Demo-Kamera, kein Rover): /folge, /api/folge (Zustand, Start ohne Fahrzeug = Fehler in der Sprache),
     Mehr › Unterwegs mit «🎒 Folge mir», Anleitung «folge-mir» in 5 Sprachen, Einstellungen fm_* im Schema (Mover, «Folge mir ▸»)

  C) mit --browser: die Seite /folge im Browser (Handy 390 px + iPad) im Zustand «pausiert»: «▶ Weiter» sichtbar, Klick schickt
     «resume», Knopf verschwindet, Stopp geht weiter, keine JS-Fehler (der Zustand wird der Seite vorgesetzt)

  python3 werkzeuge/folge_mir_test.py [--datei X.py] [--nur-a] [--browser]
"""
import argparse
import glob
import json
import math
import os
import re
import shutil
import sys
import tempfile
import types
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
FEHLER = []


def ok(cond, what):
    (FEHLER.append(what) if not cond else None)
    print(("  ✓ " if cond else "  ✗ ") + what, flush=True)


def neueste():
    return sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                  key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1]


def lade(datei):
    os.environ["MOTIONWATCH_HOME"] = tempfile.mkdtemp(prefix="fm_test_")
    ns = {"__name__": "mw_fm_test", "__file__": os.path.abspath(datei)}
    exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
    return ns


class Tr:
    """a person track like 410 (box in picture pixels, id, distance)"""
    def __init__(self, i, box, d):
        self.id, self.box, self.dist = i, box, d


def fake_tk():
    """a tiny tkinter: widgets remember their options and commands"""
    m = types.ModuleType("tkinter")
    made = []

    class W:
        def __init__(self, *a, **k):
            self.k = dict(k); made.append(self)

        def pack(self, *a, **k):
            return None

        def config(self, **k):
            self.k.update(k)
        configure = config

        def title(self, t):
            self.k["title"] = t

        def winfo_exists(self):
            return not self.k.get("_gone")

        def after(self, ms, fn):
            self.k["_after"] = fn

        def destroy(self):
            self.k["_gone"] = True
    for n in ("Toplevel", "Label", "Frame", "Button"):
        setattr(m, n, type(n, (W,), {}))
    m.made = made
    return m


def teil_a(datei):
    print("A) im eigenen Prozess")
    ns = lade(datei)
    g = ns
    print("1. Selbsttest des Teils")
    try:
        ok(True, "fm_selftest: " + g["fm_selftest"]())
    except AssertionError as e:
        ok(False, f"fm_selftest: {e}")
    print("2. kleine Welt")
    FmKern, world, segd = g["FmKern"], g["fm_drive_world"], g["_fm_seg_dist"]
    hair = [(0.0, 4.0), (0.0, 18.0), (6.0, 18.0), (6.0, 4.0)]       # hairpin: up, across, back down
    k, log = world(hair, 1.1, T=60)
    off = max(segd(e[2][:2], [(0.0, 0.0)] + hair) for e in log[20:])
    ok(off < 1.0, f"Haarnadel-Kurve: bleibt auf deiner Spur ({off:.2f} m daneben, quer hinüber wären 6 m)")
    for d_ in (2.0, 6.0):
        k, log = world([(0.0, 4.0), (0.0, 20.0)], 1.0, kern=FmKern(dist=d_), T=40)
        gap = math.dist(log[-1][1], log[-1][2][:2])
        ok(log[-1][5] == "wait" and abs(gap - d_) < 0.9, f"du stehst: wartet im Abstand {d_:.0f} m ({gap:.2f} m)")
    k, log = world([(0.0, 4.0), (0.0, 16.0), (0.0, 6.0)], 1.0, T=40)       # you come back towards the rover
    ok(min(e[3] for e in log) >= 0.0, "kommst du zurück: er fährt nie rückwärts")
    k, log = world([(0.0, 4.0), (0.0, 60.0)], 3.0, kern=FmKern(vmax=0.8), T=25)
    ok(max(e[3] for e in log) <= 0.8 + 1e-9 and any(x["k"] == "far" for e in log for x in e[7]),
       "Höchsttempo 0,8 m/s eingestellt: nie schneller; du läufst davon = Warnung «far»")
    ok(abs(FmKern(vmax=5.0).vmax - 1.4) < 1e-9, "fm_vmax über Schritttempo wird auf 1,4 m/s begrenzt")

    print("3. Betrieb mit nachgemachtem Simulator (Lage + Sensoren wie mover_pose, Bilder wie 415)")
    import time as _t
    import numpy as np
    FM, CFG, MOVER, SIM, ERK = g["FM"], g["CFG"], g["MOVER"], g["SIM"], g["ERK"]
    drives, beeps, pushes, wakes = [], [], [], []
    echt_drive = g["mover_drive"]
    g["mover_drive"] = lambda v, w, who="web": (drives.append((round(v, 3), round(w, 3), who, _t.time())), True)[1]
    g["sound_play"] = lambda *a, **k: (beeps.append(a[0] if a else ""), (True, ""))[1]
    g["_fm_push"] = lambda txt, **kw: pushes.append(txt.format(**kw) if kw else txt)
    g["save_settings"] = lambda *a, **k: None
    g["light_set"] = lambda *a, **k: (True, "")
    g["mover_sim_wake"] = lambda: wakes.append(1)
    g["push_alert"] = lambda *a, **k: None
    g["push_protect_on"] = lambda *a, **k: None
    g["rehearsal_on_arm"] = lambda *a, **k: None
    g["refscan_on_armed"] = lambda *a, **k: None
    g["servo_pos"] = lambda: (50.0, 50.0)
    g["manual_active"] = lambda: False
    PW, PH = 640, 360
    ROT, BLAU = (30, 30, 220), (220, 60, 30)                # BGR: your clothes, a stranger's

    def bild(*leute):
        """a picture with the upper bodies in their colours: [(box, colour)]"""
        im = np.full((PH, PW, 3), 90, np.uint8)
        for (x, y, w, h), col in leute:
            im[y:y + h, x:x + w] = col
        return im

    class Welt:
        """what the simulator (place, sensors) and the camera loop (pictures with persons) deliver, 20 × a second"""
        def __init__(self):
            self.pose = {"x": 0.0, "y": 0.0, "yaw": 0.0, "odo": 0.0, "pitch": 0.0, "roll": 0.0, "obst": [4.0, 4.0, 4.0], "load_kg": 0.0,
                         "stall": False, "vmax": 0.8, "track": 0.74, "hand": False, "quad": False}
            self.leute, self.small, self.sim, self.cam, self.mover, self.an = [], bild(), True, True, True, True
            import threading
            threading.Thread(target=self.lauf, daemon=True).start()

        def lauf(self):
            while self.an:
                if self.sim:
                    SIM.update(ok=True, mover=self.mover, follower=False, t=_t.time(), mover_pose=g["_mover_pose"](dict(self.pose)) if self.mover else None)
                if self.cam:
                    ERK["small"] = self.small
                    g["_fm_frame"](list(self.leute), [], PW, PH, _t.time())
                _t.sleep(0.05)

    def warte(cond, s=3.0):
        t_ = _t.time()
        while _t.time() - t_ < s:
            if cond():
                return True
            _t.sleep(0.05)
        return bool(cond())

    def faehrt(seit):
        return [d for d in drives if d[2] == "follow" and d[3] >= seit and (abs(d[0]) > 0.01 or abs(d[1]) > 0.01)]

    SIM_ONLY = g["FM_SIM_ONLY"]
    CFG.update(detection_on=True, ai_enabled=True, sim_on=False, servo_estop=False, kopf_transport=False, fm_vehicle="mover", mover_mode="auto",
               fm_dist=3.0, fm_night=False, armed=True, arm_delay=0.0)
    g["ARM"]["at"] = 0.0
    # R1 «Hardware später»: a real mover (motor driver found) never starts - button / API, QR card, marker card, Pi window
    MOVER.update(avail=True, test=False, hw=True)
    ok(g["fm_block"]() == ("real", SIM_ONLY) and g["fm_start"]("test") == (False, SIM_ONLY), "echter Mover gefunden: Start abgelehnt («nur im Simulator»)")
    ok("Simulator" in g["tr"](SIM_ONLY, "de") and "Abstandssensoren" in g["tr"](SIM_ONLY, "de") and all(g["tr"](SIM_ONLY, L) != SIM_ONLY for L in ("de", "fr", "it", "rm")),
       "der Grund steht in 5 Sprachen da: " + g["tr"](SIM_ONLY, "de"))
    ok(g["fm_qr"]({"name": "Folge"}) == (False, SIM_ONLY) and not FM["on"], "echter Mover: QR-Karte «M» startet nicht")
    a_ = Tr(7, (300, 100, 40, 120), 5.0)
    g["MK"]["ses"] = {"card": {"size": "a4"}, "t0": _t.time(), "last_obs": {"t": _t.time(), "cx": 0.5, "cy": 0.4, "side": 60.0, "w": 1280}}
    FM["stop_t"] = 0.0
    g["_fm_frame"]([a_], [], PW, PH, _t.time())
    ok(not FM["on"] and g["MK"]["ses"].get("fm_seen"), "echter Mover: Markier-Karte zeigen startet nicht")
    g["MK"]["ses"] = None
    st_ = g["fm_state"]("de")
    ok(st_["vehicle_ok"] is False and st_["block"] == "real" and "nur im Simulator" in st_["vehicle_err"], "Zustand für die Seite: Knopf erklärt («nur im Simulator»)")
    for k_, v_ in (("mover_sim_show", True), ("fm_card", True), ("dev_mode", True), ("operator_mode", False)):
        CFG[k_] = v_
    MOVER.update(avail=True, test=True)
    ok(g["fm_start"]("test")[0] is False, "kein Schalter führt daran vorbei (Test-Stick, Entwickler-Schalter)")
    MOVER.update(test=False)
    W = Welt()
    CFG["sim_on"] = True
    W.mover = False
    _t.sleep(0.2)
    r_ = g["fm_start"]("test")
    ok(r_[0] is False and "switched on" in r_[1] and wakes and g["fm_state"]()["wake"], "Simulator ohne Mover: kein Start, der Mover wird dort eingeschaltet («nochmals Start»)")
    W.mover = True
    _t.sleep(0.2)
    CFG["servo_estop"] = True
    ok(g["fm_start"]("test")[0] is False, "Not-Aus: kein Start")
    CFG["servo_estop"] = False
    # G8 Quad: locked until the simulator says it is connected
    CFG["fm_vehicle"] = "quad"
    r_ = g["fm_start"]("test")
    ok(r_[0] is False and g["fm_block"]()[0] == "quad" and "Roboter-Labor" in g["tr"](r_[1], "de"), "Quad gewählt, nicht angebunden: gesperrt («folgt mit dem Quad im Roboter-Labor»)")
    ch = dict(g["_tcp_639zzzzzzzzzzzzzzf"]("fm_vehicle"))
    ok("quad" in ch and "🔒" in ch["quad"], "Quad bleibt in der Auswahl sichtbar (🔒)")
    W.pose["quad"] = True
    _t.sleep(0.2)
    ok(g["fm_block"]() == ("", ""), "Quad angebunden (mover_pose quad): erlaubt – die Schnittstelle bleibt")
    W.pose["quad"] = False
    CFG["fm_vehicle"] = "mover"
    # start in the simulation; the protection pauses; the head
    ok(g["is_armed"](), "vorher: Schutz an")
    W.small, W.leute = bild(((300, 100, 40, 120), ROT), ((420, 90, 40, 130), BLAU)), [a_, Tr(9, (420, 90, 40, 130), 4.0)]
    ok(g["fm_start"]("test") == (True, ""), "Start in der Simulation mit Mover")
    ok(not g["is_armed"](), "während «Folge mir»: Schutz pausiert (keine Alarme)")
    ok("follow" in g["kopf_claims"]() and g["kopf_owner"]() in ("manual", "follow") and g["kopf_track_blocked"](), "der Kopf gehört «follow», 410 folgt nicht der grössten Person")
    g["kopf_may"] = lambda who, sim_lock=True: True
    fs = g["fm_sim_state"]()
    ok(fs["on"] and fs["vehicle"] == "mover" and fs["full"] == 1.4, "Zustand «follow» an den Simulator, mit dem Höchsttempo «full» = fm_vmax (1,4 m/s)")
    CFG["fm_vmax"] = 0.9
    ok(g["fm_sim_state"]()["full"] == 0.9, "fm_vmax 0,9 eingestellt: «full» 0,9")
    CFG["fm_vmax"] = 1.4
    ok(warte(lambda: len(FM["persons"]) == 2), "die Personen für die Seite (Kästchen 0..1)")
    ok(g["fm_select"](0.5, 0.45) == (True, ""), "antippen")
    ok(warte(lambda: FM["tid"] == 7 and FM["tap"] is None), f"angetippt = Person #7 ({FM['tid']})")
    ok(warte(lambda: FM["others"] == 1), "die andere Person zählt als «andere Leute»")
    t_ = _t.time()
    ok(warte(lambda: faehrt(t_) and FM["state"] == "follow"), f"die Schleife fährt dir nach ({FM['state']} {FM['why']})")
    ok(all(abs(d[0]) <= 1.0 and abs(d[1]) <= 1.0 for d in drives), "Befehle bleiben in -1 … 1 (Ketten-Anteil vom gemeldeten Tempo)")
    ok(FM.get("sig") is not None, "deine Kleidung ist gemerkt (Farben des Oberkörpers)")
    # camera: somebody close straight ahead = obstacle
    W.leute = [a_, Tr(11, (305, 60, 30, 300), 0.9)]
    ok(warte(lambda: FM["cam_obst"] is not None and FM["cam_obst"] < 0.7 and FM["state"] == "halt" and FM["why"] == "obstacle"),
       f"Kamera: fremde Person dicht vor dem Rover = Hindernis, Halt ({FM['cam_obst']} m, {FM['state']} {FM['why']})")
    W.leute = [a_]
    W.small = bild(((300, 100, 40, 120), ROT))
    ok(warte(lambda: FM["state"] == "follow", 4.0), "frei: fährt weiter")
    # R2 Not-Aus while driving: ended altogether; after «Freigeben» nothing drives
    pushes.clear(); beeps.clear()
    CFG["servo_estop"] = True
    ok(warte(lambda: not FM["on"], 1.0), "Not-Aus während der Fahrt: «Folge mir» ist ganz beendet")
    ok(drives[-1][:3] == (0.0, 0.0, "follow"), "letzter Befehl: Stopp")
    ok(any("Follow me ended" in p_ and "emergency" in p_.lower() or "Not-Aus" in p_ for p_ in pushes) and "beeplow" in beeps, f"Push + Ton zum Ende ({pushes})")
    CFG["servo_estop"] = False
    t_ = _t.time()
    _t.sleep(1.2)
    ok(not FM["on"] and not faehrt(t_) and not [d for d in drives if d[3] >= t_], "nach «Freigeben»: nichts fährt von selbst – nur ein neuer Start")
    ok(g["fm_state"]("de")["events"][0]["txt"].startswith("beendet"), "die Seite zeigt «beendet: Not-Aus»")
    for was, an, aus in (("Transportmodus", lambda: CFG.update(kopf_transport=True), lambda: CFG.update(kopf_transport=False)),
                         ("Störung des Servotreibers", lambda: g["SRV"].update(fault="i2c"), lambda: g["SRV"].update(fault="")),
                         ("Simulation ausgeschaltet", lambda: CFG.update(sim_on=False), lambda: CFG.update(sim_on=True))):
        ok(g["fm_start"]("test")[0] and warte(lambda: FM["state"] == "follow"), f"neuer Start ({was})")
        an()
        ok(warte(lambda: not FM["on"], 1.0), f"{was}: «Folge mir» beendet")
        aus()
        t_ = _t.time(); _t.sleep(0.6)
        ok(not FM["on"] and not [d for d in drives if d[3] >= t_], f"{was} vorbei: kein Anfahren")
    # G1 camera without a picture / fault in the picture hook = halt (not «lost, 20 m on»)
    ok(g["fm_start"]("test")[0] and warte(lambda: FM["state"] == "follow"), "neuer Start")
    pushes.clear()
    W.cam = False
    ok(warte(lambda: FM["state"] == "halt" and FM["why"] == "camera", 2.5), f"Kamera ohne Bild: Halt «camera» ({FM['state']} {FM['why']})")
    t_ = _t.time(); _t.sleep(2.5)
    ok(not faehrt(t_) and FM["state"] == "halt" and FM["why"] == "camera", "ohne Bild fährt er nicht der Spur nach (kein «verloren, 20 m blind»)")
    ok("No camera picture - stopped" in pushes, "Push «Kein Kamerabild»")
    W.cam = True
    ok(warte(lambda: FM["state"] == "follow", 4.0), f"Bilder kommen wieder: fährt weiter ({FM['state']} {FM['why']})")
    echt_obst = g["_fm_cam_obst"]
    g["_fm_cam_obst"] = lambda *a, **k: 1 / 0
    ok(warte(lambda: FM["state"] == "halt" and FM["why"] == "camera", 2.5), "Fehler in der Hindernis-Prüfung der Kamera: Halt")
    g["_fm_cam_obst"] = echt_obst
    ok(warte(lambda: FM["state"] == "follow", 4.0), "Hindernis-Prüfung arbeitet wieder: weiter")
    CFG["ai_enabled"] = False
    ok(warte(lambda: FM["state"] == "halt" and FM["why"] == "camera", 2.5), "Personen-Erkennung ausgeschaltet: Halt")
    CFG["ai_enabled"] = True
    ok(warte(lambda: FM["state"] == "follow", 4.0), "Erkennung wieder an: weiter")
    # G2 broken / missing sensor values = halt, never «free»; one broken field does not throw the others away
    mp = g["_mover_pose"]({"x": 1.0, "y": 2.0, "yaw": 3.0, "odo": 4.0, "pitch": float("nan"), "roll": None, "obst": [float("nan"), None, "x", 0.3], "stall": False, "vmax": 0.8})
    ok(mp is not None and mp["x"] == 1.0 and mp["pitch"] is None and mp["roll"] is None and mp["obst"] == [None, None, None, 0.3] and mp["vmax"] == 0.8,
       f"_mover_pose: ein kaputtes Feld verwirft die anderen nicht, bleibt aber als «kaputt» stehen ({mp})")
    for name, kaputt, heil, why in (("Abstandssensor NaN", lambda: W.pose.update(obst=[float("nan"), 4.0, 4.0]), lambda: W.pose.update(obst=[4.0, 4.0, 4.0]), "obstacle"),
                                    ("Abstandssensor fehlt (None)", lambda: W.pose.update(obst=[4.0, None, 4.0]), lambda: W.pose.update(obst=[4.0, 4.0, 4.0]), "obstacle"),
                                    ("Feld «obst» fehlt", lambda: W.pose.pop("obst"), lambda: W.pose.update(obst=[4.0, 4.0, 4.0]), "sensor"),
                                    ("Neigung NaN", lambda: W.pose.update(pitch=float("nan")), lambda: W.pose.update(pitch=0.0), "sensor"),
                                    ("Feld «roll» fehlt", lambda: W.pose.pop("roll"), lambda: W.pose.update(roll=0.0), "sensor"),
                                    ("Neigung unplausibel (400°)", lambda: W.pose.update(pitch=400.0), lambda: W.pose.update(pitch=0.0), "sensor"),
                                    ("Feld «stall» fehlt", lambda: W.pose.pop("stall"), lambda: W.pose.update(stall=False), "sensor"),
                                    ("Tempo «vmax» fehlt", lambda: W.pose.pop("vmax"), lambda: W.pose.update(vmax=0.8), "sensor"),
                                    ("Ort «x» NaN", lambda: W.pose.update(x=float("nan")), lambda: W.pose.update(x=0.0), "sensor")):
        kaputt()
        hält = warte(lambda: FM["state"] == "halt" and FM["why"] == why, 2.0)
        t_ = _t.time(); _t.sleep(0.4)
        ok(hält and not faehrt(t_), f"{name}: Halt «{why}» ({FM['state']} {FM['why']})")
        heil()
        ok(warte(lambda: FM["state"] == "follow", 4.0), f"{name} behoben: weiter")
    W.sim = False                                          # the simulator does not answer any more
    ok(warte(lambda: FM["state"] == "halt" and FM["why"] == "sensor", 3.0), "Simulator antwortet nicht mehr (Lage älter als 1,5 s): Halt")
    W.sim = True
    ok(warte(lambda: FM["state"] == "follow", 4.0), "Lage kommt wieder: weiter")
    # G4 a stranger is never taken over after «lost»
    pushes.clear()
    W.leute = []
    ok(warte(lambda: FM["state"] == "lost", 4.0), f"du bist aus dem Bild: «verloren» ({FM['state']})")
    W.small, W.leute = bild(((300, 100, 40, 120), BLAU)), [Tr(20, (300, 100, 40, 120), 5.0)]
    ok(warte(lambda: FM["state"] == "halt" and FM["why"] == "unsure", 3.0) and FM["tid"] != 20, f"fremde Person (andere Kleidung) an deinem Ort: nicht übernommen, Halt ({FM['state']} {FM['why']}, #{FM['tid']})")
    ok(any("Tap on yourself again or show the card" in p_ for p_ in pushes), "Push «Bitte neu antippen oder Karte zeigen»")
    ok("neu antippen oder Karte zeigen" in g["tr"](g["FM_HALT_TEXT"]["unsure"], "de"), "… auf Deutsch")
    t_ = _t.time(); _t.sleep(0.6)
    ok(not faehrt(t_), "er fährt der fremden Person nicht nach")
    W.small, W.leute = bild(((300, 100, 20, 60), ROT)), [Tr(21, (300, 100, 20, 60), 10.0)]
    _t.sleep(1.0)
    ok(FM["tid"] != 21 and FM["state"] in ("lost", "halt"), f"gleiche Kleidung, aber 5 m vom letzten Ort: nicht übernommen ({FM['state']})")
    g["is_dark"] = lambda: True
    W.small, W.leute = bild(((300, 100, 40, 120), ROT)), [Tr(22, (300, 100, 40, 120), 5.0)]
    _t.sleep(1.0)
    ok(FM["tid"] != 22, "nachts: nie von selbst übernommen (auch bei gleicher Kleidung am gleichen Ort)")
    W.leute = []
    ERK["thermal"] = ((0.45, 0.3, 0.1, 0.4), 5.0, _t.time())
    for _ in range(10):
        ERK["thermal"] = (ERK["thermal"][0], 5.0, _t.time()); _t.sleep(0.1)
    ok(FM["src"] != "thermal" and FM["state"] == "halt", f"nachts, Wärmebild sieht einen warmen Körper: nicht übernommen ({FM['src']}, {FM['state']} {FM['why']})")
    ERK["thermal"] = None
    g["is_dark"] = lambda: False
    W.leute = [Tr(23, (300, 100, 40, 120), 5.0)]
    ok(warte(lambda: FM["tid"] == 23 and FM["state"] == "follow", 5.0), f"du selbst (gleiche Kleidung, am letzten Ort, bei Tag): wieder aufgenommen ({FM['state']} {FM['why']}, #{FM['tid']})")
    k_ = FmKern(); FM["tid"] = 99
    c_ = [{"id": 1, "obs": (0.0, 5.0), "box": (0, 0, 9, 9)}, {"id": 2, "obs": (10.0, 5.0), "box": (0, 0, 9, 9)}]
    ok(g["_fm_pick"](c_, k_, (0, 0, 0)) is None, "gewählte Person nicht im Bild (Start): nie eine fremde nehmen")
    k_.tgt, k_.tgt_t = (0.0, 5.0), _t.time() - 1.0
    ok(g["_fm_pick"](c_, k_, (0, 0, 0)) is None, "kurze Lücke, zwei mögliche Personen: warten statt raten")
    ok(g["_fm_pick"](c_[:1], k_, (0, 0, 0)) == c_[0], "kurze Lücke (< 1,5 s), nur eine am erwarteten Ort: das bist du")
    k_.tgt_t = _t.time() - 30.0
    far_ = [{"id": 3, "obs": (0.0, 15.0), "box": (0, 0, 9, 9)}]
    ok(g["_fm_pick"](far_, k_, (0, 0, 0)) is None and g["_fm_pick"](c_[:1], k_, (0, 0, 0)) is None, "30 s verloren: niemand in 10 m (früher bis 12 m) und niemand ohne Kleider-Vergleich")
    FM["tid"] = 23
    # marker card alone = you (sure)
    W.leute = []
    g["MK"]["ses"] = {"card": {"size": "a4"}, "t0": 0, "fm_seen": True, "last_obs": {"t": _t.time(), "cx": 0.5, "cy": 0.5, "side": 60.0, "w": 1280}}
    for _ in range(8):
        g["MK"]["ses"]["last_obs"]["t"] = _t.time(); _t.sleep(0.1)
    ok(FM["src"] == "card" and abs(FM["obs"][0]) < 0.1 and 1.0 < FM["obs"][1] < 6.0, f"Markier-Karte allein: Richtung + Abstand ({FM['obs']})")
    g["MK"]["ses"] = None
    W.leute = [Tr(23, (300, 100, 40, 120), 5.0)]
    ok(warte(lambda: FM["state"] in ("follow", "wait"), 5.0), f"wieder du ({FM['state']} {FM['why']})")
    # G7 driving by hand pauses until «Weiter»
    MOVER.update(avail=True, hand_t=0.0)
    ok(warte(lambda: FM["state"] == "follow", 5.0), "fährt")
    ok(echt_drive(0.4, 0.0, "web") and FM["paused"], "Hand-Fahrt (Stick im Handy): «Folge mir» pausiert")
    ok(not echt_drive(0.5, 0.0, "follow"), "070: ein «Folge mir»-Befehl kommt direkt nach dem Stick nicht durch")
    echt_drive(0.0, 0.0, "web")
    t_ = _t.time(); _t.sleep(2.6)
    st_ = g["fm_state"]("de")
    ok(FM["on"] and FM["paused"] and not [d for d in drives if d[3] >= t_ + 0.3], "2,5 s nach dem Loslassen: weiter pausiert, kein einziger Befehl von «Folge mir» (früher: nach 1,5 s von selbst weiter)")
    ok(st_["paused"] and st_["state"] == "paused" and "pausiert" in st_["state_txt"] and "Weiter" in st_["state_txt"], f"Zustand «pausiert» sichtbar ({st_['state_txt']})")
    ok(not g["is_armed"](), "pausiert: der Schutz bleibt pausiert (du stehst am Rover)")
    ok(g["fm_resume"]("test") == (True, "") and not FM["paused"] and warte(lambda: FM["state"] == "follow" and faehrt(_t.time() - 0.3), 5.0), "«Weiter»: sucht dich neu und fährt wieder")
    MOVER["hand_t"] = 0.0
    echt_drive(0.0, 0.3, "window")
    ok(FM["paused"], "Hand-Fahrt im Pi-Fenster (Tasten): pausiert")
    g["MK"]["ses"] = {"card": {"size": "a4"}, "t0": _t.time(), "last_obs": {"t": _t.time(), "cx": 0.5, "cy": 0.4, "side": 60.0, "w": 1280}}
    ok(warte(lambda: not FM["paused"], 2.0), "pausiert + Markier-Karte zeigen: weiter")
    g["MK"]["ses"] = None
    W.pose["hand"] = True
    ok(warte(lambda: FM["paused"], 2.0), "im Simulator selbst gefahren (mover_pose hand): pausiert")
    W.pose["hand"] = False
    _t.sleep(0.5)
    ok(FM["paused"], "… und bleibt es, wenn der Stick dort losgelassen wird")
    ok(g["fm_qr"]({"name": "Folge"}) == (True, "") and FM["on"] and not FM["paused"], "pausiert + QR-Karte «M»: weiter")
    MOVER["hand_t"] = 0.0
    # G9 one lock: reset (tap) against step
    ok(warte(lambda: FM["state"] == "follow", 5.0), "fährt")
    import threading
    stopp = threading.Event()

    def hammer():
        while not stopp.is_set():
            FM["kern"].reset()
    th_ = [threading.Thread(target=hammer, daemon=True) for _ in range(3)]
    [x.start() for x in th_]
    _t.sleep(1.0)
    stopp.set()
    [x.join(2) for x in th_]
    ok(FM["on"] and not any("error" in str(e_) for e_ in FM["events"]), "Antippen (reset) mitten in der Fahrt, 1 s lang aus 3 Fäden: «Folge mir» läuft weiter")
    # halt -> push + low sound; a flickering reason pushes once
    beeps.clear(); pushes.clear(); FM["push_t"] = {}
    g["_fm_event"]({"k": "halt", "why": "obstacle"}); g["_fm_event"]({"k": "halt", "why": "obstacle"})
    ok("beeplow" in beeps and pushes == ["Obstacle ahead - stopped"], "Halt: Push + Ton (gleicher Grund innert 30 s: ein Push)")
    g["_fm_event"]({"k": "far", "why": "16"})
    ok(any("more than" in p for p in pushes), "zu weit: Push")
    g["STATE"]["battery"] = {"pct": 15, "on_battery": True}
    ok(warte(lambda: any("Battery low" in p for p in pushes), 2.0), "Akku tief: Push")
    # stop by QR card, start by QR card, stop by turning the marker card; G5 the protection comes back with its countdown
    CFG["arm_delay"] = 30.0
    ok(g["fm_qr"]({"name": "Folge"}) == (True, "") and not FM["on"], "QR-Karte «M»: Stopp")
    ok(drives and drives[-1][:2] == (0.0, 0.0), "Stopp: der Rover hält (0, 0)")
    left = g["ARM"]["at"] - _t.time()
    ok(CFG["armed"] is True and not g["is_armed"]() and 27.0 < left <= 30.0 and g["STATE"].get("arm_state") == "arming" and g["ARM"]["announced"] is False,
       f"nach dem Stopp: Schutz kommt mit dem üblichen Countdown zurück ({left:.0f} s, Zustand «{g['STATE'].get('arm_state')}», Ankündigung folgt)")
    CFG["arm_delay"] = 0.0
    ok(g["fm_qr"]({"name": "Folge"}) == (True, "") and FM["on"], "QR-Karte «M»: Start")
    ok(g["fm_card_flip"]() and not FM["on"], "Markier-Karte umdrehen: Stopp (kein Teach-in-Punkt)")
    ok(g["is_armed"](), "Verzögerung 0 s eingestellt: Schutz sofort wieder an")
    ok(not g["fm_card_flip"](), "Markier-Karte umdrehen ohne «Folge mir»: wie bisher (Punkt)")
    CFG["armed"] = False
    ok(g["fm_start"]("test")[0] and g["fm_stop"]("test") and CFG["armed"] is False and g["STATE"].get("arm_state") != "arming", "Schutz war aus: bleibt aus")
    FM["stop_t"] = 0.0
    g["MK"]["ses"] = {"card": {"size": "a4"}, "t0": _t.time(), "last_obs": {"t": _t.time(), "cx": 0.5, "cy": 0.4, "side": 60.0, "w": 1280}}
    ok(warte(lambda: FM["on"], 2.0) and FM["by"] == "marker card", "Markier-Karte zeigen startet (in der Simulation mit Mover)")
    g["MK"]["ses"] = None
    g["fm_stop"]("test")
    ok(g["QRK_CMDS"].get("M") and "M" in g["QRK_CMD_ORDER"] and g["qrk_make_param"]("M", {}) == ("", "") and "Follow me" in g["qrk_what"]({"cmd": "M", "p": ""}, "en"),
       "QR-Karten-Werkstatt kennt «🎒 Folge mir an / aus»")
    # Totmann: the drive thread hangs -> the real MoverControl (070) stops the tracks
    g["mover_drive"] = echt_drive
    CFG["mover_ramp"] = 0.3
    g["MOVERCTL"] = g["MoverControl"]()
    MOVER["hand_t"] = 0.0
    ok(g["fm_start"]("test")[0] and warte(lambda: abs(MOVER["l"]) > 0.2 and abs(MOVER["r"]) > 0.2, 6.0), f"echte Mover-Schleife (070): die Ketten laufen ({MOVER['l']} / {MOVER['r']})")
    haengt = threading.Event()
    FM["kern"].step = lambda *a, **k: (haengt.wait(8.0), (0.9, 0.0))[1]      # the thread hangs in the middle of a step
    _t.sleep(0.3)
    t_ = _t.time()
    steht = warte(lambda: MOVER["l"] == 0.0 and MOVER["r"] == 0.0, 3.0)
    ok(steht and _t.time() - t_ < 1.6, f"Faden von «Folge mir» hängt: der Totmann hält die Ketten an ({_t.time() - t_:.1f} s, {MOVER['l']} / {MOVER['r']})")
    haengt.set()
    g["fm_stop"]("test")
    g["mover_drive"] = lambda v, w, who="web": (drives.append((round(v, 3), round(w, 3), who, _t.time())), True)[1]
    print("3b. verloren: nie näher als der Abstand (kleine Welt)")
    for d_ in (2.0, 3.0, 6.0):
        k, log = world([(0.0, 4.0), (0.0, 40.0)], 1.3, kern=FmKern(dist=d_, vmax=0.7), see=lambda t, y, r: t < 12.0, T=70)
        li = next(i for i, e in enumerate(log) if any(x["k"] == "lost" for x in e[7]))
        near = min(math.dist(e[2][:2], k.tgt) for e in log[li:])
        moved = math.dist(log[li][2][:2], log[-1][2][:2])
        ok(near >= d_ - 0.4 and moved > 0.5 and log[-1][5] == "halt" and log[-1][6] == "lost",
           f"Abstand {d_:.0f} m: nach «verloren» {moved:.1f} m der Spur nach, nie näher als {near:.2f} m an deinen letzten Ort, dann Halt")
    k = FmKern(); k.step(0.0, (0, 0, 0), (0.0, 60.0)); k.step(2.0, (0, 0, 0))
    ok(k.lost_odo == 0.0, "verloren beim Kilometerstand 0,0 gemerkt")
    k.step(2.1, (0.0, 19.0, 0))
    ok(k.state == "lost", "… 19 m der Spur nach: fährt noch")
    k.step(2.2, (0.0, 20.5, 0))
    ok(k.state == "halt" and k.why == "lost", "… über 20 m: Halt (früher bei 0,0 nie)")
    W.an = False
    print("4. Rechte und Pi-Fenster")
    ra = g["_ra_639zzzzzzzzzzzzzzf"]
    ok(ra("family", "/api/folge", "POST", {}) is True and ra("kid", "/api/folge", "POST", {}) is False and ra("view", "/folge", "GET", {}) is False
       and ra("admin", "/api/folge", "POST", {}) is True and ra("family", "/api/other", "POST", {}) is g["ROLE_NEXT"], "Recht «head»: Familie ja, Kind / Zuschauer nein")
    W = Welt()
    W.small, W.leute = bild(((300, 100, 40, 120), ROT)), [Tr(7, (300, 100, 40, 120), 5.0)]
    tk = fake_tk()
    sys.modules["tkinter"] = tk
    try:
        app = types.SimpleNamespace(root=None, _open_page=lambda p: tk.made.append(("open", p)))
        g["fm_tk_open"](app)
        btns = [w for w in tk.made if not isinstance(w, tuple) and type(w).__name__ == "Button"]
        ok(len(btns) == 4 and any(str(b.k.get("text", "")).startswith("×") for b in btns) and "Weiter" in str(btns[1].k.get("text", "")) + g["tr"]("Continue", "de"),
           "Pi-Fenster: Start, Weiter, im Browser wählen, × Schliessen")
        go, res = btns[0], btns[1]
        lab, sub = [w for w in tk.made if not isinstance(w, tuple) and type(w).__name__ == "Label"][:2]
        CFG["sim_on"] = False
        MOVER.update(avail=True, test=False)
        go.k["command"]()
        ok(not FM["on"] and "Simulator" in str(sub.k.get("text", "")), f"Pi-Fenster auf dem echten Rover: Start abgelehnt, erklärt ({sub.k.get('text')})")
        CFG["sim_on"] = True
        _t.sleep(0.2)
        go.k["command"]()
        ok(FM["on"], "Pi-Fenster: Start (Simulation)")
        tk.made[0].k["_after"]()
        ok("■" in go.k["text"] and lab.k["text"].startswith("🎒") and res.k.get("state") == "disabled", f"Pi-Fenster zeigt den Zustand ({lab.k['text']})")
        g["fm_pause"]("test")
        tk.made[0].k["_after"]()
        ok(lab.k["text"].startswith("✋") and res.k.get("state") == "normal", f"Pi-Fenster: pausiert sichtbar, «Weiter» frei ({lab.k['text']})")
        res.k["command"]()
        ok(FM["on"] and not FM["paused"], "Pi-Fenster: «Weiter»")
        go.k["command"]()
        ok(not FM["on"], "Pi-Fenster: Stopp")
    finally:
        sys.modules.pop("tkinter", None)
        W.an = False
        CFG["sim_on"] = False
    for L in ("de", "fr", "it", "rm"):
        ok(g["tr"]("Follow me", L) != "Follow me" and g["tr"]("I lost you - stopped", L) != "I lost you - stopped", f"Texte {L}")


def teil_b(datei, browser=False):
    print("B) MoveEye ohne Fenster (Demo-Kamera, kein Rover)")
    sys.path.insert(0, HIER)
    import durchklicken as dk
    tmp = tempfile.mkdtemp(prefix="fm_web_")
    port = dk.freier_port()
    p, base = dk.starten(datei, tmp, port)
    try:
        pm = urllib.request.HTTPPasswordMgrWithDefaultRealm()
        pm.add_password(None, base, "admin", dk.PASSWORT)
        op = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPBasicAuthHandler(pm))

        def get(path):
            try:
                r = op.open(base + path, timeout=30)
                return r.status, r.read().decode("utf-8", "replace")
            except urllib.error.HTTPError as e:
                return e.code, e.read().decode("utf-8", "replace")

        def post(path, d):
            req = urllib.request.Request(base + path, data=json.dumps(d).encode(), headers={"Content-Type": "application/json", "Origin": base})
            try:
                r = op.open(req, timeout=30)
                return r.status, json.loads(r.read())
            except urllib.error.HTTPError as e:
                return e.code, json.loads(e.read() or b"{}")
        st, html = get("/folge")
        ok(st == 200 and "fm-go" in html and "fm-pic" in html and 'id="fm-back"' in html and 'id="fm-res"' in html, f"/folge mit Start und «Weiter» ({st})")
        st, j = get("/api/folge?lang=de")
        j = json.loads(j) if st == 200 else {}
        ok(st == 200 and j.get("ok") and j.get("on") is False and j.get("vehicle") == "mover" and j.get("set", {}).get("fm_dist") == 3.0
           and j["set"].get("fm_warn") == 15 and j["set"].get("fm_others") == "slow", f"/api/folge: Zustand, ab Werk 3 m / 15 m / langsam ({st})")
        ok(j.get("vehicle_ok") is False and j.get("block") == "real" and "nur im Simulator" in (j.get("vehicle_err") or "") and j.get("paused") is False,
           f"ohne Simulation: «Folge mir gibt es vorerst nur im Simulator …» auf Deutsch ({j.get('vehicle_err')})")
        st, r = post("/api/folge", {"action": "start", "lang": "fr"})
        ok(st == 400 and r.get("ok") is False and "simulateur" in (r.get("error") or "") and r.get("on") is False,
           f"Start über die API ohne Simulation: abgelehnt, Fehler in der Sprache ({st} {r.get('error')})")
        st, r = post("/api/folge", {"action": "resume", "lang": "de"})
        ok(st == 400 and r.get("on") is False, f"«Weiter» über die API ohne Simulation: abgelehnt ({st} {r.get('error')})")
        st, r = post("/api/folge", {"action": "select", "x": 0.5, "y": 0.5})
        ok(st == 200, "antippen geht auch vor dem Start")
        st, more = get("/more")
        ok(st == 200 and 'href="/folge"' in more and more.find("mg-travel") < more.find('href="/folge"'), "Mehr › Unterwegs: «🎒 Folge mir»")
        st, hlp = get("/help")
        ok('id="folge-mir"' in hlp, "Anleitung de / en")
        for L in ("fr", "it", "rm"):
            st, x = get(f"/i18n/{L}.js?h=1")
            ok(st == 200 and "folge-mir" in x, f"Anleitung {L}")
        st, sch = get("/api/schema?lang=de")
        ok(st == 200 and "fm_dist" in sch and "fm_vehicle" in sch and "Folge mir" in sch, "Einstellungen fm_* im Schema (Mover, «Folge mir ▸»)")
        if browser:
            seite_pausiert(base, dk.PASSWORT, j)
    finally:
        p.terminate()
        try:
            p.wait(10)
        except Exception:
            p.kill()
        shutil.rmtree(tmp, ignore_errors=True)


def seite_pausiert(base, passwort, zustand):
    """the real page /folge in the browser (phone + iPad) in the state «pausiert»: «▶ Weiter» is there, a click sends «resume»,
    then the button is gone. The state itself is put in front of the page (the server side of fm_pause / fm_resume: part A) -
    a running «Folge mir» needs the simulator"""
    print("C) Seite /folge im Browser, Zustand «pausiert»: Knopf «▶ Weiter»")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=["--no-proxy-server"])
        for name, vp, mobil in (("Handy 390 px", {"width": 390, "height": 844}, True), ("iPad 1024 px", {"width": 1024, "height": 768}, False)):
            S = dict(zustand, on=True, paused=True, state="paused", state_txt="pausiert – von Hand gefahren. Drücke «Weiter»", why="", why_txt="",
                     vehicle_ok=True, vehicle_err="", block="")
            posts, fehler = [], []
            ctx = br.new_context(viewport=vp, is_mobile=mobil, has_touch=True, http_credentials={"username": "admin", "password": passwort}, locale="de-CH")
            ctx.add_init_script("try{localStorage.setItem('mw-lang','de')}catch(e){}")
            pg = ctx.new_page(); pg.set_default_timeout(15000)
            pg.on("pageerror", lambda e: fehler.append(str(e)[:200]))

            def api(route, rq, S=S, posts=posts):
                if rq.method == "POST":
                    d = json.loads(rq.post_data or "{}")
                    posts.append(d.get("action"))
                    if d.get("action") == "resume":
                        S.update(paused=False, state="search", state_txt="sucht dich")
                    elif d.get("action") == "stop":
                        S.update(on=False, paused=False, state="off", state_txt="aus")
                route.fulfill(status=200, content_type="application/json", body=json.dumps(S))
            pg.route("**/api/folge*", api)
            pg.goto(base + "/folge", wait_until="domcontentloaded")
            pg.wait_for_function("document.getElementById('fm-st').textContent.indexOf('pausiert') >= 0")
            res, go = pg.locator("#fm-res"), pg.locator("#fm-go")
            ok(pg.locator("#fm-guard").is_visible() and pg.locator("#fm-guard").inner_text() == "Während es dir folgt, bewacht MoveEye nicht.", f"{name}: Satz «bewacht MoveEye nicht» immer sichtbar")
            bb = res.bounding_box() or {}
            ok(res.is_visible() and "Weiter" in res.inner_text() and bb.get("height", 0) >= 44 and bb.get("x", -1) >= 0 and bb.get("x", 0) + bb.get("width", 9999) <= vp["width"],
               f"{name}: «{res.inner_text()}» sichtbar, gross genug, ganz im Bild ({bb.get('width', 0):.0f} × {bb.get('height', 0):.0f})")
            ok(pg.locator("#fm-ic").inner_text() == "✋" and "Stopp" in go.inner_text() or "Stop" in go.inner_text(), f"{name}: Zustand ✋ «pausiert», daneben bleibt Stopp")
            res.click()
            pg.wait_for_function("document.getElementById('fm-res').hidden === true")
            ok(posts == ["resume"] and not res.is_visible() and "sucht dich" in pg.locator("#fm-st").inner_text(), f"{name}: Klick schickt «resume», der Knopf verschwindet, Zustand «sucht dich» ({posts})")
            go.click()
            pg.wait_for_function("document.getElementById('fm-go').textContent.indexOf('Start') >= 0")
            ok(posts == ["resume", "stop"] and not res.is_visible(), f"{name}: Stopp geht danach wie immer")
            ok(not fehler, f"{name}: keine JS-Fehler ({fehler[:2]})")
            ctx.close()
        br.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--nur-a", action="store_true")
    ap.add_argument("--browser", action="store_true", help="dazu die Seite /folge im Browser im Zustand «pausiert» (Playwright)")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or neueste())
    teil_a(datei)
    if not a.nur_a:
        teil_b(datei, a.browser)
    print()
    if FEHLER:
        print("FEHLER (%d): %s" % (len(FEHLER), " | ".join(FEHLER)))
        sys.exit(1)
    print("Folge-mir-Test OK")


if __name__ == "__main__":
    main()
