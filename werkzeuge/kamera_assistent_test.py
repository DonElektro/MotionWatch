#!/usr/bin/env python3
"""Test «🎥 Kamera-Assistent» (Teil 639zzzzzzzzzzzzzi) – ohne Kamera und ohne Servos: MW_KASSIST_TEST=1 gibt dem Kopf eine künstliche
Welt (ein grosses Bild, die «Kamera» sieht einen Ausschnitt, der Kopf verschiebt ihn) mit einem bewegten farbigen Rechteck
(«Gegenstand») bzw. «Personen» (farbige Kleider) samt Attrappe der Personen-Erkennung.
A) im eigenen Prozess: Selbsttest; Kopf-Befehle richtungsrichtig, geglättet, Tempo begrenzt; geschlossener Kreis Gegenstand und
   Person (die «Kamera» folgt, das Ziel bleibt nahe der Mitte); zweite Person kommt dazu -> Ziel bleibt bei der gewählten;
   5 s / 20 s mit gestellter Uhr; Alarm beendet sofort, Hand frei; Panorama gesperrt solange er läuft; Fenster-Schalter nach «Folgen»;
   Aufnahme beim Folgen (Besitzer 20.12.2026): mit gestellter Uhr > 10 Min. läuft weiter, Stopp beendet sie, Speicher knapp -> Aufnahme
   stoppt, Folgen läuft weiter, ⏺ allein weiter 10 Min.;
   Rechenzeit pro Bild des Gegenstand-Verfolgers (CSRT / KCF / MIL, Bild 1280 × 720 -> 320 px)
B) über HTTP: Rechte (Gast / Kind 403), Start mit Tipp, Kopf folgt, Folgen pausiert (Hand), Aufnahme-Schalter, Alarm, Sperre bei
   Panorama; mit --browser: iPhone 390 px – Schalter 🎥 gleich nach 🎯, Antippen -> richtige Koordinaten (auch mit schwarzen Rändern
   bei object-fit: contain, ein Tipp auf den Rand zählt nicht), Rahmen sichtbar, aus = Live wie vorher, keine JS-Fehler.

    python3 werkzeuge/kamera_assistent_test.py [--datei webcam_bewegung_X_Y_Z.py] [--browser] [--nur a,b] [--bilder ORDNER]
"""
import argparse
import glob
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ki_test as K  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FEHLER = K.FEHLER
ok = K.ok


def kreis(ns, scene, secs, dt=0.1, tap=None, pan=50.0, speed=1.0):
    """geschlossener Kreis mit gestellter Uhr: Bild der künstlichen Welt -> KasFollow -> KasHead -> «Kopf» (pan / tilt %)
    -> (Fehler der wahren Zielmitte zur Bildmitte über die Zeit, pan-Schritte, Folge-Objekt, Ids)"""
    KT = ns["KAS_TEST"]; KT.update(scene=scene, speed=speed)
    tv = ns["kas_test_view"]
    P = {"pan": pan, "tilt": 50.0}
    v, pers, c = tv(P["pan"], P["tilt"], 0.0)
    tx, ty = tap if tap else c
    f = ns["KasFollow"].pick(v, tx, ty, pers, 0.0)
    h = ns["KasHead"]()
    hs = {"pan": ns["servo_half"]("pan"), "tilt": ns["servo_half"]("tilt")}
    errs, steps, ids, last = [], [], [], (0.0, 0.0)
    t = 0.0
    while t < secs:
        t += dt
        v, pers, c = tv(P["pan"], P["tilt"], t)
        pos = ((P["pan"] - 50) / 50 * hs["pan"], (P["tilt"] - 50) / 50 * hs["tilt"])
        shift = (-(pos[0] - last[0]) / 66.0, (pos[1] - last[1]) / 41.0)
        last = pos
        box, st = f.step(v, pers, t, shift)
        err = None
        if box is not None:
            ax, ay = ns["kas_aim"](f.kind, box)
            err = (ax - 0.5, ay - 0.5)
        dp, dtl = h.step(err, dt, 66.0, 41.0)
        P["pan"] = min(100.0, max(0.0, P["pan"] + dp * 50.0 / hs["pan"]))
        P["tilt"] = min(100.0, max(0.0, P["tilt"] + dtl * 50.0 / hs["tilt"]))
        steps.append(dp)
        ids.append(f.tid)
        errs.append((t, None if c is None else (c[0] - 0.5, c[1] - 0.5), st, box))
    return errs, steps, f, ids


def teil_a(datei):
    print("A) im eigenen Prozess", flush=True)
    os.environ["MOTIONWATCH_HOME"] = tempfile.mkdtemp(prefix="mw_kas_home_")
    ns = {"__name__": "mw_kas_test", "__file__": os.path.abspath(datei)}
    exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
    ns["log_event"] = lambda *a, **k: None
    r = ns["kas_selftest"]()
    ok(r.startswith("head"), "Selbsttest kas_selftest: " + r)
    # Fenster: Schalter gleich nach «Folgen»
    App = ns["App"]

    class _F:
        watch = None
    f_ = _F()
    for n in ("_set", "_sim_toggle", "_games_toggle", "_relay_quick", "_recal", "_v3_next", "_tk_head", "_tkv_more"):
        setattr(f_, n, lambda *a, **k: True)
    ids = [x["id"] for x in App._qs_list(f_)]
    ok("kassist" in ids and ids.index("kassist") == ids.index("track") + 1, "Fenster: Schnellschalter «⌖ Kamera-Assistent» direkt nach «Folgen»")
    ok(any(t[1] == "kassist_rec" for t in ns["TOGGLES"]) and ns["CFG"]["kassist_rec"] is False,
       "Schalter «mit dem Markieren aufnehmen» (Web + Fenster aus derselben Liste), ab Werk aus")
    fenster(ns)
    # Kopf-Befehle: Richtung, Glättung, Tempo-Grenze
    H = ns["KasHead"]()
    seq = [H.step((0.35, -0.3), 0.1, 66.0, 41.0) for _i in range(40)]
    pan = [s[0] for s in seq]; til = [s[1] for s in seq]
    ok(all(p >= 0 for p in pan) and all(x >= 0 for x in til) and pan[-1] > 0 and til[-1] > 0,
       "Ziel rechts oben -> Schwenken rechts (+), Neigen hoch (+)")
    vmax = max(abs(p) / 0.1 for p in pan)
    acc = max(abs(b - a) / 0.1 / 0.1 for a, b in zip(pan, pan[1:]))
    ok(vmax <= ns["KAS_VMAX"][0] + 1e-6 and acc <= ns["KAS_AMAX"][0] + 1e-6,
       "geglättet: höchstens %.0f °/s (%.1f), Beschleunigung höchstens %.0f °/s² (%.1f)" % (ns["KAS_VMAX"][0], vmax, ns["KAS_AMAX"][0], acc))
    seq2 = [H.step(None, 0.1, 66.0, 41.0)[0] for _i in range(30)]
    ok(all(b <= a + 1e-9 for a, b in zip(seq2, seq2[1:])) and seq2[-1] == 0.0, "Ziel weg -> der Kopf bremst sanft bis 0 (kein Ruck)")
    H2 = ns["KasHead"]()
    ok(H2.step((-0.03, 0.02), 0.1, 66.0, 41.0) == (0.0, 0.0), "Totzone: kleine Abweichung -> kein Befehl")
    # geschlossener Kreis: Gegenstand
    errs, steps, f, _ids = kreis(ns, "object", 14.0)
    late = [e for e in errs if e[0] > 3.0 and e[1] is not None]
    mx = max(abs(e[1][0]) for e in late) if late else 9
    follow = sum(1 for e in errs if e[2] == "follow") / float(len(errs))
    jerk = max(abs(b - a) for a, b in zip(steps, steps[1:]))
    ok(f.kind == "thing" and follow > 0.9 and mx < 0.2, "Gegenstand (%s): Kamera folgt, Ziel bleibt nahe der Mitte (grösste Abweichung %.2f, «folgt» %.0f %%)"
       % (f.tname, mx, follow * 100))
    ok(jerk <= ns["KAS_AMAX"][0] * 0.1 * 0.1 + 1e-6, "Gegenstand: Kopf-Befehle ohne Ruck (grösster Sprung %.3f°)" % jerk)
    # geschlossener Kreis: Person, eine zweite (grün) kommt dazu und kreuzt
    errs, steps, f, idl = kreis(ns, "persons2", 12.0)
    late = [e for e in errs if e[0] > 3.0 and e[1] is not None]
    mx = max(abs(e[1][0]) for e in late) if late else 9
    wrong = [i for i in idl if i not in (1, None)]
    ok(f.kind == "person" and not wrong and mx < 0.22, "Person: Ziel bleibt bei der gewählten, auch als eine zweite kreuzt (Ids %s, grösste Abweichung %.2f)"
       % (sorted(set(idl), key=str), mx))
    # Person steht still (keine Erkennung mehr): der Bild-Verfolger hält sie
    KT = ns["KAS_TEST"]
    KT.update(scene="persons", speed=0.0)
    v, pers, c = ns["kas_test_view"](50.0, 50.0, 0.0)
    fp = ns["KasFollow"].pick(v, c[0], c[1], pers, 0.0)
    st = [fp.step(ns["kas_test_view"](50.0, 50.0, k * 0.1)[0], [], k * 0.1)[1] for k in range(1, 20)]
    ok(fp.tname == "" or st.count("follow") >= 17, "Person steht still, Erkennung sieht sie nicht: Bild-Verfolger hält sie (%s)" % st[-3:])
    # 5 s / 20 s mit gestellter Uhr: das Ziel verschwindet
    KT.update(scene="object", speed=1.0)
    v, pers, c = ns["kas_test_view"](50.0, 50.0, 0.0)
    fo = ns["KasFollow"].pick(v, c[0], c[1], pers, 0.0)
    KT.update(scene="")
    leer = ns["kas_test_view"](50.0, 50.0, 0.0)[0]
    sts = {t: fo.step(leer, [], t)[1] for t in (1.0, 4.9, 5.1, 12.0, 19.9, 20.1)}
    ok(sts[1.0] == "lost" and sts[4.9] == "lost" and sts[5.1] == "search" and sts[19.9] == "search" and sts[20.1] == "gaveup",
       "Ziel weg: bis 5 s warten, dann suchen, nach 20 s aufgeben %s" % sts)
    KT.update(scene="object")
    back = fo.step(ns["kas_test_view"](50.0, 50.0, 0.0)[0], [], 12.5)
    fo2 = ns["KasFollow"].pick(v, c[0], c[1], pers, 0.0)
    for tt in (1.0, 6.0):
        fo2.step(leer, [], tt)
    b2, s2 = fo2.step(ns["kas_test_view"](50.0, 50.0, 0.0)[0], [], 7.0)
    ok(s2 == "follow" and b2 is not None, "Suchphase: der Gegenstand wird im ganzen Bild wiedergefunden (%s)" % s2)
    del back
    # Ablauf mit Faden: Start, Hand, Alarm beendet sofort, Hand frei; Panorama gesperrt
    os.environ["MW_KASSIST_TEST"] = "1"
    try:
        KAS, MANUAL, CFG = ns["KAS"], ns["MANUAL"], ns["CFG"]
        CFG.update(pan=50.0, tilt=50.0, track_person=True, track_motion=True)
        KT.update(scene="object", t0=time.time(), speed=1.0, alarm=False)
        _v, _p, c = ns["kas_test_view"]()
        okk, err = ns["kas_start"](c[0], c[1], "test")
        time.sleep(2.0)
        ok(okk and KAS["on"] and MANUAL["until"] > time.time() and "follow" in KAS["paused"],
           "Start: läuft, hält die Hand (Folgen pausiert), Hinweis «%s»" % KAS["msg"])
        ok(ns["manual_active"]() and ns["servo_hold"](), "Folgen / Patrouille / Runde warten (manual_active, servo_hold)")
        keep = {k: ns.get(k) for k in ("live_has_head",)}
        ns["live_has_head"] = lambda: True
        ns["WATCH_REF"]["w"] = object()
        os.environ.pop("MW_PANO_TEST", None)
        why = ns["pnr_busy_reason"]()
        ok(why == "the camera assistant is running", "Panorama gesperrt, solange der Assistent läuft (%s)" % why)
        ns["WATCH_REF"]["w"] = None
        ns.update(keep)
        t0 = time.time()
        KT["alarm"] = True
        while KAS["on"] and time.time() - t0 < 3:
            time.sleep(0.02)
        dt_ = time.time() - t0
        KT["alarm"] = False
        ok(not KAS["on"] and KAS["msg"] == "Alarm - the head belongs to the protection" and MANUAL["until"] <= time.time() + 0.01,
           "Alarm: Assistent sofort aus (%.2f s), Hand frei – der Kopf gehört dem Schutz" % dt_)
        PNR = ns["PNR"]; PNR["busy"] = True
        okk, err = ns["kas_start"](0.5, 0.5, "test")
        PNR["busy"] = False
        ok(not okk and err == "a panorama is running", "Assistent gesperrt, solange ein Panorama läuft (%s)" % err)
        aufnahme_lang(ns)
    finally:
        os.environ.pop("MW_KASSIST_TEST", None)
    rechenzeit(ns)


def aufnahme_lang(ns):
    """Besitzer 20.12.2026: «Aufnahme beim Folgen» läuft so lange wie der Assistent (gestellte Uhr > 10 Min.), Stopp des Assistenten
    beendet sie, Speicher knapp -> Aufnahme stoppt mit Hinweis, das Folgen läuft weiter; ⏺ allein behält seine 10 Min."""
    KAS, CFG, QUICK, KT = ns["KAS"], ns["CFG"], ns["QUICK"], ns["KAS_TEST"]
    keep = {k: CFG.get(k) for k in ("kassist_rec", "sim_on")}
    try:
        CFG.update(kassist_rec=True, sim_on=False); QUICK["rec_until"] = 0.0
        KT.update(scene="object", t0=time.time(), speed=1.0, alarm=False, free_mb=5000.0)
        _v, _p, c = ns["kas_test_view"]()
        okk, _e = ns["kas_start"](c[0], c[1], "test")
        t0 = time.time()
        ok(okk and KAS["rec_mine"] and QUICK["rec_until"] > t0 and KAS["msg"] == "Recording runs as long as the camera assistant",
           "Aufnahme beim Folgen gestartet, Hinweis «%s»" % KAS["msg"])
        for k in range(0, 25 * 60 + 1, 20):                  # gestellte Uhr: 25 Minuten in Schritten von 20 s
            ns["kas_rec_keep"](t0 + k)
        ok(KAS["on"] and KAS["rec_mine"] and QUICK["rec_until"] > t0 + 25 * 60,
           "Uhr +25 Min.: die Aufnahme läuft weiter (bis %.0f s nach dem Start, statt 600 s)" % (QUICK["rec_until"] - t0))
        ns["kas_stop"]("Camera assistant off", "test")
        ok(not KAS["on"] and QUICK["rec_until"] == 0.0 and not KAS["rec_mine"], "Assistent aus -> Aufnahme beendet")
        # Speicher knapp: der Faden des Assistenten stoppt die Aufnahme, das Folgen läuft weiter
        QUICK["rec_until"] = 0.0
        okk, _e = ns["kas_start"](c[0], c[1], "test")
        time.sleep(0.5)
        KT["free_mb"] = 100.0
        t1 = time.time()
        while KAS["rec_mine"] and time.time() - t1 < 8:
            time.sleep(0.1)
        ok(okk and KAS["on"] and not KAS["rec_mine"] and QUICK["rec_until"] == 0.0
           and KAS["msg"] == "Storage almost full - recording stopped, the camera keeps following",
           "Speicher knapp: Aufnahme gestoppt (%.1f s), Folgen läuft weiter, Hinweis «%s»" % (time.time() - t1, KAS["msg"]))
        ok(ns["tr"](KAS["msg"], "de") == "Speicher fast voll – Aufnahme gestoppt, die Kamera folgt weiter", "Hinweis auf Deutsch")
        ns["kas_stop"]("Camera assistant off", "test")
        # ⏺ von Hand stoppt die Aufnahme des Assistenten -> er startet sie nicht neu
        KT["free_mb"] = 5000.0; QUICK["rec_until"] = 0.0
        okk, _e = ns["kas_start"](c[0], c[1], "test")
        ns["quick_rec"]()                                    # ⏺ = aus
        time.sleep(0.4)
        ok(okk and KAS["on"] and QUICK["rec_until"] == 0.0 and not KAS["rec_mine"], "⏺ stoppt die Aufnahme: der Assistent startet sie nicht neu")
        ns["kas_stop"]("Camera assistant off", "test")
        # ⏺ allein: weiterhin höchstens 10 Min.
        QUICK["rec_until"] = 0.0
        ns["quick_rec"]()
        d = QUICK["rec_until"] - time.time()
        ok(595 <= d <= 601, "⏺ allein: weiterhin höchstens 10 Min. (%.0f s)" % d)
        QUICK["rec_until"] = 0.0
    finally:
        KT["free_mb"] = None
        CFG.update(keep)
        if KAS["on"]:
            ns["kas_stop"]("Camera assistant off", "test")
        QUICK["rec_until"] = 0.0


def fenster(ns):
    """Fenster (Tkinter) mit Ersatz-Widgets: Klick ins Bild (Label 800 x 600, Bild 16:9 in der Mitte) -> richtige Koordinaten;
    Rahmen = vier Linien an der richtigen Stelle; aus = weg"""
    placed = {}

    class _W:
        def __init__(self, master=None, **k):
            self.k = dict(k); self.master = master
        def place(self, **k): placed[id(self)] = (self, k)
        def place_forget(self): placed.pop(id(self), None)
        def configure(self, **k): self.k.update(k)
        config = configure
        def destroy(self): placed.pop(id(self), None)
        def winfo_exists(self): return True
        def winfo_width(self): return 800
        def winfo_height(self): return 600
        def bind(self, *a, **k): pass

    class _TK:
        Frame = Label = _W

    class _Root:
        def after(self, ms, f): pass

    class _App:
        root = _Root(); video = _W()
        def _status(self, *a): pass

    class _Watch:
        frame_out = ns["np"].zeros((450, 800, 3), ns["np"].uint8)      # 16:9 -> in 800 x 600: 75 px black above / below
    app = _App(); app.watch = _Watch()
    keep = {k: ns.get(k) for k in ("tk", "kas_start", "messagebox")}
    got = []
    ns["tk"] = _TK
    ns["kas_start"] = lambda x, y, by="web", can_rec=True, **k: (got.append((x, y, by)), (True, ""))[1]
    KAS = ns["KAS"]
    os.environ["MW_KASSIST_TEST"] = "1"
    try:
        ns["kas_window_go"](app)
        ok(app._kas_pick and any(isinstance(w.k.get("text"), str) and "Tippe" in w.k["text"] or "Tap" in str(w.k.get("text")) for w, _p in placed.values()),
           "Fenster: Schalter -> «Tippe ins Bild» über dem Bild")

        class _E:
            x, y = 400 + 0, 75 + 225 * 0.5
        ns["kas_window_click"](app, _E())
        ok(got and abs(got[0][0] - 0.5) < 0.01 and abs(got[0][1] - 0.25) < 0.01 and got[0][2] == "window",
           "Fenster: Klick -> Bild-Koordinaten (schwarze Ränder abgezogen) %s" % (got[:1],))

        class _E2:
            x, y = 400, 30
        n = len(got); app._kas_pick = True
        ns["kas_window_click"](app, _E2())
        ok(len(got) == n, "Fenster: Klick auf den schwarzen Rand zählt nicht")
        KAS.update(on=True, box=[0.25, 0.5, 0.25, 0.2], state="follow", kind="thing")
        ns["kas_window_tick"](app)
        lines = sorted([p for w, p in placed.values() if "width" in p], key=lambda p: (p["x"], p["y"]))
        xs = {p["x"] for p in lines}; ys = {p["y"] for p in lines}
        ok(len(lines) == 4 and min(xs) == 200 and min(ys) == 75 + 225, "Fenster: Rahmen = 4 Linien an der Stelle des Ziels %s" % lines[:2])
        KAS.update(on=False, box=None); app._kas_pick = False
        ns["kas_window_tick"](app)
        ok(not [p for w, p in placed.values() if "width" in p], "Fenster: aus -> Rahmen weg")
    finally:
        KAS.update(on=False, box=None, state="")
        ns.update({k: v for k, v in keep.items() if v is not None})
        os.environ.pop("MW_KASSIST_TEST", None)


def rechenzeit(ns):
    """Rechenzeit pro Bild des Gegenstand-Verfolgers (Bild 1280 x 720, verkleinert auf 320 px) – dieser Rechner; der Pi 5 ist etwa
    2–4 x langsamer"""
    np, cv2 = ns["np"], ns["cv2"]
    rng = np.random.default_rng(5)
    bg = cv2.resize(rng.integers(30, 220, (36, 64, 3)).astype(np.uint8), (1280, 720), interpolation=cv2.INTER_CUBIC)

    def bild(i):
        f = bg.copy(); x = 300 + i * 5; y = 320 + int(30 * math.sin(i / 8.0))
        cv2.rectangle(f, (x, y), (x + 90, y + 70), (30, 30, 220), -1); cv2.circle(f, (x + 45, y + 35), 14, (240, 240, 240), -1)
        return f, ((x + 45) / 1280.0, (y + 35) / 720.0)
    keep = ns["KAS_TRACKERS"]
    zeilen = []
    try:
        for nm in keep:
            if not hasattr(ns["cv2"], nm):
                zeilen.append("%s: fehlt in diesem OpenCV" % nm); continue
            ns["KAS_TRACKERS"] = (nm,)
            f0, c = bild(0)
            fo = ns["KasFollow"].pick(f0, c[0], c[1], [], 0.0)
            ms, fol = [], 0
            for i in range(1, 80):
                fr, c = bild(i)
                t0 = time.perf_counter()
                b, st = fo.step(fr, [], i * 0.1)
                ms.append((time.perf_counter() - t0) * 1000.0)
                fol += st == "follow"
            ms.sort()
            zeilen.append("%s: Median %.1f ms, 90 %% %.1f ms, folgt %d/79" % (nm.replace("Tracker", "").replace("_create", ""), ms[len(ms) // 2], ms[int(len(ms) * 0.9)], fol))
    finally:
        ns["KAS_TRACKERS"] = keep
    print("   Rechenzeit pro Bild (Container, 1280 × 720 -> 320 px): " + " · ".join(zeilen))
    ok(any("Median" in z for z in zeilen), "mindestens ein Bild-Verfolger vorhanden")
    csrt = [z for z in zeilen if z.startswith("CSRT:")]
    ok(not csrt or int(re.search(r"folgt (\d+)/", csrt[0]).group(1)) >= 70, "CSRT (erste Wahl) folgt dem bewegten Gegenstand (%s)" % (csrt or ["fehlt"])[0])


def teil_b(datei, tmp, browser):
    print("B) über HTTP" + (" + Browser 390 px" if browser else ""), flush=True)
    os.environ["MW_KASSIST_TEST"] = "1"
    p, base, op = K.start_mw(datei, tmp, "kcfg", {"timelapse_on": False, "track_person": True, "track_motion": True}, model=False)
    try:
        api = lambda path, d=None, u="admin", pw=K.PW: K.http_api(op, base, path, d, u, pw)
        c1, _ = api("/api/kassist", {"action": "start", "x": 0.5, "y": 0.5}, "gast", "gast-pw-123")
        c2, _ = api("/api/kassist", None, "kind", "kind-pw-123")
        c3, _ = api("/api/kassist/test", {"alarm": True}, "gast", "gast-pw-123")
        ok(c1 == 403 and c2 == 403 and c3 == 403, "Gast / Kind: kein Kamera-Assistent (%d, %d, Test-Adresse %d) – wie Kopf steuern" % (c1, c2, c3))
        c, s = api("/api/kassist")
        ok(c == 200 and s.get("head") and not s.get("on") and s.get("can") == "", "Stand: Kopf da, frei (%s)" % str(s)[:120])
        _c, w = api("/api/kassist/test", {"scene": "object", "pan": 50.0, "tilt": 50.0})
        tc = w["true"]
        c, r = api("/api/kassist", {"action": "start", "x": tc[0], "y": tc[1]})
        ok(c == 200 and r.get("on") and r.get("kind") == "thing", "Start mit Tipp auf den Gegenstand (%s)" % r.get("kind"))
        errs = []
        for _i in range(28):
            time.sleep(0.25)
            _c, w = api("/api/kassist/test", {})
            if w.get("true"):
                errs.append(abs(w["true"][0] - 0.5))
        _c, s = api("/api/kassist")
        ok(s.get("on") and errs and max(errs[8:]) < 0.22 and w.get("manual"),
           "Kopf folgt (Abweichung zuletzt %.2f, grösste nach 2 s %.2f), Hand gehalten = Folgen pausiert" % (errs[-1], max(errs[8:])))
        ok(s.get("box") and len(s["box"]) == 4 and s.get("label"), "Rahmen + Hinweis im Stand («%s»)" % s.get("label"))
        c, r = api("/api/kassist", {"action": "stop"})
        _c, w = api("/api/kassist/test", {})
        ok(not r.get("on") and not w.get("manual"), "Aus: Hand frei, Folgen läuft wieder")
        # Aufnahme-Schalter
        api("/api/kassist", {"action": "set", "rec": True})
        api("/api/kassist/test", {"scene": "persons"})
        _c, w = api("/api/kassist/test", {})
        c, r = api("/api/kassist", {"action": "start", "x": w["true"][0], "y": w["true"][1]})
        _c, w = api("/api/kassist/test", {})
        ok(r.get("kind") == "person" and r.get("rec_mine") and w["rec_until"] > time.time(), "Person markiert + Aufnahme gestartet (Schalter an)")
        time.sleep(1.0)
        api("/api/kassist", {"action": "stop"})
        _c, w = api("/api/kassist/test", {})
        ok(w["rec_until"] == 0.0, "Aufnahme endet mit dem Assistenten")
        # Besitzer 20.12.2026: Speicher knapp -> Aufnahme stoppt mit Hinweis, das Folgen läuft weiter
        _c, w = api("/api/kassist/test", {"free_mb": 100.0})
        c, r = api("/api/kassist", {"action": "start", "x": w["true"][0], "y": w["true"][1]})
        s = r
        for _i in range(40):
            time.sleep(0.25)
            _c, s = api("/api/kassist")
            if not s.get("rec_mine"):
                break
        _c, w = api("/api/kassist/test", {"free_mb": None})
        ok(s.get("on") and not s.get("rec_mine") and w["rec_until"] == 0.0 and any(x in (s.get("msg") or "") for x in ("Speicher", "Storage")),
           "HTTP: Speicher knapp -> Aufnahme gestoppt, folgt weiter («%s»)" % s.get("msg"))
        api("/api/kassist", {"action": "stop"})
        api("/api/kassist", {"action": "set", "rec": False})
        # Alarm
        api("/api/kassist/test", {"scene": "object"})
        _c, w = api("/api/kassist/test", {})
        api("/api/kassist", {"action": "start", "x": w["true"][0], "y": w["true"][1]})
        time.sleep(0.5)
        api("/api/kassist/test", {"alarm": True})
        time.sleep(0.6)
        _c, s = api("/api/kassist")
        _c, w = api("/api/kassist/test", {"alarm": False})
        ok(not s.get("on") and "Alarm" in (s.get("msg") or "") and not w.get("manual"), "Alarm beendet den Assistenten, Hand frei («%s»)" % s.get("msg"))
        # Sperre bei Panorama
        api("/api/kassist/test", {"pano": True})
        c, r = api("/api/kassist", {"action": "start", "x": 0.5, "y": 0.5})
        api("/api/kassist/test", {"pano": False})
        ok(c == 409 and "Panorama" in (r.get("error") or ""), "Panorama läuft -> gesperrt mit Hinweis «%s»" % r.get("error"))
        if browser:
            browser_test(base, tmp, api)
    finally:
        p.terminate()
        try:
            p.wait(20)
        except subprocess.TimeoutExpired:
            p.kill()
        os.environ.pop("MW_KASSIST_TEST", None)


def browser_test(base, tmp, api):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw_:
        br = pw_.chromium.launch(args=["--no-proxy-server"])
        ctx = br.new_context(viewport={"width": 390, "height": 844}, http_credentials={"username": "admin", "password": K.PW}, locale="de-CH",
                             has_touch=True, is_mobile=True, device_scale_factor=2)
        ctx.add_init_script("try{localStorage.setItem('mw-lang','de');localStorage.setItem('mw-tours-seen','[\"live\",\"more\",\"guest\"]');"
                            "localStorage.setItem('mw-lv-knoepfe','1')}catch(e){}")
        pg = ctx.new_page(); errs = []; posts = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("request", lambda rq: posts.append(rq.post_data) if rq.url.endswith("/api/kassist") and rq.method == "POST" else None)
        pg.goto(base + "/", wait_until="domcontentloaded"); pg.wait_for_timeout(2500); K.weg(pg)
        pg.wait_for_selector("#qs-kassist", state="attached", timeout=15000)
        pos = pg.evaluate("() => { const b = [...document.querySelectorAll('#qsw > button')].map(x => x.id); return [b.indexOf('qs-track'), b.indexOf('qs-kassist')]; }")
        ok(pos[0] >= 0 and pos[1] == pos[0] + 1, "Schalter 🎥 direkt nach 🎯 Folgen (%s)" % pos)
        lab = pg.evaluate("() => document.querySelector('#qs-kassist small').textContent")
        ok(lab == "Kamera-Assistent", "Beschriftung «%s»" % lab)
        ov0 = pg.evaluate("() => { const o = document.getElementById('kas-ov'); return o ? getComputedStyle(o).display : 'none'; }")
        ok(ov0 == "none", "aus: kein Overlay über dem Live-Bild (Live unverändert)")
        sw = pg.evaluate("() => document.documentElement.scrollWidth")
        ok(sw <= 391, "Live: kein seitliches Scrollen (%d)" % sw)
        # schwarze Ränder erzwingen (object-fit: contain in einem hohen Feld) -> die Koordinaten müssen trotzdem stimmen
        pg.evaluate("() => { const v = document.getElementById('video'); v.scrollIntoView({block: 'center'}); v.style.height = '420px'; v.style.objectFit = 'contain'; }")
        pg.wait_for_function("() => document.getElementById('video').naturalWidth > 0", timeout=15000)
        api("/api/kassist/test", {"scene": "object", "pan": 50.0, "tilt": 50.0})
        if not pg.is_visible("#qs-kassist"):               # not a favourite (★): under «… mehr» like every new switch
            pg.click("#lv-more"); pg.wait_for_timeout(300)
        ok(pg.is_visible("#qs-kassist"), "Schalter 🎥 sichtbar (unter «… mehr», mit ★ in die Lieblingsreihe)")
        pg.click("#qs-kassist")
        pg.wait_for_selector("#kas-ov.pick", timeout=5000)
        info = pg.evaluate("() => { const o = document.getElementById('kas-ov'); const r = o.getBoundingClientRect(); return {w: r.width, h: r.height, "
                           "lab: o.querySelector('.kas-lab').textContent, pe: getComputedStyle(o).pointerEvents}; }")
        ok(info["w"] > 100 and info["pe"] == "auto" and "Tippe" in info["lab"], "Antippen: Overlay über dem Bild mit Hinweis «%s»" % info["lab"])
        pg.screenshot(path=os.path.join(tmp, "k1_tippen.png"))
        geo = pg.evaluate("() => { const v = document.getElementById('video'); const r = v.getBoundingClientRect(); const k = Math.min(r.width / v.naturalWidth, r.height / v.naturalHeight); "
                          "const w = v.naturalWidth * k, h = v.naturalHeight * k; return {l: r.left + (r.width - w) / 2, t: r.top + (r.height - h) / 2, w, h, rh: r.height}; }")
        ok(geo["rh"] - geo["h"] > 20, "Test-Aufbau: Bild mit schwarzem Rand oben / unten (%.0f px)" % (geo["rh"] - geo["h"]))
        n0 = len(posts)
        pg.mouse.click(geo["l"] + geo["w"] * 0.5, geo["t"] - 8)            # auf den schwarzen Rand: zählt nicht
        pg.wait_for_timeout(400)
        ok(len(posts) == n0, "Tipp auf den schwarzen Rand: nichts gesendet")
        want = (0.62, 0.41)
        pg.mouse.click(geo["l"] + geo["w"] * want[0], geo["t"] + geo["h"] * want[1])
        pg.wait_for_function("() => window.mwKassist && window.mwKassist.state() && window.mwKassist.state().on", timeout=8000)
        d = json.loads(posts[-1] or "{}") if len(posts) > n0 else {}
        ok(abs(d.get("x", -1) - want[0]) < 0.01 and abs(d.get("y", -1) - want[1]) < 0.01 and d.get("action") == "start",
           "Tipp sendet die richtigen Bild-Koordinaten (%s, erwartet %s)" % ((d.get("x"), d.get("y")), want))
        pg.wait_for_timeout(1200)
        bx = pg.evaluate("() => { const b = document.querySelector('#kas-ov .kas-box'); const r = b.getBoundingClientRect(); return {d: getComputedStyle(b).display, w: r.width, h: r.height, "
                         "lab: document.querySelector('#kas-ov .kas-lab').textContent, on: document.getElementById('qs-kassist').classList.contains('on')}; }")
        ok(bx["d"] == "block" and bx["w"] > 5 and bx["h"] > 5 and bx["on"], "Rahmen ums Ziel sichtbar, Schalter leuchtet (%s)" % bx["lab"])
        sw = pg.evaluate("() => document.documentElement.scrollWidth")
        ok(sw <= 391, "iPhone 390 px: kein seitliches Scrollen (%d)" % sw)
        pg.screenshot(path=os.path.join(tmp, "k2_folgt.png"))
        pg.click("#qs-kassist")
        pg.wait_for_timeout(800)
        st = pg.evaluate("() => ({ov: (() => { const o = document.getElementById('kas-ov'); return o ? getComputedStyle(o).display : 'none'; })(), "
                         "on: document.getElementById('qs-kassist').classList.contains('on')})")
        _c, s = api("/api/kassist")
        ok(st["ov"] == "none" and not st["on"] and not s.get("on"), "nochmals antippen = aus, Overlay weg")
        pg.screenshot(path=os.path.join(tmp, "k3_aus.png"))
        ok(not errs, "keine JS-Fehler %s" % errs[:3])
        br.close()
    print("   Bilder: %s/k*.png" % tmp)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--browser", action="store_true")
    ap.add_argument("--nur", default="a,b")
    ap.add_argument("--bilder", default="")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                               key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1])
    print("Kamera-Assistent · %s" % os.path.basename(datei))
    tmp = tempfile.mkdtemp(prefix="mw_kas_")
    try:
        if "a" in a.nur:
            teil_a(datei)
        if "b" in a.nur:
            teil_b(datei, tmp, a.browser)
    finally:
        if a.bilder:
            os.makedirs(a.bilder, exist_ok=True)
            for f in glob.glob(os.path.join(tmp, "k*.png")):
                shutil.copy(f, a.bilder)
        shutil.rmtree(tmp, ignore_errors=True)
    if FEHLER:
        print("Kamera-Assistent: %d FEHLER" % len(FEHLER)); sys.exit(1)
    print("Kamera-Assistent: OK")


if __name__ == "__main__":
    main()
