#@ MoveEye – Teil 639zzzzzzzzzzy: Karte «📨 Pi-Aufträge» auf der Entwickler-Seite (Besitzer 15.12.2026 20:33) – NUR Anzeige: wie viele Aufträge an den Pi-Claude warten / laufen (mit bisheriger Zeit und Kosten, letztem Schritt, Restzeit, geänderten Dateien – 19.12.2026) / auf mehr Zeit warten, die letzten 5 erledigten mit Kosten und «Einsendung geschickt», Link zur bestehenden Ansicht (Einstellungen › System & Updates › Entwickler-Kopie). Daten nur aus pi_auftraege.json und pa_live (Teil 639zzzzzzzt_pi_claude: Ausgabe von claude -p, git im Arbeitsordner), keine Abfrage ins Netz. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: pi-claude, web, fenster
#@ Einstieg: PAK_PY (zd_exec, Zusatz-ZIP): pa_karte(), pa_karte_text(), pa_tk() (Fenster), _639zzzzzzzzzzy_routes() (ROUTE_HOOKS: /api/piauftraege (GET, nur Administrator über PC_PATHS)),
#@    PA_KARTE_JS (devExtras in 530 ruft paKarte(), Fenster: Abschnitt «Developer» in 639c ruft pa_tk())
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/pi_auftraege_karte_test.py, pa_karte_selftest
#@ Entscheide: Auftrag des Besitzers 15.12.2026 20:33 (Codewort): nur Anzeige, nichts Neues steuern; wartend / läuft (Zeit, Kosten) /
#@    «wartet auf mehr Zeit»; letzte 5 erledigte mit Kosten und «Einsendung geschickt» (Zeit); Link zur Entwickler-Kopie; keine neuen
#@    Abfragen ins Netz; 5 Sprachen; Aussehen wie die Karten von 4.97.1. Auftrag 19.12.2026 (Codewort): bei laufenden Aufträgen
#@    zusätzlich letzter Schritt, Kosten bisher / Budget, Restzeit / Zeitlimit, Anzahl geänderter Dateien (pa_live, alle 20 s)
# ----------------------------------------------------------------------------
# Kosten während eines Laufs: Claude Code meldet die genauen Kosten erst am Ende (claude -p, total_cost_usd). Seit 19.12.2026 schätzt
# pa_live (Teil 639zzzzzzzt_pi_claude) sie unterwegs aus den Token-Zahlen jeder Antwort (stream-json) und der Preisliste der
# Cloud-Kosten («≈$1.20»), dazu frühere Läufe desselben Auftrags; ohne Zahlen (altes Claude Code, json) steht «Kosten am Schluss».
# ----------------------------------------------------------------------------
# Programmtext in der Zusatz-ZIP (PAK_PY, zd_exec, 4.99.0: Hauptdatei 150 KiB Luft): ohne ZIP fehlt nur die Karte
# ----------------------------------------------------------------------------
PAK_PY = r'''
PA_KARTE_PATH = "/api/piauftraege"
PC_PATHS = PC_PATHS + (PA_KARTE_PATH,)                          # only the administrator (role hook of 639zzzzzzzt_pi_claude)
PA_KARTE_WAIT = ("new", "waiting", "credit", "budget")            # waiting (to start, for a slot, for credit / budget)
PA_KARTE_TICK_MS = 20000                                          # 19.12.2026: live info of a running task every 20 s (the Pi is slow)


def pa_karte(now=None, L=None):
    """the numbers of the card: {"wait": n, "run": [...], "time": [...], "done": [last 5]} - only from pi_auftraege.json and, for a
    running task, the live info of 639zzzzzzzt_pi_claude (pa_live: last step, cost so far, rest time, changed files)"""
    now = time.time() if now is None else now
    try:
        tasks = pa_mem()["tasks"]
    except Exception:
        tasks = {}
    run, more, done, wait = [], [], [], 0
    for n, t in tasks.items():
        if not isinstance(t, dict):
            continue
        st = t.get("state") or "new"
        title = str(t.get("title") or n)[:80]
        cost = t.get("cost") if isinstance(t.get("cost"), (int, float)) else None
        if st in PA_KARTE_WAIT and not (st == "new" and pa_hidden(t, now)):
            wait += 1
        elif st in ("running", "sending"):
            t0 = float(t.get("t_run") or t.get("t_start") or 0)
            lv = pa_live(n, t, now) if st == "running" and callable(globals().get("pa_live")) else None    # 19.12.2026: step, cost, rest, files
            run.append({"name": n, "title": title, "min": int(max(0, now - t0) // 60) if t0 else None, "cost": lv["cost"] if lv else cost,
                        "sending": st == "sending", "live": pa_live_lines(lv, L) if lv else []})
        elif st == "time":
            more.append({"name": n, "title": title, "cost": cost})
        elif st == "done":
            done.append({"name": n, "title": title, "cost": cost, "t": int(t.get("t_end") or 0), "ref": str(t.get("ref") or "")[:120],
                         "link": str(t.get("link") or "") if str(t.get("link") or "").startswith("https://") else ""})
    done.sort(key=lambda x: -x["t"])
    return {"ok": True, "wait": wait, "run": run, "time": more, "done": done[:5], "now": int(now), "link": "/settings#sec:Developer%20copy"}


def _pa_k_cost(c, L):
    return "$%.2f" % c if c is not None else tr("cost at the end", L)


def pa_karte_text(L=None):
    """the card as lines for the window (Tk)"""
    k = pa_karte(L=L)
    out = ["📨 " + tr("Pi tasks", L),
           "%s: %d · %s: %d · %s: %d" % (tr("Waiting", L), k["wait"], tr("Running", L), len(k["run"]), tr("waits for more time", L), len(k["time"]))]
    for r in k["run"]:
        out.append("▶ %s – %s · %s" % (r["title"], ("%d min" % r["min"]) if r["min"] is not None else "?", _pa_k_cost(r["cost"], L)))
        out.extend("    " + x for x in r.get("live") or [])
    for r in k["time"]:
        out.append("⏳ %s – %s" % (r["title"], tr("waits for more time", L)))
    if k["done"]:
        out.append(tr("Last done", L) + ":")
        for r in k["done"]:
            out.append("✓ %s · %s · %s %s" % (r["title"], _pa_k_cost(r["cost"], L), tr("submission sent", L),
                                              datetime.fromtimestamp(r["t"]).strftime("%d.%m. %H:%M") if r["t"] else "?"))
    else:
        out.append(tr("Last done", L) + ": –")
    return "\n".join(out)


def pa_tk(sbody, open_page):
    """the card in the window (Tk, section «Developer» of 639c): the lines of pa_karte_text() + the link to the Developer copy"""
    lb = ttk.Label(sbody, text=pa_karte_text(), style="Mut.TLabel", wraplength=330, justify="left")
    lb.pack(anchor="w", pady=(10, 0))

    def tick():                                                   # 19.12.2026: while a task runs, the live info every 20 s (else every minute)
        try:
            if lb.winfo_exists():
                tx = pa_karte_text()
                lb.config(text=tx)
                lb.after(PA_KARTE_TICK_MS if "\n▶ " in tx else 3 * PA_KARTE_TICK_MS, tick)
        except Exception:
            pass
    lb.after(PA_KARTE_TICK_MS, tick)
    ttk.Button(sbody, text="🤖 " + tr("Start, decline, more time: Developer copy") + " ›",
               command=lambda: open_page("/settings#sec:Developer%20copy")).pack(fill="x", pady=(4, 0))


def _639zzzzzzzzzzy_routes(app, reply, body):                     # + 639zzzzzzzzzzy: the numbers of the card «📨 Pi tasks»
    from flask import g, request

    @app.route(PA_KARTE_PATH)
    def api_piauftraege():
        if getattr(g, "role", "admin") != "admin" or getattr(g, "appkey", None) or CFG.get("lock_on"):
            return reply({"ok": False, "error": "not allowed for your user"}, 403)
        return reply(pa_karte(L=norm_lang(request.args.get("lang") or CFG.get("lang"))))


ROUTE_HOOKS.append(_639zzzzzzzzzzy_routes)

_HX_PAK = {
    "Pi tasks": ("Pi-Aufträge", "Tâches du Pi", "Incarichi del Pi", "Incumbensas dal Pi"),
    "Waiting": ("Wartend", "En attente", "In attesa", "En spetga"),
    "Running": ("Läuft", "En cours", "In corso", "En lavur"),
    "waits for more time": ("wartet auf mehr Zeit", "attend plus de temps", "attende più tempo", "spetga dapli temp"),
    "cost at the end": ("Kosten am Schluss", "coût à la fin", "costo alla fine", "custs a la fin"),
    "Last done": ("Zuletzt erledigt", "Dernières terminées", "Ultimi completati", "Ultims terminads"),
    "submission sent": ("Einsendung geschickt", "envoi effectué", "invio fatto", "inoltraziun tramessa"),
    "is being sent": ("wird eingesandt", "envoi en cours", "invio in corso", "vegn tramess"),
    "Start, decline, more time: Developer copy": ("Starten, ablehnen, mehr Zeit: Entwickler-Kopie", "Démarrer, refuser, plus de temps : copie de développement",
        "Avviare, rifiutare, più tempo: copia per sviluppo", "Cumenzar, refusar, dapli temp: copia da svilup"),
    "Only shows - nothing is started here.": ("Nur Anzeige – hier wird nichts gestartet.", "Affichage seulement – rien n’est démarré ici.",
        "Solo visualizzazione – qui non si avvia nulla.", "Mo indicaziun – qua na vegn nagut cumenzà."),
}
hx_register(_HX_PAK)
_PAK_DE = {k: DE.get(k, v[0]) for k, v in _HX_PAK.items()}

# the card in the web (devExtras of 530 calls paKarte(box)); the German texts come with it (I18N.de)
PA_KARTE_JS = r"""
Object.assign(I18N.de, /*PAKDE*/{});
async function paKarte(box) {
  const c = el("div", "auxbox"); c.id = "pak"; c.style.marginTop = "10px";
  const h = el("b", "", "📨 " + t("Pi tasks")); h.style.cssText = "display:block;margin-bottom:4px";
  const st = el("div"), ls = el("div", "mut"), dn = el("div", "mut"); st.id = "pak-st"; dn.id = "pak-done";
  const a = el("a", "btn sec", "🤖 " + t("Start, decline, more time: Developer copy") + " ›"); a.href = "/settings#sec:Developer%20copy"; a.style.cssText = "display:block;margin-top:8px;text-align:left";
  c.append(h, el("div", "mut", t("Only shows - nothing is started here.")), st, ls, dn, a); box.appendChild(c);
  const cost = x => x == null ? t("cost at the end") : "$" + (+x).toFixed(2);
  const lg = (typeof LANG === "string" && LANG) || "de", loc = {de: "de-CH", fr: "fr-CH", it: "it-CH", rm: "de-CH"}[lg] || "en-GB";
  const when = s => new Date(s * 1000).toLocaleString(loc, {weekday: "short", day: "numeric", month: "numeric", hour: "2-digit", minute: "2-digit"});
  async function fill() {
    let k = null; try { const r = await fetch("/api/piauftraege?lang=" + encodeURIComponent(lg), {cache: "no-store"}); k = await r.json(); } catch (e) { k = null; }
    if (!k || !k.ok) { st.textContent = "–"; return null; }
    ls.textContent = ""; dn.textContent = "";
    st.textContent = t("Waiting") + ": " + k.wait + " · " + t("Running") + ": " + k.run.length + " · " + t("waits for more time") + ": " + k.time.length;
    st.style.cssText = "font-weight:600;margin:6px 0 2px";
    k.run.forEach(r => {
      ls.append(el("div", "", "▶ " + r.title + " – " + (r.sending ? t("is being sent") : (r.min == null ? "?" : r.min + " min")) + " · " + cost(r.cost)));
      if ((r.live || []).length) { const lv = el("div", "pak-live", r.live.join("\n")); lv.style.cssText = "white-space:pre-wrap;margin:0 0 4px 18px"; ls.append(lv); }   // 19.12.2026
    });
    k.time.forEach(r => ls.append(el("div", "", "⏳ " + r.title + " – " + t("waits for more time"))));
    dn.append(el("div", "", t("Last done") + ":"));
    if (!k.done.length) dn.append(el("div", "", "–"));
    k.done.forEach(r => { const d = el("div", "", "✓ " + r.title + " · " + cost(r.cost) + " · " + t("submission sent") + " " + (r.t ? when(r.t) : "?")); dn.append(d); });
    return k;
  }
  const k = await fill();
  if (!k || !k.run.length) return;
  const tm = setInterval(async () => {                              // while a task runs: the live info every 20 s (the Pi is slow)
    if (!c.isConnected) { clearInterval(tm); return; }
    if (document.hidden || c.offsetParent === null) return;
    const k2 = await fill(); if (k2 && !k2.run.length) clearInterval(tm);
  }, 20000);
}
"""
PA_KARTE_JS = PA_KARTE_JS.replace("/*PAKDE*/{}", json.dumps(_PAK_DE, ensure_ascii=False).replace("</", "<\\/"), 1)


def _pf_pak(out, active, page):                               # + 639zzzzzzzzzzy: the card script on the main page (devExtras of 530 calls it)
    if "function devExtras" in out and "async function paKarte" not in out and "</body>" in out:
        out = out.replace("</body>", "<script>" + PA_KARTE_JS + "</script>\n</body>", 1)
    return out


PAGE_FILTERS.append(_pf_pak)


def pa_karte_selftest():
    assert all(DE.get(k) and all(TRX[L].get(k) for L in ("fr", "it", "rm")) for k in _HX_PAK), "texts in 5 languages"
    assert PA_KARTE_PATH in PC_PATHS and not role_allows("view", PA_KARTE_PATH, "GET", {}) and not role_allows("family", PA_KARTE_PATH, "GET", {})
    keep = pa_mem
    try:
        n0 = 1797358200.0
        mem = {"tasks": {
            "a": {"state": "new", "title": "A"}, "b": {"state": "waiting"}, "c": {"state": "running", "title": "C", "t_run": n0 - 600},
            "d": {"state": "time", "title": "D", "cost": 1.5}, "e": {"state": "credit"},
            **{"x%d" % i: {"state": "done", "title": "X%d" % i, "cost": 0.5 + i, "t_end": n0 - 1000 * i, "ref": "einsendung/x%d" % i} for i in range(7)}}}
        globals()["pa_mem"] = lambda: mem
        k = pa_karte(n0)
        assert k["wait"] == 3 and [r["min"] for r in k["run"]] == [10] and k["run"][0]["cost"] is None and [r["title"] for r in k["time"]] == ["D"], k
        assert [r["title"] for r in k["done"]] == ["X0", "X1", "X2", "X3", "X4"] and k["done"][1]["cost"] == 1.5, k["done"]
        tx = pa_karte_text("de")
        assert "Pi-Aufträge" in tx and (tr("Waiting", "de") + ": 3") in tx and "Kosten am Schluss" in tx and "Einsendung geschickt" in tx, tx
        assert k["run"][0]["live"] and "Kosten bisher" in pa_karte(n0, "de")["run"][0]["live"][0], "live info of a running task (19.12.2026)"
    finally:
        globals()["pa_mem"] = keep
    assert "paKarte" in PA_KARTE_JS and "/*PAKDE*/" not in PA_KARTE_JS
    return "counts (waiting / running / more time), last 5 done, texts, administrator only"


SELFTEST_EXTRA.append(("Developer: card «📨 Pi tasks» (639zzzzzzzzzzy)", pa_karte_selftest))
'''
zd_exec(PAK_PY and "\n" * 16 + PAK_PY, "639zzzzzzzzzzy_pi_auftraege_karte.py")   # line 2 of PAK_PY = line 18 of this file
