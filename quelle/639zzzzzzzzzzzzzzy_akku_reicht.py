#@ MoveEye – Teil 639zzzzzzzzzzzzzzy: «Akku reicht bis …» (Besitzer 25.12.2026) – Fenster hinter der Akku-Anzeige und der Karte «Akku»: bis wann der Akku reicht, die Nacht als Band, was Strom spart, was am meisten braucht. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: hardware, web, fenster, programm
#@ Einstieg: ar_state(), ar_top(), ar_band(), ar_saves(), ar_tk_open() (570: Plakette und Abschnitt «Akku»), _639zzzzzzzzzzzzzzy_routes() (ROUTE_HOOKS: /api/akkureicht),
#@   _ra_639zzzzzzzzzzzzzzy() (ROLE_HOOKS), _pf_ar() (PAGE_FILTERS), window.mwAkku (Seite); die Rechnung selbst: 100 batt_left_h(), batt_until(), batt_floor()
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/akku_reicht_test.py, akku_reicht_selftest
#@ Entscheide: «Akku reicht bis …», Skizze B samt Sonderfällen (Besitzer 25.12.2026, 12:28, Codewort)
# ----------------------------------------------------------------------------
# Entscheide des Besitzers (25.12.2026): Akku gross, dann die Nacht als Band · «Das braucht am meisten» startet zugeklappt · gerechnet wird überall
#   gleich, bis zur Abschaltgrenze (ab Werk 8 %) · Einstieg über die Akku-Anzeige und die Karte «Akku» · alles Bisherige bleibt.
# Darum:
#   * EINE Rechnung (100 batt_left_h) für dieses Fenster, «Schutz», Plakette, Nachtprognose und Push; hier wird nur formuliert.
#   * Uhrzeit nur bei gemessenem Verbrauch (gelernt oder Akku-Chip), gerundet auf 10 Minuten. Geschätzt: nur die Tageszeit («Samstagmorgen»).
#     Kurz nach dem Start, Stromquelle unklar, kein Akku: keine Zeit. Ob es bis Sonnenaufgang reicht, sagt night_forecast (280, mit 10 % Reserve).
#   * Der Verlauf am Ende des Bandes heisst nur «unsicher» (± ein Zwölftel der Zeit), er ist keine berechnete Spanne.
#   * Watt einzelner Teile sind die festen Richtwerte von power_calc (300), immer mit «etwa»; Schalter nur Stromsparmodus und Patrouille.
# Alles liegt in der Zusatz-ZIP (die Hauptdatei ist knapp); ohne ZIP fehlt nur dieses Fenster, die Rechnung (100) gilt trotzdem.
# ----------------------------------------------------------------------------
AKKU_REICHT_PY = r'''AR_ECO_W, AR_PATROL_W = 0.9, 0.5                             # W, the fixed values of power_calc (300)
AR_DAYS = {"de": ("Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"),
           "fr": ("lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"),
           "it": ("lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato", "domenica"),
           "rm": ("glindesdi", "mardi", "mesemna", "gievgia", "venderdi", "sonda", "dumengia"),
           "en": ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")}
AR_PARTS = {"de": ("{d} früh", "{d}morgen", "{d}mittag", "{d}nachmittag", "{d}abend"),          # from 0, 5, 11, 14, 18 o'clock
            "fr": ("{d} au petit matin", "{d} matin", "{d} midi", "{d} après-midi", "{d} soir"),
            "it": ("{d} molto presto", "{d} mattina", "{d} a mezzogiorno", "{d} pomeriggio", "{d} sera"),
            "rm": ("{d} fitg baud", "{d} damaun", "{d} mezdi", "{d} suentermezdi", "{d} saira"),
            "en": ("early {d}", "{d} morning", "{d} noon", "{d} afternoon", "{d} evening")}


def ar_day(t, L):
    return AR_DAYS.get(L, AR_DAYS["en"])[t.weekday()]


def ar_part(t, L):
    """«Samstagmorgen» - a rough estimate never gets a time of day in hours"""
    i = 4 if t.hour >= 18 else 3 if t.hour >= 14 else 2 if t.hour >= 11 else 1 if t.hour >= 5 else 0
    return AR_PARTS.get(L, AR_PARTS["en"])[i].replace("{d}", ar_day(t, L))


def ar_num(v, L, n=1):
    s = "%.*f" % (n, float(v))
    return s if L == "en" else s.replace(".", ",")


def ar_hrs(h, L):
    """«11 Std.» / «40 Min.» - rounded down"""
    return trf("{n} h", L, n=int(h)) if h >= 1 else trf("{n} min", L, n=max(5, int(h * 6) * 10))


def ar_panel(b):
    """(W from the solar panel now, Wh today or None)"""
    so = STATE.get("solar") or {}
    so = so if CFG.get("solar_on") and so.get("ok") else {}
    return float((b.get("solar_w") if b.get("solar_w") is not None else so.get("w")) or 0), so.get("wh")


def ar_kind(b):
    """none / full (powerbank not marked as full) / unclear / charging / mains / settling / low / measured / estimate"""
    if not b.get("on") or (b.get("pct") is None and b.get("src") == "ups"):
        return "none"
    if b.get("pct") is None:
        return "full"
    hold = night_hold(b)
    if hold == "unclear":
        return "unclear"
    if hold == "mains":                                      # «Charging» only with something to say: the time to full or the panel
        return "charging" if b.get("charging") and (b.get("full_min") or ar_panel(b)[0] > 0.5) else "mains"
    h = batt_left_h(b)
    if hold == "settling" or h is None:
        return "settling"
    if h < 1 / 3.0:
        return "low"
    return "measured" if batt_measured(b) else "estimate"      # 100: the same rule as «Protection», the badge and the SmallTV


def ar_sun(now, h):
    """(sunrise, "ok" / "bad" / "mid"): ok = with the reserve of 280 beyond the next sunrise; bad = the night forecast says no;
    mid = by day, the night itself would be long enough"""
    sr = next_sunrise(now)
    if sr is None or h is None:
        return sr, "mid"
    if h >= (sr - now).total_seconds() / 3600.0 * 1.1:
        return sr, "ok"
    nf = night_forecast()
    return sr, "bad" if nf and not nf["enough"] else "mid"


def ar_top(b, now, L, eco):
    """the top part -> {kind, big, ic, tone, title, sub, line, okl, btn}"""
    k = ar_kind(b); h = batt_left_h(b); pct = b.get("pct")
    P = trf("Battery {pct} %", L, pct=pct) + "." if pct is not None else ""
    o = {"kind": k, "big": False, "ic": "batt", "tone": "n", "title": "", "sub": "", "line": "", "okl": False, "btn": ""}
    if k == "none":
        o.update(ic="nobatt", title=tr("No battery found", L), sub=tr("So there is no forecast.", L), btn="setup")
    elif k == "full":
        o.update(title=tr("Charge level unknown", L), sub=tr("Charge the powerbank, then tap «Battery is full now».", L), btn="setup")
    elif k == "unclear":
        o.update(ic="ask", tone="o", title=tr("Mains or battery? Unclear", L), sub=P + " " + tr("MoveEye cannot read whether a power supply is connected. So no time.", L))
    elif k in ("mains", "charging"):
        without = trf("Without mains it would last about {t}.", L, t=ar_hrs(h, L)) if h is not None and BATT_N["n"] >= BATT_N["ups"] else ""
        w, wh = ar_panel(b)
        if k == "mains":
            o.update(ic="plug", tone="g", title=trf("On mains, battery {pct} %", L, pct=pct), sub=without)
        else:
            fm = b.get("full_min")
            sun = w > 0.5
            o.update(ic="sun" if sun else "plug", tone="g", title=trf("Charging, full in about {t}", L, t=ar_hrs(fm / 60.0, L)) if fm else tr("Charging now", L),
                     sub=P + " " + (without if not sun else trf("The panel gives {w} W, so far today {wh} Wh.", L, w=int(round(w)), wh=int(round(wh))) if wh is not None
                                    else trf("The panel gives {w} W.", L, w=int(round(w)))))
    elif k == "settling":
        o.update(ic="clock", title=tr("Still calculating …", L), sub=P + " " + tr("The first estimate comes after about one minute." if b.get("src") == "ups"
                                                                                 else "The first estimate comes after about ten minutes.", L))
    elif k == "low":
        o.update(ic="warn", tone="r", title=tr("The battery is almost empty", L), sub=P + " " + (tr("MoveEye will switch off cleanly soon.", L) + " " if batt_floor(b) else "") + tr("Better charge now.", L))
    else:
        t = batt_until(h, now); sr, sun = ar_sun(now, h)
        sunup = trf("Sunrise is at {t}.", L, t=sr.strftime("%H:%M")) if sr else ""
        days = trf("Lasts about {n} days", L, n=int(h // 24)) if h >= 48 else ""
        more = ""
        if sun == "bad":
            he = None if eco else batt_left_h(b, AR_ECO_W)
            more = sunup + " " + (trf("With power saving it lasts until about {t}.", L, t=batt_until(he, now).strftime("%H:%M")) + " " if he and k == "measured" else "")
            more += "" if he and k == "measured" and ar_sun(now, he)[1] != "bad" and he >= (sr - now).total_seconds() / 3600.0 * 1.1 else tr("Better charge now.", L)
        if k == "estimate":
            o.update(tone="r" if sun == "bad" else "o", ic="warn" if sun == "bad" else "batt", title=days or trf("Lasts roughly until {t}", L, t=ar_part(t, L)),
                     sub=(tr("Only estimated. It gets more exact after about one hour on the battery.", L) if b.get("src") == "ups"
                          else tr("Only estimated, from the capacity and the consumption.", L)) + (" " + more if more else ""))
        elif sun == "bad":
            o.update(ic="warn", tone="r", title=trf("Lasts until about {t}", L, t=t.strftime("%H:%M")), sub=more)
        else:
            o.update(big=True, title=days or trf("Lasts until about {t}", L, t=ar_day(t, L) + ",\u00a0" + t.strftime("%H:%M")), okl=sun == "ok",
                     line=trf("Longer than until sunrise ({t})", L, t=sr.strftime("%H:%M")) if sun == "ok" else sunup)
        if sun == "bad" and not eco:
            o["btn"] = "eco"
    o["sub"] = o["sub"].strip()
    return o


def ar_band(now, h):
    """the night as a band: {ticks [[x, "22"]], a, b (solid until), c (faded until), sun, sunt} - x from 0 to 1"""
    sr = next_sunrise(now)
    t0 = now.replace(minute=0, second=0, microsecond=0); t0 -= timedelta(hours=t0.hour % 2)
    u = max(1 / 3.0, h / 12.0); X = lambda t: (t - t0).total_seconds() / 3600.0
    n = X(now); hi = max(n + h + u, X(sr) + 1 if sr else 0)
    span = max(6, min(int(math.ceil(hi / 2.0)) * 2, 24, int(math.ceil((X(sr) + 5) / 2.0)) * 2 if sr else 24))
    if sr and X(sr) > span - 0.5:
        span = int(math.ceil((X(sr) + 0.5) / 2.0)) * 2
    st = 2 if span <= 14 else 4
    c = lambda x: round(max(0.0, min(1.0, x / span)), 4)
    return {"ticks": [[c(i), (t0 + timedelta(hours=i)).strftime("%H")] for i in range(0, span + 1, st)], "a": c(n), "b": c(n + h - u), "c": c(n + h + u),
            "sun": c(X(sr)) if sr else None, "sunt": sr.strftime("%H:%M") if sr else ""}


def ar_saves(b, kind, eco, L):
    """the two texts below the switches: what it brings (only with a known consumption on the battery)"""
    known = kind in ("measured", "estimate")
    h = batt_left_h(b) if known else None
    e, p = tr("saves while all is quiet", L), trf("needs about {w} W", L, w=ar_num(AR_PATROL_W, L)) if CFG.get("patrol") else tr("off", L)
    if known and not eco:
        g = batt_left_h(b, AR_ECO_W) - h
        e = (tr("up to 1 h more when it is quiet", L) if g < 1 else trf("about {n} h more when it is quiet", L, n=int(g)) if g >= 6
             else trf("about {a} to {b} h more when it is quiet", L, a=int(g), b=int(g) + 1))
    if known and CFG.get("patrol"):
        n = int(round(batt_left_h(b, AR_PATROL_W) - h))
        p = trf("switching it off brings about {n} h", L, n=n) if n >= 1 else tr("switching it off brings less than 1 h", L)
    return e, p


def ar_uses(L):
    """what needs the most right now: the fixed values of the power calculator (300), a dimmed light less"""
    k = {"Infrared light": light_pct("ir") / 100.0, "White light": light_pct("white") / 100.0}
    r = sorted(((p["w"] * k.get(p["name"], 1), AR_USE.get(p["name"], p["name"])) for p in power_calc()["parts"] if p["w"] > 0), key=lambda x: -x[0])[:4]
    return [{"n": tr(n, L), "w": trf("about {w} W", L, w=ar_num(w, L)), "p": round(w / r[0][0], 3)} for w, n in r if r[0][0] > 0]


AR_USE = {"Infrared light": "Infrared lamp", "Patrol (servos)": "Patrol", "Thermal camera": "Thermal image"}


def ar_state(lang=None, role="admin", perms=None):
    """everything the window shows, ready in the language; the switches and tiles only for who may use them"""
    L = norm_lang(lang or CFG.get("lang")); now = sim_now(); b = dict(STATE.get("battery") or {}); eco = bool(CFG.get("eco_on"))
    can = lambda path, m="GET", **d: bool(role_allows(role, path, m, d, perms))
    top = ar_top(b, now, L, eco); k = top["kind"]; h = batt_left_h(b); lim = batt_floor(b); pct = b.get("pct")
    c_eco, c_set = can("/api/set", "POST", key="eco_on", value=True), can("/settings")
    if (top["btn"] == "eco" and not c_eco) or (top["btn"] == "setup" and not c_set):
        top["btn"] = ""
    w = b.get("watts") or b.get("use_w")
    hint = ""
    if w and k in ("measured", "estimate"):
        hint = trf("Estimated with the consumption now, about {w} W." if k == "estimate" else "Calculated with the consumption of the last minute, now {w} W." if b.get("use_src") != "learned"
                   else "Calculated with the consumption of the last hour, now {w} W." if b.get("fresh") else "Calculated with the consumption measured last, now {w} W.", L, w=ar_num(w, L)) + " "
    if lim and pct is not None and k != "low":
        hint += trf("At {p} % (white line) MoveEye switches off cleanly." if top["big"] else "At {p} % MoveEye switches off cleanly.", L, p=lim)
    e, p = ar_saves(b, k, eco, L)
    sw = [{"k": "eco_on", "ic": "leaf", "t": tr("Power saving mode", L), "s": e, "on": eco}] if c_eco else []
    sw += [{"k": "patrol", "ic": "round", "t": tr("Patrol", L), "s": p, "on": bool(CFG.get("patrol"))}] if can("/api/set", "POST", key="patrol", value=True) else []
    so = STATE.get("solar") or {}
    tiles = [{"k": "batt", "ic": "sliders", "t": tr("Battery", L), "s": tr("all settings", L), "href": "/settings#s=batt"}] if c_set else []
    tiles += [{"k": "calc", "ic": "calc", "t": tr("Power calculator", L), "s": tr("try it out", L), "href": "/tools#pow"}] if can("/tools") else []
    tiles += [{"k": "solar", "ic": "sun", "t": tr("Solar panel", L), "href": "/settings#s=sec%3ASolar%20panel",
               "s": tr("off", L) if not CFG.get("solar_on") else trf("today {wh} Wh", L, wh=int(round(so.get("wh") or 0))) if so.get("ok") else tr("no value", L)}] if c_set else []
    tiles += [{"k": "sleep", "ic": "moon", "t": tr("Sleep", L), "s": tr("and wake up", L), "href": "/settings#s=sec%3APower%20saving"}] if c_set and can("/api/text", "POST", key="sleep_mode") else []
    return {"ok": True, "top": top, "pct": pct, "lim": lim, "col": "r" if (pct or 0) <= 15 else "y" if (pct or 0) <= 30 else "g",
            "date": (lambda d: d[:1].upper() + d[1:])(ar_day(now, L)) + ", " + now.strftime("%H:%M"),
            "band": ar_band(now, h) if k == "measured" else None, "hint": hint.strip(), "sw": sw, "use": ar_uses(L), "tiles": tiles,
            "tx": {n: tr(v, L) for n, v in AR_TX.items()}}


AR_TX = {"title": "Battery lasts until …", "night": "Tonight", "lasts": "battery lasts", "unsure": "uncertain", "sunrise": "sunrise", "longer": "So that it lasts longer",
         "most": "This needs the most", "note": "Guide values. Only the whole consumption is measured. The Pi and the camera need the rest.", "more": "More",
         "eco": "Switch on power saving mode", "setup": "Set up the battery", "close": "Close"}


def _639zzzzzzzzzzzzzzy_routes(app, reply, body):
    from flask import request, g

    @app.route("/api/akkureicht")
    def api_akkureicht():
        role = getattr(g, "role", "admin")
        return reply(ar_state(request.args.get("lang"), role, None if role == "admin" else user_req_perms(g)))


ROUTE_HOOKS.append(_639zzzzzzzzzzzzzzy_routes)


def _ra_639zzzzzzzzzzzzzzy(role, path, method, d, perms=None):   # who sees the battery (/api/state) sees its window
    if path == "/api/akkureicht":
        return method in ("GET", "HEAD") and role_allows(role, "/api/state", "GET", {}, perms)
    return ROLE_NEXT


ROLE_HOOKS.append(_ra_639zzzzzzzzzzzzzzy)

# ---- the page: a window in the shared shell (MWFX.panel; from the card «Battery» a level of its window) --------------------------------------
AR_CSS = r"""<style id="ar-css">
:root{--ar-ic:#ffb469}body.light{--ar-ic:#b34a00}html.sxnight,html.sxnight body{--ar-ic:var(--txt)}
#ar-body{--a-g:#6ee08f;--a-gb:rgba(110,224,143,.17);--a-r:#ff9a94;--a-rb:rgba(255,110,100,.2);--a-n:#b9b9c0;--a-nb:rgba(150,150,165,.2);--a-o:#ffb469;--a-ob:rgba(255,180,105,.17);
  --a-bar:#3b8cff;--a-tr:#3d3d42;--a-ln:rgba(150,150,165,.22);--a-mt:#b1b1b7;--a-bt:#38383c;--a-sun:#f09a2a;--a-sw:#74747c;color:var(--txt);font-size:16px;line-height:1.3;max-width:560px;margin:0 auto;padding:4px 2px 8px}
body.light #ar-body{--a-g:#17692f;--a-gb:#dff3e4;--a-r:#b3261e;--a-rb:#fde3df;--a-n:#56565d;--a-nb:#ececf0;--a-o:#b34a00;--a-ob:#fdebdc;--a-bar:#1f6feb;--a-tr:#e4e4e9;--a-ln:#e4e4e8;--a-mt:#56565d;--a-bt:#e4e4e9;--a-sun:#c26a00;--a-sw:#85858d}
html.sxnight #ar-body{--a-g:var(--txt);--a-gb:transparent;--a-r:var(--txt);--a-rb:transparent;--a-n:var(--mut);--a-nb:transparent;--a-o:var(--txt);--a-ob:transparent;--a-bar:var(--txt);--a-tr:var(--line);--a-ln:var(--line);--a-mt:var(--mut);--a-bt:transparent;--a-sun:var(--txt);--a-sw:var(--line)}
#ar-body svg.i{width:24px;height:24px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round;flex:none;display:block}
#ar-body .ar-bl{background:var(--panel);border:1px solid var(--line);border-radius:22px;overflow:hidden}
#ar-body h2,#ar-body h3{padding:0;border:0;background:none;text-transform:none;color:inherit}
#ar-body h3{font-size:14px;font-weight:600;color:var(--a-mt);margin:16px 4px 7px;letter-spacing:0}
#ar-body .ar-kopf{background:#26313c;padding:22px 20px 18px}#ar-body .ar-kopf svg{width:100%;height:auto;display:block}#ar-body .ar-kopf text{font:700 38px system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;fill:#0c1f12}
#ar-body .ar-t{padding:14px 16px 16px}#ar-body .ar-t h2{font-size:23px;line-height:1.2;letter-spacing:-.015em;font-weight:700;margin:0}#ar-body .ar-dat{font-size:14px;color:var(--a-mt);margin:0 0 3px}
#ar-body .ar-okz{display:flex;gap:7px;align-items:center;font-size:15px;font-weight:600;margin:8px 0 0;color:var(--a-mt)}#ar-body .ar-okz.ok{color:var(--a-g)}#ar-body .ar-okz svg.i{width:18px;height:18px;stroke-width:2.6}
#ar-body .ar-hero{padding:14px 16px}#ar-body .ar-ht{display:flex;gap:13px;align-items:center}#ar-body .ar-ht h2{font-size:19px;line-height:1.2;font-weight:700;letter-spacing:-.01em;margin:0}#ar-body .ar-ht p{margin:2px 0 0;font-size:15px;line-height:1.35;color:var(--a-mt)}
#ar-body .ar-rund{width:50px;height:50px;border-radius:50%;display:grid;place-items:center;flex:none;align-self:flex-start;background:var(--a-nb);color:var(--a-n)}
#ar-body .ar-rund.g{background:var(--a-gb);color:var(--a-g)}#ar-body .ar-rund.r{background:var(--a-rb);color:var(--a-r)}#ar-body .ar-rund.o{background:var(--a-ob);color:var(--a-o)}
#ar-body .ar-bt{display:block;width:100%;min-height:44px;margin:12px 0 0;border:0;border-radius:14px;background:var(--a-bt);color:var(--txt);font:inherit;font-weight:600;font-size:15px;box-shadow:none;padding:8px 12px;cursor:pointer}
#ar-body .ar-bt.bl{background:#1f6feb;color:#fff}html.sxnight #ar-body .ar-bt{background:transparent;color:var(--txt);box-shadow:inset 0 0 0 1px var(--mut)}
#ar-body .ar-band{padding:14px 16px 12px}#ar-body .ar-band svg{width:100%;height:auto;display:block}#ar-body .ar-band text{font:12.5px system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;fill:var(--a-mt)}#ar-body .ar-band text.s{font-weight:600;fill:var(--txt)}
#ar-body .ar-leg{display:flex;gap:16px;font-size:13px;color:var(--a-mt);margin-top:8px}#ar-body .ar-leg span{display:flex;gap:6px;align-items:center}#ar-body .ar-leg i{width:11px;height:11px;border-radius:4px;background:var(--a-bar)}#ar-body .ar-leg i.u{background:linear-gradient(90deg,var(--a-bar),var(--a-tr))}
#ar-body .ar-hin{font-size:13px;line-height:1.35;color:var(--a-mt);margin:8px 6px 0}
#ar-body .ar-row{display:flex;align-items:center;gap:13px;padding:9px 14px;min-height:56px;box-sizing:border-box;position:relative;width:100%;margin:0;border:0;border-radius:0;background:none;color:var(--txt);font:inherit;text-align:left;box-shadow:none;cursor:pointer}
#ar-body .ar-row+.ar-row::before{content:"";position:absolute;left:51px;right:0;top:0;border-top:1px solid var(--a-ln)}#ar-body .ar-row>svg.i,#ar-body .ar-ka svg.i{color:var(--ar-ic)}
#ar-body .ar-tx{flex:1;min-width:0;overflow-wrap:anywhere}#ar-body .ar-tx b{font-weight:600;display:block}#ar-body small{display:block;font-size:13px;font-weight:400;color:var(--a-mt)}
#ar-body .ar-sw{width:50px;height:30px;border-radius:15px;background:var(--a-sw);position:relative;flex:none}#ar-body .ar-sw::after{content:"";position:absolute;width:26px;height:26px;border-radius:50%;background:#fff;left:2px;top:2px;transition:left .15s}
#ar-body [aria-checked=true] .ar-sw{background:#1f6feb}#ar-body [aria-checked=true] .ar-sw::after{left:22px}html.sxnight #ar-body .ar-sw::after{background:var(--txt)}html.sxnight #ar-body [aria-checked=true] .ar-sw{background:var(--mut)}#ar-body .ar-row[disabled]{opacity:.55}
#ar-body details{margin:0}#ar-body summary{display:flex;align-items:center;justify-content:space-between;min-height:44px;margin:6px 4px 0;font-size:14px;font-weight:600;color:var(--a-mt);cursor:pointer;list-style:none}#ar-body summary::-webkit-details-marker{display:none}#ar-body summary::before,#ar-body summary::after{content:none}
#ar-body summary svg.i{width:18px;height:18px}#ar-body details[open] summary svg.i{transform:rotate(180deg)}
#ar-body .ar-vb{padding:5px 14px 12px}#ar-body .ar-z{padding:9px 0 0}#ar-body .ar-o{display:flex;justify-content:space-between;gap:10px;font-size:15.5px;font-weight:500}#ar-body .ar-o span{color:var(--a-mt);font-weight:400;white-space:nowrap}#ar-body .ar-bk{height:8px;border-radius:4px;background:var(--a-tr);margin-top:5px}#ar-body .ar-bk i{display:block;height:8px;border-radius:4px;background:var(--a-bar)}
#ar-body .ar-ka{display:grid;grid-template-columns:1fr 1fr;gap:10px}#ar-body .ar-ka a{background:var(--panel);border:1px solid var(--line);border-radius:20px;padding:12px 14px;min-height:92px;box-sizing:border-box;color:var(--txt);text-decoration:none;overflow-wrap:anywhere}#ar-body .ar-ka b{display:block;font-weight:600;margin-top:7px}
#ar-body :is(a,button,summary):focus-visible{outline:2px solid var(--a-bar);outline-offset:-2px}
#b-batt.ar-tap{cursor:pointer}#ar-open{display:block;width:100%;min-height:44px;margin:4px 0 8px;text-align:left}
</style>"""

AR_JS = r"""<script id="ar-js">
(function () {                                             // 639zzzzzzzzzzzzzzy: «Akku reicht bis …»
  "use strict"; if (window.mwAkku) return;
  const P = {batt: "M5.5 8h11A2.500 2.500 0 0 1 19 10.500v4a2.500 2.500 0 0 1-2.500 2.500h-11A2.500 2.500 0 0 1 3 14.500v-4A2.500 2.500 0 0 1 5.500 8zM21.500 11v3M6 11v3M9.500 11v3", nobatt: "M5.500 8h11A2.500 2.500 0 0 1 19 10.500v4a2.500 2.500 0 0 1-2.500 2.500h-11A2.500 2.500 0 0 1 3 14.500v-4A2.500 2.500 0 0 1 5.500 8zM21.500 11v3M4 20L19 5",
    warn: "M12 4l9 16H3zM12 10v4M12 17v.1", clock: "M12 3.500a8.500 8.500 0 1 0 0 17a8.500 8.500 0 0 0 0-17zM12 7v5l3.500 2", plug: "M9 3v5M15 3v5M6 8h12v3a6 6 0 0 1-12 0zM12 17v4", ask: "M9 9a3 3 0 1 1 4 3c-.7.4-1 .9-1 2M12 17.500v.1",
    sun: "M12 8a4 4 0 1 0 0 8a4 4 0 0 0 0-8zM12 3v2M12 19v2M3 12h2M19 12h2M5.600 5.600l1.400 1.400M17 17l1.400 1.400M18.400 5.600L17 7M7 17l-1.400 1.400", ok: "M5 12.500l4.500 4.500L19 7.500", leaf: "M5 19c0-9 5-14 15-14 0 10-5 15-13 14M5 19c2-5 5-7 9-9",
    round: "M4 12a8 8 0 0 1 14-5l2 2M20 5v4h-4M20 12a8 8 0 0 1-14 5l-2-2M4 19v-4h4", sliders: "M4 7h9M17 7h3M4 17h3M11 17h9M15 5a2 2 0 1 0 0 4a2 2 0 0 0 0-4zM9 15a2 2 0 1 0 0 4a2 2 0 0 0 0-4z",
    calc: "M7 3h10a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2zM8.500 7h7M9 12v.1M12 12v.1M15 12v.1M9 16v.1M12 16v.1M15 16v.1", moon: "M20 14.500A8.500 8.500 0 1 1 9.500 4a7 7 0 0 0 10.500 10.500z", ab: "M5 9l7 7 7-7"};
  const NS = "http://www.w3.org/2000/svg", E = (tag, cls, tx) => { const e = document.createElement(tag); if (cls) e.className = cls; if (tx != null) e.textContent = tx; return e; };
  const S = (tag, a, tx) => { const e = document.createElementNS(NS, tag); for (const k in a) e.setAttribute(k, a[k]); if (tx != null) e.textContent = tx; return e; };
  const ic = k => { const s = S("svg", {viewBox: "0 0 24 24", "class": "i", "aria-hidden": "true", fill: "none", stroke: "currentColor", "stroke-width": 1.8, "stroke-linecap": "round", "stroke-linejoin": "round"}); s.append(S("path", {d: P[k]})); return s; };
  const lang = () => (typeof LANG !== "undefined" && LANG) || "de", TT = /*ARTT*/{};
  const ttl = () => TT[lang()] || TT.en, say = m => { if (typeof toast === "function") toast(m); };
  let W = null;
  function battery(J) { const v = S("svg", {viewBox: "0 0 318 92", role: "img", "aria-label": J.pct + " %"}), w = Math.max(6, 278 * Math.min(100, J.pct) / 100);
    v.append(S("rect", {x: 2, y: 2, width: 296, height: 88, rx: 18, fill: "none", stroke: "#c9d3db", "stroke-width": 4}), S("rect", {x: 303, y: 30, width: 11, height: 32, rx: 5, fill: "#c9d3db"}),
      S("rect", {x: 11, y: 11, width: w, height: 70, rx: Math.min(10, w / 2), fill: {g: "#3fae5f", y: "#e0a92e", r: "#ef7f76"}[J.col]}));
    if (J.lim) v.append(S("path", {d: "M" + (11 + 2.78 * J.lim).toFixed(1) + " 11v70", stroke: "#fff", "stroke-width": 2.5, "stroke-dasharray": "5 5"}));
    const inn = w > 130, t = S("text", {x: inn ? 11 + w / 2 + 11 : 11 + w + (278 - w) / 2, y: 60, "text-anchor": "middle"}, J.pct + " %"); if (!inn) t.style.fill = "#fff"; v.append(t); return v; }
  function band(J) { const B = J.band, X = f => 6 + 322 * f, v = S("svg", {viewBox: "0 0 334 74", role: "img", "aria-label": J.top.title}), g = S("linearGradient", {id: "ar-g", gradientUnits: "userSpaceOnUse", x1: X(B.b), x2: Math.max(X(B.c), X(B.b) + .1), y1: 0, y2: 0}), d = S("defs", {});
    const a = S("stop", {offset: 0}), z = S("stop", {offset: 1}); a.style.stopColor = "var(--a-bar)"; z.style.stopColor = B.b >= 1 ? "var(--a-bar)" : "var(--a-tr)"; g.append(a, z); d.append(g); v.append(d);
    const tr = S("rect", {x: 6, y: 26, width: 322, height: 14, rx: 7}); tr.style.fill = "var(--a-tr)"; v.append(tr, S("rect", {x: X(B.a), y: 26, width: Math.max(4, X(B.c) - X(B.a)), height: 14, rx: 7, fill: "url(#ar-g)"}));
    if (B.sun != null) { const x = X(B.sun), o = S("circle", {cx: x, cy: 33, r: 11}), i = S("circle", {cx: x, cy: 33, r: 8}); o.style.fill = "var(--panel)"; i.style.fill = "var(--a-sun)";
      const r = x > 250, l = x < 84; v.append(o, i, S("text", {x: r ? Math.min(328, x + 62) : l ? Math.max(6, x - 62) : x, y: 14, "text-anchor": r ? "end" : l ? "start" : "middle", "class": "s"}, B.sunt + " " + J.tx.sunrise)); }
    B.ticks.forEach(([f, h], i) => v.append(S("text", {x: X(f), y: 66, "text-anchor": !i ? "start" : i === B.ticks.length - 1 ? "end" : "middle"}, h)));
    const w = E("div", "ar-bl ar-band"), L = E("div", "ar-leg"), l1 = E("span"), l2 = E("span"); l1.append(E("i"), J.tx.lasts); l2.append(E("i", "u"), J.tx.unsure); L.append(l1, l2); w.id = "ar-band"; w.append(v, L); return w; }
  function top(J) { const T = J.top, b = E("div", "ar-bl"); b.id = "ar-top"; b.dataset.k = T.kind; b.dataset.tone = T.tone;
    if (T.big) { const k = E("div", "ar-kopf"), t = E("div", "ar-t"); k.append(battery(J)); t.append(E("p", "ar-dat", J.date), E("h2", "", T.title));
      if (T.line) { const p = E("p", "ar-okz" + (T.okl ? " ok" : "")); p.append(ic(T.okl ? "ok" : "sun"), T.line); t.append(p); } b.append(k, t); return b; }
    b.classList.add("ar-hero"); const h = E("div", "ar-ht"), r = E("span", "ar-rund " + T.tone), x = E("div"); r.append(ic(T.ic)); x.append(E("h2", "", T.title)); if (T.sub) x.append(E("p", "", T.sub)); h.append(r, x); b.append(h);
    if (T.btn) { const k = E("button", "ar-bt" + (T.btn === "eco" ? " bl" : ""), J.tx[T.btn]); k.type = "button"; k.id = "ar-btn"; k.onclick = () => T.btn === "eco" ? set("eco_on", true, k) : go("/settings#s=batt"); b.append(k); }
    return b; }
  function paint(J) { const w = W; if (!w) return; const key = JSON.stringify(J); if (key === w.key) return; w.key = key; w.J = J;
    const f = document.activeElement && w.box.contains(document.activeElement) ? document.activeElement.id : "", old = w.box.querySelector("details"), open = !!(old && old.open), b = E("div"), H = t => b.append(E("h3", "", t));
    b.append(top(J)); if (J.band) { H(J.tx.night); b.append(band(J)); } if (J.hint) b.append(E("p", "ar-hin", J.hint.replace(/ (?=%|W\b)/g, "\u00a0")));
    if (J.sw.length) { H(J.tx.longer); const l = E("div", "ar-bl"); J.sw.forEach(s => { const r = E("button", "ar-row"), x = E("span", "ar-tx"); r.type = "button"; r.id = "ar-" + s.k; r.setAttribute("role", "switch"); r.setAttribute("aria-checked", s.on ? "true" : "false");
      x.append(E("b", "", s.t), E("small", "", s.s)); r.append(ic(s.ic), x, E("span", "ar-sw")); r.onclick = () => set(s.k, !s.on, r); l.append(r); }); b.append(l); }
    if (J.use.length) { const d = E("details"), s = E("summary"), l = E("div", "ar-bl ar-vb"); d.id = "ar-use"; s.id = "ar-sum"; d.open = open; s.append(E("span", "", J.tx.most), ic("ab"));
      J.use.forEach(u => { const z = E("div", "ar-z"), o = E("div", "ar-o", u.n), k = E("div", "ar-bk"), i = E("i"); o.append(E("span", "", u.w)); i.style.width = 100 * u.p + "%"; k.append(i); z.append(o, k); l.append(z); });
      d.append(s, l, E("p", "ar-hin", J.tx.note)); b.append(d); }
    if (J.tiles.length) { H(J.tx.more); const k = E("div", "ar-ka"); J.tiles.forEach(t => { const a = E("a"); a.href = t.href; a.id = "ar-t-" + t.k; a.append(ic(t.ic), E("b", "", t.t), E("small", "", t.s)); a.onclick = e => { if (e.metaKey || e.ctrlKey) return; e.preventDefault(); go(t.href); }; k.append(a); }); b.append(k); }
    w.box.replaceChildren(...b.childNodes); if (f) { const e = document.getElementById(f); if (e) e.focus({preventScroll: true}); } }
  async function load() { const w = W; if (!w) return; clearTimeout(w.poll); let J = null; const n = ++w.n;
    try { J = await (await fetch("/api/akkureicht?lang=" + lang(), {cache: "no-store"})).json(); } catch (e) {}
    if (W !== w || n !== w.n) return; if (J && J.ok) paint(J); else if (!w.J) w.box.replaceChildren(E("p", "ar-hin", "⚠ " + ((J && J.error) || "…"))); w.poll = setTimeout(load, 5000); }
  async function set(k, v, el) { if (el.disabled) return; el.disabled = true; const w = W; let r = null;
    try { r = await (await fetch("/api/set", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({key: k, value: v, lang: lang()})})).json(); } catch (e) {}
    el.disabled = false; if (!r || !r.ok) say("⚠ " + ((r && r.error) || "error")); if (W === w && w) { w.key = ""; load(); } if (typeof refresh === "function") refresh(); }
  function stop() { const w = W; W = null; if (!w) return; clearInterval(w.iv); clearTimeout(w.poll); w.box.remove(); }
  function go(h) { const w = W, u = new URL(h, location.href), card = w && w.lv && u.hash === "#s=batt"; if (!w) return;
    if (card) { MWFX.back(); return; }                      // opened from the card «Battery»: back to it
    if (u.pathname === location.pathname) { const e = document.querySelector("#ms-page.fx-win"); stop(); if (window.MWFX && MWFX.open()) MWFX.finish(true); history.replaceState(null, "", h); location.reload(); if (e) e.hidden = true; return; }
    location.href = h; }
  window.mwAkku = function (from) { const M = window.MWFX; if (W || !M || !M.panel) return false; const box = E("div"), o = {ic: ic("batt"), title: ttl(), back: stop}; box.id = "ar-body"; o.ic.style.color = "var(--ar-ic)";
    const win = from && from.closest && from.closest(".fx-win"); let p = null, lv = false;
    if (win) { const hide = [...win.children].filter(x => !x.matches(".fx-bar,#ms-bar")); win.append(box); p = M.level(box, Object.assign(o, {hide})); lv = !!p; if (!p) box.remove(); win.scrollTop = 0; }
    if (!p) { p = M.panel(o); if (!p && M.open && M.open()) { M.finish(true); p = M.panel(o); } if (!p) return false; p.body.append(box); }
    W = {p, box, lv, n: 0, key: "", J: null, poll: 0, iv: setInterval(() => { if (W && !W.box.closest(".fx-win")) stop(); }, 400)}; load(); return true; };
  const chip = () => document.getElementById("b-batt");
  document.addEventListener("click", e => { const b = e.target.closest && e.target.closest("#b-batt"); if (b) mwAkku(null); });
  document.addEventListener("keydown", e => { if ((e.key === "Enter" || e.key === " ") && e.target === chip()) { e.preventDefault(); mwAkku(null); } });
  function label() { const b = chip(), k = document.getElementById("ar-open"), t = ttl(); if (b && b.title !== t) { b.classList.add("ar-tap"); b.setAttribute("role", "button"); b.tabIndex = 0; b.title = t; }
    if (k && k.dataset.t !== t) { k.dataset.t = t; k.textContent = "🔋 " + t + " ›"; } }
  label(); setInterval(label, 1500);
  // the row of «Neu in dieser Version» (/settings?akku=1): opens the window once the page is built (linkWarten, 530); who taps something himself keeps it
  if (new URLSearchParams(location.search).get("akku") === "1" && typeof linkWarten === "function") {
    let n = 0; const lw = linkWarten(), auf = () => { const w = lw(); if (w === 2) return; if (w || (!mwAkku(null) && ++n < 20)) setTimeout(auf, 250); }; setTimeout(auf, 300); }
})();
</script>"""


def _pf_ar(out, active, page):
    """+ 639zzzzzzzzzzzzzzy: the page with the battery badge and the card «Battery» (530)"""
    a = '<div id="batt-line"'
    i = out.rfind("</body>")
    if 'id="ar-js"' in out or i < 0 or a not in out or 'id="b-batt"' not in out:
        return out
    tt = {L_: tr(AR_TX["title"], L_) for L_ in ("de", "fr", "it", "rm", "en")}
    out = out[:i] + AR_JS.replace("/*ARTT*/{}", json.dumps(tt, ensure_ascii=False), 1) + out[i:]
    return out.replace("</head>", AR_CSS + "</head>", 1).replace(a, '<button type="button" class="sec" id="ar-open" onclick="mwAkku(this)">🔋 ›</button>\n      ' + a, 1)


PAGE_FILTERS.append(_pf_ar)


# ---- the Pi window -----------------------------------------------------------------------------------------------------------------------
def ar_tk_open(app):
    """the same content as the page in a window of its own; it keeps itself up to date"""
    old = getattr(app, "_ar_top", None)
    if old is not None and old.winfo_exists():
        old.lift(); return old
    w = app._ar_top = tk.Toplevel(app.root); P = C["panel"]
    w.title(tr(AR_TX["title"])); w.configure(bg=C["bg"]); w.geometry("540x%d" % min(760, max(440, app.root.winfo_screenheight() - 90)))
    top = tk.Frame(w, bg=C["bg"]); top.pack(fill="x", padx=12, pady=(10, 4))
    F = lambda n, b=False: ("DejaVu Sans", n) + (("bold",) if b else ())
    tk.Label(top, text="🔋 " + tr(AR_TX["title"]), bg=C["bg"], fg=C["txt"], font=F(13, True)).pack(side="left")
    x = tk.Button(top, text="×", width=3, command=w.destroy); x.pack(side="right"); Tip(x, tr("Close"))
    cv = tk.Canvas(w, bg=C["bg"], bd=0, highlightthickness=0); sb = ttk.Scrollbar(w, command=cv.yview); sb.pack(side="right", fill="y"); cv.pack(fill="both", expand=True, padx=(12, 4), pady=(0, 10))
    f = tk.Frame(cv, bg=C["bg"]); fid = cv.create_window(0, 0, window=f, anchor="nw"); cv.configure(yscrollcommand=sb.set)
    f.bind("<Configure>", lambda e: cv.configure(scrollregion=(0, 0, 1, f.winfo_reqheight()))); cv.bind("<Configure>", lambda e: cv.itemconfigure(fid, width=e.width))
    for ev, d in (("<Button-4>", -2), ("<Button-5>", 2)):
        w.bind(ev, lambda e, d=d: cv.yview_scroll(d, "units"))
    w.bind("<MouseWheel>", lambda e: cv.yview_scroll(-1 if e.delta > 0 else 1, "units"))
    box = {"sig": None, "open": False}
    tone = {"g": C["grn"], "r": C["red"], "o": C["yel"], "n": C["mut"]}

    def lab(par, t, n=10, b=False, fg=None, pad=(0, 0), bg=P):
        tk.Label(par, text=t, bg=bg, fg=fg or C["txt"], font=F(n, b), wraplength=450, justify="left", anchor="w").pack(fill="x", pady=pad)

    def card():
        c = tk.Frame(f, bg=P, padx=14, pady=10); c.pack(fill="x"); return c

    def head(t):
        lab(f, t, 10, True, C["mut"], (12, 4), C["bg"])

    def setting(k, v):
        with audit_as(AUDIT_PI):
            ok_, why = set_cfg(k, v)
        if not ok_:
            log_event("sys", f"Window: {k}: {why}"[:160])
        box["sig"] = None; tick(False)

    def go(k):
        w.destroy()
        if k == "calc":
            app._open_page("/tools#pow")
        else:
            mf_open_row(app, {"batt": "Battery", "solar": "Solar panel", "sleep": "Power saving"}[k])

    def battery(s):
        k = tk.Canvas(f, width=480, height=126, bg="#26313c", bd=0, highlightthickness=0); k.pack(fill="x"); p = s["pct"]
        k.create_rectangle(24, 18, 440, 108, outline="#c9d3db", width=4); k.create_rectangle(444, 46, 456, 80, fill="#c9d3db", outline="")
        k.create_rectangle(32, 26, 32 + 4 * p, 100, fill={"g": "#3fae5f", "y": "#e0a92e", "r": "#ef7f76"}[s["col"]], outline="", tags="charge")
        if s["lim"]:
            k.create_line(32 + 4 * s["lim"], 26, 32 + 4 * s["lim"], 100, fill="#ffffff", width=2, dash=(5, 5), tags="limit")
        k.create_text(32 + 2 * p + 12 if p > 45 else 232 + 2 * p, 63, text="%s %%" % p, fill="#0c1f12" if p > 45 else "#ffffff", font=F(26, True))

    def band(s):
        c, B, W_ = card(), s["band"], 440
        k = tk.Canvas(c, width=W_ + 8, height=76, bg=P, bd=0, highlightthickness=0); k.pack(anchor="w"); X = lambda q: 4 + q * W_
        k.create_rectangle(X(0), 28, X(1), 42, fill=C["line"], outline=""); k.create_rectangle(X(B["a"]), 28, X(B["b"]), 42, fill=C["blu"], outline="", tags="lasts")
        for i in range(12):                              # the faded end
            q = B["b"] + (B["c"] - B["b"]) * i / 12.0
            k.create_rectangle(X(q), 28, X(q + (B["c"] - B["b"]) / 12.0), 42, fill=app._mix(C["blu"], C["line"], (i + 0.5) / 12.0), outline="")
        if B["sun"] is not None:
            q = X(B["sun"]); k.create_oval(q - 11, 24, q + 11, 46, fill=P, outline=""); k.create_oval(q - 8, 27, q + 8, 43, fill=C["yel"], outline="")
            k.create_text(max(86, min(W_ - 78, q)), 12, text=B["sunt"] + " " + s["tx"]["sunrise"], fill=C["txt"], font=F(9, True))
        for i, (q, t) in enumerate(B["ticks"]):
            k.create_text(X(q), 62, text=t, fill=C["mut"], font=F(9), anchor="w" if not i else "e" if i == len(B["ticks"]) - 1 else "center")
        lg = tk.Frame(c, bg=P); lg.pack(anchor="w")
        for t, col in ((s["tx"]["lasts"], C["blu"]), (s["tx"]["unsure"], app._mix(C["blu"], C["line"], 0.5))):
            tk.Label(lg, text="■", bg=P, fg=col, font=F(10)).pack(side="left"); tk.Label(lg, text=t, bg=P, fg=C["mut"], font=F(9)).pack(side="left", padx=(3, 14))

    def paint(s):
        for ch in f.winfo_children():
            ch.destroy()
        T, tx = s["top"], s["tx"]
        if T["big"]:
            battery(s); c = card(); lab(c, s["date"], 10, fg=C["mut"]); lab(c, T["title"], 16, True)
            if T["line"]:
                lab(c, ("✓ " if T["okl"] else "☀ ") + T["line"], 10, True, C["grn"] if T["okl"] else C["mut"], (4, 0))
        else:
            c = card(); lab(c, {"warn": "⚠", "clock": "⏱", "plug": "🔌", "sun": "☀", "ask": "?", "nobatt": "∅"}.get(T["ic"], "🔋") + "  " + T["title"], 14, True, tone[T["tone"]] if T["tone"] != "n" else None)
            lab(c, T["sub"], 10, fg=C["mut"], pad=(2, 0))
            if T["btn"] and not (T["btn"] == "setup" and CFG["lock_on"]):
                app._fbtn(c, tx[T["btn"]], (lambda: setting("eco_on", True)) if T["btn"] == "eco" else (lambda: go("batt")), primary=T["btn"] == "eco").pack(fill="x", pady=(8, 0))
        if s["band"]:
            head(tx["night"]); band(s)
        if s["hint"]:
            lab(f, s["hint"], 9, fg=C["mut"], pad=(6, 0), bg=C["bg"])
        head(tx["longer"]); c = card()
        for q in s["sw"]:
            Toggle(c, q["t"], q["on"], lambda v, k=q["k"]: w.after(150, lambda: setting(k, v))).pack(fill="x", pady=(3, 0)); lab(c, q["s"], 9, fg=C["mut"], pad=(0, 5))
        if s["use"]:
            def fold():
                box["open"] = not box["open"]; box["sig"] = None; tick(False)
            app._fbtn(f, tx["most"] + ("  ▴" if box["open"] else "  ▾"), fold).pack(fill="x", pady=(12, 4))
            if box["open"]:
                c = card()
                for u in s["use"]:
                    r = tk.Frame(c, bg=P); r.pack(fill="x", pady=(4, 0)); tk.Label(r, text=u["n"], bg=P, fg=C["txt"], font=F(10)).pack(side="left"); tk.Label(r, text=u["w"], bg=P, fg=C["mut"], font=F(10)).pack(side="right")
                    k = tk.Canvas(c, width=440, height=8, bg=C["line"], bd=0, highlightthickness=0); k.pack(anchor="w"); k.create_rectangle(0, 0, 440 * u["p"], 8, fill=C["blu"], outline="")
                lab(f, tx["note"], 9, fg=C["mut"], pad=(6, 0), bg=C["bg"])
        if s["tiles"] and not CFG["lock_on"]:
            head(tx["more"]); g_ = tk.Frame(f, bg=C["bg"]); g_.pack(fill="x")
            for i, q in enumerate(s["tiles"]):
                g_.columnconfigure(i % 2, weight=1, uniform="ar")
                app._fbtn(g_, q["t"] + "\n" + q["s"], lambda k=q["k"]: go(k)).grid(row=i // 2, column=i % 2, sticky="ew", padx=(0, 6) if i % 2 == 0 else 0, pady=(0, 6))

    def tick(again=True):
        if not w.winfo_exists():
            return
        try:
            s = ar_state()
            if s != box["sig"]:
                y = cv.yview()[0]; paint(s); box["sig"] = s; w.update_idletasks(); cv.yview_moveto(y)
        except Exception as e:
            log_quiet("battery.window", e)
        if again:
            w.after(5000, tick)
    tick()
    return w


# ---- texts (English key: Deutsch, français, italiano, rumantsch) ---------------------------------------------------------------------------
_HX_AR = {
    "Battery lasts until …": ("Akku reicht bis …", "La batterie tient jusqu’à …", "La batteria dura fino a …", "L’accu tegna fin …"),
    "Tonight": ("Heute Nacht", "Cette nuit", "Stanotte", "Questa notg"),
    "battery lasts": ("Akku reicht", "la batterie tient", "la batteria dura", "l’accu tegna"),
    "uncertain": ("unsicher", "incertain", "incerto", "intschert"),
    "sunrise": ("Sonnenaufgang", "lever du soleil", "alba", "levada dal sulegl"),
    "So that it lasts longer": ("Damit es länger reicht", "Pour tenir plus longtemps", "Per farla durare di più", "Per ch’el tegna pli ditg"),
    "This needs the most": ("Das braucht am meisten", "Ce qui consomme le plus", "Cosa consuma di più", "Quai dovra il pli bler"),
    "Guide values. Only the whole consumption is measured. The Pi and the camera need the rest.": (
        "Richtwerte. Gemessen wird nur der ganze Verbrauch. Pi und Kamera brauchen den Rest.", "Valeurs indicatives. Seule la consommation totale est mesurée. Le Pi et la caméra utilisent le reste.",
        "Valori indicativi. Si misura solo il consumo totale. Il Pi e la telecamera usano il resto.", "Valurs directivas. Mesirà vegn mo l’entir consum. Il Pi e la camera dovran il rest."),
    "More": ("Mehr", "Plus", "Altro", "Dapli"),
    "Switch on power saving mode": ("Stromsparmodus einschalten", "Activer le mode économie d’énergie", "Attiva il risparmio energetico", "Activar il modus da spargnar current"),
    "Set up the battery": ("Akku einrichten", "Configurer la batterie", "Configura la batteria", "Endrizzar l’accu"),
    "Close": ("Schliessen", "Fermer", "Chiudi", "Serrar"),
    "{n} h": ("{n} Std.", "{n} h", "{n} h", "{n} uras"),
    "{n} min": ("{n} Min.", "{n} min", "{n} min", "{n} min"),
    "No battery found": ("Kein Akku erkannt", "Aucune batterie détectée", "Nessuna batteria rilevata", "Nagin accu identifitgà"),
    "So there is no forecast.": ("Darum gibt es keine Prognose.", "Il n’y a donc pas de prévision.", "Per questo non c’è una previsione.", "Perquai na datti nagina prognosa."),
    "Charge level unknown": ("Ladestand unbekannt", "Niveau de charge inconnu", "Livello di carica sconosciuto", "Stadi da chargia nunenconuschent"),
    "Charge the powerbank, then tap «Battery is full now».": ("Powerbank laden, dann «Akku ist jetzt voll» antippen.", "Charge la batterie externe, puis touche « Batterie pleine maintenant ».",
                                                              "Carica il powerbank, poi tocca «Batteria ora piena».", "Chargiar il powerbank, lura tutgar «L’accu è ussa plain»."),
    "Mains or battery? Unclear": ("Netz oder Akku? Unklar", "Secteur ou batterie ? Pas clair", "Rete o batteria? Non chiaro", "Rait u accu? Betg cler"),
    "MoveEye cannot read whether a power supply is connected. So no time.": (
        "MoveEye kann nicht lesen, ob ein Netzteil dran ist. Darum keine Uhrzeit.", "MoveEye ne peut pas lire si une alimentation est branchée. Donc pas d’heure.",
        "MoveEye non può leggere se un alimentatore è collegato. Quindi nessun orario.", "MoveEye na po betg leger sch’in adapter è collià. Perquai nagina ura."),
    "Without mains it would last about {t}.": ("Ohne Netz würde er etwa {t} reichen.", "Sans secteur, elle tiendrait environ {t}.", "Senza rete durerebbe circa {t}.", "Senza rait tegness el radund {t}."),
    "On mains, battery {pct} %": ("Am Netz, Akku {pct} %", "Sur secteur, batterie {pct} %", "Alla rete, batteria {pct} %", "Vi da la rait, accu {pct} %"),
    "Charging, full in about {t}": ("Lädt, voll in etwa {t}", "En charge, pleine dans env. {t}", "In carica, piena tra circa {t}", "Chargia, plain en radund {t}"),
    "Charging now": ("Lädt", "En charge", "In carica", "Chargia"),
    "The panel gives {w} W, so far today {wh} Wh.": ("Vom Panel kommen gerade {w} W, heute bisher {wh} Wh.", "Le panneau donne {w} W, aujourd’hui déjà {wh} Wh.",
                                                    "Il pannello dà {w} W, oggi finora {wh} Wh.", "Dal panel vegnan gist {w} W, oz fin ussa {wh} Wh."),
    "The panel gives {w} W.": ("Vom Panel kommen gerade {w} W.", "Le panneau donne {w} W.", "Il pannello dà {w} W.", "Dal panel vegnan gist {w} W."),
    "Still calculating …": ("Rechnet noch …", "Calcul en cours …", "Sto ancora calcolando …", "Quinta anc …"),
    "The first estimate comes after about one minute.": ("Die erste Schätzung kommt nach etwa einer Minute.", "La première estimation vient après environ une minute.",
                                                        "La prima stima arriva dopo circa un minuto.", "L’emprima stimaziun vegn suenter radund ina minuta."),
    "The first estimate comes after about ten minutes.": ("Die erste Schätzung kommt nach etwa zehn Minuten.", "La première estimation vient après environ dix minutes.",
                                                         "La prima stima arriva dopo circa dieci minuti.", "L’emprima stimaziun vegn suenter radund diesch minutas."),
    "The battery is almost empty": ("Der Akku ist fast leer", "La batterie est presque vide", "La batteria è quasi scarica", "L’accu è bunamain vid"),
    "MoveEye will switch off cleanly soon.": ("MoveEye schaltet bald sauber aus.", "MoveEye s’éteindra bientôt proprement.", "MoveEye si spegnerà presto correttamente.", "MoveEye sa deactivescha prest correctamain."),
    "Better charge now.": ("Besser jetzt laden.", "Mieux vaut charger maintenant.", "Meglio caricare adesso.", "Meglier chargiar ussa."),
    "Sunrise is at {t}.": ("Sonnenaufgang ist um {t}.", "Le soleil se lève à {t}.", "L’alba è alle {t}.", "Il sulegl leva las {t}."),
    "With power saving it lasts until about {t}.": ("Mit Stromsparen reicht es etwa bis {t}.", "Avec l’économie d’énergie, elle tient jusqu’à {t} environ.",
                                                    "Con il risparmio energetico dura fino alle {t} circa.", "Cun spargnar current tegna el radund fin las {t}."),
    "Lasts about {n} days": ("Reicht etwa {n} Tage", "Tient environ {n} jours", "Dura circa {n} giorni", "Tegna radund {n} dis"),
    "Lasts roughly until {t}": ("Reicht grob bis {t}", "Tient à peu près jusqu’à {t}", "Dura all’incirca fino a {t}", "Tegna a la gronda fin {t}"),
    "Lasts until about {t}": ("Reicht etwa bis {t}", "Tient environ jusqu’à {t}", "Dura circa fino a {t}", "Tegna radund fin {t}"),
    "Longer than until sunrise ({t})": ("Länger als bis Sonnenaufgang ({t})", "Plus longtemps que le lever du soleil ({t})", "Oltre l’alba ({t})", "Pli ditg che fin la levada dal sulegl ({t})"),
    "Only estimated. It gets more exact after about one hour on the battery.": (
        "Erst geschätzt. Genauer wird es nach etwa einer Stunde auf Akku.", "Seulement estimé. Plus précis après environ une heure sur batterie.",
        "Solo una stima. Sarà più precisa dopo circa un’ora a batteria.", "Pir stimà. Pli exact vegni suenter radund in’ura cun l’accu."),
    "Only estimated, from the capacity and the consumption.": ("Nur geschätzt, aus Kapazität und Verbrauch.", "Seulement estimé, d’après la capacité et la consommation.",
                                                              "Solo una stima, da capacità e consumo.", "Mo stimà, or da la capacitad ed il consum."),
    "saves while all is quiet": ("spart, solange es ruhig ist", "économise tant que tout est calme", "risparmia finché tutto è tranquillo", "spargna uschè ditg ch’i è quiet"),
    "needs about {w} W": ("braucht etwa {w} W", "consomme environ {w} W", "consuma circa {w} W", "dovra radund {w} W"),
    "up to 1 h more when it is quiet": ("bis 1 Std. mehr, wenn es ruhig ist", "jusqu’à 1 h de plus si tout est calme", "fino a 1 h in più se tutto è tranquillo", "fin in’ura dapli, sch’i è quiet"),
    "about {n} h more when it is quiet": ("etwa {n} Std. mehr, wenn es ruhig ist", "environ {n} h de plus si tout est calme", "circa {n} h in più se tutto è tranquillo", "radund {n} uras dapli, sch’i è quiet"),
    "about {a} to {b} h more when it is quiet": ("etwa {a} bis {b} Std. mehr, wenn es ruhig ist", "environ {a} à {b} h de plus si tout est calme",
                                                 "circa {a}–{b} h in più se tutto è tranquillo", "radund {a} fin {b} uras dapli, sch’i è quiet"),
    "switching it off brings about {n} h": ("ausschalten bringt etwa {n} Std.", "la désactiver apporte environ {n} h", "spegnerla porta circa {n} h", "deactivar porta radund {n} uras"),
    "switching it off brings less than 1 h": ("ausschalten bringt weniger als 1 Std.", "la désactiver apporte moins de 1 h", "spegnerla porta meno di 1 h", "deactivar porta main ch’in’ura"),
    "about {w} W": ("etwa {w} W", "env. {w} W", "circa {w} W", "radund {w} W"),
    "Infrared lamp": ("Infrarotlicht", "Lumière infrarouge", "Luce infrarossa", "Glisch infracotschna"),
    "Thermal image": ("Wärmebild", "Image thermique", "Immagine termica", "Maletg termic"),
    "Estimated with the consumption now, about {w} W.": ("Geschätzt mit dem Verbrauch von jetzt, etwa {w} W.", "Estimé avec la consommation actuelle, environ {w} W.",
                                                        "Stimato con il consumo attuale, circa {w} W.", "Stimà cun il consum dad ussa, radund {w} W."),
    "Calculated with the consumption of the last minute, now {w} W.": ("Gerechnet mit dem Verbrauch der letzten Minute, jetzt {w} W.", "Calculé avec la consommation de la dernière minute, maintenant {w} W.",
                                                                      "Calcolato con il consumo dell’ultimo minuto, ora {w} W.", "Quintà cun il consum da l’ultima minuta, ussa {w} W."),
    "Calculated with the consumption of the last hour, now {w} W.": ("Gerechnet mit dem Verbrauch der letzten Stunde, jetzt {w} W.", "Calculé avec la consommation de la dernière heure, maintenant {w} W.",
                                                                    "Calcolato con il consumo dell’ultima ora, adesso {w} W.", "Quintà cun il consum da l’ultima ura, ussa {w} W."),
    "Calculated with the consumption measured last, now {w} W.": ("Gerechnet mit dem zuletzt gemessenen Verbrauch, jetzt {w} W.", "Calculé avec la dernière consommation mesurée, maintenant {w} W.",
                                                                 "Calcolato con l’ultimo consumo misurato, adesso {w} W.", "Quintà cun il consum mesirà l’ultima giada, ussa {w} W."),
    "At {p} % (white line) MoveEye switches off cleanly.": ("Bei {p} % (weisse Linie) schaltet MoveEye sauber aus.", "À {p} % (ligne blanche), MoveEye s’éteint proprement.",
                                                           "Al {p} % (linea bianca) MoveEye si spegne correttamente.", "Tar {p} % (lingia alva) sa deactivescha MoveEye correctamain."),
    "At {p} % MoveEye switches off cleanly.": ("Bei {p} % schaltet MoveEye sauber aus.", "À {p} %, MoveEye s’éteint proprement.", "Al {p} % MoveEye si spegne correttamente.", "Tar {p} % sa deactivescha MoveEye correctamain."),
    "Power saving mode": ("Stromsparmodus", "Mode économie d’énergie", "Risparmio energetico", "Modus da spargnar current"),
    "all settings": ("alle Einstellungen", "tous les réglages", "tutte le impostazioni", "tut ils parameters"),
    "Power calculator": ("Strom-Rechner", "Calculateur de courant", "Calcolatore di consumo", "Calculader da current"),
    "try it out": ("ausprobieren", "essayer", "prova", "empruvar"),
    "today {wh} Wh": ("heute {wh} Wh", "aujourd’hui {wh} Wh", "oggi {wh} Wh", "oz {wh} Wh"),
    "no value": ("kein Messwert", "aucune valeur", "nessun valore", "nagina valur"),
    "Sleep": ("Schlafen", "Veille", "Sospensione", "Durmir"),
    "and wake up": ("und Wecken", "et réveil", "e risveglio", "e svegliar"),
}
hx_register({k: v for k, v in _HX_AR.items() if k not in DE})

# ---- the manual: one paragraph at the end of the section with the battery ---------------------------------------------------------------------
_HELP_AR = {
    "de": "<b>🔋 Akku reicht bis … (auch im Pi-Fenster):</b> Tippe oben auf die Akku-Anzeige oder in der Karte «Akku» auf «Akku reicht bis …». Du siehst, bis wann der Akku etwa reicht und ob das bis Sonnenaufgang genügt. Gerechnet wird überall gleich, bis zur Abschaltgrenze (ab Werk 8 %): Dort schaltet MoveEye sauber aus. Im Band «Heute Nacht» heisst der Verlauf am Ende «unsicher». Eine Uhrzeit steht nur da, wenn der Verbrauch gemessen ist; vorher steht «grob bis Samstagmorgen», kurz nach dem Start «Rechnet noch …». Mit zwei Schaltern reicht es länger: Stromsparmodus und Patrouille. «Das braucht am meisten» zeigt Richtwerte, keine Messung.",
    "en": "<b>🔋 Battery lasts until … (also in the Pi window):</b> tap the battery display at the top or «Battery lasts until …» in the card «Battery». You see until when the battery lasts and whether that is enough until sunrise. Every display calculates the same way, down to the shutdown limit (8 % by default): there MoveEye switches off cleanly. In the band «Tonight» the faded end means «uncertain». A time is shown only when the consumption is measured; before that it says «roughly until Saturday morning», shortly after the start «Still calculating …». Two switches make it last longer: power saving mode and patrol. «This needs the most» shows guide values, not a measurement.",
    "fr": "<b>🔋 La batterie tient jusqu’à … (aussi dans la fenêtre du Pi) :</b> touche l’affichage de la batterie en haut ou « La batterie tient jusqu’à … » dans la carte « Batterie ». Tu vois jusqu’à quand elle tient environ et si cela suffit jusqu’au lever du soleil. Le calcul est partout le même, jusqu’à la limite d’arrêt (8 % par défaut) : MoveEye s’y éteint proprement. Dans la bande « Cette nuit », la fin estompée veut dire « incertain ». Une heure n’apparaît que si la consommation est mesurée ; avant, il est écrit « à peu près jusqu’à samedi matin », juste après le démarrage « Calcul en cours … ». Deux interrupteurs prolongent la durée : mode économie d’énergie et patrouille. « Ce qui consomme le plus » montre des valeurs indicatives, pas une mesure.",
    "it": "<b>🔋 La batteria dura fino a … (anche nella finestra del Pi):</b> tocca l’indicatore della batteria in alto o «La batteria dura fino a …» nella scheda «Batteria». Vedi fino a quando dura circa e se basta fino all’alba. Il calcolo è uguale ovunque, fino al limite di spegnimento (8 % di fabbrica): lì MoveEye si spegne correttamente. Nella fascia «Stanotte» la fine sfumata significa «incerto». Un orario appare solo se il consumo è misurato; prima c’è «all’incirca fino a sabato mattina», subito dopo l’avvio «Sto ancora calcolando …». Due interruttori la fanno durare di più: risparmio energetico e pattuglia. «Cosa consuma di più» mostra valori indicativi, non una misura.",
    "rm": "<b>🔋 L’accu tegna fin … (er en la fanestra dal Pi):</b> tutga sisum l’indicaziun da l’accu u «L’accu tegna fin …» en la carta «Accu». Ti vesas fin cura che l’accu tegna radund e sche quai tanscha fin la levada dal sulegl. Quintà vegn dapertut tuttina, fin al cunfin da deactivar (8 % da fabrica): là sa deactivescha MoveEye correctamain. En la binda «Questa notg» signifitga la fin sfumada «intschert». In’ura stat mo là, sch’il consum è mesirà; avant stat «a la gronda fin sonda damaun», curt suenter l’avviament «Quinta anc …». Cun dus interrupturs tegna el pli ditg: modus da spargnar current e patruglia. «Quai dovra il pli bler» mussa valurs directivas, nagina mesiraziun.",
}


def _help_ar(doc, lang):
    i = doc.find('<section id="alarm"')
    j = doc.find("</section>", i) if i >= 0 else -1
    return doc if j < 0 or 'id="akkureicht-help"' in doc else doc[:j] + '<p id="akkureicht-help">' + _HELP_AR[lang] + "</p>" + doc[j:]


_hp_en_ar = HELP_PAGE.find('<div lang="en">')
if _hp_en_ar > 0:
    HELP_PAGE = _help_ar(HELP_PAGE[:_hp_en_ar], "de") + _help_ar(HELP_PAGE[_hp_en_ar:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_ar(HELP_X[_L], _L)


def akku_reicht_selftest():
    """one forecast down to the shutdown limit, texts in 5 languages, rights (the cases of the sketch: werkzeuge/akku_reicht_test.py)"""
    keep = CFG.get("ups_shutdown_pct")
    try:
        CFG["ups_shutdown_pct"] = 8
        b = {"on": True, "src": "ups", "model": "x12", "pct": 86, "cap_wh": 64.8, "use_w": 4.5, "on_battery": True}
        assert abs(batt_left_h(b) - 11.232) < 0.01 and abs(batt_left_h(b, 0.9) - 14.04) < 0.01, "639zzzzzzzzzzzzzzy: down to 8 %"
        assert batt_left_h(dict(b, pct=8)) == 0 and batt_left_h(dict(b, pct=None)) is None and batt_floor({"src": "estimate"}) == 0
    finally:
        CFG["ups_shutdown_pct"] = keep
    for k in _HX_AR:
        assert DE.get(k) and all(TRX[L_].get(k) for L_ in ("fr", "it", "rm")), "639zzzzzzzzzzzzzzy: text " + k
    assert HELP_PAGE.count('id="akkureicht-help"') == 2 and all('id="akkureicht-help"' in HELP_X[L_] for L_ in ("fr", "it", "rm")), "639zzzzzzzzzzzzzzy: manual"
    for r in ("admin", "view", "family", "kid", "friend"):
        assert bool(role_allows(r, "/api/akkureicht", "GET", {})) == bool(role_allows(r, "/api/state", "GET", {})) and not (r != "admin" and role_allows(r, "/api/akkureicht", "POST", {})), "639zzzzzzzzzzzzzzy: " + r
    return "one forecast down to the shutdown limit, %d texts in 5 languages, manual, rights as the battery display" % len(_HX_AR)


SELFTEST_EXTRA.append(("«Battery lasts until …» (639zzzzzzzzzzzzzzy)", akku_reicht_selftest))
'''
zd_exec(AKKU_REICHT_PY, '639zzzzzzzzzzzzzzy_akku_reicht.py')
