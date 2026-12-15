#@ MoveEye – Teil 639wl: lange Seiten einklappbar (Besitzer 15.12.2026) – Anleitung (/help: Kapitel + Inhalt, Suchfeld öffnet Treffer, Sprünge #… öffnen das Ziel), Gästeseite (/info, /info/: Abschnitte der Version 2), Blinki (/blinki/steuern: Karten + Gruppen der Rechte-Liste), Einstellungen (/settings: die Gruppen der Zeilen, nicht «Schutz»), Morse (/morse: Karten) und Bauen (/build: «Teile ankreuzen», «Meine Ansicht» öffnet keine Werkstatt-Klappe mehr) mit demselben Baustein wie die Werkstatt (639wa: wkBind, ▸ / ▾, der Browser merkt sich auf / zu in localStorage «mwbau-zu», beim Drucken / PDF alles offen); beim ersten Aufruf alles zu.
#@ Thema: web, programm
#@ Einstieg: _pf_lk() (PAGE_FILTERS: Seiten mit <details data-lk> = Anleitung 540, Morse 639zzz, Blinki 639zzzzk_blinki_zzz_steuern;
#@   Einstellungen = active «settings»), _if_lk() (INFO_FILTERS, 620: Gästeseite Version 2), LK_JS (window.LKFOLD), LK_CSS;
#@   Programmtext in der ZIP (WL_PY, zd_exec)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/lange_seiten_klappen_test.py
#@ Entscheide: «zu lange Seiten einklappbar machen: /help, /info (auch /info/), /blinki/steuern, /settings, /morse, /build; /karten und
#@   /protect bleiben wie sie sind» (Besitzer 15.12.2026, Codewort 12:18); Vorbild «Passwort & Benutzer» 4.94.0 (▸ / ▾, Zustand im
#@   Browser gemerkt, Druck / PDF alles offen, Zähler nur bei Listen); beim ersten Aufruf alle Bereiche zu; Anleitung: Suchfeld oben öffnet
#@   passende Kapitel und markiert Treffer (Ctrl+F findet zugeklappte Kapitel nicht), Anker-Links (#…) öffnen das Ziel-Kapitel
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
#   * Gästeseite (/info, Version 2 = Standard): jeder Abschnitt mit Titel (Was ist MoveEye?, Nachts, Entdecken, Pakete) wird zur Klappe;
#     Kopf (Hero), Abstimmung und Fuss bleiben. Version 1 (?v=1) bleibt wie sie ist (Bewegungen beim Scrollen hängen an der Höhe).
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
          # Einstellungen: the groups of rows (639zzzg): title outside the card as before, ▸ / ▾ on the right
          ".ms-list details.lkm{margin:0;border-top:0}.ms-list details.lkm>summary{padding:4px 0;min-height:36px;align-items:center}"
          ".ms-list details.lkm>summary>.mgh{margin:0 4px;display:block}.ms-list details.lkm[open]>summary{margin-bottom:6px}"
          # Gästeseite (own colours, maybe without --mut)
          "details.lki{border-top:0;margin:0}details.lki>summary{align-items:center;padding:6px 0}details.lki>summary>span{flex:1;min-width:0}"
          "details.lki>summary>span>h2{margin-bottom:0}details.lki>summary::after{color:var(--mut,#9fb0c3);font-size:22px}"
          "details.lki[open]>summary{margin-bottom:12px}details.lki>summary .rv{opacity:1;transform:none}\n")

LK_JS = r"""
(function () {
if (window.LKFOLD) return; window.LKFOLD = 1;
const Q = (s, r) => [...(r || document).querySelectorAll(s)];
// 1. the folds of a page template: <details data-lk="id"> - closed at first, the browser remembers the tap on the title
function bindStatic() { if (!window.wkBind) return;
  Q("details[data-lk]:not([data-wk])").forEach(d => { d.dataset.wkq = "1"; wkBind(d, d.dataset.lk, false); }); }
// 2. Einstellungen: the groups of rows (639zzzg #ms-list) - only the tab «Einstellungen» (owner: «/protect bleibt wie es ist»)
function msFold() {
  if (!window.wkBind || (document.body.dataset.tab || "") !== "settings") return;
  const L = document.getElementById("ms-list"); if (!L) return;
  let neu = false;
  Q(":scope > section.mg", L).forEach(sec => { if (sec.querySelector(":scope > details")) return;
    const h = sec.querySelector(":scope > .mgh"), b = sec.querySelector(":scope > .mgl"); if (!h || !b) return;
    const r = b.querySelector(".mi"), d = document.createElement("details"), sm = document.createElement("summary");
    d.className = "lkm"; d.dataset.wkq = "1"; sm.appendChild(h); d.append(sm, b); sec.appendChild(d);
    // a stable id in every language: the first row of the group (its data-ms)
    wkBind(d, "ms-" + String((r && r.dataset.ms) || h.textContent).slice(0, 60), false); neu = true; });
  if (neu) msq();
}
// 🔍 of the settings: while something stands in the field every group is open (not remembered), then again as remembered
function msq() {
  const qi = document.getElementById("ms-qi"), on = !!(qi && qi.value.trim()), st = window.wkState ? wkState() : {};
  Q("#ms-list details.lkm").forEach(d => { const w = on || !!st[d.dataset.wk]; if (d.open !== w) d.open = w; });
}
document.addEventListener("input", e => { if (e.target && e.target.id === "ms-qi") setTimeout(msq, 0); }, true);
document.addEventListener("click", e => { if (e.target && e.target.closest && e.target.closest("#ms-find")) setTimeout(msq, 0); }, true);
// 3. Gästeseite (version 2): every part with a title
function infoFold() {
  if (!window.LK_INFO || !window.wkBind) return;
  Q("main > section[id]").forEach(sec => { if (sec.id === "gv" || sec.querySelector("details.lki")) return;
    const w = sec.querySelector(":scope > .wrap") || sec, h = w.querySelector(":scope > h2"); if (!h) return;
    const d = document.createElement("details"), sm = document.createElement("summary"), tt = document.createElement("span");
    d.className = "lki"; d.dataset.wkq = "1";
    const k = h.previousElementSibling && h.previousElementSibling.classList.contains("kick") ? h.previousElementSibling : null;
    if (k) tt.appendChild(k); tt.appendChild(h); sm.appendChild(tt); d.appendChild(sm);
    [...w.childNodes].forEach(n => d.appendChild(n)); w.appendChild(d);
    wkBind(d, "info-" + sec.id, false); });
}
// 4. a jump (#id) to something inside a closed fold: open the way to it, then scroll there (not «#s=…» of the settings rows)
function jump() {
  let h = ""; try { h = decodeURIComponent(location.hash.slice(1)); } catch (e) { return; }
  if (!h || /^s=/.test(h)) return;
  const x = document.getElementById(h); if (!x) return;
  let any = false;
  for (let p = x.parentElement; p; p = p.parentElement) if (p.tagName === "DETAILS" && !p.open) { p.open = true; any = true; }
  if (any) setTimeout(() => x.scrollIntoView({block: "start"}), 60);
}
function run() { pend = 0; try { bindStatic(); msFold(); infoFold(); } catch (e) {} }
let pend = 0;
const go = () => { run(); jump();
  new MutationObserver(() => { if (!pend) pend = setTimeout(run, 120); }).observe(document.body, {childList: true, subtree: true}); };
if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", go); else go();
window.addEventListener("hashchange", jump);
})();
"""


# the manual (HELP_PAGE 540 + HELP_X): one paragraph in the chapter «Schnellstart» (start), all 5 languages
_HELP_LK = {
    "de": "<b>Einklappen:</b> lange Seiten (Anleitung, Einstellungen, Morse, Blinki, Bauen, Gästeseite) sind in Bereiche eingeklappt – den Titel mit ▸ "
          "antippen öffnet ihn. Der Browser merkt sich, was offen ist; beim Drucken / PDF ist alles offen. In der Anleitung sucht das Feld oben in "
          "allen Kapiteln und öffnet die Treffer (Ctrl+F findet zugeklappte Kapitel nicht).",
    "en": "<b>Folding:</b> long pages (manual, settings, Morse, Blinki, Build, guest page) are folded into parts – tap the title with ▸ to open it. "
          "The browser remembers what is open; when printing / PDF everything is open. In the manual the field on top searches all chapters and "
          "opens the hits (Ctrl+F does not find folded chapters).",
    "fr": "<b>Replier :</b> les longues pages (manuel, réglages, morse, Blinki, Construire, page des invités) sont repliées en parties – toucher le "
          "titre avec ▸ pour l'ouvrir. Le navigateur se souvient de ce qui est ouvert ; à l'impression / en PDF, tout est ouvert. Dans le manuel, "
          "le champ en haut cherche dans tous les chapitres et ouvre les résultats (Ctrl+F ne trouve pas les chapitres repliés).",
    "it": "<b>Comprimere:</b> le pagine lunghe (manuale, impostazioni, Morse, Blinki, Costruire, pagina ospiti) sono chiuse in parti – toccare il "
          "titolo con ▸ per aprirla. Il browser ricorda cosa è aperto; in stampa / PDF è tutto aperto. Nel manuale il campo in alto cerca in tutti "
          "i capitoli e apre i risultati (Ctrl+F non trova i capitoli chiusi).",
    "rm": "<b>Plegar:</b> paginas lungas (instrucziun, parameters, morse, Blinki, Construir, pagina da giasts) èn plegadas en parts – tutgar il "
          "titel cun ▸ l'avra. Il navigatur sa regorda tge ch'è avert; cun stampar / PDF è tut avert. En l'instrucziun tschertga il champ "
          "survart en tut ils chapitels ed avra ils resultats (Ctrl+F na chatta betg chapitels plegads).",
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
zd_exec(WL_PY and "\n" * 32 + WL_PY, "639wl_lange_seiten_klappen.py")   # the first line of WL_PY = line 33: the line numbers are those of this file


# PAGE_FILTERS (P8b): pages with folds of the template (data-lk: manual, Morse, Blinki) and the tab «Einstellungen» (639zzzg rows).
# Outside the ZIP literal (the list hook stays in the main file); without the ZIP _lk_inject is missing - the page stays as it is.
def _pf_lk(out, active, page):
    fn = globals().get("_lk_inject")
    if fn is None:
        return out
    if 'data-lk="' in out or active == "settings":
        return fn(out)
    return out


PAGE_FILTERS.append(_pf_lk)


def _if_lk(h, ver):                                           # INFO_FILTERS (620): the guest page, version 2 only
    fn = globals().get("_lk_inject")
    if fn is None or ver != 2:
        return h
    return fn(h, "window.LK_INFO=1;")


INFO_FILTERS.append(_if_lk)
