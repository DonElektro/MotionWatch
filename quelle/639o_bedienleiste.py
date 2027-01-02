#@ MoveEye – Teil 639o: Bedienleiste und einklappbarer Kopf (ein gemeinsamer Baustein für jede Web-Seite mit Reitern): Kopf – Reiterzeile und Statuszeile einzeln einklappbar (Griff, roter Punkt bei Warnungen, pro Gerät gemerkt); Leiste unter den Reitern – Einfach / Experte · Symbole farbig / schlicht · Beim Start: Nur Gruppen · Alle zuklappen / Meine Ansicht (639r; lange drücken: Nur Gruppen) / Alle aufklappen. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: programm, web
#@ Einstieg: _pf_mwb() (in PAGE_FILTERS: Baustein auf jeder Seite mit Reitern), MWB_JS (paintVw(): «⇕» nur ohne Live und mit Klappkarten, Beobachter für spätere Karten 20.12.2026; Seiten-Tempo 18.12.2026: items() fragt jeden Elternteil nur einmal – shown(x, memo)), MWB_CSS, mwb_tx(), mwb_help(), window.MWB_PAGE
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/joystick_klappen_test.py, werkzeuge/leiste_test.py, werkzeuge/kopf_chip_test.py, _mwb_selftest, werkzeuge/lange_seiten_klappen_test.py, werkzeuge/seiten_tempo_test.py, werkzeuge/wasdas_zoom_test.py
#@ Entscheide: Kopfbereich einklappbar, beide Teile einzeln; eine einheitliche Bedienleiste oben auf jeder Seite (Besitzer 31.10.2026); Statusleiste: ein Klappknopf, zugeklappt mit Zustand, offen ohne Doppel (Besitzer 12.12.2026); «⇕» nicht mehr auf Live (Statuszeile bekommt den Platz, «👁 1» in der ersten Zeile), dafür auf jeder anderen Seite mit Klappkarten, ohne Klappkarten ausgeblendet statt grau – auch wenn Karten später kommen (Besitzer 20.12.2026)
# Besitzer (31.10.2026, Screenshots iPad): «Kopfbereich einklappbar, beide Teile einzeln» und «eine einheitliche Bedienleiste oben auf jeder Seite»
# (bisher nur in Einstellungen: Suche mit drei Knöpfen, darunter Einfach / Experte, Symbole, Beim Start). Der Baustein kommt über
# render_page() auf JEDE Seite mit Reitern (nav.nav); die Seite kann ihn über window.MWB_PAGE anpassen:
#   simplePage() -> Seitenschlüssel für /api/ui_simple ("" = auf dieser Seite gibt es nur eine Ansicht: Einfach / Experte grau)
#   simple(on)   -> eigene Umschaltung (sonst: speichern und neu laden)
#   (3.23: der Schalter «Beim Start: Nur Gruppen» ist entfernt - der Start ist «Meine Ansicht»)
# Die drei Klapp-Knöpfe wirken auf alle sichtbaren Klappkarten der Seite (<details>, dazu die Karten der Simulator-Steuerung
# .sc-card / .sc-sub; ohne Hilfe- und Statuskarten: #g2-tt, [data-mwb-skip]); «Nur Gruppen» = oberste Karten offen, die Themen darin zu. Keine Klappkarten: «⇕» ausgeblendet; auf Live nie (Besitzer 20.12.2026). Gleiche Ids wie früher
# (#all-close, #all-groups, #all-open, #start-groups), damit Hilfe, Rundgang und Bildschirmleser sie weiter finden.
# Simulator (Godot): derselbe Baustein in scripts/bedienleiste.gd; Pi-Fenster: App._mwbar() in 570.

# key = English text: (Deutsch, Français, Italiano, Rumantsch)
_HX_MWB = {
    'Hide the tabs': ('Reiter einklappen', 'Replier les onglets', 'Comprimi le schede', 'Zuppentar ils registers'),
    'Show the tabs': ('Reiter ausklappen', 'Afficher les onglets', 'Mostra le schede', 'Mussar ils registers'),
    'Hide the status line': ('Statuszeile einklappen', 'Replier la ligne d’état', 'Comprimi la riga di stato', 'Zuppentar la lingia da status'),
    'Show the status line': ('Statuszeile ausklappen', 'Afficher la ligne d’état', 'Mostra la riga di stato', 'Mussar la lingia da status'),
    'Status': ('Status', 'État', 'Stato', 'Status'),
    'Nothing to fold on this page': ('Auf dieser Seite gibt es nichts zum Klappen', 'Rien à replier sur cette page', 'Niente da comprimere in questa pagina',
                                     'Nagut da zuppentar sin questa pagina'),
    'Symbols coloured': ('Symbole farbig', 'Symboles en couleur', 'Simboli a colori', 'Simbols colurads'),
    'plain': ('schlicht', 'simples', 'semplici', 'simpels'),
    # 3.88 (Klar stage 1): the menu «Display» of the bar and the one status line of the phone
    'Display': ('Darstellung', 'Affichage', 'Visualizzazione', 'Preschentaziun'),
    'Symbols': ('Symbole', 'Symboles', 'Simboli', 'Simbols'),
    'Fold the menus': ('Menüs auf- und zuklappen', 'Ouvrir et fermer les menus', 'Aprire e chiudere i menu', 'Avrir e serrar ils menus'),
    'Groups only': ('Nur Gruppen', 'Ouvrir seulement les groupes', 'Aprire solo i gruppi', 'Avrir mo las gruppas'),
    '1 problem': ('1 Problem', '1 problème', '1 problema', '1 problem'),
    '{n} problems': ('{n} Probleme', '{n} problèmes', '{n} problemi', '{n} problems'),
    'Status: all ok': ('Status: alles ok', 'État : tout va bien', 'Stato: tutto ok', 'Status: tut ok'),
    'Show all values': ('Alle Werte zeigen', 'Afficher toutes les valeurs', 'Mostra tutti i valori', 'Mussar tut las valurs'),
    'Status – tap: show all values': ('Status – antippen: alle Werte zeigen', 'État – toucher : afficher toutes les valeurs',
                                      'Stato – tocca: mostra tutti i valori', 'Status – tutgar: mussar tut las valurs'),
}
hx_register(_HX_MWB)

MWB_KEYS = sorted(set(_HX_MWB) | {
    "Simple", "Expert", "on", "off", "On start: groups only", "Collapse all", "Groups only", "Expand all", "My view",
    "Simple: only the important settings. «Expert» shows all of them.", "Symbols: green dot or green symbol = switched on",
    "On every start the settings show only the groups. Off: the menus open as you left them."})


def mwb_tx():
    """the texts of the bar in de / fr / it / rm (English = the key)"""
    out = {"de": {k: DE.get(k, k) for k in MWB_KEYS}}
    for L in ("fr", "it", "rm"):
        out[L] = {k: TRX[L].get(k) or (DE.get(k, k) if L == "rm" else k) for k in MWB_KEYS}
    return out


MWB_CSS = r"""<style id="mwb-css">
/* 639o: header folds (tabs, status line) and the one bar under the tabs - sizes in rem, wraps on narrow screens (no sideways scroll) */
.mwb-grip{flex:none;display:inline-flex;align-items:center;gap:.35rem;height:1.6rem;min-height:0;padding:0 .45rem;margin:0;border-radius:99px;
  border:1px solid transparent;background:none;color:var(--mut);font-size:.75rem;font-weight:600;line-height:1;cursor:pointer;box-shadow:none}
.mwb-grip:hover{color:var(--txt);border-color:var(--line)}
.mwb-grip .mwb-ch{font-style:normal;font-size:.7rem}.mwb-grip .mwb-ch::before{content:"▴"}
.mwb-grip .mwb-gl,.mwb-grip .mwb-gi,.mwb-grip .mwb-dot{display:none}
.mwb-grip .mwb-dot{width:.55rem;height:.55rem;border-radius:50%;background:var(--red);font-style:normal;flex:none}
.mwb-grip.off{border-color:var(--line);background:var(--field);padding:0 .65rem}
.mwb-grip.off .mwb-ch::before{content:"▾"}.mwb-grip.off .mwb-gl{display:inline}
.mwb-grip.off.alert{border-color:var(--red);color:var(--red)}.mwb-grip.off.alert .mwb-dot{display:inline-block;animation:mwbPulse 1.2s infinite}
.mwb-grip.off.warn .mwb-dot{display:inline-block;background:var(--yel)}
.mwb-grip.off.alert .mwb-gi{display:inline;max-width:14rem;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
@keyframes mwbPulse{50%{box-shadow:0 0 0 .3rem rgba(255,77,77,.25)}}
header>.chips>.mwb-grip{order:-10}
body.mwb-tabs-off header>nav.nav>a,body.mwb-tabs-off header>nav.subnav{display:none!important}
body.mwb-tabs-off header>nav.nav{background:none;border-color:transparent;padding:0;flex:0 0 auto!important;box-shadow:none}
body.mwb-chips-off header>.chips>:not(.mwb-grip){display:none!important}
body.mwb-chips-off header>.chips{flex:0 0 auto!important;overflow:visible!important;-webkit-mask-image:none!important;mask-image:none!important}
@media(min-width:761px){
  /* folded: both grips move up into the first line next to the name - the header shrinks to one line */
  body.mwb-tabs-off header:has(.chips)>.nav{grid-column:2!important;grid-row:1!important;justify-self:start!important}
  /* 4.77: the folded status line goes up only when the tabs are folded too (else it lay over the tabs) - else its own slim line */
  body.mwb-chips-off.mwb-tabs-off header:has(.chips)>.chips{grid-column:2!important;grid-row:1!important;justify-self:end;overflow:visible}
  body.mwb-tabs-off:not(.mwb-chips-off) header:has(.chips)>.chips{grid-row:2!important}
  body.mwb-tabs-off header:has(.chips)>.subnav{display:none!important}
}
/* narrow tablet (tabs in line 2, chips in line 3): the sub tabs in their own line 4 (before they lay over the chips) */
@media(min-width:761px) and (max-width:1299px){header:has(.chips)>.subnav{grid-column:1/4!important;grid-row:4!important}}
/* narrow screens: the status chips wrap instead of a sideways scroll row */
@media(max-width:760px){
  header>.chips{flex-wrap:wrap!important;overflow:visible!important;-webkit-mask-image:none!important;mask-image:none!important;row-gap:.3rem}
  header>.chips>.badge{font-size:.7rem;padding:.1rem .5rem;min-height:1.5rem}
}
@media(min-width:761px){.chips{flex-wrap:wrap!important;overflow:visible!important;row-gap:.35rem}}
/* 4.x (owner): no bar under the tabs any more - the tools sit at the right end of the sub-tab row (else of the status line) */
#mwbar{display:inline-flex;align-items:center;gap:.4rem;margin-left:auto;flex:none;font-size:.8rem}
#mwbar>.mwb-mt{min-height:2.4rem;padding:0 .75rem;border-radius:99px;font-size:.8rem;font-weight:650;white-space:nowrap}
#mwbar>.mwb-mt.is{border-color:var(--acc);color:var(--acc2,var(--acc))}
header>nav.subnav:has(>#mwbar){align-items:center;overflow-x:auto;scrollbar-width:none}header>nav.subnav:has(>#mwbar)::-webkit-scrollbar{display:none}
header>nav.subnav>#mwbar{position:sticky;right:0;z-index:2;background:var(--hdr,var(--bg));padding-left:.4rem;box-shadow:-10px 0 10px -6px var(--hdr,var(--bg))}#mwbar>.mwb-mt[hidden],#mwbar .mwb-vw[hidden]{display:none}
#mwbar .mwb-vbtn{min-width:2.4rem;justify-content:center;padding:0 .55rem!important}
header>.chips>#mwbar{order:99}
/* owner 20.12.2026: nothing to show in the tools (Live: no «⇕», no toggle) - no empty piece that takes room in the status line */
#mwbar:not(:has(>:not([hidden]))){display:none}
#mwbar>.mwb-mt{display:inline-flex;align-items:center;gap:.35rem}#mwbar>.mwb-mt:not(.is) .ic{display:none}
/* in the header row (no sub-tabs, no status line: Sim) only the symbol - the row has no room for a word */
.hdr-ctl>#mwbar.inctl{order:-1;margin:0!important;gap:0;padding:0;flex:none}
.hdr-ctl>#mwbar.inctl>.mwb-mt .l{display:none}.hdr-ctl>#mwbar.inctl>.mwb-mt .ic{display:inline}
.hdr-ctl>#mwbar.inctl>.mwb-mt{min-width:44px;width:44px;height:44px;min-height:44px!important;margin:0;justify-content:center;padding:0;font-size:1.05rem;box-sizing:border-box}
.hdr-ctl>#mwbar.inctl>.mwb-mt:not(.is){opacity:.55}
#mwbar #ms-find{margin-left:0}
/* 5.17 (Besitzer 21.12.2026, Variante A): the tools compact everywhere - 🎓 without the word (strong + blue ring = Expert on, faint = off),
   «⇕» and «🔍» the same small round buttons; the sub-tabs get the room */
#mwbar>.mwb-mt .l{display:none}#mwbar>.mwb-mt .ic{display:inline!important}
#mwbar>.mwb-mt,#mwbar .mwb-vbtn,#mwbar>#ms-find{min-width:2.4rem;width:2.4rem;height:2.4rem;min-height:2.4rem;padding:0!important;border-radius:99px;justify-content:center;display:inline-flex;align-items:center;font-size:1.05rem;box-sizing:border-box}
#mwbar>.mwb-mt.is{border:2px solid var(--acc)!important;background:color-mix(in srgb,var(--acc) 22%,transparent)}
#mwbar>.mwb-mt:not(.is) .ic{opacity:.45}
.mwb-icons .mwb-seg{display:flex;border:1px solid var(--line);border-radius:.6rem;overflow:hidden;background:var(--field);margin:.4rem 0}
.mwb-icons .mwb-seg button{flex:1;min-height:2.75rem;background:none;color:var(--mut);border:0;border-radius:0;font-weight:600}
.mwb-icons .mwb-seg button+button{border-left:1px solid var(--line)}.mwb-icons .mwb-seg button.on{background:var(--acc);color:#fff}
.mwb-icons h3{margin:0 0 .3rem}
#mwbar .mwb-seg{display:inline-flex;flex:none;border:1px solid var(--line);border-radius:.6rem;overflow:hidden;background:var(--field)}
#mwbar .mwb-seg button{background:none;color:var(--mut);border:0;border-radius:0;padding:.32rem .75rem;font-size:.8rem;font-weight:600;
  white-space:nowrap;min-height:0;box-shadow:none}
#mwbar .mwb-seg button+button{border-left:1px solid var(--line)}
#mwbar .mwb-seg button.on{background:var(--acc);color:#fff}
#mwbar .dis{opacity:.45;pointer-events:none}
#mwbar .mwb-sg{display:inline-flex;align-items:center;gap:.5rem;flex:none;cursor:pointer;white-space:nowrap;color:var(--txt);margin:0}
#mwbar .mwb-sg input.sw{transform:scale(.85)}
/* 3.88 (Klar stage 1): symbols and the fold buttons are in ONE menu «Display» at the right end of the bar; Simple / Expert stays in the bar */
#mwbar .mwb-vw{position:relative;margin-left:auto;flex:none}
#mwbar .mwb-vbtn{display:inline-flex;align-items:center;gap:.45rem;min-height:2.4rem;padding:0 .8rem;border-radius:.6rem;font-size:.8rem;font-weight:600;white-space:nowrap}
#mwbar .mwb-vbtn svg{width:1.1rem;height:1.1rem;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round;pointer-events:none}
#mwbar .mwb-vbtn .mwb-cv{font-style:normal;font-size:.7rem;color:var(--mut)}
#mwbar .mwb-vbtn[aria-expanded="true"]{border-color:var(--acc)}
#mwb-vpop{position:fixed;right:auto;top:0;left:0;z-index:2147483000;max-height:calc(100dvh - 16px);overflow-y:auto;width:min(19rem,calc(100vw - 1.5rem));box-sizing:border-box;background:var(--panel);
  border:1px solid var(--line);border-radius:12px;padding:.7rem .8rem .8rem;box-shadow:var(--shadow);display:flex;flex-direction:column;gap:.5rem}
#mwb-vpop[hidden]{display:none}
#mwb-vpop .mwb-vh{font-size:.78rem;color:var(--mut);font-weight:600;margin-top:.2rem}
#mwb-vpop .mwb-seg{align-self:stretch;display:flex}#mwb-vpop .mwb-seg button{flex:1;min-height:2.6rem;white-space:normal}
#mwb-vpop .mwb-fold{display:flex;flex-direction:column;gap:.35rem}
#mwb-vpop .mwb-fold button{width:100%;min-height:2.75rem;padding:0 .8rem;display:flex;align-items:center;justify-content:flex-start;gap:.7rem;border-radius:.6rem;
  font-size:.88rem;font-weight:600;text-align:left;line-height:1.2}
#mwb-vpop .mwb-fold button .l{flex:1;min-width:0;overflow-wrap:anywhere}
#mwb-vpop .mwb-fold button svg{flex:none;width:1.15rem;height:1.15rem;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round;pointer-events:none}
#mwb-vpop .mwb-fold button.cur{background:var(--acc);color:#fff;border-color:transparent}
#mwb-vpop .mwb-fold button:disabled{opacity:.4;cursor:default}
#mwbar .s{display:none}
@media(max-width:520px){
  #mwbar{padding:.35rem .6rem;gap:.35rem .45rem}
  #mwbar .mwb-seg button{padding:.3rem .7rem;font-size:.8rem}
  #mwbar .mwb-sg{font-size:.75rem;gap:.35rem}
}
/* touch screens: every button of the bar and the header grips at least 44 px high (Klar stage 1) */
@media(pointer:coarse),(max-width:760px){
  #mwbar>.mwb-mt,#mwbar .mwb-vbtn{min-height:44px}
  #mwbar>.mwb-mt,#mwbar .mwb-vbtn,#mwbar>#ms-find{width:44px;min-width:44px;height:44px}
  .mwb-grip{min-height:44px;min-width:40px;justify-content:center}
}
/* the phone: the tabs 44 px high, text in the middle */
@media(max-width:760px){header>nav.nav{align-items:stretch}header>nav.nav>a{display:inline-flex;align-items:center;justify-content:center;min-height:44px;box-sizing:border-box}
  header>nav.nav>.mwb-grip{min-width:22px;padding:0 .2rem}}
/* narrow phones: six tabs in one line in every language (it «Cronologia», rm «Protecziun» with DejaVu at 390 px) */
@media(max-width:430px){header>nav.nav{gap:1px}header>nav.nav>a{padding-left:2px!important;padding-right:2px!important}}
/* the phone: the status chips as ONE line - state, the worst thing, battery; a tap shows all chips (as before) */
.mwb-sum{display:none}
@media(max-width:760px){
  body:not(.mwb-sum-open) header:not(.hx)>.chips:has(>.mwb-sum)>.badge{display:none!important}   /* «alle Werte» (b-ok, hx) shows them too */
  .mwb-sum{display:flex;align-items:center;gap:.55rem;flex:1 1 0;min-width:0;min-height:44px;margin:0;padding:0 .8rem;border-radius:14px;
    border:1px solid var(--line);background:var(--panel);color:var(--txt);font-size:.85rem;line-height:1.2;text-align:left;cursor:pointer;box-shadow:none}
  body.mwb-sum-open .mwb-sum{flex:1 1 100%}
  .mwb-sum .mws-st{font-weight:700;white-space:nowrap}.mwb-sum .mws-st.grn{color:var(--grn)}.mwb-sum .mws-st.red,.mwb-sum .mws-st.alarm{color:var(--red)}
  .mwb-sum .mws-st.yel,.mwb-sum .mws-st.org{color:var(--yel)}
  .mwb-sum .mws-msg{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;color:var(--mut)}
  .mwb-sum .mws-msg.red{color:var(--red)}.mwb-sum .mws-msg.yel{color:var(--yel)}
  .mwb-sum .mws-bat{white-space:nowrap;color:var(--mut)}
  .mwb-sum .mws-bat.est{font-size:.8em;line-height:1.2;white-space:pre;text-align:right}   /* «geschätzt» is longer than the hours: on a second line, the problems beside it keep their place with every font */
  .mwb-sum .mws-ch{display:none}                                       /* 4.77: the one fold knob (#mwb-g-chips) - no second arrow */
  /* 4.77 (owner 12.12.2026): open = only the chips, no line on top that repeats them; the knob ▴ first in the same line, ⇕ right of it */
  body.mwb-sum-open header>.chips>.mwb-sum{display:none!important}
  /* owner 20.12.2026: the room on the right only while the tools show something (Live: no «⇕» - the chips get the room, «👁 1» in line 1) */
  body.mwb-sum-open header>.chips:has(>.mwb-sum):has(>#mwbar:has(>:not([hidden]))){position:relative;padding-right:calc(var(--mwb-w,2.75rem) + .4rem);box-sizing:border-box}
  body.mwb-sum-open header>.chips:has(>.mwb-sum)>#mwbar{position:absolute;right:0;top:0;margin:0}
  /* 4.77: open in ONE line where it fits (calm: 🛡 · Blinki · ✓ · 💰 · 👁 at 390 px) - a bit tighter, wraps only when too narrow */
  body.mwb-sum-open header>.chips:has(>.mwb-sum){column-gap:3px}
  body.mwb-sum-open header>.chips:has(>.mwb-sum)>.badge{padding-left:.4rem;padding-right:.4rem}
  body.mwb-sum-open header>.chips:has(>.mwb-sum)>#b-arm{padding:2px 8px}
  body.mwb-sum-open header>.chips:has(>.mwb-sum)>#b-ck{gap:3px;padding-left:.3rem;padding-right:.3rem}body.mwb-sum-open header>.chips:has(>.mwb-sum)>#b-ck .ck-mb{width:12px}
  body.mwb-sum-open header>.chips:has(>.mwb-sum)>#mwbar .mwb-vbtn{min-width:2.1rem;padding:0 .4rem!important}
  header>.chips>.mwb-grip#mwb-g-chips:not(.off){min-width:32px}
  .mwb-grip.off.alert .mwb-gi{max-width:8.5rem}
}
/* 4.77: the folded status line still tells: 🛡 state · a dot (green all ok / yellow / red) · 💰 (the chip itself, 639zzzzk) */
.mwb-grip .mwb-zs{display:none;font-weight:700;color:var(--txt);white-space:nowrap}
.mwb-grip.off .mwb-zs:not(:empty){display:inline}
.mwb-grip.off.has-zs .mwb-gl{display:none}
.mwb-grip.off.ok .mwb-dot{display:inline-block;background:var(--grn)}
.mwb-grip.mid .mwb-ch::before{content:"▾"}
/* 4.77: the status knob is round and framed in every state (⇕ on its right is the square menu for the cards of the page) */
header>.chips>#mwb-g-chips{border-color:var(--line);background:var(--field);border-radius:99px}
body.mwb-chips-off header>.chips>#b-ck:not([hidden]):not(.vh){display:inline-flex!important}
body.videoonly #mwbar,body.lv-mini #mwbar,body.hdrhidden #mwbar,body.mwb-nobar #mwbar{display:none!important}
</style>"""


MWB_JS = r"""<script>
(function () {
  if (window.MWB) return;
  const H = document.querySelector("header"); if (!H) return;
  const TX = window.MWB_TX || {};
  const L = () => { try { return (typeof LANG !== "undefined" && LANG) || localStorage.getItem("mw-lang") || "de"; } catch (e) { return "de"; } };
  const tr = k => ((TX[L()] || {})[k]) || k;
  const lsg = (k, d) => { try { const v = localStorage.getItem(k); return v === null ? d : v; } catch (e) { return d; } };
  const lss = (k, v) => { try { localStorage.setItem(k, v); } catch (e) {} };
  const P = () => window.MWB_PAGE || {};
  const E = (tag, cls, txt) => { const x = document.createElement(tag); if (cls) x.className = cls; if (txt != null) x.textContent = txt; return x; };
  const post = (u, d) => fetch(u, {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(d)}).then(r => r.json()).catch(() => ({}));
  const B = document.body;
  // ---- 1. the header: tabs and status line fold one by one (remembered per device: mw-hdr-tabs / mw-hdr-chips, WEB_UI_LOCAL) ----
  const nav = H.querySelector(":scope > nav.nav"), chips = H.querySelector(":scope > .chips");
  function grip(host, kind) {
    const b = E("button", "mwb-grip"); b.type = "button"; b.id = "mwb-g-" + kind;
    b.append(E("i", "mwb-ch"), E("span", "mwb-gl"), E("span", "mwb-zs"), E("i", "mwb-dot"), E("span", "mwb-gi"));
    host.insertBefore(b, host.firstChild); return b;
  }
  const G = {};
  if (nav) G.tabs = grip(nav, "tabs");
  if (chips) G.chips = grip(chips, "chips");
  function paintGrips() {
    if (G.tabs) { const off = B.classList.contains("mwb-tabs-off"), a = nav.querySelector("a.on .nl") || nav.querySelector("a.on");
      G.tabs.classList.toggle("off", off); G.tabs.querySelector(".mwb-gl").textContent = a ? a.textContent.trim() : "";
      G.tabs.title = tr(off ? "Show the tabs" : "Hide the tabs"); G.tabs.setAttribute("aria-label", G.tabs.title); G.tabs.setAttribute("aria-expanded", off ? "false" : "true"); }
    if (G.chips) { const off = B.classList.contains("mwb-chips-off");
      G.chips.classList.toggle("off", off); G.chips.classList.toggle("mid", chipsState() === "kompakt"); G.chips.querySelector(".mwb-gl").textContent = tr("Status");
      G.chips.setAttribute("aria-expanded", chipsState() === "offen" ? "true" : "false"); alerts(); }
  }
  // 4.77 (owner 12.12.2026): ONE knob for the status line, always first in its row - three steps on the phone: folded (one slim line:
  // 🛡 state · dot · 💰) → compact (the summary line, as before) → open (only the chips) → folded. Same storage as before:
  // mw-hdr-chips ("0" = folded) and mw-hdr-sum ("1" = open). A wide screen has no summary line: folded ↔ open.
  let sumSet = null;                          // setOpen of the summary line (below)
  const phone = () => !!(window.matchMedia && matchMedia("(max-width:760px)").matches);
  function chipsState() {
    if (B.classList.contains("mwb-chips-off")) return "zu";
    return phone() && document.getElementById("mwb-sum") && !B.classList.contains("mwb-sum-open") ? "kompakt" : "offen";
  }
  function chipsStep() {
    const st = chipsState(), sum = document.getElementById("mwb-sum") && phone();
    if (st === "zu") { if (sum && sumSet) sumSet(false, true); setFold("chips", false, true); }
    else if (st === "kompakt" && sumSet) sumSet(true, true);
    else { if (sumSet) sumSet(false, true); setFold("chips", true, true); }
    paintGrips();
  }
  addEventListener("resize", () => { if (G.chips) { const m = phone(); if (m !== G.chips._ph) { G.chips._ph = m; paintGrips(); } } });
  function alerts() {                         // folded status line: a red dot and a short info for alarm / error / FPS warning
    if (!G.chips) return; const red = [], yel = [];
    chips.querySelectorAll(".badge").forEach(b => { if (b.hidden || b.id === "b-sim" || b.id === "b-led" || b.classList.contains("vh")) return;   // 4.77: like the summary line (the LED mirrors the others)
      const t = (b.textContent || "").replace(/\s+/g, " ").trim(); if (!t && !b.classList.contains("alarm")) return;
      if (b.classList.contains("red") || b.classList.contains("alarm")) red.push(t || "⚠"); else if (b.classList.contains("yel") || b.classList.contains("org")) yel.push(t); });
    const off = B.classList.contains("mwb-chips-off"), g = G.chips, st = chipsState();
    g.classList.toggle("alert", off && red.length > 0); g.classList.toggle("warn", off && !red.length && yel.length > 0);
    g.classList.toggle("ok", off && !red.length && !yel.length);
    g.querySelector(".mwb-gi").textContent = red.slice(0, 2).join(" · ");
    const arm = chips.querySelector("#b-arm"), zs = arm && !arm.hidden && !arm.classList.contains("vh") ? (arm.textContent || "").replace(/\s+/g, " ").trim() : "";
    const z = g.querySelector(".mwb-zs"); if (z.textContent !== zs) z.textContent = zs; g.classList.toggle("has-zs", !!zs);
    g.title = tr(st === "zu" ? "Show the status line" : st === "kompakt" ? "Show all values" : "Hide the status line")
      + (off && red.concat(yel).length ? "\n" + red.concat(yel).join("\n") : off ? "\n" + tr("Status: all ok") : "");
    g.setAttribute("aria-label", (off && zs ? zs + " – " : "") + g.title);
  }
  function setFold(kind, off, store) {
    B.classList.toggle("mwb-" + kind + "-off", off);
    if (store) lss("mw-hdr-" + kind, off ? "0" : "1");
    paintGrips(); window.dispatchEvent(new Event("resize"));
  }
  ["tabs", "chips"].forEach(k => { if (!G[k]) return;
    G[k].onclick = e => { e.stopPropagation(); if (k === "chips") chipsStep(); else setFold(k, !B.classList.contains("mwb-" + k + "-off"), true); };
    B.classList.toggle("mwb-" + k + "-off", lsg("mw-hdr-" + k, "1") === "0"); });
  setInterval(() => { if (B.classList.contains("mwb-chips-off")) alerts(); }, 1000);
  // ---- 3.88 (Klar stage 1): the phone shows the status chips as ONE line - state · the worst thing · battery; a tap shows all
  // chips as before (remembered per device: mw-hdr-sum). Only where the status line has the protection state (b-arm).
  const SUM = chips && chips.querySelector("#b-arm") ? E("button", "mwb-sum") : null;
  let sumT = 0;
  function paintSum() {
    sumT = 0; if (!SUM) return;
    const T = b => (b.textContent || "").replace(/\s+/g, " ").trim(), shown = b => !!b && !b.hidden && !b.classList.contains("vh");
    const q = id => chips.querySelector("#" + id), arm = q("b-arm"), ok = q("b-ok");
    const bat = [q("b-batt"), q("b-pwr")].find(b => shown(b) && T(b));
    const st = SUM.querySelector(".mws-st"); st.textContent = shown(arm) ? T(arm) : "";
    st.className = "mws-st " + (arm ? [...arm.classList].filter(c => /^(grn|red|yel|org|blu|alarm|guard)$/.test(c)).join(" ") : "");
    const red = [], yel = [], skip = ["b-arm", "b-ok", "b-led", "b-sim", "b-person", "b-view", "b-count", bat ? bat.id : ""];
    chips.querySelectorAll(".badge").forEach(b => { if (!shown(b) || skip.includes(b.id)) return;
      let t = T(b); if (b.id === "b-health") { const n = parseInt(t.replace(/\D+/g, ""), 10) || 1; t = n === 1 ? tr("1 problem") : tr("{n} problems").replace("{n}", n); }
      if (!t) return;
      if (b.classList.contains("red") || b.classList.contains("alarm")) red.push(t); else if (b.classList.contains("yel") || b.classList.contains("org")) yel.push(t); });
    const parts = red.concat(yel); if (!parts.length && shown(ok) && T(ok)) parts.push(T(ok));
    const m = SUM.querySelector(".mws-msg"), mt = parts.join(" · ");
    if (m.textContent !== mt) m.textContent = mt;
    m.className = "mws-msg" + (red.length ? " red" : yel.length ? " yel" : "");
    const bt = SUM.querySelector(".mws-bat"), btt = bat ? bat.dataset.short || T(bat) : "", est = !!(bat && bat.dataset.est), btz = est ? btt.replace(" · ", "\n") : btt; if (bt.textContent !== btz) bt.textContent = btz;
    bt.classList.toggle("est", est);
    SUM.title = tr("Status – tap: show all values");
    SUM.setAttribute("aria-label", [st.textContent, mt, btt].filter(Boolean).join(", ") + " – " + SUM.title);
  }
  if (SUM) {
    SUM.type = "button"; SUM.id = "mwb-sum";
    SUM.append(E("span", "mws-st"), E("span", "mws-msg"), E("span", "mws-bat"), E("i", "mws-ch"));
    chips.insertBefore(SUM, G.chips ? G.chips.nextSibling : chips.firstChild);
    const setOpen = (v, store) => { B.classList.toggle("mwb-sum-open", v); SUM.setAttribute("aria-expanded", v ? "true" : "false");
      if (store) { lss("mw-hdr-sum", v ? "1" : "0"); window.dispatchEvent(new Event("resize")); } };
    SUM.onclick = e => { e.stopPropagation(); setOpen(!B.classList.contains("mwb-sum-open"), true); paintGrips(); };   // (a tap on the line still opens it)
    sumSet = setOpen;
    setOpen(lsg("mw-hdr-sum", "0") === "1" && !B.classList.contains("mwb-chips-off"), false);
    new MutationObserver(ms => { if (!sumT && ms.some(x => !SUM.contains(x.target))) sumT = setTimeout(paintSum, 250); })
      .observe(chips, {subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ["class", "hidden"]});
    paintSum();
  }
  // ---- 2. the tools at the right end of the sub-tab row (4.x, owner: the bar under the tabs is gone - one row less) ----
  // Simple / Expert = ONE small toggle (same storage and logic: /api/ui_simple per page); «⇕» with the fold buttons on every page
  // with fold cards - NOT on Live (owner 20.12.2026: the status line gets the room, «👁 1» stays in the first line) and gone (not grey)
  // where nothing folds (paintVw, also when cards come later: the observer under state());
  // «Symbols coloured / plain» = a row in Einstellungen → «Darstellung» (the card #mwb-icons-card, 639zzzg).
  // Where a page has no sub-tabs: the right end of the status line (the nearest row on top).
  const bar = E("span", "mwb-tools"); bar.id = "mwbar"; bar.setAttribute("role", "toolbar");
  const seg = (cls, a, b) => { const s = E("div", "mwb-seg " + cls), x = E("button"), y = E("button"); x.type = y.type = "button";
    x.innerHTML = a; y.innerHTML = b; s.append(x, y); return [s, x, y]; };
  const mt = E("button", "sec mwb-mt"); mt.type = "button"; mt.id = "mwb-mode";
  const [si, bC, bP] = seg("mwb-ic", '🎨 <span class="l"></span>', '◯ <span class="l"></span>');
  const fd = E("div", "mwb-fold");
  // 639r: «My view» (two bars + a small star) is the start; «Groups only» = long press / right click on «My view»
  const SV = {close: "M7 4l5 5 5-5M7 20l5-5 5 5", mine: "M4 5h16v5H4zM4 14h8v5H4zM18 12.6l1.2 2.4 2.6.4-1.9 1.8.5 2.6-2.4-1.3-2.4 1.3.5-2.6-1.9-1.8 2.6-.4z",
              groups: "M4 5h16v5H4zM8 14h12v5H8z", open: "M7 15l5 5 5-5M7 9l5-5 5 5"};
  const FB = {};
  [["close", "Collapse all"], ["mine", "My view"], ["groups", "Groups only"], ["open", "Expand all"]].forEach(([k, lb]) => {
    const b = E("button", "sec"); b.type = "button"; b.id = "all-" + k; b.dataset.k = lb; b.setAttribute("role", "menuitem");
    b.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="' + SV[k] + '"/></svg><span class="l"></span>';
    b.onclick = () => { if (b._long) { b._long = false; return; } fold(k); closeView(); };
    if (k === "groups") b.hidden = true;                      // «Groups only»: the long press on «My view» (and the start switch)
    FB[k] = b; fd.appendChild(b); });
  const vb = E("button", "sec mwb-vbtn"); vb.type = "button"; vb.id = "mwb-fold"; vb.setAttribute("aria-haspopup", "true"); vb.setAttribute("aria-expanded", "false");
  vb.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 9l4-4 4 4M8 15l4 4 4-4"/></svg>';
  const vp = E("div", "mwb-vpop"); vp.id = "mwb-vpop"; vp.hidden = true; vp.setAttribute("role", "menu");
  vp.append(fd);
  // 5.15 (Besitzer 20.12.2026, Einst.-Übersicht am iPhone: «⇕» nur blau umrandet, kein Menü): the sub-tab row scrolls sideways
  // (overflow) and the header has a backdrop-filter - Safari cut the menu off / placed it outside even with «fixed» in there.
  // Now the open menu lives directly in <body> (fixed, on top of everything, kept inside the screen) and goes back on close.
  function closeView() { vp.hidden = true; vb.setAttribute("aria-expanded", "false"); if (vp.parentNode !== vw) vw.appendChild(vp); }
  function placeView() {
    if (vp.parentNode !== document.body) document.body.appendChild(vp);
    const S = vp.style; S.position = "fixed"; S.right = "auto"; S.top = "0px"; S.left = "0px";
    const r = vb.getBoundingClientRect(), w = vp.offsetWidth, h = vp.offsetHeight, H = window.innerHeight, W = window.innerWidth;
    let top = r.bottom + 6;
    if (top + h > H - 8) top = r.top - h - 6 >= 8 ? r.top - h - 6 : Math.max(8, H - h - 8);
    S.top = Math.round(top) + "px";
    S.left = Math.round(Math.max(8, Math.min(W - w - 8, r.right - w))) + "px";
  }
  addEventListener("resize", () => { if (!vp.hidden) placeView(); });
  addEventListener("scroll", () => { if (!vp.hidden) placeView(); }, true);
  vb.onclick = e => { e.stopPropagation(); const open = vp.hidden; vp.hidden = !open; vb.setAttribute("aria-expanded", open ? "true" : "false"); if (open) { placeView(); state(); } };
  document.addEventListener("click", e => { if (!vp.hidden && !vp.contains(e.target) && !vb.contains(e.target)) closeView(); });
  document.addEventListener("keydown", e => { if (e.key === "Escape" && !vp.hidden) { closeView(); vb.focus(); } });
  (function () { const b = FB.mine; let tm = 0;                     // long press (touch / mouse) or right click: «Groups only»
    const go = () => { b._long = true; fold("groups"); };
    b.addEventListener("contextmenu", e => { e.preventDefault(); clearTimeout(tm); go(); setTimeout(() => { b._long = false; }, 400); });
    b.addEventListener("pointerdown", e => { if (e.button) return; clearTimeout(tm); b._long = false; tm = setTimeout(go, 600); });
    ["pointerup", "pointerleave", "pointercancel"].forEach(n => b.addEventListener(n, () => clearTimeout(tm))); })();
  const vw = E("span", "mwb-vw"); vw.append(vb, vp);
  const isLive = () => (B.dataset.tab || "") === "live" || (window.MWB_SEITE || "") === "live";
  bar.append(mt, vw);
  let hasFold = false;                                         // state(): the page has fold cards that can be seen
  function paintVw() {                                         // owner 20.12.2026: «⇕» not on Live; gone where nothing folds
    const h = isLive() || !hasFold;
    if (vw.hidden !== h) { vw.hidden = h; if (h) closeView(); }
  }
  function placeTools() {                                      // the sub-tab row - else the status line; the 🔍 of the page joins (639zzzg)
    paintVw();
    // no sub-tabs, no status line (Sim): the first button of the header row on top (on a phone only «🎓»)
    const ctl = H.querySelector(":scope > .hdr-ctl.mwk") || [...H.querySelectorAll(":scope > .hdr-ctl")].find(x => x.getClientRects().length), host = H.querySelector(":scope > nav.subnav") || H.querySelector(":scope > .chips");
    if (host) { if (bar.parentNode !== host) host.appendChild(bar); bar.classList.remove("inctl"); return; }
    if (ctl) { if (bar.parentNode !== ctl) ctl.insertBefore(bar, ctl.firstChild); bar.classList.add("inctl"); return; }    // (639t knows «mwbar»: it stays)
    if (!bar.parentNode) H.appendChild(bar);
  }
  placeTools();
  // the card «Symbols» for the row in Einstellungen → «Darstellung» (639zzzg opens it as its own page)
  const icCard = E("section", "card mwb-icons"); icCard.id = "mwb-icons-card";
  const icH = E("h3"), icN = E("p", "mut"); icCard.append(icH, si, icN);
  function placeIcons() { const S = document.getElementById("settings"); if (S && !icCard.parentNode && (B.dataset.tab || "settings") === "settings") S.appendChild(icCard); }
  placeIcons();
  // Simple / Expert of this page (586: /api/ui_simple per page); a page with only one view shows no toggle
  let SIMPLE = true;
  const pageKey = () => { const p = P(); return typeof p.simplePage === "function" ? (p.simplePage() || "") : ""; };
  function paintSimple() { const k = pageKey(); mt.hidden = !k;
    mt.innerHTML = '<span class="ic">🎓</span><span class="l"></span>'; mt.lastChild.textContent = SIMPLE ? tr("Simple") : tr("Expert");
    mt.setAttribute("aria-pressed", SIMPLE ? "false" : "true");
    mt.title = (SIMPLE ? tr("Simple") : tr("Expert")) + " – " + tr("Simple: only the important settings. «Expert» shows all of them."); mt.setAttribute("aria-label", tr("Expert") + ": " + (SIMPLE ? tr("off") : tr("on")));
    mt.classList.toggle("is", !SIMPLE); }
  async function loadSimple() { const k = pageKey();
    try { const j = await (await fetch("/api/ui_simple" + (k ? "?page=" + encodeURIComponent(k) : ""), {cache: "no-store"})).json();
      SIMPLE = !!j.on; } catch (e) {}
    paintSimple(); }
  // the ONE switch Simple / Expert (true = "simple", false = "expert")
  function setSimple(v) { if (!pageKey() || v === SIMPLE) return; SIMPLE = v; paintSimple(); const p = P();
    if (typeof p.simple === "function") return p.simple(v);
    post("/api/ui_simple", {on: v, page: pageKey()}).then(() => location.reload()); }
  mt.onclick = () => { setSimple(!SIMPLE);   // 5.17: only the symbol is left - say briefly what happened
    try { if (typeof toast === "function") toast(tr("Expert") + " " + (SIMPLE ? tr("off") : tr("on"))); } catch (e) {} };
  // symbols coloured / plain (per device, like before: mw-icons + body.icplain)
  function paintIc() { const pl = lsg("mw-icons", "color") === "plain"; bC.classList.toggle("on", !pl); bP.classList.toggle("on", pl); B.classList.toggle("icplain", pl);
    bC.setAttribute("aria-pressed", pl ? "false" : "true"); bP.setAttribute("aria-pressed", pl ? "true" : "false"); }
  function setIcons(v) { lss("mw-icons", v === "plain" ? "plain" : "color"); paintIc(); }      // the ONE switch for the symbols: "color" | "plain"
  bC.onclick = () => setIcons("color"); bP.onclick = () => setIcons("plain");
  // 3.23 (Elektro 01.11.2026): the switch «On start: groups only» is gone - the start is «My view»; «Groups only» = long press on the middle
  // ---- the three fold buttons: every fold card that can be seen on this page ----
  const EXTRA = [{sel: ".sc-card", head: ":scope > .sc-hd"}, {sel: ".sc-sub", head: ":scope > .sc-sh"}];   // simulator control (470): div cards
  const SKIP = "header,#mwbar,.pop,#viewmenu,#lv-menu,[role=dialog],.mwt-ov,#g2-tt,[data-mwb-skip]";   // help / status cards (Tipps & Tricks, Selbstdiagnose) are no groups
  // Seiten-Tempo (18.12.2026): «shown» of a node = itself and every parent up to <body> not hidden / display:none - the answer of a
  // parent is kept for one items() (memo), so a parent is asked only once (before: once per card below it, ~100 ms on /settings)
  function shown(x, memo) {
    const path = []; let r = true;
    for (let n = x; n && n !== B; n = n.parentElement) {
      if (memo && memo.has(n)) { r = memo.get(n); break; }
      path.push(n); if (n.hidden || getComputedStyle(n).display === "none") { r = false; break; }
    }
    if (memo) path.forEach(n => memo.set(n, r));       // (a hidden node: it and the nodes below it on the way are not shown)
    return r;
  }
  function items() {
    const R = document.querySelector("main") || B, out = [], seen = {}, memo = new Map();
    R.querySelectorAll("details").forEach(d => { if (d.classList.contains("inline") || d.closest(SKIP) || !shown(d, memo)) return;
      out.push({el: d, get: () => d.open, set: v => { if (d.open !== v) d.open = v; }}); });
    EXTRA.forEach(x => R.querySelectorAll(x.sel).forEach(n => { const h = n.querySelector(x.head); if (!h || n.closest(SKIP) || !shown(n, memo)) return;
      out.push({el: n, get: () => n.classList.contains("open"), set: v => { if (n.classList.contains("open") !== v) h.click(); }}); }));
    const S = new Map(out.map(o => [o.el, o]));
    out.forEach(o => { o.top = true; for (let n = o.el.parentElement; n && n !== R; n = n.parentElement) if (S.has(n)) { o.top = false; o.par = S.get(n); break; } });
    out.forEach(o => { let id = idOf(o); if (seen[id]) id += "#" + (++seen[id]); else seen[id] = 1; o.id = id; });
    return out;
  }
  // ---- 639r «My view» (Elektro 1.11.2026): the folds the user set himself - per user and page on the Pi (/api/ansicht), the same on
  // every device; without the Pi (no connection / not allowed) in this browser («mwa:…», not shared through web_ui). Kept: only what the
  // user opens / closes himself while «My view» is on. «Collapse all» / «Expand all» / «Groups only»: off, the kept view stays.
  function idOf(o) {                         // a stable id: data-view (grp:… / sec:…, the same as the Pi window), id, data-k, data-g …
    if (o._id) return o._id;
    const n = o.el, d = n.dataset || {};
    // a group of the settings: its fixed id (639wl) - the text of its title row still grows while the page is built, and it changes with the language
    let id = d.mwbId || (d.wk && n.classList.contains("lkm") ? "wk:" + d.wk : "") || d.view || n.id || (d.k ? "k:" + d.k : "") || (d.g ? "g:" + d.g : "") || (d.fold ? "f:" + d.fold : "");
    if (!id) { const h = n.querySelector(":scope > summary, :scope > .sc-hd, :scope > .sc-sh"), i = h && (h.getAttribute("data-i18n") ? h : h.querySelector("[data-i18n]"));
      const t = i ? i.getAttribute("data-i18n") : (h ? h.textContent : "");
      id = "t:" + (o.par ? idOf(o.par) + "/" : "") + String(t || "").replace(/[▾▸▼▶]/g, "").replace(/\(\d+\)/g, "").replace(/\s+/g, " ").trim().slice(0, 60); }
    return (o._id = id.slice(0, 120));
  }
  const pageId = () => String(B.dataset.tab || window.MWB_SEITE || location.pathname.replace(/^\/+|\/+$/g, "").replace(/[^a-z0-9_-]/gi, "-") || "live").toLowerCase().slice(0, 40);
  const MINE = {on: true, page: "", map: {}, ready: false, done: new WeakSet(), first: false, local: false, timer: 0, early: {}};
  const LSK = p => "mwa:ansicht:" + p;
  const foldKey = o => o.el.dataset && o.el.dataset.wk ? "wk:" + o.el.dataset.wk : o.id;      // (the id of a group comes from its text, and the text still changes while the page is built)
  const tapped = o => { if (!o || o.el.dataset.wkseite) return; if (MINE.ready) ansichtMerken(o.id, o.get()); else if (MINE.on) MINE.early[foldKey(o)] = o.get(); };
  async function mineLoad() {
    const p = pageId(); MINE.page = p; MINE.ready = false; MINE.done = new WeakSet(); MINE.touched = false; MINE.early = {};
    let j = null;
    try { const r = await fetch("/api/ansicht?seite=" + encodeURIComponent(p), {cache: "no-store"}); if (r.ok) j = await r.json(); } catch (e) {}
    if (p !== MINE.page) return;
    let m = null; MINE.local = !(j && j.ok);
    if (!MINE.local) { if (j.known) { m = {}; (j.offen || []).forEach(k => { m[k] = true; }); (j.zu || []).forEach(k => { m[k] = false; }); } MINE.first = !!j.first_groups; }
    else { try { const v = JSON.parse(lsg(LSK(p), "null")); if (v && typeof v === "object") m = v; } catch (e) {} }
    MINE.map = m || {}; MINE.known = !!m; MINE.ready = true;
    const own = MINE.early; MINE.early = {};            // tapped while the answer was on its way: the own tap wins (before: a card just closed opened again)
    if (Object.keys(own).length) items().forEach(o => { const k = foldKey(o); if (k in own) ansichtMerken(o.id, own[k]); });
    if (MINE.on) mineApply(true); state();
  }
  function mineApply(all) {                  // the kept view onto the cards (all = every card; else only cards that came later)
    if (!MINE.ready) return;
    if (!MINE.known) {                       // nothing kept yet: the first view is «Groups only» (switch was on) or as the page builds it -
      // 639wl (owner 15.12.2026 «beim ersten Aufruf alle Bereiche zu»): the folds with their own memory (details.wk, 639wa) stay as they are
      if (MINE.first && !MINE.touched) items().forEach(o => { if (!o.el.classList.contains("wk") && !o.el.dataset.wkseite) o.set(o.top); });   // kept with the first own click (the page has moved its cards by then)
      return;
    }
    items().forEach(o => { if (!all && MINE.done.has(o.el)) return; MINE.done.add(o.el);
      if (o.el.dataset.wkseite) { if (all && o.el.open && !o.el.closest(".sg-on")) o.set(false); return; }   // 31.12.2026 (moveeye-9): a group that opens as a page has no kept state
      if (o.id in MINE.map) o.set(!!MINE.map[o.id]); });
  }
  // the ONE function per change (P2 can hang the simulator in here): one card opened / closed by the user
  function ansichtMerken(id, open) {
    if (!MINE.on || !MINE.ready || !id) return;
    if (!MINE.known) { items().forEach(o => { if (!(o.id in MINE.map)) MINE.map[o.id] = o.get(); }); MINE.known = true; }   // the first own click: the whole page
    MINE.map[id] = !!open; mineSave();
    if (typeof window.MWB_ON_ANSICHT === "function") try { window.MWB_ON_ANSICHT(MINE.page, id, !!open); } catch (e) {}
  }
  function mineSave() { clearTimeout(MINE.timer); MINE.timer = setTimeout(mineFlush, 1000); }
  function mineFlush() {
    MINE.timer = 0; const p = MINE.page, o = [], z = [];
    Object.keys(MINE.map).forEach(k => (MINE.map[k] ? o : z).push(k));
    lss(LSK(p), JSON.stringify(MINE.map));
    try { fetch("/api/ansicht", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({seite: p, offen: o, zu: z}), keepalive: true})
      .then(r => { MINE.local = !r.ok; paintMine(); }).catch(() => { MINE.local = true; paintMine(); }); } catch (e) {}
  }
  addEventListener("pagehide", () => { if (MINE.timer) { clearTimeout(MINE.timer); mineFlush(); } });
  const USR = new WeakMap();                 // a fold the user clicked himself (summary / card heading) - only these are kept
  document.addEventListener("click", e => { const h = e.target.closest && e.target.closest("summary, .sc-hd, .sc-sh"); if (!h || h.closest(SKIP)) return;
    const n = h.parentElement; USR.set(n, Date.now()); if (MINE.on) MINE.touched = true;   // from now on the user folds (no start view any more)
    if (n.tagName !== "DETAILS") setTimeout(() => tapped(items().find(x => x.el === n)), 0); }, true);
  document.addEventListener("toggle", e => { const n = e.target; if (n.tagName !== "DETAILS" || !(Date.now() - (USR.get(n) || 0) < 1500)) return;
    USR.delete(n); tapped(items().find(x => x.el === n)); }, true);
  function paintMine() { const b = FB.mine; if (!b) return;
    b.title = tr("My view: the menus open and close the way you left them (kept for you on every device). Long press or right click: groups only.")
      + (MINE.local && MINE.ready ? "\n" + tr("My view – saved only on this device (no connection)") : ""); }
  function fold(k) {
    if (k === "mine") { MINE.on = true; mineApply(true); state(); return; }
    MINE.on = false; clearTimeout(MINE.timer); if (MINE.timer) mineFlush();
    const its = items();
    its.forEach(o => o.set(k === "open" || (k === "groups" && o.top)));
    state();
  }
  let stRaf = 0;
  function state() {
    stRaf = 0; if (MINE.on) mineApply(false);
    const its = items(), subs = its.filter(o => !o.top), tops = its.filter(o => o.top);
    const st = !its.length ? "" : its.every(o => o.get()) ? "open" : its.every(o => !o.get()) ? "close"
      : subs.length && tops.every(o => o.get()) && subs.every(o => !o.get()) ? "groups" : "";
    Object.keys(FB).forEach(k => { const b = FB[k], cur = MINE.on ? k === "mine" : st === k; b.classList.toggle("cur", cur); b.setAttribute("aria-pressed", cur ? "true" : "false");
      b.disabled = !its.length; b.title = its.length ? tr(b.dataset.k) : tr("Nothing to fold on this page");
      b.setAttribute("aria-label", tr(b.dataset.k)); });
    if (its.length) paintMine();
    hasFold = its.length > 0; paintVw();
  }
  const later = () => { if (!stRaf) stRaf = requestAnimationFrame(state); };
  // owner 20.12.2026: fold cards that come later (a sub page opens without a new load, a page builds its cards late) show «⇕» -
  // only changes that touch a fold card count (the status texts of the rows change often), bundled 300 ms; Live: no «⇕» at all
  const FOLDS = "details,.sc-card,.sc-sub"; let foldT = 0;
  const touchesFold = n => n && n.nodeType === 1 && (n.matches(FOLDS) || !!n.querySelector(FOLDS));
  new MutationObserver(ms => { if (foldT || isLive()) return;
    if (ms.some(m => m.type === "attributes" ? touchesFold(m.target) : [...m.addedNodes, ...m.removedNodes].some(touchesFold)))
      foldT = setTimeout(() => { foldT = 0; later(); }, 300); })
    .observe(document.querySelector("main") || B, {subtree: true, childList: true, attributes: true, attributeFilter: ["hidden", "class", "style"]});
  document.addEventListener("toggle", e => { if (e.target.tagName === "DETAILS") later(); }, true);
  document.addEventListener("click", e => { if (e.target.closest && e.target.closest(".sc-hd,.sc-sh")) setTimeout(later, 0); }, true);
  new MutationObserver(() => { later(); paintGrips(); paintSimple(); if (pageId() !== MINE.page) mineLoad(); }).observe(B, {attributes: true, attributeFilter: ["data-tab"]});
  let keySeen = null;
  function labels() {
    if (pageKey() !== keySeen) { keySeen = pageKey(); loadSimple(); }   // the page told its key later (guide 516 loads its data first)
    placeTools(); placeIcons();
    vb.title = tr("Fold the menus"); vb.setAttribute("aria-label", vb.title);
    icH.textContent = tr("Symbols"); icN.textContent = tr("Symbols: green dot or green symbol = switched on");
    Object.keys(FB).forEach(k => { FB[k].querySelector(".l").textContent = tr(FB[k].dataset.k); });
    paintSum();
    bC.querySelector(".l").textContent = tr("Symbols coloured"); bP.querySelector(".l").textContent = tr("plain");
    bC.title = tr("Symbols coloured"); bP.title = tr("plain"); si.setAttribute("aria-label", tr("Symbols: green dot or green symbol = switched on"));
    paintGrips(); paintSimple(); state();
  }
  paintIc(); labels(); mineLoad();
  [300, 1500, 4000].forEach(ms => setTimeout(labels, ms));            // after the page has built its cards and knows its language
  // one function per change (review P0): setSimple, setIcons, setStartGroups, fold("close" | "mine" | "groups" | "open"), ansichtMerken; the header folds stay per device
  window.MWB = {setSimple: setSimple, setIcons: setIcons, fold: fold, state: later, setFold: setFold, refresh: labels,
                mine: () => fold("mine"), ansichtMerken: ansichtMerken, ansicht: () => ({on: MINE.on, page: MINE.page, map: Object.assign({}, MINE.map), local: MINE.local, ready: MINE.ready})};
})();
</script>"""


# the manual: one paragraph in «Tipps & Tricks» - German and English (HELP_PAGE of 540), French, Italian, Romansh (HELP_X of 600)
MWB_HELP = {
    "de": ("<p><b>▴ Kopf einklappen, Einfach / Experte und Ansicht:</b> Die Reiterzeile klappst du mit dem kleinen "
           "Pfeil ▴ links ein und mit ▾ wieder aus. Die Statuszeile hat einen Klappknopf, immer vorne in ihrer Zeile: auf dem Handy "
           "zugeklappt → kompakt → offen → zugeklappt, am PC zu ↔ offen. Jedes Gerät merkt sich das selbst. Zugeklappt zeigt die Zeile "
           "trotzdem 🛡 den Schutz-Zustand, einen Punkt (grün alles ok, gelb Hinweis, rot Problem – bei Alarm oder Fehler mit Kurzinfo) und 💰 das Guthaben. Rechts in der Zeile mit "
           "den Unterreitern, neben 🔍, wechselt der Knopf «🎓 Experte» / «Einfach» die Ansicht der Seite (Seiten mit nur einer Ansicht haben "
           "ihn nicht). Auf Seiten mit Klappkarten (nicht auf Live, dort hat die Statuszeile den Platz) öffnet «⇕» Alle zuklappen · Meine Ansicht · Alle aufklappen – lange auf «Meine Ansicht» drücken öffnet nur die "
           "Gruppen. Symbole farbig oder schlicht: Einstellungen → Darstellung → Symbole. Auf dem Handy stehen die Status-Chips "
           "in einer Zeile: Schutz-Zustand, das Wichtigste und der Akku – antippen zeigt alle Werte.</p>"),
    "en": ("<p><b>▴ Fold the header, Simple / Expert and the view:</b> fold the tabs with the small "
           "arrow ▴ on the left and open them again with ▾. The status line has one fold knob, always first in its row: on a phone folded → "
           "compact → open → folded, on a PC folded ↔ open. Every device remembers it by itself. Folded, the line still shows 🛡 the protection "
           "state, a dot (green all ok, yellow a hint, red a problem - with a short note on an alarm or error) and 💰 the credit. At the right end of the row with the sub-tabs, next to "
           "🔍, the button «🎓 Expert» / «Simple» switches the view of the page (pages with only one view do not have it). On pages with fold cards (not on Live - there the status line has the room), «⇕» opens "
           "Collapse all · My view · Expand all - a long press on «My view» opens only the groups. Symbols coloured or plain: Settings → "
           "Display → Symbols. On a phone the status chips are one line: the protection state, the most important thing and "
           "the battery - a tap shows all values.</p>"),
    "fr": ("<p><b>▴ Replier l’en-tête, Simple / Expert et la vue :</b> replie les onglets avec la petite "
           "flèche ▴ à gauche et rouvre-les avec ▾. La ligne d’état a un seul bouton, toujours au début de sa ligne : sur le téléphone "
           "repliée → compacte → ouverte → repliée, sur le PC repliée ↔ ouverte. Chaque appareil s’en souvient. Repliée, la ligne montre quand même "
           "🛡 l’état de la protection, un point (vert tout va bien, jaune un avis, rouge un problème – avec une courte info en cas d’alarme ou d’erreur) et 💰 le crédit. À droite de la ligne des "
           "sous-onglets, à côté de 🔍, le bouton «🎓 Expert» / «Simple» change la vue de la page (les pages avec une seule vue ne l’ont pas). "
           "Sur les pages avec des cartes repliables (pas sur Direct, où la ligne d’état a la place), «⇕» ouvre Tout replier · Ma vue · Tout déplier – un appui long sur «Ma vue» n’ouvre que les groupes. Symboles en "
           "couleur ou simples : Réglages → Affichage → Symboles. Sur le téléphone, les puces d’état tiennent sur une ligne : l’état "
           "de la protection, l’essentiel et la batterie – toucher montre toutes les valeurs.</p>"),
    "it": ("<p><b>▴ Comprimere l’intestazione, Semplice / Esperto e la vista:</b> comprimi le schede con "
           "la piccola freccia ▴ a sinistra e riaprile con ▾. La riga di stato ha un solo pulsante, sempre all’inizio della sua riga: sul "
           "telefono compressa → compatta → aperta → compressa, sul PC compressa ↔ aperta. Ogni dispositivo se lo ricorda. Compressa, la riga mostra "
           "comunque 🛡 lo stato della protezione, un punto (verde tutto ok, giallo un avviso, rosso un problema – con una breve info in caso di allarme o errore) e 💰 il credito. A destra nella riga "
           "delle sotto-schede, accanto a 🔍, il pulsante «🎓 Esperto» / «Semplice» cambia la vista della pagina (le pagine con una sola vista "
           "non l’hanno). Sulle pagine con schede richiudibili (non su Live, dove la riga di stato ha lo spazio), «⇕» apre Comprimi tutto · La mia vista · Espandi tutto – una pressione lunga su «La mia vista» apre solo i "
           "gruppi. Simboli a colori o semplici: Impostazioni → Visualizzazione → Simboli. Sul telefono i chip di stato stanno su una riga: "
           "stato della protezione, la cosa più importante e la batteria – toccare mostra tutti i valori.</p>"),
    "rm": ("<p><b>▴ Zuppentar il chau, Simpel / Expert e la vista:</b> zuppenta ils registers cun la "
           "pitschna frizza ▴ a sanestra e avra els puspè cun ▾. La lingia da status ha in sulet buttun, adina al cumenzament da sia lingia: "
           "sin il telefonin zuppentada → cumpacta → averta → zuppentada, sin il PC zuppentada ↔ averta. Mintga apparat sa regorda da quai. "
           "Zuppentada mussa la lingia tuttina 🛡 il stadi da la protecziun, in punct (verd tut ok, mellen in avis, cotschen in problem – cun ina curta "
           "infurmaziun tar in alarm u sbagl) e 💰 il credit. A "
           "dretga en la lingia dals sutregisters, sper 🔍, mida il buttun «🎓 Expert» / «Simpel» la vista da la pagina (paginas cun mo ina "
           "vista n’han betg el). Sin paginas cun cartas da zuppentar (betg sin Live, là ha la lingia da status la plazza) avra «⇕» Zuppentar tut · Mia vista · Avrir tut – smatgar ditg sin «Mia vista» avra mo las gruppas. "
           "Simbols colurads u simpels: Parameters → Preschentaziun → Simbols. Sin il telefonin stattan ils chips da status en ina "
           "lingia: il stadi da la protecziun, il pli impurtant e l’accu – tutgar mussa tut las valurs.</p>"),
}


def mwb_help(doc, lang):
    """the paragraph right under the heading of «Tipps & Tricks» (once; a manual without the section stays as it is)"""
    if not isinstance(doc, str) or MWB_HELP[lang][:40] in doc:
        return doc
    i = doc.find('<section id="tips"')
    j = doc.find("</h2>", i) if i >= 0 else -1
    return doc[:j + 5] + MWB_HELP[lang] + doc[j + 5:] if j >= 0 else doc


try:                                                           # (without the data zip the pages are short stand-ins - nothing to do)
    _hp_en = HELP_PAGE.find('<div lang="en">')
    if _hp_en > 0:
        HELP_PAGE = mwb_help(HELP_PAGE[:_hp_en], "de") + mwb_help(HELP_PAGE[_hp_en:], "en")
    for _L in ("fr", "it", "rm"):
        if HELP_X.get(_L):
            HELP_X[_L] = mwb_help(HELP_X[_L], _L)
except Exception as _e:
    print(f"639o help: {_e}")


# PAGE_FILTERS (P8b): früher Hülle um render_page
def _pf_mwb(out, active, page):
    """+ 639o: the header folds and the bar under the tabs on every page with tabs (not on guest / kiosk pages)"""
    if '<nav class="nav">' not in out or "<header" not in out:
        return out
    out = out.replace("</head>", MWB_CSS + "</head>", 1)
    i = out.rfind("</body>")
    tag = ("<script>window.MWB_SEITE=" + json.dumps(re.sub(r"[^a-z0-9_-]", "-", str(active or "").lower())[:40]) + ";window.MWB_TX=" + json.dumps(mwb_tx(), ensure_ascii=False).replace("</", "<\\/") + ";</script>" + MWB_JS)
    return out[:i] + tag + out[i:] if i >= 0 else out + tag


PAGE_FILTERS.append(_pf_mwb)


def _mwb_selftest():
    p = render_page("<html><head></head><body><header><h1>MoveEye</h1><!--NAV--></header><main></main></body></html>", "live")
    assert p.count('id="mwb-css"') == 1 and "window.MWB_TX=" in p and p.count("window.MWB)") == 1, "639o: bar missing / twice"
    assert "mwbar" not in render_page("<html><head></head><body><main></main></body></html>", "guest"), "639o: bar on a page without tabs"
    tx = mwb_tx()
    for L in ("de", "fr", "it", "rm"):
        assert all(tx[L].get(k) for k in _HX_MWB), "639o: text missing in " + L
    assert {"mw-hdr-tabs", "mw-hdr-chips", "mw-hdr-sum"} <= WEB_UI_LOCAL, "639o: header folds must stay per device"
    for L_ in ("de", "en", "fr", "it", "rm"):
        assert "🎓" in MWB_HELP[L_] and "⇕" in MWB_HELP[L_], "639o: manual paragraph " + L_
    if '<section id="tips"' in HELP_PAGE:
        assert HELP_PAGE.count("🎓 Experte") == 1 and HELP_PAGE.count("🎓 Expert»") >= 1, "639o: manual de / en"
    for k in ("function chipsStep()", '"mwb-zs"', "body.mwb-sum-open header>.chips>.mwb-sum{display:none"):
        assert k in MWB_JS + MWB_CSS, "639o (4.77): one fold knob for the status line: " + k
    for k in ('id = "mwb-mode"', 'id = "mwb-fold"', 'id = "mwb-vpop"', '"groups", "Groups only"', 'icCard.id = "mwb-icons-card"', 'SUM.id = "mwb-sum"', "mw-hdr-sum",
              'setAttribute("aria-pressed"'):
        assert k in MWB_JS, "639o (4.x, one row less): toggle / ⇕ / symbols card / status line: " + k
    for k in ("const h = isLive() || !hasFold;", "hasFold = its.length > 0; paintVw();", "#mwbar:not(:has(>:not([hidden]))){display:none}",
              ":has(>#mwbar:has(>:not([hidden]))){position:relative;padding-right:", "function placeView()"):
        assert k in MWB_JS + MWB_CSS, "639o (owner 20.12.2026): «⇕» not on Live, gone where nothing folds: " + k


SELFTEST_EXTRA.append(("Header folds and bar (639o)", _mwb_selftest))
