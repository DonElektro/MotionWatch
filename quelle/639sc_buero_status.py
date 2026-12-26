#@ MoveEye – Teil 639sc: «Status fürs Büro ablegen» – der Zustand von MoveEye als kleine Datei ~/Public/moveeye-status.json (ab Werk aus). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: programm, web, fenster
#@ Einstieg: buero_status() (Inhalt der Datei), bst_look() (Anzahl Probleme), bst_write(), bst_tick(), bst_start() (Aufruf in 410, MotionWatch.__init__), Einstellung buero_status_on
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/buero_status_test.py, bst_selftest
#@ Entscheide: (Besitzer 24.12.2026, Codewort 17:03) ab Werk aus; nur für den eigenen Benutzer lesbar (0600); «ausgeloest» nur, solange eine Person
#@   im Bild und der Schutz scharf ist; Claude-Guthaben nur in Prozent, ohne Budget gar nicht (Codewort 24.12.2026, 22:24); beim Ausschalten einmal «an»: false; Schalter in Web und Pi-Fenster, nicht im Simulator;
#@   dazu Stufe, Probleme (nur die Anzahl), letzter Alarm, freier Speicher, Strom, läuft seit (Codewort 26.12.2026, 02:18);
#@   der letzte echte Alarm bleibt über einen Neustart gemerkt (26.12.2026)
# ----------------------------------------------------------------------------
#   * Die Datei fürs Büro: nur schreiben, nie lesen. Inhalt GENAU die Schlüssel BST_KEYS, mit Monatsbudget dazu BST_CREDIT (Rest in %, Stufe, «wieder voll
#     ab»; nie Beträge, nie das Budget; Rechnung: 639zzzzk ck_brief) – nie Standort, Bilder, Namen, Adressen, Passwörter, ntfy-Themen.
#   * Die Werte kommen aus STATE wie bei MQTT (270 MqttBridge.state), MQTT muss dafür nicht eingeschaltet sein. Unbekannt = null.
#   * Eigener Faden: die Kamera wartet nie auf die Karte. Neu geschrieben wird alle BST_EVERY s und bei einer Änderung, höchstens alle
#     BST_GAP s (eine flackernde Erkennung soll die Speicherkarte schonen). Akku, Temperatur, Guthaben, freier Speicher, «seit»
#     und letzter Alarm allein lösen kein Schreiben aus (BST_QUIET).
#   * «probleme»: Zeilen der Selbstdiagnose (health_check 120) mit Problem oder Hinweis, nur die Anzahl. Einmal pro Minute und nur, wenn
#     eingeschaltet, im eigenen Faden und ausserhalb von BST["lock"]: hängt ein Laufwerk, wartet das saubere Ende nicht darauf.
#   * «letzter_alarm»: der Zeitpunkt, an dem die Status-LED zuletzt auf Alarm ging (163a led_alarm: nur bei scharfem Schutz; Person, Wärme,
#     Geräusch, Sensor, Sabotage / Diebstahl, fehlende Wertsache; nicht Voralarm, erwartete Gäste, Übungen, Simulator / Test-Postfach). Dauerhaft (Besitzer 26.12.2026 «Dauerhaft merken»):
#     letzter_alarm.json im Datenordner, nur {"t": ms}, geschrieben nur nach einem Alarm (höchstens einmal pro Minute und beim Beenden) oder
#     wenn die Uhr gestellt wurde. Nicht aus Vorhandenem: die Nachrichtenliste (065) lässt sich leeren und kennt keinen Alarm ohne
#     Nachricht, die Alarm-Spuren (180) nur Personen (gespeichert erst mit dem nächsten Bild danach). 0 = noch nie.
#   * «seit» und «letzter_alarm» werden mit der Uhr gemessen, die nie springt, und wandern mit, wenn die Uhr des Pi gestellt wird.
#   * Zuerst die Nachbardatei (0600, O_EXCL + O_NOFOLLOW), dann os.replace: wer liest, sieht nie eine halbe Datei, und ein Link am Ziel
#     wird ersetzt, nicht verfolgt.
#   * Aus: einmal {"schema": 1, "t": …, "an": false}; auch beim sauberen Beenden (atexit). Nach Absturz, Pause oder Stromausfall bleibt
#     der letzte Stand liegen – das Büro nimmt alles, was älter als 3 Min. ist, als «aus».
#   * Programmtext in der Zusatz-ZIP (BST_PY, zd_exec): ohne ZIP fehlen Schalter und Datei, die Einstellung bleibt gespeichert.
#   * Nie in der Demo und beim Host; eine Testversion NEBEN der richtigen schreibt nicht (639zzzzzzzu testv_fixed).
# ----------------------------------------------------------------------------
CFG.setdefault("buero_status_on", False); DEFAULTS.setdefault("buero_status_on", False)
FACTORY_CFG.setdefault("buero_status_on", False)

BST_PY = r'''
BST_EVERY = 60.0                                          # s: at least this often
BST_GAP = 5.0                                             # s: at most this often, also when things change all the time
BST_FILE = ("~", "Public", "moveeye-status.json")
BST_KEYS = ("schema", "t", "an", "version", "alarm", "person", "bewegung", "tier", "aufnahme", "akku", "temperatur",
            "stufe", "probleme", "letzter_alarm", "frei_gb", "strom", "seit")
BST_QUIET = ("t", "akku", "temperatur", "guthaben", "frei_gb", "seit", "letzter_alarm")      # a change of these alone writes nothing
BST_KEEP_GAP = 60.0                                       # s: the moment of the last alarm goes to the card at most this often
BST_CREDIT = ("guthaben", "guthaben_stufe", "guthaben_neu")                            # only with a budget per month, else left out
BST_ALARM = {"disarmed": "aus", "arming": "wird scharf", "armed": "scharf"}
BST_LEVEL = {"watch": "wachsam", "full": "voll"}
BST = {"on": False, "last": None, "last_t": 0.0, "started": False, "stop": False, "lock": threading.Lock(),
       "probleme": None, "look_t": None, "ms": {}, "kept": None, "kept_t": None, "start": time.monotonic() - max(0.0, time.time() - START)}

TOGGLES.append(("Web stream", "buero_status_on", "Store the status for the office"))
SIMPLE_KEYS.add("buero_status_on")                        # «Simple» shows it too (web and window)
BST_HELP = ("Writes the state of MoveEye into the file moveeye-status.json in the folder «Public» of this device: protection, person, movement, "
            "animal, recording, battery, temperature, level, number of problems, last alarm, free storage, power supply, running since and, with a monthly budget, the remaining Claude credit in percent (never amounts). Every minute and at every change, only readable for the own user. Never in it: "
            "location, pictures, names, addresses or passwords.")
SET_HELP["buero_status_on"] = (BST_HELP, "Off.")

# key = English text: (Deutsch, Français, Italiano, Rumantsch)
_HX_BST = {
    "Store the status for the office": (
        "Status fürs Büro ablegen", "Déposer l’état pour le bureau", "Salvare lo stato per l’ufficio", "Deponer il stadi per il biro"),
    BST_HELP: (
        "Schreibt den Zustand von MoveEye in die Datei moveeye-status.json im Ordner «Public» auf diesem Gerät: Schutz, Person, Bewegung, Tier, "
        "Aufnahme, Akku, Temperatur, Stufe, Anzahl Probleme, letzter Alarm, freier Speicher, Strom, läuft seit und bei einem Monatsbudget das restliche Claude-Guthaben in Prozent (nie Beträge). Jede Minute und bei jeder Änderung, nur für den eigenen Benutzer lesbar. Nie darin: Standort, Bilder, "
        "Namen, Adressen oder Passwörter.",
        "Écrit l’état de MoveEye dans le fichier moveeye-status.json du dossier « Public » de cet appareil : protection, personne, mouvement, "
        "animal, enregistrement, batterie, température, niveau, nombre de problèmes, dernière alarme, mémoire libre, alimentation, en marche depuis et, avec un budget mensuel, le crédit Claude restant en pour cent (jamais de montants). Chaque minute et à chaque changement, lisible seulement par le propre utilisateur. "
        "Jamais dedans : lieu, images, noms, adresses ou mots de passe.",
        "Scrive lo stato di MoveEye nel file moveeye-status.json nella cartella «Public» di questo dispositivo: protezione, persona, movimento, "
        "animale, registrazione, batteria, temperatura, livello, numero di problemi, ultimo allarme, memoria libera, alimentazione, attivo da e, con un budget mensile, il credito Claude rimanente in percento (mai importi). Ogni minuto e a ogni cambiamento, leggibile solo dal proprio utente. Mai dentro: "
        "posizione, immagini, nomi, indirizzi o password.",
        "Scriva il stadi da MoveEye en la datoteca moveeye-status.json en l’ordinatur «Public» sin quest apparat: protecziun, persuna, moviment, "
        "animal, registraziun, accu, temperatura, nivel, dumber da problems, ultim alarm, memoria libra, alimentaziun, en funcziun dapi e, cun in budget mensil, il credit da Claude che resta en pertschient (mai imports). Mintga minuta e tar mintga midada, legibel mo per l’agen utilisader. Mai lien: lieu, maletgs, "
        "nums, adressas u pleds-clav."),
}
hx_register(_HX_BST)


def _bst_num(v, digits=0):
    """a plain finite number or None (null): never True / False, never text"""
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
        return None
    return round(float(v), digits) if digits else int(round(v))


def bst_credit():
    """the remaining Claude credit from the cost calculation (639zzzzk): percent, level, date - {} without a budget; never amounts"""
    try:
        s = ck_status()
        g = ck_gauge(s["left"], s["budget"])
        if g["gpct"] is None or g["lvl"] not in ("g", "y", "r"):
            return {}
        return {"guthaben": int(g["gpct"]), "guthaben_stufe": g["lvl"], "guthaben_neu": str(s["next"])[:10]}
    except Exception as e:                                # the rest of the file is more important than this
        log_quiet("buero.credit", e)
        return {}


def bst_look(now):
    """once a minute: how many lines of the self-check are a problem or a hint - only the number; None = not known.
    Without BST["lock"]: the self-check looks at the drives, the clean end must never wait for that."""
    if BST["look_t"] is not None and now - BST["look_t"] < BST_EVERY:
        return
    BST["look_t"] = now
    try:
        BST["probleme"] = sum(1 for x in health_check("de")["items"] if x.get("level") in ("bad", "warn"))
    except Exception as e:
        BST["probleme"] = None
        log_quiet("buero.probleme", e)


def _bst_ms(name, mono):
    """wall time in ms of a moment of time.monotonic(): always the same number, it only moves when the clock was set (5 s and more)"""
    ms = int((time.time() - (time.monotonic() - mono)) * 1000)
    old = BST["ms"].get(name)
    if old is None or old[0] != mono or abs(ms - old[1]) > 5000:
        old = BST["ms"][name] = (mono, ms)
    return old[1]


def _bst_keep_file():
    return os.path.join(DATA_DIR, "letzter_alarm.json")


def bst_kept():
    """the last real alarm of the runs before (ms), 0 = never; read once"""
    if BST["kept"] is None:
        BST["kept"] = 0
        try:
            with open(_bst_keep_file(), encoding="utf-8") as f:
                v = json.load(f)["t"]
            BST["kept"] = max(0, _bst_num(v) or 0)
        except (OSError, ValueError, KeyError, TypeError) as e:
            log_quiet("buero.alarm_load", e, gone_ok=True)
    return BST["kept"]


def bst_last_alarm():
    """the last real alarm in ms: of this run, else the kept one; 0 = never"""
    last = LED.get("alarm_last")
    return bst_kept() if last is None else _bst_ms("alarm", last)


def bst_keep(now, end=False):
    """after an alarm: its moment to the card (own thread, small file, neighbour file first) - nothing without an alarm"""
    ms = bst_last_alarm()
    if abs(ms - bst_kept()) <= 5000 or (BST["kept_t"] is not None and now - BST["kept_t"] < BST_KEEP_GAP and not end):
        return
    BST["kept_t"] = now                                   # also after an error: again in a minute
    p = _bst_keep_file()
    try:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p + ".neu", "w", encoding="utf-8") as f:
            json.dump({"t": ms}, f)
            f.flush(); os.fsync(f.fileno())
        os.replace(p + ".neu", p)
        BST["kept"] = ms
    except OSError as e:
        log_quiet("buero.alarm_save", e)


def buero_status(on=True):
    """the content of the file; the values as MqttBridge.state (270), but true / false / number / null"""
    d = {"schema": 1, "t": int(time.time() * 1000), "an": bool(on)}
    if not on:
        return d
    persons, present, rec = STATE.get("persons"), STATE.get("present"), STATE.get("recording")
    alarm = BST_ALARM.get(STATE.get("arm_state")) if ARM.get("pk_state") else None      # before the first arm_tick (130): not known yet
    if alarm == "scharf" and persons:
        alarm = "ausgeloest"
    d.update(version=APP_VERSION, alarm=alarm, person=None if persons is None else bool(persons),
             bewegung=None if present is None else "motion" in present, tier=None if present is None else "animal" in present,
             aufnahme=None if rec is None else bool(rec),
             akku=_bst_num((STATE.get("battery") or {}).get("pct")), temperatur=_bst_num(STATE.get("cpu_temp"), 1))
    free, sup = (STATE.get("disk") or {}).get("free_mb"), STATE.get("supply") or {}
    d.update(stufe=BST_LEVEL.get(protect_level()) if alarm not in (None, "aus") else None, probleme=BST["probleme"],
             letzter_alarm=bst_last_alarm(), frei_gb=None if _bst_num(free) is None else _bst_num(free / 1024, 1),
             strom=not sup.get("uv_now") if sup.get("known") else None, seit=_bst_ms("start", BST["start"]))
    d.update(bst_credit())
    return d


def bst_write(d):
    """neighbour file (0600) first, then renamed. True = written; an error only goes into the log (throttled)"""
    path = os.path.join(os.path.expanduser(BST_FILE[0]), *BST_FILE[1:])
    tmp = os.path.join(os.path.dirname(path), "." + os.path.basename(path) + ".neu")
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if os.path.lexists(tmp):
            os.unlink(tmp)                                # left over from a power cut (or a link: only the link goes)
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(json.dumps(d, ensure_ascii=False, allow_nan=False) + "\n")
        os.replace(tmp, path)
        return True
    except (OSError, ValueError) as e:                    # no right to write, card full, a folder in the way …
        log_quiet("buero.status", e)
        try:
            os.unlink(tmp)
        except OSError:                                   # quiet: there was none
            pass
        return False


def bst_tick(now=None):
    """one look (every second, own thread): write when it is time or when something changed; off = once «an»: false"""
    now = time.monotonic() if now is None else now
    if CFG.get("buero_status_on") and not BST["stop"]:
        bst_look(now)
    with BST["lock"]:
        if BST["stop"]:
            return
        bst_keep(now)                                     # also while the switch is off: the office may come later
        since = now - BST["last_t"]
        if CFG.get("buero_status_on"):
            d = buero_status()
            cmp = {k: v for k, v in d.items() if k not in BST_QUIET}
            if BST["last"] is None or since >= BST_EVERY or (cmp != BST["last"] and since >= BST_GAP):
                BST["last"], BST["last_t"] = cmp, now     # also after an error: the next try in a minute or at the next change
                BST["on"] = bst_write(d) or BST["on"]
        elif BST["on"]:
            if BST["last"] is not None or since >= BST_EVERY:
                BST["last"], BST["last_t"] = None, now
                BST["on"] = not bst_write(buero_status(False))   # not possible: again in a minute
        else:
            BST["last"] = None


def bst_end():
    """clean end of the program (atexit): the office sees at once that MoveEye is off"""
    if BST["lock"].acquire(timeout=2.0):
        try:
            BST["stop"] = True
            bst_keep(time.monotonic(), end=True)
            if BST["on"]:
                BST["on"] = not bst_write(buero_status(False))
        finally:
            BST["lock"].release()


def bst_loop():
    while not BST["stop"]:
        try:
            bst_tick()
        except Exception as e:
            log_quiet("buero.loop", e)
        time.sleep(1.0)


def bst_start():
    """from MotionWatch.__init__ (410); never in the demo or on the web host"""
    if BST["started"] or DEMO["on"] or (globals().get("HOST") or {}).get("on"):
        return
    BST["started"] = True
    atexit.register(bst_end)
    threading.Thread(target=bst_loop, daemon=True, name="bueroStatus").start()


# the manual: one paragraph in «Tipps & Tricks»
BST_HELP_JS = r"""{
"de": "<p id=\"buero-help\"><b>🗂 Status fürs Büro ablegen:</b> Unter Einstellungen → Netz &amp; Zugang → Web-Stream (ab Werk aus, auch im Pi-Fenster). MoveEye schreibt dann jede Minute und bei jeder Änderung die kleine Datei <code>moveeye-status.json</code> in den Ordner <code>Public</code> auf diesem Gerät: Schutz (aus, wird scharf, scharf, ausgelöst), Person, Bewegung, Tier, Aufnahme, Akku, Temperatur, Stufe (wachsam oder voll), Anzahl Probleme und Hinweise der Selbstdiagnose (nur die Zahl), letzter Alarm bei eingeschaltetem Schutz (seit dem Start von MoveEye), freier Speicher, Strom (ob gerade Unterspannung herrscht), seit wann MoveEye läuft und, wenn du bei den Cloud-Kosten ein Monatsbudget eingetragen hast, das restliche Claude-Guthaben in Prozent (nie Beträge). Nur der eigene Benutzer kann sie lesen. Standort, Bilder, Namen, Adressen und Passwörter stehen nie darin. Beim Ausschalten steht darin nur noch, dass MoveEye nichts mehr ablegt.</p>",
"en": "<p id=\"buero-help\"><b>🗂 Store the status for the office:</b> under Settings → Network &amp; access → Web stream (off by default, also in the Pi window). MoveEye then writes the small file <code>moveeye-status.json</code> into the folder <code>Public</code> on this device every minute and at every change: protection (off, arming, armed, triggered), person, movement, animal, recording, battery, temperature, level (watchful or full), number of problems and hints of the self-check (only the number), last alarm while protected (since MoveEye started), free storage, power supply (whether there is under-voltage right now), since when MoveEye has been running and, if you entered a monthly budget under the cloud costs, the remaining Claude credit in percent (never amounts). Only the own user can read it. Location, pictures, names, addresses and passwords are never in it. When you switch it off, the file only says that MoveEye no longer stores anything.</p>",
"fr": "<p id=\"buero-help\"><b>🗂 Déposer l’état pour le bureau :</b> sous Réglages → Réseau et accès → Flux web (désactivé d’usine, aussi dans la fenêtre du Pi). MoveEye écrit alors chaque minute et à chaque changement le petit fichier <code>moveeye-status.json</code> dans le dossier <code>Public</code> de cet appareil : protection (désactivée, en cours d’activation, active, déclenchée), personne, mouvement, animal, enregistrement, batterie, température, niveau (vigilant ou complet), nombre de problèmes et d’avis de l’autodiagnostic (seulement le nombre), dernière alarme avec la protection active (depuis le démarrage de MoveEye), mémoire libre, alimentation (s’il y a une sous-tension en ce moment), depuis quand MoveEye fonctionne et, si un budget mensuel est saisi dans les coûts du cloud, le crédit Claude restant en pour cent (jamais de montants). Seul le propre utilisateur peut le lire. Lieu, images, noms, adresses et mots de passe n’y figurent jamais. Une fois désactivé, le fichier dit seulement que MoveEye n’y dépose plus rien.</p>",
"it": "<p id=\"buero-help\"><b>🗂 Salvare lo stato per l’ufficio:</b> in Impostazioni → Rete e accesso → Flusso web (disattivato di fabbrica, anche nella finestra del Pi). MoveEye scrive allora ogni minuto e a ogni cambiamento il piccolo file <code>moveeye-status.json</code> nella cartella <code>Public</code> di questo dispositivo: protezione (disattivata, in attivazione, attiva, scattata), persona, movimento, animale, registrazione, batteria, temperatura, livello (vigile o completo), numero di problemi e avvisi dell’autodiagnosi (solo il numero), ultimo allarme con la protezione attiva (dall’avvio di MoveEye), memoria libera, alimentazione (se in questo momento c’è sottotensione), da quando MoveEye è in funzione e, se hai inserito un budget mensile nei costi cloud, il credito Claude rimanente in percento (mai importi). Solo il proprio utente può leggerlo. Posizione, immagini, nomi, indirizzi e password non ci sono mai. Quando lo disattivi, il file dice solo che MoveEye non salva più niente.</p>",
"rm": "<p id=\"buero-help\"><b>🗂 Deponer il stadi per il biro:</b> sut Parameters → Rait ed access → Stream web (da fabrica ora, er en la fanestra dal Pi). MoveEye scriva lura mintga minuta e tar mintga midada la pitschna datoteca <code>moveeye-status.json</code> en l’ordinatur <code>Public</code> sin quest apparat: protecziun (ora, vegn activada, activa, scatinada), persuna, moviment, animal, registraziun, accu, temperatura, nivel (vigilant u cumplain), dumber da problems ed avis da l’autodiagnosa (mo il dumber), ultim alarm cun la protecziun activa (dapi l’avviament da MoveEye), memoria libra, alimentaziun (sch’i dat gist ussa sutatensiun), dapi cura che MoveEye funcziuna e, sche ti has endatà in budget mensil tar ils custs dal cloud, il credit da Claude che resta en pertschient (mai imports). Mo l’agen utilisader po leger ella. Lieu, maletgs, nums, adressas e pleds-clav n’èn mai lien. Cun deactivar stat en la datoteca mo pli che MoveEye na depona nagut pli.</p>"
}"""


def _help_bst(doc, p):
    i = doc.find('<section id="tips"') if p and isinstance(doc, str) and 'id="buero-help"' not in doc else -1
    j = doc.find("</section>", i) if i >= 0 else -1
    return doc[:j] + p + doc[j:] if j >= 0 else doc


try:                                                        # (without the data zip the pages are short stand-ins - nothing to do)
    _bst_h = json.loads(BST_HELP_JS or "{}")
    _bst_en = HELP_PAGE.find('<div lang="en">')
    if _bst_h and _bst_en > 0:
        HELP_PAGE = _help_bst(HELP_PAGE[:_bst_en], _bst_h["de"]) + _help_bst(HELP_PAGE[_bst_en:], _bst_h["en"])
    for _L in ("fr", "it", "rm"):
        if _bst_h and HELP_X.get(_L):
            HELP_X[_L] = _help_bst(HELP_X[_L], _bst_h[_L])
except Exception as _e:
    print(f"639sc help: {_e}")


def bst_selftest():
    assert DEFAULTS.get("buero_status_on") is False and any(x[:2] == ("Web stream", "buero_status_on") for x in TOGGLES), "639sc: switch, off by default"
    assert tuple(k for k in buero_status() if k not in BST_CREDIT) == BST_KEYS and tuple(bst_credit()) in ((), BST_CREDIT) and buero_status(False).keys() == {"schema", "t", "an"}, "639sc: exactly the agreed keys"
    assert _bst_num(True) is None and _bst_num(float("nan")) is None and _bst_num("5") is None and _bst_num(52.26, 1) == 52.3 and _bst_num(86.4) == 86
    assert all(DE.get(k) and all(TRX[L_].get(k) for L_ in ("fr", "it", "rm")) for k in _HX_BST), "639sc: texts"
    assert HELP_PAGE.count('id="buero-help"') == 2 and all('id="buero-help"' in HELP_X[x] for x in ("fr", "it", "rm") if HELP_X.get(x)), "639sc: manual"
    return "exactly %d values, off by default, texts, manual" % len(BST_KEYS)


SELFTEST_EXTRA.append(("Status for the office: small file, off by default (639sc)", bst_selftest))
'''

zd_exec(BST_PY, "639sc_buero_status.py")
