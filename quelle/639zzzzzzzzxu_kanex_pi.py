#@ MoveEye – Teil 639zzzzzzzzxu: «Kanex steuert MoveEye» am Pi – andere Controller erkennen, koppeln und anlernen, die neue Belegung (639zzzzzzzzxs) mit Rad, Belegungsbild und Menü-Bedienung im Pi-Fenster. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: hardware, fenster, web, programm
#@ Einstieg: _kxp_event() / _kxp_tick() / _kxp_raw() … (PADPI_…_HOOKS aus 639zzzzzzzzx), kxp_is_pad(), kxp_new(), kxp_learn_…(), kxp_wheel_do(),
#@    KxpUI (Pi-Fenster, gestartet über TK_STYLE_HOOKS), kxp_blocked() / kxp_guarded() (Sperre für Schutz, Alarm, Sirene)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/kanex_pi_test.py, werkzeuge/controller_pi_test.py, kxp_selftest
#@ Entscheide: neue Belegung für alle Controller ausser PS5 / PS4, dort wählbar; der Controller schaltet den Schutz nie, auch nicht im Menü
#@    (Besitzer 31.12.2026, freigegeben, Nr. moveeye-14); Not-Aus der Servos mit Menu + B zusammen 1 s, lösen nie mit dem Controller (Nr. moveeye-15)
# ----------------------------------------------------------------------------
# * Erkennen: nach den Fähigkeiten in /sys/class/input/eventN/device (Tasten ab BTN_GAMEPAD und ABS_X / ABS_Y) oder der bekannten Kennung
#   0ec2:1140 (Kanex GoPlay Sidekick) – nie nach dem Namen allein. Tastatur, Maus, SpaceMouse, Touch, Bewegungssensor: nie.
# * Übersetzen: PADPI_RAW_HOOKS macht aus den Ereignissen eines fremden Controllers die Codes von hid-playstation; alles dahinter (alte und
#   neue Belegung, Spiele im Simulator, «An PS5») merkt keinen Unterschied. PS5 / PS4: unverändert.
# * Anlernen je Kennung in CFG["padpi_learn"]; die Ruhelage der Achsen wird zuerst gemessen. CFG["padpi_map"] fasst dieser Teil nie an.
# * Fenster: der Lese-Faden fasst Tk nie an. Er schreibt nach KXP / KXP["ui"] (Warteschlange), KxpUI schaut im Fenster-Faden mit after() nach.
# * Schutz: kommt in keiner Aktion vor. Im Menü dreifach: Knöpfe werden übersprungen (kxp_blocked), beim Auslösen nochmals geprüft, und während des
#   Auslösens bricht kxp_guarded() jeden Aufruf ab, der Schutz, Alarm oder Sirene ändert – nur im Fenster-Faden, ohne eine Hülle um den Schutz.
# ----------------------------------------------------------------------------
KXP_DEF = {"padpi_new_ps": False, "padpi_new_other": True, "padpi_learn": {}}
for _k, _v in KXP_DEF.items():
    CFG.setdefault(_k, dict(_v) if isinstance(_v, dict) else _v); DEFAULTS.setdefault(_k, dict(_v) if isinstance(_v, dict) else _v)
    FACTORY_CFG.setdefault(_k, dict(_v) if isinstance(_v, dict) else _v)
USER_SETTINGS_DENY.update(KXP_DEF); APPKEY_DENY_KEYS.update(KXP_DEF); LOCK_DENY_KEYS.update(KXP_DEF)

KXP_PY = r'''
import copy as _kxcopy
import queue as _kxq
import types

KXP_IDS = {"0ec2:1140": "Kanex GoPlay Sidekick"}
KXP_VCODE = {v: k for k, v in PADPI_KEYS.items()}         # button name -> code of hid-playstation
KXP_VABS = {"lx": ABS_X, "ly": ABS_Y, "rx": ABS_RX, "ry": ABS_RY, "l2": ABS_Z, "r2": ABS_RZ}
KXP_RAWKEY = {0x130: "a", 0x131: "b", 0x133: "x", 0x134: "y", 0x136: "l1", 0x137: "r1", 0x138: "l2", 0x139: "r2", 0x13a: "select", 0x13b: "start",
              0x13c: "ps", 0x13d: "l3", 0x13e: "r3", 0x220: "up", 0x221: "down", 0x222: "left", 0x223: "right",
              139: "start", 127: "start"}                  # the order of Linux for all others (X = 0x133); KEY_MENU / KEY_COMPOSE = Menu
KXP_TRIG_ON, KXP_TRIG_OFF = 0.5, 0.35                     # an analog trigger as a button
KXP_LEARN_MAX = 12                                       # so many controllers are remembered
KXP_LEARN_REST = 1.0                                     # seconds without a movement = the rest position is known
KXP_LEARN_IDLE = 120.0                                   # nobody presses anything: stop
KXP_STEPS = (("rest", "Let go of everything"), ("lx", "Left stick to the right"), ("ly", "Left stick up"), ("rx", "Right stick to the right"),
             ("ry", "Right stick up"), ("a", "Button A"), ("b", "Button B"), ("x", "Button X"), ("y", "Button Y"), ("l1", "Button L1"),
             ("r1", "Button R1"), ("l2", "Button L2"), ("r2", "Button R2"), ("start", "Button Menu"))
KXP = {"kind": "ps", "id": "", "keys": {}, "axes": {}, "dig": {}, "ui": _kxq.SimpleQueue(), "ui_t": 0.0, "down": {}, "wheel": False, "sel": -1,
       "lock": False, "start_t": 0.0, "long": False, "menu": False, "pic": False, "nav": "", "nav_t": 0.0, "rep_t": 0.0, "scroll": 0.0, "learn": None,
       "learn_msg": "", "steer": 0.0, "chord": False, "es_t": 0.0}
KXP_LOCK = threading.Lock()
_HX_KXP = {
    "Game controller taught: {0} buttons / sticks": ("Game-Controller angelernt: {0} Tasten / Sticks", "Manette apprise : {0} touches / sticks", "Controller appreso: {0} tasti / stick", "Controller emprendì: {0} tastas / sticks"),
    "Game controller: not allowed in the menu (protection)": ("Game-Controller: im Menü nicht erlaubt (Schutz)", "Manette : non autorisé dans le menu (protection)", "Controller: non consentito nel menu (protezione)", "Controller: betg lubì en il menu (protecziun)"),
    "Window: game controller: {0}": ("Fenster: Game-Controller: {0}", "Fenêtre : manette : {0}", "Finestra: controller: {0}", "Fanestra: controller: {0}"),
    "Buttons of the new mapping": ("Neue Belegung", "Nouvelle attribution", "Nuova assegnazione", "Nova attribuziun"),
    "New mapping (wheel and menu) for other controllers": ("Neue Belegung (Rad und Menü) für andere Controller",
        "Nouvelle attribution (roue et menu) pour les autres manettes", "Nuova assegnazione (ruota e menu) per altri controller",
        "Nova attribuziun (roda e menu) per auters controllers"),
    "New mapping (wheel and menu) for the PS5 controller": ("Neue Belegung (Rad und Menü) für den PS5-Controller",
        "Nouvelle attribution (roue et menu) pour la manette PS5", "Nuova assegnazione (ruota e menu) per il controller PS5",
        "Nova attribuziun (roda e menu) per il controller PS5"),
    "kxp-old": ("Die Tabelle «Belegung» gilt nur, wo die neue Belegung aus ist.", "Le tableau « Attribution des touches » ne vaut que là où la nouvelle attribution est désactivée.",
                "La tabella «Assegnazione dei tasti» vale solo dove la nuova assegnazione è spenta.", "La tabella «Attribuziun da las tastas» vala mo là nua che la nova attribuziun è deactivada."),
    "kxp-pair": ("Andere Controller (z. B. Kanex): einschalten und in den Koppel-Modus bringen, dann «Controller koppeln» drücken.",
                 "Autres manettes (p. ex. Kanex) : allume-la et mets-la en mode de couplage, puis appuie sur « Coupler la manette ».",
                 "Altri controller (p. es. Kanex): accendilo e mettilo in modalità di accoppiamento, poi premi «Accoppiare il controller».",
                 "Auters controllers (p.ex. Kanex): al envida e metta en il modus da colliar, lura smatga «Colliar il controller»."),
    "Teach the controller": ("Controller anlernen", "Apprendre la manette", "Istruire il controller", "Emprender il controller"),
    "kxp-learn": ("Nur nötig, wenn eine Taste nicht stimmt: jede Taste einmal drücken, dauert rund 1 Minute.",
                  "Seulement si une touche ne va pas : appuie une fois sur chaque touche, environ 1 minute.",
                  "Solo se un tasto non va: premi ogni tasto una volta, circa 1 minuto.",
                  "Mo sch’ina tasta na constat betg: smatga mintga tasta ina giada, var 1 minuta."),
    "Forget what was taught": ("Angelerntes löschen", "Effacer l’apprentissage", "Cancellare quanto appreso", "Stizzar l’emprendì"),
    "Skip": ("Überspringen", "Passer", "Saltare", "Surseglir"),
    "Cancel": ("Abbrechen", "Annuler", "Annullare", "Interrumper"),
    "Let go of everything": ("Alles loslassen", "Relâche tout", "Lascia tutto", "Lascha dar tut"),
    "Left stick to the right": ("Linken Stick nach rechts", "Stick gauche vers la droite", "Stick sinistro a destra", "Stick sanester a dretga"),
    "Left stick up": ("Linken Stick nach oben", "Stick gauche vers le haut", "Stick sinistro in alto", "Stick sanester ensi"),
    "Right stick to the right": ("Rechten Stick nach rechts", "Stick droit vers la droite", "Stick destro a destra", "Stick dretg a dretga"),
    "Right stick up": ("Rechten Stick nach oben", "Stick droit vers le haut", "Stick destro in alto", "Stick dretg ensi"),
    "Button A": ("Taste A", "Touche A", "Tasto A", "Tasta A"), "Button B": ("Taste B", "Touche B", "Tasto B", "Tasta B"),
    "Button X": ("Taste X", "Touche X", "Tasto X", "Tasta X"), "Button Y": ("Taste Y", "Touche Y", "Tasto Y", "Tasta Y"),
    "Button L1": ("Taste L1", "Touche L1", "Tasto L1", "Tasta L1"), "Button R1": ("Taste R1", "Touche R1", "Tasto R1", "Tasta R1"),
    "Button L2": ("Taste L2", "Touche L2", "Tasto L2", "Tasta L2"), "Button R2": ("Taste R2", "Touche R2", "Tasto R2", "Tasta R2"),
    "Button Menu": ("Taste Menu", "Touche Menu", "Tasto Menu", "Tasta Menu"),
    "This one is already taken – press another one.": ("Diese ist schon vergeben – drücke eine andere.", "Celle-ci est déjà prise – appuies-en une autre.",
        "Questo è già assegnato – premine un altro.", "Questa è gia occupada – smatga in’autra."),
    "Taught and saved": ("Angelernt und gespeichert", "Appris et enregistré", "Appreso e salvato", "Emprendì e memorisà"),
    "Nothing taught": ("Nichts angelernt", "Rien appris", "Niente appreso", "Nagut emprendì"),
    "The PS5 controller needs no teaching.": ("Der PS5-Controller braucht kein Anlernen.", "La manette PS5 n’a pas besoin d’apprentissage.",
        "Il controller PS5 non ha bisogno di istruzione.", "Il controller PS5 na dovra nagin emprender."),
    "No controller connected": ("Kein Controller verbunden", "Aucune manette connectée", "Nessun controller connesso", "Nagin controller collià"),
    "only on the phone or in the browser": ("nur am Handy oder im Browser", "seulement sur le téléphone ou dans le navigateur",
        "solo sul telefono o nel browser", "mo sin il telefonin u en il navigatur"),
    "no lamp set up": ("keine Lampe eingerichtet", "aucune lampe configurée", "nessuna lampada configurata", "nagina lampa endrizzada"),
    "no head that turns": ("kein Schwenkkopf", "pas de tête orientable", "nessuna testa orientabile", "nagin chau che sa volva"),
    "no thermal camera": ("keine Wärmebildkamera", "pas de caméra thermique", "nessuna termocamera", "nagina camera termica"),
    "no station or no loudspeaker": ("kein Sender oder kein Lautsprecher", "pas de station ou pas de haut-parleur", "nessuna stazione o nessun altoparlante",
                                     "nagin emettur u nagin autpledader"),
    "Not with the controller: protection, alarm and siren": ("Nicht mit dem Controller: Schutz, Alarm und Sirene", "Pas avec la manette : protection, alarme et sirène",
        "Non con il controller: protezione, allarme e sirena", "Betg cun il controller: protecziun, alarm e sirena"),
    "Release only on the screen": ("Lösen nur am Bildschirm", "Débloquer seulement à l’écran", "Sbloccare solo sullo schermo", "Schliar mo al visur"),
    "Answer this question on the screen": ("Diese Frage am Bildschirm beantworten", "Réponds à cette question à l’écran", "Rispondi a questa domanda sullo schermo",
                                           "Respunda a questa dumonda al visur"),
    "Let go: nothing": ("Loslassen: nichts", "Relâcher : rien", "Lasciare: niente", "Laschar dar: nagut"),
}
hx_register(_HX_KXP)
_KXP_EN = {"kxp-old": "The table «Button mapping» only counts where the new mapping is off.",
           "kxp-pair": "Other controllers (e.g. Kanex): switch it on and into pairing mode, then press «Pair controller».",
           "kxp-learn": "Only needed when a button is wrong: press every button once, takes about 1 minute."}


def _kxp_t(k, L=None):
    L = norm_lang(L or CFG.get("lang"))
    return _KXP_EN.get(k, k) if L == "en" else tr(k, L)


# ---- which device is a controller -----------------------------------------------------------------------------------------------------------
def _kxp_read(*p):
    try:
        with open(os.path.join(*p), encoding="utf-8", errors="replace") as f:
            return f.read().strip()
    except OSError:
        return ""


def kxp_bits(text, word=None):
    """«capabilities/…» of /sys (hex words, the highest first) -> a number with these bits"""
    word = word or _pct.sizeof(_pct.c_long) * 8
    n = 0
    try:
        for w in str(text or "").split():
            n = (n << word) | int(w, 16)
    except ValueError:
        return 0
    return n


def kxp_caps(sysd):
    c = lambda n: kxp_bits(_kxp_read(sysd, "capabilities", n))
    vid, pid = _kxp_read(sysd, "id", "vendor").lower(), _kxp_read(sysd, "id", "product").lower()
    return {"key": c("key"), "abs": c("abs"), "rel": c("rel"), "prop": kxp_bits(_kxp_read(sysd, "properties")), "id": vid + ":" + pid if vid and pid else ""}


def kxp_is_pad(name, sysd):
    """PADPI_DEV_HOOKS: a game controller by what it can do (never by its name alone)"""
    low, c = str(name or "").lower(), kxp_caps(sysd)
    has = lambda n, *bits: all(n >> b & 1 for b in bits)
    if any(w in low for w in ("motion sensor", "touchpad", "touchscreen", "keyboard", "mouse", "spacemouse", "spacenavigator", "spacepilot", "3dconnexion")):
        return False
    if c["id"].startswith("256d:") or c["id"].startswith("046d:c62"):
        return False                                       # 3Dconnexion
    if c["prop"] & 0b1000111 or has(c["abs"], 0x35) or c["key"] >> 0x140 & 0xffff:
        return False                                       # pointer / touch / buttonpad / acceleration sensor, fingers, pens
    if has(c["key"], 0x110) or c["rel"] & 0b11 or all(has(c["key"], k) for k in range(16, 26)):
        return False                                       # a mouse, or the letters of a keyboard
    if not has(c["abs"], ABS_X, ABS_Y):
        return False
    if c["id"] in KXP_IDS:
        return bool(c["key"] >> 0x120 & 0xffffffff)
    n = bin(c["key"] >> 0x130 & 0x7fff).count("1")
    return has(c["key"], 0x130) and n >= 4


def _kxp_open(name, sysd):
    """PADPI_OPEN_HOOKS: PS5 / PS4 stays as it is; all others get a table raw code -> button / stick"""
    c = kxp_caps(sysd)
    vid = c["id"][:4]
    ps = vid == "054c" if vid else padpi_is_pad(name)
    KXP.update(kind="ps" if ps else "other", id=c["id"], dig={}, learn=None, learn_msg="")
    _kxp_quiet()
    if not ps:
        PADPI["raw_abs"] = _kxp_ranges(c["abs"])
        _kxp_table()


def _kxp_ranges(bits):
    """{axis: (low, high, value now)} of the open device"""
    out = {}
    for code in range(0x00, 0x18):
        if not bits >> code & 1:
            continue
        try:
            buf = bytearray(24)
            _pfc.ioctl(PADPI["fd"], _padpi_eviocgabs(code), buf, True)
            v, lo, hi, _f, _fl, _r = _pst.unpack("6i", bytes(buf))
            if hi > lo:
                out[code] = (lo, hi, v)
        except (OSError, AttributeError, TypeError):
            out[code] = (0, 255, 128)
    return out


def _kxp_table():
    """keys {raw code: button} and axes {raw code: [role, rest, reach, sign]} – taught ones first, else what Linux drivers usually give"""
    A = PADPI.get("raw_abs") or {}
    PADPI["abs"] = {ABS_X: (-1000, 1000), ABS_Y: (-1000, 1000), ABS_RX: (-1000, 1000), ABS_RY: (-1000, 1000), ABS_Z: (0, 1000), ABS_RZ: (0, 1000)}
    keys, axes = dict(KXP_RAWKEY), {}

    def stick(code, role):
        lo, hi, v = A[code]
        mid = (lo + hi) / 2.0
        if abs(v - mid) > 0.3 * (hi - lo) / 2.0:             # held while connecting, or no report yet: the middle
            v = mid
        axes[code] = [role, float(v), (hi - lo) / 2.0, 1]

    def trig(code, role):
        lo, hi, _v = A[code]
        axes[code] = [role, float(lo), float(hi - lo), 1]
    for code, role in ((ABS_X, "lx"), (ABS_Y, "ly")):
        if code in A:
            stick(code, role)
    if ABS_RX in A and ABS_RY in A:
        pairs, trigs = ((ABS_RX, "rx"), (ABS_RY, "ry")), ((ABS_Z, "l2"), (ABS_RZ, "r2"))
    else:                                                  # HID controllers without RX / RY: the right stick is Z / RZ, the triggers brake / gas
        pairs, trigs = ((ABS_Z, "rx"), (ABS_RZ, "ry")), ((0x0a, "l2"), (0x09, "r2"))
    for code, role in pairs:
        if code in A:
            stick(code, role)
    for code, role in trigs:
        if code in A:
            trig(code, role)
    L = (CFG.get("padpi_learn") or {}).get(KXP["id"]) if KXP["id"] else None
    if isinstance(L, dict):                                # taught: these win, the rest stays
        for k, b in (L.get("k") or {}).items():
            keys = {c: x for c, x in keys.items() if x != b}
            keys[int(k)] = b
        for k, x in (L.get("x") or {}).items():
            axes = {c: y for c, y in axes.items() if y[0] != x[0]}
            axes[int(k)] = [str(x[0]), float(x[1]), float(x[2]) or 1.0, -1 if x[3] < 0 else 1]
    KXP.update(keys=keys, axes=axes, dig={})


def _kxp_dig(b, src, on):
    """one button may come as a key and as an analog trigger: one press, one release -> events"""
    S = KXP["dig"].setdefault(b, set())
    was = bool(S)
    (S.add if on else S.discard)(src)
    return [(EV_KEY, KXP_VCODE[b], int(on))] if bool(S) != was else []


def _kxp_raw(et, code, val):
    """PADPI_RAW_HOOKS: the events of another controller in the codes of hid-playstation (None = as they are)"""
    if KXP["learn"] is not None:
        _kxp_learn_feed(et, code, val, time.time())
        return []
    if KXP["kind"] == "ps":
        return None
    if et == EV_KEY:
        b = KXP["keys"].get(code)
        if KXP["id"] in KXP_IDS and code >= 0x120 and (b in (None, "select", "ps")):
            b = "start"                                    # the Kanex has no Select / Home: a button without a known code there is Menu
        return _kxp_dig(b, "k%d" % code, val == 1) if b and val in (0, 1) else []
    if et == EV_ABS:
        if code in (ABS_HAT0X, ABS_HAT0Y) and code not in KXP["axes"]:
            return [(et, code, val)]
        x = KXP["axes"].get(code)
        if not x:
            return []
        role, rest, reach, sign = x
        n = max(-1.0, min(1.0, (val - rest) / reach * sign))
        if role in ("l2", "r2"):
            n = max(0.0, n)
            on = n > (KXP_TRIG_OFF if "a" in KXP["dig"].get(role, ()) else KXP_TRIG_ON)
            return [(EV_ABS, KXP_VABS[role], int(round(n * 1000)))] + _kxp_dig(role, "a", on)
        if role in KXP_VABS:
            return [(EV_ABS, KXP_VABS[role], int(round(n * 1000)))]
        return _kxp_dig(role, "x%d" % code, n > 0.5)          # a button that comes as an axis (taught)
    return [(et, code, val)]


# ---- teaching: every button once --------------------------------------------------------------------------------------------------------
def kxp_learn_start():
    if PADPI.get("fd") is None:
        return False, "No controller connected"
    if KXP["kind"] == "ps":
        return False, "The PS5 controller needs no teaching."
    A = PADPI.get("raw_abs") or {}
    now = time.time()
    _kxp_quiet()
    _kxp_stop_head()
    KXP["learn_msg"] = ""
    KXP["learn"] = {"i": 0, "t": now, "last": now, "val": {c: float(x[2]) for c, x in A.items()}, "rest": {}, "held": set(), "got": None, "k": {}, "x": {}, "msg": ""}
    return True, ""


def _kxp_learn_next(s):
    s.update(i=s["i"] + 1, got=None, t=time.time())
    if s["i"] >= len(KXP_STEPS):
        kxp_learn_end(True)


def kxp_learn_skip():
    s = KXP["learn"]
    if s is None:
        return False, "invalid value"
    with KXP_LOCK:
        if KXP_STEPS[s["i"]][0] == "rest":
            s["rest"] = dict(s["val"])
        s["msg"] = ""
        _kxp_learn_next(s)
    return True, ""


def kxp_learn_end(save):
    """save = keep what was taught (per vendor:product); else as before"""
    s, KXP["learn"] = KXP["learn"], None
    if s is None:
        return True, ""
    n = len(s["k"]) + len(s["x"])
    if save and n and KXP["id"]:
        D = {k: v for k, v in (CFG.get("padpi_learn") or {}).items() if k != KXP["id"]}
        while len(D) >= KXP_LEARN_MAX:
            D.pop(next(iter(D)))
        D[KXP["id"]] = {"k": {str(c): b for c, b in s["k"].items()}, "x": {str(c): x for c, x in s["x"].items()}}
        CFG["padpi_learn"] = D
        save_settings()
        log_event("sys", "Game controller taught: %d buttons / sticks" % n)
    KXP["learn_msg"] = "Taught and saved" if save and n and KXP["id"] else "Nothing taught" if save else ""
    _kxp_table()
    return True, ""


def kxp_learn_reset():
    D = dict(CFG.get("padpi_learn") or {})
    if KXP["learn"] is not None:
        kxp_learn_end(False)
    if KXP["id"] in D:
        D.pop(KXP["id"])
        CFG["padpi_learn"] = D
        save_settings()
        if PADPI.get("fd") is not None and KXP["kind"] != "ps":
            _kxp_table()
    KXP["learn_msg"] = ""
    return True, ""


def _kxp_dev(s, code):
    """how far an axis is from its rest, as a part of its reach (-1 … 1)"""
    lo, hi, _v = (PADPI.get("raw_abs") or {}).get(code, (0, 255, 128))
    return (s["val"].get(code, 0.0) - s["rest"].get(code, (lo + hi) / 2.0)) / max(1.0, (hi - lo) / 2.0)


def _kxp_learn_feed(et, code, val, now):
    s = KXP["learn"]
    if s is None or et not in (EV_KEY, EV_ABS):
        return
    with KXP_LOCK:
        if et == EV_ABS:
            lo, hi, _v = (PADPI.get("raw_abs") or {}).get(code, (0, 255, 128))
            if abs(val - s["val"].get(code, val)) > 0.04 * (hi - lo):
                s["last"] = now
            s["val"][code] = float(val)
        else:
            s["last"] = now
            (s["held"].discard if val == 0 else s["held"].add)(code)
        step = KXP_STEPS[s["i"]][0]
        if step == "rest":
            return                                         # _kxp_learn_tick: quiet for a second
        stick = step in ("lx", "ly", "rx", "ry")
        if s["got"] is None:                                 # wait for the press / the full way of the stick
            got = None
            if et == EV_KEY and val == 1 and not stick:
                got = {"k": code}
            elif et == EV_ABS and abs(_kxp_dev(s, code)) > 0.6:
                got = {"x": code, "d": _kxp_dev(s, code)}
            if got is None:
                return
            if got.get("k") in s["k"] or got.get("x") in s["x"]:
                s["msg"] = "This one is already taken – press another one."
                return
            s.update(got=got, msg="")
        elif et == EV_ABS:                                   # the same button may come as a key and as an axis (triggers); the longest way counts
            d = _kxp_dev(s, code)
            g = s["got"]
            if code not in s["x"] and (g.get("x") == code or "x" not in g and step in ("l2", "r2")) and abs(d) > max(0.6, abs(g.get("d", 0.0))):
                g.update(x=code, d=d)
        g = s["got"]
        if s["held"] or ("x" in g and abs(_kxp_dev(s, g["x"])) > 0.25):
            return                                         # not let go yet
        if "k" in g:
            s["k"][g["k"]] = step
        if "x" in g:
            lo, hi, _v = (PADPI.get("raw_abs") or {}).get(g["x"], (0, 255, 128))
            rest, sign = s["rest"].get(g["x"], (lo + hi) / 2.0), 1 if g["d"] > 0 else -1
            if step in ("ly", "ry"):
                sign = -sign                               # taught upwards, evdev counts downwards
            reach = (hi - lo) / 2.0 if stick else max(1.0, (hi - rest) if g["d"] > 0 else (rest - lo))
            s["x"][g["x"]] = [step, rest, max(1.0, reach), sign]
        _kxp_learn_next(s)


def _kxp_learn_tick(now):
    s = KXP["learn"]
    if s is None:
        return
    if now - s["last"] > KXP_LEARN_IDLE and now - s["t"] > KXP_LEARN_IDLE:
        kxp_learn_end(False)
    elif KXP_STEPS[s["i"]][0] == "rest" and not s["held"] and now - max(s["last"], s["t"]) >= KXP_LEARN_REST:
        with KXP_LOCK:
            s["rest"] = dict(s["val"])
            _kxp_learn_next(s)


# ---- the new mapping: buttons, sticks, wheel, menu -----------------------------------------------------------------------------------------
def kxp_new():
    """does the new mapping count for the connected controller?"""
    return bool(CFG.get("padpi_new_ps", False) if KXP["kind"] == "ps" else CFG.get("padpi_new_other", True))


def _kxp_taken():
    """a game in the simulator or the PS5 has the controller"""
    return PS5PAD["on"] or bool(PS5SRC["src"]) or simplay_active()


def _kxp_quiet():
    """nothing held, wheel and menu closed"""
    KXP.update(down={}, wheel=False, sel=-1, lock=False, start_t=0.0, long=False, menu=False, nav="", rep_t=0.0, scroll=0.0, chord=False, es_t=0.0)


def _kxp_stop_head():
    if PADPI["stick_on"]:
        PADPI["stick_on"] = False
        stick_camera(0.0, 0.0, 30.0, PADPI_WHO)


def kxp_ui():
    """is there a window that answers?"""
    return time.time() - KXP["ui_t"] < 2.0


def _kxp_say(*cmd):
    if kxp_ui():
        KXP["ui"].put(cmd)


def _kxp_dir(cx, cy, dead):
    x, y = PADPI["axes"].get(cx, 0.0), -PADPI["axes"].get(cy, 0.0)
    m = math.hypot(x, y)
    if m <= dead:
        return 0.0, 0.0, 0.0
    k = min(1.0, (m - dead) / (1.0 - dead)) / m
    return x * k, y * k, m


def kxp_field(x, y):
    """the field of the wheel in this direction (0 on top, clockwise) – x right +, y up +; -1 = none"""
    if math.hypot(x, y) < KNX_T["wheel_dead"]:
        return -1
    n = len(KNX_WHEEL)
    return int(round(math.atan2(x, y) / (2 * math.pi / n))) % n


def kxp_avail(k):
    """(possible now, why not) of a field of the wheel"""
    if k in ("light", "ir"):
        return bool(CFG.get("light_white_out" if k == "light" else "light_ir_out") or CFG.get("sim_on")), "no lamp set up"
    if k == "thermal":
        return bool(CFG.get("thermal_source")), "no thermal camera"
    if k == "patrol":
        return bool(live_has_head()), "no head that turns"
    if k == "radio":
        return bool(out_selected() and radio_list()) if "radio_list" in globals() else False, "no station or no loudspeaker"
    if k == "listen":
        return False, "only on the phone or in the browser"
    return True, ""


def kxp_is_on(k):
    if k in ("light", "ir"):
        return bool((STATE.get("lights") or {}).get("white" if k == "light" else "ir"))
    if k == "nv":
        return bool(STATE.get("nightvision"))
    if k == "radio":
        return bool("RADIO" in globals() and RADIO.get("want"))
    return bool(CFG.get({"thermal": "thermal_on", "marks": "show_objects", "patrol": "patrol"}.get(k, "")))


def kxp_wheel_do(k):
    """one field of the wheel -> True when something was done (never the protection: only these eight)"""
    ok, why = kxp_avail(k)
    if not ok:
        _kxp_say("toast", next(n for x, _i, n in KNX_WHEEL if x == k), why)
        return False
    on = None
    if k in ("light", "ir"):
        ok, kind = padpi_do(k)
        on = kind == "on"
    elif k == "nv":
        on = bool(nightvision_tile(set_cfg))
    elif k in ("thermal", "marks"):
        key = "thermal_on" if k == "thermal" else "show_objects"
        on = not CFG.get(key)
        ok, _e = set_cfg(key, on)
    elif k == "patrol":
        on = bool(quick_patrol("controller")[0])
    elif k == "radio":
        on = not RADIO["want"]
        code, ans = radio_do({"action": "toggle"}, "controller")
        ok = code == 200
        if not ok:
            _kxp_say("toast", "Radio", str(ans.get("error") or ""))
    if ok:
        padpi_rumble("on" if on else "off")
    return bool(ok)


def _kxp_do(name, a, *arg):
    try:
        ok, kind = padpi_do(a, *arg)
    except Exception as e:
        log_event("sys", ("Game controller: %s: %s" % (a, e))[:160])
        return ""
    if ok and kind:
        padpi_rumble(kind)
    return name


def _kxp_btn(b, down, now):
    K = KXP
    m_, b_ = KNX_ESTOP[0], KNX_ESTOP[1]                        # Menu + B = emergency stop of the servos (after KNX_T["estop"], _kxp_tick)
    if not down:
        K["down"].pop(b, None)
        if b in (m_, b_):
            K["es_t"] = 0.0
            if b == m_ and K["chord"]:                      # B was in it: Menu alone does nothing any more (no menu, no picture)
                K.update(chord=False, start_t=0.0)
                return ""
        if b == "l1" and K["wheel"]:
            sel, K["sel"] = K["sel"], -1
            K.update(wheel=False, lock=True)               # the stick is still out: the head waits until it is let go
            if sel >= 0:
                kxp_wheel_do(KNX_WHEEL[sel][0])
                return KNX_WHEEL[sel][0]
        elif b == "start" and K["start_t"]:
            K["start_t"] = 0.0
            if not K["long"] and kxp_ui():
                K.update(menu=not K["menu"], nav="", scroll=0.0, lock=True)
                return "menu"
        return ""
    K["down"][b] = now
    PADPI["last"] = b
    if b in (m_, b_) and m_ in K["down"] and b_ in K["down"] and "ps" not in PS5PAD["down"]:      # while Menu is held B does nothing else
        K.update(chord=True, es_t=now, start_t=0.0)
        return ""
    if b == "start":
        if "ps" not in PS5PAD["down"]:                      # PS + Options = «An PS5»
            K.update(start_t=now, long=False)
        return ""
    if K["menu"]:
        cmd = {"a": ("press",), "b": ("back",), "l2": ("tab", -1), "r2": ("tab", 1), "up": ("move", "up"), "down": ("move", "down"),
               "left": ("move", "left"), "right": ("move", "right")}.get(b)
        if cmd:
            _kxp_say(*cmd)
            return "menu:" + cmd[0]
        return ""
    if b == "l1":
        K.update(wheel=True, sel=-1)
        _kxp_stop_head()
        return "wheel"
    if K["wheel"]:
        return ""
    if b in ("a", "b", "x", "y"):
        a = {"a": "photo", "b": "center", "x": "follow", "y": "video"}[b]
        return _kxp_do(a, a)
    if b == "r1":
        _kxp_say("view")
        return "view"
    if b in ("l2", "r2"):
        K["rep_t"] = now + KNX_T["rep0"]
        _kxp_say("zoom", 1 if b == "r2" else -1)
        return "zoom_in" if b == "r2" else "zoom_out"
    return ""


def _kxp_event(et, code, value):
    """PADPI_EVENT_HOOKS (the last one: games and the PS5 come first)"""
    if not kxp_new():
        return None
    if et == EV_KEY and code in PADPI_KEYS:
        return _kxp_btn(PADPI_KEYS[code], value == 1, time.time()) if value in (0, 1) else ""
    if et == EV_ABS and code in (ABS_HAT0X, ABS_HAT0Y):       # ✚ only chooses in the menu (the Kanex has none that is sure)
        ax = "x" if code == ABS_HAT0X else "y"
        old, PADPI["hat"][ax] = PADPI["hat"][ax], int(value)
        neg, pos = ("left", "right") if ax == "x" else ("up", "down")
        if old and not value:
            for b in (neg, pos):
                _kxp_btn(b, False, time.time())
        elif value and value != old:
            return _kxp_btn(neg if value < 0 else pos, True, time.time())
        return ""
    return None                                            # the sticks: padpi_event keeps them


def _kxp_tick(now):
    """PADPI_TICK_HOOKS: the sticks of the new mapping, the wheel, the menu; True = the old one does nothing"""
    K = KXP
    if K["learn"] is not None:
        _kxp_learn_tick(now)
        return True
    if not kxp_new() or _kxp_taken():
        if K["wheel"] or K["menu"] or K["down"] or K["start_t"]:
            _kxp_quiet()
        return False
    if K["menu"] and now - K["ui_t"] > 10.0:
        K["menu"] = False                                  # the window is gone: the stick turns the head again
    if K["es_t"] and now - K["es_t"] >= KNX_T["estop"]:       # also with an open menu or wheel, also without a window
        K["es_t"] = 0.0
        _kxp_stop_head()
        servo_estop(PADPI_WHO)       # only this way round: releasing is never possible here
        padpi_rumble("off")
        _kxp_say("toast", "Emergency stop", "Release only on the screen")
    x, y, m = _kxp_dir(ABS_X, ABS_Y, KNX_T["dead"])
    if K["start_t"] and not K["long"] and now - K["start_t"] >= KNX_T["long"]:
        K["long"] = True
        if kxp_ui():
            K["pic"] = not K["pic"]
            padpi_rumble("tap")
    if K["lock"] and not m:
        K["lock"] = False
    if K["wheel"]:
        f = kxp_field(PADPI["axes"].get(ABS_X, 0.0), -PADPI["axes"].get(ABS_Y, 0.0))
        if f != K["sel"]:
            K["sel"] = f
        return True
    if K["menu"]:
        _kxp_stop_head()
        d = "" if m < 0.5 or K["lock"] else (("right" if x > 0 else "left") if abs(x) > abs(y) else ("up" if y > 0 else "down"))
        if d and (d != K["nav"] or now >= K["nav_t"]):
            K["nav_t"] = now + (KNX_T["rep0"] if d != K["nav"] else KNX_T["rep"])
            _kxp_say("move", d)
        K["nav"] = d
        K["scroll"] = -_kxp_dir(ABS_RX, ABS_RY, KNX_T["dead"])[1]
        return True
    sp = float(CFG.get("padpi_speed") or 40.0)
    if m and not K["lock"]:
        stick_camera(x, y, sp, PADPI_WHO)
        PADPI["stick_on"] = True
        K["steer"] = now
    else:
        fx, fy, fm = _kxp_dir(ABS_RX, ABS_RY, KNX_T["dead"])
        if fm and simplay_mode(now) == "view" and MOVER["avail"]:
            fm = 0.0                                       # in the simulator's view this stick drives the mover (639zzzzzzzzxr)
        if fm:
            stick_camera(fx, fy, sp * KNX_T["fine"], PADPI_WHO)
            PADPI["stick_on"] = True
            K["steer"] = now
        else:
            _kxp_stop_head()
    z = 1 if "r2" in K["down"] else -1 if "l2" in K["down"] else 0
    if z and now >= K["rep_t"]:
        K["rep_t"] = now + KNX_T["rep"]
        _kxp_say("zoom", z)
    return True


def _kxp_wait(moving):
    """PADPI_WAIT_HOOKS"""
    K = KXP
    if K["learn"] is not None:
        return 0.2
    if K["wheel"] or K["start_t"] or K["menu"] or K["es_t"]:
        return 0.05
    if K["lock"] or "l2" in K["down"] or "r2" in K["down"]:
        return 0.08
    return None


def _kxp_close(why):
    KXP.update(learn=None, dig={}, pic=False)
    _kxp_quiet()


# ---- Bluetooth: controllers of other makers -------------------------------------------------------------------------------------------------
def kxp_bt_kind(info):
    """the text of «bluetoothctl info» -> True / False (it says what it is) or None (it does not say)"""
    said = None
    for line in str(info or "").splitlines():
        k, _s, v = line.strip().partition(":")
        v = v.strip().split(" ")[0]
        if k == "Icon":
            if v == "input-gaming":
                return True
            said = False
        elif k in ("Class", "Appearance"):
            try:
                n = int(v, 16)
            except ValueError:
                continue                                   # quiet: no number, the other lines decide
            if k == "Class" and n >> 8 & 0x1f == 5 and n >> 2 & 0xf in (1, 2) or k == "Appearance" and n in (0x3c3, 0x3c4):
                return True
            if n:
                said = False
    return said


def _kxp_bt(d):
    """PADPI_BT_HOOKS"""
    if d.get("audio"):
        return False
    k = kxp_bt_kind(d.get("what"))                          # bt_info (250) keeps Icon / Class / Appearance
    if k is not None:
        return k
    return bool(re.search(r"kanex|goplay|game ?pad|joystick|8bitdo|xbox|pro controller|game ?controller", str(d.get("name") or ""), re.I))


# ---- the page and the card of the window: state, actions ----------------------------------------------------------------------------------------
def kxp_view(L=None):
    t = lambda k: _kxp_t(k, L)
    s = KXP["learn"]
    con = PADPI.get("fd") is not None
    st = {"new_other": bool(CFG.get("padpi_new_other", True)), "new_ps": bool(CFG.get("padpi_new_ps", False)), "other": con and KXP["kind"] != "ps",
          "active": con and kxp_new(), "taught": bool(KXP["id"] and KXP["id"] in (CFG.get("padpi_learn") or {})), "learn": None,
          "msg": t(KXP["learn_msg"]) if KXP["learn_msg"] else "",
          "keys": [[{"ls": "L", "rs": "R", "start": "Menu"}.get(k, k.upper()), tr(n, L)] for k, _a, n in KNX_KEYS],
          "estop": tr(KNX_ESTOP[2], L), "wheel": [tr(n, L) for _k, _i, n in KNX_WHEEL],
          "t": {k: t(k) for k in ("Buttons of the new mapping", "New mapping (wheel and menu) for other controllers",
                                   "New mapping (wheel and menu) for the PS5 controller", "kxp-old", "kxp-pair", "Teach the controller", "kxp-learn",
                                   "Forget what was taught", "Skip", "Cancel")}}
    if s is not None:
        i = min(s["i"], len(KXP_STEPS) - 1)
        st["learn"] = {"i": i + 1, "n": len(KXP_STEPS), "text": t(KXP_STEPS[i][1]), "msg": t(s["msg"]) if s["msg"] else ""}
    return st


def _kxp_state(st, L):
    """PADPI_STATE_HOOKS"""
    st["kanex"] = kxp_view(L)
    if KXP["learn"] is not None:
        st["fast"] = True
    if PADPI.get("fd") is not None and KXP["kind"] != "ps":      # no light bar there: no hint about its rights
        x = _padpi_t("No permission for the light bar (needs a rule as root) – buttons and vibration work.", L)
        st["notes"] = [n for n in st["notes"] if n != x]


def _kxp_api(d):
    """PADPI_API_HOOKS (only the administrator, 639zzzzzzzzx)"""
    a = d.get("action")
    if a in ("new_ps", "new_other"):
        CFG["padpi_" + a] = bool(d.get("on"))
        save_settings()
        return True, ""
    f = {"learn": kxp_learn_start, "learn_skip": kxp_learn_skip, "learn_stop": lambda: kxp_learn_end(False), "learn_reset": kxp_learn_reset}.get(a)
    return f() if f else None


PADPI_DEV_HOOKS.append(kxp_is_pad)
PADPI_OPEN_HOOKS.append(_kxp_open)
PADPI_RAW_HOOKS.append(_kxp_raw)
PADPI_EVENT_HOOKS.append(_kxp_event)
PADPI_TICK_HOOKS.append(_kxp_tick)
PADPI_WAIT_HOOKS.append(_kxp_wait)
PADPI_CLOSE_HOOKS.append(_kxp_close)
PADPI_BT_HOOKS.append(_kxp_bt)
PADPI_STATE_HOOKS.append(_kxp_state)
PADPI_API_HOOKS.append(_kxp_api)

KXP_JS = r"""
<script>
(function () {
  (window.padPiHooks = window.padPiHooks || []).push(function (j, BOX, act, E) {
    const k = j.kanex; if (!k) return;
    let b = BOX.querySelector(".kxp");
    const btn = (cls, tx, d) => { const x = E("button", cls, tx); x.type = "button"; x.onclick = () => act(d); return x; };
    if (!b) {
      b = E("div", "pp-box kxp");
      b.append(E("div", "mut kxp-pair"));
      [["new_other", "New mapping (wheel and menu) for other controllers"], ["new_ps", "New mapping (wheel and menu) for the PS5 controller"]].forEach(([a, lb]) => {
        const l = E("label"), c = E("input", "kxp-" + a); c.type = "checkbox"; c.onchange = () => act({action: a, on: c.checked}); l.append(c, E("span", "", k.t[lb])); b.appendChild(l); });
      const det = E("details"), ul = E("div", "kxp-keys mut"); det.append(E("summary", "", k.t["Buttons of the new mapping"]), ul); b.append(det, E("div", "mut kxp-old"));
      b.append(E("div", "kxp-lt"), E("div", "btns kxp-lb"));
      BOX.querySelector(".pp-map-t").before(b);
    }
    const q = s => b.querySelector(s);
    q(".kxp-pair").textContent = k.t["kxp-pair"]; q(".kxp-old").textContent = k.t["kxp-old"];
    q(".kxp-new_other").checked = k.new_other; q(".kxp-new_ps").checked = k.new_ps;
    q(".kxp-keys").textContent = ""; k.keys.forEach(r => q(".kxp-keys").appendChild(E("div", "", r[0] + " – " + r[1] + (r[0] === "L1" ? ": " + k.wheel.join(", ") : "")))); q(".kxp-keys").appendChild(E("div", "", k.estop));
    const L = k.learn, sig = JSON.stringify([L, k.other, k.taught, k.msg]);
    if (b.dataset.sig === sig) return; b.dataset.sig = sig;
    q(".kxp-lt").textContent = L ? "👉 " + L.i + " / " + L.n + ": " + L.text + (L.msg ? "\n⚠ " + L.msg : "") : k.msg ? "✓ " + k.msg : k.other ? k.t["kxp-learn"] : "";
    q(".kxp-lt").style.cssText = "white-space:pre-wrap;margin-top:8px" + (L ? ";font-weight:600;font-size:1.1em" : "");
    const r = q(".kxp-lb"); r.textContent = "";
    if (L) r.append(btn("kxp-skip", k.t["Skip"], {action: "learn_skip"}), btn("sec kxp-stop", k.t["Cancel"], {action: "learn_stop"}));
    else { if (k.other) r.append(btn("kxp-learn", "🎮 " + k.t["Teach the controller"], {action: "learn"}));
      if (k.taught) r.append(btn("sec kxp-forget", k.t["Forget what was taught"], {action: "learn_reset"})); }
  });
})();
</script>
"""
WEB_PAGE = WEB_PAGE.replace("</body>", KXP_JS + "</body>", 1)


def _kxp_tk_rows(app, sbody):
    """PADPI_TK_HOOKS: the same in the window"""
    k0 = kxp_view(); t = k0["t"]
    W = {"sig": None}
    lab = lambda x, mut=True: ttk.Label(sbody, text=x, wraplength=330, justify="left", **({"style": "Mut.TLabel"} if mut else {}))
    lab(t["Buttons of the new mapping"], False).pack(anchor="w", pady=(10, 0))
    lab(t["kxp-pair"]).pack(anchor="w")
    V = {}
    for a, lb in (("new_other", "New mapping (wheel and menu) for other controllers"), ("new_ps", "New mapping (wheel and menu) for the PS5 controller")):
        V[a] = tk.BooleanVar(value=k0[a])
        ttk.Checkbutton(sbody, text=t[lb], variable=V[a], command=lambda a=a: _kxp_api({"action": a, "on": V[a].get()})).pack(anchor="w", pady=(4, 0))
    lab("\n".join("%s – %s%s" % (r[0], r[1], ": " + ", ".join(k0["wheel"]) if r[0] == "L1" else "") for r in k0["keys"]) + "\n" + k0["estop"]).pack(anchor="w", pady=(4, 0))
    lab(t["kxp-old"]).pack(anchor="w", pady=(4, 0))
    line = lab("", False); line.pack(anchor="w", pady=(6, 0))
    row = ttk.Frame(sbody); row.pack(fill="x", pady=(4, 0))

    def go(a):
        ok, err = _kxp_api({"action": a})
        KXP["learn_msg"] = err or KXP["learn_msg"]
        paint()

    def paint():
        k = kxp_view(); s = k["learn"]
        sig = json.dumps([s, k["other"], k["taught"], k["msg"]])
        for a in V:
            if bool(V[a].get()) != k[a]:
                V[a].set(k[a])
        if sig == W["sig"]:
            return
        W["sig"] = sig
        line.config(text="👉 %d / %d: %s%s" % (s["i"], s["n"], s["text"], "\n⚠ " + s["msg"] if s["msg"] else "") if s else k["msg"] or (t["kxp-learn"] if k["other"] else ""))
        for w in list(row.winfo_children() or []):
            w.destroy()
        B = [("Skip", "learn_skip"), ("Cancel", "learn_stop")] if s else ([("Teach the controller", "learn")] if k["other"] else []) + \
            ([("Forget what was taught", "learn_reset")] if k["taught"] else [])
        for n, a in B:
            ttk.Button(row, text=t[n], style="Sec.TButton", command=lambda a=a: go(a)).pack(side="left", expand=True, fill="x", padx=(0, 4))

    def beat():
        try:
            if not line.winfo_exists():
                return
            paint()
            app.root.after(400, beat)
        except Exception:
            pass                                           # quiet: the card is gone
    paint()
    app.root.after(400, beat)


PADPI_TK_HOOKS.append(_kxp_tk_rows)


# ---- the lock: protection, alarm and siren are never set off with the controller --------------------------------------------------------------
KXP_KEY_RE = re.compile(r"(^|_)(arm|armed|disarm|disarmed|siren|protect|alarm|prealarm|scare|deter|escalate|guard|camping|notify|push|refscan|rehearsal|schedule|sched|presence)(_|$)"
                        r"|^(detection_on|mode|lock_on|clap_on|btn_|servo_estop|night_guard|tp_|noise_alarm)")
KXP_WORD_RE = re.compile(r"schutz|alarm|sirene|scharf|abschreck|bewach|wachsam|protect|siren|deterr|\b(dis)?arm(ed|ing)?\b|\bguard\b|alarme|sirène|protég|désarm|\barm(er|ée?)\b|dissua|allarm|sirena|protezion|protegg|"
                         r"dissuas|protecziun|proteger|spaventa", re.I)
KXP_WORDS = ("Protection", "Rest mode", "Transport mode", "Morse mode", "Walk test", "Guard tonight", "Camping profile", "Wake-up alarm", "Pause", "Operator mode", "Fleet")
# functions that change the protection, the alarm or the siren, or that make MoveEye stop watching
KXP_FORBID = ("arm", "disarm", "arm_by_schedule", "arm_level_sync", "protect_set", "protect_disarm", "protect_auto_user", "protect_pin_set", "protect_siren_sync",
              "protect_test", "protect_cancel_escalation", "alarmchain_test", "siren_alarm", "sound_play", "sound_stop", "night_guard", "mode_set", "camping_set", "tp_set",
              "rest_api", "toolmode_set", "pause_program", "walktest_start", "morse_start", "fm_start", "lock_set", "gl_set", "wake_action", "servo_release")
KXP_FORBID_APP = ("_protect", "_night", "_sound", "_pause", "_lock", "_unlock", "_walktest")


class KxpStop(BaseException):
    """raised inside a click of the controller that would change the protection (BaseException: no «except Exception» swallows it)"""


def kxp_word(text):
    """does this text belong to protection, alarm or siren? (all five languages)"""
    s = str(text or "")
    if not s:
        return False
    if KXP_WORD_RE.search(s) or "🛡" in s:
        return True
    low = s.lower()
    return any(tr(w, L).lower() in low for w in KXP_WORDS for L in ("en", norm_lang(CFG.get("lang"))))


def _kxp_codes():
    g = globals()
    c = KXP.get("codes")
    if c is None:
        A = g.get("App")
        fn = [g.get(n) for n in KXP_FORBID] + [getattr(A, n, None) for n in KXP_FORBID_APP]
        c = KXP["codes"] = ({f.__code__ for f in fn if hasattr(f, "__code__")}, set(KXP_FORBID) | set(KXP_FORBID_APP),
                            {f.__code__: f.__code__.co_varnames[int(f.__code__.co_varnames[0] == "self")]
                             for f in (g.get("set_cfg"), g.get("mz_set"), getattr(A, "_set", None), getattr(A, "_slide", None)) if hasattr(f, "__code__")})
    return c


def _kxp_names(fn, depth=0):
    """the names a function uses (also in the functions inside it)"""
    fn = getattr(fn, "__func__", fn)
    code = fn if hasattr(fn, "co_names") else getattr(fn, "__code__", None)
    if code is None or depth > 3:
        return {getattr(fn, "__name__", "")}
    out = set(code.co_names) | {code.co_name}
    for c in code.co_consts:
        if hasattr(c, "co_names"):
            out |= _kxp_names(c, depth + 1)
    for c in getattr(fn, "__closure__", None) or ():
        try:
            if callable(c.cell_contents):
                out |= _kxp_names(c.cell_contents, depth + 1)
        except ValueError:
            pass                                           # quiet: an empty cell
    return out


def _kxp_later_bad(fn, names):
    """would this function (for later / another thread) reach a forbidden one? Looks three functions deep"""
    seen, todo = set(), _kxp_names(fn)
    for _depth in range(3):
        if todo & names:
            return True
        seen |= todo
        new = set()
        for n in todo:
            f = globals().get(n)
            if isinstance(f, types.FunctionType):
                new |= _kxp_names(f)
        todo = new - seen
    return False


def _kxp_profile(frame, event, arg):
    if event != "call":
        return
    code = frame.f_code
    forbid, names, setters = _kxp_codes()
    bad = code in forbid
    if not bad and code in setters:
        bad = bool(KXP_KEY_RE.search(str(frame.f_locals.get(setters[code], ""))))
    if not bad and code.co_name in ("after", "after_idle", "__init__"):      # nothing for later or in another thread either
        f = frame.f_locals.get("func" if code.co_name != "__init__" else "target")
        bad = callable(f) and _kxp_later_bad(f, names)
    if bad:
        KXP["stopped"] = code.co_name
        raise KxpStop(code.co_name)


KXP_SNAP = ("armed", "protect_level", "protect_pin", "siren_on", "camping", "mode", "detection_on", "lock_on", "servo_estop")


def kxp_guarded(fn, root=None):
    """run fn() for the controller: a call that changes the protection, the alarm or the siren is stopped -> True = nothing was stopped"""
    KXP["stopped"] = ""
    old, t0 = sys.getprofile(), time.time()
    snap = {k: _kxcopy.deepcopy(CFG.get(k)) for k in list(CFG) if k in KXP_SNAP or KXP_KEY_RE.search(k)}
    rep = root.__dict__.get("report_callback_exception") if root is not None else None
    if root is not None:                                  # Tk catches the exceptions of its callbacks itself: ours stays quiet
        base = root.report_callback_exception

        def report(exc, val, tb):
            if isinstance(exc, type) and issubclass(exc, KxpStop):
                sys.setprofile(_kxp_profile)                 # (an exception in it switches the watching off: on again for the rest of the click)
            else:
                base(exc, val, tb)
        root.report_callback_exception = report
    try:
        sys.setprofile(_kxp_profile)
        fn()
    except KxpStop:
        pass                                               # quiet: KXP["stopped"] says it, reported below
    finally:
        sys.setprofile(old)
        if root is not None:
            if rep is None:
                root.__dict__.pop("report_callback_exception", None)
            else:
                root.report_callback_exception = rep
    if time.time() - t0 < 0.3:                              # the last net: a click that writes the setting directly is taken back at once
        bad = [k for k in snap if CFG.get(k) != snap[k] and not (k.startswith("servo_estop") and CFG.get("servo_estop"))]     # (stopping is allowed, releasing not)
        if bad:
            CFG.update({k: snap[k] for k in bad})
            save_settings()
            KXP["stopped"] = bad[0]
    if KXP["stopped"]:
        log_event("sys", "Game controller: not allowed in the menu (protection)")
        return False
    return True


# ---- the pictures: wheel and buttons (PIL, half transparent) --------------------------------------------------------------------------------------
KXP_SYM = {"light": "☀", "ir": "◉", "nv": "☾", "thermal": "♨", "marks": "▣", "patrol": "⇄", "listen": "♪", "radio": "♫"}   # the symbols of the window (570 _qs_list)
_KXP_SHADE, _KXP_BLUE, _KXP_WHITE = (14, 19, 27, 200), (47, 129, 247, 235), (240, 245, 252, 255)


def _kxp_wrap(d, text, font, w):
    out, line = [], ""
    for p in str(text).split(" "):
        if line and d.textlength(line + " " + p, font=font) > w:
            out.append(line); line = p
        else:
            line = (line + " " + p).strip()
    return out + [line]


def _kxp_fit(d, text, size, w, lines=2, bold=False):
    """(font, lines) so that the text fits into the width"""
    while True:
        f = _font(size, bold)
        L = _kxp_wrap(d, text, f, w)
        if size <= 9 or len(L) <= lines and all(d.textlength(x, font=f) <= w for x in L):
            return f, L[:lines]
        size -= 1


def kxp_wheel_img(px, sel, fields, hint="", why=""):
    """the wheel: fields = [(symbol, text, on, possible)], why = the reason when the chosen one is grey – RGBA"""
    from PIL import Image, ImageDraw
    S = 2; R = px * S // 2
    im = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    n = len(fields); r0, r1 = int(R * 0.34), int(R * 0.98)
    for i, (_s, _t, on, ok) in enumerate(fields):
        a = 360.0 / n * i - 90.0; h = 180.0 / n - 1.0
        d.pieslice((R - r1, R - r1, R + r1, R + r1), a - h, a + h, fill=(_KXP_BLUE if ok else (90, 98, 110, 225)) if i == sel else _KXP_SHADE)
        if on:
            d.arc((R - r1, R - r1, R + r1, R + r1), a - h, a + h, fill=(63, 185, 80, 255), width=int(R * 0.035))
    d.ellipse((R - r0 - S * 3, R - r0 - S * 3, R + r0 + S * 3, R + r0 + S * 3), fill=(0, 0, 0, 0))
    d.ellipse((R - r0, R - r0, R + r0, R + r0), fill=_KXP_SHADE)
    for i, (sym, text, _on, ok) in enumerate(fields):
        a = math.radians(360.0 / n * i); rm = (r0 + r1) / 2.0 + R * 0.03
        x, y = R + math.sin(a) * rm, R - math.cos(a) * rm
        col = _KXP_WHITE if ok else (150, 158, 170, 235)
        d.text((x, y - R * 0.075), sym, font=_font(int(R * 0.19), False), fill=col, anchor="mm")
        f, L = _kxp_fit(d, text, int(R * 0.078), R * 0.42)
        for j, l in enumerate(L):
            d.text((x, y + R * 0.075 + j * f.size * 1.1), l, font=f, fill=col, anchor="mm")
    text = fields[sel][1] if 0 <= sel < n else hint
    f, L = _kxp_fit(d, text, int(R * 0.095), r0 * 1.6, 3, bold=sel >= 0)
    T = [(l, f, _KXP_WHITE) for l in L]
    if why and sel >= 0:
        f, L = _kxp_fit(d, why, int(R * 0.068), r0 * 1.7, 4)
        T += [(l, f, (255, 205, 120, 255)) for l in L]
    y = R - sum(f.size * 1.15 for _l, f, _c in T) / 2.0
    for l, f, col in T:
        d.text((R, y + f.size * 0.575), l, font=f, fill=col, anchor="mm")
        y += f.size * 1.15
    return im.resize((px, px), Image.LANCZOS)


KXP_PIC = (640, 330)                                     # the whole picture in units; the controller in the middle, the texts beside it
KXP_PIC_KEY = {"l2": (246, 40, 34, 13), "l1": (246, 68, 34, 11), "r2": (394, 40, 34, 13), "r1": (394, 68, 34, 11), "ls": (250, 134, 27, 27), "rs": (360, 196, 27, 27),
               "start": (320, 120, 15, 9), "y": (406, 112, 13, 13), "a": (406, 162, 13, 13), "x": (381, 137, 13, 13), "b": (431, 137, 13, 13)}   # x, y, half width, half height
KXP_PIC_ROWS = (("l2", "l1", "ls", "start"), ("r2", "r1", "y", "b", "x", "a", "rs"))   # left / right, from top to bottom


def kxp_pic_img(w, rows, down=(), sticks=None, foot=""):
    """the buttons: rows = {button: text}; pressed ones light up, the caps of the sticks move – RGBA"""
    from PIL import Image, ImageDraw
    k = 2.0 * w / KXP_PIC[0]; H = int(KXP_PIC[1] * w / KXP_PIC[0])
    im = Image.new("RGBA", (2 * w, 2 * H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    q = lambda *v: [x * k for x in v]
    d.rounded_rectangle(q(1, 1, KXP_PIC[0] - 1, KXP_PIC[1] - 1), 14 * k, fill=(14, 19, 27, 165))
    line, body = (150, 162, 180, 255), (52, 60, 74, 235)
    for box in ((206, 92, 306, 292), (334, 92, 466, 292)):     # the grips, then the body over them (a plain sketch of a controller)
        d.rounded_rectangle(q(*box), 48 * k, fill=body)
    d.rounded_rectangle(q(206, 84, 466, 236), 56 * k, fill=body)
    for side, names in enumerate(KXP_PIC_ROWS):
        step = 270.0 / len(names)
        for i, b in enumerate(names):
            if b not in rows:
                continue
            x, y, hx, hy = KXP_PIC_KEY[b]; ty = 36 + step * (i + 0.5) - 8; on = b in down
            tx = 172 if side == 0 else 484
            d.line(q(tx + (4 if side == 0 else -4), ty, x + (-hx if side == 0 else hx), y), fill=(150, 162, 180, 150), width=max(1, int(k)))
            ft, L = _kxp_fit(d, rows[b], int(16 * k), 146 * k)
            for j, l in enumerate(L):
                d.text((tx * k, ty * k + (j - (len(L) - 1) / 2.0) * ft.size * 1.12), l, font=ft, fill=(120, 180, 255, 255) if on else _KXP_WHITE, anchor="rm" if side == 0 else "lm")
    if foot:
        ft, L = _kxp_fit(d, foot, int(16 * k), 600 * k, 1)
        d.text((KXP_PIC[0] * k / 2, 311 * k), L[0], font=ft, fill=(255, 190, 120, 255) if {"start", "b"} <= set(down) else _KXP_WHITE, anchor="mm")
    names = {"ls": "L", "rs": "R", "start": "≡"}
    for b, (x, y, hx, hy) in KXP_PIC_KEY.items():
        on = b in down
        sx, sy = (sticks or {}).get(b, (0.0, 0.0))
        if b in ("ls", "rs"):
            d.ellipse(q(x - hx, y - hy, x + hx, y + hy), fill=(30, 36, 46, 255), outline=line, width=max(1, int(1.4 * k)))
            on = on or abs(sx) + abs(sy) > 0.15
            x, y, hx, hy = x + sx * 9, y - sy * 9, 17, 17
        fill = _KXP_BLUE if on else (78, 89, 107, 255)
        (d.ellipse if hx == hy else lambda c, **a: d.rounded_rectangle(c, 6 * k, **a))(q(x - hx, y - hy, x + hx, y + hy), fill=fill, outline=line, width=max(1, int(1.4 * k)))
        d.text((x * k, y * k), names.get(b, b.upper()), font=_font(int(11 * k), True), fill=_KXP_WHITE, anchor="mm")
    d.text(((KXP_PIC[0] - 17) * k, 17 * k), "×", font=_font(int(22 * k), True), fill=_KXP_WHITE, anchor="mm")
    return im.resize((w, H), Image.LANCZOS)


# ---- the window ----------------------------------------------------------------------------------------------------------------------------------
def kxp_next(items, cur, d):
    """the next field from «cur» in a direction: items = [(x0, y0, x1, y1, group)] -> index (cur when there is none). A field of the same
    group (the scrolling page) comes before all others."""
    if not items:
        return -1
    if not 0 <= cur < len(items):
        return 0
    x0, y0, x1, y1, grp = items[cur]
    best = {}
    for i, (a0, b0, a1, b1, g) in enumerate(items):
        if i == cur:
            continue
        if d in ("up", "down"):
            way = (y0 + y1 - b0 - b1) / 2.0 if d == "up" else (b0 + b1 - y0 - y1) / 2.0
            side = max(0.0, max(a0 - x1, x0 - a1)) + 0.15 * abs(a0 + a1 - x0 - x1) / 2.0
            hit = way > max(3.0, 0.5 * min(y1 - y0, b1 - b0))
        else:
            way = (x0 + x1 - a0 - a1) / 2.0 if d == "left" else (a0 + a1 - x0 - x1) / 2.0
            side = max(0.0, max(b0 - y1, y0 - b1)) * 4.0 + 0.3 * abs(b0 + b1 - y0 - y1) / 2.0
            hit = way > max(3.0, 0.3 * min(x1 - x0, a1 - a0)) and min(y1, b1) > max(y0, b0)      # left / right: only in the same row
        if hit:
            s = way + 2.0 * side
            if g not in best or s < best[g][0]:
                best[g] = (s, i)
    if grp in best:
        return best[grp][1]
    return min(best.values())[1] if best else cur


def _kxp_kids(w):
    """winfo_children without the parts Tk itself made (the list of a choice field, its questions): tkinter raises a KeyError for them"""
    try:
        return list(w.winfo_children() or [])
    except KeyError:
        out = []
        for n in w.tk.splitlist(w.tk.call("winfo", "children", str(w))):
            try:
                out.append(w.nametowidget(n))
            except KeyError:
                pass                                       # quiet: not a widget of Python
        return out


KXP_PRESS = ("TButton", "Button", "TCheckbutton", "Checkbutton", "TRadiobutton", "Radiobutton")


def kxp_texts(w, n=6):
    """the texts of a widget and what is in it"""
    out = []
    try:
        t = w.cget("text")
        if t:
            out.append(str(t))
    except Exception:
        pass                                               # quiet: a widget without a text
    for c in _kxp_kids(w)[:8] if n > 0 else []:
        out += kxp_texts(c, n - 1)
    return out


def kxp_blocked(app, w):
    """must the controller leave this field alone? (protection, alarm, siren) – asked for the frame and again right before a click"""
    if w in (getattr(app, "tab_btns", None) or {}).values():
        return w is app.tab_btns.get("protect")
    if w is (getattr(app, "badges", None) or {}).get("b_arm"):
        return True
    key = next((k for k, v in (getattr(app, "vars", None) or {}).items() if v is w), "")
    p, n = w, 0
    while p is not None and n < 40:
        key = key or str(getattr(p, "_ms_key", "") or "")
        if n and p.winfo_class() == "Toplevel" and (kxp_word(p.title()) or callable(getattr(type(p), "buttonbox", None)) and not getattr(getattr(app, "_kxp", None), "depth", 0)):
            return True                                    # (buttonbox: a window that asks for a text or a PIN, opened on the screen)
        if p is getattr(app, "right_f", None) and getattr(app, "tab", "") == "protect":
            return True                                    # the page «Schutz»: nothing in it
        p, n = getattr(p, "master", None), n + 1
    if key and KXP_KEY_RE.search(key):
        return True
    cur = getattr(app, "_ms_cur", None)
    if cur and getattr(app, "tab", "") in ("settings", "protect") and w is not getattr(app, "_ms_back", None):
        if cur in {s for g in TK_GROUPS if TK_GROUP_TAB.get(g[0]) == "protect" for s in g[2] if s} or kxp_word(tr(cur)) and cur != "Wake-up alarm":
            return True
    T = kxp_texts(w)
    if any(re.sub(r"^\W+|\W+$", "", t) in (tr("Release"), "Release") for t in T) or servo_blocked() in ("estop", "fault") and any("⏹" in t for t in T):
        return True                                        # after an emergency stop only the mouse / the touch screen releases, with the question
    return any(kxp_word(t) for t in T)


class KxpUI:
    """everything of the controller in the Pi window – only ever used in the thread of the window"""
    def __init__(self, app):
        self.app, self.root = app, app.root
        self.ov, self.marks, self.cur, self.box, self.pick, self.adj, self.acc = {}, [], None, None, None, None, 0.0
        self.open, self.depth, self.q_id, self.q_own, self.want, self.corner = False, 0, "", False, None, 0
        self.root.after(500, self.poll)

    # -- the beat
    def poll(self):
        K = KXP
        busy = K["wheel"] or K["menu"] or K["pic"] or self.open or not K["ui"].empty()
        try:
            self.root.after(50 if busy else 120, self.poll)    # first: a question that is open (its own loop) must not stop the beat
        except Exception:
            return                                         # the window is gone
        K["ui_t"] = time.time()
        try:
            if self.open != K["menu"]:
                self.menu(K["menu"])
            for _n in range(20):
                if K["ui"].empty():
                    break
                self.do(*K["ui"].get())
            self.wheel(); self.pic(); self.stopped()
            if self.open:
                self.scroll(); self.frame()
            L = getattr(self.app, "_lupe", None)
            if L and L.get("on") and time.time() - K["steer"] < 0.4 and lupe_tk_follow():
                L["R"] = list(servo_pos_deg())              # steering with the stick: the zoomed picture turns with the head
        except Exception as e:
            if time.time() - getattr(self, "err_t", 0.0) > 30:
                self.err_t = time.time()
                log_event("sys", ("Window: game controller: %s" % e)[:160])

    def do(self, cmd, *a):
        if cmd == "toast":
            self.app._qs_why({"id": "kxp", "lb": tr(a[0]), "why": a[1]})
        elif cmd == "view":
            self.app._v3_next()
        elif cmd == "zoom":
            self.zoom(a[0])
        elif self.open:
            {"move": self.move, "press": self.press, "back": self.back, "tab": self.tab}[cmd](*a)

    def zoom(self, d):
        """the magnifier of the live picture (639zzzl): nearer and farther around the middle"""
        app = self.app; L = getattr(app, "_lupe", None)
        if L is None or app.video is None or app.tab != "live":
            return
        if not L["on"]:
            if d < 0:
                return
            app._lupe_open()
        (x, y, s), _o = lupe_tk_view(L)
        n = s / 1.25 if d > 0 else s * 1.25
        if n >= 0.99:
            app._lupe_close()
            return
        n = max(1.0 / LUPE_ZMAX, n)
        lupe_tk_set(L, x + (s - n) / 2.0, y + (s - n) / 2.0, n)

    # -- wheel and buttons over the picture
    def show(self, name, sig, make, place, solid=False):
        """a half transparent picture over the live picture: the part of the live picture under it is copied each time (Tk knows no transparent
        fields). solid = there is too little of the live picture: a plain field with an edge instead"""
        o = self.ov.get(name)
        if o is None or not o["cv"].winfo_exists():
            o = self.ov[name] = {"cv": tk.Canvas(self.root, bd=0, highlightthickness=0, bg=C["panel"]), "sig": None, "bg": None}
            if name == "pic":
                o["cv"].bind("<Button-1>", lambda e: KXP.update(pic=False) if e.x > o["w"] - 40 and e.y < 40 else None)
        cv = o["cv"]
        if o["sig"] != sig:
            im = make()
            o.update(sig=sig, im=ImageTk.PhotoImage(im), w=im.size[0], h=im.size[1])
            cv.config(width=o["w"], height=o["h"])
        x, y = place(o["w"], o["h"])
        cv.place(x=x, y=y)
        cv.delete("all")
        o["bg"] = None if solid else self.under(x, y, o["w"], o["h"])
        if o.get("solid") is not solid:
            o["solid"] = solid
            cv.config(highlightthickness=1 if solid else 0, highlightbackground=C["mut"], bg="#3a4555" if solid else "#000000")
        if o["bg"] is not None:
            cv.create_image(0, 0, image=o["bg"], anchor="nw")
        cv.create_image(0, 0, image=o["im"], anchor="nw")
        cv.tk.call("raise", str(cv))                         # (Canvas.lift means its drawings)
        lb = getattr(self.app, "_qsw_lbl", None)
        if lb is not None and lb.winfo_exists() and lb.winfo_ismapped():
            lb.lift()                                      # a short notice («Emergency stop …») is never hidden

    def hide(self, name):
        o = self.ov.pop(name, None)
        if o is not None and o["cv"].winfo_exists():
            o["cv"].destroy()

    def live_box(self):
        """(x, y, w, h) of the live picture in the window, else of the window"""
        v, r = self.app.video, self.root
        if v is not None and v.winfo_exists() and v.winfo_ismapped():
            return v.winfo_rootx() - r.winfo_rootx(), v.winfo_rooty() - r.winfo_rooty(), v.winfo_width(), v.winfo_height()
        return 0, 0, r.winfo_width(), r.winfo_height()

    def under(self, x, y, w, h):
        """the part of the live picture behind this place as a Tk picture (None: no live picture there)"""
        app = self.app; ph = app.photo
        if app.video is None or not app.video.winfo_exists() or not app.video.winfo_ismapped() or ph is None:
            return None
        vx, vy, vw, vh = self.live_box()
        ox, oy = int(vx + (vw - ph.width()) / 2), int(vy + (vh - ph.height()) / 2)
        a0, b0, a1, b1 = max(x, ox), max(y, oy), min(x + w, ox + ph.width()), min(y + h, oy + ph.height())
        if a1 <= a0 or b1 <= b0:
            return None
        im = tk.PhotoImage(master=self.root, width=w, height=h)
        self.root.tk.call(str(im), "copy", str(ph), "-from", a0 - ox, b0 - oy, a1 - ox, b1 - oy, "-to", a0 - x, b0 - y)
        return im

    def area(self):
        """(x, y, w, h, solid) for wheel and buttons: the live picture; when it is too small (800 × 480) or not there the whole window"""
        x, y, w, h = self.live_box()
        v = self.app.video
        if w >= 700 and h >= 400 and v is not None and v.winfo_exists() and v.winfo_ismapped():
            return x, y, w, h, False
        return 0, 0, self.root.winfo_width(), self.root.winfo_height(), True

    def sizes(self):
        """(wheel, width of the buttons): both fit side by side, nothing jumps when the second one comes"""
        _x, _y, w, h, _s = self.area()
        b = int(max(300, min(640, 0.54 * w, 1.75 * h)))
        if _s and w >= 1000 and KXP["menu"]:
            b = 390                                        # beside the page of the settings, not over it
        px = int(max(220, min(520, 0.72 * h, w - b - 30 if self.pic_on() else w)))
        return px // 2 * 2, b

    def pic_on(self):
        return bool(KXP["pic"] and kxp_new())

    def wheel(self):
        if not KXP["wheel"]:
            return self.hide("wheel")
        vx, vy, vw, vh, solid = self.area()
        px, _b = self.sizes()
        F = [(KXP_SYM[k], tr(n), kxp_is_on(k), kxp_avail(k)[0]) for k, _i, n in KNX_WHEEL]
        sel, both = KXP["sel"], self.pic_on()
        why = "" if sel < 0 or F[sel][3] else tr(kxp_avail(KNX_WHEEL[sel][0])[1])
        self.show("wheel", (px, sel, tuple(F), why), lambda: kxp_wheel_img(px, sel, F, _kxp_t("Let go: nothing"), why),
                  lambda w, h: (max(0, vx + (vw - w - 10 if both else (vw - w) // 2)), max(0, vy + (vh - h) // 2)), solid)

    def pic(self):
        if not self.pic_on():
            return self.hide("pic")
        vx, vy, vw, vh, solid = self.area()
        _px, w = self.sizes()
        T = KNX_MENU if KXP["menu"] else KNX_KEYS
        rows = {k: tr(n) for k, _a, n in T}
        rows.setdefault("start", tr("Menu (hold: show the buttons)"))
        ax = PADPI["axes"]
        st = {n: (round(ax.get(a, 0.0) * 2) / 2.0, round(-ax.get(b, 0.0) * 2) / 2.0) for n, a, b in (("ls", ABS_X, ABS_Y), ("rs", ABS_RX, ABS_RY))}
        down = tuple(sorted(KXP["down"]))

        def place(a, b):
            """bottom left (bottom right on a page without the live picture); with the menu the first corner that leaves the framed field free"""
            P = [(vx + 10, vy + vh - b - 10), (vx + vw - a - 10, vy + vh - b - 10), (vx + 10, vy + 10), (vx + vw - a - 10, vy + 10)]
            if solid and vw >= 1000:
                P = [P[1], P[0], P[3], P[2]]
            if not self.open or not self.box:
                self.corner = 0
            else:
                x0, y0 = self.box[0] - self.root.winfo_rootx() - 6, self.box[1] - self.root.winfo_rooty() - 6
                x1, y1 = self.box[2] - self.root.winfo_rootx() + 6, self.box[3] - self.root.winfo_rooty() + 6
                free = [i for i, (x, y) in enumerate(P) if x + a <= x0 or x >= x1 or y + b <= y0 or y >= y1]
                if free and self.corner not in free:
                    self.corner = free[0]
            return max(0, P[self.corner][0]), max(0, P[self.corner][1])
        self.show("pic", (w, KXP["menu"], down, tuple(st.values()), cur_lang()), lambda: kxp_pic_img(w, rows, down, st, tr(KNX_ESTOP[2])), place, solid)

    def stopped(self):
        """emergency stop, and the red line of the camera controls is not to be seen (folded, small screen, another page): say it here.
        A tap on it asks «Release?» – for the finger and the mouse, never for the controller (items() leaves it out)"""
        o, app = getattr(self, "es_lb", None), self.app
        l = getattr(app, "l_ctl_status", None)
        on = PADPI.get("fd") is not None and servo_blocked() == "estop" and not (l is not None and l.winfo_exists() and l.winfo_viewable())
        if not on:
            if o is not None and o.winfo_exists():
                o.destroy()
            self.es_lb = None
            return
        text = "⛔ " + tr("EMERGENCY STOP") + " – " + trf("pressed by {who}", who=CFG.get("servo_estop_by") or "?") + "   ▸ " + tr("Release") + " …"
        if o is None or not o.winfo_exists():
            o = self.es_lb = tk.Label(self.root, bg="#b62324", fg="#ffffff", font=("DejaVu Sans", 11, "bold"), padx=14, pady=8, cursor="hand2")
            o.bind("<ButtonRelease-1>", lambda e: app._srv_estop_btn() if servo_blocked() == "estop" else None)
            o.place(relx=0.5, rely=1.0, y=-66, anchor="s")
        if o.cget("text") != text:
            o.config(text=text)
        o.lift()

    # -- the menu: a frame around one field
    def menu(self, on):
        self.close_pick()
        self.adj, self.want = None, None
        if on and self.app.video_only:
            self.app.toggle_video_only()
        was, self.open = self.open, on
        self.cur, self.box = None, None
        if on:
            t = (getattr(self.app, "tab_btns", None) or {}).get(self.app.tab)
            self.cur = t if t is not None and not kxp_blocked(self.app, t) else None
        else:
            self.unframe()
            if was and self.app.tab != "live" and KXP["learn"] is None:     # (teaching started in the menu: its page with the steps stays)
                self.app._tab("live")

    def end(self):
        KXP.update(menu=False, lock=True)
        self.menu(False)

    def top(self):
        """the window in front: the last open one, else the main window"""
        L = [w for w in _kxp_kids(self.root) if w.winfo_class() == "Toplevel" and w.winfo_viewable()]
        L += [x for w in L for x in _kxp_kids(w) if x.winfo_class() == "Toplevel" and x.winfo_viewable()]
        return L[-1] if L else self.root

    def popup(self):
        """an open pop-up list (tk.Menu)"""
        return next((w for w in _kxp_kids(self.root) if w.winfo_class() == "Menu" and w.winfo_ismapped()), None)

    def question(self):
        """a question or a file window (made in Tcl, Python does not know them; also in front of another window) -> its buttons or []"""
        t = self.root.tk
        tops = ["."] + [str(w) for w in _kxp_kids(self.root) if w.winfo_class() == "Toplevel"]
        for w in [x for p in tops for x in t.splitlist(t.call("winfo", "children", p))]:
            if ("__tk__messagebox" in str(w) or "__tk_filedialog" in str(w)) and int(t.call("winfo", "viewable", w)):
                out, todo = [], [str(w)]
                while todo:
                    p = todo.pop(0)
                    if str(t.call("winfo", "class", p)) in ("TButton", "Button") and int(t.call("winfo", "viewable", p)) and not p.endswith(".up"):   # (.up: «one folder up» of the file window)
                        out.append(p)
                    todo += [str(x) for x in t.splitlist(t.call("winfo", "children", p))]
                Q = sorted(out, key=lambda p: (int(t.call("winfo", "rootx", p)), int(t.call("winfo", "rooty", p) or 0)))
                n = str(t.call("winfo", "id", w))
                if Q and self.q_id != n:                     # a new question: it stands on the last button (No / Cancel)
                    self.q_id, self.q_own = n, self.depth > 0
                    self.q_mark(Q, Q[-1])
                return Q
        self.q_id = ""
        return []

    def q_mark(self, Q, b):
        """choose this button of the question: the only blue one"""
        t = self.root.tk
        t.call("focus", "-force", b)
        for p in Q:
            if str(t.call("winfo", "class", p)) == "TButton":
                t.call(p, "configure", "-style", "TButton" if p == b else "Sec.TButton")

    def items(self):
        """every field that can be pressed now: [(widget, rectangle with group)] – what belongs to the protection is not in it"""
        app, out = self.app, []
        skip = {id(app.video), id(getattr(app, "stick", None)), id(getattr(app, "mstick", None))} | {id(o["cv"]) for o in self.ov.values()} | {id(m) for m in self.marks} | {id(getattr(self, "es_lb", None))}

        def walk(p, grp, clip):
            for w in _kxp_kids(p):
                cl = w.winfo_class()
                if id(w) in skip or cl in ("Toplevel", "Menu") or not w.winfo_viewable():
                    continue
                g, cl_ = grp, clip
                if cl == "Canvas" and _kxp_kids(w):
                    g = str(w); cl_ = (w.winfo_rooty(), w.winfo_rooty() + w.winfo_height())
                elif self.can(w, cl):
                    if not kxp_blocked(app, w):
                        x, y = w.winfo_rootx(), w.winfo_rooty()
                        out.append((w, (x, y, x + w.winfo_width(), y + w.winfo_height(), g), cl_))
                    continue
                walk(w, g, cl_)
        top = self.top()
        walk(top, "", None)
        return out

    @staticmethod
    def can(w, cl):
        if isinstance(w, Toggle) or cl in KXP_PRESS or cl in ("TCombobox", "TScale", "Scale"):
            try:
                return "disabled" not in str(w.cget("state"))
            except Exception:
                return True
        return cl in ("Label", "Frame", "Canvas") and str(w.cget("cursor")) == "hand2" and any(s in ("<Button-1>", "<ButtonPress-1>", "<ButtonRelease-1>", "<Button>") for s in w.bind() or ())

    def place(self):
        """(items, index of the framed one); gone after a rebuild: what belongs there (self.want), else the nearest one"""
        I, app = self.items(), self.app
        i = next((n for n, x in enumerate(I) if x[0] is self.cur), -1)
        tabs = getattr(app, "tab_btns", None) or {}
        if I and (i < 0 or self.want):                        # (what belongs there stays, also when the page is built twice, until the stick moves)
            w = None
            k = self.want or ("tab" if not self.box else "")
            if k == "tab":
                w = tabs.get(app.tab)
            elif k == "page":
                w = getattr(app, "_ms_back", None) if getattr(app, "_ms_cur", None) else None
            elif k:                                        # ("sec", name): the row of this topic, back from its page
                w = dict(getattr(app, "_ms_rows", None) or []).get(k[1])
            j = -1
            for _n in range(4):                            # the row around the label
                j = next((n for n, x in enumerate(I) if x[0] is w), -1)
                w = getattr(w, "master", None)
                if j >= 0 or w is None:
                    break
            if j >= 0:
                i = j
                if isinstance(k, tuple) and I[i][0] is not self.cur:
                    self.see(I[i])
            elif i < 0 and self.box:
                b = self.box
                i = min(range(len(I)), key=lambda n: abs(I[n][1][0] - b[0]) + 2 * abs(I[n][1][1] - b[1]))
            elif i < 0:
                i = 0
        if i >= 0:
            self.cur, self.box = I[i][0], I[i][1]
        return I, i

    def move(self, d):
        t = self.root.tk
        Q = self.question()
        if Q:
            if not self.q_own:                              # somebody asked for it on the screen: only No / Cancel with the controller
                return self.no("Answer this question on the screen")
            f = str(t.call("focus"))
            i = Q.index(f) if f in Q else len(Q) - 1
            return self.q_mark(Q, Q[max(0, min(len(Q) - 1, i + (1 if d in ("right", "down") else -1)))])
        m = self.popup()
        if m is not None:
            n, i = m.index("end"), m.index("active")
            i = -1 if i is None else i
            for _x in range((n or 0) + 1):
                i = (i + (1 if d in ("down", "right") else -1)) % (n + 1)
                if m.type(i) != "separator" and m.entrycget(i, "state") != "disabled":
                    m.activate(i)
                    return
            return
        if self.pick:
            lb = self.pick[1]
            i = max(0, min(lb.size() - 1, (lb.curselection() or (0,))[0] + (1 if d in ("down", "right") else -1)))
            lb.selection_clear(0, "end"); lb.selection_set(i); lb.see(i)
            return
        if self.adj is not None and self.adj.winfo_exists():
            return self.slide(1 if d in ("right", "up") else -1)
        I, i = self.place()
        if i < 0:
            return
        self.want = None
        off = lambda x: x[2] is not None and (x[1][3] <= x[2][0] or x[1][1] >= x[2][1])
        if off(I[i]):                                      # rolled away with the right stick: go on with what is to be seen
            L = [n for n, x in enumerate(I) if x[1][4] == I[i][1][4] and not off(x)]
            if L:
                j = min(L, key=lambda n: abs(I[n][1][1] - I[i][1][1]))
                self.cur, self.box = I[j][0], I[j][1]
                return self.see(I[j])
        now = [n for n, x in enumerate(I) if x[2] is None or x[1][3] > x[2][0] and x[1][1] < x[2][1] or x[1][4] == I[i][1][4]]
        j = now[kxp_next([I[n][1] for n in now], now.index(i), d)] if i in now else i
        self.cur, self.box = I[j][0], I[j][1]
        self.see(I[j])

    def see(self, it):
        """scroll the page so that the framed field is on it"""
        w, r, clip = it
        if clip is None or r[1] >= clip[0] + 4 and r[3] <= clip[1] - 4:
            return
        cv = self.root.nametowidget(r[4])
        bb = cv.bbox("all")
        if bb and bb[3] > bb[1]:
            y = r[1] - cv.winfo_rooty() + cv.canvasy(0) - bb[1]
            cv.yview_moveto(max(0.0, (y - cv.winfo_height() * 0.4) / float(bb[3] - bb[1])))
            self.root.update_idletasks()

    def press(self):
        t, ok = self.root.tk, True
        Q = self.question()
        if Q:                                              # «Ja» / «Nein»: from the start the last one (Nein); «Ja» only when it was chosen
            f = str(t.call("focus"))
            q = f if f in Q and self.q_own else Q[-1]          # what follows a question of the mouse runs outside of kxp_guarded: never «Yes» there
            return self.click(lambda: t.call(q, "invoke"))
        m = self.popup()
        if m is not None:
            i = m.index("active")
            if i is not None:
                if kxp_word(m.entrycget(i, "label")):
                    return self.no()
                m.unpost()
                self.click(lambda: m.invoke(i))
            return
        if self.pick:
            cb, lb, w = self.pick
            i = (lb.curselection() or (0,))[0]
            self.close_pick()
            if kxp_blocked(self.app, cb):
                return self.no()
            return self.click(lambda: (cb.current(i), cb.event_generate("<<ComboboxSelected>>")))
        if self.adj is not None:
            self.adj = None
            return
        I, i = self.place()
        if i < 0:
            return
        w = I[i][0]
        self.go(w)

    def go(self, w):
        """press this field for the controller (the lock is asked again)"""
        if kxp_blocked(self.app, w):
            return self.no()
        cl, sec, tab = w.winfo_class(), getattr(self.app, "_ms_cur", None), self.app.tab
        self.go_(w, cl)
        now = getattr(self.app, "_ms_cur", None)
        if self.app.tab != tab:
            self.want = "tab"
        elif now != sec:
            self.want = "page" if now else ("sec", sec)

    def go_(self, w, cl):
        if isinstance(w, Toggle):
            self.click(w._click)
        elif cl in KXP_PRESS:
            self.click(w.invoke)
        elif cl == "TCombobox":
            self.open_pick(w)
        elif cl in ("TScale", "Scale"):
            self.adj = w
        else:
            x, y = w.winfo_width() // 2, w.winfo_height() // 2
            a = dict(x=x, y=y, rootx=w.winfo_rootx() + x, rooty=w.winfo_rooty() + y)
            self.click(lambda: (w.event_generate("<ButtonPress-1>", **a), w.event_generate("<ButtonRelease-1>", **a) if w.winfo_exists() else None))

    def click(self, fn):
        self.depth += 1                                    # > 0: a question that opens now belongs to the controller
        try:
            ok = kxp_guarded(fn, self.root)
        finally:
            self.depth -= 1
        if not ok:
            self.no()

    def no(self, why="Not with the controller: protection, alarm and siren"):
        padpi_rumble("off")
        self.app._qs_why({"id": "kxp", "lb": tr("Game controller"), "why": why})

    def slide(self, d):
        w = self.adj
        if kxp_blocked(self.app, w):
            self.adj = None
            return self.no()
        lo, hi = float(w.cget("from")), float(w.cget("to"))
        step = max(abs(hi - lo) / 40.0, float(w.cget("resolution")) if w.winfo_class() == "Scale" else 0.0)
        v = max(min(lo, hi), min(max(lo, hi), float(w.get()) + d * step))
        self.click(lambda: (w.event_generate("<ButtonPress-1>", x=-1, y=-1), w.set(v), w.update_idletasks(), w.event_generate("<ButtonRelease-1>", x=-1, y=-1)))

    def open_pick(self, cb):
        """the choices of a list field as an own small list (stick up / down, A = take it, B = back)"""
        vals = [str(v) for v in cb.tk.splitlist(cb.cget("values"))]
        if not vals:
            return
        top = cb.winfo_toplevel()
        w = tk.Frame(top, bg=C["acc"], padx=2, pady=2)
        lb = tk.Listbox(w, height=min(10, len(vals)), width=max(len(v) for v in vals) + 2, exportselection=False, bg=C["panel"], fg=C["txt"], font=("DejaVu Sans", 12),
                        selectbackground=C["acc"], selectforeground="#ffffff", relief="flat", highlightthickness=0, activestyle="none")
        lb.insert("end", *vals); lb.pack()
        i = max(0, cb.current()); lb.selection_set(i); lb.see(i)
        w.update_idletasks()
        x, y = cb.winfo_rootx() - top.winfo_rootx(), cb.winfo_rooty() - top.winfo_rooty() + cb.winfo_height()
        w.place(x=max(0, min(x, top.winfo_width() - w.winfo_reqwidth())), y=max(0, min(y, top.winfo_height() - w.winfo_reqheight()))); w.lift()
        self.pick = (cb, lb, w)

    def close_pick(self):
        if self.pick and self.pick[2].winfo_exists():
            self.pick[2].destroy()
        self.pick = None

    def back(self):
        app, t = self.app, self.root.tk
        Q = self.question()
        if Q:
            return self.click(lambda: t.call(Q[-1], "invoke"))
        m = self.popup()
        if m is not None:
            m.unpost(); m.grab_release()
            return
        if self.pick:
            return self.close_pick()
        if self.adj is not None:
            self.adj = None
            return
        top = self.top()
        if top is not self.root:
            p = top.protocol("WM_DELETE_WINDOW")
            if top is getattr(app, "_kopf_pop", None):
                app._kopf_pop = None
            self.click(lambda: self.root.tk.call(p) if p else top.destroy())
            self.cur = None
            return
        if getattr(app, "_ms_cur", None) and app.tab in ("settings", "protect", "sim"):
            self.want = ("sec", app._ms_cur)
            app._ms_go(None)
            return
        self.end()

    def tab(self, d):
        """L2 / R2: the tab beside it – «Schutz» is left out"""
        if self.question() or self.popup() is not None or self.pick:
            return
        top = self.top()
        if top is not self.root:                             # a window with own tabs
            nb = next((w for w in _kxp_kids(top) if w.winfo_class() == "TNotebook"), None)
            if nb is not None:
                nb.select((nb.index("current") + d) % nb.index("end")); self.cur = None
            return
        T = [k for k, _l in self.app._tabs() if k != "protect"]
        i = T.index(self.app.tab) if self.app.tab in T else 0
        self.adj, self.want = None, "tab"
        self.app._tab(T[(i + d) % len(T)])

    def scroll(self):
        v = KXP["scroll"]
        if abs(v) < 0.02:
            self.acc = 0.0
            return
        self.acc += v * 1.2
        n = int(self.acc)
        if not n:
            return
        self.acc -= n
        best, todo = None, [self.top()]
        while todo:                                        # the largest field that can scroll
            w = todo.pop()
            for c in _kxp_kids(w):
                if c.winfo_class() in ("Canvas", "Text") and c.winfo_viewable() and tuple(c.yview()) != (0.0, 1.0):
                    a = c.winfo_width() * c.winfo_height()
                    if best is None or a > best[0]:
                        best = (a, c)
                todo.append(c)
        if best:
            best[1].yview_scroll(n, "units")

    def unframe(self):
        for m in self.marks:
            if m.winfo_exists():
                m.destroy()
        self.marks = []

    def frame(self):
        """four thin lines around the chosen field"""
        if self.question():
            return
        I, i = self.place()
        top = self.top()
        if i < 0:
            return self.unframe()
        if not self.marks or any(not m.winfo_exists() or m.master is not top for m in self.marks):
            self.unframe()
            self.marks = [tk.Frame(top, bg="#ffffff", highlightthickness=1, highlightbackground=C["acc"]) for _x in range(4)]   # white with a blue edge: also seen on blue fields
        x0, y0, x1, y1, _g = I[i][1]
        clip = I[i][2]
        if clip is not None:                               # only as far as the page shows it
            y0, y1 = max(y0, clip[0] + 3), min(y1, clip[1] - 3)
            if y1 - y0 < 6:
                for m in self.marks:
                    m.place_forget()
                return
        x0, x1, y0, y1 = x0 - top.winfo_rootx() - 3, x1 - top.winfo_rootx() + 3, y0 - top.winfo_rooty() - 3, y1 - top.winfo_rooty() + 3
        b = 7 if self.adj is not None else 4
        for m, (x, y, w, h) in zip(self.marks, ((x0, y0, x1 - x0, b), (x0, y1 - b, x1 - x0, b), (x0, y0, b, y1 - y0), (x1 - b, y0, b, y1 - y0))):
            m.place(x=x, y=y, width=max(1, w), height=max(1, h)); m.lift()


def _kxp_style(app, st):
    """TK_STYLE_HOOKS: called in the thread of the window with every build – the first time the beat starts"""
    if getattr(app, "_kxp", None) is None and getattr(app, "root", None) is not None:
        app._kxp = KxpUI(app)


TK_STYLE_HOOKS.append(_kxp_style)


# ---- the manual: after the paragraph of the controller at the Pi ------------------------------------------------------------------------------------
HELP_KXP = {
    "de": '<p id="kxp-help"><b>🎮 Andere Controller am Pi (z. B. Kanex GoPlay Sidekick):</b> einschalten, in den Koppel-Modus bringen, «Controller koppeln». Werden mehrere '
          'gefunden, wählst du einen aus. Sie haben die <b>neue Belegung</b>: linker Stick = Kopf, rechter Stick = Kopf fein, A = Foto, B = Kopf zur Mitte, X = Folgen, '
          'Y = Video, R1 = Kamera-Ansicht, L2 / R2 = Zoom (die Lupe). <b>Rad:</b> L1 halten, mit dem linken Stick auf ein Feld zeigen, L1 loslassen; ohne Richtung passiert '
          'nichts. <b>Belegung einblenden:</b> Menu lang drücken. <b>Menü:</b> Menu kurz – ein Rahmen zeigt, was gewählt ist: linker Stick wählt, A öffnet, B zurück, '
          'L2 / R2 wechseln den Reiter, rechter Stick rollt. Rad, Bild, Ansicht, Zoom und Menü brauchen das Pi-Fenster; Mithören geht nur am Handy oder im Browser. '
          '<b>Not-Aus der Servos:</b> Menu halten und B dazu, zusammen 1 Sekunde – auch bei offenem Menü. Lösen geht nur am Bildschirm, mit Rückfrage. '
          '<b>Schutz, Alarm und Sirene lassen sich mit dem Controller nie auslösen</b>, auch nicht im Menü; der Reiter «Schutz» wird übersprungen. Am PS5-Controller bleibt '
          'die bisherige Belegung, die neue ist wählbar. Stimmt eine Taste nicht: <b>«Controller anlernen»</b> – jede Taste einmal drücken, rund 1 Minute.</p>',
    "en": '<p id="kxp-help"><b>🎮 Other controllers on the Pi (e.g. Kanex GoPlay Sidekick):</b> switch it on, into pairing mode, «Pair controller». If several are found you '
          'choose one. They have the <b>new mapping</b>: left stick = head, right stick = head finely, A = photo, B = head to the centre, X = follow, Y = video, R1 = camera view, '
          'L2 / R2 = zoom (the magnifier). <b>Wheel:</b> hold L1, point at a field with the left stick, let go of L1; without a direction nothing happens. <b>Show the buttons:</b> '
          'press Menu long. <b>Menu:</b> Menu short – a frame shows what is chosen: left stick chooses, A opens, B goes back, L2 / R2 change the tab, right stick scrolls. '
          'Wheel picture, view, zoom and menu need the Pi window; listening in only works on the phone or in the browser. <b>Emergency stop of the servos:</b> hold Menu and B together for 1 second – also with an open menu. Releasing only works on the screen, with a question. '
          '<b>Protection, alarm and siren can never be set off with the controller</b>, not in the menu either; the tab «Protection» is skipped. The PS5 controller keeps its '
          'mapping, the new one can be chosen. If a button is wrong: <b>«Teach the controller»</b> – press every button once, about 1 minute.</p>',
    "fr": '<p id="kxp-help"><b>🎮 Autres manettes sur le Pi (p. ex. Kanex GoPlay Sidekick) :</b> allume-la, mets-la en mode de couplage, « Coupler la manette ». S’il y en a '
          'plusieurs, tu en choisis une. Elles ont la <b>nouvelle attribution</b> : stick gauche = tête, stick droit = tête finement, A = photo, B = tête au centre, X = suivre, '
          'Y = vidéo, R1 = vue de la caméra, L2 / R2 = zoom (la loupe). <b>Roue :</b> maintiens L1, vise un champ avec le stick gauche, relâche L1 ; sans direction, rien ne se '
          'passe. <b>Afficher les touches :</b> Menu long. <b>Menu :</b> Menu court – un cadre montre le choix : stick gauche choisit, A ouvre, B revient, L2 / R2 changent '
          'd’onglet, stick droit défile. L’image de la roue, la vue, le zoom et le menu ont besoin de la fenêtre du Pi ; écouter ne marche que sur le téléphone ou dans le navigateur. '
          '<b>Arrêt d’urgence des servos :</b> maintiens Menu et B ensemble pendant 1 seconde – aussi avec le menu ouvert. Débloquer ne marche qu’à l’écran, avec une question. <b>La protection, l’alarme et la sirène ne se déclenchent jamais avec la manette</b>, '
          'pas même dans le menu ; l’onglet de la protection est sauté. La manette PS5 garde son attribution, la nouvelle est au choix. Si une touche ne va pas : '
          '<b>« Apprendre la manette »</b> – appuie une fois sur chaque touche, environ 1 minute.</p>',
    "it": '<p id="kxp-help"><b>🎮 Altri controller sul Pi (p. es. Kanex GoPlay Sidekick):</b> accendilo, mettilo in modalità di accoppiamento, «Accoppiare il controller». Se ce '
          'ne sono più di uno, ne scegli uno. Hanno la <b>nuova assegnazione</b>: stick sinistro = testa, stick destro = testa con precisione, A = foto, B = testa al centro, '
          'X = seguire, Y = video, R1 = vista della camera, L2 / R2 = zoom (la lente). <b>Ruota:</b> tieni L1, indica un campo con lo stick sinistro, lascia L1; senza direzione '
          'non succede nulla. <b>Mostrare i tasti:</b> Menu a lungo. <b>Menu:</b> Menu breve – una cornice mostra la scelta: stick sinistro sceglie, A apre, B indietro, L2 / R2 '
          'cambiano scheda, stick destro scorre. L’immagine della ruota, la vista, lo zoom e il menu richiedono la finestra del Pi; ascoltare funziona solo sul telefono o nel browser. '
          '<b>Arresto d’emergenza dei servo:</b> tieni premuti insieme Menu e B per 1 secondo – anche con il menu aperto. Sbloccare si può solo sullo schermo, con una domanda. <b>Protezione, allarme e sirena non si attivano mai con il controller</b>, nemmeno nel '
          'menu; la scheda della protezione viene saltata. Il controller PS5 mantiene la sua assegnazione, la nuova si può scegliere. Se un tasto non va: '
          '<b>«Istruire il controller»</b> – premi ogni tasto una volta, circa 1 minuto.</p>',
    "rm": '<p id="kxp-help"><b>🎮 Auters controllers al Pi (p.ex. Kanex GoPlay Sidekick):</b> al envida, al metta en il modus da colliar, «Colliar il controller». Sch’i vegnan '
          'chattads plirs, tschernas ti in. Els han la <b>nova attribuziun</b>: stick sanester = chau, stick dretg = chau fin, A = foto, B = chau en il center, X = suandar, '
          'Y = video, R1 = vista da la camera, L2 / R2 = zoom (la marella). <b>Roda:</b> tegna L1, mussa cun il stick sanester sin in champ, lascha dar L1; senza direcziun na capita '
          'nagut. <b>Mussar las tastas:</b> smatgar ditg Menu. <b>Menu:</b> Menu curt – in rom mussa la tscherna: stick sanester tscherna, A avra, B enavos, L2 / R2 midan il '
          'register, stick dretg rulla. Il maletg da la roda, la vista, il zoom ed il menu dovran la fanestra dal Pi; tadlar va mo sin il telefonin u en il navigatur. '
          '<b>Stop d’urgenza dals servos:</b> tegna Menu e B ensemen durant 1 secunda – er cun il menu avert. Schliar va mo al visur, cun ina dumonda. <b>La protecziun, l’alarm e la sirena na pon mai vegnir activads cun il controller</b>, '
          'er betg en il menu; il register da la protecziun vegn surseglì. Il controller PS5 mantegna sia attribuziun, la nova po vegnir tschernida. Sch’ina tasta na constat betg: '
          '<b>«Emprender il controller»</b> – smatga mintga tasta ina giada, var 1 minuta.</p>',
}


def _help_kxp(doc, lang):
    i = doc.find('<p id="padpi-help"')
    if i < 0 or 'id="kxp-help"' in doc:
        return doc
    j = doc.find("</p>", i) + 4
    return doc[:j] + HELP_KXP[lang] + doc[j:]


_hp_en_kxp = HELP_PAGE.find('<div lang="en">')
if _hp_en_kxp > 0:
    HELP_PAGE = _help_kxp(HELP_PAGE[:_hp_en_kxp], "de") + _help_kxp(HELP_PAGE[_hp_en_kxp:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_kxp(HELP_X[_L], _L)


def kxp_selftest():
    """fields of the wheel, bits of /sys, table and trigger of another controller, the lock in all languages, texts"""
    assert [kxp_field(x, y) for x, y in ((0, 1), (.7, .7), (1, 0), (0, -1), (-1, 0), (-.7, .7), (.2, .2))] == [0, 1, 2, 4, 6, 7, -1], "0 on top, clockwise"
    assert kxp_bits("3 0", 64) == 3 << 64 and kxp_bits("1 0", 32) == 1 << 32 and kxp_bits("x") == 0
    assert kxp_bt_kind("Icon: input-gaming") and kxp_bt_kind("Class: 0x00002508") and kxp_bt_kind("Appearance: 0x03c4") and kxp_bt_kind("Icon: audio-card") is False \
        and kxp_bt_kind("Class: 0x00240404") is False and kxp_bt_kind("Name: Gamepad") is None
    keep = {k: (dict(v) if isinstance(v, dict) else v) for k, v in KXP.items() if k not in ("ui", "codes")}
    kp = {k: PADPI.get(k) for k in ("abs", "raw_abs")}
    kl = CFG.get("padpi_learn")
    try:
        KXP.update(kind="other", id="", learn=None); CFG["padpi_learn"] = {}
        PADPI["raw_abs"] = {ABS_X: (0, 255, 0), ABS_Y: (0, 255, 130), ABS_Z: (0, 255, 128), ABS_RZ: (0, 255, 128), 0x09: (0, 255, 0)}
        _kxp_table()
        assert KXP["axes"][ABS_X][1] == 127.5 and KXP["axes"][ABS_Y][1] == 130.0 and KXP["axes"][ABS_Z][0] == "rx", "rest: measured, but never the end stop"
        assert _kxp_raw(EV_ABS, 0x09, 255) == [(EV_ABS, ABS_RZ, 1000), (EV_KEY, 0x139, 1)] and _kxp_raw(EV_KEY, 0x139, 1) == [], "trigger: one press"
        assert _kxp_raw(EV_ABS, 0x09, 0) == [(EV_ABS, ABS_RZ, 0)] and _kxp_raw(EV_KEY, 0x139, 0) == [(EV_KEY, 0x139, 0)]
        assert _kxp_raw(EV_KEY, 0x133, 1) == [(EV_KEY, 0x134, 1)], "X stays X"
        KXP["kind"] = "ps"
        assert _kxp_raw(EV_KEY, 0x133, 1) is None, "PS5: as it is"
    finally:
        KXP.update(keep); PADPI.update(kp); CFG["padpi_learn"] = kl
    for w in ("Schutz an", "Alarmkette", "Sirene testen", "Désarmer", "Allarme", "Protecziun", "Arm now", "Abschreckung", "🛡 Voll"):
        assert kxp_word(w), "locked: " + w
    for w in ("Foto", "Wärmebild", "Farmer", "Kopf zur Mitte", "⏹ Stopp", "Zoom"):
        assert not kxp_word(w), "free: " + w
    assert all(KXP_KEY_RE.search(k) for k in ("armed", "siren_on", "protect_level", "btn_allow_disarm", "thermal_alarm", "detection_on", "notify_prealarm"))
    assert not any(KXP_KEY_RE.search(k) for k in ("thermal_on", "show_objects", "nightvision", "patrol", "warm_night", "lang", "theme"))
    done = []
    assert kxp_guarded(lambda: done.append(1)) and done == [1]
    armed = CFG["armed"]
    assert not kxp_guarded(lambda: disarm() if armed else arm(0)) and CFG["armed"] == armed, "the lock stops arm / disarm"
    assert not any(a in ("arm", "disarm") for _k, a, _n in KNX_KEYS)
    assert all(_kxp_t(k, L) != k for k in _HX_KXP for L in ("de", "fr", "it", "rm")) and all(k in _KXP_EN for k in _HX_KXP if k.startswith("kxp-"))
    assert HELP_PAGE.count('id="kxp-help"') == 2 and all('id="kxp-help"' in HELP_X.get(L_, 'id="kxp-help"') for L_ in ("fr", "it", "rm"))
    return "ok"


SELFTEST_EXTRA.append(("Controller «Kanex» at the Pi: find, teach, wheel, menu, never the protection (639zzzzzzzzxu)", kxp_selftest))
'''
zd_exec(KXP_PY, "639zzzzzzzzxu_kanex_pi.py")
