#@ MoveEye – Teil 639zzzzzzzzzzr: «😴 Ruhemodus» eigenständig und einfach erreichbar (Besitzer 06.12.2026, Auftrag ruhemodus-einfach): wählbare Dauer (30 Min., 1 h, 3 h, bis ich es beende), im ☰-Menü unter «Allgemein» und beim Tippen auf die Status-Anzeige (CPU / °C / FPS), Web und Fenster. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: alle (keine sichere Zuordnung)
#@ Einstieg: _ra_639zzzzzzzzzzr_ruhemodus() (ROLE_HOOKS), _639zzzzzzzzzzr_routes() (ROUTE_HOOKS: /api/rest (POST)), _pf_rest() (PAGE_FILTERS),
#@    rest_tx(), rest_state(), rest_api()
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/rollen_gleich_test.py, werkzeuge/ruhemodus_test.py, werkzeuge/schliessen_alle_test.py, rest_selftest
#@ Entscheide: «😴 Ruhemodus» eigenständig mit wählbarer Dauer, Alarme bei Schutz an nie blockiert (Besitzer 06.12.2026, Auftrag ruhemodus-einfach)
# ----------------------------------------------------------------------------
# * Der Ruhemodus ist der bisherige Werkzeug-Modus (TOOLMODE, toolmode_set in 390): Kamera, Erkennung und Alarme ruhen, der Rechner wird
#   frei. Die Spielecke (320 / 550 «rest») und die Werkzeuge-Seite (460 «MoveEye pausieren») benutzen ihn unverändert weiter.
# * Neu in 390: Dauer «endless» (bis ihn jemand beendet), Merker «auto», rest_tick() (aus dem Zeitplan-Takt 030, jede Sekunde):
#   Schutz aus -> an beendet den Ruhemodus sofort; startet ein Pi-Auftrag bei Schutz aus, kommt er von selbst (Protokoll + Push
#   «Ruhemodus wegen Auftrag», höchstens 5 h) und endet von selbst, wenn kein Auftrag mehr läuft – nur, wenn ihn die Automatik
#   eingeschaltet hat. Alarme bei Schutz an werden so nie blockiert (Schutz an = kein Ruhemodus ausser von Hand mit Rückfrage).
# * Web: /api/rest (GET Zustand, POST {minutes: 30 | 60 | 180 | "endless" | 0}), nur Administrator. Ein unsichtbarer Knopf
#   #mwk-rest im Kopf (wie 💬 von 584) -> der gemeinsame Kopf (639t) zeigt ihn im ☰-Menü unter «Allgemein». Tippen auf #b-cpu /
#   #b-fps (Hauptseite) öffnet einen Hinweis mit dem Knopf. Fenster: ☰ «Allgemein» (639t) und Tippen auf FPS / CPU (570).
# ----------------------------------------------------------------------------
REST_CHOICES = (30, 60, 180, "endless")
REST_PATHS = ("/api/rest",)
APPKEY_DENY_PATHS.update(REST_PATHS)
LOCK_DENY_PATHS.update(REST_PATHS)

# key = English text: (Deutsch, Français, Italiano, Rumantsch)
_HX_RUHE = {
    "Rest mode": ("Ruhemodus", "Mode repos", "Modalità riposo", "Modus da paus"),
    "Watch again": ("Wieder überwachen", "Surveiller à nouveau", "Sorvegliare di nuovo", "Survegliar puspè"),
    "Watch again now": ("Jetzt wieder überwachen", "Surveiller à nouveau maintenant", "Sorvegliare di nuovo ora", "Survegliar puspè ussa"),
    "30 min": ("30 Min.", "30 min", "30 min", "30 min"),
    "1 h": ("1 h", "1 h", "1 h", "1 h"),
    "3 h": ("3 h", "3 h", "3 h", "3 h"),
    "until I end it": ("bis ich es beende", "jusqu’à ce que je l’arrête", "finché lo termino", "fin che jau al termin"),
    "until you end it": ("bis du ihn beendest", "jusqu’à ce que tu l’arrêtes", "finché lo termini", "fin che ti al terminas"),
    "Close": ("Schliessen", "Fermer", "Chiudi", "Serrar"),
    "How long should MoveEye rest?": ("Wie lange soll MoveEye ruhen?", "Combien de temps MoveEye doit-il se reposer ?",
                                      "Per quanto tempo deve riposare MoveEye?", "Quant ditg duai MoveEye ruassar?"),
    "rest-what": ("Kamera, Erkennung und Alarme ruhen – der Rechner wird frei (z. B. für einen Auftrag oder die Spiele). "
                  "Danach überwacht MoveEye von selbst wieder.",
                  "La caméra, la détection et les alarmes se reposent – l’ordinateur est libéré (p. ex. pour une tâche ou les jeux). "
                  "Ensuite MoveEye surveille de nouveau tout seul.",
                  "Telecamera, rilevamento e allarmi riposano – il computer si libera (p. es. per un incarico o i giochi). "
                  "Poi MoveEye sorveglia di nuovo da solo.",
                  "Camera, identificaziun ed alarms ruassan – il computer daventa liber (p. ex. per in incarg u ils gieus). "
                  "Suenter surveglia MoveEye puspè sez."),
    "rest-armed-q": ("Der Schutz ist an – im Ruhemodus gibt es keine Alarme. Trotzdem einschalten?",
                     "La protection est activée – en mode repos il n’y a pas d’alarmes. L’activer quand même ?",
                     "La protezione è attiva – in modalità riposo non ci sono allarmi. Attivarla comunque?",
                     "La protecziun è activa – en il modus da paus na dat i nagins alarms. Tuttina activar?"),
    "MoveEye is resting until {time}.": ("MoveEye ruht bis {time}.", "MoveEye se repose jusqu’à {time}.",
                                         "MoveEye riposa fino alle {time}.", "MoveEye ruassa fin las {time}."),
    "MoveEye is resting until you end it.": ("MoveEye ruht, bis du den Ruhemodus beendest.", "MoveEye se repose jusqu’à ce que tu arrêtes le mode repos.",
                                             "MoveEye riposa finché termini la modalità riposo.", "MoveEye ruassa fin che ti terminas il modus da paus."),
    "MoveEye is resting because of a task – it watches again when the task is done.":
        ("MoveEye ruht wegen eines Auftrags – es überwacht wieder, sobald der Auftrag fertig ist.",
         "MoveEye se repose à cause d’une tâche – il surveille à nouveau dès que la tâche est terminée.",
         "MoveEye riposa a causa di un incarico – sorveglia di nuovo appena l’incarico è finito.",
         "MoveEye ruassa pervia d’in incarg – el surveglia puspè uschespert che l’incarg è terminà."),
    "The computer is very busy.": ("Der Rechner ist stark ausgelastet.", "L’ordinateur est très chargé.", "Il computer è molto carico.",
                                   "Il computer è fitg chargià."),
    "Rest mode because of a task: camera and detection pause until the task is done.":
        ("Ruhemodus wegen Auftrag: Kamera und Erkennung ruhen, bis der Auftrag fertig ist.",
         "Mode repos à cause d’une tâche : la caméra et la détection se reposent jusqu’à la fin de la tâche.",
         "Modalità riposo a causa di un incarico: telecamera e rilevamento riposano finché l’incarico è finito.",
         "Modus da paus pervia d’in incarg: camera ed identificaziun ruassan fin che l’incarg è terminà."),
    "Only for the administrator": ("Nur für den Administrator", "Seulement pour l’administrateur", "Solo per l’amministratore",
                                   "Mo per l’administratur"),
}
hx_register(_HX_RUHE)


def rest_tx():
    """the texts of the web script in de / fr / it / rm (English = the key)"""
    out = {"de": {k: DE.get(k, k) for k in _HX_RUHE}}
    for L in ("fr", "it", "rm"):
        out[L] = {k: TRX[L].get(k) or (DE.get(k, k) if L == "rm" else k) for k in _HX_RUHE}
    out["en"] = {"rest-what": "Camera, detection and alarms rest – the computer gets free (e.g. for a task or the games). "
                              "Afterwards MoveEye watches again by itself.",
                 "rest-armed-q": "The protection is on – in rest mode there are no alarms. Switch it on anyway?"}
    return out


def rest_state():
    st = toolmode_state()
    st.update(ok=True, choices=list(REST_CHOICES))
    return st


def rest_api(d, source="web"):
    """POST /api/rest: {minutes: 30 | 60 | 180 | "endless" | 0} -> (ok, error)"""
    m = (d or {}).get("minutes")
    if m != "endless":
        try:
            m = int(m)
        except (TypeError, ValueError):
            return False, "not a number"
        if m != 0 and m not in REST_CHOICES and not 5 <= m <= 720:
            return False, "not a number"
    return toolmode_set(m, source)


# ROLE_HOOKS (P8e): früher Hülle um role_allows - ROLE_NEXT = nicht meine Adresse, der nächste Eintrag / Teil 040 entscheidet
def _ra_639zzzzzzzzzzr_ruhemodus(role, path, method, d, perms=None):           # + 639zzzzzzzzzzr: the rest mode only for the administrator
    if role != "admin" and path in REST_PATHS:
        return False
    return ROLE_NEXT


ROLE_HOOKS.append(_ra_639zzzzzzzzzzr_ruhemodus)


def _639zzzzzzzzzzr_routes(app, reply, body):                  # + 639zzzzzzzzzzr: /api/rest (GET state, POST {minutes})
    from flask import request, g

    @app.route("/api/rest", methods=["GET", "POST"])
    def api_rest():
        d = body() if request.method == "POST" else {}
        L = norm_lang(request.args.get("lang") or d.get("lang") or CFG.get("lang"))
        if getattr(g, "role", "admin") != "admin" or getattr(g, "appkey", None) or CFG.get("lock_on"):
            return reply({"ok": False, "error": tr("Only for the administrator", L)}, 403)
        if request.method == "POST":
            ok, err = rest_api(d, "web " + (request.remote_addr or "?"))
            st = rest_state()
            st.update(ok=ok, error=tr_err(err, L) if err else None)
            return reply(st, 200 if ok else 400)
        return reply(rest_state())


ROUTE_HOOKS.append(_639zzzzzzzzzzr_routes)                # Phase 2 (P8a): the web routes of this part, in part order (550)


RUHE_JS = r"""<script id="mwr-js">
/* 639zzzzzzzzzzr: 😴 Ruhemodus - a hidden button #mwk-rest in the header (639t shows it in ☰ «Allgemein»), tap on #b-cpu / #b-fps */
(function () {
  if (window.MWRest) return;
  const TX = window.MWR_TX || {};
  const L = () => { try { return (typeof LANG !== "undefined" && LANG) || localStorage.getItem("mw-lang") || "de"; } catch (e) { return "de"; } };
  const tr = k => ((TX[L()] || {})[k]) || ((TX.en || {})[k]) || k;
  const E = (tag, cls, txt) => { const x = document.createElement(tag); if (cls) x.className = cls; if (txt != null) x.textContent = txt; return x; };
  let S = null, busy = false;
  const hhmm = u => new Date(u * 1000).toLocaleTimeString(undefined, {hour: "2-digit", minute: "2-digit"});
  function stateText() {
    if (!S || !S.on) return "";
    if (S.auto) return tr("MoveEye is resting because of a task – it watches again when the task is done.");
    return S.endless ? tr("MoveEye is resting until you end it.") : tr("MoveEye is resting until {time}.").replace("{time}", hhmm(S.until));
  }
  function button() {
    let b = document.getElementById("mwk-rest");
    if (!S || !S.ok) { if (b) b.remove(); return null; }
    if (!b) { const h = document.querySelector("header .hdr-ctl"); if (!h) return null;
      b = E("button", "sec ic"); b.type = "button"; b.id = "mwk-rest"; b.onclick = e => { if (e) e.stopPropagation(); act(); }; h.appendChild(b); }
    const lab = S.on ? tr("Watch again") : tr("Rest mode");
    b.textContent = S.on ? "👁" : "😴"; b.title = lab; b.dataset.mwkLabel = lab; b.setAttribute("aria-label", lab);
    return b;
  }
  function badges() {
    ["b-cpu", "b-fps"].forEach(id => { const x = document.getElementById(id); if (!x || x.dataset.mwr) return;
      x.dataset.mwr = "1"; x.addEventListener("click", e => { if (!S || !S.ok) return; e.stopPropagation(); hint(); }); });
    ["b-cpu", "b-fps"].forEach(id => { const x = document.getElementById(id); if (x) x.style.cursor = S && S.ok ? "pointer" : ""; });
  }
  async function load() {
    try { const r = await fetch("/api/rest?lang=" + encodeURIComponent(L()), {credentials: "same-origin", cache: "no-store"});
      S = r.ok ? await r.json() : null; } catch (e) { S = null; }
    button(); badges(); return S;
  }
  async function send(minutes) {
    if (busy) return; busy = true;
    try { const r = await fetch("/api/rest", {method: "POST", credentials: "same-origin", headers: {"Content-Type": "application/json"},
        body: JSON.stringify({minutes: minutes, lang: L()})});
      const j = await r.json(); if (j && j.ok !== undefined) S = j;
      if (!r.ok && typeof toast === "function") toast((j && j.error) || "?");
    } catch (e) {} finally { busy = false; }
    button(); badges(); close();
    if (typeof refresh === "function") try { refresh(); } catch (e) {}
  }
  let box = null;
  function close() { if (box) { box.remove(); box = null; } }
  function dialog(title) {
    close(); box = E("div", "mwr-bg"); box.id = "mwr-dlg";
    box.onclick = e => { if (e.target === box) close(); };
    const p = E("div", "mwr-box"), hd = E("div", "mwr-h"), x = E("button", "sec mwr-x", "×");
    x.type = "button"; x.title = tr("Close"); x.setAttribute("aria-label", tr("Close")); x.onclick = close;
    hd.append(E("b", "", title), x); p.appendChild(hd); box.appendChild(p); document.body.appendChild(box); return p;
  }
  function choose(info) {                     // the durations (with «Schutz an» the question first, like the game corner)
    const p = dialog("😴 " + tr("Rest mode"));
    if (info) p.appendChild(info);
    p.appendChild(E("p", "mut", tr("rest-what")));
    p.appendChild(E("p", "", tr("How long should MoveEye rest?")));
    const g = E("div", "mwr-g");
    [[30, "30 min"], [60, "1 h"], [180, "3 h"], ["endless", "until I end it"]].forEach(([m, k]) => {
      const b = E("button", "", tr(k)); b.type = "button"; b.dataset.min = String(m);
      b.onclick = () => { if (S && S.armed && !confirm(tr("rest-armed-q"))) return; send(m); }; g.appendChild(b); });
    p.appendChild(g);
  }
  function backBox(info) {
    const p = dialog("👁 " + tr("Watch again"));
    if (info) p.appendChild(info);
    p.appendChild(E("p", "", stateText()));
    const b = E("button", "", "👁 " + tr("Watch again now")); b.type = "button"; b.dataset.min = "0"; b.onclick = () => send(0); p.appendChild(b);
  }
  function act() { if (!S || !S.ok) return; if (S.on) backBox(); else choose(); }
  async function hint() {                     // tap on the status: CPU / °C, a hint when it is high, the button
    await load(); if (!S || !S.ok) return;
    const hot = (S.cpu != null && S.cpu >= 85) || (S.temp != null && S.temp >= 80);
    const info = E("div", "mwr-info" + (hot ? " hot" : ""));
    info.appendChild(E("b", "", S.cpu != null ? "CPU " + Math.round(S.cpu) + " %" + (S.temp != null ? " · " + Math.round(S.temp) + " °C" : "") : "CPU –"));
    if (hot) info.appendChild(E("div", "", tr("The computer is very busy.")));
    if (S.on) backBox(info); else choose(info);
  }
  ["mwk-menu-btn", "btn-view"].forEach(id => { const m = document.getElementById(id); if (m) m.addEventListener("click", () => { load(); }, true); });
  const st = E("style"); st.textContent = ".mwr-bg{position:fixed;inset:0;z-index:95;background:rgba(0,0,0,.45);display:flex;align-items:center;justify-content:center;padding:12px}"
    + ".mwr-box{background:var(--panel,#fff);color:var(--txt,inherit);border:1px solid var(--line,#ccc);border-radius:14px;padding:12px 16px 16px;width:min(380px,100%);box-sizing:border-box;max-height:90dvh;overflow:auto}"
    + ".mwr-h{display:flex;align-items:center;gap:8px}.mwr-h b{flex:1;font-size:16px}.mwr-x{width:40px;height:40px;padding:0!important;font-size:20px}"
    + ".mwr-g{display:grid;grid-template-columns:1fr 1fr;gap:8px}.mwr-g button,.mwr-box>button{min-height:44px;width:100%}"
    + ".mwr-info{margin:8px 0;padding:8px 10px;border-radius:10px;border:1px solid var(--line,#ccc)}.mwr-info.hot{border-color:#ff3b3b}";
  document.head.appendChild(st);
  window.MWRest = {load: load, act: act, hint: hint, send: send, state: () => S};
  load(); setInterval(() => { if (!document.hidden) load(); }, 60000);
})();
</script>"""

def rest_page_ok():
    """the script only for the administrator (others would only get a 403 / 401 from /api/rest - a red line in the console)"""
    try:
        from flask import g, has_request_context
        if not has_request_context():
            return False
        return getattr(g, "role", "admin") == "admin" and not getattr(g, "appkey", None) and not CFG.get("lock_on")
    except Exception:
        return False


# PAGE_FILTERS (P8b): früher Hülle um render_page
def _pf_rest(out, active, page):
    """+ 639zzzzzzzzzzr: every page with the one header gets the 😴 button for ☰ «Allgemein» - only for the administrator"""
    if 'class="hdr-ctl' not in out or 'id="mwr-js"' in out or not rest_page_ok():
        return out
    tag = ("<script>window.MWR_TX=" + json.dumps(rest_tx(), ensure_ascii=False).replace("</", "<\\/") + ";</script>" + RUHE_JS)
    i = out.rfind("</body>")
    return out[:i] + tag + out[i:] if i >= 0 else out + tag


PAGE_FILTERS.append(_pf_rest)


# ---- Pi window (Tkinter): ☰ «Allgemein» (639t) and a tap on FPS / CPU (570) ------------------------------------------------------
def _rest_tk_text():
    st = toolmode_state()
    if not st["on"]:
        return ""
    if st["auto"]:
        return tr("MoveEye is resting because of a task – it watches again when the task is done.")
    if st["endless"]:
        return tr("MoveEye is resting until you end it.")
    return trf("MoveEye is resting until {time}.", time=datetime.fromtimestamp(st["until"]).strftime("%H:%M"))


def _rest_tk_set(self, minutes, win=None):
    if minutes and CFG.get("armed") and not messagebox.askyesno("MoveEye", tr("rest-armed-q"), parent=win or self.root):
        return
    ok, err = rest_api({"minutes": minutes}, "window")
    try:
        if win is not None:
            win.destroy()
    except Exception:
        pass
    try:
        self._status(("😴 " + tr("Rest mode") if minutes else "👁 " + tr("Watch again")) if ok else tr(err or "?"))
    except Exception:
        pass


def _rest_tk_dialog(self, hint=False):
    """the small window: (CPU line) · what the rest mode does · 30 min / 1 h / 3 h / until I end it - or «Watch again now»"""
    if CFG.get("lock_on"):
        try:
            self._status(tr("Only for the administrator"))
        except Exception:
            pass
        return None
    st = toolmode_state()
    w = tk.Toplevel(self.root); w.configure(bg=C["panel"]); w.transient(self.root)
    w.title("👁 " + tr("Watch again") if st["on"] else "😴 " + tr("Rest mode"))
    hd = tk.Frame(w, bg=C["panel"]); hd.pack(fill="x", padx=12, pady=(10, 4))
    tk.Label(hd, text=w.title(), bg=C["panel"], fg=C["txt"], font=("DejaVu Sans", 12, "bold")).pack(side="left")
    ttk.Button(hd, text="×", style="Sec.TButton", width=3, command=w.destroy).pack(side="right")
    if hint:
        cpu, temp = st.get("cpu"), st.get("temp")
        hot = (cpu is not None and cpu >= 85) or (temp is not None and temp >= 80)
        line = ("CPU %.0f %%" % cpu if cpu is not None else "CPU –") + (" · %.0f °C" % temp if temp is not None else "")
        tk.Label(w, text=line + ("\n" + tr("The computer is very busy.") if hot else ""), bg=C["panel"], fg=C["red"] if hot else C["txt"],
                 font=("DejaVu Sans", 10, "bold"), justify="left").pack(anchor="w", padx=12)
    if st["on"]:
        tk.Label(w, text=_rest_tk_text(), bg=C["panel"], fg=C["txt"], wraplength=340, justify="left").pack(anchor="w", padx=12, pady=6)
        ttk.Button(w, text="👁 " + tr("Watch again now"), command=lambda: _rest_tk_set(self, 0, w)).pack(fill="x", padx=12, pady=(0, 12))
    else:
        tk.Label(w, text=tr("rest-what"), bg=C["panel"], fg=C["mut"], wraplength=340, justify="left").pack(anchor="w", padx=12, pady=6)
        tk.Label(w, text=tr("How long should MoveEye rest?"), bg=C["panel"], fg=C["txt"]).pack(anchor="w", padx=12)
        g = tk.Frame(w, bg=C["panel"]); g.pack(fill="x", padx=12, pady=(6, 12))
        for i, (m, k) in enumerate(((30, "30 min"), (60, "1 h"), (180, "3 h"), ("endless", "until I end it"))):
            ttk.Button(g, text=tr(k), command=lambda m=m: _rest_tk_set(self, m, w)).grid(row=i // 2, column=i % 2, sticky="ew", padx=3, pady=3)
            g.columnconfigure(i % 2, weight=1)
    w.bind("<Escape>", lambda e: w.destroy())
    return w


def _rest_row(self):
    """the row of ☰ «Allgemein» in the window: (symbol, text, action)"""
    on = toolmode_on()
    return ("👁" if on else "😴", tr("Watch again") if on else tr("Rest mode"), lambda: _rest_tk_dialog(self))


App._rest_row = _rest_row
App._rest_hint = lambda self: _rest_tk_dialog(self, hint=True)
App._rest_dialog = _rest_tk_dialog


# ---- Anleitung: Abschnitt «System & Netz» -------------------------------------------------------------------------------------
HELP_RUHE = {
    "de": '<p id="rest-help"><b>😴 Ruhemodus:</b> Kamera, Erkennung und Alarme ruhen, der Rechner wird frei (z. B. für einen Auftrag des '
          'Pi-Claude oder die Spiele). Einschalten im ☰-Menü unter «Allgemein» oder durch Antippen der Status-Anzeige (CPU / °C / FPS) – '
          'dort steht auch, ob der Rechner stark ausgelastet ist. Dauer: 30 Min., 1 h, 3 h oder «bis ich es beende»; danach überwacht '
          'MoveEye von selbst wieder, «👁 Wieder überwachen» beendet ihn sofort. Nur der Administrator, im Fenster gleich. Ist der Schutz an, '
          'fragt MoveEye zuerst (im Ruhemodus gibt es keine Alarme). <b>Schutz einschalten beendet den Ruhemodus sofort.</b> '
          '<b>Automatisch:</b> Startet ein Pi-Auftrag, während der Schutz aus ist, ruht MoveEye von selbst (Protokoll und Push «Ruhemodus '
          'wegen Auftrag», höchstens 5 h) und überwacht wieder, sobald kein Auftrag mehr läuft – ein von Hand gewählter Ruhemodus bleibt. '
          'Die Spielecke und «MoveEye pausieren» unter Werkzeuge benutzen denselben Ruhemodus.</p>',
    "en": '<p id="rest-help"><b>😴 Rest mode:</b> camera, detection and alarms rest, the computer gets free (e.g. for a task of the Pi Claude '
          'or the games). Switch it on in the ☰ menu under «General» or by tapping the status (CPU / °C / FPS) – it also says there whether '
          'the computer is very busy. Duration: 30 min, 1 h, 3 h or «until I end it»; afterwards MoveEye watches again by itself, «👁 Watch '
          'again» ends it at once. Administrator only, the same in the window. With the protection on MoveEye asks first (in rest mode '
          'there are no alarms). <b>Switching the protection on ends the rest mode at once.</b> <b>Automatic:</b> when a Pi task starts '
          'while the protection is off, MoveEye rests by itself (log and push «Rest mode because of a task», at most 5 h) and watches '
          'again as soon as no task runs any more – a rest mode chosen by hand stays. The game corner and «Pause MoveEye» under Tools use '
          'the same rest mode.</p>',
    "fr": '<p id="rest-help"><b>😴 Mode repos :</b> la caméra, la détection et les alarmes se reposent, l’ordinateur est libéré (p. ex. pour '
          'une tâche du Pi-Claude ou les jeux). À activer dans le menu ☰ sous « Général » ou en touchant l’affichage d’état (CPU / °C / FPS) – '
          'on y voit aussi si l’ordinateur est très chargé. Durée : 30 min, 1 h, 3 h ou « jusqu’à ce que je l’arrête » ; ensuite MoveEye '
          'surveille de nouveau tout seul, « 👁 Surveiller à nouveau » l’arrête tout de suite. Administrateur seulement, pareil dans la '
          'fenêtre. Si la protection est activée, MoveEye demande d’abord (en mode repos il n’y a pas d’alarmes). <b>Activer la protection '
          'arrête aussitôt le mode repos.</b> <b>Automatique :</b> si une tâche du Pi démarre alors que la protection est désactivée, MoveEye '
          'se repose tout seul (journal et push « Mode repos à cause d’une tâche », au plus 5 h) et surveille de nouveau dès qu’aucune tâche '
          'ne tourne plus – un mode repos choisi à la main reste. Le coin jeux et « Mettre MoveEye en pause » sous Outils utilisent le même '
          'mode repos.</p>',
    "it": '<p id="rest-help"><b>😴 Modalità riposo:</b> telecamera, rilevamento e allarmi riposano, il computer si libera (p. es. per un '
          'incarico del Pi-Claude o i giochi). Si attiva nel menu ☰ sotto «Generale» o toccando l’indicazione di stato (CPU / °C / FPS) – lì '
          'si vede anche se il computer è molto carico. Durata: 30 min, 1 h, 3 h o «finché lo termino»; poi MoveEye sorveglia di nuovo da '
          'solo, «👁 Sorvegliare di nuovo» la termina subito. Solo l’amministratore, uguale nella finestra. Se la protezione è attiva, '
          'MoveEye chiede prima (in modalità riposo non ci sono allarmi). <b>Attivare la protezione termina subito la modalità riposo.</b> '
          '<b>Automatica:</b> se un incarico del Pi parte mentre la protezione è spenta, MoveEye riposa da solo (protocollo e push «Modalità '
          'riposo a causa di un incarico», al massimo 5 h) e sorveglia di nuovo appena non gira più nessun incarico – una modalità riposo '
          'scelta a mano resta. L’angolo giochi e «Mettere in pausa MoveEye» sotto Strumenti usano la stessa modalità riposo.</p>',
    "rm": '<p id="rest-help"><b>😴 Modus da paus:</b> camera, identificaziun ed alarms ruassan, il computer daventa liber (p. ex. per in incarg '
          'dal Pi-Claude u ils gieus). Activar en il menu ☰ sut «General» u cun tutgar la indicaziun da stadi (CPU / °C / FPS) – là stat er, '
          'sch’il computer è fitg chargià. Durada: 30 min, 1 h, 3 h u «fin che jau al termin»; suenter surveglia MoveEye puspè sez, '
          '«👁 Survegliar puspè» al termina immediatamain. Mo l’administratur, en la fanestra il medem. Sche la protecziun è activa, '
          'dumonda MoveEye l’emprim (en il modus da paus na dat i nagins alarms). <b>Activar la protecziun termina immediatamain il modus '
          'da paus.</b> <b>Automatic:</b> sch’in incarg dal Pi cumenza durant che la protecziun è deactivada, ruassa MoveEye sez (protocol '
          'e push «Modus da paus pervia d’in incarg», maximalmain 5 h) e surveglia puspè uschespert che nagin incarg na lavura pli – in '
          'modus da paus tschernì a maun resta. Il chantun da gieus e «Pausar MoveEye» sut Utensils duvran il medem modus da paus.</p>',
}


def _help_rest(doc, lang):
    i = doc.find('<section id="system"')
    if i < 0 or 'id="rest-help"' in doc:
        return doc
    j = doc.find("</section>", i)
    return doc[:j] + HELP_RUHE[lang] + doc[j:] if j >= 0 else doc


_hp_en_rest = HELP_PAGE.find('<div lang="en">')
if _hp_en_rest > 0:
    HELP_PAGE = _help_rest(HELP_PAGE[:_hp_en_rest], "de") + _help_rest(HELP_PAGE[_hp_en_rest:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_rest(HELP_X[_L], _L)


def rest_selftest():
    """an / aus, Dauer (30 Min. / endlos / ungültig), Automatik mit Pi-Auftrag (an, aus nur wenn von ihr), Schutz an beendet, Texte"""
    keep_tm, keep_rt, keep_arm = dict(TOOLMODE), {k: v for k, v in REST_RT.items() if k != "lock"}, CFG.get("armed")
    g_ = globals(); had_pc = "PC" in g_; keep_pc = g_.get("PC")
    try:
        CFG["armed"] = False; TOOLMODE.update(until=0.0, auto=False, endless=False); REST_RT.update(batch=False, armed=None)
        g_["PC"] = {"runs": {}}
        rest_tick()
        assert not toolmode_on(), "nothing runs: no rest mode"
        ok, _e = rest_api({"minutes": 30}); st = toolmode_state()
        assert ok and st["on"] and not st["endless"] and 1790 <= st["until"] - time.time() <= 1800, "30 min"
        ok, _e = rest_api({"minutes": 0}); assert ok and not toolmode_on(), "off"
        ok, _e = rest_api({"minutes": "endless"}); st = toolmode_state()
        assert ok and st["on"] and st["endless"] and st["until"] - time.time() > 29 * 86400, "until I end it"
        rest_api({"minutes": 0})
        assert rest_api({"minutes": "x"})[0] is False and rest_api({"minutes": 9999})[0] is False, "bad duration"
        # automatic: a task starts with the protection off -> on; done -> off
        g_["PC"]["runs"]["t1"] = {}; rest_tick(); st = toolmode_state()
        assert st["on"] and st["auto"] and st["by"] == "task", "automatic on with a task"
        rest_tick(); assert toolmode_on(), "stays on while the task runs"
        g_["PC"]["runs"].clear(); rest_tick(); assert not toolmode_on(), "automatic off when no task runs"
        # by hand before the task: stays when the task is done
        rest_api({"minutes": 60}); g_["PC"]["runs"]["t2"] = {}; rest_tick()
        assert toolmode_state()["auto"] is False, "by hand stays by hand"
        g_["PC"]["runs"].clear(); rest_tick(); assert toolmode_on(), "a rest mode by hand is not ended by the automatic"
        rest_api({"minutes": 0})
        # protection on: no automatic rest; switching on ends the rest mode
        g_["PC"]["runs"]["t3"] = {}; CFG["armed"] = True; REST_RT["armed"] = True; rest_tick()
        assert not toolmode_on(), "protection on: the task does not start the rest mode"
        g_["PC"]["runs"].clear(); rest_tick(); CFG["armed"] = False; rest_tick()
        g_["PC"]["runs"]["t4"] = {}; rest_tick(); assert toolmode_state()["auto"], "automatic on again"
        CFG["armed"] = True; rest_tick(); assert not toolmode_on(), "protection on ends the rest mode at once"
        CFG["armed"] = False; rest_tick(); g_["PC"]["runs"].clear(); rest_tick()
        rest_api({"minutes": 180}); CFG["armed"] = True; rest_tick(); assert not toolmode_on(), "protection on ends a rest mode by hand too"
        assert all(TRX[L_].get("Rest mode") for L_ in ("fr", "it", "rm")) and DE.get("Rest mode") == "Ruhemodus"
        assert HELP_PAGE.count('id="rest-help"') == 2 and all('id="rest-help"' in HELP_X.get(L_, 'id="rest-help"') for L_ in ("fr", "it", "rm"))
        assert "mwk-rest" in KOPF_JS
        return "ok"
    finally:
        TOOLMODE.clear(); TOOLMODE.update(keep_tm); REST_RT.update(keep_rt); CFG["armed"] = keep_arm
        if had_pc:
            g_["PC"] = keep_pc
        else:
            g_.pop("PC", None)


SELFTEST_EXTRA.append(("Rest mode: duration, automatic with a Pi task, protection on ends it (639zzzzzzzzzzr)", rest_selftest))
