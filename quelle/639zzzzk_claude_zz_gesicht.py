#@ MoveEye – Teil 639zzzzk_claude_zz_gesicht: «Chatten mit Claude» als sprechendes Gesicht (nur Handy / Browser): Umschalter 🙂 ⇄ 💬 im Chat-Kopf, Bildschirm-Roboter «A» mit Antenne, 12 Ausdrücke (Claude wählt sie mit einer Markierung am Antwortanfang, MoveEye entfernt sie), Mund im Takt der Sprachausgabe, Blinzeln, Untertitel. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
# ----------------------------------------------------------------------------
# Auftrag des Besitzers (Fragebogen 04.12.2026 23:50, Skizzen 05.12.2026, Vorschlag A; zum Bauen freigegeben 05.12.2026):
#  Wo         nur die Seite /claude im Browser / am Handy: Knopf 🙂 im Kopf schaltet vom Chat zum Gesicht, 💬 zurück (pro Browser
#             gemerkt, localStorage «mw-cc-face»). Nicht am Pi-Bildschirm, nicht im Simulator. Der Chat läuft darunter unverändert weiter
#             (dieselbe Eingabe-Leiste, dieselben Gespräche); das Gesicht liest nur, was die Seite schon hat.
#  Aussehen   dunkelblaues Gehäuse #1b2333, Bildschirm #0d1320 mit Rand #4f8cff (abgerundet), Augen / Mund #7fd4ff als SVG, Antenne mit
#             Kugel. Ausdrücke: fröhlich, nachdenklich, besorgt, überrascht, müde, spricht, stolz, verlegen (Wangen), lachend, verliebt
#             (Herzaugen), schläft (zz), verwirrt (?). Antennen-Kugel: blau hört zu, gelb denkt nach, violett Internet / Werkzeug, grün
#             spricht, rot Alarm (MoveEye-Alarm, Sirene, Wecker …: ccv_block), grau schläft (2 Min. nichts los).
#  Ausdruck   im Gesicht-Modus schickt die Seite «face: true» mit der Frage; dann bekommt Claude die Anweisung CC_FACE_SYS (am Anfang
#             genau eine Markierung «[face:happy]» …) und, wie bei der Spracheingabe, CC_VOICE_SYS (kurz, gesprochene Sätze). Die
#             Markierung entfernt MoveEye überall, wo Text hinausgeht: laufende Antwort (cc_job_view, Feld «face»), gespeichertes
#             Gespräch (cc_conv_view), Vorlesen am Handy und am Gerät (ccv_units). Solange der Anfang noch eine Markierung werden kann,
#             hält die laufende Antwort ihn zurück (höchstens 48 Zeichen) – so erscheint «[face:» nie, auch nicht kurz. Unbekannt oder
#             fehlt die Markierung: fröhlich. Deutsche Namen («[gesicht:stolz]») gehen auch. Gespeichert wird der Rohtext (mit
#             Markierung, damit Claude im Verlauf seinen Stil sieht) – angezeigt / vorgelesen nie.
#  Mund       Piper-WAV (Vorlesen «Handy»): die Seite holt dieselbe WAV und rechnet daraus den Pegel (40 ms), der Mund folgt ihm;
#             Handy-Stimme (speechSynthesis): bei jedem Wort («boundary») auf; sonst eine einfache Bewegung, solange gesprochen wird.
#             Vorlesen «MoveEye-Lautsprecher»: einfache Bewegung, solange das Gerät spricht. Im Gesicht-Modus ist Vorlesen mindestens
#             «Handy» (war es «aus», kommt es beim Zurückschalten wieder auf «aus»).
#  Bedienung  🎙 gross unter dem Gesicht = die 🎙 des Chats (gedrückt halten, gleiche Aufnahme, gleiche iPhone-Freischaltung im Tippen);
#             Tippen aufs Gesicht zeigt die letzte Antwort als Text (aus dem Chat kopiert, nie HTML der Antwort); 📝 Untertitel ein / aus.
#             Im Gesicht-Modus ausgeblendet: Modell / Vorlesen / Werkzeuge / Sprache am Gerät (Einstellen im Chat).
#             prefers-reduced-motion: kein Wiegen, kein Blinzeln, keine schwebenden zz.
# Test: werkzeuge/claude_gesicht_test.py (Ersatz-Cloud, Handy 390 × 844: 12 Ausdrücke, Umschalter, Markierung weg, Antennen-Farben, Mund,
#       Untertitel, letzte Antwort, keine JS-Fehler; Bildschirmfotos mit --bilder).
# ----------------------------------------------------------------------------
# Seite: ein Literal (Zusatz-ZIP), eingesetzt an /*CCFACE*/ der Seite /claude (Teil 639zzzzk_claude_chat_seite). Programmtext: ein Literal
# (zd_exec) - ohne ZIP gibt es den Chat nicht; nichts davon gehört zu Start, Schutz, Alarm, Update oder Reparatur.
CLAUDE_FACE_JS = r"""// MWFACE (639zzzzk_claude_zz_gesicht): the talking face instead of the chat - only phone / browser. Static SVG of our own, never HTML of an answer.
window.MWFACE = window.MWFACE || (function () {
  const $i = id => document.getElementById(id);
  const T = s => { try { return t(s); } catch (e) { return s; } };
  const LS = {get: (k, d) => { try { const v = localStorage.getItem(k); return v == null ? d : v; } catch (e) { return d; } },
              set: (k, v) => { try { localStorage.setItem(k, v); } catch (e) {} }, del: k => { try { localStorage.removeItem(k); } catch (e) {} }};
  const RM = (() => { try { return matchMedia("(prefers-reduced-motion: reduce)"); } catch (e) { return {matches: false}; } })();
  const MOODS = ["happy", "thinking", "worried", "surprised", "tired", "talking", "proud", "embarrassed", "laughing", "love", "sleeping", "confused"];
  const MNAME = {happy: "happy", thinking: "thoughtful", worried: "worried", surprised: "surprised", tired: "tired", talking: "talking", proud: "proud",
                 embarrassed: "embarrassed", laughing: "laughing", love: "in love", sleeping: "asleep", confused: "confused"};
  const COL = {listen: "#4fa3ff", think: "#ffd23f", tool: "#b07cff", talk: "#3ddc84", alarm: "#ff4d4d", sleep: "#7a8496"};
  const SNAME = {listen: "Claude listens", think: "Claude thinks", tool: "Claude uses the internet or a tool", talk: "Claude speaks", alarm: "Alarm!", sleep: "Claude sleeps"};
  const SLEEP_MS = 120000, C = "#7fd4ff", PINK = "#ff7aa8";
  // ---- the parts of the face (own constants only) ----
  const EYE = {
    open: x => '<ellipse cx="' + x + '" cy="112" rx="11" ry="14" fill="' + C + '"/>',
    small: x => '<ellipse cx="' + x + '" cy="114" rx="8" ry="10" fill="' + C + '"/>',
    wide: x => '<ellipse cx="' + x + '" cy="110" rx="14" ry="18" fill="' + C + '"/><circle cx="' + (x + 4) + '" cy="104" r="4" fill="#0d1320"/>',
    up: x => '<ellipse cx="' + (x + 5) + '" cy="107" rx="10" ry="13" fill="' + C + '"/>',
    arc: x => '<path class="ln" d="M' + (x - 12) + ' 116 Q' + x + ' 99 ' + (x + 12) + ' 116"/>',
    down: x => '<path class="ln" d="M' + (x - 12) + ' 110 Q' + x + ' 121 ' + (x + 12) + ' 110"/>',
    half: x => '<path d="M' + (x - 12) + ' 110 L' + (x + 12) + ' 110 A12 10 0 0 1 ' + (x - 12) + ' 110 Z" fill="' + C + '"/>',
    heart: x => '<path d="M' + x + ' 126 C' + (x - 22) + ' 111 ' + (x - 13) + ' 93 ' + x + ' 104 C' + (x + 13) + ' 93 ' + (x + 22) + ' 111 ' + x + ' 126 Z" fill="' + PINK + '"/>',
    squint: x => '<path class="ln" d="M' + (x - 11) + ' 113 L' + (x + 11) + ' 113"/>'
  };
  const MOUTH = {
    smile: '<path class="ln" d="M78 154 Q100 174 122 154"/>',
    grin: '<path d="M74 150 Q100 188 126 150 Z" fill="' + C + '"/>',
    o: '<ellipse class="ln" cx="100" cy="162" rx="9" ry="11"/>',
    flat: '<path class="ln" d="M86 162 L114 160"/>',
    frown: '<path class="ln" d="M80 168 Q100 152 120 168"/>',
    wavy: '<path class="ln" d="M76 162 Q84 154 92 162 T108 162 T124 162"/>',
    tiny: '<path class="ln" d="M92 162 Q100 167 108 162"/>',
    side: '<path class="ln" d="M90 163 Q104 166 116 156"/>',
    open: '<ellipse cx="100" cy="160" rx="13" ry="9" fill="' + C + '"/>',
    smirk: '<path class="ln" d="M80 156 Q104 170 124 150"/>'
  };
  const BROW = {
    worry: '<path class="ln" d="M58 96 L84 90"/><path class="ln" d="M116 90 L142 96"/>',
    think: '<path class="ln" d="M60 95 L84 95"/><path class="ln" d="M118 90 Q130 82 142 89"/>',
    high: '<path class="ln" d="M58 86 Q72 78 86 86"/><path class="ln" d="M114 86 Q128 78 142 86"/>',
    proud: '<path class="ln" d="M60 92 Q72 87 84 92"/><path class="ln" d="M116 92 Q128 87 140 92"/>',
    conf: '<path class="ln" d="M60 90 L84 96"/><path class="ln" d="M116 92 Q128 84 140 92"/>'
  };
  const EXTRA = {
    dots: '<circle cx="146" cy="80" r="3" fill="' + C + '"/><circle cx="155" cy="72" r="4" fill="' + C + '"/><circle cx="165" cy="63" r="5" fill="' + C + '" opacity=".8"/>',
    sweat: '<path d="M150 92 Q143 104 150 108 Q157 104 150 92 Z" fill="' + C + '" opacity=".75"/>',
    spark: '<path d="M48 76 L51 84 L59 87 L51 90 L48 98 L45 90 L37 87 L45 84 Z" fill="' + C + '" opacity=".85"/>',
    cheeks: '<ellipse cx="56" cy="138" rx="11" ry="6" fill="' + PINK + '" opacity=".55"/><ellipse cx="144" cy="138" rx="11" ry="6" fill="' + PINK + '" opacity=".55"/>',
    zz: '<g class="mf-zz"><text class="tx" x="134" y="88" font-size="16">z</text><text class="tx" x="146" y="76" font-size="20">z</text><text class="tx" x="158" y="64" font-size="24">Z</text></g>',
    q: '<text class="tx" x="146" y="88" font-size="30">?</text>',
    tears: '<path d="M58 126 Q54 134 58 138 Q62 134 58 126 Z" fill="' + C + '" opacity=".7"/><path d="M142 126 Q138 134 142 138 Q146 134 142 126 Z" fill="' + C + '" opacity=".7"/>'
  };
  const EX = {
    happy: {e: "open", m: "smile"}, thinking: {e: "up", m: "side", b: "think", x: "dots"}, worried: {e: "small", m: "frown", b: "worry", x: "sweat"},
    surprised: {e: "wide", m: "o", b: "high"}, tired: {e: "half", m: "flat"}, talking: {e: "open", m: "open"},
    proud: {e: "half", m: "smirk", b: "proud", x: "spark"}, embarrassed: {e: "arc", m: "tiny", x: "cheeks"}, laughing: {e: "arc", m: "grin", x: "tears"},
    love: {e: "heart", m: "smile"}, sleeping: {e: "down", m: "tiny", x: "zz"}, confused: {e: "open", e2: "squint", m: "wavy", b: "conf", x: "q"}
  };
  const SVG = '<g id="mf-body"><line x1="100" y1="44" x2="100" y2="22" stroke="#3a4760" stroke-width="5" stroke-linecap="round"/>' +
    '<circle id="mf-glow" cx="100" cy="15" r="16" opacity=".35"/><circle id="mf-ball" cx="100" cy="15" r="9"/>' +
    '<rect x="2" y="104" width="14" height="42" rx="6" fill="#1b2333"/><rect x="184" y="104" width="14" height="42" rx="6" fill="#1b2333"/>' +
    '<rect x="12" y="40" width="176" height="170" rx="32" fill="#1b2333"/>' +
    '<rect x="26" y="54" width="148" height="142" rx="24" fill="#0d1320" stroke="#4f8cff" stroke-width="3"/>' +
    '<g id="mf-face"></g></g>';
  const CSS = "#cc-face{display:flex;flex-direction:column;align-items:center;gap:10px;padding:2px 0 12px}#cc-face[hidden]{display:none}" +
    "html.cc-face-on #cc-chat,html.cc-face-on #cc-intro,html.cc-face-on .cc-tools,html.cc-face-on #cc-vc,html.cc-face-on #cc-tl{display:none!important}" +
    ".mf-btn{all:unset;cursor:pointer;display:block;width:min(66vw,34vh,340px);-webkit-tap-highlight-color:transparent;border-radius:28px}" +
    ".mf-btn:focus-visible{outline:3px solid #4f8cff;outline-offset:4px}#mf-svg{display:block;width:100%;height:auto;overflow:visible}" +
    "#mf-svg .ln{fill:none;stroke:" + C + ";stroke-width:5;stroke-linecap:round;stroke-linejoin:round}#mf-svg .tx{fill:" + C + ";font-weight:700;font-family:system-ui,sans-serif}" +
    "#mf-body{transform-origin:100px 205px;animation:mfsway 6s ease-in-out infinite}@keyframes mfsway{0%,100%{transform:translateY(0) rotate(0)}50%{transform:translateY(-3px) rotate(.8deg)}}" +
    "#mf-eyes{transform-box:fill-box;transform-origin:center;transition:transform .07s}#mf-eyes.blink{transform:scaleY(.12)}" +
    "#mf-ball,#mf-glow{transition:fill .4s}#mf-glow{animation:mfglow 2.4s ease-in-out infinite}@keyframes mfglow{50%{opacity:.12}}" +
    ".mf-zz{animation:mfzz 3s ease-in-out infinite}@keyframes mfzz{0%{opacity:.2;transform:translate(0,5px)}50%{opacity:1}100%{opacity:.2;transform:translate(5px,-6px)}}" +
    "@media (prefers-reduced-motion:reduce){#mf-body,#mf-glow,.mf-zz{animation:none}#mf-eyes,#mf-ball,#mf-glow{transition:none}}" +
    ".mf-st{display:inline-flex;align-items:center;gap:8px;font-size:14px;color:var(--mut);min-height:22px}.mf-st i{width:11px;height:11px;border-radius:50%;flex:none}" +
    ".mf-sub{width:100%;max-width:560px;box-sizing:border-box;max-height:4.5em;overflow:auto;text-align:center;font-size:17px;line-height:1.45;background:var(--panel);" +
    "border:1px solid var(--line);border-radius:14px;padding:8px 12px;white-space:pre-wrap;overflow-wrap:anywhere}.mf-sub[hidden]{display:none}" +
    ".mf-row{display:flex;gap:12px;align-items:center;justify-content:center;flex-wrap:wrap}" +
    "#cc-face .mf-mic{width:68px;height:68px;border-radius:50%;font-size:32px;padding:0;touch-action:none;-webkit-user-select:none;user-select:none;display:grid;place-items:center}" +
    "#cc-face .mf-mic[hidden]{display:none}#cc-face .mf-mic.rec{background:var(--red);color:#fff}.mf-row button.sec{min-height:44px;border-radius:12px;padding:0 14px;font-size:15px}" +
    ".mf-row button[aria-pressed=true]{outline:2px solid var(--acc);outline-offset:-2px}.mf-hint{margin:0;font-size:13px;color:var(--mut);text-align:center;max-width:520px}.mf-hint:empty{display:none}" +
    "#mf-text{position:fixed;inset:0;z-index:58;background:rgba(0,0,0,.55);display:flex;align-items:flex-end;justify-content:center}#mf-text[hidden]{display:none}" +
    "#mf-text>div{background:var(--panel);color:var(--txt);width:100%;max-width:720px;max-height:80vh;overflow:auto;border-radius:18px 18px 0 0;padding:12px 16px calc(16px + env(safe-area-inset-bottom));box-sizing:border-box}" +
    ".mf-th{display:flex;align-items:center;gap:8px;margin:0 0 8px}.mf-th b{flex:1}.mf-th button{min-height:44px;min-width:44px;border-radius:12px}";
  let ON = LS.get("mw-cc-face", "0") === "1", SUB = LS.get("mw-cc-face-sub", "1") === "1", MOOD = "happy", GOT = true, JID = "", ACTN = 0, TOOLT = 0,
      LAST = Date.now(), TXT = "", ALARM = false, PITALK = false, CUR = {st: "", m: ""}, POLL = 0, BUILT = false;
  const SPK = {on: false, gen: 0, env: null, t0: 0, tb: 0, nb: 0, plain: ""};
  const plain = s => String(s || "").replace(/```[\s\S]*?(```|$)/g, " ").replace(/\[([^\]\n]*)\]\([^)\s]*\)/g, "$1").replace(/[*_`#>|~]+/g, "").replace(/[ \t]+/g, " ");
  // ---- speech: hooks on MWVoice (639zzzzk_blinki_seite) - the chat calls the same object -----------------------------------------
  function spkStart(text) { SPK.gen++; SPK.on = true; SPK.t0 = Date.now(); SPK.env = null; SPK.nb = 0; SPK.plain = text; LAST = Date.now(); return SPK.gen; }
  function spkEnd(g) { if (g === SPK.gen) { SPK.on = false; SPK.env = null; SPK.plain = ""; LAST = Date.now(); } }
  function wavEnv(buf) {                                     // 16-bit PCM WAV -> level per 40 ms (0..1)
    const v = new DataView(buf); if (v.byteLength < 44 || v.getUint32(0, false) !== 0x52494646) return null;
    let p = 12, rate = 0, ch = 1, bits = 0, d0 = -1, dl = 0;
    while (p + 8 <= v.byteLength) { const id = v.getUint32(p, false), n = v.getUint32(p + 4, true);
      if (id === 0x666d7420 && p + 24 <= v.byteLength) { ch = v.getUint16(p + 10, true) || 1; rate = v.getUint32(p + 12, true); bits = v.getUint16(p + 22, true); }
      else if (id === 0x64617461) { d0 = p + 8; dl = Math.min(n, v.byteLength - d0); break; }
      p += 8 + n + (n & 1); }
    if (d0 < 0 || bits !== 16 || !rate) return null;
    const fb = Math.max(2, Math.round(rate * 0.04)) * ch * 2, out = []; let mx = 1e-6;
    for (let k = 0; k + 2 <= dl && out.length < 15000; k += fb) { let s = 0, c = 0;
      for (let q = k; q + 2 <= Math.min(dl, k + fb); q += 4 * ch) { const x = v.getInt16(d0 + q, true) / 32768; s += x * x; c++; }
      const r = Math.sqrt(s / Math.max(1, c)); out.push(r); if (r > mx) mx = r; }
    return out.map(r => Math.min(1, r / mx * 1.3));
  }
  function hookVoice() {
    const MV = window.MWVoice; if (!MV || MV.__face) return; MV.__face = true;
    const P = MV.play, S = MV.speak;
    const wrap = (g, p) => Promise.resolve(p).then(r => { spkEnd(g); return r; }, e => { spkEnd(g); throw e; });
    MV.play = function (url) { const g = spkStart("");
      if (ON && window.fetch && /^\/api\/ki\/voice\/[0-9a-f]+\.wav$/.test(String(url || ""))) fetch(url).then(r => r.ok ? r.arrayBuffer() : null)
        .then(b => { if (b && g === SPK.gen) SPK.env = wavEnv(b); }).catch(() => {});
      return wrap(g, P.apply(MV, arguments)); };
    MV.speak = function (text) { return wrap(spkStart(String(text || "")), S.apply(MV, arguments)); };
    try { const ss = window.speechSynthesis;
      if (ss && typeof ss.speak === "function" && !ss.__face) { const o = ss.speak.bind(ss); ss.__face = true;
        ss.speak = function (u) { try { if (u && String(u.text || "").trim()) { const f = () => { SPK.tb = Date.now(); SPK.nb++; };
          if (u.addEventListener) u.addEventListener("boundary", f); else u.onboundary = f; } } catch (e) {} return o(u); }; } } catch (e) {}
  }
  function level(now) {
    if (SPK.on && SPK.env) { const i = Math.floor((now - SPK.t0 - 150) / 40); return i >= 0 && i < SPK.env.length ? SPK.env[i] : 0; }
    if (SPK.on && SPK.nb) { const d = now - SPK.tb; return d < 260 ? 1 - d / 260 : 0.06; }
    return 0.45 + 0.4 * Math.sin(now / 95) * Math.sin(now / 41 + 1);
  }
  // ---- drawing ----
  function draw(m) {
    const x = EX[m] || EX.happy, f = $i("mf-face"); if (!f) return; CUR.m = m;
    f.innerHTML = (x.b ? BROW[x.b] : "") + '<g id="mf-eyes">' + EYE[x.e](72) + EYE[x.e2 || x.e](128) + '</g><g id="mf-mouth">' + MOUTH[x.m] + '</g>' +
      '<ellipse id="mf-talk" cx="100" cy="161" rx="12" ry="3" fill="' + C + '" style="display:none"/>' + (x.x ? EXTRA[x.x] : "");
    $i("mf-svg").setAttribute("data-mood", m); label();
  }
  function label() { const b = $i("mf-btn"); if (b) b.setAttribute("aria-label", T("Claude's face") + ": " + T(MNAME[CUR.m] || "happy") + " · " + T(SNAME[CUR.st] || "Claude listens") + " · " + T("Tap to read the last answer")); }
  function state(now) {
    if (ALARM) return "alarm";
    if (SPK.on || PITALK) return "talk";
    const go = $i("cc-go"); if (go && go.classList.contains("stop")) return now - TOOLT < 4000 ? "tool" : "think";
    const mic = $i("cc-mic"); if (mic && mic.classList.contains("rec")) return "listen";
    return now - LAST > SLEEP_MS ? "sleep" : "listen";
  }
  function tick() {
    if (!ON || document.hidden || !BUILT) return;
    const now = Date.now(), st = state(now);
    if (st !== CUR.st) { CUR.st = st; ["mf-ball", "mf-glow"].forEach(id => $i(id).setAttribute("fill", COL[st])); $i("mf-svg").setAttribute("data-state", st);
      $i("mf-st-i").style.background = COL[st]; $i("mf-st-t").textContent = T(SNAME[st]); label(); }
    const m = st === "sleep" ? "sleeping" : st === "alarm" ? "worried" : (st === "think" || st === "tool") && !GOT ? "thinking" : MOOD;
    if (m !== CUR.m) draw(m);
    const talk = $i("mf-talk"), mo = $i("mf-mouth"), speak = SPK.on || PITALK;
    if (talk && mo) { if (speak) { const l = Math.max(0, Math.min(1, level(now))); talk.setAttribute("ry", (1.5 + l * 11).toFixed(1)); talk.setAttribute("rx", (11 + l * 4).toFixed(1)); }
      talk.style.display = speak ? "" : "none"; mo.style.display = speak ? "none" : ""; }
    const cm = $i("cc-mic"), mm = $i("mf-mic");
    if (cm && mm) { mm.hidden = cm.hidden; mm.classList.toggle("rec", cm.classList.contains("rec")); $i("mf-hint").textContent = cm.hidden ? T("No speech recognition here - type your message below.") : ""; }
    const sb = $i("mf-sub"), s = SPK.on && SPK.plain ? SPK.plain : TXT.length > 400 ? "… " + TXT.slice(-400) : TXT;
    sb.hidden = !SUB || !s.trim(); if (SUB && sb.textContent !== s) { sb.textContent = s; sb.scrollTop = sb.scrollHeight; }
  }
  function blink() {
    setTimeout(blink, 2500 + Math.random() * 3500);
    if (!ON || RM.matches || CUR.m === "sleeping" || document.hidden) return;
    const e = $i("mf-eyes"); if (!e) return; e.classList.add("blink"); setTimeout(() => { const x = $i("mf-eyes"); if (x) x.classList.remove("blink"); }, 130);
  }
  async function poll() {
    if (!ON || document.hidden) return;
    try { const r = await fetch("/api/claude/state", {cache: "no-store"}); const j = await r.json(); const s = (j && j.state) || {};
      ALARM = !!(s.face && s.face.alarm); PITALK = !!(s.voice && s.voice.talking); if (PITALK) LAST = Date.now(); } catch (e) {}
  }
  // ---- the last answer as text: a copy of the chat's own elements (built there from text) ----
  function showText() {
    const box = $i("mf-text"), body = $i("mf-text-b"); body.textContent = "";
    const all = document.querySelectorAll("#cc-chat .cc-ai .cc-md"), last = all.length ? all[all.length - 1] : null;
    if (last && last.textContent.trim()) { const c = last.cloneNode(true); c.querySelectorAll(".cc-cur").forEach(x => x.classList.remove("cc-cur")); body.appendChild(c); }
    else body.textContent = T("No answer yet.");
    box.hidden = false; $i("mf-text-x").focus();
  }
  function build() {
    if (BUILT || !$i("cc-chat")) return BUILT;
    const st = document.createElement("style"); st.textContent = CSS; document.head.appendChild(st);
    const s = document.createElement("section"); s.id = "cc-face"; s.hidden = true;
    s.innerHTML = '<button type="button" class="mf-btn" id="mf-btn"><svg id="mf-svg" viewBox="0 0 200 214" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">' + SVG + '</svg></button>' +
      '<span class="mf-st"><i id="mf-st-i"></i><span id="mf-st-t"></span></span>' +
      '<div class="mf-row"><button type="button" class="mf-mic sec" id="mf-mic">🎙</button><button type="button" class="sec" id="mf-subbtn">📝 <span data-i18n="Subtitles">Subtitles</span></button></div>' +
      '<p class="mf-hint" id="mf-hint"></p><div class="mf-sub" id="mf-sub" aria-live="polite" hidden></div>';
    const chat = $i("cc-chat"); chat.parentNode.insertBefore(s, chat);
    const ov = document.createElement("div"); ov.id = "mf-text"; ov.hidden = true; ov.setAttribute("role", "dialog"); ov.setAttribute("aria-modal", "true");
    ov.innerHTML = '<div><div class="mf-th"><b data-i18n="Last answer">Last answer</b><button type="button" class="sec" id="mf-text-x">✕</button></div><div class="cc-md" id="mf-text-b"></div></div>';
    document.body.appendChild(ov);
    ov.addEventListener("click", e => { if (e.target === ov) ov.hidden = true; });
    $i("mf-text-x").onclick = () => { ov.hidden = true; $i("mf-btn").focus(); };
    document.addEventListener("keydown", e => { if (e.key === "Escape" && !ov.hidden) ov.hidden = true; });
    $i("mf-btn").onclick = showText;
    const mic = $i("mf-mic"), fwd = type => { const m = $i("cc-mic"); if (!m) return; let ev;
      try { ev = new PointerEvent(type, {bubbles: true, cancelable: true}); } catch (x) { ev = new Event(type, {bubbles: true, cancelable: true}); } m.dispatchEvent(ev); };
    mic.addEventListener("pointerdown", e => { e.preventDefault(); LAST = Date.now(); fwd("pointerdown"); });
    ["pointerup", "pointerleave", "pointercancel"].forEach(n => mic.addEventListener(n, e => { e.preventDefault(); fwd(n); }));
    mic.addEventListener("contextmenu", e => e.preventDefault());
    $i("mf-subbtn").onclick = () => { SUB = !SUB; LS.set("mw-cc-face-sub", SUB ? "1" : "0"); $i("mf-subbtn").setAttribute("aria-pressed", SUB ? "true" : "false"); tick(); };
    $i("mf-subbtn").setAttribute("aria-pressed", SUB ? "true" : "false");
    ["pointerdown", "keydown"].forEach(n => document.addEventListener(n, () => { LAST = Date.now(); }, {capture: true, passive: true}));
    BUILT = true; draw(MOOD); return true;
  }
  function apply(user) {
    const b = $i("cc-face-btn"); if (!build()) return;
    document.documentElement.classList.toggle("cc-face-on", ON); $i("cc-face").hidden = !ON;
    if (b) { b.hidden = false; b.textContent = ON ? "💬" : "🙂"; b.setAttribute("aria-pressed", ON ? "true" : "false");
      b.title = T(ON ? "Show the chat" : "Show the face"); b.setAttribute("aria-label", b.title); }
    const fi = $i("cc-face-in");                               // the same switch in the input row (between 🎙 and the text field)
    if (fi) { fi.hidden = false; fi.textContent = ON ? "💬" : "🙂"; fi.setAttribute("aria-pressed", ON ? "true" : "false");
      fi.title = T(ON ? "Show the chat" : "Show the face"); fi.setAttribute("aria-label", fi.title); }
    const rd = $i("cc-read");
    if (user && rd) {                                          // in the face mode the answers are read aloud (at least on the phone)
      if (ON && rd.value === "off") { LS.set("mw-cc-face-rd", "1"); rd.value = "phone"; rd.dispatchEvent(new Event("change")); }
      else if (!ON && LS.get("mw-cc-face-rd", "") === "1") { LS.del("mw-cc-face-rd"); rd.value = "off"; rd.dispatchEvent(new Event("change")); }
    }
    if (ON) { LAST = Date.now(); CUR.st = ""; tick(); poll(); if (user) scrollTo(0, 0); }
  }
  function toggle() { ON = !ON; LS.set("mw-cc-face", ON ? "1" : "0"); apply(true); }
  // ---- what the chat tells: every look at a running answer (follow, 639zzzzk_claude_chat_seite) ----
  function job(v) {
    if (!v || typeof v !== "object") return;
    LAST = Date.now();
    if (v.id && v.id !== JID) { JID = v.id; GOT = false; ACTN = 0; TXT = ""; TOOLT = 0; }
    if (typeof v.face === "string" && v.face) { MOOD = MOODS.includes(v.face) ? v.face : "happy"; GOT = true; }
    const n = (v.acts || []).filter(a => a && a.k !== "src").length; if (n > ACTN) { ACTN = n; TOOLT = Date.now(); }
    if (v.text) TXT += plain(v.text);
    if (ON) requestAnimationFrame(() => { if (scrollY > 0) scrollTo(0, 0); });   // the chat scrolls down to its (hidden) end - the face stays in view
    if (v.state && !["think", "write"].includes(v.state)) { if (!GOT) MOOD = v.state === "error" ? "worried" : "happy"; GOT = true; }
  }
  function init() {
    hookVoice();
    const b = $i("cc-face-btn"); if (b && !b.__mf) { b.__mf = true; b.addEventListener("click", toggle); }
    const fi = $i("cc-face-in"); if (fi && !fi.__mf) { fi.__mf = true; fi.addEventListener("click", toggle); }
    apply(false);
    setInterval(tick, 70); setTimeout(blink, 3000); POLL = setInterval(poll, 5000);
    document.addEventListener("visibilitychange", () => { if (!document.hidden && ON) { poll(); tick(); } });
    setTimeout(() => apply(false), 600);                       // labels after initAppearance (the language)
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
  return {on: () => ON, job: job, moods: MOODS, toggle: toggle,
          show: m => { MOOD = MOODS.includes(m) ? m : "happy"; GOT = true; LAST = Date.now(); CUR.m = ""; tick(); },
          info: () => ({st: CUR.st, mood: CUR.m, on: ON, speak: SPK.on, env: !!SPK.env, boundary: SPK.nb, txt: TXT}),
          test: o => { if ("alarm" in o) ALARM = !!o.alarm; if ("idle" in o) LAST = Date.now() - o.idle; CUR.st = ""; tick(); }};
})();
"""
CLAUDE_GESICHT_PY = r'''CCG_MOODS = ("happy", "thinking", "worried", "surprised", "tired", "talking", "proud", "embarrassed", "laughing", "love", "sleeping", "confused")
CCG_ALIAS = {"froh": "happy", "fröhlich": "happy", "frohlich": "happy", "nachdenklich": "thinking", "denkt": "thinking", "besorgt": "worried",
             "überrascht": "surprised", "ueberrascht": "surprised", "müde": "tired", "muede": "tired", "spricht": "talking", "stolz": "proud",
             "verlegen": "embarrassed", "lachend": "laughing", "lacht": "laughing", "verliebt": "love", "schläft": "sleeping", "schlaeft": "sleeping",
             "verwirrt": "confused", "joy": "happy", "smile": "happy", "think": "thinking", "sad": "worried", "sleepy": "tired", "laugh": "laughing",
             "shy": "embarrassed", "in love": "love", "asleep": "sleeping", "sleep": "sleeping", "speaking": "talking"}
CC_FACE_SYS = ("The user sees you as an animated robot face and hears your answer. Begin every answer with exactly one mood tag in square brackets, "
               "e.g. [face:happy], chosen from: happy, thinking, worried, surprised, tired, talking, proud, embarrassed, laughing, love, sleeping, "
               "confused - the one that fits your answer best. The tag is removed before the user sees or hears the answer; never mention it.")
CCG_HOLD = 48                                   # at most this many characters held back while the beginning may still become a tag
_CCG_RX = re.compile(r"\s*\[\s*(?:face|gesicht|mood)\s*:\s*([^\]\n]{1,24}?)\s*\]\s*", re.I)
_CCG_PART = re.compile(r"\s*(?:\[\s*[a-z]{0,7}\s*(?::[^\]\n]{0,24})?)?", re.I)
_CCG_TL = threading.local()


def ccg_mood(w):
    """a mood word (English or German) -> one of CCG_MOODS; unknown: «happy»"""
    w = str(w or "").strip().lower()
    w = CCG_ALIAS.get(w, w)
    return w if w in CCG_MOODS else "happy"


def ccg_split(raw, final=True):
    """(mood or '', visible text): the tag at the beginning removed. Not final: a beginning that may still become a tag stays back
    (visible '') - the visible text only ever grows (the page asks with «from»)"""
    s = str(raw or "")
    m = _CCG_RX.match(s)
    if m:
        return ccg_mood(m.group(1)), s[m.end():]
    if not final and len(s) < CCG_HOLD and _CCG_PART.fullmatch(s):
        return "", ""
    return "", s


def ccg_req_face():
    """the page in the face mode sends «face: true» with the question (only /api/claude/ask, only in a request)"""
    try:
        from flask import has_request_context, request
        if has_request_context() and request.path == "/api/claude/ask":
            d = request.get_json(force=True, silent=True)
            return bool(isinstance(d, dict) and d.get("face"))
    except Exception:
        pass
    return False


_cc_messages_ccg = cc_messages


# wraps: cc_messages (639zzzzk_claude_chat, after 639zzzzk_claude_werkzeuge)
def cc_messages(c, fmt):                                       # + 639zzzzk_claude_zz_gesicht: the mood tag, only for a question in the face mode
    system, out, left = _cc_messages_ccg(c, fmt)
    if getattr(_CCG_TL, "on", False):
        system += " " + CC_FACE_SYS
    return system, out, left


_cc_ask_ccg = cc_ask


# wraps: cc_ask (639zzzzk_claude_chat, after 639zzzzk_claude_werkzeuge)
def cc_ask(cid, q, files, model, lang=None, voice=False, face=None):   # + 639zzzzk_claude_zz_gesicht
    face = ccg_req_face() if face is None else bool(face)
    _CCG_TL.on = face
    try:
        j, err = _cc_ask_ccg(cid, q, files, model, lang, bool(voice) or face)
    finally:
        _CCG_TL.on = False
    if j is not None and face:
        j["face"] = True
    return j, err


_cc_job_view_ccg = cc_job_view


# wraps: cc_job_view (639zzzzk_claude_chat; lk / lfrom: the live preview of 4.40)
def cc_job_view(j, start=0, *a, **k):                          # + 639zzzzk_claude_zz_gesicht: the tag never goes to the page
    v = _cc_job_view_ccg(j, start, *a, **k)
    raw = str(j.get("text") or "")
    mood, vis = ccg_split(raw, bool(j.get("fin")))           # every answer: a tag never shows, also not when the face is off again
    if vis != raw or j.get("face"):
        v.update(text=vis[start:], n=len(vis))
    if mood:
        v["face"] = mood
    elif j.get("fin") and j.get("face"):
        v["face"] = "happy"                                     # no tag: happy
    return v


_cc_conv_view_ccg = cc_conv_view


# wraps: cc_conv_view (639zzzzk_claude_chat, after 639zzzzk_claude_x_vorschau)
def cc_conv_view(c):                                           # + 639zzzzk_claude_zz_gesicht
    v = _cc_conv_view_ccg(c)
    for m in v.get("msgs") or []:
        if m.get("role") == "assistant" and m.get("text"):
            mood, m["text"] = ccg_split(m["text"], True)
            if mood:
                m["face"] = mood
    return v


_ccv_units_ccg = ccv_units


# wraps: ccv_units (639zzzzk_claude_sprache): never read the tag aloud (phone and device)
def ccv_units(md, final=True, L="de"):                         # + 639zzzzk_claude_zz_gesicht
    return _ccv_units_ccg(ccg_split(md, final)[1], final, L)


_cc_state_ccg = cc_state


# wraps: cc_state
def cc_state():                                                # + 639zzzzk_claude_zz_gesicht: the red antenna (alarm, siren, wake-up …)
    st = _cc_state_ccg()
    try:
        al = bool(ccv_block())
    except Exception:
        al = False
    st["face"] = {"alarm": al}
    return st


_render_page_ccg = render_page


# wraps: render_page
def render_page(page, active):                                 # + 639zzzzk_claude_zz_gesicht: the face on /claude
    out = _render_page_ccg(page, active)
    if "/*CCFACE*/" in out:
        out = out.replace("/*CCFACE*/", "Object.assign(I18N.de, " + json.dumps(_CCG_DE, ensure_ascii=False).replace("</", "<\\/") + ");\n" + CLAUDE_FACE_JS, 1)
    return out


# ---- texts: (Deutsch, Français, Italiano, Rumantsch) -----------------------------------------------------------------------------
CCG_TX = {
    "Show the face": ("Gesicht zeigen", "Afficher le visage", "Mostra il volto", "Mussar la fatscha"),
    "Show the chat": ("Chat zeigen", "Afficher la discussion", "Mostra la chat", "Mussar il chat"),
    "Subtitles": ("Untertitel", "Sous-titres", "Sottotitoli", "Suttitels"),
    "Last answer": ("Letzte Antwort", "Dernière réponse", "Ultima risposta", "Ultima resposta"),
    "No answer yet.": ("Noch keine Antwort.", "Pas encore de réponse.", "Ancora nessuna risposta.", "Anc nagina resposta."),
    "Claude's face": ("Gesicht von Claude", "Visage de Claude", "Volto di Claude", "Fatscha da Claude"),
    "Tap to read the last answer": ("Tippen zeigt die letzte Antwort", "Toucher pour lire la dernière réponse", "Tocca per leggere l’ultima risposta",
                                    "Tutgar mussa l’ultima resposta"),
    "No speech recognition here - type your message below.": ("Keine Spracherkennung – unten die Nachricht tippen.",
        "Pas de reconnaissance vocale – tape ton message en bas.", "Nessun riconoscimento vocale – scrivi il messaggio qui sotto.",
        "Nagina renconuschientscha da la vusch – scriva il messadi sutvart."),
    "Claude listens": ("Claude hört zu", "Claude écoute", "Claude ascolta", "Claude taidla"),
    "Claude thinks": ("Claude denkt nach", "Claude réfléchit", "Claude riflette", "Claude pensa"),
    "Claude uses the internet or a tool": ("Claude nutzt Internet / Werkzeug", "Claude utilise internet / un outil", "Claude usa internet / uno strumento", "Claude dovra internet / in utensil"),
    "Claude speaks": ("Claude spricht", "Claude parle", "Claude parla", "Claude discurra"),
    "Alarm!": ("Alarm!", "Alarme !", "Allarme!", "Alarm!"),
    "Claude sleeps": ("Claude schläft", "Claude dort", "Claude dorme", "Claude dorma"),
    "happy": ("fröhlich", "joyeux", "allegro", "legher"),
    "thoughtful": ("nachdenklich", "pensif", "pensieroso", "pensiv"),
    "worried": ("besorgt", "inquiet", "preoccupato", "pissirà"),
    "surprised": ("überrascht", "surpris", "sorpreso", "surprais"),
    "tired": ("müde", "fatigué", "stanco", "stanchel"),
    "talking": ("spricht", "parle", "parla", "discurra"),
    "proud": ("stolz", "fier", "orgoglioso", "loschent"),
    "embarrassed": ("verlegen", "gêné", "imbarazzato", "embarassà"),
    "laughing": ("lachend", "rit", "ride", "ri"),
    "in love": ("verliebt", "amoureux", "innamorato", "inamurà"),
    "asleep": ("schläft", "dort", "dorme", "dorma"),
    "confused": ("verwirrt", "perplexe", "confuso", "confus"),
}
for _k, _v in CCG_TX.items():
    DE.setdefault(_k, _v[0])
    for _i, _L in enumerate(("fr", "it", "rm")):
        TRX[_L].setdefault(_k, _v[_i + 1])
_CCG_DE = {_k: DE.get(_k, _k) for _k in CCG_TX}

# ---- the manual: a short section after «Chatten mit Claude» ----------------------------------------------------------------------
_HELP_CCG = {
    "de": ('<section id="claude-face" data-icon="🙂"><h2>Claude als Gesicht</h2><ul>'
           '<li><b>Umschalten:</b> im Chat oben 🙂 – statt der Nachrichten erscheint ein sprechender Roboter; 💬 schaltet zurück (Modell, Vorlesen und '
           'Werkzeuge stellst du im Chat ein). Nur am Handy / im Browser; das Gerät merkt sich die Wahl.</li>'
           '<li><b>Sprechen:</b> 🎙 unter dem Gesicht gedrückt halten (wie im Chat), oder unten tippen. Claude antwortet kurz und liest vor '
           '(Vorlesen mindestens «Handy»); der Mund bewegt sich im Takt. Tippen aufs Gesicht zeigt die letzte Antwort als Text, 📝 blendet Untertitel ein.</li>'
           '<li><b>Ausdruck:</b> Claude wählt ihn selbst (fröhlich, nachdenklich, besorgt, überrascht, müde, spricht, stolz, verlegen, lachend, verliebt, '
           'schläft, verwirrt). <b>Antenne:</b> blau hört zu, gelb denkt nach, violett Internet / Werkzeug, grün spricht, rot Alarm, grau schläft.</li>'
           '</ul></section>\n'),
    "en": ('<section id="claude-face" data-icon="🙂"><h2>Claude as a face</h2><ul>'
           '<li><b>Switch:</b> 🙂 at the top of the chat – a talking robot instead of the messages; 💬 switches back (model, reading aloud and tools are set in the chat). '
           'Only on the phone / in the browser; the device remembers the choice.</li>'
           '<li><b>Talk:</b> hold 🎙 below the face (as in the chat), or type below. Claude answers briefly and reads aloud (reading at least «Phone»); '
           'the mouth moves with the voice. Tap the face to read the last answer, 📝 shows subtitles.</li>'
           '<li><b>Expression:</b> Claude chooses it (happy, thoughtful, worried, surprised, tired, talking, proud, embarrassed, laughing, in love, asleep, '
           'confused). <b>Antenna:</b> blue listens, yellow thinks, violet internet / tool, green speaks, red alarm, grey asleep.</li>'
           '</ul></section>\n'),
    "fr": ('<section id="claude-face" data-icon="🙂"><h2>Claude en visage</h2><ul>'
           '<li>🙂 en haut de la discussion : un robot qui parle à la place des messages ; 💬 pour revenir. Seulement sur le téléphone / le navigateur.</li>'
           '<li>Maintenir 🎙 sous le visage ou écrire en bas ; Claude répond brièvement et lit à voix haute, la bouche bouge avec la voix. Toucher le visage '
           'affiche la dernière réponse, 📝 les sous-titres.</li>'
           '<li>Claude choisit l’expression. Antenne : bleu écoute, jaune réfléchit, violet internet / outil, vert parle, rouge alarme, gris dort.</li>'
           '</ul></section>\n'),
    "it": ('<section id="claude-face" data-icon="🙂"><h2>Claude come volto</h2><ul>'
           '<li>🙂 in alto nella chat: un robot che parla al posto dei messaggi; 💬 per tornare. Solo sul telefono / nel browser.</li>'
           '<li>Tieni premuto 🎙 sotto il volto o scrivi in basso; Claude risponde in breve e legge ad alta voce, la bocca si muove con la voce. Tocca il '
           'volto per l’ultima risposta, 📝 per i sottotitoli.</li>'
           '<li>Claude sceglie l’espressione. Antenna: blu ascolta, giallo riflette, viola internet / strumento, verde parla, rosso allarme, grigio dorme.</li>'
           '</ul></section>\n'),
    "rm": ('<section id="claude-face" data-icon="🙂"><h2>Claude sco fatscha</h2><ul>'
           '<li>🙂 sura en il chat: in robot che discurra empè dals messadis; 💬 per turnar. Mo sin il telefonin / en il navigatur.</li>'
           '<li>Tegnair smatgà 🎙 sut la fatscha u scriver sutvart; Claude respunda curt e legia avant, la bucca sa mova cun la vusch. Tutgar la fatscha '
           'mussa l’ultima resposta, 📝 ils suttitels.</li>'
           '<li>Claude tscherna l’expressiun. Antenna: blau taidla, mellen pensa, violet internet / utensil, verd discurra, cotschen alarm, grisch dorma.</li>'
           '</ul></section>\n'),
}


def _help_ccg(doc, lang):
    if 'id="claude-face"' in doc or not _HELP_CCG.get(lang):
        return doc
    i = doc.find('<section id="tips"')
    return doc[:i] + _HELP_CCG[lang] + doc[i:] if i >= 0 else doc


_hp_en_ccg = HELP_PAGE.find('<div lang="en">') if isinstance(HELP_PAGE, str) else -1
if _hp_en_ccg > 0:
    HELP_PAGE = _help_ccg(HELP_PAGE[:_hp_en_ccg], "de") + _help_ccg(HELP_PAGE[_hp_en_ccg:], "en")
for _L in ("fr", "it", "rm"):
    if isinstance(HELP_X, dict) and HELP_X.get(_L):
        HELP_X[_L] = _help_ccg(HELP_X[_L], _L)


def ccg_selftest():
    assert all(DE.get(k) and all(TRX[L].get(k) for L in ("fr", "it", "rm")) for k in CCG_TX), "texts in 5 languages"
    assert not any("ß" in v[0] for v in CCG_TX.values()), "Swiss German: no ß"
    assert "/*CCFACE*/" in CLAUDE_CHAT_PAGE and 'id="cc-face-btn"' in CLAUDE_CHAT_PAGE and 'id="claude-face"' in HELP_PAGE
    out = render_page(CLAUDE_CHAT_PAGE, "more")
    assert "window.MWFACE" in out and "/*CCFACE*/" not in out and all(("'" + m + "'") in CLAUDE_FACE_JS or ('"' + m + '"') in CLAUDE_FACE_JS for m in CCG_MOODS)
    assert ccg_split("[face:proud] Hallo") == ("proud", "Hallo") and ccg_split("  [Gesicht: Verlegen]\n\nJa") == ("embarrassed", "Ja")
    assert ccg_split("[face:xyz] A") == ("happy", "A") and ccg_split("Hallo [face:proud]") == ("", "Hallo [face:proud]")
    assert ccg_split("[fa", False) == ("", "") and ccg_split("[fa", True) == ("", "[fa") and ccg_split("[Link](https://x) y", False)[1].startswith("[Link]")
    raw = "[face:laughing] Ha ha, das ist lustig."
    seen = [ccg_split(raw[:k], False)[1] for k in range(len(raw) + 1)]
    assert all(seen[k + 1].startswith(seen[k]) for k in range(len(seen) - 1)) and seen[-1] == "Ha ha, das ist lustig.", "the visible text only grows"
    j = {"id": "x", "cid": "c", "state": "write", "text": "[face:lov", "fin": False, "err": "", "model": "m", "face": True}
    v = cc_job_view(j)
    assert v["text"] == "" and v["n"] == 0
    j["text"] = "[face:love] Schön."
    v = cc_job_view(j, 0)
    assert v["text"] == "Schön." and v["face"] == "love" and v["n"] == 6
    assert ccv_units("[face:tired] Ich bin müde.", True, "de") == _ccv_units_ccg("Ich bin müde.", True, "de")
    assert "[face:happy]" in CC_FACE_SYS and all(m in CC_FACE_SYS for m in CCG_MOODS)
    return "mood tag only in the face mode, removed from the page / the voice, visible text only grows, 12 moods, texts, manual"


SELFTEST_EXTRA.append(("Chat with Claude as a face: mood tag, page, texts (639zzzzk_claude_zz_gesicht)", ccg_selftest))
'''
zd_exec(CLAUDE_GESICHT_PY, '639zzzzk_claude_zz_gesicht.py')
