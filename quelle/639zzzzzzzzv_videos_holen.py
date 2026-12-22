#@ MoveEye – Teil 639zzzzzzzzv: «🎬 Videos von GitHub» – fertige Videos des Workflows «Video erstellen» (video.yml) aus dem Repository Videos holen und in den Rucksack «Für alle › 🎬 Videos › Gus / Robi» legen (höchstens alle 15 Min. und per Knopf), Einstellungen › System & Updates (Web + Fenster, nur Administrator). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: medien, programm
#@ Einstieg: (ab 4.89.0 Programmtext in der Zusatz-ZIP: VIDEOS_HOLEN_PY) _ra_639zzzzzzzzv_videos_holen() (ROLE_HOOKS), _639zzzzzzzzv_routes() (ROUTE_HOOKS: /api/videos (POST)), vh_repo(), vh_api_base(),
#@    vh_token()
#@ Überschreibt: App._build_section (639zzzzzzzu)
#@ Startet: –
#@ Tests: werkzeuge/rollen_gleich_test.py, werkzeuge/videos_holen_test.py, vh_selftest
#@ Entscheide: Videos von GitHub in den Rucksack holen, Ordner «Für alle › 🎬 Videos › Gus / Robi» (Besitzer 06.12.2026)
# ----------------------------------------------------------------------------
# Auftrag des Besitzers (06.12.2026, bestätigt):
#   Holen      höchstens alle VH_EVERY_S (15 Min.) und per Knopf «⬇ Jetzt holen»: über die GitHub-REST-API die erfolgreichen Läufe
#              von video.yml im Repository video_fetch_repo (Standard DonElektro/Videos), je Lauf das Artefakt video-<reihe>-<nr>
#              (ZIP mit out/*.mp4, out/bericht.md, out/claude_log.txt). Noch nicht geholte Läufe (gemerkt in DATA_DIR/videos_holen.json,
#              pro Repository) -> ZIP laden (Grenze VH_ZIP_MAX, Platz wie beim Rucksack: Gesamtgrenze, pro Datei, freier Speicher),
#              MP4 + bericht.md entpacken in den Rucksack (Für alle). Ein Lauf wird nie zweimal geholt.
#   Ordner     Entscheid des Besitzers (06.12.2026): «Für alle › 🎬 Videos › Gus» bzw. «… › Robi» (echte Unterordner, Reihe aus dem
#              Artefaktnamen, fehlende Ordner legt MoveEye an), Dateiname aus dem MP4: «Der Regenschirm.mp4» + «Der Regenschirm · Bericht.md».
#   Melden     Push «🎬 Video im Rucksack: <Name>» über den vorhandenen Weg (Notifier.info), Zeile im Protokoll.
#   Schlüssel  zuerst das eigene Feld video_gh_token (fein eingeschränkt, nur Videos, Actions + Contents: Read-only), sonst der
#              vorhandene update_token, sonst devcopy_gh_token. «🔑 Zugriff prüfen» liest das Repository und die Läufe von video.yml;
#              erst danach lässt sich der Schalter (ab Werk aus) einschalten. Gemerkt wird nur ein Fingerabdruck (SHA-256 aus
#              Repository + Schlüssel): ein anderer Schlüssel / ein anderes Repository = neu prüfen. Der Schlüssel geht nur im Kopf
#              «Authorization» an die GitHub-API, nie an die Weiterleitung zum Download (eigener Abruf ohne Schlüssel), nie an eine
#              Seite, ins Protokoll oder in eine Antwort.
#   nie        während eines Alarms (hp_quiet), auf dem Webspace (nur Hinweis), zweimal gleichzeitig, ohne Rucksack.
# Test: werkzeuge/videos_holen_test.py (nachgestellte GitHub-API mit Weiterleitung, kein Netz).
# ----------------------------------------------------------------------------
VH_DEF = {"video_fetch_on": False, "video_fetch_repo": "DonElektro/Videos", "video_gh_token": ""}
VH_SECTION = "Videos from GitHub"
VH_WORKFLOW = "video.yml"
VH_EVERY_S = 15 * 60.0
VH_ZIP_MAX = 1024 * 1024 * 1024          # one artifact at most (a video of ~40 s is a few MB)
VH_PER_PASS = 5                          # at most this many runs per pass (the rest the next time)
VH_API_S = 60
VH_DL_S = 900
VH_KEEP = 500                            # remembered run numbers per repository
VH_PATHS = ("/api/videos",)
VH_ART_RE = re.compile(r"^video-([a-z0-9]{1,20})-(\d{1,9})$")
VH_REPO_RE = re.compile(r"^[A-Za-z0-9_.-]{1,39}/[A-Za-z0-9_.-]{1,100}$")
VH = {"lock": threading.Lock(), "busy": False, "msg": "", "err": "", "fmt": {}, "auto": False}
for _k, _v in VH_DEF.items():
    CFG.setdefault(_k, _v); DEFAULTS.setdefault(_k, _v); FACTORY_CFG.setdefault(_k, _v)
USER_SETTINGS_DENY.update(VH_DEF); APPKEY_DENY_KEYS.update(VH_DEF); LOCK_DENY_KEYS.update(VH_DEF)
APPKEY_DENY_PATHS.update(VH_PATHS)
LOCK_DENY_PATHS.update(VH_PATHS)


# ---- rights and the address ------------------------------------------------------------------------------------------------------
# ROLE_HOOKS (P8e): früher Hülle um role_allows - ROLE_NEXT = nicht meine Adresse, der nächste Eintrag / Teil 040 entscheidet
def _ra_639zzzzzzzzv_videos_holen(role, path, method, d, perms=None):           # + 639zzzzzzzzv: only the administrator
    if role != "admin" and path in VH_PATHS:
        return False
    return ROLE_NEXT


ROLE_HOOKS.append(_ra_639zzzzzzzzv_videos_holen)


# ---- Programmtext in der Zusatz-ZIP (4.89.0, Besitzer 13.12.2026 23:06: «Platz in der Hauptdatei: wird es zu eng, Teile in die
# Zusatz-ZIP verschieben, ohne etwas zu entfernen.»; wie 639zzzzzzzzw / 639zzzzk): Holen, Menü, Fenster, Texte, Anleitung. Nichts davon
# gehört zu Start, Schutz, Alarm, Update oder Reparatur – ohne ZIP fehlt nur «🎬 Videos von GitHub». In der Hauptdatei bleiben die
# Einstellungen mit ihren Sperren (Schlüssel video_gh_token nie für Benutzer / App-Schlüssel / Bedienermodus) und die Rechte (ROLE_HOOKS).
VIDEOS_HOLEN_PY = r'''
# ---- where, which key ----------------------------------------------------------------------------------------------------------
def vh_api_base():
    return (os.environ.get("MW_TEST_GH_API") or "https://api.github.com").rstrip("/")


def vh_repo():
    r = str(CFG.get("video_fetch_repo") or "").strip()
    return r if VH_REPO_RE.match(r) else ""


def vh_token():
    """(key, source): own / update / devcopy / "" - the key itself never leaves this part except to the GitHub API"""
    for k, src in (("video_gh_token", "own"), ("update_token", "update"), ("devcopy_gh_token", "devcopy")):
        v = str(CFG.get(k) or "").strip()
        if v:
            return v, src
    return "", ""


def vh_fp(repo=None, tok=None):
    import hashlib
    t = vh_token()[0] if tok is None else tok
    r = vh_repo() if repo is None else repo
    return hashlib.sha256(("moveeye-videos|" + r + "|" + t).encode()).hexdigest()[:24] if (t and r) else ""


def vh_host():
    try:
        return bool(HOST.get("on"))
    except NameError:
        return False


def vh_quiet():
    try:
        return bool(hp_quiet())
    except NameError:
        return not LED.get("alarm")


def _vh_file():
    return os.path.join(DATA_DIR, "videos_holen.json")


def vh_mem():
    try:
        with open(_vh_file(), encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def vh_mem_set(**kw):
    d = vh_mem()
    for k, v in kw.items():
        if v is None:
            d.pop(k, None)
        else:
            d[k] = v
    try:
        os.makedirs(DATA_DIR, exist_ok=True)
        with open(_vh_file() + ".tmp", "w", encoding="utf-8") as f:
            json.dump(d, f)
        os.replace(_vh_file() + ".tmp", _vh_file())
    except OSError as _qe:
        log_quiet("settings.videos_state", _qe)
    return d


def vh_checked():
    """True = «Check access» was fine for exactly this repository and key"""
    fp = vh_fp()
    return bool(fp) and vh_mem().get("ok_fp") == fp


def vh_done(repo):
    d = (vh_mem().get("done") or {}).get(repo) or []
    return {int(x) for x in d if isinstance(x, int) or (isinstance(x, str) and x.isdigit())}


def vh_done_add(repo, run_id):
    m = vh_mem()
    done = m.get("done") if isinstance(m.get("done"), dict) else {}
    lst = [int(x) for x in (done.get(repo) or []) if isinstance(x, int)]
    if int(run_id) not in lst:
        lst.append(int(run_id))
    done[repo] = lst[-VH_KEEP:]
    vh_mem_set(done=done)


def vh_push(text):
    try:
        WATCH_REF["w"].notifier.info(text, title="MoveEye", topic="claude")      # 635d
        return True
    except Exception:
        return False


# ---- the GitHub API ------------------------------------------------------------------------------------------------------------
def _vh_gh(path, tok):
    """(status, json) - the key only in the header of a request to the API; errors never carry it"""
    import urllib.request as _ur, urllib.error as _ue
    rq = _ur.Request(vh_api_base() + path, headers={"Authorization": "Bearer " + tok, "Accept": "application/vnd.github+json",
                                                    "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "MoveEye"})
    try:
        with _ur.urlopen(rq, timeout=VH_API_S) as r:
            raw = r.read(4 * 1024 * 1024)
            return r.status, (json.loads(raw) if raw else {})
    except _ue.HTTPError as e:
        return e.code, {}
    except Exception:
        return 0, {}


def _vh_url_ok(u):
    from urllib.parse import urlsplit
    p = urlsplit(str(u or ""))
    if p.scheme == "https" and p.hostname:
        return True
    return bool(os.environ.get("MW_TEST_GH_API")) and p.scheme == "http" and p.hostname in ("127.0.0.1", "localhost")


def _vh_download(url, tok, dest, limit):
    """artifact ZIP -> dest. "" = fine, otherwise the English reason. The API answers with a redirect to a storage address:
    that one is fetched WITHOUT the key (urllib would pass the header on)."""
    import urllib.request as _ur, urllib.error as _ue
    if not url.startswith(vh_api_base() + "/"):
        return "GitHub could not do it"
    class _NoRedirect(_ur.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            return None                                   # the redirect is followed by hand - without the key
    op = _ur.build_opener(_NoRedirect)
    rq = _ur.Request(url, headers={"Authorization": "Bearer " + tok, "Accept": "application/vnd.github+json",
                                   "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "MoveEye"})
    resp = None
    try:
        resp = op.open(rq, timeout=VH_API_S)
    except _ue.HTTPError as e:
        if e.code in (301, 302, 303, 307, 308):
            loc = e.headers.get("Location") or ""
            if not _vh_url_ok(loc):
                return "GitHub could not do it"
            try:
                resp = _ur.urlopen(_ur.Request(loc, headers={"User-Agent": "MoveEye"}), timeout=VH_DL_S)
            except _ue.HTTPError:
                return "GitHub could not do it"
            except Exception:
                return "no internet or GitHub not reachable - try again with internet"
        elif e.code == 401:
            return "GitHub does not accept the key (wrong or expired) - make a new one."
        elif e.code in (403, 404):
            return "The key may not read Actions of {repo} - it needs «Actions: Read-only»."
        elif e.code == 410:
            return "expired"
        else:
            return "GitHub could not do it"
    except Exception:
        return "no internet or GitHub not reachable - try again with internet"
    n = 0
    try:
        with resp, open(dest, "wb") as f:
            while True:
                b = resp.read(256 * 1024)
                if not b:
                    break
                n += len(b)
                if n > limit:
                    return "The video is too big (at most {n})."
                f.write(b)
    except Exception:
        return "The download was cut off - MoveEye tries again later."
    return ""


def vh_why(code):
    if code == 401:
        return "GitHub does not accept the key (wrong or expired) - make a new one."
    if code in (403, 404):
        return "The key cannot see the repository {repo} - it needs access to this repository (Contents: Read-only)."
    if code == 0:
        return "no internet or GitHub not reachable - try again with internet"
    return "GitHub could not do it"


def vh_check():
    """«🔑 Check access»: (ok, English message)"""
    if vh_host():
        return False, "On the web space MoveEye fetches no videos - only on the Raspberry Pi or a computer."
    repo = vh_repo()
    if not repo:
        return False, "Repository: enter it as owner/name, e.g. DonElektro/Videos"
    tok, _src = vh_token()
    if not tok:
        return False, "No GitHub key yet - save a read-only key below (4 steps)."
    c, _j = _vh_gh("/repos/" + repo, tok)
    if c != 200:
        log_event("sys", "Videos from GitHub: access check %s: HTTP %d" % (repo, c))
        vh_mem_set(ok_fp=None, ck_t=time.time())
        return False, vh_why(c)
    c, j = _vh_gh("/repos/%s/actions/workflows/%s/runs?per_page=1" % (repo, VH_WORKFLOW), tok)
    if c != 200 or not isinstance(j, dict) or "workflow_runs" not in j:
        log_event("sys", "Videos from GitHub: access check %s: Actions HTTP %d" % (repo, c))
        vh_mem_set(ok_fp=None, ck_t=time.time())
        if c == 404:
            return False, "The workflow video.yml was not found in {repo} - or the key may not read Actions («Actions: Read-only»)."
        return False, ("The key may not read Actions of {repo} - it needs «Actions: Read-only»." if c == 403 else vh_why(c))
    vh_mem_set(ok_fp=vh_fp(repo, tok), ck_t=time.time())
    log_event("sys", "Videos from GitHub: access check %s ok" % repo)
    return True, "Access checked: the key can read the runs and artifacts of {repo}."


# ---- fetching ------------------------------------------------------------------------------------------------------------------
_VH_ADMIN = {"key": "admin", "name": "Admin", "admin": True, "is_admin": True}


VH_ROOT = "🎬 Videos"


def vh_folder(reihe):
    """«🎬 Videos › Gus» (separator of the file manager, 639zzzzzzzt)"""
    sep = globals().get("DM_SEP", " › ")
    return VH_ROOT + sep + reihe


def _vh_mkdirs(root, folder):
    """the folder and its parents exist in «Für alle» (made by MoveEye); "" or the English reason"""
    sep = globals().get("DM_SEP", " › ")
    parts = folder.split(sep)
    with TZ["lock"]:
        changed = False
        for k in range(1, len(parts) + 1):
            n = sep.join(parts[:k])
            if not any(x["name"] == n for x in TZ["folders"]):
                if len(TZ["folders"]) >= TZ_MAX_FOLDERS:
                    return "Too many folders in the digital backpack."
                TZ["folders"].append({"name": n, "by": "admin", "by_name": "🎬 GitHub", "t": int(time.time())})
                changed = True
        if changed:
            TZ["folders"].sort(key=lambda x: x["name"].lower())
            _tz_folders_save(root)
    if changed:
        log_event("web", "Digital backpack: folder «%s» created (videos from GitHub)" % folder)
    return ""


def _vh_store(root, name, src, size, folder):
    """one file of the ZIP -> a new file in «Für alle › folder» of the administrator (name made free); the meta dict"""
    with TZ["lock"]:
        n = _tz_unique(name, "all", folder, "admin")
        fid = secrets.token_hex(8)
        while fid in TZ["files"]:
            fid = secrets.token_hex(8)
    p = os.path.join(root, "f", fid + ".bin")
    n_ = 0
    with open(p + ".tmp", "wb") as f:
        while True:
            b = src.read(256 * 1024)
            if not b:
                break
            n_ += len(b)
            if n_ > size:                                   # more than the ZIP said: never (zip bomb)
                raise ValueError("size")
            f.write(b)
    os.replace(p + ".tmp", p)
    kind = tausch_type(n)[1]
    m = {"id": fid, "name": n, "area": "all", "folder": folder, "owner": "admin", "owner_name": "🎬 GitHub", "size": n_,
         "t": int(time.time()), "kind": kind, "thumb": None if kind in ("image", "video", "pdf") else False, "src": "videos"}
    _tz_write_json(os.path.join(root, "f", fid + ".json"), m)
    with TZ["lock"]:
        TZ["files"][fid] = m
    if m["thumb"] is None:
        try:
            tausch_thumb_queue(fid)
        except Exception:
            pass
    return m


def _vh_one(repo, tok, run, art, root):
    """(status, info): "ok" {names}, "skip" (nothing to fetch in this run, never again), "later" English reason (try again)"""
    import zipfile
    mm = VH_ART_RE.match(str(art.get("name") or ""))
    reihe = mm.group(1).capitalize()
    size = int(art.get("size_in_bytes") or 0)
    lim = tausch_limits()
    if size > VH_ZIP_MAX:
        return "skip", {"why": "too big"}
    if tausch_disk_free(root) - 2 * size < lim["min_free"]:
        return "later", {"why": "Not enough free space for the video ({need}) - delete old files in the backpack.", "need": tausch_fmt(size)}
    e = _tz_extra_room(size, "admin", "en")
    if e:
        return "later", {"why": "Not enough free space for the video ({need}) - delete old files in the backpack.", "need": tausch_fmt(size)}
    tmp = os.path.join(root, "up", "vh_%s.zip" % secrets.token_hex(8))
    try:
        why = _vh_download(str(art.get("archive_download_url") or ""), tok, tmp, min(VH_ZIP_MAX, max(size, 1) + 1024 * 1024))
        if why == "expired":
            return "skip", {"why": "expired"}
        if why:
            return "later", {"why": why, "n": tausch_fmt(VH_ZIP_MAX)}
        try:
            zf = zipfile.ZipFile(tmp)
        except (zipfile.BadZipFile, OSError):
            return "skip", {"why": "no zip"}
        with zf:
            infos = [i for i in zf.infolist() if not i.is_dir()]
            vids = [i for i in infos if i.filename.lower().endswith(".mp4") and "/." not in "/" + i.filename]
            rep = next((i for i in infos if os.path.basename(i.filename).lower() == "bericht.md"), None)
            if not vids:
                return "skip", {"why": "no mp4"}
            take = vids[:4] + ([rep] if rep is not None else [])
            if any(i.file_size > lim["file"] for i in take):
                return "later", {"why": "The video is too big (at most {n}).", "n": tausch_fmt(lim["file"])}
            total = sum(i.file_size for i in take)
            e = _tz_extra_room(total, "admin", "en")
            if e:
                return "later", {"why": "Not enough free space for the video ({need}) - delete old files in the backpack.", "need": tausch_fmt(total)}
            folder = vh_folder(reihe)
            e = _vh_mkdirs(root, folder)
            if e:
                return "later", {"why": e}
            names, made = [], []
            first = ""
            try:
                for i in take:
                    base = os.path.basename(i.filename.replace("\\", "/"))
                    if i is rep:
                        stem = os.path.splitext(first or base)[0]
                        want = "%s · Bericht.md" % stem
                    else:
                        first = first or base
                        want = base
                    n, _w = tausch_clean_name(want)
                    if n is None or tausch_blocked(n):
                        continue
                    with zf.open(i) as src:
                        head = src.read(16)
                    if tausch_magic_exec(head):
                        continue
                    with zf.open(i) as src:
                        m = _vh_store(root, n, src, i.file_size, folder)
                    made.append(m)
                    if i is not rep:
                        names.append(os.path.splitext(base)[0])
            except (OSError, ValueError, zipfile.BadZipFile, RuntimeError) as ex:
                for m in made:                                  # never half: what came in goes again
                    with TZ["lock"]:
                        TZ["files"].pop(m["id"], None)
                    for ext in (".bin", ".json"):
                        try:
                            os.remove(os.path.join(root, "f", m["id"] + ext))
                        except OSError:
                            pass
                return "later", {"why": "The storage cannot be written to (%s)." % ex.__class__.__name__}
            if not names:
                return "skip", {"why": "no mp4"}
            return "ok", {"names": names, "files": [m["name"] for m in made], "reihe": reihe, "folder": folder}
    finally:
        try:
            os.remove(tmp)
        except OSError:
            pass


def vh_can_fetch():
    """"" = fetching is possible now, otherwise the English reason"""
    if vh_host():
        return "On the web space MoveEye fetches no videos - only on the Raspberry Pi or a computer."
    if not CFG.get("tausch_on", True):
        return "The digital backpack is switched off."
    if not vh_repo():
        return "Repository: enter it as owner/name, e.g. DonElektro/Videos"
    if not vh_token()[0]:
        return "No GitHub key yet - save a read-only key below (4 steps)."
    if not vh_checked():
        return "Check the access first («Check access»)."
    if not vh_quiet():
        return "Not during an alarm - MoveEye fetches the video later."
    return ""


def _vh_done_msg(msg="", err="", **fmt):
    VH.update(busy=False, msg=msg, err=err, fmt=fmt)


def _vh_work(manual):
    repo = vh_repo()
    tok = vh_token()[0]
    n_new, last_why, last_fmt = 0, "", {}
    try:
        root = _tz_load()
        if root is None:
            raise RuntimeError("The digital backpack is not available (storage missing).")
        c, j = _vh_gh("/repos/%s/actions/workflows/%s/runs?status=success&per_page=30" % (repo, VH_WORKFLOW), tok)
        if c != 200 or not isinstance(j, dict):
            if c in (401, 403, 404):
                vh_mem_set(ok_fp=None)                          # the key does not fit any more: check again, auto stops
            raise RuntimeError(vh_why(c) if c != 404 else "The workflow video.yml was not found in {repo} - or the key may not read Actions («Actions: Read-only»).")
        done = vh_done(repo)
        runs = [r for r in (j.get("workflow_runs") or []) if isinstance(r, dict) and isinstance(r.get("id"), int)
                and r.get("conclusion") == "success" and r["id"] not in done]
        runs.sort(key=lambda r: (int(r.get("run_number") or 0), r["id"]))
        for run in runs[:VH_PER_PASS]:
            if not vh_quiet():
                last_why = "Not during an alarm - MoveEye fetches the video later."
                break
            c, a = _vh_gh("/repos/%s/actions/runs/%d/artifacts?per_page=20" % (repo, run["id"]), tok)
            if c != 200 or not isinstance(a, dict):
                last_why = vh_why(c)
                break
            arts = [x for x in (a.get("artifacts") or []) if isinstance(x, dict) and VH_ART_RE.match(str(x.get("name") or ""))]
            live = [x for x in arts if not x.get("expired")]
            if not live:
                vh_done_add(repo, run["id"])                    # nothing (any more) to fetch in this run
                continue
            st, info = "ok", {}
            names_all = []
            for art in live[:2]:
                st, info = _vh_one(repo, tok, run, art, root)
                if st == "later":
                    break
                if st == "ok":
                    names_all += info["names"]
                    log_event("sys", "Videos from GitHub: %s (run %s) -> backpack «Für alle › %s»: %s"
                              % (art.get("name"), run.get("run_number"), info["folder"], ", ".join(info["files"])))
            if st == "later":
                last_why = info.pop("why", "GitHub could not do it"); last_fmt = info
                break
            vh_done_add(repo, run["id"])
            for nm in names_all:
                n_new += 1
                vh_push(tr("🎬 Video in the backpack:", cur_lang()) + " " + nm)
        vh_mem_set(last_t=time.time(), n=int(vh_mem().get("n") or 0) + n_new)
    except Exception as e:
        why = str(e) if isinstance(e, RuntimeError) else "GitHub could not do it"
        if not isinstance(e, RuntimeError):
            log_event("sys", "Videos from GitHub: %s" % e.__class__.__name__)
        last_why = why
    if last_why:
        if vh_mem().get("last_err") != last_why:
            log_event("sys", "Videos from GitHub: not fetched: " + last_why.replace("{repo}", repo).split(" - ")[0])
        vh_mem_set(last_err=last_why, last_t=time.time())
        _vh_done_msg(err=last_why, repo=repo, **{k: v for k, v in last_fmt.items() if k in ("need", "n")})
    else:
        vh_mem_set(last_err=None)
        _vh_done_msg(msg=("{n} new videos in the backpack." if n_new else "Nothing new."), n=n_new, repo=repo)
    return n_new


def vh_fetch(manual=False, wait=False):
    """(started, English reason when not)"""
    why = vh_can_fetch()
    if why:
        return False, why
    with VH["lock"]:
        if VH["busy"]:
            return False, "Already fetching …"
        VH.update(busy=True, msg="", err="", fmt={})
    if wait:
        _vh_work(manual)
    else:
        threading.Thread(target=_vh_work, args=(manual,), daemon=True, name="videos-fetch").start()
    return True, ""


def vh_due(now=None):
    now = time.time() if now is None else now
    if not CFG.get("video_fetch_on") or VH["busy"]:
        return False
    if (STATE.get("net") or {}).get("online") is False:
        return False
    return now - float(vh_mem().get("last_t") or 0) >= VH_EVERY_S and not vh_can_fetch()


def _vh_auto_worker():
    try:
        time.sleep(float(os.environ.get("MW_TEST_VH_START") or 90))
    except ValueError:
        time.sleep(90)
    while True:
        try:
            if vh_due():
                vh_fetch(wait=True)
        except Exception as e:
            log_event("sys", "Videos from GitHub: automatic fetch: " + e.__class__.__name__)
        time.sleep(60)


# ---- one state for the web page and the window ------------------------------------------------------------------------------
def _vh_t(key, L, fmt=None):
    s = tr(key, L)
    try:
        return s.format(**(fmt or {}))
    except (KeyError, IndexError, ValueError):
        return s


def _vh_when(t):
    return time.strftime("%d.%m. %H:%M", time.localtime(float(t))) if t else "–"


def vh_state(lang=None):
    L = norm_lang(lang) if lang else cur_lang()
    repo = vh_repo()
    tok, src = vh_token()
    mem = vh_mem()
    ok_ = vh_checked()
    fmt = dict(VH.get("fmt") or {}, repo=repo or "?")
    lines = []
    if vh_host():
        lines.append(tr("On the web space MoveEye fetches no videos - only on the Raspberry Pi or a computer.", L))
    else:
        lines.append(_vh_t("Access checked: the key can read the runs and artifacts of {repo}.", L, fmt) if ok_
                     else tr("Access not checked yet - «Check access» first.", L))
        lines.append(_vh_t("Last fetch: {t}", L, {"t": _vh_when(mem.get("last_t"))}) + " · " + _vh_t("Fetched so far: {n} videos", L, {"n": int(mem.get("n") or 0)}))
        if mem.get("last_err") and not VH["busy"] and not VH["err"]:
            lines.append("⚠ " + _vh_t(mem["last_err"], L, fmt))
    key_t = {"own": "own key", "update": "the key of the updates", "devcopy": "the key of the developer copy"}.get(src, "none")
    return {
        "ok": True, "host": vh_host(), "repo": str(CFG.get("video_fetch_repo") or ""), "on": bool(CFG.get("video_fetch_on")),
        "checked": ok_, "key": bool(tok), "key_src": src, "own_key": bool(str(CFG.get("video_gh_token") or "").strip()),
        "busy": bool(VH["busy"]), "lines": lines,
        "msg": _vh_t(VH["msg"], L, fmt) if VH["msg"] else "", "err": _vh_t(VH["err"], L, fmt) if VH["err"] else "",
        "key_text": tr("GitHub key", L) + ": " + tr(key_t, L),
        "t": {k: tr(v, L) for k, v in (("title", VH_SECTION), ("note", VH_NOTE), ("repo", "Repository"), ("save", "Save"),
                                       ("own", "Own key (optional, fine-grained, read only)"), ("key_save", "Save key"),
                                       ("key_del", "Delete key"), ("check", "🔑 Check access"), ("fetch", "⬇ Fetch now"),
                                       ("auto", "Fetch automatically (every 15 min)"), ("busy", "fetching videos …"),
                                       ("guide_t", "A read-only key only for Videos:"), ("guide", VH_GUIDE))},
    }


VH_NOTE = ("Fetches finished videos of the workflow «Video erstellen» (video.yml) from GitHub into the backpack «For everyone › 🎬 Videos › "
           "Gus / Robi» - at most every 15 minutes or with «Fetch now», never during an alarm. Each run only once.")
VH_GUIDE = ("1. github.com → Settings → Developer settings → Fine-grained tokens → Generate new token. 2. Repository access: «Only select "
            "repositories» → only Videos. 3. Permissions: «Actions: Read-only» and «Contents: Read-only». 4. Generate, copy, save it here "
            "and «Check access».")


def vh_set_repo(raw):
    r = str(raw or "").strip().strip("/")
    if r.startswith("https://github.com/"):
        r = r[len("https://github.com/"):].strip("/")
    if not VH_REPO_RE.match(r) or ".." in r:
        return False, "Repository: enter it as owner/name, e.g. DonElektro/Videos"
    CFG["video_fetch_repo"] = r
    if not vh_checked():
        CFG["video_fetch_on"] = False
    try:
        save_settings()
    except Exception as _qe:
        log_quiet("settings.videos_a", _qe)
    log_event("sys", "Videos from GitHub: repository set to " + r)
    return True, ""


def vh_token_set(tok):
    tok = str(tok or "").strip()
    if tok and (len(tok) > 300 or not re.fullmatch(r"[A-Za-z0-9_\-]+", tok)):
        return False, "That does not look like a GitHub key."
    CFG["video_gh_token"] = tok
    if not vh_checked():
        CFG["video_fetch_on"] = False
    try:
        save_settings()
    except Exception as _qe:
        log_quiet("settings.videos_b", _qe)
    log_event("sys", "Videos from GitHub: own GitHub key " + ("saved" if tok else "deleted"))
    return True, "Key saved - now «Check access»." if tok else "Key deleted."


def vh_switch(on):
    if on and not vh_checked():
        return False, "Check the access first («Check access»)."
    if on and vh_host():
        return False, "On the web space MoveEye fetches no videos - only on the Raspberry Pi or a computer."
    CFG["video_fetch_on"] = bool(on)
    try:
        save_settings()
    except Exception as _qe:
        log_quiet("settings.videos_c", _qe)
    log_event("sys", "Videos from GitHub: automatic fetching " + ("on" if on else "off"))
    return True, ""


def vh_api(d, lang=None):
    """POST /api/videos and the window: action repo / token / check / on / fetch"""
    d = d or {}
    a = str(d.get("action") or "")
    msg = ""
    if a == "repo":
        ok_, why = vh_set_repo(d.get("repo"))
    elif a == "token":
        ok_, why = vh_token_set(d.get("token"))
        if ok_:
            msg, why = why, ""
    elif a == "check":
        ok_, why = vh_check()
        if ok_:
            msg, why = why, ""
        VH.update(msg="", err="", fmt={})
    elif a == "on":
        ok_, why = vh_switch(bool(d.get("on")))
    elif a == "fetch":
        ok_, why = vh_fetch(manual=True)
        if ok_:
            log_event("sys", "Videos from GitHub: «Fetch now» by the administrator")
    else:
        ok_, why = False, "?"
    st = vh_state(lang)
    L = norm_lang(lang) if lang else cur_lang()
    fmt = {"repo": vh_repo() or "?"}
    if msg:
        st["msg"] = _vh_t(msg, L, fmt)
    if not ok_:
        st.update(ok=False, error=_vh_t(why, L, fmt))
    return st




def _639zzzzzzzzv_routes(app, reply, body):                    # + 639zzzzzzzzv: /api/videos (GET state, POST actions)
    from flask import request, g

    @app.route("/api/videos", methods=["GET", "POST"])
    def api_videos():
        d = body() if request.method == "POST" else {}
        L = norm_lang(request.args.get("lang") or d.get("lang") or CFG.get("lang"))
        if getattr(g, "role", "admin") != "admin" or getattr(g, "appkey", None) or CFG.get("lock_on"):
            return reply({"ok": False, "error": tr("Only for the administrator", L)}, 403)
        if request.method == "POST":
            st = vh_api(d, L)
            return reply(st, 200 if st.get("ok") else 400)
        return reply(vh_state(L))

    if not VH["auto"] and not vh_host():
        VH["auto"] = True
        threading.Thread(target=_vh_auto_worker, daemon=True, name="videos-auto").start()


ROUTE_HOOKS.append(_639zzzzzzzzv_routes)                  # Phase 2 (P8a): the web routes of this part, in part order (550)


# ---- the menu: Einstellungen › System & Updates › Videos von GitHub (web and window) ---------------------------------------------------------
SECTIONS.append(VH_SECTION)
SECTIONS_OWN_CONTENT.add(VH_SECTION)
MENU_TITLES.setdefault(VH_SECTION, VH_SECTION)
TK_SUB_ICONS[VH_SECTION] = "🎬"
SIMPLE_SECTIONS.add(VH_SECTION)
_VH_ROW = ("d:videos", ("Fertige Videos in den Rucksack", "Vidéos terminées dans le sac à dos", "Video finiti nello zaino", "Videos finids en il satgados"),
           "Finished videos into the backpack")
try:                                                     # 639zzzg «Mehr-Stil»: the row after «Entwickler-Kopie»
    _DX_MS.setdefault(_VH_ROW[0], _VH_ROW[1]); _DX_EN.setdefault(_VH_ROW[0], _VH_ROW[2])
    DE.setdefault(_VH_ROW[0], _VH_ROW[1][0])
    for _i, _L in enumerate(("fr", "it", "rm")):
        TRX[_L].setdefault(_VH_ROW[0], _VH_ROW[1][_i + 1])
    for _grp, _items in (MS_PAGES or {}).get("settings", []):
        _ix = [n for n, it in enumerate(_items) if it and it[0] in ("sec:Developer copy", "sec:Device & help")]
        if _ix and not any(it and it[0] == "sec:" + VH_SECTION for it in _items):
            _items.insert(_ix[-1] + 1, ["sec:" + VH_SECTION, _VH_ROW[0], ""])
except NameError:
    pass
for _g in TK_GROUPS:
    if _g[0] == "sys" and VH_SECTION not in _g[2]:
        _g[2].insert(_g[2].index("Developer copy") + 1 if "Developer copy" in _g[2] else len(_g[2]), VH_SECTION)

VH_JS = r"""
<script>
(function () {
  try { const D = /*VHDE*/{}; if (typeof I18N !== "undefined" && I18N.de) for (const k in D) if (!(k in I18N.de)) I18N.de[k] = D[k]; } catch (e) {}
  const L = () => (typeof LANG !== "undefined" ? LANG : "en");
  const E = (tag, cls, text) => { const x = document.createElement(tag); if (cls) x.className = cls; if (text != null) x.textContent = text; return x; };
  let BOX = null, TM = null;
  const P = d => fetch("/api/videos", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(Object.assign({lang: L()}, d))}).then(r => r.json());
  function show(j) {
    if (!BOX || !j) return;
    const tt = j.t || {}, q = s => BOX.querySelector(s);
    q(".vh-note").textContent = tt.note || "";
    q(".vh-lbl").textContent = tt.repo || "Repository";
    const inp = q(".vh-repo"); if (document.activeElement !== inp && j.repo != null) inp.value = j.repo;
    q(".vh-save").textContent = tt.save || "Save";
    q(".vh-lines").textContent = (j.lines || []).join("\n");
    q(".vh-keylbl").textContent = j.key_text || "";
    q(".vh-ownlbl").textContent = tt.own || "";
    q(".vh-keysave").textContent = tt.key_save || "Save"; q(".vh-keydel").textContent = tt.key_del || "Delete"; q(".vh-keydel").hidden = !j.own_key;
    q(".vh-check").textContent = tt.check || "Check"; q(".vh-fetch").textContent = tt.fetch || "Fetch";
    q(".vh-check").disabled = !!j.busy || j.host; q(".vh-fetch").disabled = !!j.busy || !j.checked || j.host;
    const cb = q(".vh-on"); cb.checked = !!j.on; cb.disabled = (!j.checked && !j.on) || j.host;
    q(".vh-autolbl").textContent = tt.auto || "";
    q(".vh-guide-t").textContent = tt.guide_t || ""; q(".vh-guide").textContent = tt.guide || "";
    q(".vh-guidebox").hidden = !!j.checked;
    q(".vh-ctl").hidden = !!j.host;
    const st = q(".vh-st"), e = j.error || j.err;
    st.textContent = j.busy ? "⏳ " + (tt.busy || "…") : e ? "⚠ " + e : j.msg ? "✓ " + j.msg : "";
    st.className = "vh-st " + (e && !j.busy ? "err" : "mut");
    if (j.busy) wake(1500);
  }
  const load = () => fetch("/api/videos?lang=" + L(), {cache: "no-store"}).then(r => r.json()).then(show).catch(() => {});
  function wake(ms) { clearTimeout(TM); TM = setTimeout(() => { if (BOX && BOX.offsetParent !== null && !document.hidden) load(); else wake(5000); }, ms); }
  async function act(d) { try { show(await P(d)); } catch (e) {} wake(1200); }
  window.vhPanel = function (d) {
    if (d.querySelector("#vhpanel")) return;
    BOX = E("div", "auxbox"); BOX.id = "vhpanel";
    const css = E("style");
    css.textContent = "#vhpanel .vh-lines,#vhpanel .vh-st{white-space:pre-wrap;overflow-wrap:anywhere;margin:6px 0}#vhpanel .btns{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px}" +
      "#vhpanel .btns button{flex:1 1 140px}#vhpanel .vh-row{display:flex;gap:6px;margin-top:4px}#vhpanel .vh-row input{flex:1;min-width:0}" +
      "#vhpanel .vh-chk{display:flex;gap:8px;align-items:center;margin-top:10px}#vhpanel .vh-guidebox{border:1px solid var(--line);border-radius:10px;padding:8px 10px;margin-top:10px;overflow-wrap:anywhere}";
    BOX.appendChild(css);
    BOX.appendChild(E("div", "mut vh-note"));
    BOX.appendChild(E("div", "vh-lines"));
    const ctl = E("div", "vh-ctl");
    const lb = E("div", "mut vh-lbl"); lb.style.marginTop = "6px"; ctl.appendChild(lb);
    const r1 = E("div", "vh-row"), ri = E("input", "vh-repo"); ri.type = "text"; ri.autocomplete = "off"; ri.spellcheck = false; ri.placeholder = "DonElektro/Videos";
    const rs = E("button", "sec vh-save"); rs.type = "button"; rs.onclick = () => act({action: "repo", repo: ri.value});
    r1.append(ri, rs); ctl.appendChild(r1);
    const kl = E("div", "mut vh-keylbl"); kl.style.marginTop = "8px"; ctl.appendChild(kl);
    ctl.appendChild(E("div", "mut vh-ownlbl"));
    const r2 = E("div", "vh-row"), ki = E("input", "vh-key"); ki.type = "password"; ki.autocomplete = "off"; ki.placeholder = "github_pat_…";
    const ks = E("button", "sec vh-keysave"), kd = E("button", "sec vh-keydel"); ks.type = kd.type = "button";
    ks.onclick = () => { const v = ki.value; ki.value = ""; act({action: "token", token: v}); };
    kd.onclick = () => act({action: "token", token: ""});
    r2.append(ki, ks, kd); ctl.appendChild(r2);
    const bb = E("div", "btns"), bc = E("button", "vh-check"), bf = E("button", "vh-fetch"); bc.type = bf.type = "button"; bc.className = "sec vh-check";
    bc.onclick = () => act({action: "check"}); bf.onclick = () => act({action: "fetch"});
    bb.append(bc, bf); ctl.appendChild(bb);
    const lc = E("label", "vh-chk"), cb = E("input", "vh-on"); cb.type = "checkbox"; cb.onchange = () => act({action: "on", on: cb.checked});
    lc.append(cb, E("span", "vh-autolbl")); ctl.appendChild(lc);
    BOX.appendChild(ctl);
    BOX.appendChild(E("div", "vh-st mut"));
    const gb = E("div", "vh-guidebox mut"); gb.append(E("b", "vh-guide-t"), E("div", "vh-guide")); BOX.appendChild(gb);
    d.appendChild(BOX); load();
  };
})();
</script>
"""
VH_JS_KEYS = ["Videos from GitHub"]
_VH_GRP_AFTER = '{sec: "Developer copy", title: "Developer copy", ic: "⎇"}, '
if '{sec: "Videos from GitHub"' not in WEB_PAGE:
    _vh_anchor = _VH_GRP_AFTER if _VH_GRP_AFTER in WEB_PAGE else '{sec: "Device & help", title: "Device & help", ic: "🧭"}, '
    WEB_PAGE = WEB_PAGE.replace(_vh_anchor, _vh_anchor + '{sec: "Videos from GitHub", title: "Videos from GitHub", ic: "🎬"}, ', 1)
_VH_SEC = 'if (sec.id === "Developer") devExtras(d);'
if _VH_SEC in WEB_PAGE and "window.vhPanel) vhPanel(d)" not in WEB_PAGE:
    WEB_PAGE = WEB_PAGE.replace(_VH_SEC, _VH_SEC + '\n    if (sec.id === "Videos from GitHub" && window.vhPanel) vhPanel(d);   // 639zzzzzzzzv', 1)
WEB_PAGE = WEB_PAGE.replace("</body>", VH_JS + "</body>", 1)


# ---- window (Tkinter): the same in Einstellungen → System & Updates → Videos von GitHub -----------------------------------------------------
_vh_tk_build_section_base = App._build_section


def _vh_tk_build_section(self, sec, sbody, settings_parent=None):
    _vh_tk_build_section_base(self, sec, sbody, settings_parent)
    if sec != VH_SECTION:
        return
    try:
        _vh_tk_panel(self, sbody)
    except Exception as e:
        log_event("sys", f"Window: videos section: {e}"[:160])


def _vh_tk_panel(app, sbody):
    s0 = vh_state()
    t = s0["t"]
    ttk.Label(sbody, text=t["note"], style="Mut.TLabel", wraplength=330, justify="left").pack(anchor="w")
    lines = ttk.Label(sbody, text="", wraplength=330, justify="left"); lines.pack(anchor="w", pady=(4, 0))
    ctl = ttk.Frame(sbody); ctl.pack(fill="x")
    ttk.Label(ctl, text=t["repo"], style="Mut.TLabel").pack(anchor="w", pady=(6, 0))
    row = ttk.Frame(ctl); row.pack(fill="x")
    var = tk.StringVar(value=s0["repo"])
    ttk.Entry(row, textvariable=var).pack(side="left", fill="x", expand=True, padx=(0, 4))
    out = ttk.Label(sbody, text="", style="Mut.TLabel", wraplength=330, justify="left")

    def act(a, **kw):
        j = vh_api(dict(kw, action=a))
        paint(j)
        app.root.after(1200, tick)

    ttk.Button(row, text=t["save"], command=lambda: act("repo", repo=var.get())).pack(side="left")
    keylbl = ttk.Label(ctl, text="", style="Mut.TLabel"); keylbl.pack(anchor="w", pady=(8, 0))
    ttk.Label(ctl, text=t["own"], style="Mut.TLabel", wraplength=330, justify="left").pack(anchor="w")
    kf = ttk.Frame(ctl); kf.pack(fill="x")
    kvar = tk.StringVar(value="")
    ttk.Entry(kf, textvariable=kvar, show="•").pack(side="left", fill="x", expand=True, padx=(0, 4))

    def _ksave():
        v = kvar.get(); kvar.set(""); act("token", token=v)
    ttk.Button(kf, text=t["key_save"], command=_ksave).pack(side="left", padx=(0, 4))
    ttk.Button(kf, text=t["key_del"], command=lambda: act("token", token="")).pack(side="left")
    bf = ttk.Frame(ctl); bf.pack(fill="x", pady=(6, 0))
    W = {"check": ttk.Button(bf, text=t["check"], command=lambda: act("check")),
         "fetch": ttk.Button(bf, text=t["fetch"], command=lambda: act("fetch"))}
    W["check"].pack(side="left", expand=True, fill="x", padx=(0, 4)); W["fetch"].pack(side="left", expand=True, fill="x")
    onv = tk.BooleanVar(value=s0["on"])
    W["on"] = ttk.Checkbutton(ctl, text=t["auto"], variable=onv, command=lambda: act("on", on=onv.get()))
    W["on"].pack(anchor="w", pady=(6, 0))
    out.pack(anchor="w", pady=(4, 0))
    guide = ttk.Label(sbody, text=t["guide_t"] + "\n" + t["guide"], style="Mut.TLabel", wraplength=330, justify="left")

    def paint(j):
        lines.config(text="\n".join(j["lines"]))
        e = j.get("error") or j.get("err")
        out.config(text=("⏳ " + j["t"]["busy"]) if j["busy"] else ("⚠ " + e) if e else ("✓ " + j["msg"]) if j["msg"] else "")
        keylbl.config(text=j["key_text"])
        onv.set(bool(j["on"]))
        W["on"].state(["disabled"] if ((not j["checked"] and not j["on"]) or j["host"]) else ["!disabled"])
        W["fetch"].state(["disabled"] if (j["busy"] or not j["checked"] or j["host"]) else ["!disabled"])
        W["check"].state(["disabled"] if (j["busy"] or j["host"]) else ["!disabled"])
        if j["host"]:
            ctl.pack_forget()
        if j["checked"]:
            guide.pack_forget()
        else:
            guide.pack(anchor="w", pady=(8, 0))
        try:
            app._status(VH_SECTION, "\n".join(j["lines"][:1]))
        except Exception:
            pass

    def tick():
        try:
            if not lines.winfo_exists():
                return
            j = vh_state()
            paint(j)
            app.root.after(1500 if j["busy"] else 60000, tick)
        except Exception:
            pass
    paint(s0)
    app.root.after(300, tick)


# wraps: App._build_section
App._build_section = _vh_tk_build_section


# ---- the manual: one paragraph at the end of «System & network» ------------------------------------------------------------------
HELP_VH = {
    "de": '<p id="vh-help"><b>🎬 Videos von GitHub (Einstellungen → System & Updates → Videos von GitHub, nur Administrator):</b> MoveEye holt fertige Videos des Workflows «Video erstellen» (<code>video.yml</code>) aus deinem GitHub-Repository (Standard <code>DonElektro/Videos</code>) in den Rucksack unter «Für alle › 🎬 Videos › Gus» bzw. «› Robi» (fehlende Ordner legt MoveEye an) – höchstens alle 15 Minuten (Schalter «Automatisch holen», ab Werk aus) oder mit «⬇ Jetzt holen», nie während eines Alarms, jeden Lauf nur einmal. Aus dem Artefakt <code>video-gus-12</code> werden <code>&lt;Name&gt;.mp4</code> und <code>&lt;Name&gt; · Bericht.md</code> im Ordner «🎬 Videos › Gus»; alle mit dem Recht «ansehen» sehen sie. Dazu ein Push «🎬 Video im Rucksack: …». Vorher prüft MoveEye den Platz wie beim Hochladen. Schlüssel: MoveEye nimmt das eigene Feld, sonst den GitHub-Schlüssel der Updates oder der Entwickler-Kopie; «🔑 Zugriff prüfen» zeigt, ob er die Läufe lesen darf – erst dann lässt sich «Automatisch holen» einschalten. Eigener Lese-Schlüssel: 1. github.com → Settings → Developer settings → Fine-grained tokens → Generate new token, 2. «Only select repositories» → nur Videos, 3. Permissions «Actions: Read-only» und «Contents: Read-only», 4. erzeugen, kopieren, hier speichern und «Zugriff prüfen». Auf dem Webspace holt MoveEye keine Videos.</p>',
    "en": '<p id="vh-help"><b>🎬 Videos from GitHub (Settings → System & updates → Videos from GitHub, administrator only):</b> MoveEye fetches finished videos of the workflow «Video erstellen» (<code>video.yml</code>) from your GitHub repository (by default <code>DonElektro/Videos</code>) into the backpack under «For everyone › 🎬 Videos › Gus» or «› Robi» (MoveEye creates missing folders) – at most every 15 minutes (switch «Fetch automatically», off by default) or with «⬇ Fetch now», never during an alarm, every run only once. The artifact <code>video-gus-12</code> becomes <code>&lt;name&gt;.mp4</code> and <code>&lt;name&gt; · Bericht.md</code> in the folder «🎬 Videos › Gus»; everyone with the right «view» sees them. Plus a push «🎬 Video in the backpack: …». Before that MoveEye checks the space like for an upload. Key: MoveEye takes the own field, otherwise the GitHub key of the updates or of the developer copy; «🔑 Check access» shows whether it may read the runs – only then «Fetch automatically» can be switched on. Own read-only key: 1. github.com → Settings → Developer settings → Fine-grained tokens → Generate new token, 2. «Only select repositories» → only Videos, 3. Permissions «Actions: Read-only» and «Contents: Read-only», 4. generate, copy, save it here and «Check access». On the web space MoveEye fetches no videos.</p>',
    "fr": '<p id="vh-help"><b>🎬 Vidéos depuis GitHub (Réglages → Système et mises à jour → Vidéos depuis GitHub, administrateur seulement) :</b> MoveEye récupère les vidéos terminées du workflow «Video erstellen» (<code>video.yml</code>) depuis ton dépôt GitHub (par défaut <code>DonElektro/Videos</code>) dans le sac à dos sous «Pour tous › 🎬 Videos › Gus» ou «› Robi» (MoveEye crée les dossiers manquants) – au plus toutes les 15 minutes (interrupteur «Récupérer automatiquement», désactivé par défaut) ou avec «⬇ Récupérer maintenant», jamais pendant une alarme, chaque exécution une seule fois. L’artefact <code>video-gus-12</code> devient <code>&lt;nom&gt;.mp4</code> et <code>&lt;nom&gt; · Bericht.md</code> dans le dossier «🎬 Videos › Gus» ; toute personne avec le droit «voir» les voit. Avec une notification «🎬 Vidéo dans le sac à dos : …». Avant, MoveEye vérifie la place comme pour un envoi. Clé : MoveEye prend le champ propre, sinon la clé GitHub des mises à jour ou de la copie de développement ; «🔑 Vérifier l’accès» montre si elle peut lire les exécutions – seulement alors «Récupérer automatiquement» peut être activé. Clé de lecture propre : 1. github.com → Settings → Developer settings → Fine-grained tokens → Generate new token, 2. «Only select repositories» → seulement Videos, 3. Permissions «Actions: Read-only» et «Contents: Read-only», 4. générer, copier, l’enregistrer ici et «Vérifier l’accès». Sur l’hébergement web, MoveEye ne récupère pas de vidéos.</p>',
    "it": '<p id="vh-help"><b>🎬 Video da GitHub (Impostazioni → Sistema e aggiornamenti → Video da GitHub, solo amministratore):</b> MoveEye scarica i video finiti del workflow «Video erstellen» (<code>video.yml</code>) dal tuo repository GitHub (di default <code>DonElektro/Videos</code>) nello zaino sotto «Per tutti › 🎬 Videos › Gus» o «› Robi» (MoveEye crea le cartelle mancanti) – al massimo ogni 15 minuti (interruttore «Scarica automaticamente», spento di fabbrica) o con «⬇ Scarica ora», mai durante un allarme, ogni esecuzione una sola volta. L’artefatto <code>video-gus-12</code> diventa <code>&lt;nome&gt;.mp4</code> e <code>&lt;nome&gt; · Bericht.md</code> nella cartella «🎬 Videos › Gus»; chi ha il diritto «vedere» li vede. Più una notifica «🎬 Video nello zaino: …». Prima MoveEye controlla lo spazio come per un caricamento. Chiave: MoveEye usa il campo proprio, altrimenti la chiave GitHub degli aggiornamenti o della copia per sviluppo; «🔑 Verifica accesso» mostra se può leggere le esecuzioni – solo allora si può attivare «Scarica automaticamente». Chiave di sola lettura propria: 1. github.com → Settings → Developer settings → Fine-grained tokens → Generate new token, 2. «Only select repositories» → solo Videos, 3. Permissions «Actions: Read-only» e «Contents: Read-only», 4. genera, copia, salvala qui e «Verifica accesso». Sullo spazio web MoveEye non scarica video.</p>',
    "rm": '<p id="vh-help"><b>🎬 Videos da GitHub (Parameters → Sistem ed actualisaziuns → Videos da GitHub, mo administratur):</b> MoveEye prenda videos finids dal workflow «Video erstellen» (<code>video.yml</code>) da tes repository GitHub (sco standard <code>DonElektro/Videos</code>) en il satgados sut «Per tuts › 🎬 Videos › Gus» u «› Robi» (MoveEye crea ordinaturs che mancan) – maximalmain mintga 15 minutas (cuntact «Prender automaticamain», da fabrica deactivà) u cun «⬇ Prender ussa», mai durant in alarm, mintga curs mo ina giada. Ord l’artefact <code>video-gus-12</code> vegnan <code>&lt;num&gt;.mp4</code> e <code>&lt;num&gt; · Bericht.md</code> en l’ordinatur «🎬 Videos › Gus»; tuts cun il dretg «guardar» als vesan. Ultra da quai in push «🎬 Video en il satgados: …». Avant controllescha MoveEye la plazza sco tar l’chargiar si. Clav: MoveEye prenda l’agen champ, uschiglio la clav GitHub da las actualisaziuns u da la copia da svilup; «🔑 Controllar l’access» mussa, sch’ella dastga leger ils curs – pir lura sa laschi activar «Prender automaticamain». Atgna clav mo per leger: 1. github.com → Settings → Developer settings → Fine-grained tokens → Generate new token, 2. «Only select repositories» → mo Videos, 3. Permissions «Actions: Read-only» e «Contents: Read-only», 4. generar, copiar, memorisar qua e «Controllar l’access». Sin il spazi web na prenda MoveEye nagins videos.</p>',
}


def _help_vh(doc, lang):
    i = doc.find('<section id="system"')
    if i < 0 or 'id="vh-help"' in doc:
        return doc
    j = doc.find("</section>", i)
    return doc[:j] + HELP_VH[lang] + doc[j:] if j >= 0 else doc


_hp_en_vh = HELP_PAGE.find('<div lang="en">')
if _hp_en_vh > 0:
    HELP_PAGE = _help_vh(HELP_PAGE[:_hp_en_vh], "de") + _help_vh(HELP_PAGE[_hp_en_vh:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_vh(HELP_X[_L], _L)


# ---- texts (de / fr / it / rm; the key is the English text) ---------------------------------------------------------------------
_HX_VH = {
    "Videos from GitHub": ("Videos von GitHub", "Vidéos depuis GitHub", "Video da GitHub", "Videos da GitHub"),
    VH_NOTE: ("Holt fertige Videos des Workflows «Video erstellen» (video.yml) von GitHub in den Rucksack «Für alle › 🎬 Videos › Gus / Robi» – höchstens alle 15 Minuten oder mit «Jetzt holen», nie während eines Alarms. Jeden Lauf nur einmal.",
              "Récupère les vidéos terminées du workflow «Video erstellen» (video.yml) depuis GitHub dans le sac à dos «Pour tous › 🎬 Videos › Gus / Robi» – au plus toutes les 15 minutes ou avec «Récupérer maintenant», jamais pendant une alarme. Chaque exécution une seule fois.",
              "Scarica i video finiti del workflow «Video erstellen» (video.yml) da GitHub nello zaino «Per tutti › 🎬 Videos › Gus / Robi» – al massimo ogni 15 minuti o con «Scarica ora», mai durante un allarme. Ogni esecuzione una sola volta.",
              "Prenda videos finids dal workflow «Video erstellen» (video.yml) da GitHub en il satgados «Per tuts › 🎬 Videos › Gus / Robi» – maximalmain mintga 15 minutas u cun «Prender ussa», mai durant in alarm. Mintga curs mo ina giada."),
    VH_GUIDE: ("1. github.com → Settings → Developer settings → Fine-grained tokens → Generate new token. 2. Repository access: «Only select repositories» → nur Videos. 3. Permissions: «Actions: Read-only» und «Contents: Read-only». 4. Erzeugen, kopieren, hier speichern und «Zugriff prüfen».",
               "1. github.com → Settings → Developer settings → Fine-grained tokens → Generate new token. 2. Repository access : «Only select repositories» → seulement Videos. 3. Permissions : «Actions: Read-only» et «Contents: Read-only». 4. Générer, copier, l’enregistrer ici et «Vérifier l’accès».",
               "1. github.com → Settings → Developer settings → Fine-grained tokens → Generate new token. 2. Repository access: «Only select repositories» → solo Videos. 3. Permissions: «Actions: Read-only» e «Contents: Read-only». 4. Genera, copia, salvala qui e «Verifica accesso».",
               "1. github.com → Settings → Developer settings → Fine-grained tokens → Generate new token. 2. Repository access: «Only select repositories» → mo Videos. 3. Permissions: «Actions: Read-only» e «Contents: Read-only». 4. Generar, copiar, memorisar qua e «Controllar l’access»."),
    "Repository": ("Repository", "Dépôt", "Repository", "Repository"),
    "Save": ("Speichern", "Enregistrer", "Salva", "Memorisar"),
    "GitHub key": ("GitHub-Schlüssel", "Clé GitHub", "Chiave GitHub", "Clav GitHub"),
    "own key": ("eigener Schlüssel", "clé propre", "chiave propria", "atgna clav"),
    "the key of the updates": ("der Schlüssel der Updates", "la clé des mises à jour", "la chiave degli aggiornamenti", "la clav da las actualisaziuns"),
    "the key of the developer copy": ("der Schlüssel der Entwickler-Kopie", "la clé de la copie de développement", "la chiave della copia per sviluppo", "la clav da la copia da svilup"),
    "none": ("keiner", "aucune", "nessuna", "nagina"),
    "Own key (optional, fine-grained, read only)": ("Eigener Schlüssel (freiwillig, fein eingeschränkt, nur lesen)", "Clé propre (facultative, fine-grained, lecture seule)",
                                                    "Chiave propria (facoltativa, fine-grained, sola lettura)", "Atgna clav (facultativa, fine-grained, mo leger)"),
    "Save key": ("Schlüssel speichern", "Enregistrer la clé", "Salva chiave", "Memorisar la clav"),
    "Delete key": ("Schlüssel löschen", "Supprimer la clé", "Elimina chiave", "Stizzar la clav"),
    "🔑 Check access": ("🔑 Zugriff prüfen", "🔑 Vérifier l’accès", "🔑 Verifica accesso", "🔑 Controllar l’access"),
    "⬇ Fetch now": ("⬇ Jetzt holen", "⬇ Récupérer maintenant", "⬇ Scarica ora", "⬇ Prender ussa"),
    "Fetch automatically (every 15 min)": ("Automatisch holen (alle 15 Min.)", "Récupérer automatiquement (toutes les 15 min)", "Scarica automaticamente (ogni 15 min)",
                                           "Prender automaticamain (mintga 15 min.)"),
    "fetching videos …": ("Videos werden geholt …", "récupération des vidéos …", "scaricamento dei video …", "ils videos vegnan prendids …"),
    "A read-only key only for Videos:": ("Ein Lese-Schlüssel nur für Videos:", "Une clé de lecture seulement pour Videos :", "Una chiave di sola lettura solo per Videos:",
                                         "Ina clav mo per leger, mo per Videos:"),
    "Access checked: the key can read the runs and artifacts of {repo}.": ("Zugriff geprüft: der Schlüssel kann die Läufe und Artefakte von {repo} lesen.",
        "Accès vérifié : la clé peut lire les exécutions et artefacts de {repo}.", "Accesso verificato: la chiave può leggere le esecuzioni e gli artefatti di {repo}.",
        "Access controllà: la clav po leger ils curs ed ils artefacts da {repo}."),
    "Access not checked yet - «Check access» first.": ("Zugriff noch nicht geprüft – zuerst «Zugriff prüfen».", "Accès pas encore vérifié – d’abord «Vérifier l’accès».",
        "Accesso non ancora verificato – prima «Verifica accesso».", "Access anc betg controllà – l’emprim «Controllar l’access»."),
    "Last fetch: {t}": ("Zuletzt geholt: {t}", "Dernière récupération : {t}", "Ultimo scaricamento: {t}", "L’ultima giada prendì: {t}"),
    "Fetched so far: {n} videos": ("Bisher geholt: {n} Videos", "Récupérées jusqu’ici : {n} vidéos", "Scaricati finora: {n} video", "Fin ussa prendì: {n} videos"),
    "No GitHub key yet - save a read-only key below (4 steps).": ("Noch kein GitHub-Schlüssel – unten einen Lese-Schlüssel speichern (4 Schritte).",
        "Pas encore de clé GitHub – enregistre une clé de lecture ci-dessous (4 étapes).", "Ancora nessuna chiave GitHub – salva qui sotto una chiave di sola lettura (4 passi).",
        "Anc nagina clav GitHub – memorisar sutvart ina clav mo per leger (4 pass)."),
    "GitHub does not accept the key (wrong or expired) - make a new one.": ("GitHub nimmt den Schlüssel nicht an (falsch oder abgelaufen) – einen neuen erstellen.",
        "GitHub n’accepte pas la clé (fausse ou expirée) – crées-en une nouvelle.", "GitHub non accetta la chiave (errata o scaduta) – creane una nuova.",
        "GitHub n’accepta betg la clav (fallada u scadida) – crear ina nova."),
    "The key cannot see the repository {repo} - it needs access to this repository (Contents: Read-only).": (
        "Der Schlüssel sieht das Repository {repo} nicht – er braucht Zugriff auf dieses Repository (Contents: Read-only).",
        "La clé ne voit pas le dépôt {repo} – elle a besoin d’un accès à ce dépôt (Contents: Read-only).",
        "La chiave non vede il repository {repo} – le serve l’accesso a questo repository (Contents: Read-only).",
        "La clav na vesa betg il repository {repo} – ella dovra access a quest repository (Contents: Read-only)."),
    "The key may not read Actions of {repo} - it needs «Actions: Read-only».": ("Der Schlüssel darf die Actions von {repo} nicht lesen – er braucht «Actions: Read-only».",
        "La clé ne peut pas lire les Actions de {repo} – il lui faut «Actions: Read-only».", "La chiave non può leggere le Actions di {repo} – le serve «Actions: Read-only».",
        "La clav na dastga betg leger las Actions da {repo} – ella dovra «Actions: Read-only»."),
    "The workflow video.yml was not found in {repo} - or the key may not read Actions («Actions: Read-only»).": (
        "Der Workflow video.yml wurde in {repo} nicht gefunden – oder der Schlüssel darf die Actions nicht lesen («Actions: Read-only»).",
        "Le workflow video.yml est introuvable dans {repo} – ou la clé ne peut pas lire les Actions («Actions: Read-only»).",
        "Il workflow video.yml non è stato trovato in {repo} – oppure la chiave non può leggere le Actions («Actions: Read-only»).",
        "Il workflow video.yml n’è betg vegnì chattà en {repo} – u la clav na dastga betg leger las Actions («Actions: Read-only»)."),
    "Not during an alarm - MoveEye fetches the video later.": ("Nicht während eines Alarms – MoveEye holt das Video später.",
        "Pas pendant une alarme – MoveEye récupère la vidéo plus tard.", "Non durante un allarme – MoveEye scarica il video più tardi.",
        "Betg durant in alarm – MoveEye prenda il video pli tard."),
    "Check the access first («Check access»).": ("Zuerst den Zugriff prüfen («Zugriff prüfen»).", "Vérifie d’abord l’accès («Vérifier l’accès»).",
        "Prima verifica l’accesso («Verifica accesso»).", "L’emprim controllar l’access («Controllar l’access»)."),
    "Already fetching …": ("Holt schon …", "Récupération déjà en cours …", "Sta già scaricando …", "Prenda gia …"),
    "On the web space MoveEye fetches no videos - only on the Raspberry Pi or a computer.": (
        "Auf dem Webspace holt MoveEye keine Videos – nur auf dem Raspberry Pi oder einem Rechner.",
        "Sur l’hébergement web, MoveEye ne récupère pas de vidéos – seulement sur le Raspberry Pi ou un ordinateur.",
        "Sullo spazio web MoveEye non scarica video – solo sul Raspberry Pi o su un computer.",
        "Sin il spazi web na prenda MoveEye nagins videos – mo sin il Raspberry Pi u in computer."),
    "The digital backpack is switched off.": ("Der Digitale Rucksack ist ausgeschaltet.", "Le sac à dos numérique est désactivé.", "Lo zaino digitale è spento.",
                                              "Il satgados digital è deactivà."),
    "The digital backpack is not available (storage missing).": ("Der Digitale Rucksack ist nicht verfügbar (Speicher fehlt).",
        "Le sac à dos numérique n’est pas disponible (stockage absent).", "Lo zaino digitale non è disponibile (manca la memoria).",
        "Il satgados digital n’è betg disponibel (memoria manca)."),
    "Not enough free space for the video ({need}) - delete old files in the backpack.": ("Zu wenig Platz für das Video ({need}) – alte Dateien im Rucksack löschen.",
        "Pas assez de place pour la vidéo ({need}) – supprime d’anciens fichiers du sac à dos.", "Spazio insufficiente per il video ({need}) – elimina vecchi file nello zaino.",
        "Memia pauca plazza per il video ({need}) – stizzar datotecas veglias en il satgados."),
    "The video is too big (at most {n}).": ("Das Video ist zu gross (höchstens {n}).", "La vidéo est trop grande (au plus {n}).", "Il video è troppo grande (al massimo {n}).",
                                            "Il video è memia grond (maximalmain {n})."),
    "The download was cut off - MoveEye tries again later.": ("Der Download brach ab – MoveEye versucht es später nochmals.",
        "Le téléchargement a été interrompu – MoveEye réessaie plus tard.", "Il download si è interrotto – MoveEye riprova più tardi.",
        "La telechargiada è s’interrutta – MoveEye emprova pli tard anc ina giada."),
    "Nothing new.": ("Nichts Neues.", "Rien de nouveau.", "Niente di nuovo.", "Nagut nov."),
    "{n} new videos in the backpack.": ("{n} neue Videos im Rucksack.", "{n} nouvelles vidéos dans le sac à dos.", "{n} nuovi video nello zaino.", "{n} novs videos en il satgados."),
    "🎬 Video in the backpack:": ("🎬 Video im Rucksack:", "🎬 Vidéo dans le sac à dos :", "🎬 Video nello zaino:", "🎬 Video en il satgados:"),
    "That does not look like a GitHub key.": ("Das sieht nicht nach einem GitHub-Schlüssel aus.", "Cela ne ressemble pas à une clé GitHub.",
                                              "Non sembra una chiave GitHub.", "Quai na para betg ina clav GitHub."),
    "Repository: enter it as owner/name, e.g. DonElektro/Videos": ("Repository: als Besitzer/Name eingeben, z. B. DonElektro/Videos",
        "Dépôt : saisis-le comme propriétaire/nom, p. ex. DonElektro/Videos", "Repository: inseriscilo come proprietario/nome, p. es. DonElektro/Videos",
        "Repository: endatar sco possessur/num, p. ex. DonElektro/Videos"),
    "Key saved - now «Check access».": ("Schlüssel gespeichert – jetzt «Zugriff prüfen».", "Clé enregistrée – maintenant «Vérifier l’accès».",
                                       "Chiave salvata – ora «Verifica accesso».", "Clav memorisada – ussa «Controllar l’access»."),
    "Key deleted.": ("Schlüssel gelöscht.", "Clé supprimée.", "Chiave eliminata.", "Clav stizzada."),
    "no internet or GitHub not reachable - try again with internet": ("kein Internet oder GitHub nicht erreichbar – mit Internet nochmals versuchen",
        "pas d’internet ou GitHub injoignable – réessaie avec internet", "niente internet o GitHub non raggiungibile – riprova con internet",
        "nagin internet u GitHub betg cuntanschibel – emprovar anc ina giada cun internet"),
    "GitHub could not do it": ("GitHub konnte es nicht ausführen", "GitHub n’a pas pu le faire", "GitHub non ha potuto farlo", "GitHub n’ha betg pudì far quai"),
    "Only for the administrator": ("Nur für den Administrator", "Seulement pour l’administrateur", "Solo per l’amministratore", "Mo per l’administratur"),
}
hx_register(_HX_VH)
WEB_PAGE = WEB_PAGE.replace("/*VHDE*/{}", "/*VHDE*/" + json.dumps({_k: DE.get(_k, _k) for _k in VH_JS_KEYS}, ensure_ascii=False), 1)
'''
zd_exec(VIDEOS_HOLEN_PY and "\n" * 62 + VIDEOS_HOLEN_PY, "639zzzzzzzzv_videos_holen.py")   # line 1 of the code = its line in this file


def vh_selftest():
    assert all(DE.get(k) and all(TRX[L].get(k) for L in ("fr", "it", "rm")) for k in _HX_VH), "texts in 5 languages"
    assert not any("ß" in v[0] for v in _HX_VH.values()), "Swiss German: no ß"
    for r in ("view", "family", "kid", "custom"):
        assert not role_allows(r, "/api/videos", "POST", {}) and not role_allows(r, "/api/videos", "GET", {}), "only the administrator"
    assert "/api/videos" in APPKEY_DENY_PATHS and "/api/videos" in LOCK_DENY_PATHS and "video_gh_token" in USER_SETTINGS_DENY
    assert DEFAULTS["video_fetch_on"] is False, "off by default"
    assert VH_SECTION in SECTIONS and any(VH_SECTION in g[2] for g in TK_GROUPS if g[0] == "sys")
    assert '{sec: "Videos from GitHub"' in WEB_PAGE and "window.vhPanel) vhPanel(d)" in WEB_PAGE and "window.vhPanel = " in WEB_PAGE
    assert HELP_PAGE.count('id="vh-help"') == 2, "manual de + en"
    assert VH_ART_RE.match("video-gus-12") and VH_ART_RE.match("video-robi-3") and not VH_ART_RE.match("video-gus-12/../x")
    for bad in ("", "x", "a/b/c", "../x", "a b/c"):
        assert not VH_REPO_RE.match(bad) or ".." in bad, bad
    return "only the administrator, never with an app key / in operator mode, off by default, menu web + window, manual, texts"


SELFTEST_EXTRA.append(("Videos from GitHub into the backpack (639zzzzzzzzv)", vh_selftest))
