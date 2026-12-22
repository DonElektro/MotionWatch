#@ MoveEye – Teil 180: Tierarten, Alarm-Rückblick, KI-Rechenhilfe, KI-Prüfung, Tunnel, AIDetector. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: alle (Kern)
#@ Einstieg: AIDetector (detect), species_for(), tunnel_start(), TUNS / tunnel_line() (zwei Linien), sim_switch() (einzige Stelle, die den Simulator
#@   wechselt), sim_key(), helper_server_start()
#@ Überschreibt: –
#@ Startet: –
#@ Tests: kopf_selftest, werkzeuge/sim_linien_test.py
#@ Entscheide: zwei Simulator-Linien mit eigenem Code, nur eine benutzt, MoveEye wechselt nie von selbst (Besitzer 22.12.2026)
# ----------------------------------------------------------------------------
# Animal species: a second AI model (image classifier, ONNX) looks at the animals the first AI finds (COCO only knows
#   "dog", "cat", "bear" ... - a fox is often a "dog"). Files: <data>/models/species/<name>.onnx and <name>.txt with one
#   label per line in the order of the model's outputs, optionally "english;Deutsch" (e.g. "red fox;Fuchs").
# ----------------------------------------------------------------------------
SPECIES = {"net": None, "model": "", "labels": set(), "names": [], "msg": "off", "cache": [], "busy": False, "t": 0.0, "last": None}


def species_dir():
    return os.path.join(DATA_DIR, "models", "species")


def species_models():
    try:
        return sorted(f for f in os.listdir(species_dir()) if f.lower().endswith(".onnx") and REC_NAME_RE.match(f))[:20]
    except OSError:
        return []


def species_load():
    m = str(CFG["species_model"] or "")
    if SPECIES["model"] == m and (SPECIES["net"] is not None or not m):
        return SPECIES["net"]
    SPECIES.update(net=None, model=m, names=[], cache=[])
    if not m:
        SPECIES["msg"] = "no model chosen"; return None
    path = os.path.join(species_dir(), m)
    try:
        net = cv2.dnn.readNetFromONNX(path)
        with open(os.path.splitext(path)[0] + ".txt", encoding="utf-8") as f:
            rows = [ln.strip() for ln in f if ln.strip()]
    except (cv2.error, OSError) as e:
        SPECIES["msg"] = f"load error: {e}"[:120]; log_event("ai", f"Animal species model: {SPECIES['msg']}"); return None
    names = []
    for r in rows:
        en, _, de = r.partition(";")
        en = en.strip()[:40]; names.append(en)
        if de.strip():
            DE.setdefault(en, de.strip()[:40])
    SPECIES.update(net=net, names=names, labels=set(names), msg=f"ready · {len(names)} species")
    log_event("ai", f"Animal species model {m} loaded ({len(names)} species)")
    return net


def species_classify(crop):
    """(label, certainty) for one picture of an animal, or None."""
    net = species_load()
    if net is None or crop is None or crop.size == 0:
        return None
    n = int(CFG["species_size"]); img = cv2.cvtColor(cv2.resize(crop, (n, n), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
    mode = CFG["species_norm"]
    if mode == "imagenet":
        img = (img - np.array([0.485, 0.456, 0.406], np.float32)) / np.array([0.229, 0.224, 0.225], np.float32)
    elif mode == "-11":
        img = img * 2.0 - 1.0
    net.setInput(img.transpose(2, 0, 1)[None])
    out = net.forward().reshape(-1).astype(np.float64)
    if out.size != len(SPECIES["names"]):
        SPECIES["msg"] = f"the label file has {len(SPECIES['names'])} lines, the model {out.size} outputs"; return None
    if out.min() < 0 or abs(out.sum() - 1.0) > 0.01:          # raw scores -> probabilities
        e = np.exp(out - out.max()); out = e / e.sum()
    i = int(out.argmax())
    return SPECIES["names"][i], float(out[i])


def species_update(objs, frame, pw, ph, t0):
    """Called by the camera loop: the biggest animal is classified in the background (at most every 2 s)."""
    SPECIES["cache"] = [c for c in SPECIES["cache"] if t0 - c[3] < 6]
    if not CFG["species_on"] or not CFG["species_model"] or SPECIES["busy"] or t0 - SPECIES["t"] < 2.0:
        return
    an = [o for o in objs if COCO_LABELS.get(o[5]) in ANIMALS]
    if not an:
        return
    o = max(an, key=lambda b: b[2] * b[3]); H, W = frame.shape[:2]; sx, sy = W / float(pw), H / float(ph)
    x, y, w, h = o[0] * sx, o[1] * sy, o[2] * sx, o[3] * sy
    m = 0.15
    crop = frame[max(0, int(y - h * m)):min(H, int(y + h * (1 + m))), max(0, int(x - w * m)):min(W, int(x + w * (1 + m)))].copy()
    SPECIES["busy"] = True; SPECIES["t"] = t0

    def run():
        try:
            r = species_classify(crop)
            if r and r[1] >= float(CFG["species_conf"]):
                SPECIES["cache"].append((o[:4], r[0], r[1], time.time()))
                if not SPECIES["last"] or SPECIES["last"][0] != r[0] or time.time() - SPECIES["last"][2] > 60:
                    log_event("ai", f"Animal species: {r[0]} {int(r[1] * 100)} % (first AI: {COCO_LABELS.get(o[5])})")
                SPECIES["last"] = (r[0], r[1], time.time())
        except Exception as e:
            SPECIES["msg"] = f"error: {e}"[:120]
        finally:
            SPECIES["busy"] = False
    threading.Thread(target=run, daemon=True, name="species").start()


def species_for(box):
    """The species found for a box of the first AI (overlap), or None."""
    best = None
    for b, lab, conf, _t in SPECIES["cache"]:
        if iou(box, b) > 0.3 and (best is None or conf > best[1]):
            best = (lab, conf)
    return best


def species_install(url):
    """Download a model (.onnx, its labels .txt next to it - or a .zip with both) into the species folder."""
    if not (isinstance(url, str) and re.match(r"^https://[^\s]{4,400}$", url)):
        return False, "address must start with https://"
    os.makedirs(species_dir(), exist_ok=True)
    name = re.sub(r"[^A-Za-z0-9_.\-]", "_", url.rsplit("/", 1)[-1].split("?")[0])[:80] or "model.onnx"

    def get(u, dst, limit=400 * 1024 * 1024):
        req = urllib.request.Request(u, headers={"User-Agent": "MotionWatch/" + APP_VERSION})
        with urllib.request.urlopen(req, timeout=60) as r, open(dst + ".part", "wb") as f:
            n = 0
            for chunk in iter(lambda: r.read(1 << 20), b""):
                n += len(chunk)
                if n > limit:
                    raise ValueError("file too big")
                f.write(chunk)
        os.replace(dst + ".part", dst)
    try:
        if name.lower().endswith(".zip"):
            tmp = os.path.join(species_dir(), name); get(url, tmp)
            with zipfile.ZipFile(tmp) as z:
                for zi in z.infolist():
                    bn = os.path.basename(zi.filename)
                    if bn.lower().endswith((".onnx", ".txt")) and REC_NAME_RE.match(bn):
                        with z.open(zi) as src, open(os.path.join(species_dir(), bn), "wb") as dst:
                            shutil.copyfileobj(src, dst)
            os.remove(tmp)
        elif name.lower().endswith(".onnx"):
            get(url, os.path.join(species_dir(), name))
            try:
                get(url[:url.lower().rfind(".onnx")] + ".txt", os.path.join(species_dir(), name[:-5] + ".txt"), 2 * 1024 * 1024)
            except Exception:
                pass
        else:
            return False, "the address must end with .onnx or .zip"
    except Exception as e:
        return False, _short_net_err(e) if "_short_net_err" in globals() else str(e)[:120]
    ms = species_models()
    if ms and not CFG["species_model"]:
        CFG["species_model"] = ms[0]; save_settings()
    log_event("ai", f"Animal species model installed from {url[:80]}")
    return True, ""


# ---- Alarm-Rückblick (2.95.53): about twice a second, while somebody / an animal is in the picture, where the head looked and
# where in the picture each one was. Round an alarm (15 s before, 20 s after) this is kept as a track - the 3D simulator plays
# it back (Simulator → Alarm-Rückblick). Small: a few kB per alarm, the last 30 are kept. ----
TRACKLOG = deque(maxlen=400)
ALARM_TRACKS = deque(maxlen=30)
_ATR = {"open": None, "t": 0.0, "loaded": False}


def _atr_file():
    return os.path.join(DATA_DIR, "alarm_tracks.json")


def alarm_tracks_load():
    if _ATR["loaded"]:
        return
    _ATR["loaded"] = True
    try:
        with open(_atr_file()) as f:
            for t in json.load(f)[-30:]:
                if isinstance(t, dict) and isinstance(t.get("samples"), list):
                    ALARM_TRACKS.append(t)
    except (OSError, ValueError) as _qe:
        log_quiet("alarm.tracks_load", _qe, gone_ok=True)


def _atr_save():
    try:
        tmp = _atr_file() + ".tmp"
        with open(tmp, "w") as f:
            json.dump(list(ALARM_TRACKS), f)
        os.replace(tmp, _atr_file())
    except OSError as _qe:
        log_quiet("alarm.tracks_save", _qe)


def alarm_track_sample(persons, animals, pw, ph):
    """from the detection loop: persons = tracks (t.box), animals = AI objects (x, y, w, h, conf, cls)"""
    now = time.time()
    if now - _ATR["t"] < 0.45 or (not persons and not animals):
        return
    _ATR["t"] = now
    hp, ht = servo_half("pan"), servo_half("tilt")
    objs = []
    for t in persons[:6]:
        x, y, w, h = t.box[:4]
        objs.append({"k": "person", "x": round((x + w / 2.0) / pw, 3), "y": round((y + h / 2.0) / ph, 3), "h": round(h / ph, 3)})
    for o in animals[:4]:
        x, y, w, h = o[:4]
        objs.append({"k": COCO_LABELS.get(o[5], "animal"), "x": round((x + w / 2.0) / pw, 3), "y": round((y + h / 2.0) / ph, 3), "h": round(h / ph, 3)})
    smp = {"t": round(now, 2), "pan": round((CFG["pan"] - 50) / 50 * hp, 1), "tilt": round((CFG["tilt"] - 50) / 50 * ht, 1), "objs": objs}
    TRACKLOG.append(smp)
    o_ = _ATR["open"]
    if o_ is not None:
        if now < o_["until"]:
            o_["samples"].append(smp)
        else:
            _ATR["open"] = None
            _atr_save()


def alarm_track_begin(kind, stamp, snap=None):
    """an alarm: keep the last 15 s and the next 20 s"""
    alarm_tracks_load()
    now = time.time()
    if _ATR["open"] is not None and now < _ATR["open"]["until"]:
        _ATR["open"]["until"] = now + 20.0
        return
    tr_ = {"id": stamp, "t": now, "kind": kind, "snap": os.path.basename(snap) if snap else "", "sim": bool(CFG.get("sim_on")),
           "samples": [s_ for s_ in TRACKLOG if now - s_["t"] <= 15.0], "until": now + 20.0}
    ALARM_TRACKS.append(tr_)
    _ATR["open"] = tr_


def alarm_tracks_list():
    alarm_tracks_load()
    out = []
    for t in list(ALARM_TRACKS)[::-1]:
        sm = t.get("samples") or []
        out.append({"id": t["id"], "t": t["t"], "kind": t.get("kind", "person"), "n": len(sm), "sec": round(sm[-1]["t"] - sm[0]["t"], 1) if len(sm) > 1 else 0,
                    "sim": t.get("sim", False)})
    return out


# ---- AI helper (2.95.53): a PC in the same network does the AI for the Pi. The simulator starts MoveEye on the PC with
# --helper; the Pi finds it through the simulator (address + pairing code) or by hand. The Pi sends a small picture, the PC
# answers with the boxes. No answer -> the Pi does it itself again. Only pictures go to the PC, nothing is stored there. ----
HELPER_PORT = 5057
HELPER = {"url": "", "code": "", "src": "", "ok": False, "ms": 0, "rtt": 0, "n": 0, "fails": 0, "next_try": 0.0, "msg": "",
          "busy": False, "res": None, "res_t": 0.0, "name": "", "last_ok": 0.0, "served": 0, "serve_ms": 0, "serve_from": ""}
HELPER_LOCK = threading.Lock()


def helper_target():
    if CFG.get("helper_url"):
        return CFG["helper_url"].rstrip("/"), CFG.get("helper_code") or "", "manual"
    if HELPER.get("auto_url"):
        return HELPER["auto_url"], HELPER.get("auto_code") or "", "simulator"
    return "", "", ""


def helper_ready():
    if not CFG.get("helper_use") or DEMO["on"]:
        return False
    u, _c, _s = helper_target()
    return bool(u) and HELPER["ok"]


def _helper_post(url, code, jpg, conf, oconf, timeout=2.5):
    rq = urllib.request.Request(url + f"/helper/detect?conf={conf:.2f}&oconf={oconf:.2f}", data=jpg, method="POST",
                                headers={"Content-Type": "image/jpeg", "X-Helper-Code": code, "User-Agent": "MotionWatch"})
    with _SIM_OPENER.open(rq, timeout=timeout) as r:
        return json.loads(r.read(200000))


def helper_detect(frame):
    """send the picture in the background, return the newest answer (boxes in the coordinates of this picture)"""
    u, code, _src = helper_target()
    if not u:
        return None
    if not HELPER["busy"]:
        h, w = frame.shape[:2]
        sc = min(1.0, 640.0 / max(1, w))
        small = cv2.resize(frame, (int(w * sc), int(h * sc))) if sc < 1.0 else frame
        ok, buf = cv2.imencode(".jpg", small, [cv2.IMWRITE_JPEG_QUALITY, 80])
        jpg_h, jpg_w = small.shape[:2]
        if ok:
            HELPER["busy"] = True

            def work(jpg=buf.tobytes(), sc=sc, u=u, code=code):
                t0 = time.time()
                try:
                    # Code-Prüfung M3: «Person?» (232) also with the PC helper - with the standard model (SSD, the score is the
                    # same on both sides) the helper is asked with the low person threshold WEAK_AI_MIN and the boxes are split
                    # here exactly like AIDetector.detect does it; another model: as before, without weak boxes
                    need = float(CFG["ai_conf"])
                    ssd = str(HELPER.get("model") or "") == "SSD MobileNet V2"
                    ask = min(need, WEAK_AI_MIN) if ssd else need
                    d = _helper_post(u, code, jpg, ask, float(CFG["object_conf"]))
                    if not d.get("ok"):
                        raise ValueError(str(d.get("error") or "no answer"))
                    k = 1.0 / sc
                    boxes = [(int(b[0] * k), int(b[1] * k), int(b[2] * k), int(b[3] * k), float(b[4])) for b in d.get("boxes", [])]
                    objs = [(int(b[0] * k), int(b[1] * k), int(b[2] * k), int(b[3] * k), float(b[4]), int(b[5])) for b in d.get("objects", [])]
                    weak_ok = ssd and str(d.get("model") or "SSD MobileNet V2") == "SSD MobileNet V2"
                    weak = [b for b in boxes if b[4] < need] if weak_ok else []
                    boxes = [b for b in boxes if b[4] >= need]
                    if d.get("model") and str(d.get("model")) != str(HELPER.get("model") or ""):
                        HELPER["model"] = str(d["model"])[:40]     # the helper changed its model: from the next picture
                    HELPER.update(res=(boxes, objs), res_t=time.time(), ms=int(d.get("ms") or 0), rtt=int((time.time() - t0) * 1000),
                                  n=HELPER["n"] + 1, fails=0, last_ok=time.time(), msg="", res_weak=weak, res_weak_ok=weak_ok,
                                  res_size=(int(round(jpg_w / sc)), int(round(jpg_h / sc))))
                except Exception as e:
                    HELPER["fails"] += 1; HELPER["msg"] = str(e)[:80]
                    if HELPER["fails"] >= 3:
                        HELPER.update(ok=False, next_try=time.time() + 30, res=None)
                        log_event("ai", "AI helper not reachable - the Pi does the AI itself again")
                finally:
                    HELPER["busy"] = False
            threading.Thread(target=work, daemon=True, name="aihelper").start()
    if HELPER["res"] is not None and time.time() - HELPER["res_t"] < 3.0:
        return HELPER["res"]
    return None if time.time() - HELPER["last_ok"] > 3.0 else HELPER["res"]


def helper_tick():
    """every 10 s: find the helper through the simulator, check it (hello) - from the health thread"""
    if DEMO["on"]:
        return
    # zwei Linien (22.12.2026): the simulator gone - no way back to another address by itself any more, only reported (sim_gone_tick)
    for L_ in TUNS.values():
        _tun_sweep(L_)
    sim_pick_route()                               # 5.18.0 (639zzzzzzzzzzzzzh): the way (direct / tunnel) of the same simulator by itself
    _tun_reclaim()
    sim_gone_tick()                                # 639zzzzzzzzzzzzzh: the simulator in use does not answer -> log + strip on the page
    if CFG.get("sim_on") and not CFG.get("helper_url"):
        hi = None
        if not HELPER["ok"] or time.time() - HELPER.get("info_t", 0) > 60:
            try:
                hi = json.loads(_sim_get("/info", 3.0)[0]).get("helper"); HELPER["info_t"] = time.time()
            except Exception:
                hi = None
        if isinstance(hi, dict) and hi.get("port"):
            host = re.sub(r"^https?://", "", sim_base()).split("/")[0].rsplit(":", 1)[0]
            port = int(hi["port"])
            if sim_base().startswith("http://127.0.0.1:18765"):
                port = 15057                                # 2.95.54: the simulator came through the tunnel - the helper too
            HELPER["auto_url"] = f"http://{host}:{port}"; HELPER["auto_code"] = str(hi.get("code") or "")
    u, code, src = helper_target()
    HELPER["src"] = src
    if not u or not CFG.get("helper_use"):
        if HELPER["ok"]:
            HELPER["ok"] = False
        return
    if HELPER["ok"] and time.time() - HELPER["last_ok"] < 20:
        return
    if time.time() < HELPER["next_try"]:
        return
    try:
        with _SIM_OPENER.open(urllib.request.Request(u + "/helper/hello", headers={"X-Helper-Code": code, "User-Agent": "MotionWatch"}), timeout=3) as r:
            d = json.loads(r.read(20000))
        if not d.get("helper"):
            raise ValueError("not a MoveEye helper")
        if not d.get("paired"):
            raise ValueError("pairing code wrong")
        if not d.get("model"):
            raise ValueError("the PC is still loading its AI model")
        was = HELPER["ok"]
        HELPER.update(ok=True, fails=0, msg="", name=str(d.get("name") or "")[:40], last_ok=time.time(), gpu=str(d.get("accel") or ""),
                      model=str(d.get("model_name") or "")[:40])
        if not was:
            log_event("ai", f"AI helper found: {HELPER['name']} ({u}) - the PC does the AI now")
    except Exception as e:
        HELPER.update(ok=False, msg=str(e)[:80], next_try=time.time() + 20)


def helper_state():
    u, code, src = helper_target()
    return {"use": bool(CFG.get("helper_use")), "url": u, "src": src, "ok": HELPER["ok"], "name": HELPER["name"], "ms": HELPER["ms"],
            "rtt": HELPER["rtt"], "n": HELPER["n"], "msg": HELPER["msg"], "manual_url": CFG.get("helper_url") or "",
            "serve": bool(CFG.get("helper_serve")), "my_code": CFG.get("helper_my_code") if CFG.get("helper_serve") else "",
            "served": HELPER["served"], "serve_ms": HELPER["serve_ms"], "serve_from": HELPER["serve_from"], "accel": HELPER.get("gpu", ""),
            "model": HELPER.get("model", ""), "serve_model": helper_model_name() if CFG.get("helper_serve") else ""}


# ---- KI-Prüfung mit Simulator-Bildern (2.95.53): the 3D simulator makes pictures with a person or an animal (day, dusk,
# night with infrared, rain, fog; near and far) and knows where it is. MoveEye runs its AI (or the PC helper) on each and
# counts what it found, what it missed and false persons. The pictures can be downloaded as training pictures (ZIP). ----
DSET = {"busy": False, "msg": "", "pct": 0, "res": [], "sum": None, "imgs": {}, "t": 0.0}
DSET_ANIMALS = {"bird", "cat", "dog", "horse", "sheep", "cow", "elephant", "bear", "zebra", "giraffe", "animal"}


def _iou(a, b):
    ax, ay, aw, ah = a; bx, by, bw, bh = b
    ix = max(0.0, min(ax + aw, bx + bw) - max(ax, bx)); iy = max(0.0, min(ay + ah, by + bh) - max(ay, by))
    inter = ix * iy
    return inter / max(1e-6, aw * ah + bw * bh - inter)


def _dset_detect(jpg):
    """the AI on one picture: the PC helper if there is one, else here"""
    if helper_ready():
        u, code, _s = helper_target()
        d = _helper_post(u, code, jpg, float(CFG["ai_conf"]), float(CFG["object_conf"]), timeout=6.0)
        if d.get("ok"):
            return d, "PC"
    ai = getattr(WATCH_REF.get("w"), "ai", None)
    if ai is not None and ai.kind == "yolo" and ai.net is not None:     # part 195: the own model is checked, not the standard
        img = cv2.imdecode(np.frombuffer(jpg, np.uint8), cv2.IMREAD_COLOR); t0 = time.time()
        bx, ob = ai.infer(img, float(CFG["ai_conf"]), float(CFG["object_conf"]))
        return {"ok": True, "boxes": [list(b) for b in bx], "objects": [list(o) for o in ob], "ms": int((time.time() - t0) * 1000)}, "Pi · " + tr("Own (MoveEye model)")
    return helper_run(jpg, float(CFG["ai_conf"]), float(CFG["object_conf"])), "Pi"


def dset_run(n):
    if DSET["busy"]:
        return False, "already running"
    if not helper_ready() and not ai_model_paths()[0] and getattr(getattr(WATCH_REF.get("w"), "ai", None), "kind", "") != "yolo":
        return False, "no AI model - load it in the AI settings first (or use the PC helper)"
    DSET.update(busy=True, msg="the simulator makes the pictures …", pct=0, res=[], sum=None, imgs={}, t=time.time())

    def work():
        try:
            if n == "game":                                  # 2.95.75: the pictures the game collected (MoveEye missed the player)
                r = sim_control({"action": "dataset", "op": "game"})
                if not isinstance(r, dict) or not r.get("ok"):
                    raise ValueError("not supported - update the simulator")
                if int(r.get("total") or 0) <= 0:
                    raise ValueError("no missed pictures from the game yet - play a round with MoveEye first")
            else:
                r = sim_control({"action": "dataset", "op": "start", "n": int(n)})
            if not isinstance(r, dict) or not r.get("ok"):
                raise ValueError("not supported - update the simulator")
            t0 = time.time()
            while n != "game" and time.time() - t0 < 900:
                time.sleep(2.0)
                g = sim_control({"action": "dataset", "op": "get"})
                DSET["pct"] = int(60 * int(g.get("done", 0)) / max(1, int(g.get("total", n))))
                DSET["msg"] = "simulator: " + str(g.get("msg") or "")
                if not g.get("busy"):
                    break
            items = (sim_control({"action": "dataset", "op": "list"}) or {}).get("items") or []
            res = []
            for k_, it in enumerate(items):
                jpg, _h = _sim_get(f"/dataset/{int(it['i'])}.jpg", 8.0)
                DSET["imgs"][int(it["i"])] = jpg
                d, where = _dset_detect(jpg)
                img = cv2.imdecode(np.frombuffer(jpg, np.uint8), cv2.IMREAD_COLOR)
                h, w = img.shape[:2]
                tb = [float(x) for x in it["box"]]
                pers = [[b[0] / w, b[1] / h, b[2] / w, b[3] / h, b[4]] for b in d.get("boxes", [])]
                objs = [[o[0] / w, o[1] / h, o[2] / w, o[3] / h, o[4], COCO_LABELS.get(o[5], "?")] for o in d.get("objects", [])]
                kind = str(it["kind"])
                found, as_ = False, ""
                if kind == "person":
                    best = max([(_iou(tb, b[:4]), b) for b in pers], default=(0, None), key=lambda x: x[0])
                    found = best[0] >= 0.25
                    as_ = "person" if found else ""
                else:
                    best = max([(_iou(tb, o[:4]), o) for o in objs if o[5] in DSET_ANIMALS], default=(0, None), key=lambda x: x[0])
                    found = best[0] >= 0.2
                    as_ = best[1][5] if found else ""
                false_p = sum(1 for b in pers if _iou(tb, b[:4]) < 0.1) if kind == "person" else len(pers)   # a person where there is none
                res.append({"i": int(it["i"]), "kind": kind, "cond": it["cond"], "dist": it["dist"], "found": found, "as": as_,
                            "false": int(false_p), "ms": int(d.get("ms") or 0), "where": where, "box": tb})
                DSET["pct"] = 60 + int(40 * (k_ + 1) / max(1, len(items)))
                DSET["msg"] = f"AI checks picture {k_ + 1} of {len(items)}"
            DSET["res"] = res
            def grp(key):
                o = {}
                for r_ in res:
                    g_ = o.setdefault(r_[key], [0, 0])
                    g_[0] += 1; g_[1] += 1 if r_["found"] else 0
                return {k: {"n": v[0], "found": v[1], "pct": int(100 * v[1] / max(1, v[0]))} for k, v in o.items()}
            near = [r_ for r_ in res if r_["dist"] < 8]; far = [r_ for r_ in res if r_["dist"] >= 8]
            DSET["sum"] = {"n": len(res), "found": sum(1 for r_ in res if r_["found"]), "false": sum(r_["false"] for r_ in res),
                           "by_cond": grp("cond"), "by_kind": grp("kind"),
                           "near": int(100 * sum(1 for r_ in near if r_["found"]) / max(1, len(near))), "far": int(100 * sum(1 for r_ in far if r_["found"]) / max(1, len(far))),
                           "ms": int(sum(r_["ms"] for r_ in res) / max(1, len(res))), "where": res[0]["where"] if res else ""}
            DSET["msg"] = "done"
            log_event("ai", f"AI test with simulator pictures: {DSET['sum']['found']} of {len(res)} found, {DSET['sum']['false']} false persons")
        except Exception as e:
            DSET["msg"] = "error: " + str(e)[:120]
        finally:
            DSET["busy"] = False; DSET["pct"] = 100 if DSET["sum"] else DSET["pct"]
    threading.Thread(target=work, daemon=True, name="dset").start()
    return True, ""


def dset_zip():
    """the pictures with their boxes for training (YOLO format: class x_center y_center width height, 0..1)"""
    import io
    bio = io.BytesIO()
    cls = {"person": 0}
    with zipfile.ZipFile(bio, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("README.txt", "MoveEye - training pictures from the 3D simulator\nimages/*.jpg + labels/*.txt (YOLO: class cx cy w h, 0..1)\n"
                   "classes: 0 person, 1 animal\nmeta.json: kind, condition, distance, found by the AI\n")
        meta = []
        for r_ in DSET["res"]:
            jpg = DSET["imgs"].get(r_["i"])
            if not jpg:
                continue
            nm = f"sim_{r_['i']:03d}"
            z.writestr(f"images/{nm}.jpg", jpg)
            x, y, w, h = r_["box"]
            z.writestr(f"labels/{nm}.txt", f"{cls.get(r_['kind'], 1)} {x + w / 2:.4f} {y + h / 2:.4f} {w:.4f} {h:.4f}\n")
            meta.append(dict(r_, file=nm + ".jpg"))
        z.writestr("meta.json", json.dumps(meta, indent=1))
    return bio.getvalue()


def dset_state():
    return dict({k: DSET[k] for k in ("busy", "msg", "pct", "sum")}, res=DSET["res"][-80:])


# ---- Tunnel (2.95.54): a simulator behind a firewall that lets nothing in (a PC / virtual machine without admin rights)
# connects OUT to the Pi (port 8766) and keeps a few connections open. MoveEye then talks to it through them as if it
# ran here: 127.0.0.1:18765 = the simulator, 127.0.0.1:15057 = the AI helper on that PC. Paired with a 6-digit code.
# Zwei Linien (Besitzer 22.12.2026: «… dass ich zwei Simulatoren verwenden kann also sprich auch zwei Codes generieren kann.
# Verwenden werde ich immer nur eine Linie.»): the code decides the line (1 = the code of before, 2 = a second one). Every line has its
# own pool, state and window rule; the local doors hand out only connections of the line in use (CFG «tunnel_line»), and only
# while MoveEye uses the tunnel at all. sim_switch() is the one place that changes the simulator: under the lock, then every running
# connection to the old one is cut - never two simulators at the same time. Port and protocol are the same (old simulators work). ----
import socket as _socket
TUN_PORT = 8766
TUN_LOCAL = {18765: 8765, 15057: 5057}
TUN_URL = "http://127.0.0.1:18765"
TUN_ALIVE = 60.0                  # s: the simulator renews its idle lines after 40-55 s - without a new one for longer it is gone


def _tun_new(n):
    return {"line": n, "pool": deque(), "last": 0.0, "conn_t": 0.0, "peer": "", "open": 0, "bytes": 0, "pipes": set(), "inst": "", "gen": 0,
            "id": {}}


# TUN = line 1 and what both share (lock, listener, last try); TUNS[2] = line 2
TUN = dict(_tun_new(1), lock=threading.RLock(), srv=False, prev_url="", listen="", **{"try": None})
TUNS = {1: TUN, 2: _tun_new(2)}
SIMSW = {"key": None}             # the simulator of the last switch / message (sim_key), see sim_key_watch
_TUN_WRONG = threading.Lock()     # wrong codes are answered one after the other (guessing gets slow, the right code does not wait)
_TUN_HELLO = threading.BoundedSemaphore(64)


def _tun_key(line):
    return "tunnel_code2" if line == 2 else "tunnel_code"


def tunnel_code(line=1):
    """the code of a line (made by itself, 6 digits); the two are never the same"""
    k, o = _tun_key(line), _tun_key(3 - line)
    if not CFG.get(k) or (line == 2 and CFG.get(k) == CFG.get(o)):
        while True:
            c = "%06d" % secrets.randbelow(1000000)
            if c != CFG.get(o):
                break
        CFG[k] = c; save_settings()
    return CFG[k]


def tunnel_new_code(line=1):
    """a new code for one line: whoever is connected with the old one is out"""
    CFG[_tun_key(line)] = ""
    tunnel_code(line)
    _tun_drop(TUNS[line])


def tunnel_line():
    """the line MoveEye uses when it uses the tunnel (1 or 2)"""
    return 2 if CFG.get("tunnel_line") == 2 else 1


def tunnel_active(line=None):
    """is a simulator connected on this line (default: the line in use)?"""
    L = TUNS[line or tunnel_line()]
    d_ = time.time() - L["last"]                      # < 3 s: all lines may be busy / renewed for a moment
    return d_ < 3.0 or (d_ < TUN_ALIVE and len(L["pool"]) + L["open"] > 0)


def sim_key():
    """which simulator MoveEye uses: (address, line)"""
    u = sim_base()
    return (u, tunnel_line() if u == TUN_URL else 0)


def _sim_token():
    """sim_key + who is on the line right now (another simulator came onto the line in use, e.g. the codes were changed over)"""
    k = sim_key()
    return k + (TUNS[k[1]]["gen"] if k[1] else 0,)


def _tun_shut(socks):
    for z in socks:
        try:
            z.shutdown(_socket.SHUT_RDWR)
        except OSError:
            pass


def _sim_forget():
    """another simulator from now on: nothing of the old one counts any more"""
    SIM.update(t=0.0, ok=False, since=0.0, rtt=0.0, msg="connecting …" if CFG.get("sim_on") else "off", info=None, info_tok=None, seen_event=0, cmd_seen=0, pid_seen=None)
    if HELPER.get("src") != "manual":
        HELPER.update(auto_url="", auto_code="", ok=False, res=None, info_t=0.0, next_try=0.0)
    SIMFOUND.pop("127.0.0.1:18765", None)


def sim_switch(url, line=None):
    """the ONE place that changes the simulator in use (address + line). The doors look at both under the same lock, so after this no
    connection to the old simulator can start; the running ones (picture, commands, AI helper) are cut."""
    with TUN["lock"]:
        old = sim_key()
        CFG["sim_url"] = url
        if line in TUNS:
            CFG["tunnel_line"] = line
        new = sim_key(); SIMSW["key"] = _sim_token()
        cut = [z for n, L in TUNS.items() if n != new[1] for z in L["pipes"]] if new != old else []
    _tun_shut(cut)
    if new != old:
        _sim_forget()
    return new != old


def sim_key_watch():
    """before every message to the simulator (350): was the address changed elsewhere (address field, Simulator intern), or is another
    simulator on the line now? Cut and forget as in sim_switch. The answer (_sim_token) tells 350 whether a reply still counts."""
    k = _sim_token()
    if SIMSW["key"] is None:
        SIMSW["key"] = k
    elif SIMSW["key"] != k:
        with TUN["lock"]:
            SIMSW["key"] = k
            cut = [z for n, L in TUNS.items() if n != k[1] for z in L["pipes"]]
        _tun_shut(cut); _sim_forget()
    return k


def _tun_pipe(a, b, L=None):
    L = L or TUN

    def one(x, y):
        try:
            while True:
                d_ = x.recv(65536)
                if not d_:
                    break
                y.sendall(d_); L["bytes"] += len(d_)
        except OSError:
            pass
        finally:
            _tun_shut((x, y))
    with TUN["lock"]:
        L["open"] += 1
        L["pipes"].add(b)                                # 2.98.26: the simulator side, to close it when a newer simulator comes
    t1 = threading.Thread(target=one, args=(a, b), daemon=True); t2 = threading.Thread(target=one, args=(b, a), daemon=True)
    t1.start(); t2.start()

    def done():
        t1.join(); t2.join()
        with TUN["lock"]:
            L["open"] -= 1
            L["pipes"].discard(b)
        for z in (a, b):
            try:
                z.close()
            except OSError:
                pass
    threading.Thread(target=done, daemon=True).start()


TUN_MAX_AGE = 100.0               # 2.95.101: an idle connection older than this is dead (a router forgot it); the simulator renews its own


def _tun_dead(c):
    """an idle connection the simulator has closed"""
    import select
    try:
        r, _w, _x = select.select([c], [], [], 0)
        return bool(r and not c.recv(1, _socket.MSG_PEEK))
    except (OSError, ValueError):
        return True


def _tun_sweep(L):
    """closed / too old idle connections of a line go (the line not in use gets no requests that would notice it)"""
    with TUN["lock"]:
        bad = [x for x in L["pool"] if time.time() - x[1] > TUN_MAX_AGE or _tun_dead(x[0])]
        for x in bad:
            L["pool"].remove(x)
    for c, _b in bad:
        try:
            c.close()
        except OSError:
            pass
    return len(L["pool"])


def _tun_take(line=None):
    """an idle connection of the simulator (dead ones are dropped). 2.95.101: the newest first - the old ones are the ones a
    router may have forgotten, and the simulator (3D-3.75) renews them after 40-55 s anyway. line None = a door: only the line in use
    (looked up again on every try, under the lock of sim_switch), and the connection counts as running at once."""
    t0 = time.time()
    while time.time() - t0 < 4.0:
        with TUN["lock"]:
            if line is None and sim_base() != TUN_URL:
                return None                              # MoveEye does not use the tunnel now: the doors are shut
            L = TUNS[line or tunnel_line()]
            ct = L["pool"].pop() if L["pool"] else None
            if ct is not None:
                L["pipes"].add(ct[0])
        if ct is None:
            time.sleep(0.1); continue
        c, born = ct
        if time.time() - born > TUN_MAX_AGE or _tun_dead(c):
            with TUN["lock"]:
                L["pipes"].discard(c)
            try:
                c.close()
            except OSError:
                pass
            continue
        return c, L
    return None


def tunnel_info(line, timeout=3.0):
    """/info of the simulator on a line, past the doors - also of the one MoveEye does not use (only this one question: who are you?)"""
    if not tunnel_active(line):
        return None
    got = _tun_take(line)
    if not got:
        return None
    c, L = got
    try:
        c.settimeout(timeout)
        c.sendall(b"GO 8765\nGET /info HTTP/1.0\r\nHost: 127.0.0.1\r\nUser-Agent: MotionWatch\r\nConnection: close\r\n\r\n")
        end = time.time() + timeout
        data = b""
        while len(data) < 262144 and time.time() < end:
            head, sep, body_ = data.partition(b"\r\n\r\n")
            m = re.search(rb"(?i)content-length:\s*(\d+)", head) if sep else None
            if m and len(body_) >= int(m.group(1)):
                break
            d_ = c.recv(65536)
            if not d_:
                break
            data += d_
        d = json.loads(data.partition(b"\r\n\r\n")[2])
        return d if isinstance(d, dict) and "cameras" in d else None
    except (OSError, ValueError):
        return None
    finally:
        with TUN["lock"]:
            L["pipes"].discard(c)
        try:
            c.close()
        except OSError:
            pass


def _tun_inst_t(inst):
    try:
        return int(str(inst).split("-")[0])
    except ValueError:
        return None


def _tun_admit(L, inst, peer):
    """may this simulator use the line? -> (answer, log line, sockets to cut). Called under the lock (so no log_event in here).
    2.98.26 (Besitzer: «das Bild springt zwischen zwei Ansichten»): two simulator windows were open (an old one after an update,
    or started twice) and both sent their lines - MoveEye took lines of both, so the picture jumped between the two. Each
    simulator (3D-4.8) names itself «start time-process»: on the same PC the newest one wins, the older one is refused.
    Zwei Linien (22.12.2026), per line: ANOTHER PC with the same code does not push out the connected one (MoveEye never changes
    the simulator by itself) - it belongs on the other line. Nobody connected any more: the line is free, also for an older window."""
    now = time.time(); cur = L["inst"]
    if inst and inst == cur:
        return "OK", "", []
    held = now - L["conn_t"] < TUN_ALIVE and (_tun_sweep(L) > 0 or L["open"] > 0)
    if held and L["peer"] and peer != L["peer"]:
        L["dupe"] = {"t": now, "peer": peer, "kind": "busy"}
        if now - L.get("dupe_log", 0.0) > 600:
            L["dupe_log"] = now
            return "NO BUSY", f"Tunnel line {L['line']}: {peer} uses the code of a line that is taken ({L['peer']}) - it needs the code of the other line", []
        return "NO BUSY", "", []
    t_new, t_cur = _tun_inst_t(inst), _tun_inst_t(cur)
    if held and cur and t_new is not None and t_cur is not None:
        L["dupe"] = {"t": now, "peer": peer, "kind": "window"}
        if t_new < t_cur:
            if now - L.get("dupe_log", 0.0) > 600:
                L["dupe_log"] = now
                return "NO OLD", f"Tunnel: a second, older simulator window ({peer}) is refused - please close it", []
            return "NO OLD", "", []
        cut = _tun_reset(L)
        L["inst"] = inst
        return "OK", (f"Tunnel: a newer simulator window connected ({peer}) - the lines of the older one are closed. "
                      "Two simulators were open: close the old window."), cut
    cut = [] if held else _tun_reset(L)
    if inst:
        for M in TUNS.values():                          # the same simulator came over from the other line (its code was changed)
            if M is not L and M["inst"] == inst:
                cut += _tun_reset(M)
        L["inst"] = inst
    return "OK", "", cut


def _tun_reset(L):
    """under the lock: forget everything of a line; returns its sockets (the caller cuts them)"""
    cut = [c for c, _b in L["pool"]] + list(L["pipes"])
    L["pool"].clear()
    L["gen"] += 1; L["inst"] = ""; L["id"] = {}; L["last"] = L["conn_t"] = 0.0
    return cut


def _tun_drop(L):
    with TUN["lock"]:
        cut = _tun_reset(L)
    _tun_shut(cut)


def tunnel_flush():
    """2.98.11: close every idle line of the tunnel. After an update of the simulator on Windows the old lines may stay
    open (the new process inherits them) but nobody answers on them any more: MoveEye waited on them until they were
    100 s old. The simulator opens fresh ones at once. (Only the line in use.)"""
    L = TUNS[tunnel_line()]
    with TUN["lock"]:
        old = list(L["pool"]); L["pool"].clear()
    for c, _b in old:
        try:
            c.close()
        except OSError:
            pass
    if old:
        log_event("sys", f"Tunnel: {len(old)} old lines closed - the simulator opens new ones")


def _tun_hello(c, peer):
    """the first line of a simulator: «MWTUN1 <code> [<instance>]» -> its line (own thread: a slow one does not hold up the other)"""
    try:
        c.settimeout(6.0)
        line = b""; end = time.time() + 8.0
        while not line.endswith(b"\n") and len(line) < 100 and time.time() < end:
            ch = c.recv(1)
            if not ch:
                break
            line += ch
        parts = line.decode("ascii", "replace").split()
        if not parts or parts[0] != "MWTUN1":            # 2.95.66: only a simulator counts (not the own simulator search)
            c.sendall(b"NO\n"); c.close(); return
        n = 0
        if CFG.get("tunnel_on") and len(parts) in (2, 3):
            for k in TUNS:                               # always both (no hint by the time it takes)
                n = k if secrets.compare_digest(parts[1].encode(), tunnel_code(k).encode()) else n
        if not n:
            TUN["try"] = {"peer": peer, "t": time.time(), "ok": False, "line": 0}     # 2.95.60: shown on the page (wrong code?)
            with _TUN_WRONG:
                time.sleep(0.1)
            c.sendall(b"NO\n"); c.close(); return
        L = TUNS[n]
        with TUN["lock"]:
            ans, note, cut = _tun_admit(L, parts[2] if len(parts) == 3 else "", peer)
            gen = L["gen"]
        _tun_shut(cut)
        if note:
            log_event("sys", note)
        if ans != "OK":
            c.sendall(ans.encode() + b"\n"); c.close(); return    # 5.19.0: says why (older simulators show «Code falsch» for «NO BUSY»)
        TUN["try"] = {"peer": peer, "t": time.time(), "ok": True, "line": n}
        c.sendall(b"OK\n"); c.settimeout(None)
        c.setsockopt(_socket.SOL_SOCKET, _socket.SO_KEEPALIVE, 1)
        drop = []
        with TUN["lock"]:
            if L["gen"] != gen or not CFG.get("tunnel_on"):       # a new code / newer window / switched off in between
                c.close(); return
            was = tunnel_active(n)
            if L["peer"] != peer:
                L["id"] = {}
            L["pool"].append((c, time.time()))
            L["last"] = L["conn_t"] = time.time(); L["peer"] = peer
            while len(L["pool"]) > 12 or (L["pool"] and time.time() - L["pool"][0][1] > TUN_MAX_AGE):
                drop.append(L["pool"].popleft()[0])
        for z in drop:
            z.close()
        if not was:
            log_event("sys", f"Simulator connected through the tunnel from {peer} (line {n})")
            sim_line_up(n)                               # 639zzzzzzzzzzzzzh: nothing chosen or in use yet -> this one; else only ready
    except OSError:
        try:
            c.close()
        except OSError:
            pass


def tunnel_start():
    """the listener for the simulator (whole network) and the two local doors (only this Pi)"""
    if TUN["srv"] or DEMO["on"]:
        return
    TUN["srv"] = True
    for n in TUNS:
        tunnel_code(n)

    def accept_sim():
        srv = _socket.socket(_socket.AF_INET, _socket.SOCK_STREAM); srv.setsockopt(_socket.SOL_SOCKET, _socket.SO_REUSEADDR, 1)
        try:
            srv.bind(("0.0.0.0", TUN_PORT)); srv.listen(64); TUN["listen"] = "ok"
        except OSError as e:
            TUN["listen"] = str(e)[:80]
            log_event("sys", f"Tunnel for the simulator could not start (port {TUN_PORT}): {e}"); return

        def one(c, peer):
            try:
                _tun_hello(c, peer)
            finally:
                _TUN_HELLO.release()
        while True:
            try:
                c, addr = srv.accept()
            except OSError:
                time.sleep(0.2); continue
            _TUN_HELLO.acquire()
            threading.Thread(target=one, args=(c, addr[0]), daemon=True, name="tunhello").start()

    def door(lport, rport):
        srv = _socket.socket(_socket.AF_INET, _socket.SOCK_STREAM); srv.setsockopt(_socket.SOL_SOCKET, _socket.SO_REUSEADDR, 1)
        try:
            srv.bind(("127.0.0.1", lport)); srv.listen(32)
        except OSError as _qe:
            log_quiet("tunnel.door_bind", _qe)
            return
        while True:
            cl, _a = srv.accept()
            def handle(cl=cl):
                got = _tun_take()
                if got is None:
                    cl.close(); return
                c, L = got
                try:
                    c.sendall(f"GO {rport}\n".encode())
                except OSError:
                    with TUN["lock"]:
                        L["pipes"].discard(c)
                    cl.close(); c.close(); return
                L["last"] = time.time()
                _tun_pipe(cl, c, L)
            threading.Thread(target=handle, daemon=True).start()
    threading.Thread(target=accept_sim, daemon=True, name="tunnel").start()
    for lp, rp in TUN_LOCAL.items():
        threading.Thread(target=door, args=(lp, rp), daemon=True, name=f"tunnel{lp}").start()


_TUN_RECLAIM = {"t": 0.0}


def _tun_reclaim():
    """2.95.68: the address does not answer (firewall), but a simulator is connected at the tunnel - take it, otherwise the picture stays
    black for good. Zwei Linien (22.12.2026): only while no simulator is chosen or in use yet (sim_chosen, 639zzzzzzzzzzzzzh)"""
    n = next((k for k in TUNS if tunnel_active(k)), 0)
    if not n or sim_chosen() or (SIM["ok"] and time.time() - SIM["t"] < 5):
        _TUN_RECLAIM["t"] = 0.0; return
    if not _TUN_RECLAIM["t"]:
        _TUN_RECLAIM["t"] = time.time(); return
    if time.time() - _TUN_RECLAIM["t"] < 8:
        return
    _TUN_RECLAIM["t"] = 0.0
    sim_line_up(n)


def tunnel_state():
    """for the pages (the codes only for the administrator: tunnel_hide_codes). Top level = as before: the line in use, code = line 1"""
    now = time.time(); on = bool(CFG.get("tunnel_on")); L = TUNS[tunnel_line()]
    du = max((x for x in (M.get("dupe") for M in TUNS.values()) if x), key=lambda x: x["t"], default=None)
    dn = next((n for n, M in TUNS.items() if du is not None and M.get("dupe") is du), 0)
    return {"on": on, "code": tunnel_code() if on else "", "port": TUN_PORT, "active": tunnel_active(),
            "peer": L["peer"], "idle": len(L["pool"]), "open": L["open"], "mb": round(L["bytes"] / 1e6, 1),
            "listen": TUN["listen"], "try": ({"peer": TUN["try"]["peer"], "ago": int(now - TUN["try"]["t"]), "ok": TUN["try"]["ok"],
                                              "line": TUN["try"].get("line", 0)} if TUN["try"] else None),
            "sim_port": _tun_direct_port(), "lines": sim_lines(on), "gone": sim_gone_info(),
            "dupe": bool(du and now - du["t"] < 30), "dupe_peer": str((du or {}).get("peer") or ""), "dupe_kind": (du or {}).get("kind") or "window",
            "dupe_line": dn}


def tunnel_hide_codes(ts):
    """tunnel_state for everybody who is not the administrator"""
    return dict(ts, code="", lines=[dict(x, code="") for x in ts.get("lines") or []])


def _tun_direct_port():
    """the port MoveEye uses for the simulator without the tunnel (while the tunnel runs: the address from before)"""
    from urllib.parse import urlparse
    u = CFG.get("sim_url") or ""
    if u.startswith("http://127.0.0.1:18765"):
        u = CFG.get("sim_pick_home") or TUN.get("prev_url") or CFG.get("tunnel_prev_url") or ""
    try:
        return int(urlparse(u).port or 8765) if u else 8765
    except ValueError:
        return 8765


# --- the helper side (on the PC) ---
# 2.98.x (KI-Daten aufräumen): the helper uses the own trained MoveEye model (ki_modell.yml, «Eigenes Modell
# herunterladen» on this PC or the two files in <data>/models) when it is there, else the standard model (SSD).
# A newer own model (downloaded later) is picked up by itself (the manifest file is watched).
HELPER_NET = {"net": None, "accel": "CPU", "lock": threading.Lock(), "srv": None, "kind": "ssd", "meta": None, "key": None, "own_why": ""}


def _helper_own_key():
    _o, js = own_ai_paths()
    try:
        return (js, os.path.getmtime(js)) if js else None
    except OSError:
        return None


def _helper_net():
    key = _helper_own_key()
    if HELPER_NET["net"] is not None and key != HELPER_NET["key"]:
        HELPER_NET["net"] = None                          # the own model came, changed or went: load again
    if HELPER_NET["net"] is None:
        net, kind, meta = None, "ssd", None
        if key:
            net, meta, why = own_ai_load()
            HELPER_NET["own_why"] = why
            if net is not None:
                kind = "own"
            else:
                log_event("ai", f"AI helper: own model not used ({why}) - the standard model (SSD) runs")
        if net is None:
            pb, pbtxt = ai_model_paths()
            if not pb:
                if not AI_MODEL["busy"]:
                    ai_model_download()
                return None
            net = cv2.dnn.readNetFromTensorflow(pb, pbtxt)
        try:                                            # a graphics card with CUDA makes it much faster
            if hasattr(cv2, "cuda") and cv2.cuda.getCudaEnabledDeviceCount() > 0:
                net.setPreferableBackend(cv2.dnn.DNN_BACKEND_CUDA); net.setPreferableTarget(cv2.dnn.DNN_TARGET_CUDA)
                HELPER_NET["accel"] = "CUDA"
        except Exception:
            pass
        HELPER_NET.update(net=net, kind=kind, meta=meta, key=key)
        log_event("ai", "AI helper uses " + (own_ai_name(meta) if kind == "own" else "SSD MobileNet V2"))
    return HELPER_NET["net"]


def helper_model_name():
    """which model the helper on this PC uses (or would use)"""
    if HELPER_NET["net"] is not None:
        return own_ai_name(HELPER_NET["meta"]) if HELPER_NET["kind"] == "own" else "SSD MobileNet V2"
    return "MoveEye model" if own_ai_paths()[0] else ("SSD MobileNet V2" if ai_model_paths()[0] else "")


def helper_run(jpg, conf, oconf):
    img = cv2.imdecode(np.frombuffer(jpg, np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("no picture")
    net = _helper_net()
    if net is None:
        raise ValueError("AI model is loading")
    t0 = time.time()
    h, w = img.shape[:2]
    boxes, objects = [], []
    if HELPER_NET["kind"] == "own":                   # the own YOLO model: same answer as SSD (classes mapped to COCO ids)
        with HELPER_NET["lock"]:
            pb_, ob_ = own_ai_detect(net, HELPER_NET["meta"], img, conf, oconf)
        boxes = [[int(b[0]), int(b[1]), int(b[2]), int(b[3]), round(float(b[4]), 3)] for b in pb_]
        objects = [[int(o[0]), int(o[1]), int(o[2]), int(o[3]), round(float(o[4]), 3), int(o[5])] for o in ob_]
    else:
        with HELPER_NET["lock"]:
            net.setInput(cv2.dnn.blobFromImage(img, size=(300, 300), swapRB=True, crop=False))
            det = net.forward()
        for i in range(det.shape[2]):
            cls, cf = int(det[0, 0, i, 1]), float(det[0, 0, i, 2])
            if cls < 1 or cf < (conf if cls == 1 else oconf):
                continue
            x1, y1, x2, y2 = (det[0, 0, i, 3:7] * np.array([w, h, w, h])).astype(int)
            x1, y1 = max(0, x1), max(0, y1); x2, y2 = min(w - 1, x2), min(h - 1, y2)
            if x2 > x1 and y2 > y1:
                (boxes.append([int(x1), int(y1), int(x2 - x1), int(y2 - y1), round(cf, 3)]) if cls == 1
                 else objects.append([int(x1), int(y1), int(x2 - x1), int(y2 - y1), round(cf, 3), cls]))
    ms = int((time.time() - t0) * 1000)
    HELPER["served"] += 1; HELPER["serve_ms"] = ms
    return {"ok": True, "boxes": boxes, "objects": objects, "ms": ms, "model": helper_model_name()}


def helper_server_start():
    """a small separate web server for the helper (port 5057, whole network) - the page of MoveEye on the PC stays local"""
    if HELPER_NET["srv"] is not None:
        return
    if not CFG.get("helper_my_code"):
        CFG["helper_my_code"] = "%06d" % secrets.randbelow(1000000); save_settings()
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _js(self, obj, code=200):
            b = json.dumps(obj).encode()
            self.send_response(code); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b)))
            self.end_headers(); self.wfile.write(b)

        def _paired(self):
            return secrets.compare_digest(str(self.headers.get("X-Helper-Code") or ""), str(CFG.get("helper_my_code") or "x"))

        def do_GET(self):
            if self.path.startswith("/helper/hello"):
                local = self.client_address[0] in ("127.0.0.1", "::1")
                d = {"helper": 1, "name": CFG.get("device_name") or __import__("socket").gethostname(), "ver": APP_VERSION, "paired": self._paired(),
                     "model": bool(ai_model_paths()[0] or own_ai_paths()[0]), "model_name": helper_model_name(), "accel": HELPER_NET["accel"], "served": HELPER["served"], "ms": HELPER["serve_ms"]}
                if local:                                   # the simulator on this PC passes the code on to the Pi
                    d.update(code=CFG.get("helper_my_code"), port=HELPER_PORT, loading=AI_MODEL.get("busy"), pct=AI_MODEL.get("pct"))
                    if not ai_model_paths()[0] and not own_ai_paths()[0] and not AI_MODEL["busy"]:
                        ai_model_download()
                return self._js(d)
            self._js({"error": "not found"}, 404)

        def do_POST(self):
            if not self.path.startswith("/helper/detect"):
                return self._js({"error": "not found"}, 404)
            if not self._paired():
                return self._js({"ok": False, "error": "pairing code wrong"}, 403)
            n = int(self.headers.get("Content-Length") or 0)
            if n <= 0 or n > 3 << 20:
                return self._js({"ok": False, "error": "picture too big"}, 413)
            jpg = self.rfile.read(n)
            if not img_head_ok(jpg, ("jpeg", "png", "webp"))[0]:      # 3.68.1: size from the head before decoding (639zzf)
                return self._js({"ok": False, "error": "not a picture or too big"}, 413)
            q = dict(x.split("=", 1) for x in (self.path.split("?", 1)[1].split("&") if "?" in self.path else []) if "=" in x)
            try:
                HELPER["serve_from"] = self.client_address[0]
                res = helper_run(jpg, float(q.get("conf", 0.5)), float(q.get("oconf", 0.5)))
            except Exception as e:
                return self._js({"ok": False, "error": str(e)[:80]}, 503)
            self._js(res)

    try:
        srv = ThreadingHTTPServer(("0.0.0.0", HELPER_PORT), H)
    except OSError as e:
        log_event("ai", f"AI helper could not start (port {HELPER_PORT}): {e}")
        return
    srv.daemon_threads = True
    HELPER_NET["srv"] = srv
    threading.Thread(target=srv.serve_forever, daemon=True, name="helpersrv").start()
    log_event("ai", f"AI helper for other MoveEye ready (port {HELPER_PORT}, pairing code {CFG['helper_my_code']})")


class AIDetector:
    PB, PBTXT = "frozen_inference_graph.pb", "ssd_mobilenet_v2_coco.pbtxt"

    def __init__(self, force_ssd=False):
        self.net = None
        self.kind = "ssd"        # "ssd" or "yolo" (own MoveEye model, part 195)
        self.meta = None         # manifest of the own model
        self.boxes = []          # last persons, in processing-frame coordinates
        self.objects = []        # last non-person objects (x, y, w, h, conf, cls)
        self.weak = []; self.weak_t = 0.0   # real-reh-fusspunkt: persons below ai_conf, raw score >= WEAK_AI_MIN, 0..1 (232 «Person?»)
        self.weak_ok_t = 0.0                # Code-Prüfung M3: when the AI last looked for weak persons (232: else no «animal»)
        self.frame_counter = 0
        STATE["ai_model_note"] = ""
        if CFG.get("ai_model") == "own" and not force_ssd:
            net, meta, why = own_ai_load()
            if net is not None:
                self.net, self.kind, self.meta = net, "yolo", meta
                STATE["ai_status"] = "ready"; STATE["ai_model"] = own_ai_name(meta)
                log_event("ai", f"AI model {STATE['ai_model']} loaded ({', '.join(meta['classes'])}, {meta['input']} px)")
                return
            STATE["ai_model_note"] = why
            log_event("ai", f"Own AI model not used ({why}) - the standard model (SSD) runs instead")
        STATE["ai_model"] = "SSD MobileNet V2"
        pb, pbtxt = ai_model_paths()
        if pb:
            try:
                self.net = cv2.dnn.readNetFromTensorflow(pb, pbtxt)
                STATE["ai_status"] = "ready"
                log_event("ai", "AI model SSD MobileNet V2 loaded")
            except Exception as e:
                STATE["ai_status"] = "load error"
                if not hasattr(cv2.dnn, "readNetFromTensorflow"):     # 4.16.1: OpenCV 5.x has no TensorFlow import
                    e = f'OpenCV {cv2.__version__} cannot read this model - pip install "opencv-python-headless<5"'
                log_event("ai", f"AI model could not be loaded: {e}")
        else:
            CFG["ai_enabled"] = False
            STATE["ai_status"] = "no model files"
            log_event("ai", "AI off: model files not found - «Download AI model» in the self-check or the AI settings")

    def infer(self, img, conf_p, conf_o):
        """One run of the network on a picture: (persons [(x, y, w, h, conf)], objects [(x, y, w, h, conf, coco_cls)]) in
        picture coordinates. SSD and the own YOLO model give the same form (the own classes are mapped to COCO ids)."""
        h, w = img.shape[:2]
        if self.kind == "yolo":
            return own_ai_detect(self.net, self.meta, img, conf_p, conf_o)
        self.net.setInput(cv2.dnn.blobFromImage(img, size=(300, 300), swapRB=True, crop=False))
        det = self.net.forward()
        boxes, objects = [], []
        for i in range(det.shape[2]):
            cls, conf = int(det[0, 0, i, 1]), float(det[0, 0, i, 2])
            need = conf_p if cls == 1 else conf_o
            if cls < 1 or conf < need:
                continue
            x1, y1, x2, y2 = (det[0, 0, i, 3:7] * np.array([w, h, w, h])).astype(int)
            x1, y1 = max(0, x1), max(0, y1); x2, y2 = min(w - 1, x2), min(h - 1, y2)
            if x2 > x1 and y2 > y1:
                if cls == 1:
                    boxes.append((int(x1), int(y1), int(x2 - x1), int(y2 - y1), conf))
                else:
                    objects.append((int(x1), int(y1), int(x2 - x1), int(y2 - y1), conf, cls))
        return boxes, objects

    def detect(self, frame):
        """Run every N frames; returns list of (x, y, w, h, conf) persons."""
        if DEMO["on"]:
            self.boxes, self.objects = demo_ai(frame); STATE["ai_status"] = "demo"
            return self.boxes
        hp = helper_ready()                                 # 2.95.53: a PC does the AI (faster, the Pi stays cool)
        if (self.net is None and not hp) or not CFG["ai_enabled"]:
            STATE["ai_status"] = "off" if (self.net or hp) else STATE["ai_status"]
            self.boxes = []; self.objects = []
            return self.boxes
        if hp:
            got = helper_detect(frame if HELPER["busy"] else fog_ai_input(frame))   # 411: in fog with the contrast lifted (only when sent)
            if got is not None:
                self.boxes, self.objects = got
                if HELPER.get("res_weak_ok"):                # M3: the weak person boxes of the helper (SSD) for «Person?» (232)
                    fw, fh = HELPER.get("res_size") or (frame.shape[1], frame.shape[0])
                    self.weak = [(b[0] / max(1, fw), b[1] / max(1, fh), b[2] / max(1, fw), b[3] / max(1, fh), b[4])
                                 for b in HELPER.get("res_weak") or []]
                    self.weak_t = self.weak_ok_t = float(HELPER.get("res_t") or 0.0)
                STATE["ai_persons"] = len(self.boxes)
                STATE["ai_status"] = f"PC · {HELPER['ms']} ms"
                return self.boxes
            if self.net is None:
                return self.boxes
        self.frame_counter += 1
        if self.frame_counter % (max(1, int(CFG["ai_every"])) * batt_save_ai_k()) != 0:     # 2.98.13: battery saver (105)
            return self.boxes
        # at most a few times per second and slower when the Pi gets hot: the AI is the biggest load (power, heat)
        gap = max(0.3, 2.0 * (STATE.get("ai_ms") or 0) / 1000.0)
        ct = STATE.get("cpu_temp") or 0
        gap *= 4.0 if ct >= 80 else 2.0 if ct >= 75 else 1.0
        if CFG.get("sim_on") and sim_eco_now():
            gap *= 2.0
        gap *= batt_save_ai_k()                                     # simulation with CPU saving: the AI only half as often
        if time.time() - getattr(self, "_last_run", 0.0) < gap:
            return self.boxes
        self._last_run = time.time()
        t0 = time.time()
        frame = fog_ai_input(frame)                              # 411: in fog the contrast lifted - only when the AI really runs
        h, w = frame.shape[:2]
        try:
            # real-reh-fusspunkt: one run with a lower person threshold (raw score WEAK_AI_MIN, 232); the boxes below the normal
            # threshold go to self.weak («Person?» only with a flat box + movement / warmth), all others exactly as before (the
            # NMS keeps every strong box: only a stronger box can suppress one)
            need = own_ai_thresholds(self.meta, float(CFG["ai_conf"]), 0.5)[self.meta["classes"].index("person")] \
                if self.kind == "yolo" and "person" in (self.meta or {}).get("classes", []) else float(CFG["ai_conf"])
            low = (0.5 + (WEAK_AI_MIN - float(self.meta["conf"].get("person", 0.35)))) if self.kind == "yolo" else WEAK_AI_MIN
            img_, k_ = ai_view(self, frame)                 # real-erk-e3: the own YOLO model sees the camera picture (418z)
            boxes, objects = self.infer(img_, min(float(CFG["ai_conf"]), low), CFG["object_conf"])
            boxes, objects = ai_unscale(boxes, k_), ai_unscale(objects, k_)
            self.weak = [(b[0] / w, b[1] / h, b[2] / w, b[3] / h, b[4]) for b in boxes if b[4] < need]
            self.weak_t = self.weak_ok_t = time.time()
            boxes = [b for b in boxes if b[4] >= need]
        except Exception as e:
            if self.kind != "yolo":
                raise
            STATE["ai_model_note"] = f"error while running: {e}"[:120]     # own model fails on this Pi: back to the standard
            log_event("ai", f"Own AI model failed ({str(e)[:120]}) - the standard model (SSD) runs instead")
            note = STATE["ai_model_note"]; self.__init__(force_ssd=True); STATE["ai_model_note"] = note
            return self.boxes
        # 2.98.13: «KI-Lupe» - something small moves (a person far away, 20-30 pixels in the 300 x 300 picture of the AI):
        # look at that part once more, enlarged. real-erk-e3: also far movement without a track, with the camera pixels, the
        # hints in turn, up to 4 tiles in one run with the own model (418z ai_zoom_run).
        try:
            boxes = ai_zoom_run(self, frame, boxes, w, h)
        except Exception as e:                              # never break the camera loop because of the Lupe
            log_event("ai", f"AI magnifier: {e}"[:160])
        self.boxes = boxes; self.objects = objects
        STATE["ai_ms"] = int((time.time() - t0) * 1000)
        STATE["ai_status"] = f"running · {STATE['ai_ms']} ms"
        STATE["ai_persons"] = len(boxes)
        return boxes


# COCO class ids used by SSD MobileNet V2 (TensorFlow 91-id label map)
COCO_LABELS = {
    1: "person", 2: "bicycle", 3: "car", 4: "motorcycle", 5: "airplane", 6: "bus", 7: "train", 8: "truck",
    9: "boat", 10: "traffic light", 11: "fire hydrant", 13: "stop sign", 14: "parking meter", 15: "bench",
    16: "bird", 17: "cat", 18: "dog", 19: "horse", 20: "sheep", 21: "cow", 22: "elephant", 23: "bear",
    24: "zebra", 25: "giraffe", 27: "backpack", 28: "umbrella", 31: "handbag", 32: "tie", 33: "suitcase",
    34: "frisbee", 35: "skis", 36: "snowboard", 37: "sports ball", 38: "kite", 39: "baseball bat",
    40: "baseball glove", 41: "skateboard", 42: "surfboard", 43: "tennis racket", 44: "bottle",
    46: "wine glass", 47: "cup", 48: "fork", 49: "knife", 50: "spoon", 51: "bowl", 52: "banana",
    53: "apple", 54: "sandwich", 55: "orange", 56: "broccoli", 57: "carrot", 58: "hot dog", 59: "pizza",
    60: "donut", 61: "cake", 62: "chair", 63: "couch", 64: "potted plant", 65: "bed", 67: "dining table",
    70: "toilet", 72: "tv", 73: "laptop", 74: "mouse", 75: "remote", 76: "keyboard", 77: "cell phone",
    78: "microwave", 79: "oven", 80: "toaster", 81: "sink", 82: "refrigerator", 84: "book", 85: "clock",
    86: "vase", 87: "scissors", 88: "teddy bear", 89: "hair drier", 90: "toothbrush",
}


