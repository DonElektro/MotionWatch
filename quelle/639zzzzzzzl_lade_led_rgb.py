#@ MoveEye – Teil 639zzzzzzzl: RGB-Lade-LED (PCA9685 Kanal 8/9/10, frei wählbar) in der gemeinsamen Blinksprache – Akkustand als 1 Blitz alle 10 s (grün / gelb / orange / rot, Schwellen einstellbar), lädt = atmen, voll am Netz = grün 1 Min., Solar = türkis atmen, Netz ohne Akku = blau, Abschalten droht = rot schnell, zu heiss / Akku-Chip weg = rot/blau im Wechsel; «Akkustand zeigen auf …» (Taste «Alarm quittieren» ohne Alarm, eigene Taste, Klatschen, QR-Karte, Web / Fenster): 1–5 Blitze in der Akkufarbe; Nachtverhalten pro LED, Test-Knopf; Web, Fenster, Anleitung, Selbsttest. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: hardware, programm
#@ Einstieg: _tcp_639zzzzzzzl() (TEXT_CHOICE_HOOKS), cled_tap(), cled_channels()
#@ Überschreibt: App._build_section (639zzzzzx), Hardware._lights (639zzz), clap_action (639zzzzzzw), led_button_event (639zzzzzzw),
#@    led_routes (599c), qrk_exec (639zzzzzzw), qrk_make_param (639zzzzzzw), qrk_what (639zzzzzzw)
#@ Startet: –
#@ Tests: werkzeuge/led_blinksprache_test.py, blink_selftest
#@ Entscheide: Gemeinsame Blinksprache beider LEDs, RGB-Lade-LED an PCA9685 (Besitzer 01.12.2026); «Akkustand zeigen» nicht über «Schutz» (01.12.2026)
# ----------------------------------------------------------------------------
# Auftrag Besitzer (01.12.2026, für das nächste MoveEye-Release):
#   * gemeinsame Blinksprache beider LEDs (163a led_pat): dauernd = Zustand · atmen = etwas ist im Gang · 1 Blitz = Lebenszeichen
#     / Info · 2 Blitze = Hinweis · schnell = Achtung · zwei Farben im Wechsel = Fehler; nie mehr als 3 Blitze pro Sekunde.
#   * RGB-Lade-LED an PCA9685 Kanal 8 / 9 / 10 (wählbar), gemeinsame Kathode / Anode, PWM gedimmt (led_duty, Gamma 2.2).
#     Die einfarbige Lade-LED an GPIO 13 (639zi) bleibt daneben als Rückfall / Option (beide dürfen gleichzeitig an sein).
#     Was sie zeigt (das erste, was zutrifft und eingeschaltet ist): Test > Akkustand antippen > Fehler (zu heiss: Fühler im
#     Gehäuse über cled_hot_c; Akku-Chip antwortet 30 s nicht mehr) rot/blau im Wechsel > Abschalten droht (Akkubetrieb, höchstens
#     ups_shutdown_pct + 3 %) rot schnell > lädt mit Solar (STATE["solar"] über 0,5 W) türkis atmen > lädt: Akkufarbe atmen >
#     voll am Netz grün dauernd, nach cled_full_s (60 s) aus > Netz ohne Akku (kein Akku-Wert) blau dauernd > Akkustand 1 Blitz
#     alle cled_level_s (10 s) in der Akkufarbe: über 60 % grün, 30–60 gelb, 15–30 orange, unter 15 rot (Schwellen einstellbar).
#   * «Akkustand zeigen» (Entscheid Besitzer 01.12.2026): NICHT über «Schutz». Ab Werk die Taste «Alarm quittieren», wenn gerade
#     kein Alarm ist (ist einer aktiv, quittiert sie wie bisher, mit Vorrang); wählbar dazu: eine eigene Taste an einem freien GPIO
#     (ab Werk aus; nie der GPIO einer anderen Taste, der Lade-LED oder des X1206), Klatschen (nur eine Anzahl, die sonst nichts
#     tut), QR-Karte «🔋 Akkustand zeigen», Knopf in Web und Fenster. Läuft eine Wanderung (639zzzzzzw), setzt «Alarm quittieren»
#     ohne Alarm weiter die Tour-Marke (kein Akkustand). Anzeige: 1–5 Blitze (je 20 %) in der Akkufarbe – auf der RGB-Lade-LED,
#     ohne sie (oder mit dem Simulator) auf der Status-LED (163a, Ebene «battery»).
#   * Nacht pro LED: «wie die Status-LED» (ab Werk, wie bisher) / an / gedimmt / aus / nur Wichtiges (Fehler, Abschalten droht).
#   * Simulator: zeigt die RGB-Lade-LED (noch) nicht – sim_state bleibt unverändert (Sim pausiert); mit dem Simulator zeigt die
#     Status-LED des simulierten Kopfes den Akkustand beim Antippen (Taste «Alarm quittieren» im Fenster «Gerät»).
# Nicht mit echter Hardware getestet (erfundener PCA9685, erfundene Akku-Werte, erfundene Uhr).
# Test: werkzeuge/led_blinksprache_test.py
# ----------------------------------------------------------------------------
CLED_DEF = {
    "cled_on": False, "cled_ch_r": 8, "cled_ch_g": 9, "cled_ch_b": 10, "cled_common": "cathode", "cled_bright": 40,
    "cled_night": "status", "cled_night_bright": 5,
    "cled_pct_hi": 60, "cled_pct_mid": 30, "cled_pct_low": 15, "cled_level_s": 10, "cled_full_s": 60, "cled_hot_c": 45,
    "cled_col_hi": "green", "cled_col_mid": "yellow", "cled_col_low": "orange", "cled_col_crit": "red",
    "cled_col_solar": "turquoise", "cled_col_full": "green", "cled_col_mains": "blue", "cled_col_shutdown": "red",
    "cled_col_fault1": "red", "cled_col_fault2": "blue",
    "cled_sig_level": True, "cled_sig_charging": True, "cled_sig_solar": True, "cled_sig_full": True, "cled_sig_mains": True,
    "cled_sig_shutdown": True, "cled_sig_fault": True,
    "cled_tap_clap": "0", "cled_tap_qr": True,
}
for _k, _v in CLED_DEF.items():
    CFG.setdefault(_k, _v); DEFAULTS.setdefault(_k, _v); FACTORY_CFG.setdefault(_k, _v)
for _k in ("cled_tap_gpio", "cled_tap_ack"):                 # defaults in 163a (LED_DEFAULTS) - the factory copy here
    FACTORY_CFG.setdefault(_k, LED_DEFAULTS[_k])
CLED = {"mode": "off", "why": "", "mode_t0": 0.0, "test_t0": -1e9, "tap": None, "chip_seen": False, "chip_t": 0.0, "chip_lost": False, "last_b": None, "last": None,
        "hw": "none", "frame": None, "err_t": 0.0}
CLED_MODES = ("fault", "shutdown", "solar", "charging", "full", "mains", "level")
CLED_MODE_NAMES = {"level": "battery level: 1 flash every few seconds", "charging": "charging: breathing", "solar": "solar charging: breathing",
                   "full": "full at the mains: steady, then off", "mains": "mains without battery: steady", "shutdown": "shutdown soon: fast",
                   "fault": "fault: two colours in turn", "off": "off", "tap": "Battery level", "test": "LED test", "dark": "off at night"}
CLED_WHY = {"hot": "too hot", "chip": "the battery chip does not answer"}
CLED_TEST_SEQ = ("@hi", "@mid", "@low", "@crit", "@solar", "@mains", "@fault1", "@fault2")
CLED_SOLAR_W = 0.5
CLED_SHUT_MARGIN = 3
CLED_CHIP_S = 30.0


def _cled_int(k, lo, hi):
    try:
        return max(lo, min(hi, int(float(CFG.get(k, CLED_DEF.get(k, lo))))))
    except (TypeError, ValueError):
        return int(CLED_DEF.get(k, lo))


def cled_colour(k):
    c = str(CFG.get(k) or CLED_DEF.get(k, "off"))
    return c if c in LED_RGB else str(CLED_DEF.get(k, "off"))


def cled_level_col(pct):
    """the battery colour: over «hi» green, from «mid» yellow, from «low» orange, below red (colours editable)"""
    p = int(pct or 0)
    hi, mid, low = _cled_int("cled_pct_hi", 5, 99), _cled_int("cled_pct_mid", 2, 98), _cled_int("cled_pct_low", 1, 97)
    if p > hi:
        return cled_colour("cled_col_hi")
    if p >= mid:
        return cled_colour("cled_col_mid")
    if p >= low:
        return cled_colour("cled_col_low")
    return cled_colour("cled_col_crit")


def cled_night_rule():
    r = CFG.get("cled_night", "status")
    return CFG.get("led_night", "dim") if r not in ("normal", "dim", "off", "important") else r


def cled_mode(b, env_t=None, solar_w=None):
    """-> (mode, why) from the battery value (pure apart from CFG / CLED["chip_*"]): the first that applies and is switched on"""
    b = b or {}
    on = bool(b.get("on"))
    pct = b.get("pct") if on else None
    ups = b.get("src") == "ups"
    on_batt = bool(b.get("on_battery")) if ups else on           # the powerbank estimate knows no mains: always «on the battery»
    solar = solar_w is not None and float(solar_w) >= CLED_SOLAR_W
    cand = []
    if CLED.get("chip_lost") and CFG.get("ups_on") and not (on and ups):
        cand.append(("fault", "chip"))
    if env_t is not None and float(env_t) >= _cled_int("cled_hot_c", 30, 80):
        cand.append(("fault", "hot"))
    if pct is not None and on_batt and int(pct) <= (_led_int("ups_shutdown_pct", 0, 50) if ups else 0) + CLED_SHUT_MARGIN:
        cand.append(("shutdown", ""))
    if on and b.get("charging"):
        if solar:
            cand.append(("solar", ""))
        cand.append(("charging", ""))
    elif on and solar and not ups and pct is not None:
        cand.append(("solar", ""))                               # the panel charges the powerbank
    if ups and on and not on_batt and (b.get("full") or (pct is not None and int(pct) >= CHARGE_LED_FULL_PCT)):
        cand.append(("full", ""))
    if not on:
        cand.append(("mains", ""))                               # no battery value: the device runs on the mains
    if pct is not None:
        cand.append(("level", ""))
    for m, why in cand:
        if CFG.get("cled_sig_" + m, True):
            return m, why
    return "off", ""


def cled_frame(now, b=None, dark=False, saving=False, env_t=None, solar_w=None):
    """-> {"col", "rgb", "br", "layer", "mode"} of the RGB charge LED at the moment «now» (fake clock in the self-test)"""
    day = _cled_int("cled_bright", 1, 100) / 100.0
    low = min(day, _cled_int("cled_night_bright", 1, 100) / 100.0)
    rule = cled_night_rule()
    night = bool(dark) and rule != "normal"
    br = low if (night or saving) else day

    def out(col, k, layer):
        lit = col != "off" and k > 0
        return {"col": col if lit else "off", "rgb": LED_RGB.get(col, (0.0, 0.0, 0.0)) if lit else (0.0, 0.0, 0.0),
                "br": max(0.0, min(1.0, br * k)) if lit else 0.0, "layer": layer}
    if not CFG.get("cled_on"):
        return out("off", 0.0, "dark")
    t = now - CLED["test_t0"]
    if 0.0 <= t < LED_TEST_STEP * len(CLED_TEST_SEQ):
        br = day
        return out(cled_colour("cled_col_" + CLED_TEST_SEQ[int(t / LED_TEST_STEP)][1:]), 1.0, "test")
    tap = CLED.get("tap")
    if tap and 0.0 <= now - tap["t"] < led_pat_len("nflash", tap["n"]):
        br = max(br, 0.25)
        return out(tap["col"], led_pat("nflash", now - tap["t"], n=tap["n"]), "tap")
    pct = (b or {}).get("pct") if (b or {}).get("on") else None
    mode, why = cled_mode(b, env_t, solar_w)
    if mode != CLED["mode"]:
        CLED.update(mode=mode, mode_t0=now)
    CLED["why"] = why
    ph = now - CLED["mode_t0"]
    if night and (rule == "off" or (rule == "important" and mode not in ("fault", "shutdown"))):
        return out("off", 0.0, "dark")
    if mode == "fault":
        return out(cled_colour("cled_col_fault1") if led_pat("alt", ph) else cled_colour("cled_col_fault2"), 1.0, mode)
    if mode == "shutdown":
        return out(cled_colour("cled_col_shutdown"), led_pat("fast", ph), mode)
    if mode == "solar":
        return out(cled_colour("cled_col_solar"), led_pat("breathe", ph), mode)
    if mode == "charging":
        return out(cled_level_col(pct), led_pat("breathe", ph), mode)
    if mode == "full":
        return out(cled_colour("cled_col_full"), 1.0 if ph < _cled_int("cled_full_s", 0, 3600) else 0.0, mode)
    if mode == "mains":
        return out(cled_colour("cled_col_mains"), 1.0, mode)
    if mode == "level":
        return out(cled_level_col(pct), led_pat("flash1", ph, float(_cled_int("cled_level_s", 2, 120))), mode)
    return out("off", 0.0, "off")


def cled_inputs():
    """battery value, darkness, battery saver, temperature in the housing, solar power - each may be missing"""
    b = STATE.get("battery") or {}
    try:
        dark = bool(is_dark())
    except Exception:
        dark = False
    try:
        saving = bool(batt_save_active())
    except NameError:
        saving = False
    env = STATE.get("env") or {}
    sol = STATE.get("solar") or {}
    return b, dark, saving, env.get("t") if isinstance(env, dict) else None, sol.get("w") if sol.get("ok") else None


def cled_tick(now=None):
    now = led_now() if now is None else now
    b, dark, saving, env_t, solar_w = cled_inputs()
    if b.get("on") and b.get("src") == "ups":
        CLED.update(chip_seen=True, chip_t=now, chip_lost=False, last_b=dict(b))
    elif CLED["chip_seen"] and CFG.get("ups_on"):
        if now - CLED["chip_t"] < CLED_CHIP_S:
            b = CLED.get("last_b") or b                      # a short hiccup of the chip: the last value, no «mains», no fault yet
        else:
            CLED["chip_lost"] = True
    fr = cled_frame(now, b, dark, saving, env_t, solar_w)
    CLED["frame"] = fr
    pct = b.get("pct") if b.get("on") else None
    STATE["cled"] = {"on": bool(CFG.get("cled_on")), "mode": CLED["mode"] if fr["layer"] not in ("test", "tap", "dark") else fr["layer"],
                     "why": CLED["why"], "layer": fr["layer"], "col": fr["col"], "rgb": LED_HEX.get(fr["col"], "#000000") if fr["br"] > 0 else "#000000",
                     "br": round(fr["br"], 3), "pct": pct, "pct_col": cled_level_col(pct) if pct is not None else "",
                     "night": bool(dark) and cled_night_rule() != "normal", "hw": CLED["hw"], "ch": cled_channels()}
    return fr


def cled_label(lang=None):
    s = STATE.get("cled") or {}
    if not CFG.get("cled_on"):
        return tr("RGB charge LED: off", lang)
    m = s.get("mode") or "off"
    txt = tr("RGB charge LED", lang) + ": " + tr(CLED_MODE_NAMES.get(m, "off"), lang)
    if s.get("why") and m == "fault":
        txt += f" ({tr(CLED_WHY.get(s['why'], s['why']), lang)})"
    if s.get("pct") is not None:
        txt += f" · {tr('Battery', lang)} {s['pct']} % ({tr(s.get('pct_col') or 'off', lang)})"
    if s.get("night"):
        txt += " · " + tr({"dim": "night: dimmed", "important": "night: only important", "off": "night: off"}.get(cled_night_rule(), "night: dimmed"), lang)
    return txt


# ---- «show the battery level» (antippen) ------------------------------------------------------------------------------------
def cled_shows():
    """True when the RGB charge LED itself can show it (switched on, its channels free, no simulator) - else the status LED"""
    return bool(CFG.get("cled_on")) and CLED["hw"] == "pca"


def cled_tap(src="web"):
    """1-5 flashes (20 % each) in the battery colour -> English text for the log / the answer"""
    b = STATE.get("battery") or {}
    pct = b.get("pct") if b.get("on") else None
    now = led_now()
    if pct is None:
        led_flash("red", 1.0, 3.0)                               # «refused»: no battery value
        log_event("sys", f"Battery level ({src}): no battery value")
        return "no battery value"
    n = max(1, min(5, int(math.ceil(max(0, int(pct)) / 20.0))))
    col = cled_level_col(pct)
    tap = {"t": now, "n": n, "col": col}
    if cled_shows():
        CLED["tap"] = tap
    else:
        LED["tap"] = tap
    log_event("sys", f"Battery level shown ({src}): {pct} % = {n} flashes {col}" + ("" if cled_shows() else " (status LED)"))
    return f"{pct} % · {n}× {col}"


def cled_test():
    CLED["test_t0"] = led_now()
    log_event("sys", "RGB charge LED: test (all colours)")
    return True


# ---- the output: PCA9685 channels (like the status LED, 163a) ------------------------------------------------------------------
def cled_channels():
    return [_cled_int(k, 0, 15) for k in ("cled_ch_r", "cled_ch_g", "cled_ch_b")]


def cled_channel_conflict():
    """a channel of the RGB charge LED that a servo, a light, the wide IR light or the status LED uses (or twice) -> it, else None"""
    used = {int(CFG.get("pca_pan_ch", 0)), int(CFG.get("pca_tilt_ch", 1))}
    for k in ("light_white_out", "light_ir_out"):
        v = str(CFG.get(k) or "")
        if v.startswith("pca:") and v[4:].isdigit():
            used.add(int(v[4:]))
    if CFG.get("light_ir_wide"):
        used.add(4)
    if CFG.get("led_on", True):
        used |= set(led_channels())
    chs = cled_channels()
    for c in chs:
        if c in used or chs.count(c) > 1:
            return c
    return None


def cled_pca_write(pca, fr, force=False):
    chs = cled_channels()
    anode = CFG.get("cled_common") == "anode"
    vals = [c * fr["br"] for c in fr["rgb"]] if fr else [0.0, 0.0, 0.0]
    key = (tuple(chs), anode, tuple(round(v, 3) for v in vals))
    if not force and key == CLED.get("last"):
        return False
    for ch, v in zip(chs, vals):
        on, off = led_duty(v, anode)
        pca._set(ch, on, off)
    CLED["last"] = key
    return True


_cled_hw_lights_base = Hardware._lights


def _cled_hw_lights(self, wanted):                       # + 639zzzzzzzl: the RGB charge LED after the status LED (50 × a second)
    _cled_hw_lights_base(self, wanted)
    try:
        fr = cled_tick()
        if self.pca is None:
            CLED["hw"] = "none"; CLED["last"] = None
            return
        if not CFG.get("cled_on") or led_sim_live():
            CLED["hw"] = "sim" if CFG.get("cled_on") else "off"
            if CLED.get("last") is not None:                 # was lit by us: dark once
                cled_pca_write(self.pca, {"rgb": (0.0, 0.0, 0.0), "br": 0.0}); CLED["last"] = None
            return
        if cled_channel_conflict() is not None:
            CLED["hw"] = "conflict"; CLED["last"] = None
            return
        CLED["hw"] = "pca"
        cled_pca_write(self.pca, fr)
    except Exception as e:
        CLED["last"] = None
        if time.time() - CLED["err_t"] > 60:
            CLED["err_t"] = time.time()
            log_event("servo", f"RGB charge LED error: {e}"[:160])


# wraps: Hardware._lights (after 163 / 163a / 639zi)
Hardware._lights = _cled_hw_lights


# ---- the inputs «show the battery level on …» -----------------------------------------------------------------------------------
_led_button_event_cled = led_button_event


# wraps: led_button_event
def led_button_event(name, ev, src="GPIO"):             # + 639zzzzzzzl: «Alarm quittieren» short with no alarm = battery level
    idle = name == "ack" and ev == "short" and not LED.get("alarm") and not (SOUND.get("playing") if "SOUND" in globals() else False)
    try:
        idle = idle and not (PROTECT["esc_t"] and time.time() < PROTECT["esc_t"])
        tour = bool(WD_HOOK["on"]) and bool(CFG.get("wandern_knopf", True))     # a hike runs: the button sets the tour mark
    except NameError:
        tour = False
    r = _led_button_event_cled(name, ev, src)                   # the old way first (acknowledge, tour mark)
    if idle and not tour and CFG.get("cled_tap_ack", True):
        try:
            what = cled_tap("button «Acknowledge alarm»" + (" 🧪" if src == "simulator" else ""))
            if LED["presses"] and LED["presses"][-1].get("btn") == "ack":
                LED["presses"][-1]["what"] = (str(LED["presses"][-1].get("what") or "") + " · 🔋 " + what).strip(" ·")
        except Exception as e:
            log_event("sys", f"Battery level (button): {type(e).__name__}"[:120])
    return r


def cled_clap_pairs():
    """the clap counts that do nothing else (clap switch «nothing», not 2× for Blinki) - the chosen one stays in the list"""
    out = [("0", "– " + tr("off") + " –")]
    cur = str(CFG.get("cled_tap_clap") or "0")
    for n in (2, 3, 4):
        free = str(CFG.get(f"clap_{n}") or "none") == "none" and not (n == 2 and CFG.get("blinki_clap"))
        if free or cur == str(n):
            out.append((str(n), trf("clap {n}×", n=n) + ("" if free else " ⚠ " + tr("used by the clap switch"))))
    return out


def cled_clap_conflict():
    n = str(CFG.get("cled_tap_clap") or "0")
    if n == "0":
        return ""
    if str(CFG.get(f"clap_{n}") or "none") != "none" or (n == "2" and CFG.get("blinki_clap")):
        return "used by the clap switch"
    if not CFG.get("clap_on"):
        return "the clap switch is off (Light & sound → Clap switch)"
    return ""


_clap_action_cled = clap_action


# wraps: clap_action
def clap_action(n):                                      # + 639zzzzzzzl: n× clapping that does nothing else = battery level
    _clap_action_cled(n)
    try:
        if str(n) != str(CFG.get("cled_tap_clap") or "0") or cled_clap_conflict() or wake_clap_listens():
            return
        if WD_HOOK["on"] and int(CFG.get("wandern_klatschen") or 0) == int(n):
            return                                           # a hike runs: the clap is its mark
        what = cled_tap(f"{n}× clapped")
        SOUNDEV.update(last_act="🔋 " + what, last_act_t=time.time())
    except Exception as e:
        log_event("sys", f"Battery level (clap): {type(e).__name__}"[:120])


# QR card «🔋 Show the battery level» (639zzp, command A)
QRK_CMDS["A"] = ("battery", "🔋", "Show the battery level")
if "A" not in QRK_CMD_ORDER:
    QRK_CMD_ORDER = QRK_CMD_ORDER + "A"
_qrk_make_param_cled = qrk_make_param
_qrk_what_cled = qrk_what
_qrk_exec_cled = qrk_exec


# wraps: qrk_make_param
def qrk_make_param(cmd, d):                              # + 639zzzzzzzl
    return ("", "") if cmd == "A" else _qrk_make_param_cled(cmd, d)


# wraps: qrk_what
def qrk_what(card, lang=None, icon=True):                # + 639zzzzzzzl
    if card.get("cmd") == "A":
        return ("🔋 " if icon else "") + tr("Show the battery level", norm_lang(lang))
    return _qrk_what_cled(card, lang, icon)


# wraps: qrk_exec
def qrk_exec(card, img, who="QR card"):                  # + 639zzzzzzzl: the card «A» shows the battery level
    if card.get("cmd") != "A":
        return _qrk_exec_cled(card, img, who)
    if not CFG.get("cled_tap_qr", True):
        return False, "switched off in the settings (Charge LED)"
    w = cled_tap("QR card")
    return (w != "no battery value"), ("" if w != "no battery value" else w)


def cled_inputs_text(lang=None):
    """«Akkustand zeigen auf: Taste «Alarm quittieren» (ohne Alarm) · eigene Taste GPIO 20 · 3× klatschen · QR-Karte · Web / Fenster»"""
    p = []
    if CFG.get("cled_tap_ack", True):
        p.append(tr("button «Acknowledge alarm» (no alarm)", lang))
    g = str(CFG.get("cled_tap_gpio") or "")
    if g.isdigit():
        p.append(tr("own button", lang) + f" GPIO {g}" + ("" if "batt" in led_gpio_pins() else " ⚠ " + tr("GPIO taken", lang)))
    n = str(CFG.get("cled_tap_clap") or "0")
    if n != "0":
        c = cled_clap_conflict()
        p.append(trf("clap {n}×", lang=lang, n=n) + (" ⚠ " + tr(c, lang) if c else ""))
    if CFG.get("cled_tap_qr", True):
        p.append(tr("QR card", lang))
    p.append(tr("web / window", lang))
    return tr("Show the battery level on", lang) + ": " + " · ".join(p)


# ---- the settings: Einstellungen → Licht & Ton → «Lade-LED» (web and window read the same lists) ------------------------------------
CLED_SECTION = "Charge LED"
TOGGLES.extend([
    (CLED_SECTION, "cled_on", "RGB charge LED (PCA9685 channels 8 / 9 / 10)"),
    (CLED_SECTION, "cled_sig_level", "Battery level: 1 flash in its colour every few seconds"),
    (CLED_SECTION, "cled_sig_charging", "Charging: the battery colour breathes"),
    (CLED_SECTION, "cled_sig_solar", "Solar charging: breathes turquoise"),
    (CLED_SECTION, "cled_sig_full", "Full at the mains: steady, off after a minute"),
    (CLED_SECTION, "cled_sig_mains", "Mains without battery: steady blue"),
    (CLED_SECTION, "cled_sig_shutdown", "Shutdown soon: fast red"),
    (CLED_SECTION, "cled_sig_fault", "Too hot / battery chip does not answer: red and blue in turn"),
    (CLED_SECTION, "cled_tap_ack", "Show the battery level on: button «Acknowledge alarm» when there is no alarm"),
    (CLED_SECTION, "cled_tap_qr", "Show the battery level on: QR card «Show the battery level»"),
])
SLIDERS.extend([
    (CLED_SECTION, "cled_bright", "Brightness (%)", 5, 100, 5),
    (CLED_SECTION, "cled_night_bright", "Brightness at night (%)", 1, 50, 1),
    (CLED_SECTION, "cled_pct_hi", "Green above (%)", 30, 95, 5),
    (CLED_SECTION, "cled_pct_mid", "Yellow from (%)", 10, 80, 5),
    (CLED_SECTION, "cled_pct_low", "Orange from (%) - below red", 5, 50, 1),
    (CLED_SECTION, "cled_level_s", "Battery flash every (s)", 3, 60, 1),
    (CLED_SECTION, "cled_full_s", "Full: green for (s)", 0, 600, 10),
    (CLED_SECTION, "cled_hot_c", "Too hot from (°C, sensor in the housing)", 35, 70, 1),
    (CLED_SECTION, "cled_ch_r", "PCA9685 channel red", 0, 15, 1),
    (CLED_SECTION, "cled_ch_g", "PCA9685 channel green", 0, 15, 1),
    (CLED_SECTION, "cled_ch_b", "PCA9685 channel blue", 0, 15, 1),
])
TEXTS.extend([
    (CLED_SECTION, "cled_night", "At night", "enum", "cled_night"),
    (CLED_SECTION, "cled_tap_gpio", "Show the battery level on: own button (GPIO)", "enum", "btn_gpio"),
    (CLED_SECTION, "cled_tap_clap", "Show the battery level on: clapping", "enum", "cled_clap"),
    (CLED_SECTION, "cled_col_hi", "Colour battery high", "enum", "led_colours"),
    (CLED_SECTION, "cled_col_mid", "Colour battery medium", "enum", "led_colours"),
    (CLED_SECTION, "cled_col_low", "Colour battery low", "enum", "led_colours"),
    (CLED_SECTION, "cled_col_crit", "Colour battery very low", "enum", "led_colours"),
    (CLED_SECTION, "cled_col_solar", "Colour «Solar charging»", "enum", "led_colours"),
    (CLED_SECTION, "cled_col_full", "Colour «Full»", "enum", "led_colours"),
    (CLED_SECTION, "cled_col_mains", "Colour «Mains without battery»", "enum", "led_colours"),
    (CLED_SECTION, "cled_col_shutdown", "Colour «Shutdown soon»", "enum", "led_colours"),
    (CLED_SECTION, "cled_col_fault1", "Colour «Fault» 1", "enum", "led_colours"),
    (CLED_SECTION, "cled_col_fault2", "Colour «Fault» 2", "enum", "led_colours"),
    (CLED_SECTION, "cled_common", "LED type", "enum", "led_common"),
])
TEXT_SPECS.update({k: (kind, extra) for s, k, l, kind, extra in TEXTS if s == CLED_SECTION})
SECTIONS.append(CLED_SECTION)
MENU_TITLES.setdefault(CLED_SECTION, CLED_SECTION)
TK_SUB_ICONS[CLED_SECTION] = "🔋"
SIMPLE_SECTIONS.add(CLED_SECTION)
SIMPLE_KEYS.update({"cled_on", "cled_night", "cled_tap_ack"})
for _g in TK_GROUPS:
    if _g[0] == "lightsound" and CLED_SECTION not in _g[2]:
        _g[2].insert(_g[2].index("Status LED") + 1 if "Status LED" in _g[2] else len(_g[2]), CLED_SECTION)
_CLED_SIG_HELP = ("What the RGB charge LED shows, each line can be switched off: battery level (1 flash every 10 s: green over 60 %, "
                  "yellow 30-60 %, orange 15-30 %, red below), charging (the battery colour breathes), solar charging (turquoise), full at "
                  "the mains (green, off after a minute), mains without battery (blue), shutdown soon (fast red), too hot or the battery "
                  "chip does not answer (red and blue in turn).")
SET_HELP.update({
    "cled_on": ("A second colour LED for the battery, on the PCA9685 of the servos (channels 8 / 9 / 10 by default, common cathode or "
                "anode). The green charge LED on GPIO 13 stays as it is (Settings → Device & battery → Battery) - both may be on.", "Off (until it is wired)."),
    **{k: (_CLED_SIG_HELP, "On.") for k in ("cled_sig_level", "cled_sig_charging", "cled_sig_solar", "cled_sig_full", "cled_sig_mains",
                                            "cled_sig_shutdown", "cled_sig_fault")},
    "cled_tap_ack": ("Press «Acknowledge alarm» shortly when there is no alarm: the charge LED flashes 1-5 times in the battery colour "
                     "(20 % each; without an RGB charge LED the status LED does it). With an alarm the button acknowledges as always. "
                     "During a hike it sets the tour mark instead.", "On."),
    "cled_tap_qr": ("A QR card «Show the battery level» from the card workshop works like the button.", "On."),
    "cled_tap_gpio": ("An own button from a free GPIO to ground (internal pull-up). Only free GPIOs are offered: never the GPIO of another "
                      "button, of the charge LED or of a Geekworm X1206.", "None."),
    "cled_tap_clap": ("Clapping n times shows the battery level. Only counts that do nothing else are offered (clap switch «nothing», 2× "
                      "not with Blinki); the clap switch must be on.", "Off."),
    "cled_night": ("At night (dark): like the status LED, as by day, dimmed, off, or only important (fault, shutdown soon). Showing the "
                   "battery level on request always works.", "Like the status LED."),
})


def _cled_choice_pairs(key):
    extra = (TEXT_SPECS.get(key) or (None, None))[1]
    if extra == "cled_night":
        return [("status", tr("like the status LED")), ("normal", tr("as by day")), ("dim", tr("dimmed")), ("off", tr("LED off at night")),
                ("important", tr("only important"))]
    if extra == "cled_clap":
        return cled_clap_pairs()
    return None


# TEXT_CHOICE_HOOKS (P8d): früher Hülle um text_choice_pairs - None = nicht meine Einstellung
def _tcp_639zzzzzzzl(key):                               # + 639zzzzzzzl: night rule and clap counts of the charge LED
    return _cled_choice_pairs(key)


TEXT_CHOICE_HOOKS.append(_tcp_639zzzzzzzl)


# ---- web: API, panel in the section «Lade-LED» ----------------------------------------------------------------------------------
def cled_api(lang=None):
    L = norm_lang(lang) if lang else cur_lang()
    try:
        cled_tick()
    except Exception:
        pass
    s = dict(STATE.get("cled") or {})
    hw = {"pca": tr("PCA9685 channels", L) + " " + "/".join(str(c) for c in cled_channels()), "sim": "🧪 " + tr("with the simulator: on the status LED", L),
          "none": tr("no PCA9685 found", L), "off": tr("off", L),
          "conflict": tr("channel {n} is used by a servo, a light or the status LED", L).replace("{n}", str(cled_channel_conflict()))}.get(CLED["hw"], "")
    gl = STATE.get("charge_led") or {}
    gpio = (tr("Charge LED", L) + f" GPIO {gl.get('gpio')}: " + tr(CHARGE_LED_MODE_NAMES.get(gl.get("mode") or "off", "off"), L)) if CFG.get("charge_led_on", True) else tr("Charge LED: off", L)
    return {"ok": True, "label": cled_label(L), "hw": hw if CFG.get("cled_on") else "", "gpio": gpio, "inputs": cled_inputs_text(L), "cled": s,
            "pct_hex": LED_HEX.get(s.get("pct_col") or "off", "#39424e")}


def cled_routes(app, reply, body):
    from flask import request

    @app.route("/api/cled", methods=["GET", "POST"])
    def api_cled():
        if request.method == "GET":
            return reply(cled_api(request.args.get("lang")))
        d = body(); a = d.get("action")
        if a == "test":
            cled_test()
            if not CFG.get("cled_on"):
                led_test()                                   # no RGB charge LED: the status LED shows the test
        elif a == "show":
            cled_tap("web")
        else:
            return reply({"ok": False, "error": "unknown action"}, 400)
        return reply(cled_api(d.get("lang")))


_led_routes_cled_base = led_routes


# wraps: led_routes (599c, called once from _599c_routes)
def led_routes(app, reply, body):
    _led_routes_cled_base(app, reply, body)
    cled_routes(app, reply, body)


CLED_JS = r"""
<script>
(function () {
  try { const D = /*CLEDDE*/{}; if (typeof I18N !== "undefined" && I18N.de) for (const k in D) if (!(k in I18N.de)) I18N.de[k] = D[k]; } catch (e) {}
  const T = x => (typeof t === "function" ? t(x) : x);
  const L = () => (typeof LANG !== "undefined" ? LANG : "en");
  let BOX = null, TM = null;
  const P = d => fetch("/api/cled", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(Object.assign({lang: L()}, d))}).then(r => r.json());
  function show(j) {
    if (!BOX || !j || !j.ok) return;
    const v = j.cled || {};
    const dot = BOX.querySelector(".cleddot");
    dot.style.background = v.br > 0 ? v.rgb : "#11161d"; dot.style.boxShadow = v.br > 0 ? "0 0 10px " + v.rgb : "none";
    dot.style.borderColor = j.pct_hex || "#39424e";
    BOX.querySelector(".cledtxt").textContent = [j.label, j.hw, j.gpio].filter(Boolean).join("\n");
    BOX.querySelector(".cledin").textContent = j.inputs || "";
  }
  const load = () => fetch("/api/cled?lang=" + L(), {cache: "no-store"}).then(r => r.json()).then(show).catch(() => {});
  window.cledPanel = function (d) {
    if (d.querySelector("#cledpanel")) return;
    BOX = document.createElement("div"); BOX.className = "auxbox"; BOX.id = "cledpanel";
    const st = document.createElement("style");
    st.textContent = "#cledpanel .cledrow{display:flex;gap:12px;align-items:center}#cledpanel .cleddot{flex:none;width:26px;height:26px;border-radius:50%;border:3px solid #39424e;transition:background .15s}" +
      "#cledpanel .cledtxt{flex:1;min-width:0;white-space:pre-wrap}#cledpanel .btns{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px}#cledpanel .btns button{flex:1 1 140px}" +
      "#cledpanel .cledin{margin-top:8px;font-size:13px}";
    BOX.appendChild(st);
    const row = document.createElement("div"); row.className = "cledrow";
    const dot = document.createElement("span"); dot.className = "cleddot"; dot.setAttribute("aria-hidden", "true");
    const tx = document.createElement("div"); tx.className = "cledtxt"; row.append(dot, tx); BOX.appendChild(row);
    const bb = document.createElement("div"); bb.className = "btns";
    const b1 = document.createElement("button"); b1.type = "button"; b1.className = "cledshow"; b1.textContent = "🔋 " + T("Show the battery level");
    b1.onclick = async () => { try { show(await P({action: "show"})); } catch (e) {} };
    const b2 = document.createElement("button"); b2.type = "button"; b2.className = "cledtest"; b2.textContent = "💡 " + T("Test charge LED");
    b2.onclick = async () => { b2.disabled = true; try { show(await P({action: "test"})); } catch (e) {} setTimeout(() => { b2.disabled = false; }, 6500); };
    bb.append(b1, b2); BOX.appendChild(bb);
    const ins = document.createElement("div"); ins.className = "cledin mut"; BOX.appendChild(ins);
    d.appendChild(BOX); load();
    if (!TM) TM = setInterval(() => { if (BOX && BOX.offsetParent !== null && !document.hidden) load(); }, 400);
  };
})();
</script>
"""
CLED_JS_KEYS = ["Show the battery level", "Test charge LED"]
_CLED_GRP_OLD = '{sec: "Status LED", title: "Status LED & buttons", ic: "🔴"}, '
if _CLED_GRP_OLD in WEB_PAGE and '{sec: "Charge LED"' not in WEB_PAGE:
    WEB_PAGE = WEB_PAGE.replace(_CLED_GRP_OLD, _CLED_GRP_OLD + '{sec: "Charge LED", title: "Charge LED", ic: "🔋"}, ', 1)
_CLED_SEC = 'if (sec.id === "Status LED" && window.ledPanel) ledPanel(d);'
if _CLED_SEC in WEB_PAGE and "window.cledPanel) cledPanel(d)" not in WEB_PAGE:
    WEB_PAGE = WEB_PAGE.replace(_CLED_SEC, _CLED_SEC + '\n    if (sec.id === "Charge LED" && window.cledPanel) cledPanel(d);   // 639zzzzzzzl', 1)
WEB_PAGE = WEB_PAGE.replace("</body>", CLED_JS.replace("/*CLEDDE*/{}", "/*CLEDDE*/" + json.dumps({_k: DE.get(_k, _k) for _k in CLED_JS_KEYS}, ensure_ascii=False), 1) + "</body>", 1)


# ---- window (Tkinter): the same in Einstellungen → Licht & Ton → Lade-LED ------------------------------------------------------
_cled_tk_build_section_base = App._build_section


def _cled_tk_build_section(self, sec, sbody, settings_parent=None):
    _cled_tk_build_section_base(self, sec, sbody, settings_parent)
    if sec != CLED_SECTION:
        return
    try:
        _cled_tk_panel(self, sbody)
    except Exception as e:
        log_event("sys", f"Window: charge LED section: {e}"[:160])


def _cled_tk_panel(app, sbody):
    row = tk.Frame(sbody, bg=C["panel"]); row.pack(fill="x", pady=(4, 0))
    cv = tk.Canvas(row, width=26, height=26, bg=C["panel"], highlightthickness=0, bd=0); cv.pack(side="left", padx=(0, 8))
    dot = cv.create_oval(4, 4, 22, 22, fill="#000000", outline=C["line"], width=3)
    lbl = ttk.Label(row, text="", style="Mut.TLabel", wraplength=300, justify="left"); lbl.pack(side="left", fill="x", expand=True)
    bf = ttk.Frame(sbody); bf.pack(fill="x", pady=(6, 0))
    ttk.Button(bf, text="🔋 " + tr("Show the battery level"), command=lambda: cled_tap("window")).pack(side="left", expand=True, fill="x", padx=(0, 4))
    ttk.Button(bf, text="💡 " + tr("Test charge LED"), command=lambda: (cled_test(), None if CFG.get("cled_on") else led_test())).pack(side="left", expand=True, fill="x")
    ins = ttk.Label(sbody, text="", style="Mut.TLabel", wraplength=330, justify="left"); ins.pack(anchor="w", pady=(4, 0))

    def tick():
        try:
            if not lbl.winfo_exists():
                return
            j = cled_api()
            s = j["cled"]
            cv.itemconfig(dot, fill=s.get("rgb") if s.get("br", 0) > 0 else "#000000", outline=j.get("pct_hex") or C["line"])
            lbl.config(text="\n".join(x for x in (j["label"], j["hw"], j["gpio"]) if x))
            ins.config(text=j["inputs"])
            app.root.after(150, tick)
        except Exception:
            pass
    tick()


# wraps: App._build_section
App._build_section = _cled_tk_build_section


# ---- the manual (HELP_PAGE): Light & sound, German and English ------------------------------------------------------------------
_CLED_HELP = (
    ("Einstellungen → Licht &amp; Ton → Status-LED &amp; Tasten.</p>",
     "<p><b>💬 Blinksprache (beide LEDs gleich):</b> <i>dauernd</i> = ein Zustand · <i>atmen</i> = etwas ist im Gang · <i>1 Blitz</i> = "
     "Lebenszeichen / Info · <i>2 Blitze</i> = Hinweis · <i>schnell</i> = Achtung · <i>zwei Farben im Wechsel</i> = Fehler. Nie mehr als "
     "3 Blitze pro Sekunde. Zusätzliche Zeichen der Status-LED (jedes einzeln abschaltbar, Farbe wählbar; Alarm und Störung gehen vor): "
     "«Ich sehe dich» (Person erkannt, Schutz aus) blau 2 Blitze · Gäste erwartet türkis dauernd · Licht geht gleich an (vor dem "
     "Abschreck-Licht) weiss 2 Blitze · Aufnahme läuft kurzer roter Punkt alle 3 s · Folgen / Patrouille orange atmend · kein Netz / "
     "Internet gelb 2 Blitze alle 10 s · Update läuft violett atmend (Stecker nicht ziehen). Nachts pro LED: an, gedimmt, aus oder "
     "<i>nur Wichtiges</i> (Alarm, Störung, Update, Licht-Vorwarnung).</p>"
     "<p><b>🔋 RGB-Lade-LED:</b> eine zweite Farb-LED für den Akku (PCA9685 Kanal 8 / 9 / 10, wählbar; gemeinsame Kathode oder Anode). "
     "Akkustand als 1 Blitz alle 10 s: grün über 60 %, gelb 30–60 %, orange 15–30 %, rot darunter (Schwellen einstellbar) · lädt: "
     "die Akkufarbe atmet · Solar lädt: türkis atmend · voll am Netz: grün, nach 1 Minute aus · Netz ohne Akku: blau dauernd · "
     "Abschalten droht: rot schnell · zu heiss oder der Akku-Chip antwortet nicht: rot / blau im Wechsel. <b>Akkustand zeigen:</b> "
     "die Taste «Alarm quittieren» kurz drücken, wenn kein Alarm ist (mit Alarm quittiert sie wie immer) – die LED blitzt 1–5 Mal "
     "(je 20 %) in der Akkufarbe; ohne RGB-Lade-LED (oder mit dem Simulator) zeigt es die Status-LED. Wählbar dazu: eine eigene Taste "
     "an einem freien GPIO, Klatschen (nur eine Anzahl, die sonst nichts tut), die QR-Karte «Akkustand zeigen» und der Knopf hier. "
     "Die grüne Lade-LED an GPIO 13 bleibt. Einstellungen → Licht &amp; Ton → Lade-LED.</p>"),
    ("sound → Status LED &amp; buttons.</p>",
     "<p><b>💬 Blink language (both LEDs alike):</b> <i>steady</i> = a state · <i>breathing</i> = something is going on · <i>1 flash</i> = "
     "sign of life / info · <i>2 flashes</i> = a hint · <i>fast</i> = attention · <i>two colours in turn</i> = a fault. Never more than "
     "3 flashes a second. More signals of the status LED (each can be switched off, colour editable; alarm and faults come first): "
     "«I see you» (a person seen, protection off) blue 2 flashes · guests expected turquoise steady · the light comes on soon (before "
     "the deterrence light) white 2 flashes · recording a short red dot every 3 s · following / patrol orange breathing · no network / "
     "internet yellow 2 flashes every 10 s · update running violet breathing (do not pull the plug). At night per LED: on, dimmed, off or "
     "<i>only important</i> (alarm, fault, update, light warning).</p>"
     "<p><b>🔋 RGB charge LED:</b> a second colour LED for the battery (PCA9685 channels 8 / 9 / 10, editable; common cathode or anode). "
     "Battery level as 1 flash every 10 s: green over 60 %, yellow 30–60 %, orange 15–30 %, red below (limits editable) · charging: the "
     "battery colour breathes · solar charging: turquoise breathing · full at the mains: green, off after 1 minute · mains without "
     "battery: steady blue · shutdown soon: fast red · too hot or the battery chip does not answer: red / blue in turn. <b>Show the "
     "battery level:</b> press «Acknowledge alarm» shortly when there is no alarm (with an alarm it acknowledges as always) – the LED "
     "flashes 1–5 times (20 % each) in the battery colour; without an RGB charge LED (or with the simulator) the status LED shows it. "
     "Also selectable: an own button on a free GPIO, clapping (only a count that does nothing else), the QR card «Show the battery "
     "level» and the button here. The green charge LED on GPIO 13 stays. Settings → Light &amp; sound → Charge LED.</p>"),
)
for _a, _b in _CLED_HELP:
    if _a in HELP_PAGE and _b not in HELP_PAGE:
        HELP_PAGE = HELP_PAGE.replace(_a, _a + _b, 1)

# ---- texts (de / fr / it / rm; the key is the English text) ---------------------------------------------------------------------
_HX_BLINK = {
    # status LED (163a / 599c)
    "Update running": ("Update läuft", "Mise à jour en cours", "Aggiornamento in corso", "Actualisaziun en lavur"),
    "Light comes on": ("Licht geht an", "La lumière s’allume", "La luce si accende", "La glisch vegn envidada"),
    "I see you": ("Ich sehe dich", "Je te vois", "Ti vedo", "Jau ta ves"),
    "No internet": ("Kein Internet", "Pas d’internet", "Nessun internet", "Nagin internet"),
    "Recording": ("Aufnahme", "Enregistrement", "Registrazione", "Registraziun"),
    "Following / patrol": ("Folgen / Patrouille", "Suivre / patrouille", "Seguire / pattuglia", "Suandar / patruglia"),
    "Guests expected": ("Gäste erwartet", "Invités attendus", "Ospiti attesi", "Giasts spetgads"),
    "Battery level": ("Akkustand", "Niveau de la batterie", "Livello della batteria", "Stadi da l’accu"),
    "only important": ("nur Wichtiges", "seulement l’important", "solo l’importante", "mo l’impurtant"),
    "night: only important": ("nachts nur Wichtiges", "nuit : seulement l’important", "notte: solo l’importante", "notg: mo l’impurtant"),
    "«I see you»: 2 flashes when a person is seen while the protection is off": (
        "«Ich sehe dich»: 2 Blitze, wenn bei ausgeschaltetem Schutz eine Person erkannt wird",
        "« Je te vois » : 2 éclairs quand une personne est vue, protection désarmée",
        "«Ti vedo»: 2 lampi quando si vede una persona a protezione spenta",
        "«Jau ta ves»: 2 chametgs, sch’ina persuna vegn vesida cun la protecziun stizzada"),
    "Guests expected: steady colour": ("Gäste erwartet: Farbe dauernd", "Invités attendus : couleur fixe", "Ospiti attesi: colore fisso",
                                       "Giasts spetgads: colur cuntinuanta"),
    "The light comes on soon: 2 flashes before the deterrence light": (
        "Licht geht gleich an: 2 Blitze vor dem Abschreck-Licht", "La lumière va s’allumer : 2 éclairs avant la lumière dissuasive",
        "La luce sta per accendersi: 2 lampi prima della luce dissuasiva", "La glisch vegn prest envidada: 2 chametgs avant la glisch da spaventar"),
    "Recording: a short dot every 3 s": ("Aufnahme läuft: kurzer Punkt alle 3 s", "Enregistrement : un bref point toutes les 3 s",
                                         "Registrazione: un breve punto ogni 3 s", "Registraziun: in curt punct mintga 3 s"),
    "Following / patrol: the colour breathes": ("Folgen / Patrouille: die Farbe atmet", "Suivre / patrouille : la couleur respire",
                                                "Seguire / pattuglia: il colore respira", "Suandar / patruglia: la colur respira"),
    "No network / internet: 2 flashes every 10 s": ("Kein Netz / Internet: 2 Blitze alle 10 s", "Pas de réseau / internet : 2 éclairs toutes les 10 s",
                                                    "Nessuna rete / internet: 2 lampi ogni 10 s", "Nagina rait / internet: 2 chametgs mintga 10 s"),
    "Update running: the colour breathes (do not pull the plug)": (
        "Update läuft: die Farbe atmet (Stecker nicht ziehen)", "Mise à jour en cours : la couleur respire (ne pas débrancher)",
        "Aggiornamento in corso: il colore respira (non staccare la spina)", "Actualisaziun en lavur: la colur respira (betg trair il stecker)"),
    "«I see you» at most every (s)": ("«Ich sehe dich» höchstens alle (s)", "« Je te vois » au plus toutes les (s)",
                                      "«Ti vedo» al massimo ogni (s)", "«Jau ta ves» il pli mintga (s)"),
    "Colour «I see you»": ("Farbe «Ich sehe dich»", "Couleur « Je te vois »", "Colore «Ti vedo»", "Colur «Jau ta ves»"),
    "Colour «Guests expected»": ("Farbe «Gäste erwartet»", "Couleur « Invités attendus »", "Colore «Ospiti attesi»", "Colur «Giasts spetgads»"),
    "Colour «Light comes on»": ("Farbe «Licht geht an»", "Couleur « La lumière s’allume »", "Colore «La luce si accende»", "Colur «La glisch vegn envidada»"),
    "Colour «Recording»": ("Farbe «Aufnahme»", "Couleur « Enregistrement »", "Colore «Registrazione»", "Colur «Registraziun»"),
    "Colour «Following / patrol»": ("Farbe «Folgen / Patrouille»", "Couleur « Suivre / patrouille »", "Colore «Seguire / pattuglia»", "Colur «Suandar / patruglia»"),
    "Colour «No internet»": ("Farbe «Kein Internet»", "Couleur « Pas d’internet »", "Colore «Nessun internet»", "Colur «Nagin internet»"),
    "Colour «Update running»": ("Farbe «Update läuft»", "Couleur « Mise à jour en cours »", "Colore «Aggiornamento in corso»", "Colur «Actualisaziun en lavur»"),
    "Signals to the people around, each can be switched off and has its own colour: «I see you» (blue, 2 flashes), guests expected (turquoise, steady), the light comes on soon (white, 2 flashes), recording (a short red dot every 3 s), following / patrol (orange, breathing), no internet (yellow, 2 flashes every 10 s), update running (violet, breathing). Alarm and faults always come first.": (
        "Zeichen an die Leute in der Nähe, jedes einzeln abschaltbar und mit eigener Farbe: «Ich sehe dich» (blau, 2 Blitze), Gäste erwartet (türkis, dauernd), Licht geht gleich an (weiss, 2 Blitze), Aufnahme (kurzer roter Punkt alle 3 s), Folgen / Patrouille (orange, atmend), kein Internet (gelb, 2 Blitze alle 10 s), Update läuft (violett, atmend). Alarm und Störungen gehen immer vor.",
        "Signaux pour les personnes autour, chacun désactivable et avec sa propre couleur : « Je te vois » (bleu, 2 éclairs), invités attendus (turquoise, fixe), la lumière va s’allumer (blanc, 2 éclairs), enregistrement (un bref point rouge toutes les 3 s), suivre / patrouille (orange, respire), pas d’internet (jaune, 2 éclairs toutes les 10 s), mise à jour en cours (violet, respire). L’alarme et les pannes passent toujours avant.",
        "Segnali per le persone intorno, ognuno disattivabile e con il proprio colore: «Ti vedo» (blu, 2 lampi), ospiti attesi (turchese, fisso), la luce sta per accendersi (bianco, 2 lampi), registrazione (un breve punto rosso ogni 3 s), seguire / pattuglia (arancione, respira), nessun internet (giallo, 2 lampi ogni 10 s), aggiornamento in corso (viola, respira). Allarme e guasti hanno sempre la precedenza.",
        "Segns per la glieud enturn, mintgin stizzabel e cun atgna colur: «Jau ta ves» (blau, 2 chametgs), giasts spetgads (turchis, cuntinuant), la glisch vegn prest envidada (alv, 2 chametgs), registraziun (in curt punct cotschen mintga 3 s), suandar / patruglia (oranscha, respira), nagin internet (mellen, 2 chametgs mintga 10 s), actualisaziun en lavur (violet, respira). Alarm e disturbis han adina la precedenza."),
    # charge LED (639zzzzzzzl)
    "RGB charge LED": ("RGB-Lade-LED", "LED de charge RVB", "LED di carica RGB", "LED da chargiar RGB"),
    "RGB charge LED: off": ("RGB-Lade-LED: aus", "LED de charge RVB : éteinte", "LED di carica RGB: spento", "LED da chargiar RGB: stizzada"),
    "RGB charge LED (PCA9685 channels 8 / 9 / 10)": ("RGB-Lade-LED (PCA9685 Kanal 8 / 9 / 10)", "LED de charge RVB (canaux 8 / 9 / 10 du PCA9685)",
                                                     "LED di carica RGB (canali 8 / 9 / 10 del PCA9685)", "LED da chargiar RGB (chanals 8 / 9 / 10 dal PCA9685)"),
    "battery level: 1 flash every few seconds": ("Akkustand: 1 Blitz alle paar Sekunden", "niveau de batterie : 1 éclair toutes les quelques secondes",
                                                 "livello batteria: 1 lampo ogni pochi secondi", "stadi da l’accu: 1 chametg mintga paucs secundas"),
    "charging: breathing": ("lädt: atmet", "en charge : respire", "in carica: respira", "chargia: respira"),
    "solar charging: breathing": ("Solar lädt: atmet", "charge solaire : respire", "carica solare: respira", "chargia cun sulegl: respira"),
    "full at the mains: steady, then off": ("voll am Netz: dauernd, dann aus", "pleine sur secteur : fixe, puis éteinte",
                                            "piena in rete: fisso, poi spento", "plain vi da la rait: cuntinuant, lura stizzà"),
    "mains without battery: steady": ("Netz ohne Akku: dauernd", "secteur sans batterie : fixe", "rete senza batteria: fisso", "rait senza accu: cuntinuant"),
    "shutdown soon: fast": ("Abschalten droht: schnell", "arrêt imminent : rapide", "spegnimento imminente: veloce", "deconnectar smanatscha: svelt"),
    "fault: two colours in turn": ("Fehler: zwei Farben im Wechsel", "panne : deux couleurs en alternance", "guasto: due colori alternati",
                                   "errur: duas colurs en midada"),
    "off at night": ("nachts aus", "éteinte la nuit", "spento di notte", "stizzà la notg"),
    "too hot": ("zu heiss", "trop chaud", "troppo caldo", "memia chaud"),
    "the battery chip does not answer": ("der Akku-Chip antwortet nicht", "la puce de la batterie ne répond pas", "il chip della batteria non risponde",
                                         "il chip da l’accu na respunda betg"),
    "Battery": ("Akku", "Batterie", "Batteria", "Accu"),
    "Battery level: 1 flash in its colour every few seconds": ("Akkustand: 1 Blitz in seiner Farbe alle paar Sekunden",
                                                               "Niveau de batterie : 1 éclair dans sa couleur toutes les quelques secondes",
                                                               "Livello batteria: 1 lampo nel suo colore ogni pochi secondi",
                                                               "Stadi da l’accu: 1 chametg en sia colur mintga paucs secundas"),
    "Charging: the battery colour breathes": ("Lädt: die Akkufarbe atmet", "En charge : la couleur de la batterie respire",
                                              "In carica: il colore della batteria respira", "Chargia: la colur da l’accu respira"),
    "Solar charging: breathes turquoise": ("Solar lädt: atmet türkis", "Charge solaire : respire en turquoise", "Carica solare: respira turchese",
                                           "Chargia cun sulegl: respira turchis"),
    "Full at the mains: steady, off after a minute": ("Voll am Netz: dauernd, nach einer Minute aus", "Pleine sur secteur : fixe, éteinte après une minute",
                                                      "Piena in rete: fisso, spento dopo un minuto", "Plain vi da la rait: cuntinuant, stizzà suenter in minut"),
    "Mains without battery: steady blue": ("Netz ohne Akku: blau dauernd", "Secteur sans batterie : bleu fixe", "Rete senza batteria: blu fisso",
                                           "Rait senza accu: blau cuntinuant"),
    "Shutdown soon: fast red": ("Abschalten droht: rot schnell", "Arrêt imminent : rouge rapide", "Spegnimento imminente: rosso veloce",
                                "Deconnectar smanatscha: cotschen svelt"),
    "Too hot / battery chip does not answer: red and blue in turn": (
        "Zu heiss / Akku-Chip antwortet nicht: rot und blau im Wechsel", "Trop chaud / puce de batterie muette : rouge et bleu en alternance",
        "Troppo caldo / chip della batteria muto: rosso e blu alternati", "Memia chaud / chip da l’accu na respunda betg: cotschen e blau en midada"),
    "Show the battery level on: button «Acknowledge alarm» when there is no alarm": (
        "Akkustand zeigen auf: Taste «Alarm quittieren», wenn kein Alarm ist", "Afficher le niveau de batterie avec : bouton « Acquitter l’alarme » sans alarme",
        "Mostrare il livello batteria con: tasto «Conferma allarme» senza allarme", "Mussar il stadi da l’accu cun: buttun «Quittar l’alarm» senza alarm"),
    "Show the battery level on: QR card «Show the battery level»": (
        "Akkustand zeigen auf: QR-Karte «Akkustand zeigen»", "Afficher le niveau de batterie avec : carte QR « Afficher le niveau de batterie »",
        "Mostrare il livello batteria con: carta QR «Mostra il livello batteria»", "Mussar il stadi da l’accu cun: carta QR «Mussar il stadi da l’accu»"),
    "Show the battery level on: own button (GPIO)": ("Akkustand zeigen auf: eigene Taste (GPIO)", "Afficher le niveau de batterie avec : bouton propre (GPIO)",
                                                     "Mostrare il livello batteria con: tasto proprio (GPIO)", "Mussar il stadi da l’accu cun: agen buttun (GPIO)"),
    "Show the battery level on: clapping": ("Akkustand zeigen auf: Klatschen", "Afficher le niveau de batterie avec : taper des mains",
                                            "Mostrare il livello batteria con: battere le mani", "Mussar il stadi da l’accu cun: batter las mauns"),
    "Show the battery level on": ("Akkustand zeigen auf", "Afficher le niveau de batterie avec", "Mostrare il livello batteria con", "Mussar il stadi da l’accu cun"),
    "Show the battery level": ("Akkustand zeigen", "Afficher le niveau de batterie", "Mostra il livello batteria", "Mussar il stadi da l’accu"),
    "Test charge LED": ("Lade-LED testen", "Tester la LED de charge", "Testa LED di carica", "Testar la LED da chargiar"),
    "Green above (%)": ("Grün über (%)", "Vert au-dessus de (%)", "Verde sopra (%)", "Verd sur (%)"),
    "Yellow from (%)": ("Gelb ab (%)", "Jaune dès (%)", "Giallo da (%)", "Mellen a partir da (%)"),
    "Orange from (%) - below red": ("Orange ab (%) – darunter rot", "Orange dès (%) – en dessous rouge", "Arancione da (%) – sotto rosso",
                                    "Oranscha a partir da (%) – sutvart cotschen"),
    "Battery flash every (s)": ("Akku-Blitz alle (s)", "Éclair de batterie toutes les (s)", "Lampo batteria ogni (s)", "Chametg da l’accu mintga (s)"),
    "Full: green for (s)": ("Voll: grün während (s)", "Pleine : vert pendant (s)", "Piena: verde per (s)", "Plain: verd durant (s)"),
    "Too hot from (°C, sensor in the housing)": ("Zu heiss ab (°C, Fühler im Gehäuse)", "Trop chaud dès (°C, capteur dans le boîtier)",
                                                 "Troppo caldo da (°C, sensore nella custodia)", "Memia chaud a partir da (°C, sensur en la chascha)"),
    "Colour battery high": ("Farbe Akku hoch", "Couleur batterie haute", "Colore batteria alta", "Colur accu aut"),
    "Colour battery medium": ("Farbe Akku mittel", "Couleur batterie moyenne", "Colore batteria media", "Colur accu mesaun"),
    "Colour battery low": ("Farbe Akku tief", "Couleur batterie basse", "Colore batteria bassa", "Colur accu bass"),
    "Colour battery very low": ("Farbe Akku sehr tief", "Couleur batterie très basse", "Colore batteria molto bassa", "Colur accu fitg bass"),
    "Colour «Solar charging»": ("Farbe «Solar lädt»", "Couleur « Charge solaire »", "Colore «Carica solare»", "Colur «Chargia cun sulegl»"),
    "Colour «Full»": ("Farbe «Voll»", "Couleur « Pleine »", "Colore «Piena»", "Colur «Plain»"),
    "Colour «Mains without battery»": ("Farbe «Netz ohne Akku»", "Couleur « Secteur sans batterie »", "Colore «Rete senza batteria»", "Colur «Rait senza accu»"),
    "Colour «Shutdown soon»": ("Farbe «Abschalten droht»", "Couleur « Arrêt imminent »", "Colore «Spegnimento imminente»", "Colur «Deconnectar smanatscha»"),
    "Colour «Fault» 1": ("Farbe «Fehler» 1", "Couleur « Panne » 1", "Colore «Guasto» 1", "Colur «Errur» 1"),
    "Colour «Fault» 2": ("Farbe «Fehler» 2", "Couleur « Panne » 2", "Colore «Guasto» 2", "Colur «Errur» 2"),
    "like the status LED": ("wie die Status-LED", "comme la LED d’état", "come il LED di stato", "sco la LED da status"),
    "clap {n}×": ("{n}× klatschen", "taper {n}× des mains", "battere le mani {n}×", "batter {n}× las mauns"),
    "used by the clap switch": ("schon vom Klatschschalter belegt", "déjà utilisé par l’interrupteur à claquement", "già usato dall’interruttore a battito",
                                "gia occupà dal interruptur da batter"),
    "the clap switch is off (Light & sound → Clap switch)": ("der Klatschschalter ist aus (Licht & Ton → Klatschschalter)",
                                                             "l’interrupteur à claquement est désactivé (Lumière & son → Interrupteur à claquement)",
                                                             "l’interruttore a battito è spento (Luce & suono → Interruttore a battito)",
                                                             "l’interruptur da batter è stizzà (Glisch & tun → Interruptur da batter)"),
    "button «Acknowledge alarm» (no alarm)": ("Taste «Alarm quittieren» (ohne Alarm)", "bouton « Acquitter l’alarme » (sans alarme)",
                                              "tasto «Conferma allarme» (senza allarme)", "buttun «Quittar l’alarm» (senza alarm)"),
    "own button": ("eigene Taste", "bouton propre", "tasto proprio", "agen buttun"),
    "GPIO taken": ("GPIO belegt", "GPIO occupé", "GPIO occupato", "GPIO occupà"),
    "QR card": ("QR-Karte", "carte QR", "carta QR", "carta QR"),
    "web / window": ("Web / Fenster", "web / fenêtre", "web / finestra", "web / fanestra"),
    "switched off in the settings (Charge LED)": ("in den Einstellungen ausgeschaltet (Lade-LED)", "désactivé dans les réglages (LED de charge)",
                                                  "disattivato nelle impostazioni (LED di carica)", "deactivà en las configuraziuns (LED da chargiar)"),
    "with the simulator: on the status LED": ("mit dem Simulator: auf der Status-LED", "avec le simulateur : sur la LED d’état",
                                              "con il simulatore: sul LED di stato", "cun il simulatur: sin la LED da status"),
    "channel {n} is used by a servo, a light or the status LED": ("Kanal {n} ist schon von einem Servo, Licht oder der Status-LED belegt",
                                                                  "le canal {n} est utilisé par un servo, une lumière ou la LED d’état",
                                                                  "il canale {n} è usato da un servo, una luce o il LED di stato",
                                                                  "il chanal {n} è occupà d’in servo, d’ina glisch u da la LED da status"),
    "Off (until it is wired).": ("Aus (bis sie angeschlossen ist).", "Désactivée (jusqu’au branchement).", "Spento (finché non è collegato).",
                                 "Stizzà (fin ch’ella è colliada)."),
    "None.": ("Keine.", "Aucun.", "Nessuno.", "Nagin."),
    "Off.": ("Aus.", "Désactivé.", "Spento.", "Stizzà."),
    "Like the status LED.": ("Wie die Status-LED.", "Comme la LED d’état.", "Come il LED di stato.", "Sco la LED da status."),
    _CLED_SIG_HELP: (
        "Was die RGB-Lade-LED zeigt, jede Zeile einzeln abschaltbar: Akkustand (1 Blitz alle 10 s: grün über 60 %, gelb 30–60 %, orange 15–30 %, rot darunter), lädt (die Akkufarbe atmet), Solar lädt (türkis), voll am Netz (grün, nach einer Minute aus), Netz ohne Akku (blau), Abschalten droht (rot schnell), zu heiss oder der Akku-Chip antwortet nicht (rot und blau im Wechsel).",
        "Ce que montre la LED de charge RVB, chaque ligne désactivable : niveau de batterie (1 éclair toutes les 10 s : vert au-dessus de 60 %, jaune 30–60 %, orange 15–30 %, rouge en dessous), en charge (la couleur de la batterie respire), charge solaire (turquoise), pleine sur secteur (vert, éteinte après une minute), secteur sans batterie (bleu), arrêt imminent (rouge rapide), trop chaud ou la puce de la batterie ne répond pas (rouge et bleu en alternance).",
        "Cosa mostra il LED di carica RGB, ogni riga disattivabile: livello batteria (1 lampo ogni 10 s: verde sopra il 60 %, giallo 30–60 %, arancione 15–30 %, rosso sotto), in carica (il colore della batteria respira), carica solare (turchese), piena in rete (verde, spento dopo un minuto), rete senza batteria (blu), spegnimento imminente (rosso veloce), troppo caldo o il chip della batteria non risponde (rosso e blu alternati).",
        "Quai che la LED da chargiar RGB mussa, mintga lingia stizzabla: stadi da l’accu (1 chametg mintga 10 s: verd sur 60 %, mellen 30–60 %, oranscha 15–30 %, cotschen sutvart), chargia (la colur da l’accu respira), chargia cun sulegl (turchis), plain vi da la rait (verd, stizzà suenter in minut), rait senza accu (blau), deconnectar smanatscha (cotschen svelt), memia chaud u il chip da l’accu na respunda betg (cotschen e blau en midada)."),
    SET_HELP["cled_on"][0]: (
        "Eine zweite Farb-LED für den Akku, am PCA9685 der Servos (ab Werk Kanal 8 / 9 / 10, gemeinsame Kathode oder Anode). Die grüne Lade-LED an GPIO 13 bleibt wie sie ist (Einstellungen → Strom → Akku) – beide dürfen an sein.",
        "Une deuxième LED de couleur pour la batterie, sur le PCA9685 des servos (canaux 8 / 9 / 10 par défaut, cathode ou anode commune). La LED de charge verte sur le GPIO 13 reste telle quelle (Réglages → Appareil et batterie → Batterie) – les deux peuvent être allumées.",
        "Un secondo LED colorato per la batteria, sul PCA9685 dei servo (di base canali 8 / 9 / 10, catodo o anodo comune). Il LED di carica verde sul GPIO 13 resta com’è (Impostazioni → Dispositivo e batteria → Batteria) – possono essere accesi entrambi.",
        "Ina segunda LED colurada per l’accu, al PCA9685 dals servos (da standard chanals 8 / 9 / 10, catoda u anoda cuminaivla). La LED da chargiar verda al GPIO 13 resta sco ch’ella è (Configuraziuns → Current → Accu) – omaduas dastgan esser envidadas."),
    SET_HELP["cled_tap_ack"][0]: (
        "«Alarm quittieren» kurz drücken, wenn kein Alarm ist: die Lade-LED blitzt 1–5 Mal in der Akkufarbe (je 20 %; ohne RGB-Lade-LED macht es die Status-LED). Mit Alarm quittiert die Taste wie immer. Während einer Wanderung setzt sie stattdessen die Tour-Marke.",
        "Appuyer brièvement sur « Acquitter l’alarme » quand il n’y a pas d’alarme : la LED de charge clignote 1 à 5 fois dans la couleur de la batterie (20 % chacun ; sans LED de charge RVB, c’est la LED d’état). Avec une alarme, le bouton acquitte comme toujours. Pendant une randonnée, il pose le repère de la tournée.",
        "Premere brevemente «Conferma allarme» quando non c’è allarme: il LED di carica lampeggia da 1 a 5 volte nel colore della batteria (20 % ciascuno; senza LED di carica RGB lo fa il LED di stato). Con un allarme il tasto conferma come sempre. Durante un’escursione mette invece il segno del giro.",
        "Smatgar curt «Quittar l’alarm», sch’i n’ha nagin alarm: la LED da chargiar cliegna 1–5 giadas en la colur da l’accu (mintgamai 20 %; senza LED da chargiar RGB fa la LED da status quai). Cun in alarm quitta il buttun sco adina. Durant ina viandada metta el empè la marca da la tura."),
    SET_HELP["cled_tap_qr"][0]: (
        "Eine QR-Karte «Akkustand zeigen» aus der Karten-Werkstatt wirkt wie die Taste.", "Une carte QR « Afficher le niveau de batterie » de l’atelier des cartes agit comme le bouton.",
        "Una carta QR «Mostra il livello batteria» dall’officina delle carte funziona come il tasto.", "Ina carta QR «Mussar il stadi da l’accu» da l’ufficina da cartas funcziuna sco il buttun."),
    SET_HELP["cled_tap_gpio"][0]: (
        "Eine eigene Taste von einem freien GPIO gegen Masse (interner Pull-up). Angeboten werden nur freie GPIOs: nie der GPIO einer anderen Taste, der Lade-LED oder eines Geekworm X1206.",
        "Un bouton propre d’un GPIO libre à la masse (pull-up interne). Seuls les GPIO libres sont proposés : jamais celui d’un autre bouton, de la LED de charge ou d’un Geekworm X1206.",
        "Un tasto proprio da un GPIO libero a massa (pull-up interno). Sono offerti solo GPIO liberi: mai quello di un altro tasto, del LED di carica o di un Geekworm X1206.",
        "In agen buttun dad in GPIO liber a massa (pull-up intern). I vegnan purschids mo GPIO libers: mai quel d’in auter buttun, da la LED da chargiar u d’in Geekworm X1206."),
    SET_HELP["cled_tap_clap"][0]: (
        "n-mal klatschen zeigt den Akkustand. Angeboten werden nur Anzahlen, die sonst nichts tun (Klatschschalter «nichts», 2× nicht mit Blinki); der Klatschschalter muss an sein.",
        "Taper n fois des mains affiche le niveau de batterie. Seuls les nombres qui ne font rien d’autre sont proposés (interrupteur « rien », 2× pas avec Blinki) ; l’interrupteur à claquement doit être activé.",
        "Battere le mani n volte mostra il livello batteria. Sono offerti solo numeri che non fanno altro (interruttore «niente», 2× non con Blinki); l’interruttore a battito deve essere acceso.",
        "Batter n giadas las mauns mussa il stadi da l’accu. I vegnan purschids mo dumbers che na fan nagut auter (interruptur «nagut», 2× betg cun Blinki); l’interruptur da batter sto esser envidà."),
    SET_HELP["cled_night"][0]: (
        "Nachts (dunkel): wie die Status-LED, wie am Tag, gedimmt, aus oder nur Wichtiges (Fehler, Abschalten droht). Akkustand zeigen auf Wunsch geht immer.",
        "La nuit (sombre) : comme la LED d’état, comme le jour, atténuée, éteinte ou seulement l’important (panne, arrêt imminent). Afficher le niveau sur demande marche toujours.",
        "Di notte (buio): come il LED di stato, come di giorno, attenuato, spento o solo l’importante (guasto, spegnimento imminente). Mostrare il livello su richiesta funziona sempre.",
        "La notg (stgir): sco la LED da status, sco di, sfiarada, stizzada u mo l’impurtant (errur, deconnectar smanatscha). Mussar il stadi da l’accu sin dumonda va adina."),
}
hx_register(_HX_BLINK)
led_web_de_refresh()


def cled_web_de_refresh():
    """the German texts of the web panel (the table above runs after the page was built)"""
    global WEB_PAGE
    m = re.search(r"/\*CLEDDE\*/(\{.*?\});", WEB_PAGE)
    if m:
        WEB_PAGE = WEB_PAGE[:m.start(1)] + json.dumps({_k: DE.get(_k, _k) for _k in CLED_JS_KEYS}, ensure_ascii=False) + WEB_PAGE[m.end(1):]


cled_web_de_refresh()


# ---- self-test: blink language, priorities, night, the charge LED, the inputs (fake clock, made-up values) ----------------------
def led_rate_max(fn, t0=0.0, t1=20.0, dt=0.005):
    """the most flashes (dark -> lit) in any 1 s window of fn(t) between t0 and t1"""
    edges, prev, t = [], False, t0
    while t < t1:
        lit = fn(t) > 0.02
        if lit and not prev:
            edges.append(t)
        prev, t = lit, t + dt
    best, j = 0, 0
    for i in range(len(edges)):
        while edges[i] - edges[j] >= 1.0:
            j += 1
        best = max(best, i - j + 1)
    return best


def blink_selftest():
    keys = list(CLED_DEF) + [k for k in LED_DEFAULTS] + ["ups_on", "ups_shutdown_pct", "armed", "clap_on", "clap_2", "clap_3", "clap_4", "blinki_clap",
                                                      "ups_model", "pca_pan_ch", "pca_tilt_ch", "light_white_out", "light_ir_out", "light_ir_wide"]
    keep_cfg = {k: CFG.get(k) for k in keys}
    keep_led = {k: (v.copy() if isinstance(v, (dict, deque)) else v) for k, v in LED.items()}
    keep_cl = dict(CLED)
    keep_st = {k: STATE.get(k) for k in ("battery", "env", "solar", "cled", "led")}
    keep_pers = STATE.get("persons", 0)
    try:
        CFG.update(LED_DEFAULTS); CFG.update(CLED_DEF); CFG.update(led_heartbeat=False, cled_on=True, ups_on=True, ups_shutdown_pct=8)
        # 1. the blink language: never more than 3 flashes a second (every pattern of both LEDs)
        for kind, per in (("flash1", 10.0), ("flash1", 3.0), ("flash2", 10.0), ("flash2", 0.0), ("fast", 0.0), ("alt", 0.0), ("breathe", 0.0)):
            assert led_rate_max(lambda t: led_pat(kind, t, per)) <= LED_MAX_HZ, (kind, per)
        assert led_rate_max(lambda t: led_pat("nflash", t, n=5)) <= LED_MAX_HZ and led_rate_max(lambda t: led_pat("nflash", t, n=5), 0, 3) == 3
        assert sum(1 for i in range(1, 400) if led_pat("nflash", i * 0.01, n=3) and not led_pat("nflash", (i - 1) * 0.01, n=3)) + 1 == 3, "3 flashes"
        assert CHARGE_LED_HZ["fast"] <= LED_MAX_HZ and LED_FAST_HZ <= LED_MAX_HZ
        LED.update(alarm=False, fault_until=0.0, fault_t0=-1e9, flash_until=0.0, test_t0=-1e9, hb_next=None, ev={}, sig_t0={}, tap=None)
        assert led_rate_max(lambda t: led_frame(1000.0 + t, "watch")["br"] if led_frame(1000.0 + t, "watch")["col"] != "off" else 0, 0, 8) <= 3
        # 2. status LED: priorities on a timeline (alarm / fault stay on top, update above the hints, hints over the state)
        F = lambda t, **kw: led_frame(t, kw.pop("lv", "watch"), kw.pop("arming", False), kw.pop("dark", False), kw)
        assert F(10.0)["layer"] == "state" and F(10.0)["col"] == "orange"
        assert F(10.0, guests=True)["layer"] == "guests" and F(10.0, guests=True)["col"] == "turquoise"
        f1 = F(10.0, follow=True, guests=True)
        assert f1["layer"] == "follow" and f1["col"] == "orange", "follow before guests"
        assert F(10.0, arming=True, follow=True)["layer"] == "state", "the countdown before follow"
        LED["sig_t0"] = {}
        assert F(20.0, rec=True)["layer"] == "rec" and F(20.0, rec=True)["col"] == "red" and F(20.5, rec=True)["layer"] == "state"
        assert F(23.0, rec=True)["layer"] == "rec", "the dot every 3 s"
        assert F(23.0, rec=True, lv="full")["col"] == "off", "red dot on red: a dark gap"
        LED["sig_t0"] = {}
        n0 = F(30.0, net=True)
        assert n0["layer"] == "net" and n0["col"] == "yellow" and F(30.2, net=True)["layer"] == "state" and F(30.4, net=True)["col"] == "yellow"
        assert F(35.0, net=True)["layer"] == "state" and F(40.0, net=True)["layer"] == "net", "2 flashes every 10 s"
        LED["sig_t0"] = {}
        u = F(50.0, update=True, net=True, rec=True)
        assert u["layer"] == "update" and u["col"] == "violet", "update above the hints"
        LED["ev"]["seen"] = 60.0
        assert F(60.05)["layer"] == "seen" and F(60.05)["col"] == "blue" and F(60.2)["col"] == "off" and F(60.4)["col"] == "blue"
        assert F(61.0)["layer"] == "state", "«I see you» once"
        LED["ev"]["light"] = 70.0
        assert F(70.05)["layer"] == "light" and F(70.05)["col"] == "white"
        LED.update(fault_t0=70.0, fault_until=72.1)
        assert F(70.05, update=True)["layer"] == "fault", "fault above update and light"
        LED.update(alarm=True, alarm_t=70.0)
        assert F(70.05, update=True)["layer"] == "alarm", "alarm on top"
        LED.update(alarm=False, fault_until=0.0, ev={}, sig_t0={})
        CFG["led_sig_rec"] = False
        assert F(80.0, rec=True)["layer"] == "state", "a signal switched off"
        CFG["led_sig_rec"] = True; CFG["led_col_guests"] = "white"
        assert F(80.0, guests=True)["col"] == "white", "colour editable"
        CFG["led_col_guests"] = "turquoise"
        # «I see you» from led_tick: a person while the protection is off, at most every led_seen_s
        LED.update(seen_prev=0, ev={}); CFG["armed"] = False
        STATE["persons"] = 1; led_tick(90.0)
        assert LED["ev"].get("seen") == 90.0
        STATE["persons"] = 0; led_tick(91.0); STATE["persons"] = 1; led_tick(92.0)
        assert LED["ev"]["seen"] == 90.0, "cooldown"
        STATE["persons"] = 0; LED["ev"] = {}
        # 3. night per LED: dimmed / off / only important / as by day
        CFG.update(led_night="dim", led_night_bright=8)
        assert abs(F(100.0, dark=True)["br"] - 0.08) < 1e-6
        CFG["led_night"] = "important"
        assert F(100.0, dark=True)["layer"] == "dark" and F(100.0, dark=True, guests=True)["layer"] == "dark"
        assert F(100.0, dark=True, update=True)["layer"] == "update" and abs(F(100.0, dark=True, update=True)["br"] - 0.08 * led_pat("breathe", 0.0)) < 1e-6
        LED["ev"]["light"] = 100.0
        assert F(100.05, dark=True)["layer"] == "light"
        CFG["led_night"] = "off"
        assert F(100.05, dark=True)["layer"] == "dark" and F(101.0, dark=True, update=True)["layer"] == "dark"
        LED.update(alarm=True, alarm_t=100.0)
        assert F(100.1, dark=True)["layer"] == "alarm" and F(100.1, dark=True)["br"] >= 0.6
        LED.update(alarm=False, ev={})
        CFG["led_night"] = "normal"
        assert abs(F(100.0, dark=True)["br"] - 0.6) < 1e-6
        CFG["led_night"] = "dim"
        assert dict(text_choice_pairs("led_night")).get("important") == tr("only important")
        # 4. RGB charge LED from made-up battery values
        ups = lambda **kw: dict({"on": True, "src": "ups", "model": "x12", "pct": 70, "on_battery": True, "charging": False, "full": False}, **kw)
        CLED.update(mode="off", mode_t0=0.0, test_t0=-1e9, tap=None, chip_seen=False)
        M = lambda b, **kw: cled_mode(b, **kw)[0]
        assert [cled_level_col(p) for p in (100, 61, 60, 30, 29, 15, 14, 0)] == ["green", "green", "yellow", "yellow", "orange", "orange", "red", "red"]
        assert M(ups()) == "level" and M(ups(on_battery=False, charging=True)) == "charging"
        assert M(ups(on_battery=False, charging=True), solar_w=3.0) == "solar" and M(ups(on_battery=False, charging=True), solar_w=0.2) == "charging"
        assert M(ups(on_battery=False, full=True, pct=100)) == "full" and M({"on": False}) == "mains"
        assert M(ups(pct=11)) == "shutdown" and M(ups(pct=12)) == "level", "ups_shutdown_pct 8 + 3"
        assert M(ups(pct=40), env_t=50) == "fault" and cled_mode(ups(pct=40), env_t=50)[1] == "hot"
        CLED["chip_lost"] = True
        assert cled_mode({"on": False})[0] == "fault" and cled_mode({"on": False})[1] == "chip"
        CLED["chip_lost"] = False
        # the chip from the tick: seen, a hiccup under 30 s keeps the last value, then «does not answer»
        STATE["battery"] = ups(pct=66); cled_tick(500.0)
        STATE["battery"] = {"on": False}; cled_tick(520.0)
        assert not CLED["chip_lost"] and STATE["cled"]["pct"] == 66, STATE["cled"]
        cled_tick(531.0)
        assert CLED["chip_lost"] and STATE["cled"]["mode"] == "fault", STATE["cled"]
        STATE["battery"] = ups(pct=66); cled_tick(532.0)
        assert not CLED["chip_lost"]
        CLED.update(chip_seen=False, chip_lost=False, last_b=None)
        CFG["cled_sig_solar"] = False
        assert M(ups(on_battery=False, charging=True), solar_w=3.0) == "charging", "a line switched off: the next one"
        CFG["cled_sig_solar"] = True
        CFG.update(cled_pct_hi=80)
        assert cled_level_col(70) == "yellow", "limits editable"
        CFG["cled_pct_hi"] = 60
        # the frames: level 1 flash every 10 s, charging breathes, full green 60 s then off, shutdown fast, fault two colours
        CLED["mode"] = "off"
        fr = cled_frame(200.0, ups(pct=72))
        assert fr["layer"] == "level" and fr["col"] == "green" and abs(fr["br"] - 0.4) < 1e-6, fr
        assert cled_frame(200.3, ups(pct=72))["col"] == "off" and cled_frame(210.0, ups(pct=72))["col"] == "green"
        fr = cled_frame(220.0, ups(pct=25, on_battery=False, charging=True))
        assert fr["layer"] == "charging" and fr["col"] == "orange" and fr["br"] < 0.1 and cled_frame(221.2, ups(pct=25, on_battery=False, charging=True))["br"] > 0.35
        full = ups(on_battery=False, full=True, pct=100)
        assert cled_frame(230.0, full)["col"] == "green" and cled_frame(289.0, full)["col"] == "green" and cled_frame(291.0, full)["col"] == "off"
        sd = ups(pct=5)
        assert cled_frame(300.0, sd)["col"] == "red" and cled_frame(300.25, sd)["col"] == "off" and led_rate_max(lambda t: cled_frame(300 + t, sd)["br"], 0, 4) <= 3
        hot = [cled_frame(310.0 + i * 0.5, ups(), env_t=60)["col"] for i in range(4)]
        assert hot == ["red", "blue", "red", "blue"], hot
        assert cled_frame(320.0, {"on": False})["col"] == "blue"
        # night of the charge LED: «only important» keeps fault / shutdown, the rest dark; «off»; «like the status LED»
        CFG["cled_night"] = "important"
        assert cled_frame(330.0, ups(pct=72), dark=True)["layer"] == "dark" and cled_frame(330.0, sd, dark=True)["layer"] == "shutdown"
        assert abs(cled_frame(330.0, sd, dark=True)["br"] - 0.05) < 1e-6
        CFG["cled_night"] = "off"
        assert cled_frame(331.0, sd, dark=True)["layer"] == "dark"
        CFG.update(cled_night="status", led_night="normal")
        assert abs(cled_frame(340.0, {"on": False}, dark=True)["br"] - 0.4) < 1e-6
        CFG["led_night"] = "dim"
        assert abs(cled_frame(340.0, {"on": False}, dark=True)["br"] - 0.05) < 1e-6
        # test sequence and the tap (1-5 flashes, 20 % each) - on the charge LED when it drives, else on the status LED
        CLED["test_t0"] = 400.0
        assert [cled_frame(400.0 + i * LED_TEST_STEP + 0.1, ups())["col"] for i in range(4)] == ["green", "yellow", "orange", "red"]
        CLED["test_t0"] = -1e9
        STATE["battery"] = ups(pct=55)
        CLED["hw"] = "pca"
        assert cled_tap("test").startswith("55 % · 3×") and CLED["tap"]["n"] == 3 and CLED["tap"]["col"] == "yellow"
        t0 = CLED["tap"]["t"]
        lit = [cled_frame(t0 + i * 0.01, ups(pct=55))["br"] > 0 for i in range(150)]
        assert sum(1 for i in range(1, 150) if lit[i] and not lit[i - 1]) + 1 == 3, "3 flashes"
        for pct, n in ((1, 1), (20, 1), (21, 2), (80, 4), (100, 5), (0, 1)):
            STATE["battery"] = ups(pct=pct); cled_tap("t")
            assert CLED["tap"]["n"] == n, (pct, CLED["tap"])
        CLED.update(hw="none", tap=None); LED["tap"] = None
        STATE["battery"] = ups(pct=90); cled_tap("t")
        assert LED["tap"]["n"] == 5 and CLED["tap"] is None, "no RGB charge LED: the status LED shows it"
        fb = led_frame(LED["tap"]["t"] + 0.05, "watch")
        assert fb["layer"] == "battery" and fb["col"] == "green", fb
        LED["tap"] = None
        STATE["battery"] = {"on": False}
        assert cled_tap("t") == "no battery value" and LED["flash_hz"] > 0
        LED["flash_until"] = 0.0
        # 5. the inputs: «Acknowledge alarm» without alarm (factory), with alarm it acknowledges; own button; clap; QR card
        G = globals()
        keep_g = {k: G[k] for k in ("led_ack", "cled_tap", "log_event")}
        got = []
        try:
            G["led_ack"] = lambda src="web": got.append(("ack", src))
            G["cled_tap"] = lambda src="web": (got.append(("tap", src)), "70 % · 4× green")[1]
            G["log_event"] = lambda kind, text: None
            CFG.update(btn_allow_ack=True, btn_allow_siren=True, cled_tap_ack=True); LED["alarm"] = False
            keep_snd = SOUND.get("playing"); SOUND["playing"] = False
            led_button_event("ack", "short", "GPIO 26")
            assert ("ack", "button") in got and any(x[0] == "tap" for x in got), got
            got.clear(); LED["alarm"] = True
            led_button_event("ack", "short", "GPIO 26")
            assert ("ack", "button") in got and not any(x[0] == "tap" for x in got), "alarm: acknowledge only"
            got.clear(); LED["alarm"] = False; CFG["cled_tap_ack"] = False
            led_button_event("ack", "short", "GPIO 26")
            assert not any(x[0] == "tap" for x in got), "switched off"
            got.clear(); CFG["cled_tap_ack"] = True
            led_button_event("ack", "long", "GPIO 26")
            assert not any(x[0] == "tap" for x in got), "long press: not the battery (Blinki)"
            got.clear()
            assert led_button_event("batt", "short", "GPIO 20") == "70 % · 4× green" and got == [("tap", "button")], got
            SOUND["playing"] = keep_snd
            # clap: only a count that does nothing else
            CFG.update(clap_on=True, clap_2="relay:0", clap_3="none", clap_4="none", blinki_clap=False, cled_tap_clap="3")
            assert [p[0] for p in cled_clap_pairs()] == ["0", "3", "4"], cled_clap_pairs()
            got.clear()
            keep_ca = G["_clap_action_cled"]; G["_clap_action_cled"] = lambda n: None
            clap_action(3); clap_action(2)
            assert got == [("tap", "3× clapped")], got
            CFG["clap_3"] = "photo"; got.clear(); clap_action(3)
            assert not got and cled_clap_conflict() == "used by the clap switch" and "3" in [p[0] for p in cled_clap_pairs()]
            G["_clap_action_cled"] = keep_ca
            CFG.update(clap_3="none", clap_on=False, cled_tap_clap="0")
            # QR card «A»
            got.clear()
            assert QRK_CMDS["A"][0] == "battery" and "A" in QRK_CMD_ORDER and qrk_make_param("A", {}) == ("", "")
            assert qrk_exec({"cmd": "A", "p": "", "name": "x"}, None) == (True, "") and got == [("tap", "QR card")]
            CFG["cled_tap_qr"] = False
            assert qrk_exec({"cmd": "A", "p": "", "name": "x"}, None)[0] is False
            CFG["cled_tap_qr"] = True
            assert qrk_what({"cmd": "A"}, "de").endswith("Akkustand zeigen")
        finally:
            for k, v in keep_g.items():
                G[k] = v
        # own button GPIO: never the GPIO of another button / the charge LED / X1206; it takes its GPIO
        CFG.update(btn_on=True, btn_gpio_protect="12", btn_gpio_ack="26", cled_tap_gpio="", ups_model="x12")
        ch = [p[0] for p in text_choice_pairs("cled_tap_gpio")]
        assert ch[0] == "" and "12" not in ch and "26" not in ch and "6" not in ch and "16" not in ch, ch
        if CFG.get("charge_led_on", True):
            assert str(charge_led_pin()) not in ch, ch
        CFG["cled_tap_gpio"] = "20"
        assert led_gpio_pins().get("batt") == 20 and 20 in sens_used_gpios()
        assert "20" not in [p[0] for p in text_choice_pairs("btn_gpio_ack")]
        CFG["cled_tap_gpio"] = "26"
        assert "batt" not in led_gpio_pins(), "the same GPIO as «Acknowledge»: not used"
        CFG.update(cled_tap_gpio="", btn_on=False)
        assert led_gpio_used() == {} and "batt" not in led_gpio_pins()
        CFG["cled_tap_gpio"] = "20"
        assert led_gpio_used() == {"batt": 20}, "only the own button without btn_on"
        CFG["cled_tap_gpio"] = ""
        # 6. PCA9685 channels without conflict (servos 0 / 1, lights 2 / 3, wide IR 4, status LED 5-7, charge LED 8-10)
        CFG.update(pca_pan_ch=0, pca_tilt_ch=1, light_white_out="pca:2", light_ir_out="pca:3", light_ir_wide=True, led_on=True, cled_on=True)
        assert cled_channel_conflict() is None and led_channel_conflict() is None
        for k, v, bad in (("cled_ch_r", 0, 0), ("cled_ch_g", 2, 2), ("cled_ch_b", 4, 4), ("cled_ch_r", 5, 5), ("cled_ch_g", 8, 8)):
            CFG.update(cled_ch_r=8, cled_ch_g=9, cled_ch_b=10); CFG[k] = v
            assert cled_channel_conflict() == bad, (k, v, cled_channel_conflict())
        CFG.update(cled_ch_r=8, cled_ch_g=9, cled_ch_b=10, led_ch_r=9)
        assert led_channel_conflict() == 9, "the status LED sees the charge LED"
        CFG["led_ch_r"] = 5
        assert not [x for x in light_out_pairs("white") if x[0] in ("pca:8", "pca:9", "pca:10")]
        p = _LedFakePCA(); CLED["last"] = None
        assert cled_pca_write(p, {"rgb": (0.0, 1.0, 0.0), "br": 1.0}) and set(p.regs) == {8, 9, 10} and p.regs[9] == (0x1000, 0) and p.regs[8] == (0, 0x1000)
        assert not cled_pca_write(p, {"rgb": (0.0, 1.0, 0.0), "br": 1.0}), "same colour: no I2C traffic"
        CFG["cled_common"] = "anode"
        cled_pca_write(p, {"rgb": (0.0, 1.0, 0.0), "br": 1.0})
        assert p.regs[9] == (0, 0x1000) and p.regs[8] == (0x1000, 0)
        # 7. settings: web and window read the same lists; texts in 5 languages; help
        assert CLED_SECTION in SECTIONS and any(CLED_SECTION in g[2] for g in TK_GROUPS if g[0] == "lightsound")
        assert '{sec: "Charge LED", title: "Charge LED"' in WEB_PAGE and "window.cledPanel) cledPanel(d)" in WEB_PAGE and "window.cledPanel = " in WEB_PAGE
        assert '"Show the battery level": "Akkustand zeigen"' in WEB_PAGE
        keys_ = {x[1] for x in TOGGLES if x[0] == _LEDS}
        assert {"led_sig_seen", "led_sig_guests", "led_sig_light", "led_sig_rec", "led_sig_follow", "led_sig_net", "led_sig_update"} <= keys_
        for lst in (TOGGLES, SLIDERS, TEXTS):
            for x in lst:
                if x[0] in (CLED_SECTION, _LEDS):
                    for L_ in ("fr", "it", "rm"):
                        assert tr(x[2], L_) != x[2] or x[2] in ("LED", "LED type"), (L_, x[2])
                    assert tr(x[2], "de") != x[2] or x[2] in ("LED",), x[2]
        assert "Blinksprache" in HELP_PAGE and "Blink language" in HELP_PAGE and "RGB-Lade-LED" in HELP_PAGE
        return "≤ 3 flashes a second, status LED priorities and 7 new signals, night per LED, RGB charge LED (level / charging / solar / full / mains / shutdown / fault), battery level on «Acknowledge» / own button / clap / QR, PCA9685 8-10 without conflict"
    finally:
        CFG.update(keep_cfg)
        LED.clear(); LED.update(keep_led)
        CLED.clear(); CLED.update(keep_cl)
        for k, v in keep_st.items():
            if v is None:
                STATE.pop(k, None)
            else:
                STATE[k] = v
        STATE["persons"] = keep_pers


SELFTEST_EXTRA.append(("Blink language of both LEDs, RGB charge LED, battery level on request (163a / 639zzzzzzzl)", blink_selftest))
