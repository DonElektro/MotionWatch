#@ MoveEye – Teil 639zzzzzzzu: «Testversion» – die Entwickler-Kopie (639zzzzzzzt) bauen und NEBEN dem echten MoveEye starten (eigener Port, eigene Datenkopie, ohne Hardware, Standbild vom echten MoveEye), oder «Auf Testversion wechseln» (echtes MoveEye pausiert ganz, die Testversion läuft an seiner Stelle mit Hardware; ein Wächter im echten MoveEye bringt es zurück). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: pi-claude, programm
#@ Einstieg: _ra_639zzzzzzzu_testversion() (ROLE_HOOKS), _639zzzzzzzu_routes() (ROUTE_HOOKS: /api/testv_child (POST), /api/testversion (POST)),
#@    testv_base(), testv_state_file(), testv_back_file(), TestvStill
#@ Überschreibt: App._build_section (639zzzzzzzt_tailscale_zert), NetAuto.__init__ (160), autostart_check_boot (140), autostart_follow_version (140),
#@    autostart_refresh (140), boot_hotspot (140), desktop_notice (140), helper_server_start (180), hotspot_switch_later (120), load_settings (639zb),
#@    open_source (639zzzzzze), prepare_settings_file (010), storage_apply (420), tunnel_start (180)
#@ Startet: _testv_child_loop
#@ Tests: werkzeuge/rollen_gleich_test.py, werkzeuge/testversion_test.py, testv_selftest
#@ Entscheide: Testversion neben dem echten MoveEye, ohne Hardware, Kamera als Standbild, Rückweg 10 Min. (Besitzer 05.12.2026)
# ----------------------------------------------------------------------------
# Auftrag des Besitzers (05.12.2026, freigegeben; Nacht-Regeln: Standbild, Rückweg 10 Min.):
#   Neben        Knopf «🧪 Testversion starten / stoppen» (Einstellungen › System & Updates › Entwickler-Kopie, nur Administrator, nur Linux mit
#                git, nie auf dem Webspace). Baut die Kopie (python3 werkzeuge/bauen.py in der Kopie) und startet die gebaute Datei als
#                Kind-Programm: Port testv_port (0 = echter Port + 10; +1 / +2 braucht MoveEye selbst für https und Spiele), Daten = KOPIE der echten Einstellungen in einem eigenen Ordner
#                (<Datenordner>-testversion/seite; Zugänge und Passwort übernommen, andere Schlüssel geleert, Push ab Werk aus),
#                ohne Hardware (Import-Sperre für GPIO / I2C / Kamera / Ton, /dev und /sys gesperrt, Programme für Ton, GPIO, System
#                gesperrt), Kamera = Standbild vom echten MoveEye (alle 2 s eine Datei). Höchstens testv_hours (Standard 4 h), dann aus.
#   Wechseln     «🔀 Auf Testversion wechseln» (Rückfrage mit Warnung, Protokoll, Push): das echte MoveEye beendet sich wie bei «Pause»
#                (Aufnahme fertig, Licht / Relais aus, Einstellungen gesichert) und wird mit os.execve (gleiche PID, systemd bleibt
#                zufrieden) zum WÄCHTER: einem kleinen Programm aus dem ECHTEN MoveEye (nicht aus der Kopie), das die Testversion als
#                Kind auf dem normalen Port startet, MIT Hardware, mit eigener Datenkopie (<Datenordner>-testversion/wechsel).
#                Zurück zu normal (execve des echten MoveEye, gleiche PID), wenn die Testversion endet / abstürzt, nicht startet
#                (TESTV_FIRST_S), nicht mehr antwortet (TESTV_FAILS × TESTV_CHECK_S), nicht innert TESTV_CONFIRM_S (10 Min.) «läuft gut»
#                bestätigt wurde, oder auf «↩ Zurück zu normal» (in der Testversion, auf der Seite des Wächters = Port der
#                Testversion neben, oder Taste «Alarm quittieren» 5 s halten). Nach der Bestätigung läuft sie bis «Zurück».
#                Neustart des Pi / des Dienstes -> immer normal (der Wächter ist nur ein execve, kein Dienst-Eintrag).
#   Schutz       die Testversion (dieser Teil in der Kopie, Umgebung MW_TESTV) ändert nie das System: kein Autostart, kein WLAN,
#                kein Tunnel, keine Laufwerke, kein Update, keine Entwickler-Kopie, Aufnahmen nur im eigenen Ordner; eine Kopie, die
#                diesen Teil nicht kennt (TESTV_PROTO fehlt), wird nie gestartet.
# Test: werkzeuge/testversion_test.py (echte Prozesse: neben, Wechsel, Rückweg bei Absturz / ohne Antwort / ohne Bestätigung /
#       von Hand / Taste / Neustart, Daten unberührt, gleiche PID).
# ----------------------------------------------------------------------------
TESTV_PROTO = 1                                   # the copy must know this part (its built file must contain «TESTV_PROTO = »)
TESTV_ENV = os.environ.get("MW_TESTV", "") if os.environ.get("MW_TESTV", "") in ("side", "switch") else ""
TESTV_DEF = {"testv_port": 0, "testv_hours": 4.0, "testv_push": False}
TESTV_PATHS = ("/api/testversion",)
TESTV_CHILD_PATHS = ("/api/testv_child",)


def _testv_envf(name, default):
    try:
        return float(os.environ.get(name) or default)
    except ValueError:
        return float(default)


TESTV_CONFIRM_S = _testv_envf("MW_TEST_TESTV_CONFIRM", 600)      # «Test version runs well» within 10 minutes
TESTV_FIRST_S = _testv_envf("MW_TEST_TESTV_FIRST", 240)          # the first answer of the test version (build is done before)
TESTV_CHECK_S = _testv_envf("MW_TEST_TESTV_CHECK", 10)           # one look at the web page
TESTV_FAILS = int(_testv_envf("MW_TEST_TESTV_FAILS", 6))         # so many looks without an answer in a row -> back
TESTV_BTN_S = 5.0                                             # hold «Acknowledge alarm» so long -> back
TESTV_BUILD_S = 900
TESTV_STOP_S = 20.0
TESTV_MAX_FILE = 20 * 1024 * 1024                             # files of the data folder bigger than this are not copied
TESTV_MODELS_MAX = 400 * 1024 * 1024
for _k, _v in TESTV_DEF.items():
    CFG.setdefault(_k, _v); DEFAULTS.setdefault(_k, _v); FACTORY_CFG.setdefault(_k, _v)
USER_SETTINGS_DENY.update(TESTV_DEF); APPKEY_DENY_KEYS.update(TESTV_DEF); LOCK_DENY_KEYS.update(TESTV_DEF)
APPKEY_DENY_PATHS.update(TESTV_PATHS + TESTV_CHILD_PATHS)
LOCK_DENY_PATHS.update(TESTV_PATHS)

# files of the data folder that never go into the copy (state of THIS MoveEye, old pushes, guards of the update)
TESTV_SKIP = {"motionwatch.log", "update_guard.json", "update_bad.json", "run_state.json", "start_hang.txt", "start_hang.txt.old",
           "restart_time.json", "zusatz_restart.json", "entwickler_kopie.json", "testversion.json", "testversion_zurueck.json",
           "testversion_zurueck.json.old", "feedback_outbox.json", "motionwatch_settings.backup.json",
           "motionwatch_settings.before_import.json", "motionwatch_settings.json",
           "anzeige_ansicht.html"}                             # the own view of the owner (ANZEIGE_FILE, 639sb)
TESTV_LOGIN_KEYS = {"web_pw_hash", "users", "trusted", "app_keys", "guest_token", "ext_token", "shortcut_token", "lock_pin", "protect_pin"}
TESTV_PUSH_KEYS = {"telegram_token", "pushover_token", "email_password", "notify_url", "ntfy_topic_info", "ntfy_topic_geraet", "ntfy_topic_claude"}
TESTV_SECRET_RE = re.compile(r"(token|api_key|apikey|cloud_key|secret|password|_pass$|_pw$|(^|_)key$)")
TESTV_NO_MODULES = ("RPi", "gpiozero", "lgpio", "pigpio", "smbus", "smbus2", "spidev", "picamera2", "libcamera", "senxor", "pysenxor",
                 "board", "busio", "digitalio", "bluetooth", "dbus", "pydbus", "serial", "usb", "evdev", "pyaudio", "sounddevice",
                 "alsaaudio", "simpleaudio", "pygame", "neopixel", "rpi_ws281x")
# programs a test version never starts (side: also everything with sound, camera, GPIO and network; switch: only the system)
TESTV_PROG_SYSTEM = {"sudo", "pkexec", "doas", "crontab", "apt", "apt-get", "dpkg", "pip", "pip3", "raspi-config", "hostnamectl",
                  "timedatectl", "update-rc.d", "loginctl", "usermod", "chpasswd", "passwd", "mount", "umount", "udisksctl", "smbpasswd"}
TESTV_PROG_SIDE = {"aplay", "arecord", "paplay", "parecord", "pactl", "pacmd", "pw-play", "pw-record", "pw-cat", "amixer", "espeak",
                "espeak-ng", "piper", "mpg123", "mpv", "cvlc", "vlc", "raspistill", "raspivid", "i2cset", "i2cget", "i2cdetect",
                "i2ctransfer", "pinctrl", "raspi-gpio", "gpioset", "gpioget", "gpiomon", "bluetoothctl", "hciconfig", "rfkill", "nmcli",
                "iw", "iwconfig", "wpa_cli", "tailscale", "shutdown", "reboot", "poweroff", "halt", "mmcli", "gammu", "v4l2-ctl"}
TESTV_SYSTEMCTL_OK = {"is-active", "is-enabled", "status", "show", "cat", "list-units", "is-failed", "--version"}
TESTV = {"lock": threading.Lock(), "busy": "", "msg": "", "err": "", "fmt": {}, "proc": None, "port": 0, "start": 0.0, "until": 0.0,
      "back": None, "child": {"ok_t": 0.0}}


# ---- where ---------------------------------------------------------------------------------------------------------------------
def testv_base():
    """<data folder>-testversion next to the data folder (never inside it, never inside the copy)"""
    d = os.path.realpath(DATA_DIR)
    return os.path.join(os.path.dirname(d), os.path.basename(d) + "-testversion")


def testv_state_file():
    return os.path.join(DATA_DIR, "testversion.json")


def testv_back_file(data_dir=None):
    return os.path.join(data_dir or DATA_DIR, "testversion_zurueck.json")


def testv_port():
    try:
        p = int(CFG.get("testv_port") or 0)
    except (TypeError, ValueError):
        p = 0
    wp = int(CFG.get("web_port") or 5000)
    return p if 1024 <= p <= 65533 and abs(p - wp) > 2 else wp + 10     # +1 https, +2 games (of both)


def testv_hours():
    try:
        return max(0.25, min(24.0, float(CFG.get("testv_hours") or 4.0)))
    except (TypeError, ValueError):
        return 4.0


def _testv_json_write(p, d, mode=0o600):
    try:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p + ".tmp", "w", encoding="utf-8") as f:
            json.dump(d, f)
        os.chmod(p + ".tmp", mode)
        os.replace(p + ".tmp", p)
        return True
    except OSError:
        return False


def _testv_json_read(p):
    try:
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


# ---- the copy: build it, check it --------------------------------------------------------------------------------------------
def testv_copy():
    """(folder of the developer copy, "") or ("", English reason)"""
    why = dk_platform()
    if why:
        return "", why
    path, why = dk_check_dir()
    if why:
        return "", why
    if not (os.path.isfile(os.path.join(path, "werkzeuge", "bauen.py")) and os.path.isfile(os.path.join(path, "quelle", "010_grundlagen.py"))):
        return "", "There is no copy in this folder yet - «Create developer copy» first."
    return path, ""


def testv_copy_version(path):
    try:
        with open(os.path.join(path, "quelle", "010_grundlagen.py"), encoding="utf-8") as f:
            m = re.search(r'^APP_VERSION = "(\d{1,3}\.\d{1,3}\.\d{1,3})"', f.read(), re.M)
        return m.group(1) if m else ""
    except OSError:
        return ""


def testv_build(path):
    """(file of the test version, "") or ("", English reason) - builds the copy and checks that it knows this part"""
    v = testv_copy_version(path)
    if not v:
        return "", "The copy has no version number (quelle/010_grundlagen.py)."
    logp = os.path.join(testv_base(), "bauen.txt")
    try:
        os.makedirs(testv_base(), exist_ok=True)
        with open(logp, "w", encoding="utf-8") as lf:
            r = subprocess.run([sys.executable, os.path.join("werkzeuge", "bauen.py")], cwd=path, stdout=lf, stderr=subprocess.STDOUT,
                               stdin=subprocess.DEVNULL, timeout=TESTV_BUILD_S, env=dict(os.environ, PYTHONUNBUFFERED="1"))
        rc = r.returncode
    except subprocess.TimeoutExpired:
        rc = 124
    except OSError:
        rc = 127
    if rc != 0:
        tail = ""
        try:
            with open(logp, encoding="utf-8", errors="replace") as f:
                tail = " ".join(f.read().strip().splitlines()[-2:])[-160:]
        except OSError:
            pass
        log_event("sys", "Test version: building the copy failed (code %d)%s" % (rc, (": " + tail) if tail else ""))
        return "", "Building the copy failed - see bauen.txt in the folder of the test version."
    prog = os.path.join(path, "webcam_bewegung_%s.py" % v.replace(".", "_"))
    try:
        with open(prog, "rb") as f:
            data = f.read()
    except OSError:
        return "", "Building the copy failed - see bauen.txt in the folder of the test version."
    if b"TESTV_PROTO = " not in data:
        return "", "The copy does not know the test version yet - «Refresh copy» first."
    return prog, ""


# ---- the data copy ------------------------------------------------------------------------------------------------------------
def testv_clean_cfg(cfg, push):
    """the settings for the copy: login stays, other secrets are emptied, push only when wanted"""
    out = dict(cfg)
    keep = TESTV_LOGIN_KEYS | (TESTV_PUSH_KEYS if push else set())
    for k, v in cfg.items():
        if k in keep or not TESTV_SECRET_RE.search(k):
            continue
        if isinstance(v, str) and v:
            out[k] = ""
        elif isinstance(v, (list, dict)) and v and k not in keep:
            out[k] = type(v)()
    if cfg.get("web_password") and not cfg.get("web_pw_hash"):
        out["web_pw_hash"] = pw_hash(str(cfg["web_password"]))  # a password of the command line: the copy gets it as hash
    out["web_password"] = ""
    return out


def testv_fixed(mode, data_dir, push, ackpin=""):
    """settings that are always so in a test version (only keys this MoveEye knows)"""
    d = {"update_mode": "off", "update_unsigned": False, "update_token": "", "hotspot_on": False, "tunnel_on": False,
         "helper_serve": False, "hp_auto": False, "backup_type": "off", "fleet": [], "record_dir": os.path.join(data_dir, "recordings"),
         "sim_autostart": False, "devcopy_dir": "", "devcopy_gh_token": "", "notify_on": bool(push), "setup_done": True,
         "desktop_notice": False, "storage_path": ""}
    if not push:
        d.update(email_on=False, sms_on=False, webpush_on=False, mqtt_on=False)
    if mode == "side":
        d.update(thermal_on=False, thermal_alarm=False, light_white="off", light_ir="off", patrol=False, track_person=False,
                 btn_on=False, nightvision=False, nightvision_auto=False, siren_on=False, relays_on=False, noise_alarm=False, mqtt_on=False,
                 buero_status_on=False)            # 639sc: the real MoveEye next to it writes the file
    if ackpin:
        d["btn_gpio_ack"] = ""                         # the watcher holds this button (5 s = back to normal)
    return {k: v for k, v in d.items() if k in CFG}


def testv_prepare_data(dst, mode, push, ackpin=""):
    """copy the small files of the data folder and the settings (clean) into dst - the real data folder is only read"""
    os.makedirs(dst, exist_ok=True)
    try:
        os.chmod(dst, 0o700)
    except OSError:
        pass
    real = os.path.realpath(DATA_DIR)
    for n in sorted(os.listdir(real)):
        p = os.path.join(real, n)
        if n in TESTV_SKIP or n.startswith(".") or n.endswith((".tmp", ".old")) or ".bad-" in n or os.path.islink(p) or not os.path.isfile(p):
            continue
        try:
            if os.path.getsize(p) <= TESTV_MAX_FILE:
                shutil.copy2(p, os.path.join(dst, n))
        except OSError:
            pass
    md = os.path.join(real, "models")                   # the AI models (else the test version has no AI)
    if os.path.isdir(md) and not os.path.islink(md):
        files = [(f, os.path.join(md, f)) for f in os.listdir(md) if os.path.isfile(os.path.join(md, f)) and not os.path.islink(os.path.join(md, f))]
        tot = sum(os.path.getsize(p) for _f, p in files)
        if tot <= TESTV_MODELS_MAX and dk_free(dst) - tot > dk_min_free():
            os.makedirs(os.path.join(dst, "models"), exist_ok=True)
            for f, p in files:
                q = os.path.join(dst, "models", f)
                try:
                    if not (os.path.isfile(q) and os.path.getsize(q) == os.path.getsize(p)):
                        shutil.copy2(p, q)
                except OSError:
                    pass
    data = settings_data()
    cfg = testv_clean_cfg(dict(data.get("cfg") or {}, web_password=CFG.get("web_password") or ""), push)
    cfg.update(testv_fixed(mode, dst, push, ackpin))
    data["cfg"] = cfg
    _testv_json_write(os.path.join(dst, SETTINGS_NAME), data)
    os.makedirs(os.path.join(dst, "recordings"), exist_ok=True)
    return dst


def _testv_env(mode, extra):
    env = {k: v for k, v in os.environ.items() if k not in ("NOTIFY_SOCKET", "WATCHDOG_USEC", "WATCHDOG_PID", "MW_START_WD", "MOTIONWATCH_HOME",
                                                             "MW_TESTV_WATCH", "LISTEN_FDS", "LISTEN_PID", "LISTEN_FDNAMES")}
    env.update(MW_TESTV=mode, MW_TESTV_PARENT=str(os.getpid()), PYTHONUNBUFFERED="1")
    env.update({k: str(v) for k, v in extra.items()})
    return env


def _testv_args(prog, data, port, bind, https, cert, key):
    a = [sys.executable, prog, "--headless", "--config", data, "--port", str(int(port)), "--bind", bind or "0.0.0.0"]
    if https:
        a.append("--https")
        if cert and key:
            a += ["--cert", cert, "--key", key]
    return a


def _testv_kill(proc, wait=TESTV_STOP_S):
    """end the test version and everything it started (own session): TERM, then KILL"""
    if proc is None:
        return
    for sig in (signal.SIGTERM, signal.SIGCONT):
        try:
            os.killpg(proc.pid, sig)
        except OSError:
            pass
    try:
        proc.wait(wait)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except OSError:
            pass
        try:
            proc.wait(10)
        except subprocess.TimeoutExpired:
            pass


def testv_probe(port, bind="", https=False, timeout=3.0):
    """True when something answers HTTP on this port (any status, also 401 / 503)"""
    import urllib.request, urllib.error, ssl
    host = "127.0.0.1" if (bind or "0.0.0.0") in ("0.0.0.0", "", "::") else bind
    url = "%s://%s:%d/api/appearance" % ("https" if https else "http", "[%s]" % host if ":" in host else host, int(port))
    try:
        op = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=ssl._create_unverified_context()))
        with op.open(url, timeout=timeout) as r:
            r.read(64)
        return True
    except urllib.error.HTTPError:
        return True
    except Exception:
        return False


def _testv_port_free(port, bind=""):
    import socket
    try:
        with socket.socket() as s:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            s.bind((bind if bind not in ("", "::") else "0.0.0.0", int(port)))
        return True
    except OSError:
        return False


# ---- next to the real MoveEye (side) ------------------------------------------------------------------------------------------
def _testv_done(msg="", err="", **fmt):
    TESTV.update(busy="", msg=msg, err=err, fmt=fmt)


def testv_running():
    p = TESTV.get("proc")
    return p is not None and p.poll() is None


def testv_feed():
    """one still picture of the real MoveEye for the test version next to it (the pure picture, without marks)"""
    w = WATCH_REF.get("w")
    if w is None:
        return False
    w.clean_until = max(float(getattr(w, "clean_until", 0.0) or 0.0), time.time() + 6.0)
    img = getattr(w, "frame_clean", None)
    if img is None:
        img = getattr(w, "frame_out", None)
    if img is None:
        return False
    ok_, buf = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 85])
    if not ok_:
        return False
    p = os.path.join(testv_base(), "standbild.jpg")
    try:
        with open(p + ".tmp", "wb") as f:
            f.write(buf.tobytes())
        os.replace(p + ".tmp", p)
        return True
    except OSError:
        return False


def _testv_side_loop(proc):
    n = 0
    while TESTV.get("proc") is proc:
        rc = proc.poll()
        if rc is not None:
            TESTV["proc"] = None
            _testv_json_write(testv_state_file(), {})
            log_event("sys", "Test version next to MoveEye ended (code %s)" % rc)
            if not TESTV["busy"]:
                _testv_done(err="The test version has ended (code {rc}).", rc=rc)
            return
        if time.time() > TESTV["until"]:
            log_event("sys", "Test version next to MoveEye: time is up (%.1f h) - stopped" % testv_hours())
            testv_stop(why="time")
            return
        if n % 2 == 0:
            try:
                testv_feed()
            except Exception:
                pass
        n += 1
        time.sleep(1.0)


def _testv_side_work(path):
    try:
        prog, why = testv_build(path)
        if why:
            _testv_done(err=why); return False
        TESTV["busy"] = "start"
        data = testv_prepare_data(os.path.join(testv_base(), "seite"), "side", bool(CFG.get("testv_push")))
        port = testv_port()
        if not _testv_port_free(port, WEB_OPTS.get("bind") or ""):
            _testv_done(err="Port {port} is in use - choose another port for the test version.", port=port); return False
        until = time.time() + testv_hours() * 3600
        try:
            testv_feed()
        except Exception:
            pass
        out = open(os.path.join(testv_base(), "ausgabe-seite.txt"), "w", encoding="utf-8")
        env = _testv_env("side", {"MW_TESTV_DIR": testv_base(), "MW_TESTV_UNTIL": int(until), "MW_TESTV_PUSH": int(bool(CFG.get("testv_push")))})
        proc = subprocess.Popen(_testv_args(prog, data, port, WEB_OPTS.get("bind"), WEB_OPTS.get("https"), WEB_OPTS.get("cert"), WEB_OPTS.get("key")),
                                cwd=path, env=env, stdout=out, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True, close_fds=True)
        out.close()
        TESTV.update(proc=proc, port=port, start=time.time(), until=until)
        _testv_json_write(testv_state_file(), {"mode": "side", "pid": proc.pid, "port": port, "t": int(time.time()), "until": int(until)})
        log_event("sys", "Test version (NOT signed, version %s of the developer copy) started next to MoveEye on port %d, data copy in %s, without hardware, until %s"
                  % (testv_copy_version(path), port, data, time.strftime("%H:%M", time.localtime(until))))
        threading.Thread(target=_testv_side_loop, args=(proc,), daemon=True, name="testv-side").start()
        _testv_done(msg="The test version runs on port {port} until {until}.", port=port, until=time.strftime("%H:%M", time.localtime(until)))
        return True
    except Exception as e:
        log_event("sys", "Test version: start failed: " + e.__class__.__name__)
        _testv_done(err="The test version could not be started.")
        return False


def testv_start(wait=False):
    path, why = testv_copy()
    if why:
        return False, why
    if not dk_quiet():
        return False, "Not during an alarm - try again in a few minutes."
    with TESTV["lock"]:
        if TESTV["busy"] or testv_running():
            return False, "The test version is already running or starting."
        if DK.get("busy"):
            return False, "git is working on the copy …"
        TESTV.update(busy="build", msg="", err="", fmt={})
    if wait:
        _testv_side_work(path)
    else:
        threading.Thread(target=_testv_side_work, args=(path,), daemon=True, name="testv-start").start()
    return True, ""


def testv_stop(why="admin"):
    proc = TESTV.get("proc")
    if proc is None or proc.poll() is not None:
        TESTV["proc"] = None
        return False, "The test version is not running."
    TESTV["proc"] = None
    _testv_kill(proc)
    _testv_json_write(testv_state_file(), {})
    log_event("sys", "Test version next to MoveEye stopped" + (" (time is up)" if why == "time" else " by the administrator" if why == "admin" else ""))
    _testv_done(msg="The time of the test version is up - stopped." if why == "time" else "The test version is stopped.")
    return True, ""


# ---- «Switch to the test version» (real MoveEye -> watcher) ---------------------------------------------------------------------
def testv_ackpin():
    v = str(CFG.get("btn_gpio_ack") or "")
    return v if (CFG.get("btn_on") and v.isdigit()) else ""


def _testv_admin_hashes():
    h = [CFG["web_pw_hash"]] if CFG.get("web_pw_hash") else []
    h += [u["hash"] for u in CFG.get("users") or [] if isinstance(u, dict) and u.get("role") == "admin" and u.get("hash") and not u.get("nopw")]
    tr_ = [e.get("h") for e in CFG.get("trusted") or [] if isinstance(e, dict) and e.get("role", "admin") == "admin" and e.get("h")]
    return h, tr_


def _testv_switch_work(path):
    try:
        prog, why = testv_build(path)
        if why:
            _testv_done(err=why); return False
        if not dk_quiet():
            _testv_done(err="Not during an alarm - try again in a few minutes."); return False
        TESTV["busy"] = "switch"
        if testv_running():
            testv_stop(why="switch")
        base = testv_base()
        ack = testv_ackpin()
        push = bool(CFG.get("testv_push"))
        data = testv_prepare_data(os.path.join(base, "wechsel"), "switch", push, ack)
        ctl = os.path.join(base, "wechsel-steuerung")
        os.makedirs(ctl, exist_ok=True)
        for n in ("ok", "back", "status.json"):
            try:
                os.remove(os.path.join(ctl, n))
            except OSError:
                pass
        hashes, trusted = _testv_admin_hashes()
        W = {"v": 1, "prog": prog, "copy": path, "data": data, "ctl": ctl, "base": base, "port": int(CFG["web_port"]), "wport": testv_port(),
             "bind": WEB_OPTS.get("bind") or "0.0.0.0", "https": bool(WEB_OPTS.get("https")), "cert": WEB_OPTS.get("cert") or "",
             "key": WEB_OPTS.get("key") or "", "argv": _base_args(), "real_file": os.path.abspath(__file__), "real_data": os.path.realpath(DATA_DIR),
             "lang": cur_lang(), "auth": hashes, "trust": trusted, "plain": bool(CFG.get("web_password")), "ack": ack, "push": push,
             "ver": testv_copy_version(path), "t": int(time.time())}
        jp = os.path.join(base, "waechter.json")
        if not _testv_json_write(jp, W):
            _testv_done(err="The test version could not be started."); return False
        _testv_json_write(testv_state_file(), {"mode": "switch", "t": int(time.time()), "ver": W["ver"]})
        log_event("sys", "SWITCH to the test version (NOT signed, version %s of the developer copy, data copy in %s) by the administrator - "
                  "this MoveEye pauses completely; back by itself without «runs well» within %d min, on a crash or without an answer"
                  % (W["ver"], data, round(TESTV_CONFIRM_S / 60)))
        L = cur_lang()
        dk_push(tr("MoveEye: switched to the TEST VERSION (not signed). Confirm «Test version runs well» within 10 min, else it goes back by itself. Back: page of the test version, port {wport}, or hold «Acknowledge alarm» 5 s.", L).format(wport=W["wport"]), topic="geraet")
        RESTART["pending"] = "testversion"
        time.sleep(1.5)                                   # the page and the push get out first (the push: at most 10 s more)
        end = time.time() + 10.0
        while time.time() < end and any("_dispatch" in t.name for t in threading.enumerate()):
            time.sleep(0.2)
        w = WATCH_REF.get("w")
        end = time.time() + 10.0
        while w is not None and getattr(w, "writer", None) is not None and time.time() < end:
            time.sleep(0.2)
        try:
            if AUDIO is not None:
                AUDIO.wait_mux(20.0)
            sound_stop(); talk_stop()
        except Exception:
            pass
        PAUSING["on"] = True                              # relays and lights off before the program goes away (like «Pause»)
        time.sleep(0.6)
        try:
            if getattr(w, "sights", None) is not None:
                w.sights.tick(time.time(), force=True)
        except Exception as _qe:
            log_quiet("rec.sightings_store", _qe)
        save_settings_now()
        _close_fds_on_exec()
        os.execve(sys.executable, [sys.executable, os.path.abspath(__file__)] + _base_args(), dict(os.environ, MW_TESTV_WATCH=jp))
    except Exception as e:
        RESTART["pending"] = ""; PAUSING["on"] = False
        log_event("sys", "Test version: switch failed: " + e.__class__.__name__)
        _testv_done(err="The test version could not be started.")
        return False


def testv_switch(yes=False):
    if not yes:
        return False, "Please confirm the warning first."
    path, why = testv_copy()
    if why:
        return False, why
    if not dk_quiet():
        return False, "Not during an alarm - try again in a few minutes."
    if RESTART.get("pending"):
        return False, "a restart is already running"
    with TESTV["lock"]:
        if TESTV["busy"]:
            return False, "The test version is already running or starting."
        if DK.get("busy"):
            return False, "git is working on the copy …"
        TESTV.update(busy="build", msg="", err="", fmt={})
    log_event("sys", "Test version: switch asked by the administrator (warning confirmed) - building the copy")
    threading.Thread(target=_testv_switch_work, args=(path,), daemon=True, name="testv-switch").start()
    return True, ""


# ---- the watcher (runs in the REAL MoveEye after the switch, same PID) ------------------------------------------------------------
TESTV_REASONS = {
    "crash": "The test version ended by itself (code {rc}) - back to normal.",
    "nostart": "The test version did not start (no answer within {s} s) - back to normal.",
    "noanswer": "The test version did not answer any more - back to normal.",
    "noconfirm": "Nobody confirmed «Test version runs well» within {m} min - back to normal.",
    "back_test": "«Back to normal» in the test version - back to normal.",
    "back_watch": "«Back to normal» on the page of the watcher - back to normal.",
    "back_button": "The button «Acknowledge alarm» was held for 5 s - back to normal.",
    "stopped": "MoveEye was stopped while the test version ran.",
    "reboot": "MoveEye or the Pi was restarted while the test version ran - normal again.",
    "error": "The watcher had a problem - back to normal to be safe.",
}
TESTV_WAECHTER = """<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>MoveEye – __T__</title><style>body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:#0b0f14;
color:#e6edf3;font:16px/1.5 system-ui,sans-serif;text-align:center;padding:20px;box-sizing:border-box}.c{max-width:440px}.m{color:#8b9bb0}
button{font:inherit;font-weight:700;padding:12px 22px;border-radius:12px;border:0;background:#2f81f7;color:#fff;cursor:pointer;margin-top:14px}
a{color:#7cb7ff}.x{position:fixed;top:10px;left:12px}</style></head><body><a class="x" href="__LINK__">‹ __TO__</a><div class="c">
<div style="font-size:48px">🧪</div><h2>__T__</h2><p>__STATE__</p><p class="m">__NOTE__</p>
<form method="post" action="/back"><button>↩ __BACK__</button></form></div></body></html>"""


def _testv_auth_ok(W, handler):
    """the watcher page: like «Pause» - without a password always, from this computer always, else the administrator"""
    if not (W.get("auth") or W.get("trust") or W.get("plain")):
        return True
    if handler.client_address[0] in ("127.0.0.1", "::1", "::ffff:127.0.0.1"):
        return True
    ck = handler.headers.get("Cookie", "")
    m = re.search(r"(?:^|;\s*)%s=([A-Za-z0-9_\-]{20,100})" % TRUST_COOKIE, ck)
    if m and any(hmac.compare_digest(_trust_hash(m.group(1)), h) for h in W.get("trust") or []):
        return True
    h = handler.headers.get("Authorization", "")
    if not h.startswith("Basic "):
        return False
    import base64
    try:
        pw = base64.b64decode(h[6:]).decode("utf-8", "replace").split(":", 1)[1]
    except (ValueError, IndexError):
        return False
    if W.get("plain"):
        argv = W.get("argv") or []
        if "--web-password" in argv and argv.index("--web-password") + 1 < len(argv):
            if hmac.compare_digest(pw.encode(), argv[argv.index("--web-password") + 1].encode()):
                return True
    return any(pw_check(pw, x) for x in W.get("auth") or [])


def _testv_watch_server(W, ST):
    import http.server
    L = W.get("lang") or "de"

    class H(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _send(self, code, body, ctype="text/html; charset=utf-8", extra=None):
            data = body.encode()
            self.send_response(code)
            self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(data))); self.send_header("Cache-Control", "no-store")
            for k, v in (extra or {}).items():
                self.send_header(k, v)
            self.end_headers(); self.wfile.write(data)

        def do_GET(self):
            if self.path.startswith("/api/"):
                self._send(200, json.dumps({"watcher": True, "confirmed": ST.get("confirmed", False), "deadline": ST.get("deadline", 0)}), "application/json")
                return
            host = (self.headers.get("Host") or "127.0.0.1").rsplit(":", 1)[0]
            link = "%s://%s:%d/" % ("https" if W.get("https") else "http", host, int(W.get("port") or 5000))
            st = (tr("Confirmed - it runs until «Back to normal».", L) if ST.get("confirmed") else
                  tr("Not confirmed yet - back by itself at {t}.", L).format(t=time.strftime("%H:%M", time.localtime(ST.get("deadline", 0)))))
            page = (TESTV_WAECHTER.replace("__T__", tr("Test version is running", L)).replace("__STATE__", st).replace("__LINK__", link)
                    .replace("__TO__", tr("To the test version", L)).replace("__BACK__", tr("Back to normal", L))
                    .replace("__NOTE__", tr("This page belongs to the real MoveEye (the watcher). It works even when the test version hangs.", L)))
            self._send(200, page)

        def do_POST(self):
            if self.path != "/back":
                self._send(404, "not found", "text/plain"); return
            if not _testv_auth_ok(W, self):
                self._send(401, tr("Login required", L), "text/plain; charset=utf-8", {"WWW-Authenticate": 'Basic realm="MoveEye", charset="UTF-8"'}); return
            ST["back"] = "back_watch"
            self._send(200, "<meta http-equiv='refresh' content='25;url=/'>" + tr("Back to normal …", L))

    for _i in range(20):
        try:
            http.server.ThreadingHTTPServer.allow_reuse_address = True
            srv = http.server.ThreadingHTTPServer((W.get("bind") or "0.0.0.0", int(W["wport"])), H)
            srv.daemon_threads = True
            threading.Thread(target=srv.serve_forever, daemon=True, name="testv-watchpage").start()
            return srv
        except (OSError, KeyError, ValueError):
            time.sleep(1.0)
    return None


def _testv_button(W):
    """() -> pressed? for «Acknowledge alarm» (the watcher holds it; tests: a file)"""
    tf = os.environ.get("MW_TEST_TESTV_BTN")
    if tf:
        return (lambda: os.path.exists(tf)), (lambda: None)
    if not W.get("ack"):
        return None, (lambda: None)
    try:
        from gpiozero import DigitalInputDevice
        dev = DigitalInputDevice(int(W["ack"]), pull_up=True)
        return (lambda: bool(dev.value)), dev.close
    except Exception:
        return None, (lambda: None)


def _testv_watch_run(W, ST):
    """the test version as a child; returns the reason for going back (or "TERM")"""
    signal.signal(signal.SIGTERM, lambda *_a: ST.__setitem__("term", True))
    sd_notify("READY=1\nSTATUS=test version")
    log_event("sys", "Watcher of the test version runs (PID %d) - test version %s on port %d, page of the watcher on port %d"
              % (os.getpid(), W.get("ver", "?"), W["port"], W["wport"]))
    ST["srv"] = _testv_watch_server(W, ST)
    pressed, ST["btn_close"] = _testv_button(W)
    out = open(os.path.join(W["base"], "ausgabe-wechsel.txt"), "w", encoding="utf-8")
    env = _testv_env("switch", {"MW_TESTV_DIR": W["base"], "MW_TESTV_CTL": W["ctl"], "MW_TESTV_UNTIL": 0, "MW_TESTV_PUSH": int(bool(W.get("push"))),
                             "MW_TESTV_WPORT": W["wport"], "MW_TESTV_ACK": W.get("ack") or ""})
    proc = subprocess.Popen(_testv_args(W["prog"], W["data"], W["port"], W.get("bind"), W.get("https"), W.get("cert"), W.get("key")),
                            cwd=W["copy"], env=env, stdout=out, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True, close_fds=True)
    out.close()
    ST["proc"] = proc
    t0 = time.time()
    ST.update(deadline=t0 + TESTV_CONFIRM_S, confirmed=False)
    first, fails, last_chk, last_dog, last_st, held = False, 0, 0.0, 0.0, 0.0, None
    okf, backf = os.path.join(W["ctl"], "ok"), os.path.join(W["ctl"], "back")
    while True:
        now = time.time()
        if now - last_dog > 20:
            last_dog = now; sd_notify("WATCHDOG=1")
        if ST.get("term"):
            return "TERM"
        rc = proc.poll()
        if rc is not None:
            ST["rc"] = rc
            return "crash"
        if os.path.exists(backf):
            return "back_test"
        if ST.get("back"):
            return ST["back"]
        if not ST["confirmed"] and os.path.exists(okf):
            ST["confirmed"] = True
            log_event("sys", "Test version confirmed by the administrator («runs well») - it runs until «Back to normal»")
        if not ST["confirmed"] and now > ST["deadline"]:
            return "noconfirm"
        if now - last_chk >= TESTV_CHECK_S:
            last_chk = now
            if testv_probe(W["port"], W.get("bind"), W.get("https")):
                first, fails = True, 0
            elif first:
                fails += 1
                if fails >= TESTV_FAILS:
                    return "noanswer"
            elif now - t0 > TESTV_FIRST_S:
                return "nostart"
        if pressed is not None:
            try:
                p = pressed()
            except Exception:
                p = False
            held = (held or now) if p else None
            if held and now - held >= TESTV_BTN_S:
                return "back_button"
        if now - last_st >= 2.0:
            last_st = now
            _testv_json_write(os.path.join(W["ctl"], "status.json"), {"t0": int(t0), "deadline": int(ST["deadline"]), "confirmed": ST["confirmed"],
                                                                 "wport": W["wport"], "pid": os.getpid()}, 0o644)
        time.sleep(0.25)


def _testv_watch_back(W, ST, reason):
    """end the test version and become the real MoveEye again (os.execve, same PID) - never returns"""
    try:
        fmt = {"rc": ST.get("rc", "?"), "s": int(TESTV_FIRST_S), "m": max(1, round(TESTV_CONFIRM_S / 60))}
        code = "stopped" if reason == "TERM" else reason if reason in TESTV_REASONS else "error"
        _testv_json_write(testv_back_file(W.get("real_data") or DATA_DIR), {"reason": code, "t": int(time.time()), "fmt": fmt,
                                                                      "ver": W.get("ver", "")})
        log_event("sys", "Test version: " + TESTV_REASONS[code].format(**fmt))
    except Exception:
        pass
    try:
        _testv_kill(ST.get("proc"))
    except Exception:
        pass
    try:
        (ST.get("btn_close") or (lambda: None))()
    except Exception:
        pass
    srv = ST.get("srv")
    if srv is not None:
        try:
            srv.shutdown(); srv.server_close()
        except Exception:
            pass
    if reason == "TERM":
        sys.exit(0)                                       # the service is stopped: no going back here (systemd starts it normally)
    port, bind = int(W.get("port") or 0), W.get("bind") or ""
    end = time.time() + 30
    while port and time.time() < end and not _testv_port_free(port, bind):
        time.sleep(0.5)
    try:
        _close_fds_on_exec()
    except Exception:
        pass
    env = {k: v for k, v in os.environ.items() if k != "MW_TESTV_WATCH"}
    argv = W.get("argv") if isinstance(W.get("argv"), list) else sys.argv[1:]
    real = W.get("real_file") if W.get("real_file") and os.path.isfile(W.get("real_file")) else os.path.abspath(__file__)
    try:
        os.execve(sys.executable, [sys.executable, real] + [str(a) for a in argv], env)
    except OSError:
        sys.exit(1)                                       # systemd (Restart=always) starts the real MoveEye


def testv_watch_main(jp):
    os.environ.pop("MW_TESTV_WATCH", None)
    W, ST, reason = {}, {}, "error"
    try:
        W = _testv_json_read(jp)
        try:
            os.remove(jp)                                 # the hashes of the login are not needed on disk any more
        except OSError:
            pass
        if W.get("real_data"):
            set_data_dir(W["real_data"])
        reason = _testv_watch_run(W, ST)
    except BaseException as e:                            # never stays here: every problem -> back to normal
        reason = "TERM" if ST.get("term") else "error"
        try:
            log_event("sys", "Watcher of the test version: " + e.__class__.__name__)
        except Exception:
            pass
    _testv_watch_back(W, ST, reason)


# ---- inside the test version (this part in the copy, MW_TESTV = side / switch) ----------------------------------------------------
class _TestvNoHardware:
    """import hook: the hardware modules are «not installed» in the test version next to MoveEye"""
    def find_spec(self, name, path=None, target=None):
        top = name.split(".")[0]
        if top in TESTV_NO_MODULES or top.startswith("adafruit_"):
            raise ModuleNotFoundError(f"No module named '{name}' (test version)", name=name)
        return None


def testv_path_blocked(p, write=False):
    """side: no device files (camera, I2C, GPIO, sound), nothing written under /sys or /proc"""
    try:
        ap = os.path.realpath(os.path.abspath(os.fsdecode(p)))
    except (TypeError, ValueError):
        return False
    if ap.startswith("/dev/"):
        return not (ap in ("/dev/null", "/dev/zero", "/dev/random", "/dev/urandom", "/dev/full", "/dev/tty", "/dev/ptmx")
                    or ap.startswith(("/dev/shm/", "/dev/pts/", "/dev/fd/")))
    return bool(write and ap.startswith(("/sys/", "/proc/sys/")))


def testv_prog_blocked(args, mode=None, shell=False):
    """the name of a program the test version must not start, or "" """
    mode = mode or TESTV_ENV
    if not mode:
        return ""
    al = [args] if isinstance(args, (str, bytes, os.PathLike)) else list(args or [])
    if shell or (al and isinstance(al[0], str) and " " in al[0] and len(al) == 1):
        al = str(al[0] if al else "").split()
    i = 0
    while i < len(al):                                   # «nice -n 10 x», «sudo -n x», «env A=1 x», «timeout 5 x»
        nm = os.path.basename(os.fsdecode(al[i])).lower()
        if nm in ("nice", "ionice", "env", "timeout", "nohup", "stdbuf", "setsid"):
            i += 1
            while i < len(al) and (str(al[i]).startswith("-") or "=" in str(al[i]) or str(al[i]).isdigit()):
                i += 1
            continue
        break
    if i >= len(al):
        return ""
    nm = os.path.basename(os.fsdecode(al[i])).lower()
    rest = [str(x) for x in al[i + 1:]]
    if nm in TESTV_PROG_SYSTEM:
        return nm
    if nm == "systemctl" and not any(x in TESTV_SYSTEMCTL_OK for x in rest):
        return nm
    if mode == "side":
        if nm in TESTV_PROG_SIDE or nm.startswith(("rpicam-", "libcamera-")):
            return nm
        if nm in ("ffmpeg", "ffplay", "gst-launch-1.0") and any(x in ("alsa", "v4l2", "pulse") or x.startswith("/dev/") for x in rest):
            return nm
    return ""


_TESTV_REAL = {}


def testv_guards():
    """install the locks of the test version (side: no hardware at all; both: no changes to the system)"""
    import builtins as _b, errno as _er
    if _TESTV_REAL or not TESTV_ENV:
        return False
    _TESTV_REAL["Popen"] = real = subprocess.Popen

    class TvPopen(real):
        def __init__(self, args, *a, **k):
            nm = testv_prog_blocked(args, shell=bool(k.get("shell")))
            if nm:
                raise FileNotFoundError(_er.ENOENT, "test version: this program is not started", nm)
            super().__init__(args, *a, **k)
    subprocess.Popen = TvPopen
    _TESTV_REAL["system"] = os.system

    def testv_system(cmd):
        if testv_prog_blocked(str(cmd), shell=True):
            return 127 << 8
        return _TESTV_REAL["system"](cmd)
    os.system = testv_system
    if TESTV_ENV != "side":
        return True
    if not any(isinstance(x, _TestvNoHardware) for x in sys.meta_path):
        sys.meta_path.insert(0, _TestvNoHardware())
    _TESTV_REAL["open"], _TESTV_REAL["os_open"] = _b.open, os.open

    def topen(file, mode="r", *a, **k):
        if isinstance(file, (str, bytes, os.PathLike)) and testv_path_blocked(file, any(c in str(mode) for c in "wax+")):
            raise PermissionError(_er.EACCES, "test version: no hardware", os.fsdecode(file))
        return _TESTV_REAL["open"](file, mode, *a, **k)

    def tosopen(path, flags, *a, **k):
        if isinstance(path, (str, bytes, os.PathLike)) and testv_path_blocked(path, bool(flags & (os.O_WRONLY | os.O_RDWR))):
            raise PermissionError(_er.EACCES, "test version: no hardware", os.fsdecode(path))
        return _TESTV_REAL["os_open"](path, flags, *a, **k)
    _b.open = topen
    os.open = tosopen
    return True


class TestvStill:
    """camera of the test version next to MoveEye: the still picture the real MoveEye writes every 2 s"""
    def __init__(self):
        self.p = os.path.join(os.environ.get("MW_TESTV_DIR") or tempfile.gettempdir(), "standbild.jpg")
        self.m, self.img, self.last, self.fps = None, None, 0.0, 2.0

    def set_fps(self, fps):
        pass

    def read(self):
        wait = 1.0 / self.fps - (time.time() - self.last)
        if wait > 0:
            time.sleep(wait)
        self.last = time.time()
        try:
            m = os.stat(self.p).st_mtime_ns
            if m != self.m:
                img = cv2.imread(self.p)
                if img is not None:
                    self.img, self.m = img, m
        except OSError:
            pass
        if self.img is None:
            img = np.full((480, 640, 3), 60, np.uint8)
            cv2.putText(img, "Test version: waiting for a still picture", (20, 240), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (230, 230, 230), 2)
            return True, img
        return True, self.img.copy()

    def release(self):
        pass


def testv_child_enforce():
    if not TESTV_ENV:
        return 0
    n = 0
    for k, v in testv_fixed(TESTV_ENV, DATA_DIR, os.environ.get("MW_TESTV_PUSH") == "1", os.environ.get("MW_TESTV_ACK", "")).items():
        if CFG.get(k) != v:
            CFG[k] = v; n += 1
    return n


def _testv_child_loop():
    """the test version ends by itself when the real MoveEye (or the watcher) is gone or the time is up"""
    try:
        parent = int(os.environ.get("MW_TESTV_PARENT") or 0)
    except ValueError:
        parent = 0
    until = _testv_envf("MW_TESTV_UNTIL", 0)
    k = 0
    while True:
        time.sleep(2.0)
        k += 1
        gone = parent and os.getppid() != parent
        if gone or (until and time.time() > until):
            print("Test version: %s - ending" % ("the real MoveEye is gone" if gone else "time is up"), flush=True)
            try:
                os.kill(os.getpid(), signal.SIGTERM)
                time.sleep(20)
            finally:
                os._exit(0)
        if k % 5 == 0:
            try:
                testv_child_enforce()
            except Exception as _qe:
                log_quiet("testv.child_enforce", _qe)


def testv_child_state(L):
    ctl = os.environ.get("MW_TESTV_CTL") or ""
    st = _testv_json_read(os.path.join(ctl, "status.json")) if ctl else {}
    conf = bool(st.get("confirmed")) or (ctl and os.path.exists(os.path.join(ctl, "ok")))
    until = _testv_envf("MW_TESTV_UNTIL", 0)
    if TESTV_ENV == "switch":
        txt = (tr("TEST VERSION in place of MoveEye (not signed, own data).", L) + " " +
               (tr("Confirmed.", L) if conf else tr("Confirm «Test version runs well» until {t}, else back by itself.", L).format(
                   t=time.strftime("%H:%M", time.localtime(st.get("deadline") or 0)) if st.get("deadline") else "…")))
    else:
        txt = (tr("TEST VERSION next to MoveEye (not signed, own data, no hardware, still picture).", L) +
               (" " + tr("Ends at {t}.", L).format(t=time.strftime("%H:%M", time.localtime(until))) if until else ""))
    return {"ok": True, "mode": TESTV_ENV, "text": txt, "confirmed": bool(conf), "push": os.environ.get("MW_TESTV_PUSH") == "1",
            "wport": os.environ.get("MW_TESTV_WPORT") or "",
            "t": {"ok": tr("✓ Test version runs well", L), "back": tr("↩ Back to normal", L), "stop": tr("⏹ End test version", L),
                  "sure": tr("Back to the normal MoveEye now?", L)}}


def testv_child_action(a):
    ctl = os.environ.get("MW_TESTV_CTL") or ""
    if TESTV_ENV == "switch" and a in ("ok", "back") and ctl:
        try:
            with open(os.path.join(ctl, a), "w") as f:
                f.write(str(int(time.time())))
        except OSError:
            return False
        log_event("sys", "Test version: «%s» by the administrator" % ("runs well" if a == "ok" else "back to normal"))
        return True
    if TESTV_ENV == "side" and a == "stop":
        log_event("sys", "Test version: ended by the administrator")
        threading.Timer(1.0, lambda: os.kill(os.getpid(), signal.SIGTERM)).start()
        return True
    return False


TESTV_BANNER_HTML = r"""
<div id="testv-banner" style="position:fixed;left:0;right:0;bottom:0;z-index:2147483000;padding-bottom:max(8px,env(safe-area-inset-bottom))!important;display:flex;flex-wrap:wrap;gap:6px;align-items:center;padding:8px 10px;
background:repeating-linear-gradient(45deg,#7a3a00,#7a3a00 12px,#8f4600 12px,#8f4600 24px);color:#fff;font:14px/1.35 system-ui,sans-serif">
<span style="font-size:20px">🧪</span><span class="testv-t" style="flex:1 1 200px"></span>
<button type="button" class="testv-ok" hidden style="font:inherit;font-weight:700;border:0;border-radius:9px;padding:7px 12px;background:#1f8a3b;color:#fff">✓</button>
<button type="button" class="testv-back" hidden style="font:inherit;font-weight:700;border:0;border-radius:9px;padding:7px 12px;background:#fff;color:#7a3a00">↩</button>
</div>
<script>
(function () {
  const B = document.getElementById("testv-banner"); if (!B || window.__testvb) return; window.__testvb = 1;
  if (B.parentNode !== document.body) document.body.appendChild(B);
  const pad = () => { document.body.style.paddingBottom = (B.offsetHeight + 4) + "px"; }; pad(); window.addEventListener("resize", pad);
  const P = d => fetch("/api/testv_child", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(d)}).then(r => r.json());
  function show(j) {
    if (!j || !j.ok) return;
    B.querySelector(".testv-t").textContent = j.text;
    const ok = B.querySelector(".testv-ok"), bk = B.querySelector(".testv-back");
    ok.textContent = j.t.ok; bk.textContent = j.mode === "switch" ? j.t.back : j.t.stop;
    ok.hidden = j.mode !== "switch" || j.confirmed; bk.hidden = false; document.body.style.paddingBottom = (B.offsetHeight + 4) + "px";
    ok.onclick = () => P({action: "ok"}).then(load);
    bk.onclick = () => { if (confirm(j.t.sure)) P({action: j.mode === "switch" ? "back" : "stop"}).then(() => { B.querySelector(".testv-t").textContent = "…"; }); };
  }
  function load() { fetch("/api/testv_child?lang=" + (typeof LANG !== "undefined" ? LANG : ""), {cache: "no-store"}).then(r => r.ok ? r.json() : null).then(show).catch(() => {}); }
  load(); setInterval(load, 15000);
})();
</script>
"""


# ---- the menu: Einstellungen › System & Updates › Entwickler-Kopie (web and window) ------------------------------------------------------------
def testv_state(lang=None):
    L = norm_lang(lang) if lang else cur_lang()
    path, why = testv_copy()
    run = testv_running()
    lines = []
    if run:
        lines.append(tr("The test version runs on port {port} until {until}.", L).format(port=TESTV["port"], until=time.strftime("%H:%M", time.localtime(TESTV["until"]))))
    else:
        lines.append(tr("The test version is not running.", L))
    back = TESTV.get("back")
    fmt = dict(TESTV.get("fmt") or {})
    busy = TESTV["busy"]
    return {
        "ok": True, "can": not why, "why": tr(why, L) if why else "", "running": run, "busy": busy, "port": testv_port(), "until": int(TESTV["until"]) if run else 0,
        "hours": testv_hours(), "push": bool(CFG.get("testv_push")), "lines": lines, "port_set": int(CFG.get("testv_port") or 0),
        "busy_text": tr({"build": "building the copy … (a few minutes)", "start": "starting the test version …",
                         "switch": "switching to the test version …"}.get(busy, ""), L) if busy else "",
        "msg": _dk_t(TESTV["msg"], L, fmt) if TESTV["msg"] else "", "err": _dk_t(TESTV["err"], L, fmt) if TESTV["err"] else "",
        "back": _dk_t(TESTV_REASONS.get(back.get("reason"), TESTV_REASONS["error"]), L, back.get("fmt")) + " (" + time.strftime("%d.%m. %H:%M", time.localtime(back.get("t", 0))) + ")" if back else "",
        "t": {k: tr(v, L) for k, v in (("title", "🧪 Test version"), ("start", "🧪 Start test version"), ("stop", "⏹ Stop test version"),
                                       ("switch", "🔀 Switch to the test version"), ("open", "Open the test version"), ("port", "Port (0 = port of MoveEye + 10)"),
                                       ("hours", "At most hours"), ("push", "Push messages in the test version"), ("save", "Save"),
                                       ("note", "Builds the developer copy and starts it next to this MoveEye: own port, a copy of the settings, no hardware, the camera is a still picture of this MoveEye. Never signed - only for trying out."),
                                       ("warn", "WARNING: the test version is NOT signed and runs in place of this MoveEye, with camera and hardware. This MoveEye pauses completely (no protection of its own). It comes back by itself if the test version does not start, crashes, does not answer, or if you do not tap «Test version runs well» within 10 minutes. Back at any time: «Back to normal» in the test version, the page of the watcher (port of the test version) or hold «Acknowledge alarm» 5 s. Switch now?"))},
    }


def testv_api(d, lang=None):
    a = str((d or {}).get("action") or "")
    if a == "start":
        ok_, why = testv_start()
    elif a == "stop":
        ok_, why = testv_stop()
    elif a == "switch":
        ok_, why = testv_switch(bool((d or {}).get("yes")))
    elif a == "set":
        ok_, why = True, ""
        try:
            p = int((d or {}).get("port") or 0)
            h = float((d or {}).get("hours") or 4)
        except (TypeError, ValueError):
            p, h, ok_, why = 0, 4.0, False, "not a number"
        if ok_ and not (p == 0 or (1024 <= p <= 65533 and abs(p - int(CFG.get("web_port") or 5000)) > 2)):
            ok_, why = False, "not a number"
        if ok_:
            CFG.update(testv_port=p, testv_hours=max(0.25, min(24.0, h)), testv_push=bool((d or {}).get("push")))
            try:
                save_settings()
            except Exception as _qe:
                log_quiet("settings.testversion", _qe)
            TESTV.update(msg="Saved.", err="", fmt={})
    else:
        ok_, why = False, "?"
    st = testv_state(lang)
    if not ok_:
        st.update(ok=False, error=_dk_t(why, norm_lang(lang) if lang else cur_lang(), {}))
    return st


def testv_after_start():
    """the real MoveEye starts: report how the last switch ended (push + protocol), end a test version left over from before"""
    st = _testv_json_read(testv_state_file())
    b = _testv_json_read(testv_back_file())
    if st.get("mode") == "switch" and not b:                     # no reason written: the Pi / the service was restarted
        b = {"reason": "reboot", "t": int(time.time()), "fmt": {}}
        log_event("sys", "Test version: " + TESTV_REASONS["reboot"])
    if st.get("mode") == "side" and st.get("pid"):
        try:                                                     # MoveEye restarted itself (update, restart): the old child is ours
            with open("/proc/%d/stat" % int(st["pid"])) as f:
                pp = int(f.read().rsplit(")", 1)[1].split()[1])
            if pp == os.getpid():
                os.killpg(int(st["pid"]), signal.SIGTERM)
                log_event("sys", "Test version next to MoveEye ended (MoveEye was restarted)")
        except (OSError, ValueError, IndexError):
            pass
    if st:
        _testv_json_write(testv_state_file(), {})
    if b:
        TESTV["back"] = b
        try:
            os.replace(testv_back_file(), testv_back_file() + ".old")
        except OSError:
            pass
        txt = _dk_t(TESTV_REASONS.get(b.get("reason"), TESTV_REASONS["error"]), cur_lang(), b.get("fmt"))

        def tell():
            for _i in range(60):
                if WATCH_REF.get("w") is not None:
                    break
                time.sleep(1.0)
            time.sleep(5.0)
            dk_push("MoveEye: " + txt, topic="geraet")
        threading.Thread(target=tell, daemon=True, name="testv-back").start()


# ---- wrappers: rights, routes, settings, and what a test version never does -------------------------------------------------------
# ROLE_HOOKS (P8e): früher Hülle um role_allows - ROLE_NEXT = nicht meine Adresse, der nächste Eintrag / Teil 040 entscheidet
def _ra_639zzzzzzzu_testversion(role, path, method, d, perms=None):           # + 639zzzzzzzu: only the administrator
    if role != "admin" and (path in TESTV_PATHS or (path in TESTV_CHILD_PATHS and method != "GET")):
        return False
    return ROLE_NEXT


ROLE_HOOKS.append(_ra_639zzzzzzzu_testversion)


TESTV_CHILD_BLOCK = ("/api/update", "/api/autostart", "/api/devcopy", "/api/testversion", "/api/homepage", "/api/tunnel", "/api/storage",
                  "/api/usb", "/api/helper", "/api/fleet", "/api/settings/import", "/api/simintern", "/api/fehler/fix")
def _639zzzzzzzu_routes(app, reply, body):                     # + 639zzzzzzzu: /api/testversion (real) or /api/testv_child (test version)
    from flask import request, g

    def admin_only(L):
        if getattr(g, "role", "admin") != "admin" or getattr(g, "appkey", None) or CFG.get("lock_on"):
            return reply({"ok": False, "error": tr("Only for the administrator", L)}, 403)
        return None

    if TESTV_ENV:
        @app.before_request
        def testv_child_block():
            p = request.path
            if any(p == x or p.startswith(x + "/") for x in TESTV_CHILD_BLOCK):
                return reply({"ok": False, "error": tr("Not in the test version", norm_lang(request.args.get("lang") or CFG.get("lang")))}, 403)
            return None

        @app.after_request
        def testv_child_banner(resp):
            try:
                if resp.status_code == 200 and resp.mimetype == "text/html" and not resp.is_streamed and not resp.direct_passthrough:
                    t = resp.get_data(as_text=True)
                    i = t.rfind("</body>")
                    if i > 0 and 'id="testv-banner"' not in t:
                        resp.set_data(t[:i] + TESTV_BANNER_HTML + t[i:])
            except Exception:
                pass
            return resp

        @app.route("/api/testv_child", methods=["GET", "POST"])
        def api_testv_child():
            d = body() if request.method == "POST" else {}
            L = norm_lang(request.args.get("lang") or d.get("lang") or CFG.get("lang"))
            if request.method == "POST":
                bad = admin_only(L)
                if bad is not None:
                    return bad
                ok_ = testv_child_action(str(d.get("action") or ""))
                return reply(dict(testv_child_state(L), ok=ok_), 200 if ok_ else 400)
            return reply(testv_child_state(L))
        return

    @app.route("/api/testversion", methods=["GET", "POST"])
    def api_testversion():
        d = body() if request.method == "POST" else {}
        L = norm_lang(request.args.get("lang") or d.get("lang") or CFG.get("lang"))
        bad = admin_only(L)
        if bad is not None:
            return bad
        if request.method == "POST":
            st = testv_api(d, L)
            if st.get("ok") and d.get("action") in ("start", "stop", "switch"):
                log_event("sys", "Test version: «%s» by the administrator" % d.get("action"))
            return reply(st, 200 if st.get("ok") else 400)
        return reply(testv_state(L))
    try:
        testv_after_start()
    except Exception as e:
        log_event("sys", "Test version: " + e.__class__.__name__)


ROUTE_HOOKS.append(_639zzzzzzzu_routes)                   # Phase 2 (P8a): the web routes of this part, in part order (550)


_load_settings_tv = load_settings


# wraps: load_settings
def load_settings(*a, **k):                                    # + 639zzzzzzzu: the test version keeps its fixed settings
    r = _load_settings_tv(*a, **k)
    if TESTV_ENV:
        try:
            testv_child_enforce()
        except Exception as _qe:
            log_quiet("testv.child_enforce_load", _qe)
    return r


_open_source_tv = open_source


# wraps: open_source
def open_source(spec, thermal=False):                          # + 639zzzzzzzu: next to MoveEye the camera is its still picture
    if TESTV_ENV == "side":
        if thermal:
            return None, spec, source_label(spec), "no thermal camera in the test version"
        return TestvStill(), spec, "Still picture of MoveEye", ""
    return _open_source_tv(spec, thermal)


def _testv_noop_when_child(base):
    def f(*a, **k):
        if TESTV_ENV:
            return None
        return base(*a, **k)
    f.__name__ = getattr(base, "__name__", "f")
    return f


# what a test version never does to the computer (640 calls them by name; nothing changes for the real MoveEye)
_tunnel_start_tv = tunnel_start
_helper_server_start_tv = helper_server_start
_storage_apply_tv = storage_apply
_autostart_follow_version_tv = autostart_follow_version
_autostart_check_boot_tv = autostart_check_boot
_autostart_refresh_tv = autostart_refresh
_desktop_notice_tv = desktop_notice
_boot_hotspot_tv = boot_hotspot
_hotspot_switch_later_tv = hotspot_switch_later
# wraps: tunnel_start
tunnel_start = _testv_noop_when_child(_tunnel_start_tv)
# wraps: helper_server_start
helper_server_start = _testv_noop_when_child(_helper_server_start_tv)
# wraps: storage_apply
storage_apply = _testv_noop_when_child(_storage_apply_tv)
# wraps: autostart_follow_version
autostart_follow_version = _testv_noop_when_child(_autostart_follow_version_tv)
# wraps: autostart_check_boot
autostart_check_boot = _testv_noop_when_child(_autostart_check_boot_tv)
# wraps: autostart_refresh
autostart_refresh = _testv_noop_when_child(_autostart_refresh_tv)
# wraps: desktop_notice
desktop_notice = _testv_noop_when_child(_desktop_notice_tv)
# wraps: boot_hotspot
boot_hotspot = _testv_noop_when_child(_boot_hotspot_tv)
# wraps: hotspot_switch_later
hotspot_switch_later = _testv_noop_when_child(_hotspot_switch_later_tv)
_testv_netauto_init = NetAuto.__init__


def _testv_netauto_init_w(self, *a, **k):
    if TESTV_ENV:
        self.lost_since = None; self.next_retry = None   # no network automation in a test version
        return
    _testv_netauto_init(self, *a, **k)


# wraps: NetAuto.__init__
NetAuto.__init__ = _testv_netauto_init_w
_prepare_settings_file_tv = prepare_settings_file


# wraps: prepare_settings_file
def prepare_settings_file():
    if TESTV_ENV:
        return ""                                        # never takes settings from another folder
    return _prepare_settings_file_tv()


# ---- the panel in the developer copy (web) -------------------------------------------------------------------------------------
TESTV_JS = r"""
<script>
(function () {
  const L = () => (typeof LANG !== "undefined" ? LANG : "en");
  const E = (tag, cls, text) => { const x = document.createElement(tag); if (cls) x.className = cls; if (text != null) x.textContent = text; return x; };
  let BOX = null, TM = null, J = null;
  const P = d => fetch("/api/testversion", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(Object.assign({lang: L()}, d))}).then(r => r.json());
  function show(j) {
    if (!BOX || !j) return; J = j; const t = j.t || {};
    BOX.querySelector(".tv-h").textContent = t.title || "";
    BOX.querySelector(".tv-note").textContent = t.note || "";
    BOX.querySelector(".tv-lines").textContent = (j.why ? "⚠ " + j.why + "\n" : "") + (j.lines || []).join("\n") + (j.back ? "\n↩ " + j.back : "");
    const st = BOX.querySelector(".tv-st");
    st.textContent = j.busy ? "⏳ " + j.busy_text : (j.error || j.err) ? "⚠ " + (j.error || j.err) : j.msg ? "✓ " + j.msg : "";
    st.className = "tv-st " + ((j.error || j.err) && !j.busy ? "err" : "mut");
    const bs = BOX.querySelector(".tv-start"), bo = BOX.querySelector(".tv-stop"), bw = BOX.querySelector(".tv-switch");
    bs.textContent = t.start; bo.textContent = t.stop; bw.textContent = t.switch;
    bs.hidden = !!j.running; bo.hidden = !j.running;
    bs.disabled = bw.disabled = !j.can || !!j.busy;
    const a = BOX.querySelector(".tv-open"); a.hidden = !j.running; a.textContent = t.open + " ↗";
    a.href = location.protocol + "//" + location.hostname + ":" + j.port + "/";
    [["port", ".tv-lp"], ["hours", ".tv-lh"], ["push", ".tv-lu"]].forEach(([k, s]) => { BOX.querySelector(s).textContent = t[k] || k; });
    BOX.querySelector(".tv-save").textContent = t.save || "Save";
    const ip = BOX.querySelector(".tv-port"), ih = BOX.querySelector(".tv-hours"), iu = BOX.querySelector(".tv-push");
    if (document.activeElement !== ip) ip.value = j.port_set != null ? j.port_set : (j.port || 0);
    if (document.activeElement !== ih) ih.value = j.hours; iu.checked = !!j.push;
    if (j.busy) wake(1500);
  }
  const load = () => fetch("/api/testversion?lang=" + L(), {cache: "no-store"}).then(r => r.json()).then(show).catch(() => {});
  function wake(ms) { clearTimeout(TM); TM = setTimeout(() => { if (BOX && BOX.offsetParent !== null && !document.hidden) load(); else wake(5000); }, ms); }
  async function act(d) { try { show(await P(d)); } catch (e) {} wake(1200); }
  window.testvPanel = function (d) {
    if (d.querySelector("#testvpanel")) return;
    BOX = E("div", "auxbox"); BOX.id = "testvpanel"; BOX.style.marginTop = "10px";
    const css = E("style");
    css.textContent = "#testvpanel .tv-lines,#testvpanel .tv-st{white-space:pre-wrap;overflow-wrap:anywhere;margin:6px 0}#testvpanel .btns{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px}" +
      "#testvpanel .btns button{flex:1 1 150px}#testvpanel .tv-row{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-top:6px;font-size:13px}#testvpanel .tv-row input[type=number]{width:90px}" +
      "#testvpanel .tv-switch{background:#8f4600;color:#fff}";
    BOX.appendChild(css);
    BOX.appendChild(E("b", "tv-h")); BOX.appendChild(E("div", "mut tv-note")); BOX.appendChild(E("div", "tv-lines"));
    const a = E("a", "tv-open"); a.target = "_blank"; a.rel = "noopener"; a.hidden = true; a.style.cssText = "display:block;margin-top:4px;color:#7cb7ff;font-weight:600"; BOX.appendChild(a);
    const bb = E("div", "btns");
    const bs = E("button", "tv-start"); bs.type = "button"; bs.onclick = () => act({action: "start"});
    const bo = E("button", "sec tv-stop"); bo.type = "button"; bo.onclick = () => act({action: "stop"});
    const bw = E("button", "tv-switch"); bw.type = "button";
    bw.onclick = () => { if (J && confirm((J.t || {}).warn || "?")) act({action: "switch", yes: true}); };
    bb.append(bs, bo, bw); BOX.appendChild(bb);
    BOX.appendChild(E("div", "tv-st mut"));
    const row = E("div", "tv-row");
    const ip = E("input", "tv-port"); ip.type = "number"; ip.min = 0; ip.max = 65535;
    const ih = E("input", "tv-hours"); ih.type = "number"; ih.min = 0.25; ih.max = 24; ih.step = 0.25;
    const iu = E("input", "tv-push"); iu.type = "checkbox"; const lu = E("label"); lu.style.cssText = "display:flex;gap:6px;align-items:center;flex-basis:100%";
    const sv = E("button", "sec tv-save"); sv.type = "button";
    sv.onclick = () => act({action: "set", port: ip.value, hours: ih.value, push: iu.checked});
    lu.append(iu, E("span", "tv-lu"));
    row.append(E("span", "tv-lp"), ip, E("span", "tv-lh"), ih, lu, sv); BOX.appendChild(row);
    d.appendChild(BOX); load();
  };
})();
</script>
"""
_TESTV_SEC = 'if (sec.id === "Developer copy" && window.dkPanel) dkPanel(d);'
if _TESTV_SEC in WEB_PAGE and "window.testvPanel) testvPanel(d)" not in WEB_PAGE:
    WEB_PAGE = WEB_PAGE.replace(_TESTV_SEC, _TESTV_SEC + '\n    if (sec.id === "Developer copy" && window.testvPanel) testvPanel(d);   // 639zzzzzzzu', 1)
WEB_PAGE = WEB_PAGE.replace("</body>", TESTV_JS + "</body>", 1)


# ---- window (Tkinter): the same buttons under the developer copy ------------------------------------------------------------------
_testv_tk_build_section_base = App._build_section


def _testv_tk_build_section(self, sec, sbody, settings_parent=None):
    _testv_tk_build_section_base(self, sec, sbody, settings_parent)
    if sec != DK_SECTION:
        return
    try:
        _testv_tk_panel(self, sbody)
    except Exception as e:
        log_event("sys", f"Window: test version section: {e}"[:160])


def _testv_tk_panel(app, sbody):
    s0 = testv_state()
    t = s0["t"]
    ttk.Label(sbody, text=t["title"]).pack(anchor="w", pady=(10, 0))
    ttk.Label(sbody, text=t["note"], style="Mut.TLabel", wraplength=330, justify="left").pack(anchor="w")
    lines = ttk.Label(sbody, text="", wraplength=330, justify="left"); lines.pack(anchor="w", pady=(4, 0))
    bf = ttk.Frame(sbody); bf.pack(fill="x", pady=(6, 0))
    out = ttk.Label(sbody, text="", style="Mut.TLabel", wraplength=330, justify="left"); out.pack(anchor="w", pady=(4, 0))
    W = {}

    def act(a, **kw):
        paint(testv_api(dict(kw, action=a)))
        app.root.after(1500, tick)

    def switch():
        try:
            from tkinter import messagebox as _mb
            if _mb.askyesno("MoveEye", testv_state()["t"]["warn"], icon="warning", parent=app.root):
                act("switch", yes=True)
        except Exception:
            pass
    W["start"] = ttk.Button(bf, text=t["start"], command=lambda: act("start"))
    W["stop"] = ttk.Button(bf, text=t["stop"], command=lambda: act("stop"))
    W["switch"] = ttk.Button(sbody, text=t["switch"], command=switch); W["switch"].pack(fill="x", pady=(6, 0))

    def paint(j):
        lines.config(text=("⚠ " + j["why"] + "\n" if j["why"] else "") + "\n".join(j["lines"]) + ("\n↩ " + j["back"] if j["back"] else ""))
        e = j.get("error") or j.get("err")
        out.config(text=("⏳ " + j["busy_text"]) if j["busy"] else ("⚠ " + e) if e else ("✓ " + j["msg"]) if j["msg"] else "")
        W["start"].pack_forget(); W["stop"].pack_forget()
        b = W["stop"] if j["running"] else W["start"]
        b.pack(side="left", expand=True, fill="x")
        st = ["disabled"] if (not j["can"] or j["busy"]) else ["!disabled"]
        W["start"].state(st); W["switch"].state(st)

    def tick():
        try:
            if not lines.winfo_exists():
                return
            j = testv_state()
            paint(j)
            app.root.after(1500 if j["busy"] else 30000, tick)
        except Exception:
            pass
    paint(s0)
    app.root.after(500, tick)


# wraps: App._build_section
App._build_section = _testv_tk_build_section


# ---- the manual: one paragraph after the developer copy (warnings) --------------------------------------------------------------
HELP_TV = {
    "de": '<p id="tv-help"><b>🧪 Testversion (Einstellungen → System & Updates → Entwickler-Kopie, nur Administrator, nur auf dem Pi / Linux):</b> «Testversion starten» baut die Entwickler-Kopie (<code>python3 werkzeuge/bauen.py</code>) und startet sie <b>neben</b> diesem MoveEye: eigener Port (Standard: Port von MoveEye + 10), eine Kopie der Einstellungen in einem eigenen Ordner (<code>~/.config/motionwatch-testversion</code>; Anmeldung wie gewohnt, andere Schlüssel leer), <b>ohne Hardware</b> (keine Servos, kein Licht, kein Ton, keine Tasten), die Kamera ist ein Standbild dieses MoveEye (alle 2 s neu). Push-Nachrichten sind in der Testversion ab Werk aus. Sie endet nach höchstens 4 Stunden (einstellbar) oder mit «Testversion stoppen». <b>⚠ «Auf Testversion wechseln»</b> (mit Rückfrage): die Testversion ist <b>nicht signiert</b> und läuft dann <b>an Stelle</b> dieses MoveEye, mit Kamera und Hardware, auf dem normalen Port, mit eigener Datenkopie (deine echten Daten bleiben unberührt). Dieses MoveEye pausiert ganz – es schützt in dieser Zeit nicht selbst. Ein Wächter im echten MoveEye bringt es <b>von selbst zurück</b>, wenn die Testversion nicht startet, abstürzt oder nicht mehr antwortet, und wenn du nicht innert <b>10 Minuten</b> «✓ Testversion läuft gut» (Balken unten in der Testversion) tippst. Danach läuft sie, bis du zurückwechselst. Zurück jederzeit: «↩ Zurück zu normal» in der Testversion, die Seite des Wächters (Adresse der Testversion daneben, z. B. Port 5010) oder die Taste «Alarm quittieren» 5 s halten. Ein Neustart des Pi startet immer das normale MoveEye. Wechsel und Rückweg stehen im Protokoll und kommen als Push.</p>',
    "en": '<p id="tv-help"><b>🧪 Test version (Settings → System & updates → Developer copy, administrator only, only on the Pi / Linux):</b> «Start test version» builds the developer copy (<code>python3 werkzeuge/bauen.py</code>) and starts it <b>next to</b> this MoveEye: own port (default: port of MoveEye + 10), a copy of the settings in its own folder (<code>~/.config/motionwatch-testversion</code>; login as usual, other keys empty), <b>without hardware</b> (no servos, no light, no sound, no buttons), the camera is a still picture of this MoveEye (new every 2 s). Push messages are off in the test version by default. It ends after at most 4 hours (adjustable) or with «Stop test version». <b>⚠ «Switch to the test version»</b> (asks first): the test version is <b>not signed</b> and then runs <b>in place of</b> this MoveEye, with camera and hardware, on the normal port, with its own copy of the data (your real data stay untouched). This MoveEye pauses completely – it does not protect by itself meanwhile. A watcher in the real MoveEye brings it <b>back by itself</b> if the test version does not start, crashes or stops answering, and if you do not tap «✓ Test version runs well» (bar at the bottom of the test version) within <b>10 minutes</b>. After that it runs until you switch back. Back at any time: «↩ Back to normal» in the test version, the page of the watcher (address of the test version next to it, e.g. port 5010) or hold the button «Acknowledge alarm» for 5 s. A restart of the Pi always starts the normal MoveEye. Switch and way back are in the protocol and come as a push.</p>',
    "fr": '<p id="tv-help"><b>🧪 Version de test (Réglages → Système et mises à jour → Copie de développement, administrateur seulement, seulement sur le Pi / Linux) :</b> «Démarrer la version de test» construit la copie de développement (<code>python3 werkzeuge/bauen.py</code>) et la démarre <b>à côté</b> de ce MoveEye : port propre (par défaut : port de MoveEye + 10), une copie des réglages dans son propre dossier (<code>~/.config/motionwatch-testversion</code> ; connexion comme d’habitude, autres clés vides), <b>sans matériel</b> (pas de servos, pas de lumière, pas de son, pas de boutons), la caméra est une image fixe de ce MoveEye (nouvelle toutes les 2 s). Les notifications sont désactivées par défaut dans la version de test. Elle s’arrête après au plus 4 heures (réglable) ou avec «Arrêter la version de test». <b>⚠ «Passer à la version de test»</b> (avec confirmation) : la version de test n’est <b>pas signée</b> et tourne alors <b>à la place</b> de ce MoveEye, avec caméra et matériel, sur le port normal, avec sa propre copie des données (tes vraies données restent intactes). Ce MoveEye se met entièrement en pause – il ne protège pas lui-même pendant ce temps. Un gardien dans le vrai MoveEye le <b>ramène tout seul</b> si la version de test ne démarre pas, plante ou ne répond plus, et si tu ne touches pas «✓ La version de test fonctionne bien» (barre en bas de la version de test) dans les <b>10 minutes</b>. Ensuite elle tourne jusqu’à ce que tu reviennes. Retour à tout moment : «↩ Retour à la normale» dans la version de test, la page du gardien (adresse de la version de test à côté, p. ex. port 5010) ou maintenir le bouton «Acquitter l’alarme» 5 s. Un redémarrage du Pi démarre toujours le MoveEye normal. Le passage et le retour sont dans le journal et arrivent en notification.</p>',
    "it": '<p id="tv-help"><b>🧪 Versione di prova (Impostazioni → Sistema e aggiornamenti → Copia per sviluppo, solo amministratore, solo sul Pi / Linux):</b> «Avvia versione di prova» costruisce la copia per sviluppo (<code>python3 werkzeuge/bauen.py</code>) e la avvia <b>accanto</b> a questo MoveEye: porta propria (di default: porta di MoveEye + 10), una copia delle impostazioni in una cartella propria (<code>~/.config/motionwatch-testversion</code>; accesso come al solito, altre chiavi vuote), <b>senza hardware</b> (niente servo, luce, suono, tasti), la telecamera è un’immagine fissa di questo MoveEye (nuova ogni 2 s). Le notifiche push sono spente di default nella versione di prova. Termina dopo al massimo 4 ore (regolabile) o con «Ferma versione di prova». <b>⚠ «Passa alla versione di prova»</b> (con conferma): la versione di prova <b>non è firmata</b> e gira allora <b>al posto</b> di questo MoveEye, con telecamera e hardware, sulla porta normale, con una propria copia dei dati (i tuoi dati veri restano intatti). Questo MoveEye si mette completamente in pausa – nel frattempo non protegge da sé. Un guardiano nel vero MoveEye lo <b>riporta da solo</b> se la versione di prova non parte, si blocca o non risponde più, e se non tocchi «✓ La versione di prova funziona bene» (barra in basso nella versione di prova) entro <b>10 minuti</b>. Dopo gira finché torni indietro. Ritorno in ogni momento: «↩ Torna alla normalità» nella versione di prova, la pagina del guardiano (indirizzo della versione di prova accanto, p. es. porta 5010) o tenere premuto il tasto «Conferma allarme» 5 s. Un riavvio del Pi avvia sempre il MoveEye normale. Passaggio e ritorno sono nel protocollo e arrivano come push.</p>',
    "rm": '<p id="tv-help"><b>🧪 Versiun da test (Parameters → Sistem ed actualisaziuns → Copia da svilup, mo administratur, mo sin il Pi / Linux):</b> «Aviar la versiun da test» construescha la copia da svilup (<code>python3 werkzeuge/bauen.py</code>) e l’avia <b>sper</b> quest MoveEye: atgna porta (standard: porta da MoveEye + 10), ina copia dals parameters en in agen ordinatur (<code>~/.config/motionwatch-testversion</code>; s’annunziar sco usità, autras clavs vidas), <b>senza hardware</b> (nagins servos, nagina glisch, nagin tun, naginas tastas), la camera è in maletg fix da quest MoveEye (nov mintga 2 s). Ils avis push èn deactivads da standard en la versiun da test. Ella finescha suenter maximalmain 4 uras (reglabel) u cun «Fermar la versiun da test». <b>⚠ «Midar a la versiun da test»</b> (cun dumonda): la versiun da test <b>n’è betg signada</b> e va lura <b>en il lieu</b> da quest MoveEye, cun camera e hardware, sin la porta normala, cun in’atgna copia da las datas (tias datas veras restan intactas). Quest MoveEye fa ina pausa cumpletta – el na protegia betg sez durant quel temp. In guardian en il MoveEye ver al <b>maina enavos da sasez</b>, sche la versiun da test na s’avia betg, crascha u na respunda betg pli, e sche ti na tutgas betg «✓ La versiun da test funcziuna bain» (trav giudim en la versiun da test) entaifer <b>10 minutas</b>. Suenter va ella, fin che ti midas enavos. Enavos da tut temp: «↩ Enavos al normal» en la versiun da test, la pagina dal guardian (adressa da la versiun da test sper quai, p. ex. porta 5010) u tegnair la tasta «Quittar l’alarm» 5 s. In reaviar dal Pi avia adina il MoveEye normal. Midada e return èn en il protocol e vegnan sco push.</p>',
}


def _help_tv(doc, lang):
    i = doc.find('id="dk-help"')
    if i < 0 or 'id="tv-help"' in doc:
        return doc
    j = doc.find("</p>", i)
    return doc[:j + 4] + HELP_TV[lang] + doc[j + 4:] if j >= 0 else doc


_hp_en_tv = HELP_PAGE.find('<div lang="en">')
if _hp_en_tv > 0:
    HELP_PAGE = _help_tv(HELP_PAGE[:_hp_en_tv], "de") + _help_tv(HELP_PAGE[_hp_en_tv:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_tv(HELP_X[_L], _L)


# ---- texts (de / fr / it / rm; the key is the English text) ---------------------------------------------------------------------
_HX_TV = {
    "🧪 Test version": ("🧪 Testversion", "🧪 Version de test", "🧪 Versione di prova", "🧪 Versiun da test"),
    "🧪 Start test version": ("🧪 Testversion starten", "🧪 Démarrer la version de test", "🧪 Avvia versione di prova", "🧪 Aviar la versiun da test"),
    "⏹ Stop test version": ("⏹ Testversion stoppen", "⏹ Arrêter la version de test", "⏹ Ferma versione di prova", "⏹ Fermar la versiun da test"),
    "🔀 Switch to the test version": ("🔀 Auf Testversion wechseln", "🔀 Passer à la version de test", "🔀 Passa alla versione di prova", "🔀 Midar a la versiun da test"),
    "Open the test version": ("Testversion öffnen", "Ouvrir la version de test", "Apri la versione di prova", "Avrir la versiun da test"),
    "Port (0 = port of MoveEye + 10)": ("Port (0 = Port von MoveEye + 10)", "Port (0 = port de MoveEye + 10)", "Porta (0 = porta di MoveEye + 10)", "Porta (0 = porta da MoveEye + 10)"),
    "At most hours": ("Höchstens Stunden", "Heures au plus", "Ore al massimo", "Maximalmain uras"),
    "Push messages in the test version": ("Push-Nachrichten in der Testversion", "Notifications dans la version de test", "Notifiche push nella versione di prova", "Avis push en la versiun da test"),
    "Save": ("Speichern", "Enregistrer", "Salva", "Memorisar"),
    "Saved.": ("Gespeichert.", "Enregistré.", "Salvato.", "Memorisà."),
    "Builds the developer copy and starts it next to this MoveEye: own port, a copy of the settings, no hardware, the camera is a still picture of this MoveEye. Never signed - only for trying out.": (
        "Baut die Entwickler-Kopie und startet sie neben diesem MoveEye: eigener Port, eine Kopie der Einstellungen, keine Hardware, die Kamera ist ein Standbild dieses MoveEye. Nie signiert – nur zum Ausprobieren.",
        "Construit la copie de développement et la démarre à côté de ce MoveEye : port propre, une copie des réglages, pas de matériel, la caméra est une image fixe de ce MoveEye. Jamais signée – seulement pour essayer.",
        "Costruisce la copia per sviluppo e la avvia accanto a questo MoveEye: porta propria, una copia delle impostazioni, niente hardware, la telecamera è un’immagine fissa di questo MoveEye. Mai firmata – solo per provare.",
        "Construescha la copia da svilup e l’avia sper quest MoveEye: atgna porta, ina copia dals parameters, nagin hardware, la camera è in maletg fix da quest MoveEye. Mai signada – mo per empruvar."),
    "WARNING: the test version is NOT signed and runs in place of this MoveEye, with camera and hardware. This MoveEye pauses completely (no protection of its own). It comes back by itself if the test version does not start, crashes, does not answer, or if you do not tap «Test version runs well» within 10 minutes. Back at any time: «Back to normal» in the test version, the page of the watcher (port of the test version) or hold «Acknowledge alarm» 5 s. Switch now?": (
        "WARNUNG: Die Testversion ist NICHT signiert und läuft an Stelle dieses MoveEye, mit Kamera und Hardware. Dieses MoveEye pausiert ganz (kein eigener Schutz). Es kommt von selbst zurück, wenn die Testversion nicht startet, abstürzt, nicht antwortet oder wenn du nicht innert 10 Minuten «Testversion läuft gut» tippst. Zurück jederzeit: «Zurück zu normal» in der Testversion, die Seite des Wächters (Port der Testversion) oder «Alarm quittieren» 5 s halten. Jetzt wechseln?",
        "ATTENTION : la version de test n’est PAS signée et tourne à la place de ce MoveEye, avec caméra et matériel. Ce MoveEye se met entièrement en pause (pas de protection propre). Il revient tout seul si la version de test ne démarre pas, plante, ne répond pas, ou si tu ne touches pas «La version de test fonctionne bien» dans les 10 minutes. Retour à tout moment : «Retour à la normale» dans la version de test, la page du gardien (port de la version de test) ou maintenir «Acquitter l’alarme» 5 s. Passer maintenant ?",
        "ATTENZIONE: la versione di prova NON è firmata e gira al posto di questo MoveEye, con telecamera e hardware. Questo MoveEye si mette completamente in pausa (nessuna protezione propria). Torna da solo se la versione di prova non parte, si blocca, non risponde o se non tocchi «La versione di prova funziona bene» entro 10 minuti. Ritorno in ogni momento: «Torna alla normalità» nella versione di prova, la pagina del guardiano (porta della versione di prova) o tenere «Conferma allarme» 5 s. Passare ora?",
        "ATTENZIUN: la versiun da test N’È BETG signada e va en il lieu da quest MoveEye, cun camera e hardware. Quest MoveEye fa ina pausa cumpletta (nagina atgna protecziun). El turna da sasez, sche la versiun da test na s’avia betg, crascha, na respunda betg u sche ti na tutgas betg «La versiun da test funcziuna bain» entaifer 10 minutas. Enavos da tut temp: «Enavos al normal» en la versiun da test, la pagina dal guardian (porta da la versiun da test) u tegnair «Quittar l’alarm» 5 s. Midar ussa?"),
    "The test version runs on port {port} until {until}.": ("Die Testversion läuft auf Port {port} bis {until}.", "La version de test tourne sur le port {port} jusqu’à {until}.",
        "La versione di prova gira sulla porta {port} fino alle {until}.", "La versiun da test va sin la porta {port} fin las {until}."),
    "The test version is not running.": ("Die Testversion läuft nicht.", "La version de test ne tourne pas.", "La versione di prova non è in esecuzione.", "La versiun da test na va betg."),
    "The test version is stopped.": ("Die Testversion ist gestoppt.", "La version de test est arrêtée.", "La versione di prova è fermata.", "La versiun da test è fermada."),
    "The time of the test version is up - stopped.": ("Die Zeit der Testversion ist um – gestoppt.", "Le temps de la version de test est écoulé – arrêtée.",
        "Il tempo della versione di prova è scaduto – fermata.", "Il temp da la versiun da test è passà – fermada."),
    "The test version has ended (code {rc}).": ("Die Testversion hat sich beendet (Code {rc}).", "La version de test s’est terminée (code {rc}).",
        "La versione di prova è terminata (codice {rc}).", "La versiun da test è terminada (code {rc})."),
    "The test version is already running or starting.": ("Die Testversion läuft schon oder startet gerade.", "La version de test tourne déjà ou démarre.",
        "La versione di prova è già in esecuzione o si sta avviando.", "La versiun da test va gia u s’avia gist."),
    "The test version could not be started.": ("Die Testversion konnte nicht gestartet werden.", "La version de test n’a pas pu être démarrée.",
        "Non è stato possibile avviare la versione di prova.", "Betg pussaivel dad aviar la versiun da test."),
    "Port {port} is in use - choose another port for the test version.": ("Port {port} ist belegt – einen anderen Port für die Testversion wählen.",
        "Le port {port} est occupé – choisis un autre port pour la version de test.", "La porta {port} è occupata – scegli un’altra porta per la versione di prova.",
        "La porta {port} è occupada – tscherner in’autra porta per la versiun da test."),
    "Building the copy failed - see bauen.txt in the folder of the test version.": ("Bauen der Kopie fehlgeschlagen – siehe bauen.txt im Ordner der Testversion.",
        "La construction de la copie a échoué – voir bauen.txt dans le dossier de la version de test.",
        "La costruzione della copia non è riuscita – vedi bauen.txt nella cartella della versione di prova.",
        "Construir la copia n’è betg reussì – guarda bauen.txt en l’ordinatur da la versiun da test."),
    "The copy has no version number (quelle/010_grundlagen.py).": ("Die Kopie hat keine Versionsnummer (quelle/010_grundlagen.py).", "La copie n’a pas de numéro de version (quelle/010_grundlagen.py).",
        "La copia non ha un numero di versione (quelle/010_grundlagen.py).", "La copia n’ha nagin numer da versiun (quelle/010_grundlagen.py)."),
    "The copy does not know the test version yet - «Refresh copy» first.": ("Die Kopie kennt die Testversion noch nicht – zuerst «Kopie auffrischen».",
        "La copie ne connaît pas encore la version de test – d’abord «Actualiser la copie».", "La copia non conosce ancora la versione di prova – prima «Aggiorna copia».",
        "La copia na enconuscha anc betg la versiun da test – l’emprim «Actualisar la copia»."),
    "Please confirm the warning first.": ("Bitte zuerst die Warnung bestätigen.", "Confirme d’abord l’avertissement.", "Conferma prima l’avviso.", "Per plaschair l’emprim confermar l’avertiment."),
    "building the copy … (a few minutes)": ("baue die Kopie … (einige Minuten)", "construction de la copie … (quelques minutes)", "costruisco la copia … (alcuni minuti)", "construesch la copia … (intginas minutas)"),
    "starting the test version …": ("starte die Testversion …", "démarrage de la version de test …", "avvio la versione di prova …", "avi la versiun da test …"),
    "switching to the test version …": ("wechsle auf die Testversion …", "passage à la version de test …", "passo alla versione di prova …", "mid a la versiun da test …"),
    "The test version ended by itself (code {rc}) - back to normal.": ("Die Testversion hat sich beendet (Code {rc}) – zurück zu normal.",
        "La version de test s’est arrêtée (code {rc}) – retour à la normale.", "La versione di prova si è chiusa (codice {rc}) – ritorno alla normalità.",
        "La versiun da test è terminada (code {rc}) – enavos al normal."),
    "The test version did not start (no answer within {s} s) - back to normal.": ("Die Testversion ist nicht gestartet (keine Antwort innert {s} s) – zurück zu normal.",
        "La version de test n’a pas démarré (pas de réponse en {s} s) – retour à la normale.", "La versione di prova non è partita (nessuna risposta entro {s} s) – ritorno alla normalità.",
        "La versiun da test n’è betg s’aviada (nagina resposta entaifer {s} s) – enavos al normal."),
    "The test version did not answer any more - back to normal.": ("Die Testversion hat nicht mehr geantwortet – zurück zu normal.", "La version de test ne répondait plus – retour à la normale.",
        "La versione di prova non rispondeva più – ritorno alla normalità.", "La versiun da test na respundeva betg pli – enavos al normal."),
    "Nobody confirmed «Test version runs well» within {m} min - back to normal.": ("Niemand hat innert {m} Min. «Testversion läuft gut» bestätigt – zurück zu normal.",
        "Personne n’a confirmé «La version de test fonctionne bien» en {m} min – retour à la normale.",
        "Nessuno ha confermato «La versione di prova funziona bene» entro {m} min – ritorno alla normalità.",
        "Nagin n’ha confermà «La versiun da test funcziuna bain» entaifer {m} min – enavos al normal."),
    "«Back to normal» in the test version - back to normal.": ("«Zurück zu normal» in der Testversion – zurück zu normal.", "«Retour à la normale» dans la version de test – retour à la normale.",
        "«Torna alla normalità» nella versione di prova – ritorno alla normalità.", "«Enavos al normal» en la versiun da test – enavos al normal."),
    "«Back to normal» on the page of the watcher - back to normal.": ("«Zurück zu normal» auf der Seite des Wächters – zurück zu normal.",
        "«Retour à la normale» sur la page du gardien – retour à la normale.", "«Torna alla normalità» sulla pagina del guardiano – ritorno alla normalità.",
        "«Enavos al normal» sin la pagina dal guardian – enavos al normal."),
    "The button «Acknowledge alarm» was held for 5 s - back to normal.": ("Die Taste «Alarm quittieren» wurde 5 s gehalten – zurück zu normal.",
        "Le bouton «Acquitter l’alarme» a été maintenu 5 s – retour à la normale.", "Il tasto «Conferma allarme» è stato tenuto 5 s – ritorno alla normalità.",
        "La tasta «Quittar l’alarm» è vegnida tegnida 5 s – enavos al normal."),
    "MoveEye was stopped while the test version ran.": ("MoveEye wurde gestoppt, während die Testversion lief.", "MoveEye a été arrêté pendant que la version de test tournait.",
        "MoveEye è stato fermato mentre girava la versione di prova.", "MoveEye è vegnì fermà durant che la versiun da test gieva."),
    "MoveEye or the Pi was restarted while the test version ran - normal again.": ("MoveEye oder der Pi wurde neu gestartet, während die Testversion lief – wieder normal.",
        "MoveEye ou le Pi a redémarré pendant que la version de test tournait – de nouveau normal.",
        "MoveEye o il Pi è stato riavviato mentre girava la versione di prova – di nuovo normale.",
        "MoveEye u il Pi è vegnì reavià durant che la versiun da test gieva – puspè normal."),
    "The watcher had a problem - back to normal to be safe.": ("Der Wächter hatte ein Problem – sicherheitshalber zurück zu normal.",
        "Le gardien a eu un problème – retour à la normale par sécurité.", "Il guardiano ha avuto un problema – per sicurezza ritorno alla normalità.",
        "Il guardian ha gì in problem – per segirezza enavos al normal."),
    "MoveEye: switched to the TEST VERSION (not signed). Confirm «Test version runs well» within 10 min, else it goes back by itself. Back: page of the test version, port {wport}, or hold «Acknowledge alarm» 5 s.": (
        "MoveEye: auf die TESTVERSION gewechselt (nicht signiert). «Testversion läuft gut» innert 10 Min. bestätigen, sonst geht es von selbst zurück. Zurück: Seite der Testversion, Port {wport}, oder «Alarm quittieren» 5 s halten.",
        "MoveEye : passé à la VERSION DE TEST (non signée). Confirme «La version de test fonctionne bien» en 10 min, sinon retour automatique. Retour : page de la version de test, port {wport}, ou maintenir «Acquitter l’alarme» 5 s.",
        "MoveEye: passato alla VERSIONE DI PROVA (non firmata). Conferma «La versione di prova funziona bene» entro 10 min, altrimenti torna da solo. Ritorno: pagina della versione di prova, porta {wport}, o tenere «Conferma allarme» 5 s.",
        "MoveEye: midà a la VERSIUN DA TEST (betg signada). Confermar «La versiun da test funcziuna bain» entaifer 10 min, uschiglio turna ella da sasez. Enavos: pagina da la versiun da test, porta {wport}, u tegnair «Quittar l’alarm» 5 s."),
    "Test version is running": ("Testversion läuft", "La version de test tourne", "La versione di prova è in esecuzione", "La versiun da test va"),
    "Confirmed - it runs until «Back to normal».": ("Bestätigt – sie läuft bis «Zurück zu normal».", "Confirmée – elle tourne jusqu’à «Retour à la normale».",
        "Confermata – gira fino a «Torna alla normalità».", "Confermada – ella va fin «Enavos al normal»."),
    "Not confirmed yet - back by itself at {t}.": ("Noch nicht bestätigt – um {t} von selbst zurück.", "Pas encore confirmée – retour automatique à {t}.",
        "Non ancora confermata – ritorno automatico alle {t}.", "Anc betg confermada – a las {t} enavos da sasez."),
    "To the test version": ("Zur Testversion", "Vers la version de test", "Alla versione di prova", "Tar la versiun da test"),
    "Back to normal": ("Zurück zu normal", "Retour à la normale", "Torna alla normalità", "Enavos al normal"),
    "Back to normal …": ("Zurück zu normal …", "Retour à la normale …", "Ritorno alla normalità …", "Enavos al normal …"),
    "This page belongs to the real MoveEye (the watcher). It works even when the test version hangs.": ("Diese Seite gehört zum echten MoveEye (Wächter). Sie geht auch, wenn die Testversion hängt.",
        "Cette page appartient au vrai MoveEye (le gardien). Elle marche même si la version de test est bloquée.",
        "Questa pagina appartiene al vero MoveEye (il guardiano). Funziona anche se la versione di prova è bloccata.",
        "Questa pagina tutga tar il MoveEye ver (il guardian). Ella funcziuna era, sche la versiun da test è bloccada."),
    "TEST VERSION in place of MoveEye (not signed, own data).": ("TESTVERSION an Stelle von MoveEye (nicht signiert, eigene Daten).", "VERSION DE TEST à la place de MoveEye (non signée, données propres).",
        "VERSIONE DI PROVA al posto di MoveEye (non firmata, dati propri).", "VERSIUN DA TEST en il lieu da MoveEye (betg signada, atgnas datas)."),
    "Confirmed.": ("Bestätigt.", "Confirmée.", "Confermata.", "Confermà."),
    "Confirm «Test version runs well» until {t}, else back by itself.": ("«Testversion läuft gut» bis {t} bestätigen, sonst von selbst zurück.",
        "Confirme «La version de test fonctionne bien» avant {t}, sinon retour automatique.", "Conferma «La versione di prova funziona bene» entro le {t}, altrimenti ritorno automatico.",
        "Confermar «La versiun da test funcziuna bain» fin las {t}, uschiglio enavos da sasez."),
    "TEST VERSION next to MoveEye (not signed, own data, no hardware, still picture).": ("TESTVERSION neben MoveEye (nicht signiert, eigene Daten, keine Hardware, Standbild).",
        "VERSION DE TEST à côté de MoveEye (non signée, données propres, sans matériel, image fixe).",
        "VERSIONE DI PROVA accanto a MoveEye (non firmata, dati propri, senza hardware, immagine fissa).",
        "VERSIUN DA TEST sper MoveEye (betg signada, atgnas datas, nagin hardware, maletg fix)."),
    "Ends at {t}.": ("Endet um {t}.", "Se termine à {t}.", "Termina alle {t}.", "Finescha a las {t}."),
    "✓ Test version runs well": ("✓ Testversion läuft gut", "✓ La version de test fonctionne bien", "✓ La versione di prova funziona bene", "✓ La versiun da test funcziuna bain"),
    "↩ Back to normal": ("↩ Zurück zu normal", "↩ Retour à la normale", "↩ Torna alla normalità", "↩ Enavos al normal"),
    "⏹ End test version": ("⏹ Testversion beenden", "⏹ Terminer la version de test", "⏹ Chiudi versione di prova", "⏹ Terminar la versiun da test"),
    "Back to the normal MoveEye now?": ("Jetzt zurück zum normalen MoveEye?", "Revenir maintenant au MoveEye normal ?", "Tornare ora al MoveEye normale?", "Ussa enavos al MoveEye normal?"),
    "Not in the test version": ("Nicht in der Testversion", "Pas dans la version de test", "Non nella versione di prova", "Betg en la versiun da test"),
    "Still picture of MoveEye": ("Standbild von MoveEye", "Image fixe de MoveEye", "Immagine fissa di MoveEye", "Maletg fix da MoveEye"),
    "no thermal camera in the test version": ("keine Wärmebildkamera in der Testversion", "pas de caméra thermique dans la version de test",
        "nessuna termocamera nella versione di prova", "nagina camera termica en la versiun da test"),
}
hx_register(_HX_TV)


def testv_selftest():
    assert all(DE.get(k) and all(TRX[L].get(k) for L in ("fr", "it", "rm")) for k in _HX_TV), "texts in 5 languages"
    assert not any("ß" in v[0] for v in _HX_TV.values()), "Swiss German: no ß"
    for r in ("view", "family", "kid", "custom"):
        assert not role_allows(r, "/api/testversion", "POST", {}) and not role_allows(r, "/api/testversion", "GET", {}), "only the administrator"
        assert not role_allows(r, "/api/testv_child", "POST", {}), "child actions: only the administrator"
    assert "/api/testversion" in APPKEY_DENY_PATHS and "/api/testversion" in LOCK_DENY_PATHS and "testv_port" in USER_SETTINGS_DENY
    assert "window.testvPanel) testvPanel(d)" in WEB_PAGE and "window.testvPanel = " in WEB_PAGE
    assert HELP_PAGE.count('id="tv-help"') == 2, "manual de + en"
    assert all(k in TESTV_REASONS for k in ("crash", "nostart", "noanswer", "noconfirm", "back_test", "back_watch", "back_button", "reboot", "error"))
    c = testv_clean_cfg({"update_token": "x", "devcopy_gh_token": "y", "web_pw_hash": "pbkdf2$1$a$b", "users": [{"name": "a"}], "testv_key": "k",
                      "telegram_token": "t", "notify_url": "n", "trusted": [{"h": "1"}], "web_password": "", "lang": "de"}, False)
    assert not c["update_token"] and not c["devcopy_gh_token"] and not c["testv_key"] and not c["telegram_token"]
    assert c["web_pw_hash"] and c["users"] and c["trusted"] and c["notify_url"] == "n" and c["lang"] == "de", "login stays"
    assert testv_clean_cfg({"telegram_token": "t"}, True)["telegram_token"] == "t", "push wanted: its key stays"
    assert pw_check("abc123", testv_clean_cfg({"web_password": "abc123", "web_pw_hash": ""}, False)["web_pw_hash"])
    f = testv_fixed("side", "/tmp/x", False)
    assert f["update_mode"] == "off" and f["notify_on"] is False and f["record_dir"] == "/tmp/x/recordings" and f.get("btn_on") is False
    assert testv_fixed("switch", "/tmp/x", True, "26")["btn_gpio_ack"] == "" and "btn_on" not in testv_fixed("switch", "/tmp/x", True)
    for a, m, bad in ((["sudo", "systemctl", "stop", "x"], "switch", True), (["systemctl", "is-active", "motionwatch"], "switch", False),
                      (["systemctl", "--user", "restart", "x"], "switch", True), (["aplay", "x.wav"], "side", True), (["aplay", "x.wav"], "switch", False),
                      (["nice", "-n", "10", "ffmpeg", "-i", "a.mp4", "b.mp4"], "side", False), (["ffmpeg", "-f", "alsa", "-i", "hw:1"], "side", True),
                      (["rpicam-still", "-o", "x"], "side", True), ("apt-get install x", "switch", True), (["git", "status"], "side", False),
                      (["shutdown", "-h", "now"], "side", True), (["shutdown", "-h", "now"], "switch", False)):
        assert bool(testv_prog_blocked(a, m)) == bad, (a, m)
    assert not testv_prog_blocked(["sudo", "x"], "") and testv_path_blocked("/dev/i2c-1") and testv_path_blocked("/dev/gpiochip4")
    assert not testv_path_blocked("/dev/null") and not testv_path_blocked("/sys/class/thermal/x") and testv_path_blocked("/sys/class/leds/x/brightness", True)
    assert TESTV_PROTO >= 1 and not TESTV_ENV, "the self-test runs as the real MoveEye"
    return "only the administrator, secrets emptied, login kept, fixed settings, locks for programs / devices, texts, manual"


SELFTEST_EXTRA.append(("Test version next to MoveEye / switch with watcher (639zzzzzzzu)", testv_selftest))

# ---- the start of a process: test version (locks) or watcher (never returns) ------------------------------------------------------
if TESTV_ENV and __name__ == "__main__":
    testv_guards()
    threading.Thread(target=_testv_child_loop, daemon=True, name="testv-child").start()
if os.environ.get("MW_TESTV_WATCH") and __name__ == "__main__" and not TESTV_ENV:
    testv_watch_main(os.environ["MW_TESTV_WATCH"])
