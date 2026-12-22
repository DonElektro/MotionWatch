#@ MoveEye – Teil 639zzzzzzzzzzzzzh: Simulator «von Hand gewählt» bleibt gewählt, «Freigeben» (Besitzer 20.12.2026); Pop-up «Simulator wählen»,
#@   eine Zeile je Simulator (direkt + Tunnel), Weg automatisch (Besitzer 21.12.2026, 5.18.0); Warnung «zwei Simulatoren» (5.19.0).
#@   Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: simulator, web, fenster
#@ Einstieg: sim_pick_use() / sim_pick_way() (550 «use», Fenster, Freigeben), sim_pick_set(), sim_pick_active() (180 _tun_reclaim /
#@   Tunnel-Aufbau, 300 sim_auto_adopt, 180 helper_tick), sim_pick_route() (180 helper_tick, alle 10 s), sim_release() (550 «release»),
#@   sim_pick_info() / sim_pick_rows() (340 sim_status «pick»), simwahl_tk_build() (570 Abschnitt Simulator), SIMPOP_JS (Seite Sim, Pop-up), sim_reach_kick() (Faden «simreach»
#@   bei Bedarf: /info der gefundenen Simulatoren, höchstens alle 12 s)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/sim_wahl_test.py, simwahl_selftest
#@ Entscheide: Wahl bleibt «Bis ich neu wähle oder er ~3 Min. ganz weg ist», «Freigeben = MoveEye nimmt sofort den anderen»,
#@   Tunnel bleibt offen (Besitzer 20.12.2026, Codewort); Pop-up «Simulator wählen», nur Webseite, Weg automatisch (Besitzer 21.12.2026,
#@   Codewort 21:00) – siehe unten wörtlich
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
#   * Die Wahl gilt nur, solange sim_url noch genau diese Adresse ist (setzt jemand anderes die Adresse – Adressfeld, Simulator intern –
#     ist sie von selbst vorbei). Sie endet, wenn der gewählte Simulator ~3 Min. (SIM_PICK_GONE) ununterbrochen weder antwortet noch
#     sich in der Suche meldet (Tunnel: der Tunnel ist nicht aktiv) – dann wieder das alte Verhalten, mit Log-Eintrag.
#   * «Freigeben» (nur auf der Karte des Tunnel-Simulators, der in Gebrauch ist): sofort der andere gefundene Simulator (zuletzt von
#     Hand gewählter direkter, sonst der mit der neuesten Meldung); gilt als Wahl von Hand; der Tunnel bleibt offen. Keiner da: grau.
# ----------------------------------------------------------------------------
SIM_TUN_URL = "http://127.0.0.1:18765"           # die lokale Tür des Tunnels (180 TUN_LOCAL)
SIM_PICK_GONE = 180.0                            # s: so lange ganz weg -> die Wahl von Hand ist vorbei
SIMPICK = {"seen": START}                        # zuletzt gesehen (Antwort / Meldung); nach einem Neustart: ab dem Start gezählt
CFG.setdefault("sim_pick_url", "")
CFG.setdefault("sim_pick_t", 0.0)
CFG.setdefault("sim_pick_direct", "")            # die zuletzt von Hand gewählte direkte Adresse (für «Freigeben»)
CFG.setdefault("sim_pick_home", "")              # 5.18.0: die direkte Adresse des gewählten Simulators (auch wenn er über den Tunnel kommt)
SIMROUTE = {"fail": 0.0, "okn": 0}               # 5.18.0: Weg automatisch (sim_pick_route)
SIMREACH = {}                                    # 5.18.0: direkte Adresse -> {"t", "ok"}: antwortet sie auf /info? (sim_reach_kick)
TUNID = {"t": 0.0}                               # 5.18.0: was der Simulator am Tunnel über sich sagt (/info: name, host, version)


def _sim_url_norm(u):
    return str(u or "").strip().rstrip("/")


def sim_pick_set(url, who="web", home=None):
    """eine Wahl von Hand merken (url = die Adresse, die jetzt in sim_url steht; home = die direkte Adresse desselben Simulators,
    auch wenn er gerade über den Tunnel kommt – 5.18.0: der Weg passt sich an, die Wahl bleibt)"""
    u = _sim_url_norm(url)
    CFG["sim_pick_url"] = u; CFG["sim_pick_t"] = time.time(); SIMPICK["seen"] = time.time()
    CFG["sim_pick_home"] = _sim_url_norm(home if home is not None else ("" if u == SIM_TUN_URL else u))
    SIMROUTE.update(fail=0.0, okn=0)
    if u and u != SIM_TUN_URL:
        CFG["sim_pick_direct"] = u
    log_event("sys", f"Simulator chosen by hand: {u} ({who}) - it stays until a new choice or it is gone for 3 minutes")


def _sim_pick_seen(u):
    """der gewählte Simulator ist gerade da: er antwortet, meldet sich in der Suche (oder der Tunnel ist aktiv)"""
    now = time.time()
    if SIM.get("ok") and now - float(SIM.get("t") or 0) < 5 and _sim_url_norm(sim_base()) == u:
        return True
    h_ = _sim_pick_home()
    if h_ and h_ != u and tunnel_active() and _tun_match_url(h_):
        return True                                  # 5.18.0: derselbe Simulator ist über den anderen Weg da
    if u == SIM_TUN_URL:
        return bool(tunnel_active()) or (bool(h_) and _sim_found_recent(h_))
    return _sim_found_recent(u)


def _sim_found_recent(u):
    now = time.time()
    try:
        p_ = urllib.parse.urlsplit(u)
        e_ = SIMFOUND.get(f"{'127.0.0.1' if str(p_.hostname).startswith('127.') else p_.hostname}:{p_.port or 8765}") or {}
        return bool(e_) and now - float(e_.get("t") or 0) < 15
    except ValueError:
        return False


def sim_pick_active():
    """True, solange die Wahl von Hand gilt (dann schaltet nichts automatisch um)"""
    u = _sim_url_norm(CFG.get("sim_pick_url"))
    if not u:
        return False
    if _sim_url_norm(CFG.get("sim_url")) != u:      # die Adresse wurde anders gesetzt (Adressfeld, Simulator intern …)
        CFG["sim_pick_url"] = ""; save_settings()
        return False
    now = time.time()
    if _sim_pick_seen(u):
        SIMPICK["seen"] = now; return True
    if now - max(SIMPICK["seen"], float(CFG.get("sim_pick_t") or 0)) > SIM_PICK_GONE:
        CFG["sim_pick_url"] = ""; save_settings()
        log_event("sys", f"Simulator chosen by hand ({u}) gone for 3 minutes - automatic choice again")
        return False
    return True


def _sim_pick_home():
    """die direkte Adresse des gewählten Simulators ('' = nur über den Tunnel bekannt); eine Wahl von vor 5.18.0: die gewählte Adresse"""
    h_ = _sim_url_norm(CFG.get("sim_pick_home"))
    if h_:
        return h_
    u = _sim_url_norm(CFG.get("sim_pick_url"))
    return u if u and u != SIM_TUN_URL else ""


def _url_hp(u):
    try:
        p_ = urllib.parse.urlsplit(u); h = str(p_.hostname or "")
        return ("127.0.0.1" if h.startswith("127.") else h), int(p_.port or 8765)
    except ValueError:
        return "", 0


def _sim_u(x):
    return f"http://{x['ip']}:{x['port']}"


def _tun_ident():
    """5.18.0: Name / Rechner / Version des Simulators am Tunnel – aus der Verbindung (MoveEye nutzt ihn gerade über den Tunnel) oder aus
    der Abfrage in sim_reach_kick; höchstens 5 Min. alt und vom selben Tunnel-PC"""
    if not tunnel_active():
        return {}
    i_ = SIM.get("info") or {}
    if (_sim_url_norm(sim_base()) == SIM_TUN_URL and SIM.get("ok") and time.time() - float(SIM.get("t") or 0) < 5
            and isinstance(i_, dict) and i_.get("name")):
        TUNID.update(t=time.time(), name=str(i_.get("name") or "")[:60], host=str(i_.get("host") or "")[:40],
                     version=str(i_.get("version") or "")[:20], peer=TUN.get("peer") or "")
    return TUNID if time.time() - TUNID["t"] < 300 and TUNID.get("peer") == (TUN.get("peer") or "") else {}


def _tun_entry():
    """5.18.0: der gefundene Simulator (Suche / Meldung), der derselbe ist wie der am Tunnel: gleiche Adresse wie der Tunnel-PC, sonst
    gleicher Rechnername (meldet der Simulator selbst, /info «host»); mehrere am Tunnel-PC: gleicher Name, sonst Port 8765, sonst der neueste"""
    if not tunnel_active():
        return None
    peer = TUN.get("peer") or ""; ti = _tun_ident()
    F = [x for x in sim_found() if _sim_u(x) != SIM_TUN_URL]
    c_ = [x for x in F if peer and x["ip"] == peer]
    if not c_ and ti.get("host"):
        h_ = _host_clean(ti["host"]).lower()
        c_ = [x for x in F if h_ and _host_clean(x.get("host_told")).lower() == h_]
    if not c_:
        return None
    return sorted(c_, key=lambda x: (x.get("name") != ti.get("name"), x["port"] != 8765, -float(x.get("t") or 0)))[0]


def _tun_match_url(u):
    """die direkte Adresse u ist derselbe Simulator wie der am (aktiven) Tunnel"""
    if not tunnel_active():
        return False
    u = _sim_url_norm(u); e_ = _tun_entry()
    if e_:
        return u == _sim_u(e_)
    ip, _p = _url_hp(u)
    return bool(ip) and ip == (TUN.get("peer") or "")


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
    """5.18.0, im Hintergrund (höchstens alle 12 s): antworten die direkten Adressen der gefundenen Simulatoren auf /info? Läuft der
    Tunnel und MoveEye nutzt ihn nicht: einmal pro Minute /info über den Tunnel (wer ist dort? – für das Zusammenführen)"""
    if DEMO.get("on") or _REACH["busy"] or (not force and time.time() - _REACH["t"] < 12):
        return False
    _REACH.update(t=time.time(), busy=True)
    urls = [_sim_u(x) for x in sim_found() if _sim_u(x) != SIM_TUN_URL][:10]
    h_ = _sim_pick_home()
    if h_ and h_ not in urls:
        urls.append(h_)
    ask_tun = tunnel_active() and _sim_url_norm(sim_base()) != SIM_TUN_URL and time.time() - TUNID["t"] > 60

    def run():
        try:
            for u in urls:
                SIMREACH[u] = {"t": time.time(), "ok": _sim_info_get(u) is not None}
            if ask_tun:
                d = _sim_info_get(SIM_TUN_URL, 2.5)
                if d:
                    TUNID.update(t=time.time(), name=str(d.get("name") or "")[:60], host=str(d.get("host") or "")[:40],
                                 version=str(d.get("version") or "")[:20], peer=TUN.get("peer") or "")
            for k in [k for k, v in SIMREACH.items() if time.time() - v["t"] > 900]:
                SIMREACH.pop(k, None)
        finally:
            _REACH["busy"] = False
    threading.Thread(target=run, daemon=True, name="simreach").start()
    return True


def sim_pick_way(ip, port):
    """5.18.0 «Verwenden» (Web, Pop-up, Fenster, Freigeben): (Adresse für sim_url, direkte Adresse desselben Simulators). Kommt er auch über
    den Tunnel: direkt, wenn die direkte Adresse antwortet, sonst der Tunnel (vorher, 2.95.68: immer der Tunnel)"""
    u = _sim_url_norm(f"http://{ip}:{port}")
    if u == SIM_TUN_URL:
        e_ = _tun_entry()
        return SIM_TUN_URL, (_sim_u(e_) if e_ else "")
    if tunnel_active() and _tun_match_url(u):
        r_ = SIMREACH.get(u)
        if not r_ or time.time() - r_["t"] > SIM_REACH_OK:      # noch nicht gefragt: jetzt kurz (höchstens 1.2 s)
            SIMREACH[u] = {"t": time.time(), "ok": _sim_info_get(u) is not None}
        if not sim_direct_ok(u):
            return SIM_TUN_URL, u
    return u, u


def sim_pick_use(ip, port, who="web"):
    """einen Simulator von Hand wählen (Web «use», Fenster): der Weg nach sim_pick_way, die Wahl gemerkt"""
    u, h_ = sim_pick_way(ip, port)
    if u == SIM_TUN_URL and h_:
        TUN["prev_url"] = CFG["tunnel_prev_url"] = h_
    CFG["sim_url"] = u
    sim_pick_set(u, who, h_)
    return u


SIM_ROUTE_FAIL = 8.0                             # s: so lange antwortet die direkte Adresse nicht -> der Tunnel


def _sim_route_to(url, home, why):
    now = time.time()
    if url == SIM_TUN_URL:
        TUN["prev_url"] = CFG["tunnel_prev_url"] = home
        if now - SIMROUTE.get("direct_t", 0.0) < 120:        # eben erst direkt und schon wieder nicht: 10 Min. beim Tunnel bleiben
            SIMROUTE["block"] = now + 600
    else:
        SIMROUTE["direct_t"] = now
    CFG["sim_url"] = url; CFG["sim_pick_url"] = url; CFG["sim_pick_home"] = home
    SIMPICK["seen"] = now; SIMROUTE.update(fail=0.0, okn=0, rt=now)
    SIM.update(t=0.0, ok=False, msg="connecting …")
    save_settings()
    log_event("sys", f"Simulator chosen by hand: {why} ({url}) - the choice stays")
    _sim_reopen()
    return url


def sim_pick_route():
    """5.18.0 (Besitzer 21.12.2026, «Weg automatisch»): der von Hand gewählte Simulator bleibt gewählt (bis neu gewählt oder ~3 Min. ganz
    weg), MoveEye nimmt selbst den Weg, der funktioniert – direkt, wenn die direkte Adresse auf Befehle antwortet, sonst den Tunnel, wenn
    derselbe Simulator dort verbunden ist; zurück auf direkt, wenn sie zweimal nacheinander antwortet. Alle 10 s (180 helper_tick).
    Fehler vorher (Elektro): von Hand direkt gewählt, die Windows-Firewall blockt eingehend, der Tunnel läuft - die Kopfbefehle kamen nie an."""
    if not sim_pick_active():
        SIMROUTE.update(fail=0.0, okn=0); return ""
    h_ = _sim_pick_home()
    if not h_:
        return ""                                    # nur über den Tunnel bekannt: es gibt keinen anderen Weg
    sim_reach_kick()
    cur = _sim_url_norm(CFG.get("sim_url")); now = time.time()
    if cur == h_:
        if CFG.get("sim_on"):
            ok_ = bool(SIM.get("ok")) and now - float(SIM.get("t") or 0) < 5
        else:
            r_ = SIMREACH.get(h_)
            ok_ = not r_ or bool(r_["ok"]) or now - r_["t"] > SIM_REACH_OK
        if ok_ or not (tunnel_active() and _tun_match_url(h_)):
            SIMROUTE["fail"] = 0.0; return ""
        if not SIMROUTE["fail"]:
            SIMROUTE["fail"] = now; return ""
        if now - SIMROUTE["fail"] < SIM_ROUTE_FAIL:
            return ""
        return _sim_route_to(SIM_TUN_URL, h_, "the direct address does not answer, the same simulator is at the tunnel - through the tunnel")
    if cur == SIM_TUN_URL:
        if not tunnel_active():
            return _sim_route_to(h_, h_, "the tunnel is gone - directly")
        if now < SIMROUTE.get("block", 0.0):
            return ""
        r_ = SIMREACH.get(h_) or {}
        if r_.get("t", 0.0) > SIMROUTE.get("rt", 0.0):
            SIMROUTE["rt"] = r_["t"]; SIMROUTE["okn"] = SIMROUTE["okn"] + 1 if r_.get("ok") else 0
        if SIMROUTE["okn"] >= 2:
            return _sim_route_to(h_, h_, "the direct address answers again - directly")
    return ""


def _sim_cur_is_tun():
    cur = _sim_url_norm(sim_base())
    return cur == SIM_TUN_URL or (tunnel_active() and _tun_match_url(cur))


def sim_release_targets():
    """die anderen Simulatoren für «Freigeben»: gefunden, nicht der eigene (beim Tunnel-Simulator: nicht der Tunnel-PC selbst); der zuletzt
    von Hand gewählte zuerst, sonst die neueste Meldung. 5.18.0: auch beim Simulator, der direkt in Gebrauch ist (Pop-up); dann zählt
    auch der Tunnel-Simulator als «anderer»"""
    cur = _sim_url_norm(sim_base()); peer = TUN.get("peer") or ""; ct = _sim_cur_is_tun()
    te = _tun_entry(); tu_ = _sim_u(te) if te else ""
    out = [x for x in sim_found() if _sim_u(x) != SIM_TUN_URL and _sim_u(x) != cur
           and not (ct and ((peer and x["ip"] == peer) or _sim_u(x) == tu_))]
    if not ct and tunnel_active() and not te:
        out.append({"ip": "127.0.0.1", "port": 18765, "name": _tun_ident().get("name") or "Simulator", "t": TUN.get("last") or 0.0})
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
    was = _sim_url_norm(sim_base())
    t_ = sim_release_targets()
    if not t_:
        return False, "no other simulator found"
    u = sim_pick_use(t_[0]["ip"], t_[0]["port"], who + ", released " + ("the tunnel" if was == SIM_TUN_URL else was))
    SIM.update(t=0.0, ok=False, msg="connecting …")
    _TUN_RECLAIM["t"] = 0.0
    save_settings()
    log_event("sys", f"Simulator {was} released - {t_[0].get('name', '')} {u} taken over (the tunnel stays open)")
    _sim_reopen()
    return True, ""


def sim_pick_rows():
    """5.18.0 Pop-up «Simulator wählen»: jeder Simulator EINE Zeile (direkt und über den Tunnel zusammengeführt, _tun_entry), mit Zustand:
    run = läuft (in Gebrauch, antwortet) · ok = erreichbar (direkt) · tunnel = nur über den Tunnel · check = wird geprüft · off = nicht erreichbar"""
    now = time.time(); cur = _sim_url_norm(sim_base()); tun_on = bool(tunnel_active())
    te = _tun_entry(); tu_ = _sim_u(te) if te else ""; ti = _tun_ident()
    pu = _sim_url_norm(CFG.get("sim_pick_url")) if sim_pick_active() else ""
    run_ok = bool(CFG.get("sim_on")) and bool(SIM.get("ok")) and now - float(SIM.get("t") or 0) < 5
    rows = []
    for x in sim_found():
        u = _sim_u(x)
        if u == SIM_TUN_URL:
            continue
        rows.append({"ip": x["ip"], "port": x["port"], "name": x.get("name") or "Simulator", "host": x.get("host") or "",
                     "version": x.get("version") or "", "direct": u, "tunnel": tun_on and u == tu_})
    if tun_on and not te:
        rows.append({"ip": "127.0.0.1", "port": 18765, "name": ti.get("name") or "Simulator", "host": _host_clean(ti.get("host")) or TUN.get("peer") or "",
                     "version": ti.get("version") or "", "direct": "", "tunnel": True})
    if _sim_url_norm(CFG.get("sim_url")) and not any(r["direct"] == cur or (cur == SIM_TUN_URL and r["tunnel"]) for r in rows):
        ip, port = _url_hp(cur); i_ = SIM.get("info") or {}
        rows.append({"ip": ip, "port": port, "name": (i_.get("name") if run_ok and isinstance(i_, dict) else "") or "Simulator", "host": "",
                     "version": "", "direct": "" if cur == SIM_TUN_URL else cur, "tunnel": cur == SIM_TUN_URL, "addr": True})
    for r in rows:
        r["cur"] = bool(cur) and (cur == r["direct"] or (cur == SIM_TUN_URL and r["tunnel"]))
        r["way"] = ("tunnel" if cur == SIM_TUN_URL else "direct") if r["cur"] else ""
        r["pick"] = r["cur"] and bool(pu)
        q_ = SIMREACH.get(r["direct"]) if r["direct"] else None
        r["state"] = ("run" if r["cur"] and run_ok else "ok" if r["direct"] and sim_direct_ok(r["direct"]) else
                      "tunnel" if r["tunnel"] and tun_on else
                      "check" if r["direct"] and not r["cur"] and (not q_ or now - q_["t"] > SIM_REACH_OK) else "off")
    order = {"run": 0, "ok": 1, "tunnel": 2, "check": 3, "off": 4}
    return sorted(rows, key=lambda r: (not r["cur"], order[r["state"]], str(r["name"]).lower(), r["ip"], r["port"]))


def sim_pick_info(rows=True):
    """für die Seite (sim_status «pick») und das Fenster (ohne rows); rows = die Zeilen des Pop-ups «Simulator wählen» (5.18.0)"""
    a_ = sim_pick_active()
    d = {"url": _sim_url_norm(CFG.get("sim_pick_url")) if a_ else "", "tunnel": SIM_TUN_URL,
         "tunnel_active": bool(tunnel_active()), "peer": TUN.get("peer") or "",
         "can_release": bool(_sim_url_norm(CFG.get("sim_url"))) and bool(sim_release_targets())}
    if rows:
        sim_reach_kick()
        d["rows"] = sim_pick_rows()
    return d


# ---- Fenster (Tk), Abschnitt Simulator: die gefundenen Simulatoren mit «Verwenden» / «Freigeben» ----
def simwahl_tk_build(app, parent):
    box = ttk.Frame(parent)
    box.pack(fill="x", pady=(8, 0))
    SIG = {"s": None}

    def use(x):
        def go():
            sim_pick_use(x["ip"], x["port"], "window"); save_settings()     # 5.18.0: der Weg nach sim_pick_way (direkt / Tunnel)
            log_event("sys", f"Simulator address set to {CFG['sim_url']} (window)")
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
            F = sim_found(); P = sim_pick_info(False); cur_ = _sim_url_norm(sim_base())
            if cur_ == SIM_TUN_URL and not any(f"http://{x['ip']}:{x['port']}" == SIM_TUN_URL for x in F):
                F = [{"ip": "127.0.0.1", "port": 18765, "name": (SIM.get("info") or {}).get("name") or "Simulator"}] + F
            sig = json.dumps([[x["ip"], x["port"], x.get("name")] for x in F] + [cur_, P["url"], P["can_release"], P["tunnel_active"]])
            if sig != SIG["s"]:
                SIG["s"] = sig
                for c in box.winfo_children():
                    c.destroy()
                if F:
                    ttk.Label(box, text="🔎 " + tr("Simulators in the network"), style="Mut.TLabel").pack(anchor="w")
                for x in F:
                    u = f"http://{x['ip']}:{x['port']}"; tun = u == SIM_TUN_URL; row = ttk.Frame(box); row.pack(fill="x", pady=(2, 0))
                    txt = (x.get("name") or "Simulator") + " · " + (tr("through the tunnel") + (f" ({P['peer']})" if P["peer"] else "") if tun else f"{x['ip']}:{x['port']}")
                    if u == cur_:
                        txt += "\n✓ " + tr("in use") + (" · ✋ " + tr("chosen by hand") if P["url"] == u else "")
                    ttk.Label(row, text=txt, style="Mut.TLabel", wraplength=230, justify="left").pack(side="left", anchor="w")
                    if u != cur_:
                        ttk.Button(row, text=tr("Use"), command=lambda x=x: use(x)).pack(side="right")
                    elif tun and P["tunnel_active"]:
                        b = ttk.Button(row, text=tr("Release"), command=release, state="normal" if P["can_release"] else "disabled")
                        b.pack(side="right")
                        if not P["can_release"]:
                            ttk.Label(box, text=tr("no other simulator found"), style="Mut.TLabel").pack(anchor="e")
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
          'auch wenn er kurz nicht antwortet – bis du neu wählst oder er etwa 3 Minuten ganz weg ist. «Freigeben» auf dem Simulator, der über '
          'den Tunnel kommt: MoveEye nimmt sofort den anderen, der Tunnel bleibt offen.</li>',
    "en": '<li><b>✋ Simulator chosen by hand (from MoveEye 5.13.0):</b> with two simulators running, the one chosen with «Use» stays in use, '
          'also when it does not answer for a moment – until you choose again or it is gone for about 3 minutes. «Release» on the simulator '
          'that comes through the tunnel: MoveEye takes the other one at once, the tunnel stays open.</li>',
    "fr": '<li><b>✋ Simulateur choisi à la main (dès MoveEye 5.13.0) :</b> avec deux simulateurs, celui choisi avec « Utiliser » reste utilisé, '
          'même s’il ne répond pas un moment – jusqu’à un nouveau choix ou s’il a disparu environ 3 minutes. « Libérer » sur le simulateur qui '
          'passe par le tunnel : MoveEye prend tout de suite l’autre, le tunnel reste ouvert.</li>',
    "it": '<li><b>✋ Simulatore scelto a mano (da MoveEye 5.13.0):</b> con due simulatori, quello scelto con «Usa» resta in uso, anche se per un '
          'momento non risponde – finché ne scegli un altro o è sparito per circa 3 minuti. «Rilascia» sul simulatore che arriva tramite il '
          'tunnel: MoveEye prende subito l’altro, il tunnel resta aperto.</li>',
    "rm": '<li><b>✋ Simulatur tschernì a maun (a partir da MoveEye 5.13.0):</b> cun dus simulaturs resta quel tschernì cun «Duvrar» en diever, '
          'er sch’el na respunda betg per in mument – fin che ti tschernas da nov u ch’el è davent var 3 minutas. «Liberar» sin il simulatur '
          'che vegn tras il tunnel: MoveEye piglia immediatamain l’auter, il tunnel resta avert.</li>',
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
    'sp-run': ('läuft', 'en marche', 'in funzione', 'en funcziun'),
    'sp-ok': ('erreichbar', 'joignable', 'raggiungibile', 'cuntanschibel'),
    'sp-tun': ('nur über Tunnel', 'seulement par le tunnel', 'solo tramite tunnel', 'mo tras il tunnel'),
    'sp-check': ('wird geprüft …', 'vérification …', 'verifica …', 'vegn controllà …'),
    'sp-off': ('nicht erreichbar', 'injoignable', 'non raggiungibile', 'betg cuntanschibel'),
    'sp-all': ('Alle Verbindungs-Einstellungen ›', 'Tous les réglages de connexion ›', 'Tutte le impostazioni di connessione ›',
               'Tut ils parameters da la connexiun ›'),
}
_EN_SIMPOP = {'sp-title': 'Choose the simulator', 'sp-tap': 'Tap a simulator to use it.', 'sp-used': 'in use', 'sp-direct': 'direct',
              'sp-run': 'running', 'sp-ok': 'reachable', 'sp-tun': 'only through the tunnel', 'sp-check': 'checking …',
              'sp-off': 'not reachable', 'sp-all': 'All connection settings ›'}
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
  const T = k => t(k), ST = {run: ["▶", "sp-run", "run"], ok: ["●", "sp-ok", "ok"], tunnel: ["🔒", "sp-tun", "tun"], check: ["…", "sp-check", "chk"], off: ["○", "sp-off", "off"]};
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
    try { r = await fetch("/api/sim").then(x => x.ok ? x.json() : null); } catch (e) {}
    if (!W) return; if (r) paint(r); clearTimeout(TM); TM = setTimeout(spLoad, 2500);
  }
  async function use(x, row) {
    row.classList.add("busy");
    const q = await post("/api/sim", {action: "use", ip: x.ip, port: x.port, lang: LANG});
    if (q.ok === false) { row.classList.remove("busy"); toast(q.error || T("not possible")); return; }
    toast("✓ " + (x.name || "Simulator")); if (typeof load === "function") load();
    const w = W; setTimeout(() => { if (w && W === w) w.close(); }, 450);
  }
  function paint(r) {
    const PK = r.pick || {}, R = PK.rows || [], SC = r.scan || {}, sig = JSON.stringify([R, PK.can_release, !!SC.running, LANG]);
    if (W.sig === sig) return; W.sig = sig; const b = W.box; b.textContent = "";
    b.appendChild(el("div", "mut", R.length ? T("sp-tap") : T("No simulator announces itself in the network right now.")));
    R.forEach(x => {
      const row = el("div", "sp-row" + (x.cur ? " cur" : "")), n = el("div", "sp-n"), rt = el("div", "sp-r"), s = ST[x.state] || ST.off;
      n.appendChild(el("b", "", x.name || "Simulator"));
      const sub = [x.host ? "💻 " + x.host : "", x.version || "", x.direct ? x.ip + ":" + x.port : "", x.tunnel ? "🔒 " + T("through the tunnel") : ""].filter(v => v);
      if (sub.length) n.appendChild(el("div", "mut", sub.join(" · ")));
      if (x.cur) n.appendChild(el("div", "sp-cur", "✓ " + T("sp-used") + " · " + (x.way === "tunnel" ? T("through the tunnel") : T("sp-direct")) + (x.pick ? " · ✋ " + T("chosen by hand") : "")));
      rt.appendChild(el("span", "sp-st " + s[2], s[0] + " " + T(s[1])));
      if (x.cur) { const rb = el("button", "sec", T("Release")); rb.type = "button"; rb.disabled = !PK.can_release;
        rb.title = PK.can_release ? T("release-note") : T("no other simulator found");
        rb.onclick = async e => { e.stopPropagation(); rb.disabled = true; const q = await post("/api/sim", {action: "release", lang: LANG});
          if (q.ok === false) toast(q.error || T("not possible")); if (typeof load === "function") load(); W && (W.sig = ""); spLoad(); };
        rt.appendChild(rb); }
      else { row.setAttribute("role", "button"); row.tabIndex = 0; row.onclick = () => use(x, row); row.onkeydown = e => { if (e.key === "Enter") use(x, row); }; }
      row.append(n, rt); b.appendChild(row); });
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
    if (W) return; const s = shell(); W = s; W.box = el("div"); s.body.appendChild(W.box); W.sig = ""; spLoad();
  }
  window.mwSimPick = {open, all: openAll};
  document.addEventListener("click", e => {       // capture: before the row's own onclick (639zzzg) - not a wrapper around it
    if (BYPASS || !e.target || !e.target.closest) return;
    const r = e.target.closest('#ms-list button.mi[data-ms="#c-conn"]');
    const sm = !r && e.target.closest("#c-conn > summary");
    if (!r && !(sm && !document.getElementById("ms-list") && !sm.parentNode.open)) return;
    e.preventDefault(); e.stopImmediatePropagation(); open();
  }, true);
})();
</script>"""
if "</body>" in SIM_PAGE and "mwSimPick" not in SIM_PAGE:
    SIM_PAGE = SIM_PAGE.replace("</body>", SIMPOP_JS.replace("/*SPDE*/{}", json.dumps({k: v[0] for k, v in _HX_SIMPOP.items()}, ensure_ascii=False))
                                .replace("/*SPEN*/{}", json.dumps(_EN_SIMPOP, ensure_ascii=False)) + "</body>", 1)

_HELP_SIMPOP = {
    "de": '<li><b>🖥 Simulator wählen (ab MoveEye 5.18.0):</b> Reiter Sim → «Verbindung» öffnet zuerst ein kleines Fenster mit allen gefundenen '
          'Simulatoren (Name, PC, Version, Zustand: läuft / erreichbar / nur über Tunnel / nicht erreichbar). Antippen = verwenden, beim '
          'gewählten «Freigeben»; unten «Alle Verbindungs-Einstellungen ›». Kommt ein Simulator direkt und über den Tunnel, ist er eine Zeile. '
          'Den Weg wählt MoveEye selbst: direkt, wenn er dort antwortet, sonst über den Tunnel – der gewählte Simulator bleibt.</li>',
    "en": '<li><b>🖥 Choose the simulator (from MoveEye 5.18.0):</b> tab Sim → «Connection» first opens a small window with all simulators found '
          '(name, PC, version, state: running / reachable / only through the tunnel / not reachable). Tap = use, on the chosen one «Release»; '
          'below «All connection settings ›». A simulator that comes directly and through the tunnel is one row. MoveEye picks the way itself: '
          'directly when it answers there, else through the tunnel – the chosen simulator stays.</li>',
    "fr": '<li><b>🖥 Choisir le simulateur (dès MoveEye 5.18.0) :</b> onglet Sim → « Connexion » ouvre d’abord une petite fenêtre avec tous les '
          'simulateurs trouvés (nom, PC, version, état : en marche / joignable / seulement par le tunnel / injoignable). Toucher = utiliser, sur '
          'celui choisi « Libérer » ; en bas « Tous les réglages de connexion › ». Un simulateur qui vient en direct et par le tunnel est une '
          'seule ligne. MoveEye choisit lui-même le chemin : en direct s’il y répond, sinon par le tunnel – le simulateur choisi reste.</li>',
    "it": '<li><b>🖥 Scegli il simulatore (da MoveEye 5.18.0):</b> scheda Sim → «Connessione» apre prima una piccola finestra con tutti i '
          'simulatori trovati (nome, PC, versione, stato: in funzione / raggiungibile / solo tramite tunnel / non raggiungibile). Tocca = usa, '
          'su quello scelto «Rilascia»; in basso «Tutte le impostazioni di connessione ›». Un simulatore che arriva diretto e tramite il tunnel '
          'è una sola riga. MoveEye sceglie da sé la via: diretta se lì risponde, altrimenti tramite il tunnel – il simulatore scelto resta.</li>',
    "rm": '<li><b>🖥 Tscherner il simulatur (a partir da MoveEye 5.18.0):</b> register Sim → «Connexiun» avra l’emprim ina pitschna fanestra cun '
          'tut ils simulaturs chattads (num, PC, versiun, stadi: en funcziun / cuntanschibel / mo tras il tunnel / betg cuntanschibel). Tutgar = '
          'duvrar, sin quel tschernì «Liberar»; giudim «Tut ils parameters da la connexiun ›». In simulatur che vegn direct e tras il tunnel è '
          'ina suletta lingia. MoveEye tscherna sez la via: direct, sch’el respunda là, uschiglio tras il tunnel – il simulatur tschernì resta.</li>',
}


def _help_simpop(doc, lang):
    i = doc.find('<section id="simview"')
    if i < 0 or _HELP_SIMPOP[lang][:40] in doc:
        return doc
    j = doc.find("</ul></section>", i)
    return doc[:j] + _HELP_SIMPOP[lang] + doc[j:] if j > 0 else doc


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
_EN_SIMDUP = {"sim-dupe": "Two simulators want to connect at the same time. MoveEye steers only the one started last – close the other one."}
hx_register(_HX_SIMDUP)
for _k, _v in _EN_SIMDUP.items():
    EN_SHOW.setdefault(_k, _v)
SIMDUP_JS = r"""<style>#mw-dupe{position:fixed;left:12px;right:12px;bottom:calc(84px + env(safe-area-inset-bottom));z-index:8500;max-width:640px;margin:0 auto;display:flex;
gap:10px;align-items:flex-start;padding:12px 14px;border-radius:12px;background:#4a2f05;color:#ffe2ad;border:1px solid #e0a526;font-size:14px;line-height:1.4}
#mw-dupe span{flex:1;min-width:0}#mw-dupe button{flex:none;width:32px;height:32px;border-radius:50%;border:0;background:#7a5312;color:#fff;font-size:18px;line-height:1;padding:0;cursor:pointer}</style>
<script>/*mwSimDupe*/(function(){let quiet=0;const TX=/*SDTX*/{};
  async function look(){ if(document.hidden)return; let T=null;
    try{const r=await fetch("/api/tunnel",{cache:"no-store"});if(r.ok)T=(await r.json()).tunnel;}catch(e){}
    const old=document.getElementById("mw-dupe"); if(!T||!T.dupe||Date.now()<quiet){if(old)old.remove();return;} if(old)return;
    const L=(typeof LANG==="string"&&LANG)||document.documentElement.lang||"de",b=document.createElement("div"),s=document.createElement("span"),x=document.createElement("button");
    b.id="mw-dupe";b.setAttribute("role","alert");s.textContent="\u26a0 "+(TX[L]||TX.de)+(T.dupe_peer?" ("+T.dupe_peer+")":"");
    x.type="button";x.textContent="\u00d7";x.title="\u00d7";x.onclick=()=>{quiet=Date.now()+600000;b.remove();};b.append(s,x);document.body.appendChild(b);}
  window.mwSimDupe=look;setTimeout(look,4000);setInterval(look,20000);})();</script>
"""
_simdup_html = SIMDUP_JS.replace("/*SDTX*/{}", json.dumps(dict(zip(("de", "fr", "it", "rm"), _HX_SIMDUP["sim-dupe"]), en=_EN_SIMDUP["sim-dupe"]), ensure_ascii=False))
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
            assert tr(k, L_) != k, "sp text " + k + " " + L_
    assert SIM_PAGE.count("mwSimPick") == 1 and '"sp-title": "Simulator wählen"' in SIM_PAGE and "Choose the simulator" in SIM_PAGE, "page Simulator: pop-up"
    assert HELP_PAGE.count("🖥 Simulator wählen") == 1 and HELP_PAGE.count("🖥 Choose the simulator") == 1, "manual pop-up de / en"
    assert all(_HELP_SIMPOP[L_][:40] in HELP_X.get(L_, _HELP_SIMPOP[L_]) for L_ in ("fr", "it", "rm")), "manual pop-up fr / it / rm"
    assert SIM_PAGE.count("/*mwSimDupe*/") == 1 and WEB_PAGE.count("/*mwSimDupe*/") == 1 and "Zwei Simulatoren" in WEB_PAGE, "second simulator window: warning on both pages"
    _dk = TUN.get("dupe")
    try:
        TUN["dupe"] = {"t": time.time(), "peer": "10.0.0.9"}
        _ds = tunnel_state()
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
