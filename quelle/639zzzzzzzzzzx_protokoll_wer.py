#@ MoveEye – Teil 639zzzzzzzzzzx: Protokoll «wer hat wann was geändert» (Besitzer 15.12.2026) – pro geänderter Einstellung eine Zeile «<Benutzer>: <Einstellung> alt → neu» (Pi-Fenster / Tasten: «am Pi»), zusammengefasst nach 10 s Ruhe, Geheimes nur «geändert», Sammelzeile bei Sicherung / Werkseinstellungen / Umzug / Bedienermodus, «Login: <Benutzer> (<Gerät>)» höchstens 1 pro Stunde. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: programm, rechte
#@ Einstieg: audit_web_begin() / audit_web_end() (before_request / teardown_request in 550), audit_login_req() (remote_seen in 550),
#@   audit_as(AUDIT_PI) (Fenster 570 / 571a / 585, Zusatztasten 639zzzzzzzzzzt), audit_bulk_begin() / audit_bulk_end() (import_settings und
#@   _settings_migrations in 040, lock_restore in 390, factory_reset in 586), audit_secret() (AUDIT_SECRET_KEYS / AUDIT_SECRET_RE in 040), audit_flush()
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/protokoll_wer_test.py, audit_selftest
#@ Entscheide: Auftrag des Besitzers 15.12.2026 17:19 (Codewort): Zeile «<Benutzer>: <Einstellung> alt → neu», Benutzer = angemeldeter
#@   Web-Benutzer (sonst «admin»), Pi-Fenster / Tasten = «am Pi»; gleiche Einstellung + gleicher Absender erst nach 10 s Ruhe, zurück
#@   auf den Ausgangswert = keine Zeile; Geheimes nur «geändert» (lieber zu viel); viele auf einmal = eine Sammelzeile, Programm-interne
#@   Änderungen nicht; Login höchstens 1 pro Benutzer + Gerät pro Stunde, localhost-Programme nicht; Logout nur mit Abmelden-Knopf
#@   (gibt es nicht: nichts gebaut); keine Push-Meldungen; nichts entfernen
# ----------------------------------------------------------------------------
# Wie es geht (ohne Hüllen):
#   * Ein «Absender» gilt für den Faden, der gerade etwas tut: eine Web-Anfrage (POST …) mit dem angemeldeten Benutzer (550:
#     audit_web_begin / audit_web_end), ein Knopf im Pi-Fenster oder eine Zusatztaste (audit_as(AUDIT_PI)). Am Anfang wird der Wert
#     jeder Einstellung gemerkt, am Ende verglichen: was sich geändert hat, geht mit diesem Absender in den Zwischenspeicher.
#   * Einstellungen = was in TOGGLES / SLIDERS / TEXTS steht (Name von dort, in der Sprache des Geräts). Zähler, Zeitstempel,
#     Zustände, die MoveEye selbst setzt, stehen dort nicht – und ohne Absender (Programm-Fäden) wird nichts verglichen.
#     AUDIT_SKIP: Einstellungen, die MoveEye laufend selbst ändert (Kopf-Position) – nie protokolliert.
#   * Zwischenspeicher je (Absender, Einstellung): der erste alte Wert bleibt, der neue wird ersetzt; geschrieben wird, wenn 10 s
#     (AUDIT_GAP_S) nichts mehr kam. Gleich wie am Anfang = keine Zeile.
#   * Viele auf einmal (Sicherung laden, Werkseinstellungen, Umzug beim Start, Bedienermodus beendet): audit_bulk_begin / _end zählt
#     die geänderten Einstellungen -> eine Zeile «<wer>: N Einstellungen geändert (<Grund>)»; der Vergleich der Anfrage beginnt danach neu.
# ----------------------------------------------------------------------------
import contextlib as _audit_ctx

AUDIT_GAP_S = 10.0                       # Besitzer: zusammenfassen, erst schreiben, wenn 10 s keine weitere Änderung kam
AUDIT_LOGIN_GAP_S = 3600.0               # Besitzer: Login höchstens 1 Zeile pro Benutzer + Gerät pro Stunde
AUDIT_PI = "\x00pi"                      # Absender «am Pi» (Fenster, Tasten am Gerät) - im Protokoll in der Sprache des Geräts
AUDIT_SYS = "MoveEye"                    # Absender der Umzüge beim Start
AUDIT_SKIP = {"pan", "tilt", "fullscreen", "web_stream", "web_password", "rain_mode"}   # MoveEye ändert sie selbst laufend / nie gespeichert
AUDIT_SKIP_PATHS = {"/api/move", "/api/stick", "/api/mover", "/api/simplay"}   # Steuern des Kopfs (viele Anfragen pro Sekunde, keine Einstellung)
AUDIT_EXTRA_KEYS = set()                 # spätere Teile: Einstellungen ohne Eintrag in TOGGLES / SLIDERS / TEXTS, die trotzdem zählen
AUDIT = {"lock": threading.Lock(), "pend": {}, "thread": None, "keys": None, "keys_n": -1, "labels": {}, "login": {}}
_AUDIT_TL = threading.local()
_AUDIT_NONE = ("\x00none",)


def audit_keys():
    """the settings that are protocolled (key -> English label), cached until TOGGLES / SLIDERS / TEXTS change"""
    n = len(TOGGLES) + len(SLIDERS) + len(TEXTS) + len(AUDIT_EXTRA_KEYS)
    if AUDIT["keys"] is None or AUDIT["keys_n"] != n:
        lab = {}
        for row in list(TEXTS) + list(SLIDERS) + list(TOGGLES):          # the switch / slider label wins over the text label
            try:
                lab[row[1]] = str(row[2])
            except (IndexError, TypeError):
                pass
        for k in list(TEXT_SPECS) + list(AUDIT_EXTRA_KEYS):
            lab.setdefault(k, k)
        AUDIT["labels"] = lab
        AUDIT["keys"] = frozenset(k for k in lab if k not in AUDIT_SKIP and k not in VOLATILE)
        AUDIT["keys_n"] = n
    return AUDIT["keys"]


def audit_label(key, lang=None):
    """the readable name of a setting (in the language of the device), otherwise the key"""
    audit_keys()
    lb = AUDIT["labels"].get(key)
    return tr(lb, lang or CFG.get("lang")) if lb and lb != key else str(key)


def audit_secret(key):
    """True = only «changed», never a value (passwords, PINs, keys, tokens, ntfy topics, addresses, place ... - lieber zu viel)"""
    k = str(key or "")
    if k in AUDIT_SECRET_KEYS or AUDIT_SECRET_RE.search(k):
        return True
    try:
        return (TEXT_SPECS.get(k) or ("",))[0] == "secret"
    except Exception:
        return True


def _audit_freeze(v):
    if isinstance(v, (dict, list, tuple, set)):
        try:
            return ("\x00J", json.dumps(sorted(v) if isinstance(v, set) else v, sort_keys=True, default=str, ensure_ascii=False))
        except (TypeError, ValueError):
            return ("\x00J", repr(v))
    return v


def audit_snap():
    return {k: _audit_freeze(CFG.get(k, _AUDIT_NONE)) for k in audit_keys()}


def audit_diff(snap):
    """[(key, old, new)] of the settings that differ from the snapshot"""
    now = audit_snap()
    return [(k, snap.get(k, _AUDIT_NONE), v) for k, v in now.items() if snap.get(k, _AUDIT_NONE) != v]


# ---- who is doing it: a request, a window action, a button ---------------------------------------------------------------------
def audit_begin(who):
    st = getattr(_AUDIT_TL, "st", None)
    if st is None:
        st = _AUDIT_TL.st = []
    st.append({"who": who, "snap": None if st else audit_snap()})      # nested: the outer one compares


def audit_end():
    st = getattr(_AUDIT_TL, "st", None)
    if not st:
        return 0
    sc = st.pop()
    if sc["snap"] is None:
        return 0
    ch = audit_diff(sc["snap"])
    for k, a, b in ch:
        audit_note(sc["who"], k, a, b)
    return len(ch)


@_audit_ctx.contextmanager
def audit_as(who):
    """with audit_as(AUDIT_PI): … - what changes inside is protocolled with this sender"""
    audit_begin(who)
    try:
        yield
    finally:
        try:
            audit_end()
        except Exception as e:
            log_event("sys", f"Log «who changed what»: {type(e).__name__}: {e}"[:150])


def audit_who_now():
    st = getattr(_AUDIT_TL, "st", None)
    return st[0]["who"] if st else None


def audit_who_text(who, lang=None):
    return tr("at the Pi", lang or CFG.get("lang")) if who == AUDIT_PI else str(who or "admin")


def audit_web_who(g_):
    return str(getattr(g_, "user", "") or "admin")               # as before (who_did_it): without a user name «admin»


def audit_web_begin(request, g_):
    """before_request (550): a request that may change something -> compare the settings before / after"""
    if request.method in ("GET", "HEAD", "OPTIONS") or request.path in AUDIT_SKIP_PATHS:
        return
    try:
        audit_begin(audit_web_who(g_))
        g_.audit_on = True
    except Exception as _qe:
        log_quiet("log.audit", _qe)


def audit_web_end(g_):
    """teardown_request (550), also after an error"""
    try:
        if getattr(g_, "audit_on", False):
            g_.audit_on = False
            audit_end()
    except Exception as e:
        log_event("sys", f"Log «who changed what»: {type(e).__name__}: {e}"[:150])


# ---- the lines: collect, then write after 10 s without a further change -------------------------------------------------------
def audit_note(who, key, old, new, now=None):
    now = time.monotonic() if now is None else now
    with AUDIT["lock"]:
        e = AUDIT["pend"].get((who, key))
        if e is None:
            AUDIT["pend"][(who, key)] = {"old": old, "new": new, "t": now}
        else:
            e["new"] = new; e["t"] = now
    _audit_thread()


def _audit_thread():
    if AUDIT["thread"] is not None:
        return
    def run():
        while True:
            time.sleep(1.0)
            try:
                audit_flush()
            except Exception as e:
                log_event("sys", f"Log «who changed what»: {type(e).__name__}: {e}"[:150])
    with AUDIT["lock"]:
        if AUDIT["thread"] is None:
            AUDIT["thread"] = threading.Thread(target=run, daemon=True, name="audit-flush")
            AUDIT["thread"].start()


def audit_value(key, v, lang=None):
    """a value for the line: on / off, number, choice (its name), «text», list (short)"""
    lang = lang or CFG.get("lang")
    if v is _AUDIT_NONE or v == _AUDIT_NONE or v is None:
        return "–"
    if isinstance(v, bool):
        return tr("on", lang) if v else tr("off", lang)
    if isinstance(v, float):
        return ("%.4f" % v).rstrip("0").rstrip(".") or "0"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, tuple) and len(v) == 2 and v[0] == "\x00J":
        s = v[1]
        return s if len(s) <= 60 else s[:57] + "…"
    s = str(v)
    try:
        lab = dict(text_choice_pairs(key)).get(s) if (TEXT_SPECS.get(key) or ("",))[0] == "enum" else None
    except Exception:
        lab = None
    if lab:
        return tr(str(lab), lang)
    s = s.replace("\n", " ")
    return "«" + (s if len(s) <= 40 else s[:39] + "…") + "»"


def audit_line(who, key, old, new, lang=None):
    w = audit_who_text(who, lang)
    if audit_secret(key):
        return f"{w}: {audit_label(key, lang)} {tr('changed (not shown)', lang or CFG.get('lang'))}"
    return f"{w}: {audit_label(key, lang)} {audit_value(key, old, lang)} → {audit_value(key, new, lang)}"


def audit_kind(who):
    return "sys" if who in (AUDIT_PI, AUDIT_SYS) else "web"


def audit_flush(now=None, all_=False):
    """write the lines whose last change is 10 s old (all_ = all, e.g. at the end). Back to the start value = no line."""
    now = time.monotonic() if now is None else now
    with AUDIT["lock"]:
        due = [(k, e) for k, e in AUDIT["pend"].items() if all_ or now - e["t"] >= AUDIT_GAP_S]
        for k, _e in due:
            AUDIT["pend"].pop(k, None)
    n = 0
    for (who, key), e in sorted(due, key=lambda x: x[1]["t"]):
        if e["old"] == e["new"]:
            continue
        log_event(audit_kind(who), audit_line(who, key, e["old"], e["new"]))   # only the log: no push message (Besitzer)
        n += 1
    return n


try:
    import atexit as _audit_atexit
    _audit_atexit.register(lambda: audit_flush(all_=True))       # MoveEye stops / restarts: what waits is still written
except Exception:
    pass


# ---- many at once: one line ------------------------------------------------------------------------------------------------------
def audit_bulk_begin():
    """before many changes at once; returns the snapshot (None inside another one: the outer one counts)"""
    lst = [t for t in (getattr(_AUDIT_TL, "bulk", None) or []) if time.monotonic() - t < 300]   # never stuck after an error
    _AUDIT_TL.bulk = lst + [time.monotonic()]
    if lst:
        return None
    try:
        return audit_snap()
    except Exception:
        return None


def audit_bulk_end(snap, why, who=None):
    """«<who>: N settings changed (<why>)» - who: given, else the sender of this thread, else «am Pi» (window) / «admin»"""
    lst = getattr(_AUDIT_TL, "bulk", None) or []
    _AUDIT_TL.bulk = lst[:-1]
    if snap is None:
        return 0
    try:
        n = len(audit_diff(snap))
        st = getattr(_AUDIT_TL, "st", None)
        if st and st[0]["snap"] is not None:
            st[0]["snap"] = audit_snap()                         # the request / window action: no single lines for these
        if not n:
            return 0
        w = who or audit_who_now() or (AUDIT_PI if threading.current_thread() is threading.main_thread() else "admin")
        log_event(audit_kind(w), f"{audit_who_text(w)}: " + (trf("1 setting changed ({why})", why=tr(why)) if n == 1
                                                         else trf("{n} settings changed ({why})", n=n, why=tr(why))))
        return n
    except Exception as e:
        log_event("sys", f"Log «who changed what»: {type(e).__name__}: {e}"[:150])
        return 0


# ---- login: at most one line per user + device per hour -------------------------------------------------------------------------
def audit_device(th, ip):
    """(id, name) of the device: the trusted device (own name if renamed), else the name in Tailscale, else the address"""
    e = trust_entry_by_h(th) if th else None
    if e is not None:
        return trust_dev(e), trust_dev_name(e)
    try:
        nm = (REMOTE.get("names") or {}).get(ip)
    except Exception:
        nm = None
    return ip, str(nm or ip or "?")


def audit_login_req(request, g_, now=None):
    """remote_seen (550), after a successful login: «Login: <user> (<device>)». Programs on the Pi itself (app key, internal
    header, no browser login) not - as the remote access message (042, 4.93.0). Without a web password nobody logs in."""
    try:
        if not web_pw_active() or getattr(g_, "user", None) is None:
            return False                                         # no password / guest link / public address
        user = str(getattr(g_, "user", "") or "admin")
        th = str(getattr(g_, "trust_h", "") or "")
        ip = request.remote_addr or ""
        if ip in _LOOPBACK:
            xff = request.headers.get("X-Forwarded-For")
            if xff:
                ip = xff.split(",")[0].strip()[:45] or ip       # behind Tailscale serve / a tunnel: the real address
            elif getattr(g_, "appkey", None) or request.headers.get("X-MoveEye-Intern") or not th:
                return False                                     # a program on the Pi itself
        did, dname = audit_device(th, ip)
        now = time.time() if now is None else now
        k = (user.lower(), did)
        with AUDIT["lock"]:
            if now - AUDIT["login"].get(k, -1e18) < AUDIT_LOGIN_GAP_S:
                return False
            AUDIT["login"][k] = now
            if len(AUDIT["login"]) > 500:
                for x in sorted(AUDIT["login"], key=AUDIT["login"].get)[:250]:
                    AUDIT["login"].pop(x, None)
        log_event("web", f"Login: {user} ({dname})")              # only the log: no push message (Besitzer)
        return True
    except Exception as e:
        log_event("sys", f"Log «who changed what» (login): {type(e).__name__}: {e}"[:150])
        return False


# ---- texts (5 languages) ---------------------------------------------------------------------------------------------------------
_HX_AUDIT = {
    "at the Pi": ("am Pi", "sur le Pi", "sul Pi", "vi dal Pi"),
    "{n} settings changed ({why})": ("{n} Einstellungen geändert ({why})", "{n} réglages modifiés ({why})", "{n} impostazioni modificate ({why})",
                                     "{n} parameters midads ({why})"),
    "backup restored": ("Sicherung zurückgespielt", "sauvegarde restaurée", "backup ripristinato", "copia da segirezza restaurada"),
    "factory settings": ("Werkseinstellungen", "réglages d'usine", "impostazioni di fabbrica", "parameters da fabrica"),
    "settings migration": ("Einstellungs-Umzug", "reprise des anciens réglages", "migrazione delle impostazioni", "midada dals parameters"),
    "operator mode ended": ("Bedienermodus beendet", "mode opérateur terminé", "modalità operatore terminata", "modus d'operatur terminà"),
    "changed (not shown)": ("geändert", "modifié", "modificato", "midà"),
    "1 setting changed ({why})": ("1 Einstellung geändert ({why})", "1 réglage modifié ({why})", "1 impostazione modificata ({why})",
                                  "1 parameter midà ({why})"),
}
hx_register(_HX_AUDIT)


# ---- the manual: one paragraph at the end of «Privacy & security» (5 languages) --------------------------------------------------
HELP_AUDIT = {
    "de": '<p id="protokoll-wer-help"><b>📜 Wer hat was geändert? (ab 4.97.0):</b> Das Ereignisprotokoll (Art «Web») zeigt jede geänderte '
          'Einstellung mit dem Benutzer, z. B. «Don: Empfindlichkeit 5 → 7»; im Pi-Fenster oder mit den Tasten am Gerät steht «am Pi». '
          'Mehrere Änderungen derselben Einstellung ergeben eine Zeile, sobald 10 s nichts mehr kommt; kommt der Wert auf den Anfang zurück, '
          'gibt es keine Zeile. Passwörter, PINs, Schlüssel, Tokens, ntfy-Themen, Adressen und der Ort stehen nur als «geändert», nie mit Wert. '
          'Sicherung laden, Werkseinstellungen, Bedienermodus beenden und Umzüge beim Start geben eine Sammelzeile «N Einstellungen geändert». '
          'Anmeldungen: «Login: Don (Dons iPhone)», höchstens einmal pro Stunde und Gerät; Programme am Pi selbst nicht. Keine Push-Meldungen.</p>',
    "en": '<p id="protokoll-wer-help"><b>📜 Who changed what? (from 4.97.0):</b> The event log (kind «Web») shows every changed setting with '
          'the user, e.g. «Don: Sensitivity 5 → 7»; in the window on the Pi or with the buttons on the device it says «at the Pi». Several '
          'changes of the same setting give one line as soon as nothing more comes for 10 s; if the value goes back to the start, there is no '
          'line. Passwords, PINs, keys, tokens, ntfy topics, addresses and the place only appear as «changed», never with a value. Loading a '
          'backup, factory settings, ending the operator mode and migrations at the start give one line «N settings changed». Logins: '
          '«Login: Don (Don\'s iPhone)», at most once per hour and device; programs on the Pi itself not. No push messages.</p>',
    "fr": '<p id="protokoll-wer-help"><b>📜 Qui a changé quoi ? (dès 4.97.0) :</b> Le journal (type « Web ») montre chaque réglage modifié avec '
          'l’utilisateur, p. ex. « Don : Sensibilité 5 → 7 » ; dans la fenêtre du Pi ou avec les boutons de l’appareil : « sur le Pi ». Plusieurs '
          'changements du même réglage donnent une ligne dès que rien ne vient pendant 10 s ; si la valeur revient au départ, aucune ligne. Mots de '
          'passe, PIN, clés, jetons, thèmes ntfy, adresses et lieu n’apparaissent que comme « modifié », jamais avec la valeur. Charger une sauvegarde, '
          'réglages d’usine, fin du mode opérateur et reprises au démarrage donnent une ligne « N réglages modifiés ». Connexions : « Login : Don '
          '(iPhone de Don) », au plus une fois par heure et appareil ; pas les programmes sur le Pi lui-même. Pas de notifications push.</p>',
    "it": '<p id="protokoll-wer-help"><b>📜 Chi ha cambiato cosa? (da 4.97.0):</b> Il registro eventi (tipo «Web») mostra ogni impostazione '
          'modificata con l’utente, p. es. «Don: Sensibilità 5 → 7»; nella finestra del Pi o con i tasti sul dispositivo: «sul Pi». Più modifiche '
          'della stessa impostazione danno una riga appena per 10 s non arriva altro; se il valore torna a quello iniziale, nessuna riga. Password, '
          'PIN, chiavi, token, argomenti ntfy, indirizzi e luogo compaiono solo come «modificato», mai con il valore. Caricare un backup, impostazioni '
          'di fabbrica, fine della modalità operatore e migrazioni all’avvio danno una riga «N impostazioni modificate». Accessi: «Login: Don (iPhone '
          'di Don)», al massimo una volta all’ora e per dispositivo; non i programmi sul Pi stesso. Nessuna notifica push.</p>',
    "rm": '<p id="protokoll-wer-help"><b>📜 Tgi ha midà tge? (a partir da 4.97.0):</b> Il protocol (gener «Web») mussa mintga parameter midà '
          'cun l’utilisader, p. ex. «Don: Sensibilitad 5 → 7»; en la fanestra dal Pi u cun ils buttuns vi da l’apparat: «vi dal Pi». Pliras '
          'midadas dal medem parameter dattan ina lingia uschespert che durant 10 s na vegn nagut pli; turna la valur a l’entschatta, na datti '
          'nagina lingia. Pleds-clav, PIN, clavs, tokens, temas ntfy, adressas e lieu cumparan mo sco «midà», mai cun la valur. Chargiar ina copia '
          'da segirezza, parameters da fabrica, terminar il modus d’operatur e midadas a l’aviar dattan ina lingia «N parameters midads». '
          'Annunzias: «Login: Don (iPhone da Don)», maximalmain ina giada per ura ed apparat; betg ils programs sin il Pi sez. Naginas '
          'notificaziuns push.</p>',
}


def _help_audit(doc, lang):
    i = doc.find('<section id="privacy"')
    if i < 0 or 'id="protokoll-wer-help"' in doc:
        return doc
    j = doc.find("</section>", i)
    return doc[:j] + HELP_AUDIT[lang] + doc[j:] if j >= 0 else doc


_hp_en_audit = HELP_PAGE.find('<div lang="en">') if isinstance(HELP_PAGE, str) else -1
if _hp_en_audit > 0:
    HELP_PAGE = _help_audit(HELP_PAGE[:_hp_en_audit], "de") + _help_audit(HELP_PAGE[_hp_en_audit:], "en")
for _L in ("fr", "it", "rm"):
    if isinstance(HELP_X, dict) and HELP_X.get(_L):
        HELP_X[_L] = _help_audit(HELP_X[_L], _L)


# ---- self-test ---------------------------------------------------------------------------------------------------------------------
def audit_selftest():
    """one line per change, 10 s coalescing, back = no line, secrets only «changed», bulk line, texts"""
    keep_pend = dict(AUDIT["pend"]); AUDIT["pend"].clear()
    lines = []
    base = log_event
    g_ = globals()
    try:
        g_["log_event"] = lambda kind, text: lines.append((kind, text))
        k = next(k for _s, k, _l, _lo, _hi, _st in SLIDERS if k in CFG and k not in AUDIT_SKIP and not audit_secret(k))
        audit_note("Don", k, 5, 6, now=100.0); audit_note("Don", k, 6, 7, now=105.0)
        assert audit_flush(now=114.0) == 0, "not yet: less than 10 s since the last change"
        assert audit_flush(now=115.5) == 1 and lines[-1][1].endswith(" 5 → 7") and lines[-1][1].startswith("Don: "), lines
        audit_note("Don", k, 5, 6, now=200.0); audit_note("Don", k, 6, 5, now=201.0)
        assert audit_flush(now=300.0) == 0, "back to the start value: no line"
        for s_ in ("web_password", "lock_pin", "protect_pin", "notify_url", "ntfy_topic_info", "telegram_token", "latitude", "app_keys"):
            assert audit_secret(s_), s_
        audit_note(AUDIT_PI, "lock_pin", "1234", "9876", now=400.0)
        audit_flush(now=420.0)
        assert "1234" not in lines[-1][1] and "9876" not in lines[-1][1] and lines[-1][1].endswith(tr("changed (not shown)")), lines[-1]
        assert lines[-1][0] == "sys" and lines[-1][1].startswith(tr("at the Pi") + ": ")
        assert tr("at the Pi", "de") == "am Pi" and tr("{n} settings changed ({why})", "rm").startswith("{n} parameters")
        assert 'id="protokoll-wer-help"' in HELP_PAGE
    finally:
        g_["log_event"] = base
        AUDIT["pend"].clear(); AUDIT["pend"].update(keep_pend)
    return "one line per change, 10 s coalescing, back = no line, secrets only «changed», «am Pi», texts, manual"


SELFTEST_EXTRA.append(("Log «who changed what»: lines, coalescing, secrets (639zzzzzzzzzzx)", audit_selftest))
