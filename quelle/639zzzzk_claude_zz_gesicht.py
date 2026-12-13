#@ MoveEye – Teil 639zzzzk_claude_zz_gesicht: «Chatten mit Claude» als sprechendes Gesicht (nur Handy / Browser): Umschalter 🙂 ⇄ 💬 im Chat-Kopf, Bildschirm-Roboter (v3: Rahmen, Bildschirm, Antennen-Lampe, Seitenlichter, Ober- / Unterlider, bewegliche Brauen), 19 Gefühle aus einer Wertetabelle (Claude wählt sie mit einer Markierung am Antwortanfang, MoveEye entfernt sie), weiche Übergänge, Blinzeln, Equalizer-Mund beim Sprechen, Untertitel. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: blinki, programm
#@ Einstieg: _pf_ccg() (PAGE_FILTERS), ccg_mood(), ccg_split(), ccg_req_face()
#@ Überschreibt: cc_ask (639zzzzk_claude_z_regeln), cc_conv_view (639zzzzk_claude_x_vorschau), cc_job_view (639zzzzk_claude_chat), cc_messages
#@    (639zzzzk_claude_werkzeuge), cc_state (639zzzzk_claude_werkzeuge), ccv_units (639zzzzk_claude_sprache)
#@ Startet: –
#@ Tests: werkzeuge/claude_gesicht_c_test.py, werkzeuge/claude_gesicht_test.py, werkzeuge/claude_sprechmodus_test.py, werkzeuge/dateimanager_test.py,
#@    werkzeuge/schliessen_alle_test.py, bkfrag_selftest, bks_selftest, ccg_selftest
#@ Entscheide: Gesicht-Modus nur auf /claude, Vorschlag A (Besitzer 05.12.2026); v2 «menschlicher» (05.12.2026); neuer Roboterkopf ohne Wangen
#@    (08.12.2026); Untertitel aus = Kopf füllt den Bildschirm; Untertitel ohne Ampel / Emojis (Besitzer 12.12.2026)
# ----------------------------------------------------------------------------
# Auftrag des Besitzers (Fragebogen 04.12.2026 23:50, Skizzen 05.12.2026, Vorschlag A; zum Bauen freigegeben 05.12.2026):
#  Wo         nur die Seite /claude im Browser / am Handy: Knopf 🙂 im Kopf schaltet vom Chat zum Gesicht, 💬 zurück (pro Gerät
#             gemerkt, localStorage «mw-cc-face», WEB_UI_LOCAL ab 4.66.3). Nicht am Pi-Bildschirm, nicht im Simulator. Der Chat läuft darunter unverändert weiter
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
#  Bedienung  🎙 der Eingabe-Leiste unten (ab 4.66.0 keine eigene 🎙 neben dem Gesicht mehr – Besitzer 09.12.2026 «doppelt»);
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
#  v3         Auftrag «2026-12-08_roboter-gesicht» (Fragebogen des Besitzers 08.12.2026, Vorlage des Koordinators): neues Gesicht – Rahmen
#             #1b2030, Bildschirm #0b0f19 mit blauem Rand #3b82f6, kleine Antenne mit Lampe (orange #f59e0b, grün #4ade80 beim Sprechen;
#             Alarm / Werkzeug / denkt / hört zu / schläft wie bisher), Seitenlichter links / rechts (blau, beim Sprechen hell #5fd0ff),
#             KEINE Wangen (auch keine Grübchen, Zähne, Zunge). Augen #dff4ff mit blauer Pupille #1e88e5 und Glanzpunkt, Ober- und Unterlid
#             (dunkel, Lidlinie #5fd0ff), bewegliche Brauen (Lage, Neigung innen hoch / tief, Krümmung). Mund: weiche Linie (Krümmung),
#             «O» bei überrascht; beim Sprechen 6 Equalizer-Balken nach dem Pegel. 19 Gefühle in EINER Tabelle (EX): ruhig, freudig,
#             nachdenklich, überrascht, traurig, verlegen, konzentriert, schlafend, neugierig, stolz, müde, erleichtert, verwirrt, aufgeregt
#             und die bisherigen besorgt, spricht, lachend, verliebt, skeptisch. Ohne Markierung: ruhig (bisher fröhlich), Fehler: traurig.
#             Übergänge ~0.4 s, Blinzeln alle 2,5–6 s (manchmal doppelt), kleine Blicksprünge (beim Zuhören öfter).
# Test: werkzeuge/claude_gesicht_test.py (Ersatz-Cloud, Handy 390 × 844: 19 Gefühle, Umschalter, Markierung weg, Antennen-Farben, Equalizer,
#       Untertitel, letzte Antwort, keine JS-Fehler; Bildschirmfotos mit --bilder).
# ----------------------------------------------------------------------------
# Seite: ein Literal (Zusatz-ZIP), eingesetzt an /*CCFACE*/ der Seite /claude (Teil 639zzzzk_claude_chat_seite). Programmtext: ein Literal
# (zd_exec) - ohne ZIP gibt es den Chat nicht; nichts davon gehört zu Start, Schutz, Alarm, Update oder Reparatur.
CLAUDE_FACE_JS = r"""// MWFACE (639zzzzk_claude_zz_gesicht): the talking face instead of the chat - only phone / browser. Static SVG of our own, never HTML of an answer.
// v3 (owner 08.12.2026): new robot head - dark frame, screen with a blue edge, small antenna with a lamp, side lights; round light eyes with a
// blue pupil and a glint, upper and lower lids with a light lid line, movable brows (height, inner end up / down, arch); a soft mouth line
// («O» when surprised), equalizer bars while speaking. 19 moods as ONE table of values, soft transitions (~0.4 s), natural blinks, glances.
window.MWFACE = window.MWFACE || (function () {
  const $i = id => document.getElementById(id);
  const T = s => { try { return t(s); } catch (e) { return s; } };
  const LS = {get: (k, d) => { try { const v = localStorage.getItem(k); return v == null ? d : v; } catch (e) { return d; } },
              set: (k, v) => { try { localStorage.setItem(k, v); } catch (e) {} }, del: k => { try { localStorage.removeItem(k); } catch (e) {} }};
  const RM = (() => { try { return matchMedia("(prefers-reduced-motion: reduce)"); } catch (e) { return {matches: false}; } })();
  const R = Math.random, n1 = v => Math.round(v * 10) / 10, cl = (v, a, b) => Math.max(a, Math.min(b, v)), ease = (a, b, k) => a + (b - a) * k;
  const MOODS = ["calm", "happy", "thinking", "surprised", "sad", "embarrassed", "focused", "sleeping", "curious", "proud", "tired", "relieved",
                 "confused", "excited", "worried", "talking", "laughing", "love", "skeptical"];
  const MNAME = {calm: "calm", happy: "happy", thinking: "thoughtful", surprised: "surprised", sad: "sad", embarrassed: "embarrassed", focused: "focused",
                 sleeping: "asleep", curious: "curious", proud: "proud", tired: "tired", relieved: "relieved", confused: "confused", excited: "excited",
                 worried: "worried", talking: "talking", laughing: "laughing", love: "in love", skeptical: "skeptical"};
  // antenna lamp: the state wins over the mood - alarm > speaks (green) > internet / tool > thinks > listens > asleep; otherwise the mood's colour
  const OR = "#f59e0b", COL = {alarm: "#ff4d4d", talk: "#4ade80", tool: "#b07cff", think: "#ffd23f", listen: "#4fa3ff", sleep: "#7a8496"};
  const MCOL = {calm: OR, happy: OR, laughing: OR, proud: OR, talking: OR, excited: OR, relieved: OR, love: "#ff7aa8", embarrassed: "#ff7aa8",
                surprised: "#9fe6ff", curious: "#9fe6ff", worried: "#ffb020", sad: "#8ea0bf", thinking: "#2ed3c6", skeptical: "#2ed3c6", confused: "#2ed3c6",
                focused: "#2ed3c6", tired: "#8ea0bf", sleeping: "#7a8496"};
  const SNAME = {listen: "Claude listens", think: "Claude thinks", tool: "Claude uses the internet or a tool", talk: "Claude speaks", alarm: "Alarm!",
                 sleep: "Claude sleeps", idle: "Claude is ready"};
  const SLEEP_MS = 120000, YAWN_MS = 3200, C = "#5fd0ff", PINK = "#ff7aa8", SCR = "#0b0f19", FRAME = "#1b2030", BLUE = "#3b82f6", WHITE = "#dff4ff",
        PUP = "#1e88e5";
  const EY = 62, MY = 104, EYES = [[48, "L", -1], [92, "R", 1]];   // the face (screen) 140 × 140: eyes at (48, 62) / (92, 62) r 13, mouth at y 104
  // ---- the moods: ONE table of values. by brows dy (- = up), ba brow angle in degrees (+ = inner end up), bc brow arch; bly / bla and bry / bra
  //      extra for the left / right brow; lt upper lid 0..1, lb lower lid 0..1; er eye radius; px / py pupil shift, pr pupil radius; mc mouth curve
  //      (+ = smile), mw half width, mx shift, mt crooked, mo «O» 0..1; tilt head (deg), bnc bouncing;
  //      extras 0..1: hz zz, hq ?, hh heart eyes, hs spark, hw sweat drop, hd thought dots, ht tears of laughter. No cheeks (owner 08.12.2026).
  const P0 = {by: 0, ba: 0, bc: 2, bly: 0, bla: 0, bry: 0, bra: 0, lt: .12, lb: 0, er: 13, px: 0, py: 0, pr: 6, mc: 4, mw: 14, mx: 0, mt: 0, mo: 0,
              tilt: 0, bnc: 0, hz: 0, hq: 0, hh: 0, hs: 0, hw: 0, hd: 0, ht: 0};
  const KEYS = Object.keys(P0);
  const EX = {
    calm:        {lt: .15, mc: 4},
    happy:       {by: -5, bc: 6, lt: .05, lb: .42, mc: 14, mw: 16},
    thinking:    {bly: -9, bla: -6, lt: .28, px: -4, py: -5, mc: 1, mw: 7, mx: 8, mt: 1.5, tilt: -3, hd: 1},
    surprised:   {by: -10, bc: 4, lt: 0, er: 15, pr: 4, mo: 1, mw: 8, mc: 0},
    sad:         {ba: 16, lt: .38, py: 4, mc: -10, mw: 13, tilt: 2},
    embarrassed: {ba: 8, lt: .42, lb: .18, px: 5, py: 5, mc: 3, mw: 9, mx: -3, tilt: 5},
    focused:     {by: 3, ba: -14, bc: 0, lt: .45, lb: .15, mc: 0, mw: 11},
    sleeping:    {by: 3, bc: 1, lt: 1, lb: .1, mc: 2, mw: 8, tilt: 6, hz: 1},
    curious:     {bly: -9, bla: 4, bry: -2, lt: 0, er: 14, px: 3, py: -2, mc: 5, mw: 9, mt: -2, tilt: 7},
    proud:       {by: -2, ba: -5, bc: 3, lt: .35, lb: .22, py: -2, mc: 11, mw: 15, mt: -2.5, tilt: -5, hs: 1},
    tired:       {by: 3, ba: -3, bc: 1, lt: .6, lb: .1, py: 2, mc: 0, mw: 11, tilt: 4},
    relieved:    {by: -3, ba: 9, bc: 4, lt: .38, lb: .25, py: -1, mc: 9, mw: 15},
    confused:    {bly: -10, bla: -4, bry: 2, bra: 8, lt: .15, px: 3, py: -2, mc: -2, mw: 10, mt: 3.5, tilt: 8, hq: 1},
    excited:     {by: -8, bc: 6, lt: 0, lb: .2, er: 14.5, pr: 6.5, mc: 18, mw: 18, bnc: 1, hs: 1},
    worried:     {by: -2, ba: 12, lt: .2, py: 2, mc: -5, mw: 12, hw: 1},
    talking:     {by: -2, lt: .1, lb: .1, mc: 6, mw: 14},
    laughing:    {by: -6, bc: 6, lt: .1, lb: .6, mc: 20, mw: 18, tilt: -4, ht: 1},
    love:        {by: -4, bc: 5, lb: .3, mc: 12, mw: 14, tilt: 5.5, hh: 1},
    skeptical:   {bly: 3, bla: -8, bry: -8, bra: -2, lt: .3, lb: .15, px: -3, mc: 0, mw: 11, mt: 3.5, tilt: -3}
  };
  const tg = m => Object.assign({}, P0, EX[m] || EX.calm);
  const ln = (id, w) => '<path id="' + id + '" fill="none" stroke="' + C + '" stroke-width="' + w + '" stroke-linecap="round"/>';
  const eye = (s, x) => '<g id="mf-eye' + s + '"><circle id="mf-w' + s + '" cx="' + x + '" cy="' + EY + '" r="13" fill="' + WHITE + '"/>' +
    '<circle id="mf-p' + s + '" cx="' + x + '" cy="' + EY + '" r="6" fill="' + PUP + '"/><circle id="mf-h' + s + '" r="2" fill="#fff"/></g>' +
    '<g id="mf-lid' + s + '" clip-path="url(#mf-k' + s + ')"><path id="mf-u' + s + '" fill="' + SCR + '"/><path id="mf-l' + s + '" fill="' + SCR + '"/>' +
    ln("mf-eU" + s, 2) + ln("mf-eD" + s, 1.6) + '</g>';
  const heart = s => '<path id="mf-hr' + s + '" fill="' + PINK + '" d="M0 16 C-26 -2 -15 -24 0 -10 C15 -24 26 -2 0 16 Z" opacity="0"/>';
  const SVG = '<defs><clipPath id="mf-scr"><rect x="30" y="54" width="140" height="140" rx="20"/></clipPath>' +
    '<clipPath id="mf-kL"><circle id="mf-kcL" cx="48" cy="' + EY + '" r="14"/></clipPath><clipPath id="mf-kR"><circle id="mf-kcR" cx="92" cy="' + EY + '" r="14"/></clipPath></defs>' +
    '<g id="mf-head"><line x1="100" y1="41" x2="100" y2="24" stroke="#2a3245" stroke-width="4" stroke-linecap="round"/>' +
    '<circle id="mf-glow" cx="100" cy="18" r="11" opacity=".35"/><circle id="mf-ball" cx="100" cy="18" r="6"/>' +
    '<rect x="6" y="98" width="13" height="52" rx="6" fill="' + FRAME + '"/><rect x="181" y="98" width="13" height="52" rx="6" fill="' + FRAME + '"/>' +
    '<rect id="mf-slL" x="9" y="106" width="6" height="36" rx="3" fill="' + BLUE + '" opacity=".55"/>' +
    '<rect id="mf-slR" x="185" y="106" width="6" height="36" rx="3" fill="' + BLUE + '" opacity=".55"/>' +
    '<rect x="16" y="40" width="168" height="168" rx="30" fill="' + FRAME + '"/>' +
    '<rect x="30" y="54" width="140" height="140" rx="20" fill="' + SCR + '" stroke="' + BLUE + '" stroke-width="2.5"/>' +
    '<g clip-path="url(#mf-scr)"><g transform="translate(30 54)"><g id="mf-face">' +
    ln("mf-bL", 4) + ln("mf-bR", 4) + eye("L", 48) + eye("R", 92) + heart("L") + heart("R") +
    ln("mf-m", 3.5) + '<path id="mf-mO" fill="' + SCR + '" stroke="' + C + '" stroke-width="3" opacity="0"/>' +
    '<g id="mf-eq" opacity="0">' + [0, 1, 2, 3, 4, 5].map(i => '<rect id="mf-q' + i + '" width="3.6" height="2" rx="1.8" fill="' + C + '"/>').join("") + '</g>' +
    '<g id="mf-xz" opacity="0"><text class="tx" x="104" y="32" font-size="10">z</text><text class="tx" x="111" y="23" font-size="13">z</text><text class="tx" x="119" y="13" font-size="16">Z</text></g>' +
    '<text id="mf-xq" class="tx" x="114" y="36" font-size="22" opacity="0">?</text>' +
    '<path id="mf-xs" d="M18 12 L20 18 L26 20 L20 22 L18 28 L16 22 L10 20 L16 18 Z" fill="' + C + '" opacity="0"/>' +
    '<path id="mf-xw" d="M120 24 Q115 33 120 36 Q125 33 120 24 Z" fill="' + C + '" opacity="0"/>' +
    '<g id="mf-xd" fill="' + C + '" opacity="0"><circle cx="106" cy="32" r="2"/><circle cx="113" cy="24" r="2.6"/><circle cx="121" cy="15" r="3.2"/></g>' +
    '<g id="mf-xt" fill="' + C + '" opacity="0"><path d="M30 74 Q27 80 30 83 Q33 80 30 74 Z"/><path d="M110 74 Q107 80 110 83 Q113 80 110 74 Z"/></g>' +
    '</g></g></g></g>';
  const CSS = "#cc-face{display:flex;flex-direction:column;align-items:center;gap:10px;padding:2px 0 12px}#cc-face[hidden]{display:none}" +
    ".mf-flow,.mf-col{width:100%;display:flex;flex-direction:column;align-items:center;gap:10px}" +
    "html.cc-face-on #cc-chat,html.cc-face-on #cc-intro,html.cc-face-on .cc-tools,html.cc-face-on #cc-vc,html.cc-face-on #cc-tl{display:none!important}" +
    ".mf-btn{all:unset;cursor:pointer;display:block;width:min(66vw,34vh,340px);-webkit-tap-highlight-color:transparent;border-radius:28px}" +
    ".mf-btn:focus-visible{outline:3px solid #4f8cff;outline-offset:4px}#mf-svg{display:block;width:100%;height:auto;overflow:visible}" +
    "#mf-svg .tx{fill:" + C + ";font-weight:700;font-family:system-ui,sans-serif}" +
    ".mf-st{display:inline-flex;align-items:center;gap:8px;font-size:14px;color:var(--mut);min-height:22px}.mf-st i{width:11px;height:11px;border-radius:50%;flex:none}" +
    ".mf-sub{width:100%;max-width:560px;box-sizing:border-box;max-height:4.5em;overflow:auto;text-align:center;font-size:17px;line-height:1.45;background:var(--panel);" +
    "border:1px solid var(--line);border-radius:14px;padding:8px 12px;white-space:pre-wrap;overflow-wrap:anywhere}.mf-sub[hidden]{display:none}" +
    ".mf-row{display:flex;gap:12px;align-items:center;justify-content:center;flex-wrap:wrap}" +
    ".mf-row button.sec{min-height:44px;border-radius:12px;padding:0 14px;font-size:15px}" +
    ".mf-row button[aria-pressed=true]{outline:2px solid var(--acc);outline-offset:-2px}.mf-hint{margin:0;font-size:13px;color:var(--mut);text-align:center;max-width:520px}.mf-hint:empty{display:none}" +
    "#mf-text{position:fixed;inset:0;z-index:58;background:rgba(0,0,0,.55);display:flex;align-items:flex-end;justify-content:center}#mf-text[hidden]{display:none}" +
    "#mf-text>div{background:var(--panel);color:var(--txt);width:100%;max-width:720px;max-height:80vh;overflow:auto;border-radius:18px 18px 0 0;padding:12px 16px calc(16px + env(safe-area-inset-bottom));box-sizing:border-box}" +
    ".mf-th{display:flex;align-items:center;gap:8px;margin:0 0 8px}.mf-th b{flex:1}.mf-th button{min-height:44px;min-width:44px;border-radius:12px}";
  let ON = LS.get("mw-cc-face", "0") === "1", SUB = LS.get("mw-cc-face-sub", "1") === "1", MOOD = "calm", GOT = true, JID = "", ACTN = 0, TOOLT = 0,
      LAST = Date.now(), TXT = "", ALARM = false, PITALK = false, CUR = {st: "", m: "", col: ""}, POLL = 0, BUILT = false, STILL = false, RAF = 0, FR = 0;
  const SPK = {on: false, gen: 0, env: null, t0: 0, tb: 0, nb: 0, plain: ""};
  // the living face: S = current parameters (eased towards the mood), A = motion (time, glances, blinks, syllables, yawn, finger)
  const S = tg("calm"), A = {T: 0, last: 0, bt: 1.5, dbl: false, nb: 0, sac: 0, sx: 0, sy: 0, gx: 0, gy: 0, mv: 0, nod: 0, eq: 0, q: [0, 0, 0, 0, 0, 0],
                               slc: "", yawn: 0, yawned: false, look: null, flash: 0, head: ""};
  let EL = {};
  const plain = s => String(s || "").replace(/```[\s\S]*?(```|$)/g, " ").replace(/\[([^\]\n]*)\]\([^)\s]*\)/g, "$1").replace(/[*_`#>|~]+/g, "").replace(/[ \t]+/g, " ");
  // Sprechmodus (owner 12.12.2026): the subtitle of the face shows no «Ampel:» line (and nothing after it) and no emojis / symbols
  const AMPEL = /(^|\n)[ \t>*_~#-]*(?:[^\w\n]{1,3}[ \t]*)?(?:ampel|traffic[ -]?light|feu tricolore|semaforo|semafor)[ \t*_]*:|[*_]*\b(?:ampel|traffic[ -]?light)\b[*_]*[ \t]*:[ \t*_]*(?:\u{1F534}|[\u{1F7E0}-\u{1F7EB}]|\u26AA|\u26AB)/iu;
  const SYM = /[\p{Extended_Pictographic}\u{1F1E6}-\u{1F1FF}\u{1F3FB}-\u{1F3FF}\u200D\u20E3\uFE0E\uFE0F\u2190-\u21FF]/gu;
  const spoken = s => { s = String(s || ""); const m = AMPEL.exec(s); if (m) s = s.slice(0, m.index); return s.replace(SYM, "").replace(/[ \t]+([.,!?;:])/g, "$1").replace(/[ \t]{2,}/g, " "); };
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
  // Web Audio (sentences one after the other without a gap, 639zzzzk_blinki_seite MWVoice.queue): the mouth follows the real sound
  const waOn = () => { const MV = window.MWVoice; return !!(MV && MV.speaking && MV.speaking()); };
  function level(now) {                                      // the voice's level 0..1: real sound (Web Audio) > WAV of Piper > word boundaries > a simple movement
    if (waOn()) { const v = window.MWVoice.level(); if (v !== null && v !== undefined) return v; }
    if (SPK.on && SPK.env) { const i = Math.floor((now - SPK.t0 - 150) / 40); return i >= 0 && i < SPK.env.length ? SPK.env[i] : 0; }
    if (SPK.on && SPK.nb) { const d = now - SPK.tb; return d < 260 ? 1 - d / 260 : 0.06; }
    return 0.45 + 0.4 * Math.sin(now / 95) * Math.sin(now / 41 + 1);
  }
  // ---- drawing: one frame of the living face ----
  const set = (e, a, v) => { if (e) e.setAttribute(a, v); };
  function brow(cx, side, dy, ang, cu, r) {                 // side -1 left / +1 right; ang + = the inner end higher; cu + = arched
    const a = ang * Math.PI / 180, h = 11, yc = EY - r - 9 + dy, dx = Math.cos(a) * h, dz = Math.sin(a) * h;
    return "M" + n1(cx - side * dx) + " " + n1(yc - dz) + " Q" + cx + " " + n1(yc - cu * 2) + " " + n1(cx + side * dx) + " " + n1(yc + dz);
  }
  function lids(cx, side, r, up, lo, sl) {                   // -> [upper lid, its line, lower lid, its line, closed 0..1]; sl + = the inner end higher
    const top = EY - r - 2, meet = EY + r * .3, lo0 = EY + r + 1 - lo * r * 1.3, cls = cl((up - .6) / .4, 0, 1);
    const yl = n1(lo0 > meet ? lo0 - (lo0 - meet) * cls * cls : lo0), yu = top + up * (Math.min(lo0, meet) - top), s = sl * (1 - cls);
    const xa = n1(cx - r - 3), xb = n1(cx + r + 3), ya = n1(yu - side * s), yb = n1(yu + side * s), ku = n1(yu + 3 + 3 * up), kl = n1(yl - 2 - lo * 10);
    return ["M" + xa + " " + n1(top - 6) + " L" + xb + " " + n1(top - 6) + " L" + xb + " " + yb + " Q" + cx + " " + ku + " " + xa + " " + ya + " Z",
            "M" + xa + " " + ya + " Q" + cx + " " + ku + " " + xb + " " + yb,
            "M" + xa + " " + n1(EY + r + 6) + " L" + xb + " " + n1(EY + r + 6) + " L" + xb + " " + yl + " Q" + cx + " " + kl + " " + xa + " " + yl + " Z",
            "M" + xa + " " + yl + " Q" + cx + " " + kl + " " + xb + " " + yl, cls];
  }
  function frame(now) {
    if (!BUILT) return;
    FR++;
    const dt = Math.min(.05, Math.max(0, (now - (A.last || now)) / 1000)); A.last = now; A.T += dt;
    const Tt = A.T, calm = STILL || RM.matches, mot = calm ? 0 : 1, speak = SPK.on || PITALK || waOn(), tp = tg(CUR.m || "calm"), ms = Date.now();
    const k = STILL ? 1 : 1 - Math.pow(.004, dt);               // soft change of mood: ~90 % in 0.4 s (also with reduced motion: no jumps)
    KEYS.forEach(x => { S[x] = ease(S[x], tp[x], k); });
    // yawn before falling asleep (mouth and eyes: also with reduced motion)
    let Y = 0;
    if (A.yawn && !STILL) { const p = (ms - A.yawn) / YAWN_MS; if (p >= 1) A.yawn = 0; else Y = Math.pow(Math.sin(Math.PI * p), .7); }
    // head: breathing + slow swaying + tilt by mood + nodding while speaking
    A.nod = calm ? 0 : ease(A.nod, speak ? Math.sin(Tt * 2.2) * 1.6 + Math.sin(Tt * 5.3) * .6 : 0, speak ? .2 : .05);
    const tilt = S.tilt * .6 + mot * (Math.sin(Tt * .43) * 1.1 + Math.sin(Tt * .17) * .7) - Y * 4 * mot;
    const bx = mot * Math.sin(Tt * .31) * 1.8, by = mot * (Math.sin(Tt * 1.1) * 1.2 - S.bnc * Math.abs(Math.sin(Tt * 6)) * 2.5) + A.nod - Y * 2 * mot;
    A.head = "translate(" + n1(bx) + " " + n1(by) + ") rotate(" + n1(tilt) + " 100 124)";
    set(EL.head, "transform", A.head);
    // glances: quick jumps, then hold; while listening small and often, while speaking more to the viewer; a tap: a short look at the finger
    let tx = 0, ty = 0;
    if (!calm) {
      if (A.look && ms < A.look.until) { tx = A.look.x; ty = A.look.y; }
      else { A.look = null;
        const lis = CUR.st === "listen";
        if (Tt > A.sac) { A.sac = Tt + (speak ? .6 : lis ? .45 : .9) + R() * (speak ? 1.2 : lis ? 1 : 2.4); const r = speak ? 1.2 : lis ? 1.6 : 2.6;
          A.sx = (R() * 2 - 1) * r; A.sy = (R() * 2 - 1) * r * .6; }
        tx = A.sx; ty = A.sy; }
    }
    const kg = calm ? 1 : 1 - Math.pow(.0005, dt);
    A.gx = ease(A.gx, tx, kg); A.gy = ease(A.gy, ty, kg);
    // blinking: every 2.5-6 s, sometimes twice (also with reduced motion; not in the test pictures, not asleep)
    let bl = 0;
    if (!STILL && CUR.m !== "sleeping") {
      if (Tt > A.bt) { const p = (Tt - A.bt) / .16;
        if (p < 1) bl = Math.sin(p * Math.PI);
        else { A.nb++; if (A.dbl) { A.dbl = false; A.bt = Tt + .14; } else { A.bt = Tt + 2.5 + R() * 3.5; A.dbl = R() < .2; } } }
    }
    const sp = speak && !calm ? Math.sin(Tt * 3) * .8 : 0;
    EYES.forEach(([cx, s, side]) => {
      const r = S.er + Y * .5, up = cl(S.lt + bl * (1 - S.lt) + (A.gy > 1.5 ? .06 : 0) + Y * .5, 0, 1), lo = cl(S.lb + bl * .1, 0, 1);
      set(EL["w" + s], "r", n1(r)); set(EL["kc" + s], "r", n1(r + 1.2));
      let ox = S.px + A.gx, oy = S.py + A.gy; const lim = Math.max(0, r - S.pr - 1.5), d = Math.hypot(ox, oy);
      if (d > lim) { ox *= lim / d; oy *= lim / d; }
      set(EL["p" + s], "cx", n1(cx + ox)); set(EL["p" + s], "cy", n1(EY + oy)); set(EL["p" + s], "r", n1(S.pr));
      set(EL["h" + s], "cx", n1(cx + ox + S.pr * .4)); set(EL["h" + s], "cy", n1(EY + oy - S.pr * .45)); set(EL["h" + s], "r", n1(Math.max(1.3, S.pr * .33)));
      const L = lids(cx, side, r, up, lo, S.ba * .18 + (side < 0 ? S.bla : S.bra) * .12);
      set(EL["u" + s], "d", L[0]); set(EL["eU" + s], "d", L[1]); set(EL["l" + s], "d", L[2]); set(EL["eD" + s], "d", L[3]);
      set(EL["eD" + s], "opacity", n1(Math.min(1, lo * 5) * (1 - L[4])));
      set(EL["b" + s], "d", brow(cx, side, S.by + (side < 0 ? S.bly : S.bry) - bl * 1.2 - Y * 3 + sp, S.ba + (side < 0 ? S.bla : S.bra), S.bc, r));
      set(EL["eye" + s], "opacity", n1(1 - S.hh)); set(EL["lid" + s], "opacity", n1(1 - S.hh));
      set(EL["hr" + s], "opacity", n1(S.hh));
      set(EL["hr" + s], "transform", "translate(" + cx + " " + EY + ") scale(" + (.5 + mot * .04 * Math.max(0, Math.sin(Tt * 7))).toFixed(3) + ")");
    });
    // mouth: a soft line (curve: smile / sad), «O» when surprised (and when yawning); speaking: 6 equalizer bars dance with the voice's level
    A.eq = STILL ? (speak ? 1 : 0) : ease(A.eq, speak ? 1 : 0, 1 - Math.pow(.002, dt));
    A.mv = speak ? ease(A.mv, cl(level(ms), 0, 1), .45) : ease(A.mv, 0, .3);
    const mx = 70 + S.mx, my = MY + 2 * Y, mw = S.mw * (1 - .4 * Y), mo = Math.max(S.mo, Y);
    set(EL.m, "d", "M" + n1(mx - mw) + " " + n1(my + S.mt) + " Q" + n1(mx) + " " + n1(my + S.mc * (1 - Y)) + " " + n1(mx + mw) + " " + n1(my - S.mt));
    set(EL.m, "opacity", n1((1 - mo) * (1 - A.eq)));
    const orx = 5 + S.mw * .12 + 2 * Y, ory = 6 + 4 * Y;
    set(EL.mO, "d", "M" + n1(mx - orx) + " " + n1(my) + " A" + n1(orx) + " " + n1(ory) + " 0 1 0 " + n1(mx + orx) + " " + n1(my) + " A" + n1(orx) + " " + n1(ory) + " 0 1 0 " + n1(mx - orx) + " " + n1(my) + " Z");
    set(EL.mO, "opacity", n1(mo * (1 - A.eq)));
    set(EL.eq, "opacity", n1(A.eq));
    if (A.eq > .01) for (let i = 0; i < 6; i++) {
      const env = [.6, .85, 1, 1, .85, .6][i], jit = calm ? .75 : .45 + .55 * Math.abs(Math.sin(Tt * (5.2 + i * 1.7) + i * 1.3));
      A.q[i] = ease(A.q[i], 2.5 + 17 * A.mv * env * jit * (calm ? .6 : 1), calm ? .25 : .45);
      set(EL["q" + i], "x", n1(mx - 16.8 + i * 6)); set(EL["q" + i], "y", n1(my - A.q[i] / 2)); set(EL["q" + i], "height", n1(A.q[i]));
    }
    // side lights: blue, while speaking bright and with the voice
    const slc = speak ? C : BLUE, slo = n1(speak ? .75 + .25 * A.mv : .55 + mot * .08 * Math.sin(Tt * 1.3));
    if (A.slc !== slc) { A.slc = slc; set(EL.slL, "fill", slc); set(EL.slR, "fill", slc); }
    set(EL.slL, "opacity", slo); set(EL.slR, "opacity", slo);
    // extras: zz, ?, spark, sweat, thought dots, tears of laughter
    set(EL.xz, "opacity", n1(S.hz)); set(EL.xz, "transform", "translate(0 " + n1(-mot * ((Tt * 3) % 4)) + ")");
    set(EL.xq, "opacity", n1(S.hq)); set(EL.xq, "transform", "rotate(" + n1(mot * Math.sin(Tt * 1.6) * 8) + " 120 28)");
    set(EL.xs, "opacity", n1(S.hs * (.75 + mot * .25 * Math.sin(Tt * 4))));
    set(EL.xw, "opacity", n1(S.hw * .8)); set(EL.xd, "opacity", n1(S.hd * .85)); set(EL.xt, "opacity", n1(S.ht * .75));
    // antenna lamp: pulsing red alarm, blinking yellow thinking, a short flash when surprised (the colour: tick)
    let gr = 11, go = .35, bo = 1;
    const st = CUR.st;
    if (!calm) {
      if (st === "alarm") { const p = .5 + .5 * Math.sin(ms / 130); gr = 9 + p * 6; go = .2 + p * .55; }
      else if (st === "think") { bo = Math.floor(ms / 450) % 2 ? .35 : 1; go = .35 * bo; }
      else if (st === "talk") { gr = 10 + A.mv * 4; }
      else if (st === "idle" && CUR.m === "surprised" && ms - A.flash < 900) { const p = 1 - (ms - A.flash) / 900; gr = 11 + p * 7; go = .35 + p * .6; }
      else go = .27 + .08 * Math.sin(ms / 600);
    }
    set(EL.glow, "r", n1(gr)); set(EL.glow, "opacity", n1(go)); set(EL.ball, "opacity", bo);
  }
  function loop() { RAF = 0; if (!ON || document.hidden || !BUILT) return; frame(performance.now()); RAF = requestAnimationFrame(loop); }
  function kick() { if (!RAF && ON && !document.hidden && BUILT) RAF = requestAnimationFrame(loop); }
  function label() { const b = $i("mf-btn"); if (b) b.setAttribute("aria-label", T("Claude's face") + ": " + T(MNAME[CUR.m] || "calm") + " · " + T(SNAME[CUR.st] || "Claude is ready") + " · " + T("Tap to read the last answer")); }
  function state(now) {
    if (ALARM) return "alarm";
    if (SPK.on || PITALK) return "talk";
    if (waOn()) { LAST = now; return "talk"; }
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
    const col = st === "idle" ? MCOL[m] || OR : COL[st];
    if (col !== CUR.col) { CUR.col = col; set(EL.ball, "fill", col); set(EL.glow, "fill", col); $i("mf-st-i").style.background = col; $i("mf-svg").setAttribute("data-ant", col); }
    const cm = $i("cc-mic");                                  // 4.66.0: no own 🎙 beside the face any more (owner: «doppelt») - the 🎙 of the row below
    if (cm) { const h = cm.hidden ? T("No speech recognition here - type your message below.") : ""; if ($i("mf-hint").textContent !== h) $i("mf-hint").textContent = h; }
    const wt = waOn() ? String(window.MWVoice.text() || "") : "";
    const tx = spoken(TXT), sb = $i("mf-sub"), s = SPK.on && SPK.plain ? spoken(SPK.plain) : wt ? spoken(wt) : tx.length > 2000 ? "… " + tx.slice(-2000) : tx;
    const fc = $i("cc-face");                                 // 12.12.2026: subtitles off -> the head fills the screen (639zzzzk_claude_zzzzzz_roboter)
    if (fc.classList.contains("mf-nosub") === SUB) { fc.classList.toggle("mf-nosub", !SUB); try { if (window.MWROBO && window.MWROBO.fit) window.MWROBO.fit(); } catch (e) {} }
    sb.hidden = !SUB || !s.trim(); const fl = $i("mf-flow");
    if (fl.classList.contains("mf-on") === sb.hidden) { fl.classList.toggle("mf-on", !sb.hidden); try { if (window.MWROBO && window.MWROBO.fit) window.MWROBO.fit(); } catch (e) {} } if (SUB && sb.textContent !== s) { sb.textContent = s; sb.scrollTop = sb.scrollHeight; }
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
    const x = (e.clientX - r.left) / r.width * 200, y = (e.clientY - r.top) / r.height * 214;
    A.look = {x: cl((x - 100) / 10, -5, 5), y: cl((y - 116) / 10, -3.5, 3.5), until: Date.now() + 1200};
  }
  function build() {
    if (BUILT || !$i("cc-chat")) return BUILT;
    const st = document.createElement("style"); st.textContent = CSS; document.head.appendChild(st);
    const s = document.createElement("section"); s.id = "cc-face"; s.hidden = true;
    // 4.66.0 (owner 09.12.2026): the column = head, state and «📝 Subtitles» below the head; the speech bubble beside it and below it
    // (the text flows around the head: arrangement in 639zzzzk_claude_zzzzzz_roboter); no own 🎙 here (the one in the row below)
    s.innerHTML = '<div class="mf-flow" id="mf-flow"><div class="mf-col" id="mf-col">' +
      '<button type="button" class="mf-btn" id="mf-btn"><svg id="mf-svg" viewBox="0 0 200 214"xmlns="http://www.w3.org/2000/svg" aria-hidden="true">' + SVG + '</svg></button>' +
      '<span class="mf-st"><i id="mf-st-i"></i><span id="mf-st-t"></span></span>' +
      '<div class="mf-row"><button type="button" class="sec" id="mf-subbtn">📝 <span data-i18n="Subtitles">Subtitles</span></button></div></div>' +
      '<div class="mf-sub" id="mf-sub" aria-live="polite" hidden></div><p class="mf-hint" id="mf-hint"></p></div>';
    const chat = $i("cc-chat"); chat.parentNode.insertBefore(s, chat);
    EL = {head: $i("mf-head"), ball: $i("mf-ball"), glow: $i("mf-glow")};
    ["bL", "bR", "eyeL", "eyeR", "wL", "wR", "kcL", "kcR", "pL", "pR", "hL", "hR", "uL", "uR", "lL", "lR", "eUL", "eUR", "eDL", "eDR", "lidL", "lidR",
     "hrL", "hrR", "m", "mO", "eq", "q0", "q1", "q2", "q3", "q4", "q5", "slL", "slR", "xz", "xq", "xs", "xw", "xd", "xt"].forEach(k => { EL[k] = $i("mf-" + k); });
    const ov = document.createElement("div"); ov.id = "mf-text"; ov.hidden = true; ov.setAttribute("role", "dialog"); ov.setAttribute("aria-modal", "true");
    ov.innerHTML = '<div><div class="mf-th"><b data-i18n="Last answer">Last answer</b><button type="button" class="sec" id="mf-text-x">✕</button></div><div class="cc-md" id="mf-text-b"></div></div>';
    document.body.appendChild(ov);
    ov.addEventListener("click", e => { if (e.target === ov) ov.hidden = true; });
    $i("mf-text-x").onclick = () => { ov.hidden = true; $i("mf-btn").focus(); };
    document.addEventListener("keydown", e => { if (e.key === "Escape" && !ov.hidden) ov.hidden = true; });
    $i("mf-btn").onclick = showText;
    $i("mf-btn").addEventListener("pointerdown", lookAt);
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
    if (typeof v.face === "string" && v.face) { MOOD = MOODS.includes(v.face) ? v.face : "calm"; GOT = true; }
    const n = (v.acts || []).filter(a => a && a.k !== "src").length; if (n > ACTN) { ACTN = n; TOOLT = Date.now(); }
    if (v.text) TXT += plain(v.text);
    if (ON) requestAnimationFrame(() => { if (scrollY > 0) scrollTo(0, 0); });   // the chat scrolls down to its (hidden) end - the face stays in view
    if (v.state && !["think", "write"].includes(v.state)) { if (!GOT) MOOD = v.state === "error" ? "sad" : "calm"; GOT = true; }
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
          show: m => { MOOD = MOODS.includes(m) ? m : "calm"; GOT = true; LAST = Date.now(); now1(); },
          info: () => ({st: CUR.st, mood: CUR.m, on: ON, speak: SPK.on || waOn(), env: !!SPK.env || waOn(), wa: waOn(), boundary: SPK.nb, txt: TXT, ant: CUR.col, frames: FR, eq: n1(A.eq),
                        lid: n1(S.lt), side: A.slc,
                        rm: !!RM.matches, head: A.head, gaze: [n1(A.gx), n1(A.gy)], look: !!(A.look && Date.now() < A.look.until), yawn: !!A.yawn, blinks: A.nb}),
          test: o => { if ("alarm" in o) ALARM = !!o.alarm; if ("idle" in o) LAST = Date.now() - o.idle; if ("still" in o) STILL = !!o.still;
                       if ("tool" in o) TOOLT = o.tool ? Date.now() : 0; CUR.st = ""; CUR.col = ""; now1(); }};
})();
"""
CLAUDE_GESICHT_PY = r'''CCG_MOODS = ("calm", "happy", "thinking", "surprised", "sad", "embarrassed", "focused", "sleeping", "curious", "proud", "tired", "relieved",
             "confused", "excited", "worried", "talking", "laughing", "love", "skeptical")
CCG_ALIAS = {"froh": "happy", "fröhlich": "happy", "frohlich": "happy", "freudig": "happy", "nachdenklich": "thinking", "denkt": "thinking",
             "besorgt": "worried", "überrascht": "surprised", "ueberrascht": "surprised", "müde": "tired", "muede": "tired", "spricht": "talking",
             "stolz": "proud", "verlegen": "embarrassed", "lachend": "laughing", "lacht": "laughing", "verliebt": "love", "schläft": "sleeping",
             "schlaeft": "sleeping", "schlafend": "sleeping", "verwirrt": "confused", "joy": "happy", "smile": "happy", "think": "thinking",
             "sleepy": "tired", "laugh": "laughing", "shy": "embarrassed", "in love": "love", "asleep": "sleeping", "sleep": "sleeping",
             "speaking": "talking", "skeptisch": "skeptical", "sceptical": "skeptical", "doubtful": "skeptical", "zweifelnd": "skeptical",
             "ruhig": "calm", "neutral": "calm", "gelassen": "calm", "relaxed": "calm", "traurig": "sad", "unhappy": "sad", "konzentriert": "focused",
             "fokussiert": "focused", "concentrated": "focused", "neugierig": "curious", "erleichtert": "relieved", "aufgeregt": "excited",
             "begeistert": "excited", "thrilled": "excited"}
CC_FACE_SYS = ("The user sees you as an animated robot face and hears your answer. Begin every answer with exactly one mood tag in square brackets, "
               "e.g. [face:happy], chosen from: calm, happy, thinking, surprised, sad, embarrassed, focused, sleeping, curious, proud, tired, relieved, "
               "confused, excited, worried, talking, laughing, love, skeptical - the one that fits your answer best (e.g. happy for a success or good "
               "news, sad for an error, an alarm or bad news, worried for a risk, thinking while you weigh options, curious when you ask back, relieved "
               "when a problem is solved, focused for exact steps, calm otherwise). The tag is removed before the user sees or hears the answer; "
               "never mention it.")
CCG_HOLD = 48                                   # at most this many characters held back while the beginning may still become a tag
_CCG_RX = re.compile(r"\s*\[\s*(?:face|gesicht|mood)\s*:\s*([^\]\n]{1,24}?)\s*\]\s*", re.I)
_CCG_PART = re.compile(r"\s*(?:\[\s*[a-z]{0,7}\s*(?::[^\]\n]{0,24})?)?", re.I)
_CCG_TL = threading.local()


def ccg_mood(w):
    """a mood word (English or German) -> one of CCG_MOODS; unknown: «calm»"""
    w = str(w or "").strip().lower()
    w = CCG_ALIAS.get(w, w)
    return w if w in CCG_MOODS else "calm"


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
        v["face"] = "calm"                                      # no tag: calm (v3; before: happy)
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


# PAGE_FILTERS (P8b): früher Hülle um render_page
def _pf_ccg(out, active, page):                                 # + 639zzzzk_claude_zz_gesicht: the face on /claude
    if "/*CCFACE*/" in out:
        out = out.replace("/*CCFACE*/", "Object.assign(I18N.de, " + json.dumps(_CCG_DE, ensure_ascii=False).replace("</", "<\\/") + ");\n" + CLAUDE_FACE_JS, 1)
    return out


PAGE_FILTERS.append(_pf_ccg)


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
    "calm": ("ruhig", "calme", "calmo", "ruassaivel"),
    "sad": ("traurig", "triste", "triste", "trist"),
    "focused": ("konzentriert", "concentré", "concentrato", "concentrà"),
    "curious": ("neugierig", "curieux", "curioso", "curius"),
    "relieved": ("erleichtert", "soulagé", "sollevato", "levgià"),
    "excited": ("aufgeregt", "excité", "emozionato", "agità"),
    "Claude is ready": ("Claude ist bereit", "Claude est prêt", "Claude è pronto", "Claude è pront"),
}
hx_register(CCG_TX)
_CCG_DE = {_k: DE.get(_k, _k) for _k in CCG_TX}

# ---- the manual: a short section after «Chatten mit Claude» ----------------------------------------------------------------------
_HELP_CCG = {
    "de": ('<section id="claude-face" data-icon="🙂"><h2>Claude als Gesicht</h2><ul>'
           '<li><b>Umschalten:</b> im Chat unten in der Knopfreihe 🙂 – statt der Nachrichten erscheint ein sprechender Roboter; 💬 schaltet zurück (Modell, Vorlesen und '
           'Werkzeuge stellst du im Chat ein). Nur am Handy / im Browser; das Gerät merkt sich die Wahl.</li>'
           '<li><b>Sprechen:</b> 🎙 unten in der Leiste gedrückt halten (wie im Chat), oder unten tippen. Claude antwortet kurz und liest vor '
           '(Vorlesen mindestens «Handy»); der Mund bewegt sich im Takt. Tippen aufs Gesicht zeigt die letzte Antwort als Text, 📝 blendet Untertitel ein.</li>'
           '<li><b>Gefühl:</b> Claude wählt es passend zur Antwort (ruhig, freudig, nachdenklich, überrascht, traurig, verlegen, konzentriert, schläft, '
           'neugierig, stolz, müde, erleichtert, verwirrt, aufgeregt, besorgt, spricht, lachend, verliebt, skeptisch) – z. B. freudig bei Erfolg, traurig '
           'bei einem Fehler. Ohne Angabe bleibt der Roboter ruhig. Augen mit Ober- und Unterlid, Brauen und Mund wechseln weich; der Roboter blinzelt '
           'und schaut sich um. Beim Sprechen tanzen Balken im Mund (Equalizer) und die Seitenlichter leuchten hell. <b>Antennen-Lampe:</b> grün spricht, '
           'rot Alarm, violett Internet / Werkzeug, gelb denkt nach, blau hört zu, grau schläft; sonst orange (oder die Farbe des Gefühls).</li>'
           '</ul></section>\n'),
    "en": ('<section id="claude-face" data-icon="🙂"><h2>Claude as a face</h2><ul>'
           '<li><b>Switch:</b> 🙂 in the row of buttons below the chat – a talking robot instead of the messages; 💬 switches back (model, reading aloud and tools are set in the chat). '
           'Only on the phone / in the browser; the device remembers the choice.</li>'
           '<li><b>Talk:</b> hold 🎙 in the row below (as in the chat), or type below. Claude answers briefly and reads aloud (reading at least «Phone»); '
           'the mouth moves with the voice. Tap the face to read the last answer, 📝 shows subtitles.</li>'
           '<li><b>Mood:</b> Claude chooses it to fit the answer (calm, happy, thoughtful, surprised, sad, embarrassed, focused, asleep, curious, proud, '
           'tired, relieved, confused, excited, worried, talking, laughing, in love, skeptical) – e.g. happy for a success, sad for an error. Without one '
           'the robot stays calm. Eyes with upper and lower lids, brows and mouth change softly; the robot blinks and looks around. While speaking, bars '
           'dance in the mouth (equalizer) and the side lights shine bright. <b>Antenna lamp:</b> green speaks, red alarm, violet internet / tool, yellow '
           'thinks, blue listens, grey asleep; otherwise orange (or the colour of the mood).</li>'
           '</ul></section>\n'),
    "fr": ('<section id="claude-face" data-icon="🙂"><h2>Claude en visage</h2><ul>'
           '<li>🙂 en bas de la discussion (rangée de boutons) : un robot qui parle à la place des messages ; 💬 pour revenir. Seulement sur le téléphone / le navigateur.</li>'
           '<li>Maintenir 🎙 dans la barre du bas ou écrire en bas ; Claude répond brièvement et lit à voix haute, la bouche bouge avec la voix. Toucher le visage '
           'affiche la dernière réponse, 📝 les sous-titres.</li>'
           '<li>Claude choisit l’humeur selon la réponse (p. ex. joyeux après un succès, triste après une erreur ; sinon calme). Paupières, sourcils et '
           'bouche changent en douceur ; en parlant, des barres dansent dans la bouche et les lumières latérales s’allument. Lampe de l’antenne : vert '
           'parle, rouge alarme, violet internet / outil, jaune réfléchit, bleu écoute, gris dort ; sinon orange (ou la couleur de l’humeur).</li>'
           '</ul></section>\n'),
    "it": ('<section id="claude-face" data-icon="🙂"><h2>Claude come volto</h2><ul>'
           '<li>🙂 in basso nella chat (fila dei pulsanti): un robot che parla al posto dei messaggi; 💬 per tornare. Solo sul telefono / nel browser.</li>'
           '<li>Tieni premuto 🎙 nella barra in basso o scrivi in basso; Claude risponde in breve e legge ad alta voce, la bocca si muove con la voce. Tocca il '
           'volto per l’ultima risposta, 📝 per i sottotitoli.</li>'
           '<li>Claude sceglie l’umore secondo la risposta (p. es. allegro dopo un successo, triste dopo un errore; altrimenti calmo). Palpebre, '
           'sopracciglia e bocca cambiano dolcemente; parlando, delle barre danzano nella bocca e le luci laterali si accendono. Lampada dell’antenna: '
           'verde parla, rosso allarme, viola internet / strumento, giallo riflette, blu ascolta, grigio dorme; altrimenti arancione (o il colore dell’umore).</li>'
           '</ul></section>\n'),
    "rm": ('<section id="claude-face" data-icon="🙂"><h2>Claude sco fatscha</h2><ul>'
           '<li>🙂 sut en il chat (retscha da buttuns): in robot che discurra empè dals messadis; 💬 per turnar. Mo sin il telefonin / en il navigatur.</li>'
           '<li>Tegnair smatgà 🎙 en la trav sutvart u scriver sutvart; Claude respunda curt e legia avant, la bucca sa mova cun la vusch. Tutgar la fatscha '
           'mussa l’ultima resposta, 📝 ils suttitels.</li>'
           '<li>Claude tscherna l’umur tenor la resposta (p. ex. legher suenter in success, trist suenter in sbagl; uschiglio ruassaivel). Palpiera, '
           'survraglias e bucca sa midan plaunsieu; cun discurrer sautan travs en la bucca e las glischs da la vart s’envidan. Lampa da l’antenna: '
           'verd discurra, cotschen alarm, violet internet / utensil, mellen pensa, blau taidla, grisch dorma; uschiglio oransch (u la colur da l’umur).</li>'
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
    assert ccg_split("[gesicht:skeptisch] Na ja") == ("skeptical", "Na ja") and len(CCG_MOODS) == 19 == len(set(CCG_MOODS))
    assert ccg_split("[gesicht:traurig] Schade") == ("sad", "Schade") and ccg_mood("Neugierig") == "curious" and ccg_mood("ruhig") == "calm"
    assert ccg_split("[face:xyz] A") == ("calm", "A") and ccg_split("Hallo [face:proud]") == ("", "Hallo [face:proud]")
    assert all(v in CCG_MOODS for v in CCG_ALIAS.values()), "aliases point to moods"
    assert all(("'" + m + "'") in CLAUDE_FACE_JS or ('"' + m + '"') in CLAUDE_FACE_JS or (" " + m + ": {") in CLAUDE_FACE_JS for m in CCG_MOODS)
    assert "Wangen" not in CLAUDE_FACE_JS and "mf-ck" not in CLAUDE_FACE_JS, "no cheeks (owner 08.12.2026)"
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
    assert {"mw-cc-face", "mw-cc-face-sub", "mw-cc-face-rd"} <= WEB_UI_LOCAL, "face mode and subtitles per device (owner 10.12.2026)"
    return "mood tag only in the face mode, removed from the page / the voice, visible text only grows, 19 moods, texts, manual"


SELFTEST_EXTRA.append(("Chat with Claude as a face: mood tag, page, texts (639zzzzk_claude_zz_gesicht)", ccg_selftest))
'''
zd_exec(CLAUDE_GESICHT_PY, '639zzzzk_claude_zz_gesicht.py')
# Besitzer 10.12.2026 (4.66.3): Gesicht an / aus und Untertitel gelten pro Gerät, nicht pro Benutzer (ausserhalb des Literals: gilt auch ohne ZIP)
WEB_UI_LOCAL.update({"mw-cc-face", "mw-cc-face-sub", "mw-cc-face-rd"})
