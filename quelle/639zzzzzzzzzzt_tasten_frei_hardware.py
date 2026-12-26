#@ MoveEye – Teil 639zzzzzzzzzzt: Weitere Tasten (Besitzer 12.12.2026) – bis zu 4 Zusatztasten frei belegbar (kurz · lang · doppelt), je an / aus, Name, GPIO (nur freie Pins), Aufgaben wie Blinki fragen, Status ansagen, Radio, Licht, Gäste erwartet, Foto / Clip, Kopf, Patrouille, SOS (nur lang, mind. 3 s); zentrale Liste der belegten GPIOs mit Konflikt-Meldung in der Selbstdiagnose. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: hardware, programm
#@ Einstieg: gpio_belegt(), gpio_konflikte(), xbtn_event(), xbtn_do(), XBtnPress, xbtn_start(), xbtn_sim(), _tcp_639zzzzzzzzzzt() (TEXT_CHOICE_HOOKS)
#@ Überschreibt: health_check (639zzzzzzzp)
#@ Startet: –
#@ Tests: werkzeuge/tasten_frei_test.py, xbtn_selftest
#@ Entscheide: Zusatztasten frei belegbar, kurz + lang + Doppelklick, «beides unterstützen» (4 Einzeltasten / 1×4-Folie), «Schutz aus»
#@    keine wählbare Aufgabe, SOS nur lang (Besitzer 12.12.2026); Belegungen zentral prüfen (Besitzer, «ob Belegungen zueinander passen»)
# ----------------------------------------------------------------------------
# Entscheide des Besitzers (12.12.2026, wörtlich): «Momentan sind zwei Tasten vorgesehen. Ich werde aber wahrscheinlich eine Vierer
# Tastatur montieren. D.h. ich habe noch zusätzliche Tasten. Ich möchte diese zusätzlichen Tasten mit freien Funktionen belegen können
# zum Beispiel mit Claude sprechen, oder Radio einschalten…» – Fragebogen: Tastatur «Weiss noch nicht – beides unterstützen»; Aufgaben
# «Sprechen + Status ansagen, Radio / Musik, Licht + Gäste erwartet, Kamera/Kopf + SOS (lang)»; Druckarten «Kurz + lang + Doppelklick».
#   * Verdrahtung: jede Taste zwischen ihrem GPIO und GND, interner Pull-up (wie «Schutz» / «Alarm quittieren», 163a). Eine 1×4-
#     Folientastatur hat 5 Leitungen: eine gemeinsame (-> GND) und 4 Tasten (-> je ein GPIO) – elektrisch dasselbe wie 4 Einzeltasten.
#     Welche Leitung die gemeinsame ist (meist die erste oder die mittlere), zeigt das Datenblatt oder ein Durchgangsprüfer.
#   * Erkennung: entprellt wie die beiden Tasten (btn_debounce_ms), lang = «Lang drücken (s)» (btn_long_s), doppelt = zweimal kurz
#     innert xbtn_double_ms (ab Werk 350 ms). Ist für «doppelt» nichts gewählt, kommt «kurz» ohne Wartezeit.
#   * SOS nur bei «lang» und mindestens 3 s (auch wenn «Lang drücken» kürzer ist); «Schutz aus» gibt es hier nicht (nur die Taste «Schutz»).
#   * Läuft im Kern (Hauptdatei): Erkennung und alle Aufgaben, die ohne Zusatz-ZIP gehen. Blinki fragen und «Gäste erwartet» brauchen
#     die ZIP (blinki_listen / gl_set) – sie werden über globals() gesucht und in try gerufen. Kein Code aus der ZIP umhüllt etwas.
#   * Rotlicht / Nachtlicht und «Musik pausieren» fehlen: MoveEye hat keine rote Lampe (Rotlicht ist nur eine Bildschirm-Farbe) und
#     ausser dem Radio keinen Musik-Spieler (Radio an / aus deckt es ab).
#   * Simulator: die Antwort «buttons» darf «x1» … «x4» enthalten (gleiches Format wie «protect» / «ack»); der Simulator hat sie noch nicht.
# ----------------------------------------------------------------------------
XBTN_N = 4
XBTN_SOS_MIN_S = 3.0
XBTN_ACTS = ("none", "talk", "status", "radio", "radio_next", "vol_up", "vol_down", "light", "guests", "photo", "clip", "home", "patrol", "sos")
XBTN_ACT_NAMES = {"none": "– nothing –", "talk": "Talk to Blinki / Claude", "status": "Announce the status", "radio": "Radio on / off",
                  "radio_next": "Radio: next station", "vol_up": "Radio: louder", "vol_down": "Radio: quieter", "light": "Light on / off",
                  "guests": "«Guests expected» on / off", "photo": "Photo", "clip": "10-s clip", "home": "Head to the home position",
                  "patrol": "Patrol on / off", "sos": "SOS lamp (long, at least 3 s)"}
XBTN_ONLY_LONG = {"sos"}
XBTN_EVS = ("short", "long", "double")
XBTN_EV_NAMES = {"short": "short", "long": "long", "double": "double"}
XBTN_DEF_GPIO = ("25", "20", "21", "19")                      # free in the build plan (5 = PIR, 4 = 1-Wire); coordinator 12.12.2026
XBTN_DEF_ACT = ({"short": "talk", "long": "status", "double": "none"}, {"short": "radio", "long": "none", "double": "radio_next"},
                {"short": "light", "long": "guests", "double": "none"}, {"short": "photo", "long": "sos", "double": "clip"})
XBTN_DEFAULTS = {"xbtn_double_ms": 350}
for _i in range(1, XBTN_N + 1):
    XBTN_DEFAULTS.update({f"xbtn{_i}_on": False, f"xbtn{_i}_name": "", f"xbtn{_i}_gpio": XBTN_DEF_GPIO[_i - 1]})
    XBTN_DEFAULTS.update({f"xbtn{_i}_{_e}": XBTN_DEF_ACT[_i - 1][_e] for _e in XBTN_EVS})
for _k, _v in XBTN_DEFAULTS.items():
    CFG.setdefault(_k, _v)
    DEFAULTS.setdefault(_k, _v)
# only the administrator changes them (a button may switch the radio, the light, «guests expected», the SOS lamp)
USER_SETTINGS_DENY.update(XBTN_DEFAULTS); APPKEY_DENY_KEYS.update(XBTN_DEFAULTS); LOCK_DENY_KEYS.update(XBTN_DEFAULTS)

# ---- the settings: Einstellungen › Tasten (section «Buttons», 639zzzzzzzzz), one sub-section «Zusatztaste n ▸» each ---------------------
SLIDERS.append(("Buttons", "xbtn_double_ms", "Double press: window (ms)", 200, 800, 50))
for _i in range(1, XBTN_N + 1):
    TOGGLES.append(("Buttons", f"xbtn{_i}_on", f"Extra button {_i}"))
    TEXTS.extend([("Buttons", f"xbtn{_i}_name", f"Extra button {_i}: name", "str", None),
                  ("Buttons", f"xbtn{_i}_gpio", f"Extra button {_i}: GPIO", "enum", "xbtn_gpio"),
                  ("Buttons", f"xbtn{_i}_short", f"Extra button {_i}: short", "enum", "xbtn_act"),
                  ("Buttons", f"xbtn{_i}_long", f"Extra button {_i}: long", "enum", "xbtn_act_long"),
                  ("Buttons", f"xbtn{_i}_double", f"Extra button {_i}: double", "enum", "xbtn_act")])
    for _k, _ext in (("gpio", "xbtn_gpio"), ("short", "xbtn_act"), ("long", "xbtn_act_long"), ("double", "xbtn_act")):
        TEXT_SPECS[f"xbtn{_i}_{_k}"] = ("enum", _ext)
    TEXT_SPECS[f"xbtn{_i}_name"] = ("str", None)
_XBTN_H_ON = ("An extra button on the device (e.g. a key of a 1×4 keypad): from its GPIO to GND, internal pull-up - the same wiring as "
              "«Protection». A 1×4 membrane keypad has 5 wires: the common one to GND, the 4 keys to one GPIO each. Short, long and double "
              "press each do what you choose here; every press is in the log.")
_XBTN_H_GPIO = ("Only free GPIOs are offered: not I2C (2 / 3), the thermal camera and SPI (7-11, 23, 24), UART (14 / 15), the Geekworm "
                "X1206 (6 / 16), the charge LED, the other buttons, relays, lights, sensors, PIR (5) and 1-Wire (4) of the build plan.")
_XBTN_H_ACT = ("What a press does. «Talk to Blinki / Claude» needs the additional data and speech recognition. «SOS lamp» only for a "
               "long press of at least 3 s. Switching the protection off is not possible here - only with the button «Protection».")
_XBTN_H_DBL = "Two short presses within this time count as «double». Without a job for «double», «short» comes at once."
for _i in range(1, XBTN_N + 1):
    SET_HELP[f"xbtn{_i}_on"] = (_XBTN_H_ON, "Off.")
    SET_HELP[f"xbtn{_i}_gpio"] = (_XBTN_H_GPIO, f"GPIO {XBTN_DEF_GPIO[_i - 1]}.")
    for _e in XBTN_EVS:
        SET_HELP[f"xbtn{_i}_{_e}"] = (_XBTN_H_ACT, "")
SET_HELP["xbtn_double_ms"] = (_XBTN_H_DBL, "350 ms.")
if "mz_fill_sub" in globals():                                # the sub-sections «Zusatztaste n ▸» (ui_gemeinsam.json «subs» xbtn1 … xbtn4)
    try:
        mz_fill_sub()
    except Exception:
        pass

# ---- the GPIOs: who uses which pin (one place for all choices and for the self-check) ------------------------------------------
GPIO_PIN = {0: 27, 1: 28, 2: 3, 3: 5, 4: 7, 5: 29, 6: 31, 7: 26, 8: 24, 9: 21, 10: 19, 11: 23, 12: 32, 13: 33, 14: 8, 15: 10, 16: 36,
            17: 11, 18: 12, 19: 35, 20: 38, 21: 40, 22: 15, 23: 16, 24: 18, 25: 22, 26: 37, 27: 13}   # BCM -> pin of the 40-pin header


def _gpio_int(v):
    v = str(v if v is not None else "").strip()
    if v.startswith("gpio:"):
        v = v[5:]
    return int(v) if v.isdigit() and 0 <= int(v) <= 27 else None


def gpio_belegt():
    """{gpio: [(English name, active, setting key or None)]} - fixed parts of the device and the build plan (active = really in
    use now, else only reserved) and every GPIO chosen in the settings. Used by the choice of the extra buttons and the self-check."""
    out = {}

    def add(g, name, active, key=None):
        g = _gpio_int(g)
        if g is not None:
            out.setdefault(g, []).append((name, bool(active), key))
    for g in (0, 1):
        add(g, "ID EEPROM of a HAT", False)
    for g in (2, 3):
        add(g, "I2C (PCA9685, battery, sensors)", True)
    add(4, "1-Wire temperature sensor", 4 in GPIO_RESERVED)
    add(5, "PIR of the housing (build plan)", False)
    try:
        th = bool(thermal_gpios())
        for g in senxor_pins():
            add(g, "Thermal camera", th)
    except Exception:
        th = False
    add(8, "SPI CE0", False)
    for g in (9, 10, 11):
        add(g, "SPI (thermal camera)", th)
    for g in (14, 15):
        add(g, "UART (GPS module)", False)
    add(GPIO_PAN, "Servo pan without PCA9685", False); add(GPIO_TILT, "Servo tilt without PCA9685", False)
    for r in RELAYS:
        add(r.get("gpio"), "Relay «%s»" % (r.get("name") or "?"), True)
    for nm, k in (("White light", "light_white_out"), ("Infrared light", "light_ir_out")):
        if str(CFG.get(k) or "").startswith("gpio:"):
            add(CFG.get(k), nm, True, k)
    for x in CFG.get("sensors") or []:
        if isinstance(x, dict) and str(x.get("src", "")).startswith("gpio:"):
            add(x["src"], "Sensor «%s»" % (x.get("name") or "?"), True)
    add(CFG.get("wind_gpio"), "Wind sensor", True, "wind_gpio")
    try:
        x12 = bool(ups_x12_pins())
    except Exception:
        x12 = False
    add(6, "Geekworm X1206 (power in)", x12); add(16, "Geekworm X1206 (charging)", x12)
    add(CFG.get("charge_led_gpio"), "Charge LED", CFG.get("charge_led_on", True), "charge_led_gpio")
    for g, nm in ((12, "Button «Protection»"), (26, "Button «Acknowledge alarm»"), (13, "Charge LED"), (22, "Relay 1")):
        add(g, nm + " (build plan)", False)                    # wired so in the build plan (bau.json), also when set elsewhere
    add(CFG.get("btn_gpio_protect"), "Button «Protection»", CFG.get("btn_on"), "btn_gpio_protect")
    add(CFG.get("btn_gpio_ack"), "Button «Acknowledge alarm»", CFG.get("btn_on"), "btn_gpio_ack")
    add(CFG.get("cled_tap_gpio"), "Button «Battery level»", True, "cled_tap_gpio")
    for i in range(1, XBTN_N + 1):
        nm = re.sub(r"[\x00-\x1f]", "", str(CFG.get(f"xbtn{i}_name") or "")).strip()[:24]
        add(CFG.get(f"xbtn{i}_gpio"), nm or f"Extra button {i}", CFG.get(f"xbtn{i}_on"), f"xbtn{i}_gpio")
    return out


def gpio_konflikte():
    """[(gpio, [names])] - a GPIO that two switched-on things use at the same time"""
    return [(g, [n for n, a, _k in v if a]) for g, v in sorted(gpio_belegt().items()) if sum(1 for _n, a, _k in v if a) > 1]


def gpio_name_text(name, lang=None):
    """«Relay «Licht»» / «Button «Protection»» in the language (the part in «» stays when it is a name)"""
    if name in DE:
        return tr(name, lang)
    if name.endswith(" (build plan)"):
        return gpio_name_text(name[:-13], lang) + " (" + tr("build plan", lang) + ")"
    m = re.fullmatch(r"(Relay|Sensor) «(.*)»", name)
    if m:
        return tr(m.group(1), lang) + " «" + m.group(2) + "»"
    return tr(name, lang)


def xbtn_free_gpios(key):
    """the GPIOs an extra button may take: used or reserved by nothing else (its own setting left out)"""
    order = [int(g) for g in XBTN_DEF_GPIO] + [18] + list(range(2, 28))
    used = {g for g, v in gpio_belegt().items() if any(k != key for _n, _a, k in v)}
    seen = []
    for g in order:
        if g not in used and g not in seen:
            seen.append(g)
    return seen


def xbtn_gpio_pairs(key):
    cur = _gpio_int(CFG.get(key))
    gs = xbtn_free_gpios(key)
    if cur is not None and cur not in gs:
        gs.append(cur)                                        # keep what is set (the self-check shows a conflict)
    pin = tr("pin")
    return [("", "– " + tr("none") + " –")] + [(str(g), f"GPIO {g} · {pin} {GPIO_PIN.get(g, '?')}") for g in gs]


def xbtn_act_pairs(long_ok=False):
    return [(a, tr(XBTN_ACT_NAMES[a])) for a in XBTN_ACTS if long_ok or a not in XBTN_ONLY_LONG]


# TEXT_CHOICE_HOOKS (P8d): None = not my setting
def _tcp_639zzzzzzzzzzt(key):
    extra = (TEXT_SPECS.get(key) or (None, None))[1]
    if extra == "xbtn_gpio":
        return xbtn_gpio_pairs(key)
    if extra in ("xbtn_act", "xbtn_act_long"):
        return xbtn_act_pairs(extra == "xbtn_act_long")
    return None


TEXT_CHOICE_HOOKS.append(_tcp_639zzzzzzzzzzt)


# ---- the buttons --------------------------------------------------------------------------------------------------------
def xbtn_name(i):
    n = re.sub(r"[\x00-\x1f]", "", str(CFG.get(f"xbtn{i}_name") or "")).strip()[:24]
    return n or trf("Extra button {n}", n=i)


def xbtn_action(i, ev):
    """the job of a press (SOS only for «long»; anything unknown = none)"""
    a = str(CFG.get(f"xbtn{i}_{ev}") or "none")
    if a not in XBTN_ACTS or (a in XBTN_ONLY_LONG and ev != "long"):
        return "none"
    return a


def xbtn_long_s(i):
    """the long press: «Lang drücken (s)», for the SOS lamp at least 3 s"""
    lng = led_btn_params()[1]
    return max(lng, XBTN_SOS_MIN_S) if xbtn_action(i, "long") in XBTN_ONLY_LONG else lng


def xbtn_double_s():
    try:
        return max(0.2, min(0.8, float(CFG.get("xbtn_double_ms") or 350) / 1000.0))
    except (TypeError, ValueError):
        return 0.35


class XBtnPress:
    """short / long / double from a level (True = pressed) and a time - LedButton (163a) for debounce and long, a short press
    waits up to the double window for a second one (only when «double» has a job: want_double)"""
    def __init__(self, name, debounce=0.05, long_s=1.5, window=0.35, want_double=True):
        self.det = LedButton(name, debounce, long_s)
        self.window, self.want_double, self.pend, self.src = float(window), bool(want_double), None, ""

    def event(self, ev, t):
        """an event of LedButton ("short" / "long") -> the presses"""
        if ev == "short":
            if not self.want_double:
                return ["short"]
            if self.pend is not None:
                self.pend = None
                return ["double"]
            self.pend = t
            return []
        if ev == "long":
            out = ["short"] if self.pend is not None else []
            self.pend = None
            return out + ["long"]
        return []

    def tick(self, t):
        """the window is over and no second press started: it was a short one"""
        if self.pend is not None and not self.det.stable and t - self.pend > self.window:
            self.pend = None
            return ["short"]
        return []

    def feed(self, level, t):
        ev = self.det.feed(level, t)
        return (self.event(ev, t) if ev else []) + self.tick(t)


XBTN = {"thread": None, "dets": {}, "devs": {}, "pins": None, "msg": "off", "sync": False, "warned": set()}


def xbtn_det(i):
    deb, _lng = led_btn_params()
    d = XBTN["dets"].get(i)
    if d is None:
        d = XBTN["dets"][i] = XBtnPress(f"x{i}", deb, xbtn_long_s(i), xbtn_double_s())
    d.det.debounce, d.det.long_s, d.window = deb, xbtn_long_s(i), xbtn_double_s()
    d.want_double = xbtn_action(i, "double") != "none"
    return d


def xbtn_gpio_used():
    """{i: gpio} of the extra buttons that are switched on"""
    out = {}
    for i in range(1, XBTN_N + 1):
        g = _gpio_int(CFG.get(f"xbtn{i}_gpio"))
        if CFG.get(f"xbtn{i}_on") and g is not None:
            out[i] = g
    return out


def xbtn_gpio_ok():
    """{i: gpio} that may really be opened: no conflict with something else switched on, never the pins of the X1206"""
    bad = {g for g, _n in gpio_konflikte()}
    try:
        bad |= set(ups_x12_pins())
    except Exception as _qe:
        log_quiet("battery.pins", _qe)
    out = {}
    for i, g in xbtn_gpio_used().items():
        if g in bad:
            if (i, g) not in XBTN["warned"]:
                XBTN["warned"].add((i, g))
                log_event("sys", f"Extra button {i}: GPIO {g} is used by something else - the button stays off")
            continue
        out[i] = g
    return out


def xbtn_start():
    if XBTN["thread"] is None:
        XBTN["thread"] = threading.Thread(target=_xbtn_loop, daemon=True, name="xbuttons")
        XBTN["thread"].start()


def _xbtn_close():
    for d in XBTN["devs"].values():
        try:
            d.close()
        except Exception:
            pass
    XBTN["devs"] = {}; XBTN["pins"] = None


def _xbtn_tick(now):
    for i, d in list(XBTN["dets"].items()):
        for ev in d.tick(now):
            xbtn_event(i, ev, d.src or "GPIO")


def _xbtn_loop():
    """100 × a second: the extra buttons (internal pull-up, the button pulls to ground). Not while the simulator has the buttons."""
    while True:
        try:
            now = led_now()
            if LED.get("sim"):
                if XBTN["devs"]:
                    _xbtn_close()
                XBTN["msg"] = "simulator"
                _xbtn_tick(now); time.sleep(0.02); continue
            pins = xbtn_gpio_ok()
            if not pins:
                if XBTN["devs"]:
                    _xbtn_close()
                XBTN["msg"] = "off"
                _xbtn_tick(now); time.sleep(0.3); continue
            if pins != XBTN["pins"]:
                _xbtn_close()
                try:
                    from gpiozero import DigitalInputDevice
                except Exception as e:
                    XBTN["msg"] = f"no GPIO ({type(e).__name__})"; XBTN["pins"] = pins
                    time.sleep(10); continue
                for i, g in pins.items():
                    try:
                        XBTN["devs"][i] = DigitalInputDevice(g, pull_up=True)
                    except Exception as e:
                        log_event("sys", f"Extra button {i}: GPIO {g} - {type(e).__name__}"[:160])
                XBTN["pins"] = pins
                XBTN["msg"] = "GPIO " + " / ".join(str(pins[i]) for i in sorted(XBTN["devs"]))
                log_event("sys", "Extra buttons on the device: " + ", ".join(f"{xbtn_name(i)} GPIO {pins[i]}" for i in sorted(XBTN["devs"])))
            for i, dev in list(XBTN["devs"].items()):
                d = xbtn_det(i)
                d.src = f"GPIO {pins.get(i)}"
                for ev in d.feed(bool(dev.value), now):          # pull_up=True: value 1 = pulled to ground = pressed
                    xbtn_event(i, ev, d.src)
            _xbtn_tick(now)
            time.sleep(0.01)
        except Exception as e:
            XBTN["msg"] = f"error: {e}"[:60]
            time.sleep(2)


def xbtn_sim(d, now=None):
    """the simulator's answer «buttons» may carry «x1» … «x4» (same format as «protect» / «ack», 163a led_sim_buttons)"""
    if not isinstance(d, dict):
        return []
    names = tuple(f"x{i}" for i in range(1, XBTN_N + 1) if CFG.get(f"xbtn{i}_on") and isinstance(d.get(f"x{i}"), dict))
    if not names:
        return []

    def fire(name, e, src):
        i = int(name[1:])
        det = xbtn_det(i)
        det.src = src
        for ev in det.event(e, led_now() if now is None else now):
            xbtn_event(i, ev, src)
    return led_sim_buttons(d, now, names=names, fire=fire, long_of=lambda name: xbtn_long_s(int(name[1:])))


def xbtn_event(i, ev, src="GPIO"):
    """a press of extra button i (short / long / double) -> its job (in its own thread: the radio or the speech take a while)"""
    if ev not in XBTN_EVS or not 1 <= int(i) <= XBTN_N:
        return None
    act = xbtn_action(i, ev)

    def run():
        if act == "none":
            ok, what = True, "nothing set"
        else:
            try:
                with audit_as(AUDIT_PI):            # 4.97.0: a button at the device = «am Pi» in the log (639zzzzzzzzzzx)
                    ok, what = xbtn_do(act, src)
            except Exception as e:
                ok, what = False, f"{type(e).__name__}: {e}"[:80]
        try:
            led_flash("white", 0.25) if ok and act != "none" else (led_flash("red", 1.0, 3.0) if not ok else None)
        except Exception:
            pass
        sim = " 🧪" if src == "simulator" else ""
        LED["presses"].append({"t": datetime.now().strftime("%H:%M:%S"), "btn": f"x{i}", "label": xbtn_name(i), "ev": ev, "src": src, "what": what})
        log_event("sys", f"Button «{xbtn_name(i)}» {ev} press ({src}{sim}): {XBTN_ACT_NAMES.get(act, act)} - {what}"[:200])
        XBTN["last"] = {"i": i, "ev": ev, "act": act, "ok": ok, "what": what}
        return ok, what
    if XBTN["sync"]:
        return run()
    threading.Thread(target=run, daemon=True, name="xbutton-job").start()
    return None


def xbtn_notice(text, src):
    """«Guests expected» switched on at the device while protected: a push message (the same switch as at disarming, btn_notify_off)"""
    if not CFG.get("btn_notify_off", True):
        return False
    try:
        w = WATCH_REF.get("w")
        if w is not None and getattr(w, "notifier", None) is not None:
            return bool(w.notifier.info(tr(text) + (" 🧪" if src == "simulator" else ""), title="{name}: " + tr("Buttons on the device")))
    except Exception as e:
        log_event("sys", f"Button message: {type(e).__name__}: {e}"[:160])
    return False


def xbtn_status_text(lang=None):
    """what «Announce the status» says: battery, temperature, protection, the last message"""
    L = norm_lang(lang or CFG.get("lang"))
    parts = []
    b = STATE.get("battery") or {}
    if isinstance(b, dict) and b.get("pct") is not None:
        parts.append(trf("Battery {pct} percent.", L, pct=int(b["pct"])))
    env = STATE.get("env") or {}
    if isinstance(env, dict) and env.get("t") is not None:
        parts.append(trf("Outside {t} degrees.", L, t=int(round(float(env["t"])))))
    elif STATE.get("cpu_temp") is not None:
        try:
            parts.append(trf("Processor {t} degrees.", L, t=int(round(float(STATE["cpu_temp"])))))
        except (TypeError, ValueError):
            pass
    try:
        lv = led_level()[0]
        parts.append(trf("Protection: {lv}.", L, lv=tr(LED_STATE_NAMES.get(lv, "Off"), L)))
    except Exception:
        pass
    evs = [e for e in (STATE.get("events") or []) if isinstance(e, dict) and not str(e.get("text", "")).startswith("Button «")]
    ev = next((e for e in evs if e.get("imp")), evs[0] if evs else None)
    if ev:
        parts.append(trf("Last message at {t}: {msg}", L, t=str(ev.get("t", ""))[:5], msg=tr(str(ev.get("text", "")), L)[:90]))
    return " ".join(parts) or tr("No status known yet.", L)


def xbtn_do(act, src="GPIO"):
    """the job -> (ok, English text for the log). Only what MoveEye has: never «protection off» (only the button «Protection»)."""
    who = "button" + (" 🧪" if src == "simulator" else "")
    if act == "talk":
        fn = globals().get("blinki_listen")
        if fn is None:
            return False, "Blinki is missing (additional data)"
        ok, err = fn("button")
        return bool(ok), "Blinki listens" if ok else str(err or "")
    if act == "status":
        ok, err = tts_say(xbtn_status_text())
        return bool(ok), "status announced" if ok else str(err or "")
    if act in ("radio", "radio_next") and "radio_play" not in globals():     # the radio (639zzzzd) is in the data zip
        return False, "Radio is missing (additional data)"
    if act == "radio":
        if RADIO.get("want"):
            radio_stop("button", who)
            return True, "radio off"
        ok, err = radio_play(None, who)
        return bool(ok), "radio on" if ok else err
    if act == "radio_next":
        lst = radio_list() or []
        if not lst:
            return False, "no stations"
        cur = RADIO.get("sid") if RADIO.get("want") else CFG.get("radio_last")
        ids = [e.get("id") for e in lst]
        nxt = ids[(ids.index(cur) + 1) % len(ids)] if cur in ids else ids[0]
        ok, err = radio_play(nxt, who)
        return bool(ok), ("radio: " + str(radio_station(nxt).get("name") or "")) if ok else err
    if act in ("vol_up", "vol_down"):
        v = int(CFG.get("radio_volume") or 0) + (10 if act == "vol_up" else -10)
        CFG["radio_volume"] = max(0, min(100, v))
        save_settings()
        return True, f"radio volume {CFG['radio_volume']} %"
    if act == "light":
        if not CFG.get("light_white_out") and not CFG.get("sim_on"):
            return False, "no light connected"
        new = "off" if CFG.get("light_white") == "on" else "on"
        ok, err = light_set("white", new)
        return bool(ok), f"white light {new}" if ok else err
    if act == "guests":
        fn, act_fn = globals().get("gl_set"), globals().get("gl_active")
        if fn is None or act_fn is None:
            return False, "«Guests expected» is missing (additional data)"
        on = not act_fn()
        ok, err = fn(on=on, who=who)
        if ok and on and is_armed():
            xbtn_notice("«Guests expected» switched on at the device", src)
        return bool(ok), ("guests expected " + ("on" if on else "off")) if ok else err
    if act == "photo":
        w = WATCH_REF.get("w")
        nm = quick_photo(getattr(w, "frame_out", None)) if w is not None else None
        return bool(nm), f"photo {nm}" if nm else "no picture (or simulation)"
    if act == "clip":
        if CFG.get("sim_on"):
            return False, "simulation: no recordings"
        QUICK["rec_until"] = max(float(QUICK.get("rec_until") or 0.0), time.time() + 10.0)
        log_event("rec", "Manual recording started (10 s, button)")
        return True, "10-s clip"
    if act == "home":
        ok = move_camera("center", who="button")
        return bool(ok), "head to the home position" if ok else "the servos are stopped"
    if act == "patrol":
        CFG["patrol"] = not CFG.get("patrol"); safe_user("patrol")
        save_settings()
        log_event("patrol", f"Patrol {'ON' if CFG['patrol'] else 'switched OFF'} (button)")
        return True, "patrol " + ("on" if CFG["patrol"] else "off")
    if act == "sos":
        if ALM_SOS.get("on"):
            alm_sos_set(False, who=tr("button on the device"))
            return True, "SOS lamp off"
        ok, msg = alm_sos_set(True, who=tr("button on the device"), guest=False)
        return bool(ok), "SOS lamp on" if ok else ("no lamp connected" if "Lampe" in str(msg) else str(msg))
    return False, "unknown job"


def xbtn_summary(lang=None):
    """one line for the page / window: «Weitere Tasten: Radio GPIO 25 · … (GPIO 25 / 20)»"""
    used = xbtn_gpio_used()
    if not used:
        return ""
    return tr("Extra buttons", lang) + ": " + " · ".join(f"{xbtn_name(i)} GPIO {g}" for i, g in sorted(used.items())) + f" ({tr(XBTN.get('msg') or 'off', lang)})"


# ---- the self-check (Selbstdiagnose): two switched-on things on the same GPIO --------------------------------------------------------
_health_check_xbtn = health_check


# wraps: health_check
def health_check(lang=None):                              # + 639zzzzzzzzzzt: «GPIO pins: conflict» (only when two things share a pin)
    out = _health_check_xbtn(lang)
    items = out.get("items") if isinstance(out, dict) else out
    if not isinstance(items, list):
        return out
    try:
        L = norm_lang(lang) if lang else cur_lang()
        k = gpio_konflikte()
        if k:
            txt = " · ".join(f"GPIO {g} ({tr('pin', L)} {GPIO_PIN.get(g, '?')}): " + " + ".join(gpio_name_text(n, L) for n in names) for g, names in k)
            items.append({"id": "gpio", "icon": "📌", "title": tr("GPIO pins", L), "level": "warn", "text": txt,
                          "tip": tr("Two things use the same GPIO - choose another GPIO for one of them (Settings).", L)})
            if isinstance(out, dict) and isinstance(out.get("count"), dict):
                out["count"] = {k_: sum(1 for x in items if isinstance(x, dict) and x.get("level") == k_) for k_ in HEALTH_ORDER}
    except Exception:
        pass
    return out


# ---- texts (English = key; German, French, Italian, Romansh) ------------------------------------------------------------------
_HX_XBTN = {
    "Double press: window (ms)": ("Doppelklick: Zeitfenster (ms)", "Double pression : fenêtre (ms)", "Doppia pressione: finestra (ms)",
                                  "Dubel smatg: fanestra (ms)"),
    "– nothing –": ("– nichts –", "– rien –", "– niente –", "– nagut –"),
    "Talk to Blinki / Claude": ("Mit Blinki / Claude sprechen", "Parler à Blinki / Claude", "Parlare con Blinki / Claude", "Discurrer cun Blinki / Claude"),
    "Announce the status": ("Status ansagen", "Annoncer l’état", "Annunciare lo stato", "Annunziar il status"),
    "Radio on / off": ("Radio an / aus", "Radio marche / arrêt", "Radio acceso / spento", "Radio en / ora"),
    "Radio: next station": ("Radio: nächster Sender", "Radio : station suivante", "Radio: stazione successiva", "Radio: proxim emetter"),
    "Radio: louder": ("Radio: lauter", "Radio : plus fort", "Radio: più forte", "Radio: pli ferm"),
    "Radio: quieter": ("Radio: leiser", "Radio : moins fort", "Radio: più piano", "Radio: pli plaun"),
    "Light on / off": ("Licht an / aus", "Lumière marche / arrêt", "Luce accesa / spenta", "Glisch en / ora"),
    "«Guests expected» on / off": ("«Gäste erwartet» an / aus", "« Invités attendus » marche / arrêt", "«Ospiti attesi» acceso / spento",
                                   "«Giasts spetgads» en / ora"),
    "Photo": ("Foto", "Photo", "Foto", "Foto"),
    "10-s clip": ("10-s-Clip", "Clip de 10 s", "Clip di 10 s", "Clip da 10 s"),
    "Head to the home position": ("Kopf in Grundstellung", "Tête en position de base", "Testa in posizione base", "Chau en posiziun da basa"),
    "Patrol on / off": ("Patrouille an / aus", "Patrouille marche / arrêt", "Pattuglia accesa / spenta", "Patrulla en / ora"),
    "SOS lamp (long, at least 3 s)": ("SOS-Lampe (lang, mind. 3 s)", "Lampe SOS (long, au moins 3 s)", "Lampada SOS (lunga, almeno 3 s)",
                                      "Lampa SOS (lung, almain 3 s)"),
    "Extra button {n}": ("Zusatztaste {n}", "Touche supplémentaire {n}", "Tasto aggiuntivo {n}", "Tasta supplementara {n}"),
    "Extra buttons": ("Weitere Tasten", "Touches supplémentaires", "Tasti aggiuntivi", "Ulteriuras tastas"),
    "pin": ("Pin", "broche", "pin", "pin"),
    "double": ("doppelt", "double", "doppio", "dubel"),
    "button on the device": ("Taste am Gerät", "touche de l’appareil", "tasto dell’apparecchio", "tasta da l’apparat"),
    "Battery {pct} percent.": ("Akku {pct} Prozent.", "Batterie {pct} pour cent.", "Batteria {pct} per cento.", "Accu {pct} pertschient."),
    "Outside {t} degrees.": ("Draussen {t} Grad.", "Dehors {t} degrés.", "Fuori {t} gradi.", "Dadora {t} grads."),
    "Processor {t} degrees.": ("Prozessor {t} Grad.", "Processeur {t} degrés.", "Processore {t} gradi.", "Processur {t} grads."),
    "Protection: {lv}.": ("Schutz: {lv}.", "Protection : {lv}.", "Protezione: {lv}.", "Protecziun: {lv}."),
    "Last message at {t}: {msg}": ("Letzte Meldung um {t}: {msg}", "Dernier message à {t} : {msg}", "Ultimo messaggio alle {t}: {msg}",
                                   "Ultim messadi a las {t}: {msg}"),
    "No status known yet.": ("Noch kein Status bekannt.", "Aucun état connu pour l’instant.", "Ancora nessuno stato noto.", "Anc nagin status enconuschent."),
    "«Guests expected» switched on at the device": ("«Gäste erwartet» am Gerät eingeschaltet", "« Invités attendus » activé sur l’appareil",
                                                    "«Ospiti attesi» acceso sull’apparecchio", "«Giasts spetgads» activà vi da l’apparat"),
    "GPIO pins": ("GPIO-Pins", "Broches GPIO", "Pin GPIO", "Pins GPIO"),
    "Two things use the same GPIO - choose another GPIO for one of them (Settings).":
        ("Zwei Dinge benutzen denselben GPIO – für eines einen anderen GPIO wählen (Einstellungen).",
         "Deux éléments utilisent le même GPIO – choisissez un autre GPIO pour l’un d’eux (Réglages).",
         "Due elementi usano lo stesso GPIO – scegli un altro GPIO per uno dei due (Impostazioni).",
         "Duas chaussas duvran il medem GPIO – tscherna in auter GPIO per ina da quellas (Parameters)."),
    "ID EEPROM of a HAT": ("ID-EEPROM eines HAT", "EEPROM d’identification d’un HAT", "EEPROM ID di un HAT", "EEPROM ID d’in HAT"),
    "I2C (PCA9685, battery, sensors)": ("I2C (PCA9685, Akku, Sensoren)", "I2C (PCA9685, batterie, capteurs)", "I2C (PCA9685, batteria, sensori)",
                                        "I2C (PCA9685, accu, sensors)"),
    "1-Wire temperature sensor": ("1-Wire-Temperaturfühler", "Sonde de température 1-Wire", "Sonda di temperatura 1-Wire", "Sonda da temperatura 1-Wire"),
    "PIR of the housing (build plan)": ("PIR des Gehäuses (Bauplan)", "PIR du boîtier (plan de montage)", "PIR della custodia (piano di montaggio)",
                                        "PIR da la chascha (plan da construcziun)"),
    "Thermal camera": ("Wärmebildkamera", "Caméra thermique", "Termocamera", "Camera termica"),
    "SPI CE0": ("SPI CE0", "SPI CE0", "SPI CE0", "SPI CE0"),
    "SPI (thermal camera)": ("SPI (Wärmebildkamera)", "SPI (caméra thermique)", "SPI (termocamera)", "SPI (camera termica)"),
    "UART (GPS module)": ("UART (GPS-Modul)", "UART (module GPS)", "UART (modulo GPS)", "UART (modul GPS)"),
    "Servo pan without PCA9685": ("Servo Schwenken ohne PCA9685", "Servo panoramique sans PCA9685", "Servo panoramica senza PCA9685",
                                  "Servo girar senza PCA9685"),
    "Servo tilt without PCA9685": ("Servo Neigen ohne PCA9685", "Servo inclinaison sans PCA9685", "Servo inclinazione senza PCA9685",
                                   "Servo pender senza PCA9685"),
    "Wind sensor": ("Windsensor", "Capteur de vent", "Sensore del vento", "Sensur da vent"),
    "Geekworm X1206 (power in)": ("Geekworm X1206 (Strom am Eingang)", "Geekworm X1206 (courant à l’entrée)", "Geekworm X1206 (corrente in ingresso)",
                                  "Geekworm X1206 (current a l’entrada)"),
    "Geekworm X1206 (charging)": ("Geekworm X1206 (Laden)", "Geekworm X1206 (charge)", "Geekworm X1206 (ricarica)", "Geekworm X1206 (chargiar)"),
    "Charge LED": ("Lade-LED", "LED de charge", "LED di carica", "LED da chargiar"),
    "Button «Protection»": ("Taste «Schutz»", "Touche « Protection »", "Tasto «Protezione»", "Tasta «Protecziun»"),
    "Button «Acknowledge alarm»": ("Taste «Alarm quittieren»", "Touche « Acquitter l’alarme »", "Tasto «Conferma allarme»", "Tasta «Quittar l’alarm»"),
    "Button «Battery level»": ("Taste «Akkustand»", "Touche « Niveau de batterie »", "Tasto «Livello batteria»", "Tasta «Stadi da l’accu»"),
    "Relay": ("Relais", "Relais", "Relè", "Relais"),
    "Relay 1": ("Relais 1", "Relais 1", "Relè 1", "Relais 1"),
    "build plan": ("Bauplan", "plan de montage", "piano di montaggio", "plan da construcziun"),
    "Sensor": ("Sensor", "Capteur", "Sensore", "Sensur"),
    _XBTN_H_ON: ("Eine zusätzliche Taste am Gerät (z. B. eine Taste einer 1×4-Tastatur): von ihrem GPIO nach GND, interner Pull-up – gleich "
                 "verdrahtet wie «Schutz». Eine 1×4-Folientastatur hat 5 Leitungen: die gemeinsame an GND, die 4 Tasten an je einen GPIO. "
                 "Kurz, lang und doppelt drücken machen je, was du hier wählst; jeder Druck steht im Protokoll.",
                 "Une touche supplémentaire sur l’appareil (p. ex. une touche d’un clavier 1×4) : de son GPIO vers GND, pull-up interne – même "
                 "câblage que « Protection ». Un clavier à membrane 1×4 a 5 fils : le commun vers GND, les 4 touches chacune vers un GPIO. "
                 "Pression courte, longue et double font chacune ce que vous choisissez ici ; chaque pression est dans le journal.",
                 "Un tasto aggiuntivo sull’apparecchio (p. es. un tasto di una tastiera 1×4): dal suo GPIO a GND, pull-up interno – stesso "
                 "cablaggio di «Protezione». Una tastiera a membrana 1×4 ha 5 fili: il comune a GND, i 4 tasti ciascuno a un GPIO. "
                 "Pressione breve, lunga e doppia fanno ciascuna ciò che scegli qui; ogni pressione è nel protocollo.",
                 "Ina tasta supplementara vi da l’apparat (p. ex. ina tasta d’ina tastatura 1×4): da ses GPIO a GND, pull-up intern – colliada "
                 "sco «Protecziun». Ina tastatura da folia 1×4 ha 5 fils: il communabel a GND, las 4 tastas mintgina ad in GPIO. "
                 "Smatgar curt, lung e dubel fa mintgamai quai che ti tschernas qua; mintga smatg è en il protocol."),
    _XBTN_H_GPIO: ("Nur freie GPIOs stehen zur Wahl: nicht I2C (2 / 3), Wärmebildkamera und SPI (7–11, 23, 24), UART (14 / 15), der Geekworm "
                   "X1206 (6 / 16), die Lade-LED, die anderen Tasten, Relais, Lichter, Sensoren, PIR (5) und 1-Wire (4) des Bauplans.",
                   "Seuls les GPIO libres sont proposés : pas l’I2C (2 / 3), la caméra thermique et le SPI (7–11, 23, 24), l’UART (14 / 15), le "
                   "Geekworm X1206 (6 / 16), la LED de charge, les autres touches, relais, lumières, capteurs, PIR (5) et 1-Wire (4) du plan.",
                   "Si possono scegliere solo GPIO liberi: non I2C (2 / 3), termocamera e SPI (7–11, 23, 24), UART (14 / 15), il Geekworm "
                   "X1206 (6 / 16), il LED di carica, gli altri tasti, relè, luci, sensori, PIR (5) e 1-Wire (4) del piano.",
                   "Mo GPIOs libers stattan a disposiziun: betg I2C (2 / 3), camera termica e SPI (7–11, 23, 24), UART (14 / 15), il Geekworm "
                   "X1206 (6 / 16), la LED da chargiar, las autras tastas, relais, glischs, sensors, PIR (5) ed 1-Wire (4) dal plan."),
    _XBTN_H_ACT: ("Was ein Druck macht. «Mit Blinki / Claude sprechen» braucht die Zusatzdaten und eine Spracherkennung. «SOS-Lampe» nur "
                  "für einen langen Druck von mindestens 3 s. Schutz ausschalten geht hier nicht – nur mit der Taste «Schutz».",
                  "Ce que fait une pression. « Parler à Blinki / Claude » nécessite les données supplémentaires et une reconnaissance vocale. "
                  "« Lampe SOS » seulement pour une pression longue d’au moins 3 s. Désactiver la protection n’est pas possible ici – seulement "
                  "avec la touche « Protection ».",
                  "Cosa fa una pressione. «Parlare con Blinki / Claude» richiede i dati aggiuntivi e un riconoscimento vocale. «Lampada SOS» "
                  "solo per una pressione lunga di almeno 3 s. Spegnere la protezione qui non è possibile – solo con il tasto «Protezione».",
                  "Tge in smatg fa. «Discurrer cun Blinki / Claude» basegna las datas supplementaras ed ina renconuschientscha da la vusch. "
                  "«Lampa SOS» mo per in smatg lung d’almain 3 s. Deactivar la protecziun na va betg qua – mo cun la tasta «Protecziun»."),
    _XBTN_H_DBL: ("Zwei kurze Drücke innerhalb dieser Zeit zählen als «doppelt». Ohne Aufgabe für «doppelt» kommt «kurz» sofort.",
                  "Deux pressions courtes dans ce délai comptent comme « double ». Sans tâche pour « double », « court » vient tout de suite.",
                  "Due pressioni brevi entro questo tempo contano come «doppio». Senza compito per «doppio», «breve» arriva subito.",
                  "Dus smatgs curts entaifer quest temp quintan sco «dubel». Senza incumbensa per «dubel» vegn «curt» immediat."),
    "Off.": ("Aus.", "Désactivé.", "Spento.", "Ora."),
    "350 ms.": ("350 ms.", "350 ms.", "350 ms.", "350 ms."),
}
for _g in sorted({g for g in XBTN_DEF_GPIO}):
    _HX_XBTN[f"GPIO {_g}."] = (f"GPIO {_g}.",) * 4
for _i in range(1, XBTN_N + 1):                               # the labels of the settings (one per button)
    for _suf, _tx in (("", ("", "", "", "")), (": name", (": Name", " : nom", ": nome", ": num")), (": GPIO", (": GPIO",) * 4),
                      (": short", (": kurz", " : court", ": breve", ": curt")), (": long", (": lang", " : long", ": lunga", ": lung")),
                      (": double", (": doppelt", " : double", ": doppia", ": dubel"))):
        _HX_XBTN[f"Extra button {_i}{_suf}"] = tuple(b.replace("{n}", str(_i)) + t for b, t in zip(_HX_XBTN["Extra button {n}"], _tx))
hx_register(_HX_XBTN)

# ---- the manual: one paragraph at the end of «Licht & Ton» (5 languages) ---------------------------------------------------------------
HELP_XBTN = {
    "de": '<p id="xbtn-help"><b>🔘 Weitere Tasten:</b> bis zu 4 Zusatztasten (z. B. eine 1×4-Folientastatur) frei belegen – Einstellungen → '
          'Licht &amp; Ton → Tasten → «Zusatztaste 1–4». Jede Taste zwischen ihrem GPIO und GND (interner Pull-up); bei der Folie die '
          'gemeinsame Leitung an GND. Zur Wahl stehen nur freie GPIOs (ab Werk 25, 20, 21, 19). Kurz, lang und doppelt drücken haben je eine '
          'Aufgabe: mit Blinki / Claude sprechen, Status ansagen, Radio an / aus, nächster Sender, lauter, leiser, Licht an / aus, «Gäste '
          'erwartet», Foto, 10-s-Clip, Kopf in Grundstellung, Patrouille, SOS-Lampe (nur lang, mind. 3 s). Schutz ausschalten geht nur mit '
          'der Taste «Schutz». Zwei Dinge auf demselben GPIO meldet die Selbstdiagnose. Nur der Administrator ändert die Belegung.</p>',
    "en": '<p id="xbtn-help"><b>🔘 Extra buttons:</b> up to 4 extra buttons (e.g. a 1×4 membrane keypad), free to assign – Settings → '
          'Light &amp; sound → Buttons → «Extra button 1–4». Each button between its GPIO and GND (internal pull-up); with the keypad the '
          'common wire to GND. Only free GPIOs can be chosen (default 25, 20, 21, 19). Short, long and double press have one job each: '
          'talk to Blinki / Claude, announce the status, radio on / off, next station, louder, quieter, light on / off, «guests expected», '
          'photo, 10-s clip, head to the home position, patrol, SOS lamp (long only, at least 3 s). Switching the protection off only with '
          'the button «Protection». Two things on the same GPIO are shown by the self-check. Only the administrator changes the buttons.</p>',
    "fr": '<p id="xbtn-help"><b>🔘 Touches supplémentaires :</b> jusqu’à 4 touches (p. ex. un clavier à membrane 1×4) librement '
          'attribuables – Réglages → Lumière et son → Touches → « Touche supplémentaire 1–4 ». Chaque touche entre son GPIO et GND (pull-up '
          'interne) ; avec le clavier, le fil commun vers GND. Seuls les GPIO libres sont proposés (par défaut 25, 20, 21, 19). Pression courte, '
          'longue et double ont chacune une tâche : parler à Blinki / Claude, annoncer l’état, radio marche / arrêt, station suivante, plus '
          'fort, moins fort, lumière, « invités attendus », photo, clip de 10 s, tête en position de base, patrouille, lampe SOS (longue '
          'seulement, au moins 3 s). Désactiver la protection seulement avec la touche « Protection ». Deux éléments sur le même GPIO sont '
          'signalés par l’autodiagnostic. Seul l’administrateur modifie les touches.</p>',
    "it": '<p id="xbtn-help"><b>🔘 Tasti aggiuntivi:</b> fino a 4 tasti (p. es. una tastiera a membrana 1×4) da assegnare liberamente – '
          'Impostazioni → Luce e suono → Tasti → «Tasto aggiuntivo 1–4». Ogni tasto tra il suo GPIO e GND (pull-up interno); con la tastiera '
          'il filo comune a GND. Si possono scegliere solo GPIO liberi (predefiniti 25, 20, 21, 19). Pressione breve, lunga e doppia hanno '
          'ciascuna un compito: parlare con Blinki / Claude, annunciare lo stato, radio acceso / spento, stazione successiva, più forte, più '
          'piano, luce, «ospiti attesi», foto, clip di 10 s, testa in posizione base, pattuglia, lampada SOS (solo lunga, almeno 3 s). '
          'Spegnere la protezione solo con il tasto «Protezione». Due elementi sullo stesso GPIO sono segnalati dall’autodiagnosi. Solo '
          'l’amministratore modifica i tasti.</p>',
    "rm": '<p id="xbtn-help"><b>🔘 Ulteriuras tastas:</b> fin 4 tastas supplementaras (p. ex. ina tastatura da folia 1×4) libramain '
          'attribuiblas – Parameters → Glisch e tun → Tastas → «Tasta supplementara 1–4». Mintga tasta tranter ses GPIO e GND (pull-up '
          'intern); tar la tastatura il fil communabel a GND. Mo GPIOs libers stattan a disposiziun (da fabrica 25, 20, 21, 19). Smatgar '
          'curt, lung e dubel han mintgamai in’incumbensa: discurrer cun Blinki / Claude, annunziar il status, radio en / ora, proxim '
          'emetter, pli ferm, pli plaun, glisch, «giasts spetgads», foto, clip da 10 s, chau en posiziun da basa, patrulla, lampa SOS (mo '
          'lung, almain 3 s). Deactivar la protecziun mo cun la tasta «Protecziun». Duas chaussas sin il medem GPIO mussa l’autodiagnosa. '
          'Mo l’administratur mida las tastas.</p>',
}


def _help_xbtn(doc, lang):
    i = doc.find('<section id="lightsound"')
    if i < 0 or 'id="xbtn-help"' in doc:
        return doc
    j = doc.find("</section>", i)
    return doc[:j] + HELP_XBTN[lang] + doc[j:] if j >= 0 else doc


_hp_en_xbtn = HELP_PAGE.find('<div lang="en">')
if _hp_en_xbtn > 0:
    HELP_PAGE = _help_xbtn(HELP_PAGE[:_hp_en_xbtn], "de") + _help_xbtn(HELP_PAGE[_hp_en_xbtn:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_xbtn(HELP_X[_L], _L)


# ---- self-test ------------------------------------------------------------------------------------------------------------------------
def xbtn_selftest():
    """short / long / double with a fake clock, SOS only long (≥ 3 s), busy pins not offered, conflicts, rights, texts"""
    keep = {k: CFG.get(k) for k in list(XBTN_DEFAULTS) + ["btn_on", "btn_gpio_protect", "btn_long_s", "btn_debounce_ms"]}
    try:
        p = XBtnPress("t", 0.05, 1.5, 0.35, True)

        def run(seq):
            out = []
            for lvl, t in seq:
                out += p.feed(lvl, t)
            return out
        assert run([(True, 0.0), (True, 0.1), (False, 0.2), (False, 0.3), (False, 0.7)]) == ["short"]
        assert run([(True, 1.0), (True, 1.1), (False, 1.15), (False, 1.25), (True, 1.3), (True, 1.4), (False, 1.45), (False, 1.55)]) == ["double"]
        assert run([(True, 2.0), (True, 2.1), (True, 3.6), (False, 3.7), (False, 3.8), (False, 4.5)]) == ["long"]
        p.want_double = False
        assert run([(True, 5.0), (True, 5.1), (False, 5.2), (False, 5.3)]) == ["short"], "no double job: short at once"
        CFG.update(xbtn1_long="sos", xbtn1_short="sos", xbtn1_double="sos", btn_long_s=1.5)
        assert xbtn_action(1, "long") == "sos" and xbtn_action(1, "short") == "none" and xbtn_action(1, "double") == "none"
        assert xbtn_long_s(1) >= 3.0, "SOS: at least 3 s"
        assert "sos" not in dict(text_choice_pairs("xbtn1_short")) and "sos" in dict(text_choice_pairs("xbtn1_long"))
        assert not any(a in ("off", "disarm", "protect_off") for a in XBTN_ACTS), "protection off is no job"
        CFG.update(btn_on=True, btn_gpio_protect="12")
        free = [g for g, _t in text_choice_pairs("xbtn2_gpio") if g]
        for g in ("2", "3", "7", "9", "10", "11", "12", "14", "15", "6", "16", "23", "24"):
            assert g not in free, (g, free)
        CFG.update(xbtn1_on=True, xbtn2_on=True, xbtn1_gpio="25", xbtn2_gpio="25")
        CFG.update(xbtn1_name="", xbtn2_name="")
        assert (25, ["Extra button 1", "Extra button 2"]) in gpio_konflikte(), gpio_konflikte()
        assert 25 not in xbtn_gpio_ok().values()
        for k in XBTN_DEFAULTS:
            assert k in USER_SETTINGS_DENY and k in APPKEY_DENY_KEYS, k
        assert tr("Extra button 3", "de") == "Zusatztaste 3" and tr("Talk to Blinki / Claude", "rm")
        assert 'id="xbtn-help"' in HELP_PAGE
    finally:
        CFG.update(keep)
    return "short / long / double, SOS only long (≥ 3 s), busy GPIOs left out, conflicts, administrator only, texts"


SELFTEST_EXTRA.append(("Extra buttons: short / long / double, SOS long, free GPIOs, conflicts (639zzzzzzzzzzt)", xbtn_selftest))
