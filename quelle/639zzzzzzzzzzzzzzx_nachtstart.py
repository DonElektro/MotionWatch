#@ MoveEye – Teil 639zzzzzzzzzzzzzzx: «Heute Nacht bewachen» zeigt auch Feuer und Nachtwetter (Besitzer 25.12.2026) – nach dem Antippen ein Fenster: Schutz mit Countdown, «Vor dem Schlafen» (ist das Feuer aus? wie wird die Nacht?), was noch fehlt, was eingeschaltet wurde. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: erkennung, web, fenster, programm
#@ Einstieg: ns_reply() (Route /api/night, 550), ns_tk_open() (App._night, 570), ns_state(), ns_fire(), ns_weather(), ns_again(),
#@   _639zzzzzzzzzzzzzzx_routes() (ROUTE_HOOKS: /api/nachtstart), _ra_639zzzzzzzzzzzzzzx() (ROLE_HOOKS), _pf_ns() (PAGE_FILTERS), window.mwNachtstart (Seite)
#@ Überschreibt: –
#@ Startet: – (ein Faden «nachtstart» nur nach dem Antippen)
#@ Tests: werkzeuge/nachtstart_test.py, nachtstart_selftest
#@ Entscheide: Nachtstart mit Feuer und Wetter, Skizze Variante A (Besitzer 25.12.2026, 11:13 und 11:50, Codewort)
# ----------------------------------------------------------------------------
# Entscheide des Besitzers (25.12.2026, 11:50): zwei kurze Zeilen für Feuer und Wetter · der Schutz startet immer sofort, Feuer und
#   Wetter halten ihn nie auf · Warnung bei Regen, Frost und Böen ab 50 km/h · Person im Bild: letzte Messung mit Uhrzeit und
#   «Nochmals prüfen» · Hinweis zur Glut unter der Asche immer dabei · Wetter schaltet sich nie von selbst ein.
# Darum:
#   * night_guard() (130) läuft unverändert zuerst und ganz durch; dieser Teil kommt erst danach, jeder Schritt mit eigenem try.
#   * Von Hand «Nochmals prüfen» (Besitzer 25.12.2026, haupt-7): der Kopf darf auch unter NS_MIN_S und bei laufendem Schutz hin und zurück;
#     Alarm, Person, Referenz-Scan, Transport und Servo-Sperre gehen vor. Eigene Fahrt = kein Wärme-Alarm (glut_own_warm, 639zzzw).
#   * Feuer: eigener Faden. Der Kopf fährt von selbst nur, wenn mindestens NS_MIN_S Countdown übrig sind und kein Referenz-Scan läuft; NS_BACK_S vor
#     dem Ende bricht die Prüfung ab (glut_check(until=…), 639zzzw), damit der Kopf zurück ist. Jemand im Bild: neuer Versuch alle
#     NS_TRY_S bis zu dieser Grenze.
#   * «Feuer ist aus» steht nur da, wenn in DIESEM Lauf gemessen wurde (GLUT["good"], Zeit ab dem Antippen); eine ältere Messung heisst
#     «Zuletzt 21:50: …» ohne grünes Zeichen.
#   * Wetter: nur Gespeichertes lesen (kein Abruf, kein Einschalten): Simulator → Wetter-Seite (639zzzzzzzzzzw) → Tagesübersicht (060).
#     «Nacht wird trocken» nur, wenn für jede Stunde bis zum Ende der Nacht Werte da sind.
# ----------------------------------------------------------------------------
NS_MIN_S, NS_BACK_S, NS_TRY_S, NS_FIRST_S = 45.0, 12.0, 2.0, 1.0
NS_HAND_S = 24.0                                          # «Nochmals prüfen»: so long for the way there and the pictures (+ 0.8 s rest + 10 s back)
NS_GUST, NS_OLD_S = 50, 4 * 3600
NS = {"lock": threading.Lock(), "run": 0, "phase": "", "why": "", "t0": 0.0, "total": 0.0, "at": 0.0}
NS_RAIN = frozenset(list(range(51, 68)) + [80, 81, 82, 95, 96, 99])
NS_SNOW = frozenset(list(range(71, 78)) + [85, 86])


def _ns_hm(t):
    """22:14 - with the date when it was not today"""
    a = datetime.fromtimestamp(t)
    return ("" if a.date() == datetime.now().date() else a.strftime("%d.%m. ")) + a.strftime("%H:%M")


# ---- the fire --------------------------------------------------------------------------------------------------------------------
def ns_block(now=None, hand=False):
    """hand: the owner tapped «Nochmals prüfen» himself - then also below NS_MIN_S and while the protection is on (25.12.2026); why the fire cannot be measured now: "" = it can, "person" / "alarm" = try again in a moment, other codes = not in this run"""
    now = time.time() if now is None else now
    if not str(CFG.get("thermal_source") or ""):
        return "nothermal"
    if not glut_taught():
        return "nospot"
    if STATE.get("persons"):
        return "person"                                  # also when the head already looks there: somebody may stand in front of the fire
    if glut_at_spot(CFG["glut_spot"]):
        return ""                                        # nothing has to move
    if not hand and (not CFG.get("armed") or ARM["at"] - now < NS_MIN_S):
        return "short"
    if REFSCAN["busy"] or (globals().get("PLACE") or {}).get("busy"):
        return "scan"
    if glut_transport() or servo_blocked():
        return "servo"
    return "alarm" if glut_alarm_now() or KOPF.get("glance") or KOPF.get("back") else ""


def _ns_worker(run, hand=False):
    time.sleep(NS_FIRST_S)
    why = ""
    try:
        while NS["run"] == run:
            why = ns_block(hand=hand)
            if not why:
                NS.update(phase="check", why="")
                moving = not glut_at_spot(CFG["glut_spot"])
                r = glut_check("Guard tonight", until=0.0 if not moving else time.time() + NS_HAND_S if hand else ARM["at"] - NS_BACK_S)
                if NS["run"] != run:
                    return
                if STATE.get("persons"):
                    why = "person"
                elif r["kind"] != "err":
                    why = ""; return
                elif re.match(r"(No|The|This) thermal", r.get("err") or ""):
                    why = "nothermal"; return
                else:
                    why = ns_block(hand=hand) or "alarm"
                    if why in ("alarm", "short") and str(r.get("err")).startswith("An alarm") and not (
                            STATE.get("tracking") or KOPF.get("alarm") or KOPF.get("tamper") or KOPF.get("turn_req")):
                        why = "person"                   # somebody was in the picture only for a moment: that stopped the head
            if why not in ("person", "alarm") or not CFG.get("armed") or ARM["at"] - time.time() < NS_MIN_S + NS_TRY_S:
                return
            NS.update(phase="wait", why=why)
            time.sleep(NS_TRY_S)
    except Exception as e:
        why = why or "servo"
        log_quiet("nachtstart.fire", e)
    finally:
        if NS["run"] == run:
            NS.update(phase="", why=why)


def ns_begin(again=False):
    """the check of the fire in its own thread; never raises (the protection has already started)"""
    try:
        with NS["lock"]:
            NS["run"] += 1; run = NS["run"]
            now = time.time()
            NS.update(phase="wait", why="", t0=now)
            if not again:
                NS.update(at=ARM["at"], total=max(0.0, ARM["at"] - now))
            why = ns_block(now, again)
            NS.update(why=why)
            if why not in ("", "person", "alarm"):       # nothing to wait for: say so at once
                NS.update(phase="")
                return
        threading.Thread(target=_ns_worker, args=(run, again), daemon=True, name="nachtstart").start()
    except Exception as e:
        NS.update(phase="", why="servo")
        log_quiet("nachtstart.begin", e)


def ns_again(lang=None):
    """«Nochmals prüfen» -> (ok, text): the owner wants it - the head may drive below 45 s and while the protection is on (the camera looks
    away for at most about 36 s); an alarm, a person, a reference scan, the transport mode and a servo lock still come first"""
    if NS["phase"]:
        return True, ""
    why = ns_block(hand=True)
    if not why or why in ("person", "alarm") and CFG.get("armed") and ARM["at"] - time.time() >= NS_MIN_S:
        ns_begin(again=True)
        return True, tr("The camera looks at the fire for a moment, then back.", lang) if not why and is_armed() else ""
    return False, tr({"person": "Someone is in the picture", "alarm": "An alarm comes first - try again in a moment.", "scan": "The reference scan has the head - try again in a moment.",
                      "nothermal": "No thermal picture", "nospot": "No fire spot remembered"}.get(why, "The head does not move now (transport mode, emergency stop or servo fault)."), lang)


def _ns_last(L):
    """«Last 21:50: at most 34 °C» of the last good measurement -> (text, still hot) or ("", False)"""
    g = GLUT.get("good")
    if not g:
        return "", False
    t = glut_temp_txt(g["max"], g.get("over"))
    return trf("Last {hm}", L, hm=_ns_hm(g["t"])) + ": " + trf("at most {t}" if g["kind"] == "out" else "embers still {t}", L, t=t), g["kind"] != "out"


def ns_fire(L=None):
    """the row of the fire: {k, title, sub, mark: ok / warn / none, again}"""
    def row(k, title, sub, mark="none", again=False):
        return {"k": k, "title": title, "sub": sub, "mark": mark, "again": again}
    if NS["phase"] == "check" or NS["phase"] == "wait" and not NS["why"]:
        return row("busy", tr("Checking the fire …", L), tr("The head looks at the fire spot for a moment", L))
    look = tr("Please look yourself", L)
    g, why = GLUT.get("good"), NS["why"]
    last, hot = _ns_last(L)
    if not why and g and g["t"] >= NS["t0"]:             # measured in this run - the only way to «out»
        t = glut_temp_txt(g["max"], g.get("over"))
        if g["kind"] == "out":
            return row("out", tr("The fire is out", L), trf("at most {t}, measured {hm}", L, t=t, hm=_ns_hm(g["t"])), "ok")
        return row("glow", trf("Embers still {t}", L, t=t), tr("More water, stir", L), "warn", True)
    mark = "warn" if hot else "none"
    if why == "nothermal":
        return row(why, tr("No thermal picture", L), last or look, mark)
    if why == "nospot":
        return row(why, tr("No fire spot remembered", L), tr("Remember it while the fire burns", L))
    if why == "person":
        return row(why, tr("Someone is in the picture", L), last or look, mark, True)
    return row("not", tr("Fire not checked", L), last or look, mark)


# ---- the weather of the night (only what is stored) ---------------------------------------------------------------------------------
def ns_wx_eval(hours, now, end):
    """[(epoch, °C, mm of the hour before, weather code, gusts km/h)] -> {rain: (kind, epoch) / None, tmin, gust}, or None when an hour
    of the night is missing (then nothing may be promised)"""
    hrs = sorted(h for h in hours if now < h[0] < end + 3600)
    if not hrs or hrs[0][0] > now + 3600 or hrs[-1][0] < end or any(b[0] - a[0] > 3600 for a, b in zip(hrs, hrs[1:])):
        return None
    if any(not isinstance(v, (int, float)) for h in hrs for v in (h[1], h[2], h[4])):
        return None
    rain = None
    for e, _t, mm, code, _g in hrs:
        if mm > 0 or code in NS_RAIN or code in NS_SNOW:  # the sum belongs to the hour before
            rain = ("snow" if code in NS_SNOW else "rain", e - 3600)
            break
    return {"rain": rain, "tmin": min(h[1] for h in hrs), "gust": max(h[4] for h in hrs)}


def _ns_wx_page():
    """the forecast of the weather page (639zzzzzzzzzzw) -> (hours, fetched at)"""
    fc = wx_fc()
    got = float(fc.get("got") or 0)
    H = [(e, r.get("temperature_2m"), r.get("precipitation"), r.get("weather_code"), r.get("wind_gusts_10m")) for e, r in wx_hours(fc, time.time(), 30)]
    return H, got


def _ns_wx_days():
    """the forecast of the day overview (060): the files of today and tomorrow, their time = the time of the file"""
    H, got, d0 = [], 0.0, datetime.now()
    for d in (d0, d0 + timedelta(days=1)):
        day = d.strftime("%Y-%m-%d")
        w = weather_day(day)
        if not w:
            continue
        got = max(got, os.path.getmtime(os.path.join(weather_dir(), day + ".json")))
        for hh, v in (w.get("hourly") or {}).items():
            H.append((datetime.strptime(day + hh, "%Y-%m-%d%H").timestamp(), v[0], v[1], v[3], v[4]))
    return H, got


def ns_wx_on():
    """the sources the owner has switched on - nothing here ever switches one on"""
    out = []
    try:
        if wx_cfg()["on"]:
            out.append(_ns_wx_page)
    except NameError:
        pass                                             # quiet: no weather page without the extra ZIP
    if CFG.get("weather_on") or (CFG.get("storm_on") and CFG.get("storm_forecast")):
        out.append(_ns_wx_days)
    return out


def ns_weather(L=None):
    """the row of the weather: {k, title, sub, mark, rain, go}"""
    def row(k, title, sub, mark="none", rain=False, go=""):
        return {"k": k, "title": title, "sub": sub, "mark": mark, "rain": rain, "go": go}

    def deg(v):
        n = int(round(v))
        return ("−%d °C" % -n) if n < 0 else "%d °C" % n
    low = lambda s: s[:1].lower() + s[1:]
    sf = sim_forecast() if simval_live() else None
    if sf:                                               # the scene has one weather for the whole night, no hours
        kind = sf.get("weather") if sf.get("weather") in ("rain", "snow") else ""
        e, when, got, off = {"rain": (kind, 0) if kind else None, "tmin": sf.get("tmin"), "gust": sf.get("gust_kmh")}, "", time.time(), False
    else:
        src = ns_wx_on()
        if not src:
            return row("off", tr("Weather is off", L), tr("switch it on under Weather", L), go="/wetter")
        off = (STATE.get("net") or {}).get("online") is False or bool(sim_net_down())
        now = time.time(); end = night_end_ts(datetime.now()); e, got = None, 0.0
        for f in src:
            try:
                H, got = f()
                e = ns_wx_eval(H, now, end) if got else None
            except Exception as x:
                log_quiet("nachtstart.weather", x)
            if e:
                break
        if not e:
            return row("none", tr("No weather stored", L), low(tr("No internet", L)) if off else tr("not loaded yet", L))
        when = datetime.fromtimestamp(max(e["rain"][1], now - now % 3600)).strftime("%H:%M") if e["rain"] else ""
    num = lambda v: isinstance(v, (int, float))
    frost, storm = num(e["tmin"]) and round(e["tmin"]) <= 0, num(e["gust"]) and round(e["gust"]) >= NS_GUST
    r = e["rain"]
    wet = "" if not r else (trf("Rain from {hm}" if r[0] == "rain" else "Snow from {hm}", L, hm=when) if when else
                            tr("Rain at night" if r[0] == "rain" else "Snow at night", L))
    tmin = [trf("lowest {t}", L, t=deg(e["tmin"]))] if num(e["tmin"]) else []
    gust = [trf("gusts up to {v} km/h", L, v=int(round(e["gust"])))] if num(e["gust"]) else []
    bad = bool(r or frost or storm)
    if off or time.time() - got > NS_OLD_S:              # an old forecast: its time on top, never a green tick; a warning stays a warning
        sub = ", ".join([wet or low(tr("dry", L))] + tmin + (gust if storm else []))
        return row("old", trf("Weather of {hm}", L, hm=_ns_hm(got)), sub + (" · " + low(tr("No internet", L)) if off else ""), "warn" if bad else "none", bool(r))
    title = wet or (tr("Strong gusts", L) if storm else tr("Frost at night", L) if frost else tr("The night stays dry", L))
    return row("bad" if bad else "dry", title, ", ".join(tmin + gust), "warn" if bad else "ok", bool(r))


# ---- the whole state for the page and the Pi window ------------------------------------------------------------------------------------
def ns_hero(L=None):
    now = time.time()
    until = trf("Guard until {hm}.", L, hm="%02d:00" % (int(CFG["report_hour"]) % 24))
    left = max(0.0, ARM["at"] - now)
    if not CFG.get("armed"):
        return {"k": "off", "title": tr("Protection is off", L), "sub": ""}
    if left > 0:
        total = NS["total"] if ARM["at"] == NS["at"] else 0.0
        return {"k": "arming", "left": round(left, 1), "total": round(max(total, left), 1), "t": tr("Protection starts in {s} s", L),
                "title": trf("Protection starts in {s} s", L, s=math.ceil(left)), "sub": tr("Leave the area.", L) + " " + until,
                "then": tr("Protection is on", L), "sub2": until}
    why = [] if is_armed() else [x for x in wr_unarmed(now) if x[0] != "arming"]
    if why or not is_armed():                            # honest: switched on, but no alarm at the moment (transport, walk test …)
        return {"k": "pause", "title": tr("Protection pauses", L), "sub": _wr_row(*why[0], L)["txt"] if why else ""}
    return {"k": "on", "title": tr("Protection is on", L), "sub": until}


def ns_state(lang=None):
    """everything the window shows; a fault in fire or weather costs only its own row"""
    L = norm_lang(lang or CFG.get("lang"))
    try:
        fire = ns_fire(L)
    except Exception as e:
        log_quiet("nachtstart.fire_row", e)
        fire = {"k": "not", "title": tr("Fire not checked", L), "sub": tr("Please look yourself", L), "mark": "none", "again": False}
    try:
        wx = ns_weather(L)
    except Exception as e:
        log_quiet("nachtstart.weather_row", e)
        wx = {"k": "none", "title": tr("No weather stored", L), "sub": tr("not loaded yet", L), "mark": "none", "rain": False, "go": ""}
    return {"ok": True, "hero": ns_hero(L), "fire": fire, "wx": wx, "busy": bool(NS["phase"]),
            "tx": {k: tr(v, L) for k, v in NS_TX.items()}}


NS_TX = {"title": "Guard tonight", "before": "Before you sleep", "hint": "Only the surface is measured. Embers under the ash can be missed.",
         "again": "Check again", "all": "Everything switched on", "allsub": "Detection, recordings, messages …", "miss": "Still missing:", "done": "Done",
         "ok": "in order", "warn": "Attention", "none": "not checked"}


def ns_miss(r):
    """what is still missing (night_guard) as rows: «Battery 28 %» / «Connect the power supply»"""
    return [{"title": " ".join(x for x in (m.get("title"), m.get("text")) if x), "sub": m.get("tip") or ""} for m in r.get("missing") or []]


def ns_reply(r, lang=None):
    """550 /api/night: the answer of night_guard() plus the window; the protection is already on"""
    if not (isinstance(r, dict) and r.get("ok")):
        return r
    try:
        ns_begin()
        return dict(r, nacht=dict(ns_state(lang), miss=ns_miss(r)))
    except Exception as e:
        log_quiet("nachtstart.reply", e)
        return r


def _639zzzzzzzzzzzzzzx_routes(app, reply, body):
    from flask import request

    @app.route("/api/nachtstart", methods=["GET", "POST"])
    def api_nachtstart():                                # GET: the state; POST: «Nochmals prüfen»
        if request.method == "GET":
            return reply(ns_state(request.args.get("lang")))
        L = norm_lang(body().get("lang") or CFG.get("lang"))
        ok, msg = ns_again(L)
        return reply(dict(ns_state(L), done=ok, msg=msg))


ROUTE_HOOKS.append(_639zzzzzzzzzzzzzzx_routes)


def _ra_639zzzzzzzzzzzzzzx(role, path, method, d, perms=None):   # who may start the night sees its window
    if path == "/api/nachtstart":
        return role_allows(role, "/api/night", "POST", {}, perms)
    return ROLE_NEXT


ROLE_HOOKS.append(_ra_639zzzzzzzzzzzzzzx)

# ---- the page: one window in the shared shell (MWFX.panel, 639zzzzx) ----------------------------------------------------------------------
NS_CSS = r"""<style id="ns-css">
#ns-body{--n-ok:#6ee08f;--n-okb:rgba(110,224,143,.17);--n-w:#ff9a94;--n-wb:rgba(255,110,100,.2);--n-n:#b9b9c0;--n-nb:rgba(150,150,165,.2);--n-ic:#ffb469;--n-bl:#74b3ff;--n-blb:rgba(59,140,255,.2);
  --n-bar:#3b8cff;--n-tr:rgba(150,150,165,.28);--n-ln:rgba(150,150,165,.22);--n-mt:#b1b1b7;--n-bt:#38383c;color:var(--txt);font-size:16px;line-height:1.3;max-width:560px;margin:0 auto;padding:4px 2px 8px}
body.light #ns-body{--n-ok:#17692f;--n-okb:#dff3e4;--n-w:#b3261e;--n-wb:#fde3df;--n-n:#56565d;--n-nb:#ececf0;--n-ic:#b34a00;--n-bl:#1250b5;--n-blb:#e2ecfd;--n-bar:#1f6feb;--n-tr:#e4e4e9;--n-ln:#e4e4e8;--n-mt:#56565d;--n-bt:#dadade}
html.sxnight #ns-body{--n-ok:var(--txt);--n-okb:transparent;--n-w:var(--txt);--n-wb:transparent;--n-n:var(--mut);--n-nb:transparent;--n-ic:var(--txt);--n-bl:var(--txt);--n-blb:transparent;--n-bar:var(--txt);--n-tr:var(--line);--n-ln:var(--line);--n-mt:var(--mut);--n-bt:transparent}
#ns-body svg{width:24px;height:24px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round;flex:none;display:block}
#ns-body .ns-hero{background:var(--panel);border:2.5px solid var(--n-bar);border-radius:22px;padding:16px}
#ns-body .ns-ht{display:flex;gap:13px;align-items:center}#ns-body .ns-ht b{display:block;font-size:19px;font-weight:700;letter-spacing:-.01em}#ns-body .ns-ht p{margin:2px 0 0;font-size:15px;color:var(--n-mt)}
#ns-body .ns-rund{width:50px;height:50px;border-radius:50%;background:var(--n-blb);color:var(--n-bl);display:grid;place-items:center;flex:none}
#ns-body .ns-bal{height:6px;border-radius:3px;background:var(--n-tr);margin-top:14px;overflow:hidden}#ns-body .ns-bal i{display:block;height:6px;border-radius:3px;background:var(--n-bar);width:0}
#ns-body h3{font-size:14px;font-weight:600;color:var(--n-mt);margin:16px 4px 7px;padding:0;border:0;background:none;text-transform:none;letter-spacing:0}
#ns-body .ns-bl{background:var(--panel);border:1px solid var(--line);border-radius:22px;overflow:hidden}#ns-body .ns-gap{margin-top:12px}
#ns-body .ns-row{display:flex;align-items:center;gap:13px;padding:9px 14px;min-height:56px;box-sizing:border-box;color:var(--txt);text-decoration:none;font-size:16px;list-style:none;cursor:default}
#ns-body .ns-it+.ns-it{position:relative}#ns-body .ns-it+.ns-it::before{content:"";position:absolute;left:51px;right:0;top:0;border-top:1px solid var(--n-ln)}
#ns-body .ns-row>.ns-ic{color:var(--n-ic)}#ns-body .ns-tx{flex:1;min-width:0;overflow-wrap:anywhere}#ns-body .ns-tx b{font-weight:600;display:block}#ns-body .ns-tx small{display:block;font-size:13px;color:var(--n-mt)}
#ns-body .ns-am{width:32px;height:32px;border-radius:50%;display:grid;place-items:center;flex:none;font-weight:700;background:var(--n-nb);color:var(--n-n)}#ns-body .ns-am svg{width:19px;height:19px;stroke-width:2.6}
#ns-body .ns-am.ok{background:var(--n-okb);color:var(--n-ok)}#ns-body .ns-am.warn{background:var(--n-wb);color:var(--n-w)}
#ns-body .ns-ar{width:18px;height:18px;color:var(--n-mt)}
#ns-body .ns-bt{display:block;width:100%;min-height:44px;border:0;border-radius:14px;background:var(--n-bt);color:var(--txt);font:inherit;font-weight:600;font-size:15px;box-shadow:none;padding:8px 12px;cursor:pointer}
#ns-body .ns-nr{padding:2px 14px 13px 51px}body.light #ns-body .ns-nr .ns-bt{background:var(--n-tr)}#ns-body>.ns-bt{margin-top:14px}
html.sxnight #ns-body .ns-bt{box-shadow:inset 0 0 0 1px var(--mut)}
#ns-body .ns-hin{font-size:13px;color:var(--n-mt);margin:8px 6px 0}
#ns-body summary.ns-row,#ns-body a.ns-row{cursor:pointer}#ns-body summary.ns-row::-webkit-details-marker{display:none}#ns-body summary.ns-row::before,#ns-body summary.ns-row::after{content:none}
#ns-body details[open] .ns-ar{transform:rotate(180deg)}#ns-body .ns-li{margin:0;padding:0 14px 13px 51px;list-style:none;font-size:14px;color:var(--n-mt)}#ns-body .ns-li li{padding:3px 0}
#ns-body :is(a,button,summary):focus-visible{outline:2px solid var(--n-bar);outline-offset:-2px}
</style>"""

NS_JS = r"""<script id="ns-js">
(function () {                                             // 639zzzzzzzzzzzzzzx: the window after «Heute Nacht bewachen»
  "use strict"; if (window.mwNachtstart) return;
  const P = {feuer: ["M12 21a6.5 6.5 0 0 0 6.500-6.500c0-4-3.500-5.500-4-10.500-3 1.500-4.500 4-4.500 6.500-1-.5-1.500-1.500-1.500-2.500-2 2-3 4-3 6.500A6.500 6.500 0 0 0 12 21z"],
    wolke: ["M7 18a4 4 0 0 1-.5-8A5.500 5.500 0 0 1 17 9a4.500 4.500 0 0 1 .5 9z"], regen: ["M7 15a4 4 0 0 1-.5-8A5.500 5.500 0 0 1 17 6a4.500 4.500 0 0 1 .5 9M8 18l-1 3M12.500 18l-1 3M17 18l-1 3"],
    ok: ["M5 12.500l4.500 4.500L19 7.500"], warn: ["M12 4l9 16H3zM12 10v4.500M12 17.200v.1"], schild: ["M12 3l8 3v6c0 5-3.500 8-8 9-4.500-1-8-4-8-9V6z", "M9 12l2 2 4-4"],
    ab: ["M5 9l7 7 7-7"], re: ["M9 5l7 7-7 7"]};
  const E = (tag, cls, tx) => { const e = document.createElement(tag); if (cls) e.className = cls; if (tx != null) e.textContent = tx; return e; };
  const ic = (k, cls) => { const N = "http://www.w3.org/2000/svg", s = document.createElementNS(N, "svg"); s.setAttribute("viewBox", "0 0 24 24"); s.setAttribute("aria-hidden", "true"); if (cls) s.setAttribute("class", cls);
    P[k].forEach(d => { const p = document.createElementNS(N, "path"); p.setAttribute("d", d); s.append(p); }); return s; };
  const lang = () => (typeof LANG !== "undefined" && LANG) || "de";
  let W = null;
  const text = (t, sub) => { const x = E("div", "ns-tx"); x.append(E("b", "", t)); if (sub) x.append(E("small", "", sub)); return x; };
  function mark(k) { const m = E("span", "ns-am " + k, k === "none" ? "–" : null); if (k !== "none") m.append(ic(k)); m.setAttribute("role", "img"); m.setAttribute("aria-label", W.S.tx[k]); return m; }
  function hero(b, h) { b.textContent = ""; const t = E("div", "ns-ht"), r = E("span", "ns-rund"), x = E("div"); r.append(ic(h.k === "off" || h.k === "pause" ? "warn" : "schild"));
    W.ti = E("b", "", h.title); W.su = E("p", "", h.sub); x.append(W.ti, W.su); t.append(r, x); b.append(t); W.bar = null;
    if (h.k === "arming") { const l = E("div", "ns-bal"); W.bar = E("i"); l.append(W.bar); b.append(l); } }
  function tick() {                                        // the countdown runs here between two answers
    if (!W) return; if (!W.box.isConnected) { stop(); return; }
    const h = W.S.hero; if (h.k !== "arming" || !W.bar) return;
    const left = h.left - (performance.now() - W.at) / 1000;
    if (left > 0) { W.ti.textContent = h.t.replace("{s}", Math.ceil(left)); W.bar.style.width = Math.max(0, Math.min(100, 100 * (1 - left / Math.max(1, h.total)))) + "%"; }
    else { W.ti.textContent = h.then; W.su.textContent = h.sub2; W.bar.style.width = "100%"; if (!W.end) { W.end = true; load(); } } }
  function rows(b, S) { b.textContent = "";
    const f = E("div", "ns-it"), r = E("div", "ns-row"); f.id = "ns-fire"; f.dataset.k = S.fire.k; r.append(ic("feuer", "ns-ic"), text(S.fire.title, S.fire.sub), mark(S.fire.mark)); f.append(r);
    if (S.fire.again) { const n = E("div", "ns-nr"), k = E("button", "ns-bt", S.tx.again); k.type = "button"; k.id = "ns-again"; k.onclick = again; n.append(k); f.append(n); }
    const w = E("div", "ns-it"), a = E(S.wx.go ? "a" : "div", "ns-row"); w.id = "ns-wx"; w.dataset.k = S.wx.k; a.append(ic(S.wx.rain ? "regen" : "wolke", "ns-ic"), text(S.wx.title, S.wx.sub));
    if (S.wx.go) { a.href = S.wx.go; a.append(ic("re", "ns-ar")); a.onclick = e => { if (!window.MWFX || !MWFX.openFrame) return; e.preventDefault(); const p = W.p; stop(); if (p) p.close(); setTimeout(() => MWFX.openFrame(S.wx.go, ""), 300); }; } else a.append(mark(S.wx.mark));
    w.append(a); b.append(f, w); }
  function paint(S, at) { if (!W || !S || !S.hero) return; const o = W.S; W.S = S; W.at = at;
    if (!o || !W.ti || o.hero.k !== S.hero.k || o.hero.sub !== S.hero.sub) hero(W.hero, S.hero);
    const k = JSON.stringify([S.fire, S.wx]); if (k !== W.key) { const foc = document.activeElement && document.activeElement.id === "ns-again"; W.key = k; rows(W.rows, S); if (foc) { const n = document.getElementById("ns-again"); if (n) n.focus({preventScroll: true}); } }
    tick(); plan(); }
  function plan() { clearTimeout(W.poll); W.poll = setTimeout(load, W.S.busy ? 1000 : W.S.hero.k === "arming" ? 3000 : 15000); }
  async function load() { const w = W; if (!w || !w.box.isConnected) return; let S = null; const at = performance.now(); try { S = await (await fetch("/api/nachtstart?lang=" + lang(), {cache: "no-store"})).json(); } catch (e) {}
    if (W !== w) return; if (S && S.ok) paint(S, at); else plan(); }
  async function again(e) { const b = e.currentTarget, w = W; b.disabled = true; let S = null; const at = performance.now();
    try { S = await (await fetch("/api/nachtstart", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({lang: lang()})})).json(); } catch (x) {}
    b.disabled = false; if (W !== w) return; if (S && S.ok) { if (S.msg && typeof toast === "function") toast(S.msg); paint(S, at); } else if (typeof toast === "function") toast("⚠ " + ((S && S.error) || "error")); }
  function stop() { if (!W) return; clearInterval(W.iv); clearTimeout(W.poll); W = null; }
  window.mwNachtstart = function (r) {                          // r = the answer of /api/night -> true: shown
    const S = r && r.nacht; if (!S || !window.MWFX || !MWFX.panel) return false; stop();
    const o = {ic: "🌙", title: S.tx.title, back: stop}; let p = MWFX.panel(o);
    if (!p && MWFX.open && MWFX.open()) { MWFX.finish(true); p = MWFX.panel(o); } if (!p) return false;
    const box = E("div"); box.id = "ns-body"; W = {p, box, S: null, at: 0, key: "", hero: E("div", "ns-hero"), rows: E("div", "ns-bl")}; W.hero.setAttribute("role", "status");
    box.append(W.hero, E("h3", "", S.tx.before), W.rows, E("p", "ns-hin", S.tx.hint));
    if ((S.miss || []).length) { const b = E("div", "ns-bl"); b.id = "ns-miss"; W.S = S; S.miss.forEach(m => { const i = E("div", "ns-it"), x = E("div", "ns-row"); x.append(ic("warn", "ns-ic"), text(m.title, m.sub), mark("warn")); i.append(x); b.append(i); });
      box.append(E("h3", "", S.tx.miss.replace(/\s*:$/, "")), b); W.S = null; }
    const d = E("details", "ns-bl ns-gap"), s = E("summary", "ns-row"), u = E("ul", "ns-li"); d.id = "ns-all"; s.append(ic("ok", "ns-ic"), text(S.tx.all, S.tx.allsub), ic("ab", "ns-ar"));
    (r.done || []).forEach(x => u.append(E("li", "", "✓ " + x))); d.append(s, u);
    const f = E("button", "ns-bt", S.tx.done); f.type = "button"; f.id = "ns-done"; f.onclick = () => { stop(); p.close(); };
    box.append(d, f); p.body.append(box); W.iv = setInterval(tick, 250); paint(S, performance.now()); return true; };
  // the row of «Neu in dieser Version» (/protect?nachtstart=1): the button in the middle of the screen, once it has its final place (639zzzg)
  if (location.pathname === "/protect" && new URLSearchParams(location.search).get("nachtstart") === "1")
    addEventListener("load", () => setTimeout(() => { const b = document.getElementById("pr-night"); if (b) b.scrollIntoView({block: "center"}); }, 800));
})();
</script>"""


def _pf_ns(out, active, page):
    """+ 639zzzzzzzzzzzzzzx: the pages with the button «Heute Nacht bewachen» (530) get its window"""
    if 'id="ns-js"' in out or "function nightGuard(" not in out:
        return out
    i = out.rfind("</body>")
    return out if i < 0 else out[:i].replace("</head>", NS_CSS + "</head>", 1) + NS_JS + out[i:]


PAGE_FILTERS.append(_pf_ns)


# ---- the Pi window -----------------------------------------------------------------------------------------------------------------------
def ns_tk_lines(r, s=None):
    """the same content as the page as lines [(text, tag)] for the Pi window"""
    s = s or ns_state()
    tx, h = s["tx"], s["hero"]
    m = {"ok": "✓ ", "warn": "⚠ ", "none": "– "}
    out = [(h["title"], "t"), (h["sub"], "mt"), ("", ""), (tx["before"], "h")]
    for ic, x in (("🔥 ", s["fire"]), ("🌧 " if s["wx"]["rain"] else "☁ ", s["wx"])):
        out += [(ic + m[x["mark"]] + x["title"], x["mark"]), ("     " + x["sub"], "mt")]
    out += [(tx["hint"], "mt"), ("", "")]
    miss = ns_miss(r)
    if miss:
        out.append((tx["miss"], "h"))
        for x in miss:
            out += [("⚠ " + x["title"], "warn")] + ([("     " + x["sub"], "mt")] if x["sub"] else [])
        out.append(("", ""))
    return out + [(tx["all"], "h")] + [("✓ " + x, "mt") for x in r.get("done") or []]


def ns_tk_open(app, r):
    """570 App._night: a window that keeps itself up to date -> True, or False (then the old message box)"""
    ns_begin()
    try:
        import tkinter as tk
        old = getattr(app, "_ns_top", None)
        if old is not None and old.winfo_exists():
            old.destroy()
        w = app._ns_top = tk.Toplevel(app.root)
        w.title(tr("Guard tonight")); w.configure(bg=C["bg"]); w.geometry("560x600")
        top = tk.Frame(w, bg=C["bg"]); top.pack(fill="x", padx=12, pady=(10, 4))
        tk.Label(top, text="🌙 " + tr("Guard tonight"), bg=C["bg"], fg=C["txt"], font=("DejaVu Sans", 13, "bold")).pack(side="left")
        tk.Button(top, text="×", width=3, command=w.destroy).pack(side="right")
        bot = tk.Frame(w, bg=C["bg"]); bot.pack(side="bottom", fill="x", padx=12, pady=(0, 12))
        note = tk.Label(bot, text="", bg=C["bg"], fg=C["mut"], font=("DejaVu Sans", 9), wraplength=520, justify="left")
        note.pack(side="top", anchor="w")

        def again():
            note.config(text=ns_again()[1])
        ab = tk.Button(bot, text=tr("Check again"), command=again)
        wb = tk.Button(bot, text="⛅ " + tr("Weather"), command=lambda: wx_tk_open(app))
        tk.Button(bot, text=tr("Done"), command=w.destroy).pack(side="right")
        tx = tk.Text(w, bg=C["panel"], fg=C["txt"], font=("DejaVu Sans", 10), wrap="word", bd=0, padx=12, pady=10)
        tx.pack(fill="both", expand=True, padx=12, pady=(6, 10))
        tx.tag_configure("t", font=("DejaVu Sans", 14, "bold")); tx.tag_configure("h", font=("DejaVu Sans", 11, "bold")); tx.tag_configure("mt", foreground=C["mut"])
        tx.tag_configure("ok", foreground=C["grn"]); tx.tag_configure("warn", foreground=C["red"])
        box = {"sig": None}

        def tick():
            if not w.winfo_exists():
                return
            s = ns_state(); lines = ns_tk_lines(r, s)
            if lines != box["sig"]:
                box["sig"] = lines
                y = tx.yview()[0]
                tx.config(state="normal"); tx.delete("1.0", "end")
                for t, tag in lines:
                    tx.insert("end", t + "\n", tag)
                tx.config(state="disabled"); tx.yview_moveto(y)
                for b, on in ((ab, s["fire"]["again"]), (wb, bool(s["wx"].get("go")) and "wx_tk_open" in globals())):
                    b.pack(side="left", padx=(0, 6)) if on else b.pack_forget()
            w.after(1000, tick)
        tick()
        return True
    except Exception as e:
        log_quiet("nachtstart.window", e)
        return False


# ---- texts (English key: Deutsch, français, italiano, rumantsch) ---------------------------------------------------------------------------
_HX_NS = {
    "Guard tonight": ("Heute Nacht bewachen", "Surveiller cette nuit", "Sorvegliare stanotte", "Survegliar questa notg"),
    "Before you sleep": ("Vor dem Schlafen", "Avant de dormir", "Prima di dormire", "Avant che durmir"),
    "Protection starts in {s} s": ("Schutz startet in {s} s", "La protection démarre dans {s} s", "La protezione parte tra {s} s", "La protecziun cumenza en {s} s"),
    "Leave the area.": ("Platz verlassen.", "Quitte la place.", "Lascia il posto.", "Banduna la plazza."),
    "Guard until {hm}.": ("Wache bis {hm}.", "Garde jusqu’à {hm}.", "Guardia fino alle {hm}.", "Guardia fin las {hm}."),
    "Protection is on": ("Schutz ist aktiv", "La protection est active", "La protezione è attiva", "La protecziun è activa"),
    "Protection is off": ("Der Schutz ist aus", "La protection est désactivée", "La protezione è spenta", "La protecziun è deactivada"),
    "Protection pauses": ("Schutz macht Pause", "La protection est en pause", "La protezione è in pausa", "La protecziun fa pausa"),
    "Checking the fire …": ("Feuer wird geprüft …", "Vérification du feu …", "Controllo del fuoco …", "Il fieu vegn controllà …"),
    "The head looks at the fire spot for a moment": ("Der Kopf schaut kurz zur Feuerstelle", "La tête regarde brièvement le foyer", "La testa guarda un attimo il focolare",
                                                     "Il chau guarda curt vers il fieu"),
    "The fire is out": ("Feuer ist aus", "Le feu est éteint", "Il fuoco è spento", "Il fieu è stizzà"),
    "at most {t}, measured {hm}": ("höchstens {t}, gemessen {hm}", "au plus {t}, mesuré à {hm}", "al massimo {t}, misurato alle {hm}", "maximalmain {t}, mesirà las {hm}"),
    "at most {t}": ("höchstens {t}", "au plus {t}", "al massimo {t}", "maximalmain {t}"),
    "Embers still {t}": ("Glut noch {t}", "Braises encore à {t}", "Braci ancora a {t}", "Brasa anc {t}"),
    "embers still {t}": ("Glut noch {t}", "braises encore à {t}", "braci ancora a {t}", "brasa anc {t}"),
    "More water, stir": ("Mehr Wasser, umrühren", "Plus d’eau, remuer", "Più acqua, mescolare", "Dapli aua, revolver"),
    "Last {hm}": ("Zuletzt {hm}", "Dernière mesure {hm}", "Ultima misura {hm}", "Ultima mesiraziun {hm}"),
    "No thermal picture": ("Kein Wärmebild", "Pas d’image thermique", "Nessuna immagine termica", "Nagin maletg termic"),
    "Please look yourself": ("Bitte selbst nachsehen", "Vérifie toi-même", "Controlla di persona", "Controllescha sez"),
    "No fire spot remembered": ("Keine Feuerstelle gemerkt", "Aucun foyer mémorisé", "Nessun focolare memorizzato", "Nagin fieu memorisà"),
    "Remember it while the fire burns": ("Merken, solange das Feuer brennt", "Mémorise-le pendant que le feu brûle", "Memorizzalo mentre il fuoco arde", "Memorisar durant ch’il fieu arda"),
    "Someone is in the picture": ("Jemand ist im Bild", "Quelqu’un est dans l’image", "C’è qualcuno nell’immagine", "Insatgi è en il maletg"),
    "Fire not checked": ("Feuer nicht geprüft", "Feu non vérifié", "Fuoco non controllato", "Fieu betg controllà"),
    "The camera looks at the fire for a moment, then back.": (
        "Die Kamera schaut kurz zum Feuer, dann zurück.", "La caméra regarde brièvement le feu, puis revient.",
        "La telecamera guarda un attimo il fuoco, poi torna.", "La camera guarda curt vers il fieu, lura enavos."),
    "The reference scan has the head - try again in a moment.": (
        "Der Referenz-Scan braucht den Kopf – gleich nochmals versuchen.", "Le scan de référence utilise la tête – réessaie dans un instant.",
        "La scansione di riferimento usa la testa – riprova tra poco.", "Il scan da referenza dovra il chau – emprova pli tard anc ina giada."),
    "The head does not move now (transport mode, emergency stop or servo fault).": (
        "Der Kopf fährt jetzt nicht (Transportmodus, Not-Aus oder Servo-Störung).", "La tête ne bouge pas maintenant (mode transport, arrêt d’urgence ou panne de servo).",
        "La testa ora non si muove (modalità trasporto, arresto d’emergenza o guasto del servo).", "Il chau na sa mova ussa betg (modus da transport, stop d’urgenza u disturbi dal servo)."),
    "Only the surface is measured. Embers under the ash can be missed.": (
        "Gemessen wird nur die Oberfläche. Glut unter der Asche kann fehlen.", "Seule la surface est mesurée. Des braises sous la cendre peuvent échapper.",
        "Si misura solo la superficie. Le braci sotto la cenere possono sfuggire.", "I vegn mesirà mo la surfatscha. Brasa sut la tschendra po mancar."),
    "The night stays dry": ("Nacht wird trocken", "La nuit sera sèche", "La notte sarà asciutta", "La notg resta sitga"),
    "Rain from {hm}": ("Regen ab {hm}", "Pluie dès {hm}", "Pioggia dalle {hm}", "Plievgia a partir da las {hm}"),
    "Snow from {hm}": ("Schnee ab {hm}", "Neige dès {hm}", "Neve dalle {hm}", "Naiv a partir da las {hm}"),
    "Rain at night": ("Regen in der Nacht", "Pluie cette nuit", "Pioggia nella notte", "Plievgia durant la notg"),
    "Snow at night": ("Schnee in der Nacht", "Neige cette nuit", "Neve nella notte", "Naiv durant la notg"),
    "Frost at night": ("Frost in der Nacht", "Gel cette nuit", "Gelo nella notte", "Schelira durant la notg"),
    "Strong gusts": ("Starke Böen", "Fortes rafales", "Forti raffiche", "Fermas buffadas"),
    "lowest {t}": ("tiefste {t}", "minimum {t}", "minima {t}", "minimum {t}"),
    "gusts up to {v} km/h": ("Böen bis {v} km/h", "rafales jusqu’à {v} km/h", "raffiche fino a {v} km/h", "buffadas fin {v} km/h"),
    "dry": ("trocken", "sec", "asciutto", "sitg"),
    "Weather of {hm}": ("Wetter von {hm}", "Météo de {hm}", "Meteo delle {hm}", "Aura da las {hm}"),
    "No internet": ("Kein Internet", "Pas d’internet", "Nessun internet", "Nagin internet"),
    "No weather stored": ("Kein Wetter gespeichert", "Aucune météo enregistrée", "Nessun meteo salvato", "Nagina aura memorisada"),
    "not loaded yet": ("noch nicht geladen", "pas encore chargée", "non ancora caricato", "anc betg chargià"),
    "Weather is off": ("Wetter ist aus", "La météo est désactivée", "Il meteo è spento", "L’aura è deactivada"),
    "switch it on under Weather": ("unter Wetter einschalten", "à activer sous Météo", "da attivare sotto Meteo", "activar sut Aura"),
    "Everything switched on": ("Alles eingeschaltet", "Tout est activé", "Tutto attivato", "Tut activà"),
    "Detection, recordings, messages …": ("Erkennung, Aufnahmen, Meldungen …", "Détection, enregistrements, messages …", "Rilevamento, registrazioni, messaggi …",
                                          "Identificaziun, registraziuns, messadis …"),
    "Check again": ("Nochmals prüfen", "Vérifier à nouveau", "Controlla di nuovo", "Controllar anc ina giada"),
    "Still missing:": ("Fehlt noch:", "Il manque encore :", "Manca ancora:", "I manca anc:"),
    "Done": ("Fertig", "Terminé", "Fatto", "Finì"),
    "in order": ("in Ordnung", "en ordre", "a posto", "en urden"),
    "Attention": ("Achtung", "Attention", "Attenzione", "Attenziun"),
    "not checked": ("nicht geprüft", "non vérifié", "non controllato", "betg controllà"),
}
hx_register(_HX_NS)

# ---- the manual: one paragraph at the end of «Alarm & Camping» -----------------------------------------------------------------------------
_HELP_NS = {
    "de": "<b>🌙 Heute Nacht bewachen – mit Feuer und Wetter (auch im Pi-Fenster):</b> Der Schutz startet immer sofort. Im Fenster steht der Countdown und unter «Vor dem Schlafen» zwei Zeilen. <b>Feuer:</b> Ist eine Feuerstelle gemerkt und ein Wärmebild da, schaut der Kopf während des Countdowns kurz hin: «Feuer ist aus» oder «Glut noch 180 °C». Er fährt nur, wenn noch mindestens 45 Sekunden Countdown übrig sind und niemand im Bild ist; sonst steht die letzte Messung mit Uhrzeit da. Tippst du selbst auf «Nochmals prüfen», fährt er auch später und bei laufendem Schutz: Die Kamera schaut dann kurz weg (meist wenige Sekunden, höchstens rund 36), danach geht der Kopf zurück. Ein Alarm geht immer vor. Gemessen wird nur die Oberfläche, Glut unter der Asche kann fehlen. <b>Wetter:</b> aus der gespeicherten Vorhersage bis zum Ende der Nacht, mit Warnung bei Regen, Schnee, Frost und Böen ab 50 km/h. Ohne Internet steht dabei, von wann sie ist. Ist das Wetter aus, bleibt es aus. Darunter steht, was noch fehlt.",
    "en": "<b>🌙 Guard tonight – with fire and weather (also in the Pi window):</b> the protection always starts at once. The window shows the countdown and two rows under «Before you sleep». <b>Fire:</b> with a remembered fire spot and a thermal picture the head looks there for a moment during the countdown: «The fire is out» or «Embers still 180 °C». It only moves while at least 45 seconds of the countdown are left and nobody is in the picture; otherwise the last measurement is shown with its time. If you tap «Check again» yourself, it also moves later and while the protection is on: the camera then looks away for a moment (mostly a few seconds, at most about 36), then the head goes back. An alarm always comes first. Only the surface is measured, embers under the ash can be missed. <b>Weather:</b> from the stored forecast until the end of the night, with a warning for rain, snow, frost and gusts from 50 km/h. Without internet it says how old it is. If the weather is off, it stays off. Below is what is still missing.",
    "fr": "<b>🌙 Surveiller cette nuit – avec feu et météo (aussi dans la fenêtre du Pi) :</b> la protection démarre toujours tout de suite. La fenêtre montre le compte à rebours et deux lignes sous « Avant de dormir ». <b>Feu :</b> avec un foyer mémorisé et une image thermique, la tête y regarde brièvement pendant le compte à rebours : « Le feu est éteint » ou « Braises encore à 180 °C ». Elle ne bouge que s’il reste au moins 45 secondes et que personne n’est dans l’image ; sinon la dernière mesure est affichée avec l’heure. Si tu touches toi-même « Vérifier à nouveau », elle bouge aussi plus tard et quand la protection est active : la caméra regarde alors brièvement ailleurs (souvent quelques secondes, au plus env. 36), puis la tête revient. Une alarme passe toujours d’abord. Seule la surface est mesurée, des braises sous la cendre peuvent échapper. <b>Météo :</b> selon la prévision enregistrée jusqu’à la fin de la nuit, avec avertissement pour pluie, neige, gel et rafales dès 50 km/h. Sans internet, son heure est indiquée. Si la météo est désactivée, elle le reste. Dessous : ce qui manque encore.",
    "it": "<b>🌙 Sorvegliare stanotte – con fuoco e meteo (anche nella finestra del Pi):</b> la protezione parte sempre subito. La finestra mostra il conto alla rovescia e due righe sotto «Prima di dormire». <b>Fuoco:</b> con un focolare memorizzato e un’immagine termica la testa lo guarda un attimo durante il conto alla rovescia: «Il fuoco è spento» o «Braci ancora a 180 °C». Si muove solo se restano almeno 45 secondi e nessuno è nell’immagine; altrimenti c’è l’ultima misura con l’ora. Se tocchi tu «Controlla di nuovo», si muove anche più tardi e con la protezione attiva: la telecamera guarda via un attimo (di solito pochi secondi, al massimo circa 36), poi la testa torna. Un allarme ha sempre la precedenza. Si misura solo la superficie, le braci sotto la cenere possono sfuggire. <b>Meteo:</b> dalla previsione salvata fino alla fine della notte, con avviso per pioggia, neve, gelo e raffiche da 50 km/h. Senza internet è indicata l’ora della previsione. Se il meteo è spento, resta spento. Sotto c’è ciò che manca ancora.",
    "rm": "<b>🌙 Survegliar questa notg – cun fieu ed aura (er en la fanestra dal Pi):</b> la protecziun cumenza adina immediat. La fanestra mussa il countdown e duas lingias sut «Avant che durmir». <b>Fieu:</b> cun in fieu memorisà ed in maletg termic guarda il chau curt là durant il countdown: «Il fieu è stizzà» u «Brasa anc 180 °C». El sa mova mo sch’i restan almain 45 secundas e nagin è en il maletg; uschiglio stat là l’ultima mesiraziun cun l’ura. Sche ti tutgas sez «Controllar anc ina giada», sa mova el er pli tard e cun la protecziun activa: la camera guarda lura curt davent (per il pli paucas secundas, maximalmain radund 36), suenter va il chau enavos. In alarm ha adina la precedenza. I vegn mesirà mo la surfatscha, brasa sut la tschendra po mancar. <b>Aura:</b> da la previsiun memorisada fin la fin da la notg, cun avertiment per plievgia, naiv, schelira e buffadas a partir da 50 km/h. Senza internet stat là da cura ch’ella è. Sche l’aura è deactivada, resta ella deactivada. Sutvart stat tge che manca anc.",
}


def _help_ns(doc, lang):
    i = doc.find('<section id="alarm"')
    j = doc.find("</section>", i) if i >= 0 else -1
    return doc if j < 0 or 'id="nachtstart-help"' in doc else doc[:j] + '<p id="nachtstart-help">' + _HELP_NS[lang] + "</p>" + doc[j:]


_hp_en_ns = HELP_PAGE.find('<div lang="en">')
if _hp_en_ns > 0:
    HELP_PAGE = _help_ns(HELP_PAGE[:_hp_en_ns], "de") + _help_ns(HELP_PAGE[_hp_en_ns:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_ns(HELP_X[_L], _L)


def nachtstart_selftest():
    assert all(DE.get(k) and all(TRX[L_].get(k) for L_ in ("fr", "it", "rm")) for k in list(_HX_NS) + list(NS_TX.values())), "639zzzzzzzzzzzzzzx: texts"
    assert HELP_PAGE.count('id="nachtstart-help"') == 2 and all('id="nachtstart-help"' in HELP_X[L_] for L_ in ("fr", "it", "rm")), "639zzzzzzzzzzzzzzx: manual"
    for r in ("admin", "view", "family", "kid", "friend"):
        for m in ("GET", "POST"):
            assert bool(role_allows(r, "/api/nachtstart", m, {})) == bool(role_allows(r, "/api/night", "POST", {})), "639zzzzzzzzzzzzzzx: " + r
    H = lambda **k: [(3600.0 * i, k.get("t", 9), k.get("mm", {}).get(i, 0), 3, k.get("g", 20)) for i in range(1, 10) if i not in k.get("gap", ())]
    assert ns_wx_eval(H(), 1800.0, 3600.0 * 8) == {"rain": None, "tmin": 9, "gust": 20}
    assert ns_wx_eval(H(mm={5: 0.4}), 1800.0, 3600.0 * 8)["rain"] == ("rain", 3600.0 * 4)
    assert ns_wx_eval(H(gap=(4,)), 1800.0, 3600.0 * 8) is None and ns_wx_eval(H(), 1800.0, 3600.0 * 20) is None and ns_wx_eval([], 0.0, 10.0) is None
    return "%d texts in 5 languages, manual, same rights as «Guard tonight», the night only with every hour" % len(_HX_NS)


SELFTEST_EXTRA.append(("«Guard tonight» with fire and weather (639zzzzzzzzzzzzzzx)", nachtstart_selftest))
