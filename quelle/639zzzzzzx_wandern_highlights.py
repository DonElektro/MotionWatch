#@ MoveEye – Teil 639zzzzzzx_wandern_highlights: «🥾 Wandern / Tour» – Highlights und Tour-Video (W2): Erkennung (Aussicht / Weitblick, Himmel, Sonnenauf- und -untergang, Gipfel und Pause aus Spur und Höhe, Hand-Marken, Lachen / Jubeln, Wasser, schnelle Bewegung) mit Punkten, automatischer Vorschlag beim Tour-Ende + Push «Video fertig», Auswahl-Seite /wandern/video (Web + Fenster), Schnitt mit ffmpeg (kurz 9:16 mit mitlaufendem Zuschnitt, mittel 16:9, Zeitraffer-Einstieg, Einblendung Route / Höhenprofil / Zeit) im Hintergrund, nie während Alarm. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: programm, wandern
#@ Einstieg: wh_root(), wh_tour_dir(), wh_out_dir()
#@ Überschreibt: App._tk_more_bar (639zzzzzzf), sx_routes (639zzzzzzf)
#@ Startet: –
#@ Tests: werkzeuge/wandern_highlights_test.py, wandern_highlights_selftest
#@ Entscheide: Highlights ohne Tiere und ohne Musik; Zusammenschnitt kurz 9:16 oder mittel 16:9 (Besitzer, Fragebogen 29.11.2026)
# ----------------------------------------------------------------------------
# Entscheide des Besitzers (Fragebogen 29.11.2026, Plan /home/claude/helfer/wandern/WANDERN_PLAN.md, Zweig W2):
#   * Highlights: schöne Aussicht (Gipfel, Weitblick, Sonnenauf- und -untergang), von Hand markiert (Knopf, Klatschen, QR-Karte,
#     Handy – die Marken legt W1 ab) und besondere Momente (Lachen / Jubeln, Pause am Gipfel, Wasser, schnelle Bewegung).
#     KEINE Tiere (ausdrücklich nicht gewählt). Keine Musik.
#   * Zusammenschnitt: kurz (30–60 s, 9:16, Handy / TikTok, mitlaufender Zuschnitt) oder mittel (2–3 Min., 16:9, YouTube);
#     wahlweise mit Route / Karte, Höhenprofil und Zeit. Beim Tour-Ende automatisch ein Vorschlag + Push «Video fertig»;
#     danach Highlights wählen (an / aus, Reihenfolge, Länge) und den Schnitt neu machen.
# Leicht für den Pi 5: Bilder klein (160 × 90) und selten (Clips 1 / s, Zeitraffer ~ alle 10 s Tour-Zeit) über eine
# ffmpeg-Röhre, nur numpy / OpenCV-Grundfunktionen (kein KI-Modell); Ton 8 kHz mono. Schnitt: ffmpeg mit nice 15 und
# 2 Fäden, Stück für Stück (schlichte Abblende), danach ohne neu zu rechnen aneinander gehängt; bei einem Alarm hält der
# Schnitt an (SIGSTOP) und läuft danach weiter.
# ----------------------------------------------------------------------------
# SCHNITTSTELLE zu W1 (mw-wandern-aufnahme; bis zum Merge ein Stub, alles hier liest nur Dateien):
#   <DATA_DIR>/wandern/<tour-id>/         (wandern_root() von W1, sonst dieser Ordner)
#     tour.json    {"id", "name", "start": epoch, "end": epoch | null, "state": "running" | "done", "cams": [spec, …]}
#     spur.json    [[t, lat, lon, alt_m], …]            (Zeit, Breite, Länge, Höhe; GPS vom Handy oder Ort von MoveEye)
#     index.json   [{"typ": "zeitraffer" | "clip", "cam": spec, "datei": "rel/pfad.mp4", "von": t0, "bis": t1}, …]
#                  (Zeitraffer: die ganze Tour in kurzer Datei – von / bis = echte Zeit; ein Clip läuft in echter Zeit)
#     marken.json  [{"t": epoch, "quelle": "knopf" | "klatschen" | "qr" | "handy", "text": ""}, …]
#   GoPro-Abschnitt: wandern_gopro_abschnitt(tour_id, cam, t0, t1) -> Pfad einer mp4 oder None (W1; ohne = nur Pi-Dateien).
#   Ende einer Tour: W1 ruft wh_tour_ended(tour_id); zusätzlich schaut ein Wächter alle 30 s nach fertigen Touren.
#   W2 schreibt nur in <tour>/highlights/ (highlights.json, schnitt.json, vorschau/*.jpg, video_kurz.mp4, video_mittel.mp4).
# ----------------------------------------------------------------------------
# Der Programmtext steht in EINEM Literal (Hauptdatei klein): bauen.py legt es in die Zusatz-ZIP (über ZD_SHA256 mit signiert).
# Ohne ZIP gibt es das Tour-Video nicht – es gehört nicht zu Start, Schutz, Alarm, Update oder Reparatur.
WH_PY = r'''import subprocess as _whsp
import signal as _whsig

WH_FORMATS = {
    "kurz": {"w": 1080, "h": 1920, "min": 30, "max": 60, "def": 45, "intro": 4.0, "seg": (3.0, 8.0), "aspect": "9:16"},
    "mittel": {"w": 1920, "h": 1080, "min": 120, "max": 180, "def": 150, "intro": 10.0, "seg": (6.0, 20.0), "aspect": "16:9"},
}
WH_FPS = 30
WH_KINDS = {                                               # kind: (symbol, English name, base points) - no animals (owner)
    "mark": ("📍", "Marked by hand", 100),
    "summit_pause": ("🧘", "Break at the summit", 75),
    "summit": ("⛰", "Summit", 65),
    "sunset": ("🌅", "Sunset", 60),
    "sunrise": ("🌄", "Sunrise", 60),
    "laugh": ("😄", "Laughing / cheering", 55),
    "view": ("🏞", "Far view", 45),
    "water": ("💧", "Water", 40),
    "fast": ("⚡", "Fast movement", 40),
}
WH_KIND_ART = {"view": "aussicht", "sunset": "sonne", "sunrise": "sonne", "water": "wasser", "fast": "schnell", "summit": "gipfel",
               "summit_pause": "pause", "laugh": "lachen"}
WH_ART_KIND = {"aussicht": "view", "sonne": "sunset", "wasser": "water", "schnell": "fast", "gipfel": "summit", "pause": "summit_pause", "lachen": "laugh"}
WH_MIN_S = {"view": 0.45, "sunset": 0.35, "sunrise": 0.35, "water": 0.4, "fast": 0.4, "laugh": 0.3}
WH_NMS_S = 60.0                                            # two highlights at least this far apart (tour time, s)
WH_MAX_HL = 24
WH_ID = re.compile(r"[A-Za-z0-9_.-]{1,64}")
WH_MEDIA = re.compile(r"(?:vorschau/h[0-9a-f]{10}\.jpg|video_(?:kurz|mittel)\.mp4)")
WH_JOB = {"busy": False, "tour": "", "phase": "", "pct": 0, "msg": "", "wait_alarm": False, "err": "", "fmt": "", "t": 0.0,
          "cancel": False, "proc": None, "queue": []}
WH_LOCK = threading.Lock()
WH_TEST = {"alarm": False}                                 # tests: an alarm without the whole protection
WH_WATCH = {"on": False, "tries": {}}
for _k, _v in {"wh_auto": True, "wh_format": "kurz", "wh_live": True}.items():
    CFG.setdefault(_k, _v)
    DEFAULTS.setdefault(_k, _v)


# ---- tour folders (interface W1, WANDERN_PLAN.md «Schnittstelle»; read only, except <tour>/highlights/) -----------------
def wh_root():
    """<record_dir>/wandern - the folder of the tours of W1 (wandern_dir); without W1 the same place"""
    f = globals().get("wandern_dir")
    if callable(f):
        try:
            p = f("x")
            if p:
                return os.path.dirname(os.path.abspath(str(p)))
        except Exception:                                  # noqa: BLE001
            pass
    try:
        return os.path.join(rec_dir(), "wandern")
    except (NameError, KeyError, TypeError):
        return os.path.join(DATA_DIR, "wandern")


def _wh_json(p, default):
    try:
        with open(p, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return default


def _wh_write(p, data):
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False)
    os.replace(tmp, p)


def wh_tour_dir(tid):
    if not WH_ID.fullmatch(str(tid or "")) or ".." in str(tid):
        return None
    d = os.path.join(wh_root(), str(tid))
    return d if os.path.isfile(os.path.join(d, "tour.json")) else None


def wh_out_dir(tid, make=True):
    d = wh_tour_dir(tid)
    if not d:
        return None
    o = os.path.join(d, "highlights")
    if make:
        os.makedirs(os.path.join(o, "vorschau"), exist_ok=True)
    return o


def _wh_in(d, rel):
    rel = str(rel or "")
    p = os.path.normpath(os.path.join(d, rel))
    return p if rel and p.startswith(os.path.normpath(d) + os.sep) and os.path.isfile(p) else None


def wh_spur_read(d, info=None):
    """spur.jsonl of W1: one point per line {t, lat, lon, alt} -> [(t, lat, lon, alt)] sorted"""
    out = []
    try:
        with open(os.path.join(d, str((info or {}).get("spur") or "spur.jsonl")), encoding="utf-8") as fh:
            for line in fh:
                try:
                    p = json.loads(line)
                    al = p.get("alt")
                    out.append((float(p["t"]), float(p["lat"]), float(p["lon"]), None if al is None else float(al)))
                except (ValueError, KeyError, TypeError, AttributeError):
                    continue
    except OSError:
        pass
    out.sort()
    return out


def wh_tour(tid):
    """the tour as W2 needs it: info, track, videos (time-lapse per camera, clips), hand marks, events of W2"""
    d = wh_tour_dir(tid)
    if not d:
        return None
    info = _wh_json(os.path.join(d, "tour.json"), {})
    if not isinstance(info, dict):
        info = {}
    spur = wh_spur_read(d, info)
    start = float(info.get("start") or (spur[0][0] if spur else 0) or 0)
    end = float(info.get("ende") or (spur[-1][0] if spur else 0) or 0)
    vids = []
    for cam, z in (info.get("zeitraffer") or {}).items():
        p = _wh_in(d, (z or {}).get("video")) if isinstance(z, dict) else None
        if p and end > start:
            vids.append({"typ": "zeitraffer", "cam": str(cam), "path": p, "rel": os.path.relpath(p, d), "von": start, "bis": end})
    for c in info.get("clips") or []:
        if not isinstance(c, dict) or c.get("fertig") is False:
            continue
        p = _wh_in(d, c.get("datei"))
        try:
            von, bis = float(c["t0"]), float(c["t1"])
        except (KeyError, TypeError, ValueError):
            continue
        if p and bis > von:
            vids.append({"typ": "clip", "cam": str(c.get("cam") or ""), "path": p, "rel": os.path.relpath(p, d), "von": von, "bis": bis})
    seen = {v["path"] for v in vids}
    for e in info.get("ereignisse") or []:                 # the sections W1 fetched from the card of the GoPro (full quality)
        for rel in (e or {}).get("gopro") or [] if isinstance(e, dict) else []:
            p = _wh_in(d, rel)
            m_ = re.match(r"(\d{10,})_(.+)\.mp4$", os.path.basename(str(rel)))
            if not p or not m_ or p in seen:
                continue
            seen.add(p)
            pr = wh_probe(p)
            von = int(m_.group(1)) / 1000.0
            if pr["dur"] > 0:
                vids.append({"typ": "clip", "cam": m_.group(2), "path": p, "rel": os.path.relpath(p, d), "von": von, "bis": von + pr["dur"]})
    marks = []
    for m in info.get("marken") or []:
        try:
            marks.append({"t": float(m["t"]), "quelle": str(m.get("quelle") or ""), "text": str(m.get("text") or "")[:80]})
        except (KeyError, TypeError, ValueError):
            continue
    live = []
    for e in info.get("ereignisse") or []:
        k = WH_ART_KIND.get(str((e or {}).get("art") or "")) if isinstance(e, dict) else None
        if k and e.get("quelle") == "highlights":
            try:
                live.append({"t": float(e["t"]), "kind": k, "s": WH_MIN_S.get(k, 0.5), "cam": "", "extra": {}})
            except (KeyError, TypeError, ValueError):
                pass
    running = bool(info.get("laeuft")) or not info.get("ende")
    return {"id": str(tid), "dir": d, "name": str(info.get("name") or tid)[:60], "start": start, "end": end,
            "state": "running" if running else "done", "cams": [str((k or {}).get("id")) for k in info.get("kameras") or [] if isinstance(k, dict)],
            "spur": spur, "videos": vids, "marks": marks, "live": live}


def wh_tours():
    r = wh_root()
    out = []
    try:
        names = sorted(os.listdir(r), reverse=True)
    except OSError:
        names = []
    for n in names[:60]:
        if not WH_ID.fullmatch(n) or not os.path.isfile(os.path.join(r, n, "tour.json")):
            continue
        i = _wh_json(os.path.join(r, n, "tour.json"), {})
        if not isinstance(i, dict):
            continue
        o = os.path.join(r, n, "highlights")
        out.append({"id": n, "name": str(i.get("name") or n)[:60], "start": i.get("start") or 0, "end": i.get("ende") or 0,
                    "state": "running" if (i.get("laeuft") or not i.get("ende")) else "done",
                    "has": os.path.isfile(os.path.join(o, "highlights.json"))})
    out.sort(key=lambda x: -(x["start"] or 0))
    return out


# ---- ffmpeg helpers ---------------------------------------------------------------------------------------------------------------------
def wh_ffmpeg():
    return shutil.which("ffmpeg")


def wh_probe(path):
    """{dur, w, h, audio} of a video (ffprobe, else OpenCV)"""
    pr = shutil.which("ffprobe")
    if pr:
        try:
            r = _whsp.run([pr, "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height", "-of", "json", path],
                          capture_output=True, text=True, timeout=30)
            j = json.loads(r.stdout or "{}")
            st = j.get("streams") or []
            v = next((s for s in st if s.get("codec_type") == "video"), {})
            return {"dur": float((j.get("format") or {}).get("duration") or 0), "w": int(v.get("width") or 0), "h": int(v.get("height") or 0),
                    "audio": any(s.get("codec_type") == "audio" for s in st)}
        except (OSError, ValueError, _whsp.SubprocessError):
            pass
    cap = cv2.VideoCapture(path)
    try:
        fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
        n = cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0
        return {"dur": float(n / fps if fps else 0), "w": int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0),
                "h": int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0), "audio": False}
    finally:
        cap.release()


def _wh_nice():
    try:
        os.nice(15)
    except OSError:
        pass


def wh_alarm_now():
    """an alarm is going on: then MoveEye does not cut (owner: «nie während Alarm»)"""
    if WH_TEST.get("alarm"):
        return True
    try:
        if LED.get("alarm"):
            return True
    except NameError:
        pass
    try:
        if PROTECT.get("esc_t") and time.time() < float(PROTECT["esc_t"]) + 60:
            return True
    except (NameError, TypeError, ValueError):
        pass
    try:
        items = list(ALERTS["items"])
        if items and time.time() - float(items[-1].get("ts") or 0) < 120 and items[-1].get("kind") in ("person", "prealarm", "warm", "noise"):
            return True
    except (NameError, TypeError, ValueError, KeyError):
        pass
    return False


def _wh_wait_alarm():
    while wh_alarm_now() and not WH_JOB["cancel"]:
        WH_JOB["wait_alarm"] = True
        time.sleep(1.0)
    WH_JOB["wait_alarm"] = False


def wh_run(cmd, timeout=1800, on_progress=None):
    """one ffmpeg call in the background (nice 15); held with SIGSTOP while an alarm is going on; True when it worked"""
    _wh_wait_alarm()
    if WH_JOB["cancel"]:
        return False
    p = _whsp.Popen(cmd, stdout=_whsp.PIPE if on_progress else _whsp.DEVNULL, stderr=_whsp.DEVNULL, stdin=_whsp.DEVNULL,
                    preexec_fn=_wh_nice if os.name == "posix" else None, text=bool(on_progress))
    WH_JOB["proc"] = p
    if on_progress:
        def rd():
            try:
                for line in p.stdout:
                    if line.startswith("out_time_us=") or line.startswith("out_time_ms="):
                        try:
                            on_progress(int(line.split("=", 1)[1]) / 1e6)
                        except ValueError:
                            pass
            except (OSError, ValueError):
                pass
        threading.Thread(target=rd, daemon=True, name="wh-progress").start()
    t0, held = time.time(), False
    try:
        while p.poll() is None:
            if WH_JOB["cancel"] or time.time() - t0 > timeout:
                if held:
                    p.send_signal(_whsig.SIGCONT)
                p.kill(); p.wait(10)
                return False
            a = wh_alarm_now()
            if a and not held:
                p.send_signal(_whsig.SIGSTOP); held = True; WH_JOB["wait_alarm"] = True
            elif held and not a:
                p.send_signal(_whsig.SIGCONT); held = False; WH_JOB["wait_alarm"] = False
            if held:
                t0 += 0.25                                 # waiting for the alarm does not count to the time limit
            time.sleep(0.25)
        return p.returncode == 0
    finally:
        WH_JOB["proc"] = None; WH_JOB["wait_alarm"] = False


def wh_frames(path, fps, w=160, h=90, ss=0.0, dur=None):
    """small pictures of a video at <fps> pictures per second of the file: (file time, BGR picture)"""
    ff = wh_ffmpeg()
    if not ff:
        return
    cmd = [ff, "-hide_banner", "-nostdin", "-loglevel", "error"]
    if ss:
        cmd += ["-ss", "%.3f" % ss]
    cmd += ["-i", path]
    if dur:
        cmd += ["-t", "%.3f" % dur]
    cmd += ["-an", "-vf", "fps=%.5f,scale=%d:%d" % (fps, w, h), "-f", "rawvideo", "-pix_fmt", "bgr24", "-threads", "1", "-"]
    _wh_wait_alarm()
    p = _whsp.Popen(cmd, stdout=_whsp.PIPE, stderr=_whsp.DEVNULL, stdin=_whsp.DEVNULL, preexec_fn=_wh_nice if os.name == "posix" else None)
    n, size = 0, w * h * 3
    try:
        while True:
            if wh_alarm_now():                             # the pipe simply waits - ffmpeg blocks when nobody reads
                _wh_wait_alarm()
            if WH_JOB["cancel"]:
                break
            b = p.stdout.read(size)
            if not b or len(b) < size:
                break
            yield ss + n / fps, np.frombuffer(b, np.uint8).reshape(h, w, 3)
            n += 1
    finally:
        try:
            p.kill(); p.wait(5)
        except OSError:
            pass


def wh_audio(path, rate=8000):
    """the sound of a video as float32 mono (or None)"""
    ff = wh_ffmpeg()
    if not ff:
        return None
    _wh_wait_alarm()
    try:
        r = _whsp.run([ff, "-hide_banner", "-nostdin", "-loglevel", "error", "-i", path, "-vn", "-ac", "1", "-ar", str(rate), "-f", "s16le", "-"],
                      capture_output=True, timeout=300, preexec_fn=_wh_nice if os.name == "posix" else None)
    except (OSError, _whsp.SubprocessError):
        return None
    if r.returncode != 0 or len(r.stdout) < rate:
        return None
    return np.frombuffer(r.stdout[:len(r.stdout) // 2 * 2], np.int16).astype(np.float32) / 32768.0


# ---- picture features (light: 160 × 90, numpy) ------------------------------------------------------------------------------------
def _wh_clip(x):
    return float(max(0.0, min(1.0, x)))


def _wh_tri(x, a, b, c, d):
    if x <= a or x >= d:
        return 0.0
    if x < b:
        return (x - a) / (b - a)
    if x > c:
        return (d - x) / (d - c)
    return 1.0


def wh_frame_feats(img, prev=None):
    """{sky, view, warm, water, motion, cx} of one small picture: sky = smooth bright / blue (or warm) area from the top,
    view = a long horizon with sky above and detail below, warm = sunrise / sunset colours in the upper part, water = blue,
    lively area in the lower part (not sky), motion = change to the previous picture"""
    h, w = img.shape[:2]
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    H, S, V = hsv[:, :, 0].astype(np.int16), hsv[:, :, 1].astype(np.int16), hsv[:, :, 2].astype(np.int16)
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    grad = np.abs(cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3)) + np.abs(cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3))
    grad = cv2.blur(grad, (3, 3))
    smooth = grad < 40
    warm = (((H <= 22) | (H >= 165)) & (S > 90) & (V > 90))
    skyc = ((V > 150) & (S < 60)) | ((H >= 90) & (H <= 130) & (S > 35) & (V > 90)) | warm
    mask = smooth & skyc
    first = np.where(mask.all(axis=0), h, np.argmin(mask, axis=0))       # rows of sky from the top in every column
    sky = float(first.mean() / h)
    cols = float(((first > 0.12 * h) & (first < 0.8 * h)).mean())
    below = np.arange(h)[:, None] >= first[None, :]
    detail = float(grad[below].mean()) if below.any() else 0.0
    straight = 1.0 - _wh_clip(float(np.std(first)) / (0.25 * h))
    view = cols * _wh_tri(sky, 0.08, 0.2, 0.65, 0.85) * _wh_clip(detail / 60.0) * (0.6 + 0.4 * straight)
    up = int(0.6 * h)
    warm_up = float((warm[:up] & smooth[:up]).mean())
    water_m = (H >= 80) & (H <= 128) & (S > 45) & (V > 50) & below
    lo = int(0.45 * h)
    water_f = float(water_m[lo:].mean())
    lively = float(grad[lo:][water_m[lo:]].mean()) if water_m[lo:].any() else 0.0
    water = _wh_clip((water_f - 0.12) / 0.3) * (0.4 + 0.6 * _wh_clip(lively / 40.0)) * (1.0 if sky > 0.04 else 0.5)
    motion = 0.0
    cx = 0.5
    if prev is not None and prev.shape == img.shape:
        d = cv2.absdiff(cv2.cvtColor(prev, cv2.COLOR_BGR2GRAY), cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)).astype(np.float32)
        motion = float(d.mean() / 255.0)
        colw = d.sum(axis=0)
        if colw.sum() > 1:
            cx = float((colw * np.arange(w)).sum() / colw.sum() / w)
    return {"sky": round(sky, 3), "view": round(_wh_clip(view), 3), "warm": round(_wh_clip((warm_up - 0.06) / 0.3), 3),
            "water": round(water, 3), "motion": round(motion, 4), "cx": round(cx, 3)}


def wh_interest_x(img, prev=None):
    """where the interesting part of a picture is (0 … 1 across): movement, warm colours and detail - for the 9:16 crop"""
    h, w = img.shape[:2]
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    grad = np.abs(cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3)) + np.abs(cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3))
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    warm = ((hsv[:, :, 0] <= 22) | (hsv[:, :, 0] >= 165)) & (hsv[:, :, 1] > 90) & (hsv[:, :, 2] > 90)
    m = grad / (grad.mean() + 1e-3) * 0.3 + warm.astype(np.float32) * 1.5
    if prev is not None and prev.shape == img.shape:
        d = cv2.absdiff(cv2.cvtColor(prev, cv2.COLOR_BGR2GRAY), cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)).astype(np.float32)
        m = m + d / (d.mean() + 1e-3) * 1.0
    col = m.sum(axis=0) ** 2
    return float((col * (np.arange(w) + 0.5)).sum() / max(col.sum(), 1e-6) / w)


# ---- sound: laughing / cheering (8 kHz mono) -----------------------------------------------------------------------------------------
def wh_laugh_events(a, rate=8000):
    """[(start s, end s, strength)] of loud human bursts: laughing (loudness pulsing 3–8 times a second) or cheering
    (long and loud) - well above the background of this clip"""
    if a is None or len(a) < rate:
        return []
    hop = rate // 50                                       # 20 ms
    n = len(a) // hop
    fr = a[:n * hop].reshape(n, hop)
    rms = np.sqrt((fr ** 2).mean(axis=1) + 1e-10)
    db = 20 * np.log10(rms + 1e-9)
    bg = float(np.percentile(db, 20))
    loud = db > bg + 15
    out, i = [], 0
    while i < n:
        if not loud[i]:
            i += 1; continue
        j = i
        gap = 0
        while j < n and gap < 15:                          # a burst may have pauses up to 0.3 s (ha … ha … ha)
            gap = 0 if loud[j] else gap + 1
            j += 1
        j -= gap
        dur = (j - i) * 0.02
        if 0.6 <= dur <= 8.0:
            env = rms[i:j] - rms[i:j].mean()
            sp = np.abs(np.fft.rfft(env * np.hanning(len(env)))) ** 2
            fq = np.fft.rfftfreq(len(env), 0.02)
            tot = float(sp[(fq > 0.5) & (fq < 15)].sum()) + 1e-12
            band = float(sp[(fq >= 3) & (fq <= 8)].sum())
            mod = band / tot
            fill = float(loud[i:j].mean())
            lvl = _wh_clip((float(db[i:j].max()) - bg - 15) / 20.0)
            laugh = mod > 0.35 and dur >= 0.6
            cheer = dur >= 1.2 and fill > 0.75
            if laugh or cheer:
                out.append((i * 0.02, j * 0.02, round(_wh_clip(0.4 + 0.6 * lvl) * (1.0 if laugh else 0.85), 3)))
        i = j + 1
    return out


# ---- track: summit, break, fast stretch ------------------------------------------------------------------------------------------
def _wh_dist(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[1], a[2], b[1], b[2]))
    x = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 6371000.0 * 2 * math.asin(min(1.0, math.sqrt(x)))


def wh_track_events(spur):
    """[(t, kind, strength, extra)] from the track: summits (a high point with at least 60 m to both sides), breaks
    (3 min or more within 40 m) - at a summit «break at the summit" - and fast stretches"""
    ev = []
    if len(spur) < 3:
        return ev
    ts = [p[0] for p in spur]
    alt = [p[3] for p in spur]
    if all(a is not None for a in alt):
        A = np.array(alt, np.float64)
        if len(A) >= 5:
            A = np.array([np.median(A[max(0, i - 2):i + 3]) for i in range(len(A))])
        n = len(A)
        for i in range(n):
            lo_i = max(0, i - 1); hi_i = min(n, i + 2)
            if A[i] < A[lo_i:hi_i].max() or (i > 0 and A[i] == A[i - 1]):
                continue
            j = i - 1; lm = A[i]
            while j >= 0 and A[j] <= A[i]:
                lm = min(lm, A[j]); j -= 1
            k = i + 1; rm = A[i]
            while k < n and A[k] <= A[i]:
                rm = min(rm, A[k]); k += 1
            prom = A[i] - max(lm, rm)
            if prom >= 60:
                ev.append((ts[i], "summit", _wh_clip(0.5 + prom / 600.0), {"alt": round(float(alt[i])), "prom": round(float(prom))}))
    pauses = []
    i = 0
    while i < len(spur) - 1:
        j = i
        while j + 1 < len(spur) and _wh_dist(spur[i], spur[j + 1]) < 40:
            j += 1
        if spur[j][0] - spur[i][0] >= 180:
            pauses.append((spur[i][0], spur[j][0], i, j))
            i = j + 1
        else:
            i += 1
    for (a, b, i0, j0) in pauses:
        mid = (a + b) / 2
        near = [e for e in ev if e[1] == "summit" and a - 600 <= e[0] <= b + 600]
        if near:
            ev.append((mid, "summit_pause", 1.0, {"min": round((b - a) / 60), "alt": near[0][3]["alt"]}))
    sp = []
    for k in range(1, len(spur)):
        dt = spur[k][0] - spur[k - 1][0]
        if dt > 0:
            sp.append((spur[k - 1][0], spur[k][0], _wh_dist(spur[k - 1], spur[k]) / dt))
    moving = [v for _a, _b, v in sp if v > 0.5]
    if moving:
        med = float(np.median(moving))
        thr = max(2.8, 2.5 * med)
        k = 0
        while k < len(sp):
            if sp[k][2] < thr:
                k += 1; continue
            m = k
            while m + 1 < len(sp) and sp[m + 1][2] >= thr:
                m += 1
            if sp[m][1] - sp[k][0] >= 15:
                vmax = max(x[2] for x in sp[k:m + 1])
                ev.append(((sp[k][0] + sp[m][1]) / 2, "fast", _wh_clip(0.5 + (vmax / thr - 1.0)), {"kmh": round(vmax * 3.6)}))
            k = m + 1
    return ev


def wh_spur_at(spur, t):
    """(lat, lon, alt) at time t (between two points: linear)"""
    if not spur:
        return None
    if t <= spur[0][0]:
        return spur[0][1:]
    for k in range(1, len(spur)):
        if spur[k][0] >= t:
            a, b = spur[k - 1], spur[k]
            f = (t - a[0]) / max(b[0] - a[0], 1e-6)
            al = None if a[3] is None or b[3] is None else a[3] + f * (b[3] - a[3])
            return (a[1] + f * (b[1] - a[1]), a[2] + f * (b[2] - a[2]), al)
    return spur[-1][1:]


def _wh_sun_kind(t, spur):
    """'sunset' / 'sunrise' / '' - the time is within 75 min of the sun at the place of the tour"""
    p = wh_spur_at(spur, t)
    if not p:
        return ""
    try:
        dt = datetime.fromtimestamp(t)
        st = sun_times(dt.date(), p[0], p[1])
    except (NameError, ValueError, OSError, OverflowError):
        return ""
    if not isinstance(st, tuple):
        return ""
    m = dt.hour * 60 + dt.minute
    if abs(m - st[1]) <= 75:
        return "sunset"
    if abs(m - st[0]) <= 75:
        return "sunrise"
    return ""


# ---- analysis of a whole tour -----------------------------------------------------------------------------------------------------
def wh_file_time(v, t):
    """time in the file of a video for the tour time t (a time-lapse runs fast: linear)"""
    return (t - v["von"]) / (v["bis"] - v["von"]) * v["dur"]


def wh_signals(tour, progress=None):
    """every hint of a highlight: [{t, kind, s, cam, extra}]"""
    sig = []
    vids = tour["videos"]
    total = sum(max(1.0, (v["bis"] - v["von"]) if v["typ"] == "clip" else 60.0) for v in vids) or 1.0
    done = 0.0
    motions = {}
    per_vid = []
    for v in vids:
        pr = wh_probe(v["path"])
        v["dur"], v["w"], v["h"], v["audio"] = pr["dur"], pr["w"], pr["h"], pr["audio"]
        if v["dur"] <= 0:
            continue
        span = v["bis"] - v["von"]
        if v["typ"] == "clip":
            fps = 1.0
        else:
            fps = max(0.2, min(4.0, (span / 10.0) / max(v["dur"], 0.1)))   # one picture every ~10 s of the tour (at most 4 / s of the file)
        prev, last_t, rows = None, None, []
        for ft, img in wh_frames(v["path"], fps):
            t_ = v["von"] + ft / v["dur"] * span
            f = wh_frame_feats(img, prev if v["typ"] == "clip" else None)
            rows.append((t_, f))
            prev, last_t = img, t_
        per_vid.append((v, rows))
        if v["typ"] == "clip":
            motions.setdefault(v["cam"], []).extend(f["motion"] for _t, f in rows[1:])
        if v["typ"] == "clip" and v["audio"]:
            for (a, b, s) in wh_laugh_events(wh_audio(v["path"])):
                sig.append({"t": v["von"] + (a + b) / 2 / v["dur"] * span, "kind": "laugh", "s": s, "cam": v["cam"], "extra": {"sek": round(b - a, 1)}})
        done += max(1.0, span if v["typ"] == "clip" else 60.0)
        if progress:
            progress(min(95.0, 95.0 * done / total))
    med = {c: max(0.01, float(np.median(m))) if m else 0.01 for c, m in motions.items()}
    for v, rows in per_vid:
        for t_, f in rows:
            if f["view"] >= WH_MIN_S["view"]:
                sig.append({"t": t_, "kind": "view", "s": f["view"], "cam": v["cam"], "extra": {"sky": f["sky"]}, "clip": v["typ"] == "clip"})
            if f["warm"] >= 0.2:
                k = _wh_sun_kind(t_, tour["spur"]) or "sunset"
                s = _wh_clip(f["warm"] * (1.15 if _wh_sun_kind(t_, tour["spur"]) else 0.85))
                if s >= WH_MIN_S[k]:
                    sig.append({"t": t_, "kind": k, "s": s, "cam": v["cam"], "extra": {}, "clip": v["typ"] == "clip"})
            if f["water"] >= WH_MIN_S["water"]:
                sig.append({"t": t_, "kind": "water", "s": f["water"], "cam": v["cam"], "extra": {}, "clip": v["typ"] == "clip"})
            if v["typ"] == "clip" and f["motion"] > 0.05:
                rel = f["motion"] / med.get(v["cam"], 0.01)
                s = _wh_clip((rel - 2.0) / 3.0) * _wh_clip(f["motion"] / 0.12)
                if s >= WH_MIN_S["fast"]:
                    sig.append({"t": t_, "kind": "fast", "s": round(s, 3), "cam": v["cam"], "extra": {}})
    for (t_, k, s, ex) in wh_track_events(tour["spur"]):
        sig.append({"t": t_, "kind": k, "s": s, "cam": "", "extra": ex})
    for x in tour.get("live") or []:                      # what the live check reported during the tour (a clip exists there)
        sig.append(dict(x))
    for m in tour["marks"]:
        sig.append({"t": m["t"], "kind": "mark", "s": 1.0, "cam": "", "extra": {"quelle": m["quelle"], "text": m["text"]}})
    return sig


def wh_points(kind, s):
    return int(round(WH_KINDS[kind][2] * (0.6 + 0.4 * _wh_clip(s))))


def wh_runs(sig, gap=180.0, chunk=900.0):
    """a long stretch of the same kind (a sunset over half an hour, a wide view along the ridge) -> its strongest moment,
    one per 15 min of the stretch; the rest of the stretch joins it later as a tag"""
    out = []
    by = {}
    for x in sig:
        by.setdefault(x["kind"], []).append(x)
    for k, xs in by.items():
        xs.sort(key=lambda x: x["t"])
        run = []
        for x in xs + [None]:
            if run and (x is None or x["t"] - run[-1]["t"] > gap):
                t0 = run[0]["t"]
                parts = {}
                for y in run:
                    parts.setdefault(int((y["t"] - t0) // chunk), []).append(y)
                for ys in parts.values():                  # a moment with a real clip first (better picture), then the strongest
                    out.append(max(ys, key=lambda y: (bool(y.get("clip")), round(y["s"], 1), y["s"])))
                run = []
            if x is not None:
                run.append(x)
    return out


def wh_combine(sig):
    """the signals -> highlights: strongest first, everything within WH_NMS_S of it joins it as a tag"""
    rest = sorted(wh_runs(sig), key=lambda x: -wh_points(x["kind"], x["s"]))
    out = []
    while rest and len(out) < WH_MAX_HL:
        top = rest.pop(0)
        tags = {top["kind"]: top["s"]}
        cams = [top["cam"]] if top["cam"] else []
        extra = dict(top.get("extra") or {})
        keep = []
        for x in rest:
            if abs(x["t"] - top["t"]) <= WH_NMS_S:
                if x["s"] > tags.get(x["kind"], -1):
                    tags[x["kind"]] = x["s"]
                if x["cam"] and x["cam"] not in cams:
                    cams.append(x["cam"])
                for k_, v_ in (x.get("extra") or {}).items():
                    extra.setdefault(k_, v_)
            else:
                keep.append(x)
        rest = keep
        pts = wh_points(top["kind"], top["s"]) + sum(int(0.3 * wh_points(k, s)) for k, s in tags.items() if k != top["kind"])
        hid = "h" + hashlib.sha1(("%s|%.0f" % (top["kind"], top["t"])).encode()).hexdigest()[:10]
        out.append({"id": hid, "t": round(top["t"], 2), "kind": top["kind"], "tags": sorted(tags, key=lambda k: -wh_points(k, tags[k])),
                    "points": min(150, pts), "cams": cams, "extra": extra})
    out.sort(key=lambda h: h["t"])
    return out


def wh_sources(tour, h):
    """the videos that show the moment of a highlight, best first: a clip of the camera that saw it, any clip, a time-lapse"""
    t_ = h["t"]
    cov = [v for v in tour["videos"] if v.get("dur", 0) > 0 and v["von"] - 2 <= t_ <= v["bis"] + 2]
    def rank(v):
        return (0 if v["typ"] == "clip" else 1, 0 if v["cam"] in h.get("cams", []) else 1, -(v.get("w", 0) * v.get("h", 0)))
    return sorted(cov, key=rank)


def wh_thumb(v, ft, out):
    ff = wh_ffmpeg()
    if not ff:
        return False
    return wh_run([ff, "-hide_banner", "-nostdin", "-loglevel", "error", "-y", "-ss", "%.3f" % max(0.0, ft), "-i", v["path"], "-frames:v", "1",
                   "-vf", "scale=320:-2", "-q:v", "5", out], timeout=60)


def wh_analyse(tid, progress=None):
    """find the highlights of a tour: highlights.json + a preview picture per highlight; keeps the choice (schnitt.json)"""
    tour = wh_tour(tid)
    if not tour:
        raise ValueError("unknown tour")
    o = wh_out_dir(tid)
    sig = wh_signals(tour, progress)
    hl = wh_combine(sig)
    for h in hl:
        src = wh_sources(tour, h)
        h["src"] = [{"rel": v["rel"], "typ": v["typ"], "cam": v["cam"]} for v in src[:3]]
        h["ok"] = bool(src)
        if src:
            v = src[0]
            wh_thumb(v, wh_file_time(v, h["t"]), os.path.join(o, "vorschau", h["id"] + ".jpg"))
    meta = {"tour": tid, "t": time.time(), "n_signals": len(sig), "highlights": hl, "format": 1}
    _wh_write(os.path.join(o, "highlights.json"), meta)
    old = _wh_json(os.path.join(o, "schnitt.json"), None)
    sc = wh_default_schnitt(hl, old if isinstance(old, dict) else None)
    _wh_write(os.path.join(o, "schnitt.json"), sc)
    if progress:
        progress(100.0)
    return meta


# ---- the choice (schnitt.json) and the plan of a cut ---------------------------------------------------------------------------------
def wh_default_schnitt(hl, old=None):
    """the proposal: chronological, the best ones on (as many as fit into the short video); an earlier choice stays"""
    fmt = (old or {}).get("format") if (old or {}).get("format") in WH_FORMATS else (CFG.get("wh_format") if CFG.get("wh_format") in WH_FORMATS else "kurz")
    F = WH_FORMATS[fmt]
    lens = {k: int(v["def"]) for k, v in WH_FORMATS.items()}
    lens.update({k: int(v) for k, v in ((old or {}).get("laenge") or {}).items() if k in WH_FORMATS})
    slots = max(1, int((lens[fmt] - F["intro"]) // (sum(F["seg"]) / 2)))
    best = {h["id"] for h in sorted([h for h in hl if h.get("ok", True)], key=lambda h: -h["points"])[:slots]}
    oi = {x["id"]: x for x in ((old or {}).get("items") or []) if isinstance(x, dict) and "id" in x}
    known = [x["id"] for x in ((old or {}).get("items") or []) if isinstance(x, dict) and x.get("id") in {h["id"] for h in hl}]
    order = known + [h["id"] for h in hl if h["id"] not in known]
    items = [{"id": i, "on": bool(oi[i]["on"]) if i in oi else i in best, "len": oi[i].get("len") if i in oi else None} for i in order]
    ov = {"karte": True, "hoehe": True, "zeit": True}
    ov.update({k: bool(v) for k, v in ((old or {}).get("overlay") or {}).items() if k in ov})
    return {"format": fmt, "laenge": lens, "overlay": ov, "ton": bool((old or {}).get("ton", True)), "items": items}


def wh_schnitt_clean(d, hl):
    """a choice from the page / window -> checked values (unknown ids out, lengths in range)"""
    ids = {h["id"] for h in hl}
    fmt = d.get("format") if d.get("format") in WH_FORMATS else "kurz"
    lens = {}
    for k, F in WH_FORMATS.items():
        try:
            lens[k] = int(max(F["min"], min(F["max"], int(float((d.get("laenge") or {}).get(k, F["def"]))))))
        except (TypeError, ValueError):
            lens[k] = F["def"]
    items, seen = [], set()
    for x in d.get("items") or []:
        if not isinstance(x, dict) or x.get("id") not in ids or x["id"] in seen:
            continue
        seen.add(x["id"])
        ln = x.get("len")
        try:
            ln = None if ln in (None, "", "auto") else float(max(2.0, min(30.0, float(ln))))
        except (TypeError, ValueError):
            ln = None
        items.append({"id": x["id"], "on": bool(x.get("on")), "len": ln})
    for h in hl:
        if h["id"] not in seen:
            items.append({"id": h["id"], "on": False, "len": None})
    ov = {k: bool((d.get("overlay") or {}).get(k, True)) for k in ("karte", "hoehe", "zeit")}
    return {"format": fmt, "laenge": lens, "overlay": ov, "ton": bool(d.get("ton", True)), "items": items}


def wh_plan(tour, hl, sc, fmt=None):
    """the cut: [{kind: intro | hl, id, src, ss, dur, speed}] and the total length - exactly the chosen length when there is
    a time-lapse (it fills up), else as long as the material allows"""
    fmt = fmt or sc["format"]
    F = WH_FORMATS[fmt]
    target = float(sc["laenge"].get(fmt, F["def"]))
    smin, smax = F["seg"]
    by = {h["id"]: h for h in hl}
    tl = sorted([v for v in tour["videos"] if v["typ"] == "zeitraffer" and v.get("dur", 0) > 1], key=lambda v: -(v["bis"] - v["von"]))
    intro = F["intro"] if tl else 0.0
    cand = []
    for x in sc["items"]:
        h = by.get(x["id"])
        if not h or not x["on"]:
            continue
        src = wh_sources(tour, h)
        if not src:
            continue
        v = src[0]
        cap = v["dur"] if v["typ"] == "clip" else min(v["dur"], smax)
        cand.append({"h": h, "v": v, "fixed": x.get("len"), "cap": max(1.0, cap)})
    dropped = []
    while True:
        avail = target - intro
        need_min = sum(min(c["fixed"] or smin, c["cap"]) for c in cand)
        if need_min <= avail + 1e-6 or not cand:
            break
        worst = min(cand, key=lambda c: (c["fixed"] is not None, c["h"]["points"]))
        dropped.append(worst["h"]["id"]); cand.remove(worst)
    avail = target - intro
    lens = {}
    for c in cand:
        if c["fixed"] is not None:
            lens[c["h"]["id"]] = min(c["fixed"], c["cap"])
    auto = [c for c in cand if c["fixed"] is None]
    for _round in range(4):
        rest = avail - sum(lens.values())
        free = [c for c in auto if c["h"]["id"] not in lens]
        if not free:
            break
        wsum = sum(c["h"]["points"] for c in free) or 1
        changed = False
        for c in free:
            want = rest * c["h"]["points"] / wsum
            lim_hi = min(smax, c["cap"])
            if want <= min(smin, lim_hi) or want >= lim_hi:
                lens[c["h"]["id"]] = max(min(smin, lim_hi), min(want, lim_hi)); changed = True
        if not changed:
            for c in free:
                lens[c["h"]["id"]] = rest * c["h"]["points"] / wsum
            break
    segs = []
    if intro:
        segs.append({"kind": "intro", "id": "", "src": tl[0], "ss": 0.0, "speed": 1.0, "dur": intro})
    for c in cand:
        d = round(lens.get(c["h"]["id"], smin) * WH_FPS) / WH_FPS
        v = c["v"]
        ft = wh_file_time(v, c["h"]["t"])
        ss = max(0.0, min(ft - d / 2, v["dur"] - d))
        segs.append({"kind": "hl", "id": c["h"]["id"], "src": v, "ss": round(ss, 3), "speed": 1.0, "dur": max(1.0 / WH_FPS, min(d, v["dur"]))})
    total = sum(s["dur"] for s in segs)
    if tl and segs:
        gap = target - total                               # the time-lapse fills up / gives back what is missing
        segs[0]["dur"] = max(2.0, segs[0]["dur"] + gap)
    elif segs and total > target:
        segs[-1]["dur"] = max(1.0, segs[-1]["dur"] - (total - target))
    for s in segs:
        s["dur"] = round(s["dur"] * WH_FPS) / WH_FPS
        if s["kind"] == "intro":
            s["speed"] = max(0.25, s["src"]["dur"] / s["dur"])     # a short time-lapse runs slower instead of ending early
    return {"format": fmt, "w": F["w"], "h": F["h"], "segs": segs, "total": round(sum(s["dur"] for s in segs), 3), "dropped": dropped}


# ---- overlay: route / map, height profile, time (one transparent picture per piece) ---------------------------------------
def _wh_text(img, txt, org, scale, th=2):
    cv2.putText(img, txt, org, cv2.FONT_HERSHEY_DUPLEX, scale, (0, 0, 0, 200), th + 4, cv2.LINE_AA)
    cv2.putText(img, txt, org, cv2.FONT_HERSHEY_DUPLEX, scale, (255, 255, 255, 255), th, cv2.LINE_AA)


def wh_overlay(W, H, spur, t_, ov, tour):
    """RGBA picture W × H: route with the place (top left), height profile (bottom), time and height (top right)"""
    img = np.zeros((H, W, 4), np.uint8)
    u = min(W, H) / 1080.0
    acc = (44, 154, 245, 255)                              # MoveEye orange (#f59a2c) as BGR
    pts = [(p[1], p[2]) for p in spur]
    if ov.get("karte") and len(pts) >= 2:
        bw = int(min(W, H) * 0.34)
        x0, y0 = int(0.04 * W), int(0.04 * H)
        cv2.rectangle(img, (x0, y0), (x0 + bw, y0 + bw), (20, 20, 20, 150), -1)
        la = np.array([p[0] for p in pts]); lo = np.array([p[1] for p in pts])
        k = math.cos(math.radians(float(la.mean())))
        xs, ys = (lo - lo.min()) * k, (la.max() - la)
        sc = (bw * 0.84) / max(float(xs.max()), float(ys.max()), 1e-9)
        ox = x0 + (bw - xs.max() * sc) / 2; oy = y0 + (bw - ys.max() * sc) / 2
        P = np.stack([ox + xs * sc, oy + ys * sc], axis=1).astype(np.int32)
        cv2.polylines(img, [P], False, (255, 255, 255, 230), max(2, int(4 * u)), cv2.LINE_AA)
        n_done = sum(1 for p in spur if p[0] <= t_)
        if n_done >= 2:
            cv2.polylines(img, [P[:n_done]], False, acc, max(3, int(6 * u)), cv2.LINE_AA)
        here = wh_spur_at(spur, t_)
        if here:
            hx = int(ox + (here[1] - lo.min()) * k * sc); hy = int(oy + (la.max() - here[0]) * sc)
            cv2.circle(img, (hx, hy), max(6, int(12 * u)), (255, 255, 255, 255), -1, cv2.LINE_AA)
            cv2.circle(img, (hx, hy), max(4, int(8 * u)), acc, -1, cv2.LINE_AA)
    alts = [p for p in spur if p[3] is not None]
    if ov.get("hoehe") and len(alts) >= 2:
        ph = int(0.1 * H) if H > W else int(0.14 * H)
        x0, x1 = int(0.06 * W), int(0.94 * W)
        y1 = int(H * (0.80 if H > W else 0.95)); y0 = y1 - ph
        cv2.rectangle(img, (x0 - 8, y0 - 8), (x1 + 8, y1 + 8), (20, 20, 20, 140), -1)
        T0, T1 = alts[0][0], alts[-1][0]
        A = np.array([p[3] for p in alts]); amin, amax = float(A.min()), float(A.max())
        span = max(amax - amin, 30.0)
        P = [(int(x0 + (p[0] - T0) / max(T1 - T0, 1) * (x1 - x0)), int(y1 - (p[3] - amin) / span * ph)) for p in alts]
        poly = np.array(P + [(x1, y1), (x0, y1)], np.int32)
        cv2.fillPoly(img, [poly], (255, 255, 255, 70))
        cv2.polylines(img, [np.array(P, np.int32)], False, (255, 255, 255, 230), max(2, int(3 * u)), cv2.LINE_AA)
        mx = int(x0 + (min(max(t_, T0), T1) - T0) / max(T1 - T0, 1) * (x1 - x0))
        cv2.line(img, (mx, y0), (mx, y1), acc, max(3, int(5 * u)), cv2.LINE_AA)
    if ov.get("zeit"):
        here = wh_spur_at(spur, t_)
        txt = datetime.fromtimestamp(t_).strftime("%H:%M")
        alt = ("%d m" % round(here[2])) if here and here[2] is not None else ""
        s = 2.4 * u * (1.15 if H > W else 1.0)
        (tw, th_), _b = cv2.getTextSize(txt, cv2.FONT_HERSHEY_DUPLEX, s, 2)
        _wh_text(img, txt, (int(W - 0.05 * W - tw), int(0.04 * H + th_)), s, max(2, int(3 * u)))
        if alt:
            (aw, ah), _b = cv2.getTextSize(alt, cv2.FONT_HERSHEY_DUPLEX, s * 0.7, 2)
            _wh_text(img, alt, (int(W - 0.05 * W - aw), int(0.04 * H + th_ + ah * 1.8)), s * 0.7, max(2, int(2 * u)))
    return img


# ---- the cut (ffmpeg) -----------------------------------------------------------------------------------------------------------
def wh_track_crop(src, ss, dur, speed, sw, W):
    """the x position of the 9:16 crop over time - follows the interesting part, smooth, at most ~15 % of the width per second"""
    xs = []
    prev = None
    fps = 4.0 / speed if speed > 1 else 4.0
    for ft, img in wh_frames(src["path"], fps, 160, 90, ss=ss, dur=dur * speed):
        xs.append(((ft - ss) / speed, wh_interest_x(img, prev)))
        prev = img
    if not xs:
        return "(iw-ow)/2"
    sm, out = None, []
    for t_, x in xs:
        sm = x if sm is None else sm + max(-0.04, min(0.04, 0.35 * (x - sm)))
        out.append((t_, sm))
    keys = out[::4] + ([out[-1]] if len(out) % 4 != 1 else [])
    pix = [(t_, max(0.0, min(sw - W, x * sw - W / 2))) for t_, x in keys]
    if len(pix) == 1 or max(p for _t, p in pix) - min(p for _t, p in pix) < 2:
        return "%d" % int(pix[0][1])
    expr = "%d" % int(pix[-1][1])
    for (ta, xa), (tb, xb) in reversed(list(zip(pix[:-1], pix[1:]))):
        expr = "if(lt(t,%.3f),%.1f+(%.1f)*(t-%.3f)/%.3f,%s)" % (tb, xa, xb - xa, ta, max(tb - ta, 1e-3), expr)
    return expr


def wh_segment(seg, out, W, H, spur, ov, tour, ton, tmpd, track=False, on_progress=None):
    """one piece: crop / scale to W × H, overlay, short fade in / out, sound (or silence), 30 pictures / s"""
    ff = wh_ffmpeg()
    v = seg["src"]
    sp = float(seg.get("speed") or 1.0)
    dur = seg["dur"]
    sw0, sh0 = (v.get("w") or W), (v.get("h") or H)
    sc = max(W / sw0, H / sh0)
    sw, sh = int(math.ceil(sw0 * sc / 2) * 2), int(math.ceil(sh0 * sc / 2) * 2)
    xexpr = wh_track_crop(v, seg["ss"], dur, sp, sw, W) if track and sw > W else "(iw-ow)/2"
    cmd = [ff, "-hide_banner", "-nostdin", "-loglevel", "error", "-y", "-ss", "%.3f" % seg["ss"], "-t", "%.3f" % (dur * sp + 0.5), "-i", v["path"]]
    ins = 1
    vf = "[0:v]setpts=(PTS-STARTPTS)/%.5f,fps=%d,scale=%d:%d:flags=bicubic,crop=%d:%d:'%s':'(ih-oh)/2',setsar=1" % (sp, WH_FPS, sw, sh, W, H, xexpr)
    if any(ov.values()) and spur:
        if seg["kind"] == "intro":
            t_ov = tour["end"] or (spur[-1][0] if spur else 0)
            o2 = dict(ov, zeit=False)
        else:
            t_ov = v["von"] + (seg["ss"] + dur / 2) / max(v["dur"], 1e-6) * (v["bis"] - v["von"])
            o2 = ov
        png = os.path.join(tmpd, os.path.basename(out) + ".png")
        cv2.imwrite(png, wh_overlay(W, H, spur, t_ov, o2, tour))
        cmd += ["-i", png]
        vf += "[b];[b][1:v]overlay=0:0:format=auto"
        ins += 1
    fo = max(0.0, dur - 0.3)
    vf += ",fade=t=in:st=0:d=0.3,fade=t=out:st=%.3f:d=0.3,format=yuv420p[v]" % fo
    if ton and v.get("audio") and sp == 1.0:
        af = ";[0:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:%.3f,afade=t=in:st=0:d=0.3,afade=t=out:st=%.3f:d=0.3[a]" % (dur, fo)
    else:
        cmd += ["-f", "lavfi", "-t", "%.3f" % dur, "-i", "anullsrc=r=48000:cl=stereo"]
        af = ";[%d:a]atrim=0:%.3f[a]" % (ins, dur)
    cmd += ["-filter_complex", vf + af, "-map", "[v]", "-map", "[a]", "-t", "%.3f" % dur, "-r", str(WH_FPS),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-maxrate", "8M", "-bufsize", "16M", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2",
            "-threads", "2", "-progress", "pipe:1", "-nostats", out]
    return wh_run(cmd, timeout=max(600, int(dur * 60)), on_progress=on_progress)


def wh_render(tid, fmt=None, progress=None):
    """cut the video of a tour in the chosen format: <tour>/highlights/video_<fmt>.mp4 (+ plan_<fmt>.json)"""
    tour = wh_tour(tid)
    o = wh_out_dir(tid)
    if not tour or not o:
        raise ValueError("unknown tour")
    meta = _wh_json(os.path.join(o, "highlights.json"), None)
    if not isinstance(meta, dict):
        raise ValueError("no highlights yet")
    hl = meta.get("highlights") or []
    sc = wh_schnitt_clean(_wh_json(os.path.join(o, "schnitt.json"), {}) or {}, hl)
    fmt = fmt if fmt in WH_FORMATS else sc["format"]
    for v in tour["videos"]:
        pr = wh_probe(v["path"])
        v["dur"], v["w"], v["h"], v["audio"] = pr["dur"], pr["w"], pr["h"], pr["audio"]
    plan = wh_plan(tour, hl, sc, fmt)
    if not plan["segs"]:
        raise ValueError("no picture for the chosen highlights")
    gp = globals().get("wandern_gopro_abschnitt")
    tmpd = tempfile.mkdtemp(prefix="wh_", dir=o)
    try:
        files, done = [], 0.0
        total = plan["total"] or 1.0
        for i, s in enumerate(plan["segs"]):
            if WH_JOB["cancel"]:
                raise RuntimeError("cancelled")
            if s["kind"] == "hl" and callable(gp) and s["src"]["cam"].startswith("gopro") and os.sep + "gopro" + os.sep not in s["src"]["path"]:
                try:                                       # W1: the full quality piece from the card of the GoPro
                    t0 = s["src"]["von"] + s["ss"] / max(s["src"]["dur"], 1e-6) * (s["src"]["bis"] - s["src"]["von"])
                    r_ = gp(tid, s["src"]["cam"], t0, t0 + s["dur"])
                    p_ = r_[1] if isinstance(r_, tuple) and r_ and r_[0] else (r_ if isinstance(r_, str) else None)
                    if p_ and not os.path.isabs(p_):
                        p_ = os.path.join(tour["dir"], p_)
                    if p_ and os.path.isfile(p_):
                        pr = wh_probe(p_)
                        s = dict(s, src=dict(s["src"], path=p_, von=t0, bis=t0 + pr["dur"], dur=pr["dur"], w=pr["w"], h=pr["h"], audio=pr["audio"]), ss=0.0)
                except Exception as e:                     # noqa: BLE001
                    log_event("sys", f"Tour video: GoPro piece not fetched ({e.__class__.__name__}) - the picture of MoveEye instead")
            f = os.path.join(tmpd, "seg_%03d.mp4" % i)
            base_done = done

            def prog(x, base_done=base_done, s=s):
                if progress:
                    progress(min(99.0, 100.0 * (base_done + min(x, s["dur"])) / total))
            if not wh_segment(s, f, plan["w"], plan["h"], tour["spur"], sc["overlay"], tour, sc["ton"], tmpd,
                              track=(fmt == "kurz" and s["kind"] == "hl"), on_progress=prog):
                raise RuntimeError("cancelled" if WH_JOB["cancel"] else "ffmpeg failed")
            files.append(f)
            done += s["dur"]
            if progress:
                progress(min(99.0, 100.0 * done / total))
        lst = os.path.join(tmpd, "liste.txt")
        with open(lst, "w") as fh:
            for f in files:
                fh.write("file '%s'\n" % f.replace("'", "'\\''"))
        part = os.path.join(o, "video_%s.part.mp4" % fmt)
        if not wh_run([wh_ffmpeg(), "-hide_banner", "-nostdin", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                       "-movflags", "+faststart", part], timeout=600):
            raise RuntimeError("ffmpeg failed")
        os.replace(part, os.path.join(o, "video_%s.mp4" % fmt))
        pj = {"format": fmt, "w": plan["w"], "h": plan["h"], "total": plan["total"], "dropped": plan["dropped"], "t": time.time(),
              "overlay": sc["overlay"], "segs": [{"kind": s["kind"], "id": s["id"], "dur": s["dur"], "rel": s["src"]["rel"], "ss": s["ss"],
                                                   "speed": round(s["speed"], 3)} for s in plan["segs"]]}
        _wh_write(os.path.join(o, "plan_%s.json" % fmt), pj)
        if progress:
            progress(100.0)
        return pj
    finally:
        shutil.rmtree(tmpd, ignore_errors=True)


# ---- the background job (one at a time) and the push «Video ready» ------------------------------------------------------------
def wh_job_state():
    return {k: WH_JOB[k] for k in ("busy", "tour", "phase", "pct", "msg", "wait_alarm", "err", "fmt", "t")}


def wh_start(tid, what, fmt=None, push=False):
    """what: analyse | render | both (analyse, then cut); False when another job runs"""
    with WH_LOCK:
        if WH_JOB["busy"]:
            return False
        WH_JOB.update(busy=True, tour=tid, phase=what, pct=0, msg="", err="", fmt=fmt or "", t=time.time(), cancel=False, wait_alarm=False)

    def run():
        try:
            def pr(x):
                WH_JOB["pct"] = int(x)
            if what in ("analyse", "both"):
                WH_JOB["phase"] = "analyse"
                wh_analyse(tid, pr)
            if what in ("render", "both"):
                WH_JOB.update(phase="render", pct=0)
                pj = wh_render(tid, fmt, pr)
                WH_JOB["fmt"] = pj["format"]
                if push:
                    wh_push_ready(tid, pj)
            WH_JOB.update(phase="done", pct=100)
        except Exception as e:                             # noqa: BLE001
            WH_JOB.update(phase="error", err=str(e)[:200])
            log_event("sys", f"Tour video: {tid}: {e}"[:200])
        finally:
            WH_JOB["busy"] = False
    threading.Thread(target=run, daemon=True, name="tour-video").start()
    return True


def wh_cancel():
    WH_JOB["cancel"] = True
    p = WH_JOB.get("proc")
    try:
        if p is not None:
            p.send_signal(_whsig.SIGCONT); p.kill()
    except OSError:
        pass


def wh_push_ready(tid, pj):
    """push «Video ready» (an information, never an alarm) with the first preview picture and the link to the choice"""
    tour = wh_tour(tid) or {"name": tid}
    o = wh_out_dir(tid, False)
    meta = _wh_json(os.path.join(o, "highlights.json"), {}) if o else {}
    n = len([s for s in pj.get("segs", []) if s["kind"] == "hl"])
    text = trf("Tour «{name}»: {n} highlights, {s} s. Tap to choose and cut again.", name=tour["name"], n=n, s=int(round(pj.get("total") or 0)))
    jpg = None
    try:
        first = next(s["id"] for s in pj.get("segs", []) if s["kind"] == "hl")
        with open(os.path.join(o, "vorschau", first + ".jpg"), "rb") as fh:
            jpg = fh.read()
    except (StopIteration, OSError, TypeError):
        jpg = None
    try:
        base = alx_base()
    except NameError:
        base = ""
    link = (base + "/wandern/video?tour=" + tid) if base else ""
    w = WATCH_REF.get("w")
    n_ = getattr(w, "notifier", None) if w is not None else None
    ok = False
    if n_ is not None:
        try:
            ok = bool(n_.info(text, link, title="{name}: " + tr("Video ready"), jpg=jpg, fname="tour.jpg"))
        except Exception:                                  # noqa: BLE001
            ok = False
    log_event("rec", f"Tour video ready: {tour['name']} ({n} highlights, {int(round(pj.get('total') or 0))} s)")
    WH_JOB["msg"] = "push" if ok else ""
    return ok


def wh_tour_ended(tid):
    """W1 calls this at the end of a tour: proposal (analysis + cut in the default format) and the push"""
    if not CFG.get("wh_auto", True) or not wh_tour_dir(tid):
        return False
    return wh_start(tid, "both", CFG.get("wh_format") if CFG.get("wh_format") in WH_FORMATS else "kurz", push=True)


def wh_watch_step():
    """a finished tour without proposal -> make one (at most 2 attempts per tour and run of MoveEye)"""
    if not CFG.get("wh_auto", True) or WH_JOB["busy"]:
        return None
    for t_ in wh_tours():
        try:
            fresh = time.time() - os.path.getmtime(os.path.join(wh_root(), t_["id"], "tour.json")) < 86400
        except OSError:
            fresh = False
        if t_["state"] != "done" or t_["has"] or not fresh:
            continue                                       # only tours written within the last day (no old backlog, any clock)
        n = WH_WATCH["tries"].get(t_["id"], 0)
        if n >= 2:
            continue
        WH_WATCH["tries"][t_["id"]] = n + 1
        wh_tour_ended(t_["id"])
        return t_["id"]
    return None


def wh_watch_start():
    if WH_WATCH["on"]:
        return

    def loop():
        time.sleep(20)
        while True:
            try:
                wh_watch_step()
            except Exception as e:                         # noqa: BLE001
                print(f"tour video watch: {e}")
            time.sleep(30)
    WH_WATCH["on"] = True
    threading.Thread(target=loop, daemon=True, name="tour-video-watch").start()


# ---- during the tour: report highlights to W1 (wandern_ereignis -> a clip per camera, the GoPro time) ----------------------
WH_LIVE = {"last": {}, "prev": {}, "run": {}, "cool": {}, "mavg": {}, "spur_t": 0.0, "gipfel": ""}
WH_LIVE_COOL = 300.0                                       # the same kind at most every 5 min


def wh_live_bild(cam, t, img):
    """WANDERN_BEI_BILD (every ~1 s per camera): small picture every 2 s, features; 3 checks in a row above the threshold ->
    an event of W1 (in its own thread: this hook must stay fast)"""
    try:
        if not CFG.get("wh_live", True) or t - WH_LIVE["last"].get(cam, 0) < 2.0 or img is None:
            return
        WH_LIVE["last"][cam] = t
        small = cv2.resize(img, (160, 90), interpolation=cv2.INTER_AREA)
        f = wh_frame_feats(small, WH_LIVE["prev"].get(cam))
        WH_LIVE["prev"][cam] = small
        ma = WH_LIVE["mavg"].get(cam, f["motion"] or 0.02)
        WH_LIVE["mavg"][cam] = 0.95 * ma + 0.05 * f["motion"]
        cand = {"view": f["view"] >= 0.55, "sunset": f["warm"] >= 0.45, "water": f["water"] >= 0.5,
                "fast": f["motion"] > 0.08 and f["motion"] > 3.0 * max(ma, 0.01)}
        for k, on in cand.items():
            key = cam + "|" + k
            WH_LIVE["run"][key] = WH_LIVE["run"].get(key, 0) + 1 if on else 0
            if WH_LIVE["run"][key] >= (2 if k == "fast" else 3) and t - WH_LIVE["cool"].get(k, -1e9) >= WH_LIVE_COOL:
                WH_LIVE["cool"][k] = t
                threading.Thread(target=wh_live_report, args=(k, t), daemon=True, name="tour-highlight").start()
        if t - WH_LIVE["spur_t"] >= 60:
            WH_LIVE["spur_t"] = t
            threading.Thread(target=_wh_live_summit_check, args=(t,), daemon=True, name="tour-summit").start()
    except Exception as e:                                 # noqa: BLE001
        print(f"tour highlight live: {e}")


def wh_live_report(kind, t):
    f = globals().get("wandern_ereignis")
    if not callable(f):
        return False
    try:
        r = f(WH_KIND_ART[kind], "highlights", tr(WH_KINDS[kind][1]), t=t)
        return bool(r and r[0])
    except Exception as e:                                 # noqa: BLE001
        print(f"tour highlight event: {e}")
        return False


def wh_live_summit(spur, t):
    """at the summit right now: the last 3 min within 40 m, at the highest point so far, at least 60 m above the start"""
    pts = [p for p in spur if p[3] is not None]
    if len(pts) < 4:
        return False
    rec = [p for p in pts if t - 200 <= p[0] <= t + 5]
    if len(rec) < 3 or rec[-1][0] - rec[0][0] < 170 or any(_wh_dist(rec[0], p) > 40 for p in rec):
        return False
    top = max(p[3] for p in pts)
    return rec[-1][3] >= top - 15 and top - pts[0][3] >= 60


def _wh_live_summit_check(t):
    try:
        ft, fd = globals().get("wandern_tour"), globals().get("wandern_dir")
        tour = ft() if callable(ft) else None
        if not tour or not callable(fd) or WH_LIVE["gipfel"] == tour.get("id"):
            return
        if wh_live_summit(wh_spur_read(fd(tour["id"]), tour), t):
            WH_LIVE["gipfel"] = tour["id"]
            wh_live_report("summit_pause", t)
    except Exception as e:                                 # noqa: BLE001
        print(f"tour summit live: {e}")


def _wh_on_end(tour):
    """WANDERN_BEI_ENDE (own thread of W1): the proposal + push, after the clips are written (at most 2 min)"""
    tid = str((tour or {}).get("id") or "")
    t_ = time.time()
    while time.time() - t_ < 120:
        d = wh_tour_dir(tid)
        i = _wh_json(os.path.join(d, "tour.json"), {}) if d else {}
        if not any(isinstance(c, dict) and c.get("fertig") is False for c in (i or {}).get("clips") or []):
            break
        time.sleep(3)
    WH_WATCH["tries"][tid] = WH_WATCH["tries"].get(tid, 0) + 1
    return wh_tour_ended(tid)


for _n, _f in (("WANDERN_BEI_ENDE", _wh_on_end), ("WANDERN_BEI_BILD", wh_live_bild)):
    if isinstance(globals().get(_n), list) and _f not in globals()[_n]:
        globals()[_n].append(_f)


try:
    PK_TITLES.setdefault("Video ready", ("🎬", "Video ready", "info", True))
except NameError:
    pass


# ---- state for the page and the window --------------------------------------------------------------------------------------------
def wh_state(tid=None, lang=None):
    L = norm_lang(lang or CFG.get("lang"))
    tours = wh_tours()
    if not tid and tours:
        tid = tours[0]["id"]
    out = {"ok": True, "tours": [dict(x, label=_wh_tour_label(x)) for x in tours], "tour": None, "job": wh_job_state(), "auto": bool(CFG.get("wh_auto", True)),
           "formats": {k: {"w": v["w"], "h": v["h"], "min": v["min"], "max": v["max"], "def": v["def"], "aspect": v["aspect"]} for k, v in WH_FORMATS.items()},
           "kinds": {k: [v[0], tr(v[1], L)] for k, v in WH_KINDS.items()}, "ffmpeg": bool(wh_ffmpeg()), "alarm": wh_alarm_now()}
    if not tid or not wh_tour_dir(tid):
        return out
    o = wh_out_dir(tid, False)
    meta = _wh_json(os.path.join(o, "highlights.json"), None) if o else None
    hl = (meta or {}).get("highlights") or []
    sc = wh_schnitt_clean(_wh_json(os.path.join(o, "schnitt.json"), {}) or {}, hl) if hl else None
    by = {h["id"]: h for h in hl}
    tiles = []
    for x in (sc or {}).get("items") or []:
        h = by[x["id"]]
        tiles.append({"id": h["id"], "t": h["t"], "hm": datetime.fromtimestamp(h["t"]).strftime("%H:%M"), "kind": h["kind"], "tags": h["tags"],
                      "points": h["points"], "on": x["on"], "len": x["len"], "ok": h.get("ok", True), "src": (h.get("src") or [{}])[0].get("typ", ""),
                      "thumb": ("/wandern/media/%s/vorschau/%s.jpg?v=%d" % (tid, h["id"], int((meta or {}).get("t") or 0)))
                      if os.path.isfile(os.path.join(o, "vorschau", h["id"] + ".jpg")) else ""})
    vids = {}
    for k in WH_FORMATS:
        p = os.path.join(o, "video_%s.mp4" % k) if o else ""
        if p and os.path.isfile(p):
            pj = _wh_json(os.path.join(o, "plan_%s.json" % k), {})
            st = os.stat(p)
            vids[k] = {"url": "/wandern/media/%s/video_%s.mp4?v=%d" % (tid, k, int(st.st_mtime)), "mb": round(st.st_size / 1e6, 1),
                       "sec": pj.get("total"), "w": pj.get("w"), "h": pj.get("h"), "n": len([s for s in pj.get("segs", []) if s["kind"] == "hl"]),
                       "dropped": pj.get("dropped") or []}
    tr_ = next((x for x in tours if x["id"] == tid), {"id": tid, "name": tid})
    out["tour"] = {"id": tid, "name": tr_.get("name"), "label": _wh_tour_label(tr_), "state": tr_.get("state", "done"), "analysed": bool(meta),
                   "schnitt": sc, "tiles": tiles, "videos": vids}
    return out


def _wh_tour_label(x):
    try:
        d = datetime.fromtimestamp(float(x.get("start") or 0)).strftime("%d.%m.%Y %H:%M") if x.get("start") else ""
    except (OSError, ValueError, OverflowError):
        d = ""
    return (str(x.get("name") or x.get("id")) + (" · " + d if d else ""))[:80]


def wh_action(d, lang=None):
    """the actions of the page and the window: save | analyse | render | cancel | auto -> (ok, error)"""
    a = d.get("action")
    tid = str(d.get("tour") or "")
    if a == "auto":
        CFG["wh_auto"] = bool(d.get("on")); save_settings()
        return True, ""
    if a == "cancel":
        wh_cancel()
        return True, ""
    if not wh_tour_dir(tid):
        return False, "unknown tour"
    o = wh_out_dir(tid)
    meta = _wh_json(os.path.join(o, "highlights.json"), None)
    if a == "save":
        if not isinstance(meta, dict):
            return False, "no highlights yet"
        _wh_write(os.path.join(o, "schnitt.json"), wh_schnitt_clean(d.get("schnitt") or {}, meta.get("highlights") or []))
        return True, ""
    if a in ("analyse", "render"):
        if not wh_ffmpeg():
            return False, "ffmpeg is missing"
        if a == "render" and not isinstance(meta, dict):
            return False, "no highlights yet"
        if a == "render" and d.get("schnitt"):
            _wh_write(os.path.join(o, "schnitt.json"), wh_schnitt_clean(d["schnitt"], meta.get("highlights") or []))
        fmt = d.get("format") if d.get("format") in WH_FORMATS else None
        if not wh_start(tid, a, fmt):
            return False, "another video is being made"
        return True, ""
    return False, "unknown action"


# ---- web ---------------------------------------------------------------------------------------------------------------------------
PERM_GET["rec"] = tuple(PERM_GET.get("rec", ())) + ("/wandern/video", "/api/wandern/video", "/wandern/media/")
PERM_POST["rec"] = set(PERM_POST.get("rec", set())) | {"/api/wandern/video"}
_wh_sx_routes_before = sx_routes


# wraps: sx_routes
def sx_routes(app, watch, reply, body):                    # + 639zzzzzzx: /wandern/video, /api/wandern/video, /wandern/media/…
    _wh_sx_routes_before(app, watch, reply, body)
    from flask import Response, request, send_file

    @app.route("/wandern/video")
    def wh_page_():
        return Response(wh_page(), mimetype="text/html", headers={"Cache-Control": "no-store"})

    @app.route("/api/wandern/video", methods=["GET", "POST"])
    def wh_api_():
        L = norm_lang(request.args.get("lang"))
        tid = request.args.get("tour") or ""
        if request.method == "POST":
            d = body() or {}
            L = norm_lang(d.get("lang") or L)
            ok, err = wh_action(d, L)
            if not ok:
                return reply({"ok": False, "error": tr(err, L)}, 400)
            tid = str(d.get("tour") or tid)
        return reply(wh_state(tid if WH_ID.fullmatch(tid or "") else None, L))

    @app.route("/wandern/media/<tid>/<path:fp>")
    def wh_media_(tid, fp):
        o = wh_out_dir(tid, False) if WH_ID.fullmatch(tid or "") else None
        if not o or not WH_MEDIA.fullmatch(fp):
            return Response(b"", status=404, mimetype="text/plain")
        p = os.path.join(o, *fp.split("/"))
        if not os.path.isfile(p):
            return Response(b"", status=404, mimetype="text/plain")
        r = send_file(p, mimetype="image/jpeg" if fp.endswith(".jpg") else "video/mp4", conditional=True,
                      as_attachment=request.args.get("dl") == "1", download_name="MoveEye_" + tid + "_" + os.path.basename(p))
        r.headers["Cache-Control"] = "private, max-age=60"
        return r
    wh_watch_start()


WH_PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="referrer" content="no-referrer">
<title>MoveEye - Tour video</title>
<style>
/*BASECSS*/
main.ui{max-width:980px;padding-bottom:130px}
/* owner 23.12.2026, sketch: the video on top, below it the rows tour / highlights / format / overlays (they unfold), one large button */
.wh-vid{margin-top:12px;border-radius:14px;overflow:hidden;background:#000}.wh-vid video{width:100%;max-height:70vh;display:block}.wh-vid.v916 video{max-width:360px;margin:0 auto}
.wh-no{margin-top:12px;height:170px;border-radius:14px;background:var(--u-ic);display:flex;align-items:center;justify-content:center;font-size:48px}.wh-no[hidden]{display:none}
:is(#ui,.ui) .wh-tr select{margin-left:auto;min-width:0;max-width:62%;min-height:44px;font:inherit;font-size:15px;background:none;color:var(--mut);border:0;text-align:right;text-align-last:right;text-overflow:ellipsis}
.wh-seg{display:flex;gap:8px}:is(#ui,.ui) .wh-seg button{all:unset;box-sizing:border-box;cursor:pointer;flex:1 1 0;min-width:0;min-height:58px;padding:8px 12px;border-radius:12px;background:var(--u-ic);line-height:1.25;font-size:15px}
:is(#ui,.ui) .wh-seg button.on{background:var(--acc);color:var(--u-on)}:is(#ui,.ui) .wh-seg button:focus-visible{outline:2px solid var(--txt);outline-offset:-4px}.wh-seg b{font-weight:500}.wh-seg small{display:block;font-size:12px;opacity:.85}
.wh-len{display:flex;gap:12px;align-items:center;margin-top:8px;font-size:15px}.wh-len input{flex:1;min-width:0;min-height:44px}.wh-len b{font-weight:400;color:var(--mut)}
.wh-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px;margin-top:10px}
.wh-tile{border-radius:12px;overflow:hidden;background:var(--u-ic);display:flex;flex-direction:column;min-width:0}.wh-tile.off .ph{opacity:.4}
.wh-tile .ph{position:relative;aspect-ratio:16/9;background:#111;display:flex;align-items:center;justify-content:center;font-size:34px}.wh-tile .ph img{width:100%;height:100%;object-fit:cover;display:block}
.wh-tile :is(.no,.pt){position:absolute;left:6px;top:6px;background:rgba(0,0,0,.65);color:#fff;border-radius:999px;padding:1px 8px;font-size:12px}.wh-tile .pt{left:auto;right:6px}
.wh-tile .bd{padding:8px;display:flex;flex-direction:column;gap:4px;flex:1}.wh-tile .kd{font-weight:500;font-size:14px;overflow-wrap:anywhere}.wh-tile .tg{color:var(--mut);font-size:12px;overflow-wrap:anywhere}
.wh-tile .ct{display:flex;flex-wrap:wrap;gap:4px;margin-top:auto}.wh-tile .ct button{flex:1 1 44px;min-height:44px;padding:0;border-radius:10px}.wh-tile .ct select{flex:1 1 100%;min-width:0;min-height:44px;border-radius:10px}
.wh-tile label.on{display:flex;align-items:center;justify-content:space-between;gap:6px;min-height:44px;font-size:14px}
.wh-bar{position:fixed;left:0;right:0;bottom:0;background:var(--hdr);-webkit-backdrop-filter:blur(14px);backdrop-filter:blur(14px);padding:8px 14px calc(10px + env(safe-area-inset-bottom,0px));z-index:5}
.wh-bar .in{max-width:732px;margin:0 auto}:is(#ui,.wh-bar) .in>.u-btn{margin-top:6px}#wh-st{min-height:0;text-align:center}#wh-pbx{margin:6px 0}
</style></head><body>
<header>
  <h1>MoveEye</h1>
  <!--NAV-->
  <span class="hdr-ctl">
    <button class="sec" id="btn-theme" onclick="toggleTheme()">&#9728;</button>
    <button class="sec" id="btn-lang" onclick="toggleLang()">DE</button>
  </span>
</header>
<main class="ui">
  <h2 class="u-h"><span class="u-ic">🎬</span><span data-i18n="Tour video">Tour video</span></h2>
  <div class="wh-no" id="wh-no" aria-hidden="true">🎬</div>
  <section id="wh-vid" hidden><div class="wh-vid" id="wh-vw"><video id="wh-video" controls playsinline preload="metadata"></video></div><div class="u-mut" id="wh-vinfo" style="margin:8px 4px 0"></div></section>
  <p class="u-mut" id="wh-empty" style="margin:12px 4px 0" data-i18n="No tour yet. Start one with the mode «🥾 Hiking / tour» - at its end MoveEye proposes a video." hidden>No tour yet. Start one with the mode «🥾 Hiking / tour» - at its end MoveEye proposes a video.</p>
  <div class="u-bl" id="wh-tour">
    <label class="u-row wh-tr"><span class="u-ic">🥾</span><span class="u-t" data-i18n="Tour">Tour</span><select id="wh-sel" aria-label="Tour"></select></label>
    <div id="wh-opt" hidden>
    <details class="u-fold" id="wh-hl" data-mwb-skip><summary class="u-row u-go"><span class="u-ic">⭐</span><span class="u-t" data-i18n="Highlights">Highlights</span><span class="u-v" id="wh-cnt"></span></summary><div class="u-in"><p class="u-mut" data-i18n="Switch on what belongs into the video, ◀ ▶ changes the order. «Auto» shares the length by the points.">Switch on what belongs into the video, ◀ ▶ changes the order. «Auto» shares the length by the points.</p><div class="wh-grid" id="wh-grid"></div></div></details>
    <details class="u-fold" id="wh-fmt" data-mwb-skip><summary class="u-row u-go"><span class="u-ic">📐</span><span class="u-t" data-i18n="Format and length">Format and length</span><span class="u-v" id="wh-fv"></span></summary><div class="u-in"><div class="wh-seg" id="wh-fmts"></div><label class="wh-len"><span data-i18n="Length">Length</span><input type="range" id="wh-len"><b id="wh-lenv"></b></label></div></details>
    <details class="u-fold" id="wh-ov" data-mwb-skip><summary class="u-row u-go"><span class="u-ic">🗺</span><span class="u-t" data-i18n="Overlays and sound">Overlays and sound</span><span class="u-v" id="wh-ovv"></span></summary><div><label class="u-row"><span class="u-t" data-i18n="Route / map">Route / map</span><input type="checkbox" class="sw" role="switch" id="wh-ov-karte"></label><label class="u-row"><span class="u-t" data-i18n="Height profile">Height profile</span><input type="checkbox" class="sw" role="switch" id="wh-ov-hoehe"></label><label class="u-row"><span class="u-t" data-i18n="Time">Time</span><input type="checkbox" class="sw" role="switch" id="wh-ov-zeit"></label><label class="u-row"><span class="u-t" data-i18n="Sound of the clips (no music)">Sound of the clips (no music)</span><input type="checkbox" class="sw" role="switch" id="wh-ton"></label></div></details>
    </div>
    <button type="button" class="u-row u-act" id="wh-ana"><span class="u-ic">🔍</span><span class="u-t"><span data-i18n="Find highlights again">Find highlights again</span><small id="wh-info"></small></span></button>
    <label class="u-row"><span class="u-t" data-i18n="Proposal and push «Video ready» at the end of a tour">Proposal and push «Video ready» at the end of a tour</span><input type="checkbox" class="sw" role="switch" id="wh-auto"></label>
  </div>
</main>
<div class="wh-bar ui"><div class="in">
  <div class="u-mut" id="wh-st"></div><div class="u-prog" id="wh-pbx" hidden><i id="wh-pb"></i></div>
  <button type="button" class="u-btn" id="wh-cut" data-i18n="Make the video">Make the video</button>
  <button type="button" class="u-btn u-2" id="wh-stop" hidden data-i18n="Stop">Stop</button>
  <a class="u-btn u-2" id="wh-dl" href="#" download data-i18n="Download" hidden>Download</a>
</div></div>
<div id="toast"></div>
<script>
/*COMMON*/
Object.assign(I18N.de, /*WHDE*/{});
let S = null, TID = new URLSearchParams(location.search).get("tour") || "", SC = null, SIG = "", saveT = null, VSIG = "";
const L = () => LANG || "en";
const E = (tag, cls, text) => el(tag, cls, text);
const LENS = ["auto", 3, 5, 8, 10, 15, 20];
async function load() {
  let q = null;
  try { q = await (await fetch("/api/wandern/video?lang=" + L() + (TID ? "&tour=" + encodeURIComponent(TID) : ""), {cache: "no-store"})).json(); } catch (e) { return; }
  if (!q || !q.ok) return;
  S = q; draw();
}
function fmtSec(s) { s = Math.round(s || 0); return s >= 90 ? Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0") + " min" : s + " s"; }
function draw() {
  const sel = $("#wh-sel"), ts = S.tours.map(x => x.id).join("|");
  if (sel.dataset.sig !== ts) { sel.dataset.sig = ts; sel.textContent = ""; S.tours.forEach(x => { const o = E("option", "", x.label + (x.state === "running" ? " · " + t("running") : "")); o.value = x.id; sel.appendChild(o); }); }
  $("#wh-empty").hidden = !!S.tours.length; $("#wh-tour").hidden = !S.tours.length;
  $("#wh-auto").checked = !!S.auto;
  const T = S.tour; if (!T) { ["#wh-opt", "#wh-vid", "#wh-dl"].forEach(s => $(s).hidden = true); $("#wh-no").hidden = false; job(); return; }
  TID = T.id; sel.value = T.id;
  $("#wh-info").textContent = T.analysed ? (T.tiles.length + " " + t("highlights found") + (T.state === "running" ? " · " + t("the tour is still running") : "")) : (T.state === "running" ? t("the tour is still running") : t("not looked at yet"));
  if (!S.ffmpeg) $("#wh-info").textContent += " · ⚠ " + t("ffmpeg is missing");
  $("#wh-opt").hidden = !T.schnitt;
  if (T.schnitt) {
    const sig = T.id + JSON.stringify(T.schnitt) + T.tiles.map(x => x.thumb).join() + L();
    if (sig !== SIG && !saveT) { SIG = sig; SC = JSON.parse(JSON.stringify(T.schnitt)); fmtBox(); tiles(); }
  }
  const v = T.videos[SC ? SC.format : "kurz"] || Object.values(T.videos)[0];
  $("#wh-vid").hidden = $("#wh-dl").hidden = !v; $("#wh-no").hidden = !!v;
  if (v && v.url !== VSIG) { VSIG = v.url; const vi = $("#wh-video"); vi.src = v.url; $("#wh-dl").href = v.url + "&dl=1";
    $("#wh-vw").classList.toggle("v916", v.h > v.w); }
  if (v) $("#wh-vinfo").textContent = v.w + " × " + v.h + " · " + fmtSec(v.sec) + " · " + v.n + " " + t("highlights") + " · " + v.mb + " MB" + (v.dropped.length ? " · " + v.dropped.length + " " + t("did not fit") : "");
  job();
}
function job() {
  const j = S.job, mine = j.tour === TID || !TID, busy = j.busy;
  $("#wh-cut").disabled = busy || !SC || !S.ffmpeg; $("#wh-ana").disabled = busy || !S.ffmpeg; $("#wh-stop").hidden = !busy; $("#wh-cut").hidden = busy; $("#wh-pbx").hidden = !busy;
  let st = "";
  if (busy) st = (j.wait_alarm ? "⏸ " + t("waits: alarm") : (j.phase === "analyse" ? "🔍 " + t("Looking for highlights …") : "🎬 " + t("Cutting …"))) + " " + j.pct + " %" + (mine ? "" : " · " + j.tour);
  else if (j.phase === "error" && mine) st = "⚠ " + j.err;
  else if (j.phase === "done" && mine) st = "✓ " + t("Cut finished");
  $("#wh-st").textContent = st; $("#wh-pb").style.width = (busy ? j.pct : (j.phase === "done" && mine ? 100 : 0)) + "%";
}
function fmtBox() {
  const b = $("#wh-fmts"); b.textContent = "";
  const N = {kurz: ["📱 " + t("Short"), "9:16 · 30–60 s · " + t("phone / TikTok")], mittel: ["🖥 " + t("Medium"), "16:9 · 2–3 min · YouTube"]};
  Object.keys(S.formats).forEach(k => { const x = E("button", SC.format === k ? "on" : ""); x.type = "button"; x.dataset.fmt = k;
    x.append(E("b", "", N[k][0]), E("small", "", N[k][1])); x.setAttribute("aria-pressed", SC.format === k ? "true" : "false");
    x.onclick = () => { SC.format = k; fmtBox(); save(); }; b.appendChild(x); });
  const F = S.formats[SC.format], r = $("#wh-len");
  r.min = F.min; r.max = F.max; r.step = F.max > 100 ? 10 : 5; r.value = SC.laenge[SC.format];
  const lv = () => { $("#wh-lenv").textContent = fmtSec(r.value); $("#wh-fv").textContent = N[SC.format][0].replace(/^\S+ /, "") + ", " + fmtSec(r.value); }; lv();
  r.oninput = lv; r.onchange = () => { SC.laenge[SC.format] = +r.value; save(); };
  ["karte", "hoehe", "zeit"].forEach(k => { const c = $("#wh-ov-" + k); c.checked = !!SC.overlay[k]; c.onchange = () => { SC.overlay[k] = c.checked; ov(); save(); }; });
  const ov = () => { $("#wh-ovv").textContent = ["karte", "hoehe", "zeit"].filter(k => SC.overlay[k]).length + (SC.ton ? 1 : 0) + " " + t("on"); }; ov();
  const tn = $("#wh-ton"); tn.checked = !!SC.ton; tn.onchange = () => { SC.ton = tn.checked; ov(); save(); };
}
function tiles() {
  const g = $("#wh-grid"), by = {}; g.textContent = "";
  S.tour.tiles.forEach(x => by[x.id] = x);
  let n = 0;
  SC.items.forEach((it, i) => {
    const x = by[it.id]; if (!x) return;
    const k = S.kinds[x.kind] || ["•", x.kind];
    const c = E("div", "wh-tile" + (it.on ? "" : " off")); c.dataset.id = it.id;
    const ph = E("div", "ph");
    if (x.thumb) { const im = E("img"); im.src = x.thumb; im.alt = k[1]; im.loading = "lazy"; ph.appendChild(im); } else ph.textContent = k[0];
    if (it.on) { n++; ph.appendChild(E("span", "no", "#" + n)); }
    ph.appendChild(E("span", "pt", "★ " + x.points)); c.appendChild(ph);
    const bd = E("div", "bd");
    bd.appendChild(E("div", "kd", k[0] + " " + k[1]));
    bd.appendChild(E("div", "tg", x.hm + (x.tags.length > 1 ? " · " + x.tags.slice(1).map(z => (S.kinds[z] || [z])[0]).join(" ") : "") + (x.src === "zeitraffer" ? " · " + t("time-lapse") : "") + (x.ok ? "" : " · " + t("no picture"))));
    const lb = E("label", "on"); const cb = E("input"); cb.type = "checkbox"; cb.className = "sw"; cb.checked = it.on; cb.disabled = !x.ok;
    cb.onchange = () => { it.on = cb.checked; tiles(); save(); }; lb.append(E("span", "", t("in the video")), cb); bd.appendChild(lb);
    const ct = E("div", "ct");
    const up = E("button", "sec", "◀"); up.type = "button"; up.title = t("earlier"); up.setAttribute("aria-label", t("earlier")); up.disabled = i === 0;
    up.onclick = () => { SC.items.splice(i - 1, 0, SC.items.splice(i, 1)[0]); tiles(); save(); };
    const dn = E("button", "sec", "▶"); dn.type = "button"; dn.title = t("later"); dn.setAttribute("aria-label", t("later")); dn.disabled = i === SC.items.length - 1;
    dn.onclick = () => { SC.items.splice(i + 1, 0, SC.items.splice(i, 1)[0]); tiles(); save(); };
    const ls = E("select"); ls.setAttribute("aria-label", t("Length"));
    LENS.forEach(v => { const o = E("option", "", v === "auto" ? t("Auto") : v + " s"); o.value = v; ls.appendChild(o); });
    ls.value = it.len == null ? "auto" : String(LENS.includes(Math.round(it.len)) ? Math.round(it.len) : "auto");
    ls.onchange = () => { it.len = ls.value === "auto" ? null : +ls.value; save(); };
    ct.append(up, dn, ls); bd.appendChild(ct); c.appendChild(bd); g.appendChild(c);
  });
  $("#wh-cnt").textContent = n + " / " + SC.items.length + " " + t("chosen");
}
function save() {
  clearTimeout(saveT);
  saveT = setTimeout(async () => { const q = await post("/api/wandern/video", {action: "save", tour: TID, schnitt: SC, lang: L()}); saveT = null;
    if (!q.ok) toast("⚠ " + (q.error || "")); else { S = q; SIG = ""; draw(); } }, 500);
}
$("#wh-sel").onchange = () => { TID = $("#wh-sel").value; SIG = ""; VSIG = ""; history.replaceState(null, "", "?tour=" + encodeURIComponent(TID)); load(); };
$("#wh-auto").onchange = async () => { await post("/api/wandern/video", {action: "auto", on: $("#wh-auto").checked, lang: L()}); load(); };
$("#wh-ana").onclick = async () => { const q = await post("/api/wandern/video", {action: "analyse", tour: TID, lang: L()}); if (!q.ok) toast("⚠ " + (q.error || "")); else { SIG = ""; S = q; draw(); } };
$("#wh-cut").onclick = async () => { clearTimeout(saveT); saveT = null;
  const q = await post("/api/wandern/video", {action: "render", tour: TID, schnitt: SC, format: SC.format, lang: L()});
  if (!q.ok) toast("⚠ " + (q.error || "")); else { S = q; draw(); } };
$("#wh-stop").onclick = async () => { await post("/api/wandern/video", {action: "cancel", lang: L()}); load(); };
(async () => { await initAppearance(); load(); setInterval(() => { if (!document.hidden) load(); }, 2000); })();
/*ALERTS*/
</script></body></html>"""

_HX_WH = {
    "Format and length": ("Format und Länge", "Format et durée", "Formato e durata", "Format e lunghezza"), "chosen": ("gewählt", "choisi", "scelto", "tschernì"),
    "Overlays and sound": ("Einblendungen und Ton", "Incrustations et son", "Sovrimpressioni e audio", "Inserziuns e tun"), "on": ("an", "activé", "attivo", "activà"),
    "Make the video": ("Video erstellen", "Créer la vidéo", "Crea il video", "Crear il video"), "Tour": ("Tour", "Tour", "Tour", "Tura"),
    "Tour video": ("Tour-Video", "Vidéo de la randonnée", "Video dell'escursione", "Video da la tura"),
    "Tour video: hiking highlights, cut to a short or medium video": ("Tour-Video: Highlights der Wanderung, kurz oder mittel geschnitten",
                                                                      "Vidéo de la randonnée : les meilleurs moments, en version courte ou moyenne",
                                                                      "Video dell'escursione: i momenti migliori, in versione corta o media",
                                                                      "Video da la tura: ils highlights da la viandada, curt u mesaun"),
    "Find highlights again": ("Highlights neu suchen", "Rechercher à nouveau les moments forts", "Cerca di nuovo i momenti migliori", "Tschertgar danovamain ils highlights"),
    "Proposal and push «Video ready» at the end of a tour": ("Vorschlag und Push «Video fertig» beim Ende einer Tour",
                                                             "Proposition et notification « Vidéo prête » à la fin d'une randonnée",
                                                             "Proposta e notifica «Video pronto» alla fine di un'escursione",
                                                             "Proposta e push «Video pront» a la fin d'ina tura"),
    "No tour yet. Start one with the mode «🥾 Hiking / tour» - at its end MoveEye proposes a video.": (
        "Noch keine Tour. Starte eine mit dem Modus «🥾 Wandern / Tour» – an ihrem Ende schlägt MoveEye ein Video vor.",
        "Pas encore de randonnée. Lance-en une avec le mode « 🥾 Randonnée / tour » – à la fin, MoveEye propose une vidéo.",
        "Ancora nessuna escursione. Avviane una con la modalità «🥾 Escursione / tour» – alla fine MoveEye propone un video.",
        "Anc nagina tura. Cumenza ina cun il modus «🥾 Viandar / tura» – a la fin propona MoveEye in video."),
    "Format": ("Format", "Format", "Formato", "Format"),
    "Length": ("Länge", "Durée", "Durata", "Lunghezza"),
    "Route / map": ("Route / Karte", "Itinéraire / carte", "Percorso / mappa", "Ruta / charta"),
    "Height profile": ("Höhenprofil", "Profil d'altitude", "Profilo altimetrico", "Profil d'autezza"),
    "Time": ("Zeit", "Heure", "Ora", "Temp"),
    "Sound of the clips (no music)": ("Ton der Clips (keine Musik)", "Son des clips (pas de musique)", "Audio dei clip (nessuna musica)", "Tun dals clips (nagina musica)"),
    "Highlights": ("Highlights", "Moments forts", "Momenti migliori", "Highlights"),
    "highlights": ("Highlights", "moments forts", "momenti migliori", "highlights"),
    "Switch on what belongs into the video, ◀ ▶ changes the order. «Auto» shares the length by the points.": (
        "Einschalten, was ins Video gehört; ◀ ▶ ändert die Reihenfolge. «Auto» verteilt die Länge nach den Punkten.",
        "Active ce qui doit figurer dans la vidéo ; ◀ ▶ change l'ordre. « Auto » répartit la durée selon les points.",
        "Attiva ciò che va nel video; ◀ ▶ cambia l'ordine. «Auto» distribuisce la durata secondo i punti.",
        "Activescha quai che tutga en il video; ◀ ▶ mida la successiun. «Auto» parta la lunghezza tenor ils puncts."),
    "Video": ("Video", "Vidéo", "Video", "Video"),
    "Download": ("Herunterladen", "Télécharger", "Scarica", "Telechargiar"),
    "Stop": ("Stopp", "Arrêter", "Ferma", "Stop"),
    "running": ("läuft", "en cours", "in corso", "en lavur"),
    "highlights found": ("Highlights gefunden", "moments forts trouvés", "momenti migliori trovati", "highlights chattads"),
    "the tour is still running": ("die Tour läuft noch", "la randonnée est encore en cours", "l'escursione è ancora in corso", "la tura è anc en lavur"),
    "not looked at yet": ("noch nicht durchgesehen", "pas encore examinée", "non ancora esaminata", "anc betg guardà tras"),
    "ffmpeg is missing": ("ffmpeg fehlt", "ffmpeg manque", "manca ffmpeg", "ffmpeg manca"),
    "did not fit": ("passten nicht hinein", "n'ont pas trouvé de place", "non ci stavano", "n'han betg gì plaz"),
    "waits: alarm": ("wartet: Alarm", "en attente : alarme", "in attesa: allarme", "spetga: alarm"),
    "Looking for highlights …": ("Suche Highlights …", "Recherche des moments forts …", "Cerco i momenti migliori …", "Tschertg ils highlights …"),
    "Cutting …": ("Schneide …", "Montage …", "Montaggio …", "Taglià …"),
    "Cut finished": ("Schnitt fertig", "Montage terminé", "Montaggio finito", "Taglià finì"),
    "Short": ("Kurz", "Court", "Corto", "Curt"),
    "Medium": ("Mittel", "Moyen", "Medio", "Mesaun"),
    "phone / TikTok": ("Handy / TikTok", "téléphone / TikTok", "telefono / TikTok", "telefonin / TikTok"),
    "time-lapse": ("Zeitraffer", "accéléré", "timelapse", "accelerà"),
    "no picture": ("kein Bild", "pas d'image", "nessuna immagine", "nagin maletg"),
    "in the video": ("im Video", "dans la vidéo", "nel video", "en il video"),
    "earlier": ("früher", "plus tôt", "prima", "pli baud"),
    "later": ("später", "plus tard", "dopo", "pli tard"),
    "Auto": ("Auto", "Auto", "Auto", "Auto"),
    "Video ready": ("Video fertig", "Vidéo prête", "Video pronto", "Video pront"),
    "Tour «{name}»: {n} highlights, {s} s. Tap to choose and cut again.": (
        "Tour «{name}»: {n} Highlights, {s} s. Antippen zum Auswählen und neu Schneiden.",
        "Randonnée « {name} » : {n} moments forts, {s} s. Touche pour choisir et refaire le montage.",
        "Escursione «{name}»: {n} momenti migliori, {s} s. Tocca per scegliere e rifare il montaggio.",
        "Tura «{name}»: {n} highlights, {s} s. Tutgar per tscherner e tagliar danovamain."),
    "Marked by hand": ("Von Hand markiert", "Marqué à la main", "Segnato a mano", "Marcà a maun"),
    "Break at the summit": ("Pause am Gipfel", "Pause au sommet", "Pausa in vetta", "Pausa sin il piz"),
    "Summit": ("Gipfel", "Sommet", "Vetta", "Piz"),
    "Sunset": ("Sonnenuntergang", "Coucher de soleil", "Tramonto", "Rendida dal sulegl"),
    "Sunrise": ("Sonnenaufgang", "Lever du soleil", "Alba", "Levada dal sulegl"),
    "Laughing / cheering": ("Lachen / Jubeln", "Rires / acclamations", "Risate / esultanza", "Rir / giubilar"),
    "Far view": ("Weitblick", "Vue dégagée", "Vista ampia", "Vista lontana"),
    "Water": ("Wasser", "Eau", "Acqua", "Aua"),
    "Fast movement": ("Schnelle Bewegung", "Mouvement rapide", "Movimento veloce", "Moviment svelt"),
    "unknown tour": ("unbekannte Tour", "randonnée inconnue", "escursione sconosciuta", "tura nunenconuschenta"),
    "no highlights yet": ("noch keine Highlights", "pas encore de moments forts", "ancora nessun momento migliore", "anc nagins highlights"),
    "another video is being made": ("es entsteht gerade ein anderes Video", "une autre vidéo est en cours de création", "si sta creando un altro video",
                                    "i vegn gist fatg in auter video"),
    "unknown action": ("unbekannte Aktion", "action inconnue", "azione sconosciuta", "acziun nunenconuschenta"),
    "no picture for the chosen highlights": ("kein Bild zu den gewählten Highlights", "pas d'image pour les moments choisis", "nessuna immagine per i momenti scelti",
                                             "nagin maletg tar ils highlights tschernids"),
    "Short 9:16": ("Kurz 9:16", "Court 9:16", "Corto 9:16", "Curt 9:16"),
    "Medium 16:9": ("Mittel 16:9", "Moyen 16:9", "Medio 16:9", "Mesaun 16:9"),
    "Choose a tour": ("Tour wählen", "Choisir une randonnée", "Scegli un'escursione", "Tscherner ina tura"),
    "Length (s)": ("Länge (s)", "Durée (s)", "Durata (s)", "Lunghezza (s)"),
    "Open video": ("Video öffnen", "Ouvrir la vidéo", "Apri il video", "Avrir il video"),
    "Close": ("Schliessen", "Fermer", "Chiudi", "Serrar"),
    "In the video": ("Im Video", "Dans la vidéo", "Nel video", "En il video"),
}
hx_register(_HX_WH)
_WH_PAGE_KEYS = sorted(set(_HX_WH))
WH_PAGE = WH_PAGE.replace("/*WHDE*/{}", json.dumps({k: DE.get(k, k) for k in _WH_PAGE_KEYS}, ensure_ascii=False).replace("</", "<\\/"), 1)


def wh_page():
    return render_page(WH_PAGE, "more")


# «Mehr» → «Unterwegs»: a row «🎬 Tour-Video»
WH_MORE_ROW = ('  <a class="mi" href="/wandern/video" id="m-tourvideo"><i>🎬</i><span><b data-i18n="Tour video">Tour video</b>'
               '<small data-i18n="Tour video: hiking highlights, cut to a short or medium video">Tour video: hiking highlights, cut to a short or medium video</small>'
               '</span><span class="ar">›</span></a>\n')
_wh_anchor = '  <a class="mi" href="/tools">'
WH_MORE_OK = 'id="m-tourvideo"' not in MORE_PAGE and MORE_PAGE.count(_wh_anchor) == 1
if WH_MORE_OK:
    MORE_PAGE = MORE_PAGE.replace(_wh_anchor, WH_MORE_ROW + _wh_anchor, 1)
MORE_DE.update({k: DE[k] for k in ("Tour video", "Tour video: hiking highlights, cut to a short or medium video")})
# 15.12.2026 (owner): «Tour-Video» is a row in «Werkzeuge & Gerät» after «Begehungstest» - its mark is in MORE_GROUPS of 639zzzb
# (before: added here to «Unterwegs»)


# the page of W1 (/wandern): «🎬 Tour-Video» at every finished tour
WH_WD_HOOKS = [("    ul.appendChild(li); });\n",
                '    li2.appendChild(UI.row({ic: "🎬", t: t("Tour video"), href: "/wandern/video?tour=" + encodeURIComponent(x.id)}));\n'
                "    ul.appendChild(li); });\n"),
               ('const L = () => LANG || "en";\n', 'Object.assign(I18N.de, {"Tour video": "Tour-Video"});\nconst L = () => LANG || "en";\n')]
WH_WD_HOOKED = False
if "WANDERN_PAGE" in globals() and all(WANDERN_PAGE.count(_a) == 1 for _a, _b in WH_WD_HOOKS) and "/wandern/video?tour=" not in WANDERN_PAGE:
    for _a, _b in WH_WD_HOOKS:
        WANDERN_PAGE = WANDERN_PAGE.replace(_a, _b, 1)
    WH_WD_HOOKED = True


# ---- Pi window: «🎬 Tour video» under «Mehr» ----------------------------------------------------------------------------------------
def _wh_tk_win(self):
    """the same choice as /wandern/video in the window: tour, format, length, overlay, highlights (on / off, order, length), cut"""
    top = tk.Toplevel(self.root); top.title("MoveEye – " + tr("Tour video")); top.configure(bg=C["panel"])
    tk.Label(top, text="🎬 " + tr("Tour video"), bg=C["panel"], fg=C["txt"], font=("DejaVu Sans", 13, "bold")).pack(anchor="w", padx=14, pady=(12, 2))
    S_ = {"tid": None, "sc": None, "tiles": []}
    st0 = wh_state()
    tours = st0["tours"]
    if not tours:
        tk.Label(top, text=tr("No tour yet. Start one with the mode «🥾 Hiking / tour» - at its end MoveEye proposes a video."), bg=C["panel"], fg=C["mut"],
                 wraplength=440, justify="left").pack(anchor="w", padx=14, pady=(0, 12))
        ttk.Button(top, text=tr("Close"), command=top.destroy).pack(pady=(0, 12))
        return top
    cb_t = ttk.Combobox(top, values=[x["label"] for x in tours], state="readonly", width=48)
    cb_t.current(0); cb_t.pack(anchor="w", padx=14)
    fr = tk.Frame(top, bg=C["panel"]); fr.pack(fill="x", padx=14, pady=(8, 0))
    v_fmt = tk.StringVar(fr, value="kurz")
    for k, n in (("kurz", "📱 " + tr("Short 9:16")), ("mittel", "🖥 " + tr("Medium 16:9"))):
        ttk.Radiobutton(fr, text=n, value=k, variable=v_fmt, command=lambda: (S_["sc"].update(format=v_fmt.get()), sync_len(), save())).pack(side="left", padx=(0, 10))
    lf = tk.Frame(top, bg=C["panel"]); lf.pack(fill="x", padx=14, pady=(6, 0))
    tk.Label(lf, text=tr("Length (s)"), bg=C["panel"], fg=C["txt"]).pack(side="left")
    v_len = tk.IntVar(lf, value=45)
    sc_len = tk.Scale(lf, from_=30, to=60, orient="horizontal", variable=v_len, bg=C["panel"], fg=C["txt"], highlightthickness=0, length=260,
                      command=lambda *_a: None)
    sc_len.pack(side="left", padx=8)
    sc_len.bind("<ButtonRelease-1>", lambda *_a: (S_["sc"]["laenge"].update({S_["sc"]["format"]: int(v_len.get())}), save()))
    of = tk.Frame(top, bg=C["panel"]); of.pack(fill="x", padx=14, pady=(6, 0))
    ovv = {}
    for k, n in (("karte", "Route / map"), ("hoehe", "Height profile"), ("zeit", "Time")):
        ovv[k] = tk.BooleanVar(of, value=True)
        ttk.Checkbutton(of, text=tr(n), variable=ovv[k], command=lambda k=k: (S_["sc"]["overlay"].update({k: ovv[k].get()}), save())).pack(side="left", padx=(0, 10))
    v_ton = tk.BooleanVar(of, value=True)
    ttk.Checkbutton(of, text=tr("Sound of the clips (no music)"), variable=v_ton, command=lambda: (S_["sc"].update(ton=v_ton.get()), save())).pack(side="left")
    lst = tk.Frame(top, bg=C["panel"]); lst.pack(fill="both", expand=True, padx=14, pady=(8, 0))
    bar = tk.Frame(top, bg=C["panel"]); bar.pack(fill="x", padx=14, pady=(8, 12))
    st_l = tk.Label(bar, text="", bg=C["panel"], fg=C["mut"], wraplength=300, justify="left")

    def sync_len():
        F = WH_FORMATS[S_["sc"]["format"]]
        sc_len.config(from_=F["min"], to=F["max"], resolution=5 if F["max"] <= 60 else 10)
        v_len.set(S_["sc"]["laenge"][S_["sc"]["format"]])

    def save():
        if S_["tid"] and S_["sc"]:
            wh_action({"action": "save", "tour": S_["tid"], "schnitt": S_["sc"]})
            rows()

    def move(i, d):
        it = S_["sc"]["items"]
        j = i + d
        if 0 <= j < len(it):
            it[i], it[j] = it[j], it[i]
            save()

    def rows():
        for w_ in list(lst.winfo_children() or []):
            w_.destroy()
        by = {x["id"]: x for x in S_["tiles"]}
        for i, it in enumerate((S_["sc"] or {}).get("items") or []):
            x = by.get(it["id"])
            if not x:
                continue
            r = tk.Frame(lst, bg=C["panel"]); r.pack(fill="x", pady=1)
            k = WH_KINDS.get(x["kind"], ("•", x["kind"], 0))
            v_on = tk.BooleanVar(r, value=bool(it["on"]))
            ttk.Checkbutton(r, variable=v_on, text="%s %s %s · ★ %d" % (x["hm"], k[0], tr(k[1]), x["points"]),
                            command=lambda it=it, v_on=v_on: (it.update(on=v_on.get()), save())).pack(side="left")
            ttk.Button(r, text="▲", width=3, command=lambda i=i: move(i, -1)).pack(side="right")
            ttk.Button(r, text="▼", width=3, command=lambda i=i: move(i, 1)).pack(side="right")
            cb = ttk.Combobox(r, values=[tr("Auto")] + ["%d s" % s for s in (3, 5, 8, 10, 15, 20)], state="readonly", width=6)
            opts = [None, 3, 5, 8, 10, 15, 20]
            cb.current(opts.index(int(it["len"])) if it["len"] is not None and int(it["len"]) in opts else 0)
            cb.bind("<<ComboboxSelected>>", lambda _e, it=it, cb=cb: (it.update(len=opts[int(cb.current() or 0)]), save()))
            cb.pack(side="right", padx=4)

    def pick(*_a):
        i = int(cb_t.current() or 0)
        S_["tid"] = tours[i]["id"]
        st = wh_state(S_["tid"])
        T = st["tour"] or {}
        S_["sc"], S_["tiles"] = T.get("schnitt"), T.get("tiles") or []
        if S_["sc"]:
            v_fmt.set(S_["sc"]["format"]); sync_len()
            for k in ovv:
                ovv[k].set(bool(S_["sc"]["overlay"].get(k)))
            v_ton.set(bool(S_["sc"].get("ton", True)))
        rows()
    cb_t.bind("<<ComboboxSelected>>", pick)

    def cut():
        ok, err = wh_action({"action": "render", "tour": S_["tid"], "schnitt": S_["sc"], "format": S_["sc"]["format"] if S_["sc"] else None})
        st_l.config(text="" if ok else "⚠ " + tr(err))

    def ana():
        ok, err = wh_action({"action": "analyse", "tour": S_["tid"]})
        st_l.config(text="" if ok else "⚠ " + tr(err))

    def openv():
        o = wh_out_dir(S_["tid"], False) if S_["tid"] else None
        p = os.path.join(o, "video_%s.mp4" % (S_["sc"] or {}).get("format", "kurz")) if o else ""
        if p and os.path.isfile(p):
            try:
                _whsp.Popen(["xdg-open", p], stdout=_whsp.DEVNULL, stderr=_whsp.DEVNULL)
            except OSError:
                pass
    ttk.Button(bar, text="🎬 " + tr("Make the video"), command=cut).pack(side="left")
    ttk.Button(bar, text="🔍 " + tr("Find highlights again"), command=ana).pack(side="left", padx=6)
    ttk.Button(bar, text="▶ " + tr("Open video"), command=openv).pack(side="left")
    st_l.pack(side="left", padx=8)

    def tick():
        try:
            if not top.winfo_exists():
                return
            j = WH_JOB
            if j["busy"]:
                st_l.config(text=("⏸ " + tr("waits: alarm") if j["wait_alarm"] else ("🔍 " + tr("Looking for highlights …") if j["phase"] == "analyse" else "🎬 " + tr("Cutting …")))
                            + " %d %%" % j["pct"])
            elif j["phase"] == "done" and j["tour"] == S_["tid"]:
                st_l.config(text="✓ " + tr("Cut finished"))
            elif j["phase"] == "error" and j["tour"] == S_["tid"]:
                st_l.config(text="⚠ " + j["err"])
            top.after(1500, tick)
        except Exception:                                  # noqa: BLE001
            pass
    pick(); tick()
    return top


App._wh_win = _wh_tk_win
_wh_tk_more_base = App._tk_more_bar


def _wh_tk_more_bar(self, parent):
    f = _wh_tk_more_base(self, parent)
    row = max([int(x.grid_info().get("row", 0)) for x in f.grid_slaves()] + [-1]) + 1
    self._fbtn(f, "🎬 " + tr("Tour video"), self._wh_win).grid(row=row, column=0, sticky="ew", padx=(0, 6), pady=(0, 6))
    return f


# wraps: App._tk_more_bar (572)
App._tk_more_bar = _wh_tk_more_bar


# ---- manual: section «Aufnahmen» (5 languages) ----------------------------------------------------------------------------------------
HELP_WH = {
    "de": '<p id="wh-help"><b>🎬 Tour-Video (Modus «🥾 Wandern / Tour»):</b> Am Ende einer Tour sucht MoveEye die Highlights – Weitblick '
          '(Horizont mit Himmel darüber), Sonnenauf- und -untergang, Gipfel und Pause am Gipfel (aus Spur und Höhe), von Hand markierte '
          'Momente (Knopf, Klatschen, QR-Karte, Handy), Lachen und Jubeln (Ton), Wasser und schnelle Bewegung – bewertet sie mit Punkten, '
          'schneidet einen Vorschlag und meldet per Push «Video fertig». Unter <i>Mehr → 🎬 Tour-Video</i> (oder im Fenster unter «Mehr») '
          'wählst du die Highlights als Kacheln (an / aus, Reihenfolge ◀ ▶, Länge), das Format – <i>kurz</i> 30–60 s im Hochformat 9:16 '
          '(der Ausschnitt folgt dem Geschehen) oder <i>mittel</i> 2–3 Min. im Querformat 16:9 – und die Einblendungen Route, Höhenprofil '
          'und Zeit; dann «Video erstellen». Den Einstieg bildet ein Stück Zeitraffer der ganzen Tour, die Übergänge sind schlichte '
          'Abblenden, keine Musik. Geschnitten wird mit ffmpeg im Hintergrund; bei einem Alarm hält der Schnitt an und läuft danach weiter. '
          'Tiere sind keine Highlights.</p>',
    "en": '<p id="wh-help"><b>🎬 Tour video (mode «🥾 Hiking / tour»):</b> at the end of a tour MoveEye looks for the highlights – wide views '
          '(a horizon with sky above), sunrise and sunset, summits and a break at the summit (from the track and the height), moments '
          'marked by hand (button, clapping, QR card, phone), laughing and cheering (sound), water and fast movement – gives them points, '
          'cuts a proposal and sends the push «Video ready». Under <i>More → 🎬 Tour video</i> (or in the window under «More») you choose the '
          'highlights as tiles (on / off, order ◀ ▶, length), the format – <i>short</i> 30–60 s upright 9:16 (the crop follows what happens) '
          'or <i>medium</i> 2–3 min landscape 16:9 – and the overlays route, height profile and time; then «Make the video». It starts with a '
          'piece of time-lapse of the whole tour, the transitions are plain fades, no music. ffmpeg cuts in the background; during an alarm '
          'the cut waits and goes on afterwards. Animals are not highlights.</p>',
    "fr": '<p id="wh-help"><b>🎬 Vidéo de la randonnée (mode « 🥾 Randonnée / tour ») :</b> à la fin d\'une randonnée, MoveEye cherche les '
          'moments forts – vues dégagées (horizon avec ciel), lever et coucher du soleil, sommets et pause au sommet (d\'après la trace et '
          'l\'altitude), moments marqués à la main (bouton, claquement, carte QR, téléphone), rires et acclamations (son), eau et mouvement '
          'rapide – les note avec des points, monte une proposition et envoie la notification « Vidéo prête ». Sous <i>Plus → 🎬 Vidéo de la '
          'randonnée</i> (ou dans la fenêtre sous « Plus »), tu choisis les moments en tuiles (oui / non, ordre ◀ ▶, durée), le format – '
          '<i>court</i> 30–60 s en 9:16 (le cadrage suit l\'action) ou <i>moyen</i> 2–3 min en 16:9 – et les incrustations itinéraire, '
          'profil d\'altitude et heure ; puis « Créer la vidéo ». Début en accéléré, fondus simples, pas de musique. Le montage se fait '
          'avec ffmpeg en arrière-plan et attend pendant une alarme. Les animaux ne sont pas des moments forts.</p>',
    "it": '<p id="wh-help"><b>🎬 Video dell\'escursione (modalità «🥾 Escursione / tour»):</b> alla fine di un\'escursione MoveEye cerca i '
          'momenti migliori – viste ampie (orizzonte con cielo), alba e tramonto, vette e pausa in vetta (dalla traccia e dall\'altitudine), '
          'momenti segnati a mano (pulsante, battito di mani, carta QR, telefono), risate ed esultanza (audio), acqua e movimento veloce – li '
          'valuta con punti, monta una proposta e invia la notifica «Video pronto». In <i>Altro → 🎬 Video dell\'escursione</i> (o nella '
          'finestra sotto «Altro») scegli i momenti come riquadri (sì / no, ordine ◀ ▶, durata), il formato – <i>corto</i> 30–60 s in 9:16 '
          '(il ritaglio segue l\'azione) o <i>medio</i> 2–3 min in 16:9 – e le sovrimpressioni percorso, profilo altimetrico e ora; poi «Rifai '
          'il montaggio». Inizio in timelapse, dissolvenze semplici, nessuna musica. Il montaggio avviene con ffmpeg in sottofondo e attende '
          'durante un allarme. Gli animali non sono momenti migliori.</p>',
    "rm": '<p id="wh-help"><b>🎬 Video da la tura (modus «🥾 Viandar / tura»):</b> a la fin d\'ina tura tschertga MoveEye ils highlights – '
          'vistas lontanas (orizont cun tschiel), levada e rendida dal sulegl, pizs e pausa sin il piz (da la fastiz e da l\'autezza), '
          'muments marcads a maun (buttun, batter las mauns, carta QR, telefonin), rir e giubilar (tun), aua e moviment svelt – als '
          'valitescha cun puncts, taglia ina proposta e trametta il push «Video pront». Sut <i>Dapli → 🎬 Video da la tura</i> (u en la '
          'fanestra sut «Dapli») tschernas ils highlights sco plattinas (en / ora, successiun ◀ ▶, lunghezza), il format – <i>curt</i> 30–60 s '
          'en 9:16 (il retagl suonda l\'acziun) u <i>mesaun</i> 2–3 min en 16:9 – e las inserziuns ruta, profil d\'autezza e temp; lura «Crear il video». Cumenzament en accelerà, sfundraziuns simplas, nagina musica. Taglià vegn cun ffmpeg en il fund e spetga '
          'durant in alarm. Animals n\'èn nagins highlights.</p>',
}


def _help_wh(doc, lang):
    i = doc.find('<section id="rec"')
    if i < 0 or 'id="wh-help"' in doc:
        return doc
    j = doc.find("</section>", i)
    return doc[:j] + HELP_WH[lang] + doc[j:] if j >= 0 else doc


_hp_en_wh = HELP_PAGE.find('<div lang="en">')
if _hp_en_wh > 0:
    HELP_PAGE = _help_wh(HELP_PAGE[:_hp_en_wh], "de") + _help_wh(HELP_PAGE[_hp_en_wh:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_wh(HELP_X[_L], _L)


# ---- self-test (no ffmpeg; werkzeuge/wandern_highlights_test.py renders real videos) ------------------------------------------
def wandern_highlights_selftest():
    # 1. picture features: sky + horizon = wide view, orange sky = sunset, blue lively lower part = water, a grey wall = nothing
    rng = np.random.default_rng(3)
    img = np.zeros((90, 160, 3), np.uint8)
    img[:40] = (235, 190, 150)                             # blue sky (BGR)
    img[40:] = np.clip(rng.normal(90, 45, (50, 160, 3)), 0, 255).astype(np.uint8)
    f = wh_frame_feats(img)
    assert f["view"] >= WH_MIN_S["view"] and 0.35 < f["sky"] < 0.55, f
    sun = img.copy(); sun[:40] = (40, 110, 240)
    assert wh_frame_feats(sun)["warm"] >= 0.5, wh_frame_feats(sun)
    wall = np.full((90, 160, 3), 120, np.uint8)
    fw = wh_frame_feats(wall)
    assert fw["view"] < 0.2 and fw["warm"] == 0 and fw["water"] == 0, fw
    wat = img.copy(); wat[55:] = np.clip(np.stack([rng.normal(200, 30, (35, 160)), rng.normal(150, 25, (35, 160)), rng.normal(40, 15, (35, 160))], 2), 0, 255).astype(np.uint8)
    assert wh_frame_feats(wat)["water"] >= WH_MIN_S["water"], wh_frame_feats(wat)
    # 2. track: up 600 m, 10 min break at the top, down, a fast stretch
    t0 = 1_780_000_000.0
    spur = []
    for i in range(0, 241):
        t_ = t0 + i * 30
        alt = 1200 + 600 * min(i, 100) / 100 if i <= 120 else 1800 - 600 * (i - 120) / 120
        la = 46.5 + (min(i, 100) if i <= 120 else 100 - (i - 120) * 0.8) * 0.0002
        lo = 8.0 + i * 0.0001 * (0 if 100 <= i <= 120 else 1)
        spur.append((t_, la, lo, alt))
    for i in range(10):                                    # fast stretch: 30 s at ~5 m/s
        spur.append((t0 + 7300 + i * 3, 46.6 + i * 0.000135, 8.1, 1300.0))
    spur.sort()
    ev = wh_track_events(spur)
    kinds = {e[1] for e in ev}
    assert {"summit", "summit_pause", "fast"} <= kinds, ev
    sm = next(e for e in ev if e[1] == "summit")
    assert wh_live_summit(spur, t0 + 3500) and not wh_live_summit(spur, t0 + 1500) and not wh_live_summit(spur, t0 + 5000)
    assert abs(sm[3]["alt"] - 1800) < 5 and t0 + 2900 <= sm[0] <= t0 + 3700, sm
    # 3. sound: laughing (bursts 5 times a second) is found, a steady hum is not
    r = 8000
    tt = np.arange(r * 6) / r
    a = 0.003 * rng.normal(0, 1, len(tt)).astype(np.float32)
    ha = (tt >= 2) & (tt < 4)
    a[ha] += (0.4 * np.sin(2 * np.pi * 300 * tt[ha]) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 5 * tt[ha])))).astype(np.float32)
    le = wh_laugh_events(a)
    assert le and 1.5 <= le[0][0] <= 2.5 and le[0][2] >= WH_MIN_S["laugh"], le
    hum = (0.2 * np.sin(2 * np.pi * 100 * tt)).astype(np.float32)
    assert not wh_laugh_events(hum), wh_laugh_events(hum)
    # 4. combine + plan: the strongest first, neighbours become tags; the plan has exactly the chosen length
    sig = [{"t": 100.0, "kind": "view", "s": 0.6, "cam": "pi:0"}, {"t": 120.0, "kind": "sunset", "s": 0.9, "cam": "pi:0"},
           {"t": 500.0, "kind": "mark", "s": 1.0, "cam": ""}, {"t": 900.0, "kind": "water", "s": 0.5, "cam": "pi:0"}]
    long_ = [{"t": 5000.0 + i * 60, "kind": "sunset", "s": 0.5 + 0.01 * i, "cam": "kopf"} for i in range(35)]
    assert len(wh_runs(long_)) == 3 and len(wh_combine(long_)) == 3, wh_runs(long_)
    hl = wh_combine(sig)
    assert [h["kind"] for h in hl] == ["sunset", "mark", "water"] and hl[0]["tags"] == ["sunset", "view"], hl
    tour = {"videos": [{"typ": "zeitraffer", "cam": "pi:0", "path": "/x/tl.mp4", "rel": "tl.mp4", "von": 0.0, "bis": 1000.0, "dur": 40.0, "w": 1920, "h": 1080},
                       {"typ": "clip", "cam": "pi:0", "path": "/x/c1.mp4", "rel": "c1.mp4", "von": 90.0, "bis": 150.0, "dur": 60.0, "w": 1920, "h": 1080},
                       {"typ": "clip", "cam": "pi:0", "path": "/x/c2.mp4", "rel": "c2.mp4", "von": 490.0, "bis": 510.0, "dur": 20.0, "w": 1280, "h": 720}],
            "spur": [], "marks": [], "end": 1000.0}
    sc = wh_default_schnitt(hl)
    for fmt, ln in (("kurz", 30), ("kurz", 60), ("mittel", 120), ("mittel", 180)):
        sc["laenge"][fmt] = ln
        p = wh_plan(tour, hl, sc, fmt)
        assert abs(p["total"] - ln) < 0.05 and p["segs"][0]["kind"] == "intro" and (p["w"], p["h"]) == (WH_FORMATS[fmt]["w"], WH_FORMATS[fmt]["h"]), (fmt, ln, p)
    sc2 = wh_schnitt_clean({"format": "kurz", "laenge": {"kurz": 999}, "items": [{"id": hl[1]["id"], "on": True, "len": 5}, {"id": hl[0]["id"], "on": False},
                                                                                {"id": "hxx", "on": True}]}, hl)
    assert sc2["laenge"]["kurz"] == 60 and [x["id"] for x in sc2["items"]][:2] == [hl[1]["id"], hl[0]["id"]] and len(sc2["items"]) == 3, sc2
    p2 = wh_plan(tour, hl, sc2, "kurz")
    assert [s["id"] for s in p2["segs"] if s["kind"] == "hl"] == [hl[1]["id"]] and abs(p2["segs"][1]["dur"] - 5) < 0.05, p2
    # 5. overlay picture: size, transparent where nothing is drawn
    ov = wh_overlay(1080, 1920, spur, t0 + 3000, {"karte": True, "hoehe": True, "zeit": True}, {})
    assert ov.shape == (1920, 1080, 4) and ov[960, 540, 3] == 0 and ov[:, :, 3].max() == 255, ov.shape
    # 6. texts, manual, page, rights, «Mehr»
    assert all(len(v) == 4 and all(v) and "ß" not in v[0] for v in _HX_WH.values())
    assert all(TRX[L].get(WH_KINDS[k][1]) for L in ("fr", "it", "rm") for k in WH_KINDS)
    assert HELP_PAGE.count('id="wh-help"') == 2 and all('id="wh-help"' in HELP_X.get(L, 'id="wh-help"') for L in ("fr", "it", "rm"))
    assert "/*WHDE*/" not in WH_PAGE and "innerHTML" not in WH_PAGE and "https://" not in WH_PAGE
    assert role_allows("family", "/wandern/video", "GET", {}) or "rec" not in ROLE_PERMS.get("family", ())
    assert not role_allows("kid", "/api/wandern/video", "POST", {"action": "render"}) or "rec" in ROLE_PERMS.get("kid", ())
    assert WH_MORE_OK and 'id="m-tourvideo"' in MORE_PAGE
    assert "WANDERN_PAGE" not in globals() or "/wandern/video?tour=" in WANDERN_PAGE, "link on the page of W1"
    assert "WANDERN_BEI_ENDE" not in globals() or (_wh_on_end in WANDERN_BEI_ENDE and wh_live_bild in WANDERN_BEI_BILD), "hooks of W1"
    assert WH_MEDIA.fullmatch("vorschau/h0123456789.jpg") and WH_MEDIA.fullmatch("video_kurz.mp4")
    for bad in ("../x.mp4", "highlights.json", "vorschau/../schnitt.json", "video_x.mp4", "plan_kurz.json"):
        assert not WH_MEDIA.fullmatch(bad), bad
    wh_live_bild("kopf", 1e9, img)                         # without W1 (no wandern_ereignis): no error
    assert "animal" not in " ".join(WH_KINDS) and "music" not in " ".join(WH_KINDS)
    return "features, track, sound, combine, plan 30/60/120/180 s, overlay, texts, rights"


SELFTEST_EXTRA.append(("Tour video: highlights and cut (639zzzzzzx)", wandern_highlights_selftest))
'''
zd_exec(WH_PY, "639zzzzzzx_wandern_highlights.py")
