#@ MoveEye – Teil 639zzrb: «Spurlos» mit bis zu 4 Handys und einem Monitor (Vermittlung auf dem Pi, Muster 639zzra «Gipfeltreffen»). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: programm, spiele
#@ Einstieg: _639zzrb_routes() (ROUTE_HOOKS: /spurlosfern/<op>, /spiele/spurlosfern/<op>), sl_api(), sl_spieleport()
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/spurlos_fern_test.py, sl_selftest
#@ Entscheide: «Spurlos» in die Spielecke, der Pi vermittelt nur (Besitzer 28.12.2026); Texte vorerst nur Deutsch (im Spiel)
#@   Spielleiter «Funzel» auf dem Gerät, das führt (Besitzer 30.12.2026, Freigabe moveeye-5): alles im Spiel selbst (games/spurlos/), der Pi vermittelt wie bisher
# ----------------------------------------------------------------------------
# Der Pi rechnet das Spiel NICHT: das Gerät, das den Raum eröffnet (Platz «a»: der Monitor oder das Handy des Agenten), rechnet; die anderen schicken Befehle.
# Je Platz und Thema liegt hier nur die NEUSTE Nachricht (kein Verlauf, nichts auf der Platte). Wer was sendet und bekommt, prüft der Pi:
#   bild  nur von «a», an alle anderen     (öffentlicher Stand; der Ort des Agenten steht erst offen drin, wenn er sich zeigen muss)
#         Ist der Monitor der Wirt, steht der Ort für das Handy des Agenten verschlüsselt drin («geh»; den Schlüssel schickt es selbst mit «bef», also nur
#         an «a»), und «agp» nennt seinen Platz: dorthin gehen keine Markierungen.
#   bef   nur von den anderen, nur an «a»  (Befehle der Jäger und des Agenten, Lebenszeichen eines Monitors)
#   mark  nur von den anderen, nie an «a»  (Markierungen der Jäger: und nie an den Platz des Agenten)
# Der Inhalt «d» ist für den Pi undurchsichtig – jede Seite prüft im Spiel selbst alles, was von der anderen kommt (pruefeBild, wirtHoert).
#   POST neu                           -> {ok, code, token}                 Raum eröffnen (Platz a)
#   POST beitreten {code[, token]}     -> {ok, token} | besetzt | weg       mit Token: zurück auf den eigenen Platz
#   POST senden {code, token, t, d}    -> {ok}                              t = Thema, d = JSON-Objekt, höchstens 8 KiB
#   GET  holen ?code&token&nr          -> {ok, nr, m: [[platz, t, d], …]}   alles Neuere als nr; wartet bis 15 s, wenn es nichts gibt
#   GET  info                          -> {ok, offen, max, port}            port = Spiele-Port (dort braucht es im WLAN keine Anmeldung)
# Wege, Grössen und Prüfungen wie 639zzra. Den QR-Code zeichnet das Spiel selbst (Adresse + #raum-CODE, beim Monitor als Wirt #raum-CODE-m, nie ein Token).
# Fäden: je Platz wartet nur die neuste Anfrage, zusammen höchstens SL_GRENZEN["warter"] – sonst kommt die Antwort sofort.
# ----------------------------------------------------------------------------
SPURLOS_PY = r'''import hmac
SL_ABC = "ACDEFHJKMNPQRTUVWXY3479"
SL_GRENZEN = {"raeume": 6, "plaetze": 7, "platz_weg": 60.0, "frist": 6 * 3600, "idle_weg": 600.0, "posts": (40, 2.0), "neu_ip": (12, 600.0), "falsch_ip": (15, 300.0),
              "warten": 15.0, "warter": 30, "gross": 8192}
SL = {"raeume": {}, "cond": threading.Condition(), "ip": {}, "warter": 0}
SL_POST, SL_GET, SL_THEMEN = ("neu", "beitreten", "senden"), ("info", "holen"), ("bild", "bef", "mark")
SL_POST_MAX = 12 * 1024
PERM_GET["games"] = tuple(PERM_GET.get("games", ())) + ("/spurlosfern/",)
PERM_POST["games"] = set(PERM_POST.get("games", ())) | {"/spurlosfern/" + o for o in SL_POST}


def _sl_hash(t):
    return hashlib.sha256(str(t).encode()).hexdigest()


def _sl_ip_ok(ip, art, now, zaehlen=True):
    n, s = SL_GRENZEN[art]
    L = SL["ip"].setdefault(art + "|" + str(ip), [])
    L[:] = [x for x in L if now - x < s]
    if len(L) >= n:
        return False
    if zaehlen:
        L.append(now)
    if len(SL["ip"]) > 2000:
        SL["ip"] = {k: v for k, v in SL["ip"].items() if v and now - v[-1] < 900}
    return True


def _sl_raum_frei(now):
    for k in [k for k, R in SL["raeume"].items() if now - R["t"] > SL_GRENZEN["frist"]]:
        SL["raeume"].pop(k)
    if len(SL["raeume"]) < SL_GRENZEN["raeume"]:
        return True
    alt = min(SL["raeume"], key=lambda k: SL["raeume"][k]["t"])
    if now - SL["raeume"][alt]["t"] < SL_GRENZEN["idle_weg"]:
        return False
    SL["raeume"].pop(alt)
    return True


def _sl_platz(now, token):
    return {"h": _sl_hash(token), "t": now, "post": {}, "tempo": [], "holt": 0}


def _sl_wer(R, token):
    h = _sl_hash(token) if token else ""
    for p, P in R["plaetze"].items():
        if h and hmac.compare_digest(P["h"], h):
            return p
    return None


def _sl_neues(R, ich, nr):
    m = []
    for p, P in R["plaetze"].items():
        if p == ich:
            continue
        for t, (n, d) in P["post"].items():
            if n > nr and ((ich == "a") == (t == "bef")) and not (t == "mark" and ich == R.get("agent")):
                # «bef» nur an a; «bild» und «mark» nur an die anderen, die Markierungen der Jäger nie an den Agenten
                m.append((n, p, t, d))
    m.sort(key=lambda x: x[0])
    return [[p, t, d] for _n, p, t, d in m]


def sl_api(op, methode, args, d, ip="?", warten=True):
    now = time.time()
    args = args or {}
    d = d if isinstance(d, dict) else {}
    if op not in SL_POST + SL_GET or (methode == "POST") != (op in SL_POST):
        return 404, {"ok": False, "fehler": "unbekannt"}
    src = d if methode == "POST" else args
    code = re.sub(r"[^A-Z0-9]", "", str(src.get("code") or "").upper())[:8]
    token = str(src.get("token") or "")[:64]
    with SL["cond"]:
        if op == "info":
            return 200, {"ok": True, "offen": len(SL["raeume"]), "max": SL_GRENZEN["raeume"], "port": int(GAMESRV.get("port") or 0)}
        if op == "neu":
            if not _sl_ip_ok(ip, "neu_ip", now):
                return 429, {"ok": False, "fehler": "zu_oft"}
            if not _sl_raum_frei(now):
                return 429, {"ok": False, "fehler": "voll"}
            while True:
                code = "".join(secrets.choice(SL_ABC) for _ in range(4))
                if code not in SL["raeume"]:
                    break
            tok = secrets.token_urlsafe(18)
            SL["raeume"][code] = {"t": now, "nr": 0, "folge": 0, "plaetze": {"a": _sl_platz(now, tok)}}
            return 200, {"ok": True, "code": code, "token": tok}
        if not _sl_ip_ok(ip, "falsch_ip", now, zaehlen=False):            # Codes raten: nach zu vielen falschen wartet diese Adresse
            return 429, {"ok": False, "fehler": "zu_oft"}
        R = SL["raeume"].get(code)
        if R is None:
            _sl_ip_ok(ip, "falsch_ip", now)
            return 404, {"ok": False, "fehler": "weg"}
        ich = _sl_wer(R, token)
        if op == "beitreten" and not token:
            if len(R["plaetze"]) >= SL_GRENZEN["plaetze"]:                 # ein verlassener Platz (nie der des Wirts) wird frei
                alt = min((p for p in R["plaetze"] if p != "a"), key=lambda p: R["plaetze"][p]["t"])
                if now - R["plaetze"][alt]["t"] < SL_GRENZEN["platz_weg"]:
                    return 409, {"ok": False, "fehler": "besetzt"}
                R["plaetze"].pop(alt)
            tok = secrets.token_urlsafe(18)
            R["folge"] += 1
            R["plaetze"]["g%d" % R["folge"]] = _sl_platz(now, tok)
            R["t"] = now
            return 200, {"ok": True, "token": tok}
        if ich is None:
            _sl_ip_ok(ip, "falsch_ip", now)
            return 403, {"ok": False, "fehler": "token"}
        P = R["plaetze"][ich]
        R["t"] = P["t"] = now
        if op == "beitreten":
            return 200, {"ok": True, "token": token}
        if op == "senden":
            n, s = SL_GRENZEN["posts"]
            L = P["tempo"]
            L[:] = [x for x in L if now - x < s]
            if len(L) >= n:
                return 429, {"ok": False, "fehler": "zu_oft"}
            L.append(now)
            t = d.get("t")
            if t not in SL_THEMEN or (ich == "a") != (t == "bild") or not isinstance(d.get("d"), dict):
                return 400, {"ok": False, "fehler": "daten"}
            if len(json.dumps(d["d"])) > SL_GRENZEN["gross"]:
                return 413, {"ok": False, "fehler": "gross"}
            if t == "bild":                                                # der Monitor als Wirt nennt den Platz des Agenten
                p = d["d"].get("agp")
                R["agent"] = p if isinstance(p, str) and p in R["plaetze"] and p != "a" else None
            R["nr"] += 1
            P["post"][t] = (R["nr"], d["d"])
            SL["cond"].notify_all()
            return 200, {"ok": True}
        try:                                                               # holen
            nr = max(0, int(args.get("nr", 0)))
        except (TypeError, ValueError):
            nr = 0
        P["holt"] = meine = P["holt"] + 1                                  # je Platz wartet nur die neuste Anfrage
        SL["cond"].notify_all()
        m = _sl_neues(R, ich, nr)
        if warten and not m and SL["warter"] < SL_GRENZEN["warter"]:
            ende = now + SL_GRENZEN["warten"]
            SL["warter"] += 1
            try:
                while not m and time.time() < ende and SL["raeume"].get(code) is R and R["plaetze"].get(ich) is P and P["holt"] == meine:
                    SL["cond"].wait(min(1.0, max(.01, ende - time.time())))
                    m = _sl_neues(R, ich, nr)
            finally:
                SL["warter"] -= 1
        if SL["raeume"].get(code) is not R or R["plaetze"].get(ich) is not P:
            return 404, {"ok": False, "fehler": "weg"}
        return 200, {"ok": True, "nr": R["nr"], "m": m}


# ---- Spiele-Port (eigene Herkunft, eigenes WLAN): /spurlosfern/<op> (340: GAMESRV_API) -----------------------------------------------
def sl_spieleport(h, method, path):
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
        if not 0 <= n <= SL_POST_MAX:
            h.close_connection = True
            return _sf_antwort(h, 413, {"ok": False, "fehler": "gross"}, hdr)
        try:
            d = json.loads(h.rfile.read(n) or b"{}")
        except ValueError:  # quiet: kein JSON vom Handy, wird unten als leere Anfrage abgewiesen
            pass
    else:
        args = {k: v[0] for k, v in parse_qs(urlsplit(h.path).query).items()}
    try:
        st, out = sl_api(path[len("/spurlosfern/"):], method, args, d, h.client_address[0])
    except Exception as e:                                           # nie eine abgebrochene Verbindung für das Handy
        log_event("web", f"Spurlos (mehrere Handys): {e.__class__.__name__}")
        st, out = 500, {"ok": False, "fehler": "fehler"}
    return _sf_antwort(h, st, out, hdr)


GAMESRV_API["/spurlosfern/"] = sl_spieleport


# ---- Hauptadresse: angemeldet (Recht «games»), Gäste von «Spiele freigeben», /spiele (eigenes WLAN) -----------------------------------
def _639zzrb_routes(app, reply, body):                    # + 639zzrb
    from flask import Response, request

    def antwort(o, st):
        return Response(json.dumps(o), st, mimetype="application/json", headers={"Cache-Control": "no-store"})

    def run(op):
        if request.method == "POST" and not 0 <= (request.content_length if request.content_length is not None else -1) <= SL_POST_MAX:
            return antwort({"ok": False, "fehler": "gross"}, 413)    # zuerst die Grösse: Grosses (oder ohne Länge) wird nicht gelesen
        d = request.get_json(force=True, silent=True) if request.method == "POST" else {}
        st, out = sl_api(op, request.method, request.args.to_dict(), d, sf_ip(request.remote_addr, request.headers.get("X-Forwarded-For", "")))
        return antwort(out, st)

    @app.route("/spurlosfern/<op>", methods=["GET", "POST"])
    def spurlosfern_login(op):                    # Anmeldung + Recht «games» (auth / role_guard, 550)
        return run(op)

    @app.route("/p/<key>/spurlosfern/<op>", methods=["GET", "POST"])
    def spurlosfern_gast(key, op):                # Gäste: nur solange «Spiele freigeben» an ist, mit dem Raum-Schlüssel
        if not (party_on() and hmac.compare_digest(str(PARTY.get("key") or "").encode(), key.encode())):
            return antwort({"ok": False, "fehler": "zu"}, 404)
        return run(op)

    @app.route("/spiele/spurlosfern/<op>", methods=["GET", "POST"])
    def spurlosfern_spiele(op):                   # wie /spiele: nur aus dem eigenen WLAN
        if not lan_guest_ip(request.remote_addr, request.headers.get("X-Forwarded-For", "") or request.headers.get("Forwarded", "")):
            return antwort({"ok": False, "fehler": "zu"}, 404)
        return run(op)


ROUTE_HOOKS.append(_639zzrb_routes)


# ---- Selbsttest ----------------------------------------------------------------------------------------------------
def sl_selftest():
    alt = (SL["raeume"], SL["ip"])
    SL["raeume"], SL["ip"] = {}, {}
    P = lambda op, d, ip="t": sl_api(op, "POST", {}, d, ip)
    G = lambda c, t, nr=0, w=False: sl_api("holen", "GET", {"code": c, "token": t, "nr": str(nr)}, None, "t", warten=w)
    try:
        st, x = P("neu", {}); assert st == 200 and len(x["code"]) == 4
        c, a = x["code"], x["token"]
        g = [P("beitreten", {"code": c.lower()})[1]["token"] for _ in range(SL_GRENZEN["plaetze"] - 1)]
        assert len(set(g + [a])) == SL_GRENZEN["plaetze"] and P("beitreten", {"code": c})[1]["fehler"] == "besetzt"
        assert P("beitreten", {"code": c, "token": g[0]})[0] == 200
        assert P("senden", {"code": c, "token": a, "t": "bild", "d": {"n": 1}})[0] == 200
        assert P("senden", {"code": c, "token": g[0], "t": "bild", "d": {"n": 9}})[0] == 400 and P("senden", {"code": c, "token": a, "t": "bef", "d": {}})[0] == 400
        assert P("senden", {"code": c, "token": g[0], "t": "mark", "d": {"m": [3]}})[0] == 200 and P("senden", {"code": c, "token": g[1], "t": "bef", "d": {"b": 1}})[0] == 200
        assert G(c, a)[1]["m"] == [["g2", "bef", {"b": 1}]]                # das Gerät des Agenten bekommt die Markierungen nie
        z = G(c, g[2])[1]; assert z["m"] == [["a", "bild", {"n": 1}], ["g1", "mark", {"m": [3]}]] and G(c, g[2], z["nr"])[1]["m"] == []
        t0 = time.time(); threading.Timer(.2, lambda: P("senden", {"code": c, "token": a, "t": "bild", "d": {"n": 2}})).start()
        y = G(c, g[2], z["nr"], True)[1]; assert y["m"] == [["a", "bild", {"n": 2}]] and .1 < time.time() - t0 < 3
        assert P("senden", {"code": c, "token": a, "t": "bild", "d": {"n": 3, "agp": "g3"}})[0] == 200 and [m[1] for m in G(c, g[2])[1]["m"]] == ["bild"]
        assert [m[1] for m in G(c, g[3])[1]["m"]] == ["mark", "bild"]       # Agent am eigenen Handy (Platz g3): keine Markierungen, die Jäger schon
        assert P("senden", {"code": c, "token": a, "t": "bild", "d": {"agp": ["g3"]}})[0] == 200 and len(G(c, g[2])[1]["m"]) == 2
        assert G(c, "falsch")[0] == 403 and G("AAAA", a)[0] == 404
        assert P("senden", {"code": c, "token": a, "t": "bild", "d": {"x": "y" * 9000}})[0] == 413 and sl_api("neu", "GET", {}, {}, "t")[0] == 404
        SL["raeume"][c]["plaetze"]["g1"]["t"] -= 100
        assert P("beitreten", {"code": c})[0] == 200 and G(c, g[0])[0] == 403 and G(c, a)[0] == 200      # ein verlassener Platz wird frei, nie der des Wirts
        for _ in range(20):
            G("ZZZZ", "x")
        assert P("beitreten", {"code": c, "token": g[1]})[0] == 429 and a not in json.dumps([p["h"] for p in SL["raeume"][c]["plaetze"].values()])
    finally:
        SL["raeume"], SL["ip"] = alt
    assert "/spurlosfern/senden" in PERM_POST["games"] and role_allows("kid", "/spurlosfern/holen", "GET", {}) and role_allows("kid", "/spurlosfern/senden", "POST", {})
    assert not role_allows("custom", "/spurlosfern/senden", "POST", {}, set()) and GAMESRV_API.get("/spurlosfern/") is sl_spieleport
    return "Spurlos on up to 4 phones and a monitor: room, seats, topics checked by the Pi, long polling, limits, rights «games»"


SELFTEST_EXTRA.append(("Spurlos on several phones: relay (639zzrb)", sl_selftest))
'''
if SPURLOS_PY and "_sf_antwort" in globals():               # (braucht die Antwort- und Adress-Helfer von 639zzr)
    import linecache as _sllc
    _sllc.cache["639zzrb_spurlos_fern.py"] = (len(SPURLOS_PY), None, SPURLOS_PY.splitlines(True), "639zzrb_spurlos_fern.py")
    exec(compile(SPURLOS_PY, "639zzrb_spurlos_fern.py", "exec"), globals())
