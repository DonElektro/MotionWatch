#@ MoveEye – Teil 639zzzzzzzzzzzzzv: wählbarer Stil «Klassisch / Apple» für die Webseite (Besitzer 21.12.2026) – ein Satz CSS-Werte
#@   (Farben, Schrift, Rundungen, Abstände), den der Schalter umstellt; Listen gruppiert mit feinen Trennlinien und grauem Pfeil,
#@   Emojis auf einem ruhigen grauen Quadrat, iOS-Schalter, Segment-Auswahl, grosser Seitentitel, Tipp-Karten zurückhaltender.
#@   Aufbau und Orte der Menüs bleiben gleich. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: web, programm
#@ Einstieg: _pf_stil() (PAGE_FILTERS), ST_CSS / ST_HEAD_JS / ST_JS, st_tx(); Zeile «Stil» unter Einstellungen › Darstellung & Sprache
#@   (MS_PAGES «settings», Karte #st-card nach #fx-card); Wert «mw-stil» in web_ui (wie «mw-icons» / «mw-theme»: für alle Geräte)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/stil_apple_test.py, st_selftest
#@ Entscheide: Stil wählbar Klassisch / Apple, ab Werk Klassisch, nur Web zuerst (Besitzer 21.12.2026, Codewort 01:56) – siehe unten wörtlich
# ----------------------------------------------------------------------------
# Entscheide des Besitzers (21.12.2026, Fragebögen 01:07–01:56, Codewort 01:56; wörtlich):
#   01:07 «Ich will das Aussehen die Menüs von Mofa etwas anpassen der ganze Menü Aufbau und die Orte sollen bleiben aber der Stil soll
#          etwas mehr nach Apple aussehen das Ganze so professionell und funktional aussehen»
#   01:48 «Ich will den Stil auswählbar haben alt oder Apple-Like…»
#   Umfang: «Grundstil, Symbole, Listen & Schalter, Ruhe, Mir gefallen die hetzigen Symbole. Ich möchte sie kombinieren.» -> Symbole
#          Variante «B»: die heutigen Emojis bleiben, auf einem ruhigen grauen Quadrat (30 × 30, Rundung 7 px, dunkel #2c2c2e).
#   Reihenfolge: «Alles in einem Paket (Empfohlen)». Pi-Fenster / Sim: «Nur Web zuerst (Empfohlen)» – Pi-Fenster und Simulator bleiben
#          vorerst wie heute (bewusste Abweichung von Regel 10). Ab Werk: «Klassisch (Empfohlen)».
#   Zusammenfassung mit Codewort: gemeinsamer Satz an Farb- / Schrift- / Rundungs- / Abstands-Werten (CSS-Variablen), den der Schalter
#          umstellt; Listen gruppiert, feine Trennlinien, grauer Pfeil rechts; iOS-Schalter; Segment-Auswahl (Aus / Wachsam / Voll);
#          grosser Seitentitel; Tipp-Karten zurückhaltender. Aufbau und Orte der Menüs bleiben gleich. Seiten mit eigenem Stil (Karte,
#          Spiele, Gästeseite) bleiben vorerst klassisch. Keine Apple-eigenen Symbole (SF Symbols).
# Umsetzung:
#   * Klassisch = genau wie bisher: jede Regel hier steht unter «html.mw-apple»; ohne die Klasse ändert sich am Aussehen nichts.
#   * Der Wert «mw-stil» (classic | apple) liegt wie «mw-icons» (Symbole) und «mw-theme» (Hell / Dunkel) in web_ui und gilt damit für
#     alle Geräte (ui_seed_script kopiert ihn vor jeder Seite in den Browser, setItem schickt ihn zurück). Ein kleines Skript im <head>
#     setzt die Klasse, bevor die Seite gezeichnet wird (kein Aufblitzen des alten Stils).
#   * Nur die Hauptseiten mit Reitern (Live, Schutz, Zonen, Verlauf, Einstellungen, Kameras, Sim, Mehr, Werkzeuge): die Vorlage wird
#     erkannt (ST_PAGES). Unterseiten aus «Mehr» mit eigenem Stil (Karte, Spiele, Radio …) und die Gästeseite bleiben klassisch.
#   * Grosser Seitentitel: der Name des Reiters (bzw. des Unter-Reiters) oben in der Seite, nicht auf Live (dort zuerst das Bild) und
#     nicht in einem Rahmen der Hülle (dort steht der Titel in der Titelzeile).
#   * Pi-Fenster (Tk) und Simulator: unverändert (Entscheid «Nur Web zuerst»).
# ----------------------------------------------------------------------------

# the main pages with tabs that follow the style (template names; looked up at call time - later parts may rebuild a template)
ST_PAGES = ("WEB_PAGE", "MORE_PAGE", "REC_PAGE", "TL_PAGE", "DIARY_PAGE", "MSG_PAGE", "LOG_PAGE", "CAMS_PAGE", "ZONES_PAGE", "SIM_PAGE",
            "TOOLS_PAGE")

# texts: [en, de, fr, it, rm] (one JSON literal: werkzeuge/bauen.py puts it into the data zip)
ST_TX_JS = r"""{
"Style": [
"Style",
"Stil",
"Style",
"Stile",
"Stil"
],
"Classic": [
"Classic",
"Klassisch",
"Classique",
"Classico",
"Classic"
],
"Apple": [
"Apple",
"Apple",
"Apple",
"Apple",
"Apple"
],
"st-note": [
"Classic is the familiar look. «Apple» is calmer and looks like the settings of an iPhone: grouped lists, the symbols on a grey square, switches and choices like on the iPhone. The menus stay the same and in the same places. Applies to every device.",
"Klassisch ist das gewohnte Aussehen. «Apple» ist ruhiger und sieht aus wie die Einstellungen eines iPhones: gruppierte Listen, die Symbole auf einem grauen Quadrat, Schalter und Auswahl wie am iPhone. Die Menüs bleiben gleich und am selben Ort. Gilt für alle Geräte.",
"Classique est l’aspect habituel. «Apple» est plus calme et ressemble aux réglages d’un iPhone : listes groupées, symboles sur un carré gris, interrupteurs et choix comme sur l’iPhone. Les menus restent les mêmes et au même endroit. Vaut pour tous les appareils.",
"Classico è l’aspetto abituale. «Apple» è più calmo e assomiglia alle impostazioni di un iPhone: elenchi raggruppati, simboli su un quadrato grigio, interruttori e scelte come sull’iPhone. I menu restano uguali e allo stesso posto. Vale per tutti i dispositivi.",
"Classic è l’aspect usità. «Apple» è pli quiet e para sco ils parameters d’in iPhone: glistas gruppadas, ils simbols sin in quadrat grisch, interruptures e tscherna sco sin l’iPhone. Ils menus restan ils medems ed al medem lieu. Vala per tut ils apparats."
],
"d:stil": [
"Classic or Apple",
"Klassisch oder Apple",
"Classique ou Apple",
"Classico o Apple",
"Classic u Apple"
]
}"""   # key: [en, de, fr, it, rm]
try:
    ST_TX = {k: tuple(v) for k, v in json.loads(ST_TX_JS).items()}
except ValueError:
    ST_TX = {}
hx_register({k: v[1:] for k, v in ST_TX.items() if len(v) == 5})   # the same texts for tr() on the server side (check of 395: fr / it / rm)


def st_tx():
    return {L: {k: v[i] for k, v in ST_TX.items()} for i, L in enumerate(("en", "de", "fr", "it", "rm"))}


# the row under Einstellungen › Darstellung & Sprache, right after «Unterseiten» (639zzzg MS_PAGES; list, not a wrapper)
try:
    _HX_MS.setdefault("Style", ST_TX["Style"][1:])
    _DX_MS.setdefault("d:stil", ST_TX["d:stil"][1:]); _DX_EN.setdefault("d:stil", ST_TX["d:stil"][0])
    for _grp, _items in (MS_PAGES or {}).get("settings", []):
        _ix = [n for n, it in enumerate(_items) if it and it[0] == "#fx-card"]
        if _ix and not any(it and it[0] == "#st-card" for it in _items):
            _items.insert(_ix[0] + 1, ["#st-card", "d:stil", "", "✨", "Style"])
except (NameError, KeyError):
    pass

# ---- the head: the class before the page paints (after ui_seed_script, which copies web_ui into the browser storage) -----------
ST_HEAD_JS = ("<script>(function(){try{if(localStorage.getItem('mw-stil')==='apple')document.documentElement.classList.add('mw-apple');}"
              "catch(e){}})();</script>")

ST_CSS = r"""<style id="st-css">
/* 639zzzzzzzzzzzzzv: style «Apple» - every rule only under html.mw-apple (Classic stays exactly as it was) */
/* 1. one set of values: colours, font, rounding, spacing (iOS dark / light) */
html.mw-apple:not(.sxnight) body{--bg:#000;--panel:#1c1c1e;--panel2:#1c1c1e;--line:#38383a;--txt:#fff;--mut:#8e8e93;--acc:#0a84ff;--acc2:#409cff;
  --red:#ff453a;--grn:#30d158;--yel:#ffd60a;--blu:#0a84ff;--org:#ff9f0a;--pur:#bf5af2;--field:#1c1c1e;--btn2:#2c2c2e;--hdr:rgba(22,22,24,.78);
  --glow:transparent;--shadow:none;--r:12px;--card:#1c1c1e;--ap-ic:#2c2c2e;--ap-chev:#5b5b60;--ap-fill:rgba(118,118,128,.24);--ap-sel:#636366;
  --ap-sw:#39393d;--ap-tip:#1c1c1e;--ap-hdrs:#111113}
html.mw-apple:not(.sxnight) body.light{--bg:#f2f2f7;--panel:#fff;--panel2:#fff;--line:#c6c6c8;--txt:#000;--mut:#6c6c70;--acc:#007aff;--acc2:#3395ff;
  --red:#ff3b30;--grn:#34c759;--yel:#a37700;--blu:#007aff;--org:#c96a00;--pur:#af52de;--field:#fff;--btn2:#e5e5ea;--hdr:rgba(249,249,251,.82);
  --card:#fff;--ap-ic:#e5e5ea;--ap-chev:#c4c4c7;--ap-fill:rgba(118,118,128,.12);--ap-sel:#fff;--ap-sw:#e9e9ea;--ap-tip:#fff;--ap-hdrs:#f8f8fa}
html.mw-apple body{font-family:-apple-system,BlinkMacSystemFont,system-ui,"SF Pro Text","Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;
  background:var(--bg);background-image:none;-webkit-font-smoothing:antialiased;letter-spacing:-.01em}
html.mw-apple :is(button,input,select,textarea){font-family:inherit}
/* 2. header: translucent bar, hairline, the tabs without a filled box (the chosen one in blue) */
html.mw-apple header{background:var(--hdr);border-bottom:.5px solid var(--line);box-shadow:none;-webkit-backdrop-filter:saturate(180%) blur(20px);backdrop-filter:saturate(180%) blur(20px)}
html.mw-apple header nav.nav{background:transparent;border:0;box-shadow:none}
html.mw-apple header nav.nav a{color:var(--mut);background:transparent!important;box-shadow:none!important;border-color:transparent!important}
html.mw-apple header nav.nav a.on{color:var(--acc)!important}html.mw-apple header nav.nav a.on *{color:inherit}
html.mw-apple header .hdr-ctl button.ic{background:transparent!important;border:0!important;box-shadow:none!important;color:var(--acc)}
html.mw-apple header>nav.subnav>#mwbar{background:var(--ap-hdrs);box-shadow:-10px 0 10px -6px var(--ap-hdrs)}
html.mw-apple .subnav a{border:0;background:var(--ap-fill);color:var(--txt);font-weight:500}
html.mw-apple .subnav a.on{background:var(--acc);color:#fff;border:0}
html.mw-apple #mwb-sum{background:var(--ap-fill)!important;border:0!important;box-shadow:none!important}
html.mw-apple header .mwb-grip{background:transparent!important;border:0!important;box-shadow:none!important;color:var(--ap-chev)}
/* 3. buttons and fields: filled blue, grey with blue text, rounder, no shadows */
html.mw-apple :is(button,.btn){border-radius:10px;box-shadow:none;font-weight:600}
html.mw-apple :is(button.sec,.btn.sec){background:var(--ap-fill);border:0;color:var(--txt)}
html.mw-apple :is(button,.btn):hover{filter:none;opacity:.88}
html.mw-apple :is(select,input[type=text],input[type=number],input[type=date],input[type=time],input[type=password],input[type=search],textarea){
  background:var(--ap-fill);border:0;border-radius:10px}
html.mw-apple :is(select,input,textarea):focus{box-shadow:0 0 0 3px rgba(10,132,255,.35)}
/* 4. cards: plain surfaces, no border, no gradient, no shadow */
html.mw-apple .card{background:var(--panel);border:0;border-radius:12px;box-shadow:none}
html.mw-apple details.card>summary::after{content:"›"!important;color:var(--ap-chev);font-size:22px;font-weight:600;line-height:1;transform:none!important;transition:transform .2s}
html.mw-apple details.card[open]>summary::after{transform:rotate(90deg)!important}
/* 5. lists: grouped, fine separators (from the text on), grey › on the right */
html.mw-apple .ms-list .mgl,html.mw-apple .mgl{border:0;border-radius:12px;background:var(--panel)}
html.mw-apple .ms-list section.mg.lkc{border:0;border-radius:12px;margin-top:10px}
html.mw-apple .ms-list .lkc .mgl{border-radius:0;background:transparent}
html.mw-apple .ms-list .lkc details.lkm[open]>summary{border-bottom:.5px solid var(--line)}
html.mw-apple .mgh{color:var(--txt)}
html.mw-apple :is(.ms-list section.mg.lkc:has(>details.lkm[open]),.kmc:has(>details[open]),body[data-tab=settings] #hcard.lkc[open]){border-color:transparent!important;box-shadow:none!important}
html.mw-apple :is(.ms-list .lkc details.lkm[open]>.mgl,.kmc>details[open]>.kmb,body[data-tab=settings] #hcard.lkc[open]>.kmb){margin:0!important;border:0!important;border-radius:0!important;background:transparent!important}
html.mw-apple :is(.ms-list .lkc details.lkm[open]>summary .lkt>.mgh,.kmc>details[open]>summary .mgh){color:var(--txt)!important}
html.mw-apple section.mg>h2.mgh{font-size:20px;font-weight:700;letter-spacing:-.02em}
html.mw-apple .mgl>.mi:not([hidden])~.mi{border-top:0!important}
html.mw-apple .mgl>.mi{position:relative;border:0!important;background:transparent;min-height:50px;gap:14px;padding:8px 14px 8px 16px}
html.mw-apple .mgl>.mi:not([hidden])~.mi:not([hidden])::before{content:"";position:absolute;top:0;right:0;left:60px;border-top:.5px solid var(--line);pointer-events:none}
html.mw-apple .mgl>.mi:hover{background:rgba(127,127,135,.1)}html.mw-apple .mgl>.mi:active{background:rgba(127,127,135,.2)}
html.mw-apple .mi b{font-weight:500;font-size:16px;letter-spacing:-.015em}
html.mw-apple .mi small{color:var(--mut);font-size:13px;font-weight:400}
html.mw-apple .mi .ms-st{color:var(--mut);font-size:14px;font-weight:400}
html.mw-apple .mi .ms-st.on{color:var(--mut)}
html.mw-apple .mi>.ar,html.mw-apple .mi .ar{color:var(--ap-chev);font-size:22px;font-weight:600}
html.mw-apple :is(details.lkm,details.wk,details.g2-tt)>summary::after{content:"›"!important;color:var(--ap-chev)!important;font-size:22px;font-weight:600;line-height:1;
  display:inline-block;transition:transform .2s}
html.mw-apple :is(details.lkm,details.wk,details.g2-tt)[open]>summary::after{transform:rotate(90deg)}
/* 6. the symbols: today's emojis on a calm grey square, all the same size and aligned (variant «B») */
html.mw-apple .mi>i,html.mw-apple .gi,html.mw-apple #ms-bar>.fx-ic,html.mw-apple .fx-bar>.fx-ic{
  width:30px!important;height:30px!important;min-width:30px;flex:none;display:inline-flex!important;align-items:center;justify-content:center;
  border-radius:7px;background:var(--ap-ic);font-size:18px!important;line-height:1;margin:0!important;font-style:normal;overflow:hidden}
html.mw-apple .gi .ie,html.mw-apple .gi>*{font-size:18px!important;line-height:1}
html.mw-apple .mi>i svg,html.mw-apple .gi svg,html.mw-apple .gi .is{width:19px!important;height:19px!important}
html.mw-apple .mi>i:empty{background:transparent}
/* 7. switches like on the iPhone */
html.mw-apple input.sw{width:51px;height:31px;border-radius:16px;background:var(--ap-sw);transition:background .2s}
html.mw-apple input.sw::after{top:2px;left:2px;width:27px;height:27px;box-shadow:0 3px 8px rgba(0,0,0,.15),0 3px 1px rgba(0,0,0,.06)}
html.mw-apple input.sw:checked{background:var(--grn)}html.mw-apple input.sw:checked::after{left:22px}
html.mw-apple body.light input.sw{background:var(--ap-sw)}html.mw-apple body.light input.sw:checked{background:var(--grn)}
/* 8. a choice of few: one segmented control (Aus / Wachsam / Voll, Unterseiten, Stil, .seg) */
html.mw-apple .prt-seg,html.mw-apple .fx-pick,html.mw-apple .seg{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(0,1fr);gap:2px;padding:2px;
  border:0;border-radius:9px;background:var(--ap-fill)}
html.mw-apple .prt-seg>button,html.mw-apple .fx-pick>button,html.mw-apple .seg>button{background:transparent!important;border:0!important;outline:0!important;
  box-shadow:none!important;color:var(--txt)!important;border-radius:7px!important;min-height:36px;font-weight:500}
html.mw-apple .prt-seg>button.on,html.mw-apple .fx-pick>button[aria-checked="true"],html.mw-apple .seg>button.on{background:var(--ap-sel)!important;font-weight:600;
  box-shadow:0 3px 8px rgba(0,0,0,.12),0 3px 1px rgba(0,0,0,.04)!important}
html.mw-apple .fx-pick{grid-auto-flow:row;grid-template-columns:1fr 1fr}
html.mw-apple .fx-pick>button{min-height:44px;font-size:15px}
html.mw-apple #sk-top .prt-b{flex-direction:row;gap:6px;min-height:40px;padding:4px 6px!important;font-size:15px}
html.mw-apple #sk-top .prt-b .ic{font-size:16px}
html.mw-apple .mode-grid button{background:var(--ap-fill)!important;border:0!important;color:var(--txt)!important;outline:0!important;border-radius:10px!important}
html.mw-apple .mode-grid button.on{background:rgba(10,132,255,.22)!important;box-shadow:inset 0 0 0 2px var(--acc)!important}
html.mw-apple .sk-status{background:var(--ap-fill);border-radius:10px}
html.mw-apple .night-btn{background:var(--ap-fill);color:var(--txt);border-radius:12px}
/* 9. tip cards calmer: no coloured edge, smaller text */
html.mw-apple #gd-card{border:0!important;border-left:0!important;background:var(--ap-tip)!important;border-radius:12px!important;box-shadow:none!important}
html.mw-apple #gd-card b{font-size:15px}html.mw-apple #gd-card p{font-size:14px;margin-bottom:8px}
html.mw-apple #gd-card button{min-height:36px!important;border:0!important;background:var(--ap-fill)!important;color:var(--acc)!important;font-weight:600}
html.mw-apple #gd-card button.ok{background:var(--acc)!important;color:#fff!important}
html.mw-apple details.g2-tt{border:0;border-radius:12px;background:var(--panel)}
html.mw-apple details.g2-tt>summary{font-weight:500}
html.mw-apple #pl-offer{border:0!important;border-radius:12px!important}
/* 10. the large page title */
.ap-lt{display:none}
html.mw-apple .ap-lt{display:block;grid-column:1/-1;margin:6px 4px 8px;font-size:32px;font-weight:700;line-height:1.15;letter-spacing:-.025em;color:var(--txt)}
/* 11. the windows of the sub-pages (MWFX): the same surfaces */
html.mw-apple .fx-win{border:0;background:var(--bg)}
html.mw-apple .fx-win>.fx-bar,html.mw-apple .fx-win>#ms-bar{border-bottom:.5px solid var(--line)}
html.mw-apple .fx-win .fx-x{background:var(--ap-fill);color:var(--mut)}
html.mw-apple #ms-page>.ms-body>details.sub,html.mw-apple #ms-page>.ms-body>details.grp{border:0;border-radius:12px}
/* 12. the choice in Einstellungen › Darstellung & Sprache › Stil */
#st-card h3{margin:0 0 .3rem}
#st-card .fx-pick button{justify-content:center}
</style>"""

ST_JS = r"""<script>
(function () {
  if (window.MWST) return;
  const TX = /*STTX*/{}, D = document.documentElement;
  const L = () => { try { return (typeof LANG !== "undefined" && LANG) || localStorage.getItem("mw-lang") || D.lang || "de"; } catch (e) { return "de"; } };
  const tr = k => ((TX[L()] || {})[k]) || ((TX.en || {})[k]) || k;
  const E = (tag, cls, txt) => { const x = document.createElement(tag); if (cls) x.className = cls; if (txt != null) x.textContent = txt; return x; };
  const get = () => { try { return localStorage.getItem("mw-stil") === "apple" ? "apple" : "classic"; } catch (e) { return "classic"; } };
  let inFrame = false; try { inFrame = window !== window.top; } catch (e) { inFrame = true; }
  const NAMES = {classic: "Classic", apple: "Apple"};
  // the large title: the name of the tab (or of the sub-tab, when it is not the first one); not on Live, not in a frame of the shell
  let lt = null;
  function title() {
    const main = document.querySelector("main"), top = document.querySelector("header nav.nav a.on");
    if (!main || !top || inFrame || D.classList.contains("fx-frame")) return;
    const path = new URL(top.href, location.href).pathname; if (path === "/") return;
    const subs = [...document.querySelectorAll("header nav.subnav > a")], so = subs.find(a => a.classList.contains("on"));
    const t = (so && subs.indexOf(so) > 0 ? so.textContent : ((top.querySelector(".nl") || top).textContent || "")).trim();
    if (!t) return;
    if (!lt) { lt = E("h1", "ap-lt"); lt.setAttribute("aria-hidden", "true"); }
    if (lt.textContent !== t) lt.textContent = t;
    if (lt.parentNode !== main || main.firstElementChild !== lt) main.prepend(lt);
  }
  function apply() { D.classList.toggle("mw-apple", get() === "apple"); title(); }
  let card = null;
  function paintCard() {
    if (!card) return; const st = (el, v) => { if (el.textContent !== v) el.textContent = v; };
    st(card.querySelector("h3"), tr("Style")); st(card.querySelector("p"), tr("st-note"));
    card.querySelectorAll(".fx-pick button").forEach(b => { const sel = b.dataset.v === get() ? "true" : "false";
      if (b.getAttribute("aria-checked") !== sel) { b.setAttribute("aria-checked", sel); b.tabIndex = sel === "true" ? 0 : -1; } st(b, tr(NAMES[b.dataset.v])); });
  }
  function set(v) {
    v = v === "apple" ? "apple" : "classic"; try { localStorage.setItem("mw-stil", v); } catch (e) {}   // (ui_seed_script sends it to the Pi: every device)
    apply(); paintCard();
    document.querySelectorAll("iframe").forEach(f => { try { if (f.contentWindow.MWST) f.contentWindow.MWST.apply(); } catch (e) {} });
  }
  function placeCard() {
    const S = document.getElementById("settings"); const top = document.querySelector("header nav.nav a.on");
    if (!S || !top || new URL(top.href, location.href).pathname !== "/settings") return;
    if (card) { if (!card.isConnected) S.appendChild(card); return; }
    card = E("section", "card"); card.id = "st-card"; const g = E("div", "fx-pick"); g.setAttribute("role", "radiogroup");
    ["classic", "apple"].forEach(k => { const b = E("button"); b.type = "button"; b.dataset.v = k; b.setAttribute("role", "radio"); b.onclick = () => set(k); g.appendChild(b); });
    g.addEventListener("keydown", e => { const d = {ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1}[e.key]; if (!d) return;
      e.preventDefault(); const v = get() === "apple" ? "classic" : "apple"; set(v); g.querySelector('[data-v="' + v + '"]').focus(); });
    card.append(E("h3"), g, E("p", "mut")); S.appendChild(card); paintCard();
  }
  window.MWST = {get, set, apply, label: () => tr(NAMES[get()])};
  addEventListener("storage", e => { if (e.key === "mw-stil") { apply(); paintCard(); } });   // another tab of the same browser
  const go = () => { apply(); placeCard(); paintCard(); };
  go(); document.addEventListener("DOMContentLoaded", go);
  setInterval(go, 1500);                                       // late #settings, another language, a new value from the Pi (ui_sync)
  addEventListener("mwbau", e => { if (e.detail === "seite") { placeCard(); paintCard(); } }, true);   // the settings tab is rebuilt (like #fx-card)
})();
</script>"""


# PAGE_FILTERS (P8b): no wrapper around render_page
def _pf_stil(out, active, page):
    """+ 639zzzzzzzzzzzzzv: the style «Apple» on the main pages with tabs (Classic: only the switch, the look stays)"""
    if not any(page is globals().get(n) for n in ST_PAGES) or '<nav class="nav">' not in out or "</head>" not in out or "</body>" not in out:
        return out
    out = out.replace("</head>", ST_HEAD_JS + "</head>", 1)
    i = out.rfind("</body>")
    js = ST_JS.replace("/*STTX*/{}", json.dumps(st_tx(), ensure_ascii=False).replace("</", "<\\/"), 1)
    return out[:i] + ST_CSS + js + out[i:]


PAGE_FILTERS.append(_pf_stil)


# the manual: one paragraph in «Tipps & Tricks» (HELP_PAGE de / en of 540, HELP_X fr / it / rm of 600) - one JSON literal (data zip)
ST_HELP_JS = r"""{
"de": "<p><b>✨ Stil Klassisch / Apple:</b> In Einstellungen → Darstellung &amp; Sprache → Stil wählst du das Aussehen der Webseite: «Klassisch» (ab Werk, wie bisher) oder «Apple» – ruhiger, wie die Einstellungen eines iPhones: gruppierte Listen mit feinen Linien, die Symbole auf einem grauen Quadrat, iPhone-Schalter, Aus / Wachsam / Voll als Segment-Auswahl und oben ein grosser Seitentitel. Die Menüs bleiben gleich und am selben Ort. Die Wahl gilt für alle Geräte. Das Pi-Fenster, der Simulator und Seiten mit eigenem Stil (Karte, Spiele, Gästeseite) bleiben vorerst klassisch.</p>",
"en": "<p><b>✨ Style Classic / Apple:</b> in Settings → Display &amp; language → Style you choose the look of the web page: «Classic» (default, as before) or «Apple» – calmer, like the settings of an iPhone: grouped lists with fine lines, the symbols on a grey square, iPhone switches, Off / Alert / Full as a segmented choice and a large page title on top. The menus stay the same and in the same places. The choice applies to every device. The Pi window, the simulator and pages with their own style (map, games, guest page) stay classic for now.</p>",
"fr": "<p><b>✨ Style Classique / Apple :</b> dans Réglages → Affichage et langue → Style, tu choisis l’aspect de la page web : «Classique» (par défaut, comme avant) ou «Apple» – plus calme, comme les réglages d’un iPhone : listes groupées avec des lignes fines, les symboles sur un carré gris, interrupteurs iPhone, Arrêt / Vigilant / Complet en choix segmenté et un grand titre en haut. Les menus restent les mêmes et au même endroit. Le choix vaut pour tous les appareils. La fenêtre du Pi, le simulateur et les pages avec leur propre style (carte, jeux, page invités) restent classiques pour l’instant.</p>",
"it": "<p><b>✨ Stile Classico / Apple:</b> in Impostazioni → Aspetto e lingua → Stile scegli l’aspetto della pagina web: «Classico» (predefinito, come prima) o «Apple» – più calmo, come le impostazioni di un iPhone: elenchi raggruppati con linee sottili, i simboli su un quadrato grigio, interruttori iPhone, Spento / Vigile / Completo come scelta segmentata e un grande titolo in alto. I menu restano uguali e allo stesso posto. La scelta vale per tutti i dispositivi. La finestra del Pi, il simulatore e le pagine con uno stile proprio (mappa, giochi, pagina ospiti) restano classiche per ora.</p>",
"rm": "<p><b>✨ Stil Classic / Apple:</b> En Parameters → Preschentaziun e lingua → Stil tschernas ti l’aspect da la pagina web: «Classic» (da fabrica, sco fin ussa) u «Apple» – pli quiet, sco ils parameters d’in iPhone: glistas gruppadas cun lingias finas, ils simbols sin in quadrat grisch, interruptures dad iPhone, Ora / Attent / Cumplet sco tscherna segmentada e sura in grond titel. Ils menus restan ils medems ed al medem lieu. La tscherna vala per tut ils apparats. La fanestra dal Pi, il simulatur e paginas cun agen stil (charta, gieus, pagina per giasts) restan per ussa classicas.</p>"
}"""
try:
    ST_HELP = json.loads(ST_HELP_JS)
except ValueError:
    ST_HELP = {}


def st_help(doc, lang):
    """the paragraph right under the heading of «Tipps & Tricks» (once; a manual without the section stays as it is)"""
    p = ST_HELP.get(lang)
    if not p or not isinstance(doc, str) or p[:40] in doc:
        return doc
    i = doc.find('<section id="tips"')
    j = doc.find("</h2>", i) if i >= 0 else -1
    return doc[:j + 5] + p + doc[j + 5:] if j >= 0 else doc


try:                                                           # (without the data zip the pages are short stand-ins - nothing to do)
    _hp_en_st = HELP_PAGE.find('<div lang="en">')
    if _hp_en_st > 0:
        HELP_PAGE = st_help(HELP_PAGE[:_hp_en_st], "de") + st_help(HELP_PAGE[_hp_en_st:], "en")
    for _L in ("fr", "it", "rm"):
        if HELP_X.get(_L):
            HELP_X[_L] = st_help(HELP_X[_L], _L)
except Exception as _e:
    print(f"639zzzzzzzzzzzzzv help: {_e}")


def st_selftest():
    """Classic = no rule without html.mw-apple; the switch on the settings page; texts in 5 languages; only main pages"""
    p = render_page(WEB_PAGE, "settings")
    assert p.count('id="st-css"') == 1 and p.count("window.MWST = {get") == 1 and "/*STTX*/" not in p, "639zzzzzzzzzzzzzv: style script missing / twice"
    assert p.index("localStorage.getItem('mw-stil')") < p.index("</head>"), "639zzzzzzzzzzzzzv: the class before the page paints"
    assert "st-css" not in render_page("<html><head></head><body><header><!--NAV--></header><main></main></body></html>", "more"), \
        "639zzzzzzzzzzzzzv: a page with its own style stays classic"
    css = re.sub(r"/\*.*?\*/", "", ST_CSS.split("\n", 1)[1].rsplit("</style>", 1)[0], flags=re.S)
    for rule in re.findall(r"([^{}]+)\{[^{}]*\}", css):
        parts, depth, cur = [], 0, ""
        for ch in rule:                                        # split at the commas outside of :is( … ) / :has( … )
            depth += (ch == "(") - (ch == ")")
            if ch == "," and depth == 0:
                parts.append(cur); cur = ""
            else:
                cur += ch
        for s in [x.strip() for x in parts + [cur] if x.strip()]:
            assert s.startswith("html.mw-apple") or s.startswith("#st-card") or s == ".ap-lt", "639zzzzzzzzzzzzzv: a rule for Classic: " + s
    assert "mw-stil" not in WEB_UI_LOCAL, "639zzzzzzzzzzzzzv: the style is for every device (web_ui)"
    assert any(it[0] == "#st-card" for _g, its in MS_PAGES.get("settings", []) for it in its), "639zzzzzzzzzzzzzv: row «Stil»"
    for k, v in ST_TX.items():
        assert len(v) == 5 and all(v), "639zzzzzzzzzzzzzv: text " + k
    for L in ("de", "en", "fr", "it", "rm"):
        assert "✨" in ST_HELP.get(L, ""), "639zzzzzzzzzzzzzv: manual " + L
    return "Classic unchanged, Apple under html.mw-apple, switch under Darstellung & Sprache"


SELFTEST_EXTRA.append(("Style Classic / Apple (639zzzzzzzzzzzzzv)", st_selftest))
