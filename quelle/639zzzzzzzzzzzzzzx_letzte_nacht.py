#@ MoveEye – Teil 639zzzzzzzzzzzzzzx: «Letzte Nacht» (Besitzer 25.12.2026) – die Startansicht des Reiters «Verlauf»: was in der Nacht war, in einem Satz, mit Bild, Zeitband und den Wegen zu allem anderen. Hier: Daten, Merker, Adressen und Rechte; die Webseite steht in …xa, das Pi-Fenster in …xb. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: medien, programm, web
#@ Einstieg: ln_build() (alles für Seite und Fenster; Programmtext LN_BUILD_PY in der Zusatz-ZIP), ln_satz() (der Satz), ln_mark() (Merker), ln_report_satz() (derselbe Satz für den Nachtbericht 090 / 066, Besitzer 26.12.2026 «Angleichen»), _ln_routes() (ROUTE_HOOKS: /lastnight, /api/lastnight)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/letzte_nacht_test.py, letzte_nacht_selftest
#@ Entscheide: «Tippst du auf «Verlauf», kommt zuerst «Letzte Nacht» statt der Aufnahmen. Die Aufnahmen und alles andere bleiben, einen Tipp
#@   weiter.» Variante B und die Sonderfälle der Skizze (Besitzer 25.12.2026 12:18, Codewort)
# ----------------------------------------------------------------------------
# Ehrlich bleiben: «Ruhige Nacht» steht nur da, wenn MoveEye es wissen kann. Rang des Satzes: Alarm · MoveEye war aus · Schutz nicht an ·
#   keine Angaben (Tagebuch aus, Kamera ohne Bild, Erkennung aus, Simulator) · nicht die ganze Nacht bewacht · Person ohne Alarm · ruhig.
# Quellen (nichts doppelt gespeichert): Besuche SIGHT (090), Alarme = Nachrichten (065) + Alarm-Spuren (180, auch ohne eingerichtete Push),
#   Aufnahmen / Akku / Temperatur wie die Zeitleiste (425). Nicht «count.alarm» der Zeitleiste: dort zählt jede Protokollzeile der Art person.
# Der Merker (lastnight.json): ob der Schutz an war, ob das Tagebuch lief und ob MoveEye überhaupt lief, steht nirgends als Zeitspanne -
#   das Tagebuch lässt sich im Nachhinein gar nicht feststellen, ein sauberes Ausschalten hinterlässt nichts im Protokoll. Darum alle 20 s ein
#   Blick; geschrieben wird nur bei einer Änderung, sonst alle 5 Minuten (Speicherkarte). Für die Zeit davor (erste Nacht nach dem Update):
#   Protokoll und die 10-Minuten-Werte (060).
# ----------------------------------------------------------------------------
LN = {"lock": threading.Lock(), "seg": None, "wrote": 0.0, "m0": time.monotonic(), "on": False}
LN_STEP_S, LN_WRITE_S, LN_JOIN_S, LN_GAP_S, LN_KEEP_S = 20.0, 300.0, 150.0, 300.0, 10 * 86400.0
LN_ALARM_EV = ("person", "warm", "noise", "tamper")
FACTORY_DATA.append("lastnight.json")
PERM_GET["rec"] += ("/lastnight", "/api/lastnight")          # who may see the recordings and the diary may see this page (041 hides the tab otherwise)
USER_UI_HIDE["rec"] += ',nav.nav a[href="/lastnight"],nav.subnav a[href="/lastnight"]'


# ---- the marker: [from, to, protection on, detection sees, diary on, how it ended ("" runs / "clean" / "cut")] ----------------------------
def _ln_file():
    return os.path.join(DATA_DIR, "lastnight.json")


def _ln_segs():
    if LN["seg"] is None:
        try:
            with open(_ln_file()) as f:
                LN["seg"] = [list(x) for x in json.load(f)["seg"] if isinstance(x, list) and len(x) == 6 and float(x[1]) >= float(x[0])]
        except (OSError, ValueError, KeyError, TypeError) as _qe:
            LN["seg"] = []
            log_quiet("lastnight.load", _qe, gone_ok=True)
    return LN["seg"]


def _ln_save():
    try:
        with open(_ln_file() + ".tmp", "w") as f:
            json.dump({"seg": LN["seg"]}, f, separators=(",", ":"))
        os.replace(_ln_file() + ".tmp", _ln_file())
        LN["wrote"] = time.monotonic()
    except OSError as _qe:
        log_quiet("lastnight.save", _qe)


def ln_sees():
    """can MoveEye see anybody now? (detection on, the camera delivers, not in the simulation: there the diary is off, 410)"""
    st = str(STATE.get("source_status") or "")
    return bool(CFG["detection_on"]) and not CFG["sim_on"] and not st.startswith(("connecting", "connection lost", "failed", "tool mode"))


def ln_prev_run(prev):
    """578 run_guard_start: the last sign of life of the run before (run_state.json, once a minute) closes the last span exactly"""
    try:
        end, clean = float(prev["start"]) + max(0, int(prev.get("up") or 0)), bool(prev.get("clean"))
    except (TypeError, KeyError, ValueError):
        return
    with LN["lock"]:
        seg = _ln_segs()
        if seg and seg[-1][0] <= end <= time.time() and end - seg[-1][1] <= LN_WRITE_S + 120:
            seg[-1][1] = max(seg[-1][1], end); seg[-1][5] = "clean" if clean else "cut"


def ln_mark(now=None, flags=None):
    """one look (every 20 s): the span goes on while nothing changed"""
    now = time.time() if now is None else now
    fl = [int(bool(x)) for x in (flags or (is_armed(), ln_sees(), CFG["diary_on"]))]
    with LN["lock"]:
        seg = _ln_segs()
        if seg and now < seg[-1][1] - 1:                       # the clock is behind (a Pi without a clock battery waits for the time from the internet)
            if time.monotonic() - LN["m0"] < 600:
                return
            seg[:] = [s for s in seg if s[0] < now]            # it stays like this: the clock was wrong before
            if seg:
                seg[-1][1] = min(seg[-1][1], now)
        if seg and seg[-1][2:5] == fl and now - seg[-1][1] <= LN_JOIN_S:
            seg[-1][1] = round(now, 1); seg[-1][5] = ""; new = False
        else:
            if seg and now - seg[-1][1] <= LN_JOIN_S:
                seg[-1][1] = round(now, 1); seg[-1][5] = ""
            seg.append([round(now, 1), round(now, 1)] + fl + [""]); new = True
            seg[:] = [s for s in seg if s[1] > now - LN_KEEP_S][-2000:]
        if new or time.monotonic() - LN["wrote"] >= LN_WRITE_S:
            _ln_save()


def ln_start():
    """one quiet thread (from run_guard_start, 578 - not in the demo and never in the self-test)"""
    if LN["on"]:
        return
    LN["on"] = True

    def run():
        time.sleep(15)                                         # the camera needs a moment
        while True:
            try:
                ln_mark()
            except Exception as e:                             # never let this thread die
                log_quiet("lastnight.mark", e)
            time.sleep(LN_STEP_S)
    threading.Thread(target=run, daemon=True, name="lastnight").start()


# ---- spans of the night -------------------------------------------------------------------------------------------------------------------
def _ln_join(sp, gap=LN_JOIN_S):
    out = []
    for a, b in sorted(sp):
        if out and a - out[-1][1] <= gap:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def _ln_clip(sp, a, b):
    return [[max(a, x), min(b, y)] for x, y in sp if min(b, y) > max(a, x)]


def _ln_sum(sp):
    return sum(y - x for x, y in sp)


def _ln_log(a, b):
    """every line of the log between a and b as (time, text), oldest first (_tl_log joins equal lines - no good for on / off)"""
    import gzip
    out, seen = [], set()
    try:
        files = [os.path.join(log_dir(), f) for d in _tl_days(datetime.fromtimestamp(a), datetime.fromtimestamp(b)) for f in sorted(os.listdir(log_dir()))
                 if LOG_NAME_RE.match(f) and f[12:22] == d]
    except OSError:
        files = []
    for p in files + [LOG_FILE]:
        try:
            with (gzip.open(p, "rb") if p.endswith(".gz") else open(p, "rb")) as f:
                if not p.endswith(".gz"):
                    f.seek(0, 2); f.seek(max(0, f.tell() - 6 * 1024 * 1024))
                lines = f.read().decode("utf-8", "replace").splitlines()
        except (OSError, EOFError) as _qe:
            log_quiet("lastnight.log", _qe, gone_ok=True)
            continue
        for ln in lines:
            m = LOG_LINE_RE.match(ln)
            if not m or ln in seen:
                continue
            seen.add(ln)
            try:
                t = datetime.strptime(m.group(1) + " " + m.group(2), "%Y-%m-%d %H:%M:%S").timestamp()
            except ValueError:
                continue                                     # quiet: a damaged line of the log
            if a <= t < b:
                out.append((t, m.group(4)))
    out.sort(key=lambda x: x[0])
    return out


_LN_ON = re.compile(r"^Armed(?: in (\d+) s)?(?: \(schedule .*\))?$|^Armed now - alarms are active$")
_LN_BACK = re.compile(r"^Back after an unexpected end: MoveEye was off (?:for |from [\d. :]+ to (?:(\d\d)\.(\d\d)\. )?(\d\d):(\d\d) \()"
                      r"(?:(\d+) h )?(?:(\d+) min\.|less than a minute)")


def _ln_back(m, t):
    """[from, to] of the «off» span of the line «Back after an unexpected end», or None. From 5.39.0 the line names the time when it was
    back (578; it may come much later, when the clock was wrong at first), before only how long it was off"""
    h, mi = int(m.group(5) or 0), int(m.group(6) or 0)
    if not (h or mi):
        return None
    z = t - 45
    if m.group(3):
        d = datetime.fromtimestamp(t).replace(hour=int(m.group(3)), minute=int(m.group(4)), second=0, microsecond=0)
        if m.group(1):
            d = next((x for x in (d - timedelta(days=i) for i in range(3)) if (x.day, x.month) == (int(m.group(1)), int(m.group(2)))), d)
        elif d.timestamp() > t:
            d -= timedelta(days=1)
        z = d.timestamp()
    return [z - 3600 * h - 60 * mi, z]


def ln_from_log(a, b):
    """protection and «off» spans before the marker existed: (protection, off) - read from the log and the values every 10 minutes"""
    prot, off, on, since, first = [], [], None, a, None
    for t, tx in _ln_log(a - 3 * 86400, b):
        m = _LN_ON.match(tx)
        if m:
            t += float(m.group(1) or 0); new = True
        elif tx.startswith(("Disarmed - no alarms", "Disarmed for the simulation")):
            new = False
        else:
            m = _LN_BACK.match(tx)
            x = _ln_back(m, t) if m else None
            if x:
                off.append(x + ["cut"])
            continue
        if first is None:
            first = (t, new)
        if new and not on:
            since = t
        elif not new and on:
            prot.append([since, t])
        on = new
    if on:
        prot.append([since, b])
    if first is None:
        prot = [[a, b]] if CFG["armed"] else []                # never switched in these days: as it is now
    elif not first[1]:
        prot.insert(0, [a, first[0]])                          # the first line switched it off: it was on before
    ts = [c["t"] for c in _tl_series(datetime.fromtimestamp(a - 1500), datetime.fromtimestamp(b))[0]]
    for x, y, w in zip([a - 1501] + ts, ts + [b], [""] + ["clean"] * len(ts)):   # a clean stop leaves only a hole here (10 to 20 minutes exact);
        if y - x > 1500 and not any(o[0] - 900 < y and o[1] > x for o in off):   # no value at all = it did not run (a new device, another card)
            off.append([max(a, x), y, w])
    return _ln_clip(_ln_join(prot), a, b), [[max(a, x), min(b, y), w] for x, y, w in off if min(b, y) > max(a, x)]


def ln_spans(a, b):
    """what is known about the time a … b: protection on, off (with the reason), without diary, without a view"""
    with LN["lock"]:
        seg = [list(s) for s in _ln_segs()]
    r = {"prot": [], "off": [], "nodiary": [], "blind": []}
    t0 = min(b, max(a, seg[0][0])) if seg else b
    if t0 - a > 60:                                            # before the first look of the marker
        r["prot"], r["off"] = ln_from_log(a, t0)
        if not CFG["diary_on"]:
            r["nodiary"].append([a, t0])
    for i, s in enumerate(seg):
        for k, v in (("prot", s[2]), ("blind", not s[3]), ("nodiary", not s[4])):
            if v:
                r[k].append([s[0], s[1]])
        if i and s[0] - seg[i - 1][1] >= LN_GAP_S:
            r["off"].append([seg[i - 1][1], s[0], seg[i - 1][5]])
    if seg and b - seg[-1][1] >= LN_GAP_S and LN["on"]:
        r["off"].append([seg[-1][1], b, seg[-1][5]])
    for k in ("prot", "nodiary", "blind"):
        r[k] = _ln_clip(_ln_join(r[k]), a, b)
    r["off"] = [o for o in ([max(a, x), min(b, y), w] for x, y, w in sorted(r["off"])) if o[1] - o[0] >= LN_GAP_S]
    r["prot"] = _ln_minus(r["prot"], r["off"])
    return r


def _ln_minus(sp, off):
    for o in off:
        sp = [p for x, y in sp for p in ([x, min(y, o[0])], [max(x, o[1]), y]) if p[1] > p[0]]
    return sp


# ---- who and what ---------------------------------------------------------------------------------------------------------------------------
def ln_alarms(a, b):
    """the real alarms, oldest first: {t, ev, status, msg, title}. Messages (065) + alarm tracks (180: persons, also without a push channel);
    not the simulation, not the test inbox. The same visit (up to 2 minutes apart) = one alarm."""
    raw = []
    for m in msglog_list(MSGLOG_MAX):
        t = float(m.get("t") or 0)
        if a <= t < b + 60 and m.get("ev") in LN_ALARM_EV and m.get("status") in ("sent", "failed", "none") \
                and "[SIM]" not in str(m.get("title")) and "Simulator" not in str(m.get("where")):
            raw.append({"t": t, "ev": m["ev"], "status": m["status"], "msg": m.get("id") if m.get("img") else "", "title": str(m.get("title") or "")})
    for x in alarm_tracks_list():
        if a <= float(x["t"]) < b and not x.get("sim"):
            raw.append({"t": float(x["t"]), "ev": x.get("kind") or "person", "status": "", "msg": "", "title": ""})
    out = []
    for x in sorted(raw, key=lambda r: r["t"]):
        y = next((o for o in out if o["ev"] == x["ev"] and x["t"] - o["last"] <= 120), None)
        if y is None:
            out.append(dict(x, last=x["t"])); continue
        y["last"] = x["t"]
        for k in ("msg", "title"):
            y[k] = y[k] or x[k]
        y["status"] = max(y["status"], x["status"], key=("", "none", "failed", "sent").index)
    return out


def ln_visits(a, b):
    sight_load()
    sa, sb = (datetime.fromtimestamp(x).isoformat(timespec="seconds") for x in (a, b))
    with SIGHT_LOCK:
        lst = [dict(e) for e in SIGHT["list"] if sa <= e["start"] < sb]
    for e in lst:
        e["t"] = datetime.fromisoformat(e["start"]).timestamp()
    return sorted(lst, key=lambda e: e["t"])


def _ln_hm(t):
    return datetime.fromtimestamp(t).strftime("%H:%M")


def ln_dur(sec):
    m = max(1, int(round(sec / 60.0)))
    return f"{m} min" if m < 60 else f"{m // 60} h" + (f" {m % 60} min" if m % 60 else "")


def ln_one(label, lang):
    """«ein Fuchs», «eine Person» … (an unknown species: its name without an article)"""
    x = LN_ART.get(label)
    return x[("en", "de", "fr", "it", "rm").index(lang)] if x else tr_trigger(label, lang).split(" (")[0]


def ln_name(label, lang):
    return tr({"warm": "thermal", "noise": "noise"}.get(label, label), lang).split(" (")[0]


def ln_seen(vis, lang, most=1):
    """«ein Fuchs um 03:12» - up to «most» visits with their time, more of them counted («2 Personen, 5 Tiere»)"""
    if len(vis) <= most:
        return ", ".join(trf("{what} at {t}", lang, what=ln_one(e["label"], lang), t=_ln_hm(e["t"])) for e in vis)
    n, out = {}, []
    for e in vis:
        k = e["kind"] if e["kind"] in ("person", "animal", "warm", "noise") else "object"
        n.setdefault(k, []).append(e)
    for k, one, many in (("person", None, "{n} persons"), ("animal", None, "{n} animals"), ("warm", None, "{n} × something warm"),
                         ("noise", None, "{n} noises"), ("object", None, "{n} things")):
        g = n.get(k) or []
        if len(g) == 1:
            out.append(ln_one(g[0]["label"], lang))
        elif g:
            out.append(trf(many, lang, n=len(g)))
    return ", ".join(out)


def _ln_ranges(sp, lang):
    tx = [trf("{a} to {b}", lang, a=_ln_hm(x), b=_ln_hm(y)) for x, y in sp]
    return ", ".join(tx[:3]) + (" …" if len(tx) > 3 else "")


def _ln_big(s):
    return s[:1].upper() + s[1:]


def ln_satz(d, lang):
    """the sentence of the night: {kind, icon, tone, title, sub} from the collected facts d (see ln_build)"""
    T = lambda _t, **k: trf(_t, lang, **k)
    sp, al, vis, win = d["sp"], d["alarms"], d["visits"], max(1.0, d["b"] - d["a"])
    prot_s, seen = _ln_sum(sp["prot"]), ln_seen(vis, lang, 3)
    off = [T("MoveEye was off for {dur}", dur=ln_dur(y - x)) + " (" + _ln_ranges([[x, y]], lang) + ")." for x, y, _w in sp["off"]]
    long_ = {k: [s for s in sp[k] if s[1] - s[0] >= LN_GAP_S] for k in ("nodiary", "blind")}
    why = []
    if long_["nodiary"]:
        why.append(T("The diary was off ({r}).", r=_ln_ranges(long_["nodiary"], lang)))
    if long_["blind"]:
        why.append(T("The camera or the detection was off ({r}).", r=_ln_ranges(long_["blind"], lang)))
    # persons before the protection was on are usually the owner: named, but they do not make the night restless
    inside = [e for e in vis if e["label"] != "person" or any(x - 60 <= e["t"] <= y for x, y in sp["prot"])]
    before = [e for e in vis if e not in inside]
    wo = [T("Seen without protection: {s}.", s=ln_seen(before, lang, 2))] if before else []
    if al:
        x = al[0]; e = d["pic_e"]
        what = {"person": ln_one("person", lang), "warm": ln_one("warm", lang), "noise": ln_one("noise", lang)}.get(x["ev"], "")
        sub = []
        if not what and x["title"]:
            sub.append(re.sub(r"^[^\w]+", "", x["title"]).rstrip(".") + ".")
        if e and e.get("dur"):
            sub.append(T("{n} s in the picture.", n=e["dur"]))
        sub.append(T({"sent": "Message sent.", "failed": "The message did not go out at once."}.get(x["status"], "No message sent.")))
        if len(al) > 1:
            sub.append(T("Then {n} more alarms." if len(al) > 2 else "Then one more alarm.", n=len(al) - 1))
        return {"kind": "alarm", "icon": "alarm", "tone": "red", "title": T("Alarm at {t}", t=_ln_hm(x["t"])) + (", " + what if what else ""),
                "sub": " ".join(sub + off + why)}
    if sp["off"]:
        x, y, w = max(sp["off"], key=lambda o: o[1] - o[0])
        if len(sp["off"]) == 1:
            sub = [_ln_ranges([[x, y]], lang) + (", " + T("switched off." if w == "clean" else "power gone or crash.") if w else ".")]
        else:
            sub = [_ln_ranges([o[:2] for o in sp["off"]], lang) + "."]
        sub.append(T("What happened then is missing."))
        if win - sum(o[1] - o[0] for o in sp["off"]) < 900:    # the whole night: nothing more to say
            pass
        elif prot_s < 60:
            sub.append(T("Protection was not on.") + (" " + T("Seen: {s}.", s=seen) if seen else ""))
        elif why:
            sub += why + ([T("Seen: {s}.", s=seen)] if seen else [])
        elif any(e["label"] == "person" for e in inside):
            sub.append(T("No alarm. Seen: {s}.", s=seen))
        else:
            sub.append(T("Otherwise quiet, {s}.", s=ln_seen(inside, lang, 3) or T("nothing seen"))); sub += wo
        return {"kind": "off", "icon": "power", "tone": "org", "title": T("MoveEye was off for {dur}", dur=ln_dur(sum(o[1] - o[0] for o in sp["off"]))), "sub": " ".join(sub)}
    if prot_s < 60 and not (d["part"] and CFG["armed"]):
        now_ = d["part"]
        sub = [T("As of {t}.", t=_ln_hm(d["b"]))] if now_ else []
        sub.append(T("There was no alarm."))
        sub.append(T("Seen: {s}.", s=seen) if seen else ("" if why else T("Nobody seen.")))
        return {"kind": "unarmed", "icon": "shield", "tone": "org", "title": T("Protection is not on") if now_ else T("Protection was not on"), "sub": " ".join(x for x in sub + why if x)}
    if max(_ln_sum(long_["nodiary"]), _ln_sum(long_["blind"])) >= win / 2:
        if _ln_sum(long_["nodiary"]) >= win / 2:
            sub = T("The diary is off. So MoveEye does not know who was there.") if not CFG["diary_on"] else T("The diary was off. So MoveEye does not know who was there.")
        else:
            sub = T("The camera or the detection was off. So MoveEye does not know who was there.")
        return {"kind": "nodata", "icon": "diary", "tone": "gry", "title": T("Nothing known about this night"), "sub": sub + (" " + T("Seen: {s}.", s=seen) if seen else ""),
                "diary": not CFG["diary_on"]}
    if why or prot_s < win / 2 and not d["part"]:
        sub = [T("Protection was on from {r}.", r=_ln_ranges(sp["prot"], lang))] + why + [T("Seen: {s}.", s=seen) if seen else T("Nobody seen.")]
        return {"kind": "partly", "icon": "shield", "tone": "org", "title": T("Not watched all night"), "sub": " ".join(sub)}
    pers = [e for e in inside if e["label"] == "person"]
    s1 = ln_seen(inside, lang, 1)
    sub = [T("Protection was on from {r}.", r=_ln_ranges(sp["prot"], lang))]
    if d["part"]:
        sub = [T("As of {t}.", t=_ln_hm(d["b"])), T("Protection is on.") if is_armed() else (T("Protection is just starting.") if CFG["armed"] else T("Protection is not on."))]
    if pers:
        return {"kind": "seen", "icon": "moon" if d["part"] else "ok", "tone": "gry", "title": T("No alarm, {s}", s=s1), "sub": " ".join(sub + wo)}
    head = T("Quiet so far") if d["part"] else T("Quiet night")
    if s1:
        head += ", " + s1
    elif not before and not d["part"]:
        head = T("Quiet night, nothing seen")
    return {"kind": "quiet", "icon": "moon" if d["part"] else "ok", "tone": "gry" if d["part"] else "grn", "title": head, "sub": " ".join(sub + wo), "more": " ".join(wo)}


# ---- facts and the sentence for the night report (090, 066): also without the data zip ---------------------------------------------------------
def ln_facts(a, b, part):
    """the facts of the night a … b for ln_satz() - one source for the page, the window and the night report"""
    return {"a": a, "b": b, "part": part, "sp": ln_spans(a, b), "alarms": ln_alarms(a, b), "visits": ln_visits(a, b), "pic_e": None}


def ln_report_satz(start, end, a, b, lang):
    """the night report (090 report_build, 066 alx_morning) without a sighting: the sentence of «Letzte Nacht», when the night was not simply quiet
    (diary off, protection not on, MoveEye off …); "" = quiet, the report keeps its own sentence. start / end: the night on the clock of the
    report (simulator: its clock), a / b: the same in real time (ISO).
    A night before the first look of the marker (day view of an old day): nothing is known, the report stays as it was"""
    with LN["lock"]:
        seg = _ln_segs()
        if not seg or seg[0][0] >= datetime.fromisoformat(b).timestamp():
            return ""
    span = (int(CFG["report_hour"]) - int(CFG["report_from"])) % 24 or 24
    d = ln_facts(datetime.fromisoformat(a).timestamp(), datetime.fromisoformat(b).timestamp(), end < start + timedelta(hours=span))
    st = ln_satz(d, lang)
    return "" if st["kind"] in ("quiet", "seen") else (st["title"] + ". " + st["sub"]).strip()


# ---- everything for the page and the window ---------------------------------------------------------------------------------------------------
# (program text in the data zip, docs/regeln/Versionierung.md «Zusatzdatei»: only the page and the window use it, without the zip both are missing)
LN_BUILD_PY = r'''def ln_report(end, lang):
    """the tile «Nachtbericht»: (short line, text of the report that went out this morning or "")"""
    h = f"{int(CFG['report_hour']) % 24:02d}:00"
    L = STATE.get("report_last") or {}
    try:
        t = datetime.fromisoformat(L["t"]).timestamp() if L.get("t") else 0.0
    except ValueError:
        t = 0.0                                              # quiet: no usable time - as if none was sent
    if t >= end - 60 and L.get("sent"):
        return trf("came at {t}", lang, t=_ln_hm(t)), str(L.get("text") or "")
    if time.time() < end + 60:
        return (trf("comes at {t}", lang, t=h) if CFG["report_on"] else tr("is switched off", lang)), ""
    for t, tx in reversed(_ln_log(end - 60, time.time())):       # after a restart the last report is only in the log
        if tx.startswith("Night report sent"):
            return trf("came at {t}", lang, t=_ln_hm(t)), ""
    return tr("not sent" if CFG["report_on"] else "is switched off", lang), ""


def ln_build(now=None, lang=None, admin=True):
    """the night (report_window: until midnight the last one, then the one so far, after the report hour the finished one) for page and window"""
    L = norm_lang(lang) if lang else cur_lang()
    now = now or datetime.now()
    s_, e_ = report_window(now)
    span = (int(CFG["report_hour"]) - int(CFG["report_from"])) % 24 or 24
    full = s_ + timedelta(hours=span)
    a, b, z = s_.timestamp(), e_.timestamp(), full.timestamp()
    d = ln_facts(a, b, now < full)
    vis, al = d["visits"], d["alarms"]
    try:
        recs = _tl_recordings(s_, e_)
    except Exception as ex:
        log_quiet("lastnight.recordings", ex); recs = []
    pic, btn = None, None
    if al:
        x = al[0]
        near = [e for e in vis if e["t"] - 60 <= x["t"] <= e["t"] + (e.get("dur") or 0) + 60 and (e["label"] == x["ev"] or x["ev"] in ("tamper", "warm"))]
        e = d["pic_e"] = next((e for e in near if e.get("img")), near[0] if near else None)
        r = sorted((r for r in recs if r["t"] - 60 <= x["t"] <= r["t"] + (r.get("dur") or 0) + 60), key=lambda r: (r["kind"] != "video", abs(r["t"] - x["t"])))
        if e and e.get("img"):
            pic = {"src": "/diary/img/" + urllib.parse.quote(e["img"]), "file": os.path.join(diary_dir(), e["img"])}
        elif r:
            pic = {"src": "/rec/thumb/" + urllib.parse.quote(r[0]["name"]), "file": rec_path(r[0]["name"]) if r[0]["kind"] == "image" else ""}
        elif x["msg"] and admin:                               # (the messages are for the administrator)
            pic = {"src": "/api/messages/img/" + x["msg"], "file": msglog_img(x["msg"])}
        if pic:
            pic.update(t=_ln_hm(x["t"]), alarm=True)
        if r:
            btn = {"href": "/recordings?open=" + urllib.parse.quote(r[0]["name"]) + "&day=" + datetime.fromtimestamp(r[0]["t"]).strftime("%Y-%m-%d")}
    st = ln_satz(d, L)
    if st["kind"] in ("quiet", "seen"):
        c = [e for e in vis if e.get("img") and (e["label"] != "person" or any(x - 60 <= e["t"] <= y for x, y in d["sp"]["prot"]))]
        if c:
            e = max(c, key=lambda e: (e["label"] == "person", e.get("conf") or 0))
            pic = {"src": "/diary/img/" + urllib.parse.quote(e["img"]), "file": os.path.join(diary_dir(), e["img"]), "t": _ln_hm(e["t"]), "alarm": False}
    clim, wx = _tl_series(s_, e_)
    bats = [c["bat"] for c in clim if c.get("bat") is not None]
    temps = [c["temp"] for c in clim if c.get("temp") is not None] or [w["temp"] for w in wx if w.get("temp") is not None]
    X = lambda t: round(max(0.0, min(1.0, (t - a) / (z - a))), 4)
    dots = [{"x": X(v["t"]), "k": "alarm", "t": _ln_hm(v["t"]), "n": tr("Alarm", L)} for v in al]
    for e in vis:
        k = e["kind"] if e["kind"] in ("person", "animal") else ""
        if k and not (k == "person" and any(abs(e["t"] - v["t"]) <= (e.get("dur") or 0) + 120 for v in al if v["ev"] == "person")):
            dots.append({"x": X(e["t"]), "k": k, "t": _ln_hm(e["t"]), "n": ln_name(e["label"], L)})
    hrs = [s_ + timedelta(hours=i) for i in range(span + 1)]
    step = 2 if span <= 14 else 4
    ticks = [{"x": round(i / span, 4), "h": h.strftime("%H")} for i, h in enumerate(hrs) if i == span or (i % step == 0 and span - i >= step)]
    ani = sum(1 for e in vis if e["kind"] == "animal")
    vid, img = sum(1 for r in recs if r["kind"] == "video"), sum(1 for r in recs if r["kind"] != "video")
    rep, rtext = ln_report(z, L)
    wd = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
    days = trf("{a} to {b} (night)", L, a=tr(wd[s_.weekday()], L), b=tr(wd[full.weekday()], L))
    return {"ok": True, "part": d["part"], "night": days, "span": trf("{a} to {b} o'clock", L, a=s_.strftime("%H"), b=full.strftime("%H")),
            "st": st, "pic": pic, "rec": btn, "admin": bool(admin), "alarms": len(al),
            "bat": [round(bats[0]), round(bats[-1])] if bats else None, "temp": round(min(temps)) if temps else None,
            "band": {"prot": [[X(x), X(y)] for x, y in d["sp"]["prot"]], "off": [[X(x), X(y)] for x, y, _w in d["sp"]["off"]],
                     "now": X(b) if d["part"] else None, "dots": sorted(dots, key=lambda q: q["x"]), "ticks": ticks},
            "tiles": {"report": rep, "diary": tr("is switched off", L) if not CFG["diary_on"] and not ani else (trf("{n} animals", L, n=ani) if ani > 1 else (trf("{n} animal", L, n=1) if ani else tr("no animal", L))),
                      "tl": tr("everything in order", L), "log": tr("all entries", L), "msgs": tr("Messages to the phone", L),
                      "rec": trf("{n} videos" if vid > 1 else "{n} video", L, n=vid) if vid else (trf("{n} pictures" if img > 1 else "{n} picture", L, n=img) if img else tr("none this night", L))},
            "report": rtext}
'''
zd_exec(LN_BUILD_PY and "\n" * 432 + LN_BUILD_PY, "639zzzzzzzzzzzzzzx_letzte_nacht.py")


# ---- addresses --------------------------------------------------------------------------------------------------------------------------------
def _ln_routes(app, reply, body):
    from flask import request, Response, g as g_

    @app.route("/lastnight")
    def lastnight_page():
        return Response(ln_page_html(), mimetype="text/html")

    @app.route("/api/lastnight")
    def api_lastnight():
        if not LN_BUILD_PY:                                    # without the data zip the page itself says what is missing
            return reply({"ok": False}, 503)
        r = ln_build(lang=request.args.get("lang"), admin=getattr(g_, "role", "admin") == "admin")
        if r["pic"]:
            r["pic"] = {k: v for k, v in r["pic"].items() if k != "file"}          # no path of the device in the answer
        return reply(r)


ROUTE_HOOKS.append(_ln_routes)
