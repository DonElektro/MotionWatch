#@ MoveEye – Teil 639zzzzk_claude_zzzzzzzz_boxmikro: «Chatten mit Claude» – Mikrofon am Gerät: geht das Vorlesen über den MoveEye-Lautsprecher (Bluetooth-Box oder Lautsprecher am Pi), nimmt 🎙 das Mikrofon der Box (nur während der Aufnahme Freisprechen / HFP, danach zurück auf guten Klang / A2DP), sonst das USB-Mikrofon; dazu die Anleitung für Untertitel aus (Kopf gross) und den Sprechmodus. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: blinki, programm
#@ Einstieg: _639zzzzk_claude_zzzzzzzz_boxmikro_routes() (ROUTE_HOOKS: /api/claude/boxmic (POST)), ccbm_start(), ccbm_stop(), ccbm_card()
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/claude_sprechmodus_test.py, werkzeuge/dateimanager_test.py, werkzeuge/schliessen_alle_test.py, bkfrag_selftest, bks_selftest,
#@    ccbm_selftest
#@ Entscheide: Box-Mikrofon nur beim Sprechen (HFP während der Aufnahme, danach A2DP), Rückfall USB-Mikrofon; Untertitel aus = Kopf füllt den Bildschirm,
#@    mit Bild halb-halb; Sprechmodus kurz, ohne Symbole / Ampel (Besitzer 12.12.2026)
# ----------------------------------------------------------------------------
# Auftrag des Besitzers (12.12.2026, Entscheide wörtlich im Auftrag des Koordinators):
#  Mikrofon   «ich bin mit meiner Bluetooth-Box verbunden. Diese hätte auch ein Mikrofon verbaut und diese möchte ich jetzt nützen, wenn
#             Claude via Lautsprecher verbunden ist.» Entscheid: Box-Mikrofon NUR BEIM SPRECHEN an. Steht «🔊» im Chat auf «MoveEye-
#             Lautsprecher», nimmt der Knopf 🎙 das Mikrofon AM GERÄT statt des Handys:
#               - Bluetooth-Box gewählt (audio_out «bt:MAC»): beim Drücken die Karte der Box mit pactl auf Freisprechen schalten
#                 (Profil headset-head-unit[-msbc] / handsfree_head_unit), die Quelle der Box mit parec (sonst pw-record) aufnehmen
#                 (16 kHz mono), beim Loslassen zurück auf das Profil von vorher (A2DP, guter Klang). Kurze Pause beim Umschalten ist ok.
#               - Kann die Box kein Freisprechen, ist sie nicht verbunden oder fehlt pactl: klare Meldung und Rückfall auf das
#                 USB-Mikrofon (audio_in, dieselben Töne wie das Lauschen: AUDIO.listen). Ohne beides: klare Meldung, kein Fehler.
#             Die Aufnahme geht an die Spracherkennung von Blinki (blinki_stt_pcm), wird nie gespeichert; der Text kommt ins Eingabefeld
#             und geht wie bei der Handy-Aufnahme an Claude (Sprechmodus). Höchstens 20 s; ohne «stop» schaltet der Pi nach
#             CCBM_MAX_S + 10 s selbst zurück. Spricht Claude gerade am Gerät, hört er vorher auf.
#             Mit einer echten Box NICHT getestet (nur mit nachgestelltem pactl / parec / bluetoothctl: claude_sprechmodus_test.py).
#  Rechte     nur Administrator wie der ganze Chat (CC_PATHS, kein App-Schlüssel, nicht im Bedienermodus). Keine neue Einstellung.
#  Seite      der Knopf 🎙 der Seite /claude (Teil 639zzzzk_claude_chat_seite, recStart / bmStart) – am Handy weiter das Handy-Mikrofon,
#             ohne https ein klarer Hinweis mit Link auf die sichere Seite (https://…:5001).
# Test: werkzeuge/claude_sprechmodus_test.py (nachgestelltes pactl / parec / arecord, Ersatz-Spracherkennung; Browser 390 px).
# ----------------------------------------------------------------------------
# Programmtext: ein Literal (zd_exec) - nichts davon gehört zu Start, Schutz, Alarm, Update oder Reparatur.
CLAUDE_BOXMIKRO_PY = r'''CCBM_PATHS = ("/api/claude/boxmic",)
CC_PATHS = tuple(CC_PATHS) + CCBM_PATHS                        # the rights of 639zzzzk_claude_chat: only the administrator
APPKEY_DENY_PATHS.update(CCBM_PATHS)
LOCK_DENY_PATHS.update(CCBM_PATHS)
CCBM = {"lock": threading.RLock(), "on": False, "kind": "", "proc": None, "q": None, "buf": [], "t0": 0.0, "card": "", "old": "", "gen": 0,
        "src": "", "msg": "", "full": False}
CCBM_MAX_S = 20.0                                              # one recording at most (the page stops too)
CCBM_MIN_BYTES = 16000 * 2 * 4 // 10                           # 0.4 s
CCBM_HFP = ("headset-head-unit-msbc", "headset-head-unit", "headset-head-unit-cvsd", "handsfree_head_unit", "headset_head_unit")


def ccbm_bt_mac():
    """the Bluetooth box chosen as loudspeaker («bt:MAC») or ''"""
    out = str(CFG.get("audio_out") or "")
    return out[3:] if out.startswith("bt:") and BT_MAC_RE.match(out[3:]) else ""


def ccbm_card(mac):
    """the sound card of the box in the sound server -> {"name", "active", "profiles": [(name, available, has a source)]} or None"""
    if not shutil.which("pactl"):
        return None
    rc, out, _e = _run(["pactl", "list", "cards"], timeout=6)
    if rc != 0:
        return None
    key = mac.replace(":", "_").upper()
    card, sec = None, ""
    for line in (out or "").splitlines():
        if re.match(r"^\S", line):                             # «Card #45»: a new card
            if card and key in card["name"].upper():
                return card
            card, sec = {"name": "", "active": "", "profiles": []}, ""
            continue
        if card is None:
            continue
        s = line.strip()
        ind = len(line) - len(line.lstrip("\t"))
        if ind <= 1 and not line.startswith("  "):
            sec = ""
            if s.startswith("Name:"):
                card["name"] = s[5:].strip()
            elif s.startswith("Active Profile:"):
                card["active"] = s[15:].strip()
            elif s.startswith("Profiles:"):
                sec = "p"
            continue
        if sec == "p":
            m = re.match(r"^([\w.:+-]+):\s.*?\(sinks:\s*\d+,\s*sources:\s*(\d+)[^)]*?(?:available:\s*(\w+))?\)\s*$", s)
            if m:
                card["profiles"].append((m.group(1), (m.group(3) or "yes").lower() != "no", int(m.group(2)) > 0))
    if card and key in card["name"].upper():
        return card
    return None


def ccbm_hfp(card):
    """the hands-free profile of a card (best first: mSBC) or ''"""
    have = [p for p, av, src in card.get("profiles") or [] if av and src]
    for w in CCBM_HFP:
        if w in have:
            return w
    for p in have:                                             # other names of the same thing
        if re.search(r"head.?unit|handsfree|hfp|hsp", p, re.I) and not re.search(r"audio.?gateway|_ag\b|-ag\b", p, re.I):
            return p
    return ""


def ccbm_source(mac):
    """the microphone of the box in the sound server (not a «.monitor») or ''"""
    rc, out, _e = _run(["pactl", "list", "short", "sources"], timeout=5)
    key = mac.replace(":", "_").upper()
    for line in (out or "").splitlines():
        parts = line.split("\t")
        if len(parts) > 1 and key in parts[1].upper() and not parts[1].endswith(".monitor"):
            return parts[1]
    return ""


def ccbm_profile(card, prof):
    rc, _o, err = _run(["pactl", "set-card-profile", card, prof], timeout=8)
    return rc == 0, err


def _ccbm_back():
    """the box back to the profile from before (good sound) - also after an error"""
    with CCBM["lock"]:
        card, old = CCBM["card"], CCBM["old"]
        CCBM["card"] = CCBM["old"] = ""
    if card and old:
        ok_, err = ccbm_profile(card, old)
        log_event("sys", "Claude: Bluetooth box back to %s%s" % (old, "" if ok_ else " - failed: " + str(err)[:80]))


def _ccbm_read(proc, gen):
    """parec / pw-record -> the buffer (until stop or the limit)"""
    try:
        while CCBM["gen"] == gen and CCBM["on"]:
            b = proc.stdout.read(3200)
            if not b:
                break
            with CCBM["lock"]:
                if CCBM["gen"] == gen and CCBM["on"]:
                    CCBM["buf"].append(b)
                    if time.time() - CCBM["t0"] > CCBM_MAX_S:
                        CCBM["full"] = True; break
    except Exception:
        pass


def _ccbm_usb(q, gen):
    """the USB microphone (AUDIO.listen, the same sound as listening in) -> the buffer"""
    while CCBM["gen"] == gen and CCBM["on"]:
        try:
            b = q.get(timeout=0.3)
        except queue.Empty:
            continue
        with CCBM["lock"]:
            if CCBM["gen"] == gen and CCBM["on"]:
                CCBM["buf"].append(b)
                if time.time() - CCBM["t0"] > CCBM_MAX_S:
                    CCBM["full"] = True; break


def _ccbm_guard(gen):
    """no «stop» from the page (phone gone): end the recording and switch the box back"""
    time.sleep(CCBM_MAX_S + 10)
    if CCBM["gen"] == gen and CCBM["on"]:
        log_event("sys", "Claude: microphone at the device stopped by itself (no stop from the page)")
        _ccbm_end()


def _ccbm_end():
    """stop recording -> the sound (bytes); the box goes back to good sound"""
    with CCBM["lock"]:
        on, p, q = CCBM["on"], CCBM["proc"], CCBM["q"]
        CCBM.update(on=False, proc=None, q=None); CCBM["gen"] += 1
        pcm = b"".join(CCBM["buf"]); CCBM["buf"] = []
    if p is not None:
        try:
            p.terminate(); p.wait(timeout=3)
        except Exception:
            try:
                p.kill()
            except Exception:
                pass
    if q is not None and AUDIO is not None:
        try:
            AUDIO.unlisten(q)
        except Exception:
            pass
    _ccbm_back()
    return pcm if on else b""


def ccbm_start(L):
    """press 🎙 (🔊 = MoveEye loudspeaker): record at the device -> (ok, English reason, {"kind": box|usb, "note"})"""
    if not ccv_stt_ok():
        return False, "no speech recognition (set it up under Blinki)", {}
    b = blinki_listen_block()
    if b and b != "mic":
        return False, "not now: " + b, {}
    if CCV.get("on"):
        return False, "a conversation with Claude is running", {}
    if (globals().get("BLINKI_SES") or {}).get("on") or LISTEN.get("on"):
        return False, "a conversation with Blinki is running", {}
    if CCBM["on"]:
        _ccbm_end()                                            # an old recording (page reloaded): away
    try:
        claude_voice_cut("microphone")                         # Claude stops speaking at the device first
    except Exception:
        pass
    note, kind, proc, src = "", "", None, ""
    mac = ccbm_bt_mac()
    if mac:
        card = ccbm_card(mac) if shutil.which("pactl") else None
        hfp = ccbm_hfp(card) if card else ""
        if not shutil.which("pactl"):
            note = "pactl is missing - the microphone of the box cannot be switched on"
        elif card is None:
            note = "the Bluetooth box is not connected"
        elif not hfp:
            note = "the box has no hands-free profile (HFP) - its microphone cannot be used"
        else:
            old = card["active"] if card["active"] and card["active"] != hfp else ""
            ok_, err = ccbm_profile(card["name"], hfp) if card["active"] != hfp else (True, "")
            if not ok_:
                note = "the box could not switch to hands-free (HFP)"
                log_event("sys", "Claude: box to hands-free failed: %s" % str(err)[:80])
            else:
                with CCBM["lock"]:
                    CCBM["card"], CCBM["old"] = card["name"], (old or next((p for p, av, _s in card["profiles"] if p.startswith("a2dp") and av), ""))
                t1 = time.time()
                while time.time() - t1 < 4 and not src:
                    src = ccbm_source(mac)
                    if not src:
                        time.sleep(0.2)
                if src and shutil.which("parec"):
                    cmd = ["parec", "--raw", "--format=s16le", "--rate=16000", "--channels=1", "-d", src]
                elif src and shutil.which("pw-record"):
                    cmd = ["pw-record", "--target", src, "--rate", "16000", "--channels", "1", "--format", "s16", "-"]
                else:
                    cmd = None
                    note = "the microphone of the box did not appear" if not src else "parec is missing (sudo apt install pulseaudio-utils)"
                if cmd:
                    try:
                        proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
                        kind = "box"
                    except OSError:
                        note = "the microphone of the box could not be opened"
                if not kind:
                    _ccbm_back()
    q = None
    if not kind:
        if AUDIO is not None and CFG.get("audio_in"):
            q = AUDIO.listen(); kind = "usb"
        else:
            why = tr(note or "no microphone at the device", L) + tr(" - and no USB microphone is chosen" if note else " (choose one under Sound, or set 🔊 to «Phone»)", L)
            return False, why, {"done": True}                  # already in the language of the page
    with CCBM["lock"]:
        CCBM.update(on=True, kind=kind, proc=proc, q=q, buf=[], t0=time.time(), src=src, msg=note, full=False)
        CCBM["gen"] += 1; gen = CCBM["gen"]
    if proc is not None:
        threading.Thread(target=_ccbm_read, args=(proc, gen), daemon=True, name="claude-boxmic").start()
    else:
        threading.Thread(target=_ccbm_usb, args=(q, gen), daemon=True, name="claude-usbmic").start()
    threading.Thread(target=_ccbm_guard, args=(gen,), daemon=True, name="claude-mic-guard").start()
    log_event("web", "Claude: microphone at the device on (%s%s)" % (kind, ", " + note if note else ""))
    return True, "", {"kind": kind, "note": note}


def ccbm_stop(L):
    """let go of 🎙: stop, the box back to good sound, speech recognition -> (text, English reason)"""
    with CCBM["lock"]:
        was = CCBM["on"]
    if not was:
        return "", "no recording runs"
    pcm = _ccbm_end()
    if len(pcm) < CCBM_MIN_BYTES:
        return "", "Hold the button while you speak."
    txt, err = blinki_stt_pcm(pcm, L)
    pcm = b""
    return txt, err


def _639zzzzk_claude_zzzzzzzz_boxmikro_routes(app, reply, body):   # + 639zzzzk_claude_zzzzzzzz_boxmikro: /api/claude/boxmic
    from flask import g

    @app.route("/api/claude/boxmic", methods=["POST"])
    def ccbm_api():
        d = body(); L = norm_lang(d.get("lang") or CFG.get("lang")); a = str(d.get("action") or "state")
        if getattr(g, "role", "admin") != "admin" or getattr(g, "appkey", None) or CFG.get("lock_on"):
            return reply({"ok": False, "error": tr("Only the administrator can chat with Claude (not with an app key, not in operator mode).", L)}, 403)
        if a == "start":
            ok_, err, x = ccbm_start(L)
            out = {"ok": ok_, "error": (err if x.get("done") else tr_err(err, L)) if err else None}
            if ok_:
                out.update(kind=x["kind"], note=tr_err(x["note"], L) if x["note"] else "")
            return reply(out, 200 if ok_ else 409)
        if a == "stop":
            txt, err = ccbm_stop(L)
            return reply({"ok": bool(txt), "text": txt, "error": tr_err(err, L) if err and not txt else None}, 200 if txt else 400)
        if a == "state":
            return reply({"ok": True, "on": bool(CCBM["on"]), "kind": CCBM["kind"] if CCBM["on"] else "", "box": bool(ccbm_bt_mac()),
                          "usb": bool(CFG.get("audio_in"))})
        return reply({"ok": False, "error": tr("unknown action", L)}, 400)


ROUTE_HOOKS.append(_639zzzzk_claude_zzzzzzzz_boxmikro_routes)


# ---- texts (Deutsch, Français, Italiano, Rumantsch) -------------------------------------------------------------------------------
CCBM_TX = {
    "pactl is missing - the microphone of the box cannot be switched on": (
        "pactl fehlt – das Mikrofon der Box lässt sich nicht einschalten", "pactl manque – impossible d’allumer le micro de l’enceinte",
        "manca pactl – non si può accendere il microfono della cassa", "pactl manca – il microfon da la box na po betg vegnir envidà"),
    "the Bluetooth box is not connected": ("die Bluetooth-Box ist nicht verbunden", "l’enceinte Bluetooth n’est pas connectée",
                                           "la cassa Bluetooth non è collegata", "la box Bluetooth n’è betg colliada"),
    "the box has no hands-free profile (HFP) - its microphone cannot be used": (
        "die Box kann kein Freisprechen (HFP) – ihr Mikrofon geht nicht", "l’enceinte n’a pas de mode mains libres (HFP) – son micro ne marche pas",
        "la cassa non ha il vivavoce (HFP) – il suo microfono non funziona", "la box n’ha nagin profil da tschantschar senza maun (HFP) – ses microfon na funcziuna betg"),
    "the box could not switch to hands-free (HFP)": ("die Box liess sich nicht auf Freisprechen (HFP) umschalten",
                                                     "l’enceinte n’a pas pu passer en mains libres (HFP)", "la cassa non è passata al vivavoce (HFP)",
                                                     "la box n’ha betg pudì midar sin tschantschar senza maun (HFP)"),
    "the microphone of the box did not appear": ("das Mikrofon der Box ist nicht erschienen", "le micro de l’enceinte n’est pas apparu",
                                                 "il microfono della cassa non è comparso", "il microfon da la box n’è betg cumparì"),
    "parec is missing (sudo apt install pulseaudio-utils)": ("parec fehlt (sudo apt install pulseaudio-utils)", "parec manque (sudo apt install pulseaudio-utils)",
                                                            "manca parec (sudo apt install pulseaudio-utils)", "parec manca (sudo apt install pulseaudio-utils)"),
    "the microphone of the box could not be opened": ("das Mikrofon der Box liess sich nicht öffnen", "impossible d’ouvrir le micro de l’enceinte",
                                                      "impossibile aprire il microfono della cassa", "il microfon da la box n’ha betg pudì vegnir avert"),
    "no microphone at the device": ("kein Mikrofon am Gerät", "pas de micro sur l’appareil", "nessun microfono sull’apparecchio", "nagin microfon a l’apparat"),
    " - and no USB microphone is chosen": (" – und kein USB-Mikrofon gewählt", " – et aucun micro USB choisi", " – e nessun microfono USB scelto",
                                           " – e nagin microfon USB tschernì"),
    " (choose one under Sound, or set 🔊 to «Phone»)": (" (unter Ton eines wählen oder 🔊 auf «Handy» stellen)",
                                                         " (en choisir un sous Son, ou mettre 🔊 sur «Téléphone»)",
                                                         " (sceglierne uno sotto Suono, o mettere 🔊 su «Telefono»)",
                                                         " (tscherna in sut Tun, u metta 🔊 sin «Telefonin»)"),
    "no recording runs": ("es läuft keine Aufnahme", "aucun enregistrement en cours", "nessuna registrazione in corso", "i na va nagina registraziun"),
    "The microphone at MoveEye starts …": ("Das Mikrofon am MoveEye startet …", "Le micro du MoveEye démarre …", "Il microfono del MoveEye si avvia …",
                                           "Il microfon dal MoveEye cumenza …"),
    "Speak now - the box listens; let go to send": ("Sprich jetzt – die Box hört zu; loslassen = senden", "Parle maintenant – l’enceinte écoute ; relâcher = envoyer",
                                                    "Parla ora – la cassa ascolta; rilascia = invia", "Discurra ussa – la box taidla; laschar liber = trametter"),
    "Speak now - the microphone at MoveEye listens; let go to send": (
        "Sprich jetzt – das Mikrofon am MoveEye hört zu; loslassen = senden", "Parle maintenant – le micro du MoveEye écoute ; relâcher = envoyer",
        "Parla ora – il microfono del MoveEye ascolta; rilascia = invia", "Discurra ussa – il microfon dal MoveEye taidla; laschar liber = trametter"),
    "No access to the microphone. iPhone: Safari › aA › Website Settings › Microphone › Allow. Or set 🔊 to «MoveEye loudspeaker» - then the microphone at the device listens (box or USB).": (
        "Kein Zugriff aufs Mikrofon. iPhone: Safari › aA › Website-Einstellungen › Mikrofon › Erlauben. Oder 🔊 auf «MoveEye-Lautsprecher» stellen – dann hört das Mikrofon am Gerät zu (Box oder USB).",
        "Pas d’accès au micro. iPhone : Safari › aA › Réglages du site › Micro › Autoriser. Ou mettre 🔊 sur «Haut-parleur MoveEye» – le micro de l’appareil écoute alors (enceinte ou USB).",
        "Nessun accesso al microfono. iPhone: Safari › aA › Impostazioni sito › Microfono › Consenti. Oppure metti 🔊 su «Altoparlante MoveEye» – allora ascolta il microfono dell’apparecchio (cassa o USB).",
        "Nagin access al microfon. iPhone: Safari › aA › Parameters da la pagina › Microfon › Permetter. U metta 🔊 sin «Autpledader MoveEye» – lura taidla il microfon a l’apparat (box u USB)."),
}
hx_register(CCBM_TX)
_CC_DE.update({_k: DE.get(_k, _k) for _k in CCBM_TX})

# ---- the manual: three points in «Claude as a face» -------------------------------------------------------------------------------
_HELP_CCBM = {
    "de": ('<li><b>Untertitel aus:</b> «📝 Untertitel» aus – der Kopf füllt den freien Bildschirm. Zeigt Claude ein Bild oder eine Karte, '
           'teilt sich der Platz halb-halb (Handy hoch: Kopf oben, Bild unten; quer / PC: Kopf links, Bild rechts). Untertitel an: wie bisher.</li>'
           '<li><b>Sprechmodus:</b> wird die Antwort vorgelesen (Gesicht, 🎙), antwortet Claude kurz und ohne Symbole; beim Vorlesen fallen '
           'Emojis und die Zeile «Ampel: …» (samt dem Rest darunter) weg. Im Chat (💬) bleibt alles wie gewohnt.</li>'
           '<li><b>Mikrofon am Gerät:</b> steht 🔊 auf «MoveEye-Lautsprecher», hört beim Gedrückthalten von 🎙 das Mikrofon am Gerät zu: '
           'bei einer Bluetooth-Box ihr eingebautes Mikrofon (nur während du sprichst auf Freisprechen / HFP, danach wieder guter Klang – kurze '
           'Pause beim Umschalten), sonst das USB-Mikrofon. Kann die Box kein Freisprechen, kommt eine Meldung und das USB-Mikrofon hört zu. '
           'Sonst nimmt 🎙 das Handy-Mikrofon – das geht nur auf der sicheren Seite <code>https://…:5001</code>. Mit einer echten Box noch nicht getestet.</li>'),
    "en": ('<li><b>Subtitles off:</b> «📝 Subtitles» off – the head fills the free screen. When Claude shows a picture or a card, the space is '
           'shared half and half (phone upright: head on top, picture below; sideways / PC: head left, picture right). Subtitles on: as before.</li>'
           '<li><b>Speaking mode:</b> when the answer is read aloud (face, 🎙), Claude answers briefly and without symbols; reading aloud leaves out '
           'emojis and the line «Ampel: …» (with the rest below it). In the chat (💬) everything stays as usual.</li>'
           '<li><b>Microphone at the device:</b> when 🔊 is set to «MoveEye loudspeaker», holding 🎙 listens with the microphone at the device: '
           'with a Bluetooth box its built-in microphone (hands-free / HFP only while you speak, then good sound again – a short pause while '
           'switching), otherwise the USB microphone. If the box cannot do hands-free, a message comes and the USB microphone listens. '
           'Otherwise 🎙 takes the phone microphone – only on the secure page <code>https://…:5001</code>. Not yet tested with a real box.</li>'),
    "fr": ('<li>Sous-titres désactivés : la tête remplit l’écran ; avec une image ou une carte, moitié-moitié (téléphone debout : tête en haut, '
           'image en bas ; couché / PC : à gauche / à droite). Mode parlé (visage, 🎙) : Claude répond brièvement, sans symboles ; la lecture '
           'saute les emojis et la ligne «Ampel : …». Micro de l’appareil : si 🔊 est sur «Haut-parleur MoveEye», 🎙 écoute avec le micro de '
           'l’enceinte Bluetooth (mains libres / HFP seulement pendant que tu parles) ou le micro USB ; sinon le micro du téléphone (seulement '
           'sur la page sécurisée <code>https://…:5001</code>). Pas encore testé avec une vraie enceinte.</li>'),
    "it": ('<li>Sottotitoli spenti: la testa riempie lo schermo; con un’immagine o una scheda, metà-metà (telefono verticale: testa sopra, '
           'immagine sotto; orizzontale / PC: sinistra / destra). Modalità parlata (volto, 🎙): Claude risponde in breve, senza simboli; la '
           'lettura salta emoji e la riga «Ampel: …». Microfono dell’apparecchio: se 🔊 è su «Altoparlante MoveEye», 🎙 ascolta con il microfono '
           'della cassa Bluetooth (vivavoce / HFP solo mentre parli) o il microfono USB; altrimenti il microfono del telefono (solo sulla pagina '
           'sicura <code>https://…:5001</code>). Non ancora provato con una cassa vera.</li>'),
    "rm": ('<li>Suttitels deactivads: il chau emplenescha il visur; cun in maletg u ina carta, mez-mez (telefonin dretg: chau sura, maletg '
           'sutvart; per traviers / PC: sanestra / dretga). Modus da discurrer (fatscha, 🎙): Claude respunda curt, senza simbols; cun leger '
           'avant mancan ils emojis e la lingia «Ampel: …». Microfon a l’apparat: sche 🔊 è sin «Autpledader MoveEye», taidla 🎙 cun il microfon '
           'da la box Bluetooth (senza maun / HFP mo durant che ti discurras) u cun il microfon USB; uschiglio il microfon dal telefonin (mo sin '
           'la pagina segira <code>https://…:5001</code>). Anc betg testà cun ina box vaira.</li>'),
}


def _help_ccbm(doc, lang):
    i = doc.find('<section id="claude-face"')
    if i < 0 or not _HELP_CCBM.get(lang) or _HELP_CCBM[lang] in doc:
        return doc
    j_ = doc.find("</ul></section>", i)
    return doc[:j_] + _HELP_CCBM[lang] + doc[j_:] if j_ > 0 else doc


_hp_en_ccbm = HELP_PAGE.find('<div lang="en">') if isinstance(HELP_PAGE, str) else -1
if _hp_en_ccbm > 0:
    HELP_PAGE = _help_ccbm(HELP_PAGE[:_hp_en_ccbm], "de") + _help_ccbm(HELP_PAGE[_hp_en_ccbm:], "en")
for _L in ("fr", "it", "rm"):
    if isinstance(HELP_X, dict) and HELP_X.get(_L):
        HELP_X[_L] = _help_ccbm(HELP_X[_L], _L)


def ccbm_selftest():
    assert all(DE.get(k) and all(TRX[L].get(k) for L in ("fr", "it", "rm")) for k in CCBM_TX), "texts in 5 languages"
    assert not any("ß" in x for v in CCBM_TX.values() for x in v), "Swiss German: no ß"
    for r in ("view", "family", "kid", "custom"):
        assert not any(role_allows(r, p, "POST", {}) for p in CCBM_PATHS), "only the administrator: " + r
    assert all(p in APPKEY_DENY_PATHS and p in LOCK_DENY_PATHS and p in CC_PATHS for p in CCBM_PATHS)
    assert _HELP_CCBM["de"] in HELP_PAGE and _HELP_CCBM["en"] in HELP_PAGE
    assert ccbm_hfp({"profiles": [("off", True, False), ("a2dp-sink", True, False), ("headset-head-unit", True, True)]}) == "headset-head-unit"
    assert ccbm_hfp({"profiles": [("a2dp-sink", True, False), ("headset-head-unit", False, True)]}) == ""
    assert ccbm_hfp({"profiles": [("a2dp_sink", True, False), ("handsfree_head_unit", True, True)]}) == "handsfree_head_unit"
    assert "speaking mode" in CC_VOICE_SYS and "Ampel" in CC_VOICE_SYS and "plain spoken sentences" in CC_VOICE_SYS
    return "microphone at the device (box hands-free only while recording, USB instead), rights, texts, manual"


SELFTEST_EXTRA.append(("Chat with Claude: microphone at the device / box (639zzzzk_claude_zzzzzzzz_boxmikro)", ccbm_selftest))
'''
zd_exec(CLAUDE_BOXMIKRO_PY, '639zzzzk_claude_zzzzzzzz_boxmikro.py')
