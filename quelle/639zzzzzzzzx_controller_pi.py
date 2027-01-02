#@ MoveEye – Teil 639zzzzzzzzx: «🎮 Game-Controller» – ein PS5-Controller (DualSense) per Bluetooth direkt am Pi (Besitzer 07.12.2026, Auftrag controller-pi): Kopf drehen, Kopf zur Mitte, Licht weiss, Infrarot, Foto, Video, Folgen, Patrouille – ohne Browser, Belegung frei einstellbar (Web + Fenster), Koppeln / Entkoppeln, Akku, Vibration, Lichtleiste. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: hardware, pi-claude, programm
#@ Einstieg: _ra_639zzzzzzzzx_controller_pi() (ROLE_HOOKS), _639zzzzzzzzx_routes() (ROUTE_HOOKS: /api/padpi (POST)), padpi_btn_ok(), padpi_map(),
#@    padpi_set_map(); Haken-Listen PADPI_EVENT_HOOKS / PADPI_TICK_HOOKS / PADPI_WAIT_HOOKS / PADPI_LED_HOOKS / PADPI_CLOSE_HOOKS /
#@    PADPI_STATE_HOOKS (für 639zzzzzzzzxp «An PS5 durchreichen»), PADPI_TK_HOOKS (Fenster-Karte, 639zzzzzzzzxq Tastatur an PS5),
#@    PADPI_DEV_HOOKS / PADPI_OPEN_HOOKS / PADPI_RAW_HOOKS / PADPI_BT_HOOKS / PADPI_API_HOOKS und window.padPiHooks (andere Controller,
#@    neue Belegung, Anlernen: 639zzzzzzzzxu, Nr. moveeye-14)
#@ Überschreibt: App._build_section (639zzzzzzzzv), rest_tick (390)
#@ Startet: –
#@ Tests: werkzeuge/controller_pi_test.py, werkzeuge/ps5_quellen_test.py, padpi_selftest
#@ Entscheide: PS5-Controller direkt am Pi, Schutz kommt in keiner Aktion vor (Besitzer 07.12.2026, Auftrag controller-pi)
# ----------------------------------------------------------------------------
# * Lesen: /dev/input/eventN des Treibers hid-playstation (Linux, Gruppe «input»), ohne das Paket evdev: struct input_event direkt,
#   select() mit Zeitlimit (1 s ohne Bewegung, 0.1 s während der Stick ausgelenkt ist) – ohne Controller nur ein Blick alle 3 s in
#   /sys/class/input. Läuft im Hintergrund (Start aus dem Sekunden-Takt rest_tick, sobald das Hauptprogramm läuft), nie in der
#   Testversion «daneben» (sonst würden zwei MoveEye denselben Controller lesen).
# * Aktionen nur über die bestehenden Wege: stick_camera / move_camera (020: Not-Halt, Grenzen, Tempo, Transportmodus über
#   servo_blocked; MANUAL pausiert Folgen / Patrouille kurz = Vorrang vor der Automatik), light_set (070), quick_photo / quick_rec
#   (020), follow_set (350), set_cfg("patrol"). Der Schutz (armed) kommt in keiner Aktion vor – PADPI_ACTIONS ist eine feste Liste.
# * Belegung: CFG["padpi_map"] = "aktion:taste,…" (leer = ab Werk wie MWPad, Teil 542: linker Stick Kopf, L3 Mitte, A/B/X/Y =
#   Licht / IR / Foto / Folgen, R2 Video, L2 Patrouille, ✚ Kopf in Schritten). Eine Taste hat höchstens eine Aktion.
# * Rückmeldung: Vibration über force feedback (EVIOCSFF, FF_RUMBLE), Lichtleiste über /sys/class/leds/inputN:rgb:indicator
#   (gehört meist root – ohne Rechte meldet MoveEye das und lässt sie, keine neuen Root-Rechte). Akku: power_supply des Controllers.
# * Koppeln: bluetoothctl wie der Bluetooth-Lautsprecher (250: bt_scan / bt_list / _btctl), ohne root. Die Adresse des Controllers
#   kommt nie ins Protokoll oder in die Antwort der Seite.
# * Programmtext in der Zusatz-ZIP (PADPI_PY, zd_exec) – gehört nicht zu Start, Schutz oder Alarm; ohne ZIP fehlt nur der Controller.
# ----------------------------------------------------------------------------
PADPI_DEF = {"padpi_on": True, "padpi_rumble": True, "padpi_led": True, "padpi_speed": 40.0, "padpi_map": ""}
for _k, _v in PADPI_DEF.items():
    CFG.setdefault(_k, _v); DEFAULTS.setdefault(_k, _v); FACTORY_CFG.setdefault(_k, _v)
USER_SETTINGS_DENY.update(PADPI_DEF); APPKEY_DENY_KEYS.update(PADPI_DEF); LOCK_DENY_KEYS.update(PADPI_DEF)
PADPI_PATHS = ("/api/padpi",)
APPKEY_DENY_PATHS.update(PADPI_PATHS)
LOCK_DENY_PATHS.update(PADPI_PATHS)

PADPI_PY = r'''
try:
    import fcntl as _pfc
except ImportError:                                      # Windows: no controller on the Pi way
    _pfc = None
import ctypes as _pct
import select as _psel
import struct as _pst

PADPI_SECTION = "Game controller"
PADPI_ACTIONS = ("stick", "center", "light", "ir", "photo", "video", "follow", "patrol", "up", "down", "left", "right")
PADPI_ACT_TEXT = {"stick": "Turn the head", "center": "Head to the centre", "light": "White light on / off", "ir": "Infrared on / off",
                  "photo": "Photo", "video": "Video start / stop", "follow": "Follow on / off", "patrol": "Patrol on / off",
                  "up": "Head up (step)", "down": "Head down (step)", "left": "Head left (step)", "right": "Head right (step)"}
PADPI_DEFAULT_MAP = {"stick": "left", "center": "l3", "light": "a", "ir": "b", "photo": "x", "follow": "y", "video": "r2",
                     "patrol": "l2", "up": "up", "down": "down", "left": "left", "right": "right"}
PADPI_BUTTONS = (("a", "✕ (A)"), ("b", "◯ (B)"), ("x", "□ (X)"), ("y", "△ (Y)"), ("l1", "L1"), ("r1", "R1"), ("l2", "L2"), ("r2", "R2"),
                 ("select", "Create"), ("start", "Options"), ("l3", "L3"), ("r3", "R3"), ("up", "✚ ↑"), ("down", "✚ ↓"),
                 ("left", "✚ ←"), ("right", "✚ →"), ("ps", "PS"))
PADPI_STICKS = (("left", "left stick"), ("right", "right stick"))
PADPI_SPEEDS = (("slow", 20.0), ("normal", 40.0), ("fast", 70.0))
# evdev codes of hid-playstation (Linux input-event-codes.h)
EV_SYN, EV_KEY, EV_ABS, EV_FF = 0x00, 0x01, 0x03, 0x15
PADPI_KEYS = {0x130: "a", 0x131: "b", 0x134: "x", 0x133: "y", 0x136: "l1", 0x137: "r1", 0x138: "l2", 0x139: "r2", 0x13a: "select",
              0x13b: "start", 0x13c: "ps", 0x13d: "l3", 0x13e: "r3", 0x220: "up", 0x221: "down", 0x222: "left", 0x223: "right"}
ABS_X, ABS_Y, ABS_RX, ABS_RY, ABS_HAT0X, ABS_HAT0Y = 0x00, 0x01, 0x03, 0x04, 0x10, 0x11
ABS_Z, ABS_RZ = 0x02, 0x05                               # L2 / R2 analog (0..255)
PADPI_EV_FMT = "llHHi"                                   # struct input_event (timeval + type + code + value)
PADPI_EV_SIZE = _pst.calcsize(PADPI_EV_FMT)
PADPI_DEAD = 0.12
PADPI_RUMBLE = {"tap": (0x5000, 0x9000, 110), "photo": (0x9000, 0xb000, 220), "on": (0xb000, 0x6000, 350), "off": (0x3000, 0x7000, 140)}
PADPI_LED_COL = {"alarm": (255, 0, 0), "armed": (0, 160, 0), "off": (0, 0, 60)}
PADPI = {"thread": None, "fd": None, "path": "", "name": "", "sys": "", "abs": {}, "axes": {}, "down": {}, "hat": {"x": 0, "y": 0},
         "stick_on": False, "rep_t": 0.0, "ff": False, "ff_id": -1, "led_ok": None, "led_col": None, "led_t": 0.0, "bat": None,
         "charging": False, "bat_t": 0.0, "err": "", "pairing": False, "msg": "", "msg_err": False, "light_prev": {}, "n": 0,
         "last": "", "found": []}
# hook lists for later parts (lists instead of wrappers; first user: 639zzzzzzzzxp «🎮 An PS5 durchreichen»)
PADPI_WHO = ("controller", "Controller")     # (key, what people read) for «steered by …» and «pressed by …»: the same word in all languages
PADPI_EVENT_HOOKS = []   # fn(etype, code, value) -> None (normal) or the result of padpi_event (the event is taken)
PADPI_TICK_HOOKS = []    # fn(now) -> True = the head does nothing in this tick (the hook does its own work)
PADPI_WAIT_HOOKS = []    # fn(moving) -> seconds for select() or None (the shortest counts)
PADPI_LED_HOOKS = []     # fn() -> key of PADPI_LED_COL or None (after «alarm», before protection on / off)
PADPI_CLOSE_HOOKS = []   # fn(why) -> None: the controller is gone / closed
PADPI_STATE_HOOKS = []   # fn(state, L) -> None: add fields to padpi_state (page + window)
PADPI_DEV_HOOKS = []     # fn(name, sys folder of the input device) -> True: this is a controller too (639zzzzzzzzxu: not only PS5 / PS4)
PADPI_OPEN_HOOKS = []    # fn(name, sys folder) -> None: a controller was opened
PADPI_RAW_HOOKS = []     # fn(etype, code, value) -> None (as it is) or a list of events in the codes of hid-playstation instead
PADPI_BT_HOOKS = []      # fn(device of bt_list) -> True: a controller of another maker
PADPI_API_HOOKS = []     # fn(d) -> None (not mine) or (ok, error): more actions of POST /api/padpi
PADPI_TK_HOOKS = []      # fn(app, sbody) -> None: more rows in the window section «Game controller» (639zzzzzzzzxq: keyboard -> PS5)


# ---- force feedback (struct ff_effect of linux/input.h, ctypes keeps the alignment of 32 and 64 bit) ----------------------------------
class _PadFFTrigger(_pct.Structure):
    _fields_ = [("button", _pct.c_uint16), ("interval", _pct.c_uint16)]


class _PadFFReplay(_pct.Structure):
    _fields_ = [("length", _pct.c_uint16), ("delay", _pct.c_uint16)]


class _PadFFEnvelope(_pct.Structure):
    _fields_ = [("attack_length", _pct.c_uint16), ("attack_level", _pct.c_uint16), ("fade_length", _pct.c_uint16), ("fade_level", _pct.c_uint16)]


class _PadFFPeriodic(_pct.Structure):
    _fields_ = [("waveform", _pct.c_uint16), ("period", _pct.c_uint16), ("magnitude", _pct.c_int16), ("offset", _pct.c_int16),
                ("phase", _pct.c_uint16), ("envelope", _PadFFEnvelope), ("custom_len", _pct.c_uint32), ("custom_data", _pct.c_void_p)]


class _PadFFRumble(_pct.Structure):
    _fields_ = [("strong_magnitude", _pct.c_uint16), ("weak_magnitude", _pct.c_uint16)]


class _PadFFUnion(_pct.Union):
    _fields_ = [("periodic", _PadFFPeriodic), ("rumble", _PadFFRumble)]


class _PadFFEffect(_pct.Structure):
    _fields_ = [("type", _pct.c_uint16), ("id", _pct.c_int16), ("direction", _pct.c_uint16), ("trigger", _PadFFTrigger),
                ("replay", _PadFFReplay), ("u", _PadFFUnion)]


FF_RUMBLE = 0x50
EVIOCSFF = (1 << 30) | (_pct.sizeof(_PadFFEffect) << 16) | (0x45 << 8) | 0x80


def _padpi_eviocgabs(code):
    return (2 << 30) | (24 << 16) | (0x45 << 8) | (0x40 + code)


# ---- texts (English = key; Deutsch, Français, Italiano, Rumantsch) -----------------------------------------------------------------
_HX_PADPI = {
    "Game controller": ("Game-Controller", "Manette de jeu", "Controller di gioco", "Controller da gieu"),
    "Pair controller": ("Controller koppeln", "Coupler la manette", "Accoppiare il controller", "Colliar il controller"),
    "Unpair": ("Entkoppeln", "Découpler", "Disaccoppiare", "Decolliar"),
    "pad-what": ("Einen PS5-Controller (DualSense) per Bluetooth direkt mit MoveEye koppeln: Kopf drehen, Licht, Infrarot, Foto, Video, "
                 "Folgen und Patrouille – ohne Browser. Er hat Vorrang vor der Automatik (die kurz pausiert).",
                 "Coupler une manette PS5 (DualSense) en Bluetooth directement avec MoveEye : tourner la tête, lumière, infrarouge, photo, "
                 "vidéo, suivre et patrouille – sans navigateur. Elle passe avant l’automatisme (qui fait une courte pause).",
                 "Accoppiare un controller PS5 (DualSense) via Bluetooth direttamente con MoveEye: girare la testa, luce, infrarosso, foto, "
                 "video, seguire e pattuglia – senza browser. Ha la precedenza sull’automatismo (che fa una breve pausa).",
                 "Colliar in controller PS5 (DualSense) per Bluetooth directamain cun MoveEye: volver il chau, glisch, infracotschen, foto, "
                 "video, suandar e patrulla – senza navigatur. El ha la precedenza avant l’automatica (che fa ina curta pausa)."),
    "pad-guide": ("PS + Create gedrückt halten, bis die Leiste schnell blinkt, dann «Controller koppeln» drücken.",
                  "Maintiens PS + Create jusqu’à ce que la barre lumineuse clignote rapidement, puis appuie sur « Coupler la manette ».",
                  "Tieni premuti PS + Create finché la barra luminosa lampeggia veloce, poi premi «Accoppiare il controller».",
                  "Tegna smatgà PS + Create, fin che la trav da glisch cligna svelt, lura smatga «Colliar il controller»."),
    "pad-one": ("Der DualSense merkt sich nur ein Gerät – zum Spielen an der PS5 dort neu koppeln (mit dem Kabel an die PS5).",
                "La DualSense ne retient qu’un seul appareil – pour rejouer sur la PS5, recouple-la là-bas (avec le câble sur la PS5).",
                "Il DualSense ricorda un solo dispositivo – per giocare di nuovo sulla PS5, riaccoppialo lì (con il cavo alla PS5).",
                "Il DualSense sa regorda mo d’in apparat – per giugar puspè a la PS5, al collia là da nov (cun il cabel a la PS5)."),
    "The controller never switches the protection on or off.": ("Der Controller schaltet den Schutz nie ein oder aus.",
                                                                 "La manette n’active ni ne désactive jamais la protection.",
                                                                 "Il controller non attiva né disattiva mai la protezione.",
                                                                 "Il controller n’activescha u deactivescha mai la protecziun."),
    "Connected": ("Verbunden", "Connectée", "Connesso", "Collià"),
    "not connected": ("nicht verbunden", "non connectée", "non connesso", "betg collià"),
    "Battery": ("Akku", "Batterie", "Batteria", "Accu"),
    "charging": ("lädt", "en charge", "in carica", "chargia"),
    "Use the controller": ("Controller benutzen", "Utiliser la manette", "Usare il controller", "Duvrar il controller"),
    "Vibrate on actions": ("Bei Aktionen vibrieren", "Vibrer lors des actions", "Vibrare alle azioni", "Vibrar tar acziuns"),
    "Light bar shows the protection": ("Leiste zeigt den Schutz", "La barre lumineuse montre la protection", "La barra luminosa mostra la protezione",
                                       "La trav da glisch mussa la protecziun"),
    "pad-led": ("Leiste: grün = Schutz an, rot = Alarm, blau = Schutz aus.", "Barre : vert = protection activée, rouge = alarme, bleu = protection désactivée.",
                "Barra: verde = protezione attiva, rosso = allarme, blu = protezione spenta.", "Trav: verd = protecziun activa, cotschen = alarm, blau = protecziun deactivada."),
    "Head speed": ("Tempo des Kopfs", "Vitesse de la tête", "Velocità della testa", "Sveltezza dal chau"),
    "slow": ("langsam", "lent", "lento", "plaun"),
    "normal": ("normal", "normal", "normale", "normal"),
    "fast": ("schnell", "rapide", "veloce", "svelt"),
    "Button mapping": ("Belegung", "Attribution des touches", "Assegnazione dei tasti", "Attribuziun da las tastas"),
    "Back to standard": ("Zurück auf Standard", "Revenir au standard", "Tornare allo standard", "Enavos al standard"),
    "Turn the head": ("Kopf drehen", "Tourner la tête", "Girare la testa", "Volver il chau"),
    "left stick": ("linker Stick", "stick gauche", "stick sinistro", "stick sanester"),
    "right stick": ("rechter Stick", "stick droit", "stick destro", "stick dretg"),
    "Head to the centre": ("Kopf zur Mitte", "Tête au centre", "Testa al centro", "Chau en il center"),
    "White light on / off": ("Licht weiss ein / aus", "Lumière blanche marche / arrêt", "Luce bianca accesa / spenta", "Glisch alva en / ora"),
    "Infrared on / off": ("Infrarot ein / aus", "Infrarouge marche / arrêt", "Infrarosso acceso / spento", "Infracotschen en / ora"),
    "Photo": ("Foto", "Photo", "Foto", "Foto"),
    "Video start / stop": ("Video Start / Stopp", "Vidéo démarrer / arrêter", "Video avvio / stop", "Video cumenzar / fermar"),
    "Follow on / off": ("Folgen ein / aus", "Suivre marche / arrêt", "Seguire acceso / spento", "Suandar en / ora"),
    "Patrol on / off": ("Patrouille ein / aus", "Patrouille marche / arrêt", "Pattuglia accesa / spenta", "Patrulla en / ora"),
    "Head up (step)": ("Kopf hoch (Schritt)", "Tête en haut (pas)", "Testa su (passo)", "Chau ensi (pass)"),
    "Head down (step)": ("Kopf runter (Schritt)", "Tête en bas (pas)", "Testa giù (passo)", "Chau engiu (pass)"),
    "Head left (step)": ("Kopf links (Schritt)", "Tête à gauche (pas)", "Testa a sinistra (passo)", "Chau a sanester (pass)"),
    "Head right (step)": ("Kopf rechts (Schritt)", "Tête à droite (pas)", "Testa a destra (passo)", "Chau a dretg (pass)"),
    "none": ("keine", "aucune", "nessuno", "nagina"),
    "Please wait …": ("Bitte warten …", "Patiente …", "Attendi …", "Spetga …"),
    "Searching for the controller …": ("Suche den Controller …", "Recherche de la manette …", "Cerco il controller …", "Tschertg il controller …"),
    "Controller paired and connected": ("Controller gekoppelt und verbunden", "Manette couplée et connectée", "Controller accoppiato e connesso",
                                        "Controller collià e connectà"),
    "No controller found – hold PS + Create until the bar blinks and try again.":
        ("Kein Controller gefunden – PS + Create halten, bis die Leiste blinkt, und nochmals versuchen.",
         "Aucune manette trouvée – maintiens PS + Create jusqu’à ce que la barre clignote et réessaie.",
         "Nessun controller trovato – tieni PS + Create finché la barra lampeggia e riprova.",
         "Nagin controller chattà – tegna PS + Create fin che la trav cligna ed emprova anc ina giada."),
    "Several controllers found – choose one.": ("Mehrere Controller gefunden – wähle einen aus.", "Plusieurs manettes trouvées – choisis-en une.",
                                                "Trovati più controller – scegline uno.", "Chattà plirs controllers – tscherna in."),
    "Pairing failed – try again.": ("Koppeln fehlgeschlagen – nochmals versuchen.", "Le couplage a échoué – réessaie.", "Accoppiamento fallito – riprova.",
                                    "Il colliar n’è betg reussì – emprova anc ina giada."),
    "Controller removed": ("Controller entkoppelt", "Manette découplée", "Controller disaccoppiato", "Controller decollià"),
    "No paired controller": ("Kein gekoppelter Controller", "Aucune manette couplée", "Nessun controller accoppiato", "Nagin controller collià"),
    "No permission for the light bar (needs a rule as root) – buttons and vibration work.":
        ("Keine Rechte für die Lichtleiste (braucht eine Regel als root) – Tasten und Vibration gehen.",
         "Pas de droits pour la barre lumineuse (il faut une règle en root) – touches et vibration fonctionnent.",
         "Nessun permesso per la barra luminosa (serve una regola come root) – tasti e vibrazione funzionano.",
         "Nagins dretgs per la trav da glisch (dovra ina regla sco root) – tastas e vibraziun funcziunan."),
    "No permission to read the controller (group «input»).": ("Keine Rechte, den Controller zu lesen (Gruppe «input»).",
                                                               "Pas de droits pour lire la manette (groupe « input »).",
                                                               "Nessun permesso per leggere il controller (gruppo «input»).",
                                                               "Nagins dretgs per leger il controller (gruppa «input»)."),
    "Vibration: not available": ("Vibration: nicht verfügbar", "Vibration : non disponible", "Vibrazione: non disponibile", "Vibraziun: betg disponibla"),
    "Only on Linux (Raspberry Pi)": ("Nur unter Linux (Raspberry Pi)", "Seulement sous Linux (Raspberry Pi)", "Solo su Linux (Raspberry Pi)",
                                     "Mo sut Linux (Raspberry Pi)"),
    "Only for the administrator": ("Nur für den Administrator", "Seulement pour l’administrateur", "Solo per l’amministratore", "Mo per l’administratur"),
    "bluetoothctl is missing (sudo apt install bluez)": ("bluetoothctl fehlt (sudo apt install bluez)", "bluetoothctl manquant (sudo apt install bluez)",
                                                         "bluetoothctl mancante (sudo apt install bluez)", "bluetoothctl manca (sudo apt install bluez)"),
    "unknown action": ("unbekannte Aktion", "action inconnue", "azione sconosciuta", "acziun nunenconuschenta"),
    "invalid value": ("ungültiger Wert", "valeur non valable", "valore non valido", "valur nunvalaivla"),
}
hx_register(_HX_PADPI)
_PADPI_EN = {"pad-what": "Pair a PS5 controller (DualSense) by Bluetooth directly with MoveEye: turn the head, light, infrared, photo, video, "
                         "follow and patrol – without a browser. It comes before the automatic (which pauses briefly).",
             "pad-guide": "Hold PS + Create until the light bar blinks quickly, then press «Pair controller».",
             "pad-one": "The DualSense remembers only one device – to play on the PS5 again, pair it there again (with the cable on the PS5).",
             "pad-led": "Light bar: green = protection on, red = alarm, blue = protection off."}


def _padpi_t(k, L=None):
    L = norm_lang(L or CFG.get("lang"))
    if L == "en":
        return _PADPI_EN.get(k, k)
    return tr(k, L)


# ---- the mapping --------------------------------------------------------------------------------------------------------------------
def padpi_btn_ok(action, btn):
    if action == "stick":
        return btn in ("", "left", "right")
    return btn == "" or btn in dict(PADPI_BUTTONS)


def padpi_map():
    """{action: button} – from CFG["padpi_map"] («action:button,…»), empty = the standard (MWPad)"""
    raw = str(CFG.get("padpi_map") or "").strip()
    if not raw:
        return dict(PADPI_DEFAULT_MAP)
    m = {}
    for it in raw.split(","):
        a, _s, b = it.partition(":")
        a, b = a.strip(), b.strip()
        if a in PADPI_ACTIONS and a not in m and padpi_btn_ok(a, b):
            if b and a != "stick" and b in [v for k, v in m.items() if k != "stick"]:
                b = ""                                      # a button has one action at most
            m[a] = b
    for a in PADPI_ACTIONS:                                 # actions of a later version: their standard if the button is free
        if a not in m:
            d = PADPI_DEFAULT_MAP.get(a, "")
            m[a] = d if a == "stick" or d not in [v for k, v in m.items() if k != "stick"] else ""
    return m


def _padpi_map_save(m):
    CFG["padpi_map"] = ",".join("%s:%s" % (a, m.get(a, "")) for a in PADPI_ACTIONS)
    if m == PADPI_DEFAULT_MAP:
        CFG["padpi_map"] = ""
    save_settings()


def padpi_set_map(action, btn):
    """one action onto a button (another action on the same button loses it) -> (ok, error)"""
    action, btn = str(action or ""), str(btn or "")
    if action not in PADPI_ACTIONS:
        return False, "unknown action"
    if not padpi_btn_ok(action, btn):
        return False, "invalid value"
    m = padpi_map()
    if btn and action != "stick":
        for a in PADPI_ACTIONS:
            if a != "stick" and a != action and m.get(a) == btn:
                m[a] = ""
    m[action] = btn
    _padpi_map_save(m)
    return True, ""


def padpi_reset_map():
    CFG["padpi_map"] = ""
    save_settings()
    return True, ""


def padpi_action_of(btn):
    for a, b in padpi_map().items():
        if a != "stick" and b == btn:
            return a
    return ""


# ---- the actions (only these - never the protection) ----------------------------------------------------------------------------------
def _padpi_light(name):
    cur = CFG.get("light_" + name, "off")
    if cur == "on":
        prev = PADPI["light_prev"].get(name) or "off"
        ok, _e = light_set(name, prev if prev != "on" else "off")
        return ok, "off"
    PADPI["light_prev"][name] = cur
    ok, _e = light_set(name, "on")
    return ok, "on"


def padpi_do(action, who="controller"):
    """one action of the controller -> (ok, rumble kind or ""); the head only through move_camera / stick_camera (limits, Not-Halt)"""
    if action not in PADPI_ACTIONS or action == "stick":
        return False, ""
    if action in ("center", "up", "down", "left", "right"):
        return bool(move_camera(action, 3.0, PADPI_WHO if who == "controller" else who)), ("tap" if action == "center" else "")
    if action in ("light", "ir"):
        ok, st = _padpi_light("white" if action == "light" else "ir")
        log_event("sys", "Game controller: %s light %s" % ("white" if action == "light" else "infrared", st))
        return ok, "on" if st == "on" else "off"
    if action == "photo":
        if CFG.get("sim_on"):
            return False, ""
        w = WATCH_REF.get("w")
        nm = quick_photo(getattr(w, "frame_out", None) if w is not None else None)
        return bool(nm), "photo" if nm else ""
    if action == "video":
        if CFG.get("sim_on"):
            return False, ""
        on = quick_rec()
        return True, "on" if on else "off"
    if action == "follow":
        on = not (CFG.get("track_person") or CFG.get("track_motion"))
        follow_set(on, who)
        return True, "on" if on else "off"
    if action == "patrol":
        on = not CFG.get("patrol")
        ok, _e = set_cfg("patrol", on)
        if ok:
            log_event("patrol", "Patrol %s (%s)" % ("ON" if on else "OFF", who))
        return bool(ok), ("on" if on else "off") if ok else ""
    return False, ""


# ---- input events -------------------------------------------------------------------------------------------------------------------
def _padpi_norm(code, v):
    lo, hi = PADPI["abs"].get(code, (0, 255))
    if hi <= lo:
        return 0.0
    x = (2.0 * (v - lo) / (hi - lo)) - 1.0
    return max(-1.0, min(1.0, x))


def _padpi_press(btn):
    PADPI["down"][btn] = time.time()
    PADPI["last"] = btn
    a = padpi_action_of(btn)
    if not a:
        return ""
    try:
        ok, kind = padpi_do(a)
    except Exception as e:
        log_event("sys", ("Game controller: %s: %s" % (a, e))[:160])
        ok, kind = False, ""
    if ok and kind:
        padpi_rumble(kind)
    if a in ("up", "down", "left", "right"):
        PADPI["rep_t"] = time.time() + 0.35                # held: repeat after a short pause
    return a


def padpi_event(etype, code, value):
    """one input_event; returns the action that was done ("" = none)"""
    for h in PADPI_EVENT_HOOKS:
        r = h(etype, code, value)
        if r is not None:
            return r
    if etype == EV_KEY and code in PADPI_KEYS:
        b = PADPI_KEYS[code]
        if value == 1:
            return _padpi_press(b)
        if value == 0:
            PADPI["down"].pop(b, None)
        return ""
    if etype == EV_ABS:
        if code in (ABS_HAT0X, ABS_HAT0Y):
            ax = "x" if code == ABS_HAT0X else "y"
            old, PADPI["hat"][ax] = PADPI["hat"][ax], int(value)
            neg, pos = ("left", "right") if ax == "x" else ("up", "down")
            for b, on in ((neg, value < 0), (pos, value > 0)):
                if not on:
                    PADPI["down"].pop(b, None)
            if value != old and value != 0:
                return _padpi_press(neg if value < 0 else pos)
            return ""
        PADPI["axes"][code] = _padpi_norm(code, value)
    return ""


def padpi_feed(data):
    """raw bytes of /dev/input/eventN -> the events (a test can feed the same bytes)"""
    done = []
    for i in range(0, len(data) - PADPI_EV_SIZE + 1, PADPI_EV_SIZE):
        _s, _u, et, code, val = _pst.unpack_from(PADPI_EV_FMT, data, i)
        evs = [(et, code, val)]
        for h in PADPI_RAW_HOOKS:
            r = h(et, code, val)
            if r is not None:
                evs = r
                break
        for e in evs:
            a = padpi_event(*e)
            if a:
                done.append(a)
    return done


def padpi_stick():
    """the head stick (x right +, y up +) after the dead zone"""
    s = padpi_map().get("stick") or ""
    if not s:
        return 0.0, 0.0
    cx, cy = (ABS_X, ABS_Y) if s == "left" else (ABS_RX, ABS_RY)
    x, y = PADPI["axes"].get(cx, 0.0), -PADPI["axes"].get(cy, 0.0)
    m = math.hypot(x, y)
    if m <= PADPI_DEAD:
        return 0.0, 0.0
    k = min(1.0, (m - PADPI_DEAD) / (1.0 - PADPI_DEAD)) / m
    return x * k, y * k


def padpi_tick(now=None):
    """10 times a second while the stick is out: the head moves; held ✚ repeats. Returns True while something moves."""
    now = now or time.time()
    if any([h(now) for h in PADPI_TICK_HOOKS]):
        return False
    x, y = padpi_stick()
    moving = False
    if x or y:
        stick_camera(x, y, float(CFG.get("padpi_speed") or 40.0), PADPI_WHO)
        PADPI["stick_on"] = moving = True
    elif PADPI["stick_on"]:
        PADPI["stick_on"] = False
        stick_camera(0.0, 0.0, 30.0, PADPI_WHO)         # released: the head stops (no lead)
    held = [b for b in ("up", "down", "left", "right") if b in PADPI["down"]]
    if held:
        moving = True
        if now >= PADPI["rep_t"]:
            a = padpi_action_of(held[0])
            if a in ("up", "down", "left", "right"):
                move_camera(a, 3.0, PADPI_WHO)
            PADPI["rep_t"] = now + 0.15
    return moving


# ---- the device: find, open, vibration, light bar, battery ---------------------------------------------------------------------------
def padpi_is_pad(name):
    low = str(name or "").lower()
    if "motion" in low or "touchpad" in low:
        return False
    return any(k in low for k in ("dualsense", "wireless controller", "dualshock"))


def padpi_find(base="/sys/class/input"):
    """(/dev/input/eventN, name, sys folder of the input device) of the controller or None"""
    try:
        names = sorted(os.listdir(base), key=lambda n: int(n[5:]) if n[5:].isdigit() else 0)
    except OSError:
        return None
    other = None                                           # a PS5 / PS4 controller comes first (as always), then another one
    for n in names:
        if not n.startswith("event"):
            continue
        try:
            with open(os.path.join(base, n, "device", "name"), encoding="utf-8", errors="replace") as f:
                nm = f.read().strip()
        except OSError:
            continue
        if padpi_is_pad(nm):
            return "/dev/input/" + n, nm[:60], os.path.join(base, n, "device")
        if other is None and any(h(nm, os.path.join(base, n, "device")) for h in PADPI_DEV_HOOKS):
            other = ("/dev/input/" + n, nm[:60], os.path.join(base, n, "device"))
    return other


def _padpi_open(found):
    path, nm, sysd = found
    try:
        fd = os.open(path, os.O_RDWR | os.O_NONBLOCK | getattr(os, "O_NOCTTY", 0))   # never our controlling terminal (a tty would send SIGHUP)
        ff = True
    except PermissionError:
        try:
            fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | getattr(os, "O_NOCTTY", 0)); ff = False
        except OSError:
            PADPI["err"] = "No permission to read the controller (group «input»)."
            return False
    except OSError:
        return False
    PADPI.update(fd=fd, path=path, name=nm, sys=sysd, ff=ff and _pfc is not None, ff_id=-1, err="", axes={}, down={},
                 hat={"x": 0, "y": 0}, stick_on=False, led_ok=None, led_col=None, led_t=0.0, bat_t=0.0, rest=b"")
    PADPI["abs"] = {}
    for code in (ABS_X, ABS_Y, ABS_RX, ABS_RY, ABS_Z, ABS_RZ):
        try:
            buf = bytearray(24)
            _pfc.ioctl(fd, _padpi_eviocgabs(code), buf, True)
            _v, lo, hi, _f, _fl, _r = _pst.unpack("6i", bytes(buf))
            if hi > lo:
                PADPI["abs"][code] = (lo, hi)
        except Exception:
            pass
    for h in PADPI_OPEN_HOOKS:
        h(nm, sysd)
    log_event("sys", "Game controller connected: " + nm)
    padpi_rumble("on")
    return True


def _padpi_close(why=""):
    fd = PADPI.get("fd")
    if fd is not None:
        try:
            os.close(fd)
        except OSError:
            pass
        if why:
            log_event("sys", "Game controller disconnected")
    if PADPI.get("stick_on"):
        try:
            stick_camera(0.0, 0.0, 30.0, PADPI_WHO)
        except Exception as _qe:
            log_quiet("head.pad_stop", _qe)
    PADPI.update(fd=None, path="", name="", sys="", stick_on=False, down={}, axes={}, bat=None, charging=False, rest=b"")
    for h in PADPI_CLOSE_HOOKS:
        try:
            h(why)
        except Exception:
            pass


def padpi_rumble(kind):
    """a short vibration (force feedback FF_RUMBLE) – False when there is none"""
    if not CFG.get("padpi_rumble", True) or PADPI.get("fd") is None or not PADPI.get("ff") or _pfc is None:
        return False
    s, w, ms = PADPI_RUMBLE.get(kind) or PADPI_RUMBLE["tap"]
    try:
        eff = _PadFFEffect()
        eff.type = FF_RUMBLE; eff.id = PADPI.get("ff_id", -1); eff.replay.length = ms
        eff.u.rumble.strong_magnitude = s; eff.u.rumble.weak_magnitude = w
        _pfc.ioctl(PADPI["fd"], EVIOCSFF, eff, True)
        PADPI["ff_id"] = eff.id
        os.write(PADPI["fd"], _pst.pack(PADPI_EV_FMT, 0, 0, EV_FF, eff.id, 1))
        return True
    except OSError:
        PADPI["ff"] = False                                  # the driver has no force feedback: do not try again
        return False


def padpi_led_dir():
    if not PADPI.get("sys"):
        return ""
    inp = os.path.basename(os.path.realpath(PADPI["sys"]))
    p = "/sys/class/leds/%s:rgb:indicator" % inp
    return p if os.path.isdir(p) else ""


def padpi_led_state():
    if LED.get("alarm"):
        return "alarm"
    for h in PADPI_LED_HOOKS:
        k = h()
        if k in PADPI_LED_COL:
            return k
    return "armed" if CFG.get("armed") else "off"


def padpi_led_tick(now):
    if not CFG.get("padpi_led", True) or PADPI.get("led_ok") is False or now - PADPI["led_t"] < 2.0:
        return
    PADPI["led_t"] = now
    col = PADPI_LED_COL[padpi_led_state()]
    if col == PADPI["led_col"]:
        return
    d = padpi_led_dir()
    if not d:
        PADPI["led_ok"] = False
        return
    try:
        with open(os.path.join(d, "multi_intensity"), "w") as f:
            f.write("%d %d %d" % col)
        with open(os.path.join(d, "brightness"), "w") as f:
            f.write("255")
        PADPI.update(led_ok=True, led_col=col)
    except OSError:
        PADPI["led_ok"] = False


def padpi_battery(now=None):
    now = now or time.time()
    if now - PADPI["bat_t"] < 30.0 or not PADPI.get("sys"):
        return PADPI["bat"]
    PADPI["bat_t"] = now
    caps = glob.glob(os.path.join(PADPI["sys"], "device", "power_supply", "*", "capacity"))
    caps = caps or glob.glob("/sys/class/power_supply/ps-controller-battery-*/capacity") or glob.glob("/sys/class/power_supply/sony_controller_battery_*/capacity")
    for c in caps[:1]:
        try:
            PADPI["bat"] = max(0, min(100, int(open(c).read().strip())))
            st = open(os.path.join(os.path.dirname(c), "status")).read().strip().lower()
            PADPI["charging"] = st in ("charging", "full")
        except (OSError, ValueError):
            pass
    return PADPI["bat"]


def _padpi_loop():
    seen_err = ""
    while True:
        try:
            if not CFG.get("padpi_on", True) or _pfc is None:
                if PADPI.get("fd") is not None:
                    _padpi_close("off")
                time.sleep(3.0)
                continue
            if PADPI.get("fd") is None:
                f = padpi_find()
                if not f or not _padpi_open(f):
                    if PADPI["err"] and PADPI["err"] != seen_err:
                        seen_err = PADPI["err"]; log_event("sys", "Game controller: " + seen_err)
                    time.sleep(3.0)
                    continue
            moving = PADPI["stick_on"] or any(b in PADPI["down"] for b in ("up", "down", "left", "right"))
            wait = 0.1 if moving else 1.0
            for h in PADPI_WAIT_HOOKS:
                w_ = h(moving)
                if w_ is not None:
                    wait = min(wait, max(0.001, float(w_)))
            r, _w, _x = _psel.select([PADPI["fd"]], [], [], wait)
            if r:
                try:
                    data = os.read(PADPI["fd"], PADPI_EV_SIZE * 64)
                except BlockingIOError:
                    data = b""
                if r and not data:
                    raise OSError("gone")
                data = PADPI.get("rest", b"") + data
                n = len(data) - len(data) % PADPI_EV_SIZE      # whole events only (the rest waits for the next read)
                PADPI["rest"] = data[n:]
                padpi_feed(data[:n])
            now = time.time()
            padpi_tick(now)
            padpi_led_tick(now)
            padpi_battery(now)
        except OSError:
            _padpi_close("gone")
            time.sleep(1.0)
        except Exception as e:
            log_event("sys", ("Game controller: %s" % e)[:160])
            _padpi_close("error")
            time.sleep(3.0)


def padpi_start():
    """the reader in the background - only in the running program, never in the test version beside the real MoveEye"""
    if PADPI["thread"] is not None or _pfc is None or globals().get("TESTV_ENV") == "side":
        return False
    if WATCH_REF.get("w") is None:
        return False
    PADPI["thread"] = threading.Thread(target=_padpi_loop, daemon=True, name="padpi")
    PADPI["thread"].start()
    return True


_rest_tick_padpi = rest_tick


# wraps: rest_tick
def rest_tick():                                               # + 639zzzzzzzzx: start the controller reader once (after the old tick)
    _rest_tick_padpi()
    if PADPI["thread"] is None:
        try:
            padpi_start()
        except Exception as e:
            log_event("sys", ("Game controller: %s" % e)[:160])


# ---- Bluetooth: pair / unpair (bluetoothctl like the loudspeaker, part 250 - without root) --------------------------------------------
def _padpi_bt_pads():
    return [d for d in bt_list() if padpi_is_pad(d.get("name")) or any(h(d) for h in PADPI_BT_HOOKS)]


def _padpi_msg(k, err=False):
    PADPI.update(msg=k, msg_err=err)


def _padpi_pair_one(mac):
    """pair, trust and connect this one (the address never leaves this part)"""
    _padpi_msg("Please wait …")
    if not bt_info(mac)["paired"]:
        _btctl("--agent", "NoInputNoOutput", "pair", mac, timeout=30)
        if not bt_info(mac)["paired"]:
            _btctl("pair", mac, timeout=30)
    _btctl("trust", mac, timeout=8)
    if not bt_info(mac)["connected"]:
        _btctl("connect", mac, timeout=25)
    info = bt_info(mac)
    if info["paired"] and info["connected"]:
        _padpi_msg("Controller paired and connected")
        log_event("sys", "Game controller paired: " + str(info.get("name") or "")[:40])
    else:
        _padpi_msg("Pairing failed – try again.", True)


def _padpi_pair_work(mac=None):
    try:
        if mac:                                              # chosen from several
            return _padpi_pair_one(mac)
        _padpi_msg("Searching for the controller …")
        _btctl("power", "on", timeout=8)
        _btctl("pairable", "on", timeout=8)
        pads = []
        for _round in range(3):
            if not BT["scanning"]:
                bt_scan(10)
            t0 = time.time()
            while BT["scanning"] and time.time() - t0 < 30:
                time.sleep(0.5)
            pads = [d for d in _padpi_bt_pads()]
            pads.sort(key=lambda d: (d["connected"], d["paired"]))  # a new one (not paired yet) first
            if pads and (not pads[0]["paired"] or _round):          # only an old one there: look once more for a new one
                break
        if not pads:
            _padpi_msg("No controller found – hold PS + Create until the bar blinks and try again.", True)
            return
        new = [d for d in pads if not d["paired"]] or [d for d in pads if not d["connected"]]
        if len(new) > 1:                                     # several: the owner chooses (only names go out)
            PADPI["found"] = [(d["mac"], str(d.get("name") or "")[:40]) for d in new[:8]]
            _padpi_msg("Several controllers found – choose one.")
            return
        _padpi_pair_one(pads[0]["mac"])
    except Exception as e:
        _padpi_msg("Pairing failed – try again.", True)
        log_event("sys", ("Game controller pairing: %s" % type(e).__name__)[:160])   # never the text: it could hold the address
    finally:
        PADPI["pairing"] = False


def padpi_pair_pick(i):
    """one of several found controllers (number in PADPI["found"])"""
    try:
        i = int(i)
        mac = PADPI["found"][i][0] if i >= 0 else None
    except (TypeError, ValueError, IndexError):
        mac = None
    if not mac or PADPI["pairing"]:
        return False, "invalid value"
    PADPI.update(pairing=True, found=[])
    threading.Thread(target=_padpi_pair_work, args=(mac,), daemon=True, name="padpi-pair").start()
    return True, ""


def padpi_pair():
    if not bt_available():
        return False, "bluetoothctl is missing (sudo apt install bluez)"
    if not PADPI["pairing"]:
        PADPI.update(pairing=True, found=[])
        _padpi_msg("Searching for the controller …")
        threading.Thread(target=_padpi_pair_work, daemon=True, name="padpi-pair").start()
    return True, ""


def padpi_unpair():
    if not bt_available():
        return False, "bluetoothctl is missing (sudo apt install bluez)"
    n = 0
    pads = [d for d in _padpi_bt_pads() if d["paired"] or d["connected"]]
    for d in [d for d in pads if d["connected"]] or pads:     # several paired: only the connected one goes, the others stay paired
        _btctl("disconnect", d["mac"], timeout=10)
        _btctl("remove", d["mac"], timeout=10)
        n += 1
    _padpi_close("removed" if n else "")
    _padpi_msg("Controller removed" if n else "No paired controller", not n)
    if n:
        log_event("sys", "Game controller unpaired")
    return True, ""


# ---- state and settings for the page and the window -----------------------------------------------------------------------------------
def padpi_speed_name():
    v = float(CFG.get("padpi_speed") or 40.0)
    return min(PADPI_SPEEDS, key=lambda s: abs(s[1] - v))[0]


def padpi_state(L=None):
    L = norm_lang(L or CFG.get("lang"))
    t = lambda k: _padpi_t(k, L)
    con = PADPI.get("fd") is not None
    bat = padpi_battery() if con else None
    line = (t("Connected") + ": " + (PADPI.get("name") or "DualSense")) if con else t("not connected")
    if bat is not None:
        line += " · " + t("Battery") + " %d %%" % bat + (" (" + t("charging") + ")" if PADPI.get("charging") else "")
    notes = []
    if _pfc is None:
        notes.append(t("Only on Linux (Raspberry Pi)"))
    if PADPI.get("err"):
        notes.append(t(PADPI["err"]))
    if con and CFG.get("padpi_led", True) and PADPI.get("led_ok") is False:
        notes.append(t("No permission for the light bar (needs a rule as root) – buttons and vibration work."))
    if con and CFG.get("padpi_rumble", True) and not PADPI.get("ff"):
        notes.append(t("Vibration: not available"))
    m = padpi_map()
    st = {"ok": True, "on": bool(CFG.get("padpi_on", True)), "rumble": bool(CFG.get("padpi_rumble", True)), "led": bool(CFG.get("padpi_led", True)),
            "speed": padpi_speed_name(), "connected": con, "battery": bat, "line": line, "notes": notes, "pairing": bool(PADPI["pairing"]),
            "msg": t(PADPI["msg"]) if PADPI["msg"] else "", "msg_err": bool(PADPI["msg_err"]), "map": m,
            "standard": m == PADPI_DEFAULT_MAP, "found": [n for _m, n in PADPI["found"]],
            "actions": [[a, t(PADPI_ACT_TEXT[a])] for a in PADPI_ACTIONS],
            "buttons": [["", "– " + t("none") + " –"]] + [list(b) for b in PADPI_BUTTONS],
            "sticks": [["", "– " + t("none") + " –"]] + [[k, t(v)] for k, v in PADPI_STICKS],
            "speeds": [[k, t(k)] for k, _v in PADPI_SPEEDS],
            "t": {k: t(k) for k in ("Game controller", "Pair controller", "Unpair", "pad-what", "pad-guide", "pad-one", "pad-led",
                                     "Use the controller", "Vibrate on actions", "Light bar shows the protection", "Head speed",
                                     "Button mapping", "Back to standard", "Several controllers found – choose one.", "The controller never switches the protection on or off.")}}
    for h in PADPI_STATE_HOOKS:
        try:
            h(st, L)
        except Exception as e:
            log_event("sys", ("Game controller: state: %s" % e)[:160])
    return st


def padpi_api(d):
    """POST /api/padpi -> (ok, error); never touches the protection"""
    d = d or {}
    a = str(d.get("action") or "")
    if a in ("on", "rumble", "led"):
        CFG["padpi_" + a] = bool(d.get("on"))
        save_settings()
        if a == "on" and not CFG["padpi_on"]:
            _padpi_close("off")
        return True, ""
    if a == "speed":
        v = dict(PADPI_SPEEDS).get(str(d.get("speed") or ""))
        if v is None:
            return False, "invalid value"
        CFG["padpi_speed"] = v; save_settings()
        return True, ""
    if a == "map":
        return padpi_set_map(d.get("act"), d.get("btn"))
    if a == "reset":
        return padpi_reset_map()
    if a == "pair":
        return padpi_pair()
    if a == "pick":
        return padpi_pair_pick(d.get("i"))
    if a == "unpair":
        return padpi_unpair()
    for h in PADPI_API_HOOKS:
        r = h(d)
        if r is not None:
            return r
    return False, "unknown action"


# ---- web: /api/padpi (only the administrator) and the card «Game controller» --------------------------------------------------------
# ROLE_HOOKS (P8e): früher Hülle um role_allows - ROLE_NEXT = nicht meine Adresse, der nächste Eintrag / Teil 040 entscheidet
def _ra_639zzzzzzzzx_controller_pi(role, path, method, d, perms=None):           # + 639zzzzzzzzx: only the administrator
    if role != "admin" and path in PADPI_PATHS:
        return False
    return ROLE_NEXT


ROLE_HOOKS.append(_ra_639zzzzzzzzx_controller_pi)


def _639zzzzzzzzx_routes(app, reply, body):                    # + 639zzzzzzzzx: /api/padpi (GET state, POST actions)
    from flask import request, g

    @app.route("/api/padpi", methods=["GET", "POST"])
    def api_padpi():
        d = body() if request.method == "POST" else {}
        L = norm_lang(request.args.get("lang") or d.get("lang") or CFG.get("lang"))
        if getattr(g, "role", "admin") != "admin" or getattr(g, "appkey", None) or CFG.get("lock_on"):
            return reply({"ok": False, "error": tr("Only for the administrator", L)}, 403)
        if request.method == "POST":
            ok, err = padpi_api(d)
            st = padpi_state(L)
            st.update(ok=ok, error=tr(err, L) if err else None)
            return reply(st, 200 if ok else 400)
        return reply(padpi_state(L))


ROUTE_HOOKS.append(_639zzzzzzzzx_routes)                  # Phase 2 (P8a): the web routes of this part, in part order (550)


SECTIONS.append(PADPI_SECTION)
SECTIONS_OWN_CONTENT.add(PADPI_SECTION)
MENU_TITLES.setdefault(PADPI_SECTION, PADPI_SECTION)
TK_SUB_ICONS[PADPI_SECTION] = "🎮"
SIMPLE_SECTIONS.add(PADPI_SECTION)
_PADPI_ROW = ("d:padpi", ("PS5-Controller direkt am Pi: Kopf, Licht, Foto, Video", "Manette PS5 directement sur le Pi : tête, lumière, photo, vidéo",
                          "Controller PS5 direttamente sul Pi: testa, luce, foto, video", "Controller PS5 directamain al Pi: chau, glisch, foto, video"),
              "PS5 controller directly on the Pi: head, light, photo, video")
try:                                                     # 639zzzg «Mehr-Stil»: the row in «Bedienung & Anzeigen» after «Tasten»
    _DX_MS.setdefault(_PADPI_ROW[0], _PADPI_ROW[1]); _DX_EN.setdefault(_PADPI_ROW[0], _PADPI_ROW[2])
    DE.setdefault(_PADPI_ROW[0], _PADPI_ROW[1][0])
    for _i, _L in enumerate(("fr", "it", "rm")):
        TRX[_L].setdefault(_PADPI_ROW[0], _PADPI_ROW[1][_i + 1])
    for _grp, _items in (MS_PAGES or {}).get("settings", []):
        _ix = [n for n, it in enumerate(_items) if it and it[0] in ("sec:Buttons", "sec:Extra display", "sec:Status LED")]
        if _ix and not any(it and it[0] == "sec:" + PADPI_SECTION for it in _items):
            _items.insert(_ix[-1] + 1, ["sec:" + PADPI_SECTION, _PADPI_ROW[0], ""])
except NameError:
    pass
for _g in TK_GROUPS:
    if _g[0] == "lightsound" and PADPI_SECTION not in _g[2]:
        _g[2].append(PADPI_SECTION)

PADPI_JS = r"""
<script>
(function () {
  try { const D = /*PADPIDE*/{}; if (typeof I18N !== "undefined") for (const L in D) if (I18N[L]) for (const k in D[L]) if (!(k in I18N[L])) I18N[L][k] = D[L][k]; } catch (e) {}
  const L = () => (typeof LANG !== "undefined" ? LANG : "en");
  const E = (tag, cls, text) => { const x = document.createElement(tag); if (cls) x.className = cls; if (text != null) x.textContent = text; return x; };
  let BOX = null, TM = null;
  const P = d => fetch("/api/padpi", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(Object.assign({lang: L()}, d))}).then(r => r.json());
  function sel(opts, val, on) { const s = E("select"); opts.forEach(o => { const op = E("option", "", o[1]); op.value = o[0]; s.appendChild(op); }); s.value = val || ""; s.onchange = () => on(s.value); return s; }
  function show(j) {
    if (!BOX || !j || !j.t) return;
    const t = j.t, q = s => BOX.querySelector(s);
    q(".pp-what").textContent = t["pad-what"];
    q(".pp-line").textContent = "🎮 " + (j.line || "");
    q(".pp-notes").textContent = (j.notes || []).map(x => "⚠ " + x).join("\n");
    const px = q(".pp-ps5"); px.style.display = j.ps5 ? "" : "none";
    if (j.ps5) { px.querySelector(".pp-ps5-line").textContent = "🎮 " + j.ps5.line; px.querySelector(".pp-ps5-help").textContent = j.ps5.help; px.className = "pp-box pp-ps5 " + j.ps5.state; }
    q(".pp-pair").textContent = "🎮 " + t["Pair controller"]; q(".pp-pair").disabled = !!j.pairing;
    q(".pp-unpair").textContent = t["Unpair"]; q(".pp-unpair").disabled = !!j.pairing;
    q(".pp-guide").textContent = t["pad-guide"]; q(".pp-one").textContent = t["pad-one"];
    const m = q(".pp-msg"); m.textContent = j.error ? "⚠ " + j.error : j.msg ? (j.pairing ? "⏳ " : j.msg_err ? "⚠ " : "✓ ") + j.msg : ""; m.className = "pp-msg " + ((j.error || j.msg_err) ? "err" : "mut");
    [["on", "Use the controller"], ["rumble", "Vibrate on actions"], ["led", "Light bar shows the protection"]].forEach(([k, lb]) => {
      q(".pp-c-" + k).checked = !!j[k]; q(".pp-l-" + k).textContent = t[lb]; });
    q(".pp-ledhint").textContent = t["pad-led"];
    q(".pp-sp-l").textContent = t["Head speed"];
    const sp = q(".pp-sp"); if (!sp.firstChild) { sp.appendChild(sel(j.speeds, j.speed, v => act({action: "speed", speed: v}))); } else sp.firstChild.value = j.speed;
    q(".pp-map-t").textContent = t["Button mapping"];
    const tb = q(".pp-map"); tb.textContent = "";
    j.actions.forEach(([a, lb]) => { const tr = E("tr"), c1 = E("td", "", lb), c2 = E("td");
      c2.appendChild(sel(a === "stick" ? j.sticks : j.buttons, j.map[a], v => act({action: "map", act: a, btn: v}))); tr.append(c1, c2); tb.appendChild(tr); });
    q(".pp-reset").textContent = "↺ " + t["Back to standard"]; q(".pp-reset").disabled = !!j.standard;
    q(".pp-never").textContent = "🛡 " + t["The controller never switches the protection on or off."];
    const fd = q(".pp-found"); fd.textContent = "";           // several found: one button each
    if (!j.pairing) (j.found || []).forEach((n, i) => { const b = E("button", "sec", "🎮 " + n + (j.found.length > 1 ? " (" + (i + 1) + ")" : "")); b.type = "button"; b.onclick = () => act({action: "pick", i: i}); fd.appendChild(b); });
    (window.padPiHooks || []).forEach(h => { try { h(j, BOX, act, E); } catch (e) {} });   // later parts (639zzzzzzzzxu)
    wake(j.fast ? 500 : j.pairing || (j.ps5 && j.ps5.state === "on") ? 1500 : 4000);
  }
  const load = () => fetch("/api/padpi?lang=" + L(), {cache: "no-store"}).then(r => r.json()).then(show).catch(() => {});
  function wake(ms) { clearTimeout(TM); TM = setTimeout(() => { if (BOX && BOX.offsetParent !== null && !document.hidden) load(); else wake(5000); }, ms); }
  async function act(d) { try { show(await P(d)); } catch (e) {} }
  window.padPiPanel = function (d) {
    if (d.querySelector("#padpipanel")) return;
    BOX = E("div", "auxbox"); BOX.id = "padpipanel";
    const css = E("style");
    css.textContent = "#padpipanel .pp-notes,#padpipanel .pp-msg{white-space:pre-wrap;margin:6px 0}#padpipanel .btns{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px}" +
      "#padpipanel .btns button{flex:1 1 140px;min-height:44px}#padpipanel label{display:flex;gap:8px;align-items:center;margin-top:8px}" +
      "#padpipanel table{width:100%;border-collapse:collapse;margin-top:4px}#padpipanel td{padding:3px 4px}#padpipanel td select{width:100%}" +
      "#padpipanel .pp-line{font-weight:600;margin-top:6px}#padpipanel .pp-box{border:1px solid var(--line);border-radius:10px;padding:8px 10px;margin-top:8px}" +
      "#padpipanel .pp-ps5-line{font-weight:600}#padpipanel .pp-ps5.on{border-color:#3b82f6}";
    BOX.appendChild(css);
    BOX.appendChild(E("div", "mut pp-what"));
    BOX.appendChild(E("div", "pp-line"));
    BOX.appendChild(E("div", "mut pp-notes"));
    const p5 = E("div", "pp-box pp-ps5"); p5.style.display = "none"; p5.append(E("div", "pp-ps5-line"), E("div", "mut pp-ps5-help")); BOX.appendChild(p5);
    const gb = E("div", "pp-box"); gb.append(E("div", "pp-guide"), E("div", "mut pp-one"));
    const bb = E("div", "btns"), b1 = E("button", "pp-pair"), b2 = E("button", "sec pp-unpair"); b1.type = b2.type = "button";
    b1.onclick = () => act({action: "pair"}); b2.onclick = () => act({action: "unpair"}); bb.append(b1, b2); gb.appendChild(bb);
    gb.append(E("div", "pp-msg mut"), E("div", "btns pp-found")); BOX.appendChild(gb);
    ["on", "rumble", "led"].forEach(k => { const l = E("label"), c = E("input", "pp-c-" + k); c.type = "checkbox";
      c.onchange = () => act({action: k, on: c.checked}); l.append(c, E("span", "pp-l-" + k)); BOX.appendChild(l); });
    BOX.appendChild(E("div", "mut pp-ledhint"));
    const sl = E("label"); sl.append(E("span", "pp-sp-l"), E("span", "pp-sp")); BOX.appendChild(sl);
    const mt = E("b", "pp-map-t"); mt.style.display = "block"; mt.style.marginTop = "10px"; BOX.appendChild(mt);
    const tbl = E("table"), tbody = E("tbody", "pp-map"); tbl.appendChild(tbody); BOX.appendChild(tbl);
    const rb = E("div", "btns"), r1 = E("button", "sec pp-reset"); r1.type = "button"; r1.onclick = () => act({action: "reset"}); rb.appendChild(r1); BOX.appendChild(rb);
    BOX.appendChild(E("div", "mut pp-never"));
    d.appendChild(BOX); load();
  };
})();
</script>
"""
_PADPI_GRP = '{sec: "Status LED", title: "Status LED & buttons", ic: "🔴"}, '
if '{sec: "Game controller"' not in WEB_PAGE:
    _pp_anchor = _PADPI_GRP if _PADPI_GRP in WEB_PAGE else '{sec: "Device & help", title: "Device & help", ic: "🧭"}, '
    WEB_PAGE = WEB_PAGE.replace(_pp_anchor, _pp_anchor + '{sec: "Game controller", title: "Game controller", ic: "🎮"}, ', 1)
_PADPI_SEC = 'if (sec.id === "Developer") devExtras(d);'
if _PADPI_SEC in WEB_PAGE and "window.padPiPanel) padPiPanel(d)" not in WEB_PAGE:
    WEB_PAGE = WEB_PAGE.replace(_PADPI_SEC, _PADPI_SEC + '\n    if (sec.id === "Game controller" && window.padPiPanel) padPiPanel(d);   // 639zzzzzzzzx', 1)
_PADPI_DE = {"de": {"Game controller": DE.get("Game controller")}}
for _L in ("fr", "it", "rm"):
    _PADPI_DE[_L] = {"Game controller": TRX[_L].get("Game controller")}
WEB_PAGE = WEB_PAGE.replace("</body>", PADPI_JS.replace("/*PADPIDE*/{}", "/*PADPIDE*/" + json.dumps(_PADPI_DE, ensure_ascii=False), 1) + "</body>", 1)


# ---- window (Tkinter): the same under Einstellungen → Bedienung & Anzeigen → Game-Controller ------------------------------------------------
_padpi_tk_build_section_base = App._build_section


def _padpi_tk_build_section(self, sec, sbody, settings_parent=None):
    _padpi_tk_build_section_base(self, sec, sbody, settings_parent)
    if sec != PADPI_SECTION:
        return
    try:
        _padpi_tk_panel(self, sbody)
    except Exception as e:
        log_event("sys", ("Window: game controller section: %s" % e)[:160])


def _padpi_tk_panel(app, sbody):
    s0 = padpi_state()
    t = s0["t"]
    ttk.Label(sbody, text=t["pad-what"], style="Mut.TLabel", wraplength=330, justify="left").pack(anchor="w")
    line = ttk.Label(sbody, text="", wraplength=330, justify="left"); line.pack(anchor="w", pady=(6, 0))
    notes = ttk.Label(sbody, text="", style="Mut.TLabel", wraplength=330, justify="left"); notes.pack(anchor="w")
    p5 = ttk.Label(sbody, text="", wraplength=330, justify="left"); p5.pack(anchor="w", pady=(6, 0))
    p5h = ttk.Label(sbody, text="", style="Mut.TLabel", wraplength=330, justify="left"); p5h.pack(anchor="w")
    ttk.Label(sbody, text=t["pad-guide"], wraplength=330, justify="left").pack(anchor="w", pady=(6, 0))
    ttk.Label(sbody, text=t["pad-one"], style="Mut.TLabel", wraplength=330, justify="left").pack(anchor="w")
    bf = ttk.Frame(sbody); bf.pack(fill="x", pady=(6, 0))
    W = {}
    msg = ttk.Label(sbody, text="", style="Mut.TLabel", wraplength=330, justify="left")

    def act(**kw):
        ok, err = padpi_api(kw)
        j = padpi_state()
        if err:
            j["msg"], j["msg_err"] = tr(err), True
        paint(j)
        app.root.after(1500, tick)

    W["pair"] = ttk.Button(bf, text="🎮 " + t["Pair controller"], command=lambda: act(action="pair"))
    W["unpair"] = ttk.Button(bf, text=t["Unpair"], style="Sec.TButton", command=lambda: act(action="unpair"))
    W["pair"].pack(side="left", expand=True, fill="x", padx=(0, 4)); W["unpair"].pack(side="left", expand=True, fill="x")
    msg.pack(anchor="w", pady=(4, 0))
    ff = ttk.Frame(sbody); ff.pack(fill="x")
    fsig = [None]

    def found(L):
        if fsig[0] == L:
            return
        fsig[0] = list(L)
        for w in list(ff.winfo_children() or []):
            w.destroy()
        for i, n in enumerate(L):
            ttk.Button(ff, text="🎮 %s (%d)" % (n, i + 1), style="Sec.TButton", command=lambda i=i: act(action="pick", i=i)).pack(fill="x", pady=(2, 0))
    V = {}
    for k, lb in (("on", "Use the controller"), ("rumble", "Vibrate on actions"), ("led", "Light bar shows the protection")):
        V[k] = tk.BooleanVar(value=s0[k])
        ttk.Checkbutton(sbody, text=t[lb], variable=V[k], command=lambda k=k: act(action=k, on=V[k].get())).pack(anchor="w", pady=(4, 0))
    ttk.Label(sbody, text=t["pad-led"], style="Mut.TLabel", wraplength=330, justify="left").pack(anchor="w")
    sf = ttk.Frame(sbody); sf.pack(fill="x", pady=(6, 0))
    ttk.Label(sf, text=t["Head speed"]).pack(side="left")
    sp_names = dict(s0["speeds"]); sp_keys = {v: k for k, v in sp_names.items()}
    spv = tk.StringVar(value=sp_names.get(s0["speed"], ""))
    cb = ttk.Combobox(sf, textvariable=spv, values=[v for _k, v in s0["speeds"]], state="readonly", width=12)
    cb.pack(side="right")
    cb.bind("<<ComboboxSelected>>", lambda e: act(action="speed", speed=sp_keys.get(spv.get(), "normal")))
    ttk.Label(sbody, text=t["Button mapping"], font=("DejaVu Sans", 10, "bold")).pack(anchor="w", pady=(10, 2))
    grid = ttk.Frame(sbody); grid.pack(fill="x")
    grid.columnconfigure(1, weight=1)
    MV = {}
    for i, (a, lb) in enumerate(s0["actions"]):
        opts = s0["sticks"] if a == "stick" else s0["buttons"]
        names = dict(opts); keys = {v: k for k, v in names.items()}
        ttk.Label(grid, text=lb).grid(row=i, column=0, sticky="w", padx=(0, 6), pady=1)
        MV[a] = (tk.StringVar(value=names.get(s0["map"].get(a, ""), "")), names)
        c = ttk.Combobox(grid, textvariable=MV[a][0], values=[v for _k, v in opts], state="readonly", width=14)
        c.grid(row=i, column=1, sticky="ew", pady=1)
        c.bind("<<ComboboxSelected>>", lambda e, a=a, keys=keys: act(action="map", act=a, btn=keys.get(MV[a][0].get(), "")))
    W["reset"] = ttk.Button(sbody, text="↺ " + t["Back to standard"], style="Sec.TButton", command=lambda: act(action="reset"))
    W["reset"].pack(fill="x", pady=(6, 0))
    ttk.Label(sbody, text="🛡 " + t["The controller never switches the protection on or off."], style="Mut.TLabel", wraplength=330,
              justify="left").pack(anchor="w", pady=(6, 0))

    def paint(j):
        line.config(text="🎮 " + j["line"])
        notes.config(text="\n".join("⚠ " + n for n in j["notes"]))
        x5 = j.get("ps5") or {}
        p5.config(text=("🎮 " + x5["line"]) if x5 else ""); p5h.config(text=x5.get("help", ""))
        msg.config(text=(("⏳ " if j["pairing"] else "⚠ " if j["msg_err"] else "✓ ") + j["msg"]) if j["msg"] else "")
        found([] if j["pairing"] else j["found"])
        for k in ("on", "rumble", "led"):
            V[k].set(bool(j[k]))
        spv.set(sp_names.get(j["speed"], ""))
        for a, (var, names) in MV.items():
            var.set(names.get(j["map"].get(a, ""), ""))
        W["pair"].state(["disabled"] if j["pairing"] else ["!disabled"])
        W["unpair"].state(["disabled"] if j["pairing"] else ["!disabled"])
        W["reset"].state(["disabled"] if j["standard"] else ["!disabled"])

    def tick():
        try:
            if not line.winfo_exists():
                return
            j = padpi_state()
            paint(j)
            app.root.after(1500 if j["pairing"] or (j.get("ps5") or {}).get("state") == "on" else 4000, tick)
        except Exception:
            pass
    for h in PADPI_TK_HOOKS:
        try:
            h(app, sbody)
        except Exception as e:
            log_event("sys", ("Window: game controller section: %s" % e)[:160])
    paint(s0)
    app.root.after(400, tick)


# wraps: App._build_section
App._build_section = _padpi_tk_build_section


# ---- the manual: one paragraph at the end of «Kamera & Kopf» ----------------------------------------------------------------------
HELP_PADPI = {
    "de": '<p id="padpi-help"><b>🎮 Game-Controller direkt am Pi (Einstellungen → Bedienung & Anzeigen → Game-Controller, nur Administrator):</b> '
          'Einen PS5-Controller (DualSense) per Bluetooth direkt mit MoveEye koppeln – er steuert ohne Browser, auch wenn keine Seite offen ist. '
          '<b>Koppeln:</b> PS + Create gedrückt halten, bis die Leiste schnell blinkt, dann «🎮 Controller koppeln» (Web oder Fenster); MoveEye sucht, '
          'koppelt und vertraut ihm – danach genügt die PS-Taste. «Entkoppeln» löst ihn wieder. Angezeigt werden «verbunden» und der Akku in %. '
          '<b>Ab Werk</b> wie die Controller-Ansicht: linker Stick = Kopf drehen, L3 = Kopf zur Mitte, ✕ (A) = Licht weiss, ◯ (B) = Infrarot, □ (X) = Foto, '
          '△ (Y) = Folgen, R2 = Video Start / Stopp, L2 = Patrouille, ✚ = Kopf in kleinen Schritten. Jede Aktion lässt sich auf eine andere Taste legen, '
          '«Zurück auf Standard» stellt alles zurück. Der Controller hat Vorrang vor der Automatik (Folgen / Patrouille pausieren kurz, wie bei der '
          'Steuerung mit dem Handy); Not-Halt, Grenzen, Tempo und Transportmodus des Kopfs gelten immer. <b>Den Schutz schaltet der Controller nie '
          'ein oder aus.</b> Bei Aktionen vibriert er kurz; die Leiste zeigt grün = Schutz an, rot = Alarm, blau = Schutz aus (braucht Schreibrechte '
          'auf die Leiste – sonst meldet MoveEye das). Ohne Controller tut MoveEye nichts damit. <b>Hinweis:</b> Der DualSense merkt sich nur ein Gerät – '
          'zum Spielen an der PS5 dort neu koppeln (mit dem Kabel an die PS5).</p>',
    "en": '<p id="padpi-help"><b>🎮 Game controller directly on the Pi (Settings → Controls & displays → Game controller, administrator only):</b> '
          'pair a PS5 controller (DualSense) by Bluetooth directly with MoveEye – it steers without a browser, also when no page is open. '
          '<b>Pairing:</b> hold PS + Create until the light bar blinks quickly, then «🎮 Pair controller» (web or window); MoveEye searches, pairs and '
          'trusts it – afterwards the PS button is enough. «Unpair» removes it again. It shows «connected» and the battery in %. '
          '<b>By default</b> like the controller view: left stick = turn the head, L3 = head to the centre, ✕ (A) = white light, ◯ (B) = infrared, '
          '□ (X) = photo, △ (Y) = follow, R2 = video start / stop, L2 = patrol, ✚ = head in small steps. Every action can go onto another button, '
          '«Back to standard» resets everything. The controller comes before the automatic (follow / patrol pause briefly, like steering with the '
          'phone); emergency stop, limits, speed and transport mode of the head always apply. <b>The controller never switches the protection on or '
          'off.</b> It vibrates briefly on actions; the light bar shows green = protection on, red = alarm, blue = protection off (needs write access '
          'to the light bar – otherwise MoveEye says so). Without a controller MoveEye does nothing with it. <b>Note:</b> the DualSense remembers only '
          'one device – to play on the PS5 again, pair it there again (with the cable on the PS5).</p>',
    "fr": '<p id="padpi-help"><b>🎮 Manette de jeu directement sur le Pi (Réglages → Commandes et affichages → Manette de jeu, administrateur seulement) :</b> '
          'coupler une manette PS5 (DualSense) en Bluetooth directement avec MoveEye – elle commande sans navigateur, même si aucune page n’est ouverte. '
          '<b>Coupler :</b> maintiens PS + Create jusqu’à ce que la barre lumineuse clignote rapidement, puis « 🎮 Coupler la manette » (web ou fenêtre) ; '
          'MoveEye cherche, couple et lui fait confiance – ensuite la touche PS suffit. « Découpler » la retire. On voit « connectée » et la batterie en %. '
          '<b>Par défaut</b> comme la vue manette : stick gauche = tourner la tête, L3 = tête au centre, ✕ (A) = lumière blanche, ◯ (B) = infrarouge, '
          '□ (X) = photo, △ (Y) = suivre, R2 = vidéo démarrer / arrêter, L2 = patrouille, ✚ = tête par petits pas. Chaque action peut aller sur une autre '
          'touche, « Revenir au standard » remet tout. La manette passe avant l’automatisme (suivre / patrouille font une courte pause, comme avec le '
          'téléphone) ; arrêt d’urgence, limites, vitesse et mode transport de la tête s’appliquent toujours. <b>La manette n’active ni ne désactive '
          'jamais la protection.</b> Elle vibre brièvement lors des actions ; la barre montre vert = protection activée, rouge = alarme, bleu = protection '
          'désactivée (il faut le droit d’écrire sur la barre – sinon MoveEye le signale). Sans manette, MoveEye n’en fait rien. <b>Remarque :</b> la '
          'DualSense ne retient qu’un seul appareil – pour rejouer sur la PS5, recouple-la là-bas (avec le câble sur la PS5).</p>',
    "it": '<p id="padpi-help"><b>🎮 Controller di gioco direttamente sul Pi (Impostazioni → Comandi e indicatori → Controller di gioco, solo amministratore):</b> '
          'accoppiare un controller PS5 (DualSense) via Bluetooth direttamente con MoveEye – comanda senza browser, anche se nessuna pagina è aperta. '
          '<b>Accoppiare:</b> tieni premuti PS + Create finché la barra luminosa lampeggia veloce, poi «🎮 Accoppiare il controller» (web o finestra); '
          'MoveEye cerca, accoppia e lo considera affidabile – poi basta il tasto PS. «Disaccoppiare» lo rimuove. Si vedono «connesso» e la batteria in %. '
          '<b>Di fabbrica</b> come la vista controller: stick sinistro = girare la testa, L3 = testa al centro, ✕ (A) = luce bianca, ◯ (B) = infrarosso, '
          '□ (X) = foto, △ (Y) = seguire, R2 = video avvio / stop, L2 = pattuglia, ✚ = testa a piccoli passi. Ogni azione può andare su un altro tasto, '
          '«Tornare allo standard» ripristina tutto. Il controller ha la precedenza sull’automatismo (seguire / pattuglia fanno una breve pausa, come con '
          'il telefono); arresto d’emergenza, limiti, velocità e modalità trasporto della testa valgono sempre. <b>Il controller non attiva né disattiva '
          'mai la protezione.</b> Vibra brevemente alle azioni; la barra mostra verde = protezione attiva, rosso = allarme, blu = protezione spenta '
          '(serve il permesso di scrivere sulla barra – altrimenti MoveEye lo segnala). Senza controller MoveEye non fa nulla. <b>Nota:</b> il DualSense '
          'ricorda un solo dispositivo – per giocare di nuovo sulla PS5, riaccoppialo lì (con il cavo alla PS5).</p>',
    "rm": '<p id="padpi-help"><b>🎮 Controller da gieu directamain al Pi (Parameters → Commonds ed indicaturs → Controller da gieu, mo administratur):</b> '
          'colliar in controller PS5 (DualSense) per Bluetooth directamain cun MoveEye – el cumonda senza navigatur, er sche nagina pagina n’è averta. '
          '<b>Colliar:</b> tegna smatgà PS + Create, fin che la trav da glisch cligna svelt, lura «🎮 Colliar il controller» (web u fanestra); MoveEye '
          'tschertga, collia e al fida – suenter basta la tasta PS. «Decolliar» al allontanescha puspè. Ins vesa «collià» e l’accu en %. '
          '<b>Da fabrica</b> sco la vista dal controller: stick sanester = volver il chau, L3 = chau en il center, ✕ (A) = glisch alva, ◯ (B) = infracotschen, '
          '□ (X) = foto, △ (Y) = suandar, R2 = video cumenzar / fermar, L2 = patrulla, ✚ = chau a pitschens pass. Mintga acziun po ir sin in’autra tasta, '
          '«Enavos al standard» metta enavos tut. Il controller ha la precedenza avant l’automatica (suandar / patrulla fan ina curta pausa, sco cun il '
          'telefonin); stop d’urgenza, limits, sveltezza e modus da transport dal chau valan adina. <b>Il controller n’activescha u deactivescha mai la '
          'protecziun.</b> El vibrescha curt tar acziuns; la trav mussa verd = protecziun activa, cotschen = alarm, blau = protecziun deactivada (dovra '
          'il dretg da scriver sin la trav – uschiglio annunzia MoveEye quai). Senza controller na fa MoveEye nagut cun quai. <b>Remartga:</b> il DualSense '
          'sa regorda mo d’in apparat – per giugar puspè a la PS5, al collia là da nov (cun il cabel a la PS5).</p>',
}


def _help_padpi(doc, lang):
    i = doc.find('<section id="camera"')
    if i < 0 or 'id="padpi-help"' in doc:
        return doc
    j = doc.find("</section>", i)
    return doc[:j] + HELP_PADPI[lang] + doc[j:] if j >= 0 else doc


_hp_en_padpi = HELP_PAGE.find('<div lang="en">')
if _hp_en_padpi > 0:
    HELP_PAGE = _help_padpi(HELP_PAGE[:_hp_en_padpi], "de") + _help_padpi(HELP_PAGE[_hp_en_padpi:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_padpi(HELP_X[_L], _L)


def padpi_selftest():
    """Belegung (Standard wie MWPad, frei, eine Taste = eine Aktion, Zurück), Aktionen nie Schutz, Vorrang (MANUAL), Not-Halt, Ereignisse, Texte"""
    g_ = globals()
    keep = {k: CFG.get(k) for k in ("padpi_map", "armed", "light_white", "light_ir", "patrol", "track_person", "track_motion", "pan", "tilt", "sim_on")}
    keep_fn = {k: g_[k] for k in ("save_settings", "log_event", "servo_blocked", "quick_photo", "quick_rec", "servo_pos")}
    keep_pad = {k: PADPI[k] for k in ("axes", "down", "hat", "stick_on", "abs")}
    keep_man = MANUAL["until"]
    try:
        g_["save_settings"] = lambda *a, **k: None
        g_["log_event"] = lambda *a, **k: None
        g_["quick_photo"] = lambda fr: "photo_test.jpg"
        g_["quick_rec"] = lambda: True
        g_["servo_pos"] = lambda: (float(CFG["pan"]), float(CFG["tilt"]))
        g_["servo_blocked"] = lambda: ""
        CFG.update(padpi_map="", armed=False, sim_on=False, light_white="off", light_ir="auto", patrol=False, track_person=False,
                   track_motion=False, pan=50.0, tilt=50.0)
        m = padpi_map()
        assert m == PADPI_DEFAULT_MAP and m["stick"] == "left" and m["center"] == "l3" and m["video"] == "r2", "standard like MWPad"
        assert [m[k] for k in ("light", "ir", "photo", "follow")] == ["a", "b", "x", "y"], "A/B/X/Y"
        assert padpi_set_map("photo", "a") == (True, "") and padpi_map()["photo"] == "a" and padpi_map()["light"] == "", "one action per button"
        assert padpi_set_map("arm", "start")[0] is False and padpi_set_map("photo", "zz")[0] is False, "unknown action / button"
        assert padpi_reset_map()[0] and padpi_map() == PADPI_DEFAULT_MAP and CFG["padpi_map"] == "", "back to standard"
        assert not any("arm" in a or "protect" in a for a in PADPI_ACTIONS), "never the protection"
        for a in PADPI_ACTIONS:
            padpi_do(a)
            padpi_do(a)
            assert CFG["armed"] is False, "action %s touched the protection" % a
        CFG["armed"] = True
        for a in PADPI_ACTIONS:
            padpi_do(a)
            assert CFG["armed"] is True, "action %s touched the protection" % a
        CFG["armed"] = False
        assert padpi_api({"action": "arm"})[0] is False and padpi_api({"action": "disarm"})[0] is False, "api: no protection"
        # light: on -> back to the mode before
        CFG["light_ir"] = "auto"; padpi_do("ir"); assert CFG["light_ir"] == "on"; padpi_do("ir"); assert CFG["light_ir"] == "auto", "IR back to auto"
        # events: ✕ = light, L3 = centre, hat ↑ = step up
        CFG.update(light_white="off", pan=20.0, tilt=50.0)
        PADPI.update(axes={}, down={}, hat={"x": 0, "y": 0}, stick_on=False, abs={})
        ev = lambda t, c, v: _pst.pack(PADPI_EV_FMT, 0, 0, t, c, v)
        assert padpi_feed(ev(EV_KEY, 0x130, 1) + ev(EV_SYN, 0, 0) + ev(EV_KEY, 0x130, 0)) == ["light"] and CFG["light_white"] == "on", "✕ -> light"
        assert padpi_feed(ev(EV_KEY, 0x13d, 1)) == ["center"] and CFG["pan"] == 50.0, "L3 -> centre"
        assert padpi_feed(ev(EV_ABS, ABS_HAT0Y, -1)) == ["up"] and CFG["tilt"] > 50.0, "✚ ↑ -> head up"
        padpi_feed(ev(EV_ABS, ABS_HAT0Y, 0))
        # the stick: priority over the automatic (MANUAL), released stops
        MANUAL["until"] = 0.0
        padpi_feed(ev(EV_ABS, ABS_X, 255) + ev(EV_ABS, ABS_Y, 128))
        p0 = CFG["pan"]; STICK["t"] = time.time() - 0.1
        assert padpi_tick() and CFG["pan"] > p0 and manual_active(), "stick right -> pan up, the automatic pauses"
        padpi_feed(ev(EV_ABS, ABS_X, 128)); padpi_tick()
        assert PADPI["stick_on"] is False, "released"
        # Not-Halt / transport: the head does not move
        g_["servo_blocked"] = lambda: "estop"
        p1, t1 = CFG["pan"], CFG["tilt"]
        padpi_feed(ev(EV_ABS, ABS_X, 0)); padpi_tick(); padpi_feed(ev(EV_KEY, 0x13d, 1)); padpi_feed(ev(EV_ABS, ABS_HAT0X, 1))
        assert (CFG["pan"], CFG["tilt"]) == (p1, t1), "Not-Halt: nothing moves"
        padpi_feed(ev(EV_ABS, ABS_X, 128) + ev(EV_ABS, ABS_HAT0X, 0)); padpi_tick()
        assert padpi_is_pad("DualSense Wireless Controller") and not padpi_is_pad("DualSense Wireless Controller Motion Sensors")
        assert DE.get("Game controller") == "Game-Controller" and all(TRX[L_].get("Pair controller") for L_ in ("fr", "it", "rm"))
        assert HELP_PAGE.count('id="padpi-help"') == 2 and all('id="padpi-help"' in HELP_X.get(L_, 'id="padpi-help"') for L_ in ("fr", "it", "rm"))
        assert "window.padPiPanel) padPiPanel(d)" in WEB_PAGE and PADPI_SECTION in SECTIONS
        assert _pct.sizeof(_PadFFEffect) in (44, 48), "struct ff_effect"
        # hook lists (639zzzzzzzzxp): an event hook takes the event, a tick hook stops the head
        g_["servo_blocked"] = lambda: ""
        hk = lambda t, c, v: "taken"
        PADPI_EVENT_HOOKS.insert(0, hk)
        try:
            CFG["light_white"] = "off"
            assert padpi_feed(ev(EV_KEY, 0x130, 1)) == ["taken"] and CFG["light_white"] == "off", "event hook takes ✕"
        finally:
            PADPI_EVENT_HOOKS.remove(hk)
        padpi_feed(ev(EV_KEY, 0x130, 0))
        th = lambda now: True
        PADPI_TICK_HOOKS.insert(0, th)
        try:
            padpi_feed(ev(EV_ABS, ABS_X, 255)); p2 = CFG["pan"]; STICK["t"] = time.time() - 0.1
            assert padpi_tick() is False and CFG["pan"] == p2, "tick hook: the head stays"
        finally:
            PADPI_TICK_HOOKS.remove(th)
            padpi_feed(ev(EV_ABS, ABS_X, 128)); padpi_tick()
        # 639zzzzzzzzxu: a raw hook gives other events instead; an unknown action goes to the hooks, «arm» to nobody
        rh = lambda t, c, v: [(EV_KEY, 0x130, v)] if t == EV_KEY else None
        PADPI_RAW_HOOKS.insert(0, rh)
        try:
            CFG["light_white"] = "off"
            assert padpi_feed(ev(EV_KEY, 0x2ff, 1)) == ["light"] and CFG["light_white"] == "on", "raw hook: another code -> ✕"
            padpi_feed(ev(EV_KEY, 0x2ff, 0))
        finally:
            PADPI_RAW_HOOKS.remove(rh)
        assert all(h({"action": x}) is None for h in PADPI_API_HOOKS for x in ("arm", "disarm", "siren", "")), "no hook knows the protection"
        assert padpi_pair_pick(0)[0] is False and padpi_pair_pick(-1)[0] is False, "nothing found: nothing to choose"
        return "ok"
    finally:
        CFG.update(keep); g_.update(keep_fn); PADPI.update(keep_pad); MANUAL["until"] = keep_man


SELFTEST_EXTRA.append(("Game controller on the Pi: mapping, never the protection, priority, emergency stop (639zzzzzzzzx)", padpi_selftest))
'''
zd_exec(PADPI_PY, "639zzzzzzzzx_controller_pi.py")
