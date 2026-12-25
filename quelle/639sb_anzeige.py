#@ MoveEye – Teil 639sb: «Anzeige» – 3× schnell auf das MoveEye-Logo tippen öffnet eine eigene Webseite des Besitzers (Adresse in den Einstellungen, leer ab Werk). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: web, programm, rechte
#@ Einstieg: _pf_anzeige() (in PAGE_FILTERS), ANZEIGE_JS, anzeige_url_ok() (auch für set_text, 030), anzeige_may(), _anzeige_routes() (ROUTE_HOOKS: GET /api/anzeige), App._build_header (Fenster), Einstellung anzeige_url
#@ Überschreibt: App._build_header (639s)
#@ Startet: –
#@ Tests: werkzeuge/anzeige_logo_test.py, anzeige_selftest
#@ Entscheide: 3× aufs Logo = Anzeige, im gleichen Tab (Besitzer 23.12.2026 23:26, Codewort); Besitzer und Familie ja, Kind / Freund / «Nur ansehen» / Gäste nein;
#@   die Adresse steht auch im Pi-Fenster «Einfach» (Besitzer 24.12.2026 18:03, Codewort)
# ----------------------------------------------------------------------------
#   * 3 Tipper innerhalb ANZEIGE_TAP_MS, danach ANZEIGE_WAIT_MS Ruhe: ein 4. Tipper bricht ab (7 = Murmeltier, 510). Ein einzelner Tipper wird
#     nie verzögert (die Tipper werden nur gezählt); langer Druck (639s) und Versionsnummer (584) bleiben.
#   * Gleicher Tab: die Zielseite darf sich nicht einbetten lassen, und Safari sperrt neue Tabs aus einem Zeitgeber. Zurück = MoveEye.
#   * Die Adresse ist privat: Art «secret» (geht nie mit /api/schema an die Seite, auch nicht an Benutzer), der Schlüssel enthält «url»
#     (Diagnose-Paket «***», Protokoll nur «geändert»), sie steht in keiner Seite – das Skript holt sie erst beim 3. Tippen über
#     GET /api/anzeige (nur Besitzer und Familie, nie App-Schlüssel, nie im Bedienermodus, nie auf der öffentlichen Demo beim Host, 639zzzzw).
#   * Öffentliche Seiten (/spiele, /info, /g/ …) haben keine Rolle (550 auth): dort gibt es weder Skript noch Adresse.
CFG.setdefault("anzeige_url", ""); DEFAULTS.setdefault("anzeige_url", "")
FACTORY_CFG.setdefault("anzeige_url", "")
TEXTS.append(("Device & help", "anzeige_url", "Address of the display page (3 quick taps on the logo)", "secret", None))
TEXT_SPECS["anzeige_url"] = ("secret", None)
USER_SETTINGS_DENY.add("anzeige_url"); APPKEY_DENY_KEYS.add("anzeige_url"); LOCK_DENY_KEYS.add("anzeige_url")
AUDIT_SECRET_KEYS.add("anzeige_url")
SIMPLE_KEYS.add("anzeige_url")                            # «Simple» shows it too (web and window; MENU_MAIN alone hides it in the window)
APPKEY_DENY_PATHS.add("/api/anzeige")

ANZEIGE_TAP_MS = 700                                      # the three taps
ANZEIGE_WAIT_MS = 500                                     # then quiet: no 4th tap
ANZEIGE_BAD = "only an address with http:// or https:// and without a name, password or key in it"
ANZEIGE_HINT = ("Tap the MoveEye logo 3 times quickly: this page opens in the same tab, «Back» leads to MoveEye again. While it is open, "
                "MoveEye does not show the alarm on this device – push messages keep coming. It needs the internet and you must be logged in there.")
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
}
hx_register(_HX_ANZEIGE)
_ANZEIGE_TX = ("No address for the display page yet.", "Enter the address", "The owner can enter it in the settings.",
               "This device reports no network. The display page needs the internet.", "MoveEye does not answer right now. Try again.", "Close")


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


def _ra_anzeige(role, path, method, d, perms=None):         # ROLE_HOOKS
    if path == "/api/anzeige" and role != "admin":
        return method in ("GET", "HEAD") and ROLE_OLD.get(role, role) == "family"
    return ROLE_NEXT


ROLE_HOOKS.append(_ra_anzeige)


def _anzeige_routes(app, reply, body):
    from flask import g

    @app.route("/api/anzeige")
    def api_anzeige():
        if not anzeige_may():
            return reply({"ok": False, "error": "not allowed"}, 403)
        u = str(CFG.get("anzeige_url") or "")
        r = reply({"ok": True, "url": u if anzeige_url_ok(u) else "", "own": getattr(g, "role", "") == "admin"})
        r.headers["Cache-Control"] = "no-store"
        return r


ROUTE_HOOKS.append(_anzeige_routes)

ANZEIGE_JS = r"""<style id="anz-css">header h1{touch-action:manipulation}
#anz-msg{position:fixed;left:50%;top:calc(64px + env(safe-area-inset-top,0px));transform:translateX(-50%);z-index:99990;box-sizing:border-box;width:min(420px,calc(100vw - 24px));display:flex;gap:10px;align-items:flex-start;
padding:12px 8px 12px 14px;border-radius:14px;background:var(--panel,#17202b);color:var(--txt,#e8eef5);border:1px solid var(--line,#2c3a4a);box-shadow:0 10px 30px rgba(0,0,0,.45);font-size:15px;line-height:1.4}
#anz-msg>div{flex:1;min-width:0;padding-top:9px}#anz-msg a{display:block;color:var(--acc,#ff9f43);font-weight:600;padding:12px 0 6px;text-decoration:none}
#anz-msg button{flex:none;width:44px;height:44px;border:0;border-radius:50%;background:transparent;color:inherit;font-size:24px;line-height:1;padding:0;cursor:pointer}</style>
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
  function go(p) {
    if (navigator.onLine === false) { msg(T("This device reports no network. The display page needs the internet.")); return; }
    p.then(j => {
      if (!j) msg(T("MoveEye does not answer right now. Try again."));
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
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", arm); else arm();
  setTimeout(arm, 1500);
})();
</script>"""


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
    tx = {L: {k: tr(k, L) for k in _ANZEIGE_TX} for L in ("de", "fr", "it", "rm")}
    return out[:i] + ANZEIGE_JS.replace("/*ANZTX*/{}", json.dumps(tx, ensure_ascii=False).replace("</", "<\\/"), 1) + out[i:]


PAGE_FILTERS.append(_pf_anzeige)

# the setting (530 textField): the hint is always visible under the field; what is typed can be read, a saved address never comes back
_ANZEIGE_A = 'wrap.append(inp, err);\n  if (x.kind === "secret")'
if _ANZEIGE_A in WEB_PAGE:
    WEB_PAGE = WEB_PAGE.replace(_ANZEIGE_A, 'wrap.append(inp, err);\n  if (x.key === "anzeige_url") { inp.type = "text"; inp.inputMode = "url"; inp.autocapitalize = "off"; inp.spellcheck = false; if (!x.set) inp.placeholder = "https://example.org/"; '
                                'const h = el("div", "mut", t(__ANZH__)); h.id = "anz-hint"; h.style.margin = "6px 0"; wrap.appendChild(h); }\n'
                                '  if (x.kind === "secret")', 1).replace("__ANZH__", json.dumps(ANZEIGE_HINT, ensure_ascii=False), 1)
    WEB_PAGE = WEB_PAGE.replace("</body>", "<script>Object.assign(I18N.de, " + json.dumps({ANZEIGE_HINT: _HX_ANZEIGE[ANZEIGE_HINT][0]}, ensure_ascii=False)
                                + ");</script></body>", 1)

# the manual: one paragraph in «Tipps & Tricks»
ANZEIGE_HELP_JS = r"""{
"de": "<p id=\"anzeige-help\"><b>🖥 Deine Anzeige mit 3× Tippen:</b> Trage unter Einstellungen → System → Gerät &amp; Hilfe die «Adresse der Anzeige» ein (eine eigene Webseite, nur der Besitzer kann das). Tippe danach 3× schnell aufs MoveEye-Logo oben links: Die Seite öffnet sich im gleichen Tab, «Zurück» im Browser führt wieder zu MoveEye. Das geht für den Besitzer und die Familie; Kinder, Freunde, «Nur ansehen» und Gäste sehen nichts davon. Im Pi-Fenster öffnet sich der Browser des Pi. <b>Wichtig:</b> Solange die Anzeige offen ist, zeigt MoveEye auf diesem Gerät den Alarm nicht, Push-Nachrichten kommen weiter. Die Seite braucht Internet, und du musst dort angemeldet sein.</p>",
"en": "<p id=\"anzeige-help\"><b>🖥 Your display page with 3 taps:</b> enter the “Address of the display page” under Settings → System → Device &amp; help (a web page of your own, only the owner can do this). Then tap the MoveEye logo at the top left 3 times quickly: the page opens in the same tab, “Back” in the browser leads to MoveEye again. This works for the owner and the family; children, friends, “view only” and guests see nothing of it. In the Pi window the browser of the Pi opens. <b>Important:</b> while the page is open, MoveEye does not show the alarm on this device, push messages keep coming. The page needs the internet and you must be logged in there.</p>",
"fr": "<p id=\"anzeige-help\"><b>🖥 Ton affichage en 3 touchers :</b> saisis l’«Adresse de l’affichage» sous Réglages → Système → Appareil et aide (une page web à toi, seul le propriétaire peut le faire). Touche ensuite 3 fois rapidement le logo MoveEye en haut à gauche : la page s’ouvre dans le même onglet, «Retour» dans le navigateur ramène à MoveEye. Cela vaut pour le propriétaire et la famille ; enfants, amis, «Regarder seulement» et invités n’en voient rien. Dans la fenêtre du Pi, le navigateur du Pi s’ouvre. <b>Important :</b> tant que la page est ouverte, MoveEye n’affiche pas l’alarme sur cet appareil, les messages push arrivent toujours. La page a besoin d’internet et tu dois y être connecté.</p>",
"it": "<p id=\"anzeige-help\"><b>🖥 La tua pagina con 3 tocchi:</b> inserisci l’«Indirizzo della pagina» in Impostazioni → Sistema → Dispositivo e aiuto (una tua pagina web, solo il proprietario può farlo). Poi tocca 3 volte velocemente il logo MoveEye in alto a sinistra: la pagina si apre nella stessa scheda, «Indietro» nel browser riporta a MoveEye. Vale per il proprietario e la famiglia; bambini, amici, «Solo guardare» e ospiti non ne vedono nulla. Nella finestra del Pi si apre il browser del Pi. <b>Importante:</b> finché la pagina è aperta, MoveEye non mostra l’allarme su questo dispositivo, i messaggi push continuano ad arrivare. La pagina ha bisogno di internet e devi avere effettuato l’accesso.</p>",
"rm": "<p id=\"anzeige-help\"><b>🖥 Tia pagina cun 3 smatgs:</b> Endatescha l’«Adressa da la pagina» sut Parameters → Sistem → Apparat ed agid (ina atgna pagina web, mo il possessur po far quai). Smatga lura 3 giadas svelt sin il logo da MoveEye sura a sanestra: la pagina s’avra en il medem tab, «Enavos» en il navigatur maina puspè tar MoveEye. Quai va per il possessur e la famiglia; uffants, amis, «Mo guardar» ed osps na vesan nagut da quai. En la fanestra dal Pi s’avra il navigatur dal Pi. <b>Impurtant:</b> Uschè ditg che la pagina è averta, na mussa MoveEye betg l’alarm sin quest apparat, ils messadis push arrivan vinavant. La pagina dovra internet e ti stos esser annunzià là.</p>"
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
                    _g.role, CFG["lock_on"] = "admin", True
                    assert not anzeige_may(), "639sb: operator mode"
                    CFG["lock_on"], _g.appkey = False, "x"
                    assert not anzeige_may(), "639sb: app key"
            finally:
                CFG["lock_on"] = lk
        assert 'id = "anz-hint"' in WEB_PAGE, "639sb: textField (530) changed - the hint is missing"
        assert HELP_PAGE.count('id="anzeige-help"') == 2 and all('id="anzeige-help"' in HELP_X[x] for x in ("fr", "it", "rm") if HELP_X.get(x)), "639sb: manual"
    finally:
        CFG["anzeige_url"] = keep
    return "address checks, never in the page / package / app key, owner + family only, texts, manual"


SELFTEST_EXTRA.append(("3 taps on the logo = display page (639sb)", anzeige_selftest))
