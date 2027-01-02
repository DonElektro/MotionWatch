#@ MoveEye – Teil 639zzzzzzzzzzzzzv: wählbarer Stil «Klassisch / Liste / Kacheln» für die Webseite (Besitzer 21.12.2026; «Kacheln» und der
#@   Name «Liste» statt «Apple» 25.12.2026) – ein Satz CSS-Werte
#@   (Farben, Schrift, Rundungen, Abstände), den der Schalter umstellt; Listen gruppiert mit feinen Trennlinien und grauem Pfeil,
#@   Emojis auf einem ruhigen grauen Quadrat; die Gruppen von Einstellungen in Blöcken wie die Vorschau «A» (ST_BREAKS, 09:20),
#@   aufgeklappt an Ort und Stelle, nächste Ebene (Fenster einer Zeile) im selben Stil; iOS-Schalter, Segment-Auswahl, grosser
#@   Seitentitel, Tipp-Karten zurückhaltender. «Kacheln» (Vorlage F): Menüs als grosse runde Felder in Spalten, Linien-Symbole statt
#@   Emojis (KA_IC_JS), Schalter als Felder, deckende Flächen ohne Unschärfe; Regeln nur unter html.mw-apple.mw-kacheln (KA_CSS),
#@   Werte --k-… in ST_CSS (1k), damit die Unterseiten darauf aufbauen.
#@   Aufbau und Orte der Menüs bleiben gleich. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: web, programm
#@ Einstieg: _pf_stil() (PAGE_FILTERS), ST_CSS / KA_CSS / KA_IC_JS / ST_HEAD_JS / ST_JS, st_tx(); Zeile «Stil» unter Einstellungen › Darstellung
#@   (MS_PAGES «settings», Karte #st-card nach #fx-card); Wert «mw-stil» (classic | apple = «Liste» | kacheln) in web_ui (wie «mw-icons» / «mw-theme»: für alle Geräte)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/stil_apple_test.py, werkzeuge/stil_kacheln_test.py, st_selftest
#@ Entscheide: Stil wählbar Klassisch / Apple, ab Werk Klassisch, nur Web zuerst (Besitzer 21.12.2026, Codewort 01:56); neuer Stil «Kacheln»,
#@   «Apple» heisst sichtbar «Liste», «Klassisch» bleibt vorerst ab Werk (Besitzer 25.12.2026, Codewort 00:24) – siehe unten wörtlich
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
# Entscheide des Besitzers zum Stil «Kacheln» (wörtlich):
#   24.12., 23:12 «…im Apple-Look: … runde Ecken, viel Luft, schlichte Schrift und Symbole… Alle Menüs bekommen denselben Look. Der Simulator
#          soll weiterhin gleich aussehen wie MoveEye. … Der Look muss auch auf langsamen Geräten laufen. … Nicht passieren darf: Keine
#          Funktion oder kein Menüpunkt geht verloren. Nichts wird ohne meine Nachfrage entfernt. Fertig ist es, wenn alle Menüs umgesetzt
#          und durchgeklickt sind und du sagst, was nicht getestet ist.»
#   24.12., 23:54 «Mir gefällt das Milchglas nicht. Ich möchte das weglassen.» -> keine Unschärfe, keine durchsichtigen Flächen.
#   25.12., 00:17 «Mir gefällt die Version F mit den Kacheln am besten ich möchte aber den alten Stil ersetzen durch diesen neuen. D.h. es
#          gibt dann den alten Apple Stil … und diesen neuen Stil, den wir jetzt machen. Ich möchte sie aber ganz klar auch namentlich
#          voneinander trennen können. … Apple muss nicht dabei sein.»
#   25.12., 00:20 Namen: neuer Stil «Kacheln», bisheriger Stil «Apple» heisst sichtbar neu «Liste» (interner Wert «apple» bleibt).
#   25.12., 00:22 «Klassisch» fällt «Erst am Schluss» weg (eigenes Paket, nicht hier). Texte in den Kacheln «Kürzer»: höchstens zwei Zeilen,
#          ganzer Text beim Öffnen.
# Umsetzung «Kacheln» (Paket 1: Hauptseiten mit Reitern; Unterseiten = Paket 2, Pi-Fenster = Paket 3):
#   * «mw-stil» = kacheln setzt html.mw-apple UND html.mw-kacheln: «Kacheln» baut auf den Regeln von «Liste» auf und stellt um, was anders
#     ist (KA_CSS, jede Regel unter html.mw-apple.mw-kacheln). Die Farb- und Mass-Werte --k-… stehen in ST_CSS (Abschnitt 1k), das auch die
#     Unterseiten bekommen (639zzzzzzzzzzzzzva, …m); ihre Regeln und Symbole: Teil 639zzzzzzzzzzzzzvb (Paket 2).
#   * Linien-Symbole: die Symbol-Plätze behalten ihren Text (das Emoji) - ST_JS symbols() setzt nur data-ks und --sym, das CSS zeichnet das
#     Symbol als Maske. Nichts wird aus der Seite genommen; ein Emoji ohne Linien-Symbol bleibt als Emoji stehen (Test: keines auf den
#     Hauptseiten). Emojis in Fliesstext, Überschriften und Knöpfen bleiben (offen, gemeldet).
#   * Felder: ST_JS fields() lässt das letzte Feld einer Reihe die Zeile füllen (keine Lücke bei ungerader Zahl) und legt den ganzen Text
#     der Unterzeile als Tipp (title) an; der Text selbst bleibt in der Seite (Vorleser lesen ihn ganz).
#   * Kurze Unterzeilen (25.12., 09:47: nichts mehr mit «…»): ST_TX «k:<id>» in fünf Sprachen, ST_JS kurz() setzt nur data-kurz, das CSS zeigt es.
# Umsetzung:
#   * Klassisch = genau wie bisher: jede Regel hier steht unter «html.mw-apple»; ohne die Klasse ändert sich am Aussehen nichts.
#   * Der Wert «mw-stil» (classic | apple) liegt wie «mw-icons» (Symbole) und «mw-theme» (Hell / Dunkel) in web_ui und gilt damit für
#     alle Geräte (ui_seed_script kopiert ihn vor jeder Seite in den Browser, setItem schickt ihn zurück). Ein kleines Skript im <head>
#     setzt die Klasse, bevor die Seite gezeichnet wird (kein Aufblitzen des alten Stils).
#   * Nur die Hauptseiten mit Reitern (Live, Schutz, Zonen, Verlauf, Einstellungen, Kameras, Sim, Mehr, Werkzeuge): die Vorlage wird
#     erkannt (ST_PAGES). Unterseiten aus «Mehr» mit eigenem Stil (Karte, Spiele, Radio …) und die Gästeseite bleiben klassisch.
#   * Grosser Seitentitel: der Name des Reiters (bzw. des Unter-Reiters) oben in der Seite, nicht auf Live (dort zuerst das Bild) und
#     nicht in einem Rahmen der Hülle (dort steht der Titel in der Titelzeile).
#   * Simulator: ab Sim 3.118.0 eigener Schalter System › Grafik › Stil (pro PC, nicht von MoveEye übernommen). Pi-Fenster (Tk): ab 5.18.0 sinngemäss nachgezogen (Auftrag Besitzer 21.12.2026,
#     Teil 639zzzzzzzzzzzzzy – Farben, Schrift, Blöcke, Schalter; Wahl auch im ☰ des Fensters).
# ----------------------------------------------------------------------------

# the main pages with tabs that follow the style (template names; looked up at call time - later parts may rebuild a template)
ST_PAGES = ("WEB_PAGE", "MORE_PAGE", "REC_PAGE", "TL_PAGE", "DIARY_PAGE", "MSG_PAGE", "LOG_PAGE", "CAMS_PAGE", "ZONES_PAGE", "SIM_PAGE",
            "TOOLS_PAGE")

# grouped lists (owner 21.12.2026, Codewort 01:56, «Ja, gruppiert» 08:45; 09:06 «gleiche Position, gleicher Aufbau»; 09:20 «Stil A»,
# 09:21 «Ja» to the open view; 09:22 «Denk an die aufgeklappten Menüs!»): the groups of Einstellungen in today's order, in blocks like
# the preview «A», no headings: [Kamera & Kopf, Aufnahme, Erkennung, Licht & Ton] [Bedienung & Anzeigen, Zusatzgeräte] [Akku & Strom, Netz & Zugang]
# [Fragen & Assistenten, Darstellung] [System & Updates + «Selbstdiagnose» below it, at its place]. A new block starts before
# each group named here (names of MS_PAGES); a tab not named here is one block. An open group stays in its block (rows indented, symbol
# 26 px); the next level (the window of a row: switches, sliders, folds «Name ▸») in the same look.
ST_BREAKS = {"settings": ["Controls & displays", "Device & battery", "Questions & assistants", "System & updates"]}   # 21.12.2026: «Anzeigen & Tasten» heisst «Bedienung & Anzeigen»

# «k:<id of the row>»: the short lower line of a field in «Kacheln» (owner 25.12.2026: at most two lines, «dafür kürzere Texte»); only for rows
# whose own text is longer than that on a phone (360 px). «Klassisch» and «Liste» keep the long text, which also stays in the page.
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
"List": [
"List",
"Liste",
"Liste",
"Elenco",
"Glista"
],
"Tiles": [
"Tiles",
"Kacheln",
"Tuiles",
"Riquadri",
"Quadrels"
],
"st-note": [
"«Classic» is the familiar look. «List» is calmer: grouped lists with fine lines, the symbols on a grey square. «Tiles» shows the menus as large round fields with line symbols, two side by side, on plain surfaces. The menus stay the same and in the same places. Applies to every device.",
"«Klassisch» ist das gewohnte Aussehen. «Liste» ist ruhiger: gruppierte Listen mit feinen Linien, die Symbole auf einem grauen Quadrat. «Kacheln» zeigt die Menüs als grosse runde Felder mit Linien-Symbolen, zwei nebeneinander, auf ruhigen Flächen. Die Menüs bleiben gleich und am selben Ort. Gilt für alle Geräte.",
"«Classique» est l’aspect habituel. «Liste» est plus calme : listes groupées avec des lignes fines, les symboles sur un carré gris. «Tuiles» montre les menus en grands champs arrondis avec des symboles au trait, deux côte à côte, sur des surfaces unies. Les menus restent les mêmes et au même endroit. Vaut pour tous les appareils.",
"«Classico» è l’aspetto abituale. «Elenco» è più calmo: elenchi raggruppati con linee sottili, i simboli su un quadrato grigio. «Riquadri» mostra i menu come grandi campi arrotondati con simboli al tratto, due affiancati, su superfici uniformi. I menu restano uguali e allo stesso posto. Vale per tutti i dispositivi.",
"«Classic» è l’aspect usità. «Glista» è pli quiet: glistas gruppadas cun lingias finas, ils simbols sin in quadrat grisch. «Quadrels» mussa ils menus sco gronds champs radunds cun simbols da lingias, dus in sper l’auter, sin surfatschas quietas. Ils menus restan ils medems ed al medem lieu. Vala per tut ils apparats."
],
"d:stil": [
"Classic, List or Tiles",
"Klassisch, Liste oder Kacheln",
"Classique, Liste ou Tuiles",
"Classico, Elenco o Riquadri",
"Classic, Glista u Quadrels"
],
"k:m-tausch": [
"Share photos and files",
"Fotos und Dateien teilen",
"Partager photos et fichiers",
"Condividere foto e file",
"Parter fotos e datotecas"
],
"k:m-karte": [
"Offline map, tours, search",
"Offline-Karte, Touren, Suche",
"Carte hors ligne, randonnées",
"Mappa offline, escursioni",
"Charta offline, turas"
],
"k:m-wetter": [
"Rain radar, wind, forecast",
"Regenradar, Wind, Vorhersage",
"Radar de pluie, vent, prévisions",
"Radar pioggia, vento, previsioni",
"Radar da plievgia, prognosa"
],
"k:m-claude": [
"Longer answers, only admin",
"Längere Antworten, nur Admin",
"Réponses longues, admin seul",
"Risposte lunghe, solo admin",
"Respostas lungas, mo admin"
],
"k:m-build": [
"Parts, printing, wiring",
"Teile, Drucken, Verkabeln",
"Pièces, impression, câblage",
"Pezzi, stampa, cablaggio",
"Parts, stampar, cablar"
],
"k:m-morse": [
"Morse with light and sound",
"Morsen mit Licht und Ton",
"Morse par lumière et son",
"Morse con luce e suono",
"Morse cun glisch e tun"
],
"k:m-tourvideo": [
"Best moments of the hike",
"Highlights der Wanderung",
"Les meilleurs moments",
"I momenti migliori",
"Highlights da la viandada"
],
"k:m-folge": [
"The rover carries your bags",
"Der Rover trägt dein Gepäck",
"Le rover porte tes bagages",
"Il rover porta i tuoi bagagli",
"Il rover porta tia bagascha"
],
"k:m-blinki": [
"Questions and problems",
"Fragen und Fehlersuche",
"Questions et dépannage",
"Domande e guasti",
"Dumondas e sbagls"
],
"k:m-qr": [
"Links to scan and print",
"Links zum Scannen, Drucken",
"Liens à scanner, imprimer",
"Link da scansionare, stampare",
"Links per scannar, stampar"
],
"k:m-qrk": [
"Make and print QR cards",
"QR-Karten machen, drucken",
"Créer, imprimer cartes QR",
"Creare, stampare carte QR",
"Crear, stampar cartas QR"
],
"k:m-fb": [
"Errors, wishes, praise",
"Fehler, Wünsche, Lob",
"Erreurs, souhaits, avis",
"Errori, desideri, lodi",
"Sbagls, giavischs, laud"
],
"k:#c-conn": [
"Address, search, firewall",
"Adresse, Suche, Firewall",
"Adresse, pare-feu",
"Indirizzo, firewall",
"Adressa, firewall"
]
}"""   # key: [en, de, fr, it, rm]
try:
    ST_TX = {k: tuple(v) for k, v in json.loads(ST_TX_JS).items()}
except ValueError:
    ST_TX = {}
hx_register({k: v[1:] for k, v in ST_TX.items() if len(v) == 5})   # the same texts for tr() on the server side (check of 395: fr / it / rm)


def st_tx():
    return {L: {k: v[i] for k, v in ST_TX.items()} for i, L in enumerate(("en", "de", "fr", "it", "rm"))}


# the row under Einstellungen › Darstellung, right after «Unterseiten» (639zzzg MS_PAGES; list, not a wrapper)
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
ST_HEAD_JS = ("<script>(function(){try{var s=localStorage.getItem('mw-stil'),c=document.documentElement.classList;"
              "if(s==='apple'||s==='kacheln')c.add('mw-apple');if(s==='kacheln')c.add('mw-kacheln');}"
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
/* 1k. style «Kacheln» (owner 25.12.2026): its own values --k-… (plain surfaces, nothing translucent) and the shared values set from them -
   the sub-pages get them with ST_CSS and can build on them */
html.mw-apple.mw-kacheln body{--k-rund:22px;--k-rand:14px;--k-luecke:10px;--k-titel:32px;--k-name:17px;--k-unter:13px;--k-sym:26px}
html.mw-apple.mw-kacheln:not(.sxnight) body{--k-grund:#0b0b0c;--k-karte:#232326;--k-karte-aus:#232326;--k-kopf:#0b0b0c;--k-text:#fff;--k-text2:#b1b1b7;--k-feld:#38383c;--k-pfeil:#8e8e95;--k-aus:#66666d;
  --k-akzent:#1f6feb;--k-akzent-t:#74b3ff;--k-regler:#3b8cff;--k-sym-farbe:#ffb469;--k-an:#f4f4f6;--k-an-t:#111113;--red:#ff9a94;--grn:#6ee08f;--yel:#ffd60a;--org:#ffb057;--pur:#d6a3ff;color-scheme:dark}
html.mw-apple.mw-kacheln:not(.sxnight) body.light{--k-grund:#e9e9ed;--k-karte:#fff;--k-karte-aus:#d9d9de;--k-kopf:#e9e9ed;--k-text:#111113;--k-text2:#56565d;--k-feld:#dadade;--k-pfeil:#66666c;--k-aus:#85858d;
  --k-akzent:#1f6feb;--k-akzent-t:#1250b5;--k-regler:#1f6feb;--k-sym-farbe:#b34a00;--k-an:#fff;--k-an-t:#111113;--red:#a3121c;--grn:#0d5c26;--yel:#6b4a00;--org:#8a3800;--pur:#6b2fb3;color-scheme:light}
html.mw-apple.mw-kacheln:not(.sxnight) body,html.mw-apple.mw-kacheln:not(.sxnight) body.light{--bg:var(--k-grund);--panel:var(--k-karte);--panel2:var(--k-karte);--card:var(--k-karte);--txt:var(--k-text);
  --mut:var(--k-text2);--line:transparent;--acc:var(--k-akzent-t);--acc2:var(--k-akzent-t);--blu:var(--k-akzent-t);--hdr:var(--k-kopf);--ap-hdrs:var(--k-kopf);--ap-fill:var(--k-feld);--ap-sel:var(--k-karte);
  --ap-ic:var(--k-feld);--ap-chev:var(--k-pfeil);--ap-sw:var(--k-aus);--ap-tip:var(--k-karte);--field:var(--k-feld);--btn2:var(--k-feld);--r:var(--k-rund);background:var(--k-grund);color:var(--k-text)}
/* (dark: a filled blue field carries white text - the darker blue; the light blue is for blue text on the dark surfaces) */
html.mw-apple.mw-kacheln:not(.sxnight) body:not(.light) :is(button:not(.sec),.btn:not(.sec),.chip,.subnav a){--acc:var(--k-akzent);--acc2:var(--k-akzent)}
html.mw-apple.mw-kacheln body{font-family:system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif}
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
html.mw-apple .ms-list section.mg.lkc{position:relative;border:0;border-radius:0;margin-top:0}
/* 5a. the groups of Einstellungen / Schutz as one grouped iOS list (owner 21.12.2026 08:45 «Ja, gruppiert»): the rows of a block touch,
   a hairline between them from the text on, the first / last row of a block rounded; a new block where the page starts one (ST_BREAKS) */
html.mw-apple .ms-list section.mg.lkc.ap-bs{border-top-left-radius:12px;border-top-right-radius:12px;margin-top:22px}
html.mw-apple .ms-list section.mg.lkc.ap-bs.ap-b0{margin-top:4px}
html.mw-apple .ms-list section.mg.lkc.ap-be{border-bottom-left-radius:12px;border-bottom-right-radius:12px}
html.mw-apple .ms-list section.mg.lkc:not(.ap-bs)::before{content:"";position:absolute;top:0;right:0;left:54px;border-top:.5px solid var(--line);pointer-events:none;z-index:1}
html.mw-apple body[data-tab=settings] #hcard.lkc{margin-top:22px;border:0;border-radius:12px}
html.mw-apple body[data-tab=settings] #hcard.lkc.ap-join{position:relative;margin-top:0;border-top-left-radius:0;border-top-right-radius:0}
html.mw-apple body[data-tab=settings] #hcard.lkc.ap-join::before{content:"";position:absolute;top:0;right:0;left:54px;border-top:.5px solid var(--line);pointer-events:none;z-index:1}
/* 5b. an open group: in place in its block (as today), ⌄ blue, the rows a little indented (symbol 26 px), on the right the state grey,
   ☆ and ›; hairlines from the text on, also between the last row and the next group */
html.mw-apple .ms-list .lkc details.lkm[open]>summary{border-bottom:0!important;background:linear-gradient(var(--line),var(--line)) no-repeat 54px 100%/calc(100% - 54px) .5px!important}
html.mw-apple .ms-list .lkc details.lkm[open]>.mgl{background:rgba(44,44,46,.2)!important}
html.mw-apple .ms-list .lkc details.lkm[open]>summary::after{color:var(--acc)!important}
html.mw-apple .ms-list .lkc details.lkm[open]>.mgl>.mi{padding:9px 12px 9px 24px!important;gap:12px;min-height:0}   /* (over 639wm «A + C») */
html.mw-apple .ms-list .lkc .mgl>.mi>i{width:26px!important;height:26px!important;min-width:26px;font-size:15px!important}
html.mw-apple .ms-list .lkc .mgl>.mi:not([hidden])~.mi:not([hidden])::before{left:62px}
html.mw-apple .ms-list .lkc .mgl>.mi b{font-weight:400}
html.mw-apple .ms-list .lkc .mgl>.mi .fv-star{color:var(--ap-chev)}
/* 5c. the next level: the window of a row (#ms-page) - one block, a hairline between the settings, folds «Name ▸» as rows */
html.mw-apple #ms-page>.ms-body>details.sub>summary .mst{color:var(--mut)}
html.mw-apple #ms-page :is(.blk,details.ffold)>:is(label.row,div.sl,details.sub,div.row)+:is(label.row,div.sl,details.sub,div.row){border-top:.5px solid var(--line);margin-top:0;padding-top:10px}
html.mw-apple #ms-page :is(.blk,details.ffold)>:is(label.row,div.sl,details.sub,div.row){padding-bottom:10px;margin-bottom:0}
html.mw-apple #ms-page :is(.blk,details.ffold)>label.row.tg{min-height:31px;align-items:center}
html.mw-apple #ms-page details.sub.ffold{border-top:.5px solid var(--line)}
html.mw-apple #ms-page details.sub.ffold>summary{color:var(--txt);font-size:16px;font-weight:400;display:flex;align-items:center;min-height:31px}
html.mw-apple #ms-page details.sub.ffold>summary::after{content:"›"!important;margin-left:auto;color:var(--ap-chev)!important;font-size:22px;font-weight:600;line-height:1;
  transform:none!important;transition:transform .2s}
html.mw-apple #ms-page details.sub.ffold[open]>summary::after{transform:rotate(90deg)!important;color:var(--acc)!important}
html.mw-apple #ms-page .auxbox{border:0!important;border-radius:10px;background:var(--ap-fill)}
html.mw-apple #ms-page .row .val,html.mw-apple #ms-page .sl .val{color:var(--mut)}
html.mw-apple body[data-tab=settings] #hcard.lkc>summary{padding:9px 12px;gap:12px}
html.mw-apple body[data-tab=settings] #hcard.lkc .lkt>span:first-child{font-size:16px;font-weight:400;line-height:1.25;letter-spacing:-.015em}
html.mw-apple body[data-tab=settings] #hcard.lkc .lkt{min-height:36px}
html.mw-apple body[data-tab=settings] #hcard.lkc>summary::after{margin-left:0}
html.mw-apple body[data-tab=settings] #hcard.lkc>summary::after{content:"›"!important;color:var(--ap-chev)!important;font-size:22px;font-weight:600;line-height:1;margin-right:4px}
html.mw-apple body[data-tab=settings] #hcard.lkc[open]>summary::after{transform:rotate(90deg)}
html.mw-apple .ms-list .lkc details.lkm>summary{padding:9px 12px;gap:12px;min-height:0}
html.mw-apple .ms-list .lkc .lkt>.mgh{font-size:16px;font-weight:400;line-height:1.25;letter-spacing:-.015em}
html.mw-apple .ms-list .lkc .lks{font-size:13px;color:var(--mut);line-height:1.25}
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
html.mw-apple #ms-page>.ms-body>details.sub,html.mw-apple #ms-page>.ms-body>details.grp,html.mw-apple #ms-page .ms-teile>details.sub{border:0;border-radius:12px}
/* 12. the choice in Einstellungen › Darstellung › Stil */
#st-card h3{margin:0 0 .3rem}
#st-card .fx-pick button{justify-content:center}
#st-card .fx-pick{grid-template-columns:repeat(3,minmax(0,1fr))}
#st-card .fx-pick button{padding-left:4px;padding-right:4px;min-width:0}
</style>"""

# ---- style «Kacheln» (owner 25.12.2026, Codewort 00:24): the line symbols - key: the emoji of a row without U+FE0F (or «k:name» for a
# row with a symbol of its own, KOV in ST_JS); inner SVG on the 24 grid, drawn with stroke 1.7, round ends (one JSON literal: data zip)
KA_IC_JS = r"""{
"k:blinki": "<path d=\"M4 5h16v11h-8l-4 4v-4H4zM9 10.5h.01M12 10.5h.01M15 10.5h.01\"/>",
"k:chat": "<path d=\"M5 5h14a1.5 1.5 0 0 1 1.5 1.5v9A1.5 1.5 0 0 1 19 17h-7l-4.5 3.5V17H5a1.5 1.5 0 0 1-1.5-1.5v-9A1.5 1.5 0 0 1 5 5zM8 9.5h8M8 12.8h5\"/>",
"k:folge": "<path d=\"M12 7.5a2.2 2.2 0 1 0 0-4.4 2.2 2.2 0 0 0 0 4.4zM12 7.5v6l3.5 6.5M12 13.5L8.5 20M7.5 11.5L12 9.5l4 2.5\"/>",
"k:karten": "<path d=\"M8 4h12v12H8zM16 16v4H4V8h4\"/>",
"k:post": "<path d=\"M4 6h16v12H4zM4 7l8 6 8-6\"/>",
"k:teilen": "<path d=\"M7 10.5a2.5 2.5 0 1 0 0 5 2.5 2.5 0 0 0 0-5zM17 4a2.5 2.5 0 1 0 0 5 2.5 2.5 0 0 0 0-5zM17 15a2.5 2.5 0 1 0 0 5 2.5 2.5 0 0 0 0-5zM9.3 11.9l5.4-4M9.3 14.2l5.4 2.5\"/>",
"ℹ": "<path d=\"M12 3.5a8.5 8.5 0 1 0 0 17 8.5 8.5 0 0 0 0-17zM12 11v5M12 8h.01\"/>",
"⎇": "<circle cx=\"6\" cy=\"5\" r=\"2\"/><circle cx=\"6\" cy=\"19\" r=\"2\"/><circle cx=\"18\" cy=\"8\" r=\"2\"/><path d=\"M6 7v10M18 10c0 4-6 3-11 5\"/>",
"⏪": "<path d=\"M11 6.5l-8 5.5 8 5.5zM21 6.5l-8 5.5 8 5.500z\"/>",
"⏰": "<circle cx=\"12\" cy=\"13\" r=\"7\"/><path d=\"M12 10v3l2 2M5 3L2.5 5.500M19 3l2.5 2.500M7 19l-1.5 2M17 19l1.5 2\"/>",
"⏱": "<path d=\"M12 5a8 8 0 1 0 0 16 8 8 0 0 0 0-16zM12 9v4l2.5 2M9.5 2.5h5\"/>",
"⏺": "<circle cx=\"12\" cy=\"12\" r=\"9\"/><circle cx=\"12\" cy=\"12\" r=\"4\" fill=\"#000\"/>",
"▦": "<path d=\"M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h2.5v2.5M20 14v2.5M14 20h2.5M20 20h-.01\"/>",
"☀": "<circle cx=\"12\" cy=\"12\" r=\"4\"/><path d=\"M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.5 1.5M17.5 17.5L19 19M5 19l1.5-1.5M17.5 6.5L19 5\"/>",
"☁": "<path d=\"M6 18a4 4 0 0 1 1-8 6 6 0 0 1 11 2 3 3 0 0 1 0 6z\"/>",
"⚙": "<circle cx=\"12\" cy=\"12\" r=\"3\"/><circle cx=\"12\" cy=\"12\" r=\"7\"/><path d=\"M12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M5 19l2-2M17 7l2-2\"/>",
"⚡": "<path d=\"M13 3L4 14h7l-1 7 9-11h-7z\"/>",
"⛅": "<path d=\"M7 19h10a3.8 3.8 0 0 0 .4-7.6A5.6 5.6 0 0 0 6.7 12 3.6 3.6 0 0 0 7 19zM9 5V3M4.8 7L3.4 5.6\"/>",
"⛈": "<path d=\"M6 14a4 4 0 0 1 1-8 6 6 0 0 1 11 2 3 3 0 0 1 0 6\"/><path d=\"M13 12l-3 5h4l-2 4\"/>",
"✨": "<path d=\"M10 3l1.8 5.200L17 10l-5.2 1.800L10 17l-1.8-5.200L3 10l5.2-1.800zM18 14l.9 2.1 2.1.9-2.1.9-.9 2.1-.9-2.1-2.1-.9 2.1-.9z\"/>",
"❓": "<circle cx=\"12\" cy=\"12\" r=\"9\"/><path d=\"M9.5 9.500a2.5 2.5 0 1 1 3.5 2.300c-.7.4-1 .900-1 1.700M12 17h.01\"/>",
"➕": "<circle cx=\"12\" cy=\"12\" r=\"9\"/><path d=\"M12 8v8M8 12h8\"/>",
"⬆": "<path d=\"M12 20V5M6 11l6-6 6 6\"/>",
"⭐": "<path d=\"M12 3.500l2.6 5.4 5.9.800-4.3 4.1 1 5.9-5.2-2.8-5.2 2.8 1-5.9-4.3-4.1 5.9-.800z\"/>",
"🌐": "<circle cx=\"12\" cy=\"12\" r=\"9\"/><path d=\"M3 12h18M12 3c3 3.5 3 14.5 0 18M12 3c-3 3.5-3 14.5 0 18\"/>",
"🌘": "<circle cx=\"12\" cy=\"12\" r=\"9\"/><path d=\"M12 3a9 9 0 0 1 0 18z\" fill=\"#000\"/>",
"🌙": "<path d=\"M20 14A8 8 0 1 1 10 4a6 6 0 0 0 10 10z\"/>",
"🌡": "<path d=\"M10 14V5a2 2 0 0 1 4 0v9a4 4 0 1 1-4 0z\"/>",
"🌦": "<path d=\"M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8zM12 2.8v2M12 19.2v2M2.8 12h2M19.2 12h2M5.5 5.5l1.4 1.4M17.1 17.1l1.4 1.4M18.5 5.5l-1.4 1.4M6.9 17.1l-1.4 1.4\"/>",
"🌧": "<path d=\"M6 14a4 4 0 0 1 1-8 6 6 0 0 1 11 2 3 3 0 0 1 0 6z\"/><path d=\"M8 18v2M12 18v3M16 18v2\"/>",
"🌬": "<path d=\"M3 8h11a3 3 0 1 0-3-3M3 12h16a3 3 0 1 1-3 3M3 16h8\"/>",
"🍃": "<path d=\"M5 19c0-8 5-13 14-14 0 9-5 14-13 14z\"/><path d=\"M5 19l8-8\"/>",
"🎒": "<path d=\"M8 7V5.5a4 4 0 0 1 8 0V7M6 20V11a4 4 0 0 1 4-4h4a4 4 0 0 1 4 4v9zM9 20v-5h6v5M10 11h4\"/>",
"🎚": "<path d=\"M6 4v16M12 4v16M18 4v16M4 8h4M10 15h4M16 10h4\"/>",
"🎛": "<path d=\"M4 7h9M17 7h3M4 17h3M11 17h9\"/><circle cx=\"15\" cy=\"7\" r=\"2\"/><circle cx=\"9\" cy=\"17\" r=\"2\"/>",
"🎞": "<rect x=\"3\" y=\"4\" width=\"18\" height=\"16\" rx=\"2\"/><path d=\"M7 4v16M17 4v16M3 9h4M3 15h4M17 9h4M17 15h4\"/>",
"🎤": "<rect x=\"9\" y=\"2\" width=\"6\" height=\"12\" rx=\"3\"/><path d=\"M5 11a7 7 0 0 0 14 0M12 18v4\"/>",
"🎥": "<rect x=\"3\" y=\"6\" width=\"13\" height=\"12\" rx=\"2\"/><path d=\"M16 10l5-3v10l-5-3\"/>",
"🎨": "<path d=\"M12 3a9 9 0 1 0 0 18c1.4 0 2-.9 2-1.9 0-1.2-1-1.6-1-2.6 0-.9.8-1.5 1.8-1.5H17a4 4 0 0 0 4-4c0-4.4-4-8-9-8z\"/><circle cx=\"7.5\" cy=\"11.5\" r=\"1\"/><circle cx=\"10\" cy=\"7.5\" r=\"1\"/><circle cx=\"15\" cy=\"7.5\" r=\"1\"/>",
"🎬": "<path d=\"M3.5 7h11v10h-11zM14.5 10.5l6-3v9l-6-3\"/>",
"🎮": "<path d=\"M7 7h10a5 5 0 0 1 5 5v2a3 3 0 0 1-5.5 1.700L15 14H9l-1.5 1.700A3 3 0 0 1 2 14v-2a5 5 0 0 1 5-5z\"/><path d=\"M7 9.500v3M5.5 11h3M16 9.500h.01M18 11.500h.01\"/>",
"🎯": "<circle cx=\"12\" cy=\"12\" r=\"9\"/><circle cx=\"12\" cy=\"12\" r=\"5\"/><circle cx=\"12\" cy=\"12\" r=\"1\"/>",
"🎲": "<path d=\"M5 5h14v14H5zM9 9h.01M15 15h.01M12 12h.01M15 9h.01M9 15h.01\"/>",
"🏕": "<path d=\"M3 20L12 5l9 15zM9 20l3-5 3 5\"/>",
"🏠": "<path d=\"M3 11l9-7 9 7v10H3z\"/><path d=\"M10 21v-6h4v6\"/>",
"🐬": "<path d=\"M3 15c2-6 7-9.5 13-9l3-2-.5 3.500c2.5 2 3 5 2 7.5-2-2.5-4.5-3.5-7.5-3.5-3.5 0-6 1.5-8.5 5zM10 9c1.5 1.5 1.5 3 1 4M15 8.500h.01\"/>",
"👁": "<path d=\"M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z\"/><circle cx=\"12\" cy=\"12\" r=\"3\"/>",
"👋": "<path d=\"M12 11a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7zM5 20c0-4 3-6 7-6s7 2 7 6\"/>",
"👏": "<path d=\"M7 11l4-4a2 2 0 0 1 3 3l-1 1M10 14l5-5a2 2 0 0 1 3 3l-6 6a5 5 0 0 1-7-7l2-2M17 3l1-1M20 6l1-1\"/>",
"👥": "<circle cx=\"9\" cy=\"8\" r=\"3.5\"/><path d=\"M2 20a7 7 0 0 1 14 0M16 4.5a3.5 3.5 0 0 1 0 7M18 13a6 6 0 0 1 4 7\"/>",
"💡": "<path d=\"M9 17h6M10 20h4M9 17c0-2.5-3-3.5-3-7.5a6 6 0 0 1 12 0c0 4-3 5-3 7.5\"/>",
"💬": "<path d=\"M4 5h16v11H9l-5 4z\"/>",
"📂": "<path d=\"M3 6h6l2 2h10v11H3z\"/>",
"📄": "<path d=\"M6 3.5h8l4 4V20.500H6zM14 3.5v4h4M9 12h6M9 15.5h6\"/>",
"📍": "<path d=\"M12 22s7-7 7-12a7 7 0 0 0-14 0c0 5 7 12 7 12z\"/><circle cx=\"12\" cy=\"10\" r=\"2.5\"/>",
"📖": "<path d=\"M12 6.5C10 5 7 4.5 4 5v13c3-.5 6 0 8 1.5 2-1.5 5-2 8-1.5V5c-3-.5-6 0-8 1.5zM12 6.500v13\"/>",
"📜": "<path d=\"M6 3h12v18H6z\"/><path d=\"M9 8h6M9 12h6M9 16h4\"/>",
"📡": "<path d=\"M12 13v8M9 21h6M12 13a1.6 1.6 0 1 0 0-3.2 1.6 1.6 0 0 0 0 3.2M8 15.5a5.6 5.6 0 0 1 0-8M16 7.5a5.6 5.6 0 0 1 0 8M5.2 18a9.3 9.3 0 0 1 0-13M18.8 5a9.3 9.3 0 0 1 0 13\"/>",
"📢": "<path d=\"M3 10v4h4l9 5V5L7 10z\"/><path d=\"M19 9a4 4 0 0 1 0 6\"/>",
"📦": "<path d=\"M3 8l9-5 9 5v8l-9 5-9-5zM3 8l9 5 9-5M12 13v8\"/>",
"📱": "<rect x=\"7\" y=\"2\" width=\"10\" height=\"20\" rx=\"2\"/><path d=\"M11 18h2\"/>",
"📲": "<rect x=\"9\" y=\"2\" width=\"10\" height=\"20\" rx=\"2\"/><path d=\"M13 18h2M2 9h5M5 7l2 2-2 2\"/>",
"📶": "<path d=\"M2 9.5a15 15 0 0 1 20 0M5 13a10 10 0 0 1 14 0M8.5 16.5a5 5 0 0 1 7 0\"/><circle cx=\"12\" cy=\"20\" r=\"1\"/>",
"📷": "<path d=\"M3 8h4l2-3h6l2 3h4v11H3z\"/><circle cx=\"12\" cy=\"13\" r=\"4\"/>",
"📺": "<path d=\"M3.5 6h17v11h-17zM8.5 20.5h7\"/>",
"📻": "<path d=\"M4 9h16v11H4zM7 9l10-5M8.5 17a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5zM14.5 13H17M14.5 16H17\"/>",
"🔄": "<path d=\"M20 12a8 8 0 1 1-2.3-5.7L20 8M20 3v5h-5\"/>",
"🔊": "<path d=\"M4 9v6h4l5 4V5L8 9z\"/><path d=\"M16 9a4 4 0 0 1 0 6M19 6a8 8 0 0 1 0 12\"/>",
"🔋": "<rect x=\"2\" y=\"7\" width=\"17\" height=\"10\" rx=\"2\"/><path d=\"M22 10v4M6 10v4M10 10v4\"/>",
"🔌": "<path d=\"M9 2v5M15 2v5M6 7h12v4a6 6 0 0 1-12 0zM12 17v5\"/>",
"🔐": "<rect x=\"5\" y=\"11\" width=\"14\" height=\"10\" rx=\"2\"/><path d=\"M8 11V7a4 4 0 0 1 8 0v4M12 15v2.5\"/>",
"🔒": "<rect x=\"5\" y=\"11\" width=\"14\" height=\"10\" rx=\"2\"/><path d=\"M8 11V7a4 4 0 0 1 8 0v4\"/>",
"🔔": "<path d=\"M6 16v-5a6 6 0 0 1 12 0v5l2 2H4z\"/><path d=\"M10 20a2 2 0 0 0 4 0\"/>",
"🔘": "<rect x=\"2\" y=\"7\" width=\"20\" height=\"10\" rx=\"5\"/><circle cx=\"16\" cy=\"12\" r=\"3\"/>",
"🔦": "<path d=\"M7 3h10l-2 6v10a2 2 0 0 1-2 2h-2a2 2 0 0 1-2-2V9zM9 9h6M12 13v3\"/>",
"🔍": "<circle cx=\"11\" cy=\"11\" r=\"6.5\"/><path d=\"M16 16l4.5 4.5\"/>",
"🎓": "<path d=\"M2.5 9.5L12 5l9.5 4.5L12 14zM6.5 11.5V16c1.5 1.5 3.5 2 5.5 2s4-.5 5.5-2v-4.5M21.5 9.5v5\"/>",
"🔧": "<path d=\"M14.7 6.3a4 4 0 0 0-5.4 5.2L3 17.8V21h3.2l6.3-6.3a4 4 0 0 0 5.2-5.4l-2.6 2.6-2.5-.6-.6-2.5z\"/>",
"🔴": "<path d=\"M8 13V9a4 4 0 0 1 8 0v4M6 13h12M9.5 13v8M14.5 13v5.5\"/>",
"🕹": "<circle cx=\"12\" cy=\"6\" r=\"3\"/><path d=\"M12 9v7M5 16h14v4H5z\"/>",
"🖥": "<rect x=\"2\" y=\"4\" width=\"20\" height=\"13\" rx=\"2\"/><path d=\"M8 21h8M12 17v4\"/>",
"🖨": "<path d=\"M7 9V3h10v6\"/><rect x=\"3\" y=\"9\" width=\"18\" height=\"8\" rx=\"2\"/><path d=\"M7 14h10v7H7z\"/>",
"🖼": "<rect x=\"3\" y=\"5\" width=\"18\" height=\"14\" rx=\"2\"/><path d=\"M3 16l5-5 4 4 3-3 6 5\"/><circle cx=\"15.5\" cy=\"9\" r=\"1.2\"/>",
"🗓": "<rect x=\"3\" y=\"5\" width=\"18\" height=\"16\" rx=\"2\"/><path d=\"M3 10h18M8 3v4M16 3v4\"/>",
"🗺": "<path d=\"M3.5 6.5l5.5-2 6 2 5.5-2v13l-5.5 2-6-2-5.5 2zM9 4.5v13M15 6.5v13\"/>",
"🚗": "<path d=\"M3 16v-4l2-5h14l2 5v4z\"/><circle cx=\"7\" cy=\"17\" r=\"2\"/><circle cx=\"17\" cy=\"17\" r=\"2\"/>",
"🚜": "<rect x=\"2\" y=\"13\" width=\"20\" height=\"7\" rx=\"3.5\"/><circle cx=\"7\" cy=\"16.5\" r=\"1.5\"/><circle cx=\"12\" cy=\"16.5\" r=\"1.5\"/><circle cx=\"17\" cy=\"16.5\" r=\"1.5\"/><path d=\"M7 13V8h9v5\"/>",
"🚨": "<path d=\"M6 18v-6a6 6 0 0 1 12 0v6M4 18h16v3H4zM12 2v2M3.5 5.5l1.5 1.5M20.5 5.5L19 7\"/>",
"🚶": "<circle cx=\"13\" cy=\"4\" r=\"2\"/><path d=\"M11 21l2-6-3-3 1-5 3 3 3 1M10 12l-2 3\"/>",
"🛑": "<path d=\"M8 3h8l5 5v8l-5 5H8l-5-5V8zM8 12h8\"/>",
"🛠": "<path d=\"M14.5 6.5a4 4 0 0 1 5-2.3l-2.6 2.6 1.3 1.3 2.6-2.6a4 4 0 0 1-5.4 4.9L7.5 18.3a1.8 1.8 0 0 1-2.6-2.6l8-7.9a4 4 0 0 1 1.6-1.3z\"/>",
"🛡": "<path d=\"M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z\"/>",
"🛰": "<path d=\"M12 7l5 5-5 5-5-5z\"/><path d=\"M4 4l4.5 4.5M15.5 15.5L20 20M3 14a7 7 0 0 0 7 7\"/>",
"🤖": "<rect x=\"4\" y=\"8\" width=\"16\" height=\"12\" rx=\"3\"/><path d=\"M12 4v4M9 13h.01M15 13h.01M9 17h6\"/>",
"🤧": "<circle cx=\"12\" cy=\"12\" r=\"9\"/><path d=\"M8 10h2M14 10h2M9 15a4 4 0 0 0 6 0\"/>",
"🧑‍🏫": "<circle cx=\"7\" cy=\"7\" r=\"2.5\"/><path d=\"M2.5 20v-4a4 4 0 0 1 4-4h2.500l3-3M11 4h10v9h-6.500M16.5 17v3\"/>",
"🧪": "<path d=\"M9 3h6M10 3v6l-5 9a2 2 0 0 0 1.8 3h10.4a2 2 0 0 0 1.8-3l-5-9V3M7.5 15h9\"/>",
"🧭": "<circle cx=\"12\" cy=\"12\" r=\"9\"/><path d=\"M15.5 8.5l-2 5-5 2 2-5z\"/>",
"🧰": "<path d=\"M3.5 9h17v10.5h-17zM9 9V5.5h6V9M3.5 13.5h17M12 12v3\"/>",
"🩺": "<path d=\"M6 3v6a4 4 0 0 0 8 0V3M10 13v2a5 5 0 0 0 10 0v-1\"/><circle cx=\"20\" cy=\"12\" r=\"2\"/>",
"🪄": "<path d=\"M4 20L15 9M13 7l4 4M18 2.5v3M16.5 4h3M20 10v2M19 11h2M7.5 4v2M6.5 5h2\"/>",
"🪟": "<rect x=\"3\" y=\"4\" width=\"18\" height=\"16\" rx=\"2\"/><path d=\"M3 9h18M12 9v11\"/>"
}"""

KA_CSS = r"""<style id="st-kcss">
/* 639zzzzzzzzzzzzzv: style «Kacheln» (owner 25.12.2026, template F) - every rule only under html.mw-apple.mw-kacheln; it builds on the
   rules of «Liste» (html.mw-apple) and on the values --k-… of ST_CSS (1k). Plain surfaces: no blur, nothing translucent. */
/* k1. nothing blurred; header and tabs */
html.mw-apple.mw-kacheln *,html.mw-apple.mw-kacheln *::before,html.mw-apple.mw-kacheln *::after{-webkit-backdrop-filter:none!important;backdrop-filter:none!important}
html.mw-apple.mw-kacheln header{background:var(--k-kopf)!important;border-bottom:0!important}
html.mw-apple.mw-kacheln header nav.nav a:not(.on){color:var(--k-text2)!important}
html.mw-apple.mw-kacheln header nav.nav a.on{color:var(--k-akzent-t)!important;background:var(--k-feld)!important;border-radius:14px!important}
html.mw-apple.mw-kacheln header .ver{color:var(--k-text2)!important;opacity:1!important}
html.mw-apple.mw-kacheln header .hdr-ctl button.ic{color:var(--k-text)!important}
html.mw-apple.mw-kacheln header .mwb-grip{color:var(--k-text2)!important}
html.mw-apple.mw-kacheln .subnav a{min-height:44px;box-sizing:border-box;display:inline-flex;align-items:center;padding:0 13px;border:0 solid transparent!important;border-width:4px 0!important;
  border-radius:22px;background-color:var(--k-feld);background-clip:padding-box!important;color:var(--k-text);font-size:14px;font-weight:500}
html.mw-apple.mw-kacheln header .subnav a.on{background-color:var(--k-akzent)!important;color:#fff!important}
html.mw-apple.mw-kacheln header>nav.subnav>#mwbar{background:var(--k-kopf)!important;box-shadow:none!important}
html.mw-apple.mw-kacheln header>nav.subnav>#mwbar button{background:var(--k-feld)!important;color:var(--k-text)!important;border:0!important;border-radius:12px}
/* k2. page: title, plain surfaces, buttons, fields, switches */
html.mw-apple.mw-kacheln .ap-lt{font-size:var(--k-titel);letter-spacing:-.03em;margin:8px 4px 4px}
html.mw-apple.mw-kacheln main :is(.mgl,.kmc,.card,section.mg.lkc){box-shadow:none!important}
html.mw-apple.mw-kacheln main .card{border-radius:var(--k-rund)}
html.mw-apple.mw-kacheln :is(button.sec,.btn.sec){background:var(--k-feld);color:var(--k-text);min-height:44px}
html.mw-apple.mw-kacheln main .mg button.sec{border-radius:22px;min-width:44px;box-sizing:border-box}
html.mw-apple.mw-kacheln .lv-chip.hot{background:#c62828}
html.mw-apple.mw-kacheln .mode-grid button.on{background:var(--k-akzent)!important;color:#fff!important;box-shadow:none!important}
html.mw-apple.mw-kacheln input.sw{background:var(--k-aus)!important}
html.mw-apple.mw-kacheln input.sw:checked{background:var(--k-akzent)!important}
html.mw-apple.mw-kacheln input[type=range]{accent-color:var(--k-regler)}
html.mw-apple.mw-kacheln .g2-q{color:var(--k-text)!important;background:var(--k-feld)!important}
html.mw-apple.mw-kacheln .mi .ms-st{color:var(--k-text2)!important}
html.mw-apple.mw-kacheln .fv-star:not(.is){color:var(--k-pfeil)!important;opacity:1!important}
html.mw-apple.mw-kacheln .btn.main small{opacity:1!important}
html.mw-apple.mw-kacheln :is(.prt-seg>button.on,.fx-pick>button[aria-checked="true"],.seg>button.on){background:var(--k-akzent)!important;color:#fff!important;box-shadow:none!important}
/* k3. the line symbols (ST_JS symbols(): data-ks + --sym on the slot of the emoji; the text of the slot stays) */
html.mw-apple.mw-kacheln .mi>i,html.mw-apple.mw-kacheln .gi,html.mw-apple.mw-kacheln #ms-bar>.fx-ic,html.mw-apple.mw-kacheln .fx-bar>.fx-ic{width:28px!important;height:28px!important;
  min-width:28px!important;border-radius:0!important;background:transparent!important;color:var(--k-sym-farbe);overflow:visible}
html.mw-apple.mw-kacheln [data-ks],html.mw-apple.mw-kacheln .ms-list .lkc .mgl>.mi>i[data-ks],html.mw-apple.mw-kacheln #ms-bar>.fx-ic[data-ks]{font-size:0!important;color:var(--k-sym-farbe);font-style:normal}
html.mw-apple.mw-kacheln [data-ks]::before{content:"";display:block;flex:none;width:var(--k-sym);height:var(--k-sym);background:currentColor;-webkit-mask:var(--sym) center/contain no-repeat;mask:var(--sym) center/contain no-repeat}
html.mw-apple.mw-kacheln :is(.mi>i,.gi)>svg{width:var(--k-sym)!important;height:var(--k-sym)!important;fill:none;stroke:currentColor;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round}
html.mw-apple.mw-kacheln :is(button,.mwb-mt>.ic)[data-ks]{color:var(--k-text)!important;display:inline-flex;align-items:center;justify-content:center}
html.mw-apple.mw-kacheln :is(button,.mwb-mt>.ic)[data-ks]::before{width:22px;height:22px}
html.mw-apple.mw-kacheln :is(.gi,.mi>i).k-gi>.ie{display:inline-flex!important}
html.mw-apple.mw-kacheln :is(.gi,.mi>i).k-gi>.is{display:none!important}
/* k4. a menu: large round fields in columns - symbol on top, name, lower line of at most two lines (a short text where the
   usual one is longer, ST_JS kurz(); the whole text: tip of the line); the last field of a run fills its row (ST_JS fields(): .k-breit / --k-span) */
html.mw-apple.mw-kacheln main :is(.mg>.mgl,.kmc .mgl){display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr));gap:var(--k-luecke);background:transparent!important;border:0!important;
  border-radius:0!important;overflow:visible}
html.mw-apple.mw-kacheln main .mg>.mgl{margin-top:14px!important}
@media(min-width:700px){html.mw-apple.mw-kacheln main :is(.mg>.mgl,.kmc .mgl){grid-template-columns:repeat(3,minmax(0,1fr))}html.mw-apple.mw-kacheln #ms-page .blk{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(min-width:1100px){html.mw-apple.mw-kacheln main :is(.mg>.mgl,.kmc .mgl){grid-template-columns:repeat(4,minmax(0,1fr))}}
html.mw-apple.mw-kacheln main .kmc details:not([open])>.mgl{display:none!important}
html.mw-apple.mw-kacheln main :is(.mg>.mgl,.kmc .mgl)>.mi[hidden]{display:none!important}
html.mw-apple.mw-kacheln main :is(.mg>.mgl,.kmc .mgl)>.mi::before{display:none!important}
html.mw-apple.mw-kacheln main :is(.mg>.mgl,.kmc .mgl)>.mi{position:relative;display:flex!important;flex-direction:column;align-items:flex-start!important;justify-content:flex-start;gap:0;
  min-height:124px;padding:14px 14px 13px!important;background:var(--k-karte)!important;border-radius:var(--k-rund)!important;box-sizing:border-box;min-width:0;text-align:left}
html.mw-apple.mw-kacheln main :is(.mg>.mgl,.kmc .mgl)>.mi[data-kspan]{grid-column:span var(--k-span)}
html.mw-apple.mw-kacheln main :is(.mg>.mgl,.kmc .mgl)>.mi>span:not(.ar):not(.ms-st){margin-top:auto;padding-top:12px;width:100%;flex:none!important;min-width:0}
html.mw-apple.mw-kacheln main :is(.mg>.mgl,.kmc .mgl)>.mi>.ar{position:absolute;top:12px;right:14px;margin:0}
html.mw-apple.mw-kacheln main :is(.mg>.mgl,.kmc .mgl)>.mi.k-breit{flex-direction:row;align-items:center!important;min-height:72px;gap:14px;padding-right:38px!important}
html.mw-apple.mw-kacheln main :is(.mg>.mgl,.kmc .mgl)>.mi.k-breit>span:not(.ar):not(.ms-st){margin-top:0;padding-top:0;width:auto;flex:1 1 0!important}
html.mw-apple.mw-kacheln main :is(.mg>.mgl,.kmc .mgl)>.mi.k-breit>.ar{top:50%;transform:translateY(-50%)}
/* (a row with a state and a ☆ - Kameras, Sim, Verlauf: the state under the text, the ☆ beside the ›) */
html.mw-apple.mw-kacheln main :is(.mg>.mgl,.kmc .mgl)>.mi>.ms-st{order:5;margin:4px 0 0;font-size:var(--k-unter);white-space:normal;text-align:left;max-width:100%}
html.mw-apple.mw-kacheln main :is(.mg>.mgl,.kmc .mgl)>.mi>.fv-star{position:absolute;top:0;right:30px;min-width:44px;min-height:44px;margin:0}
html.mw-apple.mw-kacheln main :is(.mg>.mgl,.kmc .mgl)>.mi.k-breit>.ms-st{order:0;margin:0;flex:none}
html.mw-apple.mw-kacheln main :is(.mg>.mgl,.kmc .mgl)>.mi.k-breit>.fv-star{position:static;flex:none;margin-right:-8px}
html.mw-apple.mw-kacheln main :is(.mg>.mgl,.kmc .mgl)>.mi b{white-space:normal!important;overflow:visible!important;text-overflow:clip!important}
html.mw-apple.mw-kacheln main :is(.mg>.mgl,.kmc .mgl)>:not(.mi),html.mw-apple.mw-kacheln main :is(.mg>.mgl,.kmc .mgl)>div.mi{grid-column:1/-1}
html.mw-apple.mw-kacheln main .kmc .mgl>:not(.mi){background:var(--k-karte)!important;border:0!important;border-radius:var(--k-rund)!important;padding:14px!important;margin:0!important;box-sizing:border-box}
html.mw-apple.mw-kacheln main div.mi{display:block!important;min-height:0!important}
html.mw-apple.mw-kacheln main :is(.mg>.mgl,.kmc .mgl)>.mi b,html.mw-apple.mw-kacheln main .kmc .mgh{font-weight:600!important;line-height:1.2;letter-spacing:-.01em;overflow-wrap:break-word}
html.mw-apple.mw-kacheln main :is(.mg>.mgl,.kmc .mgl)>.mi b{font-size:var(--k-name);display:block}
html.mw-apple.mw-kacheln .mi small{font-size:var(--k-unter)!important;line-height:1.3!important;color:var(--k-text2)!important;opacity:1!important;overflow-wrap:break-word}
html.mw-apple.mw-kacheln main :is(.mg>.mgl,.kmc .mgl)>.mi small{margin-top:3px}
html.mw-apple.mw-kacheln main :is(.mg>.mgl,.kmc .mgl)>.mi small{display:-webkit-box!important;-webkit-box-orient:vertical;-webkit-line-clamp:2;line-clamp:2;overflow:hidden;white-space:normal}
/* (a long text has a short one for the field, ST_JS kurz(); the long one stays in the page, readers aloud take only that one) */
html.mw-apple.mw-kacheln main :is(.mg>.mgl,.kmc .mgl)>.mi small[data-kurz]{font-size:0!important}
html.mw-apple.mw-kacheln main :is(.mg>.mgl,.kmc .mgl)>.mi small[data-kurz]::before{content:attr(data-kurz);content:attr(data-kurz) / "";font-size:var(--k-unter);line-height:1.3}
/* k5. the group cards of «Mehr» / «Werkzeuge» (.kmc): one field for the closed group; open: its fields below it */
html.mw-apple.mw-kacheln main .kmc::before{display:none!important}
html.mw-apple.mw-kacheln main .kmc{background:var(--k-karte)!important;border:0!important;border-radius:var(--k-rund)!important;margin-top:var(--k-luecke)!important;overflow:hidden}
html.mw-apple.mw-kacheln main .kmc>details,html.mw-apple.mw-kacheln main .kmc .mgl{background:transparent!important;border:0!important}
html.mw-apple.mw-kacheln main .kmc summary{min-height:64px;gap:14px!important;padding:12px 14px!important;box-sizing:border-box}
html.mw-apple.mw-kacheln main .kmc:has(>details[open]){background:transparent!important;overflow:visible}
html.mw-apple.mw-kacheln main .kmc>details[open]>summary{background:var(--k-karte)!important;border-radius:var(--k-rund);margin-bottom:var(--k-luecke)}
html.mw-apple.mw-kacheln main .kmc .mgh{font-size:var(--k-name)!important}
html.mw-apple.mw-kacheln main .kmc small,html.mw-apple.mw-kacheln main .lks{font-size:var(--k-unter)!important;line-height:1.35;color:var(--k-text2)!important;opacity:1!important}
html.mw-apple.mw-kacheln main p>a,html.mw-apple.mw-kacheln main .mut>a{display:inline-flex;align-items:center;min-height:44px}
/* k6. Einstellungen / Schutz …: the groups stay blocks (as in «Liste»), on the surfaces and with the rounding of the fields */
html.mw-apple.mw-kacheln .ms-list section.mg.lkc.ap-bs{border-top-left-radius:var(--k-rund);border-top-right-radius:var(--k-rund)}
html.mw-apple.mw-kacheln .ms-list section.mg.lkc.ap-be{border-bottom-left-radius:var(--k-rund);border-bottom-right-radius:var(--k-rund)}
html.mw-apple.mw-kacheln body[data-tab=settings] #hcard.lkc{border-radius:var(--k-rund)}
html.mw-apple.mw-kacheln body[data-tab=settings] #hcard.lkc.ap-join{border-top-left-radius:0;border-top-right-radius:0}
/* k7. the window of a row (#ms-page): switches as fields in two columns (on = bright), sliders and choices as full rows */
html.mw-apple.mw-kacheln .fx-win{background:var(--k-grund)!important;border:0!important}
html.mw-apple.mw-kacheln .fx-win>#ms-bar,html.mw-apple.mw-kacheln .fx-win>.fx-bar{background:var(--k-grund)!important;border-bottom:0!important}
html.mw-apple.mw-kacheln .fx-win .fx-x{border-radius:50%!important;background:var(--k-feld)!important;color:var(--k-text)!important}
html.mw-apple.mw-kacheln #ms-page>.ms-body>:is(details.sub,.card),html.mw-apple.mw-kacheln #ms-page .ms-teile>details.sub{background:transparent!important;border:0!important;border-radius:0!important;padding:0!important}
html.mw-apple.mw-kacheln #ms-page .blk{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:var(--k-luecke)}
html.mw-apple.mw-kacheln #ms-page .blk>*{grid-column:1/-1;min-width:0;margin:0!important;border-top:0!important}
html.mw-apple.mw-kacheln #ms-page .blk>label.row.tg{grid-column:auto;position:relative;display:flex;flex-direction:column-reverse;align-items:flex-start!important;justify-content:space-between;gap:12px;
  min-height:116px!important;padding:14px!important;border:0!important;border-radius:var(--k-rund);background:var(--k-karte-aus);font-weight:600;font-size:15px;line-height:1.25;cursor:pointer;box-sizing:border-box}
html.mw-apple.mw-kacheln #ms-page .blk>label.row.tg:has(input:checked){background:var(--k-an);color:var(--k-an-t)}
html.mw-apple.mw-kacheln #ms-page .blk>label.row.tg>input.sw{margin:0;align-self:flex-end}
html.mw-apple.mw-kacheln #ms-page .blk>label.row.tg:has(input:checked) .g2-q{background:#e2e2e6!important;color:#111113!important;border-color:#c4c4ca!important}
html.mw-apple.mw-kacheln #ms-page .blk>label.row.tg[data-kspan]{grid-column:span var(--k-span)}
html.mw-apple.mw-kacheln #ms-page .blk>label.row.tg.k-breit{grid-column:1/-1;min-height:64px!important;flex-direction:row;align-items:center!important}
html.mw-apple.mw-kacheln #ms-page .blk>label.row.tg.k-breit>input.sw{align-self:center}
html.mw-apple.mw-kacheln #ms-page .blk>:is(div.sl,label.row:not(.tg),div.row,details.sub){padding:13px 14px!important;border:0!important;border-radius:var(--k-rund);background:var(--k-karte);box-sizing:border-box}
html.mw-apple.mw-kacheln #ms-page label.row,html.mw-apple.mw-kacheln #ms-page .sl{font-size:15px}
html.mw-apple.mw-kacheln #ms-page label.row{min-height:44px}
html.mw-apple.mw-kacheln #ms-page .row button:not(.sec){min-height:44px}
html.mw-apple.mw-kacheln #ms-page :is(.mut,small,.val){color:var(--k-text2)!important;opacity:1!important;font-size:14px}
html.mw-apple.mw-kacheln #ms-page :is(select,input[type=text],input[type=number],input[type=time]){min-height:44px;border-radius:10px;background:var(--k-feld);color:var(--k-text)}
</style>"""

ST_JS = r"""<script>
(function () {
  if (window.MWST) return;
  const TX = /*STTX*/{}, D = document.documentElement;
  const L = () => { try { return (typeof LANG !== "undefined" && LANG) || localStorage.getItem("mw-lang") || D.lang || "de"; } catch (e) { return "de"; } };
  const tr = k => ((TX[L()] || {})[k]) || ((TX.en || {})[k]) || k;
  const E = (tag, cls, txt) => { const x = document.createElement(tag); if (cls) x.className = cls; if (txt != null) x.textContent = txt; return x; };
  const STILE = ["classic", "apple", "kacheln"];              // (the values of «mw-stil»; «apple» is shown as «Liste» since the style «Kacheln», owner 25.12.2026)
  const get = () => { try { const v = localStorage.getItem("mw-stil"); return STILE.includes(v) ? v : "classic"; } catch (e) { return "classic"; } };
  let inFrame = false; try { inFrame = window !== window.top; } catch (e) { inFrame = true; }
  const NAMES = {classic: "Classic", apple: "List", kacheln: "Tiles"};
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
  // grouped lists (owner 21.12.2026 08:45): the groups of #ms-list (Einstellungen, Schutz) in blocks - ap-bs = first, ap-be = last row of a
  // block (only what is shown: 🔍 Suchen, Einfach / Experte); a new block before the groups of ST_BREAKS (else one block for the page)
  const BREAKS = /*STBR*/{};   // (ST_BREAKS)
  const tog = (el, c, on) => { if (el.classList.contains(c) !== on) el.classList.toggle(c, on); };
  function blocks() {
    const L = document.getElementById("ms-list"); if (!L) return;
    const C = (window.MS_CONF || {})[window.MS_PAGE] || [], br = BREAKS[window.MS_PAGE] || [];
    const all = [...L.querySelectorAll(":scope > section.mg.lkc")], vis = all.filter(s => !s.hidden && !s.classList.contains("ms-none") && s.getClientRects().length);
    all.forEach(s => { if (!vis.includes(s)) ["ap-bs", "ap-be", "ap-b0"].forEach(c => tog(s, c, false)); });
    vis.forEach((s, i) => { const r = s.querySelector(".mi"), id = r && r.dataset.ms, g = id ? C.find(x => (x[1] || []).some(it => it[0] === id)) : null;
      const st = i === 0 || !!(g && br.includes(g[0]));
      tog(s, "ap-bs", st); tog(s, "ap-b0", i === 0); tog(s, "ap-be", i === vis.length - 1); if (i) tog(vis[i - 1], "ap-be", st); });
    // «Selbstdiagnose» (#hcard, below the list, at its place) closes the last block of Einstellungen (preview «A»: with System & Updates)
    const h = document.getElementById("hcard"), join = window.MS_PAGE === "settings" && !!h && h.classList.contains("lkc") && !!h.getClientRects().length && vis.length > 0;
    if (h) tog(h, "ap-join", join);
    if (join) tog(vis[vis.length - 1], "ap-be", false);
  }
  let mo = null, moL = null, moT = 0;
  function watch() { const L = document.getElementById("ms-list"); if (!L || L === moL) return; moL = L; if (mo) mo.disconnect();
    mo = new MutationObserver(() => { if (!moT) moT = requestAnimationFrame(() => { moT = 0; blocks(); }); });
    mo.observe(L, {childList: true, subtree: true, attributes: true, attributeFilter: ["hidden", "class", "open"]}); }
  // ---- style «Kacheln» (owner 25.12.2026): line symbols instead of the emojis, the fields of a menu in columns --------------------
  // The symbol slots keep their text (the emoji): only data-ks + the CSS variable --sym are set, the CSS draws the line symbol as a
  // mask (nothing is removed from the page, other scripts read and write the same text as before).
  const KIC = /*STKIC*/{}, KOV = {"m-folge": "k:folge", "m-fb": "k:post", "m-blinki": "k:blinki", "m-claude": "k:chat", "m-claude-ask": "k:chat", "m-qrk": "k:karten"};
  const KSEL = ".mi > i, .mi > i > .ie, .mi > div > i, .gi > .ie, #ms-bar > .fx-ic, .fx-bar > .fx-ic, .fx-ic > .ie, #ms-find, #mwbar > button, .mwb-mt > .ic";
  const kurl = {};
  const ksym = k => kurl[k] || (kurl[k] = 'url("data:image/svg+xml,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" ' +
    'stroke="#000" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">' + KIC[k] + "</svg>") + '")');
  function symbols() {
    document.querySelectorAll(KSEL).forEach(e => {
      if (e.children.length && !e.dataset.ks) return;        // (a slot with something else inside - a picture, a drawing - stays)
      const m = e.closest(".mi"); let k = (m && KOV[m.id]) || (e.textContent || "").replace(/\uFE0F/g, "").trim();
      if (!KIC[k]) k = "";
      if ((e.dataset.ks || "") === k) return;
      if (k) { e.dataset.ks = k; e.style.setProperty("--sym", ksym(k)); } else { delete e.dataset.ks; e.style.removeProperty("--sym"); }
      if (e.classList.contains("ie")) tog(e.parentElement, "k-gi", !!k); });   // (the plain symbol of «Symbole: einfach» beside it rests)
  }
  // the short lower line of a field (ST_TX «k:<id>»): only as data-kurz, the CSS shows it instead of the text - the long text stays in the
  // page (other scripts, «Liste» / «Klassisch», readers aloud). A line that another script fills (radio playing) keeps its own text.
  function kurz() {
    document.querySelectorAll("main .mgl > .mi small").forEach(s => {
      const m = s.closest(".mi"), k = "k:" + (m.id || m.dataset.ms || "").replace(/^(m-claude|m-build)-(ask|share)$/, "$1"), v = (TX.en || {})[k] ? tr(k) : "";
      if ((s.dataset.kurz || "") === v) return; if (v) s.dataset.kurz = v; else delete s.dataset.kurz; });
  }
  // the last field of a run fills its row (no gap with an odd number); the whole lower line of a field also as its tip
  function fields() {
    const span = (m, n, cols) => { tog(m, "k-breit", n === cols && cols > 1); const v = n > 1 ? String(n) : "";
      if ((m.dataset.kspan || "") !== v) { if (v) { m.dataset.kspan = v; m.style.setProperty("--k-span", v); } else { delete m.dataset.kspan; m.style.removeProperty("--k-span"); } } };
    const runs = (sel, isField) => document.querySelectorAll(sel).forEach(g => {
      if (!g.getClientRects().length || getComputedStyle(g).display !== "grid") return;
      const cols = getComputedStyle(g).gridTemplateColumns.split(" ").filter(Boolean).length || 1; let run = [];
      const end = () => { run.forEach((m, i) => { const rest = run.length % cols; span(m, i === run.length - 1 && rest ? cols - rest + 1 : 1, cols); }); run = []; };
      [...g.children].forEach(m => { if (m.hidden || !m.getClientRects().length) return; if (isField(m)) run.push(m); else end(); });
      end(); });
    runs("main .mgl", m => m.matches("a.mi, button.mi"));
    document.querySelectorAll("main .mgl > .mi small").forEach(s => { const v = s.textContent.trim(); if (v && s.title !== v) s.title = v; });
    runs("#ms-page .blk, #ms-page details.ffold", m => m.matches("label.row.tg"));
  }
  function kacheln() { if (get() !== "kacheln") return; symbols(); kurz(); fields(); }
  let kmo = null, kT = 0;
  function kwatch() { if (kmo || get() !== "kacheln" || !document.body) return;
    kmo = new MutationObserver(() => { if (!kT) kT = setTimeout(() => { kT = 0; kacheln(); }, 120); });
    kmo.observe(document.body, {childList: true, subtree: true}); addEventListener("resize", () => { if (!kT) kT = setTimeout(() => { kT = 0; kacheln(); }, 120); }); }
  function apply() { const s = get(); D.classList.toggle("mw-apple", s !== "classic"); D.classList.toggle("mw-kacheln", s === "kacheln"); title(); blocks(); watch(); kacheln(); kwatch(); }
  let card = null;
  function paintCard() {
    if (!card) return; const st = (el, v) => { if (el.textContent !== v) el.textContent = v; };
    st(card.querySelector("h3"), tr("Style")); st(card.querySelector("p"), tr("st-note"));
    card.querySelectorAll(".fx-pick button").forEach(b => { const sel = b.dataset.v === get() ? "true" : "false";
      if (b.getAttribute("aria-checked") !== sel) { b.setAttribute("aria-checked", sel); b.tabIndex = sel === "true" ? 0 : -1; } st(b, tr(NAMES[b.dataset.v])); });
  }
  function set(v) {
    v = STILE.includes(v) ? v : "classic"; try { localStorage.setItem("mw-stil", v); } catch (e) {}   // (ui_seed_script sends it to the Pi: every device)
    apply(); paintCard();
    document.querySelectorAll("iframe").forEach(f => { try { if (f.contentWindow.MWST) f.contentWindow.MWST.apply(); } catch (e) {} });
  }
  function placeCard() {
    const S = document.getElementById("settings"); const top = document.querySelector("header nav.nav a.on");
    if (!S || !top || new URL(top.href, location.href).pathname !== "/settings") return;
    if (card) { if (!card.isConnected) S.appendChild(card); return; }
    card = E("section", "card"); card.id = "st-card"; const g = E("div", "fx-pick"); g.setAttribute("role", "radiogroup");
    STILE.forEach(k => { const b = E("button"); b.type = "button"; b.dataset.v = k; b.setAttribute("role", "radio"); b.onclick = () => set(k); g.appendChild(b); });
    g.addEventListener("keydown", e => { const d = {ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1}[e.key]; if (!d) return;
      e.preventDefault(); const v = STILE[(STILE.indexOf(get()) + d + STILE.length) % STILE.length]; set(v); g.querySelector('[data-v="' + v + '"]').focus(); });
    card.append(E("h3"), g, E("p", "mut")); S.appendChild(card); paintCard();
  }
  // /settings?stil=1 (link of «Neu in dieser Version», 5.35.0): opens the card «Stil» - before the rows read the address (639zzzg go(), #s=…)
  if (location.pathname === "/settings" && !location.hash && new URLSearchParams(location.search).get("stil") === "1")
    try { history.replaceState(history.state, "", location.pathname + location.search + "#s=" + encodeURIComponent("#st-card")); } catch (e) {}
  window.MWST = {get, set, apply, kic: KIC, label: () => tr(NAMES[get()])};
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
    js = js.replace("/*STBR*/{}", json.dumps(ST_BREAKS), 1)
    js = js.replace("/*STKIC*/{}", KA_IC_JS.replace("</", "<\\/"), 1)
    return out[:i] + ST_CSS + KA_CSS + js + out[i:]


PAGE_FILTERS.append(_pf_stil)


# the manual: one paragraph in «Tipps & Tricks» (HELP_PAGE de / en of 540, HELP_X fr / it / rm of 600) - one JSON literal (data zip)
ST_HELP_JS = r"""{
"de": "<p><b>✨ Stil Klassisch / Liste / Kacheln:</b> In Einstellungen → Darstellung → Stil wählst du das Aussehen der Webseite: «Klassisch» (ab Werk, wie bisher), «Liste» (früher «Apple») – ruhiger, mit gruppierten Listen und feinen Linien, die Symbole auf einem grauen Quadrat – oder «Kacheln»: die Menüs als grosse runde Felder, zwei nebeneinander (auf iPad und PC mehr), mit Linien-Symbolen statt Emojis, auf ruhigen deckenden Flächen; Schalter stehen als Felder, Regler als ganze Zeilen. In einem Feld steht unten ein kurzer Text, höchstens zwei Zeilen. Die Menüs bleiben in allen Stilen gleich und am selben Ort, oben steht ein grosser Seitentitel (Liste und Kacheln). Die Wahl gilt für alle Geräte. Das Pi-Fenster folgt der Wahl sinngemäss (dort auch im Menü ☰ → Allgemein → Stil); bei «Kacheln» stehen «Einstellungen» und «Mehr» auch dort als grosse Felder. Der Simulator hat einen eigenen Schalter (System › Grafik › Stil, gilt pro PC). Die Unterseiten folgen dem Stil «Kacheln» ebenfalls; die Spiele selbst, das Kartenbild, Druckseiten und die Gästeseite behalten ihr Aussehen.</p>",
"en": "<p><b>✨ Style Classic / List / Tiles:</b> in Settings → Display → Style you choose the look of the web page: «Classic» (default, as before), «List» (formerly «Apple») – calmer, with grouped lists and fine lines, the symbols on a grey square – or «Tiles»: the menus as large round fields, two side by side (more on iPad and PC), with line symbols instead of emojis, on calm plain surfaces; switches are fields, sliders are full rows. In a field the text below is short, two lines at most. The menus stay the same and in the same places in every style, with a large page title on top (List and Tiles). The choice applies to every device. The Pi window follows the choice as far as it can (there also in the menu ☰ → General → Style); with «Tiles», «Settings» and «More» are large fields there too. The simulator has its own switch (System › Graphics › Style, per PC). The sub-pages follow the style «Tiles» too; the games themselves, the map picture, print pages and the guest page keep their look.</p>",
"fr": "<p><b>✨ Style Classique / Liste / Tuiles :</b> dans Réglages → Affichage → Style, tu choisis l’aspect de la page web : «Classique» (par défaut, comme avant), «Liste» (auparavant «Apple») – plus calme, avec des listes groupées et des lignes fines, les symboles sur un carré gris – ou «Tuiles» : les menus en grands champs arrondis, deux côte à côte (davantage sur iPad et PC), avec des symboles au trait à la place des émojis, sur des surfaces unies et opaques ; les interrupteurs sont des champs, les curseurs des lignes entières. Dans un champ, le texte du bas est court, deux lignes au plus. Les menus restent les mêmes et au même endroit dans tous les styles, avec un grand titre en haut (Liste et Tuiles). Le choix vaut pour tous les appareils. La fenêtre du Pi suit le choix autant que possible (là aussi dans le menu ☰ → Général → Style) ; avec «Tuiles», «Réglages» et «Plus» y sont aussi en grands champs. Le simulateur a son propre interrupteur (Système › Graphisme › Style, par PC). Les sous-pages suivent aussi le style «Tuiles» ; les jeux eux-mêmes, l’image de la carte, les pages à imprimer et la page invités gardent leur aspect.</p>",
"it": "<p><b>✨ Stile Classico / Elenco / Riquadri:</b> in Impostazioni → Visualizzazione → Stile scegli l’aspetto della pagina web: «Classico» (predefinito, come prima), «Elenco» (prima «Apple») – più calmo, con elenchi raggruppati e linee sottili, i simboli su un quadrato grigio – oppure «Riquadri»: i menu come grandi campi arrotondati, due affiancati (di più su iPad e PC), con simboli al tratto al posto delle emoji, su superfici uniformi e opache; gli interruttori sono campi, i cursori righe intere. In un campo il testo in basso è breve, al massimo due righe. I menu restano uguali e allo stesso posto in tutti gli stili, con un grande titolo in alto (Elenco e Riquadri). La scelta vale per tutti i dispositivi. La finestra del Pi segue la scelta per quanto possibile (lì anche nel menu ☰ → Generale → Stile); con «Riquadri» anche lì «Impostazioni» e «Altro» sono grandi campi. Il simulatore ha un proprio interruttore (Sistema › Grafica › Stile, per PC). Anche le sottopagine seguono lo stile «Riquadri»; i giochi stessi, l’immagine della mappa, le pagine da stampare e la pagina ospiti mantengono il loro aspetto.</p>",
"rm": "<p><b>✨ Stil Classic / Glista / Quadrels:</b> En Parameters → Preschentaziun → Stil tschernas ti l’aspect da la pagina web: «Classic» (da fabrica, sco fin ussa), «Glista» (pli baud «Apple») – pli quiet, cun glistas gruppadas e lingias finas, ils simbols sin in quadrat grisch – u «Quadrels»: ils menus sco gronds champs radunds, dus in sper l’auter (sin iPad e PC dapli), cun simbols da lingias empè dad emojis, sin surfatschas quietas e cuvrintas; ils interrupturs èn champs, ils reglers lingias entiras. En in champ è il text sut curt, maximalmain duas lingias. Ils menus restan ils medems ed al medem lieu en tut ils stils, cun in grond titel sura (Glista e Quadrels). La tscherna vala per tut ils apparats. La fanestra dal Pi suonda la tscherna uschè bain sco pussaivel (là er en il menu ☰ → General → Stil); cun «Quadrels» èn «Parameters» e «Dapli» er là gronds champs. Il simulatur ha agen interruptur (Sistem › Grafica › Stil, per PC). Er las sutpaginas suondan il stil «Quadrels»; ils gieus sezs, il maletg da la charta, las paginas per stampar e la pagina per giasts mantegnan lur aspect.</p>"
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
    assert "/*STBR*/" not in p and '"System & updates"' in p.split("const BREAKS =", 1)[1][:200], "639zzzzzzzzzzzzzv: grouped lists: the blocks of Einstellungen"
    own = render_page("<html><head></head><body><header><!--NAV--></header><main></main></body></html>", "more")
    assert ST_HEAD_JS not in own and "==='apple'" not in own.split("</head>", 1)[0] and 'id="st-kcss"' not in own.split("</head>", 1)[1], \
        "639zzzzzzzzzzzzzv: a page with its own style stays classic in «Liste» (only «Kacheln» reaches it, 639zzzzzzzzzzzzzvb)"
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
    kcss = re.sub(r"/\*.*?\*/", "", KA_CSS.split("\n", 1)[1].rsplit("</style>", 1)[0], flags=re.S)
    kcss = re.sub(r"@media[^{]*\{((?:[^{}]*\{[^{}]*\})*)\}", r"\1", kcss)       # (the rules inside @media count like the others)
    for rule in re.findall(r"([^{}]+)\{[^{}]*\}", kcss):       # «Kacheln»: every rule only under html.mw-apple.mw-kacheln («Liste» stays as it was)
        parts, depth, cur = [], 0, ""
        for ch in rule:
            depth += (ch == "(") - (ch == ")")
            if ch == "," and depth == 0:
                parts.append(cur); cur = ""
            else:
                cur += ch
        for s in [x.strip() for x in parts + [cur] if x.strip()]:
            assert s.startswith("html.mw-apple.mw-kacheln"), "639zzzzzzzzzzzzzv: a rule of «Kacheln» for another style: " + s
    assert "backdrop-filter:none" in kcss and "blur(" not in kcss and "rgba(" not in kcss, "639zzzzzzzzzzzzzv: «Kacheln»: plain surfaces, no blur"
    assert p.count('id="st-kcss"') == 1 and "/*STKIC*/" not in p and "'kacheln'" in p.split("</head>", 1)[0], "639zzzzzzzzzzzzzv: «Kacheln»: CSS / symbols / class in the head"
    kic = json.loads(KA_IC_JS)
    assert len(kic) > 90 and all(v.startswith("<") and "<script" not in v and "'" not in v for v in kic.values()), "639zzzzzzzzzzzzzv: line symbols"
    assert all(ST_TX.get(k) for k in ("List", "Tiles")) and "Apple" not in ST_TX, "639zzzzzzzzzzzzzv: names Classic / List / Tiles"
    assert "mw-stil" not in WEB_UI_LOCAL, "639zzzzzzzzzzzzzv: the style is for every device (web_ui)"
    assert any(it[0] == "#st-card" for _g, its in MS_PAGES.get("settings", []) for it in its), "639zzzzzzzzzzzzzv: row «Stil»"
    for k, v in ST_TX.items():
        assert len(v) == 5 and all(v), "639zzzzzzzzzzzzzv: text " + k
    for L in ("de", "en", "fr", "it", "rm"):
        assert "✨" in ST_HELP.get(L, ""), "639zzzzzzzzzzzzzv: manual " + L
    return "Classic unchanged, Liste under html.mw-apple, Kacheln under html.mw-apple.mw-kacheln, switch under Darstellung"


SELFTEST_EXTRA.append(("Style Classic / Liste / Kacheln (639zzzzzzzzzzzzzv)", st_selftest))
