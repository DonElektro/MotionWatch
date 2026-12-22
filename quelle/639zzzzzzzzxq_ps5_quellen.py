#@ MoveEye – Teil 639zzzzzzzzxq: «🎮 An PS5» aus dem Browser und dem Pi-Fenster – Game-Controller am Handy / iPad, virtueller Controller (Touch-Knöpfe), Tastatur im PC-Browser und im Pi-Fenster gehen über MoveEye an die PS5-Brücke (gleiches UDP-Paket wie 639zzzzzzzzxp). Immer nur eine Quelle, die zuletzt eingeschaltete gilt. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: hardware, simulator, programm, web, fenster
#@ Einstieg: _639zzzzzzzzxq_routes() (ROUTE_HOOKS: /api/ps5in GET / POST, before_request für /api/stick · /api/move · /api/mover der aktiven Quelle),
#@    _ra_639zzzzzzzzxq_ps5in() (ROLE_HOOKS: Recht «head»), ps5src_on() / ps5src_off() / ps5src_input() / ps5src_view(), _ps5src_loop() (Sender),
#@    PS5IN_JS (window.pvExtra / pvPadHook aus 538), _ps5src_tk_rows() (PADPI_TK_HOOKS), _ps5src_pi_on() (PS5PAD_ON_HOOKS),
#@    _ps5src_pad_event() / _ps5src_pad_tick() / _ps5src_state() (PADPI_…_HOOKS), PS5KEYS (Tastatur-Belegung Browser + Fenster)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/ps5_quellen_test.py, werkzeuge/controller_pi_test.py, ps5src_selftest
#@ Entscheide: zusätzliche Quellen an die PS5 (Handy-Gamepad, Touch-Knöpfe / Web-Joystick, Tastatur Browser + Pi-Fenster), Knopf «🎮 An PS5» in der
#@    Controller-Ansicht (Ausnahme Live-Reiter nur für diesen Knopf und den virtuellen Controller), PS + Options 1 s am Handy-Controller, bestehender
#@    Kanal MoveEye → Brücke, nur eine Quelle (zuletzt eingeschaltete gilt, Ablösung mit Hinweis), nur mit Recht «head», 500 ms ohne Eingabe = Ruhe-Paket,
#@    Kopf still, Schutz / Alarm nie (Besitzer 20.12.2026)
# ----------------------------------------------------------------------------
# * Ein Browser (eine Seite, Kennung «c», 16 Hex, nur im Speicher der Seite) ist EINE Quelle: Game-Controller, Touch-Knöpfe, Tastatur und der
#   Web-Joystick «Kopf steuern» dieses Browsers werden zusammengelegt. Das Pi-Fenster (Tastatur) ist eine Quelle, der Controller am Pi (639zzzzzzzzxp)
#   eine. Die zuletzt eingeschaltete gilt; die abgelöste bekommt einen Hinweis (Browser: beim nächsten Abfragen, Pi: Meldung + 1 × lang vibrieren).
# * Browser -> MoveEye: POST /api/ps5in {"a": "in", "c": <Kennung>, "f": {lx, ly, rx, ry, l2, r2, b}} bei Änderung sofort (höchstens 60/s, nur eine
#   Anfrage unterwegs), sonst alle 100 ms als Lebenszeichen. MoveEye -> Brücke: ps5pad_send (639zzzzzzzzxp, gleiche Nummer «n», gleiches Socket, Sperre),
#   bei Änderung sofort (höchstens 125/s), sonst 20/s. 500 ms ohne Eingabe -> Ruhe-Paket (alles los, weiter 20/s), 10 s ohne Eingabe -> aus.
# * Der Web-Joystick «Kopf steuern» (530, POST /api/stick) der aktiven Quelle (Cookie «mw_ps5c» = Kennung) wird zum linken Stick; /api/move und /api/mover
#   dieser Quelle werden abgelehnt (Kopf still). Andere Benutzer und die Automatik bleiben wie beim Controller am Pi unberührt.
# * Der Schlüssel «k» der Brücke bleibt in PS5PAD["sim"] (639zzzzzzzzxp) – nie an den Browser, nie ins Protokoll.
# * Schutz / Alarm werden nie berührt: es gibt nur die Felder des Pakets, keine MoveEye-Aktion.
# ----------------------------------------------------------------------------
PS5SRC_PY = r'''
PS5SRC_REST = 0.5                    # no input of the source for this long -> rest packet (everything released), as the bridge expects
PS5SRC_GONE = 10.0                   # no input for this long -> the source switches off (browser closed, phone locked)
PS5SRC_MIN = 1.0 / 125               # at most 125 packets per second to the bridge
PS5SRC_ALIVE = 0.046                 # without changes 20 per second
PS5SRC_STEP = 0.008                  # the sender looks every 8 ms
PS5SRC_CID = re.compile(r"[0-9a-f]{16}")
PS5SRC_COOKIE = "mw_ps5c"
PS5SRC = {"src": "", "cid": "", "who": "", "on_t": 0.0, "in_t": 0.0, "fields": None, "joy": (0.0, 0.0), "joy_t": 0.0, "last": None,
          "last_t": 0.0, "notes": {}, "thread": None, "err": 0}
# the keyboard (PC browser and Pi window, the same table): name -> [field, value]; field «b» = bit number (contract part 2)
PS5KEYS = {"w": ["ly", -1], "s": ["ly", 1], "a": ["lx", -1], "d": ["lx", 1],
           "arrowup": ["ry", -1], "arrowdown": ["ry", 1], "arrowleft": ["rx", -1], "arrowright": ["rx", 1],
           "k": ["b", 0], "space": ["b", 0], "l": ["b", 1], "j": ["b", 2], "i": ["b", 3], "q": ["b", 4], "e": ["b", 5], "v": ["b", 6],
           "b": ["b", 7], "backspace": ["b", 8], "enter": ["b", 9], "p": ["b", 10], "o": ["b", 11],
           "t": ["b", 12], "g": ["b", 13], "f": ["b", 14], "h": ["b", 15], "z": ["l2", 1], "c": ["r2", 1]}
PS5KEYS_TK = {"Up": "arrowup", "Down": "arrowdown", "Left": "arrowleft", "Right": "arrowright", "space": "space", "Return": "enter",
              "KP_Enter": "enter", "BackSpace": "backspace"}
PS5SRC_KIND = {"web": "PS5: a phone / browser took over", "tk": "PS5: the keyboard at the Pi window took over",
               "pi": "PS5: the controller at the Pi took over"}

_HX_PS5SRC = {
    "To PS5": ("An PS5", "Vers la PS5", "Alla PS5", "A la PS5"),
    "Everything to the PS5 (Remote Play) – the head stays still": (
        "Alles an die PS5 (Remote Play) – der Kopf bleibt still", "Tout vers la PS5 (Remote Play) – la tête reste immobile",
        "Tutto alla PS5 (Remote Play) – la testa resta ferma", "Tut a la PS5 (Remote Play) – il chau resta quiet"),
    "PS5: on – everything goes to the PS5, the head stays still": (
        "PS5: an – alles geht an die PS5, der Kopf bleibt still", "PS5 : activé – tout va à la PS5, la tête reste immobile",
        "PS5: attivo – tutto va alla PS5, la testa resta ferma", "PS5: activ – tut va a la PS5, il chau resta quiet"),
    "PS5: off – back to MoveEye": ("PS5: aus – zurück zu MoveEye", "PS5 : désactivé – retour à MoveEye", "PS5: spento – ritorno a MoveEye",
                                   "PS5: deactivà – enavos a MoveEye"),
    "PS5: a phone / browser took over": ("PS5: ein Handy / Browser hat übernommen", "PS5 : un téléphone / navigateur a pris le relais",
                                         "PS5: un telefono / browser ha preso il controllo", "PS5: in telefonin / browser ha surpiglià"),
    "PS5: the keyboard at the Pi window took over": ("PS5: die Tastatur am Pi-Fenster hat übernommen",
                                                     "PS5 : le clavier de la fenêtre du Pi a pris le relais",
                                                     "PS5: la tastiera della finestra del Pi ha preso il controllo",
                                                     "PS5: la tastatura a la fanestra dal Pi ha surpiglià"),
    "PS5: the controller at the Pi took over": ("PS5: der Controller am Pi hat übernommen", "PS5 : la manette du Pi a pris le relais",
                                                "PS5: il controller del Pi ha preso il controllo", "PS5: il controller al Pi ha surpiglià"),
    "PS5: connection lost – back to MoveEye": ("PS5: Verbindung weg – zurück zu MoveEye", "PS5 : connexion perdue – retour à MoveEye",
                                               "PS5: connessione persa – ritorno a MoveEye", "PS5: colliaziun persa – enavos a MoveEye"),
    "PS5: simulator / bridge gone – back to MoveEye": ("PS5: Simulator / Brücke weg – zurück zu MoveEye",
                                                       "PS5 : simulateur / pont disparu – retour à MoveEye",
                                                       "PS5: simulatore / ponte assente – ritorno a MoveEye",
                                                       "PS5: simulatur / punt davent – enavos a MoveEye"),
    "The head stays still while «To PS5» is on": ("Der Kopf bleibt still, solange «An PS5» an ist",
                                                  "La tête reste immobile tant que « Vers la PS5 » est activé",
                                                  "La testa resta ferma finché «Alla PS5» è attivo",
                                                  "Il chau resta quiet uschè ditg che «A la PS5» è activ"),
    "Pass through to PS5: from a phone / browser": ("Durchreichen an PS5: von einem Handy / Browser",
                                                    "Transmettre à la PS5 : depuis un téléphone / navigateur",
                                                    "Inoltro alla PS5: da un telefono / browser",
                                                    "Transmetter a la PS5: d'in telefonin / browser"),
    "Pass through to PS5: from the keyboard at the Pi window": ("Durchreichen an PS5: von der Tastatur am Pi-Fenster",
                                                                "Transmettre à la PS5 : depuis le clavier de la fenêtre du Pi",
                                                                "Inoltro alla PS5: dalla tastiera della finestra del Pi",
                                                                "Transmetter a la PS5: da la tastatura a la fanestra dal Pi"),
    "Keyboard to the PS5": ("Tastatur an die PS5", "Clavier vers la PS5", "Tastiera alla PS5", "Tastatura a la PS5"),
    "Touch buttons": ("Touch-Knöpfe", "Boutons tactiles", "Pulsanti touch", "Buttuns touch"),
    "ps5-keys": ("Tastatur: WASD = linker Stick · Pfeile = rechter Stick · K / Leertaste ✕ · L ○ · J □ · I △ · Q L1 · E R1 · Z L2 · C R2 · "
                 "V L3 · B R3 · T F G H = Steuerkreuz ↑ ← ↓ → · Enter Options · Rücktaste Create · P PS · O Touchpad",
                 "Clavier : WASD = stick gauche · flèches = stick droit · K / espace ✕ · L ○ · J □ · I △ · Q L1 · E R1 · Z L2 · C R2 · "
                 "V L3 · B R3 · T F G H = croix ↑ ← ↓ → · Entrée Options · Retour arrière Create · P PS · O pavé tactile",
                 "Tastiera: WASD = stick sinistro · frecce = stick destro · K / spazio ✕ · L ○ · J □ · I △ · Q L1 · E R1 · Z L2 · C R2 · "
                 "V L3 · B R3 · T F G H = croce ↑ ← ↓ → · Invio Options · Backspace Create · P PS · O touchpad",
                 "Tastatura: WASD = stick sanester · frizzas = stick dretg · K / spazi ✕ · L ○ · J □ · I △ · Q L1 · E R1 · Z L2 · C R2 · "
                 "V L3 · B R3 · T F G H = crusch ↑ ← ↓ → · Enter Options · Return Create · P PS · O touchpad"),
}
hx_register(_HX_PS5SRC)
_PS5SRC_EN = {"ps5-keys": "Keyboard: WASD = left stick · arrows = right stick · K / space ✕ · L ○ · J □ · I △ · Q L1 · E R1 · Z L2 · C R2 · "
                          "V L3 · B R3 · T F G H = D-pad ↑ ← ↓ → · Enter Options · Backspace Create · P PS · O touchpad"}


def _ps5src_t(k, L=None):
    L = norm_lang(L or CFG.get("lang"))
    if L == "en":
        return _PS5SRC_EN.get(k, k)
    return tr(k, L)


# ---- the fields of one packet ------------------------------------------------------------------------------------------------------------
def ps5src_clean(d):
    """the fields from a browser: sticks -1..1, L2 / R2 0..1, bits 0..0xffff; everything else = rest"""
    f = ps5pad_rest()
    if not isinstance(d, dict):
        return f
    for k in ("lx", "ly", "rx", "ry", "l2", "r2"):
        try:
            v = float(d.get(k) or 0.0)
        except (TypeError, ValueError):
            v = 0.0
        if v != v:                                       # NaN
            v = 0.0
        lo = 0.0 if k in ("l2", "r2") else -1.0
        f[k] = round(max(lo, min(1.0, v)), 3)
    try:
        f["b"] = int(d.get("b") or 0) & 0xFFFF
    except (TypeError, ValueError):
        f["b"] = 0
    return f


def ps5src_keys_fields(names):
    """held keys (names of PS5KEYS) -> the fields"""
    f = ps5pad_rest()
    for n in names:
        e = PS5KEYS.get(n)
        if not e:
            continue
        if e[0] == "b":
            f["b"] |= 1 << e[1]
        else:
            f[e[0]] = f[e[0]] + float(e[1])
    for k in ("lx", "ly", "rx", "ry"):
        f[k] = max(-1.0, min(1.0, f[k]))
    return f


def ps5src_fields(now=None):
    """what goes out now: the last input, after 500 ms without input the rest; a fresh web joystick is the left stick"""
    now = now or time.time()
    f = dict(PS5SRC["fields"] or ps5pad_rest()) if now - PS5SRC["in_t"] <= PS5SRC_REST else ps5pad_rest()
    jx, jy = PS5SRC["joy"]
    if (jx or jy) and now - PS5SRC["joy_t"] <= PS5SRC_REST:
        f["lx"], f["ly"] = jx, jy
    return f


# ---- on / off -----------------------------------------------------------------------------------------------------------------------------
def ps5src_active():
    """«web», «tk», «pi» or «» - who goes to the PS5 now"""
    return PS5SRC["src"] or ("pi" if PS5PAD.get("on") else "")


def _ps5src_note(cid, key):
    if cid:
        PS5SRC["notes"][cid] = (key, time.time())
        for c in [c for c, v in PS5SRC["notes"].items() if time.time() - v[1] > 120]:
            PS5SRC["notes"].pop(c, None)


def ps5src_on(src, cid, who=""):
    """a browser («web») or the Pi window («tk») goes to the PS5; the one before gives way with a note -> (ok, error)"""
    if src not in ("web", "tk") or not PS5SRC_CID.fullmatch(cid or "") and src == "web":
        return False, "invalid value"
    if not ps5pad_avail():
        return False, "PS5 bridge off"
    old = ps5src_active()
    if old == "pi":
        ps5pad_set(False, "taken over by the %s" % ("browser" if src == "web" else "window"))
        PADPI.update(msg=PS5SRC_KIND[src], msg_err=True)
    elif PS5SRC["src"] and PS5SRC["cid"] != cid:
        _ps5src_note(PS5SRC["cid"], PS5SRC_KIND[src])
    now = time.time()
    if PS5SRC["src"] != src or PS5SRC["cid"] != cid:
        log_event("sys", "PS5: input from the %s" % ("browser" if src == "web" else "Pi window (keyboard)"))
    # the bridge takes only rising numbers: as 639zzzzzzzzxp, from the time in ms (never lower than before)
    PS5PAD["n"] = max(int(now * 1000) - 1, PS5PAD.get("n") or 0)
    PS5SRC.update(src=src, cid=cid, who=str(who or "")[:40], on_t=now, in_t=now, fields=ps5pad_rest(), joy=(0.0, 0.0), joy_t=0.0,
                  last=None, last_t=0.0, err=0)
    PS5SRC["notes"].pop(cid, None)
    try:
        _ps5pad_clear_pad()                                # the controller at the Pi: its stick lets the head go
    except Exception:
        pass
    PADPI["led_t"] = 0.0
    t = PS5SRC.get("thread")
    if t is None or not t.is_alive():
        PS5SRC["thread"] = threading.Thread(target=_ps5src_loop, daemon=True, name="ps5src")
        PS5SRC["thread"].start()
    return True, ""


def ps5src_off(why="", note="", rest=True):
    """the browser / window source off (a rest packet first, the bridge would rest after 500 ms anyway)"""
    if not PS5SRC["src"]:
        return False
    if rest:
        try:
            if ps5pad_avail(False):
                ps5pad_send(ps5pad_rest())
        except Exception:
            pass
    if note:
        _ps5src_note(PS5SRC["cid"], note)
    src = PS5SRC["src"]
    PS5SRC.update(src="", cid="", fields=None, joy=(0.0, 0.0), last=None)
    log_event("sys", "PS5: %s off%s" % ("browser" if src == "web" else "Pi window", (" (%s)" % why) if why else ""))
    return True


def ps5src_input(src, cid, fields):
    """one input of the active source; False = not the active one (taken over / off)"""
    if not PS5SRC["src"] or PS5SRC["src"] != src or PS5SRC["cid"] != cid:
        return False
    now = time.time()
    PS5SRC["fields"] = ps5src_clean(fields)
    PS5SRC["in_t"] = now
    _ps5src_push(now)
    return True


def ps5src_joy(x, y):
    """the web joystick «Kopf steuern» (530: x right +, y up +) as the left stick (DualSense raw: +1 = down)"""
    try:
        x, y = float(x), float(y)
    except (TypeError, ValueError):
        x, y = 0.0, 0.0
    PS5SRC["joy"] = (round(max(-1.0, min(1.0, x)), 3), round(max(-1.0, min(1.0, -y)), 3) + 0.0)
    PS5SRC["joy_t"] = PS5SRC["in_t"] = time.time()
    _ps5src_push(PS5SRC["joy_t"])


def _ps5src_push(now, force=False):
    """send when the fields changed (at most 125/s) or as a sign of life (20/s)"""
    f = ps5src_fields(now)
    gap = now - PS5SRC["last_t"]
    if not force and not ((f != PS5SRC["last"] and gap >= PS5SRC_MIN) or gap >= PS5SRC_ALIVE):
        return False
    PS5SRC.update(last=f, last_t=now)
    try:
        ps5pad_send(f)
        PS5SRC["err"] = 0
    except OSError as e:
        PS5SRC["err"] += 1
        if PS5SRC["err"] in (1, 100):
            log_event("sys", ("PS5: bridge: %s" % e)[:120])
    return True


def _ps5src_loop():
    """the sender: 20/s without changes, the rest after 500 ms, off after 10 s without input or without the bridge"""
    while PS5SRC["src"]:
        try:
            now = time.time()
            if PS5PAD.get("on"):                             # the controller at the Pi came later (normally its hook did it already)
                ps5src_off("the controller at the Pi took over", PS5SRC_KIND["pi"], rest=False)
                break
            if not ps5pad_avail(False):
                ps5src_off("simulator / PS5 bridge gone", "PS5: simulator / bridge gone – back to MoveEye", rest=False)
                break
            if now - PS5SRC["in_t"] > PS5SRC_GONE:
                ps5src_off("no input for %d s" % PS5SRC_GONE, "PS5: connection lost – back to MoveEye")
                break
            _ps5src_push(now)
        except Exception as e:
            log_event("sys", ("PS5: sender: %s" % e)[:120])
        time.sleep(PS5SRC_STEP)
    PS5SRC["thread"] = None


def ps5src_rate(now=None):
    return ps5pad_rate(now)


def ps5src_view(cid="", L=None):
    """the state for one browser - never the key"""
    L = norm_lang(L or CFG.get("lang"))
    t = lambda k: _ps5src_t(k, L)
    a = ps5src_active()
    mine = bool(PS5SRC["src"] == "web" and cid and PS5SRC["cid"] == cid)
    n = PS5SRC["notes"].pop(cid, None) if cid else None
    if mine:
        line = t("PS5: on – everything goes to the PS5, the head stays still") + " · %d %s" % (ps5src_rate(), _ps5pad_t("packets/s", L))
    elif a == "web":
        line = t("Pass through to PS5: from a phone / browser")
    elif a == "tk":
        line = t("Pass through to PS5: from the keyboard at the Pi window")
    elif a == "pi":
        line = _ps5pad_t("Pass through to PS5: on", L)
    elif ps5pad_avail():
        line = _ps5pad_t("Pass through to PS5: off", L)
    else:
        line = _ps5pad_t("Pass through to PS5: not available", L)
    return {"ok": True, "avail": ps5pad_avail(), "on": bool(a), "mine": mine, "src": a, "line": line, "note": t(n[0]) if n else "",
            "keys": t("ps5-keys")}


# ---- the other sources: the controller at the Pi -----------------------------------------------------------------------------------------
def _ps5src_pi_on(source):
    """PS5PAD_ON_HOOKS: the controller at the Pi was switched on -> the browser / window gives way (no rest: the Pi sends now)"""
    if PS5SRC["src"]:
        ps5src_off("the controller at the Pi took over", PS5SRC_KIND["pi"], rest=False)


def _ps5src_pad_event(etype, code, value):
    """PADPI_EVENT_HOOKS: while a browser / the window goes to the PS5 the controller at the Pi does nothing in MoveEye (only its
    combination PS + Options 1 s, counted by 639zzzzzzzzxp before this hook, takes over)"""
    if PS5SRC["src"] and not PS5PAD.get("on"):
        return ""
    return None


def _ps5src_pad_tick(now):
    """PADPI_TICK_HOOKS: the head stays still while a browser / the window goes to the PS5"""
    return bool(PS5SRC["src"])


def _ps5src_state(st, L):
    """PADPI_STATE_HOOKS: the card «Game controller» shows when a browser / the window goes to the PS5"""
    a = PS5SRC["src"]
    if a and isinstance(st.get("ps5"), dict):
        st["ps5"]["state"] = a
        st["ps5"]["line"] = _ps5src_t("Pass through to PS5: from a phone / browser" if a == "web"
                                      else "Pass through to PS5: from the keyboard at the Pi window", L)


PS5PAD_ON_HOOKS.append(_ps5src_pi_on)
PADPI_EVENT_HOOKS.append(_ps5src_pad_event)
PADPI_TICK_HOOKS.append(_ps5src_pad_tick)
PADPI_STATE_HOOKS.append(_ps5src_state)


# ---- web: /api/ps5in (right «head») and the head routes of the active browser ------------------------------------------------------------
def _ps5src_mine(req):
    return PS5SRC["src"] == "web" and bool(PS5SRC["cid"]) and req.cookies.get(PS5SRC_COOKIE, "") == PS5SRC["cid"]


def _639zzzzzzzzxq_routes(app, reply, body):                   # + 639zzzzzzzzxq: /api/ps5in, the head of the active browser
    from flask import request, g

    @app.before_request
    def ps5src_head_guard():                                    # runs after login and role_guard (550): the joystick = left stick
        if request.method != "POST" or request.path not in ("/api/stick", "/api/move", "/api/mover") or not _ps5src_mine(request):
            return None
        d = request.get_json(force=True, silent=True) or {}
        if request.path == "/api/stick":
            ps5src_joy(d.get("x"), d.get("y"))
            return reply({"ok": False, "ps5": True})
        L = norm_lang(d.get("lang") if isinstance(d, dict) else None)
        return reply({"ok": False, "ps5": True, "error": _ps5src_t("The head stays still while «To PS5» is on", L)})

    @app.route("/api/ps5in", methods=["GET", "POST"])
    def api_ps5in():
        if getattr(g, "appkey", None):                          # programs (app keys) never steer the PS5
            return reply({"ok": False, "error": "not allowed"}, 403)
        if request.method == "GET":
            return reply(ps5src_view(str(request.args.get("c") or "")[:16], request.args.get("lang")))
        d = body() or {}
        a, cid = str(d.get("a") or ""), str(d.get("c") or "")[:16]
        if a == "in":                                           # the hot path: small answer
            if ps5src_input("web", cid, d.get("f")):
                return reply({"ok": True})
            n = PS5SRC["notes"].get(cid)
            return reply({"ok": False, "mine": False, "note": _ps5src_t(n[0], d.get("lang")) if n else ""}, 409)
        L = norm_lang(d.get("lang"))
        if a == "on":
            ok, err = ps5src_on("web", cid, getattr(g, "user", ""))
            st = ps5src_view(cid, L)
            st.update(ok=ok, error=_ps5src_t(err, L) if err else None)
            return reply(st, 200 if ok else 409)
        if a == "off":
            if PS5SRC["src"] == "web" and PS5SRC["cid"] == cid:
                ps5src_off("off in the browser")
            return reply(ps5src_view(cid, L))
        return reply({"ok": False, "error": tr("unknown action", L)}, 400)


ROUTE_HOOKS.append(_639zzzzzzzzxq_routes)                 # Phase 2 (P8a): the web routes of this part, in part order (550)


# ROLE_HOOKS (P8e): /api/ps5in only with the right «head» (Kopf steuern) - the address exists only with the ZIP, so the rule is here
def _ra_639zzzzzzzzxq_ps5in(role, path, method, d, perms=None):  # + 639zzzzzzzzxq: «head» or the administrator
    if path != "/api/ps5in":
        return ROLE_NEXT
    if role == "admin":
        return True
    P = set(perms) if perms is not None else set(ROLE_PERMS.get(ROLE_OLD.get(role, role), ()))
    return "head" in P


ROLE_HOOKS.append(_ra_639zzzzzzzzxq_ps5in)
APPKEY_DENY_PATHS.add("/api/ps5in")


PS5IN_JS = r"""
<style id="p5-css">
#p5v{position:absolute;inset:0;z-index:3;pointer-events:none}#p5v[hidden],#p5chip[hidden]{display:none}
#p5v .p5b,#p5v .p5s{position:absolute;pointer-events:auto;touch-action:none;user-select:none;-webkit-user-select:none}
#p5v .p5b{width:42px;height:42px;border-radius:50%;border:1px solid rgba(255,255,255,.35);background:rgba(8,12,20,.55);color:#fff;
  font:600 17px/40px system-ui,sans-serif;text-align:center;padding:0}
#p5v .p5b.sq{border-radius:10px;font-size:13px}#p5v .p5b.dn{background:#3b82f6;border-color:#3b82f6}
#p5v .p5s{width:112px;height:112px;border-radius:50%;border:2px solid rgba(255,255,255,.3);background:rgba(8,12,20,.35);bottom:84px}
#p5v .p5s i{position:absolute;left:50%;top:50%;width:46px;height:46px;margin:-23px 0 0 -23px;border-radius:50%;background:rgba(255,255,255,.55)}
#p5v .p5s.l{left:max(12px,env(safe-area-inset-left,0px))}#p5v .p5s.r{right:max(12px,env(safe-area-inset-right,0px))}
#p5v .p5hint{position:absolute;left:50%;top:max(58px,env(safe-area-inset-top,0px));transform:translateX(-50%);font-size:11px;color:#cfe0ff;
  background:rgba(8,12,20,.6);padding:3px 8px;border-radius:8px;white-space:nowrap;max-width:calc(100% - 120px);overflow:hidden;text-overflow:ellipsis}
#p5chip{position:fixed;z-index:185;left:50%;top:max(8px,env(safe-area-inset-top,0px));transform:translateX(-50%);display:flex;gap:6px;align-items:center;
  background:#1d4ed8;color:#fff;border-radius:22px;padding:4px 4px 4px 12px;font:600 13px system-ui,sans-serif;box-shadow:0 4px 14px rgba(0,0,0,.4)}
#p5chip button{width:36px;height:36px;border-radius:50%;border:0;background:rgba(255,255,255,.2);color:#fff;font-size:18px;padding:0}
</style>
<script>
(function () {
  if (document.body.dataset.tab !== "live") return;
  try { const D = /*P5DE*/{}; for (const k in D) if (typeof I18N !== "undefined" && !(k in I18N.de)) I18N.de[k] = D[k]; } catch (e) {}
  const T = x => (typeof t === "function" ? t(x) : x);
  const LG = () => (typeof LANG !== "undefined" ? LANG : "en");
  const E = (tag, cls, text) => { const x = document.createElement(tag); if (cls) x.className = cls; if (text != null) x.textContent = text; return x; };
  const KM = /*P5KEYS*/{};
  const GPB = [[0, 0], [1, 1], [2, 2], [3, 3], [4, 4], [5, 5], [10, 6], [11, 7], [8, 8], [9, 9], [16, 10], [17, 11], [12, 12], [13, 13], [14, 14], [15, 15]];
  const BIT = {9: 9, 16: 10};
  const rnd = () => { const a = new Uint8Array(8); (window.crypto || {}).getRandomValues ? crypto.getRandomValues(a) : a.forEach((_, i) => { a[i] = Math.random() * 256; });
    return [...a].map(x => x.toString(16).padStart(2, "0")).join(""); };
  const S = {cid: rnd(), on: false, mine: false, avail: false, keys: new Set(), last: "", sentT: 0, busy: false, touch: {lx: 0, ly: 0, rx: 0, ry: 0, l2: 0, r2: 0, b: 0}, kb: ""};
  window.mwPs5 = S;                                          // for the test (never the key - the browser never has it)
  const toastT = m => { if (m && typeof toast === "function") toast(m); };
  const setCookie = on => { document.cookie = "mw_ps5c=" + (on ? S.cid : "") + "; path=/; SameSite=Strict" + (on ? "" : "; max-age=0"); };
  const pads = () => (window.MWPad ? MWPad.pads() : []);
  const pvOpen = () => { const w = document.getElementById("pv"); return !!(w && !w.hidden); };
  function api(d) {
    return fetch("/api/ps5in", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(Object.assign({lang: LG()}, d))})
      .then(r => r.json().catch(() => ({ok: false})).then(j => Object.assign(j || {}, {status: r.status}))).catch(() => ({ok: false, status: 0}));
  }
  // ---- on / off -----------------------------------------------------------------------------------------------------------------------
  function mineSet(on, msg) {
    const was = S.on && S.mine; S.on = S.mine = !!on; setCookie(S.on);
    if (!S.on) { S.keys.clear(); Object.assign(S.touch, {lx: 0, ly: 0, rx: 0, ry: 0, l2: 0, r2: 0, b: 0}); VC.querySelectorAll(".dn").forEach(b => b.classList.remove("dn")); knobs(); }
    if (was !== S.on && window.MWPad) { MWPad.rumble(null, S.on ? "seen" : "caught"); if (S.on) setTimeout(() => MWPad.rumble(null, "seen"), 250); }
    if (msg) toastT("🎮 " + msg);
    paint();
  }
  function toggle() {
    if (S.on && S.mine) return api({a: "off", c: S.cid}).then(j => { mineSet(false, T("PS5: off – back to MoveEye")); state(j); });
    return api({a: "on", c: S.cid}).then(j => {
      if (j.ok) { mineSet(true, T("PS5: on – everything goes to the PS5, the head stays still")); state(j); }
      else toastT("⚠ " + (j.error || T("not allowed for your user")));
      return j;
    });
  }
  window.mwPs5Toggle = toggle;
  function state(j) {
    if (!j || j.ok === false && j.status) { if (j && j.status === 403) S.avail = false; paint(); return; }
    S.avail = !!j.avail;
    if (S.on && S.mine && !j.mine) mineSet(false, j.note || T("PS5: off – back to MoveEye"));
    else if (j.note) toastT("🎮 " + j.note);
    if (j.keys) S.kb = j.keys;
    paint();
  }
  const poll = () => fetch("/api/ps5in?c=" + S.cid + "&lang=" + LG(), {cache: "no-store"}).then(r => r.ok ? r.json() : {ok: false, status: r.status}).then(state).catch(() => {});
  setInterval(() => { if (!document.hidden && (pvOpen() || S.on)) poll(); }, 1000);
  // ---- the controller at the phone / iPad (Gamepad API, standard mapping): PS + Options 1 s = on / off, never out ---------------------
  const PG = {down: {}, masked: false, latch: false, pulse: {}};
  const prs = (g, i) => { const b = g.buttons[i]; return !!(b && (b.pressed || b.value > 0.5)); };
  const ax = (g, i) => { const v = +g.axes[i] || 0; return Math.abs(v) < 0.06 ? 0 : Math.round(Math.max(-1, Math.min(1, v)) * 1000) / 1000; };
  const tv = (g, i) => { const b = g.buttons[i]; return b ? Math.round(Math.max(0, Math.min(1, b.value || (b.pressed ? 1 : 0))) * 1000) / 1000 : 0; };
  function padRead(now) {
    const g = pads()[0];
    if (!g) { PG.down = {}; PG.masked = PG.latch = false; return null; }
    [9, 16].forEach(i => {
      if (prs(g, i)) { if (!(i in PG.down)) PG.down[i] = now; }
      else if (i in PG.down) { const t0 = PG.down[i]; delete PG.down[i]; if (S.on && S.mine && !PG.masked && now - t0 < 150) PG.pulse[i] = now + 100; }
    });
    if (!(9 in PG.down) && !(16 in PG.down)) PG.masked = PG.latch = false;
    if ((9 in PG.down) && (16 in PG.down)) {
      PG.masked = true;
      if (!PG.latch && now - Math.max(PG.down[9], PG.down[16]) >= 1000) { PG.latch = true; if (S.on && S.mine || S.avail) toggle(); else toastT("🎮 " + T("PS5 bridge off")); }
    }
    if (!(S.on && S.mine)) return null;
    const f = {lx: ax(g, 0), ly: ax(g, 1), rx: ax(g, 2), ry: ax(g, 3), l2: tv(g, 6), r2: tv(g, 7), b: 0};
    GPB.forEach(([i, bit]) => { if (i !== 9 && i !== 16 && prs(g, i)) f.b |= 1 << bit; });
    if (!PG.masked) [9, 16].forEach(i => { if ((i in PG.down && now - PG.down[i] >= 150) || now < (PG.pulse[i] || 0)) f.b |= 1 << BIT[i]; });
    return f;
  }
  // ---- the keyboard (PC browser): the same table as the Pi window -----------------------------------------------------------------------
  const kname = e => (e.key === " " ? "space" : String(e.key || "").toLowerCase());
  function keysF() {
    if (!S.keys.size) return null;
    const f = {lx: 0, ly: 0, rx: 0, ry: 0, l2: 0, r2: 0, b: 0};
    S.keys.forEach(n => { const m = KM[n]; if (!m) return; if (m[0] === "b") f.b |= 1 << m[1]; else f[m[0]] += m[1]; });
    ["lx", "ly", "rx", "ry"].forEach(k => { f[k] = Math.max(-1, Math.min(1, f[k])); });
    return f;
  }
  const typing = () => { const a = document.activeElement; return !!(a && /INPUT|SELECT|TEXTAREA/.test(a.tagName) && a.type !== "range" && a.type !== "checkbox"); };
  addEventListener("keydown", e => {
    if (!(S.on && S.mine) || typing() || e.ctrlKey || e.metaKey || e.altKey) return;
    const n = kname(e); if (!KM[n]) return;
    e.preventDefault(); e.stopImmediatePropagation();         // not the arrows of the head (530) and not the page
    if (!S.keys.has(n)) { S.keys.add(n); tick(); }
  }, true);
  addEventListener("keyup", e => { const n = kname(e); if (S.keys.delete(n)) { e.preventDefault(); e.stopImmediatePropagation(); tick(); } }, true);
  addEventListener("blur", () => { if (S.keys.size) { S.keys.clear(); tick(); } });
  // ---- the virtual controller (touch buttons) in the controller view ---------------------------------------------------------------------
  const VC = E("div"); VC.id = "p5v"; VC.hidden = true;
  const HINT = E("div", "p5hint");
  VC.appendChild(HINT);
  const BTN = [["✕", 0, "right:68px;bottom:206px"], ["○", 1, "right:22px;bottom:252px"], ["□", 2, "right:114px;bottom:252px"], ["△", 3, "right:68px;bottom:298px"],
               ["↑", 12, "left:68px;bottom:298px"], ["↓", 13, "left:68px;bottom:206px"], ["←", 14, "left:22px;bottom:252px"], ["→", 15, "left:114px;bottom:252px"],
               ["L1", 4, "left:12px;top:max(112px,calc(env(safe-area-inset-top,0px) + 104px))", "sq"], ["R1", 5, "right:12px;top:max(112px,calc(env(safe-area-inset-top,0px) + 104px))", "sq"],
               ["L2", "l2", "left:12px;top:max(62px,calc(env(safe-area-inset-top,0px) + 56px))", "sq"], ["R2", "r2", "right:64px;top:max(62px,calc(env(safe-area-inset-top,0px) + 56px))", "sq"],
               ["Opt", 9, "left:calc(50% + 6px);bottom:150px", "sq"], ["PS", 10, "left:calc(50% - 48px);bottom:150px", "sq"]];
  BTN.forEach(([lb, v, pos, cls]) => {
    const b = E("button", "p5b" + (cls ? " " + cls : ""), lb); b.type = "button"; b.style.cssText = pos; b.dataset.v = v;
    b.setAttribute("aria-label", "PS5 " + lb);
    const set = on => { b.classList.toggle("dn", on); if (typeof v === "number") { if (on) S.touch.b |= 1 << v; else S.touch.b &= ~(1 << v); } else S.touch[v] = on ? 1 : 0; tick(); };
    b.addEventListener("pointerdown", e => { e.preventDefault(); e.stopPropagation(); try { b.setPointerCapture(e.pointerId); } catch (x) {} set(true); });
    ["pointerup", "pointercancel", "lostpointercapture"].forEach(ev => b.addEventListener(ev, e => { e.stopPropagation(); if (b.classList.contains("dn")) set(false); }));
    b.addEventListener("contextmenu", e => e.preventDefault());
    VC.appendChild(b);
  });
  function stick(side) {
    const s = E("div", "p5s " + side), k = E("i"); s.appendChild(k); s.setAttribute("aria-label", "PS5 stick " + side); let id = null;
    const xk = side === "l" ? ["lx", "ly"] : ["rx", "ry"];
    const mv = e => { const r = s.getBoundingClientRect(), R = r.width / 2; let dx = (e.clientX - r.left - R) / R, dy = (e.clientY - r.top - R) / R;
      const m = Math.hypot(dx, dy); if (m > 1) { dx /= m; dy /= m; }
      S.touch[xk[0]] = Math.round(dx * 1000) / 1000; S.touch[xk[1]] = Math.round(dy * 1000) / 1000; k.style.transform = "translate(" + dx * R * 0.6 + "px," + dy * R * 0.6 + "px)"; tick(); };
    s.addEventListener("pointerdown", e => { if (id !== null) return; e.preventDefault(); e.stopPropagation(); id = e.pointerId; try { s.setPointerCapture(id); } catch (x) {} mv(e); });
    s.addEventListener("pointermove", e => { if (e.pointerId === id) { e.preventDefault(); mv(e); } });
    ["pointerup", "pointercancel", "lostpointercapture"].forEach(ev => s.addEventListener(ev, e => { if (e.pointerId !== id) return; id = null;
      S.touch[xk[0]] = S.touch[xk[1]] = 0; k.style.transform = ""; tick(); }));
    s.k = k; VC.appendChild(s); return s;
  }
  const SL = stick("l"), SR = stick("r");
  const knobs = () => { SL.k.style.transform = SR.k.style.transform = ""; };
  // ---- the chip «🎮 PS5 ×» on the live page while this browser goes to the PS5 and the controller view is closed --------------------
  const CHIP = E("div"); CHIP.id = "p5chip"; CHIP.hidden = true;
  const CT = E("span", "", "🎮 PS5"), CX = E("button", "", "×"); CX.type = "button"; CX.setAttribute("aria-label", "×");
  CX.onclick = e => { e.stopPropagation(); toggle(); };
  CHIP.append(CT, CX); document.body.appendChild(CHIP);
  // ---- the button «🎮 An PS5» in the bar of the controller view (538: window.pvExtra) ------------------------------------------------
  function hook() {
    const W = document.getElementById("pv");
    if (W && !VC.parentNode) W.appendChild(VC);
    if (!window.pvExtra || hook.done) return;
    hook.done = true;
    window.pvExtra("ps5", {ic: "🎮", lb: "To PS5", tip: "Everything to the PS5 (Remote Play) – the head stays still", on: () => S.on && S.mine,
      ok: () => S.avail || (S.on && S.mine), go: () => toggle()}, true);
    if (window.pvPadHook) window.pvPadHook(() => S.on && S.mine);
  }
  function paint() {
    hook();
    const mine = S.on && S.mine, open = pvOpen();
    VC.hidden = !(mine && open && !pads().length);
    HINT.textContent = "🎮 " + T("To PS5") + (S.kb && !pads().length && !(navigator.maxTouchPoints > 0) ? " · " + S.kb : "");
    CHIP.hidden = !(mine && !open);
    if (window.pvBar) window.pvBar();
  }
  // ---- the loop: merge pad + touch + keyboard of this browser, send on change (at most 60/s, one request at a time), else 10/s ---------
  const mag = (x, y) => Math.hypot(x, y);
  function merge(L) {
    const f = {lx: 0, ly: 0, rx: 0, ry: 0, l2: 0, r2: 0, b: 0};
    L.forEach(x => { if (!x) return;
      if (mag(x.lx, x.ly) > mag(f.lx, f.ly)) { f.lx = x.lx; f.ly = x.ly; }
      if (mag(x.rx, x.ry) > mag(f.rx, f.ry)) { f.rx = x.rx; f.ry = x.ry; }
      f.l2 = Math.max(f.l2, x.l2); f.r2 = Math.max(f.r2, x.r2); f.b |= x.b; });
    return f;
  }
  function tick() {
    const now = performance.now();
    const p = padRead(now);
    if (!(S.on && S.mine)) return;
    const f = merge([p, S.touch, keysF()]), sig = JSON.stringify(f);
    if (!((sig !== S.last && now - S.sentT >= 16) || now - S.sentT >= 100) || S.busy) return;
    S.last = sig; S.sentT = now; S.busy = true;
    api({a: "in", c: S.cid, f: f}).then(j => { S.busy = false;
      if (j.status === 409 && j.mine === false) mineSet(false, j.note || T("PS5: off – back to MoveEye"));
      else if (j.status === 403) mineSet(false, T("not allowed for your user")); });
  }
  setInterval(tick, 10);
  addEventListener("gamepadconnected", paint); addEventListener("gamepaddisconnected", paint);
  setInterval(paint, 1000);
  setTimeout(() => { hook(); poll(); }, 300);
})();
</script>
"""
_P5DE = {k: v[0] for k, v in _HX_PS5SRC.items() if k != "ps5-keys"}
WEB_PAGE = WEB_PAGE.replace("</body>", PS5IN_JS.replace("/*P5DE*/{}", json.dumps(_P5DE, ensure_ascii=False), 1)
                            .replace("/*P5KEYS*/{}", json.dumps(PS5KEYS, separators=(",", ":")), 1) + "</body>", 1)


# ---- window (Tkinter): «⌨ Keyboard to the PS5» in Einstellungen → Bedienung & Anzeigen → Game-Controller (PADPI_TK_HOOKS) ------------------
PS5SRC_TK = {"down": {}, "bound": set()}


def ps5src_tk_key(keysym, down, now=None):
    """one key of the Pi window (Tk keysym) -> True when it belongs to the PS5 (only while the window is the source)"""
    n = PS5KEYS_TK.get(keysym, keysym.lower() if len(keysym or "") == 1 else "")
    if n not in PS5KEYS or PS5SRC["src"] != "tk":
        return False
    if down:
        PS5SRC_TK["down"][n] = now or time.time()
    else:
        PS5SRC_TK["down"].pop(n, None)
    ps5src_input("tk", "tk", ps5src_keys_fields(PS5SRC_TK["down"]))
    return True


def _ps5src_tk_rows(app, sbody):
    """PADPI_TK_HOOKS: a switch and its line (the same as the button «🎮 An PS5» of the controller view)"""
    root = app.root
    var = tk.BooleanVar(value=PS5SRC["src"] == "tk")
    line = ttk.Label(sbody, text="", style="Mut.TLabel", wraplength=330, justify="left")
    rel = {}

    def on_key(e, down):
        ks = getattr(e, "keysym", "") or ""
        if not down:                                       # X11 repeats a held key as release + press: wait 40 ms for the press
            rel[ks] = root.after(40, lambda: (rel.pop(ks, None), ps5src_tk_key(ks, False)))
            return None
        if ks in rel:
            try:
                root.after_cancel(rel.pop(ks))
            except Exception:
                pass
            return "break" if PS5SRC["src"] == "tk" else None
        return "break" if ps5src_tk_key(ks, True) else None

    if id(root) not in PS5SRC_TK["bound"]:                    # once per window, «add»: the other key bindings stay
        PS5SRC_TK["bound"].add(id(root))
        root.bind_all("<KeyPress>", lambda e: on_key(e, True), add="+")
        root.bind_all("<KeyRelease>", lambda e: on_key(e, False), add="+")

    def paint():
        v = ps5src_view("", CFG.get("lang"))
        on = PS5SRC["src"] == "tk"
        if var.get() != on:
            var.set(on)
        line.config(text=("🎮 " + _ps5src_t("PS5: on – everything goes to the PS5, the head stays still") if on else "🎮 " + v["line"])
                    + "\n" + v["keys"])

    def beat():                                                # 10/s while on: the window is alive (else the rest after 500 ms)
        try:
            if not line.winfo_exists():
                return
            if PS5SRC["src"] == "tk":
                ps5src_input("tk", "tk", ps5src_keys_fields(PS5SRC_TK["down"]))
                root.after(100, beat)
            else:
                PS5SRC_TK["down"].clear()
            paint()
        except Exception:
            pass

    def flip():
        if var.get():
            ok, err = ps5src_on("tk", "tk", "window")
            if not ok:
                var.set(False)
                line.config(text="⚠ " + _ps5pad_t(err) if err == "PS5 bridge off" else "⚠ " + tr(err))
                return
            PS5SRC_TK["down"].clear()
            root.after(100, beat)
        else:
            if PS5SRC["src"] == "tk":
                ps5src_off("off in the window")
            PS5SRC_TK["down"].clear()
        paint()

    ttk.Checkbutton(sbody, text="⌨ " + _ps5src_t("Keyboard to the PS5"), variable=var, command=flip).pack(anchor="w", pady=(8, 0))
    line.pack(anchor="w")
    paint()
    return var


PADPI_TK_HOOKS.append(_ps5src_tk_rows)


# ---- the manual: one paragraph after «An PS5 durchreichen» -----------------------------------------------------------------------------
_PS5SRC_KEYS_HTML = {L: (_PS5SRC_EN["ps5-keys"] if L == "en" else (_HX_PS5SRC["ps5-keys"][("de", "fr", "it", "rm").index(L)]))
                     for L in ("de", "en", "fr", "it", "rm")}
HELP_PS5SRC = {
    "de": '<p id="ps5src-help"><b>🎮 An PS5 vom Handy, iPad, PC oder Pi-Fenster:</b> In der Controller-Ansicht (🎮 auf dem Live-Bild) gibt es den Knopf '
          '<b>«🎮 An PS5»</b>, sobald die PS5-Brücke im Simulator bereit ist. Er schickt alles von diesem Gerät an die PS5: einen Game-Controller am Handy / '
          'iPad (alle Tasten und Sticks; auch hier PS + Options 1 s halten = an / aus), den <b>virtuellen Controller</b> auf dem Bildschirm (✕ ○ □ △, L1 / R1 / '
          'L2 / R2, Steuerkreuz, zwei Sticks, Options, PS – er erscheint, wenn kein Controller verbunden ist), die <b>Tastatur</b> im PC-Browser und den '
          'Joystick «Kopf steuern» der Live-Seite als linken Stick. Ist die Controller-Ansicht zu, zeigt oben «🎮 PS5 ×» – × schaltet aus. Im Pi-Fenster: '
          'Einstellungen → Bedienung &amp; Anzeigen → Game-Controller → «⌨ Tastatur an die PS5». Immer gilt nur eine Quelle: die zuletzt eingeschaltete '
          '(auch gegenüber dem Controller am Pi); die andere bekommt einen Hinweis. Der Kopf bleibt still, Schutz und Alarm bleiben unberührt. Nur wer den '
          'Kopf steuern darf, kann das. Kommt 0,5 s nichts mehr vom Gerät, lässt MoveEye an der PS5 alles los; nach 10 s schaltet es aus. '
          + _PS5SRC_KEYS_HTML["de"] + '.</p>',
    "en": '<p id="ps5src-help"><b>🎮 To PS5 from a phone, iPad, PC or the Pi window:</b> the controller view (🎮 on the live picture) has the button '
          '<b>«🎮 To PS5»</b> as soon as the PS5 bridge in the simulator is ready. It sends everything of this device to the PS5: a game controller at the '
          'phone / iPad (all buttons and sticks; here too hold PS + Options 1 s = on / off), the <b>virtual controller</b> on the screen (✕ ○ □ △, L1 / R1 / '
          'L2 / R2, D-pad, two sticks, Options, PS – it shows when no controller is connected), the <b>keyboard</b> in a PC browser and the joystick '
          '«Steer the head» of the live page as the left stick. With the controller view closed «🎮 PS5 ×» shows at the top – × switches off. In the Pi '
          'window: Settings → Controls &amp; displays → Game controller → «⌨ Keyboard to the PS5». Only one source counts: the one switched on last (also '
          'against the controller at the Pi); the other gets a note. The head stays still, protection and alarm stay untouched. Only who may steer the head '
          'can do this. If nothing comes from the device for 0.5 s, MoveEye releases everything at the PS5; after 10 s it switches off. '
          + _PS5SRC_KEYS_HTML["en"] + '.</p>',
    "fr": '<p id="ps5src-help"><b>🎮 Vers la PS5 depuis un téléphone, un iPad, un PC ou la fenêtre du Pi :</b> la vue manette (🎮 sur l’image en direct) '
          'a le bouton <b>« 🎮 Vers la PS5 »</b> dès que le pont PS5 du simulateur est prêt. Il envoie tout de cet appareil à la PS5 : une manette sur le '
          'téléphone / l’iPad (toutes les touches et sticks ; ici aussi PS + Options 1 s = activé / désactivé), la <b>manette virtuelle</b> à l’écran (✕ ○ □ △, '
          'L1 / R1 / L2 / R2, croix, deux sticks, Options, PS – elle apparaît sans manette connectée), le <b>clavier</b> d’un navigateur sur PC et le joystick '
          '« Diriger la tête » de la page en direct comme stick gauche. Vue manette fermée, « 🎮 PS5 × » s’affiche en haut – × désactive. Dans la fenêtre du '
          'Pi : Réglages → Commandes et affichages → Manette de jeu → « ⌨ Clavier vers la PS5 ». Une seule source compte : la dernière activée (aussi face à la '
          'manette du Pi) ; l’autre reçoit un avis. La tête reste immobile, protection et alarme restent intactes. Seul qui peut diriger la tête peut le '
          'faire. Si rien ne vient de l’appareil pendant 0,5 s, MoveEye relâche tout sur la PS5 ; après 10 s il désactive. ' + _PS5SRC_KEYS_HTML["fr"] + '.</p>',
    "it": '<p id="ps5src-help"><b>🎮 Alla PS5 da telefono, iPad, PC o finestra del Pi:</b> la vista controller (🎮 sull’immagine live) ha il pulsante '
          '<b>«🎮 Alla PS5»</b> appena il ponte PS5 nel simulatore è pronto. Invia tutto di questo dispositivo alla PS5: un controller sul telefono / iPad '
          '(tutti i tasti e gli stick; anche qui PS + Options 1 s = attivo / spento), il <b>controller virtuale</b> sullo schermo (✕ ○ □ △, L1 / R1 / L2 / R2, '
          'croce, due stick, Options, PS – appare senza controller collegato), la <b>tastiera</b> in un browser sul PC e il joystick «Guidare la testa» della '
          'pagina live come stick sinistro. Con la vista controller chiusa, in alto appare «🎮 PS5 ×» – × spegne. Nella finestra del Pi: Impostazioni → '
          'Display e tasti → Controller di gioco → «⌨ Tastiera alla PS5». Conta una sola fonte: l’ultima attivata (anche rispetto al controller del Pi); '
          'l’altra riceve un avviso. La testa resta ferma, protezione e allarme restano intatti. Solo chi può guidare la testa può farlo. Se dal dispositivo '
          'non arriva nulla per 0,5 s, MoveEye rilascia tutto sulla PS5; dopo 10 s spegne. ' + _PS5SRC_KEYS_HTML["it"] + '.</p>',
    "rm": '<p id="ps5src-help"><b>🎮 A la PS5 dal telefonin, iPad, PC u da la fanestra dal Pi:</b> la vista dal controller (🎮 sin il maletg live) ha il '
          'buttun <b>«🎮 A la PS5»</b> uschespert ch’il punt PS5 en il simulatur è pront. El trametta tut da quest apparat a la PS5: in controller al '
          'telefonin / iPad (tut las tastas ed ils sticks; er qua PS + Options 1 s = activ / deactivà), il <b>controller virtual</b> sin il visur (✕ ○ □ △, '
          'L1 / R1 / L2 / R2, crusch, dus sticks, Options, PS – el cumpara senza controller colliià), la <b>tastatura</b> en in browser sin il PC ed il '
          'joystick «Guidar il chau» da la pagina live sco stick sanester. Cun la vista dal controller serrada cumpara survart «🎮 PS5 ×» – × deactivescha. '
          'En la fanestra dal Pi: Parameters → Visualisaziuns e tastas → Controller da gieu → «⌨ Tastatura a la PS5». I vala mo ina funtauna: quella '
          'activada sco ultima (er envers il controller al Pi); l’autra survegn in avis. Il chau resta quiet, protecziun ed alarm restan intactas. Mo tgi '
          'che dastga guidar il chau po far quai. Sch’i na vegn nagut dal apparat durant 0,5 s, relascha MoveEye tut a la PS5; suenter 10 s deactivescha '
          'el. ' + _PS5SRC_KEYS_HTML["rm"] + '.</p>',
}


def _help_ps5src(doc, lang):
    i = doc.find('<p id="ps5pad-help"')
    if i < 0 or 'id="ps5src-help"' in doc:
        return doc
    j = doc.find("</p>", i)
    return doc[:j + 4] + HELP_PS5SRC[lang] + doc[j + 4:] if j >= 0 else doc


_hp_en_ps5src = HELP_PAGE.find('<div lang="en">')
if _hp_en_ps5src > 0:
    HELP_PAGE = _help_ps5src(HELP_PAGE[:_hp_en_ps5src], "de") + _help_ps5src(HELP_PAGE[_hp_en_ps5src:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_ps5src(HELP_X[_L], _L)


def ps5src_selftest():
    """Tastatur -> Felder, Bereinigung, Browser an / Eingabe / Ruhe nach 500 ms, Ablösung Pi <-> Browser <-> Fenster mit Hinweis, Schlüssel nie in der Ansicht"""
    g_ = globals()
    keep = {k: CFG.get(k) for k in ("sim_on", "sim_url")}
    keep_sim = {k: SIM.get(k) for k in ("ok", "t")}
    keep_fn = {k: g_[k] for k in ("log_event", "padpi_rumble")}
    keep_p5 = dict(PS5PAD)
    keep_src = dict(PS5SRC)
    keep_msg = (PADPI.get("msg"), PADPI.get("msg_err"))
    rx = _p5sock.socket(_p5sock.AF_INET, _p5sock.SOCK_DGRAM)
    try:
        rx.bind(("127.0.0.1", 0)); rx.settimeout(0.5)
        g_["log_event"] = lambda *a, **k: None
        g_["padpi_rumble"] = lambda kind: True
        PS5PAD.update(on=False, sock=None, addr=None, addr_key=None, n=0, sent=deque(maxlen=300), down={}, pulse={})
        PS5SRC.update(src="", cid="", notes={}, thread=None)
        CFG.update(sim_on=True, sim_url="http://127.0.0.1:8765")
        SIM.update(ok=True, t=time.time())
        KEY = "c0ffee00c0ffee00"
        ps5pad_take({"ps5": {"an": True, "bereit": True, "port": rx.getsockname()[1], "k": KEY}})
        f = ps5src_keys_fields({"w": 1, "d": 1, "k": 1, "z": 1, "arrowleft": 1, "enter": 1})
        assert f == {"lx": 1.0, "ly": -1.0, "rx": -1.0, "ry": 0.0, "l2": 1.0, "r2": 0.0, "b": (1 << 0) | (1 << 9)}, "keys -> fields %s" % f
        assert ps5src_clean({"lx": 5, "ly": "x", "l2": -1, "b": 1 << 20 | 3, "k": "evil"}) == {"lx": 1.0, "ly": 0.0, "rx": 0.0, "ry": 0.0, "l2": 0.0,
                                                                                               "r2": 0.0, "b": 3}, "clean"
        A, B = "0123456789abcdef", "fedcba9876543210"
        assert ps5src_on("web", "nothex", "x") == (False, "invalid value"), "bad id"
        assert ps5src_on("web", A, "a")[0] and ps5src_active() == "web", "browser A on"
        t0 = int(time.time() * 1000)
        assert ps5src_input("web", A, {"rx": 0.5, "b": 1}), "input A"
        p = json.loads(rx.recv(600))
        while p["rx"] != 0.5:
            p = json.loads(rx.recv(600))
        assert set(p) == {"v", "k", "n", "lx", "ly", "rx", "ry", "l2", "r2", "b"} and p["k"] == KEY and p["n"] >= t0 - 60000 and p["b"] == 1, "packet %s" % p
        assert KEY not in json.dumps(ps5src_view(A, "de")) and ps5src_view(A)["mine"], "view: mine, no key"
        assert not ps5src_input("web", B, {"b": 2}), "B is not the source"
        ps5src_joy(0.0, 1.0)
        assert ps5src_fields()["ly"] == -1.0, "joystick up = ly -1"
        PS5SRC["in_t"] = PS5SRC["joy_t"] = time.time() - 0.6
        assert ps5src_fields() == ps5pad_rest(), "500 ms without input -> rest"
        assert ps5src_on("web", B, "b")[0] and ps5src_view(A, "de")["note"] == "PS5: ein Handy / Browser hat übernommen", "B takes over, A gets a note"
        assert ps5src_on("tk", "tk")[0] and ps5src_view(B, "en")["note"] == "PS5: the keyboard at the Pi window took over", "window takes over"
        ps5pad_set(True, rumble=False)
        assert PS5SRC["src"] == "" and ps5src_active() == "pi", "the controller at the Pi takes over"
        assert ps5src_on("web", A)[0] and PS5PAD["on"] is False and PADPI["msg"] == "PS5: a phone / browser took over", "browser takes over the Pi"
        n1 = PS5PAD["n"]
        ps5src_input("web", A, {"b": 4})
        assert PS5PAD["n"] > n1, "the number keeps rising"
        assert ps5src_off("test") and ps5src_active() == "", "off"
        assert DE.get("To PS5") == "An PS5" and all(TRX[L_].get("To PS5") for L_ in ("fr", "it", "rm")), "texts"
        assert HELP_PAGE.count('id="ps5src-help"') == 2 and all('id="ps5src-help"' in HELP_X.get(L_, 'id="ps5src-help"') for L_ in ("fr", "it", "rm")), "manual"
        assert "pvExtra(\"ps5\"" in WEB_PAGE and '"w":["ly",-1]' in WEB_PAGE, "web page"
        return "ok"
    finally:
        PS5SRC["src"] = ""
        time.sleep(0.03)
        rx.close()
        try:
            if PS5PAD.get("sock") is not None:
                PS5PAD["sock"].close()
        except OSError:
            pass
        CFG.update(keep); SIM.update(keep_sim); g_.update(keep_fn)
        PS5PAD.clear(); PS5PAD.update(keep_p5); PS5PAD.update(on=False, sim=None, sock=None, addr=None, addr_key=None)
        PS5SRC.clear(); PS5SRC.update(keep_src); PS5SRC.update(src="", cid="", thread=None)
        PADPI.update(msg=keep_msg[0], msg_err=keep_msg[1])


SELFTEST_EXTRA.append(("PS5 from the browser and the Pi window – keys, one source, takeover, rest after 500 ms (639zzzzzzzzxq)", ps5src_selftest))
'''
zd_exec(PS5SRC_PY, "639zzzzzzzzxq_ps5_quellen.py")
