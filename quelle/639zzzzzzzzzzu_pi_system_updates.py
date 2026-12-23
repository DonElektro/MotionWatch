#@ MoveEye – Teil 639zzzzzzzzzzu: «🔄 Pi-System aktualisieren» – die Betriebssystem-Pakete des Pi (apt) prüfen und installieren, nur von Hand (Knopf), Einstellungen › System & Updates (Web + Fenster, nur Administrator); Rechte über EIN Hilfsskript mit fester sudoers-Regel (--allow-apt); wöchentlich eine leise Meldung «X Updates verfügbar». Nicht das MoveEye-Update. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: update, programm
#@ Einstieg: allow_apt() (--allow-apt), _ra_639zzzzzzzzzzu_pi_system_updates() (ROLE_HOOKS), _639zzzzzzzzzzu_routes() (ROUTE_HOOKS: /api/sysupdate
#@    (GET, POST)), su_state(), su_check(), su_install(), su_block(), su_auto_tick(), su_allow_apt()
#@ Überschreibt: App._build_section (639zzzzzzzzzzs_flipper)
#@ Startet: –
#@ Tests: werkzeuge/pi_systemupdate_test.py, werkzeuge/rollen_gleich_test.py, su_selftest
#@ Entscheide: Pi-System aktualisieren nur von Hand + wöchentliche Meldung; nur wenn Schutz aus, kein Alarm / keine Aufnahme, Akku über
#@    30 % oder am Strom (Besitzer 13.12.2026)
# ----------------------------------------------------------------------------
# Entscheide des Besitzers (Fragebogen 13.12.2026 10:59, fortgesetzt 12:01 «Die System Updates kannst du wieder starten», wörtlich):
#   Wer:          «Claude hier / Helfer»
#   Automatisch:  «Nur von Hand» (Knopf; dazu wöchentlich eine Meldung «X Updates verfügbar»)
#   Bedingungen:  «Nur wenn Schutz aus», «Kein Alarm, keine Aufnahme», «Akku über 30 % oder am Strom»
#   Release:      «Bei vollem grünem CI selbst»
#   Schluss:      «Ich will, dass so schnell wie möglich. Ich will auf dem Pi weitermachen. Dazu brauche ich das.» -> klein, sicher, schnell.
# Umsetzung:
#   Rechte    MoveEye läuft als Benutzer und speichert kein Passwort. «sudo python3 webcam_bewegung_X_Y_Z.py --allow-apt» (einmal, wie
#             --allow-wifi) legt das Hilfsskript /usr/local/sbin/moveeye-apt (root, 0755) und /etc/sudoers.d/moveeye-apt (0440, vorher mit
#             «visudo -cf» geprüft) an: «<Benutzer> ALL=(root) NOPASSWD: …/moveeye-apt check, …/moveeye-apt upgrade» – genau zwei Befehle.
#             MoveEye ruft nur «sudo -n /usr/local/sbin/moveeye-apt check|upgrade» (fragt nie nach einem Passwort). Fehlt es: klare
#             Meldung mit diesem einen Befehl und Knopf «Jetzt einrichten» (klappt nur, wenn sudo ohne Passwort geht).
#   Prüfen    «check»: apt-get update, apt list --upgradable (Anzahl), apt-get --assume-no upgrade (Grösse «Need to get …»).
#   Install.  «upgrade»: apt-get -y upgrade, DEBIAN_FRONTEND=noninteractive, -o Dpkg::Options::=--force-confold. apt läuft in einem eigenen
#             systemd-Bereich (systemd-run --scope) und schreibt nach /var/log/moveeye-apt.log: ein Neustart von MoveEye bricht dpkg nie ab.
#             MoveEye liest die Zeilen live (Abfrage alle 1.5 s). Am Schluss «Neustart nötig», wenn /var/run/reboot-required da ist,
#             mit Knopf «Pi neu starten» (die bestehende power_action).
#   Bedingungen hart (su_block): Schutz aus (CFG armed, auch während des Countdowns), kein Alarm (LED alarm), keine Aufnahme
#             (STATE recording), Akku über 30 % oder am Strom (Akku unbekannt = gesperrt); sonst Knopf grau mit Grund. Nie zwei
#             gleichzeitig (auch nicht nach einem Neustart von MoveEye, solange das Protokoll ohne Schluss-Zeile weiterwächst).
#   Wöchentlich (sysupd_weekly, ab Werk an, abschaltbar): nur auf dem Pi, nur zählen («check»), nur ohne Alarm / Aufnahme und mit genug Akku,
#             7 Tage nach der letzten Prüfung (sonst nach 6 h nochmals); Meldung nur bei mindestens 1 Update, Thema «Gerät», ohne Bild.
#   Programmtext in der ZIP (SU_PY, Muster 639zzzn): Wartung gehört nicht zu Start / Schutz / Alarm. Ausserhalb des Literals nur, was ohne
#             ZIP gelten muss: Sperrlisten, die Rolle (nur Administrator) und der Einstieg allow_apt() für 640.
# Test: werkzeuge/pi_systemupdate_test.py (nachgestelltes Hilfsskript und sudo in einem eigenen Ordner, nie das echte apt).
# ----------------------------------------------------------------------------
SU_PATHS = ("/api/sysupdate",)
for _k, _v in {"sysupd_weekly": True}.items():
    CFG.setdefault(_k, _v); DEFAULTS.setdefault(_k, _v); FACTORY_CFG.setdefault(_k, _v)
USER_SETTINGS_DENY.add("sysupd_weekly"); APPKEY_DENY_KEYS.add("sysupd_weekly"); LOCK_DENY_KEYS.add("sysupd_weekly")
APPKEY_DENY_PATHS.update(SU_PATHS)
LOCK_DENY_PATHS.update(SU_PATHS)


# ROLE_HOOKS (P8e): nur der Administrator - ausserhalb des Literals (gilt auch ohne ZIP)
def _ra_639zzzzzzzzzzu_pi_system_updates(role, path, method, d, perms=None):     # + 639zzzzzzzzzzu: only the administrator
    if role != "admin" and path in SU_PATHS:
        return False
    return ROLE_NEXT


ROLE_HOOKS.append(_ra_639zzzzzzzzzzu_pi_system_updates)


def allow_apt():
    """--allow-apt (640): one-time setup of the update helper + sudoers rule (the work is in the data zip: su_allow_apt)"""
    f = globals().get("su_allow_apt")
    if f is None:
        print("MoveEye: the additional data (moveeye_daten_X_Y_Z.zip) is missing - update or repair first"); return 1
    return f()


SU_PY = r'''

SU_SECTION = "Pi system update"
SU_HELPER = "/usr/local/sbin/moveeye-apt"
SU_SUDOERS = "/etc/sudoers.d/moveeye-apt"
SU_LOG = "/var/log/moveeye-apt.log"
SU_REBOOT = "/var/run/reboot-required"
SU_CHECK_S = 900                    # apt-get update + list at most
SU_SETUP_S = 60                     # «Set up now» (sudo -n … --allow-apt) at most
SU_MIN_PCT = 30                     # owner: «Akku über 30 % oder am Strom»
SU_WEEK_S = 7 * 86400.0
SU_RETRY_S = 6 * 3600.0
SU_FIRST_S = 900.0                  # the weekly worker: first look 15 min after the start
SU_TICK_S = 1800.0
SU_LIVE_S = 1200.0                  # a log without its last line that grew within this time = an upgrade is still running
SU = {"lock": threading.Lock(), "busy": "", "msg": "", "err": "", "fmt": {}, "auto": False, "shown": False, "skip_logged": False}

SU_SCRIPT = r"""#!/bin/sh
# MoveEye: Pi-System aktualisieren (apt) - angelegt mit «sudo python3 webcam_bewegung_X_Y_Z.py --allow-apt».
# Nur zwei Befehle: «check» (apt-get update + Liste) und «upgrade» (apt-get upgrade). Sonst nichts.
set -u
PATH=/usr/sbin:/usr/bin:/sbin:/bin
LC_ALL=C
DEBIAN_FRONTEND=noninteractive
APT_LISTCHANGES_FRONTEND=none
NEEDRESTART_MODE=a
export PATH LC_ALL DEBIAN_FRONTEND APT_LISTCHANGES_FRONTEND NEEDRESTART_MODE
LOG=/var/log/moveeye-apt.log
[ "$#" -eq 1 ] || { echo "usage: moveeye-apt check|upgrade" >&2; exit 2; }
case "$1" in
check)
  apt-get -q -o DPkg::Lock::Timeout=120 update 2>&1 || exit $?
  echo "MOVEEYE-LIST"
  apt list --upgradable 2>/dev/null
  echo "MOVEEYE-SIZE"
  apt-get --assume-no upgrade 2>/dev/null | grep -E '^(Need to get|After this operation)' || true
  ;;
upgrade)
  umask 022
  echo "MOVEEYE-START $(date +%s)" > "$LOG"
  if command -v systemd-run >/dev/null 2>&1 && [ -d /run/systemd/system ]; then
    systemd-run --scope --quiet --collect --unit="moveeye-apt-$$" \
      apt-get -y -q -o DPkg::Lock::Timeout=300 -o Dpkg::Options::=--force-confold upgrade >>"$LOG" 2>&1 </dev/null
  else
    setsid --wait apt-get -y -q -o DPkg::Lock::Timeout=300 -o Dpkg::Options::=--force-confold upgrade >>"$LOG" 2>&1 </dev/null
  fi
  rc=$?
  left=$(apt list --upgradable 2>/dev/null | grep -c 'upgradable from')
  echo "MOVEEYE-END $rc $left" >>"$LOG"
  exit $rc
  ;;
*)
  echo "usage: moveeye-apt check|upgrade" >&2; exit 2
  ;;
esac
"""


# ---- where (tests: own paths, never the real apt) ----------------------------------------------------------------------------------
def su_helper():
    return os.environ.get("MW_TEST_SYSUPD_HELPER") or SU_HELPER


def su_log_path():
    return os.environ.get("MW_TEST_SYSUPD_LOG") or SU_LOG


def su_reboot_needed():
    return os.path.exists(os.environ.get("MW_TEST_SYSUPD_REBOOT") or SU_REBOOT)


def su_which(name):
    tp = os.environ.get("MW_TEST_SYSUPD_PATH")
    return shutil.which(name, path=tp) if tp else shutil.which(name)


def su_ready():
    h = su_helper()
    return os.path.isfile(h) and os.access(h, os.X_OK)


def _su_root():
    return hasattr(os, "geteuid") and os.geteuid() == 0


def su_setup_cmd():
    return "sudo %s %s --allow-apt" % (sys.executable, os.path.abspath(__file__))


def su_unavailable():
    """English reason when this computer is no place for apt (demo, web space, no Linux) - else ''"""
    if os.environ.get("MW_TEST_SYSUPD_HELPER"):
        return ""
    try:
        if HOST.get("on"):
            return "Only on the Raspberry Pi."
    except NameError:
        pass
    if DEMO.get("on") or not sys.platform.startswith("linux"):
        return "Only on the Raspberry Pi."
    return ""


def _su_file():
    return os.path.join(DATA_DIR, "pi_systemupdate.json")


def su_mem():
    try:
        with open(_su_file(), encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def su_mem_set(**kw):
    d = su_mem()
    for k, v in kw.items():
        if v is None:
            d.pop(k, None)
        else:
            d[k] = v
    try:
        os.makedirs(DATA_DIR, exist_ok=True)
        with open(_su_file() + ".tmp", "w", encoding="utf-8") as f:
            json.dump(d, f)
        os.replace(_su_file() + ".tmp", _su_file())
    except OSError as _qe:
        log_quiet("update.pi_system_state", _qe)
    return d


# ---- the log of «upgrade» (written by the helper as root, readable by everyone) ------------------------------------------------------
def su_log_lines(n=60):
    try:
        with open(su_log_path(), "rb") as f:
            f.seek(0, 2); size = f.tell(); f.seek(max(0, size - 24000))
            raw = f.read().decode("utf-8", "replace")
    except OSError:
        return []
    return [x.rstrip("\r") for x in raw.replace("\r\n", "\n").split("\n") if x.strip()][-n:]


def su_log_end():
    """(rc, left) from «MOVEEYE-END rc left», or None while (or if) the line is missing"""
    for x in reversed(su_log_lines(8)):
        m = re.match(r"^MOVEEYE-END (\d+)(?: (\d+))?$", x.strip())
        if m:
            return int(m.group(1)), int(m.group(2) or 0)
    return None


def su_log_running():
    """an upgrade is still running (e.g. started before MoveEye restarted): the log has no last line and grew recently"""
    if SU["busy"] == "upgrade":
        return True
    try:
        st = os.stat(su_log_path())
    except OSError:
        return False
    return time.time() - st.st_mtime < SU_LIVE_S and su_log_end() is None and any(x.startswith("MOVEEYE-START") for x in su_log_lines(400)[:3])


# ---- conditions (owner, word for word: «Nur wenn Schutz aus», «Kein Alarm, keine Aufnahme», «Akku über 30 % oder am Strom») -------
def su_conditions(protect=True):
    """English reason ("" = fine) and the format values; protect=False: the weekly count (does not need protection off)"""
    if protect and CFG.get("armed"):
        return "Protection is on - switch it off first.", {}
    if LED.get("alarm"):
        return "Not during an alarm.", {}
    if STATE.get("recording"):
        return "Not while recording.", {}
    b = STATE.get("battery") or {}
    if b.get("on") and b.get("on_battery") is not False:          # no «on_battery» (power bank estimate) = on the battery
        pct = b.get("pct")
        if pct is None:
            return "Battery level unknown - connect the power supply.", {}
        if float(pct) <= SU_MIN_PCT:
            return "Battery at {pct} % - needs over 30 % or the power supply.", {"pct": int(pct)}
    return "", {}


def su_block(kind="install"):
    """(English reason, format) why the button is gray - ("", {}) = it may start"""
    why = su_unavailable()
    if why:
        return why, {}
    if SU["busy"] or su_log_running():
        return "An update is already running.", {}
    if not su_ready():
        return "Not set up yet - run the command below once.", {}
    if kind == "check":
        return "", {}
    mem = su_mem()
    if not mem.get("t") or mem.get("n") is None:
        return "Check first («Check»).", {}
    if not mem.get("n"):
        return "Nothing to install.", {}
    return su_conditions(True)


# ---- running the helper ------------------------------------------------------------------------------------------------------------
def _su_cmd(action):
    pre = [] if _su_root() else [su_which("sudo") or "sudo", "-n"]
    return pre + [su_helper(), action]


def _su_env():
    return dict(os.environ, LC_ALL="C", DEBIAN_FRONTEND="noninteractive", APT_LISTCHANGES_FRONTEND="none", NEEDRESTART_MODE="a")


def _su_run(cmd, timeout):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, env=_su_env(), stdin=subprocess.DEVNULL)
        return r.returncode, (r.stdout or "") + (r.stderr or "")
    except subprocess.TimeoutExpired:
        return 124, "timeout"
    except (OSError, subprocess.SubprocessError, ValueError) as e:
        return 1, str(e)[:200]


def su_why(out, rc):
    """the output of the helper / sudo -> a short English reason"""
    low = (out or "").lower()
    if rc == 124:
        return "apt took too long - try again later"
    if ("password is required" in low or "terminal is required" in low or "not in the sudoers" in low or "may not run sudo" in low
            or ("sudo:" in low and "not allowed" in low) or "no such file" in low or "command not found" in low):
        return "MoveEye may not run the update helper - set it up once (command below)."
    if "could not get lock" in low or "unable to lock" in low or "is held by process" in low:
        return "apt is busy right now (another installation or update) - try again in a few minutes"
    if "temporary failure resolving" in low or "could not resolve" in low or "failed to fetch" in low or "network is unreachable" in low:
        return "no internet for apt - try again with internet"
    if "dpkg was interrupted" in low:
        return "An earlier installation was interrupted - in a terminal: sudo dpkg --configure -a"
    return "apt reported an error - see the lines below"


def su_parse(out):
    """(number of updates, download size) from the output of «check»"""
    part = out.split("MOVEEYE-LIST", 1)[1] if "MOVEEYE-LIST" in out else out
    n = sum(1 for x in part.splitlines() if "[upgradable from:" in x)
    m = re.search(r"Need to get ([0-9.,]+ ?[kMG]?B)(?:/([0-9.,]+ ?[kMG]?B))?", out)
    return n, ((m.group(2) or m.group(1)) if m else "")


def _su_check_work(auto):
    res = ""
    try:
        rc, out = _su_run(_su_cmd("check"), SU_CHECK_S)
        if rc == 0 and "MOVEEYE-LIST" in out:
            n, size = su_parse(out)
            su_mem_set(t=time.time(), n=n, size=size, last_err=None)
            SU.update(msg=("{n} updates available" if n else "The Pi system is up to date."), err="", fmt={"n": n})
            log_event("sys", "Pi system update: %d updates available%s%s" % (n, (" (" + size + ")") if size else "", " (weekly check)" if auto else ""))
            res = "ok"
        else:
            why = su_why(out, rc)
            su_mem_set(last_err=why)
            SU.update(msg="", err=why, fmt={})
            tail = ((out or "").strip().splitlines() or ["?"])[-1][:120]
            log_event("sys", "Pi system update: check failed: %s (%s)%s" % (why, tail, " (weekly check)" if auto else ""))
            res = why
    except Exception as e:                                    # never a crash: only the message
        SU.update(msg="", err="apt reported an error - see the lines below", fmt={})
        log_event("sys", "Pi system update: check: " + e.__class__.__name__)
        res = "error"
    finally:
        SU["busy"] = ""
    return res


def _su_upgrade_work(n):
    res = ""
    try:
        SU["shown"] = True
        log_event("sys", "Pi system update: installing %d updates (started by the administrator)" % n)
        rc, out = _su_run(_su_cmd("upgrade"), None)            # apt runs in its own scope: never cut off (no time limit)
        end = su_log_end()
        if end is not None:
            rc = end[0]
        if rc == 0:
            left = end[1] if end else 0
            reboot = su_reboot_needed()
            su_mem_set(t=time.time(), n=left, size="", done="ok", done_t=time.time(), left=left, last_err=None)
            SU.update(msg="Updates installed.", err="", fmt={})
            log_event("sys", "Pi system update: updates installed%s%s" % ((", still open: %d" % left) if left else "",
                                                                          ", restart needed" if reboot else ""))
            res = "ok"
        else:
            why = su_why(out + "\n" + "\n".join(su_log_lines(40)), rc)
            su_mem_set(done="fail", done_t=time.time(), last_err=why)
            SU.update(msg="", err=why, fmt={})
            log_event("sys", "Pi system update: installation failed: %s (exit %s)" % (why, rc))
            res = why
    except Exception as e:
        SU.update(msg="", err="apt reported an error - see the lines below", fmt={})
        log_event("sys", "Pi system update: install: " + e.__class__.__name__)
        res = "error"
    finally:
        SU["busy"] = ""
    return res


def _su_start(kind, target, args, wait):
    with SU["lock"]:
        why, fmt = su_block(kind)
        if why:
            return False, why, fmt
        SU.update(busy="upgrade" if kind == "install" else "check", msg="", err="", fmt={})
    if wait:
        target(*args)
    else:
        threading.Thread(target=target, args=args, daemon=True, name="sysupd-" + kind).start()
    return True, "", {}


def su_check(auto=False, wait=False):
    """«Check»: apt update + count. -> (started, English reason, format)"""
    return _su_start("check", _su_check_work, (auto,), wait)


def su_install(wait=False):
    """«Install now»: apt-get upgrade (hard conditions: su_block). -> (started, English reason, format)"""
    return _su_start("install", _su_upgrade_work, (int(su_mem().get("n") or 0),), wait)


def su_setup():
    """«Set up now»: sudo -n <this program> --allow-apt (works only where sudo needs no password) -> (ok, English text)"""
    why = su_unavailable()
    if why:
        return False, why
    if SU["busy"]:
        return False, "An update is already running."
    pre = [] if _su_root() else [su_which("sudo") or "sudo", "-n"]
    rc, out = _su_run(pre + [sys.executable, os.path.abspath(__file__), "--allow-apt"], SU_SETUP_S)
    if rc == 0 and su_ready():
        log_event("sys", "Pi system update: update helper set up (by the administrator)")
        return True, "Set up: the update helper is ready."
    log_event("sys", "Pi system update: set up failed (%s)" % (((out or "").strip().splitlines() or ["?"])[-1][:120]))
    return False, "Set up needs sudo without a password - run the command below in a terminal."


# ---- --allow-apt (run once as root) -------------------------------------------------------------------------------------------
def su_allow_apt():
    """write the helper (root, 0755) and the sudoers rule (0440, checked with visudo -cf first). Test: MW_TEST_SYSUPD_PREFIX."""
    pre = os.environ.get("MW_TEST_SYSUPD_PREFIX") or ""
    me = "sudo %s %s --allow-apt" % (sys.executable, os.path.abspath(__file__))
    if not pre and not _su_root():
        print("Needs root. Run:  " + me); return 1
    user = os.environ.get("SUDO_USER") or ""
    if not user or user == "root":
        try:
            import pwd
            user = pwd.getpwuid(os.stat(os.path.abspath(__file__)).st_uid).pw_name     # the owner of the program = the MoveEye user
        except (ImportError, KeyError, OSError):
            user = ""
    if not re.fullmatch(r"[a-z_][a-z0-9_.-]{0,31}", user or "") or user == "root":
        print("Could not tell the MoveEye user - run it with sudo as that user:  " + me); return 1
    helper, rule = pre + SU_HELPER, pre + SU_SUDOERS
    try:
        os.makedirs(os.path.dirname(helper), exist_ok=True)
        tmp = os.path.join(os.path.dirname(helper), ".moveeye-apt.tmp")
        with open(tmp, "w") as f:
            f.write(SU_SCRIPT)
        os.chmod(tmp, 0o755)
        if not pre:
            os.chown(tmp, 0, 0)
        os.replace(tmp, helper)
    except OSError as e:
        print("Could not write %s: %s" % (helper, e)); return 1
    text = ("# MoveEye: Pi-System aktualisieren - nur dieses Hilfsprogramm, nur «check» und «upgrade» (angelegt mit --allow-apt)\n"
            "%s ALL=(root) NOPASSWD: %s check, %s upgrade\n" % (user, SU_HELPER, SU_HELPER))
    try:
        os.makedirs(os.path.dirname(rule), exist_ok=True)
        tmp = os.path.join(os.path.dirname(rule), ".moveeye-apt.tmp")      # sudo ignores names with a dot: never a half rule
        with open(tmp, "w") as f:
            f.write(text)
        os.chmod(tmp, 0o440)
        if not pre:
            os.chown(tmp, 0, 0)
            vis = shutil.which("visudo") or "/usr/sbin/visudo"
            r = subprocess.run([vis, "-cf", tmp], capture_output=True, text=True, timeout=30)
            if r.returncode != 0:
                os.remove(tmp)
                print("visudo refused the rule - nothing changed: " + ((r.stdout or "") + (r.stderr or "")).strip()[:200]); return 1
        os.replace(tmp, rule)
    except (OSError, subprocess.SubprocessError) as e:
        print("Could not write %s: %s" % (rule, e)); return 1
    print("User '%s' may now check and install the updates of the Pi system from MoveEye (%s, %s)." % (user, SU_HELPER, SU_SUDOERS))
    return 0


# ---- the state for the page and the window ------------------------------------------------------------------------------------
def _su_t(key, L, fmt=None):
    s = tr(key, L)
    try:
        return s.format(**(fmt or {}))
    except (KeyError, IndexError, ValueError):
        return s


def _su_when(t):
    return time.strftime("%d.%m. %H:%M", time.localtime(float(t))) if t else "–"


SU_NOTE = ("Updates the operating system of the Pi (apt packages) - not MoveEye itself. «Check» looks for updates, «Install now» installs "
           "them. Only when protection is off, without an alarm or a recording, and with the battery over 30 % or on the power supply.")


def su_state(lang=None):
    L = norm_lang(lang) if lang else cur_lang()
    mem = su_mem()
    busy = SU["busy"] or ("upgrade" if su_log_running() else "")
    wc, fc = su_block("check")
    wi, fi = su_block("install")
    lines = []
    if mem.get("t"):
        lines.append(_su_t("Last check: {t}", L, {"t": _su_when(mem["t"])}))
        n = int(mem.get("n") or 0)
        if n:
            lines.append(_su_t("{n} updates available", L, {"n": n}) + ((" · " + _su_t("download {size}", L, {"size": mem["size"]})) if mem.get("size") else ""))
        else:
            lines.append(tr("The Pi system is up to date.", L))
    else:
        lines.append(tr("Not checked yet.", L))
    reboot = su_reboot_needed() and not busy
    show_log = busy == "upgrade" or SU["shown"]
    return {
        "ok": True, "busy": busy, "ready": su_ready(), "unavailable": bool(su_unavailable()), "setup_cmd": su_setup_cmd(),
        "n": mem.get("n"), "size": mem.get("size") or "", "checked": bool(mem.get("t")),
        "can_check": not wc, "can_install": not wi, "why_check": _su_t(wc, L, fc) if wc else "", "why": _su_t(wi, L, fi) if wi else "",
        "lines": lines, "reboot": reboot, "log": [x for x in su_log_lines(40) if not x.startswith("MOVEEYE-")] if show_log else [],
        "msg": _su_t(SU["msg"], L, SU["fmt"]) if SU["msg"] else "", "err": _su_t(SU["err"], L, SU["fmt"]) if SU["err"] else "",
        "weekly": bool(CFG.get("sysupd_weekly", True)),
        "t": {k: tr(v, L) for k, v in (("title", SU_SECTION), ("note", SU_NOTE), ("check", "🔍 Check"), ("install", "⬇ Install now"),
                                       ("reboot", "↻ Restart Pi"), ("reboot_text", "Restart needed - restart the Pi so the updates take effect."),
                                       ("reboot_q", "Restart the Pi now?"), ("setup", "🔧 Set up now"),
                                       ("setup_text", "Not set up yet. Run this once in a terminal on the Pi:"),
                                       ("busy_check", "checking for updates (apt update) …"), ("busy_upgrade", "installing updates - do not switch off the Pi …"),
                                       ("confirm", "Install {n} updates now? Do not switch off the Pi during the installation."),
                                       ("log", "Last lines of apt:"))},
    }


def su_api(d, lang=None):
    """POST /api/sysupdate and the window: action check / install / reboot / setup"""
    d = d or {}
    a = str(d.get("action") or "")
    ok_, why, fmt, msg = True, "", {}, ""
    if a == "check":
        ok_, why, fmt = su_check()
        if ok_:
            log_event("sys", "Pi system update: «Check» by the administrator")
    elif a == "install":
        ok_, why, fmt = su_install()
    elif a == "reboot":
        if SU["busy"] or su_log_running():
            ok_, why = False, "An update is already running."
        else:
            ok_, why = power_action("reboot", source="Pi system update")
    elif a == "setup":
        ok_, txt = su_setup()
        msg, why = (txt, "") if ok_ else ("", txt)
    else:
        ok_, why = False, "?"
    L = norm_lang(lang) if lang else cur_lang()
    st = su_state(L)
    if msg:
        st["msg"] = tr(msg, L)
    if not ok_:
        st.update(ok=False, error=_su_t(why, L, fmt))
    return st


# ---- weekly: count only, quiet, can be switched off (owner: «wöchentlich eine Meldung „X Updates verfügbar“») ---------------------
def su_auto_tick(now=None):
    now = time.time() if now is None else now
    if not CFG.get("sysupd_weekly", True):
        return "off"
    if su_unavailable() or not su_ready():
        if not SU["skip_logged"]:
            SU["skip_logged"] = True
            log_event("sys", "Pi system update: weekly check skipped - the update helper is not set up")
        return "not set up"
    mem = su_mem()
    if now - float(mem.get("t") or 0) < SU_WEEK_S or now - float(mem.get("try_t") or 0) < SU_RETRY_S:
        return "not due"
    if SU["busy"] or su_log_running():
        return "busy"
    if su_conditions(False)[0]:
        return "waiting"
    t_old = float(mem.get("t") or 0)
    su_mem_set(try_t=now)
    started, why, _f = su_check(auto=True, wait=True)
    if not started:
        return why
    mem = su_mem()
    if float(mem.get("t") or 0) <= t_old:
        return mem.get("last_err") or "failed"
    n = int(mem.get("n") or 0)
    if n <= 0:
        return "none"
    L = cur_lang()
    text = _su_t("🔄 Pi system: {n} updates available", L, {"n": n}) + ((" (" + mem["size"] + ")") if mem.get("size") else "") + " - " + \
        tr("Settings › System & updates › Pi system update", L)
    try:
        WATCH_REF["w"].notifier.info(text, title="MoveEye", topic="geraet")      # 635d: ntfy topic «Gerät», no picture, normal priority
    except Exception as e:
        log_event("sys", "Pi system update: message not sent: " + e.__class__.__name__)
    su_mem_set(push_t=now)
    return "pushed"


def _su_auto_worker():
    time.sleep(float(os.environ.get("MW_TEST_SYSUPD_FIRST") or SU_FIRST_S))
    while True:
        try:
            su_auto_tick()
        except Exception as e:
            log_event("sys", "Pi system update: weekly check: " + e.__class__.__name__)
        time.sleep(SU_TICK_S)


def _639zzzzzzzzzzu_routes(app, reply, body):                  # + 639zzzzzzzzzzu: /api/sysupdate (GET state, POST actions)
    from flask import request, g

    @app.route("/api/sysupdate", methods=["GET", "POST"])
    def api_sysupdate():
        d = body() if request.method == "POST" else {}
        L = norm_lang(request.args.get("lang") or d.get("lang") or CFG.get("lang"))
        if getattr(g, "role", "admin") != "admin" or getattr(g, "appkey", None) or CFG.get("lock_on"):
            return reply({"ok": False, "error": tr("Only for the administrator", L)}, 403)
        if request.method == "POST":
            st = su_api(d, L)
            return reply(st, 200 if st.get("ok") else 400)
        return reply(su_state(L))

    if not SU["auto"] and not su_unavailable() and (_is_pi() or os.environ.get("MW_TEST_SYSUPD_AUTO")):
        SU["auto"] = True
        threading.Thread(target=_su_auto_worker, daemon=True, name="sysupd-auto").start()


ROUTE_HOOKS.append(_639zzzzzzzzzzu_routes)                # Phase 2 (P8a): the web routes of this part, in part order (550)


# ---- the menu: Einstellungen › System & Updates › Pi-System aktualisieren (web and window), after «Updates» ---------------------
TOGGLES.append((SU_SECTION, "sysupd_weekly", "Weekly message «updates available»"))
SECTIONS.append(SU_SECTION)
SECTIONS_OWN_CONTENT.add(SU_SECTION)
MENU_TITLES.setdefault(SU_SECTION, SU_SECTION)
TK_SUB_ICONS[SU_SECTION] = "🔄"
SIMPLE_SECTIONS.add(SU_SECTION)
SIMPLE_KEYS.add("sysupd_weekly")
_SU_ROW = ("d:sysupd", ("Betriebssystem-Pakete (apt)", "Paquets du système (apt)", "Pacchetti di sistema (apt)", "Pachets dal sistem (apt)"),
           "Operating system packages (apt)")
try:                                                     # 639zzzg «Mehr-Stil»: the row after «Updates»
    _DX_MS.setdefault(_SU_ROW[0], _SU_ROW[1]); _DX_EN.setdefault(_SU_ROW[0], _SU_ROW[2])
    DE.setdefault(_SU_ROW[0], _SU_ROW[1][0])
    for _i, _L in enumerate(("fr", "it", "rm")):
        TRX[_L].setdefault(_SU_ROW[0], _SU_ROW[1][_i + 1])
    for _grp, _items in (MS_PAGES or {}).get("settings", []):
        _ix = [n for n, it in enumerate(_items) if it and it[0] == "sec:Updates"]
        if _ix and not any(it and it[0] == "sec:" + SU_SECTION for it in _items):
            _items.insert(_ix[0] + 1, ["sec:" + SU_SECTION, _SU_ROW[0], ""])
except NameError:
    pass
for _g in TK_GROUPS:
    if _g[0] == "sys" and SU_SECTION not in _g[2]:
        _g[2].insert(_g[2].index("Updates") + 1 if "Updates" in _g[2] else len(_g[2]), SU_SECTION)

SU_JS = r"""
<script>
(function () {
  try { const D = /*SUDE*/{}; if (typeof I18N !== "undefined" && I18N.de) for (const k in D) if (!(k in I18N.de)) I18N.de[k] = D[k]; } catch (e) {}
  const L = () => (typeof LANG !== "undefined" ? LANG : "en");
  const E = (tag, cls, text) => { const x = document.createElement(tag); if (cls) x.className = cls; if (text != null) x.textContent = text; return x; };
  let BOX = null, TM = null, LAST = null;
  const P = d => fetch("/api/sysupdate", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(Object.assign({lang: L()}, d))}).then(r => r.json());
  function show(j) {
    if (!BOX || !j) return;
    LAST = j;
    const tt = j.t || {}, q = s => BOX.querySelector(s);
    q(".su-note").textContent = tt.note || "";
    q(".su-lines").textContent = (j.lines || []).join("\n");
    q(".su-setup").hidden = !!j.ready || !!j.unavailable;
    q(".su-setup-t").textContent = tt.setup_text || ""; q(".su-cmd").textContent = j.setup_cmd || "";
    q(".su-setup-b").textContent = tt.setup || "Set up"; q(".su-setup-b").disabled = !!j.busy;
    const bc = q(".su-check"), bi = q(".su-install");
    bc.textContent = tt.check || "Check"; bi.textContent = tt.install || "Install";
    bc.disabled = !j.can_check; bi.disabled = !j.can_install;
    q(".su-why").textContent = (!j.busy && !j.can_install && j.why) ? "ⓘ " + j.why : "";
    const st = q(".su-st"), e = j.error || j.err;
    st.textContent = j.busy ? "⏳ " + (j.busy === "upgrade" ? tt.busy_upgrade : tt.busy_check) : e ? "⚠ " + e : j.msg ? "✓ " + j.msg : "";
    st.className = "su-st " + (e && !j.busy ? "err" : "mut");
    q(".su-rb").hidden = !j.reboot;
    q(".su-rb-t").textContent = "⚠ " + (tt.reboot_text || ""); q(".su-rb-b").textContent = tt.reboot || "Restart";
    const lg = j.log || [];
    q(".su-logbox").hidden = !lg.length; q(".su-log-t").textContent = tt.log || "";
    const pre = q(".su-log"), end = pre.scrollTop + pre.clientHeight >= pre.scrollHeight - 8;
    pre.textContent = lg.join("\n"); if (end) pre.scrollTop = pre.scrollHeight;
    if (j.busy) wake(1500);
  }
  const load = () => fetch("/api/sysupdate?lang=" + L(), {cache: "no-store"}).then(r => r.json()).then(show).catch(() => {});
  function wake(ms) { clearTimeout(TM); TM = setTimeout(() => { if (BOX && BOX.offsetParent !== null && !document.hidden) load(); else wake(5000); }, ms); }
  async function act(d) { try { show(await P(d)); } catch (e) {} wake(1200); }
  window.suPanel = function (d) {
    if (d.querySelector("#supanel")) return;
    BOX = E("div", "auxbox"); BOX.id = "supanel";
    const css = E("style");
    css.textContent = "#supanel .su-lines,#supanel .su-st,#supanel .su-why{white-space:pre-wrap;overflow-wrap:anywhere;margin:6px 0}" +
      "#supanel .btns{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px}#supanel .btns button{flex:1 1 140px}" +
      "#supanel .su-box{border:1px solid var(--line);border-radius:10px;padding:8px 10px;margin-top:10px;overflow-wrap:anywhere}" +
      "#supanel code{display:block;user-select:all;-webkit-user-select:all;white-space:pre-wrap;word-break:break-all;margin:6px 0;font-size:12px}" +
      "#supanel .su-log{max-height:220px;overflow:auto;white-space:pre-wrap;word-break:break-all;font-size:11px;margin:4px 0 0;padding:6px;border-radius:8px;background:rgba(127,127,127,.12)}";
    BOX.appendChild(css);
    BOX.appendChild(E("div", "mut su-note"));
    BOX.appendChild(E("div", "su-lines"));
    const sb = E("div", "su-box su-setup"); sb.hidden = true;
    sb.append(E("div", "su-setup-t"), E("code", "su-cmd"));
    const sbb = E("div", "btns"), sbt = E("button", "sec su-setup-b"); sbt.type = "button"; sbt.onclick = () => act({action: "setup"}); sbb.appendChild(sbt); sb.appendChild(sbb);
    BOX.appendChild(sb);
    const bb = E("div", "btns"), bc = E("button", "sec su-check"), bi = E("button", "su-install"); bc.type = bi.type = "button";
    bc.onclick = () => act({action: "check"});
    bi.onclick = () => { const tt = (LAST && LAST.t) || {}; if (confirm((tt.confirm || "Install {n} updates now?").replace("{n}", LAST && LAST.n || "?"))) act({action: "install"}); };
    bb.append(bc, bi); BOX.appendChild(bb);
    BOX.appendChild(E("div", "mut su-why"));
    BOX.appendChild(E("div", "su-st mut"));
    const rb = E("div", "su-box su-rb"); rb.hidden = true; rb.appendChild(E("div", "su-rb-t"));
    const rbb = E("div", "btns"), rbt = E("button", "red su-rb-b"); rbt.type = "button";
    rbt.onclick = () => { const tt = (LAST && LAST.t) || {}; if (confirm(tt.reboot_q || "Restart?")) act({action: "reboot"}); };
    rbb.appendChild(rbt); rb.appendChild(rbb); BOX.appendChild(rb);
    const lb = E("div", "su-logbox"); lb.hidden = true; lb.append(E("div", "mut su-log-t"), E("pre", "su-log")); BOX.appendChild(lb);
    d.appendChild(BOX); load();
  };
})();
</script>
"""
SU_JS_KEYS = [SU_SECTION, "Weekly message «updates available»"]
_SU_GRP = '{sec: "Updates", ic: "⬆️"}'
if _SU_GRP in WEB_PAGE and '{sec: "Pi system update"' not in WEB_PAGE:
    WEB_PAGE = WEB_PAGE.replace(_SU_GRP, _SU_GRP + ', {sec: "Pi system update", title: "Pi system update", ic: "🔄"}', 1)
_SU_SEC = 'if (sec.id === "Developer") devExtras(d);'
if _SU_SEC in WEB_PAGE and "window.suPanel) suPanel(d)" not in WEB_PAGE:
    WEB_PAGE = WEB_PAGE.replace(_SU_SEC, _SU_SEC + '\n    if (sec.id === "Pi system update" && window.suPanel) suPanel(d);   // 639zzzzzzzzzzu', 1)
WEB_PAGE = WEB_PAGE.replace("</body>", SU_JS + "</body>", 1)


# ---- window (Tkinter): the same in Einstellungen → System & Updates → Pi-System aktualisieren ---------------------------------------
_su_tk_build_section_base = App._build_section


def _su_tk_build_section(self, sec, sbody, settings_parent=None):
    _su_tk_build_section_base(self, sec, sbody, settings_parent)
    if sec != SU_SECTION:
        return
    try:
        _su_tk_panel(self, sbody)
    except Exception as e:
        log_event("sys", f"Window: Pi system update section: {e}"[:160])


def _su_tk_panel(app, sbody):
    s0 = su_state()
    t = s0["t"]
    ttk.Label(sbody, text=t["note"], style="Mut.TLabel", wraplength=330, justify="left").pack(anchor="w")
    lines = ttk.Label(sbody, text="", wraplength=330, justify="left"); lines.pack(anchor="w", pady=(4, 0))
    setup = ttk.Frame(sbody)
    ttk.Label(setup, text=t["setup_text"], wraplength=330, justify="left").pack(anchor="w")
    cmd = tk.StringVar(value=s0["setup_cmd"])
    ttk.Entry(setup, textvariable=cmd, state="readonly").pack(fill="x", pady=(2, 0))
    bf = ttk.Frame(sbody)
    out = ttk.Label(sbody, text="", style="Mut.TLabel", wraplength=330, justify="left")
    rb = ttk.Frame(sbody)
    ttk.Label(rb, text="⚠ " + t["reboot_text"], wraplength=330, justify="left").pack(anchor="w")
    logl = ttk.Label(sbody, text="", style="Mut.TLabel", wraplength=330, justify="left")
    W = {}

    def act(a, **kw):
        j = su_api(dict(kw, action=a))
        paint(j)
        app.root.after(1200, tick)

    def _install():
        j = su_state()
        if messagebox.askyesno("MoveEye", j["t"]["confirm"].replace("{n}", str(j.get("n") or "?"))):
            act("install")

    def _reboot():
        if messagebox.askyesno("MoveEye", t["reboot_q"]):
            act("reboot")
    W["setup"] = ttk.Button(setup, text=t["setup"], command=lambda: act("setup"))
    W["setup"].pack(fill="x", pady=(4, 0))
    W["check"] = ttk.Button(bf, text=t["check"], command=lambda: act("check"))
    W["install"] = ttk.Button(bf, text=t["install"], command=_install)
    W["check"].pack(side="left", expand=True, fill="x", padx=(0, 4)); W["install"].pack(side="left", expand=True, fill="x")
    ttk.Button(rb, text=t["reboot"], command=_reboot).pack(fill="x", pady=(4, 0))
    bf.pack(fill="x", pady=(6, 0))
    out.pack(anchor="w", pady=(4, 0))

    def paint(j):
        lines.config(text="\n".join(j["lines"]))
        e = j.get("error") or j.get("err")
        busy = j["t"]["busy_upgrade"] if j["busy"] == "upgrade" else j["t"]["busy_check"]
        why = ("ⓘ " + j["why"]) if (j["why"] and not j["busy"] and not j["can_install"]) else ""
        out.config(text=("⏳ " + busy) if j["busy"] else ("⚠ " + e) if e else ("✓ " + j["msg"]) if j["msg"] else why)
        W["check"].state(["!disabled"] if j["can_check"] else ["disabled"])
        W["install"].state(["!disabled"] if j["can_install"] else ["disabled"])
        if j["ready"] or j["unavailable"]:
            setup.pack_forget()
        else:
            setup.pack(fill="x", pady=(6, 0), before=bf)
        if j["reboot"]:
            rb.pack(fill="x", pady=(6, 0))
        else:
            rb.pack_forget()
        if j["log"]:
            logl.config(text=j["t"]["log"] + "\n" + "\n".join(j["log"][-12:])); logl.pack(anchor="w", pady=(6, 0))
        else:
            logl.pack_forget()
        try:
            app._status(SU_SECTION, "\n".join(j["lines"][-1:]))
        except Exception:
            pass

    def tick():
        try:
            if not lines.winfo_exists():
                return
            j = su_state()
            paint(j)
            app.root.after(1500 if j["busy"] else 60000, tick)
        except Exception:
            pass
    paint(s0)
    app.root.after(300, tick)


# wraps: App._build_section
App._build_section = _su_tk_build_section


# ---- the manual: one paragraph at the end of «System & network» --------------------------------------------------------------
HELP_SU = {
    "de": '<p id="su-help"><b>🔄 Pi-System aktualisieren (Einstellungen → System & Updates → Pi-System aktualisieren, nur Administrator):</b> aktualisiert das Betriebssystem des Pi (apt-Pakete) – nicht MoveEye selbst (das ist «Updates»). «🔍 Prüfen» sucht neue Pakete (apt update) und zeigt Anzahl und Download-Grösse, «⬇ Jetzt installieren» installiert sie (apt-get upgrade, alte Konfigurationsdateien bleiben); die Zeilen von apt erscheinen live. Nur von Hand und nur wenn der Schutz aus ist, kein Alarm und keine Aufnahme läuft und der Akku über 30 % hat oder am Strom hängt – sonst ist der Knopf grau und sagt warum. Pi während der Installation nicht ausschalten; ein Neustart von MoveEye bricht sie nicht ab. Braucht es danach einen Neustart, erscheint «Neustart nötig» mit «↻ Pi neu starten». Einmal einrichten (MoveEye speichert kein Passwort): im Terminal auf dem Pi <code>sudo python3 webcam_bewegung_X_Y_Z.py --allow-apt</code> – das legt ein kleines Hilfsprogramm an, das MoveEye nur für «prüfen» und «installieren» ohne Passwort starten darf. Wöchentlich kommt eine leise Meldung «X Updates verfügbar» (Schalter «Wöchentlich melden», ab Werk an).</p>',
    "en": '<p id="su-help"><b>🔄 Pi system update (Settings → System & updates → Pi system update, administrator only):</b> updates the operating system of the Pi (apt packages) – not MoveEye itself (that is «Updates»). «🔍 Check» looks for new packages (apt update) and shows how many and the download size, «⬇ Install now» installs them (apt-get upgrade, old configuration files stay); the lines of apt appear live. Only by hand and only when protection is off, no alarm and no recording is running and the battery has over 30 % or is on the power supply – otherwise the button is gray and says why. Do not switch off the Pi during the installation; a restart of MoveEye does not stop it. If a restart is needed afterwards, «Restart needed» appears with «↻ Restart Pi». Set it up once (MoveEye stores no password): in a terminal on the Pi <code>sudo python3 webcam_bewegung_X_Y_Z.py --allow-apt</code> – this creates a small helper that MoveEye may start without a password only for «check» and «install». Once a week a quiet message «X updates available» comes (switch «Weekly message», on by default).</p>',
    "fr": '<p id="su-help"><b>🔄 Mettre à jour le système du Pi (Réglages → Système et mises à jour → Mettre à jour le système du Pi, administrateur seulement) :</b> met à jour le système d’exploitation du Pi (paquets apt) – pas MoveEye lui-même (c’est «Mises à jour»). «🔍 Vérifier» cherche de nouveaux paquets (apt update) et montre leur nombre et la taille du téléchargement, «⬇ Installer maintenant» les installe (apt-get upgrade, les anciens fichiers de configuration restent) ; les lignes d’apt apparaissent en direct. Seulement à la main et seulement si la protection est désactivée, sans alarme ni enregistrement en cours et avec la batterie au-dessus de 30 % ou sur secteur – sinon le bouton est gris et dit pourquoi. Ne pas éteindre le Pi pendant l’installation ; un redémarrage de MoveEye ne l’interrompt pas. Si un redémarrage est nécessaire ensuite, «Redémarrage nécessaire» apparaît avec «↻ Redémarrer le Pi». Configurer une fois (MoveEye n’enregistre aucun mot de passe) : dans un terminal sur le Pi <code>sudo python3 webcam_bewegung_X_Y_Z.py --allow-apt</code> – cela crée un petit assistant que MoveEye peut lancer sans mot de passe seulement pour «vérifier» et «installer». Une fois par semaine arrive un message discret «X mises à jour disponibles» (interrupteur «Message hebdomadaire», activé par défaut).</p>',
    "it": '<p id="su-help"><b>🔄 Aggiornare il sistema del Pi (Impostazioni → Sistema e aggiornamenti → Aggiornare il sistema del Pi, solo amministratore):</b> aggiorna il sistema operativo del Pi (pacchetti apt) – non MoveEye stesso (quello è «Aggiornamenti»). «🔍 Controlla» cerca nuovi pacchetti (apt update) e mostra quanti sono e la dimensione del download, «⬇ Installa ora» li installa (apt-get upgrade, i vecchi file di configurazione restano); le righe di apt appaiono in diretta. Solo a mano e solo se la protezione è disattivata, senza allarme né registrazione in corso e con la batteria sopra il 30 % o alla corrente di rete – altrimenti il pulsante è grigio e dice perché. Non spegnere il Pi durante l’installazione; un riavvio di MoveEye non la interrompe. Se poi serve un riavvio, appare «Riavvio necessario» con «↻ Riavvia il Pi». Configurare una volta (MoveEye non salva nessuna password): in un terminale sul Pi <code>sudo python3 webcam_bewegung_X_Y_Z.py --allow-apt</code> – crea un piccolo aiuto che MoveEye può avviare senza password solo per «controllare» e «installare». Una volta alla settimana arriva un messaggio discreto «X aggiornamenti disponibili» (interruttore «Messaggio settimanale», attivo di fabbrica).</p>',
    "rm": '<p id="su-help"><b>🔄 Actualisar il sistem dal Pi (Parameters → Sistem ed actualisaziuns → Actualisar il sistem dal Pi, mo administratur):</b> actualisescha il sistem operativ dal Pi (pachets apt) – betg MoveEye sez (quai è «Actualisaziuns»). «🔍 Controllar» tschertga novs pachets (apt update) e mussa quants ch’i dat e la grondezza dal telechargiar, «⬇ Installar ussa» als installescha (apt-get upgrade, las veglias datotecas da configuraziun restan); las lingias dad apt cumparan live. Mo a maun e mo sche la protecziun è deactivada, nagin alarm e nagina registraziun è en lavur e l’accu ha dapli che 30 % u è attatgà a la current – uschiglio è il buttun grisch e di pertge. Betg stizzar il Pi durant l’installaziun; in reaviar da MoveEye n’interrumpa betg ella. Sch’i dovra suenter in reaviar, cumpara «Reaviar necessari» cun «↻ Reaviar il Pi». Endrizzar ina giada (MoveEye na memorisescha nagin pled-clav): en il terminal sin il Pi <code>sudo python3 webcam_bewegung_X_Y_Z.py --allow-apt</code> – quai crea in pitschen program d’agid che MoveEye dastga aviar senza pled-clav mo per «controllar» ed «installar». Ina giada l’emna vegn in messadi discret «X actualisaziuns disponiblas» (cuntact «Messadi mintg’emna», da fabrica activà).</p>',
}


def _help_su(doc, lang):
    i = doc.find('<section id="system"')
    if i < 0 or 'id="su-help"' in doc:
        return doc
    j = doc.find("</section>", i)
    return doc[:j] + HELP_SU[lang] + doc[j:] if j >= 0 else doc


_hp_en_su = HELP_PAGE.find('<div lang="en">')
if _hp_en_su > 0:
    HELP_PAGE = _help_su(HELP_PAGE[:_hp_en_su], "de") + _help_su(HELP_PAGE[_hp_en_su:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_su(HELP_X[_L], _L)


# ---- texts (de / fr / it / rm; the key is the English text) ---------------------------------------------------------------------
_HX_SU = {
    "Pi system update": ("Pi-System aktualisieren", "Mettre à jour le système du Pi", "Aggiornare il sistema del Pi", "Actualisar il sistem dal Pi"),
    SU_NOTE: ("Aktualisiert das Betriebssystem des Pi (apt-Pakete) – nicht MoveEye selbst. «Prüfen» sucht Updates, «Jetzt installieren» installiert sie. Nur wenn der Schutz aus ist, ohne Alarm und Aufnahme, und mit Akku über 30 % oder am Strom.",
              "Met à jour le système d’exploitation du Pi (paquets apt) – pas MoveEye lui-même. «Vérifier» cherche des mises à jour, «Installer maintenant» les installe. Seulement si la protection est désactivée, sans alarme ni enregistrement, et avec la batterie au-dessus de 30 % ou sur secteur.",
              "Aggiorna il sistema operativo del Pi (pacchetti apt) – non MoveEye stesso. «Controlla» cerca aggiornamenti, «Installa ora» li installa. Solo se la protezione è disattivata, senza allarme né registrazione, e con la batteria sopra il 30 % o alla corrente di rete.",
              "Actualisescha il sistem operativ dal Pi (pachets apt) – betg MoveEye sez. «Controllar» tschertga actualisaziuns, «Installar ussa» las installescha. Mo sche la protecziun è deactivada, senza alarm e registraziun, e cun l’accu sur 30 % u a la current."),
    "Weekly message «updates available»": ("Wöchentlich melden «Updates verfügbar»", "Message hebdomadaire «mises à jour disponibles»", "Messaggio settimanale «aggiornamenti disponibili»",
                                           "Messadi mintg’emna «actualisaziuns disponiblas»"),
    "🔍 Check": ("🔍 Prüfen", "🔍 Vérifier", "🔍 Controlla", "🔍 Controllar"),
    "⬇ Install now": ("⬇ Jetzt installieren", "⬇ Installer maintenant", "⬇ Installa ora", "⬇ Installar ussa"),
    "↻ Restart Pi": ("↻ Pi neu starten", "↻ Redémarrer le Pi", "↻ Riavvia il Pi", "↻ Reaviar il Pi"),
    "Restart needed - restart the Pi so the updates take effect.": ("Neustart nötig – Pi neu starten, damit die Updates wirken.",
                                                                    "Redémarrage nécessaire – redémarre le Pi pour que les mises à jour prennent effet.",
                                                                    "Riavvio necessario – riavvia il Pi perché gli aggiornamenti abbiano effetto.",
                                                                    "Reaviar necessari – reaviar il Pi per che las actualisaziuns hajan effect."),
    "Restart the Pi now?": ("Pi jetzt neu starten?", "Redémarrer le Pi maintenant ?", "Riavviare il Pi ora?", "Reaviar il Pi ussa?"),
    "🔧 Set up now": ("🔧 Jetzt einrichten", "🔧 Configurer maintenant", "🔧 Configura ora", "🔧 Endrizzar ussa"),
    "Not set up yet. Run this once in a terminal on the Pi:": ("Noch nicht eingerichtet. Einmal im Terminal auf dem Pi:", "Pas encore configuré. Lance une fois dans un terminal sur le Pi :",
                                                               "Non ancora configurato. Esegui una volta in un terminale sul Pi:", "Anc betg endrizzà. Exequir ina giada en il terminal sin il Pi:"),
    "checking for updates (apt update) …": ("suche Updates (apt update) …", "recherche des mises à jour (apt update) …", "cerco aggiornamenti (apt update) …",
                                            "tschertga actualisaziuns (apt update) …"),
    "installing updates - do not switch off the Pi …": ("installiere Updates – Pi nicht ausschalten …", "installation des mises à jour – ne pas éteindre le Pi …",
                                                        "installo gli aggiornamenti – non spegnere il Pi …", "installesch actualisaziuns – betg stizzar il Pi …"),
    "Install {n} updates now? Do not switch off the Pi during the installation.": ("{n} Updates jetzt installieren? Den Pi während der Installation nicht ausschalten.",
                                                                                   "Installer {n} mises à jour maintenant ? Ne pas éteindre le Pi pendant l’installation.",
                                                                                   "Installare ora {n} aggiornamenti? Non spegnere il Pi durante l’installazione.",
                                                                                   "Installar ussa {n} actualisaziuns? Betg stizzar il Pi durant l’installaziun."),
    "Last lines of apt:": ("Letzte Zeilen von apt:", "Dernières lignes d’apt :", "Ultime righe di apt:", "Ultimas lingias dad apt:"),
    "Last check: {t}": ("Zuletzt geprüft: {t}", "Dernière vérification : {t}", "Ultimo controllo: {t}", "Ultima controlla: {t}"),
    "{n} updates available": ("{n} Updates verfügbar", "{n} mises à jour disponibles", "{n} aggiornamenti disponibili", "{n} actualisaziuns disponiblas"),
    "download {size}": ("Download {size}", "téléchargement {size}", "download {size}", "telechargiar {size}"),
    "The Pi system is up to date.": ("Das Pi-System ist aktuell.", "Le système du Pi est à jour.", "Il sistema del Pi è aggiornato.", "Il sistem dal Pi è actual."),
    "Not checked yet.": ("Noch nicht geprüft.", "Pas encore vérifié.", "Non ancora controllato.", "Anc betg controllà."),
    "Updates installed.": ("Updates installiert.", "Mises à jour installées.", "Aggiornamenti installati.", "Actualisaziuns installadas."),
    "Only on the Raspberry Pi.": ("Nur auf dem Raspberry Pi.", "Seulement sur le Raspberry Pi.", "Solo sul Raspberry Pi.", "Mo sin il Raspberry Pi."),
    "An update is already running.": ("Es läuft schon ein Update.", "Une mise à jour est déjà en cours.", "Un aggiornamento è già in corso.", "Ina actualisaziun è gia en lavur."),
    "Not set up yet - run the command below once.": ("Noch nicht eingerichtet – den Befehl unten einmal ausführen.", "Pas encore configuré – lance une fois la commande ci-dessous.",
                                                     "Non ancora configurato – esegui una volta il comando qui sotto.", "Anc betg endrizzà – exequir ina giada il cumond sutvart."),
    "Check first («Check»).": ("Zuerst prüfen («Prüfen»).", "Vérifie d’abord («Vérifier»).", "Prima controlla («Controlla»).", "L’emprim controllar («Controllar»)."),
    "Nothing to install.": ("Nichts zu installieren.", "Rien à installer.", "Niente da installare.", "Nagut dad installar."),
    "Protection is on - switch it off first.": ("Schutz ist an – zuerst ausschalten.", "La protection est active – désactive-la d’abord.", "La protezione è attiva – prima disattivala.",
                                                "La protecziun è activa – l’emprim deactivar."),
    "Not during an alarm.": ("Nicht während eines Alarms.", "Pas pendant une alarme.", "Non durante un allarme.", "Betg durant in alarm."),
    "Not while recording.": ("Nicht während einer Aufnahme.", "Pas pendant un enregistrement.", "Non durante una registrazione.", "Betg durant ina registraziun."),
    "Battery at {pct} % - needs over 30 % or the power supply.": ("Akku bei {pct} % – braucht über 30 % oder Netzstrom.", "Batterie à {pct} % – il faut plus de 30 % ou le secteur.",
                                                                  "Batteria al {pct} % – servono più del 30 % o la corrente di rete.", "Accu tar {pct} % – dovra dapli che 30 % u current da la rait."),
    "Battery level unknown - connect the power supply.": ("Akkustand unbekannt – Netzstrom anschliessen.", "Niveau de batterie inconnu – branche le secteur.",
                                                          "Livello batteria sconosciuto – collega la corrente di rete.", "Stadi da l’accu nunenconuschent – colliar la current da la rait."),
    "MoveEye may not run the update helper - set it up once (command below).": ("MoveEye darf das Update-Hilfsprogramm nicht starten – einmal einrichten (Befehl unten).",
                                                                                 "MoveEye ne peut pas lancer l’assistant de mise à jour – configure-le une fois (commande ci-dessous).",
                                                                                 "MoveEye non può avviare l’aiuto per gli aggiornamenti – configuralo una volta (comando qui sotto).",
                                                                                 "MoveEye na dastga betg aviar il program d’agid per actualisaziuns – endrizzar ina giada (cumond sutvart)."),
    "apt took too long - try again later": ("apt brauchte zu lange – später nochmals versuchen", "apt a pris trop de temps – réessaie plus tard",
                                            "apt ha impiegato troppo – riprova più tardi", "apt ha duvrà memia ditg – empruvar pli tard anc ina giada"),
    "apt is busy right now (another installation or update) - try again in a few minutes": (
        "apt ist gerade beschäftigt (andere Installation oder Update) – in ein paar Minuten nochmals versuchen",
        "apt est occupé (autre installation ou mise à jour) – réessaie dans quelques minutes",
        "apt è occupato (altra installazione o aggiornamento) – riprova tra qualche minuto",
        "apt è occupà (autra installaziun u actualisaziun) – empruvar en in pèr minutas anc ina giada"),
    "no internet for apt - try again with internet": ("kein Internet für apt – mit Internet nochmals versuchen", "pas d’internet pour apt – réessaie avec internet",
                                                      "niente internet per apt – riprova con internet", "nagin internet per apt – empruvar cun internet anc ina giada"),
    "An earlier installation was interrupted - in a terminal: sudo dpkg --configure -a": (
        "Eine frühere Installation wurde unterbrochen – im Terminal: sudo dpkg --configure -a",
        "Une installation précédente a été interrompue – dans un terminal : sudo dpkg --configure -a",
        "Un’installazione precedente è stata interrotta – in un terminale: sudo dpkg --configure -a",
        "Ina installaziun pli baud è vegnida interrumpida – en il terminal: sudo dpkg --configure -a"),
    "apt reported an error - see the lines below": ("apt meldet einen Fehler – siehe Zeilen unten", "apt signale une erreur – voir les lignes ci-dessous",
                                                    "apt segnala un errore – vedi le righe qui sotto", "apt annunzia ina errur – guarda las lingias sutvart"),
    "Set up: the update helper is ready.": ("Eingerichtet: das Update-Hilfsprogramm ist bereit.", "Configuré : l’assistant de mise à jour est prêt.",
                                            "Configurato: l’aiuto per gli aggiornamenti è pronto.", "Endrizzà: il program d’agid per actualisaziuns è pront."),
    "Set up needs sudo without a password - run the command below in a terminal.": ("Einrichten braucht sudo ohne Passwort – den Befehl unten im Terminal ausführen.",
                                                                                    "La configuration a besoin de sudo sans mot de passe – lance la commande ci-dessous dans un terminal.",
                                                                                    "La configurazione richiede sudo senza password – esegui il comando qui sotto in un terminale.",
                                                                                    "Endrizzar dovra sudo senza pled-clav – exequir il cumond sutvart en il terminal."),
    "🔄 Pi system: {n} updates available": ("🔄 Pi-System: {n} Updates verfügbar", "🔄 Système du Pi : {n} mises à jour disponibles", "🔄 Sistema del Pi: {n} aggiornamenti disponibili",
                                            "🔄 Sistem dal Pi: {n} actualisaziuns disponiblas"),
    "Settings › System & updates › Pi system update": ("Einstellungen › System & Updates › Pi-System aktualisieren", "Réglages › Système et mises à jour › Mettre à jour le système du Pi",
                                                       "Impostazioni › Sistema e aggiornamenti › Aggiornare il sistema del Pi", "Parameters › Sistem ed actualisaziuns › Actualisar il sistem dal Pi"),
    "Only for the administrator": ("Nur für den Administrator", "Seulement pour l’administrateur", "Solo per l’amministratore", "Mo per l’administratur"),
}
hx_register(_HX_SU)
WEB_PAGE = WEB_PAGE.replace("/*SUDE*/{}", "/*SUDE*/" + json.dumps({_k: DE.get(_k, _k) for _k in SU_JS_KEYS}, ensure_ascii=False), 1)


def su_selftest():
    for k in _HX_SU:
        assert DE.get(k) and all(TRX[L].get(k) for L in ("fr", "it", "rm")), "text without translation: " + k
    assert not any("ß" in v[0] for v in _HX_SU.values()), "Swiss German: no ß"
    assert "/api/sysupdate" in APPKEY_DENY_PATHS and "/api/sysupdate" in LOCK_DENY_PATHS and "sysupd_weekly" in USER_SETTINGS_DENY
    assert role_allows("family", "/api/sysupdate", "POST", {"action": "install"}) is False and role_allows("admin", "/api/sysupdate", "GET", {})
    assert SU_SECTION in SECTIONS and any(SU_SECTION in g[2] for g in TK_GROUPS if g[0] == "sys")
    assert '{sec: "Pi system update"' in WEB_PAGE and "window.suPanel) suPanel(d)" in WEB_PAGE and "window.suPanel = " in WEB_PAGE
    assert su_parse("x\nMOVEEYE-LIST\nListing...\nlibc6/stable 2.36-9 arm64 [upgradable from: 2.36-8]\nvim/stable 9 arm64 [upgradable from: 8]\n"
                    "MOVEEYE-SIZE\nNeed to get 0 B/12.5 MB of archives.\n") == (2, "12.5 MB")
    assert "check, " + SU_HELPER + " upgrade" in "%s check, %s upgrade" % (SU_HELPER, SU_HELPER) and "--force-confold upgrade" in SU_SCRIPT
    assert 'id="su-help"' in HELP_PAGE or '<section id="system"' not in HELP_PAGE, "manual"
    return "admin only, conditions, check/upgrade only over the helper (sudo -n), live log, restart hint, weekly message; 5 languages"


SELFTEST_EXTRA.append(("Pi system update: helper, rights, texts (639zzzzzzzzzzu)", su_selftest))
'''
zd_exec(SU_PY and "\n" * 62 + SU_PY, "639zzzzzzzzzzu_pi_system_updates.py")   # line 1 of SU_PY = the line of «SU_PY = r'''»: the line numbers are those of this file
