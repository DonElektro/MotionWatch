#@ MoveEye – Teil 639zzra: «Gipfeltreffen» mit zwei Handys (Vermittlung auf dem Pi, Muster 639zzr «Schach zu zweit»). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: programm, spiele
#@ Einstieg: _639zzra_routes() (ROUTE_HOOKS: /gipfelfern/<op>, /spiele/gipfelfern/<op>), gf_api(), gf_spieleport(), gf_adresse_ok()
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/gipfeltreffen_fern_test.py, gf_selftest
#@ Entscheide: Gipfeltreffen mit zwei Handys, der Pi vermittelt nur (Besitzer 22.12.2026); Texte vorerst nur Deutsch (im Spiel)
# ----------------------------------------------------------------------------
# Der Pi rechnet das Spiel NICHT: das Handy, das den Raum eröffnet («a», Wirt), rechnet; das andere («b», Gast) schickt Befehle.
# Hier liegt je Sitz nur die NEUSTE Nachricht (kein Verlauf, nichts auf der Platte); die andere Seite holt sie mit Long Polling
# (bis 15 s). Räume verschwinden nach 6 Stunden ohne Verkehr. Der Inhalt «d» ist für den Pi undurchsichtig – jede Seite prüft im Spiel
# selbst alles, was von der anderen kommt (games/gipfeltreffen/index.html, sauberBild / sauberStand / wirtHoert).
#   POST neu                         -> {ok, code, token}                    Raum eröffnen (Sitz a)
#   POST beitreten {code[, token]}   -> {ok, token} | besetzt | weg          Sitz b; mit Token: zurück auf den eigenen Sitz
#   POST senden {code, token, d}     -> {ok}                                 d = JSON-Objekt, höchstens 8 KiB
#   GET  holen ?code&token&nr        -> {ok, nr, d}                          wartet, solange nr noch die neuste Nachricht der anderen Seite ist
#   GET  info                        -> {ok, offen, max}
#   GET  qr ?code&token&u            -> SVG: Adresse der Spielseite + ?fern=CODE, nie ein Token
# Wege wie beim Schach: Spiele-Port (GAMESRV_API, Origin geprüft), /gipfelfern/<op> angemeldet mit Recht «games», /p/<key>/gipfelfern/<op>
# nur bei offener Spielecke, /spiele/gipfelfern/<op> nur aus dem eigenen WLAN. Fehler sind Codes, die Texte stehen im Spiel.
# Fäden: jede Verbindung hat ihren eigenen Faden (threaded, keine feste Zahl); damit wartende Anfragen nicht überhandnehmen, wartet je
# Sitz nur die neuste (höchstens 2 × 10 Räume) und zusammen höchstens GF_GRENZEN["warter"] – sonst kommt die Antwort sofort.
# Der Programmtext steht in EINEM Literal (wie 639zzr): werkzeuge/bauen.py legt es in die Zusatz-ZIP, ohne ZIP fehlt nur dieses Spiel zu zweit.
# ----------------------------------------------------------------------------
GIPFELF_PY = r'''import hmac
GF_ABC = "ACDEFHJKMNPQRTUVWXY3479"            # wie beim Schach: gut lesbar (kein 0/O, 1/I/L, 2/Z, 5/S, 6/G, 8/B)
GF_GRENZEN = {"raeume": 10, "frist": 6 * 3600, "idle_weg": 600.0, "posts": (40, 2.0), "neu_ip": (8, 600.0), "falsch_ip": (15, 300.0),
              "warten": 15.0, "warter": 24, "gross": 8192}
GF = {"raeume": {}, "cond": threading.Condition(), "ip": {}, "warter": 0}
GF_POST, GF_GET = ("neu", "beitreten", "senden"), ("info", "holen", "qr")
GF_QR = qr_svg                                # Text -> SVG
GF_POST_MAX = 12 * 1024                       # Bytes je POST, nur für diesen Weg (Schach: 4096); der Inhalt «d» höchstens GF_GRENZEN["gross"]
PERM_GET["games"] = tuple(PERM_GET.get("games", ())) + ("/gipfelfern/",)
PERM_POST["games"] = set(PERM_POST.get("games", ())) | {"/gipfelfern/" + o for o in GF_POST}


def _gf_hash(t):
    return hashlib.sha256(str(t).encode()).hexdigest()


def _gf_ip_ok(ip, art, now, zaehlen=True):
    n, s = GF_GRENZEN[art]
    L = GF["ip"].setdefault(art + "|" + str(ip), [])
    L[:] = [x for x in L if now - x < s]
    if len(L) >= n:
        return False
    if zaehlen:
        L.append(now)
    if len(GF["ip"]) > 2000:
        GF["ip"] = {k: v for k, v in GF["ip"].items() if v and now - v[-1] < 900}
    return True


def _gf_platz(now):
    for k in [k for k, R in GF["raeume"].items() if now - R["t"] > GF_GRENZEN["frist"]]:
        GF["raeume"].pop(k)
    if len(GF["raeume"]) < GF_GRENZEN["raeume"]:
        return True
    alt = min(GF["raeume"], key=lambda k: GF["raeume"][k]["t"])
    if now - GF["raeume"][alt]["t"] < GF_GRENZEN["idle_weg"]:
        return False
    GF["raeume"].pop(alt)
    return True


def _gf_sitz(R, token):
    h = _gf_hash(token) if token else ""
    for c in ("a", "b"):
        if h and R["sitze"][c] and hmac.compare_digest(R["sitze"][c], h):
            return c
    return None


def gf_adresse_ok(u):
    """die Adresse der Spielseite für den QR-Code: nur …/g/ oder …/games/gipfeltreffen/, beim Host mit der Vorsilbe («/demo»)"""
    vor = re.escape(str(HOST.get("prefix") or "")) if "HOST" in globals() else ""
    return len(u) <= 300 and bool(re.fullmatch(r"https?://[A-Za-z0-9.\-:\[\]]+(?:%s)?(/p/[A-Za-z0-9_\-]{1,64}|/spiele)?/(g|games)/gipfeltreffen/(index\.html)?" % vor, u))


def gf_api(op, methode, args, d, ip="?", warten=True):
    now = time.time()
    args = args or {}
    d = d if isinstance(d, dict) else {}
    if op not in GF_POST + GF_GET or (methode == "POST") != (op in GF_POST):
        return 404, {"ok": False, "fehler": "unbekannt"}
    src = d if methode == "POST" else args
    code = re.sub(r"[^A-Z0-9]", "", str(src.get("code") or "").upper())[:8]
    token = str(src.get("token") or "")[:64]
    with GF["cond"]:
        if op == "info":
            return 200, {"ok": True, "offen": len(GF["raeume"]), "max": GF_GRENZEN["raeume"]}
        if op == "neu":
            if not _gf_ip_ok(ip, "neu_ip", now):
                return 429, {"ok": False, "fehler": "zu_oft"}
            if not _gf_platz(now):
                return 429, {"ok": False, "fehler": "voll"}
            while True:
                code = "".join(secrets.choice(GF_ABC) for _ in range(4))
                if code not in GF["raeume"]:
                    break
            tok = secrets.token_urlsafe(18)
            GF["raeume"][code] = {"t": now, "sitze": {"a": _gf_hash(tok), "b": ""}, "post": {"a": [0, None], "b": [0, None]}, "tempo": {"a": [], "b": []}, "holt": {"a": 0, "b": 0}}
            return 200, {"ok": True, "code": code, "token": tok}
        if not _gf_ip_ok(ip, "falsch_ip", now, zaehlen=False):            # Codes raten: nach zu vielen falschen wartet diese Adresse
            return 429, {"ok": False, "fehler": "zu_oft"}
        R = GF["raeume"].get(code)
        if R is None:
            _gf_ip_ok(ip, "falsch_ip", now)
            return 404, {"ok": False, "fehler": "weg"}
        sitz = _gf_sitz(R, token)
        if op == "beitreten" and not token:
            if R["sitze"]["b"]:
                return 409, {"ok": False, "fehler": "besetzt"}
            tok = secrets.token_urlsafe(18)
            R["sitze"]["b"] = _gf_hash(tok)
            R["t"] = now
            return 200, {"ok": True, "token": tok}
        if sitz is None:
            _gf_ip_ok(ip, "falsch_ip", now)
            return 403, {"ok": False, "fehler": "token"}
        R["t"] = now
        if op == "beitreten":
            return 200, {"ok": True, "token": token}
        if op == "qr":
            u = str(args.get("u") or "")
            if not gf_adresse_ok(u):
                return 404, {"ok": False, "fehler": "qr"}
            return 200, (GF_QR(u + "?fern=" + code).encode("utf-8"), "image/svg+xml")
        if op == "senden":
            n, s = GF_GRENZEN["posts"]
            L = R["tempo"][sitz]
            L[:] = [x for x in L if now - x < s]
            if len(L) >= n:
                return 429, {"ok": False, "fehler": "zu_oft"}
            L.append(now)
            if not isinstance(d.get("d"), dict):
                return 400, {"ok": False, "fehler": "daten"}
            if len(json.dumps(d["d"])) > GF_GRENZEN["gross"]:
                return 413, {"ok": False, "fehler": "gross"}
            R["post"][sitz] = [R["post"][sitz][0] + 1, d["d"]]
            GF["cond"].notify_all()
            return 200, {"ok": True}
        ander = "b" if sitz == "a" else "a"                                # holen
        try:
            nr = int(args.get("nr", -1))
        except (TypeError, ValueError):
            nr = -1
        R["holt"][sitz] = ich = R["holt"][sitz] + 1                        # je Sitz wartet nur die neuste Anfrage: eine ältere (Seite neu
        GF["cond"].notify_all()                                            # geladen, Handy aufgewacht) gibt ihren Faden sofort frei
        if warten and R["post"][ander][0] == nr and GF["warter"] < GF_GRENZEN["warter"]:
            ende = now + GF_GRENZEN["warten"]
            GF["warter"] += 1
            try:
                while R["post"][ander][0] == nr and time.time() < ende and GF["raeume"].get(code) is R and R["holt"][sitz] == ich:
                    GF["cond"].wait(min(1.0, max(.01, ende - time.time())))
            finally:
                GF["warter"] -= 1
        if GF["raeume"].get(code) is not R:
            return 404, {"ok": False, "fehler": "weg"}
        return 200, {"ok": True, "nr": R["post"][ander][0], "d": R["post"][ander][1]}


# ---- Spiele-Port (eigene Herkunft, eigenes WLAN): /gipfelfern/<op> (340: GAMESRV_API) ------------------------------------------------
def gf_spieleport(h, method, path):
    from urllib.parse import urlsplit, parse_qs
    hdr = {"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"}
    d, args = {}, {}
    if method == "POST":
        o = h.headers.get("Origin")                                  # eine Seite von anderswo darf hier nichts senden
        if o is not None:
            try:
                ok_ = urlsplit(o).netloc.lower() == (h.headers.get("Host") or "").lower()
            except ValueError:
                ok_ = False
            if not ok_:
                h.close_connection = True
                return _sf_antwort(h, 403, {"ok": False, "fehler": "fremd"}, hdr)
        try:
            n = int(h.headers.get("Content-Length") or 0)
        except ValueError:
            n = -1
        if not 0 <= n <= GF_POST_MAX:
            h.close_connection = True
            return _sf_antwort(h, 413, {"ok": False, "fehler": "gross"}, hdr)
        try:
            d = json.loads(h.rfile.read(n) or b"{}")
        except ValueError:
            pass
    else:
        args = {k: v[0] for k, v in parse_qs(urlsplit(h.path).query).items()}
    try:
        st, out = gf_api(path[len("/gipfelfern/"):], method, args, d, h.client_address[0])
    except Exception as e:                                           # nie eine abgebrochene Verbindung für das Handy
        log_event("web", f"Gipfeltreffen (zwei Handys): {e.__class__.__name__}")
        st, out = 500, {"ok": False, "fehler": "fehler"}
    return _sf_antwort(h, st, out, hdr)


GAMESRV_API["/gipfelfern/"] = gf_spieleport


# ---- Hauptadresse: angemeldet (Recht «games»), Gäste von «Spiele freigeben», /spiele (eigenes WLAN) -----------------------------------
def _639zzra_routes(app, reply, body):                    # + 639zzra
    from flask import Response, request

    def antwort(o, st):
        if isinstance(o, tuple):
            return Response(o[0], st, mimetype=o[1], headers={"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff",
                                                              "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; sandbox"})
        return Response(json.dumps(o), st, mimetype="application/json", headers={"Cache-Control": "no-store"})

    def run(op):
        if request.method == "POST" and not 0 <= (request.content_length if request.content_length is not None else -1) <= GF_POST_MAX:
            return antwort({"ok": False, "fehler": "gross"}, 413)    # zuerst die Grösse: Grosses (oder ohne Länge) wird nicht gelesen
        d = request.get_json(force=True, silent=True) if request.method == "POST" else {}
        st, out = gf_api(op, request.method, request.args.to_dict(), d, sf_ip(request.remote_addr, request.headers.get("X-Forwarded-For", "")))
        return antwort(out, st)

    @app.route("/gipfelfern/<op>", methods=["GET", "POST"])
    def gipfelfern_login(op):                     # Anmeldung + Recht «games» (auth / role_guard, 550)
        return run(op)

    @app.route("/p/<key>/gipfelfern/<op>", methods=["GET", "POST"])
    def gipfelfern_gast(key, op):                 # Gäste: nur solange «Spiele freigeben» an ist, mit dem Raum-Schlüssel
        if not (party_on() and hmac.compare_digest(str(PARTY.get("key") or "").encode(), key.encode())):
            return antwort({"ok": False, "fehler": "zu"}, 404)
        return run(op)

    @app.route("/spiele/gipfelfern/<op>", methods=["GET", "POST"])
    def gipfelfern_spiele(op):                    # wie /spiele: nur aus dem eigenen WLAN
        if not lan_guest_ip(request.remote_addr, request.headers.get("X-Forwarded-For", "") or request.headers.get("Forwarded", "")):
            return antwort({"ok": False, "fehler": "zu"}, 404)
        return run(op)


ROUTE_HOOKS.append(_639zzra_routes)


# ---- Selbsttest ----------------------------------------------------------------------------------------------------
def gf_selftest():
    GF["raeume"].clear(); GF["ip"].clear()
    st, x = gf_api("neu", "POST", {}, {}, "t"); assert st == 200 and len(x["code"]) == 4
    c, a = x["code"], x["token"]
    st, y = gf_api("beitreten", "POST", {}, {"code": c.lower()}, "t"); assert st == 200
    b = y["token"]
    assert gf_api("beitreten", "POST", {}, {"code": c}, "t")[1]["fehler"] == "besetzt"
    assert gf_api("beitreten", "POST", {}, {"code": c, "token": b}, "t")[0] == 200
    assert gf_api("senden", "POST", {}, {"code": c, "token": a, "d": {"n": 1}}, "t")[0] == 200
    st, z = gf_api("holen", "GET", {"code": c, "token": b, "nr": "0"}, None, "t"); assert z["d"] == {"n": 1} and z["nr"] == 1
    t0 = time.time(); threading.Timer(.2, lambda: gf_api("senden", "POST", {}, {"code": c, "token": b, "d": {"bef": []}}, "t")).start()
    st, z = gf_api("holen", "GET", {"code": c, "token": a, "nr": "0"}, None, "t"); assert z["d"] == {"bef": []} and .1 < time.time() - t0 < 3
    assert gf_api("holen", "GET", {"code": c, "token": "falsch"}, None, "t")[0] == 403 and gf_api("holen", "GET", {"code": "AAAA", "token": a}, None, "t")[0] == 404
    assert gf_api("senden", "POST", {}, {"code": c, "token": a, "d": {"x": "y" * 9000}}, "t")[0] == 413
    assert gf_api("neu", "GET", {}, {}, "t")[0] == 404 and a not in json.dumps(GF["raeume"][c])
    for _ in range(20):
        gf_api("holen", "GET", {"code": "ZZZZ", "token": "x"}, None, "raten")
    assert gf_api("beitreten", "POST", {}, {"code": c, "token": b}, "raten")[0] == 429
    GF["raeume"].clear(); GF["ip"].clear()
    assert gf_adresse_ok("http://pi:5003/g/gipfeltreffen/") and gf_adresse_ok("https://pi/p/abc/g/gipfeltreffen/index.html") and gf_adresse_ok("http://pi/spiele/g/gipfeltreffen/")
    assert not gf_adresse_ok("http://pi/g/schach/") and not gf_adresse_ok("javascript:alert(1)//x/g/gipfeltreffen/") and not gf_adresse_ok("http://a@b/g/gipfeltreffen/")
    assert "/gipfelfern/senden" in PERM_POST["games"] and role_allows("kid", "/gipfelfern/holen", "GET", {}) and role_allows("kid", "/gipfelfern/senden", "POST", {})
    assert not role_allows("custom", "/gipfelfern/senden", "POST", {}, set()) and not role_allows("custom", "/gipfelfern/holen", "GET", {}, set())
    assert GAMESRV_API.get("/gipfelfern/") is gf_spieleport and GF_POST_MAX == 12288
    return "Gipfeltreffen on two phones: room, two seats, long polling (one waiting request per seat), limits, rights «games», QR address"


SELFTEST_EXTRA.append(("Gipfeltreffen on two phones: relay (639zzra)", gf_selftest))
'''
if GIPFELF_PY and "_sf_antwort" in globals():               # (braucht die Antwort- und Adress-Helfer von 639zzr)
    import linecache as _gflc
    _gflc.cache["639zzra_gipfeltreffen_fern.py"] = (len(GIPFELF_PY), None, GIPFELF_PY.splitlines(True), "639zzra_gipfeltreffen_fern.py")
    exec(compile(GIPFELF_PY, "639zzra_gipfeltreffen_fern.py", "exec"), globals())
