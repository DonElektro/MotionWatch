#@ MoveEye – Teil 639zzzzzzzzzzzzzzw: «Warum kein Alarm?» (Besitzer 22.12.2026) – Seite unter Schutz › Bei Alarm: oben «Jetzt» (käme jetzt eine Nachricht? alle Hindernisse mit Sprung zur Einstellung), darunter «Zuletzt» (die letzten erkannten Personen / Wärme- und Geräusch-Anlässe mit «Nachricht gesendet» oder dem Grund). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: push, web, fenster, programm
#@ Einstieg: _wr_note() (ALARM_NOTE_HOOKS, 410), wr_now(), wr_last(), wr_state(), _639zzzzzzzzzzzzzzw_routes() (ROUTE_HOOKS: /protect/warum, /api/warum),
#@   _ra_639zzzzzzzzzzzzzzw() (ROLE_HOOKS: wie das Protokoll), _pf_wr() (PAGE_FILTERS), warum_tk_open() (Knopf im Pi-Fenster, 570)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/warum_test.py, warum_selftest
#@ Entscheide: «Warum kein Alarm?»: eine Seite unter Schutz zeigt auf Deutsch den Grund, wenn trotz Person keine Nachricht kam (Besitzer 22.12.2026)
# ----------------------------------------------------------------------------
# Dieser Teil BEOBACHTET nur: er ändert keinen Alarm-Entscheid und umhüllt keine Funktion der Alarm-Kette.
#   * Die Kamera-Schleife (410 handle_recording) meldet nach jedem Entscheid «gesehen / übrig / neu» über alarm_note() (Liste
#     ALARM_NOTE_HOOKS, Fehler werden dort abgefangen); Wärme (410) und Geräusch (250) genauso.
#   * Der Grund wird aus dem Zustand gelesen, den die Teile der Kette selbst führen (gleiche Reihenfolge wie die Kette):
#     Schutz (130, 639zzz, 639zzzt) → Lagerfeuer (410) → Windschutz (639zy) → «nur melden» (317) → «Bist du's?» / doppelte Bestätigung
#     (066) → Wärmebild (639zw) → 30 s nach der Simulation (410) → Gäste (639zzzzzg) → Push aus / Stufe / Ruhezeit (579a) → Kanal,
#     Abklingzeit (060). Ob die Nachricht wirklich hinausging, steht in der Nachrichten-Liste (065) – erst beim Ansehen gelesen,
#     nie in der Kamera-Schleife (die Liste ist beim Schreiben auf die Karte gesperrt).
#   * Merken: höchstens WR_MAX Einträge im Speicher (nach einem Neustart leer). Ein Besuch = ein Eintrag (Lücke bis 10 s); gleiche
#     Gründe innerhalb von 10 Minuten werden zusammengezählt («3-mal»).
#   * Nie auf der Seite: Kanäle, Adressen, Themen, Schlüssel – nur, ob gesendet wurde.
# ----------------------------------------------------------------------------
WR_MAX, WR_SHOW, WR_GAP_S, WR_JOIN_S, WR_WAIT_S = 40, 20, 10.0, 600.0, 90.0
WR = {"lock": threading.Lock(), "items": deque(maxlen=WR_MAX), "cur": {}, "wind": 0, "la": "", "t0": time.time()}



def _wr_go(tab, row, key=""):
    """a jump: #s= opens the row of Schutz / Einstellungen / Sim (639zzzg), ?setting= marks the setting in it (530 keyOpen)"""
    return "/" + tab + ("?setting=" + key if key else "") + "#s=" + urllib.parse.quote(row, safe="")


# code -> (symbol, text, where to change it - "" = nothing to set)
WR_WHY = {
    "off": ("🛡", "Protection is off", "/protect"),
    "arming": ("⏳", "Protection is just starting", _wr_go("protect", "sec:Camping / protection", "arm_delay")),
    "transport": ("🧳", "Transport mode is on: it only records", _wr_go("settings", "sec:Camera / Servos")),
    "morse": ("📡", "Morse mode is running: the protection pauses", "/morse"),
    "walk": ("🚶", "The walk test is running: the protection pauses", _wr_go("settings", "#wt-card")),
    "follow": ("🎒", "«Follow me» is running: the protection pauses", "/folge"),
    "detoff": ("👁", "Detection is off", _wr_go("settings", "sec:Detection", "detection_on")),
    "rest": ("😴", "Rest mode: camera and detection are resting", "/tools"),
    "nocam": ("📷", "The camera gives no picture", "/cams"),
    "fire": ("🔥", "Campfire mode: people at the fire do not count", "/protect"),
    "settle": ("🎮", "Just back from the simulation: the camera learns its picture for 30 s", ""),
    "wind": ("🍃", "Wind protection: movement between plants, no person confirmed", _wr_go("settings", "sec:Detection", "wind_guard")),
    "zone": ("🛣", "The person was in a zone «only report»", "/zones"),
    "hold": ("🙋", "«Is it you?»: your phone just came back, the alarm waits", _wr_go("protect", "sec:Presence", "back_hold_s")),
    "confirm": ("✌", "Double confirmation: the person was not confirmed", _wr_go("settings", "sec:Detection", "alarm_confirm2")),
    "heat": ("🌡", "Night: the thermal camera saw no heat there", _wr_go("settings", "sec:Detection", "alarm_heat_fusion")),
    "guests": ("🏕", "«Guests expected» is on", _wr_go("protect", "sec:Guests expected", "gl_on")),
    "tail": ("🔁", "Still the same visit: it was already reported", _wr_go("settings", "sec:Recording")),
    "notify_off": ("🔕", "«Send push» is off", _wr_go("protect", "sec:Notifications", "notify_on")),
    "level": ("🎚", "«What is reported» leaves this out", _wr_go("protect", "sec:Notifications", "push_level")),
    "quiet": ("🌙", "Quiet hours are running", _wr_go("protect", "sec:Notifications", "quiet_on")),
    "noise_push": ("🔊", "Push for noises is off", _wr_go("settings", "sec:Microphone", "noise_push")),
    "main_off": ("📵", "The push channel is switched off", _wr_go("protect", "sec:Notifications", "notify_on")),
    "not_set": ("📵", "Push is not set up", _wr_go("protect", "sec:Notifications", "notify_on")),
    "cooldown": ("⏱", "Pause between two messages: one was sent shortly before", _wr_go("protect", "sec:Notifications", "notify_cooldown")),
    "pause": ("🔕", "Push messages are paused", _wr_go("protect", "sec:Notifications", "notify_on")),
    "sim_off": ("🎮", "Simulator connected: «no push» is on", _wr_go("sim", "#c-simset", "sim_push_off")),
    "simnet": ("🎮", "The simulator plays «no internet»", "/sim"),
    "test": ("🧪", "Simulator / drill: messages go to the test inbox, not to the phone", "/sim"),
    "nonet": ("🌐", "No internet: the message is kept and sent later", _wr_go("settings", "wifi")),
    "failed": ("⚠", "Sending failed - MoveEye tries again later", "/messages"),
    "sending": ("📤", "The message is being sent", ""),
    "nolist": ("❔", "Handed over for sending - the result is not known any more", "/messages"),
    "other": ("✅", "Handed over to your other channels", "/messages"),
    "sent": ("✅", "Message sent", "/messages"),
    "unknown": ("❔", "Another filter held it back - see the log", "/log"),
}
WR_OK = ("sent", "other")                                # shown green
# hints: they hold something back only under a condition - never a «No» by themselves
WR_HINT = {
    "h_confirm": ("✌", "Double confirmation is on: an unclear person is not reported", _wr_go("settings", "sec:Detection", "alarm_confirm2")),
    "h_heat": ("🌡", "At night a person must also be warm (thermal camera)", _wr_go("settings", "sec:Detection", "alarm_heat_fusion")),
    "h_wind": ("🍃", "Strong wind: movement between plants counts later", _wr_go("settings", "sec:Detection", "wind_guard")),
    "h_zone": ("🗺", "Zones: persons in «ignore» and «only report» raise no alarm", "/zones"),
    "h_sos": ("🆘", "The SOS lamp is flashing: movement alone does not count", "/almanach"),
}


# ---- the reasons (only reading) --------------------------------------------------------------------------------------------------
def _wr_hm(t):
    return datetime.fromtimestamp(t).strftime("%H:%M")


def wr_unarmed(now):
    """why is_armed() says no: all reasons that hold now, in the order of the chain -> [(code, detail)]"""
    out = []
    if not CFG.get("armed"):
        out.append(("off", ""))
    if CFG.get("kopf_transport"):
        out.append(("transport", ""))
    if MORSE["until"] and morse_on():
        out.append(("morse", _wr_hm(MORSE["until"])))
    if WALK["on"]:
        out.append(("walk", ""))
    if arm_paused():
        out.append(("follow", ""))
    if CFG.get("armed") and now < ARM["at"]:
        out.append(("arming", "%d s" % math.ceil(ARM["at"] - now)))
    return out


def wr_push(kind, now, n):
    """why the Notifier (060, 579a, 639zzzzzg) does not hand the message over, in its order -> [(code, detail)]"""
    out = []
    if kind in GL_KINDS and gl_active(now):
        out.append(("guests", ""))
    if CFG.get("notify_on"):
        ok, why = push_allowed(kind)
        if not ok:
            out.append(("quiet" if why == "quiet" else "level", ""))
    if kind == "noise" and not CFG.get("noise_push"):
        out.append(("noise_push", ""))
    if not n.configured():
        out.append(("main_off" if not CFG.get("main_push_on", True) and _px_main_conf_before() else "not_set", ""))
    if not CFG.get("notify_on"):
        out.append(("notify_off", ""))
    last = float(getattr(n, {"warm": "last_warm", "noise": "last_noise"}.get(kind, "last"), 0.0) or 0.0)
    if 0 <= now - last < float(CFG["notify_cooldown"]):
        out.append(("cooldown", _wr_hm(last)))
    return out


def wr_gate(seen, now):
    """after the gate of the person alarm nobody was left: which part held the persons back (639zy, 317, 066, 639zw, 410)"""
    held = int(WG["held"]) - WR["wind"]
    if FUS.get("pend_last") == now:
        return "heat", ""
    if held >= len(seen):
        return "wind", ""
    z = PLACE_GATE.get("last") or (0.0, 0, 0)
    if z[0] == now and z[1] and not z[2]:
        return "zone", ""
    if ALX["hold_until"] > now:
        return "hold", ""
    if CFG.get("alarm_confirm2") and not ALX["g"]["ok"]:
        return "confirm", ""
    if now - SIM.get("off_t", 0.0) < 30.0:
        return "settle", ""
    return "unknown", ""


def _wr_put(kind, now, code, detail="", soft=False):
    """one decision into the ring: a visit is one entry. code "push" = handed over (the result is read later, wr_result);
    soft = the person is still there and was judged before: only counts when a new visit starts"""
    with WR["lock"]:
        e = WR["cur"].get(kind)
        if e is not None and -5.0 <= now - e["t1"] <= WR_GAP_S:
            e["t1"] = now
            if soft or code == e["c"] and code != "push" or e["c"] == "push" and code != "push":
                return                                   # nothing new / the visit was reported: stays «sent»
            if e["n"] > 1:                                # a joined entry: this visit gets its own line now
                e["n"] -= 1; e["t1"] = e["tp"]
            elif e["c"] != "push":                        # e.g. first «not confirmed», then the alarm: the last word counts
                e.update(c=code, d=detail, ta=now)
                return
        else:
            if soft:
                code = "tail" if WR["la"] in ("", "push") else WR["la"]
            last = next((x for x in reversed(WR["items"]) if x["k"] == kind), None)
            if last is not None and last["c"] == code and code != "push" and 0 <= now - last["t1"] <= WR_JOIN_S:
                last.update(n=last["n"] + 1, tp=last["t1"], t1=now, d=detail)
                WR["cur"][kind] = last
                return
        e = {"k": kind, "t": now, "t1": now, "tp": now, "ta": now, "n": 1, "c": code, "d": detail}
        WR["items"].append(e); WR["cur"][kind] = e


def _wr_note(kind, w=None, now=0.0, seen=(), kept=(), new=False, quiet=False, sent=False):
    """ALARM_NOTE_HOOKS (410): called after the decision (alarm_note catches every error)"""
    if kind != "person":
        if sent:
            _wr_put(kind, now, "push")
        elif w is not None:
            _wr_put(kind, now, *((wr_unarmed(now) or wr_push(kind, now, w.notifier) or [("unknown", "")])[0]))
        return
    try:
        if quiet:
            _wr_put(kind, now, "transport")
        elif not kept:
            un = wr_unarmed(now) if not is_armed() else []
            if un:
                _wr_put(kind, now, *un[0])
            elif CFG.get("mode") == "fire" and not CFG.get("mode_fire_persons"):
                _wr_put(kind, now, "fire")
            else:
                _wr_put(kind, now, *wr_gate(seen, now))
        elif not new:
            _wr_put(kind, now, "tail", soft=True)
        else:                                            # Notifier.person has just run: it notes the time when it hands over
            r = ("push", "") if float(w.notifier.last) >= now else (wr_push(kind, now, w.notifier) or [("unknown", "")])[0]
            WR["la"] = r[0]
            _wr_put(kind, now, *r)
    finally:
        WR["wind"] = int(WG["held"])


ALARM_NOTE_HOOKS.append(_wr_note)


# ---- what the page shows ---------------------------------------------------------------------------------------------------------
def wr_result(e, msgs, now):
    """what became of a message that was handed over: from the message list (065) - never the channel itself"""
    m = next((x for x in msgs if x.get("ev") == e["k"] and -0.5 <= float(x.get("t") or 0) - e["ta"] <= WR_WAIT_S), None)
    if m is None:
        return "sending" if now - e["ta"] < WR_WAIT_S else "nolist"
    st, wh = m.get("status"), str(m.get("where") or "")
    if st == "none":
        return "pause" if wh.startswith("🔕") else ("sim_off" if wh.startswith("🎮") else "other")
    return {"sent": "sent", "failed": "failed", "test": "test"}.get(st, "nolist")


def wr_now(now=None):
    """(reasons why no message would come now, hints) for a person in the picture - [(code, detail)], [code]"""
    now = time.time() if now is None else now
    w = WATCH_REF.get("w")
    out = wr_unarmed(now)
    if toolmode_on():
        out.append(("rest", ""))
    else:
        if not CFG.get("detection_on"):
            out.append(("detoff", ""))
        if STATE.get("source_status") != "connected":
            out.append(("nocam", ""))
    if CFG.get("mode") == "fire" and not CFG.get("mode_fire_persons"):
        out.append(("fire", ""))
    if CFG.get("armed") and ALX["hold_until"] > now:
        out.append(("hold", "%d s" % math.ceil(ALX["hold_until"] - now)))
    if now - SIM.get("off_t", 0.0) < 30.0:
        out.append(("settle", ""))
    if w is not None:
        out += wr_push("person", now, w.notifier)
    if CFG.get("sim_push_off") and simq_connected(now):
        out.append(("sim_off", ""))
    pp = pp_active("", now)
    if pp:
        out.append(("pause", _wr_hm(pp["until"])))
    if sim_net_down():
        out.append(("simnet", ""))
    elif sandbox_active():
        out.append(("test", ""))
    elif (STATE.get("net") or {}).get("online") is False and not (CFG.get("sms_on") and sms_numbers()):
        out.append(("nonet", ""))
    h = []
    if CFG.get("alarm_confirm2"):
        h.append("h_confirm")
    if CFG.get("alarm_heat_fusion") and CFG.get("thermal_source") and fus_night():
        h.append("h_heat")
    if CFG.get("wind_guard", True) and wg_wind():
        h.append("h_wind")
    if any(z.get("mode") in ("ignore", "report") for z in list(ZONES)):
        h.append("h_zone")
    if alm_sos_quiet(now):
        h.append("h_sos")
    return out, h


def wr_last(now=None):
    """the last visits, newest first: copies with the result of the messages"""
    now = time.time() if now is None else now
    with WR["lock"]:
        items = [dict(e, _e=e) for e in list(WR["items"])[-WR_SHOW:]]
    if any(e["c"] == "push" and not e.get("r") for e in items):
        with MSGLOG["lock"]:
            msgs = [{k: x.get(k) for k in ("t", "ev", "status", "where")} for x in _msglog_load()]
        for e in items:
            if e["c"] == "push" and not e.get("r"):
                e["r"] = wr_result(e, msgs, now)
                if e["r"] != "sending":
                    e["_e"]["r"] = e["r"]                 # known for good (also when the list is cleared later)
    for e in items:
        e.pop("_e")
    items.reverse()
    return items


WR_KIND = {"person": ("🚶", "Person"), "warm": ("🔥", "Warm body"), "noise": ("🔊", "Noise")}


def _wr_row(code, detail, L, table=WR_WHY):
    ic, tx, href = table[code]
    tx = tr(tx, L)
    if detail:
        tx += " (" + (trf("until {hm}", L, hm=detail) if code in ("morse", "pause") else detail) + ")"
    return {"c": code, "ic": ic, "txt": tx, "href": href}


def wr_state(lang=None):
    """for the page and the Pi window - texts in the language, no channels, no addresses"""
    L = norm_lang(lang or CFG.get("lang")); now = time.time()
    block, hint = wr_now(now)
    today = datetime.fromtimestamp(now).date()
    last = []
    for e in wr_last(now):
        c = e.get("r") or e["c"]
        a, b = datetime.fromtimestamp(e["t"]), datetime.fromtimestamp(e["t1"])
        ic, nm = WR_KIND[e["k"]]
        r = _wr_row(c, e["d"], L)
        last.append(dict(r, ok=c in WR_OK, wait=c == "sending", kind=tr(nm, L), kic=ic, n=e["n"],
                         when=("" if a.date() == today else a.strftime("%d.%m. ")) + a.strftime("%H:%M")
                         + ("" if a.strftime("%d%H:%M") == b.strftime("%d%H:%M") else "–" + b.strftime("%H:%M"))))
    return {"ok": True, "yes": not block, "block": [_wr_row(c, d, L) for c, d in block], "hint": [_wr_row(c, "", L, WR_HINT) for c in hint],
            "last": last, "since": datetime.fromtimestamp(WR["t0"]).strftime("%d.%m. %H:%M")}


# ---- web: /protect/warum (row under Schutz › Bei Alarm; below /protect: opens in the shared shell, 639zzzzx) --------------------------
def _639zzzzzzzzzzzzzzw_routes(app, reply, body):              # + /protect/warum, /api/warum (GET only)
    from flask import request, Response

    @app.route("/protect/warum")
    def warum_page():
        return Response(render_page(WR_PAGE, "protect"), mimetype="text/html", headers={"Cache-Control": "no-store"})

    @app.route("/api/warum")
    def api_warum():
        return reply(wr_state(request.args.get("lang")))


ROUTE_HOOKS.append(_639zzzzzzzzzzzzzzw_routes)


def _ra_639zzzzzzzzzzzzzzw(role, path, method, d, perms=None):   # who may not see the log does not see this page
    if path in ("/protect/warum", "/api/warum"):
        return role_allows(role, "/log", method, d, perms)
    return ROLE_NEXT


ROLE_HOOKS.append(_ra_639zzzzzzzzzzzzzzw)
USER_UI_ADMIN = USER_UI_ADMIN + ',a[href="/protect/warum"]'      # the row disappears with the log

_HX_WR = {
    "Why no alarm?": ("Warum kein Alarm?", "Pourquoi pas d’alarme ?", "Perché nessun allarme?", "Pertge nagin alarm?"),
    "Shows why no message came although a person was there.": (
        "Zeigt den Grund, wenn trotz Person keine Nachricht kam.", "Montre pourquoi aucun message n’est venu malgré une personne.",
        "Mostra perché non è arrivato nessun messaggio nonostante una persona.", "Mussa pertge ch’i n’è vegnì nagin messadi malgrà ina persuna."),
    "Now": ("Jetzt", "Maintenant", "Adesso", "Ussa"),
    "Last visits": ("Zuletzt", "Dernièrement", "Ultimamente", "Dacurt"),
    "Yes - a person would be reported now.": ("Ja – eine Person würde jetzt gemeldet.", "Oui – une personne serait signalée maintenant.",
                                              "Sì – una persona verrebbe segnalata adesso.", "Gea – ina persuna vegniss annunziada ussa."),
    "No - no message would come now.": ("Nein – jetzt käme keine Nachricht.", "Non – aucun message ne viendrait maintenant.",
                                        "No – adesso non arriverebbe nessun messaggio.", "Na – ussa na vegniss nagin messadi."),
    "Good to know": ("Gut zu wissen", "Bon à savoir", "Buono a sapersi", "Bun da savair"),
    "Nobody was detected since the start ({t}).": ("Seit dem Start ({t}) wurde niemand erkannt.", "Personne n’a été détecté depuis le démarrage ({t}).",
                                                   "Dall’avvio ({t}) non è stato rilevato nessuno.", "Dapi l’avviament ({t}) n’è vegnì identifitgà nagin."),
    "Show the whole list": ("Alle zeigen", "Tout afficher", "Mostra tutti", "Mussar tut"),
    "{n} times": ("{n}-mal", "{n} fois", "{n} volte", "{n} giadas"),
    "not reachable": ("nicht erreichbar", "pas joignable", "non raggiungibile", "betg cuntanschibel"),
    "The list is empty after a restart. Animals and mere movement are not listed.": (
        "Nach einem Neustart ist die Liste leer. Tiere und blosse Bewegung stehen nicht darin.",
        "Après un redémarrage, la liste est vide. Les animaux et les simples mouvements n’y figurent pas.",
        "Dopo un riavvio l’elenco è vuoto. Animali e semplici movimenti non vi compaiono.",
        "Suenter in reavviament è la glista vida. Animals e mo moviment na stattan betg lien."),
    "Person": ("Person", "Personne", "Persona", "Persuna"),
    "Warm body": ("Warmer Körper", "Corps chaud", "Corpo caldo", "Corp chaud"),
    "Noise": ("Geräusch", "Bruit", "Rumore", "Canera"),
    "until {hm}": ("bis {hm}", "jusqu’à {hm}", "fino alle {hm}", "fin las {hm}"),
    "Protection is off": ("Der Schutz ist aus", "La protection est désactivée", "La protezione è spenta", "La protecziun è deactivada"),
    "Protection is just starting": ("Der Schutz startet gerade", "La protection démarre",
                                                "La protezione si sta avviando", "La protecziun cumenza gist"),
    "Transport mode is on: it only records": ("Transport-Modus ist an: es wird nur aufgenommen", "Le mode transport est actif : seulement enregistrement",
                                              "Modalità trasporto attiva: registra soltanto", "Il modus da transport è activ: i vegn mo registrà"),
    "Morse mode is running: the protection pauses": ("Der Morse-Modus läuft: der Schutz macht Pause", "Le mode morse est actif : la protection est en pause",
                                                     "La modalità Morse è attiva: la protezione è in pausa", "Il modus morse va: la protecziun fa pausa"),
    "The walk test is running: the protection pauses": ("Der Gehtest läuft: der Schutz macht Pause", "Le test de marche est en cours : la protection est en pause",
                                                        "La prova di camminata è in corso: la protezione è in pausa", "Il test dad ir va: la protecziun fa pausa"),
    "«Follow me» is running: the protection pauses": ("«Folge mir» läuft: der Schutz macht Pause", "«Suis-moi» est actif : la protection est en pause",
                                                      "«Seguimi» è attivo: la protezione è in pausa", "«Suonda mai» va: la protecziun fa pausa"),
    "Detection is off": ("Die Erkennung ist aus", "La détection est désactivée", "Il rilevamento è spento", "L’identificaziun è deactivada"),
    "Rest mode: camera and detection are resting": ("Ruhemodus: Kamera und Erkennung ruhen", "Mode repos : caméra et détection au repos",
                                                    "Modalità riposo: telecamera e rilevamento a riposo", "Modus da paus: camera ed identificaziun paussan"),
    "The camera gives no picture": ("Die Kamera liefert kein Bild", "La caméra ne donne pas d’image", "La telecamera non dà immagini", "La camera na furnescha nagin maletg"),
    "Campfire mode: people at the fire do not count": ("Lagerfeuer-Modus: Leute am Feuer zählen nicht", "Mode feu de camp : les personnes près du feu ne comptent pas",
                                                       "Modalità falò: le persone al fuoco non contano", "Modus fieu da champ: la glieud sper il fieu na quinta betg"),
    "Just back from the simulation: the camera learns its picture for 30 s": (
        "Gerade zurück aus der Simulation: die Kamera lernt 30 s ihr Bild", "Retour de la simulation : la caméra apprend son image pendant 30 s",
        "Appena tornato dalla simulazione: la telecamera impara l’immagine per 30 s", "Gist enavos da la simulaziun: la camera emprenda 30 s ses maletg"),
    "Wind protection: movement between plants, no person confirmed": (
        "Windschutz: Bewegung zwischen Pflanzen, keine Person bestätigt", "Protection vent : mouvement entre les plantes, aucune personne confirmée",
        "Protezione vento: movimento tra le piante, nessuna persona confermata", "Protecziun dal vent: moviment tranter plantas, nagina persuna confermada"),
    "The person was in a zone «only report»": ("Die Person war in einer Zone «nur melden»", "La personne était dans une zone «signaler seulement»",
                                               "La persona era in una zona «solo segnalare»", "La persuna era en ina zona «mo annunziar»"),
    "«Is it you?»: your phone just came back, the alarm waits": (
        "«Bist du’s?»: dein Handy kam gerade zurück, der Alarm wartet", "«C’est toi ?» : ton téléphone vient de revenir, l’alarme attend",
        "«Sei tu?»: il tuo telefono è appena tornato, l’allarme aspetta", "«Es ti quai?»: tes telefonin è gist returnà, l’alarm spetga"),
    "Double confirmation: the person was not confirmed": ("Doppelte Bestätigung: die Person wurde nicht bestätigt", "Double confirmation : la personne n’a pas été confirmée",
                                                          "Doppia conferma: la persona non è stata confermata", "Dubla conferma: la persuna n’è betg vegnida confermada"),
    "Night: the thermal camera saw no heat there": ("Nacht: das Wärmebild sah dort keine Wärme", "Nuit : la caméra thermique n’y a vu aucune chaleur",
                                                    "Notte: la termocamera non ha visto calore lì", "Notg: la camera termica n’ha vis nagina chalur là"),
    "«Guests expected» is on": ("«Gäste erwartet» ist an", "«Invités attendus» est actif", "«Ospiti attesi» è attivo", "«Giasts spetgads» è activ"),
    "Still the same visit: it was already reported": ("Noch derselbe Besuch: er wurde schon gemeldet", "Toujours la même visite : déjà signalée",
                                                      "Ancora la stessa visita: già segnalata", "Anc la medema visita: ella è gia vegnida annunziada"),
    "«Send push» is off": ("«Push senden» ist aus", "«Envoyer des push» est désactivé", "«Invia push» è spento", "«Trametter push» è deactivà"),
    "«What is reported» leaves this out": ("«Was gemeldet wird» lässt das weg", "«Ce qui est signalé» l’exclut", "«Cosa viene segnalato» lo esclude",
                                           "«Tge che vegn annunzià» lascha davent quai"),
    "Quiet hours are running": ("Die Ruhezeit läuft", "Les heures calmes sont en cours", "È in corso l’orario di silenzio", "Las uras da paus curran"),
    "Push for noises is off": ("Push bei Geräuschen ist aus", "Le push pour les bruits est désactivé", "Il push per i rumori è spento", "Il push per ramurs è deactivà"),
    "The push channel is switched off": ("Der Push-Kanal ist ausgeschaltet", "Le canal push est désactivé", "Il canale push è disattivato", "Il chanal push è deactivà"),
    "Push is not set up": ("Push ist nicht eingerichtet", "Le push n’est pas configuré", "Il push non è configurato", "Il push n’è betg endrizzà"),
    "Pause between two messages: one was sent shortly before": (
        "Abklingzeit: kurz vorher ging schon eine Nachricht hinaus", "Pause entre deux messages : un message est parti peu avant",
        "Pausa tra due messaggi: uno è partito poco prima", "Pausa tranter dus messadis: in è gia partì curt avant"),
    "Push messages are paused": ("Push-Nachrichten sind pausiert", "Les messages push sont en pause", "I messaggi push sono in pausa", "Ils messadis push èn en pausa"),
    "Simulator connected: «no push» is on": ("Simulator verbunden: «keine Push» ist an", "Simulateur connecté : «pas de push» est actif",
                                             "Simulatore collegato: «nessun push» è attivo", "Simulatur collià: «nagins push» è activ"),
    "The simulator plays «no internet»": ("Der Simulator spielt «kein Internet»", "Le simulateur joue «pas d’internet»", "Il simulatore simula «niente internet»",
                                          "Il simulatur fa «nagin internet»"),
    "Simulator / drill: messages go to the test inbox, not to the phone": (
        "Simulator / Übung: Nachrichten gehen ins Test-Postfach, nicht aufs Handy", "Simulateur / exercice : les messages vont dans la boîte de test, pas sur le téléphone",
        "Simulatore / esercizio: i messaggi vanno nella casella di prova, non sul telefono", "Simulatur / exercizi: ils messadis van en la chascha da test, betg sin il telefonin"),
    "No internet: the message is kept and sent later": ("Kein Internet: die Nachricht wird aufbewahrt und später gesendet",
                                                        "Pas d’internet : le message est gardé et envoyé plus tard",
                                                        "Niente internet: il messaggio viene conservato e inviato più tardi",
                                                        "Nagin internet: il messadi vegn tegnì en salv e tramess pli tard"),
    "Sending failed - MoveEye tries again later": ("Senden fehlgeschlagen – MoveEye versucht es später nochmals", "Échec de l’envoi – MoveEye réessaiera plus tard",
                                                   "Invio non riuscito – MoveEye riprova più tardi", "Trametter n’è betg reussì – MoveEye emprova pli tard anc ina giada"),
    "The message is being sent": ("Die Nachricht wird gerade gesendet", "Le message est en cours d’envoi", "Il messaggio viene inviato", "Il messadi vegn gist tramess"),
    "Handed over for sending - the result is not known any more": (
        "Zum Senden übergeben – das Ergebnis ist nicht mehr bekannt", "Remis pour envoi – le résultat n’est plus connu",
        "Consegnato per l’invio – il risultato non è più noto", "Surdà per trametter – il resultat n’è betg pli enconuschent"),
    "Handed over to your other channels": ("An deine übrigen Kanäle übergeben", "Remis à tes autres canaux", "Consegnato agli altri tuoi canali", "Surdà a tes auters chanals"),
    "Message sent": ("Nachricht gesendet", "Message envoyé", "Messaggio inviato", "Messadi tramess"),
    "Another filter held it back - see the log": ("Ein anderer Filter hielt es zurück – siehe Protokoll", "Un autre filtre l’a retenu – voir le journal",
                                                  "Un altro filtro l’ha trattenuto – vedi il registro", "In auter filter ha retegnì quai – guarda il protocol"),
    "Double confirmation is on: an unclear person is not reported": (
        "Doppelte Bestätigung ist an: eine unklare Person wird nicht gemeldet", "Double confirmation active : une personne incertaine n’est pas signalée",
        "Doppia conferma attiva: una persona incerta non viene segnalata", "La dubla conferma è activa: ina persuna betg clera na vegn betg annunziada"),
    "At night a person must also be warm (thermal camera)": ("Nachts muss eine Person auch warm sein (Wärmebild)", "La nuit, une personne doit aussi être chaude (caméra thermique)",
                                                             "Di notte una persona deve anche essere calda (termocamera)", "La notg sto ina persuna er esser chauda (camera termica)"),
    "Strong wind: movement between plants counts later": ("Starker Wind: Bewegung zwischen Pflanzen zählt erst später", "Vent fort : le mouvement entre les plantes compte plus tard",
                                                          "Vento forte: il movimento tra le piante conta più tardi", "Ferm vent: moviment tranter plantas quinta pir pli tard"),
    "Zones: persons in «ignore» and «only report» raise no alarm": (
        "Zonen: Personen in «ignorieren» und «nur melden» lösen keinen Alarm aus", "Zones : les personnes dans «ignorer» et «signaler seulement» ne déclenchent pas d’alarme",
        "Zone: le persone in «ignora» e «solo segnalare» non fanno scattare l’allarme", "Zonas: persunas en «ignorar» e «mo annunziar» na dattan nagin alarm"),
    "The SOS lamp is flashing: movement alone does not count": ("Die SOS-Lampe blinkt: Bewegung allein zählt nicht", "La lampe SOS clignote : le mouvement seul ne compte pas",
                                                                "La lampada SOS lampeggia: il solo movimento non conta", "La lampa SOS traglischa: moviment sulet na quinta betg"),
}
hx_register(_HX_WR)

# the row under Schutz › Bei Alarm, right after «Was passiert bei Alarm?» (639zzzg MS_PAGES; list, not a wrapper)
try:
    _HX_MS.setdefault("Why no alarm?", _HX_WR["Why no alarm?"])
    _DX_MS.setdefault("d:warum", ("Der Grund, wenn trotz Person keine Nachricht kam", "La raison quand aucun message n’est venu",
                                  "Il motivo se non è arrivato nessun messaggio", "Il motiv, sch’i n’è vegnì nagin messadi"))
    _DX_EN.setdefault("d:warum", "The reason when no message came despite a person")
    DE.setdefault("d:warum", _DX_MS["d:warum"][0])
    for _i, _L in enumerate(("fr", "it", "rm")):
        TRX[_L].setdefault("d:warum", _DX_MS["d:warum"][_i + 1])
    for _grp, _items in (MS_PAGES or {}).get("protect", []):
        _ix = [n for n, it in enumerate(_items) if it and it[0] == "#alarm-chain"]
        if _ix and not any(it and it[0] == "@warum" for it in _items):
            _items.insert(_ix[0] + 1, ["@warum", "d:warum", "", "❓", "Why no alarm?", "/protect/warum"])
except (NameError, KeyError) as _qe:
    log_quiet("start.warum_menu", _qe)


def _pf_wr(out, active, page):                                 # PAGE_FILTERS: the German texts of the page
    if "/*WRDE*/" in out:
        out = out.replace("/*WRDE*/", "Object.assign(I18N.de, " + json.dumps({k: v[0] for k, v in _HX_WR.items()}, ensure_ascii=False).replace("</", "<\\/") + ");", 1)
    return out


PAGE_FILTERS.append(_pf_wr)

WR_PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>MoveEye - Why no alarm?</title>
<style>
/*BASECSS*/
main{padding:16px;max-width:760px;margin:0 auto;box-sizing:border-box}
.wr-back{display:inline-flex;align-items:center;min-height:40px;text-decoration:none;color:var(--acc);font-weight:600;margin:0 0 4px}
#wr-title{margin:0 0 6px;font-size:20px}
.wr-sub{font-size:13px;color:var(--mut);margin:0 0 12px}
.wr-card{border:1px solid var(--line);border-radius:14px;background:var(--panel);padding:12px 14px;margin:0 0 12px}
.wr-card h3{margin:0 0 6px;font-size:15px}
.wr-st{display:flex;align-items:center;gap:10px;font-size:16px;font-weight:700;overflow-wrap:anywhere}
.wr-st i{font-style:normal;font-size:24px;flex:none}.wr-st.yes{color:var(--grn)}.wr-st.no{color:var(--red)}
.wr-l{list-style:none;margin:0;padding:0}
.wr-l>li{border-top:1px solid var(--line)}#wr-last>li:first-child{border-top:0}
.wr-r{display:flex;align-items:center;gap:10px;min-height:44px;padding:6px 0;color:var(--txt);text-decoration:none;font-size:14px;line-height:1.35}
.wr-r>i{font-style:normal;font-size:19px;width:26px;text-align:center;flex:none}
.wr-r>span{flex:1;min-width:0;overflow-wrap:anywhere}.wr-r small{display:block;color:var(--mut);font-size:12.5px}
.wr-r b{font-weight:600}.wr-r b.ok{color:var(--grn)}.wr-r .ar{flex:none;color:var(--mut);font-size:20px;width:auto}
#wr-hint{margin-top:8px}#wr-hint .wr-r{color:var(--mut);font-size:13px;min-height:44px}
#wr-hint[hidden],#wr-all[hidden]{display:none}#wr-hint h4{margin:8px 0 2px;font-size:13px;color:var(--mut)}
#wr-all{width:100%;min-height:44px;margin-top:8px}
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
  <a class="wr-back" href="/protect">‹ <span data-i18n="Protection" style="margin-left:4px">Protection</span></a>
  <h2 id="wr-title" data-i18n="Why no alarm?">Why no alarm?</h2>
  <p class="wr-sub" data-i18n="Shows why no message came although a person was there.">Shows why no message came although a person was there.</p>
  <section class="wr-card" aria-live="polite">
    <h3 data-i18n="Now">Now</h3>
    <div class="wr-st" id="wr-st"><i>…</i><span></span></div>
    <ul class="wr-l" id="wr-block"></ul>
    <div id="wr-hint" hidden><h4 data-i18n="Good to know">Good to know</h4><ul class="wr-l" id="wr-hl"></ul></div>
  </section>
  <section class="wr-card">
    <h3 data-i18n="Last visits">Last visits</h3>
    <ul class="wr-l" id="wr-last"></ul>
    <button type="button" class="sec" id="wr-all" hidden></button>
    <p class="wr-sub" style="margin:8px 0 0" data-i18n="The list is empty after a restart. Animals and mere movement are not listed.">The list is empty after a restart. Animals and mere movement are not listed.</p>
  </section>
</main>
<script>
/*COMMON*/
/*WRDE*/
if (window.MWBAU) MWBAU.warte("seite");
(async () => {
  try {
  await initAppearance();                                      // language + colours; translates the fixed texts (data-i18n)
  const $i = id => document.getElementById(id), FEW = 6;
  if (window.MWFX && MWFX.frame) $i("wr-title").classList.add("fx-hide");   // in the shell the title is in its title row
  let S = null, all = false, sig = "";
  function row(r, main, small, cls) {
    const li = document.createElement("li"), a = document.createElement(r.href ? "a" : "div"); a.className = "wr-r"; if (r.href) a.href = r.href; a.dataset.c = r.c;
    const i = document.createElement("i"), sp = document.createElement("span"), b = document.createElement("b"); i.textContent = r.ic; b.textContent = main; if (cls) b.className = cls;
    sp.appendChild(b); if (small) { const s = document.createElement("small"); s.textContent = small; sp.appendChild(s); }
    a.append(i, sp); if (r.href) { const ar = document.createElement("span"); ar.className = "ar"; ar.textContent = "›"; ar.style.flex = "none"; a.appendChild(ar); }
    li.appendChild(a); return li;
  }
  function paint() {
    if (!S) return; const k = JSON.stringify(S) + all + LANG; if (k === sig) return; sig = k;     // nothing new: the page stays as it is
    const st = $i("wr-st"); st.className = "wr-st " + (S.yes ? "yes" : "no");
    st.firstElementChild.textContent = S.yes ? "✅" : "⛔";
    st.lastElementChild.textContent = t(S.yes ? "Yes - a person would be reported now." : "No - no message would come now.");
    $i("wr-block").replaceChildren(...S.block.map(r => row(r, r.txt, "")));
    $i("wr-hint").hidden = !S.hint.length; $i("wr-hl").replaceChildren(...S.hint.map(r => row(r, r.txt, "")));
    const L = all ? S.last : S.last.slice(0, FEW), ul = $i("wr-last");
    ul.replaceChildren(...L.map(r => row(r, r.txt, r.when + " · " + r.kind + (r.n > 1 ? " · " + t("{n} times").replace("{n}", r.n) : ""), r.ok ? "ok" : "")));
    if (!L.length) { const li = document.createElement("li"); li.className = "wr-sub"; li.textContent = t("Nobody was detected since the start ({t}).").replace("{t}", S.since); ul.appendChild(li); }
    const b = $i("wr-all"); b.hidden = all || S.last.length <= FEW; b.textContent = t("Show the whole list") + " (" + S.last.length + ")";
  }
  async function load() {
    try { const j = await (await fetch("/api/warum?lang=" + LANG, {cache: "no-store"})).json(); if (j && j.ok) { S = j; paint(); return; } } catch (e) {}
    const st = $i("wr-st"); sig = ""; st.className = "wr-st"; st.firstElementChild.textContent = "⚠"; st.lastElementChild.textContent = "MoveEye: " + t("not reachable");
  }
  $i("wr-all").onclick = () => { all = true; paint(); };
  await load(); setInterval(() => { if (!document.hidden) load(); }, 3000);
  } finally { if (window.MWBAU) MWBAU.fertig("seite"); }
})();
</script>
</body></html>
"""


# ---- Pi window: Schutz › Camping / Schutz, button «❓ Warum kein Alarm?» (570) - the same two parts, × closes -------------------------------
def warum_tk_open(app):
    try:
        import tkinter as tk
        old = getattr(app, "_wr_top", None)
        if old is not None and old.winfo_exists():
            old.lift(); return
        w = app._wr_top = tk.Toplevel(app.root)
        w.title("❓ " + tr("Why no alarm?")); w.configure(bg=C["bg"]); w.geometry("560x520")
        top = tk.Frame(w, bg=C["bg"]); top.pack(fill="x", padx=12, pady=(10, 4))
        tk.Label(top, text="❓ " + tr("Why no alarm?"), bg=C["bg"], fg=C["txt"], font=("DejaVu Sans", 13, "bold")).pack(side="left")
        tk.Button(top, text="×", width=3, command=w.destroy).pack(side="right")
        tk.Label(w, text=tr("Shows why no message came although a person was there."), bg=C["bg"], fg=C["mut"], font=("DejaVu Sans", 9),
                 wraplength=520, justify="left").pack(anchor="w", padx=12)
        tx = tk.Text(w, bg=C["panel"], fg=C["txt"], font=("DejaVu Sans", 10), wrap="word", bd=0, padx=10, pady=8)
        tx.pack(fill="both", expand=True, padx=12, pady=(6, 12))
        tx.tag_configure("h", font=("DejaVu Sans", 11, "bold")); tx.tag_configure("mt", foreground=C["mut"])
        tx.tag_configure("ok", foreground=C["grn"]); tx.tag_configure("bad", foreground=C["red"])
        box = {"sig": None}

        def tick():
            if not w.winfo_exists():
                return
            s = wr_state()
            if s != box["sig"]:
                box["sig"] = s
                tx.config(state="normal"); tx.delete("1.0", "end")
                tx.insert("end", tr("Now") + "\n", "h")
                tx.insert("end", ("✅ " + tr("Yes - a person would be reported now.") if s["yes"] else "⛔ " + tr("No - no message would come now.")) + "\n",
                          "ok" if s["yes"] else "bad")
                for r in s["block"]:
                    tx.insert("end", r["ic"] + " " + r["txt"] + "\n")
                for r in s["hint"]:
                    tx.insert("end", r["ic"] + " " + r["txt"] + "\n", "mt")
                tx.insert("end", "\n" + tr("Last visits") + "\n", "h")
                if not s["last"]:
                    tx.insert("end", trf("Nobody was detected since the start ({t}).", t=s["since"]) + "\n", "mt")
                for r in s["last"]:
                    tx.insert("end", r["when"] + " · " + r["kind"] + (" · " + trf("{n} times", n=r["n"]) if r["n"] > 1 else "") + "\n", "mt")
                    tx.insert("end", r["ic"] + " " + r["txt"] + "\n", "ok" if r["ok"] else "")
                tx.config(state="disabled")
            w.after(2000, tick)
        tick()
    except Exception as e:
        log_event("sys", f"Why no alarm window: {e}"[:160])


# ---- the manual: one section after «alarm» in each language ----------------------------------------------------------------------------
_HELP_WR = {
    "de": ("Warum kein Alarm?", "<b>Wo:</b> Schutz → Bei Alarm → «❓ Warum kein Alarm?» (nur, wer das Protokoll sehen darf); im Pi-Fenster Schutz → «❓ Warum kein Alarm?».",
           "<b>Jetzt:</b> «Ja» = eine Person würde jetzt gemeldet. «Nein» = darunter steht jedes Hindernis, z. B. Schutz aus, Ruhezeit oder Push-Pause. Ein Tipp darauf öffnet die passende Einstellung.",
           "<b>Zuletzt:</b> die letzten erkannten Personen (auch Wärme und Geräusche) mit Uhrzeit und «Nachricht gesendet» oder dem Grund, warum nicht. Gleiche Gründe kurz nacheinander werden gezählt. Nach einem Neustart beginnt die Liste neu.",
           "<b>Nicht erkannt?</b> Steht dein Besuch nicht in der Liste, hat MoveEye dort keine Person gesehen (zu weit weg, zu dunkel, Zone «ignorieren»). Dann hilft der Gehtest: Einstellungen → Erkennung."),
    "en": ("Why no alarm?", "<b>Where:</b> Protection → At an alarm → «❓ Why no alarm?» (only who may see the log); in the Pi window Protection → «❓ Why no alarm?».",
           "<b>Now:</b> «Yes» = a person would be reported now. «No» = every obstacle is listed below, e.g. protection off, quiet hours or push pause. A tap opens the setting.",
           "<b>Last visits:</b> the last persons detected (also warmth and noises) with the time and «Message sent» or the reason why not. The same reason shortly after is counted. After a restart the list starts again.",
           "<b>Not detected?</b> If your visit is not in the list, MoveEye saw no person there (too far, too dark, zone «ignore»). Then the walk test helps: Settings → Detection."),
    "fr": ("Pourquoi pas d’alarme ?", "<b>Où :</b> Protection → En cas d’alarme → «❓ Pourquoi pas d’alarme ?» (seulement qui peut voir le journal) ; dans la fenêtre du Pi Protection → «❓ Pourquoi pas d’alarme ?».",
           "<b>Maintenant :</b> «Oui» = une personne serait signalée maintenant. «Non» = chaque obstacle est indiqué dessous, p. ex. protection désactivée, heures calmes ou pause push. Un toucher ouvre le réglage.",
           "<b>Dernièrement :</b> les dernières personnes détectées (aussi chaleur et bruits) avec l’heure et «Message envoyé» ou la raison. La même raison peu après est comptée. Après un redémarrage, la liste recommence.",
           "<b>Pas détecté ?</b> Si ta visite n’est pas dans la liste, MoveEye n’y a vu personne (trop loin, trop sombre, zone «ignorer»). Le test de marche aide alors : Réglages → Détection."),
    "it": ("Perché nessun allarme?", "<b>Dove:</b> Protezione → In caso di allarme → «❓ Perché nessun allarme?» (solo chi può vedere il registro); nella finestra del Pi Protezione → «❓ Perché nessun allarme?».",
           "<b>Adesso:</b> «Sì» = una persona verrebbe segnalata adesso. «No» = sotto c’è ogni ostacolo, p. es. protezione spenta, orario di silenzio o pausa push. Un tocco apre l’impostazione.",
           "<b>Ultimamente:</b> le ultime persone rilevate (anche calore e rumori) con l’ora e «Messaggio inviato» o il motivo. Lo stesso motivo poco dopo viene contato. Dopo un riavvio l’elenco ricomincia.",
           "<b>Non rilevato?</b> Se la tua visita non è nell’elenco, MoveEye non ha visto nessuno lì (troppo lontano, troppo buio, zona «ignora»). Allora aiuta la prova di camminata: Impostazioni → Rilevamento."),
    "rm": ("Pertge nagin alarm?", "<b>Nua:</b> Protecziun → Tar in alarm → «❓ Pertge nagin alarm?» (mo tgi che po vesair il protocol); en la fanestra dal Pi Protecziun → «❓ Pertge nagin alarm?».",
           "<b>Ussa:</b> «Gea» = ina persuna vegniss annunziada ussa. «Na» = sutvart stat mintga impediment, p. ex. protecziun deactivada, uras da paus u pausa da push. In tutg avra il parameter.",
           "<b>Dacurt:</b> las ultimas persunas identifitgadas (er chalur e ramurs) cun l’ura e «Messadi tramess» u il motiv. Il medem motiv curt suenter vegn dumbrà. Suenter in reavviament cumenza la glista da nov.",
           "<b>Betg identifitgà?</b> Sche tia visita n’è betg en la glista, n’ha MoveEye vis nagina persuna là (memia lontan, memia stgir, zona «ignorar»). Lura gida il test dad ir: Parameters → Identificaziun."),
}


def _help_wr(doc, lang):
    i = doc.find('<section id="notify"')
    if i < 0 or 'id="warum"' in doc:
        return doc
    h = _HELP_WR[lang]
    return doc[:i] + '<section id="warum" data-icon="❓"><h2>' + h[0] + "</h2><ul>" + "".join("<li>" + x + "</li>" for x in h[1:]) + "</ul></section>\n" + doc[i:]


_hp_en_wr = HELP_PAGE.find('<div lang="en">')
if _hp_en_wr > 0:
    HELP_PAGE = _help_wr(HELP_PAGE[:_hp_en_wr], "de") + _help_wr(HELP_PAGE[_hp_en_wr:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_wr(HELP_X[_L], _L)


def warum_selftest():
    assert _wr_note in ALARM_NOTE_HOOKS and all(x[1] in _HX_WR for x in list(WR_WHY.values()) + list(WR_HINT.values()) + list(WR_KIND.values()))
    assert all(DE.get(k) and all(TRX[L_].get(k) for L_ in ("fr", "it", "rm")) for k in _HX_WR), "639zzzzzzzzzzzzzzw: texts"
    keys = {x[1] for lst in (TOGGLES, SLIDERS, TEXTS) for x in lst} | set(CFG)
    for x in list(WR_WHY.values()) + list(WR_HINT.values()):
        m = re.match(r"/(\w+)(?:\?setting=(\w+))?#s=(.+)$", x[2])
        if m:
            assert not m.group(2) or m.group(2) in keys, "639zzzzzzzzzzzzzzw: setting " + x[2]
            assert not MS_PAGES or any(it[0] == urllib.parse.unquote(m.group(3)) for _g, its in MS_PAGES[m.group(1)] for it in its), "639zzzzzzzzzzzzzzw: row " + x[2]
    for r in ("view", "family", "kid", "friend", "custom"):
        for p in ("/protect/warum", "/api/warum"):
            assert bool(role_allows(r, p, "GET", {}, ["arm"])) == bool(role_allows(r, "/log", "GET", {}, ["arm"])), r + p
    assert role_allows("admin", "/protect/warum", "GET", {})
    assert not MS_PAGES or any(it[0] == "@warum" for _g, its in MS_PAGES["protect"] for it in its), "row under Schutz"
    assert HELP_PAGE.count('<section id="warum"') == 2
    sv = {k: WR[k] for k in ("items", "cur", "la")}
    try:                                                 # the ring: one visit = one entry, equal reasons are counted, the limit holds
        WR.update(items=deque(maxlen=WR_MAX), cur={}, la="")
        for i in range(50):
            _wr_put("person", 1000.0 + i * 0.1, "confirm")
        _wr_put("person", 1005.0, "push"); _wr_put("person", 1006.0, "tail", soft=True); _wr_put("person", 1007.0, "cooldown")
        assert [(e["c"], e["n"]) for e in WR["items"]] == [("push", 1)], WR["items"]
        for i in range(3):
            _wr_put("person", 1100.0 + i * 60, "off")
        assert [(e["c"], e["n"]) for e in WR["items"]] == [("push", 1), ("off", 3)], WR["items"]
        for i in range(200):
            _wr_put("person", 5000.0 + i * 1000, "off")
        assert len(WR["items"]) == WR_MAX
    finally:
        WR.update(sv)
    return "%d reasons + %d hints in 5 languages, ring limited, same rights as the log, row, manual" % (len(WR_WHY), len(WR_HINT))


SELFTEST_EXTRA.append(("«Why no alarm?» (639zzzzzzzzzzzzzzw)", warum_selftest))
