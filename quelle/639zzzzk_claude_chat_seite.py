#@ MoveEye – Teil 639zzzzk_claude_chat_seite: «Chatten mit Claude» – die Web-Seite /claude (ein Literal: werkzeuge/bauen.py legt es in die Zusatz-ZIP). Handy zuerst (390 px), am PC links die Gespräche. 📎 öffnet das Datei-Feld ohne Knopf daneben: mit Rucksack fragt 639zzzzr «Von diesem Gerät / Aus dem Rucksack». Markdown wird nur mit createElement / textContent gebaut (nie HTML aus der Antwort), Links nur http(s), keine fremden Bilder. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
CLAUDE_CHAT_PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="referrer" content="no-referrer">
<title>MoveEye - Claude</title>
<style>
/*BASECSS*/
main{padding:12px 14px 150px;max-width:1100px;margin:0 auto}
.cc-back{display:inline-flex;align-items:center;min-height:40px;text-decoration:none;color:var(--acc);font-weight:600}
.cc-top{display:flex;gap:10px;align-items:center;margin:2px 0 8px}
.cc-top h2{margin:0;font-size:21px;flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.cc-top button{flex:none;min-height:44px;min-width:44px;border-radius:12px;font-size:15px;padding:0 12px}
.cc-tools{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:0 0 10px;font-size:13px;color:var(--mut)}
.cc-tools label{display:flex;gap:6px;align-items:center;flex:1 1 200px;min-width:0}
.cc-tools input{flex:1;min-width:0;min-height:38px;font:inherit;font-size:14px;background:var(--field);color:var(--txt);border:1px solid var(--line);border-radius:10px;padding:4px 10px}
.cc-chip{display:inline-flex;align-items:center;gap:6px;border:1px solid var(--line);border-radius:999px;padding:3px 10px;max-width:100%;overflow-wrap:anywhere}
.cc-chip i{width:9px;height:9px;border-radius:50%;background:var(--blu);flex:none}.cc-chip.no i{background:var(--red)}
.cc-wrap{display:block}
.cc-side{display:none;border:1px solid var(--line);border-radius:16px;background:var(--panel);padding:8px;margin:0 0 12px}
.cc-side.open{display:block}
.cc-side h3{margin:4px 6px 8px;font-size:15px}
.cc-conv{display:flex;align-items:center;gap:4px;border-radius:10px}
.cc-conv.cur{background:var(--btn2);outline:2px solid var(--acc);outline-offset:-2px}
.cc-conv>button.cc-open{flex:1;min-width:0;text-align:left;background:none;border:0;color:var(--txt);font:inherit;padding:8px 8px;min-height:44px;cursor:pointer}
.cc-conv b{display:block;font-size:14px;font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.cc-conv small{display:block;font-size:12px;color:var(--mut)}
.cc-conv>button.sec{flex:none;width:40px;height:40px;padding:0;border-radius:10px;font-size:15px}
.cc-empty{color:var(--mut);font-size:14px;padding:6px 8px}
.cc-pdfrow{margin-top:10px;display:flex;flex-direction:column;gap:6px;align-items:flex-start}.cc-pdfrow button,#cc-pdf-go{min-height:44px;border-radius:12px;padding:0 14px;max-width:100%;white-space:normal}
.cc-card{border:1px solid var(--line);border-radius:16px;background:var(--panel);padding:14px;margin:0 0 12px}
.cc-card h3{margin:0 0 6px;font-size:16px}.cc-card p{margin:4px 0;color:var(--mut);font-size:14px}
.cc-card a.btn{display:inline-flex;align-items:center;min-height:42px;padding:6px 14px;border-radius:12px;text-decoration:none;font-weight:600;background:var(--acc);color:#fff;margin-top:8px}
.cc-chat{display:flex;flex-direction:column;gap:14px}
.cc-me{align-self:flex-end;max-width:88%;background:var(--acc);color:#fff;border-radius:18px 18px 6px 18px;padding:10px 14px;font-size:16px;overflow-wrap:anywhere;white-space:pre-wrap}
.cc-files{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px;white-space:normal}
.cc-files img{width:96px;height:96px;object-fit:cover;border-radius:10px;display:block;background:rgba(0,0,0,.2)}
.cc-file{display:inline-flex;align-items:center;gap:4px;font-size:13px;background:rgba(0,0,0,.18);border-radius:8px;padding:4px 8px;max-width:100%;overflow-wrap:anywhere}
.cc-ai{max-width:100%;min-width:0;font-size:16px;line-height:1.55;overflow-wrap:anywhere}
.cc-ai .cc-md>:first-child{margin-top:0}.cc-ai .cc-md>:last-child{margin-bottom:0}
.cc-md p{margin:0 0 10px;white-space:pre-wrap}.cc-md ul,.cc-md ol{margin:0 0 10px;padding-left:24px}.cc-md li{margin:2px 0}.cc-md li>ul,.cc-md li>ol{margin:2px 0}
.cc-md h3,.cc-md h4,.cc-md h5,.cc-md h6{margin:14px 0 6px;line-height:1.3}.cc-md h3{font-size:19px}.cc-md h4{font-size:17px}.cc-md h5,.cc-md h6{font-size:15px}
.cc-md blockquote{margin:0 0 10px;padding:2px 0 2px 12px;border-left:3px solid var(--line);color:var(--mut)}
.cc-md hr{border:0;border-top:1px solid var(--line);margin:12px 0}
.cc-md code{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:.9em;background:var(--btn2);border-radius:5px;padding:1px 5px}
.cc-md a{color:var(--acc)}
.cc-code{margin:0 0 10px;border:1px solid var(--line);border-radius:12px;overflow:hidden;background:rgba(0,0,0,.28)}
.cc-code-h{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:4px 6px 4px 12px;font-size:12px;color:var(--mut);border-bottom:1px solid var(--line)}
.cc-code-h button{min-height:32px;font-size:13px;padding:0 10px}
.cc-code pre{margin:0;padding:10px 12px;overflow-x:auto;font-size:13.5px;line-height:1.45}.cc-code pre code{background:none;padding:0;font-size:inherit;white-space:pre}
.cc-tbl{overflow-x:auto;margin:0 0 10px;max-width:100%}
.cc-tbl table{border-collapse:collapse;font-size:14px;min-width:60%}.cc-tbl th,.cc-tbl td{border:1px solid var(--line);padding:5px 9px;vertical-align:top;text-align:left}
.cc-tbl th{background:var(--btn2)}
.cc-cur::after{content:"▍";animation:cccur 1s steps(2) infinite;color:var(--acc)}@keyframes cccur{50%{opacity:0}}
.cc-wait{color:var(--mut);font-size:14px}.cc-err{color:var(--red);font-size:14px;margin-top:6px;overflow-wrap:anywhere}.cc-note{color:var(--mut);font-size:13px;margin-top:6px}
.cc-act{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-top:8px;font-size:12px;color:var(--mut)}.cc-act button{min-height:34px;font-size:13px;padding:0 10px}
.cc-intro{color:var(--mut);font-size:14px;line-height:1.5}
.cc-in{position:fixed;left:0;right:0;bottom:0;z-index:20;background:var(--hdr);-webkit-backdrop-filter:blur(14px);backdrop-filter:blur(14px);border-top:1px solid var(--line);
  padding:8px 12px calc(8px + env(safe-area-inset-bottom))}
.cc-in-w{max-width:1100px;margin:0 auto}
.cc-att{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 6px}.cc-att:empty{display:none}
.cc-att span{display:inline-flex;align-items:center;gap:6px;font-size:13px;border:1px solid var(--line);border-radius:10px;padding:3px 4px 3px 8px;max-width:100%;overflow-wrap:anywhere;background:var(--panel)}
.cc-att img{width:32px;height:32px;object-fit:cover;border-radius:6px}.cc-att button{min-height:30px;width:30px;padding:0;border-radius:8px}
.cc-hint{font-size:13px;color:var(--red);margin:0 0 6px}.cc-hint:empty{display:none}
.cc-in form{display:flex;gap:8px;align-items:flex-end}
.cc-in textarea{flex:1;min-width:0;resize:none;font:inherit;font-size:16px;min-height:48px;max-height:180px;border-radius:24px;padding:12px 16px;background:var(--field);color:var(--txt);border:1px solid var(--line)}
.cc-in button{flex:none;width:48px;height:48px;border-radius:50%;font-size:20px;padding:0;display:grid;place-items:center}
.cc-in #cc-go.stop{background:var(--red);color:#fff}
.cc-in #cc-mic{touch-action:none;-webkit-user-select:none;user-select:none}.cc-in #cc-mic.rec{background:var(--red);color:#fff;animation:ccrec 1s infinite}
@keyframes ccrec{50%{opacity:.6}}
.cc-tools select{min-height:38px;font:inherit;font-size:14px;background:var(--field);color:var(--txt);border:1px solid var(--line);border-radius:10px;padding:4px 8px;max-width:100%}
.cc-tools .cc-rd{flex:0 1 auto}
.cc-in #cc-hush{width:auto;height:auto;min-height:36px;border-radius:12px;font-size:14px;padding:4px 12px;margin:0 0 6px;display:inline-flex;align-items:center}
.cc-in #cc-hush[hidden]{display:none}
.cc-vc{padding:0}.cc-vc>summary{cursor:pointer;list-style:none;padding:12px 14px;font-weight:600;display:flex;gap:8px;align-items:center;min-height:44px}
.cc-vc>summary::-webkit-details-marker{display:none}.cc-vc>summary .ar{margin-left:auto;color:var(--mut)}.cc-vc[open]>summary .ar{transform:rotate(90deg)}
.cc-vc .in{padding:0 14px 14px}.cc-vc .row{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:8px}
.cc-vc .row button{min-height:42px;border-radius:12px;padding:0 14px;font-size:15px}.cc-vc input{width:90px;min-height:38px;font:inherit;background:var(--field);color:var(--txt);border:1px solid var(--line);border-radius:10px;padding:4px 8px}
.cc-vc .st{font-size:14px;margin:4px 0}.cc-vc.on{border-color:var(--blu)}
.cc-tools .cc-cx{flex:0 1 auto;cursor:pointer}.cc-tools .cc-cx input{flex:none;width:20px;height:20px;min-height:0;margin:0}.cc-cx.off{opacity:.5}
.cc-vc .tg{display:flex;gap:8px;align-items:flex-start;margin:8px 0 2px;font-size:15px;cursor:pointer}.cc-vc .tg input{width:22px;height:22px;min-height:0;flex:none;margin:0}
.cc-vc .mut{color:var(--mut);font-size:13px;margin:2px 0 6px 30px}.cc-vc a{color:var(--acc)}
.cc-acts{display:flex;flex-direction:column;gap:6px;margin:0 0 8px}
.cc-x{border:1px solid var(--line);border-radius:10px;background:var(--panel)}.cc-x>summary{cursor:pointer;padding:7px 10px;font-size:13px;color:var(--mut);min-height:34px}
.cc-x .cc-xl{font-size:12px;color:var(--mut);padding:4px 10px 0}.cc-x pre{margin:2px 10px 8px;padding:8px 10px;overflow-x:auto;font-size:12.5px;background:rgba(0,0,0,.28);border-radius:8px;max-height:320px}
.cc-x pre.err{color:var(--red)}.cc-xf{font-size:13px;color:var(--mut);overflow-wrap:anywhere}.cc-xf.bad{color:var(--red)}.cc-xf a{color:var(--acc);font-weight:600}
@media(min-width:900px){
  main{padding-top:18px}
  .cc-wrap{display:grid;grid-template-columns:270px minmax(0,1fr);gap:16px;align-items:start}
  .cc-side{display:block;max-height:70vh;overflow:auto;margin:0}
  #cc-list-btn{display:none}
  .cc-in-w{padding-left:286px}
  .cc-me,.cc-ai{font-size:15px}
}
</style></head><body>
<header>
  <h1>MoveEye</h1>
  <!--NAV-->
  <span class="hdr-ctl">
    <button class="sec" id="btn-theme" onclick="toggleTheme()">&#9728;</button>
    <button class="sec" id="btn-lang" onclick="toggleLang()">DE</button>
  </span>
</header>
<main>
  <a class="cc-back" href="/more" id="cc-back">‹ More</a>
  <div class="cc-top">
    <button type="button" class="sec" id="cc-list-btn" aria-expanded="false">☰</button>
    <h2 id="cc-title">Chat with Claude</h2>
    <button type="button" class="sec" id="cc-new">＋</button>
  </div>
  <div class="cc-tools"><label>🧠 <span id="cc-model-l">Model</span><input id="cc-model" list="cc-models" autocomplete="off" spellcheck="false" maxlength="80"></label>
    <datalist id="cc-models"></datalist><label class="cc-rd">🔊 <select id="cc-read"><option value="off">off</option><option value="phone">Phone</option><option value="pi">MoveEye loudspeaker</option></select></label><label class="cc-cx" id="cc-cx"><input type="checkbox" id="cc-code"><span id="cc-code-l">🧪 Run code</span></label><span class="cc-chip" id="cc-chip"><i></i><span id="cc-chip-t">…</span></span></div>
  <div class="cc-wrap">
    <aside class="cc-side" id="cc-side"><h3 id="cc-side-t">Conversations</h3><div id="cc-list"></div></aside>
    <div style="min-width:0">
      <section class="cc-card" id="cc-pdf" hidden><p id="cc-pdf-p"></p><p class="mut" id="cc-pdf-n"></p><button type="button" id="cc-pdf-go"></button></section>
      <section class="cc-card" id="cc-nocloud" hidden><h3 id="cc-nc-t"></h3><p id="cc-nc-p"></p><a class="btn" href="/blinki" id="cc-nc-a"></a></section>
      <details class="cc-card cc-vc" id="cc-vc" data-mwb-skip hidden><summary><span id="cc-vc-t">🎙 Voice at the device</span><span class="ar">›</span></summary><div class="in"><p class="st" id="cc-vc-s"></p><p class="cc-intro" id="cc-vc-p"></p><div class="row"><button type="button" id="cc-vc-go"></button><label><span id="cc-vc-il">End after silence (s)</span> <input type="number" id="cc-vc-idle" min="20" max="600" step="10"></label></div></div></details>
      <details class="cc-card cc-vc" id="cc-tl" data-mwb-skip hidden><summary><span id="cc-tl-t">⚙️ Tools</span><span class="ar">›</span></summary><div class="in" id="cc-tl-in"></div></details>
      <section class="cc-card" id="cc-intro"><p class="cc-intro" id="cc-intro-p"></p><p class="cc-intro" id="cc-intro-q"></p></section>
      <div class="cc-chat" id="cc-chat" aria-live="polite"></div>
    </div>
  </div>
</main>
<div class="cc-in"><div class="cc-in-w"><button type="button" class="sec" id="cc-hush" hidden>🔇 Stop reading</button><div class="cc-hint" id="cc-hint"></div><div class="cc-att" id="cc-att"></div>
  <form id="cc-form"><button type="button" class="sec" id="cc-clip">📎</button><button type="button" class="sec" id="cc-mic" hidden>🎙</button><textarea id="cc-q" rows="1" maxlength="20000" enterkeyhint="send"></textarea>
    <button type="submit" id="cc-go">➤</button></form>
  <input type="file" id="cc-file" multiple hidden accept="image/jpeg,image/png,image/gif,image/webp,text/*,.txt,.md,.csv,.json,.log,.xml,.yaml,.yml,.ini,.toml,.conf,.cfg,.py,.js,.ts,.html,.css,.sh,.gd,.gpx,.kml,.sql,.tsv"></div></div>
<script>
/*COMMON*/
/*CCHATDE*/
(async function () {
  try { await initAppearance(); } catch (e) {}
  const $i = id => document.getElementById(id);
  const E = (tag, cls, txt) => { const x = document.createElement(tag); if (cls) x.className = cls; if (txt != null) x.textContent = txt; return x; };
  const L = () => { try { return LANG || "de"; } catch (e) { return "de"; } };
  const LS = {get: (k, d) => { try { const v = localStorage.getItem(k); return v == null ? d : v; } catch (e) { return d; } },
              set: (k, v) => { try { localStorage.setItem(k, v); } catch (e) {} }};
  const api = async (path, b) => { try { const r = await fetch(path, {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(Object.assign({lang: L()}, b || {}))});
    const j = await r.json(); return j && typeof j === "object" ? j : {ok: false, error: t("No connection to MoveEye.")}; } catch (e) { return {ok: false, error: t("No connection to MoveEye.")}; } };
  const get = async path => { try { const r = await fetch(path, {cache: "no-store"}); return await r.json(); } catch (e) { return null; } };
  let S = null, cid = LS.get("mw-cc-cur", ""), conv = null, cur = null, ATT = [];
  document.title = "MoveEye – " + t("Chat with Claude");
  // ---- Markdown: built from elements and text only (never HTML of the answer); links only http(s); no pictures from elsewhere ----
  const RXI = /(`+)([^`][\s\S]*?)\1|\[([^\]\n]+)\]\(((?:[^()\s]|\([^()\s]*\))+)(?:\s+"[^"]*")?\)|\*\*([^\n]+?)\*\*|(~~)([^\n]+?)~~|\*([^*\s\n](?:[^*\n]*?[^*\s\n])?)\*|(https?:\/\/[^\s<>()\]]+[^\s<>()\].,;:!?'"])/;
  function link(el, href, txt) { if (!/^https?:\/\//i.test(href)) { inline(el, txt); return; }
    const a = E("a"); a.href = href; a.target = "_blank"; a.rel = "noopener noreferrer nofollow"; inline(a, txt); el.appendChild(a); }
  function inline(el, s) {
    s = String(s || ""); let n = 0;
    while (s && n++ < 4000) {
      const m = RXI.exec(s); if (!m) { el.appendChild(document.createTextNode(s)); break; }
      if (m.index) el.appendChild(document.createTextNode(s.slice(0, m.index)));
      if (m[1]) el.appendChild(E("code", "", m[2].replace(/^ (.*) $/, "$1")));
      else if (m[3] != null) link(el, m[4], m[3]);
      else if (m[5] != null) { const b = E("strong"); inline(b, m[5]); el.appendChild(b); }
      else if (m[7] != null) { const d = E("del"); inline(d, m[7]); el.appendChild(d); }
      else if (m[8] != null) { const i = E("em"); inline(i, m[8]); el.appendChild(i); }
      else if (m[9]) link(el, m[9], m[9]);
      s = s.slice(m.index + m[0].length);
    }
  }
  function copyText(txt, btn) {
    const done = () => { if (btn) { const o = btn.dataset.t || btn.textContent; btn.dataset.t = o; btn.textContent = "✓ " + t("Copied"); setTimeout(() => { btn.textContent = o; }, 1500); } };
    const old = () => { const ta = E("textarea"); ta.value = txt; ta.setAttribute("readonly", ""); ta.style.position = "fixed"; ta.style.top = "-1000px"; document.body.appendChild(ta);
      ta.select(); try { document.execCommand("copy"); done(); } catch (e) {} ta.remove(); };
    if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(txt).then(done, old); else old();
  }
  function codeBlock(code, lang) {
    const w = E("div", "cc-code"), h = E("div", "cc-code-h"), b = E("button", "sec", "📋 " + t("Copy")), pre = E("pre");
    b.type = "button"; b.onclick = () => copyText(code, b); h.append(E("span", "", lang || t("code")), b);
    pre.appendChild(E("code", "", code)); w.append(h, pre); return w;
  }
  const SEP = /^\s*\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?\s*$/;
  const cells = l => { let s = l.trim(); if (s.startsWith("|")) s = s.slice(1); if (s.endsWith("|")) s = s.slice(0, -1); return s.split("|").map(x => x.trim()); };
  function table(lines) {
    const al = cells(lines[1]).map(c => /^:-+:$/.test(c) ? "center" : /-:$/.test(c) ? "right" : "");
    const w = E("div", "cc-tbl"), tb = E("table"), th = E("thead"), tr0 = E("tr"); w.appendChild(tb); tb.appendChild(th); th.appendChild(tr0);
    cells(lines[0]).forEach((c, k) => { const x = E("th"); if (al[k]) x.style.textAlign = al[k]; inline(x, c); tr0.appendChild(x); });
    const bd = E("tbody"); tb.appendChild(bd);
    lines.slice(2).forEach(l => { const r = E("tr"); cells(l).forEach((c, k) => { const x = E("td"); if (al[k]) x.style.textAlign = al[k]; inline(x, c); r.appendChild(x); }); bd.appendChild(r); });
    return w;
  }
  function md(box, src) {
    box.textContent = "";
    const lines = String(src || "").replace(/\r\n?/g, "\n").split("\n"); let i = 0, para = [], stack = [];
    const flush = () => { if (para.length) { const p = E("p"); inline(p, para.join("\n")); box.appendChild(p); para = []; } };
    const endList = () => { stack = []; };
    while (i < lines.length) {
      const l = lines[i]; let m;
      if ((m = l.match(/^\s*(`{3,}|~{3,})\s*([^`\s]*)\s*$/))) {
        flush(); endList(); const f = m[1], code = []; i++;
        while (i < lines.length && !new RegExp("^\\s*" + (f[0] === "`" ? "`" : "~") + "{" + f.length + ",}\\s*$").test(lines[i])) code.push(lines[i++]);
        i++; box.appendChild(codeBlock(code.join("\n"), m[2])); continue;
      }
      if (!l.trim()) { flush(); i++; if (stack.length && !(lines[i] || "").match(/^\s*([-*+]|\d{1,3}[.)])\s+/)) endList(); continue; }
      if ((m = l.match(/^\s{0,3}(#{1,6})\s+(.*?)\s*#*\s*$/))) { flush(); endList(); const h = E("h" + Math.min(6, m[1].length + 2)); inline(h, m[2]); box.appendChild(h); i++; continue; }
      if (/^\s{0,3}([-*_])(\s*\1){2,}\s*$/.test(l) && !para.length) { endList(); box.appendChild(E("hr")); i++; continue; }
      if (/^\s{0,3}>/.test(l)) { flush(); endList(); const q = []; while (i < lines.length && /^\s{0,3}>/.test(lines[i])) q.push(lines[i++].replace(/^\s{0,3}>\s?/, ""));
        const b = E("blockquote"); md(b, q.join("\n")); box.appendChild(b); continue; }
      if (l.includes("|") && i + 1 < lines.length && SEP.test(lines[i + 1]) && lines[i + 1].includes("-")) {
        flush(); endList(); const tl = [l, lines[i + 1]]; i += 2; while (i < lines.length && lines[i].includes("|") && lines[i].trim()) tl.push(lines[i++]);
        box.appendChild(table(tl)); continue; }
      if ((m = l.match(/^(\s*)([-*+]|\d{1,3}[.)])\s+(.*)$/))) {
        flush(); const ind = m[1].replace(/\t/g, "    ").length, tag = /\d/.test(m[2]) ? "ol" : "ul";
        while (stack.length && stack[stack.length - 1].ind > ind) stack.pop();
        let top = stack[stack.length - 1];
        if (!top || ind > top.ind || top.el.tagName.toLowerCase() !== tag) {
          const ls = E(tag); if (tag === "ol" && parseInt(m[2], 10) > 1) ls.start = parseInt(m[2], 10);
          if (top && ind > top.ind && top.el.lastElementChild) top.el.lastElementChild.appendChild(ls); else { if (top && ind <= top.ind) stack.pop(); box.appendChild(ls); }
          top = {ind: ind, el: ls}; stack.push(top);
        }
        const li = E("li"); inline(li, m[3]); top.el.appendChild(li); i++; continue;
      }
      if (stack.length && /^\s{2,}\S/.test(l)) { const li = stack[stack.length - 1].el.lastElementChild; if (li) { li.appendChild(E("br")); inline(li, l.trim()); } i++; continue; }
      endList(); para.push(l); i++;
    }
    flush();
  }
  window.MWCC = {md: md};                                   // the test renders tricky Markdown with it
  // ---- the page ----------------------------------------------------------------------------------------------------------------
  const hint = s => { $i("cc-hint").textContent = s || ""; };
  function labels() {
    $i("cc-back").textContent = "‹ " + t("More"); $i("cc-side-t").textContent = t("Conversations"); $i("cc-model-l").textContent = t("Model");
    $i("cc-list-btn").title = t("Conversations"); $i("cc-list-btn").setAttribute("aria-label", t("Conversations"));
    $i("cc-new").title = t("New conversation"); $i("cc-new").setAttribute("aria-label", t("New conversation"));
    $i("cc-clip").title = t("Attach a picture or a text file"); $i("cc-clip").setAttribute("aria-label", t("Attach a picture or a text file"));
    $i("cc-q").placeholder = t("Message to Claude …"); goBtn();
    $i("cc-intro-p").textContent = t("Ask anything – Claude answers in detail. Only what you write and attach goes to the cloud service: no data of MoveEye, no camera picture.");
    $i("cc-intro-q").textContent = t("Stored only on this device. Claude cannot switch anything in MoveEye.");
    $i("cc-nc-t").textContent = "☁ " + t("No cloud service set up");
    $i("cc-nc-p").textContent = t("The chat uses the cloud service of Blinki (address, key, format). Enter them under «Ask Blinki» → ⚙️ Blinki settings → Cloud.");
    $i("cc-nc-a").textContent = t("Open «Ask Blinki»") + " ›";
    const rd = $i("cc-read"); [["off", t("off")], ["phone", t("Phone")], ["pi", t("MoveEye loudspeaker")]].forEach(([v, x], k) => { rd.options[k].textContent = x; });
    rd.title = t("Read the answer aloud"); rd.setAttribute("aria-label", t("Read the answer aloud")); rd.value = LS.get("mw-cc-read", "off");
    $i("cc-mic").title = t("Hold to speak"); $i("cc-mic").setAttribute("aria-label", t("Hold to speak")); $i("cc-hush").textContent = "🔇 " + t("Stop reading");
    $i("cc-vc-t").textContent = "🎙 " + t("Voice at the device"); $i("cc-vc-il").textContent = t("End after silence (s)");
    $i("cc-vc-p").textContent = t("Start with the QR card «Conversation with Claude» or here. MoveEye listens, Claude answers from the loudspeaker, then MoveEye listens again. End: silence, «Bye Claude» or the button. Stop speaking: button «Acknowledge alarm» or clap twice.");
  }
  function goBtn() { const b = $i("cc-go"), run = !!cur; b.textContent = run ? "⏹" : "➤"; b.classList.toggle("stop", run);
    b.title = run ? t("Stop") : t("Send"); b.setAttribute("aria-label", b.title); }
  function chip() {
    const c = S.cloud || {}, ch = $i("cc-chip"); ch.className = "cc-chip" + (c.ready ? "" : " no");
    $i("cc-chip-t").textContent = c.ready ? "☁ " + t("Sent to") + " " + (c.name || t("Cloud")) : t("No cloud service set up");
    $i("cc-nocloud").hidden = !!c.ready; $i("cc-q").disabled = !c.ready; $i("cc-clip").disabled = !c.ready;
    const dl = $i("cc-models"); dl.textContent = ""; (S.models || []).forEach(m => { const o = E("option"); o.value = m; dl.appendChild(o); });
    voice(); tools();
  }
  const when = ts => { if (!ts) return ""; const d = new Date(ts * 1000), n = new Date(), p = x => String(x).padStart(2, "0");
    return (d.toDateString() === n.toDateString() ? "" : p(d.getDate()) + "." + p(d.getMonth() + 1) + ". ") + p(d.getHours()) + ":" + p(d.getMinutes()); };
  function list() {
    const box = $i("cc-list"); box.textContent = "";
    if (!(S.convs || []).length) { box.appendChild(E("div", "cc-empty", t("No conversations yet."))); return; }
    S.convs.forEach(c => {
      const row = E("div", "cc-conv" + (c.id === cid ? " cur" : "")), o = E("button", "cc-open"); o.type = "button"; row.dataset.id = c.id;
      o.append(E("b", "", c.title || "…"), E("small", "", when(c.t) + (c.model ? " · " + c.model : "")));
      o.onclick = () => { openConv(c.id); if (innerWidth < 900) side(false); };
      const rn = E("button", "sec", "✏️"), del = E("button", "sec", "🗑"); rn.type = del.type = "button";
      rn.title = t("Rename"); rn.setAttribute("aria-label", t("Rename") + ": " + (c.title || "")); del.title = t("Delete"); del.setAttribute("aria-label", t("Delete") + ": " + (c.title || ""));
      rn.onclick = async () => { const v = prompt(t("New name of the conversation:"), c.title || ""); if (v == null || !v.trim()) return;
        const j = await api("/api/claude/conv", {action: "rename", id: c.id, title: v}); if (!j.ok) alert(j.error); else { S.convs = j.convs; list(); if (c.id === cid) $i("cc-title").textContent = v.trim(); } };
      del.onclick = async () => { if (!confirm(t("Delete this conversation? It cannot be undone.") + "\n«" + (c.title || "…") + "»")) return;
        const j = await api("/api/claude/conv", {action: "delete", id: c.id}); if (!j.ok) { alert(j.error); return; } S.convs = j.convs;
        if (c.id === cid) { if (cur) cur.gone = true; cur = null; goBtn(); fresh(); } list(); };
      row.append(o, rn, del); box.appendChild(row);
    });
  }
  function side(open) { const s = $i("cc-side"); s.classList.toggle("open", open); $i("cc-list-btn").setAttribute("aria-expanded", open ? "true" : "false"); }
  $i("cc-list-btn").onclick = () => side(!$i("cc-side").classList.contains("open"));
  function fresh() { cid = ""; conv = null; LS.set("mw-cc-cur", ""); $i("cc-chat").textContent = ""; $i("cc-intro").hidden = false;
    $i("cc-title").textContent = t("Chat with Claude"); $i("cc-model").value = LS.get("mw-cc-model", "") || (S && S.model) || ""; if (S) list(); }
  $i("cc-new").onclick = () => { if (cur) stop(); fresh(); side(false); $i("cc-q").focus(); };
  async function openConv(id) {
    const j = await api("/api/claude/conv", {action: "get", id: id});
    if (!j.ok) { if (id === cid) fresh(); return; }
    if (cur && cur.cid !== id) cur.gone = true;
    conv = j.conv; cid = conv.id; LS.set("mw-cc-cur", cid); $i("cc-title").textContent = conv.title || t("Chat with Claude");
    $i("cc-model").value = conv.model || (S && S.model) || ""; const box = $i("cc-chat"); box.textContent = ""; $i("cc-intro").hidden = true;
    let q = null;
    conv.msgs.forEach((m, mi) => { if (m.role === "user") { q = m; meBubble(m.text, m.files); } else { const b = aiBubble(); b.text = m.text; b.mi = mi; finish(b, {state: m.stopped ? "stopped" : m.err ? "error" : "done", err: m.err, cut: m.cut, model: m.model, acts: m.acts}); } });
    if (conv.job) { const b = aiBubble(); b.job = conv.job; b.cid = cid; cur = b; goBtn(); follow(b); }
    list(); box.lastElementChild && box.lastElementChild.scrollIntoView({block: "end"});
  }
  function meBubble(text, files) {
    const me = E("div", "cc-me", text || ""); if ((files || []).length) { const f = E("div", "cc-files");
      files.forEach(x => { if (x.kind === "image" && x.thumb) { const im = E("img"); im.alt = x.name; im.src = "data:image/jpeg;base64," + x.thumb; f.appendChild(im); }
        else f.appendChild(E("span", "cc-file", (x.kind === "image" ? "🖼 " : "📄 ") + x.name + (x.size ? " · " + Math.max(1, Math.round(x.size / 1024)) + " KB" : ""))); });
      me.appendChild(f); }
    $i("cc-chat").appendChild(me); $i("cc-intro").hidden = true; return me;
  }
  function aiBubble() {
    const it = E("div", "cc-ai"), wait = E("div", "cc-wait"), txt = E("div", "cc-md"), err = E("div", "cc-err"); err.hidden = true;
    it.append(wait, txt, err); $i("cc-chat").appendChild(it); return {it: it, wait: wait, txt: txt, err: err, text: "", n: 0, job: ""};
  }
  function actsBox(b, list) {
    list = list || []; if (!list.length) return;
    if (!b.ab) { b.ab = E("div", "cc-acts"); b.it.insertBefore(b.ab, b.txt); }
    if (b.abn === list.length) return; b.abn = list.length; b.ab.textContent = "";
    const OP = {list: "listed", read: "read", write: "created", ask: "asks to overwrite (say the phrase)", upload: "loaded into the sandbox", saved: "saved"};
    list.forEach(a => {
      if (a.k === "code") {
        const d = E("details", "cc-x"); d.appendChild(E("summary", "", t("Code") + (a.tool ? " · " + a.tool : "") + (a.rc != null ? " · rc " + a.rc : "") + (a.err ? " · ⚠ " + t("Error") : "")));
        const pre = (lbl, txt, cls) => { if (!txt) return; d.appendChild(E("div", "cc-xl", lbl)); const p = E("pre", cls || ""); p.appendChild(E("code", "", txt)); d.appendChild(p); };
        pre(t("Code"), a.code); pre(t("Output"), a.out); pre(t("Error"), a.err, "err"); b.ab.appendChild(d);
      } else if (a.k === "file") {
        const r = E("div", "cc-xf" + (a.ok ? "" : " bad"));
        r.appendChild(document.createTextNode((a.ok ? "📁 " : "⚠ ") + "🤖 Claude/" + (a.path || "") + " · " + t(OP[a.op] || a.op) + (a.msg ? " · " + t(a.msg) : "")));
        if (a.link && /^\/tausch\/dl\/[0-9a-f]+$/.test(a.link)) { r.appendChild(document.createTextNode(" ")); const l = E("a", "", t("Open") + " ›"); l.href = a.link; r.appendChild(l); }
        b.ab.appendChild(r);
      } else if (a.k === "note") b.ab.appendChild(E("div", "cc-note", "ℹ️ " + t(a.msg || "")));
    });
  }
  function finish(b, v) {
    b.wait.textContent = ""; actsBox(b, v.acts); md(b.txt, b.text);
    if (v.err) { b.err.hidden = false; b.err.textContent = "⚠ " + v.err; }
    if (v.state === "stopped") { b.err.hidden = false; b.err.textContent = "⏹ " + t("stopped"); }
    if (v.cut) b.it.appendChild(E("div", "cc-note", "✂ " + t("The answer was cut off at the length limit.")));
    if (v.left) b.it.appendChild(E("div", "cc-note", "ℹ️ " + t("Earlier parts of this conversation were not sent (too long).")));
    if (!b.text) return;
    const act = E("div", "cc-act"), cp = E("button", "sec", "📋 " + t("Copy")); cp.type = "button"; cp.onclick = () => copyText(b.text, cp); act.appendChild(cp);
    const rb = E("button", "sec cc-say", "🔊 " + t("Read aloud")); rb.type = "button"; rb.onclick = () => { unlock(); readOut(b.mi != null ? {cid: cid, mi: b.mi} : {job: b.job}, true); }; act.appendChild(rb);
    if (v.model) act.appendChild(E("span", "", "🧠 " + v.model)); b.it.appendChild(act);
  }
  let rT = 0;
  async function follow(b) {
    if (b.gone) return;
    const j = await get("/api/claude/job?id=" + encodeURIComponent(b.job) + "&from=" + b.n + "&lang=" + L());
    if (b.gone) return;
    const v = j && j.job;
    if (!v) { b.wait.textContent = ""; b.err.hidden = false; b.err.textContent = "⚠ " + ((j && j.error) || t("No connection to MoveEye.")); if (cur === b) { cur = null; goBtn(); } return; }
    if (v.text) { b.text += v.text; b.n = v.n; }
    actsBox(b, v.acts);
    const live = v.state === "think" || v.state === "write";
    if (live) { b.wait.textContent = b.text ? "" : t("Claude writes …");
      if (Date.now() - rT > 250 || !b.txt.childNodes.length) { rT = Date.now(); const near = innerHeight + scrollY >= document.documentElement.scrollHeight - 220; md(b.txt, b.text);
        if (near) scrollTo(0, document.documentElement.scrollHeight); const last = b.txt.lastElementChild; if (last) (last.lastElementChild && last.tagName !== "DIV" ? last.lastElementChild : last).classList.add("cc-cur"); }
      setTimeout(() => follow(b), 300); return; }
    finish(b, v); if (cur === b) { cur = null; goBtn(); }
    const st = await get("/api/claude/state?lang=" + L()); if (st && st.state) { S = st.state; chip(); list(); }
  }
  function stop() { if (cur) { api("/api/claude/stop", {id: cur.job}); } }
  // ---- attachments: pictures made smaller in the browser (at most 1568 px, JPEG), text files as they are -------------------
  const IMG = /^image\/(jpeg|png|gif|webp)$/;
  const b64 = buf => { let s = ""; const a = new Uint8Array(buf); for (let k = 0; k < a.length; k += 0x8000) s += String.fromCharCode.apply(null, a.subarray(k, k + 0x8000)); return btoa(s); };
  function shrink(file) {
    return new Promise((res, rej) => { const u = URL.createObjectURL(file), im = new Image();
      im.onload = () => { const k = Math.min(1, 1568 / Math.max(im.naturalWidth, im.naturalHeight)), w = Math.max(1, Math.round(im.naturalWidth * k)), h = Math.max(1, Math.round(im.naturalHeight * k));
        const c = document.createElement("canvas"); c.width = w; c.height = h; const g = c.getContext("2d"); g.fillStyle = "#fff"; g.fillRect(0, 0, w, h); g.drawImage(im, 0, 0, w, h);
        URL.revokeObjectURL(u); let q = 0.85, d = c.toDataURL("image/jpeg", q); while (d.length > 3.9e6 && q > 0.4) { q -= 0.15; d = c.toDataURL("image/jpeg", q); }
        res({name: file.name.replace(/\.[^.]+$/, "") + ".jpg", type: "image/jpeg", data: d.split(",")[1], thumb: d}); };
      im.onerror = () => { URL.revokeObjectURL(u); rej(new Error(t("The picture could not be read."))); }; im.src = u; });
  }
  async function addFiles(fl) {
    hint("");
    for (const f of fl) {
      if (ATT.length >= ((S && S.limits.files) || 4)) { hint(t("At most 4 attachments per message.")); break; }
      try {
        if (IMG.test(f.type)) ATT.push(await shrink(f));
        else { if (f.size > ((S && S.limits.txt_kb) || 100) * 1024) { hint(t("A text file may have at most 100 KB.") + " (" + f.name + ")"); continue; }
          ATT.push({name: f.name, type: f.type || "text/plain", data: b64(await f.arrayBuffer())}); }
      } catch (e) { hint((e && e.message) || t("This file type is not supported (pictures and text files only).")); }
    }
    att();
  }
  function att() {
    const box = $i("cc-att"); box.textContent = "";
    ATT.forEach((a, k) => { const s = E("span"); if (a.thumb) { const im = E("img"); im.alt = ""; im.src = a.thumb; s.appendChild(im); } else s.appendChild(document.createTextNode("📄"));
      s.appendChild(document.createTextNode(a.name)); const x = E("button", "sec", "✕"); x.type = "button"; x.title = t("Remove"); x.setAttribute("aria-label", t("Remove") + ": " + a.name);
      x.onclick = () => { ATT.splice(k, 1); att(); }; s.appendChild(x); box.appendChild(s); });
  }
  $i("cc-clip").onclick = () => $i("cc-file").click();
  $i("cc-file").onchange = e => { addFiles([...e.target.files]); e.target.value = ""; };
  // ---- send ------------------------------------------------------------------------------------------------------------------
  async function send(voiceQ) {
    if (cur) { stop(); sayStop(); return; }
    unlock();
    const q = $i("cc-q").value.trim(); if (!q && !ATT.length) return;
    const files = ATT.slice(), model = $i("cc-model").value.trim();
    hint(""); $i("cc-go").disabled = true;
    const j = await api("/api/claude/ask", {cid: cid, q: q, model: model, voice: !!voiceQ, files: files.map(a => ({name: a.name, type: a.type, data: a.data}))});
    $i("cc-go").disabled = false;
    if (!j.ok) { hint("⚠ " + j.error); return; }
    if (model) LS.set("mw-cc-model", model);
    $i("cc-q").value = ""; grow(); ATT = []; att();
    if (j.cid !== cid) { cid = j.cid; LS.set("mw-cc-cur", cid); $i("cc-chat").textContent = ""; $i("cc-title").textContent = ((j.convs || []).find(c => c.id === cid) || {}).title || t("Chat with Claude"); }
    S.convs = j.convs || S.convs; list();
    meBubble(q, files.map(a => ({name: a.name, kind: a.thumb ? "image" : "text", size: Math.round(a.data.length * 3 / 4), thumb: a.thumb ? a.thumb.split(",")[1] : ""})));
    const b = aiBubble(); b.job = j.job.id; b.cid = cid; b.wait.textContent = t("Claude writes …"); cur = b; goBtn();
    b.it.scrollIntoView({block: "end", behavior: "smooth"}); follow(b);
    if (LS.get("mw-cc-read", "off") !== "off") readOut({job: b.job}, false);
  }
  $i("cc-model").onchange = async () => { const m = $i("cc-model").value.trim(); if (!m) return; LS.set("mw-cc-model", m);
    if (cid) { const j = await api("/api/claude/conv", {action: "model", id: cid, model: m}); if (!j.ok) hint("⚠ " + j.error); else { S.convs = j.convs; list(); } } };
  const grow = () => { const a = $i("cc-q"); a.style.height = "auto"; a.style.height = Math.min(180, a.scrollHeight) + "px"; };
  $i("cc-q").addEventListener("input", grow);
  $i("cc-q").addEventListener("keydown", e => { if (e.key === "Enter" && !e.shiftKey && !e.isComposing && innerWidth >= 900) { e.preventDefault(); send(); } });
  $i("cc-form").onsubmit = e => { e.preventDefault(); send(); };
  // ---- voice: read aloud (phone: Piper WAV piece by piece as the answer comes / MoveEye loudspeaker), 🎙 hold to speak -------------
  let SAY = null, AU = null;
  const SILENT = "data:audio/wav;base64,UklGRiQAAABXQVZFZm10IBAAAAABAAEAQB8AAIA+AAACABAAZGF0YQAAAAA=";
  function unlock() { try { if (!AU) { AU = new Audio(); AU.preload = "auto"; } if (!AU.src || AU.ended || AU.paused) { AU.src = SILENT; const p = AU.play(); if (p && p.catch) p.catch(() => {}); } } catch (e) {} }
  const hushBtn = () => { $i("cc-hush").hidden = !SAY; };
  function sayStop() { const s = SAY; SAY = null; hushBtn(); if (!s) return; s.stop = true; if (AU) { try { AU.pause(); } catch (e) {} } if (s.pi) api("/api/claude/hush", {}); }
  async function sayPhone(src) {
    const s = SAY = Object.assign({n: 0, stop: false}, {src: src}); hushBtn();
    while (!s.stop) {
      const j = await api("/api/claude/say", Object.assign({n: s.n}, src)); if (s.stop) break;
      if (!j.ok) { hint("⚠ " + j.error); break; }
      if (j.end) break;
      if (j.wait) { await new Promise(r => setTimeout(r, 400)); continue; }
      if (!AU) AU = new Audio();
      await new Promise(r => { AU.onended = r; AU.onerror = r; AU.src = "/api/ki/voice/" + j.sid + ".wav"; window.MWCC.played = (window.MWCC.played || 0) + 1;
        const p = AU.play(); if (p && p.catch) p.catch(r); });
      s.n++;
    }
    if (SAY === s) { SAY = null; hushBtn(); }
  }
  async function sayPi(src) {
    const j = await api("/api/claude/say", Object.assign({where: "pi"}, src)); if (!j.ok) { hint("⚠ " + j.error); return; }
    const s = SAY = {pi: true, stop: false}; hushBtn();
    for (let k = 0; k < 900 && !s.stop; k++) { await new Promise(r => setTimeout(r, 1000)); const st = await get("/api/claude/state?lang=" + L());
      if (st && st.state && st.state.voice && !st.state.voice.talking && k > 1) break; }
    if (SAY === s) { SAY = null; hushBtn(); }
  }
  function readOut(src, button) { sayStop(); const m = LS.get("mw-cc-read", "off"); if (m === "pi") sayPi(src); else if (m === "phone" || button) sayPhone(src); }
  $i("cc-hush").onclick = sayStop;
  $i("cc-read").onchange = () => { LS.set("mw-cc-read", $i("cc-read").value); if ($i("cc-read").value !== "off") unlock(); else sayStop(); };
  let REC = null, STREAM = null;
  async function recStart(e) {
    if (e) e.preventDefault(); if (REC || cur) return; unlock();
    if (!window.isSecureContext || !navigator.mediaDevices || !window.MediaRecorder) {
      const h = $i("cc-hint"); h.textContent = "🔒 " + t("The microphone of the browser needs a secure connection (https). iPhone: open MoveEye with https://") + " ";
      if (S && S.https_port) { const a = E("a", "", "https://" + location.hostname + ":" + S.https_port + "/claude"); a.href = a.textContent; h.appendChild(a); }
      return; }
    try { STREAM = STREAM || await navigator.mediaDevices.getUserMedia({audio: {channelCount: 1, noiseSuppression: true, echoCancellation: true}}); }
    catch (er) { hint("⚠ " + t("No access to the microphone.")); return; }
    const ch = [], mime = ["audio/webm;codecs=opus", "audio/mp4", "audio/ogg;codecs=opus", ""].find(x => !x || (MediaRecorder.isTypeSupported && MediaRecorder.isTypeSupported(x)));
    const r = REC = new MediaRecorder(STREAM, mime ? {mimeType: mime} : undefined);
    r.ondataavailable = ev => { if (ev.data && ev.data.size) ch.push(ev.data); };
    r.onstop = async () => { REC = null; $i("cc-mic").classList.remove("rec"); const dur = Date.now() - r.t0;
      if (dur < 500) { hint(t("Hold the button while you speak.")); return; }
      const blob = new Blob(ch, {type: r.mimeType || mime || "audio/webm"}); hint("⏳ " + t("MoveEye listens to your recording …"));
      try { const res = await (await fetch("/api/ki/stt?lang=" + L(), {method: "POST", headers: {"Content-Type": blob.type || "application/octet-stream"}, body: blob})).json();
        if (!res.ok) { hint("⚠ " + (res.error || "")); return; } hint(""); $i("cc-q").value = res.text; send(true); }
      catch (er) { hint("⚠ " + t("No connection to MoveEye.")); } };
    r.t0 = Date.now(); r.start(); $i("cc-mic").classList.add("rec"); hint("🎙 " + t("Speak now - let go to send"));
    setTimeout(() => { if (REC === r) r.stop(); }, 20000);
  }
  const recStop = e => { if (e) e.preventDefault(); if (REC && REC.state === "recording") REC.stop(); };
  $i("cc-mic").addEventListener("pointerdown", recStart); ["pointerup", "pointerleave", "pointercancel"].forEach(ev => $i("cc-mic").addEventListener(ev, recStop));
  $i("cc-mic").addEventListener("contextmenu", e => e.preventDefault());
  // ---- the voice conversation at the device (QR card «Conversation with Claude» or the button here) -----------------------------
  const PH = {listen: "listens", stt: "recognises", think: "thinks", talk: "speaks", start: "listens"};
  let vcN = -1;
  function voice() {
    const v = (S && S.voice) || {}, c = $i("cc-vc"), go = $i("cc-vc-go"), ready = !!(S.cloud && S.cloud.ready);
    $i("cc-mic").hidden = !(v.stt && ready);
    c.hidden = !(ready && (v.stt || v.on)); c.classList.toggle("on", !!v.on);
    $i("cc-vc-s").textContent = v.on ? "🟢 " + t("Voice conversation at the device") + " · " + t(PH[v.phase] || "listens") + " · " + t("ends after %s s of silence").replace("%s", v.left)
      : (v.stt ? "" : "⚠ " + t("No speech recognition yet - set it up under «Ask Blinki»."));
    go.textContent = v.on ? "⏹ " + t("End the conversation") : "🎙 " + t("Start listening at the device"); go.className = v.on ? "" : "sec"; go.disabled = !v.on && !v.stt;
    const id = $i("cc-vc-idle"); if (document.activeElement !== id) id.value = v.idle || 60;
  }
  $i("cc-vc-go").onclick = async () => { const on = S.voice && S.voice.on; const j = await api("/api/claude/voice", {action: on ? "end" : "start"});
    if (!j.ok) hint("⚠ " + j.error); else hint(""); if (j.voice) { S.voice = j.voice; voice(); if (!on && j.voice.cid) { await refresh(); openConv(j.voice.cid); } } };
  $i("cc-vc-idle").onchange = async () => { const j = await api("/api/claude/voice", {action: "idle", value: +$i("cc-vc-idle").value}); if (!j.ok) hint("⚠ " + j.error);
    if (j.voice) { S.voice = j.voice; voice(); } };
  async function refresh() { const st = await get("/api/claude/state?lang=" + L()); if (st && st.state) { S = st.state; chip(); list(); } return st; }
  // ---- tools: the folder «🤖 Claude» in the backpack, code in Anthropic's sandbox ------------------------------------------------
  const setTool = async (key, value) => { const j = await api("/api/claude/tools", {action: "set", key: key, value: value}); if (!j.ok) hint("⚠ " + j.error); if (j.tools) { S.tools = j.tools; tools(); } };
  // ---- 639zzzzzzzp: PDF reading needs pdftotext (poppler-utils) - card after a failed read, row under «⚙️ Tools» --------------------
  let pdfPoll = 0;
  async function pdfGo(btn) {
    btn.disabled = true; const j = await api("/api/pdf_tools", {action: "install"});
    if (j.title) S.pdf = j; if (!j.ok) { hint("⚠ " + (j.error || "error")); btn.disabled = false; pdfCard(); return; }
    hint("⏳ " + (j.text || "")); pdfCard(); clearInterval(pdfPoll);
    pdfPoll = setInterval(async () => { const k = await get("/api/pdf_tools?lang=" + L()); if (!k || !k.title) return; S.pdf = k; pdfCard();
      if (!k.busy) { clearInterval(pdfPoll); hint(k.ready ? "✓ " + k.done_text : "⚠ " + (k.err || k.text)); tools(); } }, 2500);
  }
  function pdfCard() {
    const P = S && S.pdf, c = $i("cc-pdf"); if (!c) return;
    c.hidden = !P || P.ready || !(P.asked || P.busy || P.err); if (c.hidden) return;
    $i("cc-pdf-p").textContent = "📄 " + (P.asked ? P.asked_text : P.title + ": " + P.text) + (P.err ? " · ⚠ " + P.err : "");
    $i("cc-pdf-n").textContent = P.note || "";
    const b = $i("cc-pdf-go"); b.hidden = P.host; b.disabled = !P.can; b.textContent = P.busy ? "⏳ " + P.text : P.btn; b.onclick = () => pdfGo(b);
  }
  function pdfRow(box) {
    const P = S && S.pdf; if (!P) return;
    const d = E("div", "cc-pdfrow"); d.appendChild(E("div", "", "📄 " + P.title + ": " + (P.ready ? "✓ " : "") + P.text + (P.err ? " · ⚠ " + P.err : "")));
    if (!P.ready) { d.appendChild(E("div", "mut", P.note || ""));
      if (!P.host) { const b = E("button", "sec", P.busy ? "⏳ " + P.text : P.btn); b.type = "button"; b.disabled = !P.can; b.onclick = () => pdfGo(b); d.appendChild(b); } }
    box.appendChild(d);
  }
  function tools() {
    pdfCard();
    const T = (S && S.tools) || {}, ready = !!(S.cloud && S.cloud.ready), c = $i("cc-tl"), cx = $i("cc-code");
    c.hidden = !ready; $i("cc-tl-t").textContent = "⚙️ " + t("Tools");
    $i("cc-cx").hidden = !ready; cx.checked = !!T.code_on && !!T.code_ok; cx.disabled = !T.code_ok; $i("cc-cx").classList.toggle("off", !T.code_ok);
    $i("cc-code-l").textContent = "🧪 " + t("Run code");
    $i("cc-cx").title = T.code_ok ? t("Claude runs code in Anthropic’s sandbox (never on this device) and can make files (charts, CSV …) - they land in «🤖 Claude».") : t("Only with the format «Anthropic Messages».");
    const box = $i("cc-tl-in"); if (box.contains(document.activeElement)) return; box.textContent = "";
    const tg = (key, on, label, note, dis) => { const l = E("label", "tg"), i = E("input"); i.type = "checkbox"; i.checked = !!on; i.disabled = !!dis; i.onchange = () => setTool(key, i.checked);
      l.append(i, E("span", "", label)); box.appendChild(l); if (note) box.appendChild(E("div", "mut", note)); };
    tg("claude_files_on", T.files_on, "📁 " + t("Folder «🤖 Claude» in the digital backpack"), t("Claude may list and read the files there and create new ones (.txt, .md, .csv). Overwriting only after your phrase, never deleting. No other folders, no data of MoveEye."));
    const row = E("div", "row"); const num = (key, val, label, lo, hi) => { const l = E("label"), i = E("input"); i.type = "number"; i.min = lo; i.max = hi; i.value = val;
      i.onchange = () => setTool(key, +i.value); l.append(E("span", "", label + " "), i); row.appendChild(l); };
    num("claude_files_mb", T.files_mb, t("Space in total (MB)"), 10, 20000); num("claude_file_mb", T.file_mb, t("Per file (MB)"), 1, 200);
    box.appendChild(row); box.appendChild(E("div", "mut", t("used") + ": " + Math.round((T.used || 0) / 1048576 * 10) / 10 + " MB"));
    tg("claude_code_on", T.code_on && T.code_ok, "🧪 " + t("Run code"), T.code_ok ? t("Claude runs code in Anthropic’s sandbox (never on this device) and can make files (charts, CSV …) - they land in «🤖 Claude».") : t("Only with the format «Anthropic Messages»."), !T.code_ok);
    const pr = E("div", "mut", t("Costs: running code is billed by Anthropic by time - see the documentation.") + " ");
    if (/^https:\/\//.test(T.price || "")) { const a = E("a", "", t("Prices") + " ›"); a.href = T.price; a.target = "_blank"; a.rel = "noopener noreferrer"; pr.appendChild(a); }
    box.appendChild(pr);
    pdfRow(box);
  }
  $i("cc-code").onchange = () => setTool("claude_code_on", $i("cc-code").checked);
  let tick = 0;
  setInterval(async () => {
    tick++;
    if (document.hidden || !S || !(S.voice && (S.voice.on || S.voice.talking) || vcN >= 0 || tick % 4 === 0)) return;
    await refresh(); const v = S.voice || {};
    if (v.on && v.cid === cid && !cur) { const it = (S.convs || []).find(c => c.id === cid); if (it && conv && it.n !== conv.msgs.length) openConv(cid); }
    vcN = v.on || v.talking ? 1 : -1;
  }, 1500);
  labels();
  const st = await get("/api/claude/state?lang=" + L());
  if (!st || !st.state) { hint("⚠ " + ((st && st.error) || t("No connection to MoveEye."))); return; }
  S = st.state; chip(); list();
  if (cid && S.convs.some(c => c.id === cid)) openConv(cid); else fresh();
  if (innerWidth < 900 && !cid && S.convs.length) side(true);
})();
</script>
</body></html>
"""
