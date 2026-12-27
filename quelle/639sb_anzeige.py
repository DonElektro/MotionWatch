#@ MoveEye – Teil 639sb: «Anzeige» – 3× schnell auf das MoveEye-Logo tippen öffnet eine eigene Webseite des Besitzers (Adresse in den Einstellungen, leer ab Werk) oder, ab 5.42.0, die gespeicherte eigene Ansicht in einem kleinen Fenster. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: web, programm, rechte
#@ Einstieg: _pf_anzeige() (in PAGE_FILTERS), ANZEIGE_JS, anzeige_url_ok() (auch für set_text, 030), anzeige_may(), _anzeige_routes() (ROUTE_HOOKS: /api/anzeige, /api/anzeige/rahmen, /ansicht, /loeschen), anzeige_view_info() / _check() / _save() / _delete(), App._build_header (Fenster), Einstellung anzeige_url
#@ Überschreibt: App._build_header (639s)
#@ Startet: –
#@ Tests: werkzeuge/anzeige_logo_test.py, anzeige_selftest
#@ Entscheide: 3× aufs Logo = Anzeige, im gleichen Tab (Besitzer 23.12.2026 23:26, Codewort); Besitzer und Familie ja, Kind / Freund / «Nur ansehen» / Gäste nein;
#@   die Adresse steht auch im Pi-Fenster «Einfach» (Besitzer 24.12.2026 18:03, Codewort);
#@   eigene Ansicht im kleinen Fenster, MoveEye bleibt dahinter offen, der Alarm liegt darüber (Besitzer 27.12.2026, haupt-37, Codewort)
# ----------------------------------------------------------------------------
#   * 3 Tipper innerhalb ANZEIGE_TAP_MS, danach ANZEIGE_WAIT_MS Ruhe: ein 4. Tipper bricht ab (7 = Murmeltier, 510). Ein einzelner Tipper wird
#     nie verzögert (die Tipper werden nur gezählt); langer Druck (639s) und Versionsnummer (584) bleiben.
#   * Gleicher Tab: die Zielseite darf sich nicht einbetten lassen, und Safari sperrt neue Tabs aus einem Zeitgeber. Zurück = MoveEye.
#   * Die Adresse ist privat: Art «secret» (geht nie mit /api/schema an die Seite, auch nicht an Benutzer), der Schlüssel enthält «url»
#     (Diagnose-Paket «***», Protokoll nur «geändert»), sie steht in keiner Seite – das Skript holt sie erst beim 3. Tippen über
#     GET /api/anzeige (nur Besitzer und Familie, nie App-Schlüssel, nie im Bedienermodus, nie auf der öffentlichen Demo beim Host, 639zzzzw).
#   * Eigene Ansicht (5.42.0): ein ganzes HTML-Dokument, das der Besitzer in den Einstellungen einfügt (eigene Datei ANZEIGE_FILE im
#     Einstellungsordner, nie in CFG / Diagnose-Paket / Testversion; Werkseinstellungen löschen sie). Es ist FREMDER CODE, darum dreifach zu:
#       /api/anzeige/ansicht  der Inhalt, unverändert, mit CSP «sandbox allow-scripts; default-src 'none' …» (ANZEIGE_CSP): fremder
#                             Ursprung, kein Zugriff auf MoveEye, kein Abruf. Als Seite im Tab geöffnet kommt stattdessen der Rahmen.
#       /api/anzeige/rahmen   fester Code von MoveEye mit CSP «frame-src 'self'»: ein Wegnavigieren der Ansicht (location, Link, meta
#                             refresh) nach aussen verlässt das Gerät nie; lädt sie ein zweites Mal, geht das Fenster zu.
#       #anz-win              das Fenster auf der Seite, z-index 29: unter Kopf (30), Meldungen (90), Wecker (120) und allem anderen.
#     Nachrichten (postMessage) aus der Ansicht wertet niemand aus. Beide Antworten sind direct_passthrough: kein after_request setzt etwas ein.
#   * Öffentliche Seiten (/spiele, /info, /g/ …) haben keine Rolle (550 auth): dort gibt es weder Skript noch Adresse.
CFG.setdefault("anzeige_url", ""); DEFAULTS.setdefault("anzeige_url", "")
FACTORY_CFG.setdefault("anzeige_url", "")
TEXTS.append(("Device & help", "anzeige_url", "Address of the display page (3 quick taps on the logo)", "secret", None))
TEXT_SPECS["anzeige_url"] = ("secret", None)
USER_SETTINGS_DENY.add("anzeige_url"); APPKEY_DENY_KEYS.add("anzeige_url"); LOCK_DENY_KEYS.add("anzeige_url")
AUDIT_SECRET_KEYS.add("anzeige_url")
SIMPLE_KEYS.add("anzeige_url")                            # «Simple» shows it too (web and window; MENU_MAIN alone hides it in the window)
ANZEIGE_PATHS = ("/api/anzeige", "/api/anzeige/rahmen", "/api/anzeige/ansicht", "/api/anzeige/loeschen")
APPKEY_DENY_PATHS.update(ANZEIGE_PATHS); LOCK_DENY_PATHS.update(ANZEIGE_PATHS)
ANZEIGE_FILE = "anzeige_ansicht.html"                     # the saved view (settings folder); never in the test version (TESTV_SKIP, 639zzzzzzzu)
FACTORY_DATA.append(ANZEIGE_FILE)
ANZEIGE_MAX = 300 * 1024
ANZEIGE_CSP = ("sandbox allow-scripts; default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src data:; font-src data:; "
               "media-src data:; form-action 'none'; base-uri 'none'; frame-ancestors 'self'; webrtc 'block'")
ANZEIGE_CSP_RAHMEN = ("default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; frame-src 'self'; form-action 'none'; "
                      "base-uri 'none'; frame-ancestors 'self'")

ANZEIGE_TAP_MS = 700                                      # the three taps
ANZEIGE_WAIT_MS = 500                                     # then quiet: no 4th tap
ANZEIGE_BAD = "only an address with http:// or https:// and without a name, password or key in it"
ANZEIGE_HINT = ("Tap the MoveEye logo 3 times quickly: this page opens in the same tab, «Back» leads to MoveEye again. While it is open, "
                "MoveEye does not show the alarm on this device – push messages keep coming. It needs the internet and you must be logged in there.")
ANZEIGE_VIEW_HINT = ("If a view is saved, 3 taps open it in a small window, also without internet. MoveEye stays open behind it, the alarm "
                     "is still shown.")
SET_HELP["anzeige_url"] = (ANZEIGE_HINT, "Empty.")

# key = English text: (Deutsch, Français, Italiano, Rumantsch)
_HX_ANZEIGE = {
    "Address of the display page (3 quick taps on the logo)": (
        "Adresse der Anzeige (3× aufs Logo tippen)", "Adresse de l’affichage (3 touchers sur le logo)",
        "Indirizzo della pagina (3 tocchi sul logo)", "Adressa da la pagina (3 smatgs sin il logo)"),
    ANZEIGE_HINT: (
        "3× schnell aufs MoveEye-Logo tippen: Diese Seite öffnet sich im gleichen Tab, «Zurück» führt wieder zu MoveEye. Solange sie offen "
        "ist, zeigt MoveEye auf diesem Gerät den Alarm nicht – Push-Nachrichten kommen weiter. Sie braucht Internet, und du musst dort "
        "angemeldet sein.",
        "Toucher 3 fois rapidement le logo MoveEye : cette page s’ouvre dans le même onglet, « Retour » ramène à MoveEye. Tant qu’elle est "
        "ouverte, MoveEye n’affiche pas l’alarme sur cet appareil – les messages push arrivent toujours. Il faut internet et y être connecté.",
        "Tocca 3 volte velocemente il logo MoveEye: questa pagina si apre nella stessa scheda, «Indietro» riporta a MoveEye. Finché è aperta, "
        "MoveEye non mostra l’allarme su questo dispositivo – i messaggi push continuano ad arrivare. Serve internet e devi avere effettuato "
        "l’accesso.",
        "Smatga 3 giadas svelt sin il logo da MoveEye: questa pagina s’avra en il medem tab, «Enavos» maina puspè tar MoveEye. Uschè ditg "
        "ch’ella è averta, na mussa MoveEye betg l’alarm sin quest apparat – ils messadis push arrivan vinavant. I dovra internet e ti stos "
        "esser annunzià là."),
    ANZEIGE_BAD: (
        "nur eine Adresse mit http:// oder https:// und ohne Namen, Passwort oder Schlüssel darin",
        "seulement une adresse avec http:// ou https://, sans nom, mot de passe ni clé",
        "solo un indirizzo con http:// o https://, senza nome, password o chiave",
        "mo ina adressa cun http:// u https://, senza num, pled-clav u clav"),
    "No address for the display page yet.": (
        "Noch keine Adresse für die Anzeige.", "Pas encore d’adresse pour l’affichage.", "Ancora nessun indirizzo per la pagina.",
        "Anc nagina adressa per la pagina."),
    "Enter the address": ("Adresse eintragen", "Saisir l’adresse", "Inserire l’indirizzo", "Endatar l’adressa"),
    "The owner can enter it in the settings.": (
        "Der Besitzer kann sie in den Einstellungen eintragen.", "Le propriétaire peut la saisir dans les réglages.",
        "Il proprietario può inserirlo nelle impostazioni.", "Il possessur po endatar ella en ils parameters."),
    "This device reports no network. The display page needs the internet.": (
        "Dieses Gerät meldet: kein Netz. Die Anzeige braucht Internet.", "Cet appareil signale : pas de réseau. L’affichage a besoin d’internet.",
        "Questo dispositivo segnala: nessuna rete. La pagina ha bisogno di internet.", "Quest apparat annunzia: nagina rait. La pagina dovra internet."),
    "MoveEye does not answer right now. Try again.": (
        "MoveEye antwortet gerade nicht. Nochmals versuchen.", "MoveEye ne répond pas pour l’instant. Réessayer.",
        "MoveEye non risponde al momento. Riprova.", "MoveEye na respunda betg il mument. Emprova anc ina giada."),
    "The display page cannot be reached from here.": (
        "Die Anzeige ist von hier nicht erreichbar.", "L’affichage n’est pas joignable d’ici.", "La pagina non è raggiungibile da qui.",
        "La pagina n’è betg cuntanschibla da qua."),
    "Own view": ("Eigene Ansicht", "Vue personnelle", "Vista personale", "Atgna vista"),
    "Open fully": ("Ganz öffnen", "Ouvrir en entier", "Apri per intero", "Avrir dal tut"),
    "Paste view": ("Ansicht einfügen", "Coller la vue", "Incolla la vista", "Encollar la vista"),
    "Delete view": ("Ansicht löschen", "Supprimer la vue", "Elimina la vista", "Stizzar la vista"),
    "Delete the saved view?": ("Gespeicherte Ansicht löschen?", "Supprimer la vue enregistrée ?", "Eliminare la vista salvata?", "Stizzar la vista memorisada?"),
    "No view saved.": ("Keine Ansicht gespeichert.", "Aucune vue enregistrée.", "Nessuna vista salvata.", "Nagina vista memorisada."),
    "View saved": ("Ansicht gespeichert", "Vue enregistrée", "Vista salvata", "Vista memorisada"),
    "View deleted": ("Ansicht gelöscht", "Vue supprimée", "Vista eliminata", "Vista stizzada"),
    "Paste the copied page here, then «Save».": (
        "Kopierte Seite hier einsetzen, dann «Speichern».", "Colle ici la page copiée, puis «Enregistrer».",
        "Incolla qui la pagina copiata, poi «Salva».", "Encolla qua la pagina copiada, lura «Memorisar»."),
    "There is nothing to save: copy the page first.": (
        "Es ist nichts da: zuerst die Seite kopieren.", "Il n’y a rien : copie d’abord la page.", "Non c’è nulla: copia prima la pagina.",
        "I n’è nagut qua: copiescha l’emprim la pagina."),
    "Too big: at most 300 KB.": ("Zu gross: höchstens 300 KB.", "Trop grand : 300 Ko au maximum.", "Troppo grande: al massimo 300 KB.", "Memia grond: maximal 300 KB."),
    "This is not a whole HTML page.": (
        "Das ist keine ganze HTML-Seite.", "Ce n’est pas une page HTML complète.", "Non è una pagina HTML completa.", "Quai n’è betg ina pagina HTML cumpletta."),
    "The view could not be saved.": (
        "Die Ansicht konnte nicht gespeichert werden.", "La vue n’a pas pu être enregistrée.", "Non è stato possibile salvare la vista.",
        "La vista n’ha betg pudì vegnir memorisada."),
    "The view could not be deleted.": (
        "Die Ansicht konnte nicht gelöscht werden.", "La vue n’a pas pu être supprimée.", "Non è stato possibile eliminare la vista.",
        "La vista n’ha betg pudì vegnir stizzada."),
    ANZEIGE_VIEW_HINT: (
        "Ist eine Ansicht gespeichert, öffnet 3× Tippen sie in einem kleinen Fenster, auch ohne Internet. MoveEye bleibt dahinter offen, der "
        "Alarm wird weiter angezeigt.",
        "Si une vue est enregistrée, 3 touchers l’ouvrent dans une petite fenêtre, même sans internet. MoveEye reste ouvert derrière, l’alarme "
        "s’affiche toujours.",
        "Se è salvata una vista, 3 tocchi la aprono in una piccola finestra, anche senza internet. MoveEye resta aperto dietro, l’allarme viene "
        "ancora mostrato.",
        "Sch’ina vista è memorisada, l’avran 3 smatgs en ina pitschna fanestra, er senza internet. MoveEye resta avert davostiers, l’alarm vegn "
        "mussà vinavant."),
}
hx_register(_HX_ANZEIGE)
_ANZEIGE_TX = ("No address for the display page yet.", "Enter the address", "The owner can enter it in the settings.",
               "This device reports no network. The display page needs the internet.", "MoveEye does not answer right now. Try again.", "Close",
               "Own view", "Open fully")
_ANZEIGE_TX_OWN = ("Paste view", "Delete view", "Delete the saved view?", "No view saved.", "View saved", "View deleted", "Paste the copied page here, then «Save».",
                   "There is nothing to save: copy the page first.", "Too big: at most 300 KB.", "This is not a whole HTML page.", "The view could not be saved.",
                   "The view could not be deleted.", ANZEIGE_VIEW_HINT, "Save", "Saved", "Delete")


def anzeige_url_ok(v):
    """http(s) with a real server name; no login (user:password@) and nothing in it that looks like a password, key or token"""
    if not _http_ok(v) or re.search(r"[\x00-\x20\x7f\"'<>\\`]", v):
        return False
    from urllib.parse import parse_qsl, urlparse
    u = urlparse(v)
    if "@" in u.netloc:
        return False
    names = [k for part in (u.query, u.fragment.rpartition("?")[2]) for k, _v in parse_qsl(part, keep_blank_values=True)]
    return not any(re.search(r"pass|kennwort|^pw|token|secret|auth|(^|[_-])(api)?key$|^apikey|^sig(nature)?$|session", k, re.I) for k in names)


def anzeige_may():
    """owner and family - never a page without a login (guests), an app key, the operator mode or the public demo on the web host"""
    from flask import g as _g, has_request_context
    if not has_request_context() or getattr(_g, "appkey", None) or CFG.get("lock_on") or (globals().get("HOST") or {}).get("on"):
        return False
    r = getattr(_g, "role", "")                             # public pages (/spiele, /info …) have no role: ""
    return ROLE_OLD.get(r, r) in ("admin", "family")


def anzeige_own():
    """may save and delete the view: only the owner (never an app key, the operator mode, the demo on the web host)"""
    from flask import g as _g
    return anzeige_may() and getattr(_g, "role", "") == "admin"


def _anzeige_file():
    return os.path.join(DATA_DIR, ANZEIGE_FILE)


def anzeige_view_info():
    """{"t", "size"} of the saved view, or None"""
    try:
        st = os.stat(_anzeige_file())
    except OSError:
        return None
    return {"t": int(st.st_mtime), "size": st.st_size} if 0 < st.st_size <= ANZEIGE_MAX else None


def anzeige_view_check(raw):
    """"" = a whole HTML page as text, else what is wrong with it"""
    if len(raw) > ANZEIGE_MAX:
        return "Too big: at most 300 KB."
    try:
        t = raw.decode("utf-8")
    except UnicodeDecodeError:
        return "This is not a whole HTML page."
    if not t.strip("\ufeff \t\r\n"):
        return "There is nothing to save: copy the page first."
    head = re.sub(r"\A(?:[\ufeff\s]+|<!--.*?-->)*", "", t[:20000], flags=re.S)
    if "\0" in t or not re.match(r"<(?:!doctype\s+html|html)[\s>]", head, re.I) or not re.search(r"</(?:html|body)\s*>", t, re.I):
        return "This is not a whole HTML page."
    return ""


def anzeige_view_save(raw):
    """complete or not at all: a new file next to it, then renamed; readable only for the user of MoveEye"""
    p = _anzeige_file()
    tmp = p + ".tmp"
    try:
        with open(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "wb") as f:
            f.write(raw)
            f.flush(); os.fsync(f.fileno())
        os.replace(tmp, p)
        return True
    except OSError:
        try:
            os.remove(tmp)
        except OSError:                                     # quiet: it was never written
            pass
        return False


def anzeige_view_delete():
    try:
        os.remove(_anzeige_file())
    except FileNotFoundError:                               # quiet: nothing was saved
        pass
    except OSError:
        return False
    return True


def _ra_anzeige(role, path, method, d, perms=None):         # ROLE_HOOKS
    if path in ANZEIGE_PATHS and role != "admin":
        return method in ("GET", "HEAD") and ROLE_OLD.get(role, role) == "family"
    return ROLE_NEXT


ROLE_HOOKS.append(_ra_anzeige)


# the frame around the view: only code of MoveEye. frame-src 'self' holds for every address the view goes to; a second load = it left its page
ANZEIGE_RAHMEN_HTML = """<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="referrer" content="no-referrer"><title>MoveEye</title><style>html,body{margin:0;height:100%;background:#fff}body{display:flex;flex-direction:column}
iframe{flex:1;width:100%;min-height:0;border:0;display:block;background:#fff}
#top{display:flex;justify-content:flex-end;background:#17202b;padding:env(safe-area-inset-top,0px) 6px 0}#top[hidden]{display:none}
#top a{width:44px;height:44px;line-height:44px;text-align:center;color:#e8eef5;font:24px/44px system-ui,sans-serif;text-decoration:none}</style></head><body>
<div id="top" hidden><a href="/" aria-label="__CLOSE__">×</a></div>
<iframe id="v" title="__TITLE__" sandbox="allow-scripts" referrerpolicy="no-referrer"></iframe>
<script>(function () {
  var f = document.getElementById("v"), n = 0, tab = window.top === window;
  document.getElementById("top").hidden = !tab;
  f.addEventListener("load", function () {
    if (!f.getAttribute("src") || ++n < 2) return;
    f.remove(); if (tab) location.replace("/"); else try { parent._anzWeg(); } catch (e) {}
  });
  f.src = "/api/anzeige/ansicht";
})();</script></body></html>"""


def _anzeige_routes(app, reply, body):
    from flask import Response, g, request

    def lang_():
        return norm_lang(request.args.get("lang") or CFG.get("lang"))

    def nein(text, code):
        return reply({"ok": False, "error": tr(text, lang_())}, code)

    def too_big():                                          # refused before anything of it is read
        if request.path == "/api/anzeige/ansicht" and request.method == "POST":
            n = request.content_length
            if n is None or n > ANZEIGE_MAX:
                return Response(json.dumps({"ok": False, "error": tr("Too big: at most 300 KB.", lang_())}), 413, mimetype="application/json",
                                headers={"Connection": "close"})
        return None
    app.before_request_funcs.setdefault(None, []).insert(0, too_big)

    def html(data, csp):                                    # direct_passthrough: no after_request puts code or styles of MoveEye into it
        return Response(data, mimetype="text/html", direct_passthrough=True,
                        headers={"Content-Security-Policy": csp, "X-Frame-Options": "SAMEORIGIN", "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff",
                                 "Referrer-Policy": "no-referrer", "X-DNS-Prefetch-Control": "off", "Vary": "Sec-Fetch-Dest"})

    def rahmen():
        L = lang_()
        return html(ANZEIGE_RAHMEN_HTML.replace("__CLOSE__", html_escape(tr("Close", L), quote=True)).replace("__TITLE__", html_escape(tr("Own view", L), quote=True)).encode(),
                    ANZEIGE_CSP_RAHMEN)

    @app.route("/api/anzeige/rahmen")
    def api_anzeige_rahmen():
        return rahmen() if anzeige_may() else reply({"ok": False, "error": "not allowed"}, 403)

    @app.route("/api/anzeige/ansicht", methods=["GET", "POST"])
    def api_anzeige_ansicht():
        if request.method == "POST":
            if not anzeige_own():
                return reply({"ok": False, "error": "not allowed"}, 403)
            raw = request.get_data()
            err = anzeige_view_check(raw)
            if err:
                return nein(err, 400)
            if not anzeige_view_save(raw):
                return nein("The view could not be saved.", 500)
            log_event("web", "Own view: saved")             # never the content
            return reply({"ok": True, "view": anzeige_view_info()})
        if not anzeige_may():
            return reply({"ok": False, "error": "not allowed"}, 403)
        try:
            with open(_anzeige_file(), "rb") as f:
                raw = f.read(ANZEIGE_MAX + 1)
        except OSError:
            raw = b""
        if not raw or len(raw) > ANZEIGE_MAX:
            return nein("No view saved.", 404)
        if request.headers.get("Sec-Fetch-Dest") == "document":    # opened in a tab: there, too, only inside the frame (it could leave otherwise)
            return rahmen()
        return html(raw, ANZEIGE_CSP)

    @app.route("/api/anzeige/loeschen", methods=["POST"])
    def api_anzeige_loeschen():
        if not anzeige_own():
            return reply({"ok": False, "error": "not allowed"}, 403)
        there = anzeige_view_info() is not None
        if not anzeige_view_delete():
            return nein("The view could not be deleted.", 500)
        if there:
            log_event("web", "Own view: deleted")
        return reply({"ok": True, "view": None})

    @app.route("/api/anzeige")
    def api_anzeige():
        if not anzeige_may():
            return reply({"ok": False, "error": "not allowed"}, 403)
        u = str(CFG.get("anzeige_url") or "")
        r = reply({"ok": True, "url": u if anzeige_url_ok(u) else "", "own": anzeige_own(), "view": anzeige_view_info()})
        r.headers["Cache-Control"] = "no-store"
        return r


ROUTE_HOOKS.append(_anzeige_routes)

ANZEIGE_JS = r"""<style id="anz-css">header h1{touch-action:manipulation}
#anz-msg{position:fixed;left:50%;top:calc(64px + env(safe-area-inset-top,0px));transform:translateX(-50%);z-index:99990;box-sizing:border-box;width:min(420px,calc(100vw - 24px));display:flex;gap:10px;align-items:flex-start;
padding:12px 8px 12px 14px;border-radius:14px;background:var(--panel,#17202b);color:var(--txt,#e8eef5);border:1px solid var(--line,#2c3a4a);box-shadow:0 10px 30px rgba(0,0,0,.45);font-size:15px;line-height:1.4}
#anz-msg>div{flex:1;min-width:0;padding-top:9px}#anz-msg a{display:block;color:var(--acc,#ff9f43);font-weight:600;padding:12px 0 6px;text-decoration:none}
#anz-msg button{flex:none;width:44px;height:44px;border:0;border-radius:50%;background:transparent;color:inherit;font-size:24px;line-height:1;padding:0;cursor:pointer}
/* the saved view: always the same corner and size; below the header (30), toasts (90), the wake-up banner (120) and every other layer */
#anz-win{position:fixed;z-index:29;box-sizing:border-box;display:flex;flex-direction:column;overflow:hidden;margin:0;padding:0;
left:calc(8px + env(safe-area-inset-left,0px));right:calc(8px + env(safe-area-inset-right,0px));bottom:calc(8px + env(safe-area-inset-bottom,0px));
--anz-max:max(150px,calc(100vh - var(--anz-top,0px) - 16px - env(safe-area-inset-bottom,0px)));height:min(50vh,var(--anz-max));
border-radius:16px;border:1px solid #2c3a4a;background:#17202b;color:#e8eef5;box-shadow:0 10px 34px rgba(0,0,0,.5)}
@supports(height:100dvh){#anz-win{--anz-max:max(150px,calc(100dvh - var(--anz-top,0px) - 16px - env(safe-area-inset-bottom,0px)));height:min(50dvh,var(--anz-max))}}
@media(min-width:600px){#anz-win{left:auto;width:420px;height:min(520px,var(--anz-max))}}
body.videoonly #anz-win{display:none}
#anz-win>div{flex:none;display:flex;align-items:center;justify-content:space-between;min-height:44px;padding:0 2px 0 4px;background:#17202b}
#anz-win button{min-width:44px;height:44px;min-height:44px;margin:0;padding:0 12px;border:0;border-radius:12px;background:transparent;box-shadow:none;color:#e8eef5;font:600 15px/1 system-ui,sans-serif;cursor:pointer}
#anz-win button:focus-visible{outline:2px solid #7db4ff;outline-offset:-4px}
#anz-win button.anz-x{margin-left:auto;padding:0;width:44px;border-radius:50%;font-size:24px;font-weight:400}
#anz-win iframe{flex:1;width:100%;min-height:0;border:0;display:block;background:#fff}
#anz-view{margin-top:14px}#anz-view .anz-b{display:flex;gap:8px;flex-wrap:wrap;margin:8px 0}#anz-view .anz-b button{flex:1 1 130px;min-height:44px;margin:0}
#anz-view textarea{width:100%;box-sizing:border-box;height:110px;margin-top:6px;padding:8px;font:12px/1.4 ui-monospace,monospace;background:var(--field,#0f1620);color:var(--txt,#e8eef5);border:1px solid var(--line,#2c3a4a);border-radius:10px}#anz-view [hidden]{display:none!important}</style>
<script>
(function () {
  if (window._anz) return; window._anz = true;
  const TX = /*ANZTX*/{}, TAP = 700, WAIT = 500;
  const T = k => { let l = ""; try { l = (typeof LANG !== "undefined" && LANG) || localStorage.getItem("mw-lang") || ""; } catch (e) {} return (TX[l || document.documentElement.lang] || {})[k] || k; };
  let win = window; try { if (window.top.location.href) win = window.top; } catch (e) {}
  function msg(text, link) {
    let b = document.getElementById("anz-msg"); if (b) b.remove();
    b = document.createElement("div"); b.id = "anz-msg"; b.setAttribute("role", "status");
    const c = document.createElement("div"); c.textContent = text;
    if (link) { const a = document.createElement("a"); a.href = "/settings?setting=anzeige_url"; a.textContent = T("Enter the address") + " ›"; c.appendChild(a); }
    const x = document.createElement("button"); x.type = "button"; x.textContent = "×"; x.setAttribute("aria-label", T("Close")); x.onclick = () => b.remove();
    b.append(c, x); document.body.appendChild(b);
    setTimeout(() => b.remove(), 10000);
  }
  const ask = () => fetch("/api/anzeige", {cache: "no-store"}).then(r => { if (!r.ok) throw 0; return r.json(); }).catch(() => null);
  const NONET = "This device reports no network. The display page needs the internet.", off = () => navigator.onLine === false;
  // ---- the saved view in a small window; the page behind stays usable (no dim, no scroll lock) ----
  let W = null, back = null;
  const room = () => { const h = document.querySelector("header"), r = h && h.getClientRects().length ? h.getBoundingClientRect() : null;
    if (W) W.style.setProperty("--anz-top", Math.max(0, Math.round(r ? r.bottom : 0)) + "px"); };
  function shut() {
    if (!W) return; const had = W.contains(document.activeElement); W.remove(); W = null; removeEventListener("resize", room);
    const b = back; back = null; if (had || document.activeElement === document.body) try { b.focus({preventScroll: true}); } catch (e) {}
  }
  window._anzWeg = shut;                                    // the frame (/api/anzeige/rahmen): the view left its page
  function open(j) {
    if (W) return;
    const h1 = document.querySelector("header h1"), a = document.activeElement; back = a && a !== document.body ? a : h1;
    if (back === h1 && h1 && !h1.hasAttribute("tabindex")) { h1.tabIndex = -1; h1.style.outline = "none"; }
    W = document.createElement("div"); W.id = "anz-win"; W.setAttribute("role", "dialog"); W.setAttribute("aria-label", T("Own view"));
    const bar = document.createElement("div"), x = document.createElement("button"), f = document.createElement("iframe");
    if (/^https?:\/\//i.test(j.url || "")) { const o = document.createElement("button"); o.type = "button"; o.className = "anz-o"; o.textContent = T("Open fully");
      o.onclick = () => { if (off()) msg(T(NONET)); else win.location.href = j.url; }; bar.appendChild(o); }
    x.type = "button"; x.className = "anz-x"; x.textContent = "×"; x.setAttribute("aria-label", T("Close")); x.onclick = shut; bar.appendChild(x);
    f.title = T("Own view"); f.referrerPolicy = "no-referrer"; f.src = "/api/anzeige/rahmen";
    W.append(bar, f); room(); document.body.appendChild(W); addEventListener("resize", room);
    try { x.focus({preventScroll: true}); } catch (e) {}
  }
  document.addEventListener("keydown", e => {               // Esc: first what lies above it (a sub-page, a dialog, a menu)
    if (e.key === "Escape" && W && !e.defaultPrevented && !document.body.classList.contains("fx-open") && !document.body.classList.contains("videoonly")) shut();
  });
  function go(p) {
    if (off()) p = Promise.race([p, new Promise(r => setTimeout(r, 3000, null))]);
    p.then(j => {
      if (j && j.view) open(j);                             // also without internet: it comes from MoveEye itself
      else if (off()) msg(T(NONET));
      else if (!j) msg(T("MoveEye does not answer right now. Try again."));
      else if (!/^https?:\/\//i.test(j.url || "")) msg(T("No address for the display page yet.") + (j.own ? "" : " " + T("The owner can enter it in the settings.")), j.own);
      else win.location.href = j.url;                       // the same tab: «Back» leads to MoveEye again
    });
  }
  function arm() {
    const h1 = document.querySelector("header h1"); if (!h1 || h1._anz) return; h1._anz = true;
    let n = 0, first = 0, last = -1e9, tm = 0;              // only counts - a single tap does at once what it always did
    h1.addEventListener("click", e => {
      const now = e.timeStamp || performance.now(); clearTimeout(tm);
      if (now - last > WAIT) { n = 0; first = now; }
      n++; last = now;
      if (n === 3 && now - first <= TAP) { const p = ask(); tm = setTimeout(() => { n = 0; go(p); }, WAIT); }
    });
  }
  /*ANZOWN*/
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", arm); else arm();
  setTimeout(arm, 1500);
})();
</script>"""

# Settings → «Address of the display page»: paste / delete the view (only the owner gets this part)
ANZEIGE_OWN_JS = r"""// ---- the settings: 530 textField puts an empty #anz-view under the address ----
  window._anzView = box => {
    const MAX = __MAX__, N = (tag, cls, txt) => { const e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; };
    const lang = () => { try { return LANG; } catch (e) { return "de"; } };
    const b1 = N("button", "anz-in", T("Paste view")), b2 = N("button", "sec anz-del", T("Delete")), b3 = N("button", "", T("Save")), row = N("div", "anz-b"), st = N("div", "mut anz-st"),
      er = N("div", "err"), F = N("div", "anz-f"), ta = N("textarea"), r3 = N("div", "anz-b");
    [b1, b2, b3].forEach(b => { b.type = "button"; }); b2.setAttribute("aria-label", T("Delete view")); er.setAttribute("role", "alert");
    ta.spellcheck = false; ta.setAttribute("autocapitalize", "off"); ta.setAttribute("aria-label", T("Paste the copied page here, then «Save».")); F.hidden = true;
    row.append(b1, b2); r3.append(b3); F.append(N("div", "mut", T("Paste the copied page here, then «Save».")), ta, r3);
    const p2 = n => String(n).padStart(2, "0");
    const show = v => { b2.disabled = !v; if (!v) { st.textContent = T("No view saved."); return; } const d = new Date(v.t * 1000);
      st.textContent = T("Saved") + ": " + p2(d.getDate()) + "." + p2(d.getMonth() + 1) + "." + d.getFullYear() + ", " + p2(d.getHours()) + ":" + p2(d.getMinutes()) + ", " + Math.max(1, Math.round(v.size / 1024)) + " KB"; };
    const bad = k => { er.textContent = "⚠ " + k; };
    const field = () => { F.hidden = false; ta.focus(); };
    const send = (path, text, fail) => fetch(path + "?lang=" + encodeURIComponent(lang()), {method: "POST", headers: {"Content-Type": "text/html; charset=utf-8"}, body: text, cache: "no-store"})
      .then(r => r.json()).catch(() => ({ok: false, error: T(fail)}));
    async function save(s) {
      er.textContent = "";
      const why = !s.trim() ? "There is nothing to save: copy the page first." : new Blob([s]).size > MAX ? "Too big: at most 300 KB." : "";
      if (why) { bad(T(why)); return false; }
      b1.disabled = b3.disabled = true; const r = await send("/api/anzeige/ansicht", s, "The view could not be saved."); b1.disabled = b3.disabled = false;
      if (!r.ok) { bad(r.error || T("The view could not be saved.")); return false; }
      show(r.view); ta.value = ""; F.hidden = true; try { toast("✓ " + T("View saved")); } catch (e) {} return true;
    }
    b1.onclick = async () => {
      er.textContent = ""; let s = null;
      try { if (navigator.clipboard && navigator.clipboard.readText) s = await navigator.clipboard.readText(); } catch (e) {}   // (http or refused: the field)
      if (s === null || !(await save(s))) field();
    };
    b3.onclick = () => save(ta.value);
    b2.onclick = async () => { if (!confirm(T("Delete the saved view?"))) return; er.textContent = "";
      const r = await send("/api/anzeige/loeschen", "", "The view could not be deleted."); if (!r.ok) { bad(r.error || T("The view could not be deleted.")); return; }
      show(null); shut(); try { toast("✓ " + T("View deleted")); } catch (e) {} };
    ask().then(j => { if (!j || !j.own) return; show(j.view); box.append(N("b", "", T("Own view")), row, st, er, F, N("div", "mut", T(__HINT__))); });
  };
  (window._anzQ || []).forEach(window._anzView); window._anzQ = null;"""


def _pf_anzeige(out, active, page):                         # PAGE_FILTERS
    """+ 639sb: 3 quick taps on the logo = the display page (owner and family only, the address is not in the page)"""
    if "<header" not in out or "<h1" not in out or 'id="anz-css"' in out:
        return out
    try:
        ok = anzeige_may()
    except Exception:                                       # quiet: in doubt nothing on the page
        ok = False
    i = out.rfind("</body>")
    if not ok or i < 0:
        return out
    own = 'id = "anz-view"' in out and anzeige_own()
    tx = {L: {k: tr(k, L) for k in _ANZEIGE_TX + (_ANZEIGE_TX_OWN if own else ())} for L in ("de", "fr", "it", "rm")}
    js = ANZEIGE_JS.replace("/*ANZOWN*/", ANZEIGE_OWN_JS.replace("__MAX__", str(ANZEIGE_MAX)).replace("__HINT__", json.dumps(ANZEIGE_VIEW_HINT)) if own else "", 1)
    return out[:i] + js.replace("/*ANZTX*/{}", json.dumps(tx, ensure_ascii=False).replace("</", "<\\/"), 1) + out[i:]


PAGE_FILTERS.append(_pf_anzeige)

# the setting (530 textField): the hint is always visible under the field; what is typed can be read, a saved address never comes back
_ANZEIGE_A = 'wrap.append(inp, err);\n  if (x.kind === "secret")'
if _ANZEIGE_A in WEB_PAGE:
    WEB_PAGE = WEB_PAGE.replace(_ANZEIGE_A, 'wrap.append(inp, err);\n  if (x.key === "anzeige_url") { inp.type = "text"; inp.inputMode = "url"; inp.autocapitalize = "off"; inp.spellcheck = false; if (!x.set) inp.placeholder = "https://example.org/"; '
                                'const h = el("div", "mut", t(__ANZH__)); h.id = "anz-hint"; h.style.margin = "6px 0"; wrap.appendChild(h); }\n'
                                '  if (x.kind === "secret")', 1).replace("__ANZH__", json.dumps(ANZEIGE_HINT, ensure_ascii=False), 1)
    _ANZEIGE_B = 'if (r.ok) inp.placeholder = ""; }); wrap.appendChild(c); }\n'
    WEB_PAGE = WEB_PAGE.replace(_ANZEIGE_B, _ANZEIGE_B + '  if (x.key === "anzeige_url") { const v = el("div"); v.id = "anz-view"; wrap.appendChild(v); '
                                'if (window._anzView) window._anzView(v); else (window._anzQ = window._anzQ || []).push(v); }\n', 1)
    WEB_PAGE = WEB_PAGE.replace("</body>", "<script>Object.assign(I18N.de, " + json.dumps({ANZEIGE_HINT: _HX_ANZEIGE[ANZEIGE_HINT][0]}, ensure_ascii=False)
                                + ");</script></body>", 1)

# the manual: one paragraph in «Tipps & Tricks»
ANZEIGE_HELP_JS = r"""{
"de": "<p id=\"anzeige-help\"><b>🖥 Deine Anzeige mit 3× Tippen:</b> Trage unter Einstellungen → System → Gerät &amp; Hilfe die «Adresse der Anzeige» ein (eine eigene Webseite, nur der Besitzer kann das). Tippe danach 3× schnell aufs MoveEye-Logo oben links: Die Seite öffnet sich im gleichen Tab, «Zurück» im Browser führt wieder zu MoveEye. Das geht für den Besitzer und die Familie; Kinder, Freunde, «Nur ansehen» und Gäste sehen nichts davon. Im Pi-Fenster öffnet sich der Browser des Pi. <b>Wichtig:</b> Solange die Anzeige offen ist, zeigt MoveEye auf diesem Gerät den Alarm nicht, Push-Nachrichten kommen weiter. Die Seite braucht Internet, und du musst dort angemeldet sein.</p><p id=\"anzeige-fenster\"><b>🪟 Eigene Ansicht im kleinen Fenster:</b> Kopiere eine ganze HTML-Seite und tippe bei der «Adresse der Anzeige» auf «Ansicht einfügen» (nur der Besitzer, höchstens 300 KB). Ab dann öffnet 3× Tippen aufs Logo ein kleines Fenster unten rechts, auf dem Handy unten, auch ohne Internet. MoveEye bleibt dahinter offen und bedienbar, ein Alarm liegt immer über dem Fenster. «×» schliesst, «Ganz öffnen» öffnet die Adresse wie bisher im gleichen Tab. Die Ansicht ist abgeschottet: Sie sieht nichts von MoveEye und lädt nichts aus dem Internet. Häkchen und Eingaben darin sind nach dem Schliessen weg. «Löschen» entfernt sie wieder.</p>",
"en": "<p id=\"anzeige-help\"><b>🖥 Your display page with 3 taps:</b> enter the “Address of the display page” under Settings → System → Device &amp; help (a web page of your own, only the owner can do this). Then tap the MoveEye logo at the top left 3 times quickly: the page opens in the same tab, “Back” in the browser leads to MoveEye again. This works for the owner and the family; children, friends, “view only” and guests see nothing of it. In the Pi window the browser of the Pi opens. <b>Important:</b> while the page is open, MoveEye does not show the alarm on this device, push messages keep coming. The page needs the internet and you must be logged in there.</p><p id=\"anzeige-fenster\"><b>🪟 Your own view in a small window:</b> copy a whole HTML page and tap “Paste view” at the “Address of the display page” (only the owner, at most 300 KB). From then on 3 taps on the logo open a small window at the bottom right, on the phone at the bottom, also without internet. MoveEye stays open and usable behind it, an alarm always lies above the window. “×” closes it, “Open fully” opens the address in the same tab as before. The view is sealed off: it sees nothing of MoveEye and loads nothing from the internet. Ticks and entries in it are gone after closing. “Delete” removes it again.</p>",
"fr": "<p id=\"anzeige-help\"><b>🖥 Ton affichage en 3 touchers :</b> saisis l’«Adresse de l’affichage» sous Réglages → Système → Appareil et aide (une page web à toi, seul le propriétaire peut le faire). Touche ensuite 3 fois rapidement le logo MoveEye en haut à gauche : la page s’ouvre dans le même onglet, «Retour» dans le navigateur ramène à MoveEye. Cela vaut pour le propriétaire et la famille ; enfants, amis, «Regarder seulement» et invités n’en voient rien. Dans la fenêtre du Pi, le navigateur du Pi s’ouvre. <b>Important :</b> tant que la page est ouverte, MoveEye n’affiche pas l’alarme sur cet appareil, les messages push arrivent toujours. La page a besoin d’internet et tu dois y être connecté.</p><p id=\"anzeige-fenster\"><b>🪟 Ta vue dans une petite fenêtre :</b> copie une page HTML complète et touche «Coller la vue» près de l’«Adresse de l’affichage» (seulement le propriétaire, 300 Ko au maximum). Dès lors, 3 touchers sur le logo ouvrent une petite fenêtre en bas à droite, en bas sur le téléphone, même sans internet. MoveEye reste ouvert et utilisable derrière, une alarme est toujours au-dessus de la fenêtre. «×» ferme, «Ouvrir en entier» ouvre l’adresse dans le même onglet comme avant. La vue est isolée : elle ne voit rien de MoveEye et ne charge rien depuis internet. Les coches et saisies y disparaissent après la fermeture. «Supprimer» l’enlève.</p>",
"it": "<p id=\"anzeige-help\"><b>🖥 La tua pagina con 3 tocchi:</b> inserisci l’«Indirizzo della pagina» in Impostazioni → Sistema → Dispositivo e aiuto (una tua pagina web, solo il proprietario può farlo). Poi tocca 3 volte velocemente il logo MoveEye in alto a sinistra: la pagina si apre nella stessa scheda, «Indietro» nel browser riporta a MoveEye. Vale per il proprietario e la famiglia; bambini, amici, «Solo guardare» e ospiti non ne vedono nulla. Nella finestra del Pi si apre il browser del Pi. <b>Importante:</b> finché la pagina è aperta, MoveEye non mostra l’allarme su questo dispositivo, i messaggi push continuano ad arrivare. La pagina ha bisogno di internet e devi avere effettuato l’accesso.</p><p id=\"anzeige-fenster\"><b>🪟 La tua vista in una piccola finestra:</b> copia una pagina HTML completa e tocca «Incolla la vista» presso l’«Indirizzo della pagina» (solo il proprietario, al massimo 300 KB). Da allora 3 tocchi sul logo aprono una piccola finestra in basso a destra, sul telefono in basso, anche senza internet. MoveEye resta aperto e utilizzabile dietro, un allarme sta sempre sopra la finestra. «×» chiude, «Apri per intero» apre l’indirizzo nella stessa scheda come prima. La vista è isolata: non vede nulla di MoveEye e non carica nulla da internet. Spunte e dati inseriti spariscono dopo la chiusura. «Elimina» la toglie.</p>",
"rm": "<p id=\"anzeige-help\"><b>🖥 Tia pagina cun 3 smatgs:</b> Endatescha l’«Adressa da la pagina» sut Parameters → Sistem → Apparat ed agid (ina atgna pagina web, mo il possessur po far quai). Smatga lura 3 giadas svelt sin il logo da MoveEye sura a sanestra: la pagina s’avra en il medem tab, «Enavos» en il navigatur maina puspè tar MoveEye. Quai va per il possessur e la famiglia; uffants, amis, «Mo guardar» ed osps na vesan nagut da quai. En la fanestra dal Pi s’avra il navigatur dal Pi. <b>Impurtant:</b> Uschè ditg che la pagina è averta, na mussa MoveEye betg l’alarm sin quest apparat, ils messadis push arrivan vinavant. La pagina dovra internet e ti stos esser annunzià là.</p><p id=\"anzeige-fenster\"><b>🪟 Tia vista en ina pitschna fanestra:</b> Copiescha ina pagina HTML cumpletta e smatga sin «Encollar la vista» tar l’«Adressa da la pagina» (mo il possessur, maximal 300 KB). Suenter avran 3 smatgs sin il logo ina pitschna fanestra giudim a dretga, sin il telefonin giudim, er senza internet. MoveEye resta avert e duvrabel davostiers, in alarm è adina sur la fanestra. «×» serra, «Avrir dal tut» avra l’adressa en il medem tab sco fin ussa. La vista è isolada: ella na vesa nagut da MoveEye e na chargia nagut da l’internet. Crutschs ed endataziuns èn davent suenter il serrar. «Stizzar» allontanescha ella.</p>"
}"""


def _help_anzeige(doc, p):
    i = doc.find('<section id="tips"') if p and isinstance(doc, str) and 'id="anzeige-help"' not in doc else -1
    j = doc.find("</h2>", i) if i >= 0 else -1
    return doc[:j + 5] + p + doc[j + 5:] if j >= 0 else doc


try:                                                        # (without the data zip the pages are short stand-ins - nothing to do)
    _anz_h = json.loads(ANZEIGE_HELP_JS)
    _anz_en = HELP_PAGE.find('<div lang="en">')
    if _anz_en > 0:
        HELP_PAGE = _help_anzeige(HELP_PAGE[:_anz_en], _anz_h["de"]) + _help_anzeige(HELP_PAGE[_anz_en:], _anz_h["en"])
    for _L in ("fr", "it", "rm"):
        if HELP_X.get(_L):
            HELP_X[_L] = _help_anzeige(HELP_X[_L], _anz_h[_L])
except Exception as _e:
    print(f"639sb help: {_e}")


if GUI_OK:                                                  # the Pi window: the same three taps open the browser of the Pi
    _anzeige_tk_build_header_base = App._build_header

    def _anzeige_tk_build_header(self):
        _anzeige_tk_build_header_base(self)
        self._anz_taps = []
        tl = getattr(self, "_title_box", None)
        try:
            for w_ in tl.winfo_children() if tl is not None else ():
                w_.bind("<Button-1>", self._anzeige_tap, add="+")
        except Exception:                                   # quiet: the header stays without the 3 taps
            pass

    def _anzeige_tap(self, _e=None):
        now = time.monotonic() * 1000
        job, self._anz_job = getattr(self, "_anz_job", None), None
        if job:
            try:
                self.root.after_cancel(job)
            except Exception:                               # quiet: the job has already run
                pass
        tp = getattr(self, "_anz_taps", [])
        self._anz_taps = tp = (tp if tp and now - tp[-1] <= ANZEIGE_WAIT_MS else []) + [now]
        if len(tp) == 3 and tp[2] - tp[0] <= ANZEIGE_TAP_MS and not CFG.get("lock_on"):
            self._anz_job = self.root.after(ANZEIGE_WAIT_MS, self._anzeige_open)

    def _anzeige_open(self):
        from tkinter import messagebox
        self._anz_job, self._anz_taps = None, []
        u = str(CFG.get("anzeige_url") or "")
        if not anzeige_url_ok(u):
            if messagebox.askyesno("MoveEye", tr("No address for the display page yet.") + "\n\n" + tr("Enter the address") + "?", parent=self.root):
                self.open_secs.update({"grp:sys", "sub:Device & help"})
                self.open_secs.discard("subx:Device & help")
                self._tab("settings") if self.tab != "settings" else self._schedule_rebuild()
            return
        res = []

        def work():                                         # not in the window's thread: the network may take a while
            from urllib.parse import urlparse
            import webbrowser
            p = urlparse(u)
            try:
                socket.create_connection((p.hostname, p.port or (443 if p.scheme.lower() == "https" else 80)), 5).close()
                res.append(bool(webbrowser.open(u)))
            except Exception:                               # quiet: a message follows, never with the address
                res.append(False)

        def look():
            if not res:
                self.root.after(200, look)
            elif not res[0]:
                messagebox.showinfo("MoveEye", tr("The display page cannot be reached from here."), parent=self.root)
        threading.Thread(target=work, daemon=True, name="anzeige").start()
        look()

    # wraps: App._build_header (639s)
    App._build_header = _anzeige_tk_build_header
    App._anzeige_tap = _anzeige_tap
    App._anzeige_open = _anzeige_open


def anzeige_selftest():
    keep = CFG.get("anzeige_url")
    ex = "https://example.org/seite/abc123"
    try:
        for good in (ex, "http://example.org", "HTTPS://example.org/a?b=1#c"):
            assert anzeige_url_ok(good), "639sb: refused " + good
        for bad in ("", "example.org", "javascript:alert(1)", "ftp://example.org", "https://a:b@example.org/", "https://a@example.org", "https://example.org/?token=x",
                    "https://example.org/#/x?api_key=1", "https://example.org/ a", "https://example.org/\"x", "https://"):
            assert not anzeige_url_ok(bad), "639sb: accepted " + bad
        CFG["anzeige_url"] = ex
        assert _SECRET_RE.search("anzeige_url"), "639sb: the diagnosis package would show the address"
        assert ex not in json.dumps(web_texts("de")), "639sb: the address goes to the page"
        assert not role_allows("custom", "/api/text", "POST", {"key": "anzeige_url"}, {"settings"}), "639sb: only the owner changes it"
        assert [r for r in ("family", "kid", "friend", "view", "custom") if role_allows(r, "/api/anzeige", "GET", {}, {"settings", "live"} if r == "custom" else None)] == ["family"], "639sb: roles"
        assert appkey_denied("/api/anzeige", "GET", None) and appkey_denied("/api/text", "POST", {"key": "anzeige_url"}), "639sb: app key"
        assert "TAP = %d, WAIT = %d;" % (ANZEIGE_TAP_MS, ANZEIGE_WAIT_MS) in ANZEIGE_JS and "/*ANZTX*/{}" in ANZEIGE_JS, "639sb: times"
        assert "anz-css" not in render_page("<html><head></head><body><header><h1>MoveEye</h1></header></body></html>", "live"), "639sb: page without a login"
        for p_ in ANZEIGE_PATHS[1:]:                            # the own view: family reads, only the owner saves / deletes, never an app key
            got = [r for r in ("family", "kid", "friend", "view", "custom") if role_allows(r, p_, "GET", {}, {"settings", "live"} if r == "custom" else None)]
            assert got == ["family"] and not any(role_allows(r, p_, "POST", {}, {"settings"} if r == "custom" else None) for r in ("family", "kid", "friend", "view", "custom")), "639sb: roles " + p_
            assert appkey_denied(p_, "GET", None) and appkey_denied(p_, "POST", None) and p_ in LOCK_DENY_PATHS, "639sb: app key " + p_
        page = b"<!DOCTYPE html>\n<html><body>x</body></html>"
        for raw, want in ((page, True), (b"\xef\xbb\xbf <!-- a -->\n<html lang=de><body></body></html>", True), (b"", False), (b" \n", False), (b"hello", False),
                          (b"<p>x</p>", False), (b"<!doctype html><html><body>", False), (b"\xff\xfe<html></html>", False), (page + b" " * ANZEIGE_MAX, False)):
            assert (anzeige_view_check(raw) == "") is want, "639sb: view check %r" % raw[:30]
        assert ANZEIGE_CSP.startswith("sandbox allow-scripts; default-src 'none';") and "same-origin" not in ANZEIGE_CSP + ANZEIGE_RAHMEN_HTML, "639sb: the view is not sealed off"
        assert 'sandbox="allow-scripts"' in ANZEIGE_RAHMEN_HTML and "frame-src 'self';" in ANZEIGE_CSP_RAHMEN, "639sb: the frame of the view"
        assert ANZEIGE_FILE in TESTV_SKIP and ANZEIGE_FILE in FACTORY_DATA, "639sb: the view in the test version / after a factory reset"
        assert "z-index:29;" in ANZEIGE_JS and "/*ANZOWN*/" in ANZEIGE_JS, "639sb: the window must stay below the header and every alarm"
        try:
            from flask import Flask, g as _g
        except ImportError:
            Flask = None
        if Flask is not None:
            pg, lk = "<html><head></head><body><header><h1>MoveEye</h1></header></body></html>", CFG.get("lock_on")
            try:
                with Flask("anzeige").test_request_context("/more"):
                    CFG["lock_on"] = False
                    assert not anzeige_may(), "639sb: a page without a role (guests)"
                    for r_, want in (("admin", True), ("family", True), ("kid", False), ("friend", False), ("view", False), ("custom", False)):
                        _g.role = r_
                        h = _pf_anzeige(_pf_anzeige(pg, "more", ""), "more", "")
                        assert anzeige_may() is want and h.count('id="anz-css"') == int(want) and ex not in h, "639sb: role " + r_
                        assert anzeige_own() is (r_ == "admin"), "639sb: who may save the view, role " + r_
                    _g.role, CFG["lock_on"] = "admin", True
                    assert not anzeige_may(), "639sb: operator mode"
                    CFG["lock_on"], _g.appkey = False, "x"
                    assert not anzeige_may(), "639sb: app key"
            finally:
                CFG["lock_on"] = lk
        assert 'id = "anz-hint"' in WEB_PAGE, "639sb: textField (530) changed - the hint is missing"
        assert WEB_PAGE.count('id = "anz-view"') == 1, "639sb: textField (530) changed - «Paste view» is missing"
        assert HELP_PAGE.count('id="anzeige-help"') == 2 and all('id="anzeige-help"' in HELP_X[x] for x in ("fr", "it", "rm") if HELP_X.get(x)), "639sb: manual"
        assert HELP_PAGE.count('id="anzeige-fenster"') == 2, "639sb: manual (own view)"
    finally:
        CFG["anzeige_url"] = keep
    return "address checks, never in the page / package / app key, owner + family only, texts, manual"


SELFTEST_EXTRA.append(("3 taps on the logo = display page (639sb)", anzeige_selftest))
