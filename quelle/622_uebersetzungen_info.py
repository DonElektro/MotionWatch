#@ MoveEye – Teil 622: Übersetzungen zu 584 (Rückmeldung von überall, «Über MoveEye»). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: programm, web
#@ Einstieg: _HX_INFO (über hx_register (560): Deutsch + TRX fr / it / rm), HELP_INFO (Zeilen in HELP_X)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: i18n_selftest
#@ Entscheide: –
# English: (Deutsch, Français, Italiano, Rumantsch)
_HX_INFO = {
    'Feedback to the developer': ('Rückmeldung an den Entwickler', 'Retour au développeur', 'Feedback allo sviluppatore', 'Resposta al svilupader'),
    'Errors, wishes, praise, questions - everything helps. The message is sent anonymously: no name, no address, unless you write one.': (
        'Fehler, Wünsche, Lob, Fragen – alles hilft. Die Nachricht geht anonym weg: kein Name, keine Adresse, ausser du schreibst sie hinein.',
        'Erreurs, souhaits, compliments, questions – tout aide. Le message part de façon anonyme : ni nom ni adresse, sauf si tu les écris.',
        'Errori, desideri, lodi, domande – tutto aiuta. Il messaggio parte in modo anonimo: nessun nome, nessun indirizzo, a meno che tu non li scriva.',
        'Sbagls, giavischs, laud, dumondas – tut gida. Il messadi va anonim: nagin num, nagina adressa, nun che ti las scrivias.'),
    'Error': ('Fehler', 'Erreur', 'Errore', 'Sbagl'),
    'Wish': ('Wunsch', 'Souhait', 'Desiderio', 'Giavisch'),
    'Praise': ('Lob', 'Compliment', 'Lode', 'Laud'),
    'Question': ('Frage', 'Question', 'Domanda', 'Dumonda'),
    'How happy are you?': ('Wie zufrieden?', 'Satisfait·e ?', 'Quanto sei soddisfatto?', 'Co cuntent?'),
    'optional': ('freiwillig', 'facultatif', 'facoltativo', 'facultativ'),
    'Your message …': ('Deine Nachricht …', 'Ton message …', 'Il tuo messaggio …', 'Tes messadi …'),
    'Contact for an answer (optional)': ('Kontakt für eine Antwort (freiwillig)', 'Contact pour une réponse (facultatif)', 'Contatto per una risposta (facoltativo)', 'Contact per ina resposta (facultativ)'),
    'Send a screenshot': ('Bildschirmfoto mitschicken', 'Joindre une capture', 'Allegare uno screenshot', 'Agiuntar in maletg dal visur'),
    'the current live picture (faces pixelated). A picture of the page itself is not possible in the browser.': (
        'das aktuelle Live-Bild (Gesichter verpixelt). Ein Bild der Seite selbst ist im Browser nicht möglich.',
        'l’image en direct actuelle (visages floutés). Une image de la page elle-même n’est pas possible dans le navigateur.',
        'l’immagine live attuale (volti pixelati). Un’immagine della pagina stessa non è possibile nel browser.',
        'il maletg live actual (fatschas pixeladas). In maletg da la pagina sezza n’è betg pussaivel en il navigatur.'),
    'the window, faces pixelated': ('das Fenster, Gesichter verpixelt', 'la fenêtre, visages floutés', 'la finestra, volti pixelati', 'la fanestra, fatschas pixeladas'),
    'Add technical details (version, device, last important events - no pictures, no passwords)': (
        'Technische Angaben anhängen (Version, Gerät, letzte wichtige Ereignisse – keine Bilder, keine Passwörter)',
        'Joindre des détails techniques (version, appareil, derniers événements importants – pas d’images, pas de mots de passe)',
        'Aggiungere dettagli tecnici (versione, dispositivo, ultimi eventi importanti – niente immagini, niente password)',
        'Agiuntar indicaziuns tecnicas (versiun, apparat, ultims eveniments impurtants – nagins maletgs, nagins pleds-clav)'),
    'Always included': ('Immer dabei', 'Toujours inclus', 'Sempre incluso', 'Adina cun'),
    'page': ('Seite', 'page', 'pagina', 'pagina'),
    'Window': ('Fenster', 'Fenêtre', 'Finestra', 'Fanestra'),
    'Cancel': ('Abbrechen', 'Annuler', 'Annulla', 'Interrumper'),
    'Send': ('Senden', 'Envoyer', 'Invia', 'Trametter'),
    'Close': ('Schliessen', 'Fermer', 'Chiudi', 'Serrar'),
    'Thank you! The message is on its way.': ('Danke! Die Nachricht ist unterwegs.', 'Merci ! Le message est en route.', 'Grazie! Il messaggio è in viaggio.', 'Grazia! Il messadi è sin via.'),
    'Errors, wishes, praise, questions - anonymous': ('Fehler, Wünsche, Lob, Fragen – anonym', 'Erreurs, souhaits, compliments, questions – anonyme', 'Errori, desideri, lodi, domande – anonimo', 'Sbagls, giavischs, laud, dumondas – anonim'),
    '{n} feedbacks are still waiting to be sent': ('{n} Feedbacks warten noch auf das Senden', '{n} retours attendent encore d’être envoyés', '{n} feedback attendono ancora l’invio', '{n} respostas spetgan anc da vegnir tramessas'),
    'Send now': ('Jetzt senden', 'Envoyer maintenant', 'Invia ora', 'Trametter ussa'),
    'Last error': ('Letzter Fehler', 'Dernière erreur', 'Ultimo errore', 'Ultim sbagl'),
    'Send a test feedback': ('Test-Feedback senden', 'Envoyer un retour de test', 'Invia un feedback di prova', 'Trametter ina resposta da test'),
    'for the developer: does a message reach the servers?': ('für den Entwickler: kommt eine Nachricht bei den Servern an?', 'pour le développeur : un message arrive-t-il aux serveurs ?', 'per lo sviluppatore: un messaggio arriva ai server?', 'per il svilupader: arriva in messadi tar ils servers?'),
    'wait a moment': ('einen Moment warten', 'attends un instant', 'aspetta un momento', 'spetga in mument'),
    'About MoveEye': ('Über MoveEye', 'À propos de MoveEye', 'Informazioni su MoveEye', 'Davart MoveEye'),
    'history, developer, numbers': ('Geschichte, Entwickler, Zahlen', 'histoire, développeur, chiffres', 'storia, sviluppatore, numeri', 'istorgia, svilupader, cifras'),
    'Elektro': ('Elektro', 'Elektro', 'Elektro', 'Elektro'),
    'Switzerland': ('Schweiz', 'Suisse', 'Svizzera', 'Svizra'),
    'MoveEye was born while camping, from a simple question: who keeps an eye on the tent while we sleep or are away? Instead of an expensive alarm system Elektro wanted something of his own - a small camera on a pan / tilt head that recognises wild animals and persons and quietly reports to the phone.': (
        'MoveEye ist beim Camping entstanden, aus einer einfachen Frage: Wer passt auf das Zelt auf, während wir schlafen oder unterwegs sind? Statt einer teuren Alarmanlage wollte Elektro etwas Eigenes – eine kleine Kamera auf einem Schwenk-Neige-Kopf, die Wildtiere und Personen erkennt und leise aufs Handy meldet.',
        'MoveEye est né en camping, d’une question simple : qui surveille la tente pendant que nous dormons ou sommes absents ? Plutôt qu’une alarme coûteuse, Elektro voulait quelque chose à lui – une petite caméra sur une tête orientable qui reconnaît les animaux sauvages et les personnes et prévient discrètement le téléphone.',
        'MoveEye è nato in campeggio, da una semplice domanda: chi tiene d’occhio la tenda mentre dormiamo o siamo via? Invece di un costoso impianto d’allarme Elektro voleva qualcosa di suo – una piccola telecamera su una testa orientabile che riconosce animali selvatici e persone e avvisa in silenzio il telefono.',
        'MoveEye è naschì durant il campadi, ord ina dumonda simpla: tgi fa adatg da la tenda, durant che nus durmin u essan davent? Empè d’in urden d’alarm char vuleva Elektro insatge agen – ina pitschna camera sin in chau che sa volva, che renconuscha animals selvadis e persunas ed avisa quietamain il telefonin.'),
    'The developer is Elektro from Switzerland. Elektro is a robotics developer by profession - but MoveEye was honestly built together with Claude, an AI by Anthropic. Elektro brings the ideas, the wishes and the tests on the real device, Claude writes and explains the code. Out of the joy of tinkering a small webcam script quickly became a whole system - with web page, window, 3D simulator and games for the campfire.': (
        'Der Entwickler ist Elektro aus der Schweiz. Elektro ist von Beruf Robotik-Entwickler – MoveEye ist aber, ganz ehrlich, zusammen mit Claude entstanden, einer KI von Anthropic. Elektro bringt die Ideen, die Wünsche und die Tests am echten Gerät ein, Claude schreibt und erklärt den Code. Aus Freude am Tüfteln wurde aus einem kleinen Webcam-Skript schnell ein ganzes System – mit Webseite, Fenster, 3D-Simulator und Spielen fürs Lagerfeuer.',
        'Le développeur est Elektro, de Suisse. Elektro est développeur en robotique de métier – mais MoveEye a honnêtement été créé avec Claude, une IA d’Anthropic. Elektro apporte les idées, les souhaits et les tests sur le vrai appareil, Claude écrit et explique le code. Par plaisir de bricoler, un petit script de webcam est vite devenu tout un système – avec page web, fenêtre, simulateur 3D et jeux pour le feu de camp.',
        'Lo sviluppatore è Elektro, dalla Svizzera. Elektro è sviluppatore di robotica di professione – ma MoveEye è nato, onestamente, insieme a Claude, un’IA di Anthropic. Elektro porta le idee, i desideri e i test sul vero apparecchio, Claude scrive e spiega il codice. Per il piacere di armeggiare, un piccolo script per webcam è diventato presto un intero sistema – con pagina web, finestra, simulatore 3D e giochi per il falò.',
        'Il svilupader è Elektro da la Svizra. Elektro è svilupader da robotica da professiun – ma MoveEye è sincer naschì ensemen cun Claude, ina IA dad Anthropic. Elektro porta las ideas, ils giavischs ed ils tests vi da l’apparat vair, Claude scriva ed explitga il code. Ord plaschair da pruvar ora è naschì or d’in pitschen script da webcam spert in entir sistem – cun pagina web, fanestra, simulatur 3D e gieus per il fieu da campadi.'),
    'Do you like MoveEye, or does something not work? With 💬 your message reaches Elektro directly - anonymously.': (
        'Gefällt dir MoveEye, oder klappt etwas nicht? Mit 💬 erreicht deine Nachricht Elektro direkt – anonym.',
        'MoveEye te plaît, ou quelque chose ne marche pas ? Avec 💬 ton message arrive directement chez Elektro – anonymement.',
        'Ti piace MoveEye, o qualcosa non funziona? Con 💬 il tuo messaggio arriva direttamente a Elektro – in modo anonimo.',
        'Ta plascha MoveEye, u funcziuna insatge betg? Cun 💬 cuntanscha tes messadi directamain Elektro – anonim.'),
    'For the technically interested': ('Für Technik-Interessierte', 'Pour les curieux de technique', 'Per chi si interessa di tecnica', 'Per persunas interessadas da la tecnica'),
    'One Python program (OpenCV, Flask, Tkinter) for the Raspberry Pi 5 - edited in {parts} parts, put together into one file with {lines} lines.': (
        'Ein Python-Programm (OpenCV, Flask, Tkinter) für den Raspberry Pi 5 – bearbeitet in {parts} Teilen, zusammengesetzt zu einer Datei mit {lines} Zeilen.',
        'Un programme Python (OpenCV, Flask, Tkinter) pour le Raspberry Pi 5 – modifié en {parts} parties, assemblées en un fichier de {lines} lignes.',
        'Un programma Python (OpenCV, Flask, Tkinter) per il Raspberry Pi 5 – modificato in {parts} parti, unite in un file di {lines} righe.',
        'In program Python (OpenCV, Flask, Tkinter) per il Raspberry Pi 5 – elavurà en {parts} parts, cumponì ad ina datoteca cun {lines} lingias.'),
    'Detection: movement (background model), walking pattern, AI model (SSD MobileNet, optionally an own YOLO model trained in the simulator), thermal camera (Waveshare Thermal-90).': (
        'Erkennung: Bewegung (Hintergrund-Modell), Gehmuster, KI-Modell (SSD MobileNet, auf Wunsch ein eigenes YOLO-Modell, im Simulator trainiert), Wärmebild (Waveshare Thermal-90).',
        'Détection : mouvement (modèle d’arrière-plan), démarche, modèle d’IA (SSD MobileNet, en option un propre modèle YOLO entraîné dans le simulateur), caméra thermique (Waveshare Thermal-90).',
        'Rilevamento: movimento (modello dello sfondo), andatura, modello di IA (SSD MobileNet, a scelta un proprio modello YOLO addestrato nel simulatore), termocamera (Waveshare Thermal-90).',
        'Renconuschientscha: moviment (model dal fund), moda da ir, model IA (SSD MobileNet, sin giavisch in agen model YOLO, trenà en il simulatur), maletg termic (Waveshare Thermal-90).'),
    'The 3D simulator (Godot 4, version {sim}) rebuilds the place - persons, animals, weather, night - so MoveEye can practise without real nights. The test bench measures every version with it.': (
        'Der 3D-Simulator (Godot 4, Version {sim}) baut den Platz nach – Personen, Tiere, Wetter, Nacht –, damit MoveEye ohne echte Nächte üben kann. Der Prüfstand misst damit jede Version.',
        'Le simulateur 3D (Godot 4, version {sim}) reconstruit le lieu – personnes, animaux, météo, nuit – pour que MoveEye puisse s’entraîner sans vraies nuits. Le banc d’essai mesure chaque version avec lui.',
        'Il simulatore 3D (Godot 4, versione {sim}) ricostruisce il luogo – persone, animali, meteo, notte – così MoveEye può esercitarsi senza notti vere. Il banco di prova misura ogni versione con esso.',
        'Il simulatur 3D (Godot 4, versiun {sim}) fa suenter il plaz – persunas, animals, aura, notg –, uschia che MoveEye po exercitar senza notgs veras. Il banc da prova mesira cun el mintga versiun.'),
    'Updates come signed over GitHub; push messages over ntfy; remote access over Tailscale.': (
        'Updates kommen signiert über GitHub; Push-Nachrichten über ntfy; Fernzugriff über Tailscale.',
        'Les mises à jour arrivent signées via GitHub ; les notifications via ntfy ; l’accès à distance via Tailscale.',
        'Gli aggiornamenti arrivano firmati tramite GitHub; le notifiche tramite ntfy; l’accesso remoto tramite Tailscale.',
        'Actualisaziuns vegnan suttascrittas sur GitHub; avis push sur ntfy; access a distanza sur Tailscale.'),
    'Versions in the change list': ('Versionen in der Änderungsliste', 'Versions dans la liste des modifications', 'Versioni nell’elenco delle modifiche', 'Versiuns en la glista da midadas'),
    'Lines of code': ('Zeilen Code', 'Lignes de code', 'Righe di codice', 'Lingias code'),
    'Parts': ('Teile', 'Parties', 'Parti', 'Parts'),
    'Languages': ('Sprachen', 'Langues', 'Lingue', 'Linguas'),
    '3D simulator': ('3D-Simulator', 'Simulateur 3D', 'Simulatore 3D', 'Simulatur 3D'),
    'Days since the first line': ('Tage seit der ersten Zeile', 'Jours depuis la première ligne', 'Giorni dalla prima riga', 'Dis dapi l’emprima lingia'),
    'Timeline': ('Zeitleiste', 'Chronologie', 'Cronologia', 'Cronologia'),
    'Psst … there is a hidden easter egg.': ('Psst … es gibt ein verstecktes Easter Egg.', 'Psst … il y a un easter egg caché.', 'Psst … c’è un easter egg nascosto.', 'Psst … i dat in easter egg zuppà.'),
    'The first lines: a small program reads the USB webcam of the Raspberry Pi 5 and marks movement in red - Motion Watch begins': (
        'Die ersten Zeilen: ein kleines Programm liest die USB-Webcam am Raspberry Pi 5 und markiert Bewegung rot – Motion Watch beginnt',
        'Les premières lignes : un petit programme lit la webcam USB du Raspberry Pi 5 et marque le mouvement en rouge – Motion Watch commence',
        'Le prime righe: un piccolo programma legge la webcam USB del Raspberry Pi 5 e segna il movimento in rosso – inizia Motion Watch',
        'Las emprimas lingias: in pitschen program legia la webcam USB dal Raspberry Pi 5 e marca il moviment cotschen – Motion Watch cumenza'),
    'AI marks persons and objects; web page with camera control; desktop window': (
        'KI markiert Personen und Objekte; Webseite mit Kamerasteuerung; Desktop-Fenster',
        'L’IA marque personnes et objets ; page web avec commande de la caméra ; fenêtre de bureau',
        'L’IA segna persone e oggetti; pagina web con comando della telecamera; finestra desktop',
        'IA marca persunas ed objects; pagina web cun manischament da la camera; fanestra dal computer'),
    'Thermal camera over the picture': ('Wärmebildkamera über dem Bild', 'Caméra thermique sur l’image', 'Termocamera sopra l’immagine', 'Camera termica sur il maletg'),
    'Camping: own Wi-Fi, armed / disarmed with countdown': ('Camping: eigenes WLAN, scharf / unscharf mit Countdown', 'Camping : propre Wi-Fi, armé / désarmé avec compte à rebours', 'Campeggio: Wi-Fi proprio, inserito / disinserito con conto alla rovescia', 'Campadi: agen WLAN, activà / deactivà cun dumbrar enavos'),
    'Animal diary, night report, remote access': ('Tier-Tagebuch, Nachtbericht, Fernzugriff', 'Journal des animaux, rapport de nuit, accès à distance', 'Diario degli animali, rapporto notturno, accesso remoto', 'Diari dals animals, rapport da la notg, access a distanza'),
    'Five languages (with Romansh)': ('Fünf Sprachen (mit Rumantsch)', 'Cinq langues (avec le romanche)', 'Cinque lingue (con il romancio)', 'Tschintg linguas (cun rumantsch)'),
    'Simulator inside the program': ('Simulator im Programm', 'Simulateur dans le programme', 'Simulatore nel programma', 'Simulatur en il program'),
    '3D simulator with six scenes': ('3D-Simulator mit sechs Szenen', 'Simulateur 3D avec six scènes', 'Simulatore 3D con sei scene', 'Simulatur 3D cun sis scenas'),
    'Game corner for the campfire': ('Spielecke fürs Lagerfeuer', 'Coin des jeux pour le feu de camp', 'Angolo dei giochi per il falò', 'Chantun da gieus per il fieu da campadi'),
    'Program in parts, test bench': ('Programm in Teilen, Prüfstand', 'Programme en parties, banc d’essai', 'Programma in parti, banco di prova', 'Program en parts, banc da prova'),
    'Training package for an own AI model': ('Trainingspaket für ein eigenes KI-Modell', 'Paquet d’entraînement pour un propre modèle d’IA', 'Pacchetto di addestramento per un proprio modello di IA', 'Pachet da trenament per in agen model IA'),
    'New name: MoveEye': ('Neuer Name: MoveEye', 'Nouveau nom : MoveEye', 'Nuovo nome: MoveEye', 'Num nov: MoveEye'),
    'Six tabs': ('Sechs Reiter', 'Six onglets', 'Sei schede', 'Sis tabs'),
    'AI training and realism': ('KI-Training und Realismus', 'Entraînement de l’IA et réalisme', 'Addestramento IA e realismo', 'Trenament IA e realissem'),
    'Set up the place': ('Platz einrichten', 'Aménager le lieu', 'Allestire il posto', 'Endrizzar il plaz'),
    'Controller view for phone and tablet': ('Controller-Ansicht für Handy und Tablet', 'Vue manette pour téléphone et tablette', 'Vista controller per telefono e tablet', 'Vista controller per telefonin e tablet'),
    # 4.97.1: milestones 3.40–4.87 (584 INFO_TIMELINE)
    'Workshop «Build»: build MoveEye yourself': ('Werkstatt «Bauen»: MoveEye selbst bauen', 'Atelier «Construire» : construire MoveEye soi-même', 'Officina «Costruire»: costruire MoveEye da sé', 'Lavuratori «Construir»: construir MoveEye sez'),
    'Detection much better (persons 42 % → 69 %)': ('Erkennung deutlich besser (Personen 42 % → 69 %)', 'Détection bien meilleure (personnes 42 % → 69 %)', 'Rilevamento molto migliore (persone 42 % → 69 %)', 'Identificaziun bler meglra (persunas 42 % → 69 %)'),
    'Three tracks: MoveEye, simulator, case': ('Drei Spuren: MoveEye, Simulator, Gehäuse', 'Trois pistes : MoveEye, simulateur, boîtier', 'Tre binari: MoveEye, simulatore, custodia', 'Trais fastizs: MoveEye, simulatur, chascha'),
    'Digital backpack: identify plants and animals': ('Digitaler Rucksack: Pflanzen und Tiere bestimmen', 'Sac à dos numérique : identifier plantes et animaux', 'Zaino digitale: riconoscere piante e animali', 'Satgados digital: determinar plantas e animals'),
    'QR command cards': ('QR-Befehls-Karten', 'Cartes de commande QR', 'Schede di comando QR', 'Cartas da cumond QR'),
    'Morse radio over the walkie-talkie, also without a network': ('Morse-Funk übers Funkgerät, auch ohne Netz', 'Morse par talkie-walkie, même sans réseau', 'Morse via ricetrasmittente, anche senza rete', 'Morse via apparat da radio, er senza rait'),
    'Design «Clear»': ('Design «Klar»', 'Design «Clair»', 'Design «Chiaro»', 'Design «Cler»'),
    'Time-lapse: a video every day by itself': ('Zeitraffer: jeden Tag automatisch ein Video', 'Accéléré : chaque jour une vidéo automatique', 'Timelapse: ogni giorno un video automatico', 'Temp accelerà: mintga di automaticamain in video'),
    'Topographic map of Switzerland offline': ('Topo-Karte der Schweiz offline', 'Carte topographique de la Suisse hors ligne', 'Carta topografica della Svizzera offline', 'Charta topografica da la Svizra offline'),
    'Battery X1206: cold protection, emergency charging, learned running time (4.13 / 4.18)': ('Akku X1206: Kälteschutz, Notladen, gelernte Laufzeit (4.13 / 4.18)', 'Batterie X1206 : protection contre le froid, charge de secours, autonomie apprise (4.13 / 4.18)', "Batteria X1206: protezione dal freddo, ricarica d'emergenza, autonomia appresa (4.13 / 4.18)", "Accu X1206: protecziun cunter il fraid, chargiar d'urgenza, durada emprendida (4.13 / 4.18)"),
    'New visitor page': ('Neue Besucherseite', 'Nouvelle page des visiteurs', 'Nuova pagina per i visitatori', 'Nova pagina per visitaders'),
    'Wild camping: protected areas and wildlife rest zones on the map': ('Wildcamp: Schutzgebiete und Wildruhezonen auf der Karte', 'Camping sauvage : zones protégées et zones de tranquillité sur la carte', 'Campeggio libero: aree protette e zone di tranquillità sulla carta', 'Camping selvadi: zonas protegidas e zonas da ruaus per la selvaschina sin la charta'),
    'GoPro over Bluetooth': ('GoPro über Bluetooth', 'GoPro via Bluetooth', 'GoPro via Bluetooth', 'GoPro via Bluetooth'),
    'Mode «Hiking / tour» with a tour video': ('Modus «Wandern / Tour» mit Tour-Video', 'Mode «Randonnée / tour» avec vidéo du tour', 'Modalità «Escursione / tour» con video del tour', 'Modus «Viandar / tura» cun video da la tura'),
    'Blinki controls MoveEye': ('Blinki steuert MoveEye', 'Blinki pilote MoveEye', 'Blinki comanda MoveEye', 'Blinki cumonda MoveEye'),
    'Chat with Claude, with web search': ('Chatten mit Claude mit Websuche', 'Discuter avec Claude, avec recherche web', 'Chattare con Claude, con ricerca web', 'Chattar cun Claude, cun tschertga web'),
    'Case v6 standard': ('Gehäuse v6 Standard', 'Boîtier v6 standard', 'Custodia v6 standard', 'Chascha v6 standard'),
    'Weather: rain radar, satellite, wind, forecast': ('Wetter: Regenradar, Satellit, Wind, Vorhersage', 'Météo : radar de pluie, satellite, vent, prévisions', 'Meteo: radar pioggia, satellite, vento, previsioni', 'Aura: radar da plievgia, satellit, vent, prognosa'),
    # 30.12.2026: 18.12. bis 30.12.
    'Almanac extended, in five languages': ('Almanach ergänzt, in fünf Sprachen', 'Almanach complété, en cinq langues', 'Almanacco ampliato, in cinque lingue', 'Almanac cumplettà, en tschintg linguas'),
    'Panorama and 360° photo': ('Panorama und 360°-Foto', 'Panorama et photo à 360°', 'Panorama e foto a 360°', 'Panorama e foto da 360°'),
    'Thank you, Anthropic! Over the holidays the usage of Claude went twice as far. Only this made the many new things of these days possible.': ('Danke, Anthropic! Über die Festtage reichte die Nutzung von Claude doppelt so weit. Nur dadurch wurden die vielen Neuerungen dieser Tage möglich.', 'Merci, Anthropic ! Pendant les fêtes, l’utilisation de Claude allait deux fois plus loin. C’est seulement ainsi que les nombreuses nouveautés de ces jours sont devenues possibles.', 'Grazie, Anthropic! Durante le feste l’utilizzo di Claude bastava per il doppio. Solo così sono state possibili le tante novità di questi giorni.', 'Grazia, Anthropic! Durant ils dis da festa tanschiva l’utilisaziun da Claude dubel uschè lunsch. Mo uschia èn vegnidas pussaivlas las bleras novaziuns da quests dis.'),
    '«Follow me» (in the simulator)': ('«Folge mir» (im Simulator)', '«Suis-moi» (dans le simulateur)', '«Seguimi» (nel simulatore)', '«Suonda mai» (en il simulatur)'),
    'Sheet scanner, games on the homepage': ('Blatt-Scanner, Spiele auf der Homepage', 'Scanner de feuilles, jeux sur la page d’accueil', 'Scanner di fogli, giochi sulla homepage', 'Scanner da fegls, gieus sin la homepage'),
    'Tour as a flight over the map': ('Tour als Flug über die Karte', 'Randonnée en survol de la carte', 'Escursione come volo sulla mappa', 'Tura sco sgol sur la charta'),
    '«Look around» on the 3D map': ('«Umsehen» auf der 3D-Karte', '«Regarder autour» sur la carte 3D', '«Guardarsi intorno» sulla mappa 3D', '«Guardar enturn» sin la charta 3D'),
    'Vault in the digital backpack': ('Tresor im Digitalen Rucksack', 'Coffre-fort dans le sac à dos numérique', 'Cassaforte nello zaino digitale', 'Tresor en il satgados digital'),
    'Test page: simulator and MoveEye in one window': ('Testseite: Simulator und MoveEye in einem Fenster', 'Page de test : simulateur et MoveEye dans une fenêtre', 'Pagina di prova: simulatore e MoveEye in una finestra', 'Pagina da test: simulatur e MoveEye en ina fanestra'),
    'Style «Tiles»': ('Stil «Kacheln»', 'Style «Tuiles»', 'Stile «Riquadri»', 'Stil «Quadrels»'),
    '«Last night», «Battery lasts until …», «Connection»': ('«Letzte Nacht», «Akku reicht bis …», «Verbindung»', '«La nuit dernière», «La batterie tient jusqu’à …», «Connexion»', '«La notte scorsa», «La batteria dura fino a …», «Connessione»', '«La notg passada», «L’accu tegna fin …», «Connexiun»'),
    'Game «Without a trace» (Spurlos)': ('Spiel «Spurlos»', 'Jeu «Sans laisser de trace»', 'Gioco «Senza traccia»', 'Gieu «Senza fastiz»'),
    'Menus tidied up': ('Menüs aufgeräumt', 'Menus rangés', 'Menu in ordine', 'Menus en urden'),
    'In the simulator: chapter 8 (Sim 3.153), robot Robi (Sim 3.154)': ('Im Simulator: Kapitel 8 (Sim 3.153), Roboter Robi (Sim 3.154)', 'Dans le simulateur : chapitre 8 (Sim 3.153), robot Robi (Sim 3.154)', 'Nel simulatore: capitolo 8 (Sim 3.153), robot Robi (Sim 3.154)', 'En il simulatur: chapitel 8 (Sim 3.153), robot Robi (Sim 3.154)'),
}
hx_register(_HX_INFO)


# ---- manual (fr / it / rm): at the end of the chapter «System» (de / en: 540) ----
HELP_INFO = {
    "fr": '<li>💬 <b>Retour au développeur :</b> le 💬 en haut de chaque page (aussi dans la fenêtre et le simulateur 3D) ou Plus → «Retour au développeur». Type (erreur / souhait / compliment / question), en option 1–5 étoiles et «Joindre une capture» (l’image en direct, visages floutés). Version et page sont toujours jointes. Anonyme.</li><li>ℹ️ <b>À propos de MoveEye :</b> toucher le numéro de version à côté du logo ou Plus → «À propos de MoveEye» : l’histoire, le développeur, une chronologie et quelques chiffres.</li>',
    "it": '<li>💬 <b>Feedback allo sviluppatore:</b> il 💬 in alto su ogni pagina (anche nella finestra e nel simulatore 3D) o Altro → «Feedback allo sviluppatore». Tipo (errore / desiderio / lode / domanda), a scelta 1–5 stelle e «Allegare uno screenshot» (l’immagine live, volti pixelati). Versione e pagina sono sempre incluse. Anonimo.</li><li>ℹ️ <b>Informazioni su MoveEye:</b> toccare il numero di versione accanto al logo o Altro → «Informazioni su MoveEye»: la storia, lo sviluppatore, una cronologia e qualche numero.</li>',
    "rm": '<li>💬 <b>Resposta al svilupader:</b> il 💬 sisum mintga pagina (er en la fanestra ed en il simulatur 3D) u Dapli → «Resposta al svilupader». Gener (sbagl / giavisch / laud / dumonda), sin giavisch 1–5 stailas e «Agiuntar in maletg dal visur» (il maletg live, fatschas pixeladas). Versiun e pagina van adina cun. Anonim.</li><li>ℹ️ <b>Davart MoveEye:</b> tutgar il numer da versiun sper il logo u Dapli → «Davart MoveEye»: l’istorgia, il svilupader, ina cronologia e intginas cifras.</li>',
}
for _L, _li in HELP_INFO.items():
    _d = HELP_X.get(_L) or ""
    _i = _d.find('<section id="system"')
    _j = _d.find("</ul>", _i) if _i >= 0 else -1
    if _j >= 0:
        HELP_X[_L] = _d[:_j] + _li + _d[_j:]
