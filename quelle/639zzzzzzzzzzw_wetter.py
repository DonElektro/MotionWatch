#@ MoveEye – Teil 639zzzzzzzzzzw: «⛅ Wetter» (Besitzer 13.12.2026) – Wetterkarten (Regenradar, Satellit / Wolken, Wind animiert, Vorhersage als Grafik) mit Zeitleiste und Vorschaubildern, im Hintergrund alle 10–60 Min. gespeichert (7 Tage, Grössengrenze), Warnungen per Push (Gewitter, Regen kommt näher, Frost / Hitze; Sturm / Böen = bestehende Sturmwarnung 280), Kachel unter Mehr › Unterwegs neben Rucksack und Claude, Fenster: Knopf unter Mehr. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: hardware, web, push, karte, programm
#@ Einstieg: _639zzzzzzzzzzw_routes() (ROUTE_HOOKS: /wetter, /api/wetter (GET/POST, ?wind= / ?temp=), /wetter/bild/<key>/<kind>/<name>), _pf_wx() (PAGE_FILTERS),
#@    wx_cycle(), wx_check(), wx_warn(), wx_tidy(), wx_state(), wx_set(), wx_sat_newest(), wx_iso_epoch(), wx_detail(), wx_detail_area(), wx_ch(), wx_in_ch(), WX_ZOOM (Seite), chPaint() (Seite;
#@    18.12.2026: meldet MWBAU «seite», wenn das erste Wetter gemalt ist, 639zzzzzzzzzzz); 19.12.2026 Vorhersage auf der Karte: wx_future_parse() / wx_future()
#@    (zukunft.json, /api/wetter?zukunft=1), Seite: past() / fut() / frames(), tlbar(), futMark(), gridGo()
#@ Überschreibt: –
#@ Startet: _wx_waiter
#@ Tests: werkzeuge/wetter_ch_test.py, werkzeuge/wetter_zoom_test.py, werkzeuge/wetter_test.py, werkzeuge/wetter_vorhersage_test.py, werkzeuge/menue_gruppen_test.py, werkzeuge/schliessen_alle_test.py, werkzeuge/ki_test.py, wx_selftest, werkzeuge/ruhig_zeigen_test.py
#@ Entscheide: Wetter-App mit Karten, Verlauf 7 Tage, Warnung läuft immer, Kachel neben Rucksack und Claude (Besitzer 13.12.2026);
#@    4.98.0 (Besitzer 15.12.2026): Reiter 🌡 Temperatur (farbige Karte wie Wind, neben dem Regenradar; 5 × 5 Punkte aus derselben
#@    Open-Meteo-Abfrage wie der Wind), Tag antippen = Tagesansicht 0–24 Uhr + Stundenliste («‹ 7 Tage» zurück), Satellit holt das
#@    neueste Bild mit TIME aus GetCapabilities und speichert es unter seiner Bildzeit (vorher ohne TIME immer dasselbe Bild)
#@    5.1.0 (Besitzer 16.12.2026): «auf der Wetterkarte möchte ich zoomen können» → «Ja, bei allen Karten», Variante B: zwei Finger + Doppeltipp,
#@    «⤢ zurück», Zoom bleibt beim Abspielen; schärfer nachladen nur bei Temperatur / Wind (Open-Meteo, sichtbarer Ausschnitt, nur beim
#@    Hineinzoomen: /api/wetter?detail=1, wx_detail); Radar (RainViewer Zoom 7 = Maximum) und Satellit (Meteosat ~1–2 km) nur vergrössert
#@    5.3.0 (Besitzer 18.12.2026 22:34): Mittelpunkt des Ausschnitts in der Schweiz + Offline-Karte geladen (639zzq) -> Schweizer Karte
#@    (MapLibre im Browser, kqBg) als Grundkarte, Radar / Satellit / Temperatur / Wind durchsichtig darüber; sonst NASA wie bisher
#@    19.12.2026 (Besitzer: «auch einen Vorhersage Bereich», Skizze A): Zeitleiste jeder Karte über «jetzt» hinaus – links Verlauf (blau),
#@    weisser Strich = jetzt, rechts Vorhersage (orange), Abzeichen «Vorhersage» oben rechts nur in der Zukunft, Zeit unten links, Knöpfe
#@    «Vorhersage: 2 Std. / 24 Std. / 3 Tage» (Verlauf-Knöpfe bleiben); Daten Open-Meteo (dieselbe stündliche 5 × 5-Abfrage wie der Wind,
#@    keine zusätzliche): Regen als Farbschicht wie das Radar, Temperatur, Wind, beim Satelliten nur «Wolkendecke» aus dem Modell; offline
#@    die letzte gespeicherte Vorhersage mit Hinweis; ▶ vom Verlauf über jetzt in die Vorhersage; kein RainViewer-Nowcast (nicht mehr gratis)
# ----------------------------------------------------------------------------
# Entscheide des Besitzers (13.12.2026, wörtlich im Auftrag):
#   «Wetter App, wo ich am liebsten schöne grafische Wetterkarten anschauen kann. Livebilder mit Vorschaubilder das ganze soll auch
#   im Hintergrund laufen können. Und wenn ein Sturm näher kommt, soll man die Möglichkeit haben, sich warnen zu lassen»
#   * Hintergrund: «Warnung läuft immer» – auch bei geschlossener Seite holt MoveEye die Daten und schickt Push.
#   * Warnen vor: Sturm / Böen (= die bestehende Sturmwarnung 280, eigener Schalter auf der Seite, nicht doppelt gebaut), Gewitter
#     (aus der Vorhersage: Wettercode 95–99 oder CAPE, keine echten Blitze), Regen kommt näher (aus dem Regenradar), Frost / Hitze.
#   * Karten: Regenradar (animiert, Vorschaubilder), Satellit / Wolken, Wind animiert, Vorhersage als Grafik (Temperatur, Regen,
#     Wind der nächsten Tage). Verlauf: «ein paar Tage zurück» -> MoveEye speichert selbst (Radar alle 10 Min., Satellit alle
#     15 Min., Wind stündlich), 7 Tage, höchstens 150 MB ab Werk, Lücken ohne Internet.
#   * 13.12.2026 23:00 / 23:04 (Besitzer, «Ja»): «Die Wetterkarten sind ab Werk aus. Jeder Besitzer schaltet sie selbst für seinen
#     privaten Gebrauch ein.» – Karten UND die neuen Warnungen ab Werk aus (Sturmwarnung 280 bleibt wie sie war); «Beim Einschalten
#     erscheint ein kurzer Hinweis «Standort (ca. 1 km) geht an die Wetterdienste» mit OK.» – Web: confirm(), API verlangt
#     «confirm»; Pi-Fenster: askokcancel vor dem Öffnen der Seite (wx_tk_open).
#   * «Kachel neben digitalen Rucksack und Claude» -> Zeile in Mehr › Unterwegs direkt nach «Chatten mit Claude» (breite
#     Bildschirme: Kacheln). Pi-Fenster: Knopf «⛅ Wetter ↗» unter Mehr (öffnet die Seite wie Rucksack und Claude; TK_MORE_PAGES 572).
# Quellen (frei, ohne Schlüssel; Nachweis auf der Seite):
#   Regenradar RainViewer (Weather Maps API, nur private / Bildungs-Nutzung, Nennung «RainViewer» Pflicht, Zoom ≤ 7, 2 h zurück in
#   10-Min.-Schritten, Farbe «Universal Blue» = 2); Satellit EUMETView (WMS view.eumetsat.int, Meteosat-Bildprodukte = «Core»,
#   CC BY 4.0, Nennung «EUMETSAT»); Wind + Vorhersage Open-Meteo (nicht kommerziell, CC BY 4.0); Grundkarte NASA GIBS (Blue
#   Marble, Grenzen / Küsten, offen, Nennung erbeten). Keine Webcams, keine Blitzdaten (Rechte / Lizenz unklar).
# Pi schonen: ein Faden, Abruf nur nach Intervall, je Kachel 0.25 s Pause; Bilder 512 × 512 (Web Mercator, Zoom 7 ≈ 0.6 km/px),
#   Vorschaubilder 128 px schon beim Speichern. Ohne Internet: die letzten Bilder / die letzte Vorhersage, Hinweis «offline».
# Programmtext in der Zusatz-ZIP (WX_PY, zd_exec): ohne ZIP fehlt nur die Wetter-App; die Sturmwarnung (280) läuft weiter.
# ----------------------------------------------------------------------------
CFG.setdefault("wx_cfg", {}); DEFAULTS.setdefault("wx_cfg", {})
WX_PY = r'''
WX_Z = 7                                 # zoom of the maps (RainViewer: at most 7)
WX_SIZE = 512                            # px of one map (a window around the place)
WX_SNAP = 64                             # the window moves in steps of 64 px (~40 km): small moves keep the history
WX_THUMB = 128
WX_PAUSE = 0.25                          # s between two tiles (friendly to the servers)
WX_FIRST_S = 45.0                        # first round after the start
WX_EVERY = {"radar": 600, "sat": 900, "hourly": 3600, "tidy": 3600}
WX_RETRY_S = 300
WX_KINDS = ("radar", "sat", "wind", "temp")
WX_URL = {"rv": "https://api.rainviewer.com/public/weather-maps.json",
          "sat": "https://view.eumetsat.int/geoserver/wms",
          "om": "https://api.open-meteo.com/v1/forecast",
          "base": "https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/BlueMarble_ShadedRelief_Bathymetry/default/GoogleMapsCompatible_Level8/{z}/{y}/{x}.jpeg",
          "lines": "https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/Reference_Features_15m/default/GoogleMapsCompatible_Level13/{z}/{y}/{x}.png"}
WX_UA = "MoveEye/" + APP_VERSION + " (weather maps; github.com/DonElektro/MotionWatch)"
WX_DEF = {"on": False, "thunder": False, "rain": False, "frost": False, "rain_km": 20, "cape": 1500, "thunder_h": 6, "frost_c": 0,
          "heat_c": 30, "cool_h": 3, "days": 7, "mb": 150, "sat_layer": "mtg_fd:rgb_geocolour"}
WX_LIM = {"rain_km": (5, 60), "cape": (300, 4000), "thunder_h": (1, 24), "frost_c": (-15, 5), "heat_c": (25, 42), "cool_h": (1, 24),
          "days": (1, 14), "mb": (20, 2000)}
WX_STORM_KEYS = ("storm_on", "storm_forecast", "storm_wind")
_WX_LAYER = re.compile(r"^[A-Za-z0-9_:\-]{1,80}$")
_WX_KEY = re.compile(r"^7_\d{1,6}_\d{1,6}$")
_WX_NAME = re.compile(r"^(\d{9,11})\.(png|jpg|json)$")
WX = {"lock": threading.Lock(), "t": {}, "due": {}, "err": {}, "rain": deque(maxlen=40), "cool": {}, "once": {}, "warns": deque(maxlen=12),
      "kick": threading.Event(), "started": False, "fc": None, "win": None, "state": "", "used": (0.0, 0), "sat_md5": "", "base_img": None,
      "sat_time": ""}
_WX_ISO = re.compile(r"^(\d{4})-(\d\d)-(\d\d)T(\d\d):(\d\d)(?::(\d\d)(?:\.\d{1,6})?)?Z$")
VIEW_GET_PAGES.add("/wetter")
VIEW_GET = VIEW_GET + ("/api/wetter", "/wetter/")


def wx_cfg():
    """the settings of the weather app (CFG wx_cfg), checked and with the factory values"""
    c = dict(WX_DEF)
    raw = CFG.get("wx_cfg") if isinstance(CFG.get("wx_cfg"), dict) else {}
    for k, v in raw.items():
        if k not in WX_DEF:
            continue
        if isinstance(WX_DEF[k], bool):
            c[k] = bool(v)
        elif k in WX_LIM:
            try:
                c[k] = int(max(WX_LIM[k][0], min(WX_LIM[k][1], round(float(v)))))
            except (TypeError, ValueError):
                pass
        elif k == "sat_layer" and isinstance(v, str) and _WX_LAYER.match(v):
            c[k] = v
    return c


def wx_dir():
    return os.path.join(DATA_DIR, "wetterkarten")


def wx_world(lat, lon, z=WX_Z):
    """Web Mercator: (x, y) in px of the whole world at zoom z"""
    n = 256.0 * 2 ** z
    lat = max(-85.0, min(85.0, float(lat)))
    r = math.radians(lat)
    return (float(lon) + 180.0) / 360.0 * n, (1.0 - math.log(math.tan(r) + 1.0 / math.cos(r)) / math.pi) / 2.0 * n


def wx_latlon(x, y, z=WX_Z):
    n = 256.0 * 2 ** z
    return math.degrees(math.atan(math.sinh(math.pi * (1.0 - 2.0 * y / n)))), x / n * 360.0 - 180.0


def wx_window(g):
    """the map window around the place: 512 px, moved in steps of WX_SNAP (the history stays when the place moves a bit)"""
    lat, lon = float(g[0]), float(g[1])
    x, y = wx_world(lat, lon)
    cx, cy = round(x / WX_SNAP) * WX_SNAP, round(y / WX_SNAP) * WX_SNAP
    x0, y0 = int(cx - WX_SIZE // 2), int(cy - WX_SIZE // 2)
    n = 256.0 * 2 ** WX_Z
    return {"z": WX_Z, "x0": x0, "y0": y0, "size": WX_SIZE, "key": "%d_%d_%d" % (WX_Z, x0, y0), "lat": round(lat, 3), "lon": round(lon, 3),
            "px": round(x - x0, 1), "py": round(y - y0, 1), "kmpx": 40075.016 * math.cos(math.radians(lat)) / n}


# ---- 5.3.0 (Besitzer 18.12.2026, «Schweizer Karte als Grundkarte»): liegt der Mittelpunkt des Ausschnitts in der Schweiz und ist die
# Offline-Karte (639zzq) geladen, zeigt die Seite die Schweizer Karte (MapLibre im Browser, kqBg) unter den Wetterschichten; sonst NASA.
# The border of Switzerland + Liechtenstein with ~4 km margin = the region of the offline map (werkzeuge/karten/schweiz.geojson,
# Natural Earth 10m, public domain): inside it the map package has its tiles.
WX_CH_RAND = tuple(tuple(float(v) for v in p.split(",")) for p in (
    "5.932,46.164 5.911,46.192 5.926,46.241 6.055,46.283 6.09,46.36 5.97,46.412 6.022,46.446 6.02,46.477 6.085,46.552 6.074,46.597 "
    "6.248,46.716 6.384,46.78 6.374,46.798 6.406,46.868 6.384,46.908 6.412,46.975 6.636,47.051 6.627,47.066 6.704,47.13 6.702,47.152 "
    "6.759,47.166 6.912,47.268 6.928,47.318 6.807,47.31 6.836,47.387 6.887,47.434 6.889,47.46 6.937,47.467 6.925,47.52 7.01,47.54 "
    "7.257,47.534 7.217,47.47 7.246,47.46 7.375,47.471 7.374,47.523 7.392,47.526 7.378,47.53 7.509,47.603 7.632,47.635 7.728,47.642 "
    "7.7,47.587 7.765,47.598 7.808,47.642 7.912,47.627 7.941,47.601 8.039,47.601 8.168,47.655 8.231,47.662 8.304,47.655 8.332,47.626 "
    "8.403,47.621 8.33,47.64 8.353,47.679 8.355,47.721 8.406,47.751 8.441,47.798 8.551,47.841 8.677,47.825 8.701,47.799 8.737,47.795 "
    "8.758,47.761 8.848,47.743 8.926,47.693 9.013,47.719 9.201,47.71 9.58,47.564 9.606,47.516 9.691,47.475 9.689,47.398 9.58,47.27 "
    "9.599,47.258 9.587,47.234 9.602,47.19 9.64,47.155 9.655,47.098 9.903,47.047 9.914,46.952 10.129,46.887 10.176,46.9 10.215,46.961 "
    "10.263,46.964 10.319,47.019 10.373,47.037 10.398,47.033 10.493,46.96 10.506,46.919 10.487,46.821 10.463,46.785 10.472,46.743 "
    "10.426,46.677 10.491,46.651 10.507,46.611 10.494,46.534 10.464,46.5 10.298,46.508 10.205,46.541 10.189,46.585 10.116,46.571 "
    "10.071,46.514 10.071,46.498 10.108,46.481 10.093,46.462 10.159,46.449 10.185,46.408 10.168,46.359 10.138,46.335 10.208,46.263 "
    "10.172,46.211 10.131,46.193 10.004,46.181 10.002,46.231 9.942,46.276 9.931,46.327 9.914,46.331 9.748,46.301 9.714,46.261 "
    "9.68,46.252 9.523,46.261 9.411,46.35 9.402,46.43 9.36,46.432 9.317,46.46 9.291,46.456 9.316,46.328 9.306,46.292 9.242,46.19 "
    "9.189,46.14 9.114,46.105 9.104,46.052 9.048,46.017 9.068,45.979 9.039,45.961 9.078,45.947 9.106,45.907 9.096,45.865 9.015,45.779 "
    "8.938,45.794 8.846,45.774 8.873,45.871 8.84,45.921 8.779,45.943 8.698,45.946 8.77,46.053 8.669,46.056 8.58,46.088 8.492,46.172 "
    "8.41,46.205 8.383,46.275 8.405,46.411 8.337,46.399 8.338,46.376 8.304,46.337 8.215,46.276 8.137,46.253 8.169,46.211 8.173,46.149 "
    "8.139,46.097 8.056,46.058 8.048,46.011 8.01,45.967 7.912,45.944 7.905,45.901 7.838,45.874 7.705,45.885 7.668,45.894 7.632,45.928 "
    "7.547,45.943 7.521,45.918 7.408,45.878 7.29,45.873 7.192,45.841 7.118,45.836 7.047,45.855 6.994,45.896 6.954,45.967 6.896,46.013 "
    "6.848,46.006 6.814,46.03 6.717,45.996 6.8,46.09 6.748,46.098 6.723,46.147 6.777,46.268 6.703,46.339 6.737,46.393 6.61,46.416 "
    "6.494,46.41 6.41,46.37 6.317,46.357 6.26,46.312 6.31,46.295 6.326,46.223 6.276,46.186 6.109,46.096 6.068,46.109 5.994,46.102 "
    "5.86,46.046 "
    ).split())


def wx_in_ch(lat, lon):
    """the point is inside WX_CH_RAND (ray casting)"""
    lat, lon = float(lat), float(lon)
    if not (45.7 < lat < 47.9 and 5.8 < lon < 10.6):
        return False
    inside, P = False, WX_CH_RAND
    for i in range(len(P)):
        x1, y1 = P[i]; x2, y2 = P[i - 1]
        if (y1 > lat) != (y2 > lat) and lon < (x2 - x1) * (lat - y1) / (y2 - y1) + x1:
            inside = not inside
    return inside


def wx_ch(win):
    """the Swiss map under the weather layers: the offline map is there (kq_on, 639zzq) and the middle of the window is in Switzerland"""
    try:
        if not win or not kq_on():
            return False
    except Exception:                                      # no part 639zzq / no ZIP: NASA as before
        return False
    la, lo = wx_latlon(win["x0"] + WX_SIZE / 2.0, win["y0"] + WX_SIZE / 2.0)
    return wx_in_ch(la, lo)


def wx_get(url, timeout=20, limit=8 << 20):
    req = urllib.request.Request(url, headers={"User-Agent": WX_UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        ct = r.headers.get("Content-Type", "")
        data = r.read(limit + 1)
    if len(data) > limit:
        raise ValueError("answer too big")
    return data, ct


def wx_write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "wb") as f:
        f.write(data)
    os.replace(tmp, path)


def wx_tile(url, alpha):
    """one map tile as a picture (BGRA with alpha); 404 / 204 = an empty tile (None)"""
    try:
        b, _ct = wx_get(url, 15, 2 << 20)
    except urllib.error.HTTPError as e:
        if e.code in (404, 204):
            return None
        raise
    if not b:
        return None
    im = cv2.imdecode(np.frombuffer(b, np.uint8), cv2.IMREAD_UNCHANGED if alpha else cv2.IMREAD_COLOR)
    if im is None:
        raise ValueError("no picture")
    if alpha:
        if im.ndim == 2:
            im = cv2.cvtColor(im, cv2.COLOR_GRAY2BGRA)
        elif im.shape[2] == 3:
            im = cv2.cvtColor(im, cv2.COLOR_BGR2BGRA)
    elif im.ndim == 2:
        im = cv2.cvtColor(im, cv2.COLOR_GRAY2BGR)
    return im


def wx_stitch(win, fn, alpha):
    """the tiles (z = WX_Z) under the window side by side, cut to WX_SIZE × WX_SIZE"""
    ch = 4 if alpha else 3
    tx0, ty0 = win["x0"] // 256, win["y0"] // 256
    tx1, ty1 = (win["x0"] + WX_SIZE - 1) // 256, (win["y0"] + WX_SIZE - 1) // 256
    can = np.zeros(((ty1 - ty0 + 1) * 256, (tx1 - tx0 + 1) * 256, ch), np.uint8)
    n = 2 ** WX_Z
    for ty in range(ty0, ty1 + 1):
        for tx in range(tx0, tx1 + 1):
            if not 0 <= ty < n:
                continue
            im = fn(tx % n, ty)
            if im is not None:
                if im.shape[:2] != (256, 256):
                    im = cv2.resize(im, (256, 256), interpolation=cv2.INTER_AREA)
                can[(ty - ty0) * 256:(ty - ty0 + 1) * 256, (tx - tx0) * 256:(tx - tx0 + 1) * 256] = im[:, :, :ch]
            if WX_PAUSE:
                time.sleep(WX_PAUSE)
    ox, oy = win["x0"] - tx0 * 256, win["y0"] - ty0 * 256
    return np.ascontiguousarray(can[oy:oy + WX_SIZE, ox:ox + WX_SIZE])


def wx_blend(base, over):
    a = over[:, :, 3:4].astype(np.float32) / 255.0
    return (base.astype(np.float32) * (1.0 - a) + over[:, :, :3].astype(np.float32) * a).astype(np.uint8)


def wx_base(win):
    """the ground map of the window (NASA GIBS Blue Marble + borders / coasts), once per window: basis.jpg + linien.png"""
    d = os.path.join(wx_dir(), win["key"])
    f = os.path.join(d, "basis.jpg")
    if os.path.isfile(f):
        return f
    base = wx_stitch(win, lambda x, y: wx_tile(WX_URL["base"].format(z=WX_Z, x=x, y=y), False), False)
    try:
        lines = wx_stitch(win, lambda x, y: wx_tile(WX_URL["lines"].format(z=WX_Z, x=x, y=y), True), True)
        wx_write(os.path.join(d, "linien.png"), cv2.imencode(".png", lines)[1].tobytes())
        base = wx_blend(base, lines)
    except Exception as e:
        log_event("sys", f"Weather: borders of the map: {e}"[:160])
    wx_write(f, cv2.imencode(".jpg", base, [cv2.IMWRITE_JPEG_QUALITY, 85])[1].tobytes())
    WX["base_img"] = None
    return f


def wx_base_img(win):
    b = WX.get("base_img")
    if b is not None and b[0] == win["key"]:
        return b[1]
    im = cv2.imread(os.path.join(wx_dir(), win["key"], "basis.jpg"))
    if im is None:
        im = np.zeros((WX_SIZE, WX_SIZE, 3), np.uint8)
    WX["base_img"] = (win["key"], im)
    return im


def wx_thumb(win, kind, t, im):
    """the small picture (128 px JPEG) for the time line: radar over the ground map, the satellite as it is"""
    if kind == "radar":
        im = wx_blend(wx_base_img(win), im)
    small = cv2.resize(im[:, :, :3], (WX_THUMB, WX_THUMB), interpolation=cv2.INTER_AREA)
    wx_write(os.path.join(wx_dir(), win["key"], "mini-" + kind, "%d.jpg" % t), cv2.imencode(".jpg", small, [cv2.IMWRITE_JPEG_QUALITY, 75])[1].tobytes())


def wx_rain_dist(win, im):
    """km from the place to the next rain on the radar picture (None = no rain in the window)"""
    ys, xs = np.nonzero(im[:, :, 3] >= 96)
    if not len(xs):
        return None
    d2 = (xs.astype(np.float32) - win["px"]) ** 2 + (ys.astype(np.float32) - win["py"]) ** 2
    return round(float(np.sqrt(d2.min())) * win["kmpx"], 1)


def wx_radar(win):
    """the new radar frames of RainViewer (2 h back, every 10 min) - only the ones not stored yet"""
    b, _ct = wx_get(WX_URL["rv"], 15, 1 << 20)
    j = json.loads(b.decode("utf-8"))
    host = str(j.get("host") or "")
    if not re.match(r"^https://[A-Za-z0-9.\-]+(:\d+)?$", host) and not (host.startswith("http://127.0.0.1:") and WX.get("test")):
        raise ValueError("radar: unknown host")
    d = os.path.join(wx_dir(), win["key"], "radar")
    have = set(os.listdir(d)) if os.path.isdir(d) else set()
    new = 0
    for fr in ((j.get("radar") or {}).get("past") or [])[-13:]:
        try:
            t = int(fr.get("time") or 0)
        except (TypeError, ValueError, AttributeError):
            continue
        path = str(fr.get("path") or "")
        if t <= 0 or not re.match(r"^/[A-Za-z0-9/_\-]{1,80}$", path) or ".." in path or ("%d.png" % t) in have:
            continue
        im = wx_stitch(win, lambda x, y: wx_tile("%s%s/256/%d/%d/%d/2/1_0.png" % (host, path, WX_Z, x, y), True), True)
        wx_write(os.path.join(d, "%d.png" % t), cv2.imencode(".png", im)[1].tobytes())
        wx_thumb(win, "radar", t, im)
        with WX["lock"]:
            WX["rain"].append((t, wx_rain_dist(win, im)))
        new += 1
    return new


def wx_bbox(win):
    """the window in metres (EPSG:3857) for the WMS of the satellite"""
    R = 6378137.0
    m = 2 * math.pi * R / (256.0 * 2 ** WX_Z)
    return (win["x0"] * m - math.pi * R, math.pi * R - (win["y0"] + WX_SIZE) * m, (win["x0"] + WX_SIZE) * m - math.pi * R, math.pi * R - win["y0"] * m)


def wx_iso_epoch(v):
    """an ISO time of the WMS («2026-12-15T18:10:00.000Z») -> epoch (UTC), None if not such a time"""
    m = _WX_ISO.match(str(v or "").strip())
    if not m:
        return None
    import calendar
    try:
        return calendar.timegm(datetime(*(int(x or 0) for x in m.groups())).timetuple())
    except ValueError:
        return None


def wx_sat_newest(cfg, now=None):
    """the time of the newest satellite picture of the layer (WMS GetCapabilities of only this layer, «time» dimension):
    (epoch, ISO text as the server writes it) or None (no time dimension / not reachable).
    4.98.0 (owner 15.12.2026: «immer das gleiche Satellitenbild»): GetMap WITHOUT «TIME» gave the default picture of the server -
    on EUMETView always the same one (default time / cache of the same URL) - and MoveEye stored it again under the time of the
    request. Now: ask which picture is the newest, fetch exactly that one (TIME=...) and store it under ITS time."""
    now = time.time() if now is None else now
    lay = cfg["sat_layer"]
    if ":" not in lay or not WX_URL["sat"].endswith("/wms"):
        return None
    ws, name = lay.split(":", 1)
    url = WX_URL["sat"][:-4] + "/" + urllib.parse.quote(ws) + "/" + urllib.parse.quote(name) + "/ows?" + urllib.parse.urlencode(
        {"service": "WMS", "version": "1.3.0", "request": "GetCapabilities"})
    req = urllib.request.Request(url, headers={"User-Agent": WX_UA})
    with urllib.request.urlopen(req, timeout=20) as r:
        txt = r.read(3 << 20).decode("utf-8", "replace")    # a long list of times: the first 3 MB are enough (the default is in the tag)
    best = None
    for m in re.finditer(r"<Dimension\b([^>]*)>([^<]*)", txt):
        head, body = m.group(1), m.group(2)
        if not re.search(r"""name\s*=\s*["']time["']""", head, re.I):
            continue
        cand = []
        d = re.search(r"""default\s*=\s*["']([^"']+)["']""", head)
        if d:
            cand.append(d.group(1))
        items = [x.strip() for x in body.split(",") if x.strip()]
        if items:
            last = items[-1].split("/")
            cand.append(last[1] if len(last) >= 2 else last[0])
        for c in cand:
            e = wx_iso_epoch(c)
            if e is not None and e <= now + 3600 and (best is None or e > best[0]):
                best = (e, c.strip())
    return best


def wx_sat(win, cfg, now=None):
    """the newest satellite picture (EUMETView WMS, Meteosat) of the window, the borders of the ground map on top.
    With the time of the picture (wx_sat_newest): fetched only when it is new, stored under its own time. Without (old server,
    other layer): as before, but stored only when the picture is really different (md5 also after a restart)."""
    now = time.time() if now is None else now
    d = os.path.join(wx_dir(), win["key"], "sat")
    try:
        newest = wx_sat_newest(cfg, now)
    except Exception as e:
        newest = None
        log_event("sys", f"Weather: satellite times: {e}"[:160])
    p = {"service": "WMS", "version": "1.3.0", "request": "GetMap", "layers": cfg["sat_layer"], "styles": "",
         "format": "image/jpeg", "crs": "EPSG:3857", "bbox": "%.1f,%.1f,%.1f,%.1f" % wx_bbox(win), "width": WX_SIZE, "height": WX_SIZE}
    if newest:
        t = int(newest[0])
        WX["sat_time"] = newest[1]
        if os.path.isfile(os.path.join(d, "%d.jpg" % t)):
            return 0                                      # this picture is stored already - nothing new on the server
        p["time"] = newest[1]
    b, ct = wx_get(WX_URL["sat"] + "?" + urllib.parse.urlencode(p), 30, 4 << 20)
    if "image" not in ct.lower():
        raise ValueError("satellite: " + re.sub(r"<[^>]+>|\s+", " ", b[:400].decode("utf-8", "replace")).strip()[:120])
    md5 = hashlib.md5(b).hexdigest()
    mf = os.path.join(d, "letztes.md5")
    if not newest:
        if not WX["sat_md5"]:
            try:
                with open(mf, encoding="ascii") as f:
                    WX["sat_md5"] = f.read(40).strip()
            except OSError:
                pass
        if md5 == WX["sat_md5"]:
            return 0                                      # the same picture as before - nothing new
        t = int(now // 900 * 900)
    im = cv2.imdecode(np.frombuffer(b, np.uint8), cv2.IMREAD_COLOR)
    if im is None:
        raise ValueError("satellite: no picture")
    if im.shape[:2] != (WX_SIZE, WX_SIZE):
        im = cv2.resize(im, (WX_SIZE, WX_SIZE))
    ln = cv2.imread(os.path.join(wx_dir(), win["key"], "linien.png"), cv2.IMREAD_UNCHANGED)
    if ln is not None and ln.ndim == 3 and ln.shape[2] == 4 and ln.shape[:2] == im.shape[:2]:
        im = wx_blend(im, ln)
    wx_write(os.path.join(d, "%d.jpg" % t), cv2.imencode(".jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 82])[1].tobytes())
    wx_thumb(win, "sat", t, im)
    WX["sat_md5"] = md5
    wx_write(mf, md5.encode("ascii"))
    return 1


# 19.12.2026 (Besitzer, Codewort 16:37: Regen der Zukunft feiner, «etwa alle 35 km»): the grid of the map over the window - was 5 × 5
# (about 60 km); 8 × 8 = about 37 km. Wind, temperature and the future share this one request (the page reads «n» from the data).
WX_N = 8


def wx_hourly(win, g):
    """Open-Meteo once per hour: the forecast of the place (7 days) and the wind + the temperature (4.98.0, the same request -
    no extra one) of 5 × 5 points of the window"""
    lat, lon = round(float(g[0]), 2), round(float(g[1]), 2)
    q = urllib.parse.urlencode({"latitude": "%.2f" % lat, "longitude": "%.2f" % lon, "timezone": "auto", "forecast_days": 7,
                                "hourly": "temperature_2m,precipitation,precipitation_probability,wind_gusts_10m,weather_code,cape",
                                "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,wind_gusts_10m_max"})
    b, _ct = wx_get(WX_URL["om"] + "?" + q, 20, 2 << 20)
    fc = json.loads(b.decode("utf-8"))
    if not isinstance(fc, dict) or not isinstance(fc.get("hourly"), dict):
        raise ValueError("forecast: unexpected answer")
    fc["got"] = int(time.time())
    wx_write(os.path.join(wx_dir(), "vorhersage.json"), json.dumps(fc, separators=(",", ":")).encode())
    WX["fc"] = fc
    pts = [wx_latlon(win["x0"] + (i + 0.5) * WX_SIZE / float(WX_N), win["y0"] + (k + 0.5) * WX_SIZE / float(WX_N)) for k in range(WX_N) for i in range(WX_N)]
    q = urllib.parse.urlencode({"latitude": ",".join("%.2f" % p[0] for p in pts), "longitude": ",".join("%.2f" % p[1] for p in pts),
                                "current": "wind_speed_10m,wind_direction_10m,temperature_2m", "wind_speed_unit": "kmh", "timezone": "UTC",
                                "hourly": WX_FUT_FIELDS, "forecast_hours": WX_FUT_H + 2})   # 19.12.2026: the future of the map, same request
    b, _ct = wx_get(WX_URL["om"] + "?" + q, 25, 4 << 20)
    jj = json.loads(b.decode("utf-8"))
    jj = jj if isinstance(jj, list) else [jj]
    if len(jj) != WX_N * WX_N:
        raise ValueError("wind: %d points" % len(jj))
    try:
        fut = wx_future_parse(jj)
        if fut:
            try:                                            # 19.12.2026 (Besitzer): the first hours sharper - rain every 15 min, finer grid
                q = wx_fine(win)
                if q:
                    fut["q"] = q
            except Exception as e:                          # extra: without it the hourly forecast stays
                log_event("sys", f"Weather: fine forecast: {e}"[:160])
            wx_write(os.path.join(wx_dir(), win["key"], "zukunft.json"), json.dumps(fut, separators=(",", ":")).encode())
    except Exception as e:                                  # the future is extra: wind + temperature of now stay
        log_event("sys", f"Weather: forecast map: {e}"[:160])
    s = [round(float((x.get("current") or {}).get("wind_speed_10m") or 0.0), 1) for x in jj]
    dr = [round(float((x.get("current") or {}).get("wind_direction_10m") or 0.0)) for x in jj]
    t = int(time.time() // 3600 * 3600)
    wx_write(os.path.join(wx_dir(), win["key"], "wind", "%d.json" % t), json.dumps({"t": t, "n": WX_N, "s": s, "d": dr}).encode())
    c = [(x.get("current") or {}).get("temperature_2m") for x in jj]
    c = [round(float(v), 1) if isinstance(v, (int, float)) and math.isfinite(v) else None for v in c]
    if sum(v is not None for v in c) > WX_N * WX_N // 2:                # the temperature map (4.98.0): only with most of the points
        wx_write(os.path.join(wx_dir(), win["key"], "temp", "%d.json" % t), json.dumps({"t": t, "n": WX_N, "c": c}).encode())
    return 1


# ---- Vorhersage auf der Karte (Besitzer 19.12.2026, Variante A: «Zeitleiste über jetzt hinaus») -------------------------------------
# The time line of every map goes on after «now»: the hours of the weather model of Open-Meteo for the same 5 × 5 points as the wind
# (the SAME hourly request - no extra one): rain (precipitation, mm in the hour), temperature, wind, cloud cover (the «satellite» of
# the future: only the cloud cover of the model, labelled so). Up to 3 days, stored in <window>/zukunft.json (offline: the last one,
# the page says «offline»). The radar nowcast of RainViewer is not free any more since 1.1.2026 - not used.
WX_FUT_H = 72
WX_FUT_FIELDS = "temperature_2m,precipitation,wind_speed_10m,wind_direction_10m,cloud_cover"
WX_FUT_KEYS = (("c", "temperature_2m", 1), ("s", "wind_speed_10m", 1), ("d", "wind_direction_10m", 0), ("p", "precipitation", 2),
               ("k", "cloud_cover", 0))


def wx_future_parse(jj, now=None):
    """the hours after now of the 25 points (the «hourly» part of the wind request, times in UTC) ->
    {"got", "n": 5, "h": [{"t", "c", "s", "d", "p", "k"}]} (lists of 25, None = no value) or None (no hours)"""
    import calendar
    now = time.time() if now is None else now
    H = [(x.get("hourly") or {}) if isinstance(x, dict) else {} for x in (jj or [])]
    if len(H) != WX_N * WX_N or not isinstance(H[0].get("time"), list):
        return None

    def num(h, name, i, nd):
        v = h.get(name)
        v = v[i] if isinstance(v, list) and i < len(v) else None
        return round(float(v), nd) if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) else None
    hours = []
    for i, ts in enumerate(H[0]["time"][:WX_FUT_H + 6]):
        try:
            e = calendar.timegm(datetime.strptime(str(ts)[:16], "%Y-%m-%dT%H:%M").timetuple())
        except ValueError:
            continue
        if e <= now or e > now + WX_FUT_H * 3600:
            continue
        row = {"t": e}
        for k, name, nd in WX_FUT_KEYS:
            row[k] = [num(h, name, i, nd) for h in H]
        if any(sum(v is not None for v in row[k]) > WX_N * WX_N // 4 for k, _n, _d in WX_FUT_KEYS):
            hours.append(row)
    return {"got": int(now), "n": WX_N, "h": hours} if hours else None


# ---- 19.12.2026 (Besitzer, Codewort 17:20): «mindestens die ersten Stunden … etwas genauer, dass es mit der Zeit etwas unschärfer wird» --
# The first WX_FINE_H hours of the rain come every 15 min (Open-Meteo «minutely_15», in Central Europe from ICON-D2, 2 km) on a finer
# grid (WX_NF × WX_NF, about 25 km instead of about 37 km); after that the hourly 8 × 8 forecast as before. Only rain (the radar tab):
# temperature, wind and cloud cover stay hourly. One more request per hour (WX_NF² points - the free quota of Open-Meteo counts points).
WX_NF = 12
WX_FINE_H = 6


def wx_fine(win, now=None):
    """the rain of the next WX_FINE_H hours every 15 min on the fine grid -> {"n": WX_NF, "h": [{"t", "p": [mm/h …]}]} or None"""
    import calendar
    now = time.time() if now is None else now
    pts = [wx_latlon(win["x0"] + (i + 0.5) * WX_SIZE / float(WX_NF), win["y0"] + (k + 0.5) * WX_SIZE / float(WX_NF)) for k in range(WX_NF) for i in range(WX_NF)]
    q = urllib.parse.urlencode({"latitude": ",".join("%.2f" % p[0] for p in pts), "longitude": ",".join("%.2f" % p[1] for p in pts),
                                "minutely_15": "precipitation", "forecast_minutely_15": WX_FINE_H * 4 + 2, "timezone": "UTC"})
    b, _ct = wx_get(WX_URL["om"] + "?" + q, 25, 4 << 20)
    jj = json.loads(b.decode("utf-8"))
    jj = jj if isinstance(jj, list) else [jj]
    if len(jj) != WX_NF * WX_NF:
        raise ValueError("fine: %d points" % len(jj))
    M = [(x.get("minutely_15") or {}) if isinstance(x, dict) else {} for x in jj]
    if not isinstance(M[0].get("time"), list):
        return None
    out = []
    for i, ts in enumerate(M[0]["time"]):
        try:
            e = calendar.timegm(datetime.strptime(str(ts)[:16], "%Y-%m-%dT%H:%M").timetuple())
        except ValueError:
            continue
        if e <= now or e > now + WX_FINE_H * 3600:
            continue
        row = []
        for m in M:
            v = m.get("precipitation")
            v = v[i] if isinstance(v, list) and i < len(v) else None
            row.append(round(float(v) * 4.0, 2) if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) else None)   # mm in 15 min -> mm/h
        if sum(v is not None for v in row) > WX_NF * WX_NF // 2:
            out.append({"t": e, "p": row})
    return {"n": WX_NF, "h": out} if out else None


def wx_future(key):
    """the stored forecast of the map (zukunft.json of the window), read again only when the file changed; None = none"""
    p = os.path.join(wx_dir(), key, "zukunft.json")
    try:
        mt = os.path.getmtime(p)
    except OSError:
        return None
    c = WX.get("fut")
    if c and c[0] == key and c[1] == mt:
        return c[2]
    try:
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
        if not isinstance(d, dict) or not isinstance(d.get("h"), list):
            d = None
    except (OSError, ValueError):
        d = None
    WX["fut"] = (key, mt, d)
    return d


# ---- 5.1.0 (Besitzer 16.12.2026: «auf der Wetterkarte möchte ich zoomen können», «Ja, bei allen Karten», Variante B) --------------
# Zoom happens in the browser (pinch, double tap, «⤢»). Sharper data only where a service has them and only when the user really
# zooms in (the page asks, never the background thread): temperature + wind from Open-Meteo with WX_DETAIL_N × WX_DETAIL_N points in
# the visible part, all hours of the chosen period in ONE request (playing goes on without further loads). Radar (RainViewer: zoom 7
# is the most there is), satellite (Meteosat about 1-2 km per pixel, the map shows 0.8 km already) and the ground map (Blue Marble
# level 8): only enlarged. Cache: the same snapped part (1/32 of the window) and hours = no new request (30 min).
WX_DETAIL_N = 6
WX_DETAIL_SNAP = 32
WX_DETAIL_TTL = 1800
WX_DETAIL_MAX = 30                      # external requests per hour at most (a guard against a stuck page)
WX_DETAIL = {"cache": {}, "calls": deque(maxlen=WX_DETAIL_MAX), "lock": threading.Lock()}


def wx_detail_area(a):
    """the asked part of the window «x0,y0,x1,y1» (0..1) snapped outwards to 1/32 -> tuple, None if invalid or not zoomed (> 0.75)"""
    try:
        v = [float(x) for x in str(a or "").split(",")]
    except ValueError:
        return None
    if len(v) != 4 or not all(math.isfinite(x) for x in v):
        return None
    x0, y0, x1, y1 = (max(0.0, min(1.0, x)) for x in v)
    g = float(WX_DETAIL_SNAP)
    x0, y0, x1, y1 = math.floor(x0 * g) / g, math.floor(y0 * g) / g, math.ceil(x1 * g) / g, math.ceil(y1 * g) / g
    if x1 - x0 < 1.0 / g or y1 - y0 < 1.0 / g or max(x1 - x0, y1 - y0) > 0.75:
        return None
    return (round(x0, 5), round(y0, 5), round(x1, 5), round(y1, 5))


def wx_detail(area, t0, t1, now=None):
    """temperature + wind of WX_DETAIL_N² points in the part «area» of the window, hourly from t0 to t1 (epoch, UTC hours) ->
    {"a": [x0, y0, x1, y1], "n": N, "h": [{"t", "c", "s", "d"}]}; raises ValueError (not on, no window, too many requests)"""
    import calendar
    now = time.time() if now is None else now
    if not wx_cfg()["on"]:
        raise ValueError("off")
    win = WX.get("win")
    if not win:
        g = gps_now()
        win = wx_window(g) if g else None
    if not win or not area:
        raise ValueError("no window")
    t0, t1 = int(t0) // 3600 * 3600, int(t1) // 3600 * 3600
    if t1 < t0 or t1 - t0 > 15 * 86400 or t1 > now + (WX_FUT_H + 3) * 3600:     # 19.12.2026: also the hours of the forecast
        raise ValueError("hours")
    key = (win["key"], area, t0, t1)
    with WX_DETAIL["lock"]:
        c = WX_DETAIL["cache"].get(key)
        if c and now - c[0] < WX_DETAIL_TTL:
            return c[1]
        calls = WX_DETAIL["calls"]
        if len(calls) >= WX_DETAIL_MAX and now - calls[0] < 3600:
            raise ValueError("too many requests")
        calls.append(now)
    n = WX_DETAIL_N
    x0, y0, x1, y1 = area
    pts = [wx_latlon(win["x0"] + (x0 + (i + 0.5) / n * (x1 - x0)) * WX_SIZE, win["y0"] + (y0 + (k + 0.5) / n * (y1 - y0)) * WX_SIZE)
           for k in range(n) for i in range(n)]
    iso = lambda e: datetime.utcfromtimestamp(e).strftime("%Y-%m-%dT%H:%M")
    q = urllib.parse.urlencode({"latitude": ",".join("%.3f" % p[0] for p in pts), "longitude": ",".join("%.3f" % p[1] for p in pts),
                                "hourly": "temperature_2m,wind_speed_10m,wind_direction_10m", "wind_speed_unit": "kmh", "timezone": "UTC",
                                "start_hour": iso(t0), "end_hour": iso(t1)})
    b, _ct = wx_get(WX_URL["om"] + "?" + q, 25, 4 << 20)
    jj = json.loads(b.decode("utf-8"))
    jj = jj if isinstance(jj, list) else [jj]
    if len(jj) != n * n:
        raise ValueError("detail: %d points" % len(jj))
    H = [(x.get("hourly") or {}) for x in jj]
    hours = []
    for i, ts in enumerate(H[0].get("time") or []):
        try:
            e = calendar.timegm(datetime.strptime(str(ts)[:16], "%Y-%m-%dT%H:%M").timetuple())
        except ValueError:
            continue

        def col(name, nd):
            out = []
            for h in H:
                v = (h.get(name) or [None] * (i + 1))
                v = v[i] if i < len(v) else None
                out.append(round(float(v), nd) if isinstance(v, (int, float)) and math.isfinite(v) else None)
            return out
        hours.append({"t": e, "c": col("temperature_2m", 1), "s": col("wind_speed_10m", 1), "d": col("wind_direction_10m", 0)})
    ans = {"a": list(area), "n": n, "h": hours}
    with WX_DETAIL["lock"]:
        C = WX_DETAIL["cache"]
        for k in [k for k, v in C.items() if now - v[0] >= WX_DETAIL_TTL]:
            C.pop(k, None)
        while len(C) >= 40:
            C.pop(next(iter(C)))
        C[key] = (now, ans)
    return ans


def wx_fc():
    if WX["fc"] is None:
        try:
            with open(os.path.join(wx_dir(), "vorhersage.json"), encoding="utf-8") as f:
                WX["fc"] = json.load(f)
        except (OSError, ValueError):
            WX["fc"] = {}
    return WX["fc"] or {}


def wx_hours(fc, now, ahead_h):
    """the hours of the forecast from now to now + ahead_h: [(epoch, {field: value})]"""
    import calendar
    h = fc.get("hourly") or {}
    off = int(fc.get("utc_offset_seconds") or 0)
    out = []
    for i, ts in enumerate(h.get("time") or []):
        try:
            e = calendar.timegm(datetime.strptime(str(ts)[:16], "%Y-%m-%dT%H:%M").timetuple()) - off
        except ValueError:
            continue
        if now - 1800 <= e <= now + ahead_h * 3600:
            out.append((e, {k: (v[i] if isinstance(v, list) and i < len(v) else None) for k, v in h.items() if k != "time"}))
    return out


def wx_hhmm(e):
    return datetime.fromtimestamp(e).strftime("%H:%M")


def wx_check(cfg, now=None):
    """the warnings that apply now: [(kind, once-key, text)] - the cooldown is in wx_warn"""
    now = time.time() if now is None else now
    out = []
    fc = wx_fc()
    if cfg["thunder"] and fc:
        for e, r in wx_hours(fc, now, cfg["thunder_h"]):
            code, cape, pp = r.get("weather_code"), r.get("cape"), r.get("precipitation_probability")
            if code in (95, 96, 99) or (isinstance(cape, (int, float)) and cape >= cfg["cape"] and (pp is None or pp >= 40)):
                out.append(("thunder", "thunder:%d" % e, tr("Thunderstorm possible from") + " " + wx_hhmm(e) + " (" + tr("forecast") + ") – "
                            + tr("secure the awning and the tent in time.")))
                break
    if cfg["frost"] and fc:
        hrs = [(e, r.get("temperature_2m")) for e, r in wx_hours(fc, now, 24) if isinstance(r.get("temperature_2m"), (int, float))]
        if hrs:
            e, v = min(hrs, key=lambda x: x[1])
            if v <= cfg["frost_c"]:
                out.append(("frost", "frost:" + datetime.fromtimestamp(e).strftime("%Y-%m-%d"),
                            tr("Frost expected") + ": %.0f °C " % v + tr("at") + " " + wx_hhmm(e) + " – " + tr("protect water and the battery from the cold.")))
            e, v = max(hrs, key=lambda x: x[1])
            if v >= cfg["heat_c"]:
                out.append(("heat", "heat:" + datetime.fromtimestamp(e).strftime("%Y-%m-%d"),
                            tr("Heat expected") + ": %.0f °C " % v + tr("at") + " " + wx_hhmm(e) + " – " + tr("shade for the device and enough to drink.")))
    if cfg["rain"]:
        with WX["lock"]:
            R = sorted(WX["rain"])
        if R and now - R[-1][0] <= 1800:
            t1, d1 = R[-1]
            if d1 is not None and 2.0 < d1 <= cfg["rain_km"]:
                old = [(t, d) for t, d in R if 1200 <= t1 - t <= 3600]
                came = [(t, d) for t, d in old if d is None or d > d1 + 3.0]
                if came:
                    eta = ""
                    near = [(t, d) for t, d in came if d is not None]
                    if near:
                        t0, d0 = max(near)
                        v = (d0 - d1) / max(60.0, t1 - t0)            # km per s
                        if v > 0:
                            eta = " – " + tr("in about") + " %d " % max(5, round(d1 / v / 60.0 / 5.0) * 5) + tr("min")
                    out.append(("rain", "", tr("Rain is coming closer") + ": %.0f km" % d1 + eta + " (" + tr("rain radar") + ")"))
    return out


def wx_warn(kind, key, text, cfg, test=False, now=None):
    """one push «WETTERWARNUNG»: per kind at most once in cool_h hours, a key (thunder hour, frost day) only once"""
    now = time.time() if now is None else now
    if not test:
        if now - WX["cool"].get(kind, 0.0) < cfg["cool_h"] * 3600 or (key and key in WX["once"]):
            return False
        WX["cool"][kind] = now
        if key:
            WX["once"] = {k: v for k, v in WX["once"].items() if now - v < 3 * 86400}
            WX["once"][key] = now
    WX["warns"].appendleft({"t": int(now), "kind": kind, "text": text, "test": bool(test)})
    log_event("sys", "WEATHER WARNING: " + ("[Test] " if test else "") + text)
    w = WATCH_REF["w"]
    if w is None:
        return False
    return bool(w.notifier.info(text, title="{name}: " + ("[Test] " if test else "") + tr("WEATHER WARNING")))


def wx_frames(key, kind):
    d = os.path.join(wx_dir(), key, kind)
    out = []
    try:
        for n in os.listdir(d):
            m = _WX_NAME.match(n)
            if m:
                out.append(int(m.group(1)))
    except OSError:
        pass
    return sorted(out)


def wx_tidy(cfg, now=None):
    """older than «days» days away, then the oldest until the folder is below «mb» MB; other windows when they are empty"""
    now = time.time() if now is None else now
    root = wx_dir()
    cur = (WX.get("win") or {}).get("key")
    files, total = [], 0
    for dp, _dn, fn in os.walk(root):
        for n in fn:
            p = os.path.join(dp, n)
            try:
                st = os.stat(p)
            except OSError:
                continue
            total += st.st_size
            m = _WX_NAME.match(n)
            if m and os.path.basename(dp) in WX_KINDS + ("mini-radar", "mini-sat"):
                files.append((int(m.group(1)), st.st_size, p))
            elif n.endswith(".tmp") and now - st.st_mtime > 3600:
                files.append((0, st.st_size, p))
    files.sort()
    cut, lim, gone = now - cfg["days"] * 86400, cfg["mb"] * 1048576, 0
    for t, sz, p in files:
        if t >= cut and total <= lim:
            break
        try:
            os.remove(p); total -= sz; gone += 1
        except OSError:
            pass
    for k in (os.listdir(root) if os.path.isdir(root) else []):
        p = os.path.join(root, k)
        if k != cur and _WX_KEY.match(k) and os.path.isdir(p) and not any(wx_frames(k, x) for x in WX_KINDS):
            shutil.rmtree(p, ignore_errors=True)
    WX["used"] = (now, total)
    return gone


def wx_cycle(now=None):
    """one round of the background thread: what is due (radar 10 min, satellite 15 min, wind + forecast 60 min), then the warnings"""
    now = time.time() if now is None else now
    cfg = wx_cfg()
    if not cfg["on"] or (globals().get("HOST") or {}).get("on"):
        WX["state"] = "off"; return
    g = gps_now()
    if not g:
        WX["state"] = "no location"; return
    win = wx_window(g)
    if (WX.get("win") or {}).get("key") != win["key"]:
        WX["due"] = {}; WX["sat_md5"] = ""
    WX["win"] = win; WX["state"] = "ok"
    steps = (("base", lambda: wx_base(win)), ("radar", lambda: wx_radar(win)), ("sat", lambda: wx_sat(win, cfg)),
             ("hourly", lambda: wx_hourly(win, g)), ("tidy", lambda: wx_tidy(cfg, now)))
    for k, fn in steps:
        if k == "base" and os.path.isfile(os.path.join(wx_dir(), win["key"], "basis.jpg")):
            continue
        if now < WX["due"].get(k, 0.0):
            continue
        try:
            fn()
            WX["t"][k] = now; WX["err"].pop(k, None)
            WX["due"][k] = now + WX_EVERY.get(k, 600)
        except Exception as e:
            WX["err"][k] = str(e)[:160]
            WX["due"][k] = now + WX_RETRY_S
            if k == "base" and not wx_ch(win):
                break                                       # without the ground map nothing else (no internet?) - 5.3.0: in Switzerland the page has its own map
    for kind, key, text in wx_check(cfg, now):
        wx_warn(kind, key, text, cfg, now=now)


def wx_loop():
    time.sleep(WX_FIRST_S)
    while True:
        try:
            wx_cycle()
        except Exception as e:
            log_event("sys", f"Weather: {e}"[:160])
        WX["kick"].wait(60.0); WX["kick"].clear()


def _wx_waiter():
    """starts once the camera loop object exists (never in the self-test) - like the status box"""
    for _ in range(600):
        time.sleep(1.0)
        if WATCH_REF.get("w") is not None:
            if not WX["started"]:
                WX["started"] = True
                threading.Thread(target=wx_loop, daemon=True, name="weather-maps").start()
            return


if not SELFTEST_MODE:
    threading.Thread(target=_wx_waiter, daemon=True, name="weather-wait").start()


def wx_used_mb():
    t, n = WX["used"]
    if time.time() - t > 120:
        n = 0
        for dp, _dn, fn in os.walk(wx_dir()):
            for x in fn:
                try:
                    n += os.path.getsize(os.path.join(dp, x))
                except OSError:
                    pass
        WX["used"] = (time.time(), n)
    return round(n / 1048576.0, 1)


def wx_fc_small(fc):
    """the forecast for the page: hourly + daily, only the fields the chart needs"""
    if not fc:
        return None
    h, d = fc.get("hourly") or {}, fc.get("daily") or {}
    keep = ("time", "temperature_2m", "precipitation", "precipitation_probability", "wind_gusts_10m", "weather_code", "cape")
    return {"got": fc.get("got"), "tz": fc.get("timezone_abbreviation") or "", "off": fc.get("utc_offset_seconds") or 0,
            "hourly": {k: h.get(k) for k in keep if k in h}, "daily": {k: d.get(k) for k in d}}


def wx_state(role="admin", wind=None, temp=None):
    cfg = wx_cfg()
    g = gps_now()
    win = WX.get("win") or (wx_window(g) if g else None)
    st = {"ok": True, "on": cfg["on"], "state": WX["state"] or ("ok" if g else "no location"), "admin": role == "admin", "now": int(time.time())}
    if win:
        st["win"] = {k: win[k] for k in ("key", "px", "py", "kmpx", "size", "x0", "y0", "z")}
        st["ch"] = wx_ch(win)                               # 5.3.0: the Swiss map under the layers (the page draws it, kqBg)
        st["frames"] = {k: wx_frames(win["key"], k) for k in WX_KINDS}
        st["base"] = os.path.isfile(os.path.join(wx_dir(), win["key"], "basis.jpg"))
        fu = wx_future(win["key"])                          # 19.12.2026: the hours of the forecast (the values: ?zukunft=1)
        st["fut"] = {"got": int(fu.get("got") or 0), "t": [int(h["t"]) for h in fu["h"] if isinstance(h, dict) and isinstance(h.get("t"), int)],
                     "q": [int(h["t"]) for h in ((fu.get("q") or {}).get("h") or []) if isinstance(h, dict) and isinstance(h.get("t"), int)]} if fu else None
        if wind:
            try:
                with open(os.path.join(wx_dir(), win["key"], "wind", "%d.json" % int(wind)), encoding="utf-8") as f:
                    st["wind"] = json.load(f)
            except (OSError, ValueError, TypeError):
                st["wind"] = None
        if temp:
            try:
                with open(os.path.join(wx_dir(), win["key"], "temp", "%d.json" % int(temp)), encoding="utf-8") as f:
                    st["temp"] = json.load(f)
            except (OSError, ValueError, TypeError):
                st["temp"] = None
    st["t"] = {k: int(v) for k, v in WX["t"].items()}
    st["err"] = dict(WX["err"])
    st["fc"] = wx_fc_small(wx_fc())
    st["warns"] = list(WX["warns"])
    st["cape"] = cfg["cape"]
    if role == "admin":
        st["cfg"] = cfg
        st["storm"] = {k: CFG.get(k) for k in WX_STORM_KEYS}
        st["used_mb"] = wx_used_mb()
        w = WATCH_REF["w"]
        try:
            st["push"] = bool(w is not None and w.notifier.configured() and CFG["notify_on"])
        except Exception:
            st["push"] = False
    return st


def wx_set(key, value):
    """one setting of the weather page (administrator) -> (ok, error)"""
    if key in WX_STORM_KEYS:
        return set_cfg(key, value)                         # the storm warning of 280 - its own checks
    if key not in WX_DEF:
        return False, "unknown setting"
    c = dict(CFG.get("wx_cfg") if isinstance(CFG.get("wx_cfg"), dict) else {})
    if isinstance(WX_DEF[key], bool):
        c[key] = bool(value)
    elif key in WX_LIM:
        try:
            v = float(value)
        except (TypeError, ValueError):
            return False, "not a number"
        if not math.isfinite(v):
            return False, "not a number"
        c[key] = int(max(WX_LIM[key][0], min(WX_LIM[key][1], round(v))))
    elif not (isinstance(value, str) and _WX_LAYER.match(value)):
        return False, "invalid value"
    else:
        c[key] = value
    CFG["wx_cfg"] = c
    save_settings()
    if key in ("on", "sat_layer"):
        WX["due"].pop("sat", None); WX["sat_md5"] = ""; WX["kick"].set()
    return True, ""


def wx_do(d):
    a = str((d or {}).get("action") or "")
    if a == "set":
        if d.get("key") == "on" and d.get("value") and not wx_cfg()["on"] and not d.get("confirm"):
            return 400, {"ok": False, "error": "confirm", "state": wx_state()}     # the owner: switching on only after the hint (OK)
        okk, err = wx_set(str(d.get("key") or ""), d.get("value"))
        return (200 if okk else 400), {"ok": okk, "error": err, "state": wx_state()}
    if a == "test":
        sent = wx_warn("test", "", tr("Test: this is how a weather warning looks."), wx_cfg(), test=True)
        return 200, {"ok": True, "sent": sent, "state": wx_state()}
    if a == "now":
        WX["due"] = {}; WX["kick"].set()
        return 200, {"ok": True}
    return 400, {"ok": False, "error": "unknown action"}


def _639zzzzzzzzzzw_routes(app, reply, body):                 # + 639zzzzzzzzzzw: the weather page, its API and its pictures
    from flask import Response, request, g, send_file

    @app.route("/api/wetter", methods=["GET", "POST"])
    def api_wetter():
        role = getattr(g, "role", "admin")
        if request.method == "GET":
            if request.args.get("detail"):                   # 5.1.0: sharper temperature / wind for the zoomed part (only when zoomed)
                area = wx_detail_area(request.args.get("a"))
                try:
                    d = wx_detail(area, int(request.args.get("von") or 0), int(request.args.get("bis") or 0))
                except (ValueError, TypeError) as e:
                    return reply({"ok": False, "error": str(e)[:80]}, 400 if area is None else 503)
                except Exception as e:
                    return reply({"ok": False, "error": "offline: " + str(e)[:80]}, 503)
                r = reply(dict(d, ok=True))
                try:
                    r.headers["Cache-Control"] = "private, max-age=600"
                except Exception:
                    pass
                return r
            if request.args.get("zukunft"):                  # 19.12.2026: the forecast of the map (all hours, once per new «got»)
                win = WX.get("win")
                if not win:
                    gg = gps_now()
                    win = wx_window(gg) if gg else None
                fu = wx_future(win["key"]) if win and wx_cfg()["on"] else None
                return reply(dict(fu, ok=True) if fu else {"ok": False, "error": "no forecast"})
            return reply(wx_state(role, request.args.get("wind"), request.args.get("temp")))
        if role != "admin":
            return reply({"ok": False, "error": "not allowed for your user"}, 403)
        code, ans = wx_do(body())
        return reply(ans, code)

    @app.route("/wetter/bild/<key>/<kind>/<name>")
    def wetter_bild(key, kind, name):
        if not _WX_KEY.match(key) or kind not in ("radar", "sat", "mini-radar", "mini-sat", "basis"):
            return reply({"ok": False, "error": "not found"}, 404)
        if kind == "basis":
            if name not in ("basis.jpg",):
                return reply({"ok": False, "error": "not found"}, 404)
            p = os.path.join(wx_dir(), key, name)
        else:
            m = _WX_NAME.match(name)
            if not m or m.group(2) == "json":
                return reply({"ok": False, "error": "not found"}, 404)
            p = os.path.join(wx_dir(), key, kind, name)
        if not os.path.isfile(p):
            return reply({"ok": False, "error": "not found"}, 404)
        r = send_file(p, mimetype="image/png" if p.endswith(".png") else "image/jpeg", conditional=True)
        r.headers["Cache-Control"] = "private, max-age=86400"
        return r

    @app.route("/wetter")
    def wetter_page():
        return Response(render_page(WX_PAGE, "more"), mimetype="text/html", headers={"Cache-Control": "no-store"})


ROUTE_HOOKS.append(_639zzzzzzzzzzw_routes)


# ---- texts (English key: Deutsch, français, italiano, rumantsch) -------------------------------------------------------------------
_HX_WX = {
    "Weather": ("Wetter", "Météo", "Meteo", "Aura"),
    "Rain radar, satellite, wind, forecast - with warnings": ("Regenradar, Satellit, Wind, Vorhersage – mit Warnungen",
        "Radar de pluie, satellite, vent, prévisions – avec alertes", "Radar pioggia, satellite, vento, previsioni – con avvisi",
        "Radar da plievgia, satellit, vent, prognosa – cun avertiments"),
    "Rain radar": ("Regenradar", "Radar de pluie", "Radar pioggia", "Radar da plievgia"),
    "Satellite": ("Satellit", "Satellite", "Satellite", "Satellit"),
    "Wind": ("Wind", "Vent", "Vento", "Vent"),
    "Forecast": ("Vorhersage", "Prévisions", "Previsioni", "Prognosa"),
    "forecast": ("Vorhersage", "prévision", "previsione", "prognosa"),
    "rain radar": ("Regenradar", "radar de pluie", "radar pioggia", "radar da plievgia"),
    "2 h": ("2 Std.", "2 h", "2 h", "2 uras"),
    "24 h": ("24 Std.", "24 h", "24 h", "24 uras"),
    "7 days": ("7 Tage", "7 jours", "7 giorni", "7 dis"),
    "Play": ("Abspielen", "Lire", "Riproduci", "Far ir"),
    "Pause": ("Pause", "Pause", "Pausa", "Pausa"),
    "No pictures yet - MoveEye fetches them in the background (every 10-15 minutes).": (
        "Noch keine Bilder – MoveEye holt sie im Hintergrund (alle 10–15 Minuten).",
        "Pas encore d’images – MoveEye les récupère en arrière-plan (toutes les 10–15 minutes).",
        "Ancora nessuna immagine – MoveEye le scarica in background (ogni 10–15 minuti).",
        "Anc naginas maletgs – MoveEye las chatta en il fund (mintga 10–15 minutas)."),
    "No location: set the place (Settings › Setup) or allow the location on the phone.": (
        "Kein Standort: Ort einstellen (Einstellungen › Einrichtung) oder Standort am Handy erlauben.",
        "Pas d’emplacement : définir le lieu (Réglages › Configuration) ou autoriser la localisation sur le portable.",
        "Nessuna posizione: impostare il luogo (Impostazioni › Configurazione) o consentire la posizione sul telefono.",
        "Nagin lieu: definir il lieu (Parameters › Configuraziun) u permetter il lieu sin il telefonin."),
    "Weather maps are switched off.": ("Wetterkarten sind ausgeschaltet.", "Les cartes météo sont désactivées.",
        "Le mappe meteo sono disattivate.", "Las chartas da l’aura èn deactivadas."),
    "Offline - the last pictures and the last forecast": ("Offline – die letzten Bilder und die letzte Vorhersage",
        "Hors ligne – les dernières images et les dernières prévisions", "Offline – le ultime immagini e le ultime previsioni",
        "Offline – ils ultims maletgs e l’ultima prognosa"),
    "Updated": ("Aktualisiert", "Mis à jour", "Aggiornato", "Actualisà"),
    "Wind at the place": ("Wind am Standort", "Vent sur place", "Vento sul posto", "Vent al lieu"),
    "from": ("aus", "de", "da", "da"),
    "Temperature": ("Temperatur", "Température", "Temperatura", "Temperatura"),
    "Temperature at the place": ("Temperatur am Standort", "Température sur place", "Temperatura sul posto", "Temperatura al lieu"),
    "Rain": ("Regen", "Pluie", "Pioggia", "Plievgia"),
    "Gusts": ("Böen", "Rafales", "Raffiche", "Buffads"),
    "Thunderstorm risk": ("Gewitterrisiko", "Risque d’orage", "Rischio di temporale", "Ristga da tempesta"),
    "Warnings & storage": ("Warnungen & Speicher", "Alertes et stockage", "Avvisi e memoria", "Avertiments e memoria"),
    "Warnings (push)": ("Warnungen (Push)", "Alertes (push)", "Avvisi (push)", "Avertiments (push)"),
    "Save weather maps in the background (also when the page is closed)": (
        "Wetterkarten im Hintergrund speichern (auch wenn die Seite zu ist)",
        "Enregistrer les cartes météo en arrière-plan (aussi page fermée)",
        "Salvare le mappe meteo in background (anche a pagina chiusa)",
        "Memorisar las chartas da l’aura en il fund (er cun la pagina serrada)"),
    "Storm / gusts": ("Sturm / Böen", "Tempête / rafales", "Tempesta / raffiche", "Stemprada / buffads"),
    "= the storm warning (air pressure, wind meter)": ("= die Sturmwarnung (Luftdruck, Windmesser)", "= l’alerte tempête (pression, anémomètre)",
        "= l’avviso di tempesta (pressione, anemometro)", "= l’avertiment da stemprada (pressiun, anemometer)"),
    "also from the forecast (gusts in the next 12 hours)": ("auch aus der Vorhersage (Böen in den nächsten 12 Stunden)",
        "aussi d’après les prévisions (rafales dans les 12 prochaines heures)", "anche dalle previsioni (raffiche nelle prossime 12 ore)",
        "er tenor la prognosa (buffads en las proximas 12 uras)"),
    "from wind / gusts of (km/h)": ("ab Wind / Böen von (km/h)", "dès un vent / des rafales de (km/h)", "da vento / raffiche di (km/h)",
        "a partir da vent / buffads da (km/h)"),
    "Thunderstorm": ("Gewitter", "Orage", "Temporale", "Tempesta"),
    "probability from the forecast - no real lightning": ("Wahrscheinlichkeit aus der Vorhersage – keine echten Blitze",
        "probabilité d’après les prévisions – pas de vrais éclairs", "probabilità dalle previsioni – nessun fulmine reale",
        "probabilitad tenor la prognosa – nagins chametgs vairs"),
    "from an energy of (CAPE, J/kg)": ("ab Energie von (CAPE, J/kg)", "dès une énergie de (CAPE, J/kg)", "da un’energia di (CAPE, J/kg)",
        "a partir d’ina energia da (CAPE, J/kg)"),
    "look ahead (hours)": ("vorausschauen (Stunden)", "anticiper (heures)", "guardare avanti (ore)", "guardar ordavant (uras)"),
    "Rain is coming closer": ("Regen kommt näher", "La pluie approche", "La pioggia si avvicina", "La plievgia s’avischina"),
    "from the rain radar, about 30-60 minutes before": ("aus dem Regenradar, ca. 30–60 Minuten vorher", "d’après le radar de pluie, env. 30–60 minutes avant",
        "dal radar pioggia, circa 30–60 minuti prima", "tenor il radar da plievgia, ca. 30–60 minutas avant"),
    "warn from a distance of (km)": ("warnen ab Entfernung von (km)", "alerter dès une distance de (km)", "avvisare da una distanza di (km)",
        "avertir a partir d’ina distanza da (km)"),
    "Frost / heat": ("Frost / Hitze", "Gel / chaleur", "Gelo / caldo", "Gelira / chalira"),
    "next 24 hours from the forecast": ("nächste 24 Stunden aus der Vorhersage", "prochaines 24 heures d’après les prévisions",
        "prossime 24 ore dalle previsioni", "proximas 24 uras tenor la prognosa"),
    "frost from (°C)": ("Frost ab (°C)", "gel dès (°C)", "gelo da (°C)", "gelira a partir da (°C)"),
    "heat from (°C)": ("Hitze ab (°C)", "chaleur dès (°C)", "caldo da (°C)", "chalira a partir da (°C)"),
    "the same warning again at the earliest after (hours)": ("dieselbe Warnung frühestens wieder nach (Stunden)",
        "la même alerte au plus tôt après (heures)", "lo stesso avviso al più presto dopo (ore)", "il medem avertiment il pli baud suenter (uras)"),
    "Send a test warning": ("Test-Warnung senden", "Envoyer une alerte test", "Invia un avviso di prova", "Trametter in avertiment da test"),
    "Test warning sent.": ("Test-Warnung gesendet.", "Alerte test envoyée.", "Avviso di prova inviato.", "Avertiment da test tramess."),
    "Push messages are not set up - only written into the log.": ("Push-Nachrichten sind nicht eingerichtet – nur ins Protokoll geschrieben.",
        "Les notifications push ne sont pas configurées – seulement écrit dans le journal.",
        "Le notifiche push non sono configurate – solo scritto nel registro.",
        "Messadis push n’èn betg installads – mo scrit en il protocol."),
    "Last warnings": ("Letzte Warnungen", "Dernières alertes", "Ultimi avvisi", "Ultims avertiments"),
    "none yet": ("noch keine", "aucune pour l’instant", "ancora nessuno", "anc nagins"),
    "Storage": ("Speicher", "Stockage", "Memoria", "Memoria"),
    "keep (days)": ("behalten (Tage)", "conserver (jours)", "conservare (giorni)", "tegnair (dis)"),
    "at most (MB)": ("höchstens (MB)", "au plus (Mo)", "al massimo (MB)", "il pli (MB)"),
    "in use": ("belegt", "utilisé", "occupato", "occupà"),
    "Satellite layer (EUMETView)": ("Satelliten-Ebene (EUMETView)", "Couche satellite (EUMETView)", "Livello satellite (EUMETView)",
        "Nivel dal satellit (EUMETView)"),
    "Fetch now": ("Jetzt holen", "Récupérer maintenant", "Scarica ora", "Chattar ussa"),
    "Sources": ("Quellen", "Sources", "Fonti", "Funtaunas"),
    "WEATHER WARNING": ("WETTERWARNUNG", "ALERTE MÉTÉO", "AVVISO METEO", "AVERTIMENT DA L’AURA"),
    "Thunderstorm possible from": ("Gewitter möglich ab", "Orage possible dès", "Temporale possibile dalle", "Tempesta pussaivla a partir da"),
    "secure the awning and the tent in time.": ("Markise und Zelt rechtzeitig sichern.", "fixer l’auvent et la tente à temps.",
        "fissare in tempo tendalino e tenda.", "fixar a temp la marchesa e la tenda."),
    "Frost expected": ("Frost erwartet", "Gel attendu", "Gelo previsto", "Gelira spetgada"),
    "Heat expected": ("Hitze erwartet", "Chaleur attendue", "Caldo previsto", "Chalira spetgada"),
    "at": ("um", "à", "alle", "a las"),
    "protect water and the battery from the cold.": ("Wasser und Akku vor Kälte schützen.", "protéger l’eau et la batterie du froid.",
        "proteggere acqua e batteria dal freddo.", "proteger l’aua e l’accu da la fradaglia."),
    "shade for the device and enough to drink.": ("Schatten für das Gerät und genug trinken.", "de l’ombre pour l’appareil et assez boire.",
        "ombra per l’apparecchio e bere a sufficienza.", "sumbriva per l’apparat e baiver avunda."),
    "in about": ("in etwa", "dans environ", "tra circa", "en var"),
    "min": ("Min.", "min", "min", "min"),
    "Test: this is how a weather warning looks.": ("Test: So sieht eine Wetterwarnung aus.", "Test : voici à quoi ressemble une alerte météo.",
        "Test: ecco come appare un avviso meteo.", "Test: uschia vesa or in avertiment da l’aura."),
    "the place": ("Standort", "l’emplacement", "il luogo", "il lieu"),
    "Switch on the weather maps?": ("Wetterkarten einschalten?", "Activer les cartes météo ?", "Attivare le mappe meteo?", "Activar las chartas da l’aura?"),
    "Your location (about 1 km) goes to the weather services (RainViewer, EUMETSAT, Open-Meteo, NASA).": (
        "Dein Standort (ca. 1 km) geht an die Wetterdienste (RainViewer, EUMETSAT, Open-Meteo, NASA).",
        "Ton emplacement (env. 1 km) est envoyé aux services météo (RainViewer, EUMETSAT, Open-Meteo, NASA).",
        "La tua posizione (circa 1 km) va ai servizi meteo (RainViewer, EUMETSAT, Open-Meteo, NASA).",
        "Tes lieu (ca. 1 km) va als servetschs da l’aura (RainViewer, EUMETSAT, Open-Meteo, NASA)."),
    "The map services are free only for private use.": ("Die Kartendienste sind nur für den privaten Gebrauch gratis.",
        "Les services de cartes ne sont gratuits que pour un usage privé.", "I servizi di mappe sono gratuiti solo per uso privato.",
        "Ils servetschs da chartas èn gratuits mo per il diever privat."),
    "Switch on": ("Einschalten", "Activer", "Attiva", "Activar"),
    "first switch on the weather maps": ("zuerst die Wetterkarten einschalten", "d’abord activer les cartes météo", "prima attivare le mappe meteo",
        "l’emprim activar las chartas da l’aura"),
    "Zoom back": ("zurück", "retour", "indietro", "enavos"),
    "only enlarged": ("nur vergrössert", "seulement agrandi", "solo ingrandito", "mo engrondì"),
    "sharper data loaded": ("schärfere Daten geladen", "données plus précises chargées", "dati più precisi caricati", "datas pli precisas chargiadas"),
    "Zoom: two fingers or double tap": ("Zoomen: zwei Finger oder Doppeltipp", "Zoom : deux doigts ou double tap", "Zoom: due dita o doppio tocco",
        "Zoom: dus dets u tip dubel"),
    "only the administrator can change this": ("nur der Administrator kann das ändern", "seul l’administrateur peut modifier cela",
        "solo l’amministratore può modificarlo", "mo l’administratur po midar quai"),
    # 19.12.2026 (Besitzer, Variante A): the time line goes on after «now» into the forecast
    "3 days": ("3 Tage", "3 jours", "3 giorni", "3 dis"),
    "Looking back": ("Verlauf", "Historique", "Cronologia", "Istorgia"),
    "Looking ahead": ("Vorhersage", "Prévision", "Previsione", "Prognosa"),
    "Forecast from the weather model - the first 6 h every 15 min and finer, later coarser": (
        "Vorhersage aus dem Wettermodell – die ersten 6 Std. alle 15 Min. und feiner, danach gröber",
        "Prévision du modèle météo – les 6 premières heures toutes les 15 min et plus fine, ensuite plus grossière",
        "Previsione del modello meteo – le prime 6 ore ogni 15 min e più fine, poi più grossolana",
        "Prognosa dal model da l’aura – las emprimas 6 uras mintga 15 min e pli fina, suenter pli grossa"),
    "Forecast from the weather model - coarser than the radar": ("Vorhersage aus dem Wettermodell – gröber als das Radar",
        "Prévision du modèle météo – plus grossière que le radar", "Previsione del modello meteo – più grossolana del radar",
        "Prognosa dal model da l’aura – pli grossa ch’il radar"),
    "Cloud cover from the weather model - not a satellite picture": ("Wolkendecke aus dem Wettermodell – kein Satellitenbild",
        "Couverture nuageuse du modèle météo – pas une image satellite", "Copertura nuvolosa del modello meteo – non un’immagine satellitare",
        "Cuverta da nivels dal model da l’aura – betg in maletg da satellit"),
    "Forecast from the weather model": ("Vorhersage aus dem Wettermodell", "Prévision du modèle météo", "Previsione del modello meteo",
        "Prognosa dal model da l’aura"),
    "Cloud cover": ("Wolkendecke", "Couverture nuageuse", "Copertura nuvolosa", "Cuverta da nivels"),
    "Rain at the place": ("Regen am Standort", "Pluie sur place", "Pioggia sul posto", "Plievgia al lieu"),
    "offline - the last saved forecast from": ("offline – die letzte gespeicherte Vorhersage vom", "hors ligne – la dernière prévision enregistrée du",
        "offline – l’ultima previsione salvata del", "offline – l’ultima prognosa memorisada dals"),
}
hx_register(_HX_WX)
_WX_DE = {k: DE.get(k, v[0]) for k, v in _HX_WX.items()}
_WX_DE.update({k: DE[k] for k in ("More", "Close", "Settings") if k in DE})


def _pf_wx(out, active, page):                                # + 639zzzzzzzzzzw: the German texts of the weather page
    if "/*WXDE*/" in out:
        out = out.replace("/*WXDE*/", "Object.assign(I18N.de, " + json.dumps(_WX_DE, ensure_ascii=False).replace("</", "<\\/") + ");", 1)
    return out


PAGE_FILTERS.append(_pf_wx)


# ---- Mehr › Unterwegs: one row (wide screens: a tile) right after «Chatten mit Claude» ----------------------------------------------
WX_MORE_ROW = ('  <a class="mi" href="/wetter" id="m-wetter"><i>⛅</i><span><b data-i18n="Weather">Weather</b>'
               '<small data-i18n="Rain radar, satellite, wind, forecast - with warnings">Rain radar, satellite, wind, forecast - with warnings</small>'
               '</span><span class="ar">›</span></a>\n')
_wx_anchor = '  <a class="mi" href="/almanach">'
if 'href="/wetter"' not in MORE_PAGE and MORE_PAGE.count(_wx_anchor) == 1:
    MORE_PAGE = MORE_PAGE.replace(_wx_anchor, WX_MORE_ROW + _wx_anchor, 1)
MORE_DE.update({k: _WX_DE[k] for k in ("Weather", "Rain radar, satellite, wind, forecast - with warnings")})
MORE_GROUPS = tuple((g_, t_, tuple(x for m_ in ms_ for x in ((m_, 'href="/wetter"') if m_ == 'href="/claude"' else (m_,))))
                    if g_ == "travel" and 'href="/wetter"' not in ms_ else (g_, t_, ms_) for g_, t_, ms_ in MORE_GROUPS)
def wx_hint_text(L=None):
    """the hint before switching on (owner 13.12.2026): location to the weather services, free only for private use"""
    return tr("Your location (about 1 km) goes to the weather services (RainViewer, EUMETSAT, Open-Meteo, NASA).", L) + "\n\n" + \
        tr("The map services are free only for private use.", L)


def wx_tk_open(app):
    """the window (572 TK_MORE_PAGES): maps off -> the hint with OK / Cancel (OK switches them on), then the page in the browser"""
    if not wx_cfg()["on"]:
        try:
            from tkinter import messagebox
            if messagebox.askokcancel("⛅ " + tr("Switch on the weather maps?"), wx_hint_text(), parent=getattr(app, "root", None)):
                wx_set("on", True)
        except Exception as e:
            log_event("sys", f"Weather: {e}"[:160])
    app._open_page("/wetter")


TK_MORE_PAGES.append(("⛅", "Weather", wx_tk_open))             # the window (572): «⛅ Wetter ↗» under «Mehr» (hint, then the page)


# ---- the manual -----------------------------------------------------------------------------------------------------------------------
_HELP_WX = {
    "de": ('<section id="wetter" data-icon="⛅"><h2>Wetter</h2><ul>'
           '<li><b>Wo:</b> Mehr → Unterwegs → «⛅ Wetter» (am PC / iPad als Kachel neben Rucksack und Claude); im Pi-Fenster Mehr → «⛅ Wetter ↗».</li>'
           '<li><b>Karten:</b> 🌧 Regenradar, 🌡 Temperatur (farbige Karte mit °C, stündlich, ▶ spielt die Stunden ab), 🛰 Satellit / Wolken, 💨 Wind (animiert, Farbe = Stärke), 📈 Vorhersage (Temperatur, Regen, Böen, ⚡ Gewitterrisiko '
           'der nächsten 7 Tage). Der Punkt in der Mitte ist dein Standort (GPS, Handy oder Einstellungen › Einrichtung).</li>'
           '<li><b>Ein Tag genau:</b> in der Vorhersage einen Tag antippen – die Kurve zeigt nur diesen Tag (0–24 Uhr) mit einer Liste alle 3 Std. (Wetter, °C, Regen, stärkste Böe); «‹ 7 Tage» bringt die Übersicht zurück.</li>'
           '<li><b>Zoomen:</b> auf jeder Karte mit zwei Fingern oder Doppeltipp vergrössern (am PC Doppelklick), gezoomt mit einem Finger verschieben, «⤢ zurück» zeigt wieder alles; ▶ spielt mit dem Zoom weiter. Bei 🌡 Temperatur und 💨 Wind holt MoveEye beim Hineinzoomen einmal genauere Punkte für den sichtbaren Ausschnitt (Open-Meteo, nur dann, wenig Daten, «🔍 schärfere Daten geladen»); Regenradar und Satellit werden nur vergrössert – diese Dienste haben keine feineren Bilder («🔍 nur vergrössert»).</li>'
           '<li><b>Verlauf:</b> MoveEye speichert die Karten selbst – Radar alle 10 Min., Satellit alle 15 Min., Wind und Temperatur stündlich – und behält sie 7 Tage '
           '(ab Werk höchstens 150 MB, das Älteste geht zuerst). «2 Std. / 24 Std. / 7 Tage» wählt den Zeitraum, ▶ spielt ab, der Schieber und die '
           'Vorschaubilder springen zu einer Zeit. Ohne Internet: Lücken; die Seite zeigt die letzten Bilder und «Offline».</li>'
           '<li><b>Vorhersage auf der Karte:</b> der Schieber läuft über «jetzt» hinaus – links der Verlauf (blau), der weisse Strich ist jetzt, rechts die Vorhersage (orange). '
           '«Vorhersage: 2 Std. / 24 Std. / 3 Tage» wählt, wie weit nach vorne (der Verlauf bleibt bei «Verlauf: 2 Std. / 24 Std. / 7 Tage»); ▶ spielt vom Verlauf über jetzt in die Vorhersage. '
           'Solange ein Zukunftsbild zu sehen ist, steht oben rechts «Vorhersage», unten links die Zeit (z. B. «So. 03:00»). Regen, Temperatur und Wind der Zukunft kommen aus dem Wettermodell '
           '(Open-Meteo, stündlich, 8 × 8 Punkte, etwa alle 35 km – gröber als das Radar); beim Satelliten zeigt die Zukunft nur die «Wolkendecke» aus dem Modell, kein Satellitenbild. '
           'MoveEye holt diese Vorhersage einmal pro Stunde mit der Wind-Abfrage und speichert sie; ohne Internet zeigt die Seite die letzte gespeicherte Vorhersage mit «offline».</li>'
           '<li><b>Ab Werk aus:</b> «Einschalten» zeigt zuerst den Hinweis «Dein Standort (ca. 1 km) geht an die Wetterdienste» – die Kartendienste sind nur für den privaten Gebrauch gratis. Danach laufen Karten und Warnungen immer, auch wenn die Seite zu ist (Pi-Fenster: Hinweis beim ersten Öffnen).</li>'
           '<li><b>Warnungen (Push):</b> je Art ein Schalter (die neuen ab Werk aus). ⚙ Warnungen &amp; Speicher: Sturm / Böen (= die Sturmwarnung mit '
           'Luftdruck und Windmesser, dazu auf Wunsch die Böen der Vorhersage), Gewitter (aus der Vorhersage: Wettercode oder Energie CAPE – keine echten '
           'Blitze), Regen kommt näher (aus dem Regenradar, wenn Regen innerhalb der eingestellten km näherkommt – ca. 30–60 Min. vorher), Frost / Hitze '
           '(nächste 24 Std.). Jede Warnung kommt höchstens einmal in der Sperrzeit (ab Werk 3 Std.), Frost / Hitze einmal pro Tag. «Test-Warnung senden» prüft den Weg.</li>'
           '<li><b>Schweizer Karte:</b> liegt die Mitte der Karte in der Schweiz und ist die Offline-Karte Schweiz geladen (Einstellungen → Standort → «🗺 Offline-Karte Schweiz»), liegt die Schweizer Karte (Topo mit Relief, Seen und Orten, ohne Internet) unter Radar, Temperatur und Wind; der Satellit ist dann leicht durchsichtig. Beim Zoomen bleibt sie scharf. Ausserhalb der Schweiz oder ohne Offline-Karte: die Grundkarte von NASA wie bisher. Die Vorschaubilder zeigen weiter die NASA-Karte.</li>'
           '<li><b>Quellen:</b> Radar RainViewer, Satellit EUMETSAT (EUMETView, Meteosat), Wind und Vorhersage Open-Meteo, Grundkarte NASA GIBS. MoveEye schickt '
           'dafür den ungefähren Standort (auf ca. 1 km gerundet, beim Radar nur die Kartenkachel). Nur für den privaten Gebrauch.</li></ul></section>'),
    "en": ('<section id="wetter" data-icon="⛅"><h2>Weather</h2><ul>'
           '<li><b>Where:</b> More → On the go → «⛅ Weather» (on a PC / iPad a tile next to the backpack and Claude); in the Pi window More → «⛅ Weather ↗».</li>'
           '<li><b>Maps:</b> 🌧 rain radar, 🌡 temperature (colour map with °C, every hour, ▶ plays the hours), 🛰 satellite / clouds, 💨 wind (animated, colour = strength), 📈 forecast (temperature, rain, gusts, ⚡ thunderstorm risk '
           'of the next 7 days). The dot in the middle is your place (GPS, phone or Settings › Setup).</li>'
           '<li><b>One day in detail:</b> tap a day in the forecast – the chart shows only this day (0–24 h) with a list every 3 hours (weather, °C, rain, strongest gust); «‹ 7 days» brings the overview back.</li>'
           '<li><b>Zoom:</b> on every map enlarge with two fingers or a double tap (on a PC double click), when zoomed move with one finger, «⤢ back» shows everything again; ▶ keeps playing with the zoom. For 🌡 temperature and 💨 wind MoveEye fetches more exact points for the visible part once when you zoom in (Open-Meteo, only then, little data, «🔍 sharper data loaded»); rain radar and satellite are only enlarged – these services have no finer pictures («🔍 only enlarged»).</li>'
           '<li><b>History:</b> MoveEye stores the maps itself – radar every 10 min, satellite every 15 min, wind and temperature every hour – and keeps them 7 days '
           '(at most 150 MB by default, the oldest goes first). «2 h / 24 h / 7 days» chooses the period, ▶ plays, the slider and the previews jump '
           'to a time. Without internet: gaps; the page shows the last pictures and «Offline».</li>'
           '<li><b>Forecast on the map:</b> the slider goes on after «now» – on the left the history (blue), the white line is now, on the right the forecast (orange). '
           '«Looking ahead: 2 h / 24 h / 3 days» chooses how far ahead (the history keeps «Looking back: 2 h / 24 h / 7 days»); ▶ plays from the history through now into the forecast. '
           'While a picture of the future is shown, «Forecast» stands at the top right and the time at the bottom left (e.g. «Sun 03:00»). Rain, temperature and wind of the future come from the weather model '
           '(Open-Meteo, every hour, 8 × 8 points, about every 35 km – coarser than the radar); for the satellite the future shows only the «cloud cover» of the model, not a satellite picture. '
           'MoveEye fetches this forecast once per hour with the wind request and stores it; without internet the page shows the last saved forecast with «offline».</li>'
           '<li><b>Off by default:</b> «Switch on» first shows the hint «Your location (about 1 km) goes to the weather services» – the map services are free only for private use. Then maps and warnings always run, also when the page is closed (Pi window: the hint when opening it).</li>'
           '<li><b>Warnings (push):</b> one switch per kind (the new ones off by default). ⚙ Warnings &amp; storage: storm / gusts (= the storm warning with air '
           'pressure and wind meter, optionally the gusts of the forecast), thunderstorm (from the forecast: weather code or energy CAPE – no real '
           'lightning), rain is coming closer (from the rain radar, when rain within the set km comes closer – about 30–60 min before), frost / heat '
           '(next 24 h). Each warning comes at most once in the pause (3 h by default), frost / heat once a day. «Send a test warning» checks the way.</li>'
           '<li><b>Swiss map:</b> if the middle of the map is in Switzerland and the offline map of Switzerland is loaded (Settings → Location → «🗺 Offline map of Switzerland»), the Swiss map (topo with relief, lakes and places, no internet needed) lies under radar, temperature and wind; the satellite is then slightly transparent. It stays sharp when you zoom. Outside Switzerland or without the offline map: the NASA ground map as before. The previews still show the NASA map.</li>'
           '<li><b>Sources:</b> radar RainViewer, satellite EUMETSAT (EUMETView, Meteosat), wind and forecast Open-Meteo, ground map NASA GIBS. For this '
           'MoveEye sends the approximate place (rounded to about 1 km, for the radar only the map tile). For private use only.</li></ul></section>'),
    "fr": ('<section id="wetter" data-icon="⛅"><h2>Météo</h2><ul>'
           '<li><b>Où :</b> Plus → En route → «⛅ Météo» (sur PC / iPad une tuile à côté du sac à dos et de Claude) ; dans la fenêtre du Pi Plus → «⛅ Météo ↗».</li>'
           '<li><b>Cartes :</b> 🌧 radar de pluie, 🌡 température (carte en couleurs avec °C, chaque heure, ▶ fait défiler les heures), 🛰 satellite / nuages, 💨 vent (animé, couleur = force), 📈 prévisions (température, pluie, rafales, ⚡ risque '
           'd’orage des 7 prochains jours). Le point au milieu est ton emplacement.</li>'
           '<li><b>Un jour en détail :</b> touche un jour dans les prévisions – la courbe ne montre que ce jour (0–24 h) avec une liste toutes les 3 heures (temps, °C, pluie, rafale la plus forte) ; « ‹ 7 jours » ramène l’aperçu.</li>'
           '<li><b>Zoom :</b> sur chaque carte agrandir à deux doigts ou par double tap (sur PC double clic), une fois zoomé déplacer avec un doigt, « ⤢ retour » montre de nouveau tout ; ▶ continue avec le zoom. Pour 🌡 température et 💨 vent, MoveEye charge une fois des points plus précis pour la partie visible quand tu zoomes (Open-Meteo, seulement alors, peu de données, « 🔍 données plus précises chargées ») ; radar de pluie et satellite sont seulement agrandis – ces services n’ont pas d’images plus fines (« 🔍 seulement agrandi »).</li>'
           '<li><b>Historique :</b> MoveEye enregistre les cartes lui-même – radar toutes les 10 min, satellite toutes les 15 min, vent et température chaque heure – et '
           'les garde 7 jours (au plus 150 Mo par défaut). «2 h / 24 h / 7 jours» choisit la période, ▶ lit, le curseur et les aperçus sautent à une heure. '
           'Sans internet : des lacunes ; la page montre les dernières images et «Hors ligne».</li>'
           '<li><b>Prévision sur la carte :</b> le curseur continue après « maintenant » – à gauche l’historique (bleu), le trait blanc est maintenant, à droite la prévision (orange). '
           '« Prévision : 2 h / 24 h / 3 jours » choisit jusqu’où en avant (l’historique garde « Historique : 2 h / 24 h / 7 jours ») ; ▶ lit de l’historique à travers maintenant jusque dans la prévision. '
           'Tant qu’une image du futur est affichée, « Prévisions » est écrit en haut à droite et l’heure en bas à gauche. Pluie, température et vent du futur viennent du modèle météo '
           '(Open-Meteo, chaque heure, 8 × 8 points, environ tous les 35 km – plus grossier que le radar) ; pour le satellite, le futur ne montre que la « couverture nuageuse » du modèle, pas une image satellite. '
           'MoveEye récupère cette prévision une fois par heure avec la requête du vent et l’enregistre ; sans internet la page montre la dernière prévision enregistrée avec « hors ligne ».</li>'
           '<li><b>Désactivé par défaut :</b> «Activer» montre d’abord le message «Ton emplacement (env. 1 km) est envoyé aux services météo» – les services de cartes ne sont gratuits que pour un usage privé.</li>'
           '<li><b>Alertes (push) :</b> ensuite toujours actives, même page fermée : tempête / rafales (= l’alerte tempête existante), orage (d’après les prévisions, '
           'pas de vrais éclairs), la pluie approche (radar, env. 30–60 min avant), gel / chaleur (24 h). Chaque alerte au plus une fois par pause (3 h), '
           'gel / chaleur une fois par jour. «Envoyer une alerte test» vérifie le chemin.</li>'
           '<li><b>Carte suisse :</b> si le milieu de la carte est en Suisse et que la carte hors ligne de la Suisse est chargée (Réglages → Emplacement → « 🗺 Carte hors ligne de la Suisse »), la carte suisse (topo avec relief, lacs et localités, sans internet) se trouve sous le radar, la température et le vent ; le satellite est alors légèrement transparent. Elle reste nette quand tu zoomes. Hors de Suisse ou sans carte hors ligne : le fond de carte NASA comme avant. Les aperçus montrent toujours la carte NASA.</li>'
           '<li><b>Sources :</b> radar RainViewer, satellite EUMETSAT (EUMETView, Meteosat), vent et prévisions Open-Meteo, fond de carte NASA GIBS. MoveEye '
           'envoie l’emplacement approximatif (arrondi à env. 1 km). Usage privé seulement.</li></ul></section>'),
    "it": ('<section id="wetter" data-icon="⛅"><h2>Meteo</h2><ul>'
           '<li><b>Dove:</b> Altro → In viaggio → «⛅ Meteo» (su PC / iPad una tessera accanto allo zaino e a Claude); nella finestra del Pi Altro → «⛅ Meteo ↗».</li>'
           '<li><b>Mappe:</b> 🌧 radar pioggia, 🌡 temperatura (mappa a colori con °C, ogni ora, ▶ fa scorrere le ore), 🛰 satellite / nuvole, 💨 vento (animato, colore = intensità), 📈 previsioni (temperatura, pioggia, raffiche, ⚡ rischio '
           'di temporale dei prossimi 7 giorni). Il punto al centro è la tua posizione.</li>'
           '<li><b>Un giorno nel dettaglio:</b> tocca un giorno nelle previsioni – la curva mostra solo quel giorno (0–24) con un elenco ogni 3 ore (tempo, °C, pioggia, raffica più forte); «‹ 7 giorni» riporta la panoramica.</li>'
           '<li><b>Zoom:</b> su ogni mappa ingrandire con due dita o doppio tocco (su PC doppio clic), con lo zoom spostare con un dito, «⤢ indietro» mostra di nuovo tutto; ▶ continua con lo zoom. Per 🌡 temperatura e 💨 vento MoveEye carica una volta punti più precisi per la parte visibile quando ingrandisci (Open-Meteo, solo allora, pochi dati, «🔍 dati più precisi caricati»); radar pioggia e satellite sono solo ingranditi – questi servizi non hanno immagini più fini («🔍 solo ingrandito»).</li>'
           '<li><b>Cronologia:</b> MoveEye salva le mappe da solo – radar ogni 10 min, satellite ogni 15 min, vento e temperatura ogni ora – e le conserva 7 giorni '
           '(al massimo 150 MB di serie). «2 h / 24 h / 7 giorni» sceglie il periodo, ▶ riproduce, il cursore e le anteprime saltano a un’ora. '
           'Senza internet: lacune; la pagina mostra le ultime immagini e «Offline».</li>'
           '<li><b>Previsione sulla mappa:</b> il cursore continua dopo «adesso» – a sinistra la cronologia (blu), il trattino bianco è adesso, a destra la previsione (arancione). '
           '«Previsione: 2 h / 24 h / 3 giorni» sceglie quanto avanti (la cronologia resta «Cronologia: 2 h / 24 h / 7 giorni»); ▶ riproduce dalla cronologia attraverso adesso fino alla previsione. '
           'Finché si vede un’immagine del futuro, in alto a destra c’è «Previsioni» e in basso a sinistra l’ora. Pioggia, temperatura e vento del futuro vengono dal modello meteo '
           '(Open-Meteo, ogni ora, 8 × 8 punti, circa ogni 35 km – più grossolano del radar); per il satellite il futuro mostra solo la «copertura nuvolosa» del modello, non un’immagine satellitare. '
           'MoveEye scarica questa previsione una volta all’ora con la richiesta del vento e la salva; senza internet la pagina mostra l’ultima previsione salvata con «offline».</li>'
           '<li><b>Disattivato di serie:</b> «Attiva» mostra prima l’avviso «La tua posizione (circa 1 km) va ai servizi meteo» – i servizi di mappe sono gratuiti solo per uso privato.</li>'
           '<li><b>Avvisi (push):</b> poi sempre attivi, anche a pagina chiusa: tempesta / raffiche (= l’avviso di tempesta esistente), temporale (dalle previsioni, '
           'nessun fulmine reale), la pioggia si avvicina (radar, circa 30–60 min prima), gelo / caldo (24 h). Ogni avviso al massimo una volta per pausa (3 h), '
           'gelo / caldo una volta al giorno. «Invia un avviso di prova» verifica il percorso.</li>'
           '<li><b>Mappa svizzera:</b> se il centro della mappa è in Svizzera e la mappa offline della Svizzera è caricata (Impostazioni → Posizione → «🗺 Mappa offline della Svizzera»), la mappa svizzera (topo con rilievo, laghi e località, senza internet) sta sotto radar, temperatura e vento; il satellite è allora leggermente trasparente. Resta nitida quando ingrandisci. Fuori dalla Svizzera o senza mappa offline: la mappa di base NASA come prima. Le anteprime mostrano ancora la mappa NASA.</li>'
           '<li><b>Fonti:</b> radar RainViewer, satellite EUMETSAT (EUMETView, Meteosat), vento e previsioni Open-Meteo, mappa di base NASA GIBS. MoveEye '
           'invia la posizione approssimativa (arrotondata a circa 1 km). Solo per uso privato.</li></ul></section>'),
    "rm": ('<section id="wetter" data-icon="⛅"><h2>Aura</h2><ul>'
           '<li><b>Nua:</b> Dapli → Sin viadi → «⛅ Aura» (sin il PC / iPad ina chaschella sper il satgados e Claude); en la fanestra dal Pi Dapli → «⛅ Aura ↗».</li>'
           '<li><b>Chartas:</b> 🌧 radar da plievgia, 🌡 temperatura (charta en colurs cun °C, mintga ura, ▶ mussa las uras ina suenter l’autra), 🛰 satellit / nivels, 💨 vent (animà, colur = forza), 📈 prognosa (temperatura, plievgia, buffads, ⚡ ristga '
           'da tempesta dals proxims 7 dis). Il punct en il center è tes lieu.</li>'
           '<li><b>In di en detagl:</b> tutga in di en la prognosa – la curva mussa mo quest di (0–24 uras) cun ina glista mintga 3 uras (aura, °C, plievgia, il buffad il pli ferm); «‹ 7 dis» porta enavos la survista.</li>'
           '<li><b>Zoom:</b> sin mintga charta engrondir cun dus dets u cun in tip dubel (sin il PC clic dubel), cun zoom spustar cun in det, «⤢ enavos» mussa puspè tut; ▶ cuntinuescha cun il zoom. Per 🌡 temperatura e 💨 vent chargia MoveEye ina giada puncts pli exacts per la part visibla, sche ti zoomas (Open-Meteo, mo lura, paucas datas, «🔍 datas pli precisas chargiadas»); radar da plievgia e satellit vegnan mo engrondids – quests servetschs n’han nagins maletgs pli fins («🔍 mo engrondì»).</li>'
           '<li><b>Istorgia:</b> MoveEye memorisescha las chartas sez – radar mintga 10 min., satellit mintga 15 min., vent e temperatura mintga ura – e las tegna 7 dis '
           '(il pli 150 MB da fabrica). «2 uras / 24 uras / 7 dis» tscherna la perioda, ▶ fa ir, il cursur ed ils maletgs pitschens sautan ad in temp. '
           'Senza internet: largias; la pagina mussa ils ultims maletgs ed «Offline».</li>'
           '<li><b>Prognosa sin la charta:</b> il cursur va vinavant suenter «ussa» – a sanestra l’istorgia (blau), il strich alv è ussa, a dretga la prognosa (oransch). '
           '«Prognosa: 2 uras / 24 uras / 3 dis» tscherna quant lunsch ordavant (l’istorgia resta «Istorgia: 2 uras / 24 uras / 7 dis»); ▶ fa ir da l’istorgia tras ussa en la prognosa. '
           'Uschè ditg ch’in maletg dal futur è visibel, stat «Prognosa» survart a dretga e l’ura sutvart a sanestra. Plievgia, temperatura e vent dal futur vegnan dal model da l’aura '
           '(Open-Meteo, mintga ura, 8 × 8 puncts, circa mintga 35 km – pli grossa ch’il radar); per il satellit mussa il futur mo la «cuverta da nivels» dal model, betg in maletg da satellit. '
           'MoveEye chatta questa prognosa ina giada per ura cun la dumonda dal vent e la memorisescha; senza internet mussa la pagina l’ultima prognosa memorisada cun «offline».</li>'
           '<li><b>Da fabrica deactivà:</b> «Activar» mussa l’emprim l’avis «Tes lieu (ca. 1 km) va als servetschs da l’aura» – ils servetschs da chartas èn gratuits mo per il diever privat.</li>'
           '<li><b>Avertiments (push):</b> lura adina activs, er cun la pagina serrada: stemprada / buffads (= l’avertiment da stemprada existent), tempesta (tenor '
           'la prognosa, nagins chametgs vairs), la plievgia s’avischina (radar, ca. 30–60 min. avant), gelira / chalira (24 uras). Mintga avertiment il pli '
           'ina giada per pausa (3 uras), gelira / chalira ina giada per di. «Trametter in avertiment da test» controllescha la via.</li>'
           '<li><b>Charta svizra:</b> sch’il center da la charta è en Svizra e la charta offline da la Svizra è chargiada (Parameters → Lieu → «🗺 Charta offline da la Svizra»), è la charta svizra (topo cun relief, lais e lieus, senza internet) sut il radar, la temperatura ed il vent; il satellit è lura in pau transparent. Ella resta nettida, sche ti zoomas. Ordaifer la Svizra u senza charta offline: la charta da basa da la NASA sco fin ussa. Ils maletgs pitschens mussan anc adina la charta da la NASA.</li>'
           '<li><b>Funtaunas:</b> radar RainViewer, satellit EUMETSAT (EUMETView, Meteosat), vent e prognosa Open-Meteo, charta da basa NASA GIBS. MoveEye '
           'trametta il lieu approximativ (arrundà sin ca. 1 km). Mo per diever privat.</li></ul></section>'),
}


def _help_wx(doc, lang):
    if 'id="wetter"' in doc or not _HELP_WX.get(lang):
        return doc
    i = doc.find('<section id="tips"')
    return doc[:i] + _HELP_WX[lang] + doc[i:] if i >= 0 else doc


_hp_en_wx = HELP_PAGE.find('<div lang="en">') if isinstance(HELP_PAGE, str) else -1
if _hp_en_wx > 0:
    HELP_PAGE = _help_wx(HELP_PAGE[:_hp_en_wx], "de") + _help_wx(HELP_PAGE[_hp_en_wx:], "en")
for _L in ("fr", "it", "rm"):
    if isinstance(HELP_X, dict) and HELP_X.get(_L):
        HELP_X[_L] = _help_wx(HELP_X[_L], _L)


# ---- self-test (no network) ---------------------------------------------------------------------------------------------------------
def wx_selftest():
    assert all(DE.get(k) and all(TRX[L].get(k) for L in ("fr", "it", "rm")) for k in _HX_WX), "texts in 5 languages"
    assert not any("ß" in v[0] for v in _HX_WX.values()), "Swiss German: no ß"
    w = wx_window((47.05, 8.31))
    x, y = wx_world(47.05, 8.31)
    assert abs((w["x0"] + w["px"]) - x) < 0.2 and abs((w["y0"] + w["py"]) - y) < 0.2 and 0 < w["px"] < WX_SIZE and 0 < w["py"] < WX_SIZE
    la, lo = wx_latlon(x, y)
    assert abs(la - 47.05) < 1e-6 and abs(lo - 8.31) < 1e-6, (la, lo)
    assert wx_window((47.06, 8.32))["key"] == w["key"], "a small move keeps the window (history)"
    assert 0.5 < w["kmpx"] < 0.9, w["kmpx"]
    im = np.zeros((WX_SIZE, WX_SIZE, 4), np.uint8)
    assert wx_rain_dist(w, im) is None
    cx, cy = int(w["px"]), int(w["py"])
    im[cy, min(WX_SIZE - 1, cx + 30)] = (255, 200, 100, 255)
    assert abs(wx_rain_dist(w, im) - 30 * w["kmpx"]) < 1.5 * w["kmpx"]
    keep = (CFG.get("wx_cfg"), dict(WX["cool"]), dict(WX["once"]), list(WX["rain"]), WX["fc"], list(WX["warns"]))
    try:
        CFG["wx_cfg"] = {"rain_km": 999, "days": "x", "sat_layer": "bad layer!", "thunder": 0}
        c = wx_cfg()
        assert c["rain_km"] == 60 and c["days"] == 7 and c["sat_layer"] == WX_DEF["sat_layer"] and c["thunder"] is False
        CFG["wx_cfg"] = {}
        assert not wx_cfg()["on"] and wx_do({"action": "set", "key": "on", "value": True})[0] == 400, "on only after the hint"
        CFG["wx_cfg"] = {"on": True, "thunder": True, "rain": True, "frost": True}
        c = wx_cfg()
        now = 1765650000.0
        WX["rain"].clear(); WX["rain"].extend([(now - 2400, 40.0), (now - 1800, 30.0), (now - 600, 15.0)])
        WX["fc"] = {}
        r = wx_check(c, now)
        assert [k for k, _x, _t in r] == ["rain"] and "15 km" in r[0][2], r
        WX["rain"].clear(); WX["rain"].extend([(now - 2400, 14.0), (now - 600, 15.0)])
        assert not wx_check(c, now), "rain going away: no warning"
        WX["rain"].clear(); WX["rain"].extend([(now - 2400, None), (now - 600, 1.0)])
        assert not wx_check(c, now), "already raining here: no warning"
        WX["rain"].clear()
        ts = [datetime.fromtimestamp(now + 3600 * i).strftime("%Y-%m-%dT%H:00") for i in range(30)]
        off = int((datetime.fromtimestamp(now) - datetime.utcfromtimestamp(now)).total_seconds())
        WX["fc"] = {"utc_offset_seconds": off, "hourly": {"time": ts, "temperature_2m": [5] * 10 + [-3] + [5] * 19,
                    "weather_code": [1] * 3 + [95] + [1] * 26, "cape": [0] * 30, "precipitation_probability": [10] * 30}}
        kinds = sorted(k for k, _x, _t in wx_check(c, now))
        assert kinds == ["frost", "thunder"], kinds
        WX["cool"].clear(); WX["once"].clear()
        wx_warn("frost", "frost:x", "t", c, now=now)
        assert "frost" in WX["cool"] and not wx_warn("frost", "frost:y", "t", c, now=now + 60), "cooldown"
        assert not wx_warn("frost", "frost:x", "t", c, now=now + 99999), "the same frost day only once"
        CFG["wx_cfg"] = {}
        assert wx_set("rain_km", 2)[0] and wx_cfg()["rain_km"] == 5 and not wx_set("nope", 1)[0] and not wx_set("sat_layer", "a b")[0]
    finally:
        CFG["wx_cfg"], cool, once, rain, WX["fc"], warns = keep
        WX["cool"].clear(); WX["cool"].update(cool); WX["once"] = once
        WX["rain"].clear(); WX["rain"].extend(rain); WX["warns"].clear(); WX["warns"].extend(warns)
    assert 'href="/wetter"' in MORE_PAGE and 'id="wetter"' in HELP_PAGE and "/*WXDE*/" in WX_PAGE
    assert wx_iso_epoch("2026-12-15T18:10:00.000Z") == 1797358200 and wx_iso_epoch("2026-12-15T18:10Z") == 1797358200 and wx_iso_epoch("x") is None
    assert "temp" in WX_KINDS and 'data-k="temp"' in WX_PAGE and WX_PAGE.index('data-k="radar"') < WX_PAGE.index('data-k="temp"') < WX_PAGE.index('data-k="sat"')
    assert 'id="wx-fc7"' in WX_PAGE and 'id="wx-hours"' in WX_PAGE
    # 5.1.0 zoom: pinch / double tap / «⤢ back» on the page; sharper points only for a really zoomed part (snapped, not the whole window)
    assert 'id="wx-zl"' in WX_PAGE and 'id="wx-zr"' in WX_PAGE and "gesturestart" in WX_PAGE and "detail=1" in WX_PAGE
    assert wx_detail_area("0.3,0.3,0.6,0.6") == (0.28125, 0.28125, 0.625, 0.625), wx_detail_area("0.3,0.3,0.6,0.6")
    assert wx_detail_area("0,0,1,1") is None and wx_detail_area("x") is None and wx_detail_area("0.1,0.1,nan,0.2") is None
    # 5.3.0 the Swiss map: inside the border of the map package (Switzerland + Liechtenstein), not outside; the page draws it (kqBg)
    assert wx_in_ch(46.948, 7.447) and wx_in_ch(46.204, 6.143) and wx_in_ch(47.14, 9.52) and wx_in_ch(46.0, 8.95), "Bern, Genf, Vaduz, Lugano"
    assert not wx_in_ch(45.9, 6.13) and not wx_in_ch(45.81, 9.085) and not wx_in_ch(47.75, 7.34) and not wx_in_ch(47.50, 9.75) and not wx_in_ch(48.14, 11.58)
    assert len(WX_CH_RAND) > 150 and "kqBg(" in WX_PAGE and 'id="wx-kqat"' in WX_PAGE and not wx_ch(None)
    # 19.12.2026 forecast on the map: only hours after now (up to 3 days), WX_N × WX_N points, all fields; the page has the parts of variant A
    t0 = 1765650000
    iso = lambda e: datetime.utcfromtimestamp(e).strftime("%Y-%m-%dT%H:%M")
    ts = [iso(t0 - 7200 + 3600 * i) for i in range(80)]
    jj = [{"hourly": {"time": ts, "temperature_2m": [1.0 + p] * 80, "precipitation": [0.4] * 80, "wind_speed_10m": [12.0] * 80,
                      "wind_direction_10m": [270] * 80, "cloud_cover": [80] * 80}} for p in range(WX_N * WX_N)]
    fu = wx_future_parse(jj, now=t0 + 60)
    assert fu and fu["n"] == WX_N and fu["h"][0]["t"] == t0 + 3600 and all(h["t"] > t0 + 60 and h["t"] <= t0 + 60 + WX_FUT_H * 3600 for h in fu["h"]), fu and fu["h"][0]["t"]
    assert len(fu["h"]) == WX_FUT_H and fu["h"][0]["c"][WX_N * WX_N - 1] == float(WX_N * WX_N) and fu["h"][0]["k"][0] == 80 and fu["h"][0]["p"][0] == 0.4 and len(fu["h"][0]["d"]) == WX_N * WX_N
    assert wx_future_parse(jj[:3]) is None and wx_future_parse([{"current": {}}] * 25) is None
    for s_ in ('id="wx-frng"', 'data-f="7200"', 'data-f="86400"', 'data-f="259200"', 'id="wx-fcb"', 'id="wx-tlb"', 'id="wx-tln"', 'id="wx-fh"', "zukunft=1"):
        assert s_ in WX_PAGE, s_
    _tm = dict((g_, ms_) for g_, _t, ms_ in MORE_GROUPS)["travel"]
    assert _tm.index('href="/wetter"') == _tm.index('href="/claude"') + 1, _tm
    assert ("⛅", "Weather", wx_tk_open) in TK_MORE_PAGES and not WX_DEF["on"] and not (WX_DEF["thunder"] or WX_DEF["rain"] or WX_DEF["frost"])
    assert role_allows("view", "/wetter", "GET", {}) and role_allows("view", "/api/wetter", "GET", {}) and role_allows("view", "/wetter/bild/7_1_1/radar/1765650000.png", "GET", {})
    assert not role_allows("view", "/api/wetter", "POST", {"action": "set"}) and not role_allows("family", "/api/wetter", "POST", {"action": "test"})
    return "window, rain distance, warnings (rain, thunder, frost), cooldown, settings, Mehr, rights, texts"


SELFTEST_EXTRA.append(("Weather: maps, history, warnings, rights (639zzzzzzzzzzw)", wx_selftest))
'''
zd_exec(WX_PY and "\n" * 32 + WX_PY, "639zzzzzzzzzzw_wetter.py")   # line 1 of WX_PY = line 33 of this file

WX_PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="referrer" content="no-referrer">
<title>MoveEye - Weather</title>
<style>
/*BASECSS*/
main{padding:16px;max-width:760px;margin:0 auto;box-sizing:border-box}
.wx-back{display:inline-flex;align-items:center;min-height:40px;text-decoration:none;color:var(--acc);font-weight:600;margin:0 0 4px}
#wx-title{margin:0 0 6px;font-size:20px}
.wx-stat{font-size:13px;color:var(--mut);margin:0 0 10px;overflow-wrap:anywhere}.wx-stat.warn{color:var(--yel)}
.wx-seg{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:5px;margin:0 0 10px}
.wx-seg button{min-height:46px;font:inherit;font-size:12px;padding:2px 1px;overflow-wrap:normal;word-break:normal;hyphens:auto;line-height:1.15}
.wx-seg button.sel{outline:2px solid var(--txt);outline-offset:-3px}
.wx-map{position:relative;width:100%;max-width:560px;margin:0 auto;aspect-ratio:1/1;border-radius:14px;overflow:hidden;background:#0d1a26;border:1px solid var(--line)}
.wx-map img,.wx-map canvas{position:absolute;inset:0;width:100%;height:100%;display:block}
.wx-map{touch-action:pan-x pan-y;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}.wx-map.zoomed{touch-action:none;cursor:grab}
#wx-zl{position:absolute;inset:0;transform-origin:0 0}#wx-zl img{-webkit-user-drag:none;pointer-events:none}
.wx-zr{position:absolute;top:8px;right:8px;z-index:3;min-height:40px;padding:4px 12px;border-radius:20px;background:rgba(0,0,0,.62);color:#fff;border:1px solid rgba(255,255,255,.35);font:inherit;font-size:14px;cursor:pointer}
.wx-zr[hidden]{display:none}.wx-zn{position:absolute;left:8px;top:8px;z-index:3;max-width:60%;padding:2px 8px;border-radius:8px;background:rgba(0,0,0,.55);color:#fff;font-size:12px;pointer-events:none}.wx-zn:empty{display:none}
#wx-kqat,#wx-kqat.kq-attr{position:static;font-size:11px;color:var(--mut);background:none;padding:0;text-align:right;margin:4px auto 0;max-width:560px}#wx-kqat[hidden]{display:none}#wx-kqat.kq-attr a{color:inherit}
.wx-zh{font-size:12px;color:var(--mut);text-align:center;margin:6px auto 0;max-width:560px}
.wx-map img[hidden],.wx-map canvas[hidden]{display:none}
.wx-pin{position:absolute;width:14px;height:14px;margin:-7px 0 0 -7px;border-radius:50%;background:#ff4d4d;border:2px solid #fff;box-shadow:0 0 0 2px rgba(0,0,0,.35);pointer-events:none}
.wx-empty{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;text-align:center;padding:24px;color:#dfe7ef;font-size:14px;background:rgba(0,0,0,.35)}
.wx-empty[hidden]{display:none}
.wx-cap{position:absolute;left:8px;bottom:8px;padding:3px 8px;border-radius:8px;background:rgba(0,0,0,.55);color:#fff;font-size:13px;font-variant-numeric:tabular-nums}
.wx-cap:empty{display:none}
.wx-tl{display:grid;grid-template-columns:auto minmax(0,1fr);gap:10px;align-items:center;max-width:560px;margin:10px auto 0}
.wx-tl input{width:100%;min-height:40px}.wx-tl button{min-height:44px;min-width:52px;font-size:18px}
.wx-rng{display:grid;grid-template-columns:5.9em repeat(3,minmax(0,1fr));gap:6px;max-width:560px;margin:8px auto 0}
.wx-rng button{min-height:40px;font:inherit;font-size:14px}.wx-rng button.sel{outline:2px solid var(--txt);outline-offset:-3px}
.wx-rng>span{align-self:center;font-size:12px;font-weight:700;overflow-wrap:anywhere;color:#3d9bff}#wx-frng>span{color:#ff8c1a}#wx-frng button.sel{outline-color:#ff8c1a}
.wx-slw{position:relative;min-width:0;padding:0 0 8px}
.wx-tlb{position:absolute;left:9px;right:9px;bottom:2px;height:6px;border-radius:3px;background:#3d9bff;pointer-events:none}
.wx-tln{position:absolute;bottom:-2px;width:3px;height:14px;margin-left:-1.5px;border-radius:2px;background:#fff;box-shadow:0 0 0 1px rgba(0,0,0,.55);pointer-events:none}
.wx-fcb{position:absolute;top:8px;right:8px;z-index:3;padding:3px 10px;border-radius:12px;background:#ff8c1a;color:#1b1b1b;font-size:13px;font-weight:700;pointer-events:none}
.wx-fcb[hidden]{display:none}.wx-map.zoomed .wx-fcb{top:56px}
.wx-fh{font-size:12px;color:#ff8c1a;text-align:center;margin:6px auto 0;max-width:560px;overflow-wrap:anywhere}.wx-fh:empty{display:none}
.wx-th{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px;max-width:560px;margin:10px auto 0}
@media(min-width:700px){.wx-th{grid-template-columns:repeat(8,minmax(0,1fr))}}
.wx-th button{all:unset;cursor:pointer;display:flex;flex-direction:column;gap:2px;border-radius:8px;overflow:hidden;border:2px solid transparent;background:var(--panel)}
.wx-th button.sel{border-color:var(--acc)}.wx-th img{width:100%;aspect-ratio:1/1;object-fit:cover;display:block;background:#0d1a26}
.wx-th small{font-size:11px;text-align:center;color:var(--mut);padding:0 0 3px;font-variant-numeric:tabular-nums}
.wx-legend{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:12px;color:var(--mut);max-width:560px;margin:8px auto 0}
.wx-legend i{display:inline-block;width:22px;height:8px;border-radius:4px;vertical-align:middle;margin-right:4px}
.wx-days{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:4px;margin:0 0 10px}
.wx-day{border:1px solid var(--line);border-radius:10px;background:var(--panel);padding:6px 2px;text-align:center;font-size:12px;line-height:1.35;min-width:0}
.wx-day b{display:block;font-size:13px}.wx-day .ic{font-size:20px;display:block}.wx-day .mx{color:#ff9f43;font-weight:700}.wx-day .mn{color:#6cb6ff}
.wx-day .pr{color:var(--mut);font-size:11px;display:block}
button.wx-day{font:inherit;font-size:12px;color:var(--txt);cursor:pointer;min-height:44px}
.wx-day.sel{outline:2px solid var(--acc);outline-offset:-2px}
.wx-fcd{display:flex;align-items:center;gap:10px;margin:0 0 8px}.wx-fcd[hidden]{display:none}.wx-fcd button{min-height:40px}.wx-fcd b{font-size:15px}
.wx-hours{list-style:none;margin:8px 0 0;padding:0;font-size:13px;font-variant-numeric:tabular-nums}
.wx-hours li{display:grid;grid-template-columns:4.6em 1.8em 3.2em minmax(0,1fr) minmax(0,1.3fr);gap:6px;align-items:center;padding:5px 2px;border-top:1px solid var(--line)}
.wx-hours .mx{color:#ff9f43;font-weight:700}.wx-hours .rn{color:#3d9bff}.wx-hours .gu{color:var(--mut)}
.wx-legend i.wx-tbar{display:block;width:100%;height:10px;border-radius:5px;margin:0}
@media(max-width:520px){.wx-seg{gap:4px}.wx-seg button{font-size:11px;letter-spacing:-.2px;padding:2px 0;overflow-wrap:anywhere}.wx-seg button span{display:block}}
.wx-tleg{flex:1 1 100%;display:flex;flex-direction:column;gap:2px}.wx-tleg span{display:flex;justify-content:space-between}
#wx-chart{width:100%;height:auto;display:block;border:1px solid var(--line);border-radius:12px;background:var(--panel)}
.wx-card{display:flex;align-items:center;gap:12px;padding:13px 14px;margin:14px 0 8px;border:1px solid var(--line);border-radius:14px;background:var(--panel);
  color:var(--txt);cursor:pointer;font:inherit;width:100%;text-align:left;box-sizing:border-box}
.wx-card i{font-style:normal;font-size:22px;width:30px;text-align:center}.wx-card b{display:block;font-size:15px}.wx-card small{color:var(--mut);font-size:12px}
.wx-card .ar{margin-left:auto;color:var(--mut);font-size:18px}
#wx-set{padding:4px 2px 10px}#wx-set h3{margin:16px 0 8px;font-size:16px}
.wx-row{display:flex;align-items:center;gap:10px;min-height:48px;padding:6px 0;border-top:1px solid var(--line)}
.wx-row label{flex:1;min-width:0;overflow-wrap:anywhere}.wx-row label small{display:block;color:var(--mut);font-size:12px}
.wx-row input[type=checkbox]{width:24px;height:24px;flex:none}.wx-row.off label{opacity:.55}
.wx-stat button{min-height:40px;margin:6px 0 0}
.wx-sl{display:grid;grid-template-columns:minmax(0,1fr) 4em;gap:4px 10px;align-items:center;padding:4px 0 8px 18px}
.wx-sl span{grid-column:1/-1;font-size:13px;color:var(--mut)}.wx-sl input{width:100%;min-height:36px}.wx-sl b{text-align:right;font-variant-numeric:tabular-nums}
.wx-sl.off{opacity:.5}
.wx-in{width:100%;box-sizing:border-box;font:inherit;font-size:16px;min-height:44px;background:var(--field);color:var(--txt);border:1px solid var(--line);border-radius:10px;padding:6px 10px}
.wx-btns{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}.wx-btns button{min-height:44px}
.wx-warns{list-style:none;margin:0;padding:0;font-size:13px}.wx-warns li{padding:6px 0;border-top:1px solid var(--line);overflow-wrap:anywhere}
.wx-warns li small{color:var(--mut);display:block}
.wx-src{font-size:12px;color:var(--mut);margin:16px 0 0;line-height:1.5;overflow-wrap:anywhere}.wx-src a{color:var(--acc2,var(--acc))}
</style></head><body>
<header>
  <h1>MoveEye</h1>
  <!--NAV-->
  <span class="hdr-ctl">
    <button class="sec" id="btn-theme" onclick="toggleTheme()">&#9728;</button>
    <button class="sec" id="btn-lang" onclick="toggleLang()">DE</button>
  </span>
</header>
<main>
  <a class="wx-back" href="/more" id="wx-back">‹ More</a>
  <h2 id="wx-title">⛅ Weather</h2>
  <div class="wx-stat" id="wx-stat"></div>
  <div class="wx-seg" id="wx-tabs" role="tablist">
    <button type="button" data-k="radar" role="tab">🌧 <span data-i18n="Rain radar">Rain radar</span></button>
    <button type="button" data-k="temp" role="tab">🌡 <span data-i18n="Temperature">Temperature</span></button>
    <button type="button" data-k="sat" role="tab">🛰 <span data-i18n="Satellite">Satellite</span></button>
    <button type="button" data-k="wind" role="tab">💨 <span data-i18n="Wind">Wind</span></button>
    <button type="button" data-k="fc" role="tab">📈 <span data-i18n="Forecast">Forecast</span></button>
  </div>
  <section id="wx-mapbox">
    <div class="wx-map" id="wx-map"><div id="wx-zl"><img id="wx-base" alt="" draggable="false"><img id="wx-img" alt="" draggable="false"></div><canvas id="wx-cv" hidden></canvas>
      <i class="wx-pin" id="wx-pin"></i><span class="wx-cap" id="wx-cap"></span><span class="wx-zn" id="wx-zn"></span>
      <span class="wx-fcb" id="wx-fcb" data-i18n="Forecast" hidden>Forecast</span>
      <button type="button" class="wx-zr" id="wx-zr" hidden>⤢ <span data-i18n="Zoom back">back</span></button><div class="wx-empty" id="wx-empty" hidden></div></div>
    <div class="wx-kqat" id="wx-kqat" hidden></div>
    <div class="wx-fh" id="wx-fh"></div>
    <div class="wx-zh" id="wx-zh" data-i18n="Zoom: two fingers or double tap">Zoom: two fingers or double tap</div>
    <div class="wx-tl"><button type="button" class="sec" id="wx-play" aria-label="Play">▶</button><div class="wx-slw"><input type="range" id="wx-sl" min="0" max="0" value="0" aria-label="Time"><i class="wx-tlb" id="wx-tlb"></i><i class="wx-tln" id="wx-tln"></i></div></div>
    <div class="wx-rng" id="wx-rng"><span data-i18n="Looking back">Looking back</span><button type="button" data-r="7200" data-i18n="2 h">2 h</button><button type="button" data-r="86400" data-i18n="24 h">24 h</button><button type="button" data-r="0" data-i18n="7 days">7 days</button></div>
    <div class="wx-rng" id="wx-frng"><span data-i18n="Looking ahead">Looking ahead</span><button type="button" data-f="7200" data-i18n="2 h">2 h</button><button type="button" data-f="86400" data-i18n="24 h">24 h</button><button type="button" data-f="259200" data-i18n="3 days">3 days</button></div>
    <div class="wx-th" id="wx-th"></div>
    <div class="wx-legend" id="wx-leg"></div>
  </section>
  <section id="wx-fcbox" hidden>
    <div class="wx-days" id="wx-days"></div>
    <div class="wx-fcd" id="wx-fcd" hidden><button type="button" class="sec" id="wx-fc7">‹ <span data-i18n="7 days">7 days</span></button><b id="wx-fcdt"></b></div>
    <svg id="wx-chart" viewBox="0 0 720 320" role="img" aria-label="Forecast"></svg>
    <div class="wx-legend"><span><i style="background:#ff9f43"></i><span data-i18n="Temperature">Temperature</span></span><span><i style="background:#3d9bff"></i><span data-i18n="Rain">Rain</span></span>
      <span><i style="background:#9aa6b2"></i><span data-i18n="Gusts">Gusts</span></span><span>⚡ <span data-i18n="Thunderstorm risk">Thunderstorm risk</span></span></div>
    <ul class="wx-hours" id="wx-hours" hidden></ul>
  </section>
  <button type="button" class="wx-card" id="wx-open" hidden><i>🔔</i><span><b data-i18n="Warnings & storage">Warnings & storage</b><small id="wx-open-s"></small></span><span class="ar">›</span></button>
  <section id="wx-set" hidden></section>
  <p class="wx-src" id="wx-src"></p>
</main>
<script>
/*COMMON*/
/*WXDE*/
if (window.MWBAU) MWBAU.warte("seite");                  // 639zzzzzzzzzzz (CI 18.12.2026): show the page when the first weather is painted
(async () => {
  try {                                                  // (the 2 s fallback of 639zzzzzzzzzzz still holds a slow answer)
  await initAppearance();
  const $i = id => document.getElementById(id);
  const WMO = [[[0], "☀️"], [[1, 2], "🌤"], [[3], "☁️"], [[45, 48], "🌫"], [[51, 53, 55, 56, 57], "🌦"], [[61, 63, 65, 66, 67], "🌧"], [[71, 73, 75, 77, 85, 86], "🌨"], [[80, 81, 82], "🌦"], [[95, 96, 99], "⛈"]];
  const icon = c => { for (const [cs, i] of WMO) if (cs.includes(c)) return i; return "·"; };
  const LOC = () => LANG === "rm" ? "de-CH" : ({de: "de-CH", fr: "fr-CH", it: "it-CH"}[LANG] || "en-GB");
  const hm = s => new Date(s * 1000).toLocaleTimeString(LOC(), {hour: "2-digit", minute: "2-digit"});
  const dhm = s => new Date(s * 1000).toLocaleString(LOC(), {weekday: "short", hour: "2-digit", minute: "2-digit"});
  const RED = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const HINT = () => t("Your location (about 1 km) goes to the weather services (RainViewer, EUMETSAT, Open-Meteo, NASA).") + "\n\n" + t("The map services are free only for private use.");
  async function enable() {                                        // the owner: the hint with OK / Cancel before switching on
    if (!confirm("⛅ " + t("Switch on the weather maps?") + "\n\n" + HINT())) return false;
    const r = await post("/api/wetter", {action: "set", key: "on", value: true, confirm: true});
    if (!r.ok) { toast(t(r.error || "not possible")); return false; }
    S = r.state; stat(); paintSet(); setTimeout(refresh, 6000); return true;
  }
  let S = null, K = "radar", RANGE = 7200, IDX = -1, PLAY = null, WIND = {}, TEMP = {}, ANIM = null, FIRST = true, DAY = null;
  $i("wx-back").textContent = "‹ " + t("More"); $i("wx-title").textContent = "⛅ " + t("Weather");
  $i("wx-src").innerHTML = "";
  (function src() {
    const p = $i("wx-src"); p.append(t("Sources") + ": ");
    const L = [["🌧 RainViewer", "https://www.rainviewer.com/"], ["🛰 © EUMETSAT " + new Date().getFullYear() + " (Meteosat, CC BY 4.0)", "https://view.eumetsat.int/"],
               ["💨🌡📈 Open-Meteo.com (CC BY 4.0)", "https://open-meteo.com/"], ["🗺 NASA GIBS (Blue Marble)", "https://www.earthdata.nasa.gov/gibs"]];
    L.forEach(([n, u], i) => { const a = el("a", "", n); a.href = u; a.target = "_blank"; a.rel = "noopener noreferrer"; p.append(a); if (i < L.length - 1) p.append(" · "); });
  })();
  async function load(q) {                                        // q: "wind=<t>" / "temp=<t>" - the values of one hour
    try { const r = await fetch("/api/wetter" + (q ? "?" + q : ""), {cache: "no-store"}); return await r.json(); } catch (e) { return null; }
  }
  function past() {                                               // the stored pictures / values (history, «Looking back»)
    const all = (S && S.frames && S.frames[K]) || [];
    if (!RANGE || !all.length) return all;
    const last = all[all.length - 1]; return all.filter(x => x >= last - RANGE);
  }
  // ---- 19.12.2026 (Besitzer, Variante A): the time line goes on after «now» into the forecast of the weather model ---------------
  // left the history (blue), a white line = now, right the forecast (orange, «Looking ahead» 2 h / 24 h / 3 days); badge «Forecast»
  // while a picture of the future is shown; the values of all hours come once per new forecast (/api/wetter?zukunft=1).
  let FR = 86400, FUT = null, FUTG = 0;
  function fut() {
    const T = (S && S.on && S.fut && S.fut.t) || [], P = past(), now = (S && S.now) || Date.now() / 1000;
    if (!T.length || K === "fc") return [];
    let U = T; const Q = (K === "radar" && S.fut.q) || [];          // 19.12.2026: rain of the first hours every 15 min (finer), then hourly
    if (Q.length) { const qe = Q[Q.length - 1]; U = Q.concat(T.filter(x => x > qe)); }
    const t0 = Math.max(now, P.length ? P[P.length - 1] : 0); return U.filter(x => x > t0 && x <= now + FR);
  }
  function frames() { return past().concat(fut()); }
  const nowIdx = () => Math.max(0, past().length - 1);
  async function futLoad() {
    const g = S && S.fut && S.fut.got; if (!g || g === FUTG) return;
    const j = await load("zukunft=1"); if (!j || !j.ok || !Array.isArray(j.h)) return;
    const h = {}, q = {}; j.h.forEach(x => { h[x.t] = x; }); ((j.q && j.q.h) || []).forEach(x => { q[x.t] = x; });
    FUT = {n: j.n || 5, h, q, qn: (j.q && j.q.n) || 0}; FUTG = g;
  }
  function tlbar() {                                              // blue | white line (now) | orange under the slider
    const F = frames(), np = past().length, m = Math.max(1, F.length - 1), p = F.length > 1 ? Math.max(0, np - 1) / m * 100 : 100;
    $i("wx-tlb").style.background = "linear-gradient(90deg,#3d9bff 0,#3d9bff " + p.toFixed(2) + "%,#ff8c1a " + p.toFixed(2) + "%,#ff8c1a 100%)";
    $i("wx-tln").style.left = "calc(9px + (100% - 18px) * " + (p / 100).toFixed(4) + ")";
  }
  function futMark(on) {                                          // the badge «Forecast» + the hint under the map (only in the future)
    $i("wx-fcb").hidden = !on; let s = "";
    if (on) {
      s = K === "radar" ? t("Forecast from the weather model - coarser than the radar") : K === "sat" ? t("Cloud cover from the weather model - not a satellite picture") : t("Forecast from the weather model");
      const g = S.fut && S.fut.got; if (g && ((S.err && S.err.hourly) || S.now - g > 7200)) s = "📴 " + t("offline - the last saved forecast from") + " " + dhm(g) + " · " + s;
    }
    $i("wx-fh").textContent = s;
  }
  const RCOL = [[0.1, [166, 227, 255], 120], [1, [61, 155, 255], 170], [4, [11, 63, 191], 200], [12, [11, 63, 191], 225]];   // like the radar legend
  const rcol = v => { if (!(v >= 0.05)) return null; if (v <= RCOL[0][0]) return RCOL[0][1].concat(Math.round(RCOL[0][2] * v / RCOL[0][0]));
    for (let i = 1; i < RCOL.length; i++) if (v <= RCOL[i][0]) { const [a, A, x] = RCOL[i - 1], [b, B, y] = RCOL[i], f = (v - a) / (b - a); return A.map((q, k) => Math.round(q + (B[k] - q) * f)).concat(Math.round(x + (y - x) * f)); }
    return RCOL[RCOL.length - 1][1].concat(RCOL[RCOL.length - 1][2]); };
  function gridGo(tt, h, n) {                                     // rain (mm in the hour) or cloud cover (%) of the model over the map
    const cv = $i("wx-cv"), map = $i("wx-map"), dpr = Math.min(2, devicePixelRatio || 1), Wd = map.clientWidth, H = map.clientHeight;
    cv.width = Wd * dpr; cv.height = H * dpr; const c = cv.getContext("2d"); c.setTransform(dpr, 0, 0, dpr, 0, 0); c.clearRect(0, 0, Wd, H);
    const key = K === "radar" ? "p" : "k"; if (!h || !h[key]) return;
    const f = sampler({a: [0, 0, 1, 1], n: n || 5, [key]: h[key]}, key), V = view(), R = 48, off = document.createElement("canvas"); off.width = off.height = R;
    const oc = off.getContext("2d"), id = oc.createImageData(R, R);
    for (let y = 0; y < R; y++) for (let x = 0; x < R; x++) {
      const v = f(V[0] + (x + .5) / R * (V[2] - V[0]), V[1] + (y + .5) / R * (V[3] - V[1])), o = (y * R + x) * 4;
      const col = key === "p" ? rcol(v) : [236, 241, 246, Math.round(Math.max(0, Math.min(100, v)) * 2.1)]; if (!col) continue;
      id.data[o] = col[0]; id.data[o + 1] = col[1]; id.data[o + 2] = col[2]; id.data[o + 3] = col[3]; }
    oc.putImageData(id, 0, 0); c.imageSmoothingEnabled = true; c.drawImage(off, 0, 0, Wd, H);
    const w = S.win, here = Math.max(0, f(w.px / w.size, w.py / w.size));
    $i("wx-cap").textContent = dhm(tt) + " · " + (key === "p" ? "🌧 " + t("Rain at the place") + ": " + (Math.round(here * 10) / 10) + " mm/h" : "☁ " + t("Cloud cover") + ": " + Math.round(here) + " %");
  }
  function stat() {
    const st = $i("wx-stat"); st.classList.remove("warn");
    if (!S) { st.textContent = ""; return; }
    if (!S.on) { st.textContent = t("Weather maps are switched off.") + " "; st.classList.add("warn");
      if (S.admin) { const b = el("button", "", "⛅ " + t("Switch on")); b.type = "button"; b.id = "wx-on"; b.onclick = enable; st.append(b); }
      return; }
    if (S.state === "no location" && !S.win) { st.textContent = t("No location: set the place (Settings › Setup) or allow the location on the phone."); st.classList.add("warn"); return; }
    const errs = Object.keys(S.err || {}), last = Math.max(0, ...Object.values(S.t || {}));
    let s = last ? t("Updated") + " " + dhm(last) : "";
    if (errs.length && (!last || S.now - last > 1800)) { s = "📴 " + t("Offline - the last pictures and the last forecast") + (s ? " · " + s : ""); st.classList.add("warn"); }
    st.textContent = s;
  }
  function pin() {
    const w = S && S.win, p = $i("wx-pin");
    if (!w) { p.hidden = true; return; }
    const x = w.px / w.size * mW() * Z.s + Z.x, y = w.py / w.size * mH() * Z.s + Z.y;      // 5.1.0: the dot follows the zoom
    p.hidden = x < 0 || y < 0 || x > mW() || y > mH(); p.style.left = x + "px"; p.style.top = y + "px";
  }
  const pic = (kind, t_) => "/wetter/bild/" + S.win.key + "/" + kind + "/" + t_ + (kind === "radar" ? ".png" : ".jpg");
  function legend() {
    const L = $i("wx-leg"); L.textContent = "";
    if (K === "radar") [["#a6e3ff", "Light"], ["#3d9bff", "Medium"], ["#0b3fbf", "Heavy"]].forEach(([c]) => { const s = el("span"); const i = el("i"); i.style.background = c; s.append(i); L.append(s); });
    if (K === "wind") [["#6cb6ff", "0–20"], ["#7ee08a", "20–40"], ["#ffd166", "40–60"], ["#ff6b6b", "60+"]].forEach(([c, n]) => { const s = el("span"); const i = el("i"); i.style.background = c; s.append(i, n + " km/h"); L.append(s); });
    if (K === "radar") { const s = el("span", "", "🌧 " + t("Rain radar")); L.append(s); }
    if (K === "temp") {                                            // the colour scale with °C (like the map)
      const w = el("div", "wx-tleg"), bar = el("i", "wx-tbar"), lab = el("span");
      bar.style.background = "linear-gradient(90deg," + TCOL.map(([v, c]) => "rgb(" + c.join(",") + ") " + ((v - TCOL[0][0]) / (TCOL[TCOL.length - 1][0] - TCOL[0][0]) * 100).toFixed(1) + "%").join(",") + ")";
      TCOL.forEach(([v]) => lab.append(el("small", "", v + "°")));
      w.append(bar, lab); L.append(w);
    }
  }
  function thumbs() {
    const box = $i("wx-th"), F = past(); box.textContent = "";      // previews only of the history (the forecast has none)
    if (K === "wind" || K === "temp" || !F.length) return;
    const n = Math.min(8, F.length), seen = new Set();
    for (let k = 0; k < n; k++) {
      const j = n === 1 ? F.length - 1 : Math.round(k * (F.length - 1) / (n - 1)); if (seen.has(j)) continue; seen.add(j);
      const b = el("button"); b.type = "button"; b.dataset.j = j; b.setAttribute("aria-label", dhm(F[j]));
      const im = el("img"); im.loading = "lazy"; im.alt = ""; im.src = "/wetter/bild/" + S.win.key + "/mini-" + K + "/" + F[j] + ".jpg";
      b.append(im, el("small", "", RANGE && RANGE <= 86400 ? hm(F[j]) : dhm(F[j]))); b.onclick = () => { stop(); show(j); }; box.append(b);
    }
  }
  async function show(j) {
    const F = frames(), sl = $i("wx-sl"), img = $i("wx-img"), base = $i("wx-base"), cv = $i("wx-cv"), em = $i("wx-empty"), cap = $i("wx-cap");
    sl.max = Math.max(0, F.length - 1); tlbar();
    if (!S || !S.win || !F.length) {
      img.hidden = true; cv.hidden = true; cap.textContent = ""; futMark(false);
      base.hidden = chPaint() || !(S && S.win && S.base); if (!base.hidden) base.src = "/wetter/bild/" + S.win.key + "/basis/basis.jpg";
      em.hidden = false; em.textContent = S && !S.on ? t("Weather maps are switched off.") : (S && !S.win ? t("No location: set the place (Settings › Setup) or allow the location on the phone.") : t("No pictures yet - MoveEye fetches them in the background (every 10-15 minutes)."));
      return;
    }
    em.hidden = true; IDX = Math.max(0, Math.min(F.length - 1, j)); sl.value = IDX; cap.textContent = dhm(F[IDX]);
    const FU = IDX >= past().length; futMark(FU);                 // 19.12.2026: a picture of the future (forecast of the model)
    base.hidden = chPaint() || !S.base || (K === "sat" && !FU); if (!base.hidden && !base.src.endsWith("/basis.jpg")) base.src = "/wetter/bild/" + S.win.key + "/basis/basis.jpg";
    document.querySelectorAll("#wx-th button").forEach(b => b.classList.toggle("sel", +b.dataset.j === IDX));
    if (FU) {
      img.hidden = true; cv.hidden = false; const tt = F[IDX], hq = K === "radar" && FUT && FUT.q && FUT.q[tt], h = hq || (FUT && FUT.h[tt]), n = hq ? FUT.qn : (FUT && FUT.n) || 5;
      if (hq) $i("wx-fh").textContent = t("Forecast from the weather model - the first 6 h every 15 min and finer, later coarser");
      if (K === "wind") windGo(h ? {t: tt, n, s: h.s, d: h.d} : null);
      else { windStop(); if (K === "temp") tempGo(h ? {t: tt, n, c: h.c} : null); else gridGo(tt, h, n); }
      if (!h) cap.textContent = dhm(tt);
      return;
    }
    if (K === "wind" || K === "temp") {
      img.hidden = true; cv.hidden = false;
      const k0 = K, C = K === "wind" ? WIND : TEMP, tt = F[IDX];
      if (!C[tt]) { const j2 = await load(K + "=" + tt); C[tt] = j2 && j2[k0]; }
      if (K !== k0) return;                                        // another tab meanwhile
      if (K === "wind") windGo(C[tt]); else { windStop(); tempGo(C[tt]); }
    } else {
      cv.hidden = true; windStop(); img.hidden = false; img.src = pic(K, F[IDX]); img.style.opacity = K === "sat" && CH() ? SAT_OP : "";
      const nx = F[IDX + 1]; if (nx) { const p = new Image(); p.src = pic(K, nx); }
    }
  }
  // ---- temperature: a colour map over the ground map (5 × 5 points of Open-Meteo, bilinear, 4.98.0) -----------------------------
  const TCOL = [[-20, [94, 60, 153]], [-10, [44, 123, 182]], [0, [171, 217, 233]], [10, [166, 217, 106]], [20, [253, 174, 97]], [30, [215, 48, 39]], [40, [120, 0, 40]]];
  const tcol = v => { if (v <= TCOL[0][0]) return TCOL[0][1]; for (let i = 1; i < TCOL.length; i++) if (v <= TCOL[i][0]) { const [a, A] = TCOL[i - 1], [b, B] = TCOL[i], f = (v - a) / (b - a); return A.map((x, k) => Math.round(x + (B[k] - x) * f)); } return TCOL[TCOL.length - 1][1]; };
  function tempGo(T) {
    const cv = $i("wx-cv"), map = $i("wx-map"), dpr = Math.min(2, devicePixelRatio || 1), Wd = map.clientWidth, H = map.clientHeight;
    cv.width = Wd * dpr; cv.height = H * dpr; const c = cv.getContext("2d"); c.setTransform(dpr, 0, 0, dpr, 0, 0); c.clearRect(0, 0, Wd, H);
    if (!T || !T.c) { $i("wx-cap").textContent = ""; return; }
    // 5.1.0: drawn for the visible part (zoom); where sharper points are loaded (Open-Meteo, only when zoomed) they count there
    const base = {a: [0, 0, 1, 1], n: T.n || 5, c: T.c}, D = detGrid(T.t), G = D || base, fB = sampler(base, "c"), fD = D ? sampler(D, "c") : null;
    const at = (fx, fy) => (fD && inA(D, fx, fy) ? fD : fB)(fx, fy), V = view(), sx = fx => (fx - V[0]) / (V[2] - V[0]) * Wd, sy = fy => (fy - V[1]) / (V[3] - V[1]) * H;
    const R = 48, off = document.createElement("canvas"); off.width = off.height = R; const oc = off.getContext("2d"), id = oc.createImageData(R, R);
    for (let y = 0; y < R; y++) for (let x = 0; x < R; x++) { const col = tcol(at(V[0] + (x + .5) / R * (V[2] - V[0]), V[1] + (y + .5) / R * (V[3] - V[1]))), o = (y * R + x) * 4; id.data[o] = col[0]; id.data[o + 1] = col[1]; id.data[o + 2] = col[2]; id.data[o + 3] = 150; }
    oc.putImageData(id, 0, 0); c.imageSmoothingEnabled = true; c.drawImage(off, 0, 0, Wd, H);
    c.font = "600 13px system-ui,sans-serif"; c.textAlign = "center"; c.textBaseline = "middle"; c.lineWidth = 3; c.strokeStyle = "rgba(0,0,0,.6)"; c.fillStyle = "#fff";
    const w = S.win, here = at(w.px / w.size, w.py / w.size), pxp = sx(w.px / w.size), pyp = sy(w.py / w.size), n = G.n;
    const gap = (G.a[2] - G.a[0]) / n / (V[2] - V[0]) * Wd, st = gap < 90 ? 2 : 1;            // labels not too close
    for (let b = 0; b < n; b += st) for (let a = 0; a < n; a += st) { const v = G.c[b * n + a]; if (v == null) continue;
      const x = sx(G.a[0] + (a + .5) / n * (G.a[2] - G.a[0])), y = sy(G.a[1] + (b + .5) / n * (G.a[3] - G.a[1])), s = Math.round(v) + "°";
      if (x < 10 || y < (Z.s > 1 ? 38 : 10) || x > Wd - 10 || y > H - (Z.s > 1 ? 36 : 10) || Math.hypot(x - pxp, y - pyp) < 26) continue;   // not under «🔍 …» / «⤢» / the caption   // not under the dot of the place (its value is in the caption)
      c.strokeText(s, x, y); c.fillText(s, x, y); }
    $i("wx-cap").textContent = dhm(T.t) + " · " + t("Temperature at the place") + ": " + Math.round(here) + " °C";
  }
  // ---- wind: particles over the map (5 × 5 points of Open-Meteo, bilinear) -------------------------------------------------------
  function windStop() { if (ANIM) cancelAnimationFrame(ANIM); ANIM = null; }
  function windGo(W) {
    windStop(); const cv = $i("wx-cv"), map = $i("wx-map"), dpr = Math.min(2, devicePixelRatio || 1);
    const Wd = map.clientWidth, H = map.clientHeight; cv.width = Wd * dpr; cv.height = H * dpr; const c = cv.getContext("2d"); c.setTransform(dpr, 0, 0, dpr, 0, 0);
    c.clearRect(0, 0, Wd, H);
    if (!W || !W.s) return;
    // 5.1.0: the visible part (zoom); the sharper points (only when zoomed) where they are loaded
    const uv = G => { const U = [], V_ = []; G.s.forEach((s, i) => { const d = (G.d[i] || 0) * Math.PI / 180; s = s || 0; U.push(-Math.sin(d) * s); V_.push(Math.cos(d) * s); });
      return [sampler({a: G.a, n: G.n, u: U}, "u"), sampler({a: G.a, n: G.n, v: V_}, "v"), U, V_]; };
    const base = {a: [0, 0, 1, 1], n: W.n || 5, s: W.s, d: W.d}, D = detGrid(W.t), G = D || base, FB = uv(base), FD = D ? uv(D) : null, VW = view();
    const atf = (fx, fy) => { const F = FD && inA(D, fx, fy) ? FD : FB; return [F[0](fx, fy), F[1](fx, fy)]; };
    const at = (x, y) => atf(VW[0] + x / Wd * (VW[2] - VW[0]), VW[1] + y / H * (VW[3] - VW[1]));
    const n = G.n, U = (FD || FB)[2], V = (FD || FB)[3], gx = a => ((G.a[0] + (a + .5) / n * (G.a[2] - G.a[0])) - VW[0]) / (VW[2] - VW[0]) * Wd, gy = b => ((G.a[1] + (b + .5) / n * (G.a[3] - G.a[1])) - VW[1]) / (VW[3] - VW[1]) * H;
    const col = s => s < 20 ? "#6cb6ff" : s < 40 ? "#7ee08a" : s < 60 ? "#ffd166" : "#ff6b6b";
    const w = S.win, here = atf(w.px / w.size, w.py / w.size), sp = Math.hypot(here[0], here[1]);
    const dirs = ["N", "NO", "O", "SO", "S", "SW", "W", "NW"], dir = dirs[Math.round(((Math.atan2(-here[0], here[1]) * 180 / Math.PI) + 360) % 360 / 45) % 8];
    $i("wx-cap").textContent = dhm(W.t) + " · " + t("Wind at the place") + ": " + Math.round(sp) + " km/h " + t("from") + " " + dir;
    if (RED) {                                                     // reduced motion: arrows instead of particles
      for (let a = 0; a < n; a++) for (let b = 0; b < n; b++) { const x = gx(a), y = gy(b), s = G.s[b * n + a] || 0, u = U[b * n + a], v = V[b * n + a], L = 14 + s / 3, m = Math.hypot(u, v) || 1;
        if (x < 0 || y < 0 || x > Wd || y > H) continue;
        c.strokeStyle = col(s); c.lineWidth = 3; c.beginPath(); c.moveTo(x - u / m * L / 2, y - v / m * L / 2); c.lineTo(x + u / m * L / 2, y + v / m * L / 2); c.stroke();
        c.beginPath(); c.arc(x + u / m * L / 2, y + v / m * L / 2, 3.5, 0, 7); c.fillStyle = col(s); c.fill(); }
      return;
    }
    const N = Math.round(Math.min(900, Wd * H / 450)), P = [];
    const born = () => ({x: Math.random() * Wd, y: Math.random() * H, a: 20 + Math.random() * 60});
    for (let i = 0; i < N; i++) P.push(born());
    const step = () => {
      c.globalCompositeOperation = "destination-in"; c.fillStyle = "rgba(0,0,0,.92)"; c.fillRect(0, 0, Wd, H); c.globalCompositeOperation = "source-over";
      c.lineWidth = 1.6;
      for (const p of P) {
        const [u, v] = at(p.x, p.y), s = Math.hypot(u, v), k = .045 * Wd / 400;
        const nx = p.x + u * k, ny = p.y + v * k; c.strokeStyle = col(s); c.beginPath(); c.moveTo(p.x, p.y); c.lineTo(nx, ny); c.stroke();
        p.x = nx; p.y = ny; p.a--; if (p.a < 0 || p.x < 0 || p.y < 0 || p.x > Wd || p.y > H) Object.assign(p, born());
      }
      ANIM = requestAnimationFrame(step);
    };
    step();
  }
  // ---- 5.1.0 zoom (Besitzer 16.12.2026, Variante B: zwei Finger + Doppeltipp, «⤢ zurück», bei allen Karten) ------------------------
  // The pictures (ground map, radar, satellite) sit in #wx-zl and are only enlarged (CSS); temperature and wind are drawn for the
  // visible part. Zoomed in (≥ ZDET) on 🌡 / 💨: once the fingers are off, ONE request for sharper points of the visible part and all
  // hours of the period (/api/wetter?detail=1, cache on the Pi and here) - never by itself; playing keeps the zoom.
  const ZMAX = 5, ZDET = 1.8, Z = {s: 1, x: 0, y: 0}, ZP = new Map(), DET = [], DETQ = {};
  let zpin = null, zmoved = 0, ztap = {t: 0, x: 0, y: 0}, ZT = null, ZST = "", ZRAF = 0, ZKEY = "";
  const mapEl = $i("wx-map"), zl = $i("wx-zl"), mW = () => mapEl.clientWidth || 1, mH = () => mapEl.clientHeight || 1;
  function view() { return [-Z.x / (mW() * Z.s), -Z.y / (mH() * Z.s), (mW() - Z.x) / (mW() * Z.s), (mH() - Z.y) / (mH() * Z.s)]; }
  function sampler(G, key) {                                      // bilinear over a grid {a: [x0, y0, x1, y1] of the window, n, [key]}
    const n = G.n, A = G[key] || [], ok = A.filter(v => v != null), mean = ok.length ? ok.reduce((p, q) => p + q, 0) / ok.length : 0, B = A.map(v => v == null ? mean : v), [a0, b0, a1, b1] = G.a;
    return (fx, fy) => { const gx = Math.max(0, Math.min(n - 1.001, (fx - a0) / (a1 - a0) * n - .5)), gy = Math.max(0, Math.min(n - 1.001, (fy - b0) / (b1 - b0) * n - .5));
      const i = Math.floor(gx), k = Math.floor(gy), u = gx - i, w = gy - k;
      return B[k * n + i] * (1 - u) * (1 - w) + B[k * n + i + 1] * u * (1 - w) + B[(k + 1) * n + i] * (1 - u) * w + B[(k + 1) * n + i + 1] * u * w; };
  }
  const inA = (G, fx, fy) => fx >= G.a[0] && fx <= G.a[2] && fy >= G.a[1] && fy <= G.a[3];
  function detGrid(tt) {                                          // the sharper points of this hour that cover the visible part (or null)
    if (Z.s < ZDET - .001) return null; const V = view(), e = 1e-3;
    for (let i = DET.length - 1; i >= 0; i--) { const D = DET[i], h = D.h[tt];
      if (h && D.a[0] <= V[0] + e && D.a[1] <= V[1] + e && D.a[2] >= V[2] - e && D.a[3] >= V[3] - e) return {a: D.a, n: D.n, c: h.c, s: h.s, d: h.d, t: tt}; }
    return null;
  }
  function znote() {
    const zn = $i("wx-zn"); if (Z.s <= 1.001 || K === "fc") { zn.textContent = ""; return; }
    const sharp = (K === "wind" || K === "temp") && IDX >= 0 && detGrid(frames()[IDX]);
    zn.textContent = ZST === "load" ? "⏳" : sharp ? "🔍 " + t("sharper data loaded") : "🔍 " + t("only enlarged");
  }
  function zredraw() { if (ZRAF) return; ZRAF = requestAnimationFrame(() => { ZRAF = 0; if ((K === "wind" || K === "temp" || (K !== "fc" && IDX >= past().length)) && IDX >= 0) show(IDX); }); }
  function zpaint() {
    const W = mW(), H = mH(); Z.s = Math.max(1, Math.min(ZMAX, Z.s)); Z.x = Math.min(0, Math.max(W - W * Z.s, Z.x)); Z.y = Math.min(0, Math.max(H - H * Z.s, Z.y));
    if (Z.s <= 1.001) { Z.s = 1; Z.x = 0; Z.y = 0; }
    zl.style.transform = Z.s > 1 ? "translate(" + Z.x + "px," + Z.y + "px) scale(" + Z.s + ")" : "";
    mapEl.classList.toggle("zoomed", Z.s > 1); $i("wx-zr").hidden = Z.s <= 1; chPaint(); pin(); znote(); zredraw();
  }
  // ---- 5.3.0 (Besitzer 18.12.2026, «Schweizer Karte als Grundkarte»): the middle of the window in Switzerland and the offline map
  // (639zzq) loaded -> its map (MapLibre, kqBg: same centre and scale) under the layers instead of NASA; it follows the zoom with its own
  // camera (sharp vector map, not enlarged like the pictures). Radar, temperature and wind are transparent already, the satellite
  // gets SAT_OP. Without the package / outside Switzerland: NASA exactly as before.
  const SAT_OP = .72;
  const CH = () => !!(S && S.on && S.win && S.ch && S.win.size && window.kqBg && window.KQ && KQ.on);
  function chPaint() {
    const w = S && S.win, at = $i("wx-kqat"); let on = CH() && K !== "fc";
    if (on) {                                                     // the visible part (zoom) in world px of the window's zoom -> kqBg
      const V = view(), k = mW() * Z.s / w.size, X = w.x0 + (V[0] + V[2]) / 2 * w.size, Y = w.y0 + (V[1] + V[3]) / 2 * w.size;
      on = !!kqBg(mapEl, X * k, Y * k, w.z + Math.log2(k));
    }
    if (mapEl.__kq) mapEl.__kq.w.hidden = !on;
    if (on && !at.classList.contains("kq-attr")) KQ.at(at);
    at.hidden = !on; mapEl.classList.toggle("wx-ch", on);
    return on;
  }
  function zoomAt(f, px, py) { const s2 = Math.max(1, Math.min(ZMAX, Z.s * f)), k = s2 / Z.s; Z.x = px - (px - Z.x) * k; Z.y = py - (py - Z.y) * k; Z.s = s2; zpaint(); }
  function zreset() { clearTimeout(ZT); Z.s = 1; Z.x = 0; Z.y = 0; zpaint(); }
  function zdetail() {                                            // only after a real zoom in, never by itself
    clearTimeout(ZT); if (!(K === "wind" || K === "temp") || Z.s < ZDET || !S || !S.on || !S.win) { znote(); return; }
    ZT = setTimeout(async () => {
      const F = frames(); if (!F.length) return; const g = 32, V = view();
      const a = [Math.floor(V[0] * g) / g, Math.floor(V[1] * g) / g, Math.ceil(V[2] * g) / g, Math.ceil(V[3] * g) / g].map(x => Math.max(0, Math.min(1, x)));
      const q = "detail=1&a=" + a.map(x => x.toFixed(5)).join(",") + "&von=" + F[0] + "&bis=" + F[F.length - 1];
      if (DETQ[q]) { znote(); return; }
      DETQ[q] = 1; ZST = "load"; znote();
      let j = null; try { const r = await fetch("/api/wetter?" + q); j = await r.json(); } catch (e) { j = null; }
      ZST = ""; if (!j || !j.ok || !Array.isArray(j.h)) { delete DETQ[q]; znote(); return; }
      const h = {}; j.h.forEach(x => { h[x.t] = x; }); DET.push({a: j.a, n: j.n, h}); if (DET.length > 12) DET.shift();
      znote(); zredraw();
    }, 600);
  }
  const zpos = e => { const r = mapEl.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
  mapEl.addEventListener("pointerdown", e => {
    if (e.target && e.target.closest && e.target.closest("#wx-zr")) return;
    if (e.pointerType === "mouse" && e.button) return; ZP.set(e.pointerId, zpos(e)); if (ZP.size === 1) zmoved = 0; zpin = null;
    if (ZP.size > 1 || Z.s > 1) { try { mapEl.setPointerCapture(e.pointerId); } catch (_) {} }
  });
  mapEl.addEventListener("pointermove", e => {
    if (!ZP.has(e.pointerId)) return; const p = zpos(e), o = ZP.get(e.pointerId); ZP.set(e.pointerId, p);
    if (ZP.size === 1) { zmoved += Math.abs(p[0] - o[0]) + Math.abs(p[1] - o[1]); if (Z.s > 1) { Z.x += p[0] - o[0]; Z.y += p[1] - o[1]; zpaint(); } return; }
    const [a, b] = [...ZP.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]), m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
    if (zpin && zpin.d > 0) { Z.x += m[0] - zpin.m[0]; Z.y += m[1] - zpin.m[1]; zoomAt(d / zpin.d, m[0], m[1]); }
    zpin = {d, m}; zmoved += 99;
  });
  const zup = e => { if (!ZP.has(e.pointerId)) return; const p = ZP.get(e.pointerId); ZP.delete(e.pointerId); if (ZP.size < 2) zpin = null;
    if (ZP.size) return;
    if (e.type === "pointerup" && zmoved < 12) {                     // double tap: 2.5× at the finger, or back
      const now = Date.now();
      if (now - ztap.t < 350 && Math.abs(p[0] - ztap.x) < 30 && Math.abs(p[1] - ztap.y) < 30) { ztap.t = 0; if (Z.s > 1.6) zreset(); else zoomAt(2.5 / Z.s, p[0], p[1]); }
      else ztap = {t: now, x: p[0], y: p[1]};
    }
    zdetail(); };
  ["pointerup", "pointercancel"].forEach(n => mapEl.addEventListener(n, zup));
  mapEl.addEventListener("dblclick", e => e.preventDefault());
  // the browser itself must not zoom / scroll the page while two fingers (or one on the zoomed map) move it (iPhone: gesture events)
  ["touchstart", "touchmove"].forEach(n => mapEl.addEventListener(n, e => { if (e.touches.length > 1 || Z.s > 1) e.preventDefault(); }, {passive: false}));
  ["gesturestart", "gesturechange", "gestureend"].forEach(n => mapEl.addEventListener(n, e => e.preventDefault()));
  mapEl.addEventListener("wheel", e => { if (!e.ctrlKey && Z.s <= 1) return; e.preventDefault(); const p = zpos(e); zoomAt(e.deltaY < 0 ? 1.15 : 1 / 1.15, p[0], p[1]); zdetail(); }, {passive: false});
  $i("wx-zr").onclick = e => { e.stopPropagation(); zreset(); };
  window.WX_ZOOM = {state: () => ({s: Z.s, x: Z.x, y: Z.y, view: view(), det: DET.length, st: ZST, note: $i("wx-zn").textContent, k: K, idx: IDX, play: !!PLAY,
                                   ch: !!(mapEl.__kq && !mapEl.__kq.w.hidden), np: past().length, nf: fut().length, fut: IDX >= 0 && IDX >= past().length,
                                   fr: FR, futn: FUT ? Object.keys(FUT.h).length : 0}),
                    zoomAt: (f, x, y) => { zoomAt(f, x == null ? mW() / 2 : x, y == null ? mH() / 2 : y); zdetail(); }, reset: () => zreset()};
  function stop() { if (PLAY) { clearInterval(PLAY); PLAY = null; } $i("wx-play").textContent = "▶"; $i("wx-play").setAttribute("aria-label", t("Play")); }
  $i("wx-play").onclick = () => {
    if (PLAY) { stop(); return; }
    const F = frames(); if (F.length < 2) return; const np = past().length, st = Math.max(1, Math.ceil(np / 60)), stf = Math.max(1, Math.ceil((F.length - np) / 36));
    // 19.12.2026: from the history over «now» into the forecast - at «now» (the start position) ▶ begins at the oldest picture
    let j = IDX >= F.length - 1 || IDX === nowIdx() ? 0 : IDX; $i("wx-play").textContent = "⏸"; $i("wx-play").setAttribute("aria-label", t("Pause"));
    if (j === 0 && IDX !== 0) show(0);
    PLAY = setInterval(() => { j = j < np - 1 ? Math.min(np - 1, j + st) : j + stf; if (j >= F.length) { j = F.length - 1; show(j); stop(); return; } show(j); }, K === "wind" || K === "temp" ? 1200 : 450);
  };
  $i("wx-sl").oninput = e => { stop(); show(+e.target.value); };
  document.querySelectorAll("#wx-rng button").forEach(b => b.onclick = () => { stop(); RANGE = +b.dataset.r; paintRange(); thumbs(); show(nowIdx()); zdetail(); });
  document.querySelectorAll("#wx-frng button").forEach(b => b.onclick = () => { stop(); FR = +b.dataset.f; paintRange(); show(nowIdx()); zdetail(); });
  function paintRange() { document.querySelectorAll("#wx-rng button").forEach(b => { b.classList.toggle("sel", +b.dataset.r === RANGE); b.classList.toggle("sec", +b.dataset.r !== RANGE); });
    document.querySelectorAll("#wx-frng button").forEach(b => { b.classList.toggle("sel", +b.dataset.f === FR); b.classList.toggle("sec", +b.dataset.f !== FR); }); }
  // ---- forecast chart (SVG) ------------------------------------------------------------------------------------------------------------
  function fc() {                                                 // 4.98.0: a tapped day = only this day (0-24 h) + a list of hours
    const F = S && S.fc, box = $i("wx-days"), sv = $i("wx-chart"), hl = $i("wx-hours"); box.textContent = ""; sv.textContent = ""; hl.textContent = "";
    const NS = "http://www.w3.org/2000/svg", E = (n, a, txt) => { const e = document.createElementNS(NS, n); for (const k in a) e.setAttribute(k, a[k]); if (txt != null) e.textContent = txt; sv.appendChild(e); return e; };
    if (!F || !F.hourly || !F.hourly.time) { DAY = null; $i("wx-fcd").hidden = true; hl.hidden = true; E("text", {x: 360, y: 160, "text-anchor": "middle", fill: "currentColor", "font-size": 16}, t("No pictures yet - MoveEye fetches them in the background (every 10-15 minutes).").split(" - ")[0]); return; }
    const D = F.daily || {}, h = F.hourly;
    if (DAY && !h.time.some(s => s.slice(0, 10) === DAY)) DAY = null;
    const dname = (d, o) => new Date(d + "T12:00").toLocaleDateString(LOC(), o);
    (D.time || []).slice(0, 7).forEach((d, i) => {
      const c = el("button", "wx-day" + (DAY === d ? " sel" : "")); c.type = "button"; c.setAttribute("aria-pressed", DAY === d ? "true" : "false");
      c.append(el("b", "", dname(d, {weekday: "short"})), el("span", "ic", icon((D.weather_code || [])[i])));
      const mx = el("span", "mx", Math.round((D.temperature_2m_max || [])[i]) + "°"), mn = el("span", "mn", " " + Math.round((D.temperature_2m_min || [])[i]) + "°");
      c.append(mx, mn, el("span", "pr", (Math.round(((D.precipitation_sum || [])[i] || 0) * 10) / 10) + " mm"));
      c.onclick = () => { DAY = DAY === d ? null : d; fc(); }; box.append(c);
    });
    $i("wx-fcd").hidden = !DAY; if (DAY) $i("wx-fcdt").textContent = dname(DAY, {weekday: "long", day: "numeric", month: "numeric"});
    const IX = h.time.map((s, i) => i).filter(i => !DAY || h.time[i].slice(0, 10) === DAY), pick = A => IX.map(i => (A || [])[i]);
    const TM = pick(h.time), T = pick(h.temperature_2m), P = pick(h.precipitation), G = pick(h.wind_gusts_10m), C = pick(h.weather_code), CA = pick(h.cape), n = TM.length;
    const VW = Math.max(320, Math.min(900, Math.round(sv.getBoundingClientRect().width) || 720)); sv.setAttribute("viewBox", "0 0 " + VW + " 320");
    const X0 = 40, X1 = VW - 44, Y0 = 34, Y1 = 260, span = DAY ? 24 : Math.max(1, n - 1), x = i => X0 + (X1 - X0) * i / span;
    const tv = T.filter(v => v != null), tmin = Math.floor(Math.min(...tv) / 5) * 5 - 5, tmax = Math.ceil(Math.max(...tv) / 5) * 5 + 5;
    const ty = v => Y1 - (v - tmin) / (tmax - tmin) * (Y1 - Y0), gmax = Math.max(60, ...G.filter(v => v != null)), gy = v => Y1 - v / gmax * (Y1 - Y0);
    const pmax = Math.max(4, ...P.filter(v => v != null)), ph = v => v / pmax * 90, bw = DAY ? Math.max(4, (X1 - X0) / 24 * .55) : 3.2;
    const thr = i => [95, 96, 99].includes(C[i]) || (CA[i] != null && CA[i] >= (S.cape || 1500));
    for (let v = tmin; v <= tmax; v += 5) { E("line", {x1: X0, x2: X1, y1: ty(v), y2: ty(v), stroke: "currentColor", "stroke-opacity": .12}); E("text", {x: X0 - 6, y: ty(v) + 4, "text-anchor": "end", "font-size": 11, fill: "#ff9f43"}, v + "°"); }
    E("text", {x: X1 + 6, y: Y0 + 4, "font-size": 11, fill: "#9aa6b2"}, Math.round(gmax)); E("text", {x: X1 + 6, y: Y0 + 16, "font-size": 9, fill: "#9aa6b2"}, "km/h");
    if (DAY) for (let hh = 0; hh <= 24; hh += 3) { E("line", {x1: x(hh), x2: x(hh), y1: Y0 - 10, y2: Y1, stroke: "currentColor", "stroke-opacity": hh % 12 ? .08 : .22}); E("text", {x: x(hh), y: Y1 + 22, "text-anchor": "middle", "font-size": 12, fill: "currentColor"}, String(hh).padStart(2, "0")); }
    TM.forEach((s, i) => {
      if (!DAY && s.slice(11, 13) === "00" && i) { E("line", {x1: x(i), x2: x(i), y1: Y0 - 10, y2: Y1, stroke: "currentColor", "stroke-opacity": .25}); }
      if (!DAY && s.slice(11, 13) === "12") E("text", {x: x(i), y: Y1 + 28, "text-anchor": "middle", "font-size": 12, fill: "currentColor"}, dname(s.slice(0, 10), VW >= 520 ? {weekday: "short", day: "numeric"} : {weekday: "short"}));
      const p = P[i] || 0, xi = DAY ? x(i + .5) : x(i); if (p > 0) E("rect", {x: xi - bw / 2, y: Y1 - ph(p), width: bw, height: ph(p), fill: "#3d9bff", "fill-opacity": .8});
      if (thr(i) && (i === 0 || !thr(i - 1))) E("text", {x: xi, y: Y0 - 12, "text-anchor": "middle", "font-size": 14}, "⚡");
    });
    const line = (A, f, col, dash) => { let d = ""; A.forEach((v, i) => { if (v == null) return; d += (d ? "L" : "M") + x(i).toFixed(1) + "," + f(v).toFixed(1); }); E("path", Object.assign({d, fill: "none", stroke: col, "stroke-width": 2.2, "stroke-linejoin": "round"}, dash ? {"stroke-dasharray": "5 4", "stroke-width": 1.6} : {})); };
    line(G, gy, "#9aa6b2", true); line(T, ty, "#ff9f43");
    const now = Date.now() / 1000, ep = s => Date.parse(s + ":00Z") / 1000 - (F.off || 0);
    if (DAY) { const e0 = ep(DAY + "T00:00"), fr = (now - e0) / 3600; if (fr > 0 && fr < 24) E("line", {x1: x(fr), x2: x(fr), y1: Y0 - 10, y2: Y1, stroke: "#ff4d4d", "stroke-width": 1.5}); }
    else { const i0 = TM.findIndex(s => ep(s) > now); if (i0 > 0) { E("line", {x1: x(i0), x2: x(i0), y1: Y0 - 10, y2: Y1, stroke: "#ff4d4d", "stroke-width": 1.5}); } }
    E("line", {x1: X0, x2: X1, y1: Y1, y2: Y1, stroke: "currentColor", "stroke-opacity": .35});
    hl.hidden = !DAY; if (!DAY) return;
    for (let i = 0; i < n; i += 3) {                                // every 3 hours: the hour, the worst weather, °C, rain (sum), the strongest gust
      const B = [i, i + 1, i + 2].filter(k => k < n), hh = TM[i].slice(11, 13), he = String(Math.min(24, +hh + 3)).padStart(2, "0");
      const code = Math.max(...B.map(k => C[k] == null ? -1 : C[k])), rain = B.reduce((a, k) => a + (P[k] || 0), 0), gu = Math.max(0, ...B.map(k => G[k] || 0));
      const li = el("li"); li.append(el("span", "", hh + "–" + he), el("span", "", code >= 0 ? icon(code) : "·"), el("span", "mx", T[i] == null ? "–" : Math.round(T[i]) + "°"),
        el("span", "rn", (Math.round(rain * 10) / 10) + " mm"), el("span", "gu", "💨 " + Math.round(gu) + " km/h")); hl.append(li);
    }
  }
  $i("wx-fc7").onclick = () => { DAY = null; fc(); };
  // ---- settings (only the administrator): MWFX.level, like every sub-menu -------------------------------------------------------------
  let LV = null;
  function setRow(box, key, label, hint, val, off) {
    const r = el("div", "wx-row"), l = el("label"), cb = el("input"); cb.type = "checkbox"; cb.id = "wx-k-" + key; cb.checked = !!val; l.htmlFor = cb.id;
    l.append(t(label)); if (hint || off) l.append(el("small", "", off ? t("first switch on the weather maps") : t(hint))); r.append(l, cb); box.append(r);
    cb.disabled = !!off; if (off) r.classList.add("off");
    cb.onchange = async () => { if (key === "on" && cb.checked) { if (!(await enable())) cb.checked = false; return; } setK(key, cb.checked); }; return cb;
  }
  function slRow(box, key, label, lo, hi, st, val, on) {
    const w = el("div", "wx-sl" + (on === false ? " off" : "")), s = el("input"), b = el("b", "", val); s.type = "range"; s.min = lo; s.max = hi; s.step = st; s.value = val;
    s.setAttribute("aria-label", t(label)); s.oninput = () => b.textContent = s.value; s.onchange = () => setK(key, +s.value);
    w.append(el("span", "", t(label)), s, b); box.append(w);
  }
  async function setK(k, v) { const r = await post("/api/wetter", {action: "set", key: k, value: v}); if (!r.ok) toast(t(r.error || "not possible")); if (r.state) { S = r.state; paintSet(); stat(); } }
  function paintSet() {
    const box = $i("wx-set"); if (!S || !S.admin || !S.cfg) return; const c = S.cfg, st = S.storm || {}; box.textContent = "";
    setRow(box, "on", "Save weather maps in the background (also when the page is closed)", "The map services are free only for private use.", c.on);
    box.append(el("h3", "", t("Warnings (push)")));
    setRow(box, "storm_on", "Storm / gusts", "= the storm warning (air pressure, wind meter)", st.storm_on);
    setRow(box, "storm_forecast", "also from the forecast (gusts in the next 12 hours)", "", st.storm_forecast);
    slRow(box, "storm_wind", "from wind / gusts of (km/h)", 20, 120, 5, st.storm_wind, !!st.storm_on);
    setRow(box, "thunder", "Thunderstorm", "probability from the forecast - no real lightning", c.thunder, !c.on);
    slRow(box, "cape", "from an energy of (CAPE, J/kg)", 300, 4000, 100, c.cape, c.thunder); slRow(box, "thunder_h", "look ahead (hours)", 1, 24, 1, c.thunder_h, c.thunder);
    setRow(box, "rain", "Rain is coming closer", "from the rain radar, about 30-60 minutes before", c.rain, !c.on);
    slRow(box, "rain_km", "warn from a distance of (km)", 5, 60, 1, c.rain_km, c.rain);
    setRow(box, "frost", "Frost / heat", "next 24 hours from the forecast", c.frost, !c.on);
    slRow(box, "frost_c", "frost from (°C)", -15, 5, 1, c.frost_c, c.frost); slRow(box, "heat_c", "heat from (°C)", 25, 42, 1, c.heat_c, c.frost);
    slRow(box, "cool_h", "the same warning again at the earliest after (hours)", 1, 24, 1, c.cool_h);
    const bt = el("div", "wx-btns"), tb = el("button", "", "🔔 " + t("Send a test warning")); tb.type = "button";
    tb.onclick = async () => { const r = await post("/api/wetter", {action: "test"}); if (r.state) S = r.state; toast(r.sent ? t("Test warning sent.") : t("Push messages are not set up - only written into the log.")); paintSet(); };
    bt.append(tb); box.append(bt);
    if (!S.push) box.append(el("p", "wx-stat warn", t("Push messages are not set up - only written into the log.")));
    box.append(el("h3", "", t("Last warnings")));
    const ul = el("ul", "wx-warns"); (S.warns || []).forEach(w => { const li = el("li", "", w.text); li.prepend(el("small", "", dhm(w.t) + (w.test ? " · Test" : ""))); ul.append(li); });
    if (!(S.warns || []).length) ul.append(el("li", "", t("none yet"))); box.append(ul);
    box.append(el("h3", "", t("Storage")));
    slRow(box, "days", "keep (days)", 1, 14, 1, c.days); slRow(box, "mb", "at most (MB)", 20, 2000, 10, c.mb);
    box.append(el("p", "wx-stat", t("in use") + ": " + (S.used_mb || 0) + " MB"));
    const lw = el("div", "wx-sl"), li = el("input", "wx-in"); li.value = c.sat_layer; li.setAttribute("aria-label", t("Satellite layer (EUMETView)"));
    li.onchange = () => setK("sat_layer", li.value.trim()); lw.style.gridTemplateColumns = "1fr"; lw.append(el("span", "", t("Satellite layer (EUMETView)")), li); box.append(lw);
    const b2 = el("div", "wx-btns"), nb = el("button", "sec", "⟳ " + t("Fetch now")); nb.type = "button";
    nb.onclick = async () => { await post("/api/wetter", {action: "now"}); toast("⟳"); setTimeout(refresh, 8000); }; b2.append(nb); box.append(b2);
    $i("wx-open-s").textContent = [st.storm_on && t("Storm / gusts"), c.on && c.thunder && t("Thunderstorm"), c.on && c.rain && t("Rain is coming closer"), c.on && c.frost && t("Frost / heat")].filter(Boolean).join(" · ");
  }
  $i("wx-open").onclick = () => {
    const box = $i("wx-set"); paintSet(); box.hidden = false;
    const close = () => { box.hidden = true; if (LV) { const l = LV; LV = null; l.close(); } };
    LV = window.MWFX && MWFX.level ? MWFX.level(box, {ic: "🔔", title: t("Warnings & storage"), back: close, hide: [$i("wx-mapbox"), $i("wx-fcbox"), $i("wx-open"), $i("wx-tabs"), $i("wx-stat"), $i("wx-title"), $i("wx-src")]}) : null;
    if (!LV) box.scrollIntoView({block: "start"});
  };
  function tab(k) {
    stop(); K = k; document.querySelectorAll("#wx-tabs button").forEach(b => { b.classList.toggle("sel", b.dataset.k === K); b.classList.toggle("sec", b.dataset.k !== K); b.setAttribute("aria-selected", b.dataset.k === K); });
    $i("wx-mapbox").hidden = K === "fc"; $i("wx-fcbox").hidden = K !== "fc";
    if (K === "fc") { windStop(); fc(); return; }
    if ((K === "wind" || K === "temp") && RANGE === 7200) RANGE = 86400;
    paintRange(); legend(); thumbs(); show(nowIdx()); znote(); zdetail();
  }
  document.querySelectorAll("#wx-tabs button").forEach(b => b.onclick = () => tab(b.dataset.k));
  async function refresh() {
    const j = await load(); if (!j || !j.ok) return; const keep = PLAY || (IDX >= 0 && IDX !== nowIdx());
    S = j; await futLoad(); stat(); $i("wx-open").hidden = !S.admin;
    const wk = (S.win && S.win.key) || ""; if (ZKEY && wk !== ZKEY) { DET.length = 0; for (const k in DETQ) delete DETQ[k]; zreset(); } ZKEY = wk; chPaint(); pin();
    if (S.admin && !$i("wx-set").hidden) paintSet(); else if (S.admin) paintSet();
    if (FIRST) { FIRST = false; tab(K); return; }
    if (K === "fc") fc(); else if (!keep) { thumbs(); show(nowIdx()); } else tlbar();
  }
  addEventListener("resize", () => { zpaint(); if (K !== "fc" && IDX >= 0 && (K === "wind" || IDX >= past().length)) show(IDX); if (K === "fc") fc(); });
  await refresh(); setInterval(() => { if (!document.hidden) refresh(); }, 120000);
  } finally { if (window.MWBAU) MWBAU.fertig("seite"); }
})();
</script>
</body></html>
"""
