#@ MoveEye – Teil 639zzzzzzzzxp: «🎮 An PS5 durchreichen» – PS + Options 1 s halten: alle Eingaben des Game-Controllers gehen per UDP an die PS5-Brücke auf dem Laptop (Remote Play), der Kopf bleibt still (Besitzer 19.12.2026, Auftrag PS5-Brücke, Vertrag docs/PS5_Bruecke_Schnittstelle.md). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: hardware, simulator, programm
#@ Einstieg: ps5pad_take() (SIM_REPLY_HOOKS), _ps5pad_event() / _ps5pad_tick() / _ps5pad_wait() / _ps5pad_led() / _ps5pad_close() /
#@    _ps5pad_state() (PADPI_…_HOOKS aus 639zzzzzzzzx), ps5pad_toggle(), ps5pad_packet(), ps5pad_send() (mit PS5PAD_LOCK),
#@    PS5PAD_ON_HOOKS (639zzzzzzzzxq: die anderen Quellen weichen, Besitzer 20.12.2026: nur eine Quelle)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/controller_pi_test.py, werkzeuge/ps5_quellen_test.py, ps5pad_selftest
#@ Entscheide: Umschalten = Tastenkombi am Controller, Kopf bleibt still, eigener schneller Kanal (UDP) zur Brücke (Besitzer 19.12.2026, Fragebogen + Plan)
# ----------------------------------------------------------------------------
# * Zugang: Feld «ps5» der Welt-Antwort des Simulators ({an, bereit, port, k, fenster, fps}), gelesen über SIM_REPLY_HOOKS (290/350).
#   Der Schlüssel «k» bleibt nur im Speicher (PS5PAD["sim"]) – nie im Protokoll, auf einer Seite, in einer Datei oder in CFG.
#   Ziel = Host aus sim_base() (der Laptop), Port aus «ps5».
# * Umschalten: PS + Options 1 s halten (Lese-Faden 639zzzzzzzzx, PADPI_WAIT_HOOKS: während beide gehalten sind, alle 50 ms schauen).
#   an = 2 × kurz vibrieren + Lichtleiste blau; aus = 1 × lang + Lichtleiste wie vorher; nicht möglich = 1 × lang + «PS5-Brücke aus».
# * Während «an»: PADPI_EVENT_HOOKS nimmt jedes Ereignis (keine MoveEye-Aktion), PADPI_TICK_HOOKS hält den Kopf still und sendet:
#   bei Änderung sofort (höchstens 125/s), sonst 20/s; der Lese-Faden wartet nur 8 ms. Die Kombi selbst geht nie hinaus: PS und
#   Options einzeln gehen erst nach 0.15 s (oder als kurzer Druck nach dem Loslassen) hinaus, zusammen gar nicht.
#   Laufende Nummer «n»: bei jedem Einschalten ab int(time.time() * 1000) (Integrator 19.12.2026: die Brücke nimmt nur steigende
#   Nummern – so blockiert ein Neustart von MoveEye nie).
# * Simulator weg (keine gute Antwort seit 3 s, Simulator aus) oder ps5.an false -> selbst «aus» (1 × lang).
# * Schutz / Alarm werden nie berührt; bei Alarm bleibt die Lichtleiste rot.
# ----------------------------------------------------------------------------
PS5PAD_PY = r'''
import socket as _p5sock

PS5PAD_HOLD = 1.0                    # PS + Options this long -> on / off
PS5PAD_SOLO = 0.15                   # PS / Options alone go out after this (the combination never does)
PS5PAD_PULSE = 0.1                   # a short press of PS / Options alone goes out this long after the release
PS5PAD_MIN = 1.0 / 125               # at most 125 packets per second
PS5PAD_ALIVE = 0.046                 # without changes 20 per second (the reader looks every 8 ms)
PS5PAD_WAIT = 0.008                  # the reader waits this long while on (sticks arrive smoothly)
PS5PAD_STALE = 3.0                   # no good answer of the simulator for this long = gone
PS5PAD_BITS = {"a": 0, "b": 1, "x": 2, "y": 3, "l1": 4, "r1": 5, "l3": 6, "r3": 7, "select": 8, "start": 9, "ps": 10,
               "touch": 11, "up": 12, "down": 13, "left": 14, "right": 15}
PS5PAD = {"on": False, "sim": None, "sim_t": 0.0, "down": {}, "axes": {}, "hat": {"x": 0, "y": 0}, "combo_t": 0.0, "latch": False,
          "masked": False, "pulse": {}, "n": 0, "last": None, "last_t": 0.0, "sent": deque(maxlen=300), "sock": None, "addr": None,
          "addr_key": None, "err": 0}
PS5PAD_ON_HOOKS = []                 # fn(source) -> None: the controller at the Pi was switched on (639zzzzzzzzxq: the others give way)
PS5PAD_LOCK = threading.Lock()       # one sender at a time (the number «n» and the socket are shared with 639zzzzzzzzxq)
PADPI_RUMBLE.setdefault("ps5_short", (0x8000, 0xa000, 110))
PADPI_RUMBLE.setdefault("ps5_long", (0xb000, 0x8000, 600))
PADPI_LED_COL.setdefault("ps5", (0, 0, 255))

_HX_PS5PAD = {
    "Pass through to PS5: on": ("Durchreichen an PS5: an", "Transmettre à la PS5 : activé", "Inoltro alla PS5: attivo",
                                "Transmetter a la PS5: activ"),
    "Pass through to PS5: off": ("Durchreichen an PS5: aus", "Transmettre à la PS5 : désactivé", "Inoltro alla PS5: spento",
                                 "Transmetter a la PS5: deactivà"),
    "Pass through to PS5: not available": ("Durchreichen an PS5: nicht verfügbar", "Transmettre à la PS5 : non disponible",
                                           "Inoltro alla PS5: non disponibile", "Transmetter a la PS5: betg disponibel"),
    "packets/s": ("Pakete/s", "paquets/s", "pacchetti/s", "pachets/s"),
    "PS5 bridge off": ("PS5-Brücke aus", "Pont PS5 désactivé", "Ponte PS5 spento", "Punt PS5 deactivà"),
    "ps5-help": ("PS + Options 1 s halten: alle Tasten und Sticks gehen an die PS5 (Remote Play auf dem Laptop), der Kopf bleibt still "
                 "(2 × kurz vibrieren, Leiste blau). Nochmals 1 s halten = zurück zu MoveEye (1 × lang). Nur wenn im Simulator die "
                 "PS5-Brücke an ist.",
                 "Maintiens PS + Options 1 s : toutes les touches et sticks vont à la PS5 (Remote Play sur le portable), la tête reste "
                 "immobile (2 × vibration courte, barre bleue). Encore 1 s = retour à MoveEye (1 × longue). Seulement si le pont PS5 est "
                 "activé dans le simulateur.",
                 "Tieni premuti PS + Options 1 s: tutti i tasti e gli stick vanno alla PS5 (Remote Play sul portatile), la testa resta "
                 "ferma (2 × vibrazione breve, barra blu). Di nuovo 1 s = ritorno a MoveEye (1 × lunga). Solo se nel simulatore il ponte "
                 "PS5 è attivo.",
                 "Tegna smatgà PS + Options 1 s: tut las tastas ed ils sticks van a la PS5 (Remote Play sin il laptop), il chau resta "
                 "quiet (2 × vibrar curt, trav blaua). Anc ina giada 1 s = enavos a MoveEye (1 × lung). Mo sch’il punt PS5 è activ en il "
                 "simulatur."),
}
hx_register(_HX_PS5PAD)
_PS5PAD_EN = {"ps5-help": "Hold PS + Options for 1 s: all buttons and sticks go to the PS5 (Remote Play on the laptop), the head stays "
                          "still (2 × short vibration, blue bar). Hold 1 s again = back to MoveEye (1 × long). Only when the PS5 bridge "
                          "is on in the simulator."}


def _ps5pad_t(k, L=None):
    L = norm_lang(L or CFG.get("lang"))
    if L == "en":
        return _PS5PAD_EN.get(k, k)
    return tr(k, L)


# ---- the access from the simulator (world answer, field «ps5») ------------------------------------------------------------------------
def ps5pad_take(rep):
    """SIM_REPLY_HOOKS: the field «ps5» of one answer of the simulator (only in memory; the key never goes anywhere else)"""
    p = rep.get("ps5") if isinstance(rep, dict) else None
    if not isinstance(p, dict):
        PS5PAD["sim"] = None
    else:
        try:
            port = int(p.get("port") or 0)
        except (TypeError, ValueError):
            port = 0
        k = str(p.get("k") or "")
        PS5PAD["sim"] = {"an": p.get("an") is True, "bereit": p.get("bereit") is True, "port": port if 0 < port < 65536 else 0,
                         "k": k if re.fullmatch(r"[0-9A-Fa-f]{8,64}", k) else ""}
    PS5PAD["sim_t"] = time.time()


SIM_REPLY_HOOKS.append(ps5pad_take)


def ps5pad_host():
    if sim_base().startswith("http://127.0.0.1:18765"):    # Tunnel (180): nur TCP, UDP käme nie beim Laptop an -> nicht verfügbar
        return ""
    try:
        return urllib.parse.urlsplit(sim_base()).hostname or ""
    except ValueError:
        return ""


def ps5pad_avail(need_ready=True):
    """the bridge can take packets: simulator connected, «ps5.an» (and «bereit»), port and key there"""
    now = time.time()
    s = PS5PAD.get("sim")
    if not CFG.get("sim_on") or not SIM.get("ok") or now - float(SIM.get("t") or 0.0) > PS5PAD_STALE or now - PS5PAD["sim_t"] > PS5PAD_STALE:
        return False
    if not s or not s["an"] or not s["port"] or not s["k"] or not ps5pad_host():
        return False
    return bool(s["bereit"]) or not need_ready


# ---- on / off ---------------------------------------------------------------------------------------------------------------------------
def _ps5pad_rumble_twice():
    padpi_rumble("ps5_short")
    threading.Timer(0.25, lambda: padpi_rumble("ps5_short")).start()


def _ps5pad_clear_pad():
    """the head stops, the normal controller state starts from rest"""
    if PADPI.get("stick_on"):
        try:
            stick_camera(0.0, 0.0, 30.0, "controller")
        except Exception as _qe:
            log_quiet("head.pad_stop_ps5", _qe)
    PADPI.update(axes={}, down={}, hat={"x": 0, "y": 0}, stick_on=False)


def ps5pad_set(on, why="", rumble=True):
    """on / off; returns True when it is on afterwards"""
    on = bool(on)
    if on == PS5PAD["on"]:
        return on
    if on:
        _ps5pad_clear_pad()
        # the bridge takes only rising numbers: start at the time in ms (a restart of MoveEye never blocks; at most 125/s < 1000/s)
        PS5PAD.update(on=True, n=max(int(time.time() * 1000) - 1, PS5PAD["n"]), last=None, last_t=0.0, pulse={}, err=0)
        PS5PAD["sent"].clear()
        log_event("sys", "Game controller: passing through to the PS5")
        if rumble:
            _ps5pad_rumble_twice()
        for h in PS5PAD_ON_HOOKS:                            # 639zzzzzzzzxq: the other sources (browser, window) give way
            try:
                h("pi")
            except Exception as e:
                log_event("sys", ("Game controller: PS5: %s" % e)[:120])
    else:
        try:
            if ps5pad_avail(False):
                ps5pad_send(ps5pad_rest())                 # the bridge rests at once (it would after 500 ms anyway)
        except Exception:
            pass
        PS5PAD.update(on=False, last=None, pulse={})
        PS5PAD["sent"].clear()
        _ps5pad_clear_pad()
        log_event("sys", "Game controller: back to MoveEye" + (" (%s)" % why if why else ""))
        if rumble:
            padpi_rumble("ps5_long")
    PADPI["led_t"] = 0.0                                   # the light bar follows at once
    PADPI["led_col"] = None
    return PS5PAD["on"]


def ps5pad_toggle():
    """the combination was held 1 s"""
    if PS5PAD["on"]:
        return ps5pad_set(False)
    if not ps5pad_avail():
        padpi_rumble("ps5_long")
        PADPI.update(msg="PS5 bridge off", msg_err=True)
        log_event("sys", "Game controller: PS5 bridge off")
        return False
    PADPI.update(msg="", msg_err=False)
    return ps5pad_set(True)


# ---- the packet -------------------------------------------------------------------------------------------------------------------------
def _ps5pad_trig(code, v):
    lo, hi = PADPI["abs"].get(code, (0, 255))
    return 0.0 if hi <= lo else round(max(0.0, min(1.0, (v - lo) / float(hi - lo))), 3)


def ps5pad_bits(now=None):
    """bit field of the pressed buttons (contract part 2); PS + Options together never, alone only after 0.15 s or as a pulse"""
    now = now or time.time()
    d = PS5PAD["down"]
    b = 0
    for k, i in PS5PAD_BITS.items():
        if k in ("ps", "start"):
            continue
        if k in d:
            b |= 1 << i
    hx, hy = PS5PAD["hat"]["x"], PS5PAD["hat"]["y"]
    for k, on in (("left", hx < 0), ("right", hx > 0), ("up", hy < 0), ("down", hy > 0)):
        if on:
            b |= 1 << PS5PAD_BITS[k]
    if "ps" in d and "start" in d:
        PS5PAD["masked"] = True
    if not PS5PAD["masked"]:
        for k in ("ps", "start"):
            if k in d and now - d[k] >= PS5PAD_SOLO:
                b |= 1 << PS5PAD_BITS[k]
            elif now < PS5PAD["pulse"].get(k, 0.0):
                b |= 1 << PS5PAD_BITS[k]
    return b


def ps5pad_fields(now=None):
    a = PS5PAD["axes"]
    r = lambda c: round(a.get(c, 0.0), 3)
    return {"lx": r(ABS_X), "ly": r(ABS_Y), "rx": r(ABS_RX), "ry": r(ABS_RY), "l2": a.get(ABS_Z, 0.0), "r2": a.get(ABS_RZ, 0.0),
            "b": ps5pad_bits(now)}


def ps5pad_rest():
    return {"lx": 0.0, "ly": 0.0, "rx": 0.0, "ry": 0.0, "l2": 0.0, "r2": 0.0, "b": 0}


def ps5pad_packet(fields):
    """the UTF-8 JSON packet (contract part 2) with the next number - contains the key: only for the socket"""
    PS5PAD["n"] += 1
    p = {"v": 1, "k": (PS5PAD.get("sim") or {}).get("k", ""), "n": PS5PAD["n"]}
    p.update(fields)
    return json.dumps(p, separators=(",", ":")).encode("utf-8")


def ps5pad_send(fields):
    with PS5PAD_LOCK:
        _ps5pad_send(fields)


def _ps5pad_send(fields):
    s = PS5PAD.get("sim") or {}
    key = (ps5pad_host(), s.get("port"))
    if PS5PAD["addr_key"] != key:
        PS5PAD["addr"] = _p5sock.getaddrinfo(key[0], key[1], 0, _p5sock.SOCK_DGRAM)[0]
        PS5PAD["addr_key"] = key
        if PS5PAD["sock"] is not None:
            try:
                PS5PAD["sock"].close()
            except OSError:
                pass
        PS5PAD["sock"] = None
    fam, _t, _p, _c, addr = PS5PAD["addr"]
    if PS5PAD["sock"] is None:
        PS5PAD["sock"] = _p5sock.socket(fam, _p5sock.SOCK_DGRAM)
    PS5PAD["sock"].sendto(ps5pad_packet(fields), addr)
    PS5PAD["sent"].append(time.time())


def ps5pad_rate(now=None):
    now = now or time.time()
    return sum(1 for t in PS5PAD["sent"] if now - t <= 1.0)


# ---- the hooks in the reader of 639zzzzzzzzx --------------------------------------------------------------------------------------------
def _ps5pad_event(etype, code, value):
    """PADPI_EVENT_HOOKS: buttons / axes for the combination and, while on, for the PS5 (then MoveEye does nothing with them)"""
    now = time.time()
    btn = PADPI_KEYS.get(code) if etype == EV_KEY else None
    if btn:
        if value == 1:
            PS5PAD["down"].setdefault(btn, now)
        elif value == 0:
            t0 = PS5PAD["down"].pop(btn, None)
            if btn in ("ps", "start") and PS5PAD["on"] and t0 is not None and not PS5PAD["masked"] and now - t0 < PS5PAD_SOLO:
                PS5PAD["pulse"][btn] = now + PS5PAD_PULSE     # a short press alone still reaches the PS5
        if "ps" not in PS5PAD["down"] and "start" not in PS5PAD["down"]:
            PS5PAD.update(latch=False, masked=False)
    elif etype == EV_ABS:
        if code in (ABS_HAT0X, ABS_HAT0Y):
            PS5PAD["hat"]["x" if code == ABS_HAT0X else "y"] = int(value)
        elif code in (ABS_Z, ABS_RZ):
            PS5PAD["axes"][code] = _ps5pad_trig(code, value)
        elif code in (ABS_X, ABS_Y, ABS_RX, ABS_RY):
            PS5PAD["axes"][code] = _padpi_norm(code, value)
    if PS5PAD["on"]:
        return ""                                          # taken: no MoveEye action
    if btn in ("ps", "start") and PS5PAD["latch"]:
        return ""                                          # the combination that just switched off: not as a MoveEye action
    return None


def _ps5pad_combo(now):
    d = PS5PAD["down"]
    if "ps" in d and "start" in d and not PS5PAD["latch"] and now - max(d["ps"], d["start"]) >= PS5PAD_HOLD:
        PS5PAD.update(latch=True, masked=True)
        ps5pad_toggle()


def _ps5pad_tick(now):
    """PADPI_TICK_HOOKS: the combination; while on: send, the head stays still (True)"""
    _ps5pad_combo(now)
    if not PS5PAD["on"]:
        return False
    if not ps5pad_avail(False):
        ps5pad_set(False, "simulator / PS5 bridge gone")
        return True
    f = ps5pad_fields(now)
    gap = now - PS5PAD["last_t"]
    if (f != PS5PAD["last"] and gap >= PS5PAD_MIN) or gap >= PS5PAD_ALIVE:
        try:
            ps5pad_send(f)
            PS5PAD["err"] = 0
        except OSError as e:
            PS5PAD["err"] += 1
            if PS5PAD["err"] in (1, 100):
                log_event("sys", ("Game controller: PS5 bridge: %s" % e)[:120])
        PS5PAD.update(last=f, last_t=now)
    return True


def _ps5pad_wait(moving):
    """PADPI_WAIT_HOOKS: 8 ms while on; 50 ms while PS + Options are held (the second counts)"""
    if PS5PAD["on"]:
        return PS5PAD_WAIT
    if "ps" in PS5PAD["down"] and "start" in PS5PAD["down"]:
        return 0.05
    return None


def _ps5pad_led():
    return "ps5" if PS5PAD["on"] else None


def _ps5pad_close(why):
    """PADPI_CLOSE_HOOKS: the controller is gone -> off (no vibration possible)"""
    PS5PAD.update(down={}, axes={}, hat={"x": 0, "y": 0}, latch=False, masked=False)
    if PS5PAD["on"]:
        PS5PAD.update(on=False, last=None, pulse={})
        PS5PAD["sent"].clear()
        log_event("sys", "Game controller: back to MoveEye (controller gone)")


def ps5pad_view(L=None):
    """state for the page / window: never the key"""
    L = norm_lang(L or CFG.get("lang"))
    t = lambda k: _ps5pad_t(k, L)
    if PS5PAD["on"]:
        st, line = "on", t("Pass through to PS5: on") + " · %d %s" % (ps5pad_rate(), t("packets/s"))
    elif ps5pad_avail():
        st, line = "off", t("Pass through to PS5: off")
    else:
        st, line = "na", t("Pass through to PS5: not available")
    return {"state": st, "line": line, "pps": ps5pad_rate() if PS5PAD["on"] else 0, "help": t("ps5-help")}


def _ps5pad_state(st, L):
    st["ps5"] = ps5pad_view(L)


PADPI_EVENT_HOOKS.append(_ps5pad_event)
PADPI_TICK_HOOKS.append(_ps5pad_tick)
PADPI_WAIT_HOOKS.append(_ps5pad_wait)
PADPI_LED_HOOKS.append(_ps5pad_led)
PADPI_CLOSE_HOOKS.append(_ps5pad_close)
PADPI_STATE_HOOKS.append(_ps5pad_state)


# ---- the manual: one paragraph after the game controller ---------------------------------------------------------------------------
HELP_PS5PAD = {
    "de": '<p id="ps5pad-help"><b>🎮 An PS5 durchreichen:</b> Läuft der Simulator mit eingeschalteter PS5-Brücke (Karte im Simulator, '
          'Remote Play mit chiaki-ng auf dem Laptop), reicht MoveEye den Controller an die PS5 weiter: <b>PS + Options 1 s halten</b> – '
          '2 × kurz vibrieren, Leiste blau. Jetzt gehen alle Tasten, Sticks und L2 / R2 an die PS5; MoveEye tut nichts damit, der Kopf '
          'bleibt still. Nochmals 1 s halten = zurück zu MoveEye (1 × lang vibrieren, Leiste wie vorher). Ist die Brücke aus, vibriert '
          'er 1 × lang und meldet «PS5-Brücke aus». Geht die Verbindung zum Simulator weg, schaltet MoveEye selbst zurück. Im Bereich '
          '«🎮 Game-Controller» stehen der Zustand (an / aus / nicht verfügbar) und die Pakete pro Sekunde. Schutz und Alarm bleiben '
          'unberührt; bei Alarm leuchtet die Leiste rot.</p>',
    "en": '<p id="ps5pad-help"><b>🎮 Pass through to PS5:</b> when the simulator runs with the PS5 bridge on (card in the simulator, '
          'Remote Play with chiaki-ng on the laptop), MoveEye passes the controller on to the PS5: <b>hold PS + Options for 1 s</b> – '
          '2 × short vibration, blue bar. Now all buttons, sticks and L2 / R2 go to the PS5; MoveEye does nothing with them, the head '
          'stays still. Hold 1 s again = back to MoveEye (1 × long vibration, bar as before). If the bridge is off, it vibrates 1 × long '
          'and shows «PS5 bridge off». If the connection to the simulator goes away, MoveEye switches back by itself. The area '
          '«🎮 Game controller» shows the state (on / off / not available) and the packets per second. Protection and alarm stay '
          'untouched; during an alarm the bar is red.</p>',
    "fr": '<p id="ps5pad-help"><b>🎮 Transmettre à la PS5 :</b> quand le simulateur tourne avec le pont PS5 activé (carte dans le '
          'simulateur, Remote Play avec chiaki-ng sur le portable), MoveEye transmet la manette à la PS5 : <b>maintiens PS + Options '
          '1 s</b> – 2 × vibration courte, barre bleue. Toutes les touches, les sticks et L2 / R2 vont alors à la PS5 ; MoveEye n’en fait '
          'rien, la tête reste immobile. Encore 1 s = retour à MoveEye (1 × vibration longue, barre comme avant). Si le pont est '
          'désactivé, elle vibre 1 × longuement et affiche « Pont PS5 désactivé ». Si la connexion au simulateur disparaît, MoveEye '
          'revient tout seul. La zone « 🎮 Manette de jeu » montre l’état (activé / désactivé / non disponible) et les paquets par '
          'seconde. Protection et alarme restent intactes ; pendant une alarme, la barre est rouge.</p>',
    "it": '<p id="ps5pad-help"><b>🎮 Inoltrare alla PS5:</b> quando il simulatore funziona con il ponte PS5 attivo (scheda nel '
          'simulatore, Remote Play con chiaki-ng sul portatile), MoveEye inoltra il controller alla PS5: <b>tieni premuti PS + Options '
          'per 1 s</b> – 2 × vibrazione breve, barra blu. Ora tutti i tasti, gli stick e L2 / R2 vanno alla PS5; MoveEye non fa nulla, '
          'la testa resta ferma. Di nuovo 1 s = ritorno a MoveEye (1 × vibrazione lunga, barra come prima). Se il ponte è spento, vibra '
          '1 × a lungo e mostra «Ponte PS5 spento». Se la connessione al simulatore cade, MoveEye torna indietro da solo. L’area '
          '«🎮 Controller di gioco» mostra lo stato (attivo / spento / non disponibile) e i pacchetti al secondo. Protezione e allarme '
          'restano intatti; durante un allarme la barra è rossa.</p>',
    "rm": '<p id="ps5pad-help"><b>🎮 Transmetter a la PS5:</b> sch’il simulatur funcziuna cun il punt PS5 activ (carta en il '
          'simulatur, Remote Play cun chiaki-ng sin il laptop), transmetta MoveEye il controller a la PS5: <b>tegna smatgà PS + Options '
          '1 s</b> – 2 × vibrar curt, trav blaua. Ussa van tut las tastas, ils sticks ed L2 / R2 a la PS5; MoveEye na fa nagut cun quai, '
          'il chau resta quiet. Anc ina giada 1 s = enavos a MoveEye (1 × vibrar lung, trav sco avant). Sch’il punt è deactivà, vibrescha '
          'el 1 × lung e mussa «Punt PS5 deactivà». Sche la colliaziun cun il simulatur croda, turna MoveEye sez enavos. La zona '
          '«🎮 Controller da gieu» mussa il stadi (activ / deactivà / betg disponibel) ed ils pachets per secunda. Protecziun ed alarm '
          'restan intactas; durant in alarm è la trav cotschna.</p>',
}


def _help_ps5pad(doc, lang):
    i = doc.find('<p id="padpi-help"')
    if i < 0 or 'id="ps5pad-help"' in doc:
        return doc
    j = doc.find("</p>", i)
    return doc[:j + 4] + HELP_PS5PAD[lang] + doc[j + 4:] if j >= 0 else doc


_hp_en_ps5pad = HELP_PAGE.find('<div lang="en">')
if _hp_en_ps5pad > 0:
    HELP_PAGE = _help_ps5pad(HELP_PAGE[:_hp_en_ps5pad], "de") + _help_ps5pad(HELP_PAGE[_hp_en_ps5pad:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_ps5pad(HELP_X[_L], _L)


def ps5pad_selftest():
    """Kombi schaltet um, an = Kopf still + UDP-Pakete (Format, Bitfeld, Nummer, Kombi nie), aus ohne «ps5», Simulator weg, Schlüssel nie im Zustand"""
    g_ = globals()
    keep = {k: CFG.get(k) for k in ("sim_on", "sim_url", "pan", "tilt", "light_white", "armed")}
    keep_sim = {k: SIM.get(k) for k in ("ok", "t")}
    keep_fn = {k: g_[k] for k in ("log_event", "servo_blocked", "servo_pos", "padpi_rumble", "save_settings")}
    keep_pad = {k: PADPI[k] for k in ("axes", "down", "hat", "stick_on", "abs", "msg", "msg_err")}
    keep_p5 = dict(PS5PAD)
    rx = _p5sock.socket(_p5sock.AF_INET, _p5sock.SOCK_DGRAM)
    try:
        rx.bind(("127.0.0.1", 0)); rx.settimeout(0.5)
        port = rx.getsockname()[1]
        rum = []
        g_["log_event"] = lambda *a, **k: None
        g_["save_settings"] = lambda *a, **k: None
        g_["servo_blocked"] = lambda: ""
        g_["servo_pos"] = lambda: (float(CFG["pan"]), float(CFG["tilt"]))
        g_["padpi_rumble"] = lambda kind: rum.append(kind) or True
        PS5PAD.update(on=False, down={}, axes={}, hat={"x": 0, "y": 0}, latch=False, masked=False, pulse={}, sock=None, addr=None,
                      addr_key=None, n=0, sent=deque(maxlen=300))
        PADPI.update(axes={}, down={}, hat={"x": 0, "y": 0}, stick_on=False, abs={})
        CFG.update(sim_on=True, sim_url="http://127.0.0.1:8765", pan=50.0, tilt=50.0, light_white="off", armed=False)
        SIM.update(ok=True, t=time.time())
        ev = lambda t, c, v: _pst.pack(PADPI_EV_FMT, 0, 0, t, c, v)
        K = 0x13c, 0x13b                                       # PS, Options

        def hold(now0):
            padpi_feed(ev(EV_KEY, K[0], 1) + ev(EV_KEY, K[1], 1))
            for k in ("ps", "start"):
                PS5PAD["down"][k] = now0 - 1.1
            padpi_tick(now0)

        def release():
            padpi_feed(ev(EV_KEY, K[0], 0) + ev(EV_KEY, K[1], 0))
        _su = CFG.get("sim_url")                         # Tunnel (180): kein UDP-Weg -> kein Ziel
        CFG["sim_url"] = "http://127.0.0.1:18765"
        assert ps5pad_host() == "", "tunnel: no UDP target"
        CFG["sim_url"] = _su
        # no «ps» field -> not available, the combination says «PS5 bridge off» (1 × long)
        ps5pad_take({})
        assert ps5pad_view("de")["state"] == "na" and "nicht verfügbar" in ps5pad_view("de")["line"], "without ps5: not available"
        hold(time.time()); release()
        assert PS5PAD["on"] is False and rum[-1:] == ["ps5_long"] and PADPI["msg"] == "PS5 bridge off", "combination without bridge"
        ps5pad_take({"ps5": {"an": False, "bereit": True, "port": port, "k": "0123456789abcdef"}})
        hold(time.time()); release()
        assert PS5PAD["on"] is False, "ps5.an false: stays off"
        # on: 2 × short, the key never in the state
        KEY = "a1b2c3d4e5f60718"
        ps5pad_take({"ps5": {"an": True, "bereit": True, "port": port, "k": KEY, "fenster": True, "fps": 9.8}})
        assert ps5pad_view("de")["state"] == "off", "available: off"
        rum.clear(); t_on = int(time.time() * 1000); hold(time.time())
        assert PS5PAD["on"] is True and rum[:1] == ["ps5_short"] and padpi_led_state() in ("ps5", "alarm"), "combination -> on"
        st = padpi_state("de")
        assert KEY not in json.dumps(st) and st["ps5"]["state"] == "on" and "an" in st["ps5"]["line"], "state: on, no key"
        # while on: buttons and sticks go out, nothing happens in MoveEye, the combination never
        pk = []
        try:
            while True:
                pk.append(json.loads(rx.recv(600)))
        except _p5sock.timeout:
            pass
        release()
        p0, t0 = CFG["pan"], CFG["tilt"]
        padpi_feed(ev(EV_KEY, 0x130, 1) + ev(EV_KEY, 0x13d, 1) + ev(EV_ABS, ABS_X, 255) + ev(EV_ABS, ABS_HAT0Y, -1) + ev(EV_ABS, ABS_RZ, 255))
        STICK["t"] = time.time() - 0.1
        assert padpi_tick(time.time() + 0.1) is False, "tick while on"
        assert CFG["light_white"] == "off" and (CFG["pan"], CFG["tilt"]) == (p0, t0), "on: no MoveEye action, the head stays"
        p = json.loads(rx.recv(600))
        assert set(p) == {"v", "k", "n", "lx", "ly", "rx", "ry", "l2", "r2", "b"} and p["v"] == 1 and p["k"] == KEY, "packet fields"
        assert p["b"] == (1 << 0) | (1 << 6) | (1 << 12) and p["lx"] == 1.0 and p["r2"] == 1.0 and p["l2"] == 0.0, "bits ✕ L3 ↑, sticks: %s" % p
        assert all(not (q["b"] >> 9) & 1 and not (q["b"] >> 10) & 1 for q in pk + [p]), "the combination never goes out"
        assert all(pk[i]["n"] < pk[i + 1]["n"] for i in range(len(pk) - 1)) and (not pk or pk[-1]["n"] < p["n"]), "rising numbers"
        assert (pk or [p])[0]["n"] >= t_on and p["n"] < t_on + 60000, "number starts at the time in ms (%s, %s)" % ((pk or [p])[0]["n"], t_on)
        assert len(json.dumps(p).encode()) < 512, "packet < 512 bytes"
        # PS alone, short: a pulse goes out after the release
        padpi_feed(ev(EV_KEY, K[0], 1)); padpi_feed(ev(EV_KEY, K[0], 0))
        PS5PAD["last_t"] = 0.0; padpi_tick(time.time())
        assert (json.loads(rx.recv(600))["b"] >> 10) & 1, "PS alone (short) reaches the PS5"
        # the simulator gone -> off by itself (1 × long)
        rum.clear(); SIM["ok"] = False
        padpi_tick(time.time())
        assert PS5PAD["on"] is False and rum == ["ps5_long"] and ps5pad_view()["state"] == "na", "simulator gone -> off"
        SIM.update(ok=True, t=time.time())
        assert padpi_feed(ev(EV_KEY, 0x130, 0) + ev(EV_KEY, 0x130, 1)) == ["light"], "off: the buttons are MoveEye again"
        # ps5.an false while on -> off
        hold(time.time()); release()
        assert PS5PAD["on"] is True and PS5PAD["n"] >= p["n"], "again on: the number keeps rising"
        ps5pad_take({"ps5": {"an": False}}); padpi_tick(time.time())
        assert PS5PAD["on"] is False, "ps5.an false -> off"
        assert DE.get("PS5 bridge off") == "PS5-Brücke aus" and all(TRX[L_].get("packets/s") for L_ in ("fr", "it", "rm"))
        assert HELP_PAGE.count('id="ps5pad-help"') == 2 and all('id="ps5pad-help"' in HELP_X.get(L_, 'id="ps5pad-help"') for L_ in ("fr", "it", "rm"))
        return "ok"
    finally:
        rx.close()
        try:
            if PS5PAD.get("sock") is not None:
                PS5PAD["sock"].close()
        except OSError:
            pass
        CFG.update(keep); SIM.update(keep_sim); g_.update(keep_fn); PADPI.update(keep_pad)
        PS5PAD.clear(); PS5PAD.update(keep_p5); PS5PAD.update(on=False, sim=None, sock=None, addr=None, addr_key=None)


SELFTEST_EXTRA.append(("Game controller: pass through to the PS5 – combination, head still, UDP packets, key hidden (639zzzzzzzzxp)", ps5pad_selftest))
'''
zd_exec(PS5PAD_PY, "639zzzzzzzzxp_ps5_durchreichen.py")
