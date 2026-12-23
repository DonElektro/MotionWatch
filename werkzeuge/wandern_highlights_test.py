#!/usr/bin/env python3
"""Test «Tour-Video: Highlights und Schnitt» (Teil 639zzzzzzx_wandern_highlights) mit einer nachgestellten Tour.

Die Tour (eigener Ordner, nie das echte ~/.config): 15. Juli, 18:00 bis kurz nach Sonnenuntergang bei 46.6° N / 8.0° O,
Spur mit Aufstieg auf einen Gipfel (+600 m), 10 Min. Pause oben, Abstieg und einem schnellen Stück; eine Hand-Marke (Knopf);
Testvideos (ffmpeg aus numpy-Bildern, mit Ton): Weitblick (Himmel + Horizont), Sonnenuntergang (oranger Himmel), Wasser
(blauer, bewegter unterer Teil), schnelle Bewegung, Lachen (Ton «ha-ha»), Gipfel, eine graue Wand (darf KEIN Highlight sein)
und ein Zeitraffer der ganzen Tour.

  A) im eigenen Prozess (gebaute Datei geladen): der Wächter macht beim Tour-Ende von selbst den Vorschlag (Erkennung +
     Schnitt kurz) und den Push «Video fertig» (Test-Postfach); die richtigen Highlights (Weitblick, Sonnenuntergang, Gipfel /
     Pause am Gipfel, Hand-Marke, Lachen, Wasser, schnelle Bewegung) zur richtigen Zeit, die graue Wand nicht; kurz = 1080 × 1920
     und genau die gewählte Länge, mittel = 1920 × 1080 und 120 s; eine geänderte Auswahl (aus, Reihenfolge, feste Länge) ändert
     den Schnitt; während eines Alarms hält ffmpeg an (Zustand T) und läuft danach fertig; Pi-Fenster (Ersatz-tkinter).
  B) MoveEye (Demo, ohne Fenster) mit dieser Tour im Browser: /wandern/video Handy 390 px (DPR 2) und PC 1280 – Kacheln mit
     Vorschau, an / aus und ◀ ▶ kommen in schnitt.json an, Format-Wahl, Video da, «Mehr» hat «🎬 Tour-Video», keine JS-Fehler.

  python3 werkzeuge/wandern_highlights_test.py [--datei X.py] [--bilder ORDNER] [--beispiel ORDNER] [--nur a,b]
"""
import argparse
import base64
import glob
import hashlib
import json
import math
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from datetime import datetime

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
PASSWORT = "Tour-" + base64.b16encode(os.urandom(5)).decode().lower()
TID = "20260715-180000"
LAT, LON = 46.6, 8.0
W_, H_, FPS = 640, 360, 30
FEHLER = []


def ok(bed, text):
    print(("  ok     " if bed else "  FEHLER ") + text, flush=True)
    if not bed:
        FEHLER.append(text)


# ---- the made-up tour -------------------------------------------------------------------------------------------------------------
def t0():
    return datetime(2026, 7, 15, 18, 0, 0).timestamp()


def sunset_t(sun_times):
    st = sun_times(datetime(2026, 7, 15).date(), LAT, LON)
    return datetime(2026, 7, 15).timestamp() + st[1] * 60


def bild(kind, i, rng):
    """one picture (BGR) of a scene; i = number of the picture"""
    import numpy as np
    img = np.zeros((H_, W_, 3), np.uint8)
    yy = np.arange(H_)[:, None]
    if kind in ("view", "sunset", "water", "summit"):
        hz = int(H_ * (0.42 if kind != "water" else 0.35))
        top = (235, 185, 140) if kind != "sunset" else (40, 105, 235)
        bot = (250, 220, 190) if kind != "sunset" else (60, 150, 250)
        f = (yy[:hz] / max(hz, 1))[:, :, None]
        img[:hz] = (np.array(top)[None, None, :] * (1 - f) + np.array(bot)[None, None, :] * f).astype(np.uint8)
        ridge = (hz + 18 * np.sin(np.arange(W_) / 37.0) + 9 * np.sin(np.arange(W_) / 11.0)).astype(int)
        g = np.clip(rng.normal(85 if kind != "sunset" else 45, 40, (H_, W_, 3)), 0, 255).astype(np.uint8)
        m = yy >= ridge[None, :]
        img[m] = g[m]
        if kind == "water":                                # lake in the lower part: blue, rippling (moves)
            lo = int(H_ * 0.6)
            rip = (np.sin((np.arange(W_)[None, :] + i * 9) / 6.0 + yy[lo:] / 3.0) * 30).astype(np.int16)
            wat = np.stack([200 + rip, 140 + rip // 2, 40 + rip // 4], 2)
            img[lo:] = np.clip(wat, 0, 255).astype(np.uint8)
    elif kind == "fast":                                   # forest + big things racing through
        img[:] = np.clip(rng.normal(70, 30, (H_, W_, 3)), 0, 255).astype(np.uint8)
        for k in range(3):
            x = int((i * 47 + k * 230) % (W_ + 200)) - 100
            img[60 + k * 90:140 + k * 90, max(0, x):max(0, x + 120)] = (30 + 80 * k, 200, 240 - 60 * k)
        img[:] = np.roll(img, (i * 13) % W_, axis=1)
    elif kind == "wall":                                   # grey wall, a bit of noise
        img[:] = np.clip(rng.normal(118, 4, (H_, W_, 3)), 0, 255).astype(np.uint8)
    else:                                                  # mark / laugh: an ordinary forest path, no sky
        img[:] = np.clip(rng.normal(75, 28, (H_, W_, 3)), 0, 255).astype(np.uint8)
        img[:, :, 1] = np.clip(img[:, :, 1].astype(int) + 25, 0, 255)
    return img


def ton(kind, sek, rate=48000):
    import numpy as np
    rng = np.random.default_rng(7)
    tt = np.arange(int(rate * sek)) / rate
    a = 0.004 * rng.normal(0, 1, len(tt))
    if kind == "laugh":                                    # «ha-ha-ha» from 5 to 8 s: voice pulsing 5 times a second
        m = (tt >= 5) & (tt < 8)
        a[m] += 0.35 * (np.sin(2 * np.pi * 280 * tt[m]) + 0.5 * np.sin(2 * np.pi * 560 * tt[m])) * (np.sin(2 * np.pi * 5 * tt[m]) > 0)
    return (np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes()


def video(path, kind, sek, rng, tl=None):
    """write a test video (H.264 + AAC); tl = list of scene names per picture for the time-lapse"""
    n = int(sek * FPS)
    wav = path + ".raw"
    with open(wav, "wb") as f:
        f.write(ton(kind, sek))
    p = subprocess.Popen(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "%dx%d" % (W_, H_),
                          "-r", str(FPS), "-i", "-", "-f", "s16le", "-ar", "48000", "-ac", "1", "-i", wav, "-c:v", "libx264", "-preset",
                          "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", path], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(bild(tl[i] if tl else kind, i, rng).tobytes())
    p.stdin.close(); p.wait()
    os.remove(wav)
    return p.returncode == 0


def make_tour(root, sun_times):
    """the tour folder like W1 writes it; returns {kind: tour time of the expected highlight}"""
    import numpy as np
    rng = np.random.default_rng(1)
    T0 = t0()
    SS = sunset_t(sun_times)
    T1 = SS + 20 * 60
    d = os.path.join(root, TID)
    os.makedirs(os.path.join(d, "clips"), exist_ok=True)
    os.makedirs(os.path.join(d, "zr"), exist_ok=True)
    # track: every 30 s; up 600 m to the summit at +120 min, 10 min break there, down; fast stretch at +185 min
    spur, t_ = [], T0
    sumt = T0 + 120 * 60
    while t_ <= T1:
        m = (t_ - T0) / 60.0
        if m <= 115:
            alt, la, lo = 1300 + 600 * m / 115, LAT + m * 0.00012, LON + m * 0.00008
        elif m <= 125:
            alt, la, lo = 1900, LAT + 115 * 0.00012, LON + 115 * 0.00008
        else:
            k = m - 125
            alt, la, lo = max(1250, 1900 - 4.5 * k), LAT + 115 * 0.00012 - k * 0.00009, LON + 115 * 0.00008 + k * 0.00011
        spur.append([t_, round(la, 6), round(lo, 6), round(alt, 1)])
        t_ += 30
    ft = T0 + 185 * 60                                     # fast: 40 s at ~6 m/s (sledge / running)
    base = [p for p in spur if abs(p[0] - ft) <= 20]
    spur = [p for p in spur if abs(p[0] - ft) > 20]
    la0, lo0 = base[0][1], base[0][2]
    for i in range(9):
        spur.append([ft - 20 + i * 5, round(la0 - i * 0.00027, 6), lo0, base[0][3]])
    spur.sort()
    exp = {"view": T0 + 40 * 60, "mark": T0 + 100 * 60 + 7, "summit": sumt, "laugh": T0 + 150 * 60, "water": T0 + 170 * 60,
           "fast": ft, "sunset": SS - 5 * 60}
    wall = T0 + 70 * 60
    clips = [("view", exp["view"], 20), ("wall", wall, 20), ("mark", exp["mark"] - 7, 15), ("summit", sumt, 20),
             ("laugh", exp["laugh"] - 6.5, 15), ("water", exp["water"], 20), ("fast", ft, 16), ("sunset", exp["sunset"], 20)]
    idx = []
    for kind, mid, sek in clips:
        von = mid - sek / 2
        rel = "clips/%d_kopf.mp4" % int(von * 1000)
        assert video(os.path.join(d, rel), kind, sek, rng), kind
        idx.append({"datei": rel, "cam": "kopf", "t0": von, "t1": von + sek, "ereignis": None, "fertig": True})
    # time-lapse of the whole tour: 40 s; a forest path except at the view and at sunset
    n = 40 * FPS
    scenes = []
    for i in range(n):
        tt = T0 + (T1 - T0) * i / n
        scenes.append("view" if abs(tt - exp["view"]) < 300 else "sunset" if tt > SS - 900 else "mark")
    assert video(os.path.join(d, "zr/kopf.mp4"), "mark", 40, rng, tl=scenes)
    with open(os.path.join(d, "spur.jsonl"), "w") as f:
        for p_ in spur:
            f.write(json.dumps({"t": p_[0], "lat": p_[1], "lon": p_[2], "alt": p_[3], "acc": 5, "quelle": "handy"}) + "\n")
    mk = {"t": exp["mark"], "quelle": "knopf", "text": ""}
    tour = {"format": 1, "id": TID, "name": "Testtour Gipfel", "start": T0, "ende": T1, "laeuft": False,      # tour.json of W1
            "kameras": [{"id": "kopf", "art": "kopf", "label": "Kopfkamera", "spec": "pi:0"}],
            "zeitraffer": {"kopf": {"intervall_s": 5, "bilder": 0, "ordner": "zr/kopf", "video": "zr/kopf.mp4"}},
            "ereignisse": [dict(mk, nr=1, art="marke", vor_s=8, nach_s=12, clips=[])], "clips": idx, "marken": [mk], "gopro": [],
            "speicher": {"frei_mb": 9000, "warn": False, "voll": False}, "hinweise": [], "spur": "spur.jsonl", "punkte": len(spur)}
    with open(os.path.join(d, "tour.json"), "w") as f:
        json.dump(tour, f)
    exp["wall"] = wall
    return exp


def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height", "-of", "json", p],
                       capture_output=True, text=True)
    j = json.loads(r.stdout or "{}")
    v = next((s for s in j.get("streams", []) if s.get("codec_type") == "video"), {})
    return {"dur": float(j.get("format", {}).get("duration") or 0), "w": v.get("width"), "h": v.get("height"),
            "audio": any(s.get("codec_type") == "audio" for s in j.get("streams", []))}


# ---- A: in the own process ------------------------------------------------------------------------------------------------------
def innen(datei, home, beispiel):
    os.environ["MOTIONWATCH_HOME"] = home
    src = open(datei, encoding="utf-8").read()
    i = src.rfind('\nif __name__ == "__main__":')
    ns = {"__name__": "mw_wh_test", "__file__": os.path.abspath(datei)}
    exec(compile(src[:i], datei, "exec"), ns)
    CFG = ns["CFG"]
    ns["save_settings"] = lambda *a, **k: None
    ns["selfheal_restart"] = lambda part, why: print("  (Selbstheilung hätte neu gestartet: %s %s)" % (part, why), flush=True) or False
    # The cut runs with nice 15 (it must never slow the watch down). On a full computer that means: it only gets what is left over - next to
    # other tests it stood nearly still and the test ran into its time limit (23.12.2026: part A over 10 min instead of 3, with two
    # busy programs beside it on 2 cores). So: check that the cut IS polite, then let it compute normally here.
    p_ = subprocess.run([sys.executable, "-c", "import os; print(os.nice(0))"], capture_output=True, text=True, preexec_fn=ns["_wh_nice"])
    ok(p_.stdout.strip() == str(min(19, os.nice(0) + 15)), "der Schnitt läuft höflich (nice 15): %s" % p_.stdout.strip())
    ns["_wh_nice"] = lambda: None
    CFG["record_dir"] = os.path.join(home, "recordings")
    root = ns["wh_root"]()
    t_ = time.time()
    exp = make_tour(root, ns["sun_times"])
    print("  (Testvideos in %.0f s)" % (time.time() - t_), flush=True)
    # push into the test inbox
    ns["SANDBOX"]["force"] = 1
    CFG["notify_on"] = True

    class _W:
        notifier = ns["Notifier"]()
    ns["WATCH_REF"]["w"] = _W()
    CFG["wh_format"] = "kurz"
    t_ = time.time()
    got = ns["wh_watch_step"]()
    ok(got == TID, "Wächter: fertige Tour ohne Vorschlag gefunden (%s)" % got)
    job = ns["WH_JOB"]
    while job["busy"] and time.time() - t_ < 900:
        time.sleep(0.5)
    ok(job["phase"] == "done", "Vorschlag fertig (Erkennung + Schnitt kurz) in %.0f s (%s %s)" % (time.time() - t_, job["phase"], job["err"]))
    o = os.path.join(root, TID, "highlights")
    meta = json.load(open(os.path.join(o, "highlights.json")))
    hl = meta["highlights"]
    print("  Highlights: " + ", ".join("%s %s %+d min ★%d" % (datetime.fromtimestamp(h["t"]).strftime("%H:%M:%S"), "/".join(h["tags"]),
                                                              (h["t"] - t0()) / 60, h["points"]) for h in hl), flush=True)

    def near(kind, t, r=90):
        return [h for h in hl if kind in h["tags"] and abs(h["t"] - t) <= r]
    for kind in ("view", "sunset", "mark", "laugh", "water", "fast"):
        ok(bool(near(kind, exp[kind])), "Highlight «%s» zur richtigen Zeit (%s)" % (kind, datetime.fromtimestamp(exp[kind]).strftime("%H:%M")))
    ok(bool(near("summit", exp["summit"], 400)) and bool(near("summit_pause", exp["summit"], 400)), "Gipfel + Pause am Gipfel aus Spur und Höhe")
    ok(not [h for h in hl if abs(h["t"] - exp["wall"]) <= 60], "graue Wand ist kein Highlight")
    ok(not any("animal" in k for h in hl for k in h["tags"]), "keine Tiere")
    mk = near("mark", exp["mark"])
    ok(bool(mk) and mk[0]["points"] >= max(h["points"] for h in hl), "Hand-Marke hat die meisten Punkte")
    ok(len(hl) <= 14, "lange Strecken (Sonnenuntergang, Weitblick) nicht mehrfach: %d Highlights" % len(hl))
    ok(all(os.path.isfile(os.path.join(o, "vorschau", h["id"] + ".jpg")) for h in hl if h.get("ok")), "Vorschaubild je Highlight")
    sb = ns["SANDBOX"]["items"]
    ok(any("Video" in (x.get("title") or "") and "Testtour" in (x.get("text") or "") for x in sb),
       "Push «Video fertig» im Test-Postfach (%s)" % [x.get("title") for x in sb][:3])
    pk = json.load(open(os.path.join(o, "plan_kurz.json")))
    vk = probe(os.path.join(o, "video_kurz.mp4"))
    sc = json.load(open(os.path.join(o, "schnitt.json")))
    ok((vk["w"], vk["h"]) == (1080, 1920) and abs(vk["dur"] - sc["laenge"]["kurz"]) < 0.5 and vk["audio"],
       "kurz: 1080 × 1920, %.1f s (gewählt %d s), mit Ton" % (vk["dur"], sc["laenge"]["kurz"]))
    ok(pk["segs"][0]["kind"] == "intro" and pk["segs"][0]["speed"] > 5, "Einstieg: Zeitraffer-Stück (×%.0f)" % pk["segs"][0]["speed"])
    # mittel 120 s, with the alarm pause
    sc["laenge"]["mittel"] = 120
    ok(ns["wh_action"]({"action": "save", "tour": TID, "schnitt": sc})[0], "Auswahl speichern")
    ok(ns["wh_action"]({"action": "render", "tour": TID, "format": "mittel"})[0], "Schnitt mittel gestartet")
    stopped, waited = False, False
    t_ = time.time()
    while time.time() - t_ < 60 and not (job["phase"] == "render" and job.get("proc") is not None and job["pct"] > 5):
        time.sleep(0.2)
    ns["WH_TEST"]["alarm"] = True
    for _ in range(40):
        time.sleep(0.25)
        p = job.get("proc")
        if p is not None:
            try:
                st = open("/proc/%d/stat" % p.pid).read().split(")")[1].split()[0]
                stopped = stopped or st == "T"
            except OSError:
                pass
        waited = waited or job["wait_alarm"]
    pct = job["pct"]
    time.sleep(2)
    ok(waited and stopped and job["pct"] == pct, "Alarm: Schnitt wartet (ffmpeg angehalten, %d %% bleibt)" % pct)
    ns["WH_TEST"]["alarm"] = False
    while job["busy"] and time.time() - t_ < 1200:
        time.sleep(0.5)
    vm = probe(os.path.join(o, "video_mittel.mp4"))
    ok(job["phase"] == "done" and (vm["w"], vm["h"]) == (1920, 1080) and abs(vm["dur"] - 120) < 0.6,
       "mittel nach dem Alarm fertig: %s × %s, %.1f s (%.0f s)" % (vm["w"], vm["h"], vm["dur"], time.time() - t_))
    if beispiel:
        os.makedirs(beispiel, exist_ok=True)
        for k in ("kurz", "mittel"):
            shutil.copy(os.path.join(o, "video_%s.mp4" % k), os.path.join(beispiel, "beispiel_tourvideo_%s.mp4" % k))
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", "12", "-i", os.path.join(o, "video_kurz.mp4"), "-frames:v", "1", "-vf", "scale=540:-2",
                        os.path.join(beispiel, "beispiel_tourvideo_kurz.jpg")])
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", "30", "-i", os.path.join(o, "video_mittel.mp4"), "-frames:v", "1", "-vf", "scale=960:-2",
                        os.path.join(beispiel, "beispiel_tourvideo_mittel.jpg")])
    # a changed choice changes the cut
    h1 = hashlib.sha256(open(os.path.join(o, "video_kurz.mp4"), "rb").read()).hexdigest()
    on = [x for x in sc["items"] if x["on"]]
    first_off = on[0]["id"]
    on[0]["on"] = False
    last = on[-1]
    sc["items"].remove(last); sc["items"].insert(0, last); last["len"] = 5
    sc["format"] = "kurz"; sc["laenge"]["kurz"] = 30; sc["overlay"]["karte"] = False
    ok(ns["wh_action"]({"action": "render", "tour": TID, "schnitt": sc, "format": "kurz"})[0], "Schnitt kurz neu (geänderte Auswahl)")
    t_ = time.time()
    while job["busy"] and time.time() - t_ < 900:
        time.sleep(0.5)
    pk2 = json.load(open(os.path.join(o, "plan_kurz.json")))
    ids = [s["id"] for s in pk2["segs"] if s["kind"] == "hl"]
    vk2 = probe(os.path.join(o, "video_kurz.mp4"))
    h2 = hashlib.sha256(open(os.path.join(o, "video_kurz.mp4"), "rb").read()).hexdigest()
    ok(ids and ids[0] == last["id"] and first_off not in ids and abs(pk2["segs"][1]["dur"] - 5) < 0.05 and not pk2["overlay"]["karte"],
       "neuer Schnitt: erstes Stück = nach vorne geschobenes (5 s), ausgeschaltetes fehlt, ohne Karte (%s)" % ids)
    ok(h1 != h2 and abs(vk2["dur"] - 30) < 0.5 and (vk2["w"], vk2["h"]) == (1080, 1920), "neue Datei, 30 s, 1080 × 1920 (%.1f s)" % vk2["dur"])
    # window (fake tkinter is loaded only by fenster()); the state for the page
    st = ns["wh_state"](TID, "de")
    ok(st["tour"]["analysed"] and len(st["tour"]["tiles"]) == len(hl) and set(st["tour"]["videos"]) == {"kurz", "mittel"}
       and st["kinds"]["summit"][1] == "Gipfel", "Zustand für Seite / Fenster (Kacheln, beide Videos, Deutsch)")
    ok(ns["wh_action"]({"action": "render", "tour": "../x"}) == (False, "unknown tour"), "fremder Ordner abgelehnt")
    print("RESULT " + json.dumps(FEHLER))


def fenster(datei, home):
    """Pi window with the fake tkinter of lupe_test (no display): the list, on / off, order, cut"""
    src = open(os.path.join(HIER, "lupe_test.py"), encoding="utf-8").read()
    exec(re.search(r'FAKE_TK = r"""(.*?)"""', src, re.S).group(1), {})
    os.environ["MOTIONWATCH_HOME"] = home
    s = open(datei, encoding="utf-8").read()
    i = s.rfind('\nif __name__ == "__main__":')
    ns = {"__name__": "mw_wh_tk", "__file__": os.path.abspath(datei)}
    exec(compile(s[:i], datei, "exec"), ns)
    ns["save_settings"] = lambda *a, **k: None
    ns["CFG"]["record_dir"] = os.path.join(home, "recordings")
    tkm = sys.modules["tkinter"]
    made = tkm.Button.__mro__[1].made

    class _App:
        root = tkm.Tk()
    n0 = len(made)
    ns["_wh_tk_win"](_App())
    new = made[n0:]
    chk = [w for w in new if type(w).__name__ == "Checkbutton" and "★" in str(w.k.get("text", ""))]
    o = os.path.join(ns["wh_root"](), TID, "highlights")
    sc0 = json.load(open(os.path.join(o, "schnitt.json")))
    ok(len(chk) == len(sc0["items"]), "Pi-Fenster: eine Zeile je Highlight (%d)" % len(chk))
    if chk:
        it0 = sc0["items"][0]
        chk[0].k["variable"].set(not it0["on"])
        chk[0].k["command"]()
        sc1 = json.load(open(os.path.join(o, "schnitt.json")))
        ok(sc1["items"][0]["on"] == (not it0["on"]), "Pi-Fenster: an / aus kommt in schnitt.json an")
        chk[0].k["variable"].set(it0["on"]); chk[0].k["command"]()
    ok(ns["App"]._tk_more_bar is ns["_wh_tk_more_bar"], "Pi-Fenster: Knopf «🎬 Tour-Video» unter «Mehr»")
    print("RESULT " + json.dumps(FEHLER))


def kind_lauf(args, datei, home, name):
    p = subprocess.run([sys.executable, os.path.abspath(__file__), "--datei", datei] + args + ["--home", home],
                       capture_output=True, text=True, timeout=2400, cwd=tempfile.gettempdir())
    out = p.stdout
    print("\n".join(x for x in out.splitlines() if x.startswith("  ")), flush=True)
    m = re.search(r"^RESULT (.*)$", out, re.M)
    if not m:
        FEHLER.append(name + " abgebrochen")
        print((p.stderr or "")[-4000:])
        return
    FEHLER.extend(json.loads(m.group(1)))


# ---- B: the page in the browser ------------------------------------------------------------------------------------------------
def freier_port(p):
    with socket.socket() as sk:
        try:
            sk.bind(("127.0.0.1", p))
        except OSError:
            sk.bind(("127.0.0.1", 0)); p = sk.getsockname()[1]
    return p


def browser(datei, home, bilder):
    port = freier_port(5187)
    st = {"source": "demo", "sim_on": False, "sim_url": "http://127.0.0.1:9", "sim_auto": False, "sim_autostart": False, "sim_autostart_v2": False,
          "sim_autoupd": False, "update_url": "", "lang": "de", "desktop_notice": False, "setup_done": True, "https_extra": False,
          "tours_auto": False, "wh_auto": False}
    with open(os.path.join(home, "motionwatch_settings.json"), "w") as f:
        json.dump({"cfg": st}, f)
    base = "http://127.0.0.1:%d" % port
    log = open(os.path.join(home, "log.txt"), "a")
    p = subprocess.Popen([sys.executable, datei, "--headless", "--demo", "--port", str(port), "--bind", "127.0.0.1", "--config", home,
                          "--web-password", PASSWORT], stdout=log, stderr=subprocess.STDOUT, cwd=home)
    pm = urllib.request.HTTPPasswordMgrWithDefaultRealm(); pm.add_password(None, base, "admin", PASSWORT)
    op = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPBasicAuthHandler(pm))
    try:
        for _i in range(240):
            if p.poll() is not None:
                ok(False, "MoveEye startet nicht"); return
            try:
                op.open(base + "/manifest.webmanifest", timeout=2); break
            except Exception:
                time.sleep(1)
        q = json.loads(op.open(base + "/api/wandern/video?lang=de&tour=" + TID, timeout=20).read())
        ok(q["ok"] and q["tour"]["analysed"] and q["tour"]["tiles"], "API: Tour mit Highlights (%d)" % len(q["tour"]["tiles"]))
        r = op.open(base + q["tour"]["videos"]["kurz"]["url"], timeout=20)
        ok(r.status == 200 and r.headers.get("Content-Type", "").startswith("video/mp4"), "Video wird ausgeliefert")
        for bad in ("/wandern/media/%s/highlights.json" % TID, "/wandern/media/%s/../tour.json" % TID, "/wandern/media/x..y/video_kurz.mp4"):
            try:
                op.open(base + bad, timeout=10); code = 200
            except urllib.error.HTTPError as e:
                code = e.code
            ok(code == 404, "nicht erlaubt: %s (%s)" % (bad, code))
        from playwright.sync_api import sync_playwright
        sc_path = os.path.join(home, "recordings", "wandern", TID, "highlights", "schnitt.json")

        def bis(pg, cond, sek=20):
            """the choice of the page is on the disk (it saves a moment after the tap; on a full computer later than any fixed wait)"""
            t_, sc = time.time(), {}
            while time.time() - t_ < sek:
                try:
                    sc = json.load(open(sc_path))
                    if cond(sc):
                        break
                except ValueError:                           # (just being written)
                    pass
                pg.wait_for_timeout(150)
            return sc
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])
            for gname, vp, mob in [("handy", {"width": 390, "height": 844}, True), ("pc", {"width": 1280, "height": 900}, False)]:
                ctx = br.new_context(viewport=vp, is_mobile=mob, has_touch=mob, device_scale_factor=2,
                                     http_credentials={"username": "admin", "password": PASSWORT})
                pg = ctx.new_page()
                jsf = []
                pg.on("pageerror", lambda e: jsf.append(str(e)[:300]))
                pg.goto(base + "/wandern/video?tour=" + TID, wait_until="domcontentloaded")
                pg.wait_for_selector(".wh-tile", state="attached", timeout=60000)
                pg.evaluate("() => ['wh-hl', 'wh-fmt'].forEach(i => { document.getElementById(i).open = true; })")
                pg.wait_for_timeout(1500)
                for _ in range(3):
                    pg.evaluate("""() => [...document.querySelectorAll('button')].filter(b => b.offsetParent && ['OK', 'Überspringen', 'Verstanden', 'Später', 'Schliessen'].includes(b.textContent.trim().replace(/ ?›$/, ''))).forEach(b => b.click())""")
                    pg.wait_for_timeout(200)
                s = pg.evaluate("""() => ({n: document.querySelectorAll('.wh-tile').length, img: document.querySelectorAll('.wh-tile img').length,
                    title: document.querySelector('main h2').textContent, fmt: document.querySelectorAll('#wh-fmts button').length,
                    vid: !!document.querySelector('#wh-video').getAttribute('src'), wide: document.documentElement.scrollWidth <= innerWidth + 1,
                    kd: document.querySelector('.wh-tile .kd').textContent})""")
                ok(s["n"] == len(q["tour"]["tiles"]) and s["img"] >= s["n"] - 1 and "Tour-Video" in s["title"] and s["fmt"] == 2 and s["vid"] and s["wide"],
                   "%s: Kacheln mit Vorschau, 2 Formate, Video, passt in die Breite (%s)" % (gname, s))
                if bilder:
                    os.makedirs(bilder, exist_ok=True)
                    pg.screenshot(path=os.path.join(bilder, "tourvideo_%s.png" % gname), full_page=True)
                    pg.screenshot(path=os.path.join(bilder, "tourvideo_%s_oben.png" % gname))
                sc0 = json.load(open(sc_path))
                pg.locator(".wh-tile").nth(0).locator("input[type=checkbox]").click()
                sc1 = bis(pg, lambda s_: s_["items"][0]["on"] != sc0["items"][0]["on"])
                ok(sc1["items"][0]["on"] == (not sc0["items"][0]["on"]), "%s: an / aus kommt an" % gname)
                pg.locator(".wh-tile").nth(0).locator("button", has_text="▶").click()
                sc2 = bis(pg, lambda s_: s_["items"][1]["id"] == sc1["items"][0]["id"])
                ok(sc2["items"][1]["id"] == sc1["items"][0]["id"], "%s: ▶ schiebt nach hinten" % gname)
                pg.locator("#wh-fmts button[data-fmt=mittel]").click()
                ok(bis(pg, lambda s_: s_["format"] == "mittel")["format"] == "mittel", "%s: Format mittel gewählt" % gname)
                pg.locator("#wh-fmts button[data-fmt=kurz]").click()
                ok(bis(pg, lambda s_: s_["format"] == "kurz")["format"] == "kurz", "%s: Format wieder kurz" % gname)
                pg.goto(base + "/more", wait_until="domcontentloaded")
                pg.wait_for_timeout(1500)
                ok(pg.evaluate("() => !!document.querySelector('a#m-tourvideo') && !!document.querySelector('.mg-travel a#m-tourvideo')"),
                   "%s: Mehr → Unterwegs → «🎬 Tour-Video» (5.8.0)" % gname)
                if bilder and gname == "handy":
                    pg.screenshot(path=os.path.join(bilder, "tourvideo_mehr_handy.png"))
                ok(not jsf, "%s: keine JavaScript-Fehler %s" % (gname, jsf[:3]))
                ctx.close()
            br.close()
    finally:
        if p.poll() is None:
            p.terminate()
            try:
                p.wait(20)
            except subprocess.TimeoutExpired:
                p.kill()
        lg = open(os.path.join(home, "log.txt"), errors="replace").read()
        if "Traceback (most recent call last)" in lg:
            print(lg[-3000:])
            FEHLER.append("Traceback im Protokoll")


def main():
    os.environ["TZ"] = "Europe/Zurich"                      # the tour happens in Switzerland (sunset at 21:18 local time) - also on CI (UTC)
    time.tzset()
    ap = argparse.ArgumentParser(description="Tour-Video: Highlights und Schnitt")
    ap.add_argument("--datei", default="")
    ap.add_argument("--bilder", default="")
    ap.add_argument("--beispiel", default="")
    ap.add_argument("--nur", default="a,b")
    ap.add_argument("--innen", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--fenster", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--home", default="", help=argparse.SUPPRESS)
    a = ap.parse_args()
    datei = os.path.abspath(a.datei) if a.datei else sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                                            key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1]
    if a.innen:
        return innen(datei, a.home, a.beispiel)
    if a.fenster:
        return fenster(datei, a.home)
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        print("ffmpeg / ffprobe fehlen"); return 1
    tmp = tempfile.mkdtemp(prefix="mw_wandern_hl_")
    home = os.path.join(tmp, "mw"); os.makedirs(home)
    try:
        print("A) nachgestellte Tour im eigenen Prozess", flush=True)
        kind_lauf(["--innen"] + (["--beispiel", os.path.abspath(a.beispiel)] if a.beispiel else []), datei, home, "Teil A")
        print("A2) Pi-Fenster (Ersatz-tkinter)", flush=True)
        kind_lauf(["--fenster"], datei, home, "Teil A2")
        if "b" in a.nur.split(","):
            print("B) Seite im Browser", flush=True)
            browser(datei, home, os.path.abspath(a.bilder) if a.bilder else "")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("Tour-Video-Test " + ("OK" if not FEHLER else "FEHLGESCHLAGEN (%d): %s" % (len(FEHLER), FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main() or 0)
