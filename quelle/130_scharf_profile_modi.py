#@ MoveEye – Teil 130: Schutz ein / aus, Camping-Profil, einfache Einstellungen, Modi. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: alle (Kern)
#@ Einstieg: is_armed(), arm(), disarm(), arm_tick(), ARM
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/rechte_schutz_test.py, werkzeuge/nachtsicht_test.py, arm_once_selftest
#@ Entscheide: –
# ----------------------------------------------------------------------------
# Armed / disarmed: alarms (push, browser sound, relays, recordings) only while armed. Arming waits a moment first,
# so you can walk away without alarming yourself.
# ----------------------------------------------------------------------------
ARM = {"at": 0.0, "announced": True, "n": 0}   # n: how often the protection was switched (the demo start looks at it, 640)


ARM_PAUSE_HOOKS = []   # fn() -> True: the protection pauses now (no alarms, no pushes) - e.g. «🎒 Folge mir» (639zzzzzzzzzzzzzzf); list instead of a wrapper


def arm_paused():
    """True while a later part pauses the protection (ARM_PAUSE_HOOKS); a fault in a hook never pauses it"""
    for h_ in ARM_PAUSE_HOOKS:
        try:
            if h_():
                return True
        except Exception as _qe:
            log_quiet("arm.pause_hook", _qe)
    return False


def is_armed():
    if WALK["on"]:
        return False                                   # 2.98.13: walk test - no alarms, no pushes (415)
    if arm_paused():
        return False                                   # «🎒 Folge mir»: while the rover follows, no alarms (owner 21.12.2026)
    return bool(CFG["armed"]) and time.time() >= ARM["at"]


def arm(delay=None):
    try:
        d = float(CFG["arm_delay"] if delay is None else delay)
    except (TypeError, ValueError):
        d = 60.0
    d = max(0.0, min(600.0, d))
    CFG["armed"] = True; ARM["at"] = time.time() + d; ARM["announced"] = d <= 0; ARM["n"] = ARM.get("n", 0) + 1
    arm_level_sync()
    sched_user_changed("armed"); save_settings_flush()   # fix 11: on the card now - not 2 to 15 s later (a power cut brought the old state back)
    log_event("sys", f"Armed in {d:.0f} s" if d else "Armed")
    arm_tick()


def arm_level_sync():
    """fix 3: every way of switching on (button, shortcut, schedule, mode, camping profile) leaves the siren as the level
    wants it - the one function is protect_siren_sync (135)"""
    try:
        return protect_siren_sync()
    except Exception as e:
        log_event("sys", f"Protection level: {e}"[:150])
        return False


def arm_by_schedule(on, name=""):
    """2.97.0: a schedule switches «armed»: with the countdown and the messages of arm() (rehearsal, reference scan),
    but without counting as a change by hand (the schedule keeps control)"""
    if bool(on) == bool(CFG["armed"]):
        return
    if on:
        try:
            d = max(0.0, min(600.0, float(CFG["arm_delay"])))
        except (TypeError, ValueError):
            d = 60.0
        CFG["armed"] = True; ARM["at"] = time.time() + d; ARM["announced"] = d <= 0; ARM["n"] = ARM.get("n", 0) + 1
        if arm_level_sync():
            save_settings()
        log_event("sys", f"Armed in {d:.0f} s (schedule {name})" if d else f"Armed (schedule {name})")
    else:
        CFG["armed"] = False; ARM["at"] = 0.0; ARM["announced"] = True; ARM["n"] = ARM.get("n", 0) + 1
        try:
            protect_cancel_escalation()
        except NameError:
            pass                                         # quiet: part 135 missing
        log_event("sys", f"Disarmed - no alarms (schedule {name})")
    arm_tick()


def disarm():
    """switch the protection off. Who may call this from the web without the PIN: see web_disarms (135)."""
    CFG["armed"] = False; ARM["at"] = 0.0; ARM["announced"] = True; ARM["n"] = ARM.get("n", 0) + 1
    sched_user_changed("armed"); save_settings_flush()   # fix 11: saved at once (with the note «by hand» of a schedule, 030)
    log_event("sys", "Disarmed - no alarms")
    arm_tick()


def demo_start_arm(n0):
    """the demo starts armed (640, 3 s after the start) - but never against someone who switched the protection meanwhile
    (until 4.32 a «disarm» in these 3 s came back as «Armed»). Both ways leave a line in the log (the tests wait for it)."""
    if ARM.get("n", 0) == n0:
        arm(0)
        log_event("sys", "Demo start: armed")
    else:
        log_event("sys", "Demo start: protection left as switched")


_ARM_LOCK = threading.Lock()   # Code-Prüfung K10: arm_tick runs from the web, the schedule thread and the camping profile


def arm_tick():
    with _ARM_LOCK:                                       # read + write of the state in one step: one «Protection on» only
        left = max(0, int(ARM["at"] - time.time() + 0.99)) if CFG["armed"] else 0
        STATE["arm_state"] = "disarmed" if not CFG["armed"] else ("arming" if left > 0 else "armed")
        STATE["arm_left"] = left
        was, ARM["pk_state"] = ARM.get("pk_state"), STATE["arm_state"]
        push_on = was in ("disarmed", "arming") and STATE["arm_state"] == "armed"
        announce = CFG["armed"] and left == 0 and not ARM["announced"]
        if announce:
            ARM["announced"] = True
    if push_on:
        push_protect_on()                                 # 635b: «🛡 Protection on» with the picture (not at the program start)
    if announce:
        log_event("sys", "Armed now - alarms are active")
        push_alert("armed", "armed")
        try:
            rehearsal_on_arm()                             # 2.96.8: night rehearsal in the simulation (makeover 23)
        except Exception as _qe:
            log_quiet("arm.rehearsal", _qe)
        try:
            refscan_on_armed()                         # 2.95.97: compare with the reference scan (if wanted)
        except Exception as _qe:
            log_quiet("arm.refscan", _qe)


# ----------------------------------------------------------------------------
# Camping profile: one switch for the field. Own Wi-Fi on, the camera stays where it is (zones are drawn on the picture,
# a moving camera would move them), alarms + recordings on, armed after the countdown. Ending it restores everything.
# ----------------------------------------------------------------------------
CAMPING_SET = {"detection_on": True, "record": True, "snapshot_on_person": True, "notify_on": True, "notify_prealarm": True,
               "browser_alarm": True, "relays_on": True, "patrol": False, "track_person": False, "timelapse_on": False,
               "lowlight_auto": True, "rain_auto": True, "wind_auto": True, "show_zones": True, "eco_on": True}


# ---- simple settings: what most people need; Expert shows everything ----
SIMPLE_SECTIONS = {"Camping / protection", "Notifications", "Schedule", "Battery", "Wi-Fi / hotspot", "Recording", "Lights", "Night report",
                   "Setup"}   # 2.98.14 (Konzept): about 8 topics - Schutz, Push, Zonen, Akku, WLAN, Aufnahme, Licht, Nachtbericht (+ Einrichtung)
# 2.98.0: extra hardware and gimmicks only in «Simple» when they are in use (otherwise Expert)
SIMPLE_IN_USE = {"Extra sensors": lambda: bool(CFG.get("sens_on") or CFG.get("sensors")), "Storm warning": lambda: bool(CFG.get("sensors")),
                 "GPS module": lambda: bool(CFG.get("gpsmod_on")), "Solar panel": lambda: bool(CFG.get("solar_on")),
                 "Clap switch": lambda: bool(CFG.get("clap_on")), "Bless you": lambda: bool(CFG.get("sneeze_on")),
                 "Mover": lambda: bool(MOVER.get("avail") or MOVER.get("hw") or MOVER.get("sim")),
                 "Wake-up alarm": lambda: CFG.get("use_case") == "room" or bool(CFG.get("wake_on")),     # 2.98.14: the alarm clock in the room
                 "Thermal camera": lambda: bool(CFG.get("thermal_source"))}     # 2.98.22: runs along as soon as one is chosen
SIMPLE_KEYS = {"tips_level", "use_case", "wake_on", "wake_time", "wake_days", "wake_snooze", "wake_volume", "wake_sound", "wake_light", "wake_gestures", "wake_clap", "wake_away_night", "report_from", "track_person", "track_motion", "patrol", "ai_enabled", "detection_on", "sensitivity", "record", "snapshot_on_person", "record_max_gb",
               "share_gps", "lowlight_auto", "nightvision", "nightvision_auto", "gps_tag", "env_on", "latitude", "longitude",
               "notify_on", "notify_prealarm", "webpush_on", "notify_type", "notify_url", "telegram_token", "telegram_chat",
               "pushover_on", "pushover_user", "pushover_token", "pushover_emergency", "msg_keyword_on", "email_on", "email_to",
               "arm_delay", "net_mode", "hotspot_ssid", "hotspot_password", "thermal_on", "thermal_alarm", "noise_alarm", "audio_in",
               "audio_out", "siren_on", "siren_volume", "siren_sound", "light_white_auto", "light_ir_auto", "report_on", "report_hour",
               "diary_on", "weather_on", "batt_mah", "eco_on", "device_name", "update_mode", "loop_on", "loop_hours",
               "cam_rotate", "cam_mirror", "sens_on", "rf433_on", "zigbee_on", "ble_on", "tag_missing", "eco_pir", "storm_on", "storm_drop", "storm_wind", "mover_mode", "mover_speed", "gpsmod_on", "gps_theft", "lens_check", "temp_alarm_on", "temp_hot", "temp_cold", "solar_on", "night_warn",
               "tamper_on", "tamper_motion", "tamper_power", "backup_type", "deter_person_act", "deter_person_sound", "clap_on", "sneeze_on",
               "weekrep_sim", "mode_fire_min_pct", "presence_back", "presence_auto"}


USE_HIDE = {"home": {"GPS module", "Solar panel", "Storm warning", "Wake-up alarm"},       # 2.98.9: «Simple» per use case
            "wild": {"Deterrence", "Wake-up alarm"},
            "holiday": {"Wake-up alarm"},
            "room": {"GPS module", "Solar panel", "Storm warning", "Deterrence"}}
# 2.98.14 (Konzept): the use case only decides what is SHOWN («Simple» and which modes are offered). What the device DOES
# is decided in one place: the mode (MODE_SETS below). Before, USE_SET switched settings too and contradicted the modes
# (wildlife: «light at an alarm» here, «no light» in the mode). Settings switched by an older version simply stay as they are.
USE_MODES = {"camping": ("camping", "fire", "gamer", "transport"), "home": ("home", "gamer", "transport"),
             "wild": ("wild", "camping", "transport"), "holiday": ("home", "transport"), "room": ("home",)}


def use_case_set(u, who="web"):
    """2.98.9: the setup assistant («What is MoveEye for?»): remember it, «Simple» shows only what fits (2.98.14: it no
    longer switches settings - that is the job of the mode)"""
    if u not in ("", "camping", "home", "wild", "holiday", "room"):
        return False, "invalid value"
    CFG["use_case"] = u
    CFG["ui_simple"] = True
    save_settings()
    log_event("sys", f"Use case: {u or 'everything'} ({who})")
    return True, ""


def simple_hidden(key, sec=None):
    """True when Simple is on and this setting (or section) belongs to Expert only."""
    if not ui_simple_now():                          # the choice of the page (586) or the default
        return False
    if sec is not None and sec in USE_HIDE.get(CFG.get("use_case") or "", ()):
        return True
    if sec is not None and sec not in SIMPLE_SECTIONS:
        f = SIMPLE_IN_USE.get(sec)
        try:
            if not (f and f()):
                return True
        except Exception:
            return True
    return key is not None and key not in SIMPLE_KEYS


NIGHT_SET = {"detection_on": True, "ai_enabled": True, "record": True, "snapshot_on_person": True, "notify_on": True,
             "notify_prealarm": True, "lowlight_auto": True, "nightvision_auto": True, "report_on": True, "diary_on": True,
             "timelapse_on": False}   # 2.97.0: power saving only on battery (2.98.14: replaces the old mode «night»)


def night_end_ts(now=None):
    """2.98.9: the end of the current / coming night time (report_hour) as a timestamp"""
    now = now or sim_now()                               # the simulated night while connected (285)
    end = now.replace(hour=int(CFG["report_hour"]) % 24, minute=0, second=0, microsecond=0)
    return (end if end > now else end + timedelta(days=1)).timestamp()


def night_guard_tick():
    """2.98.9: «Heute Nacht bewachen» ends with the night time - disarmed in the morning (only if it is still armed and was
    armed by it)"""
    u = float(CFG.get("night_guard_until") or 0)
    if not u:
        return
    if not CFG["armed"]:
        CFG["night_guard_until"] = 0.0; save_settings(); return
    if sim_now().timestamp() >= u:
        CFG["night_guard_until"] = 0.0
        disarm()
        save_settings()
        log_event("sys", "Guard tonight: the night time is over - disarmed")


def night_guard(lang=None):
    """«Guard tonight»: what a night needs on, armed after the countdown; returns what was done and what is missing."""
    L = norm_lang(lang) if lang else cur_lang()
    done = []
    for k, v in NIGHT_SET.items():
        if k in CFG and CFG[k] != v:
            CFG[k] = v; sched_user_changed(k)
    try:
        mains = bool(mode_power()[0])
    except Exception:
        mains = False
    if CFG["eco_on"] != (not mains):
        CFG["eco_on"] = not mains; sched_user_changed("eco_on")
    if (STATE.get("audio") or {}).get("status") == "listening" and not CFG["noise_alarm"]:
        CFG["noise_alarm"] = True; done.append(tr("Noise alarm on", L))
    if STATE.get("thermal") == "connected" and not CFG["thermal_alarm"]:
        CFG["thermal_alarm"] = True; done.append(tr("Thermal alarm on", L))
    if CFG.get("light_ir_out") and CFG.get("light_ir") == "off":     # 2.98.14: from the old mode «night»: infrared by itself
        CFG["light_ir"] = "auto"; done.append(tr("Infrared light by itself in the dark", L))
    save_settings()
    done = [tr("Detection, AI and recordings on", L), tr("Push messages on", L), tr("Night vision and low light automatic", L),
            tr("Night report in the morning", L) + f" ({int(CFG['report_hour']):02d}:00)",
            tr("Power saving on", L) if CFG["eco_on"] else tr("Power saving off (mains power): full attention", L)] + done
    arm()
    CFG["night_guard_until"] = night_end_ts(); save_settings()      # 2.98.9: ends with the night time
    d = int(float(CFG["arm_delay"]))
    done.append(trf("Armed in {s} s - leave the area now", L, s=d) if d else tr("Armed", L))
    done.append(tr("Until the end of the night time", L) + f" ({int(CFG['report_hour']) % 24:02d}:00)")
    h = health_check(L)
    miss = [{"icon": x["icon"], "title": x["title"], "text": x["text"], "tip": x["tip"], "level": x["level"]}
            for x in h["items"] if x["level"] == "bad" or (x["level"] == "warn" and x["id"] in ("servo", "net", "power", "temp", "disk", "batt"))]
    log_event("sys", "Guard tonight: armed" + (f", {len(miss)} problem(s) open" if miss else ""))
    return {"ok": True, "done": done, "missing": miss}


# ---- power mode (2.95.19): the counterpart of power saving - every picture through the AI, bigger processing, best
# stream, the simulator at full speed, the processor at its highest clock. Switching it off restores everything. ----
TURBO_SET = {"eco_on": False, "ai_every": 1, "proc_width": 640, "web_quality": 88, "web_width": 1920, "sim_eco": False, "sim_fps": 15}
_GOV = "/sys/devices/system/cpu/cpu{}/cpufreq/scaling_governor"


def _governor(want=None):
    """read (want=None) or set the governor of all processor cores; returns the old one (or "" if not possible)"""
    old = ""
    try:
        with open(_GOV.format(0)) as f:
            old = f.read().strip()
    except OSError:
        return ""
    if want:
        for i in range(os.cpu_count() or 4):
            try:
                with open(_GOV.format(i), "w") as f:
                    f.write(want)
            except OSError:
                pass                                     # quiet: no right to write it (not root)
    return old


def _ovl_handover(me, k, v):
    """2.97.0: an overlay (camping, mode, power mode) is switched off while one switched on AFTER it still holds k: that one
    gets the value to give back later - otherwise switching off in another order left e.g. power saving on for good"""
    mine = (CFG.get({"camping": "camping_prev", "mode": "mode_prev", "turbo": "turbo_prev"}[me]) or {})
    seq = float(mine.get("_seq", 0) or 0) if isinstance(mine, dict) else 0.0
    for name, on_key, prev_key in (("camping", "camping", "camping_prev"), ("mode", "mode", "mode_prev"), ("turbo", "turbo_on", "turbo_prev")):
        if name == me or not CFG.get(on_key):
            continue
        p = CFG.get(prev_key)
        if isinstance(p, dict) and k in p and float(p.get("_seq", 0) or 0) > seq:
            p[k] = v
            return True
    return False


def turbo_set(on, who="web"):
    on = bool(on)
    if on and not CFG["turbo_on"]:
        prev = {k: CFG[k] for k in TURBO_SET if k in CFG}
        prev["_governor"] = _governor()
        prev["_seq"] = time.time()
        CFG["turbo_prev"] = prev
        for k, v in TURBO_SET.items():
            if k in CFG:
                CFG[k] = v; sched_user_changed(k)
        g_ = _governor("performance")
        CFG["turbo_on"] = True
        log_event("sys", f"Power mode ON ({who}): every picture through the AI, best quality" + ("" if g_ else " (processor clock: not allowed without root)"))
    elif not on and CFG["turbo_on"]:
        prev = CFG["turbo_prev"] if isinstance(CFG["turbo_prev"], dict) else {}
        for k, v in prev.items():
            if k in CFG and isinstance(v, type(CFG[k])) and not _ovl_handover("turbo", k, v):
                CFG[k] = v
        if prev.get("_governor"):
            _governor(prev["_governor"])
        CFG["turbo_on"] = False; CFG["turbo_prev"] = {}
        log_event("sys", f"Power mode OFF ({who}) - previous settings restored")
    save_settings()
    return True, ""


# ---- modes (2.95.47): one switch sets up the whole device. Camping, campfire games (battery, little power - the
# guard watches on sparingly), gamer (only with mains power - power mode, all games), home, wildlife, transport.
# «Own settings» (no mode) brings back what was set before the first mode.
# 2.98.14 (Konzept): the mode is THE place for behaviour. The mode «night» is gone (= «Heute Nacht bewachen», a one-off for
# tonight); the camping profile IS the mode «Camping» (camping_set() switches the mode). The names are no states any more:
# the state is Aus / Wachsam / Voll (Schutz), the mode says what MoveEye is used for. ----
MODES = [("camping", "⛺", "Camping"), ("fire", "🔥", "Campfire games"), ("gamer", "🎮", "Gamer"), ("home", "🏠", "Home / garden"),
         ("wild", "🦌", "Wildlife watching"), ("transport", "🔕", "Transport / rest")]
MODE_INFO = {
    "": "Your own settings, no mode.",
    "camping": "Full guard: alarms, recordings, own Wi-Fi, armed after the countdown. Power saving while all is quiet.",
    "fire": "The game corner is open for the phones (in the Wi-Fi MoveEye is in). The guard watches on sparingly: few pictures, the AI only at movement - an animal at the tent is still reported. Back to camping at the set time or when the battery gets low.",
    "gamer": "Only with mains power: power mode, all games and the game collection, the best picture. The guard only if you want it. On battery MoveEye goes back to the campfire games by itself.",
    "home": "Guarding house and garden: alarms and recordings on, no own Wi-Fi, no camping profile.",
    "wild": "Animals: no siren, the light does not go on by itself (it would scare them), many pictures, the camera follows what moves.",
    "transport": "Rest while travelling: no detection, no recordings, no alarms - only the battery, GPS theft and tamper protection stay on.",
}
MODE_SETS = {
    "fire": {"eco_on": True, "ai_every": 3, "proc_width": 416, "web_quality": 60, "web_width": 960, "patrol": False, "track_person": False,
             "track_motion": False, "timelapse_on": False, "notify_prealarm": False, "detection_on": True, "notify_on": True, "record": True},
    "home": {"detection_on": True, "record": True, "snapshot_on_person": True, "notify_on": True, "notify_prealarm": False, "eco_on": False},
    # 2.98.14: «no light by itself» = the white light «off» (before: light_white_auto False, not a valid choice)
    "wild": {"detection_on": True, "siren_on": "off", "light_white": "off", "record": True, "snapshot_on_person": True, "notify_prealarm": True,
             "track_motion": True, "track_person": True, "eco_on": False, "lowlight_auto": True},
    "transport": {"detection_on": False, "record": False, "timelapse_on": False, "patrol": False, "track_person": False, "track_motion": False,
                  "eco_on": True, "notify_prealarm": False},
}
MODE_RT = {"msg": "", "gov": "", "party": False, "hotspot": False, "turbo": False, "rest": False, "checked": 0.0}


def mode_power():
    """(mains power?, why not) - the gamer mode needs it. Unknown supply (no UPS HAT, no voltage reading) counts as mains."""
    b = STATE.get("battery") or {}
    sup = STATE.get("supply") or {}
    if b.get("on") and b.get("on_battery"):
        return False, "runs on the battery"
    if sup.get("uv_now"):
        return False, "under-voltage: the power supply is too weak"
    return True, ""


def _mode_keys():
    ks = set()
    for d in MODE_SETS.values():
        ks.update(d)
    return [k for k in ks if k in CFG] + ["armed", "thermal_alarm"]


def _mode_leave(m):
    """undo what the mode switched on (camping profile, power mode, game corner, rest, Wi-Fi, governor)"""
    if m == "camping" and CFG["camping"]:
        _camping_overlay(False)
    if MODE_RT["turbo"] and CFG["turbo_on"]:
        turbo_set(False, "mode")
    MODE_RT["turbo"] = False
    if MODE_RT["rest"] and toolmode_on() and TOOLMODE.get("by") == "gamer mode":
        toolmode_set(0, "gamer mode")
    MODE_RT["rest"] = False
    if MODE_RT["party"] and party_on():
        games_all_close("mode")
    MODE_RT["party"] = False
    if MODE_RT["gov"]:
        _governor(MODE_RT["gov"])
        MODE_RT["gov"] = ""
    if MODE_RT.get("tv"):
        tv_show(False, "mode")
        MODE_RT["tv"] = False


def mode_set(m, who="web"):
    """switch the device to a mode ("" = own settings again)"""
    m = str(m or "")
    if m == "night":                                        # 2.98.14: the old mode «night» = «Heute Nacht bewachen»
        r = night_guard()
        return bool(r.get("ok")), ""
    if m and m not in dict((x[0], x) for x in MODES):
        return False, "unknown mode"
    if m == "gamer":
        ok, why = mode_power()
        if not ok:
            return False, "The gamer mode needs mains power: " + why
    old = CFG.get("mode") or ""
    if old == m:
        return True, ""
    _mode_leave(old)
    prev = CFG["mode_prev"] if isinstance(CFG["mode_prev"], dict) else {}
    if not old:                                             # first mode: keep the own settings
        prev = {k: CFG[k] for k in _mode_keys()}
        prev["hotspot_on"] = bool((STATE.get("hotspot") or {}).get("on"))
        prev["_seq"] = time.time()
        CFG["mode_prev"] = prev
    for k, v in prev.items():                               # every mode starts from the own settings
        if k in CFG and k not in ("armed", "hotspot_on") and isinstance(v, type(CFG[k])) and not (not m and _ovl_handover("mode", k, v)):
            CFG[k] = v
    CFG["mode"] = m
    CFG["mode_since"] = time.time()
    if not m:                                               # own settings again
        if prev.get("armed", CFG["armed"]):
            arm()
        else:
            disarm()
        if not prev.get("hotspot_on", False) and (STATE.get("hotspot") or {}).get("on") and MODE_RT["hotspot"]:
            hotspot_switch_later(False, 2.0)
        MODE_RT["hotspot"] = False
        CFG["mode_prev"] = {}
        log_event("sys", f"Mode off ({who}): own settings again")
        save_settings()
        return True, ""
    for k, v in MODE_SETS.get(m, {}).items():
        if k in CFG:
            CFG[k] = v; sched_user_changed(k)
    hs_on = bool((STATE.get("hotspot") or {}).get("on"))
    if m == "camping":
        _camping_overlay(True)
    elif m in ("fire", "gamer"):
        # 2.95.49: the Wi-Fi is NOT switched here - the own Wi-Fi would cut the phones off the network they are in (the
        # page froze). The game corner works in the network MoveEye is in; the own Wi-Fi is a switch of its own.
        if not party_on():
            games_all_open(float(CFG["mode_fire_hours"]) if m == "fire" else 8.0, "mode"); MODE_RT["party"] = True   # 2.98.7: all games
        if m == "fire":
            g = _governor("powersave")
            if g:
                MODE_RT["gov"] = g
            arm()                                           # the guard watches on, sparingly
        else:
            turbo_set(True, "gamer mode"); MODE_RT["turbo"] = True
            if CFG["mode_gamer_watch"]:
                arm()
            else:
                toolmode_set(720, "gamer mode"); MODE_RT["rest"] = True
    elif m in ("home", "wild"):
        arm()
    elif m == "transport":
        disarm()
        g = _governor("powersave")
        if g:
            MODE_RT["gov"] = g
    if m in ("fire", "gamer") and CFG.get("tv_auto") and _tv_browser():
        tv_show(True, "mode")                               # 2.95.51: the TV view on the HDMI (if a desktop is there)
        MODE_RT["tv"] = True
    MODE_RT["msg"] = ""
    log_event("sys", f"Mode «{dict((x[0], x[2]) for x in MODES)[m]}» on ({who})")
    save_settings()
    return True, ""


def mode_tick():
    """every 10 s: the campfire ends at its time or when the battery gets low; the gamer mode falls back without mains power"""
    m = CFG.get("mode") or ""
    w = WATCH_REF.get("w")
    def push(txt):
        MODE_RT["msg"] = txt
        log_event("sys", txt)
        if w is not None:
            try:
                w.notifier.info(tr(txt), title="{name}: " + tr("Mode"))
            except Exception as _qe:
                log_quiet("mode.push", _qe)
    if m == "fire":
        b = STATE.get("battery") or {}
        until = str(CFG.get("mode_fire_until") or "")
        late = False
        if re.match(r"^\d{1,2}:\d{2}$", until):
            hh, mm = map(int, until.split(":"))
            now = sim_now(); since = datetime.fromtimestamp(float(CFG.get("mode_since") or 0))   # (285)
            end = now.replace(hour=hh % 24, minute=mm % 60, second=0, microsecond=0)
            late = since < end <= now or (end < since and now.date() > since.date() and now >= end)
        low = b.get("on") and b.get("on_battery") and b.get("pct") is not None and float(b["pct"]) < float(CFG["mode_fire_min_pct"])
        if late or low:
            mode_set("camping", "auto")
            push("Campfire games ended (" + ("battery low" if low else "time") + ") - back to camping")
    elif m == "gamer":
        ok, why = mode_power()
        if not ok:
            mode_set("fire", "auto")
            push("Gamer mode: no mains power any more - campfire games on (" + why + ")")


def mode_state():
    ok, why = mode_power()
    m = CFG.get("mode") or ""
    fit = USE_MODES.get(CFG.get("use_case") or "") if CFG.get("ui_simple") else None    # 2.98.14: «Simple» offers what fits the use case
    return {"id": m, "since": CFG.get("mode_since") or 0, "msg": MODE_RT["msg"], "power_ok": ok, "power_why": why,
            "list": [{"id": i, "icon": ic, "name": n, "info": MODE_INFO[i]} for i, ic, n in MODES if fit is None or i in fit or i == m], "own_info": MODE_INFO[""],
            "fire_until": CFG["mode_fire_until"], "fire_min_pct": CFG["mode_fire_min_pct"], "gamer_watch": bool(CFG["mode_gamer_watch"]), "fire_persons": bool(CFG.get("mode_fire_persons")),
            "camping": bool(CFG["camping"])}


def turbo_state():
    return {"on": bool(CFG["turbo_on"]), "gov": _governor() if CFG["turbo_on"] else "", "temp": STATE.get("cpu_temp"), "cpu": STATE.get("cpu")}


def camping_set(on, hotspot_delay=2.0):
    """2.98.14 (Konzept): the camping profile IS the mode «Camping» - the switch «Camping-Profil» (web, window, older pages)
    switches the mode. Off: back to the own settings (or, an older profile switched on without the mode: only the profile)."""
    if on:
        return mode_set("camping", "camping profile") if (CFG.get("mode") or "") != "camping" else (True, "")
    if (CFG.get("mode") or "") == "camping":
        return mode_set("", "camping profile")
    return _camping_overlay(False, hotspot_delay)


def _camping_overlay(on, hotspot_delay=2.0):
    """what the mode «Camping» switches: own Wi-Fi, alarms, recordings ... (the previous values are kept to give back)"""
    netauto_pause()
    if on and not CFG["camping"]:
        prev = {k: CFG[k] for k in list(CAMPING_SET) + ["thermal_alarm", "armed", "hotspot_on"]}
        prev["_seq"] = time.time()
        CFG["camping_prev"] = prev
        for k, v in CAMPING_SET.items():
            CFG[k] = v; sched_user_changed(k)
        if CFG["thermal_source"]:
            CFG["thermal_alarm"] = True
        CFG["camping"] = True
        log_event("sys", "Camping profile ON")
        arm()
        if wifi_backend() == "nm" and not STATE["hotspot"].get("on"):
            hotspot_switch_later(True, hotspot_delay)
    elif not on and CFG["camping"]:
        prev = CFG["camping_prev"] if isinstance(CFG["camping_prev"], dict) else {}
        for k, v in prev.items():
            if k in CFG and k not in ("armed", "hotspot_on") and isinstance(v, type(CFG[k])) and not _ovl_handover("camping", k, v):
                CFG[k] = v
        CFG["camping"] = False; CFG["camping_prev"] = {}
        log_event("sys", "Camping profile OFF - previous settings restored")
        if prev.get("armed", True):
            CFG["armed"] = True; ARM["at"] = 0.0; ARM["announced"] = True; ARM["n"] = ARM.get("n", 0) + 1; arm_level_sync(); arm_tick()
        else:
            disarm()
        if not prev.get("hotspot_on", False) and STATE["hotspot"].get("on"):
            hotspot_switch_later(False, hotspot_delay)
    save_settings()
    return True, ""


