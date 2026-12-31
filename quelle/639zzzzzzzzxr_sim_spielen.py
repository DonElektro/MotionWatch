#@ MoveEye – Teil 639zzzzzzzzxr: Spielen am Simulator mit dem Game-Controller am Pi – solange die Sim-Ansicht ein Spiel oder eine Geschichte zeigt, gehen alle Eingaben roh an den Simulator (seine Belegung gilt, Start = Pause); sonst steuert der zweite Stick den Mover (Besitzer 30.12.2026, Nr. moveeye-7, Punkte 10 und 11). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: hardware, simulator, programm
#@ Einstieg: _639zzzzzzzzxr_routes() (ROUTE_HOOKS: /api/simplay), _ra_639zzzzzzzzxr_simplay() (ROLE_HOOKS: wie /api/sim), simplay_say(),
#@    _simplay_event() / _simplay_tick() / _simplay_wait() / _simplay_close() (PADPI_…_HOOKS aus 639zzzzzzzzx), _simplay_loop() (Sender)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/sim_spielen_test.py, werkzeuge/controller_pi_test.py, simplay_selftest
#@ Entscheide: Controller auf beiden Wegen (am Handy / iPad oder direkt am Pi), im Spiel gilt die Belegung des Simulators, ausserhalb Kopf und Mover;
#@    der Schutz kommt in keiner Aktion vor (Besitzer 30.12.2026, Nr. moveeye-7; Schutz: 07.12.2026)
# ----------------------------------------------------------------------------
# * Die Sim-Ansicht (639zt) meldet sich alle 1.5 s: POST /api/simplay {"m": "play" | "view" | ""}. Kommt 4 s nichts, ist es vorbei
#   (Handy gesperrt, Seite zu): der Controller am Pi ist wieder der gewohnte. Antwort: {"pi": Controller am Pi verbunden}.
# * «play»: PADPI_EVENT_HOOKS nimmt jedes Ereignis (keine MoveEye-Aktion), ein eigener Faden schickt Sticks und Tasten an den Simulator
#   (Befehl «pad», gleiche Form wie der Controller im Browser, 470 simPadLink): bei Änderung sofort (höchstens 25/s), gehalten alle 0.25 s
#   (der Simulator lässt nach 0.6 s los), am Ende einmal alles losgelassen. Der Lese-Faden wartet nie auf das Netz.
# * «view»: der Kopf wie immer (639zzzzzzzzx), dazu der andere Stick = Mover (mover_drive), nur wenn einer da ist.
# * «An PS5» (639zzzzzzzzxp / xq) geht vor: läuft es, bekommt der Simulator nichts.
# * Der Schutz wird nie berührt: es gibt nur den Befehl «pad» und den Mover.
# ----------------------------------------------------------------------------
SIMPLAY_PY = r'''
SIMPLAY_TTL = 4.0                    # no word from the Sim-Ansicht for this long = over
SIMPLAY_MIN = 0.04                   # at most 25 messages per second to the simulator
SIMPLAY_HOLD = 0.25                  # something held, unchanged: again after this (the simulator lets go after 0.6 s)
SIMPLAY_ORDER = ("a", "b", "x", "y", "l1", "r1", "l2", "r2", "select", "start", "l3", "r3", "up", "down", "left", "right", "ps")
SIMPLAY = {"m": "", "t": 0.0, "was": False, "thread": None, "wake": threading.Event(), "sent": 0, "mover": False, "mover_t": 0.0}
SIMPLAY_LOCK = threading.Lock()


def simplay_mode(now=None):
    """«play» | «view» | "" – what the Sim-Ansicht of some device shows at the moment"""
    if not SIMPLAY["m"] or (now or time.time()) - SIMPLAY["t"] > SIMPLAY_TTL or not CFG.get("sim_on"):
        return ""
    return SIMPLAY["m"]


def simplay_active(now=None):
    """the controller at the Pi plays in the simulator (the PS5 comes first)"""
    return simplay_mode(now) == "play" and PADPI.get("fd") is not None and not PS5PAD["on"] and not PS5SRC["src"]


def simplay_say(m):
    """the word of the Sim-Ansicht; several devices: a game goes before the plain view"""
    now = time.time()
    m = m if m in ("play", "view") else ""
    if m != "play" and simplay_mode(now) == "play" and now - SIMPLAY["t"] < 2.5 and m:
        return                                               # another device only looks on while one plays
    SIMPLAY.update(m=m, t=now)


def simplay_fields():
    """(axes, buttons) like a controller in the browser («standard» mapping), from what 639zzzzzzzzxp notes of every event"""
    a, d, h = PS5PAD["axes"], PS5PAD["down"], PS5PAD["hat"]
    ax = [round(max(-1.0, min(1.0, float(a.get(c, 0.0)))), 3) for c in (ABS_X, ABS_Y, ABS_RX, ABS_RY)]
    v = {b: 1.0 for b in d}
    for b, c in (("l2", ABS_Z), ("r2", ABS_RZ)):
        if c in a:
            v[b] = round(float(a[c]), 2)
    v.update(left=float(h["x"] < 0), right=float(h["x"] > 0), up=float(h["y"] < 0), down=float(h["y"] > 0))
    return ax, [v.get(b, 0.0) for b in SIMPLAY_ORDER]


def _simplay_loop():
    """the sender: only while somebody plays, then it ends"""
    last, last_t, held = None, 0.0, False
    while True:
        on = simplay_active()
        ax, bt = simplay_fields() if on else ([0.0] * 4, [0.0] * len(SIMPLAY_ORDER))
        now = time.time()
        busy = any(abs(x) > 0.05 for x in ax) or any(bt)
        if (ax, bt) != last and (busy or held) or busy and now - last_t >= SIMPLAY_HOLD:
            try:
                r = sim_control({"action": "pad", "ax": ax, "bt": bt, "name": PADPI.get("name") or "Controller"}) or {}
                SIMPLAY["sent"] += 1
                if r.get("rumble"):
                    padpi_rumble("tap")
            except Exception as _qe:
                log_quiet("simplay.send", _qe)
            last, last_t, held = (ax, bt), now, busy
        with SIMPLAY_LOCK:
            if not on and not simplay_active():
                SIMPLAY["thread"] = None
                return
        SIMPLAY["wake"].wait(0.1 if busy else 0.5)
        SIMPLAY["wake"].clear()
        time.sleep(max(0.0, SIMPLAY_MIN - (time.time() - now)))


def _simplay_event(etype, code, value):
    """PADPI_EVENT_HOOKS (after the PS5 hooks, which note every event)"""
    if not simplay_active():
        return None
    if etype in (EV_KEY, EV_ABS):
        SIMPLAY["wake"].set()
    return ""                                              # taken: no MoveEye action


def _simplay_mover(now):
    """outside a game: the stick that does not turn the head drives the mover (10 × per second)"""
    s = padpi_map().get("stick") or "left"
    cx, cy = (ABS_RX, ABS_RY) if s == "left" else (ABS_X, ABS_Y)
    x, y = float(PS5PAD["axes"].get(cx, 0.0)), -float(PS5PAD["axes"].get(cy, 0.0))
    m = math.hypot(x, y)
    on = m > PADPI_DEAD and MOVER["avail"] and simplay_mode(now) == "view" and not PS5PAD["on"] and not PS5SRC["src"]
    if on and now - SIMPLAY["mover_t"] >= 0.09:
        k = min(1.0, (m - PADPI_DEAD) / (1.0 - PADPI_DEAD)) / m
        SIMPLAY.update(mover=bool(mover_drive(y * k, x * k, "controller")), mover_t=now)
    elif not on and SIMPLAY["mover"]:
        SIMPLAY["mover"] = False
        mover_drive(0.0, 0.0, "controller")                # let go: it stops


def _simplay_tick(now):
    """PADPI_TICK_HOOKS: while playing the head stays still (True)"""
    on = simplay_active()
    if on != SIMPLAY["was"]:
        SIMPLAY["was"] = on
        PADPI["down"].clear()                              # nothing stays held from before / after the game
        PADPI["axes"].clear()
        PADPI["hat"].update(x=0, y=0)
        if on and PADPI["stick_on"]:
            PADPI["stick_on"] = False
            stick_camera(0.0, 0.0, 30.0, "controller")
    if on:
        with SIMPLAY_LOCK:
            if SIMPLAY["thread"] is None:
                SIMPLAY["thread"] = threading.Thread(target=_simplay_loop, name="simplay", daemon=True)
                SIMPLAY["thread"].start()
    _simplay_mover(now)
    return on


def _simplay_wait(moving):
    if simplay_active():
        return 0.2
    return 0.1 if SIMPLAY["mover"] or simplay_mode() == "view" and MOVER["avail"] else None


def _simplay_close(why):
    SIMPLAY["wake"].set()
    if SIMPLAY["mover"]:
        SIMPLAY["mover"] = False
        mover_drive(0.0, 0.0, "controller")


PADPI_EVENT_HOOKS.append(_simplay_event)
PADPI_TICK_HOOKS.append(_simplay_tick)
PADPI_WAIT_HOOKS.append(_simplay_wait)
PADPI_CLOSE_HOOKS.append(_simplay_close)


def _639zzzzzzzzxr_routes(app, reply, body):                   # + 639zzzzzzzzxr: the word of the Sim-Ansicht (550 calls ROUTE_HOOKS once)
    @app.route("/api/simplay", methods=["POST"])
    def api_simplay():
        simplay_say(str((body() or {}).get("m") or ""))
        return reply({"ok": True, "pi": PADPI.get("fd") is not None})


ROUTE_HOOKS.append(_639zzzzzzzzxr_routes)


def _ra_639zzzzzzzzxr_simplay(role, path, method, d, perms=None):  # whoever may play in the simulator (/api/sim «pad»)
    if path != "/api/simplay":
        return ROLE_NEXT
    return role_allows(role, "/api/sim", "POST", {"action": "pad"}, perms)


ROLE_HOOKS.append(_ra_639zzzzzzzzxr_simplay)
APPKEY_DENY_PATHS.add("/api/simplay")


def simplay_selftest():
    g_ = globals()
    keep = {k: CFG.get(k) for k in ("sim_on", "pan", "tilt", "light_white", "padpi_map")}
    keep_fn = {k: g_[k] for k in ("sim_control", "mover_drive", "stick_camera", "padpi_rumble", "light_set")}
    keep_pad = {k: (dict(v) if isinstance(v, dict) else v) for k, v in PADPI.items() if k in ("fd", "down", "axes", "hat", "stick_on", "abs", "name")}
    keep_p5 = {k: (dict(v) if isinstance(v, dict) else v) for k, v in PS5PAD.items() if k in ("on", "down", "axes", "hat")}
    keep_src, keep_av = PS5SRC["src"], MOVER["avail"]
    sent, drive, other = [], [], []
    ev = lambda et, code, val: _pst.pack(PADPI_EV_FMT, 0, 0, et, code, val)
    try:
        g_.update(sim_control=lambda q, *a, **k: sent.append(q) or {"ok": True}, mover_drive=lambda v, w, who="web": drive.append((round(v, 2), round(w, 2), who)) or True,
                  stick_camera=lambda *a, **k: other.append("stick") or True, padpi_rumble=lambda k: True, light_set=lambda *a, **k: other.append("light") or (True, ""))
        CFG.update(sim_on=True, padpi_map="")
        PADPI.update(fd=-1, down={}, axes={}, hat={"x": 0, "y": 0}, stick_on=False, abs={}, name="Test")
        PS5PAD.update(on=False, down={}, axes={}, hat={"x": 0, "y": 0}); PS5SRC["src"] = ""; MOVER["avail"] = True
        # in a game: raw to the simulator, no action of MoveEye
        simplay_say("play")
        assert simplay_active() and padpi_tick(time.time()) is False
        padpi_feed(ev(EV_KEY, 0x130, 1) + ev(EV_KEY, 0x13b, 1) + ev(EV_ABS, ABS_X, 255) + ev(EV_ABS, ABS_HAT0Y, -1) + ev(EV_ABS, ABS_RZ, 255))
        t0 = time.time()
        while time.time() - t0 < 3 and not (sent and sent[-1]["bt"][0]):
            time.sleep(0.02)
        q = sent[-1]
        assert q["action"] == "pad" and q["ax"][0] == 1.0 and q["bt"][0] == 1.0 and q["bt"][9] == 1.0 and q["bt"][7] == 1.0 and q["bt"][12] == 1.0, q
        assert set(q) == {"action", "ax", "bt", "name"} and not other and not drive, "in a game only «pad»: %s %s" % (other, drive)
        # over: everything let go once, the sender ends, the buttons are MoveEye's again
        simplay_say("")
        SIMPLAY["wake"].set(); t0 = time.time()
        while time.time() - t0 < 3 and SIMPLAY["thread"] is not None:
            time.sleep(0.02)
        assert SIMPLAY["thread"] is None and not any(sent[-1]["bt"]) and not any(sent[-1]["ax"]), "let go at the end"
        padpi_tick(time.time())
        padpi_feed(ev(EV_KEY, 0x130, 0) + ev(EV_KEY, 0x13b, 0) + ev(EV_ABS, ABS_X, 128) + ev(EV_ABS, ABS_HAT0Y, 0) + ev(EV_ABS, ABS_RZ, 0))
        assert padpi_feed(ev(EV_KEY, 0x130, 1)) == ["light"], "after the game: light again"
        padpi_feed(ev(EV_KEY, 0x130, 0))
        # the plain view: the other stick drives the mover, letting go stops it; no mover = nothing
        n = len(sent); simplay_say("view")
        padpi_feed(ev(EV_ABS, ABS_RY, 0)); padpi_tick(time.time())
        assert drive and drive[-1][0] == 1.0 and abs(drive[-1][1]) < 0.05 and len(sent) == n, drive
        padpi_feed(ev(EV_ABS, ABS_RY, 128)); padpi_tick(time.time() + 1)
        assert drive[-1][:2] == (0.0, 0.0), "let go = stop"
        MOVER["avail"] = False; m = len(drive)
        padpi_feed(ev(EV_ABS, ABS_RY, 0)); padpi_tick(time.time() + 2)
        assert len(drive) == m, "no mover: nothing"
        # nobody looks any more; the PS5 goes first; no simulator
        SIMPLAY.update(m="play", t=time.time() - SIMPLAY_TTL - 1)
        assert simplay_mode() == "", "the word runs out"
        simplay_say("play"); PS5PAD["on"] = True
        assert not simplay_active(), "To PS5 goes first"
        PS5PAD["on"] = False; CFG["sim_on"] = False
        assert not simplay_active(), "no simulator"
        assert not any(k in SIMPLAY_PY for k in ("arm" + "(", "dis" + "arm", "protect" + "_level")), "the protection is never touched"
        assert role_allows("admin", "/api/simplay", "POST", {}) and role_allows("guest", "/api/simplay", "POST", {}) == role_allows("guest", "/api/sim", "POST", {"action": "pad"})
        return "ok"
    finally:
        SIMPLAY.update(m="", t=0.0, mover=False, was=False); SIMPLAY["wake"].set()
        g_.update(keep_fn); CFG.update(keep); PADPI.update(keep_pad); PS5PAD.update(keep_p5); PS5SRC["src"] = keep_src; MOVER["avail"] = keep_av


SELFTEST_EXTRA.append(("Playing in the simulator with the controller at the Pi – raw to the simulator, outside the mover, never the protection (639zzzzzzzzxr)", simplay_selftest))
'''
zd_exec(SIMPLAY_PY, "639zzzzzzzzxr_sim_spielen.py")
