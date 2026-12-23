#@ MoveEye – Teil 639zzzzk_blinki_seite: «Blinki fragen» – die Web-Seite /blinki (ein Literal: werkzeuge/bauen.py legt es in die Zusatz-ZIP; ohne ZIP zeigt /blinki «Zusatzdaten fehlen»). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: blinki, programm, web
#@ Einstieg: BLINKI_PAGE, MW_VOICE_JS (window.MWVoice)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/dateimanager_test.py, werkzeuge/schliessen_alle_test.py, bkfrag_selftest, bks_selftest
#@ Entscheide: Aufbau nach Skizze (Bausteine …zva, 23.12.2026); Vorlesen im Browser, iPhone spielt erst nach einem Tipp; Meldungen in der Seite statt Popup (Besitzer 03.12.2026)
BLINKI_PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="referrer" content="no-referrer">
<title>MoveEye - Blinki</title>
<style>
/*BASECSS*/
main#bk.ui{padding:12px 14px 110px;display:flow-root}
/* owner 23.12.2026, sketch: the figure and its state in the middle, one of few, tiles with examples, one block (rights, guide, settings), the input */
.bk-back{display:inline-flex;align-items:center;min-height:40px;text-decoration:none;color:var(--acc);font-weight:600}
.bkp-hero{display:flex;flex-direction:column;align-items:center;text-align:center;margin:6px 0 0}
.bkp-hero .bk{width:64px;height:70px;flex:none}
.bkp-sub{color:var(--mut);font-size:13px;margin:4px 0 0}
.bkp-chip{display:block;font-size:15px;color:var(--mut);margin-top:4px;max-width:100%;overflow-wrap:anywhere}
.bkp-chip i{display:inline-block;width:9px;height:9px;border-radius:50%;background:var(--mut);margin-right:6px}
.bkp-chip.ok i{background:var(--grn)}.bkp-chip.held i{background:var(--yel)}.bkp-chip.no i{background:var(--red)}.bkp-chip.cloud i{background:var(--blu)}
#bk-modes .u-bl{margin-top:10px}#bk-modes .u-row[aria-selected=true]{color:var(--acc);font-weight:500}#bk-modes .u-row[aria-selected=true]::after{content:"✓";margin-left:auto}
.bkp-card .row-b{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}.bkp-card .row-b button{min-height:44px;border-radius:12px}
.bkp-card h3{margin:0 0 6px;font-size:16px;font-weight:500}.bkp-card p{margin:6px 0;color:var(--mut);font-size:14px;line-height:1.4}
#bk-intro-p{margin:12px 12px 0}
.bkp-chat{display:flex;flex-direction:column;gap:12px;margin-top:16px}.bkp-chat:empty{margin:0}
.bkp-me{align-self:flex-end;max-width:86%;background:var(--acc);color:var(--u-on);border-radius:18px 18px 6px 18px;padding:10px 14px;font-size:16px;overflow-wrap:anywhere;white-space:pre-wrap}
.bkp-me small{display:block;opacity:.75;font-size:12px;margin-top:4px}
.bkp-it{display:flex;gap:8px;align-items:flex-start}.bkp-it>.bk{width:40px;height:44px;flex:none;margin-top:2px}
.bkp-say{flex:1;min-width:0;border:var(--u-bw) solid var(--line);background:var(--u-s);border-radius:6px 18px 18px 18px;padding:10px 14px;font-size:16px;line-height:1.5;overflow-wrap:anywhere}
.bkp-say p{margin:0 0 8px}.bkp-say p:last-child{margin-bottom:0}.bkp-say ol,.bkp-say ul{margin:0 0 8px;padding-left:22px}
.bkp-say .cur::after{content:"▍";animation:bkcur 1s steps(2) infinite;color:var(--acc)}@keyframes bkcur{50%{opacity:0}}
.bkp-wait{color:var(--mut);font-size:14px}.bkp-wait.warn{color:var(--yel)}.bkp-err{color:var(--red);font-size:14px;margin-top:6px}
.bkp-open{display:flex;flex-direction:column;align-items:flex-start;gap:8px;margin-top:10px}
.bkp-open a{display:inline-flex;align-items:center;min-height:42px;padding:6px 14px;border-radius:12px;text-decoration:none;font-weight:500;background:var(--u-ic);color:var(--acc);max-width:100%;overflow-wrap:anywhere}
.bkp-open a:first-child{background:var(--acc);color:var(--u-on)}
.bkp-fix{margin-top:10px;border:1px dashed var(--yel);border-radius:12px;padding:8px 10px;font-size:14px}.bkp-fix button{margin-top:6px;min-height:44px;border-radius:12px}
.bkp-src{border-top:.5px solid var(--line);margin-top:10px;padding-top:8px;font-size:13px;color:var(--mut)}
.bkp-act{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}.bkp-act button{min-height:40px;font-size:14px;padding:0 12px;border-radius:12px}
.bkp-in{position:fixed;left:0;right:0;bottom:0;z-index:20;background:var(--hdr);-webkit-backdrop-filter:blur(14px);backdrop-filter:blur(14px);padding:8px 14px calc(10px + env(safe-area-inset-bottom))}
.bkp-in form{max-width:736px;margin:0 auto;display:flex;gap:2px;align-items:flex-end;background:var(--u-s);border:1px solid var(--line);border-radius:26px;padding:4px}
.bkp-in form:focus-within{border-color:var(--acc)}
:is(#ui,.bkp-in) textarea{flex:1;min-width:0;resize:none;font:inherit;font-size:16px;line-height:22px;min-height:42px;max-height:140px;padding:10px 4px 10px 14px;background:none;color:var(--txt);border:0;outline:0;box-shadow:none}
:is(#ui,.bkp-in) form>button{flex:none;width:44px;height:44px;min-height:0;border-radius:50%;font-size:20px;padding:0;display:grid;place-items:center;border:0}
:is(#ui,.bkp-in) form>#bk-mic{display:none;background:none}:is(#ui,.bkp-in) form>#bk-go{background:var(--acc);color:var(--u-on)}:is(#ui,.bkp-in) form>#bk-mic.on{display:grid;touch-action:none;-webkit-user-select:none;user-select:none}:is(#ui,.bkp-in) form>#bk-mic.rec{background:var(--red);color:#fff;animation:bkpulse 1s infinite}
@keyframes bkpulse{50%{box-shadow:0 0 0 8px rgba(255,77,77,.25)}}
.bkp-opts{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 0}.bkp-opts>button{min-height:44px;border-radius:12px}
.bkp-opts select{min-height:44px;font:inherit;background:var(--u-s);color:var(--txt);border:var(--u-bw) solid var(--line);border-radius:12px;padding:4px 10px;max-width:100%}
.bkp-opts .u-seg{flex:1 1 100%;margin:0}.bkp-opts label{display:flex;gap:12px;align-items:center;font-size:15px}
.bkp-quiz{margin:10px 0 0;padding-left:22px}.bkp-quiz li{margin:0 0 6px}.bkp-quiz small{display:block;color:var(--mut)}
.bkp-hint{max-width:736px;margin:0 auto 6px;font-size:13px;color:var(--mut)}.bkp-hint:empty{display:none}
#bk-adm-msg{padding:0 12px}
/* the settings: rows, small headings, fields */
.bkp-set{padding:0 0 12px}.bkp-set>.u-row:not([hidden])~.u-row::before{left:12px}.bkp-set>.mut{font-size:13px;line-height:1.4;color:var(--mut);padding:0 12px 10px}.bkp-set>.mut a{color:var(--acc)}
.bkp-set>.u-sub{margin:14px 12px 4px}.bkp-set>.u-f{margin:0;padding:6px 12px}:is(#ui,.bkp-set) .u-row>select{margin-left:auto;max-width:58%;min-height:44px;font:inherit;font-size:15px;background:none;color:var(--mut);border:0;text-align:right;text-align-last:right}
.bkp-set>:is(button,.row-b){margin:8px 12px}.bkp-set button{min-height:44px;border-radius:12px}.bkp-set>.row-b{display:flex;flex-wrap:wrap;gap:8px}
#bk-sp-msg{border:1px dashed var(--line);border-radius:12px;padding:8px 10px;margin:0 12px 8px;font-size:14px;overflow-wrap:anywhere}#bk-sp-msg button{display:block;margin-top:8px}
.bkp-act .bk-listen{min-height:44px;font-size:15px;font-weight:700}
@media(min-width:900px){.bkp-me,.bkp-say{font-size:15px}}
</style></head><body>
<header>
  <h1>MoveEye</h1>
  <!--NAV-->
  <span class="hdr-ctl">
    <button class="sec" id="btn-theme" onclick="toggleTheme()">&#9728;</button>
    <button class="sec" id="btn-lang" onclick="toggleLang()">DE</button>
  </span>
</header>
<main id="bk" class="ui">
  <a class="bk-back" href="/more" id="bk-back">‹ More</a>
  <h2 class="u-h"><span class="u-ic">💬</span><span id="bk-title">Ask Blinki</span></h2>
  <div class="bkp-hero"><span id="bk-face"></span><span class="bkp-chip" id="bk-chip"><i></i><span id="bk-chip-t">…</span></span><div class="bkp-sub" id="bk-sub"></div></div>
  <div id="bk-modes"></div>
  <div class="bkp-opts" id="bk-opts" hidden></div>
  <section class="u-bl u-pad bkp-card" id="bk-setup" hidden><h3 id="bk-su-t"></h3><p id="bk-su-p"></p><p id="bk-su-m"></p>
    <div class="u-prog" id="bk-su-bar" hidden><i></i></div><p id="bk-su-s"></p><div class="row-b" id="bk-su-b"></div></section>
  <section id="bk-intro"><div class="u-grid" id="bk-ex"></div><p class="u-mut" id="bk-intro-p"></p></section>
  <div class="bkp-chat" id="bk-chat" aria-live="polite"></div>
  <div class="u-bl" id="bk-more" data-u-set><!--BKROWS--><details class="u-fold" id="bk-adm" hidden data-mwb-skip><summary class="u-row u-go"><span class="u-ic">⚙️</span><span class="u-t" id="bk-adm-t">Settings</span></summary><div class="bkp-err" id="bk-adm-msg" role="status" hidden></div><div class="bkp-set" id="bk-set"></div></details></div>
</main>
<div class="bkp-in ui"><div class="bkp-hint" id="bk-hint"></div><form id="bk-form"><textarea id="bk-q" rows="1" maxlength="600" enterkeyhint="send"></textarea>
  <button type="button" class="sec" id="bk-mic" aria-label="Speak">🎙</button><button type="submit" id="bk-go" aria-label="Send">➤</button></form></div>
<script>
/*COMMON*/
/*BLINKIDE*/
/*MWVOICE*/
(async function () {
  try { await initAppearance(); } catch (e) {}
  const $i = id => document.getElementById(id);
  const E = (tag, cls, txt) => { const x = document.createElement(tag); if (cls) x.className = cls; if (txt != null) x.textContent = txt; return x; };
  const L = () => { try { return LANG || "de"; } catch (e) { return "de"; } };
  const LS = {get: (k, d) => { try { const v = localStorage.getItem(k); return v == null ? d : v; } catch (e) { return d; } },
              set: (k, v) => { try { localStorage.setItem(k, v); } catch (e) {} }};
  const BK = window.MWBlinki, client = Math.random().toString(36).slice(2, 12);
  const fig = m => BK ? BK.make(m || "normal") : E("span");
  const api = async (path, b) => { try { const r = await fetch(path, {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(Object.assign({lang: L()}, b || {}))});
    return await r.json(); } catch (e) { return {ok: false, error: t("No connection to MoveEye.")}; } };
  const get = async path => { try { return await (await fetch(path, {cache: "no-store"})).json(); } catch (e) { return null; } };
  let S = null, mode = LS.get("mw-bk-mode", "frag"), last = null, tm = 0;
  const face = fig("normal"); $i("bk-face").appendChild(face);
  // «⚙️ Blinki settings»: closed by default, open / closed kept per browser (mw-bk-adm, also in the small window of «Mehr»;
  // data-mwb-skip: «My view» / «Groups only» of the bar does not open it)
  const ADM = $i("bk-adm"); ADM.open = LS.get("mw-bk-adm", "0") === "1";
  ADM.addEventListener("toggle", () => LS.set("mw-bk-adm", ADM.open ? "1" : "0"));
  document.title = "MoveEye – " + t("Ask Blinki");
  $i("bk-back").textContent = "‹ " + t("More"); $i("bk-title").textContent = t("Ask Blinki");
  $i("bk-go").setAttribute("aria-label", t("Send")); $i("bk-mic").setAttribute("aria-label", t("Hold to speak"));
  const SUB = {frag: "Questions about MoveEye - answers from the manual", fehler: "Blinki reads the log and the self-check - and only suggests",
               plaudern: "Ask Blinki anything - knowledge, ideas, small talk", geschichte: "A story for the campfire - for children or adults", natur: "About the animals MoveEye saw near the camp", quiz: "New questions for the quiz of the game corner"};
  const PH = {frag: "Ask something about MoveEye …", fehler: "What does not work? (or just send)", plaudern: "Ask me anything …", geschichte: "What about? (or just send)",
              natur: "Which animal? (or just send)", quiz: "Topic? (or just send)"};
  const EX = {frag: ["How loud is the siren?", "What does the clap switch do?", "How do I set up push messages?", "Why does it alarm at night?"],
              fehler: ["Why are there no push messages?", "The picture is black", "Check everything"],
              plaudern: ["Why is the sky blue?", "A game for a rainy day?", "How far away is the moon?", "Tell me a joke"],
              geschichte: ["A fox who wants to camp", "The night the stars went out", "Blinki and the lost tent peg"],
              natur: ["What did MoveEye see this week?", "How do I watch foxes without disturbing them?"],
              quiz: ["Animals of the Alps", "Stars and moon", "Switzerland"]};
  const EXI = {"How loud is the siren?": "📢", "What does the clap switch do?": "👏", "How do I set up push messages?": "🔔", "Why does it alarm at night?": "🌙", "Why are there no push messages?": "🔕", "The picture is black": "⬛",
               "Check everything": "✅", "Why is the sky blue?": "🌤", "A game for a rainy day?": "🌧", "How far away is the moon?": "🌕", "Tell me a joke": "😄", "A fox who wants to camp": "🦊", "The night the stars went out": "✨",
               "Blinki and the lost tent peg": "⛺", "What did MoveEye see this week?": "🐾", "How do I watch foxes without disturbing them?": "🦊", "Animals of the Alps": "🐐", "Stars and moon": "🌙", "Switzerland": "🇨🇭",
               "How is the battery?": "🔋", "Switch the white light on": "💡", "Turn the head to the left": "↩️", "Take a photo": "📷"};
  const INTRO = {plaudern: "Let's chat! Ask me anything - I keep your last questions in mind for a while. I do not know today's news, and I can be wrong.",
                 geschichte: "Lean back - I tell you a story. Choose for whom, and if you like a place of your site.",
                 natur: "I look at what MoveEye saw in the last 7 days and tell you about these animals.",
                 quiz: "I write new questions for the quiz of the game corner. You check them and take the good ones."};
  const OPT = {kid: LS.get("mw-bk-kid", "1") === "1", place: "", n: 8, img: false};
  window.MWBK = {SUB: SUB, PH: PH, EX: EX, hooks: []};     // the later stages add their modes here
  const fmtInline = (el, s) => { s.split(/(\*\*[^*]+\*\*)/).forEach(p => { if (/^\*\*[^*]+\*\*$/.test(p)) el.appendChild(E("b", "", p.slice(2, -2))); else if (p) el.appendChild(document.createTextNode(p)); }); };
  function render(box, text, writing) {                  // a small part of Markdown: paragraphs, 1. / - lists, **bold** (always as text, never HTML)
    box.textContent = ""; let list = null;
    String(text || "").split("\n").forEach(line => {
      const m = line.match(/^\s*(\d+[.)]|[-•*])\s+(.*)$/);
      if (m) { const tag = /\d/.test(m[1]) ? "ol" : "ul"; if (!list || list.tagName.toLowerCase() !== tag) { list = E(tag); box.appendChild(list); } const li = E("li"); fmtInline(li, m[2]); list.appendChild(li); return; }
      list = null; if (!line.trim()) return; const p = E("p"); fmtInline(p, line); box.appendChild(p);
    });
    if (writing) { const lastEl = box.lastElementChild && (box.lastElementChild.lastElementChild || box.lastElementChild); (lastEl || box).classList.add("cur"); }
  }
  function chip() {
    const c = $i("bk-chip"); let cls = "no", tx = t("The language model is missing - Blinki shows the places of the manual");
    if (S.held) { cls = "held"; tx = S.held_t; }
    else if (S.cloud && S.cloud.on) { cls = "cloud"; tx = t("Cloud") + " · " + (S.cloud.name || ""); }
    else if (S.offline_ok) { cls = "ok"; tx = t("offline on this device") + " · " + S.model.name; }
    const sp = S.speech && S.speech.listen;
    if (sp && sp.on) { cls = "held"; tx = "🎙 " + t("Blinki listens at the device") + " (" + t(sp.why) + ")"; }
    c.className = "bkp-chip " + cls; $i("bk-chip-t").textContent = tx; mic();
  }
  // the three most used kinds next to each other, the others under «More» (its button shows the chosen one)
  let MM = false; const M1 = ["frag", "plaudern", "steuern"], MS = {frag: "Ask"};
  function modes() {
    const box = $i("bk-modes"), foc = box.contains(document.activeElement); box.textContent = ""; box.hidden = S.modes.length < 2;
    if (!S.modes.some(x => x.m === mode)) mode = (S.modes[0] || {}).m || "frag";
    const A = S.modes.filter(x => M1.includes(x.m)).sort((a, b) => M1.indexOf(a.m) - M1.indexOf(b.m)), Z = S.modes.filter(x => !M1.includes(x.m)), seg = E("div", "u-seg"), z = Z.find(x => x.m === mode);
    const go = m => { mode = m; MM = false; LS.set("mw-bk-mode", mode); modes(); intro(); };
    const B = (x, tx, on, f) => { const b = E("button", on ? "sel" : "", tx); b.type = "button"; b.dataset.m = x; b.setAttribute("aria-pressed", String(on)); b.onclick = f; seg.appendChild(b); return b; };
    seg.setAttribute("role", "group"); A.forEach(x => { B(x.m, MS[x.m] ? t(MS[x.m]) : x.label, x.m === mode, () => go(x.m)).title = x.label; });
    if (Z.length) { const b = B("", (z ? z.label : t("More")) + " " + (MM ? "▴" : "▾"), !!z, () => { MM = !MM; modes(); }); b.setAttribute("aria-expanded", String(MM)); b.setAttribute("aria-controls", "bk-mm"); }
    box.appendChild(seg); if (foc) { const f = seg.querySelector(MM ? "[aria-expanded]" : ".sel"); if (f) f.focus({preventScroll: true}); }
    const mm = E("div", "u-bl"); mm.id = "bk-mm"; mm.hidden = !MM; mm.setAttribute("role", "listbox"); box.appendChild(mm);
    Z.forEach(x => { const r = UI.row({ic: x.icon, t: x.label, on: () => go(x.m), go: false, cls: x.m === mode ? "sel" : ""}); r.dataset.m = x.m; r.setAttribute("role", "option"); r.setAttribute("aria-selected", String(x.m === mode)); mm.appendChild(r); });
  }
  function intro() {
    $i("bk-sub").textContent = t(SUB[mode] || SUB.frag); $i("bk-q").placeholder = t(PH[mode] || PH.frag);
    $i("bk-intro").hidden = !!$i("bk-chat").children.length;
    $i("bk-intro-p").textContent = t({frag: "Hello! I know the manual of MoveEye. Ask me how something works - I show you where to find it.",
      fehler: "I look at the self-check and the log of MoveEye and explain what is wrong. I change nothing by myself: a fix only runs after your OK."}[mode]
      || INTRO[mode] || "");
    opts();
    const ex = $i("bk-ex"); ex.textContent = "";
    (EX[mode] || []).forEach(q => { ex.appendChild(UI.tile({ic: EXI[q] || "💬", t: t(q), on: () => ask(t(q))})); });
    window.MWBK.hooks.forEach(f => { try { f("intro", mode, S); } catch (e) {} });
  }
  function opts() {
    const box = $i("bk-opts"); box.textContent = ""; box.hidden = !["geschichte", "natur", "quiz", "plaudern"].includes(mode); if (box.hidden || !S) return;
    if (mode === "plaudern") {                           // the conversation lives only in the memory of MoveEye; «New» forgets it
      const nb = E("button", "sec", "🆕 " + t("New conversation")); nb.type = "button"; nb.id = "bk-new";
      nb.onclick = async () => { if (cur) api("/api/ki/stop", {id: cur.job}); await api("/api/ki/new", {client: client}); $i("bk-chat").textContent = ""; last = null; cur = null; $i("bk-go").disabled = false; intro(); };
      box.appendChild(nb);
      const C = S.chat || {turns: 4, idle_min: 15};
      box.appendChild(E("span", "bkp-wait", "🧠 " + t("Blinki remembers the last %n questions, only in memory - gone after %m min without a question.").replace("%n", C.turns).replace("%m", C.idle_min)));
    } else if (mode === "geschichte") {
      if (!S.kid_only) { const sg = E("div", "seg u-seg"); [["1", "🧒 " + t("Children")], ["0", "🧑 " + t("Adults")]].forEach(([v, l]) => { const on = (OPT.kid ? "1" : "0") === v, b = E("button", on ? "sel" : "", l); b.type = "button"; b.setAttribute("aria-pressed", String(on));
        b.onclick = () => { OPT.kid = v === "1"; LS.set("mw-bk-kid", v); opts(); }; sg.appendChild(b); }); box.appendChild(sg); }
      if ((S.places || []).length) { const sel = E("select"); sel.setAttribute("aria-label", t("Place"));
        [["", "📍 " + t("anywhere")]].concat(S.places.map(x => [x, "📍 " + x])).forEach(([v, l]) => { const o = E("option", "", l); o.value = v; if (v === OPT.place) o.selected = true; sel.appendChild(o); });
        sel.onchange = () => { OPT.place = sel.value; }; box.appendChild(sel); }
    } else if (mode === "natur" && S.cloud && S.cloud.on) {
      const l = E("label"), c = E("input"); c.type = "checkbox"; c.className = "sw"; c.checked = OPT.img; c.id = "bk-img"; c.onchange = () => { OPT.img = c.checked; };
      l.append(c, E("span", "", "📷 " + t("Send the camera picture to the cloud (only this once)"))); box.appendChild(l);
    } else if (mode === "quiz") {
      const sel = E("select"); sel.setAttribute("aria-label", t("Number of questions")); [5, 8, 10].forEach(n => { const o = E("option", "", n + " " + t("questions")); o.value = n; if (n === OPT.n) o.selected = true; sel.appendChild(o); });
      sel.onchange = () => { OPT.n = +sel.value; }; box.appendChild(sel);
      if (S.quiz_n) box.appendChild(E("span", "bkp-wait", "🎲 " + S.quiz_n + " " + t("questions of Blinki in the game corner")));
    }
  }
  // 🎙 hold to talk: the browser records, MoveEye turns it into text (offline whisper.cpp), the answer comes as text + voice
  let REC = null, STREAM = null;
  function mic() {
    const m = $i("bk-mic"), ok = !!(S && S.speech && S.speech.ok && S.modes.some(x => x.m === "frag"));
    m.classList.toggle("on", ok); m.textContent = "🎙";
  }
  const hint = s => { $i("bk-hint").textContent = s || ""; };
  async function recStart(e) {
    if (e) e.preventDefault(); if (REC) return;
    if (!window.isSecureContext || !navigator.mediaDevices || !window.MediaRecorder) {
      const h = $i("bk-hint"); h.textContent = "🔒 " + t("The microphone of the browser needs a secure connection (https). iPhone: open MoveEye with https://") + " ";
      if (S && S.https_port) { const a = E("a", "", "https://" + location.hostname + ":" + S.https_port + "/blinki"); a.href = a.textContent; h.appendChild(a); }
      return; }
    try { STREAM = STREAM || await navigator.mediaDevices.getUserMedia({audio: {channelCount: 1, noiseSuppression: true, echoCancellation: true}}); }
    catch (er) { hint("⚠ " + t("No access to the microphone.")); return; }
    const ch = []; let mime = ["audio/webm;codecs=opus", "audio/mp4", "audio/ogg;codecs=opus", ""].find(x => !x || (MediaRecorder.isTypeSupported && MediaRecorder.isTypeSupported(x)));
    const r = REC = new MediaRecorder(STREAM, mime ? {mimeType: mime} : undefined);
    r.ondataavailable = ev => { if (ev.data && ev.data.size) ch.push(ev.data); };
    r.onstop = async () => { REC = null; $i("bk-mic").classList.remove("rec"); const dur = Date.now() - r.t0;
      if (dur < 500) { hint(t("Hold the button while you speak.")); return; }
      const blob = new Blob(ch, {type: r.mimeType || mime || "audio/webm"}); hint("⏳ " + t("Blinki listens to your recording …"));
      try { const res = await (await fetch("/api/ki/stt?lang=" + L(), {method: "POST", headers: {"Content-Type": blob.type || "application/octet-stream"}, body: blob})).json();
        if (!res.ok) { hint("⚠ " + (res.error || "")); return; } hint(""); ask(res.text, {voice: true}); }
      catch (er) { hint("⚠ " + t("No connection to MoveEye.")); } };
    r.t0 = Date.now(); r.start(); $i("bk-mic").classList.add("rec"); hint("🎙 " + t("Speak now - let go to send"));
    setTimeout(() => { if (REC === r) r.stop(); }, 15000);
  }
  const recStop = e => { unlock(); if (e) e.preventDefault(); if (REC && REC.state === "recording") REC.stop(); };
  $i("bk-mic").addEventListener("pointerdown", recStart); ["pointerup", "pointerleave", "pointercancel"].forEach(ev => $i("bk-mic").addEventListener(ev, recStop));
  $i("bk-mic").addEventListener("contextmenu", e => e.preventDefault());
  function setup() {
    const box = $i("bk-setup"), need = !S.offline_ok && !(S.cloud && S.cloud.on);
    box.hidden = !need; if (!need) return;
    $i("bk-su-t").textContent = "🧠 " + t("Set up Blinki");
    $i("bk-su-p").textContent = t("For free answers Blinki needs a language model on this device (about 1 GB, loaded once, then offline) and the engine llama.cpp.");
    $i("bk-su-m").textContent = S.model.name + " · " + S.model.mb + " MB · " + t("licence") + ": " + S.model.licence + " · " + t("checked with a fixed checksum");
    const bar = $i("bk-su-bar"), bs = $i("bk-su-b"); bs.textContent = ""; let st = "";
    if (S.dl.running) { bar.hidden = false; bar.firstChild.style.width = Math.round(100 * S.dl.got / Math.max(1, S.dl.total)) + "%";
      st = "⬇ " + t("loading …") + " " + Math.round(S.dl.got / 1048576) + " / " + Math.round(S.dl.total / 1048576) + " MB"; }
    else if (S.engine.install === "running") { bar.hidden = false; bar.firstChild.style.width = S.engine.pct + "%"; st = "🔧 " + t("building the engine …") + " " + (S.engine.step || "") + " " + (S.engine.pct ? S.engine.pct + "%" : ""); }
    else bar.hidden = true;
    if (S.dl_t) st += (st ? " · " : "") + "⚠ " + S.dl_t; if (S.install_t) st += (st ? " · " : "") + "⚠ " + S.install_t;
    st += (st ? " · " : "") + (S.model.ok ? "✓ " + t("model ready") : "✗ " + t("model missing")) + " · " + (S.engine.ok ? "✓ " + t("engine ready") : "✗ " + t("engine missing"));
    if (S.disk_free_mb != null) st += " · " + t("free") + ": " + S.disk_free_mb + " MB";
    $i("bk-su-s").textContent = st;
    if (!S.admin) { bs.appendChild(E("p", "", t("The administrator sets Blinki up (Mehr › Blinki fragen)."))); return; }
    const B = (txt, f, sec) => { const b = E("button", sec ? "sec" : "", txt); b.type = "button"; b.onclick = f; bs.appendChild(b); };
    if (S.dl.running) B("✕ " + t("Cancel"), async () => { await api("/api/ki/model", {action: "cancel"}); load(); }, true);
    else if (!S.model.ok) B("⬇ " + t("Load the model") + " (" + S.model.mb + " MB)", async () => { const j = await api("/api/ki/model", {action: "load"}); if (!j.ok) hint("⚠ " + j.error); load(); });
    if (!S.engine.ok && S.engine.install !== "running") B("🔧 " + t("Set up the engine"), async () => {
      if (!confirm(t("The engine llama.cpp is built once on this device from the checked source (15-30 min, the protection keeps running). Start?"))) return;
      const j = await api("/api/ki/model", {action: "engine"}); if (!j.ok) hint("⚠ " + j.error); load(); }, true);
  }
  // messages of the settings inline instead of a browser popup (Besitzer 03.12.2026); the speech test: next to its button
  let AMT = 0, SPM = null;
  function admMsg(txt) { const m = $i("bk-adm-msg"); clearTimeout(AMT); m.textContent = txt ? "⚠ " + txt : ""; m.hidden = !txt;
    if (txt) { try { m.scrollIntoView({block: "nearest", behavior: "smooth"}); } catch (e) {} AMT = setTimeout(() => { m.hidden = true; }, 20000); } }
  function spMsg(row) {
    if (!SPM || Date.now() - SPM.t > 30000) return;
    const d = E("div", SPM.cls, SPM.txt); d.id = "bk-sp-msg"; d.setAttribute("role", "status");
    if (SPM.busy) { const b = E("button", "sec", "⏹ " + t("Stop listening")); b.type = "button"; b.id = "bk-sp-stop";
      b.onclick = async () => { b.disabled = true; const j = await api("/api/ki/speech", {action: "stop_listen"}); if (j.state) S = j.state;
        SPM = {txt: j.ok ? "⏹ " + t("Listening stopped.") : "⚠ " + j.error, cls: "bkp-wait", t: Date.now()}; if (document.activeElement) document.activeElement.blur(); adm(); };
      d.appendChild(b); }
    row.after(d);
  }
  function adm() {
    const d = $i("bk-adm"); d.hidden = !S.admin; if (!S.admin) return;
    $i("bk-adm-t").textContent = t("Blinki settings");
    const box = $i("bk-set"); if (box.contains(document.activeElement)) return; box.textContent = "";
    const sw = (key, label, val, note) => { box.appendChild(UI.sw({t: label, checked: !!val, fn: async (v, c) => {
      const j = await api("/api/ki/set", {key: key, value: v}); if (!j.ok) { admMsg(j.error); c.checked = !v; } else { S = j.state; } }})); if (note) box.appendChild(E("div", "mut", note)); };
    box.appendChild(UI.sw({t: "🔊 " + t("Read the answers aloud in this browser"), checked: LS.get("mw-bk-read", "0") === "1", fn: v => LS.set("mw-bk-read", v ? "1" : "0")}));
    const th = E("label", "u-row"), sel = E("select"); [1, 2, 3, 4].forEach(n => { const o = E("option", "", n + " " + t("cores")); o.value = n; if (n === S.threads) o.selected = true; sel.appendChild(o); });
    sel.onchange = async () => { const j = await api("/api/ki/set", {key: "blinki_threads", value: +sel.value}); if (j.ok) S = j.state; };
    th.append(E("span", "u-t", t("Cores for Blinki")), sel); box.appendChild(th);
    box.appendChild(E("div", "mut", t("2 cores are fastest on the Pi 5 (the memory is the limit); the detection keeps the other cores. Blinki pauses at an alarm, while MoveEye follows a movement and over 80 °C.")));
    if (S.cloud) {                                       // the cloud: generic formats, the key only goes in, never comes back
      const C = S.cloud; box.appendChild(E("div", "u-sub", "☁ " + t("Cloud instead of the device"))); box.appendChild(E("div", "mut", t("Faster and better answers - but the question goes over the internet to the service you choose. Pictures only with your OK each time.")));
      sw("blinki_cloud_on", t("Use the cloud"), C.switch);
      const fld = (key, label, val, type, ph) => { const l = E("label", "u-f");
        const i = E("input"); i.type = type || "text"; i.value = val || ""; i.autocomplete = "off"; i.spellcheck = false; if (ph) i.placeholder = ph; i.id = "bk-c-" + key;
        i.onchange = async () => { if (type === "password" && !i.value) return; const j = await api("/api/ki/set", {key: key, value: i.value});
          if (!j.ok) admMsg(j.error); else { S = j.state; if (type === "password") { i.value = ""; i.placeholder = "•••••• (" + t("set") + ")"; } if (key === "blinki_cloud_url") fsync(); } };
        l.append(label, i); box.appendChild(l); return i; };
      const fl = E("label", "u-f"), fs = E("select"); fs.id = "bk-c-fmt";
      C.fmts.forEach(x => { const o = E("option", "", t(x.label)); o.value = x.v; if (x.v === C.fmt) o.selected = true; fs.appendChild(o); });
      const fh = E("div", "mut", t("The address belongs to Anthropic: the format «Anthropic Messages» is set automatically.")); fh.id = "bk-c-fmt-auto"; fh.hidden = !C.fmt_auto;
      const fsync = () => { if (S.cloud) { fs.value = S.cloud.fmt; fh.hidden = !S.cloud.fmt_auto; } };
      fs.onchange = async () => { const j = await api("/api/ki/set", {key: "blinki_cloud_fmt", value: fs.value}); if (j.ok) S = j.state; fsync(); };
      fl.append(t("Format"), fs); box.appendChild(fl); box.appendChild(fh);
      fld("blinki_cloud_url", t("Address of the service (https://…)"), C.url, "url", "https://…/v1");
      fld("blinki_cloud_model", t("Model name (as the service names it)"), C.model, "text", "");
      const k = fld("blinki_cloud_key", t("Key (API key) - only the administrator, never shown again"), "", "password", C.key_set ? "•••••• (" + t("set") + ")" : "");
      if (C.key_set) { const b = E("button", "sec", "🗑 " + t("Remove the key")); b.type = "button"; b.onclick = async () => { const j = await api("/api/ki/set", {key: "blinki_cloud_key", value: ""}); if (j.ok) { S = j.state; k.placeholder = ""; } }; box.appendChild(b); }
    }
    if (S.speech) {                                      // speaking: recognition, the triggers at the device (off by default)
      const P = S.speech; box.appendChild(E("div", "u-sub", "🎙 " + t("Speaking")));
      box.appendChild(E("div", "mut", (P.engine ? "✓ " + t("speech recognition ready") + " (" + P.engine + ")" : "✗ " + t("speech recognition missing")) + " · Whisper tiny · "
        + P.mb + " MB · " + P.licence + (P.dl.running ? " · ⬇ " + Math.round(100 * P.dl.got / Math.max(1, P.dl.total)) + "%" : "") + (P.dl.msg ? " · ⚠ " + P.dl.msg : "")
        + (P.install === "running" ? " · 🔧 " + (P.step || "") + " " + (P.pct || 0) + "%" : P.install.startsWith("failed") ? " · ⚠ " + P.install : "")));
      const row = E("div", "row-b");
      const B = (txt, act) => { const b = E("button", "sec", txt); b.type = "button"; b.onclick = async () => { b.disabled = true; const j = await api("/api/ki/speech", {action: act}); if (j.state) S = j.state;
        SPM = !j.ok ? {txt: (j.busy ? "🎙 " : "⚠ ") + j.error, cls: j.busy ? "bkp-wait" : "bkp-err", busy: !!j.busy, t: Date.now()}
          : act === "listen" ? {txt: "🎙 " + t("Blinki listens at the device - speak after the beep."), cls: "bkp-wait", t: Date.now()} : null;
        if (document.activeElement) document.activeElement.blur(); adm(); }; row.appendChild(b); };
      if (!P.model_ok && !P.dl.running) B("⬇ " + t("Load the speech recognition") + " (" + P.mb + " MB)", "load");
      if (!P.exe && P.install !== "running") B("🔧 " + t("Set up whisper.cpp"), "engine");
      if (P.ok) B("🎙 " + t("Listen at the device now (test)"), "listen");
      box.appendChild(row); spMsg(row);
      if (S.chat) { const l = E("label", "u-row"), sel = E("select"); sel.id = "bk-lm";
        [["frag", "💬 " + t("Ask MoveEye")], ["plaudern", "💬 " + t("Chat freely")]].forEach(([v, x]) => { const o = E("option", "", x); o.value = v; if (v === S.chat.listen_mode) o.selected = true; sel.appendChild(o); });
        sel.onchange = async () => { const j = await api("/api/ki/set", {key: "blinki_listen_mode", value: sel.value}); if (!j.ok) admMsg(j.error); else S = j.state; };
        l.append(E("span", "u-t", t("At the device Blinki answers as")), sel); box.appendChild(l); }
      sw("blinki_clap", "👏 " + t("Clapping 2× starts Blinki"), P.clap, t("Only when clapping twice does nothing else (clap switch, wake-up alarm stay as they are). Off by default."));
      sw("blinki_btn", "🔘 " + t("Long press on «Acknowledge» starts Blinki"), P.btn, t("Only when there is nothing to acknowledge - the button acknowledges first as always; the protection button stays as it is. Off by default."));
      const q = E("div", "mut"); q.appendChild(document.createTextNode("▦ " + t("QR card: in the card workshop the command «💬 Blinki listens».") + " ")); const qa = E("a", "", t("Card workshop") + " ›"); qa.href = "/karten"; q.appendChild(qa); box.appendChild(q);
      box.appendChild(E("div", "mut", t("Never while an alarm, the siren, Morse / radio reception, the radio or the wake-up alarm runs. Recordings are never stored.")));
      if (S.cloud && S.cloud.fmt === "openai") { const l = E("label", "u-f"); const i = E("input"); i.type = "text"; i.value = P.cloud_stt; i.id = "bk-c-stt";
        i.onchange = async () => { const j = await api("/api/ki/set", {key: "blinki_cloud_stt", value: i.value}); if (!j.ok) admMsg(j.error); else S = j.state; };
        l.append(t("Cloud speech recognition: model name (empty = only offline)"), i); box.appendChild(l); }
    }
    window.MWBK.hooks.forEach(f => { try { f("settings", box, S, sw); } catch (e) {} });
    if (S.model.ok) { const b = E("button", "sec", "🗑 " + t("Delete the model") + " (" + S.model.mb + " MB)"); b.type = "button";
      b.onclick = async () => { if (confirm(t("Delete the language model? Blinki then only shows the places of the manual."))) { await api("/api/ki/model", {action: "delete"}); load(); } }; box.appendChild(b); }
  }
  function paint() { if (!S) return; chip(); modes(); intro(); setup(); adm(); window.MWBK.hooks.forEach(f => { try { f("paint", S); } catch (e) {} }); }
  async function load() {
    clearTimeout(tm); const j = await get("/api/ki/state?lang=" + L());
    if (j && j.state) { S = j.state; window.MWBK.S = S; paint(); }
    tm = setTimeout(load, S && (S.dl.running || S.engine.install === "running" || S.held) ? 1500 : 8000);
  }
  function hm() { const d = new Date(); return String(d.getHours()).padStart(2, "0") + ":" + String(d.getMinutes()).padStart(2, "0"); }
  // the voice: piece after piece of Piper (Blinki only knows its own pieces)
  let VO = null;
  const MV = window.MWVoice, unlock = () => { try { MV.unlock(); } catch (e) {} };
  function listenBtn(id, btn, n, again) {                // iPhone / Safari blocked the sound: a tap plays it (again() starts IN the tap)
    hint("🔇 " + t("The phone blocked the sound - tap «Listen to the answer»."));
    if (!btn || !btn.parentNode) return; const old = btn.parentNode.querySelector(".bk-listen"); if (old) old.remove();
    const x = E("button", "bk-listen", "🔊 " + t("Listen to the answer")); x.type = "button";
    x.onclick = () => { x.remove(); hint(""); if (VO) { VO.stop = true; VO = null; } sayBrowser(id, btn, false, n + 1, again()); };
    btn.parentNode.insertBefore(x, btn);
  }
  async function sayBrowser(id, btn, auto, n0, first) {
    if (VO && !first) { VO.stop = true; VO = null; MV.stop(); if (btn) btn.textContent = "🔊 " + t("Read aloud"); return; }
    const me = VO = {stop: false}; if (btn) btn.textContent = "⏹ " + t("Stop");
    if (first && (await first) !== "ok") me.stop = true;
    for (let n = n0 || 0; n < 12 && !me.stop; n++) {
      const j = await api("/api/ki/say", {id: id, n: n});
      if (me.stop) break;
      let r; const url = j.ok ? "/api/ki/voice/" + j.sid + ".wav" : "", plain = j.plain || "";
      if (j.ok) r = await MV.play(url);
      else if (plain && MV.canSpeak()) r = await MV.speak(plain, L());     // MoveEye has no voice: the phone's own
      else { if (n === 0 && !auto) hint("⚠ " + j.error); break; }
      if (r === "blocked") { listenBtn(id, btn, n, () => url ? MV.play(url) : MV.speak(plain, L())); break; }
      if (r === "stopped" || !j.more) break;
    }
    if (VO === me) VO = null; if (btn) btn.textContent = "🔊 " + t("Read aloud");
  }
  window.MWBK.sayBrowser = sayBrowser;
  function bubble(job, q) {
    const chat = $i("bk-chat");
    if (q) { const me = E("div", "bkp-me", q); me.appendChild(E("small", "", hm())); chat.appendChild(me); }
    const it = E("div", "bkp-it"), f = fig("think"), say = E("div", "bkp-say"), txt = E("div"), wait = E("div", "bkp-wait"), err = E("div", "bkp-err");
    err.hidden = true; say.append(wait, txt, err); it.append(f, say); chat.appendChild(it); $i("bk-intro").hidden = true;
    it.scrollIntoView({block: "end", behavior: "smooth"});
    return {it: it, f: f, say: say, txt: txt, wait: wait, err: err, n: 0, text: "", job: job};
  }
  function finish(b, j) {
    const say = b.say;
    if (BK) BK.mood(b.f, j.state === "done" ? "happy" : "normal");
    if (j.err) { b.err.hidden = false; b.err.textContent = "⚠ " + j.err; }
    if (j.state === "stopped") { b.err.hidden = false; b.err.textContent = "⏹ " + t("stopped"); }
    if ((j.links || []).length) { const o = E("div", "bkp-open"); j.links.slice(0, 3).forEach(l => { const a = E("a", "", t("Open") + ": " + l.title + " ›"); a.href = l.href; o.appendChild(a); }); say.appendChild(o); }
    (j.fixes || []).filter(x => x.act && S && S.admin).forEach(x => {
      const fx = E("div", "bkp-fix"); fx.appendChild(E("div", "", "💡 " + t("Suggestion") + ": " + x.title + (x.fix ? " → " + x.fix : "")));
      const bt = E("button", "sec", "✓ " + (x.fix || t("Fix"))); bt.type = "button";
      bt.onclick = async () => { if (!confirm(t("Blinki suggests:") + "\n" + (x.fix || x.title) + "\n\n" + t("Run it now?"))) return;
        bt.disabled = true; const r = await api("/api/ki/fix", {fid: x.fid, ok: true}); fx.appendChild(E("div", r.ok ? "bkp-wait" : "bkp-err", r.ok ? "✓ " + (r.msg || t("done")) : "⚠ " + r.error)); };
      fx.appendChild(bt); say.appendChild(fx); });
    const src = (j.sources || []).map(s => "«" + s.title + "»").join(" · ");
    const info = [src ? (j.mode === "fehler" ? "🔎 " + t("Read") + ": " : "📖 " + t("From the manual") + ": ") + src : "",
      j.engine === "cloud" ? "☁ " + t("Cloud") : j.engine === "offline" ? t("Answer in") + " " + Math.round(j.secs) + " s" : ""].filter(Boolean).join(" · ");
    if (info) say.appendChild(E("div", "bkp-src", info));
    if (j.quiz && j.quiz.length) {                       // the quizmaster: check the questions, take them into the game corner
      const ol = E("ol", "bkp-quiz"); j.quiz.forEach(x => { const li = E("li", "", x.q); li.appendChild(E("small", "", "→ " + x.a)); ol.appendChild(li); }); say.appendChild(ol);
      b.txt.hidden = true;
      const tk = E("button", "", "➕ " + t("Into the game corner") + " (" + j.quiz.length + ")"); tk.type = "button"; tk.disabled = !!j.taken;
      tk.onclick = async () => { tk.disabled = true; const r = await api("/api/ki/quiz", {id: j.id}); tk.textContent = r.ok ? "✓ " + r.n + " " + t("questions in the game corner") : "⚠ " + r.error; if (!r.ok) tk.disabled = false; };
      const ac = E("div", "bkp-act"); ac.appendChild(tk); say.appendChild(ac);
    } else if (j.mode === "quiz" && j.state === "done") { b.err.hidden = false; b.err.textContent = "⚠ " + t("No usable questions - try again."); }
    if (j.image) say.appendChild(E("div", "bkp-src", "📷 " + t("one camera picture was sent to the cloud")));
    if (j.note) say.appendChild(E("div", "bkp-src bkp-note", "ℹ️ " + j.note));
    window.MWBK.hooks.forEach(f => { try { f("done", b, j); } catch (e) {} });
    if (!b.text) return;
    const act = E("div", "bkp-act"), rd = E("button", "sec", "🔊 " + t("Read aloud")); rd.type = "button"; rd.onclick = () => sayBrowser(j.id, rd); act.appendChild(rd);
    if (S && S.talk) { const sp = E("button", "sec", "📢 " + t("On the loudspeaker")); sp.type = "button"; sp.onclick = async () => { const r = await api("/api/ki/say", {id: j.id, where: "pi"}); if (!r.ok) hint("⚠ " + r.error); }; act.appendChild(sp); }
    const cp = E("button", "sec", "📋 " + t("Copy")); cp.type = "button"; cp.onclick = () => { try { navigator.clipboard.writeText(b.text); cp.textContent = "✓ " + t("Copied"); } catch (e) {} }; act.appendChild(cp);
    say.appendChild(act);
    if ((b.voice || LS.get("mw-bk-read", "0") === "1") && j.state === "done") sayBrowser(j.id, rd, true);
  }
  async function follow(b) {
    const j = await get("/api/ki/job/" + b.job + "?from=" + b.n);
    const v = j && j.job;
    if (!v) { b.err.hidden = false; b.err.textContent = "⚠ " + t("No connection to MoveEye."); return; }
    if (v.full) { b.text = v.text; b.n = v.n; } else if (v.text) { b.text += v.text; b.n = v.n; }
    const live = ["wait", "think", "write"].includes(v.state);
    b.wait.className = "bkp-wait" + (v.held ? " warn" : "");
    b.wait.textContent = v.held ? "⏸ " + v.held : v.state === "wait" ? (v.queue ? t("waiting - questions before you:") + " " + v.queue : t("Blinki wakes up …")) : v.state === "think" && !b.text ? t("Blinki thinks …") : "";
    if (BK) BK.mood(b.f, v.held ? "normal" : v.state === "write" ? "point" : "think");
    render(b.txt, b.text, live && !!b.text);
    if (live) { setTimeout(() => follow(b), 400); return; }
    b.wait.textContent = ""; last = [b.q || "", b.text]; finish(b, v); $i("bk-go").disabled = false; cur = null;
  }
  let cur = null;
  async function ask(q, extra) {
    q = String(q || "").trim(); if (!q && !["fehler", "geschichte", "natur", "quiz"].includes(mode)) return;
    extra = Object.assign({}, extra || {});
    if (mode === "geschichte") Object.assign(extra, {kid: OPT.kid, place: OPT.place});
    if (mode === "quiz") extra.n = OPT.n;
    if (mode === "natur" && OPT.img && S && S.cloud && S.cloud.on) {
      if (confirm(t("Send ONE picture of the camera to the cloud service now?") + "\n" + (S.cloud.name || ""))) extra.image_ok = true;
      OPT.img = false; const c = $i("bk-img"); if (c) c.checked = false; }
    if (cur) api("/api/ki/stop", {id: cur.job});
    $i("bk-go").disabled = true; $i("bk-q").value = ""; grow();
    const j = await api("/api/ki/ask", Object.assign({mode: mode, q: q, client: client, prev: last}, extra || {}));
    if (!j.ok) { $i("bk-go").disabled = false; const b = bubble("", q); b.wait.textContent = ""; b.err.hidden = false; b.err.textContent = "⚠ " + j.error; if (BK) BK.mood(b.f, "normal"); return; }
    const b = bubble(j.id, q || (j.job && j.job.q) || ""); b.q = q; b.voice = !!(extra && extra.voice); cur = b; follow(b);
    return b;
  }
  window.MWBK.ask = ask;
  const grow = () => { const a = $i("bk-q"); a.style.height = "auto"; a.style.height = Math.min(140, a.scrollHeight) + "px"; };
  $i("bk-q").addEventListener("input", grow);
  $i("bk-q").addEventListener("keydown", e => { if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); ask($i("bk-q").value); } });
  $i("bk-form").onsubmit = e => { e.preventDefault(); ask($i("bk-q").value); };
  window.MWBK.mode = () => mode;
  load();
})();
</script>
</body></html>
"""

# Vorlesen im Browser für /blinki und /claude (Besitzer 03.12.2026, iPhone: «Sprachausgabe am Handy geht gar nicht»): iOS Safari
# spielt Ton nur, wenn das Abspielen in einem Tippen beginnt – nach einem fetch ist das Tippen «weg». Darum EIN Audio-Element,
# das bei jedem Tippen (Senden, 🎙 loslassen, 🔊) mit einer kurzen Stille freigeschaltet wird; alle Stücke spielen danach darüber.
# Sperrt der Browser trotzdem («blocked»), zeigt die Seite «🔊 Antwort anhören» an der Nachricht statt still zu scheitern.
# Kann MoveEye keine Stimme machen (kein Piper, keine alte Stimme), liest die Stimme des Handys (speechSynthesis) den Text.
MW_VOICE_JS = r"""// MWVoice: one audio element, unlocked by a tap (iPhone / Safari), the phone's own voice as a fallback
window.MWVoice = window.MWVoice || (function () {
  const st = {unlocked: false, played: 0, blocked: 0, spoken: 0, ss: false};
  let AU = null, FIN = null, VOICES = [];
  const SILENT = (() => { const n = 1600, b = new Uint8Array(44 + n * 2), v = new DataView(b.buffer);   // 0.2 s of silence, 8 kHz, 16 bit
    const w = (o, s) => { for (let k = 0; k < s.length; k++) b[o + k] = s.charCodeAt(k); };
    w(0, "RIFF"); v.setUint32(4, 36 + n * 2, true); w(8, "WAVEfmt "); v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 1, true);
    v.setUint32(24, 8000, true); v.setUint32(28, 16000, true); v.setUint16(32, 2, true); v.setUint16(34, 16, true); w(36, "data"); v.setUint32(40, n * 2, true);
    let s = ""; for (let k = 0; k < b.length; k++) s += String.fromCharCode(b[k]); return "data:audio/wav;base64," + btoa(s); })();
  const el = () => { if (!AU) { AU = new Audio(); AU.preload = "auto"; AU.setAttribute("playsinline", ""); } return AU; };
  const SS = () => { try { return window.speechSynthesis && window.SpeechSynthesisUtterance ? window.speechSynthesis : null; } catch (e) { return null; } };
  const loadVoices = () => { try { const s = SS(); if (s) VOICES = s.getVoices() || []; } catch (e) {} };
  loadVoices(); try { const s = SS(); if (s && s.addEventListener) s.addEventListener("voiceschanged", loadVoices); } catch (e) {}
  // ---- Web Audio (Auftrag «Roboter-Stimme flüssiger», 08.12.2026): the pieces are fetched + decoded at once (ahead) and played one
  // after the other on ONE time line - no gap between the sentences; an analyser gives the real level of the voice (the mouth of the face)
  let CTX = null, AN = null, GN = null, TEND = 0, SRCS = [], CHAIN = Promise.resolve(), QG = 0, CUR = "", PEAK = 0.05, LV = null;
  function ctx() {
    if (!CTX) { const A = window.AudioContext || window.webkitAudioContext; if (!A) return null;
      try { CTX = new A(); AN = CTX.createAnalyser(); AN.fftSize = 1024; GN = CTX.createGain(); GN.connect(AN); AN.connect(CTX.destination); LV = new Uint8Array(AN.fftSize); }
      catch (e) { CTX = null; return null; } }
    if (CTX.state === "suspended") { try { const p = CTX.resume(); if (p && p.catch) p.catch(() => {}); } catch (e) {} }
    return CTX;
  }
  function waUnlock() {                                       // in a tap: the context runs from now on (iPhone: also with the ring switch off)
    try { if (navigator.audioSession && navigator.audioSession.type !== "playback") navigator.audioSession.type = "playback"; } catch (e) {}
    const c = ctx(); if (!c) return;
    try { const b = c.createBuffer(1, 1, 22050), s = c.createBufferSource(); s.buffer = b; s.connect(c.destination); s.start(0); } catch (e) {}
  }
  // older iPhones (no navigator.audioSession): Web Audio is silent with the ring switch off - there the audio element stays
  const IOS_OLD = /iPad|iPhone|iPod/.test(navigator.userAgent || "") && !navigator.audioSession;
  // a tempo of the profile other than 1: the audio element (keeps the pitch; Web Audio would make the voice higher)
  const waOk = () => !IOS_OLD && rate() === 1 && !!(CTX && CTX.state === "running");
  // one piece into the line: fetched + decoded at once, played right after the piece before -> "ok" | "blocked" | "error" | "stopped"
  function queue(url, text) {
    const c = ctx(), g = QG; if (!c) return Promise.resolve("error");
    const dec = fetch(url).then(r => { if (!r.ok) throw new Error("http " + r.status); return r.arrayBuffer(); })
      .then(b => new Promise((ok, no) => { const p = c.decodeAudioData(b, ok, no); if (p && p.then) p.then(ok, no); }));
    let done;
    const end = new Promise(r => { done = r; });
    const sched = CHAIN.then(() => dec).then(ab => {
      if (g !== QG) { done("stopped"); return; }
      if (c.state !== "running") { st.blocked++; done("blocked"); return; }
      const s = c.createBufferSource(), it = {s: s, done: done}; s.buffer = ab; s.connect(GN);
      const t0 = Math.max(c.currentTime + 0.02, TEND); TEND = t0 + ab.duration; SRCS.push(it);
      const tm = setTimeout(() => { if (g === QG) { CUR = String(text || ""); st.wa = true; } }, Math.max(0, (t0 - c.currentTime) * 1000));
      s.onended = () => { clearTimeout(tm); SRCS = SRCS.filter(x => x !== it); if (!SRCS.length) { st.wa = false; CUR = ""; } if (g === QG) st.played++; done(g === QG ? "ok" : "stopped"); };
      try { s.start(t0); } catch (e) { SRCS = SRCS.filter(x => x !== it); done("error"); }
    }, () => { done(g === QG ? "error" : "stopped"); });
    CHAIN = sched.catch(() => {});
    return end;
  }
  function level() {                                          // the real level of the voice 0..1 (null: nothing plays over Web Audio)
    if (!st.wa || !AN || !LV) return null;
    AN.getByteTimeDomainData(LV); let s = 0;
    for (let k = 0; k < LV.length; k++) { const x = (LV[k] - 128) / 128; s += x * x; }
    const r = Math.sqrt(s / LV.length); PEAK = Math.max(r, PEAK * 0.995, 0.02);
    return Math.min(1, r / PEAK * 1.2);
  }
  function waStop() { QG++; const ss = SRCS; SRCS = []; TEND = 0; CUR = ""; st.wa = false; CHAIN = Promise.resolve();
    ss.forEach(it => { try { it.s.onended = null; it.s.stop(); } catch (e) {} it.done("stopped"); }); }
  // call it synchronously in a tap / click / key handler: the element (and the phone's voice) may play later, after a fetch
  function unlock() {
    const a = el();
    if (!FIN && (a.paused || a.ended)) { try { a.src = SILENT; const p = a.play(); if (p && p.then) p.then(() => { st.unlocked = true; }, () => {}); else st.unlocked = true; } catch (e) {} }
    const s = SS(); if (s && !st.ss) { try { const u = new SpeechSynthesisUtterance(" "); u.volume = 0; s.speak(u); st.ss = true; } catch (e) {} }
    waUnlock();
  }
  ["touchend", "click", "keydown"].forEach(ev => document.addEventListener(ev, unlock, {capture: true, passive: true}));
  // play one piece -> "ok" | "blocked" (the browser wants a tap) | "error" | "stopped"
  function play(url) {
    const a = el(); stop();
    return new Promise(res => {
      const fin = FIN = v => { if (FIN !== fin) return; FIN = null; a.onended = a.onerror = null; if (v === "ok") st.played++; if (v === "blocked") st.blocked++; res(v); };
      a.onended = () => fin("ok"); a.onerror = () => fin("error");
      try { const r = rate(); a.defaultPlaybackRate = r; a.src = url; a.playbackRate = r; const p = a.play(); if (p && p.catch) p.catch(e => fin(e && e.name === "NotAllowedError" ? "blocked" : e && e.name === "AbortError" ? "stopped" : "error")); }
      catch (e) { fin(e && e.name === "NotAllowedError" ? "blocked" : "error"); }
    });
  }
  // the phone's own voice (when MoveEye has none) -> "ok" | "blocked" | "error" | "none"
  function speak(text, lang) {
    const s = SS(); if (!s || !text) return Promise.resolve("none");
    stop(); if (!VOICES.length) loadVoices();
    return new Promise(res => {
      const u = new SpeechSynthesisUtterance(String(text)), L = String(lang || "de").slice(0, 2).toLowerCase();
      u.lang = {de: "de-CH", fr: "fr-CH", it: "it-CH", rm: "de-CH", en: "en-GB"}[L] || L; u.rate = rate();
      const vo = VOICES.find(x => (x.lang || "").toLowerCase().replace("_", "-") === u.lang.toLowerCase()) || VOICES.find(x => (x.lang || "").toLowerCase().startsWith(L === "rm" ? "de" : L));
      if (vo) u.voice = vo;
      let t0 = Date.now();
      const fin = FIN = v => { if (FIN !== fin) return; FIN = null; if (v === "ok") st.spoken++; if (v === "blocked") st.blocked++; res(v); };
      u.onend = () => fin("ok"); u.onerror = e => fin(e && /not-allowed/.test(e.error || "") ? "blocked" : "error");
      try { s.speak(u); } catch (e) { fin("error"); return; }
      setTimeout(() => { if (FIN === fin && !s.speaking && !s.pending && Date.now() - t0 > 2900) fin("blocked"); }, 3000);   // Safari: nothing starts without a tap
    });
  }
  // speed of reading aloud (639zzzzk_claude_zzzzzzz_profile: «tempo» of the profile), 0.5-2.0, 1 = normal
  function rate() { const r = Number(API.rate); return r >= 0.5 && r <= 2 ? r : 1; }
  function stop() { const f = FIN; if (AU) { try { AU.pause(); } catch (e) {} } const s = SS(); if (s) { try { s.cancel(); } catch (e) {} } if (f) f("stopped"); waStop(); }
  const API = {unlock: unlock, play: play, speak: speak, stop: stop, st: st, canSpeak: () => !!SS(), rate: 1,
               queue: queue, wa: waOk, level: level, speaking: () => !!st.wa, text: () => CUR};
  return API;
})();
"""
