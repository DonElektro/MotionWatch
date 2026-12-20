#!/usr/bin/env python3
"""Test «📸 Panorama / 360°-Foto» (Teil 639zzzzzzzzzzzzzf) – ohne Kamera und ohne Servos: MW_PANO_TEST=1 gibt dem Kopf eine
künstliche 360°-Welt, in die die «Kamera» schaut (die Bilder entstehen aus den Kopf-Winkeln).
A) im eigenen Prozess: Selbsttest des Teils (Schrittplanung 180° / 280° / 360°, 360° aus den Winkeln, GPano-XMP, Nadir Variante 4,
   Spherical-V1 im MP4, Alarm, Rechte), dazu: Ausrichtung bei ungenauem Servo, Laufzeit / RAM Schnell / Hoch
B) über HTTP: Rechte (Gast / Kind 403, Admin), Start Breit Schnell -> Rucksack (Ordner «📸 Panorama») + Verlauf (Art pano, Filter),
   360° Schnell -> GPano lesbar, Abbruch bei Alarm (Kopf frei), Abbrechen von Hand, Zeitraffer-Bildart (5-Min.-Grenze) + 360°-Video
   mit Spherical-Metadaten (wenn ffmpeg da), Rucksack-Filter; mit --browser: Handy 390 px – Knopf 📸 neben 📷, Fenster mit «×»,
   Fortschritt, Ergebnis, «⛶ Vollbild» (360° und Panorama), Verlauf-Filter + Vollbild, Rucksack ⛶, keine JS-Fehler.
Breite × Höhe (Besitzer 20.12.2026): Plan 90° / 180° / 270° / rundum × 1 / 2 / 3 Reihen (Bilder, Abdeckung, Mitte = aktuelle Richtung,
   Grenzen), Zusammensetzen mit der Attrappe (Seitenverhältnis wie geplant, nahtlos = passt zur Welt), Merken der Wahl, Pi-Fenster mit
   Ersatz-Widgets; HTTP: Start mit Breite / Höhe, gemerkt, Zeitraffer mit zwei Grössen; Browser: Dialog bei 390 px ohne Überlauf, mit ×.

    python3 werkzeuge/panorama_test.py [--datei webcam_bewegung_X_Y_Z.py] [--browser] [--nur a,b]
"""
import argparse
import glob
import json
import os
import re
import resource
import shutil
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ki_test as K  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FEHLER = K.FEHLER
MOS_OK = "() => [...document.querySelectorAll('#pnr-mos .pnr-c.ok img')].filter(i => i.complete && i.naturalWidth > 0).length"
ok = K.ok


def teil_a(datei):
    print("A) im eigenen Prozess", flush=True)
    os.environ["MOTIONWATCH_HOME"] = tempfile.mkdtemp(prefix="mw_pano_home_")
    ns = {"__name__": "mw_pano_test", "__file__": os.path.abspath(datei)}
    exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
    ns["log_event"] = lambda *a, **k: None
    r = ns["pnr_selftest"]()
    ok(r.startswith("plan"), "Selbsttest pnr_selftest: " + r)
    # Pi-Fenster: derselbe Knopf neben «Foto», in den Lieblingen gleich danach (ohne Bildschirm: die Liste der Schnellschalter)
    App = ns["App"]

    class _F:
        watch = None
    f = _F()
    for n in ("_set", "_sim_toggle", "_games_toggle", "_relay_quick", "_recal", "_v3_next", "_tk_head", "_tkv_more"):
        setattr(f, n, lambda *a, **k: True)
    q = App._qs_list(f)
    ids = [x["id"] for x in q]
    ok("pano" in ids and ids.index("pano") == ids.index("photo") + 1, "Fenster: Schnellschalter «◠ Panorama» direkt nach «Foto»")
    fv = ns["tkv_qs_state"](q)[2]
    ok(fv.index("pano") == fv.index("photo") + 1, "Fenster: in der Lieblingsreihe neben «Foto» (%s)" % fv)
    ok(any(t[1] == "pano_badge_place" for t in ns["TOGGLES"]) and ns["CFG"]["pano_badge_place"] is False,
       "Schalter «Ort im Abzeichen» (Web + Fenster aus derselben Liste), ab Werk aus")
    fenster_mosaik(ns)
    groesse_plan(ns)
    groesse_zusammensetzen(ns)
    groesse_merken(ns)
    zusammensetzen_wahl(ns)
    fenster_wahl(ns)
    np, cv2 = ns["np"], ns["cv2"]
    world = ns["_pnr_test_world"]()
    g360 = dict(hf=66.0, vf=41.0, hp=180.0, ht=90.0, pan=180.0, tilt=60.0, wrap=True)
    g180 = dict(g360, hp=90.0, pan=90.0, wrap=False)
    rng = np.random.default_rng(3)
    p = ns["pnr_plan"]("sphere", "fast", 50.0, g360)
    base = [{"img": ns["pnr_render_view"](world, a, e, 66, 41, (640, 360)), "az": a, "el": e, "hf": 66.0, "vf": 41.0, "wrap": True}
            for _p, _t, a, e in p["pos"]]
    shots = [dict(s, az=s["az"] + rng.uniform(-2, 2), el=s["el"] + rng.uniform(-1.5, 1.5)) for s in base]
    before = np.std([s["az"] - b["az"] for s, b in zip(shots, base)])
    ns["pnr_project"](shots, "equi", "fast", "sphere")
    after = np.std([s["az"] - b["az"] for s, b in zip(shots, base)])
    ok(after < before * 0.7, "ungenauer Servo (±2°): Ausrichtung aus den Überlappungen verbessert (%.2f° -> %.2f°)" % (before, after))
    # Laufzeit / RAM (dieser Rechner; der Pi 5 ist etwa 3-4 x langsamer)
    for kind, q, g, sz in (("wide", "fast", g180, (1280, 720)), ("sphere", "fast", g180, (1280, 720)), ("wide", "high", g180, (2150, 1210)),
                           ("sphere", "high", g360, (1470, 827))):
        pl = ns["pnr_plan"](kind, q, 50.0, g)
        sh = [{"img": ns["pnr_render_view"](world, a, e, 66, 41, sz), "az": a, "el": e, "hf": 66.0, "vf": 41.0, "wrap": g["wrap"]}
              for _p, _t, a, e in pl["pos"]]
        t0 = time.time(); r0 = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        res = None
        if kind == "wide" and q == "high":
            res = ns["pnr_stitch_cv"]([s["img"] for s in sh], pl["cover_a"] / (41 * 0.9))
        if res is None:
            res, cov, _g = ns["pnr_project"](sh, "equi" if kind == "sphere" else "cyl", q, kind)
            if kind == "sphere":
                res = ns["pnr_nadir"](res, cov, date_txt="19.12.2026", place="")
        dt = time.time() - t0
        print("   %s %s: %d Bilder, %d x %d, Zusammensetzen %.1f s, max. RSS %d MB, Fahrplan ~%d s"
              % (kind, q, pl["n"], res.shape[1], res.shape[0], dt, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024, pl["eta"]))
        ok(res.shape[1] <= ns["PNR_Q"][q]["sphw" if kind == "sphere" else "maxw"], "%s %s: Grösse begrenzt (%d px)" % (kind, q, res.shape[1]))
        del sh, res


G180 = dict(hf=66.0, vf=41.0, hp=90.0, ht=90.0, pan=90.0, tilt=60.0, wrap=False)       # MG90S, Schwenk-Grenze 90°, Neige-Grenze 60°
G360 = dict(G180, hp=180.0, pan=180.0, wrap=True)                                     # ein 360°-Servo


def groesse_plan(ns):
    """20.12.2026: Plan für 90 / 180 / 270 / rundum × 1 / 2 / 3 Reihen"""
    plan = ns["pnr_plan"]
    for gname, g in (("180°-Servo", G180), ("360°-Servo", G360)):
        for q in ("fast", "high"):
            vorher = {}
            for wd in (90, 180, 270, 360):
                for r in (1, 2, 3):
                    for pan_now in (50.0, 62.0):
                        p = plan("wide", q, 50.0, g, width=wd, rows=r, pan_now=pan_now)
                        c = (pan_now - 50.0) / 50.0 * g["hp"]
                        az = sorted({x[2] for x in p["pos"]})
                        els = sorted({x[3] for x in p["pos"]})
                        st = g["hf"] * (1.0 - p["ov"]) + 1e-6
                        reach = 2.0 * g["pan"] + g["hf"]
                        soll = min(wd, 360.0) if g["wrap"] else min(wd, 360.0, reach)
                        tag = "%s %s %d°×%d Mitte %+.0f°" % (gname, q, wd, r, c)
                        fehler = []
                        if p["rows"] != r or len(els) != r:
                            fehler.append("Reihen %d" % p["rows"])
                        if any(b - a > st for a, b in zip(az, az[1:])):
                            fehler.append("Lücke zwischen Bildern")
                        if any(b - a > g["vf"] * (1.0 - p["ov"]) + 1e-6 for a, b in zip(els, els[1:])):
                            fehler.append("Lücke zwischen Reihen")
                        if not all(0.0 <= x[0] <= 100.0 and 0.0 <= x[1] <= 100.0 for x in p["pos"]):
                            fehler.append("ausserhalb des Servos")
                        if not g["wrap"] and (min(az) < -g["pan"] - 1e-6 or max(az) > g["pan"] + 1e-6):
                            fehler.append("über die Schwenk-Grenze")
                        if max(abs(e) for e in els) > g["tilt"] + 1e-6:
                            fehler.append("über die Neige-Grenze")
                        if p["n"] > 48:
                            fehler.append("zu viele Bilder")
                        lim = not g["wrap"] and (c - (wd - g["hf"]) / 2.0 < -g["pan"] - 0.5 or c + (wd - g["hf"]) / 2.0 > g["pan"] + 0.5)
                        if not lim:
                            if abs(p["cover_a"] - soll) > 1.0:
                                fehler.append("Abdeckung %.0f° statt %.0f°" % (p["cover_a"], soll))
                            if wd < 360 and abs((az[0] + az[-1]) / 2.0 - c) > 0.5:
                                fehler.append("Mitte %.1f° statt %.1f°" % ((az[0] + az[-1]) / 2.0, c))
                            if p["lim_a"] != (soll < wd - 1):
                                fehler.append("Hinweis falsch")
                        elif not p["lim_a"]:
                            fehler.append("begrenzt, aber kein Hinweis")
                        if r > 1 and abs((els[0] + els[-1]) / 2.0) > 0.5:
                            fehler.append("Reihen nicht um die aktuelle Höhe")
                        if pan_now == 50.0:
                            if vorher.get((wd - 90, r), 0) > p["n"] or vorher.get((wd, r - 1), 0) >= p["n"]:
                                fehler.append("mehr Breite / Reihen = mehr Bilder (%d)" % p["n"])
                            vorher[(wd, r)] = p["n"]
                        if fehler:
                            ok(False, "Plan %s: %s" % (tag, ", ".join(fehler)))
            print("   Plan %s %s: 90°×1 %d Bilder … rundum×3 %d Bilder" % (gname, q, vorher[(90, 1)], vorher[(360, 3)]))
    ok(True, "Plan 90 / 180 / 270 / rundum × 1 / 2 / 3 Reihen, 180°- und 360°-Servo, Mitte, Grenzen, Abdeckung (96 Pläne)")
    # Grenzen: Kopf weit rechts (+54°) -> rechts abgeschnitten + Hinweis; Kopf ganz oben -> das Band rückt hinein
    p = plan("wide", "fast", 50.0, G180, width=180, rows=2, pan_now=80.0)
    ok(p["lim_a"] and max(x[2] for x in p["pos"]) <= 90.0 and abs(p["cover_a"] - (90.0 + 3.0 + 66.0)) < 1.0,
       "Schwenk-Grenze: nur %.0f° breit, Hinweis" % p["cover_a"])
    p = plan("wide", "high", 100.0, G180, width=180, rows=3, pan_now=50.0)
    els = sorted({x[3] for x in p["pos"]})
    ok(p["rows"] == 3 and abs(els[-1] - 60.0) < 1e-6 and not p["lim_r"], "Neige-Grenze: oberste Reihe bei 60°, 3 Reihen (%s)" % els)
    p = plan("wide", "fast", 50.0, dict(G180, tilt=20.0), width=180, rows=3)
    ok(p["rows"] == 2 and p["lim_r"], "kleine Neige-Grenze (±20°): nur %d Reihen + Hinweis" % p["rows"])
    s = plan("sphere", "fast", 50.0, G180)
    ok(s["ratio"] == 2.0 and s["mode"] == "equi", "360°-Kugelfoto unverändert 2:1")


def _welt_ref(ns, world, g, mode):
    """die Attrappen-Welt (äquirektangular) in derselben Projektion wie das Ergebnis"""
    np, cv2 = ns["np"], ns["cv2"]
    ys, xs = np.mgrid[0:g["H"], 0:g["W"]]
    az, el = ns["_pnr_out_dirs"](mode, ys, xs, g)
    Hw, Ww = world.shape[:2]
    mx = (((az + 180.0) % 360.0) / 360.0 * Ww - 0.5).astype(np.float32)
    my = ((90.0 - el) / 180.0 * Hw - 0.5).astype(np.float32)
    return cv2.remap(world, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)


def groesse_zusammensetzen(ns):
    """mit der Attrappe zusammensetzen: Seitenverhältnis wie geplant (±20 %), passt zur Welt (nahtlos), Grösse begrenzt"""
    np = ns["np"]
    world = ns["_pnr_test_world"]()
    for g, q, wd, r in ((G180, "fast", 180, 1), (G180, "fast", 180, 2), (G180, "fast", 90, 3), (G180, "fast", 270, 3), (G180, "fast", 360, 2),
                        (G360, "fast", 360, 2), (G180, "high", 180, 2), (G360, "fast", 90, 1)):
        p = ns["pnr_plan"]("wide", q, 50.0, g, width=wd, rows=r, pan_now=55.0)
        sz = (960, 540)
        sh = [{"img": ns["pnr_render_view"](world, a, e, g["hf"], g["vf"], sz), "az": a, "el": e, "hf": g["hf"], "vf": g["vf"],
               "wrap": p["full"], "c_az": p["c_az"]} for _p, _t, a, e in p["pos"]]
        res, cov, gg = ns["pnr_project"](sh, p["mode"], q, "wide")
        ref = _welt_ref(ns, world, gg, p["mode"])
        m = cov > 0
        d = float(np.mean(np.abs(res[m].astype(np.int16) - ref[m].astype(np.int16))))
        out = ns["pnr_fit"](ns["_pnr_crop"](res), ns["PNR_Q"][q]["maxw"])
        h, w = out.shape[:2]
        schwarz = float((out.max(2) < 3).mean())
        tag = "%s %s %d°×%d (%s)" % ("360°-Servo" if g["wrap"] else "180°-Servo", q, wd, r, p["mode"])
        ok(abs(w / float(h) / p["ratio"] - 1.0) <= 0.2 and schwarz < 0.02 and d < 22.0 and max(w, h) <= ns["PNR_Q"][q]["maxw"],
           "Zusammensetzen %s: %d × %d = %s (geplant %s), schwarz %.1f %%, Abweichung zur Welt %.1f"
           % (tag, w, h, ns["pnr_ratio_txt"](w / float(h)), ns["pnr_ratio_txt"](p["ratio"]), schwarz * 100, d))
    # Stitcher (Hoch) mit zwei Reihen: entweder ein passendes Bild oder None (dann die eigene Projektion)
    p = ns["pnr_plan"]("wide", "high", 50.0, G180, width=180, rows=2, pan_now=50.0)
    imgs = [ns["pnr_render_view"](world, a, e, 66.0, 41.0, (1440, 810)) for _p, _t, a, e in p["pos"]]
    st = ns["pnr_stitch_cv"](imgs, p["ratio"])
    ok(st is None or 0.6 <= st.shape[1] / float(st.shape[0]) / p["ratio"] <= 1.6,
       "Stitcher 180°×2: %s" % ("Rückfall eigene Projektion" if st is None else "%d × %d" % (st.shape[1], st.shape[0])))


def groesse_merken(ns):
    CFG = ns["CFG"]
    keep = (CFG.get("pano_width"), CFG.get("pano_rows"))
    try:
        ok(ns["DEFAULTS"].get("pano_width") == 180 and ns["DEFAULTS"].get("pano_rows") == 2, "ab Werk 180° · 2 Reihen")
        ns["pnr_choice_save"](270, 3)
        ok(ns["pnr_choice"]() == (270, 3) and ns["settings_data"]()["cfg"].get("pano_width") == 270, "Wahl gemerkt (CFG, gespeichert)")
        ok(ns["pnr_choice"](999, "x") == (180, 2) and ns["pnr_choice"]("90", 1.0) == (90, 1), "ungültige Werte -> ab Werk")
        p = ns["pnr_plan"]("wide", "fast", 50.0, G360, pan_now=50.0)
        ok(p["width"] == 270 and p["rows"] == 3, "ohne Angabe: die gemerkte Wahl")
    finally:
        CFG["pano_width"], CFG["pano_rows"] = keep


def zusammensetzen_wahl(ns):
    """20.12.2026 20:18: «Zusammensetzen» – drei Werte, ab Werk Automatisch, gemerkt, Zeit je Wahl, Hinweis bei vielen Bildern"""
    CFG = ns["CFG"]
    keep = (CFG.get("pano_width"), CFG.get("pano_rows"), CFG.get("pano_join"))
    try:
        ok(ns["DEFAULTS"].get("pano_join") == "auto" and ns["PNR_JOINS"] == ("auto", "stitch", "angles"), "Zusammensetzen: drei Werte, ab Werk «Automatisch»")
        m = ns["pnr_join_method"]
        ok(m("wide", "high", 6, "auto") == "stitch" and m("wide", "high", 10, "auto") == "angles" and m("wide", "fast", 6, "auto") == "angles",
           "Automatisch wie heute: Stitcher nur bei «Hoch» bis 9 Bilder")
        ok(m("wide", "fast", 27, "stitch") == "stitch" and m("wide", "high", 6, "angles") == "angles", "Immer Stitcher / Immer eigene Projektion")
        ok(all(m("sphere", q, 8, j) == "angles" for q in ("fast", "high") for j in ("auto", "stitch", "angles")), "360°: immer eigene Projektion")
        ns["pnr_choice_save"](180, 2, "stitch")
        ok(ns["pnr_join_choice"]() == "stitch" and ns["settings_data"]()["cfg"].get("pano_join") == "stitch", "Wahl gemerkt")
        ok(ns["pnr_join_choice"]("quatsch") == "auto", "ungültig -> Automatisch")
        for q, wd, r in (("fast", 90, 1), ("high", 180, 2), ("high", 270, 3)):
            p = ns["pnr_plan"]("wide", q, 50.0, G180, width=wd, rows=r, pan_now=50.0, join="stitch")
            e = p["eta_j"]
            ok(e["stitch"] >= e["angles"] and p["eta"] == e["stitch"] and p["slow"] == (p["n"] > 9),
               "Zeit je Wahl %s %d°×%d (%d Bilder): auto %ss · Stitcher %ss · eigene %ss%s"
               % (q, wd, r, p["n"], e["auto"], e["stitch"], e["angles"], " · Hinweis «mehrere Minuten»" if p["slow"] else ""))
        txt, hs, p = ns["pnr_window_info"]("wide", "high", 270, 3, "stitch")
        ok(any(ns["tr"]("With many pictures the stitcher can take several minutes") in h and str(p["eta"]) in h for h in hs),
           "Hinweis mit geschätzter Zeit (%s)" % [h for h in hs if "⏳" in h])
    finally:
        CFG["pano_width"], CFG["pano_rows"], CFG["pano_join"] = keep


def fenster_wahl(ns):
    """das Pi-Fenster: dieselben Auswahlen wie im Web (Ersatz-Widgets, kein Bildschirm)"""
    made = {"btn": [], "forget": 0, "start": None, "labels": []}

    class _W:
        def __init__(self, *a, **k):
            self.k = dict(k)
            if "command" in k:
                made["btn"].append(self)
            if "text" in k:
                made["labels"].append(self)
        def pack(self, *a, **k): pass
        def pack_forget(self): made["forget"] += 1
        def configure(self, **k): self.k.update(k)
        config = configure
        def title(self, *a): pass
        def winfo_exists(self): return True
        def lift(self): pass
        def destroy(self): pass
        def after(self, *a): pass

    class _TK:
        Toplevel = Label = Frame = Button = Canvas = _W
    keep = {k: ns.get(k) for k in ("tk", "pnr_start", "pnr_window_progress", "messagebox")}
    CFG = ns["CFG"]
    kc = (CFG.get("pano_width"), CFG.get("pano_rows"), CFG.get("pano_join"))

    class _MB:
        @staticmethod
        def showinfo(*a): pass
    ns["tk"], ns["messagebox"] = _TK, _MB
    ns["pnr_start"] = lambda kind, q, by, who, tl=False, width=None, rows=None, join=None: (made.__setitem__("start", (kind, q, width, rows, join)), (True, ""))[1]
    ns["pnr_window_progress"] = lambda app: None
    try:
        class _App:
            root = _W()
        w = ns["pnr_window_choose"](_App())
        txt = lambda b: str(b.k.get("text", ""))
        names = [txt(b) for b in made["btn"]]
        tr = ns["tr"]
        ok(all(any(n == tr(x) for n in names) for x in ("90°", "180°", "270°", "all round", "1 row", "2 rows", "3 rows", "Automatic",
                                                         "Always stitcher", "Always own projection"))
           and any(n.startswith("× " + tr("Close")) for n in names) and any(tr("Start") in n for n in names),
           "Pi-Fenster: Breite / Höhe als Knöpfe, ▶ Starten, × Schliessen (%s)" % names)
        info = str(w._pnr_info.k.get("text", ""))
        ok(tr("Aspect ratio") in info and "≈" in info and tr("about") in info, "Pi-Fenster: Seitenverhältnis + Zeit (%s)" % info)
        w._pnr_pick("width", 90); w._pnr_pick("rows", 3)
        info2 = str(w._pnr_info.k.get("text", ""))
        ok(info2 != info and (CFG["pano_width"], CFG["pano_rows"]) == (90, 3), "Pi-Fenster: Wahl ändert die Zeile live und wird gemerkt (%s)" % info2)
        w._pnr_pick("join", "stitch"); w._pnr_pick("width", 270)
        hint = str(w._pnr_hint.k.get("text", ""))
        ok(CFG["pano_join"] == "stitch" and "⏳" in hint, "Pi-Fenster: «Immer Stitcher» gemerkt, Hinweis bei vielen Bildern (%s)" % hint.replace("\n", " | "))
        w._pnr_pick("width", 90)
        f0 = made["forget"]
        w._pnr_pick("kind", "sphere")
        ok(made["forget"] >= f0 + 3, "Pi-Fenster: beim 360°-Kugelfoto keine Breite / Höhe / Zusammensetzen")
        w._pnr_pick("kind", "wide")
        w._pnr_go()
        ok(made["start"] == ("wide", "fast", 90, 3, "stitch"), "Pi-Fenster: Start mit Breite / Höhe / Zusammensetzen (%s)" % (made["start"],))
    finally:
        CFG["pano_width"], CFG["pano_rows"], CFG["pano_join"] = kc
        ns.update({k: v for k, v in keep.items() if v is not None})


def fenster_mosaik(ns):
    """5.12.0: das Fenster der laufenden Aufnahme (Tkinter) mit Ersatz-Widgets – hier gibt es kein Tkinter / keinen Bildschirm"""
    calls = {"img": 0, "rect": 0, "cur": 0, "info": ""}

    class _W:
        def __init__(self, *a, **k):
            self.k = k
        def pack(self, *a, **k): pass
        def configure(self, **k):
            if "text" in k and "🧩" in str(k["text"]):
                calls["info"] = k["text"]
        config = configure
        def title(self, *a): pass
        def winfo_exists(self): return True
        def lift(self): pass
        def destroy(self): pass
        def after(self, *a): pass
        def delete(self, *a): pass
        def create_rectangle(self, *a, **k):
            calls["rect"] += 1
            if k.get("width") == 3:
                calls["cur"] += 1
            return calls["rect"]
        def create_image(self, *a, **k):
            calls["img"] += 1
            return 1
        def itemconfigure(self, *a, **k): pass

    class _TK:
        Toplevel = Label = Canvas = Frame = Button = _W
    try:
        from PIL import Image as _Img
    except ImportError:
        _Img = None

    class _ITk:
        @staticmethod
        def PhotoImage(im):
            return im
    keep = {k: ns.get(k) for k in ("tk", "Image", "ImageTk")}
    ns["tk"], ns["ImageTk"] = _TK, _ITk
    if _Img is not None:
        ns["Image"] = _Img
    PNR = ns["PNR"]
    try:
        pl = ns["pnr_plan"]("sphere", "fast", 50.0, dict(hf=66.0, vf=41.0, hp=180.0, ht=90.0, pan=180.0, tilt=60.0, wrap=True))
        PNR.update(busy=True, phase="move", step=4, n=pl["n"], t0=ns["time"].time() - 6, eta=30.0, seq=99, grid=ns["pnr_grid"](pl["pos"]), thumbs={},
                   join_est=3.0)
        img = ns["np"].full((270, 480, 3), 120, ns["np"].uint8)
        for i in range(3):
            ns["pnr_thumb_put"](i, img)

        class _App:
            root = _W()
        ns["pnr_window_progress"](_App())
        ok(calls["img"] == (3 if _Img is not None else 0) and calls["cur"] == 1 and ("Abdeckung" in calls["info"] or "Coverage" in calls["info"]),
           "Fenster: Mosaik mit %d kleinen Bildern, aktuelles Feld markiert, «%s»" % (calls["img"], calls["info"]))
        ok(calls["rect"] >= pl["n"], "Fenster: alle %d Felder gezeichnet (%d)" % (pl["n"], calls["rect"]))
    finally:
        PNR.update(busy=False, grid=None, thumbs={})
        ns.update({k: v for k, v in keep.items() if v is not None})


def teil_b(datei, tmp, browser):
    print("B) über HTTP" + (" + Browser 390 px" if browser else ""), flush=True)
    os.environ["MW_PANO_TEST"] = "1"
    p, base, op = K.start_mw(datei, tmp, "pcfg", {"timelapse_on": False}, model=False)
    try:
        api = lambda path, d=None, u="admin", pw=K.PW: K.http_api(op, base, path, d, u, pw)
        c1, _ = api("/api/pano", {"action": "start", "kind": "wide", "quality": "fast"}, "gast", "gast-pw-123")
        c2, _ = api("/api/pano", None, "kind", "kind-pw-123")
        ok(c1 == 403 and c2 == 403, "Gast / Kind: kein Panorama (%d, %d) – wie der Foto-Knopf" % (c1, c2))

        def warten(seq, t=120):
            s = {}
            for _i in range(t * 4):
                _c, s = api("/api/pano")
                if not s.get("busy") and s.get("seq", 0) >= seq:
                    return s
                time.sleep(0.25)
            return s
        c, r = api("/api/pano")
        ok(c == 200 and r.get("head") and r.get("plans", {}).get("wide_fast"), "Stand + Pläne %s" % str(r.get("plans"))[:120])
        c, r = api("/api/pano", {"action": "start", "kind": "wide", "quality": "fast"})
        ok(c == 200 and r.get("busy"), "Breit / Schnell gestartet")
        s = warten(r.get("seq", 1))
        res = s.get("result") or {}
        ok(s.get("msg") == "done" and res.get("where") == "rucksack" and res.get("rec", "").startswith("pano_"),
           "Breit fertig: Rucksack + Verlauf (%s)" % str(res)[:200])
        c, lst = api("/api/recordings?kind=pano")
        ok(c == 200 and any(it.get("pano") == "wide" for it in lst.get("items", [])), "Verlauf: Filter «📸 Panorama» findet es")
        c, l2 = api("/api/recordings?kind=p360")
        ok(c == 200 and not l2.get("items"), "Verlauf: Filter «🌐 360°» leer")
        c, tz = api("/api/tausch?area=all&folder=" + "%F0%9F%93%B8%20Panorama")
        ok(c == 200 and any(f.get("pano") == "wide" for f in tz.get("files", [])), "Rucksack: Ordner «📸 Panorama», Art wide")
        groesse_http(api, warten)
        c, r = api("/api/pano", {"action": "start", "kind": "sphere", "quality": "fast"})
        s = warten(r.get("seq", 2))
        res = s.get("result") or {}
        ok(s.get("msg") == "done" and res.get("kind") == "sphere" and res.get("w") == 2 * res.get("h"), "360° fertig, 2:1 (%s)" % str(res)[:160])
        rp = os.path.join(tmp, "pcfg_home")
        jpgs = [f for f in glob.glob(os.path.join(tmp, "**", "p360_*.jpg"), recursive=True)]
        if jpgs:
            data = open(jpgs[0], "rb").read()
            ok(b"GPano:ProjectionType=\"equirectangular\"" in data and b"http://ns.adobe.com/xap/1.0/" in data[:4000], "360°-JPEG mit GPano-XMP")
        else:
            ok(False, "360°-Datei im Verlauf nicht gefunden (%s)" % rp)
        mosaik_test(api, op, base, warten)                 # 5.12.0 (vor Alarm / Abbruch: danach ist kein Ergebnis offen)
        # Abbruch bei Alarm
        api("/api/pano/test", {"slow": 0.15})
        c, r = api("/api/pano", {"action": "start", "kind": "sphere", "quality": "high"})
        time.sleep(0.6)
        api("/api/pano/test", {"alarm": True})
        s = warten(r.get("seq", 3), 60)
        api("/api/pano/test", {"alarm": False})
        ok(s.get("msg") == "alarm", "Alarm bricht die Fahrt ab (%s)" % s.get("msg"))
        c, r = api("/api/pano", {"action": "start", "kind": "sphere", "quality": "high"})
        time.sleep(0.4)
        api("/api/pano", {"action": "cancel"})
        s = warten(r.get("seq", 4), 60)
        ok(s.get("msg") == "stopped", "Abbrechen von Hand (%s)" % s.get("msg"))
        c, r = api("/api/pano/test", {})
        ok(r.get("thumbs") == 0, "nach Abbruch: kleine Bilder aus dem RAM (%s)" % r.get("thumbs"))
        api("/api/pano/test", {"slow": 0})
        # Zeitraffer: Bildart 360°, 5-Min.-Grenze, Video mit Spherical-Metadaten
        c, r = api("/api/text", {"key": "timelapse_kind", "value": "sphere"})
        ok(c == 200 and r.get("ok"), "Zeitraffer-Bildart «🌐 360°» einstellbar")
        c, r = api("/api/pano/test", {"tl_plan": 1})
        ok(r.get("tl_gap_min") == 5.0, "Zeitraffer-Abstand mindestens 5 Min. (eingestellt 1 Min.: %s)" % r.get("tl_gap_min"))
        c, r = api("/api/pano/test", {"tl_shots": 2})
        ok(r.get("ok") and r.get("n", 0) >= 2, "Zeitraffer: 2 Panoramas in den Zeitraffer-Ordner (%s)" % r)
        if shutil.which("ffmpeg"):
            c, r = api("/api/pano/test", {"tl_render": 1})
            ok(r.get("ok") and r.get("spherical"), "360°-Zeitraffer-Video mit Spherical-Metadaten (%s)" % r)
            c, lst = api("/api/recordings?kind=p360")
            ok(any(it.get("kind") == "video" for it in lst.get("items", [])), "Verlauf: 360°-Video unter «🌐 360°»")
        else:
            print("   (ohne ffmpeg: Zeitraffer-Video übersprungen)")
        # 20.12.2026: Zeitraffer aus breiten Panoramas mit zwei verschiedenen Grössen -> eingepasst (schwarze Ränder), nicht verzerrt
        api("/api/text", {"key": "timelapse_kind", "value": "pano"})
        api("/api/pano", {"action": "choice", "width": 90, "rows": 3})
        c, r1 = api("/api/pano/test", {"tl_shots": 1})
        api("/api/pano", {"action": "choice", "width": 270, "rows": 1})
        c, r2 = api("/api/pano/test", {"tl_shots": 1})
        api("/api/pano", {"action": "choice", "width": 180, "rows": 2})
        ok(r1.get("n") == 1 and r2.get("n") == 1, "Zeitraffer: Panoramas 90°×3 und 270°×1")
        if shutil.which("ffmpeg"):
            c, r = api("/api/pano/test", {"tl_render": 1})
            ok(r.get("render", "").startswith("made tlv_pano_"), "Zeitraffer-Video aus verschieden grossen Panoramas (%s)" % r.get("render"))
        api("/api/text", {"key": "timelapse_kind", "value": "photo"})
        if browser:
            browser_test(base, tmp, api)
    finally:
        p.terminate()
        try:
            p.wait(20)
        except subprocess.TimeoutExpired:
            p.kill()
        os.environ.pop("MW_PANO_TEST", None)


def _wr(r):
    c = r.get("choice") or {}
    return {"width": c.get("width"), "rows": c.get("rows")}


def groesse_http(api, warten):
    """20.12.2026: Breite / Höhe über /api/pano – Pläne für jede Wahl, Start mit 90° × 3, gemerkt, Seitenverhältnis wie geplant"""
    c, r = api("/api/pano")
    pl = r.get("plans") or {}
    ok(_wr(r) == {"width": 180, "rows": 2} and all("wide_fast_%d_%d" % (w, n) in pl for w in (90, 180, 270, 360) for n in (1, 2, 3)),
       "ab Werk 180° · 2 Reihen, Pläne für jede Wahl (%s)" % r.get("choice"))
    p = pl.get("wide_fast_90_3") or {}
    c, r = api("/api/pano", {"action": "start", "kind": "wide", "quality": "fast", "width": 90, "rows": 3})
    s = warten(r.get("seq", 0))
    res = s.get("result") or {}
    ok(s.get("msg") == "done" and res.get("width") == 90 and res.get("rows") == 3, "Start 90° × 3 Reihen fertig (%s)" % str(res)[:160])
    if res.get("h"):
        q = res["w"] / float(res["h"])
        ok(p.get("ratio") and abs(q / p["ratio"] - 1.0) <= 0.2, "Seitenverhältnis %.2f wie geplant (%s)" % (q, p.get("rt")))
    c, r = api("/api/pano")
    ok(_wr(r) == {"width": 90, "rows": 3}, "Wahl gemerkt (%s)" % r.get("choice"))
    c, r = api("/api/pano", {"action": "choice", "width": 180, "rows": 2})
    ok(c == 200 and _wr(r) == {"width": 180, "rows": 2}, "Wahl ohne Start gemerkt (action «choice»)")
    c, r = api("/api/pano", {"action": "choice", "width": 180, "rows": 2}, "kind", "kind-pw-123")
    ok(c == 403, "Kind darf die Wahl nicht ändern (%d)" % c)
    # 20.12.2026 20:18: «Zusammensetzen»
    c, r = api("/api/pano")
    ok(r.get("choice", {}).get("join") == "auto" and "eta_j" in (r.get("plans") or {}).get("wide_fast_180_2", {}), "Zusammensetzen ab Werk «Automatisch», Zeit je Wahl im Plan")
    for join, q, wd, rw, want in (("stitch", "fast", 180, 1, ("stitcher", "angles_fallback")), ("angles", "high", 90, 1, ("angles",)),
                                  ("auto", "high", 90, 1, ("stitcher", "angles_fallback"))):
        c, r = api("/api/pano", {"action": "start", "kind": "wide", "quality": q, "width": wd, "rows": rw, "join": join})
        s = warten(r.get("seq", 0))
        res = s.get("result") or {}
        ok(s.get("msg") == "done" and res.get("join") == ("angles" if join == "angles" else "stitch") and res.get("method") in want,
           "Zusammensetzen «%s» %s: %s" % (join, q, res.get("method")))
    c, r = api("/api/pano")
    ok(r.get("choice", {}).get("join") == "auto", "Zusammensetzen gemerkt (%s)" % r.get("choice"))
    api("/api/pano/test", {"stitch_fail": True})
    c, r = api("/api/pano", {"action": "start", "kind": "wide", "quality": "fast", "width": 180, "rows": 2, "join": "stitch"})
    s = warten(r.get("seq", 0))
    api("/api/pano/test", {"stitch_fail": False})
    res = s.get("result") or {}
    ok(s.get("msg") == "done" and res.get("method") == "angles_fallback", "Stitcher scheitert -> eigene Projektion springt ein (%s)" % res.get("method"))
    api("/api/pano", {"action": "choice", "width": 180, "rows": 2, "join": "auto"})


def _roh(op, base, path, u="admin", pw=K.PW):
    import base64
    import urllib.error
    import urllib.request
    h = {"Authorization": "Basic " + base64.b64encode((u + ":" + pw).encode()).decode()}
    try:
        with op.open(urllib.request.Request(base + path, headers=h), timeout=30) as x:
            return x.status, x.read(), x.headers.get("Content-Type", "")
    except urllib.error.HTTPError as e:
        return e.code, b"", ""


def mosaik_test(api, op, base, warten):
    """5.12.0: Mosaik-Raster, Abdeckung, Restzeit, kleine Bilder (nur RAM), Rechte"""
    api("/api/pano/test", {"slow": 0.35})
    c, r = api("/api/pano", {"action": "start", "kind": "sphere", "quality": "fast"})
    seq = r.get("seq", 0)
    g = r.get("grid") or {}
    ok(c == 200 and g.get("rows") and len(g.get("cells", [])) == r.get("n"), "Mosaik: Raster beim Start (%s Reihen %s)" % (len(g.get("rows", [])), g.get("rows")))
    seen, covs, rests = [], [], []
    t0 = time.time()
    while time.time() - t0 < 60:
        c, s = api("/api/pano")
        if not s.get("busy"):
            break
        if s.get("grid") and s.get("phase") in ("move", "shot"):
            d = len(s["grid"]["done"])
            seen.append(d); covs.append(s.get("cover", 0)); rests.append((d, s.get("rest"), s.get("elapsed"), s.get("n")))
        time.sleep(0.5)
    ok(len(seen) >= 3 and seen[-1] > seen[0] and covs[-1] > covs[0] and all(b >= a for a, b in zip(covs, covs[1:])),
       "Mosaik: Felder füllen sich, Abdeckung steigt (%s … %s %%)" % (covs[:1], covs[-1:]))
    mid = [x for x in rests if 2 <= x[0] <= x[3] - 2]
    if mid:
        d, rest, el, n = mid[len(mid) // 2]
        want = (n - d) * (el / max(1, d)) + 14                 # + Zusammensetzen (360° Schnell, Schätzung Pi 5 oder zuletzt gemessen)
        ok(rest is not None and 0.4 * want - 14 <= rest <= 2.0 * want + 2, "Restzeit nachgerechnet: %s s bei %d/%d Bildern (erwartet ~%.0f s)" % (rest, d, n, want))
        ok(len({x[1] for x in rests}) > 2, "Restzeit ändert sich laufend (%s)" % [x[1] for x in rests[:8]])
    else:
        ok(False, "Restzeit: keine Messung mitten in der Fahrt")
    s = warten(seq, 60)
    ok(s.get("msg") == "done" and not s.get("grid"), "Mosaik: nach dem Ende kein Raster mehr im Stand")
    c, r = api("/api/pano/test", {})
    ok(r.get("thumbs") == 0, "nach dem Ende: kleine Bilder aus dem RAM (%s)" % r.get("thumbs"))
    c, _b, _t = _roh(op, base, "/api/pano/thumb/0.jpg?s=%d" % seq)
    ok(c == 404, "thumb-Route nach dem Ende: 404 (%d)" % c)
    # während der Fahrt: JPEG + Rechte
    c, r = api("/api/pano", {"action": "start", "kind": "wide", "quality": "fast"})
    seq = r.get("seq", 0)
    jpg = b""
    for _i in range(80):
        c, s = api("/api/pano")
        if s.get("grid", {}).get("done"):
            i0 = s["grid"]["done"][0]
            c, jpg, ty = _roh(op, base, "/api/pano/thumb/%d.jpg?s=%d" % (i0, seq))
            cg, _b, _t = _roh(op, base, "/api/pano/thumb/%d.jpg" % i0, "gast", "gast-pw-123")
            ck, _b, _t = _roh(op, base, "/api/pano/thumb/%d.jpg" % i0, "kind", "kind-pw-123")
            ok(c == 200 and jpg[:3] == b"\xff\xd8\xff" and "jpeg" in ty and len(jpg) < 20000,
               "thumb-Route liefert kleines JPEG (%d, %d Bytes)" % (c, len(jpg)))
            ok(cg == 403 and ck == 403, "thumb-Route: Gast / Kind 403 wie /api/pano (%d, %d)" % (cg, ck))
            break
        time.sleep(0.25)
    else:
        ok(False, "thumb-Route: kein Feld fertig")
    warten(seq, 60)
    api("/api/pano/test", {"slow": 0})


def browser_test(base, tmp, api=None):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw_:
        br = pw_.chromium.launch(args=["--no-proxy-server", "--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist",
                                       "--host-resolver-rules=MAP mw-lan.test 127.0.0.1"])   # 5.12.0: a name that is not «localhost» = no secure context
        ctx = br.new_context(viewport={"width": 390, "height": 844}, http_credentials={"username": "admin", "password": K.PW}, locale="de-CH",
                             has_touch=True, is_mobile=True, device_scale_factor=2,
                             permissions=["accelerometer", "gyroscope", "magnetometer"])   # 5.12.0: like a phone that allows the sensors
        ctx.add_init_script("try{localStorage.setItem('mw-lang','de');localStorage.setItem('mw-tours-seen','[\"live\",\"more\",\"guest\"]');"
                            "localStorage.setItem('mw-lv-knoepfe','1')}catch(e){}")
        pg = ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(base + "/", wait_until="domcontentloaded"); pg.wait_for_timeout(2500); K.weg(pg)
        pg.wait_for_selector("#qs-pano", state="attached", timeout=15000)
        pos = pg.evaluate("() => { const b = [...document.querySelectorAll('#qsw > button')].map(x => x.id); return [b.indexOf('qs-photo'), b.indexOf('qs-pano')]; }")
        ok(pos[0] >= 0 and pos[1] == pos[0] + 1, "Knopf 📸 direkt neben 📷 (%s)" % pos)
        vis = pg.evaluate("() => { const b = document.getElementById('qs-pano'); const r = b.getBoundingClientRect(); return r.width > 0 && getComputedStyle(b).display !== 'none'; }")
        ok(vis, "📸 sichtbar in der Lieblingsreihe")
        sw = pg.evaluate("() => document.documentElement.scrollWidth")
        ok(sw <= 391, "Live: kein seitliches Scrollen (%d)" % sw)
        pg.screenshot(path=os.path.join(tmp, "p1_live.png"))
        pg.click("#qs-pano"); pg.wait_for_selector("#pnr-go", timeout=10000)
        xs = pg.evaluate("() => [...document.querySelectorAll('.fx-bar button, .pnr-x')].filter(b => b.getBoundingClientRect().width > 0).length")
        ok(xs >= 1, "Panorama-Fenster mit sichtbarem «×»")
        groesse_browser(pg, api)
        pg.screenshot(path=os.path.join(tmp, "p2_wahl.png"))
        if api:
            api("/api/pano/test", {"slow": 1.2})            # 5.12.0: langsam genug, um das Mosaik wachsen zu sehen
        pg.click("#pnr-go")
        pg.wait_for_selector(".pnr-bar", timeout=8000)
        pg.wait_for_selector("#pnr-mos", timeout=8000)
        pg.wait_for_function("() => document.querySelectorAll('#pnr-mos .pnr-c.ok img').length >= 1", timeout=20000)
        pg.wait_for_timeout(300)
        n1 = pg.evaluate(MOS_OK)
        pg.wait_for_function("(n) => document.querySelectorAll('#pnr-mos .pnr-c.ok img').length > n", arg=n1, timeout=10000)
        pg.wait_for_timeout(400)
        n2 = pg.evaluate(MOS_OK)
        ok(n2 > n1 >= 1, "Mosaik: Felder füllen sich mit den kleinen Bildern (%d -> %d)" % (n1, n2))
        info = pg.evaluate("() => ({cov: (document.getElementById('pnr-cov') || {}).textContent || '', tm: (document.getElementById('pnr-time') || {}).textContent || '', "
                           "cur: document.querySelectorAll('#pnr-mos .pnr-c.cur').length, sw: document.documentElement.scrollWidth, "
                           "bx: (() => { const b = document.getElementById('pnr-box'); return b.scrollWidth - b.clientWidth; })()})")
        ok("Abdeckung" in info["cov"] and "%" in info["cov"] and "noch ca." in info["tm"], "Abdeckung + Restzeit sichtbar (%s · %s)" % (info["cov"], info["tm"]))
        ok(info["cur"] <= 1, "höchstens ein Feld hervorgehoben (%d)" % info["cur"])
        ok(info["sw"] <= 391 and info["bx"] <= 1, "iPhone 390 px: kein seitliches Scrollen (Seite %d, Fenster +%d)" % (info["sw"], info["bx"]))
        pg.screenshot(path=os.path.join(tmp, "p3_fortschritt.png"))
        if api:
            api("/api/pano/test", {"slow": 0})
        pg.wait_for_selector("#pnr-full", timeout=90000)
        pg.screenshot(path=os.path.join(tmp, "p4_fertig.png"))
        pg.click("#pnr-full"); pg.wait_for_selector("#pnv canvas", timeout=8000); pg.wait_for_timeout(1500)
        cv = pg.locator("#pnv canvas").bounding_box()
        pg.mouse.move(cv["x"] + 200, cv["y"] + 400); pg.mouse.down(); pg.mouse.move(cv["x"] + 80, cv["y"] + 380, steps=6); pg.mouse.up()
        pg.wait_for_timeout(500)
        pg.screenshot(path=os.path.join(tmp, "p5_vollbild_breit.png"))
        ok(pg.is_visible("#pnv-x"), "Vollbild: «×» sichtbar")
        pg.click("#pnv-x"); pg.wait_for_timeout(300)
        ok(pg.locator("#pnv").count() == 0, "Vollbild: × schliesst")
        if api:
            mosaik_browser(pg, tmp, base, api)
        # Verlauf › Aufnahmen: Filter 360° + Vollbild als Kugel
        pg.goto(base + "/recordings?kind=p360", wait_until="domcontentloaded"); pg.wait_for_timeout(2500); K.weg(pg)
        n = pg.evaluate("() => document.querySelectorAll('#f-kind button[data-kind=\"p360\"].sel').length")
        ok(n == 1, "Verlauf: Filter «🌐 360°» gewählt")
        it = pg.locator("#grid .card, #grid > *").first
        if it.count():
            it.click(); pg.wait_for_selector("#m-pano", timeout=8000)
            pg.click("#m-pano"); pg.wait_for_selector("#pnv canvas", timeout=8000); pg.wait_for_timeout(2000)
            cv = pg.locator("#pnv canvas").bounding_box()
            pg.mouse.move(cv["x"] + 200, cv["y"] + 400); pg.mouse.down(); pg.mouse.move(cv["x"] + 120, cv["y"] + 300, steps=6); pg.mouse.up()
            pg.wait_for_timeout(600)
            pg.screenshot(path=os.path.join(tmp, "p6_vollbild_360.png"))
            px = pg.evaluate("() => { const c = document.querySelector('#pnv canvas'); return [c.width, c.height]; }")
            ok(px[0] > 0, "360°-Kugel-Ansicht gezeichnet (%s)" % px)
            gyro_test(pg, tmp, "sphere")
            pg.click("#pnv-x")
        else:
            ok(False, "Verlauf: keine Karte für 360°")
        # Rucksack: Filter + ⛶
        pg.goto(base + "/tausch?ordner=" + "%F0%9F%93%B8%20Panorama#dateien", wait_until="domcontentloaded"); pg.wait_for_timeout(2500); K.weg(pg)
        pg.evaluate("() => { const k = document.getElementById('tz-kind'); k.value = 'p360'; k.dispatchEvent(new Event('change')); k.dispatchEvent(new Event('input')); }")
        pg.wait_for_timeout(2000)
        pg.screenshot(path=os.path.join(tmp, "p7_rucksack_filter.png"))
        n = pg.evaluate("() => { const t = document.querySelector('#tz-grid .tz-it:not(.tz-dir) .th'); if (t) t.click(); return document.querySelectorAll('#tz-grid .tz-it:not(.tz-dir)').length; }")
        if n:
            pg.wait_for_selector("#tz-pano", timeout=8000)
            ok(True, "Rucksack: Filter «🌐 360°» + «⛶ Vollbild» in der Vorschau")
            pg.screenshot(path=os.path.join(tmp, "p8_rucksack_vorschau.png"))
        else:
            ok(False, "Rucksack: Filter «🌐 360°» findet nichts")
        gyro_unsicher(br, base, tmp)
        ok(not errs, "keine JS-Fehler %s" % errs[:3])
        br.close()
    print("   Bilder: %s/p*.png" % tmp)


ORI = "(o) => window.dispatchEvent(new DeviceOrientationEvent('deviceorientation', {alpha: o[0], beta: o[1], gamma: o[2], absolute: false}))"


def _ori(pg, a, b, g, n=12):
    for _i in range(n):                                   # several events: the view is smoothed
        pg.evaluate(ORI, [a, b, g]); pg.wait_for_timeout(40)
    pg.wait_for_timeout(500)
    return pg.evaluate("() => window.mwPano.view()")


def gyro_test(pg, tmp, kind):
    """5.12.0 «📱 Handy bewegen»: Knopf, simulierte Lage-Ereignisse drehen die Ansicht, der Finger wirkt zusätzlich, aus = wie bisher"""
    ok(pg.is_visible("#pnv-gyro") and "Handy bewegen" in pg.inner_text("#pnv-gyro"), "Vollbild (%s): Knopf «📱 Handy bewegen»" % kind)
    v0 = pg.evaluate("() => window.mwPano.view()")
    ok(v0 and not v0["gyro"], "ab Werk aus")
    pg.click("#pnv-gyro")
    a = _ori(pg, 0, 90, 0)                                 # Handy aufrecht: Nullpunkt = die Ansicht von vorher
    ok(a["gyro"] and a["seen"] and abs(a["yaw"] - v0["yaw"]) < 0.05 and abs(a["pit"] - v0["pit"]) < 0.05,
       "eingeschaltet: aktuelle Ansicht als Nullpunkt (%.2f/%.2f -> %.2f/%.2f)" % (v0["yaw"], v0["pit"], a["yaw"], a["pit"]))
    b = _ori(pg, 40, 90, 0)                                # nach links gedreht (alpha +40°)
    c = _ori(pg, 40, 115, 0)                               # nach oben geneigt (beta +25°)
    if kind == "sphere":
        ok(-0.85 < b["yaw"] - a["yaw"] < -0.5, "Handy links gedreht: Ansicht dreht links (Yaw %+.2f, erwartet ≈ −0.70)" % (b["yaw"] - a["yaw"]))
        ok(0.3 < c["pit"] - b["pit"] < 0.55 and abs(c["yaw"] - b["yaw"]) < 0.1, "Handy nach oben: Ansicht nach oben (Pitch %+.2f, erwartet ≈ +0.44)"
           % (c["pit"] - b["pit"]))
    else:
        ok(b["off"] - a["off"] > 20, "breit: Handy links gedreht verschiebt nach links (%+.0f px)" % (b["off"] - a["off"]))
    cv = pg.locator("#pnv canvas").bounding_box()
    pg.mouse.move(cv["x"] + 250, cv["y"] + 400); pg.mouse.down(); pg.mouse.move(cv["x"] + 130, cv["y"] + 400, steps=6); pg.mouse.up()
    d = _ori(pg, 40, 115, 0, 3)
    key = "yaw" if kind == "sphere" else "off"
    ok(abs(d[key] - c[key]) > (0.1 if kind == "sphere" else 20), "Finger verschiebt zusätzlich (%s %+.2f)" % (key, d[key] - c[key]))
    e = _ori(pg, 70, 115, 0)
    ok(abs((e[key] - d[key])) > (0.3 if kind == "sphere" else 20), "nach dem Finger folgt die Ansicht weiter dem Handy")
    pg.screenshot(path=os.path.join(tmp, "p6b_handy_%s.png" % kind))
    pg.click("#pnv-gyro"); pg.wait_for_timeout(200)
    f = _ori(pg, 0, 60, 0, 4)
    ok(not f["gyro"] and abs(f[key] - e[key]) < 0.02, "aus: Lage-Ereignisse wirken nicht mehr")


def gyro_unsicher(br, base, tmp):
    """ohne sicheren Kontext (http über einen Namen statt localhost): Hinweis auf den verschlüsselten Zugang"""
    host = base.replace("127.0.0.1", "mw-lan.test")
    ctx = br.new_context(viewport={"width": 390, "height": 844}, http_credentials={"username": "admin", "password": K.PW}, locale="de-CH",
                         has_touch=True, is_mobile=True, permissions=["accelerometer", "gyroscope", "magnetometer"])
    ctx.add_init_script("try{localStorage.setItem('mw-lang','de');localStorage.setItem('mw-tours-seen','[\"live\",\"more\",\"guest\"]')}catch(e){}")
    pg = ctx.new_page()
    try:
        pg.goto(host + "/recordings?kind=pano", wait_until="domcontentloaded"); pg.wait_for_timeout(2000); K.weg(pg)
        sec = pg.evaluate("() => window.isSecureContext")
        pg.evaluate("() => window.mwPano.open('/api/pano/last.jpg', 'wide', false)")
        pg.wait_for_selector("#pnv-gyro", timeout=5000)
        pg.click("#pnv-gyro"); pg.wait_for_timeout(300)
        h = pg.evaluate("() => (document.getElementById('pnv-hint') || {}).textContent || ''")
        v = pg.evaluate("() => window.mwPano.view()")
        ok(not sec and "verschlüsselten Zugang" in h and "Tailscale" in h and not v["gyro"],
           "ohne sicheren Kontext: Hinweis statt nichts (%s)" % h[:90])
        pg.screenshot(path=os.path.join(tmp, "p6c_handy_http.png"))
        # breites Panorama: nur links / rechts (im sicheren Kontext)
        pg2 = ctx.new_page()
        pg2.goto(base + "/recordings?kind=pano", wait_until="domcontentloaded"); pg2.wait_for_timeout(2000); K.weg(pg2)
        pg2.evaluate("() => window.mwPano.open('/api/pano/last.jpg', 'wide', false)")
        pg2.wait_for_selector("#pnv canvas", timeout=5000); pg2.wait_for_timeout(800)
        pg2.evaluate("() => { const c = document.querySelector('#pnv canvas'); c.dispatchEvent(new WheelEvent('wheel', {deltaY: -100, clientX: 195, bubbles: true})); "
                     "c.dispatchEvent(new WheelEvent('wheel', {deltaY: -100, clientX: 195, bubbles: true})); }")   # zoom in: room to move sideways
        pg2.wait_for_timeout(300)
        gyro_test(pg2, tmp, "wide")
    finally:
        ctx.close()


def groesse_browser(pg, api):
    """20.12.2026: der Dialog bei 390 px – Breite (4) / Höhe (3), Seitenverhältnis + Zeit, live, gemerkt, ohne Überlauf"""
    n = pg.evaluate("() => [document.querySelectorAll('#pnr-wd button').length, document.querySelectorAll('#pnr-rw button').length]")
    ok(n == [4, 3], "Dialog: Breite 4 / Höhe 3 Knöpfe (%s)" % n)
    t0 = pg.inner_text("#pnr-plan")
    ok("Seitenverhältnis" in t0 and "≈" in t0 and "⏱" in t0 and " s " in t0, "Dialog: Seitenverhältnis + Zeit «%s»" % t0)
    on = pg.evaluate("() => [...document.querySelectorAll('#pnr-wd button.on, #pnr-rw button.on')].map(b => b.dataset.v)")
    ok(on == ["180", "2"], "ab Werk 180° · 2 Reihen gewählt (%s)" % on)
    pg.click("#pnr-wd button[data-v='90']"); pg.wait_for_timeout(200)
    pg.click("#pnr-rw button[data-v='3']"); pg.wait_for_timeout(800)
    t1 = pg.inner_text("#pnr-plan")
    ok(t1 != t0, "Seitenverhältnis / Zeit live nachgeführt (%s)" % t1)
    if api:
        _c, r = api("/api/pano")
        ok(_wr(r) == {"width": 90, "rows": 3}, "Wahl auf dem Gerät gemerkt (%s)" % r.get("choice"))
    m = pg.evaluate("() => { const b = document.getElementById('pnr-box'); const over = [...b.querySelectorAll('button')].filter(x => x.scrollWidth > x.clientWidth + 1).map(x => x.textContent);"
                    " return {sw: document.documentElement.scrollWidth, bx: b.scrollWidth - b.clientWidth, over}; }")
    ok(m["sw"] <= 391 and m["bx"] <= 1 and not m["over"], "Dialog 390 px: kein Überlauf, kein abgeschnittener Knopf (%s)" % m)
    pg.click("#pnr-wd button[data-v='360']"); pg.wait_for_timeout(800)
    lim = pg.evaluate("() => !!document.getElementById('pnr-lim-a') && document.getElementById('pnr-lim-a').textContent")
    ok(lim and "breit" in lim, "rundum am 180°-Servo: Hinweis «%s»" % lim)
    # 20.12.2026 20:18: «Zusammensetzen» – drei Knöpfe, Hinweis bei vielen Bildern, gemerkt
    n = pg.evaluate("() => [...document.querySelectorAll('#pnr-jn button')].map(b => [b.dataset.v, b.classList.contains('on')])")
    ok([x[0] for x in n] == ["auto", "stitch", "angles"] and n[0][1], "Dialog: Zusammensetzen 3 Knöpfe, «Automatisch» gewählt (%s)" % n)
    pg.click("#pnr-wd button[data-v='270']"); pg.wait_for_timeout(200)
    pg.click("#pnr-jn button[data-v='stitch']"); pg.wait_for_timeout(800)
    slow = pg.evaluate("() => (document.getElementById('pnr-slow') || {}).textContent || ''")
    ok("mehrere Minuten" in slow and " s)" in slow, "«Immer Stitcher» mit vielen Bildern: Hinweis «%s»" % slow)
    m = pg.evaluate("() => { const b = document.getElementById('pnr-box'); const over = [...b.querySelectorAll('button')].filter(x => x.scrollWidth > x.clientWidth + 1).map(x => x.textContent);"
                    " return {sw: document.documentElement.scrollWidth, bx: b.scrollWidth - b.clientWidth, over}; }")
    ok(m["sw"] <= 391 and m["bx"] <= 1 and not m["over"], "Dialog mit Zusammensetzen 390 px: kein Überlauf (%s)" % m)
    if api:
        _c, r = api("/api/pano")
        ok(r.get("choice", {}).get("join") == "stitch", "Zusammensetzen auf dem Gerät gemerkt (%s)" % r.get("choice"))
    pg.click("#pnr-jn button[data-v='auto']"); pg.wait_for_timeout(200)
    pg.click("#pnr-wd button[data-v='180']"); pg.wait_for_timeout(200)
    pg.click("#pnr-rw button[data-v='2']"); pg.wait_for_timeout(600)


def mosaik_browser(pg, tmp, base, api):
    """5.12.0: 360° (mehrere Reihen) auf dem iPhone; Fenster schliessen und wieder öffnen -> sofort alle bisherigen Felder"""
    pg.evaluate("() => { try { localStorage.setItem('mw-pano-kind', 'sphere'); localStorage.setItem('mw-pano-q', 'fast'); } catch (e) {} }")
    pg.goto(base + "/", wait_until="domcontentloaded"); pg.wait_for_timeout(2500); K.weg(pg)
    api("/api/pano/test", {"slow": 0.5})
    pg.wait_for_selector("#qs-pano", state="attached", timeout=15000)
    pg.click("#qs-pano"); pg.wait_for_selector("#pnr-go, #pnr-full", timeout=10000)
    if not pg.is_visible("#pnr-go"):                       # the last result is still shown: «📸 Panorama» = new choice
        pg.evaluate("() => { const b = [...document.querySelectorAll('#pnr-box .pnr-act button.sec')].find(x => x.textContent.includes('📸')); if (b) b.click(); }")
        pg.wait_for_selector("#pnr-go", timeout=5000)
    pg.click("#pnr-go")
    pg.wait_for_function("() => document.querySelectorAll('#pnr-mos .pnr-c.ok img').length >= 3", timeout=30000)
    pg.wait_for_timeout(400)
    cur = pg.evaluate("() => document.querySelectorAll('#pnr-mos .pnr-c.cur').length")
    ok(cur == 1, "aktuelles Feld hervorgehoben (%d)" % cur)
    rows = pg.evaluate("() => document.querySelectorAll('#pnr-mos .pnr-row').length")
    sw = pg.evaluate("() => [document.documentElement.scrollWidth, (() => { const b = document.getElementById('pnr-box'); return b.scrollWidth - b.clientWidth; })()]")
    ok(rows >= 3 and sw[0] <= 391 and sw[1] <= 1, "360°-Mosaik: %d Reihen, iPhone ohne seitliches Scrollen (%s)" % (rows, sw))
    pg.screenshot(path=os.path.join(tmp, "p4b_mosaik_360.png"))
    closed = pg.evaluate("() => { const b = [...document.querySelectorAll('.fx-bar button, .pnr-x')].filter(x => x.getBoundingClientRect().width > 0)"
                         ".find(x => /[×✕]/.test(x.textContent) || /close|schliess/i.test(x.title + ' ' + (x.getAttribute('aria-label') || ''))); if (b) b.click(); return !!b; }")
    pg.wait_for_timeout(1500)
    gone = pg.evaluate("() => !document.getElementById('pnr-box') || !document.getElementById('pnr-box').offsetParent")
    ok(closed and gone, "Panorama-Fenster während der Fahrt geschlossen")
    _c, s = api("/api/pano")
    want = len((s.get("grid") or {}).get("done") or [])
    pg.click("#qs-pano"); pg.wait_for_selector("#pnr-mos", timeout=5000)
    pg.wait_for_timeout(700)
    have = pg.evaluate("() => document.querySelectorAll('#pnr-mos .pnr-c.ok').length")
    ok(want >= 3 and have >= want, "Wiederöffnen: sofort alle bisherigen Felder (%d von %d)" % (have, want))
    pg.screenshot(path=os.path.join(tmp, "p4c_wieder_offen.png"))
    pg.wait_for_selector("#pnr-full", timeout=120000)
    api("/api/pano/test", {"slow": 0})
    pg.evaluate("() => { try { localStorage.setItem('mw-pano-kind', 'wide'); } catch (e) {} }")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--browser", action="store_true")
    ap.add_argument("--nur", default="a,b")
    ap.add_argument("--bilder", default="")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                               key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1])
    print("Panorama · %s" % os.path.basename(datei))
    tmp = tempfile.mkdtemp(prefix="mw_pano_")
    try:
        if "a" in a.nur:
            teil_a(datei)
        if "b" in a.nur:
            teil_b(datei, tmp, a.browser)
    finally:
        if a.bilder:
            os.makedirs(a.bilder, exist_ok=True)
            for f in glob.glob(os.path.join(tmp, "p*.png")):
                shutil.copy(f, a.bilder)
        shutil.rmtree(tmp, ignore_errors=True)
    if FEHLER:
        print("Panorama: %d FEHLER" % len(FEHLER)); sys.exit(1)
    print("Panorama: OK")


if __name__ == "__main__":
    main()
