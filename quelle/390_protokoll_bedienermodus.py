#@ MoveEye – Teil 390: Protokoll, Bedienermodus, Pause, Update-Wächter. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: alle (Kern)
#@ Einstieg: update_check(), update_install(), update_restart(), start_guard(), self_test(), make_manifest(), UpdateWatcher
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/update_uebergang_test.py, werkzeuge/update_neustart_test.py, werkzeuge/pi_claude_test.py, werkzeuge/uebergabe_test.py,
#@    werkzeuge/selbsttest_ordner_test.py, werkzeuge/sim_anhang_test.py
#@ Entscheide: Veröffentlichtes nie neu bauen (Besitzer 07.12.2026); Update-Grösse bis 32 MiB ab 3.0.0 (UPD_MAX_BYTES)
# ----------------------------------------------------------------------------
# Event log on the SD card: motionwatch.log is written at once (every line). Each day gets its own file in the archive
# logs/motionwatch_YYYY-MM-DD.log.gz (packed), kept for log_keep_days. A status line every log_status_min minutes.
# ----------------------------------------------------------------------------
LOG_NAME_RE = re.compile(r"^motionwatch_\d{4}-\d{2}-\d{2}(_\d+)?\.log(\.gz)?$")
LOG_LINE_RE = re.compile(r"^(\d{4}-\d{2}-\d{2}) (\d{2}:\d{2}:\d{2})  \[([a-z]+)\]  (.*)$")
LOG_MAX_MB = 20


def log_dir():
    return os.path.join(DATA_DIR, "logs")


def log_rotate(force=False):
    """Move yesterday's (or a too big) motionwatch.log into the archive and pack it."""
    import gzip
    try:
        st = os.stat(LOG_FILE)
    except OSError:
        return False
    day = datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d")
    big = st.st_size > LOG_MAX_MB * 1024 * 1024
    if not (force or big or day != datetime.now().strftime("%Y-%m-%d")):
        return False
    os.makedirs(log_dir(), exist_ok=True)
    base = os.path.join(log_dir(), f"motionwatch_{day}")
    name, i = base + ".log.gz", 1
    while os.path.exists(name):
        i += 1; name = f"{base}_{i}.log.gz"
    tmp = LOG_FILE + ".rotating"
    try:
        os.replace(LOG_FILE, tmp)                         # new lines go into a fresh motionwatch.log from now on
        with open(tmp, "rb") as src, gzip.open(name + ".part", "wb", compresslevel=6) as dst:
            shutil.copyfileobj(src, dst)
        os.replace(name + ".part", name)
        os.remove(tmp)
    except OSError as e:
        print(f"Log rotation failed: {e}")
        return False
    return True


def log_purge():
    keep = max(1, int(CFG["log_keep_days"]))
    limit = (datetime.now() - timedelta(days=keep)).strftime("%Y-%m-%d")
    n = 0
    try:
        for f in os.listdir(log_dir()):
            if LOG_NAME_RE.match(f) and f[12:22] < limit:
                n += cleanup_rm(os.path.join(log_dir(), f), "log.purge")
    except OSError:
        pass
    return n


def log_archive():
    out = []
    try:
        for f in sorted(os.listdir(log_dir()), reverse=True):
            if LOG_NAME_RE.match(f):
                out.append({"name": f, "day": f[12:22], "size": os.path.getsize(os.path.join(log_dir(), f))})
    except OSError:
        pass
    cur = os.path.getsize(LOG_FILE) if os.path.isfile(LOG_FILE) else 0
    return {"current": {"name": "motionwatch.log", "size": cur}, "files": out, "keep_days": int(CFG["log_keep_days"])}


LOG_TEXT_HOOKS = []                      # fn(text, lang) -> the line in the language or None (639zzzzzzzzzzzzzzp); only for showing


def log_text_show(text, lang=None):
    """an entry of the log (or STATE["notify_status"]) for the eye, in the language; unknown = as it is. Never for storing or testing."""
    lang = norm_lang(lang or CFG.get("lang"))
    for fn in LOG_TEXT_HOOKS:
        try:
            r = fn(text, lang)
            if r:
                return r
        except Exception as e:                            # a line that cannot be translated: the original
            log_quiet("log.text_show", e)
    return text


def log_lines(name="", limit=300, kind="", q="", show=None):
    """The newest lines of today's log (or of an archive day), newest first, filtered by kind / words.
    show = fn(text) -> the text as the page shows it: the words are then looked for in both, and a line that is shown
    differently has it in «tr» (text = always the original)."""
    import gzip
    path = LOG_FILE if not name or name == "motionwatch.log" else (os.path.join(log_dir(), name) if LOG_NAME_RE.match(name) else "")
    if not path or not os.path.isfile(path):
        return []
    try:
        if path.endswith(".gz"):
            with gzip.open(path, "rt", encoding="utf-8", errors="replace") as f:
                lines = f.read().splitlines()
        else:
            with open(path, "rb") as f:                   # only the end of a big file
                f.seek(0, 2); size = f.tell(); f.seek(max(0, size - 4 * 1024 * 1024))
                lines = f.read().decode("utf-8", "replace").splitlines()
    except OSError:
        return []
    words = [w for w in (q or "").lower().split() if w]
    out = []
    for ln in reversed(lines):
        m = LOG_LINE_RE.match(ln)
        if not m:
            continue
        if kind == "important":
            if not log_important(m.group(3), m.group(4)):
                continue
        elif kind and m.group(3) != kind:
            continue
        tx = show(m.group(4)) if show else ""
        if words:
            low = ln.lower() + (" " + tx.lower() if tx else "")
            if not all(w in low for w in words):
                continue
        out.append({"d": m.group(1), "t": m.group(2), "kind": m.group(3), "text": m.group(4)})
        if tx and tx != m.group(4):
            out[-1]["tr"] = tx
        if len(out) >= limit:
            break
    return out


def status_line():
    st = STATE; parts = []
    parts.append({"armed": "armed", "arming": "arming"}.get(st.get("arm_state"), "disarmed"))
    if st.get("cpu") is not None:
        parts.append(f"CPU {st['cpu']:.0f}%" + (f" {st['cpu_temp']:.0f}°C" if st.get("cpu_temp") is not None else ""))
    parts.append(f"{st.get('fps', 0):.0f} FPS · camera {st.get('source_status', '?')}")
    wf = st.get("wifi") or {}
    if wf.get("connected"):
        parts.append(f"Wi-Fi {wf.get('dbm')} dBm")
    net = st.get("net") or {}
    if net.get("online") is not None:
        parts.append("internet ok" if net["online"] else "no internet")
    dk = st.get("disk") or {}
    if dk.get("free_mb") is not None:
        parts.append(f"{dk['free_mb']} MB free")
    sup = st.get("supply") or {}
    if sup.get("volt"):
        parts.append(f"{sup['volt']:.2f} V" + (" UNDER-VOLTAGE" if sup.get("uv_now") else ""))
    bt = st.get("battery") or {}
    if bt.get("pct") is not None:
        parts.append(f"battery {bt['pct']} %")
    if st.get("remote"):
        parts.append("remote: " + ", ".join(st["remote"]))
    parts.append(f"persons today {st.get('detections_total', 0)}")
    return "Status: " + " · ".join(parts)


def preload_events():
    """After a (re)start the overview would be empty: take the last entries of today's log (and of the newest archive day)."""
    lines = log_lines("", 300)                           # today's file already holds the lines of this start too
    if sum(1 for x in lines if log_important(x["kind"], x["text"])) < 10:
        arch = log_archive()["files"]
        if arch:
            lines += log_lines(arch[0]["name"], 300)
    old = [{"t": x["t"], "d": x["d"], "kind": x["kind"], "text": x["text"], "imp": log_important(x["kind"], x["text"])} for x in lines]
    if old:
        with LOCK:
            STATE["events"][:] = old[:300]


class LogKeeper:
    """Every minute: new day -> archive yesterday's log; delete old archive files; status line every N minutes."""
    def __init__(self):
        self._st = time.time(); self._purge_t = 0.0
        try:
            log_rotate()                                  # a log from an earlier day (e.g. after the Pi was off)
            preload_events()
        except Exception as _qe:
            log_quiet("log.start", _qe)
        threading.Thread(target=self.loop, daemon=True).start()

    def loop(self):
        while True:
            time.sleep(60)
            try:
                if log_rotate():
                    log_event("sys", "New day: yesterday's event log was moved into the archive")
                if time.time() - self._purge_t > 3600:
                    self._purge_t = time.time()
                    n = log_purge()
                    if n:
                        log_event("sys", f"Event log archive: {n} old day(s) deleted")
                every = int(CFG["log_status_min"])
                if every > 0 and time.time() - self._st >= every * 60:
                    self._st = time.time()
                    log_event("status", status_line())
            except Exception as e:
                print(f"Log keeper: {e}")


# ----------------------------------------------------------------------------
# Operator mode ("lock"): the person using the device can switch the main functions on and off, but cannot change
# any settings. Unlocking needs the PIN (4-8 digits, stored as PBKDF2 hash). Enforced by the web server and the window.
# ----------------------------------------------------------------------------
OPER_KEYS = {"detection_on", "record", "notify_on", "browser_alarm", "timelapse_on", "eco_on", "patrol", "track_person",
             "relays_on", "noise_alarm", "thermal_on", "thermal_alarm", "report_on", "show_objects", "nightvision"}
LOCK_FAILS = []


def _pin_hash(pin, salt=None):
    import hashlib
    salt = salt or secrets.token_hex(8)
    return salt + "$" + hashlib.pbkdf2_hmac("sha256", pin.encode(), salt.encode(), 120000).hex()


def lock_pin_ok(pin):
    h = CFG["lock_pin"]
    if not h or "$" not in h or not isinstance(pin, str):
        return False
    return hmac.compare_digest(_pin_hash(pin, h.split("$", 1)[0]), h)


# not put back when unlocking: what the operator does (arm, move the camera), what the Pi measures itself, how a
# device shows the page
LOCK_KEEP = {"armed", "pan", "tilt", "hotspot_on", "lock_on", "lock_pin", "lock_snap", "web_ui", "ui_open", "ui_tab", "theme", "lang",
             "fullscreen", "latitude", "longitude", "batt_full_t", "batt_warned", "setup_done", "autostart", "ui_simple"}
LOCK_LAST = {"restored": []}


def lock_snapshot():
    d = json.loads(json.dumps(settings_data()))
    d["cfg"] = {k: v for k, v in d["cfg"].items() if k not in LOCK_KEEP}
    d["v"] = 2
    return d


def lock_restore():
    """Unlocking: everything changed since the lock goes back to the copy (settings, zones, schedules, waypoints, relays)."""
    snap = CFG.get("lock_snap") if isinstance(CFG.get("lock_snap"), dict) else {}
    CFG["lock_snap"] = {}
    if not snap:
        return []
    if snap.get("v") != 2:                                           # copy made by 2.44.0: settings only
        snap = {"cfg": {k: v for k, v in snap.items() if not k.startswith("_")}}
    now = json.loads(json.dumps(settings_data()))
    back = [k for k, v in snap.get("cfg", {}).items() if k in CFG and k not in LOCK_KEEP and k not in VOLATILE and now["cfg"].get(k) != v]
    for part in ("waypoints", "relays", "schedules", "zones"):
        if part in snap and snap[part] != now.get(part):
            back.append(part)
    if not back:
        return []
    data = {"cfg": {k: v for k, v in snap.get("cfg", {}).items() if k not in LOCK_KEEP and k not in VOLATILE}}
    for part in ("waypoints", "relays", "schedules", "zones"):
        data[part] = snap.get(part, now.get(part))
    keep = {**{k: CFG[k] for k in LOCK_KEEP if k in CFG}, **safe_held()}
    _asnap = audit_bulk_begin()                     # 4.97.0: one line «<who>: N settings changed (operator mode ended)» (639zzzzzzzzzzx)
    try:
        apply_settings(data)
        CFG.update(keep)
    finally:
        audit_bulk_end(_asnap, "operator mode ended")
    for k in back:
        if k in CFG:
            try:
                sched_user_changed(k)
            except Exception as _qe:
                log_quiet("protect.lock_restore", _qe)
    HW_REINIT["want"] = True; SETTINGS_GEN["n"] += 1                 # servos / lights / window follow the old values
    return back


def lock_info():
    snap = CFG.get("lock_snap") if isinstance(CFG.get("lock_snap"), dict) else {}
    since = str(snap.get("saved") or "")[11:16] if CFG["lock_on"] else ""
    return {"on": bool(CFG["lock_on"]), "pin_set": bool(CFG["lock_pin"]), "restored": len(LOCK_LAST["restored"]), "since": since}


def lock_set(action, pin="", new_pin="", source="web"):
    """lock (optionally with a new PIN) / unlock (PIN) / pin (change the PIN while unlocked)."""
    pin, new_pin = str(pin or "").strip(), str(new_pin or "").strip()
    if new_pin and not re.fullmatch(r"\d{4,8}", new_pin):
        return False, "the PIN must have 4 to 8 digits"
    if action in ("lock", "pin"):
        if CFG["lock_on"]:
            return False, "locked - settings can only be changed after unlocking (PIN)"
        if new_pin:
            CFG["lock_pin"] = _pin_hash(new_pin)
        if action == "pin":
            save_settings(); log_event("sys", f"Operator mode: PIN changed ({source})")
            return True, ""
        if not CFG["lock_pin"]:
            return False, "set a PIN first"
        CFG["lock_snap"] = lock_snapshot(); CFG["lock_on"] = True; save_settings()
        log_event("sys", f"Operator mode ON - settings locked, a copy of all {len(CFG['lock_snap'])} settings kept ({source})")
        return True, ""
    if action == "unlock":
        now = time.time()
        LOCK_FAILS[:] = [t for t in LOCK_FAILS if now - t < 300]
        if len(LOCK_FAILS) >= 5:
            return False, "too many wrong PINs - try again in 5 minutes"
        if not lock_pin_ok(pin):
            LOCK_FAILS.append(now)
            log_event("sys", f"Operator mode: wrong PIN ({source})")
            return False, "wrong PIN"
        LOCK_FAILS.clear()
        back = lock_restore(); LOCK_LAST["restored"] = back
        CFG["lock_on"] = False; save_settings()
        log_event("sys", f"Operator mode OFF - settings unlocked ({source})"
                         + (f", {len(back)} change(s) put back: " + ", ".join(back[:12]) + (" …" if len(back) > 12 else "") if back else ", nothing was changed"))
        return True, ""
    return False, "unknown action"


# operator mode: everything may be changed and is put back at unlocking - except what could lock the owner out
LOCK_DENY_PATHS = {"/api/wifi", "/api/hotspot", "/api/password", "/api/settings/import", "/api/autostart", "/api/setup", "/api/ext",
                   "/api/users", "/api/trusted", "/api/shortcut", "/api/health/ack"}     # 2.95.34: users, trusted devices, shortcut keys too
LOCK_DENY_KEYS = {"net_mode", "hotspot_ssid", "hotspot_password", "hotspot_on", "update_url", "update_token", "update_unsigned",
                  "lock_on", "lock_pin", "autostart", "web_port"}


def lock_allows(path, method, data):
    """Web requests in operator mode: all but the ones that could lock the owner out."""
    if not CFG["lock_on"]:
        return True
    if method != "POST":
        return path != "/api/settings/export"            # the settings file contains passwords
    if path in LOCK_DENY_PATHS:
        return False
    d = data or {}
    if path in ("/api/set", "/api/text") and d.get("key") in LOCK_DENY_KEYS:
        return False
    return True


_GH_HOSTS = ("raw.githubusercontent.com", "api.github.com", "github.com", "objects.githubusercontent.com")


class _SafeRedirect(urllib.request.HTTPRedirectHandler):
    """urllib copies the Authorization header to the new address of a redirect - only keep it on the same host
    (or GitHub to GitHub). 2.95.33"""
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        new = super().redirect_request(req, fp, code, msg, headers, newurl)
        if new is not None:
            try:
                from urllib.parse import urlparse
                h0, h1 = (urlparse(req.full_url).hostname or "").lower(), (urlparse(new.full_url).hostname or "").lower()
            except ValueError:
                h0, h1 = "", "?"
            if h0 != h1 and not (h0 in _GH_HOSTS and h1 in _GH_HOSTS):
                for k in list(new.headers):
                    if k.lower() == "authorization":
                        del new.headers[k]
                new.unredirected_hdrs.pop("Authorization", None)
        return new


try:
    urllib.request.install_opener(urllib.request.build_opener(_SafeRedirect))
except Exception:
    pass


def _upd_request(url, extra=None):
    """Request for the update source. The GitHub key is added only for GitHub addresses (never sent anywhere else)."""
    h = {"User-Agent": "MotionWatch/" + APP_VERSION}
    h.update(extra or {})
    try:
        from urllib.parse import urlparse
        host = (urlparse(url).hostname or "").lower()
    except ValueError:
        host = ""
    tok = CFG["update_token"].strip()
    if tok and host in _GH_HOSTS:
        h["Authorization"] = "token " + tok
    return urllib.request.Request(url, headers=h)


def _upd_error(e):
    """Readable reason why the update source did not answer (the key never appears in it)."""
    import urllib.error
    code = getattr(e, "code", None)
    if code in (401, 403, 404) and "github" in CFG["update_url"]:
        if not CFG["update_token"].strip():
            return "not found - is the repository private? Then enter the GitHub key (token)"
        return "GitHub refused the key - check that it is valid and may read this repository"
    msg = str(e)
    tok = CFG["update_token"].strip()
    return msg.replace(tok, "***") if tok else msg


def update_check():
    """List what can be chosen: versions next to this program (installed) + versions at the update source."""
    src = CFG["update_url"].strip()
    items = {}
    for it in local_versions(HERE):
        items[it["version"]] = dict(it, installed=True, available=False, url="")
    msg = ""
    if src.startswith("https://"):
        try:
            # GitHub's file server keeps a copy for up to 5 minutes - a changing ?t= asks for the newest list
            src_ = src
            fs_ = UPD.get("fast_sha") or ""                 # 2.95.71 test mode: the list of exactly this commit (never an old copy)
            mg_ = re.match(r"(https://raw\.githubusercontent\.com/[^/]+/[^/]+/)[^/]+(/.+)$", src)
            if fs_ and mg_ and CFG.get("update_mode") == "dev":
                src_ = mg_.group(1) + fs_ + mg_.group(2)
            def _get_list(u):
                req = _upd_request(u + ("&" if "?" in u else "?") + "t=" + str(int(time.time())), {"Cache-Control": "no-cache"})
                with urllib.request.urlopen(req, timeout=15) as r:
                    return json.loads(r.read(1024 * 1024 + 1)[:1024 * 1024].decode("utf-8"))
            data = _get_list(src_)
            if src_ != src:                              # 4.38.1: the pinned commit can be old (GitHub API refused / limit) -
                try:                                     # also read the branch list and keep the newer one
                    data2 = _get_list(src)
                    if str(data2.get("generated") or "") > str(data.get("generated") or ""):
                        data = data2
                except Exception as _qe:
                    log_quiet("update.list_branch", _qe, net_ok=True)
            UPD["list_time"] = str(data.get("generated") or "")[:16]
            base = src.rsplit("/", 1)[0] + "/"
            try:                                         # 3 tracks: the newest signed simulator for /sim (300 sim_manifest_take)
                sim_manifest_take(data.get("sim"))
            except Exception as _qe:
                log_quiet("update.sim_manifest", _qe)
            for e in (data.get("versions") or [])[:200]:
                v, fn = str(e.get("version", "")), str(e.get("file", ""))
                url = str(e.get("url") or (base + fn))
                if not (VER_RE.match(v) and VFILE_RE.match(fn) and url.startswith("https://")):
                    continue
                it = items.setdefault(v, {"version": v, "file": fn, "installed": False, "path": ""})
                sha = str(e.get("sha256", ""))[:64].lower()
                it.update(available=True, url=url, sha256=sha, signed=sig_ok(v, fn, sha, e.get("sig")),
                          date=str(e.get("date", it.get("date", "")))[:16], notes=str(e.get("notes", it.get("notes", "")))[:600],
                          bridge=bool(e.get("bridge")), needs=str(e.get("needs") or "") if VER_RE.match(str(e.get("needs") or "")) else "")
        except Exception as e:
            msg = f"update source not reachable: {_upd_error(e)}"[:240]
    elif src.startswith("/"):
        found = local_versions(src)
        if not found and not os.path.isdir(src):
            msg = "folder not found"
        sigs = {}
        try:                                             # signatures of a folder (USB stick) come from its versions.json
            with open(os.path.join(src, "versions.json"), encoding="utf-8") as f:
                sigs = {str(e.get("file")): str(e.get("sig") or "") for e in (json.load(f).get("versions") or [])[:500]}
        except (OSError, ValueError, AttributeError):
            pass
        for it in found:
            cur = items.setdefault(it["version"], dict(it, installed=False, path=""))
            sha = ""
            if sigs.get(it["file"]):
                try:
                    with open(it["path"], "rb") as f:
                        sha = hashlib.sha256(f.read(UPD_MAX_BYTES + 1)).hexdigest()
                except OSError:
                    pass
            cur.update(available=True, src_path=it["path"], url="", sha256=sha, signed=sig_ok(it["version"], it["file"], sha, sigs.get(it["file"])))
            cur.setdefault("notes", it["notes"])
    for v, it in items.items():
        it["current"] = v == APP_VERSION
        it.setdefault("signed", False)
    UPD["items"] = sorted(items.values(), key=lambda x: _vkey(x["version"]), reverse=True)
    newer = [x for x in UPD["items"] if x.get("available") and _installable(x) and _vkey(x["version"]) > _vkey(APP_VERSION)]
    pick = update_pick(newer)                             # Brücke (397): a version with «needs» only from that version on
    STATE["update_new"] = ({"version": pick["version"], "notes": pick.get("notes", "")[:300], "date": pick.get("date", "")}
                           if pick else {})
    UPD["msg"] = msg; UPD["time"] = time.time()
    return UPD["items"], msg


# Versionierung 3.0.0: the program file is about 7.6 MB - older versions (up to 2.98.x) refuse files over 8 MiB, so 3.0.0
# itself must stay below 8 MiB; from 3.0.0 on 32 MiB are allowed (room for the next versions).
UPD_MAX_BYTES = 32 * 1024 * 1024


def _verify_program(data, want_version, sha=""):
    import hashlib
    if len(data) > UPD_MAX_BYTES or len(data) < 10000:
        return "the file does not look like MoveEye"
    if sha and hashlib.sha256(data).hexdigest() != sha:
        return "the file is damaged (checksum does not match) - try again"
    try:
        text = data.decode("utf-8")
        compile(text, "update.py", "exec")
    except Exception:
        return "the file is not a working Python program"
    if "class MotionWatch" not in text or file_version(text) != want_version:
        return "the file does not look like MoveEye"
    return ""


def update_wait_reason():
    """"" or why the AUTOMATIC update waits (parts wrap it, e.g. 639zzzzzzzt: a Claude Code task runs); never for an update by hand"""
    return ""


def update_install(version):
    """Fetch (if needed), check and start the chosen version. The program restarts itself (settings stay)."""
    if UPD["busy"]:
        return False, "an update is already running"
    if not UPD["items"] or time.time() - UPD["time"] > 600:
        update_check()
    it = next((x for x in UPD["items"] if x["version"] == version), None)
    if it is None:
        return False, "unknown version"
    if it.get("current"):
        return False, "this version is already running"
    if not _installable(it):
        return False, "this version is not signed by the developer - not installed (only with the setting «Also accept unsigned versions»)"
    UPD["busy"] = True
    UPD_PROG.update(phase="download", got=0, size=int(it.get("size") or 0), t0=time.time(), tp=time.time())
    try:
        dst = os.path.join(HERE, it["file"])
        local = bool(it.get("installed"))
        if local and it.get("signed") and it.get("sha256") and it.get("url"):    # Übergaben Nr 21: the file next to this
            try:                                                                  # program must be the signed one - else fetch it
                with open(dst, "rb") as f:
                    same = hashlib.sha256(f.read(UPD_MAX_BYTES + 1)).hexdigest() == it["sha256"]
            except OSError:
                same = False
            if not same:
                local = False
                log_event("sys", f"Version {version}: the file here differs from the signed one - fetched again")
        if not local:
            if it.get("url"):
                req = _upd_request(it["url"])
                with urllib.request.urlopen(req, timeout=60) as r:
                    try:
                        UPD_PROG["size"] = int(r.headers.get("Content-Length") or 0) or UPD_PROG["size"]
                    except ValueError:
                        pass
                    parts, n = [], 0
                    while n <= UPD_MAX_BYTES:
                        b = r.read(min(65536, UPD_MAX_BYTES + 1 - n))
                        if not b:
                            break
                        parts.append(b); n += len(b); UPD_PROG["got"] = n
                    data = b"".join(parts)
            elif it.get("src_path"):
                with open(it["src_path"], "rb") as f:
                    data = f.read(UPD_MAX_BYTES + 1)
            else:
                return False, "unknown version"
            UPD_PROG.update(phase="check", tp=time.time())
            err = _verify_program(data, version, it.get("sha256", ""))
            if err:
                return False, err
            tmp = dst + ".part"
            with open(tmp, "wb") as f:
                f.write(data)
            os.replace(tmp, dst)
            log_event("sys", f"Version {version} downloaded: {it['file']}")
            UPD_PROG.update(phase="check", tp=time.time())    # its data zip (397) - best effort, the new version can fetch it too
            zusatz_mitholen(data.decode("utf-8", "replace"), version, src_url=it.get("url") or "",
                            src_dir=os.path.dirname(it["src_path"]) if it.get("src_path") and not it.get("url") else "")
        else:
            UPD_PROG.update(phase="check", tp=time.time())
            with open(dst, "rb") as f:
                err = _verify_program(f.read(UPD_MAX_BYTES + 1), version)
            if err:
                return False, err
        UPD_PROG.update(phase="restart", tp=time.time())
        update_restart(dst, version)
        return True, ""
    except Exception as e:
        return False, f"update failed: {_upd_error(e)}"[:240]
    finally:
        UPD["busy"] = False
        if UPD_PROG["phase"] != "restart":
            UPD_PROG["phase"] = ""


RESTART = {"pending": ""}
PAUSING = {"on": False}


def _close_fds_on_exec():
    """The web server sockets are inheritable: they must not survive os.execv (the new program needs the port)."""
    try:
        if RUNGUARD.get("clean"):
            RUNGUARD["clean"]()                         # a planned restart (update, pause) is a clean end
    except Exception:
        pass
    import socket as _sk
    try:
        fds = [int(x) for x in os.listdir("/proc/self/fd")]
    except OSError:
        fds = []
    for fd in fds:
        if fd <= 2:
            continue
        try:                                            # 3.87.1: a listening socket stops listening for every process that has
            s_ = _sk.socket(fileno=os.dup(fd))          # a copy of it (shutdown, not only close) - also a child process that
            try:                                        # got it by mistake: the new program finds the port free at once
                if s_.getsockopt(_sk.SOL_SOCKET, _sk.SO_ACCEPTCONN):
                    s_.shutdown(_sk.SHUT_RDWR)
            finally:
                s_.close()
        except OSError:
            pass
        try:
            os.set_inheritable(fd, False)
        except OSError:
            pass


def _base_args():
    """Command line of this run without one-shot options and without --paused-until."""
    out, skip = [], False
    for x in sys.argv[1:]:
        if skip:
            skip = False; continue
        if x == "--paused-until":
            skip = True; continue
        if x.startswith("--paused-until=") or x in ("--print-service", "--install-service", "--allow-wifi", "--allow-apt"):
            continue
        out.append(x)
    return out


PAUSE_CHOICES = (5, 15, 30, 60, 120, 240, 480, 720)
TOOLMODE = {"until": 0.0, "by": "", "since": 0.0, "auto": False, "endless": False}   # tool mode = «😴 Ruhemodus»: camera, detection and AI rest - the tools get the computer
REST_ENDLESS_S = 30 * 86400                                # 4.46 «until I end it»: 30 days (the clock guard 140 moves it like the other timers)
REST_AUTO_MIN = 300                                        # 4.46 automatic rest for a Pi task: at most 5 h (the longest task limit is 4 h)


def toolmode_on():
    return time.time() < TOOLMODE["until"]


def toolmode_set(minutes, source="web", auto=False):
    """minutes > 0: MoveEye rests (no camera, no detection, no alarms) and comes back by itself after the time.
    "endless" (4.46): until somebody ends it (or the protection is switched on, 639zzzzzzzzzzr). 0: back now.
    auto=True: switched on by the automatic of a Pi task (only that one ends it again by itself). The web page and the tools keep running."""
    endless = minutes == "endless"
    if not endless:
        try:
            minutes = int(minutes)
        except (TypeError, ValueError):
            return False, "not a number"
    if not endless and minutes <= 0:
        if toolmode_on():
            TOOLMODE["until"] = 0.0
            log_event("sys", f"Tool mode ended by {source} - monitoring runs again")
        TOOLMODE.update(auto=False, endless=False)
        return True, ""
    if not endless and minutes > 720:
        return False, "not a number"
    was = toolmode_on()
    TOOLMODE.update(until=time.time() + (REST_ENDLESS_S if endless else minutes * 60), by=source,
                    since=TOOLMODE["since"] if was else time.time(), auto=bool(auto), endless=endless)
    if endless:
        log_event("sys", f"Tool mode by {source}: monitoring paused until it is ended")
    else:
        log_event("sys", f"Tool mode for {minutes} min by {source}: monitoring paused until {datetime.fromtimestamp(TOOLMODE['until']).strftime('%H:%M')}")
    return True, ""


def toolmode_state():
    on = toolmode_on()
    return {"on": on, "until": TOOLMODE["until"] if on else 0, "since": TOOLMODE["since"] if on else 0, "cpu": STATE.get("cpu"),
            "temp": STATE.get("cpu_temp"), "armed": bool(CFG["armed"]), "by": TOOLMODE.get("by", "") if on else "",
            "auto": bool(on and TOOLMODE.get("auto")), "endless": bool(on and TOOLMODE.get("endless"))}


REST_RT = {"batch": False, "armed": None, "lock": threading.Lock()}


def rest_tick():
    """4.46 (owner 06.12.2026), once a second from the scheduler (030):
    * protection switched on (off -> on) -> the rest mode ends at once (protection first; a task runs on throttled, 639zzzzzzzt)
    * a Pi task starts while the protection is off and MoveEye watches -> rest mode by itself (log + push «Rest mode because of a task»)
    * no task runs any more -> the rest mode ends - only when the automatic switched it on (a rest mode chosen by hand stays)"""
    if not REST_RT["lock"].acquire(False):
        return
    try:
        armed = bool(CFG.get("armed"))
        was, REST_RT["armed"] = REST_RT["armed"], armed
        if armed and was is False and toolmode_on():
            toolmode_set(0, "protection on")
            log_event("sys", "Rest mode ended: the protection was switched on")
        pc = globals().get("PC")
        runs = bool(isinstance(pc, dict) and pc.get("runs"))
        if runs and not REST_RT["batch"]:
            REST_RT["batch"] = True
            if not armed and not toolmode_on():
                toolmode_set(REST_AUTO_MIN, "task", auto=True)
                log_event("sys", "Rest mode because of a task: camera and detection pause until the task is done")
                try:
                    WATCH_REF["w"].notifier.info("😴 " + tr("Rest mode because of a task: camera and detection pause until the task is done.", cur_lang()), title="MoveEye", topic="claude")   # 635d
                except Exception as _qe:
                    log_quiet("push.rest", _qe)
        elif not runs and REST_RT["batch"]:
            REST_RT["batch"] = False
            if toolmode_on() and TOOLMODE.get("auto"):
                toolmode_set(0, "task done")
                log_event("sys", "Rest mode ended: no task runs any more")
    finally:
        REST_RT["lock"].release()


def pause_program(minutes, source="web"):
    """Switch the program off now (recording finished, settings saved) and start it again after <minutes>.
    The same process becomes a tiny waiting page (same PID: autostart and watchdog stay happy)."""
    try:
        minutes = int(minutes)
    except (TypeError, ValueError):
        return False, "not a number"
    if not 1 <= minutes <= 1440:
        return False, "not a number"
    if RESTART.get("pending"):
        return False, "a restart is already running"
    until = int(time.time() + minutes * 60)
    RESTART["pending"] = "pause"
    log_event("sys", f"Program paused for {minutes} min by {source} - starts again at {datetime.fromtimestamp(until).strftime('%H:%M')}")

    def work():
        time.sleep(1.5)                                   # the page gets its answer first
        try:
            w = WATCH_REF["w"]
            end = time.time() + 10.0
            while w is not None and w.writer is not None and time.time() < end:
                time.sleep(0.2)
            if AUDIO is not None:
                AUDIO.wait_mux(20.0)
            sound_stop(); talk_stop()
            PAUSING["on"] = True                          # relays and lights off before the program goes away
            time.sleep(0.6)
            if getattr(w, "sights", None) is not None:
                w.sights.tick(time.time(), force=True)    # the open visits go into the diary
            save_settings_now()
            _close_fds_on_exec()
            os.execv(sys.executable, [sys.executable, os.path.abspath(__file__)] + _base_args() + ["--paused-until", str(until)])
        except Exception as e:
            RESTART["pending"] = ""
            log_event("sys", f"Pause failed: {e}"[:200])
    threading.Thread(target=work, daemon=True, name="pause").start()
    return True, ""


PAUSE_PAGE = """<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>MoveEye – __T_TITLE__</title><style>
body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:#0b0f14;color:#e6edf3;
font:16px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;text-align:center;padding:20px;box-sizing:border-box}
.c{max-width:420px}.big{font-size:56px}.t{font-size:22px;font-weight:700;margin:6px 0}.m{color:#8b9bb0}
#cd{font-size:40px;font-weight:700;margin:14px 0;font-variant-numeric:tabular-nums}
button{font:inherit;font-weight:700;padding:12px 22px;border-radius:12px;border:0;background:#2f81f7;color:#fff;cursor:pointer;margin-top:10px}
</style></head><body><div class="c"><div class="big">⏸</div><div class="t">__T_TITLE__</div>
<div class="m">__T_BACK__ <b>__UNTIL__</b></div><div id="cd">–</div>
<div class="m">__T_NOTE__</div>
<form method="post" action="/resume"><button>▶ __T_NOW__</button></form></div>
<script>const U=__UNTIL_TS__*1000;function f(){const s=Math.max(0,Math.round((U-Date.now())/1000));
document.getElementById("cd").textContent=Math.floor(s/3600)+":"+String(Math.floor(s%3600/60)).padStart(2,"0")+":"+String(s%60).padStart(2,"0");
if(s<=0){document.getElementById("cd").textContent="…";setTimeout(()=>location.replace("/"),4000);return;}setTimeout(f,1000);}f();</script>
</body></html>"""


def run_paused(until, argv_rest):
    """Waiting mode: no camera, no detection - only a small page on the web port. At <until> (or 'Start now')
    the full program comes back (same process, same options)."""
    import http.server
    de = CFG["lang"] == "de"
    T = {"title": tr("Program paused"), "back": tr("Starts again at"), "note": tr("While paused there is no monitoring and there are no alarms."),
         "now": tr("Start now")}
    state = {"go": False}

    def restart():
        print("Pause over - starting MoveEye again")
        log_event("sys", "Pause over - starting again")
        _close_fds_on_exec()
        os.execv(sys.executable, [sys.executable, os.path.abspath(__file__)] + argv_rest)

    class H(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _send(self, code, body, ctype="text/html; charset=utf-8", extra=None):
            data = body.encode()
            self.send_response(code)
            self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            for k, v in (extra or {}).items():
                self.send_header(k, v)
            self.end_headers(); self.wfile.write(data)

        def do_GET(self):
            if self.path.startswith("/api/") or self.path.startswith("/video") or self.path.startswith("/g/"):
                self._send(503, json.dumps({"paused": True, "until": until}), "application/json")
                return
            page = (PAUSE_PAGE.replace("__T_TITLE__", T["title"]).replace("__T_BACK__", T["back"]).replace("__T_NOTE__", T["note"])
                    .replace("__T_NOW__", T["now"]).replace("__UNTIL_TS__", str(int(until)))
                    .replace("__UNTIL__", datetime.fromtimestamp(until).strftime("%H:%M")))
            self._send(200, page)

        def do_POST(self):
            if self.path != "/resume":
                self._send(404, "not found", "text/plain"); return
            if web_pw_active() and self.client_address[0] not in ("127.0.0.1", "::1"):
                import base64
                ok = False
                h = self.headers.get("Authorization", "")
                if h.startswith("Basic "):
                    try:
                        pw = base64.b64decode(h[6:]).decode("utf-8", "replace").split(":", 1)[1]
                        ok = (hmac.compare_digest(pw.encode(), CFG["web_password"].encode()) if CFG["web_password"] else pw_check(pw))
                    except (ValueError, IndexError):
                        ok = False
                if not ok:
                    self._send(401, tr("Login required"), "text/plain", {"WWW-Authenticate": 'Basic realm="MoveEye", charset="UTF-8"'}); return
            state["go"] = True
            self._send(200, "<meta http-equiv='refresh' content='15;url=/'>" + tr("Starting …"))

    srv = None
    for _i in range(30):                                   # the old program has just released the port
        try:
            http.server.ThreadingHTTPServer.allow_reuse_address = True
            srv = http.server.ThreadingHTTPServer((WEB_OPTS.get("bind") or "0.0.0.0", int(CFG["web_port"])), H)
            break
        except OSError:
            time.sleep(1.0)
    if srv is not None:
        srv.daemon_threads = True
        threading.Thread(target=srv.serve_forever, daemon=True).start()
    print(f"MoveEye paused until {datetime.fromtimestamp(until).strftime('%H:%M')} - page on port {CFG['web_port']}")
    sd_notify("READY=1\nSTATUS=paused")
    last_ping = 0.0
    try:
        while time.time() < until and not state["go"]:
            if time.time() - last_ping > 20:
                last_ping = time.time(); sd_notify("WATCHDOG=1")
            time.sleep(0.5)
        if state["go"]:
            log_event("sys", "Pause ended early ('Start now')")
            time.sleep(0.8)                                # the answer reaches the browser first
    except KeyboardInterrupt:
        sys.exit(0)
    restart()


def _guard_file():
    return os.path.join(DATA_DIR, "update_guard.json")


RUNGUARD = {"t0": time.time(), "m0": time.monotonic(), "safe": False, "last": None, "streak": 0, "changed": [],
            "base": {}, "mine": {}}      # base: the own values of the heavy parts during a safe start, mine: changed by hand since then {key: time}
SAFE_SET = {"ai_enabled": False, "thermal_on": False, "thermal_alarm": False, "nightvision": False, "nightvision_auto": False,
            "patrol": False, "track_person": False, "timelapse_on": False, "light_white": "off", "light_ir": "off"}


# The safe start switches the heavy parts off for this run only: CFG has the values of SAFE_SET, everything that is saved gets the
# own values from before (settings_data 040, the real settings beside the simulation 340). A switch changed by hand counts as chosen.
def safe_user(key):
    """a switch was changed by hand: during a safe start this choice counts from now on and is saved"""
    if key in RUNGUARD["base"]:
        RUNGUARD["mine"][key] = time.time()


def safe_held():
    """{key: value} of the parts that the safe start holds off now"""
    return {k: SAFE_SET[k] for k in RUNGUARD["base"] if k not in RUNGUARD["mine"] and CFG.get(k) == SAFE_SET[k]}


def safe_saved(cfg):
    """the settings as they are saved: the own values instead of the ones of the safe start - also in what a mode / the camping
    profile switched on during this run keeps to give back later"""
    base, mine = RUNGUARD["base"], RUNGUARD["mine"]
    if base:
        cfg.update({k: v for k, v in base.items() if k in cfg and k not in mine and cfg[k] == SAFE_SET[k]})
        for n in ("camping_prev", "mode_prev"):
            p = cfg.get(n)
            seq = float(p.get("_seq", 0) or 0) if isinstance(p, dict) else 0.0
            if seq >= RUNGUARD["t0"]:
                cfg[n] = dict(p, **{k: v for k, v in base.items() if k in p and p[k] == SAFE_SET[k] and mine.get(k, seq) >= seq})
    return cfg


def safe_hold(own):
    """other own settings came back during a safe start (end of the simulation): keep them as the own values, the parts stay off"""
    for k in RUNGUARD["base"]:
        if k in own and k not in RUNGUARD["mine"]:
            RUNGUARD["base"][k] = own[k]; CFG[k] = SAFE_SET[k]


def health_ack():
    """the hint «there was a safe start» is confirmed (web page, window)"""
    CFG["safe_note"] = False
    GUARD_WATCH["bad"].pop("lastrun", None); GUARD_WATCH["last_push"].pop("lastrun", None); GUARD_WATCH["told"].discard("lastrun")
    save_settings()
    log_event("sys", "Safe start: hint confirmed")


def start_tell(key, title, text):
    """a problem found at the start (key: line of the self-check): while armed the guard watch sends it as an alarm (140), otherwise
    one info push goes out here. Never both: whoever sends first notes it in last_push (the brake of the guard watch, 6 h)"""
    time.sleep(40)
    end = time.monotonic() + 240
    while is_armed() and time.monotonic() < end and key not in GUARD_WATCH["last_push"]:
        time.sleep(5)
    if key in GUARD_WATCH["last_push"]:
        return
    GUARD_WATCH["last_push"][key] = time.time(); GUARD_WATCH["told"].add(key)      # (told: «Fixed again» follows, 140)
    w = WATCH_REF["w"]
    if w is not None:
        w.notifier.info(text, title=title, keep=True)


SAFE_TEXT = ("Safe start: only this run without AI, thermal camera, night vision, IR light and patrol. The Pi went off twice shortly after "
             "starting. After the next normal start everything is as before. Check the power supply (5 V / 5 A) and the cooling.")
RO_TEXT = ("The memory card is full or can no longer be written. MoveEye runs on with your settings, but changes are lost at the next "
           "restart. Make room or replace the card.")


def _run_file():
    return os.path.join(DATA_DIR, "run_state.json")


def _run_write(d):
    try:
        tmp = _run_file() + ".tmp"
        with open(tmp, "w") as f:
            json.dump(d, f)
        os.replace(tmp, _run_file())
    except OSError as _qe:
        log_quiet("update.run_state", _qe)


def run_guard_start():
    """At every start: did the last run end without a clean stop (the whole Pi went off)? Two short runs in a row ->
    safe start with the heavy parts off. Then a heartbeat every 10 s keeps the conditions for next time."""
    if DEMO["on"]:
        return
    try:
        with open(_run_file()) as f:
            prev = json.load(f)
    except (OSError, ValueError):
        prev = None
    if DATA_RO["on"]:                                        # the note of the last run could not be written either: it tells nothing
        prev = None
        log_event("sys", f"Settings folder could not be written ({DATA_RO['why']}) - running read-only with the settings in it")
        threading.Thread(target=start_tell, args=("datadir", "{name}: " + tr("Problem") + " – " + tr("Settings folder"), tr(RO_TEXT)),
                         daemon=True, name="start-tell").start()
    streak = 0
    if isinstance(prev, dict) and not prev.get("clean") and START_WD.get("last_hung"):
        streak = int(prev.get("streak", 0))                  # 3.87.1: ended by the start watchdog (140) - no power loss, not counted
        log_event("sys", "The last run ended through the start watchdog (web page did not come up) - not counted as a power problem")
    elif isinstance(prev, dict) and not prev.get("clean"):
        ran = int(prev.get("up", 0))
        RUNGUARD["last"] = {"ran_s": ran, "cpu_temp": prev.get("cpu_temp"), "uv": prev.get("uv"), "throttled": prev.get("throttled"),
                            "cpu": prev.get("cpu"), "ai": prev.get("ai"), "ver": prev.get("ver"), "when": prev.get("beat_txt", "")}
        streak = int(prev.get("streak", 0)) + 1 if ran < 600 else 0
        ct = prev.get("cpu_temp")
        log_event("sys", f"The last run ended unexpectedly after {ran // 60} min {ran % 60} s"
                         + (f" (CPU {ct:.0f} °C" if isinstance(ct, (int, float)) else " (") + (", under-voltage" if prev.get("uv") else "")
                         + (", AI on" if prev.get("ai") else "") + ") - power supply, heat or a crash")
    RUNGUARD["streak"] = streak
    if streak >= 2:
        RUNGUARD["safe"] = True
        RUNGUARD["changed"] = [k for k, v in SAFE_SET.items() if k in CFG and CFG[k] != v]
        RUNGUARD["base"].update({k: CFG[k] for k in SAFE_SET if k in CFG})      # only for this run, never saved (safe_saved)
        CFG.update({k: SAFE_SET[k] for k in RUNGUARD["changed"]})
        CFG["safe_note"] = True                              # stays in the self-check until it is confirmed (health_ack)
        save_settings()
        log_event("sys", "Safe start: the Pi went off twice shortly after starting - AI, thermal camera, night vision, IR light "
                         "and patrol are off for this run only. Check power supply (5 V / 5 A) and cooling.")
        threading.Thread(target=start_tell, args=("lastrun", "{name}: " + tr("safe start"), tr(SAFE_TEXT)), daemon=True, name="start-tell").start()
    # t / clock: the last sign of life and whether the clock was right then (578: «off from … to …»)
    state = {"start": time.time(), "up": 0, "clean": False, "streak": streak, "ver": APP_VERSION, "t": time.time(), "clock": False}
    _run_write(state)

    def clean():
        state["clean"] = True; state["up"] = int(time.monotonic() - RUNGUARD["m0"]); _run_write(state)
    atexit.register(clean); RUNGUARD["clean"] = clean

    def beat():
        while True:
            time.sleep(10)
            sup = STATE.get("supply") or {}
            up = int(time.monotonic() - RUNGUARD["m0"])
            # cpu_temp: the real Pi (not the simulated one, 285)
            state.update(up=up, t=time.time(), clock=clock_ok(), cpu_temp=STATE.get("cpu_temp_real", STATE.get("cpu_temp")), uv=bool(sup.get("uv_now") or sup.get("uv_boot")),
                         throttled=bool(sup.get("throttled")), cpu=STATE.get("cpu"), ai=bool(CFG["ai_enabled"] and str(STATE.get("ai_status", "")).startswith("running")),
                         beat_txt=datetime.now().strftime("%Y-%m-%d %H:%M"))
            if up > 1800 and state.get("streak"):
                state["streak"] = 0                              # ran long enough: the next short run starts counting again
            # 2.98.13 (memory card): every 10 s only in the first 15 minutes (a crash right after the start counts for the
            # safe start), then once a minute - and at once when the power or the heat gets critical
            crit = (state["uv"], state["throttled"], (state.get("cpu_temp") or 0) >= 75)
            if not state["clean"] and (up < 900 or time.monotonic() - wrote[0] >= 60 or crit != wrote[1]):
                wrote[0] = time.monotonic(); wrote[1] = crit
                _run_write(state)
    wrote = [0.0, None]
    threading.Thread(target=beat, daemon=True, name="runguard").start()


def start_guard():
    """Called early at every start. After an update the new version must run 90 s; if it crashes 3 times in a row
    (the autostart restarts it), the previous version is started again."""
    p = _guard_file()
    try:
        with open(p) as f:
            g = json.load(f)
    except (OSError, ValueError):
        return
    if g.get("new") != APP_VERSION:
        if g.get("old") == APP_VERSION and g.get("new"):   # the old program runs again: the new one did not get far
            log_event("sys", f"Version {g['new']} did not start - back to {APP_VERSION}; it will not be installed automatically again")
            try:
                with open(os.path.join(DATA_DIR, "update_bad.json"), "w") as f:
                    json.dump({"version": g["new"]}, f)
            except OSError as _qe:
                log_quiet("update.bad_mark", _qe)
        try:
            os.remove(p)
        except OSError as _qe:
            log_quiet("update.guard_clear", _qe, gone_ok=True)
        return
    g["tries"] = int(g.get("tries", 0)) + 1
    old = g.get("old_path", "")
    if g["tries"] > 3 and old and os.path.isfile(old) and os.path.abspath(old) != os.path.abspath(__file__):
        log_event("sys", f"Version {APP_VERSION} did not start 3 times - going back to {g.get('old', '?')}")
        try:
            with open(os.path.join(DATA_DIR, "update_bad.json"), "w") as f:
                json.dump({"version": APP_VERSION}, f)    # the automatic update will not try this version again
        except OSError as _qe:
            log_quiet("update.bad_mark_self", _qe)
        try:
            os.remove(p)
        except OSError as _qe:
            log_quiet("update.guard_clear_back", _qe, gone_ok=True)
        try:                                              # the autostart starter (140) starts the old file from now on too - an
            if os.path.isfile(os.path.join(HERE, START_FILE)):      # old version does not know the starter and would leave
                start_pointer_set(old, good=False)                    # it on this one
        except (OSError, NameError) as _qe:
            log_quiet("update.start_pointer", _qe)
        _close_fds_on_exec()
        os.execv(sys.executable, [sys.executable, old] + _base_args())
    try:
        with open(p, "w") as f:
            json.dump(g, f)
    except OSError as _qe:
        log_quiet("update.guard_tries", _qe)

    def ok_later():
        time.sleep(90)
        try:
            os.remove(p)
            log_event("sys", f"Version {APP_VERSION} runs fine (update finished)")
            if os.path.isfile(os.path.join(HERE, START_FILE)):
                start_pointer_set(good=True)              # 140: now one of the «last good» versions of the starter
        except OSError as _qe:
            log_quiet("update.guard_done", _qe, gone_ok=True)
    threading.Thread(target=ok_later, daemon=True).start()


def update_restart(path, version):
    """Finish the recording, save the settings, then replace this program by the chosen file (same options, same PID:
    the autostart keeps working and points to the new file from now on)."""
    RESTART["pending"] = version
    log_event("sys", f"Switching to version {version} - restarting")
    _restart_mark()

    def work():
        time.sleep(2.0)                                   # the page gets its answer first
        try:
            w = WATCH_REF["w"]
            end = time.time() + 10.0
            while w is not None and w.writer is not None and time.time() < end:
                time.sleep(0.2)
            if AUDIO is not None:
                AUDIO.wait_mux(30.0)
            sound_stop(); talk_stop()
            save_settings_now()
            try:                                          # start guard: the new version must prove it starts
                with open(_guard_file(), "w") as f:
                    json.dump({"old": APP_VERSION, "old_path": os.path.abspath(__file__), "new": version, "tries": 0}, f)
            except OSError as _qe:
                log_quiet("update.guard_write", _qe)
            _close_fds_on_exec()
            os.execv(sys.executable, [sys.executable, path] + _base_args())
        except Exception as e:
            RESTART["pending"] = ""; UPD["msg"] = f"restart failed: {e}"[:200]; UPD_PROG["phase"] = ""
            log_event("sys", UPD["msg"])
    threading.Thread(target=work, daemon=True, name="update").start()


class UpdateWatcher:
    """Looks for a new version 2 minutes after the start and then every 3 hours. A new one is shown on the page / in the
    window (button to update) and announced once by push message."""
    def __init__(self):
        threading.Thread(target=self.loop, daemon=True, name="updwatch").start()

    def loop(self):
        time.sleep(120)
        last = 0.0
        while True:
            try:
                if time.time() - last > 3 * 3600 or UPD.get("recheck") or self.fast_changed():
                    UPD["recheck"] = False; last = time.time()
                    self.tick()
                update_unsigned_ok()                     # 3.23: unsigned versions switch themselves off after 24 h (380)
                self.auto_install()
            except Exception as e:
                print(f"Update watcher: {e}")
            time.sleep(60)

    def fast_changed(self):
        """2.95.71 test mode: every minute ask GitHub whether versions.json has a new commit. The answer «unchanged» (304 with
        the ETag) does not count against GitHub's limit of 60 questions per hour; a new commit -> look for versions now."""
        if CFG.get("update_mode") != "dev" or not CFG["update_url"].strip():
            return False
        m = re.match(r"https://raw\.githubusercontent\.com/([^/]+)/([^/]+)/([^/]+)/(.+)$", CFG["update_url"].strip())
        if not m:
            return False
        owner, repo, branch, path = m.groups()
        url = f"https://api.github.com/repos/{owner}/{repo}/commits?sha={branch}&path={path}&per_page=1"
        h = {"Accept": "application/vnd.github+json", "User-Agent": "MotionWatch"}
        if getattr(self, "_etag", ""):
            h["If-None-Match"] = self._etag
        tok = CFG["update_token"].strip()
        if tok:
            h["Authorization"] = "token " + tok
        import urllib.error
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=10) as r:
                self._etag = r.headers.get("ETag", "") or ""
                sha = str((json.loads(r.read(200000) or b"[]") or [{}])[0].get("sha", ""))
        except urllib.error.HTTPError as e:
            return False                                     # 304 = unchanged (or limit reached: try again in a minute)
        except Exception:
            return False
        old = getattr(self, "_fast_sha", None)
        self._fast_sha = sha
        if sha:
            UPD["fast_sha"] = sha
        if old is None or not sha or sha == old:
            return old is None                               # first answer: look once
        log_event("sys", "Test mode: new versions.json on GitHub - looking for versions now")
        UPD["fast_t"] = time.time()
        return True

    def auto_install(self):
        """Automatic update: in the chosen hour, when nothing is going on (disarmed unless allowed, no recording, no person),
        install the newest version. If the new version does not start, the start guard goes back to the old one.
        2.95.71 test mode (3.23: update_mode «dev»): at once, at any hour, also while armed - but never during a recording or a person."""
        fast = CFG.get("update_mode") == "dev"
        if CFG.get("update_mode") not in ("auto", "dev") or RESTART["pending"] or UPD["busy"] or POWER.get("pending"):
            return
        u = STATE.get("update_new") or {}
        v = u.get("version")
        if not v or (not fast and datetime.now().hour != int(CFG["update_hour"]) % 24):
            return
        if (is_armed() and not fast) or STATE.get("recording") or STATE.get("persons") or STATE.get("arm_state") == "arming":
            return
        try:
            if simtask_busy():                            # 2.97.0: not in the middle of a test run, a training night or a game
                return
        except NameError:
            pass
        try:
            why = update_wait_reason()                    # 06.12.2026: e.g. a Claude Code task (639zzzzzzzt), at most its time limit
        except Exception:
            why = ""
        if why:
            if getattr(self, "_waitlog", None) != (v, why):
                self._waitlog = (v, why)
                log_event("sys", f"Automatic update to version {v} waits: {why}")
            return
        try:
            with open(os.path.join(DATA_DIR, "update_bad.json")) as f:
                if json.load(f).get("version") == v:
                    return                                   # this version was rolled back once: only by hand
        except (OSError, ValueError, AttributeError) as _qe:
            log_quiet("update.bad_read", _qe, gone_ok=True)
        if getattr(self, "_tried", {}).get(v, 0) >= 2:
            return                                           # failed twice already: leave it to a person
        self._tried = getattr(self, "_tried", {}); self._tried[v] = self._tried.get(v, 0) + 1
        log_event("sys", f"Automatic update to version {v}")
        w = WATCH_REF["w"]
        if w is not None and CFG["update_push"]:
            de = CFG["lang"] == "de"
            w.notifier.info(trf("Automatic update to version {v} – the program restarts (about 20 s)", v=v), title="{name}: Update")
        ok, err = update_install(v)
        if not ok:
            log_event("sys", f"Automatic update failed: {err}")

    def tick(self):
        if not CFG["update_url"].strip() or RESTART["pending"]:     # 3.23: every update_mode looks (and reports)
            return
        items, err = update_check()
        new = sorted((x for x in items if x.get("available") and _installable(x) and _vkey(x["version"]) > _vkey(APP_VERSION)), key=lambda x: _vkey(x["version"]))
        if not new:
            STATE["update_new"] = {}; return
        top = new[-1]
        STATE["update_new"] = {"version": top["version"], "notes": top.get("notes", "")[:300], "date": top.get("date", "")}
        if CFG["update_notified"] != top["version"]:
            CFG["update_notified"] = top["version"]; save_settings()
            log_event("sys", f"New version {top['version']} available")
            w = WATCH_REF["w"]
            if CFG["update_push"] and w is not None:
                de = CFG["lang"] == "de"
                pub = CFG["public_url"].strip().rstrip("/")
                w.notifier.info(trf("New version {v} available - tap «Update now» on the page", v=top["version"]),
                                pub + "/" if pub else "", title="{name}: Update")


def _selftest_data_dir():
    """4.71.0 (Phase 2, P5): the self-test never writes the real settings / log (~/.config/motionwatch) - it gets its own
    empty folder, removed at the end. A folder given on purpose (set_data_dir before, MOTIONWATCH_HOME) is kept."""
    if _DATA_DIR_SET["on"] or os.environ.get("MOTIONWATCH_HOME", "").strip():
        return DATA_DIR
    tmp = tempfile.mkdtemp(prefix="moveeye-selftest-")
    set_data_dir(tmp)
    atexit.register(shutil.rmtree, tmp, True)
    return tmp


def self_test(folder=""):
    """--self-test [FOLDER]: quick checks without camera / hardware (also run on GitHub for every version). Returns 0 = all ok."""
    if WATCH_REF.get("w") is not None:                       # never inside a running program: the checks change settings and state
        print("self-test refused: MoveEye runs in this process - start it on its own: python3 <file> --self-test", flush=True)
        return 2
    _selftest_data_dir()
    res = []

    def chk(name, fn):
        try:
            r = fn()
            res.append((name, r is not False, "" if r in (None, True) else str(r)))
        except Exception as e:
            res.append((name, False, f"{e.__class__.__name__}: {e}"[:200]))
    pub, sign, verify = _ed25519_impl()

    def own_dir():
        """4.71.0 (P5): own data folder, no load threads of the program (they would read / write settings meanwhile)"""
        assert os.path.abspath(DATA_DIR) != os.path.abspath(os.path.join(os.path.expanduser("~"), ".config", "motionwatch")) \
            or _DATA_DIR_SET["on"] or os.environ.get("MOTIONWATCH_HOME", "").strip(), "the self-test uses the real settings folder"
        if not SELFTEST_MODE:
            return "folder " + DATA_DIR + " (threads: not started with --self-test)"
        names = {"training-night", "points", "weekcheck", "selfheal-wait", "simbusy-wait", "own-ai-auto", "refscantick", "panorama",
                 "extracams-boot", "weekrep", "night-test-auto", "night-test-boot", "statusbox-wait"}
        run = sorted(t.name for t in threading.enumerate() if t.name in names)
        assert not run, "load threads run in the self-test: " + ", ".join(run)
        wt = globals().get("_wd_timer")
        assert wt is None or not wt.is_alive(), "the hiking timer runs in the self-test"
        return "own folder, no load threads"
    chk("Self-test: own data folder, no load threads (010 / 390)", own_dir)

    def ed():
        sk = bytes.fromhex("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60")
        assert pub(sk).hex() == "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a"
        sig = sign(sk, b"")
        assert sig.hex().startswith("e5564300c360ac729086e2cc806e828a") and verify(pub(sk), b"", sig) and not verify(pub(sk), b"x", sig)
        assert len(UPDATE_PUBKEY) == 64
    chk("Ed25519 (RFC 8032 test vector)", ed)

    def qr():
        det = cv2.QRCodeDetector()
        for t in ("http://10.42.0.1:5000/", wifi_qr_text("Motion;Watch", "pa:ss"), "x" * 200):
            img = cv2.imdecode(np.frombuffer(qr_png(t, 6), np.uint8), cv2.IMREAD_GRAYSCALE)
            got = det.detectAndDecode(img)[0]
            assert got == t, f"QR decoded {got!r}"
    chk("QR codes (encode + decode)", qr)

    def tun():
        """2.98.13: the tunnel to the simulator without network - a closed line is skipped, an open one carries a request
        both ways (GO line + pipe), tunnel_flush empties the pool (the live picture after a simulator update)"""
        saved = list(TUN["pool"]); TUN["pool"].clear()
        try:
            dead_a, dead_b = _socket.socketpair(); dead_b.close()                # the simulator closed this line
            mw_side, sim_side = _socket.socketpair()
            TUN["pool"].append((dead_a, time.time() - 5)); TUN["pool"].append((mw_side, time.time()))
            c, _L = _tun_take(1)
            assert c is mw_side, "the open line must be taken"
            cl, cl_far = _socket.socketpair()                                 # a local program asks (like the door 18765)
            c.sendall(b"GO 8765\n"); _tun_pipe(cl, c)
            sim_side.settimeout(3); cl_far.settimeout(3)
            assert sim_side.recv(100).startswith(b"GO 8765"), "GO line"
            cl_far.sendall(b"ping"); assert sim_side.recv(100) == b"ping", "request through the tunnel"
            sim_side.sendall(b"pong"); assert cl_far.recv(100) == b"pong", "answer through the tunnel"
            sim_side.close(); cl_far.close()
            x_a, x_b = _socket.socketpair()
            pool_ = TUNS[tunnel_line()]["pool"]; keep_ = list(pool_); pool_.clear()
            pool_.append((x_a, time.time())); tunnel_flush()
            assert not pool_, "flush must empty the pool"
            pool_.extend(keep_)
            x_b.settimeout(2); assert x_b.recv(10) == b"", "a flushed line is closed"
        finally:
            TUN["pool"].clear(); TUN["pool"].extend(saved)
    chk("Tunnel to the simulator (lines, GO, pipe, flush)", tun)
    chk("Own AI model: YOLO decoder + NMS (fake output)", own_ai_selftest)

    def wp():
        if not webpush_supported():
            return "skipped (python3-cryptography missing)"
        from cryptography.hazmat.primitives import hashes, hmac as chmac, serialization
        from cryptography.hazmat.primitives.asymmetric import ec
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
        ua = ec.generate_private_key(ec.SECP256R1()); auth = os.urandom(16)
        ua_pub = ua.public_key().public_bytes(serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)
        body_ = _webpush_encrypt(b'{"t":1}', _b64u(ua_pub), _b64u(auth))

        def hm(k, d):
            h = chmac.HMAC(k, hashes.SHA256()); h.update(d); return h.finalize()
        salt, as_pub, ct = body_[:16], body_[21:86], body_[86:]
        sh = ua.exchange(ec.ECDH(), ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), as_pub))
        prk = hm(salt, hm(hm(auth, sh), b"WebPush: info\x00" + ua_pub + as_pub + b"\x01"))
        pt = AESGCM(hm(prk, b"Content-Encoding: aes128gcm\x00\x01")[:16]).decrypt(hm(prk, b"Content-Encoding: nonce\x00\x01")[:12], ct, None)
        assert pt == b'{"t":1}\x02'
    chk("Web push encryption (RFC 8291)", wp)

    def schema():
        miss = [k for _s, k, *_r in TOGGLES + SLIDERS if k not in CFG] + [k for _s, k, *_r in TEXTS if k not in CFG]
        secs = {x[0] for x in TOGGLES + SLIDERS + TEXTS} - set(SECTIONS)
        nde = [lab for _s, _k, lab, *_r in TOGGLES + SLIDERS + TEXTS if lab not in DE]
        assert not miss, f"settings without default: {miss}"
        assert not secs, f"sections missing in SECTIONS: {secs}"
        return f"{len(nde)} labels without German text" if nde else None
    chk("Settings schema", schema)

    def pages():
        node = shutil.which("node")
        names = ["WEB_PAGE", "CAMS_PAGE", "ZONES_PAGE", "REC_PAGE", "DIARY_PAGE", "HELP_PAGE", "LOG_PAGE", "GUEST_PAGE", "MSG_PAGE", "TL_PAGE"]
        n = 0
        for nm in names:
            html = render_page(globals()[nm], "live")
            for i, js in enumerate(re.findall(r"<script>(.*?)</script>", html, re.S)):
                if not node:
                    continue
                with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as f:
                    f.write(js); fn = f.name
                r = subprocess.run([node, "--check", fn], capture_output=True, text=True)
                os.remove(fn)
                assert r.returncode == 0, f"{nm} script {i}: {r.stderr.strip().splitlines()[-1] if r.stderr else 'error'}"
                n += 1
        return None if node else "JavaScript not checked (node missing)"
    chk("Web pages (render + JavaScript)", pages)
    chk("Timeline, weekly report, blur faces when sharing", verlauf_selftest)     # 2.98.14 (425, 426, 375)
    chk("One weekly report, return of the phone, auto-tuner ±20 % (migrations)", nachlauf_selftest)     # 2.98.15 (577)
    chk("Off in the push only with the PIN, push after a power cut, recordings by age, push without picture", sicher_selftest)   # (578)
    for _name, _fn in SELFTEST_EXTRA:                       # 2.98.18: further checks of other parts (395 …)
        chk(_name, _fn)

    if folder:
        def manifest():
            with open(os.path.join(folder, "versions.json"), encoding="utf-8") as f:
                m = json.load(f)
            bad = []
            for e in m.get("versions", []):
                p_ = os.path.join(folder, e["file"])
                if not os.path.isfile(p_):
                    continue
                with open(p_, "rb") as f:
                    sha = hashlib.sha256(f.read()).hexdigest()
                if sha != e.get("sha256") or not sig_ok(e["version"], e["file"], sha, e.get("sig")):
                    bad.append(e["version"])
                with open(p_, encoding="utf-8", errors="replace") as f:
                    zname, zsha_ = _zd_name_of(f.read())  # the data zip this program file expects (397)
                dz = e.get("data") or {}
                if zname:
                    zp_ = os.path.join(folder, zname)
                    zsha = ""
                    if os.path.isfile(zp_):
                        with open(zp_, "rb") as f:
                            zsha = hashlib.sha256(f.read()).hexdigest()
                    if (zsha != zsha_ or dz.get("file") != zname or dz.get("sha256") != zsha
                            or not sig_ok(e["version"], zname, zsha, dz.get("sig"))):
                        bad.append(e["version"] + " (data file)")
            if not any(e.get("bridge") and e.get("version") == UPD_BRIDGE for e in m.get("versions", [])):
                bad.append("bridge " + UPD_BRIDGE + " missing")
            sbad, simtxt = sim_manifest_check(folder, m)     # 3 tracks: the signed simulator block (300 sim_manifest_verify)
            bad = sbad + bad                                 # first: the list can be long
            assert not bad, f"bad checksum / signature: {bad}"
            return f"{len(m.get('versions', []))} versions signed and checked" + simtxt
        if os.environ.get("MW_SELFTEST_NO_SIG"):         # 2.98.50 (Besitzer): work branches are not signed yet - GitHub checks it only on main
            chk("versions.json signatures", lambda: "skipped (MW_SELFTEST_NO_SIG: work branch, signed only at the release)")
        else:
            chk("versions.json signatures", manifest)
    ok = all(r[1] for r in res)
    for name, good, note in res:
        print(("✓ " if good else "✗ ") + name + (f" – {note}" if note else ""))
    print("Self-test " + ("OK" if ok else "FAILED") + f" (MoveEye {APP_VERSION})")
    return 0 if ok else 1


def sim_manifest_check(folder, m):
    """3 tracks: the block «sim» of a versions.json against the files in folder - (problems, short text); used by the self-test"""
    bad = []
    sim = m.get("sim")
    simtxt = ""
    if sim is not None and os.path.isdir(os.path.join(folder, "simulator3d")):   # e.g. not in the Bausatz folder
        ok_ = sim_manifest_verify(sim)
        for key in ("win", "linux", "pi"):
            e = sim.get(key) if isinstance(sim, dict) else None
            if e is None:
                continue
            if key == "pi" and not os.path.isfile(os.path.join(folder, str(e.get("file") or ""))):
                if key not in ok_:                      # Pi: a Release asset, not in the repository - only the signature
                    bad.append(f"simulator pi {e.get('ver')} (signature / url)")
                continue
            p_ = os.path.join(folder, str(e.get("file") or ""))
            sha = ""
            if os.path.isfile(p_):
                h_ = hashlib.sha256()
                with open(p_, "rb") as f:
                    for b_ in iter(lambda: f.read(1 << 20), b""):
                        h_.update(b_)
                sha = h_.hexdigest()
            if key not in ok_ or not sha or sha != ok_[key]["sha256"] or os.path.getsize(p_) != ok_[key]["size"]:
                bad.append(f"simulator {key} {e.get('ver')}")
        ah_ = sim.get("anhang") if isinstance(sim, dict) and isinstance(sim.get("anhang"), dict) else {}
        for key in SIM3D_ANHANG:                        # Simulator-Anhang: Release assets - signature and address; the file
            e = ah_.get(key)                            # only when it happens to lie here (simulator3d/anhang/, not in git)
            if e is None:
                continue
            g_ = (ok_.get("anhang") or {}).get(key)
            p_ = os.path.join(folder, SIM3D_ANHANG[key][0])
            if not g_:
                bad.append(f"simulator asset {key} {e.get('ver') if isinstance(e, dict) else '?'} (signature / url)")
            elif os.path.isfile(p_):
                h_ = hashlib.sha256()
                with open(p_, "rb") as f:
                    for b_ in iter(lambda: f.read(1 << 20), b""):
                        h_.update(b_)
                if h_.hexdigest() != g_["sha256"] or os.path.getsize(p_) != g_["size"]:
                    bad.append(f"simulator asset {key} {g_['ver']} (file here differs)")
        try:
            with open(os.path.join(folder, "simulator3d", "version.json"), encoding="utf-8") as f:
                vj_ = json.load(f)
            if str(vj_.get("ver")) != str(sim.get("ver")):
                bad.append(f"simulator {sim.get('ver')} in versions.json, simulator3d/version.json has {vj_.get('ver')} - sign again")
            va_ = vj_.get("anhang") if isinstance(vj_.get("anhang"), dict) else {}
            if str(va_.get("ver") or "") != str(ah_.get("ver") or ""):
                bad.append(f"simulator asset {ah_.get('ver') or '-'} in versions.json, simulator3d/version.json has {va_.get('ver') or '-'} - sign again")
        except (OSError, ValueError, AttributeError):
            pass
        simtxt = f", simulator {sim.get('ver') if isinstance(sim, dict) else '?'} ({'+'.join(sorted(k for k in ok_ if k != 'anhang'))})"
        if ok_.get("anhang"):
            simtxt += f", asset {ah_.get('ver')} ({'+'.join(sorted(ok_['anhang']))})"
    return bad, simtxt


def make_manifest(folder, base_url, sign_key=""):
    """--make-manifest: write versions.json for all webcam_bewegung_X_Y_Z.py in a folder (to put on GitHub / a web server).
    --sign-key FILE: sign every version with the secret key in FILE (64 hex characters; never put this file on GitHub)."""
    base = (base_url or "").rstrip("/") + "/"
    seed = b""
    if sign_key:
        with open(os.path.expanduser(sign_key)) as f:
            seed = bytes.fromhex(f.read().strip())
        if not _ED:
            _ED.extend(_ed25519_impl())
        if _ED[0](seed).hex() != UPDATE_PUBKEY:
            print("Note: this key does not belong to the public key built into this program - devices will not accept the signatures.")
    out = []
    items = sorted(local_versions(folder), key=lambda x: _vkey(x["version"]), reverse=True)
    bad = manifest_refusals(folder, items)               # Übergaben Nr 3 / 7 / 20 (R1p, R2p): refuse before anything is written
    if bad:
        print("Refused - versions.json NOT written (docs/Uebergaben_Pruefung.md, R1p / R2p):")
        for b_ in bad:
            print("  - " + b_)
        print("  A published number is never signed again with other content; a file that is neither in versions.json nor this "
              "program's version (and newer than it) is not signed. Restore the published file (git checkout origin/main -- <file>) "
              "or take the foreign file out of the folder.")
        return 1
    for it in items:
        with open(it["path"], "rb") as f:
            sha = hashlib.sha256(f.read()).hexdigest()
        e = {"version": it["version"], "file": it["file"], "url": base + it["file"] if base_url else "", "sha256": sha,
             "date": it["date"], "notes": it["notes"], "size": it["size"]}
        if seed:
            e["sig"] = _ED[1](seed, _sig_msg(it["version"], it["file"], sha)).hex()
        if it["version"] == UPD_BRIDGE:                   # Brücke (397): one file below 8 MiB for devices up to 2.98.x
            e["bridge"] = True
        if it["size"] > 8 * 1024 * 1024:                  # devices up to 2.98.x refuse it: they go over the bridge first
            e["needs"] = "3.0.0"
        zf = "moveeye_daten_" + it["file"][len("webcam_bewegung_"):-3] + ".zip"
        if os.path.isfile(os.path.join(folder, zf)):     # the data zip (012 / 397): checksum + own signature
            with open(os.path.join(folder, zf), "rb") as f:
                zb = f.read()
            zsha = hashlib.sha256(zb).hexdigest()
            e["data"] = {"file": zf, "url": base + zf if base_url else "", "sha256": zsha, "size": len(zb)}
            if seed:
                e["data"]["sig"] = _ED[1](seed, _sig_msg(it["version"], zf, zsha)).hex()
        out.append(e)
    man = {"app": "Motion Watch", "generated": datetime.now().strftime("%Y-%m-%d %H:%M"), "versions": out}
    sim = sim_manifest_block(folder, seed)                # 3 tracks: the simulator with its own number (300 sim_manifest_take)
    if sim:
        man["sim"] = sim
    p = os.path.join(folder, "versions.json")
    with open(p, "w") as f:
        json.dump(man, f, indent=1, ensure_ascii=False)
    print(f"{p}: {len(out)} version(s)" + (f", simulator {sim['ver']}" if sim else "") + (", signed" if seed else ", NOT signed"))
    return 0


def manifest_refusals(folder, items):
    """reasons why make_manifest must not write (empty = fine): (1) a number already in the old versions.json of this folder with an
    other SHA-256 (program or data zip) - devices would have different programs under one number (R1p); (2) file name and number in
    the file differ (Nr 20); (3) a number that is neither in the old versions.json nor this program's APP_VERSION and newer than it -
    a foreign file (e.g. from a helper branch) would be signed and spread as the newest (R2p). Older unknown files stay allowed
    (test folders, lists made from several releases)."""
    old = {}
    try:
        with open(os.path.join(folder, "versions.json"), encoding="utf-8") as f:
            for e in (json.load(f).get("versions") or []):
                if isinstance(e, dict) and e.get("version"):
                    old[str(e["version"])] = e
    except (OSError, ValueError, AttributeError):
        old = {}
    bad = []
    for it in items:
        v, fn = it["version"], it["file"]
        m = VFILE_RE.match(fn)
        if m and ".".join(m.groups()) != v:
            bad.append("%s: the file says version %s - name and number differ" % (fn, v))
            continue
        e = old.get(v)
        if e:
            with open(it["path"], "rb") as f:
                sha = hashlib.sha256(f.read()).hexdigest()
            if e.get("sha256") and e.get("sha256") != sha:
                bad.append("%s: %s is published with SHA-256 %s..., this file has %s... (rebuilt?)" % (fn, v, str(e["sha256"])[:12], sha[:12]))
            zd = e.get("data") if isinstance(e.get("data"), dict) else {}
            zp = os.path.join(folder, str(zd.get("file") or ""))
            if zd.get("file") and zd.get("sha256") and os.path.isfile(zp):
                with open(zp, "rb") as f:
                    zsha = hashlib.sha256(f.read()).hexdigest()
                if zsha != zd["sha256"]:
                    bad.append("%s: the data zip of the published %s has changed (SHA-256 %s... instead of %s...)" % (zd["file"], v, zsha[:12], str(zd["sha256"])[:12]))
        elif v != APP_VERSION and _vkey(v) > _vkey(APP_VERSION):
            bad.append("%s: foreign number %s - not in versions.json and newer than this program (%s)" % (fn, v, APP_VERSION))
    return bad


def sim_manifest_block(folder, seed=b""):
    """«sim» for versions.json from simulator3d/version.json: Windows + Linux package with size, checksum and - with the key - a
    signature over «MotionWatch|ver|file|sha256» (same scheme as the program files). Only packages that are there and fit
    version.json; None without simulator3d/version.json. Old devices ignore this block (they only read «versions»)."""
    try:
        with open(os.path.join(folder, "simulator3d", "version.json"), encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        return None
    ver = str(d.get("ver") or "")
    if not VER_RE.match(ver):
        print("Note: simulator3d/version.json without «ver» X.Y.Z - no «sim» block in versions.json")
        return None
    blk = {"ver": ver, "version": str(d.get("version") or ""), "notes": str(d.get("notes") or "")[:400]}
    if d.get("mw_min") and VER_RE.match(str(d.get("mw_min"))):
        blk["mw_min"] = str(d["mw_min"])
    lx = d.get("linux") if isinstance(d.get("linux"), dict) else {}
    px = d.get("pi") if isinstance(d.get("pi"), dict) else {}      # «Simulator intern» (639zx): Release asset, file only local
    old_sim = {}
    try:                                                  # the list written before: its valid signatures may be kept (pi, anhang)
        with open(os.path.join(folder, "versions.json"), encoding="utf-8") as f:
            old_sim = json.load(f).get("sim")
    except (OSError, ValueError, AttributeError):
        pass
    old_sim = old_sim if isinstance(old_sim, dict) else {}
    for key, e in (("win", d), ("linux", lx), ("pi", px)):
        fn, v = str(e.get("file") or ""), str(e.get("ver") or ver)
        if not fn or not VER_RE.match(v) or fn not in ("simulator3d/MotionWatch3D_Simulator.zip", "simulator3d/MoveEyeSim3D_Linux.zip",
                                                        "simulator3d/MoveEyeSim3D_Pi.zip"):
            continue
        if key == "pi" and not SIM3D_PI_URL_RE.match(str(e.get("url") or "")):
            print("Note: simulator3d/version.json «pi» without a Release-asset url - «sim» without pi")
            continue
        fp = os.path.join(folder, fn)
        if not os.path.isfile(fp):
            if key == "pi":                               # a Release asset, not in git: keep what was signed before (like «anhang» below)
                o = old_sim.get("pi") if isinstance(old_sim.get("pi"), dict) else {}
                ent = {"ver": v, "file": fn, "size": e.get("size"), "sha256": str(e.get("sha256") or ""), "url": str(e["url"])}
                if all(o.get(k) == ent[k] for k in ent) and sig_ok(v, fn, ent["sha256"], o.get("sig")):
                    blk["pi"] = dict(ent, sig=str(o["sig"]))   # exactly this number, file and checksum carry a valid signature
                    continue
                print(f"WARNUNG: «sim.pi» {v} FEHLT in versions.json: {fn} liegt nicht hier und war so noch nicht gültig signiert - "
                      f"zuerst: python3 werkzeuge/pi_asset.py holen {v}, dann nochmals signieren")
                continue
            print(f"Note: {fn} missing - «sim» without {key}")
            continue
        h = hashlib.sha256()
        with open(fp, "rb") as f:
            for b in iter(lambda: f.read(1 << 20), b""):
                h.update(b)
        sha, size = h.hexdigest(), os.path.getsize(fp)
        if sha != str(e.get("sha256") or "") or size != e.get("size"):
            print(f"Note: {fn} does not fit simulator3d/version.json (size / checksum) - «sim» without {key}")
            continue
        blk[key] = {"ver": v, "file": fn, "size": size, "sha256": sha}
        if key == "pi":
            blk[key]["url"] = str(e["url"])           # not signed itself: the signed sha256 guards the content
        if seed:
            blk[key]["sig"] = _ED[1](seed, _sig_msg(v, fn, sha)).hex()
    ah = d.get("anhang") if isinstance(d.get("anhang"), dict) else None   # Simulator-Anhang (300): packages as Release assets
    av = str((ah or {}).get("ver") or "")
    if ah and VER_RE.match(av):
        old = old_sim.get("anhang") or {}
        sub = {"ver": av, "version": str(ah.get("version") or ""), "notes": str(ah.get("notes") or "")[:400]}
        if ah.get("mw_min") and VER_RE.match(str(ah.get("mw_min"))):
            sub["mw_min"] = str(ah["mw_min"])
        for key in SIM3D_ANHANG:                          # win, linux, web (the browser simulator, 639zzzh)
            e = ah.get(key) if isinstance(ah.get(key), dict) else {}
            fn, v, url = SIM3D_ANHANG[key][0], str(e.get("ver") or ""), str(e.get("url") or "")
            sha, size = str(e.get("sha256") or "").lower(), e.get("size")
            if not e:
                continue
            if e.get("file") != fn or v != av or url != sim_anhang_url(key, v) or not re.fullmatch(r"[0-9a-f]{64}", sha) or not isinstance(size, int):
                print(f"Note: simulator3d/version.json «anhang.{key}» incomplete (file / ver / url / sha256 / size) - left out")
                continue
            ent = {"ver": v, "file": fn, "size": size, "sha256": sha, "url": url}
            fp = os.path.join(folder, fn)
            if os.path.isfile(fp):                        # the package lies here (fetched from the Release): count it again
                h = hashlib.sha256()
                with open(fp, "rb") as f:
                    for b in iter(lambda: f.read(1 << 20), b""):
                        h.update(b)
                if h.hexdigest() != sha or os.path.getsize(fp) != size:
                    print(f"Note: {fn} does not fit simulator3d/version.json «anhang.{key}» (size / checksum) - left out")
                    continue
                if seed:
                    ent["sig"] = _ED[1](seed, _sig_msg(v, fn, sha)).hex()
            else:                                         # not here (it is not in git): only an entry that was signed before
                o = old.get(key) if isinstance(old, dict) and isinstance(old.get(key), dict) else {}
                if all(o.get(k) == ent[k] for k in ent) and sig_ok(v, fn, sha, o.get("sig")):
                    ent["sig"] = str(o["sig"])            # exactly this number, file and checksum carry a valid signature
                else:
                    print(f"Note: {fn} missing and «anhang.{key}» {v} not signed before - left out (fetch it: werkzeuge/sim_anhang.py holen {v})")
                    continue
            sub[key] = ent
        if "win" in sub or "linux" in sub:
            blk["anhang"] = sub
    return blk if ("win" in blk or "linux" in blk) else None


