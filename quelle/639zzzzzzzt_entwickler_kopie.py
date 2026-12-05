#@ MoveEye – Teil 639zzzzzzzt: «Entwickler-Kopie» – eine Kopie des ganzen Repositorys (git clone) für eigene Änderungen mit Claude Code, Einstellungen › System (Web + Fenster, nur Administrator); auffrischen nie überschreibend, nach einem MoveEye-Update von selbst, mit Frage bei eigenen Änderungen. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
# ----------------------------------------------------------------------------
# Auftrag des Besitzers (05.12.2026, bestätigt; Ergänzung «nach jedem Release von selbst auffrischen» am selben Tag):
#   Anlegen      «git clone --depth 50 --single-branch --branch main --no-tags» von GitHub (DK_URL) in den Ordner devcopy_dir
#                (Standard ~/Desktop/Claude/MotionWatch). Zuerst in einen versteckten Nachbarordner, erst fertig wird er umbenannt
#                (ein Abbruch lässt nie eine halbe Kopie liegen). Vorher: freier Platz (DK_NEED + die Grenze des Rucksacks
#                tausch_free_gb), nie während eines Alarms (hp_quiet), nie zweimal gleichzeitig, Zeitlimit pro git-Schritt.
#   Ordner       streng geprüft (dk_check_dir): nur unter dem Home des MoveEye-Benutzers (nicht das Home selbst), keine
#                versteckten Ordner (.config, .ssh …), nie das Programm-Verzeichnis, DATA_DIR oder ~/.config/motionwatch (auch
#                nicht darüber oder darin), Verknüpfungen aufgelöst, ein bestehender Ordner nur leer.
#   Auffrischen  nie überschreiben: «git fetch origin main», dann nur wenn «git status» sauber ist «git merge --ff-only FETCH_HEAD»
#                (= pull --ff-only). Sonst Meldung «Du hast eigene Änderungen (n Dateien) – nicht überschrieben» und die Frage:
#                «Eigene Änderungen sichern und auffrischen» (Zweig sicherung-<Datum> mit einem Commit aller Änderungen, zurück
#                auf main, dann ff; eigene Commits auf main bleiben im Sicherungszweig, main geht mit «reset --keep» auf GitHub),
#                «Behalten (nicht auffrischen)» oder «Später fragen» (24 h). Nie stash, nie reset --hard, nie clean.
#   von selbst   nach einem Update von MoveEye (neue APP_VERSION, gemerkt in DATA_DIR/entwickler_kopie.json) einmal: frühestens
#                DK_AUTO_S nach dem Start, wenn es ruhig ist und das Internet nicht weg ist (wartet höchstens 6 h). Sauber ->
#                aufgefrischt + Protokoll; eigene Änderungen -> nichts angefasst, Frage im Web (Einstellungen › System und ein
#                Balken oben auf den Seiten des Administrators), im Fenster, und eine Push-Nachricht.
#   Hinweis      «GitHub main ist neuer als die Kopie»: höchstens 1× pro Stunde «git ls-remote» (nur wenn jemand die Seite / das
#                Fenster offen hat), nie während einer Arbeit.
#   nie          die Kopie starten, das echte Programm-Verzeichnis anfassen, auf dem Webspace (Host) etwas tun (nur Hinweis),
#                ohne Linux; fehlt git: freundliche Meldung (sudo apt install git).
# Test: werkzeuge/entwickler_kopie_test.py (lokales Ersatz-Repository über file://, kein Netz).
# ----------------------------------------------------------------------------
DK_URL = "https://github.com/DonElektro/MotionWatch.git"
DK_DEF = {"devcopy_dir": "~/Desktop/Claude/MotionWatch"}
DK_SECTION = "Developer copy"
DK_DEPTH = 50
DK_NEED = 1536 * 1024 * 1024        # a shallow copy is about 0.8 GB (Dec. 2026) - room to grow
DK_CLONE_S = 1800                   # git clone at most (slow mobile internet)
DK_FETCH_S = 900                    # git fetch at most
DK_LOCAL_S = 60                     # local git steps (status, merge, commit …)
DK_LSREMOTE_S = 30
DK_CHECK_S = 3600.0                 # «main is newer»: at most once an hour
DK_AUTO_S = 120.0                   # after an update: not before this many seconds after the start
DK_AUTO_WAIT_S = 6 * 3600.0
DK_LATER_S = 24 * 3600.0            # «Ask later»
DK_PATHS = ("/api/devcopy",)
DK = {"lock": threading.Lock(), "busy": "", "msg": "", "err": "", "t": 0.0, "remote": "", "rt": 0.0, "rbusy": False, "auto": False}
for _k, _v in DK_DEF.items():
    CFG.setdefault(_k, _v); DEFAULTS.setdefault(_k, _v); FACTORY_CFG.setdefault(_k, _v)
USER_SETTINGS_DENY.update(DK_DEF); APPKEY_DENY_KEYS.update(DK_DEF); LOCK_DENY_KEYS.update(DK_DEF)
APPKEY_DENY_PATHS.update(DK_PATHS)
LOCK_DENY_PATHS.update(DK_PATHS)


# ---- where, with what -------------------------------------------------------------------------------------------------------------
def dk_url():
    return os.environ.get("MW_TEST_DEVCOPY_URL") or DK_URL


def dk_git():
    """git, looked up in PATH (tests: only in MW_TEST_DEVCOPY_PATH)"""
    tp = os.environ.get("MW_TEST_DEVCOPY_PATH")
    return shutil.which("git", path=tp) if tp else shutil.which("git")


def dk_home():
    return os.path.realpath(os.path.expanduser("~"))


def dk_on_host():
    try:
        return bool(HOST.get("on"))
    except NameError:
        return False


def dk_platform():
    """"" = a developer copy is possible here, otherwise the English reason"""
    if dk_on_host():
        return "On the web space MoveEye makes no developer copy - only on the Raspberry Pi or a Linux computer with git."
    if not sys.platform.startswith("linux"):
        return "Only on the Raspberry Pi or a Linux computer with git."
    if not dk_git():
        return "git is missing - in a terminal: sudo apt install git"
    return ""


def dk_quiet():
    try:
        return bool(hp_quiet())
    except NameError:
        return not LED.get("alarm")


def dk_free(path):
    """free bytes on the drive of path (the nearest folder that exists)"""
    p = path
    while p and not os.path.isdir(p):
        p2 = os.path.dirname(p)
        if p2 == p:
            break
        p = p2
    try:
        return shutil.disk_usage(p or "/").free
    except OSError:
        return 0


def dk_min_free():
    try:
        return int(tausch_limits()["min_free"])
    except Exception:
        return 2 * 1024 ** 3


def _dk_fmt(n, L):
    try:
        return tausch_fmt(n, L)
    except Exception:
        return "%.1f GB" % (float(n) / 1024 ** 3)


def _dk_inside(a, b):
    """a is b or inside b"""
    return a == b or a.startswith(b.rstrip(os.sep) + os.sep)


def dk_check_dir(raw=None):
    """(absolute real path, "") or ("", English reason) - only inside the home of the MoveEye user, never hidden folders, never
    the program folder or the data of MoveEye"""
    s = str(CFG.get("devcopy_dir") if raw is None else raw or "").strip()
    if not s or len(s) > 300 or any(ord(c) < 32 for c in s):
        return "", "Folder: enter a path like ~/Desktop/Claude/MotionWatch"
    p = os.path.expanduser(s)
    if not os.path.isabs(p):
        return "", "Folder: enter a path like ~/Desktop/Claude/MotionWatch"
    home = dk_home()
    rp = os.path.realpath(os.path.normpath(p))
    if rp == home or not _dk_inside(rp, home):
        return "", "Folder: only inside your home folder"
    if any(x.startswith(".") for x in os.path.relpath(rp, home).split(os.sep)):
        return "", "Folder: no hidden folders (starting with a dot)"
    prog = os.path.realpath(os.path.dirname(os.path.abspath(globals().get("__file__") or sys.argv[0] or ".")))
    bad = [os.path.realpath(DATA_DIR), os.path.realpath(os.path.join(home, ".config", "motionwatch"))]
    if prog != home:
        bad.append(prog)
    for b in bad:
        if _dk_inside(rp, b) or _dk_inside(b, rp):
            return "", "Folder: never the folder of the running MoveEye or its data"
    if os.path.exists(rp) and not os.path.isdir(rp):
        return "", "Folder: there are other files in it - choose an empty or new folder"
    return rp, ""


def _dk_env():
    return dict(os.environ, GIT_TERMINAL_PROMPT="0", LC_ALL="C", LANG="C", GIT_ASKPASS="", SSH_ASKPASS="")


def dk_run(args, cwd=None, timeout=DK_LOCAL_S):
    """(returncode, output) of one git command - never asks, never longer than timeout (124)"""
    g = dk_git()
    if not g:
        return 127, "git missing"
    try:
        r = subprocess.run([g] + list(args), cwd=cwd, capture_output=True, text=True, timeout=timeout, env=_dk_env(), stdin=subprocess.DEVNULL)
        return r.returncode, ((r.stdout or "") + (r.stderr or "")).strip()
    except subprocess.TimeoutExpired:
        return 124, "timeout"
    except (OSError, subprocess.SubprocessError, ValueError) as e:
        return 1, str(e)[:200]


def dk_why(out, rc):
    low = (out or "").lower()
    if rc == 124:
        return "git took too long - try again later"
    if rc == 127:
        return "git is missing - in a terminal: sudo apt install git"
    if any(x in low for x in ("could not resolve", "unable to access", "network is unreachable", "connection timed out", "failed to connect",
                              "could not read from remote", "does not appear to be a git repository", "transport", "not allowed")):
        return "no internet or GitHub not reachable - try again with internet"
    if "no space left" in low:
        return "Not enough free space for the copy."
    return "git could not do it"


def _dk_same_url(a, b):
    n = lambda u: str(u or "").strip().rstrip("/").removesuffix(".git").rstrip("/").lower()
    return n(a) == n(b)


# ---- the state of the copy ----------------------------------------------------------------------------------------------------
def dk_info(path):
    """{} without a copy, else head, short, ct, branch, dirty (number of files), ours (origin is the MoveEye repository)"""
    if not path or not os.path.isdir(os.path.join(path, ".git")):
        return {}
    i = {"head": "", "short": "", "ct": 0, "branch": "", "dirty": 0, "ours": False}
    rc, o = dk_run(["log", "-1", "--format=%H %h %ct"], path)
    if rc == 0 and o:
        try:
            i["head"], i["short"], ct = o.split()[:3]
            i["ct"] = int(ct)
        except ValueError:
            pass
    rc, o = dk_run(["rev-parse", "--abbrev-ref", "HEAD"], path)
    i["branch"] = o if rc == 0 else ""
    rc, o = dk_run(["status", "--porcelain"], path)
    i["dirty"] = len([x for x in o.splitlines() if x.strip()]) if rc == 0 else 0
    rc, o = dk_run(["remote", "get-url", "origin"], path)
    i["ours"] = rc == 0 and _dk_same_url(o, dk_url())
    return i


def _dk_date(ct):
    return time.strftime("%d.%m.%Y %H:%M", time.localtime(ct)) if ct else "?"


def dk_newer(path, info):
    """True when GitHub main (the last ls-remote / fetch) is newer than the copy"""
    r = DK.get("remote") or ""
    if not r or not info.get("head") or r == info["head"]:
        return False
    if dk_run(["cat-file", "-e", r + "^{commit}"], path)[0] == 0:
        return dk_run(["merge-base", "--is-ancestor", r, "HEAD"], path)[0] != 0
    return True


def _dk_remote_work():
    try:
        rc, o = dk_run(["ls-remote", dk_url(), "refs/heads/main"], dk_home(), DK_LSREMOTE_S)
        if rc == 0 and o:
            DK["remote"] = o.split()[0]
    finally:
        DK["rbusy"] = False


def dk_remote_tick(now=None, wait=False):
    """at most once an hour: what is GitHub main? (only with a copy, not while git works, not when the internet is gone)"""
    now = time.time() if now is None else now
    if DK["rbusy"] or DK["busy"] or now - DK["rt"] < DK_CHECK_S or dk_platform():
        return False
    if (STATE.get("net") or {}).get("online") is False:
        return False
    path, why = dk_check_dir()
    if why or not os.path.isdir(os.path.join(path, ".git")):
        return False
    DK.update(rt=now, rbusy=True)
    if wait:
        _dk_remote_work()
    else:
        threading.Thread(target=_dk_remote_work, daemon=True, name="devcopy-ls").start()
    return True


# ---- the question after an update (own changes) ----------------------------------------------------------------------------------
def _dk_file():
    return os.path.join(DATA_DIR, "entwickler_kopie.json")


def dk_mem():
    try:
        with open(_dk_file(), encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def dk_mem_set(**kw):
    d = dk_mem()
    for k, v in kw.items():
        if v is None:
            d.pop(k, None)
        else:
            d[k] = v
    try:
        os.makedirs(DATA_DIR, exist_ok=True)
        with open(_dk_file() + ".tmp", "w", encoding="utf-8") as f:
            json.dump(d, f)
        os.replace(_dk_file() + ".tmp", _dk_file())
    except OSError:
        pass
    return d


def dk_ask(now=None):
    """the open question {n, t, ver, later} or None (hidden while «Ask later» runs)"""
    a = dk_mem().get("ask")
    if not isinstance(a, dict):
        return None
    now = time.time() if now is None else now
    if a.get("later") and now - float(a["later"]) < DK_LATER_S:
        return None
    return a


def dk_push(text):
    try:
        WATCH_REF["w"].notifier.info(text, title="MoveEye")
        return True
    except Exception:
        return False


# ---- the work -------------------------------------------------------------------------------------------------------------------
def _dk_done(msg="", err="", **fmt):
    DK.update(busy="", msg=msg, err=err, t=time.time(), fmt=fmt)


def _dk_create(path):
    parent, name = os.path.dirname(path), os.path.basename(path)
    tmp = os.path.join(parent, ".%s.unfertig-%d-%d" % (name, os.getpid(), int(time.time())))
    try:
        os.makedirs(parent, exist_ok=True)
        rc, out = dk_run(["clone", "--depth", str(DK_DEPTH), "--single-branch", "--branch", "main", "--no-tags", dk_url(), tmp], parent, DK_CLONE_S)
        if rc != 0:
            raise RuntimeError(dk_why(out, rc) + "|" + out[-160:])
        if os.path.isdir(path):
            os.rmdir(path)                                      # only an empty folder (checked before)
        os.rename(tmp, path)
    except Exception as e:
        shutil.rmtree(tmp, ignore_errors=True)                  # only the folder made just now
        why, _s, tail = str(e).partition("|")
        why = why if why in _DK_REASONS else "git could not do it"
        log_event("sys", "Developer copy: not created: " + why + (" (" + tail.strip().splitlines()[-1][:120] + ")" if tail.strip() else ""))
        _dk_done(err=why)
        return False
    i = dk_info(path)
    DK["remote"] = i.get("head", ""); DK["rt"] = time.time()
    dk_mem_set(ver=APP_VERSION, ask=None)
    log_event("sys", "Developer copy created: %s (%s) in %s" % (i.get("short"), _dk_date(i.get("ct")), path))
    _dk_done(msg="Copy created: {sha} ({date}).", sha=i.get("short", "?"), date=_dk_date(i.get("ct")))
    return True


def _dk_fetch(path):
    rc, out = dk_run(["fetch", "--no-tags", "origin", "main"], path, DK_FETCH_S)
    if rc != 0:
        return dk_why(out, rc) + "|" + out[-160:]
    rc, o = dk_run(["rev-parse", "FETCH_HEAD"], path)
    if rc == 0:
        DK["remote"] = o.strip(); DK["rt"] = time.time()
    return ""


def _dk_refresh(path, auto=False, backup=False):
    """fetch, then fast-forward only when clean; with own changes: the question (nothing touched) or - backup=True - first the
    branch sicherung-<date> with everything, then main to GitHub"""
    i = dk_info(path)
    if not i:
        _dk_done(err="There is no copy in this folder yet - «Create developer copy» first."); return "none"
    if not i["ours"]:
        _dk_done(err="This folder is a different git repository - nothing changed."); return "other"
    if i["branch"] != "main":
        _dk_done(err="The copy is on another branch ({b}) - switch back to main; nothing overwritten.", b=i["branch"] or "?"); return "branch"
    e = _dk_fetch(path)
    if e:
        why, _s, tail = e.partition("|")
        log_event("sys", "Developer copy: refresh failed: " + why + (" (" + tail.strip()[-120:] + ")" if tail.strip() else ""))
        _dk_done(err=why); return "fail"
    n = dk_info(path)["dirty"]
    saved = ""
    if n and not backup:
        dk_mem_set(ask={"n": n, "t": int(time.time()), "ver": APP_VERSION, "auto": bool(auto)})
        log_event("sys", "Developer copy: own changes (%d files) - not overwritten%s" % (n, " (after the update, question asked)" if auto else ""))
        _dk_done(err="You have own changes ({n} files) - nothing overwritten.", n=n)
        return "dirty"
    if backup:
        saved = base = "sicherung-" + time.strftime("%Y%m%d-%H%M%S")
        for k in range(2, 50):                                   # never an existing branch
            if dk_run(["rev-parse", "--verify", "--quiet", "refs/heads/" + saved], path)[0] != 0:
                break
            saved = "%s-%d" % (base, k)
        rc, out = dk_run(["switch", "-c", saved], path)
        if rc != 0:
            _dk_done(err="git could not do it"); log_event("sys", "Developer copy: backup branch failed: " + out[-120:]); return "fail"
        if n:
            dk_run(["add", "-A"], path)
            ident = [] if dk_run(["config", "user.email"], path)[0] == 0 else ["-c", "user.name=MoveEye", "-c", "user.email=moveeye@localhost"]
            rc, out = dk_run(ident + ["commit", "-q", "--no-verify", "-m", "Sicherung eigener Änderungen (MoveEye, %s)" % time.strftime("%d.%m.%Y %H:%M")], path)
            if rc != 0:
                dk_run(["switch", "main"], path)
                _dk_done(err="git could not do it"); log_event("sys", "Developer copy: backup commit failed: " + out[-120:]); return "fail"
        rc, out = dk_run(["switch", "main"], path)
        if rc != 0:
            _dk_done(err="git could not do it"); log_event("sys", "Developer copy: back to main failed: " + out[-120:]); return "fail"
    rc, out = dk_run(["merge", "--ff-only", "FETCH_HEAD"], path)
    if rc != 0 and backup:
        rc, out = dk_run(["reset", "--keep", "FETCH_HEAD"], path)     # own commits of main: safe in the branch sicherung-…
    if rc != 0:
        dk_mem_set(ask={"n": 0, "t": int(time.time()), "ver": APP_VERSION, "auto": bool(auto), "commits": True})
        log_event("sys", "Developer copy: own commits - not overwritten")
        _dk_done(err="Your copy has own commits - nothing overwritten (only a fast-forward is allowed)."); return "commits"
    i2 = dk_info(path)
    dk_mem_set(ver=APP_VERSION, ask=None)
    same = i2.get("head") == i.get("head")
    log_event("sys", "Developer copy %s: %s (%s)%s%s" % ("already up to date" if same else "refreshed", i2.get("short"), _dk_date(i2.get("ct")),
                                                        " - own changes saved in the branch " + saved if saved else "", " (after the update)" if auto else ""))
    if saved:
        _dk_done(msg="Your changes are saved in the branch «{b}». The copy is now up to date: {sha} ({date}).", b=saved, sha=i2.get("short", "?"), date=_dk_date(i2.get("ct")))
    elif same:
        _dk_done(msg="The copy was already up to date: {sha} ({date}).", sha=i2.get("short", "?"), date=_dk_date(i2.get("ct")))
    else:
        _dk_done(msg="Copy refreshed: {sha} ({date}).", sha=i2.get("short", "?"), date=_dk_date(i2.get("ct")))
    return "ok"


def _dk_work(action, path, auto):
    try:
        if action == "create":
            return _dk_create(path)
        return _dk_refresh(path, auto=auto, backup=(action == "backup"))
    except Exception as e:                                         # never a crash: only the message
        log_event("sys", "Developer copy: " + e.__class__.__name__)
        _dk_done(err="git could not do it")
        return "fail"


def dk_start(action, auto=False, wait=False):
    """create / refresh / backup (= save own changes, then refresh). -> (started, English reason when not)"""
    why = dk_platform()
    if why:
        return False, why
    if not dk_quiet():
        return False, "Not during an alarm - try again in a few minutes."
    path, why = dk_check_dir()
    if why:
        return False, why
    exists = os.path.isdir(os.path.join(path, ".git"))
    if action == "create":
        if exists:
            return False, "The copy is already there - «Refresh copy» brings it up to date."
        if os.path.isdir(path) and os.listdir(path):
            return False, "Folder: there are other files in it - choose an empty or new folder"
        free = dk_free(path)
        if free - DK_NEED < dk_min_free():
            DK["fmt"] = {}
            return False, "Not enough free space: the copy needs about {need}, free are {free}."
    elif action in ("refresh", "backup"):
        if not exists:
            return False, "There is no copy in this folder yet - «Create developer copy» first."
    else:
        return False, "?"
    with DK["lock"]:
        if DK["busy"] or DK["rbusy"]:
            return False, "git is working on the copy …"
        DK.update(busy=action, msg="", err="", fmt={})
    if wait:
        _dk_work(action, path, auto)
    else:
        threading.Thread(target=_dk_work, args=(action, path, auto), daemon=True, name="devcopy").start()
    return True, ""


def dk_choice(choice):
    """the answer to the question: backup / keep / later"""
    if choice == "keep":
        dk_mem_set(ver=APP_VERSION, ask=None)
        log_event("sys", "Developer copy: own changes kept, not refreshed")
        _dk_done(msg="Kept - the copy was not refreshed.")
        return True, ""
    if choice == "later":
        a = dk_mem().get("ask")
        if isinstance(a, dict):
            a["later"] = int(time.time()); dk_mem_set(ask=a)
        _dk_done(msg="I ask again later (in 24 hours or at the next start).")
        return True, ""
    if choice == "backup":
        return dk_start("backup")
    return False, "?"


# ---- after an update of MoveEye: refresh once by itself -----------------------------------------------------------------------
def dk_auto_due():
    if dk_platform():
        return False
    path, why = dk_check_dir()
    if why or not os.path.isdir(os.path.join(path, ".git")):
        return False
    return dk_mem().get("ver") != APP_VERSION


def dk_auto_tick():
    """one step: "" = wait, otherwise what happened (the version is then done)"""
    if not dk_auto_due():
        if not dk_platform() and dk_mem().get("ver") != APP_VERSION and not dk_mem().get("ask"):
            dk_mem_set(ver=APP_VERSION)                            # no copy: nothing to do for this version
        return "not needed"
    if not dk_quiet() or (STATE.get("net") or {}).get("online") is False or DK["busy"] or DK["rbusy"]:
        return ""
    started, why = dk_start("refresh", auto=True, wait=True)
    if not started:
        return ""
    if dk_mem().get("ask") and dk_mem()["ask"].get("ver") == APP_VERSION:
        dk_mem_set(ver=APP_VERSION)
        a = dk_mem()["ask"]
        L = cur_lang()
        txt = (tr("Developer copy: you have own changes ({n} files) - nothing overwritten. Settings → System → Developer copy: save and refresh, keep or ask later.", L).format(n=a.get("n", 0))
               if a.get("n") else tr("Developer copy: your copy has own commits - nothing overwritten. Settings → System → Developer copy.", L))
        dk_push(txt)
        return "asked"
    if DK["err"]:
        if DK["err"] in ("no internet or GitHub not reachable - try again with internet", "git took too long - try again later"):
            return ""                                               # try again in a while
        dk_mem_set(ver=APP_VERSION)
        return DK["err"]
    return "ok"


def _dk_auto_worker():
    try:
        time.sleep(float(os.environ.get("MW_TEST_DEVCOPY_AUTO") or DK_AUTO_S))
    except ValueError:
        time.sleep(DK_AUTO_S)
    t0 = time.time()
    while time.time() - t0 < DK_AUTO_WAIT_S:
        try:
            if dk_auto_tick():
                return
        except Exception as e:
            log_event("sys", "Developer copy: automatic refresh: " + e.__class__.__name__)
            return
        time.sleep(60)


# ---- one state for the web page and the window ------------------------------------------------------------------------------------
def _dk_t(key, L, fmt=None):
    s = tr(key, L)
    try:
        return s.format(**(fmt or {}))
    except (KeyError, IndexError, ValueError):
        return s


def dk_state(lang=None, check=True):
    L = norm_lang(lang) if lang else cur_lang()
    plat = dk_platform()
    raw = str(CFG.get("devcopy_dir") or "")
    path, pwhy = dk_check_dir()
    info = dk_info(path) if (path and not plat) else {}
    if check and info and not plat:
        dk_remote_tick()
    newer = bool(info) and dk_newer(path, info)
    ask = dk_ask() if info else None
    busy = DK["busy"]
    lines = []
    if plat:
        lines.append(tr(plat, L))
    elif pwhy:
        lines.append("⚠ " + tr(pwhy, L))
    elif not info:
        lines.append(tr("not created yet", L) + " · " + path)
    else:
        lines.append(path)
        lines.append(tr("State of the copy", L) + ": " + (info.get("short") or "?") + " · " + _dk_date(info.get("ct")) + ("" if info.get("branch") in ("main", "") else " · " + info["branch"]))
        lines.append(_dk_t("own changes: {n} files", L, {"n": info.get("dirty", 0)}))
        if not info.get("ours"):
            lines.append("⚠ " + tr("This folder is a different git repository - nothing changed.", L))
        if newer:
            lines.append("⬆ " + tr("GitHub main is newer than the copy - «Refresh copy» fetches it.", L))
    fmt = dict(DK.get("fmt") or {})
    msg = _dk_t(DK["msg"], L, fmt) if DK["msg"] else ""
    err = _dk_t(DK["err"], L, fmt) if DK["err"] else ""
    ask_txt = ""
    if ask:
        ask_txt = (_dk_t("You have own changes ({n} files) - nothing overwritten. What should happen?", L, {"n": ask.get("n", 0)}) if ask.get("n")
                   else tr("Your copy has own commits - nothing overwritten. What should happen?", L))
    return {
        "ok": True, "can": not plat, "host": dk_on_host(), "git": bool(dk_git()), "dir": raw, "path": path, "exists": bool(info),
        "busy": busy, "newer": newer, "dirty": info.get("dirty", 0) if info else 0, "short": info.get("short", "") if info else "",
        "lines": lines, "msg": msg, "err": err, "ask": bool(ask), "ask_text": ask_txt,
        "busy_text": tr({"create": "creating the copy … (a few minutes)", "refresh": "refreshing the copy …", "backup": "saving your changes and refreshing …"}.get(busy, ""), L) if busy else "",
        "t": {k: tr(v, L) for k, v in (("title", DK_SECTION), ("folder", "Folder"), ("save", "Save folder"), ("create", "📥 Create developer copy"),
                                       ("refresh", "🔄 Refresh copy"), ("backup", "💾 Save own changes and refresh"), ("keep", "✋ Keep (do not refresh)"),
                                       ("later", "⏰ Ask later"), ("note", "A copy of the whole MoveEye repository from GitHub for your own changes with Claude Code. It never runs by itself and never replaces this MoveEye; after an update of MoveEye it is refreshed by itself (never over your own changes)."),
                                       ("claude", "Start Claude Code there:"))},
        "cmd": "cd " + (raw if raw.startswith("~") else path or raw) + " && claude",
    }


def dk_set_dir(raw):
    path, why = dk_check_dir(raw)
    if why:
        return False, why
    if DK["busy"]:
        return False, "git is working on the copy …"
    CFG["devcopy_dir"] = str(raw).strip()
    DK.update(remote="", rt=0.0, msg="", err="")
    try:
        save_settings()
    except Exception:
        pass
    log_event("sys", "Developer copy: folder set to " + path)
    return True, ""


def dk_api(d, lang=None):
    """POST /api/devcopy and the window: action create / refresh / backup / keep / later / dir"""
    a = str((d or {}).get("action") or "")
    if a == "dir":
        ok_, why = dk_set_dir((d or {}).get("dir"))
    elif a in ("backup", "keep", "later"):
        ok_, why = dk_choice(a)
    elif a in ("create", "refresh"):
        ok_, why = dk_start(a)
    else:
        ok_, why = False, "?"
    if ok_ and a in ("create", "refresh", "backup"):
        log_event("sys", "Developer copy: %s started by the administrator" % a)
    st = dk_state(lang, check=False)
    if not ok_:
        st.update(ok=False, error=_dk_t(why, norm_lang(lang) if lang else cur_lang(),
                                        {"need": _dk_fmt(DK_NEED + dk_min_free(), lang), "free": _dk_fmt(dk_free(st.get("path") or dk_home()), lang)}))
    return st


# ---- rights and the address ------------------------------------------------------------------------------------------------------
_role_allows_dk = role_allows


# wraps: role_allows
def role_allows(role, path, method, d, perms=None):           # + 639zzzzzzzt: only the administrator
    if role != "admin" and path in DK_PATHS:
        return False
    return _role_allows_dk(role, path, method, d, perms)


_smalltv_routes_dk = smalltv_routes


# wraps: smalltv_routes
def smalltv_routes(app, reply, body):                          # + 639zzzzzzzt: /api/devcopy (GET state, POST actions)
    _smalltv_routes_dk(app, reply, body)
    from flask import request, g

    @app.route("/api/devcopy", methods=["GET", "POST"])
    def api_devcopy():
        d = body() if request.method == "POST" else {}
        L = norm_lang(request.args.get("lang") or d.get("lang") or CFG.get("lang"))
        if getattr(g, "role", "admin") != "admin" or getattr(g, "appkey", None) or CFG.get("lock_on"):
            return reply({"ok": False, "error": tr("Only for the administrator", L)}, 403)
        if request.method == "GET" and request.args.get("brief"):
            a = dk_ask()
            return reply({"ok": True, "ask": bool(a), "text": _dk_t("Developer copy: you have own changes ({n} files) - not refreshed. Decide in Settings → System.", L,
                                                                     {"n": (a or {}).get("n", 0)}) if a else ""})
        if request.method == "POST":
            st = dk_api(d, L)
            return reply(st, 200 if st.get("ok") else 400)
        return reply(dk_state(L))

    try:
        _a = dk_mem().get("ask")
        if isinstance(_a, dict) and _a.get("later"):               # «Ask later»: at the latest at the next start
            _a.pop("later", None); dk_mem_set(ask=_a)
    except Exception:
        pass
    if not DK["auto"] and not dk_on_host() and (os.environ.get("MW_TEST_DEVCOPY_AUTO") or _is_pi() or os.path.isdir(os.path.join(dk_check_dir()[0] or "/nix", ".git"))):
        DK["auto"] = True
        threading.Thread(target=_dk_auto_worker, daemon=True, name="devcopy-auto").start()


# ---- the menu: Einstellungen › System › Entwickler-Kopie (web and window) ---------------------------------------------------------
SECTIONS.append(DK_SECTION)
SECTIONS_OWN_CONTENT.add(DK_SECTION)                 # no switch of its own: the page builds the card (only for the administrator)
MENU_TITLES.setdefault(DK_SECTION, DK_SECTION)
TK_SUB_ICONS[DK_SECTION] = "⎇"
SIMPLE_SECTIONS.add(DK_SECTION)
_DK_ROW = ("d:devcopy", ("Git-Kopie für Claude Code", "Copie git pour Claude Code", "Copia git per Claude Code", "Copia git per Claude Code"), "Git copy for Claude Code")
try:                                                     # 639zzzg «Mehr-Stil»: the row under System › Anzeige & Sprache, after «Gerät & Hilfe»
    _DX_MS.setdefault(_DK_ROW[0], _DK_ROW[1]); _DX_EN.setdefault(_DK_ROW[0], _DK_ROW[2])
    DE.setdefault(_DK_ROW[0], _DK_ROW[1][0])
    for _i, _L in enumerate(("fr", "it", "rm")):
        TRX[_L].setdefault(_DK_ROW[0], _DK_ROW[1][_i + 1])
    for _grp, _items in (MS_PAGES or {}).get("settings", []):
        _ix = [n for n, it in enumerate(_items) if it and it[0] == "sec:Device & help"]
        if _ix and not any(it and it[0] == "sec:" + DK_SECTION for it in _items):
            _items.insert(_ix[0] + 1, ["sec:" + DK_SECTION, _DK_ROW[0], ""])
except NameError:
    pass
for _g in TK_GROUPS:
    if _g[0] == "sys" and DK_SECTION not in _g[2]:
        _g[2].insert(_g[2].index("Device & help") + 1 if "Device & help" in _g[2] else len(_g[2]), DK_SECTION)

DK_JS = r"""
<script>
(function () {
  try { const D = /*DKDE*/{}; if (typeof I18N !== "undefined" && I18N.de) for (const k in D) if (!(k in I18N.de)) I18N.de[k] = D[k]; } catch (e) {}
  const L = () => (typeof LANG !== "undefined" ? LANG : "en");
  const E = (tag, cls, text) => { const x = document.createElement(tag); if (cls) x.className = cls; if (text != null) x.textContent = text; return x; };
  let BOX = null, TM = null, LAST = 0;
  const P = d => fetch("/api/devcopy", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(Object.assign({lang: L()}, d))}).then(r => r.json());
  function show(j) {
    if (!BOX || !j) return;
    const tt = j.t || {};
    BOX.querySelector(".dk-note").textContent = tt.note || "";
    BOX.querySelector(".dk-lbl").textContent = tt.folder || "Folder";
    const inp = BOX.querySelector(".dk-dir");
    if (document.activeElement !== inp && j.dir != null) inp.value = j.dir;
    BOX.querySelector(".dk-save").textContent = tt.save || "Save";
    BOX.querySelector(".dk-lines").textContent = (j.lines || []).join("\n");
    const st = BOX.querySelector(".dk-st");
    st.textContent = j.busy ? "⏳ " + j.busy_text : (j.error || j.err) ? "⚠ " + (j.error || j.err) : j.msg ? "✓ " + j.msg : "";
    st.className = "dk-st " + ((j.error || j.err) && !j.busy ? "err" : "mut");
    const bc = BOX.querySelector(".dk-create"), br = BOX.querySelector(".dk-refresh");
    bc.textContent = tt.create || "Create"; br.textContent = tt.refresh || "Refresh";
    bc.hidden = !!j.exists; br.hidden = !j.exists;
    bc.disabled = br.disabled = !j.can || !!j.busy;
    BOX.querySelector(".dk-dirrow").hidden = !j.can;
    const ask = BOX.querySelector(".dk-ask");
    ask.hidden = !j.ask || !!j.busy;
    ask.querySelector(".dk-asktxt").textContent = j.ask_text || "";
    ["backup", "keep", "later"].forEach(k => { const b = ask.querySelector(".dk-" + k); b.textContent = tt[k] || k; b.disabled = !!j.busy; });
    BOX.querySelector(".dk-claude").textContent = tt.claude || "";
    BOX.querySelector(".dk-cmd").textContent = j.cmd || "";
    BOX.querySelector(".dk-howto").hidden = !j.exists;
    if (j.busy) wake(1500);
  }
  const load = () => fetch("/api/devcopy?lang=" + L(), {cache: "no-store"}).then(r => r.json()).then(show).catch(() => {});
  function wake(ms) { clearTimeout(TM); TM = setTimeout(() => { if (BOX && BOX.offsetParent !== null && !document.hidden) load(); else wake(5000); }, ms); }
  async function act(d) { try { show(await P(d)); } catch (e) {} wake(1200); }
  window.dkPanel = function (d) {
    if (d.querySelector("#dkpanel")) return;
    BOX = E("div", "auxbox"); BOX.id = "dkpanel";
    const css = E("style");
    css.textContent = "#dkpanel .dk-lines{white-space:pre-wrap;overflow-wrap:anywhere;margin:6px 0}#dkpanel .btns{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px}" +
      "#dkpanel .btns button{flex:1 1 150px}#dkpanel .dk-dirrow{display:flex;gap:6px;margin-top:6px}#dkpanel .dk-dir{flex:1;min-width:0}" +
      "#dkpanel .dk-ask{border:1px solid var(--line);border-radius:10px;padding:8px 10px;margin-top:8px}#dkpanel code{overflow-wrap:anywhere;user-select:all}" +
      "#dkpanel .dk-st{margin-top:6px;white-space:pre-wrap}";
    BOX.appendChild(css);
    BOX.appendChild(E("div", "mut dk-note"));
    BOX.appendChild(E("div", "dk-lines"));
    const lb = E("div", "mut dk-lbl"); lb.style.marginTop = "6px"; BOX.appendChild(lb);
    const row = E("div", "dk-dirrow"), inp = E("input", "dk-dir"); inp.type = "text"; inp.autocomplete = "off"; inp.spellcheck = false;
    const sv = E("button", "sec dk-save"); sv.type = "button"; sv.onclick = () => act({action: "dir", dir: inp.value});
    row.append(inp, sv); BOX.appendChild(row);
    const bb = E("div", "btns");
    const bc = E("button", "dk-create"); bc.type = "button"; bc.onclick = () => act({action: "create"});
    const br = E("button", "dk-refresh"); br.type = "button"; br.onclick = () => act({action: "refresh"});
    bb.append(bc, br); BOX.appendChild(bb);
    const ask = E("div", "dk-ask"); ask.hidden = true; ask.appendChild(E("div", "dk-asktxt"));
    const ab = E("div", "btns");
    ["backup", "keep", "later"].forEach(k => { const b = E("button", "dk-" + k + (k === "backup" ? "" : " sec")); b.type = "button"; b.onclick = () => act({action: k}); ab.appendChild(b); });
    ask.appendChild(ab); BOX.appendChild(ask);
    BOX.appendChild(E("div", "dk-st mut"));
    const how = E("div", "dk-howto mut"); how.style.marginTop = "8px"; how.append(E("span", "dk-claude"), E("br"), E("code", "dk-cmd")); BOX.appendChild(how);
    d.appendChild(BOX); load();
  };
  // the line at the top of every page (administrator only): an open question after an update
  function bar() {
    if (window.__dkbar) return; window.__dkbar = 1;
    fetch("/api/devcopy?brief=1&lang=" + L(), {cache: "no-store"}).then(r => r.ok ? r.json() : null).then(j => {
      if (!j || !j.ask || document.getElementById("dk-bar")) return;
      const b = E("a", "", "⎇ " + j.text); b.id = "dk-bar"; b.href = "/settings#sec:Developer%20copy";
      b.style.cssText = "display:block;padding:8px 12px;margin:6px 8px;border-radius:10px;background:#5a4300;color:#fff;text-decoration:none;font-size:14px";
      document.body.insertBefore(b, document.body.firstChild);
    }).catch(() => {});
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", bar); else bar();
})();
</script>
"""
DK_JS_KEYS = ["Developer copy"]
_DK_GRP_OLD = '{sec: "Device & help", title: "Device & help", ic: "🧭"}, '
if _DK_GRP_OLD in WEB_PAGE and '{sec: "Developer copy"' not in WEB_PAGE:
    WEB_PAGE = WEB_PAGE.replace(_DK_GRP_OLD, _DK_GRP_OLD + '{sec: "Developer copy", title: "Developer copy", ic: "⎇"}, ', 1)
_DK_SEC = 'if (sec.id === "Developer") devExtras(d);'
if _DK_SEC in WEB_PAGE and "window.dkPanel) dkPanel(d)" not in WEB_PAGE:
    WEB_PAGE = WEB_PAGE.replace(_DK_SEC, _DK_SEC + '\n    if (sec.id === "Developer copy" && window.dkPanel) dkPanel(d);   // 639zzzzzzzt', 1)
WEB_PAGE = WEB_PAGE.replace("</body>", DK_JS + "</body>", 1)


# ---- window (Tkinter): the same in Einstellungen → System → Entwickler-Kopie ---------------------------------------------------
_dk_tk_build_section_base = App._build_section


def _dk_tk_build_section(self, sec, sbody, settings_parent=None):
    _dk_tk_build_section_base(self, sec, sbody, settings_parent)
    if sec != DK_SECTION:
        return
    try:
        _dk_tk_panel(self, sbody)
    except Exception as e:
        log_event("sys", f"Window: developer copy section: {e}"[:160])


def _dk_tk_panel(app, sbody):
    s0 = dk_state(check=False)
    t = s0["t"]
    ttk.Label(sbody, text=t["note"], style="Mut.TLabel", wraplength=330, justify="left").pack(anchor="w")
    lines = ttk.Label(sbody, text="", wraplength=330, justify="left"); lines.pack(anchor="w", pady=(4, 0))
    ttk.Label(sbody, text=t["folder"], style="Mut.TLabel").pack(anchor="w", pady=(6, 0))
    row = ttk.Frame(sbody); row.pack(fill="x")
    var = tk.StringVar(value=s0["dir"])
    ttk.Entry(row, textvariable=var).pack(side="left", fill="x", expand=True, padx=(0, 4))
    out = ttk.Label(sbody, text="", style="Mut.TLabel", wraplength=330, justify="left")
    bf = ttk.Frame(sbody); bf.pack(fill="x", pady=(6, 0))
    askf = ttk.Frame(sbody)
    asklbl = ttk.Label(askf, text="", wraplength=330, justify="left"); asklbl.pack(anchor="w")
    abf = ttk.Frame(askf); abf.pack(fill="x", pady=(4, 0))
    how = ttk.Label(sbody, text="", style="Mut.TLabel", wraplength=330, justify="left")
    W = {}

    def act(a, **kw):
        j = dk_api(dict(kw, action=a))
        paint(j)
        app.root.after(1200, tick)

    ttk.Button(row, text=t["save"], command=lambda: act("dir", dir=var.get())).pack(side="left")
    W["create"] = ttk.Button(bf, text=t["create"], command=lambda: act("create"))
    W["refresh"] = ttk.Button(bf, text=t["refresh"], command=lambda: act("refresh"))
    for k in ("backup", "keep", "later"):
        W[k] = ttk.Button(abf, text=t[k], command=lambda k=k: act(k))
        W[k].pack(side="left", expand=True, fill="x", padx=(0, 4))
    out.pack(anchor="w", pady=(4, 0))
    how.pack(anchor="w", pady=(6, 0))

    def paint(j):
        lines.config(text="\n".join(j["lines"]))
        e = j.get("error") or j.get("err")
        out.config(text=("⏳ " + j["busy_text"]) if j["busy"] else ("⚠ " + e) if e else ("✓ " + j["msg"]) if j["msg"] else "")
        W["create"].pack_forget(); W["refresh"].pack_forget()
        b = W["refresh"] if j["exists"] else W["create"]
        b.pack(side="left", expand=True, fill="x")
        b.state(["disabled"] if (not j["can"] or j["busy"]) else ["!disabled"])
        if j["ask"] and not j["busy"]:
            asklbl.config(text=j["ask_text"]); askf.pack(fill="x", pady=(6, 0), before=out)
        else:
            askf.pack_forget()
        how.config(text=(j["t"]["claude"] + "\n" + j["cmd"]) if j["exists"] else "")
        try:
            app._status(DK_SECTION, "\n".join(j["lines"][-1:]))
        except Exception:
            pass

    def tick():
        try:
            if not lines.winfo_exists():
                return
            j = dk_state()
            paint(j)
            app.root.after(1500 if j["busy"] else 60000, tick)
        except Exception:
            pass
    paint(s0)
    app.root.after(300, tick)


# wraps: App._build_section
App._build_section = _dk_tk_build_section


# ---- the manual: one paragraph at the end of «System & network» ------------------------------------------------------------------
HELP_DK = {
    "de": '<p id="dk-help"><b>⎇ Entwickler-Kopie (Einstellungen → System → Entwickler-Kopie, nur Administrator, nur auf dem Pi / Linux mit git):</b> «Entwickler-Kopie anlegen» holt das ganze MoveEye-Repository von GitHub (git clone, die letzten 50 Stände, etwa 0,8 GB) in einen Ordner unter deinem Home, Standard <code>~/Desktop/Claude/MotionWatch</code>. Dort kannst du mit Claude Code eigene Änderungen ausprobieren: <code>cd ~/Desktop/Claude/MotionWatch &amp;&amp; claude</code>. Die Kopie läuft nie von selbst und ersetzt nie dieses MoveEye. «Kopie auffrischen» holt den neusten Stand nur, wenn du nichts geändert hast; nach jedem Update von MoveEye geschieht das von selbst. Hast du eigene Änderungen, wird nichts überschrieben: MoveEye fragt (Push und Balken oben) – «Eigene Änderungen sichern und auffrischen» (Zweig <code>sicherung-…</code> im selben Ordner), «Behalten» oder «Später fragen». Fehlt git: <code>sudo apt install git</code>.</p>',
    "en": '<p id="dk-help"><b>⎇ Developer copy (Settings → System → Developer copy, administrator only, only on the Pi / Linux with git):</b> «Create developer copy» fetches the whole MoveEye repository from GitHub (git clone, the last 50 states, about 0.8 GB) into a folder in your home, by default <code>~/Desktop/Claude/MotionWatch</code>. There you can try your own changes with Claude Code: <code>cd ~/Desktop/Claude/MotionWatch &amp;&amp; claude</code>. The copy never runs by itself and never replaces this MoveEye. «Refresh copy» fetches the newest state only when you changed nothing; after every update of MoveEye this happens by itself. With own changes nothing is overwritten: MoveEye asks (push and a bar at the top) – «Save own changes and refresh» (branch <code>sicherung-…</code> in the same folder), «Keep» or «Ask later». Without git: <code>sudo apt install git</code>.</p>',
    "fr": '<p id="dk-help"><b>⎇ Copie de développement (Réglages → Système → Copie de développement, administrateur seulement, seulement sur le Pi / Linux avec git) :</b> «Créer la copie de développement» récupère tout le dépôt MoveEye depuis GitHub (git clone, les 50 derniers états, environ 0,8 Go) dans un dossier de ton dossier personnel, par défaut <code>~/Desktop/Claude/MotionWatch</code>. Là, tu peux essayer tes propres modifications avec Claude Code : <code>cd ~/Desktop/Claude/MotionWatch &amp;&amp; claude</code>. La copie ne démarre jamais seule et ne remplace jamais ce MoveEye. «Actualiser la copie» récupère le dernier état seulement si tu n’as rien modifié ; après chaque mise à jour de MoveEye, cela se fait tout seul. Avec tes propres modifications, rien n’est écrasé : MoveEye demande (notification et barre en haut) – «Sauvegarder mes modifications et actualiser» (branche <code>sicherung-…</code> dans le même dossier), «Garder» ou «Demander plus tard». Sans git : <code>sudo apt install git</code>.</p>',
    "it": '<p id="dk-help"><b>⎇ Copia per sviluppo (Impostazioni → Sistema → Copia per sviluppo, solo amministratore, solo sul Pi / Linux con git):</b> «Crea copia per sviluppo» scarica l’intero repository MoveEye da GitHub (git clone, gli ultimi 50 stati, circa 0,8 GB) in una cartella della tua home, di default <code>~/Desktop/Claude/MotionWatch</code>. Lì puoi provare le tue modifiche con Claude Code: <code>cd ~/Desktop/Claude/MotionWatch &amp;&amp; claude</code>. La copia non si avvia mai da sola e non sostituisce mai questo MoveEye. «Aggiorna copia» scarica lo stato più recente solo se non hai modificato nulla; dopo ogni aggiornamento di MoveEye avviene da sé. Con modifiche tue non viene sovrascritto nulla: MoveEye chiede (notifica e barra in alto) – «Salva le mie modifiche e aggiorna» (ramo <code>sicherung-…</code> nella stessa cartella), «Tieni» o «Chiedi più tardi». Senza git: <code>sudo apt install git</code>.</p>',
    "rm": '<p id="dk-help"><b>⎇ Copia da svilup (Parameters → Sistem → Copia da svilup, mo administratur, mo sin il Pi / Linux cun git):</b> «Crear la copia da svilup» prenda l’entir repository MoveEye da GitHub (git clone, ils ultims 50 stadis, circa 0,8 GB) en in ordinatur da tia home, sco standard <code>~/Desktop/Claude/MotionWatch</code>. Là pos ti empruvar atgnas midadas cun Claude Code: <code>cd ~/Desktop/Claude/MotionWatch &amp;&amp; claude</code>. La copia na va mai da sasezza e na remplazza mai quest MoveEye. «Actualisar la copia» prenda il stadi il pli nov mo sche ti n’has midà nagut; suenter mintga actualisaziun da MoveEye capita quai da sasezza. Cun atgnas midadas na vegn nagut surscrit: MoveEye dumonda (push e trav sisum) – «Segirar atgnas midadas ed actualisar» (rom <code>sicherung-…</code> en il medem ordinatur), «Tegnair» u «Dumandar pli tard». Senza git: <code>sudo apt install git</code>.</p>',
}


def _help_dk(doc, lang):
    i = doc.find('<section id="system"')
    if i < 0 or 'id="dk-help"' in doc:
        return doc
    j = doc.find("</section>", i)
    return doc[:j] + HELP_DK[lang] + doc[j:] if j >= 0 else doc


_hp_en_dk = HELP_PAGE.find('<div lang="en">')
if _hp_en_dk > 0:
    HELP_PAGE = _help_dk(HELP_PAGE[:_hp_en_dk], "de") + _help_dk(HELP_PAGE[_hp_en_dk:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_dk(HELP_X[_L], _L)


# ---- texts (de / fr / it / rm; the key is the English text) ---------------------------------------------------------------------
_HX_DK = {
    "Developer copy": ("Entwickler-Kopie", "Copie de développement", "Copia per sviluppo", "Copia da svilup"),
    "Folder": ("Ordner", "Dossier", "Cartella", "Ordinatur"),
    "Save folder": ("Ordner speichern", "Enregistrer le dossier", "Salva cartella", "Memorisar l’ordinatur"),
    "📥 Create developer copy": ("📥 Entwickler-Kopie anlegen", "📥 Créer la copie de développement", "📥 Crea copia per sviluppo", "📥 Crear la copia da svilup"),
    "🔄 Refresh copy": ("🔄 Kopie auffrischen", "🔄 Actualiser la copie", "🔄 Aggiorna copia", "🔄 Actualisar la copia"),
    "💾 Save own changes and refresh": ("💾 Eigene Änderungen sichern und auffrischen", "💾 Sauvegarder mes modifications et actualiser",
                                       "💾 Salva le mie modifiche e aggiorna", "💾 Segirar atgnas midadas ed actualisar"),
    "✋ Keep (do not refresh)": ("✋ Behalten (nicht auffrischen)", "✋ Garder (ne pas actualiser)", "✋ Tieni (non aggiornare)", "✋ Tegnair (betg actualisar)"),
    "⏰ Ask later": ("⏰ Später fragen", "⏰ Demander plus tard", "⏰ Chiedi più tardi", "⏰ Dumandar pli tard"),
    "A copy of the whole MoveEye repository from GitHub for your own changes with Claude Code. It never runs by itself and never replaces this MoveEye; after an update of MoveEye it is refreshed by itself (never over your own changes).": (
        "Eine Kopie des ganzen MoveEye-Repositorys von GitHub für eigene Änderungen mit Claude Code. Sie läuft nie von selbst und ersetzt nie dieses MoveEye; nach einem Update von MoveEye wird sie von selbst aufgefrischt (nie über deine eigenen Änderungen).",
        "Une copie de tout le dépôt MoveEye depuis GitHub pour tes propres modifications avec Claude Code. Elle ne démarre jamais seule et ne remplace jamais ce MoveEye ; après une mise à jour de MoveEye, elle est actualisée toute seule (jamais par-dessus tes modifications).",
        "Una copia dell’intero repository MoveEye da GitHub per le tue modifiche con Claude Code. Non si avvia mai da sola e non sostituisce mai questo MoveEye; dopo un aggiornamento di MoveEye viene aggiornata da sé (mai sopra le tue modifiche).",
        "Ina copia da l’entir repository MoveEye da GitHub per atgnas midadas cun Claude Code. Ella na va mai da sasezza e na remplazza mai quest MoveEye; suenter ina actualisaziun da MoveEye vegn ella actualisada da sasezza (mai sur tias atgnas midadas)."),
    "Start Claude Code there:": ("Claude Code dort starten:", "Démarrer Claude Code là-bas :", "Avvia Claude Code lì:", "Aviar Claude Code là:"),
    "not created yet": ("noch nicht angelegt", "pas encore créée", "non ancora creata", "anc betg creada"),
    "State of the copy": ("Stand", "État", "Stato", "Stadi"),
    "own changes: {n} files": ("eigene Änderungen: {n} Dateien", "modifications propres : {n} fichiers", "modifiche proprie: {n} file", "atgnas midadas: {n} datotecas"),
    "GitHub main is newer than the copy - «Refresh copy» fetches it.": ("GitHub main ist neuer als die Kopie – «Kopie auffrischen» holt es.",
        "GitHub main est plus récent que la copie – «Actualiser la copie» le récupère.", "GitHub main è più recente della copia – «Aggiorna copia» lo scarica.",
        "GitHub main è pli nov che la copia – «Actualisar la copia» al prenda."),
    "On the web space MoveEye makes no developer copy - only on the Raspberry Pi or a Linux computer with git.": (
        "Auf dem Webspace legt MoveEye keine Entwickler-Kopie an – nur auf dem Raspberry Pi oder einem Linux-Rechner mit git.",
        "Sur l’hébergement web, MoveEye ne crée pas de copie de développement – seulement sur le Raspberry Pi ou un ordinateur Linux avec git.",
        "Sullo spazio web MoveEye non crea una copia per sviluppo – solo sul Raspberry Pi o su un computer Linux con git.",
        "Sin il spazi web na crea MoveEye nagina copia da svilup – mo sin il Raspberry Pi u in computer Linux cun git."),
    "Only on the Raspberry Pi or a Linux computer with git.": ("Nur auf dem Raspberry Pi oder einem Linux-Rechner mit git.",
        "Seulement sur le Raspberry Pi ou un ordinateur Linux avec git.", "Solo sul Raspberry Pi o su un computer Linux con git.",
        "Mo sin il Raspberry Pi u in computer Linux cun git."),
    "git is missing - in a terminal: sudo apt install git": ("git fehlt – im Terminal: sudo apt install git", "git manque – dans un terminal : sudo apt install git",
        "manca git – in un terminale: sudo apt install git", "git manca – en in terminal: sudo apt install git"),
    "Folder: enter a path like ~/Desktop/Claude/MotionWatch": ("Ordner: einen Pfad wie ~/Desktop/Claude/MotionWatch eingeben",
        "Dossier : saisis un chemin comme ~/Desktop/Claude/MotionWatch", "Cartella: inserisci un percorso come ~/Desktop/Claude/MotionWatch",
        "Ordinatur: endatar ina via sco ~/Desktop/Claude/MotionWatch"),
    "Folder: only inside your home folder": ("Ordner: nur innerhalb deines Home-Ordners", "Dossier : seulement dans ton dossier personnel",
        "Cartella: solo dentro la tua cartella home", "Ordinatur: mo en tes ordinatur home"),
    "Folder: no hidden folders (starting with a dot)": ("Ordner: keine versteckten Ordner (mit Punkt am Anfang)", "Dossier : pas de dossiers cachés (commençant par un point)",
        "Cartella: niente cartelle nascoste (che iniziano con un punto)", "Ordinatur: nagins ordinaturs zuppads (che cumenzan cun in punct)"),
    "Folder: never the folder of the running MoveEye or its data": ("Ordner: nie der Ordner des laufenden MoveEye oder seiner Daten",
        "Dossier : jamais le dossier du MoveEye en marche ou de ses données", "Cartella: mai la cartella del MoveEye in funzione o dei suoi dati",
        "Ordinatur: mai l’ordinatur dal MoveEye che va u da sias datas"),
    "Folder: there are other files in it - choose an empty or new folder": ("Ordner: darin liegen schon andere Dateien – einen leeren oder neuen Ordner wählen",
        "Dossier : il contient déjà d’autres fichiers – choisis un dossier vide ou nouveau", "Cartella: contiene già altri file – scegli una cartella vuota o nuova",
        "Ordinatur: là èn gia autras datotecas – tscherner in ordinatur vid u nov"),
    "The copy is already there - «Refresh copy» brings it up to date.": ("Die Kopie ist schon da – «Kopie auffrischen» bringt sie auf den neusten Stand.",
        "La copie existe déjà – «Actualiser la copie» la met à jour.", "La copia c’è già – «Aggiorna copia» la porta allo stato più recente.",
        "La copia è gia qua – «Actualisar la copia» la porta sin il stadi il pli nov."),
    "There is no copy in this folder yet - «Create developer copy» first.": ("In diesem Ordner ist noch keine Kopie – zuerst «Entwickler-Kopie anlegen».",
        "Il n’y a pas encore de copie dans ce dossier – d’abord «Créer la copie de développement».",
        "In questa cartella non c’è ancora una copia – prima «Crea copia per sviluppo».",
        "En quest ordinatur n’è anc nagina copia – l’emprim «Crear la copia da svilup»."),
    "This folder is a different git repository - nothing changed.": ("Dieser Ordner ist ein anderes git-Repository – nichts geändert.",
        "Ce dossier est un autre dépôt git – rien n’a été modifié.", "Questa cartella è un altro repository git – nulla è stato modificato.",
        "Quest ordinatur è in auter repository git – nagut midà."),
    "Not enough free space: the copy needs about {need}, free are {free}.": ("Zu wenig freier Platz: die Kopie braucht etwa {need}, frei sind {free}.",
        "Pas assez d’espace libre : la copie a besoin d’environ {need}, il reste {free}.", "Spazio libero insufficiente: la copia richiede circa {need}, liberi {free}.",
        "Memia pauc plaz liber: la copia dovra circa {need}, liber èn {free}."),
    "Not enough free space for the copy.": ("Zu wenig freier Platz für die Kopie.", "Pas assez d’espace libre pour la copie.", "Spazio libero insufficiente per la copia.",
        "Memia pauc plaz liber per la copia."),
    "The copy is on another branch ({b}) - switch back to main; nothing overwritten.": ("Die Kopie ist auf einem anderen Zweig ({b}) – zurück auf main wechseln; nichts überschrieben.",
        "La copie est sur une autre branche ({b}) – reviens sur main ; rien n’a été écrasé.", "La copia è su un altro ramo ({b}) – torna su main; nulla sovrascritto.",
        "La copia è sin in auter rom ({b}) – turnar sin main; nagut surscrit."),
    "You have own changes ({n} files) - nothing overwritten.": ("Du hast eigene Änderungen ({n} Dateien) – nicht überschrieben.",
        "Tu as des modifications propres ({n} fichiers) – rien n’a été écrasé.", "Hai modifiche tue ({n} file) – nulla sovrascritto.",
        "Ti has atgnas midadas ({n} datotecas) – nagut surscrit."),
    "Your copy has own commits - nothing overwritten (only a fast-forward is allowed).": ("Deine Kopie hat eigene Commits – nichts überschrieben (nur ein Vorspulen ist erlaubt).",
        "Ta copie a ses propres commits – rien n’a été écrasé (seule une avance rapide est permise).",
        "La tua copia ha commit propri – nulla sovrascritto (è permesso solo un avanzamento rapido).",
        "Tia copia ha atgns commits – nagut surscrit (mo in avanzar svelt è lubì)."),
    "You have own changes ({n} files) - nothing overwritten. What should happen?": ("Du hast eigene Änderungen ({n} Dateien) – nichts überschrieben. Was soll geschehen?",
        "Tu as des modifications propres ({n} fichiers) – rien n’a été écrasé. Que faire ?", "Hai modifiche tue ({n} file) – nulla sovrascritto. Cosa fare?",
        "Ti has atgnas midadas ({n} datotecas) – nagut surscrit. Tge duai capitar?"),
    "Your copy has own commits - nothing overwritten. What should happen?": ("Deine Kopie hat eigene Commits – nichts überschrieben. Was soll geschehen?",
        "Ta copie a ses propres commits – rien n’a été écrasé. Que faire ?", "La tua copia ha commit propri – nulla sovrascritto. Cosa fare?",
        "Tia copia ha atgns commits – nagut surscrit. Tge duai capitar?"),
    "git took too long - try again later": ("git hat zu lange gebraucht – später nochmals versuchen", "git a mis trop de temps – réessaie plus tard",
        "git ci ha messo troppo – riprova più tardi", "git ha duvrà memia ditg – emprova pli tard"),
    "no internet or GitHub not reachable - try again with internet": ("kein Internet oder GitHub nicht erreichbar – mit Internet nochmals versuchen",
        "pas d’Internet ou GitHub injoignable – réessaie avec Internet", "niente Internet o GitHub non raggiungibile – riprova con Internet",
        "nagin internet u GitHub betg cuntanschibel – emprova danovamain cun internet"),
    "git could not do it": ("git konnte es nicht ausführen", "git n’a pas pu le faire", "git non è riuscito a farlo", "git n’ha betg pudì far quai"),
    "git is working on the copy …": ("git arbeitet gerade an der Kopie …", "git travaille sur la copie …", "git sta lavorando sulla copia …", "git lavura gist vi da la copia …"),
    "creating the copy … (a few minutes)": ("Kopie wird angelegt … (einige Minuten)", "création de la copie … (quelques minutes)", "creazione della copia … (alcuni minuti)",
        "la copia vegn creada … (in pèr minutas)"),
    "refreshing the copy …": ("Kopie wird aufgefrischt …", "actualisation de la copie …", "aggiornamento della copia …", "la copia vegn actualisada …"),
    "saving your changes and refreshing …": ("deine Änderungen werden gesichert, dann aufgefrischt …", "sauvegarde de tes modifications, puis actualisation …",
        "salvataggio delle tue modifiche, poi aggiornamento …", "tias midadas vegnan segiradas, lura actualisadas …"),
    "Copy created: {sha} ({date}).": ("Kopie angelegt: {sha} ({date}).", "Copie créée : {sha} ({date}).", "Copia creata: {sha} ({date}).", "Copia creada: {sha} ({date})."),
    "Copy refreshed: {sha} ({date}).": ("Kopie aufgefrischt: {sha} ({date}).", "Copie actualisée : {sha} ({date}).", "Copia aggiornata: {sha} ({date}).",
        "Copia actualisada: {sha} ({date})."),
    "The copy was already up to date: {sha} ({date}).": ("Die Kopie war schon auf dem neusten Stand: {sha} ({date}).", "La copie était déjà à jour : {sha} ({date}).",
        "La copia era già aggiornata: {sha} ({date}).", "La copia era gia sin il stadi il pli nov: {sha} ({date})."),
    "Your changes are saved in the branch «{b}». The copy is now up to date: {sha} ({date}).": (
        "Deine Änderungen sind im Zweig «{b}» gesichert. Die Kopie ist jetzt auf dem neusten Stand: {sha} ({date}).",
        "Tes modifications sont sauvegardées dans la branche «{b}». La copie est maintenant à jour : {sha} ({date}).",
        "Le tue modifiche sono salvate nel ramo «{b}». La copia ora è aggiornata: {sha} ({date}).",
        "Tias midadas èn segiradas en il rom «{b}». La copia è ussa sin il stadi il pli nov: {sha} ({date})."),
    "Kept - the copy was not refreshed.": ("Behalten – die Kopie wurde nicht aufgefrischt.", "Gardé – la copie n’a pas été actualisée.",
        "Tenuta – la copia non è stata aggiornata.", "Tegnì – la copia n’è betg vegnida actualisada."),
    "I ask again later (in 24 hours or at the next start).": ("Ich frage später nochmals (in 24 Stunden oder beim nächsten Start).",
        "Je redemande plus tard (dans 24 heures ou au prochain démarrage).", "Chiederò di nuovo più tardi (tra 24 ore o al prossimo avvio).",
        "Jau dumond pli tard anc ina giada (en 24 uras u al proxim start)."),
    "Developer copy: you have own changes ({n} files) - nothing overwritten. Settings → System → Developer copy: save and refresh, keep or ask later.": (
        "Entwickler-Kopie: du hast eigene Änderungen ({n} Dateien) – nichts überschrieben. Einstellungen → System → Entwickler-Kopie: sichern und auffrischen, behalten oder später fragen.",
        "Copie de développement : tu as des modifications propres ({n} fichiers) – rien n’a été écrasé. Réglages → Système → Copie de développement : sauvegarder et actualiser, garder ou demander plus tard.",
        "Copia per sviluppo: hai modifiche tue ({n} file) – nulla sovrascritto. Impostazioni → Sistema → Copia per sviluppo: salva e aggiorna, tieni o chiedi più tardi.",
        "Copia da svilup: ti has atgnas midadas ({n} datotecas) – nagut surscrit. Parameters → Sistem → Copia da svilup: segirar ed actualisar, tegnair u dumandar pli tard."),
    "Developer copy: your copy has own commits - nothing overwritten. Settings → System → Developer copy.": (
        "Entwickler-Kopie: deine Kopie hat eigene Commits – nichts überschrieben. Einstellungen → System → Entwickler-Kopie.",
        "Copie de développement : ta copie a ses propres commits – rien n’a été écrasé. Réglages → Système → Copie de développement.",
        "Copia per sviluppo: la tua copia ha commit propri – nulla sovrascritto. Impostazioni → Sistema → Copia per sviluppo.",
        "Copia da svilup: tia copia ha atgns commits – nagut surscrit. Parameters → Sistem → Copia da svilup."),
    "Developer copy: you have own changes ({n} files) - not refreshed. Decide in Settings → System.": (
        "Entwickler-Kopie: du hast eigene Änderungen ({n} Dateien) – nicht aufgefrischt. Entscheide unter Einstellungen → System.",
        "Copie de développement : tu as des modifications propres ({n} fichiers) – pas actualisée. Décide sous Réglages → Système.",
        "Copia per sviluppo: hai modifiche tue ({n} file) – non aggiornata. Decidi in Impostazioni → Sistema.",
        "Copia da svilup: ti has atgnas midadas ({n} datotecas) – betg actualisada. Decida sut Parameters → Sistem."),
}
_DK_REASONS = {"git took too long - try again later", "git is missing - in a terminal: sudo apt install git",
               "no internet or GitHub not reachable - try again with internet", "Not enough free space for the copy.", "git could not do it"}
for _k, _v in _HX_DK.items():
    DE.setdefault(_k, _v[0])
    for _i, _L in enumerate(("fr", "it", "rm")):
        TRX[_L].setdefault(_k, _v[_i + 1])
WEB_PAGE = WEB_PAGE.replace("/*DKDE*/{}", "/*DKDE*/" + json.dumps({_k: DE.get(_k, _k) for _k in DK_JS_KEYS}, ensure_ascii=False), 1)


def dk_selftest():
    assert all(DE.get(k) and all(TRX[L].get(k) for L in ("fr", "it", "rm")) for k in _HX_DK), "texts in 5 languages"
    assert not any("ß" in v[0] for v in _HX_DK.values()), "Swiss German: no ß"
    for r in ("view", "family", "kid", "custom"):
        assert not role_allows(r, "/api/devcopy", "POST", {}) and not role_allows(r, "/api/devcopy", "GET", {}), "only the administrator"
    assert "/api/devcopy" in APPKEY_DENY_PATHS and "/api/devcopy" in LOCK_DENY_PATHS and "devcopy_dir" in USER_SETTINGS_DENY
    assert DK_SECTION in SECTIONS and any(DK_SECTION in g[2] for g in TK_GROUPS if g[0] == "sys")
    assert '{sec: "Developer copy", title: "Developer copy"' in WEB_PAGE and "window.dkPanel) dkPanel(d)" in WEB_PAGE and "window.dkPanel = " in WEB_PAGE
    assert HELP_PAGE.count('id="dk-help"') == 2, "manual de + en"
    for bad in ("", "relative/x", "/etc/x", "~", "~/.ssh/x", "~/.config/motionwatch", "~/a/../../x", DATA_DIR):
        assert dk_check_dir(bad)[1], bad
    return "only the administrator, never with an app key / in operator mode, strict folder, menu web + window, manual, texts"


SELFTEST_EXTRA.append(("Developer copy: git clone of the repository for Claude Code (639zzzzzzzt)", dk_selftest))
