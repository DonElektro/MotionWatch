#@ MoveEye – Teil 639zzzzk_claude_chat: «Chatten mit Claude» – ein normaler Chat mit dem Cloud-Dienst von Blinki (Adresse, Schlüssel, Format), getrennt von Blinki: ohne Werkzeuge, ohne MoveEye-Daten, mehrere Gespräche auf dem Gerät, nur Administrator. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: blinki, programm
#@ Einstieg: _ra_639zzzzk_claude_chat() (ROLE_HOOKS), _639zzzzk_claude_chat_routes() (ROUTE_HOOKS: /claude, /claude/voll, /claude/voll.webmanifest …),
#@    _pf_cc() (PAGE_FILTERS), cc_call(), cc_ask(), cc_load(), Haken-Listen CC_SYSTEM_HOOKS (Zusatz-Systemtext) und CC_TK_MORE_HOOKS (Knöpfe im Pi-Fenster)
#@ Überschreibt: App._tk_more_bar (639zzzzk_blinki_zzz_steuern)
#@ Startet: –
#@ Tests: werkzeuge/claude_chat_test.py, werkzeuge/claude_sprechmodus_test.py, werkzeuge/claude_vollbild_test.py, werkzeuge/dateimanager_test.py,
#@    werkzeuge/schliessen_alle_test.py, bkfrag_selftest, bks_selftest, cc_selftest
#@ Entscheide: «Chatten mit Claude» eigener Bereich unter Mehr, getrennt von Blinki, nur Cloud (Besitzer 03.12.2026); Zeile in «Unterwegs» nach «Karte»
#@    (05.12.2026); Sprechmodus kurz, ohne Symbole / Ampel (Besitzer 12.12.2026)
# ----------------------------------------------------------------------------
# Wunsch des Besitzers (03.12.2026): «Chatten mit Claude» – eigener Bereich unter Mehr, getrennt von Blinki.
#  Dienst     nur Cloud: Adresse, Schlüssel und Format von Blinki (639zzzzk_blinki_y_cloud: «Anthropic Messages» oder «OpenAI-
#             kompatibel»), der Schalter «Cloud benutzen» von Blinki gilt hier nicht (der Chat ist immer Cloud). Modell pro Gespräch
#             wählbar, Vorschlag = Modell von Blinki. Anfrage: model, max_tokens, system, messages, stream - kein temperature /
#             top_p / top_k, NIE «tools». Antwort Stück für Stück über _blinki_stream (Teil 639zzzzk_blinki_kern), Stopp.
#  Daten      Claude bekommt NUR das Gespräch: eine schlichte eigene Systemanweisung (CC_SYSTEM, mit dem Datum), keine Werkzeuge,
#             keine Systeminfos, kein Kamerabild, kein Protokoll. Befehle wie «Schutz aus» sind nur Text - nichts wird ausgeführt.
#             Anhänge nur, wenn der Benutzer sie selbst anhängt: Bilder (JPEG / PNG / GIF / WebP, die Seite verkleinert sie auf
#             höchstens 1568 px) als Bild-Inhalt, Text-Dateien (UTF-8) als Text. Grenzen: CC_MAX_FILES, CC_IMG_MAX, CC_TXT_MAX.
#  Verlauf    das ganze Gespräch geht mit, bis CC_CTX_CHARS Zeichen (ältere Teile fallen weg, Claude erfährt es); Bilder nur aus den
#             letzten CC_IMG_KEEP Nachrichten mit Bildern (ältere: nur der Name, gespeichert nur als kleines Vorschaubild).
#  Ablage     DATA_DIR/claude_chat/<id>.json + index.json (Ordner 0700, Dateien 0600): nur auf dem Gerät, nie im Repository, nicht
#             im Diagnose-Paket (diag_zip nimmt nur Einstellungen / Protokoll), nicht im Protokoll (dort nur Fehler ohne Inhalt).
#             Höchstens CC_MAX_CONVS Gespräche zu je CC_MAX_CONV_BYTES; voll = klare Meldung, nichts wird still gelöscht.
#  Rechte     nur der Administrator: andere Rollen, App-Schlüssel und Bedienermodus bekommen 403 (Seite, Liste, Fragen).
#  Fenster    Pi-Fenster: Mehr → «🤖 Chatten mit Claude» öffnet die Seite im Browser (Markdown, Anhänge und Gespräche dort).
# Test: werkzeuge/claude_chat_test.py (Ersatz-Cloud Anthropic + OpenAI mit Stream, nie das echte Internet).
# ----------------------------------------------------------------------------
# Der Programmtext steht in EINEM Literal (wie «Blinki fragen»): werkzeuge/bauen.py legt es in die Zusatz-ZIP, beim Start läuft es
# hier an seinem Platz (zd_exec, Teil 639zzzzk_blinki_kern). Ohne ZIP gibt es den Chat nicht - er gehört nicht zu Start, Schutz,
# Alarm, Update oder Reparatur. Die ZIP ist über ZD_SHA256 (Teil 012) mit signiert.
CLAUDE_CHAT_PY = r'''import base64 as _ccb64
import http.client as _cchttp

CC_MAX_CONVS = 40                       # conversations on the device
CC_MAX_CONV_BYTES = 4 * 1024 * 1024     # one conversation file (with the pictures)
CC_MAX_MSGS = 400                       # messages in one conversation
CC_MAX_Q = 20000                        # characters of one question
CC_MAX_FILES = 4                        # attachments of one question
CC_IMG_MAX = 3 * 1024 * 1024            # one picture (bytes; Anthropic takes up to 5 MB)
CC_TXT_MAX = 100 * 1024                 # one text file (bytes)
CC_CTX_CHARS = 200000                   # the conversation sent along (about 50'000 tokens); older parts are left out
CC_IMG_CHARS = 6000                     # what one picture counts in that budget
CC_IMG_KEEP = 3                         # pictures of the last 3 messages with pictures: sent again and kept whole
CC_MAX_TOKENS = 4096                    # one answer
CC_JOB_S = 600.0                        # one answer at most
CC_RUN_MAX = 2                          # answers at the same time (all conversations)
CC_IMG_TYPES = {"image/jpeg": b"\xff\xd8\xff", "image/png": b"\x89PNG", "image/gif": b"GIF8", "image/webp": b"RIFF"}
CC_SYSTEM = ("You are a helpful assistant. Answer in the language the user writes in. Use Markdown where it helps "
             "(headings, lists, tables, code blocks). Today is %s.")
CC_VOICE_SYS = ("The user talks to you by voice and hears your answer read aloud (speaking mode): answer briefly in plain spoken sentences, "
                "without tables or code unless the user asks for them. Speaking mode overrides the format rules in <rules>: short and to "
                "the point, at most three sentences, no small talk and no filler, no emojis or symbols, no «Ampel» / traffic-light line, "
                "no lists, headings or Markdown.")
CC_PATHS = ("/claude", "/claude/voll", "/claude/voll.webmanifest", "/api/claude/state", "/api/claude/conv", "/api/claude/ask", "/api/claude/job", "/api/claude/stop")
_CC_ID = re.compile(r"^[0-9a-f]{12}$")
CC = {"lock": threading.RLock(), "jobs": {}, "order": [], "dir": ""}       # dir: only the self-test puts another folder here
APPKEY_DENY_PATHS.update(CC_PATHS)                       # never with an app key
LOCK_DENY_PATHS.update(p for p in CC_PATHS if p.startswith("/api/"))     # not in operator mode (the GETs check it themselves)


def cc_dir():
    d = CC["dir"] or os.path.join(DATA_DIR, "claude_chat")
    if not os.path.isdir(d):
        os.makedirs(d, mode=0o700, exist_ok=True)
    try:
        os.chmod(d, 0o700)
    except OSError:
        pass
    return d


def _cc_write(path, data):
    tmp = path + ".tmp"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "wb") as f:
        f.write(data)
    os.replace(tmp, path)


def _cc_index():
    """{id: {title, t, n, model}} - rebuilt from the files when it is missing or broken"""
    p = os.path.join(cc_dir(), "index.json")
    try:
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
        if isinstance(d, dict):
            return {k: v for k, v in d.items() if _CC_ID.match(k) and isinstance(v, dict) and os.path.isfile(os.path.join(cc_dir(), k + ".json"))}
    except (OSError, ValueError) as _qe:
        log_quiet("claude.chat_load", _qe, gone_ok=True)
    d = {}
    for n in os.listdir(cc_dir()):
        if n.endswith(".json") and _CC_ID.match(n[:-5]):
            c = cc_load(n[:-5])
            if c:
                d[c["id"]] = _cc_meta(c)
    return d


def _cc_meta(c):
    return {"title": c.get("title") or "", "t": c.get("t") or 0, "n": len(c.get("msgs") or []), "model": c.get("model") or ""}


def _cc_index_put(cid, meta):
    with CC["lock"]:
        d = _cc_index()
        if meta is None:
            d.pop(cid, None)
        else:
            d[cid] = meta
        _cc_write(os.path.join(cc_dir(), "index.json"), json.dumps(d, ensure_ascii=False).encode())


def cc_list():
    with CC["lock"]:
        d = _cc_index()
    return sorted(({"id": k, **v} for k, v in d.items()), key=lambda x: -float(x.get("t") or 0))


def cc_load(cid):
    if not _CC_ID.match(str(cid or "")):
        return None
    try:
        with open(os.path.join(cc_dir(), cid + ".json"), encoding="utf-8") as f:
            c = json.load(f)
        return c if isinstance(c, dict) and c.get("id") == cid and isinstance(c.get("msgs"), list) else None
    except (OSError, ValueError):
        return None


def _cc_trim_pictures(c, keep=CC_IMG_KEEP):
    """only the last <keep> messages with pictures keep the picture itself; older ones keep the small preview"""
    seen = 0
    for m in reversed(c["msgs"]):
        imgs = [f for f in m.get("files") or [] if f.get("kind") == "image" and f.get("data")]
        if imgs:
            seen += 1
            if seen > keep:
                for f in imgs:
                    f.pop("data", None)


def cc_save(c):
    """(ok, English reason): the conversation file (atomic, 0600) and the index"""
    with CC["lock"]:
        _cc_trim_pictures(c)
        raw = json.dumps(c, ensure_ascii=False).encode()
        if len(raw) > CC_MAX_CONV_BYTES:
            _cc_trim_pictures(c, 0)
            raw = json.dumps(c, ensure_ascii=False).encode()
        if len(raw) > CC_MAX_CONV_BYTES:
            return False, "This conversation is full - please start a new one."
        try:
            if shutil.disk_usage(cc_dir()).free < len(raw) + 200 * 1024 * 1024:
                return False, "not enough free space on the memory card"
            _cc_write(os.path.join(cc_dir(), c["id"] + ".json"), raw)
            _cc_index_put(c["id"], _cc_meta(c))
        except OSError as e:
            return False, "could not save: " + str(e)[:80]
    return True, ""


def cc_clean_title(t):
    return re.sub(r"[\x00-\x1f\x7f]+", " ", str(t or "")).strip()[:80]


def cc_new(model=""):
    """(conversation or None, English reason)"""
    if len(cc_list()) >= CC_MAX_CONVS:
        return None, "At most 40 conversations - please delete old ones first."
    ok_, m = _bk_cfg_model(model or CFG.get("blinki_cloud_model") or "")
    now = time.time()
    c = {"id": os.urandom(6).hex(), "title": "", "model": m if ok_ else "", "t0": now, "t": now, "msgs": []}
    ok_, why = cc_save(c)
    return (c, "") if ok_ else (None, why)


def cc_rename(cid, title):
    with CC["lock"]:
        c = cc_load(cid)
        if c is None:
            return False, "unknown conversation"
        c["title"] = cc_clean_title(title) or c["title"]
        return cc_save(c)


def cc_set_model(cid, model):
    ok_, m = _bk_cfg_model(model)
    if not ok_:
        return False, m
    with CC["lock"]:
        c = cc_load(cid)
        if c is None:
            return False, "unknown conversation"
        c["model"] = m
        return cc_save(c)


def cc_delete(cid):
    if not _CC_ID.match(str(cid or "")):
        return False, "unknown conversation"
    with CC["lock"]:
        for j in CC["jobs"].values():
            if j["cid"] == cid:
                j["stop"] = True
        try:
            os.remove(os.path.join(cc_dir(), cid + ".json"))
        except OSError:
            pass
        _cc_index_put(cid, None)
    return True, ""


# ---- attachments: only what the user attached himself ----------------------------------------------------------------------------
def _cc_thumb(raw):
    """a small JPEG preview (base64) of a picture, "" when it cannot be read"""
    try:
        a = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
        if a is None:
            return ""
        h_, w_ = a.shape[:2]
        k = min(1.0, 240.0 / max(h_, w_))
        if k < 1.0:
            a = cv2.resize(a, (max(1, int(w_ * k)), max(1, int(h_ * k))), interpolation=cv2.INTER_AREA)
        ok_, buf = cv2.imencode(".jpg", a, [int(cv2.IMWRITE_JPEG_QUALITY), 70])
        return _ccb64.b64encode(buf.tobytes()).decode() if ok_ else ""
    except Exception:
        return ""


def cc_files(lst):
    """([attachment], English reason): pictures (checked type) and UTF-8 text files, with the limits"""
    out = []
    if not lst:
        return out, ""
    if not isinstance(lst, list) or len(lst) > CC_MAX_FILES:
        return None, "At most 4 attachments per message."
    for x in lst:
        if not isinstance(x, dict):
            return None, "invalid value"
        name = re.sub(r"[\x00-\x1f\x7f/\\<>]+", "_", str(x.get("name") or "file")).strip()[:80] or "file"
        typ = str(x.get("type") or "").lower().strip()
        try:
            raw = _ccb64.b64decode(str(x.get("data") or ""), validate=True)
        except (ValueError, TypeError):
            return None, "invalid value"
        if typ in CC_IMG_TYPES:
            if len(raw) > CC_IMG_MAX:
                return None, "A picture may have at most 3 MB."
            if not raw.startswith(CC_IMG_TYPES[typ]) or (typ == "image/webp" and raw[8:12] != b"WEBP"):
                return None, "This file type is not supported (pictures and text files only)."
            out.append({"name": name, "kind": "image", "type": typ, "size": len(raw), "data": _ccb64.b64encode(raw).decode(), "thumb": _cc_thumb(raw)})
            continue
        if len(raw) > CC_TXT_MAX:
            return None, "A text file may have at most 100 KB."
        try:
            txt = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            return None, "This file type is not supported (pictures and text files only)."
        if "\x00" in txt:
            return None, "This file type is not supported (pictures and text files only)."
        out.append({"name": name, "kind": "text", "type": "text/plain", "size": len(raw), "text": txt})
    return out, ""


# ---- the request: only the conversation -----------------------------------------------------------------------------------------
def _cc_user_parts(m, fmt, with_pics):
    """the content of one user message: pictures (only with_pics), text files as text, then the question"""
    pics, texts = [], []
    for f in m.get("files") or []:
        if f.get("kind") == "image":
            if with_pics and f.get("data"):
                pics.append(f)
            else:
                texts.append("[Picture «%s» from earlier in this conversation - not sent again]" % f["name"])
        elif f.get("kind") == "text":
            texts.append("File «%s»:\n```\n%s\n```" % (f["name"], f.get("text") or ""))
    q = str(m.get("text") or "")
    if not pics and not texts:
        return q
    if not pics:
        return "\n\n".join(texts + ([q] if q else []))
    parts = []
    for f in pics:
        if fmt == "anthropic":
            parts.append({"type": "image", "source": {"type": "base64", "media_type": f["type"], "data": f["data"]}})
        else:
            parts.append({"type": "image_url", "image_url": {"url": "data:%s;base64,%s" % (f["type"], f["data"])}})
    t = "\n\n".join(texts + ([q] if q else [])) or "(picture)"
    parts.append({"type": "text", "text": t})
    return parts


def _cc_size(m):
    n = len(str(m.get("text") or ""))
    for f in m.get("files") or []:
        n += CC_IMG_CHARS if f.get("kind") == "image" else len(f.get("text") or "") + 40
    return n


def cc_messages(c, fmt):
    """(system, messages, left_out): the turns of the conversation with an answer, then the open question; from the newest back
    until CC_CTX_CHARS - the open question always goes"""
    msgs = c["msgs"]
    turns = []                                           # [(user message, assistant text or None)]
    i = 0
    while i < len(msgs):
        m = msgs[i]
        if m.get("role") != "user":
            i += 1; continue
        a = msgs[i + 1] if i + 1 < len(msgs) and msgs[i + 1].get("role") == "assistant" else None
        turns.append((m, (a or {}).get("text") or None if a is not None else None))
        i += 2 if a is not None else 1
    if not turns:
        return CC_SYSTEM % time.strftime("%Y-%m-%d"), [], 0
    last = turns[-1]
    old = [t for t in turns[:-1] if t[1]]                # a question without an answer (error, stopped at once) is left out
    pic_turns = [k for k, t in enumerate(old + [last]) if any(f.get("kind") == "image" and f.get("data") for f in t[0].get("files") or [])]
    pic_ok = set(pic_turns[-CC_IMG_KEEP:])
    budget = CC_CTX_CHARS - _cc_size(last[0])
    keep = []
    for k in range(len(old) - 1, -1, -1):
        n = _cc_size(old[k][0]) + len(old[k][1])
        if n > budget:
            break
        budget -= n
        keep.insert(0, k)
    left = len(old) - len(keep)
    out = []
    for k in keep:
        out.append({"role": "user", "content": _cc_user_parts(old[k][0], fmt, k in pic_ok)})
        out.append({"role": "assistant", "content": old[k][1]})
    out.append({"role": "user", "content": _cc_user_parts(last[0], fmt, len(old) in pic_ok)})
    system = CC_SYSTEM % time.strftime("%Y-%m-%d")
    if left:
        system += " The beginning of this conversation was left out because it is long."
    return system, out, left


def cc_cloud_ok():
    """the chat needs the address and the key of Blinki's cloud service (not its switch «Use the cloud»)"""
    return bool(CFG.get("blinki_cloud_key")) and bool(CFG.get("blinki_cloud_url")) and blinki_cloud_url_ok(CFG.get("blinki_cloud_url"))[0]


CC_LIVE_TOOLS = ("backpack_write",)        # 4.40 live preview: the input of these tools goes to the page while Claude writes it
CC_LIVE_MAX = 2 * 1024 * 1024             # at most this much of one input (characters of the JSON)


def _cc_live_new(j, name):
    k = int(j.get("live_n") or 0) + 1
    j["live_n"] = k
    j["live"] = {"k": k, "name": name, "json": "", "done": False}
    return k


def _cc_live_add(j, k, piece, whole=False):
    lv = j.get("live")
    if lv is None or lv["k"] != k or lv["done"]:
        return
    piece = str(piece or "")
    lv["json"] = (piece if whole else lv["json"] + piece)[:CC_LIVE_MAX]


def _cc_live(j, ev):
    """the input of a file tool while it comes (Anthropic: input_json_delta; OpenAI: tool_calls arguments) -> j["live"] for the page"""
    t = ev.get("type")
    if t == "message_start":
        j["_live_i"] = None
    elif t == "content_block_start":
        b = ev.get("content_block") or {}
        if b.get("type") == "tool_use" and str(b.get("name") or "") in CC_LIVE_TOOLS:
            j["_live_i"] = (ev.get("index"), _cc_live_new(j, str(b["name"])))
    elif t in ("content_block_delta", "content_block_stop"):
        li = j.get("_live_i")
        if li and li[0] == ev.get("index"):
            d = ev.get("delta") or {}
            if t == "content_block_delta" and d.get("type") == "input_json_delta":
                _cc_live_add(j, li[1], d.get("partial_json"))
            elif t == "content_block_stop" and j.get("live") and j["live"]["k"] == li[1]:
                j["live"]["done"] = True
    ch = ev.get("choices")
    if isinstance(ch, list) and ch and isinstance(ch[0], dict):
        oa = j.setdefault("_live_oa", {})
        for tc in (ch[0].get("delta") or {}).get("tool_calls") or []:
            if not isinstance(tc, dict):
                continue
            n, fn = tc.get("index") or 0, tc.get("function") or {}
            if tc.get("id"):
                oa[n] = _cc_live_new(j, str(fn.get("name") or "")) if str(fn.get("name") or "") in CC_LIVE_TOOLS else None
            if oa.get(n):
                _cc_live_add(j, oa[n], fn.get("arguments"))
        if ch[0].get("finish_reason") and j.get("live"):
            j["live"]["done"] = True
            j["_live_oa"] = {}


def _cc_on_event(j):
    def f(ev):
        if not isinstance(ev, dict):
            return
        try:
            _cc_live(j, ev)
        except Exception:                                    # the preview never stops an answer
            pass
        e = ev.get("error") if ev.get("type") == "error" or ("error" in ev and "choices" not in ev) else None
        if e is not None:                                # an error in the middle of the stream (e.g. «overloaded_error»)
            et = str((e or {}).get("type") or "") if isinstance(e, dict) else ""
            st = {"overloaded_error": 529, "api_error": 500, "rate_limit_error": 429, "authentication_error": 401, "permission_error": 403,
                  "not_found_error": 404}.get(et, 400)
            raise BlinkiEngineError(st, json.dumps({"error": e}), "the service reported an error", {})
        if ev.get("type") == "message_delta":
            r = str((ev.get("delta") or {}).get("stop_reason") or "")
            if r:
                j["why_end"] = r
        ch = ev.get("choices")
        if isinstance(ch, list) and ch and isinstance(ch[0], dict) and ch[0].get("finish_reason"):
            j["why_end"] = {"length": "max_tokens"}.get(ch[0]["finish_reason"], ch[0]["finish_reason"])
    return f


def _cc_call_once(j, drop):
    from urllib.parse import urlsplit
    u = urlsplit(str(CFG.get("blinki_cloud_url") or ""))
    fmt, key = blinki_cloud_fmt(), str(CFG.get("blinki_cloud_key") or "")
    tls = u.scheme == "https"
    port = u.port or (443 if tls else 80)
    base = (u.path or "").rstrip("/")
    msgs = j["messages"][fmt]
    extra = {"model": j["model"], "temperature": None, "top_p": None, "top_k": None, "cache_prompt": None}
    if fmt == "anthropic":
        extra["system"] = j["system"]
        path = base + "/v1/messages" if not base.endswith("/v1") else base + "/messages"
        hdr = {"x-api-key": key, "anthropic-version": "2023-06-01"}
    else:
        msgs = [{"role": "system", "content": j["system"]}] + msgs
        path = base + "/chat/completions"
        hdr = {"Authorization": "Bearer " + key}
    extra.update(j.get("body_more") or {})                # 639zzzzk_claude_werkzeuge: tools, container (only the backpack folder / the sandbox)
    hdr.update(j.get("hdr_more") or {})
    extra.update(drop)
    _blinki_stream(j, u.hostname, port, path or "/", hdr, msgs, tls=tls, body_extra=extra)


# Haken-Liste statt Hülle (Besitzer 21.12.2026 02:02): CC_SYSTEM_HOOKS = [f(j) -> Zusatz-Text für den Systemtext oder ""]. Läuft hier
# im Grund-cc_call, also nach allen älteren Hüllen; ein Fehler in einem Haken bricht die Antwort nie ab (nur Protokoll).
CC_SYSTEM_HOOKS = []


def cc_system_hooks(j):
    for h in CC_SYSTEM_HOOKS:
        try:
            add = h(j) or ""
            if add and add not in j["system"]:
                j["system"] = j["system"] + add
        except Exception as e:
            log_event("sys", "Chat with Claude: system text %s (%s)" % (getattr(h, "__name__", "?"), type(e).__name__))


def cc_call(j):
    """one answer of the cloud (stream); a parameter the service refuses (newer OpenAI models: max_completion_tokens): once more"""
    cc_system_hooks(j)
    drop = {}
    for _n in range(3):
        try:
            return _cc_call_once(j, drop)
        except BlinkiEngineError as e:
            k = blinki_cloud_refused(e.body, e.sent) if e.status == 400 and e.sent and not j["text"] and not j["stop"] else ""
            if not k or k in drop or (k == "max_tokens" and "max_completion_tokens" not in blinki_cloud_reason(e.body)):
                raise RuntimeError(blinki_cloud_err(e.status, e.body, j.get("lang")))
            if k == "max_tokens":
                drop["max_completion_tokens"] = e.sent["max_tokens"]
            drop[k] = None


def _cc_run(j):
    L, st, err = j["lang"], "done", ""
    try:
        cc_call(j)
        if j["stop"]:
            st = "stopped"
    except (OSError, _cchttp.HTTPException) as e:
        st, err = "error", tr("The cloud service does not answer - check the network.", L) + " (" + blinki_scrub(str(e))[:100] + ")"
    except RuntimeError as e:
        st, err = "error", blinki_scrub(str(e))[:240]
    except Exception as e:
        st, err = "error", blinki_scrub("%s: %s" % (type(e).__name__, e))[:200]
    if j["stop"] and st == "error":
        st, err = "stopped", ""                          # stopped in the middle: the closed connection is no error
    if st == "done" and not j["text"].strip():
        st, err = "error", tr("The cloud service sent an empty answer.", L)
    if st == "error":
        log_event("sys", "Chat with Claude: no answer (" + blinki_scrub(err)[:120] + ")")   # never the content
    j["t_end"] = time.time()
    j["messages"] = None                                  # the pictures do not stay in memory
    with CC["lock"]:
        c = cc_load(j["cid"])
        if c is not None:
            c["msgs"].append({"role": "assistant", "text": j["text"], "t": j["t_end"], "model": j["model"], "err": err,
                              "stopped": st == "stopped", "cut": j.get("why_end") == "max_tokens", "acts": list(j.get("acts") or [])[:60]})
            c["t"] = j["t_end"]
            ok_, why = cc_save(c)
            if not ok_ and not err:
                err = tr(why, L)
    j.update(err=err, state=st, fin=True)                 # last: only now the page sees the end (the conversation is saved)


def cc_ask(cid, q, files, model, lang=None, voice=False):
    """a question in a conversation (a new one when cid is empty) -> (job or None, English or translated reason); voice: the answer is
    read aloud (639zzzzk_claude_sprache) - Claude is asked to answer in plain spoken sentences"""
    L = norm_lang(lang)
    if not cc_cloud_ok():
        return None, tr("No cloud service set up - the administrator enters address and key in «Ask Blinki» → ⚙️ Blinki settings.", L)
    q = str(q or "").strip()
    if len(q) > CC_MAX_Q:
        return None, tr("The message is too long (at most 20000 characters).", L)
    fl, why = cc_files(files)
    if fl is None:
        return None, tr(why, L)
    if not q and not fl:
        return None, tr("Write a message or attach a file.", L)
    ok_, m = _bk_cfg_model(model or "")
    if not ok_:
        return None, tr("invalid value", L)
    with CC["lock"]:
        busy = [x for x in CC["jobs"].values() if not x.get("fin")]
        if any(x["cid"] == cid for x in busy):
            return None, tr("Claude is still answering - wait or stop the answer.", L)
        if len(busy) >= CC_RUN_MAX:
            return None, tr("Claude is answering in another conversation - try again in a moment.", L)
        c = cc_load(cid) if cid else None
        if cid and c is None:
            return None, tr("unknown conversation", L)
        if c is None:
            c, why = cc_new(m)
            if c is None:
                return None, tr(why, L)
        m = m or c.get("model") or str(CFG.get("blinki_cloud_model") or "")
        if not m:
            return None, tr("Choose a model first (as your cloud service names it).", L)
        if len(c["msgs"]) >= CC_MAX_MSGS:
            return None, tr("This conversation is full - please start a new one.", L)
        c["model"] = m
        if not c["title"]:
            c["title"] = cc_clean_title(q[:60] or (fl[0]["name"] if fl else "")) or "…"
        c["msgs"].append({"role": "user", "text": q, "files": fl, "t": time.time()})
        c["t"] = time.time()
        ok_, why = cc_save(c)
        if not ok_:
            c["msgs"].pop()
            return None, tr(why, L)
        system, _x, left = cc_messages(c, "anthropic")
        if voice:
            system += " " + CC_VOICE_SYS
        j = {"id": os.urandom(6).hex(), "cid": c["id"], "t": time.time(), "lang": L, "model": m, "system": system, "left": left,
             "messages": {f: cc_messages(c, f)[1] for f in ("anthropic", "openai")}, "text": "", "state": "think", "err": "", "stop": False,
             "t_first": None, "t_end": None, "n_tok": 0, "max_tokens": CC_MAX_TOKENS, "max_s": CC_JOB_S, "why_end": "", "voice": bool(voice)}
        j["on_event"] = _cc_on_event(j)
        CC["jobs"][j["id"]] = j; CC["order"].append(j["id"])
        while len(CC["order"]) > 20:
            CC["jobs"].pop(CC["order"].pop(0), None)
    threading.Thread(target=_cc_run, args=(j,), daemon=True, name="claude-chat").start()
    return j, ""


def cc_job_view(j, start=0, lk=0, lfrom=0):
    st = j["state"] if j.get("fin") else ("write" if j["text"] else "think")     # _blinki_stream sets «stopped» before the save
    out = {"id": j["id"], "cid": j["cid"], "state": st, "text": j["text"][start:], "n": len(j["text"]),
           "err": j["err"], "model": j["model"], "cut": j.get("why_end") == "max_tokens", "left": j.get("left", 0), "acts": list(j.get("acts") or [])}
    lv = j.get("live")
    if lv:                                               # 4.40 live preview: the tool input from where the page is (lk / lfrom), else whole
        js = lv["json"]
        a = lfrom if lk == lv["k"] and 0 <= lfrom <= len(js) else 0
        out["live"] = {"k": lv["k"], "name": lv["name"], "done": lv["done"], "from": a, "n": len(js), "json": js[a:]}
    return out


def cc_conv_view(c):
    """a conversation for the page: the pictures only as previews (never the whole picture back)"""
    out = []
    for m in c["msgs"]:
        x = {"role": m.get("role"), "text": m.get("text") or "", "t": m.get("t"), "err": m.get("err") or "", "model": m.get("model") or "",
             "stopped": bool(m.get("stopped")), "cut": bool(m.get("cut")), "acts": m.get("acts") or []}
        x["files"] = [{"name": f.get("name"), "kind": f.get("kind"), "size": f.get("size"), "thumb": f.get("thumb") or ""} for f in m.get("files") or []]
        out.append(x)
    run = next((j["id"] for j in CC["jobs"].values() if j["cid"] == c["id"] and not j.get("fin")), "")
    return {"id": c["id"], "title": c.get("title") or "", "model": c.get("model") or "", "msgs": out, "job": run}


def cc_state():
    from urllib.parse import urlsplit
    try:
        host = urlsplit(str(CFG.get("blinki_cloud_url") or "")).hostname or ""
    except ValueError:
        host = ""
    lst = cc_list()
    models = [m for m in [str(CFG.get("blinki_cloud_model") or "")] + [x.get("model") or "" for x in lst] if m]
    return {"cloud": {"ready": cc_cloud_ok(), "name": host, "fmt": blinki_cloud_fmt()}, "model": str(CFG.get("blinki_cloud_model") or ""),
            "models": list(dict.fromkeys(models))[:12], "convs": lst,
            "limits": {"files": CC_MAX_FILES, "img_mb": CC_IMG_MAX // 1048576, "txt_kb": CC_TXT_MAX // 1024, "convs": CC_MAX_CONVS, "q": CC_MAX_Q}}


# ---- rights: only the administrator ---------------------------------------------------------------------------------------------
# ROLE_HOOKS (P8e): früher Hülle um role_allows - ROLE_NEXT = nicht meine Adresse, der nächste Eintrag / Teil 040 entscheidet
def _ra_639zzzzk_claude_chat(role, path, method, d, perms=None):           # + 639zzzzk_claude_chat: only the administrator
    if role != "admin" and path in CC_PATHS:
        return False
    return ROLE_NEXT


ROLE_HOOKS.append(_ra_639zzzzk_claude_chat)


def _639zzzzk_claude_chat_routes(app, reply, body):            # + 639zzzzk_claude_chat: /claude and /api/claude/…
    from flask import Response, request, g

    def guard(L):
        """None, or the answer 403: other users, app keys, operator mode"""
        if getattr(g, "role", "admin") != "admin" or getattr(g, "appkey", None) or CFG.get("lock_on"):
            return reply({"ok": False, "error": tr("Only the administrator can chat with Claude (not with an app key, not in operator mode).", L)}, 403)
        return None

    def lang_(d=None):
        return norm_lang((d or {}).get("lang") or request.args.get("lang") or CFG.get("lang"))

    @app.route("/claude")
    def cc_page():
        no = guard(lang_())
        if no is not None:
            return no
        return Response(render_page(CLAUDE_CHAT_PAGE, "more"), mimetype="text/html", headers={"Cache-Control": "no-store"})

    @app.route("/claude/voll")
    def cc_page_full():                                         # 4.40: the chat in full screen - its own address (bookmark, home screen)
        no = guard(lang_())
        if no is not None:
            return no
        return Response(cc_full_page(render_page(CLAUDE_CHAT_PAGE, "more")), mimetype="text/html", headers={"Cache-Control": "no-store"})

    @app.route("/claude/voll.webmanifest")
    def cc_full_manifest():                                     # the home screen opens /claude/voll (only the administrator, like the page)
        no = guard(lang_())
        if no is not None:
            return no
        return Response(cc_full_manifest_json(), mimetype="application/manifest+json", headers={"Cache-Control": "no-store"})

    @app.route("/api/claude/state")
    def cc_api_state():
        no = guard(lang_())
        return no if no is not None else reply({"ok": True, "state": cc_state()})

    @app.route("/api/claude/job")
    def cc_api_job():
        L = lang_()
        no = guard(L)
        if no is not None:
            return no
        j = CC["jobs"].get(str(request.args.get("id") or ""))
        if j is None:
            return reply({"ok": False, "error": tr("unknown action", L)}, 404)
        try:
            start = max(0, int(request.args.get("from") or 0))
            lk, lfrom = int(request.args.get("lk") or 0), max(0, int(request.args.get("lfrom") or 0))
        except ValueError:
            start, lk, lfrom = 0, 0, 0
        return reply({"ok": True, "job": cc_job_view(j, start, lk, lfrom)})

    @app.route("/api/claude/ask", methods=["POST"])
    def cc_api_ask():
        d = body(); L = lang_(d)
        no = guard(L)
        if no is not None:
            return no
        j, err = cc_ask(str(d.get("cid") or ""), d.get("q"), d.get("files"), str(d.get("model") or ""), L, bool(d.get("voice")))
        if j is None:
            return reply({"ok": False, "error": err}, 400)
        return reply({"ok": True, "job": cc_job_view(j), "cid": j["cid"], "convs": cc_list()})

    @app.route("/api/claude/stop", methods=["POST"])
    def cc_api_stop():
        d = body(); L = lang_(d)
        no = guard(L)
        if no is not None:
            return no
        j = CC["jobs"].get(str(d.get("id") or ""))
        if j is not None:
            j["stop"] = True
        return reply({"ok": True})

    @app.route("/api/claude/conv", methods=["POST"])
    def cc_api_conv():
        d = body(); L = lang_(d)
        no = guard(L)
        if no is not None:
            return no
        a, cid = str(d.get("action") or ""), str(d.get("id") or "")
        out = {}
        if a == "get":
            c = cc_load(cid)
            ok_, err = (c is not None), "unknown conversation"
            if c is not None:
                out["conv"] = cc_conv_view(c)
        elif a == "new":
            c, err = cc_new(str(d.get("model") or ""))
            ok_ = c is not None
            if ok_:
                out["conv"] = cc_conv_view(c)
        elif a == "rename":
            ok_, err = cc_rename(cid, d.get("title"))
        elif a == "model":
            ok_, err = cc_set_model(cid, str(d.get("model") or ""))
        elif a == "delete":
            ok_, err = cc_delete(cid)
        else:
            ok_, err = False, "unknown action"
        out.update(ok=ok_, error=None if ok_ else tr(err, L), convs=cc_list())
        return reply(out, 200 if ok_ else 400)


ROUTE_HOOKS.append(_639zzzzk_claude_chat_routes)          # Phase 2 (P8a): the web routes of this part, in part order (550)


# ---- ⛶ full screen: /claude/voll = the same page, from the start without menu bars; its own app manifest for the home screen ----------
def cc_full_page(html):
    html = html.replace('<link rel="manifest" href="/manifest.webmanifest">',
                        '<link rel="manifest" href="/claude/voll.webmanifest" crossorigin="use-credentials">', 1)
    return html.replace('<meta name="apple-mobile-web-app-title" content="MoveEye">', '<meta name="apple-mobile-web-app-title" content="Claude">', 1)


def cc_full_manifest_json():
    try:
        m = json.loads(app_manifest())
    except Exception:
        m = {"display": "standalone"}
    name = tr("Chat with Claude", CFG.get("lang") or "de")
    m.update({"id": "/claude/voll", "name": name + " – " + app_title(host_variant()), "short_name": "Claude", "start_url": "/claude/voll",
              "scope": "/", "display": "standalone"})
    return json.dumps(m, ensure_ascii=False)


# ---- Mehr → one row (only for the administrator: the page asks /api/claude/state); German texts of the page ----------------------
CC_MORE_ROW = ('  <a class="mi" href="/claude" id="m-claude" hidden><i>🤖</i><span><b data-i18n="Chat with Claude">Chat with Claude</b>'
               '<small data-i18n="Like claude.ai: longer answers, several conversations - only the administrator">Like claude.ai: longer answers, several '
               'conversations - only the administrator</small></span><span class="ar">›</span></a>\n')
_cc_anchor = '  <a class="mi" href="/help">'
if 'href="/claude"' not in MORE_PAGE and MORE_PAGE.count(_cc_anchor) == 1:
    MORE_PAGE = MORE_PAGE.replace(_cc_anchor, CC_MORE_ROW + _cc_anchor, 1)
    MORE_PAGE = MORE_PAGE.replace("/*ALERTS*/", 'fetch("/api/claude/state", {cache: "no-store"}).then(r => r.ok ? r.json() : null).then(j => { if (j && j.ok) '
                                  '{ const e = document.getElementById("m-claude"); if (e) e.hidden = false; } }).catch(() => {});\n/*ALERTS*/', 1)

# owner (05.12.2026): the row stands in «Unterwegs» right after «Karte» (639zzzb MORE_GROUPS; before: no mark -> end of «Gerät»)
MORE_GROUPS = tuple((g_, t_, tuple(x for m_ in ms_ for x in ((m_, 'href="/claude"') if m_ == 'href="/karte"' else (m_,))))
                    if g_ == "travel" and 'href="/claude"' not in ms_ else (g_, t_, ms_) for g_, t_, ms_ in MORE_GROUPS)


# PAGE_FILTERS (P8b): früher Hülle um render_page
def _pf_cc(out, active, page):                               # + 639zzzzk_claude_chat: German texts of the page /claude
    if "/*CCHATDE*/" in out:
        out = out.replace("/*CCHATDE*/", "Object.assign(I18N.de, " + json.dumps(_CC_DE, ensure_ascii=False).replace("</", "<\\/") + ");", 1)
        if "BS_HOOK" in globals():                           # the sheet scanner (later part) is there: its row in the ＋ menu
            out = out.replace("<!--CCBS-->", '<a class="u-row" id="cc-p-bs" href="/?blatt=1" target="_top"><span class="u-ic">📄</span><span class="u-t"></span></a>', 1)
    return out


PAGE_FILTERS.append(_pf_cc)


# ---- texts: (Deutsch, Français, Italiano, Rumantsch) -----------------------------------------------------------------------------
CC_TX = {
    "Chat with Claude": ("Chatten mit Claude", "Discuter avec Claude", "Chatta con Claude", "Chattar cun Claude"),
    "Face": ("Gesicht", "Visage", "Viso", "Fatscha"), "Preview": ("Vorschau", "Aperçu", "Anteprima", "Prevista"), "Internet": ("Internet", "Internet", "Internet", "Internet"),
    "Picture or text file": ("Bild oder Text-Datei", "Image ou fichier texte", "Immagine o file di testo", "Maletg u datoteca da text"),
    "Scan a sheet": ("Blatt scannen", "Scanner une feuille", "Scansiona un foglio", "Scannar in fegl"), "Camera picture": ("Kamerabild", "Image de la caméra", "Immagine della telecamera", "Maletg da la camera"),
    "No camera picture right now.": ("Gerade kein Kamerabild.", "Pas d’image de la caméra pour l’instant.", "Al momento nessuna immagine della telecamera.", "Actualmain nagin maletg da la camera."),
    "What happened last night?": ("Was war letzte Nacht los?", "Que s’est-il passé cette nuit ?", "Cosa è successo stanotte?", "Tge è capità questa notg?"),
    "How long will the battery last?": ("Wie lange hält der Akku noch?", "Combien de temps la batterie tiendra-t-elle ?", "Quanto dura ancora la batteria?", "Quant ditg tegn l’accu anc?"),
    "What will the weather be like tomorrow?": ("Wie wird das Wetter morgen?", "Quel temps fera-t-il demain ?", "Che tempo farà domani?", "Co vegn l’aura damaun?"),
    "Help me write a text.": ("Hilf mir, einen Text zu schreiben.", "Aide-moi à écrire un texte.", "Aiutami a scrivere un testo.", "Gida mai a scriver in text."),
    "Like claude.ai: longer answers, several conversations - only the administrator": (
        "Wie claude.ai: längere Antworten, mehrere Gespräche – nur Administrator", "Comme claude.ai : réponses plus longues, plusieurs conversations – administrateur seulement",
        "Come claude.ai: risposte più lunghe, più conversazioni – solo amministratore", "Sco claude.ai: respostas pli lungas, plirs discurs – mo administratur"),
    "Conversations": ("Gespräche", "Conversations", "Conversazioni", "Discurs"),
    "New conversation": ("Neues Gespräch", "Nouvelle conversation", "Nuova conversazione", "Nov discurs"),
    "Rename": ("Umbenennen", "Renommer", "Rinomina", "Renumnar"),
    "Delete": ("Löschen", "Supprimer", "Elimina", "Stizzar"),
    "New name of the conversation:": ("Neuer Name des Gesprächs:", "Nouveau nom de la conversation :", "Nuovo nome della conversazione:", "Nov num dal discurs:"),
    "Delete this conversation? It cannot be undone.": ("Dieses Gespräch löschen? Das lässt sich nicht rückgängig machen.",
        "Supprimer cette conversation ? C’est définitif.", "Eliminare questa conversazione? Non si può annullare.", "Stizzar quest discurs? Quai na po betg vegnir revocà."),
    "No conversations yet.": ("Noch keine Gespräche.", "Pas encore de conversation.", "Ancora nessuna conversazione.", "Anc nagins discurs."),
    "Model": ("Modell", "Modèle", "Modello", "Model"),
    "Message to Claude …": ("Nachricht an Claude …", "Message à Claude …", "Messaggio a Claude …", "Messadi a Claude …"),
    "Attach a picture or a text file": ("Bild oder Text-Datei anhängen", "Joindre une image ou un fichier texte", "Allega un’immagine o un file di testo",
                                        "Agiuntar in maletg u ina datoteca da text"),
    "Send": ("Senden", "Envoyer", "Invia", "Trametter"),
    "Stop": ("Stopp", "Arrêter", "Ferma", "Stop"),
    "Copy": ("Kopieren", "Copier", "Copia", "Copiar"),
    "Copied": ("Kopiert", "Copié", "Copiato", "Copià"),
    "Remove": ("Entfernen", "Retirer", "Rimuovi", "Allontanar"),
    "stopped": ("gestoppt", "arrêté", "fermato", "stoppà"),
    "Claude writes …": ("Claude schreibt …", "Claude écrit …", "Claude scrive …", "Claude scriva …"),
    "The answer was cut off at the length limit.": ("Die Antwort wurde bei der Längengrenze abgeschnitten.", "La réponse a été coupée à la limite de longueur.",
        "La risposta è stata troncata al limite di lunghezza.", "La resposta è vegnida taglià tar il limit da lunghezza."),
    "Earlier parts of this conversation were not sent (too long).": ("Frühere Teile dieses Gesprächs gingen nicht mit (zu lang).",
        "Les parties précédentes de cette conversation n’ont pas été envoyées (trop long).", "Le parti precedenti di questa conversazione non sono state inviate (troppo lunghe).",
        "Parts pli veglias da quest discurs n’èn betg idas cun (memia lung)."),
    "Ask anything – Claude answers in detail. Only what you write and attach goes to the cloud service: no data of MoveEye, no camera picture.": (
        "Frag, was du willst – Claude antwortet ausführlich. Nur was du schreibst und anhängst, geht an den Cloud-Dienst: keine Daten von MoveEye, kein Kamerabild.",
        "Demande ce que tu veux – Claude répond en détail. Seul ce que tu écris et joins part au service cloud : aucune donnée de MoveEye, aucune image de la caméra.",
        "Chiedi quello che vuoi – Claude risponde in dettaglio. Solo ciò che scrivi e alleghi va al servizio cloud: nessun dato di MoveEye, nessuna immagine della telecamera.",
        "Dumonda tge che ti vuls – Claude respunda en detagl. Mo quai che ti scrivas ed agiuntas va al servetsch cloud: naginas datas da MoveEye, nagin maletg da la camera."),
    "Stored only on this device. Claude cannot switch anything in MoveEye.": ("Gespeichert nur auf diesem Gerät. Claude kann in MoveEye nichts schalten.",
        "Enregistré uniquement sur cet appareil. Claude ne peut rien commander dans MoveEye.", "Salvato solo su questo dispositivo. Claude non può comandare nulla in MoveEye.",
        "Memorisà mo sin quest apparat. Claude na po betg cumandar nagut en MoveEye."),
    "Ask anything – Claude answers in detail. What you write and attach goes to the cloud service – and what a tool under «⚙️ Tools» reads for your question (a camera picture only when you ask for it).": (   # 4.42.0: with 639zzzzk_claude_zzz_steuern
        "Frag, was du willst – Claude antwortet ausführlich. Was du schreibst und anhängst, geht an den Cloud-Dienst – und was ein Werkzeug unter «⚙️ Werkzeuge» für deine Frage liest (ein Kamerabild nur, wenn du danach fragst).",
        "Demande ce que tu veux – Claude répond en détail. Ce que tu écris et joins part au service cloud – ainsi que ce qu’un outil sous «⚙️ Outils» lit pour ta question (une image de la caméra seulement si tu la demandes).",
        "Chiedi quello che vuoi – Claude risponde in dettaglio. Ciò che scrivi e alleghi va al servizio cloud – e ciò che uno strumento sotto «⚙️ Strumenti» legge per la tua domanda (un’immagine della telecamera solo se la chiedi).",
        "Dumonda tge che ti vuls – Claude respunda en detagl. Quai che ti scrivas ed agiuntas va al servetsch cloud – e quai ch’in utensil sut «⚙️ Utensils» legia per tia dumonda (in maletg da la camera mo sche ti al dumondas)."),
    "Stored only on this device. Claude switches something in MoveEye only with the rights list of Blinki and your phrase (⚙️ Tools).": (
        "Gespeichert nur auf diesem Gerät. Claude schaltet in MoveEye nur mit der Rechte-Liste von Blinki und deiner Formel (⚙️ Werkzeuge).",
        "Enregistré uniquement sur cet appareil. Claude ne commande MoveEye qu’avec la liste des droits de Blinki et ta formule (⚙️ Outils).",
        "Salvato solo su questo dispositivo. Claude comanda MoveEye solo con l’elenco dei diritti di Blinki e la tua formula (⚙️ Strumenti).",
        "Memorisà mo sin quest apparat. Claude cumonda MoveEye mo cun la glista dals dretgs da Blinki e tia formula (⚙️ Utensils)."),
    "Sent to": ("Geht an", "Envoyé à", "Inviato a", "Va a"),
    "No cloud service set up": ("Kein Cloud-Dienst eingerichtet", "Aucun service cloud configuré", "Nessun servizio cloud configurato", "Nagin servetsch cloud endrizzà"),
    "The chat uses the cloud service of Blinki (address, key, format). Enter them under «Ask Blinki» → ⚙️ Blinki settings → Cloud.": (
        "Der Chat nutzt den Cloud-Dienst von Blinki (Adresse, Schlüssel, Format). Trag sie unter «Blinki fragen» → ⚙️ Blinki einstellen → Cloud ein.",
        "La discussion utilise le service cloud de Blinki (adresse, clé, format). Saisis-les sous «Demander à Blinki» → ⚙️ Réglages de Blinki → Cloud.",
        "La chat usa il servizio cloud di Blinki (indirizzo, chiave, formato). Inseriscili in «Chiedi a Blinki» → ⚙️ Impostazioni di Blinki → Cloud.",
        "Il chat dovra il servetsch cloud da Blinki (adressa, clav, format). Endatescha quai sut «Dumandar Blinki» → ⚙️ Parameters da Blinki → Cloud."),
    "Open «Ask Blinki»": ("«Blinki fragen» öffnen", "Ouvrir «Demander à Blinki»", "Apri «Chiedi a Blinki»", "Avrir «Dumandar Blinki»"),
    "No connection to MoveEye.": ("Keine Verbindung zu MoveEye.", "Pas de connexion à MoveEye.", "Nessuna connessione a MoveEye.", "Nagina connexiun cun MoveEye."),
    "At most 4 attachments per message.": ("Höchstens 4 Anhänge pro Nachricht.", "Au maximum 4 pièces jointes par message.", "Al massimo 4 allegati per messaggio.",
                                           "Maximalmain 4 agiuntas per messadi."),
    "A picture may have at most 3 MB.": ("Ein Bild darf höchstens 3 MB haben.", "Une image peut faire au maximum 3 Mo.", "Un’immagine può avere al massimo 3 MB.",
                                         "In maletg po avair maximalmain 3 MB."),
    "A text file may have at most 100 KB.": ("Eine Text-Datei darf höchstens 100 KB haben.", "Un fichier texte peut faire au maximum 100 Ko.",
                                             "Un file di testo può avere al massimo 100 KB.", "Ina datoteca da text po avair maximalmain 100 KB."),
    "This file type is not supported (pictures and text files only).": ("Diese Datei-Art geht nicht (nur Bilder und Text-Dateien).",
        "Ce type de fichier n’est pas pris en charge (seulement images et fichiers texte).", "Questo tipo di file non è supportato (solo immagini e file di testo).",
        "Quest tip da datoteca na va betg (mo maletgs e datotecas da text)."),
    "The picture could not be read.": ("Das Bild liess sich nicht lesen.", "L’image n’a pas pu être lue.", "Non è stato possibile leggere l’immagine.",
                                       "Il maletg n’ha betg pudì vegnir legì."),
    "This conversation is full - please start a new one.": ("Dieses Gespräch ist voll – bitte ein neues beginnen.", "Cette conversation est pleine – commence-en une nouvelle.",
        "Questa conversazione è piena – iniziane una nuova.", "Quest discurs è plain – per plaschair cumenzar in nov."),
    "At most 40 conversations - please delete old ones first.": ("Höchstens 40 Gespräche – bitte zuerst alte löschen.", "Au maximum 40 conversations – supprime d’abord les anciennes.",
        "Al massimo 40 conversazioni – elimina prima quelle vecchie.", "Maximalmain 40 discurs – per plaschair stizzar l’emprim ils vegls."),
    "No cloud service set up - the administrator enters address and key in «Ask Blinki» → ⚙️ Blinki settings.": (
        "Kein Cloud-Dienst eingerichtet – der Administrator trägt Adresse und Schlüssel unter «Blinki fragen» → ⚙️ Blinki einstellen ein.",
        "Aucun service cloud configuré – l’administrateur saisit l’adresse et la clé sous «Demander à Blinki» → ⚙️ Réglages de Blinki.",
        "Nessun servizio cloud configurato – l’amministratore inserisce indirizzo e chiave in «Chiedi a Blinki» → ⚙️ Impostazioni di Blinki.",
        "Nagin servetsch cloud endrizzà – l’administratur endatescha adressa e clav sut «Dumandar Blinki» → ⚙️ Parameters da Blinki."),
    "The message is too long (at most 20000 characters).": ("Die Nachricht ist zu lang (höchstens 20000 Zeichen).", "Le message est trop long (au maximum 20000 caractères).",
        "Il messaggio è troppo lungo (al massimo 20000 caratteri).", "Il messadi è memia lung (maximalmain 20000 caracters)."),
    "Write a message or attach a file.": ("Schreib eine Nachricht oder häng eine Datei an.", "Écris un message ou joins un fichier.", "Scrivi un messaggio o allega un file.",
                                          "Scriva in messadi u agiunta ina datoteca."),
    "Claude is still answering - wait or stop the answer.": ("Claude antwortet noch – warten oder die Antwort stoppen.", "Claude répond encore – attends ou arrête la réponse.",
        "Claude sta ancora rispondendo – aspetta o ferma la risposta.", "Claude respunda anc – spetgar u stoppar la resposta."),
    "Claude is answering in another conversation - try again in a moment.": ("Claude antwortet in einem anderen Gespräch – gleich nochmals versuchen.",
        "Claude répond dans une autre conversation – réessaie dans un instant.", "Claude sta rispondendo in un’altra conversazione – riprova tra poco.",
        "Claude respunda en in auter discurs – empruvar puspè en in mument."),
    "unknown conversation": ("unbekanntes Gespräch", "conversation inconnue", "conversazione sconosciuta", "discurs nunenconuschent"),
    "Choose a model first (as your cloud service names it).": ("Zuerst ein Modell wählen (so, wie dein Cloud-Dienst es nennt).",
        "Choisis d’abord un modèle (tel que ton service cloud le nomme).", "Scegli prima un modello (come lo chiama il tuo servizio cloud).",
        "Tscherna l’emprim in model (sco che tes servetsch cloud al numna)."),
    "The cloud service does not answer - check the network.": ("Der Cloud-Dienst antwortet nicht – Netz prüfen.", "Le service cloud ne répond pas – vérifie le réseau.",
        "Il servizio cloud non risponde – controlla la rete.", "Il servetsch cloud na respunda betg – controllar la rait."),
    "The cloud service sent an empty answer.": ("Der Cloud-Dienst hat eine leere Antwort geschickt.", "Le service cloud a envoyé une réponse vide.",
        "Il servizio cloud ha inviato una risposta vuota.", "Il servetsch cloud ha tramess ina resposta vida."),
    "Only the administrator can chat with Claude (not with an app key, not in operator mode).": (
        "Nur der Administrator kann mit Claude chatten (nicht mit App-Schlüssel, nicht im Bedienermodus).",
        "Seul l’administrateur peut discuter avec Claude (pas avec une clé d’app, pas en mode opérateur).",
        "Solo l’amministratore può chattare con Claude (non con una chiave app, non in modalità operatore).",
        "Mo l’administratur po chattar cun Claude (betg cun ina clav d’app, betg en il modus d’operatur)."),
    "not enough free space on the memory card": ("zu wenig freier Platz auf der Speicherkarte", "pas assez d’espace libre sur la carte mémoire",
                                                 "spazio libero insufficiente sulla scheda di memoria", "memia pauc plaz liber sin la carta da memoria"),
    "Open in the browser": ("Im Browser öffnen", "Ouvrir dans le navigateur", "Apri nel browser", "Avrir en il navigatur"),
    "code": ("Code", "code", "codice", "code"),
    "Full screen": ("Vollbild", "Plein écran", "Schermo intero", "Visualisaziun cumpletta"),
    "Leave full screen": ("Vollbild verlassen", "Quitter le plein écran", "Esci dallo schermo intero", "Bandunar la visualisaziun cumpletta"),
    "New answer": ("Neue Antwort", "Nouvelle réponse", "Nuova risposta", "Nova resposta"),
    "To the beginning of the chat": ("An den Anfang des Chats", "Au début de la discussion", "All’inizio della chat", "Al cumenzament dal chat"),
    "To the end of the chat": ("Ans Ende des Chats", "À la fin de la discussion", "Alla fine della chat", "A la fin dal chat"),
    "Live preview": ("Live-Vorschau", "Aperçu en direct", "Anteprima dal vivo", "Prevista live"),
    "Live preview of pictures (SVG / HTML) while Claude writes them": ("Live-Vorschau von Bildern (SVG / HTML), während Claude sie schreibt",
        "Aperçu en direct des images (SVG / HTML) pendant que Claude les écrit", "Anteprima dal vivo delle immagini (SVG / HTML) mentre Claude le scrive",
        "Prevista live da maletgs (SVG / HTML) durant che Claude als scriva"),
    "Close the preview": ("Vorschau schliessen", "Fermer l’aperçu", "Chiudi l’anteprima", "Serrar la prevista"),
    "is being made …": ("entsteht …", "en cours …", "in corso …", "vegn fatg …"),
    "picture complete": ("fertig", "terminé", "completata", "terminà"),
    "off": ("aus", "désactivé", "spento", "deactivà"),
}
hx_register(CC_TX)
_CC_DE = {_k: DE.get(_k, _k) for _k in CC_TX}
_CC_DE.update({k: DE[k] for k in ("More", "Cloud") if DE.get(k)})
MORE_DE.update({k: DE[k] for k in ("Chat with Claude", "Like claude.ai: longer answers, several conversations - only the administrator") if DE.get(k)})

# ---- the manual: a section after «Blinki fragen» -----------------------------------------------------------------------------------
_HELP_CC = {
    "de": ('<section id="claude-chat" data-icon="🤖"><h2>Chatten mit Claude</h2><ul>'
           '<li><b>Was:</b> Mehr → Unterwegs → «🤖 Chatten mit Claude» – ein normaler Chat wie auf claude.ai, getrennt von Blinki: längere Antworten mit Listen, '
           'Tabellen und Code, das ganze Gespräch geht mit (sehr lange Gespräche: die ältesten Teile fallen weg). Nur der Administrator '
           '(nicht mit App-Schlüssel, nicht im Bedienermodus).</li>'
           '<li><b>Dienst:</b> nur Cloud, mit Adresse, Schlüssel und Format von Blinki (Blinki fragen → ⚙️ Blinki einstellen → Cloud; der Schalter '
           '«Cloud benutzen» gilt nur für Blinki). Das Modell wählst du pro Gespräch, vorgeschlagen ist das Modell von Blinki. Fehler (Schlüssel, Guthaben, '
           'Adresse) zeigt der Chat in deiner Sprache; der Schlüssel erscheint nie.</li>'
           '<li><b>Was mitgeht:</b> deine Nachrichten, deine 📏 Regeln und 🧠 Erinnerungen und deine Anhänge. Dateien aus «🤖 Claude» nur, wenn Claude '
           'sie liest; das Kamerabild nur, wenn du ausdrücklich danach fragst; Bilder aus Aufnahmen nur mit eingeschaltetem Schalter (ab Werk aus); '
           'Websuche / Webseiten und Code-Ausführung nur mit ihren Schaltern. 📎 Anhänge: bis 4 pro Nachricht, Bilder (bis 3 MB, werden verkleinert) und '
           'Text-Dateien (UTF-8, bis 100 KB).</li>'
           '<li><b>Was Claude tun kann:</b> die Werkzeuge unter «⚙️ Werkzeuge» im Chat – Ordner «🤖 Claude», Code, Internet, Kamera, Aufnahmen, '
           'Erinnerungen, Radio und MoveEye steuern (mit der Rechte-Liste von Blinki und der Formel «So sei es»). Nie: Aufnahmen löschen, '
           'Zugänge und Passwörter. Alles läuft über deinen API-Schlüssel – siehe «💰 Cloud-Kosten».</li>'
           '<li><b>Gespräche:</b> ☰ zeigt die Liste – neu, umbenennen, einzeln löschen. Gespeichert nur auf dem Gerät (höchstens 40 Gespräche zu je 4 MB; '
           'ältere Bilder bleiben nur als Vorschau), nicht im Diagnose-Paket und nicht im Protokoll. ⏹ stoppt eine Antwort, 📋 kopiert sie.</li>'
           '<li><b>Vollbild:</b> ⛶ unten in der Knopfreihe (📎 🎙 🙂 👁 ⛶ … ➤) zeigt nur noch den Chat, ohne Menüleisten (Handy hoch und quer, PC); ⛶, × oder Esc führt zurück. Eigene Adresse <code>/claude/voll</code> – startet gleich im Vollbild, gut als Lesezeichen oder auf dem Home-Bildschirm (nur Administrator). Alarme kommen weiter als Meldung, Ton und Vibration.</li>'
           '<li><b>Eingabe:</b> Die Textzeile hat eine eigene Zeile in voller Breite über den Knöpfen; sie wächst beim Schreiben bis 5 Zeilen, danach blättert man im Feld. Auf dem iPhone bleibt sie über der Tastatur.</li>'
           '<li><b>Blättern und Live-Vorschau:</b> Beim Blättern erscheinen rechts für 2 s ⤒ (an den Anfang) und ⤓ (ans Ende). Die Ansicht springt nur beim eigenen Senden ans Ende; kommt danach Neues, bleibt sie stehen und «↓ Neue Antwort» führt hin. 👁 in der Knopfreihe unten (rechts neben 🙂) zeigt Bilder, die Claude gerade schreibt (SVG-Datei oder ```svg / ```html im Text), schon beim Entstehen – nur als Bild bzw. ohne Skripte; 👁 nochmals = aus (pro Gerät gemerkt), × schliesst die Vorschau.</li>'
           '</ul></section>\n'),
    "en": ('<section id="claude-chat" data-icon="🤖"><h2>Chat with Claude</h2><ul>'
           '<li><b>What:</b> More → On the go → «🤖 Chat with Claude» – a normal chat like on claude.ai, separate from Blinki: longer answers with lists, tables and '
           'code, the whole conversation goes along (very long conversations: the oldest parts are left out). Administrator only (not with an app key, '
           'not in operator mode).</li>'
           '<li><b>Service:</b> cloud only, with the address, key and format of Blinki (Ask Blinki → ⚙️ Blinki settings → Cloud; the switch «Use the '
           'cloud» is only for Blinki). You choose the model per conversation; the model of Blinki is suggested. Errors (key, credit, address) are shown '
           'in your language; the key never appears.</li>'
           '<li><b>What is sent:</b> your messages, your 📏 rules and 🧠 memories and your attachments. Files of «🤖 Claude» only when Claude reads them; '
           'the camera picture only when you explicitly ask for it; pictures of recordings only with their switch on (off by default); web search / '
           'web pages and running code only with their switches. 📎 Attachments: up to 4 per message, pictures (up to 3 MB, made smaller) and text files '
           '(UTF-8, up to 100 KB).</li>'
           '<li><b>What Claude can do:</b> the tools under «⚙️ Tools» in the chat – folder «🤖 Claude», code, internet, camera, recordings, reminders, '
           'radio and controlling MoveEye (with the rights list of Blinki and the phrase «So sei es»). Never: deleting recordings, access data and '
           'passwords. Everything runs on your API key – see «💰 Cloud costs».</li>'
           '<li><b>Conversations:</b> ☰ shows the list – new, rename, delete one by one. Stored only on the device (at most 40 conversations of 4 MB each; '
           'older pictures stay only as a preview), not in the diagnosis package and not in the log. ⏹ stops an answer, 📋 copies it.</li>'
           '<li><b>Full screen:</b> ⛶ below in the row of buttons (📎 🎙 🙂 👁 ⛶ … ➤) shows only the chat, without menu bars (phone upright and sideways, PC); ⛶, × or Esc goes back. Own address <code>/claude/voll</code> – starts in full screen, good as a bookmark or on the home screen (administrator only). Alarms still come as a message, sound and vibration.</li>'
           '<li><b>Input:</b> The text line has its own row in full width above the buttons; it grows while you write up to 5 lines, then it scrolls inside. On the iPhone it stays above the keyboard.</li>'
           '<li><b>Scrolling and live preview:</b> while scrolling, ⤒ (to the beginning) and ⤓ (to the end) show on the right for 2 s. the view jumps to the end only when you send; when something new arrives after that it stays put and «↓ New answer» takes you there. 👁 in the row of buttons below (right of 🙂) shows pictures Claude is writing (SVG file or ```svg / ```html in the text) while they are made – only as a picture or without scripts; 👁 again = off (kept per device), × closes the preview.</li>'
           '</ul></section>\n'),
    "fr": ('<section id="claude-chat" data-icon="🤖"><h2>Discuter avec Claude</h2><ul>'
           '<li>Plus → En route → «🤖 Discuter avec Claude» : une discussion normale comme sur claude.ai, séparée de Blinki – réponses plus longues (listes, tableaux, code), '
           'toute la conversation est envoyée (les parties les plus anciennes tombent si elle est très longue). Administrateur seulement.</li>'
           '<li>Cloud seulement, avec l’adresse, la clé et le format de Blinki ; modèle au choix par conversation. Part au service : tes messages, tes 📏 règles et 🧠 souvenirs, tes pièces jointes ; '
           'les fichiers de «🤖 Claude» seulement si Claude les lit ; l’image de la caméra seulement si tu la demandes explicitement ; les images des '
           'enregistrements seulement avec leur interrupteur (désactivé par défaut) ; recherche Web / pages Web et exécution de code seulement avec leurs interrupteurs. '
           'Claude peut utiliser les outils sous «⚙️ Outils» (dossier, code, Internet, caméra, enregistrements, rappels, radio, piloter MoveEye avec la liste '
           'des droits de Blinki et «So sei es») ; jamais : supprimer des enregistrements, accès et mots de passe. Tout passe par ta clé API, voir «💰 Coûts du cloud». Pièces jointes : jusqu’à 4, images (3 Mo) et fichiers texte (100 Ko).</li>'
           '<li>☰ conversations : nouvelle, renommer, supprimer. Enregistrées seulement sur l’appareil (40 au maximum), ni dans le paquet de diagnostic ni dans le journal.</li>'
           '<li>⛶ plein écran (en bas, à côté de 📎) : seulement la discussion, sans barres de menu ; ⛶, × ou Échap pour revenir. Adresse propre <code>/claude/voll</code> (favori, écran d’accueil ; administrateur seulement).</li>'
           '<li>Saisie : la ligne de texte occupe toute la largeur au-dessus des boutons ; elle s’agrandit jusqu’à 5 lignes, puis défile.</li>'
           '<li>La vue ne descend que quand tu envoies ; «↓ Nouvelle réponse» mène au nouveau. En faisant défiler, ⤒ / ⤓ à droite mènent au début / à la fin (2 s). 👁 : aperçu en direct des images (SVG / HTML) pendant que Claude les écrit, sans scripts.</li>'
           '</ul></section>\n'),
    "it": ('<section id="claude-chat" data-icon="🤖"><h2>Chatta con Claude</h2><ul>'
           '<li>Altro → In viaggio → «🤖 Chatta con Claude»: una chat normale come su claude.ai, separata da Blinki – risposte più lunghe (elenchi, tabelle, codice), '
           'tutta la conversazione viene inviata (se è molto lunga cadono le parti più vecchie). Solo amministratore.</li>'
           '<li>Solo cloud, con indirizzo, chiave e formato di Blinki; modello a scelta per conversazione. Al servizio vanno: i tuoi messaggi, le tue 📏 regole e i 🧠 ricordi, gli allegati; '
           'i file di «🤖 Claude» solo se Claude li legge; l’immagine della telecamera solo se la chiedi esplicitamente; le immagini delle registrazioni '
           'solo con il loro interruttore (disattivato di serie); ricerca Web / pagine Web ed esecuzione di codice solo con i loro interruttori. '
           'Claude può usare gli strumenti sotto «⚙️ Strumenti» (cartella, codice, Internet, telecamera, registrazioni, promemoria, radio, comandare MoveEye con '
           'l’elenco dei diritti di Blinki e «So sei es»); mai: eliminare registrazioni, accessi e password. Tutto passa dalla tua chiave API, vedi «💰 Costi del cloud». Allegati: fino a 4, immagini (3 MB) e file di testo (100 KB).</li>'
           '<li>☰ conversazioni: nuova, rinomina, elimina. Salvate solo sul dispositivo (al massimo 40), né nel pacchetto di diagnosi né nel registro.</li>'
           '<li>⛶ schermo intero (in basso, accanto a 📎): solo la chat, senza barre dei menu; ⛶, × o Esc per tornare. Indirizzo proprio <code>/claude/voll</code> (segnalibro, schermata home; solo amministratore).</li>'
           '<li>Inserimento: la riga di testo occupa tutta la larghezza sopra i pulsanti; cresce fino a 5 righe, poi scorre.</li>'
           '<li>La vista scende solo quando invii; «↓ Nuova risposta» porta al nuovo. Scorrendo, ⤒ / ⤓ a destra portano all’inizio / alla fine (2 s). 👁: anteprima dal vivo delle immagini (SVG / HTML) mentre Claude le scrive, senza script.</li>'
           '</ul></section>\n'),
    "rm": ('<section id="claude-chat" data-icon="🤖"><h2>Chattar cun Claude</h2><ul>'
           '<li>Dapli → Sin viadi → «🤖 Chattar cun Claude»: in chat normal sco sin claude.ai, separà da Blinki – respostas pli lungas (glistas, tabellas, code), '
           'l’entir discurs va cun (sch’el è fitg lung crodan las parts las pli veglias). Mo administratur.</li>'
           '<li>Mo cloud, cun adressa, clav e format da Blinki; model tenor giavisch per discurs. Al servetsch van: tes messadis, tias 📏 reglas e 🧠 regordientschas, tias agiuntas; '
           'datotecas da «🤖 Claude» mo sche Claude las legia; il maletg da la camera mo sche ti al dumondas explicitamain; maletgs da registraziuns '
           'mo cun lur interruptur (deactivà da fabrica); tschertga en il web / paginas web ed execuziun da code mo cun lur interrupturs. '
           'Claude po duvrar ils utensils sut «⚙️ Utensils» (ordinatur, code, internet, camera, registraziuns, promemorias, radio, manar MoveEye cun la glista '
           'dals dretgs da Blinki e «So sei es»); mai: stizzar registraziuns, access e pleds-clav. Tut passa sur tia clav API, guarda «💰 Custs dal cloud». Agiuntas: fin 4, maletgs (3 MB) e datotecas da text (100 KB).</li>'
           '<li>☰ discurs: nov, renumnar, stizzar. Memorisads mo sin l’apparat (maximalmain 40), ni en il pachet da diagnosa ni en il protocol.</li>'
           '<li>⛶ visualisaziun cumpletta (sut, sper 📎): mo il chat, senza tavlas da menu; ⛶, × u Esc per turnar. Atgna adressa <code>/claude/voll</code> (segnapagina, visur da partenza; mo administratur).</li>'
           '<li>Endataziun: la lingia da text ha tut la ladezza sur ils buttuns; ella crescha fin 5 lingias, lura va ella a rodlar.</li>'
           '<li>La vista va giu mo cura che ti trametas; «↓ Nova resposta» maina tar il nov. Durant scrollar mainan ⤒ / ⤓ a dretga al cumenzament / a la fin (2 s). 👁: prevista live da maletgs (SVG / HTML) durant che Claude als scriva, senza scripts.</li>'
           '</ul></section>\n'),
}


def _help_cc(doc, lang):
    if 'id="claude-chat"' in doc or not _HELP_CC.get(lang):
        return doc
    i = doc.find('<section id="tips"')
    return doc[:i] + _HELP_CC[lang] + doc[i:] if i >= 0 else doc


_hp_en_cc = HELP_PAGE.find('<div lang="en">') if isinstance(HELP_PAGE, str) else -1
if _hp_en_cc > 0:
    HELP_PAGE = _help_cc(HELP_PAGE[:_hp_en_cc], "de") + _help_cc(HELP_PAGE[_hp_en_cc:], "en")
for _L in ("fr", "it", "rm"):
    if isinstance(HELP_X, dict) and HELP_X.get(_L):
        HELP_X[_L] = _help_cc(HELP_X[_L], _L)


# ---- the window (Tk): Mehr → «🤖 Chat with Claude» opens the page in the browser --------------------------------------------------
CC_TK_MORE_HOOKS = []                    # [(label() -> text, action())]: more buttons below «🤖 Chat with Claude» (Haken-Liste statt Hülle)
if GUI_OK:
    _cc_tk_more_base = App._tk_more_bar

    def _cc_tk_more_bar(self, parent):
        f = _cc_tk_more_base(self, parent)
        row = max([int(x.grid_info().get("row", 0)) for x in f.grid_slaves()] + [-1]) + 1
        self._fbtn(f, "🤖 " + tr("Chat with Claude"), lambda: self._open_page("/claude")).grid(row=row, column=0, sticky="ew", padx=(0, 6), pady=(0, 6))
        for lab, act in CC_TK_MORE_HOOKS:                       # Haken-Liste (21.12.2026): weitere Knöpfe darunter, z. B. «🌐 claude.ai öffnen»
            row += 1
            self._fbtn(f, lab(), act).grid(row=row, column=0, sticky="ew", padx=(0, 6), pady=(0, 6))
        return f

    # wraps: App._tk_more_bar (after 639zzzzk_blinki_web)
    App._tk_more_bar = _cc_tk_more_bar


# ---- self-test (no network: a folder of its own, a stand-in instead of the stream) ------------------------------------------------
def cc_selftest():
    import tempfile as _tf
    assert all(DE.get(k) and all(TRX[L].get(k) for L in ("fr", "it", "rm")) for k in CC_TX), "texts in 5 languages"
    assert not any("ß" in v[0] for v in CC_TX.values()), "Swiss German: no ß"
    for r in ("view", "family", "kid", "custom"):
        assert not any(role_allows(r, p, m, {}) for p in CC_PATHS for m in ("GET", "POST")), "only the administrator: " + r
    assert role_allows("admin", "/api/claude/ask", "POST", {}) and all(p in APPKEY_DENY_PATHS for p in CC_PATHS) and "/api/claude/ask" in LOCK_DENY_PATHS
    assert 'id="claude-chat"' in HELP_PAGE and 'href="/claude"' in MORE_PAGE and "/*CCHATDE*/" in CLAUDE_CHAT_PAGE
    _tm = dict((g_, ms_) for g_, _t, ms_ in MORE_GROUPS)["travel"]          # 4.40: «Unterwegs», right after «Karte»
    assert _tm.index('href="/claude"') == _tm.index('href="/karte"') + 1, _tm
    _mg = more_grouped(MORE_PAGE)
    assert _mg.find('href="/karte"') < _mg.find('href="/claude"') < _mg.find('class="mg mg-help"'), "Mehr: Claude in «Unterwegs» after «Karte»"
    _j = {"text": ""}                                                          # 4.40 live preview: the tool input as it comes
    for _ev in ({"type": "message_start"}, {"type": "content_block_start", "index": 1, "content_block": {"type": "tool_use", "name": "backpack_write"}},
                {"type": "content_block_delta", "index": 1, "delta": {"type": "input_json_delta", "partial_json": '{"path": "a.svg", "content": "<svg'}},
                {"type": "content_block_delta", "index": 0, "delta": {"type": "input_json_delta", "partial_json": "X"}}):
        _cc_live(_j, _ev)
    assert _j["live"]["json"] == '{"path": "a.svg", "content": "<svg' and not _j["live"]["done"], _j
    _cc_live(_j, {"type": "content_block_stop", "index": 1})
    assert _j["live"]["done"]
    assert 'id="cc-full-in"' in CLAUDE_CHAT_PAGE and "/claude/voll" in CC_PATHS and json.loads(cc_full_manifest_json())["start_url"] == "/claude/voll"
    old_dir, old_cfg = CC["dir"], {k: CFG.get(k) for k in ("blinki_cloud_url", "blinki_cloud_key", "blinki_cloud_model", "blinki_cloud_fmt", "claude_files_on", "claude_code_on", "claude_web_on", "claude_mem_on", "claude_info_on", "claude_cam_on", "claude_rec_on", "claude_remind_on", "claude_radio_on", "claude_ctl_on", "claude_log_on", "claude_alm_on", "claude_map_on", "claude_diag_on", "claude_pack_on", "claude_show_on", "claude_form_on", "claude_term_on")}
    tmp = _tf.mkdtemp(prefix="mw_cc_selftest_")
    try:
        CC["dir"] = tmp
        CFG.update(blinki_cloud_url="https://api.anthropic.com", blinki_cloud_key="sk-selftest-0123456789", blinki_cloud_model="test-model", blinki_cloud_fmt="anthropic",
                   claude_files_on=False, claude_code_on=False, claude_web_on=False, claude_mem_on=False, claude_info_on=False, claude_cam_on=False, claude_rec_on=False, claude_remind_on=False, claude_radio_on=False, claude_ctl_on=False, claude_log_on=False, claude_alm_on=False, claude_map_on=False, claude_diag_on=False, claude_pack_on=False, claude_show_on=False, claude_form_on=False, claude_term_on=False)   # the tools (639zzzzk_claude_werkzeuge) switched off: then never «tools»
        c, why = cc_new()
        assert c and c["model"] == "test-model" and cc_list()[0]["id"] == c["id"], why
        assert oct(os.stat(os.path.join(tmp, c["id"] + ".json")).st_mode & 0o777) == "0o600" and oct(os.stat(tmp).st_mode & 0o777) == "0o700", "private files"
        png = _ccb64.b64encode(cv2.imencode(".png", np.zeros((40, 60, 3), np.uint8))[1].tobytes()).decode()
        fl, why = cc_files([{"name": "a.png", "type": "image/png", "data": png}, {"name": "n.txt", "type": "text/plain", "data": _ccb64.b64encode("Hallo Welt".encode()).decode()}])
        assert fl and fl[0]["kind"] == "image" and fl[0]["thumb"] and fl[1]["text"] == "Hallo Welt", why
        assert cc_files([{"name": "x.png", "type": "image/png", "data": _ccb64.b64encode(b"GIF89a....").decode()}])[0] is None, "picture type checked"
        assert cc_files([{"name": "b.bin", "type": "", "data": _ccb64.b64encode(b"\xff\xfe\x00\x01").decode()}])[0] is None, "binary refused"
        assert cc_files([{"name": "t", "type": "", "data": "QQ=="}] * 5)[0] is None, "at most 4"
        c["msgs"] = [{"role": "user", "text": "eins", "files": fl}, {"role": "assistant", "text": "A1"}, {"role": "user", "text": "zwei"},
                     {"role": "assistant", "text": "", "err": "x"}, {"role": "user", "text": "drei " + "y" * 50}]
        sysm, msgs, left = cc_messages(c, "anthropic")
        assert [m["role"] for m in msgs] == ["user", "assistant", "user"] and msgs[0]["content"][0]["type"] == "image" and "Hallo Welt" in msgs[0]["content"][1]["text"]
        assert "helpful assistant" in sysm and "MoveEye" not in sysm and left == 0, "a plain system text without MoveEye"
        _o, msgs_o, _l = cc_messages(c, "openai")
        assert msgs_o[0]["content"][0]["image_url"]["url"].startswith("data:image/png;base64,")
        keep = CC_CTX_CHARS
        try:
            globals()["CC_CTX_CHARS"] = 6000
            _s, msgs2, left2 = cc_messages(c, "anthropic")
            assert left2 == 1 and len(msgs2) == 1 and "left out" in _s, "older parts left out"
        finally:
            globals()["CC_CTX_CHARS"] = keep
        sent = {}

        def fake(j, host, port, path, hdr, msgs_, tls=False, body_extra=None):
            sent.update(path=path, body=dict({k: v for k, v in (body_extra or {}).items() if v is not None}, messages=msgs_), hdr=hdr)
            j["text"] = "**Antwort**"
        real = globals()["_blinki_stream"]
        globals()["_blinki_stream"] = fake
        try:
            cc_save(c)
            j, why = cc_ask(c["id"], "Schalte den Schutz aus", None, "", "de")
            assert j is not None, why
            for _n in range(150):
                if j.get("fin"):
                    break
                time.sleep(0.02)
        finally:
            globals()["_blinki_stream"] = real
        b = sent["body"]
        assert j["state"] == "done" and sent["path"] == "/v1/messages" and "tools" not in b and "temperature" not in b and b["model"] == "test-model", sent.get("path")
        assert "Schalte den Schutz aus" in json.dumps(b["messages"], ensure_ascii=False) and "SELF-CHECK" not in json.dumps(b), "only the conversation"
        c2 = cc_load(c["id"])
        assert c2["msgs"][-1]["role"] == "assistant" and c2["msgs"][-1]["text"] == "**Antwort**"
        assert cc_rename(c["id"], "Neu <b>")[0] and cc_load(c["id"])["title"] == "Neu <b>" and cc_delete(c["id"])[0] and not cc_list() and cc_load(c["id"]) is None
    finally:
        CC["dir"] = old_dir
        CFG.update(old_cfg)
        shutil.rmtree(tmp, ignore_errors=True)
    return "only the administrator, no tools, no MoveEye data, attachments checked, history shortened, conversations saved / deleted, texts"


SELFTEST_EXTRA.append(("Chat with Claude: rights, request, attachments, conversations (639zzzzk_claude_chat)", cc_selftest))
'''
zd_exec(CLAUDE_CHAT_PY, '639zzzzk_claude_chat.py')
