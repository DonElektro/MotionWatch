#@ MoveEye – Teil 639p: gemeinsame Menü-Datei MoveEye ↔ MoveEye Sim (simulator3d/ui_gemeinsam.json, P1 «totale Integration», Besitzer 31.10.2026): Gruppen-IDs, Namen, Symbole, Reihenfolge, Texte der Leiste, geteilte Einstellungen; Selbsttest prüft beide Seiten dagegen. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: programm, web
#@ Einstieg: UI_GEMEINSAM (simulator3d/ui_gemeinsam.json, von bauen.py eingebettet – nicht von Hand ändern), ui_gem_tr(), ui_gem_gid(),
#@   ui_gem_groups(), sim_features(), ui_gem_check()
#@ Überschreibt: sim_status (558)
#@ Startet: –
#@ Tests: werkzeuge/hauptdatei_groesse_test.py, werkzeuge/ui_gemeinsam_test.gd, ui_gem_selftest
#@ Entscheide: eine Einfach/Experte-Wahl, eine Sprache, Auf-/Zuklappen nicht teilen, «Sensoren» → «Zusatzgeräte» (Besitzer 31.10.2026);
#@   Unterabschnitte und Gruppen der Einstellungen (06.12.2026); Theme bleibt pro Gerät (01.11.2026)
# ----------------------------------------------------------------------------
# Eine Quelle für beide Programme. Entscheide Besitzer (31.10.2026): eine Einfach/Experte-Wahl, eine Sprache, Auf-/Zuklappen
# wird nicht geteilt, «Sensoren» im Simulator heisst «Zusatzgeräte» (extras, Strom und Netz bleiben darin).
#   * UI_GEMEINSAM: die Datei, beim Bauen eingebettet (werkzeuge/bauen.py schreibt den Block unten neu, --pruefen meldet
#     einen alten Stand) - die Signatur der Hauptdatei deckt sie mit ab. Nicht von Hand ändern: die JSON-Datei ändern, bauen.
#   * ui_gem_text("close", "fr") -> Text der Bedienleiste (Komponente aus Paket P0, 639o) - en ist der Schlüssel in DE / TRX.
#   * ui_gem_gid("system") -> "sys": alte Gruppen-IDs älterer Simulatoren (dieselbe Tabelle steht als SC_GID_ALIAS in 470).
#   * sim_features(): was der verbundene Simulator kann (/info «features», z. B. "menu1"); ältere senden nichts.
#   * Selbsttest «One menu file …»: Web-Gruppen (GROUPS 530), Fenster-Gruppen (TK_GROUPS / TK_GROUP_ICONS 639c),
#     Übersetzungen, Texte der Leiste, Alias und Symbole der Seite «Simulator» (470) - und, wenn der Ordner simulator3d da
#     ist, die Gruppen des Simulators (main.gd GROUPS / GROUP_IDS / GROUP_RENAME, i18n/texte.json, export_presets.cfg).
#     Der Simulator prüft dasselbe ohne Bild (werkzeuge/ui_gemeinsam_test.gd) und beim Start (Log «Menü-Datei: OK»).
# ----------------------------------------------------------------------------

# ---- UI_GEMEINSAM (von werkzeuge/bauen.py aus simulator3d/ui_gemeinsam.json – nicht von Hand ändern) ----
UI_GEMEINSAM = json.loads(r"""{
"v":1,
"projekt_veroeffentlicht":false,
"_hinweis":"Gemeinsame Menü-Datei MoveEye ↔ MoveEye Sim (P1 «totale Integration», Elektro 31.10.2026). Eine Quelle für Gruppen-IDs, Namen, Symbole, Reihenfolge, die Texte der Bedienleiste und die geteilten Einstellungen. MoveEye bettet sie beim Bauen ein (werkzeuge/bauen.py → quelle/639p_ui_gemeinsam.py, UI_GEMEINSAM); der Simulator liest sie aus res:// (kommt mit in die .exe, export_presets.cfg) über scripts/ui_gemeinsam.gd. Geprüft: Selbsttest von MoveEye («One menu file …») und werkzeuge/ui_gemeinsam_test.gd (Simulator, ohne Bild); beim Start schreibt der Simulator «Menü-Datei: OK …» ins Log. Neue gemeinsame Gruppe oder Umbenennung: zuerst hier, dann beide Seiten.",
"_felder":{
"groups":"Reihenfolge nach «order» (beide Seiten zeigen ihre Gruppen in dieser Reihenfolge). «mw» / «sim»: gibt es auf dieser Seite, «key» = Übersetzungs-Schlüssel der Seite (MoveEye: englischer Text, Simulator: deutscher Text), «names» = Anzeige in de / en / fr / it / rm. «emoji» = Web und Seite «Simulator» von MoveEye, «draw» = gezeichnetes Symbol im Simulator (ui_style.gd / mehr_icons.gd, keine Emoji-Schrift) und SC_ICON auf der Seite «Simulator», «tk» = Zeichen im Pi-Fenster. «sim.emoji» / «sim.draw»: bewusste Abweichung (mit «abweichung»). «alias»: alte IDs, gelten weiter (ältere Simulatoren, gespeicherte Werte). «sim.old»: alte Namen im Simulator (gespeicherter Klappzustand wird übernommen).",
"parts":"Teile (Unterkarten) im Simulator mit eigener Regel: «gid/teil» -> neuer Name, alte Namen, Bezug zu einer MoveEye-Gruppe («same_as»: gleicher Name gewollt).",
"more":"Einträge der Seite «Mehr», die es in beiden Programmen gibt (real-gehaeuse, 01.11.2026): «mw.href» = Seite in MoveEye (Teil 525 / 639w), «sim.row» = Zeile in simulator3d/scripts/mehr.gd (ITEMS), «names» je Seite in de / en / fr / it / rm, «abweichung»: bewusst anderer Name, «alias»: alte IDs, «reiter»: gemeinsame Reiter in dieser Reihenfolge (real-bauen).",
"bar":"Texte der Bedienleiste (Komponente aus Paket P0 «real-layout-leiste»): «en» = Schlüssel in MoveEye, «de» = Schlüssel im Simulator (T.t).",
"shared":"Einstellungen, die beide Seiten gleich haben (Abgleich kommt mit P2; Entscheide Elektro 31.10.2026: E1 eine Einfach/Experte-Wahl, E2 eine Sprache, E3 Auf-/Zuklappen nicht teilen, E4 Sensoren -> Zusatzgeräte).",
"subs":"Unterabschnitte «Name ▸» innerhalb einer Karte (Besitzer 06.12.2026, Menüs übersichtlicher): id -> «order» (Reihenfolge in der Karte), «names» in de / en / fr / it / rm, «keys» = Einstellungen (Schlüssel, «*» am Ende = alle mit diesem Anfang; der erste Treffer in der Reihenfolge gilt), «x» = nur in «Experte». MoveEye: MENU_SUB (Teil 639zzzzzzzzz) und /api/schema «sub»; Fenster und Simulator sollen dieselben Unterabschnitte zeigen. Simulator (scripts/main_einstellungen.gd _ug_sub, Menü-Umbau 4/4): eine Einstellung des Simulators gehört dazu über «sim» (Kennungen von add_control) oder über «shared» («sim» = Kennung, «mw» = CFG-Schlüssel, der zu «keys» passt); sie erscheint dann als Unterabschnitt «Name ▸» in ihrem Teil.",
"einstellungen":"Die sichtbaren Gruppen der Seite Einstellungen (Mehr-Stil, MoveEye Web Teil 639zzzg MS_PAGES «settings», Besitzer 06.12.2026) in dieser Reihenfolge: «names» in 5 Sprachen, «cards» = Zeilen (sec:<Abschnitt>, grp:<Gruppe>, z:<Karte von /api/zentral>, #id / ~grp / @ = Web-eigen). Faustregel: Einfach höchstens 7 offene Einträge pro Karte, Experte höchstens 12 pro Unterabschnitt, höchstens 6 Karten pro Gruppe (werkzeuge/menue_faustregel_test.py, nur Warnung).",
"local":"bleibt pro Gerät / Programm, wird nie geteilt",
"kopf":"Der gemeinsame Kopf (Elektro 01.11.2026: «ein Kopf, überall gleich»): feste Knöpfe in dieser Reihenfolge auf jeder Web-Seite (Teil 639t), im Pi-Fenster (App._kopf_tk) und im Simulator (scripts/kopf.gd). «sym» = Zeichen im Web, «tk» = Zeichen im Pi-Fenster (DejaVu-Schrift), «draw» = gezeichnetes Symbol im Simulator, «texts» = Tooltip in de / en / fr / it / rm (en = Schlüssel in MoveEye, de = Schlüssel im Simulator). «schmal_ab»: auf schmalen Bildschirmen wandern dieser Knopf und alle danach ins ☰-Menü (gleiche Reihenfolge). «nur_besitzer»: nur mit Entwickler-Bereich und für den Besitzer. Seiteneigene Knöpfe kommen ins ☰-Menü (Abschnitt «Diese Seite»). «listen»: Gruppen der Ein-/Ausblenden-Listen (Chips mit Symbol, «alle an/aus»).",
"features":"Feld «features» in /info des Simulators: was er kann (MoveEye richtet sich danach, ältere Simulatoren senden es nicht). MoveEye schickt seine eigenen im Zustand («state.features»). ui1 = Abgleich «ui», level1 = Zustand Aus / Wachsam / Voll, push1 = Push-Vorschau, diag1 = Diagnose gegenseitig, lock1 = Bedienermodus, ver1 = Versions-Paar.",
"sync":"P2 (Teil 639zb / scripts/abgleich.gd): wie «shared» abgeglichen wird - Revision bei MoveEye, letzte Änderung gewinnt (Ankunft bei MoveEye), im selben Takt und nach dem Neuverbinden führt MoveEye; nur der Leiter; ohne Verbindung arbeitet jede Seite selbst.",
"level":"★1: der Zustand in beiden Programmen gleich (Wörter wie MoveEye protect_label, Farben wie die Status-LED; MoveEye schickt die Farbe der eigenen LED-Einstellung mit).",
"projekt_veroeffentlicht":"Projektschalter (Elektro 01.11.2026): beim Veröffentlichen des Projekts auf true setzen (CLAUDE.md, Release). false = Entwicklung: die Links zu Neuerungen im Fenster «Neu in …» sind standardmässig an; true = standardmässig aus. Eine eigene Wahl im Entwickler-Bereich («Links zu Neuerungen», shared «news_links») überschreibt den Standard. Gilt für MoveEye (eingebettet) und den Simulator (res://).",
"neu_punkte":"Fenster «Neu in dieser Version» ab MoveEye 5.27.0 (Besitzer 23.12.2026), je Spur: «moveeye» (Teil 137) und «sim» (Simulator ab 3.130.0). Version X.Y.0 -> «punkte» = grosse Neuerungen (je «id» aus a-z 0-9, in der Version einmalig; «name», «text», «link» in de / en / fr / it / rm; «ziel» = dieselben Felder wie bei «neu_ziele») und «klein» = kurzer Text für Kleines und Korrekturen ohne Link. Ohne grosse Neuerung statt «punkte»: «keine» mit Grund. Gemerkt wird «Version:id». Pflicht ab MoveEye 5.26.0 (werkzeuge/neu_in_test.py). «neu_ziele» bleibt für ältere Simulatoren.",
"neu_ziele":"Links im Fenster «Neu in …» (MoveEye Teil 137, Simulator scripts/news.gd): Version -> Ziel. MoveEye: «seite» (Pfad, Standard /settings), «anker» (grp:<gid> / sec:<Abschnitt> = Gruppe bzw. Abschnitt der Einstellungen aufklappen, sonst #anker), «einstellung» (CFG-Schlüssel: Karte aufklappen und hervorheben). Simulator: «sim_einstellung» (Kennung von add_control: Karte aufklappen und hervorheben), «sim_menue» («Gruppe/Teil» aufklappen), «sim_aktion» (Aktion von main_steuerung, z. B. {\"action\": \"werkstatt\", \"do\": \"open\"}). Fehlt der Teil einer Seite, zeigt sie «in MoveEye» bzw. «im Simulator»; fehlt ein Ziel, gibt es keinen Link.",
"fertig":"Hinweis «Fertig kaufen» (Elektro 01.11.2026) oben auf «Bauen» – MoveEye /build (Teil 639zj) und Simulator werkstatt.gd: «texts» in de / en / fr / it / rm (en = Schlüssel in MoveEye), «pakete» (id, Name, Kurzbeschrieb, «standard» = vorgewählt), «kind» = Art der Rückmeldung (feedback_send 370 / feedback.gd). Der Knopf öffnet die Rückmeldung mit Art «topic» und Paket; Kontakt gibt der Kunde selbst ein (nur in der Nachricht, nie im Protokoll); Preise nur auf Anfrage.",
"hint":"Kleine Hinweise / Chips in beiden Programmen (keine neuen Karten): Push-Vorschau, Versions-Paar, Bedienermodus, Ansicht übernommen."
},
"features":[
"menu1",
"ui1",
"level1",
"push1",
"diag1",
"lock1",
"ver1"
],
"alias":{
"system":"sys",
"sensors":"extras"
},
"groups":[
{
"id":"alarm",
"order":10,
"emoji":"🛡",
"tk":"🛡",
"mw":{
"key":"Protection",
"names":{
"de":"Schutz",
"en":"Protection",
"fr":"Protection",
"it":"Protezione",
"rm":"Protecziun"
}
}
},
{
"id":"notify",
"order":11,
"emoji":"🚨",
"tk":"⚠",
"mw":{
"key":"What happens at an alarm?",
"names":{
"de":"Was passiert bei Alarm?",
"en":"What happens at an alarm?",
"fr":"Que se passe-t-il en cas d’alarme ?",
"it":"Cosa succede in caso di allarme?",
"rm":"Tge capita tar in alarm?"
}
}
},
{
"id":"theft",
"order":12,
"emoji":"🔒",
"tk":"⚷",
"mw":{
"key":"Theft protection",
"names":{
"de":"Diebstahlschutz",
"en":"Theft protection",
"fr":"Protection antivol",
"it":"Protezione antifurto",
"rm":"Protecziun cunter il ladernezi"
}
}
},
{
"id":"sched",
"order":13,
"emoji":"🗓",
"tk":"🗓",
"mw":{
"key":"Zones, schedule, presence",
"names":{
"de":"Zonen, Zeitplan, Anwesenheit",
"en":"Zones, schedule, presence",
"fr":"Zones, horaire, présence",
"it":"Zone, orario, presenza",
"rm":"Zonas, urari, preschientscha"
}
}
},
{
"id":"detect",
"order":14,
"emoji":"🎯",
"tk":"◎",
"mw":{
"key":"Detection",
"names":{
"de":"Erkennung",
"en":"Detection",
"fr":"Détection",
"it":"Rilevamento",
"rm":"Identificaziun"
}
}
},
{
"id":"scene",
"order":20,
"emoji":"🌍",
"draw":"globe",
"sim":{
"key":"Szene",
"names":{
"de":"Szene",
"en":"Scene",
"fr":"Scène",
"it":"Scena",
"rm":"Scena"
}
}
},
{
"id":"weather",
"order":21,
"emoji":"🌦",
"draw":"cloud",
"sim":{
"key":"Wetter",
"names":{
"de":"Wetter",
"en":"Weather",
"fr":"Météo",
"it":"Meteo",
"rm":"Aura"
}
}
},
{
"id":"visit",
"order":22,
"emoji":"🚶",
"draw":"person",
"sim":{
"key":"Besuch",
"names":{
"de":"Besuch",
"en":"Visit",
"fr":"Visite",
"it":"Visita",
"rm":"Visita"
}
}
},
{
"id":"camera",
"order":30,
"emoji":"📷",
"draw":"camera",
"tk":"▣",
"mw":{
"key":"Cameras & head",
"names":{
"de":"Kameras & Kopf",
"en":"Cameras & head",
"fr":"Caméras et tête",
"it":"Telecamere e testa",
"rm":"Cameras e chau"
}
},
"sim":{
"key":"Kamerabild",
"names":{
"de":"Kamerabild",
"en":"Camera picture",
"fr":"Image de la caméra",
"it":"Immagine della telecamera",
"rm":"Maletg da la camera"
},
"emoji":"👁",
"draw":"lens",
"abweichung":"anderer Inhalt (Bild-Effekte statt Kameras und Kopf) und das Kamera-Symbol hat im Simulator schon die Karte «Kameras» (Verbindung der Kameras)"
}
},
{
"id":"mover",
"order":40,
"emoji":"🚜",
"draw":"track",
"tk":"⇕",
"mw":{
"key":"Mover",
"names":{
"de":"Mover",
"en":"Mover",
"fr":"Mover",
"it":"Mover",
"rm":"Mover"
}
},
"sim":{
"key":"Mover",
"names":{
"de":"Mover",
"en":"Mover",
"fr":"Mover",
"it":"Mover",
"rm":"Mover"
}
}
},
{
"id":"lightsound",
"order":50,
"emoji":"💡",
"draw":"bulb",
"tk":"☀",
"mw":{
"key":"Light & sound",
"names":{
"de":"Licht & Ton",
"en":"Light & sound",
"fr":"Lumière et son",
"it":"Luce e suono",
"rm":"Glisch e tun"
}
},
"sim":{
"key":"Licht & Ton",
"names":{
"de":"Licht & Ton",
"en":"Light & sound",
"fr":"Lumière et son",
"it":"Luce e suono",
"rm":"Glisch e tun"
}
}
},
{
"id":"extras",
"order":60,
"alias":[
"sensors"
],
"emoji":"🔌",
"draw":"puzzle",
"tk":"◉",
"mw":{
"key":"Extra devices",
"names":{
"de":"Zusatzgeräte",
"en":"Extra devices",
"fr":"Appareils supplémentaires",
"it":"Dispositivi aggiuntivi",
"rm":"Apparats supplementars"
}
},
"sim":{
"key":"Zusatzgeräte",
"old":[
"Sensoren"
],
"names":{
"de":"Zusatzgeräte",
"en":"Extra devices",
"fr":"Appareils supplémentaires",
"it":"Dispositivi aggiuntivi",
"rm":"Apparats supplementars"
},
"abweichung":"im Simulator mit den Teilen «Strom» und «Netz» (Fehler simulieren statt einrichten; Entscheid E4 b) - MoveEye hat dafür eigene Gruppen"
}
},
{
"id":"power",
"order":70,
"emoji":"🔋",
"tk":"⚡",
"mw":{
"key":"Power supply",
"names":{
"de":"Stromversorgung",
"en":"Power supply",
"fr":"Alimentation",
"it":"Alimentazione",
"rm":"Alimentaziun"
}
}
},
{
"id":"net",
"order":71,
"emoji":"📶",
"tk":"📶",
"mw":{
"key":"Network & access",
"names":{
"de":"Netz & Zugang",
"en":"Network & access",
"fr":"Réseau et accès",
"it":"Rete e accesso",
"rm":"Rait ed access"
}
}
},
{
"id":"security",
"order":72,
"emoji":"🔐",
"tk":"🔐",
"reserved":[
"Sicherheit"
],
"mw":{
"key":"Security",
"names":{
"de":"Sicherheit",
"en":"Security",
"fr":"Sécurité",
"it":"Sicurezza",
"rm":"Segirezza"
}
}
},
{
"id":"game",
"order":73,
"emoji":"🎮",
"draw":"pad",
"sim":{
"key":"Spiel",
"names":{
"de":"Spiel",
"en":"Game",
"fr":"Jeu",
"it":"Gioco",
"rm":"Gieu"
}
}
},
{
"id":"wildlife",
"order":74,
"emoji":"🎯",
"draw":"target",
"sim":{
"key":"Wildtier",
"names":{
"de":"Wildtier",
"en":"Wild animal",
"fr":"Animal sauvage",
"it":"Animale selvatico",
"rm":"Animal selvadi"
}
}
},
{
"id":"testrun",
"order":75,
"emoji":"✅",
"draw":"check",
"sim":{
"key":"Testen",
"names":{
"de":"Testen",
"en":"Testing",
"fr":"Tester",
"it":"Testare",
"rm":"Testar"
}
}
},
{
"id":"sys",
"order":80,
"alias":[
"system"
],
"emoji":"⚙",
"draw":"gear",
"tk":"⚙",
"mw":{
"key":"System",
"names":{
"de":"System",
"en":"System",
"fr":"Système",
"it":"Sistema",
"rm":"Sistem"
}
},
"sim":{
"key":"System",
"names":{
"de":"System",
"en":"System",
"fr":"Système",
"it":"Sistema",
"rm":"Sistem"
}
}
},
{
"id":"dev",
"order":90,
"emoji":"🧪",
"draw":"tools",
"tk":"⚒",
"mw":{
"key":"Developer",
"names":{
"de":"Entwickler",
"en":"Developer",
"fr":"Développeur",
"it":"Sviluppatore",
"rm":"Sviluppader"
}
},
"sim":{
"key":"Entwickler",
"names":{
"de":"Entwickler",
"en":"Developer",
"fr":"Développeur",
"it":"Sviluppatore",
"rm":"Sviluppader"
}
}
}
],
"parts":{
"sys/kids":{
"sim":"Kinder-Modus",
"old":[
"Sicherheit / Benutzer"
],
"names":{
"de":"Kinder-Modus",
"en":"Kids mode",
"fr":"Mode enfants",
"it":"Modalità bambini",
"rm":"Modus d’uffants"
},
"note":"eindeutiger Name: «Sicherheit» ist in MoveEye die Gruppe Passwort / Benutzer (security)"
},
"sys/sicherung":{
"sim":"Sicherung",
"mw_sec":"Backup",
"names":{
"de":"Sicherung",
"en":"Backup",
"fr":"Sauvegarde",
"it":"Backup",
"rm":"Copia da segirezza"
},
"note":"gleicher Name wie MoveEye «Sicherung» (Abschnitt Backup, Gruppe Schutz): dort erscheint die Simulator-Sicherung als Eintrag «Simulator» (Teil 639za). Abweichung: im Simulator unter System (Entscheid Elektro 01.11.2026)"
},
"extras/power":{
"sim":"Strom",
"same_as":"power",
"note":"Akku / Solar simulieren - in MoveEye eigene Gruppe «Stromversorgung»"
},
"extras/net":{
"sim":"Netz",
"same_as":"net",
"note":"Netz-Ausfall simulieren - in MoveEye eigene Gruppe «Netz & Zugang»"
}
},
"bar":{
"mode":[
"simple",
"expert"
],
"icons":[
"color",
"plain"
],
"fold":[
"close",
"groups",
"open"
],
"texts":{
"simple":{
"en":"Simple",
"de":"Einfach",
"fr":"Simple",
"it":"Semplice",
"rm":"Simpel"
},
"expert":{
"en":"Expert",
"de":"Experte",
"fr":"Expert",
"it":"Esperto",
"rm":"Expert"
},
"color":{
"en":"Symbols coloured",
"de":"Symbole farbig",
"fr":"Symboles en couleur",
"it":"Simboli a colori",
"rm":"Simbols colurads"
},
"plain":{
"en":"plain",
"de":"schlicht",
"fr":"simples",
"it":"semplici",
"rm":"simpels"
},
"close":{
"en":"Collapse all",
"de":"Alle zuklappen",
"fr":"Tout fermer",
"it":"Chiudi tutto",
"rm":"Serrar tut"
},
"groups":{
"en":"Groups only",
"de":"Nur Gruppen",
"fr":"Ouvrir seulement les groupes",
"it":"Aprire solo i gruppi",
"rm":"Avrir mo las gruppas"
},
"open":{
"en":"Expand all",
"de":"Alle aufklappen",
"fr":"Tout ouvrir",
"it":"Apri tutto",
"rm":"Avrir tut"
}
}
},
"kopf":{
"schmal_ab":"lang",
"schmal_px":760,
"knoepfe":[
{
"id":"help",
"sym":"?",
"tk":"?",
"draw":"help",
"texts":{
"en":"Help",
"de":"Hilfe",
"fr":"Aide",
"it":"Aiuto",
"rm":"Agid"
}
},
{
"id":"sound",
"sym":"🔔",
"tk":"♪",
"draw":"bell",
"texts":{
"en":"Sound",
"de":"Ton",
"fr":"Son",
"it":"Suono",
"rm":"Tun"
}
},
{
"id":"reload",
"sym":"↻",
"tk":"↻",
"draw":"reload",
"texts":{
"en":"Back to Live and reload",
"de":"Zurück zu Live und neu laden",
"fr":"Retour au direct et recharger",
"it":"Torna al live e ricarica",
"rm":"Enavos tar Live e chargiar da nov"
}
},
{
"id":"lang",
"sym":"DE",
"tk":"DE",
"draw":"text",
"texts":{
"en":"Language",
"de":"Sprache",
"fr":"Langue",
"it":"Lingua",
"rm":"Lingua"
}
},
{
"id":"menu",
"sym":"☰",
"tk":"☰",
"draw":"menu",
"texts":{
"en":"Menu",
"de":"Menü",
"fr":"Menu",
"it":"Menu",
"rm":"Menu"
}
},
{
"id":"fs",
"sym":"⛶",
"tk":"⇱",
"draw":"fullscreen",
"texts":{
"en":"Full screen",
"de":"Vollbild",
"fr":"Plein écran",
"it":"Schermo intero",
"rm":"Maletg entir"
}
},
{
"id":"fold",
"sym":"▲",
"tk":"▲",
"draw":"fold",
"texts":{
"en":"Fold the header",
"de":"Kopf einklappen",
"fr":"Replier l’en-tête",
"it":"Comprimi l’intestazione",
"rm":"Zuppentar il chau"
}
},
{
"id":"dev",
"sym":"🛠",
"tk":"⚒",
"draw":"tools",
"nur_besitzer":true,
"texts":{
"en":"Developer",
"de":"Entwickler",
"fr":"Développeur",
"it":"Sviluppatore",
"rm":"Sviluppader"
}
}
],
"menue":{
"head":{
"en":"Header buttons",
"de":"Kopf-Knöpfe",
"fr":"Boutons de l’en-tête",
"it":"Pulsanti dell’intestazione",
"rm":"Buttuns dal chau"
},
"page":{
"en":"This page",
"de":"Diese Seite",
"fr":"Cette page",
"it":"Questa pagina",
"rm":"Questa pagina"
},
"general":{
"en":"General",
"de":"Allgemein",
"fr":"Général",
"it":"Generale",
"rm":"General"
}
},
"listen":[
{
"id":"protect",
"sym":"🛡",
"texts":{
"en":"Protection & detection",
"de":"Schutz & Erkennung",
"fr":"Protection et détection",
"it":"Protezione e rilevamento",
"rm":"Protecziun ed identificaziun"
}
},
{
"id":"camera",
"sym":"📷",
"texts":{
"en":"Camera & recording",
"de":"Kamera & Aufnahme",
"fr":"Caméra et enregistrement",
"it":"Telecamera e registrazione",
"rm":"Camera e registraziun"
}
},
{
"id":"power",
"sym":"🔋",
"texts":{
"en":"Power & battery",
"de":"Strom & Akku",
"fr":"Courant et batterie",
"it":"Corrente e batteria",
"rm":"Current ed accu"
}
},
{
"id":"env",
"sym":"🌦",
"texts":{
"en":"Surroundings",
"de":"Umgebung",
"fr":"Environnement",
"it":"Ambiente",
"rm":"Conturn"
}
},
{
"id":"net",
"sym":"📶",
"texts":{
"en":"Network & access",
"de":"Netz & Zugang",
"fr":"Réseau et accès",
"it":"Rete e accesso",
"rm":"Rait ed access"
}
},
{
"id":"other",
"sym":"⋯",
"texts":{
"en":"Other",
"de":"Sonstiges",
"fr":"Autres",
"it":"Altro",
"rm":"Auter"
}
}
],
"alle":{
"on":{
"en":"all on",
"de":"alle an",
"fr":"tout activer",
"it":"tutti attivi",
"rm":"tut en"
},
"off":{
"en":"all off",
"de":"alle aus",
"fr":"tout désactiver",
"it":"tutti spenti",
"rm":"tut ora"
}
}
},
"more":[
{
"id":"build",
"alias":[
"case"
],
"order":5,
"emoji":"🛠",
"draw":"wrench",
"mw":{
"key":"Build yourself",
"href":"/build",
"names":{
"de":"Bauen",
"en":"Build yourself",
"fr":"Construire",
"it":"Costruire",
"rm":"Construir"
}
},
"sim":{
"key":"Bauen",
"row":"werkstatt",
"names":{
"de":"Bauen",
"en":"Build yourself",
"fr":"Construire",
"it":"Costruire",
"rm":"Construir"
}
},
"reiter":[
"uebersicht",
"teile",
"einkauf",
"drucken",
"montage",
"verkabeln",
"software",
"inbetrieb",
"fehler",
"wartung"
],
"hinweis":"real-bauen (Elektro 01.11.2026): ein Eintrag «Bauen» in beiden, gleiche Reiter in gleicher Reihenfolge (MoveEye /build, Simulator werkstatt.gd); ersetzt «Gehäuse & Bau» (/case leitet weiter) und «Werkstatt» (alias case, Zeile werkstatt bleibt intern)."
},
{
"id":"help",
"order":10,
"emoji":"📖",
"draw":"help",
"mw":{
"key":"Manual",
"href":"/help",
"names":{
"de":"Anleitung",
"en":"Manual",
"fr":"Mode d'emploi",
"it":"Istruzioni",
"rm":"Instrucziuns"
}
},
"sim":{
"key":"Anleitung",
"row":"help",
"names":{
"de":"Anleitung",
"en":"Manual",
"fr":"Mode d'emploi",
"it":"Istruzioni",
"rm":"Instrucziuns"
}
}
},
{
"id":"feedback",
"order":30,
"emoji":"💬",
"draw":"chat",
"mw":{
"key":"Feedback to the developer",
"href":"#m-fb",
"names":{
"de":"Rückmeldung an den Entwickler",
"en":"Feedback to the developer",
"fr":"Retour au développeur",
"it":"Feedback allo sviluppatore",
"rm":"Resposta al sviluppader"
}
},
"sim":{
"key":"Rückmeldung an den Entwickler",
"row":"feedback",
"names":{
"de":"Rückmeldung an den Entwickler",
"en":"Feedback to the developer",
"fr":"Retour au développeur",
"it":"Feedback allo sviluppatore",
"rm":"Resposta al sviluppader"
}
}
},
{
"id":"about",
"order":40,
"emoji":"ℹ",
"draw":"info",
"mw":{
"key":"About MoveEye",
"href":"#m-about",
"names":{
"de":"Über MoveEye",
"en":"About MoveEye",
"fr":"À propos de MoveEye",
"it":"Informazioni su MoveEye",
"rm":"Davart MoveEye"
}
},
"sim":{
"key":"Über den Simulator",
"row":"about",
"names":{
"de":"Über den Simulator",
"en":"About the simulator",
"fr":"À propos du simulateur",
"it":"Informazioni sul simulatore",
"rm":"Davart il simulatur"
}
},
"abweichung":"nennt das eigene Programm (Muster «Über …» gleich); beide zeigen dort das Versions-Paar"
},
{
"id":"werk",
"order":50,
"emoji":"⚠",
"draw":"trash",
"mw":{
"key":"⚠ Reset to factory settings …",
"href":"#g2-sys",
"names":{
"de":"⚠ Auf Werkseinstellungen zurücksetzen …",
"en":"⚠ Reset to factory settings …",
"fr":"⚠ Rétablir les réglages d’usine …",
"it":"⚠ Ripristinare le impostazioni di fabbrica …",
"rm":"⚠ Restaurar ils parameters da fabrica …"
}
},
"sim":{
"key":"⚠ Auf Werkseinstellungen zurücksetzen …",
"row":"werk",
"names":{
"de":"⚠ Auf Werkseinstellungen zurücksetzen …",
"en":"⚠ Reset to factory settings …",
"fr":"⚠ Rétablir les réglages d’usine …",
"it":"⚠ Ripristinare le impostazioni di fabbrica …",
"rm":"⚠ Restaurar ils parameters da fabrica …"
}
}
}
],
"fertig":{
"kind":"order",
"emoji":"🛒",
"draw":"cart",
"standard":"komplett",
"texts":{
"hint":{
"de":"Keine Lust zu basteln? MoveEye gibt es auch fixfertig – Basis, Komplett oder Autark. Anfrage über Feedback.",
"en":"No time for tinkering? MoveEye also comes ready-made – Basic, Complete or Self-sufficient. Request via feedback.",
"fr":"Pas envie de bricoler ? MoveEye existe aussi tout prêt – Base, Complet ou Autonome. Demande via le retour au développeur.",
"it":"Niente voglia di costruire? MoveEye esiste anche già pronto – Base, Completo o Autonomo. Richiesta tramite il feedback.",
"rm":"Nagina luschezza da far sez? MoveEye datti er fin e pront – Basa, Cumplet u Autarc. Dumonda via la resposta al sviluppader."
},
"button":{
"de":"Fertig bestellen (Anfrage)",
"en":"Order ready-made (request)",
"fr":"Commander tout prêt (demande)",
"it":"Ordinare pronto (richiesta)",
"rm":"Empustar pront (dumonda)"
},
"topic":{
"de":"Bestellung fertiges Gerät",
"en":"Order a ready-made device",
"fr":"Commande d’un appareil prêt",
"it":"Ordine di un dispositivo pronto",
"rm":"Empustaziun d’in apparat pront"
},
"price":{
"de":"Preise auf Anfrage",
"en":"Prices on request",
"fr":"Prix sur demande",
"it":"Prezzi su richiesta",
"rm":"Pretschs sin dumonda"
},
"package":{
"de":"Paket",
"en":"Package",
"fr":"Paquet",
"it":"Pacchetto",
"rm":"Pachet"
},
"contact":{
"de":"Kontakt (E-Mail/Telefon)",
"en":"Contact (e-mail/phone)",
"fr":"Contact (e-mail/téléphone)",
"it":"Contatto (e-mail/telefono)",
"rm":"Contact (e-mail/telefon)"
},
"contact_note":{
"de":"Für die Antwort mit dem Angebot. Die Angabe geht nur mit dieser Anfrage weg und steht in keinem Protokoll.",
"en":"For the answer with the offer. It is only sent with this request and is not written to any log.",
"fr":"Pour la réponse avec l’offre. Elle part seulement avec cette demande et n’apparaît dans aucun journal.",
"it":"Per la risposta con l’offerta. Viene inviato solo con questa richiesta e non compare in nessun registro.",
"rm":"Per la resposta cun l’offerta. L’indicaziun vegn tramessa mo cun questa dumonda e n’è en nagin protocol."
},
"contact_needed":{
"de":"Bitte eine Kontaktangabe (E-Mail oder Telefon) eintragen – sonst ist keine Antwort möglich.",
"en":"Please enter a contact (e-mail or phone) – otherwise no answer is possible.",
"fr":"Merci d’indiquer un contact (e-mail ou téléphone) – sinon aucune réponse n’est possible.",
"it":"Inserisci un contatto (e-mail o telefono) – altrimenti non è possibile rispondere.",
"rm":"Endatescha per plaschair in contact (e-mail u telefon) – uschiglio n’è nagina resposta pussaivla."
},
"text":{
"de":"Ich möchte MoveEye fixfertig bestellen: Paket «{paket}».\nAnzahl: 1\nWünsche / Fragen: ",
"en":"I would like to order MoveEye ready-made: package «{paket}».\nQuantity: 1\nWishes / questions: ",
"fr":"Je souhaite commander MoveEye tout prêt : paquet «{paket}».\nQuantité : 1\nSouhaits / questions : ",
"it":"Vorrei ordinare MoveEye già pronto: pacchetto «{paket}».\nQuantità: 1\nDesideri / domande: ",
"rm":"Jau vuless empustar MoveEye fin e pront: pachet «{paket}».\nDumber: 1\nGiavischs / dumondas: "
}
},
"pakete":[
{
"id":"basis",
"names":{
"de":"Basis",
"en":"Basic",
"fr":"Base",
"it":"Base",
"rm":"Basa"
},
"desc":{
"de":"Kopf + Wärmebild",
"en":"Head + thermal camera",
"fr":"Tête + caméra thermique",
"it":"Testa + termocamera",
"rm":"Chau + camera termica"
}
},
{
"id":"komplett",
"names":{
"de":"Komplett",
"en":"Complete",
"fr":"Complet",
"it":"Completo",
"rm":"Cumplet"
},
"desc":{
"de":"mit Weitwinkel, Ton, Sensoren",
"en":"with wide angle, sound, sensors",
"fr":"avec grand angle, son, capteurs",
"it":"con grandangolo, audio, sensori",
"rm":"cun grond angul, tun, sensurs"
}
},
{
"id":"autark",
"names":{
"de":"Autark",
"en":"Self-sufficient",
"fr":"Autonome",
"it":"Autonomo",
"rm":"Autarc"
},
"desc":{
"de":"mit Akku und Ladequelle",
"en":"with battery and charging source",
"fr":"avec batterie et source de recharge",
"it":"con batteria e fonte di ricarica",
"rm":"cun accu e funtauna da chargiar"
}
}
]
},
"more_order":[
"build",
"help",
"feedback",
"about",
"werk"
],
"more_mw_elsewhere":{
"werk":"settings:sys"
},
"more_mw_elsewhere_note":"3.88 (Klar Etappe 1, Besitzer 13.11.2026): in MoveEye stehen «Einrichtung» und «Auf Werkseinstellungen zurücksetzen» unter Einstellungen → System (nicht mehr unter «Mehr»); der Simulator behält «werk» in «Mehr» - Abweichung gemeldet.",
"shared":{
"simple":{
"mw":"CFG ui_simple",
"sim":"ui_simple",
"values":[
true,
false
],
"note":"E1: eine Einfach/Experte-Wahl für alles (MoveEye-Standard, Seiten und Simulator)"
},
"icons":{
"mw":"mw-icons (web_ui)",
"sim":"ui_icons",
"values":[
"color",
"plain"
]
},
"lang":{
"mw":"CFG lang",
"sim":"i18n.gd Wahl",
"values":[
"auto",
"de",
"fr",
"it",
"rm",
"en"
],
"note":"E2: eine Sprache (mw-lang folgt CFG lang)"
},
"motion":{
"mw":"CFG reduce_motion",
"sim":"reduce_motion",
"values":[
"auto",
"on",
"off"
],
"sim_values":{
"auto":"auto",
"on":"an",
"off":"aus"
},
"note":"«Bewegung reduzieren»"
},
"voice":{
"mw":"CFG voice_mode",
"sim":"Stimme.modus()",
"values":[
"on",
"off",
"subtitles"
],
"sim_values":{
"on":"an",
"off":"aus",
"subtitles":"untertitel"
},
"note":"«Stimme»"
},
"tours":{
"mw":"CFG tours_auto",
"sim":"tour_auto",
"values":[
true,
false
],
"note":"Rundgang beim ersten Besuch von selbst"
},
"blinki":{
"mw":"CFG blinki_on",
"sim":"blinki_on",
"values":[
true,
false
],
"note":"Blinki zeigen"
},
"news":{
"mw":"CFG news_popup",
"sim":"news_popup",
"values":[
true,
false
],
"note":"«Neu in …» nach einem Update zeigen"
},
"news_links":{
"mw":"CFG news_links",
"sim":"news_links",
"values":[
"auto",
"on",
"off"
],
"note":"«Links zu Neuerungen» (Entwickler-Bereich): auto = Standard aus «projekt_veroeffentlicht» (false: an, true: aus)"
},
"dev_area":{
"mw":"CFG dev_area",
"sim":"dev_area",
"values":[
true,
false
],
"dir":"mw->sim",
"note":"nur der Besitzer schaltet in MoveEye; das Entwickler-Fenster im Simulator nur damit (und nicht im Kinder- oder Bedienermodus)"
}
},
"sync":{
"field":"ui",
"feature":"ui1",
"keys":[
"simple",
"icons",
"lang",
"motion",
"voice",
"tours",
"blinki",
"news",
"news_links"
],
"rule":"last_wins",
"tie":"mw",
"reconnect":"mw",
"lead_only":true,
"gap_s":3
},
"level":{
"off":{
"col":"#2fd35a",
"names":{
"de":"Aus",
"en":"Off",
"fr":"Désactivé",
"it":"Spento",
"rm":"Deactivà"
}
},
"watch":{
"col":"#ff8a1f",
"names":{
"de":"Wachsam",
"en":"Watchful",
"fr":"Vigilant",
"it":"Vigile",
"rm":"Vigilant"
}
},
"full":{
"col":"#ff2a2a",
"names":{
"de":"Voll",
"en":"Full protection",
"fr":"Protection complète",
"it":"Protezione completa",
"rm":"Protecziun cumpletta"
}
},
"walktest":{
"col":"#3b7bff",
"names":{
"de":"Gehtest",
"en":"Walk test",
"fr":"Test de passage",
"it":"Test di passaggio",
"rm":"Test da passar"
}
},
"arming":{
"names":{
"de":"in",
"en":"in",
"fr":"dans",
"it":"tra",
"rm":"en"
}
}
},
"hint":{
"push":{
"de":"Push (Test-Postfach)",
"en":"Push (test inbox)",
"fr":"Push (boîte de test)",
"it":"Push (casella di prova)",
"rm":"Push (chascha da test)"
},
"push_real":{
"de":"Push",
"en":"Push",
"fr":"Push",
"it":"Push",
"rm":"Push"
},
"same":{
"de":"gleiche Nummer",
"en":"same number",
"fr":"même numéro",
"it":"stesso numero",
"rm":"medem numer"
},
"sim_older":{
"de":"Simulator älter",
"en":"Simulator older",
"fr":"Simulateur plus ancien",
"it":"Simulatore più vecchio",
"rm":"Simulatur pli vegl"
},
"mw_older":{
"de":"MoveEye älter",
"en":"MoveEye older",
"fr":"MoveEye plus ancien",
"it":"MoveEye più vecchio",
"rm":"MoveEye pli vegl"
},
"update_sim":{
"de":"Simulator aktualisieren",
"en":"Update the simulator",
"fr":"Mettre à jour le simulateur",
"it":"Aggiorna il simulatore",
"rm":"Actualisar il simulatur"
},
"update_mw":{
"de":"MoveEye aktualisieren",
"en":"Update MoveEye",
"fr":"Mettre à jour MoveEye",
"it":"Aggiorna MoveEye",
"rm":"Actualisar MoveEye"
},
"locked":{
"de":"MoveEye ist gesperrt (Bedienermodus): nur die Hauptschalter",
"en":"MoveEye is locked (operator mode): only the main switches",
"fr":"MoveEye est verrouillé (mode opérateur) : seulement les interrupteurs principaux",
"it":"MoveEye è bloccato (modalità operatore): solo gli interruttori principali",
"rm":"MoveEye è bloccà (modus d’operatur): mo ils interruptures principals"
},
"unlock":{
"de":"Entsperren (PIN von MoveEye)",
"en":"Unlock (PIN of MoveEye)",
"fr":"Déverrouiller (PIN de MoveEye)",
"it":"Sblocca (PIN di MoveEye)",
"rm":"Debloccar (PIN da MoveEye)"
},
"wrong_pin":{
"de":"falsche PIN",
"en":"wrong PIN",
"fr":"PIN erroné",
"it":"PIN errato",
"rm":"PIN sbaglià"
},
"taken":{
"de":"Ansicht von MoveEye übernommen",
"en":"View taken over from MoveEye",
"fr":"Vue reprise de MoveEye",
"it":"Vista ripresa da MoveEye",
"rm":"Vista surpigliada da MoveEye"
},
"neu_titel":{
"de":"Neu in dieser Version",
"en":"New in this version",
"fr":"Nouveau dans cette version",
"it":"Novità di questa versione",
"rm":"Nov en questa versiun"
},
"neu_gesehen":{
"de":"{a} von {b} gesehen",
"en":"{a} of {b} seen",
"fr":"{a} sur {b} vus",
"it":"{a} di {b} visti",
"rm":"{a} da {b} vis"
},
"neu_klein":{
"de":"Kleines und Korrekturen",
"en":"Small things and fixes",
"fr":"Petites choses et corrections",
"it":"Piccole cose e correzioni",
"rm":"Pitschnas chaussas e correcturas"
},
"neu_ok":{
"de":"OK, alles gesehen",
"en":"OK, all seen",
"fr":"OK, tout vu",
"it":"OK, visto tutto",
"rm":"OK, vis tut"
},
"neu_spaeter":{
"de":"Später",
"en":"Later",
"fr":"Plus tard",
"it":"Più tardi",
"rm":"Pli tard"
},
"neu_link":{
"de":"Zur Funktion ›",
"en":"Go there ›",
"fr":"Y aller ›",
"it":"Vai lì ›",
"rm":"Ir là ›"
},
"neu_in_mw":{
"de":"in MoveEye",
"en":"in MoveEye",
"fr":"dans MoveEye",
"it":"in MoveEye",
"rm":"en MoveEye"
},
"neu_in_sim":{
"de":"im Simulator",
"en":"in the simulator",
"fr":"dans le simulateur",
"it":"nel simulatore",
"rm":"en il simulatur"
},
"neu_links":{
"de":"Links zu Neuerungen",
"en":"Links to what is new",
"fr":"Liens vers les nouveautés",
"it":"Link alle novità",
"rm":"Links a las novitads"
}
},
"neu_punkte":{
"moveeye":{
"5.51.0":{
"keine":"Probe-Version für den Vorlauf",
"klein":{
"de":"Probe-Version, nur für die Tests.",
"en":"Trial version, only for the tests.",
"fr":"Version d’essai, seulement pour les tests.",
"it":"Versione di prova, solo per i test.",
"rm":"Versiun d’emprova, mo per ils tests."
}
},
"5.50.0":{
"punkte":[
{
"id":"kanex",
"ziel":{
"seite":"/"
},
"name":{
"de":"Steuern mit Bluetooth-Controller",
"en":"Control with a Bluetooth controller",
"fr":"Piloter avec une manette Bluetooth",
"it":"Comandare con un controller Bluetooth",
"rm":"Manar cun in controller Bluetooth"
},
"text":{
"de":"MoveEye lässt sich mit einem Bluetooth-Controller wie dem Kanex steuern, am iPhone oder direkt am Pi: Kopf, Foto, Video, Rad für Licht und mehr, ganze Menüs. Menu lang zeigt die Tasten, Menu + B ist der Not-Aus.",
"en":"MoveEye can be controlled with a Bluetooth controller such as the Kanex, on the iPhone or right on the Pi: head, photo, video, a wheel for lights and more, whole menus. Hold Menu to see the buttons, Menu + B is the emergency stop.",
"fr":"MoveEye se pilote avec une manette Bluetooth comme la Kanex, sur l’iPhone ou directement sur le Pi : tête, photo, vidéo, roue pour la lumière et plus, menus entiers. Menu maintenu montre les touches, Menu + B est l’arrêt d’urgence.",
"it":"MoveEye si comanda con un controller Bluetooth come il Kanex, sull’iPhone o direttamente sul Pi: testa, foto, video, ruota per la luce e altro, menu interi. Menu tenuto premuto mostra i tasti, Menu + B è l’arresto d’emergenza.",
"rm":"MoveEye sa lascha manar cun in controller Bluetooth sco il Kanex, vi da l’iPhone u directamain vi dal Pi: chau, foto, video, roda per la glisch e dapli, menus entirs. Tegnair Menu mussa las tastas, Menu + B è il stop d’urgenza."
},
"link":{
"de":"Zur Live-Seite ›",
"en":"To the live page ›",
"fr":"Vers la page live ›",
"it":"Alla pagina live ›",
"rm":"Tar la pagina live ›"
}
}
]
},
"5.49.0":{
"punkte":[
{
"id":"menueseiten",
"ziel":{
"seite":"/settings"
},
"name":{
"de":"Einstellungen kürzer, Livebild daneben",
"en":"Shorter settings, live picture alongside",
"fr":"Réglages plus courts, image en direct à côté",
"it":"Impostazioni più corte, immagine dal vivo accanto",
"rm":"Parameters pli curts, maletg live dasperas"
},
"text":{
"de":"Das Wichtige steht zuoberst, der Rest hat eigene Seiten mit «‹ Zurück». Auf dem Tablet läuft das Livebild daneben mit. Der Kopf kommt nach dem Folgen immer an seinen Platz zurück.",
"en":"The important things are at the top, the rest has its own pages with «‹ Back». On a tablet the live picture runs alongside. After following, the head always returns to its place.",
"fr":"L’essentiel est tout en haut, le reste a ses propres pages avec «‹ Retour». Sur une tablette, l’image en direct reste visible à côté. Après avoir suivi quelqu’un, la tête revient toujours à sa place.",
"it":"Le cose importanti sono in alto, il resto ha pagine proprie con «‹ Indietro». Sul tablet l’immagine dal vivo resta visibile accanto. Dopo aver seguito qualcuno, la testa torna sempre al suo posto.",
"rm":"L’impurtant è sisum, il rest ha atgnas paginas cun «‹ Enavos». Sin il tablet curra il maletg live dasperas. Suenter avair suandà insatgi tuorna il chau adina a ses lieu."
},
"link":{
"de":"Zu den Einstellungen ›",
"en":"To the settings ›",
"fr":"Vers les réglages ›",
"it":"Alle impostazioni ›",
"rm":"Tar ils parameters ›"
}
}
]
},
"5.48.0":{
"punkte":[
{
"id":"simspielen",
"ziel":{
"seite":"/"
},
"name":{
"de":"Spielen auf der Live-Seite, auch mit Controller",
"en":"Playing on the live page, also with a controller",
"fr":"Jouer sur la page live, aussi avec une manette",
"it":"Giocare nella pagina live, anche con un controller",
"rm":"Giugar sin la pagina live, er cun in controller"
},
"text":{
"de":"«Spielen» zeigt alle Spiele und Geschichten des Simulators, das Bild wird gross. Ein Controller geht am Handy, am Tablet oder direkt am Pi. «Über MoveEye» und die Homepage sind nachgeführt.",
"en":"«Play» shows all games and stories of the simulator, and the picture gets big. A controller works on the phone, the tablet or right on the Pi. «About MoveEye» and the homepage are up to date.",
"fr":"«Jouer» montre tous les jeux et histoires du simulateur, et l’image s’agrandit. Une manette marche sur le téléphone, la tablette ou directement sur le Pi. «À propos de MoveEye» et la page d’accueil sont à jour.",
"it":"«Gioca» mostra tutti i giochi e le storie del simulatore e l’immagine diventa grande. Un controller funziona sul telefono, sul tablet o direttamente sul Pi. «Informazioni su MoveEye» e la homepage sono aggiornate.",
"rm":"«Giugar» mussa tut ils gieus e las istorgias dal simulatur ed il maletg vegn grond. In controller va vi dal telefonin, vi dal tablet u directamain vi dal Pi. «Davart MoveEye» e la homepage èn actualisads."
},
"link":{
"de":"Zur Live-Seite ›",
"en":"To the live page ›",
"fr":"Vers la page live ›",
"it":"Alla pagina live ›",
"rm":"Tar la pagina live ›"
}
}
]
},
"5.47.0":{
"punkte":[
{
"id":"simansicht",
"ziel":{
"seite":"/"
},
"name":{
"de":"Live-Seite mit Simulator, einfach und gross",
"en":"Live page with the simulator, simple and big",
"fr":"Page live avec simulateur, simple et grande",
"it":"Pagina live con simulatore, semplice e grande",
"rm":"Pagina live cun simulatur, simpla e gronda"
},
"text":{
"de":"Grosses Bild, quer über den ganzen Schirm, Sticks für Kopf und Mover, «Einstellen» für Szene, Uhrzeit und Wetter. Alles andere unter «Mehr».",
"en":"Big picture, full screen sideways, sticks for head and mover, «Adjust» for scene, time and weather. Everything else under «More».",
"fr":"Grande image, plein écran en largeur, sticks pour la tête et le Mover, «Régler» pour la scène, l’heure et la météo. Le reste sous «Plus».",
"it":"Immagine grande, a tutto schermo in orizzontale, stick per testa e Mover, «Regola» per scena, ora e meteo. Il resto sotto «Altro».",
"rm":"Grond maletg, traversà sin l’entir visur, sticks per chau e Mover, «Regular» per scena, ura ed aura. Il rest sut «Dapli»."
},
"link":{
"de":"Zur Live-Seite ›",
"en":"To the live page ›",
"fr":"Vers la page live ›",
"it":"Alla pagina live ›",
"rm":"Tar la pagina live ›"
}
}
]
},
"5.46.0":{
"punkte":[
{
"id":"pifach",
"ziel":{
"seite":"/settings"
},
"name":{
"de":"Einstellungen am Pi: Fach «Ausgeschaltet»",
"en":"Settings on the Pi: drawer «Switched off»",
"fr":"Réglages sur le Pi : tiroir «Désactivés»",
"it":"Impostazioni sul Pi: cassetto «Spenti»",
"rm":"Parameters sin il Pi: truclet «Deactivads»"
},
"text":{
"de":"Was aus ist, liegt im Fach «Ausgeschaltet», wie auf der Webseite. «Nochmals prüfen» löst keinen Voralarm mehr aus.",
"en":"What is off lies in the drawer «Switched off», like on the web page. «Check again» no longer causes a pre-alarm.",
"fr":"Ce qui est désactivé se trouve dans le tiroir «Désactivés», comme sur la page web. La nouvelle vérification du feu ne déclenche plus de pré-alarme.",
"it":"Ciò che è spento sta nel cassetto «Spenti», come sulla pagina web. Il nuovo controllo del fuoco non causa più un preallarme.",
"rm":"Tge ch’è deactivà è en il truclet «Deactivads», sco sin la pagina web. La nova controlla dal fieu na chaschuna nagin prealarm pli."
},
"link":{
"de":"Zu den Einstellungen ›",
"en":"To the settings ›",
"fr":"Vers les réglages ›",
"it":"Alle impostazioni ›",
"rm":"Tar ils parameters ›"
}
},
{
"id":"spurlosleiter",
"ziel":{
"seite":"/party"
},
"name":{
"de":"Spurlos: Das iPad führt durch das Spiel",
"en":"Without a Trace: the iPad leads the game",
"fr":"Sans laisser de trace : l’iPad guide la partie",
"it":"Senza traccia: l’iPad guida il gioco",
"rm":"Senza fastiz: l’iPad maina tras il gieu"
},
"text":{
"de":"«Dieses Gerät führt das Spiel» antippen, Handys scannen, Laterne Funzel erklärt alles, auf Wunsch mit Stimme. In der Spielecke einmal «Installieren / aktualisieren» antippen.",
"en":"Tap «Dieses Gerät führt das Spiel», scan with the phones, the lantern Funzel explains everything, with a voice if you like (in German). In the game corner, tap «Install / update» once.",
"fr":"Toucher «Dieses Gerät führt das Spiel», scanner avec les téléphones, la lanterne Funzel explique tout, avec voix si l’on veut (en allemand). Dans le coin jeux, toucher une fois «Installer / mettre à jour».",
"it":"Toccare «Dieses Gerät führt das Spiel», scansionare con i telefoni, la lanterna Funzel spiega tutto, se si vuole anche a voce (in tedesco). Nell’angolo giochi toccare una volta «Installa / aggiorna».",
"rm":"Tutgar «Dieses Gerät führt das Spiel», scannar cun ils telefonins, la latern Funzel explitgescha tut, sin giavisch cun vusch (en tudestg). En il chantun da gieus tutgar ina giada «Installar / actualisar»."
},
"link":{
"de":"Zur Spielecke ›",
"en":"To the game corner ›",
"fr":"Vers le coin jeux ›",
"it":"All’angolo giochi ›",
"rm":"Tar il chantun da gieus ›"
}
}
]
},
"5.45.0":{
"punkte":[
{
"id":"menueaus",
"ziel":{
"seite":"/settings"
},
"name":{
"de":"Einstellungen aufgeräumt: Fach «Ausgeschaltet»",
"en":"Settings tidied up: drawer «Switched off»",
"fr":"Réglages rangés : tiroir «Désactivés»",
"it":"Impostazioni in ordine: cassetto «Spenti»",
"rm":"Parameters en urden: truclet «Deactivads»"
},
"text":{
"de":"Was aus ist, liegt zuunterst in jeder Gruppe, auch bei «Schutz». Antippen zeigt alles. Grün läuft, gelb fehlt noch etwas, grau ist aus.",
"en":"What is off lies at the bottom of each group, also under «Protection». A tap shows it all. Green is running, yellow still needs something, grey is off.",
"fr":"Ce qui est désactivé se trouve en bas de chaque groupe, aussi sous «Protection». Un toucher montre tout. Vert : ça tourne, jaune : il manque quelque chose, gris : désactivé.",
"it":"Ciò che è spento sta in fondo a ogni gruppo, anche in «Protezione». Un tocco mostra tutto. Verde: in funzione, giallo: manca qualcosa, grigio: spento.",
"rm":"Tge ch’è deactivà è giudim en mintga gruppa, er tar «Protecziun». In tutg mussa tut. Verd funcziunescha, mellen manca anc insatge, grisch è deactivà."
},
"link":{
"de":"Zu den Einstellungen ›",
"en":"To the settings ›",
"fr":"Vers les réglages ›",
"it":"Alle impostazioni ›",
"rm":"Tar ils parameters ›"
}
}
],
"klein":{
"de":"Fenster von ausgeschalteten Themen sind kurz, deine Werte bleiben. Wärmebild, Regen/Wind/Nacht und Status-/Lade-LED sind je eine Zeile.",
"en":"Windows of topics that are off are short, your values stay. Thermal image, rain/wind/night and status/charge LED are one row each.",
"fr":"Les fenêtres des thèmes désactivés sont courtes, tes valeurs restent. Image thermique, pluie/vent/nuit et LED d’état/de charge forment une ligne chacune.",
"it":"Le finestre dei temi spenti sono brevi, i tuoi valori restano. Immagine termica, pioggia/vento/notte e LED di stato/carica sono una riga ciascuno.",
"rm":"Las fanestras da temas deactivads èn curtas, tias valurs restan. Maletg termic, plievgia/vent/notg e LED da status/chargiar èn mintgamai ina lingia."
}
},
"5.44.0":{
"punkte":[
{
"id":"spurlospad",
"ziel":{
"seite":"/party"
},
"name":{
"de":"Spurlos: das iPad zeigt den QR-Code",
"en":"Without a Trace: the iPad shows the QR code",
"fr":"Sans laisser de trace : l’iPad montre le code QR",
"it":"Senza traccia: l’iPad mostra il codice QR",
"rm":"Senza fastiz: l’iPad mussa il code QR"
},
"text":{
"de":"Am iPad «Raum als Monitor öffnen» tippen, die Handys scannen und wählen Agent oder Jäger. In der Spielecke einmal «Installieren / aktualisieren» antippen.",
"en":"On the iPad tap «Raum als Monitor öffnen», the phones scan and choose agent or hunter. In the game corner, tap «Install / update» once.",
"fr":"Sur l’iPad, toucher «Raum als Monitor öffnen», les téléphones scannent et choisissent agent ou chasseur. Dans le coin jeux, toucher une fois «Installer / mettre à jour».",
"it":"Sull’iPad toccare «Raum als Monitor öffnen», i telefoni scansionano e scelgono agente o cacciatore. Nell’angolo giochi toccare una volta «Installa / aggiorna».",
"rm":"Sin l’iPad tutgar «Raum als Monitor öffnen», ils telefonins scannan e tschernan agent u chatschader. En il chantun da gieus tutgar ina giada «Installar / actualisar»."
},
"link":{
"de":"Zur Spielecke ›",
"en":"To the game corner ›",
"fr":"Vers le coin jeux ›",
"it":"All’angolo giochi ›",
"rm":"Tar il chantun da gieus ›"
}
}
]
},
"5.43.0":{
"punkte":[
{
"id":"spurlos",
"ziel":{
"seite":"/party"
},
"name":{
"de":"Neues Spiel «Spurlos»",
"en":"New game «Without a Trace»",
"fr":"Nouveau jeu «Sans laisser de trace»",
"it":"Nuovo gioco «Senza traccia»",
"rm":"Nov gieu «Senza fastiz»"
},
"text":{
"de":"Ein Agent flieht, drei Jäger suchen ihn: allein oder mit bis zu 4 Handys. In der Spielecke einmal «Installieren / aktualisieren» antippen.",
"en":"One agent flees, three hunters look for them: alone or with up to 4 phones. In the game corner, tap «Install / update» once.",
"fr":"Un agent fuit, trois chasseurs le cherchent : seul ou avec jusqu’à 4 téléphones. Dans le coin jeux, toucher une fois «Installer / mettre à jour».",
"it":"Un agente fugge, tre cacciatori lo cercano: da soli o con fino a 4 telefoni. Nell’angolo giochi toccare una volta «Installa / aggiorna».",
"rm":"In agent fugia, trais chatschaders al tschertgan: sulet u cun fin a 4 telefonins. En il chantun da gieus tutgar ina giada «Installar / actualisar»."
},
"link":{
"de":"Zur Spielecke ›",
"en":"To the game corner ›",
"fr":"Vers le coin jeux ›",
"it":"All’angolo giochi ›",
"rm":"Tar il chantun da gieus ›"
}
}
]
},
"5.42.0":{
"punkte":[
{
"id":"ansichtfenster",
"ziel":{
"seite":"/settings",
"einstellung":"anzeige_url"
},
"name":{
"de":"Eigene Ansicht im kleinen Fenster",
"en":"Your own view in a small window",
"fr":"Ta vue dans une petite fenêtre",
"it":"La tua vista in una piccola finestra",
"rm":"Tia vista en ina pitschna fanestra"
},
"text":{
"de":"3× aufs Logo tippen öffnet sie unten auf der Seite, auch ohne Internet. MoveEye läuft dahinter weiter, ein Alarm liegt immer darüber.",
"en":"3 taps on the logo open it at the bottom of the page, also without internet. MoveEye keeps running behind it, an alarm always lies on top.",
"fr":"3 touchers sur le logo l’ouvrent en bas de la page, même sans internet. MoveEye continue derrière, une alarme est toujours au-dessus.",
"it":"3 tocchi sul logo la aprono in basso nella pagina, anche senza internet. MoveEye continua dietro, un allarme sta sempre sopra.",
"rm":"3 smatgs sin il logo l’avran giudim sin la pagina, er senza internet. MoveEye curra vinavant davostiers, in alarm è adina survart."
},
"link":{
"de":"Ansicht hinterlegen ›",
"en":"Store a view ›",
"fr":"Déposer une vue ›",
"it":"Depositare una vista ›",
"rm":"Deponer ina vista ›"
}
}
]
},
"5.41.0":{
"punkte":[
{
"id":"pulsueberall",
"ziel":{
"seite":"/help#live"
},
"name":{
"de":"Puls auf jeder Seite",
"en":"Pulse on every page",
"fr":"Le pouls sur chaque page",
"it":"Il battito su ogni pagina",
"rm":"Il puls sin mintga pagina"
},
"text":{
"de":"Die grüne Pulslinie oben links schlägt jetzt auch bei «Mehr», «Verlauf», «Kameras» und allen anderen Seiten mit Kopfzeile.",
"en":"The pulse under the version number now also beats on «More», «History», «Cameras» and all other pages with the header.",
"fr":"Le pouls sous le numéro de version bat maintenant aussi sur «Plus», «Historique», «Caméras» et toutes les autres pages avec l’en-tête.",
"it":"Il battito sotto il numero di versione ora c’è anche in «Altro», «Cronologia», «Telecamere» e in tutte le altre pagine con l’intestazione.",
"rm":"Il puls sut il numer da versiun batta ussa er tar «Dapli», «Cronologia», «Cameras» e tut las autras paginas cun chau-pagina."
},
"link":{
"de":"Zur Erklärung ›",
"en":"To the explanation ›",
"fr":"Vers l’explication ›",
"it":"Alla spiegazione ›",
"rm":"Tar la declaraziun ›"
}
}
]
},
"5.40.0":{
"punkte":[
{
"id":"puls",
"ziel":{
"seite":"/help#live"
},
"name":{
"de":"Puls unter der Versionsnummer",
"en":"Pulse under the version number",
"fr":"Pouls sous le numéro de version",
"it":"Battito sotto il numero di versione",
"rm":"Puls sut il numer da versiun"
},
"text":{
"de":"Er schlägt grün, solange neue Daten vom Pi kommen. Orange heisst seit 3 s nichts Neues, rot seit 8 s, mit den Sekunden. LIVE macht mit.",
"en":"It beats green while new data arrives from the Pi. Orange means nothing new for 3 s, red for 8 s, with the seconds. LIVE joins in.",
"fr":"Il bat en vert tant que de nouvelles données arrivent du Pi. Orange: rien de nouveau depuis 3 s, rouge: depuis 8 s, avec les secondes. LIVE suit.",
"it":"Batte in verde finché arrivano nuovi dati dal Pi. Arancione: niente di nuovo da 3 s, rosso: da 8 s, con i secondi. Anche LIVE lo segue.",
"rm":"El batta verd uschè ditg che novas datas arrivan dal Pi. Oransch: nagut nov dapi 3 s, cotschen: dapi 8 s, cun las secundas. Er LIVE fa quai."
},
"link":{
"de":"Zur Erklärung ›",
"en":"To the explanation ›",
"fr":"Vers l’explication ›",
"it":"Alla spiegazione ›",
"rm":"Tar la declaraziun ›"
}
}
]
},
"5.39.0":{
"punkte":[
{
"id":"meldungen",
"ziel":{
"seite":"/protect",
"anker":"sec:Notifications"
},
"name":{
"de":"Alarm kommt auch bei schwachem Netz an",
"en":"Alarms arrive on a weak network too",
"fr":"L’alarme arrive aussi avec un réseau faible",
"it":"L’allarme arriva anche con rete debole",
"rm":"L’alarm arriva era cun rait flaivla"
},
"text":{
"de":"Zuerst mit Bild, sonst sofort als Text. Strom- und Akku-Meldungen warten, bis das Netz da ist.",
"en":"First with a picture, otherwise at once as text. Power and battery messages wait until the network is there.",
"fr":"D’abord avec image, sinon tout de suite en texte. Les messages de courant et de batterie attendent que le réseau soit là.",
"it":"Prima con immagine, altrimenti subito come testo. I messaggi su corrente e batteria aspettano che ci sia la rete.",
"rm":"L’emprim cun maletg, uschiglio immediat sco text. Ils messadis da current ed accu spetgan fin che la rait è qua."
},
"link":{
"de":"Zu den Push-Nachrichten ›",
"en":"To the push messages ›",
"fr":"Vers les messages push ›",
"it":"Ai messaggi push ›",
"rm":"Tar ils messadis da push ›"
}
},
{
"id":"stromweg",
"ziel":{
"seite":"/settings?health=1"
},
"name":{
"de":"Nach einem Stromunterbruch ist alles wieder wie vorher",
"en":"After a power cut everything is as before",
"fr":"Après une coupure de courant, tout est comme avant",
"it":"Dopo un’interruzione di corrente tutto è come prima",
"rm":"Suenter in’interrupziun dal current è tut sco avant"
},
"text":{
"de":"MoveEye startet von selbst mit deinen Einstellungen, auch mit voller Speicherkarte. Dein Handy zeigt, von wann bis wann es aus war.",
"en":"MoveEye starts by itself with your settings, even with a full memory card. Your phone shows from when to when it was off.",
"fr":"MoveEye démarre tout seul avec tes réglages, même si la carte mémoire est pleine. Ton portable indique de quand à quand il était éteint.",
"it":"MoveEye si avvia da solo con le tue impostazioni, anche con la scheda di memoria piena. Il cellulare mostra da quando a quando era spento.",
"rm":"MoveEye s’avvia da sez cun tes parameters, era cun ina carta da memoria plaina. Tes telefonin mussa, da cura fin cura ch’el era stizzà."
},
"link":{
"de":"Zum Selbstcheck ›",
"en":"To the self-check ›",
"fr":"Vers l’autodiagnostic ›",
"it":"All’autodiagnosi ›",
"rm":"Tar l’autocontroll ›"
}
},
{
"id":"letztenacht",
"ziel":{
"seite":"/lastnight"
},
"name":{
"de":"Neue Seite «Letzte Nacht»",
"en":"New page «Last night»",
"fr":"Nouvelle page «La nuit dernière»",
"it":"Nuova pagina «La notte scorsa»",
"rm":"Nova pagina «La notg passada»"
},
"text":{
"de":"Was war, in einem Satz und mit Bild. «Verlauf» beginnt jetzt damit, Aufnahmen und der Rest sind einen Tipp weiter.",
"en":"What happened, in one sentence and with a picture. «History» now starts with it; recordings and the rest are one tap further.",
"fr":"Ce qui s’est passé, en une phrase et avec une image. «Historique» commence désormais par là ; les enregistrements et le reste sont à un toucher.",
"it":"Che cosa è successo, in una frase e con un’immagine. «Cronologia» ora comincia da qui; registrazioni e il resto sono a un tocco.",
"rm":"Tge ch’è capità, en ina frasa e cun maletg. «Cronologia» cumenza ussa cun quai; registraziuns ed il rest èn in tutg pli lunsch."
},
"link":{
"de":"Zur letzten Nacht ›",
"en":"To last night ›",
"fr":"Vers la nuit dernière ›",
"it":"Alla notte scorsa ›",
"rm":"Tar la notg passada ›"
}
},
{
"id":"akkureicht",
"ziel":{
"seite":"/settings?akku=1"
},
"name":{
"de":"«Akku reicht bis …»",
"en":"«Battery lasts until …»",
"fr":"«La batterie tient jusqu’à …»",
"it":"«La batteria dura fino a …»",
"rm":"«L’accu tegna fin …»"
},
"text":{
"de":"Tippe auf die Akku-Anzeige: Du siehst, ob der Akku bis Sonnenaufgang reicht und wie er länger hält.",
"en":"Tap the battery display: you see whether the battery lasts until sunrise and how to make it last longer.",
"fr":"Touche l’affichage de la batterie : tu vois si elle tient jusqu’au lever du soleil et comment la faire durer plus longtemps.",
"it":"Tocca l’indicatore della batteria: vedi se dura fino all’alba e come farla durare di più.",
"rm":"Tutga l’indicaziun da l’accu: ti vesas sch’el tanscha fin la levada dal sulegl e co ch’el tegna pli ditg."
},
"link":{
"de":"Zum Akku ›",
"en":"To the battery ›",
"fr":"Vers la batterie ›",
"it":"Alla batteria ›",
"rm":"Tar l’accu ›"
}
},
{
"id":"verbindung",
"ziel":{
"seite":"/settings/verbindung"
},
"name":{
"de":"Neue Seite «Verbindung»",
"en":"New page «Connection»",
"fr":"Nouvelle page «Connexion»",
"it":"Nuova pagina «Connessione»",
"rm":"Nova pagina «Connexiun»"
},
"text":{
"de":"WLAN, Handy-Hotspot und eigenes WLAN auf einer Seite. Vor jedem Wechsel sagt MoveEye, wie du danach wieder hineinkommst.",
"en":"Wi-Fi, phone hotspot and own Wi-Fi on one page. Before every change MoveEye tells you how to get in again.",
"fr":"Wi-Fi, point d’accès du portable et propre Wi-Fi sur une page. Avant chaque changement, MoveEye dit comment revenir.",
"it":"Wi-Fi, hotspot del cellulare e Wi-Fi proprio in una pagina. Prima di ogni cambio MoveEye dice come rientrare.",
"rm":"WLAN, hotspot dal telefonin ed agen WLAN sin ina pagina. Avant mintga midada di MoveEye, co che ti vegns puspè en."
},
"link":{
"de":"Zur Verbindung ›",
"en":"To the connection ›",
"fr":"Vers la connexion ›",
"it":"Alla connessione ›",
"rm":"Tar la connexiun ›"
}
},
{
"id":"buerostatus",
"ziel":{
"einstellung":"buero_status_on"
},
"name":{
"de":"Status fürs Büro mit letztem Alarm",
"en":"Status for the office with the last alarm",
"fr":"État pour le bureau avec la dernière alarme",
"it":"Stato per l’ufficio con l’ultimo allarme",
"rm":"Stadi per il biro cun l’ultim alarm"
},
"text":{
"de":"Dazu Stufe, Anzahl Probleme, freier Speicher, Strom und seit wann MoveEye läuft.",
"en":"Plus level, number of problems, free storage, power and since when MoveEye has been running.",
"fr":"Avec aussi le niveau, le nombre de problèmes, la mémoire libre, l’alimentation et depuis quand MoveEye fonctionne.",
"it":"Inoltre livello, numero di problemi, memoria libera, alimentazione e da quando MoveEye è attivo.",
"rm":"Latiers nivel, dumber da problems, memoria libra, alimentaziun e dapi cura che MoveEye funcziunescha."
},
"link":{
"de":"Zum Schalter ›",
"en":"To the switch ›",
"fr":"Vers l’interrupteur ›",
"it":"All’interruttore ›",
"rm":"Tar l’interruptur ›"
}
}
],
"klein":{
"de":"Ist der Stromverbrauch noch nicht gemessen, zeigt die Akku-Anzeige «geschätzt» statt Stunden.",
"en":"While the power use is not measured yet, the battery display shows «estimated» instead of hours.",
"fr":"Tant que la consommation n’est pas mesurée, l’affichage de la batterie indique «estimé» au lieu d’heures.",
"it":"Finché il consumo non è misurato, l’indicatore della batteria mostra «stimato» invece delle ore.",
"rm":"Uschè ditg ch’il consum n’è betg mesirà, mussa l’indicaziun da l’accu «stimà» empè d’uras."
}
},
"5.38.0":{
"punkte":[
{
"id":"nachtstart",
"ziel":{
"seite":"/protect?nachtstart=1"
},
"name":{
"de":"«Heute Nacht bewachen» mit Feuer und Wetter",
"en":"«Guard tonight» with fire and weather",
"fr":"«Surveiller cette nuit» avec feu et météo",
"it":"«Sorvegliare stanotte» con fuoco e meteo",
"rm":"«Survegliar questa notg» cun fieu ed aura"
},
"text":{
"de":"Ein Tipp: Der Schutz startet sofort, dazu siehst du, ob das Feuer aus ist und wie die Nacht wird. Warnung bei Regen, Frost und starken Böen.",
"en":"One tap: the protection starts at once, and you see whether the fire is out and what the night will be like. Warning for rain, frost and strong gusts.",
"fr":"Un toucher : la protection démarre tout de suite, et tu vois si le feu est éteint et comment sera la nuit. Avertissement pour pluie, gel et fortes rafales.",
"it":"Un tocco: la protezione parte subito e vedi se il fuoco è spento e come sarà la notte. Avviso per pioggia, gelo e forti raffiche.",
"rm":"In tutg: la protecziun cumenza immediat, e ti vesas sch’il fieu è stizzà e co che la notg vegn. Avertiment per plievgia, schelira e fermas buffadas."
},
"link":{
"de":"Zum Schutz ›",
"en":"To the protection ›",
"fr":"Vers la protection ›",
"it":"Alla protezione ›",
"rm":"Tar la protecziun ›"
}
}
],
"klein":{
"de":"Was für die Nacht noch fehlt, ist nach dem Antippen jetzt wieder sichtbar.",
"en":"What is still missing for the night is visible again after the tap.",
"fr":"Ce qui manque encore pour la nuit est de nouveau visible après le toucher.",
"it":"Ciò che manca ancora per la notte è di nuovo visibile dopo il tocco.",
"rm":"Tge che manca anc per la notg è puspè visibel suenter il tutg."
}
},
"5.37.0":{
"punkte":[
{
"id":"kachelnfenster",
"ziel":{
"seite":"/settings?stil=1"
},
"name":{
"de":"Kacheln auch im Fenster am Pi",
"en":"Tiles in the window on the Pi too",
"fr":"Tuiles aussi dans la fenêtre du Pi",
"it":"Riquadri anche nella finestra sul Pi",
"rm":"Quadrels era en la fanestra dal Pi"
},
"text":{
"de":"«Einstellungen» und «Mehr» als grosse Felder. «Einstellungen» lässt sich im Fenster jetzt mit dem Finger rollen.",
"en":"«Settings» and «More» as large fields. In the window you can now scroll «Settings» with your finger.",
"fr":"«Réglages» et «Plus» en grands champs. Dans la fenêtre, «Réglages» défile maintenant avec le doigt.",
"it":"«Impostazioni» e «Altro» come grandi campi. Nella finestra «Impostazioni» ora scorre con il dito.",
"rm":"«Parameters» e «Dapli» sco gronds champs. En la fanestra pon ins ussa rullar «Parameters» cun il det."
},
"link":{
"de":"Stil wählen ›",
"en":"Choose the style ›",
"fr":"Choisir le style ›",
"it":"Scegliere lo stile ›",
"rm":"Tscherner il stil ›"
}
}
],
"klein":{
"de":"QR-Knöpfe in den Einstellungen sind immer da. Hast du schon getippt oder gescrollt, kommt dieses Fenster erst auf der nächsten Hauptseite.",
"en":"The QR buttons in the settings are always there. If you have already tapped or scrolled, this window comes on the next main page.",
"fr":"Les boutons QR des réglages sont toujours là. Si tu as déjà touché ou fait défiler la page, cette fenêtre vient sur la prochaine page principale.",
"it":"I pulsanti QR nelle impostazioni ci sono sempre. Se hai già toccato o fatto scorrere la pagina, questa finestra appare nella prossima pagina principale.",
"rm":"Ils buttuns QR en ils parameters èn adina qua. Sche ti has gia tutgà u rullà, vegn questa fanestra pir sin la proxima pagina principala."
}
},
"5.36.0":{
"punkte":[
{
"id":"kachelnseiten",
"ziel":{
"seite":"/settings?stil=1"
},
"name":{
"de":"«Kacheln» auch auf den Unterseiten",
"en":"«Tiles» on the sub-pages too",
"fr":"«Tuiles» aussi sur les sous-pages",
"it":"«Riquadri» anche nelle sottopagine",
"rm":"«Quadrels» er sin las sutpaginas"
},
"text":{
"de":"Rucksack, Wetter, Radio, Almanach, Bauen und weitere Seiten im gleichen Look. Gästeseite und Spiele bleiben, wie sie sind.",
"en":"Backpack, weather, radio, almanac, building and more pages in the same look. The guest page and the games stay as they are.",
"fr":"Sac à dos, météo, radio, almanach, construction et d’autres pages dans le même style. La page des invités et les jeux ne changent pas.",
"it":"Zaino, meteo, radio, almanacco, costruzione e altre pagine nello stesso stile. La pagina degli ospiti e i giochi restano uguali.",
"rm":"Satgados, aura, radio, almanac, construir ed autras paginas en il medem stil. La pagina per giasts ed ils gieus restan sco els èn."
},
"link":{
"de":"Stil wählen ›",
"en":"Choose the style ›",
"fr":"Choisir le style ›",
"it":"Scegliere lo stile ›",
"rm":"Tscherner il stil ›"
}
}
]
},
"5.35.0":{
"punkte":[
{
"id":"kacheln",
"ziel":{
"seite":"/settings?stil=1"
},
"name":{
"de":"Neuer Stil «Kacheln»",
"en":"New style «Tiles»",
"fr":"Nouveau style «Tuiles»",
"it":"Nuovo stile «Riquadri»",
"rm":"Nov stil «Quadrels»"
},
"text":{
"de":"Die Hauptmenüs als grosse runde Felder mit Linien-Symbolen. «Einstellungen» bleibt eine Liste. «Apple» heisst neu «Liste».",
"en":"The main menus as large round fields with line symbols. «Settings» stays a list. «Apple» is now called «List».",
"fr":"Les menus principaux en grands champs arrondis avec symboles au trait. «Réglages» reste une liste. «Apple» s’appelle désormais «Liste».",
"it":"I menu principali come grandi campi arrotondati con simboli al tratto. «Impostazioni» resta un elenco. «Apple» ora si chiama «Elenco».",
"rm":"Ils menus principals sco gronds champs radunds cun simbols da lingias. «Parameters» resta ina glista. «Apple» ha ussa num «Glista»."
},
"link":{
"de":"Stil wählen ›",
"en":"Choose the style ›",
"fr":"Choisir le style ›",
"it":"Scegliere lo stile ›",
"rm":"Tscherner il stil ›"
}
}
],
"klein":{
"de":"Akku X1206: Ist die Stromquelle nicht lesbar, steht «Netz oder Akku? Unklar». Sinkt der Akku, gilt er als auf Akku.",
"en":"Battery X1206: if the power source cannot be read, it says «Mains or battery? Unclear». If the battery falls, it counts as on battery.",
"fr":"Batterie X1206 : si la source de courant n’est pas lisible, «Secteur ou batterie ? Pas clair» s’affiche. Si elle baisse, elle compte comme sur batterie.",
"it":"Batteria X1206: se la fonte di corrente non è leggibile, appare «Rete o batteria? Non chiaro». Se scende, vale come a batteria.",
"rm":"Accu X1206: sche la funtauna da current n’è betg legibla, stat «Rait u accu? Betg cler». Sch’el sbassa, vala el sco sin accu."
}
},
"5.34.0":{
"punkte":[
{
"id":"guthaben",
"ziel":{
"einstellung":"buero_status_on"
},
"name":{
"de":"Claude-Guthaben im Büro-Status",
"en":"Claude credit in the office status",
"fr":"Crédit Claude dans l’état du bureau",
"it":"Credito Claude nello stato dell’ufficio",
"rm":"Credit da Claude en il stadi dal biro"
},
"text":{
"de":"Zeigt mit einem Monatsbudget den Rest in Prozent, nie Beträge.",
"en":"With a monthly budget: what is left in percent, never amounts.",
"fr":"Budget mensuel : le reste en pour cent, jamais de montants.",
"it":"Con un budget mensile: il resto in percento, mai importi.",
"rm":"Cun in budget mensil: il rest en pertschient, mai imports."
},
"link":{
"de":"Zum Schalter ›",
"en":"To the switch ›",
"fr":"Vers l’interrupteur ›",
"it":"All’interruttore ›",
"rm":"Tar l’interruptur ›"
}
},
{
"id":"verschollen",
"ziel":{
"seite":"/party"
},
"name":{
"de":"Verschollen im Bergtal: neue Aufgaben",
"en":"Verschollen im Bergtal: new tasks",
"fr":"Verschollen im Bergtal : nouvelles épreuves",
"it":"Verschollen im Bergtal: nuove prove",
"rm":"Verschollen im Bergtal: novas incumbensas"
},
"text":{
"de":"Blinkzeichen, Wegwahl, Kletterstelle. In der Spielecke einmal «Installieren / aktualisieren» antippen.",
"en":"Light signals, choice of way, climbing. In the game corner, tap «Install / update» once.",
"fr":"Signaux lumineux, choix du chemin, escalade. Dans le coin jeux, toucher une fois «Installer / mettre à jour».",
"it":"Segnali luminosi, scelta della via, arrampicata. Nell’angolo giochi toccare una volta «Installa / aggiorna».",
"rm":"Segnals da glisch, tscherna da la via, raiver. En il chantun da gieus tutgar ina giada «Installar / actualisar»."
},
"link":{
"de":"Zur Spielecke ›",
"en":"To the game corner ›",
"fr":"Vers le coin jeux ›",
"it":"All’angolo giochi ›",
"rm":"Tar il chantun da gieus ›"
}
},
{
"id":"neufenster",
"ziel":{
"einstellung":"news_popup"
},
"name":{
"de":"«Neu in dieser Version» auf jeder Hauptseite",
"en":"«New in this version» on every main page",
"fr":"«Nouveau dans cette version» sur chaque page principale",
"it":"«Novità di questa versione» su ogni pagina principale",
"rm":"«Nov en questa versiun» sin mintga pagina principala"
},
"text":{
"de":"Auch bei der Rückkehr in die offene App. «Später» gilt, bis du die App ganz neu startest.",
"en":"Also when you return to the open app. «Later» counts until you fully restart the app.",
"fr":"Aussi au retour dans l’app ouverte. «Plus tard» vaut jusqu’au redémarrage complet de l’app.",
"it":"Anche tornando nell’app aperta. «Più tardi» vale fino al riavvio completo dell’app.",
"rm":"Era cun returnar en l’app averta. «Pli tard» vala fin che ti avras l’app dal tut da nov."
},
"link":{
"de":"Zum Schalter ›",
"en":"To the switch ›",
"fr":"Vers l’interrupteur ›",
"it":"All’interruttore ›",
"rm":"Tar l’interruptur ›"
}
}
],
"klein":{
"de":"Homepage «Testen»: Ein Fenster lässt sich ganz zuschieben und läuft weiter.",
"en":"Homepage «Test»: a window can be slid shut completely and keeps running.",
"fr":"Page «Tester» : une fenêtre se ferme entièrement et continue.",
"it":"Homepage «Prova»: una finestra si può chiudere del tutto e continua a funzionare.",
"rm":"Pagina d’entrada «Empruvar»: ina fanestra po vegnir serrada dal tut e va vinavant."
}
},
"5.33.0":{
"punkte":[
{
"id":"buero",
"ziel":{
"einstellung":"buero_status_on"
},
"name":{
"de":"Status fürs Büro ablegen",
"en":"Store the status for the office",
"fr":"Déposer l’état pour le bureau",
"it":"Salvare lo stato per l’ufficio",
"rm":"Deponer il stadi per il biro"
},
"text":{
"de":"MoveEye legt seinen Zustand als kleine Datei auf dem Gerät ab. Ab Werk aus, ohne Standort, Bilder und Namen.",
"en":"MoveEye stores its state as a small file on the device. Off by default, without location, pictures or names.",
"fr":"MoveEye dépose son état dans un petit fichier sur l’appareil. Désactivé d’usine, sans lieu, images ni noms.",
"it":"MoveEye salva il suo stato in un piccolo file sul dispositivo. Disattivato di fabbrica, senza posizione, immagini e nomi.",
"rm":"MoveEye depona ses stadi sco pitschna datoteca sin l’apparat. Ora da fabrica, senza lieu, maletgs e nums."
},
"link":{
"de":"Zum Schalter ›",
"en":"To the switch ›",
"fr":"Vers l’interrupteur ›",
"it":"All’interruttore ›",
"rm":"Tar l’interruptur ›"
}
}
],
"klein":{
"de":"Im Fenster am Pi steht «Adresse der Anzeige» jetzt auch in der Ansicht «Einfach». Die Programmdatei ist kleiner geworden, am Bedienen ändert sich dadurch nichts.",
"en":"In the window on the Pi, «Display address» is now also in the «Simple» view. The program file has become smaller; nothing changes in how you use it.",
"fr":"Dans la fenêtre du Pi, l’adresse de l’affichage se trouve maintenant aussi dans la vue « Simple ». Le fichier du programme est plus petit ; rien ne change à l’utilisation.",
"it":"Nella finestra sul Pi, l’indirizzo della pagina si trova ora anche nella vista «Semplice». Il file del programma è più piccolo; nell’uso non cambia nulla.",
"rm":"En la fanestra dal Pi è l’adressa da l’indicaziun ussa era en la vista «Simpel». La datoteca dal program è pli pitschna; en il diever na mida nagut."
}
},
"5.32.0":{
"keine":"betrifft nur die Homepage auf dem Webspace, nicht das Gerät",
"klein":{
"de":"Homepage (falls du sie auf deinem Webspace nutzt): Der neue Knopf «Testen» öffnet Simulator und MoveEye in einem Fenster. Am Gerät selbst ändert sich nichts.",
"en":"Homepage (if you use it on your web space): the new button «Test» opens the simulator and MoveEye in one window. Nothing changes on the device itself.",
"fr":"Page d’accueil (si tu l’utilises sur ton hébergement) : le nouveau bouton « Tester » ouvre le simulateur et MoveEye dans une fenêtre. Rien ne change sur l’appareil lui-même.",
"it":"Homepage (se la usi sul tuo spazio web): il nuovo pulsante «Prova» apre il simulatore e MoveEye in una finestra. Sul dispositivo stesso non cambia nulla.",
"rm":"Pagina d’entrada (sche ti la dovras sin tes webspace): Il nov buttun «Empruvar» avra il simulatur e MoveEye en ina fanestra. Vi da l’apparat sez na mida nagut."
}
},
"5.31.0":{
"punkte":[
{
"id":"tresor",
"ziel":{
"seite":"/tausch/tresor"
},
"name":{
"de":"Tresor im Digitalen Rucksack",
"en":"Vault in the digital backpack",
"fr":"Coffre-fort dans le sac à dos numérique",
"it":"Cassaforte nello zaino digitale",
"rm":"Tresor en il satgados digital"
},
"text":{
"de":"Dokumente, Fotos, Notizen und Zugangsdaten verschlüsselt ablegen. Öffnet nur mit dem Passwort oder dem Notfall-Papier.",
"en":"Keep documents, photos, notes and logins encrypted. Opens only with the password or the emergency paper.",
"fr":"Garder documents, photos, notes et accès chiffrés. S’ouvre seulement avec le mot de passe ou le papier d’urgence.",
"it":"Conservare documenti, foto, note e accessi in modo cifrato. Si apre solo con la password o il foglio d’emergenza.",
"rm":"Tegnair documents, fotos, notizias ed access criptads. S’avra mo cun il pled-clav u il palpiri d’urgenza."
},
"link":{
"de":"Zum Tresor ›",
"en":"To the vault ›",
"fr":"Vers le coffre-fort ›",
"it":"Alla cassaforte ›",
"rm":"Tar il tresor ›"
}
}
],
"klein":{
"de":"Im Tresor: «MoveEye sichern» legt alle Einstellungen mit WLAN-Passwörtern verschlüsselt ab. Nach 5 Minuten ohne Tun schliesst er von selbst.",
"en":"In the vault: «Back up MoveEye» stores all settings with Wi-Fi passwords encrypted. It closes by itself after 5 minutes without doing anything.",
"fr":"Dans le coffre-fort : « Sauvegarder MoveEye » garde tous les réglages avec les mots de passe Wi-Fi, chiffrés. Il se ferme tout seul après 5 minutes sans activité.",
"it":"Nella cassaforte: «Salvare MoveEye» conserva tutte le impostazioni con le password Wi-Fi in modo cifrato. Si chiude da sola dopo 5 minuti senza attività.",
"rm":"En il tresor: «Segirar MoveEye» tegna tut las configuraziuns cun ils pleds-clav da WLAN en moda criptada. El sa serra sez suenter 5 minutas senza activitad."
}
},
"5.30.0":{
"punkte":[
{
"id":"anzeige",
"ziel":{
"einstellung":"anzeige_url"
},
"name":{
"de":"Deine Anzeige mit 3× Tippen",
"en":"Your display page with 3 taps",
"fr":"Ton affichage en 3 touchers",
"it":"La tua pagina con 3 tocchi",
"rm":"Tia pagina cun 3 smatgs"
},
"text":{
"de":"3× schnell aufs MoveEye-Logo oben links tippen öffnet deine eigene Webseite. Zuerst die Adresse eintragen.",
"en":"Tap the MoveEye logo at the top left 3 times quickly to open your own web page. Enter the address first.",
"fr":"Toucher 3 fois rapidement le logo MoveEye en haut à gauche ouvre ta propre page web. Saisir d’abord l’adresse.",
"it":"Toccare 3 volte velocemente il logo MoveEye in alto a sinistra apre la tua pagina web. Prima inserire l’indirizzo.",
"rm":"Smatgar 3 giadas svelt sin il logo da MoveEye sura a sanestra avra tia atgna pagina web. L’emprim endatar l’adressa."
},
"link":{
"de":"Adresse eintragen ›",
"en":"Enter the address ›",
"fr":"Saisir l’adresse ›",
"it":"Inserire l’indirizzo ›",
"rm":"Endatar l’adressa ›"
}
}
],
"klein":{
"de":"Spielen: Bei «Die Karte des Grossvaters» gibt es «Neu beginnen» nicht mehr, wie im Simulator. Das Kapitel wählst du über «Im Simulator öffnen». Ganz durchgespielt beginnt «Starten» wieder bei Kapitel 1. Nach dem Laden der Höhendaten stimmt die Anzeige sofort.",
"en":"Play area: «Grandfather’s map» no longer has «Start over», as in the simulator. Choose the chapter via «Open in the simulator». Once played through, «Start» begins again at chapter 1. After loading the height data the display is right at once.",
"fr":"Jouer : « La carte du grand-père » n’a plus « Recommencer », comme dans le simulateur. Choisir le chapitre via « Ouvrir dans le simulateur ». Une fois terminée, « Démarrer » reprend au chapitre 1. Après le chargement des altitudes, l’affichage est tout de suite juste.",
"it":"Giocare: «La mappa del nonno» non ha più «Ricomincia», come nel simulatore. Il capitolo si sceglie con «Apri nel simulatore». Una volta finita, «Avvia» ricomincia dal capitolo 1. Dopo il caricamento delle altitudini l’indicazione è subito giusta.",
"rm":"Giugar: «La charta dal tat» n’ha betg pli «Cumenzar da nov», sco en il simulatur. Il chapitel tschernas ti cun «Avrir en il simulatur». Suenter la fin cumenza «Cumenzar» puspè tar il chapitel 1. Suenter chargiar las autezzas è l’indicaziun immediat gista."
}
},
"5.29.0":{
"punkte":[
{
"id":"umsehen",
"ziel":{
"seite":"/karte?welt=ch&umsehen=1"
},
"name":{
"de":"Umsehen mit dem Handy",
"en":"Look around with the phone",
"fr":"Regarder autour avec le téléphone",
"it":"Guardarsi intorno con il telefono",
"rm":"Guardar enturn cun il telefonin"
},
"text":{
"de":"Auf der 3D-Karte «Umsehen» tippen, dann das Handy drehen und neigen: Gipfel, Kompass, Sonne und Mond.",
"en":"Tap “Look around” on the 3D map, then turn and tilt the phone: peaks, compass, sun and moon.",
"fr":"Toucher « Regarder autour » sur la carte 3D, puis tourner et incliner le téléphone : sommets, boussole, soleil et lune.",
"it":"Toccare «Guardarsi intorno» sulla mappa 3D, poi girare e inclinare il telefono: cime, bussola, sole e luna.",
"rm":"Tutgar «Guardar enturn» sin la charta 3D, lura volver ed inclinar il telefonin: pizs, busla, sulegl e glina."
},
"link":{
"de":"Zur Karte ›",
"en":"To the map ›",
"fr":"Vers la carte ›",
"it":"Alla mappa ›",
"rm":"Tar la charta ›"
}
}
],
"klein":{
"de":"Korrekturen: Der Handy-Hotspot wird nach dem Einschalten sofort gesucht, Links zu Einstellungen gehen auch bei viel Last auf, «Schweiz | Bergtal» gilt pro Browser, die Vorschläge im Bergtal bleiben nie leer.",
"en":"Fixes: the phone hotspot is searched right after switching on, links to settings also open under heavy load, “Switzerland | Bergtal” is kept per browser, the suggestions in the Bergtal never stay empty.",
"fr":"Corrections : le point d’accès du téléphone est cherché dès l’allumage, les liens vers les réglages s’ouvrent même en forte charge, « Suisse | Bergtal » vaut par navigateur, les propositions du Bergtal ne restent jamais vides.",
"it":"Correzioni: l’hotspot del telefono viene cercato subito dopo l’accensione, i link alle impostazioni si aprono anche sotto carico, «Svizzera | Bergtal» vale per browser, le proposte del Bergtal non restano mai vuote.",
"rm":"Correcturas: il hotspot dal telefonin vegn tschertgà directamain suenter l’envidar, colliaziuns tar configuraziuns s’avran era cun blera chargia, «Svizra | Bergtal» vala per navigatur, las propostas dal Bergtal na restan mai vidas."
}
},
"5.28.0":{
"punkte":[
{
"id":"streifen",
"ziel":{
"seite":"/?vo=1"
},
"name":{
"de":"Tasten neben dem Live-Bild",
"en":"Buttons beside the live picture",
"fr":"Touches à côté de l’image en direct",
"it":"Tasti accanto all’immagine dal vivo",
"rm":"Tastas sper il maletg live"
},
"text":{
"de":"Im Vollbild stehen Uhrzeit, Akku und Radio neben dem Bild. ＋ fügt mehr hinzu, lange drücken ordnet.",
"en":"In full screen the time, battery and radio stand beside the picture. ＋ adds more, hold to arrange.",
"fr":"En plein écran, l’heure, la batterie et la radio sont à côté de l’image. ＋ en ajoute, un appui long les range.",
"it":"A schermo intero ora, batteria e radio stanno accanto all’immagine. ＋ ne aggiunge altri, tenere premuto li ordina.",
"rm":"En l’entir visur stattan ura, accu e radio sper il maletg. ＋ agiunta dapli, smatgar ditg ordinescha."
},
"link":{
"de":"Zum Vollbild ›",
"en":"To full screen ›",
"fr":"Vers le plein écran ›",
"it":"A schermo intero ›",
"rm":"Tar l’entir visur ›"
}
}
]
},
"5.27.0":{
"punkte":[
{
"id":"tour",
"ziel":{
"seite":"/karte?touren=1"
},
"name":{
"de":"Tour abspielen",
"en":"Play the tour",
"fr":"Lire la randonnée",
"it":"Riproduci l’escursione",
"rm":"Far ir la tura"
},
"text":{
"de":"Touren auf der 3D-Karte abspielen: Tour antippen, dann ▶ Tour abspielen.",
"en":"Play tours on the 3D map: tap a tour, then ▶ Play the tour.",
"fr":"Lire les randonnées sur la carte 3D : touche une randonnée, puis ▶ Lire la randonnée.",
"it":"Riproduci le escursioni sulla mappa 3D: tocca un’escursione, poi ▶ Riproduci l’escursione.",
"rm":"Far ir turas sin la charta 3D: tutga ina tura, lura ▶ Far ir la tura."
},
"link":{
"de":"Zur Karte ›",
"en":"To the map ›",
"fr":"Vers la carte ›",
"it":"Alla mappa ›",
"rm":"Tar la charta ›"
}
}
],
"klein":{
"de":"Dieses Fenster führt jetzt mit einem Tipp direkt zur Neuerung und merkt sich, was du gesehen hast.",
"en":"This window now takes you straight to what is new with one tap and remembers what you have seen.",
"fr":"Cette fenêtre mène maintenant d’un geste à la nouveauté et retient ce que tu as vu.",
"it":"Questa finestra ora porta con un tocco alla novità e ricorda ciò che hai visto.",
"rm":"Questa fanestra maina ussa cun in tutg directamain a la novitad e sa regorda da quai che ti has vis."
}
},
"5.26.0":{
"punkte":[
{
"id":"hoehe",
"ziel":{
"seite":"/karte"
},
"name":{
"de":"Karte «Höhe»",
"en":"Map «Height»",
"fr":"Carte «Altitude»",
"it":"Mappa «Quota»",
"rm":"Charta «Autezza»"
},
"text":{
"de":"Farben zeigen, wie hoch das Gelände liegt. Antippen zeigt die genaue Höhe.",
"en":"Colours show how high the ground is. A tap shows the exact height.",
"fr":"Les couleurs montrent l’altitude du terrain. Un toucher donne l’altitude exacte.",
"it":"I colori mostrano l’altezza del terreno. Un tocco mostra la quota esatta.",
"rm":"Colurs mussan l’autezza dal terren. In tutg mussa l’autezza exacta."
},
"link":{
"de":"Zur Karte ›",
"en":"To the map ›",
"fr":"Vers la carte ›",
"it":"Alla mappa ›",
"rm":"Tar la charta ›"
}
},
{
"id":"ebenen",
"ziel":{
"seite":"/karte"
},
"name":{
"de":"Ein Knopf für alle Karten",
"en":"One button for all maps",
"fr":"Un bouton pour toutes les cartes",
"it":"Un pulsante per tutte le mappe",
"rm":"In buttun per tut las chartas"
},
"text":{
"de":"Oben links auf der Karte: Standard, Topo, Höhe, swisstopo, 2D oder 3D.",
"en":"Top left on the map: Standard, Topo, Height, swisstopo, 2D or 3D.",
"fr":"En haut à gauche sur la carte : Standard, Topo, Altitude, swisstopo, 2D ou 3D.",
"it":"In alto a sinistra sulla mappa: Standard, Topo, Quota, swisstopo, 2D o 3D.",
"rm":"Sura a sanestra sin la charta: Standard, Topo, Autezza, swisstopo, 2D u 3D."
},
"link":{
"de":"Zur Karte ›",
"en":"To the map ›",
"fr":"Vers la carte ›",
"it":"Alla mappa ›",
"rm":"Tar la charta ›"
}
}
],
"klein":{
"de":"«Setzen» (Zelt, Velo, Feuerstelle …) liegt unter der Karte. Das Protokoll zeigt zuerst die neusten Zeilen. QR-Karten werden schneller gelesen. Eine geschlossene Gruppe in den Einstellungen geht nicht mehr von selbst auf.",
"en":"«Set» (tent, bike, fireplace …) is below the map. The log shows the newest lines first. QR cards are read faster. A closed group in the settings no longer opens by itself.",
"fr":"«Placer» (tente, vélo, foyer …) se trouve sous la carte. Le journal montre d’abord les lignes les plus récentes. Les cartes QR sont lues plus vite. Un groupe fermé dans les réglages ne s’ouvre plus tout seul.",
"it":"«Posa» (tenda, bici, focolare …) è sotto la mappa. Il registro mostra prima le righe più recenti. Le carte QR vengono lette più in fretta. Un gruppo chiuso nelle impostazioni non si apre più da solo.",
"rm":"«Metter» (tenda, velo, fueraj …) è sut la charta. Il protocol mussa l’emprim las lingias las pli novas. Cartas QR vegnan legidas pli svelt. Ina gruppa serrada en ils parameters na s’avra betg pli da sasez."
}
},
"5.25.0":{
"punkte":[
{
"id":"seiten",
"ziel":{
"seite":"/more"
},
"name":{
"de":"Unterseiten neu gestaltet",
"en":"Redesigned pages",
"fr":"Pages redessinées",
"it":"Pagine ridisegnate",
"rm":"Paginas cun nov design"
},
"text":{
"de":"Grosse Kacheln und klare Zeilen. Seltenes klappt erst beim Antippen auf.",
"en":"Large tiles and clear rows. Rarely used things open only with a tap.",
"fr":"De grandes tuiles et des lignes claires. Le reste ne s’ouvre qu’en touchant.",
"it":"Riquadri grandi e righe chiare. Ciò che serve di rado si apre solo con un tocco.",
"rm":"Grondas plattas e lingias cleras. Quai ch’ins dovra darar s’avra pir cun in tutg."
},
"link":{
"de":"Zu «Mehr» ›",
"en":"To «More» ›",
"fr":"Vers «Plus» ›",
"it":"A «Altro» ›",
"rm":"Tar «Dapli» ›"
}
},
{
"id":"spielecke",
"ziel":{
"seite":"/party"
},
"name":{
"de":"Spielecke mit Suche",
"en":"Game corner with search",
"fr":"Coin jeux avec recherche",
"it":"Angolo giochi con ricerca",
"rm":"Chantun da gieus cun tschertga"
},
"text":{
"de":"Spiele suchen oder nach Gruppe wählen.",
"en":"Search games or choose by group.",
"fr":"Chercher un jeu ou choisir par groupe.",
"it":"Cercare i giochi o sceglierli per gruppo.",
"rm":"Tschertgar gieus u tscherner tenor gruppa."
},
"link":{
"de":"Zur Spielecke ›",
"en":"To the game corner ›",
"fr":"Vers le coin jeux ›",
"it":"All’angolo giochi ›",
"rm":"Tar il chantun da gieus ›"
}
}
],
"klein":{
"de":"Ein Tipp auf einen QR-Code zeigt ihn gross. Der Not-Aus der Servos steht immer zuoberst. Homepage: Knopf «Kapitel 7».",
"en":"A tap on a QR code shows it large. The emergency stop of the servos is always at the top. Homepage: button «Chapter 7».",
"fr":"Un toucher sur un code QR l’agrandit. L’arrêt d’urgence des servos est toujours tout en haut. Page d’accueil : bouton «Chapitre 7».",
"it":"Un tocco su un codice QR lo ingrandisce. L’arresto d’emergenza dei servo è sempre in cima. Homepage: pulsante «Capitolo 7».",
"rm":"In tutg sin in code QR al mussa grond. Il stop d’urgenza dals servos è adina sisum. Homepage: buttun «Chapitel 7»."
}
},
"5.24.0":{
"punkte":[
{
"id":"blatt",
"ziel":{
"seite":"/?blatt=1"
},
"name":{
"de":"Blatt-Scanner",
"en":"Sheet scanner",
"fr":"Scanner de feuilles",
"it":"Scanner di fogli",
"rm":"Scanner da fegls"
},
"text":{
"de":"Ein Blatt vor die Kamera halten: Foto, ausgeschnitten und gerade gerechnet.",
"en":"Hold a sheet in front of the camera: photo, cut out and straightened.",
"fr":"Tenir une feuille devant la caméra : photo, découpée et redressée.",
"it":"Tenere un foglio davanti alla telecamera: foto, ritagliata e raddrizzata.",
"rm":"Tegnair in fegl davant la camera: foto, tagliada or e drizzada."
},
"link":{
"de":"Zum Blatt-Scanner ›",
"en":"To the sheet scanner ›",
"fr":"Vers le scanner ›",
"it":"Allo scanner ›",
"rm":"Tar il scanner ›"
}
},
{
"id":"versteck",
"ziel":{
"seite":"/tausch/versteck"
},
"name":{
"de":"Verstecktes im Kanal",
"en":"Hidden in the channel",
"fr":"Caché dans le canal",
"it":"Nascosto nel canale",
"rm":"Zuppà en il chanal"
},
"text":{
"de":"Neu aufgebaut: fünf Kanäle in Gruppen, Seltenes unter «Mehr».",
"en":"Rebuilt: five channels in groups, rarely used things under «More».",
"fr":"Reconstruit : cinq canaux en groupes, le reste sous «Plus».",
"it":"Rifatto: cinque canali in gruppi, il resto sotto «Altro».",
"rm":"Construì da nov: tschintg chanals en gruppas, il rest sut «Dapli»."
},
"link":{
"de":"Zum Versteck ›",
"en":"Go there ›",
"fr":"Y aller ›",
"it":"Vai lì ›",
"rm":"Ir là ›"
}
}
],
"klein":{
"de":"19 Spiele laufen auf der eigenen Homepage (Einstellungen › System & Updates › Entwickler › Homepage). Spielesammlung: «Racer» entfernt, Hextris behält die Punkte. Der Upload-Schlüssel der Homepage lässt sich wieder setzen.",
"en":"19 games run on your own homepage (Settings › System & updates › Developer › Homepage). Game collection: «Racer» removed, Hextris keeps the score. The upload key of the homepage can be set again.",
"fr":"19 jeux tournent sur ta propre page d’accueil (Réglages › Système › Développeur › Homepage). Collection de jeux : «Racer» retiré, Hextris garde les points. La clé d’envoi de la page peut de nouveau être définie.",
"it":"19 giochi girano sulla tua homepage (Impostazioni › Sistema › Sviluppatore › Homepage). Raccolta di giochi: «Racer» rimosso, Hextris conserva i punti. La chiave di caricamento della homepage si può di nuovo impostare.",
"rm":"19 gieus van sin l’atgna homepage (Parameters › Sistem › Sviluppader › Homepage). Collecziun da gieus: «Racer» allontanà, Hextris tegna ils puncts. La clav da chargiar si da la homepage po puspè vegnir messa."
}
}
},
"sim":{
"3.130.0":{
"punkte":[
{
"id":"fenster",
"ziel":{
"sim_einstellung":"news_popup"
},
"name":{
"de":"Neuerungen mit Link",
"en":"News with a link",
"fr":"Nouveautés avec lien",
"it":"Novità con link",
"rm":"Novitads cun link"
},
"text":{
"de":"Eine Zeile antippen öffnet die richtige Stelle. Ob das Fenster kommt, stellst du unter «Updates» ein.",
"en":"Tapping a row opens the right place. Whether this window appears is set under «Updates».",
"fr":"Toucher une ligne ouvre le bon endroit. L’affichage de cette fenêtre se règle sous «Mises à jour».",
"it":"Toccando una riga si apre il punto giusto. Se questa finestra compare, si imposta in «Aggiornamenti».",
"rm":"Tutgar ina lingia avra il dretg lieu. Sche questa fanestra cumpara, tschernas ti sut «Actualisaziuns»."
},
"link":{
"de":"Zu den Updates ›",
"en":"To the updates ›",
"fr":"Vers les mises à jour ›",
"it":"Agli aggiornamenti ›",
"rm":"Tar las actualisaziuns ›"
}
},
{
"id":"stick",
"ziel":{
"sim_einstellung":"pad_inv_y"
},
"name":{
"de":"Rechter Stick überall gleich",
"en":"Right stick the same everywhere",
"fr":"Stick droit partout pareil",
"it":"Stick destro uguale ovunque",
"rm":"Stick dretg dapertut tuttina"
},
"text":{
"de":"Stick hoch heisst Blick hoch, jetzt auch in der Karte des Grossvaters. Umkehren geht mit «Y umkehren».",
"en":"Stick up means view up, now also in Grandfather’s map. To invert it, use «Invert Y».",
"fr":"Stick en haut, vue en haut, maintenant aussi dans La carte du grand-père. Pour inverser : «Inverser Y».",
"it":"Stick su significa vista su, ora anche ne La mappa del nonno. Per invertire: «Invertire Y».",
"rm":"Stick si vul dir vista si, ussa era en La charta dal tat. Per invertir: «Invertir Y»."
},
"link":{
"de":"Zur Einstellung ›",
"en":"To the setting ›",
"fr":"Vers le réglage ›",
"it":"All’impostazione ›",
"rm":"Tar l’opziun ›"
}
}
],
"klein":{
"de":"Es ist immer nur ein grosses Fenster offen, das vorherige schliesst von selbst.",
"en":"Only one large window is open at a time, the previous one closes by itself.",
"fr":"Une seule grande fenêtre est ouverte à la fois, la précédente se ferme toute seule.",
"it":"È aperta sempre una sola finestra grande, la precedente si chiude da sola.",
"rm":"I è adina averta mo ina gronda fanestra, la precedenta sa serra da sasez."
}
},
"3.129.0":{
"keine":"nur Verbesserungen zu 3.128.0 und eine Korrektur",
"klein":{
"de":"Figur gestalten: «Regler» und «Farben» sind zugeklappt, die Seite ist auf dem Handy kürzer. Deine eigene Figur als Enkel hat keinen Bart. Kapitel 2: Die Leiter reicht bis zur Oberkante der Wand.",
"en":"Design the figure: «Sliders» and «Colours» are folded, the page is shorter on the phone. Your own figure as the grandson has no beard. Chapter 2: the ladder reaches the top of the wall.",
"fr":"Créer le personnage : «Curseurs» et «Couleurs» sont repliés, la page est plus courte sur le téléphone. Ton propre personnage en petit-fils n’a pas de barbe. Chapitre 2 : l’échelle atteint le haut de la paroi.",
"it":"Crea il personaggio: «Cursori» e «Colori» sono chiusi, la pagina è più corta sul telefono. Il tuo personaggio come nipote non ha la barba. Capitolo 2: la scala arriva fino al bordo superiore della parete.",
"rm":"Crear la figura: «Reguladers» e «Colurs» èn serrads, la pagina è pli curta sin il telefonin. Tia atgna figura sco abiadi n’ha betg barba. Chapitel 2: la stgala tanscha fin sisum la paraid."
}
},
"3.128.0":{
"punkte":[
{
"id":"figur",
"ziel":{
"sim_aktion":{
"action":"explore",
"frei":true,
"gestalten":true
}
},
"name":{
"de":"Neue Spielfigur",
"en":"New figure",
"fr":"Nouveau personnage",
"it":"Nuovo personaggio",
"rm":"Nova figura"
},
"text":{
"de":"Gesicht, Haare, Hut und Kleider selbst gestalten. Die Figur spielt auch in der Geschichte mit.",
"en":"Design face, hair, hat and clothes yourself. The figure also plays in the story.",
"fr":"Choisir le visage, les cheveux, le chapeau et les habits. Le personnage joue aussi dans l’histoire.",
"it":"Scegliere viso, capelli, cappello e vestiti. Il personaggio partecipa anche alla storia.",
"rm":"Tscherner fatscha, chavels, chapè e vestgids. La figura gioga era en l’istorgia."
},
"link":{
"de":"Zur Figur ›",
"en":"To the figure ›",
"fr":"Vers le personnage ›",
"it":"Al personaggio ›",
"rm":"Tar la figura ›"
}
}
],
"klein":{
"de":"Maggies Knurren kommt von ihr selbst. «Hängst du fest?» erscheint bei langen Rätseln später.",
"en":"Maggie’s growl comes from Maggie herself. «Are you stuck?» appears later in long puzzles.",
"fr":"Le grognement de Maggie vient d’elle-même. L’aide «bloqué ?» apparaît plus tard dans les longues énigmes.",
"it":"Il ringhio di Maggie viene da lei stessa. L’aiuto «sei bloccato?» compare più tardi negli enigmi lunghi.",
"rm":"Il grugnim da Maggie vegn dad ella sezza. L’agid «es ti bloccà?» cumpara pli tard en ils lungs legns."
}
},
"3.127.0":{
"punkte":[
{
"id":"kapitel7",
"ziel":{
"sim_aktion":{
"action":"kit",
"do":"grossvater"
}
},
"name":{
"de":"Kapitel 7: Das Tal der drei Steine",
"en":"Chapter 7: The valley of the three stones",
"fr":"Chapitre 7 : La vallée des trois pierres",
"it":"Capitolo 7: La valle delle tre pietre",
"rm":"Chapitel 7: La val dals trais craps"
},
"text":{
"de":"«Die Karte des Grossvaters» geht weiter, mit Lia und Maggie durch ein enges, grünes Tal.",
"en":"«Grandfather’s map» goes on, with Lia and Maggie through a narrow, green valley.",
"fr":"«La carte du grand-père» continue, avec Lia et Maggie dans une vallée étroite et verte.",
"it":"«La mappa del nonno» continua, con Lia e Maggie in una valle stretta e verde.",
"rm":"«La charta dal tat» va vinavant, cun Lia e Maggie tras ina val stretga e verda."
},
"link":{
"de":"Zur Kapitelwahl ›",
"en":"To the chapters ›",
"fr":"Vers les chapitres ›",
"it":"Ai capitoli ›",
"rm":"Tar ils chapitels ›"
}
}
],
"klein":{
"de":"Maggies Bellen kommt in allen Kapiteln von ihr selbst und ist besser zu hören.",
"en":"Maggie’s barking comes from Maggie herself in every chapter and is easier to hear.",
"fr":"Dans tous les chapitres, l’aboiement de Maggie vient d’elle-même et s’entend mieux.",
"it":"In tutti i capitoli l’abbaiare di Maggie viene da lei stessa e si sente meglio.",
"rm":"En tut ils chapitels vegn il giappar da Maggie dad ella sezza ed è pli bain d’udir."
}
},
"3.126.0":{
"punkte":[
{
"id":"quad",
"ziel":{
"sim_aktion":{
"action":"roboter",
"do":"open",
"variante":"q4"
}
},
"name":{
"de":"Quad und Mover neu",
"en":"Quad and Mover renewed",
"fr":"Quad et Mover renouvelés",
"it":"Quad e Mover rinnovati",
"rm":"Quad e Mover renovads"
},
"text":{
"de":"Neues Aussehen. Mit dem Controller lenkt der linke Stick, R2 gibt Gas, L2 bremst.",
"en":"New look. With the controller the left stick steers, R2 accelerates, L2 brakes.",
"fr":"Nouvelle apparence. À la manette, le stick gauche dirige, R2 accélère, L2 freine.",
"it":"Nuovo aspetto. Con il controller la levetta sinistra sterza, R2 accelera, L2 frena.",
"rm":"Nova cumparsa. Cun il controller maina il stick sanester, R2 dat gas, L2 frena."
},
"link":{
"de":"Zum Labor ›",
"en":"To the lab ›",
"fr":"Vers le labo ›",
"it":"Al laboratorio ›",
"rm":"Tar il labor ›"
}
}
],
"klein":{
"de":"Geheime Höhle: Der Roboter lässt sich am PC wieder mit Tasten und Controller steuern.",
"en":"Secret cave: on the PC the robot can be steered with keys and controller again.",
"fr":"Grotte secrète : sur PC, le robot se pilote de nouveau au clavier et à la manette.",
"it":"Grotta segreta: sul PC il robot si guida di nuovo con tasti e controller.",
"rm":"Tauna secreta: al PC sa lascha il robot puspè manar cun tastas e controller."
}
}
}
},
"neu_ziele":{
"3.40.0":{
"seite":"/build",
"sim_aktion":{
"action":"werkstatt",
"do":"open"
}
},
"3.39.0":{
"anker":"sec:Device & help",
"sim_menue":"System/Gerät & Hilfe"
},
"3.38.0":{
"einstellung":"backup_type",
"sim_menue":"System/Sicherung"
},
"3.37.0":{
"sim_einstellung":"foto_tex"
},
"3.36.0":{
"sim_einstellung":"fig_mensch_load"
},
"3.34.0":{
"seite":"/case",
"sim_aktion":{
"action":"werkstatt",
"do":"open"
}
},
"3.33.0":{
"seite":"/hilfe/fehler",
"sim_aktion":{
"action":"mehr",
"do":"open",
"id":"diag"
}
},
"3.30.0":{
"einstellung":"dev_area"
},
"3.27.0":{
"einstellung":"update_mode",
"sim_einstellung":"update_mode"
}
},
"subs":{
"follow":{
"order":10,
"names":{
"de":"Nachführen",
"en":"Following",
"fr":"Suivi",
"it":"Inseguimento",
"rm":"Suandar"
},
"keys":[
"track_*",
"manual_hold"
]
},
"servotype":{
"order":15,
"names":{
"de":"Servo-Typ",
"en":"Servo type",
"fr":"Type de servo",
"it":"Tipo di servo",
"rm":"Tip da servo"
},
"keys":[
"pan_servo_type",
"tilt_servo_type",
"pan_servo_deg",
"pan_servo_min_us",
"pan_servo_max_us",
"tilt_servo_deg",
"tilt_servo_min_us",
"tilt_servo_max_us"
]
},
"limits":{
"order":20,
"names":{
"de":"Grenzen & Richtung",
"en":"Limits & direction",
"fr":"Limites et sens",
"it":"Limiti e direzione",
"rm":"Limits e direcziun"
},
"keys":[
"invert_pan",
"invert_tilt",
"pan_servo_range",
"pan_limit",
"tilt_limit",
"cont_set_mid",
"cont_dps"
]
},
"ovcam":{
"order":30,
"names":{
"de":"Übersichtskamera",
"en":"Overview camera",
"fr":"Caméra d’ensemble",
"it":"Telecamera panoramica",
"rm":"Camera da survista"
},
"keys":[
"kopf_ov*"
]
},
"park":{
"order":40,
"names":{
"de":"Ruhe & Rückkehr",
"en":"Rest & return",
"fr":"Repos et retour",
"it":"Riposo e ritorno",
"rm":"Pausa e return"
},
"keys":[
"kopf_return*",
"kopf_park*",
"kopf_home_point",
"kopf_night_*"
]
},
"aimodel":{
"order":50,
"names":{
"de":"KI-Modell",
"en":"AI model",
"fr":"Modèle IA",
"it":"Modello IA",
"rm":"Model IA"
},
"keys":[
"ai_model",
"ai_own_url",
"ai_own_auto"
]
},
"species":{
"order":60,
"names":{
"de":"Tierart",
"en":"Species",
"fr":"Espèce",
"it":"Specie",
"rm":"Spezia"
},
"keys":[
"species_*"
]
},
"display":{
"order":70,
"names":{
"de":"Anzeige",
"en":"Display",
"fr":"Affichage",
"it":"Visualizzazione",
"rm":"Visualisaziun"
},
"keys":[
"highlight_red",
"show_tracks",
"show_mask",
"show_hud",
"show_zones"
]
},
"align":{
"order":80,
"names":{
"de":"Ausrichtung",
"en":"Alignment",
"fr":"Alignement",
"it":"Allineamento",
"rm":"Orientaziun"
},
"keys":[
"thermal_mirror",
"thermal_zoom",
"thermal_dx",
"thermal_dy",
"thermal_rotate"
]
},
"thresh":{
"order":90,
"names":{
"de":"Schwellen",
"en":"Thresholds",
"fr":"Seuils",
"it":"Soglie",
"rm":"Limitas"
},
"keys":[
"thermal_hot",
"thermal_hot_pct",
"thermal_delta",
"thermal_min_area"
]
},
"lighttimes":{
"order":100,
"names":{
"de":"Zeiten",
"en":"Times",
"fr":"Durées",
"it":"Tempi",
"rm":"Temps"
},
"keys":[
"light_hold",
"light_max_min",
"light_pause_min",
"light_alarm_s",
"light_motion_s"
]
},
"voice":{
"order":110,
"names":{
"de":"Stimme (Piper)",
"en":"Voice (Piper)",
"fr":"Voix (Piper)",
"it":"Voce (Piper)",
"rm":"Vusch (Piper)"
},
"keys":[
"voice_mode",
"tts_*"
],
"sim":[
"stimme_modus"
]
},
"colours":{
"order":120,
"names":{
"de":"Farben",
"en":"Colours",
"fr":"Couleurs",
"it":"Colori",
"rm":"Colurs"
},
"keys":[
"led_col_*",
"cled_col_*"
]
},
"signals":{
"order":130,
"names":{
"de":"Signale",
"en":"Signals",
"fr":"Signaux",
"it":"Segnali",
"rm":"Signals"
},
"keys":[
"led_sig_*",
"led_alarm_blink",
"led_fault_pulse",
"led_det_flash",
"led_seen_s",
"cled_sig_*",
"cled_level_s",
"cled_full_s"
]
},
"channels":{
"order":140,
"names":{
"de":"Kanäle & Anschluss",
"en":"Channels & connection",
"fr":"Canaux et raccordement",
"it":"Canali e collegamento",
"rm":"Chanals e colliaziun"
},
"keys":[
"led_ch_*",
"led_common",
"cled_ch_*",
"cled_common",
"cled_tap_gpio",
"btn_gpio_*"
],
"x":true
},
"xbtn1":{
"order":141,
"names":{
"de":"Zusatztaste 1",
"en":"Extra button 1",
"fr":"Touche supplémentaire 1",
"it":"Tasto aggiuntivo 1",
"rm":"Tasta supplementara 1"
},
"keys":[
"xbtn1_*"
]
},
"xbtn2":{
"order":142,
"names":{
"de":"Zusatztaste 2",
"en":"Extra button 2",
"fr":"Touche supplémentaire 2",
"it":"Tasto aggiuntivo 2",
"rm":"Tasta supplementara 2"
},
"keys":[
"xbtn2_*"
]
},
"xbtn3":{
"order":143,
"names":{
"de":"Zusatztaste 3",
"en":"Extra button 3",
"fr":"Touche supplémentaire 3",
"it":"Tasto aggiuntivo 3",
"rm":"Tasta supplementara 3"
},
"keys":[
"xbtn3_*"
]
},
"xbtn4":{
"order":144,
"names":{
"de":"Zusatztaste 4",
"en":"Extra button 4",
"fr":"Touche supplémentaire 4",
"it":"Tasto aggiuntivo 4",
"rm":"Tasta supplementara 4"
},
"keys":[
"xbtn4_*"
]
},
"charging":{
"order":150,
"names":{
"de":"Laden & Kälte",
"en":"Charging & cold",
"fr":"Charge et froid",
"it":"Carica e freddo",
"rm":"Chargiar e fraid"
},
"keys":[
"chg_*"
]
},
"ups":{
"order":160,
"names":{
"de":"USV",
"en":"UPS",
"fr":"ASI",
"it":"UPS",
"rm":"UPS"
},
"keys":[
"ups_*"
]
},
"scanrange":{
"order":170,
"names":{
"de":"Schwenkbereich",
"en":"Pan range",
"fr":"Plage de pivotement",
"it":"Campo di rotazione",
"rm":"Champ da rotaziun"
},
"keys":[
"refscan_pan_*",
"refscan_tilt_*"
]
},
"tips":{
"order":180,
"names":{
"de":"Tipps & Rundgänge",
"en":"Tips & tours",
"fr":"Astuces et visites",
"it":"Consigli e giri",
"rm":"Cussegls e visitas"
},
"keys":[
"tours_auto",
"tip_of_day",
"tips_level",
"tips_cards"
]
},
"ntfy":{
"order":190,
"names":{
"de":"ntfy",
"en":"ntfy",
"fr":"ntfy",
"it":"ntfy",
"rm":"ntfy"
},
"keys":[
"notify_url",
"ntfy_topic*"
]
},
"telegram":{
"order":200,
"names":{
"de":"Telegram",
"en":"Telegram",
"fr":"Telegram",
"it":"Telegram",
"rm":"Telegram"
},
"keys":[
"telegram_*"
]
},
"pushover":{
"order":210,
"names":{
"de":"Pushover",
"en":"Pushover",
"fr":"Pushover",
"it":"Pushover",
"rm":"Pushover"
},
"keys":[
"pushover_*"
]
},
"email":{
"order":220,
"names":{
"de":"E-Mail",
"en":"E-mail",
"fr":"E-mail",
"it":"E-mail",
"rm":"E-mail"
},
"keys":[
"email_*"
]
},
"webpush":{
"order":230,
"names":{
"de":"Web-Push",
"en":"Web push",
"fr":"Push web",
"it":"Push web",
"rm":"Push web"
},
"keys":[
"webpush_on",
"browser_alarm"
]
},
"when":{
"order":240,
"names":{
"de":"Wann",
"en":"When",
"fr":"Quand",
"it":"Quando",
"rm":"Cura"
},
"keys":[
"quiet_*",
"notify_cooldown",
"prealarm_cooldown",
"push_bundle*"
]
},
"advanced":{
"order":250,
"names":{
"de":"Erweitert",
"en":"Advanced",
"fr":"Avancé",
"it":"Avanzate",
"rm":"Avanzà"
},
"keys":[
"msg_icons",
"msg_keyword_*",
"push_actions",
"public_url",
"push_clip*",
"sim_info_push",
"fp_spot_learn",
"push_zone_name",
"push_home_pics",
"notify_network",
"notify_remote"
]
},
"files":{
"order":260,
"names":{
"de":"Dateien & Internet",
"en":"Files & internet",
"fr":"Fichiers et internet",
"it":"File e internet",
"rm":"Datotecas ed internet"
},
"keys":[
"claude_files_*",
"claude_file_mb",
"claude_code_on",
"claude_web_*"
]
},
"tools":{
"order":270,
"names":{
"de":"Werkzeuge",
"en":"Tools",
"fr":"Outils",
"it":"Strumenti",
"rm":"Utensils"
},
"keys":[
"claude_mem_on",
"claude_info_on",
"claude_cam_on",
"claude_rec_*",
"claude_remind_on",
"claude_radio_on",
"claude_ctl_on",
"claude_video_on"
]
},
"costs":{
"order":280,
"names":{
"de":"Kosten",
"en":"Costs",
"fr":"Coûts",
"it":"Costi",
"rm":"Custs"
},
"keys":[
"cloud_budget_*",
"cloud_chf_rate",
"cloud_ws_usd",
"cloud_cx_usd",
"cloud_prices"
]
},
"folgemir":{
"order":290,
"names":{
"de":"Folge mir",
"en":"Follow me",
"fr":"Suis-moi",
"it":"Seguimi",
"rm":"Suonda mai"
},
"keys":[
"fm_*"
],
"sim":[
"mover_last",
"mover_motor"
]
}
},
"einstellungen":[
{
"id":"camhead",
"names":{
"de":"Kamera & Kopf",
"en":"Camera & head",
"fr":"Caméra et tête",
"it":"Camera e testa",
"rm":"Camera e chau"
},
"cards":[
"source",
"@cams",
"sec:Camera / Servos",
"sec:Automatic head movement",
"sec:Servo motion & safety",
"sec:Patrol",
"~grp:camera"
]
},
{
"id":"record",
"names":{
"de":"Aufnahme",
"en":"Recording",
"fr":"Enregistrement",
"it":"Registrazione",
"rm":"Registraziun"
},
"cards":[
"sec:Recording",
"sec:Timelapse",
"sec:Window to the past"
]
},
{
"id":"detect",
"names":{
"de":"Erkennung",
"en":"Detection",
"fr":"Détection",
"it":"Rilevamento",
"rm":"Identificaziun"
},
"cards":[
"tune",
"sec:Detection profile",
"sec:Detection",
"#wt-card",
"sec:AI detection",
"sec:Thermal camera",
"th:alarm",
"th:view",
"th:cam",
"sec:Walking recognition",
"sec:Vehicle filter",
"sec:Rain",
"sec:Wind",
"sec:Low light",
"sec:Auto-tune"
]
},
{
"id":"lightsound",
"names":{
"de":"Licht & Ton",
"en":"Light & sound",
"fr":"Lumière et son",
"it":"Luce e suono",
"rm":"Glisch e tun"
},
"cards":[
"sec:Lights",
"sec:Loudspeaker",
"sec:Microphone",
"sec:Clap switch",
"sec:Bless you",
"sec:Wake-up alarm"
]
},
{
"id":"display",
"names":{
"de":"Bedienung & Anzeigen",
"en":"Controls & displays",
"fr":"Commandes et affichages",
"it":"Comandi e indicatori",
"rm":"Commonds ed indicaturs"
},
"cards":[
"sec:Status LED",
"sec:Charge LED",
"sec:Extra display",
"sec:Buttons",
"sec:Game controller",
"sec:Morse & radio",
"sec:QR command cards",
"sec:Marker cards"
]
},
{
"id":"extras",
"names":{
"de":"Zusatzgeräte",
"en":"Extra devices",
"fr":"Appareils supplémentaires",
"it":"Dispositivi aggiuntivi",
"rm":"Apparats supplementars"
},
"cards":[
"relayset",
"sec:Extra sensors",
"sec:Storm warning",
"sec:GPS module",
"sec:Flipper Zero",
"grp:mover"
]
},
{
"id":"device",
"names":{
"de":"Akku & Strom",
"en":"Battery & power",
"fr":"Batterie et alimentation",
"it":"Batteria e alimentazione",
"rm":"Accu e current"
},
"cards":[
"batt",
"sec:Power saving",
"sec:Solar panel"
]
},
{
"id":"net",
"names":{
"de":"Netz & Zugang",
"en":"Network & access",
"fr":"Réseau et accès",
"it":"Rete e accesso",
"rm":"Rait ed access"
},
"cards":[
"wifi",
"sec:Web stream",
"guest",
"sec:Remote access",
"sec:MQTT / Home Assistant",
"applehome",
"grp:security"
]
},
{
"id":"assist",
"names":{
"de":"Fragen & Assistenten",
"en":"Questions & assistants",
"fr":"Questions et assistants",
"it":"Domande e assistenti",
"rm":"Dumondas ed assistents"
},
"cards":[
"z:blinki",
"z:bsteuern",
"z:claude",
"sec:Guide",
"z:cloud"
]
},
{
"id":"look",
"names":{
"de":"Darstellung",
"en":"Display",
"fr":"Affichage",
"it":"Visualizzazione",
"rm":"Preschentaziun"
},
"cards":[
"#mwb-icons-card",
"#fx-card",
"~grp:sys"
]
},
{
"id":"system",
"names":{
"de":"System & Updates",
"en":"System & updates",
"fr":"Système et mises à jour",
"it":"Sistema e aggiornamenti",
"rm":"Sistem ed actualisaziuns"
},
"cards":[
"sec:Device & help",
"sec:Developer copy",
"sec:Videos from GitHub",
"system",
"sec:Device warnings",
"sec:Setup",
"sec:Updates",
"sec:Pi system update",
"sec:Packages",
"sec:File exchange",
"@log",
"g2:setup",
"grp:dev"
]
}
],
"local":[
"open",
"hdr",
"panel",
"search",
"kids",
"windows",
"theme"
],
"_local_hinweis":"theme (Hell / Dunkel / Rotlicht) bleibt pro Gerät (Entscheid Elektro 01.11.2026)"
}""")
# ---- Ende UI_GEMEINSAM ----

UI_GEM_LANGS = ("de", "en", "fr", "it", "rm")


def ui_gem_tr(key, lang):
    """the text of a MoveEye key (English) in a language - the same rule as the web page / window (DE, TRX, else English)"""
    if lang == "en":
        return key
    if lang == "de":
        return DE.get(key, key)
    return (TRX.get(lang) or {}).get(key) or key


def ui_gem_gid(gid):
    """an old group id (older simulators) -> the id of today"""
    return (UI_GEMEINSAM.get("alias") or {}).get(gid, gid)


def ui_gem_groups(side):
    """the groups of one side («mw» / «sim») in their order"""
    return sorted((g for g in UI_GEMEINSAM.get("groups") or [] if side in g), key=lambda g: g.get("order", 0))


def sim_features():
    """/info «features» of the connected simulator (P1: "menu1" = gids sys / extras, part «Kinder-Modus"); [] = older one"""
    f = (SIM.get("info") or {}).get("features") or []
    return [str(x) for x in f] if isinstance(f, list) else []


_sim_status_639p_base = sim_status


def sim_status():                                         # + 639p: the page «Simulator» knows what the simulator can
    r = _sim_status_639p_base()
    r["features"] = sim_features()
    return r


def ui_gem_check(base=None):
    """(problems, counts) - MoveEye (and the simulator sources, if there) against simulator3d/ui_gemeinsam.json"""
    base = base or os.path.dirname(os.path.abspath(__file__))
    U, probs = UI_GEMEINSAM, []
    p = os.path.join(base, "simulator3d", "ui_gemeinsam.json")
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            if json.load(f) != U:
                probs.append("UI_GEMEINSAM is older than simulator3d/ui_gemeinsam.json - run werkzeuge/bauen.py")
    if not U.get("groups"):
        return ["UI_GEMEINSAM is empty (werkzeuge/bauen.py embeds simulator3d/ui_gemeinsam.json)"], {}
    ids = [g["id"] for g in U["groups"]]
    if len(set(ids)) != len(ids):
        probs.append("a group id twice in the file")
    for old, new in (U.get("alias") or {}).items():
        if new not in ids or old in ids:
            probs.append(f"alias {old} -> {new}: the new id must exist, the old one not")
    mw = ui_gem_groups("mw")
    src = zd_source()
    # 1. the web page (GROUPS in 530): ids in this order, symbol and name
    m = re.search(r"const GROUPS = \[(.*?)\n\];", src, re.S)
    web = re.findall(r'\{id: "(\w+)", tab: "\w+", icon: "([^"]*)", name: "([^"]*)"', m.group(1)) if m else []
    if [w[0] for w in web] != [g["id"] for g in mw]:
        probs.append("web GROUPS (530): " + ", ".join(w[0] for w in web) + " instead of " + ", ".join(g["id"] for g in mw))
    for gid_, icon, name in web:
        g = next((x for x in mw if x["id"] == gid_), None)
        if g and (icon != g.get("emoji") or name != g["mw"]["key"]):
            probs.append(f"web GROUPS {gid_}: «{icon} {name}» instead of «{g.get('emoji')} {g['mw']['key']}»")
    # 2. the window (TK_GROUPS, TK_GROUP_ICONS)
    if [t[0] for t in TK_GROUPS] != [g["id"] for g in mw]:
        probs.append("window TK_GROUPS: " + ", ".join(t[0] for t in TK_GROUPS) + " instead of " + ", ".join(g["id"] for g in mw))
    for t in TK_GROUPS:
        g = next((x for x in mw if x["id"] == t[0]), None)
        if g and t[1] != g["mw"]["key"]:
            probs.append(f"window TK_GROUPS {t[0]}: «{t[1]}» instead of «{g['mw']['key']}»")
        if g and g.get("tk") and TK_GROUP_ICONS.get(t[0]) != g["tk"]:
            probs.append(f"window symbol {t[0]}: «{TK_GROUP_ICONS.get(t[0])}» instead of «{g['tk']}»")
    # 3. names and texts of the bar in every language (as the web page / window shows them)
    for g in mw:
        for lg in UI_GEM_LANGS:
            want = (g["mw"].get("names") or {}).get(lg)
            if want and ui_gem_tr(g["mw"]["key"], lg) != want:
                probs.append(f"name {g['id']} ({lg}): «{ui_gem_tr(g['mw']['key'], lg)}» instead of «{want}»")
    bar = (U.get("bar") or {}).get("texts") or {}
    for k, t in bar.items():
        for lg in UI_GEM_LANGS:
            if ui_gem_tr(t["en"], lg) != t.get(lg):
                probs.append(f"bar text {k} ({lg}): «{ui_gem_tr(t['en'], lg)}» instead of «{t.get(lg)}»")
    # 4. the page «Simulator» (470): alias table and the drawn symbols of the simulator groups
    m = re.search(r"const SC_GID_ALIAS = (\{[^}]*\});", src)
    if not m or json.loads(m.group(1)) != (U.get("alias") or {}):
        probs.append("470 SC_GID_ALIAS is not the alias table of the file")
    m = re.search(r"const SC_ICON = \{(.*?)\};", src, re.S)
    sc = set(re.findall(r"\n  (\w+): '", m.group(1))) if m else set()
    for g in ui_gem_groups("sim"):
        dr = g["sim"].get("draw", g.get("draw"))
        if dr and dr not in sc:
            probs.append(f"470 SC_ICON: the symbol «{dr}» of the simulator group {g['id']} is missing")
    n = {"mw": len(mw), "sim": len(ui_gem_groups("sim")), "both": len([g for g in U["groups"] if "mw" in g and "sim" in g]),
         "bar": len(bar), "simsrc": False}
    # 5. the simulator (sources, if the folder is there - GitHub has no Godot)
    gdir = os.path.join(base, "simulator3d", "scripts")
    if os.path.isfile(os.path.join(gdir, "main.gd")):
        with open(os.path.join(gdir, "main.gd"), encoding="utf-8") as f:
            gd = f.read()
        gd_teile = {"main.gd": gd}                       # 3.39.1: main.gd is split into main_*.gd (Vorschlag 24) - old names in all of them
        for fn in sorted(os.listdir(gdir)):
            if fn.startswith("main_") and fn.endswith(".gd"):
                with open(os.path.join(gdir, fn), encoding="utf-8") as f:
                    gd_teile[fn] = f.read()
        n["simsrc"] = True
        m = re.search(r"\nconst GROUPS := \[(.*?)\]\]\n", gd, re.S)
        rows = re.findall(r'\[\s*"([^"]+)", "(\w*)", "([^"]*)", \[([^\]]*)\]', m.group(1) + "]]") if m else []
        sim = ui_gem_groups("sim")
        if [r[0] for r in rows] != [g["sim"]["key"] for g in sim]:
            probs.append("simulator GROUPS (main.gd): " + ", ".join(r[0] for r in rows) + " instead of " + ", ".join(g["sim"]["key"] for g in sim))
        m = re.search(r"\nconst GROUP_IDS := \{(.*?)\}", gd, re.S)
        gids = dict(re.findall(r'"([^"]+)": "(\w+)"', m.group(1))) if m else {}
        m = re.search(r"\nconst GROUP_RENAME := \{(.*?)\}", gd, re.S)
        ren = dict(re.findall(r'"([^"]+)": "([^"]+)"', m.group(1))) if m else {}
        for g in sim:
            r = next((x for x in rows if x[0] == g["sim"]["key"]), None)
            if gids.get(g["sim"]["key"]) != g["id"]:
                probs.append(f"simulator GROUP_IDS {g['sim']['key']}: «{gids.get(g['sim']['key'])}» instead of «{g['id']}»")
            if r and (r[1] != g["sim"].get("draw", g.get("draw")) or r[2] != g["sim"].get("emoji", g.get("emoji"))):
                probs.append(f"simulator symbol {g['id']}: «{r[1]} {r[2]}» instead of «{g['sim'].get('draw', g.get('draw'))} {g['sim'].get('emoji', g.get('emoji'))}»")
            for o in g["sim"].get("old") or []:
                if ren.get(o) != g["sim"]["key"]:
                    probs.append(f"simulator GROUP_RENAME: old name «{o}» -> «{g['sim']['key']}» missing")
        for pid, pt in (U.get("parts") or {}).items():
            g = next((x for x in sim if x["id"] == pid.split("/")[0]), None)
            r = next((x for x in rows if g and x[0] == g["sim"]["key"]), None)
            if not r or f'"{pt["sim"]}"' not in r[3]:
                probs.append(f"simulator part {pid}: «{pt['sim']}» missing in main.gd GROUPS")
            for o in pt.get("old") or []:
                for fn, src in gd_teile.items():
                    if f'"{o}"' in src:
                        probs.append(f"simulator part {pid}: the old name «{o}» is still in {fn}")
        for g in U["groups"]:
            for rv in g.get("reserved") or []:
                for r in rows:
                    for nm in [r[0]] + re.findall(r'"([^"]*)"', r[3]):
                        if nm == rv or nm.startswith(rv + " ") or nm.startswith(rv + "/"):
                            probs.append(f"simulator «{nm}»: the name belongs to the group {g['id']} of MoveEye")
        tp = os.path.join(base, "simulator3d", "i18n", "texte.json")
        if os.path.exists(tp):
            with open(tp, encoding="utf-8") as f:
                tx = json.load(f)
            for g in sim:
                for lg in ("en", "fr", "it", "rm"):
                    w = (g["sim"].get("names") or {}).get(lg)
                    if w and (tx.get(g["sim"]["key"]) or {}).get(lg) != w:
                        probs.append(f"simulator name {g['id']} ({lg}): «{(tx.get(g['sim']['key']) or {}).get(lg)}» instead of «{w}» (i18n/texte.json)")
            for k, t in bar.items():
                for lg in ("en", "fr", "it", "rm"):
                    if (tx.get(t["de"]) or {}).get(lg) != t.get(lg):
                        probs.append(f"simulator bar text {k} ({lg}): «{(tx.get(t['de']) or {}).get(lg)}» instead of «{t.get(lg)}» (i18n/texte.json)")
        ep = os.path.join(base, "simulator3d", "export_presets.cfg")
        if os.path.exists(ep):
            with open(ep, encoding="utf-8") as f:
                for line in f:
                    if line.startswith("include_filter=") and "ui_gemeinsam.json" not in line:
                        probs.append("simulator export_presets.cfg: ui_gemeinsam.json is not in the .exe")
    return probs, n


def ui_gem_selftest():
    probs, n = ui_gem_check()
    assert not probs, f"{len(probs)} problems: " + " | ".join(probs[:12])
    assert ui_gem_gid("system") == "sys" and ui_gem_gid("sensors") == "extras" and ui_gem_gid("dev") == "dev", "alias"
    keep = SIM.get("info")
    try:
        SIM["info"] = {"features": ["menu1"]}
        assert "menu1" in sim_features() and sim_status().get("features") == ["menu1"], "features of the simulator"
        SIM["info"] = {"v": 1}
        assert sim_features() == [], "older simulator without features"
    finally:
        SIM["info"] = keep
    return (f"{n['mw']} groups MoveEye, {n['sim']} simulator, {n['both']} on both sides, {n['bar']} texts of the bar - same as the file"
            + ("" if n["simsrc"] else " (simulator folder not here)"))


SELFTEST_EXTRA.append(("One menu file MoveEye ↔ simulator (simulator3d/ui_gemeinsam.json: groups, symbols, texts)", ui_gem_selftest))
