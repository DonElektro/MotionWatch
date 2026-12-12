#@ MoveEye – Teil 639zzzzzzzp: «PDF lesen einrichten» – pdftotext (Paket poppler-utils) für Claude (Rucksack-Ordner «🤖 Claude») und das Vorlesen: Zeile in der Selbstdiagnose, Knopf im Chat und in der Selbstdiagnose (nur Administrator), einmal nach einem Update still im Hintergrund versuchen; auf dem Host (Webspace) nur eine Meldung. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: blinki, medien, programm
#@ Einstieg: _ra_639zzzzzzzp_pdf_einrichten() (ROLE_HOOKS), _639zzzzzzzp_routes() (ROUTE_HOOKS: /api/pdf_tools (POST)), pdf_which(),
#@    pdf_missing_note()
#@ Überschreibt: cc_state (639zzzzk_claude_zzzzzzz_profile), health_check (639zzzzw_host_demo)
#@ Startet: –
#@ Tests: werkzeuge/pdf_einrichten_test.py, werkzeuge/rollen_gleich_test.py, pdf_selftest
#@ Entscheide: pdftotext (poppler-utils) selbst installieren, damit Claude PDFs im Rucksack lesen kann (Besitzer 03.12.2026)
# ----------------------------------------------------------------------------
# Auftrag des Besitzers (03.12.2026, kleiner Fix, freigegeben): Claude soll PDFs im Rucksack-Ordner lesen können; dafür braucht der
# Pi «pdftotext» (poppler-utils). MoveEye installiert es selbst, auf demselben Weg wie den Wärmebild-Treiber (Teil 639zzzzzx):
#   Rechte   als root direkt, sonst «sudo -n» (fragt nie nach einem Passwort; ohne Recht sagt die Meldung, was zu tun ist).
#   apt      nur «apt-get install -y --no-install-recommends poppler-utils» aus den eingestellten (offiziellen) Quellen, nur dieses
#            Paket; findet apt es nicht, einmal «apt-get update» und nochmals. Jeder Schritt höchstens PDF_APT_S Sekunden.
#   nie      während eines Alarms (hp_quiet, Teil 639zzzh), nicht auf dem Host (dort nur Meldung), nicht zweimal gleichzeitig (auch
#            nicht neben der Installation aus «Vorlesen», VL["inst"]).
#   Knopf    «📄 PDF-Lesen einrichten (poppler-utils installieren)»: im Chat (Karte, sobald Claude ein PDF lesen wollte, und
#            immer unter «⚙️ Werkzeuge») und in der Selbstdiagnose (Zeile «PDF lesen: bereit / fehlt»). POST /api/pdf_tools, nur
#            Administrator (kein App-Schlüssel, nicht im Bedienermodus).
#   still    nach einem Update (neue APP_VERSION) einmal: frühestens PDF_AUTO_S nach dem Start, nur auf einem echten Raspberry Pi,
#            nur wenn es ruhig ist und das Internet nicht als weg gemeldet ist (wartet höchstens 6 Stunden darauf). Ergebnis ins
#            Protokoll; gemerkt in DATA_DIR/pdf_einrichten.json (Version, Zeit, Ergebnis).
#   Claude   liest pdftotext fehlt, bekommt Claude eine klare Meldung (was fehlt, wo der Knopf ist) und die Chat-Seite zeigt die Karte.
# Test: werkzeuge/pdf_einrichten_test.py (nachgestelltes apt-get / sudo / pdftotext in einem eigenen Ordner, MW_TEST_PDF_PATH).
# ----------------------------------------------------------------------------
PDF_APT_S = 300                     # one apt step at most (install, update, install)
PDF_AUTO_S = 300.0                  # the quiet try after an update: not before this many seconds after the start
PDF_AUTO_WAIT_S = 6 * 3600.0        # … and waits at most this long for a quiet moment with internet
PDF_ASKED_S = 1800.0                # «Claude wanted to read a PDF» shows the card in the chat this long
PDF_PATHS = ("/api/pdf_tools",)
PDFT = {"lock": threading.Lock(), "busy": False, "err": "", "done_t": 0.0, "asked_t": 0.0, "auto": False}
APPKEY_DENY_PATHS.update(PDF_PATHS)
LOCK_DENY_PATHS.update(PDF_PATHS)


def pdf_which(name):
    """the program, looked up in PATH (tests: only in MW_TEST_PDF_PATH - never the real apt of the test machine)"""
    tp = os.environ.get("MW_TEST_PDF_PATH")
    return shutil.which(name, path=tp) if tp else shutil.which(name)


def pdf_ready():
    return bool(pdf_which("pdftotext"))


def pdf_on_host():
    try:
        return bool(HOST.get("on"))
    except NameError:
        return False


def _pdf_root():
    return hasattr(os, "geteuid") and os.geteuid() == 0


def pdf_quiet():
    """no installation during an alarm (the same rule as the homepage upload)"""
    try:
        return bool(hp_quiet())
    except NameError:
        return not LED.get("alarm")


def pdf_offline():
    return (STATE.get("net") or {}).get("online") is False


def pdf_why(out, rc):
    """apt's output -> a short English reason (translated with tr)"""
    low = (out or "").lower()
    if rc == 124:
        return "apt took too long - try again later"
    if "password is required" in low or "terminal is required" in low or "not in the sudoers" in low or ("sudo:" in low and "not allowed" in low):
        return "MoveEye has no rights for apt (sudo asks for a password) - in a terminal: sudo apt install poppler-utils"
    if "could not get lock" in low or "unable to lock" in low or "is held by process" in low:
        return "apt is busy right now (another installation or update) - try again in a few minutes"
    if "temporary failure resolving" in low or "could not resolve" in low or "failed to fetch" in low or "network is unreachable" in low:
        return "no internet for apt - try again with internet"
    return "apt could not install poppler-utils"


def _pdf_run(cmd):
    env = dict(os.environ, DEBIAN_FRONTEND="noninteractive", APT_LISTCHANGES_FRONTEND="none", NEEDRESTART_MODE="a")
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=PDF_APT_S, env=env, stdin=subprocess.DEVNULL)
        return r.returncode, (r.stdout or "") + (r.stderr or "")
    except subprocess.TimeoutExpired:
        return 124, "timeout"
    except (OSError, subprocess.SubprocessError, ValueError) as e:
        return 1, str(e)[:200]


def _pdf_work(auto):
    ok, why, rc, out = False, "", 1, ""
    try:
        apt = pdf_which("apt-get")
        pre = [] if _pdf_root() else [pdf_which("sudo") or "sudo", "-n"]
        inst = pre + [apt, "install", "-y", "--no-install-recommends", "poppler-utils"]
        rc, out = _pdf_run(inst)
        if rc != 0 and re.search(r"Unable to locate|no installation candidate|has no installation", out):
            rc2, out2 = _pdf_run(pre + [apt, "update"])
            rc, out = _pdf_run(inst) if rc2 == 0 else (rc2, out2)
        ok = pdf_ready()
        why = "" if ok else pdf_why(out, rc)
    except Exception as e:                                    # never a crash: only the message
        why = "apt could not install poppler-utils"
        out = out or str(e)[:200]
    finally:
        try:
            VL["inst"] = "done" if ok else ""                  # 639zzzzv shares the state («Read aloud» installs the same package)
        except NameError:
            pass
        PDFT.update(busy=False, err=why, done_t=time.time())
    tail = ("" if ok else " (" + ((out or "").strip().splitlines() or ["?"])[-1][:120] + ")")
    log_event("sys", ("PDF reading: poppler-utils installed" if ok else "PDF reading: poppler-utils not installed: " + why + tail)
              + (" (automatically after the update)" if auto else ""))
    return ok


def pdf_install(auto=False, wait=False):
    """start the installation of poppler-utils. -> (started, English reason when not). wait=True: in this thread (tests, auto)"""
    if pdf_ready():
        return False, "PDF reading is ready."
    if pdf_on_host():
        return False, "On the web space MoveEye installs nothing - the operator of the server installs poppler-utils."
    if not pdf_quiet():
        return False, "Not during an alarm - try again in a few minutes."
    if not pdf_which("apt-get"):
        return False, "no apt-get on this system - install poppler-utils by hand"
    with PDFT["lock"]:
        try:
            other = VL.get("inst") == "running"
        except NameError:
            other = False
        if PDFT["busy"] or other:
            return False, "installing poppler-utils …"
        PDFT.update(busy=True, err="", auto=bool(auto))
    if wait:
        _pdf_work(auto)
    else:
        threading.Thread(target=_pdf_work, args=(auto,), daemon=True, name="pdf-poppler").start()
    return True, ""


def pdf_status(lang=None):
    """for the chat, the self-check and /api/pdf_tools (texts already in the language of the page)"""
    L = norm_lang(lang) if lang else cur_lang()
    ok, host, busy = pdf_ready(), pdf_on_host(), bool(PDFT["busy"])
    if ok:
        text = tr("ready", L)
    elif busy:
        text = tr("installing poppler-utils …", L)
    else:
        text = tr("missing", L)
    note = ("" if ok else tr("On the web space MoveEye installs nothing - the operator of the server installs poppler-utils.", L) if host
            else tr("Claude and «Read aloud» read PDF files with pdftotext (package poppler-utils). MoveEye installs it with apt (needs internet, about 1 minute).", L))
    return {"ready": ok, "host": host, "busy": busy, "can": not ok and not host and not busy, "title": tr("PDF reading", L), "text": text,
            "note": note, "err": tr(PDFT["err"], L) if PDFT["err"] and not ok else "", "btn": tr("📄 Set up PDF reading (install poppler-utils)", L),
            "asked": bool(not ok and PDFT["asked_t"] and time.time() - PDFT["asked_t"] < PDF_ASKED_S),
            "asked_text": tr("Claude wanted to read a PDF, but PDF reading is not set up on this device yet.", L),
            "done_text": tr("PDF reading is ready.", L)}


def pdf_missing_note():
    """what Claude gets back when pdftotext is missing (English, Claude tells the user in the language of the chat)"""
    PDFT["asked_t"] = time.time()
    if pdf_on_host():
        return ("PDF files cannot be read here: this MoveEye runs on a web space without pdftotext (package poppler-utils). MoveEye "
                "installs nothing there; only the operator of the server can install poppler-utils. Text files and pictures work.")
    if PDFT["busy"]:
        return "PDF reading is being set up right now (MoveEye installs poppler-utils). Try again in a minute."
    m = ("PDF reading is not set up on this device yet: the program pdftotext (package poppler-utils) is missing. Tell the user: "
         "the administrator can tap «Set up PDF reading» on this chat page (or in the self-check); MoveEye then installs it with apt "
         "(needs internet, about 1 minute). Text files and pictures can be read already.")
    return m + (" Last attempt: " + PDFT["err"] + "." if PDFT["err"] else "")


# ---- the quiet try after an update ------------------------------------------------------------------------------------------------
def _pdf_auto_file():
    return os.path.join(DATA_DIR, "pdf_einrichten.json")


def pdf_auto_due():
    """True when this version has not tried yet (and it makes sense: Pi, not the host, pdftotext missing, apt there)"""
    if pdf_ready() or pdf_on_host() or not pdf_which("apt-get"):
        return False
    if not (os.environ.get("MW_TEST_PDF_AUTO") or _is_pi()):
        return False
    try:
        with open(_pdf_auto_file(), encoding="utf-8") as f:
            return (json.load(f) or {}).get("ver") != APP_VERSION
    except (OSError, ValueError, AttributeError):
        return True


def _pdf_auto_mark(result):
    try:
        os.makedirs(DATA_DIR, exist_ok=True)
        with open(_pdf_auto_file() + ".tmp", "w", encoding="utf-8") as f:
            json.dump({"ver": APP_VERSION, "t": int(time.time()), "result": str(result)[:200]}, f)
        os.replace(_pdf_auto_file() + ".tmp", _pdf_auto_file())
    except OSError:
        pass


def pdf_auto_tick(now=None):
    """one step of the quiet try: "" = wait, otherwise what happened (and then it is marked for this version)"""
    if not pdf_auto_due():
        return "not needed"
    if not pdf_quiet() or pdf_offline() or PDFT["busy"]:
        return ""
    started, why = pdf_install(auto=True, wait=True)
    res = ("ok" if pdf_ready() else PDFT["err"] or "?") if started else why
    if started or why not in ("installing poppler-utils …", "Not during an alarm - try again in a few minutes."):
        _pdf_auto_mark(res)
        return res or "?"
    return ""


def _pdf_auto_worker():
    try:
        time.sleep(float(os.environ.get("MW_TEST_PDF_AUTO") or PDF_AUTO_S))
    except ValueError:
        time.sleep(PDF_AUTO_S)
    t0 = time.time()
    while time.time() - t0 < PDF_AUTO_WAIT_S:
        try:
            r = pdf_auto_tick()
        except Exception as e:
            log_event("sys", "PDF reading: automatic setup: " + e.__class__.__name__)
            return
        if r:
            return
        time.sleep(60)


# ---- the self-check: one line «PDF reading» -------------------------------------------------------------------------------------
_health_check_pdf = health_check


# wraps: health_check
def health_check(lang=None):                              # + 639zzzzzzzp: «PDF reading: ready / missing (install)»
    out = _health_check_pdf(lang)
    items = out.get("items") if isinstance(out, dict) else out
    if not isinstance(items, list):
        return out
    try:
        L = norm_lang(lang) if lang else cur_lang()
        s = pdf_status(L)
        it = {"id": "pdf", "icon": "📄", "title": s["title"], "level": "ok" if s["ready"] else "off", "text": s["text"] + (" · " + s["err"] if s["err"] else ""),
              "tip": "" if s["ready"] else s["note"] if s["host"] else tr("In the browser (self-check or chat with Claude): «Set up PDF reading».", L)}
        if s["can"]:
            it.update(action="pdf_tools", btn=s["btn"])
        if s["busy"]:
            it["busy"] = True
        items.append(it)
        if isinstance(out, dict) and isinstance(out.get("count"), dict):
            out["count"] = {k: sum(1 for x in items if isinstance(x, dict) and x.get("level") == k) for k in HEALTH_ORDER}
    except Exception:
        pass
    return out


# ---- the chat knows the state (card + «⚙️ Tools»); only when the chat is there (Zusatzdaten) ------------------------------------
if "cc_state" in globals():
    _cc_state_pdf = cc_state

    # wraps: cc_state
    def cc_state():                                        # + 639zzzzzzzp: st["pdf"]
        st = _cc_state_pdf()
        try:
            from flask import request as _rq
            L = _rq.args.get("lang") or (_rq.get_json(silent=True) or {}).get("lang")
        except Exception:
            L = None
        try:
            st["pdf"] = pdf_status(L)
        except Exception:
            pass
        return st


# ---- rights and the address ------------------------------------------------------------------------------------------------------
# ROLE_HOOKS (P8e): früher Hülle um role_allows - ROLE_NEXT = nicht meine Adresse, der nächste Eintrag / Teil 040 entscheidet
def _ra_639zzzzzzzp_pdf_einrichten(role, path, method, d, perms=None):           # + 639zzzzzzzp: only the administrator
    if role != "admin" and path in PDF_PATHS:
        return False
    return ROLE_NEXT


ROLE_HOOKS.append(_ra_639zzzzzzzp_pdf_einrichten)


def _639zzzzzzzp_routes(app, reply, body):                     # + 639zzzzzzzp: /api/pdf_tools (GET state, POST install)
    from flask import request, g

    @app.route("/api/pdf_tools", methods=["GET", "POST"])
    def api_pdf_tools():
        d = body() if request.method == "POST" else {}
        L = norm_lang(request.args.get("lang") or d.get("lang") or CFG.get("lang"))
        if getattr(g, "role", "admin") != "admin" or getattr(g, "appkey", None) or CFG.get("lock_on"):
            return reply({"ok": False, "error": tr("Only for the administrator", L)}, 403)
        if request.method == "POST":
            started, why = pdf_install()
            if not started:
                return reply(dict(pdf_status(L), ok=False, error=tr(why, L)), 200 if why == "PDF reading is ready." else 400)
            log_event("sys", "PDF reading: installation of poppler-utils started by the administrator")
        return reply(dict(pdf_status(L), ok=True))

    if not PDFT["auto"] and (os.environ.get("MW_TEST_PDF_AUTO") or _is_pi()) and not pdf_on_host():
        PDFT["auto"] = True
        threading.Thread(target=_pdf_auto_worker, daemon=True, name="pdf-auto").start()


ROUTE_HOOKS.append(_639zzzzzzzp_routes)                   # Phase 2 (P8a): the web routes of this part, in part order (550)


# ---- texts -------------------------------------------------------------------------------------------------------------------------
PDF_TX = {
    "PDF reading": ("PDF lesen", "Lecture PDF", "Lettura PDF", "Leger PDF"),
    "missing": ("fehlt", "manquant", "mancante", "manca"),
    "installing poppler-utils …": ("poppler-utils wird installiert …", "installation de poppler-utils …", "installazione di poppler-utils …",
                                   "poppler-utils vegn installà …"),
    "📄 Set up PDF reading (install poppler-utils)": ("📄 PDF-Lesen einrichten (poppler-utils installieren)",
        "📄 Configurer la lecture PDF (installer poppler-utils)", "📄 Configura la lettura PDF (installa poppler-utils)",
        "📄 Endrizzar la lectura PDF (installar poppler-utils)"),
    "Claude and «Read aloud» read PDF files with pdftotext (package poppler-utils). MoveEye installs it with apt (needs internet, about 1 minute).": (
        "Claude und «Vorlesen» lesen PDF-Dateien mit pdftotext (Paket poppler-utils). MoveEye installiert es mit apt (braucht Internet, etwa 1 Minute).",
        "Claude et «Lecture à voix haute» lisent les PDF avec pdftotext (paquet poppler-utils). MoveEye l’installe avec apt (Internet nécessaire, environ 1 minute).",
        "Claude e «Leggi ad alta voce» leggono i PDF con pdftotext (pacchetto poppler-utils). MoveEye lo installa con apt (serve Internet, circa 1 minuto).",
        "Claude e «Leger avant» legian datotecas PDF cun pdftotext (pachet poppler-utils). MoveEye l’installescha cun apt (dovra internet, circa 1 minuta)."),
    "On the web space MoveEye installs nothing - the operator of the server installs poppler-utils.": (
        "Auf dem Webspace installiert MoveEye nichts – poppler-utils installiert der Betreiber des Servers.",
        "Sur l’hébergement web, MoveEye n’installe rien – c’est l’exploitant du serveur qui installe poppler-utils.",
        "Sullo spazio web MoveEye non installa nulla – poppler-utils lo installa il gestore del server.",
        "Sin il spazi web n’installescha MoveEye nagut – poppler-utils installescha il manaschader dal server."),
    "Claude wanted to read a PDF, but PDF reading is not set up on this device yet.": (
        "Claude wollte ein PDF lesen, aber PDF-Lesen ist auf diesem Gerät noch nicht eingerichtet.",
        "Claude voulait lire un PDF, mais la lecture PDF n’est pas encore configurée sur cet appareil.",
        "Claude voleva leggere un PDF, ma la lettura PDF non è ancora configurata su questo dispositivo.",
        "Claude vuleva leger in PDF, ma la lectura PDF n’è anc betg endrizzada sin quest apparat."),
    "PDF reading is ready.": ("PDF-Lesen ist bereit.", "La lecture PDF est prête.", "La lettura PDF è pronta.", "La lectura PDF è pronta."),
    "In the browser (self-check or chat with Claude): «Set up PDF reading».": (
        "Im Browser (Selbstdiagnose oder Chat mit Claude): «PDF-Lesen einrichten».",
        "Dans le navigateur (autodiagnostic ou discussion avec Claude) : «Configurer la lecture PDF».",
        "Nel browser (autodiagnosi o chat con Claude): «Configura la lettura PDF».",
        "En il navigatur (autodiagnosa u chat cun Claude): «Endrizzar la lectura PDF»."),
    "Not during an alarm - try again in a few minutes.": ("Nicht während eines Alarms – in ein paar Minuten nochmals versuchen.",
        "Pas pendant une alarme – réessaie dans quelques minutes.", "Non durante un allarme – riprova tra qualche minuto.",
        "Betg durant in alarm – emprova danovamain en paucas minutas."),
    "no apt-get on this system - install poppler-utils by hand": ("kein apt-get auf diesem System – poppler-utils von Hand installieren",
        "pas d’apt-get sur ce système – installer poppler-utils à la main", "nessun apt-get su questo sistema – installa poppler-utils a mano",
        "nagin apt-get sin quest sistem – installar poppler-utils a maun"),
    "MoveEye has no rights for apt (sudo asks for a password) - in a terminal: sudo apt install poppler-utils": (
        "MoveEye hat keine Rechte für apt (sudo will ein Passwort) – im Terminal: sudo apt install poppler-utils",
        "MoveEye n’a pas les droits pour apt (sudo demande un mot de passe) – dans un terminal : sudo apt install poppler-utils",
        "MoveEye non ha i permessi per apt (sudo chiede una password) – in un terminale: sudo apt install poppler-utils",
        "MoveEye n’ha nagins dretgs per apt (sudo vul in pled-clav) – en in terminal: sudo apt install poppler-utils"),
    "apt is busy right now (another installation or update) - try again in a few minutes": (
        "apt ist gerade beschäftigt (andere Installation oder Update) – in ein paar Minuten nochmals versuchen",
        "apt est occupé (autre installation ou mise à jour) – réessaie dans quelques minutes",
        "apt è occupato (altra installazione o aggiornamento) – riprova tra qualche minuto",
        "apt è gist occupà (autra installaziun u actualisaziun) – emprova danovamain en paucas minutas"),
    "no internet for apt - try again with internet": ("kein Internet für apt – mit Internet nochmals versuchen",
        "pas d’Internet pour apt – réessaie avec Internet", "niente Internet per apt – riprova con Internet",
        "nagin internet per apt – emprova danovamain cun internet"),
    "apt took too long - try again later": ("apt hat zu lange gebraucht – später nochmals versuchen", "apt a mis trop de temps – réessaie plus tard",
        "apt ci ha messo troppo – riprova più tardi", "apt ha duvrà memia ditg – emprova pli tard"),
    "apt could not install poppler-utils": ("apt konnte poppler-utils nicht installieren", "apt n’a pas pu installer poppler-utils",
        "apt non è riuscito a installare poppler-utils", "apt n’ha betg pudì installar poppler-utils"),
}
hx_register(PDF_TX)
if "_CC_DE" in globals():
    _CC_DE.update({_k: DE.get(_k, _k) for _k in PDF_TX})


def pdf_selftest():
    assert all(DE.get(k) and all(TRX[L].get(k) for L in ("fr", "it", "rm")) for k in PDF_TX), "texts in 5 languages"
    assert not any("ß" in v[0] for v in PDF_TX.values()), "Swiss German: no ß"
    for r in ("view", "family", "kid", "custom"):
        assert not role_allows(r, "/api/pdf_tools", "POST", {}), "only the administrator"
    assert "/api/pdf_tools" in APPKEY_DENY_PATHS and "/api/pdf_tools" in LOCK_DENY_PATHS
    for out, key in (("sudo: a password is required", "rights"), ("E: Could not get lock /var/lib/dpkg/lock-frontend", "busy"),
                     ("Temporary failure resolving 'deb.debian.org'", "internet"), ("timeout", "long")):
        assert key in pdf_why(out, 100 if key != "long" else 124), (out, pdf_why(out, 100))
    assert any(x["id"] == "pdf" for x in health_check("de")["items"]), "line in the self-check"
    return "only the administrator, never with an app key / in operator mode, apt messages, line in the self-check, texts"


SELFTEST_EXTRA.append(("PDF reading: poppler-utils for Claude and «Read aloud» (639zzzzzzzp)", pdf_selftest))
