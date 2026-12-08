#@ MoveEye – Teil 639zzzzk_claude_zz_gesicht: «Chatten mit Claude» als sprechendes Gesicht (nur Handy / Browser): Umschalter 🙂 ⇄ 💬 im Chat-Kopf, Bildschirm-Roboter «A» mit Antenne, 13 Ausdrücke (Claude wählt sie mit einer Markierung am Antwortanfang, MoveEye entfernt sie), Mund im Takt der Sprachausgabe, lebendige Mimik (v2), Untertitel. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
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
#  v2         «menschlicher» (Entwurf gesicht_a_v2, Besitzer 05.12.2026 «Ja bauen»): gleiche Gestalt, aber ein Gesicht aus Parametern je
#             Gefühl (Brauen innen / aussen / schief, Ober- / Unterlid, Iris + Pupille + Glanz, Lidrand, Mundwinkel / Breite / Öffnung /
#             Krümmung, Kopfneigung, Blick, Wangen, Lachfältchen, Grübchen), weiche Übergänge; immer lebendig: Atmen, Wiegen, Blicksprünge
#             (beim Sprechen öfter zum Betrachter), unregelmässiges und manchmal doppeltes Blinzeln; Sprechen: Mund nach dem Pegel, Silben-
#             Formen (breit / rund), Zähne und Zunge, leichtes Nicken. Neu «skeptisch» (13). Tippen: der Blick folgt kurz dem Finger; vor dem
#             Einschlafen ein Gähnen. Antenne Variante A: Zustand vor Gefühl – rot pulsierend Alarm > grün spricht > violett Internet /
#             Werkzeug > gelb blinkend denkt > blau hört zu (🎙) > grau schläft; sonst die Farbe des Gefühls (froh / lachend / stolz orange,
#             verliebt / verlegen rosa, überrascht hellblau mit kurzem Aufblitzen, besorgt bernstein, nachdenklich / skeptisch / verwirrt
#             türkis, müde grau-blau). prefers-reduced-motion (ersetzt die Zeile oben): nur Blinzeln und Mund, kein Wiegen, keine
#             Blicksprünge. Seite unsichtbar: keine Bilder (Akku).
# Test: werkzeuge/claude_gesicht_test.py (Ersatz-Cloud, Handy 390 × 844: 13 Ausdrücke, Umschalter, Markierung weg, Antennen-Farben, Mund,
#       Untertitel, letzte Antwort, keine JS-Fehler; Bildschirmfotos mit --bilder).
# ----------------------------------------------------------------------------
# Seite: ein Literal (Zusatz-ZIP), eingesetzt an /*CCFACE*/ der Seite /claude (Teil 639zzzzk_claude_chat_seite). Programmtext: ein Literal
# (zd_exec) - ohne ZIP gibt es den Chat nicht; nichts davon gehört zu Start, Schutz, Alarm, Update oder Reparatur.
CLAUDE_FACE_JS = r"""// MWFACE (639zzzzk_claude_zz_gesicht): the talking face instead of the chat - only phone / browser. Static SVG of our own, never HTML of an answer.
// v2 «more human» (4.41): one parametric face (brows, lids, iris, mouth, cheeks …), 13 moods as parameter sets with soft transitions,
// always alive (breathing, swaying, glances, irregular / double blinks), speaking with syllable shapes and a slight nod.
window.MWFACE = window.MWFACE || (function () {
  const $i = id => document.getElementById(id);
  const T = s => { try { return t(s); } catch (e) { return s; } };
  const LS = {get: (k, d) => { try { const v = localStorage.getItem(k); return v == null ? d : v; } catch (e) { return d; } },
              set: (k, v) => { try { localStorage.setItem(k, v); } catch (e) {} }, del: k => { try { localStorage.removeItem(k); } catch (e) {} }};
  const RM = (() => { try { return matchMedia("(prefers-reduced-motion: reduce)"); } catch (e) { return {matches: false}; } })();
  const R = Math.random, n1 = v => Math.round(v * 10) / 10, cl = (v, a, b) => Math.max(a, Math.min(b, v)), ease = (a, b, k) => a + (b - a) * k;
  const MOODS = ["happy", "thinking", "worried", "surprised", "tired", "talking", "proud", "embarrassed", "laughing", "love", "sleeping", "confused", "skeptical"];
  const MNAME = {happy: "happy", thinking: "thoughtful", worried: "worried", surprised: "surprised", tired: "tired", talking: "talking", proud: "proud",
                 embarrassed: "embarrassed", laughing: "laughing", love: "in love", sleeping: "asleep", confused: "confused", skeptical: "skeptical"};
  // antenna (variant A): the state wins over the mood - alarm > speaks > internet / tool > thinks > listens > asleep; otherwise the mood's colour
  const COL = {alarm: "#ff4d4d", talk: "#3ddc84", tool: "#b07cff", think: "#ffd23f", listen: "#4fa3ff", sleep: "#7a8496"};
  const MCOL = {happy: "#ff9f43", laughing: "#ff9f43", proud: "#ff9f43", talking: "#ff9f43", love: "#ff7aa8", embarrassed: "#ff7aa8",
                surprised: "#9fe6ff", worried: "#ffb020", thinking: "#2ed3c6", skeptical: "#2ed3c6", confused: "#2ed3c6", tired: "#8ea0bf", sleeping: "#7a8496"};
  const SNAME = {listen: "Claude listens", think: "Claude thinks", tool: "Claude uses the internet or a tool", talk: "Claude speaks", alarm: "Alarm!",
                 sleep: "Claude sleeps", idle: "Claude is ready"};
  const SLEEP_MS = 120000, YAWN_MS = 3200, C = "#7fd4ff", PINK = "#ff7aa8", SCR = "#0d1320";
  // ---- the moods as parameters: bIn / bOut brow inner / outer raise (+ up), bAsym right brow, up upper lid 0..1, lo lower lid (smile), mc mouth
  //      corners (+ up), mw half width, mo open, cur curve, cAsym crooked mouth, tilt head (deg), lx / ly look, ck cheeks, dim dimples, mx mouth shift;
  //      extras 0..1: hz zz, hq ?, hh heart eyes, hs spark, hw sweat drop, hd thought dots, ht tears of laughter
  const P0 = {bIn: 0, bOut: 0, bAsym: 0, up: 0, lo: 0, mc: 0, mw: 20, mo: 0, cur: 0, cAsym: 0, tilt: 0, lx: 0, ly: 0, ck: 0, dim: 0, mx: 0,
              hz: 0, hq: 0, hh: 0, hs: 0, hw: 0, hd: 0, ht: 0};
  const KEYS = Object.keys(P0);
  const EX = {
    happy: {bIn: 2, bOut: 3, up: .08, lo: .18, mc: 7, mw: 30, mo: 2, cur: 9, tilt: 2, ck: .45, dim: 1},
    thinking: {bIn: -1, bOut: 6, bAsym: 6, up: .25, lo: .05, mc: -1, mw: 18, cur: -1, tilt: -5, lx: 7, ly: -7, mx: 6, hd: 1},
    worried: {bIn: 9, bOut: -5, up: .12, mc: -5, mw: 24, mo: 1, cur: -5, tilt: -2, ly: 2, hw: 1},
    surprised: {bIn: 12, bOut: 11, up: -.05, mw: 10, mo: 16, tilt: 3, ly: -1},
    tired: {bIn: 1, bOut: -4, up: .55, lo: .05, mc: -1, mw: 20, cur: 1, tilt: 4, ly: 3},
    talking: {bIn: 3, bOut: 3, up: .06, lo: .12, mc: 4, mw: 24, mo: 9, cur: 4, ck: .2},
    proud: {bIn: -2, bOut: 3, up: .32, lo: .22, mc: 7, mw: 26, cur: 6, cAsym: -4, tilt: -6, ly: -2, ck: .25, dim: 1, hs: 1},
    embarrassed: {bIn: 5, up: .35, lo: .2, mc: 3, mw: 16, cur: 4, tilt: 7, lx: -8, ly: 6, ck: 1, mx: -5},
    laughing: {bIn: 4, bOut: 4, up: .2, lo: .45, mc: 10, mw: 36, mo: 15, cur: 12, tilt: -4, ck: .8, dim: 1, ht: 1},
    love: {bIn: 4, bOut: 3, up: .05, lo: .2, mc: 7, mw: 26, mo: 2, cur: 8, tilt: 5, ck: .7, dim: 1, hh: 1},
    sleeping: {bOut: -3, up: 1, lo: .1, mw: 10, mo: 3, tilt: 6, ly: 4, hz: 1},
    confused: {bIn: -3, bOut: 3, bAsym: 11, up: .15, mc: -1, mw: 18, cur: -1, cAsym: 4, tilt: 8, lx: 5, ly: -4, hq: 1},
    skeptical: {bIn: -4, bAsym: -9, up: .3, lo: .15, mw: 22, cur: 2, cAsym: 5, tilt: -3, lx: -4}
  };
  const tg = m => Object.assign({}, P0, EX[m] || EX.happy);
  const ln = (id, w) => '<path id="' + id + '" fill="none" stroke="' + C + '" stroke-width="' + w + '" stroke-linecap="round"/>';
  const eye = (s, x) => '<g id="mf-eye' + s + '" clip-path="url(#mf-c' + s + ')"><rect x="' + (x - 30) + '" y="110" width="60" height="70" fill="#d8f3ff"/>' +
    '<circle id="mf-i' + s + '" r="11" fill="#3aa9e0"/><circle id="mf-p' + s + '" r="5.5" fill="#06101c"/><circle id="mf-h' + s + '" r="2.6" fill="#fff"/>' +
    '</g><g clip-path="url(#mf-k' + s + ')"><path id="mf-u' + s + '" fill="' + SCR + '"/><path id="mf-l' + s + '" fill="' + SCR + '"/></g>';   // lids: a bit larger (no bright edge)
  const SVG = '<defs><clipPath id="mf-scr"><rect x="44" y="66" width="192" height="196" rx="28"/></clipPath>' +
    '<clipPath id="mf-cL"><ellipse cx="100" cy="142" rx="21" ry="22"/></clipPath><clipPath id="mf-cR"><ellipse cx="180" cy="142" rx="21" ry="22"/></clipPath>' +
    '<clipPath id="mf-kL"><ellipse cx="100" cy="142" rx="22.5" ry="23.5"/></clipPath><clipPath id="mf-kR"><ellipse cx="180" cy="142" rx="22.5" ry="23.5"/></clipPath>' +
    '<clipPath id="mf-cM"><path id="mf-mclip" d="M0 0Z"/></clipPath></defs>' +
    '<g id="mf-head"><line x1="140" y1="44" x2="140" y2="24" stroke="#3a4760" stroke-width="5" stroke-linecap="round"/>' +
    '<circle id="mf-glow" cx="140" cy="16" r="15" opacity=".35"/><circle id="mf-ball" cx="140" cy="16" r="8"/>' +
    '<rect x="9" y="130" width="15" height="64" rx="7" fill="#1b2333"/><rect x="256" y="130" width="15" height="64" rx="7" fill="#1b2333"/>' +
    '<rect x="20" y="44" width="240" height="240" rx="34" fill="#1b2333"/>' +
    '<rect x="44" y="66" width="192" height="196" rx="28" fill="' + SCR + '" stroke="#4f8cff" stroke-width="3"/>' +
    '<g clip-path="url(#mf-scr)"><g id="mf-face">' +
    '<path id="mf-bL" fill="' + C + '"/><path id="mf-bR" fill="' + C + '"/>' + eye("L", 100) + eye("R", 180) +
    '<path id="mf-hrL" fill="' + PINK + '" d="M0 16 C-26 -2 -15 -24 0 -10 C15 -24 26 -2 0 16 Z" opacity="0"/>' +
    '<path id="mf-hrR" fill="' + PINK + '" d="M0 16 C-26 -2 -15 -24 0 -10 C15 -24 26 -2 0 16 Z" opacity="0"/>' +
    ln("mf-eUL", 3) + ln("mf-eUR", 3) + ln("mf-lnL", 2.4) + ln("mf-lnR", 2.4) +
    '<ellipse id="mf-ckL" cx="78" cy="186" rx="13" ry="6.5" fill="#ff8fa3" opacity="0"/><ellipse id="mf-ckR" cx="202" cy="186" rx="13" ry="6.5" fill="#ff8fa3" opacity="0"/>' +
    '<path id="mf-mIn" fill="#3b1220"/><g clip-path="url(#mf-cM)"><path id="mf-tng" fill="#e26a7d"/><path id="mf-tth" fill="#eef7ff"/></g>' +
    ln("mf-mUp", 4.5) + ln("mf-mLo", 4.5) + ln("mf-dL", 2) + ln("mf-dR", 2) +
    '<g id="mf-xz" opacity="0"><text class="tx" x="196" y="112" font-size="16">z</text><text class="tx" x="207" y="98" font-size="20">z</text><text class="tx" x="218" y="84" font-size="24">Z</text></g>' +
    '<text id="mf-xq" class="tx" x="204" y="110" font-size="34" opacity="0">?</text>' +
    '<path id="mf-xs" d="M66 86 L69 94 L77 97 L69 100 L66 108 L63 100 L55 97 L63 94 Z" fill="' + C + '" opacity="0"/>' +
    '<path id="mf-xw" d="M218 104 Q210 118 218 123 Q226 118 218 104 Z" fill="' + C + '" opacity="0"/>' +
    '<g id="mf-xd" fill="' + C + '" opacity="0"><circle cx="198" cy="104" r="3"/><circle cx="209" cy="94" r="4"/><circle cx="221" cy="83" r="5"/></g>' +
    '<g id="mf-xt" fill="' + C + '" opacity="0"><path d="M70 160 Q65 170 70 175 Q75 170 70 160 Z"/><path d="M210 160 Q205 170 210 175 Q215 170 210 160 Z"/></g>' +
    '</g></g></g>';
  const CSS = "#cc-face{display:flex;flex-direction:column;align-items:center;gap:10px;padding:2px 0 12px}#cc-face[hidden]{display:none}" +
    "html.cc-face-on #cc-chat,html.cc-face-on #cc-intro,html.cc-face-on .cc-tools,html.cc-face-on #cc-vc,html.cc-face-on #cc-tl{display:none!important}" +
    ".mf-btn{all:unset;cursor:pointer;display:block;width:min(66vw,34vh,340px);-webkit-tap-highlight-color:transparent;border-radius:28px}" +
    ".mf-btn:focus-visible{outline:3px solid #4f8cff;outline-offset:4px}#mf-svg{display:block;width:100%;height:auto;overflow:visible}" +
    "#mf-svg .tx{fill:" + C + ";font-weight:700;font-family:system-ui,sans-serif}" +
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
      LAST = Date.now(), TXT = "", ALARM = false, PITALK = false, CUR = {st: "", m: "", col: ""}, POLL = 0, BUILT = false, STILL = false, RAF = 0, FR = 0;
  const SPK = {on: false, gen: 0, env: null, t0: 0, tb: 0, nb: 0, plain: ""};
  // the living face: S = current parameters (eased towards the mood), A = motion (time, glances, blinks, syllables, yawn, finger)
  const S = tg("happy"), A = {T: 0, last: 0, bt: 1.5, dbl: false, nb: 0, sac: 0, sx: 0, sy: 0, gx: 0, gy: 0, mv: 0, vis: .5, sylT: 0, nod: 0,
                                yawn: 0, yawned: false, look: null, flash: 0, head: ""};
  let EL = {};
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
    const P = MV.play, S_ = MV.speak;
    const wrap = (g, p) => Promise.resolve(p).then(r => { spkEnd(g); return r; }, e => { spkEnd(g); throw e; });
    MV.play = function (url) { const g = spkStart("");
      if (ON && window.fetch && /^\/api\/ki\/voice\/[0-9a-f]+\.wav$/.test(String(url || ""))) fetch(url).then(r => r.ok ? r.arrayBuffer() : null)
        .then(b => { if (b && g === SPK.gen) SPK.env = wavEnv(b); }).catch(() => {});
      return wrap(g, P.apply(MV, arguments)); };
    MV.speak = function (text) { return wrap(spkStart(String(text || "")), S_.apply(MV, arguments)); };
    try { const ss = window.speechSynthesis;
      if (ss && typeof ss.speak === "function" && !ss.__face) { const o = ss.speak.bind(ss); ss.__face = true;
        ss.speak = function (u) { try { if (u && String(u.text || "").trim()) { const f = () => { SPK.tb = Date.now(); SPK.nb++; };
          if (u.addEventListener) u.addEventListener("boundary", f); else u.onboundary = f; } } catch (e) {} return o(u); }; } } catch (e) {}
  }
  function level(now) {                                      // the voice's level 0..1: WAV of Piper > word boundaries of the phone voice > a simple movement
    if (SPK.on && SPK.env) { const i = Math.floor((now - SPK.t0 - 150) / 40); return i >= 0 && i < SPK.env.length ? SPK.env[i] : 0; }
    if (SPK.on && SPK.nb) { const d = now - SPK.tb; return d < 260 ? 1 - d / 260 : 0.06; }
    return 0.45 + 0.4 * Math.sin(now / 95) * Math.sin(now / 41 + 1);
  }
  // ---- drawing: one frame of the living face ----
  const set = (e, a, v) => { if (e) e.setAttribute(a, v); };
  function brow(x0, side, bi, bo, asym) {
    const yIn = 108 - bi - (side > 0 ? asym : 0), yOut = 110 - bo, xi = x0 - 17 * side, xo = x0 + 20 * side, mid = (yIn + yOut) / 2 - 5;
    return "M" + n1(xi) + " " + n1(yIn) + " Q" + x0 + " " + n1(mid - 4) + " " + xo + " " + n1(yOut) + " Q" + (x0 + 2 * side) + " " + n1(mid + 3) + " " + xi + " " + n1(yIn + 5.5) + " Z";
  }
  function lidUp(cx, cy, c) { const top = cy - 24, y = n1(top + c * 46); return "M" + (cx - 26) + " " + (top - 4) + " L" + (cx + 26) + " " + (top - 4) + " L" + (cx + 26) + " " + y + " Q" + cx + " " + n1(y + 8 * (1 - c)) + " " + (cx - 26) + " " + y + " Z"; }
  function lidLo(cx, cy, c) { const bot = cy + 24, y = n1(bot - c * 30); return "M" + (cx - 26) + " " + (bot + 4) + " L" + (cx + 26) + " " + (bot + 4) + " L" + (cx + 26) + " " + y + " Q" + cx + " " + n1(y - 7 * c - 2) + " " + (cx - 26) + " " + y + " Z"; }
  function frame(now) {
    if (!BUILT) return;
    FR++;
    const dt = Math.min(.05, Math.max(0, (now - (A.last || now)) / 1000)); A.last = now; A.T += dt;
    const Tt = A.T, calm = STILL || RM.matches, mot = calm ? 0 : 1, speak = SPK.on || PITALK, tp = tg(CUR.m || "happy"), ms = Date.now();
    const k = calm ? 1 : 1 - Math.pow(.02, dt);
    KEYS.forEach(x => { S[x] = ease(S[x], tp[x], k); });
    // yawn before falling asleep (mouth and eyes: also with reduced motion)
    let Y = 0;
    if (A.yawn && !STILL) { const p = (ms - A.yawn) / YAWN_MS; if (p >= 1) A.yawn = 0; else Y = Math.pow(Math.sin(Math.PI * p), .7); }
    // head: breathing + slow swaying + tilt by mood + nodding while speaking
    A.nod = calm ? 0 : ease(A.nod, speak ? Math.sin(Tt * 2.2) * 2.2 + Math.sin(Tt * 5.3) * .8 : 0, speak ? .2 : .05);
    const tilt = S.tilt * .6 + mot * (Math.sin(Tt * .43) * 1.1 + Math.sin(Tt * .17) * .7) - Y * 5 * mot;
    const bx = mot * Math.sin(Tt * .31) * 2.5, by = mot * Math.sin(Tt * 1.1) * 1.6 + A.nod - Y * 3 * mot, sc = 1 + mot * Math.sin(Tt * 1.1) * .006;
    A.head = "translate(" + n1(bx) + " " + n1(by) + ") rotate(" + n1(tilt) + " 140 160) scale(" + sc.toFixed(4) + ")";
    set(EL.head, "transform", A.head);
    // glances: quick jumps, then hold; while speaking more often to the viewer; a tap: a short look at the finger
    let tx = S.lx, ty = S.ly;
    if (!calm) {
      if (A.look && ms < A.look.until) { tx = A.look.x; ty = A.look.y; }
      else { A.look = null;
        if (Tt > A.sac) { A.sac = Tt + (speak ? .6 : .9) + R() * (speak ? 1.2 : 2.4); const r = speak ? 3 : 6, c = speak ? .3 : 1;
          A.sx = S.lx * c + (R() * 2 - 1) * r; A.sy = S.ly * c + (R() * 2 - 1) * r * .6; }
        tx = A.sx; ty = A.sy; }
    }
    const kg = calm ? 1 : 1 - Math.pow(.0005, dt);
    A.gx = ease(A.gx, tx, kg); A.gy = ease(A.gy, ty, kg);
    // blinking: irregular, sometimes twice (also with reduced motion; not in the test pictures, not asleep)
    let bl = 0;
    if (!STILL && CUR.m !== "sleeping") {
      if (Tt > A.bt) { const p = (Tt - A.bt) / .18;
        if (p < 1) bl = Math.sin(p * Math.PI);
        else { A.nb++; if (A.dbl) { A.dbl = false; A.bt = Tt + .12; } else { A.bt = Tt + 2 + R() * 4.5; A.dbl = R() < .18; } } }
    }
    [[100, "L", -1], [180, "R", 1]].forEach(([cx, s, side]) => {
      const cy = 142, gx = A.gx, gy = A.gy;
      set(EL["i" + s], "cx", n1(cx + gx)); set(EL["i" + s], "cy", n1(cy + gy)); set(EL["p" + s], "cx", n1(cx + gx * 1.05)); set(EL["p" + s], "cy", n1(cy + gy * 1.05));
      set(EL["h" + s], "cx", n1(cx + gx * .7 + 4)); set(EL["h" + s], "cy", n1(cy + gy * .7 - 4));
      const up = cl(S.up + bl * (1 - S.up) + (gy > 3 ? .08 : 0) + Y * .6, -.05, 1);
      set(EL["u" + s], "d", lidUp(cx, cy, up));
      const y = cy - 24 + Math.max(0, up) * 46;
      set(EL["eU" + s], "d", up > .02 ? "M" + (cx - 21) + " " + n1(y + 1) + " Q" + cx + " " + n1(y + 9 * (1 - up) + (up > .9 ? 6 : 0)) + " " + (cx + 21) + " " + n1(y + 1)
                                     : "M" + (cx - 19) + " " + (cy - 14) + " Q" + cx + " " + (cy - 27) + " " + (cx + 19) + " " + (cy - 14));
      set(EL["l" + s], "d", lidLo(cx, cy, Math.min(1, S.lo + bl * .15)));
      set(EL["b" + s], "d", brow(cx, side, S.bIn - bl * 1.5 + Y * 4 + (speak && !calm ? Math.sin(Tt * 3) * 1.2 : 0), S.bOut, side > 0 ? S.bAsym : 0));
      set(EL["ln" + s], "d", S.lo > .15 ? "M" + (cx - 12) + " " + (cy + 28) + " Q" + cx + " " + n1(cy + 32 + S.lo * 4) + " " + (cx + 12) + " " + (cy + 28) : "");
      set(EL["ln" + s], "opacity", n1(Math.min(1, S.lo * 2)));
      set(EL["eye" + s], "opacity", n1(Math.min(1 - S.hh, cl((1 - up) * 25, 0, 1))));   // closed: no thin ring of the white (edge smoothing)
      set(EL["hr" + s], "opacity", n1(S.hh));
      set(EL["hr" + s], "transform", "translate(" + cx + " " + cy + ") scale(" + (.9 + mot * .07 * Math.max(0, Math.sin(Tt * 7))).toFixed(3) + ")");
    });
    const cko = n1(S.ck * (.75 + mot * Math.sin(Tt * 1.7) * .12));
    set(EL.ckL, "opacity", cko); set(EL.ckR, "opacity", cko);
    // mouth: the mood; speaking: opens with the voice's level, syllable shapes (wide / round), teeth and tongue
    let mo = S.mo, mw = S.mw, cur = S.cur;
    if (speak) {
      if (!STILL && ms > A.sylT) { A.sylT = ms + 70 + R() * 130; A.vis = R(); }
      A.mv = ease(A.mv, cl(level(ms), 0, 1), .45);
      mo = Math.max(mo, 1.5 + A.mv * 14); mw = mw + (A.vis < .3 ? 6 : A.vis > .75 ? -7 : 0) * Math.min(1, A.mv * 2);
    } else A.mv = ease(A.mv, 0, .3);
    if (Y) { mo = Math.max(mo, 24 * Y); mw = ease(mw, 13, Y); cur *= 1 - Y; }
    const cx = 140 + S.mx, cy = 206, ca = S.cAsym, lx = cx - mw, rx = cx + mw, ly = cy - S.mc + ca, ry = cy - S.mc - ca;
    const upY = cy - S.mc * .2 - mo * .25, loY = cy + cur * .6 + mo, lc = loY + (cur > 0 ? cur * .6 : cur * .9);
    const oo = mo > 8 && mw < 16, rr = mw + 2, oy = cy + mo * .3;
    if (oo) { set(EL.mUp, "d", "M" + n1(cx - rr) + " " + n1(oy) + " A" + n1(rr) + " " + n1(mo * .75) + " 0 0 1 " + n1(cx + rr) + " " + n1(oy));
              set(EL.mLo, "d", "M" + n1(cx - rr) + " " + n1(oy) + " A" + n1(rr) + " " + n1(mo * .75) + " 0 0 0 " + n1(cx + rr) + " " + n1(oy)); }
    else { set(EL.mUp, "d", "M" + n1(lx) + " " + n1(ly) + " Q" + n1(cx) + " " + n1(upY - (cur > 0 ? cur * .15 : 0)) + " " + n1(rx) + " " + n1(ry));
           set(EL.mLo, "d", "M" + n1(lx) + " " + n1(ly) + " Q" + n1(cx) + " " + n1(lc) + " " + n1(rx) + " " + n1(ry)); }
    const inner = oo ? "M" + n1(cx - rr) + " " + n1(oy) + " A" + n1(rr) + " " + n1(mo * .75) + " 0 1 1 " + n1(cx + rr) + " " + n1(oy) + " A" + n1(rr) + " " + n1(mo * .75) + " 0 1 1 " + n1(cx - rr) + " " + n1(oy) + "Z"
      : mo > 1.5 ? "M" + n1(lx) + " " + n1(ly) + " Q" + n1(cx) + " " + n1(upY) + " " + n1(rx) + " " + n1(ry) + " Q" + n1(cx) + " " + n1(lc) + " " + n1(lx) + " " + n1(ly) + " Z" : "";
    set(EL.mIn, "d", inner); set(EL.mclip, "d", inner || "M0 0Z");
    set(EL.tth, "d", mo > 6 ? "M" + n1(cx - mw * .55) + " " + n1(upY + 1.5) + " Q" + n1(cx) + " " + n1(upY + 5) + " " + n1(cx + mw * .55) + " " + n1(upY + 1.5) + " L" + n1(cx + mw * .5) + " " + n1(upY + .5) + " Q" + n1(cx) + " " + n1(upY + 2.5) + " " + n1(cx - mw * .5) + " " + n1(upY + .5) + "Z" : "");
    set(EL.tng, "d", mo > 8 ? "M" + n1(cx - mw * .4) + " " + n1(loY + cur * .5 - 2) + " Q" + n1(cx) + " " + n1(loY + cur * .5 - mo * .45) + " " + n1(cx + mw * .4) + " " + n1(loY + cur * .5 - 2) + " Z" : "");
    const dm = S.dim > .3 && !oo;
    set(EL.dL, "d", dm ? "M" + n1(lx - 3) + " " + n1(ly - 5) + " Q" + n1(lx - 6) + " " + n1(ly) + " " + n1(lx - 3) + " " + n1(ly + 5) : "");
    set(EL.dR, "d", dm ? "M" + n1(rx + 3) + " " + n1(ry - 5) + " Q" + n1(rx + 6) + " " + n1(ry) + " " + n1(rx + 3) + " " + n1(ry + 5) : "");
    // extras: zz, ?, spark, sweat, thought dots, tears of laughter
    set(EL.xz, "opacity", n1(S.hz)); set(EL.xz, "transform", "translate(0 " + n1(-mot * ((Tt * 4) % 6)) + ")");
    set(EL.xq, "opacity", n1(S.hq)); set(EL.xq, "transform", "rotate(" + n1(mot * Math.sin(Tt * 1.6) * 8) + " 214 98)");
    set(EL.xs, "opacity", n1(S.hs * (.75 + mot * .25 * Math.sin(Tt * 4))));
    set(EL.xw, "opacity", n1(S.hw * .8)); set(EL.xd, "opacity", n1(S.hd * .85)); set(EL.xt, "opacity", n1(S.ht * .75));
    // antenna: pulsing red alarm, blinking yellow thinking, a short flash when surprised (the colour: tick)
    let gr = 15, go = .35, bo = 1;
    const st = CUR.st;
    if (!calm) {
      if (st === "alarm") { const p = .5 + .5 * Math.sin(ms / 130); gr = 13 + p * 8; go = .2 + p * .55; }
      else if (st === "think") { bo = Math.floor(ms / 450) % 2 ? .35 : 1; go = .35 * bo; }
      else if (st === "talk") { gr = 14 + A.mv * 5; }
      else if (st === "idle" && CUR.m === "surprised" && ms - A.flash < 900) { const p = 1 - (ms - A.flash) / 900; gr = 15 + p * 10; go = .35 + p * .6; }
      else go = .27 + .08 * Math.sin(ms / 600);
    }
    set(EL.glow, "r", n1(gr)); set(EL.glow, "opacity", n1(go)); set(EL.ball, "opacity", bo);
  }
  function loop() { RAF = 0; if (!ON || document.hidden || !BUILT) return; frame(performance.now()); RAF = requestAnimationFrame(loop); }
  function kick() { if (!RAF && ON && !document.hidden && BUILT) RAF = requestAnimationFrame(loop); }
  function label() { const b = $i("mf-btn"); if (b) b.setAttribute("aria-label", T("Claude's face") + ": " + T(MNAME[CUR.m] || "happy") + " · " + T(SNAME[CUR.st] || "Claude is ready") + " · " + T("Tap to read the last answer")); }
  function state(now) {
    if (ALARM) return "alarm";
    if (SPK.on || PITALK) return "talk";
    const go = $i("cc-go"); if (go && go.classList.contains("stop")) return now - TOOLT < 4000 ? "tool" : "think";
    const mic = $i("cc-mic"); if (mic && mic.classList.contains("rec")) return "listen";
    return now - LAST > SLEEP_MS ? "sleep" : "idle";
  }
  function tick() {
    if (!ON || document.hidden || !BUILT) return;
    const now = Date.now(), st = state(now), idle = now - LAST;
    if (st === "idle" && idle > SLEEP_MS - YAWN_MS - 400 && !A.yawned && !STILL) { A.yawned = true; A.yawn = now; }   // a yawn, then asleep
    if (idle < SLEEP_MS - YAWN_MS - 400) A.yawned = false;
    if (st !== "idle") A.yawn = 0;
    const m = st === "sleep" ? "sleeping" : st === "alarm" ? "worried" : (st === "think" || st === "tool") && !GOT ? "thinking" : MOOD;
    if (m !== CUR.m) { if (m === "surprised") A.flash = now; CUR.m = m; A.sac = 0; $i("mf-svg").setAttribute("data-mood", m); label(); }
    if (st !== CUR.st) { CUR.st = st; $i("mf-svg").setAttribute("data-state", st); $i("mf-st-t").textContent = T(SNAME[st]); label(); }
    const col = st === "idle" ? MCOL[m] || MCOL.happy : COL[st];
    if (col !== CUR.col) { CUR.col = col; set(EL.ball, "fill", col); set(EL.glow, "fill", col); $i("mf-st-i").style.background = col; $i("mf-svg").setAttribute("data-ant", col); }
    const cm = $i("cc-mic"), mm = $i("mf-mic");
    if (cm && mm) { mm.hidden = cm.hidden; mm.classList.toggle("rec", cm.classList.contains("rec")); $i("mf-hint").textContent = cm.hidden ? T("No speech recognition here - type your message below.") : ""; }
    const sb = $i("mf-sub"), s = SPK.on && SPK.plain ? SPK.plain : TXT.length > 400 ? "… " + TXT.slice(-400) : TXT;
    sb.hidden = !SUB || !s.trim(); if (SUB && sb.textContent !== s) { sb.textContent = s; sb.scrollTop = sb.scrollHeight; }
    kick();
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
  function lookAt(e) {                                       // a tap on the face: the eyes follow the finger for a moment
    if (RM.matches) return;
    const sv = $i("mf-svg"), r = sv && sv.getBoundingClientRect(); if (!r || !r.width) return;
    const x = (e.clientX - r.left) / r.width * 280, y = (e.clientY - r.top) / r.height * 300;
    A.look = {x: cl((x - 140) / 8, -9, 9), y: cl((y - 142) / 8, -6, 6), until: Date.now() + 1200};
  }
  function build() {
    if (BUILT || !$i("cc-chat")) return BUILT;
    const st = document.createElement("style"); st.textContent = CSS; document.head.appendChild(st);
    const s = document.createElement("section"); s.id = "cc-face"; s.hidden = true;
    s.innerHTML = '<button type="button" class="mf-btn" id="mf-btn"><svg id="mf-svg" viewBox="0 0 280 300" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">' + SVG + '</svg></button>' +
      '<span class="mf-st"><i id="mf-st-i"></i><span id="mf-st-t"></span></span>' +
      '<div class="mf-row"><button type="button" class="mf-mic sec" id="mf-mic">🎙</button><button type="button" class="sec" id="mf-subbtn">📝 <span data-i18n="Subtitles">Subtitles</span></button></div>' +
      '<p class="mf-hint" id="mf-hint"></p><div class="mf-sub" id="mf-sub" aria-live="polite" hidden></div>';
    const chat = $i("cc-chat"); chat.parentNode.insertBefore(s, chat);
    EL = {head: $i("mf-head"), ball: $i("mf-ball"), glow: $i("mf-glow"), mclip: $i("mf-mclip")};
    ["bL", "bR", "eyeL", "eyeR", "iL", "iR", "pL", "pR", "hL", "hR", "uL", "uR", "lL", "lR", "hrL", "hrR", "eUL", "eUR", "lnL", "lnR", "ckL", "ckR",
     "mIn", "tng", "tth", "mUp", "mLo", "dL", "dR", "xz", "xq", "xs", "xw", "xd", "xt"].forEach(k => { EL[k] = $i("mf-" + k); });
    const ov = document.createElement("div"); ov.id = "mf-text"; ov.hidden = true; ov.setAttribute("role", "dialog"); ov.setAttribute("aria-modal", "true");
    ov.innerHTML = '<div><div class="mf-th"><b data-i18n="Last answer">Last answer</b><button type="button" class="sec" id="mf-text-x">✕</button></div><div class="cc-md" id="mf-text-b"></div></div>';
    document.body.appendChild(ov);
    ov.addEventListener("click", e => { if (e.target === ov) ov.hidden = true; });
    $i("mf-text-x").onclick = () => { ov.hidden = true; $i("mf-btn").focus(); };
    document.addEventListener("keydown", e => { if (e.key === "Escape" && !ov.hidden) ov.hidden = true; });
    $i("mf-btn").onclick = showText;
    $i("mf-btn").addEventListener("pointerdown", lookAt);
    const mic = $i("mf-mic"), fwd = type => { const m = $i("cc-mic"); if (!m) return; let ev;
      try { ev = new PointerEvent(type, {bubbles: true, cancelable: true}); } catch (x) { ev = new Event(type, {bubbles: true, cancelable: true}); } m.dispatchEvent(ev); };
    mic.addEventListener("pointerdown", e => { e.preventDefault(); LAST = Date.now(); fwd("pointerdown"); });
    ["pointerup", "pointerleave", "pointercancel"].forEach(n => mic.addEventListener(n, e => { e.preventDefault(); fwd(n); }));
    mic.addEventListener("contextmenu", e => e.preventDefault());
    $i("mf-subbtn").onclick = () => { SUB = !SUB; LS.set("mw-cc-face-sub", SUB ? "1" : "0"); $i("mf-subbtn").setAttribute("aria-pressed", SUB ? "true" : "false"); tick(); };
    $i("mf-subbtn").setAttribute("aria-pressed", SUB ? "true" : "false");
    ["pointerdown", "keydown"].forEach(n => document.addEventListener(n, () => { LAST = Date.now(); }, {capture: true, passive: true}));
    BUILT = true; CUR.m = ""; return true;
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
    document.querySelectorAll("#cc-face [data-i18n], #mf-text [data-i18n]").forEach(e => { e.textContent = T(e.getAttribute("data-i18n")); });
    if (ON) { LAST = Date.now(); CUR.st = ""; tick(); frame(performance.now()); poll(); if (user) scrollTo(0, 0); }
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
    setInterval(tick, 70); POLL = setInterval(poll, 5000);
    document.addEventListener("visibilitychange", () => { if (!document.hidden && ON) { A.last = 0; poll(); tick(); } });   // hidden: no frames (battery)
    setTimeout(() => apply(false), 600);                       // labels after initAppearance (the language)
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
  const now1 = () => { tick(); if (BUILT && ON) frame(performance.now()); };
  return {on: () => ON, job: job, moods: MOODS, toggle: toggle,
          show: m => { MOOD = MOODS.includes(m) ? m : "happy"; GOT = true; LAST = Date.now(); now1(); },
          info: () => ({st: CUR.st, mood: CUR.m, on: ON, speak: SPK.on, env: !!SPK.env, boundary: SPK.nb, txt: TXT, ant: CUR.col, frames: FR,
                        rm: !!RM.matches, head: A.head, gaze: [n1(A.gx), n1(A.gy)], look: !!(A.look && Date.now() < A.look.until), yawn: !!A.yawn, blinks: A.nb}),
          test: o => { if ("alarm" in o) ALARM = !!o.alarm; if ("idle" in o) LAST = Date.now() - o.idle; if ("still" in o) STILL = !!o.still;
                       if ("tool" in o) TOOLT = o.tool ? Date.now() : 0; CUR.st = ""; CUR.col = ""; now1(); }};
})();
"""
CLAUDE_GESICHT_PY = r'''CCG_MOODS = ("happy", "thinking", "worried", "surprised", "tired", "talking", "proud", "embarrassed", "laughing", "love", "sleeping", "confused",
             "skeptical")
CCG_ALIAS = {"froh": "happy", "fröhlich": "happy", "frohlich": "happy", "nachdenklich": "thinking", "denkt": "thinking", "besorgt": "worried",
             "überrascht": "surprised", "ueberrascht": "surprised", "müde": "tired", "muede": "tired", "spricht": "talking", "stolz": "proud",
             "verlegen": "embarrassed", "lachend": "laughing", "lacht": "laughing", "verliebt": "love", "schläft": "sleeping", "schlaeft": "sleeping",
             "verwirrt": "confused", "joy": "happy", "smile": "happy", "think": "thinking", "sad": "worried", "sleepy": "tired", "laugh": "laughing",
             "shy": "embarrassed", "in love": "love", "asleep": "sleeping", "sleep": "sleeping", "speaking": "talking",
             "skeptisch": "skeptical", "sceptical": "skeptical", "doubtful": "skeptical", "zweifelnd": "skeptical"}
CC_FACE_SYS = ("The user sees you as an animated robot face and hears your answer. Begin every answer with exactly one mood tag in square brackets, "
               "e.g. [face:happy], chosen from: happy, thinking, worried, surprised, tired, talking, proud, embarrassed, laughing, love, sleeping, "
               "confused, skeptical - the one that fits your answer best. The tag is removed before the user sees or hears the answer; never mention it.")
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
    "skeptical": ("skeptisch", "sceptique", "scettico", "sceptic"),
    "Claude is ready": ("Claude ist bereit", "Claude est prêt", "Claude è pronto", "Claude è pront"),
}
for _k, _v in CCG_TX.items():
    DE.setdefault(_k, _v[0])
    for _i, _L in enumerate(("fr", "it", "rm")):
        TRX[_L].setdefault(_k, _v[_i + 1])
_CCG_DE = {_k: DE.get(_k, _k) for _k in CCG_TX}

# ---- the manual: a short section after «Chatten mit Claude» ----------------------------------------------------------------------
_HELP_CCG = {
    "de": ('<section id="claude-face" data-icon="🙂"><h2>Claude als Gesicht</h2><ul>'
           '<li><b>Umschalten:</b> im Chat unten in der Knopfreihe 🙂 – statt der Nachrichten erscheint ein sprechender Roboter; 💬 schaltet zurück (Modell, Vorlesen und '
           'Werkzeuge stellst du im Chat ein). Nur am Handy / im Browser; das Gerät merkt sich die Wahl.</li>'
           '<li><b>Sprechen:</b> 🎙 unter dem Gesicht gedrückt halten (wie im Chat), oder unten tippen. Claude antwortet kurz und liest vor '
           '(Vorlesen mindestens «Handy»); der Mund bewegt sich im Takt. Tippen aufs Gesicht zeigt die letzte Antwort als Text, 📝 blendet Untertitel ein.</li>'
           '<li><b>Ausdruck:</b> Claude wählt ihn selbst (fröhlich, nachdenklich, besorgt, überrascht, müde, spricht, stolz, verlegen, lachend, verliebt, '
           'schläft, verwirrt, skeptisch) – Augen, Brauen, Mund und Kopf bewegen sich wie bei einem Menschen. <b>Antenne:</b> rot Alarm, grün spricht, '
           'violett Internet / Werkzeug, gelb denkt nach, blau hört zu, grau schläft; sonst die Farbe des Gefühls (z. B. orange fröhlich, rosa verliebt, '
           'türkis nachdenklich).</li>'
           '</ul></section>\n'),
    "en": ('<section id="claude-face" data-icon="🙂"><h2>Claude as a face</h2><ul>'
           '<li><b>Switch:</b> 🙂 in the row of buttons below the chat – a talking robot instead of the messages; 💬 switches back (model, reading aloud and tools are set in the chat). '
           'Only on the phone / in the browser; the device remembers the choice.</li>'
           '<li><b>Talk:</b> hold 🎙 below the face (as in the chat), or type below. Claude answers briefly and reads aloud (reading at least «Phone»); '
           'the mouth moves with the voice. Tap the face to read the last answer, 📝 shows subtitles.</li>'
           '<li><b>Expression:</b> Claude chooses it (happy, thoughtful, worried, surprised, tired, talking, proud, embarrassed, laughing, in love, asleep, '
           'confused, skeptical) – eyes, brows, mouth and head move like a person’s. <b>Antenna:</b> red alarm, green speaks, violet internet / tool, '
           'yellow thinks, blue listens, grey asleep; otherwise the colour of the mood (e.g. orange happy, pink in love, turquoise thoughtful).</li>'
           '</ul></section>\n'),
    "fr": ('<section id="claude-face" data-icon="🙂"><h2>Claude en visage</h2><ul>'
           '<li>🙂 en bas de la discussion (rangée de boutons) : un robot qui parle à la place des messages ; 💬 pour revenir. Seulement sur le téléphone / le navigateur.</li>'
           '<li>Maintenir 🎙 sous le visage ou écrire en bas ; Claude répond brièvement et lit à voix haute, la bouche bouge avec la voix. Toucher le visage '
           'affiche la dernière réponse, 📝 les sous-titres.</li>'
           '<li>Claude choisit l’expression. Antenne : rouge alarme, vert parle, violet internet / outil, jaune réfléchit, bleu écoute, gris dort ; sinon la couleur de l’humeur.</li>'
           '</ul></section>\n'),
    "it": ('<section id="claude-face" data-icon="🙂"><h2>Claude come volto</h2><ul>'
           '<li>🙂 in basso nella chat (fila dei pulsanti): un robot che parla al posto dei messaggi; 💬 per tornare. Solo sul telefono / nel browser.</li>'
           '<li>Tieni premuto 🎙 sotto il volto o scrivi in basso; Claude risponde in breve e legge ad alta voce, la bocca si muove con la voce. Tocca il '
           'volto per l’ultima risposta, 📝 per i sottotitoli.</li>'
           '<li>Claude sceglie l’espressione. Antenna: rosso allarme, verde parla, viola internet / strumento, giallo riflette, blu ascolta, grigio dorme; altrimenti il colore dell’umore.</li>'
           '</ul></section>\n'),
    "rm": ('<section id="claude-face" data-icon="🙂"><h2>Claude sco fatscha</h2><ul>'
           '<li>🙂 sut en il chat (retscha da buttuns): in robot che discurra empè dals messadis; 💬 per turnar. Mo sin il telefonin / en il navigatur.</li>'
           '<li>Tegnair smatgà 🎙 sut la fatscha u scriver sutvart; Claude respunda curt e legia avant, la bucca sa mova cun la vusch. Tutgar la fatscha '
           'mussa l’ultima resposta, 📝 ils suttitels.</li>'
           '<li>Claude tscherna l’expressiun. Antenna: cotschen alarm, verd discurra, violet internet / utensil, mellen pensa, blau taidla, grisch dorma; uschiglio la colur da l’umur.</li>'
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
    assert "/*CCFACE*/" in CLAUDE_CHAT_PAGE and 'id="cc-face-in"' in CLAUDE_CHAT_PAGE and 'id="claude-face"' in HELP_PAGE
    out = render_page(CLAUDE_CHAT_PAGE, "more")
    assert "window.MWFACE" in out and "/*CCFACE*/" not in out and all(("'" + m + "'") in CLAUDE_FACE_JS or ('"' + m + '"') in CLAUDE_FACE_JS for m in CCG_MOODS)
    assert ccg_split("[face:proud] Hallo") == ("proud", "Hallo") and ccg_split("  [Gesicht: Verlegen]\n\nJa") == ("embarrassed", "Ja")
    assert ccg_split("[gesicht:skeptisch] Na ja") == ("skeptical", "Na ja") and len(CCG_MOODS) == 13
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
    return "mood tag only in the face mode, removed from the page / the voice, visible text only grows, 13 moods, texts, manual"


SELFTEST_EXTRA.append(("Chat with Claude as a face: mood tag, page, texts (639zzzzk_claude_zz_gesicht)", ccg_selftest))
'''
zd_exec(CLAUDE_GESICHT_PY, '639zzzzk_claude_zz_gesicht.py')
