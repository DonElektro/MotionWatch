#@ MoveEye – Teil 145: Selbstheilung: Wächter für Kamera-Schleife, KI und Webseite, Neustart mit Bremse; Ampeln Speicherkarte und Selbstheilung. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: pidienst, programm, update
#@ Einstieg: selfheal_restart(), selfheal_allowed(), web_ok_state()
#@ Überschreibt: –
#@ Startet: _selfheal_waiter
#@ Tests: statusbox_selftest
#@ Entscheide: Selbstheilung (Besitzer 29.10.2026); Web-Wächter (01.12.2026: «zwei- bis dreimal über den Browser nicht erreichbar»)
# ----------------------------------------------------------------------------
# Self-healing (Besitzer, 29.10.2026). A watchdog thread looks every 15 s:
#  * camera loop: no sign of life (HEART) for 90 s - the loop hangs inside a camera call. Or the source says «connected»,
#    the loop runs, but no new frame came for 150 s. The reconnect of the camera loop (410: read_failures / _good_t) acts
#    after ~6 s; the watchdog only steps in when that did not help for minutes, so the two never fight.
#  * AI: switched on, model loaded, frames come, but the AI has not run for 5 minutes (status stuck) -> the AI is loaded
#    again (only that part); 3 times in an hour -> MoveEye restarts.
#  * web page: http(s)://127.0.0.1:<port>/sw.js (and the secure page, port + 1) does not answer 3 times in a row (every 10 s)
#    -> diagnosis, only the web server afresh; again within 10 minutes -> MoveEye restarts (01.12.2026, see WEBPROBE below).
# A restart uses the same path as the update / pause (save settings, finish the recording, os.execv, same PID - the
# autostart and the systemd watchdog stay happy). Brake: at least 5 minutes running (doubled after each restart, at most
# 1 hour), at most 2 restarts per hour and 6 per day (kept in <data>/selfheal.json, written only when it restarts). When
# the brake holds, it is logged and one push says so. After a restart the new run logs it and sends one info push.
# Never in tool mode, while paused, during an update or another restart. MOTIONWATCH_NO_SELFHEAL=1 switches it off.
# ----------------------------------------------------------------------------
SELFHEAL = {"on": os.environ.get("MOTIONWATCH_NO_SELFHEAL", "") != "1", "t0": time.time(), "web_fail": 0, "last": [], "ai_fix": deque(maxlen=10),
            "held": {}, "file": None, "started": False, "web_t": 0.0}
SELFHEAL_LOOP_S = 90.0                 # camera loop without a sign of life
SELFHEAL_FRAME_S = 150.0               # «connected», loop alive, but no new frame
SELFHEAL_AI_S = 300.0                  # the AI has not run although it should
SELFHEAL_WEB_FAILS = 3                 # probes in a row without an answer (every 10 s, WEBPROBE)
SELFHEAL_GRACE_S = 180.0               # after a start: the camera / simulator may take a while
SELFHEAL_PER_HOUR, SELFHEAL_PER_DAY = 2, 6
_SH_TEST = os.environ.get("MOTIONWATCH_SELFHEAL_TEST", "")   # tests only: «web» / «loop» pretend that part hangs, «timing»: only short times
if _SH_TEST:
    SELFHEAL_GRACE_S = float(os.environ.get("MOTIONWATCH_SELFHEAL_GRACE", "20"))


def _sh_file():
    return os.path.join(DATA_DIR, "selfheal.json")


def _sh_load():
    if SELFHEAL["file"] is None:
        try:
            with open(_sh_file()) as f:
                d = json.load(f)
            SELFHEAL["file"] = d if isinstance(d, dict) else {}
        except (OSError, ValueError):
            SELFHEAL["file"] = {}
    return SELFHEAL["file"]


def _sh_save(d):
    SELFHEAL["file"] = d
    try:
        tmp = _sh_file() + ".tmp"
        with open(tmp, "w") as f:
            json.dump(d, f)
        os.replace(tmp, _sh_file())
    except OSError as _qe:
        log_quiet("selfheal.save", _qe)


def selfheal_allowed(now=None):
    """(allowed, reason) - the brake: uptime, per hour, per day"""
    now = now or time.time()
    d = _sh_load()
    ts = [float(t) for t in (d.get("restarts") or []) if isinstance(t, (int, float)) and now - float(t) < 86400]
    hour = [t for t in ts if now - t < 3600]
    six = [t for t in ts if now - t < 6 * 3600]
    need = min(3600.0, 300.0 * (2 ** len(six)))          # 5 min, 10, 20, 40, 60 - a hang right after the start waits longer
    if _SH_TEST:
        need = SELFHEAL_GRACE_S
    up = now - SELFHEAL["t0"]
    if len(hour) >= SELFHEAL_PER_HOUR:
        return False, "max. %d restarts per hour" % SELFHEAL_PER_HOUR
    if len(ts) >= SELFHEAL_PER_DAY:
        return False, "max. %d restarts per day" % SELFHEAL_PER_DAY
    if up < need:
        return False, "running only %d s (needs %d s before a restart)" % (up, need)
    return True, ""


def _sh_note(part, what, held=False):
    SELFHEAL["last"].insert(0, {"t": time.time(), "part": part, "what": what, "held": held})
    del SELFHEAL["last"][10:]


def _sh_push(text):
    w = WATCH_REF.get("w")
    if w is None:
        return
    try:
        w.notifier.info(text, title="{name}: " + tr("Self-healing"))
    except Exception as _qe:
        log_quiet("push.selfheal", _qe)


def _sh_hold(part, why, reason):
    """a restart was needed but the brake holds: log it, one push per part and day"""
    k = part
    if time.time() - SELFHEAL["held"].get(k, 0) < 86400 and SELFHEAL["held"].get(k + "_r") == reason:
        return
    SELFHEAL["held"][k] = time.time(); SELFHEAL["held"][k + "_r"] = reason
    log_event("sys", f"Self-healing: {why} - no restart now ({reason})")
    _sh_note(part, why + " · " + "no restart now (limit)", True)
    if "per hour" in reason or "per day" in reason:
        _sh_push(tr(why) + " – " + tr("MoveEye did not restart again (limit reached). Please look at it."))


def selfheal_restart(part, why):
    """restart MoveEye (same process, same options) - only when the brake allows it"""
    ok, reason = selfheal_allowed()
    if not ok:
        _sh_hold(part, why, reason)
        return False
    if RESTART.get("pending"):
        return False
    RESTART["pending"] = "selfheal"
    now = time.time()
    d = dict(_sh_load())
    d["restarts"] = [t for t in (d.get("restarts") or []) if isinstance(t, (int, float)) and now - t < 86400] + [now]
    d["pending"] = {"t": now, "part": part, "why": why}
    _sh_save(d)
    log_event("sys", f"Self-healing: {why} - restarting MoveEye")

    def work():
        try:
            w = WATCH_REF.get("w")
            end = time.time() + 8.0
            while w is not None and getattr(w, "writer", None) is not None and time.time() < end and part != "loop":
                time.sleep(0.2)
            try:
                sound_stop(); talk_stop()
            except Exception:
                pass
            save_settings_now()
            _close_fds_on_exec()
            os.execv(sys.executable, [sys.executable, os.path.abspath(__file__)] + _base_args())
        except Exception as e:
            RESTART["pending"] = ""
            log_event("sys", f"Self-healing: restart failed: {e}"[:200])
    threading.Thread(target=work, daemon=True, name="selfheal-restart").start()
    return True


def _sh_after_start():
    """the run after a restart by the watchdog: log it and send one info push (when the messages work again)"""
    d = _sh_load()
    p = d.get("pending")
    if not isinstance(p, dict):
        return
    d = dict(d); d.pop("pending", None); _sh_save(d)
    why = str(p.get("why") or "")
    _sh_note(str(p.get("part") or ""), why + " · " + "restarted")
    log_event("sys", f"Self-healing: started again after «{why}»")
    time.sleep(45)
    _sh_push(tr("MoveEye restarted itself") + ": " + tr(why) + ". " + tr("Everything runs again."))


def _sh_busy():
    """moments in which nothing is judged"""
    try:
        if toolmode_on() or RESTART.get("pending") or PAUSING.get("on") or UPD_PROG.get("phase") or POWER.get("pending"):
            return True
    except NameError:
        pass
    return False


def _sh_web_probe(port=None, https=None, timeout=8.0):
    """does the own web page answer? any HTTP answer counts (also 401 / 404). None = no web page running"""
    import http.client
    web = globals().get("WEB")
    if web is None or not getattr(web, "serving", False):
        return None
    host = WEB_OPTS.get("bind") or "127.0.0.1"
    if host in ("0.0.0.0", "", "::"):
        host = "127.0.0.1"
    port = int(port or CFG["web_port"])
    https = WEB_OPTS.get("https") if https is None else https
    if _SH_TEST == "web":
        port = 1                                          # tests: nobody answers there
    try:
        if https:
            import ssl
            con = http.client.HTTPSConnection(host, port, timeout=timeout, context=ssl._create_unverified_context())
        else:
            con = http.client.HTTPConnection(host, port, timeout=timeout)
        con.request("GET", "/sw.js", headers={"User-Agent": "MoveEye-selfheal"})
        con.getresponse().read(64)
        con.close()
        return True
    except Exception:
        return False


# ---- Web-Wächter (Besitzer 01.12.2026: «zwei- bis dreimal über den Browser nicht erreichbar») ----------------------------
# A thread asks the own web page (and the secure page https, port + 1) every 10 s with a real HTTP request (5 s limit).
# 3 times in a row no answer -> a diagnosis into the log and <data>/diagnose/web_*.txt (threads with their stacks, open
# connections per state, live pictures, memory), then ONLY the web server starts afresh (camera, alarm, protection keep
# running). Is it again without an answer within 10 minutes -> MoveEye restarts (selfheal_restart: os.execv, same PID, the
# brake above). WEBPROBE feeds the status box on the Pi screen (639zzzzzzzs) and /api/state.
WEBPROBE = {"main": {}, "https": {}, "started": False, "web_restart": {}, "last_diag": "", "busy": False}
WEBPROBE_S = 10.0 if not _SH_TEST else 2.0
WEBPROBE_TIMEOUT_S = 5.0 if not _SH_TEST else 2.0
WEBPROBE_FAILS = SELFHEAL_WEB_FAILS
WEB_ONLY_AGAIN_S = 600.0               # a second hang within 10 min after «only the web page afresh» -> MoveEye restarts


def webprobe_targets():
    """[(which, port, https)] - the servers that run now"""
    out = []
    web = globals().get("WEB")
    if web is None or not getattr(web, "serving", False):
        return out
    out.append(("main", int(CFG["web_port"]), bool(WEB_OPTS.get("https"))))
    if STATE.get("https_port"):
        out.append(("https", int(STATE["https_port"]), True))
    return out


def webprobe_once():
    """one round: ask every server; returns {which: ok}"""
    res = {}
    for which, port, https in webprobe_targets():
        t0 = time.monotonic()
        ok = _sh_web_probe(port, https, WEBPROBE_TIMEOUT_S)
        if ok is None:
            continue
        e = WEBPROBE[which]
        e.update(t=time.time(), port=port, https=https, ms=int((time.monotonic() - t0) * 1000) if ok else None, ok=ok)
        e["fails"] = 0 if ok else int(e.get("fails") or 0) + 1
        if ok:
            e["ok_t"] = time.time()
        res[which] = ok
    return res


def web_ok_state():
    """True = every running server answered last time, False = one did not (red), None = not known yet / no web page"""
    vals = [e.get("ok") for e in (WEBPROBE["main"], WEBPROBE["https"]) if e.get("t") and time.time() - e["t"] < 60]
    if not vals:
        return None
    return all(vals)


def web_diag(why, which=""):
    """a diagnosis of the web page: into the log (short) and into <data>/diagnose/web_<time>.txt (long, the newest 5 stay)"""
    import traceback
    now = time.time()
    lines = ["MoveEye %s - web diagnosis %s" % (APP_VERSION, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
             "why: %s (%s)" % (why, which or "-"), "running for: %d s" % int(now - SELFHEAL["t0"])]
    for k in ("main", "https"):
        e = WEBPROBE.get(k) or {}
        if e:
            lines.append("probe %s: port %s ok=%s fails=%s last answer %s s ago" % (k, e.get("port"), e.get("ok"), e.get("fails"),
                         int(now - e["ok_t"]) if e.get("ok_t") else "never"))
    ths = threading.enumerate()
    names = {}
    for t in ths:
        n = re.sub(r"\d+", "#", t.name or "?")
        names[n] = names.get(n, 0) + 1
    lines.append("threads: %d - " % len(ths) + ", ".join("%s ×%d" % (k, v) for k, v in sorted(names.items(), key=lambda x: -x[1])[:25]))
    try:
        st_ = globals().get("STREAMS") or {}
        lines.append("live pictures (streams): %s of 16, per address: %s" % (st_.get("n"), dict(st_.get("ip") or {})))
        lines.append("viewers: %s · web_viewers %s" % (viewers_now(), STATE.get("web_viewers")))
    except Exception:
        pass
    ports = {int(e.get("port")) for e in (WEBPROBE["main"], WEBPROBE["https"]) if e.get("port")}
    try:
        names_ = {"01": "ESTABLISHED", "02": "SYN_SENT", "03": "SYN_RECV", "04": "FIN_WAIT1", "05": "FIN_WAIT2", "06": "TIME_WAIT",
                  "07": "CLOSE", "08": "CLOSE_WAIT", "09": "LAST_ACK", "0A": "LISTEN", "0B": "CLOSING"}
        for port in sorted(ports):
            cnt = {}; backlog = ""
            for fn in ("/proc/net/tcp", "/proc/net/tcp6"):
                try:
                    with open(fn) as f:
                        next(f)
                        for ln in f:
                            c = ln.split()
                            if int(c[1].rsplit(":", 1)[1], 16) != port:
                                continue
                            stt = names_.get(c[3], c[3])
                            cnt[stt] = cnt.get(stt, 0) + 1
                            if stt == "LISTEN":
                                backlog = " (waiting to be accepted: %d)" % int(c[4].split(":")[1], 16)
                except OSError:
                    pass
            lines.append("connections port %d: %s%s" % (port, ", ".join("%s %d" % kv for kv in sorted(cnt.items())) or "none", backlog))
    except Exception as e:
        lines.append("connections: %s" % e)
    try:
        lines.append("open files: %d" % len(os.listdir("/proc/self/fd")))
        with open("/proc/self/status") as f:
            lines += [ln.strip() for ln in f if ln.startswith(("VmRSS", "VmHWM", "Threads"))]
        with open("/proc/meminfo") as f:
            lines += [ln.strip() for ln in f if ln.startswith(("MemAvailable", "SwapFree"))]
        lines.append("load: %s" % " ".join("%.2f" % x for x in os.getloadavg()))
    except Exception:
        pass
    lines.append("")
    frames = sys._current_frames()
    for t in ths:
        fr = frames.get(t.ident)
        if fr is None:
            continue
        lines.append("--- thread %s (%s)" % (t.name, "daemon" if t.daemon else "main"))
        lines += [x.rstrip() for x in traceback.format_stack(fr)[-12:]]
    text = "\n".join(lines)
    path = ""
    try:
        d = os.path.join(DATA_DIR, "diagnose"); os.makedirs(d, exist_ok=True)
        path = os.path.join(d, "web_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".txt")
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        old = sorted(x for x in os.listdir(d) if x.startswith("web_") and x.endswith(".txt"))
        for x in old[:-5]:
            os.remove(os.path.join(d, x))                   # only the own diagnosis files, the newest 5 stay
    except OSError:
        path = ""
    WEBPROBE["last_diag"] = path
    log_event("sys", ("Web watchdog: %s - %s; diagnosis: %s" % (why, " · ".join(lines[3:9]), path or "-"))[:900])
    return text


def web_restart_only(which):
    """start only this web server afresh (the old one: stop accepting, close the socket); camera and alarm keep running"""
    e = WEBSRV.get(which) if "WEBSRV" in globals() else None
    if not e:
        return False
    srv = e["srv"]
    try:
        srv._BaseServer__shutdown_request = True              # serve_forever ends at its next round
        srv.socket.close()
    except Exception:
        pass

    def work():
        end = time.time() + 20
        while time.time() < end:
            try:
                new = web_make_server(e["bind"], e["port"], e["app"], e["ctx"])
            except OSError:
                time.sleep(0.5); continue
            log_event("web", f"Web watchdog: the web page ({which}, port {e['port']}) started afresh")
            web_serve(which, e["bind"], e["port"], e["app"], e["ctx"], new)
            return
        log_event("web", f"Web watchdog: port {e['port']} stays busy - the web page ({which}) could not start afresh")
    threading.Thread(target=work, daemon=True, name="web-" + which).start()
    WEBPROBE["web_restart"][which] = time.time()
    WEBPROBE[which]["fails"] = 0
    _sh_note("web", "The web page did not answer · web page started afresh")
    return True


def webwatch_decide(now=None):
    """after a probe round: 3 × no answer -> diagnosis + only the web page afresh; again within 10 min -> MoveEye restarts"""
    now = now or time.time()
    if not SELFHEAL["on"] or now - SELFHEAL["t0"] < SELFHEAL_GRACE_S or _sh_busy():
        return ""
    for which in ("main", "https"):
        e = WEBPROBE[which]
        if int(e.get("fails") or 0) < WEBPROBE_FAILS:
            continue
        again = now - WEBPROBE["web_restart"].get(which, 0) < WEB_ONLY_AGAIN_S
        web_diag("no answer %d × in a row" % e["fails"] + (" (again after a fresh start of the web page)" if again else ""), which)
        if not again and web_restart_only(which):
            return "web_only"
        e["fails"] = 0
        selfheal_restart("web", "The web page did not answer")
        return "web"
    return ""


def webprobe_loop():
    while True:
        try:
            webprobe_once()
            webwatch_decide()
        except Exception as e:
            print(f"web watchdog: {e}")
        time.sleep(WEBPROBE_S)


def webprobe_start():
    if WEBPROBE["started"]:
        return
    WEBPROBE["started"] = True
    threading.Thread(target=webprobe_loop, daemon=True, name="webprobe").start()


def selfheal_check():
    """one round of the watchdog; returns what it found (for tests)"""
    w = WATCH_REF.get("w")
    now = time.time()
    if w is None or not SELFHEAL["on"] or now - SELFHEAL["t0"] < SELFHEAL_GRACE_S or _sh_busy():
        SELFHEAL["web_fail"] = 0
        return ""
    # --- the camera loop
    hb = now - HEART["t"] + (1000 if _SH_TEST == "loop" else 0)
    if hb > SELFHEAL_LOOP_S:
        selfheal_restart("loop", "The camera loop hung")
        return "loop"
    src = str(STATE.get("source_status") or "")
    good = float(getattr(w, "_good_t", 0.0) or 0.0)
    if src == "connected" and w.cap is not None and good and now - good > SELFHEAL_FRAME_S:
        selfheal_restart("frames", "No new pictures although the camera is connected")
        return "frames"
    # --- the AI (only the part)
    ai = getattr(w, "ai", None)
    if (ai is not None and getattr(ai, "net", None) is not None and CFG.get("ai_enabled") and CFG.get("detection_on", True)
            and not DEMO.get("on") and not helper_ready() and good and now - good < 10):
        last = float(getattr(ai, "_last_run", 0.0) or 0.0)
        since = SELFHEAL.get("ai_since") or now
        SELFHEAL["ai_since"] = since
        if now - max(last, since) > SELFHEAL_AI_S:
            recent = [t for t in SELFHEAL["ai_fix"] if now - t < 3600]
            if len(recent) >= 3:
                selfheal_restart("ai", "The AI got stuck again and again")
                return "ai_restart"
            SELFHEAL["ai_fix"].append(now); SELFHEAL["ai_since"] = now
            log_event("ai", "Self-healing: the AI was stuck - loading it again")
            _sh_note("ai", "The AI was stuck · loaded again")
            try:
                w.ai = AIDetector()
            except Exception as e:
                log_event("ai", f"Self-healing: AI could not be loaded again: {e}"[:200])
            if len(recent) == 0:
                _sh_push(tr("The AI was stuck and was loaded again."))
            return "ai"
    else:
        SELFHEAL["ai_since"] = None
    # --- the web page: its own thread (webprobe_loop, every 10 s, 3 × -> web page afresh, then MoveEye) - 01.12.2026
    webprobe_start()
    return ""


def selfheal_loop():
    threading.Thread(target=_sh_after_start, daemon=True, name="selfheal-note").start()
    while True:
        time.sleep(15 if not _SH_TEST else 5)
        try:
            sdcard_tick()
            selfheal_check()
        except Exception as e:
            print(f"self-healing: {e}")


def selfheal_start():
    """started once the camera loop object exists (from the health wrapper or the first look)"""
    if SELFHEAL["started"]:
        return
    SELFHEAL["started"] = True
    threading.Thread(target=selfheal_loop, daemon=True, name="selfheal").start()


def _selfheal_waiter():
    """the program starts its parts in 640; this waits until the camera loop object exists (never in the self-test)"""
    for _ in range(600):
        time.sleep(1.0)
        # 4.66.0: WATCH_REF comes only in part 440 - on a slow start it may not exist yet after 1 s (NameError killed this thread)
        try:
            ready = (globals().get("WATCH_REF") or {}).get("w") is not None
        except Exception:
            ready = False
        if ready:
            selfheal_start()
            return


if not SELFTEST_MODE:                                   # 4.71.0: never with --self-test / --make-manifest (010)
    threading.Thread(target=_selfheal_waiter, daemon=True, name="selfheal-wait").start()


def selfheal_health_item(L):
    T = lambda x: tr(x, L)
    if not SELFHEAL["on"]:
        return {"id": "selfheal", "icon": "🩹", "title": T("Self-healing"), "level": "off", "text": T("off"), "tip": ""}
    day = [x for x in SELFHEAL["last"] if time.time() - x["t"] < 86400]
    if not day:
        return {"id": "selfheal", "icon": "🩹", "title": T("Self-healing"), "level": "ok", "text": T("watching camera, AI and web page"), "tip": ""}
    x = day[0]
    held = bool(x.get("held"))
    return {"id": "selfheal", "icon": "🩹", "title": T("Self-healing"), "level": "bad" if held else "warn",
            "text": datetime.fromtimestamp(x["t"]).strftime("%H:%M") + " " + " · ".join(T(p) for p in x["what"].split(" · ")) + (f" (+{len(day) - 1})" if len(day) > 1 else ""),
            "tip": T("If it happens again: send the diagnosis package (Settings → Help).")}


# ---- the self-check shows the two traffic lights above: health_check (120) calls sdcard_health_item and selfheal_health_item
