#@ MoveEye – Teil 639zzzzzzzzzzzzzmc: «🔐 Tresor», die Seite /tausch/tresor (öffnen, Dateien, Notizen, Zugangsdaten, Papierkorb, Notfall-Papier zum
#@   Drucken, Sicherung, «MoveEye sichern»), die Kachel im Rucksack (auch auf der Gästeseite, dort nur zum Ansehen), Texte in 5 Sprachen, Anleitung. Wird von werkzeuge/bauen.py mit den anderen Teilen zusammengesetzt.
#@ Thema: rucksack, programm, web
#@ Einstieg: TRESOR_PAGE, tresor_page_html(), _pf_639zzzzzzzzzzzzzmc() (PAGE_FILTERS: Kachel im Rucksack), TRESOR_TX
#@ Überschreibt: tausch_guest_html (639zzc)
#@ Startet: –
#@ Tests: werkzeuge/tresor_test.py, werkzeuge/schliessen_alle_test.py, tresor_seite_selftest
#@ Entscheide: Besitzer 24.12.2026 00:17 (Codewort): Restzeit sichtbar, «Jetzt schliessen», zu beim Verlassen der Seite; Passwörter verdeckt bis zum
#@   Antippen; Notfall-Papier beim Einrichten drucken; beide Codes verloren = weg, das vorher bestätigen; nie Namen, Anzahl oder Grösse, solange er zu ist
# ----------------------------------------------------------------------------
# Der Schlüssel der Sitzung (T) steht nur in dieser Seite im Arbeitsspeicher: kein localStorage, kein Cookie, keine Adresse. Neu laden = zu.
# Namen und Texte kommen nur mit textContent auf die Seite; HTML- und SVG-Dateien werden nie angezeigt, nur heruntergeladen.
# ----------------------------------------------------------------------------
TRESOR_PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>MoveEye - Vault</title>
<style>
/*BASECSS*/
.tr-back{color:var(--acc2);text-decoration:none;font-weight:600;min-height:44px;min-width:44px;display:inline-flex;align-items:center;gap:5px;white-space:nowrap}
html.mw-fenster .tr-back{display:none}
#tr .tr-bar{position:sticky;top:0;z-index:20;background:var(--bg);display:flex;align-items:center;gap:10px;padding:8px 0;margin-top:6px}
#tr .tr-bar .u-t{flex:1}#tr .tr-bar .u-btn{width:auto;margin:0;min-height:44px;flex:none;font-size:15px}
#tr .tr-left{font-variant-numeric:tabular-nums}#tr .tr-left.lo{color:var(--red)}
#tr .tr-err{color:var(--red);font-size:14px;margin-top:10px;line-height:1.4}#tr .tr-err:empty{display:none}
#tr .tr-ck{display:flex;align-items:flex-start;gap:10px;font-size:14px;line-height:1.4;margin-top:14px;min-height:44px}#tr .tr-ck input{width:22px;height:22px;flex:none;margin:0}
#tr .tr-row{display:flex;align-items:center}#tr .tr-row>.u-row{flex:1;min-width:0}
#tr .tr-ico{all:unset;box-sizing:border-box;cursor:pointer;min-width:44px;min-height:44px;display:flex;align-items:center;justify-content:center;font-size:17px;color:var(--acc);flex:none}
#tr .tr-ico:focus-visible{outline:2px solid var(--acc);outline-offset:-2px}
#tr .tr-bl+.tr-bl{border-top:.5px solid var(--line)}
#tr textarea{min-height:200px;resize:vertical;line-height:1.45}
#tr-view img,#tr-view video{display:block;max-width:100%;margin:12px auto 0;border-radius:10px}#tr-view audio{width:100%;margin-top:16px}
#tr-view pre{white-space:pre-wrap;overflow-wrap:anywhere;font:inherit;background:var(--panel);border-radius:12px;padding:12px;margin:12px 0 0}
#tr .tr-pw{font-family:ui-monospace,Menlo,Consolas,monospace;overflow-wrap:anywhere;-webkit-user-select:all;user-select:all}
#tr-paper{background:#fff;color:#000;border-radius:12px;padding:16px;margin-top:14px;line-height:1.45;font-size:15px}
#tr-paper h2{margin:0 0 6px;font-size:20px;color:#000}#tr-paper .c{font:600 19px/1.7 ui-monospace,Menlo,Consolas,monospace;letter-spacing:.04em;overflow-wrap:anywhere;margin:10px 0}
#tr-paper svg{width:170px;height:170px;display:block;margin:10px 0}#tr-paper ol{padding-left:22px;margin:8px 0}#tr-paper p{margin:8px 0}
body.tr-veil #tr-open,body.tr-veil #tr-lvl{filter:blur(18px)}
[hidden]{display:none!important}
@media print{body>*:not(main){display:none!important}main#tr{padding:0!important;max-width:none!important}#tr *{visibility:hidden}#tr-paper,#tr-paper *{visibility:visible}#tr-paper{position:absolute;left:0;top:0;width:100%;border-radius:0}}
</style></head><body>
<header>
  <h1>MoveEye</h1>
  <!--NAV-->
  <span class="hdr-ctl">
    <button class="sec" id="btn-theme" onclick="toggleTheme()">&#9728;</button>
    <button class="sec" id="btn-lang" onclick="toggleLang()">DE</button>
  </span>
</header>
<main id="tr" class="ui" data-mwb-skip data-rk-nosave>
  <a class="tr-back" href="/tausch">‹ <span data-i18n="File exchange">Digital backpack</span></a>
  <h2 class="u-h"><span class="u-ic" aria-hidden="true">🔐</span> <span data-i18n="Vault">Vault</span></h2>
  <section id="tr-shut"></section>
  <section id="tr-open" hidden></section>
  <section id="tr-lvl" hidden></section>
  <input type="file" id="tr-file" multiple hidden><input type="file" id="tr-imp" hidden>
</main>
<script>
/*COMMON*/
Object.assign(I18N.de, /*TRDE*/{});
(async () => {
  await initAppearance();
  const $i = s => document.getElementById(s), E = UI.el, shut = $i("tr-shut"), open = $i("tr-open"), lvl = $i("tr-lvl");
  const tf = (k, o) => t(k).replace(/\{(\w+)\}/g, (m, a) => o && a in o ? o[a] : m);
  document.title = "MoveEye – " + t("Vault");
  const JX = {"Content-Type": "application/json"};
  let T = "", END = 0, L = null, TAB = "file", Q = "", URLS = [], LV = null, BUSY = 0, ST = null, waitT = 0, SAVED = [];
  const btn = (tx, fn, cls) => { const b = E("button", "u-btn" + (cls ? " " + cls : ""), tx); b.type = "button"; b.onclick = () => fn(b); return b; };
  const field = (lab, o) => { const l = E("label", "u-f"), i = E(o && o.area ? "textarea" : "input"); if (!(o && o.area)) i.type = (o && o.type) || "text"; if (o && o.max) i.maxLength = o.max;
    i.autocomplete = (o && o.ac) || "off"; i.autocapitalize = "off"; i.spellcheck = false; i.setAttribute("autocorrect", "off"); if (o && o.v) i.value = o.v; l.append(lab, i); l.inp = i; return l; };
  const block = (...a) => { const b = E("div", "u-bl u-pad"); b.append(...a); return b; };
  const err = () => { const e = E("div", "tr-err"); e.setAttribute("role", "alert"); return e; };
  const day = s => new Date(s * 1000).toLocaleDateString([], {day: "2-digit", month: "2-digit", year: "numeric"});
  const when = s => day(s) + " " + new Date(s * 1000).toLocaleTimeString([], {hour: "2-digit", minute: "2-digit"});
  const size = n => n >= 1048576 ? (n / 1048576).toFixed(1) + " MB" : Math.max(1, Math.round(n / 1024)) + " KB";
  const check = tx => { const l = E("label", "tr-ck"), i = E("input"); i.type = "checkbox"; l.append(i, E("span", "", tx)); l.inp = i; return l; };
  const twice = (b, fn) => { if (b.dataset.sure) return fn(b); const o = b.textContent; b.dataset.sure = "1"; b.textContent = t("Really?"); setTimeout(() => { delete b.dataset.sure; b.textContent = o; }, 4000); };

  // ---- talking to MoveEye; the key of the session only in the header ----
  async function api(d, ms) {
    const ac = new AbortController(), tm = setTimeout(() => ac.abort(), ms || 60000);
    try {
      const r = await fetch("/api/tresor", {method: "POST", cache: "no-store", headers: Object.assign(T ? {"X-Tresor": T} : {}, JX), body: JSON.stringify(Object.assign({lang: LANG}, d)), signal: ac.signal});
      const j = await r.json(); if (j.closed && T) shutNow(t("The vault is closed.")); else if (j.left != null && T) END = Date.now() + j.left * 1000;
      return j;
    } catch (e) { return {ok: false, error: t("No answer from MoveEye - is it on?")}; } finally { clearTimeout(tm); }
  }
  async function get(path) {                                   // a file: complete, or an error
    const r = await fetch("/api/tresor" + path + "?lang=" + LANG, {cache: "no-store", headers: {"X-Tresor": T}});
    if (!r.ok) { let j = {}; try { j = await r.json(); } catch (e) {} if (j.closed) shutNow(t("The vault is closed.")); throw new Error(j.error || "HTTP " + r.status); }
    const n = +r.headers.get("Content-Length"), b = await r.blob(); if (r.headers.has("Content-Length") && n !== b.size) throw new Error(t("The file did not arrive completely."));
    if (T) END = Date.now() + IDLE; return [b, r.headers];
  }
  let IDLE = 300000, touched = 0;
  const touch = () => { if (!T) return; const n = Date.now(); if (n - touched > 15000) { touched = n; api({action: "touch"}); } };
  ["pointerdown", "keydown", "wheel", "touchmove"].forEach(e => addEventListener(e, touch, {passive: true}));
  const forget = () => { URLS.forEach(u => URL.revokeObjectURL(u)); URLS = []; };
  const level = (ic, title, fill, back) => { if (LV) { const x = LV; LV = null; x.close(); } lvl.textContent = ""; const tm = E("p", "u-mut", t("Vault open") + " · "); tm.append(E("span", "tr-left")); lvl.append(tm); fill(lvl); clock();
    const me = UI.open(lvl, {ic, title, back: () => { if (LV === me) LV = null; forget(); lvl.textContent = ""; if (back) back(); }}); LV = me; return me; };
  function shutNow(msg) {
    T = ""; L = null; Q = ""; const x = LV; LV = null; if (x) x.close(); lvl.textContent = ""; lvl.hidden = true; open.textContent = ""; open.hidden = true; forget(); SAVED.forEach(u => URL.revokeObjectURL(u)); SAVED = [];
    const m = $i("toast"); if (m) { m.textContent = ""; m.classList.remove("on"); } load(msg);          // (a message may name a file)
  }
  const closeIt = () => { const k = T; T = ""; if (k) fetch("/api/tresor", {method: "POST", headers: JX, keepalive: true, body: JSON.stringify({action: "close", token: k})}).catch(() => {}); };
  addEventListener("pagehide", () => { if (T) { const k = T; T = ""; try { navigator.sendBeacon("/api/tresor", new Blob([JSON.stringify({action: "close", token: k})], {type: "application/json"})); } catch (e) {} } });
  addEventListener("pageshow", e => { if (e.persisted) shutNow(""); });
  document.addEventListener("visibilitychange", () => { document.body.classList.toggle("tr-veil", document.hidden && !!T); if (!document.hidden) clock(); });
  function clock() {
    if (!T) return; const s = Math.max(0, Math.ceil((END - Date.now()) / 1000));
    if (s <= 0) { closeIt(); return shutNow(t("Closed after 5 minutes without doing anything.")); }
    document.querySelectorAll(".tr-left").forEach(e => { e.textContent = Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0"); e.classList.toggle("lo", s <= 60); });
  }
  setInterval(clock, 1000);

  // ---- closed ----
  async function load(msg) {
    shut.hidden = false; let j;
    try { j = await (await fetch("/api/tresor?lang=" + LANG, {cache: "no-store"})).json(); } catch (e) { j = {ok: false, error: t("No answer from MoveEye - is it on?")}; }
    ST = j; if (T) return; shut.textContent = ""; clearInterval(waitT);
    if (msg) shut.append(E("div", "u-warn", msg));
    if (!j.ok) { const b = block(E("div", "", j.error)); if (j.https) { const a = E("a", "u-btn", "🔒 " + t("To the secure page")); a.href = j.https; a.target = "_top"; b.append(a,
        E("p", "u-mut", t("The browser may warn once about the certificate: MoveEye made it itself."))); } shut.append(b); return; }
    IDLE = j.idle * 1000;
    if (!j.have) return j.admin ? setup(j) : shut.append(block(E("div", "", t("There is no vault yet. The administrator can set one up here."))));
    lock(j);
  }
  const silent = j => j && j.push === false ? E("div", "u-warn", "🔕 " + t("Push messages are switched off: nobody gets a message when the emergency code is used.")) : null;
  function lock(j) {
    let code = false, busy = false; const until = {pw: 0, nf: 0}, e = err(), f = field(t("Password"), {type: "password", ac: "current-password", max: 500}), g = field(t("Emergency code from the paper"), {max: 60});
    g.hidden = true; g.inp.autocapitalize = "characters"; g.inp.placeholder = "XXXX-XXXX-…";
    const go = btn("🔓 " + t("Open the vault"), async () => {
      const v = (code ? g : f).inp.value; if (!v) { (code ? g : f).inp.focus(); return; }
      const nf = code; busy = true; go.disabled = true; e.textContent = ""; go.textContent = "… " + t("Checking …");
      const r = await api(nf ? {action: "open", code: v} : {action: "open", password: v}, 90000); busy = false; tick();
      if (!r.ok) { e.textContent = r.error; if (r.wait) wait(r.wait, nf); (code ? g : f).inp.select(); return; }
      f.inp.value = g.inp.value = ""; enter(r);
    });
    function wait(n, nf) { until[nf ? "nf" : "pw"] = Date.now() + n * 1000; clearInterval(waitT); waitT = setInterval(tick, 1000); tick(); }      // password and emergency code wait separately
    function tick() { if (busy) return; const n = Math.ceil((until[code ? "nf" : "pw"] - Date.now()) / 1000); go.disabled = n > 0; go.textContent = n > 0 ? tf("Wait {n} s", {n}) : "🔓 " + t("Open the vault"); }
    [f, g].forEach(x => x.inp.addEventListener("keydown", k => { if (k.key === "Enter" && !go.disabled) go.click(); }));
    const sw = E("button", "u-lnk", "🆘 " + t("Emergency: open with the code on paper")); sw.type = "button";
    sw.onclick = () => { code = !code; f.hidden = code; g.hidden = !code; sw.textContent = code ? "‹ " + t("With the password") : "🆘 " + t("Emergency: open with the code on paper"); hint.hidden = !code; if (mute) mute.hidden = !code; e.textContent = ""; tick(); (code ? g : f).inp.focus(); };
    const hint = E("p", "u-mut", t("Small letters, spaces and hyphens do not matter. The owner gets a message at once.")); hint.hidden = true;
    const mute = silent(j); if (mute) mute.hidden = true;
    shut.append(block(E("div", "u-mut", t("Everybody sees the vault, only the password opens it. What is in it is encrypted.")), f, g, hint, ...(mute ? [mute] : []), go, e, sw));
    if (j.wait) wait(j.wait); if (j.wait_nf) wait(j.wait_nf, true);
    if (j.admin) { const b = E("div", "u-bl"), d = E("details", "u-fold"), s = E("summary", "u-row u-go"), x = E("div", "u-in"); s.append(UI.ic("❓"), E("span", "u-t", t("Password and emergency code lost?"))); d.append(s, x); b.append(d); shut.append(b);
      const c = check(t("I understand: without password and code nobody can open the old vault, also not MoveEye.")), e2 = err();
      x.append(E("p", "u-mut", t("You can begin with a new, empty vault. The old one stays on the drive, but closed.")), c, btn(t("Put the old vault aside"), b_ => { if (!c.inp.checked) { e2.textContent = t("Please tick the box first."); return; }
        twice(b_, async () => { const r = await api({action: "aside", sure: true}); if (r.ok) load(""); else e2.textContent = r.error; }); }, "u-red"), e2); }
  }
  function setup(j) {
    const a = field(tf("New password (at least {n} characters)", {n: j.min}), {type: "password", ac: "new-password", max: 500}), b = field(t("Again"), {type: "password", ac: "new-password", max: 500}), e = err();
    const c = check(t("I understand: if password AND emergency paper are lost, everything in the vault is lost. Nobody can help then."));
    const go = btn("🔐 " + t("Set up the vault"), async () => {
      if ([...a.inp.value].length < j.min) { e.textContent = tf("The password needs at least {n} characters.", {n: j.min}); return a.inp.focus(); }
      if (a.inp.value !== b.inp.value) { e.textContent = t("The two passwords are different."); return b.inp.focus(); }
      if (!c.inp.checked) { e.textContent = t("Please tick the box first."); return; }
      go.disabled = true; const r = await api({action: "setup", password: a.inp.value, sure: true}, 120000); go.disabled = false;
      if (!r.ok) { e.textContent = r.error; return; } a.inp.value = b.inp.value = ""; await enter(r); paper(r);
    });
    shut.append(block(E("div", "u-big", t("A place only for you")), E("p", "u-mut", t("Documents, photos, notes and passwords, encrypted on this device. Everybody sees that there is a vault, nobody sees what is in it.")), a, b, c, ...[silent(j)].filter(Boolean), go, e));
    const im = E("div", "u-bl"); im.append(UI.row({ic: "📥", t: t("Play back a backup file"), go: true, on: () => imp()})); shut.append(im);
  }

  // ---- the emergency paper ----
  function paper(r) {
    level("🆘", t("Emergency paper"), box => {
      const p = E("div"); p.id = "tr-paper"; const q = E("div"); if (r.qr) q.innerHTML = r.qr;        // (an SVG that MoveEye drew itself from the code)
      const o = E("ol"); [t("Open MoveEye → Digital backpack → Vault."), t("Tap «Emergency: open with the code on paper»."), t("Type the code or scan the QR code with the phone and copy it."), t("Everything in the vault can be read and saved then. The owner gets a message.")].forEach(x => o.append(E("li", "", x)));
      p.append(E("h2", "", "🔐 " + t("Emergency paper for the vault")), E("div", "", "MoveEye · " + day(Date.now() / 1000)), E("div", "c", r.code), q, o, E("p", "", t("Keep this paper like a passport: whoever has it can open the vault.")));
      const c = check(t("Printed (or written down) and put away safely. An older paper is not valid any more.")), e = err();
      const ok = btn(t("Done"), async () => { if (!c.inp.checked) { e.textContent = t("Please tick the box first."); return; } ok.disabled = true; const x = await api({action: "code_ok"}); ok.disabled = false; if (!x.ok) { e.textContent = x.error; return; } if (LV) LV.close(); list(); });
      box.append(...[silent(ST)].filter(Boolean), p, btn("🖨 " + t("Print"), () => print(), "u-2"), c, ok, e);
    }, () => { if (T) list(); });
  }

  // ---- open ----
  async function enter(r) { T = r.token; END = Date.now() + r.left * 1000; touched = Date.now(); clearInterval(waitT); shut.hidden = true; shut.textContent = ""; open.hidden = false; await list(); }
  async function list() { const j = await api({action: "list"}); if (!T) return; if (!j.ok) { open.textContent = ""; open.append(E("div", "u-warn", j.error)); return; } L = j; paint(); }
  function banner(tx, b, fn) { const d = E("div", "u-warn"); d.append(E("div", "", tx)); if (b) { const k = E("button", "u-lnk", b); k.type = "button"; k.onclick = fn; d.append(k); } open.append(d); }
  const KIC = {image: "🖼", video: "🎬", audio: "🎵", pdf: "📕", doc: "📄", text: "📝", archive: "🗜", other: "📦"};
  const live = () => L.items.filter(i => !i.del), bin = () => L.items.filter(i => i.del);
  function paint() {
    const y = scrollY; open.textContent = "";
    const bar = E("div", "tr-bar"), lt = E("span", "u-t", t("Vault open") + " · "); lt.append(E("span", "tr-left")); bar.append(lt, btn("🔒 " + t("Close now"), () => { closeIt(); shutNow(""); })); open.append(bar); clock();
    if (L.old) banner("⚠ " + t("The newest list was damaged - this is the one before. Please check what is missing."));
    if (L.used) banner("🆘 " + tf("Opened with the emergency code on {d}. Print a new paper, then the old code is not valid any more.", {d: when(L.used)}), t("New emergency paper"), newCode);
    else if (!L.paper) banner("🆘 " + t("The emergency paper is not confirmed yet."), t("New emergency paper"), newCode);
    if (ST.ro) banner("🔒 " + t("The memory card is write-protected - nothing can be saved in the vault now."));
    else if (L.snap_err) banner("⚠ " + t("«Back up MoveEye» did not work this time - please try «Save now»."));
    if (L.due) banner("💾 " + t("The last backup is older than three months."), t("Later"), async () => { await api({action: "later"}); list(); });
    const sg = E("div"); UI.seg(sg, [["file", t("Files")], ["note", t("Notes")], ["login", t("Logins")]], TAB, v => { TAB = v; Q = ""; paint(); }, t("Vault")); open.append(sg);
    const add = btn("＋ " + t({file: "Add files", note: "New note", login: "New login"}[TAB]), () => TAB === "file" ? $i("tr-file").click() : edit(TAB)); open.append(add);
    const up = E("div"); up.id = "tr-up"; up.setAttribute("role", "status"); open.append(up);
    const all = live().filter(i => i.k === TAB); if (all.length > 6) open.append(UI.search({ph: t("Search"), fn: v => { Q = v.toLowerCase(); rows(); }}));
    const bl = E("div", "u-bl"); open.append(bl);
    function rows() {
      bl.textContent = ""; const xs = all.filter(i => !Q || (i.n + " " + (i.u || "") + " " + (i.url || "")).toLowerCase().includes(Q));
      if (!xs.length) bl.append(E("div", "u-pad u-mut", t("Nothing here yet.")));
      xs.forEach(i => bl.append(UI.row({ic: TAB === "file" ? KIC[i.kind] || "📦" : TAB === "note" ? "📝" : "🔑", t: i.n, sub: TAB === "file" ? size(i.z) + " · " + day(i.t) : TAB === "login" ? i.u || "" : day(i.t), go: true, on: () => TAB === "file" ? view(i) : edit(TAB, i)})));
    }
    rows();
    const m = E("div", "u-bl"); open.append(m);
    m.append(UI.row({ic: "🛟", t: t("Back up MoveEye"), sub: L.snaps.length ? tf("last saved {d}", {d: when(L.snaps[0].t)}) : t("not saved yet"), go: true, on: snaps}),
      UI.row({ic: "💾", t: t("Backup file of the vault"), sub: L.backup ? tf("last {d}", {d: day(L.backup)}) : t("never yet"), go: true, on: backup}),
      UI.row({ic: "🗑", t: t("Bin"), v: String(bin().length || ""), go: true, on: trash}),
      UI.row({ic: "🔑", t: t("Password and emergency paper"), go: true, on: codes}),
      UI.row({ic: "📋", t: t("Who opened it"), go: true, on: diary}));
    scrollTo(0, y);
  }
  async function copy(tx, b) {
    let ok = false; try { await navigator.clipboard.writeText(tx); ok = true; } catch (e) {}
    if (!ok) { const a = E("textarea"); a.value = tx; a.readOnly = true; a.style.cssText = "position:fixed;left:-9999px;top:0"; document.body.append(a); a.select(); a.setSelectionRange(0, tx.length); try { ok = document.execCommand("copy"); } catch (e) {} a.remove(); }
    const o = b.textContent; b.textContent = ok ? "✓" : "✗"; setTimeout(() => { b.textContent = o; }, 1500);
  }

  // ---- notes and logins ----
  async function edit(k, i) {
    let d = {n: "", text: "", u: "", p: "", url: ""}; if (i) { d = await api({action: "get", id: i.id}); if (!T) return; if (!d.ok) return toast("⚠ " + d.error); }
    let dirty = false;
    let keep = null;
    level(k === "note" ? "📝" : "🔑", i ? d.n : t(k === "note" ? "New note" : "New login"), box => {
      const e = err(), n = field(t("Name"), {v: d.n, max: 160}), x = field(k === "note" ? t("Text") : t("Remark"), {area: true, v: d.text}); let u, p, w; box.append(n);
      const ic = (s, lab, fn) => { const b = E("button", "tr-ico", s); b.type = "button"; b.title = lab; b.setAttribute("aria-label", lab); b.onclick = () => fn(b); return b; };
      const line = (f, ...bs) => { const r = E("div"); r.style.cssText = "display:flex;align-items:flex-end;gap:4px"; f.style.cssText = "flex:1;min-width:0"; r.append(f, ...bs); return r; };
      if (k === "login") {
        u = field(t("User name"), {v: d.u, max: 300}); p = field(t("Password"), {type: "password", v: d.p, max: 1000, ac: "new-password"}); w = field(t("Address (web page)"), {v: d.url, max: 600}); x.inp.style.minHeight = "90px"; p.inp.classList.add("tr-pw");
        box.append(line(u, ic("📋", t("Copy"), b => copy(u.inp.value, b))), line(p, ic("👁", t("Show"), () => { p.inp.type = p.inp.type === "password" ? "text" : "password"; }), ic("📋", t("Copy"), b => copy(p.inp.value, b))), w);
      }
      box.append(x); box.addEventListener("input", () => { dirty = true; });
      keep = () => api(Object.assign({action: "save", k, n: n.inp.value, x: x.inp.value}, i ? {id: i.id} : {}, k === "login" ? {u: u.inp.value, p: p.inp.value, url: w.inp.value} : {}));
      const go = btn(t("Save"), async () => { go.disabled = true; const r = await keep(); go.disabled = false;
        if (!r.ok) { e.textContent = r.error; return; } dirty = false; if (LV) LV.close(); list(); });
      box.append(go, e); if (i) box.append(btn("🗑 " + t("Into the bin"), b => twice(b, async () => { const r = await api({action: "trash", id: i.id}); if (!r.ok) { e.textContent = r.error; return; } dirty = false; if (LV) LV.close(); list(); }), "u-2"));
      if (!i) setTimeout(() => n.inp.focus(), 60);
    }, async () => { if (!dirty || !T || !confirm(t("Save the changes?"))) return; const r = await keep(); if (!r.ok) toast("⚠ " + r.error); list(); });
  }

  // ---- files ----
  async function piece(q, buf) {
    for (let k = 0; ; k++) {
      const ac = new AbortController(), tm = setTimeout(() => ac.abort(), 90000);
      try { const r = await fetch("/api/tresor/chunk?" + q + "&lang=" + LANG, {method: "POST", headers: Object.assign({"Content-Type": "application/octet-stream"}, T ? {"X-Tresor": T} : {}), body: buf, signal: ac.signal}); const j = await r.json();
        if (j.closed) { shutNow(t("The vault is closed.")); throw {stop: j.error}; } if (j.ok) { if (T && j.left != null) END = Date.now() + j.left * 1000; return j; } if (r.status !== 408) throw {stop: j.error}; }
      catch (e) { if (e && e.stop) throw new Error(e.stop); if (k >= 5) throw new Error(t("No answer from MoveEye - is it on?")); await new Promise(z => setTimeout(z, 800 * (k + 1))); }
      finally { clearTimeout(tm); }
    }
  }
  async function send(files) {
    for (const f of files) {
      if (!T) return; const box = $i("tr-up") || E("div"), r = E("div", "u-bl u-pad"), pr = E("div"), st = E("div", "u-mut", "0 %"); r.append(E("div", "u-t", f.name), pr, st); box.append(r); UI.prog(pr, 0, f.name); let u = null; BUSY++;
      try {
        const s = await api({action: "up_start", n: f.name, size: f.size}); if (!s.ok) throw new Error(s.error); u = s.up;
        for (let a = 0; a < f.size; a += s.chunk) { let b; try { b = await f.slice(a, a + s.chunk).arrayBuffer(); } catch (e) { throw new Error(t("The file cannot be read on this device.")); }
          await piece("up=" + u + "&off=" + a, b); const pc = Math.min(100, Math.round((a + b.byteLength) / f.size * 100)); UI.prog(pr, pc, f.name); st.textContent = pc + " %"; }
        const e = await api({action: "up_finish", up: u}); if (!e.ok) throw new Error(e.error); u = null; r.remove();
      } catch (e) { st.textContent = "⚠ " + (e.message || e); st.style.color = "var(--red)"; if (u && T) api({action: "up_abort", up: u}); if (T) toast("⚠ " + f.name + ": " + (e.message || e)); }
      BUSY--;
    }
    if (T && !BUSY && !LV) { const bad = [...($i("tr-up") || E("div")).children]; await list(); if (T && $i("tr-up")) $i("tr-up").append(...bad); }
  }
  $i("tr-file").onchange = e => { const f = [...e.target.files]; e.target.value = ""; send(f); };
  const MIME = {jpg: "image/jpeg", jpeg: "image/jpeg", png: "image/png", gif: "image/gif", webp: "image/webp", heic: "image/heic", heif: "image/heif", avif: "image/avif", mp4: "video/mp4", m4v: "video/mp4", mov: "video/quicktime", webm: "video/webm", mp3: "audio/mpeg", m4a: "audio/mp4", wav: "audio/wav", ogg: "audio/ogg", pdf: "application/pdf", txt: "text/plain"};
  async function save(i, b) {
    if (!T) return;                                          // (closed while it was loading)
    const f = new File([b], i.n, {type: MIME[i.ext] || "application/octet-stream"}), ph = /iPhone|iPad|Android/.test(navigator.userAgent) || navigator.maxTouchPoints > 1;
    try { if (ph && navigator.canShare && navigator.canShare({files: [f]})) return await navigator.share({files: [f]}); } catch (e) { if (e && e.name === "AbortError") return; }
    const u = URL.createObjectURL(f), a = E("a"); SAVED.push(u); a.href = u; a.download = i.n; document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(u), 20000);
  }
  function view(i) {
    let blob = null;
    level(KIC[i.kind] || "📦", i.n, box => {
      const v = E("div"); v.id = "tr-view"; const st = E("div", "u-mut", "… " + t("Decrypting …")); v.append(st); const e = err();
      const need = async () => blob || (blob = (await get("/file/" + i.id))[0]);
      const url = (b, ty) => { const u = URL.createObjectURL(new Blob([b], {type: ty})); URLS.push(u); return u; };
      box.append(v, e, btn("⬇ " + t("Save on this device"), async b => { b.disabled = true; e.textContent = ""; try { await save(i, await need()); } catch (x) { e.textContent = "⚠ " + (x.message || x); } b.disabled = false; }, "u-2"),
        E("p", "u-mut", t("A saved file is not encrypted any more.")));
      const n = field(t("Name"), {v: i.n, max: 160}); box.append(n, btn(t("Rename"), async () => { const r = await api({action: "rename", id: i.id, n: n.inp.value}); if (!r.ok) { e.textContent = r.error; return; } if (LV) LV.close(); list(); }, "u-2"),
        btn("🗑 " + t("Into the bin"), b => twice(b, async () => { const r = await api({action: "trash", id: i.id}); if (!r.ok) { e.textContent = r.error; return; } if (LV) LV.close(); list(); }), "u-2"));
      (async () => {
        try {
          const only = () => { st.textContent = t("This file can only be downloaded."); };
          if (i.kind === "pdf") { if (!ST.pdf) return only(); let p = 1, max = 1; const im = E("img"); im.alt = ""; v.append(im); const nav = E("div", "u-two"), no = E("div", "u-mut u-mid");
            const go = async d => { p = Math.min(max, Math.max(1, p + d)); st.textContent = "…"; const [b, h] = await get("/pdf/" + i.id + "/" + p); max = +h.get("X-Pages") || 1; if (!v.isConnected) return; im.src = url(b, "image/jpeg"); st.textContent = ""; no.textContent = p + " / " + max; nav.hidden = max < 2; };
            const tr_ = d => go(d).catch(x => { st.textContent = "⚠ " + (x.message || x); }); nav.append(btn("‹", () => tr_(-1), "u-2"), btn("›", () => tr_(1), "u-2")); v.append(no, nav); return await go(0); }
          if (["image", "video", "audio", "text"].includes(i.kind) && !["svg", "html", "htm", "xml"].includes(i.ext)) {
            if (i.kind === "text" && i.z > 2e6) return only(); const b = await need(); if (!v.isConnected) return; st.textContent = "";
            if (i.kind === "text") return v.append(E("pre", "", await b.text()));
            const m = E(i.kind === "image" ? "img" : i.kind); if (i.kind !== "image") { m.controls = true; m.playsInline = true; } else m.alt = ""; m.onerror = only; m.src = url(b, MIME[i.ext] || "application/octet-stream"); v.append(m); return; }
          only();
        } catch (x) { st.textContent = "⚠ " + (x.message || x); }
      })();
    });
  }

  // ---- bin, codes, log ----
  function trash() { level("🗑", t("Bin"), box => {
    const xs = bin(), b = E("div", "u-bl"); box.append(E("p", "u-mut", t("After 30 days things in the bin are deleted for good, the next time the vault is opened.")), b); if (!xs.length) b.append(E("div", "u-pad u-mut", t("The bin is empty.")));
    xs.forEach(i => { const r = E("div", "tr-row tr-bl"), k = E("button", "tr-ico", "↩"), z = E("button", "tr-ico", "✕"); k.type = z.type = "button"; k.title = t("Put back"); z.title = t("Delete for good"); [k, z].forEach(q => q.setAttribute("aria-label", q.title));
      k.onclick = async () => { await api({action: "untrash", id: i.id}); await list(); if (T) trash(); }; z.onclick = () => twice(z, async () => { await api({action: "purge", id: i.id}); await list(); if (T) trash(); });
      r.append(UI.row({ic: i.k === "file" ? KIC[i.kind] || "📦" : i.k === "note" ? "📝" : "🔑", t: i.n, sub: tf("deleted {d}", {d: day(i.del)})}), k, z); b.append(r); });
    if (xs.length) box.append(btn(t("Empty the bin"), q => twice(q, async () => { await api({action: "purge", all: true}); await list(); if (T) trash(); }), "u-red")); }); }
  async function newCode() { const r = await api({action: "code_new"}); if (!T) return; if (r.ok) paper(r); else toast("⚠ " + r.error); }
  function codes() { level("🔑", t("Password and emergency paper"), box => {
    const nf = L.mode === "nf", o = field(t("Present password"), {type: "password", ac: "current-password"}), a = field(tf("New password (at least {n} characters)", {n: ST.min}), {type: "password", ac: "new-password", max: 500}), b = field(t("Again"), {type: "password", ac: "new-password", max: 500}), e = err();
    if (nf) o.hidden = true;
    box.append(block(...(nf ? [E("p", "u-mut", t("Opened with the emergency code: a new password can be set without the old one."))] : []), o, a, b, btn(t("Change the password"), async g => {
      if (a.inp.value !== b.inp.value) { e.textContent = t("The two passwords are different."); return; } g.disabled = true; const r = await api({action: "password", old: o.inp.value, password: a.inp.value}, 120000); g.disabled = false;
      if (!r.ok) { e.textContent = r.error; return; } if (LV) LV.close(); toast("✓ " + t("Password changed.")); list(); }), e),
      block(E("div", "", t("A new paper makes the old one invalid - as soon as you confirm it.")), btn("🆘 " + t("New emergency paper"), newCode, "u-2"))); }); }
  const LOGT = {new: "Vault set up", open_pw: "Opened with the password", open_nf: "Opened with the EMERGENCY CODE", pw: "Password changed", code: "New emergency code", paper: "Emergency paper confirmed", import: "Backup played back"};
  function diary() { level("📋", t("Who opened it"), box => { const b = E("div", "u-bl"); box.append(b); L.log.forEach(x => b.append(UI.row({t: t(LOGT[x.a] || x.a), sub: when(x.t) + " · " + x.w}))); }); }

  // ---- backup of the vault ----
  function backup() { level("💾", t("Backup file of the vault"), box => {
    const e = err(); box.append(block(E("div", "", t("One file with everything, still encrypted. It opens only with the password or the emergency code of today. Keep it on another device.")),
      btn("⬇ " + t("Download the backup file"), async b => { b.disabled = true; const r = await api({action: "backup"}); b.disabled = false; if (!r.ok) { e.textContent = r.error; return; }
        const a = E("a"); a.href = r.url; a.download = ""; document.body.append(a); a.click(); a.remove(); setTimeout(() => { if (T) api({action: "list"}).then(j => { if (j.ok) { L = j; } }); }, 4000); }), e),
      block(E("div", "", t("Play back: the present vault is put aside on the drive, the one of the file takes its place.")), btn("📥 " + t("Play back a backup file"), () => imp(), "u-2"))); }); }
  function imp() { $i("tr-imp").click(); }
  $i("tr-imp").onchange = ev => { const f = ev.target.files[0]; ev.target.value = ""; if (!f) return;
    level("📥", t("Play back a backup file"), box => {
      const st = E("div", "u-mut", f.name), pr = E("div"), e = err(), p = field(t("Password of this backup"), {type: "password", ac: "off"}), c = field(t("or its emergency code"), {max: 60}), g = btn(t("Check and play back"), async () => {
        g.disabled = true; e.textContent = ""; st.textContent = "… " + t("Checking every file …"); const r = await api(Object.assign({action: "imp_open"}, c.inp.value ? {code: c.inp.value} : {password: p.inp.value}), 1800000); g.disabled = false; st.textContent = "";
        if (!r.ok) { e.textContent = r.error; return; } if (LV) LV.close(); await enter(r); toast("✓ " + t("The backup was played back.")); });
      p.hidden = c.hidden = g.hidden = true; box.append(block(st, pr, p, c, g, e)); UI.prog(pr, 0, f.name);
      (async () => { try { const s = await api({action: "imp_start", size: f.size}); if (!s.ok) throw new Error(s.error);
        for (let a = 0; a < f.size; a += s.chunk) { if (!box.isConnected || !st.isConnected) return; await piece("imp=1&up=" + s.up + "&off=" + a, await f.slice(a, a + s.chunk).arrayBuffer()); UI.prog(pr, Math.min(100, (a + s.chunk) / f.size * 100), f.name); }
        pr.hidden = true; p.hidden = c.hidden = g.hidden = false; p.inp.focus(); } catch (x) { e.textContent = "⚠ " + (x.message || x); } })();
    }); };

  // ---- MoveEye's own settings ----
  const WHY = {auto: "by itself", hand: "by hand", before: "before playing back"};
  function snaps() { level("🛟", t("Back up MoveEye"), box => {
    const e = err(), b = E("div", "u-bl"); box.append(E("p", "u-mut", t("All settings with Wi-Fi and hotspot passwords, push addresses and keys. Saved by itself when the vault is opened with the password and something has changed; the last 5 stay.")),
      E("p", "u-mut", t("Login passwords are never stored readable, also not here: after playing back they work again, but nobody can read them.")), btn(t("Save now"), async g => { g.disabled = true; const r = await api({action: "snap"}, 120000); g.disabled = false; if (!r.ok) { e.textContent = r.error; return; } toast("✓ " + t("Saved") + (r.miss ? " · " + r.miss : "")); await list(); if (T) snaps(); }), e, b);
    if (!L.snaps.length) b.append(E("div", "u-pad u-mut", t("not saved yet"))); L.snaps.forEach(s => b.append(UI.row({ic: "🛟", t: when(s.t), sub: "MoveEye " + s.ver + " · " + t(WHY[s.why] || s.why), go: true, on: () => snap(s)}))); }); }
  async function snap(s) { const j = await api({action: "snap_info", id: s.id}); if (!T) return; if (!j.ok) return toast("⚠ " + j.error); level("🛟", when(s.t), box => {
    const e = err(), c = check(t("Replace the present settings of MoveEye with these. The present ones are saved in the vault first.")), b = E("div", "u-bl");
    b.append(UI.row({t: t("Settings"), v: String(j.n)}), UI.row({t: t("Users"), v: String(j.users)}), UI.row({t: t("Wi-Fi networks"), v: String(j.wifi)}), UI.row({t: t("Keys and small files"), v: String(j.files)})); box.append(b); if (j.miss) box.append(E("div", "u-warn", j.miss));
    box.append(c, btn("↩ " + t("Play back"), g => { if (!c.inp.checked) { e.textContent = t("Please tick the box first."); return; } twice(g, async () => { g.disabled = true; const r = await api({action: "snap_restore", id: s.id, sure: true}, 300000); g.disabled = false; if (!r.ok) { e.textContent = r.error; return; }
      if (LV) LV.close(); alert(tf("Played back: settings, {a} files, {b} Wi-Fi networks. Please restart MoveEye now.", {a: r.files, b: r.wifi}) + (r.bad ? "\n" + tf("{n} parts did not work.", {n: r.bad}) : "")); list(); }); }, "u-red"), e); }); }
  load("");
})();
</script>
</body></html>
"""


# ---- texts (English key: Deutsch, français, italiano, rumantsch) ----------------------------------------------------------------------
TRESOR_TX = {                                                # not «_HX…»: the German goes to the data zip, too (without it there is no vault page)
    "Vault": ("Tresor", "Coffre-fort", "Cassaforte", "Tresor"),
    "The vault is closed.": ("Der Tresor ist zu.", "Le coffre-fort est fermé.", "La cassaforte è chiusa.", "Il tresor è serrà."),
    "No answer from MoveEye - is it on?": ("Keine Antwort von MoveEye – ist es eingeschaltet?", "Pas de réponse de MoveEye – est-il allumé ?", "Nessuna risposta da MoveEye – è acceso?", "Nagina resposta da MoveEye – è el envidà?"),
    "The file did not arrive completely.": ("Die Datei kam nicht vollständig an.", "Le fichier n’est pas arrivé en entier.", "Il file non è arrivato completo.", "La datoteca n’è betg arrivada cumpletta."),
    "Closed after 5 minutes without doing anything.": ("Nach 5 Minuten ohne Tun geschlossen.", "Fermé après 5 minutes sans activité.", "Chiusa dopo 5 minuti senza attività.", "Serrà suenter 5 minutas senza activitad."),
    "The browser may warn once about the certificate: MoveEye made it itself.": ("Der Browser warnt vielleicht einmal wegen des Zertifikats: MoveEye hat es selbst gemacht.", "Le navigateur avertit peut-être une fois à cause du certificat : MoveEye l’a créé lui-même.", "Il browser forse avvisa una volta per il certificato: MoveEye lo ha creato da sé.", "Il navigatur avertescha forsa ina giada pervi dal certificat: MoveEye ha fatg el sez."),
    "There is no vault yet. The administrator can set one up here.": ("Es gibt noch keinen Tresor. Der Administrator kann ihn hier einrichten.", "Il n’y a pas encore de coffre-fort. L’administrateur peut le créer ici.", "Non c’è ancora una cassaforte. L’amministratore può crearla qui.", "I na dat anc nagin tresor. L’administratur po endrizzar el qua."),
    "Emergency code from the paper": ("Notfall-Code vom Papier", "Code d’urgence du papier", "Codice d’emergenza dal foglio", "Code d’urgenza dal palpiri"),
    "Open the vault": ("Tresor öffnen", "Ouvrir le coffre-fort", "Aprire la cassaforte", "Avrir il tresor"),
    "Vault open": ("Tresor offen", "Coffre-fort ouvert", "Cassaforte aperta", "Tresor avert"),
    "Wait {n} s": ("Warten {n} s", "Attendre {n} s", "Attendere {n} s", "Spetgar {n} s"),
    "Emergency: open with the code on paper": ("Notfall: mit dem Code auf Papier öffnen", "Urgence : ouvrir avec le code sur papier", "Emergenza: aprire con il codice su carta", "Urgenza: avrir cun il code sin palpiri"),
    "With the password": ("Mit dem Passwort", "Avec le mot de passe", "Con la password", "Cun il pled-clav"),
    "Small letters, spaces and hyphens do not matter. The owner gets a message at once.": ("Kleinbuchstaben, Leerzeichen und Striche spielen keine Rolle. Der Besitzer bekommt sofort eine Nachricht.", "Les minuscules, les espaces et les tirets n’ont pas d’importance. Le propriétaire reçoit tout de suite un message.", "Minuscole, spazi e trattini non contano. Il proprietario riceve subito un messaggio.", "Minusclas, spazis e stritgs na giogan nagina rolla. Il possessur survegn immediat in messadi."),
    "Everybody sees the vault, only the password opens it. What is in it is encrypted.": ("Alle sehen den Tresor, nur das Passwort öffnet ihn. Der Inhalt ist verschlüsselt.", "Tout le monde voit le coffre-fort, seul le mot de passe l’ouvre. Le contenu est chiffré.", "Tutti vedono la cassaforte, solo la password la apre. Il contenuto è cifrato.", "Tuts vesan il tresor, mo il pled-clav al avra. Il cuntegn è criptà."),
    "Password and emergency code lost?": ("Passwort und Notfall-Code verloren?", "Mot de passe et code d’urgence perdus ?", "Password e codice d’emergenza persi?", "Pers il pled-clav ed il code d’urgenza?"),
    "I understand: without password and code nobody can open the old vault, also not MoveEye.": ("Verstanden: Ohne Passwort und Code kann niemand den alten Tresor öffnen, auch MoveEye nicht.", "Compris : sans mot de passe ni code, personne ne peut ouvrir l’ancien coffre-fort, pas même MoveEye.", "Capito: senza password e codice nessuno può aprire la vecchia cassaforte, nemmeno MoveEye.", "Chapì: senza pled-clav e code na po nagin avrir il vegl tresor, er betg MoveEye."),
    "You can begin with a new, empty vault. The old one stays on the drive, but closed.": ("Du kannst mit einem neuen, leeren Tresor beginnen. Der alte bleibt auf dem Laufwerk, aber zu.", "Tu peux commencer avec un nouveau coffre-fort vide. L’ancien reste sur le disque, mais fermé.", "Puoi ricominciare con una cassaforte nuova e vuota. La vecchia resta sull’unità, ma chiusa.", "Ti pos cumenzar cun in nov tresor vid. Il vegl resta sin il disc, ma serrà."),
    "Put the old vault aside": ("Alten Tresor beiseitelegen", "Mettre l’ancien coffre-fort de côté", "Mettere da parte la vecchia cassaforte", "Metter da la vart il vegl tresor"),
    "Please tick the box first.": ("Bitte zuerst das Kästchen ankreuzen.", "Coche d’abord la case.", "Spunta prima la casella.", "Crutscha l’emprim la chaschetta."),
    "New password (at least {n} characters)": ("Neues Passwort (mindestens {n} Zeichen)", "Nouveau mot de passe (au moins {n} caractères)", "Nuova password (almeno {n} caratteri)", "Nov pled-clav (almain {n} caracters)"),
    "I understand: if password AND emergency paper are lost, everything in the vault is lost. Nobody can help then.": ("Verstanden: Sind Passwort UND Notfall-Papier verloren, ist alles im Tresor weg. Dann kann niemand helfen.", "Compris : si le mot de passe ET le papier d’urgence sont perdus, tout le contenu est perdu. Personne ne peut alors aider.", "Capito: se password E foglio d’emergenza sono persi, tutto il contenuto è perso. Nessuno può aiutare.", "Chapì: sch’il pled-clav ED il palpiri d’urgenza èn pers, è tut il cuntegn pers. Lura na po nagin gidar."),
    "Set up the vault": ("Tresor einrichten", "Créer le coffre-fort", "Creare la cassaforte", "Endrizzar il tresor"),
    "The password needs at least {n} characters.": ("Das Passwort braucht mindestens {n} Zeichen.", "Le mot de passe doit avoir au moins {n} caractères.", "La password deve avere almeno {n} caratteri.", "Il pled-clav dovra almain {n} caracters."),
    "A place only for you": ("Ein Platz nur für dich", "Un endroit rien que pour toi", "Un posto solo per te", "In lieu mo per tai"),
    "Documents, photos, notes and passwords, encrypted on this device. Everybody sees that there is a vault, nobody sees what is in it.": ("Dokumente, Fotos, Notizen und Passwörter, verschlüsselt auf diesem Gerät. Alle sehen, dass es einen Tresor gibt, niemand sieht, was darin ist.", "Documents, photos, notes et mots de passe, chiffrés sur cet appareil. Tout le monde voit qu’il y a un coffre-fort, personne ne voit ce qu’il contient.", "Documenti, foto, note e password, cifrati su questo dispositivo. Tutti vedono che c’è una cassaforte, nessuno vede cosa contiene.", "Documents, fotografias, notizias e pleds-clav, criptads sin quest apparat. Tuts vesan ch’i dat in tresor, nagin na vesa tge ch’è lien."),
    "Play back a backup file": ("Sicherungsdatei einspielen", "Restaurer un fichier de sauvegarde", "Ripristinare un file di backup", "Importar ina datoteca da segirezza"),
    "Emergency paper": ("Notfall-Papier", "Papier d’urgence", "Foglio d’emergenza", "Palpiri d’urgenza"),
    "Open MoveEye → Digital backpack → Vault.": ("MoveEye → Digitaler Rucksack → Tresor öffnen.", "Ouvrir MoveEye → Sac à dos numérique → Coffre-fort.", "Aprire MoveEye → Zaino digitale → Cassaforte.", "Avrir MoveEye → Satgados digital → Tresor."),
    "Tap «Emergency: open with the code on paper».": ("«Notfall: mit dem Code auf Papier öffnen» antippen.", "Toucher «Urgence : ouvrir avec le code sur papier».", "Toccare «Emergenza: aprire con il codice su carta».", "Tutgar «Urgenza: avrir cun il code sin palpiri»."),
    "Type the code or scan the QR code with the phone and copy it.": ("Den Code eintippen, oder den QR-Code mit dem Handy scannen und kopieren.", "Saisir le code, ou scanner le code QR avec le téléphone et le copier.", "Digitare il codice, oppure scansionare il codice QR con il telefono e copiarlo.", "Endatar il code, u scannar il code QR cun il telefonin e copiar el."),
    "Everything in the vault can be read and saved then. The owner gets a message.": ("Dann lässt sich alles im Tresor lesen und speichern. Der Besitzer bekommt eine Nachricht.", "Tout le contenu peut alors être lu et enregistré. Le propriétaire reçoit un message.", "Allora tutto il contenuto si può leggere e salvare. Il proprietario riceve un messaggio.", "Lura po tut il cuntegn vegnir legì e memorisà. Il possessur survegn in messadi."),
    "Emergency paper for the vault": ("Notfall-Papier für den Tresor", "Papier d’urgence pour le coffre-fort", "Foglio d’emergenza per la cassaforte", "Palpiri d’urgenza per il tresor"),
    "Keep this paper like a passport: whoever has it can open the vault.": ("Bewahre dieses Papier auf wie einen Pass: Wer es hat, kann den Tresor öffnen.", "Garde ce papier comme un passeport : qui l’a peut ouvrir le coffre-fort.", "Conserva questo foglio come un passaporto: chi lo ha può aprire la cassaforte.", "Tegna quest palpiri sco in pass: tgi che ha el po avrir il tresor."),
    "Printed (or written down) and put away safely. An older paper is not valid any more.": ("Gedruckt (oder abgeschrieben) und sicher versorgt. Ein älteres Papier gilt nicht mehr.", "Imprimé (ou recopié) et rangé en lieu sûr. Un papier plus ancien n’est plus valable.", "Stampato (o trascritto) e messo al sicuro. Un foglio più vecchio non vale più.", "Stampà (u copià) e mess en segirezza. In palpiri pli vegl na vala betg pli."),
    "Close now": ("Jetzt schliessen", "Fermer maintenant", "Chiudi ora", "Serrar ussa"),
    "The newest list was damaged - this is the one before. Please check what is missing.": ("Die neuste Liste war beschädigt – das ist die davor. Bitte schau nach, was fehlt.", "La liste la plus récente était endommagée – voici la précédente. Vérifie ce qui manque.", "L’elenco più recente era danneggiato – questo è il precedente. Controlla cosa manca.", "La pli nova glista era donnegiada – quai è quella d’avant. Controllescha tge che manca."),
    "Opened with the emergency code on {d}. Print a new paper, then the old code is not valid any more.": ("Am {d} mit dem Notfall-Code geöffnet. Druck ein neues Papier, dann gilt der alte Code nicht mehr.", "Ouvert le {d} avec le code d’urgence. Imprime un nouveau papier, l’ancien code ne sera alors plus valable.", "Aperta il {d} con il codice d’emergenza. Stampa un nuovo foglio, poi il vecchio codice non vale più.", "Avert ils {d} cun il code d’urgenza. Stampa in nov palpiri, lura na vala il vegl code betg pli."),
    "New emergency paper": ("Neues Notfall-Papier", "Nouveau papier d’urgence", "Nuovo foglio d’emergenza", "Nov palpiri d’urgenza"),
    "Push messages are switched off: nobody gets a message when the emergency code is used.": ("Push-Nachrichten sind ausgeschaltet: Niemand bekommt eine Nachricht, wenn der Notfall-Code benutzt wird.", "Les messages push sont désactivés : personne ne reçoit de message si le code d’urgence est utilisé.", "I messaggi push sono disattivati: nessuno riceve un messaggio se viene usato il codice d’emergenza.", "Ils messadis push èn deactivads: nagin na survegn in messadi sch’il code d’urgenza vegn duvrà."),
    "The emergency paper is not confirmed yet.": ("Das Notfall-Papier ist noch nicht bestätigt.", "Le papier d’urgence n’est pas encore confirmé.", "Il foglio d’emergenza non è ancora confermato.", "Il palpiri d’urgenza n’è anc betg confermà."),
    "The last backup is older than three months.": ("Die letzte Sicherung ist älter als drei Monate.", "La dernière sauvegarde a plus de trois mois.", "L’ultimo backup ha più di tre mesi.", "L’ultima segirezza ha passa trais mais."),
    "Notes": ("Notizen", "Notes", "Note", "Notizias"),
    "Logins": ("Zugänge", "Accès", "Accessi", "Access"),
    "Nothing here yet.": ("Noch nichts da.", "Encore rien ici.", "Ancora niente qui.", "Anc nagut qua."),
    "Back up MoveEye": ("MoveEye sichern", "Sauvegarder MoveEye", "Salvare MoveEye", "Segirar MoveEye"),
    "last saved {d}": ("zuletzt gesichert {d}", "dernière sauvegarde {d}", "ultimo salvataggio {d}", "segirà l’ultima giada {d}"),
    "not saved yet": ("noch nicht gesichert", "pas encore sauvegardé", "non ancora salvato", "anc betg segirà"),
    "Backup file of the vault": ("Sicherungsdatei des Tresors", "Fichier de sauvegarde du coffre-fort", "File di backup della cassaforte", "Datoteca da segirezza dal tresor"),
    "last {d}": ("zuletzt {d}", "dernière {d}", "ultimo {d}", "l’ultima giada {d}"),
    "never yet": ("noch nie", "encore jamais", "ancora mai", "anc mai"),
    "Bin": ("Papierkorb", "Corbeille", "Cestino", "Chanaster"),
    "Password and emergency paper": ("Passwort und Notfall-Papier", "Mot de passe et papier d’urgence", "Password e foglio d’emergenza", "Pled-clav e palpiri d’urgenza"),
    "Who opened it": ("Wer geöffnet hat", "Qui l’a ouvert", "Chi l’ha aperta", "Tgi ch’ha avert"),
    "Address (web page)": ("Adresse (Webseite)", "Adresse (page web)", "Indirizzo (pagina web)", "Adressa (pagina web)"),
    "Into the bin": ("In den Papierkorb", "Mettre à la corbeille", "Nel cestino", "En il chanaster"),
    "The file cannot be read on this device.": ("Die Datei lässt sich auf diesem Gerät nicht lesen.", "Le fichier ne peut pas être lu sur cet appareil.", "Il file non si può leggere su questo dispositivo.", "La datoteca na po betg vegnir legida sin quest apparat."),
    "Decrypting …": ("Wird entschlüsselt …", "Déchiffrement …", "Decifratura …", "Vegn decriptà …"),
    "Save on this device": ("Auf diesem Gerät speichern", "Enregistrer sur cet appareil", "Salva su questo dispositivo", "Memorisar sin quest apparat"),
    "A saved file is not encrypted any more.": ("Eine gespeicherte Datei ist nicht mehr verschlüsselt.", "Un fichier enregistré n’est plus chiffré.", "Un file salvato non è più cifrato.", "Ina datoteca memorisada n’è betg pli criptada."),
    "This file can only be downloaded.": ("Diese Datei lässt sich nur herunterladen.", "Ce fichier peut seulement être téléchargé.", "Questo file si può solo scaricare.", "Questa datoteca po mo vegnir telechargiada."),
    "After 30 days things in the bin are deleted for good, the next time the vault is opened.": ("Nach 30 Tagen wird hier endgültig gelöscht, beim nächsten Öffnen des Tresors.", "Après 30 jours, tout est supprimé définitivement à la prochaine ouverture du coffre-fort.", "Dopo 30 giorni tutto viene eliminato per sempre alla prossima apertura della cassaforte.", "Suenter 30 dis vegn tut stizzà definitivamain, la proxima giada ch’il tresor vegn avert."),
    "The bin is empty.": ("Der Papierkorb ist leer.", "La corbeille est vide.", "Il cestino è vuoto.", "Il chanaster è vid."),
    "Put back": ("Zurückholen", "Restaurer", "Ripristina", "Prender enavos"),
    "deleted {d}": ("gelöscht {d}", "supprimé {d}", "eliminato {d}", "stizzà {d}"),
    "Empty the bin": ("Papierkorb leeren", "Vider la corbeille", "Svuota il cestino", "Svidar il chanaster"),
    "Present password": ("Jetziges Passwort", "Mot de passe actuel", "Password attuale", "Pled-clav actual"),
    "Opened with the emergency code: a new password can be set without the old one.": ("Mit dem Notfall-Code geöffnet: Ein neues Passwort geht ohne das alte.", "Ouvert avec le code d’urgence : un nouveau mot de passe est possible sans l’ancien.", "Aperta con il codice d’emergenza: si può impostare una nuova password senza la vecchia.", "Avert cun il code d’urgenza: in nov pled-clav va senza il vegl."),
    "Change the password": ("Passwort ändern", "Changer le mot de passe", "Cambia la password", "Midar il pled-clav"),
    "Password changed.": ("Passwort geändert.", "Mot de passe changé.", "Password cambiata.", "Midà il pled-clav."),
    "A new paper makes the old one invalid - as soon as you confirm it.": ("Ein neues Papier macht das alte ungültig – sobald du es bestätigst.", "Un nouveau papier rend l’ancien invalide – dès que tu le confirmes.", "Un nuovo foglio rende nullo il vecchio – appena lo confermi.", "In nov palpiri renda nunvalaivel il vegl – uschespert che ti confermas el."),
    "One file with everything, still encrypted. It opens only with the password or the emergency code of today. Keep it on another device.": ("Eine Datei mit allem, weiterhin verschlüsselt. Sie geht nur mit dem heutigen Passwort oder Notfall-Code auf. Bewahre sie auf einem anderen Gerät auf.", "Un fichier avec tout, toujours chiffré. Il s’ouvre seulement avec le mot de passe ou le code d’urgence d’aujourd’hui. Garde-le sur un autre appareil.", "Un file con tutto, ancora cifrato. Si apre solo con la password o il codice d’emergenza di oggi. Conservalo su un altro dispositivo.", "Ina datoteca cun tut, anc adina criptada. Ella s’avra mo cun il pled-clav u il code d’urgenza dad oz. Tegna ella sin in auter apparat."),
    "Download the backup file": ("Sicherungsdatei herunterladen", "Télécharger le fichier de sauvegarde", "Scarica il file di backup", "Telechargiar la datoteca da segirezza"),
    "Play back: the present vault is put aside on the drive, the one of the file takes its place.": ("Einspielen: Der jetzige Tresor wird auf dem Laufwerk beiseitegelegt, der aus der Datei kommt an seine Stelle.", "Restaurer : le coffre-fort actuel est mis de côté sur le disque, celui du fichier prend sa place.", "Ripristinare: la cassaforte attuale viene messa da parte sull’unità, quella del file prende il suo posto.", "Importar: il tresor actual vegn mess da la vart sin il disc, quel da la datoteca vegn en ses lieu."),
    "Password of this backup": ("Passwort dieser Sicherung", "Mot de passe de cette sauvegarde", "Password di questo backup", "Pled-clav da questa segirezza"),
    "or its emergency code": ("oder ihr Notfall-Code", "ou son code d’urgence", "o il suo codice d’emergenza", "u ses code d’urgenza"),
    "Check and play back": ("Prüfen und einspielen", "Vérifier et restaurer", "Verifica e ripristina", "Controllar ed importar"),
    "Checking every file …": ("Jede Datei wird geprüft …", "Vérification de chaque fichier …", "Verifica di ogni file …", "Mintga datoteca vegn controllada …"),
    "The backup was played back.": ("Die Sicherung ist eingespielt.", "La sauvegarde est restaurée.", "Il backup è ripristinato.", "La segirezza è importada."),
    "All settings with Wi-Fi and hotspot passwords, push addresses and keys. Saved by itself when the vault is opened with the password and something has changed; the last 5 stay.": ("Alle Einstellungen mit WLAN- und Hotspot-Passwörtern, Push-Adressen und Schlüsseln. Sichert von selbst, wenn du den Tresor mit dem Passwort öffnest und sich etwas geändert hat; die letzten 5 bleiben.", "Tous les réglages avec les mots de passe Wi-Fi et hotspot, les adresses push et les clés. Sauvegarde automatique à l’ouverture avec le mot de passe si quelque chose a changé ; les 5 dernières restent.", "Tutte le impostazioni con le password Wi-Fi e hotspot, gli indirizzi push e le chiavi. Si salva da sé quando apri con la password e qualcosa è cambiato; restano le ultime 5.", "Tut ils parameters cun pleds-clav WLAN e hotspot, adressas push e clavs. Segirescha da sez, sche ti avras cun il pled-clav ed insatge è sa midà; las ultimas 5 restan."),
    "Login passwords are never stored readable, also not here: after playing back they work again, but nobody can read them.": ("Anmelde-Passwörter sind nirgends lesbar gespeichert, auch hier nicht: Nach dem Zurückspielen funktionieren sie wieder, aber niemand kann sie lesen.", "Les mots de passe de connexion ne sont enregistrés lisibles nulle part, ici non plus : après la restauration ils fonctionnent à nouveau, mais personne ne peut les lire.", "Le password di accesso non sono salvate leggibili da nessuna parte, nemmeno qui: dopo il ripristino funzionano di nuovo, ma nessuno può leggerle.", "Ils pleds-clav d’annunzia n’èn nagliur memorisads legiblamain, er betg qua: suenter la restauraziun funcziunan els puspè, ma nagin na po leger els."),
    "«Back up MoveEye» did not work this time - please try «Save now».": ("«MoveEye sichern» hat diesmal nicht geklappt – bitte «Jetzt sichern» versuchen.", "«Sauvegarder MoveEye» n’a pas fonctionné cette fois – essaie «Sauvegarder maintenant».", "«Salvare MoveEye» questa volta non ha funzionato – prova «Salva ora».", "«Segirar MoveEye» n’ha questa giada betg funcziunà – emprova «Segirar ussa»."),
    "Save now": ("Jetzt sichern", "Sauvegarder maintenant", "Salva ora", "Segirar ussa"),
    "Replace the present settings of MoveEye with these. The present ones are saved in the vault first.": ("Die jetzigen Einstellungen von MoveEye durch diese ersetzen. Die jetzigen werden zuerst im Tresor gesichert.", "Remplacer les réglages actuels de MoveEye par ceux-ci. Les actuels sont d’abord sauvegardés dans le coffre-fort.", "Sostituire le impostazioni attuali di MoveEye con queste. Le attuali vengono prima salvate nella cassaforte.", "Remplazzar ils parameters actuals da MoveEye cun quests. Ils actuals vegnan l’emprim segirads en il tresor."),
    "Wi-Fi networks": ("WLAN-Netze", "Réseaux Wi-Fi", "Reti Wi-Fi", "Raits WLAN"),
    "Keys and small files": ("Schlüssel und kleine Dateien", "Clés et petits fichiers", "Chiavi e piccoli file", "Clavs e pitschnas datotecas"),
    "Play back": ("Zurückspielen", "Restaurer", "Ripristina", "Restaurar"),
    "Played back: settings, {a} files, {b} Wi-Fi networks. Please restart MoveEye now.": ("Zurückgespielt: Einstellungen, {a} Dateien, {b} WLAN-Netze. Bitte MoveEye jetzt neu starten.", "Restauré : réglages, {a} fichiers, {b} réseaux Wi-Fi. Redémarre MoveEye maintenant.", "Ripristinati: impostazioni, {a} file, {b} reti Wi-Fi. Riavvia ora MoveEye.", "Restaurà: parameters, {a} datotecas, {b} raits WLAN. Reavia MoveEye ussa."),
    "{n} parts did not work.": ("{n} Teile gingen nicht.", "{n} parties n’ont pas fonctionné.", "{n} parti non hanno funzionato.", "{n} parts n’han betg funcziunà."),
    "Remark": ("Bemerkung", "Remarque", "Osservazione", "Remartga"),
    "Vault set up": ("Tresor eingerichtet", "Coffre-fort créé", "Cassaforte creata", "Endrizzà il tresor"),
    "Save the changes?": ("Änderungen speichern?", "Enregistrer les modifications ?", "Salvare le modifiche?", "Memorisar las midadas?"),
    "New note": ("Neue Notiz", "Nouvelle note", "Nuova nota", "Nova notizia"),
    "New login": ("Neuer Zugang", "Nouvel accès", "Nuovo accesso", "Nov access"),
    "Add files": ("Dateien hinzufügen", "Ajouter des fichiers", "Aggiungi file", "Agiuntar datotecas"),
    "Opened with the password": ("Mit dem Passwort geöffnet", "Ouvert avec le mot de passe", "Aperta con la password", "Avert cun il pled-clav"),
    "Opened with the EMERGENCY CODE": ("Mit dem NOTFALL-CODE geöffnet", "Ouvert avec le CODE D’URGENCE", "Aperta con il CODICE D’EMERGENZA", "Avert cun il CODE D’URGENZA"),
    "Password changed": ("Passwort geändert", "Mot de passe changé", "Password cambiata", "Midà il pled-clav"),
    "New emergency code": ("Neuer Notfall-Code", "Nouveau code d’urgence", "Nuovo codice d’emergenza", "Nov code d’urgenza"),
    "Emergency paper confirmed": ("Notfall-Papier bestätigt", "Papier d’urgence confirmé", "Foglio d’emergenza confermato", "Confermà il palpiri d’urgenza"),
    "Backup played back": ("Sicherung eingespielt", "Sauvegarde restaurée", "Backup ripristinato", "Importà la segirezza"),
    "by itself": ("von selbst", "automatique", "automatico", "da sez"),
    "by hand": ("von Hand", "à la main", "a mano", "a maun"),
    "before playing back": ("vor dem Zurückspielen", "avant la restauration", "prima del ripristino", "avant la restauraziun"),
    "The vault file is damaged.": ("Die Tresor-Datei ist beschädigt.", "Le fichier du coffre-fort est endommagé.", "Il file della cassaforte è danneggiato.", "La datoteca dal tresor è donnegiada."),
    "Not enough memory to open the vault - close other things and try again.": ("Zu wenig Arbeitsspeicher zum Öffnen – schliesse anderes und versuch es nochmals.", "Pas assez de mémoire pour ouvrir – ferme autre chose et réessaie.", "Memoria insufficiente per aprire – chiudi altro e riprova.", "Memda pauca memoria per avrir – serra auter ed emprova anc ina giada."),
    "This entry is damaged or was changed.": ("Dieser Eintrag ist beschädigt oder wurde verändert.", "Cet élément est endommagé ou a été modifié.", "Questo elemento è danneggiato o è stato modificato.", "Quest element è donnegià u è vegnì midà."),
    "The chosen drive is not plugged in - the vault is on it.": ("Das gewählte Laufwerk ist nicht eingesteckt – der Tresor liegt darauf.", "Le disque choisi n’est pas branché – le coffre-fort est dessus.", "L’unità scelta non è collegata – la cassaforte è lì.", "Il disc tschernì n’è betg connectà – il tresor è lasura."),
    "The memory card is write-protected - nothing can be saved in the vault now.": ("Die Speicherkarte ist schreibgeschützt – jetzt lässt sich nichts im Tresor speichern.", "La carte mémoire est protégée en écriture – rien ne peut être enregistré dans le coffre-fort.", "La scheda è protetta da scrittura – ora non si può salvare nulla nella cassaforte.", "La carta da memoria è protegida – ussa na po nagut vegnir memorisà en il tresor."),
    "The list of the vault is damaged - play back a backup.": ("Die Liste des Tresors ist beschädigt – spiel eine Sicherung ein.", "La liste du coffre-fort est endommagée – restaure une sauvegarde.", "L’elenco della cassaforte è danneggiato – ripristina un backup.", "La glista dal tresor è donnegiada – importescha ina segirezza."),
    "The vault is full.": ("Der Tresor ist voll.", "Le coffre-fort est plein.", "La cassaforte è piena.", "Il tresor è plain."),
    "Could not be saved on the drive.": ("Liess sich nicht auf dem Laufwerk speichern.", "Impossible d’enregistrer sur le disque.", "Impossibile salvare sull’unità.", "N’ha betg pudì vegnir memorisà sin il disc."),
    "The vault is busy - try again in a moment.": ("Der Tresor ist beschäftigt – versuch es gleich nochmals.", "Le coffre-fort est occupé – réessaie dans un instant.", "La cassaforte è occupata – riprova tra poco.", "Il tresor è occupà – emprova anc ina giada en in mument."),
    "Too many wrong tries - wait {n} seconds.": ("Zu viele falsche Versuche – warte {n} Sekunden.", "Trop d’essais faux – attends {n} secondes.", "Troppi tentativi sbagliati – attendi {n} secondi.", "Memia blers emprovas faussas – spetga {n} secundas."),
    "Wrong password or code.": ("Falsches Passwort oder falscher Code.", "Mot de passe ou code faux.", "Password o codice sbagliato.", "Fauss pled-clav u code."),
    "There is already a vault.": ("Es gibt schon einen Tresor.", "Il y a déjà un coffre-fort.", "C’è già una cassaforte.", "I dat gia in tresor."),
    "Not enough free space on the storage.": ("Zu wenig freier Platz auf dem Speicher.", "Pas assez de place libre sur le stockage.", "Spazio libero insufficiente.", "Memia pauc spazi liber sin la memoria."),
    "There is no vault yet.": ("Es gibt noch keinen Tresor.", "Il n’y a pas encore de coffre-fort.", "Non c’è ancora una cassaforte.", "I na dat anc nagin tresor."),
    "The emergency code has a typing mistake - compare every group with the paper.": ("Im Notfall-Code ist ein Tippfehler – vergleiche jede Gruppe mit dem Papier.", "Le code d’urgence contient une faute de frappe – compare chaque groupe avec le papier.", "Nel codice d’emergenza c’è un errore di battitura – confronta ogni gruppo con il foglio.", "En il code d’urgenza è in sbagl da tippar – cumpareglia mintga gruppa cun il palpiri."),
    "The upload was interrupted - start again.": ("Das Hochladen wurde unterbrochen – fang nochmals an.", "L’envoi a été interrompu – recommence.", "Il caricamento è stato interrotto – ricomincia.", "Il transferiment è vegnì interrut – cumenza da nov."),
    "Could not be read from the drive.": ("Liess sich nicht vom Laufwerk lesen.", "Impossible de lire le disque.", "Impossibile leggere dall’unità.", "N’ha betg pudì vegnir legì dal disc."),
    "This is not a backup of the vault.": ("Das ist keine Sicherung des Tresors.", "Ce n’est pas une sauvegarde du coffre-fort.", "Questo non è un backup della cassaforte.", "Quai n’è betg ina segirezza dal tresor."),
    "The backup is damaged or incomplete - nothing was changed.": ("Die Sicherung ist beschädigt oder unvollständig – es wurde nichts geändert.", "La sauvegarde est endommagée ou incomplète – rien n’a été modifié.", "Il backup è danneggiato o incompleto – nulla è stato modificato.", "La segirezza è donnegiada u incumpletta – nagut n’è vegnì midà."),
    "The settings could not be played back.": ("Die Einstellungen liessen sich nicht zurückspielen.", "Les réglages n’ont pas pu être restaurés.", "Impossibile ripristinare le impostazioni.", "Ils parameters n’han betg pudì vegnir restaurads."),
    "Time for a backup of the vault: open it and download the backup file.": ("Zeit für eine Sicherung des Tresors: öffnen und die Sicherungsdatei herunterladen.", "C’est le moment de sauvegarder le coffre-fort : l’ouvrir et télécharger le fichier de sauvegarde.", "È ora di fare un backup della cassaforte: aprirla e scaricare il file di backup.", "Temp per ina segirezza dal tresor: avrir el e telechargiar la datoteca da segirezza."),
    "The vault opens only over the secure page (https).": ("Der Tresor öffnet nur über die sichere Seite (https).", "Le coffre-fort s’ouvre seulement par la page sécurisée (https).", "La cassaforte si apre solo tramite la pagina sicura (https).", "Il tresor s’avra mo sur la pagina segira (https)."),
    "The Python package «cryptography» is missing - the vault cannot be used.": ("Das Python-Paket «cryptography» fehlt – der Tresor geht nicht.", "Le paquet Python «cryptography» manque – le coffre-fort ne peut pas être utilisé.", "Manca il pacchetto Python «cryptography» – la cassaforte non si può usare.", "Il pachet Python «cryptography» manca – il tresor na po betg vegnir duvrà."),
    "{n} wrong tries to open the vault ({who}).": ("{n} falsche Versuche, den Tresor zu öffnen ({who}).", "{n} essais faux pour ouvrir le coffre-fort ({who}).", "{n} tentativi sbagliati di aprire la cassaforte ({who}).", "{n} emprovas faussas dad avrir il tresor ({who})."),
    "The vault was opened with the emergency code ({who}).": ("Der Tresor wurde mit dem Notfall-Code geöffnet ({who}).", "Le coffre-fort a été ouvert avec le code d’urgence ({who}).", "La cassaforte è stata aperta con il codice d’emergenza ({who}).", "Il tresor è vegnì avert cun il code d’urgenza ({who})."),
    "The vault was put aside ({who}). A new one can be set up.": ("Der Tresor wurde beiseitegelegt ({who}). Ein neuer kann eingerichtet werden.", "Le coffre-fort a été mis de côté ({who}). Un nouveau peut être créé.", "La cassaforte è stata messa da parte ({who}). Se ne può creare una nuova.", "Il tresor è vegnì mess da la vart ({who}). In nov po vegnir endrizzà."),
    "The password of the vault was changed ({who}).": ("Das Passwort des Tresors wurde geändert ({who}).", "Le mot de passe du coffre-fort a été changé ({who}).", "La password della cassaforte è stata cambiata ({who}).", "Il pled-clav dal tresor è vegnì midà ({who})."),
    "The vault has a new emergency code ({who}), the old paper is not valid any more.": ("Der Tresor hat einen neuen Notfall-Code ({who}), das alte Papier gilt nicht mehr.", "Le coffre-fort a un nouveau code d’urgence ({who}), l’ancien papier n’est plus valable.", "La cassaforte ha un nuovo codice d’emergenza ({who}), il vecchio foglio non vale più.", "Il tresor ha in nov code d’urgenza ({who}), il vegl palpiri na vala betg pli."),
    "MoveEye settings were played back from the vault ({who}).": ("Einstellungen von MoveEye wurden aus dem Tresor zurückgespielt ({who}).", "Les réglages de MoveEye ont été restaurés depuis le coffre-fort ({who}).", "Le impostazioni di MoveEye sono state ripristinate dalla cassaforte ({who}).", "Ils parameters da MoveEye èn vegnids restaurads or dal tresor ({who})."),
    "This address is not valid any more - tap the button again.": ("Diese Adresse gilt nicht mehr – tippe nochmals auf den Knopf.", "Cette adresse n’est plus valable – touche à nouveau le bouton.", "Questo indirizzo non vale più – tocca di nuovo il pulsante.", "Questa adressa na vala betg pli – tutga anc ina giada il buttun."),
    "Wi-Fi passwords could not be read on this device.": ("WLAN-Passwörter liessen sich auf diesem Gerät nicht lesen.", "Les mots de passe Wi-Fi n’ont pas pu être lus sur cet appareil.", "Impossibile leggere le password Wi-Fi su questo dispositivo.", "Ils pleds-clav WLAN n’han betg pudì vegnir legids sin quest apparat."),
    "That did not work.": ("Das hat nicht geklappt.", "Cela n’a pas fonctionné.", "Non ha funzionato.", "Quai n’ha betg funcziunà."),
    "Encrypted, only for the owner - opens with a password": ("Verschlüsselt, nur für den Besitzer – öffnet mit Passwort", "Chiffré, pour le propriétaire – s’ouvre avec un mot de passe", "Cifrata, per il proprietario – si apre con una password", "Criptà, mo per il possessur – s’avra cun in pled-clav"),
    "The vault can only be opened after logging in.": ("Der Tresor lässt sich nur nach dem Anmelden öffnen.", "Le coffre-fort s’ouvre seulement après connexion.", "La cassaforte si apre solo dopo l’accesso.", "Il tresor s’avra mo suenter l’annunzia."),
}
hx_register(TRESOR_TX)


def tresor_page_html():
    keys = set(re.findall(r'"((?:[^"\\]|\\.)*)"', TRESOR_PAGE)) | set(TRESOR_TX)
    de = {k: DE[k] for k in keys if k in DE}
    return render_page(TRESOR_PAGE, "more").replace("/*TRDE*/{}", json.dumps(de, ensure_ascii=False).replace("</", "<\\/"), 1)


# ---- the tile in the digital backpack (everybody who sees the backpack), and for guests a closed one without an address -------------------------------
TRS_ROW_JS = r"""<script>
(function () {
  var hub = document.getElementById("tz-hub"), T = /*TRROW*/{}; if (!hub) return;
  try { Object.assign(I18N.de, T); } catch (e) {}
  var a = UI.tile({ic: "🔐", sq: true, go: true, t: "", sub: t("Encrypted, only for the owner - opens with a password"), href: "/tausch/tresor", id: "tz-tresor", cls: "tz-row"});
  a.querySelector(".u-t").prepend(UI.el("b", "", t("Vault"))); hub.appendChild(a);
})();
</script>"""


def _pf_639zzzzzzzzzzzzzmc(html, active, page):
    if page is not TAUSCH_PAGE or not TRESOR_PAGE:
        return html
    i = html.rfind("</body>")
    tx = {k: DE.get(k, k) for k in ("Vault", "Encrypted, only for the owner - opens with a password")}
    return html if i < 0 else html[:i] + TRS_ROW_JS.replace("/*TRROW*/{}", json.dumps(tx, ensure_ascii=False), 1) + html[i:]


PAGE_FILTERS.append(_pf_639zzzzzzzzzzzzzmc)
_tausch_guest_html_trs = tausch_guest_html


# wraps: tausch_guest_html
def tausch_guest_html(token):                                # + the vault: guests see that there is one, nothing else
    import html as _h
    L = sx_req_lang()
    tile = ('<div id="g-tresor" style="border:1px solid #1f2b3a;border-radius:12px;background:#111822;padding:12px 14px;margin:14px 0 0">🔐 <b>'
            + _h.escape(tr("Vault", L)) + '</b><div class="mut">' + _h.escape(tr("The vault can only be opened after logging in.", L)) + "</div></div>")
    return _tausch_guest_html_trs(token).replace("</main>", tile + "</main>", 1)


# ---- the manual: one point in the section «Digital backpack» (5 languages) -------------------------------------------------------------
_HELP_TRESOR = {
    "de": ("🔐 Tresor", "(Mehr → 🎒 Digitaler Rucksack → Tresor): Dokumente, Fotos, Notizen und Zugänge, verschlüsselt auf dem Gerät. Alle sehen den Tresor, öffnen kann ihn nur, wer das Passwort (mindestens 10 Zeichen) oder den Notfall-Code auf Papier hat. Einrichten kann ihn der Administrator; dabei druckst du das Notfall-Papier und legst es sicher weg. Er schliesst nach 5 Minuten ohne Tun, beim Verlassen der Seite und mit «Jetzt schliessen». Wird der Notfall-Code benutzt oder fünfmal falsch geraten, kommt eine Push-Nachricht. «MoveEye sichern» legt alle Einstellungen samt WLAN-Passwörtern und Schlüsseln in den Tresor und spielt sie wieder zurück. Lade alle drei Monate die Sicherungsdatei herunter: Sie bleibt verschlüsselt und geht auch ohne MoveEye auf (Programm tresor_oeffnen.py). <b>Sind Passwort und Notfall-Papier verloren, ist der Inhalt weg</b> – niemand kann helfen. Wer den Notfall-Code gesehen hat, kommt hinein, bis ein neuer bestätigt ist; alte Sicherungen gehen immer mit dem alten Code auf. Der Tresor geht nur über die sichere Seite (https) oder am Gerät selbst. Wer das laufende Gerät mit Systemrechten beherrscht, während der Tresor offen ist, könnte mitlesen."),
    "en": ("🔐 Vault", "(More → 🎒 Digital backpack → Vault): documents, photos, notes and logins, encrypted on the device. Everybody sees the vault, but only the password (at least 10 characters) or the emergency code on paper opens it. The administrator sets it up; you print the emergency paper then and put it away safely. It closes after 5 minutes without doing anything, when you leave the page and with «Close now». If the emergency code is used or somebody guesses wrong five times, a push message comes. «Back up MoveEye» puts all settings with Wi-Fi passwords and keys into the vault and plays them back. Download the backup file every three months: it stays encrypted and also opens without MoveEye (program tresor_oeffnen.py). <b>If password and emergency paper are lost, the content is gone</b> – nobody can help. Whoever has seen the emergency code can get in until a new one is confirmed; old backups always open with the old code. The vault opens only over the secure page (https) or on the device itself. Somebody with system rights on the running device could read along while the vault is open."),
    "fr": ("🔐 Coffre-fort", "(Plus → 🎒 Sac à dos numérique → Coffre-fort) : documents, photos, notes et accès, chiffrés sur l’appareil. Tout le monde voit le coffre-fort, seul le mot de passe (au moins 10 caractères) ou le code d’urgence sur papier l’ouvre. L’administrateur le crée ; imprime alors le papier d’urgence et range-le en lieu sûr. Il se ferme après 5 minutes sans activité, en quittant la page et avec «Fermer maintenant». Si le code d’urgence est utilisé ou après cinq essais faux, un message push arrive. «Sauvegarder MoveEye» met tous les réglages avec les mots de passe Wi-Fi et les clés dans le coffre-fort et les restaure. Télécharge le fichier de sauvegarde tous les trois mois : il reste chiffré et s’ouvre aussi sans MoveEye (programme tresor_oeffnen.py). <b>Si le mot de passe et le papier d’urgence sont perdus, le contenu est perdu</b> – personne ne peut aider. Qui a vu le code d’urgence peut entrer jusqu’à ce qu’un nouveau soit confirmé ; les anciennes sauvegardes s’ouvrent toujours avec l’ancien code. Le coffre-fort s’ouvre seulement par la page sécurisée (https) ou sur l’appareil même. Une personne ayant les droits système sur l’appareil pourrait lire pendant qu’il est ouvert."),
    "it": ("🔐 Cassaforte", "(Altro → 🎒 Zaino digitale → Cassaforte): documenti, foto, note e accessi, cifrati sul dispositivo. Tutti vedono la cassaforte, ma la apre solo la password (almeno 10 caratteri) o il codice d’emergenza su carta. La crea l’amministratore; stampa allora il foglio d’emergenza e mettilo al sicuro. Si chiude dopo 5 minuti senza attività, lasciando la pagina e con «Chiudi ora». Se viene usato il codice d’emergenza o dopo cinque tentativi sbagliati arriva un messaggio push. «Salvare MoveEye» mette tutte le impostazioni con le password Wi-Fi e le chiavi nella cassaforte e le ripristina. Scarica il file di backup ogni tre mesi: resta cifrato e si apre anche senza MoveEye (programma tresor_oeffnen.py). <b>Se password e foglio d’emergenza sono persi, il contenuto è perso</b> – nessuno può aiutare. Chi ha visto il codice d’emergenza può entrare finché non ne viene confermato uno nuovo; i vecchi backup si aprono sempre con il vecchio codice. La cassaforte si apre solo tramite la pagina sicura (https) o sul dispositivo stesso. Chi ha i diritti di sistema sul dispositivo potrebbe leggere mentre è aperta."),
    "rm": ("🔐 Tresor", "(Dapli → 🎒 Satgados digital → Tresor): documents, fotografias, notizias ed access, criptads sin l’apparat. Tuts vesan il tresor, ma mo il pled-clav (almain 10 caracters) u il code d’urgenza sin palpiri al avra. L’administratur endrizza el; stampa lura il palpiri d’urgenza e metta el en segirezza. El sa serra suenter 5 minutas senza activitad, cun bandunar la pagina e cun «Serrar ussa». Sch’il code d’urgenza vegn duvrà u suenter tschintg emprovas faussas vegn in messadi push. «Segirar MoveEye» metta tut ils parameters cun ils pleds-clav WLAN e las clavs en il tresor e restaurescha els. Telechargia la datoteca da segirezza mintga trais mais: ella resta criptada e s’avra er senza MoveEye (program tresor_oeffnen.py). <b>Sch’il pled-clav ed il palpiri d’urgenza èn pers, è il cuntegn pers</b> – nagin na po gidar. Tgi che ha vis il code d’urgenza po entrar fin ch’in nov è confermà; veglias segirezzas s’avran adina cun il vegl code. Il tresor s’avra mo sur la pagina segira (https) u sin l’apparat sez. Tgi che ha ils dretgs dal sistem sin l’apparat pudess leger durant ch’il tresor è avert."),
}
_hp_en_trs = HELP_PAGE.find('<div lang="en">')
if _hp_en_trs > 0:
    HELP_PAGE = _help_vk(HELP_PAGE[:_hp_en_trs], "de", _HELP_TRESOR) + _help_vk(HELP_PAGE[_hp_en_trs:], "en", _HELP_TRESOR)
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_vk(HELP_X[_L], _L, _HELP_TRESOR)


def tresor_seite_selftest():
    p = tresor_page_html()
    assert "/*TRDE*/{}" not in p and p.count('id="ui-js"') == 1 and "localStorage" not in TRESOR_PAGE and "document.cookie" not in TRESOR_PAGE
    ks = set(re.findall(r'\btf?\("((?:[^"\\]|\\.)*)"', TRESOR_PAGE))
    miss = [k for k in ks if k not in DE or any(k not in TRX[L] for L in ("fr", "it", "rm"))]
    assert not miss, miss
    assert HELP_PAGE.count("🔐 Tresor</b>") == 1 and all("tresor_oeffnen.py" in HELP_X[L] for L in ("fr", "it", "rm"))
    assert 'href: "/tausch/tresor"' in TRS_ROW_JS and all(len(v) == 4 and all(v) for v in TRESOR_TX.values())
    return "%d texts in 5 languages, tile, manual" % len(TRESOR_TX)


SELFTEST_EXTRA.append(("«Vault»: page (639zzzzzzzzzzzzzmc)", tresor_seite_selftest))
