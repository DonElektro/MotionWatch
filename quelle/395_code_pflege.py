#@ MoveEye – Teil 395: Code-Pflege im Selbsttest – fehlende Übersetzungen (fr / it / rm), alte Einstellungen nur zum Übernehmen (MIGRATE_ONLY). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: alle (keine sichere Zuordnung)
#@ Einstieg: SELFTEST_EXTRA (jeder Teil hängt seine …_selftest an), i18n_missing()
#@ Überschreibt: –
#@ Startet: –
#@ Tests: dienst_selftest, i18n_selftest, migrate_only_selftest, log_quiet_selftest, log_lock_selftest, outbox_once_selftest, blur_fail_selftest, rec_delete_selftest, cleanup_stuck_selftest, hardware_loop_selftest
#@ Entscheide: Selbsttest bricht ab, wenn ein benutzter Text in fr / it / rm fehlt
# ----------------------------------------------------------------------------
# 2.98.18 (Wunsch Besitzer, Code-Pflege):
#   - Übersetzungen: welche sichtbaren Texte (tr() / trf() im Programm, t() und data-i18n in den Webseiten, die Beschriftungen
#     der Einstellungen) haben auf Französisch / Italienisch / Romanisch noch keine Übersetzung? Bis 3.77 nur eine Warnung
#     (es erscheint dann Englisch (fr / it) bzw. Deutsch (rm)). Seit die Lücken geschlossen sind (Teil 639zzm, Prüfung
#     Punkt 7), ist ein fehlender Text ein Fehler des Selbsttests: gezählt wird pro Sprache genau wie vorher, die Meldung
#     nennt die Texte. Neue Texte gehören mit allen fünf Sprachen in die Tabelle _HX… des eigenen Teils.
#   - MIGRATE_ONLY (020): alte Schlüssel, die nur noch aus Dateien älterer Versionen gelesen werden, stehen nirgends sonst
#     (nicht in CFG, nicht in den Einstellungs-Listen, nicht in der Sicherung / dem Diagnose-Paket).
# Zusätzliche Prüfungen des Selbsttests stehen in SELFTEST_EXTRA (self_test in 390 ruft sie nach den eigenen auf).
# ----------------------------------------------------------------------------
SELFTEST_EXTRA = []                                         # [(name, function)] - like chk() in self_test (390)

_I18N_PY = re.compile(r"""(?<![\w.])(?:tr|trf)\(\s*((?:"(?:[^"\\\n]|\\.)*"|'(?:[^'\\\n]|\\.)*'))\s*[,)]""")
_I18N_JS = re.compile(r"""(?<![\w.$])t\(\s*((?:"(?:[^"\\\n]|\\.)*"|'(?:[^'\\\n]|\\.)*'))\s*[,)]""")
_I18N_ATTR = re.compile(r"""data-i18n(?:-ph)?=\\?"([^"\\]+)\\?\"""")
# not texts: a key that only exists to test «unknown text» (639zzl), and attributes put together in Python
# ('<small data-i18n="' + NAME + '">' - the text itself is checked where NAME is defined, 639zzo)
I18N_NOT_TEXTS = {"no such text 123"}
_I18N_CODE = re.compile(r"""^['"] \+ \w+ \+ ['"]$""")


def i18n_used_keys(src=None):
    """the English texts the program shows: tr() / trf() (Python), t() and data-i18n (web pages), the settings labels"""
    import ast as _ast
    import html as _html
    if src is None:
        src = zd_source()                                   # with the literals of the data zip (012)
    keys = set()
    for rx in (_I18N_PY, _I18N_JS):
        for m in rx.finditer(src):
            try:
                s = _ast.literal_eval(m.group(1))
            except (ValueError, SyntaxError):
                continue
            if isinstance(s, str):
                keys.add(s)
    for m in _I18N_ATTR.finditer(src):
        keys.add(_html.unescape(m.group(1)))
    for lst in (TOGGLES, SLIDERS, TEXTS):
        keys.update(x[2] for x in lst)
    keys.update(SECTIONS)
    return {k for k in keys if re.search(r"[A-Za-z]{2}", k) and "{" not in k[:1] and k not in I18N_NOT_TEXTS
            and not _I18N_CODE.search(k)}


def i18n_missing(langs=("fr", "it", "rm"), src=None):
    """{lang: sorted list of the used texts without a translation in TRX[lang]}"""
    keys = i18n_used_keys(src)
    return {L: sorted(k for k in keys if not TRX.get(L, {}).get(k)) for L in langs}


def i18n_selftest():
    """every text in use has a French, an Italian and a Romansh translation (a failure since 639zzm; before: a warning)"""
    miss = i18n_missing()
    n = len(i18n_used_keys())
    if not any(miss.values()):
        return f"{n} texts, all translated"
    out = [f"{n} texts; without translation:"]
    for L, ks in miss.items():
        if ks:
            out.append(f"   {L}: {len(ks)} – " + " · ".join(repr(k[:50]) for k in ks[:20]))
    if ZD_FILE and not ZD["ok"]:                            # without the data zip the tables fr / it / rm are not there (012)
        return "\n".join(out + ["   (not judged: the data file is missing)"])
    raise AssertionError("\n".join(out + ["   add them in all five languages to the table _HX… of the part that shows the text"]))


def migrate_only_selftest():
    """the keys only taken over from old files are nowhere else; and an old file is still taken over"""
    lists = {x[1] for x in TOGGLES + SLIDERS + TEXTS}
    bad = [k for k in MIGRATE_ONLY if k in CFG or k in DEFAULTS or k in lists or k in SIMPLE_KEYS]
    assert not bad, f"MIGRATE_ONLY keys still in CFG / the settings lists: {bad}"
    assert not any(k in settings_data()["cfg"] for k in MIGRATE_ONLY), "MIGRATE_ONLY key in the saved settings"
    keep = {k: CFG.get(k) for k in ("weekrep_sim", "presence_back")}
    try:
        CFG["weekrep_sim"] = True; CFG["presence_back"] = "ask"
        nachlauf_migrate({"simweek_on": False, "back_ask": False, "presence_auto": False})
        assert CFG["weekrep_sim"] is False and CFG["presence_back"] == "none", "old file not taken over"
    finally:
        CFG.update(keep)
    return f"{len(MIGRATE_ONLY)} old keys only for taking over: " + ", ".join(sorted(MIGRATE_ONLY))


SELFTEST_EXTRA.append(("Old settings only for taking over (MIGRATE_ONLY)", migrate_only_selftest))
SELFTEST_EXTRA.append(("Translations fr / it / rm (texts in use)", i18n_selftest))
SELFTEST_EXTRA.append(("Autostart: one unit for user and system service, starter moveeye_start.py (140)", dienst_selftest))


def log_quiet_selftest():
    """5.18.0 «Stille Fehler aufräumen» (020): one line per place, then quiet for QUIET_EVERY, secrets masked, never raises."""
    lines = []
    _lg = globals()["log_event"]; keep = dict(_QUIET["seen"])
    globals()["log_event"] = lambda k, t: lines.append((k, t))
    try:
        _QUIET["seen"].clear()
        e = ValueError("no answer from https://user:geheim@host.example/x?token=abc123&a=1")
        assert log_quiet("selftest.a", e) is True and len(lines) == 1, lines
        assert "geheim" not in lines[0][1] and "abc123" not in lines[0][1] and "***" in lines[0][1], lines[0][1]
        assert lines[0][0] == "sys" and "Quiet error (selftest.a): ValueError" in lines[0][1]
        for _ in range(50):
            assert log_quiet("selftest.a", e) is False                   # the throttle: the same place stays quiet
        assert len(lines) == 1 and _QUIET["seen"]["selftest.a"][1] == 50
        assert log_quiet("selftest.b", KeyError("x")) is True and len(lines) == 2   # another place: its own line
        assert log_quiet("selftest.n", OSError("down"), net_ok=True) is False and len(lines) == 2   # network expected
        _QUIET["seen"]["selftest.a"][0] -= QUIET_EVERY + 1                 # 10 min later: one line with the count
        assert log_quiet("selftest.a", e) is True and "+50x" in lines[-1][1], lines[-1]
        assert len(quiet_text(RuntimeError("y" * 500))) <= 140
        gone = FileNotFoundError(2, "No such file or directory", "/home/somebody/x/list.json")   # 5.23.0: gone_ok
        assert log_quiet("selftest.g", gone, gone_ok=True) is False and len(lines) == 3, lines
        assert log_quiet("selftest.g", PermissionError(13, "Permission denied", gone.filename), gone_ok=True) is True and len(lines) == 4, lines
        assert "list.json" in lines[-1][1] and "somebody" not in lines[-1][1], lines[-1]             # no folders (user name)
        for e2 in (subprocess.TimeoutExpired(["ffmpeg", "location=+46.9"], 5), ValueError("bad url https://push.example/my-channel"),
                   ValueError("refused for me@mail.example at 192.168.7.8, AA:BB:CC:DD:EE:FF")):
            assert not any(x in quiet_text(e2) for x in ("+46.9", "my-channel", "me@mail", "192.168", "AA:BB")), quiet_text(e2)
        globals()["log_event"] = lambda k, t: 1 / 0                        # even a broken log does not raise
        assert log_quiet("selftest.c", e) is False
        return "once per place, then quiet for 10 min (+count), net_ok, gone_ok, secrets and private data masked, never raises"
    finally:
        globals()["log_event"] = _lg
        _QUIET["seen"].clear(); _QUIET["seen"].update(keep)


SELFTEST_EXTRA.append(("Quiet errors into the log, throttled (020 log_quiet)", log_quiet_selftest))


def log_lock_selftest():
    """5.23.0 (020): log_event with LOCK held by the caller itself waits LOG_LOCK_S, not for good; the line is not lost"""
    keep, t0 = globals()["LOG_LOCK_S"], time.monotonic()
    globals()["LOG_LOCK_S"] = 0.05
    try:
        with LOCK:
            log_event("sys", "selftest lock 1")
        assert not any(e["text"] == "selftest lock 1" for e in STATE["events"]) and time.monotonic() - t0 < 5
        log_event("sys", "selftest lock 2")
        assert [e["text"] for e in STATE["events"][:2]] == ["selftest lock 2", "selftest lock 1"], STATE["events"][:2]
        assert LOCK.acquire(timeout=1); LOCK.release()
        return "waits shortly, then goes on; the line comes with the next one"
    finally:
        globals()["LOG_LOCK_S"] = keep
        STATE["events"][:] = [e for e in STATE["events"] if not str(e["text"]).startswith("selftest lock")]


SELFTEST_EXTRA.append(("Log: a caller that holds LOCK does not hang (020 log_event)", log_lock_selftest))


def _st_no_remove(match):
    """os.remove that refuses the files whose path contains «match» (a full / read-only / foreign folder)"""
    real = os.remove

    def rm(p, *a, **k):
        if match in str(p):
            raise PermissionError(13, "Permission denied", str(p))
        return real(p, *a, **k)
    return real, rm


def outbox_once_selftest():
    """5.23.0 (060): a message that went out is never sent again, also when its file cannot be deleted and after a restart"""
    class _Stop(BaseException):
        pass

    sent, pics, rounds = [], [], {"n": 0}

    class N:
        def _send_main(self, p, jpg, fname):
            sent.append(p["title"]); return 200, "test"

        def _send_pic(self, p, jpg, fname):               # the picture follows on its own, once
            pics.append((p["title"], jpg)); return True

    class W:
        notifier = N()
    names = ("DATA_DIR", "log_event", "log_quiet", "beat", "sim_net_down")
    keep = {k: globals()[k] for k in names}; kw, ks, slp = WATCH_REF.get("w"), dict(OUTBOX), time.sleep
    conf, net, d = Notifier.__dict__["main_configured"], STATE.get("net"), tempfile.mkdtemp(prefix="mw-ob-")
    real, rm = _st_no_remove("outbox" + os.sep)

    def sleep(s):
        rounds["n"] += s == 1.0
        if rounds["n"] >= 180:                            # three rounds of the loop
            raise _Stop()

    def run():
        rounds["n"] = 0
        try:
            outbox_loop()
        except _Stop:
            pass
    try:
        globals().update(DATA_DIR=d, log_event=lambda *a: None, log_quiet=lambda *a, **k: True, beat=lambda *a, **k: None, sim_net_down=lambda: False)
        Notifier.main_configured = staticmethod(lambda: True); STATE["net"] = {"online": True}
        WATCH_REF["w"] = W(); OUTBOX.update(sent=None, kick=False); time.sleep = sleep
        outbox_add({"title": "one"}, b"x", "a.jpg")
        assert outbox_count() == 1
        os.remove = rm
        run()
        assert sent == ["one"] and pics == [("one", b"x")], (sent, pics)     # three rounds, the file is still there
        assert len([f for f in os.listdir(_outbox_dir()) if f.endswith(".json")]) == 1 and outbox_count() == 0
        OUTBOX["sent"] = None                             # restart: only the file knows
        run()
        assert sent == ["one"], sent
        os.remove = real
        run()                                             # it can be deleted at last: gone, nothing remembered any more
        assert sent == ["one"] and not os.listdir(_outbox_dir()) and not _outbox_sent(), os.listdir(_outbox_dir())
        with open(os.path.join(d, "outbox_sent.json")) as f:
            assert json.load(f) == []
        slp(0.002); outbox_add({"title": "two"}, None, "b.jpg"); run()
        assert sent == ["one", "two"] and len(pics) == 1 and not os.listdir(_outbox_dir())      # the normal way as before
        return "sent once although the file stays, also after a restart; normal messages as before"
    finally:
        os.remove, time.sleep = real, slp
        Notifier.main_configured = conf; STATE["net"] = net; WATCH_REF["w"] = kw
        globals().update(keep); OUTBOX.clear(); OUTBOX.update(ks)
        shutil.rmtree(d, ignore_errors=True)


SELFTEST_EXTRA.append(("Outbox: a sent message never goes out twice (060)", outbox_once_selftest))


def blur_fail_selftest():
    """5.23.0 (375 / 370 / 584): faces cannot be pixelated -> no picture leaves the device, with a hint; else as before"""
    names = ("_faceblur_init", "log_event", "log_quiet")
    keep = {k: globals()[k] for k in names}; fb, fx, bl, lg = dict(FACEBLUR), dict(FBX), CFG.get("share_blur_faces"), CFG.get("share_logo")

    class Bad:
        def detectMultiScale(self, *a, **k):
            raise cv2.error("selftest")

    class Good:
        def detectMultiScale(self, *a, **k):
            return []
    img = np.full((240, 320, 3), 90, np.uint8); jpg = cv2.imencode(".jpg", img)[1].tobytes(); lines = []
    try:
        globals().update(_faceblur_init=lambda: None, log_event=lambda k, t: lines.append(t), log_quiet=lambda *a, **k: True)
        CFG.update(share_blur_faces=True, share_logo=False)
        FACEBLUR.update(casc=Bad(), prof=None, hog=None, net=None, how="faces")
        assert faces_blur_jpg(jpg) is None and share_jpg(jpg) is None and faces_blur_jpg(b"no picture") is None
        assert _fbx_jpg(img) is None and "without the picture" in lines[-1], lines
        FBX["shot"] = None
        assert fbx_shot_note("de").startswith("Das Bild wurde NICHT") and fbx_shot_note("fr") != fbx_shot_note("en")
        FACEBLUR.update(casc=None, how="+persons", hog=type("H", (), {"detectMultiScale": Bad.detectMultiScale})())
        assert share_jpg(jpg) is None                     # the only detector fails
        FACEBLUR.update(hog=None, how="")
        assert _fbx_jpg(img) is None                      # feedback promises «faces pixelated»: no detector, no picture
        assert share_jpg(jpg) is None and str(BlurError()) == BLUR_NONE and share_video("/x/person_a.mp4") == (None, BLUR_NONE)
        FACEBLUR["tried"] = True; am = globals()["ai_model_paths"]; globals()["ai_model_paths"] = lambda: (None, None)
        try:
            it = [x for x in health_check("de")["items"] if x["id"] == "share"]
            assert it and "Gesichts-Erkenner" in it[0]["text"] and "KI-Modell" in it[0]["tip"], it
            assert len({tr_err(BLUR_NONE, x) for x in ("de", "fr", "it", "rm", "en")}) == 5
        finally:
            globals()["ai_model_paths"] = am
        FACEBLUR.update(casc=Good(), how="faces")
        assert faces_blur_jpg(jpg) == jpg and share_jpg(jpg) and _fbx_jpg(img) and not fbx_shot_note("de")   # nobody in it: as before
        CFG["share_blur_faces"] = False
        FACEBLUR.update(casc=Bad())
        assert faces_blur_jpg(jpg) == jpg                 # switched off by the owner: as before
        return "no picture without pixelated faces (share, feedback), hint in 5 languages"
    finally:
        globals().update(keep); FACEBLUR.clear(); FACEBLUR.update(fb); FBX.clear(); FBX.update(fx)
        CFG.update(share_blur_faces=bl, share_logo=lg)


SELFTEST_EXTRA.append(("Pictures: faces not pixelated = not shared (375 / 584)", blur_fail_selftest))


def rec_delete_selftest():
    """5.23.0 (430 / 578): only what is really gone counts as deleted"""
    d, kd = tempfile.mkdtemp(prefix="mw-del-"), CFG.get("record_dir"); lines = []
    kl, kq = globals()["log_event"], globals()["log_quiet"]
    real, rm = _st_no_remove("person_b.mp4"); mb = STATE.get("rec_dir_mb")
    try:
        globals().update(log_event=lambda k, t: lines.append(t), log_quiet=lambda *a, **k: True)
        CFG["record_dir"] = d; os.makedirs(os.path.join(d, ".cache"))
        for n in ("person_a.mp4", "person_a.jpg", "person_b.mp4", "person_c.mp4", ".cache/person_a.faces.share.mp4"):
            with open(os.path.join(d, n), "wb") as f:
                f.write(b"x")
        os.remove = rm
        r = rec_delete(["person_a.mp4", "person_b.mp4"])
        assert r == (1, 1) and "could NOT" in lines[-1], (r, lines)
        assert not os.listdir(os.path.join(d, ".cache")) and os.path.exists(os.path.join(d, "person_b.mp4"))
        r = sx_rec_wipe(True, "selftest")
        assert r == (1, 0, 1) and "1 could NOT be deleted" in lines[-1], (r, lines)
        assert "nicht löschen" in sx_wipe_text(*r, "de") and "löschen" not in sx_wipe_text(1, 0, 0, "de").replace("gelöscht", "")
        os.remove = real
        assert sx_rec_wipe(True, "selftest") == (1, 0, 0)
        return "(deleted, failed) honest, pixelated copies go too"
    finally:
        os.remove = real; CFG["record_dir"] = kd; STATE["rec_dir_mb"] = mb
        globals().update(log_event=kl, log_quiet=kq)
        shutil.rmtree(d, ignore_errors=True)


SELFTEST_EXTRA.append(("Recordings: only really deleted ones are counted (430 / 578)", rec_delete_selftest))


def cleanup_stuck_selftest():
    """5.23.0 (067 / 410 / 220 / 420): a file that cannot be deleted does not stop the making of room; one push a day"""
    class N:
        def __init__(self):
            self.t = []

        def info(self, text, **k):
            self.t.append(text); return True

    class W:
        notifier = N()
    names = ("DATA_DIR", "log_event", "log_quiet", "rec_limit_gb")
    keep = {k: globals()[k] for k in names}; kc = {k: CFG.get(k) for k in ("record_dir", "timelapse_max_gb", "timelapse_daily", "loop_hours")}
    d, kw, kcl, mb, now = tempfile.mkdtemp(prefix="mw-cl-"), WATCH_REF.get("w"), dict(CLEANUP), STATE.get("rec_dir_mb"), time.time()
    real, rm = _st_no_remove("stuck"); lines = []; w = W()

    def mk(p, age, size=1000):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "wb") as f:
            f.write(b"x" * size)
        os.utime(p, (now - age, now - age))
    try:
        globals().update(DATA_DIR=d, log_event=lambda k, t: lines.append(t), log_quiet=lambda *a, **k: True, rec_limit_gb=lambda: 2500 / 1024 ** 3)
        CFG["record_dir"] = d; WATCH_REF["w"] = w; CLEANUP.update(areas={}, push_t=None)
        mk(os.path.join(d, "stuck_a.mp4"), 900); mk(os.path.join(d, "stuck_a.json"), 900, 2)
        for i, n in enumerate(("b", "c", "d", "e")):
            mk(os.path.join(d, f"person_{n}.mp4"), 800 - 100 * i)
        os.remove = rm
        watch = MotionWatch.__new__(MotionWatch); watch.rec_name = ""
        watch.cleanup_recordings()
        left = sorted(f for f in os.listdir(d) if f.startswith(("person", "stuck")))
        assert left == ["person_d.mp4", "person_e.mp4", "stuck_a.json", "stuck_a.mp4"], left      # b, c went although a is stuck
        assert len(w.notifier.t) == 1 and any("could NOT" in x for x in lines), (w.notifier.t, lines)
        n_log = len(lines); watch.cleanup_recordings()
        assert len(w.notifier.t) == 1 and len(lines) == n_log      # again: no second push, no second line
        CLEANUP.update(areas={}, push_t=None); cleanup_report("recordings", 1)
        assert len(w.notifier.t) == 1                               # restart: the file remembers the day
        CLEANUP["push_t"] = now - 90000; cleanup_report("recordings", 1)
        assert len(w.notifier.t) == 2                               # the next day once more
        # time-lapse: the oldest photo is stuck, the next ones go
        tl = tl_dir()
        for i in range(4):
            mk(os.path.join(tl, f"tl_20261201_12000{i}.jpg"), 500 - i)
        real2, rm2 = _st_no_remove("120000.jpg"); os.remove = rm2
        CFG.update(timelapse_max_gb=1500 / 1024 ** 3, timelapse_daily=False); tl_cleanup()
        assert sorted(tl_photos()) == ["tl_20261201_120000.jpg", "tl_20261201_120003.jpg"], tl_photos()
        # continuous recording: too old, one piece stuck
        os.remove = rm
        for n in ("a_stuck.mp4", "b.mp4", "c.mp4"):
            mk(os.path.join(loop_dir(), "2026-12-01", n), 90000)
        lr = LoopRecorder.__new__(LoopRecorder); lr.last_clean = 0.0; lr.cur = ""; CFG["loop_hours"] = 1
        getattr(LoopRecorder, "_clean")(lr)
        assert os.listdir(os.path.join(loop_dir(), "2026-12-01")) == ["a_stuck.mp4"] and len(w.notifier.t) == 2
        return "skipped, the others go; log once, one push a day, also after a restart"
    finally:
        os.remove = real; CFG.update(kc); WATCH_REF["w"] = kw; CLEANUP.clear(); CLEANUP.update(kcl); STATE["rec_dir_mb"] = mb
        globals().update(keep)
        shutil.rmtree(d, ignore_errors=True)


SELFTEST_EXTRA.append(("Making room: a stuck file does not block the others (067 / 410)", cleanup_stuck_selftest))


def hardware_loop_selftest():
    """5.19.0 (080): an unexpected error in one round does not end the hardware thread; «Light error» at most once a minute"""
    lines, n = [], {"k": 0}
    _lg, _lq, _sl = globals()["log_event"], globals()["log_quiet"], time.sleep
    hw = Hardware.__new__(Hardware)

    class _Stop(BaseException):
        pass

    def once():
        n["k"] += 1
        if n["k"] >= 3:
            raise _Stop()
        raise RuntimeError("selftest")
    hw._loop_once = once
    globals()["log_event"] = lambda k, t: lines.append(t)
    globals()["log_quiet"] = lambda *a, **k: True
    wd = SRV.get("wd_started"); SRV["wd_started"] = True          # no watchdog thread for the test
    try:
        time.sleep = lambda s: None
        try:
            hw.loop()
        except _Stop:
            pass
        assert n["k"] == 3, n
        for _k in range(50):
            hw._light_err("x")
        assert lines == ["Light error: x"], lines[:3]
    finally:
        time.sleep = _sl
        globals()["log_event"], globals()["log_quiet"] = _lg, _lq
        SRV["wd_started"] = wd


SELFTEST_EXTRA.append(("Hardware thread goes on after an error, light error throttled (080)", hardware_loop_selftest))
