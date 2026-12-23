#@ MoveEye – Teil 639zzzzzzzzzzzzze: «💻 Terminal» (Besitzer 19.12.2026, Fragebogen + Codewort) – Befehle auf dem Pi vom Handy aus: eine Seite
#@   /terminal für den Administrator (Einfügen vom Handy geht, auf Wunsch ein sudo-Passwort nur für diesen einen Befehl) und ein Werkzeug
#@   «terminal» für «Chatten mit Claude» (ab Werk nur lesen; «Freie Hand» 30 Min.; Löschen, Herunterfahren / Neustart und Netzwerk immer
#@   erst nach der Formel). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: web, blinki, programm
#@ Einstieg: term_run() / term_start() / term_job(), term_kind() (lesen / frei / Rückfrage / nie), term_free_set(), _639zzzzzzzzzzzzze_routes()
#@   (ROUTE_HOOKS: /terminal, /api/terminal GET / POST), ccf_tool_defs / ccf_run_tool / ccs_confirm (Werkzeug «terminal»)
#@ Überschreibt: cc_call, ccf_run_tool, ccf_tool_defs, ccs_confirm
#@ Startet: –
#@ Tests: werkzeuge/terminal_test.py, term_selftest
#@ Entscheide: Terminal (Besitzer 19.12.2026 18:37 Fragebogen, 18:53 Codewort, 18:55 Ergänzung) – siehe unten wörtlich
# ----------------------------------------------------------------------------
# Entscheide des Besitzers (Fragebogen 19.12.2026 18:37, wörtlich):
#   Freiheit:  «Freie Hand mit Zeitgrenze (Empfohlen)» – ab Werk nur lesen; Schalter «Freie Hand» für 30 Min., dann zurück
#   Gesperrt:  «Löschen + Herunterfahren + Netzwerk (Empfohlen)» (18:55) – diese immer erst nach der Bestätigung (Formel, wie «Steuern»)
#   Ort:       «Beides» – Mehr › Werkzeuge › Fernwartung & Diagnose UND Einstellungen › Entwickler
#   Bündel:    «Eigenes Bündel danach (Empfohlen)»
#   Schluss:   «✅ OK» – Wer: hier mit Helfern; Terminal für ihn + Claude-Werkzeug, nur Admin, alles im Protokoll
#   Anlass:    «Ich muss noch updates auf dem Raspberrypie freigeben … im VNC … hat die Einfügenfunktion nicht funktioniert»
# Umsetzung:
#   * Nur der Administrator, nie mit App-Schlüssel, nie im Bedienermodus, nie beim Host, nur mit Web-Passwort (wie VNC, vnc_guard).
#   * Befehle laufen als der Benutzer von MoveEye (bash -lc, Ordner Home, stdin leer, Zeitlimit ab Werk 10 Min., Ausgabe höchstens
#     200 KB). sudo fragt nie: auf der Seite kann ein Passwort für genau diesen einen Befehl mitgegeben werden (sudo -S; nur im
#     Speicher dieses Aufrufs, nie gespeichert, nie im Protokoll, nie an die Cloud). Claude nutzt nur «sudo -n».
#   * Claude: das Werkzeug «terminal» (Schalter claude_term_on, ab Werk an). Ohne «Freie Hand» nur Befehle aus der Lese-Liste (TERM_READ)
#     ohne ; && || ` $( > <. Mit «Freie Hand» (term_free_until, 30 Min., Knopf auf der Seite /terminal) alles – AUSSER Löschen,
#     Herunterfahren / Neustart, Netzwerk (TERM_ASK): die brauchen die Formel in der nächsten Nachricht (CCS «pending», wie Steuern).
#     Nie (auch nicht mit Formel): Geheimnisse lesen (Einstellungen von MoveEye, Signierschlüssel, ~/.ssh, Passwort-Dateien, WLAN-Zugänge).
#   * Jeder Befehl ins Protokoll (wer, Befehl gekürzt, Ergebnis-Code), Claude-Befehle mit «Claude».
# ----------------------------------------------------------------------------
import shlex as _shlex
import subprocess as _sp_t

for _k, _v in (("term_on", True), ("claude_term_on", True), ("term_free_until", 0.0), ("term_timeout_min", 10)):
    CFG.setdefault(_k, _v); DEFAULTS.setdefault(_k, _v)
APPKEY_DENY_KEYS.update({"term_on", "claude_term_on", "term_free_until", "term_timeout_min"})
LOCK_DENY_KEYS.update({"term_on", "claude_term_on", "term_free_until", "term_timeout_min"})

TERM_FREE_MIN = 30
TERM_OUT_MAX = 200_000
TERM_CLAUDE_OUT = 4000
TERM = {"lock": threading.Lock(), "jobs": {}, "n": 0}

# what Claude may run without «Freie Hand»: the first word (and for some the second) - no chains, no redirections
TERM_READ = {"ls", "cat", "head", "tail", "grep", "egrep", "wc", "df", "du", "free", "uptime", "uname", "whoami", "id", "date", "ps", "pgrep",
             "vcgencmd", "hostname", "lsusb", "lsblk", "lscpu", "stat", "which", "file", "find", "journalctl", "dmesg", "ping", "sensors",
             "pinctrl", "i2cdetect", "lsmod", "uptime", "cut", "sort", "uniq", "tr", "md5sum", "sha256sum"}
TERM_READ2 = {"systemctl": {"status", "is-active", "is-enabled", "list-units", "list-timers", "--failed"},
              "apt": {"list", "show", "policy"}, "apt-cache": {"policy", "show", "search"}, "dpkg": {"-l", "-s", "-L"},
              "pip": {"list", "show"}, "pip3": {"list", "show"}, "python3": {"--version", "-V"}, "git": {"status", "log", "branch", "show"},
              "ip": {"addr", "a", "route", "r", "link"}, "nmcli": {"device", "dev", "connection", "con", "general", "radio"},
              "tailscale": {"status", "ip", "version"}, "top": {"-b"}, "iw": {"dev"}, "iwconfig": set()}
TERM_SECRET = re.compile(r"(\.config/motionwatch|motionwatch_settings|settings\.json|Signierschluessel|signing|/\.ssh\b|id_rsa|id_ed25519|/etc/shadow"
                         r"|/etc/sudoers|wpa_supplicant|system-connections|\.netrc|\.git-credentials|ntfy|\.env\b|secret|token|passw)", re.I)
TERM_ASK = re.compile(
    r"\brm\s+(-[a-zA-Z]*[rRf]|--recursive|--force)|\b(rmdir|shred|wipefs|mkfs(\.\w+)?|fdisk|sfdisk|parted|gdisk|dd)\b|\bfind\b.*\s-delete\b"
    r"|\b(shutdown|reboot|poweroff|halt)\b|\binit\s+[06]\b|\bsystemctl\s+(reboot|poweroff|halt|kexec|suspend|hibernate)\b"
    r"|\bnmcli\b(?!\s+(device|dev|connection|con|general|radio)\s+(status|show|s)\b)|\bip\s+(link|addr|a|route|r)\s+(set|add|del|delete|flush|change|replace)\b"
    r"|\b(iw|iwconfig|wpa_cli|wpa_passphrase|hostapd|dhcpcd|ifup|ifdown|rfkill|raspi-config)\b(?!\s+dev\b)|\btailscale\s+(up|down|logout|set|serve|funnel)\b"
    r"|/etc/(network|NetworkManager|dhcpcd|hostapd|wpa_supplicant)", re.I)
TERM_CHAIN = re.compile(r"[;`]|&&|\|\||\$\(|>|<|\n")

_HX_TERM = {
    "Run the command": ("Los", "Lancer", "Vai", "Exequir"),
    "Clear the output": ("Leeren", "Vider", "Svuota", "Svidar"),
    "Last commands": ("Letzte Befehle", "Dernières commandes", "Ultimi comandi", "Ultims cumonds"),
    "Run with sudo": ("Mit sudo ausführen", "Exécuter avec sudo", "Eseguire con sudo", "Exequir cun sudo"),
    "Terminal": ("Terminal", "Terminal", "Terminale", "Terminal"),
    "commands on the Pi from your phone": ("Befehle auf dem Pi vom Handy aus", "commandes sur le Pi depuis le téléphone",
                                           "comandi sul Pi dal telefono", "cumonds sin il Pi dal telefonin"),
    "term-note": ("Ein Befehl pro Zeile, Einfügen geht. Er läuft auf dem Pi als Benutzer von MoveEye (Ordner Home), höchstens so lange wie "
                  "das Zeitlimit. Alles kommt ins Protokoll.",
                  "Une commande par ligne, coller fonctionne. Elle tourne sur le Pi comme l’utilisateur de MoveEye (dossier Home), au plus "
                  "pendant la limite de temps. Tout va dans le journal.",
                  "Un comando per riga, incollare funziona. Gira sul Pi come utente di MoveEye (cartella Home), al massimo per il limite di "
                  "tempo. Tutto finisce nel protocollo.",
                  "In cumond per lingia, encollar funcziuna. El vegn exequì sin il Pi sco utilisader da MoveEye (ordinatur Home), al pli ditg "
                  "sco la limita da temp. Tut vegn en il protocol."),
    "Run": ("Ausführen", "Exécuter", "Esegui", "Exequir"),
    "Stop": ("Stopp", "Arrêter", "Ferma", "Fermar"),
    "Clear": ("Leeren", "Effacer", "Svuota", "Svidar"),
    "sudo password (only for this command, never saved)": ("sudo-Passwort (nur für diesen Befehl, wird nie gespeichert)",
                                                           "mot de passe sudo (seulement pour cette commande, jamais enregistré)",
                                                           "password sudo (solo per questo comando, mai salvata)",
                                                           "pled-clav sudo (mo per quest cumond, mai memorisà)"),
    "Claude: free hand": ("Claude: Freie Hand", "Claude : main libre", "Claude: mano libera", "Claude: maun libra"),
    "free-note": ("Ohne «Freie Hand» liest Claude nur (Status, Protokolle, Speicher …). Mit «Freie Hand» darf Claude 30 Min. lang alle "
                  "Befehle ausführen – Löschen, Herunterfahren / Neustart und Netzwerk aber immer erst nach deiner Formel.",
                  "Sans «main libre», Claude ne fait que lire (état, journaux, mémoire …). Avec «main libre», Claude peut pendant 30 min "
                  "exécuter toutes les commandes – mais supprimer, éteindre / redémarrer et réseau toujours seulement après ta formule.",
                  "Senza «mano libera» Claude legge soltanto (stato, protocolli, memoria …). Con «mano libera» Claude può per 30 min "
                  "eseguire tutti i comandi – ma cancellare, spegnere / riavviare e rete sempre solo dopo la tua formula.",
                  "Senza «maun libra» legia Claude mo (stadi, protocols, memoria …). Cun «maun libra» dastga Claude durant 30 min exequir "
                  "tut ils cumonds – stizzar, studer / reaviar e rait dentant adina pir suenter tia formula."),
    "Free hand for 30 min": ("Freie Hand für 30 Min.", "Main libre pendant 30 min", "Mano libera per 30 min", "Maun libra per 30 min"),
    "End free hand": ("Freie Hand beenden", "Terminer la main libre", "Termina mano libera", "Terminar maun libra"),
    "free hand until": ("Freie Hand bis", "main libre jusqu’à", "mano libera fino alle", "maun libra fin las"),
    "only reading": ("nur lesen", "lecture seulement", "solo lettura", "mo leger"),
    "running …": ("läuft …", "en cours …", "in corso …", "vegn exequì …"),
    "exit code": ("Ergebnis-Code", "code de sortie", "codice di uscita", "code da resultat"),
    "time limit reached - stopped": ("Zeitlimit erreicht – gestoppt", "limite de temps atteinte – arrêté", "limite di tempo raggiunto – fermato",
                                     "limita da temp cuntanschida – fermà"),
    "stopped": ("gestoppt", "arrêté", "fermato", "fermà"),
    "a command is still running": ("ein Befehl läuft noch", "une commande tourne encore", "un comando è ancora in corso", "in cumond vegn anc exequì"),
    "empty command": ("leerer Befehl", "commande vide", "comando vuoto", "cumond vid"),
    "the terminal is switched off": ("das Terminal ist ausgeschaltet", "le terminal est désactivé", "il terminale è spento", "il terminal è deactivà"),
    "Terminal on": ("Terminal ein", "Terminal activé", "Terminale acceso", "Terminal activà"),
    "Claude may use the terminal": ("Claude darf das Terminal nutzen", "Claude peut utiliser le terminal", "Claude può usare il terminale",
                                    "Claude dastga duvrar il terminal"),
    "Run a command on the Pi": ("Befehl auf dem Pi", "Commande sur le Pi", "Comando sul Pi", "Cumond sin il Pi"),
    "Only for the administrator": ("Nur für den Administrator", "Seulement pour l’administrateur", "Solo per l’amministratore",
                                   "Mo per l’administratur"),
    "not with an app key": ("nicht mit einem App-Schlüssel", "pas avec une clé d’app", "non con una chiave app", "betg cun ina clav d’app"),
    "not available on the host": ("beim Host nicht verfügbar", "pas disponible chez l’hébergeur", "non disponibile sull’host",
                                  "betg disponibel tar il host"),
    "not in operator mode": ("nicht im Bedienermodus", "pas en mode opérateur", "non in modalità operatore", "betg en il modus d’operatur"),
    "Set a web password first (Settings → Security) - without one everybody in the network would be administrator.": (
        "Zuerst ein Web-Passwort setzen (Einstellungen → Sicherheit) – ohne wäre jeder im Netz Administrator.",
        "Définis d’abord un mot de passe web (Réglages → Sécurité) – sans lui, tout le monde dans le réseau serait administrateur.",
        "Imposta prima una password web (Impostazioni → Sicurezza) – senza, chiunque nella rete sarebbe amministratore.",
        "Fixescha l’emprim in pled-clav web (Parameters → Segirezza) – senza fiss mintgin en la rait administratur."),
}
hx_register(_HX_TERM)


def term_guard(g_):
    """None = allowed, else the reason (English)"""
    if not CFG.get("term_on", True):
        return "the terminal is switched off"
    if getattr(g_, "role", "admin") != "admin":
        return "Only for the administrator"
    if getattr(g_, "appkey", None):
        return "not with an app key"
    if CFG.get("lock_on"):
        return "not in operator mode"
    if (globals().get("HOST") or {}).get("on"):
        return "not available on the host"
    if not web_pw_active():
        return "Set a web password first (Settings → Security) - without one everybody in the network would be administrator."
    return None


def term_free_left():
    """seconds of «Freie Hand» left (0 = only reading)"""
    try:
        return max(0, int(float(CFG.get("term_free_until") or 0) - time.time()))
    except (TypeError, ValueError):
        return 0


def term_free_set(on, who="admin"):
    CFG["term_free_until"] = (time.time() + TERM_FREE_MIN * 60) if on else 0.0
    save_settings()
    log_event("sys", "Terminal: Claude %s (%s)" % ("free hand for %d min" % TERM_FREE_MIN if on else "only reading again", who))
    return True, ""


def term_kind(cmd, free=None):
    """for Claude: 'read' (always ok) · 'free' (only with «Freie Hand») · 'ask' (only after the phrase) · 'never' (secrets)"""
    c = str(cmd or "").strip()
    if not c or len(c) > 2000:
        return "never"
    if TERM_SECRET.search(c):
        return "never"
    if TERM_ASK.search(c):
        return "ask"
    if not TERM_CHAIN.search(c):
        ok = True
        for part in c.split("|"):
            try:
                w = _shlex.split(part)
            except ValueError:
                ok = False
                break
            if not w:
                ok = False
                break
            a0 = os.path.basename(w[0])
            if a0 == "sudo":
                ok = False
                break
            if a0 in TERM_READ:
                if a0 == "find" and any(x in ("-exec", "-execdir", "-delete", "-ok", "-fprint") for x in w):
                    ok = False
                    break
                continue
            sub = TERM_READ2.get(a0)
            if sub is None or (sub and (len(w) < 2 or w[1] not in sub)):
                ok = False
                break
            if a0 in ("ip", "nmcli", "iw") and any(x in ("set", "add", "del", "delete", "flush", "up", "down", "modify", "connect") for x in w[2:]):
                ok = False
                break
        if ok:
            return "read"
    return "free"


def term_who(g_):
    f = globals().get("audit_web_who")
    return f(g_) if f else str(getattr(g_, "user", "") or "admin")


def _term_cmdline(cmd, sudo_pw):
    """sudo never asks: with a password once «sudo -S -p ''» (the password goes to stdin), else «sudo -n»"""
    c = str(cmd).strip()
    if re.match(r"^sudo\s", c):
        c = ("sudo -S -p '' " if sudo_pw else "sudo -n ") + c[5:].lstrip()
    return c


def term_start(cmd, who, sudo_pw=None, timeout_s=None):
    """start a command (one at a time) -> (job id, error)"""
    c = str(cmd or "").strip()
    if not c:
        return None, "empty command"
    with TERM["lock"]:
        if any(not j["done"] for j in TERM["jobs"].values()):
            return None, "a command is still running"
        TERM["n"] += 1
        jid = "t%d" % TERM["n"]
        job = {"id": jid, "cmd": c[:2000], "out": "", "done": False, "rc": None, "t": time.time(), "who": who, "proc": None, "why": ""}
        TERM["jobs"][jid] = job
        for k in sorted(TERM["jobs"])[:-20]:
            TERM["jobs"].pop(k, None)
    to = float(timeout_s or max(1, int(CFG.get("term_timeout_min") or 10)) * 60)
    env = dict(os.environ, LANG="C.UTF-8", LC_ALL="C.UTF-8", TERM="dumb", DEBIAN_FRONTEND="noninteractive")
    try:
        p = _sp_t.Popen(["bash", "-lc", _term_cmdline(c, sudo_pw)], cwd=os.path.expanduser("~"), env=env,
                        stdin=_sp_t.PIPE if sudo_pw else _sp_t.DEVNULL, stdout=_sp_t.PIPE, stderr=_sp_t.STDOUT, start_new_session=True)
    except OSError as e:
        job.update(done=True, rc=-1, out="%s\n" % type(e).__name__)
        return jid, ""
    job["proc"] = p
    if sudo_pw:
        try:
            p.stdin.write((str(sudo_pw) + "\n").encode()); p.stdin.close()
        except OSError:
            pass
    sudo_pw = None
    log_event("sys", "Terminal (%s): %s" % (who, c[:200]))

    def _read():
        n = 0
        try:
            for chunk in iter(lambda: p.stdout.read1(4096) if hasattr(p.stdout, "read1") else p.stdout.read(4096), b""):
                n += len(chunk)
                if n <= TERM_OUT_MAX:
                    job["out"] += chunk.decode("utf-8", "replace")
                elif not job["out"].endswith("…\n"):
                    job["out"] += "\n…\n"
        except (OSError, ValueError):
            pass

    def _watch():
        rd = threading.Thread(target=_read, daemon=True); rd.start()
        try:
            p.wait(timeout=to)
        except _sp_t.TimeoutExpired:
            job["why"] = "time limit reached - stopped"
            term_kill(job)
        rd.join(5)
        job.update(done=True, rc=p.returncode, proc=None)
        log_event("sys", "Terminal (%s): exit %s%s" % (who, p.returncode, " (%s)" % job["why"] if job["why"] else ""))
    threading.Thread(target=_watch, name="terminal", daemon=True).start()
    return jid, ""


def term_kill(job):
    p = job.get("proc")
    if not p:
        return
    try:
        os.killpg(p.pid, signal.SIGTERM)
        time.sleep(1.0)
        if p.poll() is None:
            os.killpg(p.pid, signal.SIGKILL)
    except (OSError, ProcessLookupError):
        pass
    if not job["why"]:
        job["why"] = "stopped"


def term_job(jid):
    j = TERM["jobs"].get(str(jid or ""))
    return None if j is None else {k: j[k] for k in ("id", "cmd", "out", "done", "rc", "t", "who", "why")}


def term_run(cmd, who, timeout_s=60):
    """run and wait (Claude) -> (ok, text)"""
    jid, err = term_start(cmd, who, None, timeout_s)
    if not jid:
        return False, err
    t0 = time.time()
    while not TERM["jobs"][jid]["done"] and time.time() - t0 < timeout_s + 10:
        time.sleep(0.2)
    j = TERM["jobs"][jid]
    return j["rc"] == 0, (j["out"] or "") + ("\n[exit %s%s]" % (j["rc"], ", " + j["why"] if j["why"] else ""))


def term_state(lang=None):
    left = term_free_left()
    return {"on": bool(CFG.get("term_on", True)), "claude": bool(CFG.get("claude_term_on", True)), "free": left,
            "free_min": TERM_FREE_MIN, "timeout_min": int(CFG.get("term_timeout_min") or 10),
            "busy": any(not j["done"] for j in TERM["jobs"].values())}


def _639zzzzzzzzzzzzze_routes(app, reply, body):              # + /terminal, /api/terminal
    from flask import Response, request, g

    @app.route("/terminal")
    def term_web_page():
        return Response(term_page(), mimetype="text/html", headers={"Cache-Control": "no-store"})

    @app.route("/api/terminal", methods=["GET", "POST"])
    def api_terminal():
        d = body() if request.method == "POST" else {}
        L = norm_lang(request.args.get("lang") or d.get("lang") or CFG.get("lang"))
        why = term_guard(g)
        if why:
            return reply({"ok": False, "error": tr(why, L)}, 403)
        if request.method == "GET":
            out = dict(term_state(L), ok=True)
            if request.args.get("job"):
                out["job"] = term_job(request.args.get("job"))
            return reply(out)
        a_ = str(d.get("action") or "")
        who = term_who(g)
        if a_ == "run":
            jid, err = term_start(d.get("cmd"), who, d.get("pw") or None)
            d["pw"] = None
            return reply({"ok": bool(jid), "job": jid, "error": tr(err, L) if err else None}, 200 if jid else 400)
        if a_ == "stop":
            j = TERM["jobs"].get(str(d.get("job") or ""))
            if j and not j["done"]:
                term_kill(j)
            return reply({"ok": True})
        if a_ == "free":
            term_free_set(bool(d.get("on")), who)
            return reply(dict(term_state(L), ok=True))
        if a_ == "claude":
            CFG["claude_term_on"] = bool(d.get("on")); save_settings()
            return reply(dict(term_state(L), ok=True))
        return reply({"ok": False, "error": "unknown action"}, 400)


ROUTE_HOOKS.append(_639zzzzzzzzzzzzze_routes)


TERM_PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>MoveEye - Terminal</title>
<style>
/*BASECSS*/
/* the look comes from the shared parts (639zzzzzzzzzzzzzva, class «ui»); the black of the terminal stays */
main.ui{max-width:980px}
#tm-out{background:#0b0e12;color:#d6e2ee;font:13px/1.5 ui-monospace,Menlo,Consolas,monospace;border:1px solid var(--line);border-radius:12px;padding:12px;min-height:200px;
  max-height:58vh;overflow:auto;white-space:pre-wrap;overflow-wrap:anywhere;margin:14px 0 0}
#tm-out .c{color:#7ee787}#tm-out .e{color:#ffa198}#tm-out .m{color:#8b949e}
.tm-in{display:flex;gap:10px;align-items:stretch;margin-top:10px}:is(#ui,.ui) .tm-in .u-f{flex:1;min-width:0;margin:0}:is(#ui,.ui) .tm-in textarea#tm-cmd{margin:0;height:100%;min-height:64px;font:16px/1.35 ui-monospace,Menlo,Consolas,monospace;resize:vertical}
:is(#ui,.ui) .tm-in>#tm-run{width:auto;margin:0;min-width:84px}.tm-two{margin-top:10px!important}
#tm-hist .u-row{font:14px ui-monospace,Menlo,monospace;white-space:pre-wrap;overflow-wrap:anywhere}
</style></head><body>
<header>
  <h1>MoveEye</h1>
  <!--NAV-->
  <span class="hdr-ctl">
    <button class="sec" id="btn-theme" onclick="toggleTheme()">&#9728;</button>
    <button class="sec" id="btn-lang" onclick="toggleLang()">DE</button>
  </span>
</header>
<main class="ui">
  <h2 class="u-h"><span class="u-ic" aria-hidden="true">💻</span><span data-i18n="Terminal">Terminal</span></h2>
  <div id="tm-block" class="u-warn" hidden></div>
  <pre id="tm-out" aria-live="polite"></pre>
  <div class="tm-in"><label class="u-f"><textarea id="tm-cmd" aria-label="Terminal" autocapitalize="off" autocorrect="off" spellcheck="false" placeholder="$ "></textarea></label>
    <button type="button" class="u-btn" id="tm-run"><span data-i18n="Run the command">Run</span></button></div>
  <div class="u-two tm-two"><button type="button" class="u-btn u-2" id="tm-stop" disabled><span data-i18n="Stop">Stop</span></button>
    <button type="button" class="u-btn u-2" id="tm-clear" data-i18n="Clear the output">Clear</button></div>
  <div class="u-bl">
    <details class="u-fold" id="tm-hd" data-mwb-skip hidden><summary class="u-row u-go"><span class="u-ic" aria-hidden="true">🕘</span><span class="u-t" data-i18n="Last commands">Last commands</span></summary><div id="tm-hist"></div></details>
    <details class="u-fold" data-mwb-skip><summary class="u-row u-go"><span class="u-ic" aria-hidden="true">🔑</span><span class="u-t" data-i18n="Run with sudo">Run with sudo</span></summary><div class="u-in">
      <label class="u-f" style="margin:0"><span data-i18n="sudo password (only for this command, never saved)">sudo password</span><input type="password" id="tm-pw" autocomplete="off"></label></div></details>
  </div>
  <div class="u-bl">
    <label class="u-row"><span class="u-ic" aria-hidden="true">🤖</span><span class="u-t" data-i18n="Claude may use the terminal">Claude may use the terminal</span><input type="checkbox" class="sw" role="switch" id="tm-claude"></label>
    <div class="u-row"><span class="u-ic" aria-hidden="true">✋</span><span class="u-t"><span data-i18n="Claude: free hand">Claude: free hand</span><small id="tm-free-st"></small></span></div>
    <div class="u-in"><div class="u-mut" data-i18n="free-note">free-note</div><button type="button" id="tm-free" class="u-btn u-2"></button></div>
  </div>
  <p class="u-sub" data-i18n="term-note">term-note</p>
</main>
<script>
/*COMMON*/
/*TERMDE*/
initAppearance().then(function () {
  const $ = s => document.querySelector(s), out = $("#tm-out"), cmd = $("#tm-cmd");
  const L = () => (typeof LANG !== "undefined" ? LANG : "de");
  let job = null, at = 0, timer = null, S = null;
  const H = (() => { try { return JSON.parse(localStorage.getItem("mw-term-hist") || "[]"); } catch (e) { return []; } })();
  function add(cls, txt) { const s = document.createElement("span"); s.className = cls; s.textContent = txt; out.appendChild(s); out.scrollTop = out.scrollHeight; }
  function hist() { const h = $("#tm-hist"); h.textContent = "";
    H.slice(-8).reverse().forEach(c => { h.appendChild(UI.row({t: c, on: () => { cmd.value = c; cmd.focus(); }})); }); $("#tm-hd").hidden = !H.length; }
  async function state() {
    let j = null; try { j = await (await fetch("/api/terminal?lang=" + L(), {cache: "no-store"})).json(); } catch (e) {}
    if (!j || !j.ok) { $("#tm-block").hidden = false; $("#tm-block").textContent = "⚠ " + ((j && j.error) || "error");
      ["#tm-run", "#tm-free", "#tm-claude"].forEach(s => $(s).disabled = true); return; }
    S = j; $("#tm-block").hidden = true;
    const m = Math.ceil(j.free / 60);
    $("#tm-free").textContent = j.free ? t("End free hand") : t("Free hand for 30 min");
    $("#tm-free-st").textContent = j.free ? t("free hand until") + " " + new Date(Date.now() + j.free * 1000).toTimeString().slice(0, 5) + " (" + m + " min)" : t("only reading");
    $("#tm-claude").checked = !!j.claude;
  }
  async function poll() {
    if (!job) return;
    let j = null; try { j = await (await fetch("/api/terminal?job=" + job + "&lang=" + L(), {cache: "no-store"})).json(); } catch (e) {}
    const x = j && j.job; if (!x) { timer = setTimeout(poll, 1000); return; }
    if (x.out.length > at) { add("", x.out.slice(at)); at = x.out.length; }
    if (x.done) { add("m", "\n[" + t("exit code") + " " + x.rc + (x.why ? " · " + t(x.why) : "") + "]\n"); job = null; $("#tm-run").disabled = false; $("#tm-stop").disabled = true; return; }
    timer = setTimeout(poll, 700);
  }
  async function run() {
    const lines = cmd.value.split("\n").map(s => s.trim()).filter(Boolean); if (!lines.length || job) return;
    const c = lines.join("\n"), pw = $("#tm-pw").value; $("#tm-pw").value = "";
    add("c", "\n$ " + c + "\n");
    const r = await post("/api/terminal", {action: "run", cmd: c, pw: pw || undefined, lang: L()});
    if (!r || !r.ok) { add("e", "⚠ " + ((r && r.error) || "error") + "\n"); return; }
    H.push(c); while (H.length > 30) H.shift(); try { localStorage.setItem("mw-term-hist", JSON.stringify(H)); } catch (e) {} hist();
    cmd.value = ""; job = r.job; at = 0; $("#tm-run").disabled = true; $("#tm-stop").disabled = false; poll();
  }
  $("#tm-run").onclick = run;
  cmd.addEventListener("keydown", e => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); run(); } });
  $("#tm-stop").onclick = () => job && post("/api/terminal", {action: "stop", job: job});
  $("#tm-clear").onclick = () => { out.textContent = ""; };
  $("#tm-free").onclick = async () => { await post("/api/terminal", {action: "free", on: !(S && S.free), lang: L()}); state(); };
  $("#tm-claude").onchange = async e => { await post("/api/terminal", {action: "claude", on: e.target.checked, lang: L()}); state(); };
  hist(); state(); setInterval(state, 30000);
});
</script>
</body></html>"""


def term_page():
    js = "Object.assign(I18N.de, " + json.dumps({k: DE.get(k, k) for k in _HX_TERM}, ensure_ascii=False) + ");"
    return render_page(TERM_PAGE, "tools").replace("/*TERMDE*/", js, 1)


# ---- Mehr › Werkzeuge › «Fernwartung & Diagnose» and Einstellungen › Entwickler: one link each ------------------------------------
_TERM_TOOL = ('<a class="tli" data-k="term" href="/terminal" style="text-decoration:none;color:inherit"><svg class="tico" viewBox="0 0 24 24" '
              'aria-hidden="true"><rect x="3" y="4" width="18" height="16" rx="2"/><path d="M7 9l3 3-3 3M12 15h5"/></svg><span class="tln">'
              '<b data-i18n="Terminal">Terminal</b><span class="tsum" data-i18n="commands on the Pi from your phone">commands on the Pi from your phone'
              '</span></span><i class="tdot"></i></a>\n  ')
if 'data-k="term"' not in TOOLS_PAGE and '<a class="tli" id="t-dev"' in TOOLS_PAGE:
    TOOLS_PAGE = TOOLS_PAGE.replace('<a class="tli" id="t-dev"', _TERM_TOOL + '<a class="tli" id="t-dev"', 1)
    TOOLS_PAGE = TOOLS_PAGE.replace("</body>", "<script>Object.assign(I18N.de, " + json.dumps(
        {"Terminal": "Terminal", "commands on the Pi from your phone": DE.get("commands on the Pi from your phone")}, ensure_ascii=False)
        + ");</script></body>", 1)
_TERM_DEV = '["🖥", "Pi screen (VNC)", "/vnc"], '
if _TERM_DEV in WEB_PAGE and '"/terminal"]' not in WEB_PAGE:
    WEB_PAGE = WEB_PAGE.replace(_TERM_DEV, _TERM_DEV + '["💻", "Terminal", "/terminal"], ', 1)


# ---- Chatten mit Claude: the tool «terminal» - program text in the data ZIP (zd_exec), like the other Claude tools -----------------
TERM_CLAUDE_PY = r'''
TERM_TOOL = ("terminal",
             "Run ONE shell command on the Raspberry Pi of MoveEye (bash, as the MoveEye user, home folder, no input, sudo only without a "
             "password). Without «free hand» only reading commands work (ls, cat, df, free, uptime, systemctl status, journalctl, apt list "
             "--upgradable …; no ; && > |sh). With «free hand» (the owner turns it on for 30 min on the page Terminal) every command - but "
             "deleting, shutdown / reboot and network changes always wait for the owner's confirmation phrase. Secrets (settings, keys, "
             "passwords, Wi-Fi) can never be read. Say what you run and why.",
             {"command": {"type": "string", "description": "the shell command, one line"}}, ["command"])
TERM_SYS = (" You have the tool «terminal» for shell commands on the Pi (see its description); right now: %s. Never ask for passwords.")


def term_claude_ready():
    return bool(CFG.get("term_on", True) and CFG.get("claude_term_on", True)) and not (globals().get("HOST") or {}).get("on")


_ccf_tool_defs_term = ccf_tool_defs


# wraps: ccf_tool_defs (639zzzzk_claude_zzzz_video …)
def ccf_tool_defs(fmt):                                        # + 639zzzzzzzzzzzzze: terminal
    lst = _ccf_tool_defs_term(fmt)
    if not term_claude_ready():
        return lst
    n, d, p, r = TERM_TOOL
    if fmt == "anthropic":
        return lst + [{"name": n, "description": d, "input_schema": {"type": "object", "properties": p, "required": r}}]
    return lst + [{"type": "function", "function": {"name": n, "description": d, "parameters": {"type": "object", "properties": p, "required": r}}}]


def term_claude(j, cmd):
    """the tool for Claude -> (text for Claude, is_error)"""
    c = " ".join(str(cmd or "").split("\n")).strip()
    L = norm_lang(j.get("lang"))
    k = term_kind(c)
    free = term_free_left() > 0
    if k == "never":
        log_event("sys", "Terminal (Claude): refused (secrets / empty): %s" % c[:120])
        return "REFUSED: this command is not allowed for Claude (it could read secrets like settings, keys, passwords or Wi-Fi access).", True
    if k == "free" and not free:
        return ("REFUSED: only reading commands now. For this the owner must first turn on «free hand» (30 min) on the page "
                "Mehr › Werkzeuge › Terminal."), True
    if k == "ask" and not free:
        return ("REFUSED: deleting, shutdown / reboot and network changes need «free hand» (page Terminal) AND the owner's confirmation phrase."), True
    if ccs_tainted(j) and k != "read":
        return "BLOCKED: after reading data (web, files, log …) no command with an effect in the same answer. Ask the user to say it again.", True
    if k == "ask":
        with CCS["lock"]:
            if any(o["op"] in ("ctl", "term") for o in CCS["pending"].get(j["cid"]) or []) or j.get("_ccs_ask"):
                return "REFUSED: only one confirmation at a time - first this one.", True
            CCS["pending"].setdefault(j["cid"], []).append({"op": "term", "cmd": c, "t": time.time()})
            j["_ccs_ask"] = True
        ph = bks_phrase_say(L)
        ccs_act(j, "💻", "ask", "$ " + c[:120] + " · " + trf("write «{p}»", L, p=ph), True, "", "asks for confirmation: terminal " + c[:120])
        log_event("sys", "Terminal (Claude): waits for the confirmation: %s" % c[:200])
        return "NEEDS CONFIRMATION - NOT DONE: «%s». The user's next message must be exactly «%s»." % (c[:200], ph), False
    ok_, txt = term_run(c, "Claude", 60)
    ccs_act(j, "💻", "ctl" if ok_ else "ctl_no", "$ " + c[:120], ok_, "", "terminal: " + c[:120])
    if k == "read":
        j["_ccs_taint"] = True
    t_ = blinki_scrub(txt)
    if len(t_) > TERM_CLAUDE_OUT:
        t_ = t_[:TERM_CLAUDE_OUT // 2] + "\n…\n" + t_[-TERM_CLAUDE_OUT // 2:]
    return ("OK" if ok_ else "FAILED") + ":\n" + t_, not ok_


_ccf_run_tool_term = ccf_run_tool


# wraps: ccf_run_tool (639zzzzk_claude_zzzz_video …)
def ccf_run_tool(j, name, args, fmt):                          # + 639zzzzzzzzzzzzze
    if str(name or "") == "terminal":
        if not term_claude_ready():
            return "REFUSED: the terminal for Claude is switched off (page Terminal).", True
        try:
            return term_claude(j, (args if isinstance(args, dict) else {}).get("command"))
        except Exception as e:
            log_event("sys", "Terminal (Claude): %s" % type(e).__name__)
            return "FAILED: %s" % type(e).__name__, True
    return _ccf_run_tool_term(j, name, args, fmt)


_ccs_confirm_term = ccs_confirm


# wraps: ccs_confirm (639zzzzk_claude_zzz_steuern): «op term» = a command waiting for the phrase
def ccs_confirm(cid, ops, L):                                  # + 639zzzzzzzzzzzzze
    mine = [o for o in ops if o.get("op") == "term"]
    acts, lines = _ccs_confirm_term(cid, [o for o in ops if o.get("op") != "term"], L)
    for o in mine:
        if time.time() - float(o.get("t") or 0) > 300 or term_free_left() <= 0:
            txt = tr("Not done: the confirmation came too late or «free hand» has ended.", L)
            acts.append({"k": "dev", "ic": "💻", "op": "ctl_no", "t": "$ " + o["cmd"][:120], "ok": False, "msg": txt, "en": "not done: terminal " + o["cmd"][:120]})
            lines.append(txt)
            continue
        log_event("sys", "Terminal (Claude, confirmed by the administrator): %s" % o["cmd"][:200])
        ok_, out = term_run(o["cmd"], "Claude (confirmed)", 60)
        tail = blinki_scrub(out)[-600:]
        txt = (trf("Done: {what}.", L, what="$ " + o["cmd"][:120]) if ok_ else trf("Not done: {why}", L, why="$ " + o["cmd"][:120])) + "\n" + tail
        acts.append({"k": "dev", "ic": "💻", "op": "ctl" if ok_ else "ctl_no", "t": "$ " + o["cmd"][:120], "ok": ok_, "msg": "" if ok_ else tail[-120:],
                     "en": ("done: " if ok_ else "not done: ") + "terminal " + o["cmd"][:120]})
        lines.append(txt)
    return acts, lines


_HX_TERM2 = {"Not done: the confirmation came too late or «free hand» has ended.": (
    "Nicht ausgeführt: Die Bestätigung kam zu spät oder «Freie Hand» ist abgelaufen.",
    "Pas exécuté : la confirmation est arrivée trop tard ou la «main libre» est terminée.",
    "Non eseguito: la conferma è arrivata troppo tardi o la «mano libera» è terminata.",
    "Betg exequì: la confermaziun è vegnida memia tard u la «maun libra» è terminada.")}
hx_register(_HX_TERM2)

_cc_call_term = cc_call


# wraps: cc_call (639zzzzk_claude_zzz_steuern): one line about the terminal in the system text
def cc_call(j):                                                # + 639zzzzzzzzzzzzze
    try:
        if term_claude_ready():
            s = TERM_SYS % ("free hand for %d more min" % max(1, term_free_left() // 60) if term_free_left() else "only reading commands")
            if s not in j["system"]:
                j["system"] = j["system"] + s
    except Exception as e:
        log_event("sys", "Terminal: system text %s" % type(e).__name__)
    return _cc_call_term(j)
'''
zd_exec(TERM_CLAUDE_PY, '639zzzzzzzzzzzzze_terminal.py')


# ---- manual (HELP_PAGE de / en, HELP_X fr / it / rm): after «Pi-Bildschirm (VNC)» or at the end of «Werkzeuge» ------------------------
HELP_TERM = {
    "de": '<p id="term-help"><b>💻 Terminal:</b> <i>Mehr → Werkzeuge → Fernwartung &amp; Diagnose → Terminal</i> (auch unter <i>Einstellungen → '
          'Entwickler</i>). Befehle auf dem Pi vom Handy aus – Einfügen geht. Nur für den Administrator, nur mit Web-Passwort; alles kommt ins '
          'Protokoll. Braucht ein Befehl sudo mit Passwort, gibst du es unter «🔑 sudo-Passwort» nur für diesen einen Befehl mit (wird nie '
          'gespeichert). <b>Claude im Chat</b> kann das Terminal auch nutzen: ab Werk liest Claude nur (Status, Protokolle, Speicher). Mit '
          '«Freie Hand für 30 Min.» darf Claude alle Befehle ausführen – Löschen, Herunterfahren / Neustart und Netzwerk aber immer erst nach '
          'deiner Formel. Geheimnisse (Einstellungen, Schlüssel, Passwörter, WLAN) liest Claude nie.</p>',
    "en": '<p id="term-help"><b>💻 Terminal:</b> <i>More → Tools → Remote care &amp; diagnosis → Terminal</i> (also under <i>Settings → '
          'Developer</i>). Commands on the Pi from your phone – pasting works. Only for the administrator, only with a web password; everything '
          'goes into the log. If a command needs sudo with a password, give it under «🔑 sudo password» for this one command only (never saved). '
          '<b>Claude in the chat</b> can use the terminal too: by default Claude only reads (status, logs, storage). With «Free hand for 30 min» '
          'Claude may run every command – but deleting, shutdown / reboot and network always only after your phrase. Claude never reads secrets '
          '(settings, keys, passwords, Wi-Fi).</p>',
    "fr": '<p id="term-help"><b>💻 Terminal :</b> <i>Plus → Outils → Maintenance à distance et diagnostic → Terminal</i> (aussi sous <i>Réglages '
          '→ Développeur</i>). Des commandes sur le Pi depuis le téléphone – coller fonctionne. Seulement pour l’administrateur, seulement avec '
          'un mot de passe web ; tout va dans le journal. Si une commande demande sudo avec mot de passe, donne-le sous «🔑 mot de passe sudo» '
          'pour cette seule commande (jamais enregistré). <b>Claude dans le chat</b> peut aussi utiliser le terminal : par défaut il ne fait que '
          'lire. Avec «Main libre pendant 30 min», il peut tout exécuter – mais supprimer, éteindre / redémarrer et réseau toujours seulement '
          'après ta formule. Claude ne lit jamais de secrets.</p>',
    "it": '<p id="term-help"><b>💻 Terminale:</b> <i>Altro → Strumenti → Assistenza remota e diagnosi → Terminale</i> (anche in <i>Impostazioni '
          '→ Sviluppatore</i>). Comandi sul Pi dal telefono – incollare funziona. Solo per l’amministratore, solo con una password web; tutto '
          'finisce nel protocollo. Se un comando chiede sudo con password, inseriscila in «🔑 password sudo» solo per quel comando (mai salvata). '
          '<b>Claude nella chat</b> può usare anche il terminale: di base legge soltanto. Con «Mano libera per 30 min» può eseguire tutto – '
          'ma cancellare, spegnere / riavviare e rete sempre solo dopo la tua formula. Claude non legge mai segreti.</p>',
    "rm": '<p id="term-help"><b>💻 Terminal:</b> <i>Dapli → Utensils → Manutenziun a distanza e diagnosa → Terminal</i> (er sut <i>Parameters → '
          'Sviluppader</i>). Cumonds sin il Pi dal telefonin – encollar funcziuna. Mo per l’administratur, mo cun in pled-clav web; tut vegn en '
          'il protocol. Sch’in cumond dovra sudo cun pled-clav, al dá sut «🔑 pled-clav sudo» mo per quest cumond (mai memorisà). <b>Claude en '
          'il chat</b> po er duvrar il terminal: da fabrica legia el mo. Cun «Maun libra per 30 min» dastga el exequir tut – stizzar, studer / '
          'reaviar e rait dentant adina pir suenter tia formula. Claude na legia mai secrets.</p>',
}


def _help_term(doc, lang):
    if 'id="term-help"' in doc:
        return doc
    i = doc.find('id="vnc-help"')
    if i >= 0:
        j = doc.find("</p>", i)
        return doc[:j + 4] + HELP_TERM[lang] + doc[j + 4:] if j >= 0 else doc
    k = doc.rfind("</section>")
    return doc[:k] + HELP_TERM[lang] + doc[k:] if k >= 0 else doc + HELP_TERM[lang]


_hp_en_term = HELP_PAGE.find('<div lang="en">')
if _hp_en_term > 0:
    HELP_PAGE = _help_term(HELP_PAGE[:_hp_en_term], "de") + _help_term(HELP_PAGE[_hp_en_term:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_term(HELP_X[_L], _L)


class _TermNoZip(Exception):
    pass


def term_selftest():
    assert term_kind("df -h") == "read" and term_kind("systemctl status moveeye") == "read" and term_kind("apt list --upgradable") == "read"
    assert term_kind("journalctl -u moveeye -n 50 | tail -20") == "read", "pipes between reading commands"
    assert term_kind("ls; rm -rf /") == "ask" and term_kind("rm -rf ~/x") == "ask" and term_kind("sudo reboot") == "ask"
    assert term_kind("sudo shutdown -h now") == "ask" and term_kind("nmcli con up x") == "ask" and term_kind("sudo raspi-config") == "ask"
    assert term_kind("ip link set wlan0 down") == "ask" and term_kind("tailscale down") == "ask" and term_kind("dd if=/dev/zero of=/dev/sda") == "ask"
    assert term_kind("nmcli device status") == "read" and term_kind("tailscale status") == "read"
    assert term_kind("sudo apt-get -y upgrade") == "free" and term_kind("echo hi > x") == "free" and term_kind("pip install x") == "free"
    assert term_kind("cat ~/.config/motionwatch/settings.json") == "never" and term_kind("cat ~/.ssh/id_ed25519") == "never"
    assert term_kind("sudo cat /etc/shadow") == "never" and term_kind("cat MotionWatch_Signierschluessel.txt") == "never"
    assert term_kind("find / -delete") == "ask" and term_kind("find . -exec rm {} ;") != "read"
    assert _term_cmdline("sudo apt-get update", "x").startswith("sudo -S -p '' ") and _term_cmdline("sudo ls", None).startswith("sudo -n ")
    ok_, txt = term_run("echo mw-term-$((6*7))", "selftest", 10)
    assert ok_ and "mw-term-42" in txt, txt
    ok_, txt = term_run("sleep 5", "selftest", 1)
    assert not ok_ and "time limit" in txt, txt
    keep = CFG.get("term_free_until")
    tdir = tempfile.mkdtemp(prefix="mw_term_st_")
    try:                                                       # the tool for Claude (from the data ZIP - without it the tool is missing)
        if "term_claude" not in globals():
            raise _TermNoZip()                                 # read · refused · confirmation · after the phrase
        CFG["term_free_until"] = 0.0
        j = {"cid": "term-selftest", "lang": "de", "system": "", "acts": []}
        t_, err = term_claude(j, "uname -s")
        assert not err and t_.startswith("OK") and "Linux" in t_, t_
        j = {"cid": "term-selftest", "lang": "de", "system": "", "acts": []}
        t_, err = term_claude(j, "touch %s/x" % tdir)
        assert err and "REFUSED" in t_ and not os.path.exists(os.path.join(tdir, "x")), "without free hand: only reading"
        assert term_claude(j, "cat ~/.ssh/id_rsa")[0].startswith("REFUSED"), "secrets never"
        CFG["term_free_until"] = time.time() + 60
        t_, err = term_claude(j, "touch %s/x" % tdir)
        assert not err and os.path.exists(os.path.join(tdir, "x")), "free hand: runs"
        j = {"cid": "term-selftest", "lang": "de", "system": "", "acts": []}
        t_, err = term_claude(j, "rm -r %s" % tdir)
        assert not err and t_.startswith("NEEDS CONFIRMATION") and os.path.isdir(tdir), "deleting waits for the phrase"
        with CCS["lock"]:
            ops = CCS["pending"].pop("term-selftest", [])
        assert [o["op"] for o in ops] == ["term"], ops
        acts, lines = ccs_confirm("term-selftest", ops, "de")
        assert acts and acts[0]["ok"] and not os.path.isdir(tdir), (acts, lines)
    except _TermNoZip:
        pass
    finally:
        CFG["term_free_until"] = keep
        if "CCS" in globals():
            with CCS["lock"]:
                CCS["pending"].pop("term-selftest", None)
        shutil.rmtree(tdir, ignore_errors=True)
    assert 'data-k="term"' in TOOLS_PAGE and "/api/terminal" in TERM_PAGE and 'id="term-help"' in HELP_PAGE
    assert all(k in DE for k in _HX_TERM) and all(TRX[x].get(k) for x in ("fr", "it", "rm") for k in _HX_TERM), "texts in 5 languages"
    return "kinds (read / free / ask / never), Claude tool with the phrase, sudo never asks, run + time limit, page, manual, texts"


SELFTEST_EXTRA.append(("Terminal for the owner and Claude (639zzzzzzzzzzzzze)", term_selftest))
