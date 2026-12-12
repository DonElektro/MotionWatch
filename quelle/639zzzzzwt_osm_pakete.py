#@ MoveEye – Teil 639zzzzzwt: Offline-Pakete aus OpenStreetMap auf der Karte (/karte, Schweiz + Liechtenstein) – «💧 Trinkwasser» (Trinkwasser / kein Trinkwasser / unklar) und «🏕 Draussen» (Übernachten, Rast, Versorgung, Sicherheit, Unterwegs): eine Lade- und Ebenen-Logik für alle Pakete, Gruppen schaltbar, Cluster bei kleinem Zoom, Antippen = Info, «Nächstes Trinkwasser» / «Nächste Übernachtung» mit Distanz, Richtung und Linie; Paket als Release-Asset (Grösse + sha256). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: karte, programm
#@ Einstieg: _639zzzzzwt_routes() (ROUTE_HOOKS: /karte/osm/<pk>/<key>/<path:fp>, /api/karte/osm (POST), /api/karte/osm/<pk>/naechstes), op_dir(),
#@    op_dl_dir(), op_groups()
#@ Überschreibt: kq_page (639zzzzzw)
#@ Startet: –
#@ Tests: werkzeuge/trinkwasser_test.py, osm_pakete_selftest
#@ Entscheide: OSM-Pakete, Quelle nur OpenStreetMap, Laden nur der Administrator (Besitzer, Fragebogen 29.11.2026)
# ----------------------------------------------------------------------------
# Auftrag des Besitzers (Fragebogen 29.11.2026 01:51, erweitert 01:53 «gleich umsetzen»):
#   * Quelle NUR OpenStreetMap (ODbL, «© OpenStreetMap-Mitwirkende» auf der Karte und in LIZENZEN.txt). Ein Bau-Werkzeug für
#     alle Pakete: werkzeuge/osm_pakete/paket.py (Geofabrik-Auszug Schweiz + Liechtenstein, osmium tags-filter), Workflow
#     «OSM-Pakete». Je Paket eine ZIP <paket>-ch-N.zip am Release OP_TAGS[paket], Pins in OP_FILES (`paket.py --eintragen`),
#     size 0 = noch nicht freigegeben («kommt mit einem Update»). Laden nur der Admin wie Wildcamp (639zzzzzw): Platz,
#     Fortsetzen, Prüfsumme vor dem Auspacken, der neue Ordner erst am Schluss umbenannt. Auf dem Host darf «osm-dl» zu GitHub.
#   * Karte: je Paket ein Feld unter der Karte – «Zeigen», Schalter je Gruppe (eine Datei je Gruppe, der Browser lädt nur die
#     eingeschalteten), Cluster bis Zoom 12, eigene Symbole, Antippen = Info (Name, Saisonal, Zugang, Bemerkung, Höhe, …),
#     Knopf «Nächstes …» vom angetippten Punkt, sonst vom Standort von MoveEye, sonst von der Kartenmitte; «📱» vom Handy.
#     Datenstand des Pakets und der Hinweis «Angaben aus OpenStreetMap, ohne Gewähr – im Zweifel abkochen».
#   * Nur in der Welt «Schweiz» (nicht im Bergtal). Texte in 5 Sprachen; das Fenster (Tk) hat keine Offline-Karte – dort nichts.
#     Der Live-Reiter bleibt unverändert.
# Selbsttest osm_pakete_selftest; Test werkzeuge/trinkwasser_test.py (Bau aus einem kleinen Test-Auszug, Klassen, Laden,
# Nächstes, Seite im Browser 390 px + PC).
# ----------------------------------------------------------------------------
# Die Pins bleiben in der (signierten) Hauptdatei; der Programmtext steht in EINEM Literal (Zusatz-ZIP, wie 639zzzzzw).
OP_TAGS = {"trinkwasser": "trinkwasser-1", "draussen": "draussen-1"}
OP_BASE = {"url": "https://github.com/DonElektro/MotionWatch/releases/download/"}   # + <tag>/<name>; Tests: lokaler Server
# Werte aus werkzeuge/osm_pakete/paket.py (pins_osm.txt des Workflows «OSM-Pakete»); size 0 = noch nicht freigegeben
OP_FILES = {
    "trinkwasser": {"name": "trinkwasser-ch-1.zip", "size": 464330, "sha256": "b8cc0dfd0e0cd4064fd054ae2d338a92385ed9aea737a669937bc34aeda2ef44", "unpacked": 3642806, "datum": "2026-11-27"},
    "draussen": {"name": "draussen-ch-1.zip", "size": 2241513, "sha256": "c5bc53b363b2c0ec3845e446c63e6e5d77f52fc89b288d96bbb42156a4c76ded", "unpacked": 14871707, "datum": "2026-11-27"},
}
OP_PY = r'''OP_FORMAT = 1
OP_MAX = 40 * 1000 * 1000                                  # hard limit of a package (also unpacked)
OP_FREE_MIN = 200 * 1000 * 1000                            # so much stays free after the install
OP_HOST_MAX = 40 * 1000 * 1000                             # on the host: zip + unpacked + .gz copies
# the packages: icon, title, groups (key, English label, colour - Okabe-Ito), the «nearest» buttons (id, label, groups), hint
OP_DEF = {
    "trinkwasser": {"icon": "💧", "title": "Drinking water", "sub": "Fountains, drinking water taps and springs",
                    "gruppen": [["j", "Drinking water", "#0072B2"], ["n", "No drinking water", "#D55E00"], ["u", "Unclear", "#7f8790"]],
                    "near": [["water", "Nearest drinking water", ["j"]]],
                    "hint": "Data from OpenStreetMap, without guarantee – if in doubt, boil the water."},
    "draussen": {"icon": "🏕", "title": "Outdoors", "sub": "Huts, rest places, supplies, safety and sights",
                 "gruppen": [["schlafen", "Overnight", "#CC79A7"], ["rast", "Rest", "#E69F00"], ["versorgung", "Supplies", "#009E73"],
                             ["sicherheit", "Safety", "#D55E00"], ["unterwegs", "On the way", "#56B4E9"]],
                 "near": [["sleep", "Nearest place to sleep", ["schlafen"]]],
                 "hint": "Data from OpenStreetMap, without guarantee."},
}
OP_PKS = tuple(OP_DEF)
# kind -> (symbol, English label); trinkwasser: j / n / u are the classes, t the kind of the place
OP_KIND = {"j": ("💧", "Drinking water"), "n": ("⚠", "No drinking water"), "u": ("❔", "Unclear – no information in OpenStreetMap"),
           "dw": ("💧", "Drinking water point"), "df": ("💧", "Drinking fountain"), "tap": ("🚰", "Water tap"), "fountain": ("⛲", "Fountain"),
           "well": ("🪣", "Well"), "spring": ("🌊", "Spring"),
           "hut": ("🏠", "Mountain hut"), "whut": ("🏚", "Unstaffed hut"), "biwak": ("🛌", "Bivouac"), "shelter": ("🛖", "Shelter"),
           "camp": ("⛺", "Campsite"), "caravan": ("🚐", "Caravan site"), "fire": ("🔥", "Fire pit"), "picnic": ("🧺", "Picnic place"),
           "wc": ("🚻", "Toilets"), "bench": ("🪑", "Bench with a view"), "farm": ("🐄", "Farm shop"), "vend": ("🥛", "Vending machine (milk, eggs, cheese)"),
           "rest": ("🍽", "Mountain restaurant"), "shop": ("🛒", "Village shop"), "pharm": ("💊", "Pharmacy"), "station": ("🚉", "Station"),
           "bus": ("🚏", "Bus stop"), "aed": ("❤", "Defibrillator"), "heli": ("🚁", "Rescue helipad"), "range": ("🎯", "Shooting range"),
           "view": ("🔭", "Viewpoint"), "pass": ("⛰", "Mountain pass"), "peak": ("🏔", "Peak"), "cave": ("🕳", "Cave entrance")}
OP_STATIC = re.compile(r"punkte/[a-z]{1,12}\.json|LIZENZEN\.txt")
OP_DIR8 = {"en": "N NE E SE S SW W NW", "de": "N NO O SO S SW W NW", "fr": "N NE E SE S SO O NO", "it": "N NE E SE S SO O NO", "rm": "N NO O SO S SV V NV"}
OP_DL = {pk: {"running": False, "got": 0, "total": 0, "msg": "", "stop": False, "done": False, "phase": ""} for pk in OP_PKS}
OP_RT = {"lock": threading.Lock(), "ok": {}, "ok_t": {}, "meta": {}, "pts": {}}


def op_dir(pk):
    return os.path.join(DATA_DIR, "osm", pk)


def op_dl_dir():
    return os.path.join(DATA_DIR, "osm_dl")


def op_groups(pk):
    return [g[0] for g in OP_DEF[pk]["gruppen"]]


def op_need(pk):
    return [pk + ".json", "LIZENZEN.txt"] + ["punkte/%s.json" % g for g in op_groups(pk)]


def op_pinned(pk):
    f, tag = OP_FILES.get(pk) or {}, OP_TAGS.get(pk, "")
    return bool(isinstance(f.get("size"), int) and 0 < f["size"] <= OP_MAX and re.fullmatch(r"[0-9a-f]{64}", str(f.get("sha256") or ""))
                and isinstance(f.get("unpacked"), int) and 0 < f["unpacked"] <= OP_MAX
                and re.fullmatch(pk + r"-\d{1,3}", tag) and f.get("name") == "%s-ch-%s.zip" % (pk, tag.split("-")[1]))


def op_key(pk):
    return (OP_FILES[pk].get("sha256") or "0" * 12)[:12]


def op_on_host():
    H = globals().get("HOST")
    return bool(isinstance(H, dict) and H.get("on"))


def op_host_fit(pk):
    if not op_on_host():
        return True
    return OP_FILES[pk]["size"] + OP_FILES[pk]["unpacked"] * 1.3 <= OP_HOST_MAX


def op_reset(pk):
    with OP_RT["lock"]:
        OP_RT["ok_t"][pk] = 0.0
        OP_RT["meta"].pop(pk, None)
        for k in [k for k in OP_RT["pts"] if k[0] == pk]:
            del OP_RT["pts"][k]


def op_installed(pk):
    """the package of OP_FILES is unpacked (marker <pk>.ok with tag + sha256, every needed file there) - every 2 s"""
    now = time.time()
    if now - OP_RT["ok_t"].get(pk, 0.0) < 2.0:
        return OP_RT["ok"].get(pk, False)
    ok = False
    if op_pinned(pk):
        try:
            with open(os.path.join(op_dir(pk), pk + ".ok"), encoding="utf-8") as fh:
                m = json.load(fh)
            ok = (isinstance(m, dict) and m.get("tag") == OP_TAGS[pk] and m.get("sha256") == OP_FILES[pk]["sha256"]
                  and all(os.path.isfile(os.path.join(op_dir(pk), *p.split("/"))) for p in op_need(pk)))
        except (OSError, ValueError):
            ok = False
    if ok != OP_RT["ok"].get(pk):
        op_reset(pk)
    OP_RT["ok"][pk], OP_RT["ok_t"][pk] = ok, now
    return ok


def op_meta(pk):
    if not op_installed(pk):
        return None
    if pk not in OP_RT["meta"]:
        try:
            with open(os.path.join(op_dir(pk), pk + ".json"), encoding="utf-8") as fh:
                m = json.load(fh)
            OP_RT["meta"][pk] = {"tag": m["tag"], "datum": str(m.get("datum") or ""), "counts": m.get("counts", {}), "arten": m.get("arten", {})}
        except (OSError, ValueError, KeyError, TypeError):
            return None
    return OP_RT["meta"][pk]


# ---- the package: load, check, unpack, remove (only the administrator) ------------------------------------------------------------
def op_space_ok(pk):
    f = OP_FILES[pk]
    part = os.path.join(op_dl_dir(), f["name"] + ".part")
    have = os.path.getsize(part) if os.path.isfile(part) else 0
    return kq_free() - (f["size"] - have + f["unpacked"] * 1.3) >= OP_FREE_MIN


def op_download(pk, wait=False):
    if pk not in OP_DEF:
        return False, "unknown action"
    if not op_pinned(pk):
        return False, "comes with an update"
    if not op_host_fit(pk):
        return False, "too large for the host"
    D = OP_DL[pk]
    if D["running"] or op_installed(pk):
        return True, ""
    if not op_space_ok(pk):
        return False, "not enough free space on the memory card"
    F = OP_FILES[pk]
    D.update(running=True, got=0, total=F["size"], msg="", stop=False, done=False, phase="load")

    def work():
        import gzip as _gz
        dd, d_ = op_dl_dir(), op_dir(pk)
        zp = os.path.join(dd, F["name"])
        new = d_ + ".neu"
        try:
            os.makedirs(dd, exist_ok=True)
            bio_fetch(OP_BASE["url"] + OP_TAGS[pk] + "/" + F["name"], zp, F, D)   # 639zzd: resume, exact size + sha256
            D["phase"] = "unpack"
            shutil.rmtree(new, ignore_errors=True)
            os.makedirs(new)
            if _kq_unzip(zp, new, F["unpacked"]) != F["unpacked"]:
                raise ValueError("package has the wrong size")
            with open(os.path.join(new, pk + ".json"), encoding="utf-8") as fh:
                m = json.load(fh)
            if m.get("tag") != OP_TAGS[pk] or m.get("paket") != pk or int(m.get("format") or 0) != OP_FORMAT:
                raise ValueError("package does not fit this MoveEye")
            for p in op_need(pk):
                if not os.path.isfile(os.path.join(new, *p.split("/"))):
                    raise ValueError("package incomplete")
            for g in op_groups(pk):                          # the browser gets the points packed
                src = os.path.join(new, "punkte", g + ".json")
                with open(src, "rb") as fi, _gz.GzipFile(src + ".gz", "wb", 6, None, 0) as fo:
                    shutil.copyfileobj(fi, fo, 1 << 20)
            with open(os.path.join(new, pk + ".ok"), "w", encoding="utf-8") as fh:
                json.dump({"tag": OP_TAGS[pk], "sha256": F["sha256"]}, fh)
            shutil.rmtree(d_, ignore_errors=True)
            os.makedirs(os.path.dirname(d_), exist_ok=True)
            os.replace(new, d_)
            os.remove(zp)
            D["done"] = True
            op_reset(pk)
            log_event("sys", f"OSM package installed ({OP_TAGS[pk]}, {round(F['size'] / 1e6, 1)} MB)")
        except InterruptedError:
            D["msg"] = "cancelled"
        except Exception as e:
            D["msg"] = str(getattr(e, "reason", "") or e)[:160] or e.__class__.__name__
            log_event("sys", f"OSM package not installed ({pk}): {D['msg']}")
            shutil.rmtree(new, ignore_errors=True)
            if "checksum" in D["msg"] or "large" in D["msg"]:
                for p in (zp, zp + ".part"):
                    try:
                        os.remove(p)
                    except OSError:
                        pass
        finally:
            D.update(running=False, phase="")
            OP_RT["ok_t"][pk] = 0.0
    if wait:
        work()
        return (not D["msg"]), D["msg"]
    threading.Thread(target=work, daemon=True, name="osm-dl").start()
    return True, ""


def op_delete(pk):
    if pk not in OP_DEF:
        return False, "unknown action"
    if OP_DL[pk]["running"]:
        return False, "busy right now - try again in a moment"
    shutil.rmtree(op_dir(pk), ignore_errors=True)
    part = os.path.join(op_dl_dir(), OP_FILES[pk]["name"])
    for p in (part, part + ".part"):
        try:
            os.remove(p)
        except OSError:
            pass
    op_reset(pk)
    log_event("sys", "OSM package deleted (%s)" % pk)
    return True, ""


if "HOST_DL_THREADS" in globals():                        # 639zzzzw: on the host this thread may reach GitHub (fixed checksum)
    HOST_DL_THREADS = tuple(HOST_DL_THREADS) + ("osm-dl",)


# ---- distance, direction, nearest -------------------------------------------------------------------------------------------------
def op_dist(a, b, c, d):
    """haversine in metres between (a lat, b lon) and (c lat, d lon) - the same formula as paket.py"""
    p1, p2 = math.radians(a), math.radians(c)
    h = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(d - b) / 2) ** 2
    return 2 * 6371000.0 * math.asin(min(1.0, math.sqrt(h)))


def op_bearing(a, b, c, d):
    """initial direction from (a, b) to (c, d) in degrees, 0 = north, 90 = east"""
    p1, p2, dl = math.radians(a), math.radians(c), math.radians(d - b)
    y = math.sin(dl) * math.cos(p2)
    x = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
    return (math.degrees(math.atan2(y, x)) + 360.0) % 360.0


def op_dir8(deg, lang):
    return OP_DIR8.get(norm_lang(lang), OP_DIR8["en"]).split()[int(((deg % 360) + 22.5) // 45) % 8]


def op_points(pk, g):
    """[(lat, lon, properties)] of one group (read once, kept)"""
    k = (pk, g)
    if k not in OP_RT["pts"]:
        with OP_RT["lock"]:
            if k not in OP_RT["pts"]:
                with open(os.path.join(op_dir(pk), "punkte", g + ".json"), encoding="utf-8") as fh:
                    F = json.load(fh).get("features", [])
                OP_RT["pts"][k] = [(float(f["geometry"]["coordinates"][1]), float(f["geometry"]["coordinates"][0]), f.get("properties") or {})
                                   for f in F if (f.get("geometry") or {}).get("type") == "Point"]
    return OP_RT["pts"][k]


def op_naechstes(pk, nid, lat, lon, lang=None):
    """the nearest point of the groups of the button nid: {found, lat, lon, m, deg, dir, p, kind}"""
    L = norm_lang(lang)
    nb = next((n for n in OP_DEF.get(pk, {}).get("near", []) if n[0] == nid), None)
    if not nb:
        return {"ok": False, "error": "unknown action"}
    if not op_installed(pk):
        return {"ok": False, "error": tr("The package is not installed.", L)}
    best = None
    cl = math.cos(math.radians(lat))
    for g in nb[2]:
        for la, lo, pr in op_points(pk, g):
            q = (la - lat) ** 2 + ((lo - lon) * cl) ** 2       # fast pre-order (equirectangular), exact distance below
            if best is None or q < best[0]:
                best = (q, la, lo, pr)
    if not best:
        return {"ok": True, "found": False, "text": tr("Nothing found.", L)}
    _q, la, lo, pr = best
    m = op_dist(lat, lon, la, lo)
    deg = op_bearing(lat, lon, la, lo)
    kk = pr.get("t") if pk == "trinkwasser" else pr.get("k")
    return {"ok": True, "found": True, "lat": la, "lon": lo, "m": round(m, 1), "deg": round(deg), "dir": op_dir8(deg, L), "p": pr,
            "kind": tr(OP_KIND.get(kk, ("", ""))[1], L) if kk in OP_KIND else ""}


def op_state():
    out = {}
    for pk in OP_PKS:
        on = op_installed(pk)
        F = OP_FILES[pk]
        out[pk] = {"on": on, "pinned": op_pinned(pk), "tag": OP_TAGS[pk], "size": F["size"], "unpacked": F["unpacked"], "datum": F.get("datum", ""),
                   "space_ok": True if on else (op_pinned(pk) and op_space_ok(pk)), "host": op_on_host(), "fit": op_host_fit(pk), "key": op_key(pk),
                   "meta": op_meta(pk) if on else None, "dl": {k: OP_DL[pk][k] for k in ("running", "got", "total", "msg", "done", "phase")}}
    return out


# ---- web ------------------------------------------------------------------------------------------------------------------------------
def _639zzzzzwt_routes(app, reply, body):                 # + 639zzzzzwt: /karte/osm/<pk>/<key>/…, /api/karte/osm…
    from flask import Response, request

    def nope(code=404):
        return Response(b"", status=code, mimetype="text/plain")

    @app.route("/karte/osm/<pk>/<key>/<path:fp>")
    def op_file_(pk, key, fp):
        if pk not in OP_DEF or key != op_key(pk) or not op_installed(pk) or not OP_STATIC.fullmatch(fp):
            return nope()
        if fp.startswith("punkte/") and fp[7:-5] not in op_groups(pk):
            return nope()
        p_ = os.path.join(op_dir(pk), *fp.split("/"))
        mt = "text/plain; charset=utf-8" if fp.endswith(".txt") else "application/json"
        h_ = {"Cache-Control": "public, max-age=2592000, immutable"}
        src = p_
        if os.path.isfile(p_ + ".gz") and "gzip" in (request.headers.get("Accept-Encoding") or "").lower():
            src = p_ + ".gz"; h_["Content-Encoding"] = "gzip"; h_["Vary"] = "Accept-Encoding"
        if not os.path.isfile(src):
            return nope()
        with open(src, "rb") as fh:
            return Response(fh.read(), mimetype=mt, headers=h_)

    @app.route("/api/karte/osm", methods=["GET", "POST"])
    def op_api_():
        if request.method == "GET":
            return reply({"ok": True, "pakete": op_state(), "admin": kq_role() == "admin"})
        d = body()
        lang = norm_lang(d.get("lang") or request.args.get("lang") or CFG.get("lang"))
        if kq_role() != "admin":
            return reply({"ok": False, "error": tr("not allowed for your user", lang)}, 403)
        pk, a = str(d.get("pk") or ""), str(d.get("action") or "")
        if pk not in OP_DEF:
            ok, err = False, "unknown action"
        elif a == "install":
            ok, err = op_download(pk)
        elif a == "cancel":
            OP_DL[pk]["stop"] = bool(OP_DL[pk]["running"]); ok, err = True, ""
        elif a == "delete":
            ok, err = op_delete(pk)
        else:
            ok, err = False, "unknown action"
        return reply({"ok": ok, "error": tr(err, lang) if err else "", "pakete": op_state(), "admin": True}, 200 if ok else 400)

    @app.route("/api/karte/osm/<pk>/naechstes")
    def op_near_(pk):
        try:
            la, lo = float(str(request.args.get("lat"))[:30]), float(str(request.args.get("lon"))[:30])
            if not (math.isfinite(la) and math.isfinite(lo) and -90 <= la <= 90 and -180 <= lo <= 180):
                raise ValueError
        except (TypeError, ValueError):
            return reply({"ok": False, "error": "lat / lon"}, 400)
        if pk not in OP_DEF:
            return reply({"ok": False, "error": "unknown action"}, 404)
        try:
            r = op_naechstes(pk, str(request.args.get("f") or "")[:20], la, lo, request.args.get("lang") or CFG.get("lang"))
        except (OSError, ValueError, KeyError, TypeError) as e:
            return reply({"ok": False, "error": str(e)[:80]}, 500)
        return reply(r, 200 if r.get("ok") else 400)


ROUTE_HOOKS.append(_639zzzzzwt_routes)                    # Phase 2 (P8a): the web routes of this part, in part order (550)


# ---- texts (English key: Deutsch, français, italiano, rumantsch) -------------------------------------------------------------------
_HX_OP = {
    "Drinking water": ("Trinkwasser", "Eau potable", "Acqua potabile", "Aua da baiver"),
    "No drinking water": ("Kein Trinkwasser", "Pas d’eau potable", "Acqua non potabile", "Betg aua da baiver"),
    "Unclear": ("Unklar", "Incertain", "Incerto", "Betg cler"),
    "Unclear – no information in OpenStreetMap": ("Unklar – keine Angabe in OpenStreetMap", "Incertain – aucune indication dans OpenStreetMap",
                                                  "Incerto – nessuna indicazione in OpenStreetMap", "Betg cler – nagina indicaziun en OpenStreetMap"),
    "Fountains, drinking water taps and springs": ("Brunnen, Trinkwasserstellen und Quellen", "Fontaines, points d’eau potable et sources",
                                                   "Fontane, punti d’acqua potabile e sorgenti", "Bigls, puncts d’aua da baiver e funtaunas"),   # rm: unsicher
    "Outdoors": ("Draussen", "Plein air", "All’aperto", "Ordadora"),
    "Huts, rest places, supplies, safety and sights": ("Hütten, Rastplätze, Versorgung, Sicherheit und Ziele unterwegs",
                                                       "Cabanes, aires de repos, ravitaillement, sécurité et buts en route",
                                                       "Capanne, aree di sosta, rifornimento, sicurezza e mete in cammino",
                                                       "Chamonnas, plazzas da pausa, provediment, segirezza e finamiras sin via"),   # rm: unsicher
    "Overnight": ("Übernachten", "Nuitée", "Pernottare", "Pernottar"),
    "Rest": ("Rast", "Pause", "Sosta", "Pausa"),
    "Supplies": ("Versorgung", "Ravitaillement", "Rifornimento", "Provediment"),
    "Safety": ("Sicherheit", "Sécurité", "Sicurezza", "Segirezza"),
    "On the way": ("Unterwegs", "En route", "In cammino", "Sin via"),
    "Nearest drinking water": ("Nächstes Trinkwasser", "Eau potable la plus proche", "Acqua potabile più vicina", "Proxima aua da baiver"),
    "Nearest place to sleep": ("Nächste Übernachtung", "Hébergement le plus proche", "Pernottamento più vicino", "Proxim pernottament"),
    "from my phone": ("ab meinem Handy", "depuis mon téléphone", "dal mio telefono", "da mes telefonin"),
    "from the tapped point": ("ab dem angetippten Punkt", "depuis le point touché", "dal punto toccato", "dal punct tutgà"),
    "from the location of MoveEye": ("ab dem Standort von MoveEye", "depuis l’emplacement de MoveEye", "dalla posizione di MoveEye", "dal lieu da MoveEye"),
    "from the centre of the map": ("ab der Kartenmitte", "depuis le centre de la carte", "dal centro della mappa", "dal center da la charta"),
    "direction": ("Richtung", "direction", "direzione", "direcziun"),
    "Nothing found.": ("Nichts gefunden.", "Rien trouvé.", "Nulla trovato.", "Chattà nagut."),
    "The phone does not give its location.": ("Das Handy gibt seinen Standort nicht an.", "Le téléphone ne donne pas sa position.",
                                              "Il telefono non fornisce la sua posizione.", "Il telefonin na dat betg ses lieu."),
    "Data from OpenStreetMap, without guarantee – if in doubt, boil the water.": (
        "Angaben aus OpenStreetMap, ohne Gewähr – im Zweifel abkochen.", "Données d’OpenStreetMap, sans garantie – en cas de doute, faire bouillir l’eau.",
        "Dati da OpenStreetMap, senza garanzia – nel dubbio, far bollire l’acqua.", "Datas dad OpenStreetMap, senza garanzia – en cas da dubi, cuer l’aua."),
    "Data from OpenStreetMap, without guarantee.": ("Angaben aus OpenStreetMap, ohne Gewähr.", "Données d’OpenStreetMap, sans garantie.",
                                                    "Dati da OpenStreetMap, senza garanzia.", "Datas dad OpenStreetMap, senza garanzia."),
    "Data as of": ("Datenstand", "État des données", "Stato dei dati", "Stadi da las datas"),
    "© OpenStreetMap contributors (ODbL)": ("© OpenStreetMap-Mitwirkende (ODbL)", "© contributeurs d’OpenStreetMap (ODbL)",
                                            "© contributori di OpenStreetMap (ODbL)", "© contribuents d’OpenStreetMap (ODbL)"),
    "Show": ("Zeigen", "Afficher", "Mostra", "Mussar"),
    "Seasonal": ("Saisonal", "Saisonnier", "Stagionale", "Sesunal"),
    "Access": ("Zugang", "Accès", "Accesso", "Access"),
    "Note": ("Bemerkung", "Remarque", "Osservazione", "Remartga"),
    "Altitude": ("Höhe", "Altitude", "Altitudine", "Autezza"),
    "Operator": ("Betreiber", "Exploitant", "Gestore", "Gestur"),
    "Staffed": ("Bewartet", "Gardiennée", "Custodita", "Cun guardian"),
    "Winter room": ("Winterraum", "Local d’hiver", "Locale invernale", "Local d’enviern"),
    "Type of shelter": ("Art des Unterstands", "Type d’abri", "Tipo di riparo", "Tip da refugi"),
    "Machine sells": ("Automat bietet", "Le distributeur propose", "Il distributore offre", "L’automat porscha"),
    "Shooting range – observe the firing times (notices of the municipality / army).": (
        "Schiessplatz – Schiesszeiten beachten (Schiessanzeigen der Gemeinde / Armee).",
        "Place de tir – respecter les heures de tir (avis de tir de la commune / de l’armée).",
        "Piazza di tiro – rispettare gli orari di tiro (avvisi di tiro del Comune / dell’esercito).",
        "Plazza da sajettar – resguardar las uras da tir (avis da tir da la vischnanca / da l’armada)."),   # rm: unsicher
    "yes": ("ja", "oui", "sì", "gea"),
    "no": ("nein", "non", "no", "na"),
    "The package is not installed.": ("Das Paket ist nicht installiert.", "Le paquet n’est pas installé.", "Il pacchetto non è installato.",
                                      "Il pachet n’è betg installà."),
    "Download": ("Herunterladen", "Télécharger", "Scarica", "Telechargiar"),
    "Load the package now? %s MB from GitHub (fixed checksum).": ("Paket jetzt laden? %s MB von GitHub (feste Prüfsumme).",
                                                                  "Charger le paquet maintenant ? %s Mo depuis GitHub (somme de contrôle fixe).",
                                                                  "Caricare il pacchetto adesso? %s MB da GitHub (somma di controllo fissa).",
                                                                  "Chargiar il pachet uss? %s MB da GitHub (summa da controlla fixa)."),
    "Remove the package?": ("Paket entfernen?", "Supprimer le paquet ?", "Rimuovere il pacchetto?", "Allontanar il pachet?"),
    "Package": ("Paket", "Paquet", "Pacchetto", "Pachet"),
    "Points from OpenStreetMap for Switzerland and Liechtenstein, about %s MB, afterwards without internet.": (
        "Punkte aus OpenStreetMap für die Schweiz und Liechtenstein, etwa %s MB, danach ohne Internet.",
        "Points d’OpenStreetMap pour la Suisse et le Liechtenstein, environ %s Mo, ensuite sans Internet.",
        "Punti da OpenStreetMap per la Svizzera e il Liechtenstein, circa %s MB, poi senza Internet.",
        "Puncts dad OpenStreetMap per la Svizra ed il Liechtenstein, var %s MB, lura senza internet."),
    "The layer needs the offline map of Switzerland.": ("Die Ebene braucht die Offline-Karte Schweiz.", "La couche nécessite la carte hors ligne de la Suisse.",
                                                        "Il livello richiede la mappa offline della Svizzera.", "La stresa dovra la charta offline da la Svizra."),
    "Drinking water point": ("Trinkwasserstelle", "Point d’eau potable", "Punto d’acqua potabile", "Punct d’aua da baiver"),
    "Drinking fountain": ("Trinkbrunnen", "Fontaine à boire", "Fontanella", "Bigl d’aua da baiver"),
    "Water tap": ("Wasserhahn", "Robinet", "Rubinetto", "Robinet"),
    "Fountain": ("Brunnen", "Fontaine", "Fontana", "Bigl"),
    "Well": ("Sodbrunnen", "Puits", "Pozzo", "Puz"),
    "Spring": ("Quelle", "Source", "Sorgente", "Funtauna"),
    "Mountain hut": ("Berghütte", "Cabane de montagne", "Capanna alpina", "Chamonna da muntogna"),
    "Unstaffed hut": ("Unbewartete Hütte", "Cabane non gardiennée", "Capanna non custodita", "Chamonna senza guardian"),
    "Bivouac": ("Biwak", "Bivouac", "Bivacco", "Bivac"),
    "Shelter": ("Unterstand", "Abri", "Riparo", "Refugi"),
    "Campsite": ("Campingplatz", "Camping", "Campeggio", "Plazza da campar"),
    "Caravan site": ("Wohnmobil-Stellplatz", "Aire de camping-cars", "Area camper", "Plazza per autos da campar"),
    "Fire pit": ("Feuerstelle", "Foyer", "Focolare", "Plazza da fieu"),
    "Picnic place": ("Picknickplatz", "Aire de pique-nique", "Area picnic", "Plazza da picnic"),
    "Toilets": ("Toilette", "Toilettes", "Servizi igienici", "Tualetta"),
    "Bench with a view": ("Bank mit Aussicht", "Banc avec vue", "Panchina panoramica", "Banc cun vista"),
    "Farm shop": ("Hofladen", "Vente à la ferme", "Vendita in fattoria", "Butia da bain puril"),
    "Vending machine (milk, eggs, cheese)": ("Automat (Milch, Eier, Käse)", "Distributeur (lait, œufs, fromage)", "Distributore (latte, uova, formaggio)",
                                             "Automat (latg, ovs, chaschiel)"),
    "Mountain restaurant": ("Bergrestaurant", "Restaurant de montagne", "Ristorante di montagna", "Restaurant da muntogna"),
    "Village shop": ("Dorfladen", "Magasin du village", "Negozio del paese", "Butia dal vitg"),
    "Pharmacy": ("Apotheke", "Pharmacie", "Farmacia", "Apoteca"),
    "Station": ("Bahnhof", "Gare", "Stazione", "Staziun"),
    "Bus stop": ("Bushaltestelle", "Arrêt de bus", "Fermata del bus", "Fermada dal bus"),
    "Defibrillator": ("Defibrillator", "Défibrillateur", "Defibrillatore", "Defibrillatur"),
    "Rescue helipad": ("Rettungs-Landeplatz", "Héliport de sauvetage", "Piazzola di soccorso", "Plazza d’atterrament da salvament"),
    "Shooting range": ("Schiessplatz", "Place de tir", "Piazza di tiro", "Plazza da sajettar"),
    "Viewpoint": ("Aussichtspunkt", "Point de vue", "Punto panoramico", "Punct da vista"),
    "Mountain pass": ("Pass", "Col", "Passo", "Pass"),
    "Peak": ("Gipfel", "Sommet", "Vetta", "Piz"),
    "Cave entrance": ("Höhleneingang", "Entrée de grotte", "Ingresso di grotta", "Entrada da caverna"),
}
_OP_EN = {k: k for k in _HX_OP}
hx_register(_HX_OP)
_OP_SHARED = ("comes with an update", "too large for the host", "not enough free space on the memory card", "Sources and licences")


def op_tx():
    """the texts of the script in all five languages (own table: the same English key may mean something else elsewhere)"""
    out = {"en": dict(_OP_EN)}
    for i_, L_ in enumerate(("de", "fr", "it", "rm")):
        out[L_] = {k: v[i_] for k, v in _HX_OP.items()}
    for L_ in out:
        for k in _OP_SHARED:
            out[L_][k] = tr(k, L_)
    return out


# ---- the browser part --------------------------------------------------------------------------------------------------------------
OP_CSS = """
.op-box{margin:10px 0;padding:10px 12px;border:1px solid var(--line,#334);border-radius:12px;background:var(--panel,transparent)}
.op-box h2{font-size:17px;margin:0;display:flex;gap:8px;align-items:center;flex-wrap:wrap}.op-box h2 .sp{flex:1}
.op-row{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:8px 0}
.op-chip{all:unset;cursor:pointer;display:inline-flex;align-items:center;gap:6px;min-height:40px;padding:0 10px;border-radius:20px;border:1px solid var(--line,#445);font-size:14px;box-sizing:border-box}
.op-chip[aria-pressed=false]{opacity:.5}.op-chip[aria-pressed=false] i{background:transparent!important}.op-chip:focus-visible,.op-main:focus-visible{outline:2px solid #2f7cf6}
.op-chip i{display:inline-block;width:14px;height:14px;border-radius:50%;border:2px solid var(--c);background:var(--c)}
.op-main{all:unset;cursor:pointer;min-height:40px;padding:0 14px;border-radius:20px;font-weight:600;background:var(--panel,#222);border:1px solid var(--line,#445)}
.op-main[aria-pressed=true]{background:#2f7cf6;color:#fff;border-color:#2f7cf6}
.op-near{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0}.op-near button{min-height:42px}
.op-res{margin:6px 0;padding:8px 10px;border-radius:10px;border:2px solid #0072B2;background:rgba(0,114,178,.08);font-size:14px}
.op-res b{display:block}.op-note{font-size:12px;color:var(--mut,#8a93a0);margin-top:4px}.op-warn{color:var(--warn,#e9a23b);font-weight:600}
.op-hint{font-size:13px;font-weight:600;margin:6px 0}.op-box a{color:var(--acc2,#5aa0ff)}
.op-pop{font:13px/1.4 system-ui,sans-serif;max-width:250px;color:#10243f}.op-pop b{display:block;font-size:14px}.op-pop small{display:block;color:#555}
.op-pop .r{margin-top:3px}.op-pop .w{margin-top:5px;padding:4px 6px;border-left:4px solid #D55E00;background:rgba(213,94,0,.08)}
.op-inst{margin-top:6px}.op-inst progress{flex:1 1 120px}
"""
OP_HTML = """
    <div id="op-boxes"></div>
"""
OP_JS = r"""
// 639zzzzzwt: OSM packages on /karte («💧 Trinkwasser», «🏕 Draussen») - one logic for every package: groups as layers with
// clusters, tap = info, «nearest …» with distance, direction and a line. Everything from the data is set as text only.
(function () {
  const OP = window.OP = /*OPSTATE*/{}, TX = /*OPTX*/{}, DEF = /*OPDEF*/{}, KIND = /*OPKIND*/{};
  const L = () => { try { return LANG || "de"; } catch (e) { return "de"; } };
  const T = OP.T = k => (TX[L()] || {})[k] || (TX.en || {})[k] || k;
  const $ = s => document.querySelector(s);
  const el = (tag, cls, txt) => { const e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; };
  const btn = (txt, cls, fn) => { const b = el("button", cls || "", txt); b.type = "button"; b.onclick = fn; return b; };
  const PRE = location.pathname.replace(/\/karte\/?$/, "");
  const EMPTY = {type: "FeatureCollection", features: []};
  const MB = n => Math.max(0.1, Math.round((n || 0) / 1e5) / 10);
  const ATTR = () => T("© OpenStreetMap contributors (ODbL)");
  const get = (k, d) => { try { const v = localStorage.getItem(k); return v == null ? d : v; } catch (e) { return d; } };
  const put = (k, v) => { try { localStorage.setItem(k, v); } catch (e) {} };
  const S = OP.pk || {};
  const ON = {}, OFF = {}, DATA = {};
  Object.keys(DEF).forEach(pk => { ON[pk] = get("mw-op-" + pk + "-on", "1") === "1"; try { OFF[pk] = JSON.parse(get("mw-op-" + pk + "-off", "{}")) || {}; } catch (e) { OFF[pk] = {}; } });
  const world = () => (window.BK && BK.mode === "berg") ? "berg" : "ch";
  const usable = pk => world() === "ch" && !!(window.KQ && KQ.on) && !!(S[pk] && S[pk].on);
  let map = null, pop = null, origin = null, me = null;
  const col = (pk, g) => (DEF[pk].gruppen.find(x => x[0] === g) || [0, 0, "#888"])[2];
  const kindOf = (pk, p) => pk === "trinkwasser" ? (p.t || p.k) : p.k;
  const fmtM = m => m < 1000 ? Math.round(m) + " m" : (Math.round(m / 100) / 10).toFixed(1) + " km";
  OP.fmtM = fmtM;
  // ---- symbols: a white disc with a ring in the colour of the group and the symbol of the kind (drawn once per kind)
  function icon(sym, c) {
    const s = 44, cv = document.createElement("canvas"); cv.width = cv.height = s; const x = cv.getContext("2d");
    x.beginPath(); x.arc(s / 2, s / 2, s / 2 - 3, 0, 2 * Math.PI); x.fillStyle = "#fff"; x.fill(); x.lineWidth = 4; x.strokeStyle = c; x.stroke();
    x.font = "22px 'Noto Color Emoji','Apple Color Emoji','Segoe UI Emoji',sans-serif"; x.textAlign = "center"; x.textBaseline = "middle"; x.fillStyle = c;
    x.fillText(sym, s / 2, s / 2 + 1); return x.getImageData(0, 0, s, s);
  }
  function font() { const ls = (map.getStyle() || {}).layers || []; const l = ls.find(l => l.layout && Array.isArray(l.layout["text-font"])); return l ? l.layout["text-font"] : null; }
  const TWK = new Set(["j", "n", "u", "dw", "df", "tap", "fountain", "well", "spring"]);      // the symbols of Trinkwasser (one per class)
  const lid = (pk, g, s) => "op-" + pk + "-" + g + "-" + s;
  OP.layers = () => { const out = []; Object.keys(DEF).forEach(pk => DEF[pk].gruppen.forEach(([g]) => ["p", "c"].forEach(s => { if (map && map.getLayer(lid(pk, g, s))) out.push(lid(pk, g, s)); }))); return out; };
  OP.hit = e => { if (!map) return false; const ls = OP.layers(); if (!ls.length) return false;
    try { return map.queryRenderedFeatures(e.point, {layers: ls}).length > 0; } catch (x) { return false; } };
  function addLayers(pk) {
    if (!map) return;
    const ft = font();
    DEF[pk].gruppen.forEach(([g, n, c]) => {
      if (map.getLayer(lid(pk, g, "p"))) return;                 // this group is there (a try before may have stopped half-way)
      ["c", "n"].forEach(s => { if (map.getLayer(lid(pk, g, s))) map.removeLayer(lid(pk, g, s)); });
      if (map.getSource(lid(pk, g, "s"))) map.removeSource(lid(pk, g, "s"));
      (pk === "trinkwasser" ? [g] : Object.keys(KIND).filter(k => !TWK.has(k))).forEach(k => { const id = "op-k-" + pk + "-" + g + "-" + k; if (!map.hasImage(id)) map.addImage(id, icon(KIND[k][0], c), {pixelRatio: 2}); });
      map.addSource(lid(pk, g, "s"), {type: "geojson", data: EMPTY, cluster: true, clusterMaxZoom: 12, clusterRadius: 42, attribution: ATTR()});
      map.addLayer({id: lid(pk, g, "c"), type: "circle", source: lid(pk, g, "s"), filter: ["has", "point_count"],
        paint: {"circle-color": c, "circle-opacity": 0.85, "circle-stroke-color": "#fff", "circle-stroke-width": 2,
                "circle-radius": ["step", ["get", "point_count"], 12, 20, 15, 200, 19, 2000, 24]}});
      if (ft) map.addLayer({id: lid(pk, g, "n"), type: "symbol", source: lid(pk, g, "s"), filter: ["has", "point_count"],
        layout: {"text-field": ["get", "point_count_abbreviated"], "text-font": ft, "text-size": 12, "text-allow-overlap": true}, paint: {"text-color": "#fff"}});
      map.addLayer({id: lid(pk, g, "p"), type: "symbol", source: lid(pk, g, "s"), filter: ["!", ["has", "point_count"]],
        layout: {"icon-image": ["concat", "op-k-" + pk + "-" + g + "-", ["get", "k"]], "icon-allow-overlap": true, "icon-size": 1}});
      map.on("click", lid(pk, g, "p"), e => { if (busy()) return; const f = e.features && e.features[0]; if (!f) return; show(pk, f.properties, f.geometry.coordinates); });
      map.on("click", lid(pk, g, "c"), e => { const f = e.features && e.features[0]; if (!f) return; const src = map.getSource(lid(pk, g, "s"));
        const go = z => map.easeTo({center: f.geometry.coordinates, zoom: Math.min(16, z + 0.5)});
        try { const r = src.getClusterExpansionZoom(f.properties.cluster_id, (er, z) => { if (!er) go(z); }); if (r && r.then) r.then(go).catch(() => {}); } catch (x) {} });
      ["p", "c"].forEach(s => { map.on("mouseenter", lid(pk, g, s), () => { map.getCanvas().style.cursor = "pointer"; }); map.on("mouseleave", lid(pk, g, s), () => { map.getCanvas().style.cursor = ""; }); });
    });
  }
  function lineLayers() {
    if (map.getSource("op-line")) return;
    map.addSource("op-line", {type: "geojson", data: EMPTY});
    map.addLayer({id: "op-line-c", type: "line", source: "op-line", filter: ["==", ["geometry-type"], "LineString"], layout: {"line-cap": "round"}, paint: {"line-color": "#fff", "line-width": 7, "line-opacity": 0.9}});
    map.addLayer({id: "op-line-l", type: "line", source: "op-line", filter: ["==", ["geometry-type"], "LineString"], layout: {"line-cap": "round"}, paint: {"line-color": "#0072B2", "line-width": 4, "line-dasharray": [2, 1.2]}});
    map.addLayer({id: "op-line-p", type: "circle", source: "op-line", filter: ["==", ["geometry-type"], "Point"], paint: {"circle-radius": 7, "circle-color": "#fff", "circle-stroke-color": "#0072B2", "circle-stroke-width": 3}});
  }
  function fetchG(pk, g) {
    const k = pk + "/" + g; if (DATA[k]) return Promise.resolve(DATA[k]);
    return fetch(PRE + "/karte/osm/" + pk + "/" + S[pk].key + "/punkte/" + g + ".json").then(r => r.json()).then(j => { DATA[k] = j; return j; });
  }
  function vis(pk) {
    if (!map || !usable(pk)) return;
    DEF[pk].gruppen.forEach(([g]) => { const v = ON[pk] && !OFF[pk][g] ? "visible" : "none";
      ["c", "n", "p"].forEach(s => { if (map.getLayer(lid(pk, g, s))) map.setLayoutProperty(lid(pk, g, s), "visibility", v); });
      if (v === "visible") fetchG(pk, g).then(fc => { const s = map.getSource(lid(pk, g, "s")); if (s) s.setData(fc); }).catch(() => {}); });
  }
  const busy = () => (window.KT && KT.busy) || (window.EO && EO.busy);
  // ---- the info card of a point
  function yn(v) { return v === "yes" ? T("yes") : v === "no" ? T("no") : v; }
  OP.card = (pk, p) => {
    const w = el("div", "op-pop"); w.id = "op-card"; const k = kindOf(pk, p), K = KIND[k] || ["•", ""], C = KIND[p.k] || K;
    w.appendChild(el("b", "", (pk === "trinkwasser" ? C[0] : K[0]) + " " + (p.n || T(K[1]))));
    if (p.n && K[1]) w.appendChild(el("small", "", T(K[1])));
    if (pk === "trinkwasser") { const r = el("div", "r", C[0] + " " + T(p.k === "j" ? "Drinking water" : p.k === "n" ? "No drinking water" : "Unclear – no information in OpenStreetMap")); r.id = "op-klasse"; r.style.fontWeight = "600"; r.style.color = col(pk, p.k); w.appendChild(r); }
    [["s", "Seasonal"], ["a", "Access"], ["e", "Altitude"], ["o", "Operator"], ["w", "Staffed"], ["wr", "Winter room"], ["st", "Type of shelter"], ["v", "Machine sells"], ["b", "Note"]]
      .forEach(([f, n]) => { if (p[f] == null || p[f] === "") return; w.appendChild(el("div", "r", T(n) + ": " + (f === "e" ? p[f] + " m" : yn(String(p[f]))))); });
    if (p.k === "range") w.appendChild(el("div", "w", "⚠ " + T("Shooting range – observe the firing times (notices of the municipality / army).")));
    w.appendChild(el("small", "", T(DEF[pk].hint)));
    w.appendChild(el("small", "", ATTR()));
    return w;
  };
  function show(pk, p, ll) {
    if (pop) pop.remove(); if (window.WC && WC.map) document.querySelectorAll(".wc-popup").forEach(x => x.remove());
    pop = new maplibregl.Popup({maxWidth: "260px", closeButton: true, className: "op-popup"}).setLngLat(ll).setDOMContent(OP.card(pk, p)).addTo(map);
  }
  // ---- nearest: from the tapped point, else the location of MoveEye, else the centre of the map; «📱» = the phone
  function from(src) {
    if (src === "phone") return new Promise(ok => { if (!navigator.geolocation) return ok(null);
      navigator.geolocation.getCurrentPosition(p => ok({ll: [p.coords.latitude, p.coords.longitude], t: "from my phone"}), () => ok(null), {enableHighAccuracy: true, timeout: 8000, maximumAge: 60000}); });
    if (origin) return Promise.resolve({ll: origin, t: "from the tapped point"});
    if (me) return Promise.resolve({ll: me, t: "from the location of MoveEye"});
    const c = map.getCenter(); return Promise.resolve({ll: [c.lat, c.lng], t: "from the centre of the map"});
  }
  OP.near = (pk, nid, src) => {
    const box = $("#op-res-" + pk); if (!box || !map) return Promise.resolve(null);
    return from(src).then(o => {
      if (!o) { box.hidden = false; box.textContent = "⚠ " + T("The phone does not give its location."); return null; }
      return fetch(PRE + "/api/karte/osm/" + pk + "/naechstes?f=" + nid + "&lat=" + o.ll[0].toFixed(6) + "&lon=" + o.ll[1].toFixed(6) + "&lang=" + L(), {cache: "no-store"})
        .then(r => r.json()).then(j => { box.hidden = false; box.textContent = "";
          if (!j.ok || !j.found) { box.textContent = (j.text || j.error || T("Nothing found.")); return j; }
          const nb = DEF[pk].near.find(n => n[0] === nid), K = KIND[kindOf(pk, j.p)] || ["•", ""];
          box.appendChild(el("b", "", DEF[pk].icon + " " + T(nb[1]) + ": " + (j.p.n ? "«" + j.p.n + "»" : j.kind)));
          const d = el("div", "", (j.p.n && j.kind ? j.kind + " · " : "") + fmtM(j.m) + " · " + T("direction") + " " + j.dir + " (" + j.deg + "°)"); d.id = "op-dist-" + pk; box.appendChild(d);
          box.appendChild(el("small", "op-note", T(o.t)));
          const s = map.getSource("op-line"); if (s) s.setData({type: "FeatureCollection", features: [
            {type: "Feature", properties: {}, geometry: {type: "LineString", coordinates: [[o.ll[1], o.ll[0]], [j.lon, j.lat]]}},
            {type: "Feature", properties: {}, geometry: {type: "Point", coordinates: [o.ll[1], o.ll[0]]}}]});
          map.fitBounds([[Math.min(o.ll[1], j.lon), Math.min(o.ll[0], j.lat)], [Math.max(o.ll[1], j.lon), Math.max(o.ll[0], j.lat)]], {padding: 70, maxZoom: 16, duration: 0});
          OP.last = j; return j; }); }).catch(() => null);
  };
  // ---- the box under the map, one per package
  function installBox(pk, into) {
    const w = el("div", "op-inst"); let tm = 0; into.appendChild(w);
    const st = () => fetch(PRE + "/api/karte/osm", {cache: "no-store"}).then(r => r.json()).then(j => (j.pakete || {})[pk]);
    const act = a => fetch(PRE + "/api/karte/osm", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({pk: pk, action: a, lang: L()})})
      .then(r => r.json()).then(j => { const s = (j.pakete || {})[pk]; if (s) s.error = j.error; paint(s); return s; });
    function paint(P) {
      clearTimeout(tm); w.textContent = ""; if (!P) return; const D = P.dl || {}; const row = el("div", "op-row");
      if (D.running) { const p = el("progress"); p.max = D.total || 1; p.value = D.phase === "unpack" ? (D.total || 1) : (D.got || 0);
        row.append(el("span", "", "⏳ " + MB(D.got) + " / " + MB(D.total) + " MB"), p, btn("✕", "sec", () => act("cancel")));
        tm = setTimeout(() => st().then(P2 => { if (P2 && P2.on && !S[pk].on) location.reload(); else paint(P2); }).catch(() => {}), 1200); }
      else if (P.on) { row.appendChild(el("span", "", "✓ " + T("Package") + " · " + MB(P.size) + " MB"));
        const rm = btn("🗑", "sec", () => { rm.replaceWith(el("b", "", T("Remove the package?")), btn("✓", "red", () => act("delete").then(() => location.reload())), btn("✕", "sec", () => paint(P))); }); rm.id = "op-del-" + pk; row.appendChild(rm); }
      else if (!P.pinned) row.appendChild(el("span", "op-note", T("The package is not installed.") + " (" + T("comes with an update") + ")"));
      else if (!P.fit) row.appendChild(el("span", "op-warn", "⚠ " + T("too large for the host")));
      else { const ib = btn("⬇ " + T("Download") + " (" + MB(P.size) + " MB)", "", () => { if (ib.dataset.sure) act("install"); else { ib.dataset.sure = "1"; ib.textContent = T("Load the package now? %s MB from GitHub (fixed checksum).").replace("%s", MB(P.size)); } });
        ib.id = "op-install-" + pk; ib.disabled = !P.space_ok; row.appendChild(ib);
        if (!P.space_ok) row.appendChild(el("span", "op-warn", "⚠ " + T("not enough free space on the memory card"))); }
      w.appendChild(row); const e_ = P.error || (!D.running && D.msg ? D.msg : ""); if (e_) w.appendChild(el("div", "op-warn", "⚠ " + e_));
    }
    st().then(paint).catch(() => {});
  }
  function panel(pk) {
    const host = $("#op-boxes"); if (!host) return; const D = DEF[pk], P = S[pk] || {};
    let B = $("#op-" + pk); if (B) B.remove();
    if (world() !== "ch") return;
    B = el("section", "op-box"); B.id = "op-" + pk; host.appendChild(B);
    const h = el("h2"); h.append(D.icon + " ", el("span", "", T(D.title)), el("span", "sp")); B.appendChild(h);
    B.appendChild(el("div", "op-note", T(D.sub)));
    if (!(window.KQ && KQ.on)) { B.appendChild(el("div", "op-note", T("The layer needs the offline map of Switzerland."))); return; }
    if (!P.on) { B.appendChild(el("div", "op-note", T("The package is not installed.") + " " + T("Points from OpenStreetMap for Switzerland and Liechtenstein, about %s MB, afterwards without internet.").replace("%s", MB(P.size))));
      if (OP.admin) installBox(pk, B); return; }
    const mb = btn((ON[pk] ? "✓ " : "") + T("Show"), "op-main", () => { ON[pk] = !ON[pk]; put("mw-op-" + pk + "-on", ON[pk] ? "1" : "0"); mb.setAttribute("aria-pressed", ON[pk] ? "true" : "false"); mb.textContent = (ON[pk] ? "✓ " : "") + T("Show"); vis(pk); if (!ON[pk] && pop) pop.remove(); });
    mb.id = "op-on-" + pk; mb.setAttribute("aria-pressed", ON[pk] ? "true" : "false"); h.appendChild(mb);
    const cr = el("div", "op-row"); cr.id = "op-g-" + pk;
    D.gruppen.forEach(([g, n, c]) => { const b = btn("", "op-chip", () => { OFF[pk][g] = !OFF[pk][g]; put("mw-op-" + pk + "-off", JSON.stringify(OFF[pk])); b.setAttribute("aria-pressed", OFF[pk][g] ? "false" : "true"); vis(pk); });
      const i = el("i"); i.style.setProperty("--c", c); const cnt = ((P.meta || {}).counts || {})[g]; b.append(i, T(n) + (cnt != null ? " (" + cnt + ")" : "")); b.dataset.g = g; b.id = "op-k-" + pk + "-" + g;
      b.setAttribute("aria-pressed", OFF[pk][g] ? "false" : "true"); cr.appendChild(b); });
    B.appendChild(cr);
    const nr = el("div", "op-near");
    D.near.forEach(([nid, n]) => { const a = btn(D.icon + " " + T(n), "", () => OP.near(pk, nid)); a.id = "op-near-" + pk + "-" + nid;
      const b = btn("📱", "sec", () => OP.near(pk, nid, "phone")); b.title = T("from my phone"); b.setAttribute("aria-label", T(n) + " – " + T("from my phone")); b.id = "op-phone-" + pk + "-" + nid; nr.append(a, b); });
    B.appendChild(nr);
    const res = el("div", "op-res"); res.id = "op-res-" + pk; res.hidden = true; B.appendChild(res);
    const hi = el("div", "op-hint", "ⓘ " + T(D.hint)); hi.id = "op-hint-" + pk; B.appendChild(hi);
    const dt = el("div", "op-note", T("Data as of") + " " + (((P.meta || {}).datum) || P.datum || "?") + " · "); dt.id = "op-datum-" + pk;
    const a = el("a", "", ATTR() + " · " + T("Sources and licences")); a.href = PRE + "/karte/osm/" + pk + "/" + P.key + "/LIZENZEN.txt"; a.target = "_blank"; a.rel = "noopener"; a.id = "op-lic-" + pk; dt.appendChild(a); B.appendChild(dt);
    if (OP.admin) installBox(pk, B);
  }
  // ---- start: wait for the map of the page (639zzq)
  function attach(m) {
    map = m; OP.map = m; OP.stage = "attach";
    const go = () => { try { OP.ready = false; lineLayers(); Object.keys(DEF).forEach(pk => { if (usable(pk)) { addLayers(pk); vis(pk); } }); OP.ready = true; OP.err = ""; } catch (e) { OP.err = String(e); } };
    // the map may have fired «load» already while another layer (Wildcamp) still loads its data: try again on every event
    // and a few times a second until it worked (a try while the style still loads fails and is simply repeated)
    let tries = 0;
    const tryGo = () => { if (OP.ready && m.getSource("op-line")) return; if (m.isStyleLoaded() || m.loaded() || tries > 10) go(); };
    tryGo(); ["load", "styledata", "idle"].forEach(n => m.on(n, tryGo));
    const iv = setInterval(() => { tries++; if (OP.ready && m.getSource("op-line")) { if (tries > 20) clearInterval(iv); return; } tryGo(); if (tries > 600) clearInterval(iv); }, 300);
    m.on("styleimagemissing", e => { const q = String(e.id || "").split("-"); if (q[0] !== "op" || q[1] !== "k" || !DEF[q[2]] || !KIND[q[4]] || m.hasImage(e.id)) return;
      try { m.addImage(e.id, icon(KIND[q[4]][0], col(q[2], q[3])), {pixelRatio: 2}); } catch (x) {} });   // after a new style (Standard / Topo)
    m.on("click", e => { if (busy() || OP.hit(e)) return; origin = [e.lngLat.lat, e.lngLat.lng]; });
  }
  function start() {
    Object.keys(DEF).forEach(panel); OP.stage = "start";
    if (world() !== "ch" || !Object.keys(DEF).some(usable)) return;
    fetch(PRE + "/api/gps", {cache: "no-store"}).then(r => r.json()).then(G => { me = G.gps ? [G.gps.lat, G.gps.lon] : (G.lat != null && !G.factory ? [G.lat, G.lon] : null); }).catch(() => {});
    // the map comes after MapLibre, the style and the fonts are loaded - on a slow phone or Pi that can take a while
    let n = 0; const iv = setInterval(() => { const m = window.KQMAP; if (m && m.on) { clearInterval(iv); attach(m); } else if (++n > 3000) clearInterval(iv); }, 200);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", () => setTimeout(start, 0)); else setTimeout(start, 0);
})();
"""
_kq_page_639zzzzzwt = kq_page
_OP_AT = '<div class="kq-btns" id="kq-btns" hidden>'


# wraps: kq_page
def kq_page():                                              # + 639zzzzzwt: the boxes of the OSM packages under the map
    html = _kq_page_639zzzzzwt()
    if "window.OP = " in html or html.count(_OP_AT) != 1 or "</head>" not in html:
        return html
    st = {"admin": kq_role() == "admin", "pk": {pk: {k: v for k, v in s.items() if k in ("on", "key", "size", "pinned", "datum", "fit", "meta")}
                                                for pk, s in op_state().items()}}
    rep = {"/*OPSTATE*/{}": st, "/*OPTX*/{}": op_tx(), "/*OPDEF*/{}": OP_DEF, "/*OPKIND*/{}": OP_KIND}
    js = OP_JS
    for a, b in rep.items():
        js = js.replace(a, json.dumps(b, ensure_ascii=False).replace("</", "<\\/"), 1)
    return (html.replace(_OP_AT, OP_HTML + _OP_AT, 1)
            .replace("</head>", "<style>" + OP_CSS + "</style><script>" + js + "</script></head>", 1))


# Wildcamp (639zzzzzw): a tap on a point of a package shows its card, not the card of the protected areas
OP_WC_HOOK = ("if (!ON || !usable() || (window.KT && KT.busy)", "if (!ON || !usable() || (window.OP && OP.hit && OP.hit(e)) || (window.KT && KT.busy)")
OP_HOOKED = {"wc": "WC_JS" in globals() and WC_JS.count(OP_WC_HOOK[0]) == 1}
if OP_HOOKED["wc"]:
    WC_JS = WC_JS.replace(OP_WC_HOOK[0], OP_WC_HOOK[1], 1)


# ---- the manual: one point after Wildcamp (5 languages) ---------------------------------------------------------------------------
_HELP_OP = {
    "de": ("💧 Trinkwasser und 🏕 Draussen", "(Mehr → 🗺 Karte, Felder unter der Karte): zwei Pakete aus OpenStreetMap für die Schweiz und Liechtenstein, einmal laden (Admin), danach ohne Internet. «Trinkwasser»: Brunnen, Trinkwasserstellen und Quellen – 💧 Trinkwasser, ⚠ kein Trinkwasser, ❔ unklar (keine Angabe). «Draussen»: Übernachten (Hütten, Biwaks, Unterstände, Camping), Rast (Feuerstellen, Picknick, Toiletten, Bänke mit Aussicht), Versorgung (Hofläden, Milchautomaten, Bergrestaurants, Dorfläden, Apotheken, Haltestellen), Sicherheit (Defibrillatoren, Rettungs-Landeplätze, Schiessplätze) und Unterwegs (Aussichtspunkte, Pässe, Gipfel, Höhlen). Gruppen einzeln schaltbar, Antippen zeigt Name, Saisonal, Zugang, Höhe und Bemerkung. «Nächstes Trinkwasser» und «Nächste Übernachtung» zeigen Distanz, Richtung und eine Linie – vom angetippten Punkt, sonst vom Standort von MoveEye, mit 📱 vom Handy. Angaben aus OpenStreetMap, ohne Gewähr – im Zweifel abkochen. Daten © OpenStreetMap-Mitwirkende (ODbL), Datenstand im Feld."),
    "en": ("💧 Drinking water and 🏕 Outdoors", "(More → 🗺 Map, boxes under the map): two packages from OpenStreetMap for Switzerland and Liechtenstein, loaded once (administrator), then without internet. “Drinking water”: fountains, drinking water taps and springs – 💧 drinking water, ⚠ no drinking water, ❔ unclear (no information). “Outdoors”: overnight (huts, bivouacs, shelters, campsites), rest (fire pits, picnic, toilets, benches with a view), supplies (farm shops, milk machines, mountain restaurants, village shops, pharmacies, stops), safety (defibrillators, rescue helipads, shooting ranges) and on the way (viewpoints, passes, peaks, caves). Each group can be switched; a tap shows name, seasonal, access, altitude and note. “Nearest drinking water” and “Nearest place to sleep” show distance, direction and a line – from the tapped point, else from the location of MoveEye, with 📱 from the phone. Data from OpenStreetMap, without guarantee – if in doubt, boil the water. Data © OpenStreetMap contributors (ODbL), date of the data in the box."),
    "fr": ("💧 Eau potable et 🏕 Plein air", "(Plus → 🗺 Carte, cases sous la carte) : deux paquets d’OpenStreetMap pour la Suisse et le Liechtenstein, chargés une fois (administrateur), ensuite sans Internet. « Eau potable » : fontaines, points d’eau potable et sources – 💧 eau potable, ⚠ pas d’eau potable, ❔ incertain (aucune indication). « Plein air » : nuitée (cabanes, bivouacs, abris, campings), pause (foyers, pique-nique, toilettes, bancs avec vue), ravitaillement (vente à la ferme, distributeurs de lait, restaurants de montagne, magasins de village, pharmacies, arrêts), sécurité (défibrillateurs, héliports de sauvetage, places de tir) et en route (points de vue, cols, sommets, grottes). Chaque groupe se commute ; un toucher montre nom, saison, accès, altitude et remarque. « Eau potable la plus proche » et « Hébergement le plus proche » montrent distance, direction et une ligne – depuis le point touché, sinon depuis l’emplacement de MoveEye, avec 📱 depuis le téléphone. Données d’OpenStreetMap, sans garantie – en cas de doute, faire bouillir l’eau. Données © contributeurs d’OpenStreetMap (ODbL), état des données dans la case."),
    "it": ("💧 Acqua potabile e 🏕 All’aperto", "(Altro → 🗺 Mappa, riquadri sotto la mappa): due pacchetti da OpenStreetMap per la Svizzera e il Liechtenstein, caricati una volta (amministratore), poi senza Internet. «Acqua potabile»: fontane, punti d’acqua potabile e sorgenti – 💧 acqua potabile, ⚠ acqua non potabile, ❔ incerto (nessuna indicazione). «All’aperto»: pernottare (capanne, bivacchi, ripari, campeggi), sosta (focolari, picnic, servizi igienici, panchine panoramiche), rifornimento (vendita in fattoria, distributori di latte, ristoranti di montagna, negozi del paese, farmacie, fermate), sicurezza (defibrillatori, piazzole di soccorso, piazze di tiro) e in cammino (punti panoramici, passi, vette, grotte). Ogni gruppo si attiva da solo; un tocco mostra nome, stagione, accesso, altitudine e osservazione. «Acqua potabile più vicina» e «Pernottamento più vicino» mostrano distanza, direzione e una linea – dal punto toccato, altrimenti dalla posizione di MoveEye, con 📱 dal telefono. Dati da OpenStreetMap, senza garanzia – nel dubbio, far bollire l’acqua. Dati © contributori di OpenStreetMap (ODbL), stato dei dati nel riquadro."),
    "rm": ("💧 Aua da baiver e 🏕 Ordadora", "(Dapli → 🗺 Charta, champs sut la charta): dus pachets dad OpenStreetMap per la Svizra ed il Liechtenstein, chargiar ina giada (administratur), lura senza internet. «Aua da baiver»: bigls, puncts d’aua da baiver e funtaunas – 💧 aua da baiver, ⚠ betg aua da baiver, ❔ betg cler (nagina indicaziun). «Ordadora»: pernottar (chamonnas, bivacs, refugis, plazzas da campar), pausa (plazzas da fieu, picnic, tualettas, bancs cun vista), provediment (butias da bain puril, automats da latg, restaurants da muntogna, butias dal vitg, apotecas, fermadas), segirezza (defibrillaturs, plazzas d’atterrament da salvament, plazzas da sajettar) e sin via (puncts da vista, pass, pizs, cavernas). Mintga gruppa sa lascha cumutar; tutgar mussa num, sesun, access, autezza e remartga. «Proxima aua da baiver» e «Proxim pernottament» mussan distanza, direcziun ed ina lingia – dal punct tutgà, uschiglio dal lieu da MoveEye, cun 📱 dal telefonin. Datas dad OpenStreetMap, senza garanzia – en cas da dubi, cuer l’aua. Datas © contribuents d’OpenStreetMap (ODbL), stadi da las datas en il champ."),
}


def _help_op(doc, lang):
    h_, x_ = _HELP_OP[lang]
    anchors = [_HELP_WC[lang][0]] if "_HELP_WC" in globals() else []
    anchors += [(_HELP_BK.get(lang) or ("",))[0]] if "_HELP_BK" in globals() else []
    anchors += [_HELP_KT[lang][0]] if "_HELP_KT" in globals() else []
    anchor = next((a for a in anchors if a and a in doc), "")
    if h_ in doc or not anchor:
        return doc
    from html import escape as _e
    i = doc.find("</li>", doc.find(anchor))
    return doc if i < 0 else doc[:i + 5] + f"<li><b>{h_}</b> {_e(x_, quote=False)}</li>" + doc[i + 5:]


_hp_en_op = HELP_PAGE.find('<div lang="en">')
if _hp_en_op > 0:
    HELP_PAGE = _help_op(HELP_PAGE[:_hp_en_op], "de") + _help_op(HELP_PAGE[_hp_en_op:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_op(HELP_X[_L], _L)


# ---- self-test (werkzeuge/trinkwasser_test.py: build, install, nearest, the page in the browser) -----------------------------------
def osm_pakete_selftest():
    assert all(OP_HOOKED.values()), OP_HOOKED
    assert set(OP_TAGS) == set(OP_FILES) == set(OP_DEF) and all(re.fullmatch(pk + r"-\d{1,3}", OP_TAGS[pk]) for pk in OP_PKS)
    for pk in OP_PKS:
        f = OP_FILES[pk]
        assert f["name"] == "%s-ch-%s.zip" % (pk, OP_TAGS[pk].split("-")[1]) and (f["size"] == 0 or op_pinned(pk)), pk
    d = op_dist(46.9480, 7.4474, 47.3769, 8.5417)            # Bern - Zürich, about 95.5 km
    assert 95000 < d < 96500, d
    assert abs(op_dist(46.0, 8.0, 46.0 + 1 / 111.195, 8.0) - 1000) < 2
    assert op_dir8(op_bearing(46.0, 8.0, 46.1, 8.0), "de") == "N" and op_dir8(op_bearing(46.0, 8.0, 46.0, 8.1), "de") == "O"
    assert op_dir8(op_bearing(46.0, 8.0, 45.9, 7.9), "fr") == "SO" and op_dir8(op_bearing(46.0, 8.0, 46.1, 8.14), "en") == "NE"
    assert op_dir8(359.0, "rm") == "N" and op_dir8(225, "rm") == "SV" and op_dir8(270, "it") == "O"
    for pk in OP_PKS:
        for g in OP_DEF[pk]["gruppen"]:
            assert g[1] in _HX_OP and re.fullmatch(r"#[0-9A-Fa-f]{6}", g[2]), g
        for n in OP_DEF[pk]["near"]:
            assert n[1] in _HX_OP and set(n[2]) <= set(op_groups(pk)), n
        assert OP_DEF[pk]["hint"] in _HX_OP and OP_DEF[pk]["title"] in _HX_OP and OP_DEF[pk]["sub"] in _HX_OP
    assert all(v[1] in _HX_OP for v in OP_KIND.values())
    assert all(len(v) == 4 and all(v) and "ß" not in v[0] for v in _HX_OP.values())
    assert _HX_OP["Data from OpenStreetMap, without guarantee – if in doubt, boil the water."][0] == "Angaben aus OpenStreetMap, ohne Gewähr – im Zweifel abkochen."
    assert OP_STATIC.fullmatch("punkte/j.json") and OP_STATIC.fullmatch("LIZENZEN.txt")
    for bad in ("trinkwasser.ok", "../x.json", "punkte/../trinkwasser.ok", "punkte/j.json.gz", "trinkwasser.json"):
        assert not OP_STATIC.fullmatch(bad), bad
    assert "innerHTML" not in OP_JS and "confirm(" not in OP_JS and "https://" not in OP_JS and "prompt(" not in OP_JS
    pg = kq_page()
    assert pg.count("window.OP = ") == 1 and "/*OPSTATE*/" not in pg and "/*OPTX*/" not in pg and pg.count('id="op-boxes"') == 1
    for p_ in ("/api/karte/osm", "/api/karte/osm/trinkwasser/naechstes", "/karte/osm/trinkwasser/0123456789ab/punkte/j.json"):
        assert role_allows("kid", p_, "GET", {}) and role_allows("view", p_, "GET", {}), p_
    assert not role_allows("family", "/api/karte/osm", "POST", {"pk": "trinkwasser", "action": "install"})
    assert _HELP_OP["de"][0] in HELP_PAGE and _HELP_OP["en"][0] in HELP_PAGE
    return "OSM packages: pins, distance, direction, texts, hooks, rights, manual"


SELFTEST_EXTRA.append(("OSM packages (639zzzzzwt)", osm_pakete_selftest))
'''
zd_exec(OP_PY, "639zzzzzwt_osm_pakete.py")
