#@ MoveEye – Teil 639zzzzzzzzzzzp: «📦 Pakete» – eine zentrale Liste aller optionalen Pakete (Karten, Stimmen, KI, Spiele) unter Einstellungen › System & Updates (Web + Fenster, nur Administrator): Grösse und Stand je Paket, «Alle laden» / «Ausgewählte laden» nacheinander mit Gesamtfortschritt, vorher Summe + Platzprüfung, Pause während eines Alarms; geladen wird mit den bestehenden Download-Funktionen; einmal nach der Erst-Einrichtung der Hinweis «Für unterwegs: jetzt alle Pakete laden?». Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: update, programm
#@ Einstieg: PAKETE (Register, Programmtext in der ZIP: PAKETE_PY), pk_entry(), pk_state(), pk_start(), pk_cancel(), pk_api(), pk_hint(),
#@    _ra_639zzzzzzzzzzzp_pakete() (ROLE_HOOKS), _639zzzzzzzzzzzp_routes() (ROUTE_HOOKS: /api/pakete (GET, POST)), _um_639zzzzzzzzzzzp() (CFG_MIGRATIONS)
#@ Überschreibt: App._build_section (639zzzzzzzzzzu_pi_system_updates)
#@ Startet: –
#@ Tests: werkzeuge/pakete_test.py, werkzeuge/rollen_gleich_test.py, pk_selftest
#@ Entscheide: Pakete-Seite nur für Admin, Gruppen Karten / Stimmen / KI / Spiele / Medien, «Alle laden» + «Ausgewählte laden» nacheinander,
#@    Summe + Platzprüfung vorher, Pause bei Alarm, Knöpfe an den einzelnen Orten bleiben, Hinweis einmal nach der Erst-Einrichtung (Besitzer 18.12.2026 23:57);
#@    KI-Modell (170) und eigenes Modell (195) nicht vorgewählt, nie in «Alle laden», Hinweis «schaltet die KI-Erkennung ein» (Besitzer 19.12.2026 00:47)
# ----------------------------------------------------------------------------
# Entscheid des Besitzers (18.12.2026 23:57, mit Codewort, wörtlich der Vorschlag):
#   «Neue Seite Einstellungen › 📦 Pakete, nur für Admin. Eine zentrale Liste aller optionalen Pakete, nach Gruppen: Karten, Stimmen, KI,
#   Spiele, Medien. Zu jedem Paket Grösse und Stand (✅ geladen · ⬆ Update · ⬜ fehlt) und ein Häkchen. «Alle laden» und «Ausgewählte laden»:
#   Die Pakete laden nacheinander, mit Gesamtfortschritt und Summe der Grösse. Vorher wird der freie Platz geprüft. Geladen wird mit den
#   bestehenden Download-Funktionen. Es kommt nichts doppelt dazu, die Knöpfe an den einzelnen Orten bleiben. Nach der Erst-Einrichtung
#   erscheint einmal der Hinweis «Für unterwegs: jetzt alle Pakete laden?».» – Während eines Alarms pausiert das Laden.
# Umsetzung:
#   Register  PAKETE (im Literal PAKETE_PY): ein Eintrag je Paket, gebaut mit pk_entry(...) – ein neues Paket = EINE Zeile
#             «PAKETE.append(pk_entry(...))» (hier oder im eigenen Teil nach diesem). Die Funktionen werden erst beim Aufruf gesucht
#             (lazy): fehlt ein Teil oder die ZIP, zeigt der Eintrag «kommt mit einem Update».
#   Stand     ok = geladen · upd = eine ältere Fassung ist da (Marke der alten Nummer, Karte ohne Topo, FOTAQ alter Motor) · fehlt ·
#             spaeter = noch nicht freigegeben / hier nicht möglich (Knopf grau).
#   Laden     eine Warteschlange in einem Faden: je Paket die bestehende Lade-Funktion (z. B. kq_download, piper_download), dann warten,
#             bis deren Fortschritt «running» endet; danach zählt der Stand (ok = geschafft, sonst Fehler mit dem Grund).
#   Alarm     LED["alarm"]: das laufende Paket wird angehalten (stop wie «Abbrechen» an seinem Ort, die .part-Datei bleibt) und nach dem
#             Alarm neu gestartet – die bestehenden Funktionen setzen dort fort, wo sie können (bio_fetch / piper_fetch mit Range);
#             die beiden KI-Modelle (170 / 195) kennen kein Anhalten: sie laden fertig, das nächste Paket wartet.
#   Platz     vorher: Summe der Downloads + Entpacktes + die Reserve (tausch_free_gb, wie die einzelnen Pakete) – sonst kein Start.
#   Hinweis   pakete_hint: "" = noch offen, "alt" = Gerät war schon eingerichtet (Umzug, kein Hinweis), "gezeigt"; einmal oben auf
#             der Seite (nur Admin, nur wenn noch etwas fehlt), Antippen führt zu Einstellungen › Pakete.
# Weggelassen (gemeldet): Tierarten-Modell (180, eigene Adresse, kein festes Paket), «Videos von GitHub» (laufender Abgleich mit
#   Schlüssel, kein Paket) – die Gruppe «Medien» bleibt darum leer und wird nicht gezeigt; die Laufzeiten (onnxruntime, espeak-ng,
#   llama.cpp, whisper.cpp) sind Programme, keine Pakete: die bleiben an ihren Orten («Piper installieren», «Motor einrichten»).
# Test: werkzeuge/pakete_test.py (nachgestellte Lade-Funktionen, nie das echte Internet).
# ----------------------------------------------------------------------------
PK_PATHS = ("/api/pakete",)
PK_SECTION = "Packages"
for _k, _v in {"pakete_hint": ""}.items():
    CFG.setdefault(_k, _v); DEFAULTS.setdefault(_k, _v); FACTORY_CFG.setdefault(_k, _v)
USER_SETTINGS_DENY.add("pakete_hint"); APPKEY_DENY_KEYS.add("pakete_hint"); LOCK_DENY_KEYS.add("pakete_hint")
APPKEY_DENY_PATHS.update(PK_PATHS)
LOCK_DENY_PATHS.update(PK_PATHS)


# ROLE_HOOKS (P8e): nur der Administrator - ausserhalb des Literals (gilt auch ohne ZIP)
def _ra_639zzzzzzzzzzzp_pakete(role, path, method, d, perms=None):     # + 639zzzzzzzzzzzp: only the administrator
    if role != "admin" and path in PK_PATHS:
        return False
    return ROLE_NEXT


ROLE_HOOKS.append(_ra_639zzzzzzzzzzzp_pakete)


# CFG_MIGRATIONS (P8c): a device that was set up before this part gets no hint (only «after the first setup»)
def _um_639zzzzzzzzzzzp(cfg_in):                         # + 639zzzzzzzzzzzp: pakete_hint for devices that are set up already
    try:
        if isinstance(cfg_in, dict) and "pakete_hint" not in cfg_in and cfg_in.get("setup_done", True):
            CFG["pakete_hint"] = "alt"
    except Exception as e:
        log_event("sys", f"Settings migration (packages): {e}"[:150])


CFG_MIGRATIONS.append(_um_639zzzzzzzzzzzp)


def pk_blocked_here():
    """English reason why the packages page does not work here ("" = it does): the host demo (639zzzzw; the demo camera --demo
    is no reason - the single download functions that do not work there say so themselves)"""
    H = globals().get("HOST")
    if isinstance(H, dict) and H.get("on"):
        return "not in the demo"
    return ""


PAKETE_PY = r'''
PK_GROUPS = (("maps", "🗺", "Maps"), ("voices", "🗣", "Voices"), ("ai", "🧠", "AI"), ("games", "🎮", "Games"), ("media", "🎬", "Media"))
PK_TICK_S = 0.5
PK_BUSY = ("already running", "busy right now - try again in a moment")
# owner 19.12.2026 00:47: the two AI models (170 / 195) switch the AI detection on after loading - not ticked, not in «Load all»
PK_AI_NOTE = "switches on the AI detection after loading"
PK = {"lock": threading.Lock(), "running": False, "stop": False, "paused": False, "ids": [], "i": 0, "cur": "", "done": [], "fail": [],
      "total": 0, "base": 0, "sizes": {}, "msg": "", "t0": 0.0, "t_end": 0.0}
PAKETE = []


def _pk_fn(name):
    """a function of another part, looked up when it is used (the part or the data zip may be missing)"""
    f = globals().get(name)
    if not callable(f):
        raise LookupError(name + " missing")
    return f


def _pk_g(name, default=None):
    v = globals().get(name)
    return default if v is None else v


def _pk_prog_dl(dl_name, key=None, val=None):
    """progress of a download dict {running, got, total, msg} (shared dicts: only when «key» names this package)"""
    def f():
        d = _pk_g(dl_name) or {}
        mine = key is None or d.get(key) == val
        run = bool(d.get("running")) and mine
        tot = max(1, int(d.get("total") or 0))
        return {"running": run, "f": (min(1.0, float(d.get("got") or 0) / tot) if run else 0.0), "msg": str(d.get("msg") or "") if mine else ""}
    return f


def _pk_stop_dl(dl_name, key=None, val=None):
    def f():
        d = _pk_g(dl_name) or {}
        if d.get("running") and (key is None or d.get(key) == val):
            d["stop"] = True
            return True
        return False
    return f


def pk_entry(pid, grp, name, load, ok, size, prog, stop=None, pinned=None, upd=None, rest=None, disk=None, info="", approx=False, show=None,
             optin=False, note=""):
    """one package of the list - everything as functions (called late):
      load() -> (ok, English reason) starts the existing download in the background; ok() -> loaded; size -> bytes of the whole
      package (int or function); prog() -> {running, f 0..1, msg}; stop() -> stops it (None = cannot stop); pinned() -> may be loaded
      (False = «comes with an update»); upd() -> an older version is there; rest() -> bytes still to download (default: size, 0 when
      loaded); disk() -> bytes on the card still needed (default: rest); approx = the size is only about; show() -> listed at all;
      optin = not ticked at first and never in «Load all» (only ticked + «Load chosen»); note = a short warning under the name"""
    return {"id": pid, "grp": grp, "name": name, "info": info, "load": load, "ok": ok, "size": size, "prog": prog, "stop": stop,
            "pinned": pinned, "upd": upd, "rest": rest, "disk": disk, "approx": approx, "show": show, "optin": optin, "note": note}


def _pk_try(f, default):
    try:
        return f()
    except Exception:
        return default


def pk_size(e):
    s = e["size"]
    return int(_pk_try(s, 0) if callable(s) else s or 0)


def pk_stand(e):
    """ok · upd · fehlt · spaeter"""
    if _pk_try(e["ok"], False):
        return "ok"
    if e["pinned"] is not None and not _pk_try(e["pinned"], False):
        return "spaeter"
    if e["upd"] is not None and _pk_try(e["upd"], False):
        return "upd"
    return "fehlt"


def pk_rest(e):
    if pk_stand(e) == "ok":
        return 0
    if e["rest"] is not None:
        return int(_pk_try(e["rest"], pk_size(e)) or 0)
    return pk_size(e)


def pk_disk(e):
    if pk_stand(e) == "ok":
        return 0
    if e["disk"] is not None:
        return int(_pk_try(e["disk"], pk_rest(e)) or 0)
    return pk_rest(e)


def pk_list():
    return [e for e in PAKETE if e["show"] is None or _pk_try(e["show"], True)]


def pk_by_id(pid):
    return next((e for e in pk_list() if e["id"] == pid), None)


def pk_free():
    try:
        return shutil.disk_usage(DATA_DIR).free
    except OSError:
        return 1 << 40


def pk_reserve():
    """bytes that stay free (the same rule as every single package: tausch_free_gb)"""
    try:
        return int(bio_free_need())
    except NameError:
        return int(float(CFG.get("tausch_free_gb", 2.0)) * 1024 ** 3)


def pk_alarm():
    return bool(LED.get("alarm"))


# ---- the list: one line per package (existing download functions; group order = order on the page and when loading) ----------
def _pk_kq_upd():
    return bool(_pk_fn("kq_on")()) and not _pk_fn("kq_installed")()


def _pk_kq_disk():
    F, h_ = _pk_g("KQ_FILES") or {}, _pk_try(_pk_fn("kq_have"), {})
    return _pk_fn("kq_total")() + sum(int(F[r_].get("unpacked") or 0) for r_ in ("web", "orte") if r_ in F and not h_.get(r_))


def _pk_marker(path_fn, name):
    """an older package: its marker file is there, but not the pinned version"""
    return lambda: os.path.isfile(os.path.join(_pk_fn(path_fn)(), name))


PAKETE.append(pk_entry("karte_ch", "maps", "Offline map of Switzerland", lambda: _pk_fn("kq_download")(), lambda: _pk_fn("kq_installed")(),
                       lambda: sum(f["size"] for f in _pk_g("KQ_FILES", {}).values()), _pk_prog_dl("KQ_DL"), _pk_stop_dl("KQ_DL"),
                       pinned=lambda: _pk_fn("kq_pinned")(), upd=_pk_kq_upd, rest=lambda: _pk_fn("kq_total")(), disk=_pk_kq_disk,
                       info="map, topo map, relief and place search"))
PAKETE.append(pk_entry("hoehen", "maps", "Height data of Switzerland", lambda: _pk_fn("kh_download")(), lambda: _pk_fn("kh_installed")(),
                       lambda: _pk_g("KH_FILE", {}).get("size", 0), _pk_prog_dl("KH_DL"), _pk_stop_dl("KH_DL"), pinned=lambda: _pk_fn("kh_pinned")(),
                       upd=lambda: os.path.isfile(_pk_fn("kh_path")() + ".ok"), info="tours: profile and walking time, 3D"))
PAKETE.append(pk_entry("swisstopo", "maps", "swisstopo map", lambda: _pk_fn("ks_download")(), lambda: _pk_fn("ks_installed")(),
                       lambda: sum(f["size"] for f in _pk_g("KS_FILES", {}).values()), _pk_prog_dl("KS_DL"), _pk_stop_dl("KS_DL"),
                       pinned=lambda: _pk_fn("ks_pinned")(), rest=lambda: _pk_fn("ks_total")(), disk=lambda: _pk_fn("ks_need_disk")(),
                       info="map in the look of the swisstopo app, needs the offline map"))
for _pk_op, _pk_nm in (("trinkwasser", "Drinking water"), ("draussen", "Outdoors")):
    PAKETE.append(pk_entry("osm_" + _pk_op, "maps", _pk_nm, (lambda pk=_pk_op: _pk_fn("op_download")(pk)), (lambda pk=_pk_op: _pk_fn("op_installed")(pk)),
                           (lambda pk=_pk_op: _pk_g("OP_FILES", {})[pk]["size"]), _pk_prog_dl("OP_DL"),
                           pinned=(lambda pk=_pk_op: _pk_fn("op_pinned")(pk)),
                           upd=(lambda pk=_pk_op: os.path.isfile(os.path.join(_pk_fn("op_dir")(pk), pk + ".ok"))),
                           disk=(lambda pk=_pk_op: int(_pk_g("OP_FILES", {})[pk]["size"] + _pk_g("OP_FILES", {})[pk]["unpacked"] * 1.3)),
                           info="OpenStreetMap layer on the map"))
    PAKETE[-1]["prog"] = (lambda pk=_pk_op: _pk_prog_dl_sub("OP_DL", pk)())
    PAKETE[-1]["stop"] = (lambda pk=_pk_op: _pk_stop_dl_sub("OP_DL", pk)())
PAKETE.append(pk_entry("wildcamp", "maps", "Wildcamp", lambda: _pk_fn("wc_download")(), lambda: _pk_fn("wc_installed")(),
                       lambda: _pk_g("WC_FILE", {}).get("size", 0), _pk_prog_dl("WC_DL"), _pk_stop_dl("WC_DL"), pinned=lambda: _pk_fn("wc_pinned")(),
                       upd=_pk_marker("wc_dir", "wildcamp.ok"), disk=lambda: int(_pk_g("WC_FILE")["size"] + _pk_g("WC_FILE")["unpacked"] * 1.3),
                       info="protected areas on the map"))
PAKETE.append(pk_entry("bergtal", "maps", "Bergtal", lambda: _pk_fn("bk_download")(), lambda: _pk_fn("bk_installed")(),
                       lambda: _pk_g("BK_FILE", {}).get("size", 0), _pk_prog_dl("BK_DL"), _pk_stop_dl("BK_DL"), pinned=lambda: _pk_fn("bk_pinned")(),
                       upd=_pk_marker("bk_dir", "bergkarte.ok"), disk=lambda: int(_pk_g("BK_FILE")["size"] + _pk_g("BK_FILE")["unpacked"] * 1.3),
                       info="map of the valley in the simulator"))


def _pk_prog_dl_sub(dl_name, sub):
    """a dict of download dicts (OSM: one per package)"""
    def f():
        d = (_pk_g(dl_name) or {}).get(sub) or {}
        run = bool(d.get("running"))
        return {"running": run, "f": (min(1.0, float(d.get("got") or 0) / max(1, int(d.get("total") or 0))) if run else 0.0), "msg": str(d.get("msg") or "")}
    return f


def _pk_stop_dl_sub(dl_name, sub):
    def f():
        d = (_pk_g(dl_name) or {}).get(sub) or {}
        if d.get("running"):
            d["stop"] = True
            return True
        return False
    return f


def _pk_voices():
    """the voice of every language (as chosen, else the standard voice) - only these, not every voice of the list"""
    V, D = _pk_g("PIPER_VOICES", {}), _pk_g("PIPER_DEFAULT", {})
    out = []
    for L in LANGS:
        for vid in (str(CFG.get("tts_voice_" + L) or ""), D.get(L, "")):
            if vid in V and vid not in out:
                out.append(vid)
                break
    return out


for _pk_vid in list(_pk_g("PIPER_VOICES", {})):
    _pk_v = PIPER_VOICES[_pk_vid]
    PAKETE.append(pk_entry("piper_" + _pk_vid, "voices", "Piper voice", (lambda v=_pk_vid: _pk_fn("piper_download")(v)),
                           (lambda v=_pk_vid: _pk_fn("piper_installed")(v)),
                           (lambda v=_pk_vid: int(PIPER_VOICES[v]["model"].get("size") or 0) + int(PIPER_VOICES[v]["config"].get("size") or 0)),
                           _pk_prog_dl("PIPER_DL", "voice", _pk_vid), _pk_stop_dl("PIPER_DL", "voice", _pk_vid),
                           pinned=(lambda v=_pk_vid: _pk_fn("piper_pinned")(v)),
                           info="%s · %s (%s)" % ({"de": "Deutsch", "fr": "Français", "it": "Italiano", "en": "English"}.get(_pk_v["lang"], _pk_v["lang"]),
                                                  _pk_v["name"], _pk_v["quality"]),
                           show=(lambda v=_pk_vid: v in _pk_voices())))
PAKETE.append(pk_entry("stt", "voices", "Speech recognition (Blinki)", lambda: _pk_fn("blinki_stt_download")(), lambda: _pk_fn("blinki_stt_model_ok")(),
                       lambda: _pk_g("BLINKI_STT_MODELS", {}).get("whisper-tiny", {}).get("size", 0), _pk_prog_dl("BLINKI_STT_DL"),
                       _pk_stop_dl("BLINKI_STT_DL"), pinned=lambda: bool(_pk_g("BLINKI_STT_MODELS", {}).get("whisper-tiny", {}).get("size")),
                       info="Whisper tiny, offline"))


def _pk_ai_prog(dname):
    def f():
        d = _pk_g(dname) or {}
        m = str(d.get("msg") or "")
        return {"running": bool(d.get("busy")), "f": min(1.0, float(d.get("pct") or 0) / 100.0),
                "msg": m[len("failed: "):] if m.startswith("failed: ") else (m if m.startswith("not installed") else "")}
    return f


PAKETE.append(pk_entry("ki_personen", "ai", "AI model", lambda: _pk_fn("ai_model_download")(), lambda: bool(_pk_fn("ai_model_paths")()[0]),
                       188 * 1000 * 1000, _pk_ai_prog("AI_MODEL"), approx=True, info="SSD MobileNet V2 · persons, animals, vehicles",
                       optin=True, note=PK_AI_NOTE))
PAKETE.append(pk_entry("ki_eigen", "ai", "Own AI model", lambda: _pk_fn("own_ai_download")(), lambda: bool(_pk_fn("own_ai_paths")()[0]),
                       15 * 1000 * 1000, _pk_ai_prog("OWN_AI"), approx=True, info="MoveEye model (YOLO), trained on GitHub",
                       optin=True, note=PK_AI_NOTE))
PAKETE.append(pk_entry("bioclip", "ai", "Species identification (BioCLIP)",
                       lambda: _pk_fn("bio_download")(), lambda: bool(_pk_fn("bio_installed")() and (not _pk_fn("bio_info_pinned")() or _pk_fn("bio_info_installed")())),
                       lambda: _pk_fn("bio_total")() + int(_pk_g("BIO_INFO", {}).get("size") or 0), _pk_prog_dl("BIO_DL"), _pk_stop_dl("BIO_DL"),
                       pinned=lambda: _pk_fn("bio_pinned")(), info="plants, animals, fungi on a photo"))


def _pk_blinki_mid():
    return str(CFG.get("blinki_model") or _pk_g("BLINKI_MODEL_DEFAULT", ""))


PAKETE.append(pk_entry("blinki", "ai", "Blinki language model", lambda: _pk_fn("blinki_download")(_pk_blinki_mid()),
                       lambda: _pk_fn("blinki_model_ok")(_pk_blinki_mid()),
                       lambda: int((_pk_g("BLINKI_MODELS", {}).get(_pk_blinki_mid()) or {}).get("size") or 0),
                       lambda: _pk_prog_dl("BLINKI_DL", "model", _pk_blinki_mid())(), lambda: _pk_stop_dl("BLINKI_DL", "model", _pk_blinki_mid())(),
                       pinned=lambda: _pk_fn("blinki_pinned")(_pk_blinki_mid()),
                       info="«Ask Blinki» on the device"))
for _pk_gid in list(_pk_g("FS_GAMES", {})):
    PAKETE.append(pk_entry(_pk_gid, "games", FS_GAMES[_pk_gid]["tile"]["name"], (lambda g=_pk_gid: _pk_fn("fs_download")(g)),
                           (lambda g=_pk_gid: _pk_fn("fs_installed")(g)), (lambda g=_pk_gid: FS_GAMES[g]["file"]["size"]),
                           _pk_prog_dl("FS_DL", "id", _pk_gid), _pk_stop_dl("FS_DL", "id", _pk_gid), pinned=(lambda g=_pk_gid: _pk_fn("fs_pinned")(g)),
                           disk=(lambda g=_pk_gid: FS_GAMES[g]["file"]["size"] + FS_GAMES[g]["file"]["unpacked"])))


def _pk_fotaq_need():
    return _pk_fn("fotaq_need")(list(_pk_g("FOTAQ_LANGS", ("de", "en"))))


PAKETE.append(pk_entry("fotaq", "games", "Flight of the Amazon Queen", lambda: _pk_fn("fotaq_download")(), lambda: not _pk_fotaq_need()[0],
                       lambda: _pk_fn("fotaq_total")(), _pk_prog_dl("FOTAQ_DL"), _pk_stop_dl("FOTAQ_DL"), pinned=lambda: _pk_fn("fotaq_pinned")(),
                       upd=lambda: bool(_pk_fn("fotaq_langs")()), rest=lambda: _pk_fotaq_need()[1],
                       disk=lambda: _pk_fotaq_need()[1] + _pk_fotaq_need()[2], info="Deutsch + English"))


# ---- the queue: one package after the other ---------------------------------------------------------------------------------
def pk_progress():
    """(bytes done of the run, current package fraction)"""
    with PK["lock"]:
        cur, done, base = PK["cur"], list(PK["done"]), PK["base"]
    got = base
    f = 0.0
    if cur:
        e = pk_by_id(cur)
        if e is not None:
            f = float(_pk_try(e["prog"], {}).get("f") or 0.0)
            got += int(PK["sizes"].get(cur, 0) * f)
    return got, f


def _pk_wait_alarm():
    """while an alarm is on: paused (True = stop was asked meanwhile)"""
    if not pk_alarm():
        return False
    PK["paused"] = True
    log_event("sys", "Packages: paused during the alarm")
    while pk_alarm() and not PK["stop"]:
        time.sleep(PK_TICK_S)
    PK["paused"] = False
    return PK["stop"]


def _pk_one(e):
    """load one package with its own function; English reason ("" = loaded)"""
    while True:
        if PK["stop"] or _pk_wait_alarm():
            return "cancelled"
        try:
            ok_, why = e["load"]()
        except Exception as ex:
            return str(ex)[:160] or ex.__class__.__name__
        if not ok_ and why in PK_BUSY and not _pk_try(e["prog"], {}).get("running"):
            time.sleep(1.0)                                  # another package of the same kind is loading (opened at its place): wait
            continue
        if not ok_ and why not in PK_BUSY:
            return why or "not loaded"
        stopped_for_alarm = False
        t0 = time.time()
        while True:
            p = _pk_try(e["prog"], {"running": False})
            if not p.get("running"):
                if time.time() - t0 < 1.0 and not _pk_try(e["ok"], False) and not p.get("msg") and ok_:
                    time.sleep(0.1)                          # a download that starts its thread a moment later
                    continue
                break
            if PK["stop"]:
                if e["stop"] is not None:
                    _pk_try(e["stop"], False)
            elif pk_alarm() and e["stop"] is not None and not stopped_for_alarm:
                stopped_for_alarm = bool(_pk_try(e["stop"], False))   # pause: stop it, the .part stays, go on after the alarm
            time.sleep(PK_TICK_S)
        if PK["stop"]:
            return "cancelled"
        if _pk_try(e["ok"], False):
            return ""
        if stopped_for_alarm:
            continue                                         # after the alarm: start again (resumes where the function can)
        msg = str(_pk_try(e["prog"], {}).get("msg") or "")
        return msg or "not loaded"


def _pk_work():
    try:
        for n, pid in enumerate(list(PK["ids"])):
            if PK["stop"]:
                break
            e = pk_by_id(pid)
            with PK["lock"]:
                PK["i"], PK["cur"] = n, pid
            if e is None or pk_stand(e) == "ok":
                with PK["lock"]:
                    PK["done"].append(pid); PK["base"] += PK["sizes"].get(pid, 0); PK["cur"] = ""
                continue
            why = _pk_one(e)
            with PK["lock"]:
                PK["cur"] = ""
                PK["base"] += PK["sizes"].get(pid, 0)
                if why == "cancelled" and PK["stop"]:
                    break
                if why:
                    PK["fail"].append((pid, why))
                    log_event("sys", f"Packages: {pid} not loaded: {why}"[:200])
                else:
                    PK["done"].append(pid)
        nf = len(PK["fail"])
        PK["msg"] = "cancelled" if PK["stop"] else ("done with errors" if nf else "done")
        log_event("sys", "Packages: %s (%d loaded, %d errors)" % ("cancelled" if PK["stop"] else "finished", len(PK["done"]), nf))
    except Exception as ex:
        PK["msg"] = str(ex)[:160]
        log_event("sys", f"Packages: {ex}"[:200])
    finally:
        with PK["lock"]:
            PK.update(running=False, cur="", paused=False, t_end=time.time())


def pk_plan(ids=None):
    """the packages to load (in list order), their download sum and the room they need on the card"""
    want = None if ids in (None, "all") else set(ids)
    sel = [e for e in pk_list() if (e["id"] in want if want is not None else not e["optin"]) and pk_stand(e) in ("fehlt", "upd")]
    return sel, sum(pk_rest(e) for e in sel), sum(pk_disk(e) for e in sel)


def pk_start(ids=None, wait=False):
    """«Load all» (ids None / "all") or «Load chosen»: (ok, English reason, format)"""
    why = pk_blocked_here()
    if why:
        return False, why, {}
    if PK["running"]:
        return False, "already running", {}
    sel, total, disk = pk_plan(ids)
    if not sel:
        return False, "Nothing to load - everything chosen is there.", {}
    free, res = pk_free(), pk_reserve()
    if free - disk < res:
        return False, "Not enough free space: needs {need}, free {free} ({res} must stay free).", {"need": pk_fmt(disk), "free": pk_fmt(free), "res": pk_fmt(res)}
    with PK["lock"]:
        PK.update(running=True, stop=False, paused=False, ids=[e["id"] for e in sel], i=0, cur="", done=[], fail=[], total=total, base=0,
                  sizes={e["id"]: pk_rest(e) for e in sel}, msg="", t0=time.time(), t_end=0.0)
    log_event("sys", "Packages: loading %d packages (%s)" % (len(sel), pk_fmt(total)))
    if wait:
        _pk_work()
    else:
        threading.Thread(target=_pk_work, daemon=True, name="pakete").start()
    return True, "", {}


def pk_cancel():
    if PK["running"]:
        PK["stop"] = True
        e = pk_by_id(PK["cur"]) if PK["cur"] else None
        if e is not None and e["stop"] is not None:
            _pk_try(e["stop"], False)
    return True, "", {}


def pk_fmt(n):
    n = float(n or 0)
    if n >= 1e9:
        return ("%.1f GB" % (n / 1e9)).replace(".0 GB", " GB")
    if n >= 1e6:
        return "%d MB" % round(n / 1e6)
    return "%d kB" % max(1, round(n / 1e3)) if n > 0 else "0 MB"


PK_STAND_IC = {"ok": "✅", "upd": "⬆", "fehlt": "⬜", "spaeter": "⏳"}
PK_STAND_T = {"ok": "loaded", "upd": "update", "fehlt": "missing", "spaeter": "comes with an update"}


def pk_hint():
    """the one note after the first setup: due (admin, set up, not shown yet, something still missing)"""
    if CFG.get("pakete_hint") or not CFG.get("setup_done") or pk_blocked_here() or PK["running"]:
        return False
    return any(pk_stand(e) in ("fehlt", "upd") for e in pk_list() if not e["optin"])


def pk_state(lang=None):
    L = norm_lang(lang or CFG.get("lang"))
    t_ = lambda k: tr(k, L)
    groups = []
    for gid, ic, title in PK_GROUPS:
        items = []
        for e in pk_list():
            if e["grp"] != gid:
                continue
            st = pk_stand(e)
            items.append({"id": e["id"], "name": t_(e["name"]), "info": t_(e["info"]) if e["info"] else "", "size": pk_size(e), "rest": pk_rest(e),
                          "size_t": ("≈ " if e["approx"] else "") + pk_fmt(pk_size(e)), "stand": st, "ic": PK_STAND_IC[st], "stand_t": t_(PK_STAND_T[st]),
                          "can": st in ("fehlt", "upd"), "optin": bool(e["optin"]), "note": t_(e["note"]) if e["note"] else ""})
        if items:
            groups.append({"id": gid, "ic": ic, "title": t_(title), "items": items, "n_ok": sum(1 for x in items if x["stand"] == "ok")})
    sel, total, disk = pk_plan(None)
    got, f = pk_progress()
    with PK["lock"]:
        cur, ids, i, fail = PK["cur"], list(PK["ids"]), PK["i"], list(PK["fail"])
    cure = pk_by_id(cur) if cur else None
    run = {"running": PK["running"], "paused": PK["paused"], "n": len(ids), "i": (i + 1) if ids else 0, "cur": cur,
           "cur_name": (t_(cure["name"]) + (" · " + t_(cure["info"]) if cure["info"] and cure["grp"] == "voices" else "")) if cure else "",
           "cur_f": round(f, 3), "got": got, "total": PK["total"], "pct": int(100 * got / max(1, PK["total"])) if PK["total"] else 0,
           "got_t": pk_fmt(got), "total_t": pk_fmt(PK["total"]), "done": len(PK["done"]), "msg": PK["msg"],
           "fail": [{"id": p, "name": t_((pk_by_id(p) or {}).get("name") or p), "msg": tr_err(m, L)} for p, m in fail]}
    free, res = pk_free(), pk_reserve()
    T = {k: t_(v) for k, v in PK_T.items()}
    return {"ok": True, "blocked": tr(pk_blocked_here(), L) if pk_blocked_here() else "", "groups": groups, "todo": len(sel),
            "todo_size": total, "todo_t": pk_fmt(total), "disk": disk, "free": free, "free_t": pk_fmt(free), "res_t": pk_fmt(res),
            "space_ok": free - disk >= res, "run": run, "t": T, "hint": pk_hint(),
            "can_any": any(x["can"] for g in groups for x in g["items"])}


PK_T = {"note": "Everything for on the road at once: maps, voices, AI and games. The buttons at the single places stay.",
        "all": "⬇ Load all", "sel": "⬇ Load chosen", "cancel": "Cancel", "todo": "Still to load: {n} packages · {size}",
        "free": "Free on the memory card: {free} ({res} stay free)", "none": "All packages are loaded.",
        "ask": "Load {n} packages now, together {size}? Free on the memory card: {free}. The packages load one after the other.",
        "loading": "Loading {i}/{n}: {name}", "paused": "⏸ Paused – alarm. Goes on by itself afterwards.", "done": "Done: {n} packages loaded.",
        "errors": "Not loaded:", "cancelled": "Cancelled.", "nothing": "Choose at least one package.",
        "space": "Not enough free space on the memory card for this choice.", "hint": "For on the road: load all packages now?",
        "hint_go": "📦 Show packages", "admin": "Only for the administrator", "net": "Needs internet. An interrupted package is loaded again next time."}


def pk_api(d, lang=None):
    L = norm_lang(lang or d.get("lang") or CFG.get("lang"))
    a = str(d.get("action") or "")
    if a == "hint_seen":
        if CFG.get("pakete_hint") != "gezeigt":
            CFG["pakete_hint"] = "gezeigt"; save_settings()
        return dict(pk_state(L), ok=True)
    if a in ("load", "load_all"):
        ids = d.get("ids") if a == "load" else "all"
        if a == "load" and not (isinstance(ids, list) and ids and all(isinstance(x, str) for x in ids)):
            return dict(pk_state(L), ok=False, error=tr(PK_T["nothing"], L))
        ok_, why, fmt = pk_start(ids)
        st = pk_state(L)
        if not ok_:
            return dict(st, ok=False, error=trf(why, L, **fmt) if fmt else tr_err(why, L))
        if CFG.get("pakete_hint") != "gezeigt":
            CFG["pakete_hint"] = "gezeigt"; save_settings()
        return dict(st, ok=True)
    if a == "cancel":
        pk_cancel()
        return dict(pk_state(L), ok=True)
    return dict(pk_state(L), ok=False, error=tr("unknown action", L))


def pk_selftest():
    ids = [e["id"] for e in PAKETE]
    assert len(ids) == len(set(ids)), "package ids unique"
    assert {"karte_ch", "hoehen", "osm_trinkwasser", "osm_draussen", "wildcamp", "bergtal", "stt", "ki_personen", "ki_eigen", "bioclip",
            "blinki", "fotaq"} <= set(ids), "every known package in the list"
    assert all(e["grp"] in {g[0] for g in PK_GROUPS} for e in PAKETE), "groups"
    assert pk_fmt(1275000000) == "1.3 GB" and pk_fmt(60515168) == "61 MB", "sizes"
    s = pk_state("de")
    assert s["groups"] and all(x["stand"] in PK_STAND_IC for g in s["groups"] for x in g["items"]), "state"
    assert tr("Packages", "de") == "Pakete" and tr(PK_T["hint"], "de") != PK_T["hint"], "texts"
    assert 'id="pk-help"' in HELP_PAGE or '<section id="system"' not in HELP_PAGE, "manual"
    return "%d packages in %d groups, states, sizes, texts, manual" % (len(ids), len(s["groups"]))


SELFTEST_EXTRA.append(("Packages: one list of the optional packages (639zzzzzzzzzzzp)", pk_selftest))
'''
zd_exec(PAKETE_PY, "639zzzzzzzzzzzp_pakete_nachladen.py")


def _639zzzzzzzzzzzp_routes(app, reply, body):                  # + 639zzzzzzzzzzzp: /api/pakete (GET state, POST actions)
    from flask import request, g

    @app.route("/api/pakete", methods=["GET", "POST"])
    def api_pakete():
        d = body() if request.method == "POST" else {}
        L = norm_lang(request.args.get("lang") or d.get("lang") or CFG.get("lang"))
        if getattr(g, "role", "admin") != "admin" or getattr(g, "appkey", None) or CFG.get("lock_on"):
            return reply({"ok": False, "error": tr("Only for the administrator", L)}, 403)
        if pk_blocked_here():
            return reply({"ok": False, "error": tr(pk_blocked_here(), L), "blocked": True}, 403)
        if "pk_state" not in globals():
            return reply({"ok": False, "error": tr("The additional data is missing - update MoveEye.", L)}, 503)
        if request.method == "POST":
            st = pk_api(d, L)
            return reply(st, 200 if st.get("ok") else 400)
        if request.args.get("brief"):
            return reply({"ok": True, "hint": pk_hint(), "text": tr(PK_T["hint"], L), "go": tr(PK_T["hint_go"], L)})
        return reply(pk_state(L))


ROUTE_HOOKS.append(_639zzzzzzzzzzzp_routes)                # Phase 2 (P8a): the web routes of this part, in part order (550)


# ---- the menu: Einstellungen › System & Updates › 📦 Pakete (web and window), after «Pi-System aktualisieren» ----------------------
SECTIONS.append(PK_SECTION)
SECTIONS_OWN_CONTENT.add(PK_SECTION)
MENU_TITLES.setdefault(PK_SECTION, PK_SECTION)
TK_SUB_ICONS[PK_SECTION] = "📦"
SIMPLE_SECTIONS.add(PK_SECTION)
_PK_ROW = ("d:pakete", ("Karten, Stimmen, KI und Spiele für unterwegs", "Cartes, voix, IA et jeux pour la route", "Carte, voci, IA e giochi per il viaggio",
                        "Chartas, vuschs, IA e gieus per la via"), "Maps, voices, AI and games for on the road")
try:                                                     # 639zzzg «Mehr-Stil»: the row after «Pi system update» (else after «Updates»)
    _DX_MS.setdefault(_PK_ROW[0], _PK_ROW[1]); _DX_EN.setdefault(_PK_ROW[0], _PK_ROW[2])
    DE.setdefault(_PK_ROW[0], _PK_ROW[1][0])
    for _i, _L in enumerate(("fr", "it", "rm")):
        TRX[_L].setdefault(_PK_ROW[0], _PK_ROW[1][_i + 1])
    for _grp, _items in (MS_PAGES or {}).get("settings", []):
        _ix = [n for n, it in enumerate(_items) if it and it[0] in ("sec:Pi system update", "sec:Updates")]
        if _ix and not any(it and it[0] == "sec:" + PK_SECTION for it in _items):
            _items.insert(_ix[-1] + 1, ["sec:" + PK_SECTION, _PK_ROW[0], "", "📦", "Packages"])
except NameError:
    pass
for _g in TK_GROUPS:
    if _g[0] == "sys" and PK_SECTION not in _g[2]:
        _anchor = "Pi system update" if "Pi system update" in _g[2] else "Updates"
        _g[2].insert(_g[2].index(_anchor) + 1 if _anchor in _g[2] else len(_g[2]), PK_SECTION)

PK_JS = r"""
<script>
(function () {
  try { const D = /*PKDE*/{}; if (typeof I18N !== "undefined" && I18N.de) for (const k in D) if (!(k in I18N.de)) I18N.de[k] = D[k]; } catch (e) {}
  const L = () => (typeof LANG !== "undefined" ? LANG : "en");
  const E = (tag, cls, text) => { const x = document.createElement(tag); if (cls) x.className = cls; if (text != null) x.textContent = text; return x; };
  const F = (s, o) => String(s || "").replace(/\{(\w+)\}/g, (m, k) => (o && k in o) ? o[k] : m);
  let BOX = null, TM = null, LAST = null;
  const OPEN = {};
  const P = d => fetch("/api/pakete", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(Object.assign({lang: L()}, d))}).then(r => r.json());
  function chosen() { return [...BOX.querySelectorAll(".pk-cb:checked")].map(x => x.value); }
  function show(j) {
    if (!BOX || !j) return;
    if (j.ok === false && !j.groups) { BOX.querySelector(".pk-st").textContent = "⚠ " + (j.error || ""); return; }
    LAST = j;
    const t = j.t || {}, q = s => BOX.querySelector(s), r = j.run || {};
    q(".pk-note").textContent = t.note || "";
    q(".pk-net").textContent = t.net || "";
    q(".pk-sum").textContent = j.todo ? F(t.todo, {n: j.todo, size: j.todo_t}) : (t.none || "");
    q(".pk-free").textContent = F(t.free, {free: j.free_t, res: j.res_t});
    q(".pk-free").className = "pk-free " + (j.space_ok ? "mut" : "err");
    const ba = q(".pk-all"), bs = q(".pk-sel"), bc = q(".pk-cancel");
    ba.textContent = t.all || "Load all"; bs.textContent = t.sel || "Load chosen"; bc.textContent = t.cancel || "Cancel";
    ba.disabled = !!r.running || !j.todo; bs.disabled = !!r.running || !j.can_any; bc.hidden = !r.running;
    const pr = q(".pk-prog");
    pr.hidden = !r.running && !r.msg;
    q(".pk-bar > i").style.width = (r.running ? r.pct : (r.msg === "done" ? 100 : r.pct)) + "%";
    let st = "";
    if (r.running) st = (r.paused ? (t.paused || "") + "\n" : "") + F(t.loading, {i: r.i, n: r.n, name: r.cur_name}) + " · " + r.got_t + " / " + r.total_t;
    else if (r.msg === "cancelled") st = t.cancelled || "";
    else if (r.msg) st = F(t.done, {n: r.done});
    if (r.fail && r.fail.length) st += "\n" + (t.errors || "") + "\n" + r.fail.map(x => "⚠ " + x.name + ": " + x.msg).join("\n");
    const se = q(".pk-st");
    se.textContent = st; se.className = "pk-st " + (r.fail && r.fail.length && !r.running ? "err" : "mut");
    const host = q(".pk-groups"), keep = new Set(chosen());
    const first = !host.dataset.built;
    host.textContent = "";
    for (const g of (j.groups || [])) {
      const det = E("details", "pk-grp"); det.dataset.g = g.id;
      if (OPEN[g.id]) det.open = true;
      det.addEventListener("toggle", () => { OPEN[g.id] = det.open; });
      const sm = E("summary", "", g.ic + " " + g.title + " · " + g.n_ok + "/" + g.items.length + " ✅");
      det.appendChild(sm);
      for (const it of g.items) {
        const row = E("label", "pk-row"); row.dataset.id = it.id; row.dataset.stand = it.stand;
        const cb = E("input", "pk-cb"); cb.type = "checkbox"; cb.value = it.id; cb.disabled = !it.can || !!r.running;
        cb.checked = it.can && (first ? !it.optin : keep.has(it.id));
        const nm = E("span", "pk-nm"); nm.appendChild(E("b", "", it.name)); if (it.info) nm.appendChild(E("small", "mut", it.info));
        if (it.note) nm.appendChild(E("small", "pk-note-ai", "⚠ " + it.note));
        row.append(cb, nm, E("span", "pk-sz mut", it.size_t), E("span", "pk-ic", it.ic));
        row.title = it.stand_t; det.appendChild(row);
      }
      host.appendChild(det);
    }
    host.dataset.built = "1";
    if (r.running) wake(1000);
  }
  const load = () => fetch("/api/pakete?lang=" + L(), {cache: "no-store"}).then(r => r.json()).then(show).catch(() => {});
  function wake(ms) { clearTimeout(TM); TM = setTimeout(() => { if (BOX && BOX.offsetParent !== null && !document.hidden) load(); else wake(4000); }, ms); }
  async function act(d) { try { const j = await P(d); show(j); if (j.ok === false && j.error) BOX.querySelector(".pk-st").textContent = "⚠ " + j.error, BOX.querySelector(".pk-prog").hidden = false; } catch (e) {} wake(800); }
  function ask(ids) {
    const j = LAST || {}, t = j.t || {}, gs = j.groups || [];
    const its = gs.flatMap(g => g.items).filter(x => x.can && (ids === "all" ? !x.optin : ids.includes(x.id)));
    if (!its.length) { BOX.querySelector(".pk-st").textContent = t.nothing || ""; BOX.querySelector(".pk-prog").hidden = false; return; }
    const sum = its.reduce((a, x) => a + (x.rest || 0), 0);
    const fm = n => n >= 1e9 ? (n / 1e9).toFixed(1).replace(".0", "") + " GB" : Math.max(1, Math.round(n / 1e6)) + " MB";
    if (!confirm(F(t.ask, {n: its.length, size: fm(sum), free: j.free_t}))) return;
    act(ids === "all" ? {action: "load_all"} : {action: "load", ids: its.map(x => x.id)});
  }
  window.pkPanel = function (d) {
    if (d.querySelector("#pkpanel")) return;
    BOX = E("div", "auxbox"); BOX.id = "pkpanel";
    const css = E("style");
    css.textContent = "#pkpanel .pk-st,#pkpanel .pk-note{white-space:pre-wrap;overflow-wrap:anywhere;margin:6px 0}" +
      "#pkpanel .btns{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px}#pkpanel .btns button{flex:1 1 140px}" +
      "#pkpanel .pk-grp{border:1px solid var(--line);border-radius:10px;margin-top:8px;padding:2px 10px}" +
      "#pkpanel .pk-grp>summary{cursor:pointer;padding:8px 0;font-weight:600}" +
      "#pkpanel .pk-row{display:flex;align-items:center;gap:8px;padding:6px 0;border-top:1px solid var(--line);min-width:0}" +
      "#pkpanel .pk-row input{flex:0 0 auto;width:20px;height:20px;margin:0}" +
      "#pkpanel .pk-nm{flex:1 1 auto;min-width:0;overflow-wrap:anywhere}#pkpanel .pk-nm small{display:block}" +
      "#pkpanel .pk-sz{flex:0 0 auto;white-space:nowrap;font-size:13px}#pkpanel .pk-ic{flex:0 0 22px;text-align:center;font-size:13px}#pkpanel .pk-row[data-stand=fehlt] .pk-ic{opacity:.5}" +
      "#pkpanel .pk-bar{height:8px;border-radius:4px;background:rgba(127,127,127,.2);overflow:hidden;margin-top:8px}" +
      "#pkpanel .pk-bar>i{display:block;height:100%;width:0;background:var(--acc,#2e7d32);transition:width .4s}" +
      "#pkpanel .err{color:#c62828}#pkpanel .pk-note-ai{color:#e0a000}";
    BOX.appendChild(css);
    BOX.append(E("div", "mut pk-note"), E("div", "pk-sum"), E("div", "pk-free mut"));
    const bb = E("div", "btns"), ba = E("button", "pk-all"), bs = E("button", "sec pk-sel"); ba.type = bs.type = "button";
    ba.onclick = () => ask("all"); bs.onclick = () => ask(chosen());
    bb.append(ba, bs); BOX.appendChild(bb);
    const pr = E("div", "pk-prog"); pr.hidden = true;
    const bar = E("div", "pk-bar"); bar.appendChild(E("i"));
    const bcw = E("div", "btns"), bc = E("button", "sec pk-cancel"); bc.type = "button"; bc.hidden = true; bc.onclick = () => act({action: "cancel"});
    bcw.appendChild(bc);
    pr.append(bar, E("div", "pk-st mut"), bcw); BOX.appendChild(pr);
    BOX.appendChild(E("div", "pk-groups"));
    BOX.appendChild(E("div", "mut pk-net"));
    d.appendChild(BOX); load();
  };
  // the one note after the first setup (administrator only): on top of the page, once
  function bar() {
    if (window.__pkbar) return; window.__pkbar = 1;
    if (/^\/(settings|setup|guest|g\/)/.test(location.pathname) && location.hash.indexOf("Packages") >= 0) return;
    fetch("/api/pakete?brief=1&lang=" + L(), {cache: "no-store"}).then(r => r.ok ? r.json() : null).then(j => {
      if (!j || !j.hint || document.getElementById("pk-bar")) return;
      const b = E("div", ""); b.id = "pk-bar";
      b.style.cssText = "display:flex;align-items:center;gap:8px;padding:8px 8px 8px 12px;margin:6px 8px;border-radius:10px;background:#1f4e79;color:#fff;font-size:14px";
      const a = E("a", "", "📦 " + j.text); a.href = "/settings#sec:Packages"; a.style.cssText = "flex:1 1 auto;color:#fff;text-decoration:none;min-width:0";
      const x = E("button", "", "×"); x.type = "button"; x.setAttribute("aria-label", "×");
      x.style.cssText = "flex:0 0 auto;width:32px;height:32px;border-radius:50%;border:0;background:rgba(255,255,255,.2);color:#fff;font-size:18px;padding:0";
      x.onclick = () => b.remove();
      b.append(a, x);
      document.body.insertBefore(b, document.body.firstChild);
      P({action: "hint_seen"}).catch(() => {});
    }).catch(() => {});
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", bar); else bar();
})();
</script>
"""
PK_JS_KEYS = [PK_SECTION]
_PK_GRP = '{sec: "Pi system update", title: "Pi system update", ic: "🔄"}'
if _PK_GRP not in WEB_PAGE:
    _PK_GRP = '{sec: "Updates", ic: "⬆️"}'
if _PK_GRP in WEB_PAGE and '{sec: "Packages"' not in WEB_PAGE:
    WEB_PAGE = WEB_PAGE.replace(_PK_GRP, _PK_GRP + ', {sec: "Packages", title: "Packages", ic: "📦"}', 1)
_PK_SEC = 'if (sec.id === "Developer") devExtras(d);'
if _PK_SEC in WEB_PAGE and "window.pkPanel) pkPanel(d)" not in WEB_PAGE:
    WEB_PAGE = WEB_PAGE.replace(_PK_SEC, _PK_SEC + '\n    if (sec.id === "Packages" && window.pkPanel) pkPanel(d);   // 639zzzzzzzzzzzp', 1)
WEB_PAGE = WEB_PAGE.replace("</body>", PK_JS + "</body>", 1)


# ---- window (Tkinter): the same in Einstellungen → System & Updates → Pakete ------------------------------------------------------
_pk_tk_build_section_base = App._build_section


def _pk_tk_build_section(self, sec, sbody, settings_parent=None):
    _pk_tk_build_section_base(self, sec, sbody, settings_parent)
    if sec != PK_SECTION:
        return
    try:
        _pk_tk_panel(self, sbody)
    except Exception as e:
        log_event("sys", f"Window: packages section: {e}"[:160])


def _pk_tk_panel(app, sbody):
    if "pk_state" not in globals():
        ttk.Label(sbody, text=tr("The additional data is missing - update MoveEye."), style="Mut.TLabel", wraplength=330).pack(anchor="w")
        return
    s0 = pk_state()
    t = s0["t"]
    if s0["blocked"]:
        ttk.Label(sbody, text=s0["blocked"], style="Mut.TLabel", wraplength=330).pack(anchor="w")
        return
    ttk.Label(sbody, text=t["note"], style="Mut.TLabel", wraplength=330, justify="left").pack(anchor="w")
    summ = ttk.Label(sbody, text="", wraplength=330, justify="left"); summ.pack(anchor="w", pady=(4, 0))
    bf = ttk.Frame(sbody); bf.pack(fill="x", pady=(6, 0))
    out = ttk.Label(sbody, text="", style="Mut.TLabel", wraplength=330, justify="left"); out.pack(anchor="w", pady=(4, 0))
    lst = ttk.Frame(sbody); lst.pack(fill="x", pady=(6, 0))
    V, W = {}, {}

    def chosen():
        return [k for k, v in V.items() if v.get()]

    def ask(ids):
        j = pk_state()
        its = [x for g in j["groups"] for x in g["items"] if x["can"] and (not x["optin"] if ids == "all" else x["id"] in ids)]
        if not its:
            out.config(text=t["nothing"]); return
        size = pk_fmt(sum(x["rest"] for x in its))
        if not messagebox.askyesno("MoveEye", trf(PK_T["ask"], None, n=len(its), size=size, free=j["free_t"])):
            return
        r = pk_api({"action": "load_all"} if ids == "all" else {"action": "load", "ids": [x["id"] for x in its]})
        if not r.get("ok") and r.get("error"):
            out.config(text="⚠ " + r["error"])
        app.root.after(800, tick)
    W["all"] = ttk.Button(bf, text=t["all"], command=lambda: ask("all"))
    W["sel"] = ttk.Button(bf, text=t["sel"], command=lambda: ask(chosen()))
    W["cancel"] = ttk.Button(bf, text=t["cancel"], command=lambda: (pk_cancel(), app.root.after(500, tick)))
    W["all"].pack(side="left", expand=True, fill="x", padx=(0, 4)); W["sel"].pack(side="left", expand=True, fill="x")

    def build(j):
        for c in lst.winfo_children():
            c.destroy()
        for g in j["groups"]:
            ttk.Label(lst, text=f"{g['ic']} {g['title']} · {g['n_ok']}/{len(g['items'])} ✅").pack(anchor="w", pady=(6, 0))
            for it in g["items"]:
                v = V.setdefault(it["id"], tk.BooleanVar(value=it["can"] and not it["optin"]))
                if not it["can"]:
                    v.set(False)
                txt = f"{it['ic']} {it['name']}" + (f" · {it['info']}" if it["info"] else "") + f" · {it['size_t']}" + (f"\n   ⚠ {it['note']}" if it["note"] else "")
                cb = ttk.Checkbutton(lst, text=txt, variable=v)
                cb.state(["!disabled"] if it["can"] and not j["run"]["running"] else ["disabled"])
                cb.pack(anchor="w")

    def paint(j):
        r = j["run"]
        summ.config(text=(trf(PK_T["todo"], None, n=j["todo"], size=j["todo_t"]) if j["todo"] else t["none"]) + "\n" +
                    trf(PK_T["free"], None, free=j["free_t"], res=j["res_t"]))
        W["all"].state(["disabled"] if r["running"] or not j["todo"] else ["!disabled"])
        W["sel"].state(["disabled"] if r["running"] or not j["can_any"] else ["!disabled"])
        if r["running"]:
            W["cancel"].pack(side="left", expand=True, fill="x", padx=(4, 0))
            txt = (t["paused"] + "\n" if r["paused"] else "") + trf(PK_T["loading"], None, i=r["i"], n=r["n"], name=r["cur_name"]) + \
                f" · {r['got_t']} / {r['total_t']} ({r['pct']} %)"
        else:
            W["cancel"].pack_forget()
            txt = t["cancelled"] if r["msg"] == "cancelled" else (trf(PK_T["done"], None, n=r["done"]) if r["msg"] else "")
        if r["fail"]:
            txt += "\n" + t["errors"] + "\n" + "\n".join(f"⚠ {x['name']}: {x['msg']}" for x in r["fail"])
        out.config(text=txt)
        key = (r["running"], tuple((x["id"], x["stand"]) for g in j["groups"] for x in g["items"]))
        if W.get("key") != key:
            W["key"] = key
            build(j)
        try:
            app._status(PK_SECTION, txt.splitlines()[0] if txt else "")
        except Exception:
            pass

    def tick():
        try:
            if not summ.winfo_exists():
                return
            j = pk_state()
            paint(j)
            app.root.after(1000 if j["run"]["running"] else 30000, tick)
        except Exception:
            pass
    paint(s0)
    app.root.after(300, tick)


# wraps: App._build_section
App._build_section = _pk_tk_build_section


# ---- the manual: one paragraph at the end of «System & network» --------------------------------------------------------------
HELP_PK = {
    "de": '<p id="pk-help"><b>📦 Pakete (Einstellungen → System & Updates → Pakete, nur Administrator):</b> alles, was MoveEye für unterwegs zusätzlich laden kann, an einem Ort – nach Gruppen: Karten (Offline-Karte Schweiz mit Topo-Karte, Relief und Ortssuche, Höhendaten, Trinkwasser, Draussen, Wildcamp, Bergtal), Stimmen (Piper-Stimme jeder Sprache, Spracherkennung für Blinki), KI (KI-Modell, eigenes KI-Modell, Arten bestimmen, Sprachmodell für Blinki) und Spiele. Zu jedem Paket stehen Grösse und Stand: ✅ geladen · ⬆ Update (eine ältere Fassung ist da) · ⬜ fehlt · ⏳ kommt mit einem Update. «⬇ Alle laden» lädt alles, was fehlt – ausser den beiden KI-Modellen (KI-Modell, eigenes KI-Modell): sie schalten nach dem Laden die KI-Erkennung ein und laden nur, wenn sie angehakt sind («⬇ Ausgewählte laden»); «⬇ Ausgewählte laden» lädt nur die angehakten Pakete. Vorher zeigt MoveEye die Summe und prüft den freien Platz auf der Speicherkarte (die Reserve des «Digitalen Rucksacks» bleibt frei); dann laden die Pakete nacheinander mit Gesamtfortschritt. Während eines Alarms pausiert das Laden und geht danach von selbst weiter. Bricht die Verbindung ab, wird das Paket beim nächsten Mal wieder geladen (wo es geht, ab der abgebrochenen Stelle). Alles zusammen sind mehrere GB – am besten zu Hause im WLAN laden. Die Knöpfe an den einzelnen Orten (Karte, Stimme, Spielecke …) bleiben. Nach der Erst-Einrichtung fragt MoveEye einmal oben auf der Seite «Für unterwegs: jetzt alle Pakete laden?».</p>',
    "en": '<p id="pk-help"><b>📦 Packages (Settings → System & updates → Packages, administrator only):</b> everything MoveEye can load in addition for on the road, in one place – in groups: maps (offline map of Switzerland with topo map, relief and place search, height data, drinking water, outdoors, Wildcamp, Bergtal), voices (Piper voice of every language, speech recognition for Blinki), AI (AI model, own AI model, species identification, language model for Blinki) and games. Each package shows its size and state: ✅ loaded · ⬆ update (an older version is there) · ⬜ missing · ⏳ comes with an update. «⬇ Load all» loads everything that is missing – except the two AI models (AI model, own AI model): they switch on the AI detection after loading and load only when ticked («⬇ Load chosen»); «⬇ Load chosen» loads only the ticked packages. Before, MoveEye shows the sum and checks the free space on the memory card (the reserve of the «Digital backpack» stays free); then the packages load one after the other with the overall progress. During an alarm the loading pauses and goes on by itself afterwards. If the connection breaks, the package is loaded again the next time (where possible from where it stopped). All together it is several GB – best load at home on Wi-Fi. The buttons at the single places (map, voice, game corner …) stay. After the first setup MoveEye asks once at the top of the page «For on the road: load all packages now?».</p>',
    "fr": '<p id="pk-help"><b>📦 Paquets (Réglages → Système et mises à jour → Paquets, administrateur seulement) :</b> tout ce que MoveEye peut charger en plus pour la route, à un seul endroit – par groupes : cartes (carte hors ligne de la Suisse avec carte topo, relief et recherche de lieux, données d’altitude, eau potable, dehors, Wildcamp, Bergtal), voix (voix Piper de chaque langue, reconnaissance vocale pour Blinki), IA (modèle IA, propre modèle IA, identification des espèces, modèle de langue pour Blinki) et jeux. Chaque paquet montre sa taille et son état : ✅ chargé · ⬆ mise à jour (une ancienne version est là) · ⬜ manque · ⏳ vient avec une mise à jour. «⬇ Tout charger» charge tout ce qui manque – sauf les deux modèles IA (modèle IA, propre modèle IA) : ils activent la détection IA après le chargement et ne se chargent que s’ils sont cochés («⬇ Charger la sélection») ; «⬇ Charger la sélection» charge seulement les paquets cochés. Avant, MoveEye montre la somme et vérifie la place libre sur la carte mémoire (la réserve du «Sac à dos numérique» reste libre) ; ensuite les paquets se chargent l’un après l’autre avec la progression totale. Pendant une alarme le chargement fait une pause et reprend tout seul ensuite. Si la connexion est coupée, le paquet est chargé à nouveau la fois suivante (si possible là où il s’est arrêté). Le tout fait plusieurs Go – charger de préférence à la maison en Wi-Fi. Les boutons aux différents endroits (carte, voix, coin des jeux …) restent. Après la première configuration, MoveEye demande une fois en haut de la page «Pour la route : charger tous les paquets maintenant ?».</p>',
    "it": '<p id="pk-help"><b>📦 Pacchetti (Impostazioni → Sistema e aggiornamenti → Pacchetti, solo amministratore):</b> tutto quello che MoveEye può caricare in più per il viaggio, in un solo posto – per gruppi: carte (carta offline della Svizzera con carta topografica, rilievo e ricerca di luoghi, dati d’altitudine, acqua potabile, all’aperto, Wildcamp, Bergtal), voci (voce Piper di ogni lingua, riconoscimento vocale per Blinki), IA (modello IA, modello IA proprio, identificazione delle specie, modello linguistico per Blinki) e giochi. Ogni pacchetto mostra la dimensione e lo stato: ✅ caricato · ⬆ aggiornamento (c’è una versione più vecchia) · ⬜ manca · ⏳ arriva con un aggiornamento. «⬇ Carica tutto» carica tutto quello che manca – tranne i due modelli IA (modello IA, modello IA proprio): attivano il riconoscimento IA dopo il caricamento e si caricano solo se spuntati («⬇ Carica i selezionati»); «⬇ Carica i selezionati» carica solo i pacchetti spuntati. Prima MoveEye mostra la somma e controlla lo spazio libero sulla scheda di memoria (la riserva dello «Zaino digitale» resta libera); poi i pacchetti si caricano uno dopo l’altro con l’avanzamento totale. Durante un allarme il caricamento si ferma e riprende da solo dopo. Se la connessione si interrompe, il pacchetto viene caricato di nuovo la volta successiva (dove possibile dal punto in cui si è fermato). Tutto insieme sono diversi GB – meglio caricare a casa con il Wi-Fi. I pulsanti nei singoli posti (carta, voce, angolo dei giochi …) restano. Dopo la prima configurazione MoveEye chiede una volta in alto sulla pagina «Per il viaggio: caricare ora tutti i pacchetti?».</p>',
    "rm": '<p id="pk-help"><b>📦 Pachets (Parameters → Sistem ed actualisaziuns → Pachets, mo administratur):</b> tut quai che MoveEye po chargiar ultra per la via, en in lieu – tenor gruppas: chartas (charta offline da la Svizra cun charta topografica, relief e tschertga da lieus, datas d’autezza, aua da baiver, ordadora, Campadi liber, Bergtal), vuschs (vusch Piper da mintga lingua, renconuschientscha da la vusch per Blinki), IA (model IA, agen model IA, determinar spezias, model da lingua per Blinki) e gieus. Mintga pachet mussa sia grondezza e ses stadi: ✅ chargià · ⬆ actualisaziun (ina versiun pli veglia è qua) · ⬜ manca · ⏳ vegn cun in’actualisaziun. «⬇ Chargiar tut» chargia tut quai che manca – ma betg ils dus models IA (model IA, agen model IA): els activeschan suenter il chargiar la renconuschientscha IA e vegnan chargiads mo sch’els èn marcads («⬇ Chargiar ils tschernids»); «⬇ Chargiar ils tschernids» chargia mo ils pachets marcads. Avant mussa MoveEye la summa e controllescha il plaz liber sin la carta da memoria (la reserva dal «Satgados digital» resta libra); lura chargian ils pachets in suenter l’auter cun il progress total. Durant in alarm fa il chargiar ina pausa e cuntinuescha suenter da sez. Sche la colliaziun vegn interrutta, vegn il pachet chargià danovamain la proxima giada (nua ch’i va dal lieu nua ch’el è sa fermà). Tut ensemen èn quai plirs GB – il meglier chargiar a chasa en il WLAN. Ils buttuns als singuls lieus (charta, vusch, chantun da gieus …) restan. Suenter l’emprima configuraziun dumonda MoveEye ina giada sisum la pagina «Per la via: chargiar ussa tut ils pachets?».</p>',
}


def _help_pk(doc, lang):
    i = doc.find('<section id="system"')
    if i < 0 or 'id="pk-help"' in doc:
        return doc
    j = doc.find("</section>", i)
    return doc[:j] + HELP_PK[lang] + doc[j:] if j >= 0 else doc


_hp_en_pk = HELP_PAGE.find('<div lang="en">')
if _hp_en_pk > 0:
    HELP_PAGE = _help_pk(HELP_PAGE[:_hp_en_pk], "de") + _help_pk(HELP_PAGE[_hp_en_pk:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_pk(HELP_X[_L], _L)


# ---- texts (de / fr / it / rm; the key is the English text) ---------------------------------------------------------------------
_HX_PAKETE = {
    "Packages": ("Pakete", "Paquets", "Pacchetti", "Pachets"),
    "Maps": ("Karten", "Cartes", "Carte", "Chartas"),
    "Voices": ("Stimmen", "Voix", "Voci", "Vuschs"),
    "Media": ("Medien", "Médias", "Media", "Medias"),
    "Speech recognition (Blinki)": ("Spracherkennung (Blinki)", "Reconnaissance vocale (Blinki)", "Riconoscimento vocale (Blinki)",
                                    "Renconuschientscha da la vusch (Blinki)"),
    "Species identification (BioCLIP)": ("Arten bestimmen (BioCLIP)", "Identifier les espèces (BioCLIP)", "Identificare le specie (BioCLIP)",
                                         "Determinar spezias (BioCLIP)"),
    "Blinki language model": ("Sprachmodell für Blinki", "Modèle de langue pour Blinki", "Modello linguistico per Blinki", "Model da lingua per Blinki"),
    "Flight of the Amazon Queen": ("Flight of the Amazon Queen", "Flight of the Amazon Queen", "Flight of the Amazon Queen", "Flight of the Amazon Queen"),
    "map, topo map, relief and place search": ("Karte, Topo-Karte, Relief und Ortssuche", "carte, carte topo, relief et recherche de lieux",
                                               "carta, carta topografica, rilievo e ricerca di luoghi", "charta, charta topografica, relief e tschertga da lieus"),
    "map in the look of the swisstopo app, needs the offline map": ("Karte im Aussehen der swisstopo-App, braucht die Offline-Karte",
        "carte dans le style de l’app swisstopo, nécessite la carte hors ligne", "carta nello stile dell’app swisstopo, richiede la carta offline",
        "charta en il stil da l’app swisstopo, dovra la charta offline"),
    "tours: profile and walking time, 3D": ("Touren: Profil und Wanderzeit, 3D", "randonnées : profil et temps de marche, 3D", "percorsi: profilo e tempo di marcia, 3D",
                                            "turas: profil e temp da chaminar, 3D"),
    "OpenStreetMap layer on the map": ("OpenStreetMap-Ebene auf der Karte", "couche OpenStreetMap sur la carte", "livello OpenStreetMap sulla carta",
                                       "nivel OpenStreetMap sin la charta"),
    "protected areas on the map": ("Schutzgebiete auf der Karte", "zones protégées sur la carte", "zone protette sulla carta", "zonas protegidas sin la charta"),
    "map of the valley in the simulator": ("Karte des Tals im Simulator", "carte de la vallée dans le simulateur", "carta della valle nel simulatore",
                                           "charta da la val en il simulatur"),
    "Whisper tiny, offline": ("Whisper tiny, offline", "Whisper tiny, hors ligne", "Whisper tiny, offline", "Whisper tiny, offline"),
    "SSD MobileNet V2 · persons, animals, vehicles": ("SSD MobileNet V2 · Personen, Tiere, Fahrzeuge", "SSD MobileNet V2 · personnes, animaux, véhicules",
                                                      "SSD MobileNet V2 · persone, animali, veicoli", "SSD MobileNet V2 · persunas, animals, vehichels"),
    "MoveEye model (YOLO), trained on GitHub": ("MoveEye-Modell (YOLO), trainiert auf GitHub", "modèle MoveEye (YOLO), entraîné sur GitHub",
                                                "modello MoveEye (YOLO), allenato su GitHub", "model MoveEye (YOLO), trenà sin GitHub"),
    "plants, animals, fungi on a photo": ("Pflanzen, Tiere, Pilze auf einem Foto", "plantes, animaux, champignons sur une photo",
                                          "piante, animali, funghi su una foto", "plantas, animals, bulieus sin ina foto"),
    "«Ask Blinki» on the device": ("«Blinki fragen» auf dem Gerät", "«Demander à Blinki» sur l’appareil", "«Chiedi a Blinki» sul dispositivo",
                                   "«Dumandar Blinki» sin l’apparat"),
    "Deutsch + English": ("Deutsch + English", "Deutsch + English", "Deutsch + English", "Deutsch + English"),
    "loaded": ("geladen", "chargé", "caricato", "chargià"),
    "update": ("Update", "mise à jour", "aggiornamento", "actualisaziun"),
    "missing": ("fehlt", "manque", "manca", "manca"),
    "Everything for on the road at once: maps, voices, AI and games. The buttons at the single places stay.":
        ("Alles für unterwegs auf einmal: Karten, Stimmen, KI und Spiele. Die Knöpfe an den einzelnen Orten bleiben.",
         "Tout pour la route d’un coup : cartes, voix, IA et jeux. Les boutons aux différents endroits restent.",
         "Tutto per il viaggio in una volta: carte, voci, IA e giochi. I pulsanti nei singoli posti restano.",
         "Tut per la via en ina giada: chartas, vuschs, IA e gieus. Ils buttuns als singuls lieus restan."),
    "⬇ Load all": ("⬇ Alle laden", "⬇ Tout charger", "⬇ Carica tutto", "⬇ Chargiar tut"),
    "⬇ Load chosen": ("⬇ Ausgewählte laden", "⬇ Charger la sélection", "⬇ Carica i selezionati", "⬇ Chargiar ils tschernids"),
    "Still to load: {n} packages · {size}": ("Noch zu laden: {n} Pakete · {size}", "Encore à charger : {n} paquets · {size}", "Ancora da caricare: {n} pacchetti · {size}",
                                             "Anc da chargiar: {n} pachets · {size}"),
    "Free on the memory card: {free} ({res} stay free)": ("Frei auf der Speicherkarte: {free} ({res} bleiben frei)",
                                                          "Libre sur la carte mémoire : {free} ({res} restent libres)",
                                                          "Libero sulla scheda di memoria: {free} ({res} restano liberi)",
                                                          "Liber sin la carta da memoria: {free} ({res} restan libers)"),
    "All packages are loaded.": ("Alle Pakete sind geladen.", "Tous les paquets sont chargés.", "Tutti i pacchetti sono caricati.", "Tut ils pachets èn chargiads."),
    "Load {n} packages now, together {size}? Free on the memory card: {free}. The packages load one after the other.":
        ("{n} Pakete jetzt laden, zusammen {size}? Frei auf der Speicherkarte: {free}. Die Pakete laden nacheinander.",
         "Charger {n} paquets maintenant, en tout {size} ? Libre sur la carte mémoire : {free}. Les paquets se chargent l’un après l’autre.",
         "Caricare ora {n} pacchetti, in tutto {size}? Libero sulla scheda di memoria: {free}. I pacchetti si caricano uno dopo l’altro.",
         "Chargiar ussa {n} pachets, ensemen {size}? Liber sin la carta da memoria: {free}. Ils pachets chargian in suenter l’auter."),
    "Loading {i}/{n}: {name}": ("Lädt {i}/{n}: {name}", "Chargement {i}/{n} : {name}", "Carico {i}/{n}: {name}", "Chargia {i}/{n}: {name}"),
    "⏸ Paused – alarm. Goes on by itself afterwards.": ("⏸ Pausiert – Alarm. Geht danach von selbst weiter.", "⏸ En pause – alarme. Reprend tout seul ensuite.",
                                                       "⏸ In pausa – allarme. Riprende da solo dopo.", "⏸ Pausa – alarm. Cuntinuescha suenter da sez."),
    "Done: {n} packages loaded.": ("Fertig: {n} Pakete geladen.", "Terminé : {n} paquets chargés.", "Fatto: {n} pacchetti caricati.", "Fatg: {n} pachets chargiads."),
    "Not loaded:": ("Nicht geladen:", "Pas chargé :", "Non caricato:", "Betg chargià:"),
    "Cancelled.": ("Abgebrochen.", "Interrompu.", "Interrotto.", "Interrut."),
    "Choose at least one package.": ("Mindestens ein Paket anhaken.", "Coche au moins un paquet.", "Spunta almeno un pacchetto.", "Marcar almain in pachet."),
    "Not enough free space on the memory card for this choice.": ("Zu wenig freier Platz auf der Speicherkarte für diese Auswahl.",
                                                                  "Pas assez de place libre sur la carte mémoire pour ce choix.",
                                                                  "Spazio libero insufficiente sulla scheda di memoria per questa scelta.",
                                                                  "Memia pauc plaz liber sin la carta da memoria per questa tscherna."),
    "For on the road: load all packages now?": ("Für unterwegs: jetzt alle Pakete laden?", "Pour la route : charger tous les paquets maintenant ?",
                                                "Per il viaggio: caricare ora tutti i pacchetti?", "Per la via: chargiar ussa tut ils pachets?"),
    "📦 Show packages": ("📦 Pakete zeigen", "📦 Voir les paquets", "📦 Mostra i pacchetti", "📦 Mussar ils pachets"),
    "Needs internet. An interrupted package is loaded again next time.": ("Braucht Internet. Ein abgebrochenes Paket wird beim nächsten Mal wieder geladen.",
                                                                         "Il faut internet. Un paquet interrompu est rechargé la fois suivante.",
                                                                         "Serve internet. Un pacchetto interrotto viene ricaricato la volta successiva.",
                                                                         "Dovra internet. In pachet interrut vegn chargià danovamain la proxima giada."),
    "Nothing to load - everything chosen is there.": ("Nichts zu laden – alles Ausgewählte ist da.", "Rien à charger – tout ce qui est choisi est là.",
                                                      "Niente da caricare – tutto il selezionato c’è.", "Nagut da chargiar – tut il tschernì è qua."),
    "Not enough free space: needs {need}, free {free} ({res} must stay free).": ("Zu wenig Platz: braucht {need}, frei {free} ({res} müssen frei bleiben).",
                                                                                "Pas assez de place : il faut {need}, libre {free} ({res} doivent rester libres).",
                                                                                "Spazio insufficiente: servono {need}, liberi {free} ({res} devono restare liberi).",
                                                                                "Memia pauc plaz: dovra {need}, liber {free} ({res} ston restar libers)."),
    "not loaded": ("nicht geladen", "pas chargé", "non caricato", "betg chargià"),
    "The additional data is missing - update MoveEye.": ("Die Zusatzdaten fehlen – MoveEye aktualisieren.", "Les données supplémentaires manquent – mets MoveEye à jour.",
                                                         "Mancano i dati supplementari – aggiorna MoveEye.", "Las datas supplementaras mancan – actualisar MoveEye."),
    "switches on the AI detection after loading": ("schaltet nach dem Laden die KI-Erkennung ein", "active la détection IA après le chargement",
                                                   "attiva il riconoscimento IA dopo il caricamento", "activescha la renconuschientscha IA suenter il chargiar"),
    "unknown action": ("unbekannte Aktion", "action inconnue", "azione sconosciuta", "acziun nunenconuschenta"),
}
hx_register(_HX_PAKETE)
WEB_PAGE = WEB_PAGE.replace("/*PKDE*/{}", "/*PKDE*/" + json.dumps({_k: DE.get(_k, _k) for _k in PK_JS_KEYS}, ensure_ascii=False), 1)
