#@ MoveEye – Teil 639zzzzzzzzzzzzzh: Simulator «von Hand gewählt» bleibt gewählt, «Freigeben» des Tunnel-Simulators (Besitzer 20.12.2026).
#@   Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: simulator, web, fenster
#@ Einstieg: sim_pick_set() (550 «use», 639zzzzzzzzzzzzzh Fenster), sim_pick_active() (180 _tun_reclaim / Tunnel-Aufbau, 300 sim_auto_adopt,
#@   180 helper_tick), sim_release() (550 «release»), sim_pick_info() (340 sim_status «pick»), simwahl_tk_build() (570 Abschnitt Simulator)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/sim_wahl_test.py, simwahl_selftest
#@ Entscheide: Wahl bleibt «Bis ich neu wähle oder er ~3 Min. ganz weg ist», «Freigeben = MoveEye nimmt sofort den anderen»,
#@   Tunnel bleibt offen (Besitzer 20.12.2026, Codewort) – siehe unten wörtlich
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


def _sim_url_norm(u):
    return str(u or "").strip().rstrip("/")


def sim_pick_set(url, who="web"):
    """eine Wahl von Hand merken (url = die Adresse, die jetzt in sim_url steht)"""
    u = _sim_url_norm(url)
    CFG["sim_pick_url"] = u; CFG["sim_pick_t"] = time.time(); SIMPICK["seen"] = time.time()
    if u and u != SIM_TUN_URL:
        CFG["sim_pick_direct"] = u
    log_event("sys", f"Simulator chosen by hand: {u} ({who}) - it stays until a new choice or it is gone for 3 minutes")


def _sim_pick_seen(u):
    """der gewählte Simulator ist gerade da: er antwortet, meldet sich in der Suche (oder der Tunnel ist aktiv)"""
    now = time.time()
    if SIM.get("ok") and now - float(SIM.get("t") or 0) < 5 and _sim_url_norm(sim_base()) == u:
        return True
    if u == SIM_TUN_URL:
        return bool(tunnel_active())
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


def sim_release_targets():
    """die anderen Simulatoren für «Freigeben»: gefunden, nicht der Tunnel, nicht der Tunnel-PC selbst; der zuletzt von Hand
    gewählte zuerst, sonst die neueste Meldung"""
    peer = TUN.get("peer") or ""
    out = [x for x in sim_found() if f"http://{x['ip']}:{x['port']}" != SIM_TUN_URL and not (peer and x["ip"] == peer)]
    last = _sim_url_norm(CFG.get("sim_pick_direct"))
    return sorted(out, key=lambda x: (f"http://{x['ip']}:{x['port']}" != last, -float(x.get("t") or 0)))


def _sim_reopen():
    w = WATCH_REF.get("w")
    if CFG.get("sim_on") and w is not None and str(CFG.get("source", "")).startswith("sim:"):
        w._open_gen += 1; w._start_opener(CFG["source"])


def sim_release(who="web"):
    """«Freigeben»: der Tunnel-Simulator wird nicht mehr genutzt, MoveEye nimmt sofort den anderen; der Tunnel bleibt offen"""
    if _sim_url_norm(CFG.get("sim_url")) != SIM_TUN_URL:
        return False, "not possible"
    t_ = sim_release_targets()
    if not t_:
        return False, "no other simulator found"
    u = f"http://{t_[0]['ip']}:{t_[0]['port']}"
    CFG["sim_url"] = u; SIM.update(t=0.0, ok=False, msg="connecting …")
    _TUN_RECLAIM["t"] = 0.0
    sim_pick_set(u, who + ", released the tunnel"); save_settings()
    log_event("sys", f"Simulator of the tunnel released - {t_[0].get('name', '')} {u} taken over (the tunnel stays open)")
    _sim_reopen()
    return True, ""


def sim_pick_info():
    """für die Seite (sim_status «pick») und das Fenster"""
    a_ = sim_pick_active()
    return {"url": _sim_url_norm(CFG.get("sim_pick_url")) if a_ else "", "tunnel": SIM_TUN_URL,
            "tunnel_active": bool(tunnel_active()), "peer": TUN.get("peer") or "",
            "can_release": _sim_url_norm(CFG.get("sim_url")) == SIM_TUN_URL and bool(sim_release_targets())}


# ---- Fenster (Tk), Abschnitt Simulator: die gefundenen Simulatoren mit «Verwenden» / «Freigeben» ----
def simwahl_tk_build(app, parent):
    box = ttk.Frame(parent)
    box.pack(fill="x", pady=(8, 0))
    SIG = {"s": None}

    def use(x):
        def go():
            if tunnel_active() and x["ip"] == TUN.get("peer"):
                TUN["prev_url"] = CFG["tunnel_prev_url"] = f"http://{x['ip']}:{x['port']}"; CFG["sim_url"] = SIM_TUN_URL
            else:
                CFG["sim_url"] = f"http://{x['ip']}:{x['port']}"
            sim_pick_set(CFG["sim_url"], "window"); save_settings()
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
            F = sim_found(); P = sim_pick_info(); cur_ = _sim_url_norm(sim_base())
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


def simwahl_selftest():
    for k in _HX_SIMWAHL:
        assert all(_HX_SIMWAHL[k]), "translation " + k
    assert "action: \"release\"" in SIM_PAGE and "chosen by hand" in SIM_PAGE, "page Simulator: «Freigeben» / «von Hand gewählt»"
    for L_ in ("de", "fr", "it", "rm", "en"):
        assert tr("si-title", L_) != "si-title" and tr("release-note", L_) != "release-note", "si-title / release-note " + L_
    assert HELP_PAGE.count("✋ Simulat") == 2 and all("✋ Simulat" in HELP_X.get(L_, "✋ Simulat") for L_ in ("fr", "it", "rm")), "manual (5 languages)"
    return "Simulator chosen by hand, release, translations, manual"


SELFTEST_EXTRA.append(("Simulator chosen by hand / release (639zzzzzzzzzzzzzh)", simwahl_selftest))
