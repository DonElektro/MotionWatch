#@ MoveEye – Teil 639zzzzw_labor_feedback: Feedback aus dem Roboter-Labor im Browser (Roboter/ auf der Homepage) über die MoveEye beim Host (POST /demo/api/labor/feedback -> feedback_send, Teil 370). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: homepage, programm
#@ Einstieg: labfb_norm(), labfb_origin_ok(), labfb_visitor()
#@ Überschreibt: host_routes (639zzzzw_host_demo)
#@ Startet: –
#@ Tests: werkzeuge/demo_start_test.py, werkzeuge/host_demo_test.py, werkzeuge/labor_feedback_test.py, werkzeuge/web_moveeye_test.py
#@ Entscheide: Knopf «Feedback» im Roboter-Labor, nur im Host-Modus, keine Push-Adresse in der Seite (Besitzer, Fragebogen 29.11.2026)
# ----------------------------------------------------------------------------
# Besitzer (Fragebogen 29.11.2026 00:25): the robot lab of its own (Roboter/, Sim scripts/roboter_feedback.gd) gets a button
#   «Feedback» - kind (bug / idea / praise / question), stars 1-5, text, contact and a small picture of the lab view (both
#   optional). The page knows NO push address: it posts to the MoveEye on the host (host mode, Teil 639zzzzw) at
#   <origin of the page>/demo/api/labor/feedback - the same rule as the web simulator (wss://<origin>/demo/simtun), so
#   nothing is configured and nothing secret is in the page. MoveEye hands it to feedback_send (370: 5 per hour, outbox,
#   sent by feedback_flush exactly like every other feedback, src «labor», page «Roboter-Labor»).
#   * Only in host mode (wraps host_routes); a normal MoveEye has no such address.
#   * Origin: only the own homepage - the host of the request itself (Host / X-Forwarded-Host, like origin_ok of 550) and
#     LABFB_ORIGINS; https only (http only for 127.0.0.1 / localhost, tests). Other origins: 403, no CORS headers. Without
#     Origin (no browser): 403. CORS answers carry exactly the asking origin (Vary: Origin), preflight OPTIONS too.
#   * Spam brake: on top of the 5 per hour of feedback_send at most LABFB_PER_VISITOR per visitor - the visitor is a hash
#     of the IP with a random salt of this process (only in memory, never saved, never logged; gone at every restart).
#   * Sizes: body at most LABFB_MAX_BODY (Content-Length needed), text 3..LABFB_TEXT_MAX, contact 120, picture only JPEG
#     up to FB_SHOT_MAX (370), extra fields short and cleaned.
#   * Privacy: the IP is not stored (only its salted hash, in memory, for LABFB_WINDOW); the contact only goes into the
#     message (outbox until sent, as in 370), never into the log; the log line says only that a lab feedback came.
#   * The answer is a code the page shows in its language: ok | origin | rate | short | big | shot | bad (+ HTTP status).
# The network lock of host mode lets the feedback threads of 370 («feedback», «fb-flush») reach the two feedback servers
#   (HOST_FB_THREADS in 639zzzzw) - nothing else. Tests: werkzeuge/labor_feedback_test.py, werkzeuge/roboter_feedback_test.gd.
# ----------------------------------------------------------------------------
LABFB_PATH = "/api/labor/feedback"
LABFB_ORIGINS = ("https://kevlaschef.com", "https://www.kevlaschef.com", "https://moveeye.kevlaschef.com")
LABFB_MAX_BODY = 600 * 1024               # JSON with a picture of FB_SHOT_MAX (350 KB) as base64 (~470 KB) and the text
LABFB_TEXT_MAX = 2000
LABFB_WINDOW = 3600                       # s - how long a visitor hash is remembered (memory only)
LABFB_PER_VISITOR = ((600, 2), (3600, 3)) # (seconds, at most): 2 in 10 minutes, 3 per hour from the same visitor
LABFB_KINDS = ("bug", "idea", "praise", "question")
LABFB = {"hits": {}, "salt": os.urandom(16), "lock": threading.Lock(), "n": 0}
LABFB_PY = r'''
def labfb_norm(netloc, scheme):
    h = (netloc or "").strip().lower()
    if (scheme == "https" and h.endswith(":443")) or (scheme == "http" and h.endswith(":80")):
        h = h.rsplit(":", 1)[0]
    return h


def labfb_origin_ok(origin, host="", fwd_host=""):
    """the page that asks is the own homepage: https, and its host is the host of this request or in LABFB_ORIGINS
    (http only for 127.0.0.1 / localhost)"""
    from urllib.parse import urlparse
    try:
        u = urlparse(str(origin or "").strip())
    except ValueError:
        return False
    if u.scheme not in ("https", "http") or not u.netloc or u.path not in ("", "/") or u.query or "@" in u.netloc:
        return False
    want = labfb_norm(u.netloc, u.scheme)
    if u.scheme == "http" and want.rsplit(":", 1)[0].strip("[]") not in ("127.0.0.1", "localhost", "::1"):
        return False
    have = {labfb_norm(host, u.scheme)} if host else set()
    if fwd_host:
        have.add(labfb_norm(str(fwd_host).split(",")[0], u.scheme))
    for o in LABFB_ORIGINS:
        p = urlparse(o)
        if p.scheme == u.scheme:
            have.add(labfb_norm(p.netloc, p.scheme))
    return want in have


def labfb_visitor(remote, xff=""):
    """a salted hash of the visitor's IP (the host's proxy puts the browser's address first in X-Forwarded-For) - the
    IP itself is not kept anywhere"""
    ip = str(xff or "").split(",")[0].strip()[:45] or str(remote or "?")[:45]
    return hashlib.sha256(LABFB["salt"] + ip.encode("utf-8", "replace")).hexdigest()[:20]


def labfb_rate_ok(vid, now=None, count=False):
    """the brake per visitor (in memory): True = may send; count=True notes one accepted message"""
    now = time.time() if now is None else now
    with LABFB["lock"]:
        hits = LABFB["hits"]
        if len(hits) > 2000 or LABFB["n"] % 50 == 0:            # forget old visitors now and then
            for k in [k for k, v in hits.items() if not v or now - v[-1] > LABFB_WINDOW]:
                hits.pop(k, None)
        LABFB["n"] += 1
        h = [t for t in hits.get(vid, []) if now - t < LABFB_WINDOW]
        okk = all(sum(1 for t in h if now - t < s) < n for s, n in LABFB_PER_VISITOR)
        if okk and count:
            h.append(now)
        if h:
            hits[vid] = h
        else:
            hits.pop(vid, None)
        return okk


def labfb_clean(v, n):
    return re.sub(r"[^\w .+\-]", "", str(v or ""))[:n].strip()


def labfb_take(d, vid):
    """one message from the lab -> (code, HTTP status); hands it to feedback_send (370)"""
    import base64
    if not isinstance(d, dict):
        return "bad", 400
    text = str(d.get("text") or "").strip()
    if len(text) < 3:
        return "short", 400
    if len(text) > LABFB_TEXT_MAX:
        return "big", 413
    contact = str(d.get("contact") or "").strip()
    if len(contact) > 120:
        return "big", 413
    kind = str(d.get("kind") or "")
    kind = kind if kind in LABFB_KINDS else "idea"
    try:
        stars = max(0, min(5, int(d.get("stars") or 0)))
    except (TypeError, ValueError):
        stars = 0
    shot = None
    if d.get("shot"):
        try:
            shot = base64.b64decode(str(d.get("shot")), validate=True)
        except (ValueError, TypeError):
            return "shot", 400
        if len(shot) > FB_SHOT_MAX:
            return "big", 413
        if shot[:3] != b"\xff\xd8\xff":
            return "shot", 400
    if not labfb_rate_ok(vid):
        return "rate", 429
    extra = " · ".join(x for x in (("Modell " + labfb_clean(d.get("modell"), 24)) if labfb_clean(d.get("modell"), 24) else "",
                                   ("Sim " + labfb_clean(d.get("sim"), 12)) if labfb_clean(d.get("sim"), 12) else "",
                                   ("Sprache " + labfb_clean(d.get("lang"), 2)) if labfb_clean(d.get("lang"), 2) else "") if x)
    body_ = text + (("\n\nRoboter-Labor: " + extra) if extra else "")
    okk, err = feedback_send(kind, body_, contact, False, stars, "Roboter-Labor", shot, "labor")
    if not okk:
        return ("rate", 429) if "per hour" in str(err) else ("short", 400)
    labfb_rate_ok(vid, count=True)
    return "ok", 200


def labfb_routes(app):
    """POST / OPTIONS LABFB_PATH - before every other check of 550 (its origin_ok would refuse the homepage when it is
    another host than the one of MoveEye; its own, stricter check is here)"""
    from flask import request, Response

    def labfb_gate():
        if request.path != LABFB_PATH:
            return None
        o = request.headers.get("Origin") or ""
        okk = bool(o) and labfb_origin_ok(o, request.host, request.headers.get("X-Forwarded-Host", ""))
        hd = {"Vary": "Origin", "Cache-Control": "no-store"}
        if okk:
            hd.update({"Access-Control-Allow-Origin": o, "Access-Control-Allow-Credentials": "true"})

        def ans(code, st):
            return Response(json.dumps({"ok": code == "ok", "code": code}), st, hd, mimetype="application/json")
        if request.method == "OPTIONS":
            if not okk:
                return ans("origin", 403)
            hd.update({"Access-Control-Allow-Methods": "POST, OPTIONS", "Access-Control-Allow-Headers": "Content-Type",
                       "Access-Control-Max-Age": "600"})
            return Response("", 204, hd)
        if request.method != "POST":
            return ans("bad", 405)
        n = request.content_length
        if n is None or n > LABFB_MAX_BODY:
            return ans("big", 413)                       # (never reads a long body)
        raw = request.get_data(cache=False)
        if not okk:
            return ans("origin", 403)
        try:
            d = json.loads(raw.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            return ans("bad", 400)
        code, st = labfb_take(d, labfb_visitor(request.remote_addr, request.headers.get("X-Forwarded-For", "")))
        if code == "ok":
            log_event("web", "Feedback from the robot lab (homepage) - it is sent to the developer")
        return ans(code, st)
    app.before_request_funcs.setdefault(None, []).insert(0, labfb_gate)


_labfb_host_routes_base = host_routes


def _labfb_host_routes(app):                           # wraps: host_routes (639zzzzw) - host mode only: + LABFB_PATH
    _labfb_host_routes_base(app)
    try:
        labfb_routes(app)
    except Exception as e:
        log_event("sys", f"Host mode: lab feedback not available: {e}"[:200])


host_routes = _labfb_host_routes
'''
zd_exec(LABFB_PY and "\n" * 30 + LABFB_PY, "639zzzzw_labor_feedback.py")   # line 1 of LABFB_PY = line 31: the line numbers are those of this file
