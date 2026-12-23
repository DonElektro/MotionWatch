#@ MoveEye – Teil 639zzzzzzzt: «Entwickler-Kopie» – eine Kopie des ganzen Repositorys (git clone) für eigene Änderungen mit Claude Code, Einstellungen › System & Updates (Web + Fenster, nur Administrator); auffrischen nie überschreibend, nach einem MoveEye-Update von selbst, mit Frage bei eigenen Änderungen. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: pi-claude, programm
#@ Einstieg: _ra_639zzzzzzzt_entwickler_kopie() (ROLE_HOOKS), _639zzzzzzzt_entwickler_kopie_routes() (ROUTE_HOOKS: /api/devcopy (POST)),
#@    dk_platform(), dk_quiet(), dk_free(); Programmtext in der ZIP (DK_PY, zd_exec)
#@ Überschreibt: App._build_section (639zzzzzzzl)
#@ Startet: –
#@ Tests: werkzeuge/zusatzdaten_test.py, werkzeuge/claude_ordner_test.py, werkzeuge/dateimanager_test.py, werkzeuge/entwickler_kopie_test.py, werkzeuge/rollen_gleich_test.py,
#@    werkzeuge/schliessen_alle_test.py, dk_selftest, dm_selftest
#@ Entscheide: Entwickler-Kopie auf dem Pi, nach jedem Release von selbst auffrischen (Besitzer 05.12.2026); Einsendungen mit notiz.md (05.12.2026); Programmtext in die Zusatz-ZIP («Auslagern», Besitzer 16.12.2026)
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
#                aufgefrischt + Protokoll; eigene Änderungen -> nichts angefasst, Frage im Web (Einstellungen › System & Updates und ein
#                Balken oben auf den Seiten des Administrators), im Fenster, und eine Push-Nachricht.
#   Hinweis      «GitHub main ist neuer als die Kopie»: höchstens 1× pro Stunde «git ls-remote» (nur wenn jemand die Seite / das
#                Fenster offen hat), nie während einer Arbeit.
#   nie          die Kopie starten, das echte Programm-Verzeichnis anfassen, auf dem Webspace (Host) etwas tun (nur Hinweis),
#                ohne Linux; fehlt git: freundliche Meldung (sudo apt install git).
# Test: werkzeuge/entwickler_kopie_test.py (lokales Ersatz-Repository über file://, kein Netz).
# ----------------------------------------------------------------------------
DK_URL = "https://github.com/DonElektro/MotionWatch.git"
DK_DEF = {"devcopy_dir": "~/Desktop/Claude/MotionWatch", "devcopy_gh_token": ""}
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


def dk_push(text, topic="claude"):
    try:
        WATCH_REF["w"].notifier.info(text, title="MoveEye", topic=topic)      # 635d: ntfy topic «Claude» (test version: «Gerät»)
        return True
    except Exception:
        return False


# ---- one state for the web page and the window ------------------------------------------------------------------------------------
def _dk_t(key, L, fmt=None):
    s = tr(key, L)
    try:
        return s.format(**(fmt or {}))
    except (KeyError, IndexError, ValueError):
        return s


# ---- rights and the address ------------------------------------------------------------------------------------------------------
# ROLE_HOOKS (P8e): früher Hülle um role_allows - ROLE_NEXT = nicht meine Adresse, der nächste Eintrag / Teil 040 entscheidet
def _ra_639zzzzzzzt_entwickler_kopie(role, path, method, d, perms=None):           # + 639zzzzzzzt: only the administrator
    if role != "admin" and path in DK_PATHS:
        return False
    return ROLE_NEXT


ROLE_HOOKS.append(_ra_639zzzzzzzt_entwickler_kopie)


# ----------------------------------------------------------------------------
# Programmtext in der ZIP (Paket «Auslagern», Besitzer 16.12.2026, Muster 639wa / 639we): der Teil steht in EINEM Literal DK_PY -
# bauen.py legt es in die Zusatz-ZIP (über ZD_SHA256 mit signiert), zd_exec führt es hier aus (Zeilennummern wie in dieser Datei).
# Ohne ZIP fehlt die Entwickler-Kopie (Einstellungen › System & Updates › Entwickler-Kopie, /api/devcopy).
# In der Hauptdatei bleibt (oben): Einstellungen devcopy_* mit den Sperrlisten (Schlüssel), DK, dk_platform / dk_quiet / dk_free / dk_min_free / dk_check_dir / dk_push / _dk_t (die Testversion 639zzzzzzzu braucht sie auch ohne ZIP),
# das Verbot in ROLE_HOOKS (nur der Administrator, muss ohne ZIP gelten: rollen_gleich_test.py).
# ----------------------------------------------------------------------------
DK_PY = r'''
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
    except OSError as _qe:
        log_quiet("settings.devcopy_state", _qe)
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
        txt = (tr("Developer copy: you have own changes ({n} files) - nothing overwritten. Settings → System & updates → Developer copy: save and refresh, keep or ask later.", L).format(n=a.get("n", 0))
               if a.get("n") else tr("Developer copy: your copy has own commits - nothing overwritten. Settings → System & updates → Developer copy.", L))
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
        "busy_text": tr({"create": "creating the copy … (a few minutes)", "refresh": "refreshing the copy …", "backup": "saving your changes and refreshing …",
                         "submit": "sending to GitHub …", "task": "Claude Code is working on a task …"}.get(busy, ""), L) if busy else "",   # task: 639zzzzzzzt_pi_claude
        "token_set": bool(str(CFG.get("devcopy_gh_token") or "").strip()), "link": DK.get("link", ""),
        "token_update": bool(str(CFG.get("update_token") or "").strip()) and not str(CFG.get("devcopy_gh_token") or "").strip(),
        "t": {k: tr(v, L) for k, v in (("title", DK_SECTION), ("folder", "Folder"), ("save", "Save folder"), ("create", "📥 Create developer copy"),
                                       ("refresh", "🔄 Refresh copy"), ("backup", "💾 Save own changes and refresh"), ("keep", "✋ Keep (do not refresh)"),
                                       ("later", "⏰ Ask later"), ("note", "A copy of the whole MoveEye repository from GitHub for your own changes with Claude Code. It never runs by itself and never replaces this MoveEye; after an update of MoveEye it is refreshed by itself (never over your own changes)."),
                                       ("claude", "Start Claude Code there:"), ("submit", "📤 Submit"), ("sub_note", "Sends the chosen files with a note to GitHub as a new branch einsendung/<date>_<name> (only into the folder eingang/). The copy stays as it is."),
                                       ("name", "Short name"), ("what", "What / why"), ("wish", "Wish to Claude"), ("push_me", "Push message to me"), ("send", "📤 Send"),
                                       ("files", "Files (changed or new)"), ("none", "No changed files."), ("key", "GitHub key (fine-grained token)"),
                                       ("key_set", "set"), ("key_unset", "not set"), ("key_save", "Save key"), ("key_test", "Test key"), ("cancel", "Cancel"),
                                       ("key_upd", "Use the existing GitHub key (from Updates)"))},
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
    except Exception as _qe:
        log_quiet("settings.devcopy_a", _qe)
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
    elif a == "submit":
        ok_, why = dk_submit(d)
    elif a == "token":
        ok_, why = dk_token_set((d or {}).get("token"))
    elif a == "token_use_update":
        if str(CFG.get("devcopy_gh_token") or "").strip() or not str(CFG.get("update_token") or "").strip():
            ok_, why = False, "?"
        else:
            CFG["devcopy_gh_token"] = str(CFG.get("update_token") or "").strip()
            try:
                save_settings()
            except Exception as _qe:
                log_quiet("settings.devcopy_c", _qe)
            log_event("sys", "Developer copy: the GitHub key of the updates is used for submitting (chosen by the administrator)")
            DK.update(msg="Taken over - now «Test key» shows whether it may write.", err="", fmt={}); ok_, why = True, ""
    elif a == "token_test":
        ok_, why = dk_token_test()
        if ok_:
            DK.update(msg=why, err="", fmt={}); why = ""
    elif a == "changes":
        st = dk_state(lang, check=False)
        path, w_ = dk_check_dir()
        if w_ or not st["exists"] or st["busy"]:
            st.update(ok=False, error=_dk_t(w_ or ("git is working on the copy …" if st["busy"] else "There is no copy in this folder yet - «Create developer copy» first."), lang)); return st
        ch, bs, bct = dk_changes(path)
        for c_ in ch:
            c_["st_t"] = tr("file " + c_["st"], lang)
        st["changes"] = ch; st["base"] = bs + " · " + _dk_date(bct)
        return st
    else:
        ok_, why = False, "?"
    if ok_ and a in ("create", "refresh", "backup", "submit"):
        log_event("sys", "Developer copy: %s started by the administrator" % a)
    st = dk_state(lang, check=False)
    if not ok_:
        st.update(ok=False, error=_dk_t(why, norm_lang(lang) if lang else cur_lang(),
                                        {"need": _dk_fmt(DK_NEED + dk_min_free(), lang), "free": _dk_fmt(dk_free(st.get("path") or dk_home()), lang)}))
    return st


# ---- «📤 Einsenden»: changed files of the copy -> a new branch einsendung/<date>_<name> on GitHub (only under eingang/) ----------
# Zusatz des Besitzers (05.12.2026): Dateien auswählen, Name, «Was / warum», «Wunsch an Claude»; MoveEye schreibt notiz.md (Format
# eingang/_vorlage/notiz.md) mit Grundlage (Version + Commit) und Dateiliste. Hochladen nur über die GitHub-API (Git Data: blobs,
# tree, commit, NEUE ref) – nie git push, nie main, nie ein bestehender Zweig, nur Pfade unter eingang/<Ordner>/. Der Schlüssel
# (devcopy_gh_token, fein eingeschränkter Token: nur MotionWatch, Contents read/write) steht wie update_token in den Einstellungen
# (Datei 0600), nur der Administrator setzt ihn, er geht nie an eine Seite, ins Protokoll oder in eine Antwort.
DK_REPO = "DonElektro/MotionWatch"
DK_SUB_MAX_FILES = 100
DK_SUB_MAX_FILE = 10 * 1024 * 1024
DK_SUB_MAX_ALL = 30 * 1024 * 1024
# Übergaben Nr 15: no key and no private push topic goes to GitHub (submissions become public branches at once). Real formats only
# (the tests use short stand-ins like «github_pat_TEST…»), plus the secrets of THIS device as they are (key, tokens, long topics).
DK_SECRET_RE = re.compile(rb"github_pat_[A-Za-z0-9]{22}_[A-Za-z0-9]{59}|\bgh[pousr]_[A-Za-z0-9]{36}\b|sk-ant-[a-z]{3,6}\d{2}-[A-Za-z0-9_-]{80,}"
                          rb"|-----BEGIN [A-Z ]*PRIVATE KEY-----\s*[A-Za-z0-9+/=\s]{100,}")
DK_SECRET_WHY = "A file contains a key or a private push topic - nothing was sent. Take it out and try again."


def dk_secret_values():
    """the secrets of this device as bytes (at least 16 characters): GitHub keys, the Anthropic key, the update key, ntfy topics"""
    out = []
    for k, v in list(CFG.items()):
        if not isinstance(v, str) or not re.search(r"token|_key$|topic|notify_url|secret|passw", k):
            continue
        v = v.strip()
        if v.startswith(("http://", "https://")):
            v = v.rstrip("/").rsplit("/", 1)[-1].split("?", 1)[0]       # ntfy: the topic is the last part of the address
        if len(v) >= 16 and " " not in v:
            out.append(v.encode("utf-8"))
    try:
        with open(os.path.join(dk_home(), ".config", "claude-api", "key"), "rb") as f:
            k_ = f.read(400).strip()
            if len(k_) >= 16:
                out.append(k_)
    except OSError:
        pass
    return out


def dk_secret_hit(data):
    """True when data holds a key / token in a real format or a secret of this device (never says which one)"""
    if DK_SECRET_RE.search(data or b""):
        return True
    return any(v in (data or b"") for v in dk_secret_values())
DK_API_S = 60


def dk_gh_api():
    return (os.environ.get("MW_TEST_GH_API") or "https://api.github.com").rstrip("/")


def dk_gh_web():
    return (os.environ.get("MW_TEST_GH_WEB") or "https://github.com").rstrip("/")


def dk_changes(path):
    """[{path, st: new / changed / deleted, size}] - everything that differs from the GitHub state the copy is based on"""
    base = ""
    for ref in ("refs/remotes/origin/main", "FETCH_HEAD"):
        rc, o = dk_run(["merge-base", "HEAD", ref], path)
        if rc == 0 and o:
            base = o.split()[0]; break
    base = base or "HEAD"
    out, seen = [], set()
    rc, o = dk_run(["diff", "--name-status", "--no-renames", "-z", base], path)
    parts = o.split("\0") if rc == 0 and o else []
    for k in range(0, len(parts) - 1, 2):
        st, p = parts[k].strip(), parts[k + 1]
        if p and p not in seen:
            seen.add(p); out.append({"path": p, "st": "deleted" if st.startswith("D") else "new" if st.startswith("A") else "changed"})
    rc, o = dk_run(["ls-files", "--others", "--exclude-standard", "-z"], path)
    for p in (o.split("\0") if rc == 0 and o else []):
        if p and p not in seen:
            seen.add(p); out.append({"path": p, "st": "new"})
    for x in out:
        fp = os.path.join(path, x["path"])
        x["size"] = os.path.getsize(fp) if x["st"] != "deleted" and os.path.isfile(fp) else 0
    rc, o = dk_run(["log", "-1", "--format=%h %ct", base], path)
    b = o.split() if rc == 0 else []
    return out, (b[0] if b else "?"), (int(b[1]) if len(b) > 1 else 0)


def dk_sub_name(raw):
    """«Mein Schach!» -> «mein-schach» (a-z 0-9 - _, at most 40)"""
    s = str(raw or "").strip().lower()
    for a_, b_ in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("é", "e"), ("è", "e"), ("à", "a")):
        s = s.replace(a_, b_)
    s = re.sub(r"[^a-z0-9_-]+", "-", s).strip("-_")[:40].strip("-_")
    return s


def _dk_gh(method, url, tok, data=None):
    """(status, json) - the key only in the header; errors never carry it"""
    import urllib.request as _ur, urllib.error as _ue
    body = json.dumps(data).encode() if data is not None else None
    rq = _ur.Request(dk_gh_api() + url, data=body, method=method, headers={
        "Authorization": "Bearer " + tok, "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "MoveEye", "Content-Type": "application/json"})
    try:
        with _ur.urlopen(rq, timeout=DK_API_S) as r:
            raw = r.read()
            return r.status, (json.loads(raw) if raw else {})
    except _ue.HTTPError as e:
        try:
            return e.code, json.loads(e.read() or b"{}")
        except ValueError:
            return e.code, {}
    except Exception:
        return 0, {}


def dk_gh_why(code):
    if code == 401:
        return "GitHub does not accept the key (wrong or expired) - make a new one."
    if code in (403, 404):
        return "The key has no write access to MotionWatch (Contents: read and write, only this repository)."
    if code == 422:
        return "GitHub refused it - try another name."
    if code == 0:
        return "no internet or GitHub not reachable - try again with internet"
    return "GitHub could not do it"


def dk_token_set(tok):
    tok = str(tok or "").strip()
    if tok and (len(tok) > 300 or not re.fullmatch(r"[A-Za-z0-9_\-]+", tok)):
        return False, "That does not look like a GitHub key."
    CFG["devcopy_gh_token"] = tok
    try:
        save_settings()
    except Exception as _qe:
        log_quiet("settings.devcopy_b", _qe)
    log_event("sys", "Developer copy: GitHub key " + ("saved" if tok else "deleted"))
    return True, ""


def dk_token_test():
    tok = str(CFG.get("devcopy_gh_token") or "").strip()
    if not tok:
        return False, "No GitHub key yet - see the manual (4 steps)."
    c, j = _dk_gh("GET", "/repos/" + DK_REPO, tok)
    if c != 200:
        log_event("sys", "Developer copy: GitHub key test: HTTP %d" % c)
        return False, dk_gh_why(c)
    perm = (j or {}).get("permissions")
    if isinstance(perm, dict) and not perm.get("push"):
        return False, "The key may only read - make a new one with «Contents: Read and write» (manual, 4 steps)."
    # the real test of writing (a fine-grained key can read but not write): one small loose blob, no branch, nothing visible
    import base64
    c, j = _dk_gh("POST", "/repos/%s/git/blobs" % DK_REPO, tok, {"content": base64.b64encode(b"MoveEye key test\n").decode(), "encoding": "base64"})
    if c != 201:
        log_event("sys", "Developer copy: GitHub key test: write HTTP %d" % c)
        return False, ("The key may only read - make a new one with «Contents: Read and write» (manual, 4 steps)." if c in (403, 404) else dk_gh_why(c))
    log_event("sys", "Developer copy: GitHub key test ok")
    return True, "The key works."


def dk_notiz(name, what, wish, files, base_short, base_ct, deleted):
    lines = ["# Einsendung: " + name, "",
             "- **Was:** " + (", ".join("`%s`" % f for f in files[:8]) + (" …" if len(files) > 8 else "") if files else "–"),
             "- **Grundlage:** MoveEye %s · Entwickler-Kopie auf Commit %s (%s)" % (APP_VERSION, base_short, _dk_date(base_ct)),
             "- **Warum / was ist anders:** " + (" ".join(str(what or "").split()) or "–"),
             "- **Getestet:** –",
             "- **Wunsch an Claude:** " + (" ".join(str(wish or "").split()) or "–"),
             "", "## Dateien", ""]
    lines += ["- `%s`" % f for f in files]
    lines += ["- `%s` (gelöscht – nicht mitgeschickt)" % f for f in deleted]
    lines += ["", "_Eingesandt aus MoveEye (Entwickler-Kopie) am %s._" % time.strftime("%d.%m.%Y %H:%M"), ""]
    return "\n".join(lines)


def _dk_submit_work(path, folder, files, notiz, push):
    import base64
    tok = str(CFG.get("devcopy_gh_token") or "").strip()
    ref = "einsendung/" + folder
    try:
        c, j = _dk_gh("GET", "/repos/%s/git/ref/heads/main" % DK_REPO, tok)
        main_sha = ((j or {}).get("object") or {}).get("sha", "")
        if c != 200 or not main_sha:
            raise RuntimeError(dk_gh_why(c))
        c, _j = _dk_gh("GET", "/repos/%s/git/ref/heads/%s" % (DK_REPO, ref), tok)
        c2, _j = _dk_gh("GET", "/repos/%s/contents/eingang/%s?ref=main" % (DK_REPO, folder), tok)
        if c == 200 or c2 == 200:
            raise RuntimeError("This name is already taken today - choose another one.")
        c, j = _dk_gh("GET", "/repos/%s/git/commits/%s" % (DK_REPO, main_sha), tok)
        base_tree = ((j or {}).get("tree") or {}).get("sha", "")
        if c != 200 or not base_tree:
            raise RuntimeError(dk_gh_why(c))
        tree = []
        for rel, data in [(f, None) for f in files] + [("notiz.md", notiz.encode("utf-8"))]:
            if data is None:
                with open(os.path.join(path, rel), "rb") as fh:
                    data = fh.read()
            if dk_secret_hit(data):
                log_event("sys", "Developer copy: submission %s stopped - %s holds a key or private topic" % (folder, rel))
                raise RuntimeError(DK_SECRET_WHY)
            dest = "eingang/%s/%s" % (folder, rel)
            if not dest.startswith("eingang/" + folder + "/") or "/../" in "/" + dest + "/":
                raise RuntimeError("GitHub could not do it")
            c, j = _dk_gh("POST", "/repos/%s/git/blobs" % DK_REPO, tok, {"content": base64.b64encode(data).decode(), "encoding": "base64"})
            if c != 201 or not (j or {}).get("sha"):
                raise RuntimeError(dk_gh_why(c))
            tree.append({"path": dest, "mode": "100644", "type": "blob", "sha": j["sha"]})
        c, j = _dk_gh("POST", "/repos/%s/git/trees" % DK_REPO, tok, {"base_tree": base_tree, "tree": tree})
        if c != 201 or not (j or {}).get("sha"):
            raise RuntimeError(dk_gh_why(c))
        c, j = _dk_gh("POST", "/repos/%s/git/commits" % DK_REPO, tok, {"message": "Einsendung %s (aus MoveEye %s, Entwickler-Kopie)" % (folder, APP_VERSION),
                                                                         "tree": j["sha"], "parents": [main_sha]})
        if c != 201 or not (j or {}).get("sha"):
            raise RuntimeError(dk_gh_why(c))
        full = "refs/heads/" + ref
        assert full.startswith("refs/heads/einsendung/") and full != "refs/heads/main"
        c, _j = _dk_gh("POST", "/repos/%s/git/refs" % DK_REPO, tok, {"ref": full, "sha": j["sha"]})   # only a NEW branch (never PATCH)
        if c != 201:
            raise RuntimeError("This name is already taken today - choose another one." if c == 422 else dk_gh_why(c))
    except Exception as e:
        why = str(e) if str(e) in _DK_REASONS_GH else "GitHub could not do it"
        log_event("sys", "Developer copy: submission %s not sent: %s" % (folder, why))
        _dk_done(err=why)
        return False
    link = "%s/%s/tree/%s" % (dk_gh_web(), DK_REPO, ref)
    log_event("sys", "Developer copy: submission sent: branch %s, %d files" % (ref, len(files)))
    if push:
        dk_push(tr("Developer copy: a new submission is on GitHub:", cur_lang()) + " " + ref + " - " + link)
    _dk_done(msg="Sent: the branch «{b}» on GitHub ({n} files) - {link}", b=ref, n=len(files), link=link)
    DK["link"] = link
    return True


def dk_submit(d, wait=False):
    """{name, what, wish, files, push} -> (started, English reason when not)"""
    why = dk_platform()
    if why:
        return False, why
    if not str(CFG.get("devcopy_gh_token") or "").strip():
        return False, "No GitHub key yet - see the manual (4 steps)."
    path, why = dk_check_dir()
    if why or not os.path.isdir(os.path.join(path, ".git")):
        return False, why or "There is no copy in this folder yet - «Create developer copy» first."
    name = dk_sub_name((d or {}).get("name"))
    if not name:
        return False, "Enter a short name (letters, digits, -)."
    ch, bshort, bct = dk_changes(path)
    have = {x["path"]: x for x in ch}
    want = [str(p) for p in ((d or {}).get("files") or []) if isinstance(p, str)]
    files = [p for p in dict.fromkeys(want) if p in have and have[p]["st"] != "deleted"]
    deleted = [p for p in dict.fromkeys(want) if p in have and have[p]["st"] == "deleted"]
    if not files and not deleted:
        return False, "Choose at least one file."
    if len(files) > DK_SUB_MAX_FILES or any(have[p]["size"] > DK_SUB_MAX_FILE for p in files) or sum(have[p]["size"] for p in files) > DK_SUB_MAX_ALL:
        return False, "Too many or too big files (at most 100 files, 10 MB each, 30 MB together)."
    folder = time.strftime("%Y-%m-%d") + "_" + name
    notiz = dk_notiz(name, (d or {}).get("what"), (d or {}).get("wish"), files, bshort, bct, deleted)
    with DK["lock"]:
        if DK["busy"] or DK["rbusy"]:
            return False, "git is working on the copy …"
        DK.update(busy="submit", msg="", err="", fmt={}, link="")
    args = (path, folder, files, notiz, bool((d or {}).get("push")))
    if wait:
        _dk_submit_work(*args)
    else:
        threading.Thread(target=_dk_submit_work, args=args, daemon=True, name="devcopy-submit").start()
    return True, ""






def _639zzzzzzzt_entwickler_kopie_routes(app, reply, body):    # + 639zzzzzzzt: /api/devcopy (GET state, POST actions)
    from flask import request, g

    @app.route("/api/devcopy", methods=["GET", "POST"])
    def api_devcopy():
        d = body() if request.method == "POST" else {}
        L = norm_lang(request.args.get("lang") or d.get("lang") or CFG.get("lang"))
        if getattr(g, "role", "admin") != "admin" or getattr(g, "appkey", None) or CFG.get("lock_on"):
            return reply({"ok": False, "error": tr("Only for the administrator", L)}, 403)
        if request.method == "GET" and request.args.get("brief"):
            a = dk_ask()
            return reply({"ok": True, "ask": bool(a), "text": _dk_t("Developer copy: you have own changes ({n} files) - not refreshed. Decide in Settings → System & updates.", L,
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


ROUTE_HOOKS.append(_639zzzzzzzt_entwickler_kopie_routes)  # Phase 2 (P8a): the web routes of this part, in part order (550)


# ---- the menu: Einstellungen › System & Updates › Entwickler-Kopie (web and window) ---------------------------------------------------------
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
  let BOX = null, TM = null, LAST = 0, TT = {};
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
    const sb = BOX.querySelector(".dk-subbtn"); sb.textContent = tt.submit || "Submit"; sb.hidden = !j.exists; sb.disabled = !j.can || !!j.busy;
    BOX.querySelector(".dk-keylbl").textContent = (tt.key || "Key") + ": " + (j.token_set ? tt.key_set : tt.key_unset);
    BOX.querySelector(".dk-keysave").textContent = tt.key_save || "Save"; BOX.querySelector(".dk-keytest").textContent = tt.key_test || "Test";
    BOX.querySelector(".dk-keyrow").hidden = !j.can;
    const ku = BOX.querySelector(".dk-keyupd"); ku.textContent = tt.key_upd || ""; ku.hidden = !j.token_update;
    const F = BOX.querySelector(".dk-form");
    F.querySelector(".dk-subnote").textContent = tt.sub_note || "";
    [["name", ".dk-l-name"], ["what", ".dk-l-what"], ["wish", ".dk-l-wish"], ["push_me", ".dk-l-push"], ["files", ".dk-l-files"]].forEach(([k, sel]) => { F.querySelector(sel).textContent = tt[k] || k; });
    F.querySelector(".dk-send").textContent = tt.send || "Send"; F.querySelector(".dk-cancel").textContent = tt.cancel || "Cancel";
    const lk = BOX.querySelector(".dk-link"); lk.hidden = !j.link || !!j.busy || !!(j.error || j.err); if (j.link) { lk.href = j.link; lk.textContent = j.link; }
    TT = tt;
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
      "#dkpanel .dk-st{margin-top:6px;white-space:pre-wrap}#dkpanel .dk-form{border:1px solid var(--line);border-radius:10px;padding:8px 10px;margin-top:8px}" +
      "#dkpanel .dk-fl{display:flex;flex-direction:column;gap:3px;margin-top:6px;font-size:13px}#dkpanel .dk-fl input,#dkpanel .dk-fl textarea{width:100%;box-sizing:border-box}" +
      "#dkpanel textarea{background:transparent;color:inherit;border:1px solid var(--line);border-radius:8px;padding:6px 8px;font:inherit}" +
      "#dkpanel .dk-chk{display:flex;gap:6px;align-items:baseline;margin-top:4px;overflow-wrap:anywhere}#dkpanel .dk-files{max-height:240px;overflow:auto}";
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
    const sub = E("button", "sec dk-subbtn"); sub.type = "button"; sub.style.cssText = "width:100%;margin-top:8px"; BOX.appendChild(sub);
    const F = E("div", "dk-form"); F.hidden = true;
    F.appendChild(E("div", "mut dk-subnote"));
    const lab = (cls, el) => { const w = E("label", "dk-fl"); w.append(E("span", cls), el); F.appendChild(w); return el; };
    const fn = lab("dk-l-name", E("input", "dk-name")); fn.type = "text"; fn.maxLength = 40; fn.placeholder = "schach-tasten";
    const fw = lab("dk-l-what", E("textarea", "dk-what")); fw.rows = 3;
    const fs = lab("dk-l-wish", E("textarea", "dk-wish")); fs.rows = 2;
    F.appendChild(E("div", "mut dk-l-files"));
    const FL = E("div", "dk-files"); F.appendChild(FL);
    const pw = E("label", "dk-chk"), pc = E("input"); pc.type = "checkbox"; pc.className = "dk-push"; pw.append(pc, E("span", "dk-l-push")); F.appendChild(pw);
    const fb = E("div", "btns"), bs = E("button", "dk-send"), bx = E("button", "sec dk-cancel"); bs.type = bx.type = "button"; fb.append(bs, bx); F.appendChild(fb);
    BOX.appendChild(F);
    const lk = E("a", "dk-link"); lk.target = "_blank"; lk.rel = "noopener"; lk.hidden = true; lk.style.cssText = "display:block;margin-top:6px;overflow-wrap:anywhere"; BOX.appendChild(lk);
    sub.onclick = async () => {
      F.hidden = !F.hidden; if (F.hidden) return;
      FL.textContent = "…";
      let j = null; try { j = await P({action: "changes"}); } catch (e) {}
      FL.textContent = "";
      if (!j || !j.ok) { FL.appendChild(E("div", "err", "⚠ " + ((j && j.error) || "error"))); return; }
      if (!(j.changes || []).length) FL.appendChild(E("div", "mut", TT.none || "–"));
      (j.changes || []).forEach(c => { const w = E("label", "dk-chk"), cb = E("input"); cb.type = "checkbox"; cb.value = c.path; cb.checked = true;
        w.append(cb, E("code", "", c.path), E("span", "mut", " · " + (c.st_t || c.st))); FL.appendChild(w); });
    };
    bx.onclick = () => { F.hidden = true; };
    bs.onclick = () => act({action: "submit", name: fn.value, what: fw.value, wish: fs.value, push: pc.checked,
                            files: [...FL.querySelectorAll("input:checked")].map(x => x.value)}).then(() => { });
    const kr = E("div", "dk-keyrow"); kr.style.marginTop = "10px";
    kr.appendChild(E("div", "mut dk-keylbl"));
    const ki = E("input", "dk-key"); ki.type = "password"; ki.autocomplete = "off"; ki.placeholder = "github_pat_…";
    const kb = E("div", "btns"), k1 = E("button", "sec dk-keysave"), k2 = E("button", "sec dk-keytest"); k1.type = k2.type = "button";
    k1.onclick = () => { const v = ki.value; ki.value = ""; act({action: "token", token: v}); };
    k2.onclick = () => act({action: "token_test"});
    const k3 = E("button", "sec dk-keyupd"); k3.type = "button"; k3.hidden = true; k3.onclick = () => act({action: "token_use_update"});
    ki.style.width = "100%"; kb.append(k1, k2); kr.append(ki, kb, k3); k3.style.cssText = "width:100%;margin-top:6px"; BOX.appendChild(kr);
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


# ---- window (Tkinter): the same in Einstellungen → System & Updates → Entwickler-Kopie ---------------------------------------------------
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
    W["submit"] = ttk.Button(sbody, text=t["submit"] + " …", command=lambda: _dk_tk_submit(app, paint))
    W["submit"].pack(fill="x", pady=(6, 0))
    keylbl = ttk.Label(sbody, text="", style="Mut.TLabel"); keylbl.pack(anchor="w", pady=(8, 0))
    kf = ttk.Frame(sbody); kf.pack(fill="x")
    kvar = tk.StringVar(value="")
    ttk.Entry(kf, textvariable=kvar, show="•").pack(side="left", fill="x", expand=True, padx=(0, 4))

    def _ksave():
        v = kvar.get(); kvar.set(""); act("token", token=v)
    ttk.Button(kf, text=t["key_save"], command=_ksave).pack(side="left", padx=(0, 4))
    ttk.Button(kf, text=t["key_test"], command=lambda: act("token_test")).pack(side="left")
    W["keyupd"] = ttk.Button(sbody, text=t["key_upd"], command=lambda: act("token_use_update"))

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
        W["submit"].state(["disabled"] if (not j["exists"] or j["busy"]) else ["!disabled"])
        keylbl.config(text=j["t"]["key"] + ": " + (j["t"]["key_set"] if j["token_set"] else j["t"]["key_unset"]))
        if j.get("token_update"):
            W["keyupd"].pack(fill="x", pady=(4, 0))
        else:
            W["keyupd"].pack_forget()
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


def _dk_tk_submit(app, paint):
    """the window «📤 Einsenden»: files with ticks, name, what / why, wish, push"""
    j = dk_api({"action": "changes"})
    t = j["t"]
    if not j.get("ok"):
        paint(j); return
    w = tk.Toplevel(app.root); w.title("MoveEye · " + t["submit"]); w.configure(bg=C["panel"])
    fr = ttk.Frame(w, padding=10); fr.pack(fill="both", expand=True)
    ttk.Label(fr, text=t["sub_note"], style="Mut.TLabel", wraplength=420, justify="left").pack(anchor="w")
    ent = {}
    for k in ("name", "what", "wish"):
        ttk.Label(fr, text=t[k]).pack(anchor="w", pady=(6, 0))
        ent[k] = tk.StringVar(); ttk.Entry(fr, textvariable=ent[k], width=56).pack(fill="x")
    ttk.Label(fr, text=t["files"] + " (" + j.get("base", "") + ")", style="Mut.TLabel").pack(anchor="w", pady=(6, 0))
    chk = []
    for c in j.get("changes") or []:
        v = tk.BooleanVar(value=True); chk.append((c["path"], v))
        ttk.Checkbutton(fr, text="%s · %s" % (c["path"], c.get("st_t") or c["st"]), variable=v).pack(anchor="w")
    if not chk:
        ttk.Label(fr, text=t["none"], style="Mut.TLabel").pack(anchor="w")
    pv = tk.BooleanVar(value=False)
    ttk.Checkbutton(fr, text=t["push_me"], variable=pv).pack(anchor="w", pady=(6, 0))
    out = ttk.Label(fr, text="", wraplength=420, justify="left"); out.pack(anchor="w", pady=(6, 0))

    def send():
        r = dk_api({"action": "submit", "name": ent["name"].get(), "what": ent["what"].get(), "wish": ent["wish"].get(), "push": pv.get(),
                    "files": [p_ for p_, v_ in chk if v_.get()]})
        if r.get("ok"):
            w.destroy(); paint(r)
        else:
            out.config(text="⚠ " + r.get("error", ""))
    bf = ttk.Frame(fr); bf.pack(fill="x", pady=(8, 0))
    ttk.Button(bf, text=t["send"], command=send).pack(side="left", expand=True, fill="x", padx=(0, 4))
    ttk.Button(bf, text=t["cancel"], command=w.destroy).pack(side="left", expand=True, fill="x")


# wraps: App._build_section
App._build_section = _dk_tk_build_section


# ---- the manual: one paragraph at the end of «System & network» ------------------------------------------------------------------
HELP_DK = {
    "de": '<p id="dk-help"><b>⎇ Entwickler-Kopie (Einstellungen → System & Updates → Entwickler-Kopie, nur Administrator, nur auf dem Pi / Linux mit git):</b> «Entwickler-Kopie anlegen» holt das ganze MoveEye-Repository von GitHub (git clone, die letzten 50 Stände, etwa 0,8 GB) in einen Ordner unter deinem Home, Standard <code>~/Desktop/Claude/MotionWatch</code>. Dort kannst du mit Claude Code eigene Änderungen ausprobieren: <code>cd ~/Desktop/Claude/MotionWatch &amp;&amp; claude</code>. Die Kopie läuft nie von selbst und ersetzt nie dieses MoveEye. «Kopie auffrischen» holt den neusten Stand nur, wenn du nichts geändert hast; nach jedem Update von MoveEye geschieht das von selbst. Hast du eigene Änderungen, wird nichts überschrieben: MoveEye fragt (Push und Balken oben) – «Eigene Änderungen sichern und auffrischen» (Zweig <code>sicherung-…</code> im selben Ordner), «Behalten» oder «Später fragen». Fehlt git: <code>sudo apt install git</code>. <b>📤 Einsenden:</b> geänderte Dateien ankreuzen, kurzer Name, «Was / warum», «Wunsch an Claude» – MoveEye legt sie mit einer <code>notiz.md</code> als neuen Zweig <code>einsendung/JJJJ-MM-TT_name</code> auf GitHub ab (nur im Ordner <code>eingang/</code>, nie auf main); die Kopie bleibt, wie sie ist. Dafür braucht es einmal einen GitHub-Schlüssel: 1. github.com → Settings → Developer settings, 2. «Fine-grained tokens» → «Generate new token», 3. «Only select repositories» → nur MotionWatch, 4. Permissions → «Contents: Read and write», erzeugen, kopieren und hier unter «GitHub-Schlüssel» speichern, dann «Schlüssel testen». Ist unter «Updates» schon ein GitHub-Schlüssel hinterlegt, bietet MoveEye ihn an («Vorhandenen GitHub-Schlüssel verwenden», nur nach Klick); «Schlüssel testen» zeigt, ob er schreiben darf.</p>',
    "en": '<p id="dk-help"><b>⎇ Developer copy (Settings → System & updates → Developer copy, administrator only, only on the Pi / Linux with git):</b> «Create developer copy» fetches the whole MoveEye repository from GitHub (git clone, the last 50 states, about 0.8 GB) into a folder in your home, by default <code>~/Desktop/Claude/MotionWatch</code>. There you can try your own changes with Claude Code: <code>cd ~/Desktop/Claude/MotionWatch &amp;&amp; claude</code>. The copy never runs by itself and never replaces this MoveEye. «Refresh copy» fetches the newest state only when you changed nothing; after every update of MoveEye this happens by itself. With own changes nothing is overwritten: MoveEye asks (push and a bar at the top) – «Save own changes and refresh» (branch <code>sicherung-…</code> in the same folder), «Keep» or «Ask later». Without git: <code>sudo apt install git</code>. <b>📤 Submit:</b> tick the changed files, a short name, «What / why», «Wish to Claude» – MoveEye puts them with a <code>notiz.md</code> as a new branch <code>einsendung/YYYY-MM-DD_name</code> on GitHub (only in the folder <code>eingang/</code>, never on main); the copy stays as it is. It needs a GitHub key once: 1. github.com → Settings → Developer settings, 2. «Fine-grained tokens» → «Generate new token», 3. «Only select repositories» → only MotionWatch, 4. Permissions → «Contents: Read and write», generate, copy and save it here under «GitHub key», then «Test key». If a GitHub key is already saved under «Updates», MoveEye offers it («Use the existing GitHub key», only after a click); «Test key» shows whether it may write.</p>',
    "fr": '<p id="dk-help"><b>⎇ Copie de développement (Réglages → Système et mises à jour → Copie de développement, administrateur seulement, seulement sur le Pi / Linux avec git) :</b> «Créer la copie de développement» récupère tout le dépôt MoveEye depuis GitHub (git clone, les 50 derniers états, environ 0,8 Go) dans un dossier de ton dossier personnel, par défaut <code>~/Desktop/Claude/MotionWatch</code>. Là, tu peux essayer tes propres modifications avec Claude Code : <code>cd ~/Desktop/Claude/MotionWatch &amp;&amp; claude</code>. La copie ne démarre jamais seule et ne remplace jamais ce MoveEye. «Actualiser la copie» récupère le dernier état seulement si tu n’as rien modifié ; après chaque mise à jour de MoveEye, cela se fait tout seul. Avec tes propres modifications, rien n’est écrasé : MoveEye demande (notification et barre en haut) – «Sauvegarder mes modifications et actualiser» (branche <code>sicherung-…</code> dans le même dossier), «Garder» ou «Demander plus tard». Sans git : <code>sudo apt install git</code>. <b>📤 Envoyer :</b> coche les fichiers modifiés, un nom court, «Quoi / pourquoi», «Souhait pour Claude» – MoveEye les dépose avec une <code>notiz.md</code> comme nouvelle branche <code>einsendung/AAAA-MM-JJ_nom</code> sur GitHub (seulement dans le dossier <code>eingang/</code>, jamais sur main) ; la copie reste telle quelle. Il faut une fois une clé GitHub : 1. github.com → Settings → Developer settings, 2. «Fine-grained tokens» → «Generate new token», 3. «Only select repositories» → seulement MotionWatch, 4. Permissions → «Contents: Read and write», générer, copier et l’enregistrer ici sous «Clé GitHub», puis «Tester la clé». Si une clé GitHub est déjà enregistrée sous «Mises à jour», MoveEye la propose («Utiliser la clé GitHub existante», seulement après un clic) ; «Tester la clé» montre si elle peut écrire.</p>',
    "it": '<p id="dk-help"><b>⎇ Copia per sviluppo (Impostazioni → Sistema e aggiornamenti → Copia per sviluppo, solo amministratore, solo sul Pi / Linux con git):</b> «Crea copia per sviluppo» scarica l’intero repository MoveEye da GitHub (git clone, gli ultimi 50 stati, circa 0,8 GB) in una cartella della tua home, di default <code>~/Desktop/Claude/MotionWatch</code>. Lì puoi provare le tue modifiche con Claude Code: <code>cd ~/Desktop/Claude/MotionWatch &amp;&amp; claude</code>. La copia non si avvia mai da sola e non sostituisce mai questo MoveEye. «Aggiorna copia» scarica lo stato più recente solo se non hai modificato nulla; dopo ogni aggiornamento di MoveEye avviene da sé. Con modifiche tue non viene sovrascritto nulla: MoveEye chiede (notifica e barra in alto) – «Salva le mie modifiche e aggiorna» (ramo <code>sicherung-…</code> nella stessa cartella), «Tieni» o «Chiedi più tardi». Senza git: <code>sudo apt install git</code>. <b>📤 Invia:</b> spunta i file modificati, un nome breve, «Cosa / perché», «Desiderio per Claude» – MoveEye li mette con una <code>notiz.md</code> come nuovo ramo <code>einsendung/AAAA-MM-GG_nome</code> su GitHub (solo nella cartella <code>eingang/</code>, mai su main); la copia resta com’è. Serve una volta una chiave GitHub: 1. github.com → Settings → Developer settings, 2. «Fine-grained tokens» → «Generate new token», 3. «Only select repositories» → solo MotionWatch, 4. Permissions → «Contents: Read and write», genera, copia e salvala qui in «Chiave GitHub», poi «Prova chiave». Se in «Aggiornamenti» c’è già una chiave GitHub, MoveEye la propone («Usa la chiave GitHub esistente», solo dopo un clic); «Prova chiave» mostra se può scrivere.</p>',
    "rm": '<p id="dk-help"><b>⎇ Copia da svilup (Parameters → Sistem ed actualisaziuns → Copia da svilup, mo administratur, mo sin il Pi / Linux cun git):</b> «Crear la copia da svilup» prenda l’entir repository MoveEye da GitHub (git clone, ils ultims 50 stadis, circa 0,8 GB) en in ordinatur da tia home, sco standard <code>~/Desktop/Claude/MotionWatch</code>. Là pos ti empruvar atgnas midadas cun Claude Code: <code>cd ~/Desktop/Claude/MotionWatch &amp;&amp; claude</code>. La copia na va mai da sasezza e na remplazza mai quest MoveEye. «Actualisar la copia» prenda il stadi il pli nov mo sche ti n’has midà nagut; suenter mintga actualisaziun da MoveEye capita quai da sasezza. Cun atgnas midadas na vegn nagut surscrit: MoveEye dumonda (push e trav sisum) – «Segirar atgnas midadas ed actualisar» (rom <code>sicherung-…</code> en il medem ordinatur), «Tegnair» u «Dumandar pli tard». Senza git: <code>sudo apt install git</code>. <b>📤 Trametter:</b> marcar las datotecas midadas, in num curt, «Tge / pertge», «Giavisch a Claude» – MoveEye las metta cun ina <code>notiz.md</code> sco nov rom <code>einsendung/AAAA-MM-DD_num</code> sin GitHub (mo en l’ordinatur <code>eingang/</code>, mai sin main); la copia resta sco ch’ella è. Per quai dovri ina giada ina clav GitHub: 1. github.com → Settings → Developer settings, 2. «Fine-grained tokens» → «Generate new token», 3. «Only select repositories» → mo MotionWatch, 4. Permissions → «Contents: Read and write», generar, copiar e memorisar qua sut «Clav GitHub», lura «Testar la clav». Sch’i dat gia ina clav GitHub sut «Actualisaziuns», la porscha MoveEye («Utilisar la clav GitHub existenta», mo suenter in clic); «Testar la clav» mussa, sch’ella dastga scriver.</p>',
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
    "Developer copy: you have own changes ({n} files) - nothing overwritten. Settings → System & updates → Developer copy: save and refresh, keep or ask later.": (
        "Entwickler-Kopie: du hast eigene Änderungen ({n} Dateien) – nichts überschrieben. Einstellungen → System & Updates → Entwickler-Kopie: sichern und auffrischen, behalten oder später fragen.",
        "Copie de développement : tu as des modifications propres ({n} fichiers) – rien n’a été écrasé. Réglages → Système et mises à jour → Copie de développement : sauvegarder et actualiser, garder ou demander plus tard.",
        "Copia per sviluppo: hai modifiche tue ({n} file) – nulla sovrascritto. Impostazioni → Sistema e aggiornamenti → Copia per sviluppo: salva e aggiorna, tieni o chiedi più tardi.",
        "Copia da svilup: ti has atgnas midadas ({n} datotecas) – nagut surscrit. Parameters → Sistem ed actualisaziuns → Copia da svilup: segirar ed actualisar, tegnair u dumandar pli tard."),
    "Developer copy: your copy has own commits - nothing overwritten. Settings → System & updates → Developer copy.": (
        "Entwickler-Kopie: deine Kopie hat eigene Commits – nichts überschrieben. Einstellungen → System & Updates → Entwickler-Kopie.",
        "Copie de développement : ta copie a ses propres commits – rien n’a été écrasé. Réglages → Système et mises à jour → Copie de développement.",
        "Copia per sviluppo: la tua copia ha commit propri – nulla sovrascritto. Impostazioni → Sistema e aggiornamenti → Copia per sviluppo.",
        "Copia da svilup: tia copia ha atgns commits – nagut surscrit. Parameters → Sistem ed actualisaziuns → Copia da svilup."),
    "Developer copy: you have own changes ({n} files) - not refreshed. Decide in Settings → System & updates.": (
        "Entwickler-Kopie: du hast eigene Änderungen ({n} Dateien) – nicht aufgefrischt. Entscheide unter Einstellungen → System & Updates.",
        "Copie de développement : tu as des modifications propres ({n} fichiers) – pas actualisée. Décide sous Réglages → Système et mises à jour.",
        "Copia per sviluppo: hai modifiche tue ({n} file) – non aggiornata. Decidi in Impostazioni → Sistema e aggiornamenti.",
        "Copia da svilup: ti has atgnas midadas ({n} datotecas) – betg actualisada. Decida sut Parameters → Sistem ed actualisaziuns."),
    "sending to GitHub …": ("wird an GitHub gesendet …", "envoi vers GitHub …", "invio a GitHub …", "vegn tramess a GitHub …"),
    "📤 Submit": ("📤 Einsenden", "📤 Envoyer", "📤 Invia", "📤 Trametter"),
    "Sends the chosen files with a note to GitHub as a new branch einsendung/<date>_<name> (only into the folder eingang/). The copy stays as it is.": (
        "Schickt die gewählten Dateien mit einer Notiz als neuen Zweig einsendung/<Datum>_<Name> an GitHub (nur in den Ordner eingang/). Die Kopie bleibt, wie sie ist.",
        "Envoie les fichiers choisis avec une note à GitHub comme nouvelle branche einsendung/<date>_<nom> (seulement dans le dossier eingang/). La copie reste telle quelle.",
        "Invia i file scelti con una nota a GitHub come nuovo ramo einsendung/<data>_<nome> (solo nella cartella eingang/). La copia resta com’è.",
        "Trametta las datotecas tschernidas cun ina notizia a GitHub sco nov rom einsendung/<data>_<num> (mo en l’ordinatur eingang/). La copia resta sco ch’ella è."),
    "file changed": ("geändert", "modifié", "modificato", "midà"),
    "file new": ("neu", "nouveau", "nuovo", "nov"),
    "file deleted": ("gelöscht", "supprimé", "eliminato", "stizzà"),
    "Short name": ("Kurzer Name", "Nom court", "Nome breve", "Num curt"),
    "What / why": ("Was / warum", "Quoi / pourquoi", "Cosa / perché", "Tge / pertge"),
    "Wish to Claude": ("Wunsch an Claude", "Souhait pour Claude", "Desiderio per Claude", "Giavisch a Claude"),
    "Push message to me": ("Push-Nachricht an mich", "Notification push pour moi", "Notifica push a me", "Messadi push a mai"),
    "📤 Send": ("📤 Senden", "📤 Envoyer", "📤 Invia", "📤 Trametter"),
    "Files (changed or new)": ("Dateien (geändert oder neu)", "Fichiers (modifiés ou nouveaux)", "File (modificati o nuovi)", "Datotecas (midadas u novas)"),
    "No changed files.": ("Keine geänderten Dateien.", "Aucun fichier modifié.", "Nessun file modificato.", "Naginas datotecas midadas."),
    "GitHub key (fine-grained token)": ("GitHub-Schlüssel (fein eingeschränkter Token)", "Clé GitHub (jeton à droits fins)", "Chiave GitHub (token a permessi limitati)",
        "Clav GitHub (token cun dretgs fins)"),
    "set": ("gesetzt", "définie", "impostata", "definì"),
    "not set": ("nicht gesetzt", "non définie", "non impostata", "betg definì"),
    "Save key": ("Schlüssel speichern", "Enregistrer la clé", "Salva chiave", "Memorisar la clav"),
    "Test key": ("Schlüssel testen", "Tester la clé", "Prova chiave", "Testar la clav"),
    "Use the existing GitHub key (from Updates)": ("Vorhandenen GitHub-Schlüssel verwenden (aus «Updates»)", "Utiliser la clé GitHub existante (des mises à jour)",
        "Usa la chiave GitHub esistente (degli aggiornamenti)", "Utilisar la clav GitHub existenta (da las actualisaziuns)"),
    "Taken over - now «Test key» shows whether it may write.": ("Übernommen – jetzt zeigt «Schlüssel testen», ob er schreiben darf.",
        "Repris – «Tester la clé» montre maintenant s’il peut écrire.", "Ripresa – ora «Prova chiave» mostra se può scrivere.",
        "Surpiglià – ussa mussa «Testar la clav», sch’ella dastga scriver."),
    "The key may only read - make a new one with «Contents: Read and write» (manual, 4 steps).": (
        "Der Schlüssel darf nur lesen – einen neuen mit «Contents: Read and write» machen (Anleitung, 4 Schritte).",
        "La clé peut seulement lire – crée-en une nouvelle avec «Contents: Read and write» (mode d’emploi, 4 étapes).",
        "La chiave può solo leggere – creane una nuova con «Contents: Read and write» (istruzioni, 4 passi).",
        "La clav dastga mo leger – far ina nova cun «Contents: Read and write» (instrucziun, 4 pass)."),
    "Cancel": ("Abbrechen", "Annuler", "Annulla", "Interrumper"),
    "No GitHub key yet - see the manual (4 steps).": ("Noch kein GitHub-Schlüssel – siehe Anleitung (4 Schritte).", "Pas encore de clé GitHub – voir le mode d’emploi (4 étapes).",
        "Ancora nessuna chiave GitHub – vedi le istruzioni (4 passi).", "Anc nagina clav GitHub – vesair l’instrucziun (4 pass)."),
    "That does not look like a GitHub key.": ("Das sieht nicht wie ein GitHub-Schlüssel aus.", "Cela ne ressemble pas à une clé GitHub.",
        "Non sembra una chiave GitHub.", "Quai na para betg ina clav GitHub."),
    "The key works.": ("Der Schlüssel funktioniert.", "La clé fonctionne.", "La chiave funziona.", "La clav funcziuna."),
    "Enter a short name (letters, digits, -).": ("Einen kurzen Namen eingeben (Buchstaben, Ziffern, -).", "Saisis un nom court (lettres, chiffres, -).",
        "Inserisci un nome breve (lettere, cifre, -).", "Endatar in num curt (bustabs, cifras, -)."),
    "Choose at least one file.": ("Mindestens eine Datei wählen.", "Choisis au moins un fichier.", "Scegli almeno un file.", "Tscherner almain ina datoteca."),
    "Too many or too big files (at most 100 files, 10 MB each, 30 MB together).": ("Zu viele oder zu grosse Dateien (höchstens 100 Dateien, je 10 MB, zusammen 30 MB).",
        "Trop de fichiers ou fichiers trop gros (au plus 100 fichiers, 10 Mo chacun, 30 Mo au total).",
        "Troppi file o file troppo grandi (al massimo 100 file, 10 MB ciascuno, 30 MB in tutto).",
        "Memia bleras u memia grondas datotecas (maximalmain 100 datotecas, mintgina 10 MB, ensemen 30 MB)."),
    "GitHub does not accept the key (wrong or expired) - make a new one.": ("GitHub nimmt den Schlüssel nicht an (falsch oder abgelaufen) – einen neuen machen.",
        "GitHub refuse la clé (fausse ou expirée) – crée-en une nouvelle.", "GitHub non accetta la chiave (errata o scaduta) – creane una nuova.",
        "GitHub n’accepta betg la clav (fallada u scadida) – far ina nova."),
    "The key has no write access to MotionWatch (Contents: read and write, only this repository).": (
        "Der Schlüssel darf in MotionWatch nicht schreiben (Contents: Read and write, nur dieses Repository).",
        "La clé n’a pas le droit d’écrire dans MotionWatch (Contents : Read and write, seulement ce dépôt).",
        "La chiave non può scrivere in MotionWatch (Contents: Read and write, solo questo repository).",
        "La clav na dastga betg scriver en MotionWatch (Contents: Read and write, mo quest repository)."),
    "GitHub refused it - try another name.": ("GitHub hat es abgelehnt – einen anderen Namen versuchen.", "GitHub a refusé – essaie un autre nom.",
        "GitHub l’ha rifiutato – prova un altro nome.", "GitHub ha refusà – emprova in auter num."),
    DK_SECRET_WHY: ("Eine Datei enthält einen Schlüssel oder ein privates Push-Thema – nichts gesendet. Herausnehmen und nochmals versuchen.",
        "Un fichier contient une clé ou un sujet push privé – rien n’a été envoyé. Retire-le et réessaie.",
        "Un file contiene una chiave o un argomento push privato – nulla è stato inviato. Toglilo e riprova.",
        "Ina datoteca cuntegna ina clav u in tema push privat – nagut tramess. Prender ora ed empruvar danovamain."),
    "GitHub could not do it": ("GitHub konnte es nicht ausführen", "GitHub n’a pas pu le faire", "GitHub non è riuscito a farlo", "GitHub n’ha betg pudì far quai"),
    "This name is already taken today - choose another one.": ("Dieser Name ist heute schon vergeben – einen anderen wählen.", "Ce nom est déjà pris aujourd’hui – choisis-en un autre.",
        "Questo nome è già usato oggi – scegline un altro.", "Quest num è gia occupà oz – tscherner in auter."),
    "Sent: the branch «{b}» on GitHub ({n} files) - {link}": ("Gesendet: Zweig «{b}» auf GitHub ({n} Dateien) – {link}", "Envoyé : la branche «{b}» sur GitHub ({n} fichiers) – {link}",
        "Inviato: il ramo «{b}» su GitHub ({n} file) – {link}", "Tramess: il rom «{b}» sin GitHub ({n} datotecas) – {link}"),
    "Developer copy: a new submission is on GitHub:": ("Entwickler-Kopie: eine neue Einsendung ist auf GitHub:", "Copie de développement : un nouvel envoi est sur GitHub :",
        "Copia per sviluppo: un nuovo invio è su GitHub:", "Copia da svilup: ina nova tramessa è sin GitHub:"),
}
_DK_REASONS = {"git took too long - try again later", "git is missing - in a terminal: sudo apt install git",
               "no internet or GitHub not reachable - try again with internet", "Not enough free space for the copy.", "git could not do it"}
hx_register(_HX_DK)
WEB_PAGE = WEB_PAGE.replace("/*DKDE*/{}", "/*DKDE*/" + json.dumps({_k: DE.get(_k, _k) for _k in DK_JS_KEYS}, ensure_ascii=False), 1)


_DK_REASONS_GH = {"GitHub does not accept the key (wrong or expired) - make a new one.",
                  "The key has no write access to MotionWatch (Contents: read and write, only this repository).",
                  "GitHub refused it - try another name.", "no internet or GitHub not reachable - try again with internet", "GitHub could not do it",
                  "This name is already taken today - choose another one.", DK_SECRET_WHY}


def dk_selftest():
    _k = "sk-ant-" + "api03-" + "A1b2" * 24
    assert dk_secret_hit(("x = '%s'" % _k).encode()) and dk_secret_hit(("github_pat_" + "A" * 22 + "_" + "b" * 59).encode()), "keys found"
    assert not dk_secret_hit(b'TOKEN = "github_pat_TESTGEHEIM_1234567890abcdef"\nKEY = "sk-ant-api03-TESTGEHEIM-0123456789abcdef"'), "stand-ins pass"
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
'''
zd_exec(DK_PY and "\n" * 190 + DK_PY, "639zzzzzzzt_entwickler_kopie.py")   # the first line of DK_PY = line 192: the line numbers are those of this file
