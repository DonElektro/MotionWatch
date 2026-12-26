#@ MoveEye – Teil 639zzzzzzzzzzzzzzx: Seite «Verbindung» (Besitzer 25.12.2026): zuoberst der aktuelle Weg ins Netz, darunter WLAN, Handy-Hotspot und
#@   eigenes WLAN als Karten (der aktive Weg blau umrandet), Automatik, WLAN-Wächter, Tests, Adapter und Repeater; vor jedem Wechsel eine
#@   Rückfrage. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: hardware, web, fenster, programm
#@ Einstieg: cn_view() (Zustand für Seite und Fenster), cn_ask() (Text der Rückfragen), _cn_routes() (ROUTE_HOOKS: /settings/verbindung,
#@   /api/verbindung), _ra_cn() (ROLE_HOOKS: wie /api/wifi), CN_PAGE (UI_PAGES), cn_tk_top() / cn_tk_ask() (Pi-Fenster, 570 / 639zzzzy)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/verbindung_test.py, werkzeuge/hotspot_bevorzugen_test.py, cn_selftest
#@ Entscheide: Eine Seite für WLAN, eigenes WLAN, Handy-Hotspot und WLAN-Wächter, zuoberst der aktuelle Weg ins Netz; keine Funktion und kein
#@   Menüpunkt geht verloren (Besitzer 25.12.2026, 11:13, Codewort); Skizze B: drei Wege als Karten, vor jedem Wechsel eine Rückfrage, alte
#@   Menüpunkte bleiben und führen hierher, beim eigenen WLAN steht, wie man wieder hineinkommt (Besitzer 25.12.2026, 11:22)
# ----------------------------------------------------------------------------
# Nur Vorhandenes zusammen gezeigt: gewechselt wird weiter über /api/wifi (110, 639zzzzy), /api/hotspot (120), /api/text (030) und
# /api/tools (150, 300). Neu ist /api/verbindung: GET = der Zustand in Sätzen (cn_view), POST ask = der Text der Rückfrage (cn_ask; das Gerät
# weiss, wohin es zurückfällt), POST resume = die Automatik nach Schalten von Hand wieder einschalten, POST own = Name und Passwort.
# Das Passwort des eigenen WLAN steht nur in der Antwort auf «own» und in der Rückfrage «Einschalten» (sonst käme man nicht mehr hinein).
# Weg ins Netz: Handy am USB-Kabel (NetworkManager zieht das Kabel dem WLAN vor), sonst das verbundene WLAN (ist es das gewählte
# Handy: Handy-Hotspot), sonst das eigene WLAN. Ein LAN-Kabel sucht MoveEye nicht: «Kein WLAN, Internet geht».
# ----------------------------------------------------------------------------
LOCK_DENY_PATHS.add("/api/verbindung")
APPKEY_DENY_PATHS.add("/api/verbindung")
DEMO_BLOCK = tuple(DEMO_BLOCK) + ("/api/verbindung",)     # wraps: DEMO_BLOCK (like /api/wifi: the demo switches nothing)
# Zustand, Rückfragen und Karten des Pi-Fensters stehen als Programmtext in der Zusatz-ZIP (Platz in der Hauptdatei). Ohne ZIP: die Seite meldet
# «Zusatzdaten fehlen», das Pi-Fenster zeigt die bisherigen Zeilen und fragt vor jedem Wechsel mit einem kurzen Satz (cn_tk_ask).
CN_PY = r'''CN_OWN_IP = "10.42.0.1"
CN_MODES = {"auto": ("Automatic", "known networks, otherwise own Wi-Fi"), "hotspot": ("Own Wi-Fi at boot", "own Wi-Fi at every start"),
            "client": ("Only known networks", "known networks, never the own Wi-Fi")}


def cn_addr():
    """the address by name: the same in every network (as in the sketch, without «/» at the end)"""
    import socket
    return "%s://%s.local:%s" % ("https" if WEB_OPTS.get("https") else "http", socket.gethostname(), CFG["web_port"])


def cn_own_addr():
    return page_address(CN_OWN_IP).rstrip("/")


def cn_way():
    """(way "phone" | "wifi" | "own" | "", name of the joined Wi-Fi or "", USB phone ready, own Wi-Fi on)"""
    w, hs, te = STATE.get("wifi") or {}, STATE.get("hotspot") or {}, STATE.get("tether") or {}
    own, usb = bool(hs.get("on")), bool(te.get("on") and te.get("ready"))
    joined = bool(w.get("connected")) and not w.get("ap")
    ssid = str(w.get("ssid") or "?") if joined else ""
    phone = str(CFG.get("hs_prefer_ssid") or "")
    way = "phone" if usb or (joined and phone and ssid == phone) else "wifi" if joined else "own" if own else ""
    return way, ssid, usb, own


def _cn_signal(w, L):
    p = int(w.get("pct") or 0)
    return trf("Signal good, {p} %" if p >= 70 else "Signal fair, {p} %" if p >= 50 else "Signal weak, {p} %", L, p=p)


def cn_view(lang=None):
    """everything the page and the Pi window show, in sentences of the language; no password"""
    L = norm_lang(lang or CFG.get("lang"))
    way, ssid, usb, own = cn_way()
    w, hs, te, net = STATE.get("wifi") or {}, STATE.get("hotspot") or {}, STATE.get("tether") or {}, STATE.get("net") or {}
    on, busy = net.get("online"), bool(WIFI.get("busy") or WIFI.get("hs_busy"))
    name, phone = str(CFG.get("hotspot_ssid") or "MoveEye"), str(CFG.get("hs_prefer_ssid") or "")
    nm = hs.get("available") is not False
    # the sentence on top
    if way == "phone" and usb:
        say = tr("MoveEye has internet from the phone over the USB cable." if on is not False else "The phone is on the USB cable, but there is no internet.", L)
    elif way in ("wifi", "phone"):
        say = trf("MoveEye is in the Wi-Fi «{n}» and has internet." if on else "MoveEye is in the Wi-Fi «{n}», but has no internet." if on is False
                  else "MoveEye is in the Wi-Fi «{n}».", L, n=ssid)
    elif way == "own":
        say = trf("MoveEye makes its own Wi-Fi «{n}» and has internet." if on else "MoveEye makes its own Wi-Fi «{n}», without internet.", L, n=name)
    else:
        say = tr("No Wi-Fi, internet works." if on else "MoveEye is in no network.", L)
    dot = "ok" if on else ("mid" if way else "bad")
    # 1. Wi-Fi
    k1 = {"id": "wifi", "on": way == "wifi", "pill": tr("active" if way == "wifi" else "connected" if ssid and ssid != phone else "not joined", L),
          "txt": "«%s» · %s" % (ssid, _cn_signal(w, L)) if ssid and ssid != phone else tr("not connected with a Wi-Fi", L)}
    # 2. phone hotspot
    h = hspref_state(); st = h["state"] if h["on"] else "off"
    seen = {n.get("ssid") for n in WIFI.get("scan") or []} if time.time() - float(WIFI.get("scan_time") or 0) < 120 else None
    if way == "phone":
        near, pill = None, "active"
    elif not phone:
        near, pill = False, "not chosen"
    elif st == HSP_AWAY or (st == "off" and seen is not None and phone not in seen):
        near, pill = False, "not in range"
    elif st.startswith(("found", "waiting")) or (seen is not None and phone in seen):
        near, pill = True, "in range"
    else:
        near, pill = None, "saved"
    say2 = ""
    if te.get("on") and not te.get("ready"):
        say2 = tr("phone found, connecting …", L) + " (" + str(te.get("iface") or "") + ")"
    elif h["on"] and phone and st not in ("off", HSP_OK, HSP_AWAY):
        say2 = trf(st, L, n=h["n"])
    k2 = {"id": "phone", "on": way == "phone", "pill": tr(pill, L), "ssid": phone, "auto": bool(h["on"]), "st": say2,
          "txt": (tr("USB cable", L) + " · " + str(te.get("kind") or "") + (" · «%s» · %s" % (ssid, _cn_signal(w, L)) if ssid else "")) if usb
          else "«%s» · %s" % (ssid, _cn_signal(w, L)) if way == "phone"
          else ("«%s» · " % phone if phone else "") + tr("internet from the phone, also over the USB cable", L),
          "go": bool(phone and near is not False and way != "phone" and not busy and nm)}
    # 3. own Wi-Fi
    n = int(hs.get("clients") or 0)
    k3 = {"id": "own", "on": way == "own", "pill": tr("switching …" if WIFI.get("hs_busy") else "active" if way == "own" else "on" if own else "off", L), "is": own,
          "txt": tr("needs NetworkManager (Raspberry Pi OS Bookworm or newer)", L) if not nm else
          "«%s» · " % name + (trf("{n} device connected" if n == 1 else "{n} devices connected", L, n=n) if own
                              else tr("the phone connects directly, also without internet", L)),
          "st": tr_err(str(WIFI.get("hs_msg") or ""), L) if WIFI.get("hs_msg") else "", "go": bool(nm and not busy)}
    mode = str(CFG.get("net_mode") or "auto"); mode = mode if mode in CN_MODES else "auto"
    ads = len(DUAL.get("adapters") or [])
    g_ = WGUARD.get("state") or "off"
    return {"ok": True, "way": way, "say": say, "dot": dot, "cards": [k1, k2, k3], "busy": busy, "addr": cn_own_addr() if way == "own" else cn_addr(),
            "mode": mode, "mode_txt": tr(CN_MODES[mode][1], L), "netauto": str(STATE.get("netauto") or ""),
            "paused": bool(mode == "auto" and NETAUTO.get("paused")), "wait": CFG.get("auto_wait"), "retry": CFG.get("auto_retry"),
            "guard": tr({"listening": "listening", "off": "off"}.get(g_, "not possible"), L) if CFG.get("wifi_guard") else tr("off", L),
            "ads": tr("one Wi-Fi adapter", L) if ads < 2 else trf("{n} Wi-Fi adapters", L, n=ads), "job": WIFI.get("job") or "", "job_ok": WIFI.get("job_ok")}


# ---- the questions -----------------------------------------------------------------------------------------------------------------
CN_KINDS = ("connect", "own_on", "own_off", "mode", "prefer", "repeater_on", "repeater_off", "swap_on", "swap_off", "forget")


def cn_ask(kind, value="", lang=None):
    """the question before a change: what happens, how to get in again, and only what MoveEye really does by itself afterwards.
    -> {ic, title, bold, text, pw, addr, tail, go, plain} or None"""
    L = norm_lang(lang or CFG.get("lang")); value = str(value or "")[:64]
    T = lambda s, **kw: trf(s, L, **kw)
    way, ssid, _usb, own = cn_way()
    name = str(CFG.get("hotspot_ssid") or "MoveEye")
    q = {"ic": "📶", "bold": T("You could lose the connection to MoveEye."), "text": T("Afterwards: bring the phone into the same network and open this address:"),
         "pw": "", "addr": cn_addr(), "tail": "", "go": T("Switch")}
    how_own = lambda: q.update(text=T("How to get in again: connect the phone to «{n}» and open this address:", n=name), pw=hotspot_password(), addr=cn_own_addr())
    if kind == "connect" and value:
        q["title"] = T("Switch to «{n}»?", n=value)
        q["tail"] = (T("If it does not work, MoveEye goes back to «{n}» after about a minute.", n=ssid) if ssid and ssid not in (value, "?") else
                     T("If it does not work, MoveEye switches its own Wi-Fi on again.") if own else
                     T("There is no network to go back to: if it does not work, MoveEye has no Wi-Fi."))
    elif kind == "own_on":
        q.update(ic="📡", title=T("Switch the own Wi-Fi on?"), go=T("Switch on")); how_own()
        q["tail"] = T("MoveEye does not surely switch back by itself. To go back, open this page again and tap «Switch off».")
    elif kind == "own_off":
        q.update(ic="📡", title=T("Switch the own Wi-Fi off?"), go=T("Switch off"))
        q["tail"] = T("MoveEye then looks for the known networks. If none is near, you cannot reach it: it does not surely switch the own Wi-Fi on again by itself.")
    elif kind == "mode" and value in CN_MODES:
        q.update(ic="🔄", title=T("When no network is there: «{n}»?", n=T(CN_MODES[value][0])), go=T("Take over"))
        if value == "client":
            q["tail"] = T("MoveEye then never switches its own Wi-Fi on by itself. If no known network is near, you cannot reach it.")
        else:
            how_own()
            q["tail"] = T("Without a known network MoveEye switches its own Wi-Fi on by itself. In it, MoveEye looks for known networks now and then, when no device is connected."
                          if value == "auto" else "MoveEye switches its own Wi-Fi on at every start and does not go back to a known network by itself.")
    elif kind == "prefer" and value:
        q.update(ic="📱", title=T("Switch to «{n}» by itself?", n=value), go=T("Switch on"))
        q["tail"] = T("MoveEye switches as soon as «{n}» is in range, not during an alarm and not while a device is connected to the own Wi-Fi. If it does not work, it goes back.", n=value)
    elif kind == "repeater_on":
        q.update(ic="🔌", title=T("Switch the repeater on?"), go=T("Switch on")); how_own()
        q["tail"] = T("One adapter then makes the own Wi-Fi, the other one gets the internet. If there is no connection after 2½ minutes, MoveEye switches the repeater off again.")
    elif kind == "repeater_off":
        q.update(ic="🔌", title=T("Switch the repeater off?"), go=T("Switch off"))
        if own:
            how_own()
        q["tail"] = T("The own Wi-Fi goes on with one adapter and may have no internet. MoveEye does not switch the repeater on again by itself." if own else
                      "MoveEye does not switch the repeater on again by itself.")
    elif kind in ("swap_on", "swap_off"):
        q.update(ic="🔌", title=T("Get the internet over the USB stick?" if kind == "swap_on" else "No longer get the internet over the USB stick?"))
        if own:
            how_own()
        q["tail"] = T("The two adapters change their tasks, this interrupts the connection for a moment. MoveEye does not switch back by itself.")
    elif kind == "forget" and value:
        q.update(title=T("Forget «{n}»?", n=value), go=T("Forget"))
        if value == ssid:
            q["tail"] = T("MoveEye is connected with it right now and does not go back to it by itself.")
        else:
            q.update(bold="", text=T("MoveEye then does not connect with it any more by itself. For a new connection you need the password again."), addr="")
    else:
        return None
    q["plain"] = "\n\n".join(x for x in (q["title"], q["bold"], q["text"] + ("\n" + q["addr"] if q["addr"] else "")
                                         + ("\n" + T("Password") + ": " + q["pw"] if q["pw"] else ""), q["tail"]) if x)
    return q


def cn_resume():
    """the automatic pauses after switching by hand (160) - on again, without choosing the mode once more"""
    NETAUTO["paused"] = False
    HSPREF.update(hand=-1e9, tick=0.0)
    log_event("sys", "Network automatic switched on again")


# ---- Pi window: the sentence, the three ways, the automatic (called by cn_tk_top) ---------------------------------------------------
def cn_tk_phone(app):
    n = str(CFG.get("hs_prefer_ssid") or "")
    if n and cn_tk_ask(app, "connect", n):
        ok, err = wifi_connect(n, "", True)
        app.wf_msg.config(text="" if ok else "⚠ " + tr_err(err))


def cn_tk_fill(app, parent):
    import tkinter as tk
    from tkinter import ttk
    say = ttk.Label(parent, text="", wraplength=330, justify="left"); say.pack(anchor="w", pady=(4, 2))
    ttk.Label(parent, text=tr("Way into the network"), style="Mut.TLabel").pack(anchor="w", pady=(4, 0))
    box = {}
    for kid, nm in (("wifi", "Wi-Fi"), ("phone", "Phone hotspot"), ("own", "Own Wi-Fi")):
        f = tk.Frame(parent, bg=C["panel"], highlightthickness=2, highlightbackground=C["line"], padx=8, pady=6); f.pack(fill="x", pady=(4, 0))
        hd = tk.Label(f, text=tr(nm), bg=C["panel"], fg=C["txt"], font=("DejaVu Sans", 10, "bold"), anchor="w"); hd.pack(fill="x")
        tx = ttk.Label(f, text="", style="Mut.TLabel", wraplength=310, justify="left"); tx.pack(anchor="w")
        bt = None
        if kid == "phone":
            bt = ttk.Button(f, text=tr("Switch now"), command=lambda: cn_tk_phone(app))
        elif kid == "own":
            bt = ttk.Button(f, text=tr("Switch on"), command=lambda: cn_tk_own(app, not (STATE.get("hotspot") or {}).get("on")))
        if bt:
            bt.pack(fill="x", pady=(4, 0))
        box[kid] = (f, hd, tx, bt, nm)
    auto = ttk.Label(parent, text="", style="Mut.TLabel", wraplength=330, justify="left"); auto.pack(anchor="w", pady=(6, 0))
    res = ttk.Button(parent, text=tr("Switch on again"), command=lambda: (cn_resume(), paint(False)))
    ttk.Button(parent, text=tr("Guard and tests (browser)"), command=lambda: app._open_page("/settings/verbindung")).pack(fill="x", pady=(6, 0))

    def paint(again=True):
        if not say.winfo_exists():
            return
        v = cn_view()
        say.config(text=v["say"])
        for k in v["cards"]:
            f, hd, tx, bt, nm = box[k["id"]]
            f.config(highlightbackground=C["acc"] if k["on"] else C["line"])
            hd.config(text=tr(nm) + " · " + k["pill"])
            tx.config(text=k["txt"] + ("\n" + k["st"] if k.get("st") else "") + ("\n" + v["addr"] if k["on"] else ""))
            if bt:
                bt.config(state="normal" if k["go"] else "disabled")
                if k["id"] == "own":
                    bt.config(text=tr("Switch off" if k["is"] else "Switch on"))
        auto.config(text=tr("When no network is there") + ": " + v["mode_txt"] + ("\n" + tr("The automatic pauses because you switched by hand.") if v["paused"] else ""))
        if v["paused"]:
            res.pack(fill="x", pady=(2, 0), after=auto)
        else:
            res.pack_forget()
        if again:
            say.after(2000, paint)
    paint()
'''
zd_exec(CN_PY and "\n" * 25 + CN_PY, "639zzzzzzzzzzzzzzx_verbindung.py")   # the line numbers are those of this file


# ---- web ----------------------------------------------------------------------------------------------------------------------------
def _cn_routes(app, reply, body):              # + /settings/verbindung (one level below /settings: opens in the shared shell), /api/verbindung
    from flask import request, Response

    @app.route("/settings/verbindung")
    def connection_page():
        return Response(render_page(CN_PAGE, "settings"), mimetype="text/html", headers={"Cache-Control": "no-store"})

    @app.route("/api/verbindung", methods=["GET", "POST"])
    def api_connection():
        if "cn_view" not in globals():                          # no zip: the page itself says so
            return reply({"ok": False, "error": tr_err("not available", norm_lang(request.args.get("lang")))}, 503)
        if request.method == "GET":
            return reply(cn_view(request.args.get("lang")))
        d = body(); a = d.get("action"); L = norm_lang(d.get("lang"))
        if a == "ask":
            q = cn_ask(d.get("kind"), d.get("value"), L)
            return reply({"ok": True, "ask": q} if q else {"ok": False, "error": tr_err("unknown action", L)}, 200 if q else 400)
        if a == "own":
            return reply({"ok": True, "ssid": CFG["hotspot_ssid"], "password": hotspot_password()})
        if a == "resume":
            cn_resume()
            return reply(cn_view(L))
        return reply({"ok": False, "error": tr_err("unknown action", L)}, 400)


ROUTE_HOOKS.append(_cn_routes)


def _ra_cn(role, path, method, d, perms=None):   # who may not see /api/wifi does not see this page
    if path in ("/settings/verbindung", "/api/verbindung"):
        return role_allows(role, "/api/wifi", method, d, perms)
    return ROLE_NEXT


ROLE_HOOKS.append(_ra_cn)

_HX_CN = {
    "active": ("aktiv", "actif", "attivo", "activ"),
    "connected": ("verbunden", "connecté", "connesso", "collià"),
    "not joined": ("nicht verbunden", "pas connecté", "non connesso", "betg collià"),
    "not connected with a Wi-Fi": ("mit keinem WLAN verbunden", "connecté à aucun Wi-Fi", "non connesso a nessun Wi-Fi", "collià cun nagin WLAN"),
    "not chosen": ("nicht gewählt", "pas choisi", "non scelto", "betg tschernì"),
    "in range": ("in Reichweite", "à portée", "a portata", "en la portada"),
    "Signal good, {p} %": ("Signal gut, {p} %", "Signal bon, {p} %", "Segnale buono, {p} %", "Signal bun, {p} %"),
    "Signal fair, {p} %": ("Signal mittel, {p} %", "Signal moyen, {p} %", "Segnale medio, {p} %", "Signal mesaun, {p} %"),
    "Signal weak, {p} %": ("Signal schwach, {p} %", "Signal faible, {p} %", "Segnale debole, {p} %", "Signal flaivel, {p} %"),
    "MoveEye is in the Wi-Fi «{n}» and has internet.": ("MoveEye ist im WLAN «{n}» und hat Internet.", "MoveEye est dans le Wi-Fi «{n}» et a Internet.",
                                                        "MoveEye è nel Wi-Fi «{n}» e ha Internet.", "MoveEye è en il WLAN «{n}» ed ha internet."),
    "MoveEye is in the Wi-Fi «{n}», but has no internet.": ("MoveEye ist im WLAN «{n}», hat aber kein Internet.", "MoveEye est dans le Wi-Fi «{n}», mais n’a pas Internet.",
                                                            "MoveEye è nel Wi-Fi «{n}», ma non ha Internet.", "MoveEye è en il WLAN «{n}», ma n’ha nagin internet."),
    "MoveEye is in the Wi-Fi «{n}».": ("MoveEye ist im WLAN «{n}».", "MoveEye est dans le Wi-Fi «{n}».", "MoveEye è nel Wi-Fi «{n}».", "MoveEye è en il WLAN «{n}»."),
    "MoveEye has internet from the phone over the USB cable.": ("MoveEye hat Internet vom Handy per USB-Kabel.", "MoveEye a Internet du portable par câble USB.",
                                                                "MoveEye ha Internet dal cellulare via cavo USB.", "MoveEye ha internet dal telefonin sur il cabel USB."),
    "The phone is on the USB cable, but there is no internet.": ("Das Handy hängt am USB-Kabel, aber es gibt kein Internet.", "Le portable est relié par câble USB, mais il n’y a pas Internet.",
                                                                 "Il cellulare è collegato via cavo USB, ma non c’è Internet.", "Il telefonin è vi dal cabel USB, ma i na dat nagin internet."),
    "MoveEye makes its own Wi-Fi «{n}» and has internet.": ("MoveEye macht sein eigenes WLAN «{n}» und hat Internet.", "MoveEye crée son propre Wi-Fi «{n}» et a Internet.",
                                                            "MoveEye crea il proprio Wi-Fi «{n}» e ha Internet.", "MoveEye fa ses agen WLAN «{n}» ed ha internet."),
    "MoveEye makes its own Wi-Fi «{n}», without internet.": ("MoveEye macht sein eigenes WLAN «{n}», ohne Internet.", "MoveEye crée son propre Wi-Fi «{n}», sans Internet.",
                                                             "MoveEye crea il proprio Wi-Fi «{n}», senza Internet.", "MoveEye fa ses agen WLAN «{n}», senza internet."),
    "No Wi-Fi, internet works.": ("Kein WLAN, Internet geht.", "Pas de Wi-Fi, Internet fonctionne.", "Nessun Wi-Fi, Internet funziona.", "Nagin WLAN, internet va."),
    "MoveEye is in no network.": ("MoveEye ist in keinem Netz.", "MoveEye n’est dans aucun réseau.", "MoveEye non è in nessuna rete.", "MoveEye n’è en nagina rait."),
    "Way into the network": ("Weg ins Netz", "Chemin vers le réseau", "Via verso la rete", "Via en la rait"),
    "Phone hotspot": ("Handy-Hotspot", "Point d’accès du portable", "Hotspot del cellulare", "Hotspot dal telefonin"),
    "Address of this page": ("Adresse dieser Seite", "Adresse de cette page", "Indirizzo di questa pagina", "Adressa da questa pagina"),
    "Show as QR code": ("Als QR-Code zeigen", "Afficher en code QR", "Mostra come codice QR", "Mussar sco code QR"),
    "Choose another network": ("Anderes Netz wählen", "Choisir un autre réseau", "Scegli un’altra rete", "Tscherner in’autra rait"),
    "USB cable": ("USB-Kabel", "Câble USB", "Cavo USB", "Cabel USB"),
    "internet from the phone, also over the USB cable": ("Internet vom Handy, auch per USB-Kabel", "Internet du portable, aussi par câble USB",
                                                         "Internet dal cellulare, anche via cavo USB", "Internet dal telefonin, er sur il cabel USB"),
    "Switch by itself as soon as it is there": ("Von selbst wechseln, sobald er da ist", "Changer tout seul dès qu’il est là", "Cambiare da solo appena c’è",
                                                "Midar da sez uschespert ch’el è qua"),
    "Change hotspot": ("Hotspot ändern", "Changer de point d’accès", "Cambia hotspot", "Midar il hotspot"),
    "Switch now": ("Jetzt wechseln", "Changer maintenant", "Cambia ora", "Midar ussa"),
    "{n} device connected": ("{n} Gerät verbunden", "{n} appareil connecté", "{n} dispositivo connesso", "{n} apparat collià"),
    "{n} devices connected": ("{n} Geräte verbunden", "{n} appareils connectés", "{n} dispositivi connessi", "{n} apparats collads"),
    "the phone connects directly, also without internet": ("das Handy verbindet sich direkt, auch ohne Internet", "le portable se connecte directement, même sans Internet",
                                                           "il cellulare si collega direttamente, anche senza Internet", "il telefonin sa collia directamain, er senza internet"),
    "Name and password": ("Name und Passwort", "Nom et mot de passe", "Nome e password", "Num e pled-clav"),
    "When no network is there": ("Wenn kein Netz da ist", "S’il n’y a pas de réseau", "Se non c’è rete", "Sch’i na dat nagina rait"),
    "known networks, otherwise own Wi-Fi": ("bekannte Netze, sonst eigenes WLAN", "réseaux connus, sinon propre Wi-Fi", "reti conosciute, altrimenti Wi-Fi proprio",
                                            "raits enconuschentas, uschiglio agen WLAN"),
    "own Wi-Fi at every start": ("eigenes WLAN bei jedem Start", "propre Wi-Fi à chaque démarrage", "Wi-Fi proprio a ogni avvio", "agen WLAN tar mintga avviament"),
    "known networks, never the own Wi-Fi": ("bekannte Netze, nie das eigene WLAN", "réseaux connus, jamais le propre Wi-Fi", "reti conosciute, mai il Wi-Fi proprio",
                                            "raits enconuschentas, mai l’agen WLAN"),
    "The automatic pauses because you switched by hand.": ("Die Automatik macht Pause, weil du von Hand umgeschaltet hast.", "L’automatisme est en pause, car tu as changé à la main.",
                                                           "L’automatismo è in pausa perché hai cambiato a mano.", "L’automatica fa pausa, perquai che ti has midà a maun."),
    "Switch on again": ("Wieder einschalten", "Réactiver", "Riattiva", "Puspè activar"),
    "Guard and tests": ("Wächter und Tests", "Surveillance et tests", "Guardia e test", "Guardian e tests"),
    "reports jamming attacks on the Wi-Fi": ("meldet Störangriffe auf das WLAN", "signale les attaques de brouillage du Wi-Fi", "segnala gli attacchi di disturbo al Wi-Fi",
                                             "annunzia attatgas da disturbi sin il WLAN"),
    "Tests": ("Tests", "Tests", "Test", "Tests"),
    "Internet, Wi-Fi around, network check": ("Internet, WLAN-Umgebung, Netz-Check", "Internet, Wi-Fi alentour, contrôle réseau", "Internet, Wi-Fi vicini, controllo rete",
                                              "Internet, WLAN enturn, controlla da la rait"),
    "Adapters and repeater": ("Adapter und Repeater", "Adaptateurs et répéteur", "Adattatori e ripetitore", "Adapters e repeater"),
    "one Wi-Fi adapter": ("ein WLAN-Adapter", "un adaptateur Wi-Fi", "un adattatore Wi-Fi", "in adapter WLAN"),
    "{n} Wi-Fi adapters": ("{n} WLAN-Adapter", "{n} adaptateurs Wi-Fi", "{n} adattatori Wi-Fi", "{n} adapters WLAN"),
    "reach MoveEye from anywhere": ("von unterwegs auf MoveEye", "accéder à MoveEye en déplacement", "MoveEye anche fuori casa", "sin MoveEye en viadi"),
    "Signal of the last 5 minutes": ("Signal der letzten 5 Minuten", "Signal des 5 dernières minutes", "Segnale degli ultimi 5 minuti", "Signal da las ultimas 5 minutas"),
    "Network check of the players": ("Netz-Check der Mitspieler", "Contrôle réseau des joueurs", "Controllo rete dei giocatori", "Check da la rait dals giugaders"),
    "Message when MoveEye joins a network": ("Meldung, wenn MoveEye in ein Netz kommt", "Message quand MoveEye rejoint un réseau", "Messaggio quando MoveEye entra in una rete",
                                             "Messadi, sche MoveEye vegn en ina rait"),
    "Choose one of the saved networks as your phone hotspot. A new one: switch the hotspot of the phone on and save it under «Choose another network».": (
        "Wähle eines der gespeicherten Netze als deinen Handy-Hotspot. Ein neues: den Hotspot am Handy einschalten und unter «Anderes Netz wählen» speichern.",
        "Choisis un des réseaux enregistrés comme point d’accès de ton portable. Un nouveau : activer le point d’accès du portable et l’enregistrer sous «Choisir un autre réseau».",
        "Scegli una delle reti salvate come hotspot del tuo cellulare. Una nuova: attiva l’hotspot del cellulare e salvala in «Scegli un’altra rete».",
        "Tscherna ina da las raits memorisadas sco hotspot da tes telefonin. Ina nova: activar il hotspot dal telefonin e memorisar ella sut «Tscherner in’autra rait»."),
    "no phone hotspot": ("kein Handy-Hotspot", "aucun point d’accès de portable", "nessun hotspot del cellulare", "nagin hotspot dal telefonin"),
    "A new name or password counts from the next time the own Wi-Fi is switched on. Then connect the phone again.": (
        "Ein neuer Name oder ein neues Passwort gilt ab dem nächsten Einschalten des eigenen WLAN. Danach das Handy neu verbinden.",
        "Un nouveau nom ou mot de passe vaut dès la prochaine activation du propre Wi-Fi. Reconnecte ensuite le portable.",
        "Un nuovo nome o una nuova password vale dalla prossima accensione del Wi-Fi proprio. Poi ricollega il cellulare.",
        "In nov num u pled-clav vala a partir da la proxima activaziun da l’agen WLAN. Collia lura danovamain il telefonin."),
    "MoveEye does not answer. This is normal while it changes the network. Open the page in the new network:": (
        "MoveEye antwortet nicht. Das ist normal, während es das Netz wechselt. Öffne die Seite im neuen Netz:",
        "MoveEye ne répond pas. C’est normal pendant le changement de réseau. Ouvre la page dans le nouveau réseau :",
        "MoveEye non risponde. È normale mentre cambia rete. Apri la pagina nella nuova rete:",
        "MoveEye na respunda betg. Quai è normal durant ch’el mida la rait. Avra la pagina en la nova rait:"),
    # the questions
    "Switch": ("Wechseln", "Changer", "Cambia", "Midar"), "Forget": ("Vergessen", "Oublier", "Dimentica", "Emblidar"),
    "Switch to «{n}»?": ("Zu «{n}» wechseln?", "Passer à «{n}» ?", "Passare a «{n}»?", "Midar tar «{n}»?"),
    "You could lose the connection to MoveEye.": ("Du könntest die Verbindung zu MoveEye verlieren.", "Tu pourrais perdre la connexion à MoveEye.",
                                                  "Potresti perdere il collegamento con MoveEye.", "Ti pudessas perder la colliaziun cun MoveEye."),
    "Afterwards: bring the phone into the same network and open this address:": (
        "Danach: Handy ins gleiche Netz bringen und diese Adresse öffnen:", "Ensuite : mettre le portable dans le même réseau et ouvrir cette adresse :",
        "Dopo: porta il cellulare nella stessa rete e apri questo indirizzo:", "Suenter: metter il telefonin en la medema rait ed avrir questa adressa:"),
    "If it does not work, MoveEye goes back to «{n}» after about a minute.": (
        "Klappt der Wechsel nicht, geht MoveEye nach etwa einer Minute zurück zu «{n}».", "Si cela ne marche pas, MoveEye revient à «{n}» après environ une minute.",
        "Se non funziona, MoveEye torna a «{n}» dopo circa un minuto.", "Sche la midada na va betg, returna MoveEye tar «{n}» suenter var ina minuta."),
    "If it does not work, MoveEye switches its own Wi-Fi on again.": (
        "Klappt der Wechsel nicht, schaltet MoveEye sein eigenes WLAN wieder ein.", "Si cela ne marche pas, MoveEye réactive son propre Wi-Fi.",
        "Se non funziona, MoveEye riaccende il proprio Wi-Fi.", "Sche la midada na va betg, activescha MoveEye puspè ses agen WLAN."),
    "There is no network to go back to: if it does not work, MoveEye has no Wi-Fi.": (
        "Es gibt kein Netz zum Zurückgehen: Klappt der Wechsel nicht, hat MoveEye kein WLAN.", "Il n’y a pas de réseau de retour : si cela ne marche pas, MoveEye n’a pas de Wi-Fi.",
        "Non c’è una rete a cui tornare: se non funziona, MoveEye non ha Wi-Fi.", "I na dat nagina rait per returnar: sche la midada na va betg, n’ha MoveEye nagin WLAN."),
    "Switch the own Wi-Fi on?": ("Eigenes WLAN einschalten?", "Activer le propre Wi-Fi ?", "Accendere il Wi-Fi proprio?", "Activar l’agen WLAN?"),
    "Switch the own Wi-Fi off?": ("Eigenes WLAN ausschalten?", "Désactiver le propre Wi-Fi ?", "Spegnere il Wi-Fi proprio?", "Deactivar l’agen WLAN?"),
    "How to get in again: connect the phone to «{n}» and open this address:": (
        "So kommst du wieder hinein: Handy mit «{n}» verbinden und diese Adresse öffnen:", "Pour revenir : connecter le portable à «{n}» et ouvrir cette adresse :",
        "Per rientrare: collega il cellulare a «{n}» e apri questo indirizzo:", "Uschia vegns ti puspè en: colliar il telefonin cun «{n}» ed avrir questa adressa:"),
    "MoveEye does not surely switch back by itself. To go back, open this page again and tap «Switch off».": (
        "MoveEye wechselt nicht sicher von selbst zurück. Zum Zurückwechseln diese Seite wieder öffnen und «Ausschalten» antippen.",
        "MoveEye ne revient pas à coup sûr tout seul. Pour revenir, rouvre cette page et touche «Arrêter».",
        "MoveEye non torna sicuramente indietro da solo. Per tornare, riapri questa pagina e tocca «Spegnere».",
        "MoveEye na returna betg segir da sez. Per returnar, avra puspè questa pagina e tutga «Stizzar»."),
    "MoveEye then looks for the known networks. If none is near, you cannot reach it: it does not surely switch the own Wi-Fi on again by itself.": (
        "MoveEye sucht danach die bekannten Netze. Ist keines in der Nähe, erreichst du es nicht: Es schaltet das eigene WLAN nicht sicher von selbst wieder ein.",
        "MoveEye cherche ensuite les réseaux connus. S’il n’y en a pas à proximité, tu ne peux pas l’atteindre : il ne réactive pas à coup sûr son propre Wi-Fi tout seul.",
        "MoveEye cerca poi le reti conosciute. Se non ce n’è nessuna vicina, non lo raggiungi: non riaccende sicuramente il Wi-Fi proprio da solo.",
        "MoveEye tschertga lura las raits enconuschentas. Sch’i na dat nagina en la vischinanza, na cuntanschas ti betg el: el n’activescha betg segir da sez l’agen WLAN."),
    "When no network is there: «{n}»?": ("Wenn kein Netz da ist: «{n}»?", "S’il n’y a pas de réseau : «{n}» ?", "Se non c’è rete: «{n}»?", "Sch’i na dat nagina rait: «{n}»?"),
    "MoveEye then never switches its own Wi-Fi on by itself. If no known network is near, you cannot reach it.": (
        "MoveEye schaltet sein eigenes WLAN dann nie von selbst ein. Ist kein bekanntes Netz in der Nähe, erreichst du es nicht.",
        "MoveEye n’active alors jamais son propre Wi-Fi tout seul. Sans réseau connu à proximité, tu ne peux pas l’atteindre.",
        "MoveEye non accende allora mai il proprio Wi-Fi da solo. Senza una rete conosciuta vicina non lo raggiungi.",
        "MoveEye n’activescha lura mai da sez ses agen WLAN. Senza ina rait enconuschenta en la vischinanza na cuntanschas ti betg el."),
    "Without a known network MoveEye switches its own Wi-Fi on by itself. In it, MoveEye looks for known networks now and then, when no device is connected.": (
        "Ohne bekanntes Netz schaltet MoveEye sein eigenes WLAN von selbst ein. Darin sucht es ab und zu nach bekannten Netzen, wenn kein Gerät verbunden ist.",
        "Sans réseau connu, MoveEye active tout seul son propre Wi-Fi. Il y cherche de temps en temps les réseaux connus, si aucun appareil n’est connecté.",
        "Senza rete conosciuta MoveEye accende da solo il proprio Wi-Fi. Ogni tanto cerca le reti conosciute, se nessun dispositivo è connesso.",
        "Senza rait enconuschenta activescha MoveEye da sez ses agen WLAN. Mintgatant tschertga el raits enconuschentas, sche nagin apparat n’è collià."),
    "MoveEye switches its own Wi-Fi on at every start and does not go back to a known network by itself.": (
        "MoveEye schaltet sein eigenes WLAN bei jedem Start ein und geht nicht von selbst zurück in ein bekanntes Netz.",
        "MoveEye active son propre Wi-Fi à chaque démarrage et ne revient pas tout seul dans un réseau connu.",
        "MoveEye accende il proprio Wi-Fi a ogni avvio e non torna da solo in una rete conosciuta.",
        "MoveEye activescha ses agen WLAN tar mintga avviament e na returna betg da sez en ina rait enconuschenta."),
    "Switch to «{n}» by itself?": ("Von selbst zu «{n}» wechseln?", "Passer tout seul à «{n}» ?", "Passare da solo a «{n}»?", "Midar da sez tar «{n}»?"),
    "MoveEye switches as soon as «{n}» is in range, not during an alarm and not while a device is connected to the own Wi-Fi. If it does not work, it goes back.": (
        "MoveEye wechselt, sobald «{n}» in Reichweite ist, nicht während eines Alarms und nicht, solange ein Gerät im eigenen WLAN verbunden ist. Klappt es nicht, geht es zurück.",
        "MoveEye change dès que «{n}» est à portée, pas pendant une alarme ni tant qu’un appareil est connecté au propre Wi-Fi. Si cela ne marche pas, il revient.",
        "MoveEye cambia appena «{n}» è a portata, non durante un allarme e non finché un dispositivo è connesso al Wi-Fi proprio. Se non funziona, torna indietro.",
        "MoveEye mida, uschespert che «{n}» è en la portada, betg durant in alarm e betg uschè ditg ch’in apparat è collià cun l’agen WLAN. Sch’i na va betg, returna el."),
    "Switch the repeater on?": ("Repeater einschalten?", "Activer le répéteur ?", "Accendere il ripetitore?", "Activar il repeater?"),
    "Switch the repeater off?": ("Repeater ausschalten?", "Désactiver le répéteur ?", "Spegnere il ripetitore?", "Deactivar il repeater?"),
    "One adapter then makes the own Wi-Fi, the other one gets the internet. If there is no connection after 2½ minutes, MoveEye switches the repeater off again.": (
        "Ein Adapter macht dann das eigene WLAN, der andere holt das Internet. Hat MoveEye nach 2½ Minuten keine Verbindung, schaltet es den Repeater selbst wieder aus.",
        "Un adaptateur crée alors le propre Wi-Fi, l’autre va chercher Internet. Sans connexion après 2½ minutes, MoveEye désactive lui-même le répéteur.",
        "Un adattatore crea allora il Wi-Fi proprio, l’altro prende Internet. Senza connessione dopo 2½ minuti MoveEye spegne da solo il ripetitore.",
        "In adapter fa lura l’agen WLAN, l’auter va per l’internet. Senza colliaziun suenter 2½ minutas deactivescha MoveEye sez puspè il repeater."),
    "The own Wi-Fi goes on with one adapter and may have no internet. MoveEye does not switch the repeater on again by itself.": (
        "Das eigene WLAN läuft mit einem Adapter weiter und hat vielleicht kein Internet. MoveEye schaltet den Repeater nicht von selbst wieder ein.",
        "Le propre Wi-Fi continue avec un adaptateur et n’a peut-être pas Internet. MoveEye ne réactive pas le répéteur tout seul.",
        "Il Wi-Fi proprio continua con un adattatore e forse senza Internet. MoveEye non riaccende il ripetitore da solo.",
        "L’agen WLAN cuntinuescha cun in adapter e n’ha forsa nagin internet. MoveEye n’activescha betg da sez puspè il repeater."),
    "MoveEye does not switch the repeater on again by itself.": ("MoveEye schaltet den Repeater nicht von selbst wieder ein.", "MoveEye ne réactive pas le répéteur tout seul.",
                                                                 "MoveEye non riaccende il ripetitore da solo.", "MoveEye n’activescha betg da sez puspè il repeater."),
    "Get the internet over the USB stick?": ("Internet über den USB-Stick holen?", "Prendre Internet par la clé USB ?", "Prendere Internet dalla chiavetta USB?", "Prender l’internet sur il stick USB?"),
    "No longer get the internet over the USB stick?": ("Internet nicht mehr über den USB-Stick holen?", "Ne plus prendre Internet par la clé USB ?",
                                                       "Non prendere più Internet dalla chiavetta USB?", "Betg pli prender l’internet sur il stick USB?"),
    "The two adapters change their tasks, this interrupts the connection for a moment. MoveEye does not switch back by itself.": (
        "Die zwei Adapter tauschen ihre Aufgabe, das unterbricht die Verbindung kurz. MoveEye wechselt nicht von selbst zurück.",
        "Les deux adaptateurs échangent leur rôle, ce qui coupe brièvement la connexion. MoveEye ne revient pas tout seul.",
        "I due adattatori si scambiano il compito e il collegamento si interrompe per un momento. MoveEye non torna indietro da solo.",
        "Ils dus adapters barattan lur incumbensa, quai interrumpa curtamain la colliaziun. MoveEye na returna betg da sez."),
    "Forget «{n}»?": ("«{n}» vergessen?", "Oublier «{n}» ?", "Dimenticare «{n}»?", "Emblidar «{n}»?"),
    "MoveEye is connected with it right now and does not go back to it by itself.": (
        "MoveEye ist gerade damit verbunden und geht nicht von selbst dorthin zurück.", "MoveEye y est connecté en ce moment et n’y revient pas tout seul.",
        "MoveEye è collegato proprio a questa rete e non vi torna da solo.", "MoveEye è gist collià cun ella e na returna betg da sez."),
    "MoveEye then does not connect with it any more by itself. For a new connection you need the password again.": (
        "MoveEye verbindet sich dann nicht mehr von selbst damit. Für eine neue Verbindung brauchst du das Passwort wieder.",
        "MoveEye ne s’y connecte alors plus tout seul. Pour une nouvelle connexion, il faut de nouveau le mot de passe.",
        "MoveEye non vi si collega più da solo. Per un nuovo collegamento serve di nuovo la password.",
        "MoveEye na sa collia lura betg pli da sez cun ella. Per ina nova colliaziun dovras ti puspè il pled-clav."),
    "Guard and tests (browser)": ("Wächter und Tests (Browser)", "Surveillance et tests (navigateur)", "Guardia e test (browser)", "Guardian e tests (navigatur)"),
}
hx_register(_HX_CN)
# German texts that only stood in the scripts of 530 / 460 until now (French, Italian and Romansh have them in TRX)
_CN_DE = {
    "As soon as it is in range, MoveEye switches to it by itself (checks every 30 s) - also from the own Wi-Fi or another network. Not during an alarm and not while a device is connected to the own Wi-Fi.": "Sobald er in Reichweite ist, wechselt MoveEye von selbst hin (prüft alle 30 s) – auch aus dem eigenen WLAN oder einem anderen Netz. Nicht während eines Alarms und nicht, solange ein Gerät mit dem eigenen WLAN verbunden ist.",
    "(or the address from the push message).": "(oder mit der Adresse aus der Push-Nachricht).",
    "Alarm from": "Alarm ab",
    "Alarm on Wi-Fi jamming (deauthentication attack)": "Alarm bei WLAN-Störung (Trennungs-Angriff)",
    "Best channel for the own Wi-Fi": "Bester Kanal fürs eigene WLAN",
    "Built in": "Eingebaut",
    "Connected with": "Verbunden mit",
    "Count devices nearby (anonymous, nothing is stored)": "Geräte in der Nähe zählen (anonym, nichts wird gespeichert)",
    "Disconnect frames last minute": "Trennungs-Meldungen letzte Minute",
    "Internet from the phone (USB cable)": "Internet vom Handy (USB-Kabel)",
    "Internet over the USB stick (better antenna)": "Internet über den USB-Stick (bessere Antenne)",
    "Network name (SSID)": "Netzname (SSID)",
    "No internet for devices": "Kein Internet für Geräte",
    "Only one Wi-Fi adapter": "Nur ein WLAN-Adapter",
    "Other / hidden network …": "Anderes / verstecktes Netz …",
    "Page address": "Adresse dieser Seite",
    "Password (empty = keep the saved one)": "Passwort (leer = gespeichertes behalten)",
    "Ping": "Ping",
    "Plug in a USB Wi-Fi stick: then the Pi makes its own Wi-Fi and gets the internet from another network at the same time.": "Steck einen USB-WLAN-Stick ein: dann macht der Pi sein eigenes WLAN und holt gleichzeitig das Internet aus einem anderen Netz.",
    "Press 'Search networks'. Switch on the hotspot of the phone first.": "Auf «Netze suchen» tippen. Vorher den Hotspot am Handy einschalten.",
    "Push message when the internet was gone": "Push-Meldung, wenn das Internet weg war",
    "Recognise my marked devices by listening (Am I at home?)": "Meine markierten Geräte durch Mithören erkennen (Bin ich zu Hause?)",
    "Repeater on": "Repeater aktiv",
    "Saved networks": "Gespeicherte Netze",
    "Search again": "Neu suchen",
    "Second adapter not in use": "Zweiter Adapter nicht in Gebrauch",
    "Shows the Wi-Fi networks nearby and the best channel for the own Wi-Fi (hotspot).": "Zeigt die WLANs in der Nähe und den besten Kanal für das eigene WLAN (Hotspot).",
    "Signal of the internet adapter (4 hours)": "Signal des Internet-Adapters (4 Stunden)",
    "The Pi is connected with this network.": "Der Pi ist mit diesem Netz verbunden.",
    "Two adapters in use": "Zwei Adapter in Betrieb",
    "Use a second adapter (repeater)": "Zweiten Adapter verwenden (Repeater)",
    "Wi-Fi management is not available on this system (NetworkManager or wpa_supplicant missing).": "WLAN-Verwaltung ist auf diesem System nicht verfügbar (NetworkManager oder wpa_supplicant fehlt).",
    "against your networks": "gegen deine Netze",
    "automatic paused (switched by hand) - choose «Automatic» again to resume": "Automatik pausiert (von Hand geschaltet) - «Automatik» erneut wählen zum Fortsetzen",
    "back on": "zurück im Netz",
    "connected to": "verbunden mit",
    "connected with": "verbunden mit",
    "connecting to": "verbinde mit",
    "connection unstable": "Verbindung unstabil",
    "devices nearby": "Geräte in der Nähe",
    "disconnect frames per minute": "Trennungs-Meldungen pro Minute",
    "guard-note": "Hört mit einem passenden USB-Stick mit, ob jemand das WLAN stört (Trennungs-Angriff, wie ihn Einbrecher gegen WLAN-Kameras benutzen).",
    "in total": "insgesamt",
    "internet": "Internet",
    "needs NetworkManager (Raspberry Pi OS Bookworm or newer)": "braucht NetworkManager (Raspberry Pi OS Bookworm oder neuer)",
    "no auto connect": "nicht automatisch",
    "no known network - own Wi-Fi in": "kein bekanntes Netz - eigenes WLAN in",
    "no networks found": "keine Netze gefunden",
    "or": "oder",
    "own Wi-Fi": "eigenes WLAN",
    "own Wi-Fi on - next search for known networks in": "eigenes WLAN an - nächste Suche nach bekannten Netzen in",
    "own Wi-Fi on - search postponed (a device is connected)": "eigenes WLAN an - Suche verschoben (ein Gerät ist verbunden)",
    "phone found, connecting …": "Handy gefunden, verbinde …",
    "prefer this network (before other known networks)": "dieses Netz bevorzugen (vor anderen bekannten Netzen)",
    "preferred": "bevorzugt",
    "show password": "Passwort zeigen",
    "speed-warn": "Braucht etwa 6 MB Daten – bei einem Handy-Abo mit wenig Volumen nur selten starten.",
    "tether-hint": "Handy per USB-Kabel anschliessen. Android: Einstellungen → Hotspot & Tethering → «USB-Tethering». iPhone: «Persönlicher Hotspot» einschalten und «Vertrauen» antippen. MoveEye verbindet von selbst – auch das eigene WLAN (Spiel-Netz) bekommt dann Internet.",
    "the own Wi-Fi gets this internet too": "das eigene WLAN bekommt dieses Internet auch",
    "weak: put the stick higher or nearer, use a USB extension cable": "schwach: Stick höher oder näher hinstellen, USB-Verlängerung benutzen",
    "with": "mit",
    "Wi-Fi adapters and repeater": "WLAN-Adapter und Repeater",
    "Swap: the USB stick makes the own Wi-Fi": "Tauschen: der USB-Stick macht das eigene WLAN",
    "Wi-Fi guard": "WLAN-Wächter",
    "Own Wi-Fi": "Eigenes WLAN",
    "off": "aus",
    "not connected": "nicht verbunden",
    "no internet": "kein Internet",
    "Listening": "Mithören",
    "listening": "hört mit",
    "error": "Fehler",
    "no internet for this device": "kein Internet für dieses Gerät",
    "only one Wi-Fi adapter": "nur ein WLAN-Adapter",
    "needs NetworkManager": "braucht NetworkManager",
    "very good: own Wi-Fi, 5 GHz and listening (monitor) work": "sehr gut: eigenes WLAN, 5 GHz und Mithören gehen",
    "good: 5 GHz and listening (monitor) work": "gut: 5 GHz und Mithören gehen",
    "simple stick: only 2.4 GHz": "einfacher Stick: nur 2,4 GHz",
    "only 2.4 GHz, listening (monitor) works": "nur 2,4 GHz, Mithören geht",
    "simple driver: no own Wi-Fi, no listening": "einfacher Treiber: kein eigenes WLAN, kein Mithören",
    "simple driver: no listening": "einfacher Treiber: kein Mithören",
    "listening (monitor) mostly not possible": "Mithören meist nicht möglich",
    "only 2.4 GHz": "nur 2,4 GHz",
    "extra driver needed": "braucht Zusatz-Treiber",
    "no Wi-Fi adapter here can listen (monitor mode) - e.g. a stick with MediaTek MT7612U / MT7921AU": "kein Adapter hier kann mithören (Monitor-Modus) – z. B. ein Stick mit MediaTek MT7612U / MT7921AU",
    "repeater switched off again: no connection to a network": "Repeater wieder ausgeschaltet: keine Verbindung zu einem Netz"
}
for _k, _v in _CN_DE.items():
    DE.setdefault(_k, _v)
DE.setdefault("You could lose the connection to MoveEye.", "Du könntest die Verbindung zu MoveEye verlieren.")      # also without the zip (cn_tk_ask)
CN_EN = {
    "guard-note": "Listens with a suitable USB stick whether somebody jams the Wi-Fi (disconnect attack, as burglars use it against Wi-Fi cameras).",
    "speed-warn": "Needs about 6 MB of data - with a small mobile plan start it only rarely.",
    "tether-hint": "Connect a phone with the USB cable. Android: Settings → Hotspot & tethering → «USB tethering». iPhone: switch «Personal Hotspot» on and tap «Trust». MoveEye connects by itself - the own Wi-Fi (game network) gets internet too."
}

# ---- the page (moved here: the Wi-Fi card of 530 / 639zzzzy, guard, adapters, internet test and Wi-Fi around of 460) ------------------------
CN_PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="referrer" content="no-referrer">
<title>MoveEye - Connection</title>
<style>
/*BASECSS*/
.cn-back{display:inline-flex;align-items:center;min-height:40px;text-decoration:none;color:var(--acc);font-weight:600}
.cn-say{display:flex;gap:12px;align-items:center;margin:6px 6px 0;font-size:18px;font-weight:600;line-height:1.3;overflow-wrap:anywhere}
.cn-say>i{flex:none;width:12px;height:12px;border-radius:50%;background:var(--red)}.cn-say>i.ok{background:var(--grn)}.cn-say>i.mid{background:var(--yel)}
.cn-job{margin:8px 6px 0;font-size:14px;line-height:1.35;color:var(--mut);overflow-wrap:anywhere}.cn-job.bad{color:var(--red)}.cn-job.ok{color:var(--grn)}.cn-job:empty{display:none}
:is(#ui,.ui) .cn-k{background:var(--u-s);border:2.5px solid var(--line);border-radius:18px;padding:14px;margin-top:10px}
html.mw-apple:not(.sxnight) :is(#ui,.ui) .cn-k{border-color:transparent}
:is(#ui,.ui) .cn-k.on,html.mw-apple:not(.sxnight) :is(#ui,.ui) .cn-k.on{border-color:var(--u-sel)}
.cn-kh{display:flex;align-items:center;gap:11px}.cn-kh>b{flex:1;min-width:0;font-size:18px;font-weight:600;overflow-wrap:anywhere}
.cn-p{flex:none;max-width:55%;font-size:13px;font-weight:600;line-height:1.25;border-radius:20px;padding:4px 10px;background:var(--u-fill);color:var(--txt);text-align:center}
.cn-k.on .cn-p{background:var(--u-sel);color:var(--u-on)}.cn-k.on .cn-p::before{content:"✓ "}
html.sxnight .cn-k.on .cn-p{color:var(--bg);background:var(--txt)}
.cn-k>p{margin:7px 0 10px;font-size:14.5px;line-height:1.35;overflow-wrap:anywhere}.cn-k>p.cn-st{margin-top:-4px;color:var(--mut);font-size:13px}.cn-k>p:empty{display:none}
.cn-a{display:flex;align-items:center;gap:10px;border-radius:14px;padding:9px 13px;background:var(--field);margin-bottom:10px}.cn-a[hidden]{display:none}
html.mw-apple:not(.sxnight) .cn-a{background:color-mix(in srgb,var(--u-fill) 45%,var(--u-s))}
.cn-a>span{flex:1;min-width:0}.cn-a small{display:block;font-size:13px;color:var(--mut)}.cn-a a.cn-u{color:var(--acc2,var(--acc));font-weight:600;font-size:15px;text-decoration:none;overflow-wrap:anywhere}
.cn-a .cn-qr{flex:none;width:44px;height:44px;margin:-6px -8px -6px 0;display:grid;place-items:center;color:var(--k-sym-farbe,var(--acc))}
.cn-qr svg{width:26px;height:26px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linejoin:round}
.cn-sw{display:flex;align-items:center;justify-content:space-between;gap:10px;min-height:44px;margin-bottom:6px;font-size:15px;font-weight:500;cursor:pointer}
.cn-b{display:flex;gap:10px}:is(#ui,.ui) .cn-b>.u-btn.u-btn{margin:0;flex:1 1 0;min-width:0;min-height:44px;font-size:15px;font-weight:600;padding:6px 8px;border-radius:14px;overflow-wrap:anywhere}
:is(#ui,.ui) .cn-b>.u-btn.cn-w{flex-grow:1.35}:is(#ui,.ui) .cn-b>.u-btn.u-2,:is(#ui,.ui) .cn-q.u-2,.cn-dlg .cn-b>.u-btn.u-2{background:var(--u-fill);color:var(--txt)}
:is(#ui,.ui) .cn-b>.u-btn:disabled{opacity:.55}
.cn-pau{display:flex;align-items:center;gap:10px;padding:4px 14px 12px;font-size:14px;line-height:1.35}.cn-pau[hidden]{display:none}.cn-pau>span{flex:1;min-width:0}
:is(#ui,.ui) .cn-pau>.u-btn{width:auto;flex:none;max-width:50%;min-height:44px;margin:0;font-size:14px}
.cn-h{display:flex;align-items:center;gap:10px;margin:12px 0 8px}.cn-h>b{flex:1;font-size:15px}:is(#ui,.ui) .cn-h>.cn-q{width:auto;min-height:44px;margin:0;font-size:14px;padding:4px 14px}
.cn-ln{margin:12px -12px -14px;border-top:.5px solid var(--line)}
.cn-lv{padding-top:4px}.cn-lv .btns{margin:10px 0}.cn-lv h3{font-size:14px;color:var(--mut);margin:18px 4px 6px;font-weight:600}
.cn-lv .wf-form .btns{display:flex;flex-direction:column;gap:8px}.cn-lv .wf-form .btns button,#wf-scan{min-height:44px;width:100%}.cn-lv .wf-head{min-height:44px}
.cn-lv .wf-saved{display:flex;align-items:center;justify-content:space-between;gap:10px}.cn-lv .wf-saved button{min-width:44px;min-height:44px}.cn-lv .wf-saved>span{min-width:0;overflow-wrap:anywhere}
.hsp-tag{display:inline-block;margin-left:6px;padding:1px 7px;border-radius:9px;background:var(--u-fill);font-size:12px}
.cn-pw{display:flex;gap:8px;align-items:center}.cn-pw input{flex:1;min-width:0}.cn-pw button{min-width:48px;min-height:44px}
.cn-rg{padding:10px 12px;border-top:.5px solid var(--line)}.cn-rg input{width:100%;min-height:40px;margin:0}.cn-rg div{display:flex;gap:10px;justify-content:space-between;font-size:14px;line-height:1.35}
#cn-dim{position:fixed;inset:0;z-index:300;background:rgba(0,0,0,.55);display:flex;align-items:center;justify-content:center;padding:16px;overflow:auto}#cn-dim[hidden]{display:none}
.cn-dlg{width:100%;max-width:420px;margin:auto;box-sizing:border-box;background:var(--u-s);border:var(--u-bw) solid var(--line);border-radius:24px;padding:20px;font-size:15.5px;line-height:1.4;max-height:calc(100dvh - 32px);overflow:auto}
.cn-dlg .cn-ri{width:50px;height:50px;border-radius:50%;display:grid;place-items:center;font-size:24px;background:color-mix(in srgb,var(--k-sym-farbe,var(--acc)) 14%,var(--u-s))}.cn-dlg .cn-ri .u-ic{background:transparent}
.cn-dlg h2{font-size:20px;line-height:1.25;margin:12px 0 8px;overflow-wrap:anywhere}.cn-dlg p{margin:0 0 10px;overflow-wrap:anywhere}.cn-dlg p:empty,.cn-dlg .cn-ad:empty{display:none}
.cn-dlg .cn-ad{background:var(--field);border-radius:12px;padding:9px 12px;color:var(--acc2,var(--acc));font-weight:600}.cn-dlg .cn-b{margin-top:16px}
html.mw-apple:not(.sxnight) .cn-dlg .cn-ad{background:color-mix(in srgb,var(--u-fill) 45%,var(--u-s))}
.cn-dlg:focus{outline:none}
:is(#ui,.ui) .cn-lv [role=radio][aria-checked=true]>.u-t{color:var(--txt)}
/* a fold points down (closed) / up (open), a link to the right - as in the sketch */
:is(#ui,.ui) .u-fold>summary.u-go::after{transform:rotate(90deg)}:is(#ui,.ui) .u-fold[open]>summary.u-go::after{transform:rotate(-90deg)}
html.mw-kacheln :is(#ui,.ui) .u-fold+.u-fold>summary::before{content:"";position:absolute;top:0;left:54px;right:0;border-top:1px solid color-mix(in srgb,var(--k-text2,var(--mut)) 24%,transparent)}
/* the four line symbols of the sketch that differ from the usual ones (style «Kacheln» only draws them) */
#cn-mb>.u-ic{--sym:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23000' stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M4 11a8 8 0 0 1 14-4l2 2M20 4v5h-5M20 13a8 8 0 0 1-14 4l-2-2M4 20v-5h5'/%3E%3C/svg%3E")!important}
#wache>summary>.u-ic{--sym:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23000' stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z'/%3E%3Cpath d='M9 12l2 2 4-4'/%3E%3C/svg%3E")!important}
#tests>summary>.u-ic{--sym:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23000' stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M4 18a9 9 0 1 1 16 0M12 14l4-5'/%3E%3C/svg%3E")!important}
#adapter>summary>.u-ic{--sym:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23000' stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M12 3v15M9 6l3-3 3 3M12 14l-5-3V8M12 12l5-3V6'/%3E%3Ccircle cx='12' cy='20' r='1.5'/%3E%3C/svg%3E")!important}
.opt{display:flex;align-items:center;justify-content:space-between;gap:14px;padding:11px 0;border-top:1px solid var(--line);font-size:14px;cursor:pointer}
.opt+.opt{margin-top:0}
.trow{display:flex;gap:10px;align-items:center;flex-wrap:wrap;font-size:14px}
.trow input[type=number]{width:84px;flex:none}
.tl{width:100%;border-collapse:collapse;font-size:13px}
.tl th{color:var(--mut);font-weight:500;font-size:12px;text-align:left;padding:6px 8px;border-bottom:1px solid var(--line)}
.tl td{padding:8px;border-bottom:1px solid var(--line);vertical-align:middle}
.tl tr:last-child td{border-bottom:0}
.tl input[type=text]{padding:4px 8px;font-size:13px;width:120px}
.newdev{color:var(--yel);font-weight:500}
.spark{width:100%;height:56px;display:block;color:var(--acc)}
.kv{display:grid;grid-template-columns:auto 1fr;gap:6px 16px;font-size:14px}
.kv span:nth-child(odd){color:var(--mut)}
.kv:empty{display:none}
.chans{display:flex;gap:4px;align-items:flex-end;height:56px}
.chans div{flex:1;background:var(--line);border-radius:3px 3px 0 0;min-height:2px}
.chans div.best{background:var(--acc)}
.chans:empty,.chl:empty{display:none}
.chl{display:flex;gap:4px;font-size:10px;color:var(--mut);margin-top:4px!important}.chl span{flex:1;text-align:center}
.warnbox{border-left:3px solid var(--yel);padding:4px 12px;font-size:13px;color:var(--mut)}
.adp{padding:10px 0;border-top:1px solid var(--line);font-size:14px}.adp:first-child{border-top:0}
.adp-h{display:flex;justify-content:space-between;gap:10px}.adp-h b{font-weight:600}
.big{font-size:20px;font-weight:600;line-height:1.2}.mut{color:var(--mut);font-size:13px;line-height:1.4}.tscroll{overflow-x:auto}
.wf-item{border:1px solid var(--line);border-radius:10px;margin-top:6px;background:var(--field);overflow:hidden}
.wf-item.on{border-color:var(--grn)}
.wf-head{display:flex;align-items:center;gap:8px;padding:8px 10px;cursor:pointer}
.wf-head b{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.wf-tags{display:flex;gap:6px;align-items:center}
.wf-form,.wf-item>.mut{padding:0 10px 10px}.wf-item>input{margin:10px 10px 6px;width:calc(100% - 20px)!important}
.wf-saved{padding:6px 0;border-bottom:1px solid var(--line)}.wf-saved:last-child{border-bottom:0}
.wbars{display:inline-flex;align-items:flex-end;gap:1.5px;height:11px;margin-right:3px}
.wbars i{display:block;width:3px;background:currentColor;opacity:.25;border-radius:1px}
.wbars i:nth-child(1){height:3px}.wbars i:nth-child(2){height:5px}.wbars i:nth-child(3){height:8px}.wbars i:nth-child(4){height:11px}
.wbars i.on{opacity:1}</style></head><body>
<header>
  <h1>MoveEye</h1>
  <!--NAV-->
  <span class="hdr-ctl">
    <button class="sec" id="btn-theme" onclick="toggleTheme()">&#9728;</button>
    <button class="sec" id="btn-lang" onclick="toggleLang()">DE</button>
  </span>
</header>
<main class="ui">
  <a class="cn-back" href="/settings">‹ <span data-i18n="Settings" style="margin-left:4px">Settings</span></a>
  <h2 class="u-h"><span class="u-ic">📶</span><span data-i18n="Connection">Connection</span></h2>
  <div class="cn-say" id="cn-say" role="status"><i></i><span>…</span></div>
  <div class="cn-job" id="cn-job"></div>
  <div class="u-sub" data-i18n="Way into the network">Way into the network</div>
  <section class="cn-k" id="cn-wifi"><div class="cn-kh"><span class="u-ic">📶</span><b data-i18n="Wi-Fi">Wi-Fi</b><span class="cn-p"></span></div><p></p>
    <div class="cn-b"><button type="button" class="u-btn u-2" id="cn-nb" data-i18n="Choose another network">Choose another network</button></div></section>
  <section class="cn-k" id="cn-phone"><div class="cn-kh"><span class="u-ic">📱</span><b data-i18n="Phone hotspot">Phone hotspot</b><span class="cn-p"></span></div><p></p><p class="cn-st" id="hsp-st"></p>
    <label class="cn-sw"><span data-i18n="Switch by itself as soon as it is there">Switch by itself as soon as it is there</span><input type="checkbox" class="sw" role="switch" id="hsp-on"></label>
    <div class="cn-b"><button type="button" class="u-btn u-2" id="cn-hb" data-i18n="Change hotspot">Change hotspot</button><button type="button" class="u-btn u-2" id="cn-hgo" data-i18n="Switch now">Switch now</button></div></section>
  <section class="cn-k" id="cn-own"><div class="cn-kh"><span class="u-ic">📡</span><b data-i18n="Own Wi-Fi">Own Wi-Fi</b><span class="cn-p"></span></div><p></p><p class="cn-st"></p>
    <div class="cn-b"><button type="button" class="u-btn u-2 cn-w" id="cn-ob" data-i18n="Name and password">Name and password</button><button type="button" class="u-btn u-2" id="cn-ogo">…</button></div></section>
  <div class="cn-a" id="cn-adr" hidden><span><small data-i18n="Address of this page">Address of this page</small><a class="cn-u" id="cn-url"></a></span><a class="cn-qr" id="cn-qr" href="/qr"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h2v2h-2zM18 18h2v2h-2zM18 14h2M14 19v1"/></svg></a></div>
  <div class="u-bl"><button type="button" class="u-row u-go" id="cn-mb"><span class="u-ic">🔄</span><span class="u-t"><span data-i18n="When no network is there">When no network is there</span><small id="cn-mode"></small></span></button>
    <div class="cn-pau" id="cn-pau" hidden><span data-i18n="The automatic pauses because you switched by hand.">The automatic pauses because you switched by hand.</span><button type="button" class="u-btn u-2 cn-q" id="cn-res" data-i18n="Switch on again">Switch on again</button></div></div>
  <div class="u-sub" data-i18n="Guard and tests">Guard and tests</div>
  <div class="u-bl">
    <details class="u-fold" id="wache" data-mwb-skip><summary class="u-row u-go"><span class="u-ic">🛡</span><span class="u-t"><span data-i18n="Wi-Fi guard">Wi-Fi guard</span><small id="wache-s" data-i18n="reports jamming attacks on the Wi-Fi">reports jamming attacks on the Wi-Fi</small></span><span class="u-v" id="wache-v"></span></summary>
      <div class="u-in">
      <div class="mut" data-i18n="guard-note">guard-note</div>
      <div id="gu-st" class="big" style="font-size:20px">–</div>
      <div class="mut" id="gu-msg"></div>
      <label class="opt"><span data-i18n="Alarm on Wi-Fi jamming (deauthentication attack)">Alarm on Wi-Fi jamming (deauthentication attack)</span><input type="checkbox" class="sw" id="du-wifi_guard" onchange="dualSet('wifi_guard',this.checked)"></label>
      <div class="trow"><span data-i18n="Alarm from">Alarm from</span> <input type="number" id="du-wifi_guard_thr" min="5" max="500" onchange="dualSet('wifi_guard_thr',+this.value)"> <span data-i18n="disconnect frames per minute">disconnect frames per minute</span></div>
      <label class="opt"><span data-i18n="Recognise my marked devices by listening (Am I at home?)">Recognise my marked devices by listening (Am I at home?)</span><input type="checkbox" class="sw" id="du-wifi_presence" onchange="dualSet('wifi_presence',this.checked)"></label>
      <label class="opt"><span data-i18n="Count devices nearby (anonymous, nothing is stored)">Count devices nearby (anonymous, nothing is stored)</span><input type="checkbox" class="sw" id="du-wifi_count" onchange="dualSet('wifi_count',this.checked)"></label>
      <svg class="spark" id="gu-spark" viewBox="0 0 300 50" preserveAspectRatio="none"><polyline id="gu-line" fill="none" stroke="var(--red)" stroke-width="2" points=""/><polyline id="gu-line2" fill="none" stroke="currentColor" stroke-width="1" opacity=".5" points=""/></svg>
      <div class="mut" id="gu-info"></div>
      <div id="gu-alarms"></div>
      </div></details>
    <details class="u-fold" id="tests" data-mwb-skip><summary class="u-row u-go"><span class="u-ic">⏱</span><span class="u-t"><span data-i18n="Tests">Tests</span><small id="tests-s" data-i18n="Internet, Wi-Fi around, network check">Internet, Wi-Fi around, network check</small></span><span class="u-v" id="tests-v"></span></summary>
      <div class="u-in">
      <div class="cn-h"><b data-i18n="Internet test">Internet test</b><button type="button" class="u-btn u-2 cn-q" id="b-speed" onclick="run('speed')" data-i18n="Start">Start</button></div>
      <div class="warnbox" data-i18n="speed-warn">speed-warn</div>
      <div class="kv" id="speed-now"></div>
      <div class="tscroll"><table class="tl" id="speed-tab"></table></div>
      <div id="cn-umg"></div>
      <div class="cn-h"><b data-i18n="Wi-Fi around">Wi-Fi around</b><button type="button" class="u-btn u-2 cn-q" id="b-wifi" onclick="run('wifi')" data-i18n="Scan">Scan</button></div>
      <div id="wifi-best" class="mut" data-i18n="Shows the Wi-Fi networks nearby and the best channel for the own Wi-Fi (hotspot).">Shows the Wi-Fi networks nearby and the best channel for the own Wi-Fi (hotspot).</div>
      <div class="chans" id="wifi-ch"></div><div class="chl" id="wifi-chl"></div>
      <div class="tscroll"><table class="tl" id="wifi-tab"></table></div>
      <div class="cn-ln"><a class="u-row u-go" href="/tools?von=verbindung#nettest"><span class="u-ic">🎲</span><span class="u-t"><span data-i18n="Network check of the players">Network check of the players</span></span></a><a class="u-row u-go" href="/tools?von=verbindung#net"><span class="u-ic">🔎</span><span class="u-t"><span data-i18n="Network scanner">Network scanner</span></span></a></div>
      </div></details>
    <details class="u-fold" id="adapter" data-mwb-skip><summary class="u-row u-go"><span class="u-ic">🔌</span><span class="u-t"><span data-i18n="Adapters and repeater">Adapters and repeater</span><small id="adapter-s"></small></span><span class="u-v" id="adapter-v"></span></summary>
      <div class="u-in">
      <div class="cn-h"><b data-i18n="Wi-Fi adapters and repeater">Wi-Fi adapters and repeater</b><button type="button" class="u-btn u-2 cn-q" onclick="dualAct('adapters')" data-i18n="Search again">Search again</button></div>
      <div id="du-st" class="big" style="font-size:20px">–</div>
      <div class="mut" id="du-note"></div>
      <div id="du-ads"></div>
      <label class="opt"><span data-i18n="Use a second adapter (repeater)">Use a second adapter (repeater)</span><input type="checkbox" class="sw" id="du-wifi_repeater" onchange="dualAskd(this,'wifi_repeater','repeater_on','repeater_off')"></label>
      <label class="opt"><span data-i18n="Internet over the USB stick (better antenna)">Internet over the USB stick (better antenna)</span><input type="checkbox" class="sw" id="du-wifi_swap" onchange="dualAskd(this,'wifi_swap','swap_on','swap_off')"></label>
      <label class="opt"><span data-i18n="Push message when the internet was gone">Push message when the internet was gone</span><input type="checkbox" class="sw" id="du-net_inet_notify" onchange="dualSet('net_inet_notify',this.checked)"></label>
      <svg class="spark" id="du-spark" viewBox="0 0 300 50" preserveAspectRatio="none"><polyline id="du-line" fill="none" stroke="currentColor" stroke-width="2" points=""/></svg>
      <div class="mut" id="du-sig"></div>
      <div id="du-log"></div>
      </div></details>
  </div>
  <div class="u-bl"><a class="u-row u-go" href="/settings?open=sec:Remote%20access"><span class="u-ic">🌐</span><span class="u-t"><span data-i18n="Remote access">Remote access</span><small data-i18n="reach MoveEye from anywhere">reach MoveEye from anywhere</small></span></a></div>

  <section id="cn-nets" class="cn-lv" hidden>
    <div class="mut" id="wf-status">…</div>
    <div class="btns"><button type="button" id="wf-scan" data-i18n="Search networks">Search networks</button></div>
    <div class="err" id="wf-err"></div>
    <div id="wf-list"></div>
    <h3 data-i18n="Saved networks">Saved networks</h3>
    <div id="wf-saved"></div>
    <h3 data-i18n="Signal of the last 5 minutes">Signal of the last 5 minutes</h3>
    <svg class="spark" viewBox="0 0 300 50" preserveAspectRatio="none"><polyline id="cn-hist" fill="none" stroke="currentColor" stroke-width="2" points=""/></svg><div class="mut" id="cn-histt"></div>
  </section>
  <section id="cn-hot" class="cn-lv" hidden>
    <p class="mut" data-i18n="Choose one of the saved networks as your phone hotspot. A new one: switch the hotspot of the phone on and save it under «Choose another network».">Choose one of the saved networks as your phone hotspot. A new one: switch the hotspot of the phone on and save it under «Choose another network».</p>
    <div class="u-bl" id="cn-hl" role="radiogroup"></div><div class="err" id="cn-herr"></div>
    <p class="mut" data-i18n="As soon as it is in range, MoveEye switches to it by itself (checks every 30 s) - also from the own Wi-Fi or another network. Not during an alarm and not while a device is connected to the own Wi-Fi.">As soon as it is in range, MoveEye switches to it by itself (checks every 30 s) - also from the own Wi-Fi or another network. Not during an alarm and not while a device is connected to the own Wi-Fi.</p>
    <h3 data-i18n="Internet from the phone (USB cable)">Internet from the phone (USB cable)</h3><p class="mut" id="cn-teth"></p>
  </section>
  <section id="cn-np" class="cn-lv" hidden>
    <label class="u-f"><span data-i18n="Own Wi-Fi: name">Own Wi-Fi: name</span><input type="text" id="cn-on" maxlength="32" autocomplete="off"></label>
    <div class="u-f"><label for="cn-op" data-i18n="Own Wi-Fi: password (8-63 characters)">Own Wi-Fi: password (8-63 characters)</label><div class="cn-pw"><input type="password" id="cn-op" maxlength="63" autocomplete="off"><button type="button" class="sec" id="cn-eye">👁</button></div></div>
    <div class="err" id="cn-oerr"></div>
    <button type="button" class="u-btn" id="cn-osv" data-i18n="Save">Save</button>
    <p class="mut" data-i18n="A new name or password counts from the next time the own Wi-Fi is switched on. Then connect the phone again.">A new name or password counts from the next time the own Wi-Fi is switched on. Then connect the phone again.</p>
    <div class="u-bl"><a class="u-row u-go" href="/qr"><span class="u-ic">▦</span><span class="u-t"><span data-i18n="Show as QR code">Show as QR code</span></span></a></div>
  </section>
  <section id="cn-auto" class="cn-lv" hidden>
    <div class="u-bl" id="cn-ml" role="radiogroup"></div>
    <p class="mut" id="cn-ainfo"></p><div class="err" id="cn-aerr"></div>
    <div class="u-bl" id="cn-rgs"><div class="cn-rg"><div><span data-i18n="Automatic: wait for a known network (s)">Automatic: wait for a known network (s)</span><b id="cn-wv"></b></div><input type="range" id="cn-wr" min="20" max="300" step="10"></div>
      <div class="cn-rg"><div><span data-i18n="Automatic: look for known networks every (min, 0 = never)">Automatic: look for known networks every (min, 0 = never)</span><b id="cn-rv"></b></div><input type="range" id="cn-rr" min="0" max="60" step="1"></div></div>
    <div class="u-bl"><a class="u-row u-go" href="/protect?setting=notify_network"><span class="u-ic">🔔</span><span class="u-t"><span data-i18n="Message when MoveEye joins a network">Message when MoveEye joins a network</span></span></a></div>
  </section>
  <div id="cn-dim" hidden></div>
</main>
<script>
/*COMMON*/
/*CNDE*/
if (window.MWBAU) MWBAU.warte("seite");
let V = null, S = null, FAIL = 0;
const OPEN = {};
const PLAIN = s => String(s == null ? "" : s);
const fmtT = ts => ts ? new Date(ts * 1000).toLocaleString(LOCALE || undefined, {hour: "2-digit", minute: "2-digit", day: "2-digit", month: "2-digit"}) : "–";
function tr_(cells, head) { const r = el("tr"); cells.forEach(c => { const d = el(head ? "th" : "td"); if (c instanceof Node) d.appendChild(c); else d.textContent = c == null ? "–" : c; r.appendChild(d); }); return r; }
const put = (e, s) => { if (e.textContent !== s) e.textContent = s; };
// ---- the question before every change (text from the device: it knows the way back) ----
let ASK = false;
async function cnAsk(kind, value) {
  if (ASK) return false; ASK = true;
  try {
    let r = null; try { r = await post("/api/verbindung", {action: "ask", kind, value, lang: LANG}); } catch (e) {}
    if (!r || !r.ok) { toast("⚠ " + ((r && r.error) || t("not possible"))); return false; }
    const q = r.ask, dim = $("#cn-dim"), d = el("div", "cn-dlg"), from = document.activeElement; dim.textContent = "";
    d.setAttribute("role", "alertdialog"); d.setAttribute("aria-modal", "true"); d.setAttribute("aria-labelledby", "cn-dt"); d.setAttribute("aria-describedby", "cn-dx");
    const ri = el("div", "cn-ri"); ri.append(UI.ic(q.ic)); const h = el("h2", "", q.title); h.id = "cn-dt";
    const x = el("div"); x.id = "cn-dx"; const b0 = el("p"); if (q.bold) b0.append(el("b", "", q.bold));
    x.append(b0, el("p", "", q.text)); if (q.pw) { const p = el("p"); p.id = "cn-dpw"; p.append(t("Password") + ": ", el("b", "", q.pw)); x.append(p); }
    x.append(el("p", "cn-ad", q.addr), el("p", "", q.tail));
    const bs = el("div", "cn-b"), no = el("button", "u-btn u-2", t("Cancel")), go = el("button", "u-btn", q.go); no.type = go.type = "button"; no.id = "cn-no"; go.id = "cn-yes"; bs.append(no, go);
    d.append(ri, h, x, bs); dim.append(d); dim.hidden = false; d.tabIndex = -1; d.focus();
    return await new Promise(ok => {
      const end = v => { document.removeEventListener("keydown", key, true); dim.onclick = null; dim.hidden = true; dim.textContent = ""; try { from.focus({preventScroll: true}); } catch (e) {} ok(v); };
      const key = e => { if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); end(false); }
        else if (e.key === "Tab") { e.preventDefault(); (document.activeElement === no ? go : document.activeElement === go ? no : e.shiftKey ? go : no).focus(); } };
      document.addEventListener("keydown", key, true); no.onclick = () => end(false); go.onclick = () => end(true); dim.onclick = e => { if (e.target === dim) end(false); }; });
  } finally { ASK = false; }
}
// ---- the page: sentences and cards from /api/verbindung ----
function paint() {
  if (!V) return; const say = $("#cn-say"); say.firstElementChild.className = V.dot; put(say.lastElementChild, V.say);
  const job = $("#cn-job"); job.className = "cn-job" + (V.job_ok === false ? " bad" : V.job_ok === true ? " ok" : ""); put(job, V.job && (V.busy || V.job_ok === false) ? wfJobText(V.job) : "");
  V.cards.forEach(k => { const c = $("#cn-" + k.id), ps = c.querySelectorAll(":scope > p"); c.classList.toggle("on", k.on); put(c.querySelector(".cn-p"), k.pill); put(ps[0], k.txt); if (ps[1]) put(ps[1], k.st || ""); });
  // the address stands in the card of the way in use
  const A = $("#cn-adr"), way = V.way && $("#cn-" + V.way); A.hidden = !way; if (way && A.parentNode !== way) way.insertBefore(A, way.querySelector(".cn-sw") || way.querySelector(".cn-b"));
  const u = $("#cn-url"); u.href = V.addr; put(u, V.addr);
  const [, P, O] = V.cards; if (!ASK) $("#hsp-on").checked = P.auto; $("#cn-hgo").disabled = !P.go;
  put($("#cn-ogo"), t(O.is ? "Switch off" : "Switch on")); $("#cn-ogo").disabled = !O.go;
  put($("#cn-mode"), V.mode_txt); $("#cn-pau").hidden = !V.paused; put($("#wache-v"), V.guard); put($("#adapter-s"), V.ads);
  $("#cn-ml").querySelectorAll("[role=radio]").forEach(b => b.setAttribute("aria-checked", String(b.dataset.v === V.mode)));
  $("#cn-rgs").hidden = V.mode !== "auto"; put($("#cn-ainfo"), netTxt(V.netauto));
  [["w", V.wait], ["r", V.retry]].forEach(([k, v]) => { const i = $("#cn-" + k + "r"); if (document.activeElement !== i) { i.value = v; put($("#cn-" + k + "v"), String(Math.round(v))); } });
}
async function load() {
  clearTimeout(load.t); let j = null;
  try { const r = await fetch("/api/verbindung?lang=" + LANG, {cache: "no-store", signal: AbortSignal.timeout ? AbortSignal.timeout(8000) : undefined}); if (r.ok) j = await r.json(); } catch (e) {}
  if (j && j.ok) { V = j; FAIL = 0; paint(); }
  else if (++FAIL > 1) { const s = $("#cn-say"); s.firstElementChild.className = ""; put(s.lastElementChild, t("MoveEye does not answer. This is normal while it changes the network. Open the page in the new network:") + " " + (V ? V.addr : "") + " " + t("(or the address from the push message).")); }
  load.t = setTimeout(() => { if (document.hidden) { load.t = setTimeout(load, 3000); return; } load(); }, V && V.busy || FAIL ? 2000 : 4000);
}
$("#cn-nb").onclick = () => { UI.open("cn-nets", {ic: "📶", title: t("Choose another network"), back: () => { OPEN.nets = 0; }}); OPEN.nets = 1; wfLoad(); histLoad(); };
$("#cn-hb").onclick = () => hotOpen();
$("#cn-mb").onclick = () => UI.open("cn-auto", {ic: "🔄", title: t("When no network is there")});
$("#cn-ob").onclick = async () => { const r = await post("/api/verbindung", {action: "own", lang: LANG}); if (!r.ok) { toast("⚠ " + (r.error || t("not possible"))); return; }
  $("#cn-on").value = r.ssid; $("#cn-op").value = r.password; $("#cn-op").type = "password"; put($("#cn-oerr"), ""); UI.open("cn-np", {ic: "🔑", title: t("Name and password"), back: () => { $("#cn-op").value = ""; }}); };
$("#cn-eye").onclick = () => { const i = $("#cn-op"); i.type = i.type === "password" ? "text" : "password"; };
$("#cn-osv").onclick = async () => { for (const [k, i] of [["hotspot_ssid", "#cn-on"], ["hotspot_password", "#cn-op"]]) { const r = await post("/api/text", {key: k, value: $(i).value, lang: LANG});
    if (!r.ok) { put($("#cn-oerr"), "⚠ " + (r.error || "error")); return; } } put($("#cn-oerr"), ""); toast(t("Saved")); load(); };
$("#cn-ogo").onclick = async () => { const on = !V.cards[2].is; if (!(await cnAsk(on ? "own_on" : "own_off", ""))) return;
  const r = await post("/api/hotspot", {on, lang: LANG}); if (!r.ok) toast("⚠ " + (r.error || "error")); load(); };
$("#cn-hgo").onclick = async () => { const n = V.cards[1].ssid; if (!(await cnAsk("connect", n))) return;
  const r = await wfPost({action: "connect", ssid: n, password: "", preferred: true}); if (!r.ok) toast("⚠ " + (r.error || "error")); load(); };
$("#hsp-on").onchange = async e => { const b = e.target, on = b.checked, n = V ? V.cards[1].ssid : "";
  if (on && !n) { b.checked = false; hotOpen(); return; }
  if (on && !(await cnAsk("prefer", n))) { b.checked = false; return; }
  const r = await wfPost({action: "prefer", on}); if (r.ok) toast(t("Saved")); else { b.checked = !on; toast("⚠ " + (r.error || "error")); } load(); };
$("#cn-res").onclick = async () => { const r = await post("/api/verbindung", {action: "resume", lang: LANG}); if (r.ok) { V = r; paint(); toast(t("Saved")); } else toast("⚠ " + (r.error || "error")); };
["w", "r"].forEach(k => { const i = $("#cn-" + k + "r"); i.oninput = () => put($("#cn-" + k + "v"), i.value);
  i.onchange = async () => { const r = await post("/api/set", {key: k === "w" ? "auto_wait" : "auto_retry", value: +i.value, lang: LANG}); if (r && r.ok === false) toast("⚠ " + (r.error || "error")); else toast(t("Saved")); }; });
function radio(v, title, sub, on, fn) { const b = el("button", "u-row"); b.type = "button"; b.dataset.v = v; b.setAttribute("role", "radio"); b.setAttribute("aria-checked", String(!!on));
  const x = el("span", "u-t", title); if (sub) x.append(el("small", "", sub)); b.append(UI.ic("✓", "u-tick"), x); b.onclick = () => { if (b.getAttribute("aria-checked") !== "true") fn(v); }; return b; }
function modeRows() { $("#cn-ml").replaceChildren(...[["auto", "Automatic", "known networks, otherwise own Wi-Fi"], ["hotspot", "Own Wi-Fi at boot", "own Wi-Fi at every start"], ["client", "Only known networks", "known networks, never the own Wi-Fi"]].map(([v, a, b]) => radio(v, t(a), t(b), V && V.mode === v, async m => { if (!(await cnAsk("mode", m))) return;
  const r = await post("/api/text", {key: "net_mode", value: m, lang: LANG}); put($("#cn-aerr"), r.ok ? "" : "⚠ " + (r.error || "error")); if (r.ok) toast(t("Saved")); load(); }))); }
// ---- phone hotspot: which saved network it is, the phone on the USB cable ----
async function hotOpen() { UI.open("cn-hot", {ic: "📱", title: t("Phone hotspot"), back: () => { OPEN.hot = 0; }}); OPEN.hot = 1; wfLoad();
  try { const T = ((await (await fetch("/api/state", {cache: "no-store"})).json()).state || {}).tether || {};
    put($("#cn-teth"), T.on ? (T.ready ? "✓ " + t("connected") + " · " + T.kind + " · " + T.iface + " · " + t("the own Wi-Fi gets this internet too") : "⏳ " + t("phone found, connecting …") + " (" + T.iface + ")") : t("tether-hint")); } catch (e) { put($("#cn-teth"), t("tether-hint")); } }
function hsRender() {
  if (!WF) return; const h = WF.hsp || {}, L = $("#cn-hl"), pick = async n => {
    if (h.on && n && !(await cnAsk("prefer", n))) return; const r = await wfPost({action: "prefer", ssid: n}); put($("#cn-herr"), r.ok ? "" : "⚠ " + (r.error || "error")); if (r.ok) toast(t("Saved")); load(); };
  const names = [...new Set((WF.saved || []).map(s => s.ssid))]; if (h.ssid && !names.includes(h.ssid)) names.push(h.ssid);
  const sig = JSON.stringify([names, h.ssid, h.on, LANG]); if (L.dataset.sig === sig) return; L.dataset.sig = sig;
  L.replaceChildren(...names.map(n => radio(n, n, (WF.saved || []).some(s => s.ssid === n) ? "" : t("no longer saved"), n === h.ssid, pick)), radio("", t("no phone hotspot"), "", !h.ssid, pick));
}
async function histLoad() { try { const h = ((await (await fetch("/api/state", {cache: "no-store"})).json()).state || {}).wifi_hist || [], ok = h.filter(x => x != null);
    spark("#cn-hist", h.map(x => x == null ? -95 : x), -95, -35); put($("#cn-histt"), ok.length ? ok[ok.length - 1] + " dBm" : t("not connected")); } catch (e) {} }
// ---- Wi-Fi / hotspot card: search, connect, save, forget ----
let WF = null, wfOpenSsid = null, wfPoll = null;
function wfBars(n) { const b = el("span", "wbars"); for (let i = 1; i <= 4; i++) b.appendChild(el("i", i <= n ? "on" : "")); return b; }
function wfErr(m) { const e = $("#wf-err"); e.textContent = m ? "⚠ " + m : ""; }
async function wfLoad() {
  let j;
  try { const r_ = await fetch("/api/wifi", {cache: "no-store"}); if (!r_.ok) return; j = await r_.json(); } catch (e) { return; }
  WF = j; wfRender();
  if (!j.busy && wfPoll) { clearInterval(wfPoll); wfPoll = null; }
}
async function wfPost(body) {
  body.lang = LANG; wfErr("");
  let r;
  try { r = await post("/api/wifi", body); } catch (e) { r = {ok: false, error: "connection"}; }
  if (r && r.backend !== undefined) { WF = r; wfRender(); }
  if (!r.ok) wfErr(r.error || "error");
  return r;
}
function wfRenderStatus() {
  const st = $("#wf-status"); if (!st || !WF) return;
  st.textContent = "";
  if (!WF.backend) { st.textContent = t("Wi-Fi management is not available on this system (NetworkManager or wpa_supplicant missing)."); return; }
  const line1 = el("div", "", WF.connected ? t("Connected with") + " «" + (WF.ssid || "?") + "»" + (WF.ip ? " · IP " + WF.ip : "") : t("not connected"));
  line1.style.fontWeight = "600"; line1.style.color = "var(--txt)";
  st.appendChild(line1);
  if (WF.address) {
    const a = el("div", ""); a.append(document.createTextNode(t("Page address") + ": "));
    const l1 = el("a", "", WF.address); l1.href = WF.address; l1.style.color = "var(--acc2)";
    const alt = (WF.https ? "https" : "http") + "://" + WF.local_name + ":" + WF.port + "/";
    const l2 = el("a", "", alt); l2.href = alt; l2.style.color = "var(--acc2)";
    a.append(l1, document.createTextNode(" · " + t("or") + " "), l2); st.appendChild(a);
  }
  if (WF.job) {
    const j = el("div", WF.job_ok === false ? "err" : "", wfJobText(WF.job)); j.style.marginTop = "4px";
    if (WF.job_ok === true) j.style.color = "var(--grn)";
    st.appendChild(j);
  }
}
function wfJobText(s) {
  let m = /^connecting to (.*)…$/.exec(s); if (m) return t("connecting to") + " " + m[1] + " …";
  m = /^connected to (.*)$/.exec(s); if (m) return "✓ " + t("connected to") + " " + m[1];
  m = /^failed: (.*)$/.exec(s); if (m) return t("failed") + ": " + m[1].replace(" - back on ", " - " + t("back on") + " ");
  return s;
}
function wfForm(ssid0, secure, savedId, nameInput) {
  const f = el("div", "wf-form");
  const name = () => nameInput ? nameInput.value.trim() : ssid0;
  let pw = null;
  if (secure) {
    const r = el("div", "row"); r.style.gap = "6px";
    pw = el("input"); pw.type = "password"; pw.placeholder = savedId ? t("Password (empty = keep the saved one)") : t("Password"); pw.autocomplete = "off";
    pw.style.flex = "1"; pw.style.minWidth = "0";
    const eye = el("button", "sec", "👁"); eye.type = "button"; eye.style.padding = "4px 9px"; eye.title = t("show password");
    eye.onclick = () => { pw.type = pw.type === "password" ? "text" : "password"; };
    r.append(pw, eye); f.appendChild(r);
  }
  const pr = el("label", "row"); pr.style.marginTop = "6px";
  const cb = el("input"); cb.type = "checkbox"; cb.className = "sw"; cb.checked = true;
  pr.append(el("span", "mut", t("prefer this network (before other known networks)")), cb); f.appendChild(pr);
  const b = el("div", "btns");
  const go = el("button", "", t("Connect now")); go.type = "button";
  go.onclick = async () => {
    const ssid = name(); if (!ssid) { wfErr(t("Network name (SSID)") + "?"); return; }
    if (!(await cnAsk("connect", ssid))) return;
    const r = await wfPost({action: "connect", ssid: ssid, password: pw ? pw.value : "", preferred: cb.checked});
    if (r.ok) { wfOpenSsid = null; if (!wfPoll) wfPoll = setInterval(wfLoad, 2000); load(); }
  };
  const sv = el("button", "sec", t("Only save (connects automatically)")); sv.type = "button";
  sv.onclick = async () => { const ssid = name(); if (!ssid) { wfErr(t("Network name (SSID)") + "?"); return; }
    const r = await wfPost({action: "save", ssid: ssid, password: pw ? pw.value : "", preferred: cb.checked}); if (r.ok) { toast(t("Saved")); wfOpenSsid = null; wfRender(); } };
  b.append(go, sv); f.appendChild(b);
  if (savedId) {
    const fg = el("button", "sec", t("Forget network")); fg.type = "button"; fg.style.marginTop = "6px"; fg.style.width = "100%";
    fg.onclick = async () => { if (await cnAsk("forget", name())) { await wfPost({action: "forget", id: savedId}); wfOpenSsid = null; wfRender(); } };
    f.appendChild(fg);
  }
  return f;
}
function wfRender() {
  wfRenderStatus(); hsRender();
  if (!WF) return;
  const L = $("#wf-list"), S = $("#wf-saved");
  const ae = document.activeElement;
  if (ae && ae.tagName === "INPUT" && (L.contains(ae) || S.contains(ae))) return;     // do not disturb typing
  L.textContent = ""; S.textContent = "";
  const savedBy = {}; (WF.saved || []).forEach(s => savedBy[s.ssid] = s);
  if (!WF.scan.length) L.appendChild(el("div", "mut", WF.scan_time ? t("no networks found") : t("Press 'Search networks'. Switch on the hotspot of the phone first.")));
  WF.scan.forEach(n => {
    const it = el("div", "wf-item" + (n.active ? " on" : ""));
    const head = el("div", "wf-head");
    head.append(wfBars(n.bars), el("b", "", n.ssid));
    if (n.secure) head.appendChild(el("span", "mut", "🔒"));
    const tags = el("span", "wf-tags");
    if (n.active) tags.appendChild(el("span", "badge grn", t("connected")));
    else if (savedBy[n.ssid]) tags.appendChild(el("span", "badge", t("saved")));
    tags.appendChild(el("span", "mut", n.signal + " %"));
    head.appendChild(tags);
    head.onclick = () => { wfOpenSsid = wfOpenSsid === n.ssid ? null : n.ssid; wfRender(); };
    it.appendChild(head);
    if (wfOpenSsid === n.ssid && !n.active) it.appendChild(wfForm(n.ssid, n.secure, (savedBy[n.ssid] || {}).id));
    if (wfOpenSsid === n.ssid && n.active) it.appendChild(el("div", "mut", t("The Pi is connected with this network.")));
    L.appendChild(it);
  });
  const other = el("button", "sec", t("Other / hidden network …")); other.type = "button"; other.style.marginTop = "8px"; other.style.width = "100%";
  other.onclick = () => { wfOpenSsid = wfOpenSsid === "\u0000other" ? null : "\u0000other"; wfRender(); };
  L.appendChild(other);
  if (wfOpenSsid === "\u0000other") {
    const box = el("div", "wf-item"); const nm = el("input"); nm.type = "text"; nm.placeholder = t("Network name (SSID)"); nm.style.width = "100%";
    box.appendChild(nm);
    box.appendChild(wfForm("", true, null, nm)); L.appendChild(box);
  }
  if (!(WF.saved || []).length) S.appendChild(el("div", "mut", t("none")));
  (WF.saved || []).sort((a, b) => b.prio - a.prio).forEach(s => {
    const r = el("div", "row wf-saved");
    const left = el("span", ""); left.append(el("b", "", s.ssid), document.createTextNode(s.active ? " · " + t("connected") : ""), el("span", "mut", (s.prio > 0 ? " · " + t("preferred") : "") + (s.auto ? "" : " · " + t("no auto connect"))));
    if ((WF.hsp || {}).ssid === s.ssid) left.append(el("span", "hsp-tag", t("My phone hotspot")));
    const x = el("button", "sec", "✕"); x.type = "button"; x.title = t("Forget network"); x.setAttribute("aria-label", x.title); x.style.padding = "3px 9px";
    x.onclick = async () => { if (await cnAsk("forget", s.ssid)) await wfPost({action: "forget", id: s.id}); };
    r.append(left, x); S.appendChild(r);
  });
}

$("#wf-scan").onclick = async () => {
  const b = $("#wf-scan"); b.disabled = true; b.textContent = t("Searching …");
  await wfPost({action: "scan"});
  b.disabled = false; b.textContent = t("Search networks");
};
const NETTXT = () => ({"off": "", "needs NetworkManager": t("needs NetworkManager (Raspberry Pi OS Bookworm or newer)"),
  "paused (switched by hand)": t("automatic paused (switched by hand) - choose «Automatic» again to resume"),
  "own Wi-Fi on": t("own Wi-Fi on"), "searching known networks …": t("searching known networks …"),
  "own Wi-Fi on - search postponed (a device is connected)": t("own Wi-Fi on - search postponed (a device is connected)")});
function netTxt(x) {
  if (!x) return "";
  let m = /^connected with «(.*)»$/.exec(x); if (m) return "✓ " + t("connected with") + " «" + m[1] + "»";
  m = /^no known network - own Wi-Fi in (\d+) s$/.exec(x); if (m) return t("no known network - own Wi-Fi in") + " " + m[1] + " s";
  m = /^own Wi-Fi on \+ internet from «(.*)»$/.exec(x); if (m) return "✓ " + t("own Wi-Fi on + internet from") + " «" + m[1] + "» (" + t("repeater") + ")";
  if (x === "own Wi-Fi on - the second adapter looks for known networks") return t(x);
  m = /^own Wi-Fi on - next search in (\d+) min$/.exec(x); if (m) return t("own Wi-Fi on - next search for known networks in") + " " + m[1] + " min";
  return NETTXT()[x] !== undefined ? NETTXT()[x] : x;
}
// ---- guard, tests, adapters (from the page Werkzeuge) ----
async function tLoad() { clearTimeout(tLoad.t); if (!document.querySelector(".u-fold[open]")) return;
  const r = await fetch("/api/tools", {cache: "no-store"}).then(x => x.ok ? x.json() : null).catch(() => null); if (r) { S = r; drawTests(); drawDual(); }
  tLoad.t = setTimeout(tLoad, S && ["wifi", "speed"].some(k => S[k] && S[k].running) ? 1500 : 10000); }
async function run(what) { const b = $("#b-" + what); b.disabled = true; b.textContent = t("running…"); const r = await post("/api/tools", {action: what}); if (!r.ok) toast(r.error || t("not possible")); setTimeout(tLoad, 600); }
function btn(id, label, running) { const b = $("#b-" + id); b.disabled = !!running; b.textContent = running ? t("running…") : t(label); }
function drawTests() {
  // wifi
  const W = S.wifi; btn("wifi", "Scan", W.running);
  if (W.t) $("#wifi-best").textContent = W.best ? t("Best channel for the own Wi-Fi") + ": " + W.best + (W.own ? " · " + t("connected") + ": " + W.own.ssid + " (" + t("Channel") + " " + W.own.ch + ")" : "") : t(W.msg || "not possible");
  const ch = $("#wifi-ch"), chl = $("#wifi-chl"); ch.innerHTML = ""; chl.innerHTML = "";
  if (W.t && W.nets.length) { const mx = Math.max(1, ...Object.values(W.channels || {}));
    for (let c = 1; c <= 13; c++) { const b = el("div", c === W.best ? "best" : ""); b.style.height = Math.round(100 * ((W.channels || {})[c] || 0) / mx) + "%"; b.title = c; ch.appendChild(b); chl.appendChild(el("span", "", c)); } }
  const wt = $("#wifi-tab"); wt.innerHTML = ""; if (W.nets.length) wt.appendChild(tr_([t("Name"), t("Channel"), t("Signal"), ""], true));
  W.nets.forEach(n => wt.appendChild(tr_([(n.own ? "✓ " : "") + n.ssid, n.ch + (n.mhz > 5000 ? " (5 GHz)" : ""), n.signal + " %", n.sec || "🔓"])));
  // speed
  const Q = S.speed; btn("speed", "Start", Q.running);
  const last = Q.hist[Q.hist.length - 1]; const kv = $("#speed-now"); kv.innerHTML = "";
  if (last) { if (last.error) kv.append(el("span", "", "⚠"), el("span", "", last.error));
    else [["Download", (last.down_mbit ?? "–") + " Mbit/s"], ["Upload", (last.up_mbit ?? "–") + " Mbit/s"], ["Ping", (last.ping_ms ?? "–") + " ms"], ["Name lookup", (last.dns_ms ?? "–") + " ms"], ["Loss", (last.loss ?? "–") + " %"]]
      .forEach(([a, b]) => kv.append(el("span", "", t(a)), el("span", "", b))); }
  const st = $("#speed-tab"); st.innerHTML = ""; if (Q.hist.length > 1) { st.appendChild(tr_([t("Time"), "↓", "↑", t("Ping")], true));
    Q.hist.slice().reverse().forEach(h => st.appendChild(tr_([fmtT(h.t), h.error ? "⚠" : h.down_mbit, h.error ? "" : h.up_mbit, h.error ? "" : h.ping_ms]))); }
}
// second Wi-Fi adapter + guard
async function dualSet(key, value) { const r = await post("/api/tools", {action: "dual", key, value}); if (!r.ok) toast(r.error || t("not possible")); setTimeout(tLoad, 800); }
async function dualAskd(cb, key, on_, off_) {              // repeater, internet over the stick: ask before every change
  const v = cb.checked; if (!(await cnAsk(v ? on_ : off_, ""))) { cb.checked = !v; return; } dualSet(key, v); }
async function dualAct(a) { await post("/api/tools", {action: a}); setTimeout(tLoad, 1500); }
function spark(id, vals, lo, hi) { const n = vals.length; const sv = $(id).closest("svg"); if (sv) sv.style.display = n < 2 ? "none" : ""; $(id).setAttribute("points", n < 2 ? "" : vals.map((v, i) => (i * 300 / (n - 1)).toFixed(1) + "," + (48 - 46 * (Math.max(lo, Math.min(hi, v)) - lo) / Math.max(1, hi - lo)).toFixed(1)).join(" ")); }
function drawDual() {
  const D = S.dual; if (!D) return; const C = D.cfg || {};
  ["wifi_repeater", "wifi_swap", "net_inet_notify", "wifi_guard", "wifi_count", "wifi_presence"].forEach(k => { const e = $("#du-" + k); if (e) e.checked = !!C[k]; });
  const th = $("#du-wifi_guard_thr"); if (document.activeElement !== th) th.value = C.wifi_guard_thr || 20;
  const n = (D.adapters || []).length;
  $("#du-st").textContent = D.repeater ? "✅ " + t("Repeater on") : D.on ? "📡 " + t("Two adapters in use") : n >= 2 ? "⏸ " + t("Second adapter not in use") : "1️⃣ " + t("Only one Wi-Fi adapter");
  let note = "";
  if (D.on) note = t("Own Wi-Fi") + ": " + D.ap + (D.hotspot.on ? " «" + (D.hotspot.ssid || "") + "» · " + (D.hotspot.clients || 0) + " " + t("devices") : " (" + t("off") + ")")
      + " · " + t("Internet") + ": " + D.up + (D.uplink.connected ? " «" + D.uplink.ssid + "» " + D.uplink.dbm + " dBm" : " (" + t("not connected") + ")");
  else if (D.msg) note = t(D.msg);
  if (n < 2) note += (note ? " · " : "") + t("Plug in a USB Wi-Fi stick: then the Pi makes its own Wi-Fi and gets the internet from another network at the same time.");
  if (D.online === false) note += " · ⚠ " + t("no internet") + (D.offline_since ? " " + t("since") + " " + fmtT(D.offline_since) : "");
  if (D.unstable) note += " · ⚠ " + t("connection unstable");
  if (D.iso_msg) note += " · ⚠ " + t("No internet for devices") + ": " + D.iso_msg;
  $("#du-note").textContent = note;
  const ab = $("#du-ads"); ab.innerHTML = "";
  if (n) { const yn = (v, l) => t(l) + " " + (v == null ? "?" : v ? "✓" : "–");
    D.adapters.forEach(a => { const role = a.iface === D.ap ? t("own Wi-Fi") : a.iface === D.up ? t("internet") : "";
      const r = el("div", "adp"), h = el("div", "adp-h");
      h.append(el("b", "", (a.usb ? "USB · " : t("Built in") + " · ") + a.iface), el("span", "mut", role));
      const c = el("div", "", a.chip + (a.note ? " – " + t(a.note) : "")); if (a.usb_id) c.title = a.usb_id + " " + a.product + " (" + a.driver + ")";
      r.append(h, c, el("div", "mut", [yn(a.five, "5 GHz"), yn(a.ap, "Own Wi-Fi"), yn(a.monitor, "Listening")].join(" · "))); ab.appendChild(r); }); }
  const sg = (D.sig || []).map(x => x[1]); spark("#du-line", sg, -95, -30);
  $("#du-sig").textContent = sg.length ? t("Signal of the internet adapter (4 hours)") + ": " + sg[sg.length - 1] + " dBm" + (sg[sg.length - 1] < -75 ? " – " + t("weak: put the stick higher or nearer, use a USB extension cable") : "") : "";
  const lg = $("#du-log"); lg.innerHTML = ""; (D.log || []).slice(0, 6).forEach(x => lg.appendChild(el("div", "mut", fmtT(x.t) + " · " + t(x.text))));
  const G = D.guard || {};
  $("#gu-st").textContent = {listening: "👂 " + t("listening"), off: "⏸ " + t("off"), "no adapter": "–", "not possible": "⚠ " + t("not possible"), error: "⚠ " + t("error")}[G.state] || G.state;
  $("#gu-msg").textContent = G.msg ? t(G.msg) : (G.iface ? t("with") + " " + G.iface : "");
  const dm = G.deauth_min || []; spark("#gu-line", dm.map(x => x[1]), 0, Math.max(10, ...dm.map(x => x[2]))); spark("#gu-line2", dm.map(x => x[2]), 0, Math.max(10, ...dm.map(x => x[2])));
  $("#gu-info").textContent = G.state === "listening" ? t("Disconnect frames last minute") + ": " + (G.deauth_now || 0) + " " + t("against your networks") + ", " + (G.all_now || 0) + " " + t("in total")
      + (G.count_now != null ? " · " + t("devices nearby") + ": " + G.count_now : "") : "";
  const ga = $("#gu-alarms"); ga.innerHTML = ""; (G.alarms || []).slice(0, 5).forEach(a => ga.appendChild(el("div", "newdev", "⚠ " + fmtT(a.t) + " · " + a.n + " / " + a.all)));
}
document.querySelectorAll(".u-fold").forEach(d => d.addEventListener("toggle", () => { if (d.open) tLoad(); }));
(async () => {
  try {
    await initAppearance(); modeRows(); $("#cn-qr").setAttribute("aria-label", t("Show as QR code")); $("#cn-qr").title = t("Show as QR code"); $("#cn-eye").setAttribute("aria-label", t("show password"));
    await load();
    const q = new URLSearchParams(location.search).get("auf"), f = $("#" + ({wache: "wache", tests: "tests", umgebung: "tests", adapter: "adapter"}[q] || "cn-x"));
    if (f) { f.open = true; const to = () => (q === "umgebung" ? $("#cn-umg") : f).scrollIntoView({block: "start"}); setTimeout(to, 60); setTimeout(to, 900); }
    setInterval(() => { if (document.hidden) return; if (OPEN.nets || OPEN.hot) wfLoad(); if (OPEN.nets) histLoad(); }, 10000);
  } finally { if (window.MWBAU) MWBAU.fertig("seite"); }
})();
</script>
</body></html>
"""
UI_PAGES.append("CN_PAGE")


def _cn_keys():
    """every text the page hands to t() / data-i18n"""
    k = set(re.findall(r'data-i18n="([^"]+)"', CN_PAGE)) | set(re.findall(r'\bt\("((?:[^"\\]|\\.)+)"\)', CN_PAGE))
    for a, b in re.findall(r'\bt\([^()"]*\? "([^"]+)" : "([^"]+)"\)', CN_PAGE):
        k |= {a, b}
    return {x.replace("&amp;", "&") for x in k} | {x for m in CN_MODES.values() for x in m}


def _pf_cn(out, active, page):                                 # PAGE_FILTERS: the texts of the page
    if "/*CNDE*/" in out:
        de = {k: DE[k] for k in sorted(_cn_keys() | set(_CN_DE)) if k in DE}
        de["Connection"] = "Verbindung"                         # (DE: «Anschluss», the plug of the GPS module)
        js = lambda d: json.dumps(d, ensure_ascii=False).replace("</", "<\\/")
        out = out.replace("/*CNDE*/", "Object.assign(I18N.de, " + js(de) + "); I18N.en = Object.assign(I18N.en || {}, " + js(CN_EN) + ");", 1)
    return out


PAGE_FILTERS.append(_pf_cn)


# ---- Pi window: Einstellungen › WLAN / Hotspot (570 _build_wifi_box): the sentence, the three ways, the automatic; the same questions ----------
def cn_tk_ask(app, kind, value=""):
    """the question before a change in the Pi window -> True = go on"""
    from tkinter import messagebox
    if "cn_ask" in globals():
        q = cn_ask(kind, value)
    else:                                                      # no zip: a short question, never a change without one
        q = {"title": "MoveEye", "plain": "\n\n" + (str(value) + "\n" if kind in ("connect", "forget", "prefer") else "") + tr("You could lose the connection to MoveEye.")}
    return bool(q) and bool(messagebox.askyesno(q["title"], q["plain"].split("\n\n", 1)[1], parent=app.root))


def cn_tk_own(app, on):
    """own Wi-Fi on / off by hand (also the two buttons in Kamera / Servos)"""
    if cn_tk_ask(app, "own_on" if on else "own_off"):
        hotspot_password(); netauto_pause(); hotspot_switch_later(on, 0.2)


def cn_tk_top(app, parent):
    if "cn_tk_fill" in globals():                              # (without the zip: the rows below it, as before)
        cn_tk_fill(app, parent)


# ---- the manual: one paragraph in «System & network», before the one about the phone hotspot (639zzzzy) -----------------------------------------
HELP_CN = {
    "de": '<p id="cn-help"><b>📶 Verbindung (Einstellungen → Netz &amp; Zugang → WLAN / Hotspot):</b> Eine Seite für alles, was MoveEye ins Netz bringt. Zuoberst steht, wo es gerade ist. Darunter die drei Wege als Karten: <b>WLAN</b>, <b>Handy-Hotspot</b> (auch per USB-Kabel) und <b>eigenes WLAN</b>; der aktive ist blau umrandet und zeigt die Adresse dieser Seite mit QR-Code. Vor jedem Wechsel fragt MoveEye nach und sagt, wie du danach wieder hineinkommst. Klappt der Wechsel in ein anderes Netz nicht, geht es nach etwa einer Minute zurück. Beim eigenen WLAN wechselt es nicht sicher von selbst zurück: Merke dir vorher Name und Passwort. Unter «Wenn kein Netz da ist» wählst du, was MoveEye dann macht. Schaltest du von Hand um, macht diese Automatik Pause, bis du auf «Wieder einschalten» tippst. Unten eingeklappt: WLAN-Wächter, Tests (Internet, WLAN-Umgebung), Adapter und Repeater. Mit einem LAN-Kabel steht oben «Kein WLAN, Internet geht». Im Pi-Fenster steht dasselbe unter Einstellungen → WLAN / Hotspot, Wächter und Tests öffnen dort den Browser.</p>',
    "en": '<p id="cn-help"><b>📶 Connection (Settings → Network &amp; access → Wi-Fi / hotspot):</b> one page for everything that brings MoveEye into the network. On top you see where it is right now. Below are the three ways as cards: <b>Wi-Fi</b>, <b>phone hotspot</b> (also over the USB cable) and <b>own Wi-Fi</b>; the one in use has a blue frame and shows the address of this page with a QR code. Before every change MoveEye asks and tells you how to get in again. If the change to another network does not work, it goes back after about a minute. With the own Wi-Fi it does not surely switch back by itself: note the name and password first. Under «When no network is there» you choose what MoveEye does then. If you switch by hand, this automatic pauses until you tap «Switch on again». Folded at the bottom: Wi-Fi guard, tests (internet, Wi-Fi around), adapters and repeater. With a LAN cable the top line says «No Wi-Fi, internet works». The Pi window shows the same under Settings → Wi-Fi / hotspot; guard and tests open the browser there.</p>',
    "fr": '<p id="cn-help"><b>📶 Connexion (Réglages → Réseau &amp; accès → Wi-Fi / point d’accès) :</b> une page pour tout ce qui relie MoveEye au réseau. En haut, tu vois où il se trouve maintenant. En dessous, les trois chemins sous forme de cartes : <b>Wi-Fi</b>, <b>point d’accès du portable</b> (aussi par câble USB) et <b>propre Wi-Fi</b> ; celui en service est encadré en bleu et montre l’adresse de cette page avec un code QR. Avant chaque changement, MoveEye demande confirmation et dit comment revenir. Si le passage à un autre réseau échoue, il revient après environ une minute. Avec le propre Wi-Fi, il ne revient pas à coup sûr tout seul : note d’abord le nom et le mot de passe. Sous « S’il n’y a pas de réseau », tu choisis ce que fait alors MoveEye. Si tu changes à la main, cet automatisme fait une pause jusqu’à « Réactiver ». Repliés en bas : surveillance du Wi-Fi, tests (Internet, Wi-Fi alentour), adaptateurs et répéteur. Avec un câble LAN, la ligne du haut dit « Pas de Wi-Fi, Internet fonctionne ». La fenêtre du Pi montre la même chose sous Réglages → Wi-Fi / point d’accès ; surveillance et tests y ouvrent le navigateur.</p>',
    "it": '<p id="cn-help"><b>📶 Connessione (Impostazioni → Rete &amp; accesso → Wi-Fi / hotspot):</b> una pagina per tutto ciò che porta MoveEye in rete. In alto vedi dove si trova adesso. Sotto ci sono le tre vie come schede: <b>Wi-Fi</b>, <b>hotspot del cellulare</b> (anche via cavo USB) e <b>Wi-Fi proprio</b>; quella in uso ha il bordo blu e mostra l’indirizzo di questa pagina con il codice QR. Prima di ogni cambio MoveEye chiede conferma e dice come rientrare. Se il passaggio a un’altra rete non funziona, torna indietro dopo circa un minuto. Con il Wi-Fi proprio non torna sicuramente da solo: annota prima nome e password. In «Se non c’è rete» scegli che cosa fa allora MoveEye. Se cambi a mano, questo automatismo va in pausa finché tocchi «Riattiva». Chiusi in basso: guardia Wi-Fi, test (Internet, Wi-Fi vicini), adattatori e ripetitore. Con un cavo LAN in alto si legge «Nessun Wi-Fi, Internet funziona». La finestra del Pi mostra lo stesso in Impostazioni → Wi-Fi / hotspot; guardia e test vi aprono il browser.</p>',
    "rm": '<p id="cn-help"><b>📶 Connexiun (Parameters → Rait &amp; access → WLAN / hotspot):</b> ina pagina per tut quai che porta MoveEye en la rait. Sisum vesas ti, nua ch’el è gist. Sutvart èn las trais vias sco cartas: <b>WLAN</b>, <b>hotspot dal telefonin</b> (er sur il cabel USB) ed <b>agen WLAN</b>; quella activa ha in ur blau e mussa l’adressa da questa pagina cun in code QR. Avant mintga midada dumonda MoveEye e di, co che ti vegns puspè en. Sche la midada en in’autra rait na va betg, returna el suenter var ina minuta. Tar l’agen WLAN na returna el betg segir da sez: noda ordavant num e pled-clav. Sut «Sch’i na dat nagina rait» tschernas ti, tge che MoveEye fa lura. Sche ti midas a maun, fa questa automatica pausa, fin che ti tutgas «Puspè activar». Giudim, faldà ensemen: guardian dal WLAN, tests (internet, WLAN enturn), adapters e repeater. Cun in cabel LAN stat sisum «Nagin WLAN, internet va». La fanestra dal Pi mussa il medem sut Parameters → WLAN / hotspot; guardian e tests avran là il navigatur.</p>',
}


def _help_cn(doc, lang):
    i = doc.find('<p id="hsp-help"')
    return doc if i < 0 or 'id="cn-help"' in doc else doc[:i] + HELP_CN[lang] + doc[i:]


_hp_en_cn = HELP_PAGE.find('<div lang="en">')
if _hp_en_cn > 0:
    HELP_PAGE = _help_cn(HELP_PAGE[:_hp_en_cn], "de") + _help_cn(HELP_PAGE[_hp_en_cn:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_cn(HELP_X[_L], _L)


def cn_selftest():
    """texts in 5 languages, the question for every kind, no password in the state"""
    miss = [k for k in _cn_keys() if k not in DE or any(k not in TRX[L] for L in ("fr", "it", "rm"))]
    assert not miss, "639zzzzzzzzzzzzzzx: texts missing: " + str(miss[:5])
    keep = CFG.get("hotspot_password")
    try:
        CFG["hotspot_password"] = "Testwort-77"
        for kind in CN_KINDS:
            for L in ("de", "en", "fr", "it", "rm"):
                q = cn_ask(kind, "auto" if kind == "mode" else "Testnetz-7", L)
                assert q and q["title"] and q["tail"] + q["text"] and "{" not in q["plain"], "639zzzzzzzzzzzzzzx: question " + kind
        assert "Testwort-77" not in json.dumps(cn_view("de"), ensure_ascii=False), "639zzzzzzzzzzzzzzx: password in the state"
    finally:
        CFG["hotspot_password"] = keep
    assert cn_ask("x") is None and cn_ask("mode", "x") is None and cn_ask("connect", "") is None
    assert "/api/verbindung" in LOCK_DENY_PATHS and "/api/verbindung" in APPKEY_DENY_PATHS
    assert any(it[0] == "wifi" and it[5:] == ["/settings/verbindung"] for _g, its in (MS_PAGES or {}).get("settings", []) for it in its) or not MS_PAGES
    assert HELP_PAGE.count('id="cn-help"') == 2 and all('id="cn-help"' in HELP_X[L] for L in ("fr", "it", "rm") if HELP_X.get(L)), "639zzzzzzzzzzzzzzx: manual"
    return "%d kinds of questions, 5 languages" % len(CN_KINDS)


SELFTEST_EXTRA.append(("Page «Verbindung» (639zzzzzzzzzzzzzzx)", cn_selftest))
