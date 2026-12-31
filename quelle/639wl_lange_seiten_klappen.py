#@ MoveEye – Teil 639wl: lange Seiten einklappbar (Besitzer 15.12.2026) – Anleitung (/help: Kapitel + Inhalt, Suchfeld öffnet Treffer, Sprünge #… öffnen das Ziel), Blinki (/blinki/steuern: Karten + Gruppen der Rechte-Liste), Einstellungen (/settings: die Gruppen der Zeilen, nicht «Schutz»; ab 4.97.1 jede Gruppe eine Karte mit Symbol, Titel, grauer Zeile und ▸ / ▾, «Selbstdiagnose» gleich), Morse (/morse: Karten) und Bauen (/build: «Teile ankreuzen», «Meine Ansicht» öffnet keine Werkstatt-Klappe mehr) mit demselben Baustein wie die Werkstatt (639wa: wkBind, ▸ / ▾, der Browser merkt sich auf / zu in localStorage «mwbau-zu», beim Drucken / PDF alles offen); beim ersten Aufruf alles zu. Gästeseite (/info) ab 4.97.1 wieder offen wie in 4.95.1.
#@ Thema: web, programm
#@ Einstieg: _pf_lk() (PAGE_FILTERS: Seiten mit <details data-lk> = Anleitung 540, Morse 639zzz, Blinki 639zzzzk_blinki_zzz_steuern;
#@   Einstellungen = active «settings», Karten 4.97.1: gIcon() / GIC, icSpan + MWIC aus 530), LK_JS (window.LKFOLD; 5.1.1 meldet MWBAU «lk», 639zzzzzzzzzzz), LK_CSS;
#@   Programmtext in der ZIP (WL_PY, zd_exec)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/lange_seiten_klappen_test.py, werkzeuge/einst_karten_test.py, werkzeuge/ruhig_zeigen_test.py
#@ Entscheide: «zu lange Seiten einklappbar machen: /help, /info (auch /info/), /blinki/steuern, /settings, /morse, /build; /karten und
#@   /protect bleiben wie sie sind» (Besitzer 15.12.2026, Codewort 12:18); Vorbild «Passwort & Benutzer» 4.94.0 (▸ / ▾, Zustand im
#@   Browser gemerkt, Druck / PDF alles offen, Zähler nur bei Listen); beim ersten Aufruf alle Bereiche zu; Anleitung: Suchfeld oben öffnet
#@   passende Kapitel und markiert Treffer (Ctrl+F findet zugeklappte Kapitel nicht), Anker-Links (#…) öffnen das Ziel-Kapitel;
#@   4.97.1 (Besitzer 15.12.2026, Codewort 17:39–17:40): /info wieder wie in 4.95.1 (bewusst über 3 Bildschirme); Einstellungen: Gruppen-Köpfe als Karten wie
#@   in der bestätigten Skizze (Symbol links nach «Symbole: farbig / einfach», Titel fett, graue Zeile mit den ersten Einträgen, ▸ / ▾ rechts, offen = Karte
#@   umrahmt Kopf + Zeilen, «Selbstdiagnose» gleich, weniger Abstand);
#@   4.99.0 (Besitzer 15.12.2026 20:59, Codewort): Reiter «Schutz» ebenso – «Schutz» und «Modus» oben bleiben offen wie bisher, Karten ab «Bei Alarm»
# ----------------------------------------------------------------------------
# Auftrag «real-lange-seiten-klappen» (Besitzer 15.12.2026, Rundgang durchklicken.py: «ZU LANG» über 3 Bildschirme auf dem Handy).
# Nichts wird entfernt – nur eingeklappt; ids, Texte und Abläufe der Seiten bleiben.
#   * Statische Klappen einer Seite: <details data-lk="id"> in der Vorlage (Morse 639zzz, Blinki 639zzzzk_blinki_zzz_steuern, Inhalt der
#     Anleitung 540). LK_JS bindet sie mit wkBind(d, id, false) – ab Werk zu, der Browser merkt sich auf / zu (wie die Werkstatt).
#   * data-wkq (639wa): nur das Antippen des Titels wird gemerkt. Öffnet die Suche (Anleitung, Einstellungen) oder ein Sprung (#…) eine
#     Klappe, bleibt der gemerkte Zustand, wie er war (nach dem Leeren der Suche wieder wie vorher).
#   * Anleitung (540): jedes Kapitel ist schon ein <details class="hsec"> – buildHelp bindet es selbst (wkBind «help-<kapitel>»), das
#     Suchfeld (#q, gab es schon) öffnet Treffer und markiert sie; zugeklappte Kapitel stehen als kurze Zeilen untereinander (CSS in 540).
#     Das Inhaltsverzeichnis ist eine eigene Klappe «📑 Inhalt (n)» (Zähler: eine Liste).
#   * Einstellungen (Reiter «Einstellungen», nicht «Schutz»): jede Gruppe der Zeilen von 639zzzg (#ms-list > section.mg, z. B. «Kamera &
#     Kopf») wird zur Klappe mit dem Gruppentitel; 🔍 Suchen öffnet alle, solange etwas im Feld steht; ein Sprung zu einer ganzen Gruppe
#     (openId in 639zzzg) öffnet ihre Klappe.
#   * Gästeseite (/info): 4.96.0 klappte die Abschnitte der Version 2 ein – in 4.97.1 zurückgenommen (Besitzer: wieder wie 4.95.1).
#   * Bauen (639wd / 639o): «☑ Teile ankreuzen» ist eine Werkstatt-Klappe (wkBind «v6-ml»); «Meine Ansicht» (Startansicht «Nur Gruppen»)
#     öffnet keine Werkstatt-Klappe (details.wk) mehr – sie öffnete beim ersten Besuch «Vor dem Druck nachmessen» und machte die Seite lang.
#   * Ohne ZIP fehlt wkBind: die Klappen der Vorlagen sind dann ganz normale <details> (zu, antippen öffnet), alles andere wie früher.
# ----------------------------------------------------------------------------
WL_PY = r'''
_HX_WL = {
    "Contents": ("Inhalt", "Sommaire", "Indice", "Cuntegn"),
}
hx_register(_HX_WL)

# a fold of the page template inside a card (.card / .bks-card): the look of a card stays (639wa gives every .wk a line on top)
LK_CSS = ("details.card.wk{margin:0 0 14px;border-top:1px solid var(--line)}details.card.wk>summary{padding:0}"
          "details.card.wk>summary::after{transform:none}"
          # Einstellungen (4.97.1, owner's sketch 15.12.2026): every group is a card - symbol, title, a grey line with its first topics,
          # ▸ / ▾ on the right; open = the card holds the head + the rows as before (the look of the rows stays); less space between them
          ".ms-list details.lkm{margin:0;border-top:0}.ms-list details.lkm>summary{padding:4px 0;min-height:36px;align-items:center}"
          ".ms-list details.lkm>summary>.mgh{margin:0 4px;display:block}.ms-list details.lkm[open]>summary{margin-bottom:6px}"
          ".ms-list section.mg.lkc{margin:4px 0 0;border:1px solid var(--line);border-radius:14px;background:var(--panel);overflow:hidden}"
          ".ms-list section.mg.lkc:first-child{margin-top:4px}.ms-list section.mg.lkc[hidden],.ms-list section.mg.lkc.ms-none{display:none}"
          ".ms-list .lkc details.lkm>summary{padding:5px 10px 5px 12px;min-height:0;gap:12px;align-items:center;margin:0}"
          ".ms-list .lkc details.lkm[open]>summary{margin:0;border-bottom:1px solid var(--line)}"
          ".lkc .gi,#hcard.lkc>summary>.gi{width:30px;font-size:21px;margin:0}.lkc .gi .is,#hcard.lkc>summary>.gi .is{width:22px;height:22px}"
          ".lkc .lkt,#hcard.lkc .lkt{flex:1;min-width:0;display:block}"
          ".ms-list .lkc .lkt>.mgh,#hcard.lkc .lkt>span:first-child{display:block;margin:0;font-size:15px;font-weight:700;line-height:1.2;color:var(--txt);"
          "white-space:nowrap;overflow:hidden;text-overflow:ellipsis;letter-spacing:0;text-transform:none}"
          ".lkc .lks,#hcard.lkc #h-sum{display:block;margin:0;color:var(--mut);font-size:12px;font-weight:400;line-height:1.25;white-space:nowrap;"
          "overflow:hidden;text-overflow:ellipsis;letter-spacing:0;text-transform:none}"
          ".ms-list .lkc .mgl{border:0;border-radius:0;background:transparent}"
          # «Selbstdiagnose» below the list: the same card
          "body[data-tab=settings] #hcard.lkc{margin:4px 0 0;padding:0;border:1px solid var(--line);border-radius:14px;background:var(--panel);box-shadow:none}"
          "body[data-tab=settings] #hcard.lkc>summary{display:flex;align-items:center;gap:12px;padding:5px 10px 5px 12px;min-height:0;margin:0}"
          "body[data-tab=settings] #hcard.lkc>summary::after{color:var(--mut);font-size:inherit}"
          "body[data-tab=settings] #hcard.lkc[open]>summary{border-bottom:1px solid var(--line)}"
          "body[data-tab=settings] #hcard.lkc>:not(summary){margin-left:12px;margin-right:12px}body[data-tab=settings] #hcard.lkc>.btns{margin-bottom:10px}\n")

LK_JS = r"""
(function () {
if (window.LKFOLD) return; window.LKFOLD = 1;
const Q = (s, r) => [...(r || document).querySelectorAll(s)];
// 1. the folds of a page template: <details data-lk="id"> - closed at first, the browser remembers the tap on the title
function bindStatic() { if (!window.wkBind) return;
  Q("details[data-lk]:not([data-wk])").forEach(d => { d.dataset.wkq = "1"; if (window.MWSG && MWSG.ist(d)) d.dataset.wkseite = "1"; wkBind(d, d.dataset.lk, false); }); }
// 2. Einstellungen: the groups of rows (639zzzg #ms-list) - the tab «Einstellungen» and from 4.99.0 the tab «Schutz» (owner 15.12.2026 20:59:
// «die ersten zwei Bereiche, den Schutz und den Modus belassen und erst ab bei Alarm klappbar machen»; until then «/protect bleibt wie es ist»)
// 4.97.1 (owner's sketch 15.12.2026): every group is a card - symbol (follows «Symbole: farbig / einfach»: icSpan of 530), title, a grey
// line with its first topics (the titles of the rows, so in every language), ▸ / ▾; «Selbstdiagnose» gets the same look
const GIC = {"Camera & head": "📷", "Recording": "⏺", "Controls & displays": "🖥", "Display": "🎨", "Detection": "🎯", "Light & sound": "💡", "Displays & buttons": "🖥", "Extra devices": "🔌",
  "Device & battery": "🔋", "Network & access": "📶", "Questions & assistants": "💬", "Display & language": "🎨", "System & updates": "⚙",
  "More topics": "📂",
  // 4.99.0 (owner 15.12.2026 20:59): the groups of the tab «Schutz» from «Bei Alarm» on («Schutz» and «Modus» on top stay as they are)
  "At an alarm": "🚨", "Theft protection": "🔒", "Time & presence": "🗓", "Protection tools": "🧰"};
const MWIC_ADD = {                                         // plain symbols the list of 530 (MWIC) does not have yet
  "🎨": '<path d="M12 3a9 9 0 1 0 0 18c1.4 0 2-.9 2-1.9 0-1.2-1-1.6-1-2.6 0-.9.8-1.5 1.8-1.5H17a4 4 0 0 0 4-4c0-4.4-4-8-9-8z"/><circle cx="7.5" cy="11.5" r="1"/><circle cx="10" cy="7.5" r="1"/><circle cx="15" cy="7.5" r="1"/>',
  "📂": '<path d="M3 6h6l2 2h10v11H3z"/>',
  "🚨": '<path d="M6 18v-6a6 6 0 0 1 12 0v6M4 18h16v3H4zM12 2v2M3.5 5.5l1.5 1.5M20.5 5.5L19 7"/>',
  "🧰": '<rect x="3" y="8" width="18" height="12" rx="2"/><path d="M9 8V5h6v3M3 13h18"/>',
  "🩺": '<path d="M6 3v6a4 4 0 0 0 8 0V3M10 13v2a5 5 0 0 0 10 0v-1"/><circle cx="20" cy="12" r="2"/>'};
// LK_JS runs in <head>, before the page script of 530 defines MWIC / icSpan: add them at the first use
function ic(e) { try { if (typeof MWIC !== "undefined") Object.entries(MWIC_ADD).forEach(([k, v]) => { if (!MWIC[k]) MWIC[k] = v; }); } catch (x) {}
  return typeof icSpan === "function" ? icSpan(e) : null; }
function gIcon(sec) {
  const r = sec.querySelector(".mi[data-ms]"), id = r && r.dataset.ms, C = (window.MS_CONF || {})[window.MS_PAGE] || [];
  const g = id ? C.find(x => (x[1] || []).some(it => it[0] === id)) : null, e = GIC[g ? g[0] : "More topics"];
  const x = e ? ic(e) : null; if (x) return x;
  const s = document.createElement("span"); s.className = "gi"; const i = r && r.querySelector(":scope > i"); if (i) [...i.childNodes].forEach(n => s.appendChild(n.cloneNode(true)));
  return s;
}
// 21.12.2026 (owner, Gruppen-Umbau): new group (fold id of its first row) -> the group its rows came from («Aufnahme» from «Kamera & Kopf»)
const LK_FROM = {"ms-sec:Recording": "ms-source"};
function msFold() {
  // 4.99.0 (owner 15.12.2026 20:59): also the tab «Schutz» - its list #ms-list starts with «Bei Alarm»; «Schutz» and «Modus» (#sk-top)
  // stand above the list and stay open as they are
  if (!window.wkBind || !["settings", "protect"].includes(document.body.dataset.tab || "")) return;
  const L = document.getElementById("ms-list"); if (!L) return;
  let neu = false;
  Q(":scope > section.mg", L).forEach(sec => { if (sec.querySelector(":scope > details")) return;
    const h = sec.querySelector(":scope > .mgh"), b = sec.querySelector(":scope > .mgl"); if (!h || !b) return;
    const r = b.querySelector(".mi[data-ms]"), d = document.createElement("details"), sm = document.createElement("summary");
    const tt = document.createElement("span"), sub = document.createElement("small");
    tt.className = "lkt"; sub.className = "lks"; tt.append(h, sub);
    d.className = "lkm"; d.dataset.wkq = "1"; sm.append(gIcon(sec), tt); d.append(sm, b); sec.appendChild(d); sec.classList.add("lkc");
    // a stable id in every language: the first row of the group (its data-ms)
    // 21.12.2026 (Gruppen-Umbau): a new group starts as open / closed as the group its rows came from (LK_FROM), then its own memory
    const wid = "ms-" + String(sec.dataset.ms1 || (r && r.dataset.ms) || h.textContent).slice(0, 60), st0 = window.wkState ? wkState() : {};
    if (window.MWSG) d.dataset.wkseite = "1";                 // 31.12.2026 (moveeye-9): the group opens as a page (639zzzzzzzzzzzzzzyb) - always closed here
    // 23.12.2026: once - it was never kept, so opening «Kamera & Kopf» alone opened «Aufnahme» too on every later visit
    else if (LK_FROM[wid] && window.wkErst) wkErst(wid, !!st0[LK_FROM[wid]]);
    wkBind(d, wid, LK_FROM[wid] ? !!st0[LK_FROM[wid]] : false); neu = true; });
  // the grey line: the first three topics the page shows (Einfach / Experte, rights), «…» when there are more
  Q(":scope > section.lkc", L).forEach(sec => { const sub = sec.querySelector(".lks"); if (!sub) return;
    const ms = Q(".mgl > .mi", sec).filter(m => !m.hidden && !m.classList.contains("sg-mehr") && !m.classList.contains("ms-fach")), an = ms.filter(m => !m.classList.contains("ms-aus"));   // (639zzzg: not what lies
    const ns = (an.length ? an : ms).map(m => ((m.querySelector(":scope > span > b") || {}).textContent || "").trim()).filter(Boolean);                              // in the drawer «Ausgeschaltet»; its name only when nothing else is on)
    const tx = ns.slice(0, 3).join(", ") + (ns.length > 3 ? " …" : ""); if (sub.textContent !== tx) sub.textContent = tx; });
  const hc = document.getElementById("hcard"), hs = hc && hc.querySelector(":scope > summary");
  if (hs && hs.querySelector("#h-sum")) {
    if (!hc.classList.contains("lkc")) { const t1 = hs.querySelector(":scope > span[data-i18n]"), tt = document.createElement("span"); tt.className = "lkt";
      const hsum = hs.querySelector("#h-sum");
      if (t1) { hs.textContent = ""; tt.append(t1, hsum); hs.append(ic("🩺") || "", tt); hc.classList.add("lkc");
        // the symbol stands left: not twice, no «· » in front - at once on every change (a MutationObserver runs before the next paint)
        const fix = () => { if (/^\s*🩺/u.test(t1.textContent)) t1.textContent = t1.textContent.replace(/^\s*🩺\uFE0F?\s*/u, "");
          if (hsum && /^\s*·\s*/.test(hsum.textContent)) hsum.textContent = hsum.textContent.replace(/^\s*·\s*/, ""); };
        fix(); const mo = new MutationObserver(fix);
        [t1, hsum].forEach(x => x && mo.observe(x, {childList: true, characterData: true, subtree: true})); } }
  }
  if (neu) msq();
}
// 🔍 of the settings: while something stands in the field every group is open (not remembered), then again as remembered
function msq() {
  const qi = document.getElementById("ms-qi"), on = !!(qi && qi.value.trim()), st = window.wkState ? wkState() : {};
  Q("#ms-list details.lkm").forEach(d => { const k = d.dataset.wk, v = d.dataset.wkseite ? d.closest(".sg-on") : k in st ? st[k] : (LK_FROM[k] ? st[LK_FROM[k]] : false);   // 21.12.2026: LK_FROM
    const w = on || !!v; if (d.open !== w) d.open = w; });
}
document.addEventListener("input", e => { if (e.target && e.target.id === "ms-qi") setTimeout(msq, 0); }, true);
document.addEventListener("click", e => { if (e.target && e.target.closest && e.target.closest("#ms-find")) setTimeout(msq, 0); }, true);
// 3. (the guest page /info: folded in 4.96.0, taken back in 4.97.1 - owner 15.12.2026: the page as in 4.95.1)
// 4. a jump (#id) to something inside a closed fold: open the way to it, then scroll there (not «#s=…» of the settings rows)
function jump() {
  let h = ""; try { h = decodeURIComponent(location.hash.slice(1)); } catch (e) { return; }
  if (!h || /^s=/.test(h)) return;
  const x = document.getElementById(h); if (!x) return;
  let any = false;
  for (let p = x.parentElement; p; p = p.parentElement) if (p.tagName === "DETAILS" && !p.open) { p.open = true; any = true; }
  if (any) setTimeout(() => x.scrollIntoView({block: "start"}), 60);
}
function run() { pend = 0; try { bindStatic(); msFold(); } catch (e) {} if (window.MWBAU) MWBAU.fertig("lk"); }   // 639zzzzzzzzzzz: «fertig»
let pend = 0;
if (window.MWBAU) MWBAU.warte("lk");
// 639zzzzzzzzzzz: the rows of the Mehr-Stil stand («ms») - fold them into cards at once, not 120 ms later (only while the page is hidden)
document.addEventListener("mwbau", e => { if (e.detail === "ms" && document.documentElement.classList.contains("mw-bau")) { clearTimeout(pend); run(); } });
const go = () => { run(); jump();
  new MutationObserver(() => { if (!pend) { if (window.MWBAU) MWBAU.warte("lk", 1); pend = setTimeout(run, 120); } }).observe(document.body, {childList: true, subtree: true}); };
if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", go); else go();
window.addEventListener("hashchange", jump);
})();
"""


# the manual (HELP_PAGE 540 + HELP_X): one paragraph in the chapter «Schnellstart» (start), all 5 languages
_HELP_LK = {
    "de": "<b>Einklappen:</b> lange Seiten (Anleitung, Einstellungen, Schutz ab «Bei Alarm», Morse, Blinki, Bauen) sind in Bereiche eingeklappt – den Titel mit ▸ "
          "antippen öffnet ihn. Der Browser merkt sich, was offen ist; beim Drucken / PDF ist alles offen. In der Anleitung sucht das Feld oben in "
          "allen Kapiteln und öffnet die Treffer (Ctrl+F findet zugeklappte Kapitel nicht)."
          " <b>Ausgeschaltetes</b> liegt in Einstellungen und Schutz zuunterst in jeder Gruppe im Fach «Ausgeschaltet»; ein Thema, das aus ist, zeigt nur seinen Schalter, beim Einschalten erscheint der Rest. Der Punkt neben einem Thema: grün = läuft, gelb = an, aber etwas fehlt (z. B. kein Mikrofon), grau = aus.",
    "en": "<b>Folding:</b> long pages (manual, settings, protection from «At an alarm» on, Morse, Blinki, Build) are folded into parts – tap the title with ▸ to open it. "
          "The browser remembers what is open; when printing / PDF everything is open. In the manual the field on top searches all chapters and "
          "opens the hits (Ctrl+F does not find folded chapters)."
          " <b>What is off</b> lies at the end of each group of the settings and the protection in the drawer «Switched off»; a topic that is off shows only its switch, switching it on brings back the rest. The dot beside a topic: green = works, yellow = on, but something is missing (e.g. no microphone), grey = off.",
    "fr": "<b>Replier :</b> les longues pages (manuel, réglages, protection à partir de « En cas d’alarme », morse, Blinki, Construire) sont repliées en parties – toucher le "
          "titre avec ▸ pour l'ouvrir. Le navigateur se souvient de ce qui est ouvert ; à l'impression / en PDF, tout est ouvert. Dans le manuel, "
          "le champ en haut cherche dans tous les chapitres et ouvre les résultats (Ctrl+F ne trouve pas les chapitres repliés)."
          " <b>Ce qui est désactivé</b> se trouve à la fin de chaque groupe des réglages et de la protection, sous « Désactivés » ; un thème désactivé ne montre que son interrupteur, l’activer fait réapparaître le reste. Le point à côté d’un thème : vert = fonctionne, jaune = activé, mais il manque quelque chose (p. ex. pas de microphone), gris = désactivé.",
    "it": "<b>Comprimere:</b> le pagine lunghe (manuale, impostazioni, protezione da «In caso di allarme», Morse, Blinki, Costruire) sono chiuse in parti – toccare il "
          "titolo con ▸ per aprirla. Il browser ricorda cosa è aperto; in stampa / PDF è tutto aperto. Nel manuale il campo in alto cerca in tutti "
          "i capitoli e apre i risultati (Ctrl+F non trova i capitoli chiusi)."
          " <b>Ciò che è spento</b> si trova alla fine di ogni gruppo delle impostazioni e della protezione, sotto «Spenti»; un tema spento mostra solo il suo interruttore, accendendolo riappare il resto. Il punto accanto a un tema: verde = funziona, giallo = acceso, ma manca qualcosa (p. es. nessun microfono), grigio = spento.",
    "rm": "<b>Plegar:</b> paginas lungas (instrucziun, parameters, protecziun a partir da «En cas d’alarm», morse, Blinki, Construir) èn plegadas en parts – tutgar il "
          "titel cun ▸ l'avra. Il navigatur sa regorda tge ch'è avert; cun stampar / PDF è tut avert. En l'instrucziun tschertga il champ "
          "survart en tut ils chapitels ed avra ils resultats (Ctrl+F na chatta betg chapitels plegads)."
          " <b>Quai ch’è deactivà</b> è a la fin da mintga gruppa dals parameters e da la protecziun, sut «Deactivads»; in tema deactivà mussa mo ses interruptur, cun activar cumpara puspè il rest. Il punct sper in tema: verd = funcziuna, mellen = activ, ma insatge manca (p.ex. nagin microfon), grisch = deactivà.",
}


def _help_lk(doc, lang):
    i = doc.find('<section id="start"')
    if i < 0 or 'id="start-lk"' in doc[i:]:
        return doc
    j = doc.find("</section>", i)
    return doc[:j] + '<p id="start-lk">' + _HELP_LK[lang] + "</p>" + doc[j:] if j > 0 else doc


_hp_en_lk = HELP_PAGE.find('<div lang="en">')
if _hp_en_lk > 0:
    HELP_PAGE = _help_lk(HELP_PAGE[:_hp_en_lk], "de") + _help_lk(HELP_PAGE[_hp_en_lk:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_lk(HELP_X[_L], _L)


def _lk_inject(h, extra=""):
    """the fold building block (639wa WK_JS / WK_CSS, if the page has none yet) + LK_CSS / LK_JS into a finished page"""
    if "/*LKFOLD*/" in h or "WK_JS" not in globals():
        return h
    css = ("" if "/*WKFOLD*/" in h else WK_CSS + WK_CSS_PRINT) + LK_CSS
    js = ("" if "/*WKFOLD*/" in h else "<script>/*WKFOLD*/" + WK_JS + "</script>\n") + "<script>/*LKFOLD*/" + extra + LK_JS + "</script>\n"
    if "</head>" in h:
        return h.replace("</head>", "<style>" + css + "</style>\n" + js + "</head>", 1)
    return h.replace("</body>", "<style>" + css + "</style>\n" + js + "</body>", 1) if "</body>" in h else h
'''
zd_exec(WL_PY and "\n" * 34 + WL_PY, "639wl_lange_seiten_klappen.py")   # the first line of WL_PY = line 35: the line numbers are those of this file


# PAGE_FILTERS (P8b): pages with folds of the template (data-lk: manual, Morse, Blinki) and the tab «Einstellungen» (639zzzg rows).
# Outside the ZIP literal (the list hook stays in the main file); without the ZIP _lk_inject is missing - the page stays as it is.
def _pf_lk(out, active, page):
    fn = globals().get("_lk_inject")
    if fn is None:
        return out
    if 'data-lk="' in out or active in ("settings", "protect"):      # 4.99.0: «Schutz» too (cards from «Bei Alarm» on)
        return fn(out)
    return out


PAGE_FILTERS.append(_pf_lk)


# INFO_FILTERS (620): 4.96.0 folded the guest page (version 2) here - taken back in 4.97.1 (owner 15.12.2026: /info as in 4.95.1,
# deliberately longer than 3 screens; werkzeuge/durchklicken_grenzen.json «laenge_ausnahmen»)
