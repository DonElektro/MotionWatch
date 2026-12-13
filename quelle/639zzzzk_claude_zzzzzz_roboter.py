#@ MoveEye – Teil 639zzzzk_claude_zzzzzz_roboter: «Claude als Gesicht» (Roboter) mit den Werkzeugen «🖼 Zeigen» und «📋 Fragebogen-Karte»: Bilder / Videos und Karten erscheinen in Anordnung C (Handy hoch: Kopf klein links oben, Untertitel als Sprechblase daneben, Inhalt darunter; quer / PC: Inhalt rechts), der Roboter liest die Karte vor (Ankündigung, Fragen, Möglichkeiten) und versteht gesprochene Antworten («Los», «die erste», «eins und drei», «OK», «nicht OK», eigener Satz) in 5 Sprachen; unklar → kurz nachfragen. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: blinki, programm
#@ Einstieg: _pf_ccr() (PAGE_FILTERS), ccr_norm(), ccr_pick(), ccr_segments()
#@ Überschreibt: cc_ask (639zzzzk_claude_zzzz_video), cc_call (639zzzzk_claude_zzzzz_zeigen), cc_job_view (639zzzzk_claude_zz_gesicht), ccv_say_job
#@    (639zzzzk_claude_sprache), ccv_text_of (639zzzzk_claude_sprache)
#@ Startet: –
#@ Tests: werkzeuge/claude_gesicht_c_test.py, werkzeuge/claude_roboter_test.py, werkzeuge/claude_sprechmodus_test.py, werkzeuge/claude_zeigen_test.py,
#@    werkzeuge/dateimanager_test.py, werkzeuge/schliessen_alle_test.py, bkfrag_selftest, bks_selftest, ccr_selftest
#@ Entscheide: Bilder im Gesicht-Modus zeigen (Besitzer, Fragebogen 07.12.2026); Anordnung C immer, keine eigene 🎙 (Besitzer 09.12.2026); Untertitel aus:
#@    Kopf gross, mit Bild halb-halb (Besitzer 12.12.2026)
# ----------------------------------------------------------------------------
# Auftrag «2026-12-07_roboter-bilder-fragen» (Fragebogen des Besitzers 07.12.2026, Wer = Pi; baut auf «2026-12-07_chat-bilder-fragen»):
#  Wo         nur der Gesicht-Modus der Seite /claude (Teil 639zzzzk_claude_zz_gesicht, Handy / Browser); der Chat darunter bleibt wie er ist.
#             Das Pi-Fenster hat keinen eigenen Chat (Mehr → «🤖 Chatten mit Claude» öffnet die Web-Seite).
#  Zeigen     die Bilder / Videos und Karten der neuesten Antwort erscheinen im Kasten #mf-x unter dem Roboter (Handy quer / ab 980 px daneben) –
#             dieselben Elemente wie im Chat (MWCCX.show / MWCCX.card, nur aus Text gebaut, Adressen aus der festen Liste). ✕ schliesst.
#             Claude bekommt im Gesicht-Modus den Satz CCR_SYS: in einem kurzen Satz sagen, WAS es zeigt (Name, Ordner, Datum, Art –
#             Claude sieht die Bilder nicht, nichts davon geht an die Cloud), nichts erfinden.
#  Vorlesen   ist die Antwort fertig und hat sie eine Karte, hängt MoveEye den Vorlese-Text der Karte an (ccv_text_of → Handy-Stimme,
#             ccv_say_job → MoveEye-Lautsprecher): Ankündigung + «Sag Los oder Noch nicht», Fragen mit «Eins: … Zwei: …», Schlussfrage.
#             Der Text kommt aus der gespeicherten Karte (nie aus dem Browser).
#  Antworten  im Gesicht-Modus (getippt oder 🎙) prüft cc_ask zuerst, ob eine Karte offen ist (die neueste, unbeantwortet, danach nur
#             Rückfragen von MoveEye). Dann erkennt ccr_answer die Antwort (Zahlen / Ordnungszahlen / «die letzte» / «alle» / Text einer
#             Möglichkeit / eigener Satz; mehrere Fragen nacheinander mit «dann» oder Komma) und schickt sie wie ein Antippen über
#             ccq_answer + ccq_mark (Karte grau) als Nachricht an Claude. Unklar → MoveEye fragt selbst kurz nach (ccf_local, keine
#             Cloud, keine Kosten). Lange Sätze bei der Ankündigung und «abbrechen / stopp» gehen unverändert an Claude.
#             Antippen im Gesicht-Modus schickt «face» mit (/api/claude/form) – die nächste Antwort bleibt kurz und mit Ausdruck.
#  Anordnung C  Auftrag «2026-12-08_roboter-gesicht» (Besitzer 08.12.2026), ab 4.61.1 IMMER (gewählt war «C immer»; das Umschalten
#             «ohne Bilder Kopf gross» ist weg, auch ohne Inhalt bleibt der Platz darunter frei): am Handy hoch der Kopf klein (~30 % Breite) links oben, daneben der Untertitel als Sprechblase (spitze
#             Ecke zum Kopf), Zustand und 🎙, darunter der Inhalt in voller Breite; Handy quer und PC: Kopf, Blase, 🎙 links, Inhalt rechts.
#  4.66.0     Besitzer 09.12.2026: keine eigene 🎙 mehr (die der Leiste unten), «📝 Untertitel» unter dem Kopf, die Sprechblase beginnt neben
#             dem Kopf und läuft darunter über die ganze Breite bis zum Eingabefeld (Text fliesst um den Kopf: Spalte float, eine L-förmige
#             Blase; lang = die Seite blättert); Bilder / Karten am Handy hoch darunter, quer / PC rechts. Test: claude_gesicht_c_test.py.
#             Erscheint Inhalt (Klasse mf-has-x), blendet er weich ein (0.45 s; prefers-reduced-motion: ohne). Nur CSS – die Eingabe-Leiste bleibt wie in 4.52.
#  Rechte     wie der ganze Chat: nur Administrator (CC_PATHS, kein App-Schlüssel, nicht im Bedienermodus); Schalter claude_show_on /
#             claude_form_on (Teil 639zzzzk_claude_zzzzz_zeigen) gelten auch hier. Keine neue Adresse, keine neue Einstellung.
# Test: werkzeuge/claude_roboter_test.py (A: Erkennen der gesprochenen Antworten in 5 Sprachen, nur dieser Teil; B: Ersatz-Cloud).
# ----------------------------------------------------------------------------
# Seite: eingesetzt an /*CCROBO*/ der Seite /claude (Teil 639zzzzk_claude_chat_seite), nach MWFACE und MWCCX.
CLAUDE_ROBO_JS = r"""// MWROBO (639zzzzk_claude_zzzzzz_roboter): in the face mode the pictures / videos and question cards of the newest answer appear below
// (wide screen: beside) the robot - the same elements as in the chat (MWCCX), built from text only.
window.MWROBO = window.MWROBO || (function () {
  const $i = id => document.getElementById(id);
  const T = s => { try { return t(s); } catch (e) { return s; } };
  const X = window.MWCCX, F = window.MWFACE;
  const CSS = "#mf-x{width:100%;max-width:620px;box-sizing:border-box;display:flex;flex-direction:column;gap:8px;margin:0}#mf-x[hidden]{display:none}" +
    "#mf-x .ccx{margin:0}#mf-x .ccx-one,#mf-x .ccx-grid{max-width:none}" +
    ".mf-xh{display:flex;align-items:center;gap:8px;font-size:13px;color:var(--mut);min-height:40px}.mf-xh span{flex:1;min-width:0;overflow-wrap:anywhere}" +
    ".mf-xh button{min-height:40px;min-width:40px;border-radius:10px;padding:0 10px;flex:none}" +
    // arrangement C always (owner 08.12.2026, «C immer» 09.12.2026): the head is small, the subtitle a speech bubble beside it, the content
    // (pictures / videos / cards) below - also without content (then the space stays free); no switching of the head size any more.
    // #cc-face:not([hidden]) = the face while shown (the hidden face keeps display:none; one class more so the order of the style sheets does not matter)
    "#cc-face .mf-btn{transition:width .45s ease}#cc-face.mf-has-x>#mf-x{animation:mfxin .45s ease both}" +
    "@keyframes mfxin{from{opacity:0;transform:translateY(10px)}}" +
    // 4.66.0 (owner 09.12.2026): the column (head, state, «📝 Subtitles» below the head) floats top left; the speech bubble begins beside
    // the head and runs on below it over the whole width down to the input line - the text flows around the head (one L-shaped bubble:
    // the column covers its top left corner and draws the inner edge). No own 🎙 here (the 🎙 of the row below). Long text: the page scrolls.
    "#cc-face:not([hidden]){display:block}#cc-face:not([hidden])>.mf-flow{display:flow-root;width:100%;gap:0}" +
    "#cc-face:not([hidden]) .mf-col{float:left;box-sizing:border-box;width:32%;display:flex;flex-direction:column;align-items:stretch;gap:6px;" +
    "margin:0 12px 6px 0;padding:0 8px 8px 0;position:relative;z-index:1}" +
    "#cc-face:not([hidden]) .mf-flow.mf-on>.mf-col{background:var(--bg);border-right:1px solid var(--line);border-bottom:1px solid var(--line);border-bottom-right-radius:16px}" +
    "#cc-face:not([hidden]) .mf-btn{width:100%}#cc-face:not([hidden]) .mf-st{justify-content:center;gap:5px;font-size:11px;min-width:0;white-space:nowrap}" +
    "#cc-face:not([hidden]) .mf-st i{width:9px;height:9px}#cc-face:not([hidden]) .mf-st span{min-width:0;overflow:hidden;text-overflow:ellipsis}" +
    "#cc-face:not([hidden]) .mf-row{justify-content:center}#cc-face:not([hidden]) .mf-row button.sec{width:100%;padding:0 6px;font-size:14px;white-space:nowrap}" +
    "#cc-face:not([hidden]) .mf-sub{display:block;width:auto;max-width:none;max-height:none;overflow:visible;text-align:left;font-size:16px;" +
    "border-radius:16px;padding:10px 14px;min-height:var(--mf-fill,0px)}" +
    "#cc-face:not([hidden]) .mf-hint{clear:both;max-width:none;padding-top:6px}" +
    "#cc-face:not([hidden])>#mf-x{max-width:none;margin-top:12px}" +
    // phone sideways and PC: this column on the left (the head a little larger), the content (pictures / videos / cards) on the right
    "@media (min-width:980px),(orientation:landscape) and (min-width:560px){#cc-face:not([hidden]){display:grid;grid-template-columns:minmax(0,2fr) minmax(0,3fr);" +
    "column-gap:24px;align-items:start}#cc-face:not([hidden])>.mf-flow{grid-column:1;grid-row:1}" +
    "#cc-face:not([hidden])>#mf-x{grid-column:2;grid-row:1;align-self:start;margin-top:0}" +
    "#cc-face:not([hidden]) .mf-col{width:min(45%,260px)}}" +
    // 12.12.2026 (owner): subtitles off (class mf-nosub from MWFACE) - the head fills the free screen (size from fit(): --mf-head);
    // with a picture / card: half-half - phone upright head on top, content below; phone sideways / PC head left, content right
    "#cc-face.mf-nosub:not([hidden]){display:flex;flex-direction:column;align-items:center;gap:8px}" +
    "#cc-face.mf-nosub:not([hidden])>.mf-flow{display:flex;flex-direction:column;align-items:center;width:100%}" +
    "#cc-face.mf-nosub:not([hidden]) .mf-col{float:none;width:100%;margin:0;padding:0;background:none;border:0;align-items:center}" +
    "#cc-face.mf-nosub:not([hidden]) .mf-btn{width:var(--mf-head,min(80vw,50vh))}" +
    "#cc-face.mf-nosub:not([hidden]) .mf-st{font-size:14px}#cc-face.mf-nosub:not([hidden]) .mf-row button.sec{width:auto;padding:0 14px}" +
    "#cc-face.mf-nosub:not([hidden])>#mf-x{margin-top:0;max-height:var(--mf-xh,none);overflow:auto;width:100%}" +
    // little height (phone sideways): state and «📝 Subtitles» beside the head instead of below it (class mf-low from fit())
    "#cc-face.mf-nosub.mf-low:not([hidden]) .mf-col{flex-direction:row;justify-content:center;align-items:center;gap:14px}" +
    "#cc-face.mf-nosub.mf-low:not([hidden]) .mf-st{white-space:normal;max-width:9em}" +
    "@media (min-width:980px),(orientation:landscape) and (min-width:560px){#cc-face.mf-nosub.mf-has-x:not([hidden]){display:grid;" +
    "grid-template-columns:minmax(0,1fr) minmax(0,1fr);column-gap:24px;align-items:center}" +
    "#cc-face.mf-nosub.mf-has-x:not([hidden])>#mf-x{grid-column:2;grid-row:1}#cc-face.mf-nosub:not([hidden]) .mf-col{width:100%}}" +
    "@media (prefers-reduced-motion:reduce){#cc-face .mf-btn{transition:none}#cc-face.mf-has-x>#mf-x{animation:none}}";
  // the bubble reaches down to the input line (phone upright with pictures / cards: only past the column; they come below)
  let FW = "";
  let HW = "", XH = "";
  function fitBig(f, col, narrow, bot) {             // 12.12.2026: subtitles off - the head as big as the free space allows
    const btn = $i("mf-btn"); if (!btn) return;
    const top = f.getBoundingClientRect().top + scrollY, avail = Math.max(120, bot - top - 14), x = f.classList.contains("mf-has-x");
    const half = x && narrow, cw = x && !narrow ? f.clientWidth / 2 : f.clientWidth, low = !half && cw > 1.5 * avail;   // wide and low: beside
    if (f.classList.contains("mf-low") !== low) f.classList.toggle("mf-low", low);
    const side = [...col.children].filter(e => e !== btn && !e.hidden), bh = btn.getBoundingClientRect().height;
    const extra = low ? 0 : Math.max(0, col.getBoundingClientRect().height - bh) + 10;
    const extraW = low ? side.reduce((a, e) => a + e.getBoundingClientRect().width + 14, 0) : 0;
    const hi = $i("mf-hint"), hh = hi && hi.textContent ? hi.getBoundingClientRect().height + 8 : 0;
    const wmax = (x && !narrow ? cw - 12 : cw) * .96 - extraW;
    const hmax = (half ? avail / 2 : avail) - extra - hh - (low ? 6 : 0);
    const w = Math.round(Math.max(110, Math.min(wmax, hmax * 200 / 214, 900))) + "px", xh = half ? Math.max(120, Math.floor(avail / 2 - 8)) + "px" : x ? Math.floor(avail) + "px" : "";
    if (w !== HW) { HW = w; f.style.setProperty("--mf-head", w); }
    if (xh !== XH) { XH = xh; if (xh) f.style.setProperty("--mf-xh", xh); else f.style.removeProperty("--mf-xh"); }
  }
  function fit() {
    const f = $i("cc-face"), sb = $i("mf-sub"), col = $i("mf-col"); if (!f || f.hidden || !sb || !col) return;
    const narrow = matchMedia("(max-width:979px) and (orientation:portrait)").matches, inb = document.querySelector(".cc-in");
    if (f.classList.contains("mf-nosub")) { fitBig(f, col, narrow, inb && inb.getBoundingClientRect().height ? inb.getBoundingClientRect().top : innerHeight); return; }
    const r = sb.getBoundingClientRect(), bot = inb && inb.getBoundingClientRect().height ? inb.getBoundingClientRect().top : innerHeight;
    const hi = $i("mf-hint"), hh = hi && hi.textContent ? hi.getBoundingClientRect().height + 4 : 0;   // «No speech recognition …» below the bubble
    let h = col.getBoundingClientRect().height + 28;
    if (!(narrow && f.classList.contains("mf-has-x")) && !sb.hidden) h = Math.max(h, Math.floor(bot - (r.top + scrollY) - 12 - hh));
    const v = Math.max(0, Math.min(h, 4000)) + "px"; if (v !== FW) { FW = v; f.style.setProperty("--mf-fill", v); }
  }
  setInterval(fit, 600); addEventListener("resize", fit);
  function css() { if (!$i("mf-x-css")) { const s = document.createElement("style"); s.id = "mf-x-css"; s.textContent = CSS; document.head.appendChild(s); } }
  css();                                            // arrangement C from the start, not only with content
  if (!X || !X.show || !X.card || X.__robo) return {};
  X.__robo = true;
  let BOX = null, JID = "";
  function box(make) {
    if (BOX && BOX.isConnected) return BOX;
    const f = $i("cc-face"); if (!f || !make) return null;
    css();
    BOX = document.createElement("section"); BOX.id = "mf-x"; BOX.hidden = true; BOX.setAttribute("aria-live", "polite"); f.appendChild(BOX);
    return BOX;
  }
  function head(open) {
    const h = document.createElement("div"), s = document.createElement("span"), x = document.createElement("button");
    h.className = "mf-xh"; s.textContent = open ? "🎙 " + T("Answer by voice (hold 🎙) or tap.") : T("From the last answer");
    x.type = "button"; x.className = "sec mf-x-close"; x.textContent = "✕"; x.title = T("Close the pictures and cards"); x.setAttribute("aria-label", x.title);
    x.onclick = clear; h.append(s, x); return h;
  }
  function clear() { const bx = box(false); if (!bx) return; bx.textContent = ""; bx.hidden = true; const f = $i("cc-face"); if (f) f.classList.remove("mf-has-x"); }
  function tidy() {                                 // answered cards go away; the head tells whether a card waits for an answer
    const bx = box(false); if (!bx || bx.hidden) return;
    bx.querySelectorAll(".ccq.done").forEach(c => c.remove());
    if (!bx.querySelector(".ccx-show,.ccq")) { clear(); return; }
    const h = bx.querySelector(".mf-xh"), n = head(!!bx.querySelector(".ccq:not(.done)")); if (h) h.replaceWith(n); else bx.prepend(n);
  }
  function mirror(b, list) {
    const mine = (list || []).filter(a => a && (a.k === "show" || (a.k === "form" && a.ok !== false)));
    if (!mine.length || !b || !b.it) return;
    const all = document.querySelectorAll("#cc-chat .cc-ai"); if (all.length && all[all.length - 1] !== b.it) return;   // only the newest answer
    const bx = box(true); if (!bx) return;
    bx.textContent = ""; bx.appendChild(head(false));
    mine.forEach(a => bx.appendChild(a.k === "show" ? X.show(a) : X.card(a)));
    bx.hidden = false; $i("cc-face").classList.add("mf-has-x"); tidy();
  }
  const oa = X.acts;
  X.acts = function (b, list) { const r = oa.apply(X, arguments); try { mirror(b, list); } catch (e) { console.error(e); } return r; };
  if (F && F.job && !F.__robo) {                    // every look at a running answer: a new answer tidies up, a spoken card answer greys the card
    F.__robo = true; const oj = F.job;
    F.job = function (v) { const r = oj.apply(F, arguments);
      try { if (v && v.id && v.id !== JID) { JID = v.id; tidy(); }
            if (v && v.form && /^[0-9a-f]{10}$/.test(String(v.form.id || "")) && X.mark) { X.mark(String(v.form.id), v.form.ans || {text: ""}); tidy(); } } catch (e) {}
      return r; };
  }
  function watch() { const ch = $i("cc-chat"); if (!ch || !window.MutationObserver) return;   // another conversation: the box goes
    new MutationObserver(() => { if (!ch.querySelector(".cc-ai")) clear(); }).observe(ch, {childList: true}); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", watch); else watch();
  return {fit: fit, clear: clear, info: () => { const bx = box(false); return {shown: !!(bx && !bx.hidden), items: bx ? bx.querySelectorAll(".ccx-show,.ccq").length : 0,
                                                                       open: !!(bx && bx.querySelector(".ccq:not(.done)"))}; }};
})();
"""
CLAUDE_ROBO_PY = r'''
# >>> parser (only re + unicodedata: werkzeuge/claude_roboter_test.py runs this piece alone)
import re
import unicodedata as _ccrud
_CCR_ORD = {}
for _ccr_n, _ccr_ws in ((1, "eins erste erster ersten erstes first premier premiere premiers primo emprim emprima emprims"),
                        (2, "zwei zwo zweite zweiter zweiten zweites two second deux deuxieme seconde due secondo seconda dus duas segund segunda"),
                        (3, "drei dritte dritter dritten drittes three third trois troisieme tre terzo terza trais terz"),
                        (4, "vier vierte vierter vierten viertes four fourth quatre quatrieme quattro quarto quarta quatter quart")):
    for _ccr_w in _ccr_ws.split():
        _CCR_ORD[_ccr_w] = _ccr_n
# words that are a number only in one language and only in a short answer («un», «una», «in» …)
_CCR_AMB = {"one": ("en", 1), "un": ("fr", 1), "une": ("fr", 1), "uno": ("it", 1), "una": ("it", 1), "prima": ("it", 1), "in": ("rm", 1), "ina": ("rm", 1)}
_CCR_DIG = re.compile(r"^([1-9])(?:st|nd|rd|th|er|re|e|eme|ere|ieme|o|a|ste|te|ter|ten|tes)?$")
_CCR_LAST = set("letzte letzter letzten letztes last dernier derniere ultimo ultima ultim".split())
_CCR_ALL = set("alle all tous toutes tutti tutte tuts tuttas".split())
_CCR_FILL = set((
    "die der das den dem des nummer nr option optionen antwort moglichkeit variante ich nehme nehm nimm will mochte wahle bitte gerne gern mal "
    "also doch lieber und oder sowie auch nur beide beiden davon "
    "the a an number answer choice choose pick i ll id take want would like please and or also both just only it is ones of them "
    "le la les l numero reponse choix je j prends prend veux voudrais choisis s il te vous plait et ou aussi seulement c est "
    "lo gli io prendo voglio vorrei scelgo per favore e ed o oppure anche solo entrambe entrambi opzione risposta scelta "
    "ils las numer opziun resposta jau vi vuless tscherna plaschair u era mo omaduas").split())
_CCR_NEG = set("nein nicht nee no not nope non pas betg spater later tard tardi dopo never jamais mai".split())
_CCR_GO = set(("los go start starte starten beginnen beginne anfangen fang ok okay ja jawohl gerne klar yes yeah yep sure lets begin "
               "oui allez vas parti accord commence commencons commencer si vai via dai andiamo iniziamo inizia comincia cominciamo certo bene "
               "gea schi vinavant entschaiva cumenzar cumenzain bain").split())
_CCR_CANCEL = set("abbrechen abbruch stopp stop cancel annuler annule annulla interrompi interrumper".split())
_CCR_OKW = set(("ok okay ja passt gut einverstanden prima super genau yes fine good alright sure correct oui bien accord parfait exact "
                "si bene perfetto giusto esatto gea schi bun perfegt endretg urden").split())
_CCR_NO_F = _CCR_NEG | set("falsch wrong faux sbagliato falla".split())
_CCR_BUT = set("aber but mais ma pero jedoch however sondern mo".split())
_CCR_ADD = re.compile(r"^(?:erganz|hinzufug|zufug|add|complet|ajout|aggiung|cumplett|agiunt)")
_CCR_SEPW = re.compile(r"\s*(?:\b(?:und|and|et|e|ed)\s+)?\b(?:dann|danach|anschliessend|then|next|puis|ensuite|apres|après|poi|dopo|quindi|lura|suenter|alura)\b\s*",
                       re.I)
_CCR_SEPP = re.compile(r"\s*[,;.!?\n]+\s*")


def ccr_norm(s):
    """spoken text -> lower case a-z / 0-9 words (accents away, apostrophes split: «l’emprima» -> «l emprima»)"""
    s = str(s or "").lower().replace("’", " ").replace("'", " ").replace("ß", "ss")
    s = _ccrud.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]+", " ", s)).strip()


def _ccr_nums(toks, L):
    """the option numbers in the words: ([1-based number | "last" | "all"], used positions)"""
    vals, pos = [], set()
    for i, w in enumerate(toks):
        prev = i > 0 and (toks[i - 1] in _CCR_ORD or bool(_CCR_DIG.match(toks[i - 1])))
        m = _CCR_DIG.match(w)
        v = _CCR_ORD.get(w) or (int(m.group(1)) if m else None)
        if v is None and w in _CCR_LAST:
            v = "last"
        if v is None and w in _CCR_ALL:
            v = "all"
        if v is None and w in _CCR_AMB:
            if prev:                                   # «the first one», «la prima una»: no number of its own
                pos.add(i)
                continue
            if _CCR_AMB[w][0] == L and len(toks) <= 4:
                v = _CCR_AMB[w][1]
        if v is not None:
            vals.append(v)
            pos.add(i)
    return vals, pos


def ccr_pick(text, q, L="de"):
    """one spoken answer to one question {opts: [{t}], multi} -> (indexes, own answer, "") or (None, None, why);
    why: "which" (not understood), "one" (several for a single choice), "range:N" (only N options)"""
    raw = re.sub(r"\s+", " ", str(text or "")).strip()[:300]
    toks = ccr_norm(raw).split()
    opts = q.get("opts") or []
    n, multi = len(opts), bool(q.get("multi"))
    if not toks or not n:
        return None, None, "which"
    s = " " + " ".join(toks) + " "
    labs = [ccr_norm(o.get("t")) for o in opts]
    hits = [k for k, lt in enumerate(labs) if lt and " " + lt + " " in s]          # the text of an option (before numbers: «Zwei Tage»)
    hits = [k for k in hits if not any(h != k and labs[k] != labs[h] and " " + labs[k] + " " in " " + labs[h] + " " for h in hits)]
    used = set()
    for k in hits:
        used.update(labs[k].split())
    vals, pos = ([], set()) if hits else _ccr_nums(toks, L)
    rest = [w for i, w in enumerate(toks) if i not in pos and w not in used and w not in _CCR_FILL]
    sel, bad = list(hits), 0
    for v in vals:
        if v == "all":
            if not multi:
                return None, None, "one"
            sel += list(range(n))
        elif v == "last":
            sel.append(n - 1)
        elif 1 <= v <= n:
            sel.append(v - 1)
        else:
            bad = max(bad, v)
    sel = sorted(set(sel))
    if not sel and not bad and len(toks) <= 5:          # one word of exactly one option («Fluss» for «Am Fluss»)
        cand = {k for k, lt in enumerate(labs) for w in rest if len(w) >= 2 and w in lt.split()}
        if len(cand) == 1:
            sel = sorted(cand)
            rest = [w for w in rest if w not in labs[sel[0]].split()]
    own = raw if len(rest) >= 2 else ""                 # more than a choice: the whole sentence goes with it
    if bad and not own:
        return None, None, "range:%d" % n
    if len(sel) > 1 and not multi:
        return None, None, "one"
    if sel:
        return sel, own, ""
    if own:
        return [], own, ""
    return None, None, "which"


def ccr_segments(text, n):
    """the answers to n questions in one sentence: split at «dann / then / puis / poi / lura …», else also at , ; . -> list or None"""
    t = str(text or "")
    if n <= 1:
        return [t]
    a = [x for x in _CCR_SEPW.split(t) if x and x.strip()]
    if len(a) == n:
        return a
    b = [y for x in a for y in _CCR_SEPP.split(x) if y and y.strip()]
    return b if len(b) == n else None


def ccr_round(text, qs, L="de"):
    """a spoken answer to a round -> (sel lists, own answers, "") or (None, None, why); why "each": not one answer per question"""
    segs = ccr_segments(text, len(qs))
    if not segs:
        return None, None, "each"
    sel, own = [], []
    for seg, q in zip(segs, qs):
        s, o, why = ccr_pick(seg, q, L)
        if s is None:
            return None, None, why if len(qs) == 1 else "each"
        sel.append(s)
        own.append(o)
    return sel, own, ""


def ccr_go(text, L="de"):
    """the announcement: True «Go», False «Not yet», "pass" (something else for Claude), None (not understood)"""
    toks = ccr_norm(text).split()
    if not toks:
        return None
    if any(w in _CCR_CANCEL for w in toks):
        return "pass"
    if any(w in _CCR_NEG for w in toks):
        return False
    if any(w in _CCR_GO for w in toks):
        return True
    if toks[0] == "na":                                  # Rumantsch «na» = no (German «na los» is Go: checked above)
        return False
    return "pass" if len(toks) >= 4 else None


def ccr_final(text, L="de"):
    """the final question -> ("ok" | "no" | "more" | "pass", note, "") or (None, "", why); why "final" / "what" (add what?)"""
    raw = re.sub(r"\s+", " ", str(text or "")).strip()[:1000]
    toks = ccr_norm(raw).split()
    if not toks:
        return None, "", "final"
    if any(w in _CCR_CANCEL for w in toks) and len(toks) <= 3:
        return "pass", "", ""
    plain = [w for w in toks if w not in _CCR_FILL and w not in _CCR_OKW and w not in _CCR_NO_F and w not in _CCR_BUT and not _CCR_ADD.match(w)]
    if any(_CCR_ADD.match(w) for w in toks):
        return ("more", raw, "") if plain else (None, "", "what")
    if any(w in _CCR_NO_F for w in toks) or toks == ["na"]:
        return "no", (raw if len(plain) >= 2 else ""), ""
    if any(w in _CCR_OKW for w in toks):
        if len(plain) < 2:
            return "ok", "", ""
        return ("more" if any(w in _CCR_BUT for w in toks) else "ok"), raw, ""
    if len(plain) >= 2:                                  # an own sentence: «Ergänzen» with it
        return "more", raw, ""
    return None, "", "final"


def ccr_answer(card, text, L="de"):
    """a spoken answer to a question card -> (answer as from the buttons, "") or (None, why); why "pass" = not for the card"""
    st = card.get("stage")
    if st == "announce":
        g = ccr_go(text, L)
        if g == "pass":
            return None, "pass"
        return ({"go": g}, "") if g in (True, False) else (None, "go")
    if st == "final":
        v, note, why = ccr_final(text, L)
        if v == "pass":
            return None, "pass"
        return ({"v": v, "note": note}, "") if v else (None, why)
    if st == "questions":
        toks = ccr_norm(text).split()
        if any(w in _CCR_CANCEL for w in toks) and len(toks) <= 3:
            return None, "pass"
        sel, own, why = ccr_round(text, card.get("qs") or [], L)
        return ({"sel": sel, "own": own}, "") if sel is not None else (None, why)
    return None, "pass"
# <<< parser


CCR_SYS = (" The user talks to you as a robot face. When you show pictures or videos (show_media), say in ONE short sentence what you show - only "
           "from what you know (name, folder, date, kind; camera and persons from find) - never invent what is on them. MoveEye reads a "
           "question card aloud right after your text (announcement, questions, options) and the user answers by voice (e.g. «the first», "
           "«one and three», «Go», «OK») or by tapping: before a card say at most one short sentence and do not repeat the questions or options.")
CCR_WHY = {"go": "Sorry, I did not catch that. Say «Go» or «Not yet» – or tap the card.",
           "which": "Which one? Say e.g. «the first» or «two» – or tap the card.",
           "one": "Only one answer is possible here. Which one?",
           "each": "Please answer each question in turn, e.g. «the first, then two» – or tap the card.",
           "final": "Is it OK? Say «OK», «not OK» or what to add – or tap the card.",
           "what": "What should be added?"}
CCR_OPT = ("Option one:", "Option two:", "Option three:", "Option four:")


def ccr_why_text(why, card, L):
    """MoveEye asks again (short, in the language of the page)"""
    why = str(why or "")
    if why.startswith("range:"):
        return trf("There are only {n} options. Which one?", L, n=why[6:])
    s = tr(CCR_WHY.get(why, CCR_WHY["which"]), L)
    if why == "which" and any(q.get("multi") for q in card.get("qs") or []):
        s += " " + tr("Several answers possible, e.g. «one and three».", L)
    return s


def _ccr_dot(s):
    s = str(s or "").strip()
    return s if not s or s[-1] in ".!?:;…" else s + "."


def ccr_speech(card, L):
    """what the robot reads of a card (from the stored card, never from the browser): one line per spoken piece"""
    st = card.get("stage")
    out = []
    if st == "announce":
        out.append(trf("Questionnaire: {title}.", L, title=card.get("title") or ""))
        out.append(trf("Rounds: {r}, questions: {n}.", L, r=int(card.get("rounds") or 1), n=int(card.get("n") or 1)))
        if card.get("intro"):
            out.append(_ccr_dot(card["intro"]))
        out.append(tr("Shall we start? Say «Go» or «Not yet».", L))
    elif st == "questions":
        qs = card.get("qs") or []
        if int(card.get("rounds") or 1) > 1:
            out.append(trf("Round {k} of {n}.", L, k=int(card.get("round") or 1), n=int(card.get("rounds") or 1)))
        for i, q in enumerate(qs):
            out.append((trf("Question {i}:", L, i=i + 1) + " " if len(qs) > 1 else "") + _ccr_dot(q.get("q")))
            for k, o in enumerate((q.get("opts") or [])[:4]):
                out.append(tr(CCR_OPT[k], L) + " " + str(o.get("t") or "").rstrip(" .") + (" " + tr("(recommended)", L) if o.get("rec") else "") + ".")
            if q.get("multi"):
                out.append(tr("Several answers possible, e.g. «one and three».", L))
        if len(qs) > 1:
            out.append(tr("Answer in turn, e.g. «the first, then two».", L))
        out.append(tr("Or say it in your own words.", L))
    elif st == "final":
        out.append(tr("Final question", L) + (": " + _ccr_dot(card.get("title")) if card.get("title") else "."))
        if card.get("sum"):
            out.append(str(card["sum"]))
        out.append(tr("Is that OK? Say «OK», «not OK» or what to add.", L))
    return "\n".join(x for x in out if x.strip())


def ccr_face_job(j):
    """an answer in the face mode (the page sent «face»: the system text has the mood tag)"""
    return isinstance(j, dict) and bool(j.get("face") or (CC_FACE_SYS in str(j.get("system") or "")))


def ccr_job_speech(j, L):
    if not ccz_on("claude_form_on"):
        return ""
    fs = [a for a in j.get("acts") or [] if isinstance(a, dict) and a.get("k") == "form" and a.get("ok") is not False]
    return ccr_speech(fs[-1], L) if fs else ""


def ccr_open_card(c):
    """the card a spoken answer is meant for: the newest card, not answered, after it only MoveEye asking again"""
    fs = ccq_forms(c)
    if not fs:
        return None
    mi, _ai, card = fs[-1]
    if card.get("ans"):
        return None
    for m in (c.get("msgs") or [])[mi + 1:]:
        if m.get("role") == "assistant" and not any(isinstance(a, dict) and a.get("k") == "ccr_ask" for a in m.get("acts") or []):
            return None
    return card


def ccr_req():
    """(path, JSON body) of the running web request, or ("", {})"""
    try:
        from flask import has_request_context, request
        if has_request_context():
            d = request.get_json(force=True, silent=True)
            return request.path, (d if isinstance(d, dict) else {})
    except Exception:
        pass
    return "", {}


def ccr_unmark(cid, fid):
    with CC["lock"]:
        c = cc_load(cid)
        card = next((x for _mi, _ai, x in ccq_forms(c) if x.get("id") == fid), None) if c else None
        if card is not None and card.get("ans"):
            card["ans"] = None
            cc_save(c)


def ccr_voice(cid, q, model, lang, voice, face):
    """a message in the face mode while a card is open -> (job, err) or None (an ordinary message for Claude)"""
    L = norm_lang(lang)
    q = str(q or "").strip()
    if not q:
        return None
    with CC["lock"]:
        c = cc_load(cid)
        card = ccr_open_card(c) if c else None
    if card is None:
        return None
    ans, why = ccr_answer(card, q, L)
    if why == "pass":
        return None
    if ans is not None:
        txt, keep, err = ccq_answer(cid, card["id"], ans, L)
        if txt is None:
            ans, why = None, err
    if ans is None:                                     # unclear: MoveEye asks itself (no cloud, no costs)
        log_event("web", "Chat with Claude: spoken answer to the question card unclear - MoveEye asks again")
        msg = ccr_why_text(why, card, L) if why in CCR_WHY or str(why).startswith("range:") else tr(why, L)
        return ccf_local(cid, q[:2000], msg, L, [{"k": "ccr_ask", "id": card["id"], "en": "MoveEye asked again (spoken answer to the card unclear)"}])
    keep["voice"] = True
    if not ccq_mark(cid, card["id"], keep):              # first the card (the questions may only come after «Go»), then Claude
        return None
    j, err = _cc_ask_ccr(cid, txt + "\n🎙 «%s»" % _ccz_clean(q, 300), None, model, lang, voice, face)
    if j is None:
        ccr_unmark(cid, card["id"])
        return None, err
    j["ccr_form"] = {"id": card["id"], "ans": keep}
    log_event("web", "Chat with Claude: question card answered by voice (%s)" % card.get("stage"))
    return j, err


_cc_ask_ccr = cc_ask


# wraps: cc_ask (639zzzzk_claude_zzzz_video)
def cc_ask(cid, q, files, model, lang=None, voice=False, *a, **k):   # + 639zzzzk_claude_zzzzzz_roboter: spoken answers to a card
    cards = k.pop("cards", None)
    face = a[0] if a else k.pop("face", None)
    a = a[1:]
    path, d = ccr_req()
    if face is None and path == "/api/claude/form" and d.get("face"):
        face = True                                     # a tap in the face mode: the next answer stays short, with a mood
    if cards is None:
        cards = path == "/api/claude/ask" and bool(d.get("face") if face is None else face)
    if cards and cid and not files and ccz_on("claude_form_on"):
        try:
            r = ccr_voice(cid, q, model, lang, voice, face)
        except Exception as e:
            log_event("sys", "Chat with Claude: spoken card answer %s" % type(e).__name__)
            r = None
        if r is not None:
            return r
    return _cc_ask_ccr(cid, q, files, model, lang, voice, face, *a, **k)


_cc_call_ccr = cc_call


# wraps: cc_call (639zzzzk_claude_zzzzz_zeigen): in the face mode say what is shown; the card is read aloud by MoveEye
def cc_call(j):                                                # + 639zzzzk_claude_zzzzzz_roboter
    try:
        if ccr_face_job(j) and (ccz_on("claude_show_on") or ccz_on("claude_form_on")) and CCR_SYS not in j["system"]:
            j["system"] = j["system"] + CCR_SYS
    except Exception as e:
        log_event("sys", "Chat with Claude: robot text %s" % type(e).__name__)
    return _cc_call_ccr(j)


_cc_job_view_ccr = cc_job_view


# wraps: cc_job_view (639zzzzk_claude_zz_gesicht)
def cc_job_view(j, start=0, *a, **k):                          # + 639zzzzk_claude_zzzzzz_roboter: the card answered by voice
    v = _cc_job_view_ccr(j, start, *a, **k)
    f = j.get("ccr_form") if isinstance(j, dict) else None
    if isinstance(f, dict):
        v["form"] = f
    return v


_ccv_text_of_ccr = ccv_text_of


# wraps: ccv_text_of (639zzzzk_claude_sprache): reading on the phone - the card after the text
def ccv_text_of(d):                                            # + 639zzzzk_claude_zzzzzz_roboter
    text, fin, j = _ccv_text_of_ccr(d)
    try:
        if text is not None and j is not None and fin and ccr_face_job(j):
            sp = ccr_job_speech(j, j.get("lang") or CFG.get("lang"))
            if sp:
                text = (str(text).rstrip() + "\n\n" + sp) if str(text).strip() else sp
    except Exception as e:
        log_event("sys", "Chat with Claude: reading the card %s" % type(e).__name__)
    return text, fin, j


_ccv_say_job_ccr = ccv_say_job


# wraps: ccv_say_job (639zzzzk_claude_sprache): reading on the MoveEye loudspeaker - the card after the text
def ccv_say_job(j, L, sid=None):                               # + 639zzzzk_claude_zzzzzz_roboter
    n = _ccv_say_job_ccr(j, L, sid)
    try:
        if sid is None and ccr_face_job(j) and not CCV.get("cut") and not ccv_block():
            sp = ccr_job_speech(j, L)
            if sp:
                n += _ccv_say_job_ccr({"text": sp, "fin": True}, L, None)
    except Exception as e:
        log_event("sys", "Chat with Claude: reading the card %s" % type(e).__name__)
    return n


# PAGE_FILTERS (P8b): früher Hülle um render_page
def _pf_ccr(out, active, page):                                 # + 639zzzzk_claude_zzzzzz_roboter: pictures and cards at the robot
    if "/*CCROBO*/" in out:
        out = out.replace("/*CCROBO*/", CLAUDE_ROBO_JS, 1)
    return out


PAGE_FILTERS.append(_pf_ccr)


# ---- texts (Deutsch, Français, Italiano, Rumantsch) ---------------------------------------------------------------------------------
CCR_TX = {
    "Questionnaire: {title}.": ("Fragebogen: {title}.", "Questionnaire : {title}.", "Questionario: {title}.", "Questiunari: {title}."),
    "Rounds: {r}, questions: {n}.": ("Runden: {r}, Fragen: {n}.", "Tours : {r}, questions : {n}.", "Turni: {r}, domande: {n}.", "Rondas: {r}, dumondas: {n}."),
    "Shall we start? Say «Go» or «Not yet».": ("Sollen wir loslegen? Sag «Los» oder «Noch nicht».", "On commence ? Dis «C’est parti» ou «Pas encore».",
                                               "Cominciamo? Di «Via» o «Non ancora».", "Cumenzain nus? Di «Vinavant» u «Anc betg»."),
    "Round {k} of {n}.": ("Runde {k} von {n}.", "Tour {k} sur {n}.", "Turno {k} di {n}.", "Runda {k} da {n}."),
    "Question {i}:": ("Frage {i}:", "Question {i} :", "Domanda {i}:", "Dumonda {i}:"),
    "Option one:": ("Eins:", "Un :", "Uno:", "In:"),
    "Option two:": ("Zwei:", "Deux :", "Due:", "Dus:"),
    "Option three:": ("Drei:", "Trois :", "Tre:", "Trais:"),
    "Option four:": ("Vier:", "Quatre :", "Quattro:", "Quatter:"),
    "Several answers possible, e.g. «one and three».": ("Mehrere Antworten möglich, z. B. «eins und drei».", "Plusieurs réponses possibles, p. ex. «un et trois».",
                                                        "Più risposte possibili, p. es. «uno e tre».", "Pliras respostas pussaivlas, p. ex. «in e trais»."),
    "Answer in turn, e.g. «the first, then two».": ("Antworte der Reihe nach, z. B. «die erste, dann zwei».", "Réponds dans l’ordre, p. ex. «la première, puis deux».",
                                                    "Rispondi in ordine, p. es. «la prima, poi due».", "Respunda en urden, p. ex. «l’emprima, lura dus»."),
    "Or say it in your own words.": ("Oder sag es mit eigenen Worten.", "Ou dis-le avec tes propres mots.", "Oppure dillo con parole tue.",
                                     "U di quai cun tes atgns pleds."),
    "Is that OK? Say «OK», «not OK» or what to add.": ("Ist das OK? Sag «OK», «nicht OK» oder was ergänzt werden soll.",
                                                       "C’est OK ? Dis «OK», «pas OK» ou ce qu’il faut compléter.",
                                                       "Va bene? Di «OK», «non OK» o cosa aggiungere.", "È quai OK? Di «OK», «betg OK» u tge che duai vegnir cumplettà."),
    "Sorry, I did not catch that. Say «Go» or «Not yet» – or tap the card.": (
        "Entschuldigung, das habe ich nicht verstanden. Sag «Los» oder «Noch nicht» – oder tippe auf die Karte.",
        "Pardon, je n’ai pas compris. Dis «C’est parti» ou «Pas encore» – ou touche la carte.",
        "Scusa, non ho capito. Di «Via» o «Non ancora» – oppure tocca la scheda.",
        "Perstgisa, quai n’hai jau betg chapì. Di «Vinavant» u «Anc betg» – u tutga la carta."),
    "Which one? Say e.g. «the first» or «two» – or tap the card.": (
        "Welche? Sag z. B. «die erste» oder «zwei» – oder tippe auf die Karte.", "Laquelle ? Dis p. ex. «la première» ou «deux» – ou touche la carte.",
        "Quale? Di p. es. «la prima» o «due» – oppure tocca la scheda.", "Tgenina? Di p. ex. «l’emprima» u «dus» – u tutga la carta."),
    "Only one answer is possible here. Which one?": ("Hier geht nur eine Antwort. Welche?", "Une seule réponse est possible ici. Laquelle ?",
                                                     "Qui è possibile una sola risposta. Quale?", "Qua è mo ina resposta pussaivla. Tgenina?"),
    "There are only {n} options. Which one?": ("Es gibt nur {n} Möglichkeiten. Welche?", "Il n’y a que {n} choix. Lequel ?", "Ci sono solo {n} scelte. Quale?",
                                               "I dat mo {n} pussaivladads. Tgenina?"),
    "Please answer each question in turn, e.g. «the first, then two» – or tap the card.": (
        "Bitte jede Frage der Reihe nach beantworten, z. B. «die erste, dann zwei» – oder tippe auf die Karte.",
        "Réponds à chaque question dans l’ordre, p. ex. «la première, puis deux» – ou touche la carte.",
        "Rispondi a ogni domanda in ordine, p. es. «la prima, poi due» – oppure tocca la scheda.",
        "Respunda mintga dumonda en urden, p. ex. «l’emprima, lura dus» – u tutga la carta."),
    "Is it OK? Say «OK», «not OK» or what to add – or tap the card.": (
        "Ist es OK? Sag «OK», «nicht OK» oder was ergänzt werden soll – oder tippe auf die Karte.",
        "C’est OK ? Dis «OK», «pas OK» ou ce qu’il faut compléter – ou touche la carte.",
        "Va bene? Di «OK», «non OK» o cosa aggiungere – oppure tocca la scheda.",
        "È quai OK? Di «OK», «betg OK» u tge che duai vegnir cumplettà – u tutga la carta."),
    "What should be added?": ("Was soll ergänzt werden?", "Que faut-il compléter ?", "Cosa bisogna aggiungere?", "Tge duai vegnir cumplettà?"),
    "From the last answer": ("Aus der letzten Antwort", "De la dernière réponse", "Dall’ultima risposta", "Da l’ultima resposta"),
    "Answer by voice (hold 🎙) or tap.": ("Antworte per Stimme (🎙 halten) oder tippe.", "Réponds à la voix (maintenir 🎙) ou touche.",
                                          "Rispondi a voce (tieni 🎙) o tocca.", "Respunda cun la vusch (tegnair 🎙) u tutga."),
    "Close the pictures and cards": ("Bilder und Karten schliessen", "Fermer images et cartes", "Chiudi immagini e schede", "Serrar maletgs e cartas"),
}
hx_register(CCR_TX)
_CC_DE.update({_k: DE.get(_k, _k) for _k in CCR_TX})

_HELP_CCR = {
    "de": ('<li><b>Bilder und Fragebogen beim Gesicht:</b> der Roboter steht immer klein links oben, darunter «📝 Untertitel»; der Untertitel ist eine Sprechblase, die neben dem Kopf beginnt und darunter '
           'über die ganze Breite bis zum Eingabefeld weiterläuft (der Text fliesst um den Kopf, langer Text: blättern); 🎙 ist unten in der Leiste. '
           'zeigt Claude Bilder oder Videos (🖼) oder eine Fragebogen-Karte (📋), erscheinen sie darunter in voller Breite (Handy quer / PC: rechts '
           'daneben) – Bild antippen = gross, Video mit ▶; ✕ schliesst. Claude sagt kurz, was es zeigt (es sieht '
           'die Bilder selbst nicht). Den Fragebogen liest der Roboter vor (Ankündigung, Fragen, Möglichkeiten). Antworten per Stimme (🎙 halten): '
           '«Los», «Noch nicht», «die erste», «zwei», «die letzte», «eins und drei» (wenn mehrere gehen), bei mehreren Fragen der Reihe nach mit '
           '«dann» («die erste, dann zwei»), «OK», «nicht OK», «ergänzen: …» oder ein eigener Satz – oder antippen. Versteht MoveEye die Antwort '
           'nicht, fragt es kurz nach (ohne Cloud).</li>'),
    "en": ('<li><b>Pictures and questionnaires at the face:</b> the robot always stands small at the top left, «📝 Subtitles» below it; the subtitle is a speech bubble that begins beside the head and '
           'runs on below it over the whole width down to the input field (the text flows around the head, long text: scroll); 🎙 is in the row below. '
           'when Claude shows pictures or videos (🖼) or a question card (📋), they appear below in full width (phone sideways / PC: on the '
           'right) – tap a picture = big, video with ▶; ✕ closes. Claude says briefly what it shows (it does not see '
           'the pictures itself). The robot reads the questionnaire aloud (announcement, questions, options). Answer by voice (hold 🎙): «Go», '
           '«Not yet», «the first», «two», «the last», «one and three» (when several are allowed), several questions in turn with «then» («the '
           'first, then two»), «OK», «not OK», «add: …» or a sentence of your own – or tap. If MoveEye does not understand, it asks again briefly '
           '(without the cloud).</li>'),
    "fr": ('<li>Images et questionnaires avec le visage : le robot reste toujours petit (en haut à gauche), «📝 Sous-titres» dessous ; '
           'le sous-titre est une bulle qui commence à côté de la tête et continue dessous sur toute la largeur jusqu’au champ de saisie (le texte entoure la tête) ; 🎙 est dans la barre du bas ; images, vidéos et cartes de questions s’affichent dessous (téléphone couché / PC : à droite). Le robot lit le questionnaire ; répondre à la voix («C’est parti», «Pas encore», «la première», «deux», «un et trois», '
           '«la première, puis deux», «OK», «pas OK», une phrase à toi) ou en touchant. Si MoveEye ne comprend pas, il redemande.</li>'),
    "it": ('<li>Immagini e questionari con il volto: il robot resta sempre piccolo (in alto a sinistra), sotto «📝 Sottotitoli»; il '
           'sottotitolo è un fumetto che inizia accanto alla testa e continua sotto su tutta la larghezza fino al campo di testo (il testo gira intorno alla testa); 🎙 è nella barra in basso; immagini, video e schede di domande appaiono sotto (telefono orizzontale / PC: a destra). '
           'Il robot legge il questionario; rispondi a voce («Via», «Non ancora», «la prima», «due», «uno e tre», «la prima, poi due», «OK», '
           '«non OK», una frase tua) o toccando. Se MoveEye non capisce, chiede di nuovo.</li>'),
    "rm": ('<li>Maletgs e questiunaris cun la fatscha: il robot è adina pitschen (sura a sanestra), sutvart «📝 Suttitels»; il '
           'suttitel è ina bulla che cumenza sper il chau e cuntinuescha sutvart sur l’entira ladezza fin al champ d’endataziun (il text va enturn il chau); 🎙 è en la trav sutvart; maletgs, videos e cartas da dumondas cumparan sutvart (telefonin per traviers / PC: a dretga). Il robot legia il questiunari; respunda cun la vusch («Vinavant», «Anc betg», «l’emprima», «dus», «in e trais», '
           '«l’emprima, lura dus», «OK», «betg OK», ina atgna frasa) u tutga. Sch’el na chapescha betg, dumonda MoveEye anc ina giada.</li>'),
}


def _help_ccr(doc, lang):
    i = doc.find('<section id="claude-face"')
    if i < 0 or not _HELP_CCR.get(lang) or _HELP_CCR[lang] in doc:
        return doc
    j_ = doc.find("</ul></section>", i)
    return doc[:j_] + _HELP_CCR[lang] + doc[j_:] if j_ > 0 else doc


_hp_en_ccr = HELP_PAGE.find('<div lang="en">') if isinstance(HELP_PAGE, str) else -1
if _hp_en_ccr > 0:
    HELP_PAGE = _help_ccr(HELP_PAGE[:_hp_en_ccr], "de") + _help_ccr(HELP_PAGE[_hp_en_ccr:], "en")
for _L in ("fr", "it", "rm"):
    if isinstance(HELP_X, dict) and HELP_X.get(_L):
        HELP_X[_L] = _help_ccr(HELP_X[_L], _L)


def ccr_selftest():
    assert all(DE.get(k) and all(TRX[L].get(k) for L in ("fr", "it", "rm")) for k in CCR_TX), "texts in 5 languages"
    assert not any("ß" in x for v in CCR_TX.values() for x in v), "Swiss German: no ß"
    assert all(DE.get(k) == v[0] for k, v in CCR_TX.items()), "German as meant (no key taken by another part)"
    q2 = {"opts": [{"t": "Am Fluss"}, {"t": "Am See"}], "multi": False}
    q3 = {"opts": [{"t": "Zelt"}, {"t": "Kocher"}, {"t": "Karte"}], "multi": True}
    assert ccr_pick("die zweite", q2, "de")[0] == [1] and ccr_pick("am See", q2, "de")[0] == [1] and ccr_pick("eins und drei", q3, "de")[0] == [0, 2]
    assert ccr_pick("la première", q2, "fr")[0] == [0] and ccr_pick("uno e tre", q3, "it")[0] == [0, 2] and ccr_pick("l’emprima", q2, "rm")[0] == [0]
    assert ccr_pick("the second one", q2, "en")[0] == [1] and ccr_pick("eins und zwei", q2, "de")[2] == "one" and ccr_pick("vier", q2, "de")[2] == "range:2"
    assert ccr_go("los", "de") is True and ccr_go("noch nicht", "de") is False and ccr_go("hm", "de") is None
    assert ccr_final("OK", "de")[0] == "ok" and ccr_final("nicht OK", "de")[0] == "no" and ccr_final("ergänzen", "de")[2] == "what"
    assert ccr_round("die erste, dann zwei", [q2, q3], "de")[0] == [[0], [1]] and ccr_round("eins", [q2, q3], "de")[2] == "each"
    sp = ccr_speech({"stage": "questions", "rounds": 2, "round": 1, "qs": [{"q": "Wo?", "opts": [{"t": "Am See", "rec": True}, {"t": "Am Fluss", "rec": False}],
                                                                           "multi": False}]}, "de")
    assert "Eins: Am See (Empfohlen)." in sp and "Zwei: Am Fluss." in sp and "Runde 1 von 2." in sp
    assert "/*CCROBO*/" in CLAUDE_CHAT_PAGE and 'id="claude-face"' in HELP_PAGE and _HELP_CCR["de"] in HELP_PAGE
    out = render_page(CLAUDE_CHAT_PAGE, "more")
    assert "window.MWROBO" in out and "/*CCROBO*/" not in out and out.find("window.MWROBO = window.MWROBO") > out.find("window.MWCCX") > out.find("window.MWFACE")
    assert ccr_face_job({"face": True}) and not ccr_face_job({"system": "x"})
    return "pictures / cards at the robot, card read aloud, spoken answers (numbers, words, 5 languages), asking again, texts, manual"


SELFTEST_EXTRA.append(("Chat with Claude as a face: pictures, question cards by voice (639zzzzk_claude_zzzzzz_roboter)", ccr_selftest))
'''
zd_exec(CLAUDE_ROBO_PY, '639zzzzk_claude_zzzzzz_roboter.py')
