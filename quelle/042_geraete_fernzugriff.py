#@ MoveEye – Teil 042: Vertrauenswürdige Geräte aufräumen (umbenennen, Doppelte zusammenfassen nach Bestätigung – ab 4.97.1 eine Vorschlags-Karte pro Benutzer + Geräteart, alte grau, mehrere Benutzer pro Gerät, Filter) und «Wer schaut zu?» (Benutzer + Gerät in der Fernzugriff-Meldung, am Pi selbst Programm oder Mensch). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: programm, rechte
#@ Einstieg: trust_api() (Route /api/trusted in 550; merge / nomerge mit «ids» ab 4.97.1), trust_suggestions(), remote_seen_req() (before_request in 550), remote_who_label() (RemoteMonitor in 090), _um_042 (CFG_MIGRATIONS)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/fernzugriff_geraete_test.py
#@ Entscheide: Besitzer 15.12.2026 08:07 (Codewort): Meldung «👁 Don · Dons iPhone schaut zu»; am Pi: Programme keine Meldung (nur Eintrag in der Liste), ein Mensch höchstens 1 pro Stunde; Doppelte nur als Vorschlag, jedes Zusammenfassen bestätigt der Besitzer, nichts automatisch löschen; alt = über 30 Tage nicht benutzt (grau); mehrere Benutzer pro Gerät sichtbar; Filter nach Benutzer oder Gerät; 4.97.1 (Besitzer 15.12.2026, Codewort 17:39–17:40): Vorschläge «Dasselbe Gerät?» pro Benutzer + Geräteart EINE Karte («5 × Mac · Safari (Don) – alle zusammenfassen?»), Geräte mit Häkchen (alle vorgewählt, abwählbar, «zuletzt gebraucht»), «Nein, verschiedene Geräte» merkt sich jedes Paar der Karte; Fenster nur Anzeige
# ----------------------------------------------------------------------------
# Ein Eintrag in CFG["trusted"] (040) ist ein Cookie eines Browsers: {"h", "user", "role", "name" (automatisch, z. B.
# «iPhone · Safari»), "t0", "seen", "ip", "via"}. Ab 4.93.0 dazu:
#   "dev"     = das Gerät, zu dem der Eintrag gehört (Standard: die ersten 12 Zeichen seines eigenen h). Zusammenfassen setzt bei
#               allen Einträgen dasselbe «dev» – jedes Cookie bleibt gültig, niemand wird abgemeldet, nichts wird gelöscht.
#               So zeigt ein Gerät auch mehrere Benutzer («Dons PC: Don, Kevin»).
#   "label"   = eigener Name des Geräts (vom Administrator, steht bei allen Einträgen des Geräts gleich).
#   "nomerge" = Geräte (dev), die der Administrator mit «Nein» als «nicht dasselbe Gerät» markiert hat (kein Vorschlag mehr).
# Vorschläge (nur Vorschläge): gleicher automatischer Name und (gleicher Benutzer oder gleiche Adresse), noch nicht dasselbe Gerät.
# Am Pi selbst (127.0.0.1 / ::1 ohne X-Forwarded-For): ein Programm (App-Schlüssel, oder ohne Anmeldung eines Browsers –
# Update, Selbsttest, Pi-Claude …) gibt nie eine Meldung, nur die Zeile «Programme am Pi» in der Geräteliste; ein Mensch
# (Browser mit Anmeldung bzw. Vertrauens-Cookie) gibt höchstens 1 Meldung pro Stunde (Zeit in <data>/remote_local.json, gilt
# auch über einen Neustart). Ohne Web-Passwort meldet sich niemand an: dann zählt am Pi alles als Programm (keine Meldung).
# ----------------------------------------------------------------------------
TRUST_OLD_DAYS = 30
TRUST_NOMERGE_MAX = 60
REMOTE_LOCAL_GAP = 3600.0
REMOTE_LOCAL = {"prog_t": 0, "prog_n": 0, "prog_log_t": 0.0, "human_t": 0, "human": "", "push_t": None}
_TRUST_LABEL_BAD = re.compile(r"[\x00-\x1f\x7f<>\"\\]")


def trust_dev(e):
    """the device (group) of a trusted entry"""
    return str(e.get("dev") or str(e.get("h", ""))[:12])


def trust_dev_name(e):
    return str(e.get("label") or e.get("name") or "?")


def trust_label_clean(s):
    return re.sub(r"\s+", " ", _TRUST_LABEL_BAD.sub("", str(s or ""))).strip()[:40]


def _trust_by_id(i):
    i = str(i or "")
    if len(i) < 8:
        return None
    return next((e for e in (CFG.get("trusted") or []) if str(e.get("h", "")).startswith(i)), None)


def trust_entry_by_h(h):
    if not h:
        return None
    return next((e for e in (CFG.get("trusted") or []) if e.get("h") == h), None)


def trust_is_old(seen, now=None):
    return (now or time.time()) - float(seen or 0) > TRUST_OLD_DAYS * 86400


def trust_groups(mine_h="", now=None):
    """the devices: [{id, name, label, auto, users, seen, t0, old, me, entries: [...]}], newest first"""
    now = now or time.time()
    out, by = [], {}
    for e in CFG.get("trusted") or []:
        d = trust_dev(e)
        g_ = by.get(d)
        if g_ is None:
            g_ = by[d] = {"id": d, "label": "", "auto": str(e.get("name") or "?"), "users": [], "seen": 0, "t0": 0, "me": False, "entries": []}
            out.append(g_)
        if e.get("label") and not g_["label"]:
            g_["label"] = str(e["label"])
        u = str(e.get("user") or "admin")
        if u not in g_["users"]:
            g_["users"].append(u)
        me = bool(mine_h) and e.get("h") == mine_h
        g_["me"] = g_["me"] or me
        g_["seen"] = max(g_["seen"], int(e.get("seen") or 0))
        t0 = int(e.get("t0") or 0)
        g_["t0"] = min(g_["t0"], t0) if g_["t0"] and t0 else (g_["t0"] or t0)
        g_["entries"].append({"id": str(e.get("h", ""))[:12], "user": u, "auto": str(e.get("name") or "?"), "t0": e.get("t0"),
                              "seen": e.get("seen"), "ip": e.get("ip"), "via": e.get("via", ""), "me": me, "old": trust_is_old(e.get("seen"), now)})
    for g_ in out:
        g_["name"] = g_["label"] or g_["auto"]
        g_["old"] = trust_is_old(g_["seen"], now)
        g_["users"].sort(key=str.lower)
    out.sort(key=lambda x: -x["seen"])
    return out


def _trust_nomerge_map():
    no = {}
    for e in CFG.get("trusted") or []:
        no.setdefault(trust_dev(e), set()).update(str(x) for x in (e.get("nomerge") or []))
    return no


def trust_suggestions(groups=None):
    """devices that are probably the same - only proposals. 4.97.1 (owner 15.12.2026): ONE card per user + kind of device
    («5 × Mac · Safari (Don)»), no longer every pair (n equal devices gave n(n-1)/2 cards). Then the same address + same kind
    (e.g. Don and Kevin on one PC) for devices that are not already together in a card of the same user.
    [{"why": "same user" | "same address", "auto", "user" | "ip", "devs": [{"id", "name", "users", "seen", "me"}], "a", "b"}]
    («a» / «b» = the first two, as before 4.97.1). A pair marked «Nein, verschiedene Geräte» (nomerge) never counts."""
    groups = groups if groups is not None else trust_groups()
    no = _trust_nomerge_map()
    apart = lambda x, y: y["id"] in no.get(x["id"], ()) or x["id"] in no.get(y["id"], ())

    def card(why, key, members):
        ms = [g_ for g_ in members if any(not apart(g_, o) for o in members if o is not g_)]
        if len(ms) < 2:
            return None
        ms.sort(key=lambda g_: (not g_.get("me"), -int(g_.get("seen") or 0)))
        c = {"why": why, "auto": key[0], "devs": [{"id": g_["id"], "name": g_["name"], "users": g_["users"], "seen": g_.get("seen"),
                                                   "me": bool(g_.get("me"))} for g_ in ms], "a": ms[0]["id"], "b": ms[1]["id"]}
        c["user" if why == "same user" else "ip"] = key[1]
        return c

    by_user, by_ip, out = {}, {}, []
    for g_ in groups:
        for x in g_["entries"]:
            lst = by_user.setdefault((x["auto"], x["user"].lower()), [])
            if g_ not in lst:
                lst.append(g_)
            if x["ip"]:
                lst = by_ip.setdefault((x["auto"], x["ip"]), [])
                if g_ not in lst:
                    lst.append(g_)
    for k, ms in by_user.items():
        c = card("same user", (k[0], next((x["user"] for g_ in ms for x in g_["entries"] if x["user"].lower() == k[1]), k[1])), ms)
        if c:
            out.append(c)
    together = [{d["id"] for d in c["devs"]} for c in out]
    for k, ms in by_ip.items():
        c = card("same address", k, ms)
        if c and not any({d["id"] for d in c["devs"]} <= t_ for t_ in together):
            out.append(c)
    return out[:20]


def trust_merge_many(ids, who="admin"):
    """several devices into one (the first of ids = the device that stays; the page sends this device / the newest first)"""
    ids = [str(i) for i in ids or [] if i]
    ids = [i for n, i in enumerate(ids) if i not in ids[:n]]
    if len(ids) < 2 or not all(any(trust_dev(e) == i for e in (CFG.get("trusted") or [])) for i in ids):
        return False, "unknown device"
    for b in ids[1:]:
        ok, err = trust_merge(ids[0], b, who)
        if not ok:
            return ok, err
    return True, ""


def trust_rename(dev, label, who="admin"):
    lst = [e for e in (CFG.get("trusted") or []) if trust_dev(e) == str(dev)]
    if not lst:
        return False, "unknown device"
    lab = trust_label_clean(label)
    for e in lst:
        if lab:
            e["label"] = lab
        else:
            e.pop("label", None)
    save_settings_now()
    log_event("web", f"{who}: device «{lst[0].get('name')}» renamed to «{lab or lst[0].get('name')}»")
    return True, ""


def trust_merge(a, b, who="admin"):
    """b joins device a (every cookie stays valid). Only after the administrator confirmed it (the page asks)."""
    a, b = str(a), str(b)
    la = [e for e in (CFG.get("trusted") or []) if trust_dev(e) == a]
    lb = [e for e in (CFG.get("trusted") or []) if trust_dev(e) == b]
    if not la or not lb or a == b:
        return False, "unknown device"
    lab = next((e["label"] for e in la if e.get("label")), "") or next((e["label"] for e in lb if e.get("label")), "")
    for e in la + lb:
        e["dev"] = a
        if lab:
            e["label"] = lab
    save_settings_now()
    log_event("web", f"{who}: devices merged: «{trust_dev_name(la[0])}» + «{trust_dev_name(lb[0])}»")
    return True, ""


def trust_split(eid, who="admin"):
    e = _trust_by_id(eid)
    if e is None:
        return False, "unknown device"
    own = str(e.get("h", ""))[:12]
    others = [x for x in (CFG.get("trusted") or []) if x is not e and trust_dev(x) == trust_dev(e)]
    if trust_dev(e) == own and others:                      # the group carries the id of this entry: the others get a new one
        nid = str(others[0].get("h", ""))[:12]
        for x in others:
            x["dev"] = nid
    e["dev"] = own
    e.pop("label", None)
    save_settings_now()
    log_event("web", f"{who}: «{e.get('name')}» ({e.get('user')}) is an own device again")
    return True, ""


def trust_nomerge(a, b, who="admin"):
    a, b = str(a), str(b)
    hit = False
    for e in CFG.get("trusted") or []:
        d = trust_dev(e)
        if d in (a, b):
            other = b if d == a else a
            nm = [x for x in (e.get("nomerge") or []) if x != other][-(TRUST_NOMERGE_MAX - 1):]   # 4.97.1: 20 -> 60 (cards of many devices)
            e["nomerge"] = nm + [other]
            hit = True
    if not hit:
        return False, "unknown device"
    save_settings()
    return True, ""


def trust_nomerge_many(ids, who="admin"):
    """4.97.1: «Nein, verschiedene Geräte» on a card: every pair of its devices (as before for one pair)"""
    ids = [str(i) for i in ids or [] if i]
    ids = [i for n, i in enumerate(ids) if i not in ids[:n]]
    if len(ids) < 2:
        return False, "unknown device"
    for n, a in enumerate(ids):
        for b in ids[n + 1:]:
            ok, err = trust_nomerge(a, b, who)
            if not ok:
                return ok, err
    return True, ""


def trust_remove_id(eid, who="admin"):
    e = _trust_by_id(eid)
    if e is None:
        return False, "unknown device"
    CFG["trusted"] = [x for x in (CFG.get("trusted") or []) if x is not e]
    save_settings_now()
    log_event("web", f"{who}: trusted device removed: {trust_dev_name(e)} ({e.get('user')})")
    return True, ""


def trust_api(d, mine="", who="admin"):
    """/api/trusted (only the administrator, 550): the list with devices, proposals and the line «programs on the Pi»;
    POST: remove (old: index i, new: id), clear, rename, merge (only with confirm), nomerge, split"""
    ok, err = True, ""
    if d is not None:
        a_ = str(d.get("action") or "")
        if a_ == "remove" and "id" in d:
            ok, err = trust_remove_id(d.get("id"), who)
        elif a_ == "remove":
            try:
                i_ = int(d.get("i", -1))
            except (TypeError, ValueError):
                i_ = -1
            lst = CFG.get("trusted") or []
            if 0 <= i_ < len(lst):
                log_event("web", f"Trusted device removed: {lst[i_].get('name')}")
                CFG["trusted"] = lst[:i_] + lst[i_ + 1:]; save_settings()
        elif a_ == "clear":
            CFG["trusted"] = []; save_settings(); log_event("web", "All trusted devices removed")
        elif a_ == "rename":
            ok, err = trust_rename(d.get("dev"), d.get("name"), who)
        elif a_ == "merge":
            if d.get("confirm") is not True:
                ok, err = False, "please confirm"
            elif isinstance(d.get("ids"), list):                # 4.97.1: a card «5 × Mac · Safari (Don)» - the ticked devices
                ok, err = trust_merge_many(d["ids"], who)
            else:
                ok, err = trust_merge(d.get("a"), d.get("b"), who)
        elif a_ == "nomerge" and isinstance(d.get("ids"), list):
            ok, err = trust_nomerge_many(d["ids"], who)
        elif a_ == "nomerge":
            ok, err = trust_nomerge(d.get("a"), d.get("b"), who)
        elif a_ == "split":
            ok, err = trust_split(d.get("id"), who)
        else:
            ok, err = False, "unknown action"
    lang = norm_lang((d or {}).get("lang") if isinstance(d, dict) else None)
    groups = trust_groups(mine)
    devices = [{"id": str(e.get("h", ""))[:12], "dev": trust_dev(e), "name": trust_dev_name(e), "auto": e.get("name"), "user": e.get("user"),
                "t0": e.get("t0"), "seen": e.get("seen"), "ip": e.get("ip"), "me": e.get("h") == mine, "old": trust_is_old(e.get("seen"))}
               for e in (CFG.get("trusted") or [])]
    loc = {"prog_t": REMOTE_LOCAL["prog_t"], "prog_n": REMOTE_LOCAL["prog_n"], "human_t": REMOTE_LOCAL["human_t"], "human": REMOTE_LOCAL["human"]}
    res = {"ok": ok, "error": tr_err(err, lang) if err else None, "pw": web_pw_active(), "devices": devices, "groups": groups,
           "suggest": trust_suggestions(groups), "local": loc, "old_days": TRUST_OLD_DAYS}
    return res, (200 if ok else 400)


# ---- «who is watching?»: user + device -----------------------------------------------------------------------------------------
def remote_who_label(user, th, fallback=""):
    """«Don · Dons iPhone» (own name of the device if renamed); without a trusted device the name in Tailscale"""
    e = trust_entry_by_h(th)
    dev = trust_dev_name(e) if e is not None else str(fallback or "")
    u = str(user or (e.get("user") if e is not None else "") or "")
    if u and dev:
        return f"{u} · {dev}"
    return u or dev or "?"


def _remote_local_file():
    return os.path.join(DATA_DIR, "remote_local.json")


def _remote_local_push_t():
    if REMOTE_LOCAL["push_t"] is None:
        try:
            with open(_remote_local_file()) as f:
                REMOTE_LOCAL["push_t"] = float(json.load(f).get("push_t") or 0)
        except (OSError, ValueError, AttributeError, TypeError):
            REMOTE_LOCAL["push_t"] = 0.0
    return REMOTE_LOCAL["push_t"]


def _remote_local_push_save(t):
    REMOTE_LOCAL["push_t"] = t
    try:
        tmp = _remote_local_file() + ".tmp"
        with open(tmp, "w") as f:
            json.dump({"push_t": t}, f)
        os.replace(tmp, _remote_local_file())
    except OSError as e:
        log_event("sys", f"Remote access: time of the last message not saved: {e}"[:150])


def remote_local_seen(user, th, prog, now=None):
    """a request from the Pi itself. Program: only the line in the device list. Person: message at most once per hour."""
    now = now or time.time()
    if prog:
        REMOTE_LOCAL["prog_t"] = int(now); REMOTE_LOCAL["prog_n"] += 1
        if now - REMOTE_LOCAL["prog_log_t"] > 3600:
            REMOTE_LOCAL["prog_log_t"] = now
            log_event("web", "Access on the Pi itself by a program (no message)")
        return False
    who = remote_who_label(user, th, tr("this device"))
    REMOTE_LOCAL["human_t"] = int(now); REMOTE_LOCAL["human"] = who
    if not CFG.get("notify_remote") or now - _remote_local_push_t() < REMOTE_LOCAL_GAP:
        return False
    w = WATCH_REF["w"]
    if w is None:
        return False
    _remote_local_push_save(now)
    log_event("web", f"Access on the Pi itself: {who}")
    w.notifier.info(trf("Remote access: {who} is watching", who=who + " (" + tr("on the Pi") + ")"), title="{name}: " + tr("remote access"))
    return True


_LOOPBACK = ("127.0.0.1", "::1", "::ffff:127.0.0.1")


def remote_seen_req(request, g_):
    """before_request (550), after a successful login: who is it? Over Tailscale: user + device for the message (090).
    On the Pi itself: program (app key, internal header, no login of a browser) or a person (trusted device / login)."""
    ip = request.remote_addr or ""
    user, th = getattr(g_, "user", "") or "", getattr(g_, "trust_h", "") or ""
    if ip in _LOOPBACK:
        xff = request.headers.get("X-Forwarded-For")
        if xff:                                             # behind Tailscale serve / a tunnel: the real address (as auth() in 550)
            remote_touch(xff.split(",")[0].strip()[:45], user, th)
            return
        prog = bool(getattr(g_, "appkey", None)) or bool(request.headers.get("X-MoveEye-Intern")) or not th
        remote_local_seen(user, th, prog)
        return
    remote_touch(ip, user, th)


# ---- settings of older versions: every trusted device gets its «dev» (nothing changes, nothing is removed) --------------------
def _um_042(cfg_in):
    try:
        n = 0
        for e in CFG.get("trusted") or []:
            if isinstance(e, dict) and not e.get("dev") and e.get("h"):
                e["dev"] = str(e["h"])[:12]; n += 1
        if n:
            log_event("sys", f"Settings of an older version taken over: {n} trusted devices with an own device id")
    except Exception as e:
        log_event("sys", f"Settings migration (042): {e}"[:150])


CFG_MIGRATIONS.append(_um_042)
