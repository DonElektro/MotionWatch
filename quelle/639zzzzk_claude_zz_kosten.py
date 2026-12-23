#@ MoveEye – Teil 639zzzzk_claude_zz_kosten: Kostenkontrolle für die Cloud (Chatten mit Claude UND Blinki-Cloud, derselbe Schlüssel): Kosten jeder Antwort aus «usage» und einer Preistabelle, Monatsbudget mit Stichtag, Warnung bei 80 %, Sperre bei 0 mit einmaligem Übersteuern durch den Administrator, Seite /claude/kosten. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: blinki, programm
#@ Einstieg: _639zzzzk_claude_zz_kosten_routes() (ROUTE_HOOKS: /claude/kosten, /api/cloud/kosten (POST)), _pf_ck() (PAGE_FILTERS), ck_blocked(),
#@    ck_out_msg(), ck_load()
#@ Überschreibt: App._tk_more_bar (639zzzzk_claude_chat), _blinki_stream (639zzzzk_blinki_kern), _cc_call_once (639zzzzk_claude_y_internet),
#@    _cc_on_event (639zzzzk_claude_chat), bks_cloud (639zzzzk_blinki_zzz_steuern), blinki_answer (639zzzzk_blinki_zzz_steuern),
#@    blinki_ask (639zzzzk_blinki_zzz_steuern), blinki_cloud_ready (639zzzzk_blinki_y_cloud), blinki_job_new (639zzzzk_blinki_kern),
#@    blinki_page_state (639zzzzk_blinki_web), cc_ask (639zzzzk_claude_zz_gesicht)
#@ Startet: –
#@ Tests: werkzeuge/claude_guthaben_test.py, werkzeuge/claude_kosten_test.py, werkzeuge/dateimanager_test.py, werkzeuge/schliessen_alle_test.py,
#@    bkfrag_selftest, bks_selftest, ck_selftest
#@ Entscheide: Kosten jeder Antwort zählen (Besitzer 05.12.2026); Guthaben-Anzeige, 100 % = Budget pro Monat (Besitzer 07.12. / 08.12.2026); 5.7.0: bei 0 keine Sperre mehr – «aufgebraucht» anzeigen, weiterrechnen bis der Dienst stoppt, Betrag über dem Budget zeigen (Besitzer 19.12.2026, Codewort); Handy (≤ 760 px): 💰-Chip nur mit Prozentzahl, ohne kleinen Balken (Besitzer 20.12.2026)
# ----------------------------------------------------------------------------
# Auftrag des Besitzers (05.12.2026, bestätigt):
#  Kosten     jede Antwort der Cloud liefert «usage»: Anthropic (message_start / message_delta: input_tokens, output_tokens,
#             cache_creation_input_tokens (5 Min. / 1 Std.), cache_read_input_tokens, server_tool_use.web_search_requests /
#             web_fetch_requests; Code-Ausführung über die server_tool_use-Blöcke gezählt), OpenAI-kompatibel (prompt_tokens,
#             completion_tokens, prompt_tokens_details.cached_tokens; im Stream nur mit stream_options.include_usage – lehnt ein
#             Server das ab, einmal ohne und für diese Adresse nie mehr). Preise pro Modell als Einstellung (Text, USD pro
#             1 Mio. Tokens, Standardwerte unten), Websuche pro Anfrage, Code-Ausführung pro Ausführung (grob). Fehlt der Preis eines
#             Modells oder fehlt «usage»: «unbekannt» (gezählt, mit Hinweis) – nie still 0.
#  Budget     pro Monat in USD (0 = ohne Grenze, ab Werk), Stichtag 1–28: ab diesem Tag wieder voll. Anzeige verbraucht / Rest, USD
#             und ungefähr CHF (Kurs als Einstellung), getrennt Chat / Blinki + gesamt.
#  80 %       Push (vorhandener Weg, Notifier.info) einmal pro Zeitraum, im Chat-Kopf orange; bei 0 ebenso ein Push.
#  Sperre     Rest 0: keine Cloud-Anfragen mehr. Chat meldet es freundlich (Frage wird nicht gesendet, eine laufende Antwort hört vor
#             der nächsten Runde auf), Blinki antwortet offline (oder mit der Anleitung) und zeigt den Hinweis. Der Administrator kann
#             einmal übersteuern: gilt für die nächste Frage (Chat: die ganze Antwort mit allen Werkzeug-Runden; Blinki: die Frage /
#             die Gesprächsrunde), verfällt nach 10 Min., steht im Protokoll.
#  Daten      nur auf dem Gerät: DATA_DIR/cloud_kosten.json (0600, pro Tag / Quelle / Modell, 400 Tage), bleibt bei Updates.
#  Rechte     Seite und API nur Administrator (wie der Chat: CC_PATHS, nie mit App-Schlüssel, nicht im Bedienermodus).
#  Haken      _blinki_stream (Teil 639zzzzk_blinki_kern) wird hier umhüllt; in bks_cloud (639zzzzk_blinki_zzz_steuern, ohne Stream)
#             steht ein kleiner Haken ck_usage_body(). Spracherkennung in der Cloud wird nicht gezählt (Anleitung).
# Test: werkzeuge/claude_kosten_test.py (Ersatz-Cloud: usage -> Kosten, 80 %, Sperre, Übersteuern, Stichtag).
# ----------------------------------------------------------------------------
_CK_KEYS = {"cloud_budget_usd": 0.0, "cloud_budget_day": 1, "cloud_chf_rate": 0.80, "cloud_prices": "", "cloud_ws_usd": 0.01, "cloud_cx_usd": 0.0042}
USER_SETTINGS_DENY.update(_CK_KEYS); APPKEY_DENY_KEYS.update(_CK_KEYS)     # also without the zip: only the administrator
CLAUDE_KOSTEN_PY = r'''from datetime import date as _ckdate, timedelta as _cktd
CK_DEF = dict(_CK_KEYS)
for _k, _v in CK_DEF.items():
    CFG.setdefault(_k, _v); DEFAULTS.setdefault(_k, _v)
    if "FACTORY_CFG" in globals():
        FACTORY_CFG.setdefault(_k, _v)
CK_PATHS = ("/claude/kosten", "/api/cloud/kosten")
CC_PATHS = tuple(CC_PATHS) + CK_PATHS                     # the rights of 639zzzzk_claude_chat: only the administrator
APPKEY_DENY_PATHS.update(CK_PATHS)
LOCK_DENY_PATHS.add("/api/cloud/kosten")
# USD per 1 million tokens: input, output, cache write (5 min), cache read; optional «>N» and the 4 prices above N input tokens.
# 1 h cache write = 2 × input. Source: platform.claude.com/docs/en/about-claude/pricing (05.12.2026; Opus 5.6 / Sonnet 5.6: 21.12.2026) - the owner checks them.
CK_PRICES_DEFAULT = """# model  input  output  cache-write  cache-read   (USD per 1 million tokens)
claude-fable-5-2   8  40  10  0.20
claude-mythos-5-2  8  40  10  0.20
claude-opus-5-6    4  20  5  0.20
claude-sonnet-5-6  2  10  2.50  0.10
claude-opus-5-5    4  20  5  0.20
claude-sonnet-5-5  2  10  2.50  0.10
claude-haiku-5-5   0.10  0.50  0.125  0.01  >100000  0.50  2.50  0.625  0.05
claude-fable-5-1   10  50  12.50  0.25
claude-mythos-5-1  10  50  12.50  0.25
claude-fable-5     10  50  12.50  1
claude-mythos-5    10  50  12.50  1
claude-opus-5      5  25  6.25  0.50
claude-opus-4-8    5  25  6.25  0.50
claude-opus-4-7    5  25  6.25  0.50
claude-opus-4-6    5  25  6.25  0.50
claude-opus-4-5    5  25  6.25  0.50
claude-opus-4-1    15  75  18.75  1.50
claude-opus-4      15  75  18.75  1.50
claude-sonnet-5    2  10  2.50  0.20
claude-sonnet-4-6  3  15  3.75  0.30
claude-sonnet-4-5  3  15  3.75  0.30
claude-sonnet-4    3  15  3.75  0.30
claude-haiku-4-5   1  5  1.25  0.10
"""
CK_CX_NAMES = ("code_execution", "bash_code_execution", "text_editor_code_execution")
CK_ARM_S = 600.0                                           # an override waits at most 10 min for its question
CK = {"lock": threading.RLock(), "file": "", "data": None, "armed": None, "no_so": set(), "pcache": ("", {})}
_CK_TL = threading.local()


def ck_file():
    return CK["file"] or os.path.join(DATA_DIR, "cloud_kosten.json")


def ck_load():
    with CK["lock"]:
        if CK["data"] is None:
            d = {}
            try:
                with open(ck_file(), encoding="utf-8") as f:
                    d = json.load(f)
            except (OSError, ValueError):
                d = {}
            if not isinstance(d, dict):
                d = {}
            d.setdefault("v", 1); d.setdefault("days", {}); d.setdefault("warn", {}); d.setdefault("ovr", [])
            CK["data"] = d
        return CK["data"]


def ck_save():
    with CK["lock"]:
        d = ck_load()
        keep = (_ckdate.today() - _cktd(days=400)).isoformat()
        for k in [k for k in d["days"] if k < keep]:
            d["days"].pop(k, None)
        d["ovr"] = d["ovr"][-50:]
        p = ck_file()
        try:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            tmp = p + ".tmp"
            fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(d, f, separators=(",", ":"))
            os.replace(tmp, p)
        except OSError as e:
            log_event("sys", "Cloud costs: could not be saved (%s)" % e)


# ---- prices ---------------------------------------------------------------------------------------------------------------------
_CK_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/@-]{0,79}$")


def ck_parse_prices(text):
    """the price text -> ({model: [in, out, cw, cr, over or 0, in2, out2, cw2, cr2]}, "") or (None, English reason)"""
    out = {}
    lines = str(text or "").replace("\r", "").split("\n")
    if len(lines) > 200:
        return None, "at most 200 lines"
    for n, line in enumerate(lines, 1):
        s = line.split("#", 1)[0].strip()
        if not s:
            continue
        p = s.replace(",", " ").replace("|", " ").split()
        bad = (None, "price list: line %d is not «model input output cache-write cache-read»" % n)
        if not _CK_NAME.match(p[0]) or len(p) not in (5, 10):
            return bad
        try:
            nums = [float(x) for x in p[1:5]]
            over = 0
            if len(p) == 10:
                if not p[5].startswith(">"):
                    return bad
                over = int(p[5][1:])
                nums += [float(x) for x in p[6:10]]
        except ValueError:
            return bad
        if any(not (0 <= x <= 10000) for x in nums) or over < 0:
            return bad
        out[p[0].lower()] = nums[:4] + [over] + (nums[4:] if over else [0, 0, 0, 0])
    return out, ""


def ck_prices():
    t = str(CFG.get("cloud_prices") or "") or CK_PRICES_DEFAULT
    if CK["pcache"][0] != t:
        tab, _w = ck_parse_prices(t)
        CK["pcache"] = (t, tab if tab is not None else ck_parse_prices(CK_PRICES_DEFAULT)[0])
    return CK["pcache"][1]


_CK_SUFFIX = re.compile(r"^(-\d{8}|-latest|@.*)?$")


def ck_price_for(model):
    """the price row of a model: the name itself or the name with a date («-20260101», «-latest»); never a guess for a new model"""
    m = str(model or "").strip().lower()
    tab = ck_prices()
    if m in tab:
        return tab[m]
    best = ""
    for k in tab:
        if m.startswith(k) and _CK_SUFFIX.match(m[len(k):]) and len(k) > len(best):
            best = k
    return tab.get(best) if best else None


def ck_cost(model, u):
    """the cost of one request in USD -> (usd or None when the price / the usage is missing, normalised counts)"""
    u = u or {}
    i = lambda k: max(0, int(u.get(k) or 0))
    if u.get("fmt") == "openai":
        cached = i("cached")
        n = {"in": max(0, i("prompt") - cached), "out": i("completion"), "cw": 0, "cw1h": 0, "cr": cached, "ws": 0, "cx": 0}
    else:
        n = {"in": i("input_tokens"), "out": i("output_tokens"), "cw": i("cache_creation_input_tokens"), "cw1h": i("cw1h"),
             "cr": i("cache_read_input_tokens"), "ws": max(i("ws_blocks"), i("web_search_requests")), "cx": max(i("cx_blocks"), i("code_execution_requests"))}
    n["cw1h"] = min(n["cw1h"], n["cw"])
    tools = n["ws"] * float(CFG.get("cloud_ws_usd") or 0) + n["cx"] * float(CFG.get("cloud_cx_usd") or 0)
    p = ck_price_for(model)
    if p is None or not u.get("seen"):
        return None, n, tools
    if p[4] and n["in"] + n["cw"] + n["cr"] > p[4]:
        p = p[5:9] + [0]
    usd = (n["in"] * p[0] + n["out"] * p[1] + (n["cw"] - n["cw1h"]) * p[2] + n["cw1h"] * 2 * p[0] + n["cr"] * p[3]) / 1e6 + tools
    return usd, n, tools


# ---- the budget -----------------------------------------------------------------------------------------------------------------
def ck_period(today=None):
    """(first day, first day of the next period) for the budget day 1-28"""
    t = today or _ckdate.today()
    d = max(1, min(28, int(CFG.get("cloud_budget_day") or 1)))
    y, m = t.year, t.month
    if t.day < d:
        y, m = (y - 1, 12) if m == 1 else (y, m - 1)
    s = _ckdate(y, m, d)
    y2, m2 = (s.year + 1, 1) if s.month == 12 else (s.year, s.month + 1)
    return s, _ckdate(y2, m2, d)


def ck_sum(start, end):
    d = ck_load()
    tot = {"chat": 0.0, "blinki": 0.0, "code": 0.0, "unk": 0, "n": 0}        # code: Claude Code on the Pi (639zzzzzzzt_pi_claude)
    a, b = start.isoformat(), end.isoformat()
    with CK["lock"]:
        for day, srcs in d["days"].items():
            if a <= day < b:
                for src, models in srcs.items():
                    for _m, x in models.items():
                        tot[src if src in ("chat", "blinki", "code") else "blinki"] += float(x.get("usd") or 0)
                        tot["unk"] += int(x.get("unk") or 0); tot["n"] += int(x.get("n") or 0)
    tot["all"] = tot["chat"] + tot["blinki"] + tot["code"]
    return tot


def ck_status(today=None):
    s, e = ck_period(today)
    tot = ck_sum(s, e)
    B = max(0.0, float(CFG.get("cloud_budget_usd") or 0))
    arm = CK["armed"]
    if arm and time.time() - arm["t"] > CK_ARM_S:
        CK["armed"] = arm = None
    left = max(0.0, B - tot["all"]) if B > 0 else None
    pct = (100.0 * tot["all"] / B) if B > 0 else 0.0
    return {"budget": B, "day": int(CFG.get("cloud_budget_day") or 1), "start": s.isoformat(), "end": (e - _cktd(days=1)).isoformat(), "next": e.isoformat(),
            "spent": {"chat": round(tot["chat"], 4), "blinki": round(tot["blinki"], 4), "code": round(tot["code"], 4), "all": round(tot["all"], 4)}, "unk": tot["unk"], "n": tot["n"],
            "left": None if left is None else round(left, 4), "pct": round(pct, 1), "warn": B > 0 and pct >= 80, "out": B > 0 and tot["all"] >= B,
            "over": round(max(0.0, tot["all"] - B), 4) if B > 0 else 0.0,     # 5.7.0: what MoveEye counted beyond 0 (it does not stop any more)
            "armed": bool(arm), "rate": float(CFG.get("cloud_chf_rate") or 0)}


def ck_blocked():
    """5.7.0 (Besitzer 19.12.2026, Codewort): at 0 MoveEye does NOT stop any more - it shows «used up» and the amount over the
    budget and keeps working until the service itself stops (credit at Anthropic). Never blocks; the override stays for old calls."""
    return False


def ck_ovr_here():
    j = getattr(_CK_TL, "job", None)
    return bool(getattr(_CK_TL, "ovr", False) or (isinstance(j, dict) and j.get("ck_ovr")))


def ck_take_override(src):
    """an armed override for the next question -> True (and it is used up)"""
    with CK["lock"]:
        a = CK["armed"]
        if not a or time.time() - a["t"] > CK_ARM_S:
            CK["armed"] = None
            return False
        CK["armed"] = None
        ck_load()["ovr"].append({"t": int(time.time()), "who": a["who"], "src": src})
    ck_save()
    log_event("sys", "Cloud costs: budget used up - one request allowed by %s (%s)" % (a["who"], src))
    return True


def ck_out_msg(lang=None):
    st = ck_status()
    return trf("The cloud budget of this month is used up - no more cloud requests until {day}. The administrator can allow one more request (💰 Cloud costs).",
               lang, day=ck_date(st["next"], lang))


def ck_date(iso, lang=None):
    try:
        y, m, d = [int(x) for x in iso.split("-")]
        return "%d.%d.%d" % (d, m, y) if cur_lang(lang) != "en" else "%d-%02d-%02d" % (y, m, d)
    except (ValueError, AttributeError):
        return str(iso)


def ck_push(text):
    try:
        w = WATCH_REF.get("w")
        if w is not None and getattr(w, "notifier", None) is not None:
            w.notifier.info(text, title="{name}: " + tr("Cloud costs"), topic="claude")      # 635d
    except Exception as e:
        log_event("sys", "Cloud costs: push failed (%s)" % type(e).__name__)


def ck_check_warn():
    """80 % and used up: one push each per period (and one line in the log)"""
    st = ck_status()
    if st["budget"] <= 0:
        return
    with CK["lock"]:
        w = ck_load()["warn"]
        msg = None
        if st["out"] and w.get("p100") != st["start"]:
            w["p100"] = w["p80"] = st["start"]
            msg = trf("Cloud budget used up: ${spent} of ${budget}. MoveEye keeps working until the credit at the service runs out and shows the amount over the budget (new budget from {day}).", None, spent="%.2f" % st["spent"]["all"],
                      budget="%.2f" % st["budget"], day=ck_date(st["next"]))
        elif st["warn"] and not st["out"] and w.get("p80") != st["start"]:
            w["p80"] = st["start"]
            msg = trf("Cloud budget: {pct} % used (${spent} of ${budget}), ${left} left until {day}.", None, pct=int(st["pct"]), spent="%.2f" % st["spent"]["all"],
                      budget="%.2f" % st["budget"], left="%.2f" % (st["left"] or 0), day=ck_date(st["next"]))
    if msg:
        ck_save()
        log_event("sys", "Cloud costs: " + ("budget used up" if st["out"] else "80 % of the budget used"))
        ck_push(msg)


def ck_record(src, model, u, today=None):
    """one answer of the cloud: add its cost (or «unknown») to the day / source / model"""
    usd, n, tools = ck_cost(model, u)
    day = (today or _ckdate.today()).isoformat()
    m = str(model or "?")[:80]
    with CK["lock"]:
        x = ck_load()["days"].setdefault(day, {}).setdefault(src, {}).setdefault(m, {"n": 0, "usd": 0.0, "unk": 0})
        x["n"] += 1
        x["usd"] = round(float(x.get("usd") or 0) + (usd if usd is not None else tools), 6)
        if usd is None:
            x["unk"] = int(x.get("unk") or 0) + 1
        for k, v in n.items():
            x[k] = int(x.get(k) or 0) + v
    ck_save()
    if usd is None:
        log_event("sys", "Cloud costs: cost unknown for «%s» (%s) - enter its price under 💰 Cloud costs" % (m, "no price" if ck_price_for(m) is None else "no usage"))
    ck_check_warn()
    return usd


def ck_usage_body(src, model, fmt, d):
    """an answer without stream (639zzzzk_blinki_zzz_steuern, bks_cloud): its «usage» -> ck_record (never raises)"""
    try:
        u = (d or {}).get("usage") if isinstance(d, dict) else None
        x = {"seen": isinstance(u, dict)}
        if fmt == "anthropic":
            x.update({k: v for k, v in (u or {}).items() if isinstance(v, (int, float))})
            _ck_more(x, u or {})
            for b in (d.get("content") or []):
                if isinstance(b, dict) and b.get("type") == "server_tool_use":
                    _ck_block(x, b)
        else:
            _ck_oa(x, u or {})
        ck_record(src, model, x)
    except Exception as e:
        log_event("sys", "Cloud costs: not counted (%s)" % type(e).__name__)


def _ck_more(x, u):
    cc = u.get("cache_creation")
    if isinstance(cc, dict):
        x["cw1h"] = int(cc.get("ephemeral_1h_input_tokens") or 0)
    st = u.get("server_tool_use")
    if isinstance(st, dict):
        for k, v in st.items():
            if isinstance(v, (int, float)):
                x[k] = v


def _ck_block(x, b):
    nm = str(b.get("name") or "")
    if nm == "web_search":
        x["ws_blocks"] = x.get("ws_blocks", 0) + 1
    elif nm in CK_CX_NAMES:
        x["cx_blocks"] = x.get("cx_blocks", 0) + 1


def _ck_oa(x, u):
    x["fmt"] = "openai"
    x["prompt"] = int(u.get("prompt_tokens") or 0); x["completion"] = int(u.get("completion_tokens") or 0)
    x["cached"] = int((u.get("prompt_tokens_details") or {}).get("cached_tokens") or 0) if isinstance(u.get("prompt_tokens_details"), dict) else 0


def _ck_collector(x, fmt):
    def f(ev):
        if not isinstance(ev, dict):
            return
        x["ev"] = True
        if fmt == "openai":
            if isinstance(ev.get("usage"), dict):
                x["seen"] = True; _ck_oa(x, ev["usage"])
            return
        t = ev.get("type")
        u = (ev.get("message") or {}).get("usage") if t == "message_start" else ev.get("usage") if t == "message_delta" else None
        if isinstance(u, dict):
            x["seen"] = True
            x.update({k: v for k, v in u.items() if isinstance(v, (int, float))})   # message_delta: the totals so far
            _ck_more(x, u)
        if t == "content_block_start" and isinstance(ev.get("content_block"), dict) and ev["content_block"].get("type") == "server_tool_use":
            _ck_block(x, ev["content_block"])
    return f


_blinki_stream_ck = _blinki_stream


# wraps: _blinki_stream (639zzzzk_blinki_kern) - only requests to the cloud (with a model): collect «usage», count the cost
def _blinki_stream(j, host, port, path, headers, messages, tls=False, body_extra=None):   # + 639zzzzk_claude_zz_kosten
    be = dict(body_extra or {})
    model = be.get("model")
    if not model:
        return _blinki_stream_ck(j, host, port, path, headers, messages, tls, body_extra)
    fmt = "openai" if str(path).endswith("/chat/completions") else "anthropic"
    src = "chat" if "cid" in j else "blinki"
    url = "%s:%s%s" % (host, port, path)
    if fmt == "openai" and url not in CK["no_so"] and be.get("stream_options", 0) == 0:
        be["stream_options"] = {"include_usage": True}
    x = {}
    col = _ck_collector(x, fmt)
    orig = j.get("on_event")

    def both(ev):
        col(ev)
        if orig is not None:
            orig(ev)
    j["on_event"] = both
    try:
        try:
            return _blinki_stream_ck(j, host, port, path, headers, messages, tls, be)
        except BlinkiEngineError as e:
            if not (e.status == 400 and "stream_options" in be and "stream_options" in str(e.body) and not x.get("ev")):
                raise
            CK["no_so"].add(url)
            be.pop("stream_options", None)
            log_event("sys", "Cloud costs: the service refuses «stream_options» - costs of this service unknown")
            return _blinki_stream_ck(j, host, port, path, headers, messages, tls, be)
    finally:
        j["on_event"] = orig
        if x.get("ev"):
            try:
                ck_record(src, model, x)
            except Exception as e:
                log_event("sys", "Cloud costs: not counted (%s)" % type(e).__name__)


# ---- the chat: no request when used up (unless the administrator allowed one) ----------------------------------------------------
_cc_ask_ck = cc_ask


def ck_local_confirm(a, k):
    """True: the message is «So sei es» for open actions in the folder (639zzzzk_claude_werkzeuge / _z_regeln) - no cloud, no cost"""
    try:
        cid = k.get("cid") if "cid" in k else (a[0] if a else None)
        q = k.get("q") if "q" in k else (a[1] if len(a) > 1 else "")
        if not cid or not ccf_phrase_ok(q):
            return False
        return any(cid in (globals().get(n) or {}).get("pending", {}) for n in ("CCF", "CCM"))
    except Exception:
        return False


# wraps: cc_ask (639zzzzk_claude_chat)
def cc_ask(*a, **k):                                           # + 639zzzzk_claude_zz_kosten: the budget first
    L = k.get("lang") if "lang" in k else (a[4] if len(a) > 4 else None)
    if cc_cloud_ok() and ck_blocked() and not ck_local_confirm(a, k):
        if not ck_take_override("chat"):
            return None, ck_out_msg(L)
        _CK_TL.ovr = True
        try:
            return _cc_ask_ck(*a, **k)
        finally:
            _CK_TL.ovr = False
    return _cc_ask_ck(*a, **k)


_cc_on_event_ck = _cc_on_event


# wraps: _cc_on_event (639zzzzk_claude_chat) - called in cc_ask before the answer starts: the override goes with the job
def _cc_on_event(j):                                           # + 639zzzzk_claude_zz_kosten
    if getattr(_CK_TL, "ovr", False):
        j["ck_ovr"] = True
    return _cc_on_event_ck(j)


_cc_call_once_ck = _cc_call_once


# wraps: _cc_call_once (639zzzzk_claude_chat, 639zzzzk_claude_y_internet) - every round of an answer: still budget?
def _cc_call_once(j, drop):                                    # + 639zzzzk_claude_zz_kosten
    if not j.get("ck_ovr") and ck_blocked():
        raise RuntimeError(ck_out_msg(j.get("lang")))
    return _cc_call_once_ck(j, drop)


# ---- Blinki: used up = the cloud is «not ready» (offline or the manual instead), the override for one question ------------------
_blinki_cloud_ready_ck = blinki_cloud_ready


# wraps: blinki_cloud_ready (639zzzzk_blinki_y_cloud)
def blinki_cloud_ready(ignore_switch=False):                   # + 639zzzzk_claude_zz_kosten
    r = _blinki_cloud_ready_ck(ignore_switch)
    if r and not ignore_switch and ck_blocked() and not ck_ovr_here():
        return False
    return r


_blinki_ask_ck = blinki_ask


# wraps: blinki_ask
def blinki_ask(mode, q, lang=None, prev=None, who="web", client="", extra=None):   # + 639zzzzk_claude_zz_kosten: an allowed request
    if _blinki_cloud_ready_ck() and ck_blocked() and not ck_ovr_here() and ck_take_override("blinki"):
        _CK_TL.ovr = True
        try:
            return _blinki_ask_ck(mode, q, lang, prev, who, client, extra)
        finally:
            _CK_TL.ovr = False
    return _blinki_ask_ck(mode, q, lang, prev, who, client, extra)


_blinki_job_new_ck = blinki_job_new


# wraps: blinki_job_new (639zzzzk_blinki_kern)
def blinki_job_new(mode, q, lang, messages, extra=None):       # + 639zzzzk_claude_zz_kosten: the override goes with the job
    if getattr(_CK_TL, "ovr", False):
        extra = dict(extra or {}, ck_ovr=True)
    return _blinki_job_new_ck(mode, q, lang, messages, extra)


_blinki_answer_ck = blinki_answer


# wraps: blinki_answer
def blinki_answer(j):                                          # + 639zzzzk_claude_zz_kosten: the job of this thread (override)
    _CK_TL.job = j
    try:
        return _blinki_answer_ck(j)
    finally:
        _CK_TL.job = None


if "bks_cloud" in globals():
    _bks_cloud_ck = bks_cloud

    # wraps: bks_cloud (639zzzzk_blinki_zzz_steuern)
    def bks_cloud(system, msgs, tools, max_tokens=700, image=None, lang=None):   # + 639zzzzk_claude_zz_kosten
        if ck_blocked() and not ck_ovr_here():
            raise RuntimeError(ck_out_msg(lang))
        return _bks_cloud_ck(system, msgs, tools, max_tokens, image, lang)


_blinki_page_state_ck = blinki_page_state


# wraps: blinki_page_state (639zzzzk_blinki_web)
def blinki_page_state(lang=None, role="admin", perms=None):    # + 639zzzzk_claude_zz_kosten: the hint for everybody, the numbers for the administrator
    st = _blinki_page_state_ck(lang, role, perms)
    try:
        if _blinki_cloud_ready_ck():
            s = ck_status()
            st["ck"] = {"out": s["out"], "msg": ck_out_msg(lang) if s["out"] else ""}
            if role == "admin":
                st["ck"].update(ck_brief(s))
    except Exception:
        pass
    return st


def ck_brief(s=None):
    s = s or ck_status()
    b = {"budget": s["budget"], "left": s["left"], "spent": s["spent"]["all"], "pct": s["pct"], "warn": s["warn"], "out": s["out"], "unk": s["unk"], "over": s.get("over", 0.0),
         "armed": s["armed"], "rate": s["rate"]}
    try:
        b.update(ck_gauge(s["left"], s["budget"]))
    except Exception:
        pass
    return b


# ---- the credit gauge (Besitzer 07.12.2026, 100 % = budget: Besitzer 08.12.2026): 100 % = the budget per month of «Cloud costs»,
# the bar = left / budget (like the page «Cloud costs»). Without a budget (0 = no limit) no bar. The old «top-up» logic (100 % = the
# credit after the last top-up) is gone; an old «full» in cloud_kosten.json is simply not read any more.
def ck_gauge(left, budget=None):
    """the credit -> {"full": USD of 100 % = budget (None without a budget), "gpct": 0-100, "lvl": "g" (>= 30 %) / "y" (< 30 %) / "r" (< 10 %)}"""
    try:
        B = float(budget if budget is not None else CFG.get("cloud_budget_usd") or 0)
    except (TypeError, ValueError):
        B = 0.0
    if left is None or B <= 0:
        return {"full": None, "gpct": None, "lvl": ""}
    x = max(0.0, float(left))
    p = max(0, min(100, int(round(100.0 * x / B))))
    return {"full": round(B, 4), "gpct": p, "lvl": "r" if p < 10 else "y" if p < 30 else "g"}


# ---- history and settings ----------------------------------------------------------------------------------------------------------
def ck_history(days=62):
    """the last days: [{day, rows: [{src, model, n, usd, unk, in, out}], usd}] (newest first)"""
    d = ck_load()
    keep = (_ckdate.today() - _cktd(days=days - 1)).isoformat()
    out = []
    with CK["lock"]:
        for day in sorted((k for k in d["days"] if k >= keep), reverse=True):
            rows = []
            for src in ("chat", "blinki", "code"):
                for m, x in sorted(d["days"][day].get(src, {}).items()):
                    rows.append({"src": src, "model": m, "n": int(x.get("n") or 0), "usd": round(float(x.get("usd") or 0), 4), "unk": int(x.get("unk") or 0),
                                 "in": int(x.get("in") or 0) + int(x.get("cw") or 0) + int(x.get("cr") or 0), "out": int(x.get("out") or 0),
                                 "ws": int(x.get("ws") or 0), "cx": int(x.get("cx") or 0)})
            out.append({"day": day, "rows": rows, "usd": round(sum(r["usd"] for r in rows), 4)})
    return out


def ck_models_unpriced():
    d = ck_load()
    ms = {m for day in d["days"].values() for k, src in day.items() if k != "code" for m in src}    # code: the cost comes from Claude Code
    m0 = str(CFG.get("blinki_cloud_model") or "")
    if m0:
        ms.add(m0)
    return sorted(m for m in ms if m != "?" and ck_price_for(m) is None)


def ck_view(lang=None):
    s = ck_status()
    return {"status": s, "hist": ck_history(), "unpriced": ck_models_unpriced(), "ovr": ck_load()["ovr"][-10:][::-1],
            "set": {"budget": s["budget"], "day": s["day"], "rate": s["rate"], "ws": float(CFG.get("cloud_ws_usd") or 0), "cx": float(CFG.get("cloud_cx_usd") or 0),
                    "prices": str(CFG.get("cloud_prices") or "") or CK_PRICES_DEFAULT, "own": bool(CFG.get("cloud_prices"))}}


def _ck_num(v, lo, hi):
    try:
        x = float(str(v).replace(",", ".").replace("'", "").strip())
    except (TypeError, ValueError):
        return None
    return x if lo <= x <= hi else None


def ck_set(d, who="admin"):
    """the settings (only the administrator) -> (ok, English reason)"""
    new = {}
    for key, k, lo, hi in (("budget", "cloud_budget_usd", 0, 100000), ("rate", "cloud_chf_rate", 0.01, 100), ("ws", "cloud_ws_usd", 0, 10), ("cx", "cloud_cx_usd", 0, 10)):
        if key in d:
            x = _ck_num(d[key], lo, hi)
            if x is None:
                return False, "invalid value"
            new[k] = x
    if "day" in d:
        x = _ck_num(d["day"], 1, 28)
        if x is None or x != int(x):
            return False, "Budget day: 1 to 28"
        new["cloud_budget_day"] = int(x)
    if "prices" in d:
        t = str(d["prices"] or "").replace("\r", "")
        if len(t) > 20000:
            return False, "invalid value"
        if t.strip() == CK_PRICES_DEFAULT.strip() or not t.strip():
            t = ""
        elif ck_parse_prices(t)[0] is None:
            return False, ck_parse_prices(t)[1]
        new["cloud_prices"] = t
    CFG.update(new)
    save_settings()
    log_event("sys", "Cloud costs: settings changed by %s (%s)" % (who, ", ".join(sorted(new)) or "-"))
    ck_check_warn()
    return True, ""


def ck_arm(who):
    if not ck_blocked():
        return False, "The budget is not used up."
    CK["armed"] = {"t": time.time(), "who": str(who or "admin")[:40]}
    log_event("sys", "Cloud costs: %s allows one more cloud request" % CK["armed"]["who"])
    return True, ""


def ck_reason_tr(err, L):
    m = re.match(r"^price list: line (\d+) is not «model input output cache-write cache-read»$", err or "")
    if m:
        return trf("Price list: line {n} is not «model input output cache-write cache-read».", L, n=m.group(1))
    return tr(err, L)


def _639zzzzk_claude_zz_kosten_routes(app, reply, body):       # + 639zzzzk_claude_zz_kosten: /claude/kosten and /api/cloud/kosten
    from flask import Response, request, g

    def lang_(d=None):
        return norm_lang((d or {}).get("lang") or request.args.get("lang") or CFG.get("lang"))

    def guard(L):
        if getattr(g, "role", "admin") != "admin" or getattr(g, "appkey", None) or CFG.get("lock_on"):
            return reply({"ok": False, "error": tr("Only the administrator", L)}, 403)
        return None

    @app.route("/claude/kosten")
    def ck_page():
        no = guard(lang_())
        if no is not None:
            return no
        return Response(render_page(CK_PAGE, "more"), mimetype="text/html", headers={"Cache-Control": "no-store"})

    @app.route("/api/cloud/kosten", methods=["GET", "POST"])
    def ck_api():
        d = body() if request.method == "POST" else {}
        L = lang_(d)
        no = guard(L)
        if no is not None:
            return no
        if request.method == "GET":
            if request.args.get("kurz"):
                return reply({"ok": True, "ck": ck_brief()})
            return reply({"ok": True, "view": ck_view(L)})
        a = str(d.get("action") or "")
        who = getattr(g, "user", "") or "admin"
        if a == "set":
            ok_, err = ck_set(d, who)
        elif a == "override":
            ok_, err = ck_arm(who)
        else:
            ok_, err = False, "unknown action"
        return reply({"ok": ok_, "error": None if ok_ else ck_reason_tr(err, L), "view": ck_view(L)}, 200 if ok_ else 400)


ROUTE_HOOKS.append(_639zzzzk_claude_zz_kosten_routes)     # Phase 2 (P8a): the web routes of this part, in part order (550)


# ---- the page /claude/kosten ----------------------------------------------------------------------------------------------------------
CK_PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="referrer" content="no-referrer">
<title>MoveEye - Cloud costs</title>
<style>
/*BASECSS*/
.ck-back{display:inline-flex;align-items:center;min-height:40px;text-decoration:none;color:var(--acc);font-weight:600}
.ck-big{font-size:30px;font-weight:500;line-height:1.2;margin:2px 0 10px;font-variant-numeric:tabular-nums}.ck-big small{font-size:16px;font-weight:400;color:var(--mut)}
#ck-now>.u-prog{margin:0 0 10px}#ck-now>.w>i{background:var(--yel)}#ck-now>.o>i{background:var(--red)}
#ck-now{padding-bottom:0}#ck-now.u-bl>.u-row{width:calc(100% + 28px);margin:0 -14px;padding:6px 14px}#ck-now .u-mut+.u-row,#ck-now .ck-warn+.u-row{margin-top:12px;border-top:.5px solid var(--line)}
#ck-now>.u-row::before{left:14px}#ck-now .u-v small{display:block;font-size:12px}.ck-warn{color:var(--red);font-size:14px;line-height:1.35;margin:10px 0 0}
.ck-tab{width:100%;border-collapse:collapse;font-size:15px}.ck-tab td{padding:7px 0;vertical-align:middle;overflow-wrap:anywhere}
.ck-tab tr.d td{font-weight:500;padding-top:12px;border-top:.5px solid var(--line)}.ck-tab tr.d:first-child td{border-top:0}.ck-tab td.r{text-align:right;white-space:nowrap;padding-left:10px;font-variant-numeric:tabular-nums}.ck-tab .m{font-size:13px;color:var(--mut)}
.ck-hb{display:block;height:5px;border-radius:3px;background:var(--acc);min-width:2px;margin-top:4px}
#ck-form textarea#ck-prices{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:12px;min-height:220px}
.ck-row{display:flex;flex-wrap:wrap;gap:10px;margin-top:14px}.ck-msg{margin:8px 0 0;font-size:14px}.ck-msg.e{color:var(--red)}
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
  <a class="ck-back" href="/claude" id="ck-back">‹ Chat with Claude</a>
  <h2 class="u-h"><span class="u-ic">💰</span><span id="ck-title">Cloud costs</span></h2>
  <section class="u-bl u-pad" id="ck-now"></section>
  <p class="u-sub" id="ck-note"></p>
  <h3 class="u-sub" id="ck-hist-t">History</h3>
  <section class="u-bl" id="ck-hist"><div id="ck-hist-s"></div><details class="u-fold" id="ck-all" data-mwb-skip><summary class="u-row u-go u-act"><span class="u-t" id="ck-all-t">All days and models</span></summary><div class="u-in" id="ck-hist-b"></div></details></section>
  <div class="u-bl" data-u-set><details class="u-fold" id="ck-set" data-mwb-skip><summary class="u-row u-go"><span class="u-ic">⚙️</span><span class="u-t" id="ck-set-t">Budget and prices</span><span class="u-v" id="ck-set-v"></span></summary><form class="u-in" id="ck-form"></form></details></div>
</main>
<script>
/*COMMON*/
/*CKDE*/
(async function () {
  try { await initAppearance(); } catch (e) {}
  const $i = id => document.getElementById(id);
  const E = (tag, cls, txt) => { const x = document.createElement(tag); if (cls) x.className = cls; if (txt != null) x.textContent = txt; return x; };
  const L = () => { try { return LANG || "de"; } catch (e) { return "de"; } };
  const api = async (b) => { try { const r = await fetch("/api/cloud/kosten", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(Object.assign({lang: L()}, b))});
    return await r.json(); } catch (e) { return {ok: false, error: t("No connection to MoveEye.")}; } };
  const usd = x => x == null ? "–" : "$" + (x > 0 && x < 0.01 ? x.toFixed(4) : x.toFixed(2));
  const chf = (x, r) => x == null || !r ? "" : "≈ CHF " + (x * r).toFixed(2);
  const dt = s => { const p = String(s).split("-"); return L() === "en" ? s : (+p[2]) + "." + (+p[1]) + "." + p[0]; };
  let V = null, msgEl = null;
  document.title = "MoveEye – " + t("Cloud costs");
  $i("ck-back").textContent = "‹ " + t("Chat with Claude"); $i("ck-title").textContent = t("Cloud costs");
  $i("ck-hist-t").textContent = t("History"); $i("ck-all-t").textContent = t("All days and models"); $i("ck-set-t").textContent = t("Budget and prices");
  $i("ck-note").textContent = t("Estimated from the token counts of each answer and the prices below - the bill of the service counts.");
  function now() {
    const S = V.status, b = $i("ck-now"), big = E("div", "ck-big", usd(S.spent.all) + " "); b.textContent = "";
    b.appendChild(E("div", "u-mut", dt(S.start) + " – " + dt(S.end))); b.appendChild(big);
    big.appendChild(E("small", "", S.budget > 0 ? t("of") + " " + usd(S.budget) + " " + t("spent") : t("spent") + " · " + t("no budget set")));
    if (S.budget > 0) {
      const bar = E("div", S.out ? "o" : S.warn ? "w" : ""); UI.prog(bar, S.pct, t("Budget and prices")); b.appendChild(bar);
      b.appendChild(E("div", "u-mut", usd(S.left) + " " + t("left") + " " + chf(S.left, S.rate) + " · " + Math.round(S.pct) + " % " + t("spent") + " · " + t("full again on") + " " + dt(S.next)));
    }
    if (S.unk) b.appendChild(E("div", "ck-warn", "⚠ " + t("Requests with unknown cost") + ": " + S.unk + " – " + t("enter the price of the model below")));
    if (V.unpriced.length) b.appendChild(E("div", "ck-warn", "⚠ " + t("No price for") + ": " + V.unpriced.join(", ")));
    if (S.out) {      // 5.7.0: no block any more - «used up» and what was counted beyond 0
      b.appendChild(E("p", "ck-warn", "⛔ " + t("Budget used up: MoveEye keeps working until the credit at the service runs out.")));
      b.appendChild(E("p", "ck-warn", "⚠ " + usd(S.over || 0) + " " + t("over the budget")));
    } else if (S.warn) b.appendChild(E("p", "ck-warn", "⚠ " + t("Over 80 % of the budget used.")));
    if (V.ovr.length) b.appendChild(E("div", "u-mut", t("Allowed despite the budget") + ": " + V.ovr.map(o => new Date(o.t * 1000).toLocaleString() + " (" + o.who + ", " + o.src + ")").join(" · ")));
    if (S.budget <= 0 && !b.querySelector(".u-mut+.u-mut,.ck-warn")) b.appendChild(E("div", "u-mut", chf(S.spent.all, S.rate)));
    [["💬", t("Chat with Claude"), S.spent.chat], ["🦉", "Blinki", S.spent.blinki]].concat(S.spent.code ? [["🛠", "Claude Code", S.spent.code]] : []).concat([["Σ", t("Total"), S.spent.all]]).forEach(([i, n, x]) => {
      const r = UI.row({ic: i, t: n, v: usd(x)}); r.lastChild.appendChild(E("small", "", chf(x, S.rate))); b.appendChild(r); });
  }
  function hist() {
    const box = $i("ck-hist-b"), sm = $i("ck-hist-s"); box.textContent = sm.textContent = "";
    const iso = n => { const d = new Date(); d.setDate(d.getDate() - n); return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0"); };
    const sum = (a, z) => V.hist.reduce((n, d) => n + (d.day >= a && d.day <= z ? d.usd : 0), 0), mo = iso((new Date().getDay() + 6) % 7);     // the week from Monday
    [["Today", iso(0), iso(0)], ["Yesterday", iso(1), iso(1)], ["This week", mo, iso(0)]].forEach(([n, a, z]) => sm.appendChild(UI.row({t: t(n), v: usd(sum(a, z))})));
    if (!V.hist.length) { box.appendChild(E("p", "u-mut", t("No cloud requests yet."))); return; }
    const mx = Math.max(0.0001, ...V.hist.map(d => d.usd)), tb = E("table", "ck-tab");
    V.hist.forEach(d => {
      const tr = E("tr", "d"); tr.appendChild(E("td", "", dt(d.day))); const c = E("td", "r", usd(d.usd)); tr.appendChild(c); tb.appendChild(tr);
      d.rows.forEach(r => { const x = E("tr"), a = E("td"); a.appendChild(E("span", "", (r.src === "chat" ? "💬 " : r.src === "code" ? "🛠 " : "🦉 ") + r.model));
        a.appendChild(E("div", "m", r.n + " " + t("requests") + " · " + Math.round(r.in / 1000) + "k " + t("tokens in") + " · " + Math.round(r.out / 1000) + "k " + t("tokens out")
          + (r.ws ? " · 🌐 " + r.ws : "") + (r.cx ? " · 🧪 " + r.cx : "") + (r.unk ? " · ⚠ " + r.unk + " " + t("unknown") : "")));
        const hb = E("span", "ck-hb"); hb.style.width = Math.max(1, Math.round(100 * r.usd / mx)) + "%"; a.appendChild(hb);
        x.appendChild(a); x.appendChild(E("td", "r", usd(r.usd) + (r.unk ? " +?" : ""))); tb.appendChild(x); });
    });
    box.appendChild(tb);
  }
  function say(m, bad) { if (msgEl) { msgEl.textContent = m || ""; msgEl.className = "ck-msg" + (bad ? " e" : ""); } }
  function form() {
    const f = $i("ck-form"); if (f.contains(document.activeElement)) return; f.textContent = ""; const s = V.set; $i("ck-set-v").textContent = +s.budget > 0 ? "$" + s.budget : "";
    const fld = (id, label, val, attrs) => { const l = E("label", "u-f"), i = E(attrs && attrs.area ? "textarea" : "input"); i.id = id; i.value = val;
      if (!(attrs && attrs.area)) { i.type = "text"; i.inputMode = "decimal"; } i.autocomplete = "off"; i.spellcheck = false; l.append(label, i); f.appendChild(l); return i; };
    const b = fld("ck-budget", t("Budget per month in USD (0 = no limit)"), s.budget), d = fld("ck-day", t("Budget day (1-28): from this day the budget is full again"), s.day);
    const r = fld("ck-rate", t("Exchange rate: CHF per 1 USD (only for the display)"), s.rate);
    const w = fld("ck-ws", t("Web search: USD per search"), s.ws), x = fld("ck-cx", t("Code execution: USD per run (rough)"), s.cx);
    const p = fld("ck-prices", t("Prices per model: input, output, cache write, cache read in USD per 1 million tokens"), s.prices, {area: true});
    f.appendChild(E("div", "u-mut", t("One line per model. The name as the service names it; a date at the end («-20261201») is found too. Optional «>100000» and four prices for long questions.")));
    msgEl = E("div", "ck-msg"); f.appendChild(msgEl);
    const row = E("div", "ck-row"), save = E("button", "", "💾 " + t("Save")), def = E("button", "sec", "↺ " + t("Standard prices")); save.type = "submit"; def.type = "button"; save.id = "ck-save";
    def.onclick = () => { p.value = ""; save.click(); };
    row.append(save, def); f.appendChild(row);
    f.onsubmit = async ev => { ev.preventDefault(); const j = await api({action: "set", budget: b.value, day: d.value, rate: r.value, ws: w.value, cx: x.value, prices: p.value});
      if (document.activeElement) document.activeElement.blur(); if (j.view) { V = j.view; paint(); } say(j.ok ? "✓ " + t("Saved") : j.error, !j.ok); };
  }
  function paint() { if (!V) return; now(); hist(); form(); }
  async function load() { try { const j = await (await fetch("/api/cloud/kosten?lang=" + L(), {cache: "no-store"})).json(); if (j && j.view) { V = j.view; paint(); } } catch (e) {} setTimeout(load, 15000); }
  load();
})();
</script>
</body></html>
"""

# ---- the head of the chat (/claude) and the page /blinki: a short display ------------------------------------------------------------
CK_CHAT_JS = """<style>html:is(.cc-full,.cc-face-on) #cc-sum-k{display:none}#ck-head{display:none}html.cc-full #ck-head,html.cc-face-on #ck-head{display:inline-flex;flex-direction:column;align-items:center;justify-content:center;gap:1px;line-height:1}
#ck-head .ck-hp{font-size:11px;font-weight:700;font-variant-numeric:tabular-nums;white-space:nowrap}#ck-head .ck-hp:empty{display:none}
#ck-chip{display:block;color:var(--txt);text-decoration:none;font-size:15px;font-weight:500;padding:11px 14px;border-top:.5px solid var(--line)}#ck-chip.ck-g{display:flex;flex-direction:column;gap:8px}
#ck-chip .ck-gb{display:block;height:5px;border-radius:3px;background:var(--line);overflow:hidden}
#ck-chip .ck-gb b{display:block;height:100%;border-radius:6px;background:var(--grn);min-width:2px}
#ck-chip.y .ck-gb b{background:var(--yel)}#ck-chip.r .ck-gb b{background:var(--red)}
#ck-chip .ck-gw{font-size:13px;color:var(--red)}</style>
<script>
/*CKDE*/
(function () {
  const usd = x => "$" + (x > 0 && x < 0.01 ? x.toFixed(4) : x.toFixed(2));
  let el = null;
  async function tick() {
    let j = null; try { j = await (await fetch("/api/cloud/kosten?kurz=1", {cache: "no-store"})).json(); } catch (e) {}
    const anchor = document.getElementById("cc-chip");
    if (j && j.ok && anchor) {
      const c = j.ck, gauge = c.budget > 0 && c.left != null && c.full != null, lv = gauge ? c.lvl : "";
      if (!el) { el = document.createElement("a"); el.id = "ck-chip"; el.href = "/claude/kosten"; anchor.after(el); }
      // credit gauge (07.12.2026, 08.12.2026): «💰 $61.42 of $190.00 left · 32 %» and a bar; 100 % = the budget per month
      const txt = (c.out ? "⛔ " + t("Budget used up") + " · ⚠ " + usd(c.over || 0) + " " + t("over the budget") + " · " : "")
        + (gauge ? (c.out ? "" : "💰 ") + usd(c.left) + " " + t("of") + " " + usd(c.full) + " " + t("left") + " · " + c.gpct + " %" : c.out ? "" : "💰 " + usd(c.spent) + " " + t("this month"));
      el.className = gauge ? "ck-g " + lv : "";
      el.textContent = ""; const ln = document.createElement("span"); ln.className = "ck-gt"; ln.textContent = txt.replace(/ · $/, ""); el.appendChild(ln);
      if (gauge) { const bar = document.createElement("span"), f = document.createElement("b"); bar.className = "ck-gb"; f.style.width = c.gpct + "%"; bar.appendChild(f); el.appendChild(bar);
        bar.setAttribute("role", "meter"); bar.setAttribute("aria-valuemin", "0"); bar.setAttribute("aria-valuemax", "100"); bar.setAttribute("aria-valuenow", String(c.gpct)); }
      if (lv === "r" && c.warn && !c.out) { const w = document.createElement("span"); w.className = "ck-gw"; w.textContent = "⚠ " + t("Over 80 % of the budget used."); el.appendChild(w); }
      el.style.color = !gauge && (c.out || c.warn) ? "var(--red)" : ""; el.title = t("Cloud costs");
      const hot = c.out || c.warn || lv === "r", col = hot ? "var(--red)" : lv === "y" ? "var(--yel)" : "";
      let hb = document.getElementById("ck-head"), fb = document.getElementById("cc-full-x");   // ⛶ full screen: 💰 in the head, before × (4.55: ⛶ only below)
      if (!hb && fb) { hb = document.createElement("button"); hb.type = "button"; hb.className = "sec"; hb.id = "ck-head";
        hb.onclick = () => { location.href = "/claude/kosten"; }; fb.before(hb); }
      // 4.66.0 (owner 09.12.2026): below 💰 the share of the monthly budget still left («24 %»; without a budget no number), also in the face mode
      if (hb) { hb.textContent = ""; const em = document.createElement("span"), pc = document.createElement("small"); em.textContent = c.out ? "⛔" : "💰";
        pc.className = "ck-hp"; pc.textContent = gauge && c.gpct != null ? c.gpct + " %" : ""; hb.append(em, pc); hb.title = ln.textContent; hb.setAttribute("aria-label", t("Cloud costs") + ": " + ln.textContent);
        hb.style.color = col; hb.style.borderColor = col; }
    }
    setTimeout(tick, document.hidden ? 60000 : 15000);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", tick); else tick();
})();
</script>
"""
CK_BLINKI_JS = """<script>
/*CKDE*/
(function () {
  const usd = x => "$" + (x > 0 && x < 0.01 ? x.toFixed(4) : x.toFixed(2));
  function E(tag, cls, txt) { const x = document.createElement(tag); if (cls) x.className = cls; if (txt != null) x.textContent = txt; return x; }
  function hook(what, a, S) {
    if (what === "paint") { const st = a; let h = document.getElementById("ck-bk-hint");
      if (st && st.ck && st.ck.out) { if (!h) { h = E("div", "bkp-sub"); h.id = "ck-bk-hint"; h.style.color = "var(--red)"; const c = document.getElementById("bk-chip"); if (c) c.after(h); }
        h.textContent = "☁ " + st.ck.msg; } else if (h) h.remove(); }
    if (what === "settings" && a && S && S.ck && S.ck.budget != null) { const c = S.ck, d = UI.row({ic: "💰", href: "/claude/kosten", t: t("Cloud costs"), sub: (c.budget > 0 ? usd(c.spent) + " " + t("of") + " " + usd(c.budget) + " · " + usd(c.left) + " " + t("left")
        : usd(c.spent) + " " + t("this month")) + (c.unk ? " · ⚠ " + c.unk + " " + t("unknown") : "")}); d.id = "ck-bk-set"; a.appendChild(d); }
  }
  (function wait(n) { if (window.MWBK && window.MWBK.hooks) { window.MWBK.hooks.push(hook); if (window.MWBK.S) hook("paint", window.MWBK.S); } else if (n < 200) setTimeout(() => wait(n + 1), 50); })(0);
})();
</script>
"""
if "ck-chip" not in CLAUDE_CHAT_PAGE and CLAUDE_CHAT_PAGE.count("</body>") == 1:
    CLAUDE_CHAT_PAGE = CLAUDE_CHAT_PAGE.replace("</body>", CK_CHAT_JS + "</body>", 1)
if "ck-bk-hint" not in BLINKI_PAGE and BLINKI_PAGE.count("</body>") == 1:
    BLINKI_PAGE = BLINKI_PAGE.replace("</body>", CK_BLINKI_JS + "</body>", 1)

# ---- the status bar of the main page (07.12.2026): «💰 80 %» with a mini bar, only the administrator, only with a known credit ----
CK_HEAD_CHIP = ('<span class="badge" id="b-ck" data-view="b-ck" data-vgroup="Header" data-vlabel="API credit" hidden role="link" tabindex="0" '
                'style="cursor:pointer">💰</span>')
CK_HEAD_JS = """<style>#b-ck{align-items:center;gap:5px;white-space:nowrap}#b-ck:not([hidden]){display:inline-flex}
#b-ck .ck-mb{display:inline-block;width:24px;height:6px;border-radius:3px;background:rgba(128,128,128,.35);overflow:hidden;flex:none}
#b-ck .ck-mb b{display:block;height:100%;background:currentColor;min-width:1px}
#b-ck.ck-g{color:var(--grn);border-color:var(--grn)}#b-ck.ck-y{color:var(--yel);border-color:var(--yel)}#b-ck.ck-r{color:var(--red);border-color:var(--red)}
@media(max-width:760px){header>.chips>#b-ck{order:3}
  body:not(.mwb-sum-open) header:not(.hx)>.chips:has(>.mwb-sum)>#b-ck:not([hidden]):not(.vh){display:inline-flex!important;min-height:44px;box-sizing:border-box;border-radius:14px;
    padding:0 .45rem;gap:3px;font-size:.75rem}
  header>.chips>#b-ck .ck-mb{display:none!important}}   /* phone: owner 20.12.2026 «💰 11 %» without the mini bar («👁 1» fits in line 1 also with «🛡 Wachsam») */
@media(max-width:430px){body:not(.mwb-sum-open) header:not(.hx)>.chips:has(>.mwb-sum)>#b-ck{padding:0 .4rem;gap:2px}}   /* narrow phone: 4.77 (owner 12.12.2026) «💰 22 %» with the number */</style>
<script>
(function () {
  try { Object.assign(I18N.de, /*CKHDE*/{}); } catch (e) {}
  const usd = x => "$" + (x > 0 && x < 0.01 ? x.toFixed(4) : x.toFixed(2));
  let C = null, at = 0, busy = false, adm = false;
  async function load() {
    if (busy) return; busy = true; at = Date.now();
    try { const j = await (await fetch("/api/cloud/kosten?kurz=1", {cache: "no-store"})).json(); C = j && j.ok ? j.ck : null; } catch (e) { C = null; }
    busy = false; paint();
  }
  function paint() {
    const b = document.getElementById("b-ck"); if (!b) return;
    const c = adm ? C : null, show = !!(c && c.budget > 0 && c.left != null && c.full != null);
    b.hidden = !show || (typeof HIDDEN !== "undefined" && HIDDEN.has("b-ck"));
    if (!show) return;
    b.className = "badge ck-" + (c.lvl || "g");                // own colours (not red / yel): no «hint» in the summary line, green >= 30 %, yellow < 30 %, red < 10 %
    b.textContent = "💰";                                       // «💰 80 %» (narrow spaces) and the mini bar
    const n = document.createElement("span"), m = document.createElement("i"), f = document.createElement("b"); n.className = "ck-n"; n.textContent = "\u202f" + c.gpct + "\u202f%" + (c.out && c.over > 0 ? "\u202f+" + usd(c.over) : "");
    m.className = "ck-mb"; f.style.width = c.gpct + "%"; m.appendChild(f); b.append(n, m);
    b.title = t("API credit") + ": " + usd(c.left) + " " + t("of") + " " + usd(c.full) + " " + t("left") + " · " + c.gpct + " %"
      + (c.out ? " · " + usd(c.over || 0) + " " + t("over the budget") : "");
    b.setAttribute("aria-label", b.title);
  }
  function go() { location.href = "/claude"; }
  function head(s) {
    adm = !!(s && s.me && s.me.role === "admin" && !(s.lock && s.lock.on));
    if (adm && Date.now() - at > 30000) load();
    paint();
  }
  function hook() {
    const b = document.getElementById("b-ck");
    if (b && !b.dataset.ck) { b.dataset.ck = "1"; b.onclick = go; b.onkeydown = e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); go(); } }; }
    const base = window.tidyHeader;
    if (typeof base !== "function" || base.ck) return;
    const w = function (s, c) { try { head(s); } catch (e) {} return base.apply(this, arguments); };
    w.ck = true; window.tidyHeader = w;
  }
  hook();
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", hook);
})();
</script>
"""
_CK_OK_CHIP = '<span class="badge grn" id="b-ok" hidden style="cursor:pointer">✓ ok</span>'
if 'id="b-ck"' not in WEB_PAGE and WEB_PAGE.count(_CK_OK_CHIP) == 1 and WEB_PAGE.count("</body>") == 1:
    WEB_PAGE = WEB_PAGE.replace(_CK_OK_CHIP, _CK_OK_CHIP + "\n  " + CK_HEAD_CHIP, 1).replace("</body>", CK_HEAD_JS + "</body>", 1)


# PAGE_FILTERS (P8b): früher Hülle um render_page
def _pf_ck(out, active, page):                               # + 639zzzzk_claude_zz_kosten: German texts of the cost display
    if "/*CKDE*/" in out:
        out = out.replace("/*CKDE*/", "Object.assign(I18N.de, " + json.dumps(_CK_DE, ensure_ascii=False).replace("</", "<\\/") + ");", 1)
    return out


PAGE_FILTERS.append(_pf_ck)


# ---- the window (Tk): Mehr → «💰 Cloud costs» opens the page in the browser ----------------------------------------------------------
if GUI_OK:
    _ck_tk_more_base = App._tk_more_bar

    def _ck_tk_more_bar(self, parent):
        f = _ck_tk_more_base(self, parent)
        row = max([int(x.grid_info().get("row", 0)) for x in f.grid_slaves()] + [-1]) + 1
        self._fbtn(f, "💰 " + tr("Cloud costs"), lambda: self._open_page("/claude/kosten")).grid(row=row, column=0, sticky="ew", padx=(0, 6), pady=(0, 6))
        return f

    # wraps: App._tk_more_bar (after 639zzzzk_claude_chat)
    App._tk_more_bar = _ck_tk_more_bar


# ---- texts: (Deutsch, Français, Italiano, Rumantsch) -------------------------------------------------------------------------------
CK_TX = {
    "History": ("Verlauf", "Historique", "Cronologia", "Istorgia"),
    "All days and models": ("Alle Tage und Modelle", "Tous les jours et modèles", "Tutti i giorni e modelli", "Tut ils dis e models"),
    "Today": ("Heute", "Aujourd’hui", "Oggi", "Oz"), "Yesterday": ("Gestern", "Hier", "Ieri", "Ier"), "This week": ("Diese Woche", "Cette semaine", "Questa settimana", "Questa emna"),
    "Cloud costs": ("Cloud-Kosten", "Coûts du cloud", "Costi del cloud", "Custs dal cloud"),
    "Budget and prices": ("Budget und Preise", "Budget et prix", "Budget e prezzi", "Budget e pretschs"),
    "left": ("übrig", "restant", "rimanenti", "restant"),
    "spent": ("verbraucht", "dépensé", "speso", "consumà"),
    "of": ("von", "sur", "di", "da"),
    "no budget set": ("kein Budget gesetzt", "aucun budget fixé", "nessun budget impostato", "nagin budget fixà"),
    "full again on": ("wieder voll am", "de nouveau plein le", "di nuovo pieno il", "puspè plain ils"),
    "Total": ("Gesamt", "Total", "Totale", "Total"),
    "this month": ("diesen Monat", "ce mois", "questo mese", "quest mais"),
    "requests": ("Anfragen", "requêtes", "richieste", "dumondas"),
    "tokens in": ("Tokens rein", "jetons entrée", "token in entrata", "tokens en"),
    "tokens out": ("Tokens raus", "jetons sortie", "token in uscita", "tokens or"),
    "unknown": ("unbekannt", "inconnu", "sconosciuto", "nunenconuschent"),
    "Requests with unknown cost": ("Anfragen mit unbekannten Kosten", "Requêtes au coût inconnu", "Richieste con costo sconosciuto", "Dumondas cun custs nunenconuschents"),
    "enter the price of the model below": ("unten den Preis des Modells eintragen", "saisis le prix du modèle ci-dessous", "inserisci il prezzo del modello qui sotto",
                                           "endatescha sutvart il pretsch dal model"),
    "No price for": ("Kein Preis für", "Pas de prix pour", "Nessun prezzo per", "Nagin pretsch per"),
    "Budget used up: Chat and Blinki send no more cloud requests.": ("Budget aufgebraucht: Chat und Blinki schicken keine Cloud-Anfragen mehr.",
        "Budget épuisé : la discussion et Blinki n’envoient plus de requêtes au cloud.", "Budget esaurito: chat e Blinki non inviano più richieste al cloud.",
        "Budget consumà: il chat e Blinki na tramettan nagins dumondas pli al cloud."),
    "Allow one more request": ("Eine Anfrage erlauben", "Autoriser encore une requête", "Consenti ancora una richiesta", "Permetter anc ina dumonda"),
    "Allowed: the next question goes to the cloud (10 min)": ("Erlaubt: die nächste Frage geht in die Cloud (10 Min.)",
        "Autorisé : la prochaine question part au cloud (10 min)", "Consentito: la prossima domanda va al cloud (10 min)", "Permess: la proxima dumonda va al cloud (10 min)"),
    "Over 80 % of the budget used.": ("Über 80 % des Budgets verbraucht.", "Plus de 80 % du budget utilisé.", "Oltre l’80 % del budget usato.", "Dapli che 80 % dal budget consumà."),
    "Estimated from the token counts of each answer and the prices below - the bill of the service counts.": (
        "Geschätzt aus den Token-Zahlen jeder Antwort und den Preisen unten – massgebend ist die Rechnung des Dienstes.",
        "Estimé à partir des jetons de chaque réponse et des prix ci-dessous – seule la facture du service fait foi.",
        "Stimato dai token di ogni risposta e dai prezzi qui sotto – fa fede la fattura del servizio.",
        "Stimà a basa dals tokens da mintga resposta e dals pretschs sutvart – decisiv è il quint dal servetsch."),
    "Allowed despite the budget": ("Trotz Budget erlaubt", "Autorisé malgré le budget", "Consentito nonostante il budget", "Permess malgrà il budget"),
    "No cloud requests yet.": ("Noch keine Cloud-Anfragen.", "Pas encore de requêtes au cloud.", "Ancora nessuna richiesta al cloud.", "Anc nagins dumondas al cloud."),
    "Budget per month in USD (0 = no limit)": ("Budget pro Monat in USD (0 = ohne Grenze)", "Budget par mois en USD (0 = sans limite)", "Budget al mese in USD (0 = senza limite)",
                                               "Budget per mais en USD (0 = senza limit)"),
    "Budget day (1-28): from this day the budget is full again": ("Stichtag (1–28): ab diesem Tag ist das Budget wieder voll",
        "Jour de référence (1–28) : dès ce jour le budget est de nouveau plein", "Giorno di riferimento (1–28): da questo giorno il budget è di nuovo pieno",
        "Di da referenza (1–28): a partir da quest di è il budget puspè plain"),
    "Exchange rate: CHF per 1 USD (only for the display)": ("Kurs: CHF pro 1 USD (nur für die Anzeige)", "Taux : CHF pour 1 USD (seulement pour l’affichage)",
                                                            "Cambio: CHF per 1 USD (solo per la visualizzazione)", "Curs: CHF per 1 USD (mo per la vista)"),
    "Web search: USD per search": ("Websuche: USD pro Suche", "Recherche web : USD par recherche", "Ricerca web: USD per ricerca", "Tschertga en il web: USD per tschertga"),
    "Code execution: USD per run (rough)": ("Code-Ausführung: USD pro Ausführung (grob)", "Exécution de code : USD par exécution (approximatif)",
                                            "Esecuzione di codice: USD per esecuzione (approssimativo)", "Execuziun da code: USD per execuziun (approximativ)"),
    "Prices per model: input, output, cache write, cache read in USD per 1 million tokens": (
        "Preise pro Modell: Eingabe, Ausgabe, Cache schreiben, Cache lesen in USD pro 1 Million Tokens",
        "Prix par modèle : entrée, sortie, écriture cache, lecture cache en USD par million de jetons",
        "Prezzi per modello: input, output, scrittura cache, lettura cache in USD per 1 milione di token",
        "Pretschs per model: endataziun, output, scriver cache, leger cache en USD per 1 milliun tokens"),
    "One line per model. The name as the service names it; a date at the end («-20261201») is found too. Optional «>100000» and four prices for long questions.": (
        "Eine Zeile pro Modell. Der Name so, wie der Dienst ihn nennt; ein Datum am Ende («-20261201») wird auch gefunden. Optional «>100000» und vier Preise für lange Fragen.",
        "Une ligne par modèle. Le nom tel que le service le nomme ; une date à la fin («-20261201») est aussi reconnue. En option «>100000» et quatre prix pour les longues questions.",
        "Una riga per modello. Il nome come lo chiama il servizio; anche una data alla fine («-20261201») viene trovata. Facoltativo «>100000» e quattro prezzi per domande lunghe.",
        "Ina lingia per model. Il num sco ch’il servetsch al numna; ina data a la fin («-20261201») vegn era chattada. Opziunal «>100000» e quatter pretschs per dumondas lungas."),
    "Save": ("Speichern", "Enregistrer", "Salva", "Memorisar"),
    "Saved": ("Gespeichert", "Enregistré", "Salvato", "Memorisà"),
    "Standard prices": ("Standardpreise", "Prix standard", "Prezzi standard", "Pretschs standard"),
    "Budget used up": ("Budget aufgebraucht", "Budget épuisé", "Budget esaurito", "Budget consumà"),
    "over the budget": ("über dem Budget", "au-delà du budget", "oltre il budget", "sur il budget ora"),
    "Budget used up: MoveEye keeps working until the credit at the service runs out.": (
        "Budget aufgebraucht: MoveEye rechnet weiter, bis das Guthaben beim Dienst leer ist.",
        "Budget épuisé : MoveEye continue jusqu’à ce que le crédit du service soit vide.",
        "Budget esaurito: MoveEye continua finché il credito del servizio è finito.",
        "Budget consumà: MoveEye lavura vinavant fin ch’il credit tar il servetsch è consumà."),
    "Cloud budget used up: ${spent} of ${budget}. MoveEye keeps working until the credit at the service runs out and shows the amount over the budget (new budget from {day}).": (
        "Cloud-Budget aufgebraucht: ${spent} von ${budget}. MoveEye rechnet weiter, bis das Guthaben beim Dienst leer ist, und zeigt, wie viel über dem Budget verbraucht wird (neues Budget ab {day}).",
        "Budget cloud épuisé : ${spent} sur ${budget}. MoveEye continue jusqu’à ce que le crédit du service soit vide et montre le montant au-delà du budget (nouveau budget dès le {day}).",
        "Budget cloud esaurito: ${spent} di ${budget}. MoveEye continua finché il credito del servizio è finito e mostra l’importo oltre il budget (nuovo budget dal {day}).",
        "Budget dal cloud consumà: ${spent} da ${budget}. MoveEye lavura vinavant fin ch’il credit tar il servetsch è consumà e mussa la summa sur il budget ora (nov budget a partir dal {day})."),
    "Only the administrator": ("Nur der Administrator", "Seulement l’administrateur", "Solo l’amministratore", "Mo l’administratur"),
    "The budget is not used up.": ("Das Budget ist nicht aufgebraucht.", "Le budget n’est pas épuisé.", "Il budget non è esaurito.", "Il budget n’è betg consumà."),
    "Budget day: 1 to 28": ("Stichtag: 1 bis 28", "Jour de référence : 1 à 28", "Giorno di riferimento: da 1 a 28", "Di da referenza: 1 fin 28"),
    "Price list: line {n} is not «model input output cache-write cache-read».": (
        "Preisliste: Zeile {n} ist nicht «Modell Eingabe Ausgabe Cache-schreiben Cache-lesen».",
        "Liste de prix : la ligne {n} n’est pas «modèle entrée sortie écriture-cache lecture-cache».",
        "Listino: la riga {n} non è «modello input output scrittura-cache lettura-cache».",
        "Glista da pretschs: la lingia {n} n’è betg «model endataziun output scriver-cache leger-cache»."),
    "The cloud budget of this month is used up - no more cloud requests until {day}. The administrator can allow one more request (💰 Cloud costs).": (
        "Das Cloud-Budget dieses Monats ist aufgebraucht – keine Cloud-Anfragen mehr bis {day}. Der Administrator kann eine Anfrage erlauben (💰 Cloud-Kosten).",
        "Le budget cloud de ce mois est épuisé – plus de requêtes au cloud jusqu’au {day}. L’administrateur peut autoriser encore une requête (💰 Coûts du cloud).",
        "Il budget cloud di questo mese è esaurito – nessuna richiesta al cloud fino al {day}. L’amministratore può consentire ancora una richiesta (💰 Costi del cloud).",
        "Il budget dal cloud da quest mais è consumà – nagins dumondas al cloud fin ils {day}. L’administratur po permetter anc ina dumonda (💰 Custs dal cloud)."),
    "Cloud budget used up: ${spent} of ${budget} - no more cloud requests until {day}.": (
        "Cloud-Budget aufgebraucht: ${spent} von ${budget} – keine Cloud-Anfragen mehr bis {day}.",
        "Budget cloud épuisé : ${spent} sur ${budget} – plus de requêtes au cloud jusqu’au {day}.",
        "Budget cloud esaurito: ${spent} di ${budget} – nessuna richiesta al cloud fino al {day}.",
        "Budget dal cloud consumà: ${spent} da ${budget} – nagins dumondas al cloud fin ils {day}."),
    "Cloud budget: {pct} % used (${spent} of ${budget}), ${left} left until {day}.": (
        "Cloud-Budget: {pct} % verbraucht (${spent} von ${budget}), ${left} übrig bis {day}.",
        "Budget cloud : {pct} % utilisé (${spent} sur ${budget}), ${left} restant jusqu’au {day}.",
        "Budget cloud: {pct} % usato (${spent} di ${budget}), ${left} rimanenti fino al {day}.",
        "Budget dal cloud: {pct} % consumà (${spent} da ${budget}), ${left} restant fin ils {day}."),
    "No connection to MoveEye.": ("Keine Verbindung zu MoveEye.", "Pas de connexion à MoveEye.", "Nessuna connessione a MoveEye.", "Nagina connexiun cun MoveEye."),
    "Chat with Claude": ("Chatten mit Claude", "Discuter avec Claude", "Chatta con Claude", "Chattar cun Claude"),
    "API credit": ("API-Guthaben", "Crédit API", "Credito API", "Credit API"),
}
hx_register(CK_TX)
_CK_DE = {_k: DE.get(_k, _k) for _k in CK_TX}
_CK_DE.update({k: DE[k] for k in ("More",) if DE.get(k)})
WEB_PAGE = WEB_PAGE.replace("/*CKHDE*/{}", json.dumps({_k: _CK_DE[_k] for _k in ("API credit", "of", "over the budget")}, ensure_ascii=False).replace("</", "<\\/"), 1)

# ---- the manual: a section after «Chat with Claude» -----------------------------------------------------------------------------------
_HELP_CK = {
    "de": ('<section id="cloud-kosten" data-icon="💰"><h2>Cloud-Kosten und Budget</h2><ul>'
           '<li><b>Was:</b> Chatten mit Claude und Blinki in der Cloud nutzen denselben Schlüssel und kosten Geld. MoveEye rechnet jede Antwort aus den '
           'Token-Zahlen des Dienstes («usage») und einer Preistabelle aus – getrennt Chat / Blinki und gesamt, pro Tag und Modell. Geschätzt: massgebend '
           'ist die Rechnung des Dienstes. Spracherkennung in der Cloud wird nicht gezählt.</li>'
           '<li><b>Wo:</b> im Chat-Kopf «💰 $3.20 von $10.00 · 32 %» (antippen) oder Mehr → «💰 Cloud-Kosten» im Fenster; die Seite zeigt verbraucht / Rest in USD und ungefähr CHF '
           'und den Verlauf. Nur der Administrator.</li>'
           '<li><b>Guthaben-Balken:</b> mit Budget zeigt der Chat «💰 $79.71 von $100.00 übrig · 80 %» mit Balken, die Statusleiste oben «💰 80 %» (antippen öffnet '
           'den Chat; nur der Administrator). 100 % = Monatsbudget (Einstellung «Budget»), z. B. «$61.42 von $190.00 übrig · 32 %» – '
           'gleich wie die Seite «Cloud-Kosten». Grün ab 30 %, gelb unter 30 %, rot unter 10 %. Ohne Budget kein Balken.</li>'
           '<li><b>Budget:</b> pro Monat in USD (0 = ohne Grenze, ab Werk), Stichtag 1–28: ab diesem Tag ist es wieder voll. Bei 80 % eine Push-Nachricht und der '
           'Chat-Kopf wird rot; bei 0 zeigt MoveEye «Budget aufgebraucht» (Push), rechnet aber weiter, bis das Guthaben beim Dienst (Anthropic) leer ist, '
           'und zeigt, wie viel über dem Budget verbraucht wurde (ab 5.7.0, vorher war bei 0 Schluss).</li>'
           '<li><b>Preise:</b> eine Zeile pro Modell (USD pro 1 Million Tokens: Eingabe, Ausgabe, Cache schreiben, Cache lesen), dazu Websuche pro Suche und '
           'Code-Ausführung grob pro Ausführung. Die Standardpreise stammen von Anthropic (Stand 5.12.2026) – bitte prüfen. Fehlt ein Preis, zählt die Anfrage '
           'als «unbekannt» (mit Hinweis), nie als 0. OpenAI-kompatible Dienste: Preise selbst eintragen.</li>'
           '<li><b>Daten:</b> nur auf dem Gerät (cloud_kosten.json), bleiben bei Updates.</li>'
           '</ul></section>\n'),
    "en": ('<section id="cloud-kosten" data-icon="💰"><h2>Cloud costs and budget</h2><ul>'
           '<li><b>What:</b> Chat with Claude and Blinki in the cloud use the same key and cost money. MoveEye works out every answer from the token counts of the '
           'service («usage») and a price list – Chat / Blinki apart and in total, per day and model. An estimate: the bill of the service counts. Speech '
           'recognition in the cloud is not counted.</li>'
           '<li><b>Where:</b> in the head of the chat «💰 $3.20 of $10.00 · 32 %» (tap it) or More → «💰 Cloud costs» in the window; the page shows used / left in USD and '
           'roughly CHF and the history. Administrator only.</li>'
           '<li><b>Credit bar:</b> with a budget the chat shows «💰 $79.71 of $100.00 left · 80 %» with a bar, the status bar at the top «💰 80 %» (tap it to open '
           'the chat; administrator only). 100 % = the budget per month (setting «Budget»), e.g. «$61.42 of $190.00 left · 32 %» – '
           'the same as the page «Cloud costs». Green from 30 %, yellow below 30 %, red below 10 %. Without a budget no bar.</li>'
           '<li><b>Budget:</b> per month in USD (0 = no limit, the default), budget day 1–28: from this day it is full again. At 80 % a push message and the head '
           'of the chat turns red; at 0 MoveEye shows «Budget used up» (push) but keeps working until the credit at the service (Anthropic) runs out, '
           'and shows how much was used over the budget (from 5.7.0; before, it stopped at 0).</li>'
           '<li><b>Prices:</b> one line per model (USD per 1 million tokens: input, output, cache write, cache read), plus web search per search and code execution '
           'roughly per run. The standard prices come from Anthropic (as of 5.12.2026) – please check them. Without a price a request counts as «unknown» (with a '
           'hint), never as 0. OpenAI-compatible services: enter the prices yourself.</li>'
           '<li><b>Data:</b> only on the device (cloud_kosten.json), kept at updates.</li>'
           '</ul></section>\n'),
    "fr": ('<section id="cloud-kosten" data-icon="💰"><h2>Coûts du cloud et budget</h2><ul>'
           '<li>La discussion avec Claude et Blinki dans le cloud utilisent la même clé et coûtent de l’argent. MoveEye estime chaque réponse à partir des jetons '
           '(«usage») et d’une liste de prix – discussion / Blinki séparés et au total, par jour et modèle. Seule la facture du service fait foi.</li>'
           '<li>Budget par mois en USD (0 = sans limite), jour de référence 1–28. À 80 % un message push ; à 0 «Budget épuisé», mais MoveEye continue jusqu’à ce que le crédit du service soit vide '
           'et montre le montant au-delà du budget. Prix standard d’Anthropic (5.12.2026) – à vérifier ; sans prix : «inconnu», jamais 0.</li>'
           '<li>Données seulement sur l’appareil, conservées lors des mises à jour. Administrateur seulement.</li>'
           '<li>Barre du crédit : avec un budget, la discussion montre «💰 $79.71 sur $100.00 restant · 80 %» avec une barre, la barre d’état en haut «💰 80 %» (toucher '
           'ouvre la discussion). 100 % = budget mensuel (p. ex. « $61.42 sur $190.00 restant · 32 % »). Vert dès 30 %, jaune sous 30 %, rouge sous 10 %.</li>'
           '</ul></section>\n'),
    "it": ('<section id="cloud-kosten" data-icon="💰"><h2>Costi del cloud e budget</h2><ul>'
           '<li>La chat con Claude e Blinki nel cloud usano la stessa chiave e costano denaro. MoveEye stima ogni risposta dai token («usage») e da un listino – '
           'chat / Blinki separati e in totale, per giorno e modello. Fa fede la fattura del servizio.</li>'
           '<li>Budget al mese in USD (0 = senza limite), giorno di riferimento 1–28. All’80 % un messaggio push; a 0 «Budget esaurito», ma MoveEye continua finché il credito del servizio è finito '
           'e mostra l’importo oltre il budget. Prezzi standard di Anthropic (5.12.2026) – da verificare; senza prezzo: «sconosciuto», mai 0.</li>'
           '<li>Dati solo sul dispositivo, conservati negli aggiornamenti. Solo amministratore.</li>'
           '<li>Barra del credito: con un budget la chat mostra «💰 $79.71 di $100.00 rimanenti · 80 %» con una barra, la barra di stato in alto «💰 80 %» (toccare apre '
           'la chat). 100 % = budget mensile (p. es. «$61.42 di $190.00 rimanenti · 32 %»). Verde da 30 %, giallo sotto 30 %, rosso sotto 10 %.</li>'
           '</ul></section>\n'),
    "rm": ('<section id="cloud-kosten" data-icon="💰"><h2>Custs dal cloud e budget</h2><ul>'
           '<li>Il chat cun Claude e Blinki en il cloud dovran la medema clav e custan daners. MoveEye stima mintga resposta a basa dals tokens («usage») e d’ina glista '
           'da pretschs – chat / Blinki separads ed en total, per di e model. Decisiv è il quint dal servetsch.</li>'
           '<li>Budget per mais en USD (0 = senza limit), di da referenza 1–28. Tar 80 % in messadi push; tar 0 «Budget consumà», ma MoveEye lavura vinavant fin ch’il credit tar il servetsch è consumà '
           'e mussa la summa sur il budget ora. Pretschs standard dad Anthropic (5.12.2026) – controllar; senza pretsch: «nunenconuschent», mai 0.</li>'
           '<li>Datas mo sin l’apparat, restan tar actualisaziuns. Mo administratur.</li>'
           '<li>Barra dal credit: cun in budget mussa il chat «💰 $79.71 da $100.00 restant · 80 %» cun ina barra, la barra da status sura «💰 80 %» (tutgar avra il '
           'chat). 100 % = budget mensil (p. ex. «$61.42 da $190.00 restant · 32 %»). Verd a partir da 30 %, mellen sut 30 %, cotschen sut 10 %.</li>'
           '</ul></section>\n'),
}


def _help_ck(doc, lang):
    if 'id="cloud-kosten"' in doc or not _HELP_CK.get(lang):
        return doc
    i = doc.find('<section id="tips"')
    return doc[:i] + _HELP_CK[lang] + doc[i:] if i >= 0 else doc


_hp_en_ck = HELP_PAGE.find('<div lang="en">') if isinstance(HELP_PAGE, str) else -1
if _hp_en_ck > 0:
    HELP_PAGE = _help_ck(HELP_PAGE[:_hp_en_ck], "de") + _help_ck(HELP_PAGE[_hp_en_ck:], "en")
for _L in ("fr", "it", "rm"):
    if isinstance(HELP_X, dict) and HELP_X.get(_L):
        HELP_X[_L] = _help_ck(HELP_X[_L], _L)


# ---- self-test (no network, a file of its own) ----------------------------------------------------------------------------------------
def ck_selftest():
    import tempfile as _tf
    assert all(DE.get(k) and all(TRX[L].get(k) for L in ("fr", "it", "rm")) for k in CK_TX), "texts in 5 languages"
    assert not any("ß" in v[0] for v in CK_TX.values()), "Swiss German: no ß"
    assert ck_parse_prices(CK_PRICES_DEFAULT)[0] and ck_parse_prices("x 1 2")[0] is None
    for r in ("view", "family", "kid", "custom"):
        assert not any(role_allows(r, p, m, {}) for p in CK_PATHS for m in ("GET", "POST")), "only the administrator: " + r
    assert all(p in APPKEY_DENY_PATHS for p in CK_PATHS) and 'id="cloud-kosten"' in HELP_PAGE and "ck-chip" in CLAUDE_CHAT_PAGE and "ck-bk-hint" in BLINKI_PAGE
    old = {k: CFG.get(k) for k in CK_DEF}
    keep = (CK["file"], CK["data"], CK["armed"])
    tmp = _tf.mkdtemp(prefix="mw_ck_selftest_")
    try:
        CK.update(file=os.path.join(tmp, "k.json"), data=None, armed=None)
        CFG.update({k: v for k, v in CK_DEF.items()})
        CFG.update(cloud_budget_usd=1.0, cloud_budget_day=15)
        assert ck_gauge(61.42, 190.0) == {"full": 190.0, "gpct": 32, "lvl": "g"}, "credit gauge: 100 % = the budget (61.42 of 190 = 32 %)"
        assert ck_gauge(56.0, 190.0)["lvl"] == "y" and ck_gauge(19.0, 190.0)["lvl"] == "y" and ck_gauge(18.0, 190.0)["lvl"] == "r", "credit gauge: colours"
        assert ck_gauge(190.0, 190.0)["gpct"] == 100 and ck_gauge(0.0, 190.0)["gpct"] == 0, "credit gauge: full / empty"
        assert ck_gauge(None, 190.0)["full"] is None and ck_gauge(5.0, 0.0) == {"full": None, "gpct": None, "lvl": ""}, "credit gauge: no budget, no bar"
        assert "b-ck" in WEB_PAGE and "API credit" in _CK_DE, "credit gauge in the status bar"
        usd, _n, _t = ck_cost("claude-opus-5-5-20261201", {"seen": True, "input_tokens": 100000, "output_tokens": 10000, "cache_read_input_tokens": 1000000,
                                                        "web_search_requests": 2})
        assert abs(usd - (0.4 + 0.2 + 0.2 + 0.02)) < 1e-9, usd
        assert ck_price_for("claude-opus-5-6") and ck_price_for("claude-sonnet-5-6"), "5.6 has its own prices"
        assert ck_cost("claude-opus-5-9", {"seen": True, "input_tokens": 10})[0] is None, "new model: unknown, never a guess"
        assert ck_period(_ckdate(2026, 12, 14)) == (_ckdate(2026, 11, 15), _ckdate(2026, 12, 15)) and ck_period(_ckdate(2026, 1, 15))[0] == _ckdate(2026, 1, 15)
        ck_record("chat", "claude-opus-5-5", {"seen": True, "input_tokens": 200000})
        s = ck_status()
        assert s["warn"] and not s["out"] and ck_load()["warn"].get("p80") == s["start"], s
        ck_record("blinki", "claude-opus-5-5", {"seen": True, "output_tokens": 10000})
        assert not ck_blocked() and ck_status()["out"] and ck_status()["over"] >= 0, "5.7.0: used up = shown, never blocked"
        assert oct(os.stat(ck_file()).st_mode & 0o777) == "0o600"
    finally:
        CFG.update(old)
        CK.update(file=keep[0], data=keep[1], armed=keep[2])
        shutil.rmtree(tmp, ignore_errors=True)
    return "prices, period, 80 %, used up, override once, private file, texts, only the administrator"


SELFTEST_EXTRA.append(("Cloud costs: prices, budget, 80 %, used up, override (639zzzzk_claude_zz_kosten)", ck_selftest))
'''
zd_exec(CLAUDE_KOSTEN_PY, '639zzzzk_claude_zz_kosten.py')
