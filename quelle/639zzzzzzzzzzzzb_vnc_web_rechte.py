#@ MoveEye – Teil 639zzzzzzzzzzzzb: «🖥 Pi-Bildschirm (VNC)» – der Desktop des Pi im Browser (noVNC aus Teil 639zzzzzzzzzzzza) über eine WebSocket-Weiterleitung durch MoveEye zum lokalen VNC-Dienst (wayvnc unter Wayland, x11vnc unter X11, nur 127.0.0.1); Schalter ab Werk aus, eigenes VNC-Passwort, nur Administrator, nicht im Host-Modus; Vollbild, Handy-Tastatur mit Sondertasten, Gesten (Direkt / Touchpad), Zwischenablage in beide Richtungen; erreichbar unter Mehr › Werkzeuge und Einstellungen › Entwickler. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: web, rechte
#@ Einstieg: _ra_639zzzzzzzzzzzzb_vnc() (ROLE_HOOKS), Programmtext in der ZIP (VNC_PY, zd_exec): _639zzzzzzzzzzzzb_routes() (ROUTE_HOOKS: /vnc,
#@    /vnc/novnc.js, /api/vnc (GET, POST), /vnc/ws (WebSocket)), vnc_detect(), vnc_cmd(), vnc_set(), vnc_start(), vnc_stop(), vnc_state(),
#@    vnc_ticket(), vnc_pw_set(), vnc_install(), vnc_guard(), VNC_PAGE, VNC_PAGE_JS; der Wächter _vnc_tick + atexit startet erst mit dem Webserver
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/vnc_bildschirm_test.py, werkzeuge/rollen_gleich_test.py, vnc_selftest
#@ Entscheide: Pi-Bildschirm (VNC) im Browser, Entwicklerbereich + Mehr › Werkzeuge, Vollbild, Tastatur mit Sondertasten, Maus-Gesten,
#@    nur Admin, ab Werk aus; Pi-Fenster (Tk) bewusst nicht (Besitzer 18.12.2026 21:15); Zwischenablage in beide Richtungen, Inhalt nie
#@    ins Protokoll (Besitzer 18.12.2026 21:20); Tastatur offen auf Handy / iPad: eine schmale Zeile, Sondertasten halbdurchsichtig über dem
#@    Bild, Zoom folgt dem Zeiger, Stufe pro Gerät gemerkt (mw-vnc-kbzoom, erstes Mal 2× – quer: Breite füllen (Besitzer 20:09) –, max. 5×), Tastatur zu = wie vorher (Besitzer 21.12.2026 19:42)
# ----------------------------------------------------------------------------
# Auftrag des Besitzers (18.12.2026 21:15, Zusatz 21:20):
#   * Seite «🖥 Pi-Bildschirm (VNC)» an zwei Orten (gleiche Seite /vnc): Mehr › Werkzeuge und Einstellungen › Entwickler (devExtras, 530).
#   * noVNC (MPL-2.0) im Browser; Verbindung nur über MoveEye (WebSocket /vnc/ws, nur angemeldeter Administrator), kein offener Port.
#   * Schalter «VNC ein/aus», ab Werk AUS. MoveEye startet einen EIGENEN wayvnc (Wayland, Raspberry Pi OS Bookworm) bzw. x11vnc (X11)
#     als Benutzer, gebunden an 127.0.0.1:5911 – der Pi-eigene Dienst von raspi-config (wayvnc.service, Port 5900 offen im Netz)
#     wird NICHT angefasst (bräuchte root); läuft er, zeigt die Seite einen Hinweis, wie man ihn ausschaltet.
#   * Eigenes VNC-Passwort (nur ein gesalzener Hash in ~/.config/motionwatch, nie im Protokoll). MoveEye prüft es selbst, bevor es
#     eine Verbindung durchlässt (Einmal-Schein, 60 s, nur für diesen Benutzer): der VNC-Dienst selbst läuft ohne eigenes Passwort,
#     weil die Verschlüsselungs-Verfahren von wayvnc im Browser nur über https gehen. Ohne Web-Passwort (dann wäre jeder im Netz
#     Administrator) bleibt VNC gesperrt.
#   * Fehlt der Dienst: Knopf «installieren» mit Rückfrage (sudo -n apt-get install, wie Wärmebild prüfen); fehlt der Desktop: Hinweis.
#   * Protokoll: wer ein-/ausschaltet, wer sich verbindet / trennt (ohne Passwort, ohne Zwischenablage).
#   * Vollbild: echte Fullscreen-API (iPad / PC), sonst (iPhone) Pseudo-Vollbild; ein kleines × bleibt immer sichtbar.
#   * Tastatur: verstecktes Eingabefeld + Sondertasten (Esc, Tab, Ctrl, Alt, Pfeile, Enter, Ctrl+C, Ctrl+V, 📋 Einfügen, 📋 Vom Pi).
#   * Gesten: Tippen = Linksklick, zwei Finger tippen = Rechtsklick, lange drücken + ziehen = Ziehen, zwei Finger wischen = Scrollen,
#     zwei Finger spreizen = Zoomen (nur die Ansicht); Schalter «Direkt / Touchpad» (relativ, pro Gerät).
#   * Pi-Fenster (Tk): bewusst nicht (dort sitzt man schon am Pi) – nur in der Anleitung erwähnt.
# ----------------------------------------------------------------------------

for _k, _v in {"vnc_on": False, "vnc_pw_hash": ""}.items():
    CFG.setdefault(_k, _v)
    DEFAULTS.setdefault(_k, _v)
VNC_KEYS = {"vnc_on", "vnc_pw_hash"}
VNC_PATHS = ("/vnc", "/vnc/novnc.js", "/vnc/ws", "/api/vnc")
USER_SETTINGS_DENY.update(VNC_KEYS)                     # never through «settings» rights, app keys or the operator mode
APPKEY_DENY_KEYS.update(VNC_KEYS)
LOCK_DENY_KEYS.update(VNC_KEYS)
AUDIT_SECRET_KEYS.add("vnc_pw_hash")
APPKEY_DENY_PATHS.update(VNC_PATHS)                     # an app key (programs) never sees the Pi screen
LOCK_DENY_PATHS.add("/api/vnc")                         # operator mode (390)
WEB_UI_LOCAL.add("mw-vnc-mode")                         # «Direkt / Touchpad» per device (phone ≠ PC)
WEB_UI_LOCAL.add("mw-vnc-kbzoom")                       # zoom while the phone keyboard is open, per device (Besitzer 21.12.2026)


def _ra_639zzzzzzzzzzzzb_vnc(role, path, method, d, perms=None):     # + 639zzzzzzzzzzzzb: only the administrator (also without the ZIP)
    if path in VNC_PATHS and role != "admin":
        return False
    return ROLE_NEXT


ROLE_HOOKS.append(_ra_639zzzzzzzzzzzzb_vnc)

# ---- program text in the data zip (zd_exec below) -------------------------------------------------------------------------------
VNC_PY = r'''
import base64 as _vb64, hashlib as _vhash, glob as _vglob, shutil as _vshutil, stat as _vstat, select as _vsel, socket as _vsock, subprocess as _vsp, secrets as _vsec

VNC_PORT = 5911                     # our own VNC service, only on 127.0.0.1 (raspi-config's service uses 5900)
VNC_TICKET_S = 60                   # a ticket for one connection lives 60 s
VNC_MAX_CONN = 2                    # at most 2 viewers at the same time
VNC_FAILS = 5                       # wrong VNC passwords in 5 minutes from one address -> wait
VNC_WS_MAX = 16 * 1024 * 1024
VNC = {"lock": threading.Lock(), "proc": None, "kind": "", "t0": 0.0, "err": "", "next": 0.0, "tickets": {}, "fails": {},
       "conns": [], "job": {"state": "", "pkg": "", "lines": [], "ok": None, "msg": ""}, "thread": False, "help": {}}


def _vnc_dir():
    d = os.path.join(DATA_DIR, "vnc")
    os.makedirs(d, mode=0o700, exist_ok=True)
    return d


def _vnc_runtimes():
    """[(runtime dir, uid)] where a desktop session of the user could be"""
    t = os.environ.get("MW_TEST_VNC_RUNTIME")
    if t:
        return [(t, os.getuid())]
    uid = os.getuid() if hasattr(os, "getuid") else 0
    if uid == 0:                                       # MoveEye as root: the desktop belongs to someone else
        out = []
        for p in sorted(_vglob.glob("/run/user/*")):
            try:
                out.append((p, int(os.path.basename(p))))
            except ValueError:
                pass
        return out
    return [(os.environ.get("XDG_RUNTIME_DIR") or "/run/user/%d" % uid, uid)]


def _vnc_open_outside(port):
    """is something listening on this TCP port for the network (not only 127.0.0.1 / ::1)? (raspi-config's wayvnc.service)"""
    base = os.environ.get("MW_TEST_VNC_PROCNET") or "/proc/net"
    for fn in ("tcp", "tcp6"):
        try:
            rows = open(os.path.join(base, fn)).read().splitlines()[1:]
        except OSError:
            continue
        for r in rows:
            f = r.split()
            if len(f) < 4 or f[3] != "0A":
                continue
            ip, _s, p = f[1].rpartition(":")
            try:
                if int(p, 16) != port:
                    continue
            except ValueError:
                continue
            if ip not in ("0100007F", "00000000000000000000000001000000"):
                return True
    return False


def _vnc_kbd():
    """the keyboard layout of the Pi (/etc/default/keyboard) for wayvnc -k: «ch-de» - so ä ö ü é come out right"""
    try:
        s = open(os.environ.get("MW_TEST_VNC_KBD") or "/etc/default/keyboard").read()
    except OSError:
        return ""
    lay = re.search(r'^XKBLAYOUT="?([a-z]{2,8})', s, re.M)
    var = re.search(r'^XKBVARIANT="?([A-Za-z0-9_]{1,20})', s, re.M)
    return (lay.group(1) + ("-" + var.group(1) if var else "")) if lay else ""


def vnc_detect():
    """which desktop is running, which VNC program fits and is it there"""
    way = None
    for rd, uid in _vnc_runtimes():
        for s in sorted(_vglob.glob(os.path.join(rd, "wayland-*"))):
            if s.endswith(".lock"):
                continue
            try:
                if not _vstat.S_ISSOCK(os.stat(s).st_mode):
                    continue
            except OSError:
                continue
            way = (rd, os.path.basename(s), uid)
            break
        if way:
            break
    x11 = ""
    if not way:                                        # Xwayland also makes /tmp/.X11-unix/X0: Wayland first
        for s in sorted(_vglob.glob(os.path.join(os.environ.get("MW_TEST_VNC_X11") or "/tmp/.X11-unix", "X*"))):
            m_ = re.match(r"X(\d+)$", os.path.basename(s))
            if m_:
                x11 = ":" + m_.group(1)
                break
    sess = "wayland" if way else ("x11" if x11 else "")
    prog = {"wayland": "wayvnc", "x11": "x11vnc"}.get(sess, "")
    return {"session": sess, "wayland": way, "display": x11, "prog": prog, "path": (_vshutil.which(prog) or "") if prog else "",
            "system_vnc": _vnc_open_outside(5900)}


def _vnc_help(path):
    if path not in VNC["help"]:
        try:
            p = _vsp.run([path, "--help"], capture_output=True, text=True, timeout=10)
            VNC["help"][path] = (p.stdout or "") + (p.stderr or "")
        except (OSError, _vsp.SubprocessError):
            VNC["help"][path] = ""
    return VNC["help"][path]


def vnc_cmd(det):
    """(command, environment) of our own VNC service - only 127.0.0.1:VNC_PORT, no own password (MoveEye checks it)"""
    env = dict(os.environ)
    path = det["path"]
    if det["session"] == "wayland":
        rd, wd, uid = det["wayland"]
        cfg = os.path.join(_vnc_dir(), "wayvnc.cfg")
        with open(cfg, "w") as f:                       # never the user's ~/.config/wayvnc/config (it may ask for a password / TLS)
            f.write("address=127.0.0.1\nport=%d\nenable_auth=false\n" % VNC_PORT)
        h = _vnc_help(path)
        cmd = [path, "-C", cfg]
        if "--socket" in h:
            cmd += ["-S", os.path.join(_vnc_dir(), "wayvnc.sock")]   # own control socket (raspi-config's service has its own)
        if "--render-cursor" in h:
            cmd.append("-r")
        kb = _vnc_kbd()
        if kb and "--keyboard" in h:
            cmd += ["-k", kb]
        cmd += ["127.0.0.1", str(VNC_PORT)]
        env.update(XDG_RUNTIME_DIR=rd, WAYLAND_DISPLAY=wd)
    elif det["session"] == "x11":
        uid = os.getuid() if hasattr(os, "getuid") else 0
        cmd = [path, "-display", det["display"], "-auth", "guess", "-localhost", "-rfbport", str(VNC_PORT), "-forever", "-shared",
               "-nopw", "-xkb", "-quiet"]
        env["DISPLAY"] = det["display"]
    else:
        return None, env
    if hasattr(os, "getuid") and os.getuid() == 0 and uid != 0:       # MoveEye as root: the service runs as the desktop user
        try:
            import pwd
            pw_ = pwd.getpwuid(uid)
            cmd = ["runuser", "-u", pw_.pw_name, "--"] + cmd
            env.update(HOME=pw_.pw_dir, USER=pw_.pw_name, LOGNAME=pw_.pw_name)
        except (KeyError, ImportError):
            pass
    return cmd, env


def vnc_listening(timeout=0.3):
    try:
        with _vsock.create_connection(("127.0.0.1", VNC_PORT), timeout=timeout):
            return True
    except OSError:
        return False


def _vnc_pidfile():
    return os.path.join(_vnc_dir(), "dienst.pid")


def _vnc_kill_left():
    """a service left over from before a restart of MoveEye (os.execv keeps children): only ours (cmdline with our port)"""
    try:
        pid = int(open(_vnc_pidfile()).read().split()[0])
        cl = open("/proc/%d/cmdline" % pid, "rb").read().replace(b"\0", b" ").decode("utf-8", "replace")
    except (OSError, ValueError, IndexError):
        return
    if ("wayvnc" in cl or "x11vnc" in cl or "MW_FAKE_VNC" in cl) and str(VNC_PORT) in cl:
        try:
            os.killpg(pid, 15)
        except OSError:
            try:
                os.kill(pid, 15)
            except OSError:
                pass
        for _i in range(20):
            if not os.path.exists("/proc/%d" % pid):
                break
            time.sleep(0.1)


def _vnc_log_tail(n=6):
    try:
        lines = open(os.path.join(_vnc_dir(), "dienst.log"), errors="replace").read().splitlines()
    except OSError:
        return ""
    return "\n".join(x[:200] for x in lines[-n:])


def vnc_start():
    """start our own VNC service -> (ok, error text in English)"""
    with VNC["lock"]:
        p = VNC["proc"]
        if p is not None and p.poll() is None:
            return True, ""
        det = vnc_detect()
        if not det["session"]:
            VNC["err"] = "no desktop is running"
            return False, VNC["err"]
        if not det["path"]:
            VNC["err"] = "the VNC program is missing"
            return False, VNC["err"]
        cmd, env = vnc_cmd(det)
        _vnc_kill_left()
        if vnc_listening():
            VNC["err"] = "port %d is already in use" % VNC_PORT
            return False, VNC["err"]
        logf = open(os.path.join(_vnc_dir(), "dienst.log"), "w")
        try:
            p = _vsp.Popen(cmd, stdin=_vsp.DEVNULL, stdout=logf, stderr=_vsp.STDOUT, env=env, start_new_session=True, close_fds=True)
        except OSError as e:
            logf.close()
            VNC["err"] = "could not start: %s" % e
            return False, VNC["err"]
        logf.close()
        VNC.update(proc=p, kind=det["prog"], t0=time.time(), err="")
        try:
            with open(_vnc_pidfile(), "w") as f:
                f.write("%d\n" % p.pid)
        except OSError:
            pass
    for _i in range(50):                               # up to 5 s until it listens
        if p.poll() is not None:
            break
        if vnc_listening():
            log_event("sys", "VNC: service started (%s, 127.0.0.1:%d)" % (det["prog"], VNC_PORT))
            return True, ""
        time.sleep(0.1)
    tail = _vnc_log_tail()
    vnc_stop(quiet=True)
    VNC["err"] = "the VNC service stopped" + (": " + tail.splitlines()[-1] if tail else "")
    log_event("sys", "VNC: service did not start (%s) %s" % (det["prog"], tail.replace("\n", " | ")[:300]))
    return False, VNC["err"]


def vnc_stop(quiet=False):
    with VNC["lock"]:
        p = VNC["proc"]; VNC["proc"] = None
        conns = list(VNC["conns"])
    for c_ in conns:                                    # the open viewers end too
        for s_ in c_:
            try:
                s_.shutdown(_vsock.SHUT_RDWR)
            except OSError:
                pass
    if p is not None and p.poll() is None:
        try:
            os.killpg(p.pid, 15)
        except OSError:
            p.terminate()
        try:
            p.wait(5)
        except _vsp.TimeoutExpired:
            try:
                os.killpg(p.pid, 9)
            except OSError:
                p.kill()
        if not quiet:
            log_event("sys", "VNC: service stopped")
    _vnc_kill_left()
    try:
        os.remove(_vnc_pidfile())
    except OSError:
        pass


def vnc_stop_quiet():
    try:
        vnc_stop(quiet=True)
    except Exception:
        pass


def _vnc_tick():
    """keeps the service running while the switch is on (also after a restart of MoveEye), stops it when it is off"""
    while True:
        try:
            p = VNC["proc"]
            alive = p is not None and p.poll() is None
            if CFG.get("vnc_on") and not alive and time.time() >= VNC["next"] and not (globals().get("HOST") or {}).get("on"):
                ok_, _e = vnc_start()
                VNC["next"] = time.time() + (5 if ok_ else 30)
            elif not CFG.get("vnc_on") and alive:
                vnc_stop()
        except Exception as e:
            VNC["err"] = str(e)[:200]
        time.sleep(3)


def vnc_who(g_):
    f = globals().get("audit_web_who")
    return f(g_) if f else str(getattr(g_, "user", "") or "admin")


def vnc_guard(g_):
    """None = allowed, else the reason (English, tr() makes the language)"""
    if getattr(g_, "role", "admin") != "admin":
        return "only the administrator"
    if getattr(g_, "appkey", None):
        return "not with an app key"
    if (globals().get("HOST") or {}).get("on"):
        return "not available on the host"
    if not web_pw_active():
        return "Set a web password first (Settings → Security) - without one everybody in the network would be administrator."
    return None


def vnc_set(on, who, lang=None):
    on = bool(on)
    if on == bool(CFG.get("vnc_on")) and (not on or (VNC["proc"] is not None and VNC["proc"].poll() is None)):
        return True, ""
    if on:
        det = vnc_detect()
        if not det["session"]:
            return False, tr("No desktop is running on the Pi.", lang)
        if not det["path"]:
            return False, tr("The VNC program is missing:", lang) + " " + det["prog"]
        CFG["vnc_on"] = True
        save_settings()
        ok_, err = vnc_start()
        if not ok_:
            CFG["vnc_on"] = False
            save_settings()
            log_event("sys", "VNC: %s tried to switch on - %s" % (who, err))
            return False, tr(err, lang) if not err.startswith("the VNC service stopped:") else tr("the VNC service stopped", lang) + err[23:]
        log_event("sys", "VNC: switched on by %s" % who)
        return True, ""
    CFG["vnc_on"] = False
    save_settings()
    vnc_stop()
    log_event("sys", "VNC: switched off by %s" % who)
    return True, ""


def vnc_pw_set(pw, who):
    pw = str(pw or "")
    if pw and not (6 <= len(pw) <= 64 and all(32 <= ord(c) < 127 for c in pw)):
        return False, "6 to 64 characters (letters, digits, signs - no umlauts)"
    CFG["vnc_pw_hash"] = pw_hash(pw) if pw else ""
    save_settings()
    log_event("sys", "VNC: password %s by %s" % ("set" if pw else "removed", who))
    return True, ""


def vnc_ticket(who, pw, ip):
    """the VNC password (if one is set) -> a ticket for ONE connection (60 s, only for this user)"""
    now = time.time()
    with VNC["lock"]:
        f = [x for x in VNC["fails"].get(ip, []) if now - x < 300]
        VNC["fails"][ip] = f
        if len(f) >= VNC_FAILS:
            return None, "too many wrong VNC passwords - wait 5 minutes"
    h = CFG.get("vnc_pw_hash") or ""
    if h and not pw_check(str(pw or ""), h):
        with VNC["lock"]:
            VNC["fails"].setdefault(ip, []).append(now)
        log_event("sys", "VNC: wrong VNC password (%s, %s)" % (who, ip))
        return None, "wrong VNC password"
    p = VNC["proc"]
    if not CFG.get("vnc_on") or p is None or p.poll() is not None:
        return None, "VNC is off"
    tk = _vsec.token_urlsafe(24)
    with VNC["lock"]:
        for k in [k for k, v in VNC["tickets"].items() if now - v["t"] > VNC_TICKET_S]:
            VNC["tickets"].pop(k, None)
        VNC["tickets"][tk] = {"who": who, "t": now}
    return tk, ""


def vnc_ticket_take(tk, who):
    with VNC["lock"]:
        v = VNC["tickets"].pop(str(tk or ""), None)
    return v is not None and time.time() - v["t"] <= VNC_TICKET_S and v["who"] == who


def _vnc_install_run(pkg, who):
    j = VNC["job"]
    try:
        tl = os.environ.get("MW_TEST_APT_LOG")
        if tl:
            with open(tl, "a") as f:
                f.write(pkg + "\n")
            j["lines"].append("apt-get install -y " + pkg + " (test)")
            rc = 0
        else:
            cmd = ["apt-get", "install", "-y", "--no-install-recommends", pkg]
            if not (hasattr(os, "geteuid") and os.geteuid() == 0):
                cmd = ["sudo", "-n"] + cmd
            env = dict(os.environ, DEBIAN_FRONTEND="noninteractive")
            p = _vsp.Popen(cmd, stdout=_vsp.PIPE, stderr=_vsp.STDOUT, text=True, env=env)
            for ln in p.stdout:
                j["lines"] = (j["lines"] + [ln.rstrip()[:200]])[-30:]
            rc = p.wait(1200)
        j["ok"] = rc == 0
        pw_ask = any("password" in x.lower() for x in j["lines"])
        j["msg"] = "installed" if rc == 0 else ("sudo asks for a password" if pw_ask else "installation failed")
        VNC["help"].clear()
        log_event("sys", "VNC: %s installs %s -> %s" % (who, pkg, "ok" if rc == 0 else "error %s" % rc))
    except Exception as e:
        j["ok"] = False; j["msg"] = "installation failed"; j["lines"].append(str(e)[:200])
    finally:
        j["state"] = "done"


def vnc_install(pkg, who):
    if pkg not in ("wayvnc", "x11vnc"):
        return False, "unknown package"
    j = VNC["job"]
    if j["state"] == "running":
        return False, "the installation is already running"
    VNC["job"] = {"state": "running", "pkg": pkg, "lines": [], "ok": None, "msg": ""}
    threading.Thread(target=_vnc_install_run, args=(pkg, who), name="vnc-install", daemon=True).start()
    return True, ""


def vnc_state(lang=None, why=None):
    det = vnc_detect()
    p = VNC["proc"]
    run = p is not None and p.poll() is None
    j = VNC["job"]
    return {"ok": True, "blocked": tr(why, lang) if why else "", "on": bool(CFG.get("vnc_on")), "running": run,
            "listening": run and vnc_listening(), "session": det["session"], "prog": det["prog"], "have": bool(det["path"]),
            "system_vnc": det["system_vnc"], "pw_set": bool(CFG.get("vnc_pw_hash")), "conns": len(VNC["conns"]),
            "err": tr(VNC["err"], lang) if VNC["err"] and not run else "", "port": VNC_PORT,
            "job": {"state": j["state"], "pkg": j["pkg"], "lines": j["lines"][-12:], "ok": j["ok"], "msg": tr(j["msg"], lang) if j["msg"] else ""},
            "js": VNC_NOVNC_SHA256[:12] if "VNC_NOVNC_SHA256" in globals() else ""}


# ---- WebSocket <-> TCP (RFC 6455; the browser masks its frames) ------------------------------------------------------------------
def _vnc_ws_frames(buf):
    """complete frames from buf -> ([(opcode, payload)], rest)"""
    out = []
    while len(buf) >= 2:
        b0, b1 = buf[0], buf[1]
        ln = b1 & 0x7F; i = 2
        if ln == 126:
            if len(buf) < 4:
                break
            ln = int.from_bytes(buf[2:4], "big"); i = 4
        elif ln == 127:
            if len(buf) < 10:
                break
            ln = int.from_bytes(buf[2:10], "big"); i = 10
        if ln > VNC_WS_MAX:
            raise OSError("frame too big")
        mk = b""
        if b1 & 0x80:
            if len(buf) < i + 4:
                break
            mk = buf[i:i + 4]; i += 4
        if len(buf) < i + ln:
            break
        data = buf[i:i + ln]
        if mk and ln:
            k = (mk * (ln // 4 + 1))[:ln]
            data = (int.from_bytes(data, "big") ^ int.from_bytes(k, "big")).to_bytes(ln, "big")
        out.append((b0 & 0x0F, data))
        buf = buf[i + ln:]
    return out, buf


def _vnc_ws_head(op, n):
    if n < 126:
        return bytes([0x80 | op, n])
    if n < 65536:
        return bytes([0x80 | op, 126]) + n.to_bytes(2, "big")
    return bytes([0x80 | op, 127]) + n.to_bytes(8, "big")


def _vnc_bridge(sock, up):
    """one viewer: bytes of the VNC service -> binary frames, frames of the browser -> bytes. One thread (TLS-safe)."""
    buf = b""; nin = nout = 0
    sock.settimeout(None); up.settimeout(None)
    while True:
        if not CFG.get("vnc_on"):
            break
        pend = hasattr(sock, "pending") and sock.pending() > 0
        rd = [sock] if pend else _vsel.select([sock, up], [], [], 1.0)[0]
        if up in rd:
            d_ = up.recv(65536)
            if not d_:
                break
            sock.sendall(_vnc_ws_head(2, len(d_)) + d_); nout += len(d_)
        if sock in rd:
            try:
                d_ = sock.recv(65536)
            except (BlockingIOError, InterruptedError):
                continue
            except OSError as e:
                if e.__class__.__name__ == "SSLWantReadError":
                    continue
                raise
            if not d_:
                break
            buf += d_
            fr, buf = _vnc_ws_frames(buf)
            for op, data in fr:
                if op == 8:
                    try:
                        sock.sendall(_vnc_ws_head(8, 2) + b"\x03\xe8")
                    except OSError:
                        pass
                    return nin, nout
                if op == 9:
                    sock.sendall(_vnc_ws_head(10, len(data)) + data)
                elif op in (0, 1, 2) and data:
                    up.sendall(data); nin += len(data)
    return nin, nout


def _639zzzzzzzzzzzzb_routes(app, reply, body):
    from flask import Response, request, g
    from urllib.parse import urlparse

    if not VNC["thread"]:                               # the web server starts: settings are loaded now
        VNC["thread"] = True
        threading.Thread(target=_vnc_tick, name="vnc-tick", daemon=True).start()
        import atexit
        atexit.register(vnc_stop_quiet)

    @app.route("/vnc")
    def vnc_web_page():
        return Response(vnc_page(), mimetype="text/html", headers={"Cache-Control": "no-store"})

    @app.route("/vnc/novnc.js")
    def vnc_web_js():
        if vnc_guard(g):
            return Response("not allowed", 403)
        return Response(VNC_NOVNC_JS, mimetype="text/javascript", headers={"Cache-Control": "private, max-age=86400"})

    @app.route("/api/vnc", methods=["GET", "POST"])
    def api_vnc():
        lang = norm_lang(request.args.get("lang") or CFG.get("lang"))
        why = vnc_guard(g)
        if request.method == "GET":
            return reply(vnc_state(lang, why), 200 if getattr(g, "role", "admin") == "admin" else 403)
        d = body(); lang = norm_lang(d.get("lang") or lang)
        if why:
            return reply({"ok": False, "error": tr(why, lang)}, 403)
        a_ = str(d.get("action") or ""); who = vnc_who(g)
        ip = (request.headers.get("X-Forwarded-For") or request.remote_addr or "?").split(",")[0].strip()[:45]
        if a_ in ("on", "off"):
            ok_, err = vnc_set(a_ == "on", who, lang)
        elif a_ == "pw":
            ok_, err = vnc_pw_set(d.get("pw"), who)
            err = tr(err, lang) if err else ""
        elif a_ == "install":
            ok_, err = vnc_install(str(d.get("pkg") or ""), who)
            err = tr(err, lang) if err else ""
        elif a_ == "ticket":
            tk, err = vnc_ticket(who, d.get("pw"), ip)
            if not tk:
                return reply(dict(vnc_state(lang), ok=False, error=tr(err, lang)), 400)
            return reply(dict(vnc_state(lang), ticket=tk))
        else:
            return reply({"ok": False, "error": "unknown action"}, 400)
        return reply(dict(vnc_state(lang), ok=ok_, error=err or None), 200 if ok_ else 400)

    @app.route("/vnc/ws", websocket=True)
    def vnc_ws():
        key = request.headers.get("Sec-WebSocket-Key", "")
        sock = request.environ.get("werkzeug.socket")
        if request.headers.get("Upgrade", "").lower() != "websocket" or not re.match(r"^[A-Za-z0-9+/]{22}==$", key):
            return Response("WebSocket only", 400)
        if vnc_guard(g):
            return Response("not allowed", 403)
        org = urlparse(request.headers.get("Origin", "")).netloc.lower()     # no other web page may open it (cross-site WebSocket)
        hosts = {request.host.lower(), (request.headers.get("X-Forwarded-Host") or "").split(",")[0].strip().lower()}
        if not org or org not in hosts:
            log_event("web", "VNC: refused a connection from another web page (%s)" % org[:60])
            return Response("foreign origin", 403)
        who = vnc_who(g)
        if not vnc_ticket_take(request.args.get("t"), who):
            return Response("no valid ticket", 403)
        if sock is None:
            return Response("not supported", 501)
        if len(VNC["conns"]) >= VNC_MAX_CONN:
            return Response("too many viewers", 503)
        try:
            up = _vsock.create_connection(("127.0.0.1", VNC_PORT), timeout=5)
        except OSError:
            return Response("VNC service not reachable", 503)
        ip = (request.headers.get("X-Forwarded-For") or request.remote_addr or "?").split(",")[0].strip()[:45]
        acc = _vb64.b64encode(_vhash.sha1((key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()).digest()).decode()
        prot = [x.strip() for x in request.headers.get("Sec-WebSocket-Protocol", "").split(",") if x.strip()]
        pair = (sock, up); t0 = time.time(); nin = nout = 0
        with VNC["lock"]:
            VNC["conns"].append(pair)
        log_event("sys", "VNC: %s connected from %s" % (who, ip))
        try:
            sock.sendall(("HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: %s\r\n%s\r\n"
                          % (acc, "Sec-WebSocket-Protocol: binary\r\n" if "binary" in prot else "")).encode())
            nin, nout = _vnc_bridge(sock, up)
        except OSError:
            pass
        finally:
            with VNC["lock"]:
                if pair in VNC["conns"]:
                    VNC["conns"].remove(pair)
            for z in (up, sock):
                try:
                    z.shutdown(_vsock.SHUT_RDWR)
                except OSError:
                    pass
            try:
                up.close()
            except OSError:
                pass
            log_event("sys", "VNC: %s disconnected (%d min, %d KB)" % (who, int((time.time() - t0) // 60), (nin + nout) // 1024))
        return Response("", 200)                 # never reaches the browser: the connection was taken over


ROUTE_HOOKS.append(_639zzzzzzzzzzzzb_routes)


# ---- the page /vnc ----------------------------------------------------------------------------------------------------------------
VNC_PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>MoveEye - Pi screen (VNC)</title>
<style>
/*BASECSS*/
/* the look comes from the shared parts (639zzzzzzzzzzzzzva, class «ui»); the picture of the Pi and its bars (#vnc-wrap) are unchanged */
main.ui{max-width:980px}
.vnc-row{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:8px 0}.vnc-row>button{flex:1;min-width:140px}
.vnc-msg{padding:11px 12px;border-radius:12px;margin-top:14px;font-size:14px;line-height:1.35;background:color-mix(in srgb,var(--acc) 13%,var(--panel));white-space:pre-wrap;overflow-wrap:anywhere}
.vnc-msg.warn{background:color-mix(in srgb,var(--yel) 16%,var(--panel));color:var(--yel)}.vnc-msg.bad{background:color-mix(in srgb,var(--red) 14%,var(--panel));color:var(--red)}
#vnc-job{white-space:pre-wrap;font-size:12px;max-height:160px;overflow:auto}
#vnc-wrap{margin-top:12px;display:flex;flex-direction:column;background:#000;border-radius:12px;overflow:hidden;position:relative}
#vnc-wrap[hidden]{display:none}
.vnc-bar{display:flex;gap:6px;align-items:center;padding:6px;background:var(--panel);flex-wrap:wrap}
.vnc-bar button,.vnc-keys button{min-height:38px;min-width:40px;padding:6px 10px;font-size:15px;flex:none}
.vnc-bar .grow{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:12px}
.vnc-keys{display:flex;gap:5px;padding:5px 6px;background:var(--panel);overflow-x:auto;-webkit-overflow-scrolling:touch;border-top:1px solid var(--line)}
.vnc-keys[hidden]{display:none}.vnc-keys button.on{background:var(--acc);color:#fff;border-color:var(--acc)}
.vnc-x{border-radius:50%!important;min-width:38px!important;font-size:20px!important;line-height:1;padding:0!important}
#vnc-view{position:relative;height:62vh;min-height:240px;overflow:hidden;background:#111;touch-action:none}
#vnc-screen{position:absolute;inset:0}#vnc-screen>div{overflow:hidden!important;background:#111!important}
#vnc-screen canvas{transform-origin:0 0}
#vnc-touch{position:absolute;inset:0;z-index:2;touch-action:none;outline:none;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}
#vnc-cur{position:absolute;z-index:3;width:14px;height:14px;margin:-7px 0 0 -7px;border-radius:50%;border:2px solid #fff;background:rgba(56,139,253,.7);
  pointer-events:none;box-shadow:0 0 0 1px #000}
#vnc-in{position:absolute;left:0;bottom:0;width:2px;height:2px;opacity:0;font-size:16px;border:0;padding:0;resize:none;z-index:1}
#vnc-clipbox{padding:8px;background:var(--panel);border-top:1px solid var(--line)}
#vnc-clipbox textarea{width:100%;box-sizing:border-box;min-height:70px;font:inherit;font-size:16px;border-radius:8px;border:1px solid var(--line);background:var(--field);color:var(--txt)}
body.vnc-full{overflow:hidden}
body.vnc-full>header,body.vnc-full main>*:not(#vnc-wrap){display:none!important}
body.vnc-full #vnc-wrap,#vnc-wrap.vnc-fs{position:fixed;left:0;top:0;width:100vw;height:var(--vnc-h,100dvh);margin:0;border-radius:0;z-index:2147483000;
  padding:env(safe-area-inset-top,0) env(safe-area-inset-right,0) env(safe-area-inset-bottom,0) env(safe-area-inset-left,0);box-sizing:border-box}
body.vnc-full #vnc-view,#vnc-wrap.vnc-fs #vnc-view{flex:1;height:auto;min-height:0}
.vnc-kbonly{display:none!important}
html body #vnc-wrap.vnc-kb{position:fixed;left:0;top:0;width:100vw;height:var(--vnc-h,100dvh);margin:0;border-radius:0;z-index:2147483000;
  padding:env(safe-area-inset-top,0) env(safe-area-inset-right,0) 0 env(safe-area-inset-left,0);box-sizing:border-box}
#vnc-wrap.vnc-kb #vnc-view{flex:1;height:auto;min-height:0}
#vnc-wrap.vnc-kb .vnc-kbonly{display:inline-block!important}
#vnc-wrap.vnc-kb .vnc-bar{flex-wrap:nowrap;gap:4px;padding:3px 4px}
#vnc-wrap.vnc-kb .vnc-bar button{min-height:30px;min-width:32px;padding:2px 8px;font-size:13px}
#vnc-wrap.vnc-kb .vnc-bar .vnc-x{min-width:30px!important;font-size:17px!important}
#vnc-wrap.vnc-kb #vnc-more{margin-left:auto}
#vnc-wrap.vnc-kb #vnc-z1,#vnc-wrap.vnc-kb:not(.vnc-more) #vnc-full,#vnc-wrap.vnc-kb:not(.vnc-more) #vnc-mode,#vnc-wrap.vnc-kb:not(.vnc-more) #vnc-cs{display:none}
#vnc-wrap.vnc-kb.vnc-more .vnc-bar{flex-wrap:wrap}#vnc-wrap.vnc-kb.vnc-more #vnc-more{background:var(--acc);color:#fff;border-color:var(--acc)}
#vnc-wrap.vnc-kb .vnc-keys{position:absolute;left:0;right:0;bottom:var(--vnc-kbb,0px);z-index:5;background:rgba(0,0,0,.38);border-top:0;padding:4px 5px;gap:4px;scrollbar-width:none}
#vnc-wrap.vnc-kb .vnc-keys::-webkit-scrollbar{display:none}
#vnc-wrap.vnc-kb .vnc-keys button{min-height:34px;min-width:36px;padding:3px 9px;font-size:14px;background:rgba(16,16,16,.62);color:#fff;
  border:1px solid rgba(255,255,255,.38);text-shadow:0 1px 1px #000}
#vnc-wrap.vnc-kb .vnc-keys button.on{background:var(--acc);border-color:#fff}
</style></head><body>
<header>
  <h1>MoveEye</h1>
  <!--NAV-->
  <span class="hdr-ctl">
    <button class="sec" id="btn-theme" onclick="toggleTheme()">&#9728;</button>
    <button class="sec" id="btn-lang" onclick="toggleLang()">DE</button>
  </span>
</header>
<main class="ui">
  <h2 class="u-h"><span class="u-ic" aria-hidden="true">🖥</span><span data-i18n="Pi screen (VNC)">Pi screen (VNC)</span></h2>
  <section id="vnc-card">
    <div id="vnc-block" class="vnc-msg bad" hidden></div>
    <div id="vnc-hint" class="vnc-msg warn" hidden></div>
    <div id="vnc-inst" hidden><button type="button" class="u-btn u-2" id="vnc-inst-b"></button></div>
    <pre id="vnc-job" class="u-mut" hidden></pre>
    <div id="vnc-conn-row" hidden>
      <label class="u-f"><input type="password" id="vnc-pw" class="vnc-pwi" autocomplete="current-password" data-i18n-ph="VNC password" placeholder="VNC password" hidden></label>
      <button type="button" class="u-btn" id="vnc-connect"><span data-i18n="Connect">Connect</span></button></div>
    <div id="vnc-msg" class="vnc-msg" hidden></div>
    <div class="u-bl">
      <label class="u-row"><span class="u-ic" aria-hidden="true">🖥</span><span class="u-t"><span data-i18n="VNC on">VNC on</span><small id="vnc-st"></small></span><input type="checkbox" class="sw" role="switch" id="vnc-on"></label>
      <details class="u-fold vnc-pw" id="vnc-pwbox" data-mwb-skip><summary class="u-row u-go"><span class="u-ic" aria-hidden="true">🔑</span><span class="u-t" data-i18n="VNC password">VNC password</span><span class="u-v" id="vnc-pw-st"></span></summary><div class="u-in">
        <div class="u-mut" data-i18n="vnc-pw-note">vnc-pw-note</div>
        <label class="u-f"><input type="password" id="vnc-pw1" autocomplete="new-password" data-i18n-ph="New VNC password" placeholder="New VNC password"></label>
        <label class="u-f"><input type="password" id="vnc-pw2" autocomplete="new-password" data-i18n-ph="Repeat the password" placeholder="Repeat the password"></label>
        <button type="button" class="u-btn" id="vnc-pw-set" data-i18n="Save password">Save password</button>
        <button type="button" class="u-btn u-2" id="vnc-pw-clear" data-i18n="Remove password">Remove password</button></div></details>
    </div>
    <p class="u-sub" data-i18n="vnc-note">vnc-note</p>
  </section>
  <div id="vnc-wrap" hidden>
    <div class="vnc-bar">
      <button type="button" id="vnc-full" class="sec" data-i18n-t="Full screen" title="Full screen" aria-label="Full screen">⛶</button>
      <button type="button" id="vnc-kbd" class="sec" data-i18n-t="Keyboard" title="Keyboard" aria-label="Keyboard">⌨</button>
      <button type="button" id="vnc-zfit" class="sec vnc-kbonly" data-i18n-t="Whole picture (1×)" title="Whole picture (1×)">⤢ <span data-i18n="Whole">Whole</span></button>
      <button type="button" id="vnc-mode" class="sec">🖱 <span id="vnc-mode-t"></span></button>
      <button type="button" id="vnc-z1" class="sec" hidden>1:1</button>
      <span class="grow mut" id="vnc-cs"></span>
      <button type="button" id="vnc-more" class="sec vnc-kbonly" data-i18n-t="More" title="More" aria-label="More">…</button>
      <button type="button" id="vnc-disc" class="sec" data-i18n="Disconnect">Disconnect</button>
      <button type="button" id="vnc-x" class="sec vnc-x" data-i18n-t="Close" title="Close" aria-label="Close">×</button>
    </div>
    <div class="vnc-keys" id="vnc-keys" hidden>
      <button type="button" class="sec" data-k="esc">Esc</button><button type="button" class="sec" data-k="tab">Tab</button>
      <button type="button" class="sec" data-k="ctrl">Ctrl</button><button type="button" class="sec" data-k="alt">Alt</button>
      <button type="button" class="sec" data-k="left">←</button><button type="button" class="sec" data-k="up">↑</button>
      <button type="button" class="sec" data-k="down">↓</button><button type="button" class="sec" data-k="right">→</button>
      <button type="button" class="sec" data-k="enter">Enter ⏎</button><button type="button" class="sec" data-k="bksp">⌫</button>
      <button type="button" class="sec" data-k="ctrlc">Ctrl+C</button><button type="button" class="sec" data-k="ctrlv">Ctrl+V</button>
      <button type="button" class="sec" data-k="paste">📋 <span data-i18n="Paste">Paste</span></button>
      <button type="button" class="sec" data-k="fromPi">📋 <span data-i18n="From the Pi">From the Pi</span></button>
    </div>
    <div id="vnc-view"><div id="vnc-screen"></div><div id="vnc-touch" tabindex="-1"></div><div id="vnc-cur" hidden></div></div>
    <div id="vnc-clipbox" hidden>
      <div class="mut" id="vnc-clip-msg"></div>
      <textarea id="vnc-clip-ta" autocapitalize="off" autocomplete="off" spellcheck="false"></textarea>
      <div class="vnc-row"><button type="button" id="vnc-clip-send" data-i18n="Type it on the Pi">Type it on the Pi</button>
        <button type="button" class="sec" id="vnc-clip-close" data-i18n="Close">Close</button></div>
    </div>
    <textarea id="vnc-in" autocapitalize="off" autocomplete="off" autocorrect="off" spellcheck="false" aria-label="Keyboard"></textarea>
  </div>
</main>
<script>
/*COMMON*/
/*VNCDE*/
/*VNCJS*/
initAppearance().then(() => { document.querySelectorAll("[data-i18n-t]").forEach(e => { e.title = e.ariaLabel = t(e.dataset.i18nT); }); vncInit(); });
</script></body></html>"""

VNC_PAGE_JS = r"""
// 639zzzzzzzzzzzzb: Pi screen (VNC) - noVNC (window.MWRFB from /vnc/novnc.js) + own gestures, keyboard and clipboard
const V = {s: null, rfb: null, Z: 1, tx: 0, ty: 0, mode: "direct", kbd: false, clip: "", ctrl: false, alt: false, cx: 0, cy: 0, poll: null,
  ux: 0.5, uy: 0.5, atx: 0, aty: 0, kbc: false, kbPad: 0, kbPrev: null, kbT: 0, kbFill: false};   // ux/uy: the Pi pointer (share of the picture); kbc: keyboard open on a touch device
const KS = {esc: 0xff1b, tab: 0xff09, left: 0xff51, up: 0xff52, right: 0xff53, down: 0xff54, enter: 0xff0d, bksp: 0xff08, del: 0xffff,
  home: 0xff50, end: 0xff57, pgup: 0xff55, pgdn: 0xff56, ctrl: 0xffe3, alt: 0xffe9, shift: 0xffe1, meta: 0xffeb};
const KEYMAP = {Escape: "esc", Tab: "tab", ArrowLeft: "left", ArrowUp: "up", ArrowRight: "right", ArrowDown: "down", Enter: "enter",
  Backspace: "bksp", Delete: "del", Home: "home", End: "end", PageUp: "pgup", PageDown: "pgdn"};
const SENT = "__";                                     // iOS fires no event for ⌫ in an empty field: two characters stay inside
const say = (s, cls) => { const m = $("#vnc-msg"); m.hidden = !s; m.textContent = s || ""; m.className = "vnc-msg" + (cls ? " " + cls : ""); };
const api = b => b ? post("/api/vnc", Object.assign({lang: LANG}, b)) : fetch("/api/vnc?lang=" + LANG, {cache: "no-store"}).then(r => r.json()).catch(() => ({ok: false}));
function ksym(ch) { const c = ch.codePointAt(0); if (ch === "\n" || ch === "\r") return KS.enter; if (ch === "\t") return KS.tab;
  if (c < 0x20) return 0; return c < 0x100 ? c : (0x01000000 | c); }
function key(ks, down) { if (V.rfb && ks) V.rfb.sendKey(ks, null, down); }
function press(ks) {                                   // with the sticky Ctrl / Alt of the key bar
  const m = []; if (V.ctrl) m.push(KS.ctrl); if (V.alt) m.push(KS.alt);
  m.forEach(x => key(x, true)); key(ks); m.slice().reverse().forEach(x => key(x, false));
  if (m.length) { V.ctrl = V.alt = false; paintMods(); } }
function combo(mods, ks) { mods.forEach(x => key(x, true)); key(ks); mods.slice().reverse().forEach(x => key(x, false)); }
function paintMods() { document.querySelectorAll('#vnc-keys [data-k="ctrl"],#vnc-keys [data-k="alt"]').forEach(b => b.classList.toggle("on", !!V[b.dataset.k])); }
async function typeText(s) {                           // as typed characters (umlauts as their keysym), in small portions
  s = String(s || "").replace(/\r\n/g, "\n"); if (s.length > 4000) { say(t("Only the first 4000 characters are typed."), "warn"); s = s.slice(0, 4000); }
  const cs = Array.from(s);
  for (let i = 0; i < cs.length; i++) { const k = ksym(cs[i]); if (k) press(k); if (i % 40 === 39) await sleep(25); } }
// ---- state of the page ----
function paint(s) {
  V.s = s; const bl = $("#vnc-block"); bl.hidden = !s.blocked; bl.textContent = s.blocked ? "⛔ " + s.blocked : "";
  const on = $("#vnc-on"); on.checked = !!s.on; on.disabled = !!s.blocked;
  const st = []; st.push(s.on ? (s.listening ? "✅ " + t("VNC is running") + " (" + s.prog + ", 127.0.0.1:" + s.port + ")" : "⏳ " + t("VNC is starting…")) : "⚪ " + t("VNC is off"));
  if (s.conns) st.push("👁 " + s.conns + " " + t("connected"));
  $("#vnc-st").textContent = st.join(" · ");
  const h = []; let inst = "";
  if (!s.session) h.push(t("vnc-no-desktop"));
  else if (!s.have) { h.push(t("The VNC program is missing:") + " " + s.prog + "\n" + t("vnc-missing")); inst = s.prog; }
  if (s.system_vnc) h.push(t("vnc-system-open"));
  if (s.err) h.push("⚠ " + s.err);
  const hi = $("#vnc-hint"); hi.hidden = !h.length; hi.textContent = h.join("\n\n");
  $("#vnc-inst").hidden = !inst || !!s.blocked || (s.job && s.job.state === "running");
  $("#vnc-inst-b").textContent = "⬇ " + t("Install") + " " + inst; $("#vnc-inst-b").dataset.pkg = inst;
  const j = s.job || {}; const jb = $("#vnc-job"); jb.hidden = !j.state; jb.textContent = j.state ? ((j.state === "running" ? "⏳ " : j.ok ? "✅ " : "⚠ ") + (j.msg || t("installing…")) + "\n" + (j.lines || []).join("\n")) : "";
  $("#vnc-pw-st").textContent = s.pw_set ? t("set") : t("not set");
  $("#vnc-pw-clear").hidden = !s.pw_set;
  const can = s.on && s.listening && !s.blocked;
  $("#vnc-conn-row").hidden = !can || !!V.rfb; $("#vnc-pw").hidden = !s.pw_set;
}
async function refresh() { const s = await api(); if (s && s.ok !== false) paint(s); return s; }
// ---- noVNC ----
function loadNoVNC() {
  if (window.MWRFB) return Promise.resolve(window.MWRFB);
  return new Promise((ok, bad) => { const to = setTimeout(() => bad(new Error("timeout")), 20000);
    window.addEventListener("mwrfb", () => { clearTimeout(to); ok(window.MWRFB); }, {once: true});
    const sc = document.createElement("script"); sc.type = "module"; sc.src = "/vnc/novnc.js?v=" + ((V.s && V.s.js) || "1");
    sc.onerror = () => { clearTimeout(to); bad(new Error("load")); }; document.head.appendChild(sc); }); }
function canvas() { return $("#vnc-screen canvas"); }
async function connect() {
  say("⏳ " + t("connecting…"));
  const r = await api({action: "ticket", pw: $("#vnc-pw").value});
  if (!r.ok || !r.ticket) { say("⚠ " + (r.error || t("connection")), "bad"); return; }
  $("#vnc-pw").value = "";
  let RFB; try { RFB = await loadNoVNC(); } catch (e) { say("⚠ " + t("noVNC could not be loaded (browser too old?)"), "bad"); return; }
  const url = (location.protocol === "https:" ? "wss://" : "ws://") + location.host + "/vnc/ws?t=" + encodeURIComponent(r.ticket);
  $("#vnc-wrap").hidden = false; $("#vnc-conn-row").hidden = true;
  const rfb = new RFB($("#vnc-screen"), url, {wsProtocols: ["binary"]});
  V.rfb = rfb; rfb.scaleViewport = true; rfb.resizeSession = false; rfb.focusOnClick = false; rfb.showDotCursor = false;
  rfb.addEventListener("connect", () => { say(""); $("#vnc-cs").textContent = "● " + t("connected"); zoomTo(1); centerCur(); if (!V.kbd) rfb.focus({preventScroll: true});
    const c = canvas(); if (c && window.ResizeObserver) { if (V.ro) V.ro.disconnect(); V.ro = new ResizeObserver(() => { if (V.kbc) kbLayout(); }); V.ro.observe(c); } });  // noVNC scales the picture after a resize
  rfb.addEventListener("disconnect", e => { const clean = e.detail && e.detail.clean; V.rfb = null; $("#vnc-screen").textContent = "";
    $("#vnc-cs").textContent = ""; if (V.kbc) kbdOn(false); leaveFull(); $("#vnc-wrap").hidden = true; say(clean ? t("Disconnected.") : "⚠ " + t("The connection was lost."), clean ? "" : "warn"); refresh(); });
  rfb.addEventListener("clipboard", e => { V.clip = (e.detail && e.detail.text) || ""; });     // only kept in this page, never sent anywhere else
  rfb.addEventListener("credentialsrequired", () => { rfb.disconnect(); say("⚠ " + t("The VNC service asks for its own password. Switch VNC off and on again."), "warn"); });
  rfb.addEventListener("securityfailure", () => say("⚠ " + t("The VNC service refused the connection."), "bad"));
  setTimeout(() => { const w = $("#vnc-wrap"); if (w.scrollIntoView) w.scrollIntoView({block: "start", behavior: "smooth"}); }, 50);
}
function disconnect() { if (V.rfb) V.rfb.disconnect(); }
// ---- zoom of the view (only here, the Pi does not notice) ----
function applyZ() { const c = canvas(); if (!c) return; const no = V.Z === 1 && !V.tx && !V.ty;
  c.style.transform = no ? "" : "translate(" + V.tx + "px," + V.ty + "px) scale(" + V.Z + ")"; V.atx = no ? 0 : V.tx; V.aty = no ? 0 : V.ty; $("#vnc-z1").hidden = V.Z === 1; }
function clampT() { const c = canvas(); if (!c) return; const w = c.offsetWidth, h = c.offsetHeight;
  if (V.kbc) {                                         // keyboard open: the whole view counts (not only the box of the picture), minus the key overlay
    const r = c.getBoundingClientRect(), v = kbVis(), lx = r.left - V.atx, ly = r.top - V.aty, W = w * V.Z, H = h * V.Z;
    V.tx = W <= v.r - v.l ? (v.l + v.r - W) / 2 - lx : Math.min(v.l - lx, Math.max(v.r - W - lx, V.tx));
    V.ty = H <= v.b - v.t ? (v.t + v.b - H) / 2 - ly : Math.min(v.t - ly, Math.max(v.b - H - ly, V.ty)); return; }
  V.tx = Math.min(0, Math.max((1 - V.Z) * w, V.tx)); V.ty = Math.min(0, Math.max((1 - V.Z) * h, V.ty)); }
function zoomAt(px, py, z) { const c = canvas(); if (!c) return; z = Math.max(1, Math.min(5, z)); const r = c.getBoundingClientRect();
  V.tx += (px - r.left) * (1 - z / V.Z); V.ty += (py - r.top) * (1 - z / V.Z); V.Z = z; clampT(); applyZ(); }
function zoomTo(z) { V.Z = z; V.tx = V.ty = 0; applyZ(); }
// ---- keyboard open on a phone / iPad: one thin bar, keys over the picture, the picture zooms and follows the pointer of the Pi ----
function kbVis() { const r = viewRect(); return {l: r.left, t: r.top, r: r.right, b: r.bottom - (V.kbc ? V.kbPad : 0)}; }
function kbZoom() { let z = NaN; try { z = parseFloat(localStorage.getItem("mw-vnc-kbzoom")); } catch (e) {}
  V.kbFill = !(z >= 1 && z <= 5) && innerWidth > innerHeight;   // 21.12.2026 20:09: first time across = fill the width (instead of 2×)
  return z >= 1 && z <= 5 ? z : 2; }
function kbSave() { if (!V.kbc) return; try { localStorage.setItem("mw-vnc-kbzoom", String(Math.round(V.Z * 10) / 10)); } catch (e) {} }
function syncCur() { const c = canvas(); if (V.mode !== "touchpad" || !c) return; const r = c.getBoundingClientRect();
  V.cx = r.left + V.ux * r.width; V.cy = r.top + V.uy * r.height; paintCur(); }
function kbFollow(center) {                            // the pointer of the Pi stays in the visible part (above keys and keyboard)
  const c = canvas(); if (!V.kbc || !c) return; const r = c.getBoundingClientRect(), v = kbVis();
  const x = r.left - V.atx + V.tx + V.ux * c.offsetWidth * V.Z, y = r.top - V.aty + V.ty + V.uy * c.offsetHeight * V.Z;
  const mx = Math.min(60, (v.r - v.l) / 4), my = Math.min(40, (v.b - v.t) / 4); let dx = 0, dy = 0;
  if (center) { dx = (v.l + v.r) / 2 - x; dy = (v.t + v.b) / 2 - y; }
  else { if (x < v.l + mx) dx = v.l + mx - x; else if (x > v.r - mx) dx = v.r - mx - x;
    if (y < v.t + my) dy = v.t + my - y; else if (y > v.b - my) dy = v.b - my - y; }
  V.tx += dx; V.ty += dy; clampT(); applyZ(); syncCur(); }
function kbLayout() { const w = $("#vnc-wrap"); if (!V.kbc) return;
  w.style.setProperty("--vnc-kbb", Math.max(0, w.getBoundingClientRect().bottom - viewRect().bottom) + "px");
  V.kbPad = $("#vnc-keys").offsetHeight || 0; const c = canvas();
  if (V.kbFill && Date.now() < V.kbT && c && c.offsetWidth) V.Z = Math.max(1, Math.min(5, viewRect().width / c.offsetWidth));
  kbFollow(Date.now() < V.kbT); }
// ---- mouse to noVNC: synthetic events on its canvas (coordinates corrected for the zoom) ----
function mev(type, x, y, buttons, button) { const c = canvas(); if (!c || !V.rfb) return; const r = c.getBoundingClientRect();
  const ev = new MouseEvent(type, {clientX: r.left + (x - r.left) / V.Z, clientY: r.top + (y - r.top) / V.Z, button: button || 0, buttons: buttons, bubbles: true, cancelable: true, view: window});
  if (type !== "mouseup" && r.width && r.height) { V.ux = Math.max(0, Math.min(1, (x - r.left) / r.width)); V.uy = Math.max(0, Math.min(1, (y - r.top) / r.height)); }
  // noVNC catches the mouse after a press (a layer over the page, «noVNC_mouse_capture_elem») and lets it go only when that layer
  // sees the release - a release sent straight to the canvas would leave the layer lying over the page (touch and buttons dead)
  const cap = document.getElementById("noVNC_mouse_capture_elem");
  if (type === "mouseup" && cap && cap.style.display !== "none" && document.captureElement === c) cap.dispatchEvent(ev); else c.dispatchEvent(ev);
  if (V.kbc && V.mode === "touchpad" && type === "mousemove") kbFollow(false); }
function wev(x, y, dx, dy) { const c = canvas(); if (!c || !V.rfb) return; const r = c.getBoundingClientRect();
  c.dispatchEvent(new WheelEvent("wheel", {clientX: r.left + (x - r.left) / V.Z, clientY: r.top + (y - r.top) / V.Z, deltaX: dx, deltaY: dy, deltaMode: 0, bubbles: true, cancelable: true})); }
function click(x, y, right) { mev("mousemove", x, y, 0); mev("mousedown", x, y, right ? 2 : 1, right ? 2 : 0); mev("mouseup", x, y, 0, right ? 2 : 0); }
function keepFocus() { if (V.kbd) { const i = $("#vnc-in"); if (document.activeElement !== i) i.focus({preventScroll: true}); } else if (V.rfb) V.rfb.focus({preventScroll: true}); }
// ---- touchpad cursor ----
function viewRect() { return $("#vnc-view").getBoundingClientRect(); }
function centerCur() { const r = viewRect(); V.cx = r.left + r.width / 2; V.cy = r.top + r.height / 2; paintCur(); }
function paintCur() { const cu = $("#vnc-cur"); cu.hidden = V.mode !== "touchpad" || !V.rfb; if (cu.hidden) return; const r = viewRect();
  const c = canvas(), cr = c ? c.getBoundingClientRect() : r;
  V.cx = Math.max(Math.max(r.left, cr.left), Math.min(Math.min(r.right, cr.right) - 1, V.cx));
  V.cy = Math.max(Math.max(r.top, cr.top), Math.min(Math.min(r.bottom - (V.kbc ? V.kbPad : 0), cr.bottom) - 1, V.cy));
  cu.style.left = (V.cx - r.left) + "px"; cu.style.top = (V.cy - r.top) + "px"; }
function paintMode() { $("#vnc-mode-t").textContent = t(V.mode === "touchpad" ? "Touchpad" : "Direct"); paintCur(); }
// ---- gestures: tap = left click, two fingers tap = right click, long press + move = drag, two fingers move = scroll, spread = zoom ----
const G = {n: 0, t0: 0, x0: 0, y0: 0, lx: 0, ly: 0, moved: false, lp: null, drag: false, two: null, max: 0};
function pts(e) { return Array.from(e.touches).map(p => ({x: p.clientX, y: p.clientY})); }
function mid(p) { return {x: (p[0].x + p[1].x) / 2, y: (p[0].y + p[1].y) / 2, d: Math.hypot(p[0].x - p[1].x, p[0].y - p[1].y)}; }
function at(x, y) { return V.mode === "touchpad" ? [V.cx, V.cy] : [x, y]; }
function tStart(e) { e.preventDefault(); const p = pts(e); G.max = Math.max(G.max, p.length);
  if (p.length === 1 && G.n === 0) { G.t0 = Date.now(); G.x0 = G.lx = p[0].x; G.y0 = G.ly = p[0].y; G.moved = false; G.drag = false; G.two = null; G.max = 1;
    clearTimeout(G.lp); G.lp = setTimeout(() => { if (G.moved || G.n !== 1) return; G.drag = true; if (navigator.vibrate) try { navigator.vibrate(15); } catch (x) {}
      const [x, y] = at(G.x0, G.y0); mev("mousemove", x, y, 0); mev("mousedown", x, y, 1, 0); }, 450); }
  if (p.length === 2) { clearTimeout(G.lp); if (G.drag) { const [x, y] = at(G.lx, G.ly); mev("mouseup", x, y, 0, 0); G.drag = false; }
    const m = mid(p); G.two = {x: m.x, y: m.y, d: m.d, kind: "", acc: 0, t0: Date.now(), z0: V.Z}; }
  G.n = p.length; }
function tMove(e) { e.preventDefault(); const p = pts(e);
  if (p.length === 1 && !G.two) { const x = p[0].x, y = p[0].y, dx = x - G.lx, dy = y - G.ly; G.lx = x; G.ly = y;
    if (Math.hypot(x - G.x0, y - G.y0) > 10) G.moved = true;
    if (!G.moved && !G.drag && V.mode !== "touchpad") return;          // touchpad: the pointer follows from the first pixel
    if (V.mode === "touchpad") { V.cx += dx * 1.6; V.cy += dy * 1.6; paintCur(); mev("mousemove", V.cx, V.cy, G.drag ? 1 : 0); }
    else if (G.drag) mev("mousemove", x, y, 1);
    else if (V.Z > 1) { V.tx += dx; V.ty += dy; clampT(); applyZ(); }
    else mev("mousemove", x, y, 0);
    return; }
  if (p.length >= 2 && G.two) { const m = mid(p), T = G.two;
    if (!T.kind) { if (Math.abs(m.d - T.d) > 30) T.kind = "zoom"; else if (Math.hypot(m.x - T.x, m.y - T.y) > 12) T.kind = "scroll"; }
    if (T.kind === "zoom") { zoomAt(m.x, m.y, T.z0 * m.d / Math.max(20, T.d)); if (V.Z > 1) { V.tx += m.x - T.x; V.ty += m.y - T.y; clampT(); applyZ(); } T.x = m.x; T.y = m.y; }
    else if (T.kind === "scroll") { const [x, y] = at(m.x, m.y); wev(x, y, -(m.x - T.x) * 2, -(m.y - T.y) * 2); T.x = m.x; T.y = m.y; } } }
function tEnd(e) { e.preventDefault(); const left = e.touches.length; clearTimeout(G.lp);
  if (left === 0) {
    if (G.two) { if (G.two.kind === "zoom") kbSave(); if (!G.two.kind && G.max === 2 && Date.now() - G.two.t0 < 400) { const [x, y] = at(G.two.x, G.two.y); click(x, y, true); } }
    else if (G.drag) { const [x, y] = at(G.lx, G.ly); mev("mouseup", x, y, 0, 0); }
    else if (!G.moved && Date.now() - G.t0 < 450) { const [x, y] = at(G.x0, G.y0); click(x, y, false); }
    G.n = 0; G.two = null; G.drag = false; G.max = 0; keepFocus(); return; }
  G.n = left; }
// ---- the mouse of a PC / iPad with trackpad: straight through (corrected for the zoom) ----
function mouse(e) { if (e.pointerType === "touch" || e.sourceCapabilities && e.sourceCapabilities.firesTouchEvents) return; e.preventDefault();
  const ty = {pointerdown: "mousedown", pointerup: "mouseup", pointermove: "mousemove"}[e.type]; if (!ty) return;
  if (ty === "mousedown") { try { $("#vnc-touch").setPointerCapture(e.pointerId); } catch (x) {} keepFocus(); }
  if (V.mode === "touchpad" && V.rfb) { V.cx = e.clientX; V.cy = e.clientY; paintCur(); }
  mev(ty, e.clientX, e.clientY, e.buttons, e.button); }
// ---- keyboard of the phone: a hidden field ----
function kbdOn(on) { V.kbd = on; $("#vnc-keys").hidden = !on; $("#vnc-kbd").classList.toggle("on", on); const i = $("#vnc-in");
  const w = $("#vnc-wrap"), cmp = on && matchMedia("(pointer:coarse)").matches;       // the PC keeps its two bars
  if (cmp && !V.kbc) { V.kbPrev = {Z: V.Z, tx: V.tx, ty: V.ty}; V.kbc = true; w.classList.add("vnc-kb"); V.Z = kbZoom(); V.kbT = Date.now() + 1500; }
  else if (!cmp && V.kbc) { kbSave(); V.kbc = false; V.kbPad = 0; w.classList.remove("vnc-kb", "vnc-more"); w.style.removeProperty("--vnc-kbb");
    const p = V.kbPrev || {Z: 1, tx: 0, ty: 0}; V.Z = p.Z; V.tx = p.tx; V.ty = p.ty; applyZ(); }
  if (on) { i.value = SENT; if (matchMedia("(pointer:coarse)").matches) { i.focus({preventScroll: true}); try { i.setSelectionRange(2, 2); } catch (x) {} } }
  else { i.blur(); if (V.rfb) V.rfb.focus({preventScroll: true}); } fitFull(); if (!on) syncCur(); }
function inBefore(e) { const ty = e.inputType || "";
  if (ty === "insertText" || ty === "insertReplacementText" || ty === "insertFromPaste" || ty === "insertCompositionText" && !e.isComposing) {
    const d = e.data || (e.dataTransfer && e.dataTransfer.getData("text")) || ""; if (!d) return; e.preventDefault(); typeText(d); }
  else if (ty === "deleteContentBackward") { e.preventDefault(); press(KS.bksp); }
  else if (ty === "deleteContentForward") { e.preventDefault(); press(KS.del); }
  else if (ty === "insertLineBreak" || ty === "insertParagraph") { e.preventDefault(); press(KS.enter); } }
function inInput() { const i = $("#vnc-in"), v = i.value;                      // what beforeinput could not stop (dictation, IME)
  if (v.startsWith(SENT)) { if (v.length > SENT.length) typeText(v.slice(SENT.length)); }
  else if (v.length < SENT.length) { for (let k = v.length; k < SENT.length; k++) press(KS.bksp); }
  else typeText(v);
  i.value = SENT; try { i.setSelectionRange(2, 2); } catch (x) {} }
function inKey(e) { if (e.isComposing || e.key === "Process" || e.key === "Unidentified") return;
  const sp = KEYMAP[e.key]; const mods = []; if (e.ctrlKey) mods.push(KS.ctrl); if (e.altKey) mods.push(KS.alt); if (e.metaKey) mods.push(KS.meta);
  if (sp && sp !== "bksp" && sp !== "enter" || (sp && mods.length)) { e.preventDefault(); if (mods.length) combo(mods, KS[sp]); else press(KS[sp]); return; }
  if (e.key.length === 1 && mods.length) { e.preventDefault(); combo(e.shiftKey ? mods.concat([KS.shift]) : mods, ksym(e.key.toLowerCase())); } }
// ---- clipboard both ways (text only; never logged, never stored) ----
function clipBox(msg, text, forPi) { const b = $("#vnc-clipbox"); b.hidden = false; b.dataset.dir = forPi ? "pi" : "phone";
  $("#vnc-clip-msg").textContent = msg; const ta = $("#vnc-clip-ta"); ta.value = text || ""; $("#vnc-clip-send").hidden = !forPi;
  setTimeout(() => { ta.focus(); if (!forPi) ta.select(); }, 30); fitFull(); }
async function sendToPi(text) { if (!V.rfb || !text) return; try { V.rfb.clipboardPasteFrom(text); } catch (e) {}
  await typeText(text); toast("📋 " + t("Typed on the Pi") + " (" + Array.from(text).length + ")"); }
async function pasteFromPhone() {
  if (navigator.clipboard && navigator.clipboard.readText) {
    try { const s = await navigator.clipboard.readText(); if (s) { await sendToPi(s); return; } } catch (e) {} }
  clipBox(t("vnc-paste-fallback"), "", true); }
async function copyFromPi() {
  if (!V.clip) { clipBox(t("vnc-clip-empty"), "", false); return; }
  if (navigator.clipboard && navigator.clipboard.writeText) { try { await navigator.clipboard.writeText(V.clip); toast("📋 " + t("Copied to this device")); return; } catch (e) {} }
  clipBox(t("vnc-copy-fallback"), V.clip, false); }
// ---- full screen: the real one (iPad, PC) or the pseudo one (iPhone: everything except the Pi picture hidden) ----
function isFull() { return !!(document.fullscreenElement || document.webkitFullscreenElement || document.body.classList.contains("vnc-full")); }
function fitFull() { const vv = window.visualViewport; document.documentElement.style.setProperty("--vnc-h", vv ? vv.height + "px" : "100dvh");
  if ((document.body.classList.contains("vnc-full") || V.kbc) && vv) $("#vnc-wrap").style.top = vv.offsetTop + "px"; else $("#vnc-wrap").style.top = "";
  kbLayout(); }
function enterFull() { const w = $("#vnc-wrap"), rq = w.requestFullscreen || w.webkitRequestFullscreen;
  const pseudo = () => { document.body.classList.add("vnc-full"); window.scrollTo(0, 0); fitFull(); };
  if (rq && (document.fullscreenEnabled || document.webkitFullscreenEnabled)) { try { const p = rq.call(w); if (p && p.catch) p.catch(pseudo); } catch (e) { pseudo(); } }
  else pseudo(); }
function leaveFull() { document.body.classList.remove("vnc-full"); $("#vnc-wrap").style.top = ""; if (V.kbc) setTimeout(fitFull, 50);
  if (document.fullscreenElement && document.exitFullscreen) document.exitFullscreen().catch(() => {});
  else if (document.webkitFullscreenElement && document.webkitExitFullscreen) document.webkitExitFullscreen(); }
function fsChange() { $("#vnc-wrap").classList.toggle("vnc-fs", !!(document.fullscreenElement || document.webkitFullscreenElement)); $("#vnc-full").classList.toggle("on", isFull()); }
// ---- start ----
function vncInit() {
  try { V.mode = localStorage.getItem("mw-vnc-mode") === "touchpad" ? "touchpad" : "direct"; } catch (e) {}
  paintMode();
  $("#vnc-on").onchange = async () => { const on = $("#vnc-on").checked; say("⏳ " + t(on ? "VNC is starting…" : "VNC is off"));
    const r = await api({action: on ? "on" : "off"}); if (r && r.on !== undefined) paint(r); say(r.ok ? "" : "⚠ " + (r.error || ""), r.ok ? "" : "bad"); if (!on) disconnect(); };
  $("#vnc-inst-b").onclick = async () => { const pk = $("#vnc-inst-b").dataset.pkg; if (!confirm(t("vnc-q-install") + " (" + pk + ")")) return;
    const r = await api({action: "install", pkg: pk}); if (!r.ok) say("⚠ " + (r.error || ""), "bad"); else paint(r); };
  $("#vnc-pw-set").onclick = async () => { const a = $("#vnc-pw1").value, b = $("#vnc-pw2").value;
    if (a !== b) { say("⚠ " + t("The two passwords are different."), "bad"); return; }
    const r = await api({action: "pw", pw: a}); $("#vnc-pw1").value = $("#vnc-pw2").value = ""; say(r.ok ? "✅ " + t("Password saved.") : "⚠ " + (r.error || ""), r.ok ? "" : "bad"); if (r.on !== undefined) paint(r); };
  $("#vnc-pw-clear").onclick = async () => { if (!confirm(t("Remove the VNC password?"))) return; const r = await api({action: "pw", pw: ""}); if (r.on !== undefined) paint(r); };
  $("#vnc-connect").onclick = connect; $("#vnc-pw").onkeydown = e => { if (e.key === "Enter") connect(); };
  $("#vnc-disc").onclick = disconnect;
  $("#vnc-x").onclick = () => { if (isFull()) leaveFull(); else disconnect(); };
  $("#vnc-full").onclick = () => isFull() ? leaveFull() : enterFull();
  $("#vnc-kbd").onclick = () => kbdOn(!V.kbd);
  $("#vnc-z1").onclick = () => zoomTo(1);
  $("#vnc-zfit").onclick = () => { V.Z = 1; V.tx = V.ty = 0; clampT(); applyZ(); kbSave(); syncCur(); };
  $("#vnc-more").onclick = () => { $("#vnc-wrap").classList.toggle("vnc-more"); fitFull(); };
  document.querySelectorAll(".vnc-bar button").forEach(b => b.addEventListener("pointerdown", e => { if (V.kbc) e.preventDefault(); }));   // the phone keyboard stays open
  $("#vnc-mode").onclick = () => { V.mode = V.mode === "direct" ? "touchpad" : "direct"; try { localStorage.setItem("mw-vnc-mode", V.mode); } catch (e) {} if (V.mode === "touchpad") centerCur(); paintMode(); };
  document.querySelectorAll("#vnc-keys [data-k]").forEach(b => { b.addEventListener("pointerdown", e => e.preventDefault());   // keeps the phone keyboard open
    b.onclick = () => { const k = b.dataset.k;
      if (k === "ctrl" || k === "alt") { V[k] = !V[k]; paintMods(); }
      else if (k === "ctrlc") combo([KS.ctrl], 0x63); else if (k === "ctrlv") combo([KS.ctrl], 0x76);
      else if (k === "paste") pasteFromPhone(); else if (k === "fromPi") copyFromPi();
      else press(KS[k]);
      if (k !== "paste" && k !== "fromPi") keepFocus(); }; });
  $("#vnc-clip-send").onclick = async () => { const s = $("#vnc-clip-ta").value; $("#vnc-clipbox").hidden = true; $("#vnc-clip-ta").value = ""; await sendToPi(s); fitFull(); };
  $("#vnc-clip-close").onclick = () => { $("#vnc-clipbox").hidden = true; $("#vnc-clip-ta").value = ""; fitFull(); keepFocus(); };
  const tl = $("#vnc-touch");
  tl.addEventListener("touchstart", tStart, {passive: false}); tl.addEventListener("touchmove", tMove, {passive: false});
  tl.addEventListener("touchend", tEnd, {passive: false}); tl.addEventListener("touchcancel", tEnd, {passive: false});
  ["pointerdown", "pointermove", "pointerup"].forEach(n => tl.addEventListener(n, mouse));
  tl.addEventListener("wheel", e => { e.preventDefault(); wev(e.clientX, e.clientY, e.deltaX, e.deltaY); }, {passive: false});
  tl.addEventListener("contextmenu", e => e.preventDefault());
  ["gesturestart", "gesturechange"].forEach(n => tl.addEventListener(n, e => e.preventDefault()));
  const i = $("#vnc-in"); i.addEventListener("beforeinput", inBefore); i.addEventListener("input", inInput); i.addEventListener("keydown", inKey);
  i.addEventListener("blur", () => { if (V.kbd && !matchMedia("(pointer:coarse)").matches) return; });
  document.addEventListener("fullscreenchange", fsChange); document.addEventListener("webkitfullscreenchange", fsChange);
  if (window.visualViewport) { visualViewport.addEventListener("resize", fitFull); visualViewport.addEventListener("scroll", fitFull); }
  window.addEventListener("resize", () => { if (V.kbc) { fitFull(); return; } if (V.Z !== 1) { clampT(); applyZ(); } paintCur(); });
  refresh(); V.poll = setInterval(() => { if (!document.hidden) refresh(); }, 3000);
  window.MWVNC = V;                                    // for the test (state only)
}
"""


def vnc_page():
    js = "Object.assign(I18N.de, " + json.dumps({k: DE.get(k, k) for k in _HX_VNC}, ensure_ascii=False) + ");"
    return (render_page(VNC_PAGE, "tools").replace("/*VNCDE*/", js, 1).replace("/*VNCJS*/", VNC_PAGE_JS, 1))


# ---- Mehr › Werkzeuge: one entry (a link like «Servos»), Einstellungen › Entwickler: one link --------------------------------------
_VNC_TOOL = ('<a class="tli" data-k="vnc" href="/vnc" style="text-decoration:none;color:inherit"><svg class="tico" viewBox="0 0 24 24" aria-hidden="true">'
             '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4"/><path d="M10 8l4 2-4 2z"/></svg>'
             '<span class="tln"><b data-i18n="Pi screen (VNC)">Pi screen (VNC)</b><span class="tsum" data-i18n="the desktop of the Pi in the browser">'
             'the desktop of the Pi in the browser</span></span><i class="tdot"></i></a>\n  ')
if 'data-k="vnc"' not in TOOLS_PAGE and '<a class="tli" id="t-dev"' in TOOLS_PAGE:
    TOOLS_PAGE = TOOLS_PAGE.replace('<a class="tli" id="t-dev"', _VNC_TOOL + '<a class="tli" id="t-dev"', 1)
    TOOLS_PAGE = TOOLS_PAGE.replace("</body>", "<script>Object.assign(I18N.de, " + json.dumps(
        {"Pi screen (VNC)": "Pi-Bildschirm (VNC)", "the desktop of the Pi in the browser": "der Desktop des Pi im Browser"}, ensure_ascii=False) + ");</script></body>", 1)
_VNC_DEV = '["🔌", "Network view", "/dev"]]'               # 530 devExtras (Einstellungen › Entwickler), after «HP rechnet» (639zu)
if _VNC_DEV in WEB_PAGE and '"/vnc"]' not in WEB_PAGE:
    WEB_PAGE = WEB_PAGE.replace(_VNC_DEV, '["🖥", "Pi screen (VNC)", "/vnc"], ' + _VNC_DEV, 1)
    WEB_PAGE = WEB_PAGE.replace("</body>", "<script>Object.assign(I18N.de, " + json.dumps({"Pi screen (VNC)": "Pi-Bildschirm (VNC)"}, ensure_ascii=False)
                                + ");</script></body>", 1)


# ---- the manual: one paragraph at the end of «System & network» ---------------------------------------------------------------
HELP_VNC = {
    "de": '<p id="vnc-help"><b>🖥 Pi-Bildschirm (VNC) (Mehr → Werkzeuge oder Einstellungen → Entwickler, nur Administrator):</b> zeigt den Desktop des Pi im Browser und bedient ihn mit Finger, Maus und Tastatur. Schalter «VNC ein» (ab Werk aus): MoveEye startet einen eigenen VNC-Dienst (wayvnc unter Wayland, x11vnc unter X11) nur auf dem Pi selbst (127.0.0.1) – der Weg geht immer über MoveEye und dessen Anmeldung, kein Port ist offen. Braucht ein Web-Passwort; ein eigenes VNC-Passwort kann dazu (nur ein Hash wird gespeichert). Fehlt das Programm, installiert es ein Knopf (mit Rückfrage); läuft kein Desktop (Raspberry Pi OS Lite, Konsole), sagt die Seite, was zu tun ist. Ist der Pi-eigene VNC-Dienst (raspi-config) offen im Netz, kommt ein Hinweis – für MoveEye braucht es ihn nicht. <b>Bedienen:</b> Tippen = Linksklick, zwei Finger tippen = Rechtsklick, lange drücken und ziehen = Ziehen / Markieren, zwei Finger wischen = Scrollen, zwei Finger spreizen = Zoomen (1:1 zurück). «🖱 Direkt / Touchpad»: im Touchpad-Modus bewegt der Finger einen Zeiger (genauer auf dem iPhone). ⌨ öffnet die Tastatur mit Sondertasten (Esc, Tab, Ctrl, Alt, Pfeile, Enter, Ctrl+C, Ctrl+V). Ist die Tastatur auf Handy oder iPad offen, werden die Leisten zu einer schmalen Zeile (⌨, «⤢ Ganz» = ganzes Bild 1×, «…» für Vollbild und Direkt / Touchpad, Trennen, ×), die Sondertasten liegen halbdurchsichtig über dem unteren Bildrand, und das Bild zoomt auf die Stelle des Zeigers und folgt ihm (beim ersten Mal 2×, danach die zuletzt gewählte Stufe – pro Gerät gemerkt, ändern mit zwei Fingern, höchstens 5×). Tastatur zu = Ansicht wie vorher. <b>Zwischenablage:</b> «📋 Einfügen» gibt den Text der Handy-Zwischenablage auf dem Pi ein, «📋 Vom Pi» kopiert die Zwischenablage des Pi aufs Handy (nur Text; geht das nicht – z. B. ohne https –, erscheint ein Feld zum Hineinkleben / Kopieren). ⛶ Vollbild (iPhone: alles ausser dem Pi-Bild verschwindet; als App auf dem Home-Bildschirm randlos), × beendet es. Im Protokoll steht, wer VNC ein- und ausschaltet und sich verbindet – nie ein Passwort, nie die Zwischenablage. Im Pi-Fenster gibt es das bewusst nicht (dort sitzt man schon am Pi). Anzeige: noVNC (MPL-2.0).</p>',
    "en": '<p id="vnc-help"><b>🖥 Pi screen (VNC) (More → Tools or Settings → Developer, administrator only):</b> shows the desktop of the Pi in the browser and lets you use it with finger, mouse and keyboard. Switch «VNC on» (off by default): MoveEye starts its own VNC service (wayvnc under Wayland, x11vnc under X11) only on the Pi itself (127.0.0.1) – the way always goes through MoveEye and its login, no port is open. Needs a web password; an own VNC password can be added (only a hash is stored). If the program is missing, a button installs it (with a question); if no desktop runs (Raspberry Pi OS Lite, console), the page says what to do. If the Pi\'s own VNC service (raspi-config) is open in the network, a hint appears – MoveEye does not need it. <b>Use:</b> tap = left click, tap with two fingers = right click, long press and drag = drag / select, swipe with two fingers = scroll, spread two fingers = zoom (1:1 back). «🖱 Direct / Touchpad»: in touchpad mode the finger moves a pointer (more precise on the iPhone). ⌨ opens the keyboard with special keys (Esc, Tab, Ctrl, Alt, arrows, Enter, Ctrl+C, Ctrl+V). While the keyboard is open on a phone or iPad, the bars become one thin line (⌨, «⤢ Whole» = whole picture 1×, «…» for full screen and Direct / Touchpad, Disconnect, ×), the special keys lie half-transparent over the bottom edge of the picture, and the picture zooms to the place of the pointer and follows it (2× the first time, then the last level chosen – remembered per device, change it with two fingers, at most 5×). Keyboard closed = the view as before. <b>Clipboard:</b> «📋 Paste» types the text of the phone\'s clipboard on the Pi, «📋 From the Pi» copies the Pi\'s clipboard to the phone (text only; if that is not possible – e.g. without https – a field to paste into / copy from appears). ⛶ full screen (iPhone: everything except the Pi picture disappears; borderless as an app on the home screen), × ends it. The log shows who switches VNC on and off and connects – never a password, never the clipboard. The Pi window has none of this on purpose (there you already sit at the Pi). Viewer: noVNC (MPL-2.0).</p>',
    "fr": '<p id="vnc-help"><b>🖥 Écran du Pi (VNC) (Plus → Outils ou Réglages → Développeur, administrateur seulement) :</b> montre le bureau du Pi dans le navigateur et permet de l’utiliser au doigt, à la souris et au clavier. Interrupteur «VNC activé» (désactivé par défaut) : MoveEye démarre son propre service VNC (wayvnc sous Wayland, x11vnc sous X11) seulement sur le Pi lui-même (127.0.0.1) – le chemin passe toujours par MoveEye et sa connexion, aucun port n’est ouvert. Nécessite un mot de passe web ; un mot de passe VNC propre peut s’y ajouter (seul un hachage est enregistré). Si le programme manque, un bouton l’installe (avec confirmation) ; si aucun bureau ne tourne (Raspberry Pi OS Lite, console), la page dit quoi faire. Si le service VNC propre du Pi (raspi-config) est ouvert dans le réseau, un avis apparaît – MoveEye n’en a pas besoin. <b>Utilisation :</b> toucher = clic gauche, toucher à deux doigts = clic droit, appui long et glisser = glisser / sélectionner, glisser à deux doigts = défiler, écarter deux doigts = zoomer (1:1 pour revenir). «🖱 Direct / Pavé tactile» : en mode pavé tactile, le doigt déplace un pointeur (plus précis sur l’iPhone). ⌨ ouvre le clavier avec des touches spéciales (Échap, Tab, Ctrl, Alt, flèches, Entrée, Ctrl+C, Ctrl+V). Quand le clavier est ouvert sur le portable ou l’iPad, les barres deviennent une seule ligne étroite (⌨, «⤢ Tout» = image entière 1×, «…» pour le plein écran et Direct / Pavé tactile, Déconnecter, ×), les touches spéciales sont semi-transparentes sur le bord inférieur de l’image, et l’image zoome sur l’endroit du pointeur et le suit (2× la première fois, ensuite le dernier niveau choisi – mémorisé par appareil, à changer avec deux doigts, au plus 5×). Clavier fermé = la vue d’avant. <b>Presse-papiers :</b> «📋 Coller» tape le texte du presse-papiers du portable sur le Pi, «📋 Du Pi» copie le presse-papiers du Pi sur le portable (texte seulement ; si ce n’est pas possible – p. ex. sans https –, un champ pour coller / copier apparaît). ⛶ plein écran (iPhone : tout sauf l’image du Pi disparaît ; sans bord comme app sur l’écran d’accueil), × le termine. Le journal indique qui active et désactive VNC et se connecte – jamais un mot de passe, jamais le presse-papiers. La fenêtre sur le Pi n’a volontairement pas cela (on est déjà devant le Pi). Affichage : noVNC (MPL-2.0).</p>',
    "it": '<p id="vnc-help"><b>🖥 Schermo del Pi (VNC) (Altro → Strumenti o Impostazioni → Sviluppatore, solo amministratore):</b> mostra il desktop del Pi nel browser e permette di usarlo con dito, mouse e tastiera. Interruttore «VNC attivo» (disattivato di fabbrica): MoveEye avvia un proprio servizio VNC (wayvnc con Wayland, x11vnc con X11) solo sul Pi stesso (127.0.0.1) – la via passa sempre da MoveEye e dal suo accesso, nessuna porta è aperta. Serve una password web; si può aggiungere una propria password VNC (si salva solo un hash). Se il programma manca, un pulsante lo installa (con conferma); se non gira nessun desktop (Raspberry Pi OS Lite, console), la pagina dice cosa fare. Se il servizio VNC proprio del Pi (raspi-config) è aperto nella rete, appare un avviso – a MoveEye non serve. <b>Uso:</b> toccare = clic sinistro, toccare con due dita = clic destro, premere a lungo e trascinare = trascinare / selezionare, scorrere con due dita = scorrere, allargare due dita = zoom (1:1 per tornare). «🖱 Diretto / Touchpad»: in modalità touchpad il dito muove un puntatore (più preciso sull’iPhone). ⌨ apre la tastiera con tasti speciali (Esc, Tab, Ctrl, Alt, frecce, Invio, Ctrl+C, Ctrl+V). Con la tastiera aperta su telefono o iPad, le barre diventano una sola riga sottile (⌨, «⤢ Tutto» = immagine intera 1×, «…» per lo schermo intero e Diretto / Touchpad, Scollegare, ×), i tasti speciali stanno semitrasparenti sul bordo inferiore dell’immagine, e l’immagine si ingrandisce sul punto del puntatore e lo segue (2× la prima volta, poi l’ultimo livello scelto – memorizzato per dispositivo, da cambiare con due dita, al massimo 5×). Tastiera chiusa = la vista di prima. <b>Appunti:</b> «📋 Incolla» digita sul Pi il testo degli appunti del telefono, «📋 Dal Pi» copia gli appunti del Pi sul telefono (solo testo; se non è possibile – p. es. senza https – appare un campo per incollare / copiare). ⛶ schermo intero (iPhone: tutto tranne l’immagine del Pi scompare; senza bordi come app sulla schermata Home), × lo termina. Il registro mostra chi attiva e disattiva VNC e si collega – mai una password, mai gli appunti. La finestra sul Pi di proposito non ha questo (lì si è già davanti al Pi). Visualizzazione: noVNC (MPL-2.0).</p>',
    "rm": '<p id="vnc-help"><b>🖥 Visur dal Pi (VNC) (Dapli → Utensils u Parameters → Sviluppader, mo administratur):</b> mussa il desktop dal Pi en il navigatur e lascha duvrar el cun il det, la mieur e la tastatura. Cuntact «VNC activà» (da fabrica deactivà): MoveEye avia in agen servetsch VNC (wayvnc sut Wayland, x11vnc sut X11) mo sin il Pi sez (127.0.0.1) – la via va adina tras MoveEye e ses login, nagin port è avert. Dovra in pled-clav web; in agen pled-clav VNC po vegnir tiers (mo in hash vegn memorisà). Sch’il program manca, l’installescha in buttun (cun dumonda); sche nagin desktop na lavura (Raspberry Pi OS Lite, consola), di la pagina tge far. Sch’il servetsch VNC dal Pi (raspi-config) è avert en la rait, cumpara in avis – MoveEye na dovra betg el. <b>Duvrar:</b> tutgar = clic sanester, tutgar cun dus dets = clic dretg, smatgar ditg e trair = trair / marcar, stritgar cun dus dets = rullar, derasar dus dets = zoom (1:1 enavos). «🖱 Direct / Touchpad»: en il modus touchpad mova il det in mussader (pli exact sin l’iPhone). ⌨ avra la tastatura cun tastas spezialas (Esc, Tab, Ctrl, Alt, frizzas, Enter, Ctrl+C, Ctrl+V). Sche la tastatura è averta sin il telefonin u l’iPad, daventan las strivlas ina suletta lingia stretga (⌨, «⤢ Tut» = maletg entir 1×, «…» per il visur entir e Direct / Touchpad, Separar, ×), las tastas spezialas èn mez transparentas sur l’ur sut dal maletg, ed il maletg zooma sin il lieu dal mussader e suonda el (2× l’emprima giada, lura il davos stgalim tschernì – memorisà per apparat, midar cun dus dets, maximalmain 5×). Tastatura serrada = la vista sco avant. <b>Memoria intermediara:</b> «📋 Encollar» tippa il text da la memoria intermediara dal telefonin sin il Pi, «📋 Dal Pi» copiescha la memoria intermediara dal Pi sin il telefonin (mo text; sch’quai na va betg – p. ex. senza https –, cumpara in champ per encollar / copiar). ⛶ visur entir (iPhone: tut auter ch’il maletg dal Pi svanescha; senza ur sco app sin il visur da partenza), × al terminescha. En il protocol stat tgi che activescha e deactivescha VNC e sa collia – mai in pled-clav, mai la memoria intermediara. La fanestra sin il Pi n’ha apposta betg quai (là è ins gia tar il Pi). Visualisaziun: noVNC (MPL-2.0).</p>',
}


def _help_vnc(doc, lang):
    i = doc.find('<section id="system"')
    if i < 0 or 'id="vnc-help"' in doc:
        return doc
    j = doc.find("</section>", i)
    return doc[:j] + HELP_VNC[lang] + doc[j:] if j >= 0 else doc


_hp_en_vnc = HELP_PAGE.find('<div lang="en">')
if _hp_en_vnc > 0:
    HELP_PAGE = _help_vnc(HELP_PAGE[:_hp_en_vnc], "de") + _help_vnc(HELP_PAGE[_hp_en_vnc:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_vnc(HELP_X[_L], _L)


# ---- texts (de / fr / it / rm; the key is the English text) ---------------------------------------------------------------------
_HX_VNC = {
    "Pi screen (VNC)": ("Pi-Bildschirm (VNC)", "Écran du Pi (VNC)", "Schermo del Pi (VNC)", "Visur dal Pi (VNC)"),
    "the desktop of the Pi in the browser": ("der Desktop des Pi im Browser", "le bureau du Pi dans le navigateur", "il desktop del Pi nel browser", "il desktop dal Pi en il navigatur"),
    "vnc-note": ("Zeigt den Desktop des Pi hier im Browser. Die Verbindung geht nur über MoveEye (nur Administrator); der VNC-Dienst hört nur auf dem Pi selbst (127.0.0.1). Ab Werk aus.",
                 "Montre ici le bureau du Pi dans le navigateur. La connexion passe seulement par MoveEye (administrateur seulement) ; le service VNC n’écoute que sur le Pi lui-même (127.0.0.1). Désactivé par défaut.",
                 "Mostra qui nel browser il desktop del Pi. La connessione passa solo da MoveEye (solo amministratore); il servizio VNC ascolta solo sul Pi stesso (127.0.0.1). Disattivato di fabbrica.",
                 "Mussa qua en il navigatur il desktop dal Pi. La colliaziun va mo tras MoveEye (mo administratur); il servetsch VNC taidla mo sin il Pi sez (127.0.0.1). Da fabrica deactivà."),
    "VNC on": ("VNC ein", "VNC activé", "VNC attivo", "VNC activà"),
    "VNC is running": ("VNC läuft", "VNC tourne", "VNC è attivo", "VNC lavura"),
    "VNC is starting…": ("VNC startet …", "VNC démarre…", "VNC si avvia…", "VNC aviescha …"),
    "VNC is off": ("VNC ist aus", "VNC est désactivé", "VNC è spento", "VNC è deactivà"),
    "connected": ("verbunden", "connecté", "collegato", "collià"),
    "Connect": ("Verbinden", "Se connecter", "Collegare", "Colliar"),
    "Disconnect": ("Trennen", "Déconnecter", "Scollegare", "Separar"),
    "connecting…": ("verbinde …", "connexion…", "collegamento…", "colliaziun …"),
    "Disconnected.": ("Getrennt.", "Déconnecté.", "Scollegato.", "Separà."),
    "The connection was lost.": ("Die Verbindung ist abgebrochen.", "La connexion a été perdue.", "La connessione si è interrotta.", "La colliaziun è interrutta."),
    "VNC password": ("VNC-Passwort", "Mot de passe VNC", "Password VNC", "Pled-clav VNC"),
    "New VNC password": ("Neues VNC-Passwort", "Nouveau mot de passe VNC", "Nuova password VNC", "Nov pled-clav VNC"),
    "Repeat the password": ("Passwort wiederholen", "Répéter le mot de passe", "Ripetere la password", "Repeter il pled-clav"),
    "Save password": ("Passwort speichern", "Enregistrer le mot de passe", "Salvare la password", "Memorisar il pled-clav"),
    "Remove password": ("Passwort entfernen", "Supprimer le mot de passe", "Rimuovere la password", "Allontanar il pled-clav"),
    "Remove the VNC password?": ("VNC-Passwort entfernen?", "Supprimer le mot de passe VNC ?", "Rimuovere la password VNC?", "Allontanar il pled-clav VNC?"),
    "Password saved.": ("Passwort gespeichert.", "Mot de passe enregistré.", "Password salvata.", "Pled-clav memorisà."),
    "The two passwords are different.": ("Die beiden Passwörter sind verschieden.", "Les deux mots de passe sont différents.", "Le due password sono diverse.", "Ils dus pleds-clav èn differents."),
    "set": ("gesetzt", "défini", "impostata", "definì"),
    "not set": ("nicht gesetzt", "non défini", "non impostata", "betg definì"),
    "vnc-pw-note": ("Wird vor jeder Verbindung zusätzlich zur Anmeldung bei MoveEye gefragt. Gespeichert wird nur ein Hash, nie im Protokoll. Leer lassen = nur die MoveEye-Anmeldung.",
                    "Demandé avant chaque connexion en plus de la connexion à MoveEye. Seul un hachage est enregistré, jamais dans le journal. Laisser vide = seulement la connexion à MoveEye.",
                    "Chiesta prima di ogni connessione oltre all’accesso a MoveEye. Si salva solo un hash, mai nel registro. Lasciare vuoto = solo l’accesso a MoveEye.",
                    "Vegn dumandà avant mintga colliaziun ultra il login tar MoveEye. Mo in hash vegn memorisà, mai en il protocol. Laschar vid = mo il login tar MoveEye."),
    "Install": ("Installieren:", "Installer :", "Installare:", "Installar:"),
    "installing…": ("installiere …", "installation…", "installazione…", "installaziun …"),
    "vnc-q-install": ("Das VNC-Programm mit apt installieren (braucht Internet)?", "Installer le programme VNC avec apt (Internet nécessaire) ?",
                      "Installare il programma VNC con apt (serve Internet)?", "Installar il program VNC cun apt (dovra internet)?"),
    "vnc-no-desktop": ("Auf dem Pi läuft kein Desktop (z. B. Raspberry Pi OS Lite oder Start in die Konsole). Abhilfe: sudo raspi-config → System Options → Boot / Auto Login → «Desktop Autologin», danach neu starten. Ohne angeschlossenen Bildschirm zusätzlich: raspi-config → Display Options → VNC Resolution.",
                       "Aucun bureau ne tourne sur le Pi (p. ex. Raspberry Pi OS Lite ou démarrage en console). Solution : sudo raspi-config → System Options → Boot / Auto Login → «Desktop Autologin», puis redémarrer. Sans écran branché, en plus : raspi-config → Display Options → VNC Resolution.",
                       "Sul Pi non gira nessun desktop (p. es. Raspberry Pi OS Lite o avvio in console). Rimedio: sudo raspi-config → System Options → Boot / Auto Login → «Desktop Autologin», poi riavviare. Senza schermo collegato, in più: raspi-config → Display Options → VNC Resolution.",
                       "Sin il Pi na lavura nagin desktop (p. ex. Raspberry Pi OS Lite u start en la consola). Agid: sudo raspi-config → System Options → Boot / Auto Login → «Desktop Autologin», lura reaviar. Senza visur attatgà ultra quai: raspi-config → Display Options → VNC Resolution."),
    "The VNC program is missing:": ("Das VNC-Programm fehlt:", "Le programme VNC manque :", "Manca il programma VNC:", "Il program VNC manca:"),
    "vnc-missing": ("Der Knopf unten installiert es (mit Rückfrage). Oder im Terminal: sudo apt install wayvnc (Wayland) bzw. sudo apt install x11vnc (X11).",
                    "Le bouton ci-dessous l’installe (avec confirmation). Ou dans un terminal : sudo apt install wayvnc (Wayland) ou sudo apt install x11vnc (X11).",
                    "Il pulsante qui sotto lo installa (con conferma). Oppure nel terminale: sudo apt install wayvnc (Wayland) o sudo apt install x11vnc (X11).",
                    "Il buttun sutvart l’installescha (cun dumonda). U en il terminal: sudo apt install wayvnc (Wayland) resp. sudo apt install x11vnc (X11)."),
    "vnc-system-open": ("Hinweis: Der Pi-eigene VNC-Dienst (raspi-config) ist offen im Netz (Port 5900). Für MoveEye braucht es ihn nicht – ausschalten: sudo raspi-config → Interface Options → VNC → Nein.",
                        "Remarque : le service VNC propre du Pi (raspi-config) est ouvert dans le réseau (port 5900). MoveEye n’en a pas besoin – le désactiver : sudo raspi-config → Interface Options → VNC → Non.",
                        "Nota: il servizio VNC proprio del Pi (raspi-config) è aperto nella rete (porta 5900). A MoveEye non serve – disattivarlo: sudo raspi-config → Interface Options → VNC → No.",
                        "Avis: il servetsch VNC dal Pi (raspi-config) è avert en la rait (port 5900). MoveEye na dovra betg el – deactivar: sudo raspi-config → Interface Options → VNC → Na."),
    "Full screen": ("Vollbild", "Plein écran", "Schermo intero", "Visur entir"),
    "Keyboard": ("Tastatur", "Clavier", "Tastiera", "Tastatura"),
    "Close": ("Schliessen", "Fermer", "Chiudi", "Serrar"),
    "Direct": ("Direkt", "Direct", "Diretto", "Direct"),
    "Touchpad": ("Touchpad", "Pavé tactile", "Touchpad", "Touchpad"),
    "Whole": ("Ganz", "Tout", "Tutto", "Tut"),
    "Whole picture (1×)": ("Ganzes Bild (1×)", "Image entière (1×)", "Immagine intera (1×)", "Maletg entir (1×)"),
    "More": ("Mehr", "Plus", "Altro", "Dapli"),
    "Paste": ("Einfügen", "Coller", "Incolla", "Encollar"),
    "From the Pi": ("Vom Pi", "Du Pi", "Dal Pi", "Dal Pi"),
    "Type it on the Pi": ("Auf dem Pi eingeben", "Taper sur le Pi", "Digitare sul Pi", "Tippar sin il Pi"),
    "Typed on the Pi": ("Auf dem Pi eingegeben", "Tapé sur le Pi", "Digitato sul Pi", "Tippà sin il Pi"),
    "Copied to this device": ("Auf dieses Gerät kopiert", "Copié sur cet appareil", "Copiato su questo dispositivo", "Copià sin quest apparat"),
    "Only the first 4000 characters are typed.": ("Nur die ersten 4000 Zeichen werden eingegeben.", "Seuls les 4000 premiers caractères sont tapés.",
                                                  "Si digitano solo i primi 4000 caratteri.", "Mo ils emprims 4000 caracters vegnan tippads."),
    "vnc-paste-fallback": ("Dieses Gerät erlaubt das Lesen der Zwischenablage hier nicht (z. B. ohne https). Text unten hineinkleben (lange drücken → Einsetzen), dann «Auf dem Pi eingeben».",
                           "Cet appareil n’autorise pas ici la lecture du presse-papiers (p. ex. sans https). Coller le texte ci-dessous (appui long → Coller), puis «Taper sur le Pi».",
                           "Questo dispositivo non permette qui di leggere gli appunti (p. es. senza https). Incollare il testo qui sotto (premere a lungo → Incolla), poi «Digitare sul Pi».",
                           "Quest apparat na lubescha betg da leger qua la memoria intermediara (p. ex. senza https). Encollar il text sutvart (smatgar ditg → Encollar), lura «Tippar sin il Pi»."),
    "vnc-clip-empty": ("Vom Pi ist noch nichts angekommen. Auf dem Pi zuerst Text kopieren (Ctrl+C), dann nochmals «📋 Vom Pi».",
                       "Rien n’est encore arrivé du Pi. Copier d’abord du texte sur le Pi (Ctrl+C), puis encore «📋 Du Pi».",
                       "Dal Pi non è ancora arrivato niente. Copiare prima del testo sul Pi (Ctrl+C), poi di nuovo «📋 Dal Pi».",
                       "Dal Pi n’è anc nagut arrivà. Copiar l’emprim text sin il Pi (Ctrl+C), lura anc ina giada «📋 Dal Pi»."),
    "vnc-copy-fallback": ("Dieses Gerät erlaubt das Schreiben in die Zwischenablage hier nicht. Der Text ist markiert: «Kopieren» wählen.",
                          "Cet appareil n’autorise pas ici l’écriture dans le presse-papiers. Le texte est sélectionné : choisir «Copier».",
                          "Questo dispositivo non permette qui di scrivere negli appunti. Il testo è selezionato: scegliere «Copia».",
                          "Quest apparat na lubescha betg da scriver qua en la memoria intermediara. Il text è marcà: tscherner «Copiar»."),
    "noVNC could not be loaded (browser too old?)": ("noVNC konnte nicht geladen werden (Browser zu alt?)", "noVNC n’a pas pu être chargé (navigateur trop ancien ?)",
                                                     "Impossibile caricare noVNC (browser troppo vecchio?)", "noVNC n’ha betg pudì vegnir chargià (navigatur memia vegl?)"),
    "The VNC service asks for its own password. Switch VNC off and on again.": ("Der VNC-Dienst fragt nach einem eigenen Passwort. VNC aus- und wieder einschalten.",
                                                                                "Le service VNC demande son propre mot de passe. Désactiver puis réactiver VNC.",
                                                                                "Il servizio VNC chiede una propria password. Spegnere e riaccendere VNC.",
                                                                                "Il servetsch VNC dumonda in agen pled-clav. Deactivar e puspè activar VNC."),
    "The VNC service refused the connection.": ("Der VNC-Dienst hat die Verbindung abgelehnt.", "Le service VNC a refusé la connexion.",
                                                "Il servizio VNC ha rifiutato la connessione.", "Il servetsch VNC ha refusà la colliaziun."),
    # server texts (tr)
    "only the administrator": ("nur der Administrator", "seulement l’administrateur", "solo l’amministratore", "mo l’administratur"),
    "not with an app key": ("nicht mit einem App-Schlüssel", "pas avec une clé d’app", "non con una chiave app", "betg cun ina clav d’app"),
    "Set a web password first (Settings → Security) - without one everybody in the network would be administrator.": (
        "Zuerst ein Web-Passwort setzen (Einstellungen → Sicherheit) – ohne wäre jeder im Netz Administrator.",
        "Définir d’abord un mot de passe web (Réglages → Sécurité) – sans lui, tout le monde dans le réseau serait administrateur.",
        "Impostare prima una password web (Impostazioni → Sicurezza) – senza, chiunque nella rete sarebbe amministratore.",
        "L’emprim definir in pled-clav web (Parameters → Segirezza) – senza fiss mintgin en la rait administratur."),
    "No desktop is running on the Pi.": ("Auf dem Pi läuft kein Desktop.", "Aucun bureau ne tourne sur le Pi.", "Sul Pi non gira nessun desktop.", "Sin il Pi na lavura nagin desktop."),
    "no desktop is running": ("es läuft kein Desktop", "aucun bureau ne tourne", "non gira nessun desktop", "nagin desktop na lavura"),
    "the VNC program is missing": ("das VNC-Programm fehlt", "le programme VNC manque", "manca il programma VNC", "il program VNC manca"),
    "the VNC service stopped": ("der VNC-Dienst hat sich beendet", "le service VNC s’est arrêté", "il servizio VNC si è fermato", "il servetsch VNC è sa terminà"),
    "port 5911 is already in use": ("Port 5911 ist schon belegt", "le port 5911 est déjà utilisé", "la porta 5911 è già occupata", "il port 5911 è gia occupà"),
    "6 to 64 characters (letters, digits, signs - no umlauts)": ("6 bis 64 Zeichen (Buchstaben, Ziffern, Zeichen – keine Umlaute)", "6 à 64 caractères (lettres, chiffres, signes – sans accents)",
                                                                  "da 6 a 64 caratteri (lettere, cifre, segni – senza accenti)", "6 fin 64 caracters (bustabs, cifras, segns – nagins umlauts)"),
    "too many wrong VNC passwords - wait 5 minutes": ("zu viele falsche VNC-Passwörter – 5 Minuten warten", "trop de mots de passe VNC erronés – attendre 5 minutes",
                                                      "troppe password VNC errate – attendere 5 minuti", "memia blers pleds-clav VNC fallads – spetgar 5 minutas"),
    "wrong VNC password": ("falsches VNC-Passwort", "mot de passe VNC erroné", "password VNC errata", "pled-clav VNC fallà"),
    "unknown package": ("unbekanntes Paket", "paquet inconnu", "pacchetto sconosciuto", "pachet nunenconuschent"),
    "the installation is already running": ("die Installation läuft schon", "l’installation est déjà en cours", "l’installazione è già in corso", "l’installaziun è gia en lavur"),
    "installed": ("installiert", "installé", "installato", "installà"),
    "sudo asks for a password": ("sudo will ein Passwort – im Terminal installieren (siehe oben)", "sudo demande un mot de passe – installer dans un terminal (voir ci-dessus)",
                                 "sudo chiede una password – installare nel terminale (vedi sopra)", "sudo dumonda in pled-clav – installar en il terminal (guarda survart)"),
    "installation failed": ("Installation fehlgeschlagen", "échec de l’installation", "installazione non riuscita", "l’installaziun n’è betg reussida"),
}
hx_register(_HX_VNC)


def vnc_selftest():
    import tempfile as _tf
    assert _ra_639zzzzzzzzzzzzb_vnc in ROLE_HOOKS and role_allows("view", "/vnc", "GET", {}) is False, "VNC: only the administrator"
    assert role_allows("custom", "/api/vnc", "POST", {}, perms=["settings", "live"]) is False, "VNC: no right opens it"
    assert {"vnc_on", "vnc_pw_hash"} <= USER_SETTINGS_DENY and "vnc_pw_hash" in AUDIT_SECRET_KEYS and "/api/vnc" in APPKEY_DENY_PATHS, "VNC: deny lists"
    assert CFG.get("vnc_on") in (False, None) or DEFAULTS["vnc_on"] is False, "VNC: off by default"
    for k in _HX_VNC:
        assert k in DE and all(k in TRX[L] for L in ("fr", "it", "rm")), "VNC: text in 5 languages: " + k
    fr, rest = _vnc_ws_frames(bytes([0x82, 0x83]) + b"\x01\x02\x03\x04" + bytes([0x61 ^ 1, 0x62 ^ 2, 0x63 ^ 3]) + b"\x81")
    assert fr == [(2, b"abc")] and rest == b"\x81", "VNC: WebSocket frames (masked, partial rest)"
    assert _vnc_ws_head(2, 70000)[:2] == bytes([0x82, 127]), "VNC: long frame head"
    with _tf.TemporaryDirectory() as d:
        open(os.path.join(d, "tcp"), "w").write("  sl  local_address rem_address   st\n   0: 0100007F:170F 00000000:0000 0A\n   1: 00000000:170C 00000000:0000 0A\n")
        old = os.environ.get("MW_TEST_VNC_PROCNET"); os.environ["MW_TEST_VNC_PROCNET"] = d
        try:
            assert _vnc_open_outside(5900) and not _vnc_open_outside(5903) and not _vnc_open_outside(5911), "VNC: port 5900 open in the network"
        finally:
            if old is None:
                os.environ.pop("MW_TEST_VNC_PROCNET", None)
            else:
                os.environ["MW_TEST_VNC_PROCNET"] = old
    c, _e = vnc_cmd({"session": "x11", "display": ":0", "path": "/usr/bin/x11vnc", "wayland": None})
    assert "-localhost" in c and str(VNC_PORT) in c and "-nopw" in c, "VNC: x11vnc only on 127.0.0.1"
    assert 'data-k="vnc"' in TOOLS_PAGE and '"/vnc"]' in WEB_PAGE, "VNC: entry under Mehr › Werkzeuge and Einstellungen › Entwickler"
    assert 'id="vnc-help"' in HELP_PAGE, "VNC: manual"
    pg = vnc_page()
    assert 'id="vnc-x"' in pg and "vnc-full" in pg and 'data-k="paste"' in pg and 'data-k="fromPi"' in pg, "VNC: page with ×, full screen, clipboard"
    assert 'id="vnc-zfit"' in pg and 'id="vnc-more"' in pg and "mw-vnc-kbzoom" in pg and "mw-vnc-kbzoom" in WEB_UI_LOCAL, "VNC: keyboard bar (one line, zoom remembered per device)"


SELFTEST_EXTRA.append(("Pi screen (VNC): rights, frames, service command, page (639zzzzzzzzzzzzb)", vnc_selftest))
'''
zd_exec(VNC_PY and "\n" * 54 + VNC_PY, "639zzzzzzzzzzzzb_vnc_web_rechte.py")   # line 1 of VNC_PY = the line of «VNC_PY = r'''»: the line numbers are those of this file
