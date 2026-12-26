"""Bilder durch den echten Bewegungsteil von MoveEye (Klasse MotionWatch aus der gebauten Datei, ohne KI): Hintergrund,
Schatten, Konturen, Verfolgen, classify. Uhr = Bilder. Aufruf: pflanzen_alarm.py <mw.py> <ordner> …"""
import glob, importlib.util, json, os, sys, tempfile, types
os.environ["HOME"] = tempfile.mkdtemp()
import cv2, numpy as np
import time as _t
mwp = sys.argv[1]
argv, sys.argv = sys.argv, [mwp]
sp = importlib.util.spec_from_file_location("mw", mwp); M = importlib.util.module_from_spec(sp); sys.modules["mw"] = M; sp.loader.exec_module(M)
class Uhr(types.ModuleType):
    pass
U = Uhr("time"); U.__dict__.update(_t.__dict__); U.jetzt = 1.8e9; U.time = lambda: U.jetzt
M.time = U
CFG, STATE = M.CFG, M.STATE
for o in argv[2:]:
    w = object.__new__(M.MotionWatch)
    w.bg = cv2.createBackgroundSubtractorMOG2(history=400, varThreshold=28, detectShadows=False)
    w.weather = M.WeatherAnalyzer(); w.tracker = M.Tracker(); w.tuner = M.AutoTuner()
    w.ai = types.SimpleNamespace(net=None, hints=[], full=None); w.mask_buf = M.deque(maxlen=5); w.color_bg = None
    w.mt = {"id": None, "t": 0.0, "moved": 0.0, "tpl": None, "box": None}; w.clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8, 8))
    w.last_person_time = 0
    STATE["wind_boost"] = 1.0; STATE["wind_level"] = "calm"; STATE["fps"] = 10; STATE["detections_total"] = 0
    vor = pers = 0; ids = set(); fgs = []; reset = 0; n = 0; konturen = 0
    for i, f in enumerate(sorted(glob.glob(o + "/*.jpg"))):
        U.jetzt += 0.1; t0 = U.jetzt
        fr = cv2.imread(f); H, W = fr.shape[:2]; pw = M.prof_proc_width(CFG["proc_width"]); ph = int(H * pw / W)
        small = cv2.resize(fr, (pw, ph)); gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
        wb = STATE["wind_boost"]
        g = w.preprocess(gray, False); br = w.mt.get("bg_reset", 0.0)
        fg = w.foreground(g, small, False, wb)
        if i >= 50 and w.mt.get("bg_reset", 0.0) != br: reset += 1
        ma = CFG["min_area"] * (1.0 - CFG["sensitivity"] / 200.0) * wb
        cn, _ = cv2.findContours(fg, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        bx = [cv2.boundingRect(c) for c in cn if cv2.contourArea(c) >= ma]
        tr = w.tracker.update(M.merge_boxes(bx)); w._ph = ph; p = []
        for t in tr:
            if t.lost: continue
            w.classify(t, pw * ph, wb, [])
            if t.is_person and i >= 50: p.append(t); ids.add(t.id)
        w.tuner.observe(fg, tr, p, 10)
        if CFG["wind_auto"]:
            ws = w.weather.wind(fg, [])
            STATE["wind_boost"] = round(min(CFG["wind_boost_max"], 1.0 + max(0.0, ws - CFG["wind_threshold"]) / (1 - CFG["wind_threshold"]) * (CFG["wind_boost_max"] - 1)), 2)
            STATE["wind_level"] = M.wind_level_of(ws, CFG["wind_threshold"], STATE["wind_level"])
        if i < 50: continue                                  # 5 s eingewöhnen
        n += 1; fgs.append(np.count_nonzero(fg) / fg.size * 100); konturen += len(bx); vor += bool(bx); pers += bool(p)
    print("%-34s Bilder %d  bewegte Fläche %.2f %%  Kästen/Bild %.2f  Bewegung gemeldet in %.1f %% der Bilder  Falsche Personen %d (in %.1f %% der Bilder)  Neulernen %d  Wind %s" % (
        "/".join(o.rstrip("/").split("/")[-2:]), n, np.mean(fgs), konturen / n, 100 * vor / n, len(ids), 100 * pers / n, reset, STATE["wind_level"]))
