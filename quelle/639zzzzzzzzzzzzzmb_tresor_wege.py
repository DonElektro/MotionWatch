#@ MoveEye – Teil 639zzzzzzzzzzzzzmb: «🔐 Tresor», die Adressen (/tausch/tresor, /api/tresor…), Rechte, Push und Protokoll, «MoveEye sichern»
#@   (alle Einstellungen, WLAN-Passwörter und Schlüssel verschlüsselt in den Tresor und zurück). Wird von werkzeuge/bauen.py mit den anderen Teilen zusammengesetzt.
#@ Thema: rucksack, programm, rechte
#@ Einstieg: _639zzzzzzzzzzzzzmb_routes() (ROUTE_HOOKS), _ra_639zzzzzzzzzzzzzmb() (ROLE_HOOKS), trs_secure(), trs_snap_collect(), trs_snap_auto(), trs_snap_restore()
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/tresor_test.py, tresor_wege_selftest
#@ Entscheide: Besitzer 24.12.2026 00:17 (Codewort): nur https oder am Gerät selbst; keine Codes in Adressen; App-Schlüssel und Gäste nie; Push bei
#@   Notfall-Code und nach 5 Fehlversuchen; «MoveEye sichern» von selbst beim Öffnen, wenn sich etwas geändert hat, letzte 5
# ----------------------------------------------------------------------------
# Was settings_data() NICHT enthält und hier dazukommt (TRS_FILES, WLAN, Claude-Schlüssel): Zertifikat und Schlüssel der sicheren Seite, der
#   Push-Schlüssel (VAPID) und die angemeldeten Browser, Tailscale-Zertifikat, Orte, Homepage, Apple Home, GoPro, Claude-Profil und -Erinnerungen, die
#   gespeicherten WLAN-Netze mit Passwort, der Schlüssel des Claude-Programms. Bewusst nicht dabei: docs/tresor/FORMAT.md.
# Fehler nennen im Protokoll nur ihre Art, nie den Text (er könnte einen Namen enthalten).
# ----------------------------------------------------------------------------
TRS_PAGES = ("/tausch/tresor", "/tausch/tresor/")
TRS_API = "/api/tresor"


def _ra_639zzzzzzzzzzzzzmb(role, path, method, d, perms=None):   # everybody with a login sees the closed vault; what opens it is the password, not the role
    if path in TRS_PAGES:
        return method in ("GET", "HEAD")
    if path == TRS_API or path.startswith(TRS_API + "/"):
        return method in ("GET", "POST")
    return ROLE_NEXT


ROLE_HOOKS.append(_ra_639zzzzzzzzzzzzzmb)
APPKEY_DENY_PATHS.update(TRS_PAGES + (TRS_API,))             # (the longer addresses: trs_gate)
DEMO_BLOCK = tuple(DEMO_BLOCK) + (TRS_API,)                  # wraps: DEMO_BLOCK
TESTV_SKIP.update({"tresor", "tresor_versuche.json"})

TRESOR_WEB_PY = r'''
import base64 as _trs_b64

TRS_FILES = ("motionwatch_cert.pem", "motionwatch_key.pem", "webpush_vapid.pem", "webpush_subs.json", "tailscale_cert.pem", "tailscale_key.pem",
             "places.json", "spielbereich.json", "homepage.json", "gopro_ble.json", "claude_profil.json", "claude_erinnerungen.json",
             "homekit/setup.json")
TRS_CKEY = "@claude-api/key"                                 # the key of the Claude program (outside the data folder)
TRS_QUIET_KEYS = re.compile(r"(_last|_last_day|_seen|_seen_web|_seen_tk|_ticks|_since|_until|_status|_count|_hist)$|^(web_ui|ui_open|guide2|report_last|qs_layout|patrol_t|lock_snap)")
TRS_FILE_MAX = 1024 * 1024
TRS_PDF_MAX = 80 * 1024 * 1024


# ---- who, from where ------------------------------------------------------------------------------------------------------------------
def trs_secure(req):
    """https, or really this device itself (also its own address in the browser on the Pi); a proxy only when it says «https»"""
    if req.is_secure:
        return True
    ra = str(req.remote_addr or "").split("%")[0]
    fwd = req.headers.get("X-Forwarded-For") or req.headers.get("Forwarded") or req.headers.get("X-Forwarded-Host")
    if ra in ("127.0.0.1", "::1", "::ffff:127.0.0.1"):
        return not fwd or str(req.headers.get("X-Forwarded-Proto") or "").split(",")[0].strip().lower() == "https"
    return not fwd and ra in seclogin_own_ips()


def trs_who(g_):
    """(key, name, administrator). The key of the administrator is one that no user can have (a user may be called «admin»)"""
    w = tausch_who(g_)
    return "@admin" if w["is_admin"] else w["key"], w["name"], bool(w["is_admin"])


def trs_push_on():
    """can a message go out at all? (the same question as in tausch_push_send)"""
    try:
        n = getattr(WATCH_REF.get("w"), "notifier", None)
        return bool(n is not None and n.configured() and CFG.get("notify_on"))
    except Exception as _qe:
        log_quiet("tresor.push_on", _qe)
        return False


def trs_push(key, **kv):
    """to the administrator, without any content"""
    try:
        tausch_push_send(trf(key, None, **kv), "Vault", "/tausch/tresor")
    except Exception as _qe:
        log_quiet("tresor.push", _qe)


# ---- «back up MoveEye» -------------------------------------------------------------------------------------------------------------------
def _trs_wifi_all():
    """([{ssid, psk, prio}], problem) - the saved Wi-Fi networks with their passwords (NetworkManager)"""
    if wifi_backend() != "nm":
        return [], "Wi-Fi passwords could not be read on this device."
    out, bad = [], ""
    for n in _nm_saved():
        c, o, _e = _run(["nmcli", "-s", "-g", "802-11-wireless-security.psk", "connection", "show", "uuid", n["id"]], 15)
        psk = o.rstrip("\n") if c == 0 else ""
        if c != 0:
            bad = "Wi-Fi passwords could not be read on this device."
        out.append({"ssid": n["ssid"], "psk": psk, "prio": n["prio"]})
    return sorted(out, key=lambda x: x["ssid"]), bad


def trs_snap_collect():
    """everything that brings this MoveEye back: (dict, fingerprint of what matters)"""
    st = json.loads(json.dumps(settings_data()))
    files = {}
    for n in TRS_FILES:
        try:
            p = os.path.join(DATA_DIR, *n.split("/"))
            if os.path.getsize(p) <= TRS_FILE_MAX:
                with open(p, "rb") as f:
                    files[n] = _trs_b64.b64encode(f.read()).decode()
        except OSError:
            continue                                         # quiet: this device has no such file
    try:
        with open(pc_paths()["key"], "rb") as f:
            files[TRS_CKEY] = _trs_b64.b64encode(f.read(TRS_FILE_MAX)).decode()
    except Exception:
        pass                                                 # quiet: no Claude program here
    try:
        wifi, miss = _trs_wifi_all()
    except Exception as _qe:
        log_quiet("tresor.wifi", _qe)
        wifi, miss = [], "Wi-Fi passwords could not be read on this device."
    x = {"app": "MoveEye", "v": 1, "version": APP_VERSION, "t": int(time.time()), "settings": st, "files": files, "wifi": wifi, "miss": miss}
    c = {k: v for k, v in st.get("cfg", {}).items() if not TRS_QUIET_KEYS.search(k)}
    c["trusted"] = sorted(str(a.get("h")) for a in c.get("trusted", []) if isinstance(a, dict))
    fp = json.dumps([c, {k: v for k, v in st.items() if k not in ("cfg", "saved")}, files, wifi], sort_keys=True, default=str)
    return x, _trs_hash.sha256(fp.encode()).hexdigest()


def trs_snap_save(s, why="hand", force=True):
    """one more saved state in the vault (only when something changed, unless force); the last TRS_SNAPS stay"""
    x, fp = trs_snap_collect()
    with TRS["lock"]:
        if TRS["idx"] is None or s.get("dead"):
            raise TrsErr("The vault is closed.", 401, closed=True)
        sn = TRS["idx"]["snaps"]
        if not force and sn and sn[0].get("fp") == fp:
            return {"same": True}
    data = json.dumps(x, ensure_ascii=False).encode("utf-8")
    u = trs_up_start(s, "moveeye.json", len(data), "snap", {"fp": fp, "ver": APP_VERSION, "why": why})["up"]
    try:
        for a in range(0, max(1, len(data)), TRS_CHUNK):
            trs_up_chunk(s, u, a, data[a:a + TRS_CHUNK])
        r = trs_up_finish(s, u)
    except BaseException:
        trs_up_abort(s, u)
        raise
    log_event("sys", "Vault: MoveEye settings saved in the vault (%s)" % ("by itself" if why == "auto" else "by hand" if why == "hand" else "before playing back"))
    return dict(r, miss=x["miss"])


def trs_snap_auto(s):
    def run():
        try:
            trs_snap_save(s, "auto", False)
            s["snap_err"] = False
        except Exception as _qe:
            if not s.get("dead"):                            # (closed in the meantime: nothing is wrong)
                s["snap_err"] = True                         # the page says so
                log_quiet("tresor.snap", _qe)
    threading.Thread(target=run, daemon=True, name="tresor-sichern").start()


def trs_snap_read(s, iid):
    _i, g_ = trs_read(s, iid, snap=True)
    try:
        x = json.loads(b"".join(g_).decode("utf-8"))
        if x["app"] == "MoveEye" and isinstance(x["settings"], dict) and isinstance(x["settings"].get("cfg"), dict):
            return x
    except (ValueError, KeyError, TypeError):
        pass                                                 # quiet: the clear text follows
    raise TrsErr("This entry is damaged or was changed.", 422)


def trs_snap_info(s, iid):
    """what is in a saved state - without any secret"""
    x = trs_snap_read(s, iid)
    c = x["settings"]["cfg"]
    return {"t": x.get("t"), "ver": x.get("version"), "n": len(c), "users": len(c.get("users") or []), "wifi": len(x.get("wifi") or []),
            "files": len(x.get("files") or {}), "miss": str(x.get("miss") or "")}


def trs_snap_restore(s, iid):
    """play back: first the present state goes into the vault, then settings, files and Wi-Fi networks. Returns what was done"""
    x = trs_snap_read(s, iid)
    trs_snap_save(s, "before", True)
    st = json.loads(json.dumps(x["settings"]))
    want = str(st["cfg"].get("storage_path") or "")
    if want != str(CFG.get("storage_path") or "") and not (want and _tz_drive_ok(want)):
        st["cfg"].pop("storage_path", None)                  # (the drive of the old device is not here: the present place stays, with the vault)
    st["cfg"].pop("armed", None)                             # (playing back never switches the protection on or off)
    ok, err = import_settings(st)
    if not ok:
        raise TrsErr("The settings could not be played back.", 500)
    nf, bad = 0, 0
    for n, b in (x.get("files") or {}).items():
        try:
            if n == TRS_CKEY:
                p = pc_paths()["key"]
            elif n in TRS_FILES:
                p = os.path.join(DATA_DIR, *n.split("/"))
            else:
                continue
            os.makedirs(os.path.dirname(p), mode=0o700, exist_ok=True)
            trs_write(p, _trs_b64.b64decode(b, validate=True)); nf += 1
        except (OSError, ValueError) as _qe:
            bad += 1
            log_quiet("tresor.restore_file", _qe)
    nw, have = 0, set()
    try:
        have = {a["ssid"] for a in _nm_saved()} if wifi_backend() == "nm" else set()
    except Exception as _qe:
        log_quiet("tresor.wifi_have", _qe)
    for w in (x.get("wifi") or []):
        try:
            if w["ssid"] not in have:                        # (a network that is there keeps its present password)
                if wifi_save(w["ssid"], w.get("psk") or "", int(w.get("prio") or 0) >= 20)[0]:
                    nw += 1
                else:
                    bad += 1
        except Exception as _qe:
            bad += 1
            log_quiet("tresor.restore_wifi", _qe)
    log_event("sys", "Vault: MoveEye settings played back from the vault (%d files, %d Wi-Fi networks)" % (nf, nw))
    return {"files": nf, "wifi": nw, "bad": bad}


# ---- the reminder: a backup every three months ---------------------------------------------------------------------------------------------
def trs_remind(now=None):
    now = time.time() if now is None else now
    if not trs_exists():
        return False
    f = os.path.join(trs_dir(), "stand.json")
    if not trs_due(f, now) or now - float(trs_stand(f).get("push") or 0) < 30 * 86400:
        return False
    trs_stand_set(push=int(now))
    trs_push("Time for a backup of the vault: open it and download the backup file.")
    return True


def trs_remind_loop():
    time.sleep(600)
    while True:
        try:
            trs_remind()
            with TRS["lock"]:                                # half of a backup file that nobody finished
                if (TRS["imp"] is None or time.time() - TRS["imp"]["t"] > 7200) and trs_base()[0] and os.path.isdir(trs_imp_dir()):
                    trs_imp_drop()
        except Exception as _qe:
            log_quiet("tresor.remind", _qe)
        time.sleep(6 * 3600)


# ---- addresses --------------------------------------------------------------------------------------------------------------------------------
def trs_pdf(data, page):
    """one page of a PDF as a picture - over pipes, nothing is written to the card. (jpeg, number of pages)"""
    if not shutil.which("pdftoppm") or not shutil.which("pdfinfo"):
        raise TrsErr("This file can only be downloaded.", 415)
    try:
        r = subprocess.run(["pdfinfo", "-"], input=data, capture_output=True, timeout=30)
        m = re.search(rb"^Pages:\s+(\d+)", r.stdout, re.M)
        n = int(m.group(1)) if m else 0
        if not 1 <= page <= n:
            raise TrsErr("This file can only be downloaded.", 415)
        r = subprocess.run(["pdftoppm", "-jpeg", "-f", str(page), "-l", str(page), "-scale-to", "1700", "-"], input=data, capture_output=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        raise TrsErr("This file can only be downloaded.", 415)
    if not r.stdout.startswith(b"\xff\xd8"):
        raise TrsErr("This file can only be downloaded.", 415)
    return r.stdout, n


def _trs_routes(app, reply, body):
    from flask import Response, g, request
    from werkzeug.exceptions import ClientDisconnected

    def size_guard():                                        # before everything else: a too big body is not even read
        if request.path.startswith(TRS_API) and request.method == "POST":
            n = request.content_length
            if n is None or n > TRS_CHUNK + 65536:
                return Response(json.dumps({"ok": False, "error": "too big"}), 413, mimetype="application/json", headers={"Connection": "close"})
            sock = request.environ.get("werkzeug.socket")
            if sock is not None:
                try:
                    sock.settimeout(TZ_BODY_IDLE)
                except (OSError, AttributeError, ValueError):
                    pass                                     # quiet: only a limit against stalled phones
        return None
    app.before_request_funcs.setdefault(None, []).insert(0, size_guard)

    def answer(d, code=200):
        """(Content-Encoding «identity»: the gzip step of the web server would keep big answers in its memory)"""
        r = Response(json.dumps(d, ensure_ascii=False), code, mimetype="application/json")
        r.headers.update({"Cache-Control": "no-store", "Pragma": "no-cache", "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer",
                          "Content-Encoding": "identity"})
        return r

    def lang_(d=None):
        return norm_lang((d or {}).get("lang") or request.args.get("lang") or CFG.get("lang"))

    def gate():
        """not for app keys, not in the demo, only over a safe way"""
        if getattr(g, "appkey", None) or DEMO["on"]:
            raise TrsErr("not allowed for your user", 403)
        if not trs_secure(request):
            raise TrsErr("The vault opens only over the secure page (https).", 403, https=trs_https())
        if not trs_ready():
            raise TrsErr("The Python package «cryptography» is missing - the vault cannot be used.", 503)

    def trs_https():
        return seclogin_url(request).split("/api/")[0].split("/tausch/")[0] + "/tausch/tresor" if seclogin_https_port() else ""

    def ses(touch=True):
        return trs_get(request.headers.get("X-Tresor") or "", trs_who(g)[0], touch)

    def guarded(fn):
        def run(*a, **k):
            L = lang_()
            try:
                gate()
                return fn(*a, **k)
            except TrsErr as e:
                f = {k_: v for k_, v in e.fmt.items()}
                return answer(dict(e.more, ok=False, error=trf(e.key, L, **f) if f else tr(e.key, L)), e.status)
            except (ClientDisconnected, ConnectionError):
                return answer({"ok": False, "error": tr("The piece did not arrive completely.", L)}, 408)
            except Exception as e:                           # only the kind of the error, never its text
                log_event("web", "Vault: error %s in %s" % (type(e).__name__, (e.__traceback__.tb_next or e.__traceback__).tb_frame.f_code.co_name))
                return answer({"ok": False, "error": tr("That did not work.", L)}, 500)
        run.__name__ = "tresor_" + fn.__name__
        return run

    def wrong(name):
        def note(n):
            log_event("web", f"Vault: {n} wrong tries ({name})")
            trs_push("{n} wrong tries to open the vault ({who}).", n=n, who=name)
        return note

    def said(name, how, nf):
        log_event("web", f"Vault: opened by {name}" + (" with the EMERGENCY CODE" if nf else "") + how)
        if nf:
            trs_push("The vault was opened with the emergency code ({who}).", who=name)

    def tries(name, how):
        """what trs_open / trs_imp_open report: wrong tries, the address for the counter of the emergency code, the right emergency code at once"""
        return {"note": wrong(name), "ip": "" if web_pw_active() else request.remote_addr or "", "used": lambda: said(name, how, True)}

    def opened(tok, s, name, how):
        if s["mode"] != "nf":                                # (the emergency code: already said)
            said(name, how, False)
        if s["mode"] == "pw" and not how:
            trs_snap_auto(s)
        return {"ok": True, "token": tok, "left": trs_left(s)}

    @app.route("/tausch/tresor")
    @app.route("/tausch/tresor/")
    def tresor_page():
        if getattr(g, "appkey", None):
            return sx_err(403, "error")
        return Response(tresor_page_html(), mimetype="text/html", headers={
            "Cache-Control": "no-store", "Referrer-Policy": "no-referrer", "X-Frame-Options": "SAMEORIGIN"})

    def state():
        L = lang_()
        key, name, adm = trs_who(g)
        try:
            gate()
            b, prob = trs_base()
            if prob == "missing" or not b:
                raise TrsErr("The chosen drive is not plugged in - the vault is on it.", 503)
            return answer({"ok": True, "have": trs_exists(), "admin": adm, "wait": trs_wait(key),
                           "wait_nf": trs_wait(trs_nf_key(key, "" if web_pw_active() else request.remote_addr or "")), "push": trs_push_on(), "min": TRS_PW_MIN, "idle": int(TRS_IDLE),
                           "ro": prob == "ro", "pdf": bool(shutil.which("pdftoppm"))})
        except TrsErr as e:
            return answer(dict(e.more, ok=False, admin=adm, error=tr(e.key, L)))

    def act():
        d = body()
        L = lang_(d)
        a = str(d.get("action") or "")
        key, name, adm = trs_who(g)
        if a in ("setup", "aside") and not adm:
            raise TrsErr("Only the administrator can do this.", 403)
        if a == "setup":
            if d.get("sure") is not True:
                raise TrsErr("invalid value")
            tok, s, code = trs_setup(d.get("password"), key, name)
            log_event("web", f"Vault: set up by {name}")
            trs_snap_auto(s)
            return answer({"ok": True, "token": tok, "left": trs_left(s), "code": code, "qr": qr_svg(code)})
        if a == "open":
            tok, s = trs_open(d.get("password"), str(d.get("code") or ""), key, name, **tries(name, ""))
            return answer(opened(tok, s, name, ""))
        if a == "close":
            trs_close(request.headers.get("X-Tresor") or d.get("token") or "")
            return answer({"ok": True})
        if a == "aside":                                     # both codes lost: begin again; the old one stays on the drive
            if d.get("sure") is not True:
                raise TrsErr("invalid value")
            trs_aside()
            log_event("web", f"Vault: put aside by {name} (a new one can be set up; the old one stays on the drive)")
            trs_push("The vault was put aside ({who}). A new one can be set up.", who=name)
            return answer({"ok": True})
        if a.startswith("imp_"):
            if trs_exists():
                ses()
            elif not adm:
                raise TrsErr("Only the administrator can do this.", 403)
            if a == "imp_start":
                return answer(dict(trs_imp_start(d.get("size")), ok=True))
            if a == "imp_open":
                tok, s = trs_imp_open(d.get("password"), str(d.get("code") or ""), key, name, **tries(name, " (backup played back)"))
                return answer(opened(tok, s, name, " (backup played back)"))
            trs_imp_drop()
            return answer({"ok": True})
        s = ses(touch=a != "left")
        r = {}
        if a == "list":
            r = dict(trs_list(s), snap_err=bool(s.get("snap_err")))
        elif a == "get":
            r = trs_secret(s, d.get("id"))
        elif a == "save":
            r = trs_entry(s, d)
        elif a == "rename":
            trs_rename(s, d.get("id"), d.get("n"))
        elif a in ("trash", "untrash"):
            trs_trash(s, d.get("id"), a == "untrash")
        elif a == "purge":
            r = {"n": trs_purge(s, None if d.get("all") is True else str(d.get("id") or ""))}
        elif a == "up_start":
            r = trs_up_start(s, d.get("n"), d.get("size"))
        elif a == "up_finish":
            r = trs_up_finish(s, d.get("up"))
        elif a == "up_abort":
            trs_up_abort(s, d.get("up"))
        elif a == "password":
            trs_pw_change(s, d.get("old"), d.get("password"), wrong(name))
            log_event("web", f"Vault: password changed by {name}")
            trs_push("The password of the vault was changed ({who}).", who=name)
        elif a == "code_new":
            c = trs_code_make(s)
            r = {"code": c, "qr": qr_svg(c)}
        elif a == "code_ok":
            new = bool(s.get("code"))
            trs_code_ok(s)
            if new:
                log_event("web", f"Vault: new emergency code by {name}, the old one is not valid any more")
                trs_push("The vault has a new emergency code ({who}), the old paper is not valid any more.", who=name)
        elif a == "backup":
            t = _trs_rand.token_urlsafe(24)
            with TRS["lock"]:
                now = time.monotonic()
                TRS["tick"] = {k: v for k, v in TRS["tick"].items() if now - v[0] < 120}
                TRS["tick"][t] = (now, key)
            r = {"url": TRS_API + "/sicherung/" + t}
        elif a == "later":
            trs_stand_set(later=int(time.time()) - TRS_REMIND + 14 * 86400)
        elif a == "snap":
            r = trs_snap_save(s, "hand", True)
            r["miss"] = tr(r.get("miss") or "", L) if r.get("miss") else ""
        elif a == "snap_info":
            r = trs_snap_info(s, d.get("id"))
            r["miss"] = tr(r["miss"], L) if r["miss"] else ""
        elif a == "snap_restore":
            if d.get("sure") is not True:
                raise TrsErr("invalid value")
            if CFG.get("lock_on"):
                raise TrsErr("locked - settings can only be changed after unlocking (PIN)", 423)
            r = trs_snap_restore(s, d.get("id"))
            trs_push("MoveEye settings were played back from the vault ({who}).", who=name)
        elif a not in ("left", "touch"):
            raise TrsErr("unknown action")
        return answer(dict(r, ok=True, left=trs_left(s)))

    def chunk():
        """one piece of a file (raw bytes) - encrypted before it touches the drive"""
        data = request.get_data(cache=False)
        if request.content_length is not None and len(data) != request.content_length:
            raise ConnectionError("short")
        off = _tz_int(request.args.get("off"), -1)
        up = str(request.args.get("up") or "")
        if request.args.get("imp"):
            if trs_exists():
                ses()
            elif not trs_who(g)[2]:
                raise TrsErr("Only the administrator can do this.", 403)
            return answer({"ok": True, "have": trs_imp_chunk(up, off, data)})
        s = ses()
        return answer({"ok": True, "have": trs_up_chunk(s, up, off, data), "left": trs_left(s)})

    def file_(fid):
        s = ses()
        i, gen = trs_read(s, fid)
        first = next(gen)                                    # (damaged at the beginning: a clear answer instead of half a file)

        def out():
            yield first
            for c in gen:
                yield c
        r = Response(out(), mimetype="application/octet-stream", headers={
            "Content-Length": str(i["z"]), "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer",
            "Content-Security-Policy": "sandbox; default-src 'none'", "Content-Encoding": "identity"})
        r.call_on_close(gen.close)
        return r

    def pdf(fid, n):
        s = ses()
        i, gen = trs_read(s, fid)
        if i["z"] > TRS_PDF_MAX or tausch_ext(i["n"]) != "pdf":
            gen.close()
            raise TrsErr("This file can only be downloaded.", 415)
        pic, pages = trs_pdf(b"".join(gen), n)
        s["last"] = time.monotonic()
        return Response(pic, mimetype="image/jpeg", headers={"Cache-Control": "no-store", "X-Pages": str(pages), "X-Content-Type-Options": "nosniff"})

    def backup(tick):
        """the backup (only encrypted things) over an address that is good for two minutes and for this person"""
        with TRS["lock"]:
            t = TRS["tick"].get(tick)
        if not t or time.monotonic() - t[0] > 120 or t[1] != trs_who(g)[0]:
            raise TrsErr("This address is not valid any more - tap the button again.", 404)
        size, gen, free = trs_backup_parts()
        log_event("web", f"Vault: backup file downloaded ({trs_who(g)[1]})")
        name = "moveeye_tresor_" + datetime.now().strftime("%Y-%m-%d_%H%M") + ".tar"
        r = Response(gen, mimetype="application/octet-stream", headers={
            "Content-Length": str(size), "Content-Disposition": f'attachment; filename="{name}"', "Cache-Control": "no-store",
            "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer"})
        r.call_on_close(free)
        return r

    app.add_url_rule(TRS_API, "tresor_state", state, methods=["GET"])
    app.add_url_rule(TRS_API, "tresor_act", guarded(act), methods=["POST"])
    app.add_url_rule(TRS_API + "/chunk", "tresor_chunk", guarded(chunk), methods=["POST"])
    app.add_url_rule(TRS_API + "/file/<fid>", "tresor_file", guarded(file_), methods=["GET"])
    app.add_url_rule(TRS_API + "/pdf/<fid>/<int:n>", "tresor_pdf", guarded(pdf), methods=["GET"])
    app.add_url_rule(TRS_API + "/sicherung/<tick>", "tresor_sicherung", guarded(backup), methods=["GET"])
    if not any(t.name == "tresor-erinnern" for t in threading.enumerate()):
        threading.Thread(target=trs_remind_loop, daemon=True, name="tresor-erinnern").start()
'''
zd_exec(TRESOR_WEB_PY and "\n" * 32 + TRESOR_WEB_PY, "639zzzzzzzzzzzzzmb_tresor_wege.py")   # the line numbers are those of this file


def _639zzzzzzzzzzzzzmb_routes(app, reply, body):              # (without the data zip there is no vault, everything else works)
    if "_trs_routes" in globals():
        _trs_routes(app, reply, body)


ROUTE_HOOKS.append(_639zzzzzzzzzzzzzmb_routes)


def tresor_wege_selftest():
    for r_ in ("family", "kid", "friend", "view", "custom"):
        assert role_allows(r_, "/tausch/tresor", "GET", {}, set()) and role_allows(r_, "/api/tresor", "POST", {}, set())
        assert not role_allows(r_, "/tausch/tresor", "POST", {}, set())
    assert "/api/tresor" in APPKEY_DENY_PATHS and "/api/tresor" in DEMO_BLOCK
    x, a = trs_snap_collect()
    assert a == trs_snap_collect()[1] and x["settings"]["cfg"]
    for k in ("hotspot_password", "ntfy_topic_info", "web_pw_hash", "users", "blinki_cloud_key", "hp_key"):
        assert k in x["settings"]["cfg"] and not TRS_QUIET_KEYS.search(k), k
    return "rights, saved state complete and stable"


SELFTEST_EXTRA.append(("«Vault»: addresses (639zzzzzzzzzzzzzmb)", tresor_wege_selftest))
