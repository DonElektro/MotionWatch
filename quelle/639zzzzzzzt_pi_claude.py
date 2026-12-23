#@ MoveEye – Teil 639zzzzzzzt_pi_claude: «Claude Code einrichten» (Anthropic-Schlüssel aus MoveEye nach Rückfrage in ~/.config/claude-api/key, Kurzbefehl claude-api) und «Aufträge an den Pi-Claude» (auftraege/ auf GitHub, ▶ Starten nur nach Klick, claude -p in der Entwickler-Kopie mit Budget, Ergebnis als Einsendung), in Einstellungen › System & Updates › Entwickler-Kopie (Web + Fenster, nur Administrator). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: blinki, pi-claude, programm
#@ Einstieg: _ra_639zzzzzzzt_pi_claude() (ROLE_HOOKS), _639zzzzzzzt_pi_claude_routes() (ROUTE_HOOKS: /api/piclaude (POST)), pc_paths(),
#@    pc_home_dirs(), pc_login_claude()
#@ Überschreibt: App._build_section (639zzzzzzzt_entwickler_kopie), update_wait_reason (390)
#@ Startet: –
#@ Tests: werkzeuge/claude_ordner_test.py, werkzeuge/dateimanager_test.py, werkzeuge/entwickler_kopie_test.py, werkzeuge/pi_claude_install_test.py,
#@    werkzeuge/pi_claude_test.py, werkzeuge/rollen_gleich_test.py, dk_selftest, dm_selftest, pi_claude_selftest
#@ Entscheide: Claude Code direkt auf dem Pi und Aufträge an den Pi-Claude (Besitzer 05.12.2026); Playwright und Git-Name auf dem Pi (09.12.2026);
#@    Live-Infos laufender Aufträge (letzter Schritt, Kosten bisher / Budget, Restzeit / Zeitlimit, geänderte Dateien, pa_live; Push auch
#@    wenn ein Auftrag gar nicht starten konnte) – Auftrag «2026-12-19_pi-auftraege-mehr-infos» (Codewort 19.12.2026)
# ----------------------------------------------------------------------------
# Auftrag des Besitzers (05.12.2026, 4.45.0 «Weg A = Claude Code direkt auf dem Pi, Art 2» + Zusatz «Aufträge an den Pi-Claude»):
#  Einrichten   Knopf «🤖 Claude Code einrichten» (nur Administrator, nur Pi / Linux, nicht auf dem Webspace): zeigt, ob `claude`
#               installiert ist (sonst der offizielle Weg als Hinweis: curl -fsSL https://claude.ai/install.sh | bash), übernimmt NACH Rückfrage den hinterlegten Anthropic-Schlüssel (blinki_cloud_key, nur wenn Blinki-Cloud
#               «Anthropic Messages» bzw. api.anthropic.com ist) nach ~/.config/claude-api/key (Ordner 0700, Datei 0600) und legt
#               ~/.local/bin/claude-api an: setzt ANTHROPIC_API_KEY nur für diesen Aufruf und gibt in einem Repository mit CLAUDE_PI.md
#               diese Regeln mit (--append-system-prompt). Das normale `claude` bleibt beim Abo. ~/.bashrc wird nur ergänzt, wenn
#               ~/.local/bin weder im PATH noch in ~/.profile / ~/.bashrc steht (ein markierter Block, nie doppelt). Ein fremdes
#               ~/.local/bin/claude-api wird nie überschrieben. Der Schlüssel steht nie im Protokoll, in einer Antwort oder einer Seite.
#  Aufträge     auftraege/<name>/auftrag.md auf GitHub main (Vorlage auftraege/_vorlage/auftrag.md). MoveEye schaut höchstens alle
#               15 Min. nach (GitHub-API, Contents; nur mit Entwickler-Kopie, nicht ohne Netz), zeigt neue Aufträge (Karte + Balken oben
#               + Push) mit «▶ Starten» / «Ablehnen». Gestartet wird NUR nach dem Klick des Administrators; gearbeitet nur, wenn der
#               Schutz aus ist und kein Alarm läuft (sonst wartet der Auftrag, höchstens 24 h).
#  Ablauf       Kopie auffrischen (muss sauber auf main sein) -> `claude -p` (headless, --bare: nur ANTHROPIC_API_KEY aus der Datei von
#               «einrichten», keine Hooks des Repositorys) im Ordner der Kopie, Regeln = CLAUDE_PI.md (--append-system-prompt), Prompt =
#               Auftrag + Verweis auf CLAUDE_PI.md und LANDKARTE.md; Budget aus dem Auftrag (Standard $1, höchstens $10, dazu der Rest
#               des Monatsbudgets der Cloud-Kosten) über --max-budget-usd (mit Reserve, die Doku sagt: kann überschritten werden),
#               dazu ein Zeitlimit (siehe «Zeit») und «⏹ Abbrechen» (SIGINT, dann SIGTERM). Gibt es --max-budget-usd nicht (zu alt), startet
#               nichts. Kosten = total_cost_usd von Claude Code -> Cloud-Kosten (Quelle «code», Teil 639zzzzk_claude_zz_kosten).
#  Ergebnis     immer eine Einsendung (auch bei Fehler / Abbruch): neuer Zweig einsendung/<Datum>_auftrag-<name> über die GitHub-API
#               (wie «📤 Einsenden»): geänderte Dateien unter eingang/<Ordner>/ (ohne die gebaute Datei / ZIP / LANDKARTE.md), notiz.md
#               mit Bericht (was geändert, Tests, Kosten, Bericht von Claude), und der Auftrag wandert in derselben Einsendung nach
#               auftraege/erledigt/<name>/ (nie direkt auf main). Danach Push an den Besitzer und eine Zeile im Claude-Chat
#               («🛠 Aufträge an Claude Code»). Die Änderungen bleiben in der Kopie im Zweig auftrag-<name>-<Zeit>, main wieder sauber.
#  Installieren (06.12.2026, Wunsch des Besitzers): Knopf «⬇ Claude Code installieren» (nur Administrator, nur Pi / Linux, nicht auf
#               dem Webspace, nur wenn `claude` fehlt, nicht wenn MoveEye als root läuft). Nach Rückfrage genau der offizielle Weg: das
#               Skript https://claude.ai/install.sh holen (HTTPS, Zertifikat geprüft, höchstens PC_INST_MAX Bytes, muss mit «#!» beginnen),
#               dann `bash <skript>` als der MoveEye-Benutzer (kein sudo, keine andere Quelle, eigene Prozessgruppe, höchstens 10 Min.).
#               Nie während eines Alarms, nicht neben einer anderen Installation (PDF, Vorlesen, Piper, Whisper / Blinki, Ton, Arten)
#               oder einem Auftrag, nicht ohne Internet, nicht unter PC_INST_FREE freiem Platz. Danach: `claude` suchen (PATH,
#               ~/.local/bin, der Pfad aus der Ausgabe des Skripts), Version, und ob der Kurzbefehl claude-api dieses claude findet (ein
#               Kurzbefehl von MoveEye wird mit dem gefundenen Pfad als Rückfall neu geschrieben). Ausgabe nur gekürzt und geschwärzt ins
#               Protokoll. Test: werkzeuge/pi_claude_install_test.py (nachgestelltes Skript über lokales HTTP, MW_TEST_PC_INSTALL_URL).
#  Selbst annehmen (06.12.2026, Entscheid des Besitzers 16:45): Schalter «Aufträge selbst annehmen» (nur Administrator, ab Werk AN,
#               auch auf Geräten ohne eigene Wahl; gemerkt in DATA_DIR/pi_auftraege.json). An: jeder neue Auftrag startet ohne Klick,
#               sobald der Schutz aus ist und kein Alarm läuft (pa_auto_tick, alle 30 s), nacheinander, nie zwei; keine Grössengrenze,
#               Budget aus auftrag.md; das Monatsbudget gilt (pa_check_start, 80 %-Push einmal pro Periode: ck_check_warn). Ausnahme:
#               «- **Pausiert:** ja (…)» in auftrag.md -> nur per Knopf («⏸ pausiert»). Push «▶ gestartet», bei Budget über $5 vor
#               dem Lauf «startet jetzt», am Ende «✓ fertig» / «⚠ nicht fertig». Meldet Anthropic «Guthaben zu tief»: Zustand
#               «wartet auf Guthaben» (kein Fehler, nicht von selbst wiederholt, «↻ Nochmal starten» geht) + Push.
#  Budget       (Besitzer 06.12.2026 17:02, «nie am Budget abbrechen»): Standard $5, höchstens $30, Push «startet jetzt» erst über
#               $10. Stoppt ein Auftrag am Budget: Teilstand in den Zweig auftrag-<name>-<Zeit>, Zustand «wartet auf mehr Budget»
#               (kein Fehler, keine Einsendung), Push. «➕ Weiter mit mehr Budget»: Budget × 1.5, auf dem Teilstand weiter – mit
#               `claude --resume <Sitzung>` (wenn `claude --help` es kennt und die Sitzung bekannt ist), sonst neu mit Hinweis.
#               Kann ein Auftrag nicht starten (z. B. kein Schlüssel), wird er nicht immer wieder versucht (auto_skip).
#  Zeit         (Besitzer 06.12.2026, mit 2 gleichzeitigen reichten 45 Min. nicht): Standard 120 Min., eigenes Limit mit
#               «- **Zeitlimit Min.:** 90» in auftrag.md (10 bis 240), in der Liste neben dem Budget. Am Zeitlimit kein Abbruch: wie
#               beim Budget Teilstand in den Zweig, Zustand «⏳ wartet auf mehr Zeit» (kein Fehler, keine Einsendung), Push;
#               «➕ Weiter mit mehr Zeit»: Zeitlimit × 1.5 (höchstens 240), dieselbe Sitzung mit --resume, sonst neu mit Hinweis.
#  Neustart     Das automatische Update wartet, solange ein Auftrag läuft (update_wait_reason, Teil 390; höchstens Zeitlimit + 15 Min.,
#               Zeile im Protokoll). Wird ein Auftrag trotzdem unterbrochen (Strom, Neustart von Hand): beim nächsten Start kommen die
#               halben Änderungen in den Zweig auftrag-<name>-<Zeit>-abgebrochen, die Kopie wieder sauber auf main, Push (pa_rescue).
#  Gleichzeitig (06.12.2026, Entscheide des Besitzers): «Aufträge gleichzeitig» 1–4, Standard 2 (Administrator, gemerkt in
#               pi_auftraege.json wie «selbst annehmen»). Jeder Auftrag arbeitet in einem eigenen Arbeitsordner: git worktree add -b
#               auftrag-<name>-<Zeit> …/auftraege-arbeit/<name>/ origin/main (neben der Kopie; die Kopie selbst bleibt für den Besitzer
#               frei, nur die kurzen git-Schritte reservieren sie kurz). Einsendung aus dem Arbeitsordner, danach alles in den Zweig
#               committen und nur genau diesen Ordner mit git worktree remove wegräumen. «➕ Weiter» und die Rettung nach einem Neustart
#               pro Arbeitsordner (Zweig …-abgebrochen). Das Monatsbudget gilt für alle zusammen (die Budgets der laufenden sind reserviert).
#  Ketten       «- **Nach:** a, b» in auftrag.md: startet erst, wenn a und b als Einsendung mit «Ergebnis: fertig» vorliegen (hier
#               fertig, oder auf GitHub: auftraege/erledigt/<a>/ auf main bzw. Zweig einsendung/…_auftrag-<a>); sonst «⏸ wartet auf a».
#  Zuverlässig  (Fehler vom 06.12.2026, Auftrag 2026-12-07_auftrag-fix): (1) jeder je gesehene Ordner bleibt in «seen» (Name -> sha,
#               höchstens 2000), auch wenn die Liste auf die 20 neusten beendeten gekürzt wird; ein unbekannter Ordner mit einer
#               Einsendung einsendung/*_auftrag-<ordner> oder in auftraege/erledigt/ gilt nie als «neu» (antwortet GitHub nicht: nicht
#               «neu» auf Verdacht). (2) «Nach:»: immer auch aus dem Text gelesen (Zustand älterer Versionen), «fertig» nur im Kopf der
#               notiz.md bzw. im letzten «## Ergebnis (MoveEye)», «-2»-Endungen nur mit passender Kopfzeile, kurz vor dem Lauf nochmals
#               geprüft. Wahrscheinliche Ursache am 06.12.: der Pi lief noch mit 4.43.1 (ohne «Nach:»), das Update wartete auf den
#               laufenden Auftrag. (3) «fertig» nur, wenn Bericht / Antwort nicht «nicht fertig» / «aufgehört» sagen und – ohne
#               geänderte Datei – nicht von Abbruch reden (pa_verdict); sonst «nicht fertig: <Grund>». (4) Prompt: jeder Befehl einzeln.
#  Schutz an    höchstens 1 Auftrag, gedrosselt (nice 19, ionice -c3, ein Kern; Push «▶ läuft gedrosselt»). Laufen beim Einschalten
#               mehrere: der älteste läuft gedrosselt weiter, die anderen werden angehalten (SIGSTOP) und laufen nach dem Ausschalten weiter
#               (SIGCONT). Bei Alarm werden alle angehalten und danach fortgesetzt; angehaltene Zeit zählt nicht ans Zeitlimit.
# Test: werkzeuge/pi_claude_test.py (nachgestelltes `claude` als Skript, nachgestelltes GitHub, HOME in einem Temp-Ordner).
# ----------------------------------------------------------------------------
PC_PATHS = ("/api/piclaude",)
APPKEY_DENY_PATHS.update(PC_PATHS)
LOCK_DENY_PATHS.update(PC_PATHS)
# ROLE_HOOKS (P8e): früher Hülle um role_allows - ROLE_NEXT = nicht meine Adresse, der nächste Eintrag / Teil 040 entscheidet
def _ra_639zzzzzzzt_pi_claude(role, path, method, d, perms=None):           # + 639zzzzzzzt_pi_claude: only the administrator
    if role != "admin" and path in PC_PATHS:
        return False
    return ROLE_NEXT


ROLE_HOOKS.append(_ra_639zzzzzzzt_pi_claude)


_update_wait_reason_pc = update_wait_reason


# wraps: update_wait_reason
def update_wait_reason():                                        # + 639zzzzzzzt_pi_claude: the automatic update waits for a task
    r = _update_wait_reason_pc()
    if r:
        return r
    f = globals().get("pa_update_wait")                          # in the data file; without it no task runs
    try:
        return f() if callable(f) else ""
    except Exception:
        return ""


# P4 (Übergaben, Besitzer 08.12.2026): erlaubte Absender der Aufträge – nur eine Einstellung auf dem Gerät (Namen, E-Mails oder
# GitHub-Namen, eine Zeile pro Eintrag; ab Werk aus den Commits von auftraege/erledigt/ abgeleitet), nie im Repository.
PA_SENDERS_DEF = {"pa_senders": ""}
for _k, _v in PA_SENDERS_DEF.items():
    CFG.setdefault(_k, _v); DEFAULTS.setdefault(_k, _v); FACTORY_CFG.setdefault(_k, _v)
USER_SETTINGS_DENY.update(PA_SENDERS_DEF); APPKEY_DENY_KEYS.update(PA_SENDERS_DEF); LOCK_DENY_KEYS.update(PA_SENDERS_DEF)

PC_JS = r"""
<script>
(function () {
  const L = () => (typeof LANG !== "undefined" ? LANG : "en");
  const E = (tag, cls, text) => { const x = document.createElement(tag); if (cls) x.className = cls; if (text != null) x.textContent = text; return x; };
  let TM = null, SH = false;                                           // SH: show the hidden finished tasks (only the display)
  const boxes = () => [...document.querySelectorAll(".pcbox")];       // the settings page can build the section more than once
  const P = d => fetch("/api/piclaude", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(Object.assign({lang: L()}, d))}).then(r => r.json());
  function show(j) {
    if (!j || !j.t) return;
    boxes().forEach(B => { try { one(B, j); } catch (e) {} });
    if (j.polling || j.installing || j.pw_running) wake(3000);
    else if (j.running) wake(15000);                                   // a task runs: every 15 s is enough (live info, the Pi is slow; 19.12.2026)
  }
  function one(BOX, j) {
    const tt = j.t;
    BOX.querySelector(".pc-h").textContent = "🤖 Claude Code";
    BOX.querySelector(".pc-lines").textContent = (j.lines || []).join("\n");
    const ib = BOX.querySelector(".pc-inst"); ib.textContent = tt.install; ib.hidden = !(j.can_install || j.installing); ib.disabled = !!j.installing || !j.can_install;
    const su = BOX.querySelector(".pc-setup"); su.textContent = tt.setup; su.hidden = !j.can; su.disabled = !!j.running;
    const pw = BOX.querySelector(".pc-pw"); pw.textContent = j.pw_ready ? tt.pwagain : tt.pw; pw.hidden = !(j.can_pw || j.pw_running); pw.disabled = !!j.pw_running || !j.can_pw || !!j.running;
    pw.className = j.pw_ready ? "sec pc-pw" : "pc-pw";
    const how = BOX.querySelector(".pc-how"); how.hidden = !j.setup || !j.setup.short;
    BOX.querySelector(".pc-howl").textContent = tt.how; BOX.querySelector(".pc-cmd").textContent = j.cmd || "";
    BOX.querySelector(".pc-th").textContent = tt.tasks;
    BOX.querySelector(".pc-tnote").textContent = tt.tnote;
    const au = BOX.querySelector(".pc-auto");
    BOX.querySelector(".pc-autol").textContent = tt.auto; BOX.querySelector(".pc-anote").textContent = tt.anote;
    au.checked = !!j.auto; au.disabled = !j.can;
    BOX.querySelector(".pc-parl").textContent = tt.par;
    const ps = BOX.querySelector(".pc-par");
    if (ps.options.length !== (j.par_max || 4)) { ps.textContent = ""; for (let i = 1; i <= (j.par_max || 4); i++) { const o = E("option", "", String(i)); o.value = String(i); ps.appendChild(o); } }
    if (document.activeElement !== ps) ps.value = String(j.par || 2); ps.disabled = !j.can;
    const ck = BOX.querySelector(".pc-check"); ck.textContent = tt.check; ck.disabled = !j.can || !!j.polling;
    BOX.querySelector(".pc-sendl").textContent = tt.senders; BOX.querySelector(".pc-sendn").textContent = tt.sendnote;
    const sx = BOX.querySelector(".pc-send"); if (document.activeElement !== sx && !sx.dataset.dirty) sx.value = j.senders || ""; sx.disabled = !j.can;
    const sv = BOX.querySelector(".pc-sendsave"); sv.textContent = tt.ssave; sv.disabled = !j.can;
    BOX.querySelector(".pc-last").textContent = j.last || "";
    const ha = BOX.querySelector(".pc-hideall"); ha.textContent = tt.hideall; ha.hidden = !j.nend; ha.disabled = !j.can;
    const nh = BOX.querySelector(".pc-nhid"); nh.hidden = !j.nhid;
    nh.querySelector(".pc-nhidt").textContent = (tt.nhid_t || "") + " · "; nh.querySelector(".pc-showhid").textContent = SH ? tt.unshow : tt.show;
    const TL = BOX.querySelector(".pc-tl"); TL.textContent = "";
    const vis = (j.tasks || []).filter(k => SH || !k.hidden);
    if (!vis.length) TL.appendChild(E("div", "mut", tt.none));
    vis.forEach(k => {
      const w = E("div", "pc-task" + (k.hidden ? " pc-hid" : ""));
      w.dataset.name = k.name;
      w.appendChild(E("b", "pc-tt", k.title));
      if (k.ended && !k.hidden) { const x = E("button", "sec pc-x", "×"); x.type = "button"; x.title = tt.hide1; x.setAttribute("aria-label", tt.hide1);
        x.onclick = () => act({action: "hide", name: k.name}); w.appendChild(x); }
      w.appendChild(E("div", "mut", k.sub));
      if (k.state_t) w.appendChild(E("div", k.state === "failed" ? "err" : "mut", k.state_t));
      if ((k.live || []).length) w.appendChild(E("div", "pc-live", k.live.join("\n")));          // 19.12.2026: last step, cost, rest time, files
      const bb = E("div", "btns");
      const b = (txt, cls, d) => { const x = E("button", cls, txt); x.type = "button"; if (d) x.onclick = () => act(d); bb.appendChild(x); return x; };
      if (k.state === "new" && k.origin_bad) { const x = b(tt.anyway, "pc-anyway", null); x.onclick = () => { if (window.confirm(tt.anyconfirm)) act({action: "start_anyway", name: k.name}); };
        x.disabled = !j.can || !!j.full || !!(k.deps || []).length; b(tt.decline, "sec pc-decline", {action: "decline", name: k.name}); }
      else if (k.state === "new") { b(tt.start, "pc-start", {action: "start", name: k.name}).disabled = !j.can || !!j.full || !!(k.deps || []).length; b(tt.decline, "sec pc-decline", {action: "decline", name: k.name}); }
      if (k.state === "budget") b(tt.more, "pc-more", {action: "more", name: k.name}).disabled = !j.can || !!j.full;
      if (k.state === "time") b(tt.moretime, "pc-moretime", {action: "moretime", name: k.name}).disabled = !j.can || !!j.full;
      if ((k.state === "failed" || k.state === "cancelled" || k.state === "credit") && !k.hidden) b(tt.retry, "pc-retry", {action: "retry", name: k.name}).disabled = !j.can || !!j.full;
      if (k.state === "waiting" || k.state === "running") b(tt.cancel, "sec pc-cancel", {action: "cancel", name: k.name});
      if (bb.children.length) w.appendChild(bb);
      if (k.link) { const a = E("a", "", k.link); a.href = k.link; a.target = "_blank"; a.rel = "noopener"; a.style.overflowWrap = "anywhere"; w.appendChild(a); }
      TL.appendChild(w);
    });
    const st = BOX.querySelector(".pc-st");
    st.textContent = (j.error || j.err) ? "⚠ " + (j.error || j.err) : j.msg ? "✓ " + j.msg : "";
    st.className = "pc-st " + ((j.error || j.err) ? "err" : "mut");
  }
  const load = () => fetch("/api/piclaude?lang=" + L(), {cache: "no-store"}).then(r => r.json()).then(show).catch(() => {});
  function wake(ms) { clearTimeout(TM); TM = setTimeout(() => { if (boxes().some(b => b.offsetParent !== null) && !document.hidden) load(); else wake(5000); }, ms); }
  async function act(d) { try { show(await P(d)); } catch (e) {} wake(1500); }
  function panel(d) {
    if (d.querySelector("#pcpanel")) return;
    const BOX = E("div", "auxbox pcbox"); BOX.id = "pcpanel"; BOX.style.marginTop = "10px";
    const css = E("style");
    css.textContent = "#pcpanel .pc-lines{white-space:pre-wrap;overflow-wrap:anywhere;margin:6px 0}#pcpanel .btns{display:flex;gap:8px;flex-wrap:wrap;margin-top:6px}" +
      "#pcpanel .btns button{flex:1 1 130px}#pcpanel code{overflow-wrap:anywhere;user-select:all}#pcpanel .pc-task{border:1px solid var(--line);border-radius:10px;padding:8px 10px;margin-top:6px;overflow-wrap:anywhere}" +
      "#pcpanel .pc-arow{display:flex;gap:8px;align-items:center;margin-top:8px;flex-wrap:wrap}#pcpanel .pc-auto{width:22px;height:22px}#pcpanel .pc-par{min-width:64px}" +
      "#pcpanel .pc-st{margin-top:6px;white-space:pre-wrap;overflow-wrap:anywhere}#pcpanel .pc-th{margin-top:12px;font-weight:600}" +
      "#pcpanel .pc-live{white-space:pre-wrap;margin-top:4px;font-size:14px}" +
      "#pcpanel .pc-task{position:relative}#pcpanel .pc-task .pc-tt{display:block;padding-right:36px}#pcpanel .pc-hid{opacity:.6}" +
      "#pcpanel .pc-x{position:absolute;top:4px;right:4px;width:32px;height:32px;min-width:0;min-height:0;padding:0;margin:0;line-height:1;font-size:18px;border-radius:8px}" +
      "#pcpanel .pc-hideall{width:100%;margin-top:6px}#pcpanel .pc-nhid{margin-top:4px}#pcpanel .pc-showhid{background:none;border:0;padding:0 2px;min-height:0;width:auto;color:var(--accent,#4ea1ff);text-decoration:underline;cursor:pointer;font:inherit}";
    BOX.appendChild(css);
    BOX.appendChild(E("div", "pc-h")); BOX.lastChild.style.fontWeight = "600";
    BOX.appendChild(E("div", "pc-lines"));
    const su = E("button", "pc-setup"); su.type = "button"; su.style.width = "100%";
    su.onclick = async () => { let j = null; try { j = await (await fetch("/api/piclaude?lang=" + L(), {cache: "no-store"})).json(); } catch (e) {}
      if (j && j.t && window.confirm(j.t.confirm)) act({action: "setup", confirm: true}); };
    const ib = E("button", "pc-inst"); ib.type = "button"; ib.style.cssText = "width:100%;margin-bottom:6px"; ib.hidden = true;
    ib.onclick = async () => { let j = null; try { j = await (await fetch("/api/piclaude?lang=" + L(), {cache: "no-store"})).json(); } catch (e) {}
      if (j && j.t && j.can_install && window.confirm(j.t.iconfirm)) act({action: "install", confirm: true}); };
    BOX.appendChild(ib);
    BOX.appendChild(su);
    const pw = E("button", "pc-pw"); pw.type = "button"; pw.style.cssText = "width:100%;margin-top:6px"; pw.hidden = true;   // browser tests (09.12.2026)
    pw.onclick = async () => { let j = null; try { j = await (await fetch("/api/piclaude?lang=" + L(), {cache: "no-store"})).json(); } catch (e) {}
      if (j && j.t && j.can_pw && window.confirm(j.t.pwconfirm)) act({action: "pw", confirm: true}); };
    BOX.appendChild(pw);
    const how = E("div", "pc-how mut"); how.style.marginTop = "6px"; how.append(E("span", "pc-howl"), E("br"), E("code", "pc-cmd")); BOX.appendChild(how);
    BOX.appendChild(E("div", "pc-th"));
    BOX.appendChild(E("div", "mut pc-tnote"));
    const arow = E("label", "pc-arow"); const au = E("input", "pc-auto"); au.type = "checkbox";
    arow.append(au, E("span", "pc-autol")); BOX.appendChild(arow);
    BOX.appendChild(E("div", "mut pc-anote"));
    au.onchange = () => act({action: "auto", on: au.checked});
    const prow = E("label", "pc-arow"); const ps = E("select", "pc-par"); prow.append(E("span", "pc-parl"), ps); BOX.appendChild(prow);
    ps.onchange = () => act({action: "par", n: parseInt(ps.value, 10)});
    const row = E("div", "btns"), ck = E("button", "sec pc-check"); ck.type = "button"; ck.onclick = () => act({action: "check"});
    row.appendChild(ck); BOX.appendChild(row);
    const sl = E("label", "pc-sendl"); sl.style.cssText = "display:block;margin-top:8px"; BOX.appendChild(sl);
    const sx = E("textarea", "pc-send"); sx.rows = 3; sx.style.cssText = "width:100%;box-sizing:border-box"; sx.spellcheck = false;
    sx.oninput = () => { sx.dataset.dirty = "1"; }; sx.id = "pc-send"; sl.htmlFor = "pc-send"; BOX.appendChild(sx);   // not inside the label (its text is set)
    BOX.appendChild(E("div", "mut pc-sendn"));
    const sr = E("div", "btns"), sv = E("button", "sec pc-sendsave"); sv.type = "button";
    sv.onclick = () => { delete sx.dataset.dirty; act({action: "senders", text: sx.value}); }; sr.appendChild(sv); BOX.appendChild(sr);
    BOX.appendChild(E("div", "mut pc-last"));
    const ha = E("button", "sec pc-hideall"); ha.type = "button"; ha.hidden = true; ha.onclick = () => act({action: "hide_done"}); BOX.appendChild(ha);
    const nh = E("div", "mut pc-nhid"); nh.hidden = true; const shb = E("button", "pc-showhid"); shb.type = "button";
    shb.onclick = () => { SH = !SH; load(); }; nh.append(E("span", "pc-nhidt"), shb); BOX.appendChild(nh);
    BOX.appendChild(E("div", "pc-tl"));
    BOX.appendChild(E("div", "pc-st mut"));
    d.appendChild(BOX); load();
  }
  setInterval(() => { if (!document.hidden && boxes().some(b => b.offsetParent !== null && !b.querySelector(".pc-h").textContent)) load(); }, 4000);   // a box built again (or a load lost): fill it
  const old = window.dkPanel;
  if (typeof old === "function") window.dkPanel = function (d) { old(d); try { panel(d); } catch (e) {} };
  function bar() {
    if (window.__pcbar) return; window.__pcbar = 1;
    fetch("/api/piclaude?brief=1&lang=" + L(), {cache: "no-store"}).then(r => r.ok ? r.json() : null).then(j => {
      if (!j || !j.text || document.getElementById("pc-bar")) return;
      const b = E("a", "", "🤖 " + j.text); b.id = "pc-bar"; b.href = "/settings#sec:Developer%20copy";
      b.style.cssText = "display:block;padding:8px 12px;margin:6px 8px;border-radius:10px;background:#1d3b6a;color:#fff;text-decoration:none;font-size:14px";
      document.body.insertBefore(b, document.body.firstChild);
    }).catch(() => {});
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", bar); else bar();
})();
</script>
"""

# Der Programmtext steht in EINEM Literal (Regel «Hauptdatei kleiner»): werkzeuge/bauen.py legt es in die Zusatz-ZIP, beim Start läuft
# es hier an seinem Platz (zd_exec, Teil 639zzzzk_blinki_kern). Ohne ZIP gibt es «Claude Code einrichten» und die Aufträge nicht – sie
# gehören nicht zu Start, Schutz, Alarm, Update oder Reparatur. Die Rechte (role_allows oben) gelten auch ohne ZIP.
PI_CLAUDE_PY = r'''import signal as _pcsig

PC_INSTALL = "curl -fsSL https://claude.ai/install.sh | bash"     # the official way (code.claude.com/docs/en/setup, 05.12.2026)
PC_MARK = "# MoveEye: claude-api"
PC_BASHRC_MARK = "# MoveEye: ~/.local/bin für claude-api"
PC_INST_URL = "https://claude.ai/install.sh"       # the official installation script (the same as PC_INSTALL), nothing else
PC_INST_MAX = 512 * 1024                           # the script is a few KiB - more is not the script
PC_INST_S = 600.0                                  # the whole installation at most 10 minutes
PC_INST_FREE = 500 * 1024 * 1024                   # free space in the home folder before it starts
PA_DIR = "auftraege"
PA_SKIP = {"_vorlage", "erledigt"}
PA_NAME = re.compile(r"^[a-z0-9][a-z0-9._-]{0,59}$")
PA_POLL_S = 900.0                       # look for new tasks at most every 15 minutes
PA_MANUAL_S = 60.0                      # «Check now» at most once a minute
PA_FIRST_S = 120.0                      # the first look after the start
PA_RUN_S = 120 * 60.0                   # one run at most (owner 06.12.2026: 120 min, was 45; then SIGINT -> «waits for more time»)
PA_MIN_RUN_M = 10                       # «- **Zeitlimit Min.:** 90» in auftrag.md: 10 ... 240 minutes, without the line 120
PA_MAX_RUN_M = 240
PA_MORE_TIME = 1.5                      # «➕ Continue with more time»: the time limit × this (at most PA_MAX_RUN_M)
PA_WAIT_S = 24 * 3600.0                 # a started task waits at most this long for «protection off, no alarm»
PA_DEF_BUDGET = 5.0                     # owner 06.12.2026 17:02: tasks should never stop at the budget (was 1)
PA_REPORT = ".auftrag_bericht.md"       # the running report Claude keeps in the copy (06.12.2026: an aborted run still has one)
PA_TESTCMD = re.compile(r"(python3\s+(-m\s+py_compile|werkzeuge/\S*(test|bauen|pruefen|ci_lauf)\S*)|godot\b.*_test\.gd|--self-test)")
PA_BIG_BUDGET = 10.0                    # above this a push «starts now» before the run (it starts anyway; the default is 5 now)
PA_CREDIT = re.compile(r"credit balance (is )?too low|insufficient[_ ]credit|purchase (more )?credits|billing[_ ]error|out of credits", re.I)
PA_MAX_BUDGET = 30.0                    # (was 10)
PA_MORE = 1.5                           # «➕ Continue with more budget»: the budget × this
PA_MIN_BUDGET = 0.05
PA_HEADROOM = 0.85                      # --max-budget-usd = budget × this: «spend can pass the cap, leave headroom» (docs)
PA_SKIP_FILES = re.compile(r"^(webcam_bewegung_\d+_\d+_\d+\.py|moveeye_daten_\d+_\d+_\d+\.zip|LANDKARTE\.md)$")
# Permission rules (code.claude.com/docs/en/permissions, 06.12.2026): «Bash(x *)» also matches the bare «x»; deny wins over allow;
# a rule is checked for every part of a compound command. First real task: «git fetch» needed an approval nobody could give ->
# now the git work in the copy is allowed (fetch / merge / checkout / switch / add / commit / branch / git rm), python3 too.
# Still denied: push (also «git -C . push» …), reset / stash / clean, remote / config, signing, sudo, rm, curl / wget, the web.
PA_ALLOW = ("Read,Edit,Write,Glob,Grep,Bash(python3 *),Bash(git status *),Bash(git diff *),Bash(git log *),Bash(git show *),"
            "Bash(git fetch *),Bash(git merge *),Bash(git checkout *),Bash(git switch *),Bash(git add *),Bash(git commit *),"
            "Bash(git branch *),Bash(git rm *),Bash(git restore *),Bash(git rev-parse *),Bash(ls *),Bash(grep *)")
PA_DENY = ("Bash(git push *),Bash(git * push *),Bash(git reset *),Bash(git stash *),Bash(git clean *),Bash(git remote *),Bash(git config *),"
           "Bash(git * --force*),Bash(*--signieren*),Bash(sudo *),Bash(su *),Bash(rm *),Bash(find * -delete*),Bash(curl *),Bash(wget *),"
           "WebFetch,WebSearch")
# «- **Lesen erlaubt:** ja» in auftrag.md (Besitzer 13.12.2026, DruckStudio-Prüfung): zusätzlich nur lesende System-Befehle und
# ein paar Ordner ausserhalb der Kopie (Bambu Studio als Flatpak, Downloads, /opt). Weiter verboten: alles aus PA_DENY (sudo, rm, curl …).
PA_ALLOW_LESEN = ("Bash(flatpak list *),Bash(flatpak info *),Bash(flatpak run com.bambulab.BambuStudio *),Bash(ip neigh *),"
                  "Bash(nc -z *),Bash(vcgencmd *),Bash(which *),Bash(free *),Bash(df *),Bash(uname *),Bash(avahi-browse *),Bash(ls *)")
PA_LESEN_DIRS = ("~/.var/app/com.bambulab.BambuStudio", "~/Downloads", "~/Applications", "/opt")


def pa_lesen(text):
    """does the task allow the read-only system commands («- **Lesen erlaubt:** ja»)?"""
    return bool(re.search(r"\*\*(?:Lesen erlaubt|Read allowed)[^*]*\*\*\s*:?\s*(?:ja|yes)\b", str(text or ""), re.I))


def pa_lesen_dirs(home=None):
    """the extra folders for «Lesen erlaubt» in the REAL home of MoveEye (the run itself gets the home of the copy), existing ones only"""
    h = home or os.path.expanduser("~")
    out = []
    for d in PA_LESEN_DIRS:
        q = os.path.join(h, d[2:]) if d.startswith("~/") else d
        if os.path.isdir(q):
            out.append(q)
    return out


PA_PROMPT = """Du arbeitest headless (niemand kann Rückfragen beantworten) in der Entwickler-Kopie von MoveEye an einem Auftrag.
Es gelten die Regeln aus CLAUDE_PI.md (stehen auch in deiner Systemanweisung). Lies zuerst LANDKARTE.md (wo was steht), dann nur die
betroffenen Teile. Unklares nicht raten: das Sichere tun und die Fragen in den Bericht schreiben.

Auftrag «{name}» (Datei auftraege/{name}/auftrag.md):
-----
{text}
-----

Befehle: jeden Befehl EINZELN aufrufen – kein cd, kein &&, kein ;, kein |, keine Here-Docs (<<), keine $( ) – sonst wird er
ohne Freigabe abgelehnt (niemand kann freigeben). Du bist schon im richtigen Ordner; Python-Skripte so: python3 werkzeuge/<name>.py <argumente>.
Dateien mit Read / Edit / Write schreiben, nicht mit echo / cat.

Ergebnis: schreib zuoberst im Bericht genau eine Zeile «Ergebnis: fertig», «Ergebnis: teilweise: <Grund>» oder «Ergebnis: nicht fertig:
<Grund>» – MoveEye liest nur diese Zeile. Hörst du auf, ohne den Auftrag zu erledigen (z. B. ein Vorgänger fehlt, Exit 1), gilt
«Ergebnis: nicht fertig: <Grund>» – MoveEye sendet ihn dann als nicht fertig ein.

Bericht früh anlegen und laufend nachführen: lege gleich zu Beginn die Datei {report} (im Hauptordner der Kopie) an und
ergänze sie nach jedem Schritt (Abschnitte «Geändert», «Tests», «Offen / Fragen») – endet der Lauf vorzeitig (Budget, Zeitlimit),
kommt dieser Stand in die Einsendung. Am Schluss denselben kurzen Bericht auf Deutsch (Schweiz, ss) auch als Antwort.
Lokal committen (nicht auf main) und git fetch / merge sind erlaubt; nicht pushen, nicht signieren, nichts löschen ausserhalb der
Kopie – MoveEye sendet das Ergebnis selbst ein. Der git-Name ist eingetragen: einfach «git commit -m …» (ohne -c, ohne git config).
Browser-Tests: ist die Umgebungsvariable MW_PI_BROWSER=1 gesetzt (python3 -c "import playwright" geht), die betroffenen Tests mit
--browser laufen lassen (einzeln, Handy 390 px reicht); sonst ohne --browser und im Bericht «Browser-Tests: nicht verfügbar»."""
PA_GO_ON = """Weiter mit demselben Auftrag: der letzte Lauf hat das {what} erreicht, jetzt gibt es mehr. Dein Teilstand liegt in der Kopie.
Lies {report}, mach dort weiter, führe den Bericht nach, und schliesse mit dem kurzen Bericht ab (Geändert / Tests / Offen / Fragen)."""
PA_GO_ON_NEW = """Weiterführung: ein früherer Lauf dieses Auftrags hat das {what} erreicht. Sein Teilstand liegt bereits in dieser Kopie
(Zweig {branch}, Bericht in {report}). Nicht von vorne beginnen: zuerst {report} und git log / git diff ansehen, dann dort weitermachen."""
PA_RULES_FALLBACK = ("Regeln für Claude Code auf dem Pi (MoveEye): nur quelle/, werkzeuge/, games/ und Texte bearbeiten, nie die gebaute "
                     "Datei webcam_bewegung_X_Y_Z.py von Hand; python3 werkzeuge/bauen.py baut; nur kleine Tests; nie signieren, nie pushen.")
PA_SEEN_MAX = 2000                      # every task folder ever seen (name -> sha): never «new» again by itself (07.12.2026)
PA_KEEP_DONE = 20                       # finished tasks kept in full in the list (older: only in «seen»)
PA_ENDED = ("done", "failed", "cancelled", "declined")   # finished: can be hidden (owner 07.12.2026)
PA_HIDE_DONE_S = 24 * 3600.0           # «done» is hidden by itself after this long
PA_HIDE_CHECK_N = 5                     # not finished here, done on GitHub? at most this many tasks per check (owner 09.12.2026)
PA_HIDE_CHECK_S = 6 * 3600.0            # ... and each one again only after this long
# «fertig» only when nothing says otherwise (07.12.2026: runs that stopped after 1 min with «Exit 1» were submitted as «fertig»):
# HARD always means not done, SOFT only without a changed file. Text in «…», `…`, "…" (quotes) does not count.
PA_STOP_HARD = re.compile(r"\bnicht\s+fertig\b|\baufgeh[öo]rt\b|\bnot\s+finished\b|\bgave\s+up\b|\bstopped\s+early\b"
                          r"|\b(?:ergebnis|result)\W{0,8}(?:nur\s+)?(?:teilweise|partial(?:ly)?)\b", re.I)   # Übergaben Nr 9 (E4p): «teilweise»
PA_RESULT_LINE = re.compile(r"^[\s>#-]*(?:ergebnis|result)\s*:\s*(\S[^\n]*)$", re.I | re.M)   # 5.8.0: the one line «Ergebnis: …»
PA_PARTIAL = re.compile(r"\bteilweise\b|\bpartial(?:ly)?\b", re.I)    # the reason says «teilweise»: head «teilweise: …» (not «fertig»)
PA_STOP_SOFT = re.compile(r"\bexit(?:[- ]?code)?\s*[:=]?\s*1\b|\bh[öo]re\s+(?:hier\s+|jetzt\s+|sofort\s+)?auf\b|\baufh[öo]ren\b|\babgebrochen\b"
                          r"|\bnichts\s+ge[äa]ndert\b|\bkeine\s+[äa]nderungen\b|\bvorg[äa]nger\b[^\n]{0,80}\bnicht\b|\bstopped\b"
                          r"|\bnothing\s+changed\b|\bno\s+changes\b", re.I)
PA_PAR_DEF = 2                          # «Tasks at the same time» (owner 06.12.2026): 1-4, default 2
PA_PAR_MAX = 4
PA_WT_DIR = "auftraege-arbeit"          # the work folders of the tasks: next to the developer copy (…/Claude/auftraege-arbeit/<name>/)
PA_THROTTLE_S = 10.0                    # protection on: nice / ionice / one core again for new processes of the run this often
PA_HELD_MAX = 24 * 3600.0               # a run held (SIGSTOP) longer than this is cancelled (with its report)
PA_TNOTE = ("Runs after your click (or by itself, see below). Each task works in its own work folder next to the developer copy (auftraege-arbeit/), "
            "the copy stays free for you. While the protection is on only one runs, slowed down; during an alarm all are held. The result comes as a submission (einsendung/…).")
PA_ANOTE = ("On (default): every new task starts without your click as long as there is no alarm, up to «Tasks at the same time» at once (with the protection on "
            "only one, slowed down), with the budget from its auftrag.md. «Pausiert: ja»: only with «▶ Start»; «Nach: …»: only when those tasks are done. "
            "The monthly budget of the cloud costs applies to all together. The result comes as a submission, push and chat line.")
PC = {"lock": threading.RLock(), "cli": {}, "msg": "", "err": "", "fmt": {}, "polling": False, "poll_t": 0.0, "poll_manual": 0.0,
      "poll_ok": 0.0, "runs": {}, "gitown": "", "auto": False,
      "inst": {"state": "", "step": "", "t0": 0.0}, "inst_bin": "", "pw": {"state": "", "step": "", "t0": 0.0}}


# ---- where --------------------------------------------------------------------------------------------------------------------------
def pc_paths():
    h = dk_home()
    return {"home": h, "kdir": os.path.join(h, ".config", "claude-api"), "key": os.path.join(h, ".config", "claude-api", "key"),
            "bdir": os.path.join(h, ".local", "bin"), "bin": os.path.join(h, ".local", "bin", "claude-api"),
            "bashrc": os.path.join(h, ".bashrc"), "profile": os.path.join(h, ".profile")}


def pc_home_dirs():
    """where the official installer and npm put claude - MoveEye runs as a service with a short PATH"""
    h = dk_home()
    return [os.path.join(h, ".local", "bin"), os.path.join(h, ".claude", "local"), os.path.join(h, ".npm-global", "bin")]


def _pc_exe(p):
    return bool(p) and os.path.isabs(p) and os.path.isfile(p) and os.access(p, os.X_OK)


def pc_login_claude():
    """`bash -lc 'command -v claude'` of the MoveEye user (his login PATH), cached for 5 min; "" if none.
    Tests (MW_TEST_CLAUDE_HOME_ONLY): only a path inside HOME counts (never the claude of the test machine)."""
    now = time.time()
    with PC["lock"]:
        c = PC.get("login")
        if c and now - c[0] < 300:
            return c[1]
    p = ""
    bash = shutil.which("bash") or "/bin/bash"
    try:
        r = subprocess.run([bash, "-lc", "command -v claude"], capture_output=True, text=True, timeout=10, stdin=subprocess.DEVNULL,
                           env=dict(os.environ, HOME=dk_home()), cwd=dk_home())
        for ln in (r.stdout or "").splitlines():
            ln = ln.strip()
            if _pc_exe(ln):
                p = ln
                break
    except (OSError, subprocess.SubprocessError, ValueError):
        p = ""
    if p and os.environ.get("MW_TEST_CLAUDE_HOME_ONLY") and not os.path.realpath(p).startswith(dk_home() + os.sep):
        p = ""
    with PC["lock"]:
        PC["login"] = (now, p)
    return p


def pc_claude():
    """the path of `claude` or "": PATH, ~/.local/bin, ~/.claude/local, ~/.npm-global/bin, /usr/local/bin, /usr/bin, the login PATH
    of the MoveEye user, the path the installer named. Tests: MW_TEST_CLAUDE_PATH = only there; MW_TEST_CLAUDE_HOME_ONLY = only HOME."""
    tp = os.environ.get("MW_TEST_CLAUDE_PATH")
    if tp:
        c = shutil.which("claude", path=tp) or ""
    elif os.environ.get("MW_TEST_CLAUDE_HOME_ONLY"):
        c = shutil.which("claude", path=os.pathsep.join(pc_home_dirs())) or pc_login_claude()
    else:
        c = (shutil.which("claude", path=os.pathsep.join([os.environ.get("PATH") or ""] + pc_home_dirs() + ["/usr/local/bin", "/usr/bin"]))
             or pc_login_claude())
    ib = PC.get("inst_bin") or ""                              # the path the official script named (639zzzzzzzt, install)
    return c or (ib if _pc_exe(ib) else "")


def _pc_cli(arg):
    """the output of `claude <arg>` (cached per binary + its time), "" when it does not answer within 20 s"""
    c = pc_claude()
    if not c:
        return ""
    try:
        k = (c, os.stat(c).st_mtime, arg)
    except OSError:
        return ""
    with PC["lock"]:
        if k in PC["cli"]:
            return PC["cli"][k]
    try:
        r = subprocess.run([c, arg], capture_output=True, text=True, timeout=20, stdin=subprocess.DEVNULL,
                           env=dict(os.environ, NO_COLOR="1", HOME=dk_home()))
        out = (r.stdout or "") + (r.stderr or "") if r.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError, ValueError):
        out = ""
    with PC["lock"]:
        PC["cli"][k] = out
    return out


def pc_version():
    v = _pc_cli("--version").strip().splitlines()
    return v[0].strip()[:60] if v else ""


def pc_flags():
    """the options this Claude Code knows (from `claude --help`, nothing guessed)"""
    return set(re.findall(r"(--[a-z][a-z0-9-]+)", _pc_cli("--help")))


def pc_mw_key():
    """the Anthropic key stored in MoveEye (Blinki cloud) or "" - only when the cloud service is Anthropic"""
    k = str(CFG.get("blinki_cloud_key") or "").strip()
    if not k or len(k) > 400 or any(c.isspace() for c in k):
        return ""
    try:
        from urllib.parse import urlsplit
        host = (urlsplit(str(CFG.get("blinki_cloud_url") or "")).hostname or "").lower()
    except ValueError:
        host = ""
    return k if (str(CFG.get("blinki_cloud_fmt") or "") == "anthropic" or host == "anthropic.com" or host.endswith(".anthropic.com")) else ""


def pc_key_file():
    """the key in ~/.config/claude-api/key or "" (only a file of 0600 counts)"""
    p = pc_paths()["key"]
    try:
        st = os.stat(p)
        if st.st_mode & 0o077:
            return ""
        with open(p, encoding="utf-8") as f:
            return f.read().strip()
    except (OSError, UnicodeDecodeError):
        return ""


def pc_short_ok():
    p = pc_paths()["bin"]
    try:
        return os.access(p, os.X_OK) and PC_MARK in open(p, encoding="utf-8").read(4000)
    except (OSError, UnicodeDecodeError):
        return False


def pc_path_ok():
    P = pc_paths()
    if P["bdir"] in (os.environ.get("PATH") or "").split(os.pathsep):
        return True
    for f in (P["profile"], P["bashrc"]):
        try:
            if ".local/bin" in open(f, encoding="utf-8", errors="replace").read():
                return True
        except OSError:
            pass
    return False


def pc_script(fallback=""):
    fb = fallback if fallback and re.match(r"^/[A-Za-z0-9._/+-]+$", fallback) else ""
    return "\n".join(["#!/bin/sh", PC_MARK + " - Claude Code mit dem Anthropic-API-Schlüssel, nur für diesen Aufruf.",
                      "# Angelegt von MoveEye (Einstellungen › System & Updates › Entwickler-Kopie › Claude Code einrichten). Das normale «claude» bleibt beim Abo.",
                      'KEYFILE="$HOME/.config/claude-api/key"',
                      'if [ ! -r "$KEYFILE" ]; then',
                      '  echo "claude-api: kein Schlüssel in $KEYFILE - in MoveEye «Claude Code einrichten»." >&2',
                      "  exit 1", "fi",
                      'ANTHROPIC_API_KEY="$(cat "$KEYFILE")"', "export ANTHROPIC_API_KEY",
                      "# claude: the path MoveEye found (MW_CLAUDE), otherwise PATH, then ~/.local/bin, ~/.claude/local, ~/.npm-global/bin",
                      'CL=""']
                     + (['MW_CLAUDE="%s"' % fb, '[ ! -x "$MW_CLAUDE" ] || CL="$MW_CLAUDE"'] if fb else []) + [
                      '[ -n "$CL" ] || CL="$(command -v claude 2>/dev/null)"',
                      'for D in "$HOME/.local/bin" "$HOME/.claude/local" "$HOME/.npm-global/bin"; do',
                      '  [ -n "$CL" ] || [ ! -x "$D/claude" ] || CL="$D/claude"', "done",
                      '[ -n "$CL" ] || CL=claude',
                      'TOP="$(git rev-parse --show-toplevel 2>/dev/null)"',
                      'if [ -n "$TOP" ] && [ -f "$TOP/CLAUDE_PI.md" ]; then',
                      '  exec "$CL" --append-system-prompt "$(cat "$TOP/CLAUDE_PI.md")" "$@"', "fi",
                      'exec "$CL" "$@"', ""])


def _pc_write(path, data, mode):
    tmp = path + ".mw-tmp"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, mode)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(data)
    os.chmod(tmp, mode)
    os.replace(tmp, path)


def pc_setup(confirm=False):
    """(ok, English message / reason) - the key into ~/.config/claude-api/key and the shortcut ~/.local/bin/claude-api"""
    why = dk_platform()
    if why:
        return False, why
    if confirm is not True:
        return False, "Please confirm first."
    key = pc_mw_key()
    if not key:
        return False, "MoveEye has no Anthropic key - first enter it in «Ask Blinki» → ⚙️ Blinki settings (format «Anthropic Messages»)."
    P = pc_paths()
    if os.path.lexists(P["bin"]) and not pc_short_ok():
        return False, "~/.local/bin/claude-api exists and was not made by MoveEye - nothing changed."
    extra = []
    try:
        os.makedirs(P["kdir"], mode=0o700, exist_ok=True)
        os.chmod(P["kdir"], 0o700)
        _pc_write(P["key"], key + "\n", 0o600)
        os.makedirs(P["bdir"], exist_ok=True)
        _pc_write(P["bin"], pc_script(pc_claude()), 0o755)
        if not pc_path_ok():
            with open(P["bashrc"], "a", encoding="utf-8") as f:
                f.write("\n" + PC_BASHRC_MARK + "\ncase \":$PATH:\" in *\":$HOME/.local/bin:\"*) ;; *) PATH=\"$HOME/.local/bin:$PATH\" ;; esac\n")
            extra.append(1)
    except OSError as e:
        log_event("sys", "Claude Code: set up failed (%s)" % e.__class__.__name__)
        return False, "Could not write the file - see the log."
    log_event("sys", "Claude Code: the Anthropic key of MoveEye taken over into ~/.config/claude-api/key (0600), shortcut claude-api ready"
              + (", ~/.bashrc extended" if extra else "") + " (by the administrator)")
    PC["fmt"] = {}
    return True, ("Set up: key taken over, shortcut claude-api ready. ~/.bashrc extended (~/.local/bin in PATH) - open a new terminal." if extra
                  else "Set up: key taken over, shortcut claude-api ready.")


# ---- install Claude Code: the official script, as the MoveEye user, no sudo -----------------------------------------------------------
def pc_inst_url():
    """the official script; tests may point to a local stand-in (only 127.0.0.1 / localhost)"""
    t = os.environ.get("MW_TEST_PC_INSTALL_URL") or ""
    if t:
        try:
            from urllib.parse import urlsplit
            if (urlsplit(t).hostname or "") in ("127.0.0.1", "localhost"):
                return t
        except ValueError:
            pass
    return PC_INST_URL


def pc_user():
    try:
        import pwd
        return pwd.getpwuid(os.geteuid()).pw_name
    except (ImportError, KeyError, AttributeError):
        return os.environ.get("USER") or "?"


def pc_other_install():
    """"" or what else is installing right now (never two at once)"""
    g = globals()
    chk = (("PDFT", lambda x: x.get("busy"), "PDF reading"), ("VL", lambda x: x.get("inst") == "running", "Read aloud"),
           ("PIPER", lambda x: x.get("install") == "running", "Piper"), ("SOUNDEV", lambda x: x.get("install") == "running", "sound recognition"),
           ("BIO", lambda x: x.get("install") == "running", "species"),
           ("BLINKI_BUILDS", lambda x: any(v[0].get("install") == "running" for v in x.values()), "Blinki / Whisper"))
    for name, f, what in chk:
        try:
            if name in g and f(g[name]):
                return what
        except Exception:
            pass
    return ""


def pc_inst_why():
    """"" = may install now, otherwise the English reason"""
    why = dk_platform()
    if why:
        return why
    if pc_claude():
        return "Claude Code is installed already."
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        return "MoveEye runs as root - Claude Code would belong to root. Install it in a terminal as your user."
    if PC["inst"].get("state") == "running":
        return "Claude Code is being installed …"
    if PC["runs"]:
        return "Another task is running."
    if not dk_quiet():
        return "Not during an alarm - try again in a few minutes."
    if pc_other_install():
        return "Another installation is running - try again in a few minutes."
    if (STATE.get("net") or {}).get("online") is False:
        return "No internet - try again with internet."
    try:
        if shutil.disk_usage(dk_home()).free < PC_INST_FREE:
            return "Not enough free space (at least 500 MB needed)."
    except OSError:
        pass
    return ""


def pc_scrub(s):
    """a line of the script output for the log: no keys, no long tokens, short"""
    s = re.sub(r"sk-ant-[A-Za-z0-9_-]+", "sk-ant-•••", str(s or ""))
    s = re.sub(r"[A-Za-z0-9_-]{32,}", "•••", s)
    s = re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", s)
    return s.strip()[:160]


def pc_inst_path(out):
    """the path of claude the script names in its output (e.g. «Location: ~/.local/bin/claude»), "" if none is there"""
    h = dk_home()
    for m in re.finditer(r"(~|/)[A-Za-z0-9._/+-]*/claude(?![A-Za-z0-9._-])", out or ""):
        p = m.group(0)
        p = os.path.join(h, p[2:]) if p.startswith("~/") else p
        if os.path.isfile(p) and os.access(p, os.X_OK):
            return p
    return ""


def _pc_inst_fetch():
    """-> (script bytes or None, English reason)"""
    import ssl
    import urllib.request
    import urllib.error
    url = pc_inst_url()
    try:
        rq = urllib.request.Request(url, headers={"User-Agent": "MoveEye/" + APP_VERSION})
        ctx = ssl.create_default_context()                            # certificate and host name checked
        with urllib.request.urlopen(rq, timeout=60, context=ctx) as r:
            data = r.read(PC_INST_MAX + 1)
    except urllib.error.HTTPError as e:
        return None, "claude.ai did not deliver the installation script - try again later."
    except ssl.SSLError:
        return None, "The certificate of claude.ai could not be checked - nothing was run."
    except (urllib.error.URLError, OSError, ValueError) as e:
        if isinstance(getattr(e, "reason", None), ssl.SSLError):
            return None, "The certificate of claude.ai could not be checked - nothing was run."
        return None, "No internet or claude.ai not reachable - try again later."
    if len(data) > PC_INST_MAX:
        return None, "The download is too big for the installation script - nothing was run."
    if not data.startswith(b"#!"):
        return None, "The download is not a script - nothing was run."
    return data, ""


def _pc_inst_work():
    I = PC["inst"]
    t0 = time.time()
    tmp, out, rc, why, ok_ = "", "", 1, "", False
    try:
        I["step"] = "download"
        data, why = _pc_inst_fetch()
        if data is not None:
            import tempfile
            tmp = tempfile.mkdtemp(prefix="mw-claude-install-")
            os.chmod(tmp, 0o700)
            sp = os.path.join(tmp, "install.sh")
            with open(sp, "wb") as f:
                f.write(data)
            lp = os.path.join(tmp, "out.txt")
            I["step"] = "run"
            env = {k: v for k, v in os.environ.items() if not re.search(r"KEY|TOKEN|SECRET|PASS", k, re.I)}
            env.update(HOME=dk_home(), NO_COLOR="1", TERM="dumb")
            with open(lp, "wb") as lf:
                pr = subprocess.Popen(["bash", sp], cwd=dk_home(), env=env, stdin=subprocess.DEVNULL, stdout=lf, stderr=subprocess.STDOUT,
                                      start_new_session=True)
                left = PC_INST_S - (time.time() - t0)
                try:
                    rc = pr.wait(timeout=max(5.0, left))
                except subprocess.TimeoutExpired:
                    rc = 124
                    for sg in (_pcsig.SIGTERM, _pcsig.SIGKILL):
                        try:
                            os.killpg(pr.pid, sg)
                        except OSError:
                            pass
                        try:
                            pr.wait(timeout=10)
                            break
                        except subprocess.TimeoutExpired:
                            pass
            with open(lp, "rb") as f:
                out = f.read(200000).decode("utf-8", "replace")
            ib = pc_inst_path(out)
            if ib:
                PC["inst_bin"] = ib
            with PC["lock"]:
                PC["cli"].clear()
                PC.pop("login", None)
            low = out.lower()
            c = pc_claude()
            if rc == 0 and c:
                ok_ = True
            elif rc == 124:
                why = "The installation took longer than 10 minutes - stopped."
            elif "no space left" in low or "disk full" in low:
                why = "Not enough free space (at least 500 MB needed)."
            elif re.search(r"could not resolve|curl: \((6|7|28|35|56)\)|network is unreachable|temporary failure", low):
                why = "No internet or claude.ai not reachable - try again later."
            elif rc == 0:
                why = "The installation script ran, but claude is not found."
            else:
                why = "The installation script reported an error - see the log."
    except Exception as e:
        why = "The installation script reported an error - see the log."
        out = out or e.__class__.__name__
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)
    secs = int(time.time() - t0)
    tail = " | ".join(pc_scrub(x) for x in (out or "").strip().splitlines()[-3:] if x.strip())[:400]
    if ok_:
        c = pc_claude()
        v = pc_version() or "?"
        pc_api_sync(c)                                             # our shortcut: exactly this claude, the key stays
        log_event("sys", "Claude Code: installed with the official script (version %s, %s, %d s, by the administrator)" % (v, c, secs))
        I.update(state="done", step="", t_end=time.time())
        api = pc_short_ok() and pc_api_target() == os.path.realpath(c)
        PC.update(msg="Claude Code installed (version {v}) - {p}. The shortcut claude-api uses it." if api else "Claude Code installed (version {v}) - {p}",
                  err="", fmt={"v": v, "p": c.replace(dk_home(), "~", 1)})
    else:
        log_event("sys", "Claude Code: installation failed: %s (exit %s, %d s)%s" % (why, rc, secs, (" - " + tail) if tail else ""))
        I.update(state="failed", step="", t_end=time.time())
        PC.update(msg="", err=why, fmt={})
    return ok_


def pc_api_target():
    """the claude the shortcut claude-api would start (like its own lookup: PATH, ~/.local/bin, the fallback in it), "" if none"""
    P = pc_paths()
    try:
        txt = open(P["bin"], encoding="utf-8").read(8000)
    except (OSError, UnicodeDecodeError):
        return ""
    m = re.search(r'^MW_CLAUDE="(/[^"]+)"$', txt, re.M)
    c = m.group(1) if m and _pc_exe(m.group(1)) else ""
    if not c:
        tp = os.environ.get("MW_TEST_CLAUDE_PATH")
        c = shutil.which("claude", path=tp if tp else os.environ.get("PATH") or "") or ""
    if not c:
        c = next((os.path.join(d, "claude") for d in pc_home_dirs() if _pc_exe(os.path.join(d, "claude"))), "")
    return os.path.realpath(c) if c else ""


def pc_api_sync(c=None):
    """our shortcut claude-api always starts exactly the claude MoveEye uses (rewritten when it points elsewhere; the key stays)"""
    c = pc_claude() if c is None else c
    if not c or not pc_short_ok() or not re.match(r"^/[A-Za-z0-9._/+-]+$", c):
        return False
    try:
        if ('\nMW_CLAUDE="%s"\n' % c) in open(pc_paths()["bin"], encoding="utf-8").read(8000):
            return False
    except (OSError, UnicodeDecodeError):
        return False
    try:
        _pc_write(pc_paths()["bin"], pc_script(c), 0o755)
        return True
    except OSError:
        return False


def pc_install(confirm=False, wait=False):
    """«⬇ Install Claude Code»: -> (started, English message / reason)"""
    if confirm is not True:
        return False, "Please confirm first."
    with PC["lock"]:
        why = pc_inst_why()
        if why:
            return False, why
        PC["inst"] = {"state": "running", "step": "", "t0": time.time()}
        PC.update(msg="", err="")
    log_event("sys", "Claude Code: installation started (official script %s, user %s, by the administrator)" % (pc_inst_url(), pc_user()))
    if wait:
        _pc_inst_work()
    else:
        threading.Thread(target=_pc_inst_work, daemon=True, name="pi-claude-install").start()
    return True, "Installing Claude Code …"


# ---- tasks: what is on GitHub -------------------------------------------------------------------------------------------------------
def _pa_file():
    return os.path.join(DATA_DIR, "pi_auftraege.json")


def pa_mem():
    try:
        with open(_pa_file(), encoding="utf-8") as f:
            d = json.load(f)
        if isinstance(d, dict):
            d.setdefault("tasks", {})
            return d
    except (OSError, ValueError) as _qe:
        log_quiet("settings.pi_claude_load", _qe, gone_ok=True)
    return {"tasks": {}}


def pa_mem_put(d):
    try:
        os.makedirs(DATA_DIR, exist_ok=True)
        _pc_write(_pa_file(), json.dumps(d, ensure_ascii=False), 0o600)
    except OSError as _qe:
        log_quiet("settings.pi_claude_save", _qe)


def pa_task_set(name, **kw):
    with PC["lock"]:
        d = pa_mem()
        t = d["tasks"].setdefault(name, {})
        t.update(kw)
        pa_mem_put(d)
        return dict(t)


def _pa_get(path):
    """(status, json) of a GET on the GitHub API - with the key of the developer copy if there is one, otherwise without"""
    import urllib.request as _ur, urllib.error as _ue
    tok = str(CFG.get("devcopy_gh_token") or "").strip()
    h = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "MoveEye"}
    if tok:
        h["Authorization"] = "Bearer " + tok
    try:
        with _ur.urlopen(_ur.Request(dk_gh_api() + path, headers=h), timeout=DK_API_S) as r:
            raw = r.read()
            return r.status, (json.loads(raw) if raw else {})
    except _ue.HTTPError as e:
        return e.code, {}
    except Exception:
        return 0, {}


def pa_parse(name, text):
    """the fields of auftrag.md: title, budget (USD, default 1, at most 10), from, files"""
    t = str(text or "")
    m = re.search(r"^#\s*(?:Auftrag\s*:\s*)?(.+)$", t, re.M)
    title = " ".join((m.group(1) if m else name).split())[:120] or name
    m = re.search(r"\*\*Budget[^*]*\*\*\s*:?\s*(?:USD|\$)?\s*\$?\s*([0-9]+(?:[.,][0-9]+)?)", t, re.I)
    try:
        b = float(m.group(1).replace(",", ".")) if m else PA_DEF_BUDGET
    except ValueError:
        b = PA_DEF_BUDGET
    b = PA_DEF_BUDGET if b <= 0 else min(PA_MAX_BUDGET, b)
    m = re.search(r"\*\*Von[^*]*\*\*\s*:?\s*(.+)$", t, re.M | re.I)
    von = " ".join(m.group(1).split())[:80] if m else "?"
    m = re.search(r"\*\*Dateien[^*]*\*\*\s*:?\s*(.+)$", t, re.M | re.I)
    fl = " ".join(m.group(1).split())[:200] if m else ""
    m = re.search(r"\*\*Pausiert[^*]*\*\*\s*:?\s*(.+)$", t, re.M | re.I)
    pz = " ".join(m.group(1).split())[:120] if m else ""
    paused = bool(re.match(r"(ja|yes|oui|sì|si|gea)\b", pz, re.I))
    m = re.search(r"\*\*Nach\s*:?\s*\*\*\s*:?\s*(.+)$", t, re.M | re.I)     # «- **Nach:** a, b»: starts only when a and b are done
    nach = []
    for x in re.split(r"[,;\s]+", re.sub(r"\([^)]*\)", " ", m.group(1).split("<")[0]) if m else ""):    # «<…>» of the template: a hint, no name
        x = x.strip().strip("`«»\"'*").rstrip("/")
        x = x[len(PA_DIR) + 1:] if x.startswith(PA_DIR + "/") else x
        if x and x.lower() not in ("keiner", "keine", "nichts", "none", "nein", "no", "-", "–") and PA_NAME.match(x) and x != name and x not in nach:
            nach.append(x)
    m = re.search(r"\*\*(?:Zeitlimit|Time limit)[^*]*\*\*\s*:?\s*([0-9]+(?:[.,][0-9]+)?)", t, re.I)    # «- **Zeitlimit Min.:** 90»
    try:
        mins = pa_mins({"mins": float(m.group(1).replace(",", "."))}) if m else PA_RUN_S / 60.0
    except ValueError:
        mins = PA_RUN_S / 60.0
    return {"title": title, "budget": round(b, 2), "von": von, "files": fl, "paused": pz if paused else "", "nach": nach[:8], "mins": int(mins)}


def pa_mins(t):
    """the time limit of a task in minutes: its «Zeitlimit Min.» (10 ... 240), without it (or older tasks) 120"""
    try:
        m = float((t or {}).get("mins") or 0)
    except (TypeError, ValueError):
        m = 0.0
    return int(round(max(PA_MIN_RUN_M, min(PA_MAX_RUN_M, m)))) if m > 0 else int(PA_RUN_S / 60)


def pa_push(text):
    try:
        return dk_push(text)
    except Exception:
        return False


def pa_senders():
    """the allowed senders of tasks (device setting pa_senders, P4): names, e-mails or GitHub logins, lower case"""
    return [x for x in (s.strip().lower() for s in re.split(r"[\n,;]+", str(CFG.get("pa_senders") or ""))) if x]


def pa_senders_set(text):
    """«Save senders» (administrator): one entry per line (or comma), at most 50 entries of at most 120 characters"""
    lst = list(dict.fromkeys(x for x in (s.strip() for s in re.split(r"[\n,;]+", str(text or ""))) if x))
    if len(lst) > 50 or any(len(x) > 120 for x in lst):
        return False, "At most 50 senders of at most 120 characters each.", 0
    CFG["pa_senders"] = "\n".join(lst)
    save_settings()
    with PC["lock"]:
        d = pa_mem()
        d["senders_t"] = int(time.time())                        # chosen by hand: never derived again by itself
        for t in d["tasks"].values():
            if t.get("state") == "new":
                t.pop("origin_ok", None)                         # checked again on the next look
        pa_mem_put(d)
    log_event("sys", "Claude Code: allowed senders of tasks changed by the administrator (%d)" % len(lst))
    return True, "Allowed senders saved: {k} - open tasks are checked again on the next look (🔄 Check now).", len(lst)


def _pa_commit_who(c):
    """(name, keys) of one commit of the GitHub API: keys = author name, author e-mail and GitHub login, lower case"""
    cm = (c or {}).get("commit") if isinstance(c, dict) else {}
    au = (cm or {}).get("author") or {}
    login = (((c or {}).get("author") or {}) if isinstance(c, dict) else {}).get("login") or ""
    keys = {str(x).strip().lower() for x in (au.get("name"), au.get("email"), login) if x and str(x).strip()}
    return str(au.get("name") or login or "?").strip()[:60], keys


def pa_senders_init():
    """factory setting (once, while the list is empty and was never set by hand): the authors of the commits of auftraege/erledigt/
    on main - the tasks taken over so far. Only finished tasks count: a new task never makes its own sender allowed."""
    if pa_senders() or pa_mem().get("senders_t"):
        return
    c, lst = _pa_get("/repos/%s/commits?path=%s/erledigt&sha=main&per_page=100" % (DK_REPO, PA_DIR))
    if c != 200 or not isinstance(lst, list):
        return                                                   # GitHub did not answer: next look
    out = []
    for cm in lst:
        au = ((cm or {}).get("commit") or {}).get("author") or {} if isinstance(cm, dict) else {}
        x = str(au.get("email") or au.get("name") or "").strip()
        if x and x.lower() not in [o.lower() for o in out]:
            out.append(x)
    if not out:
        return
    CFG["pa_senders"] = "\n".join(out[:50])
    save_settings()
    with PC["lock"]:
        d = pa_mem()
        d["senders_t"] = int(time.time())
        pa_mem_put(d)
    log_event("sys", "Claude Code: allowed senders of tasks derived from the finished tasks (%d)" % len(out[:50]))


def pa_origin(name):
    """Herkunft (P4): who changed auftraege/<name>/auftrag.md last on main -> {"ok", "who", "err"}; ok only for an allowed sender"""
    c, lst = _pa_get("/repos/%s/commits?path=%s/%s/auftrag.md&sha=main&per_page=1" % (DK_REPO, PA_DIR, name))
    if c != 200 or not isinstance(lst, list) or not lst:
        return {"ok": False, "who": "?", "err": "GitHub did not answer"}
    who, keys = _pa_commit_who(lst[0])
    return {"ok": bool(keys & set(pa_senders())), "who": who, "err": ""}


def _pa_seen_cap(s):
    while len(s) > PA_SEEN_MAX:                                      # the oldest first (a dict keeps its order, JSON too)
        s.pop(next(iter(s)))
    return s


def pa_seen_add(name, sha):
    """remember a task folder for good (name -> sha), also after the list was trimmed"""
    with PC["lock"]:
        d = pa_mem()
        s = d.get("seen") if isinstance(d.get("seen"), dict) else {}
        s.pop(name, None)
        s[name] = str(sha or "")
        d["seen"] = _pa_seen_cap(s)
        pa_mem_put(d)


def pa_trim(d):
    """only the newest PA_KEEP_DONE finished tasks stay in the list - every task that ever left «new» stays in «seen» (before
    07.12.2026 a trimmed task came back as «new» on the next check and «accept tasks myself» ran it again)"""
    s = d.get("seen") if isinstance(d.get("seen"), dict) else {}
    for n, t in d["tasks"].items():
        if n not in s and PA_NAME.match(n):
            s[n] = str(t.get("sha") or "")
    done = sorted((n for n, t in d["tasks"].items() if t.get("state") in ("done", "failed", "cancelled", "declined")),
                  key=lambda n: -float(d["tasks"][n].get("t_end") or d["tasks"][n].get("t_seen") or 0))
    for n in done[PA_KEEP_DONE:]:
        d["tasks"].pop(n, None)
    d["seen"] = _pa_seen_cap(s)
    return d


def _pa_poll_work():
    try:
        c, lst = _pa_get("/repos/%s/contents/%s?ref=main" % (DK_REPO, PA_DIR))
        if c == 404:
            lst = []
        elif c != 200 or not isinstance(lst, list):
            PC.update(err="GitHub not reachable - try again later.", msg="", fmt={})
            log_event("sys", "Claude Code tasks: GitHub HTTP %d" % c)
            return
        seen, new, refs, erl = set(), [], {}, None
        pa_senders_init()                                            # Herkunft (P4): the allowed senders, once from the finished tasks
        for e in sorted(lst, key=lambda x: str(x.get("name") or "")):
            n = str(e.get("name") or "")
            if e.get("type") != "dir" or n in PA_SKIP or not PA_NAME.match(n):
                continue
            seen.add(n)
            mem = pa_mem()
            have = mem["tasks"].get(n) or {}
            if not have and n in (mem.get("seen") or {}):
                continue                                             # known before (the list was trimmed): never «new» again
            if have.get("sha") == e.get("sha") and have.get("text") and "origin_ok" in have and not have.get("origin_err"):
                continue                                             # (Herkunft not checked yet / GitHub did not answer: again)
            if have and have.get("state") not in (None, "new"):
                continue                                             # declined / started / done: never again by itself
            if not have:                                             # unknown here: done before this Pi remembered it?
                if erl is None:
                    erl = _pa_erledigt()
                old = _pa_subs(n, refs, strict=False)
                if erl is None or not refs.get("ok"):
                    continue                                         # GitHub did not answer: not «new» on a guess, next check
                if n in erl or old:
                    pa_seen_add(n, e.get("sha"))
                    log_event("sys", "Claude Code: task «%s» was done before (%s) - not new again («↻ Start again» only by hand)"
                              % (n, "einsendung/" + old[0] if old else PA_DIR + "/erledigt"))
                    continue
            c2, j = _pa_get("/repos/%s/contents/%s/%s/auftrag.md?ref=main" % (DK_REPO, PA_DIR, n))
            if c2 != 200 or not isinstance(j, dict) or not j.get("content"):
                continue
            import base64
            try:
                text = base64.b64decode(j["content"]).decode("utf-8", "replace")[:20000]
            except (ValueError, TypeError):
                continue
            f = pa_parse(n, text)
            o = pa_origin(n)                                         # Herkunft: the last commit of auftrag.md on main (P4)
            pa_task_set(n, state="new", sha=e.get("sha"), text=text, t_seen=have.get("t_seen") or int(time.time()),
                        origin_ok=o["ok"], origin=o["who"], origin_err=o["err"], **f)
            pa_seen_add(n, e.get("sha"))
            if not o["ok"]:
                log_event("sys", "Claude Code: task «%s»: origin %s (%s) - waits for «Start anyway»" % (n, "not checked" if o["err"] else "unknown", o["who"]))
            if not have.get("pushed") or (not o["ok"] and not o["err"] and not have.get("pushed_origin")):
                new.append((n, dict(f, origin_ok=o["ok"], origin=o["who"], origin_err=o["err"])))
        with PC["lock"]:
            d = pa_mem()
            for n in [n for n, t in d["tasks"].items() if t.get("state") == "new" and n not in seen]:
                d["tasks"].pop(n, None)                              # removed on GitHub before anybody started it
                (d.get("seen") or {}).pop(n, None)                   # (put back later: new again)
            for n, t in d["tasks"].items():                          # finished and its folder moved to erledigt/ (e.g. a newer run «-b»):
                if t.get("state") in PA_ENDED and not t.get("hid") and n not in seen:
                    t["hid"] = "moved"                               # hidden at once (owner 07.12.2026, «done» too: 09.12.2026); stays in «seen»
            pa_trim(d)
            pa_mem_put(d)
        pa_hide_remote_done()                                        # not finished here, but done on GitHub (owner 09.12.2026)
        L = cur_lang()
        au = pa_auto()
        for n, f in new:
            if not f.get("origin_ok") and not f.get("origin_err"):
                pa_push(trf("⚠ New task «{t}» from an unknown sender ({w}) - does not start by itself. Settings → System & updates → Developer copy: «Origin unknown – ▶ Start anyway» or Decline.", L,
                            t=f["title"], w=f.get("origin") or "?"))
                pa_task_set(n, pushed=True, pushed_origin=True)
                log_event("sys", "Claude Code: new task «%s» on GitHub (%s) - origin unknown" % (n, f["title"][:60]))
                continue
            if au["on"] and not f.get("paused"):
                pa_push(trf("New task for Claude Code: «{t}» (budget ${b}) - starts by itself when the protection is off and there is no alarm.", L,
                            t=f["title"], b="%.2f" % f["budget"]))
            else:
                pa_push(trf("New task for Claude Code: «{t}» (budget ${b}) - Settings → System & updates → Developer copy: ▶ Start or Decline.", L,
                            t=f["title"], b="%.2f" % f["budget"]))
            pa_task_set(n, pushed=True)
            log_event("sys", "Claude Code: new task «%s» on GitHub (%s)" % (n, f["title"][:60]))
        miss = sorted({x for t in pa_mem()["tasks"].values() if t.get("state") == "new" for x in pa_deps_missing(t)})
        if miss:                                                     # «Nach:»: done elsewhere (or before this Pi knew it)?
            refs = {}
            got = [x for x in miss[:10] if _pa_remote_done(x, refs)]
            if got:
                with PC["lock"]:
                    d = pa_mem()
                    d["remote_fertig"] = (list(d.get("remote_fertig") or []) + got)[-500:]
                    pa_mem_put(d)
                log_event("sys", "Claude Code: done on GitHub (for «Nach:»): " + ", ".join(got))
        nopen =len([1 for t in pa_mem()["tasks"].values() if t.get("state") == "new"])
        PC.update(poll_ok=time.time(), err="", msg="Checked: {n} open tasks.", fmt={"n": nopen})
    except Exception as e:
        log_event("sys", "Claude Code tasks: " + e.__class__.__name__)
        PC.update(err="GitHub not reachable - try again later.", msg="", fmt={})
    finally:
        PC["polling"] = False


def pa_poll(force=False, wait=False, now=None):
    """look for new tasks: at most every 15 min (force: «Check now», at most once a minute); only with a developer copy"""
    now = time.time() if now is None else now
    if dk_platform():
        return False, dk_platform()
    if PC["polling"]:
        return False, ""
    path, why = dk_check_dir()
    if why or not os.path.isdir(os.path.join(path, ".git")):
        return False, why or "There is no copy in this folder yet - «Create developer copy» first."
    if force:
        if now - PC["poll_manual"] < PA_MANUAL_S:
            return False, "Too many checks - wait a minute."
        PC["poll_manual"] = now
    elif now - PC["poll_t"] < PA_POLL_S or (STATE.get("net") or {}).get("online") is False:
        return False, ""
    PC.update(polling=True, poll_t=now)
    if wait:
        _pa_poll_work()
    else:
        threading.Thread(target=_pa_poll_work, daemon=True, name="pi-claude-poll").start()
    return True, ""


def _pa_poll_loop():
    try:
        first = float(os.environ.get("MW_TEST_PA_FIRST") or PA_FIRST_S)
    except ValueError:
        first = PA_FIRST_S
    time.sleep(first)
    while True:
        try:
            pa_poll()
        except Exception as e:
            log_event("sys", "Claude Code tasks: " + e.__class__.__name__)
        try:
            pa_auto_tick()
        except Exception as e:
            log_event("sys", "Claude Code tasks (automatically): " + e.__class__.__name__)
        time.sleep(float(os.environ.get("MW_TEST_PA_LOOP_S") or 30))


# ---- tasks: start, wait, run ----------------------------------------------------------------------------------------------------------
def pa_update_wait():
    """"" or why the automatic update waits: tasks are running - all work folders (each at most its time limit + the time it
    was held + 15 min for the submission)"""
    mem, now, names = pa_mem()["tasks"], time.time(), []
    for n, R in list(PC["runs"].items()):
        t = mem.get(n) or {}
        t0 = float(t.get("t_run") or t.get("t_start") or 0)
        if t0 and now - t0 > pa_mins(t) * 60.0 + 900 + float(R.get("held_s") or 0) + (now - R["held_t"] if R.get("held") and R.get("held_t") else 0):
            continue
        names.append(n)
    return "a Claude Code task is running («%s»)" % "», «".join(names) if names else ""


def pa_ready():
    """"" = may work now, otherwise the English reason to wait (06.12.2026: the protection no longer stops a task - while it is
    on only one runs, throttled; an alarm holds all)"""
    if not dk_quiet():
        return "an alarm is going on"
    return ""


# ---- several tasks at once (owner 06.12.2026): places, work folders, throttle -----------------------------------------------------------
def pa_par():
    """«Tasks at the same time» 1-4 (default 2; administrator; in pi_auftraege.json like «accept tasks myself»)"""
    try:
        n = int(pa_mem().get("par") or PA_PAR_DEF)
    except (TypeError, ValueError):
        n = PA_PAR_DEF
    return max(1, min(PA_PAR_MAX, n))


def pa_par_set(n):
    try:
        n = int(n)
    except (TypeError, ValueError):
        return False, "?"
    if not 1 <= n <= PA_PAR_MAX:
        return False, "?"
    with PC["lock"]:
        d = pa_mem()
        d["par"] = n
        pa_mem_put(d)
    log_event("sys", "Claude Code: tasks at the same time %d (by the administrator)" % n)
    return True, "Tasks at the same time: {n}."


def pa_limit():
    """how many may work now: 1 while the protection is on (throttled, the detection comes first), else the setting"""
    return 1 if CFG.get("armed") else pa_par()


def pa_full():
    return len(PC["runs"]) >= pa_par()


def pa_busy_msg():
    return "Another task is running." if pa_par() == 1 else "No free place: {n} tasks run already (tasks at the same time)."


def _pa_take_slot(name):
    """a place to work: at most pa_limit() runs hold one (a held run keeps its place)"""
    with PC["lock"]:
        R = PC["runs"].get(name)
        if R is None:
            return False
        if R.get("slot"):
            return True
        if len([1 for v in PC["runs"].values() if v.get("slot")]) >= pa_limit():
            return False
        R.update(slot=True, t_slot=time.time())
        return True


def pa_oldest():
    """the run that keeps working while the protection is on: the one with the oldest place"""
    with PC["lock"]:
        r = sorted((float(v.get("t_slot") or 0), n) for n, v in PC["runs"].items() if v.get("slot") and v.get("proc") is not None)
    return r[0][1] if r else ""


def pa_want(name):
    """"" = this run may work; "alarm" / "protection" = hold it (SIGSTOP) - detection and alarm always come first"""
    if not dk_quiet():
        return "alarm"
    if CFG.get("armed") and pa_oldest() not in ("", name):
        return "protection"
    return ""


def pa_deps_missing(t):
    """the tasks of «Nach:» that are not done yet (done = a submission with «Ergebnis: fertig», here or seen on GitHub)"""
    t = t or {}
    nach = [x for x in (t.get("nach") if isinstance(t.get("nach"), list) else []) if isinstance(x, str)]
    for x in pa_parse("", t.get("text") or "")["nach"]:           # always from the text too: a state written by an older version
        if x not in nach:                                            # (4.43.1 knew no «Nach:») or parsed before an update
            nach.append(x)
    d = pa_mem()
    # «remote_done» of 4.44.x is not used: it was found with a check that also counted «**Ergebnis:** fertig» in the report text
    done = set(d.get("done_names") or []) | set(d.get("remote_fertig") or [])
    return [x for x in nach if x not in done and (d["tasks"].get(x) or {}).get("state") != "done"]


def _pa_b64(j):
    import base64
    try:
        return base64.b64decode(j["content"]).decode("utf-8", "replace") if isinstance(j, dict) and j.get("content") else ""
    except (ValueError, TypeError):
        return ""


def _pa_refs(refs):
    """the folders of all branches einsendung/… on GitHub, fetched once per check (refs["ok"]: GitHub answered)"""
    if "l" not in refs:
        c, lst = _pa_get("/repos/%s/git/matching-refs/heads/einsendung/" % DK_REPO)
        pre = "refs/heads/einsendung/"
        refs["ok"] = c == 200 and isinstance(lst, list)
        refs["l"] = [str((e or {}).get("ref") or "")[len(pre):] for e in (lst if refs["ok"] else []) if str((e or {}).get("ref") or "").startswith(pre)]
    return refs["l"]


def _pa_notiz_of(folder, refs):
    """notiz.md of the submission einsendung/<folder> (None: not readable)"""
    nz = refs.setdefault("n", {})
    if folder not in nz:
        c, j = _pa_get("/repos/%s/contents/eingang/%s/notiz.md?ref=einsendung/%s" % (DK_REPO, folder, folder))
        nz[folder] = _pa_b64(j) if c == 200 else None
    return nz[folder]


def pa_notiz_head(nz):
    """the head of a notiz.md (up to the first «## …»): only there «Ergebnis» counts, never in the report of Claude below"""
    return re.split(r"\n##\s", str(nz or ""), maxsplit=1)[0]


def _pa_subs(name, refs, strict=True):
    """the submissions of one task: einsendung/<date>_auftrag-<name>[-<k>]. «x-2» can be the second submission of «x» or the
    task «x-2»: with a «-<k>» ending (or a name that ends like that) only when notiz.md says «# Einsendung: auftrag-<name>».
    strict=False (is it known?): a notiz that cannot be read counts (the safe side: not «new» again)"""
    pat = re.compile(r"^\d{4}-\d{2}-\d{2}_auftrag-%s(-\d)?$" % re.escape(name))
    head = re.compile(r"^#\s*Einsendung:\s*auftrag-%s\s*$" % re.escape(name))
    out = []
    for f in reversed(_pa_refs(refs)[-3000:]):
        m = pat.match(f)
        if not m:
            continue
        if strict or m.group(1) or re.search(r"-\d$", name):
            nz = _pa_notiz_of(f, refs)
            if nz is None:
                if strict:
                    continue
            elif not head.match((nz.splitlines() or [""])[0]):
                continue
        out.append(f)
    return out


def _pa_erledigt():
    """the folders in auftraege/erledigt/ on main (a set; None: GitHub did not answer)"""
    c, lst = _pa_get("/repos/%s/contents/%s/erledigt?ref=main" % (DK_REPO, PA_DIR))
    if c == 404:
        return set()
    if c != 200 or not isinstance(lst, list):
        return None
    return {str((e or {}).get("name") or "") for e in lst if (e or {}).get("type") == "dir"}


def pa_fertig_erledigt(text):
    """auftraege/erledigt/<name>/auftrag.md: the LAST «## Ergebnis (MoveEye)» says «- fertig» (the text of the task before it can
    quote such a line)"""
    parts = re.split(r"^## Ergebnis \(MoveEye\)\s*$", str(text or ""), flags=re.M)
    return len(parts) > 1 and bool(re.match(r"\s*- fertig\b", parts[-1]))


def pa_fertig_notiz(nz):
    """notiz.md of a submission: «- **Ergebnis:** fertig» in its head (not «nicht fertig», not in the report below)"""
    return bool(re.search(r"^- \*\*Ergebnis:\*\*\s*fertig\s*$", pa_notiz_head(nz), re.M))


def _pa_remote_done(name, refs):
    """«Nach:» on GitHub: auftraege/erledigt/<name>/auftrag.md on main ends with «fertig», or a submission einsendung/<date>_auftrag-<name>
    of THIS task has «Ergebnis: fertig» in the head of its notiz.md (refs: the einsendung branches, fetched once per check)"""
    c, j = _pa_get("/repos/%s/contents/%s/erledigt/%s/auftrag.md?ref=main" % (DK_REPO, PA_DIR, name))
    if c == 200 and pa_fertig_erledigt(_pa_b64(j)):
        return True
    return any(pa_fertig_notiz(_pa_notiz_of(f, refs)) for f in _pa_subs(name, refs, strict=True))


def _pa_git_free(name, wait_s=300.0):
    """our own short git steps in the copy (fetch, worktree add / remove, branch): one at a time, never during the owner's"""
    t0 = time.time()
    while True:
        with DK["lock"]:
            if not DK["busy"] and not DK["rbusy"]:
                DK.update(busy="task")
                PC["gitown"] = name
                return True
        if time.time() - t0 > wait_s:
            return False
        time.sleep(0.3)


def _pa_git_done(name):
    with DK["lock"]:
        if DK.get("busy") == "task" and PC.get("gitown") == name:
            DK["busy"] = ""
            PC["gitown"] = ""


def _pa_ident(path):
    return [] if dk_run(["config", "user.email"], path)[0] == 0 else ["-c", "user.name=MoveEye", "-c", "user.email=moveeye@localhost"]


PA_GIT_NAME = "MoveEye Pi-Claude"                # «roboter-stimme» 08.12.2026: git commit failed - no name; «git -c …» needs an approval
PA_GIT_MAIL = "pi-claude@moveeye.invalid"        # never a real address (.invalid: RFC 2606)


def pa_git_ident(path):
    """git commit must work for Claude Code without «git -c» / «git config» (both need an approval nobody can give): when the copy
    (or the global config) has no user.name / user.email, write them into the copy's OWN config (--local, shared by the work
    folders of the tasks) - never the global one, never the owner's name. -> True when a name is there afterwards"""
    if not path or not os.path.isdir(path):
        return False
    ok_ = True
    for k, v in (("user.name", PA_GIT_NAME), ("user.email", PA_GIT_MAIL)):
        rc, o = dk_run(["config", k], path)
        if rc == 0 and o.strip():
            continue
        if dk_run(["config", "--local", k, v], path)[0] != 0:
            ok_ = False
        else:
            log_event("sys", "Claude Code: git %s set for the developer copy (%s)" % (k, v))
    return ok_


def pa_wt_path(name, path=None):
    """the work folder of one task: next to the developer copy, …/auftraege-arbeit/<name> (never inside the copy)"""
    path = path or dk_check_dir()[0]
    if not path or not PA_NAME.match(str(name or "")):
        return ""
    base = os.path.join(os.path.dirname(path.rstrip(os.sep)), PA_WT_DIR)
    return "" if _dk_inside(base, path) or _dk_inside(path, base) else os.path.join(base, name)


def _pa_wt_mine(path, wt):
    rc, o = dk_run(["worktree", "list", "--porcelain"], path)
    real = os.path.realpath(wt)
    return rc == 0 and any(ln[9:] in (wt, real) for ln in o.splitlines() if ln.startswith("worktree "))


def pa_wt_remove(path, wt, name):
    """git worktree remove - only this one folder, only when it is a work folder of the copy (never a wildcard)"""
    if not wt or wt != pa_wt_path(name, path):
        return False
    if not _pa_wt_mine(path, wt):
        if os.path.exists(wt):
            log_event("sys", "Claude Code: task «%s»: %s is not a work folder of the copy - not removed" % (name, wt))
            return False
        return True
    rc, o = dk_run(["worktree", "remove", wt], path)
    if rc != 0:
        rc2, st = dk_run(["status", "--porcelain"], wt)
        if rc2 == 0 and not st.strip():                            # only ignored files are left (__pycache__ …): nothing is lost
            rc, o = dk_run(["worktree", "remove", "--force", wt], path)
    if rc != 0:
        log_event("sys", "Claude Code: task «%s»: work folder not removed (%s)" % (name, o[-120:]))
    return rc == 0


def pa_wt_add(path, name, branch, start):
    """git worktree add -b <branch> <folder> <start> -> (folder, "") or ("", English reason)"""
    wt = pa_wt_path(name, path)
    if not wt:
        return "", "The work folder of the task could not be made - see the log."
    if os.path.exists(wt):
        pa_wt_park(path, wt, name, tag="alt")                     # left over from before: saved in its branch, then away
        if os.path.exists(wt):
            return "", "The work folder of the task could not be made - see the log."
    rc, o = dk_run(["ls-tree", "-r", "-l", start], path)
    need = sum(int(ln.split()[3]) for ln in o.splitlines() if len(ln.split()) > 4 and ln.split()[3].isdigit()) if rc == 0 else 0
    if dk_free(os.path.dirname(wt)) - need < dk_min_free():
        return "", "Not enough free space for a work folder of the task."
    try:
        os.makedirs(os.path.dirname(wt), exist_ok=True)
    except OSError:
        return "", "The work folder of the task could not be made - see the log."
    gone = ["-f"] if _pa_wt_mine(path, wt) else []                   # registered, but the folder is gone (deleted by hand)
    rc, o = dk_run(["worktree", "add", "-q"] + gone + ["-b", branch, wt, start], path, DK_FETCH_S)
    if rc != 0:
        log_event("sys", "Claude Code: task «%s»: git worktree add failed (%s)" % (name, o[-160:]))
        return "", "The work folder of the task could not be made - see the log."
    pa_git_ident(wt)                                                # «git commit» works in the run without a question
    return wt, ""


def pa_wt_park(path, wt, name, tag=""):
    """everything of the run into its branch (commit), then the work folder away -> the branch ("" when there is none)"""
    if not os.path.exists(wt) or wt != pa_wt_path(name, path) or not _pa_wt_mine(path, wt):
        return ""                                                  # git only in our own work folder (never a repository above it)
    if dk_run(["rev-parse", "-q", "--verify", "MERGE_HEAD"], wt)[0] == 0:
        dk_run(["merge", "--abort"], wt)
        log_event("sys", "Claude Code: task «%s» left a merge unfinished - stopped (git merge --abort)" % name)
    rc, br = dk_run(["rev-parse", "--abbrev-ref", "HEAD"], wt)
    br = br.strip() if rc == 0 else ""
    if br in ("", "HEAD"):                                         # Claude left a detached HEAD: keep its commits in a branch
        br = "auftrag-%s-%s-los" % (name, time.strftime("%Y%m%d-%H%M%S"))
        if dk_run(["switch", "-c", br], wt)[0] != 0:
            br = ""
    rc, st = dk_run(["status", "--porcelain"], wt)
    if rc == 0 and st.strip():
        dk_run(["add", "-A"], wt)
        dk_run(_pa_ident(wt) + ["commit", "-q", "--no-verify", "-m", "Auftrag %s (Claude Code auf dem Pi, MoveEye %s)" % (name, APP_VERSION)], wt)
    rc, st = dk_run(["status", "--porcelain"], wt)
    if rc == 0 and not st.strip() and br:
        pa_wt_remove(path, wt, name)
    else:
        log_event("sys", "Claude Code: task «%s»: not everything saved - the work folder stays (%s)" % (name, wt))
    if tag and br and not os.path.exists(wt):
        nb0 = nb = br + "-" + tag
        for k in range(2, 20):
            if dk_run(["rev-parse", "--verify", "--quiet", "refs/heads/" + nb], path)[0] != 0:
                break
            nb = "%s-%d" % (nb0, k)
        if dk_run(["branch", "-m", br, nb], path)[0] == 0:
            br = nb
    return br


def _pa_pids(pgid):
    out = []
    try:
        names = os.listdir("/proc")
    except OSError:
        return out
    for d in names:
        if d.isdigit():
            try:
                if os.getpgid(int(d)) == pgid:
                    out.append(int(d))
            except OSError:
                pass
    return out


def pa_throttle(R, on=True):
    """protection on: every process of the run (Claude Code and what it started) at nice 19, ionice idle (-c3), on one core;
    off again: all cores and ionice best effort (the nice value stays - lowering it needs root)"""
    p = R.get("proc")
    if p is None:
        return 0
    cpus = None
    if hasattr(os, "sched_getaffinity"):
        try:
            cpus = sorted(os.sched_getaffinity(0))
        except OSError:
            cpus = None
    ion = shutil.which("ionice")
    seen = R.setdefault("thr_pids", set())
    pids = _pa_pids(p.pid)
    for pid in pids:
        if on and pid in seen:
            continue
        if on:
            try:
                os.setpriority(os.PRIO_PROCESS, pid, 19)
            except (OSError, AttributeError):
                pass
        if cpus and len(cpus) > 1:
            try:
                os.sched_setaffinity(pid, {cpus[-1]} if on else set(cpus))
            except (OSError, AttributeError):
                pass
        if ion:
            try:
                subprocess.run([ion, "-c3", "-p", str(pid)] if on else [ion, "-c2", "-n7", "-p", str(pid)], capture_output=True, timeout=5)
            except (OSError, subprocess.SubprocessError):
                pass
        if on:
            seen.add(pid)
    if not on:
        seen.clear()
    return len(pids)


def pa_check_start(t, name=None):
    """"" or the English reason why the task cannot start (checked at the click and again just before the run)"""
    why = dk_platform()
    if why:
        return why
    if not pc_claude():
        return "Claude Code is not installed - see above."
    if "--max-budget-usd" not in pc_flags():
        return "Claude Code is too old for tasks (no --max-budget-usd) - in a terminal: claude update"
    if not pc_key_file():
        return "First «Set up Claude Code» (the key)."
    if not str(CFG.get("devcopy_gh_token") or "").strip():
        return "No GitHub key yet - see the manual (4 steps)."
    path, why = dk_check_dir()
    if why or not os.path.isdir(os.path.join(path, ".git")):
        return why or "There is no copy in this folder yet - «Create developer copy» first."
    if pa_budget(t, name) < PA_MIN_BUDGET:
        return "The cloud budget of this month is used up - the task does not start."
    return ""


def pa_budget(t, name=None):
    """the budget of one run: its own, at most what is left of the monthly budget minus the budgets of the other running tasks
    (the monthly budget applies to all together)"""
    b = float((t or {}).get("budget") or PA_DEF_BUDGET)
    try:
        st = ck_status()
        if st.get("out"):
            return 0.0
        if st.get("left") is not None:
            held = sum(float(v.get("budget") or 0) for n, v in list(PC["runs"].items()) if n != name)
            b = min(b, float(st["left"]) - held)
    except NameError:
        pass
    return round(max(0.0, b), 2)


def pa_auto():
    """«accept tasks myself»: {"on": bool} - no size limit (owner 06.12.2026), the budget of each task from auftrag.md"""
    d = pa_mem()
    if d.get("auto") is False and not d.get("auto_t") and not d.get("auto_on_4441"):   # 4.44.1 (owner 07.12.2026 00:05): off by hand (older version) during the
        with PC["lock"]:                                             # trouble of 06.12. - on again once with this update, then the own
            d = pa_mem()                                             # choice counts again
            if d.get("auto") is False and not d.get("auto_t") and not d.get("auto_on_4441"):
                d["auto"], d["auto_on_4441"] = True, int(time.time())
                pa_mem_put(d)
        try:
            log_event("sys", "Claude Code: accept tasks myself switched on again once with the update 4.44.1")
        except Exception:
            pass
    return {"on": d.get("auto", True) is not False}                # on by default (owner 06.12.2026), also without an own choice


def pa_auto_set(on):
    with PC["lock"]:
        d = pa_mem()
        d["auto"] = on is True
        d["auto_t"] = int(time.time())                              # chosen with 4.44.1 or newer: the one-time switch-on leaves it
        pa_mem_put(d)
    a = pa_auto()
    log_event("sys", "Claude Code: accept tasks myself %s (by the administrator)" % ("on" if a["on"] else "off"))
    return True, "Accept tasks myself: on." if a["on"] else "Accept tasks myself: off."


def pa_auto_tick():
    """«accept tasks myself»: start the oldest new task (not paused, «Nach:» done) when there is a free place -> its name or ""
    (one per call; while the protection is on at most one runs, throttled)"""
    a = pa_auto()
    if not a["on"] or len(PC["runs"]) >= pa_limit() or pa_ready() or PC["inst"].get("state") == "running" or DK.get("busy") or DK.get("rbusy"):
        return ""
    new = sorted(((n, t) for n, t in pa_mem()["tasks"].items() if t.get("state") == "new" and not t.get("auto_skip") and not t.get("paused")
                  and (t.get("origin_ok") or t.get("anyway")) and not pa_deps_missing(t)), key=lambda kv: (float(kv[1].get("t_seen") or 0), kv[0]))
    for n, t in new[:1]:
        ok_, why = pa_start(n, auto=True)
        if not ok_ and why == "The cloud budget of this month is used up - the task does not start.":
            return ""                                                # waits for the next month (or «▶ Start» after raising the budget)
        if not ok_:
            pa_task_set(n, auto_skip=why)                            # not again by itself; «▶ Start» still possible
            log_event("sys", "Claude Code: task «%s» not started automatically: %s" % (n, why))
            return ""
        return n
    return ""


def pa_start(name, auto=False, anyway=False):
    t = pa_mem()["tasks"].get(str(name or ""))
    if not t or t.get("state") != "new":
        return False, "unknown task"
    if not t.get("origin_ok") and not t.get("anyway") and (auto or not anyway):
        return False, "Origin unknown: not from an allowed sender - only «▶ Start anyway» (your click) starts it."
    if pa_deps_missing(t):
        return False, "Waits for {x} («Nach:») - it starts when they are done."
    why = pa_check_start(t, name)
    if why:
        return False, why
    with PC["lock"]:
        t = pa_mem()["tasks"].get(str(name or ""))
        if not t or t.get("state") != "new" or name in PC["runs"]:
            return False, "unknown task"
        if pa_full():
            return False, pa_busy_msg()
        PC["runs"][name] = {"cancel": False, "proc": None, "slot": False, "t_slot": 0.0, "held": "", "held_t": 0.0, "held_s": 0.0,
                            "thr": False, "budget": 0.0, "wt": ""}
        pa_task_set(name, state="waiting", t_start=int(time.time()), err="", auto=bool(auto), **({"anyway": True} if anyway and not t.get("origin_ok") else {}))
    log_event("sys", "Claude Code: task «%s» started %s (budget $%.2f)%s" % (name, "automatically (accept tasks myself)" if auto else "by the administrator", pa_budget(t, name),
                                                                       " - origin unknown (%s), started anyway" % t.get("origin", "?") if anyway and not t.get("origin_ok") else ""))
    if auto:
        pa_push(trf("▶ Task started: «{t}» (budget ${b}, accepted automatically)", cur_lang(), t=t.get("title") or name, b="%.2f" % float(t.get("budget") or PA_DEF_BUDGET)))
    threading.Thread(target=_pa_worker, args=(name,), daemon=True, name="pi-claude-task").start()
    return True, "Task «{t}» started - it waits while the protection is on or an alarm runs."


def pa_retry(name):
    """«↻ Start again» for a task that did not finish (failed / cancelled): back to new, then like «▶ Start» (same conditions)"""
    n = str(name or "")
    with PC["lock"]:
        t = pa_mem()["tasks"].get(n)
        if not t or t.get("state") not in ("failed", "cancelled", "credit"):
            return False, "unknown task"
        if pa_full():
            return False, pa_busy_msg()
        old = {k: t.get(k) for k in ("state", "err", "ref", "link", "auto_skip", "auto", "hid")}
        pa_task_set(n, state="new", err="", ref="", link="", auto_skip="", auto=False, hid="")
    ok_, m = pa_start(n)
    if not ok_:
        pa_task_set(n, **old)                                        # not started: as it was (the reason is shown)
        return False, m
    log_event("sys", "Claude Code: task «%s» started again by the administrator" % n)
    return True, m


def pa_more(name):
    """«➕ Continue with more budget» for a task that stopped at its budget: budget × 1.5 (at most PA_MAX_BUDGET), on its partial state"""
    n = str(name or "")
    with PC["lock"]:
        t = pa_mem()["tasks"].get(n)
        if not t or t.get("state") != "budget":
            return False, "unknown task"
        if pa_full():
            return False, pa_busy_msg()
        old = {k: t.get(k) for k in ("state", "budget", "resume", "auto")}
        nb = round(min(PA_MAX_BUDGET, float(t.get("budget") or PA_DEF_BUDGET) * PA_MORE), 2)
        pa_task_set(n, state="new", budget=nb, resume=t.get("resume_next") or {}, auto=False)
    ok_, m = pa_start(n)
    if not ok_:
        pa_task_set(n, **old)
        return False, m
    log_event("sys", "Claude Code: task «%s» continues with budget $%.2f (by the administrator)" % (n, nb))
    return True, m


def pa_more_time(name):
    """«➕ Continue with more time» for a task that stopped at its time limit: time limit × 1.5 (at most PA_MAX_RUN_M), on its
    partial state (the same session with --resume when possible)"""
    n = str(name or "")
    with PC["lock"]:
        t = pa_mem()["tasks"].get(n)
        if not t or t.get("state") != "time":
            return False, "unknown task"
        if pa_full():
            return False, pa_busy_msg()
        old = {k: t.get(k) for k in ("state", "mins", "resume", "auto")}
        nm = int(min(PA_MAX_RUN_M, pa_mins(t) * PA_MORE_TIME + 0.5))      # 90 -> 135 -> 203 -> 240
        pa_task_set(n, state="new", mins=nm, resume=t.get("resume_next") or {}, auto=False)
    ok_, m = pa_start(n)
    if not ok_:
        pa_task_set(n, **old)
        return False, m
    log_event("sys", "Claude Code: task «%s» continues with time limit %d min (by the administrator)" % (n, nm))
    return True, m


def pa_decline(name):
    with PC["lock"]:
        t = pa_mem()["tasks"].get(str(name or ""))
        if not t or t.get("state") != "new":
            return False, "unknown task"
        pa_task_set(name, state="declined", t_end=int(time.time()))
    log_event("sys", "Claude Code: task «%s» declined by the administrator" % name)
    return True, "Task declined."


def pa_cancel(name=None):
    """«⏹ Cancel» of one task (without a name: the only one that runs)"""
    n = str(name or "")
    if not n and len(PC["runs"]) == 1:
        n = next(iter(PC["runs"]))
    R = PC["runs"].get(n)
    if R is None:
        return False, "unknown task"
    R["cancel"] = True
    p = R.get("proc")
    if p is not None and p.poll() is None:
        for s_ in (_pcsig.SIGINT, _pcsig.SIGCONT):                  # a held run must wake up to stop cleanly
            try:
                os.killpg(p.pid, s_)
            except OSError:
                pass
    log_event("sys", "Claude Code: task «%s» cancelled by the administrator" % n)
    return True, "Cancelled."


def _pa_rules(path):
    try:
        with open(os.path.join(path, "CLAUDE_PI.md"), encoding="utf-8") as f:
            return f.read()[:30000]
    except OSError:
        return PA_RULES_FALLBACK


def _pa_scrub(s, key):
    s = str(s or "")
    if key and len(key) >= 8:
        s = s.replace(key, "•••")
    return re.sub(r"(sk-ant-[A-Za-z0-9_\-]{2})[A-Za-z0-9_\-]{6,}", r"\1•••", s)


def pa_run_claude(path, name, text, budget, resume=None, title="", mins=None):
    """one headless run of Claude Code in the copy -> {cost, subtype, is_error, result, turns, secs, why, rc}; mins = time limit
    of this run (without the time it was held)"""
    key = pc_key_file()
    fl = pc_flags()
    cap = max(PA_MIN_BUDGET, round(budget * PA_HEADROOM, 2))
    stream = "--verbose" in fl and "stream-json" in _pc_cli("--help")      # every step as a line: an aborted run still has its last text
    prompt = PA_PROMPT.format(name=name, text=text, report=PA_REPORT)
    rs = resume or {}
    what = "Zeitlimit" if rs.get("why") == "time" else "Budget"
    if rs.get("session") and "--resume" in fl:                   # the same session goes on (it knows what it did)
        prompt = PA_GO_ON.format(report=PA_REPORT, what=what)
    elif rs:
        prompt += "\n\n" + PA_GO_ON_NEW.format(report=PA_REPORT, branch=rs.get("branch") or "?", what=what)
    args = [pc_claude(), "-p", prompt, "--output-format", "stream-json" if stream else "json"]
    if rs.get("session") and "--resume" in fl:
        args += ["--resume", str(rs["session"])]
    if stream:
        args.append("--verbose")
    args += ["--max-budget-usd", "%.2f" % cap]
    for f_ in ("--bare", "--no-session-persistence"):
        if f_ == "--no-session-persistence" and "--resume" in fl:
            continue                                                 # the session stays: «➕ Continue» can resume it
        if f_ in fl:
            args.append(f_)
    args += ["--append-system-prompt", _pa_rules(path)]
    if "--permission-mode" in fl:
        args += ["--permission-mode", "acceptEdits"]
    if "--permission-prompts" in fl:
        args += ["--permission-prompts", "none"]
    allow = PA_ALLOW
    if pa_lesen(text):
        allow = PA_ALLOW + "," + PA_ALLOW_LESEN
        if "--add-dir" in fl:
            for d in pa_lesen_dirs():
                args += ["--add-dir", d]
    args += ["--allowedTools", allow, "--disallowedTools", PA_DENY]
    env = {k: v for k, v in os.environ.items() if not re.search(r"(?i)token|secret|passw|api_key", k)}
    if not pa_git_ident(path):                                     # the config could not be written: name only for this run
        env.update(GIT_AUTHOR_NAME=PA_GIT_NAME, GIT_AUTHOR_EMAIL=PA_GIT_MAIL, GIT_COMMITTER_NAME=PA_GIT_NAME, GIT_COMMITTER_EMAIL=PA_GIT_MAIL)
    pw = pa_pw_env()                                                # browser tests: Playwright from «🌐 Set up browser tests»
    env.update(ANTHROPIC_API_KEY=key, HOME=dk_home(), NO_COLOR="1", DISABLE_AUTOUPDATER="1",
               PATH=os.pathsep.join(([pw["PW_BIN"]] if pw else []) + [os.path.join(dk_home(), ".local", "bin"), env.get("PATH") or "/usr/bin:/bin"]))
    if pw:
        env["PLAYWRIGHT_BROWSERS_PATH"] = pw["PLAYWRIGHT_BROWSERS_PATH"]
        env["MW_PI_BROWSER"] = "1"                                   # CLAUDE_PI.md: browser tests may run
    od = os.path.join(DATA_DIR, "pi_claude")
    os.makedirs(od, exist_ok=True)
    out_p, err_p = os.path.join(od, name + ".out.json"), os.path.join(od, name + ".err.txt")
    t0 = time.time()
    res = {"cost": None, "subtype": "", "is_error": True, "result": "", "turns": 0, "secs": 0, "why": "", "rc": None, "last": "", "cmds": [], "report": "", "session": ""}
    try:
        lim = float(os.environ.get("MW_TEST_PA_RUN_S") or (pa_mins({"mins": mins}) * 60.0 if mins else PA_RUN_S))
    except ValueError:
        lim = PA_RUN_S
    with open(out_p, "w", encoding="utf-8") as fo, open(err_p, "w", encoding="utf-8") as fe:
        try:
            p = subprocess.Popen(args, cwd=path, stdout=fo, stderr=fe, stdin=subprocess.DEVNULL, env=env, start_new_session=True)
        except OSError as e:
            res["why"] = "Claude Code did not start"
            log_event("sys", "Claude Code: task «%s» did not start (%s)" % (name, e.__class__.__name__))
            return res
        R = PC["runs"].setdefault(name, {"cancel": False})
        R["proc"] = p
        R.update(t0=t0, lim=lim, out=out_p)                           # for the live info (pa_live): rest time, last step, cost so far
        sent, thr_t = None, 0.0
        L = cur_lang()

        def sig(s_):
            try:
                os.killpg(p.pid, s_)
            except OSError:
                pass
        while p.poll() is None:
            time.sleep(0.5)
            now = time.time()
            held_now = now - R["held_t"] if R.get("held") else 0.0
            over = now - t0 - float(R.get("held_s") or 0) - held_now > lim
            if R.get("held") and held_now > float(os.environ.get("MW_TEST_PA_HELD_MAX") or PA_HELD_MAX):
                R["cancel"] = "held"                                 # held a whole day: stop cleanly (with the report)
            if (R.get("cancel") or over) and sent is None:
                res["why"] = ("waited 24 hours - protection on or alarm the whole time" if R["cancel"] == "held" else "cancelled") if R.get("cancel") else "time limit reached"
                sent = now
                sig(_pcsig.SIGINT)
                if R.get("held"):                                    # held: wake it, so it can stop
                    sig(_pcsig.SIGCONT)
                    R.update(held="", held_s=float(R.get("held_s") or 0) + held_now)
            elif sent is not None:
                if now - sent > 20:
                    sig(_pcsig.SIGTERM if now - sent < 35 else _pcsig.SIGKILL)
                continue
            want = pa_want(name)
            if want and not R.get("held"):                           # alarm, or protection on and not the oldest: hold (SIGSTOP)
                sig(_pcsig.SIGSTOP)
                R.update(held=want, held_t=now)
                log_event("sys", "Claude Code: task «%s» held (%s)" % (name, "alarm" if want == "alarm" else "protection on - only one runs"))
            elif R.get("held") and not want:                         # after the alarm / protection off: on it goes (SIGCONT)
                sig(_pcsig.SIGCONT)
                R.update(held="", held_s=float(R.get("held_s") or 0) + held_now)
                log_event("sys", "Claude Code: task «%s» continues (held %d s)" % (name, int(held_now)))
            elif R.get("held") and want != R["held"]:
                R["held"] = want
            if R.get("held"):
                continue
            if CFG.get("armed"):                                     # protection on: throttled (new processes too)
                if not R.get("thr") or now - thr_t > PA_THROTTLE_S:
                    first = not R.get("thr")
                    pa_throttle(R, True)
                    R["thr"], thr_t = True, now
                    if first:
                        log_event("sys", "Claude Code: task «%s» runs throttled (protection on: nice 19, ionice idle, one core)" % name)
                        if not R.get("thr_pushed"):
                            R["thr_pushed"] = True
                            pa_push(trf("▶ Claude Code: task «{t}» runs throttled - the protection is on.", L, t=title or name))
            elif R.get("thr"):
                pa_throttle(R, False)
                R["thr"] = False
                log_event("sys", "Claude Code: task «%s» no longer throttled (protection off)" % name)
        res["rc"] = p.returncode
        res["throttled"] = bool(R.get("thr_pushed"))
        R["proc"] = None
    res["secs"] = int(time.time() - t0)
    raw = open(out_p, encoding="utf-8", errors="replace").read()
    last, cmds = "", []
    for ln in raw.splitlines():                                     # stream-json: the last text of Claude and the commands it ran
        if not ln.startswith("{"):
            continue
        try:
            ev = json.loads(ln)
        except ValueError:
            continue
        if isinstance(ev, dict) and ev.get("session_id"):
            res["session"] = str(ev["session_id"])[:80]
        if not isinstance(ev, dict) or ev.get("type") != "assistant":
            continue
        txt = []
        for b_ in ((ev.get("message") or {}).get("content") or []):
            if not isinstance(b_, dict):
                continue
            if b_.get("type") == "text" and str(b_.get("text") or "").strip():
                txt.append(str(b_["text"]).strip())
            elif b_.get("type") == "tool_use" and b_.get("name") == "Bash":
                cm = " ".join(str((b_.get("input") or {}).get("command") or "").split())
                if cm and PA_TESTCMD.search(cm) and cm not in cmds:
                    cmds.append(cm)
        if txt:
            last = "\n\n".join(txt)
    res["last"] = _pa_scrub(last, key)[-4000:]
    res["cmds"] = [_pa_scrub(c_, key)[:200] for c_ in cmds[-20:]]
    try:
        with open(os.path.join(path, PA_REPORT), encoding="utf-8", errors="replace") as f:
            res["report"] = _pa_scrub(f.read(20000), key).strip()
    except OSError:
        res["report"] = ""
    j = None
    for cand in [raw.strip()] + [x for x in reversed(raw.strip().splitlines()) if x.startswith("{")]:
        try:
            j = json.loads(cand)
            if isinstance(j, dict) and (j.get("type") in (None, "result")):
                break
            j = None
        except ValueError:
            j = None
    if isinstance(j, dict):
        try:
            res["cost"] = float(j.get("total_cost_usd")) if j.get("total_cost_usd") is not None else None
        except (TypeError, ValueError):
            res["cost"] = None
        if j.get("session_id"):
            res["session"] = str(j["session_id"])[:80]
        res.update(subtype=str(j.get("subtype") or "")[:60], is_error=bool(j.get("is_error")), turns=int(j.get("num_turns") or 0),
                   result=_pa_scrub(j.get("result") or "", key)[:8000])
        if "budget" in res["subtype"] and not res["why"]:
            res["why"] = "budget reached"
    try:
        etxt = open(err_p, encoding="utf-8", errors="replace").read()[-20000:]
    except OSError:
        etxt = ""
    if PA_CREDIT.search(raw[-50000:] + "\n" + etxt) and (res["is_error"] or res["rc"] or j is None):
        res["why"] = "no API credit"                                  # Anthropic: «Credit balance is too low» - not a failure of the task
    if not res["why"]:
        if j is None:
            res["why"] = "no result from Claude Code"
        elif res["is_error"] or res["rc"]:
            res["why"] = "Claude Code reported an error"
    if j is None:
        tail = _pa_scrub(open(err_p, encoding="utf-8", errors="replace").read()[-600:], key)
        res["result"] = tail.strip()
    try:
        os.chmod(out_p, 0o600); os.chmod(err_p, 0o600)
    except OSError:
        pass
    return res


# ---- live info of a running task (Besitzer 19.12.2026, Auftrag «2026-12-19_pi-auftraege-mehr-infos»): last step, cost so far,
# rest time, changed files. Read sparingly: the output of claude -p (stream-json) only from where the last look stopped, the changed
# files with git without locks (--no-optional-locks: never in the way of Claude's own git work); both at most every PA_LIVE_S.
PA_LIVE_S = 20.0                        # step / cost / files at most this often (the rest time is counted at every call)
PA_LIVE_CHUNK = 4 * 1024 * 1024         # new output read at most this much per look (the rest at the next look)
PA_STEP_READ = ("Read", "NotebookRead")
PA_STEP_EDIT = ("Edit", "MultiEdit", "NotebookEdit")
PA_SECRET = re.compile(r"(sk-ant-|ghp_|gho_|ghs_|github_pat_|xox[bp]-|AKIA)[A-Za-z0-9_\-]*|\S*(token|secret|passw|key)\S*=\S*", re.I)


def _pa_short(s, n=48):
    s = PA_SECRET.sub("•••", " ".join(str(s or "").split()))
    return s if len(s) <= n else s[:n - 1] + "…"


def pa_step(b):
    """one content block of Claude Code -> [English template, x] of its step (tool + file name or the first words), never a whole
    command, a file content or a text"""
    if not isinstance(b, dict):
        return None
    if b.get("type") == "text" and str(b.get("text") or "").strip():
        return ["writes its answer", ""]
    if b.get("type") != "tool_use":
        return None
    nm, inp = str(b.get("name") or "?")[:40], b.get("input") if isinstance(b.get("input"), dict) else {}
    fp = os.path.basename(str(inp.get("file_path") or inp.get("notebook_path") or inp.get("path") or "").rstrip("/"))
    if nm in PA_STEP_READ:
        return ["reads {x}", _pa_short(fp or "?")]
    if nm in PA_STEP_EDIT:
        return ["edits {x}", _pa_short(fp or "?")]
    if nm == "Write":
        return ["writes {x}", _pa_short(fp or "?")]
    if nm in ("Grep", "Glob"):
        return ["searches {x}", _pa_short(inp.get("pattern") or "?", 32)]
    if nm == "Bash":
        w = str(inp.get("command") or "").split()
        return ["runs {x}", _pa_short(" ".join(x_[:40] for x_ in w[:3]) or "?")]
    return ["works with {x}", _pa_short(nm, 24)]


def _pa_live_files(wt, base):
    """number of changed files in the work folder (against the start on GitHub main), without the report / built file / map"""
    if not wt or not os.path.isdir(wt):
        return None
    seen = set()
    for args in (["--no-optional-locks", "diff", "--name-only", "--no-renames", "-z", base or "HEAD"],
                 ["--no-optional-locks", "ls-files", "--others", "--exclude-standard", "-z"]):
        rc, o = dk_run(args, wt)
        if rc != 0:
            return None if not seen else len(seen)
        seen.update(p for p in o.split("\0") if p and p != PA_REPORT and not PA_SKIP_FILES.match(p))
    return len(seen)


def _pa_live_read(C, path):
    """read the new lines of the stream-json output: the last step, the cost per message (estimate) or the cost at the end"""
    try:
        size = os.path.getsize(path)
    except OSError:
        return
    if size < C["off"]:                                              # a new run wrote the file again
        C.update(off=0, ids={}, step=None, total=None)
    if size == C["off"]:
        return
    try:
        with open(path, "rb") as f:
            f.seek(C["off"])
            raw = f.read(PA_LIVE_CHUNK)
    except OSError:
        return
    end = raw.rfind(b"\n")
    if end < 0:
        if len(raw) >= PA_LIVE_CHUNK:                                # one very long line (a big tool result): skip it
            C["off"] += len(raw)
        return
    C["off"] += end + 1
    for ln in raw[:end].decode("utf-8", "replace").splitlines():
        if not ln.startswith("{") or '"type":"user"' in ln[:120].replace(" ", ""):
            continue                                                 # tool results (user lines) are not even parsed
        try:
            ev = json.loads(ln)
        except ValueError:
            continue
        if not isinstance(ev, dict):
            continue
        if ev.get("type") == "result" and ev.get("total_cost_usd") is not None:
            try:
                C["total"] = float(ev["total_cost_usd"])
            except (TypeError, ValueError):
                pass
            continue
        if ev.get("type") != "assistant":
            continue
        msg = ev.get("message") if isinstance(ev.get("message"), dict) else {}
        for b_ in (msg.get("content") or []):
            s_ = pa_step(b_)
            if s_:
                C["step"] = s_
        u = msg.get("usage") if isinstance(msg.get("usage"), dict) else None
        if u is not None:
            u = dict(u, seen=True)
            cc_ = u.get("cache_creation") if isinstance(u.get("cache_creation"), dict) else {}
            u["cw1h"] = int(cc_.get("ephemeral_1h_input_tokens") or 0)
            try:
                usd = ck_cost(str(msg.get("model") or ""), u)[0]
            except NameError:
                usd = None
            C["ids"][str(msg.get("id") or len(C["ids"]))] = usd       # one message comes in several lines: the last counts


def pa_live(name, t=None, now=None):
    """the live info of a running task -> {"step": [template, x] | None, "cost": $ | None, "est": bool, "budget": $, "rest": min | None,
    "lim": min, "files": n | None} (only from memory, the output file and git; nothing from the net)"""
    now = time.time() if now is None else now
    t = t if t is not None else (pa_mem()["tasks"].get(name) or {})
    R = PC["runs"].get(name) or {}
    prev = float(t.get("cost_prev") or 0) if "cost_prev" in t else None     # the runs before «➕ Continue» (older versions: «cost»)
    base = (prev or None) if prev is not None else (t.get("cost") if isinstance(t.get("cost"), (int, float)) else None)
    out = {"step": None, "cost": base, "est": False,
           "budget": float(t.get("budget_used") or t.get("budget") or PA_DEF_BUDGET), "rest": None, "lim": pa_mins(t), "files": None}
    if R.get("t0") and R.get("lim"):                                 # the time of this run without the held time
        held_now = now - float(R.get("held_t") or now) if R.get("held") else 0.0
        used = now - float(R["t0"]) - float(R.get("held_s") or 0) - held_now
        out["lim"] = int(round(float(R["lim"]) / 60))
        out["rest"] = int(max(0.0, float(R["lim"]) - used) // 60)
    lk = PC.setdefault("live_lock", threading.Lock())
    with lk:
        C = PC.setdefault("live", {}).setdefault(name, {"off": 0, "ids": {}, "step": None, "total": None, "files": None, "t": 0.0, "t0": 0.0})
        if R.get("t0") and C["t0"] != R["t0"]:
            C.update(off=0, ids={}, step=None, total=None, files=None, t=0.0, t0=R["t0"])
        if R.get("out") and now - C["t"] >= PA_LIVE_S:
            C["t"] = now
            _pa_live_read(C, R["out"])
            C["files"] = _pa_live_files(t.get("wt") or R.get("wt") or "", t.get("base") or "")
        out["step"], out["files"] = C["step"], C["files"]
        known = [v for v in C["ids"].values() if v is not None]
        if C["total"] is not None:
            out["cost"] = (base or 0.0) + C["total"]
        elif known:
            out["cost"], out["est"] = (base or 0.0) + sum(known), True
    return out


def pa_live_lines(lv, L=None):
    """the live info as short lines (web card, developer copy, window)"""
    out = []
    if lv.get("step"):
        out.append("🔧 " + trf(lv["step"][0], L, x=lv["step"][1]))
    c = lv.get("cost")
    out.append("💲 " + trf("cost so far: {c} of {b}", L, c=("≈" if lv.get("est") else "") + "$%.2f" % c if c is not None else "?",
                           b="$%.2f" % float(lv.get("budget") or 0)))
    if lv.get("rest") is not None:
        out.append("⏱ " + trf("{r} of {m} min left", L, r=lv["rest"], m=lv.get("lim") or "?"))
    if lv.get("files") is not None:
        out.append("📄 " + (tr("1 file changed", L) if lv["files"] == 1 else trf("{n} files changed", L, n=lv["files"])))
    return out


def pa_cost(usd, name):
    """the cost of one run -> the cloud costs (source «code»); without the module: only the log"""
    if usd is None:
        return
    try:
        day = time.strftime("%Y-%m-%d")
        with CK["lock"]:
            x = ck_load()["days"].setdefault(day, {}).setdefault("code", {}).setdefault("claude-code", {"n": 0, "usd": 0.0, "unk": 0})
            x["n"] = int(x.get("n") or 0) + 1
            x["usd"] = round(float(x.get("usd") or 0) + float(usd), 6)
        ck_save()
        ck_check_warn()
    except NameError:
        pass
    except Exception as e:
        log_event("sys", "Claude Code: cost not booked (%s)" % e.__class__.__name__)
    log_event("sys", "Claude Code: task «%s» cost $%.4f (estimate of Claude Code)" % (name, float(usd)))


def pa_chat(text):
    """one line in the Claude chat (conversation «🛠 Aufträge an Claude Code»), only when the chat is there"""
    try:
        with CC["lock"]:
            cid = pa_mem().get("chat") or ""
            c = cc_load(cid) if cid else None
            if c is None:
                c, _w = cc_new("")
                if c is None:
                    return False
                c["title"] = "🛠 Aufträge an Claude Code"
                d = pa_mem(); d["chat"] = c["id"]; pa_mem_put(d)
            if len(c["msgs"]) >= CC_MAX_MSGS - 1:
                c["msgs"] = c["msgs"][-(CC_MAX_MSGS // 2):]
            c["msgs"].append({"role": "assistant", "text": text, "t": time.time(), "model": "claude-code", "err": "", "stopped": False, "cut": False, "acts": []})
            c["t"] = time.time()
            return cc_save(c)[0]
    except NameError:
        return False
    except Exception as e:
        log_event("sys", "Claude Code: chat line not written (%s)" % e.__class__.__name__)
        return False


def _pa_unquote(s):
    """the text without what is quoted («…», „…“, "…", `…`, code blocks): a report that names «nicht fertig» is not one"""
    s = re.sub(r"```.*?```", " ", str(s or ""), flags=re.S)
    return re.sub(r"«[^«»\n]*»|„[^„“\n]*“|\"[^\"\n]*\"|`[^`\n]*`", " ", s)


def pa_verdict(res, files):
    """"" = «fertig», otherwise the reason (one line of the report). Claude Code ended without an error - but: the report / the last
    answer says «nicht fertig» / «aufgehört» (always), or nothing was changed (files: the changed files without the running report and
    the built ones; a report file like auftraege/<name>/bericht.md counts) and it says it stopped (Exit 1, Vorgänger nicht …), or
    nothing was changed and there is no report at all"""
    txt = "\n".join(str(res.get(k) or "") for k in ("result", "report", "last"))
    # 5.8.0 (Besitzer 19.12.2026): a line «Ergebnis: …» in the report decides alone - the words of the rest (quotes, examples) not
    m = PA_RESULT_LINE.search(str(res.get("report") or "").replace("*", ""))
    if m:
        v = " ".join(m.group(1).split()).strip(" -#:")[:160]
        return "" if re.match(r"(?:fertig|done|finished)\b", v, re.I) else v or "Ergebnis: ?"
    plain = _pa_unquote(txt)

    def line(m):
        a = plain.rfind("\n", 0, m.start()) + 1
        b = plain.find("\n", m.end())
        return " ".join(plain[a:b if b >= 0 else len(plain)].replace("*", "").split()).strip(" -#:")[:160] or m.group(0)
    m = PA_STOP_HARD.search(plain)
    if m:
        return line(m)
    if files:
        return ""
    m = PA_STOP_SOFT.search(plain)
    if m:
        return line(m)
    if not txt.strip():
        return "nothing changed, no report"
    return ""


def pa_notiz(name, t, res, files, skipped, deleted, base_short, base_ct, budget):
    if res.get("why") == "not finished":
        why_ = " ".join(str(DE.get(res.get("why_txt"), res.get("why_txt")) or "?").split())[:160]
        st = ("teilweise: " if PA_PARTIAL.search(why_) else "nicht fertig: ") + why_      # einsendung_holen holds the chain at both
    else:
        st = "fertig" if not res.get("why") else {"cancelled": "abgebrochen (vom Administrator)", "time limit reached": "abgebrochen (Zeitlimit %d Min.)" % pa_mins(t),
                                              "budget reached": "abgebrochen (Budget erreicht)"}.get(res["why"], "Fehler: " + res["why"])
    cost = "$%.4f (Schätzung von Claude Code)" % res["cost"] if res.get("cost") is not None else "unbekannt"
    L = ["# Einsendung: auftrag-" + name, "",
         "- **Was:** Ergebnis des Auftrags «%s» (`auftraege/%s/auftrag.md`), bearbeitet von Claude Code auf dem Pi" % (t.get("title", name), name),
         "- **Grundlage:** MoveEye %s · Entwickler-Kopie auf Commit %s (%s)" % (APP_VERSION, base_short, _dk_date(base_ct)),
         "- **Ergebnis:** " + st,
         "- **Kosten:** %s · Budget $%.2f · Dauer %d Min. · Runden %d" % (cost, budget, max(1, round(res.get("secs", 0) / 60.0)) if res.get("secs") else 0, res.get("turns", 0)),
         "- **Getestet:** siehe «Automatisch erfasst» und den Bericht von Claude Code unten",
         "- **Wunsch an Claude:** prüfen, volles CI laufen lassen, bei Grün übernehmen (ohne Freigabe, Regel des Besitzers ab 07.12.2026); der Auftrag liegt danach in `auftraege/erledigt/%s/`" % name,
         "", "## Dateien", ""]
    files, deleted, skipped = (list(dict.fromkeys(x)) for x in (files, deleted, skipped))     # each file once
    L += ["- `%s`" % f for f in files] or ["- (keine Änderungen)"]
    L += ["- `%s` (gelöscht – nicht mitgeschickt)" % f for f in deleted if f not in files]
    L += ["- `%s` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)" % f for f in skipped if f not in files]
    rep_ = (res.get("result") or "").strip()
    L += ["", "## Bericht von Claude Code", ""]
    if rep_:
        L += [rep_]
    elif res.get("report") or res.get("last"):
        L += ["_Kein Schlussbericht – der Lauf endete vorher (%s). Stand zu diesem Zeitpunkt:_" % st]
        if res.get("report"):
            L += ["", "### Laufender Bericht (`%s`)" % PA_REPORT, "", res["report"]]
        if res.get("last"):
            L += ["", "### Letzter Text von Claude Code", "", res["last"]]
    else:
        L += ["–"]
    tests = res.get("cmds") or []
    L += ["", "## Automatisch erfasst (MoveEye)", "",
          "- **Geändert:** %d Dateien mitgeschickt, %d gebaut / nicht mitgeschickt, %d gelöscht" % (len(files), len(skipped), len(deleted)),
          "- **Tests gelaufen:** " + ("ja (%d Befehle)" % len(tests) if tests else "keine erkannt")]
    L += ["  - `%s`" % c_.replace("`", "'") for c_ in tests]
    L += ["", "_Eingesandt aus MoveEye (Aufträge an den Pi-Claude) am %s._" % time.strftime("%d.%m.%Y %H:%M"), ""]
    return "\n".join(L)


def pa_submit(path, name, t, res, ch, base_short, base_ct, budget):
    """the result as a new branch einsendung/<date>_auftrag-<name>: files under eingang/<folder>/, notiz.md, the task moved to
    auftraege/erledigt/<name>/ - only through the GitHub API, never main -> (ok, ref or English reason)"""
    import base64
    tok = str(CFG.get("devcopy_gh_token") or "").strip()
    have = {x["path"]: x for x in ch if x["path"] != PA_REPORT}      # the running report goes into notiz.md, not as a file
    skipped = sorted(p for p, x in have.items() if x["st"] != "deleted" and PA_SKIP_FILES.match(p))
    files = sorted(p for p, x in have.items() if x["st"] != "deleted" and p not in skipped)
    deleted = sorted(p for p, x in have.items() if x["st"] == "deleted")
    if len(files) > DK_SUB_MAX_FILES or any(have[p]["size"] > DK_SUB_MAX_FILE for p in files) or sum(have[p]["size"] for p in files) > DK_SUB_MAX_ALL:
        res = dict(res, result=(res.get("result") or "") + "\n\n(Zu viele oder zu grosse Dateien für eine Einsendung – nur der Bericht; die Änderungen liegen auf dem Pi im Zweig auftrag-%s-….)" % name)
        files = []
    notiz = pa_notiz(name, t, res, files, skipped, deleted, base_short, base_ct, budget)
    c, j = _dk_gh("GET", "/repos/%s/git/ref/heads/main" % DK_REPO, tok)
    main_sha = ((j or {}).get("object") or {}).get("sha", "")
    if c != 200 or not main_sha:
        return False, dk_gh_why(c)
    day = time.strftime("%Y-%m-%d")
    folder = ""
    for k in range(1, 6):
        f_ = "%s_auftrag-%s%s" % (day, name, "" if k == 1 else "-%d" % k)
        c1, _j = _dk_gh("GET", "/repos/%s/git/ref/heads/einsendung/%s" % (DK_REPO, f_), tok)
        c2, _j = _dk_gh("GET", "/repos/%s/contents/eingang/%s?ref=main" % (DK_REPO, f_), tok)
        if c1 != 200 and c2 != 200:
            folder = f_; break
    if not folder:
        return False, "This name is already taken today - choose another one."
    c, j = _dk_gh("GET", "/repos/%s/git/commits/%s" % (DK_REPO, main_sha), tok)
    base_tree = ((j or {}).get("tree") or {}).get("sha", "")
    if c != 200 or not base_tree:
        return False, dk_gh_why(c)
    tree = []

    def blob(dest, data):
        ok_dest = dest.startswith("eingang/" + folder + "/") or dest.startswith(PA_DIR + "/erledigt/")
        if not ok_dest or "/../" in "/" + dest + "/" or "//" in dest:
            raise RuntimeError("GitHub could not do it")
        if dk_secret_hit(data):                                      # Übergaben Nr 15: never a key / private topic on GitHub
            log_event("sys", "Claude Code: submission %s stopped - %s holds a key or private topic" % (folder, dest))
            raise RuntimeError(DK_SECRET_WHY)
        c_, j_ = _dk_gh("POST", "/repos/%s/git/blobs" % DK_REPO, tok, {"content": base64.b64encode(data).decode(), "encoding": "base64"})
        if c_ != 201 or not (j_ or {}).get("sha"):
            raise RuntimeError(dk_gh_why(c_))
        tree.append({"path": dest, "mode": "100644", "type": "blob", "sha": j_["sha"]})

    try:
        for rel in files:
            with open(os.path.join(path, rel), "rb") as fh:
                blob("eingang/%s/%s" % (folder, rel), fh.read())
        blob("eingang/%s/notiz.md" % folder, notiz.encode("utf-8"))
        # the task: auftraege/<name>/… -> auftraege/erledigt/<name>/… (in the same submission, never directly on main)
        c, lst = _dk_gh("GET", "/repos/%s/contents/%s/%s?ref=main" % (DK_REPO, PA_DIR, name), tok)
        if c == 200 and isinstance(lst, list):
            c3, _j = _dk_gh("GET", "/repos/%s/contents/%s/erledigt/%s?ref=main" % (DK_REPO, PA_DIR, name), tok)
            dn = name if c3 != 200 else "%s-%s" % (name, time.strftime("%Y%m%d-%H%M"))
            ref_txt = "einsendung/" + folder
            for e in lst:
                if e.get("type") != "file" or not e.get("sha") or "/" in str(e.get("name") or "/"):
                    continue
                old = "%s/%s/%s" % (PA_DIR, name, e["name"])
                new = "%s/erledigt/%s/%s" % (PA_DIR, dn, e["name"])
                if e["name"] == "auftrag.md":
                    body = str(t.get("text") or "").rstrip() + "\n\n## Ergebnis (MoveEye)\n\n- %s · Einsendung `%s` · Kosten %s · %s\n" % (
                        "fertig" if not res.get("why") else "nicht fertig: " + " ".join(str(DE.get(res.get("why_txt") or res["why"], res.get("why_txt") or res["why"])).split())[:160], ref_txt,
                        "$%.4f" % res["cost"] if res.get("cost") is not None else "unbekannt", time.strftime("%d.%m.%Y %H:%M"))
                    blob(new, body.encode("utf-8"))
                else:
                    tree.append({"path": new, "mode": "100644", "type": "blob", "sha": e["sha"]})
                tree.append({"path": old, "mode": "100644", "type": "blob", "sha": None})     # removed at the old place
        c, j = _dk_gh("POST", "/repos/%s/git/trees" % DK_REPO, tok, {"base_tree": base_tree, "tree": tree})
        if c != 201 or not (j or {}).get("sha"):
            raise RuntimeError(dk_gh_why(c))
        c, j = _dk_gh("POST", "/repos/%s/git/commits" % DK_REPO, tok, {"message": "Einsendung %s (Auftrag «%s», Claude Code auf dem Pi, MoveEye %s)"
                                                                         % (folder, name, APP_VERSION), "tree": j["sha"], "parents": [main_sha]})
        if c != 201 or not (j or {}).get("sha"):
            raise RuntimeError(dk_gh_why(c))
        full = "refs/heads/einsendung/" + folder
        assert full.startswith("refs/heads/einsendung/") and full != "refs/heads/main"
        c, _j = _dk_gh("POST", "/repos/%s/git/refs" % DK_REPO, tok, {"ref": full, "sha": j["sha"]})     # only a NEW branch
        if c != 201:
            raise RuntimeError("This name is already taken today - choose another one." if c == 422 else dk_gh_why(c))
    except (RuntimeError, OSError) as e:
        return False, str(e) if str(e) in _DK_REASONS_GH else "GitHub could not do it"
    return True, "einsendung/" + folder


def pa_park(path, name, base, tag=""):
    """the changes of the run stay in the copy in the branch auftrag-<name>-<time>[-<tag>]; main goes back to where it was"""
    br0 = "auftrag-%s-%s%s" % (name, time.strftime("%Y%m%d-%H%M%S"), "-" + tag if tag else "")
    br = br0
    for k in range(2, 20):                                           # never the name of an older branch (two parks in one second)
        if dk_run(["rev-parse", "--verify", "--quiet", "refs/heads/" + br], path)[0] != 0:
            break
        br = "%s-%d" % (br0, k)
    gd = os.path.join(path, ".git")
    if os.path.exists(os.path.join(gd, "MERGE_HEAD")):              # Claude may merge now: a merge left half done is stopped
        dk_run(["merge", "--abort"], path)
        log_event("sys", "Claude Code: task «%s» left a merge unfinished - stopped (git merge --abort)" % name)
    if dk_run(["switch", "-c", br], path)[0] != 0:
        return ""
    if dk_info(path).get("dirty"):
        dk_run(["add", "-A"], path)
        ident = [] if dk_run(["config", "user.email"], path)[0] == 0 else ["-c", "user.name=MoveEye", "-c", "user.email=moveeye@localhost"]
        dk_run(ident + ["commit", "-q", "--no-verify", "-m", "Auftrag %s (Claude Code auf dem Pi, MoveEye %s)" % (name, APP_VERSION)], path)
    dk_run(["switch", "main"], path)
    dk_run(["reset", "--keep", base], path)
    return br


def pa_rescue(broke):
    """after a restart in the middle of a task: its half changes into the branch auftrag-<name>-<time>[…]-abgebrochen, a push to the
    owner. With a work folder (since 06.12.2026): commit there, the folder away, the copy untouched; without (older runs in the
    copy itself): the copy clean again on main (like «Save and refresh»)"""
    time.sleep(float(os.environ.get("MW_TEST_PA_RESCUE_S") or 20))
    path, why = dk_check_dir()
    if why or not os.path.isdir(os.path.join(path or "/nix", ".git")):
        return
    for item in broke:
        name, title, base = item[:3]
        wt = item[3] if len(item) > 3 else ""
        if not _pa_git_free("rescue", 60):
            continue
        try:
            if wt:
                if wt != pa_wt_path(name, path) or not os.path.exists(wt):
                    continue
                br = pa_wt_park(path, wt, name, tag="abgebrochen")
                ok_ = bool(br) and not os.path.exists(wt)
            else:
                i = dk_info(path)
                if not base:
                    rc, o = dk_run(["rev-parse", "refs/remotes/origin/main"], path)
                    base = o.strip() if rc == 0 else ""
                if not i.get("dirty") and i.get("branch") == "main" and (not base or i.get("head") == base):
                    continue                                         # nothing half done
                br = pa_park(path, name, base or "HEAD", tag="abgebrochen")
                ok_ = bool(br) and not dk_info(path).get("dirty") and dk_info(path).get("branch") == "main"
            pa_task_set(name, branch=br)
            log_event("sys", "Claude Code: task «%s» was interrupted - half changes saved in the branch %s, %s %s" % (
                name, br or "-", "work folder" if wt else "copy", ("removed" if wt else "clean") if ok_ else "NOT clean"))
            if br:
                pa_push("⚠ " + trf("Claude Code: task «{t}» was interrupted (MoveEye restarted) - the half changes are on the Pi in the branch {br}, the developer copy is clean again.",
                                   cur_lang(), t=title, br=br))
        except Exception as e:
            log_event("sys", "Claude Code: rescue of task «%s» failed (%s)" % (name, e.__class__.__name__))
        finally:
            _pa_git_done("rescue")


def _pa_finish(name, state, **kw):
    pa_task_set(name, state=state, t_end=int(time.time()), **kw)
    if state == "done":                                              # for «Nach:» - also after the list was trimmed
        with PC["lock"]:
            d = pa_mem()
            d["done_names"] = ([x for x in (d.get("done_names") or []) if x != name] + [name])[-PA_SEEN_MAX:]
            pa_mem_put(d)
    _pa_git_done(name)


def _pa_park_wt(path, wt, name, tag=""):
    """pa_wt_park with the copy reserved for our short git steps"""
    if not wt:
        return ""
    got = _pa_git_free(name)
    try:
        return pa_wt_park(path, wt, name, tag=tag)
    finally:
        if got:
            _pa_git_done(name)


def _pa_fail_early(name, t, L, why):
    """a task that could not even start (waited 24 h, no key, fetch / work folder failed …): «failed» + push to the topic «Claude»
    (before 19.12.2026 only the list showed it)"""
    _pa_finish(name, "failed", err=why)
    pa_push("⚠ " + trf("Claude Code: task «{t}» not finished ({why}, {c}) - {ref}", L, t=(t or {}).get("title") or name, why=tr(why, L), c="$0.00", ref="–"))


def _pa_worker(name):
    t = pa_mem()["tasks"].get(name) or {}
    L = cur_lang()
    R = PC["runs"].get(name) or {}
    path, wt = "", ""
    try:
        t0 = time.time()
        while True:                                                  # wait: no alarm, a free place, the copy free for a moment
            if R.get("cancel"):
                return _pa_finish(name, "cancelled", err="cancelled")
            w = pa_ready()
            if not w and (DK["busy"] or DK["rbusy"]):
                w = "the developer copy is busy"
            if not w and not _pa_take_slot(name):
                w = "the protection is on - only one task at a time" if CFG.get("armed") else "other tasks are running - waits for a free place"
            if not w:
                break
            if time.time() - t0 > PA_WAIT_S:
                return _pa_fail_early(name, t, L, "waited 24 hours - protection on or alarm the whole time")
            pa_task_set(name, wait=w)
            time.sleep(float(os.environ.get("MW_TEST_PA_WAIT_TICK") or 30))
        miss = pa_deps_missing(pa_mem()["tasks"].get(name) or t)
        if miss:                                                     # «Nach:» once more just before the run: back to «new» (waits)
            pa_task_set(name, state="new", wait="", t_start=0)
            log_event("sys", "Claude Code: task «%s» not started - waits for %s («Nach:»)" % (name, ", ".join(miss)))
            return
        why = pa_check_start(t, name)
        if why:
            return _pa_fail_early(name, t, L, why)
        path, _w = dk_check_dir()
        if not _pa_git_free(name):
            return _pa_fail_early(name, t, L, "git is working on the copy …")
        rs = t.get("resume") or None
        base, base_short, base_ct, br = "", "?", 0, ""
        try:                                                         # fetch, then an own work folder on GitHub main (the copy stays free)
            e = _dk_fetch(path)
            if e:
                why, _s, tail = e.partition("|")
                log_event("sys", "Claude Code: task «%s»: fetch failed: %s (%s)" % (name, why, tail.strip()[-120:]))
                return _pa_fail_early(name, t, L, why)
            br, start = "auftrag-%s-%s" % (name, time.strftime("%Y%m%d-%H%M%S")), "refs/remotes/origin/main"
            if rs and rs.get("branch") and dk_run(["rev-parse", "--verify", "--quiet", "refs/heads/" + rs["branch"]], path)[0] == 0:
                br, start = br + "-weiter", "refs/heads/" + rs["branch"]     # «➕ Continue»: on the partial state of the last run
            elif rs:
                rs = dict(rs, session="", branch="")                   # the branch is gone: a new run (with the hint)
            br0 = br
            for k in range(2, 20):                                   # never the name of an older branch (two runs in one second)
                if dk_run(["rev-parse", "--verify", "--quiet", "refs/heads/" + br], path)[0] != 0:
                    break
                br = "%s-%d" % (br0, k)
            rc, o = dk_run(["log", "-1", "--format=%H %h %ct", "refs/remotes/origin/main"], path)
            b_ = o.split() if rc == 0 else []
            if len(b_) >= 3 and b_[2].isdigit():
                base, base_short, base_ct = b_[0], b_[1], int(b_[2])
            wt, why = pa_wt_add(path, name, br, start)
        finally:
            _pa_git_done(name)
        if not wt:
            return _pa_fail_early(name, t, L, why)
        R["wt"] = wt
        pa_task_set(name, base=base, wt=wt, wbranch=br, resume=None)  # for a restart in the middle: the rescue knows the folder
        budget = pa_budget(t, name)
        R["budget"] = budget
        pa_task_set(name, state="running", wait="", budget_used=budget, t_run=int(time.time()),
                    cost_prev=round(float(t.get("cost") or 0), 4) if rs else 0.0)     # live «cost so far»: the runs before «➕ Continue»
        log_event("sys", "Claude Code: task «%s» runs in %s (budget $%.2f, Claude Code %s, %d task(s) at the same time)" % (name, wt, budget, pc_version() or "?", len(PC["runs"])))
        if float(t.get("budget") or PA_DEF_BUDGET) > PA_BIG_BUDGET:
            pa_push(trf("▶ Claude Code: task «{t}» with budget ${b} starts now.", L, t=t.get("title", name), b="%.2f" % float(t.get("budget"))))
        res = pa_run_claude(wt, name, t.get("text", ""), budget, resume=rs, title=t.get("title") or name, mins=pa_mins(t))
        pa_cost(res.get("cost"), name)
        if res.get("why") == "time limit reached":                   # never a failure: park, wait for «➕ Continue with more time»
            br = _pa_park_wt(path, wt, name)
            _pa_finish(name, "time", err="", branch=br, cost=res.get("cost"), resume_next={"branch": br, "session": res.get("session") or "", "why": "time"})
            log_event("sys", "Claude Code: task «%s» reached its time limit of %d min - waits for more time (branch %s, session %s)"
                      % (name, pa_mins(t), br or "-", "yes" if res.get("session") else "no"))
            pa_push("⏳ " + trf("Claude Code: task «{t}» reached the time limit of {m} min - continue? (Settings → System & updates → Developer copy: ➕ Continue with more time)",
                               L, t=t.get("title", name), m=pa_mins(t)))
            return
        if res.get("why") == "budget reached":                       # never a failure: park, wait for «➕ Continue with more budget»
            br = _pa_park_wt(path, wt, name)
            _pa_finish(name, "budget", err="", branch=br, cost=res.get("cost"), resume_next={"branch": br, "session": res.get("session") or "", "why": "budget"})
            log_event("sys", "Claude Code: task «%s» reached its budget $%.2f - waits for more budget (branch %s, session %s)"
                      % (name, float(t.get("budget") or PA_DEF_BUDGET), br or "-", "yes" if res.get("session") else "no"))
            pa_push("⚠ " + trf("Claude Code: task «{t}» reached the budget ${b} - continue with +50 %? (Settings → System & updates → Developer copy: ➕ Continue with more budget)",
                               L, t=t.get("title", name), b="%.2f" % float(t.get("budget") or PA_DEF_BUDGET)))
            return
        if res.get("why") == "no API credit":                        # nothing to submit: wait for credit (not a failure)
            br = _pa_park_wt(path, wt, name)
            _pa_finish(name, "credit", err="", branch=br)
            log_event("sys", "Claude Code: task «%s» waits for API credit (Anthropic: credit balance too low)" % name)
            pa_push("⚠ " + trf("Claude Code: task «{t}» (budget ${b}) waits for API credit - top up the credit or let the chat solve it, then «↻ Start again».",
                               L, t=t.get("title", name), b="%.2f" % float(t.get("budget") or PA_DEF_BUDGET)))
            return
        pa_task_set(name, state="sending", cost=res.get("cost"))
        ch, _bs, _bc = dk_changes(wt)
        if not res.get("why"):                                       # «fertig» only when nothing says otherwise (07.12.2026)
            grund = pa_verdict(res, [x["path"] for x in ch if x["path"] != PA_REPORT and not PA_SKIP_FILES.match(x["path"])])
            if grund:
                res = dict(res, why="not finished", why_txt=grund)
                log_event("sys", "Claude Code: task «%s» ended without being done: %s" % (name, grund[:120]))
        ok_, ref = pa_submit(wt, name, t, res, ch, base_short, base_ct, budget)
        br = _pa_park_wt(path, wt, name)
        link = "%s/%s/tree/%s" % (dk_gh_web(), DK_REPO, ref) if ok_ else ""
        cost = "$%.2f" % res["cost"] if res.get("cost") is not None else "?"
        if ok_ and not res.get("why"):
            _pa_finish(name, "done", ref=ref, link=link, branch=br, err="")
            msg = trf("Claude Code: task «{t}» done ({c}) - submission {ref}", L, t=t.get("title", name), c=cost, ref=ref)
        else:
            why = res.get("why") or ""
            if why == "not finished":                               # the reason in the words of Claude Code (one line of its report)
                why = " ".join(str(res.get("why_txt") or "").split())[:160] or why
            if not ok_:
                why = (tr(why, L) + " · " if why else "") + tr("submission failed", L) + ": " + tr(ref, L)
            else:
                why = tr(why, L)
            _pa_finish(name, "failed", ref=ref if ok_ else "", link=link, branch=br, err=why)
            msg = trf("Claude Code: task «{t}» not finished ({why}, {c}) - {ref}", L, t=t.get("title", name), why=why, c=cost,
                      ref=ref if ok_ else tr("the changes stay on the Pi in the branch", L) + " " + br)
        if res.get("throttled"):
            msg += " · " + tr("throttled (protection on)", L)
        log_event("sys", "Claude Code: task «%s» %s (cost %s, %d s, branch %s%s)" % (name, "done" if ok_ and not res.get("why") else "not finished: " + (res.get("why") or "submission failed"),
                                                                             cost, res.get("secs", 0), br or "-", ", " + ref if ok_ else ""))
        pa_push(("✓ " if ok_ and not res.get("why") else "⚠ ") + msg + (" " + link if link else ""))
        pa_chat("🛠 " + msg + (" · " + link if link else ""))
    except Exception as e:
        log_event("sys", "Claude Code: task «%s» broke off (%s)" % (name, e.__class__.__name__))
        br = ""
        try:
            br = _pa_park_wt(path, wt, name) if wt and os.path.exists(wt) else ""
        except Exception:
            pass
        _pa_finish(name, "failed", err="Claude Code reported an error", **({"branch": br} if br else {}))
        pa_push("⚠ " + trf("Claude Code: task «{t}» not finished ({why}, {c}) - {ref}", L, t=t.get("title", name), why=tr("Claude Code reported an error", L), c="?", ref="–"))
    finally:
        _pa_git_done(name)
        with PC["lock"]:
            PC["runs"].pop(name, None)
        PC.get("live", {}).pop(name, None)                           # the live info of this run is gone with it


# ---- one state for the web page and the window ----------------------------------------------------------------------------------------
# ---- the list: hide finished tasks (owner 07.12.2026) ----------------------------------------------------------------------------
def pa_hidden(t, now=None):
    """why a finished task is not shown in the list (owner 07.12.2026): "hand" (× / «🧹 Hide finished»), "moved" (done / failed /
    cancelled / declined and its folder is no longer in auftraege/ on main), "erledigt" (failed / cancelled here, but done on GitHub:
    pa_hide_remote_done, owner 09.12.2026), "auto" («done» 24 h ago); "" = shown. Only the display:
    the task stays in the memory and in «seen», so it never comes back as «new»; submissions on GitHub stay as they are."""
    t = t or {}
    if t.get("state") not in PA_ENDED:
        return ""                                                    # running, new, waiting (budget, time, credit, «Nach:»): always shown
    if t.get("hid"):
        return str(t["hid"])
    try:
        te = float(t.get("t_end") or 0)
    except (TypeError, ValueError):
        te = 0.0
    if t.get("state") == "done" and te > 0 and (time.time() if now is None else now) - te >= PA_HIDE_DONE_S:
        return "auto"
    return ""


def pa_hide_remote_done(limit=PA_HIDE_CHECK_N):
    """owner 09.12.2026: cards of tasks that are already done hide themselves. «failed» / «cancelled» here, still shown, but done
    on GitHub (auftraege/erledigt/<name>/auftrag.md on main ends with «fertig», or a submission of this task says «Ergebnis: fertig»):
    hidden ("erledigt"). Only the display, only GET on GitHub; at most `limit` tasks per check (the oldest check first); a task whose
    check found nothing is asked again after PA_HIDE_CHECK_S. Declined ones stay as they are (shown until their folder moved)."""
    now = time.time()
    with PC["lock"]:
        d = pa_mem()
        cand = sorted(((float(t.get("t_hchk") or 0), n) for n, t in d["tasks"].items()
                       if t.get("state") in ("failed", "cancelled") and not t.get("hid")
                       and now - float(t.get("t_hchk") or 0) >= PA_HIDE_CHECK_S))[:max(0, int(limit))]
    if not cand:
        return []
    refs, got, asked = {}, [], []
    for _t, n in cand:
        try:
            if _pa_remote_done(n, refs):
                got.append(n)
            elif refs.get("ok"):
                asked.append(n)                                      # GitHub answered: no need to ask again soon
        except Exception as e:
            log_event("sys", "Claude Code: done on GitHub? «%s»: %s" % (n, e.__class__.__name__))
    if got or asked:
        with PC["lock"]:
            d = pa_mem()
            for n in got:
                t = d["tasks"].get(n)
                if t and t.get("state") in ("failed", "cancelled") and not t.get("hid"):
                    t["hid"] = "erledigt"
            for n in asked:
                if n in d["tasks"]:
                    d["tasks"][n]["t_hchk"] = int(now)
            pa_mem_put(d)
    if got:
        log_event("sys", "Claude Code: done on GitHub, hidden in the list: " + ", ".join(got)[:160])
    return got


def pa_hide(name=None):
    """× for one finished task (name) or «🧹 Hide finished» for all of them (name None / "")"""
    n = str(name or "")
    with PC["lock"]:
        d = pa_mem()
        if n:
            t = d["tasks"].get(n)
            if not t or t.get("state") not in PA_ENDED:
                return False, "Only finished tasks can be hidden.", 0
            names = [n]
        else:
            names = [k for k, t in d["tasks"].items() if t.get("state") in PA_ENDED and not pa_hidden(t)]
        for k in names:
            d["tasks"][k]["hid"] = "hand"
            if PA_NAME.match(k):                                     # never «new» again (also after the list was trimmed)
                s = d.get("seen") if isinstance(d.get("seen"), dict) else {}
                s.setdefault(k, str(d["tasks"][k].get("sha") or ""))
                d["seen"] = _pa_seen_cap(s)
        pa_mem_put(d)
    if names:
        log_event("sys", "Claude Code: %d finished task(s) hidden in the list (%s)" % (len(names), ", ".join(names[:5])[:120]))
    return True, ("Task «{t}» hidden." if n else "Finished tasks hidden: {k}."), len(names)


_PA_STATES = {"budget": "task waits for more budget", "time": "⏳ task waits for more time","credit": "task waits for API credit", "new": "task new", "declined": "task declined", "waiting": "task waiting", "running": "task running", "sending": "task sending",
              "done": "task done", "failed": "task failed", "cancelled": "task cancelled"}


# ---- browser tests for the Pi-Claude: Playwright + Chromium (owner 09.12.2026: «Playwright und Git-Name auf dem Pi, damit Einsendungen
# getestet kommen»). Optional, only after a question, as the MoveEye user, without sudo: an own venv (--system-site-packages: it sees
# cv2 / numpy / flask of the system, nothing of the system is changed - no --break-system-packages), pip install playwright, the
# Chromium of Playwright (~/.cache/ms-playwright), then a start probe. The runs of the tasks get its bin/ first in PATH: «python3 …»
# of Claude Code is then this python and the «--browser» tests can run. Missing system libraries need root once - only a hint.
PW_FREE = 1200 * 1024 * 1024           # pip + Chromium (arm64 about 400 MB unpacked) + headroom
PW_STEP_S = {"venv": 300.0, "pip": 900.0, "browser": 1500.0, "probe": 120.0}
PW_PROBE = ("import sys\nfrom playwright.sync_api import sync_playwright\nwith sync_playwright() as p:\n"
            "    b = p.chromium.launch()\n    pg = b.new_page()\n    pg.set_content('<p id=x>ok</p>')\n"
            "    print('PW-OK', pg.inner_text('#x'), b.version)\n    b.close()\n")


def pw_dir():
    return os.path.join(dk_home(), ".local", "share", "moveeye", "pw-venv")


def pw_python():
    return os.path.join(pw_dir(), "bin", "python3")


def pw_ready():
    """the venv is there and its start probe passed (mark file) -> the Chromium version, "" otherwise"""
    try:
        with open(os.path.join(pw_dir(), ".moveeye_pw_ok"), encoding="utf-8") as f:
            v = f.read(80).strip()
    except OSError:
        return ""
    return v if v and _pc_exe(pw_python()) else ""


def pa_pw_env():
    """for the runs of the tasks: this venv first in PATH (python3 = the one with Playwright) - {} when not set up"""
    if not pw_ready():
        return {}
    return {"PW_BIN": os.path.join(pw_dir(), "bin"), "PLAYWRIGHT_BROWSERS_PATH": os.path.join(dk_home(), ".cache", "ms-playwright")}


def pw_arch_ok():
    import platform
    m = (platform.machine() or "").lower()
    return m in ("aarch64", "arm64", "x86_64", "amd64") or bool(os.environ.get("MW_TEST_PW_PY"))


def pw_why():
    """"" = may set up the browser tests now, otherwise the English reason"""
    why = dk_platform()
    if why:
        return why
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        return "MoveEye runs as root - the browser tests would belong to root. Set them up as your user."
    if not pw_arch_ok():
        return "Browser tests need a 64-bit system (Raspberry Pi OS 64-bit) - Playwright has no Chromium for 32-bit ARM."
    if PC["pw"].get("state") == "running":
        return "The browser tests are being set up …"
    if PC["runs"]:
        return "Another task is running."
    if not dk_quiet():
        return "Not during an alarm - try again in a few minutes."
    if PC["inst"].get("state") == "running" or pc_other_install():
        return "Another installation is running - try again in a few minutes."
    if (STATE.get("net") or {}).get("online") is False:
        return "No internet - try again with internet."
    if dk_free(dk_home()) < PW_FREE:
        return "Not enough free space for the browser tests (at least 1.2 GB needed)."
    return ""


def _pw_cmd(args, step, log, env):
    """one step with its time limit (the whole process group is stopped at the limit) -> exit code (124 = time limit)"""
    PC["pw"]["step"] = step
    with open(log, "ab") as lf:
        lf.write(("\n### %s: %s\n" % (step, " ".join(args[:4]))).encode("utf-8"))
        lf.flush()
        try:
            pr = subprocess.Popen(args, cwd=dk_home(), env=env, stdin=subprocess.DEVNULL, stdout=lf, stderr=subprocess.STDOUT, start_new_session=True)
        except OSError:
            return 127
        try:
            return pr.wait(timeout=PW_STEP_S.get(step, 600.0))
        except subprocess.TimeoutExpired:
            for sg in (_pcsig.SIGTERM, _pcsig.SIGKILL):
                try:
                    os.killpg(pr.pid, sg)
                except OSError:
                    pass
                try:
                    pr.wait(timeout=10)
                    break
                except subprocess.TimeoutExpired:
                    pass
            return 124


def _pw_work():
    W = PC["pw"]
    t0 = time.time()
    od = os.path.join(DATA_DIR, "pi_claude")
    os.makedirs(od, exist_ok=True)
    log = os.path.join(od, "browser_tests.log.txt")
    open(log, "w").close()
    env = {k: v for k, v in os.environ.items() if not re.search(r"KEY|TOKEN|SECRET|PASS", k, re.I)}
    env.update(HOME=dk_home(), NO_COLOR="1", TERM="dumb", PIP_DISABLE_PIP_VERSION_CHECK="1",
               PLAYWRIGHT_BROWSERS_PATH=os.path.join(dk_home(), ".cache", "ms-playwright"))
    base = os.environ.get("MW_TEST_PW_PY") or "python3"       # tests: a stand-in for python3 (venv / pip / playwright / probe)
    py = pw_python()
    why, ok_, ver = "", False, ""
    try:
        os.remove(os.path.join(pw_dir(), ".moveeye_pw_ok"))
    except OSError:
        pass
    try:
        os.makedirs(os.path.dirname(pw_dir()), exist_ok=True)
        rc = 0 if _pc_exe(py) else _pw_cmd([base, "-m", "venv", "--system-site-packages", pw_dir()], "venv", log, env)
        if rc != 0 or not _pc_exe(py):
            why = "python3 -m venv failed - in a terminal once: sudo apt install python3-venv"
        else:
            rc = _pw_cmd([py, "-m", "pip", "install", "--upgrade", "playwright"], "pip", log, env)
            if rc != 0:
                why = "pip could not install Playwright (internet? space?) - see the log."
            else:
                rc = _pw_cmd([py, "-m", "playwright", "install", "chromium"], "browser", log, env)
                if rc != 0:
                    why = "Playwright could not load Chromium (internet? space?) - see the log."
                else:
                    pf = os.path.join(od, "pw_probe.py")
                    with open(pf, "w", encoding="utf-8") as f:
                        f.write(PW_PROBE)
                    rc = _pw_cmd([py, pf], "probe", log, env)
                    out = open(log, encoding="utf-8", errors="replace").read()[-4000:]
                    m = re.search(r"PW-OK ok (\S+)", out)
                    if rc == 0 and m:
                        ok_, ver = True, m.group(1)[:40]
                    elif re.search(r"(?i)missing (system )?(libraries|dependencies)|install-deps|error while loading shared libraries", out):
                        why = "Chromium does not start: system libraries are missing. Once in a terminal: sudo {py} -m playwright install-deps chromium"
                    else:
                        why = "Chromium does not start - see the log."
        if rc == 124:
            why = "A step took too long - stopped. Try again later."
    except Exception as e:
        why = "Setting up the browser tests failed - see the log."
        log_event("sys", "Claude Code: browser tests: %s" % e.__class__.__name__)
    secs = int(time.time() - t0)
    if ok_:
        with open(os.path.join(pw_dir(), ".moveeye_pw_ok"), "w", encoding="utf-8") as f:
            f.write(ver + "\n")
        log_event("sys", "Claude Code: browser tests set up (Playwright, Chromium %s, %d s, by the administrator)" % (ver, secs))
        W.update(state="done", step="", t_end=time.time())
        PC.update(msg="Browser tests ready (Chromium {v}). Tasks of the Pi-Claude run the browser tests now.", err="", fmt={"v": ver})
    else:
        tail = " | ".join(pc_scrub(x) for x in open(log, encoding="utf-8", errors="replace").read().strip().splitlines()[-3:] if x.strip())[:400] if os.path.isfile(log) else ""
        log_event("sys", "Claude Code: browser tests not set up: %s (%d s)%s" % (why, secs, (" - " + tail) if tail else ""))
        W.update(state="failed", step="", t_end=time.time())
        PC.update(msg="", err=why, fmt={"py": py.replace(dk_home(), "~", 1)})
    return ok_


def pw_install(confirm=False, wait=False):
    """«🌐 Set up browser tests»: -> (started, English message / reason)"""
    if confirm is not True:
        return False, "Please confirm first."
    with PC["lock"]:
        why = pw_why()
        if why:
            return False, why
        PC["pw"] = {"state": "running", "step": "", "t0": time.time()}
        PC.update(msg="", err="")
    log_event("sys", "Claude Code: setting up browser tests (Playwright + Chromium in %s, user %s, by the administrator)" % (pw_dir(), pc_user()))
    if wait:
        _pw_work()
    else:
        threading.Thread(target=_pw_work, daemon=True, name="pi-claude-browser").start()
    return True, "Setting up the browser tests …"


def pc_state(lang=None):
    L = norm_lang(lang) if lang else cur_lang()
    plat = dk_platform()
    s = {"claude": bool(pc_claude()) if not plat else False, "version": "", "key": False, "mwkey": bool(pc_mw_key()), "short": False, "path": False}
    lines = []
    if plat:
        lines.append(tr(plat, L))
    else:
        if s["claude"]:
            s["version"] = pc_version()
            lines.append(trf("Claude Code: installed ({v})", L, v=s["version"] or "?"))
        else:
            lines.append(trf("Claude Code is not installed. Official way (in a terminal on the Pi): {cmd} - then open a new terminal and check with: claude --version", L, cmd=PC_INSTALL))
        I = PC["inst"]
        if I.get("state") == "running":
            lines.append(trf("⬇ Installing Claude Code … ({step}, {s} s)", L, step=tr("download" if I.get("step") == "download" else "installation script runs", L),
                             s=int(time.time() - float(I.get("t0") or time.time()))))
        kf = pc_key_file()
        s["key"] = bool(kf)
        lines.append(tr("Key: taken over from MoveEye (~/.config/claude-api/key)", L) if kf and kf == pc_mw_key() else
                     tr("Key: in ~/.config/claude-api/key (not the one of MoveEye)", L) if kf else
                     tr("Key: not taken over yet", L) if s["mwkey"] else tr("Key: MoveEye has no Anthropic key (Blinki › Cloud, format «Anthropic Messages»)", L))
        if s["claude"]:
            pc_api_sync()
        s["short"], s["path"] = pc_short_ok(), pc_path_ok()
        lines.append(tr("Shortcut claude-api: ready", L) if s["short"] else tr("Shortcut claude-api: not there yet", L))
        W_ = PC["pw"]
        if W_.get("state") == "running":
            lines.append(trf("🌐 Setting up browser tests … ({step}, {s} s)", L, step=tr({"venv": "own Python folder", "pip": "Playwright", "browser": "Chromium (large download)",
                                                                                  "probe": "start probe"}.get(W_.get("step"), "preparing"), L),
                             s=int(time.time() - float(W_.get("t0") or time.time()))))
        else:
            pv_ = pw_ready()
            lines.append(trf("Browser tests: ready (Chromium {v})", L, v=pv_) if pv_ else tr("Browser tests: not set up (tasks run without browser tests)", L))
    tasks, now_ = [], time.time()
    for n, t in sorted(pa_mem()["tasks"].items(), key=lambda kv: (kv[1].get("state") != "new", -float(kv[1].get("t_end") or kv[1].get("t_seen") or 0))):
        st = t.get("state") or "new"
        stt = tr(_PA_STATES.get(st, st), L)
        if st == "waiting" and t.get("wait"):
            stt += " (" + tr(t["wait"], L) + ")"
        if t.get("cost") is not None and st in ("done", "failed", "sending", "budget", "time"):
            stt += " · " + trf("cost ${c}", L, c="%.2f" % float(t["cost"]))
        if t.get("err") and st in ("failed", "cancelled"):
            stt += " · " + tr(t["err"], L)
        if t.get("ref"):
            stt += " · " + t["ref"]
        R = PC["runs"].get(n) or {}
        if st == "running" and R.get("held"):
            stt = "⏸ " + tr("held during the alarm - continues afterwards" if R["held"] == "alarm" else "held: the protection is on (only one runs) - continues afterwards", L)
        elif st == "running" and R.get("thr"):
            stt += " · " + tr("throttled (protection on)", L)
        miss = pa_deps_missing(t) if st == "new" else []
        if st == "new" and t.get("paused"):
            stt = "⏸ " + tr("paused", L) + " (" + t["paused"] + ")"
        elif miss:
            stt = "⏸ " + trf("waits for {x}", L, x=", ".join(miss))
        bad = st == "new" and not t.get("origin_ok") and not t.get("anyway")
        if bad:
            stt = "⚠ " + (tr("origin not checked yet (GitHub did not answer)", L) if t.get("origin_err") or "origin_ok" not in t else
                          trf("Origin unknown: last changed by {w} - not an allowed sender", L, w=t.get("origin") or "?")) + " · " + stt
        if st == "new" and t.get("auto_skip"):
            stt += " · " + tr("not started automatically", L) + ": " + tr(t["auto_skip"], L)
        elif t.get("auto") and st != "new":
            stt += " · " + tr("accepted automatically", L)
        nach = t.get("nach") or []
        live = pa_live_lines(pa_live(n, t, now_), L) if st == "running" else []
        tasks.append({"name": n, "title": t.get("title") or n, "state": st, "state_t": stt, "live": live, "link": t.get("link") or "", "deps": miss, "origin_bad": bad,
                      "ended": st in PA_ENDED, "hidden": bool(pa_hidden(t, now_)),
                      "sub": trf("from {von} · budget ${b} · time limit {m} min", L, von=t.get("von") or "?", b="%.2f" % float(t.get("budget") or PA_DEF_BUDGET), m=pa_mins(t))
                      + (" · " + trf("after: {x}", L, x=", ".join(nach)) if nach else "") + (" · " + t["files"] if t.get("files") else "")})
    path, _w = dk_check_dir()
    raw = str(CFG.get("devcopy_dir") or "")
    fmt = dict(PC.get("fmt") or {})
    inst = PC["inst"].get("state") == "running"
    can_i = not plat and not s["claude"] and not inst and not (hasattr(os, "geteuid") and os.geteuid() == 0)
    pw_run = PC["pw"].get("state") == "running"
    au = pa_auto()
    nhid = len([1 for k in tasks if k["hidden"]])
    return {"ok": True, "can": not plat, "can_install": can_i, "pw_ready": bool(pw_ready()) if not plat else False, "pw_running": pw_run,
            "can_pw": not plat and not pw_run and pw_arch_ok() and not (hasattr(os, "geteuid") and os.geteuid() == 0), "nhid": nhid, "nend": len([1 for k in tasks if k["ended"] and not k["hidden"]]), "auto": au["on"], "installing": inst, "setup": s, "lines": lines, "tasks": tasks,
            "running": ", ".join(PC["runs"]), "full": pa_full(), "senders": str(CFG.get("pa_senders") or ""), "par": pa_par(), "par_max": PA_PAR_MAX, "polling": PC["polling"],
            "last": (trf("last checked: {t}", L, t=time.strftime("%H:%M", time.localtime(PC["poll_ok"]))) if PC["poll_ok"] else tr("not checked yet", L)),
            "msg": _dk_t(PC["msg"], L, fmt) if PC["msg"] else "", "err": _dk_t(PC["err"], L, fmt) if PC["err"] else "",
            "cmd": "cd " + (raw if raw.startswith("~") else path or raw) + " && claude-api",
            "t": {k: tr(v, L) for k, v in (("setup", "🤖 Set up Claude Code"), ("how", "With the API key (costs go to the key, not to your subscription):"),
                                           ("confirm", "Take over the Anthropic key stored in MoveEye into ~/.config/claude-api/key (only readable by you) and create the shortcut claude-api? Normal «claude» stays with your subscription."),
                                           ("tasks", "📋 Tasks for Claude Code"), ("check", "🔄 Check now"), ("none", "No open tasks."), ("start", "▶ Start"),
                                           ("decline", "Decline"), ("cancel", "⏹ Cancel"), ("install", "⬇ Install Claude Code"), ("retry", "↻ Start again"), ("more", "➕ Continue with more budget"), ("moretime", "➕ Continue with more time"),("auto", "🤖 Accept tasks myself"),
                                           ("anote", PA_ANOTE), ("par", "Tasks at the same time"),
                                           ("tnote", PA_TNOTE), ("hideall", "🧹 Hide finished"), ("hide1", "Hide this finished task"),
                                           ("show", "show"), ("unshow", "hide again"), ("anyway", "Origin unknown – ▶ Start anyway"),
                                           ("anyconfirm", "This task does not come from an allowed sender. Start it anyway? Claude Code then works with your keys on this Pi - only if you know where the task comes from."),
                                           ("senders", "Allowed senders of tasks (one per line: name, e-mail or GitHub name)"),
                                           ("sendnote", "Only their tasks start by themselves (who changed auftrag.md last on GitHub). Others wait for «▶ Start anyway». Stays on this device."),
                                           ("ssave", "💾 Save senders"), ("pw", "🌐 Set up browser tests"), ("pwagain", "🌐 Set up browser tests again"),
                                           ("pwconfirm", "Set up browser tests for the Pi-Claude? MoveEye makes an own Python folder (~/.local/share/moveeye/pw-venv), installs Playwright with pip and loads Chromium (about 400 MB, can take 10-30 minutes) - as your user, without sudo. The system Python stays unchanged."))}
                  | {"nhid_t": trf("{n} hidden", L, n=nhid)}
                  | {"iconfirm": trf("Install Claude Code? MoveEye loads the official installation script from claude.ai (https://claude.ai/install.sh) and runs it as user {u}, without sudo (at most 10 minutes).", L, u=pc_user())}}


def pc_api(d, lang=None):
    """POST /api/piclaude and the window: setup / check / start / decline / cancel"""
    a = str((d or {}).get("action") or "")
    L = norm_lang(lang) if lang else cur_lang()
    nk = 0
    if a == "setup":
        ok_, m = pc_setup((d or {}).get("confirm"))
    elif a == "install":
        ok_, m = pc_install((d or {}).get("confirm"), wait=bool((d or {}).get("wait")) and bool(os.environ.get("MW_TEST_PC_INSTALL_URL")))
        if ok_ and PC["inst"].get("state") != "running":           # finished in this thread (tests): the result stays
            m = ""
    elif a == "pw":
        ok_, m = pw_install((d or {}).get("confirm"), wait=bool((d or {}).get("wait")) and bool(os.environ.get("MW_TEST_PW_PY")))
        if ok_ and PC["pw"].get("state") != "running":             # finished in this thread (tests): the result stays
            m = ""
    elif a == "check":
        ok_, m = pa_poll(force=True, wait=bool((d or {}).get("wait")))
        ok_ = ok_ or not m
    elif a == "start":
        ok_, m = pa_start((d or {}).get("name"))
    elif a == "start_anyway":
        ok_, m = pa_start((d or {}).get("name"), anyway=True)
    elif a == "senders":
        ok_, m, nk = pa_senders_set((d or {}).get("text"))
    elif a == "auto":
        ok_, m = pa_auto_set((d or {}).get("on"))
    elif a == "more":
        ok_, m = pa_more((d or {}).get("name"))
    elif a == "moretime":
        ok_, m = pa_more_time((d or {}).get("name"))
    elif a == "retry":
        ok_, m = pa_retry((d or {}).get("name"))
    elif a == "decline":
        ok_, m = pa_decline((d or {}).get("name"))
    elif a == "cancel":
        ok_, m = pa_cancel((d or {}).get("name"))
    elif a == "par":
        ok_, m = pa_par_set((d or {}).get("n"))
    elif a in ("hide", "hide_done"):
        ok_, m, nk = pa_hide((d or {}).get("name") if a == "hide" else None)
    else:
        ok_, m = False, "?"
    if ok_ and m:
        t = pa_mem()["tasks"].get(str((d or {}).get("name") or "")) or {}
        PC.update(msg=m, err="", fmt={"t": t.get("title") or "", "n": pa_par(), "k": nk if a in ("hide", "hide_done", "senders") else 0})
    st = pc_state(L)
    if not ok_:
        t = pa_mem()["tasks"].get(str((d or {}).get("name") or "")) or {}
        st.update(ok=False, error=_dk_t(m, L, {"n": pa_par(), "x": ", ".join(pa_deps_missing(t)) if t else ""}))
    return st


def pc_brief(lang=None):
    L = norm_lang(lang) if lang else cur_lang()
    new = sorted((t for t in pa_mem()["tasks"].values() if t.get("state") == "new"), key=lambda t: (str(t.get("title") or ""), float(t.get("t_seen") or 0)))
    if not new:
        return ""
    return trf("New task for Claude Code: «{t}» - Settings → System & updates → Developer copy.", L, t=new[0].get("title") or "?") + (" (+%d)" % (len(new) - 1) if len(new) > 1 else "")


def _639zzzzzzzt_pi_claude_routes(app, reply, body):           # + 639zzzzzzzt_pi_claude: /api/piclaude (GET state, POST actions)
    from flask import request, g

    @app.route("/api/piclaude", methods=["GET", "POST"])
    def api_piclaude():
        d = body() if request.method == "POST" else {}
        L = norm_lang(request.args.get("lang") or d.get("lang") or CFG.get("lang"))
        if getattr(g, "role", "admin") != "admin" or getattr(g, "appkey", None) or CFG.get("lock_on"):
            return reply({"ok": False, "error": tr("Only for the administrator", L)}, 403)
        if request.method == "GET" and request.args.get("brief"):
            return reply({"ok": True, "text": pc_brief(L)})
        if request.method == "POST":
            st = pc_api(d, L)
            return reply(st, 200 if st.get("ok") else 400)
        return reply(pc_state(L))

    broke = []
    with PC["lock"]:                                            # a task that ran when MoveEye stopped: not finished
        dd = pa_mem()
        for n, t in dd["tasks"].items():
            if t.get("state") in ("waiting", "running", "sending"):
                if t.get("state") in ("running", "sending"):
                    broke.append((n, t.get("title") or n, t.get("base") or "", t.get("wt") or ""))
                t.update(state="failed", err="MoveEye was restarted during the task", t_end=int(time.time()))
        pa_mem_put(dd)
    if broke and not dk_on_host():
        threading.Thread(target=pa_rescue, args=(broke,), daemon=True, name="pi-claude-rescue").start()
    if not PC["auto"] and not dk_on_host() and (os.environ.get("MW_TEST_PA_FIRST") or _is_pi() or os.path.isdir(os.path.join(dk_check_dir()[0] or "/nix", ".git"))):
        PC["auto"] = True
        threading.Thread(target=_pa_poll_loop, daemon=True, name="pi-claude-tasks").start()


ROUTE_HOOKS.append(_639zzzzzzzt_pi_claude_routes)         # Phase 2 (P8a): the web routes of this part, in part order (550)


WEB_PAGE = WEB_PAGE.replace("</body>", PC_JS + "</body>", 1)


# ---- window (Tkinter): the same under the developer copy -----------------------------------------------------------------------------
_pc_tk_build_section_base = App._build_section


def _pc_tk_build_section(self, sec, sbody, settings_parent=None):
    _pc_tk_build_section_base(self, sec, sbody, settings_parent)
    if sec != DK_SECTION:
        return
    try:
        _pc_tk_panel(self, sbody)
    except Exception as e:
        log_event("sys", f"Window: Claude Code section: {e}"[:160])


def _pc_tk_panel(app, sbody):
    s0 = pc_state()
    t = s0["t"]
    box = ttk.Frame(sbody); box.pack(fill="x", pady=(10, 0))
    ttk.Label(box, text="🤖 Claude Code").pack(anchor="w")
    lines = ttk.Label(box, text="", wraplength=330, justify="left"); lines.pack(anchor="w")

    def setup():
        from tkinter import messagebox
        if messagebox.askyesno("MoveEye", t["confirm"], parent=app.root):
            paint(pc_api({"action": "setup", "confirm": True}))
    def install():
        from tkinter import messagebox
        j = pc_state()
        if j.get("can_install") and messagebox.askyesno("MoveEye", j["t"]["iconfirm"], parent=app.root):
            paint(pc_api({"action": "install", "confirm": True}))
    def pwset():
        from tkinter import messagebox
        j = pc_state()
        if j.get("can_pw") and messagebox.askyesno("MoveEye", j["t"]["pwconfirm"], parent=app.root):
            paint(pc_api({"action": "pw", "confirm": True}))
    W = {"inst": ttk.Button(box, text=t["install"], command=install), "setup": ttk.Button(box, text=t["setup"], command=setup),
         "pw": ttk.Button(box, text=t["pw"], command=pwset)}
    W["inst"].pack(fill="x", pady=(4, 0))
    W["setup"].pack(fill="x", pady=(4, 0))
    W["pw"].pack(fill="x", pady=(4, 0))
    how = ttk.Label(box, text="", style="Mut.TLabel", wraplength=330, justify="left"); how.pack(anchor="w", pady=(4, 0))
    ttk.Label(box, text=t["tasks"]).pack(anchor="w", pady=(8, 0))
    ttk.Label(box, text=t["tnote"], style="Mut.TLabel", wraplength=330, justify="left").pack(anchor="w")
    av = tk.BooleanVar(value=bool(s0.get("auto")))

    def set_auto(*_a):
        paint(pc_api({"action": "auto", "on": bool(av.get())}))
    ttk.Checkbutton(box, text=t["auto"], variable=av, command=set_auto).pack(anchor="w", pady=(6, 0))
    ttk.Label(box, text=t["anote"], style="Mut.TLabel", wraplength=330, justify="left").pack(anchor="w")
    prow = ttk.Frame(box); prow.pack(fill="x", pady=(6, 0))
    ttk.Label(prow, text=t["par"]).pack(side="left")
    pv = tk.StringVar(value=str(s0.get("par") or 2))
    pcb = ttk.Combobox(prow, textvariable=pv, values=[str(i) for i in range(1, int(s0.get("par_max") or 4) + 1)], state="readonly", width=4)
    pcb.pack(side="left", padx=(8, 0))
    pcb.bind("<<ComboboxSelected>>", lambda _e: paint(pc_api({"action": "par", "n": int(pv.get() or 2)})))
    ttk.Button(box, text=t["check"], command=lambda: paint(pc_api({"action": "check"}))).pack(fill="x", pady=(4, 0))
    ttk.Label(box, text=t["senders"], wraplength=330, justify="left").pack(anchor="w", pady=(8, 0))      # Herkunft (P4)
    stx = tk.Text(box, height=3, width=40)
    stx.insert("1.0", s0.get("senders") or "")
    stx.pack(fill="x")
    ttk.Label(box, text=t["sendnote"], style="Mut.TLabel", wraplength=330, justify="left").pack(anchor="w")
    ttk.Button(box, text=t["ssave"], command=lambda: paint(pc_api({"action": "senders", "text": stx.get("1.0", "end")}))).pack(fill="x", pady=(4, 0))
    hrow = ttk.Frame(box); hrow.pack(fill="x", pady=(4, 0))              # «🧹 Hide finished» + «N hidden · show» (owner 07.12.2026)
    hab = ttk.Button(hrow, text=t["hideall"], command=lambda: paint(pc_api({"action": "hide_done"})))
    SH = {"on": False}
    nhl = ttk.Label(hrow, text="", style="Mut.TLabel")

    def toggle_hid():
        SH["on"] = not SH["on"]
        paint(pc_state())
    shb = ttk.Button(hrow, text=t["show"], command=toggle_hid)
    tl = ttk.Frame(box); tl.pack(fill="x")
    out = ttk.Label(box, text="", style="Mut.TLabel", wraplength=330, justify="left"); out.pack(anchor="w", pady=(4, 0))

    def paint(j):
        lines.config(text="\n".join(j["lines"]))
        if bool(av.get()) != bool(j.get("auto")):
            av.set(bool(j.get("auto")))
        if pv.get() != str(j.get("par") or 2):
            pv.set(str(j.get("par") or 2))
        how.config(text=(j["t"]["how"] + "\n" + j["cmd"]) if j["setup"].get("short") else "")
        W["setup"].state(["disabled"] if (not j["can"] or j["running"]) else ["!disabled"])
        W["inst"].state(["!disabled"] if j.get("can_install") else ["disabled"])
        if j.get("can_install") or j.get("installing"):
            W["inst"].pack(fill="x", pady=(4, 0), before=W["setup"])
        else:
            W["inst"].pack_forget()
        W["pw"].config(text=j["t"]["pwagain"] if j.get("pw_ready") else j["t"]["pw"])
        W["pw"].state(["!disabled"] if (j.get("can_pw") and not j.get("pw_running") and not j["running"]) else ["disabled"])
        for w_ in tl.winfo_children():
            w_.destroy()
        for w_ in (hab, nhl, shb):
            w_.pack_forget()
        if j.get("nend"):
            hab.pack(fill="x")
            hab.state(["!disabled"] if j["can"] else ["disabled"])
        if j.get("nhid"):
            nhl.config(text=j["t"]["nhid_t"] + " ·")
            nhl.pack(side="left", anchor="w", pady=(2, 0))
            shb.config(text=j["t"]["unshow"] if SH["on"] else j["t"]["show"])
            shb.pack(side="left", padx=(6, 0), pady=(2, 0))
        vis = [k for k in j["tasks"] if SH["on"] or not k.get("hidden")]
        if not vis:
            ttk.Label(tl, text=j["t"]["none"], style="Mut.TLabel").pack(anchor="w")
        for k in vis:
            f = ttk.Frame(tl); f.pack(fill="x", pady=(4, 0))
            top = ttk.Frame(f); top.pack(fill="x")
            if k.get("ended") and not k.get("hidden"):
                ttk.Button(top, text="×", width=2, command=lambda n=k["name"]: paint(pc_api({"action": "hide", "name": n}))).pack(side="right", anchor="n")
            ttk.Label(top, text=k["title"] + "\n" + k["sub"] + "\n" + k["state_t"] + "".join("\n" + x for x in (k.get("live") or [])), wraplength=300 if k.get("ended") else 330, justify="left",
                      style="Mut.TLabel" if k.get("hidden") else "TLabel").pack(side="left", anchor="w")
            if k["state"] == "new":
                b = ttk.Frame(f); b.pack(fill="x")
                if k.get("origin_bad"):
                    def anyway(n=k["name"]):
                        from tkinter import messagebox
                        if messagebox.askyesno("MoveEye", j["t"]["anyconfirm"], parent=app.root):
                            paint(pc_api({"action": "start_anyway", "name": n}))
                    sb = ttk.Button(b, text=j["t"]["anyway"], command=anyway)
                else:
                    sb = ttk.Button(b, text=j["t"]["start"], command=lambda n=k["name"]: paint(pc_api({"action": "start", "name": n})))
                sb.pack(side="left", expand=True, fill="x", padx=(0, 4))
                if not j["can"] or j.get("full") or k.get("deps"):
                    sb.state(["disabled"])
                ttk.Button(b, text=j["t"]["decline"], command=lambda n=k["name"]: paint(pc_api({"action": "decline", "name": n}))).pack(side="left", expand=True, fill="x")
            elif k["state"] == "budget":
                mb = ttk.Button(f, text=j["t"]["more"], command=lambda n=k["name"]: paint(pc_api({"action": "more", "name": n})))
                mb.pack(fill="x")
                if not j["can"] or j.get("full"):
                    mb.state(["disabled"])
            elif k["state"] == "time":
                tb = ttk.Button(f, text=j["t"]["moretime"], command=lambda n=k["name"]: paint(pc_api({"action": "moretime", "name": n})))
                tb.pack(fill="x")
                if not j["can"] or j.get("full"):
                    tb.state(["disabled"])
            elif k["state"] in ("failed", "cancelled", "credit") and not k.get("hidden"):
                rb = ttk.Button(f, text=j["t"]["retry"], command=lambda n=k["name"]: paint(pc_api({"action": "retry", "name": n})))
                rb.pack(fill="x")
                if not j["can"] or j.get("full"):
                    rb.state(["disabled"])
            elif k["state"] in ("waiting", "running"):
                ttk.Button(f, text=j["t"]["cancel"], command=lambda n=k["name"]: paint(pc_api({"action": "cancel", "name": n}))).pack(fill="x")
        e = j.get("error") or j.get("err")
        out.config(text=("⚠ " + e) if e else ("✓ " + j["msg"]) if j.get("msg") else j.get("last", ""))

    def tick():
        try:
            if not lines.winfo_exists():
                return
            j = pc_state()
            paint(j)
            app.root.after(3000 if (j["polling"] or j.get("installing")) else 15000 if j["running"] else 60000, tick)   # running: 15 s (19.12.2026)
        except Exception:
            pass
    paint(s0)
    app.root.after(500, tick)


# wraps: App._build_section
App._build_section = _pc_tk_build_section


def pi_claude_selftest():
    assert all(DE.get(k) and all(TRX[L].get(k) for L in ("fr", "it", "rm")) for k in _HX_PC), "texts in 5 languages"
    assert not any("ß" in v[0] for v in _HX_PC.values()), "Swiss German: no ß"
    for r in ("view", "family", "kid", "custom"):
        assert not role_allows(r, "/api/piclaude", "POST", {}) and not role_allows(r, "/api/piclaude", "GET", {}), "only the administrator"
    assert "/api/piclaude" in APPKEY_DENY_PATHS and "/api/piclaude" in LOCK_DENY_PATHS
    assert "#pcpanel" in WEB_PAGE and HELP_PAGE.count('id="pc-help"') == 2, "web card + manual de / en"
    p = pa_parse("x", "# Auftrag: Knopf grösser\n\n- **Von:** Koordinator\n- **Budget USD:** 2,50\n")
    assert p["title"] == "Knopf grösser" and p["budget"] == 2.5 and p["von"] == "Koordinator"
    assert pa_parse("x", "- **Budget USD:** 99")["budget"] == PA_MAX_BUDGET and pa_parse("x", "")["budget"] == PA_DEF_BUDGET
    assert not PA_NAME.match("../x") and not PA_NAME.match("A b") and PA_NAME.match("knopf-2")
    assert PC_INST_URL == "https://claude.ai/install.sh" and PC_INST_URL in PC_INSTALL, "only the official script"
    assert pc_install(False)[0] is False and pc_scrub("x sk-ant-api03-abcdef y") == "x sk-ant-••• y"
    assert ".pc-inst" in WEB_PAGE and "pc_install" in globals()
    assert pa_parse("x", "- **Pausiert:** ja (warten auf Elektro)")["paused"] == "ja (warten auf Elektro)" and not pa_parse("x", "- **Pausiert:** nein")["paused"]
    assert "Bash(git fetch *)" in PA_ALLOW and "Bash(git commit *)" in PA_ALLOW and "Bash(git commit *)" not in PA_DENY, "git work allowed"
    assert "Bash(git * push *)" in PA_DENY and "Bash(sudo *)" in PA_DENY and "Bash(rm *)" in PA_DENY
    assert "Bash(git push *)" in PA_DENY and "Bash(*--signieren*)" in PA_DENY and pc_setup(False)[0] is False
    assert pa_parse("x", "- **Nach:** 2026-12-06_a, auftraege/b/ (zuerst)")["nach"] == ["2026-12-06_a", "b"], "«Nach:» chain"
    assert pa_parse("x", "- **Nach:** – (keiner)")["nach"] == [] and pa_parse("x", "- **Nachtrag:** y")["nach"] == []
    assert pa_parse("x", "- **Nach:** –  <Ordner, z. B. «a-1, b-2»: startet erst …>")["nach"] == [], "the template line: no chain"
    assert pa_wt_path("abc", "/home/u/Desktop/Claude/MotionWatch") == "/home/u/Desktop/Claude/auftraege-arbeit/abc" and not pa_wt_path("../x", "/home/u/a")
    assert 1 <= pa_par() <= PA_PAR_MAX and PA_PAR_DEF == 2 and pa_par_set(9)[0] is False, "tasks at the same time 1-4"
    assert ".pc-par" in WEB_PAGE and all(k in _HX_PC for k in (PA_TNOTE, PA_ANOTE))
    assert pa_lesen("- **Lesen erlaubt:** ja") and not pa_lesen("- **Budget USD:** 3") and not pa_lesen("- **Lesen erlaubt:** nein"), "read allowed"
    assert "Bash(sudo *)" in PA_DENY and "sudo" not in PA_ALLOW_LESEN and "rm " not in PA_ALLOW_LESEN, "read allowed: nothing dangerous"
    assert PA_RUN_S == 7200 and pa_parse("x", "")["mins"] == 120 and pa_parse("x", "- **Zeitlimit Min.:** 90")["mins"] == 90, "time limit: default 120"
    assert pa_parse("x", "- **Zeitlimit Min.:** 5")["mins"] == 10 and pa_parse("x", "- **Zeitlimit Min.:** 999")["mins"] == 240 and pa_mins({}) == 120
    assert "pc-moretime" in WEB_PAGE and pa_more_time("nix")[0] is False and "time" in _PA_STATES, "«➕ Continue with more time»"
    assert pa_verdict({"report": "**Ergebnis:** fertig\n\nHinweis: bei Fehler «nicht fertig» melden; alter Lauf wurde abgebrochen"}, []) == "", "5.8.0: the line «Ergebnis: fertig» decides alone"
    assert pa_verdict({"report": "Ergebnis: nicht fertig: Vorgänger fehlt"}, ["quelle/x.py"]) == "nicht fertig: Vorgänger fehlt", "5.8.0: «Ergebnis: nicht fertig»"
    assert pa_verdict({"result": "Teil 1 nicht fertig (Exit 1) - aufgehört"}, ["quelle/x.py"]), "«nicht fertig» in the report: not done"
    assert pa_verdict({"result": "**Ergebnis:** teilweise – 3 und 4 offen"}, ["quelle/x.py"]) and PA_PARTIAL.search(
        pa_verdict({"result": "Result: partially done"}, ["quelle/x.py"])), "«teilweise» in the report: head «teilweise», not «fertig» (E4p)"
    assert not pa_verdict({"result": "Ich habe die Datei teilweise umgebaut, alles erledigt."}, ["quelle/x.py"]), "«teilweise» alone is not a result"
    assert PA_GIT_MAIL.endswith(".invalid") and "Bash(git config *)" in PA_DENY and "git commit" in PA_PROMPT, "git name without a question"
    import tempfile as _tf
    _g = _tf.mkdtemp(prefix="mw-pa-git-")
    try:
        if dk_git() and dk_run(["init", "-q"], _g)[0] == 0:
            _e = dict(os.environ)
            for _v in ("GIT_CONFIG_GLOBAL", "GIT_CONFIG_NOSYSTEM"):
                os.environ[_v] = "/dev/null" if _v == "GIT_CONFIG_GLOBAL" else "1"
            try:
                assert pa_git_ident(_g) and dk_run(["config", "user.name"], _g)[1].strip() == PA_GIT_NAME, "git name set in the copy"
                dk_run(["config", "--local", "user.name", "Eigener Name"], _g)
                assert pa_git_ident(_g) and dk_run(["config", "user.name"], _g)[1].strip() == "Eigener Name", "an own name stays"
            finally:
                os.environ.clear()
                os.environ.update(_e)
    finally:
        shutil.rmtree(_g, ignore_errors=True)
    assert pa_pw_env() == {} or pw_ready(), "browser tests only when set up"
    assert pa_verdict({"result": "Exit 1: Vorgänger fehlt"}, []) and not pa_verdict({"result": "Exit 1"}, ["quelle/x.py"]), "stopped without a change"
    assert not pa_verdict({"result": "## Geändert\n- neu: Ergebnis «nicht fertig: <Grund>»"}, ["quelle/x.py"]), "quoted text does not count"
    assert pa_verdict({}, []) == "nothing changed, no report" and not pa_verdict({"report": "## Geändert\n- bericht.md"}, ["auftraege/a/bericht.md"])
    assert pa_fertig_notiz("# Einsendung: auftrag-a\n\n- **Ergebnis:** fertig\n\n## Bericht") and not pa_fertig_notiz(
        "# Einsendung: auftrag-a\n\n- **Ergebnis:** abgebrochen (Zeitlimit 45 Min.)\n\n## Bericht\n\n- **Ergebnis:** fertig\n"), "«fertig» only in the head of notiz.md"
    assert pa_fertig_erledigt("x\n\n## Ergebnis (MoveEye)\n\n- fertig · Einsendung") and not pa_fertig_erledigt(
        "## Ergebnis (MoveEye)\n\n- fertig\n\n## Ergebnis (MoveEye)\n\n- nicht fertig: x"), "erledigt: the last result counts"
    d_ = {"tasks": {"t%02d" % i: {"state": "done", "t_end": i} for i in range(PA_KEEP_DONE + 5)}}
    pa_trim(d_)
    assert len(d_["tasks"]) == PA_KEEP_DONE and len(d_["seen"]) == PA_KEEP_DONE + 5, "trimmed tasks stay in «seen»"
    assert "kein cd" in PA_PROMPT and "einzeln" in PA_PROMPT.lower() and "Bash(cd *)" not in PA_ALLOW, "commands one at a time"
    n0 = 1000000.0
    assert not pa_hidden({"state": "done", "t_end": n0 - 3600}, n0) and pa_hidden({"state": "done", "t_end": n0 - PA_HIDE_DONE_S}, n0) == "auto", "«done»: hidden after 24 h"
    assert not pa_hidden({"state": "failed", "t_end": 1}, n0) and pa_hidden({"state": "failed", "hid": "moved"}) == "moved", "failed: only when its folder moved"
    assert pa_hidden({"state": "done", "t_end": n0, "hid": "moved"}, n0) == "moved" and pa_hidden({"state": "cancelled", "hid": "erledigt"}) == "erledigt", "done on GitHub: hidden"
    assert all(not pa_hidden({"state": x, "hid": "hand", "t_end": 1}, n0) for x in ("new", "running", "waiting", "budget", "time", "credit", "sending")), "waiting / running: always shown"
    assert pa_hide("gibt-es-nicht")[0] is False and ".pc-hideall" in WEB_PAGE and ".pc-x" in WEB_PAGE and "Ausblenden:" in HELP_PAGE, "hide: button, ×, manual"
    # live info (19.12.2026): last step without secrets, cost so far (estimate / at the end), rest time without the held time
    assert pa_step({"type": "tool_use", "name": "Read", "input": {"file_path": "/x/quelle/639zzzh_homepage.py"}}) == ["reads {x}", "639zzzh_homepage.py"]
    st_ = pa_step({"type": "tool_use", "name": "Bash", "input": {"command": "TOKEN=ghp_abcdefghijklmnop python3 x.py --key sk-ant-api03-zzzzzzzz"}})
    assert st_[0] == "runs {x}" and "ghp_" not in st_[1] and "sk-ant" not in st_[1] and "abcdefghijklmnop" not in st_[1], st_
    assert pa_step({"type": "text", "text": "geheim sk-ant-xyz"}) == ["writes its answer", ""] and pa_step({"type": "tool_result"}) is None
    _d = _tf.mkdtemp(prefix="mw-pa-live-")
    _keep = dict(PC["runs"])
    try:
        op = os.path.join(_d, "x.out.json")
        evs = [{"type": "system", "subtype": "init", "session_id": "s"},
               {"type": "assistant", "message": {"id": "m1", "model": "claude-opus-4-5", "content": [{"type": "tool_use", "name": "Edit", "input": {"file_path": "quelle/a.py"}}],
                                                 "usage": {"input_tokens": 1000000, "output_tokens": 0}}},
               {"type": "user", "message": {"content": [{"type": "tool_result", "content": "x" * 50}]}}]
        with open(op, "w", encoding="utf-8") as f:
            f.write("\n".join(json.dumps(e) for e in evs) + "\n")
        n1 = 2000000.0
        PC["runs"]["x-live"] = {"t0": n1 - 1800, "lim": 5400.0, "out": op, "held_s": 600.0, "held": "", "wt": ""}
        PC.get("live", {}).pop("x-live", None)
        lv = pa_live("x-live", {"state": "running", "budget_used": 6.0, "cost_prev": 0.0, "mins": 90}, n1)
        assert lv["rest"] == 70 and lv["lim"] == 90 and lv["step"] == ["edits {x}", "a.py"] and lv["budget"] == 6.0, lv
        assert lv["files"] is None and (lv["cost"] is None or (lv["est"] and lv["cost"] > 0)), lv
        _p = globals().get("ck_price_for") and ck_price_for("claude-opus-4-5")
        assert not _p or abs(lv["cost"] - _p[0]) < 1e-6, ("estimate: 1 million input tokens = the input price", lv, _p)
        with open(op, "a", encoding="utf-8") as f:
            f.write(json.dumps({"type": "result", "subtype": "success", "total_cost_usd": 1.2}) + "\n")
        lv = pa_live("x-live", {"state": "running", "budget_used": 6.0, "cost_prev": 0.5}, n1 + PA_LIVE_S)
        assert abs(lv["cost"] - 1.7) < 1e-9 and not lv["est"], lv
        tx_ = "\n".join(pa_live_lines(lv, "de"))
        assert "Kosten bisher: $1.70 von $6.00" in tx_ and "noch 69 von 90 Min." in tx_ and "ändert a.py" in tx_, tx_
    finally:
        PC["runs"].clear(); PC["runs"].update(_keep)
        PC.get("live", {}).pop("x-live", None)
        shutil.rmtree(_d, ignore_errors=True)
    return "only the administrator, never with an app key / in operator mode, setup / install only after confirmation, only the official install script, task fields, budget cap, git push / signing denied, hide finished tasks, texts"


SELFTEST_EXTRA.append(("Claude Code on the Pi: set up + tasks (639zzzzzzzt_pi_claude)", pi_claude_selftest))
'''
zd_exec(PI_CLAUDE_PY, "639zzzzzzzt_pi_claude.py")


# ---- the manual: one paragraph after the developer copy ------------------------------------------------------------------------------
HELP_PC = {
    "de": '<p id="pc-help"><b>🤖 Claude Code auf dem Pi (Einstellungen → System & Updates → Entwickler-Kopie, nur Administrator):</b> «Claude Code einrichten» zeigt, ob Claude Code installiert ist (sonst installiert «⬇ Claude Code installieren» es nach einer Rückfrage auf dem offiziellen Weg <code>curl -fsSL https://claude.ai/install.sh | bash</code>: Skript von claude.ai, als dein Benutzer, ohne sudo, höchstens 10 Min., nie während eines Alarms oder neben einer anderen Installation), übernimmt nach einer Rückfrage den in MoveEye hinterlegten Anthropic-Schlüssel (Blinki fragen → Cloud, Format «Anthropic Messages») nach <code>~/.config/claude-api/key</code> (nur für dich lesbar) und legt den Kurzbefehl <code>claude-api</code> an: er setzt den Schlüssel nur für diesen Aufruf und gibt in der Entwickler-Kopie die Regeln <code>CLAUDE_PI.md</code> mit. Das normale <code>claude</code> bleibt bei deinem Abo. <b>📋 Aufträge:</b> Liegt auf GitHub ein neuer Auftrag unter <code>auftraege/</code>, zeigt MoveEye ihn hier (und als Push). Er läuft nur nach deinem Klick auf «▶ Starten» und nie während eines Alarms. Mit «🤖 Aufträge selbst annehmen» (ab Werk an) starten neue Aufträge ohne Klick, solange kein Alarm läuft (nicht mit «Pausiert: ja» in der auftrag.md); Push bei Start und Ende, «wartet auf Guthaben», wenn das API-Guthaben fehlt. Claude Code arbeitet dann in einem eigenen Arbeitsordner (Zeitlimit aus dem Auftrag, Standard 120 Min., 10 bis 240, angehaltene Zeit zählt nicht; am Zeitlimit gestoppt: «⏳ wartet auf mehr Zeit» und «➕ Weiter mit mehr Zeit» (×1.5); Budget aus dem Auftrag, Standard 5, höchstens 30 US-Dollar; am Budget gestoppt: «wartet auf mehr Budget» und «➕ Weiter mit mehr Budget» (×1.5), dazu das Monatsbudget der Cloud-Kosten), danach kommt das Ergebnis mit Bericht und Kosten als Einsendung <code>einsendung/…</code> auf GitHub, als Push und als Zeile im Claude-Chat. «⏹ Abbrechen» hält ihn an; auch dann kommt ein Bericht. <b>Während er läuft:</b> Die Liste hier und die Karte «📨 Pi-Aufträge» zeigen den letzten Schritt (z. B. «liest 639zzzh_homepage.py», nur Werkzeug und Dateiname), die Kosten bisher von seinem Budget («≈» = geschätzt aus den Token-Zahlen, genau erst am Schluss), die Restzeit vom Zeitlimit (angehaltene Zeit zählt nicht) und wie viele Dateien geändert sind – höchstens alle 15–20 Sekunden aufgefrischt. Push ins Thema «Claude» bei fertig, bei Fehler oder Abbruch (auch wenn er gar nicht starten konnte) und bei «wartet auf mehr Zeit / Budget». <b>Gleichzeitig:</b> «Aufträge gleichzeitig» 1–4 (Standard 2); jeder Auftrag arbeitet in einem eigenen Arbeitsordner neben der Entwickler-Kopie (<code>auftraege-arbeit/&lt;name&gt;</code>, git worktree), die Kopie bleibt für dich frei. Ist der Schutz an, läuft höchstens einer, gedrosselt (niedrigste Priorität, ein Kern; Push «▶ läuft gedrosselt»), die anderen werden angehalten und laufen nach dem Ausschalten weiter; bei einem Alarm werden alle angehalten und danach fortgesetzt. «Nach: &lt;ordner&gt;» in der auftrag.md: startet erst, wenn dieser Auftrag fertig eingesandt ist («⏸ wartet auf …»). «fertig» gibt es nur, wenn der Bericht nicht «nicht fertig» sagt und – ohne geänderte Datei – nicht von Abbruch spricht; sonst «nicht fertig: Grund». Ein Auftrag, den MoveEye einmal gesehen hat, startet nie mehr von selbst (nochmal nur mit «↻ Nochmal starten»). Das Monatsbudget gilt für alle zusammen. <b>Ausblenden:</b> «🧹 Erledigte ausblenden» über der Liste (oder «×» bei einem Eintrag) blendet beendete Aufträge aus (fertig, nicht fertig, abgebrochen, abgelehnt); laufende, neue und wartende bleiben. Von selbst: beendete sofort, sobald ihr Ordner auf main nicht mehr unter <code>auftraege/</code> liegt (nach <code>erledigt/</code> verschoben); nicht fertige und abgebrochene auch, sobald der Auftrag auf GitHub fertig erledigt ist (fertige Einsendung); «fertig» sonst nach 24 Stunden. «N ausgeblendet · anzeigen» zeigt sie wieder (nur die Anzeige). Ausgeblendete kommen nie mehr als «neu» zurück; die Einsendungen auf GitHub bleiben. <b>Herkunft:</b> Ein Auftrag startet nur, wenn der letzte Commit an seiner <code>auftrag.md</code> auf GitHub von einem erlaubten Absender stammt (Liste «Erlaubte Absender» auf diesem Gerät, ab Werk aus den erledigten Aufträgen). Sonst wartet er mit «Herkunft unbekannt – ▶ trotzdem starten» (nur auf deinen Klick) und MoveEye schickt einen Hinweis. <b>🌐 Browser-Tests:</b> «🌐 Browser-Tests einrichten» (nach einer Rückfrage, als dein Benutzer, ohne sudo) legt einen eigenen Python-Ordner <code>~/.local/share/moveeye/pw-venv</code> mit Playwright und Chromium an (rund 400 MB, nur 64-Bit-System); danach laufen in den Aufträgen auch die Browser-Tests. Das System-Python bleibt unverändert. <b>Git-Name:</b> Hat die Entwickler-Kopie keinen git-Namen, trägt MoveEye «MoveEye Pi-Claude» mit einer Adresse ohne Postfach (<code>pi-claude@moveeye.invalid</code>) nur für diese Kopie ein – so kann Claude Code ohne Rückfrage committen.</p>',
    "en": '<p id="pc-help"><b>🤖 Claude Code on the Pi (Settings → System & updates → Developer copy, administrator only):</b> «Set up Claude Code» shows whether Claude Code is installed (otherwise «⬇ Install Claude Code» installs it after a question the official way <code>curl -fsSL https://claude.ai/install.sh | bash</code>: script from claude.ai, as your user, without sudo, at most 10 min, never during an alarm or next to another installation), takes over after a question the Anthropic key stored in MoveEye (Ask Blinki → Cloud, format «Anthropic Messages») into <code>~/.config/claude-api/key</code> (readable only by you) and creates the shortcut <code>claude-api</code>: it sets the key only for this call and passes the rules <code>CLAUDE_PI.md</code> in the developer copy. Normal <code>claude</code> stays with your subscription. <b>📋 Tasks:</b> when there is a new task under <code>auftraege/</code> on GitHub, MoveEye shows it here (and as a push). It runs only after your click on «▶ Start» and never during an alarm. With «🤖 Accept tasks myself» (on by default) new tasks start without a click as long as there is no alarm (not with «Pausiert: ja» in auftrag.md); a push at start and end, «waits for API credit» when the API credit is missing. Claude Code then works in its own work folder (time limit from the task, by default 120 min, 10 to 240, held time does not count; stopped at the time limit: «⏳ waits for more time» and «➕ Continue with more time» (×1.5); budget from the task, by default 5, at most 30 US dollars; stopped at the budget: «waits for more budget» and «➕ Continue with more budget» (×1.5), plus the monthly budget of the cloud costs); afterwards the result with report and cost comes as a submission <code>einsendung/…</code> on GitHub, as a push and as a line in the Claude chat. «⏹ Cancel» stops it; a report comes then too. <b>While it runs:</b> the list here and the card «📨 Pi tasks» show the last step (e.g. «reads 639zzzh_homepage.py», only the tool and the file name), the cost so far of its budget («≈» = estimated from the token counts, exact only at the end), the time left of the time limit (held time does not count) and how many files are changed – refreshed at most every 15–20 seconds. A push to the topic «Claude» when it is done, on an error or a stop (also when it could not even start) and on «waits for more time / budget». <b>At the same time:</b> «Tasks at the same time» 1–4 (default 2); each task works in its own work folder next to the developer copy (<code>auftraege-arbeit/&lt;name&gt;</code>, git worktree), the copy stays free for you. While the protection is on at most one runs, slowed down (lowest priority, one core; push «▶ runs throttled»), the others are held and continue after it is switched off; during an alarm all are held and continue afterwards. «Nach: &lt;folder&gt;» in auftrag.md: starts only when that task has been submitted as done («⏸ waits for …»). «done» only when the report does not say «not finished» and – without a changed file – does not speak of stopping; otherwise «not finished: reason». A task MoveEye has seen once never starts by itself again (again only with «↻ Start again»). The monthly budget applies to all together. <b>Hide:</b> «🧹 Hide finished» above the list (or «×» on an entry) hides finished tasks (done, not finished, cancelled, declined); running, new and waiting ones stay. By itself: finished ones at once when their folder on main is no longer under <code>auftraege/</code> (moved to <code>erledigt/</code>); not finished and cancelled ones also as soon as the task is done on GitHub (a finished submission); «done» otherwise after 24 hours. «N hidden · show» shows them again (only the display). Hidden tasks never come back as «new»; the submissions on GitHub stay. <b>Origin:</b> a task only starts when the last commit of its <code>auftrag.md</code> on GitHub comes from an allowed sender (list «Allowed senders» on this device, by default from the finished tasks). Otherwise it waits with «Origin unknown – ▶ Start anyway» (only on your click) and MoveEye sends a notice. <b>🌐 Browser tests:</b> «🌐 Set up browser tests» (after a question, as your user, without sudo) makes an own Python folder <code>~/.local/share/moveeye/pw-venv</code> with Playwright and Chromium (about 400 MB, 64-bit system only); afterwards the tasks run the browser tests too. The system Python stays unchanged. <b>Git name:</b> when the developer copy has no git name, MoveEye sets «MoveEye Pi-Claude» with an address without a mailbox (<code>pi-claude@moveeye.invalid</code>) for this copy only – so Claude Code can commit without a question.</p>',
    "fr": '<p id="pc-help"><b>🤖 Claude Code sur le Pi (Réglages → Système et mises à jour → Copie de développement, administrateur seulement) :</b> «Configurer Claude Code» montre si Claude Code est installé (sinon «⬇ Installer Claude Code» l’installe après confirmation par la voie officielle <code>curl -fsSL https://claude.ai/install.sh | bash</code> : script de claude.ai, avec ton utilisateur, sans sudo, 10 min au plus, jamais pendant une alarme ni à côté d’une autre installation), reprend après confirmation la clé Anthropic enregistrée dans MoveEye (Demander à Blinki → Cloud, format «Anthropic Messages») dans <code>~/.config/claude-api/key</code> (lisible seulement par toi) et crée le raccourci <code>claude-api</code> : il fixe la clé seulement pour cet appel et transmet dans la copie de développement les règles <code>CLAUDE_PI.md</code>. Le <code>claude</code> normal reste avec ton abonnement. <b>📋 Tâches :</b> s’il y a une nouvelle tâche sous <code>auftraege/</code> sur GitHub, MoveEye la montre ici (et par notification). Elle ne démarre qu’après ton clic sur «▶ Démarrer» et jamais pendant une alarme. Avec «🤖 Accepter les tâches soi-même» (activé par défaut), les nouvelles tâches démarrent sans clic tant qu’il n’y a pas d’alarme (pas avec «Pausiert: ja» dans auftrag.md) ; notification au début et à la fin, «attend du crédit API» si le crédit manque. Claude Code travaille alors dans son propre dossier de travail (limite de temps de la tâche, par défaut 120 min, de 10 à 240, le temps en pause ne compte pas ; arrêtée à la limite de temps : «⏳ attend plus de temps» et «➕ Continuer avec plus de temps» (×1,5) ; budget de la tâche, par défaut 5, au plus 30 dollars US ; arrêtée au budget : «attend plus de budget» et «➕ Continuer avec plus de budget» (×1,5), plus le budget mensuel des coûts cloud) ; ensuite le résultat avec rapport et coûts arrive comme envoi <code>einsendung/…</code> sur GitHub, par notification et comme ligne dans le chat Claude. «⏹ Annuler» l’arrête ; un rapport arrive quand même. <b>Pendant qu’elle tourne :</b> la liste ici et la carte «📨 Tâches du Pi» montrent la dernière étape (p. ex. «lit 639zzzh_homepage.py», seulement l’outil et le nom du fichier), le coût jusqu’ici sur son budget («≈» = estimé d’après les jetons, exact seulement à la fin), le temps restant de la limite (le temps en pause ne compte pas) et le nombre de fichiers modifiés – actualisé au plus toutes les 15–20 secondes. Notification dans le sujet «Claude» quand elle est terminée, en cas d’erreur ou d’arrêt (aussi si elle n’a même pas pu démarrer) et pour «attend plus de temps / budget». <b>En même temps :</b> «Tâches en même temps» 1–4 (par défaut 2) ; chaque tâche travaille dans son propre dossier de travail à côté de la copie de développement (<code>auftraege-arbeit/&lt;nom&gt;</code>, git worktree), la copie reste libre pour toi. Si la protection est active, une seule tourne au plus, ralentie (priorité la plus basse, un cœur ; notification «▶ tourne ralentie»), les autres sont mises en pause et continuent après l’arrêt ; pendant une alarme, toutes sont mises en pause puis reprennent. «Nach: &lt;dossier&gt;» dans auftrag.md : démarre seulement quand cette tâche a été envoyée comme terminée («⏸ attend …»). «terminé» seulement si le rapport ne dit pas «pas terminé» et – sans fichier modifié – ne parle pas d’arrêt ; sinon «pas terminé : raison». Une tâche que MoveEye a vue une fois ne redémarre jamais d’elle-même (seulement avec «↻ Relancer»). Le budget mensuel vaut pour toutes ensemble. <b>Masquer :</b> «🧹 Masquer les terminées» au-dessus de la liste (ou «×» sur une entrée) masque les tâches terminées (terminée, pas terminée, annulée, refusée) ; celles en cours, nouvelles et en attente restent. D’elles-mêmes : les tâches finies tout de suite dès que leur dossier sur main n’est plus sous <code>auftraege/</code> (déplacé dans <code>erledigt/</code>) ; celles pas terminées et annulées aussi dès que la tâche est terminée sur GitHub (un envoi terminé) ; «terminée» sinon après 24 heures. «N masquée(s) · afficher» les montre à nouveau (seulement l’affichage). Les tâches masquées ne reviennent jamais comme «nouvelles» ; les envois sur GitHub restent. <b>Origine :</b> une tâche ne démarre que si le dernier commit de son <code>auftrag.md</code> sur GitHub vient d’un expéditeur autorisé (liste «Expéditeurs autorisés» sur cet appareil, par défaut tirée des tâches terminées). Sinon elle attend avec «Origine inconnue – ▶ Démarrer quand même» (seulement sur ton clic) et MoveEye envoie un avis. <b>🌐 Tests navigateur :</b> «🌐 Configurer les tests navigateur» (après confirmation, avec ton utilisateur, sans sudo) crée un dossier Python propre <code>~/.local/share/moveeye/pw-venv</code> avec Playwright et Chromium (environ 400 Mo, système 64 bits seulement) ; ensuite les tâches exécutent aussi les tests navigateur. Le Python du système reste inchangé. <b>Nom git :</b> si la copie de développement n’a pas de nom git, MoveEye inscrit «MoveEye Pi-Claude» avec une adresse sans boîte aux lettres (<code>pi-claude@moveeye.invalid</code>) pour cette copie seulement – ainsi Claude Code peut faire des commits sans question.</p>',
    "it": '<p id="pc-help"><b>🤖 Claude Code sul Pi (Impostazioni → Sistema e aggiornamenti → Copia per sviluppo, solo amministratore):</b> «Configura Claude Code» mostra se Claude Code è installato (altrimenti «⬇ Installa Claude Code» lo installa dopo conferma per la via ufficiale <code>curl -fsSL https://claude.ai/install.sh | bash</code>: script da claude.ai, con il tuo utente, senza sudo, al massimo 10 min, mai durante un allarme o accanto a un’altra installazione), riprende dopo conferma la chiave Anthropic salvata in MoveEye (Chiedi a Blinki → Cloud, formato «Anthropic Messages») in <code>~/.config/claude-api/key</code> (leggibile solo da te) e crea il comando breve <code>claude-api</code>: imposta la chiave solo per questa chiamata e passa nella copia per sviluppo le regole <code>CLAUDE_PI.md</code>. Il <code>claude</code> normale resta con il tuo abbonamento. <b>📋 Incarichi:</b> se su GitHub c’è un nuovo incarico in <code>auftraege/</code>, MoveEye lo mostra qui (e con una notifica). Parte solo dopo il tuo clic su «▶ Avvia» e mai durante un allarme. Con «🤖 Accettare gli incarichi da solo» (attivo di fabbrica) i nuovi incarichi partono senza clic finché non c’è un allarme (non con «Pausiert: ja» in auftrag.md); notifica all’inizio e alla fine, «aspetta credito API» se manca il credito. Claude Code lavora allora nella propria cartella di lavoro (limite di tempo dall’incarico, di default 120 min, da 10 a 240, il tempo in pausa non conta; fermato al limite di tempo: «⏳ aspetta più tempo» e «➕ Continua con più tempo» (×1,5); budget dall’incarico, di default 5, al massimo 30 dollari USA; fermato al budget: «aspetta più budget» e «➕ Continua con più budget» (×1,5), più il budget mensile dei costi cloud); poi il risultato con rapporto e costi arriva come invio <code>einsendung/…</code> su GitHub, come notifica e come riga nella chat Claude. «⏹ Interrompi» lo ferma; anche allora arriva un rapporto. <b>Mentre gira:</b> l’elenco qui e la scheda «📨 Incarichi del Pi» mostrano l’ultimo passo (p. es. «legge 639zzzh_homepage.py», solo lo strumento e il nome del file), il costo finora sul suo budget («≈» = stimato dai token, esatto solo alla fine), il tempo rimanente del limite (il tempo in pausa non conta) e quanti file sono modificati – aggiornato al massimo ogni 15–20 secondi. Notifica nell’argomento «Claude» quando è finito, in caso di errore o interruzione (anche se non è nemmeno potuto partire) e per «aspetta più tempo / budget». <b>Contemporaneamente:</b> «Incarichi contemporaneamente» 1–4 (di default 2); ogni incarico lavora in una propria cartella di lavoro accanto alla copia per sviluppo (<code>auftraege-arbeit/&lt;nome&gt;</code>, git worktree), la copia resta libera per te. Se la protezione è attiva ne gira al massimo uno, rallentato (priorità minima, un core; notifica «▶ gira rallentato»), gli altri vengono fermati e continuano dopo lo spegnimento; durante un allarme vengono fermati tutti e poi ripresi. «Nach: &lt;cartella&gt;» in auftrag.md: parte solo quando quell’incarico è stato inviato come finito («⏸ aspetta …»). «finito» solo se il rapporto non dice «non finito» e – senza file modificati – non parla di interruzione; altrimenti «non finito: motivo». Un incarico che MoveEye ha visto una volta non riparte mai da solo (solo con «↻ Riavvia»). Il budget mensile vale per tutti insieme. <b>Nascondere:</b> «🧹 Nascondi i conclusi» sopra l’elenco (o «×» su una voce) nasconde gli incarichi conclusi (finito, non finito, interrotto, rifiutato); quelli in corso, nuovi e in attesa restano. Da soli: quelli conclusi subito appena la loro cartella su main non è più in <code>auftraege/</code> (spostata in <code>erledigt/</code>); quelli non finiti e interrotti anche appena l’incarico è finito su GitHub (un invio finito); «finito» altrimenti dopo 24 ore. «N nascosti · mostra» li mostra di nuovo (solo la visualizzazione). Gli incarichi nascosti non tornano mai come «nuovi»; gli invii su GitHub restano. <b>Provenienza:</b> un incarico parte solo se l’ultimo commit del suo <code>auftrag.md</code> su GitHub viene da un mittente consentito (elenco «Mittenti consentiti» su questo dispositivo, di default dagli incarichi conclusi). Altrimenti aspetta con «Provenienza sconosciuta – ▶ Avvia comunque» (solo con il tuo clic) e MoveEye invia un avviso. <b>🌐 Test del browser:</b> «🌐 Configura i test del browser» (dopo conferma, con il tuo utente, senza sudo) crea una propria cartella Python <code>~/.local/share/moveeye/pw-venv</code> con Playwright e Chromium (circa 400 MB, solo sistema a 64 bit); poi gli incarichi eseguono anche i test del browser. Il Python di sistema resta invariato. <b>Nome git:</b> se la copia per sviluppo non ha un nome git, MoveEye imposta «MoveEye Pi-Claude» con un indirizzo senza casella (<code>pi-claude@moveeye.invalid</code>) solo per questa copia – così Claude Code può fare commit senza domande.</p>',
    "rm": '<p id="pc-help"><b>🤖 Claude Code sin il Pi (Parameters → Sistem ed actualisaziuns → Copia da svilup, mo administratur):</b> «Configurar Claude Code» mussa, sche Claude Code è installà (uschiglio installescha «⬇ Installar Claude Code» el suenter ina dumonda sin la via uffiziala <code>curl -fsSL https://claude.ai/install.sh | bash</code>: script da claude.ai, sco tes utilisader, senza sudo, maximalmain 10 min., mai durant in alarm u sper in’autra installaziun), surpiglia suenter ina dumonda la clav Anthropic memorisada en MoveEye (Dumandar Blinki → Cloud, format «Anthropic Messages») en <code>~/.config/claude-api/key</code> (mo ti la pos leger) e creescha il cumond curt <code>claude-api</code>: el metta la clav mo per quest clom e dat en la copia da svilup las reglas <code>CLAUDE_PI.md</code>. Il <code>claude</code> normal resta cun tes abunament. <b>📋 Incumbensas:</b> sch’i dat sin GitHub ina nova incumbensa sut <code>auftraege/</code>, la mussa MoveEye qua (ed sco push). Ella va mo suenter tes clic sin «▶ Cumenzar» e mai durant in alarm. Cun «🤖 Acceptar incumbensas sez» (activà da fabrica) cumenzan novas incumbensas senza clic, uschè ditg che nagin alarm va (betg cun «Pausiert: ja» en auftrag.md); push al cumenzament ed a la fin, «spetga sin credit API» sch’il credit manca. Claude Code lavura lura en ses atgen ordinatur da lavur (limita da temp da l’incumbensa, sco standard 120 min., 10 fin 240, il temp fermà na quinta betg; fermada a la limita da temp: «⏳ spetga sin dapli temp» e «➕ Cuntinuar cun dapli temp» (×1,5); budget da l’incumbensa, sco standard 5, maximalmain 30 dollars US; fermada al budget: «spetga sin dapli budget» e «➕ Cuntinuar cun dapli budget» (×1,5), ultra il budget mensil dals custs cloud); suenter vegn il resultat cun rapport e custs sco tramessa <code>einsendung/…</code> sin GitHub, sco push e sco lingia en il chat Claude. «⏹ Interrumper» al ferma; er lura vegn in rapport. <b>Durant ch’ella va:</b> la glista qua e la carta «📨 Incumbensas dal Pi» mussan il davos pass (p. ex. «legia 639zzzh_homepage.py», mo l’utensil ed il num da la datoteca), ils custs fin ussa da ses budget («≈» = stimà tenor ils tokens, exact pir a la fin), il temp restant da la limita (il temp fermà na quinta betg) e quantas datotecas èn midadas – actualisà maximalmain mintga 15–20 secundas. Push en il tema «Claude» cura ch’ella è finida, tar in sbagl u in’interrupziun (er sch’ella n’ha gnanc pudì cumenzar) e tar «spetga sin dapli temp / budget». <b>A medem temp:</b> «Incumbensas a medem temp» 1–4 (sco standard 2); mintga incumbensa lavura en in atgen ordinatur da lavur sper la copia da svilup (<code>auftraege-arbeit/&lt;num&gt;</code>, git worktree), la copia resta libra per tai. Sch’il protecziun è activà, va maximalmain ina, plaunsieu (prioritad la pli bassa, in nucleus; push «▶ va plaunsieu»), las autras vegnan fermadas e cuntinueschan suenter la deactivaziun; durant in alarm vegnan tut fermadas e cuntinueschan suenter. «Nach: &lt;ordinatur&gt;» en auftrag.md: cumenza pir cura che questa incumbensa è tramessa sco finida («⏸ spetga sin …»). «finì» dat i mo, sch’il rapport na di betg «betg finì» e – senza datoteca midada – na discurra betg d’interrumper; uschiglio «betg finì: motiv». Ina incumbensa che MoveEye ha vis ina giada na cumenza mai pli sezza (mo cun «↻ Cumenzar danovamain»). Il budget mensil vala per tut ensemen. <b>Zuppentar:</b> «🧹 Zuppentar las terminadas» sur la glista (u «×» tar ina endataziun) zuppenta incumbensas terminadas (finì, betg finì, interrutta, refusada); quellas che van, novas e quellas che spetgan restan. Sezzas: las terminadas immediat, uschè spert che lur ordinatur sin main n’è betg pli sut <code>auftraege/</code> (spustà en <code>erledigt/</code>); quellas betg finidas ed interruttas er, uschè spert che l’incumbensa è finida sin GitHub (ina tramessa finida); «finì» uschiglio suenter 24 uras. «N zuppentadas · mussar» las mussa puspè (mo la visualisaziun). Incumbensas zuppentadas na returnan mai sco «novas»; las tramessas sin GitHub restan. <b>Derivanza:</b> Ina incumbensa cumenza mo, sch’il davos commit da sia <code>auftrag.md</code> sin GitHub deriva d’in speditur permess (glista «Spediturs permess» sin quest apparat, sco standard da las incumbensas terminadas). Uschiglio spetga ella cun «Derivanza nunenconuschenta – ▶ Tuttina cumenzar» (mo sin tes clic) e MoveEye trametta in avis. <b>🌐 Tests dal navigatur:</b> «🌐 Configurar ils tests dal navigatur» (suenter ina dumonda, sco tes utilisader, senza sudo) creescha in agen ordinatur Python <code>~/.local/share/moveeye/pw-venv</code> cun Playwright e Chromium (circa 400 MB, mo sistem da 64 bit); suenter fan las incumbensas er ils tests dal navigatur. Il Python dal sistem resta nunmidà. <b>Num git:</b> sche la copia da svilup n’ha nagin num git, inscriva MoveEye «MoveEye Pi-Claude» cun ina adressa senza chascha da brevs (<code>pi-claude@moveeye.invalid</code>) mo per questa copia – uschia po Claude Code far commits senza dumonda.</p>',
}


def _help_pc(doc, lang):
    if 'id="pc-help"' in doc:
        return doc
    i = doc.find('id="dk-help"')
    if i < 0:
        return doc
    j = doc.find("</p>", i)
    return doc[:j + 4] + HELP_PC[lang] + doc[j + 4:] if j >= 0 else doc


_hp_en_pc = HELP_PAGE.find('<div lang="en">')
if _hp_en_pc > 0:
    HELP_PAGE = _help_pc(HELP_PAGE[:_hp_en_pc], "de") + _help_pc(HELP_PAGE[_hp_en_pc:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_pc(HELP_X[_L], _L)


# ---- texts (de / fr / it / rm; the key is the English text) ---------------------------------------------------------------------
_HX_PC = {
    "Origin unknown – ▶ Start anyway": ("Herkunft unbekannt – ▶ trotzdem starten", "Origine inconnue – ▶ Démarrer quand même", "Provenienza sconosciuta – ▶ Avvia comunque",
        "Derivanza nunenconuschenta – ▶ Tuttina cumenzar"),
    "This task does not come from an allowed sender. Start it anyway? Claude Code then works with your keys on this Pi - only if you know where the task comes from.": (
        "Dieser Auftrag stammt nicht von einem erlaubten Absender. Trotzdem starten? Claude Code arbeitet dann mit deinen Schlüsseln auf diesem Pi – nur, wenn du weisst, woher der Auftrag kommt.",
        "Cette tâche ne vient pas d’un expéditeur autorisé. La démarrer quand même ? Claude Code travaille alors avec tes clés sur ce Pi – seulement si tu sais d’où vient la tâche.",
        "Questo incarico non viene da un mittente consentito. Avviarlo comunque? Claude Code lavora poi con le tue chiavi su questo Pi – solo se sai da dove viene l’incarico.",
        "Questa incumbensa na deriva betg d’in speditur permess. Tuttina cumenzar? Claude Code lavura lura cun tias clavs sin quest Pi – mo sche ti sas, danunder che l’incumbensa vegn."),
    "Allowed senders of tasks (one per line: name, e-mail or GitHub name)": ("Erlaubte Absender von Aufträgen (eine Zeile pro Eintrag: Name, E-Mail oder GitHub-Name)",
        "Expéditeurs autorisés des tâches (un par ligne : nom, e-mail ou nom GitHub)", "Mittenti consentiti degli incarichi (uno per riga: nome, e-mail o nome GitHub)",
        "Spediturs permess d’incumbensas (ina lingia per endataziun: num, e-mail u num GitHub)"),
    "Only their tasks start by themselves (who changed auftrag.md last on GitHub). Others wait for «▶ Start anyway». Stays on this device.": (
        "Nur deren Aufträge starten von selbst (wer auftrag.md auf GitHub zuletzt geändert hat). Andere warten auf «▶ trotzdem starten». Bleibt auf diesem Gerät.",
        "Seules leurs tâches démarrent toutes seules (qui a modifié auftrag.md en dernier sur GitHub). Les autres attendent «▶ Démarrer quand même». Reste sur cet appareil.",
        "Solo i loro incarichi partono da soli (chi ha modificato auftrag.md per ultimo su GitHub). Gli altri aspettano «▶ Avvia comunque». Resta su questo dispositivo.",
        "Mo lur incumbensas cumenzan da sasezzas (tgi che ha midà l’ultima giada auftrag.md sin GitHub). Autras spetgan sin «▶ Tuttina cumenzar». Resta sin quest apparat."),
    "💾 Save senders": ("💾 Absender speichern", "💾 Enregistrer les expéditeurs", "💾 Salva i mittenti", "💾 Memorisar ils spediturs"),
    "Allowed senders saved: {k} - open tasks are checked again on the next look (🔄 Check now).": (
        "Erlaubte Absender gespeichert: {k} – offene Aufträge werden beim nächsten Prüfen neu geprüft (🔄 Jetzt prüfen).",
        "Expéditeurs autorisés enregistrés : {k} – les tâches ouvertes sont revérifiées à la prochaine vérification (🔄 Vérifier maintenant).",
        "Mittenti consentiti salvati: {k} – gli incarichi aperti vengono ricontrollati al prossimo controllo (🔄 Controlla ora).",
        "Spediturs permess memorisads: {k} – incumbensas avertas vegnan controlladas danovamain la proxima giada (🔄 Controllar ussa)."),
    "At most 50 senders of at most 120 characters each.": ("Höchstens 50 Absender mit je höchstens 120 Zeichen.", "Au plus 50 expéditeurs de 120 caractères au plus chacun.",
        "Al massimo 50 mittenti di al massimo 120 caratteri ciascuno.", "Maximalmain 50 spediturs cun mintgamai maximalmain 120 caracters."),
    "Origin unknown: not from an allowed sender - only «▶ Start anyway» (your click) starts it.": (
        "Herkunft unbekannt: nicht von einem erlaubten Absender – nur «▶ trotzdem starten» (dein Klick) startet ihn.",
        "Origine inconnue : pas d’un expéditeur autorisé – seul «▶ Démarrer quand même» (ton clic) la démarre.",
        "Provenienza sconosciuta: non da un mittente consentito – solo «▶ Avvia comunque» (il tuo clic) lo avvia.",
        "Derivanza nunenconuschenta: betg d’in speditur permess – mo «▶ Tuttina cumenzar» (tes clic) la cumenza."),
    "origin not checked yet (GitHub did not answer)": ("Herkunft noch nicht geprüft (GitHub antwortete nicht)", "origine pas encore vérifiée (GitHub n’a pas répondu)",
        "provenienza non ancora controllata (GitHub non ha risposto)", "derivanza anc betg controllada (GitHub n’ha betg respundì)"),
    "Origin unknown: last changed by {w} - not an allowed sender": ("Herkunft unbekannt: zuletzt geändert von {w} – kein erlaubter Absender",
        "Origine inconnue : modifiée en dernier par {w} – pas un expéditeur autorisé", "Provenienza sconosciuta: modificato per ultimo da {w} – non è un mittente consentito",
        "Derivanza nunenconuschenta: l’ultima giada midà da {w} – nagin speditur permess"),
    "⚠ New task «{t}» from an unknown sender ({w}) - does not start by itself. Settings → System & updates → Developer copy: «Origin unknown – ▶ Start anyway» or Decline.": (
        "⚠ Neuer Auftrag «{t}» von einem unbekannten Absender ({w}) – startet nicht von selbst. Einstellungen → System & Updates → Entwickler-Kopie: «Herkunft unbekannt – ▶ trotzdem starten» oder Ablehnen.",
        "⚠ Nouvelle tâche «{t}» d’un expéditeur inconnu ({w}) – ne démarre pas toute seule. Réglages → Système et mises à jour → Copie de développement : «Origine inconnue – ▶ Démarrer quand même» ou Refuser.",
        "⚠ Nuovo incarico «{t}» da un mittente sconosciuto ({w}) – non parte da solo. Impostazioni → Sistema e aggiornamenti → Copia per sviluppo: «Provenienza sconosciuta – ▶ Avvia comunque» o Rifiuta.",
        "⚠ Nova incumbensa «{t}» d’in speditur nunenconuschent ({w}) – na cumenza betg da sasezza. Parameters → Sistem ed actualisaziuns → Copia da svilup: «Derivanza nunenconuschenta – ▶ Tuttina cumenzar» u Refusar."),
    "Claude Code: installed ({v})": ("Claude Code: installiert ({v})", "Claude Code : installé ({v})", "Claude Code: installato ({v})", "Claude Code: installà ({v})"),
    "Claude Code is not installed. Official way (in a terminal on the Pi): {cmd} - then open a new terminal and check with: claude --version": (
        "Claude Code ist nicht installiert. Offizieller Weg (im Terminal auf dem Pi): {cmd} – danach ein neues Terminal öffnen und prüfen mit: claude --version",
        "Claude Code n’est pas installé. Voie officielle (dans un terminal sur le Pi) : {cmd} – puis ouvrir un nouveau terminal et vérifier avec : claude --version",
        "Claude Code non è installato. Via ufficiale (in un terminale sul Pi): {cmd} – poi apri un nuovo terminale e verifica con: claude --version",
        "Claude Code n’è betg installà. Via uffiziala (en in terminal sin il Pi): {cmd} – lura avrir in nov terminal e controllar cun: claude --version"),
    "Key: taken over from MoveEye (~/.config/claude-api/key)": ("Schlüssel: aus MoveEye übernommen (~/.config/claude-api/key)", "Clé : reprise de MoveEye (~/.config/claude-api/key)",
        "Chiave: ripresa da MoveEye (~/.config/claude-api/key)", "Clav: surpigliada da MoveEye (~/.config/claude-api/key)"),
    "Key: in ~/.config/claude-api/key (not the one of MoveEye)": ("Schlüssel: in ~/.config/claude-api/key (nicht der von MoveEye)",
        "Clé : dans ~/.config/claude-api/key (pas celle de MoveEye)", "Chiave: in ~/.config/claude-api/key (non quella di MoveEye)",
        "Clav: en ~/.config/claude-api/key (betg quella da MoveEye)"),
    "Key: not taken over yet": ("Schlüssel: noch nicht übernommen", "Clé : pas encore reprise", "Chiave: non ancora ripresa", "Clav: anc betg surpigliada"),
    "Key: MoveEye has no Anthropic key (Blinki › Cloud, format «Anthropic Messages»)": ("Schlüssel: MoveEye hat keinen Anthropic-Schlüssel (Blinki › Cloud, Format «Anthropic Messages»)",
        "Clé : MoveEye n’a pas de clé Anthropic (Blinki › Cloud, format «Anthropic Messages»)", "Chiave: MoveEye non ha una chiave Anthropic (Blinki › Cloud, formato «Anthropic Messages»)",
        "Clav: MoveEye n’ha nagina clav Anthropic (Blinki › Cloud, format «Anthropic Messages»)"),
    "Shortcut claude-api: ready": ("Kurzbefehl claude-api: bereit", "Raccourci claude-api : prêt", "Comando breve claude-api: pronto", "Cumond curt claude-api: pront"),
    "Shortcut claude-api: not there yet": ("Kurzbefehl claude-api: noch nicht da", "Raccourci claude-api : pas encore là", "Comando breve claude-api: non ancora presente",
        "Cumond curt claude-api: anc betg qua"),
    "🤖 Set up Claude Code": ("🤖 Claude Code einrichten", "🤖 Configurer Claude Code", "🤖 Configura Claude Code", "🤖 Configurar Claude Code"),
    "Take over the Anthropic key stored in MoveEye into ~/.config/claude-api/key (only readable by you) and create the shortcut claude-api? Normal «claude» stays with your subscription.": (
        "Den in MoveEye hinterlegten Anthropic-Schlüssel nach ~/.config/claude-api/key übernehmen (nur für dich lesbar) und den Kurzbefehl claude-api anlegen? Das normale «claude» bleibt bei deinem Abo.",
        "Reprendre la clé Anthropic enregistrée dans MoveEye dans ~/.config/claude-api/key (lisible seulement par toi) et créer le raccourci claude-api ? Le «claude» normal reste avec ton abonnement.",
        "Riprendere la chiave Anthropic salvata in MoveEye in ~/.config/claude-api/key (leggibile solo da te) e creare il comando breve claude-api? Il «claude» normale resta con il tuo abbonamento.",
        "Surpigliar la clav Anthropic memorisada en MoveEye en ~/.config/claude-api/key (mo ti la pos leger) e crear il cumond curt claude-api? Il «claude» normal resta cun tes abunament."),
    "Please confirm first.": ("Bitte zuerst bestätigen.", "Merci de confirmer d’abord.", "Per favore conferma prima.", "Per plaschair l’emprim confermar."),
    "MoveEye has no Anthropic key - first enter it in «Ask Blinki» → ⚙️ Blinki settings (format «Anthropic Messages»).": (
        "MoveEye hat keinen Anthropic-Schlüssel – zuerst unter «Blinki fragen» → ⚙️ Blinki-Einstellungen eingeben (Format «Anthropic Messages»).",
        "MoveEye n’a pas de clé Anthropic – saisis-la d’abord sous «Demander à Blinki» → ⚙️ Réglages de Blinki (format «Anthropic Messages»).",
        "MoveEye non ha una chiave Anthropic – inseriscila prima in «Chiedi a Blinki» → ⚙️ Impostazioni di Blinki (formato «Anthropic Messages»).",
        "MoveEye n’ha nagina clav Anthropic – l’emprim endatar sut «Dumandar Blinki» → ⚙️ Parameters da Blinki (format «Anthropic Messages»)."),
    "~/.local/bin/claude-api exists and was not made by MoveEye - nothing changed.": ("~/.local/bin/claude-api gibt es schon und stammt nicht von MoveEye – nichts geändert.",
        "~/.local/bin/claude-api existe déjà et ne vient pas de MoveEye – rien n’a été modifié.", "~/.local/bin/claude-api esiste già e non viene da MoveEye – nulla è stato modificato.",
        "~/.local/bin/claude-api exista gia e na deriva betg da MoveEye – nagut midà."),
    "Could not write the file - see the log.": ("Die Datei konnte nicht geschrieben werden – siehe Protokoll.", "Le fichier n’a pas pu être écrit – voir le journal.",
        "Non è stato possibile scrivere il file – vedi il protocollo.", "La datoteca n’ha betg pudì vegnir scritta – vesair il protocol."),
    "Set up: key taken over, shortcut claude-api ready.": ("Eingerichtet: Schlüssel übernommen, Kurzbefehl claude-api bereit.", "Configuré : clé reprise, raccourci claude-api prêt.",
        "Configurato: chiave ripresa, comando breve claude-api pronto.", "Configurà: clav surpigliada, cumond curt claude-api pront."),
    "Set up: key taken over, shortcut claude-api ready. ~/.bashrc extended (~/.local/bin in PATH) - open a new terminal.": (
        "Eingerichtet: Schlüssel übernommen, Kurzbefehl claude-api bereit. ~/.bashrc ergänzt (~/.local/bin im PATH) – ein neues Terminal öffnen.",
        "Configuré : clé reprise, raccourci claude-api prêt. ~/.bashrc complété (~/.local/bin dans le PATH) – ouvre un nouveau terminal.",
        "Configurato: chiave ripresa, comando breve claude-api pronto. ~/.bashrc completato (~/.local/bin nel PATH) – apri un nuovo terminale.",
        "Configurà: clav surpigliada, cumond curt claude-api pront. ~/.bashrc cumplettà (~/.local/bin en il PATH) – avrir in nov terminal."),
    "With the API key (costs go to the key, not to your subscription):": ("Mit dem API-Schlüssel (Kosten gehen auf den Schlüssel, nicht aufs Abo):",
        "Avec la clé API (les coûts vont sur la clé, pas sur l’abonnement) :", "Con la chiave API (i costi vanno sulla chiave, non sull’abbonamento):",
        "Cun la clav API (ils custs van sin la clav, betg sin l’abunament):"),
    "📋 Tasks for Claude Code": ("📋 Aufträge für Claude Code", "📋 Tâches pour Claude Code", "📋 Incarichi per Claude Code", "📋 Incumbensas per Claude Code"),
    "🔄 Check now": ("🔄 Jetzt prüfen", "🔄 Vérifier maintenant", "🔄 Controlla ora", "🔄 Controllar ussa"),
    "No open tasks.": ("Keine offenen Aufträge.", "Aucune tâche ouverte.", "Nessun incarico aperto.", "Naginas incumbensas avertas."),
    "▶ Start": ("▶ Starten", "▶ Démarrer", "▶ Avvia", "▶ Cumenzar"),
    "Decline": ("Ablehnen", "Refuser", "Rifiuta", "Refusar"),
    "⏹ Cancel": ("⏹ Abbrechen", "⏹ Annuler", "⏹ Interrompi", "⏹ Interrumper"),
    "last checked: {t}": ("zuletzt geprüft: {t}", "dernière vérification : {t}", "ultimo controllo: {t}", "controllà l’ultima giada: {t}"),
    "not checked yet": ("noch nicht geprüft", "pas encore vérifié", "non ancora controllato", "anc betg controllà"),
    "from {von} · budget ${b}": ("von {von} · Budget ${b}", "de {von} · budget ${b}", "da {von} · budget ${b}", "da {von} · budget ${b}"),
    "cost ${c}": ("Kosten ${c}", "coût ${c}", "costo ${c}", "custs ${c}"),
    "task new": ("neu", "nouvelle", "nuovo", "nova"),
    "task declined": ("abgelehnt", "refusée", "rifiutato", "refusada"),
    "task waiting": ("wartet", "en attente", "in attesa", "spetga"),
    "task running": ("Claude Code arbeitet …", "Claude Code travaille …", "Claude Code sta lavorando …", "Claude Code lavura …"),
    "task sending": ("Ergebnis wird eingesandt …", "envoi du résultat …", "invio del risultato …", "il resultat vegn tramess …"),
    "task done": ("fertig", "terminée", "finito", "finì"),
    "task failed": ("nicht fertig", "pas terminée", "non finito", "betg finì"),
    "task cancelled": ("abgebrochen", "annulée", "interrotto", "interrut"),
    "the protection is on": ("der Schutz ist an", "la protection est active", "la protezione è attiva", "il protecziun è activà"),
    "an alarm is going on": ("ein Alarm läuft", "une alarme est en cours", "è in corso un allarme", "in alarm è en funcziun"),
    "the developer copy is busy": ("die Entwickler-Kopie ist beschäftigt", "la copie de développement est occupée", "la copia per sviluppo è occupata", "la copia da svilup è occupada"),
    "Claude Code is not installed - see above.": ("Claude Code ist nicht installiert – siehe oben.", "Claude Code n’est pas installé – voir ci-dessus.",
        "Claude Code non è installato – vedi sopra.", "Claude Code n’è betg installà – vesair survart."),
    "Claude Code is too old for tasks (no --max-budget-usd) - in a terminal: claude update": ("Claude Code ist zu alt für Aufträge (kein --max-budget-usd) – im Terminal: claude update",
        "Claude Code est trop ancien pour les tâches (pas de --max-budget-usd) – dans un terminal : claude update",
        "Claude Code è troppo vecchio per gli incarichi (manca --max-budget-usd) – in un terminale: claude update",
        "Claude Code è memia vegl per incumbensas (nagin --max-budget-usd) – en in terminal: claude update"),
    "First «Set up Claude Code» (the key).": ("Zuerst «Claude Code einrichten» (der Schlüssel).", "D’abord «Configurer Claude Code» (la clé).",
        "Prima «Configura Claude Code» (la chiave).", "L’emprim «Configurar Claude Code» (la clav)."),
    "The developer copy has own changes - first submit or save them, then start the task.": (
        "Die Entwickler-Kopie hat eigene Änderungen – zuerst einsenden oder sichern, dann den Auftrag starten.",
        "La copie de développement a des modifications propres – d’abord les envoyer ou les sauvegarder, puis démarrer la tâche.",
        "La copia per sviluppo ha modifiche proprie – prima inviale o salvale, poi avvia l’incarico.",
        "La copia da svilup ha atgnas midadas – l’emprim trametter u segirar, lura cumenzar l’incumbensa."),
    "Another task is running.": ("Ein anderer Auftrag läuft.", "Une autre tâche est en cours.", "È in corso un altro incarico.", "Ina autra incumbensa è en funcziun."),
    "The cloud budget of this month is used up - the task does not start.": ("Das Cloud-Budget dieses Monats ist aufgebraucht – der Auftrag startet nicht.",
        "Le budget cloud de ce mois est épuisé – la tâche ne démarre pas.", "Il budget cloud di questo mese è esaurito – l’incarico non parte.",
        "Il budget cloud da quest mais è consumà – l’incumbensa na cumenza betg."),
    "unknown task": ("unbekannter Auftrag", "tâche inconnue", "incarico sconosciuto", "incumbensa nunenconuschenta"),
    "Checked: {n} open tasks.": ("Geprüft: {n} offene Aufträge.", "Vérifié : {n} tâches ouvertes.", "Controllato: {n} incarichi aperti.", "Controllà: {n} incumbensas avertas."),
    "GitHub not reachable - try again later.": ("GitHub nicht erreichbar – später nochmals versuchen.", "GitHub injoignable – réessaie plus tard.",
        "GitHub non raggiungibile – riprova più tardi.", "GitHub betg cuntanschibel – emprova pli tard."),
    "Too many checks - wait a minute.": ("Zu oft geprüft – eine Minute warten.", "Trop de vérifications – attends une minute.", "Troppi controlli – aspetta un minuto.",
        "Memia savens controllà – spetgar ina minuta."),
    "Task «{t}» started - it waits while the protection is on or an alarm runs.": ("Auftrag «{t}» gestartet – er wartet, solange der Schutz an ist oder ein Alarm läuft.",
        "Tâche «{t}» démarrée – elle attend tant que la protection est active ou qu’une alarme est en cours.",
        "Incarico «{t}» avviato – aspetta finché la protezione è attiva o c’è un allarme.",
        "Incumbensa «{t}» cumenzada – ella spetga, uschè ditg ch’il protecziun è activà u ch’in alarm va."),
    "Task declined.": ("Auftrag abgelehnt.", "Tâche refusée.", "Incarico rifiutato.", "Incumbensa refusada."),
    "Cancelled.": ("Abgebrochen.", "Annulé.", "Interrotto.", "Interrut."),
    "New task for Claude Code: «{t}» (budget ${b}) - Settings → System & updates → Developer copy: ▶ Start or Decline.": (
        "Neuer Auftrag für Claude Code: «{t}» (Budget ${b}) – Einstellungen → System & Updates → Entwickler-Kopie: ▶ Starten oder Ablehnen.",
        "Nouvelle tâche pour Claude Code : «{t}» (budget ${b}) – Réglages → Système et mises à jour → Copie de développement : ▶ Démarrer ou Refuser.",
        "Nuovo incarico per Claude Code: «{t}» (budget ${b}) – Impostazioni → Sistema e aggiornamenti → Copia per sviluppo: ▶ Avvia o Rifiuta.",
        "Nova incumbensa per Claude Code: «{t}» (budget ${b}) – Parameters → Sistem ed actualisaziuns → Copia da svilup: ▶ Cumenzar u Refusar."),
    "New task for Claude Code: «{t}» - Settings → System & updates → Developer copy.": ("Neuer Auftrag für Claude Code: «{t}» – Einstellungen → System & Updates → Entwickler-Kopie.",
        "Nouvelle tâche pour Claude Code : «{t}» – Réglages → Système et mises à jour → Copie de développement.", "Nuovo incarico per Claude Code: «{t}» – Impostazioni → Sistema e aggiornamenti → Copia per sviluppo.",
        "Nova incumbensa per Claude Code: «{t}» – Parameters → Sistem ed actualisaziuns → Copia da svilup."),
    "Claude Code: task «{t}» done ({c}) - submission {ref}": ("Claude Code: Auftrag «{t}» fertig ({c}) – Einsendung {ref}", "Claude Code : tâche «{t}» terminée ({c}) – envoi {ref}",
        "Claude Code: incarico «{t}» finito ({c}) – invio {ref}", "Claude Code: incumbensa «{t}» finida ({c}) – tramessa {ref}"),
    "Claude Code: task «{t}» not finished ({why}, {c}) - {ref}": ("Claude Code: Auftrag «{t}» nicht fertig ({why}, {c}) – {ref}",
        "Claude Code : tâche «{t}» pas terminée ({why}, {c}) – {ref}", "Claude Code: incarico «{t}» non finito ({why}, {c}) – {ref}",
        "Claude Code: incumbensa «{t}» betg finida ({why}, {c}) – {ref}"),
    "the changes stay on the Pi in the branch": ("die Änderungen bleiben auf dem Pi im Zweig", "les modifications restent sur le Pi dans la branche",
        "le modifiche restano sul Pi nel ramo", "las midadas restan sin il Pi en il rom"),
    "submission failed": ("Einsenden fehlgeschlagen", "envoi échoué", "invio fallito", "tramessa betg reussida"),
    "nothing changed, no report": ("nichts geändert, kein Bericht", "rien modifié, pas de rapport", "nulla modificato, nessun rapporto", "nagut midà, nagin rapport"),
    "time limit reached": ("Zeitlimit erreicht", "limite de temps atteinte", "limite di tempo raggiunto", "limita da temp cuntanschida"),
    "budget reached": ("Budget erreicht", "budget atteint", "budget raggiunto", "budget cuntanschì"),
    "cancelled": ("abgebrochen", "annulé", "interrotto", "interrut"),
    "Claude Code reported an error": ("Claude Code hat einen Fehler gemeldet", "Claude Code a signalé une erreur", "Claude Code ha segnalato un errore", "Claude Code ha annunzià ina errur"),
    "no result from Claude Code": ("kein Ergebnis von Claude Code", "pas de résultat de Claude Code", "nessun risultato da Claude Code", "nagin resultat da Claude Code"),
    "Claude Code did not start": ("Claude Code ist nicht gestartet", "Claude Code n’a pas démarré", "Claude Code non è partito", "Claude Code n’è betg partì"),
    "MoveEye was restarted during the task": ("MoveEye wurde während des Auftrags neu gestartet", "MoveEye a redémarré pendant la tâche",
        "MoveEye è stato riavviato durante l’incarico", "MoveEye è vegnì reaviada durant l’incumbensa"),
    "waited 24 hours - protection on or alarm the whole time": ("24 Stunden gewartet – die ganze Zeit Schutz an oder Alarm",
        "attendu 24 heures – protection active ou alarme tout le temps", "atteso 24 ore – protezione attiva o allarme per tutto il tempo",
        "spetgà 24 uras – l’entir temp protecziun activà u alarm"),
    "Claude Code is working on a task …": ("Claude Code arbeitet an einem Auftrag …", "Claude Code travaille sur une tâche …", "Claude Code sta lavorando a un incarico …",
        "Claude Code lavura vi d’ina incumbensa …"),
    "⬇ Install Claude Code": ("⬇ Claude Code installieren", "⬇ Installer Claude Code", "⬇ Installa Claude Code", "⬇ Installar Claude Code"),
    "Install Claude Code? MoveEye loads the official installation script from claude.ai (https://claude.ai/install.sh) and runs it as user {u}, without sudo (at most 10 minutes).": (
        "Claude Code installieren? MoveEye lädt das offizielle Installationsskript von claude.ai (https://claude.ai/install.sh) und führt es als Benutzer {u} aus, ohne sudo (höchstens 10 Minuten).",
        "Installer Claude Code ? MoveEye télécharge le script d’installation officiel de claude.ai (https://claude.ai/install.sh) et l’exécute en tant qu’utilisateur {u}, sans sudo (10 minutes au plus).",
        "Installare Claude Code? MoveEye scarica lo script di installazione ufficiale da claude.ai (https://claude.ai/install.sh) e lo esegue come utente {u}, senza sudo (al massimo 10 minuti).",
        "Installar Claude Code? MoveEye chargia giu il script d’installaziun uffizial da claude.ai (https://claude.ai/install.sh) e al exequescha sco utilisader {u}, senza sudo (maximalmain 10 minutas)."),
    "⬇ Installing Claude Code … ({step}, {s} s)": ("⬇ Claude Code wird installiert … ({step}, {s} s)", "⬇ Installation de Claude Code … ({step}, {s} s)",
        "⬇ Installazione di Claude Code … ({step}, {s} s)", "⬇ Claude Code vegn installà … ({step}, {s} s)"),
    "download": ("Herunterladen", "téléchargement", "download", "chargiar giu"),
    "installation script runs": ("Installationsskript läuft", "le script d’installation tourne", "lo script di installazione è in corso", "il script d’installaziun va"),
    "Installing Claude Code …": ("Claude Code wird installiert …", "Installation de Claude Code …", "Installazione di Claude Code …", "Claude Code vegn installà …"),
    "Claude Code is being installed …": ("Claude Code wird gerade installiert …", "Claude Code est en cours d’installation …", "Claude Code è in fase di installazione …",
        "Claude Code vegn gist installà …"),
    "Claude Code is installed already.": ("Claude Code ist schon installiert.", "Claude Code est déjà installé.", "Claude Code è già installato.", "Claude Code è gia installà."),
    "MoveEye runs as root - Claude Code would belong to root. Install it in a terminal as your user.": (
        "MoveEye läuft als root – Claude Code gehörte dann root. Bitte im Terminal als dein Benutzer installieren.",
        "MoveEye tourne en root – Claude Code appartiendrait à root. Installe-le dans un terminal avec ton utilisateur.",
        "MoveEye gira come root – Claude Code apparterrebbe a root. Installalo in un terminale con il tuo utente.",
        "MoveEye va sco root – Claude Code appartegness lura a root. Per plaschair installar en in terminal sco tes utilisader."),
    "Not during an alarm - try again in a few minutes.": ("Nicht während eines Alarms – in ein paar Minuten nochmals versuchen.",
        "Pas pendant une alarme – réessaie dans quelques minutes.", "Non durante un allarme – riprova tra qualche minuto.",
        "Betg durant in alarm – emprova anc ina giada en paucas minutas."),
    "Another installation is running - try again in a few minutes.": ("Eine andere Installation läuft – in ein paar Minuten nochmals versuchen.",
        "Une autre installation est en cours – réessaie dans quelques minutes.", "È in corso un’altra installazione – riprova tra qualche minuto.",
        "Ina autra installaziun è en funcziun – emprova anc ina giada en paucas minutas."),
    "No internet - try again with internet.": ("Kein Internet – mit Internet nochmals versuchen.", "Pas d’internet – réessaie avec internet.",
        "Nessuna connessione internet – riprova con internet.", "Nagin internet – emprova anc ina giada cun internet."),
    "Not enough free space (at least 500 MB needed).": ("Zu wenig freier Platz (mindestens 500 MB nötig).", "Pas assez d’espace libre (au moins 500 Mo nécessaires).",
        "Spazio libero insufficiente (servono almeno 500 MB).", "Memia pauc plaz liber (i dovra almain 500 MB)."),
    "claude.ai did not deliver the installation script - try again later.": ("claude.ai hat das Installationsskript nicht geliefert – später nochmals versuchen.",
        "claude.ai n’a pas fourni le script d’installation – réessaie plus tard.", "claude.ai non ha fornito lo script di installazione – riprova più tardi.",
        "claude.ai n’ha betg furnì il script d’installaziun – emprova pli tard."),
    "The certificate of claude.ai could not be checked - nothing was run.": ("Das Zertifikat von claude.ai liess sich nicht prüfen – nichts ausgeführt.",
        "Le certificat de claude.ai n’a pas pu être vérifié – rien n’a été exécuté.", "Non è stato possibile verificare il certificato di claude.ai – nulla è stato eseguito.",
        "Il certificat da claude.ai n’ha betg pudì vegnir controllà – nagut exequì."),
    "No internet or claude.ai not reachable - try again later.": ("Kein Internet oder claude.ai nicht erreichbar – später nochmals versuchen.",
        "Pas d’internet ou claude.ai injoignable – réessaie plus tard.", "Nessuna connessione o claude.ai non raggiungibile – riprova più tardi.",
        "Nagin internet u claude.ai betg cuntanschibel – emprova pli tard."),
    "The download is too big for the installation script - nothing was run.": ("Der Download ist zu gross für das Installationsskript – nichts ausgeführt.",
        "Le téléchargement est trop gros pour le script d’installation – rien n’a été exécuté.", "Il download è troppo grande per lo script di installazione – nulla è stato eseguito.",
        "La chargiada è memia gronda per il script d’installaziun – nagut exequì."),
    "The download is not a script - nothing was run.": ("Der Download ist kein Skript – nichts ausgeführt.", "Le téléchargement n’est pas un script – rien n’a été exécuté.",
        "Il download non è uno script – nulla è stato eseguito.", "La chargiada n’è betg in script – nagut exequì."),
    "The installation took longer than 10 minutes - stopped.": ("Die Installation dauerte länger als 10 Minuten – abgebrochen.",
        "L’installation a duré plus de 10 minutes – arrêtée.", "L’installazione è durata più di 10 minuti – interrotta.",
        "L’installaziun ha durà dapli che 10 minutas – interrutta."),
    "The installation script ran, but claude is not found.": ("Das Installationsskript lief, aber claude wird nicht gefunden.",
        "Le script d’installation a tourné, mais claude est introuvable.", "Lo script di installazione è stato eseguito, ma claude non si trova.",
        "Il script d’installaziun è ì, ma claude na vegn betg chattà."),
    "The installation script reported an error - see the log.": ("Das Installationsskript hat einen Fehler gemeldet – siehe Protokoll.",
        "Le script d’installation a signalé une erreur – voir le journal.", "Lo script di installazione ha segnalato un errore – vedi il protocollo.",
        "Il script d’installaziun ha annunzià ina errur – vesair il protocol."),
    "Claude Code installed (version {v}) - {p}": ("Claude Code installiert (Version {v}) – {p}", "Claude Code installé (version {v}) – {p}",
        "Claude Code installato (versione {v}) – {p}", "Claude Code installà (versiun {v}) – {p}"),
    "Claude Code installed (version {v}) - {p}. The shortcut claude-api uses it.": ("Claude Code installiert (Version {v}) – {p}. Der Kurzbefehl claude-api benutzt es.",
        "Claude Code installé (version {v}) – {p}. Le raccourci claude-api l’utilise.", "Claude Code installato (versione {v}) – {p}. Il comando breve claude-api lo usa.",
        "Claude Code installà (versiun {v}) – {p}. Il cumond curt claude-api al dovra."),
    "New task for Claude Code: «{t}» (budget ${b}) - starts by itself when the protection is off and there is no alarm.": (
        "Neuer Auftrag für Claude Code: «{t}» (Budget ${b}) – startet von selbst, sobald der Schutz aus ist und kein Alarm läuft.",
        "Nouvelle tâche pour Claude Code : «{t}» (budget ${b}) – démarre d’elle-même dès que la protection est arrêtée et qu’il n’y a pas d’alarme.",
        "Nuovo incarico per Claude Code: «{t}» (budget ${b}) – parte da solo appena la protezione è spenta e non c’è un allarme.",
        "Nova incumbensa per Claude Code: «{t}» (budget ${b}) – cumenza sezza, uschè spert ch’il protecziun è deactivà e nagin alarm va."),
    "Accept tasks myself: on.": ("Aufträge selbst annehmen: an.", "Accepter les tâches soi-même : activé.", "Accettare gli incarichi da solo: attivo.",
        "Acceptar incumbensas sez: activà."),
    "task waits for more budget": ("wartet auf mehr Budget", "attend plus de budget", "aspetta più budget", "spetga sin dapli budget"),
    "➕ Continue with more budget": ("➕ Weiter mit mehr Budget", "➕ Continuer avec plus de budget", "➕ Continua con più budget", "➕ Cuntinuar cun dapli budget"),
    "Claude Code: task «{t}» reached the budget ${b} - continue with +50 %? (Settings → System & updates → Developer copy: ➕ Continue with more budget)": (
        "Claude Code: Auftrag «{t}» hat das Budget ${b} erreicht – mit +50 % weiterführen? (Einstellungen → System & Updates → Entwickler-Kopie: ➕ Weiter mit mehr Budget)",
        "Claude Code : la tâche «{t}» a atteint le budget de ${b} – continuer avec +50 % ? (Réglages → Système et mises à jour → Copie de développement : ➕ Continuer avec plus de budget)",
        "Claude Code: l’incarico «{t}» ha raggiunto il budget di ${b} – continuare con +50 %? (Impostazioni → Sistema e aggiornamenti → Copia per sviluppo: ➕ Continua con più budget)",
        "Claude Code: l’incumbensa «{t}» ha cuntanschì il budget da ${b} – cuntinuar cun +50 %? (Parameters → Sistem ed actualisaziuns → Copia da svilup: ➕ Cuntinuar cun dapli budget)"),
    "paused": ("pausiert", "en pause", "in pausa", "en pausa"),
    # time limit per task, «waits for more time» (06.12.2026)
    "⏳ task waits for more time": ("⏳ wartet auf mehr Zeit", "⏳ attend plus de temps", "⏳ aspetta più tempo", "⏳ spetga sin dapli temp"),
    "➕ Continue with more time": ("➕ Weiter mit mehr Zeit", "➕ Continuer avec plus de temps", "➕ Continua con più tempo", "➕ Cuntinuar cun dapli temp"),
    "Claude Code: task «{t}» reached the time limit of {m} min - continue? (Settings → System & updates → Developer copy: ➕ Continue with more time)": (
        "Claude Code: Auftrag «{t}» hat das Zeitlimit {m} Min. erreicht – weiterführen? (Einstellungen → System & Updates → Entwickler-Kopie: ➕ Weiter mit mehr Zeit)",
        "Claude Code : la tâche «{t}» a atteint la limite de temps de {m} min – continuer ? (Réglages → Système et mises à jour → Copie de développement : ➕ Continuer avec plus de temps)",
        "Claude Code: l’incarico «{t}» ha raggiunto il limite di tempo di {m} min – continuare? (Impostazioni → Sistema e aggiornamenti → Copia per sviluppo: ➕ Continua con più tempo)",
        "Claude Code: l’incumbensa «{t}» ha cuntanschì la limita da temp da {m} min. – cuntinuar? (Parameters → Sistem ed actualisaziuns → Copia da svilup: ➕ Cuntinuar cun dapli temp)"),
    "from {von} · budget ${b} · time limit {m} min": ("von {von} · Budget ${b} · Zeitlimit {m} Min.", "de {von} · budget ${b} · limite de temps {m} min",
        "da {von} · budget ${b} · limite di tempo {m} min", "da {von} · budget ${b} · limita da temp {m} min."),
    "task waits for API credit": ("wartet auf Guthaben", "attend du crédit API", "aspetta credito API", "spetga sin credit API"),
    "no API credit": ("kein API-Guthaben", "pas de crédit API", "nessun credito API", "nagin credit API"),
    "▶ Claude Code: task «{t}» with budget ${b} starts now.": ("▶ Claude Code: Auftrag «{t}» mit Budget ${b} startet jetzt.",
        "▶ Claude Code : la tâche «{t}» avec un budget de ${b} démarre maintenant.", "▶ Claude Code: l’incarico «{t}» con budget ${b} parte ora.",
        "▶ Claude Code: l’incumbensa «{t}» cun budget ${b} cumenza ussa."),
    "Claude Code: task «{t}» (budget ${b}) waits for API credit - top up the credit or let the chat solve it, then «↻ Start again».": (
        "Claude Code: Auftrag «{t}» (Budget ${b}) wartet auf Guthaben – Guthaben laden oder im Chat lösen lassen, dann «↻ Nochmal starten».",
        "Claude Code : la tâche «{t}» (budget ${b}) attend du crédit API – recharge le crédit ou fais-le régler dans le chat, puis «↻ Relancer».",
        "Claude Code: l’incarico «{t}» (budget ${b}) aspetta credito API – ricarica il credito o fallo risolvere nella chat, poi «↻ Riavvia».",
        "Claude Code: l’incumbensa «{t}» (budget ${b}) spetga sin credit API – chargiar credit u laschar schliar en il chat, lura «↻ Cumenzar danovamain»."),
    "Accept tasks myself: off.": ("Aufträge selbst annehmen: aus.", "Accepter les tâches soi-même : désactivé.", "Accettare gli incarichi da solo: spento.",
        "Acceptar incumbensas sez: deactivà."),
    "▶ Task started: «{t}» (budget ${b}, accepted automatically)": ("▶ Auftrag gestartet: «{t}» (Budget ${b}, selbst angenommen)",
        "▶ Tâche démarrée : «{t}» (budget ${b}, acceptée automatiquement)", "▶ Incarico avviato: «{t}» (budget ${b}, accettato automaticamente)",
        "▶ Incumbensa cumenzada: «{t}» (budget ${b}, acceptada automaticamain)"),
    "🤖 Accept tasks myself": ("🤖 Aufträge selbst annehmen", "🤖 Accepter les tâches soi-même", "🤖 Accettare gli incarichi da solo", "🤖 Acceptar incumbensas sez"),
    "not started automatically": ("nicht selbst gestartet", "pas démarrée automatiquement", "non avviato automaticamente", "betg cumenzà automaticamain"),
    "Claude Code: task «{t}» was interrupted (MoveEye restarted) - the half changes are on the Pi in the branch {br}, the developer copy is clean again.": (
        "Claude Code: Auftrag «{t}» wurde unterbrochen (MoveEye neu gestartet) – die halben Änderungen liegen auf dem Pi im Zweig {br}, die Entwickler-Kopie ist wieder sauber.",
        "Claude Code : la tâche «{t}» a été interrompue (MoveEye redémarré) – les modifications partielles sont sur le Pi dans la branche {br}, la copie de développement est de nouveau propre.",
        "Claude Code: l’incarico «{t}» è stato interrotto (MoveEye riavviato) – le modifiche parziali sono sul Pi nel ramo {br}, la copia per sviluppo è di nuovo pulita.",
        "Claude Code: l’incumbensa «{t}» è vegnida interrutta (MoveEye reaviada) – las midadas mezzas èn sin il Pi en il rom {br}, la copia da svilup è puspè netta."),
    "↻ Start again": ("↻ Nochmal starten", "↻ Relancer", "↻ Riavvia", "↻ Cumenzar danovamain"),
    "accepted automatically": ("selbst angenommen", "acceptée automatiquement", "accettato automaticamente", "acceptà automaticamain"),
    # several tasks at once, «Nach:» chains, throttled with the protection on (06.12.2026)
    "Tasks at the same time": ("Aufträge gleichzeitig", "Tâches en même temps", "Incarichi contemporaneamente", "Incumbensas a medem temp"),
    "Tasks at the same time: {n}.": ("Aufträge gleichzeitig: {n}.", "Tâches en même temps : {n}.", "Incarichi contemporaneamente: {n}.", "Incumbensas a medem temp: {n}."),
    "Runs after your click (or by itself, see below). Each task works in its own work folder next to the developer copy (auftraege-arbeit/), the copy stays free for you. While the protection is on only one runs, slowed down; during an alarm all are held. The result comes as a submission (einsendung/…).": (
        "Läuft nach deinem Klick (oder von selbst, siehe unten). Jeder Auftrag arbeitet in einem eigenen Arbeitsordner neben der Entwickler-Kopie (auftraege-arbeit/), die Kopie bleibt für dich frei. Ist der Schutz an, läuft nur einer, gedrosselt; bei einem Alarm werden alle angehalten. Das Ergebnis kommt als Einsendung (einsendung/…).",
        "Démarre après ton clic (ou d’elle-même, voir plus bas). Chaque tâche travaille dans son propre dossier de travail à côté de la copie de développement (auftraege-arbeit/), la copie reste libre pour toi. Si la protection est active, une seule tourne, ralentie ; pendant une alarme, toutes sont mises en pause. Le résultat arrive comme envoi (einsendung/…).",
        "Parte dopo il tuo clic (o da solo, vedi sotto). Ogni incarico lavora in una propria cartella di lavoro accanto alla copia per sviluppo (auftraege-arbeit/), la copia resta libera per te. Se la protezione è attiva ne gira solo uno, rallentato; durante un allarme vengono tutti fermati. Il risultato arriva come invio (einsendung/…).",
        "Va suenter tes clic (u sez, vesair sutvart). Mintga incumbensa lavura en in atgen ordinatur da lavur sper la copia da svilup (auftraege-arbeit/), la copia resta libra per tai. Sch’il protecziun è activà, va mo ina, plaunsieu; durant in alarm vegnan tut fermadas. Il resultat vegn sco tramessa (einsendung/…)."),
    "On (default): every new task starts without your click as long as there is no alarm, up to «Tasks at the same time» at once (with the protection on only one, slowed down), with the budget from its auftrag.md. «Pausiert: ja»: only with «▶ Start»; «Nach: …»: only when those tasks are done. The monthly budget of the cloud costs applies to all together. The result comes as a submission, push and chat line.": (
        "An (ab Werk): jeder neue Auftrag startet ohne deinen Klick, solange kein Alarm läuft, bis zu «Aufträge gleichzeitig» aufs Mal (bei Schutz an nur einer, gedrosselt), mit dem Budget aus seiner auftrag.md. «Pausiert: ja»: nur mit «▶ Starten»; «Nach: …»: erst, wenn diese Aufträge fertig sind. Das Monatsbudget der Cloud-Kosten gilt für alle zusammen. Das Ergebnis kommt als Einsendung, Push und Chat-Zeile.",
        "Activé (par défaut) : chaque nouvelle tâche démarre sans ton clic tant qu’il n’y a pas d’alarme, jusqu’à «Tâches en même temps» à la fois (avec la protection active une seule, ralentie), avec le budget de son auftrag.md. «Pausiert: ja» : seulement avec «▶ Démarrer» ; «Nach: …» : seulement quand ces tâches sont terminées. Le budget mensuel des coûts cloud vaut pour toutes ensemble. Le résultat arrive comme envoi, notification et ligne de chat.",
        "Attivo (di fabbrica): ogni nuovo incarico parte senza il tuo clic finché non c’è un allarme, fino a «Incarichi contemporaneamente» alla volta (con la protezione attiva solo uno, rallentato), con il budget del suo auftrag.md. «Pausiert: ja»: solo con «▶ Avvia»; «Nach: …»: solo quando quegli incarichi sono finiti. Il budget mensile dei costi cloud vale per tutti insieme. Il risultato arriva come invio, notifica e riga nella chat.",
        "Activà (da fabrica): mintga nova incumbensa cumenza senza tes clic, uschè ditg che nagin alarm va, fin a «Incumbensas a medem temp» ensemen (cun il protecziun activà mo ina, plaunsieu), cun il budget da sia auftrag.md. «Pausiert: ja»: mo cun «▶ Cumenzar»; «Nach: …»: pir cura che questas incumbensas èn finidas. Il budget mensil dals custs cloud vala per tut ensemen. Il resultat vegn sco tramessa, push e lingia en il chat."),
    "No free place: {n} tasks run already (tasks at the same time).": ("Kein Platz frei: es laufen schon {n} Aufträge (Aufträge gleichzeitig).",
        "Pas de place libre : {n} tâches tournent déjà (tâches en même temps).", "Nessun posto libero: sono già in corso {n} incarichi (incarichi contemporaneamente).",
        "Nagin plaz liber: i van gia {n} incumbensas (incumbensas a medem temp)."),
    "Waits for {x} («Nach:») - it starts when they are done.": ("Wartet auf {x} («Nach:») – startet, sobald diese fertig sind.",
        "Attend {x} («Nach:») – démarre dès qu’elles sont terminées.", "Aspetta {x} («Nach:») – parte appena sono finiti.",
        "Spetga sin {x} («Nach:») – cumenza, uschè spert ch’ellas èn finidas."),
    "waits for {x}": ("wartet auf {x}", "attend {x}", "aspetta {x}", "spetga sin {x}"),
    "after: {x}": ("nach: {x}", "après : {x}", "dopo: {x}", "suenter: {x}"),
    "the protection is on - only one task at a time": ("der Schutz ist an – nur ein Auftrag aufs Mal", "la protection est active – une seule tâche à la fois",
        "la protezione è attiva – un solo incarico alla volta", "il protecziun è activà – mo ina incumbensa a la giada"),
    "other tasks are running - waits for a free place": ("andere Aufträge laufen – wartet auf einen freien Platz", "d’autres tâches tournent – attend une place libre",
        "altri incarichi sono in corso – aspetta un posto libero", "autras incumbensas van – spetga sin in plaz liber"),
    "held during the alarm - continues afterwards": ("angehalten während des Alarms – läuft danach weiter", "en pause pendant l’alarme – continue ensuite",
        "fermato durante l’allarme – continua dopo", "fermà durant l’alarm – cuntinuescha suenter"),
    "held: the protection is on (only one runs) - continues afterwards": ("angehalten: der Schutz ist an (nur einer läuft) – läuft danach weiter",
        "en pause : la protection est active (une seule tourne) – continue ensuite", "fermato: la protezione è attiva (ne gira solo uno) – continua dopo",
        "fermà: il protecziun è activà (mo ina va) – cuntinuescha suenter"),
    "throttled (protection on)": ("gedrosselt (Schutz an)", "ralentie (protection active)", "rallentato (protezione attiva)", "plaunsieu (protecziun activà)"),
    "▶ Claude Code: task «{t}» runs throttled - the protection is on.": ("▶ Claude Code: Auftrag «{t}» läuft gedrosselt, Schutz ist an.",
        "▶ Claude Code : la tâche «{t}» tourne ralentie, la protection est active.", "▶ Claude Code: l’incarico «{t}» gira rallentato, la protezione è attiva.",
        "▶ Claude Code: l’incumbensa «{t}» va plaunsieu, il protecziun è activà."),
    "Not enough free space for a work folder of the task.": ("Zu wenig freier Platz für einen Arbeitsordner des Auftrags.",
        "Pas assez d’espace libre pour un dossier de travail de la tâche.", "Spazio libero insufficiente per una cartella di lavoro dell’incarico.",
        "Memia pauc plaz liber per in ordinatur da lavur da l’incumbensa."),
    "The work folder of the task could not be made - see the log.": ("Der Arbeitsordner des Auftrags liess sich nicht anlegen – siehe Protokoll.",
        "Le dossier de travail de la tâche n’a pas pu être créé – voir le journal.", "Non è stato possibile creare la cartella di lavoro dell’incarico – vedi il protocollo.",
        "L’ordinatur da lavur da l’incumbensa n’ha betg pudì vegnir creà – vesair il protocol."),
    "🧹 Hide finished": ("🧹 Erledigte ausblenden", "🧹 Masquer les terminées", "🧹 Nascondi i conclusi", "🧹 Zuppentar las terminadas"),
    "Hide this finished task": ("Diesen beendeten Auftrag ausblenden", "Masquer cette tâche terminée", "Nascondi questo incarico concluso",
        "Zuppentar questa incumbensa terminada"),
    "{n} hidden": ("{n} ausgeblendet", "{n} masquée(s)", "{n} nascosti", "{n} zuppentadas"),
    "show": ("anzeigen", "afficher", "mostra", "mussar"),
    "hide again": ("wieder ausblenden", "masquer à nouveau", "nascondi di nuovo", "puspè zuppentar"),
    "Only finished tasks can be hidden.": ("Nur beendete Aufträge lassen sich ausblenden.", "Seules les tâches terminées peuvent être masquées.",
        "Si possono nascondere solo gli incarichi conclusi.", "Mo incumbensas terminadas pon vegnir zuppentadas."),
    "Task «{t}» hidden.": ("Auftrag «{t}» ausgeblendet.", "Tâche «{t}» masquée.", "Incarico «{t}» nascosto.", "Incumbensa «{t}» zuppentada."),
    "Finished tasks hidden: {k}.": ("Erledigte ausgeblendet: {k}.", "Tâches terminées masquées : {k}.", "Incarichi conclusi nascosti: {k}.",
        "Incumbensas terminadas zuppentadas: {k}."),
    "🌐 Set up browser tests": ("🌐 Browser-Tests einrichten", "🌐 Configurer les tests navigateur", "🌐 Configura i test del browser", "🌐 Configurar ils tests dal navigatur"),
    "🌐 Set up browser tests again": ("🌐 Browser-Tests neu einrichten", "🌐 Reconfigurer les tests navigateur", "🌐 Configura di nuovo i test del browser",
        "🌐 Configurar danovamain ils tests dal navigatur"),
    "Set up browser tests for the Pi-Claude? MoveEye makes an own Python folder (~/.local/share/moveeye/pw-venv), installs Playwright with pip and loads Chromium (about 400 MB, can take 10-30 minutes) - as your user, without sudo. The system Python stays unchanged.": (
        "Browser-Tests für den Pi-Claude einrichten? MoveEye legt einen eigenen Python-Ordner an (~/.local/share/moveeye/pw-venv), installiert Playwright mit pip und lädt Chromium (rund 400 MB, kann 10–30 Minuten dauern) – als dein Benutzer, ohne sudo. Das System-Python bleibt unverändert.",
        "Configurer les tests navigateur pour le Pi-Claude ? MoveEye crée son propre dossier Python (~/.local/share/moveeye/pw-venv), installe Playwright avec pip et télécharge Chromium (environ 400 Mo, peut prendre 10 à 30 minutes) – avec ton utilisateur, sans sudo. Le Python du système reste inchangé.",
        "Configurare i test del browser per il Pi-Claude? MoveEye crea una propria cartella Python (~/.local/share/moveeye/pw-venv), installa Playwright con pip e scarica Chromium (circa 400 MB, può durare 10–30 minuti) – con il tuo utente, senza sudo. Il Python di sistema resta invariato.",
        "Configurar ils tests dal navigatur per il Pi-Claude? MoveEye creescha in agen ordinatur Python (~/.local/share/moveeye/pw-venv), installescha Playwright cun pip e chargia giu Chromium (circa 400 MB, po durar 10–30 minutas) – sco tes utilisader, senza sudo. Il Python dal sistem resta nunmidà."),
    "🌐 Setting up browser tests … ({step}, {s} s)": ("🌐 Browser-Tests werden eingerichtet … ({step}, {s} s)", "🌐 Configuration des tests navigateur … ({step}, {s} s)",
        "🌐 Configurazione dei test del browser … ({step}, {s} s)", "🌐 Ils tests dal navigatur vegnan configurads … ({step}, {s} s)"),
    "own Python folder": ("eigener Python-Ordner", "dossier Python propre", "cartella Python propria", "agen ordinatur Python"),
    "Playwright": ("Playwright", "Playwright", "Playwright", "Playwright"),
    "Chromium (large download)": ("Chromium (grosser Download)", "Chromium (gros téléchargement)", "Chromium (download grande)", "Chromium (grond download)"),
    "start probe": ("Startprobe", "test de démarrage", "prova di avvio", "prova da partenza"),
    "preparing": ("Vorbereitung", "préparation", "preparazione", "preparaziun"),
    "Browser tests: ready (Chromium {v})": ("Browser-Tests: bereit (Chromium {v})", "Tests navigateur : prêts (Chromium {v})", "Test del browser: pronti (Chromium {v})",
        "Tests dal navigatur: pronts (Chromium {v})"),
    "Browser tests: not set up (tasks run without browser tests)": ("Browser-Tests: nicht eingerichtet (Aufträge laufen ohne Browser-Tests)",
        "Tests navigateur : pas configurés (les tâches tournent sans tests navigateur)", "Test del browser: non configurati (gli incarichi girano senza test del browser)",
        "Tests dal navigatur: betg configurads (las incumbensas van senza tests dal navigatur)"),
    "MoveEye runs as root - the browser tests would belong to root. Set them up as your user.": (
        "MoveEye läuft als root – die Browser-Tests gehörten root. Als dein Benutzer einrichten.",
        "MoveEye tourne en root – les tests navigateur appartiendraient à root. Configure-les avec ton utilisateur.",
        "MoveEye gira come root – i test del browser apparterrebbero a root. Configurali con il tuo utente.",
        "MoveEye va sco root – ils tests dal navigatur appartegnessan a root. Als configurar sco tes utilisader."),
    "Browser tests need a 64-bit system (Raspberry Pi OS 64-bit) - Playwright has no Chromium for 32-bit ARM.": (
        "Browser-Tests brauchen ein 64-Bit-System (Raspberry Pi OS 64-Bit) – Playwright hat kein Chromium für 32-Bit-ARM.",
        "Les tests navigateur demandent un système 64 bits (Raspberry Pi OS 64 bits) – Playwright n’a pas de Chromium pour ARM 32 bits.",
        "I test del browser richiedono un sistema a 64 bit (Raspberry Pi OS 64 bit) – Playwright non ha Chromium per ARM a 32 bit.",
        "Ils tests dal navigatur basegnan in sistem da 64 bit (Raspberry Pi OS 64 bit) – Playwright n’ha nagin Chromium per ARM da 32 bit."),
    "The browser tests are being set up …": ("Die Browser-Tests werden eingerichtet …", "Les tests navigateur sont en cours de configuration …",
        "I test del browser sono in configurazione …", "Ils tests dal navigatur vegnan configurads …"),
    "Not enough free space for the browser tests (at least 1.2 GB needed).": ("Zu wenig freier Platz für die Browser-Tests (mindestens 1,2 GB nötig).",
        "Pas assez d’espace libre pour les tests navigateur (au moins 1,2 Go nécessaires).", "Spazio libero insufficiente per i test del browser (servono almeno 1,2 GB).",
        "Memia plaz liber per ils tests dal navigatur (almain 1,2 GB necessaris)."),
    "python3 -m venv failed - in a terminal once: sudo apt install python3-venv": ("python3 -m venv ging nicht – einmal im Terminal: sudo apt install python3-venv",
        "python3 -m venv a échoué – une fois dans un terminal : sudo apt install python3-venv", "python3 -m venv non è riuscito – una volta in un terminale: sudo apt install python3-venv",
        "python3 -m venv n’è betg reussì – ina giada en in terminal: sudo apt install python3-venv"),
    "pip could not install Playwright (internet? space?) - see the log.": ("pip konnte Playwright nicht installieren (Internet? Platz?) – siehe Protokoll.",
        "pip n’a pas pu installer Playwright (internet ? espace ?) – voir le journal.", "pip non ha potuto installare Playwright (internet? spazio?) – vedi il protocollo.",
        "pip n’ha betg pudì installar Playwright (internet? plaz?) – vesair il protocol."),
    "Playwright could not load Chromium (internet? space?) - see the log.": ("Playwright konnte Chromium nicht laden (Internet? Platz?) – siehe Protokoll.",
        "Playwright n’a pas pu télécharger Chromium (internet ? espace ?) – voir le journal.", "Playwright non ha potuto scaricare Chromium (internet? spazio?) – vedi il protocollo.",
        "Playwright n’ha betg pudì chargiar giu Chromium (internet? plaz?) – vesair il protocol."),
    "Chromium does not start: system libraries are missing. Once in a terminal: sudo {py} -m playwright install-deps chromium": (
        "Chromium startet nicht: es fehlen System-Bibliotheken. Einmal im Terminal: sudo {py} -m playwright install-deps chromium",
        "Chromium ne démarre pas : des bibliothèques système manquent. Une fois dans un terminal : sudo {py} -m playwright install-deps chromium",
        "Chromium non parte: mancano librerie di sistema. Una volta in un terminale: sudo {py} -m playwright install-deps chromium",
        "Chromium na parta betg: i mancan bibliotecas dal sistem. Ina giada en in terminal: sudo {py} -m playwright install-deps chromium"),
    "Chromium does not start - see the log.": ("Chromium startet nicht – siehe Protokoll.", "Chromium ne démarre pas – voir le journal.", "Chromium non parte – vedi il protocollo.",
        "Chromium na parta betg – vesair il protocol."),
    "A step took too long - stopped. Try again later.": ("Ein Schritt dauerte zu lange – angehalten. Später nochmals versuchen.",
        "Une étape a pris trop de temps – arrêtée. Réessaie plus tard.", "Un passo è durato troppo – fermato. Riprova più tardi.",
        "In pass ha durà memia ditg – fermà. Empruvar pli tard danovamain."),
    "Setting up the browser tests failed - see the log.": ("Einrichten der Browser-Tests fehlgeschlagen – siehe Protokoll.",
        "La configuration des tests navigateur a échoué – voir le journal.", "Configurazione dei test del browser non riuscita – vedi il protocollo.",
        "La configuraziun dals tests dal navigatur n’è betg reussida – vesair il protocol."),
    "Browser tests ready (Chromium {v}). Tasks of the Pi-Claude run the browser tests now.": (
        "Browser-Tests bereit (Chromium {v}). Aufträge des Pi-Claude führen jetzt auch die Browser-Tests aus.",
        "Tests navigateur prêts (Chromium {v}). Les tâches du Pi-Claude exécutent maintenant aussi les tests navigateur.",
        "Test del browser pronti (Chromium {v}). Gli incarichi del Pi-Claude eseguono ora anche i test del browser.",
        "Tests dal navigatur pronts (Chromium {v}). Las incumbensas dal Pi-Claude fan ussa er ils tests dal navigatur."),
    "Setting up the browser tests …": ("Browser-Tests werden eingerichtet …", "Configuration des tests navigateur …", "Configurazione dei test del browser …",
        "Ils tests dal navigatur vegnan configurads …"),
    # live info of a running task (19.12.2026)
    "reads {x}": ("liest {x}", "lit {x}", "legge {x}", "legia {x}"),
    "edits {x}": ("ändert {x}", "modifie {x}", "modifica {x}", "mida {x}"),
    "writes {x}": ("schreibt {x}", "écrit {x}", "scrive {x}", "scriva {x}"),
    "searches {x}": ("sucht {x}", "cherche {x}", "cerca {x}", "tschertga {x}"),
    "runs {x}": ("führt aus: {x}", "exécute : {x}", "esegue: {x}", "exequescha: {x}"),
    "works with {x}": ("arbeitet mit {x}", "travaille avec {x}", "lavora con {x}", "lavura cun {x}"),
    "writes its answer": ("schreibt seine Antwort", "écrit sa réponse", "scrive la sua risposta", "scriva sia resposta"),
    "cost so far: {c} of {b}": ("Kosten bisher: {c} von {b}", "coût jusqu’ici : {c} sur {b}", "costo finora: {c} su {b}", "custs fin ussa: {c} da {b}"),
    "{r} of {m} min left": ("noch {r} von {m} Min.", "encore {r} sur {m} min", "ancora {r} su {m} min", "anc {r} da {m} min."),
    "1 file changed": ("1 Datei geändert", "1 fichier modifié", "1 file modificato", "1 datoteca midada"),
    "{n} files changed": ("{n} Dateien geändert", "{n} fichiers modifiés", "{n} file modificati", "{n} datotecas midadas"),
}
hx_register(_HX_PC)
