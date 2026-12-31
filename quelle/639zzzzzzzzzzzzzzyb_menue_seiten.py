#@ MoveEye – Teil 639zzzzzzzzzzzzzzyb: «Menüs als Seiten» (Besitzer 30.12.2026, Freigabe moveeye-9, Teil A, nur Webseite) – in Einstellungen, Schutz, Verlauf und Mehr ist jede Ebene eine Seite an derselben Stelle: oben «‹ Zurück» und ein grosser Titel, die Reiter bleiben sichtbar; zuerst das Wichtige, der Rest unter «Mehr …»; lange Erklärungen hinter dem ⓘ.
#@ Thema: web, programm
#@ Einstieg: _pf_sg() (PAGE_FILTERS), SG_JS (window.MWSG: auf / zeile / thema / heim / malen / ist), SG_WICHTIG (was zuerst sichtbar ist), SG_KURZ (kurze Namen);
#@   gerufen von 639zzzg (paint, open, shut, openId), 639wl, 639wm, 639wa (data-wkseite), 639o, 530 healthOpen; die Seite eines Themas ist die Hülle 639zzzzx (.fx-seite)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/menue_seiten_test.py, werkzeuge/einst_karten_test.py, werkzeuge/karten_mehr_test.py, werkzeuge/fenster_test.py, werkzeuge/untermenues_wie_radio_test.py, werkzeuge/menue_aus_test.py, sg_selftest
#@ Entscheide: Plan moveeye-9 (Besitzer): jede Ebene eine Seite an derselben Stelle wie im Simulator (Nr. sim-63, seiten.gd / seiten_inhalt.gd); keine Fenster mehr für
#@   Menüs; kurze Namen, lange Erklärungen hinter ⓘ; nichts fällt weg (Suche, Favoriten, direkte Links, drei Stile); das Pi-Fenster bleibt vorerst, wie es ist
# ----------------------------------------------------------------------------
# Kein Menü wird neu gebaut und nichts entfernt: ids, Zeilen, Karten und Schalter bleiben. Eine Seite entsteht nur durch Klassen:
#   .sg-pfad (von der Seite nach aussen) blendet alles neben dem Weg aus, .sg-on ist, was die Seite zeigt.
#   1. Gruppe (Einstellungen / Schutz .lkc, Mehr / Werkzeuge .kmc, Verlauf #statcard / #flt-d, Selbstdiagnose #hcard): Tipp auf den Titel = Seite,
#      data-sgv = "" (das Wichtige), "mehr" («Mehr <Gruppe>», Zeilen .sg-r) oder "aus" (Fach «Ausgeschaltet»). Adresse #g=<Schlüssel>[/mehr|/aus] (nur
#      Einstellungen und Schutz), «Zurück» des Browsers geht. Im Rahmen der Hülle (z. B. Mehr › Werkzeuge) ist es eine Ebene ihrer Titelzeile (MWFX.level).
#   2. Thema: #ms-page in der Hülle (639zzzzx, .fx-seite). Klappen darin («Feineinstellungen» heisst dort «Mehr <Thema>», «Grenzen & Richtung» …) öffnen
#      als weitere Ebene (MWFX.level).
#   3. ⓘ: feste Erklärungen über 90 Zeichen (nur Texte, die genau so in den Übersetzungen stehen – nie Zustände, Listen oder Warnungen) und der lange Teil
#      langer Schalternamen (.sg-lg) sind ausgeblendet, stehen aber weiter in der Seite: 🔍, Bildschirmleser und andere Skripte finden sie.
#   🔍, «⇕ Alle aufklappen» und Drucken zeigen alles am Platz aufgeklappt wie bisher. Ohne ZIP fehlt das alles, die Klappen gehen dann wie früher.
SG_PY = r'''
_HX_SG = {
    "More {n}": ("Mehr {n}", "Plus : {n}", "Altro: {n}", "Dapli: {n}"),
    "Explanation": ("Erklärung", "Explication", "Spiegazione", "Explicaziun"),
    "SmallTV": ("SmallTV", "SmallTV", "SmallTV", "SmallTV"),
    "Guarded things": ("Bewachte Dinge", "Objets gardés", "Oggetti sorvegliati", "Chaussas survegliadas"),
    "Backup of pictures": ("Sicherung", "Sauvegarde", "Backup", "Segirezza"),
    "Assistant, test, PIN": ("Assistent, Test, PIN", "Assistant, test, PIN", "Assistente, test, PIN", "Assistent, test, PIN"),
    "Camping profile": ("Camping-Profil", "Profil camping", "Profilo campeggio", "Profil da campar"),
}
hx_register(_HX_SG)
# a short name for a row (its id -> English text); the long one stands behind the ⓘ of its page and is found by 🔍
SG_KURZ = {"sec:Extra display": "SmallTV", "sec:Reference scan": "Guarded things", "sec:Backup": "Backup of pictures", "#sk-v-tools": "Assistant, test, PIN",
           "sec:Camping / protection": "Camping profile"}
# what a group shows first (ids of MS_PAGES, 639zzzg); everything else lies under «Mehr <Gruppe>» in the same order, what is switched off stays in its
# drawer. A group that is not here shows all its rows; when only one row would be left for «Mehr», it stays in sight
SG_WICHTIG = {
    "settings": {
        "Camera & head": ["source", "@cams", "sec:Camera / Servos"],
        "Detection": ["tune", "sec:Detection profile", "sec:Detection", "sec:AI detection", "sec:Thermal camera"],
        "Light & sound": ["sec:Lights", "sec:Loudspeaker", "sec:Microphone", "sec:Wake-up alarm"],
        "Controls & displays": ["sec:Status LED", "sec:Buttons", "sec:Extra display"],
        "Extra devices": ["relayset", "sec:Extra sensors", "grp:mover"],
        "Network & access": ["wifi", "sec:Remote access", "guest", "grp:security"],
        "Questions & assistants": ["z:blinki", "z:claude", "z:cloud"],
        "System & updates": ["sec:Updates", "system", "sec:Setup", "sec:Device & help", "sec:File " + "ex" + "change"]},
    "protect": {
        "At an alarm": ["#alarm-chain", "@warum", "sec:Notifications", "sec:Deterrence"],
        "Time & presence": ["@zones", "schedule", "sec:Presence"]}}
SG_UNTERWEGS = 6                                               # Mehr › Unterwegs: so many entries first (in the order of «✎ Reihenfolge»)


def sg_tx():
    return {L: {k: (k if L == "en" else DE[k] if L == "de" else TRX[L][k]) for k in _HX_SG} for L in ("de", "en", "fr", "it", "rm")}


# the rows (639zzzg) translate with MS_TX: the short names belong into it
if "_HX_MS" in globals():
    _HX_MS.update({k: _HX_SG[k] for k in SG_KURZ.values()})

SG_CSS = r"""<style id="sg-css">
/* 639zzzzzzzzzzzzzzyb: menus as pages. (:not(#_) = stronger than the rules of the three styles) */
.sg-mehr{display:none!important}.sg-lg{display:none}.sg-voll>.sg-lg{display:inline}
.sg-i,.sg-q{flex:none;display:inline-flex;align-items:center;justify-content:center;border:0!important;background:none!important;box-shadow:none;color:var(--acc)!important;padding:0!important;cursor:pointer}
.sg-i{width:44px;height:44px;min-height:44px!important}.sg-i svg{width:24px;height:24px}.sg-i[hidden]{display:none}.sg-q{width:32px;height:28px;min-height:28px!important;vertical-align:middle;margin:0 0 0 2px}.sg-q svg{width:18px;height:18px}
.sg-itx{margin:0 0 12px;padding:10px 14px;border-radius:12px;background:var(--panel);border:1px solid var(--line);color:var(--txt);font-size:14px;line-height:1.45}.sg-itx p{margin:0 0 8px}.sg-itx p:last-child{margin:0}
@media screen{
.sg-pfad>:not(.sg-pfad):not(.sg-on):not(.sg-kopf):not(.fx-win):not(:has(.fx-win)):not(.ms-hidebox):not(#_){display:none!important}
:is(.sg-on>details,details.sg-on)>summary:not(#_){display:none!important}
.sg-on[data-sgv=""] .sg-r:not(#_),.sg-on[data-sgv="mehr"] .mgl>.mi:is(:not(.sg-r),.ms-fach):not(#_),.sg-on[data-sgv="aus"] .mgl>.mi:not(.ms-fach):not(#_){display:none!important}
.mg-travel:not(.sg-on):not(.mo-edit) .sg-r:not(#_){display:none!important}
.sg-on[data-sgv="mehr"].mg-travel>:is(.mo-ed,.mo-bar,.mgh):not(#_){display:none!important}
:is(.sg-on[data-sgv=""],.mg-travel:not(.mo-edit):not(.sg-on)) .mgl>.sg-mehr:not([hidden]):not(#_){display:flex!important}
section.sg-on:not(#_){border:0!important;border-radius:0!important;background:none!important;box-shadow:none!important;margin:0!important;overflow:visible!important}section.sg-on:not(#_)::before{display:none!important}
section.sg-on>details[open]>:is(.mgl,.kmb):not(#_):not(#_){margin:0!important;border:1px solid var(--line)!important;border-radius:14px!important;background:var(--panel)!important;overflow:hidden}
section.sg-on>details[open]>:is(.mgl,.kmb):not(#_):not(#_)>.mi{padding-left:14px!important}
html.mw-apple section.sg-on>details[open]>:is(.mgl,.kmb):not(#_):not(#_){border:0!important;border-radius:12px!important}
html.mw-apple section.sg-on>details[open]>:is(.mgl,.kmb):not(#_):not(#_)>.mi:not([hidden])::before{left:52px!important}
html.mw-kacheln section.kmc.sg-on>details[open]>.mgl:not(#_):not(#_){background:none!important;overflow:visible}html.mw-kacheln section.sg-on>details[open]>:is(.mgl,.kmb):not(#_):not(#_){border-radius:var(--k-rund)!important}
html.mw-kacheln section.kmc.sg-on>details[open]>.mgl:not(#_):not(#_){border-radius:0!important}
.sg-kopf>.fx-ic{display:flex;align-items:center;justify-content:center;min-width:28px;font-size:24px;font-style:normal;line-height:1}.sg-kopf>.fx-ic:empty:not(#_){display:none!important}.sg-kopf>.fx-ic:empty+b{grid-column:1/3!important}
.sg-on .ms-aus .ar:not(#_){font-size:0!important;transform:none!important}.sg-on .ms-aus .ar:not(#_)::before{content:"›";font-size:20px}
.fx-seite .g2-q:not(#_){font-size:0!important;border:0!important;background:none!important;color:var(--acc)!important}.fx-seite .g2-q:not(#_)::before{content:"";width:18px;height:18px;background:currentColor;-webkit-mask:var(--sg-i) center/contain no-repeat;mask:var(--sg-i) center/contain no-repeat}
:root{--sg-i:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23000' stroke-width='1.8' stroke-linecap='round'%3E%3Ccircle cx='12' cy='12' r='9.2'/%3E%3Cpath d='M12 11v5.4'/%3E%3Cpath d='M12 7.6v.1' stroke-width='2.4'/%3E%3C/svg%3E")}
#ms-page.fx-seite .sg-txt{display:none!important}
#ms-page .ms-body .sg-on:is(details):not(#_){display:block!important;border:0!important;background:none;padding:0;margin:0}
html.mw-kacheln #ms-page .ms-body .sg-on:is(details):not(#_){background:var(--k-karte);border-radius:var(--k-rund);padding:6px 14px}#ms-page.sg-tief .ms-bst:not(#_){display:none}
}
</style>"""

SG_JS = r"""<script id="sg-js">
(function () {                                             // 639zzzzzzzzzzzzzzyb: menus as pages
  if (window.MWSG) return;
  const TX = /*SGTX*/{}, W = /*SGW*/{}, NU = /*SGU*/6; window.MS_KURZ = /*SGK*/{};
  const D = document, Q = (s, r) => [...(r || D).querySelectorAll(s)];
  const L = () => { try { return (typeof LANG !== "undefined" && LANG) || D.documentElement.lang || "de"; } catch (e) { return "de"; } };
  const tr = k => (TX[L()] || {})[k] || (TX.en || {})[k] || k, mehr = n => tr("More {n}").replace("{n}", L() === "de" ? n.replace(/^Bei /, "bei ") : n);
  const E = (tag, cls, tx) => { const e = D.createElement(tag); if (cls) e.className = cls; if (tx != null) e.textContent = tx; return e; };
  const put = (e, v) => { if (e && e.textContent !== v) e.textContent = v; }, kl = (e, c, on) => { if (e.classList.contains(c) !== on) e.classList.toggle(c, on); };
  const FR = () => !!(window.MWFX && MWFX.frame);              // the page lies in a frame of the shell: its title row shows our title
  const ISVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="9.2"/><path d="M12 11v5.4"/><path d="M12 7.6v.1" stroke-width="2.4"/></svg>';
  const MSVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" aria-hidden="true"><path d="M5 12h.01M12 12h.01M19 12h.01"/></svg>';
  // ---- 1. groups --------------------------------------------------------------------------------------------------------------
  const GRP = "#ms-list section.mg>details.lkm,section.kmc>details,#statcard,#flt-d,body[data-tab=settings] #hcard", ist = d => !!(d && d.matches && d.matches(GRP));
  const kasten = d => (d.parentElement.matches("section.mg,section.kmc") ? d.parentElement : d), klappe = el => (el.tagName === "DETAILS" ? el : el.querySelector(":scope>details"));
  const key = el => { const d = klappe(el); return (el.tagName !== "DETAILS" && d && d.dataset.wk) || el.id || (el.classList.contains("mg-travel") ? "km-travel" : ""); };
  const find = k => { const d = Q(GRP).find(x => key(kasten(x)) === k); return d ? kasten(d) : (k === "km-travel" ? D.querySelector("main section.mg-travel") : null); };
  const split = s => (window.MWFX && MWFX.splitIc ? MWFX.splitIc(s) : ["", String(s).trim()]);
  function name(el) { const h = el.querySelector(".mgh,.kmt>:first-child,.lkt>span:first-child,summary [data-i18n]") || el.querySelector("summary"); return split(h ? h.textContent : "")[1]; }
  const symbol = el => { const g = el.querySelector("summary .gi .ie") || el.querySelector("summary .gi"), t = g ? g.textContent.trim() : ""; return t || (g && g.querySelector("svg")) || ""; };
  const titel = () => (S.v === "mehr" ? mehr(name(S.el)) : S.v === "aus" ? (D.querySelector("#ms-list .ms-aus b") || {textContent: "…"}).textContent : name(S.el));
  let S = null, kopf = null, lvl = [], start = true;           // S = {el, v, y (where the page before stood), war, row}
  const spalte = el => { for (let p = el.parentElement; p && p !== D.body; p = p.parentElement) if (/auto|scroll/.test(getComputedStyle(p).overflowY) && p.scrollHeight > p.clientHeight) return p; return null; };
  const lage = el => { const s = spalte(el); return [scrollY, s ? s.scrollTop : 0, s]; };
  const setz = y => { scrollTo({top: y ? y[0] : 0, behavior: "instant"}); const s = y && y[2]; if (s) s.scrollTop = y[1]; };
  function pfad(el, bis, on) { for (let p = el.parentElement; p && p !== D.body; p = p.parentElement) { p.classList.toggle("sg-pfad", on); if (p === bis) break; } }
  function kopfMalen() {
    if (!S || FR()) return; const el = S.el, L0 = el.closest("#ms-list"), wo = L0 ? L0.parentNode : el.parentNode;
    if (!kopf) { kopf = E("div", "fx-bar sg-kopf"); const z = E("button", "sec sg-z"); z.type = "button"; z.id = "sg-back"; z.onclick = zurueck;
      const i = E("i", "fx-ic"), b = E("b"); i.setAttribute("aria-hidden", "true"); b.setAttribute("role", "heading"); b.setAttribute("aria-level", "1"); b.id = "sg-titel"; kopf.append(z, i, b); }
    if (kopf.parentNode !== wo || wo.firstElementChild !== kopf) wo.prepend(kopf);
    put(kopf.firstChild, "‹ " + (window.MWFX && MWFX.zurueck ? MWFX.zurueck() : "")); put(kopf.lastChild, titel());
    const i = kopf.children[1], sy = S.v === "aus" ? "" : symbol(S.el), k = typeof sy === "string" ? sy : "svg:" + sy.outerHTML; if (i.dataset.k !== k) { i.dataset.k = k; i.textContent = ""; i.append(typeof sy === "string" ? sy : sy.cloneNode(true)); }
  }
  function fach(el) { Q(".mgl", el).forEach(b => kl(b, "ms-auf", !!(S && S.el === el && S.v === "aus"))); }
  function zeige(el, v, row) {                                 // the DOM only, no history
    v = v || ""; if (S && S.el !== el) weg();
    if (S && S.v === v) { S.row = row || null; return; }
    if (!S) { const d = klappe(el); S = {el, v: null, y: [lage(el)], war: !!(d && d.open), row: row || null}; D.body.classList.add("sg-auf"); pfad(el, D.querySelector("main"), true); el.classList.add("sg-on"); if (d) d.open = true;
      try { if (window.MWKS) MWKS.show(); } catch (e) {} } else if (v) S.y[1] = lage(el);
    const tiefer = v !== "" || S.v === null; S.v = v; S.row = row || null; el.dataset.sgv = v; fach(el);
    if (FR()) { while (lvl.length > (v ? 1 : 0)) lvl.pop().close(); lvl.push(MWFX.level(el, {ic: symbol(el), title: titel(), back: schritt}) || {close() {}}); }
    kopfMalen(); if (tiefer) setz(null); else { setz(S.y[1]); S.y.length = 1; }
    const sp = spalte(el); if (sp && tiefer) sp.scrollTop = 0;
    if (tiefer && kopf && !FR() && !D.body.classList.contains("fx-open")) try { kopf.firstChild.focus({preventScroll: true}); } catch (e) {}
  }
  function weg() {
    if (!S) return; const s = S, d = klappe(s.el); S = null; lvl.splice(0).forEach(l => l.close());
    s.el.classList.remove("sg-on"); delete s.el.dataset.sgv; pfad(s.el, D.querySelector("main"), false); if (d) d.open = s.war && !d.dataset.wkseite; fach(s.el);
    if (kopf) kopf.remove(); D.body.classList.remove("sg-auf"); setz(s.y[0]);
    const h = d && d.querySelector(":scope>summary"); if (h && !D.body.classList.contains("fx-open")) try { h.focus({preventScroll: true}); } catch (e) {}
  }
  const MIT = () => ["settings", "protect"].includes(D.body.dataset.tab || "") && !!D.getElementById("ms-list");
  const adresse = () => location.pathname + location.search + (S && MIT() ? "#g=" + encodeURIComponent(key(S.el)) + (S.v ? "/" + S.v : "") : (/^#[gs]=/.test(location.hash) ? "" : location.hash));
  function schreib(push) { if (FR()) return; try { history[push ? "pushState" : "replaceState"](S ? {sg: key(S.el), v: S.v, p: push ? 1 : 0} : null, "", adresse()); } catch (e) {} }
  function auf(x, v, push) {                                   // x = a group (its card or its fold); true = it is a page now
    const el = x && (x.tagName === "DETAILS" ? (ist(x) ? kasten(x) : null) : (klappe(x) && ist(klappe(x))) || x.classList.contains("mg-travel") ? x : null);
    if (!el || !el.isConnected || el.closest("#ms-page,#ms-hide")) return false;
    if (S && S.el === el && S.v === (v || "")) return true;
    zeige(el, v); schreib(push !== false); return true; }
  function schritt() { if (!S) return; if (S.v) zeige(S.el, ""); else weg(); if (!FR()) schreib(false); }
  function zurueck() { const s = history.state; if (s && s.sg && s.p) history.back(); else schritt(); }
  const wo = r => (r.classList.contains("ms-fach") ? "aus" : r.classList.contains("sg-r") ? "mehr" : "");
  function zeile(r, push) { malen(); const g = r && r.closest("section.mg"); return !!g && auf(g, wo(r), push); }       // the page on which this row stands
  // what is important, «Mehr …»: classes and one row more per group
  function malen() {
    const C = (window.MS_CONF || {})[window.MS_PAGE] || [], T = W[window.MS_PAGE] || {};
    Q("#ms-list section.mg.lkc").forEach(sec => { const box = sec.querySelector(".mgl"), rs = Q(":scope>.mi[data-ms]", box), a = rs[0] && rs[0].dataset.ms, g = C.find(x => x[1].some(i => i[0] === a)), w = g && T[g[0]];
      teilen(sec, box, rs, r => !w || w.includes(r.dataset.ms) || !C.some(x => x === g && x[1].some(i => i[0] === r.dataset.ms)), box.querySelector(":scope>.ms-aus")); });
    const tv = D.querySelector("main section.mg-travel"), tb = tv && tv.querySelector(":scope>.mgl");
    if (tb) { const rs = Q(":scope>.mi:not(.sg-mehr)", tb), sicht = rs.filter(r => !r.hidden && r.style.display !== "none"); teilen(tv, tb, rs, r => !sicht.includes(r) || sicht.indexOf(r) < NU, null); }
    if (S) { if (!S.el.isConnected || S.el.hidden) { weg(); schreib(false); } else { if (S.row && S.v !== wo(S.row)) zeige(S.el, wo(S.row), S.row); kopfMalen(); } }
    if (start && !FR()) { const m = /^#g=([^/]+)(?:\/(mehr|aus))?$/.exec(location.hash), e = m && find(decodeURIComponent(m[1])); if (e && !(window.MWBAU && MWBAU.wartet("ms"))) { start = false; zeige(e, m[2]); schreib(false); } else if (!m) start = false; }
  }
  function teilen(sec, box, rs, wichtig, vor) {
    const rest = rs.filter(r => !r.hidden && !r.classList.contains("ms-fach") && !wichtig(r)), da = rest.length > 1; rs.forEach(r => kl(r, "sg-r", da && rest.includes(r)));
    let m = box.querySelector(":scope>.sg-mehr"); if (!m) { if (!da) return; m = E("button", "mi sg-mehr"); m.type = "button"; const i = E("i"), s = E("span"); i.innerHTML = MSVG; s.append(E("b"), E("small")); m.append(i, s, E("span", "ar", "›")); }
    if (m.hidden === da) m.hidden = !da; const nach = vor || null; if (m.parentNode !== box || (nach ? m.nextElementSibling !== nach : m !== box.lastElementChild && !box.querySelector(":scope>.ms-fach"))) box.insertBefore(m, nach);
    put(m.querySelector("b"), mehr(name(sec))); put(m.querySelector("small"), rest.map(r => ((r.querySelector("b") || {}).textContent || "").trim()).filter(Boolean).join(", ")); }
  // ---- 2. a topic (#ms-page): its folds are pages too, long texts behind the ⓘ ---------------------------------------------------
  let F = [], skip = 0, mo = null, moT = 0, dk0 = "", voll0 = "";                                // F = the folds that are open as a page: {d, y, war, lv, p}
  const pg = () => D.getElementById("ms-page"), body = () => { const p = pg(); return p && p.querySelector(":scope>.ms-body"); };
  function weg2() { const b = body(); if (!b) return; [b, ...Q(".sg-pfad,.sg-on", b)].forEach(e => e.classList.remove("sg-pfad", "sg-on")); const t = F[F.length - 1]; kl(pg(), "sg-tief", !!t); if (t) { pfad(t.d, b, true); t.d.classList.add("sg-on"); } }
  const thema1 = () => { const b = pg() && pg().querySelector("#ms-bar>b"); return b ? b.textContent : ""; };
  function tief(d) {
    const s = d.querySelector(":scope>summary"), h = s && (s.querySelector(".sn,[data-i18n]") || s), fine = d.matches(".ffold:not(.msub)"), [ic, tx] = split((h ? h.textContent : "").replace(/\s*\(\d+\)\s*$/, "").split("\n")[0]);
    const f = {d, y: pg().scrollTop, war: d.open, p: false}; d.dataset.wkseite = "1"; d.open = true;                 // (wkseite: «Meine Ansicht», 639o, leaves it alone)
    f.lv = MWFX.level(d, {ic: ic || (pg().querySelector("#ms-bar>.fx-ic") || {}).textContent || "", title: fine ? s.textContent.replace(/\s*\(\d+\)\s*$/, "") : tx, back: () => { raus(); if (history.state && history.state.t) { skip = 1; history.back(); } }});
    F.push(f); weg2(); pg().scrollTop = 0; try { history.pushState(Object.assign({}, history.state, {t: F.length}), ""); f.p = true; } catch (e) {} text();
  }
  function raus() { const f = F.pop(); if (!f) return; f.d.open = f.war; weg2(); if (f.lv) f.lv.close(); if (pg()) pg().scrollTop = f.y; text(); }
  // the part drew itself anew (users, devices …): the page takes the new fold in the place of the old one, or goes one step back
  function frisch() { const f = F[F.length - 1]; if (!f || f.d.isConnected) return; const b = body(), s = x => [x.classList[0] || "", x.dataset.k || "", x.dataset.u || x.id || (x.querySelector(":scope>summary") || {textContent: ""}).textContent.replace(/\s*\(\d+\)\s*$/, "").trim()].join("|"), k = s(f.d);
    const n = b && Q("details", b).find(x => s(x) === k); if (n) { f.d = n; n.dataset.wkseite = "1"; n.open = true; weg2(); } else { const p = f.p; raus(); if (p && history.state && history.state.t) { skip = 1; history.back(); } } }
  function heim() { if (mo) { mo.disconnect(); mo = null; } while (F.length) { const f = F.pop(); f.d.open = f.war; if (f.lv) f.lv.close(); } weg2(); const p = pg(); if (p) Q(".sg-itx,.sg-i", p).forEach(e => e.remove()); }
  addEventListener("popstate", e => { const s = e.state;
    if (skip) { skip = 0; e.stopImmediatePropagation(); return; }
    if (F.length && F[F.length - 1].p) { raus(); e.stopImmediatePropagation(); return; }
    if (FR() || (s && (s.ms || s.fx || s.t))) return;
    if (s && s.sg) { const el = find(s.sg); if (el) zeige(el, s.v); } else if (S) weg(); }, true);
  // texts that stand word for word in the translations (never a state, a list or a warning)
  let fest = null, festL = "";
  function feste() { const l = L(); if (fest && festL === l) return fest; fest = new Set(); festL = l;
    try { const T = I18N[l] || {}; [].concat(Object.values(T), l === "en" ? Object.keys(I18N.de || {}) : []).forEach(v => { if (typeof v === "string" && v.length > 90) fest.add(v.trim()); }); } catch (e) {} return fest; }
  const ACHT = /^\s*(?:⚠|🔓|🛡|ℹ|❗|🔴)/u;
  function text() {                                            // idempotent: called again when the page fills itself later
    const p = pg(), b = body(); if (!p || !b || !p.classList.contains("fx-seite")) return; const X = feste(), top = F.length ? F[F.length - 1].d : b;
    Q(".mut,p,small", b).forEach(e => { if (e.classList.contains("sg-txt") || e.closest("label,summary,.sg-itx") || e.querySelector("button,input,select,a,details,img,svg")) return; const v = e.textContent.trim(); if (v.length > 90 && !ACHT.test(v) && X.has(v)) e.classList.add("sg-txt"); });
    Q("details.ffold:not(.msub)>summary", b).forEach(s => { const m = /\((\d+)\)\s*$/.exec(s.textContent); if (s.dataset.sgm || !m || F.some(f => f.d === s.parentElement)) return; s.dataset.sgm = s.textContent; s.textContent = mehr(F.length ? name2(s) : thema1()) + " (" + m[1] + ")"; });
    kurz(b);
    const eigen = e => { for (let q = e.parentElement; q && q !== top && q !== b; q = q.parentElement) if (q.tagName === "DETAILS" && !q.parentElement.matches(".ms-body,.ms-teile")) return false; return true; };
    const T_ = (!F.length && voll0 ? [voll0] : []).concat(!F.length && dk0 ? [dk0] : []), P = Q(".sg-txt", top).filter(eigen).map(e => e.textContent.trim()), bar = p.querySelector("#ms-bar");
    let i = bar.querySelector(":scope>.sg-i"), box = p.querySelector(":scope>.sg-itx");
    if (!i) { i = E("button", "sec sg-i"); i.type = "button"; i.innerHTML = ISVG; i.onclick = () => { const x = p.querySelector(":scope>.sg-itx"); x.hidden = !x.hidden; i.setAttribute("aria-expanded", x.hidden ? "false" : "true"); }; bar.append(i);
      box = E("div", "sg-itx"); box.hidden = true; bar.after(box); }
    i.title = tr("Explanation"); i.setAttribute("aria-label", i.title); const leer = !P.length && !(voll0 && !F.length); if (i.hidden !== leer) i.hidden = leer;
    const all = T_.concat(P), k = all.join("\n"); if (box.dataset.k !== k) { box.dataset.k = k; box.textContent = ""; all.forEach(x => box.append(E("p", "", x))); box.hidden = true; i.setAttribute("aria-expanded", "false"); }
  }
  const name2 = s => { const d = s.parentElement.closest("details:not(.ffold)"), h = d && d.querySelector(":scope>summary .sn"); return h ? h.textContent.trim() : thema1(); };
  // long names of switches: «Windschutz» and the rest behind the ⓘ - the whole text stays in the page
  function kurz(b) {
    const R = Q("label.row>span:first-child,.sl>.row>span:first-child,.sl>span:first-child", b).filter(s => !s.querySelector(".sg-lg") && s.firstChild && s.firstChild.nodeType === 3);
    const alle = Q("label.row>span:first-child,.sl>.row>span:first-child", b).map(s => (s.firstChild && s.firstChild.nodeType === 3 ? s.firstChild.data : s.textContent).trim());
    R.forEach(s => { const v = s.firstChild.data.trim(); if (v.length <= 44) return; let best = 0; const re = /: | \(| – | - /g; let m;
      while ((m = re.exec(v))) { const n = m.index; if (n < 6 || n > 42 || v.length - n < 12) continue; const a = v.slice(0, n), c = v.slice(0, m.index + m[0].length); if (alle.filter(x => x === a || x.startsWith(c)).length < 2) best = n; }
      if (!best) return; const r = E("span", "sg-lg", v.slice(best)); s.firstChild.data = v.slice(0, best); s.firstChild.after(r);
      if (!s.querySelector(".g2-q") && !(s.parentElement.querySelector(":scope>.g2-q"))) { const q = E("button", "sec sg-q"); q.type = "button"; q.innerHTML = ISVG; q.title = tr("Explanation"); q.setAttribute("aria-label", tr("Explanation")); r.after(q); } });
  }
  function thema(r, unten, dk) {                               // 639zzzg opened a topic; unten = by a link: its group lies below it
    if (unten) { const g = r.closest("section.mg"), d = g && klappe(g); if (d && ist(d)) zeige(g, wo(r), r); }
    if (!D.body.classList.contains("fx-sp")) return; const L0 = D.getElementById("ms-list"), such = L0 && L0.classList.contains("ms-such");
    dk0 = dk && !/^→/.test(dk) ? dk : ""; voll0 = r.dataset.voll || ""; if (!such) Q(":is(details.ffold,details.wk)[open]", body()).forEach(d => { if (!d.parentElement.matches(".ms-body,.ms-teile")) d.open = false; });
    text(); if (mo) mo.disconnect(); mo = new MutationObserver(() => { frisch(); if (!moT) moT = setTimeout(() => { moT = 0; if (mo) text(); }, 150); }); mo.observe(body(), {childList: true, subtree: true});
  }
  // ---- taps -------------------------------------------------------------------------------------------------------------------
  D.addEventListener("click", e => {
    const x = e.target.closest && e.target.closest("summary,.sg-mehr,.ms-aus,#ms-find,.sg-q,.g2-q"); if (!x) return; const halt = () => { e.preventDefault(); e.stopImmediatePropagation(); };
    if (x.matches(".sg-q")) { halt(); x.parentElement.classList.toggle("sg-voll"); return; }
    if (x.matches(".g2-q")) { const s = x.closest("label.row,.sl,.row"), l = s && s.querySelector(".sg-lg"); if (l) l.parentElement.classList.toggle("sg-voll"); return; }
    if (x.id === "ms-find") { if (S) { weg(); schreib(false); } return; }
    if (x.matches(".sg-mehr")) { halt(); auf(x.closest("section.mg"), "mehr"); return; }
    if (x.matches(".ms-aus")) { if (S && S.el.contains(x)) { halt(); auf(S.el, "aus"); } return; }
    const d = x.parentElement; if (d.tagName !== "DETAILS") return; const such = !!D.querySelector("#ms-list.ms-such");
    if (ist(d) && !(such && d.closest("#ms-list")) && !d.closest("#ms-page")) { halt(); auf(d); return; }
    const b = body(); if (b && b.contains(d) && !d.open && !d.parentElement.matches(".ms-body,.ms-teile") && D.body.classList.contains("fx-sp") && !d.matches(".inline")) { halt(); tief(d); }
  }, true);
  window.MWSG = {ist, auf, zeile, thema, heim, malen, zurueck, zeigt: () => (S ? [key(S.el), S.v] : null)};
  const go = () => { malen(); setInterval(() => { if (!D.hidden) malen(); }, 1500); };
  if (D.readyState === "loading") D.addEventListener("DOMContentLoaded", go); else go();
  D.addEventListener("mwbau", () => { if (start) setTimeout(malen, 0); });
})();
</script>"""


def sg_inject(out):
    if 'id="sg-js"' in out:
        return out
    js = SG_JS.replace("/*SGTX*/{}", json.dumps(sg_tx(), ensure_ascii=False), 1).replace("/*SGW*/{}", json.dumps(SG_WICHTIG, ensure_ascii=False), 1)
    js = js.replace("/*SGU*/6", str(SG_UNTERWEGS), 1).replace("/*SGK*/{}", json.dumps(SG_KURZ, ensure_ascii=False), 1)
    return out.replace("</head>", SG_CSS + js + "</head>", 1)


# the manual (HELP_PAGE 540 + HELP_X): one paragraph in the chapter «Schnellstart» (start), all 5 languages
_HELP_SG = {
    "de": "<b>Menüs als Seiten:</b> In Einstellungen, Schutz, Verlauf und Mehr öffnet jede Zeile eine Seite an derselben Stelle, oben mit «‹ Zurück» und dem Titel; "
          "die Reiter bleiben sichtbar. Eine Gruppe zeigt zuerst das Wichtige, der Rest liegt unter «Mehr …», Ausgeschaltetes unter «Ausgeschaltet». Lange "
          "Erklärungen stehen hinter dem ⓘ. 🔍 findet alles, auch was unter «Mehr …» liegt.",
    "en": "<b>Menus as pages:</b> in Settings, Protection, History and More every row opens a page in the same place, with «‹ Back» and the title on top; the tabs stay "
          "visible. A group shows what matters first, the rest is under «More: …», what is off under «Switched off». Long explanations are behind the ⓘ. "
          "🔍 finds everything, also what lies under «More: …».",
    "fr": "<b>Menus en pages :</b> dans Réglages, Protection, Historique et Plus, chaque ligne ouvre une page au même endroit, avec « ‹ Retour » et le titre en haut ; les "
          "onglets restent visibles. Un groupe montre d’abord l’essentiel, le reste est sous « Plus : … », ce qui est désactivé sous « Désactivés ». Les longues "
          "explications sont derrière le ⓘ. 🔍 trouve tout, aussi ce qui est sous « Plus : … ».",
    "it": "<b>Menu come pagine:</b> in Impostazioni, Protezione, Cronologia e Altro ogni riga apre una pagina nello stesso posto, con «‹ Indietro» e il titolo in alto; le "
          "schede restano visibili. Un gruppo mostra prima l’essenziale, il resto è sotto «Altro: …», ciò che è spento sotto «Spenti». Le spiegazioni lunghe "
          "stanno dietro la ⓘ. 🔍 trova tutto, anche ciò che è sotto «Altro: …».",
    "rm": "<b>Menus sco paginas:</b> en Parameters, Protecziun, Cronologia e Dapli avra mintga lingia ina pagina al medem lieu, sura cun «‹ Enavos» ed il titel; ils "
          "registers restan visibels. Ina gruppa mussa l’emprim l’impurtant, il rest è sut «Dapli: …», quai ch’è deactivà sut «Deactivads». Explicaziuns lungas "
          "èn davos il ⓘ. 🔍 chatta tut, er quai ch’è sut «Dapli: …».",
}


def _help_sg(doc, lang):
    i = doc.find('<section id="start"')
    if i < 0 or 'id="start-sg"' in doc[i:]:
        return doc
    j = doc.find("</section>", i)
    return doc[:j] + '<p id="start-sg">' + _HELP_SG[lang] + "</p>" + doc[j:] if j > 0 else doc


_hp_en_sg = HELP_PAGE.find('<div lang="en">')
if _hp_en_sg > 0:
    HELP_PAGE = _help_sg(HELP_PAGE[:_hp_en_sg], "de") + _help_sg(HELP_PAGE[_hp_en_sg:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_sg(HELP_X[_L], _L)


def sg_selftest():
    for pg, T in SG_WICHTIG.items():
        have = {g: [i[0] for i in items] for g, items in MS_PAGES.get(pg, [])}
        for g, ids in T.items():
            miss = [i for i in ids if i not in have.get(g, [])]
            assert not miss, "639zzzzzzzzzzzzzzyb: %s › %s: %s" % (pg, g, miss)
    assert all(DE.get(k) and all(TRX[L].get(k) for L in ("fr", "it", "rm")) for k in _HX_SG), "639zzzzzzzzzzzzzzyb: a text is missing"
    p = render_page(WEB_PAGE, "settings")
    assert p.count('id="sg-js"') == 1 and "/*SGW*/" not in p and p.index('id="sg-js"') < p.index("</head>"), "639zzzzzzzzzzzzzzyb: the settings page"
    assert 'id="sg-js"' in render_page(MORE_PAGE, "more") and 'id="sg-js"' not in render_page(WEB_PAGE, "live"), "639zzzzzzzzzzzzzzyb: Mehr yes, Live no"
    n = sum(len(v) for T in SG_WICHTIG.values() for v in T.values())
    return "%d rows first in %d groups, the rest under «Mehr …»; every level a page" % (n, sum(len(T) for T in SG_WICHTIG.values()))


SELFTEST_EXTRA.append(("Menus as pages (639zzzzzzzzzzzzzzyb)", sg_selftest))
'''
zd_exec(SG_PY and "\n" * 20 + SG_PY, "639zzzzzzzzzzzzzzyb_menue_seiten.py")   # SG_PY starts on line 21: the line numbers are those of this file


# PAGE_FILTERS (P8b), outside the ZIP literal; without the ZIP sg_inject is missing - the folds and windows go as before
def _pf_sg(out, active, page):
    fn = globals().get("sg_inject")
    return fn(out) if fn is not None and active in ("settings", "protect", "cams", "rec", "more", "tools") and "</head>" in out else out


PAGE_FILTERS.append(_pf_sg)
