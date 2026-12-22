#@ MoveEye – Teil 639zzzzzzzzzzzzzh: Simulator «von Hand gewählt» bleibt gewählt, «Freigeben» (Besitzer 20.12.2026); Pop-up «Simulator wählen»,
#@   eine Zeile je Simulator (direkt + Tunnel), Weg automatisch (Besitzer 21.12.2026, 5.18.0); Warnung «zwei Simulatoren» (5.19.0);
#@   zwei Linien am Tunnel (Besitzer 22.12.2026): Name «Computername · Linie 1 / 2», MoveEye wechselt nie von selbst.
#@   Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: simulator, web, fenster
#@ Einstieg: sim_pick_use() / sim_pick_way() (550 «use», Fenster, Freigeben), sim_pick_set(), sim_pick_active(), sim_chosen() (180 _tun_reclaim,
#@   300 sim_auto_adopt), sim_line_up() (180 Tunnel-Aufbau), sim_title() / sim_lines() / sim_gone_tick() (Name, Zustand, Ausfall),
#@   sim_pick_route() (180 helper_tick, alle 10 s), sim_release() (550 «release»),
#@   sim_pick_info() / sim_pick_rows() (340 sim_status «pick»), simwahl_tk_build() (570 Abschnitt Simulator), SIMPOP_JS (Seite Sim, Pop-up), sim_reach_kick() (Faden «simreach»
#@   bei Bedarf: /info der gefundenen Simulatoren, höchstens alle 12 s)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/sim_wahl_test.py, werkzeuge/sim_linien_test.py, simwahl_selftest
#@ Entscheide: Wahl bleibt «Bis ich neu wähle oder er ~3 Min. ganz weg ist», «Freigeben = MoveEye nimmt sofort den anderen»,
#@   Tunnel bleibt offen (Besitzer 20.12.2026, Codewort); Pop-up «Simulator wählen», nur Webseite, Weg automatisch (Besitzer 21.12.2026,
#@   Codewort 21:00) – siehe unten wörtlich; zwei Linien, Name Computername + Linie, Ausfall nur melden: MoveEye wechselt nie von
#@   selbst, auch nicht mehr nach ~3 Min. (Besitzer 22.12.2026, Codewort 15:25)
# ----------------------------------------------------------------------------
# Problem (Besitzer 20.12.2026): «Ich habe momentan zwei Simulatoren laufen, aber den einen kann ich nicht anwählen. Er wechselt
# immer wieder zum anderen. … Ich möchte ihn aber auch sofort freigeben können so dass Move sofort übernehmen kann.»
# Ursache: der HP kommt über den Tunnel (127.0.0.1:18765, Teil 180). _tun_reclaim() sprang zurück zum Tunnel, sobald der von Hand
# gewählte direkte Simulator (Laptop, ausgelastet) 8 s nicht antwortete; auch der Tunnel-Aufbau (180) und sim_auto_adopt (300)
# setzten sim_url um.
# Entscheide (Fragebogen 20.12.2026, wörtlich, Codewort bestätigt):
#   Wahl:      «Bis ich neu wähle oder er ~3 Min. ganz weg ist (Empfohlen)»
#   Freigeben: «Ja, Freigeben = MoveEye nimmt sofort den anderen (Empfohlen)» – der Tunnel bleibt offen, wird nur nicht genutzt
#   si-title:  «Ja (Empfohlen)» – der Titel «Simulator intern …» stand als «si-title» da (639zx), alle 5 Sprachen
# Umsetzung:
#   * «Verwenden» (Web 550 action «use», Fenster hier) merkt die Wahl: sim_pick_url (die Adresse, wie sie in sim_url steht; Tunnel =
#     http://127.0.0.1:18765) + sim_pick_t. Solange sie gilt, ändern _tun_reclaim, der Tunnel-Aufbau und sim_auto_adopt sim_url nicht.
#   * Die Wahl gilt nur, solange sim_url noch genau diese Adresse ist (setzt jemand anderes die Adresse – Simulator intern –
#     ist sie von selbst vorbei). Bis 5.21.0 endete sie nach ~3 Min. ohne den Simulator; seit den zwei Linien (22.12.2026) nicht mehr:
#     fällt er aus, meldet MoveEye es nur (sim_gone_tick), und der Besitzer tippt den anderen an.
#   * «Freigeben» (nur auf der Karte des Tunnel-Simulators, der in Gebrauch ist): sofort der andere gefundene Simulator (zuletzt von
#     Hand gewählter direkter, sonst der mit der neuesten Meldung); gilt als Wahl von Hand; der Tunnel bleibt offen. Keiner da: grau.
# ----------------------------------------------------------------------------
SIM_TUN_URL = "http://127.0.0.1:18765"           # die lokale Tür des Tunnels (180 TUN_LOCAL)
SIM_GONE = 30.0                                  # s ohne Antwort des benutzten Simulators -> melden (sim_gone_tick)
SIMPICK = {"ok_t": START, "gone": 0.0}           # letzte Antwort des benutzten Simulators; gone = seit wann der Ausfall gemeldet ist
CFG.setdefault("sim_pick_url", "")
CFG.setdefault("sim_pick_t", 0.0)
CFG.setdefault("sim_pick_direct", "")            # die zuletzt von Hand gewählte direkte Adresse (für «Freigeben»)
CFG.setdefault("sim_pick_home", "")              # 5.18.0: die direkte Adresse des benutzten Simulators (auch wenn er über den Tunnel kommt)
for _k, _v in {"tunnel_line": 0,                 # zwei Linien (180): die benutzte Linie (0 = noch nie gewählt: Linie 1)
               "tunnel_code2": "", "tunnel_name1": "", "tunnel_name2": "",      # Code der Linie 2; Computername, der zuletzt auf der Linie war
               "sim_used_url": "", "sim_used_host": ""}.items():                # der Simulator, der zuletzt geantwortet hat / gewählt ist
    CFG.setdefault(_k, _v)
    DEFAULTS.setdefault(_k, _v)
SIMROUTE = {"fail": 0.0, "okn": 0}               # 5.18.0: Weg automatisch (sim_pick_route)
SIMREACH = {}                                    # 5.18.0: direkte Adresse -> {"t", "ok"}: antwortet sie auf /info? (sim_reach_kick)
_SIM_TAKE = threading.Lock()


def _sim_url_norm(u):
    return str(u or "").strip().rstrip("/")


def _um_sim_linien(cfg_in):
    """Umzug (040): die Einrichtung von vor den zwei Linien läuft unverändert weiter – ihr Simulator gilt als «in Gebrauch»"""
    if isinstance(cfg_in, dict) and "sim_used_url" not in cfg_in:
        u = _sim_url_norm(cfg_in.get("sim_url"))
        if u and u != "http://127.0.0.1:8765":
            CFG["sim_used_url"] = u
    if CFG.get("tunnel_line") not in (0, 1, 2):
        CFG["tunnel_line"] = 0


CFG_MIGRATIONS.append(_um_sim_linien)


def sim_pick_set(url, who="web", home=None, host=""):
    """eine Wahl von Hand merken (url = die Adresse, die jetzt in sim_url steht; home = die direkte Adresse desselben Simulators,
    auch wenn er gerade über den Tunnel kommt – 5.18.0: der Weg passt sich an, die Wahl bleibt)"""
    u = _sim_url_norm(url)
    CFG["sim_pick_url"] = u; CFG["sim_pick_t"] = time.time()
    CFG["sim_pick_home"] = _sim_url_norm(home if home is not None else ("" if u == SIM_TUN_URL else u))
    CFG["sim_used_url"] = u; CFG["sim_used_host"] = host
    SIMPICK.update(ok_t=time.time(), gone=0.0)
    SIMROUTE.update(fail=0.0, okn=0)
    if u and u != SIM_TUN_URL:
        CFG["sim_pick_direct"] = u
    log_event("sys", f"Simulator chosen by hand: {sim_title_text() or u} ({who}) - it stays until a new choice")


def _sim_found_recent(u):
    now = time.time()
    try:
        p_ = urllib.parse.urlsplit(u)
        e_ = SIMFOUND.get(f"{'127.0.0.1' if str(p_.hostname).startswith('127.') else p_.hostname}:{p_.port or 8765}") or {}
        return bool(e_) and now - float(e_.get("t") or 0) < 15
    except ValueError:
        return False


def sim_pick_active():
    """True, solange die Wahl von Hand gilt"""
    u = _sim_url_norm(CFG.get("sim_pick_url"))
    if not u:
        return False
    if _sim_url_norm(CFG.get("sim_url")) != u:      # die Adresse wurde anders gesetzt (Simulator intern …)
        CFG["sim_pick_url"] = ""; save_settings()
        return False
    return True


def sim_chosen():
    """ist schon ein Simulator gewählt (von Hand) oder in Gebrauch (hat MoveEye schon geantwortet)? Dann wechselt MoveEye nie von selbst.
    Der Tunnel zählt nur, solange er eingeschaltet ist."""
    u = _sim_url_norm(CFG.get("sim_url"))
    if not u or (u == SIM_TUN_URL and not CFG.get("tunnel_on") and not HOST.get("on")):
        return False
    return sim_pick_active() or u == SIM_TUN_URL or _sim_url_norm(CFG.get("sim_used_url")) == u


def sim_used_mark():
    """aus 350, nach der ersten Antwort: dieser Simulator ist jetzt in Gebrauch (gemerkt, auch über einen Neustart)"""
    u = _sim_url_norm(CFG.get("sim_url")); i_ = SIM.get("info") or {}
    h_ = _host_clean(i_.get("host")) or CFG.get("sim_used_host") or ""
    if u and (CFG.get("sim_used_url") != u or CFG.get("sim_used_host") != h_):
        CFG["sim_used_url"] = u; CFG["sim_used_host"] = h_; save_settings()


def sim_line_up(n):
    """aus 180: auf Linie n hat sich ein Simulator verbunden. Nichts gewählt oder in Gebrauch -> diesen nehmen; sonst ist er nur bereit"""
    threading.Thread(target=_tun_ask, args=(n,), daemon=True, name="tunwer").start()
    with _SIM_TAKE:
        if sim_chosen() or (SIM.get("ok") and time.time() - float(SIM.get("t") or 0) < 5):
            return False
        TUN["prev_url"] = CFG["tunnel_prev_url"] = _sim_url_norm(CFG.get("sim_url"))
        CFG["sim_used_host"] = ""; CFG["sim_pick_home"] = ""
        sim_switch(SIM_TUN_URL, n)
        SIMPICK.update(ok_t=time.time(), gone=0.0)
        save_settings()
    log_event("sys", f"No simulator in use yet - MoveEye takes the one on line {n}")
    _sim_reopen()
    return True


def _sim_pick_home():
    """die direkte Adresse des benutzten Simulators ('' = nur über den Tunnel bekannt)"""
    u = _sim_url_norm(CFG.get("sim_url"))
    if u and u != SIM_TUN_URL:
        return u
    return _sim_url_norm(CFG.get("sim_pick_home"))


def _url_hp(u):
    try:
        p_ = urllib.parse.urlsplit(u); h = str(p_.hostname or "")
        return ("127.0.0.1" if h.startswith("127.") else h), int(p_.port or 8765)
    except ValueError:
        return "", 0


def _sim_u(x):
    return f"http://{x['ip']}:{x['port']}"


def _tun_id_set(n, d, peer):
    """was der Simulator auf Linie n über sich sagt (/info); der Computername bleibt gemerkt (auch wenn er weg ist)"""
    L = TUNS[n]; h_ = _host_clean(d.get("host"))
    if L["peer"] != peer:
        return
    L["id"] = {"t": time.time(), "name": str(d.get("name") or "")[:60], "host": h_, "version": str(d.get("version") or "")[:20]}
    if h_ and CFG.get(f"tunnel_name{n}") != h_:
        CFG[f"tunnel_name{n}"] = h_; SIMPICK["save"] = True      # gespeichert in sim_gone_tick (diese Stelle läuft auch in Abfragen der Seite)


def _tun_ask(n):
    for w_ in (0.3, 2.0, 5.0):                       # gleich nach dem Verbinden ist der Simulator manchmal noch beschäftigt
        time.sleep(w_)
        peer = TUNS[n]["peer"]; d = tunnel_info(n)
        if d:
            _tun_id_set(n, d, peer); return True
        if not tunnel_active(n):
            return False
    return False


def _tun_ident(n=None):
    """5.18.0: Name / Rechner / Version des Simulators auf der Linie – aus der Verbindung (MoveEye nutzt ihn gerade) oder aus der eigenen
    Abfrage (180 tunnel_info); gilt, bis sich dort ein anderer verbindet"""
    n = n or tunnel_line()
    if not tunnel_active(n):
        return {}
    i_ = SIM.get("info") or {}
    if (sim_key() == (SIM_TUN_URL, n) and SIM.get("info_tok") == _sim_token() and SIM.get("ok") and time.time() - float(SIM.get("t") or 0) < 5
            and isinstance(i_, dict) and i_.get("name")):
        _tun_id_set(n, i_, TUNS[n]["peer"])
    return TUNS[n]["id"]


def _tun_entry(n=None):
    """5.18.0: der gefundene Simulator (Suche / Meldung), der derselbe ist wie der auf Linie n: gleiche Adresse wie der Tunnel-PC, sonst
    gleicher Rechnername (meldet der Simulator selbst, /info «host»). Mehrere auf diesem PC: nur, wenn Name / Version ihn eindeutig
    machen – sonst keiner (lieber zwei Zeilen als der falsche Simulator)."""
    n = n or tunnel_line()
    if not tunnel_active(n):
        return None
    peer = TUNS[n]["peer"]; ti = _tun_ident(n)
    F = [x for x in sim_found() if _sim_u(x) != SIM_TUN_URL]
    c_ = [x for x in F if peer and x["ip"] == peer]
    if not c_ and ti.get("host"):
        h_ = ti["host"].lower()
        c_ = [x for x in F if _host_clean(x.get("host_told")).lower() == h_]
    if len(c_) > 1 and ti.get("name"):
        c_ = [x for x in c_ if x.get("name") == ti["name"]]
    o = TUNS[3 - n]
    if len(c_) != 1 or (tunnel_active(3 - n) and o["peer"] == peer):      # zwei Simulatoren auf demselben PC, je eine Linie
        return None
    return c_[0]


def _tun_url_line(u):
    """auf welcher Linie ist derselbe Simulator wie der mit der direkten Adresse u? 0 = auf keiner"""
    u = _sim_url_norm(u)
    if not u or u == SIM_TUN_URL:
        return 0
    ip, _p = _url_hp(u)
    for n in (tunnel_line(), 3 - tunnel_line()):
        if not tunnel_active(n):
            continue
        e_ = _tun_entry(n)
        if e_:
            if u == _sim_u(e_):
                return n
        elif ip and ip == TUNS[n]["peer"] and not any(x["ip"] == ip for x in sim_found()):
            return n
    return 0


def _tun_match_url(u):
    """die direkte Adresse u ist derselbe Simulator wie einer am (aktiven) Tunnel"""
    return bool(_tun_url_line(u))


# ---- Name und Zustand (Besitzer 22.12.2026: «Ich möchte ausserdem auch klar sehen, mit welchen Simulator, dass ich verbunden bin.») ----
def tunnel_name(n):
    """der Computername auf Linie n: was der Simulator selbst sagt, sonst der Name der Adresse, sonst der zuletzt gemerkte"""
    if tunnel_active(n):
        p_ = TUNS[n]["peer"]
        return _tun_ident(n).get("host") or sim_host(p_) or p_
    return CFG.get(f"tunnel_name{n}") or ""


def sim_line_now():
    """die Linie des benutzten Simulators (auch wenn MoveEye ihn direkt erreicht); 0 = ohne Tunnel"""
    u = _sim_url_norm(CFG.get("sim_url"))
    return tunnel_line() if u == SIM_TUN_URL else _tun_url_line(u)


def sim_title():
    """der benutzte Simulator für die Anzeige: Computername und Linie («LAPTOP · Linie 1», ohne Tunnel «… · direkt»)"""
    if not sim_chosen():
        return {"host": "", "line": 0}
    n = sim_line_now()
    if n:
        return {"host": tunnel_name(n), "line": n}
    u = _sim_url_norm(CFG.get("sim_url")); ip, port = _url_hp(u)
    i_ = SIM.get("info") or {}
    e_ = SIMFOUND.get(f"{ip}:{port}") or {}
    h_ = _host_clean(i_.get("host")) or _host_clean(e_.get("host_told")) or CFG.get("sim_used_host") or sim_host(ip) or ip
    return {"host": h_, "line": 0}


def sim_title_text(lang=None, t_=None):
    t_ = t_ or sim_title()
    return (t_["host"] + " · " + (tr("sl-line", lang) + f" {t_['line']}" if t_["line"] else tr("sp-direct", lang))) if t_["host"] else ""


def sim_lines(codes=False):
    """beide Linien: Name, Zustand (use = in Gebrauch · ready = bereit · off = nicht verbunden), Code (nur für den Administrator)"""
    cur = sim_line_now(); out = []
    for n, L in TUNS.items():
        a_ = tunnel_active(n); ti = _tun_ident(n)
        out.append({"line": n, "code": tunnel_code(n) if codes else "", "active": a_, "state": "off" if not a_ else "use" if n == cur else "ready",
                    "host": tunnel_name(n), "name": ti.get("name") or "", "version": ti.get("version") or "", "peer": L["peer"] if a_ else "",
                    "open": L["open"], "mb": round(L["bytes"] / 1e6, 1)})
    return out


def tunnel_codes_text(lang=None):
    """für die QR-Karten (587): beide Codes in einer Zeile"""
    return " · ".join(f"{tr('Code', lang)} {tr('sl-line', lang)} {n}: {tunnel_code(n)}" for n in TUNS)


def sim_used_online():
    """300 «Simulation von selbst ein»: der gewählte Simulator ist da (Linie, Meldung oder Suche); noch keiner gewählt: jeder zählt"""
    if not sim_chosen():
        return True
    u = _sim_url_norm(CFG.get("sim_url"))
    if u == SIM_TUN_URL:
        return bool(tunnel_active()) or HOST.get("on", False)
    return any(_sim_u(x) == u for x in sim_found()) or bool(_tun_url_line(u)) or sim_moved() is not None


def sim_bar_state():
    """für den Streifen «SIMULATION» auf jeder Seite (138, /api/simbar): Name + Linie, ⚠ wenn er nicht antwortet oder kein Bild kommt"""
    return {"title": sim_title(), "warn": bool(CFG.get("sim_on")) and not (sim_ok_now() and sim_picture_ok())}


def sim_ok_now():
    return bool(CFG.get("sim_on")) and bool(SIM.get("ok")) and time.time() - float(SIM.get("t") or 0) < 5


def sim_gone_tick():
    """alle 10 s (180 helper_tick): der benutzte Simulator antwortet nicht mehr -> nur melden (Protokoll, Streifen), nie selbst wechseln"""
    now = time.time()
    if SIMPICK.pop("save", None):
        save_settings()
    if not CFG.get("sim_on") or sim_ok_now() or not sim_chosen():
        if SIMPICK["gone"] and sim_ok_now():
            log_event("sys", f"Simulator {sim_title_text()} answers again")
        SIMPICK.update(ok_t=now, gone=0.0)
        return
    if not SIMPICK["gone"] and now - SIMPICK["ok_t"] > SIM_GONE:
        SIMPICK["gone"] = now
        o_ = ", ".join(sim_title_text(None, x) for x in sim_others())
        log_event("sys", f"Simulator {sim_title_text()} does not answer - MoveEye stays with it" + (f" (ready: {o_} - choose it by hand)" if o_ else ""))


def sim_others():
    """die anderen, die sofort benutzt werden könnten (Name + Linie)"""
    return [{"host": r["host"] or r["name"], "line": r["line"]} for r in sim_pick_rows() if not r["cur"] and r["state"] in ("ok", "tunnel")]


def sim_gone_info():
    if not SIMPICK["gone"] or not CFG.get("sim_on") or sim_ok_now():
        return None
    return dict(sim_title(), ready=sim_others()[:3])


SIM_REACH_OK = 45.0                              # s: so lange gilt eine Antwort (oder keine) der direkten Adresse
_REACH = {"t": 0.0, "busy": False}


def _sim_info_get(u, timeout=1.2):
    try:
        with _SIM_OPENER.open(urllib.request.Request(u + "/info", headers={"User-Agent": "MotionWatch"}), timeout=timeout) as r:
            d = json.loads(r.read(65536))
        return d if isinstance(d, dict) and "cameras" in d else None
    except Exception:
        return None


def sim_direct_ok(u):
    """5.18.0: die direkte Adresse antwortet: MoveEye nutzt sie gerade mit Antworten auf Befehle (/state), oder die Abfrage (/info)
    bekam vor höchstens 45 s eine Antwort"""
    u = _sim_url_norm(u); now = time.time()
    if not u or u == SIM_TUN_URL:
        return False
    if _sim_url_norm(sim_base()) == u and SIM.get("ok") and now - float(SIM.get("t") or 0) < 5:
        return True
    r_ = SIMREACH.get(u)
    return bool(r_ and r_["ok"] and now - r_["t"] < SIM_REACH_OK)


def sim_reach_kick(force=False):
    """5.18.0, im Hintergrund (höchstens alle 12 s): antworten die direkten Adressen der gefundenen Simulatoren auf /info? Eine
    Linie, die MoveEye nicht benutzt: einmal pro Minute /info (wer ist dort? – Name, Zusammenführen); an den lokalen Türen vorbei"""
    if DEMO.get("on") or _REACH["busy"] or (not force and time.time() - _REACH["t"] < 12):
        return False
    _REACH.update(t=time.time(), busy=True)
    urls = [_sim_u(x) for x in sim_found() if _sim_u(x) != SIM_TUN_URL][:10]
    h_ = _sim_pick_home()
    if h_ and h_ not in urls:
        urls.append(h_)
    ask = [n for n in TUNS if tunnel_active(n) and sim_key() != (SIM_TUN_URL, n) and time.time() - (TUNS[n]["id"].get("t") or 0.0) > 60]

    def run():
        try:
            for u in urls:
                SIMREACH[u] = {"t": time.time(), "ok": _sim_info_get(u) is not None}
            for n in ask:
                peer = TUNS[n]["peer"]; d = tunnel_info(n)
                if d:
                    _tun_id_set(n, d, peer)
            for k in [k for k, v in SIMREACH.items() if time.time() - v["t"] > 900]:
                SIMREACH.pop(k, None)
        finally:
            _REACH["busy"] = False
    threading.Thread(target=run, daemon=True, name="simreach").start()
    return True


def sim_pick_way(ip, port, line=0):
    """5.18.0 «Verwenden» (Web, Pop-up, Fenster, Freigeben): (Adresse für sim_url, direkte Adresse desselben Simulators, Linie). Kommt er
    auch über den Tunnel: direkt, wenn die direkte Adresse antwortet, sonst der Tunnel (vorher, 2.95.68: immer der Tunnel)"""
    u = _sim_url_norm(f"http://{ip}:{port}")
    if u == SIM_TUN_URL:
        n = line if line in TUNS else tunnel_line()
        e_ = _tun_entry(n)
        return SIM_TUN_URL, (_sim_u(e_) if e_ else ""), n
    n = _tun_url_line(u)
    if n:
        r_ = SIMREACH.get(u)
        if not r_ or time.time() - r_["t"] > SIM_REACH_OK:      # noch nicht gefragt: jetzt kurz (höchstens 1.2 s)
            SIMREACH[u] = {"t": time.time(), "ok": _sim_info_get(u) is not None}
        if not sim_direct_ok(u):
            return SIM_TUN_URL, u, n
    return u, u, n


def sim_pick_use(ip, port, who="web", line=0):
    """einen Simulator von Hand wählen (Web «use», Fenster): der Weg nach sim_pick_way, die Wahl gemerkt. sim_switch (180) löst zuerst alle
    Verbindungen zum bisherigen Simulator."""
    u, h_, n = sim_pick_way(ip, port, line)
    host = tunnel_name(n) if n else _host_clean((SIMFOUND.get(f"{ip}:{port}") or {}).get("host_told"))
    with _SIM_TAKE:
        if u == SIM_TUN_URL and h_:
            TUN["prev_url"] = CFG["tunnel_prev_url"] = h_
        sim_switch(u, n or None)
        sim_pick_set(u, who, h_, host)
    return u


SIM_ROUTE_FAIL = 8.0                             # s: so lange antwortet die direkte Adresse nicht -> der Tunnel


def _sim_route_to(url, home, why, line=None):
    now = time.time(); hand = sim_pick_active()
    if url == SIM_TUN_URL:
        TUN["prev_url"] = CFG["tunnel_prev_url"] = home
        if now - SIMROUTE.get("direct_t", 0.0) < 120:        # eben erst direkt und schon wieder nicht: 10 Min. beim Tunnel bleiben
            SIMROUTE["block"] = now + 600
    else:
        SIMROUTE["direct_t"] = now
    with _SIM_TAKE:
        sim_switch(url, line)
        if hand:
            CFG["sim_pick_url"] = url
        CFG["sim_pick_home"] = home; CFG["sim_used_url"] = url
    SIMROUTE.update(fail=0.0, okn=0, rt=now)
    save_settings()
    log_event("sys", f"Simulator {sim_title_text()}: {why} ({url}) - the simulator stays the same")
    _sim_reopen()
    return url


def sim_pick_route():
    """5.18.0 (Besitzer 21.12.2026, «Weg automatisch»): der benutzte Simulator bleibt, MoveEye nimmt selbst den Weg, der funktioniert –
    direkt, wenn die direkte Adresse auf Befehle antwortet, sonst den Tunnel, wenn DERSELBE Simulator dort verbunden ist (egal auf welcher
    Linie); von Hand gewählt auch zurück auf direkt, wenn sie zweimal nacheinander antwortet. Alle 10 s (180 helper_tick).
    Fehler vorher (Elektro): von Hand direkt gewählt, die Windows-Firewall blockt eingehend, der Tunnel läuft - die Kopfbefehle kamen nie an."""
    sim_reach_kick()
    if not sim_chosen():
        SIMROUTE.update(fail=0.0, okn=0); return ""
    cur = _sim_url_norm(CFG.get("sim_url")); now = time.time()
    if cur == SIM_TUN_URL and tunnel_active():       # wer ist jetzt auf der Linie? (die Codes können getauscht sein)
        e_ = _tun_entry(); h_ = _sim_u(e_) if e_ else ""
        if h_ != (CFG.get("sim_pick_home") or "") and (h_ or (CFG.get("sim_pick_home") and _tun_ident().get("host")
                                                              and _tun_ident()["host"] != CFG.get("sim_used_host"))):
            CFG["sim_pick_home"] = h_; SIMROUTE["okn"] = 0
    h_ = _sim_pick_home()
    if not h_:
        return ""                                    # nur über den Tunnel bekannt: es gibt keinen anderen Weg
    if cur == h_:
        if CFG.get("sim_on"):
            ok_ = sim_ok_now()
        else:
            r_ = SIMREACH.get(h_)
            ok_ = not r_ or bool(r_["ok"]) or now - r_["t"] > SIM_REACH_OK
        n = 0 if ok_ else _tun_url_line(h_)
        if ok_ or not n:
            SIMROUTE["fail"] = 0.0; return ""
        if not SIMROUTE["fail"]:
            SIMROUTE["fail"] = now; return ""
        if now - SIMROUTE["fail"] < SIM_ROUTE_FAIL:
            return ""
        return _sim_route_to(SIM_TUN_URL, h_, "the direct address does not answer, it is also at the tunnel - through the tunnel", n)
    if cur == SIM_TUN_URL:
        gone = not tunnel_active()
        if not gone and (not sim_pick_active() or not _tun_match_url(h_) or now < SIMROUTE.get("block", 0.0)):
            return ""
        r_ = SIMREACH.get(h_) or {}
        if gone:                                     # der Tunnel ist weg: direkt nur, wenn derselbe dort auch wirklich antwortet
            if r_.get("ok") and now - r_["t"] < SIM_REACH_OK and _sim_same_host(h_):
                return _sim_route_to(h_, h_, "the tunnel is gone - directly")
            return ""
        if r_.get("t", 0.0) > SIMROUTE.get("rt", 0.0):
            SIMROUTE["rt"] = r_["t"]; SIMROUTE["okn"] = SIMROUTE["okn"] + 1 if r_.get("ok") else 0
        if SIMROUTE["okn"] >= 2:
            return _sim_route_to(h_, h_, "the direct address answers again - directly")
    return ""


def _sim_same_host(u):
    """ist unter der direkten Adresse u noch derselbe Computer wie der benutzte (Name)? Unbekannt = ja (gleiche Adresse)"""
    ip, port = _url_hp(u); h_ = _host_clean((SIMFOUND.get(f"{ip}:{port}") or {}).get("host_told")); want = CFG.get("sim_used_host") or ""
    return not h_ or not want or h_.lower() == want.lower()


def sim_moved():
    """aus 300 sim_auto_adopt: derselbe Computer meldet sich jetzt unter einer anderen Adresse (neue IP, Ausweich-Port) -> sein Eintrag.
    Nur, wenn die alte Adresse still ist und der Name eindeutig ist – ein anderer Simulator wird nie genommen."""
    u = _sim_url_norm(CFG.get("sim_url")); want = str(CFG.get("sim_used_host") or "").lower()
    if not want or u == SIM_TUN_URL or _sim_found_recent(u) or sim_ok_now():
        return None
    c_ = [x for x in sim_found() if _sim_u(x) not in (u, SIM_TUN_URL) and _host_clean(x.get("host_told")).lower() == want]
    return c_[0] if len(c_) == 1 else None


def sim_release_targets():
    """die anderen Simulatoren für «Freigeben»: gefunden (direkt) oder auf einer Linie, nicht der benutzte; der zuletzt von Hand gewählte
    zuerst, sonst die neueste Meldung"""
    cur = _sim_url_norm(sim_base()); n0 = sim_line_now(); peer = TUNS[n0]["peer"] if n0 and tunnel_active(n0) else ""
    out, seen = [], set()
    for n in TUNS:
        e_ = _tun_entry(n)
        if e_:
            seen.add(n)
        elif n != n0 and tunnel_active(n):
            out.append({"ip": "127.0.0.1", "port": 18765, "line": n, "name": _tun_ident(n).get("name") or "Simulator", "t": TUNS[n]["last"]})
    for x in sim_found():
        u = _sim_u(x)
        if u in (SIM_TUN_URL, cur) or (peer and x["ip"] == peer) or (n0 and _tun_url_line(u) == n0):
            continue
        out.append(dict(x, line=0))
    last = _sim_url_norm(CFG.get("sim_pick_direct"))
    return sorted(out, key=lambda x: (_sim_u(x) != last, -float(x.get("t") or 0)))


def _sim_reopen():
    w = WATCH_REF.get("w")
    if CFG.get("sim_on") and w is not None and str(CFG.get("source", "")).startswith("sim:"):
        w._open_gen += 1; w._start_opener(CFG["source"])


def sim_release(who="web"):
    """«Freigeben»: der Simulator in Gebrauch wird nicht mehr genutzt, MoveEye nimmt sofort den anderen; der Tunnel bleibt offen"""
    if not _sim_url_norm(CFG.get("sim_url")):
        return False, "not possible"
    was = sim_title_text() or _sim_url_norm(sim_base())
    t_ = sim_release_targets()
    if not t_:
        return False, "no other simulator found"
    u = sim_pick_use(t_[0]["ip"], t_[0]["port"], who + ", released " + was, t_[0].get("line") or 0)
    save_settings()
    log_event("sys", f"Simulator {was} released - {sim_title_text()} {u} taken over (the tunnel stays open)")
    _sim_reopen()
    return True, ""


def sim_pick_rows():
    """5.18.0 Pop-up «Simulator wählen»: jeder Simulator EINE Zeile (direkt und über den Tunnel zusammengeführt, _tun_entry), mit Linie und
    Zustand: run = in Gebrauch, antwortet · ok = erreichbar (direkt) · tunnel = bereit am Tunnel · check = wird geprüft · off = nicht erreichbar"""
    now = time.time(); cur = _sim_url_norm(sim_base()); hand = sim_pick_active(); run_ok = sim_ok_now()
    ent = {n: _tun_entry(n) for n in TUNS}; ln = tunnel_line(); chosen = sim_chosen()
    by = {_sim_u(e): n for n, e in ent.items() if e}
    rows = []
    for x in sim_found():
        u = _sim_u(x)
        if u == SIM_TUN_URL:
            continue
        rows.append({"ip": x["ip"], "port": x["port"], "name": x.get("name") or "Simulator", "host": x.get("host") or "", "line": by.get(u, 0),
                     "version": x.get("version") or "", "direct": u, "tunnel": u in by, "age": x.get("age"), "via": x.get("via") or "",
                     "pc_cpu": x.get("pc_cpu"), "sim_cpu": x.get("sim_cpu")})
    for n in TUNS:
        if tunnel_active(n) and not ent[n]:
            ti = _tun_ident(n)
            rows.append({"ip": "127.0.0.1", "port": 18765, "line": n, "name": ti.get("name") or "Simulator", "host": tunnel_name(n),
                         "version": ti.get("version") or "", "direct": "", "tunnel": True})
    is_cur = lambda r: cur == r["direct"] or (cur == SIM_TUN_URL and r["tunnel"] and r["line"] == ln)
    if chosen and cur == SIM_TUN_URL and not any(is_cur(r) for r in rows):        # die benutzte Linie ist weg: derselbe, falls er sich direkt meldet
        h_ = [r for r in rows if not r["line"] and r["direct"] and CFG.get("sim_used_host") and r["host"] == CFG.get("sim_used_host")]
        if len(h_) == 1:
            h_[0].update(line=ln, tunnel=True)
    if chosen and not any(is_cur(r) for r in rows):
        ip, port = _url_hp(cur); i_ = SIM.get("info") or {}; t_ = sim_title()
        rows.append({"ip": ip, "port": port, "name": (i_.get("name") if run_ok and isinstance(i_, dict) else "") or "Simulator", "host": t_["host"],
                     "line": t_["line"], "version": "", "direct": "" if cur == SIM_TUN_URL else cur, "tunnel": cur == SIM_TUN_URL, "addr": True})
    for r in rows:
        r["cur"] = is_cur(r)
        r["way"] = ("tunnel" if cur == SIM_TUN_URL else "direct") if r["cur"] else ""
        r["pick"] = r["cur"] and hand
        q_ = SIMREACH.get(r["direct"]) if r["direct"] else None
        r["state"] = ("run" if r["cur"] and run_ok else "off" if r["cur"] and CFG.get("sim_on") else
                      "ok" if r["direct"] and sim_direct_ok(r["direct"]) else
                      "tunnel" if r["tunnel"] and tunnel_active(r["line"]) else
                      "check" if r["direct"] and not r["cur"] and (not q_ or now - q_["t"] > SIM_REACH_OK) else "off")
    order = {"run": 0, "ok": 1, "tunnel": 1, "check": 3, "off": 4}
    return sorted(rows, key=lambda r: (not r["cur"], order[r["state"]], r["line"] or 9, str(r["host"] or r["name"]).lower(), r["ip"], r["port"]))


def sim_pick_info(rows=True):
    """für die Seite (sim_status «pick») und das Fenster (ohne rows); rows = die Zeilen des Pop-ups «Simulator wählen» (5.18.0)"""
    a_ = sim_pick_active()
    d = {"url": _sim_url_norm(CFG.get("sim_pick_url")) if a_ else "", "tunnel": SIM_TUN_URL,
         "tunnel_active": bool(tunnel_active()), "peer": TUNS[tunnel_line()]["peer"], "line": tunnel_line(), "title": sim_title(),
         "can_release": bool(_sim_url_norm(CFG.get("sim_url"))) and bool(sim_release_targets())}
    if rows:
        sim_reach_kick()
        d["rows"] = sim_pick_rows()
    return d


# ---- Fenster (Tk), Abschnitt Simulator: beide Linien (Name, Zustand, Code) und die gefundenen Simulatoren mit «Verwenden» / «Freigeben» ----
def simwahl_tk_lines():
    """die Zeilen für das Fenster: [(Text, Zeile oder None, benutzt?)] – auch für den Test ohne Fenster"""
    out = []; codes = {x["line"]: x for x in sim_lines(bool(CFG.get("tunnel_on")))}; seen = set()
    ST = {"run": "sp-used", "ok": "sl-ready", "tunnel": "sl-ready", "check": "sp-check", "off": "sp-off"}
    for r in sim_pick_rows():
        n = r["line"]; seen.add(n)
        st = tr("sl-chosen") if r["cur"] and not CFG.get("sim_on") else ("⚠ " if r["cur"] and r["state"] == "off" else "") + tr(ST[r["state"]])
        sub = [r["name"]] if r["host"] else []
        if n and codes[n]["code"]:
            sub.append(tr("Code") + " " + codes[n]["code"])
        out.append((("✓ " if r["cur"] else "") + sim_title_text(None, {"host": r["host"] or r["name"], "line": n}) + " – " + st
                    + ("\n" + " · ".join(sub) if sub else ""), r, r["cur"]))
    for n, x in codes.items():
        if n not in seen and x["code"]:
            out.append((tr("sl-line") + f" {n} – " + tr("sl-none") + "\n" + tr("Code") + " " + x["code"], None, False))
    return out


def simwahl_tk_build(app, parent):
    box = ttk.Frame(parent)
    box.pack(fill="x", pady=(8, 0))
    SIG = {"s": None}

    def use(x):
        def go():
            sim_pick_use(x["ip"], x["port"], "window", x["line"]); save_settings()     # 5.18.0: der Weg nach sim_pick_way (direkt / Tunnel)
            log_event("sys", f"Simulator set to {sim_title_text()} (window)")
            _sim_reopen()
        threading.Thread(target=go, daemon=True).start(); SIG["s"] = None

    def release():
        def go():
            ok_, err_ = sim_release("window")
            if not ok_:
                app.root.after(0, lambda: messagebox.showinfo("MoveEye", tr_err(err_), parent=app.root))
        threading.Thread(target=go, daemon=True).start(); SIG["s"] = None

    def paint():
        try:
            if not box.winfo_exists():
                return
            sim_reach_kick(); R = simwahl_tk_lines(); can = sim_pick_info(False)["can_release"]
            sig = json.dumps([[t_, c_] for t_, _r, c_ in R] + [can])
            if sig != SIG["s"]:
                SIG["s"] = sig
                for c in box.winfo_children():
                    c.destroy()
                if R:
                    ttk.Label(box, text="🖥 " + tr("sp-title"), style="Mut.TLabel").pack(anchor="w")
                for t_, x, c_ in R:
                    row = ttk.Frame(box); row.pack(fill="x", pady=(2, 0))
                    ttk.Label(row, text=t_, style="Mut.TLabel", wraplength=230, justify="left").pack(side="left", anchor="w")
                    if x is None:
                        continue
                    if not c_:
                        ttk.Button(row, text=tr("Use"), command=lambda x=x: use(x)).pack(side="right")
                    else:
                        ttk.Button(row, text=tr("Release"), command=release, state="normal" if can else "disabled").pack(side="right")
            app.root.after(3000, paint)
        except Exception:
            pass
    paint()


_HX_SIMWAHL = {
    'chosen by hand': ('von Hand gewählt', 'choisi à la main', 'scelto a mano', 'tschernì a maun'),
    'Release': ('Freigeben', 'Libérer', 'Rilascia', 'Liberar'),
    'through the tunnel': ('über den Tunnel', 'par le tunnel', 'tramite il tunnel', 'tras il tunnel'),
    'no other simulator found': ('kein anderer Simulator gefunden', 'aucun autre simulateur trouvé', 'nessun altro simulatore trovato',
                                 'nagin auter simulatur chattà'),
    'release-note': ('Freigeben: MoveEye nimmt sofort den anderen Simulator, der Tunnel bleibt offen.',
                     'Libérer : MoveEye prend tout de suite l’autre simulateur, le tunnel reste ouvert.',
                     'Rilascia: MoveEye prende subito l’altro simulatore, il tunnel resta aperto.',
                     'Liberar: MoveEye piglia immediatamain l’auter simulatur, il tunnel resta avert.'),
}
hx_register(_HX_SIMWAHL)
EN_SHOW.setdefault("release-note", "Release: MoveEye takes the other simulator at once, the tunnel stays open.")


# Anleitung: ein Punkt im Kapitel «Sim-Ansicht und Spielen» (639zt), alle Sprachen
_HELP_SIMWAHL = {
    "de": '<li><b>✋ Simulator von Hand gewählt (ab MoveEye 5.13.0):</b> laufen zwei Simulatoren, bleibt der mit «Verwenden» gewählte in Gebrauch, '
          'auch wenn er kurz nicht antwortet – bis du neu wählst. Fällt er aus, meldet MoveEye es nur. «Freigeben» beim benutzten: '
          'MoveEye nimmt sofort den anderen, der Tunnel bleibt offen.</li>',
    "en": '<li><b>✋ Simulator chosen by hand (from MoveEye 5.13.0):</b> with two simulators running, the one chosen with «Use» stays in use, '
          'also when it does not answer for a moment – until you choose again. When it is gone, MoveEye only tells you. «Release» on the one in '
          'use: MoveEye takes the other one at once, the tunnel stays open.</li>',
    "fr": '<li><b>✋ Simulateur choisi à la main (dès MoveEye 5.13.0) :</b> avec deux simulateurs, celui choisi avec « Utiliser » reste utilisé, '
          'même s’il ne répond pas un moment – jusqu’à un nouveau choix. S’il disparaît, MoveEye le signale seulement. « Libérer » sur '
          'celui utilisé : MoveEye prend tout de suite l’autre, le tunnel reste ouvert.</li>',
    "it": '<li><b>✋ Simulatore scelto a mano (da MoveEye 5.13.0):</b> con due simulatori, quello scelto con «Usa» resta in uso, anche se per un '
          'momento non risponde – finché ne scegli un altro. Se sparisce, MoveEye lo segnala soltanto. «Rilascia» su quello in '
          'uso: MoveEye prende subito l’altro, il tunnel resta aperto.</li>',
    "rm": '<li><b>✋ Simulatur tschernì a maun (a partir da MoveEye 5.13.0):</b> cun dus simulaturs resta quel tschernì cun «Duvrar» en diever, '
          'er sch’el na respunda betg per in mument – fin che ti tschernas da nov. Sch’el croda ora, annunzia MoveEye mo quai. «Liberar» sin quel '
          'en diever: MoveEye piglia immediatamain l’auter, il tunnel resta avert.</li>',
}


def _help_simwahl(doc, lang):
    i = doc.find('<section id="simview"')
    if i < 0 or "✋ Simulat" in doc[i:i + 9000]:
        return doc
    j = doc.find("</ul></section>", i)
    return doc[:j] + _HELP_SIMWAHL[lang] + doc[j:] if j > 0 else doc


_hp_en_simwahl = HELP_PAGE.find('<div lang="en">')
if _hp_en_simwahl > 0:
    HELP_PAGE = _help_simwahl(HELP_PAGE[:_hp_en_simwahl], "de") + _help_simwahl(HELP_PAGE[_hp_en_simwahl:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_simwahl(HELP_X[_L], _L)


# ---- 5.18.0 Pop-up «Simulator wählen» (Besitzer 21.12.2026, nur Webseite; das Pi-Fenster bleibt) ----------------------------------
# Entscheid wörtlich (20:57): «Ich hätte es lieber so, dass, wenn ich auf Verbindung drücke, dass ein Pop-up aufgeht und ich wählen kann,
# welchen der verfügbaren Simulatoren ich verbinden möchte. Ganz einfach…» – Fragebogen: «Nur Webseite (Empfohlen)», Weg «Ja, automatisch
# (Empfohlen)» (der gewählte Simulator bleibt, nur der Weg passt sich an), Codewort 21:00.
#   * Seite Sim: die Zeile «Verbindung» (639zzzg, data-ms="#c-conn"; ohne diese Zeilen: der Kopf der Karte #c-conn, wenn sie zu ist) öffnet
#     zuerst das Pop-up (MWFX.panel, sonst ein eigenes Blatt mit ×). Jede Zeile = ein Simulator (sim_pick_rows: direkt + Tunnel = eine
#     Zeile), Antippen = «Verwenden»; beim gewählten «Freigeben». Unten «Alle Verbindungs-Einstellungen ›» = die bisherige Ansicht.
#   * Live-Seite: das Feld «🧪 Simulation … Antippen = steuern» (139 paintTile) öffnet heute nicht die Verbindung – unverändert.
_HX_SIMPOP = {
    'sp-title': ('Simulator wählen', 'Choisir le simulateur', 'Scegli il simulatore', 'Tscherner il simulatur'),
    'sp-tap': ('Tippe auf einen Simulator, um ihn zu verwenden.', 'Touche un simulateur pour l’utiliser.', 'Tocca un simulatore per usarlo.',
               'Tutga in simulatur per al duvrar.'),
    'sp-used': ('in Gebrauch', 'utilisé', 'in uso', 'en diever'),
    'sp-direct': ('direkt', 'direct', 'diretto', 'direct'),
    'sp-run': ('in Gebrauch', 'utilisé', 'in uso', 'en diever'),
    'sp-ok': ('bereit', 'prêt', 'pronto', 'pront'),
    'sp-tun': ('bereit', 'prêt', 'pronto', 'pront'),
    'sp-check': ('wird geprüft …', 'vérification …', 'verifica …', 'vegn controllà …'),
    'sp-off': ('nicht erreichbar', 'injoignable', 'non raggiungibile', 'betg cuntanschibel'),
    # zwei Linien (Besitzer 22.12.2026)
    'sl-line': ('Linie', 'Ligne', 'Linea', 'Lingia'),
    'sl-none': ('nicht verbunden', 'non connecté', 'non collegato', 'betg collià'),
    'sl-noans': ('antwortet nicht', 'ne répond pas', 'non risponde', 'na respunda betg'),
    'sl-chosen': ('gewählt', 'choisi', 'scelto', 'tschernì'),
    'sl-enter': ('im Simulator eintragen', 'à saisir dans le simulateur', 'da inserire nel simulatore', 'endatar en il simulatur'),
    'sl-codeof': ('Code der Linie 1 oder 2', 'code de la ligne 1 ou 2', 'codice della linea 1 o 2', 'code da la lingia 1 u 2'),
    'sl-note': ('Zwei Simulatoren können gleichzeitig verbunden sein, jeder mit seinem eigenen Code. MoveEye benutzt immer nur einen.',
                'Deux simulateurs peuvent être connectés en même temps, chacun avec son propre code. MoveEye n’en utilise toujours qu’un.',
                'Due simulatori possono essere collegati insieme, ognuno con il suo codice. MoveEye ne usa sempre solo uno.',
                'Dus simulaturs pon esser colliads a medem temp, mintgin cun ses agen code. MoveEye dovra adina mo in.'),
    'sl-newcode': ('Der Simulator auf dieser Linie wird getrennt und braucht den neuen Code. Fortfahren?',
                   'Le simulateur sur cette ligne sera déconnecté et aura besoin du nouveau code. Continuer ?',
                   'Il simulatore su questa linea viene scollegato e avrà bisogno del nuovo codice. Continuare?',
                   'Il simulatur sin questa lingia vegn deconnectà e dovra il nov code. Cuntinuar?'),
    'no simulator on this line': ('kein Simulator auf dieser Linie', 'aucun simulateur sur cette ligne', 'nessun simulatore su questa linea',
                                  'nagin simulatur sin questa lingia'),
    'sp-all': ('Alle Verbindungs-Einstellungen ›', 'Tous les réglages de connexion ›', 'Tutte le impostazioni di connessione ›',
               'Tut ils parameters da la connexiun ›'),
}
_EN_SIMPOP = {'sp-title': 'Choose the simulator', 'sp-tap': 'Tap a simulator to use it.', 'sp-used': 'in use', 'sp-direct': 'direct',
              'sp-run': 'in use', 'sp-ok': 'ready', 'sp-tun': 'ready', 'sp-check': 'checking …',
              'sp-off': 'not reachable', 'sp-all': 'All connection settings ›', 'sl-line': 'Line', 'sl-none': 'not connected', 'sl-noans': 'does not answer',
              'sl-chosen': 'chosen', 'sl-enter': 'type it into the simulator', 'sl-codeof': 'code of line 1 or 2',
              'sl-note': 'Two simulators can be connected at the same time, each with its own code. MoveEye always uses only one.',
              'sl-newcode': 'The simulator on this line is disconnected and needs the new code. Continue?',
              'no simulator on this line': 'no simulator on this line'}
hx_register(_HX_SIMPOP)
for _k, _v in _EN_SIMPOP.items():
    EN_SHOW.setdefault(_k, _v)

SIMPOP_JS = r"""<style>
.sp-row{display:flex;align-items:center;gap:10px;padding:11px 12px;border:1px solid var(--line,#1f2b3a);border-radius:12px;margin-top:8px;cursor:pointer;
  background:var(--panel,#111822);-webkit-tap-highlight-color:transparent}
.sp-row.cur{border-color:var(--grn,#3fcf6b);cursor:default}.sp-row.busy{opacity:.55;pointer-events:none}
.sp-n{flex:1;min-width:0}.sp-n b{display:block;font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.sp-n .mut{font-size:12px;overflow:hidden;text-overflow:ellipsis}.sp-cur{font-size:12px;color:var(--grn,#3fcf6b);margin-top:2px}
.sp-r{flex:none;display:flex;flex-direction:column;align-items:flex-end;gap:6px}
.sp-st{font-size:12px;padding:3px 8px;border-radius:999px;border:1px solid var(--line,#1f2b3a);white-space:nowrap}
.sp-st.run{color:var(--grn,#3fcf6b);border-color:var(--grn,#3fcf6b)}.sp-st.ok{color:var(--blu,#5aa9ff)}.sp-st.tun{color:var(--yel,#e0a526)}
.sp-st.off,.sp-st.chk{color:var(--mut,#8b98a9)}.sp-r button{font-size:13px;padding:5px 10px}
.sp-foot{display:flex;flex-direction:column;gap:6px;margin-top:14px}.sp-foot .sec{width:100%}
.sp-all{background:none;border:0;color:var(--acc,#3b8cff);text-align:left;padding:8px 2px;font:inherit;font-weight:600;cursor:pointer}
#sp-own{position:fixed;inset:0;z-index:9000;background:rgba(0,0,0,.55);display:flex;align-items:flex-end;justify-content:center}
#sp-own>div{width:100%;max-width:560px;max-height:85vh;overflow:auto;background:var(--bg,#0b1016);border-radius:16px 16px 0 0;padding:12px 14px 20px}
#sp-own .sp-hd{display:flex;align-items:center;gap:8px;font-size:17px}#sp-own .sp-hd b{flex:1}
</style><script>
Object.assign(I18N.de, /*SPDE*/{});
I18N.en = I18N.en || {}; Object.assign(I18N.en, /*SPEN*/{});
(function () {                                    // 5.18.0 (639zzzzzzzzzzzzzh): Pop-up «Simulator wählen»
  const T = k => t(k), ST = {run: ["▶", "sp-run", "run"], ok: ["●", "sp-ok", "ok"], tunnel: ["●", "sp-tun", "ok"], check: ["…", "sp-check", "chk"], off: ["○", "sp-off", "off"]};
  let W = null, TM = 0, BYPASS = false;
  function shell() {
    const P = window.MWFX && MWFX.panel ? MWFX.panel({ic: "🖥", title: T("sp-title"), back: () => { stop(); }}) : null;
    if (P) return {body: P.body, close: () => { stop(); P.close(); }};
    const ov = el("div"); ov.id = "sp-own"; const card = el("div"), hd = el("div", "sp-hd"), x = el("button", "sec", "×");   // no free window: an own one, with ×
    x.type = "button"; x.title = T("Close"); hd.append(el("span", "", "🖥"), el("b", "", T("sp-title")), x); card.appendChild(hd);
    const body = el("div"); card.appendChild(body); ov.appendChild(card); document.body.appendChild(ov);
    const cl = () => { stop(); ov.remove(); }; x.onclick = cl; ov.onclick = e => { if (e.target === ov) cl(); };
    return {body, close: cl};
  }
  function stop() { clearTimeout(TM); W = null; }
  async function spLoad() {
    if (!W) return; let r = null;
    let q = null; try { [r, q] = await Promise.all(["/api/sim", "/api/tunnel"].map(u => fetch(u, {cache: "no-store"}).then(x => x.ok ? x.json() : null))); } catch (e) {}
    if (!W) return; if (r) paint(r, q && q.tunnel && q.tunnel.on ? q.tunnel.lines || [] : []); clearTimeout(TM); TM = setTimeout(spLoad, 2500);
  }
  async function use(x, row) {
    row.classList.add("busy");
    const q = await post("/api/sim", {action: "use", ip: x.ip, port: x.port, line: x.line, lang: LANG});
    if (q.ok === false) { row.classList.remove("busy"); toast(q.error || T("not possible")); return; }
    toast("✓ " + nameOf(x)); if (typeof load === "function") load(); if (window.mwTunLoad) mwTunLoad();
    const w = W; setTimeout(() => { if (w && W === w) w.close(); }, 450);
  }
  const nameOf = x => (x.host || x.name || "Simulator") + " · " + (x.line ? T("sl-line") + " " + x.line : T("sp-direct"));
  function paint(r, LN) {                         // LN = the two lines (codes only for the administrator)
    const PK = r.pick || {}, R = (PK.rows || []).map(x => { const y = Object.assign({}, x); delete y.age; delete y.pc_cpu; delete y.sim_cpu; return y; }),
      code = n => (LN.find(l => l.line === n) || {}).code || "", SC = r.scan || {},
      sig = JSON.stringify([R, LN.map(l => [l.line, l.code]), PK.can_release, !!SC.running, r.on, LANG]);
    if (W.sig === sig) return; W.sig = sig; const b = W.box; b.textContent = "";
    b.appendChild(el("div", "mut", R.length ? T("sp-tap") : T("No simulator announces itself in the network right now.")));
    R.forEach(x => {
      const row = el("div", "sp-row" + (x.cur ? " cur" : "")), n = el("div", "sp-n"), rt = el("div", "sp-r"), s = ST[x.state] || ST.off;
      const off_ = x.cur && x.state !== "run"; row.dataset.line = x.line || 0;
      n.appendChild(el("b", "", "💻 " + nameOf(x)));
      const sub = [x.name || "", x.direct ? x.ip + ":" + x.port : "", x.line && code(x.line) ? T("Code") + " " + code(x.line) : ""].filter(v => v);
      if (sub.length) n.appendChild(el("div", "mut", sub.join(" · ")));
      if (x.cur) n.appendChild(el("div", "sp-cur", "✓ " + (x.way === "tunnel" ? T("through the tunnel") : T("sp-direct")) + (x.pick ? " · ✋ " + T("chosen by hand") : "")));
      rt.appendChild(off_ ? el("span", "sp-st " + (r.on ? "tun" : "run"), r.on ? "⚠ " + T("sl-noans") : "✓ " + T("sl-chosen")) : el("span", "sp-st " + s[2], s[0] + " " + T(s[1])));
      if (x.cur) { const rb = el("button", "sec", T("Release")); rb.type = "button"; rb.disabled = !PK.can_release;
        rb.title = PK.can_release ? T("release-note") : T("no other simulator found");
        rb.onclick = async e => { e.stopPropagation(); rb.disabled = true; const q = await post("/api/sim", {action: "release", lang: LANG});
          if (q.ok === false) toast(q.error || T("not possible")); if (typeof load === "function") load(); W && (W.sig = ""); spLoad(); };
        rt.appendChild(rb); }
      else { row.setAttribute("role", "button"); row.tabIndex = 0; row.onclick = () => use(x, row); row.onkeydown = e => { if (e.key === "Enter") use(x, row); }; }
      row.append(n, rt); b.appendChild(row); });
    LN.filter(l => !R.some(x => x.line === l.line)).forEach(l => {      // a line without a simulator: its code, ready to type in
      const row = el("div", "sp-row"), n = el("div", "sp-n"); row.style.cursor = "default"; row.dataset.line = l.line;
      n.append(el("b", "", T("sl-line") + " " + l.line), el("div", "mut", l.code ? T("Code") + " " + l.code + " – " + T("sl-enter") : ""));
      row.append(n, el("span", "sp-st off", "○ " + T("sl-none"))); b.appendChild(row); });
    const f = el("div", "sp-foot"), sb = el("button", "sec", SC.running ? T("Searching") + " … " : "🔎 " + T("Search now"));
    sb.type = "button"; sb.disabled = !!SC.running; sb.onclick = async () => { sb.disabled = true; await post("/api/sim", {action: "search"}); W && (W.sig = ""); spLoad(); };
    const all = el("button", "sp-all", T("sp-all")); all.type = "button"; all.onclick = () => { const w = W; if (w) w.close(); setTimeout(openAll, 260); };
    f.append(sb, all); b.appendChild(f);
  }
  function openAll() {                            // the view of before: the row «Verbindung» (639zzzg) or the card itself
    const r = document.querySelector('#ms-list button.mi[data-ms="#c-conn"]'), c = document.getElementById("c-conn");
    if (r) { BYPASS = true; try { r.click(); } finally { BYPASS = false; } return; }
    if (c) { c.open = true; c.scrollIntoView({block: "start"}); }
  }
  function open() {
    if (W) return; const s = shell(); W = s; W.box = el("div"); W.box.id = "wahl"; s.body.appendChild(W.box); W.sig = ""; spLoad();
  }
  window.mwSimPick = {open, all: openAll};
  if (location.hash === "#wahl") setTimeout(open, 900);              // from the strip «… antwortet nicht» on the main page
  document.addEventListener("click", e => {       // capture: before the row's own onclick (639zzzg) - not a wrapper around it
    if (BYPASS || !e.target || !e.target.closest) return;
    const r = e.target.closest('#ms-list button.mi[data-ms="#c-conn"]');
    const sm = !r && e.target.closest("#c-conn > summary");
    if (!r && !(sm && !document.getElementById("ms-list") && !sm.parentNode.open)) return;
    e.preventDefault(); e.stopImmediatePropagation(); open();
  }, true);
})();
</script>"""
if "I18N.de" in WEB_PAGE and "/*mwSimName*/" not in WEB_PAGE:     # Hauptseite: der Name des benutzten Simulators (530 simName)
    WEB_PAGE = WEB_PAGE.replace("</body>", "<script>/*mwSimName*/Object.assign(I18N.de, " + json.dumps({k: _HX_SIMPOP[k][0] for k in ("sl-line", "sp-direct")}, ensure_ascii=False)
                                + ");I18N.en = I18N.en || {};Object.assign(I18N.en, " + json.dumps({k: _EN_SIMPOP[k] for k in ("sl-line", "sp-direct")}) + ");</script></body>", 1)
if "</body>" in SIM_PAGE and "mwSimPick" not in SIM_PAGE:
    SIM_PAGE = SIM_PAGE.replace("</body>", SIMPOP_JS.replace("/*SPDE*/{}", json.dumps({k: v[0] for k, v in _HX_SIMPOP.items()}, ensure_ascii=False))
                                .replace("/*SPEN*/{}", json.dumps(_EN_SIMPOP, ensure_ascii=False)) + "</body>", 1)

_HELP_SIMPOP = {
    "de": '<li><b>🖥 Simulator wählen (ab MoveEye 5.18.0):</b> Reiter Sim → «Verbindung» öffnet zuerst ein kleines Fenster mit allen gefundenen '
          'Simulatoren (Name, PC, Version, Zustand: in Gebrauch / bereit / nicht erreichbar). Antippen = verwenden, beim '
          'gewählten «Freigeben»; unten «Alle Verbindungs-Einstellungen ›». Kommt ein Simulator direkt und über den Tunnel, ist er eine Zeile. '
          'Den Weg wählt MoveEye selbst: direkt, wenn er dort antwortet, sonst über den Tunnel – der gewählte Simulator bleibt.</li>',
    "en": '<li><b>🖥 Choose the simulator (from MoveEye 5.18.0):</b> tab Sim → «Connection» first opens a small window with all simulators found '
          '(name, PC, version, state: in use / ready / not reachable). Tap = use, on the chosen one «Release»; '
          'below «All connection settings ›». A simulator that comes directly and through the tunnel is one row. MoveEye picks the way itself: '
          'directly when it answers there, else through the tunnel – the chosen simulator stays.</li>',
    "fr": '<li><b>🖥 Choisir le simulateur (dès MoveEye 5.18.0) :</b> onglet Sim → « Connexion » ouvre d’abord une petite fenêtre avec tous les '
          'simulateurs trouvés (nom, PC, version, état : utilisé / prêt / injoignable). Toucher = utiliser, sur '
          'celui choisi « Libérer » ; en bas « Tous les réglages de connexion › ». Un simulateur qui vient en direct et par le tunnel est une '
          'seule ligne. MoveEye choisit lui-même le chemin : en direct s’il y répond, sinon par le tunnel – le simulateur choisi reste.</li>',
    "it": '<li><b>🖥 Scegli il simulatore (da MoveEye 5.18.0):</b> scheda Sim → «Connessione» apre prima una piccola finestra con tutti i '
          'simulatori trovati (nome, PC, versione, stato: in uso / pronto / non raggiungibile). Tocca = usa, '
          'su quello scelto «Rilascia»; in basso «Tutte le impostazioni di connessione ›». Un simulatore che arriva diretto e tramite il tunnel '
          'è una sola riga. MoveEye sceglie da sé la via: diretta se lì risponde, altrimenti tramite il tunnel – il simulatore scelto resta.</li>',
    "rm": '<li><b>🖥 Tscherner il simulatur (a partir da MoveEye 5.18.0):</b> register Sim → «Connexiun» avra l’emprim ina pitschna fanestra cun '
          'tut ils simulaturs chattads (num, PC, versiun, stadi: en diever / pront / betg cuntanschibel). Tutgar = '
          'duvrar, sin quel tschernì «Liberar»; giudim «Tut ils parameters da la connexiun ›». In simulatur che vegn direct e tras il tunnel è '
          'ina suletta lingia. MoveEye tscherna sez la via: direct, sch’el respunda là, uschiglio tras il tunnel – il simulatur tschernì resta.</li>',
}


_HELP_LINIEN = {
    "de": '<li><b>🔀 Zwei Simulatoren, zwei Linien (ab MoveEye 5.22.0):</b> am Tunnel haben zwei Simulatoren Platz. Jede Linie hat einen eigenen Code '
          '(Reiter Sim → «Verbindung»); trage in jedem Simulator einen anderen ein. Beide sind dann verbunden, MoveEye benutzt aber immer nur einen – '
          'antippen wechselt. Oben auf der Hauptseite steht, welcher es ist, z. B. «LAPTOP · Linie 1» (⚠ = kein Bild). Fällt er aus, meldet MoveEye '
          'es und bleibt bei ihm; von selbst wechselt es nie.</li>',
    "en": '<li><b>🔀 Two simulators, two lines (from MoveEye 5.22.0):</b> the tunnel has room for two simulators. Every line has its own code (tab Sim → '
          '«Connection»); enter a different one in each simulator. Both are connected then, but MoveEye always uses only one – tap to change. The top of '
          'the main page shows which one, e.g. «LAPTOP · Line 1» (⚠ = no picture). When it is gone, MoveEye tells you and stays with it; it never '
          'changes by itself.</li>',
    "fr": '<li><b>🔀 Deux simulateurs, deux lignes (dès MoveEye 5.22.0) :</b> le tunnel accepte deux simulateurs. Chaque ligne a son propre code (onglet '
          'Sim → « Connexion ») ; saisis-en un différent dans chaque simulateur. Les deux sont alors connectés, mais MoveEye n’en utilise toujours '
          'qu’un – touche pour changer. En haut de la page principale : lequel, p. ex. « LAPTOP · Ligne 1 » (⚠ = pas d’image). S’il disparaît, MoveEye '
          'le signale et le garde ; il ne change jamais de lui-même.</li>',
    "it": '<li><b>🔀 Due simulatori, due linee (da MoveEye 5.22.0):</b> il tunnel accetta due simulatori. Ogni linea ha il suo codice (scheda Sim → '
          '«Connessione»); inseriscine uno diverso in ogni simulatore. Entrambi sono collegati, ma MoveEye ne usa sempre solo uno – tocca per cambiare. '
          'In alto nella pagina principale c’è quale, p. es. «LAPTOP · Linea 1» (⚠ = nessuna immagine). Se sparisce, MoveEye lo segnala e resta su '
          'quello; non cambia mai da solo.</li>',
    "rm": '<li><b>🔀 Dus simulaturs, duas lingias (a partir da MoveEye 5.22.0):</b> il tunnel ha plaz per dus simulaturs. Mintga lingia ha ses agen code '
          '(register Sim → «Connexiun»); endatescha en mintga simulatur in auter. Omadus èn lura colliads, ma MoveEye dovra adina mo in – tutgar mida. '
          'Sisum sin la pagina principala stat tgenin, p.ex. «LAPTOP · Lingia 1» (⚠ = nagin maletg). Sch’el croda ora, annunzia MoveEye quai e resta tar '
          'el; da sez na mida el mai.</li>',
}


def _help_simpop(doc, lang):
    i = doc.find('<section id="simview"')
    if i < 0 or _HELP_SIMPOP[lang][:40] in doc:
        return doc
    j = doc.find("</ul></section>", i)
    return doc[:j] + _HELP_SIMPOP[lang] + _HELP_LINIEN[lang] + doc[j:] if j > 0 else doc


_hp_en_simpop = HELP_PAGE.find('<div lang="en">')
if _hp_en_simpop > 0:
    HELP_PAGE = _help_simpop(HELP_PAGE[:_hp_en_simpop], "de") + _help_simpop(HELP_PAGE[_hp_en_simpop:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_simpop(HELP_X[_L], _L)


# ---- 5.19.0 (Besitzer 22.12.2026, Codewort 00:42): zweites Simulator-Fenster deutlich melden ----------------------------------------------
# Kopf-Problem 21.12.2026: Am Laptop liefen zwei Simulator-Fenster. Über den Tunnel gilt nur das zuletzt gestartete (180 _tun_instance_ok);
# im anderen bewegt sich der Kopf nicht, und MoveEye schrieb es nur ins Protokoll. Jetzt: Streifen unten auf der Hauptseite und der Seite
# Sim (alle 20 s /api/tunnel, nur bei sichtbarer Seite), mit × (10 Min. Ruhe). Der Simulator erfährt den Grund über «NO OLD».
_HX_SIMDUP = {
    "sim-dupe": ("Zwei Simulatoren wollen sich gleichzeitig verbinden. MoveEye steuert nur den zuletzt gestarteten – schliesse den anderen.",
                 "Deux simulateurs veulent se connecter en même temps. MoveEye ne commande que le dernier démarré – ferme l’autre.",
                 "Due simulatori vogliono collegarsi insieme. MoveEye comanda solo l’ultimo avviato – chiudi l’altro.",
                 "Dus simulaturs vulan sa colliar a medem temp. MoveEye maina mo quel ch’è vegnì avià il davos – serra l’auter."),
}
_HX_SIMDUP.update({
    "sim-busy": ("Zwei Computer benutzen denselben Code. MoveEye bleibt beim ersten – gib dem anderen den Code der anderen Linie.",
                 "Deux ordinateurs utilisent le même code. MoveEye garde le premier – donne à l’autre le code de l’autre ligne.",
                 "Due computer usano lo stesso codice. MoveEye resta sul primo – dai all’altro il codice dell’altra linea.",
                 "Dus computers dovran il medem code. MoveEye resta tar l’emprim – dà a l’auter il code da l’autra lingia."),
    "sim-gone": ("antwortet nicht. MoveEye bleibt bei diesem Simulator.", "ne répond pas. MoveEye garde ce simulateur.",
                 "non risponde. MoveEye resta su questo simulatore.", "na respunda betg. MoveEye resta tar quest simulatur."),
    "sim-ready": ("Bereit:", "Prêt :", "Pronto:", "Pront:"),
})
_EN_SIMDUP = {"sim-dupe": "Two simulators want to connect at the same time. MoveEye steers only the one started last – close the other one.",
              "sim-busy": "Two computers use the same code. MoveEye stays with the first one – give the other one the code of the other line.",
              "sim-gone": "does not answer. MoveEye stays with this simulator.", "sim-ready": "Ready:"}
hx_register(_HX_SIMDUP)
for _k, _v in _EN_SIMDUP.items():
    EN_SHOW.setdefault(_k, _v)
SIMDUP_JS = r"""<style>#mw-dupe{position:fixed;left:12px;right:12px;bottom:calc(84px + env(safe-area-inset-bottom));z-index:8500;max-width:640px;margin:0 auto;display:flex;
gap:10px;align-items:flex-start;padding:12px 14px;border-radius:12px;background:#4a2f05;color:#ffe2ad;border:1px solid #e0a526;font-size:14px;line-height:1.4}
#mw-dupe span{flex:1;min-width:0}#mw-dupe button{flex:none;width:32px;height:32px;border-radius:50%;border:0;background:#7a5312;color:#fff;font-size:18px;line-height:1;padding:0;cursor:pointer}</style>
<script>/*mwSimDupe*/(function(){const quiet={},TX=/*SDTX*/{};
  async function look(){ if(document.hidden)return; let T=null;
    try{const r=await fetch("/api/tunnel",{cache:"no-store"});if(r.ok)T=(await r.json()).tunnel;}catch(e){}
    const old=document.getElementById("mw-dupe"),L=(typeof LANG==="string"&&LANG)||document.documentElement.lang||"de",X=TX[L]||TX.de,
      nm=o=>(o.host||"Simulator")+" \u00b7 "+(o.line?X.line+" "+o.line:X.direct);let k="",m="";
    if(T&&T.gone){k="gone";const g=T.gone,o=g.ready||[];m=nm(g)+" "+X.gone+(o.length?" "+X.ready+" "+o.map(nm).join(", ")+".":"");}
    else if(T&&T.dupe){k="dupe";m=(T.dupe_kind==="busy"?X.busy:X.dupe)+(T.dupe_peer?" ("+(T.dupe_kind==="busy"?X.line+" "+T.dupe_line+", ":"")+T.dupe_peer+")":"");}
    if(!k||Date.now()<(quiet[k]||0)){if(old)old.remove();return;} m="\u26a0 "+m;if(old){if(old.dataset.m===m)return;old.remove();}
    const b=document.createElement("div"),s=document.createElement("span"),x=document.createElement("button");
    b.id="mw-dupe";b.dataset.m=m;b.setAttribute("role","alert");s.textContent=m;
    if(k==="gone"&&(T.gone.ready||[]).length){const a=document.createElement("a");a.href="/sim#wahl";a.textContent=" "+X.pick+" \u203a";a.style.cssText="color:#fff;font-weight:600;white-space:nowrap";
      a.onclick=e=>{if(window.mwSimPick){e.preventDefault();b.remove();mwSimPick.open();}};s.appendChild(a);}
    x.type="button";x.textContent="\u00d7";x.title="\u00d7";x.onclick=()=>{quiet[k]=Date.now()+600000;b.remove();};b.append(s,x);document.body.appendChild(b);}
  window.mwSimDupe=look;setTimeout(look,4000);setInterval(look,20000);})();</script>
"""
_simdup_html = SIMDUP_JS.replace("/*SDTX*/{}", json.dumps({
    L_: {k: tr(q, L_) for k, q in (("dupe", "sim-dupe"), ("busy", "sim-busy"), ("gone", "sim-gone"), ("ready", "sim-ready"), ("line", "sl-line"),
                                   ("direct", "sp-direct"), ("pick", "sp-title"))} for L_ in ("de", "fr", "it", "rm", "en")}, ensure_ascii=False))
if "</body>" in SIM_PAGE and "/*mwSimDupe*/" not in SIM_PAGE:
    SIM_PAGE = SIM_PAGE.replace("</body>", _simdup_html + "</body>", 1)
if "</body>" in WEB_PAGE and "/*mwSimDupe*/" not in WEB_PAGE:
    WEB_PAGE = WEB_PAGE.replace("</body>", _simdup_html + "</body>", 1)


def simwahl_selftest():
    for k in _HX_SIMWAHL:
        assert all(_HX_SIMWAHL[k]), "translation " + k
    assert "action: \"release\"" in SIM_PAGE and "chosen by hand" in SIM_PAGE, "page Simulator: «Freigeben» / «von Hand gewählt»"
    for L_ in ("de", "fr", "it", "rm", "en"):
        assert tr("si-title", L_) != "si-title" and tr("release-note", L_) != "release-note", "si-title / release-note " + L_
    assert HELP_PAGE.count("✋ Simulat") == 2 and all("✋ Simulat" in HELP_X.get(L_, "✋ Simulat") for L_ in ("fr", "it", "rm")), "manual (5 languages)"
    for k in _HX_SIMPOP:                                   # 5.18.0: Pop-up «Simulator wählen»
        assert all(_HX_SIMPOP[k]) and _EN_SIMPOP.get(k), "translation " + k
        for L_ in ("de", "fr", "it", "rm", "en"):
            assert tr(k, L_) != k or (L_ == "en" and _EN_SIMPOP[k] == k), "sp text " + k + " " + L_
    assert SIM_PAGE.count("window.mwSimPick = {") == 1 and '"sp-title": "Simulator wählen"' in SIM_PAGE and "Choose the simulator" in SIM_PAGE, "page Simulator: pop-up"
    assert HELP_PAGE.count("🖥 Simulator wählen") == 1 and HELP_PAGE.count("🖥 Choose the simulator") == 1, "manual pop-up de / en"
    assert all(_HELP_SIMPOP[L_][:40] in HELP_X.get(L_, _HELP_SIMPOP[L_]) for L_ in ("fr", "it", "rm")), "manual pop-up fr / it / rm"
    assert SIM_PAGE.count("/*mwSimDupe*/") == 1 and WEB_PAGE.count("/*mwSimDupe*/") == 1 and "Zwei Simulatoren" in WEB_PAGE, "second simulator window: warning on both pages"
    assert tunnel_code(1) != tunnel_code(2) and len(tunnel_code(1)) == len(tunnel_code(2)) == 6, "two lines, two codes"
    for L_ in ("de", "fr", "it", "rm", "en"):
        assert _HELP_LINIEN[L_][:30] in (HELP_PAGE if L_ in ("de", "en") else HELP_X.get(L_, _HELP_LINIEN[L_])), "manual: two lines " + L_
        assert sim_title_text(L_, {"host": "PC", "line": 2}) == "PC · " + tr("sl-line", L_) + " 2", "name + line " + L_
    _tl = simwahl_tk_lines()                               # die Zeilen des Pi-Fensters: jede unbenutzte Linie mit Code
    assert not CFG.get("tunnel_on") or sum(tunnel_code(n) in x[0] for n in TUNS for x in _tl) == 2, _tl
    _dk = TUN.get("dupe")
    try:
        TUN["dupe"] = {"t": time.time(), "peer": "10.0.0.9"}
        _ds = tunnel_hide_codes(tunnel_state())
        assert _ds["code"] == "" and all(x["code"] == "" for x in _ds["lines"]) and len(_ds["lines"]) == 2, "codes only for the administrator"
        assert _ds["dupe"] and _ds["dupe_peer"] == "10.0.0.9", _ds
        TUN["dupe"] = {"t": time.time() - 60, "peer": "10.0.0.9"}
        assert not tunnel_state()["dupe"], "old: no warning"
    finally:
        if _dk is None:
            TUN.pop("dupe", None)
        else:
            TUN["dupe"] = _dk
    return "Simulator chosen by hand, release, pop-up «Choose the simulator», way by itself, translations, manual"


SELFTEST_EXTRA.append(("Simulator chosen by hand / release (639zzzzzzzzzzzzzh)", simwahl_selftest))
