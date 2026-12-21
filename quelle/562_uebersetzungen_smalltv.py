#@ MoveEye – Teil 562: Übersetzungen (DE / FR / IT / RM) und Anleitung DE / EN zum Zusatz-Bildschirm GeekMagic SmallTV (Teil 552, Einstellungen und Fenster 599b). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: programm, simulator, web
#@ Einstieg: _HX_SMALLTV (hx_register), _help_smalltv() (HELP_PAGE)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: –
#@ Entscheide: –
_HX_SMALLTV = {
    'Extra display': ('Zusatz-Bildschirm', 'Écran supplémentaire', 'Schermo supplementare', 'Visur supplementar'),
    'Extra display (SmallTV)': ('Zusatz-Bildschirm (SmallTV)', 'Écran supplémentaire (SmallTV)', 'Schermo supplementare (SmallTV)', 'Visur supplementar (SmallTV)'),
    'Show MoveEye on extra displays (GeekMagic SmallTV)': ('MoveEye auf Zusatz-Bildschirmen zeigen (GeekMagic SmallTV)', 'Afficher MoveEye sur des écrans supplémentaires (GeekMagic SmallTV)',
                                                           'Mostrare MoveEye su schermi supplementari (GeekMagic SmallTV)', 'Mussar MoveEye sin visurs supplementars (GeekMagic SmallTV)'),
    'Alarm picture also for animals (picture section with species, certainty and distance)': ('Alarmbild auch bei Tieren (Bildausschnitt mit Tierart, Sicherheit und Abstand)',
        'Image d’alarme aussi pour les animaux (extrait avec espèce, certitude et distance)', 'Immagine d’allarme anche per gli animali (ritaglio con specie, certezza e distanza)',
        'Maletg d’alarm er per animals (part dal maletg cun spezia, segirezza e distanza)'),
    'Picture also for persons (otherwise only a symbol and text)': ('Bild auch bei Personen (sonst nur Symbol und Text)', 'Image aussi pour les personnes (sinon seulement un symbole et du texte)',
                                                                    'Immagine anche per le persone (altrimenti solo simbolo e testo)', 'Maletg er per persunas (uschiglio mo simbol e text)'),
    'At night dark and red (like the red light view), bright for a moment at an alarm': ('Nachts dunkel und rot (wie die Rotlicht-Ansicht), bei Alarm kurz hell',
        'La nuit sombre et rouge (comme la vue lumière rouge), brièvement clair en cas d’alarme', 'Di notte scuro e rosso (come la vista luce rossa), brevemente chiaro in caso di allarme',
        'La notg stgir e cotschen (sco la vista glisch cotschna), cun alarm curt clair'),
    'Brightness at night (%)': ('Helligkeit nachts (%)', 'Luminosité la nuit (%)', 'Luminosità di notte (%)', 'Clerezza la notg (%)'),
    'Alarm picture stays (s)': ('Alarmbild bleibt (s)', 'L’image d’alarme reste (s)', 'L’immagine d’allarme resta (s)', 'Il maletg d’alarm resta (s)'),
    'At an alarm bright for (s)': ('Bei Alarm hell für (s)', 'En cas d’alarme clair pendant (s)', 'In caso di allarme chiaro per (s)', 'Cun alarm clair per (s)'),
    'At most one picture every (s) - an alarm at once': ('Höchstens ein Bild alle (s) – ein Alarm sofort', 'Au plus une image toutes les (s) – une alarme tout de suite',
                                                         'Al massimo un’immagine ogni (s) – un allarme subito', 'Il pli bler in maletg mintga (s) – in alarm immediat'),
    'Status picture: clock new every (minutes, spares the flash)': ('Statusbild: Uhrzeit neu alle (Minuten, schont den Speicher)', 'Image d’état : heure renouvelée toutes les (minutes, ménage la mémoire)',
                                                                    'Immagine di stato: ora nuova ogni (minuti, risparmia la memoria)', 'Maletg da status: ura nova mintga (minutas, spargna la memoria)'),
    'stv-note': ('Zeigt Zustand, Alarmbilder und das Spiel auf kleinen GeekMagic-SmallTV-Bildschirmen (240 × 240, WLAN) – z. B. im Zelt und im Wohnwagen. Jeder Bildschirm wählt, was er zeigt. MoveEye schickt nur bei Änderung ein Bild und überschreibt immer dieselben zwei Dateien (schont das Gerät).',
                 'Affiche l’état, les images d’alarme et le jeu sur de petits écrans GeekMagic SmallTV (240 × 240, Wi-Fi) – p. ex. dans la tente et la caravane. Chaque écran choisit ce qu’il affiche. MoveEye n’envoie une image qu’en cas de changement et écrase toujours les deux mêmes fichiers (ménage l’appareil).',
                 'Mostra stato, immagini d’allarme e il gioco su piccoli schermi GeekMagic SmallTV (240 × 240, Wi-Fi) – p. es. nella tenda e nella roulotte. Ogni schermo sceglie cosa mostra. MoveEye invia un’immagine solo se cambia e sovrascrive sempre gli stessi due file (risparmia l’apparecchio).',
                 'Mussa status, maletgs d’alarm ed il gieu sin pitschens visurs GeekMagic SmallTV (240 × 240, WLAN) – p. ex. en la tenda ed en il caravan. Mintga visur tscherna tge ch’el mussa. MoveEye trametta mo in maletg sch’i sa mida e surscriva adina las medemas duas datotecas (spargna l’apparat).'),
    'stv-security': ('Der SmallTV hat kein Passwort: Wer im gleichen Netz ist, kann sein Bild ändern. Am besten im eigenen WLAN von MoveEye betreiben.',
                     'Le SmallTV n’a pas de mot de passe : quiconque est dans le même réseau peut changer son image. Le mieux est de l’utiliser dans le Wi-Fi propre de MoveEye.',
                     'Il SmallTV non ha password: chiunque sia nella stessa rete può cambiarne l’immagine. Meglio usarlo nel Wi-Fi proprio di MoveEye.',
                     'Il SmallTV n’ha nagin pled-clav: tgi ch’è en la medema rait po midar ses maletg. Il meglier en il WLAN agen da MoveEye.'),
    'Virtual SmallTV of the simulator': ('Virtueller SmallTV des Simulators', 'SmallTV virtuel du simulateur', 'SmallTV virtuale del simulatore', 'SmallTV virtual dal simulatur'),
    'reachable': ('erreichbar', 'joignable', 'raggiungibile', 'cuntanschibel'),
    'checking …': ('wird geprüft …', 'vérification …', 'verifica …', 'vegn controllà …'),
    'Alarm picture': ('Alarmbild', 'Image d’alarme', 'Immagine d’allarme', 'Maletg d’alarm'),
    'Test picture': ('Testbild', 'Image test', 'Immagine di prova', 'Maletg da test'),
    'Brightness (day)': ('Helligkeit (Tag)', 'Luminosité (jour)', 'Luminosità (giorno)', 'Clerezza (di)'),
    'Send a test picture': ('Testbild senden', 'Envoyer une image test', 'Inviare un’immagine di prova', 'Trametter in maletg da test'),
    'Test picture on the way (shows 15 s)': ('Testbild unterwegs (bleibt 15 s)', 'Image test en route (reste 15 s)', 'Immagine di prova in arrivo (resta 15 s)', 'Maletg da test en via (resta 15 s)'),
    'Remove this display?': ('Diesen Bildschirm entfernen?', 'Retirer cet écran ?', 'Rimuovere questo schermo?', 'Allontanar quest visur?'),
    'Set up a SmallTV (step by step)': ('SmallTV einrichten (Schritt für Schritt)', 'Installer un SmallTV (pas à pas)', 'Configurare un SmallTV (passo per passo)', 'Installar in SmallTV (pass per pass)'),
    'Plug the SmallTV in (USB, 5 V). New or reset, it opens its own Wi-Fi «GIFTV».': ('SmallTV einstecken (USB, 5 V). Neu oder zurückgesetzt öffnet er sein eigenes WLAN «GIFTV».',
        'Brancher le SmallTV (USB, 5 V). Neuf ou réinitialisé, il ouvre son propre Wi-Fi «GIFTV».', 'Collegare il SmallTV (USB, 5 V). Nuovo o resettato apre il suo Wi-Fi «GIFTV».',
        'Attatgar il SmallTV (USB, 5 V). Nov u resettà avra el ses agen WLAN «GIFTV».'),
    'Join «GIFTV» with the phone and open the setup page': ('Mit dem Handy ins WLAN «GIFTV» gehen und die Einrichtungsseite öffnen', 'Rejoindre «GIFTV» avec le portable et ouvrir la page de configuration',
                                                            'Collegarsi a «GIFTV» con il telefonino e aprire la pagina di configurazione', 'Ir cun il telefonin en il WLAN «GIFTV» ed avrir la pagina d’installaziun'),
    'Setup page of the SmallTV': ('Einrichtungsseite des SmallTV', 'Page de configuration du SmallTV', 'Pagina di configurazione del SmallTV', 'Pagina d’installaziun dal SmallTV'),
    'Choose the network of MoveEye there': ('Dort das Netz von MoveEye wählen', 'Y choisir le réseau de MoveEye', 'Lì scegliere la rete di MoveEye', 'Là tscherner la rait da MoveEye'),
    'own Wi-Fi of MoveEye': ('eigenes WLAN von MoveEye', 'Wi-Fi propre de MoveEye', 'Wi-Fi proprio di MoveEye', 'agen WLAN da MoveEye'),
    'the Wi-Fi in which MoveEye is': ('das WLAN, in dem MoveEye ist', 'le Wi-Fi dans lequel se trouve MoveEye', 'il Wi-Fi in cui si trova MoveEye', 'il WLAN, en il qual MoveEye è'),
    'The SmallTV restarts and shows its new address.': ('Der SmallTV startet neu und zeigt seine neue Adresse.', 'Le SmallTV redémarre et affiche sa nouvelle adresse.',
                                                        'Il SmallTV si riavvia e mostra il suo nuovo indirizzo.', 'Il SmallTV reavia e mussa sia nova adressa.'),
    'Back here: «Search in the network» or enter the address shown on the SmallTV.': ('Zurück hier: «Im Netz suchen» oder die Adresse eintragen, die der SmallTV zeigt.',
        'De retour ici : «Chercher dans le réseau» ou saisir l’adresse affichée par le SmallTV.', 'Di nuovo qui: «Cercare nella rete» o inserire l’indirizzo mostrato dal SmallTV.',
        'Enavos qua: «Tschertgar en la rait» u endatar l’adressa che il SmallTV mussa.'),
    'Name (e.g. Tent)': ('Name (z. B. Zelt)', 'Nom (p. ex. Tente)', 'Nome (p. es. Tenda)', 'Num (p. ex. Tenda)'),
    'Address (e.g. 192.168.1.77)': ('Adresse (z. B. 192.168.1.77)', 'Adresse (p. ex. 192.168.1.77)', 'Indirizzo (p. es. 192.168.1.77)', 'Adressa (p. ex. 192.168.1.77)'),
    'Search in the network': ('Im Netz suchen', 'Chercher dans le réseau', 'Cercare nella rete', 'Tschertgar en la rait'),
    'searching … (about 10 s)': ('suche … (etwa 10 s)', 'recherche … (environ 10 s)', 'ricerca … (circa 10 s)', 'tschertga … (var 10 s)'),
    'No SmallTV found. Is it in the same network? Otherwise enter the address.': ('Kein SmallTV gefunden. Ist er im gleichen Netz? Sonst die Adresse eintragen.',
        'Aucun SmallTV trouvé. Est-il dans le même réseau ? Sinon saisir l’adresse.', 'Nessun SmallTV trovato. È nella stessa rete? Altrimenti inserire l’indirizzo.',
        'Nagin SmallTV chattà. È el en la medema rait? Uschiglio endatar l’adressa.'),
    'in the list': ('in der Liste', 'dans la liste', 'nella lista', 'en la glista'),
    'Night: the displays are dimmed and red.': ('Nacht: die Bildschirme sind gedimmt und rot.', 'Nuit : les écrans sont atténués et rouges.', 'Notte: gli schermi sono attenuati e rossi.',
                                                'Notg: ils visurs èn stgirentads e cotschens.'),
    'No display yet.': ('Noch kein Bildschirm.', 'Pas encore d’écran.', 'Ancora nessuno schermo.', 'Anc nagin visur.'),
    'The simulator has a virtual SmallTV from version 3D-4.19.': ('Der Simulator hat ab Version 3D-4.19 einen virtuellen SmallTV.', 'Le simulateur a un SmallTV virtuel dès la version 3D-4.19.',
                                                                  'Il simulatore ha un SmallTV virtuale dalla versione 3D-4.19.', 'Il simulatur ha a partir da la versiun 3D-4.19 in SmallTV virtual.'),
    'Displays': ('Bildschirme', 'Écrans', 'Schermi', 'Visurs'),
    'Mains power': ('Netzstrom', 'Secteur', 'Rete elettrica', 'Current da la rait'),
    'No messages yet': ('Noch keine Meldungen', 'Pas encore de messages', 'Ancora nessun messaggio', 'Anc nagins messadis'),
    'as of': ('Stand', 'état à', 'stato alle', 'stadi'),
    'Animal': ('Tier', 'Animal', 'Animale', 'Animal'),
    'Waiting for players': ('Warte auf Spieler', 'En attente de joueurs', 'In attesa di giocatori', 'Spetga sin giugaders'),
    'Get ready': ('Macht euch bereit', 'Préparez-vous', 'Preparatevi', 'Preparai vus'),
    'Round running': ('Runde läuft', 'Manche en cours', 'Round in corso', 'Runda cuntinuescha'),
    'Round over': ('Runde vorbei', 'Manche terminée', 'Round finito', 'Runda finida'),
    'End': ('Ende', 'Fin', 'Fine', 'Fin'),
    'MoveEye caught {n}': ('MoveEye hat {n}× erwischt', 'MoveEye a attrapé {n}×', 'MoveEye ha preso {n}×', 'MoveEye ha tschiffà {n}×'),
    'Caught!': ('Erwischt!', 'Attrapé !', 'Preso!', 'Tschiffà!'),
    'invalid address': ('ungültige Adresse', 'adresse invalide', 'indirizzo non valido', 'adressa nunvalida'),
    'this display is already in the list': ('dieser Bildschirm ist schon in der Liste', 'cet écran est déjà dans la liste', 'questo schermo è già nella lista', 'quest visur è gia en la glista'),
    'too many displays': ('zu viele Bildschirme', 'trop d’écrans', 'troppi schermi', 'memia blers visurs'),
    'the display of the simulator comes by itself': ('der Bildschirm des Simulators kommt von selbst', 'l’écran du simulateur vient tout seul', 'lo schermo del simulatore viene da solo',
                                                     'il visur dal simulatur vegn da sasez'),
    'unknown display': ('unbekannter Bildschirm', 'écran inconnu', 'schermo sconosciuto', 'visur nunenconuschent'),
    'unknown field': ('unbekanntes Feld', 'champ inconnu', 'campo sconosciuto', 'champ nunenconuschent'),
    'the display is switched off': ('der Bildschirm ist ausgeschaltet', 'l’écran est éteint', 'lo schermo è spento', 'il visur è stizzà'),
    'fox': ('Fuchs', 'renard', 'volpe', 'vulp'),
    'deer': ('Reh', 'chevreuil', 'capriolo', 'chavriel'),
    'boar': ('Wildschwein', 'sanglier', 'cinghiale', 'portg selvadi'),
    'hedgehog': ('Igel', 'hérisson', 'riccio', 'ritsch'),
    'badger': ('Dachs', 'blaireau', 'tasso', 'tais'),
    'hare': ('Hase', 'lièvre', 'lepre', 'lieur'),
    'animal': ('Tier', 'animal', 'animale', 'animal'),
    'Status': ('Status', 'État', 'Stato', 'Status'),
    'Check': ('Prüfen', 'Vérifier', 'Verificare', 'Controllar'),
    'stored anyway (firmware)': ('trotzdem gespeichert (Firmware)', 'enregistré quand même (firmware)', 'salvato comunque (firmware)', 'tuttina memorisà (firmware)'),
    'upload failed': ('Hochladen fehlgeschlagen', 'échec de l’envoi', 'caricamento non riuscito', 'chargiar betg reussì'),
    'not a GeekMagic SmallTV?': ('kein GeekMagic SmallTV?', 'pas un GeekMagic SmallTV ?', 'non è un GeekMagic SmallTV?', 'betg in GeekMagic SmallTV?'),
    'pictures': ('Bilder', 'images', 'immagini', 'maletgs'),
    'Remove': ('Entfernen', 'Retirer', 'Rimuovere', 'Allontanar'),
    'not allowed': ('nicht erlaubt', 'non autorisé', 'non consentito', 'betg permess'),
}
hx_register(_HX_SMALLTV)

# the manual (HELP_PAGE of 540): an own chapter after «Licht & Ton», German and English
_HELP_SMALLTV = {
    "de": ('<section id="smalltv" data-icon="🖼"><h2>Zusatz-Bildschirm (SmallTV)</h2>'
           '<p>Ein kleiner <b>GeekMagic SmallTV Ultra</b> (1,5", 240 × 240, WLAN, 5 V per USB) zeigt, was MoveEye tut – z. B. einer im Zelt und einer im Wohnwagen. '
           'Einstellungen → Bedienung &amp; Anzeigen → <b>Zusatz-Bildschirm (SmallTV)</b> (auch im Fenster). Pro Bildschirm wählbar:</p><ul>'
           '<li><b>Status:</b> Aus / Wachsam / Voll in der Farbe des Zustands, der Akku (der simulierte mit «SIM»), die letzte Meldung und «Stand» mit der Uhrzeit '
           '(die Uhrzeit nur alle 10 Minuten neu – das schont den Speicher des Geräts; einstellbar).</li>'
           '<li><b>Alarmbild:</b> bei einem Tier der Bildausschnitt mit «Fuchs · 91 % · 6 m» (Tierart, Sicherheit der KI, Abstand geschätzt), bei einer Person '
           'nur ein Symbol mit Abstand und Uhrzeit – das Bild der Person nur mit «Bild auch bei Personen». Das Alarmbild bleibt 60 s (einstellbar), der Bildschirm ist 20 s hell.</li>'
           '<li><b>Spiel:</b> während einer Runde im 3D-Simulator Countdown bzw. Restzeit, die Punkte der Spieler und gross «Erwischt!», wenn MoveEye jemanden erwischt.</li>'
           '<li><b>Live-Bild und Wechsel</b> (ein Schalter pro Bildschirm; bei neu hinzugefügten ein, bei schon eingetragenen aus): tagsüber wechseln alle 30 s '
           '<i>Live-Bild</i> (Standbild der Hauptkamera – das reine Kamerabild ohne die Leiste «Tilt … | CPU …» und ohne Rahmen, alle 2 min neu, dazwischen nur wieder gezeigt; mit Leiste Uhrzeit · Aus / Wachsam / Voll · Akku) und <i>Akku und Strom</i> (grosser Akku, Laden / Solar, Verbrauch, '
           'Restlaufzeit, «SIM» bei Werten des Simulators). Privatzonen sind im Live-Bild schwarz, erkannte Personen verpixelt (ausser mit «Bild auch bei Personen»). '
           'Ein Alarm erscheint auf <b>jedem</b> Bildschirm zuerst als <b>Animation</b> (GIF mit pulsierendem rotem Rahmen und ⚠, so lange wie «Alarmbild bleibt», Standard 60 s); mit dem Schalter danach als Standbild '
           '(«Nach der Animation bleibt das Alarmbild», Standard 5 min), dann geht der Wechsel weiter. Nachts kein Wechsel, nur die rote, gedimmte Statusseite. '
           'Alarm und Spielrunde gehen immer vor. Schalter aus = nur die Statusseite wie bisher.</li></ul>'
           '<p><b>Nicht verwechseln:</b> Der SmallTV ist ein kleiner eigener Bildschirm im WLAN. Die <i>TV-Anzeige</i> ist eine Webseite für einen Fernseher am HDMI des Pi, der <i>TV-Modus</i> zeigt den Spielstand des Simulators auf dem PC-Bildschirm.</p>'
           '<p><b>Nachts</b> (dunkel im Simulator oder nach Sonnenzeit) sind die Bilder rot wie die Rotlicht-Ansicht und gedimmt (Helligkeit nachts, Standard 10 %); bei Alarm kurz hell. '
           '<b>Einrichten:</b> «SmallTV einrichten (Schritt für Schritt)»: Gerät einstecken → mit dem Handy ins WLAN «GIFTV» (QR-Code) → Seite 192.168.4.1 (QR-Code) → dort das Netz von MoveEye wählen '
           '(am besten das eigene WLAN von MoveEye) → zurück und «Im Netz suchen» (fragt jede Adresse des eigenen Netzes kurz nach /v.json, nur auf Knopfdruck) oder die Adresse eintragen, '
           'die der SmallTV zeigt. «Testbild senden» prüft Adresse, Bild und Helligkeit. Die Liste zeigt, ob er erreichbar ist, die Firmware und den freien Speicher.</p>'
           '<p><b>Schonend:</b> eine Anfrage nach der anderen, ein neues Bild nur bei Änderung und höchstens alle 5 s (ein Alarm sofort), immer dieselben zwei Dateien <code>me_a.jpg</code> / '
           '<code>me_b.jpg</code> (zusammen etwa 30 KB; die Animation als <code>me_a.gif</code> / <code>me_b.gif</code> – die Datei mit der anderen Endung am gleichen Platz wird gelöscht). '
           'Mit «Live-Bild und Wechsel» ein Bild höchstens alle 30 s, ein neues Live-Bild alle 2 min; das unveränderte Live-Bild und die unveränderte Akku-Seite liegen noch auf dem Gerät und werden nur wieder gezeigt (kein Schreiben). '
           'Die Liste zeigt pro Bildschirm «ca. N Bilder/Tag» (ohne Wechsel etwa 170, mit Wechsel je nach Tageslänge etwa 500–850). Antwortet die Firmware beim Hochladen fälschlich mit «400», schaut MoveEye in der Dateiliste nach. '
           '<b>Sicherheit:</b> der SmallTV hat kein Passwort – im eigenen WLAN von MoveEye betreiben. <b>🧪 Simulator:</b> der 3D-Simulator (ab 3D-4.19) hat einen virtuellen SmallTV mit derselben '
           'Schnittstelle; MoveEye nimmt ihn von selbst in die Liste, sein Bild steht als Kachel im Simulator-Fenster (Sensoren → Zusatz-Bildschirm).</p></section>\n'),
    "en": ('<section id="smalltv" data-icon="🖼"><h2>Extra display (SmallTV)</h2>'
           '<p>A small <b>GeekMagic SmallTV Ultra</b> (1.5", 240 × 240, Wi-Fi, 5 V over USB) shows what MoveEye does – e.g. one in the tent and one in the caravan. '
           'Settings → Controls &amp; displays → <b>Extra display (SmallTV)</b> (also in the window). Per display you choose:</p><ul>'
           '<li><b>Status:</b> Off / Watchful / Full in the colour of the state, the battery (the simulated one with «SIM»), the last message and «as of» with the time '
           '(the time only every 10 minutes – this spares the memory of the device; adjustable).</li>'
           '<li><b>Alarm picture:</b> for an animal the picture section with «fox · 91 % · 6 m» (species, certainty of the AI, estimated distance), for a person only '
           'a symbol with distance and time – the picture of the person only with «Picture also for persons». The alarm picture stays 60 s (adjustable), the screen is bright for 20 s.</li>'
           '<li><b>Game:</b> during a round in the 3D simulator the countdown or time left, the points of the players and a big «Caught!» when MoveEye catches somebody.</li>'
           '<li><b>Live picture and rotation</b> (one switch per display; on for newly added ones, off for displays already in the list): by day <i>Live picture</i> '
           '(a still of the main camera – the pure camera picture without the strip «Tilt … | CPU …» and without boxes, new every 2 min, shown again in between; with a bar time · Off / Watchful / Full · battery) and <i>Battery and power</i> (big battery, charging / solar, consumption, runtime left, '
           '«SIM» for values of the simulator) alternate every 30 s. Privacy zones are black in the live picture, detected persons pixelated (unless «Picture also for persons»). '
           'An alarm first shows on <b>every</b> display as an <b>animation</b> (GIF with a pulsing red frame and ⚠, as long as «Alarm picture stays», 60 s by default); with the switch then as a still picture '
           '(«After the animation the alarm picture stays», 5 min by default), then the rotation goes on. At night no rotation, only the red, dimmed status page. '
           'Alarm and game round always come first. Switch off = only the status page as before.</li></ul>'
           '<p><b>Not to be mixed up:</b> the SmallTV is a small display of its own in the Wi-Fi. The <i>TV display</i> is a web page for a television on the HDMI of the Pi, the <i>TV mode</i> shows the game of the simulator on the PC screen.</p>'
           '<p><b>At night</b> (dark in the simulator or by the sun) the pictures are red like the red light view and dimmed (brightness at night, 10 % by default); bright for a moment at an alarm. '
           '<b>Setup:</b> «Set up a SmallTV (step by step)»: plug it in → join the Wi-Fi «GIFTV» with the phone (QR code) → page 192.168.4.1 (QR code) → choose the network of MoveEye there '
           '(best the own Wi-Fi of MoveEye) → back and «Search in the network» (asks every address of the own network briefly for /v.json, only on the button) or enter the address '
           'the SmallTV shows. «Send a test picture» checks address, picture and brightness. The list shows whether it is reachable, the firmware and the free memory.</p>'
           '<p><b>Gentle:</b> one request after the other, a new picture only when something changed and at most every 5 s (an alarm at once), always the same two files <code>me_a.jpg</code> / '
           '<code>me_b.jpg</code> (about 30 KB together; the animation as <code>me_a.gif</code> / <code>me_b.gif</code> – the file with the other ending at the same place is deleted). '
           'With «Live picture and rotation» at most one picture every 30 s, a new live picture every 2 min; the unchanged live picture and battery page are still on the device and only shown again (no writing). '
           'The list shows «about N pictures/day» per display (without rotation about 170, with rotation about 500–850 depending on the length of the day). If the firmware wrongly answers «400» to an upload, MoveEye looks at the file list. '
           '<b>Security:</b> the SmallTV has no password – run it in the own Wi-Fi of MoveEye. <b>🧪 Simulator:</b> the 3D simulator (from 3D-4.19) has a virtual SmallTV with the same '
           'interface; MoveEye adds it to the list by itself, its picture is a tile in the simulator window (Sensoren → Zusatz-Bildschirm).</p></section>\n'),
}


def _help_smalltv(doc, lang):
    if 'id="smalltv"' in doc:
        return doc
    i = doc.find('<section id="rec"')
    return doc[:i] + _HELP_SMALLTV[lang] + doc[i:] if i >= 0 else doc


_hp_enstv = HELP_PAGE.find('<div lang="en">')
if _hp_enstv > 0:
    HELP_PAGE = _help_smalltv(HELP_PAGE[:_hp_enstv], "de") + _help_smalltv(HELP_PAGE[_hp_enstv:], "en")
