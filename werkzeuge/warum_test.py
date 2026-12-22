#!/usr/bin/env python3
"""Test «Warum kein Alarm?» (MoveEye Teil 639zzzzzzzzzzzzzzw, Besitzer 22.12.2026) – ohne Kamera, ohne Netz, ohne Browser:

  1. warum_selftest (Texte in 5 Sprachen, Rechte wie das Protokoll, Zeile unter Schutz, Anleitung, Ringpuffer)
  2. jeder Grund durch die ECHTE Kette: MotionWatch.handle_recording → alarm_gate → Notifier.person → _dispatch (nur das Senden selbst
     ist nachgemacht, die Uhr ist gestellt): richtiger Text unter «Zuletzt» und unter «Jetzt»; ohne Hindernis «Nachricht gesendet»
  3. Wärme und Geräusch; Besuch = ein Eintrag, gleiche Gründe gezählt, Grenze, viele Fäden gleichzeitig
  4. die Alarm-Entscheide sind gleich: ohne Beobachter, mit Beobachter, mit einem Beobachter, der Fehler wirft
     (mit --vergleich ALTE_DATEI auch gegen eine frühere Version)
  5. /protect/warum und /api/warum: Antwort in 5 Sprachen, nichts Geheimes (Adresse, Thema, Schlüssel) darin; Pi-Fenster (Ersatz-tkinter)

  python3 werkzeuge/warum_test.py [--datei X.py] [--vergleich ALT.py]
"""
import argparse
import glob
import json
import os
import re
import sys
import tempfile
import threading
import time as echt
import types

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
FEHLER = []
GEHEIM = "geheimes-thema-4711"


def ok(cond, what):
    if not cond:
        FEHLER.append(what)
    print(("  ✓ " if cond else "  ✗ ") + what, flush=True)


def neueste():
    return sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                  key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1]


class Uhr:
    """the module «time» with a clock that is set by hand; sleep() costs nothing"""
    def __init__(self):
        self.t = echt.time()

    def time(self):
        return self.t

    def sleep(self, s):
        echt.sleep(min(0.002, max(0.0, s)))

    def __getattr__(self, n):
        return getattr(echt, n)


def kein_neustart(*a, **k):
    """the clock of this test jumps by hours: the self-healing of MoveEye may take that for a hang and restart - not in the test"""
    if os.environ.get("WARUM_STAPEL"):
        import traceback
        traceback.print_stack()
    threading.Event().wait()


def lade(datei):
    os.execv = kein_neustart
    os.environ["MOTIONWATCH_HOME"] = tempfile.mkdtemp(prefix="warum_test_")
    ns = {"__name__": "mw_warum_test", "__file__": os.path.abspath(datei)}
    exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
    return ns


class Welt:
    """one MoveEye without camera: the real handle_recording, the real gates, the real Notifier; only the network is a stand-in"""
    def __init__(self, datei):
        import numpy as np
        self.g = g = lade(datei)
        self.uhr = g["time"] = Uhr()
        self.frame = np.full((90, 160, 3), 90, np.uint8)
        self.log = []                                    # what the chain decided
        g["save_settings"] = lambda *a, **k: None
        g["push_alert"] = lambda kind, *a, **k: self.log.append(("browser", kind))
        g["siren_alarm"] = lambda kind: self.log.append(("siren", kind))
        g["alarm_track_begin"] = lambda *a, **k: None
        g["alx_start"] = lambda: None
        g["fp_clip_feed"] = lambda *a, **k: None
        self.netz = True

        def senden(nf, p, jpg, fname):
            if not self.netz:
                raise OSError("no network " + GEHEIM)
            self.log.append(("push", p["event"]))
            return 200, "ntfy example.org"
        g["Notifier"]._send_main = senden
        g["outbox_add"] = lambda *a, **k: None
        C = g["CFG"]
        C.update(armed=True, record=False, snapshot_on_person=False, notify_on=True, notify_type="ntfy", notify_url="http://127.0.0.1:9/" + GEHEIM,
                 notify_cooldown=60.0, record_tail=3.0, sim_on=False, mode="", alarm_confirm2=False, detection_on=True, thermal_source="",
                 browser_alarm=True, lang="de", pre_roll=0.0, users=[], record_dir=tempfile.mkdtemp(prefix="warum_rec_"))
        g["ARM"]["at"] = 0.0
        g["STATE"].update(source_status="connected", source_label="Test", net={"online": True}, wind_level="calm", storm={})
        g["SIM"]["off_t"] = 0.0
        self.cfg0 = dict(C)
        self.neu()

    def neu(self):
        """a fresh start one hour later: nothing left from the case before"""
        g = self.g
        self.uhr.t += 3600.0
        g["CFG"].clear(); g["CFG"].update(self.cfg0)
        w = self.w = object.__new__(g["MotionWatch"])
        w.notifier = g["Notifier"]()
        w.last_person_time = 0; w.last_warm = 0.0; w.writer = None; w.rec_size = None; w.preroll = g["deque"](); w._rec_retry = 0.0
        w.last_cleanup = 0.0; w.frame_out = self.frame; w._proc_size = (160, 90); w._ph = 90
        w.ai = types.SimpleNamespace(boxes=[], _last_run=0)
        g["WATCH_REF"]["w"] = w
        g["ALX"]["hold_until"] = 0.0; g["ALX"]["g"]["ok"] = False
        g["FUS"].update(pend_t=0.0, pend_last=0.0, latch=0.0, veto_t=0.0)
        g["WG"]["occ"] = None; g["WG"]["seen"].clear()
        del g["ZONES"][:]
        g["STATE"].update(source_status="connected", net={"online": True}, wind_level="calm", lowlight=False)
        g["SIM"]["off_t"] = 0.0; self.netz = True
        if "WR" in g:
            g["WR"]["items"].clear(); g["WR"]["cur"].clear(); g["WR"]["la"] = ""
        self.log.clear()

    def bild(self, personen=1, n=1, dt=0.2):
        for _ in range(n):
            self.w.handle_recording(self.frame, [(60, 30, 14, 40)] * personen)
            self.uhr.t += dt

    def ruhe(self):
        """wait for the sending threads"""
        for _ in range(400):
            if not any(t.is_alive() and "_dispatch" in (t.name + str(getattr(t, "_target", ""))) for t in threading.enumerate()):
                return
            echt.sleep(0.01)

    def zuletzt(self):
        self.ruhe()
        return self.g["wr_state"]("de")["last"]


def faelle(W):
    """(name, code, set-up, German text under «Zuletzt», does «Jetzt» show it too)"""
    g = W.g
    C, T = g["CFG"], W.uhr

    def nacht():
        C.update(alarm_heat_fusion=True, thermal_source="test"); g["STATE"]["lowlight"] = True
        g["fus_thermal_ok"] = lambda: True

    def wind():
        import numpy as np
        g["WG"]["occ"] = np.ones((g["WG_GRID"][1], g["WG_GRID"][0]), np.float32); g["STATE"]["wind_level"] = "storm"

    def pause():
        C["push_pause"] = {"until": T.t + 1800, "t0": T.t, "mode": "min", "via": "page", "by": ""}

    def simruhe():
        C.update(sim_push_off=True, sim_on=True); g["SIM"].update(ok=True, t=T.t + 5, since=0.0)

    voll = [{"from": "00:00", "to": "23:59", "days": [0, 1, 2, 3, 4, 5, 6]}, {"from": "23:59", "to": "00:00", "days": [0, 1, 2, 3, 4, 5, 6]}]
    return [
        ("Schutz aus", "off", lambda: C.update(armed=False), "Der Schutz ist aus", True),
        ("Countdown", "arming", lambda: g["ARM"].update(at=T.t + 40), "Der Schutz startet gerade", True),
        ("Transport", "transport", lambda: C.update(kopf_transport=True), "Transport-Modus ist an", True),
        ("Morse", "morse", lambda: g["MORSE"].update(until=T.t + 600), "Der Morse-Modus läuft", True),
        ("Gehtest", "walk", lambda: g["WALK"].update(on=True, until=T.t + 180), "Der Gehtest läuft", True),
        ("Folge mir", "follow", lambda: g["FM"].update(on=True), "«Folge mir» läuft", True),
        ("Lagerfeuer", "fire", lambda: C.update(mode="fire", mode_fire_persons=False), "Lagerfeuer-Modus", True),
        ("nach der Simulation", "settle", lambda: g["SIM"].update(off_t=T.t - 5), "Gerade zurück aus der Simulation", True),
        ("Windschutz", "wind", wind, "Windschutz", False),
        ("Zone «nur melden»", "zone", lambda: g["ZONES"].append({"id": "z1", "mode": "report", "name": "Weg", "points": [[0, 0], [1, 0], [1, 1], [0, 1]]}),
         "Zone «nur melden»", False),
        ("Bist du's?", "hold", lambda: g["ALX"].update(hold_until=T.t + 50), "«Bist du’s?»", True),
        ("Doppelte Bestätigung", "confirm", lambda: C.update(alarm_confirm2=True), "Doppelte Bestätigung", False),
        ("Wärmebild nachts", "heat", nacht, "das Wärmebild sah dort keine Wärme", False),
        ("Gäste erwartet", "guests", lambda: C.update(gl_on=True), "«Gäste erwartet» ist an", True),
        ("Push senden aus", "notify_off", lambda: C.update(notify_on=False), "«Push senden» ist aus", True),
        ("Ruhezeit", "quiet", lambda: C.update(quiet_on=True, quiet_persons=False, quiet_windows=voll), "Die Ruhezeit läuft", True),
        ("Push nicht eingerichtet", "not_set", lambda: C.update(notify_url=""), "Push ist nicht eingerichtet", True),
        ("Kanal ausgeschaltet", "main_off", lambda: C.update(main_push_on=False), "Der Push-Kanal ist ausgeschaltet", True),
        ("Abklingzeit", "cooldown", lambda: setattr(W.w.notifier, "last", T.t - 20), "Abklingzeit", True),
        ("Push-Pause", "pause", pause, "Push-Nachrichten sind pausiert", True),
        ("Simulator-Ruhe", "sim_off", simruhe, "«keine Push» ist an", True),
        ("Simulator: Test-Postfach", "test", lambda: C.update(sim_on=True), "Test-Postfach", True),
        ("kein Netz", "failed", lambda: setattr(W, "netz", False), "Senden fehlgeschlagen", False),
        ("ohne Hindernis", "sent", lambda: None, "Nachricht gesendet", False),
    ]


def aufraeumen(g):
    g["ARM"]["at"] = 0.0; g["MORSE"]["until"] = 0.0; g["WALK"].update(on=False); g["FM"].update(on=False)
    g["SIM"].update(ok=False, t=0.0)


def ablauf(W, name, bau):
    """one case -> what the chain did (for the comparison)"""
    W.neu(); echte = W.g["fus_thermal_ok"]
    try:
        bau(); W.bild(n=4); W.bild(personen=0, n=30); W.bild(n=4); W.ruhe()
        return name, sorted(map(str, W.log)), W.w.last_person_time and round(W.uhr.t - W.w.last_person_time, 1), W.w.notifier.last > 0, getattr(W.w.notifier, "more", 0)
    finally:
        W.g["fus_thermal_ok"] = echte; aufraeumen(W.g)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--datei"); ap.add_argument("--vergleich")
    a = ap.parse_args(); sys.argv = sys.argv[:1]        # the program looks at the arguments too (threads of the network check)
    datei = os.path.abspath(a.datei or neueste())
    print("Warum kein Alarm? –", os.path.basename(datei), flush=True)
    W = Welt(datei); g = W.g

    print("1. Selbsttest des Teils")
    try:
        print("  ✓ " + g["warum_selftest"]())
    except AssertionError as e:
        ok(False, "warum_selftest: %s" % e)

    print("2. jeder Grund durch die echte Kette")
    gesehen = set()
    for name, code, bau, text, jetzt in faelle(W):
        W.neu(); echte = g["fus_thermal_ok"]
        try:
            bau(); s = g["wr_state"]("de"); W.bild(n=4); L = W.zuletzt()
            ok(len(L) == 1 and L[0]["c"] == code and text in L[0]["txt"] and L[0]["ok"] == (code == "sent"),
               "%s: «%s»" % (name, L[0]["txt"] if len(L) == 1 else L))
            codes = [b["c"] for b in s["block"]]
            ok((code in codes and not s["yes"]) if jetzt else (s["yes"] and not codes), "   Jetzt: %s" % (", ".join(b["txt"] for b in s["block"]) or "Ja"))
            gesehen.add(code)
        finally:
            g["fus_thermal_ok"] = echte; aufraeumen(g)
    for code, aendern in (("detoff", lambda: g["CFG"].update(detection_on=False)), ("nocam", lambda: g["STATE"].update(source_status="failed: x")),
                          ("rest", lambda: g["TOOLMODE"].update(until=W.uhr.t + 600)), ("nonet", lambda: g["STATE"].update(net={"online": False})),
                          ("simnet", lambda: g.update(sim_net_down=lambda: "wifi"))):
        W.neu(); snd = g["sim_net_down"]
        aendern(); s = g["wr_state"]("de")
        ok(not s["yes"] and [b["c"] for b in s["block"]] == [code], "nur unter «Jetzt»: %s" % [b["txt"] for b in s["block"]])
        g["TOOLMODE"]["until"] = 0.0; g["sim_net_down"] = snd; gesehen.add(code)
    W.neu(); g["CFG"].update(armed=False, notify_on=False, quiet_on=True, alarm_confirm2=True)
    s = g["wr_state"]("de")
    ok([b["c"] for b in s["block"]] == ["off", "notify_off"] and [h["c"] for h in s["hint"]] == ["h_confirm"], "Jetzt nennt alle Hindernisse, Bedingtes nur als Hinweis")

    print("3. Besuche, Wärme, Geräusch, Fäden")
    W.neu(); W.bild(n=3); W.bild(personen=0, n=60); W.bild(n=3)
    ok([x["c"] for x in W.zuletzt()] == ["cooldown", "sent"], "zweiter Besuch 12 s später: Abklingzeit, der erste bleibt «gesendet»")
    W.neu(); W.w.notifier.last = 0.0; g["CFG"]["record_tail"] = 15.0; W.bild(n=3); W.bild(personen=0, n=60); W.bild(n=3)
    ok([x["c"] for x in W.zuletzt()] == ["tail", "sent"], "noch in der Nachlaufzeit: «schon gemeldet»")
    W.neu(); g["CFG"].update(record_tail=15.0, notify_on=False); W.bild(n=3); W.bild(personen=0, n=60); W.bild(n=3)
    L = W.zuletzt(); ok([(x["c"], x["n"]) for x in L] == [("notify_off", 2)], "nie «schon gemeldet», wenn nichts hinausging (gezählt: %s)" % [(x["c"], x["n"]) for x in L])
    W.neu(); g["CFG"]["alarm_confirm2"] = True; W.bild(n=3); g["CFG"]["alarm_confirm2"] = False; W.bild(n=3)
    ok([x["c"] for x in W.zuletzt()] == ["sent"], "zuerst unbestätigt, dann Alarm: ein Eintrag «gesendet»")
    for kind, wort in (("warm", "Warmer Körper"), ("noise", "Geräusch")):
        g["CFG"]["noise_push"] = True
        for an, code in ((True, "sent"), (False, "off")):
            W.neu(); g["CFG"].update(armed=an, noise_push=True)
            r = W.w.notifier.prealarm(W.frame, kind) if an else False
            g["alarm_note"](kind, w=W.w, sent=r, now=W.uhr.t)
            L = W.zuletzt(); ok(bool(r) == an and len(L) == 1 and L[0]["c"] == code and wort in L[0]["kind"], "%s, Schutz %s: «%s»" % (wort, "an" if an else "aus", L[0]["txt"]))
    W.neu(); g["CFG"]["noise_push"] = False
    g["alarm_note"]("noise", w=W.w, sent=W.w.notifier.prealarm(W.frame, "noise"), now=W.uhr.t)
    ok(W.zuletzt()[0]["c"] == "noise_push", "Geräusch ohne Push: Grund genannt")
    W.neu(); err = []

    def viel(k):
        try:
            for i in range(400):
                g["_wr_put"](("person", "warm", "noise")[k % 3], W.uhr.t + i * 20, ("off", "quiet", "push")[i % 3]); g["wr_state"]("rm")
        except Exception as e:
            err.append(e)
    th = [threading.Thread(target=viel, args=(k,)) for k in range(6)]
    [t.start() for t in th]; [t.join() for t in th]
    ok(not err and len(g["WR"]["items"]) == g["WR_MAX"] and len(g["wr_state"]()["last"]) == g["WR_SHOW"], "6 Fäden gleichzeitig: kein Fehler, höchstens %d Einträge %s" % (g["WR_MAX"], err[:1]))

    print("4. Alarm-Entscheide gleich")
    hooks = list(g["ALARM_NOTE_HOOKS"])

    def alle(W_, codes=None):
        return [ablauf(W_, n, b) for n, _c, b, _t, _j in faelle(W_)]
    mit = alle(W)
    g["ALARM_NOTE_HOOKS"][:] = []
    ohne = alle(W)

    def kaputt(*a_, **k_):
        raise RuntimeError("Beobachter kaputt")
    g["ALARM_NOTE_HOOKS"][:] = [kaputt]
    boese = alle(W)
    g["ALARM_NOTE_HOOKS"][:] = hooks
    ok(mit == ohne, "mit = ohne Beobachter (%d Fälle) %s" % (len(mit), [x for x in zip(mit, ohne) if x[0] != x[1]][:2]))
    ok(boese == ohne, "ein Beobachter mit Fehler ändert nichts %s" % [x for x in zip(boese, ohne) if x[0] != x[1]][:2])
    ok(any("push" in str(x[1]) for x in ohne) and any(not x[1] for x in ohne), "die Fälle unterscheiden sich wirklich (Push / nichts)")
    if a.vergleich:
        alt = alle(Welt(os.path.abspath(a.vergleich)))
        ok(alt == mit, "gleich wie %s %s" % (os.path.basename(a.vergleich), [x for x in zip(alt, mit) if x[0] != x[1]][:2]))

    print("5. Seite, Schnittstelle, Fenster")
    W.neu(); W.netz = False; W.bild(n=3); W.zuletzt()
    from flask import Flask, jsonify
    app = Flask("t")
    g["_639zzzzzzzzzzzzzzw_routes"](app, lambda d, code=200: (jsonify(d), code), lambda: {})
    c = app.test_client(); texte = set()
    for L_ in ("de", "fr", "it", "rm", "en"):
        r = c.get("/api/warum?lang=" + L_); j = r.get_json(); roh = r.get_data(as_text=True)
        texte.add(j["last"][0]["txt"])
        ok(r.status_code == 200 and j["ok"] and not re.search(GEHEIM + r"|example\.org|127\.0\.0|ntfy", roh + json.dumps(j, ensure_ascii=False)), "/api/warum %s: %s" % (L_, j["last"][0]["txt"]))
    ok(len(texte) == 5 and c.post("/api/warum").status_code == 405, "5 verschiedene Sprachen, nur lesen")
    ok(all(role in ("admin",) or not g["role_allows"](role, "/protect/warum", "GET", {}, ["arm", "live"]) for role in ("admin", "family", "kid", "custom")),
       "Rechte: nur wer das Protokoll sieht")
    h = g["render_page"](g["WR_PAGE"], "protect")
    ok("Warum kein Alarm?" in h and "/*WRDE*/" not in h and 'href="/protect"' in h and "await initAppearance()" in h, "Seite gebaut, deutsch")
    src = open(os.path.join(HIER, "folge_mir_test.py"), encoding="utf-8").read()
    ns = {"types": types}; exec(re.search(r"def fake_tk\(\):.*?\n    return m\n", src, re.S).group(0), ns)
    m = ns["fake_tk"](); Basis = m.Toplevel.__mro__[1]; schrieb = []
    for n_ in ("geometry", "tag_configure", "delete", "lift"):
        setattr(Basis, n_, lambda self, *x, **k: None)
    Basis.insert = lambda self, pos, tx, *tag: schrieb.append(tx)
    m.Text = type("Text", (Basis,), {})
    alt_tk = {k: sys.modules.get(k) for k in ("tkinter",)}
    sys.modules["tkinter"] = m
    try:
        g["warum_tk_open"](types.SimpleNamespace(root=None))
    finally:
        [sys.modules.__setitem__(k, v) if v is not None else sys.modules.pop(k, None) for k, v in alt_tk.items()]
    zu = [x for x in m.made if x.k.get("text") == "×"]
    ok("Senden fehlgeschlagen" in "".join(schrieb) and "Jetzt" in "".join(schrieb) and len(zu) == 1, "Pi-Fenster: Jetzt, Zuletzt, ×")
    fehlt = set(g["WR_WHY"]) - gesehen - {"tail", "noise_push", "level", "sending", "nolist", "other", "unknown"}
    ok(not fehlt, "jeder Grund geprüft %s" % (fehlt or ""))

    print("\n%s" % ("ALLES OK" if not FEHLER else "FEHLER (%d):\n  - " % len(FEHLER) + "\n  - ".join(FEHLER)))
    sys.stdout.flush(); os._exit(1 if FEHLER else 0)


if __name__ == "__main__":
    main()
