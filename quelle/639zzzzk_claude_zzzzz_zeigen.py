#@ MoveEye – Teil 639zzzzk_claude_zzzzz_zeigen: «Chatten mit Claude» – Werkzeuge «🖼 Zeigen» (show_media: Bilder und Videos aus dem Rucksack – auch «Für alle» und «🤖 Claude» –, aus den Aufnahmen und das aktuelle Kamerabild direkt im Chat, eines gross oder bis 6 als Kacheln) und «📋 Fragebogen-Karte» (question_card: ankündigen mit «Los / Noch nicht», Runden mit höchstens 4 Fragen und 2–4 Möglichkeiten, Schlussfrage ✅ / ❌ / ✏️; die Antworten gehen als Nachricht an Claude). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: blinki, programm
#@ Einstieg: _639zzzzk_claude_zzzzz_zeigen_routes() (ROUTE_HOOKS: /api/claude/form (POST)), _pf_ccz() (PAGE_FILTERS), ccz_on(), ccq_forms(),
#@    ccq_answer()
#@ Überschreibt: cc_call (639zzzzk_claude_zzzz_video), ccf_acts_note (639zzzzk_claude_zzz_steuern), ccf_run_tool (639zzzzk_claude_zzzz_video),
#@    ccf_tool_defs (639zzzzk_claude_zzzz_video), ccf_view (639zzzzk_claude_zzzz_video)
#@ Startet: –
#@ Tests: werkzeuge/claude_steuern_test.py, werkzeuge/claude_zeigen_test.py, werkzeuge/dateimanager_test.py, werkzeuge/schliessen_alle_test.py,
#@    bkfrag_selftest, bks_selftest, ccz_selftest
#@ Entscheide: Bilder aus Rucksack und Aufnahmen im Chat zeigen, nur über die bestehenden geschützten Adressen (Besitzer, Fragebogen 07.12.2026)
# ----------------------------------------------------------------------------
# Auftrag «2026-12-07_chat-bilder-fragen» (Fragebogen des Besitzers 07.12.2026, Wer = Pi):
#  Zeigen     show_media: action «find» (source backpack | recordings, query = Teil von Name / Ordner / Datum) gibt Kennungen
#             («bp:<id>», «rec:<name>»), action «show» zeigt bis CCZ_MAX davon (dazu «camera» = das aktuelle Kamerabild). Quellen NUR:
#             Rucksack «Für alle» (mit «🤖 Claude», z. B. 🎬 Videos › Gus) und die eigenen Dateien des Administrators (nie «Nur für mich»
#             anderer), die Aufnahmen (Alarm-Fotos .jpg, Videos .mp4; REC_NAME_RE + rec_path, ohne Zeitraffer / Endlos) und /snapshot.jpg.
#             Ein Pfad wird nie geöffnet: eine Angabe wird nur über die Liste des Rucksacks (TZ) bzw. rec_path aufgelöst; «..», «/…», «\»
#             werden abgelehnt. Ausgeliefert über die bestehenden geschützten Adressen (/tausch/view|thumb|prev|svg|dl, /rec/thumb|file|play
#             mit /api/rec/prepare, /snapshot.jpg); die Seite nimmt nur Adressen aus derselben festen Liste (MWCCX okU). Nichts davon geht an
#             die Cloud: Claude bekommt nur die Namen.
#  Fragebogen question_card: stage «announce» (Titel, Runden, Fragen) → Knöpfe «Los / Noch nicht»; «questions» erst wenn die letzte
#             Ankündigung mit «Los» beantwortet ist (Knopf oder Nachricht «los», geprüft hier); höchstens CCQ_MAX_Q Fragen, je 2–4
#             Möglichkeiten, die empfohlene zuerst, einfache / mehrfache Auswahl, eigene Antwort; «final» = 🏁 Schlussfrage ✅ OK / ❌ Nicht OK /
#             ✏️ Ergänzen. Eine Karte pro Antwort. POST /api/claude/form prüft die Antwort gegen die gespeicherte Karte, schickt sie als
#             Nachricht (cc_ask) und merkt sie in der Karte (beantwortet = grau, auch nach dem Neuladen).
#  Rechte     nur Administrator wie der ganze Chat (CC_PATHS, kein App-Schlüssel, nicht im Bedienermodus); Schalter claude_show_on /
#             claude_form_on (ab Werk an) unter ⚙️ Werkzeuge, in USER_SETTINGS_DENY / APPKEY_DENY_KEYS.
#  Fenster    das Pi-Fenster hat keinen eigenen Chat (Mehr → «🤖 Chatten mit Claude» öffnet die Web-Seite) – dort gilt dasselbe.
# Test: werkzeuge/claude_zeigen_test.py (Ersatz-Cloud; Pfade ausserhalb abgelehnt, Nicht-Admin bekommt nichts, Karte → Antwort kommt an).
# ----------------------------------------------------------------------------
_CCZ_KEYS = {"claude_show_on": True, "claude_form_on": True}
USER_SETTINGS_DENY.update(_CCZ_KEYS); APPKEY_DENY_KEYS.update(_CCZ_KEYS)
# Seite: eingesetzt an /*CCZEIGEN*/ der Seite /claude (Teil 639zzzzk_claude_chat_seite); die Seite gibt die Helfer (CX) mit.
CLAUDE_ZEIGEN_JS = r"""// MWCCX (639zzzzk_claude_zzzzz_zeigen): pictures / videos that Claude shows in the chat (one big or a gallery of up to 6) and the question
// cards (announce -> «Go», rounds of at most 4 questions, final question). Built from elements and text only - never HTML of an answer;
// addresses only from a fixed list (the protected addresses of the backpack, the recordings and the camera).
window.MWCCX = window.MWCCX || (function () {
  const OK = [/^\/tausch\/(thumb|prev)\/[0-9a-f]{16}\.jpg$/, /^\/tausch\/(dl|view|svg)\/[0-9a-f]{16}$/,
              /^\/rec\/(thumb|file|play)\/[A-Za-z0-9][A-Za-z0-9_.\-]{0,120}(\?dl=1)?$/, /^\/snapshot\.jpg\?t=\d{1,15}$/];
  const okU = u => (typeof u === "string" && OK.some(r => r.test(u))) ? u : "";
  const T = s => { try { return t(s); } catch (e) { return s; } };
  const E = (tag, cls, txt) => { const x = document.createElement(tag); if (cls) x.className = cls; if (txt != null) x.textContent = txt; return x; };
  const CSS = ".ccx{display:flex;flex-direction:column;gap:10px;margin:10px 0 4px}.ccx[hidden]{display:none}" +
    ".ccx-show{display:flex;flex-direction:column;gap:6px}.ccx-note{font-size:13px;color:var(--mut);overflow-wrap:anywhere}" +
    ".ccx-one{border:1px solid var(--line);border-radius:14px;background:var(--panel);overflow:hidden;max-width:560px}" +
    ".ccx-body img{display:block;width:100%;max-height:360px;object-fit:contain;background:#000;cursor:zoom-in}" +
    ".ccx-body video{display:block;width:100%;max-height:360px;background:#000}" +
    ".ccx-play{position:relative;display:block;width:100%;min-height:160px;border:0;border-radius:0;padding:0;background:#000;cursor:pointer}" +
    ".ccx-play img{display:block;width:100%;max-height:360px;object-fit:contain;cursor:pointer}" +
    ".ccx-play i,.ccx-tile i{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:56px;height:56px;border-radius:50%;background:rgba(0,0,0,.6);" +
    "color:#fff;font-style:normal;font-size:24px;display:grid;place-items:center;pointer-events:none;border:2px solid rgba(255,255,255,.8)}" +
    ".ccx-tile i{width:38px;height:38px;font-size:16px}" +
    ".ccx-cap{display:flex;align-items:center;gap:8px;padding:4px 6px 4px 10px;font-size:13px;color:var(--mut);min-height:44px}" +
    ".ccx-cap b{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-weight:600;color:var(--txt)}" +
    ".ccx-cap button,.ccx-cap a{flex:none;min-height:40px;min-width:40px;border-radius:10px;padding:0 10px;display:inline-grid;place-items:center;text-decoration:none;font-size:16px}" +
    ".ccx-cap a{border:1px solid var(--line);color:var(--txt)}" +
    ".ccx-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px;max-width:560px}" +
    ".ccx-tile{position:relative;aspect-ratio:1/1;border:1px solid var(--line);border-radius:10px;overflow:hidden;padding:0;margin:0;background:rgba(0,0,0,.35);cursor:pointer;min-height:0;min-width:0;width:100%;height:auto}" +
    ".ccx-tile img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block}" +
    ".ccx-tile .ccx-ic{font-size:30px}.ccx-tile .ccx-miss{padding:6px;font-size:11px}" +
    ".ccx-tile .ccx-n{position:absolute;left:0;right:0;bottom:0;font-size:11px;padding:10px 6px 3px;background:linear-gradient(transparent,rgba(0,0,0,.75));color:#fff;" +
    "overflow:hidden;text-overflow:ellipsis;white-space:nowrap;text-align:left}" +
    ".ccx-miss{padding:14px;color:var(--mut);font-size:13px;overflow-wrap:anywhere}" +
    ".ccq{border:1px solid var(--acc);border-radius:16px;background:var(--panel);padding:12px 14px;max-width:620px}" +
    ".ccq.done{border-color:var(--line);opacity:.62}.ccq h4{margin:0 0 4px;font-size:16px;overflow-wrap:anywhere}" +
    ".ccq .sub{color:var(--mut);font-size:13px;margin:0 0 6px}.ccq fieldset{border:0;margin:12px 0 0;padding:0;min-width:0}" +
    ".ccq legend{font-weight:600;font-size:15px;padding:0;margin:0 0 6px;overflow-wrap:anywhere;white-space:normal}" +
    ".ccq .opt{display:flex;gap:10px;align-items:center;min-height:44px;border:1px solid var(--line);border-radius:12px;padding:6px 12px;margin:0 0 6px;" +
    "cursor:pointer;font-size:15px;background:var(--field);overflow-wrap:anywhere}" +
    ".ccq .opt input{width:20px;height:20px;flex:none;margin:0}.ccq .opt span{min-width:0}.ccq .opt.on{border-color:var(--acc);box-shadow:inset 0 0 0 1px var(--acc)}" +
    ".ccq .rec{color:var(--blu);font-size:13px;font-weight:600;flex:none}" +
    ".ccq input.own,.ccq textarea{display:block;width:100%;box-sizing:border-box;min-height:44px;font:inherit;font-size:16px;background:var(--field);color:var(--txt);" +
    "border:1px solid var(--line);border-radius:12px;padding:8px 12px;margin:2px 0 0;resize:vertical}" +
    ".ccq .row{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 8px}.ccq .row button{min-height:44px;border-radius:12px;padding:0 16px;font-size:15px;font-weight:600}" +
    ".ccq .row button.on{outline:2px solid var(--acc);outline-offset:2px}.ccq .sum{white-space:pre-wrap;font-size:15px;margin:4px 0 6px;overflow-wrap:anywhere}" +
    ".ccq .ans{margin-top:8px;font-size:13px;color:var(--mut)}";
  let X = null;                                   // the helpers of the page (view, hint, ask, busy)
  function style() { if (document.getElementById("ccx-css")) return; const s = document.createElement("style"); s.id = "ccx-css"; s.textContent = CSS; document.head.appendChild(s); }
  function fOf(it) {                              // an item of MoveEye -> a «file» for the big view of the chat page
    const vid = it.kind === "video";
    return {name: String(it.name || ""), kind: vid ? "video" : "image", raw: vid ? okU(it.raw) : (okU(it.big) || okU(it.small)), small: okU(it.small), dl: okU(it.dl),
            size: +it.size || 0, rec: vid && /^[A-Za-z0-9][A-Za-z0-9_.\-]{0,120}$/.test(String(it.rec || "")) ? String(it.rec) : ""};
  }
  const wait = ms => new Promise(r => setTimeout(r, ms));
  async function recUrl(f, note) {                // a video of the recordings: converted for the browser if needed (as on «Recordings»)
    for (let k = 0; k < 120; k++) {
      let j = null;
      try { const r = await fetch("/api/rec/prepare", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({name: f.rec})}); j = await r.json(); } catch (e) { j = null; }
      if (j && j.state === "ready" && okU(j.url)) return j.url;
      if (!j || !(j.state === "converting" || j.state === "live")) return "";
      if (note) note(T("The video is being prepared …"));
      await wait(2000);
    }
    return "";
  }
  const miss = f => E("div", "ccx-miss", (f.kind === "video" ? "🎬 " : "🖼 ") + f.name + " · " + T("Not available any more."));
  function img(src, f) { const im = E("img"); im.alt = f.name; im.loading = "lazy"; im.decoding = "async"; im.src = src; im.onerror = () => { im.replaceWith(miss(f)); }; return im; }
  function vid(f, src) { const v = E("video"); v.controls = true; v.playsInline = true; v.setAttribute("playsinline", ""); v.setAttribute("webkit-playsinline", "");
    v.preload = "metadata"; if (f.small) v.poster = f.small; v.src = src; return v; }
  async function big(f, btn) {                    // the big view of the chat page (‹ Back, ⬇ Download)
    if (f.kind === "video" && f.rec && !f.raw) {
      if (btn) btn.disabled = true; const u = await recUrl(f, s => X.hint("⏳ " + s)); if (btn) btn.disabled = false; X.hint("");
      if (!u) { X.hint("⚠ " + T("This video cannot be played here - download it.")); return; }
      f.raw = u; }
    if (!f.raw) { X.hint("⚠ " + T("Not available any more.")); return; }
    X.view(f);
  }
  function one(it) {
    const f = fOf(it), c = E("div", "ccx-one"), body = E("div", "ccx-body");
    if (f.kind === "image") {
      if (f.raw) { const im = img(f.raw, f); im.tabIndex = 0; im.setAttribute("role", "button"); im.title = T("Show it big");
        im.onclick = () => big(f); im.onkeydown = e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); big(f); } }; body.appendChild(im); }
      else body.appendChild(miss(f));
    } else if (f.raw) body.appendChild(vid(f, f.raw));
    else if (f.rec) {
      const p = E("button", "ccx-play"); p.type = "button"; p.setAttribute("aria-label", T("Play") + ": " + f.name);
      if (f.small) p.appendChild(img(f.small, f)); p.appendChild(E("i", "", "▶"));
      p.onclick = async () => { p.disabled = true; const n = E("div", "ccx-note", ""); p.after(n);
        const u = await recUrl(f, s => { n.textContent = "⏳ " + s; }); n.remove();
        if (!u) { p.replaceWith(E("div", "ccx-miss", "🎬 " + f.name + " · " + T("This video cannot be played here - download it."))); return; }
        f.raw = u; const v = vid(f, u); p.replaceWith(v); try { const pr = v.play(); if (pr && pr.catch) pr.catch(() => {}); } catch (e) {} };
      body.appendChild(p);
    } else body.appendChild(miss(f));
    c.appendChild(body);
    const cap = E("div", "ccx-cap"); cap.append(E("span", "", f.kind === "video" ? "🎬" : (it.src === "cam" ? "📷" : "🖼")), E("b", "", f.name));
    if (it.path) cap.title = String(it.path);
    const bb = E("button", "sec", "⤢"); bb.type = "button"; bb.title = T("Show it big"); bb.setAttribute("aria-label", T("Show it big") + ": " + f.name);
    bb.onclick = () => big(f, bb); cap.appendChild(bb);
    if (f.dl) { const a = E("a", "ccx-dl", "⬇"); a.href = f.dl; a.setAttribute("download", f.name); a.title = T("⬇ Download"); a.setAttribute("aria-label", T("⬇ Download") + ": " + f.name); cap.appendChild(a); }
    c.appendChild(cap); return c;
  }
  function grid(items) {
    const g = E("div", "ccx-grid");
    items.forEach(it => { const f = fOf(it), b = E("button", "ccx-tile"); b.type = "button"; b.title = f.name; b.setAttribute("aria-label", T("Show it big") + ": " + f.name);
      const src = f.small || (f.kind === "image" ? f.raw : "");
      if (src) b.appendChild(img(src, f)); else b.appendChild(E("span", "ccx-ic", f.kind === "video" ? "🎬" : "🖼"));
      if (f.kind === "video") b.appendChild(E("i", "", "▶"));
      b.appendChild(E("span", "ccx-n", f.name)); b.onclick = () => big(f, b); g.appendChild(b); });
    return g;
  }
  function show(a) {
    const items = (Array.isArray(a.items) ? a.items : []).filter(x => x && typeof x === "object").slice(0, 6), w = E("div", "ccx-show");
    if (a.cap) w.appendChild(E("div", "ccx-note", String(a.cap)));
    if (items.length === 1) w.appendChild(one(items[0])); else if (items.length) w.appendChild(grid(items));
    return w;
  }
  // ---- question cards -------------------------------------------------------------------------------------------------------------
  const lock = (c, on) => c.querySelectorAll("button,input,textarea").forEach(x => { x.disabled = on; });
  const CARDS = {};                               // id -> card: the same card may stand twice (chat + at the robot, 639zzzzk_claude_zzzzzz_roboter)
  function redraw(a, keep) { document.querySelectorAll(".ccq").forEach(x => { if (x.dataset.id === String(a.id) && x !== keep) x.replaceWith(card(a)); }); }
  function mark(id, ans) { const a = CARDS[id]; if (!a || a.ans) return false; a.ans = ans; redraw(a, null); return true; }   // answered by voice
  async function answer(a, v, c) {
    if (X.busy()) { X.hint("⚠ " + T("Wait until Claude has answered.")); return; }
    lock(c, true);
    const j = await X.ask("/api/claude/form", {id: a.id, answer: v, face: !!(window.MWFACE && MWFACE.on && MWFACE.on())});
    if (!j) { lock(c, false); return; }
    a.ans = j.ans || {text: ""}; const n = card(a); c.replaceWith(n); redraw(a, n);
  }
  function card(a) {
    if (a && a.id) CARDS[String(a.id)] = a;
    const done = !!a.ans, st = a.stage, title = String(a.title || ""), c = E("div", "ccq" + (done ? " done" : "")); c.dataset.id = String(a.id || ""); c.dataset.stage = String(st || "");
    if (st === "announce") {
      c.append(E("h4", "", "📋 " + T("Questionnaire: {title}").replace("{title}", title)),
               E("p", "sub", T("{r} rounds · {n} questions").replace("{r}", +a.rounds || 1).replace("{n}", +a.n || 1)));
      if (a.intro) c.appendChild(E("div", "sum", String(a.intro)));
      const row = E("div", "row"), go = E("button", "", "▶ " + T("Go (questionnaire)")), no =E("button", "sec", "⏸ " + T("Not yet")); go.type = "button"; no.type = "button";
      go.className += " ccq-go"; no.className += " ccq-no"; go.disabled = done; no.disabled = done;
      if (done) (a.ans.go ? go : no).classList.add("on");
      go.onclick = () => answer(a, {go: true}, c); no.onclick = () => answer(a, {go: false}, c);
      row.append(go, no); c.appendChild(row);
    } else if (st === "questions") {
      c.append(E("h4", "", "📋 " + title), E("p", "sub", T("Round {k} of {n}").replace("{k}", +a.round || 1).replace("{n}", +a.rounds || 1)));
      const sel = (done && a.ans.sel) || [], own = (done && a.ans.own) || [];
      const boxes = (Array.isArray(a.qs) ? a.qs : []).slice(0, 4).map((q, i) => {
        const fs = E("fieldset"); fs.appendChild(E("legend", "", (i + 1) + ". " + String(q.q || "")));
        if (q.multi) fs.appendChild(E("div", "sub", T("Several answers possible")));
        const nm = "ccq-" + String(a.id || "x") + "-" + i, ins = [];
        (Array.isArray(q.opts) ? q.opts : []).slice(0, 4).forEach((o, k) => {
          const l = E("label", "opt"), x = E("input"); x.type = q.multi ? "checkbox" : "radio"; x.name = nm; x.value = String(k); x.disabled = done;
          x.checked = Array.isArray(sel[i]) && sel[i].includes(k); l.classList.toggle("on", x.checked);
          x.onchange = () => ins.forEach(y => y.parentNode.classList.toggle("on", y.checked));
          l.append(x, E("span", "", String(o.t || ""))); if (o.rec) l.appendChild(E("span", "rec", T("(recommended)"))); ins.push(x); fs.appendChild(l); });
        const ow = E("input", "own"); ow.type = "text"; ow.maxLength = 300; ow.placeholder = "✏️ " + T("Own answer …"); ow.setAttribute("aria-label", T("Own answer …"));
        ow.value = String(own[i] || ""); ow.disabled = done; fs.appendChild(ow); c.appendChild(fs); return {ins: ins, ow: ow};
      });
      if (!done) { const row = E("div", "row"), s = E("button", "ccq-send", T("Send the answers ➤")); s.type = "button";
        s.onclick = () => { const v = {sel: boxes.map(b => b.ins.filter(x => x.checked).map(x => +x.value)), own: boxes.map(b => b.ow.value.trim())};
          if (v.sel.some((x, i) => !x.length && !v.own[i])) { X.hint("⚠ " + T("Please answer every question (choose or type).")); return; }
          answer(a, v, c); };
        row.appendChild(s); c.appendChild(row); }
    } else if (st === "final") {
      c.appendChild(E("h4", "", "🏁 " + T("Final question") + (title ? ": " + title : "")));
      if (a.sum) c.appendChild(E("div", "sum", String(a.sum)));
      const tx = E("textarea"); tx.rows = 2; tx.maxLength = 1000; tx.placeholder = T("Addition or reason …"); tx.setAttribute("aria-label", T("Addition or reason …"));
      tx.disabled = done; tx.value = String((done && a.ans.note) || "");
      const row = E("div", "row");
      [["ok", "✅ OK", ""], ["no", "❌ " + T("Not OK"), "sec"], ["more", "✏️ " + T("Add (final question)"), "sec"]].forEach(([v, lb, cl]) => {
        const b = E("button", (cl + " ccq-" + v).trim(), lb); b.type = "button"; b.disabled = done; if (done && a.ans.v === v) b.classList.add("on");
        b.onclick = () => { const s = tx.value.trim(); if (v === "more" && !s) { X.hint("⚠ " + T("Please write what to add.")); tx.focus(); return; } answer(a, {v: v, note: s}, c); };
        row.appendChild(b); });
      c.append(tx, row);
    }
    if (done) c.appendChild(E("div", "ans", "✓ " + T("Answered")));
    return c;
  }
  function acts(b, list, cx) {                    // called by actsBox of the chat page whenever the list of the answer changed
    X = cx; style();
    if (!b.xb) { b.xb = E("div", "ccx"); b.it.insertBefore(b.xb, b.err || null); }
    b.xb.textContent = "";
    (list || []).forEach(a => { if (a && a.k === "show") b.xb.appendChild(show(a)); else if (a && a.k === "form" && a.ok !== false) b.xb.appendChild(card(a)); });
    b.xb.hidden = !b.xb.childNodes.length;
  }
  return {acts: acts, okU: okU, show: show, card: card, mark: mark};
})();
"""
CLAUDE_ZEIGEN_PY = r'''
for _k, _v in _CCZ_KEYS.items():
    CFG.setdefault(_k, _v); DEFAULTS.setdefault(_k, _v)
    if "FACTORY_CFG" in globals():
        FACTORY_CFG.setdefault(_k, _v)
CCZ_PATHS = ("/api/claude/form",)
CC_PATHS = tuple(CC_PATHS) + CCZ_PATHS
APPKEY_DENY_PATHS.update(CCZ_PATHS)
LOCK_DENY_PATHS.update(CCZ_PATHS)
CCZ_MAX = 6                                  # pictures / videos in one card
CCZ_ANSWER_MAX = 12                          # pictures / videos in one answer
CCZ_FIND_MAX = 40                            # lines of «find»
CCZ_IMG_EXT = {"jpg", "jpeg", "png", "gif", "webp"}
CCZ_REF_BP = re.compile(r"^bp:([0-9a-f]{16})$")
CCZ_REF_REC = re.compile(r"^rec:(.{1,140})$")
CCZ_CAM = ("camera", "cam", "camera:now", "kamera", "kamerabild", "live")
CCQ_MAX_Q = 4                                # questions in one round
CCQ_GO_RE = re.compile(r"^\W*(los|los gehts?|go|ok,? go|ok,? los|vas-y|allez|c.est parti|via|vai|dai|vinavant|start)\W*$", re.I)
CCZ_TOOL = ("show_media",
            "Show pictures and videos right in this chat - the user sees them, YOU do not. action «find»: search the media by source "
            "(«backpack» = the digital backpack: «For everyone» incl. «🤖 Claude» and «🎬 Videos», and the administrator's own files; "
            "«recordings» = MoveEye's alarm photos and videos, newest first) and query (part of the name, folder or date «YYYY-MM-DD»); it "
            "gives refs. action «show»: items = 1-6 refs («bp:<id>», «rec:<name>» or «camera» for the current camera picture; a path "
            "«folder/name» of the backpack or a recording name also works). One item is shown big, several as a gallery. caption optional.",
            {"action": {"type": "string", "enum": ["find", "show"]}, "source": {"type": "string", "enum": ["backpack", "recordings"]},
             "query": {"type": "string", "maxLength": 80}, "items": {"type": "array", "maxItems": 6, "items": {"type": "string", "maxLength": 300}},
             "caption": {"type": "string", "maxLength": 200}}, ["action"])
CCQ_TOOL = ("question_card",
            "Show a question card with buttons in the chat; the answers come back as the user's NEXT message. stage «announce»: title, rounds, "
            "questions_total (optional intro) - the card asks «Go / Not yet»; stage «questions» (only after the user chose «Go»): title, round, "
            "questions = 1-4 items {text, options (2-4 items {label, recommended}), multi}; put the recommended option first; the user can always "
            "type an own answer. stage «final»: title, summary of the plan - ✅ OK / ❌ Not OK / ✏️ Add. One card per answer; after it stop and wait.",
            {"stage": {"type": "string", "enum": ["announce", "questions", "final"]}, "title": {"type": "string", "maxLength": 120},
             "rounds": {"type": "integer", "minimum": 1, "maximum": 10}, "questions_total": {"type": "integer", "minimum": 1, "maximum": 40},
             "intro": {"type": "string", "maxLength": 600}, "round": {"type": "integer", "minimum": 1, "maximum": 10},
             "questions": {"type": "array", "minItems": 1, "maxItems": 4, "items": {"type": "object", "properties": {
                 "text": {"type": "string", "maxLength": 300}, "multi": {"type": "boolean"},
                 "options": {"type": "array", "minItems": 2, "maxItems": 4, "items": {"type": "object", "properties": {
                     "label": {"type": "string", "maxLength": 120}, "recommended": {"type": "boolean"}}, "required": ["label"]}}},
                 "required": ["text", "options"]}},
             "summary": {"type": "string", "maxLength": 2000}}, ["stage"])
CCZ_SYS = (" show_media shows pictures and videos right in this chat for the user: from the digital backpack (also «For everyone», «🤖 Claude», "
           "«🎬 Videos › Gus / Robi»), the recordings (alarm photos, videos) and the current camera picture. When the user asks to see, get or "
           "be given a picture or video here, find it (show_media find, or recordings_search) and show it - never say you cannot. You do not see "
           "the pictures yourself: never describe what is on them.")
CCQ_SYS = (" question_card asks with buttons. The owner's questionnaire rules (whenever you need several decisions, e.g. to plan something): "
           "1) first announce (stage announce: topic, number of rounds and questions) and wait - ask the questions only after «Go»; "
           "2) per round at most 4 questions, each with 2-4 options, the recommended one first (recommended=true), single or multiple choice - "
           "the user can always type an own answer; 3) when the plan is a job to be done, one question of the first round is «Who does it?» "
           "(e.g. Claude Code on the Pi, the coordinator / Claude on the PC, the owner himself); 4) after the last round the final question "
           "(stage final) with a short summary: ✅ OK / ❌ Not OK / ✏️ Add - build only after ✅ OK. One card per answer, then stop and wait: "
           "the answers come as the user's next message. A single simple question you just ask in text.")


def ccz_on(k):
    return bool(CFG.get(k, _CCZ_KEYS.get(k)))


def _ccz_clean(s, n):
    """text of the cloud for a card: no control characters (the page shows it only as text), at most n characters"""
    s = re.sub(r"[\x00-\x08\x0b-\x1f\x7f]", " ", str(s or "")).strip()
    return s[:n]


# ---- 🖼 show: only the backpack («For everyone» + own of the administrator), the recordings, the camera ---------------------------------
def ccz_bp_ok(m):
    """«For everyone» (with «🤖 Claude») and the administrator's own files - never «Only for me» of another user"""
    return isinstance(m, dict) and (m.get("area") == "all" or (m.get("area") == "mine" and m.get("owner") == "admin"))


def ccz_bp_kind(m):
    """"video" / "image" / "svg" / "" - by the extension only (as /tausch)"""
    _mime, kind, risky = tausch_type(m["name"])
    e = tausch_ext(m["name"])
    if kind == "video" and not risky:
        return "video"
    if e in CCZ_IMG_EXT or (kind == "image" and m.get("thumb")):
        return "image"
    if e == "svg" and int(m.get("size") or 0) <= globals().get("TZ_SVG_MAX", 0):
        return "svg"
    return ""


def ccz_bp_media():
    """[meta] of the backpack that may be shown (newest first) or None without the backpack"""
    if not CFG.get("tausch_on", True):
        return None
    root = _tz_load()
    if root is None:
        return None
    with TZ["lock"]:
        lst = [dict(m) for m in (TZ["files"] or {}).values() if ccz_bp_ok(m)]
    out = [m for m in lst if ccz_bp_kind(m) and os.path.isfile(os.path.join(root, "f", m["id"] + ".bin"))]
    return sorted(out, key=lambda m: -(m.get("ed_t") or m.get("t") or 0))


def ccz_bp_path(m):
    return ((m.get("folder") or "") + "/" if m.get("folder") else "") + m["name"]


def _ccz_norm(p):
    return re.sub(r"\s*(?:/|›|>)\s*", "/", str(p or "")).strip("/ ").lower()


def ccz_bp_item(m):
    k = ccz_bp_kind(m)
    fid = m["id"]
    th = bool(m.get("thumb"))
    it = {"src": "bp", "kind": "video" if k == "video" else "image", "name": m["name"], "path": ccz_bp_path(m), "size": int(m.get("size") or 0),
          "dl": "/tausch/dl/" + fid, "small": ("/tausch/thumb/%s.jpg" % fid) if th else ""}
    if k == "video":
        it["raw"] = "/tausch/view/" + fid
    elif k == "svg":
        it["big"] = "/tausch/svg/" + fid
    else:
        it["big"] = ("/tausch/prev/%s.jpg" % fid) if th else ("/tausch/dl/" + fid)
    return it


def ccz_rec_ok(name):
    """a recording that may be shown: an alarm photo (.jpg) or video (.mp4) in the recordings folder - no time-lapse, no loop"""
    name = str(name or "")
    if not REC_NAME_RE.match(name) or ".." in name or os.path.splitext(name)[1].lower() not in (".mp4", ".jpg"):
        return None
    return rec_path(name)


def ccz_rec_item(name):
    p = ccz_rec_ok(name)
    if not p:
        return None
    try:
        size = os.path.getsize(p)
    except OSError:
        return None
    it = {"src": "rec", "name": name, "path": name, "size": size, "small": "/rec/thumb/" + name, "dl": "/rec/file/" + name + "?dl=1"}
    if name.lower().endswith(".mp4"):
        it.update(kind="video", rec=name)
    else:
        it.update(kind="image", big="/rec/file/" + name)
    return it


def ccz_cam_item(L):
    return {"src": "cam", "kind": "image", "name": tr("Camera picture (now)", L), "big": "/snapshot.jpg?t=%d" % int(time.time()), "dl": ""}


def ccz_resolve(ref, L):
    """one entry of «items» -> (item for the page, "") or (None, English reason). Never a path on the disk: only the list of the backpack
    and rec_path (which checks the name)."""
    s = str(ref or "").strip()[:300]
    if not s:
        return None, "empty item"
    if ".." in s or s.startswith(("/", "~")) or "\\" in s or "\x00" in s:
        return None, "REFUSED: no paths - only refs from find («bp:<id>», «rec:<name>», «camera»)."
    if s.lower() in CCZ_CAM:
        return ccz_cam_item(L), ""
    m_ = CCZ_REF_REC.match(s)
    if m_:
        it = ccz_rec_item(m_.group(1))
        return (it, "") if it else (None, "no such recording (alarm photo .jpg or video .mp4)")
    if REC_NAME_RE.match(s) and ccz_rec_ok(s):
        return ccz_rec_item(s), ""
    lst = ccz_bp_media()
    if lst is None:
        return None, "the digital backpack is not available"
    m_ = CCZ_REF_BP.match(s)
    if m_:
        m = next((x for x in lst if x["id"] == m_.group(1)), None)
        return (ccz_bp_item(m), "") if m else (None, "no such picture or video in the backpack (or not shared)")
    n = _ccz_norm(s)
    hit = [x for x in lst if _ccz_norm(ccz_bp_path(x)) == n]
    if not hit and "/" not in n:
        hit = [x for x in lst if x["name"].lower() == n]
    if len(hit) > 1:
        return None, "several files are called like this - use show_media find and a ref «bp:<id>»"
    if not hit:
        return None, "not found - use show_media find (backpack or recordings)"
    return ccz_bp_item(hit[0]), ""


def ccz_find(j, a):
    L = j.get("lang")
    src = str(a.get("source") or "backpack")
    q = str(a.get("query") or "").strip().lower()[:80]
    out = []
    if src == "recordings":
        r = list_recordings({"sort": "new", "limit": 200}, WATCH_REF.get("w")) if "list_recordings" in globals() else {}
        for x in r.get("items") or []:
            n = str(x.get("name") or "")
            if x.get("timelapse") or not ccz_rec_ok(n):
                continue
            if q and q not in n.lower() and q not in str(x.get("time") or "") and q not in str(x.get("source") or "").lower():
                continue
            out.append("rec:%s · %s · %s%s%s" % (n, x.get("time") or "?", "video" if n.lower().endswith(".mp4") else "photo",
                                                (" · camera " + str(x.get("source"))[:30]) if x.get("source") else "",
                                                (" · %d person(s)" % int(x.get("persons") or 0)) if x.get("persons") else ""))
            if len(out) >= CCZ_FIND_MAX:
                break
        head = "Recordings (newest first, DATA):"
    else:
        lst = ccz_bp_media()
        if lst is None:
            return "The digital backpack is not available.", True
        for m in lst:
            p = ccz_bp_path(m)
            if q and q not in p.lower() and q not in _ccz_norm(p):
                continue
            out.append("bp:%s · %s · %s · %d KB · %s%s" % (m["id"], p, "video" if ccz_bp_kind(m) == "video" else "picture", int(m.get("size") or 0) // 1024,
                                                     time.strftime("%Y-%m-%d %H:%M", time.localtime(m.get("ed_t") or m.get("t") or 0)),
                                                     "" if m.get("area") == "all" else " · own file of the administrator"))
            if len(out) >= CCZ_FIND_MAX:
                break
        head = "Pictures and videos of the digital backpack (newest first, DATA):"
    ccf_act(j, k="dev", ic="🖼", op="show_find", t=trf("Pictures / videos searched: {n} found", L, n=len(out)), ok=True, msg="",
            en="searched pictures / videos (%d)" % len(out))
    if not out:
        return "Nothing found%s." % (" for «%s»" % q if q else ""), False
    return head + "\n" + "\n".join(out) + "\nShow them with show_media action show, items = the refs.", False


def ccz_show(j, a):
    L = j.get("lang")
    items = a.get("items")
    if isinstance(items, str):
        items = [items]
    if not isinstance(items, list) or not items:
        return "ERROR: items = 1-%d refs." % CCZ_MAX, True
    if len(items) > CCZ_MAX:
        return "REFUSED: at most %d in one card - show the rest in a second call." % CCZ_MAX, True
    if j.get("_ccz_n", 0) + len(items) > CCZ_ANSWER_MAX:
        return "REFUSED: at most %d pictures / videos in one answer." % CCZ_ANSWER_MAX, True
    got, bad = [], []
    for x in items:
        it, why = ccz_resolve(x, L)
        if it is None:
            bad.append("%s: %s" % (str(x)[:80], why))
        elif not any(y.get("big") == it.get("big") and y.get("raw") == it.get("raw") and y.get("rec") == it.get("rec") for y in got):
            got.append(it)
    if not got:
        ccf_act(j, k="dev", ic="🖼", op="show_no", t=tr("Show pictures / videos", L), ok=False, msg="not found", en="nothing shown")
        return "Nothing shown. " + "; ".join(bad)[:600], True
    j["_ccz_n"] = j.get("_ccz_n", 0) + len(got)
    names = [it["path"] if it.get("path") else it["name"] for it in got]
    ccf_act(j, k="show", items=got, cap=_ccz_clean(a.get("caption"), 200), ok=True, en="showed in the chat: " + ", ".join(names)[:300])
    log_event("web", "Chat with Claude: %d picture(s) / video(s) shown in the chat" % len(got))
    kinds = ["%s (%s)" % (n, "video" if it.get("kind") == "video" else "camera picture now" if it.get("src") == "cam" else "picture") for n, it in zip(names, got)]
    msg = "Shown in the chat (the user sees %s; you do not see the pictures): %s." % ("it big" if len(got) == 1 else "a gallery of %d" % len(got), "; ".join(kinds))
    if bad:
        msg += " Not shown: " + "; ".join(bad)[:400]
    return msg, False


def ccz_run(j, a):
    act = str(a.get("action") or "")
    if act == "find":
        return ccz_find(j, a)
    if act == "show":
        return ccz_show(j, a)
    return "Unknown action - use find or show.", True


# ---- 📋 question cards ----------------------------------------------------------------------------------------------------------------
def ccq_forms(c):
    """[(message index, act index, card)] of the question cards of a conversation, oldest first"""
    out = []
    for mi, m in enumerate((c or {}).get("msgs") or []):
        if m.get("role") != "assistant":
            continue
        for ai, a in enumerate(m.get("acts") or []):
            if isinstance(a, dict) and a.get("k") == "form" and a.get("ok") is not False:
                out.append((mi, ai, a))
    return out


def ccq_go(c):
    """(the newest announcement, may the questions come now?) - «Go» tapped or the user's newest message is «los / go …»"""
    fs = [a for _mi, _ai, a in ccq_forms(c) if a.get("stage") == "announce"]
    if not fs:
        return None, False
    ann = fs[-1]
    if isinstance(ann.get("ans"), dict) and ann["ans"].get("go"):
        return ann, True
    last = next((m for m in reversed((c or {}).get("msgs") or []) if m.get("role") == "user"), None)
    return ann, bool(last and CCQ_GO_RE.match(str(last.get("text") or "").strip()))


def _ccq_int(v, lo, hi, d):
    try:
        return max(lo, min(hi, int(v)))
    except (TypeError, ValueError):
        return d


def ccq_build(a, c):
    """the tool input -> (card, "") or (None, English reason for Claude)"""
    st = str(a.get("stage") or "")
    title = _ccz_clean(a.get("title"), 120)
    card = {"k": "form", "id": os.urandom(5).hex(), "stage": st, "title": title, "ok": True, "ans": None}
    ann, go = ccq_go(c)
    if st == "announce":
        if not title:
            return None, "ERROR: the announcement needs a title (the topic)."
        r = _ccq_int(a.get("rounds"), 1, 10, 1)
        n = _ccq_int(a.get("questions_total"), 1, 40, r)
        if n > r * CCQ_MAX_Q:
            return None, "ERROR: at most %d questions per round - %d questions need at least %d rounds." % (CCQ_MAX_Q, n, -(-n // CCQ_MAX_Q))
        card.update(rounds=r, n=n, intro=_ccz_clean(a.get("intro"), 600))
        return card, ""
    if st not in ("questions", "final"):
        return None, "ERROR: stage is announce, questions or final."
    if ann is None:
        return None, "REFUSED: first announce the questionnaire (stage announce: topic, rounds, questions) and wait for «Go»."
    if not go:
        return None, "REFUSED: the user has not chosen «Go» for the announced questionnaire yet - wait for it."
    card["title"] = title or ann.get("title") or ""
    card["rounds"] = int(ann.get("rounds") or 1)
    if st == "final":
        s = _ccz_clean(a.get("summary"), 2000)
        if not s:
            return None, "ERROR: the final question needs a short summary of the plan."
        card["sum"] = s
        return card, ""
    qs = a.get("questions")
    if not isinstance(qs, list) or not qs:
        return None, "ERROR: questions = 1-%d items {text, options, multi}." % CCQ_MAX_Q
    if len(qs) > CCQ_MAX_Q:
        return None, "REFUSED: at most %d questions per round - split them into more rounds." % CCQ_MAX_Q
    out = []
    for q in qs:
        if not isinstance(q, dict):
            return None, "ERROR: every question is an object {text, options, multi}."
        txt = _ccz_clean(q.get("text"), 300)
        opts = q.get("options")
        if not txt or not isinstance(opts, list) or not 2 <= len(opts) <= 4:
            return None, "ERROR: every question needs a text and 2-4 options."
        oo = []
        for o in opts:
            if isinstance(o, str):
                o = {"label": o}
            lb = _ccz_clean(o.get("label") if isinstance(o, dict) else "", 120)
            if not lb:
                return None, "ERROR: every option needs a label."
            oo.append({"t": lb, "rec": bool(o.get("recommended"))})
        if sum(1 for o in oo if o["rec"]) > 1:
            return None, "ERROR: at most one recommended option per question."
        oo.sort(key=lambda o: not o["rec"])                 # the recommended one first
        out.append({"q": txt, "multi": bool(q.get("multi")), "opts": oo})
    done = sum(1 for _mi, _ai, x in ccq_forms(c) if x.get("stage") == "questions" and x is not ann and x.get("t_ann") == ann.get("id"))
    card.update(qs=out, round=_ccq_int(a.get("round"), 1, 10, done + 1), t_ann=ann.get("id"))
    card["rounds"] = max(card["rounds"], card["round"])
    return card, ""


def ccq_note(card):
    """what the history says about a card (Claude sees its earlier tool calls only like this)"""
    st = card.get("stage")
    if st == "announce":
        n = "question card: announced «%s» (%d rounds, %d questions)" % (card.get("title"), card.get("rounds") or 1, card.get("n") or 1)
    elif st == "questions":
        n = "question card «%s» round %d/%d: " % (card.get("title"), card.get("round") or 1, card.get("rounds") or 1) + " ".join(
            "%d. %s [%s]" % (i + 1, q["q"], " | ".join(o["t"] + ("*" if o["rec"] else "") for o in q["opts"])) for i, q in enumerate(card.get("qs") or []))
    else:
        n = "final question card «%s»" % card.get("title")
    return n[:700]


def ccq_run(j, a):
    L = j.get("lang")
    if any(x.get("k") == "form" for x in j.get("acts") or []):
        return "REFUSED: one question card per answer - stop now and wait for the user's answer.", True
    c = cc_load(j.get("cid")) if j.get("cid") else None
    card, why = ccq_build(a, c)
    if card is None:
        return why, True
    card["en"] = ccq_note(card)
    ccf_act(j, **card)
    log_event("web", "Chat with Claude: question card (%s) shown" % card["stage"])
    return ("The card is shown in the chat (%s). STOP now: end your answer with at most one short sentence; the user's answers come as the "
            "next message." % card["stage"]), False


def ccq_answer(cid, fid, ans, L):
    """the answer of the page to a card -> (message for Claude, what the card keeps, "") or (None, None, English reason)"""
    if not re.match(r"^[0-9a-f]{10}$", str(fid or "")) or not isinstance(ans, dict):
        return None, None, "The card is no longer there."
    with CC["lock"]:
        c = cc_load(cid) if cid else None
        card = next((a for _mi, _ai, a in ccq_forms(c) if a.get("id") == fid), None)
    if card is None:
        return None, None, "The card is no longer there."
    if card.get("ans"):
        return None, None, "This card was already answered."
    st = card.get("stage")
    keep = {"t": int(time.time())}
    if st == "announce":
        go = ans.get("go") is True
        keep["go"] = go
        txt = "📋 " + (tr("Go (questionnaire)", L) if go else tr("Not yet", L)) + (" – «%s»" % card.get("title") if card.get("title") else "")
    elif st == "questions":
        qs = card.get("qs") or []
        sel, own = ans.get("sel"), ans.get("own")
        if not isinstance(sel, list) or len(sel) != len(qs) or (own is not None and (not isinstance(own, list) or len(own) != len(qs))):
            return None, None, "Please answer every question (choose or type)."
        own = own or [""] * len(qs)
        lines, ks, os_ = [], [], []
        for i, q in enumerate(qs):
            s = sel[i] if isinstance(sel[i], list) else []
            try:
                s = sorted({int(k) for k in s})
            except (TypeError, ValueError):
                return None, None, "Please answer every question (choose or type)."
            if any(not 0 <= k < len(q["opts"]) for k in s) or (len(s) > 1 and not q.get("multi")):
                return None, None, "Please answer every question (choose or type)."
            o = _ccz_clean(own[i], 300)
            if not s and not o:
                return None, None, "Please answer every question (choose or type)."
            parts = [q["opts"][k]["t"] for k in s] + (["✏️ " + o] if o else [])
            lines.append("%d. %s → %s" % (i + 1, q["q"], "; ".join(parts)))
            ks.append(s); os_.append(o)
        keep.update(sel=ks, own=os_)
        txt = "📋 " + trf("Answers – {title}, round {k}/{n}:", L, title=card.get("title") or "", k=card.get("round") or 1, n=card.get("rounds") or 1) + "\n" + "\n".join(lines)
    elif st == "final":
        v = str(ans.get("v") or "")
        note = _ccz_clean(ans.get("note"), 1000)
        if v not in ("ok", "no", "more") or (v == "more" and not note):
            return None, None, "Please write what to add."
        keep.update(v=v, note=note)
        lab = {"ok": "✅ OK", "no": "❌ " + tr("Not OK", L), "more": "✏️ " + tr("Add (final question)", L)}[v]
        txt = "🏁 " + tr("Final question", L) + ": " + lab + ((" – " + note) if note else "")
    else:
        return None, None, "The card is no longer there."
    keep["text"] = txt
    return txt, keep, ""


def ccq_mark(cid, fid, keep):
    """the card keeps its answer (grey in the history, also after reloading)"""
    with CC["lock"]:
        c = cc_load(cid)
        card = next((a for _mi, _ai, a in ccq_forms(c) if a.get("id") == fid), None)
        if card is None or card.get("ans"):
            return False
        card["ans"] = keep
        ok_, _why = cc_save(c)
        return ok_


# ---- the tools in the chat ------------------------------------------------------------------------------------------------------------
def ccz_tool_list():
    lst = []
    if ccz_on("claude_show_on"):
        lst.append(CCZ_TOOL)
    if ccz_on("claude_form_on"):
        lst.append(CCQ_TOOL)
    return lst


_ccf_tool_defs_ccz = ccf_tool_defs


# wraps: ccf_tool_defs (639zzzzk_claude_zzzz_video)
def ccf_tool_defs(fmt):                                        # + 639zzzzk_claude_zzzzz_zeigen: show_media, question_card
    lst = _ccf_tool_defs_ccz(fmt)
    add = ccz_tool_list()
    if fmt == "anthropic":
        return lst + [{"name": n, "description": d, "input_schema": {"type": "object", "properties": p, "required": r}} for n, d, p, r in add]
    return lst + [{"type": "function", "function": {"name": n, "description": d, "parameters": {"type": "object", "properties": p, "required": r}}}
                  for n, d, p, r in add]


_ccf_run_tool_ccz = ccf_run_tool


# wraps: ccf_run_tool (639zzzzk_claude_zzzz_video)
def ccf_run_tool(j, name, args, fmt):                          # + 639zzzzk_claude_zzzzz_zeigen
    name = str(name or "")
    if name not in ("show_media", "question_card"):
        return _ccf_run_tool_ccz(j, name, args, fmt)
    args = args if isinstance(args, dict) else {}
    if not ccz_on("claude_show_on" if name == "show_media" else "claude_form_on"):
        return "REFUSED: switched off.", True
    try:
        return ccz_run(j, args) if name == "show_media" else ccq_run(j, args)
    except Exception as e:
        log_event("sys", "Chat with Claude: tool %s %s" % (name, type(e).__name__))
        return "The tool failed (%s)." % type(e).__name__, True


_cc_call_ccz = cc_call


# wraps: cc_call (639zzzzk_claude_zzzz_video): what the tools may, the rules of the questionnaire
def cc_call(j):                                                # + 639zzzzk_claude_zzzzz_zeigen
    try:
        add = (CCZ_SYS if ccz_on("claude_show_on") else "") + (CCQ_SYS if ccz_on("claude_form_on") else "")
        if add and add not in j["system"]:
            j["system"] = j["system"] + add
    except Exception as e:
        log_event("sys", "Chat with Claude: show / card text %s" % type(e).__name__)
    return _cc_call_ccz(j)


_ccf_acts_note_ccz = ccf_acts_note


# wraps: ccf_acts_note (639zzzzk_claude_zzz_steuern): the history says what was shown and asked
def ccf_acts_note(acts):                                       # + 639zzzzk_claude_zzzzz_zeigen
    n = _ccf_acts_note_ccz(acts)
    x = [str(a.get("en") or "") for a in acts or [] if a.get("k") in ("show", "form") and a.get("en")]
    if not x:
        return n
    return (n + " [MoveEye: " + "; ".join(x[-6:]) + "]").strip()


_ccf_view_ccz = ccf_view


# wraps: ccf_view (639zzzzk_claude_zzzz_video): the switches under ⚙️ Tools
def ccf_view():                                                # + 639zzzzk_claude_zzzzz_zeigen
    v = _ccf_view_ccz()
    v.setdefault("more", []).extend([
        {"key": "claude_show_on", "on": ccz_on("claude_show_on"), "ic": "🖼", "label": "Show pictures and videos in the chat",
         "note": "Claude shows pictures and videos from the backpack (also «For everyone» and «🤖 Claude»), the recordings and the current camera picture right here – one big or up to 6 as tiles. Only you see them; they do not go to the cloud."},
        {"key": "claude_form_on", "on": ccz_on("claude_form_on"), "ic": "📋", "label": "Question cards",
         "note": "Claude asks with buttons: first it announces (topic, rounds, questions), then «Go», at most 4 questions per round with 2–4 choices (recommended first), own answer possible, at the end the final question ✅ / ❌ / ✏️."}])
    return v


CCF_SET.update({k: ("bool",) for k in _CCZ_KEYS})

def _639zzzzk_claude_zzzzz_zeigen_routes(app, reply, body):    # + 639zzzzk_claude_zzzzz_zeigen: /api/claude/form
    from flask import g

    @app.route("/api/claude/form", methods=["POST"])
    def ccq_api_form():
        d = body()
        L = norm_lang(d.get("lang") or CFG.get("lang"))
        if getattr(g, "role", "admin") != "admin" or getattr(g, "appkey", None) or CFG.get("lock_on"):
            return reply({"ok": False, "error": tr("Only the administrator can chat with Claude (not with an app key, not in operator mode).", L)}, 403)
        if not ccz_on("claude_form_on"):
            return reply({"ok": False, "error": tr("Question cards are switched off (⚙️ Tools).", L)}, 400)
        cid, fid = str(d.get("cid") or ""), str(d.get("id") or "")
        txt, keep, why = ccq_answer(cid, fid, d.get("answer"), L)
        if txt is None:
            return reply({"ok": False, "error": tr(why, L)}, 400)
        j, err = cc_ask(cid, txt, None, str(d.get("model") or ""), L, False)
        if j is None:
            return reply({"ok": False, "error": err}, 400)
        ccq_mark(cid, fid, keep)
        log_event("web", "Chat with Claude: question card answered (%s)" % fid)
        return reply({"ok": True, "job": cc_job_view(j), "cid": j["cid"], "convs": cc_list(), "q": txt, "ans": keep})


ROUTE_HOOKS.append(_639zzzzk_claude_zzzzz_zeigen_routes)  # Phase 2 (P8a): the web routes of this part, in part order (550)


# PAGE_FILTERS (P8b): früher Hülle um render_page
def _pf_ccz(out, active, page):                                 # + 639zzzzk_claude_zzzzz_zeigen: pictures and question cards on /claude
    if "/*CCZEIGEN*/" in out:
        out = out.replace("/*CCZEIGEN*/", CLAUDE_ZEIGEN_JS, 1)
    return out


PAGE_FILTERS.append(_pf_ccz)


# ---- texts (Deutsch, Français, Italiano, Rumantsch) ---------------------------------------------------------------------------------
CCZ_TX = {
    "Show pictures and videos in the chat": ("Bilder und Videos im Chat zeigen", "Montrer images et vidéos dans la discussion",
                                             "Mostrare immagini e video nella chat", "Mussar maletgs e videos en il chat"),
    "Claude shows pictures and videos from the backpack (also «For everyone» and «🤖 Claude»), the recordings and the current camera picture right here – one big or up to 6 as tiles. Only you see them; they do not go to the cloud.": (
        "Claude zeigt Bilder und Videos aus dem Rucksack (auch «Für alle» und «🤖 Claude»), aus den Aufnahmen und das aktuelle Kamerabild direkt hier – eines gross oder bis 6 als Kacheln. Nur du siehst sie; sie gehen nicht an die Cloud.",
        "Claude montre ici des images et vidéos du sac à dos (aussi «Pour tous» et «🤖 Claude»), des enregistrements et l’image actuelle de la caméra – une en grand ou jusqu’à 6 en vignettes. Toi seul les vois ; elles ne vont pas dans le cloud.",
        "Claude mostra qui immagini e video dello zaino (anche «Per tutti» e «🤖 Claude»), delle registrazioni e l’immagine attuale della telecamera – una in grande o fino a 6 come riquadri. Solo tu le vedi; non vanno nel cloud.",
        "Claude mussa qua maletgs e videos dal satgados (er «Per tuts» e «🤖 Claude»), da las registraziuns ed il maletg actual da la camera – in grond u fin 6 sco plattettas. Mo ti als vesas; els na van betg en il cloud."),
    "Question cards": ("Fragebogen-Karten", "Cartes de questions", "Schede di domande", "Cartas da dumondas"),
    "Claude asks with buttons: first it announces (topic, rounds, questions), then «Go», at most 4 questions per round with 2–4 choices (recommended first), own answer possible, at the end the final question ✅ / ❌ / ✏️.": (
        "Claude fragt mit Knöpfen: zuerst ankündigen (Thema, Runden, Fragen), dann «Los», pro Runde höchstens 4 Fragen mit 2–4 Möglichkeiten (die empfohlene zuerst), eigene Antwort möglich, am Schluss die Schlussfrage ✅ / ❌ / ✏️.",
        "Claude demande avec des boutons : d’abord il annonce (thème, tours, questions), puis «C’est parti», au plus 4 questions par tour avec 2–4 choix (le recommandé d’abord), réponse libre possible, à la fin la question finale ✅ / ❌ / ✏️.",
        "Claude chiede con pulsanti: prima annuncia (tema, turni, domande), poi «Via», al massimo 4 domande per turno con 2–4 scelte (la consigliata per prima), risposta propria possibile, alla fine la domanda finale ✅ / ❌ / ✏️.",
        "Claude dumonda cun buttuns: l’emprim annunzia el (tema, rondas, dumondas), lura «Vinavant», maximalmain 4 dumondas per runda cun 2–4 pussaivladads (la recumandada l’emprim), atgna resposta pussaivla, a la fin la dumonda finala ✅ / ❌ / ✏️."),
    "Pictures / videos searched: {n} found": ("Bilder / Videos gesucht: {n} gefunden", "Images / vidéos cherchées : {n} trouvées",
                                              "Immagini / video cercati: {n} trovati", "Maletgs / videos tschertgads: {n} chattads"),
    "Show pictures / videos": ("Bilder / Videos zeigen", "Montrer images / vidéos", "Mostrare immagini / video", "Mussar maletgs / videos"),
    "not found": ("nicht gefunden", "introuvable", "non trovato", "betg chattà"),
    "Camera picture (now)": ("Kamerabild (jetzt)", "Image de la caméra (maintenant)", "Immagine della telecamera (adesso)", "Maletg da la camera (ussa)"),
    "Not available any more.": ("Nicht mehr vorhanden.", "N’est plus disponible.", "Non più disponibile.", "Betg pli disponibel."),
    "The video is being prepared …": ("Das Video wird vorbereitet …", "La vidéo est en préparation …", "Il video è in preparazione …", "Il video vegn preparà …"),
    "This video cannot be played here - download it.": ("Dieses Video lässt sich hier nicht abspielen – herunterladen.",
                                                        "Cette vidéo ne peut pas être lue ici – télécharge-la.", "Questo video non si può riprodurre qui – scaricalo.",
                                                        "Quest video na po betg vegnir reproducì qua – al telechargia."),
    "Play": ("Abspielen", "Lire", "Riproduci", "Reproducir"),
    "Questionnaire: {title}": ("Fragebogen: {title}", "Questionnaire : {title}", "Questionario: {title}", "Questiunari: {title}"),
    "{r} rounds · {n} questions": ("{r} Runden · {n} Fragen", "{r} tours · {n} questions", "{r} turni · {n} domande", "{r} rondas · {n} dumondas"),
    "Go (questionnaire)": ("Los","C’est parti", "Via", "Vinavant"),
    "Not yet": ("Noch nicht", "Pas encore", "Non ancora", "Anc betg"),
    "Round {k} of {n}": ("Runde {k} von {n}", "Tour {k} sur {n}", "Turno {k} di {n}", "Runda {k} da {n}"),
    "Several answers possible": ("Mehrere Antworten möglich", "Plusieurs réponses possibles", "Più risposte possibili", "Pliras respostas pussaivlas"),
    "(recommended)": ("(Empfohlen)", "(recommandé)", "(consigliato)", "(recumandà)"),
    "Own answer …": ("Eigene Antwort …", "Ta propre réponse …", "Risposta tua …", "Atgna resposta …"),
    "Send the answers ➤": ("Antworten senden ➤", "Envoyer les réponses ➤", "Invia le risposte ➤", "Trametter las respostas ➤"),
    "Please answer every question (choose or type).": ("Bitte jede Frage beantworten (wählen oder tippen).", "Réponds à chaque question (choisir ou écrire).",
                                                       "Rispondi a ogni domanda (scegli o scrivi).", "Respunda per plaschair mintga dumonda (tscherner u scriver)."),
    "Final question": ("Schlussfrage", "Question finale", "Domanda finale", "Dumonda finala"),
    "Not OK": ("Nicht OK", "Pas OK", "Non OK", "Betg OK"),
    "Add (final question)": ("Ergänzen","Compléter", "Aggiungere", "Cumplettar"),
    "Addition or reason …": ("Ergänzung oder Grund …", "Complément ou raison …", "Aggiunta o motivo …", "Cumplettaziun u motiv …"),
    "Please write what to add.": ("Bitte schreiben, was ergänzt werden soll.", "Écris ce qu’il faut compléter.", "Scrivi cosa aggiungere.",
                                  "Scriva per plaschair tge che duai vegnir cumplettà."),
    "Answered": ("Beantwortet", "Répondu", "Risposto", "Respundì"),
    "Answers – {title}, round {k}/{n}:": ("Antworten – {title}, Runde {k}/{n}:", "Réponses – {title}, tour {k}/{n} :",
                                          "Risposte – {title}, turno {k}/{n}:", "Respostas – {title}, runda {k}/{n}:"),
    "Wait until Claude has answered.": ("Warte, bis Claude geantwortet hat.", "Attends que Claude ait répondu.", "Aspetta che Claude abbia risposto.",
                                        "Spetga fin che Claude ha respundì."),
    "The card is no longer there.": ("Die Karte ist nicht mehr da.", "La carte n’existe plus.", "La scheda non c’è più.", "La carta n’è betg pli qua."),
    "This card was already answered.": ("Diese Karte ist schon beantwortet.", "Cette carte a déjà reçu une réponse.", "Questa scheda ha già una risposta.",
                                        "Questa carta è gia respundida."),
    "Question cards are switched off (⚙️ Tools).": ("Fragebogen-Karten sind ausgeschaltet (⚙️ Werkzeuge).", "Les cartes de questions sont désactivées (⚙️ Outils).",
                                                    "Le schede di domande sono disattivate (⚙️ Strumenti).", "Las cartas da dumondas èn deactivadas (⚙️ Utensils)."),
}
hx_register(CCZ_TX)
_CC_DE.update({_k: DE.get(_k, _k) for _k in CCZ_TX})

_HELP_CCZ = {
    "de": ('<li><b>🖼 Bilder und Videos im Chat</b> (ab Werk an): Claude zeigt Bilder und Videos direkt im Chat – aus dem Rucksack (auch «Für alle», '
           'z. B. 🎬 Videos › Gus, und «🤖 Claude»), aus den Aufnahmen (Alarm-Fotos, Videos) und das aktuelle Kamerabild. Eines gross (Bild antippen = '
           'gross, Video mit ▶, auch auf dem iPhone), mehrere (bis 6) als Kacheln. Nur du siehst sie; an die Cloud gehen nur die Namen. Dateien '
           '«Nur für mich» anderer Benutzer zeigt Claude nie.</li>'
           '<li><b>📋 Fragebogen-Karten</b> (ab Werk an): Claude fragt mit Knöpfen nach deinen Regeln – zuerst ankündigen (Thema, Runden, Fragen) mit '
           '«Los / Noch nicht», erst nach «Los» die Fragen: pro Runde höchstens 4, je 2–4 Möglichkeiten (die empfohlene zuerst, «(Empfohlen)»), eine '
           'oder mehrere wählen, eigene Antwort tippen; am Schluss «🏁 Schlussfrage» ✅ OK / ❌ Nicht OK / ✏️ Ergänzen. Deine Antworten gehen als '
           'Nachricht an Claude; beantwortete Karten bleiben grau im Verlauf.</li>'),
    "en": ('<li><b>🖼 Pictures and videos in the chat</b> (on by default): Claude shows pictures and videos right in the chat – from the backpack (also '
           '«For everyone», e.g. 🎬 Videos › Gus, and «🤖 Claude»), from the recordings (alarm photos, videos) and the current camera picture. One big '
           '(tap a picture = big, video with ▶, also on the iPhone), several (up to 6) as tiles. Only you see them; only the names go to the cloud. '
           'Files «Only for me» of other users are never shown.</li>'
           '<li><b>📋 Question cards</b> (on by default): Claude asks with buttons by your rules – first it announces (topic, rounds, questions) with '
           '«Go / Not yet», only after «Go» the questions: at most 4 per round, each with 2–4 choices (recommended first), choose one or more, type '
           'your own answer; at the end «🏁 Final question» ✅ OK / ❌ Not OK / ✏️ Add. Your answers go to Claude as a message; answered cards stay '
           'grey in the history.</li>'),
    "fr": ('<li>🖼 Images et vidéos dans la discussion (activé) : Claude montre des images et vidéos du sac à dos (aussi «Pour tous»), des '
           'enregistrements et l’image actuelle de la caméra – une en grand ou jusqu’à 6 en vignettes. Toi seul les vois.</li>'
           '<li>📋 Cartes de questions (activé) : annonce avec «C’est parti / Pas encore», au plus 4 questions par tour avec 2–4 choix (le recommandé '
           'd’abord), réponse libre, à la fin la question finale ✅ / ❌ / ✏️. Les réponses vont à Claude comme message.</li>'),
    "it": ('<li>🖼 Immagini e video nella chat (attivo): Claude mostra immagini e video dello zaino (anche «Per tutti»), delle registrazioni e '
           'l’immagine attuale della telecamera – una in grande o fino a 6 come riquadri. Solo tu le vedi.</li>'
           '<li>📋 Schede di domande (attivo): annuncio con «Via / Non ancora», al massimo 4 domande per turno con 2–4 scelte (la consigliata per '
           'prima), risposta propria, alla fine la domanda finale ✅ / ❌ / ✏️. Le risposte vanno a Claude come messaggio.</li>'),
    "rm": ('<li>🖼 Maletgs e videos en il chat (activà): Claude mussa maletgs e videos dal satgados (er «Per tuts»), da las registraziuns ed il '
           'maletg actual da la camera – in grond u fin 6 sco plattettas. Mo ti als vesas.</li>'
           '<li>📋 Cartas da dumondas (activà): annunzia cun «Vinavant / Anc betg», maximalmain 4 dumondas per runda cun 2–4 pussaivladads (la '
           'recumandada l’emprim), atgna resposta, a la fin la dumonda finala ✅ / ❌ / ✏️. Las respostas van a Claude sco messadi.</li>'),
}


def _help_ccz(doc, lang):
    i = doc.find('<section id="claude-werkzeuge"')
    if i < 0 or not _HELP_CCZ.get(lang) or _HELP_CCZ[lang] in doc:
        return doc
    j_ = doc.find("</ul></section>", i)
    return doc[:j_] + _HELP_CCZ[lang] + doc[j_:] if j_ > 0 else doc


_hp_en_ccz = HELP_PAGE.find('<div lang="en">') if isinstance(HELP_PAGE, str) else -1
if _hp_en_ccz > 0:
    HELP_PAGE = _help_ccz(HELP_PAGE[:_hp_en_ccz], "de") + _help_ccz(HELP_PAGE[_hp_en_ccz:], "en")
for _L in ("fr", "it", "rm"):
    if isinstance(HELP_X, dict) and HELP_X.get(_L):
        HELP_X[_L] = _help_ccz(HELP_X[_L], _L)


def ccz_selftest():
    assert all(DE.get(k) and all(TRX[L].get(k) for L in ("fr", "it", "rm")) for k in CCZ_TX), "texts in 5 languages"
    assert not any("ß" in v[0] for v in CCZ_TX.values()), "Swiss German: no ß"
    assert all(DE.get(k) == v[0] for k, v in CCZ_TX.items()), "German as meant (no key taken by another part)"
    assert all(DEFAULTS.get(k) is True for k in _CCZ_KEYS), "on by default"
    assert all(k in USER_SETTINGS_DENY and k in APPKEY_DENY_KEYS for k in _CCZ_KEYS), "only the administrator"
    for r in ("view", "family", "kid", "custom"):
        assert not any(role_allows(r, p, "POST", {}) for p in CCZ_PATHS), "only the administrator: " + r
    assert all(p in APPKEY_DENY_PATHS for p in CCZ_PATHS)
    for bad in ("../../etc/passwd", "/etc/passwd", "rec:../x.mp4", "bp:../../f", "a\\b.jpg", "~/x.jpg"):
        assert ccz_resolve(bad, "de")[0] is None, "never a path: " + bad
    assert ccz_resolve("camera", "de")[0]["big"].startswith("/snapshot.jpg?t=")
    assert ccz_bp_ok({"area": "all"}) and ccz_bp_ok({"area": "mine", "owner": "admin"}) and not ccz_bp_ok({"area": "mine", "owner": "anna"})
    c0 = {"msgs": []}
    assert ccq_build({"stage": "questions", "questions": [{"text": "a", "options": ["x", "y"]}]}, c0)[0] is None, "questions only after «Go»"
    card, why = ccq_build({"stage": "announce", "title": "Test", "rounds": 1, "questions_total": 5}, c0)
    assert card is None and "per round" in why, "at most 4 questions per round"
    card, why = ccq_build({"stage": "announce", "title": "Test", "rounds": 2, "questions_total": 5}, c0)
    assert card and card["rounds"] == 2
    c1 = {"msgs": [{"role": "assistant", "acts": [dict(card, ans={"go": True})]}]}
    card2, why = ccq_build({"stage": "questions", "questions": [{"text": "a", "options": [{"label": "x"}, {"label": "y", "recommended": True}]}]}, c1)
    assert card2 and card2["qs"][0]["opts"][0] == {"t": "y", "rec": True}, "recommended first"
    assert ccq_build({"stage": "questions", "questions": [{"text": "q", "options": ["a", "b"]}] * 5}, c1)[0] is None, "at most 4"
    assert ccq_build({"stage": "questions", "questions": [{"text": "q", "options": ["a"]}]}, c1)[0] is None, "2-4 options"
    assert "/*CCZEIGEN*/" in CLAUDE_CHAT_PAGE and "MWCCX" in CLAUDE_CHAT_PAGE and "Fragebogen-Karten" in HELP_PAGE
    out = render_page(CLAUDE_CHAT_PAGE, "more")
    assert "window.MWCCX" in out and "/*CCZEIGEN*/" not in out
    return "show_media (backpack, recordings, camera; no paths), question_card (announce, «Go», 4 per round, final), admin only, texts, manual"


SELFTEST_EXTRA.append(("Chat with Claude: show pictures / videos and question cards (639zzzzk_claude_zzzzz_zeigen)", ccz_selftest))
'''
zd_exec(CLAUDE_ZEIGEN_PY, '639zzzzk_claude_zzzzz_zeigen.py')
