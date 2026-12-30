#@ MoveEye – Teil 639zzzg: «Mehr-Stil» auf allen Seiten (Besitzer 2026-11) – Gruppen-Titel ausserhalb der Karten, Zeilen mit Symbol, Titel, einer kurzen Zeile darunter, dem Zustand und ›; ein Tipp öffnet die eigene Unterseite mit «‹ Zurück». Dazu «Schutz klar» (oben Aus / Wachsam / Voll mit einer Statuszeile, Modus-Kacheln). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: programm, web
#@ Einstieg: _pf_639zzzg() (PAGE_FILTERS), ms_tx() (5.1.1: meldet MWBAU «ms», baut gleich nach «seite», 639zzzzzzzzzzz; Seiten-Tempo 18.12.2026: paint() liest erst alle Zeilen, schreibt dann); Fenster: App._ms_fill (4.97.1: jede Gruppe eine Karte mit Symbol MS_TK_GIC, Titel, grauer Zeile)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/glut_test.py, werkzeuge/karten_test.py, werkzeuge/live_sauber_test.py, werkzeuge/mehrstil_test.py,
#@    werkzeuge/menue_faustregel_test.py, werkzeuge/menue_gruppen_test.py, ms_selftest, werkzeuge/lange_seiten_klappen_test.py,
#@    werkzeuge/einst_karten_test.py, werkzeuge/ruhig_zeigen_test.py, werkzeuge/seiten_tempo_test.py,
#@    werkzeuge/menue_aus_test.py (Fach «Ausgeschaltet», kurz wenn aus, ein Zustand, zusammengelegte Zeilen),
#@    werkzeuge/direktlink_langsam_test.py (5.38.0: Links #s=… warten, bis die Seite gebaut ist – linkWarten, 530;
#@    zu früh angetippte Karte behält ihren Inhalt: Hülle um regroup(), Besitzer 27.12.2026)
#@ Entscheide: Nichts entfernen, Karten als Zeilen mit Unterseite #ms-page; Gehtest unter Einstellungen › Erkennung,
#@    nicht mehr auf Live (Besitzer 30.11.2026); alle Untermenüs wie Radio (Besitzer 09.12.2026); Gruppen als Karten wie die Web-Seite
#@    (Besitzer 15.12.2026, Skizze, 4.97.1; im Fenster ohne Einklappen)
#@    Gruppen-Umbau (Besitzer 21.12.2026, Codewort 18:38): neue Gruppe «⏺ Aufnahme» nach Kamera & Kopf; QR-/Markier-Karten zu «Bedienung &
#@    Anzeigen» (früher «Anzeigen & Tasten»); Mover zu Zusatzgeräte; Pi-System, Warnungen, Ort & Uhr zu System & Updates; «Darstellung»
#@    Schutz › «Schutz-Werkzeuge» ohne die Verweise Gehtest, Platz einrichten, Uhrzeit/Standort/Temperatur, Selbstdiagnose (Besitzer 21.12.2026)
#@   5.18.0: im Stil «Apple» (tk_apple) die Zeilen des Fensters in Blöcken wie ST_BREAKS, Symbole auf grauem Quadrat, grosser Seitentitel (639zzzzzzzzzzzzzy)
#@   Menüs, Variante A (Besitzer 29.12.2026, Freigabe moveeye-1, nur Webseite): Fach «Ausgeschaltet» zuunterst in jeder Gruppe von Einstellungen und
#@    Schutz; aus = im Fenster nur Hauptschalter und ein Satz (.ms-kurz, HS); ein Zustand für Zeile, Fenster und Karte (MS_ZUSTAND, auch 530 mainPaint):
#@    grün = läuft wirklich, gelb = an, aber etwas fehlt, grau = aus; Wärmebild, Regen/Wind/Schwachlicht, Status-/Lade-LED je eine Zeile (MERGE).
#@    MS_PAGES bleibt unverändert (Pi-Fenster, Simulator); ms_zst() liefert /api/state, was die Zeilen sonst nicht wissen
#@   Stil «Kacheln» (Besitzer 25.12.2026): die Themen des Fensters als runde Felder in Spalten (_ka_ms_gruppe in 639zzzzzzzzzzzzzy)
# ----------------------------------------------------------------------------
# Nichts wird entfernt: die Karten / Gruppen der Seite bleiben, wie sie sind (ids, Schalter, Hüllen anderer Teile). Diese Schicht
# zeigt sie im Browser als Liste; ein Tipp hängt die Karte in die Unterseite (#ms-page) und beim Zurück an ihren Platz zurück.
# Seiten: Einstellungen (#settings, Gruppen neu: Kamera & Kopf, Aufnahme, Erkennung, Licht & Ton, Bedienung & Anzeigen, Zusatzgeräte, Akku & Strom,
# Netz & Zugang, Fragen & Assistenten, Darstellung, System & Updates – Umbau 21.12.2026), Schutz (oben die grosse Karte, dann Zeilen), Sim (die Karten der Seite), Verlauf (Statistik, Filter
# … als Zeilen über den Aufnahmen). Der Zustand jeder Zeile kommt aus EINER Funktion (MS_ST) aus Einstellung und Laufzeit-Zustand.
# Alte Links (?open=…) öffnen die passende Unterseite; die Unterseite steht in der Adresse (#s=…), «Zurück» des Browsers geht.
# 🔍 oben rechts sucht in allen Zeilen (auch in den Texten der Unterseiten) und öffnet die gefundene.
# Pi-Fenster (Tk): kommt nach der Freigabe (Zeilen -> Unterseite mit Zurück).
# ----------------------------------------------------------------------------
# the texts and the rows (one JSON literal: werkzeuge/bauen.py puts it into the data zip - the main file stays small)
MS_TEXT_JS = r"""{
"hx": {
"Switched off": [
"Ausgeschaltet",
"Désactivés",
"Spenti",
"Deactivads"
],
"Switch it on to see all settings – your values stay saved.": [
"Beim Einschalten erscheinen alle Einstellungen, deine Werte bleiben gespeichert.",
"À l’activation, tous les réglages apparaissent, tes valeurs restent enregistrées.",
"All’accensione appaiono tutte le impostazioni, i tuoi valori restano salvati.",
"Cun activar cumparan tut ils parameters, tias valurs restan memorisadas."
],
"detection off": [
"Erkennung aus",
"détection désactivée",
"rilevamento spento",
"identificaziun deactivada"
],
"no relay in use": [
"kein Relais aktiv",
"aucun relais actif",
"nessun relè attivo",
"nagin relais activ"
],
"{n} of {m} on": [
"{n} von {m} an",
"{n} sur {m} actifs",
"{n} di {m} accesi",
"{n} da {m} activs"
],
"failed": [
"fehlgeschlagen",
"échoué",
"non riuscito",
"betg reussì"
],
"searching …": [
"sucht …",
"recherche …",
"ricerca …",
"tschertga …"
],
"no cloud": [
"keine Cloud",
"pas de cloud",
"nessun cloud",
"nagin cloud"
],
"no display": [
"kein Bildschirm",
"pas d’écran",
"nessuno schermo",
"nagin visur"
],
"not running": [
"läuft nicht",
"ne tourne pas",
"non in esecuzione",
"na funcziuna betg"
],
"no picture": [
"kein Bild",
"pas d'image",
"nessuna immagine",
"nagin maletg"
],
"Rain, wind, night": [
"Regen, Wind, Nacht",
"Pluie, vent, nuit",
"Pioggia, vento, notte",
"Plievgia, vent, notg"
],
"Status & charge LED": [
"Status- & Lade-LED",
"LED d’état et de charge",
"LED di stato e di carica",
"LED da status e da chargiar"
],
"Camera & head": [
"Kamera & Kopf",
"Caméra et tête",
"Camera e testa",
"Camera e chau"
],
"Detection": [
"Erkennung",
"Détection",
"Rilevamento",
"Identificaziun"
],
"Light & sound": [
"Licht & Ton",
"Lumière et son",
"Luce e suono",
"Glisch e tun"
],
"Extra devices": [
"Zusatzgeräte",
"Appareils supplémentaires",
"Dispositivi aggiuntivi",
"Apparats supplementars"
],
"Device & battery": [
"Akku & Strom",
"Batterie et alimentation",
"Batteria e alimentazione",
"Accu e current"
],
"Network & access": [
"Netz & Zugang",
"Réseau et accès",
"Rete e accesso",
"Rait ed access"
],
"Display & language": [
"Darstellung & Sprache",
"Affichage et langue",
"Aspetto e lingua",
"Preschentaziun e lingua"
],
"Data & updates": [
"Daten & Updates",
"Données et mises à jour",
"Dati e aggiornamenti",
"Datas ed actualisaziuns"
],
"At an alarm": [
"Bei Alarm",
"En cas d’alarme",
"In caso di allarme",
"En cas d’alarm"
],
"Theft protection": [
"Diebstahlschutz",
"Protection contre le vol",
"Protezione furto",
"Protecziun cunter il fraud"
],
"Time & presence": [
"Zeit & Anwesenheit",
"Heure et présence",
"Orari e presenza",
"Temp e preschientscha"
],
"Protection tools": [
"Schutz-Werkzeuge",
"Outils de protection",
"Strumenti di protezione",
"Utensils da protecziun"
],
"Simulator": [
"Simulator",
"Simulateur",
"Simulatore",
"Simulatur"
],
"Link to the simulator": [
"Verbindung zum Simulator",
"Connexion au simulateur",
"Collegamento al simulatore",
"Colliaziun cun il simulatur"
],
"More topics": [
"Weitere",
"Autres sujets",
"Altri argomenti",
"Ulteriurs temas"
],
"Help & downloads": [
"Hilfe & Downloads",
"Aide et téléchargements",
"Aiuto e download",
"Agid e telechargiadas"
],
"Overview": [
"Übersicht",
"Vue d’ensemble",
"Panoramica",
"Survista"
],
"Cameras and devices": [
"Kameras und Geräte",
"Caméras et appareils",
"Telecamere e dispositivi",
"Cameras ed apparats"
],
"devices": [
"Geräte",
"appareils",
"dispositivi",
"apparats"
],
"on": [
"an",
"activé",
"attivo",
"en"
],
"off": [
"aus",
"désactivé",
"spento",
"ora"
],
"automatic": [
"automatisch",
"automatique",
"automatico",
"automatic"
],
"by hand": [
"von Hand",
"à la main",
"a mano",
"a maun"
],
"developer": [
"Entwickler",
"Développeur",
"Sviluppatore",
"Sviluppader"
],
"no source": [
"keine Quelle",
"pas de source",
"nessuna fonte",
"nagina funtauna"
],
"not set up": [
"nicht eingerichtet",
"pas configuré",
"non configurato",
"betg endrizzà"
],
"not connected": [
"nicht verbunden",
"non connecté",
"non collegato",
"betg collià"
],
"connected": [
"verbunden",
"connecté",
"collegato",
"collià"
],
"no head": [
"kein Kopf",
"pas de tête",
"nessuna testa",
"nagin chau"
],
"ready": [
"bereit",
"prêt",
"pronto",
"pront"
],
"follows persons": [
"folgt Personen",
"suit les personnes",
"segue le persone",
"suonda persunas"
],
"emergency stop": [
"Not-Aus",
"Arrêt d’urgence",
"Arresto d’emergenza",
"Stop d’urgenza"
],
"no motor driver": [
"kein Motortreiber",
"pas de pilote moteur",
"nessun driver motore",
"nagin driver da motor"
],
"model missing": [
"Modell fehlt",
"modèle manquant",
"modello mancante",
"model manca"
],
"no light connected": [
"kein Licht gewählt",
"pas de lumière choisie",
"nessuna luce scelta",
"nagina glisch tschernida"
],
"no loudspeaker": [
"kein Lautsprecher",
"pas de haut-parleur",
"nessun altoparlante",
"nagin autpledader"
],
"no microphone": [
"kein Mikrofon",
"pas de micro",
"nessun microfono",
"nagin microfon"
],
"no sensor": [
"kein Fühler",
"pas de capteur",
"nessun sensore",
"nagin sensur"
],
"no battery": [
"kein Akku",
"pas de batterie",
"nessuna batteria",
"nagin accu"
],
"saving now": [
"spart gerade",
"économise",
"sta risparmiando",
"spargna ussa"
],
"active": [
"aktiv",
"actif",
"attivo",
"activ"
],
"password set": [
"Passwort gesetzt",
"mot de passe défini",
"password impostata",
"pled-clav fixà"
],
"no password": [
"kein Passwort",
"pas de mot de passe",
"nessuna password",
"nagin pled-clav"
],
"hotspot on": [
"Hotspot an",
"hotspot activé",
"hotspot attivo",
"hotspot en"
],
"not available": [
"nicht verfügbar",
"non disponible",
"non disponibile",
"betg disponibel"
],
"camera": [
"Kamera",
"caméra",
"telecamera",
"camera"
],
"cameras": [
"Kameras",
"caméras",
"telecamere",
"cameras"
],
"relay": [
"Relais",
"relais",
"relè",
"relais"
],
"sensors": [
"Sensoren",
"capteurs",
"sensori",
"sensurs"
],
"schedules active": [
"Zeitpläne aktiv",
"horaires actifs",
"orari attivi",
"plans activs"
],
"here": [
"da",
"là",
"qui",
"qua"
],
"away": [
"weg",
"absent",
"via",
"davent"
],
"night vision": [
"Nachtsicht",
"vision nocturne",
"visione notturna",
"vista da notg"
],
"paused": [
"pausiert",
"en pause",
"in pausa",
"en pausa"
],
"quiet hours": [
"Ruhezeit",
"heures calmes",
"ore di quiete",
"uras da ruaus"
],
"time ok": [
"Uhrzeit stimmt",
"heure correcte",
"ora corretta",
"ura correcta"
],
"check the time": [
"Uhrzeit prüfen",
"vérifier l’heure",
"controlla l’ora",
"controllar l’ura"
],
"ready to install": [
"bereit zum Installieren",
"prête à installer",
"pronto da installare",
"pront per installar"
],
"‹ Back": [
"‹ Zurück",
"‹ Retour",
"‹ Indietro",
"‹ Enavos"
],
"Search all settings": [
"Alle Einstellungen durchsuchen",
"Chercher dans tous les réglages",
"Cerca in tutte le impostazioni",
"Tschertgar en tut las configuraziuns"
],
"Nothing found": [
"Nichts gefunden",
"Rien trouvé",
"Nessun risultato",
"Nagut chattà"
],
"all ok": [
"alles ok",
"tout est en ordre",
"tutto ok",
"tut en urden"
],
"on mains power": [
"am Strom",
"sur secteur",
"alla rete",
"a la rait"
],
"1 problem": [
"1 Problem",
"1 problème",
"1 problema",
"1 problem"
],
"problems": [
"Probleme",
"problèmes",
"problemi",
"problems"
],
"1 hint": [
"1 Hinweis",
"1 remarque",
"1 nota",
"1 indicaziun"
],
"hints": [
"Hinweise",
"remarques",
"note",
"indicaziuns"
],
"Fix": [
"Beheben",
"Corriger",
"Correggi",
"Curreger"
],
"Protection assistant, test and PIN": [
"Schutz-Assistent, Test und PIN",
"Assistant, test et PIN",
"Assistente, test e PIN",
"Assistent, test e PIN"
],
"Siren and absence": [
"Sirene und Abwesenheit",
"Sirène et absence",
"Sirena e assenza",
"Sirena ed absenza"
],
"Device: tamper and backup": [
"Sabotage & Sicherung",
"Sabotage et sauvegarde",
"Sabotaggio e backup",
"Sabotascha e segirezza"
],
"Time, place, temperature": [
"Uhrzeit, Standort, Temperatur",
"Heure, lieu, température",
"Ora, luogo, temperatura",
"Ura, lieu, temperatura"
],
"Walk test": [
"Gehtest",
"Test de marche",
"Test di camminata",
"Test da chaminar"
],
"Set up the place": [
"Platz einrichten",
"Installer l’emplacement",
"Imposta il posto",
"Endrizzar il lieu"
],
"Zones": [
"Zonen",
"Zones",
"Zone",
"Zonas"
],
"Cameras": [
"Kameras",
"Caméras",
"Telecamere",
"Cameras"
],
"Gehtest and tips": [
"Gehtest & Tipps",
"Test de marche et astuces",
"Test di camminata e consigli",
"Test da chaminar e cussegls"
],
"Tips & tricks": [
"Tipps & Tricks",
"Astuces",
"Consigli e trucchi",
"Cussegls e tricks"
],
"Symbols": [
"Symbole",
"Symboles",
"Simboli",
"Simbols"
],
"coloured": [
"farbig",
"en couleur",
"a colori",
"colurads"
],
"plain": [
"schlicht",
"simples",
"semplici",
"simpels"
],
"Sub-pages": [
"Unterseiten",
"Sous-pages",
"Sottopagine",
"Sutpaginas"
],
"Displays & buttons": [
"Anzeigen & Tasten",
"Affichages et touches",
"Indicatori e tasti",
"Indicaturs e tastas"
],
"Questions & assistants": [
"Fragen & Assistenten",
"Questions et assistants",
"Domande e assistenti",
"Dumondas ed assistents"
],
"System & updates": [
"System & Updates",
"Système et mises à jour",
"Sistema e aggiornamenti",
"Sistem ed actualisaziuns"
],
"Password & users": [
"Passwort & Benutzer",
"Mot de passe et utilisateurs",
"Password e utenti",
"Pled-clav ed utilisaders"
],
"Warnings": [
"Warnungen",
"Avertissements",
"Avvisi",
"Avertiments"
],
"Status LED": [
"Status-LED",
"LED d’état",
"LED di stato",
"LED da status"
],
"Log": [
"Protokoll",
"Journal",
"Registro",
"Protocol"
],
"Head": [
"Kopf",
"Tête",
"Testa",
"Chau"
],
"Automation": [
"Automatik",
"Automatisme",
"Automatismo",
"Automatica"
],
"Safety": [
"Sicherheit",
"Sécurité",
"Sicurezza",
"Segirezza"
],
"Recording": [
"Aufnahme",
"Enregistrement",
"Registrazione",
"Registraziun"
],
"Controls & displays": [
"Bedienung & Anzeigen",
"Commandes et affichages",
"Comandi e indicatori",
"Commonds ed indicaturs"
],
"Display": [
"Darstellung",
"Affichage",
"Visualizzazione",
"Preschentaziun"
],
"Pi system": [
"Pi-System",
"Système du Pi",
"Sistema del Pi",
"Sistem dal Pi"
]
},
"dx": {
"d:wetter": [
"Weniger Fehlalarme bei Wetter und Nacht",
"Moins de fausses alarmes par mauvais temps et la nuit",
"Meno falsi allarmi con maltempo e di notte",
"Main faussas alarms cun trid’aura e la notg"
],
"d:leds": [
"Schutz und Akkustand als Farbe",
"Protection et batterie en couleur",
"Protezione e batteria come colore",
"Protecziun ed accu sco colur"
],
"d:source": [
"Woher das Bild kommt",
"D’où vient l’image",
"Da dove arriva l’immagine",
"Danunder che il maletg vegn"
],
"d:cams": [
"Alle Kameras, hinzufügen, andere MoveEye",
"Toutes les caméras, ajouter, autres MoveEye",
"Tutte le telecamere, aggiungere, altri MoveEye",
"Tut las cameras, agiuntar, auters MoveEye"
],
"d:servo": [
"Drehen, Grenzen, Grundstellung, folgen",
"Rotation, limites, position de base, suivre",
"Rotazione, limiti, posizione base, seguire",
"Volver, cunfins, posiziun da basa, suandar"
],
"d:patrol": [
"Der Kopf schaut reihum",
"La tête regarde à tour de rôle",
"La testa guarda a turno",
"Il chau guarda per rotaziun"
],
"d:mover": [
"Raupen-Fahrwerk",
"Châssis à chenilles",
"Telaio a cingoli",
"Chassis cun chadainas"
],
"d:timelapse": [
"Ein Bild alle paar Minuten",
"Une image toutes les quelques minutes",
"Un’immagine ogni pochi minuti",
"In maletg mintga paucs minuts"
],
"d:qr": [
"Befehle per QR-Karte",
"Commandes par carte QR",
"Comandi con scheda QR",
"Cumonds cun carta QR"
],
"d:camfine": [
"Alle Feineinstellungen von Kamera und Kopf",
"Tous les réglages fins caméra et tête",
"Tutte le regolazioni fini",
"Tut las configuraziuns finas"
],
"d:tune": [
"Geführt prüfen und verbessern",
"Vérifier et améliorer, guidé",
"Verificare e migliorare, guidato",
"Controllar e meglierar, guidà"
],
"d:profile": [
"Wie empfindlich MoveEye ist",
"Sensibilité de MoveEye",
"Quanto è sensibile MoveEye",
"Quant sensibel che MoveEye è"
],
"d:detection": [
"Bewegung und Personen im Bild",
"Mouvement et personnes",
"Movimento e persone",
"Moviment e persunas"
],
"d:ai": [
"Personen, Tiere, Fahrzeuge erkennen",
"Reconnaître personnes, animaux, véhicules",
"Riconoscere persone, animali, veicoli",
"Renconuscher persunas, animals, vehichels"
],
"d:thermal": [
"Wärmebild: Alarm, Bild, Kamera",
"Thermique : alarme, image, caméra",
"Termico: allarme, immagine, telecamera",
"Termic: alarm, maletg, camera"
],
"d:thalarm": [
"Alarm bei Wärme",
"Alarme à la chaleur",
"Allarme al calore",
"Alarm tar chalur"
],
"d:thview": [
"Farben und Darstellung",
"Couleurs et affichage",
"Colori e visualizzazione",
"Colurs e preschentaziun"
],
"d:thcam": [
"Anschluss und Ausrichtung",
"Connexion et orientation",
"Collegamento e orientamento",
"Colliaziun ed orientaziun"
],
"d:walk": [
"Gehen erkennen statt Wackeln",
"Reconnaître la marche",
"Riconoscere il camminare",
"Renconuscher il chaminar"
],
"d:car": [
"Vorbeifahrende Autos ignorieren",
"Ignorer les voitures",
"Ignorare le auto",
"Ignorar autos"
],
"d:rain": [
"Weniger Fehlalarme bei Regen",
"Moins de fausses alarmes sous la pluie",
"Meno falsi allarmi con la pioggia",
"Main faussas alarms cun plievgia"
],
"d:wind": [
"Weniger Fehlalarme bei Wind",
"Moins de fausses alarmes avec le vent",
"Meno falsi allarmi con il vento",
"Main faussas alarms cun vent"
],
"d:lowlight": [
"Dämmerung und Nacht",
"Crépuscule et nuit",
"Crepuscolo e notte",
"Crepuscul e notg"
],
"d:autotune": [
"Stellt sich selbst nach",
"Se règle tout seul",
"Si regola da solo",
"Sa regla sez"
],
"d:lights": [
"Weisses Licht und Infrarot",
"Lumière blanche et infrarouge",
"Luce bianca e infrarossi",
"Glisch alva ed infracotschen"
],
"d:led": [
"Farben der LED, Tasten",
"Couleurs de la LED, boutons",
"Colori del LED, tasti",
"Colurs da la LED, tastas"
],
"d:spk": [
"Sirene, Stimme, Klang",
"Sirène, voix, son",
"Sirena, voce, suono",
"Sirena, vusch, tun"
],
"d:mic": [
"Geräusch-Alarm und Hören",
"Alarme sonore et écoute",
"Allarme rumore e ascolto",
"Alarm da canera ed udir"
],
"d:clap": [
"Zweimal klatschen schaltet",
"Deux claquements commutent",
"Due battiti accendono",
"Dus clappads cumbinan"
],
"d:bless": [
"Antwortet aufs Niesen",
"Répond aux éternuements",
"Risponde agli starnuti",
"Respunda a starnidas"
],
"d:wake": [
"Weckt dich sanft",
"Te réveille en douceur",
"Ti sveglia dolcemente",
"Ta dasdescha plaun"
],
"d:relay": [
"Schaltet Geräte bei Alarm",
"Commute des appareils",
"Comanda dispositivi",
"Cumonda apparats"
],
"d:sensors": [
"Bewegungsmelder, Türkontakt …",
"Détecteur, contact de porte …",
"Rilevatore, contatto porta …",
"Detectur, contact da porta …"
],
"d:storm": [
"Luftdruck und Wind",
"Pression et vent",
"Pressione e vento",
"Pressiun e vent"
],
"d:gps": [
"Standort und Diebstahl",
"Position et vol",
"Posizione e furto",
"Posiziun e fraud"
],
"d:smalltv": [
"Kleiner Bildschirm (SmallTV)",
"Petit écran (SmallTV)",
"Piccolo schermo (SmallTV)",
"Pitschen visur (SmallTV)"
],
"d:batt": [
"Ladung, Laufzeit, Warnungen",
"Charge, autonomie, alertes",
"Carica, autonomia, avvisi",
"Chargia, durada, avertiments"
],
"d:eco": [
"Weniger Strom in ruhigen Zeiten",
"Moins de courant au calme",
"Meno corrente nei momenti calmi",
"Main current en temps quiets"
],
"d:solar": [
"Strom vom Panel messen",
"Mesurer le courant du panneau",
"Misurare la corrente del pannello",
"Mesirar il current dal panel"
],
"d:system": [
"Prozessor, Speicher, Neustart",
"Processeur, mémoire, redémarrage",
"Processore, memoria, riavvio",
"Processur, memoria, reaviar"
],
"d:warn": [
"Hitze, Spannung, Speicher",
"Chaleur, tension, mémoire",
"Calore, tensione, memoria",
"Chalur, tensiun, memoria"
],
"d:setup": [
"Ort, Uhrzeit, Zeitzone",
"Lieu, heure, fuseau",
"Luogo, ora, fuso",
"Lieu, ura, zona"
],
"d:wifi": [
"WLAN und eigener Hotspot",
"Wi-Fi et hotspot",
"Wi-Fi e hotspot",
"WLAN e hotspot"
],
"d:stream": [
"Live-Bild im Browser",
"Image en direct",
"Immagine dal vivo",
"Maletg live"
],
"d:guest": [
"Link nur zum Zuschauen",
"Lien pour regarder",
"Link solo per guardare",
"Colliaziun mo per guardar"
],
"d:mqtt": [
"Home Assistant, MQTT",
"Home Assistant, MQTT",
"Home Assistant, MQTT",
"Home Assistant, MQTT"
],
"d:security": [
"Passwort, Benutzer, https",
"Mot de passe, utilisateurs, https",
"Password, utenti, https",
"Pled-clav, utilisaders, https"
],
"d:devhelp": [
"Name, Symbol, Hilfe",
"Nom, icône, aide",
"Nome, icona, aiuto",
"Num, simbol, agid"
],
"d:appicon": [
"Symbol auf dem Handy",
"Icône sur le téléphone",
"Icona sul telefono",
"Simbol sin il telefonin"
],
"d:rucksack": [
"Fotos und Dateien teilen",
"Partager photos et fichiers",
"Condividere foto e file",
"Parter fotos e datotecas"
],
"d:updates": [
"Neue Versionen",
"Nouvelles versions",
"Nuove versioni",
"Novas versiuns"
],
"d:log": [
"Was wichtig war",
"Ce qui était important",
"Cosa è stato importante",
"Tge ch’era impurtant"
],
"d:factory": [
"Einrichtung, Werkseinstellungen",
"Configuration, réglages d’usine",
"Configurazione, impostazioni di fabbrica",
"Endrizzament, configuraziuns da fabrica"
],
"d:chain": [
"Person → Push → Licht → Aufnahme → Sirene",
"Personne → push → lumière → vidéo → sirène",
"Persona → push → luce → video → sirena",
"Persuna → push → glisch → video → sirena"
],
"d:push": [
"Nachrichten aufs Handy",
"Messages sur le téléphone",
"Messaggi sul telefono",
"Messadis sin il telefonin"
],
"d:deter": [
"Licht und Klang gegen Besucher",
"Lumière et son contre les visiteurs",
"Luce e suono contro i visitatori",
"Glisch e tun cunter visitaders"
],
"d:rec": [
"Videos bei Alarm",
"Vidéos en cas d’alarme",
"Video in caso di allarme",
"Videos en cas d’alarm"
],
"d:report": [
"Am Morgen eine Zusammenfassung",
"Un résumé le matin",
"Un riassunto al mattino",
"In resumaziun la damaun"
],
"d:theft": [
"Anheben, Kippen, Strom weg",
"Soulever, basculer, coupure",
"Sollevare, inclinare, corrente",
"Auzar, sbassar, current davent"
],
"d:refscan": [
"Fotos der bewachten Dinge",
"Photos des objets gardés",
"Foto degli oggetti sorvegliati",
"Fotos da las chaussas survegliadas"
],
"d:backup": [
"Bilder weg vom Gerät",
"Images hors de l’appareil",
"Immagini fuori dal dispositivo",
"Maletgs davent da l’apparat"
],
"d:zones": [
"Wo Alarm gilt, wo nicht",
"Où l’alarme compte",
"Dove vale l’allarme",
"Nua che l’alarm vala"
],
"d:sched": [
"Zu festen Zeiten an / aus",
"Marche / arrêt à heures fixes",
"Acceso / spento a orari fissi",
"En / ora a temps fixs"
],
"d:night": [
"Wann Nacht ist",
"Quand c’est la nuit",
"Quando è notte",
"Cura ch’igl è notg"
],
"d:presence": [
"Bist du da oder weg?",
"Es-tu là ou absent ?",
"Sei qui o via?",
"Es ti qua u davent?"
],
"d:guests": [
"Gäste kommen: kein Alarm, Licht führt",
"Des invités arrivent : pas d’alarme, la lumière guide",
"Arrivano ospiti: nessun allarme, la luce guida",
"Giasts vegnan: nagin alarm, la glisch maina"
],
"d:camping": [
"Einschalten, eigenes WLAN",
"Mise en marche, Wi-Fi propre",
"Accensione, Wi-Fi proprio",
"Activar, agen WLAN"
],
"d:tools": [
"Assistent, Schutz testen, PIN",
"Assistant, tester, PIN",
"Assistente, test, PIN",
"Assistent, testar, PIN"
],
"d:siren": [
"Sirene nach … s, Handy weg = an",
"Sirène après … s, téléphone absent = marche",
"Sirena dopo … s, telefono via = acceso",
"Sirena suenter … s, telefonin davent = en"
],
"d:device": [
"Sabotage-Prüfung, Sicherung",
"Contrôle sabotage, sauvegarde",
"Controllo sabotaggio, backup",
"Controlla da sabotascha, segirezza"
],
"d:walktest": [
"Wie weit sieht MoveEye dich?",
"Jusqu’où MoveEye te voit ?",
"Fin dove ti vede MoveEye?",
"Fin nua che MoveEye ta vesa?"
],
"d:place": [
"Zelt, Weg, Feuer einzeichnen",
"Tente, chemin, feu",
"Tenda, sentiero, fuoco",
"Tenda, senda, fieu"
],
"d:where": [
"Uhrzeit, Standort, Fühler",
"Heure, lieu, capteur",
"Ora, luogo, sensore",
"Ura, lieu, sensur"
],
"d:health": [
"Alle Prüfungen auf einen Blick",
"Tous les contrôles d’un coup d’œil",
"Tutti i controlli a colpo d’occhio",
"Tut ils controls d’in sguard"
],
"d:simconn": [
"Adresse, selbst finden, Firewall",
"Adresse, recherche, pare-feu",
"Indirizzo, ricerca, firewall",
"Adressa, tschertgar, firewall"
],
"d:simstatus": [
"Bilder, Antwortzeit, Meldungen",
"Images, temps de réponse, messages",
"Immagini, tempo di risposta, messaggi",
"Maletgs, temp da resposta, messadis"
],
"d:simhub": [
"Welt, Wetter, Besucher",
"Monde, météo, visiteurs",
"Mondo, meteo, visitatori",
"Mund, aura, visitaders"
],
"d:simtools": [
"Werkzeuge des Simulators",
"Outils du simulateur",
"Strumenti del simulatore",
"Utensils dal simulatur"
],
"d:simperf": [
"Weniger Bilder, weniger CPU",
"Moins d’images, moins de CPU",
"Meno immagini, meno CPU",
"Main maletgs, main CPU"
],
"d:simset": [
"Was MoveEye in der Simulation tut",
"Ce que fait MoveEye en simulation",
"Cosa fa MoveEye nella simulazione",
"Tge che MoveEye fa en la simulaziun"
],
"d:simhelp": [
"So funktioniert es",
"Comment ça marche",
"Come funziona",
"Co che quai funcziuna"
],
"d:simhp": [
"Rechner für die Simulation",
"Ordinateur de la simulation",
"Computer della simulazione",
"Computer da la simulaziun"
],
"d:stats": [
"Wann etwas los war",
"Quand il y a eu du mouvement",
"Quando è successo qualcosa",
"Cura ch’i ha dà insatge"
],
"d:filter": [
"Datum, Art, Kamera",
"Date, type, caméra",
"Data, tipo, telecamera",
"Data, gener, camera"
],
"d:loop": [
"Daueraufnahme",
"Enregistrement continu",
"Registrazione continua",
"Registraziun cuntinuanta"
],
"d:addcam": [
"Suchen, USB, Netzwerk-Kamera",
"Chercher, USB, caméra réseau",
"Cerca, USB, telecamera di rete",
"Tschertgar, USB, camera da rait"
],
"d:fleet": [
"Alle Geräte zusammen ein / aus",
"Tous les appareils ensemble",
"Tutti i dispositivi insieme",
"Tut ils apparats ensemen"
],
"d:fa": [
"Fehlalarme: Vorschläge",
"Fausses alertes : propositions",
"Falsi allarmi: proposte",
"Falss alarms: propostas"
],
"d:map": [
"Aufnahmen auf der Karte",
"Enregistrements sur la carte",
"Registrazioni sulla mappa",
"Registraziuns sin la charta"
],
"d:zf": [
"Bilder für «Damals / Jetzt» sammeln",
"Collecter des images «autrefois / maintenant»",
"Raccogliere immagini «allora / adesso»",
"Rimnar maletgs «lura / ussa»"
],
"d:tips": [
"Kurze Hilfen zu dieser Seite",
"Petites aides pour cette page",
"Brevi aiuti per questa pagina",
"Curts agids per questa pagina"
],
"d:icons": [
"Farbig oder schlicht, grüner Punkt = an",
"En couleur ou simples, point vert = activé",
"A colori o semplici, punto verde = attivo",
"Colurads u simpels, punct verd = activ"
],
"d:sheet": [
"Über der Seite oder als ganze Seite",
"Par-dessus la page ou en page entière",
"Sopra la pagina o a pagina intera",
"Sur la pagina u sco pagina entira"
],
"d:head": [
"Drehen, Grenzen, Grundstellung, folgen",
"Rotation, limites, position de base, suivre",
"Rotazione, limiti, posizione base, seguire",
"Volver, cunfins, posiziun da basa, suandar"
],
"d:auto": [
"Umschauen, Ruhestellung, Übersichtskamera",
"Regarder autour, position de repos, caméra d’ensemble",
"Guardarsi intorno, posizione di riposo, telecamera panoramica",
"Guardar enturn, posiziun da pausa, camera da survista"
],
"d:safety": [
"Tempo, Not-Halt, Wächter",
"Vitesse, arrêt d’urgence, surveillance",
"Velocità, arresto d’emergenza, sorveglianza",
"Sveltezza, stop d’urgenza, guardian"
],
"d:marker": [
"Karten, die MoveEye einen Ort zeigen",
"Cartes qui montrent un endroit à MoveEye",
"Carte che mostrano un luogo a MoveEye",
"Cartas che mussan in lieu a MoveEye"
],
"d:ledonly": [
"Farben, Signale, Helligkeit",
"Couleurs, signaux, luminosité",
"Colori, segnali, luminosità",
"Colurs, signals, clerezza"
],
"d:buttons": [
"Taste Schutz, Quittieren, lang drücken",
"Touche protection, acquitter, appui long",
"Tasto protezione, conferma, pressione lunga",
"Tasta protecziun, quittar, smatgar ditg"
],
"d:cled": [
"Akkustand als Farbe",
"Niveau de batterie en couleur",
"Livello della batteria come colore",
"Stadi da l’accu sco colur"
],
"d:morse": [
"Dauer, Tempo, Empfang",
"Durée, vitesse, réception",
"Durata, velocità, ricezione",
"Durada, sveltezza, retschavida"
],
"d:sim": [
"Nacht-Testlauf, Trainings-Nacht, Rover",
"Test de nuit, nuit d’entraînement, rover",
"Test notturno, notte di allenamento, rover",
"Test da notg, notg da trenament, rover"
],
"d:remote": [
"Tailscale, öffentlicher Spiel-Link",
"Tailscale, lien de jeu public",
"Tailscale, link di gioco pubblico",
"Tailscale, link da gieu public"
],
"d:applehome": [
"Apple Home (HomeKit)",
"Apple Home (HomeKit)",
"Apple Home (HomeKit)",
"Apple Home (HomeKit)"
],
"d:blinki": [
"Auslöser, Vorlesen, Kerne",
"Déclencheurs, lecture, cœurs",
"Attivatori, lettura, core",
"Activaders, leger ad aut, cores"
],
"d:bsteuern": [
"Was Blinki darf, Bestätigung",
"Ce que Blinki peut faire, confirmation",
"Cosa può fare Blinki, conferma",
"Tge che Blinki dastga, confermaziun"
],
"d:claude": [
"Werkzeuge, Dateien, Internet, Sprechen",
"Outils, fichiers, internet, parler",
"Strumenti, file, internet, parlare",
"Utensils, datotecas, internet, discurrer"
],
"d:guide": [
"Claude-Führer auf jeder Seite",
"Guide Claude sur chaque page",
"Guida Claude su ogni pagina",
"Guid Claude sin mintga pagina"
],
"d:cloud": [
"Dienst, Modell, Schlüssel, Kosten",
"Service, modèle, clé, coûts",
"Servizio, modello, chiave, costi",
"Servetsch, model, clav, custs"
],
"d:homepage": [
"Webspace, was hochgeht, automatisch",
"Hébergement, ce qui est envoyé, automatique",
"Spazio web, cosa viene caricato, automatico",
"Spazi web, tge che vegn chargià, automatic"
],
"d:dev": [
"Entwickler-Werkzeuge, Servo-Treiber, Homepage",
"Outils de développement, pilote servo, page d’accueil",
"Strumenti per sviluppatori, driver servo, homepage",
"Utensils da svilup, driver servo, pagina d’entrada"
],
"d:to:walktest": [
"→ Einstellungen › Erkennung",
"→ Réglages › Détection",
"→ Impostazioni › Rilevamento",
"→ Parameters › Identificaziun"
],
"d:to:rec": [
"→ Einstellungen › Aufnahme",
"→ Réglages › Enregistrement",
"→ Impostazioni › Registrazione",
"→ Parameters › Registraziun"
],
"d:to:place": [
"→ Schutz › Platz einrichten",
"→ Protection › Installer l’emplacement",
"→ Protezione › Preparare il posto",
"→ Protecziun › Endrizzar il lieu"
],
"d:to:zones": [
"→ Schutz › Zonen",
"→ Protection › Zones",
"→ Protezione › Zone",
"→ Protecziun › Zonas"
],
"d:to:cams": [
"→ Einstellungen › Kameras",
"→ Réglages › Caméras",
"→ Impostazioni › Telecamere",
"→ Parameters › Cameras"
],
"d:to:log": [
"→ Verlauf › Protokoll",
"→ Historique › Journal",
"→ Cronologia › Registro",
"→ Istorgia › Protocol"
],
"d:to:setup": [
"→ System & Updates › Ort & Uhr",
"→ Système et mises à jour › Lieu & heure",
"→ Sistema e aggiornamenti › Luogo & ora",
"→ Sistem ed actualisaziuns › Lieu & ura"
]
},
"en": {
"d:wetter": "Fewer false alarms in bad weather and at night",
"d:leds": "Protection and battery level as a colour",
"d:source": "Where the picture comes from",
"d:cams": "All cameras, add one, other MoveEye",
"d:servo": "Turning, limits, home position, follow",
"d:patrol": "The head looks around in turn",
"d:mover": "Tracked chassis",
"d:timelapse": "One picture every few minutes",
"d:qr": "Commands by QR card",
"d:camfine": "All fine settings of camera and head",
"d:tune": "Check and improve, guided",
"d:profile": "How sensitive MoveEye is",
"d:detection": "Movement and persons in the picture",
"d:ai": "Recognise persons, animals, vehicles",
"d:thermal": "Thermal: alarm, picture, camera",
"d:thalarm": "Alarm on warmth",
"d:thview": "Colours and view",
"d:thcam": "Connection and direction",
"d:walk": "Walking instead of swaying",
"d:car": "Ignore passing cars",
"d:rain": "Fewer false alarms in the rain",
"d:wind": "Fewer false alarms in the wind",
"d:lowlight": "Dusk and night",
"d:autotune": "Adjusts itself",
"d:lights": "White light and infrared",
"d:led": "LED colours, buttons",
"d:spk": "Siren, voice, sound",
"d:mic": "Noise alarm and listening",
"d:clap": "Two claps switch",
"d:bless": "Answers a sneeze",
"d:wake": "Wakes you gently",
"d:relay": "Switches devices at an alarm",
"d:sensors": "Motion detector, door contact …",
"d:storm": "Air pressure and wind",
"d:gps": "Position and theft",
"d:smalltv": "Small screen (SmallTV)",
"d:batt": "Charge, run time, warnings",
"d:eco": "Less power in quiet times",
"d:solar": "Measure the panel current",
"d:system": "Processor, memory, restart",
"d:warn": "Heat, voltage, memory",
"d:setup": "Place, time, time zone",
"d:wifi": "Wi-Fi and own hotspot",
"d:stream": "Live picture in the browser",
"d:guest": "A link only to watch",
"d:mqtt": "Home Assistant, MQTT",
"d:security": "Password, users, https",
"d:devhelp": "Name, icon, help",
"d:appicon": "Icon on the phone",
"d:rucksack": "Share photos and files",
"d:updates": "New versions",
"d:log": "What was important",
"d:factory": "Setup, factory settings",
"d:chain": "Person → push → light → recording → siren",
"d:push": "Messages to the phone",
"d:deter": "Light and sound against visitors",
"d:rec": "Videos at an alarm",
"d:report": "A summary in the morning",
"d:theft": "Lifted, tilted, power gone",
"d:refscan": "Photos of the guarded things",
"d:backup": "Pictures away from the device",
"d:zones": "Where an alarm counts",
"d:sched": "On / off at fixed times",
"d:night": "When it is night",
"d:presence": "Are you here or away?",
"d:guests": "Guests come: no alarm, the light guides",
"d:camping": "Switching on, own Wi-Fi",
"d:tools": "Assistant, test the protection, PIN",
"d:siren": "Siren after … s, phone gone = on",
"d:device": "Tamper check, backup",
"d:walktest": "How far does MoveEye see you?",
"d:place": "Draw tent, path, fire",
"d:where": "Time, place, sensor",
"d:health": "All checks at a glance",
"d:simconn": "Address, find by itself, firewall",
"d:simstatus": "Pictures, response time, messages",
"d:simhub": "World, weather, visitors",
"d:simtools": "Tools of the simulator",
"d:simperf": "Fewer pictures, less CPU",
"d:simset": "What MoveEye does in the simulation",
"d:simhelp": "How it works",
"d:simhp": "Computer of the simulation",
"d:stats": "When something happened",
"d:filter": "Date, kind, camera",
"d:addcam": "Search, USB, network camera",
"d:fleet": "All devices on / off together",
"d:loop": "Continuous recording",
"d:fa": "False alarms: suggestions",
"d:map": "Recordings on the map",
"d:zf": "Collect pictures for «then / now»",
"d:tips": "Short help for this page",
"d:icons": "Coloured or plain, green dot = on",
"d:sheet": "Over the page or as a full page",
"d:head": "Turning, limits, home position, follow",
"d:auto": "Look around, rest position, overview camera",
"d:safety": "Speed, emergency stop, watchdog",
"d:marker": "Cards that mark a place for MoveEye",
"d:ledonly": "Colours, signals, brightness",
"d:buttons": "Protection button, acknowledge, long press",
"d:cled": "Battery level as a colour",
"d:morse": "Duration, speed, receiving",
"d:sim": "Night test run, training night, rover",
"d:remote": "Tailscale, public game link",
"d:applehome": "Apple Home (HomeKit)",
"d:blinki": "Triggers, reading aloud, cores",
"d:bsteuern": "What Blinki may do, confirmation",
"d:claude": "Tools, files, internet, speaking",
"d:guide": "Claude guide on every page",
"d:cloud": "Service, model, key, costs",
"d:homepage": "Web space, what goes up, automatically",
"d:dev": "Developer tools, servo driver, homepage",
"d:to:walktest": "→ Settings › Detection",
"d:to:rec": "→ Settings › Recording",
"d:to:place": "→ Protection › Set up the place",
"d:to:zones": "→ Protection › Zones",
"d:to:cams": "→ Settings › Cameras",
"d:to:log": "→ History › Log",
"d:to:setup": "→ System & updates › Place & clock"
},
"pages": {
"settings": [
[
"Camera & head",
[
[
"source",
"d:source",
"source"
],
[
"@cams",
"d:to:cams",
"cams",
"📷",
"Cameras",
"/cams"
],
[
"sec:Camera / Servos",
"d:head",
"servo",
"🕹️",
"Head"
],
[
"sec:Automatic head movement",
"d:auto",
"",
"🪄",
"Automation"
],
[
"sec:Servo motion & safety",
"d:safety",
"",
"🛑",
"Safety"
],
[
"sec:Patrol",
"d:patrol",
"patrol"
],
[
"~grp:camera",
"d:camfine",
""
]
]
],
[
"Recording",
[
[
"sec:Recording",
"d:rec",
"rec"
],
[
"sec:Timelapse",
"d:timelapse",
"timelapse"
],
[
"sec:Window to the past",
"d:zf",
"zf"
]
]
],
[
"Detection",
[
[
"tune",
"d:tune",
""
],
[
"sec:Detection profile",
"d:profile",
"profile"
],
[
"sec:Detection",
"d:detection",
"detection"
],
[
"#wt-card",
"d:walktest",
"",
"🚶",
"Walk test"
],
[
"sec:AI detection",
"d:ai",
"ai"
],
[
"sec:Thermal camera",
"d:thermal",
"thermal"
],
[
"th:alarm",
"d:thalarm",
"thalarm"
],
[
"th:view",
"d:thview",
"thview"
],
[
"th:cam",
"d:thcam",
"thcam"
],
[
"sec:Walking recognition",
"d:walk",
""
],
[
"sec:Vehicle filter",
"d:car",
"car"
],
[
"sec:Rain",
"d:rain",
"rain"
],
[
"sec:Wind",
"d:wind",
"wind"
],
[
"sec:Low light",
"d:lowlight",
"lowlight"
],
[
"sec:Auto-tune",
"d:autotune",
"autotune"
]
]
],
[
"Light & sound",
[
[
"sec:Lights",
"d:lights",
"lights"
],
[
"sec:Loudspeaker",
"d:spk",
"spk"
],
[
"sec:Microphone",
"d:mic",
"mic"
],
[
"sec:Clap switch",
"d:clap",
"clap"
],
[
"sec:Bless you",
"d:bless",
"bless"
],
[
"sec:Wake-up alarm",
"d:wake",
"wake"
]
]
],
[
"Controls & displays",
[
[
"sec:Status LED",
"d:ledonly",
"",
"🔴",
"Status LED"
],
[
"sec:Charge LED",
"d:cled",
""
],
[
"sec:Extra display",
"d:smalltv",
""
],
[
"sec:Buttons",
"d:buttons",
""
],
[
"sec:Morse & radio",
"d:morse",
""
],
[
"sec:QR command cards",
"d:qr",
""
],
[
"sec:Marker cards",
"d:marker",
""
]
]
],
[
"Extra devices",
[
[
"relayset",
"d:relay",
"relay"
],
[
"sec:Extra sensors",
"d:sensors",
"sensors"
],
[
"sec:Storm warning",
"d:storm",
"storm"
],
[
"sec:GPS module",
"d:gps",
"gps"
],
[
"grp:mover",
"d:mover",
"mover"
]
]
],
[
"Device & battery",
[
[
"batt",
"d:batt",
"batt"
],
[
"sec:Power saving",
"d:eco",
"eco"
],
[
"sec:Solar panel",
"d:solar",
"solar"
]
]
],
[
"Network & access",
[
[
"wifi",
"d:wifi",
"wifi",
"",
"",
"/settings/verbindung"
],
[
"sec:Web stream",
"d:stream",
"stream"
],
[
"guest",
"d:guest",
"guest"
],
[
"sec:Remote access",
"d:remote",
""
],
[
"sec:MQTT / Home Assistant",
"d:mqtt",
"mqtt"
],
[
"applehome",
"d:applehome",
""
],
[
"grp:security",
"d:security",
"security",
"🔐",
"Password & users"
]
]
],
[
"Questions & assistants",
[
[
"z:blinki",
"d:blinki",
""
],
[
"z:bsteuern",
"d:bsteuern",
""
],
[
"z:claude",
"d:claude",
""
],
[
"sec:Guide",
"d:guide",
""
],
[
"z:cloud",
"d:cloud",
""
]
]
],
[
"Display",
[
[
"#mwb-icons-card",
"d:icons",
"icons",
"🎨",
"Symbols"
],
[
"#fx-card",
"d:sheet",
"sheet",
"🪟",
"Sub-pages"
],
[
"~grp:sys",
"d:appicon",
""
]
]
],
[
"System & updates",
[
[
"sec:Device & help",
"d:devhelp",
""
],
[
"system",
"d:system",
"system",
"",
"Pi system"
],
[
"sec:Device warnings",
"d:warn",
"",
"🌡",
"Warnings"
],
[
"sec:Setup",
"d:setup",
"setup"
],
[
"sec:Updates",
"d:updates",
"updates"
],
[
"sec:File @XC",
"d:rucksack",
"rucksack"
],
[
"@log",
"d:to:log",
"",
"📜",
"Log",
"/log"
],
[
"g2:setup",
"d:factory",
""
],
[
"grp:dev",
"d:dev",
""
]
]
]
],
"protect": [
[
"At an alarm",
[
[
"#alarm-chain",
"d:chain",
"chain",
"🚨",
"What happens at an alarm?"
],
[
"sec:Notifications",
"d:push",
"push"
],
[
"sec:Deterrence",
"d:deter",
"deter"
],
[
"@sec:Recording",
"d:to:rec",
"rec",
"⏺",
"Recording",
"/settings#s=sec%3ARecording"
],
[
"report",
"d:report",
"report"
]
]
],
[
"Theft protection",
[
[
"sec:Theft protection",
"d:theft",
"theft"
],
[
"sec:Reference scan",
"d:refscan",
"refscan"
],
[
"sec:Backup",
"d:backup",
"backup"
]
]
],
[
"Time & presence",
[
[
"@zones",
"d:to:zones",
"",
"🗺",
"Zones",
"/zones"
],
[
"schedule",
"d:sched",
"sched"
],
[
"sec:Night time",
"d:night",
""
],
[
"sec:Presence",
"d:presence",
"presence"
],
[
"sec:Guests expected",
"d:guests",
"",
"🔦",
"Guests expected"
]
]
],
[
"Protection tools",
[
[
"sec:Camping / protection",
"d:camping",
"camping"
],
[
"#sk-v-tools",
"d:tools",
"",
"🧭",
"Protection assistant, test and PIN"
],
[
"#sk-v-siren",
"d:siren",
"siren",
"⏱",
"Siren and absence"
],
[
"#sk-v-dev",
"d:device",
"",
"🔒",
"Device: tamper and backup"
]
]
]
],
"sim": [
[
"Link to the simulator",
[
[
"#c-conn",
"d:simconn",
"simconn"
],
[
"#c-status",
"d:simstatus",
""
],
[
"#c-hp",
"d:simhp",
""
]
]
],
[
"Simulator",
[
[
"#c-hub",
"d:simhub",
""
],
[
"#c-tools",
"d:simtools",
""
],
[
"#c-perf",
"d:simperf",
""
],
[
"#c-simset",
"d:simset",
"",
"⚙"
]
]
],
[
"Help & downloads",
[
[
"#c-help",
"d:simhelp",
"",
"❓"
]
]
]
],
"cams": [
[
"Cameras and devices",
[
[
"?section.card:has(#btn-scan)",
"d:addcam",
"cams",
"➕"
],
[
"#fleet-card",
"d:fleet",
"fleet",
"🛰"
]
]
]
],
"history": [
[
"Overview",
[
[
"#loopcard",
"d:loop",
"",
"🎞"
],
[
"#mapcard",
"d:map",
"",
"🗺"
],
[
"#fa-card",
"d:fa",
"",
"💡"
]
]
]
]
}
}"""
try:                                                           # the texts are in the data ZIP: without it (update still loading) no crash,
    _MS_T = json.loads(MS_TEXT_JS.replace("@XC", "ex" "change"))   # the pages simply stay in the old style
except ValueError:
    _MS_T = {"hx": {}, "dx": {}, "en": {}, "pages": {}}
_HX_MS, _DX_MS, _DX_EN, MS_PAGES = ({k: tuple(v) for k, v in _MS_T["hx"].items()}, {k: tuple(v) for k, v in _MS_T["dx"].items()}, _MS_T["en"], _MS_T["pages"])
for _k, _v in list(_HX_MS.items()) + list(_DX_MS.items()):
    DE.setdefault(_k, _v[0])
    for _i, _L in enumerate(('fr', 'it', 'rm')):
        TRX[_L].setdefault(_k, _v[_i + 1])

MS_CSS = r"""<style id="ms-css">
/* 639zzzg: «Mehr-Stil» - group headings outside, rows, one subpage per topic */
.ms-list .mg{margin:20px 0 0}.ms-list .mg:first-child{margin-top:6px}.ms-list .mg[hidden]{display:none}
.ms-list .mgh{font-size:17px;font-weight:700;margin:0 4px 8px;letter-spacing:0;text-transform:none;color:var(--txt)}
.ms-list .mgl{border:1px solid var(--line);border-radius:14px;background:var(--panel);overflow:hidden}
.ms-list .mi{display:flex;align-items:center;gap:12px;padding:10px 12px 10px 14px;margin:0;border:0;border-radius:0;background:transparent;color:var(--txt);
  text-decoration:none;cursor:pointer;font:inherit;width:100%;text-align:left;min-height:58px;box-shadow:none;box-sizing:border-box}
.ms-list .mi:not([hidden])~.mi:not([hidden]){border-top:1px solid var(--line)}.ms-list .mi[hidden]{display:none}
.ms-list .mi>i{font-style:normal;font-size:22px;width:30px;flex:none;text-align:center;display:flex;justify-content:center}.ms-list .mi>i svg{width:24px;height:24px}
.ms-list .mi>span:first-of-type{flex:1;min-width:0}.ms-list .mi b{display:block;font-size:15px;font-weight:650;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ms-list .mi small{display:block;color:var(--mut);font-size:12px;line-height:1.3;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ms-list .mi .ms-st{flex:none;max-width:40%;color:var(--mut);font-size:13px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ms-list .mi .ms-st.on{color:var(--grn)}.ms-list .mi .ms-st.warn{color:var(--yel)}.ms-list .mi .ms-st.bad{color:var(--red)}
.ms-list .mi .ar{color:var(--mut);font-size:20px;flex:none}.ms-list .mi:hover{background:rgba(127,140,160,.08)}
/* 5.45 (owner 29.12.2026, moveeye-1): one state for row and window - a dot: green = really works, yellow = on, but something is missing, grey = off */
:is(.ms-st,.ms-bst):is(.on,.warn,.bad,.off)::before{content:"";display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:6px;vertical-align:.06em;background:var(--mut)}
:is(.ms-st,.ms-bst).on::before{background:var(--grn)}:is(.ms-st,.ms-bst).warn::before{background:var(--yel)}:is(.ms-st,.ms-bst).bad::before{background:var(--red)}
:is(.ms-st,.ms-bst).off::before{opacity:.55}
/* the dot must not take room from the name («Sac à dos numérique» was cut on a phone): the 14 px come out of the gaps beside the state */
.ms-list .mi .ms-st:is(.on,.warn,.bad,.off){margin-left:-6px}.ms-list .mi .ms-st:is(.on,.warn,.bad,.off)::before{margin-right:4px}.ms-list .mi .ms-st:is(.on,.warn,.bad,.off)+.fv-star{margin-left:-6px}
#ms-bar .ms-bst{order:2;flex:0 1 auto;max-width:45%;overflow:hidden;text-overflow:ellipsis;margin-left:auto;font-size:13px;color:var(--mut);white-space:nowrap}#ms-bar .ms-bst:empty{display:none}#ms-bar .ms-bst~button{margin-left:0}
/* the drawer «Ausgeschaltet» at the end of a group; 🔍 shows everything */
.ms-list .mi.ms-aus b{font-weight:600;color:var(--mut)}.ms-list .mi.ms-aus .ar{font-size:inherit;transition:transform .15s}.ms-list .mgl.ms-auf>.mi.ms-aus .ar{transform:rotate(90deg)}
.ms-list:not(.ms-such) .mg .mgl:not(.ms-auf)>.mi.ms-fach.ms-fach.ms-fach.ms-fach,.ms-list.ms-such .mg .mgl>.mi.ms-aus.ms-aus.ms-aus.ms-aus{display:none!important}
/* a topic that is off: only its main switch and one sentence (the values stay) */
#ms-page .ms-kurz :not(.ms-haupt):not(.ms-haupt *):not(.ms-satz):not(:has(.ms-haupt)){display:none!important}
.ms-satz{display:none;color:var(--mut);font-size:13px;line-height:1.4;margin:10px 0 2px}#ms-page .ms-kurz>.ms-satz{display:block}
/* several topics in one window (rain, wind, low light; the two LEDs) */
#ms-page .ms-teile>details>summary{display:none!important}#ms-page .ms-teile>details.sub{display:block!important;border:1px solid var(--line);border-radius:14px;background:var(--panel);padding:12px 14px;margin:0}
#ms-page .ms-th{display:flex;align-items:center;gap:8px;margin:18px 4px 8px;font-size:15px;font-weight:700}#ms-page .ms-th:first-child{margin-top:2px}#ms-page .ms-th .ms-st{margin-left:auto;font-size:13px;font-weight:400;color:var(--mut)}
main.simp.ms-one{grid-template-columns:minmax(0,1fr)}main.simp.ms-one>*{grid-column:1/-1}
.ms-hidebox{position:absolute!important;left:-10000px!important;top:0!important;width:360px!important;visibility:hidden!important;pointer-events:none!important}
#ms-page{display:none}.ms-pg>#ms-page{display:block}.ms-pg>*:not(#ms-page){display:none!important}
#ms-bar{display:flex;align-items:center;gap:10px;margin:0 0 12px;padding:6px 0}
#ms-bar button{min-height:44px;padding:0 14px;flex:none}#ms-bar b{font-size:17px;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
#ms-page>.ms-body>details>summary,#ms-page>.ms-body>section>h3:first-child,#ms-page>.ms-body>.card>h3:first-child{display:none!important}#ms-page>.ms-body>*{margin-top:0}
#ms-page>.ms-body>details.sub,#ms-page>.ms-body>details.grp{display:block!important;border:1px solid var(--line);border-radius:14px;background:var(--panel);padding:12px 14px}
#ms-find{min-width:44px;min-height:40px;padding:0 10px;margin-left:auto;font-size:17px;line-height:1}
#ms-q{display:none;margin:4px 0 6px}#ms-q.on{display:block}#ms-q input{width:100%;box-sizing:border-box;padding:11px 14px;font-size:15px;border-radius:12px}
.ms-list .mg.ms-none{display:none}.ms-q-none{color:var(--mut);margin:12px 4px}
body.ms-on #srch{display:none!important}
/* Schutz: the big card on top */
body[data-tab="protect"] #pr-card,body[data-tab="protect"] #sk-top #protect-box>.row:first-child>b,body[data-tab="protect"] #mode-tv,
body[data-tab="protect"] #sk-probs .prt-amp>div:first-child,#ms-page #alarm-chain>h3{display:none!important}
#sk-top{padding:12px 14px 14px}#sk-top #protect-box{margin:0}#sk-top .prt-seg{margin-top:0}
#sk-top .prt-b{min-height:64px;font-size:14px}#sk-top .prt-b .ic{font-size:22px}
.sk-status{display:flex;align-items:center;gap:8px;margin-top:10px;min-height:44px;padding:0 4px 0 12px;border-radius:12px;background:rgba(127,140,160,.1);font-size:14px}
.sk-status .sk-s{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.sk-status.bad{background:rgba(255,77,77,.12);cursor:pointer}.sk-status.bad b{color:var(--red,#ff6b6b)}.sk-status.hint{cursor:pointer}
.sk-status button{min-height:36px;padding:4px 12px;flex:none}
#sk-probs{margin-top:8px}#sk-probs[hidden]{display:none}#sk-probs .prt-amp{margin-top:0}#sk-top #pr-night{margin-top:12px}
#sk-mode{padding:12px 14px}#sk-mode #mode-box{margin:0!important}
#sk-mode .mode-grid{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important;gap:6px!important}
#sk-mode .mode-grid button{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;min-height:58px;padding:6px 3px!important;
  font-size:11.5px!important;line-height:1.2;text-align:center;white-space:normal;overflow-wrap:anywhere}
#sk-mode .mode-grid button .mi{font-size:20px}
#sk-mode .mode-grid button.on{outline:2px solid var(--acc,#3b8cff);background:rgba(59,140,255,.2)!important;color:var(--txt)}
@media(min-width:700px){#sk-mode .mode-grid{grid-template-columns:repeat(8,minmax(0,1fr))!important}}
</style>"""

MS_JS = r"""<script>
(function () {                                             // 639zzzg: «Mehr-Stil»
  if (window.msInit || !document.body) return; window.msInit = 1;
  const PAGE = window.MS_PAGE, CONF = (window.MS_CONF || {})[PAGE]; if (!CONF) return;
  const TX = window.MS_TX || {}, $ = s => document.querySelector(s);
  const anchorOf = () => PAGE === "settings" || PAGE === "protect" ? $("#settings") : (PAGE === "sim" ? $("#c-conn") : (PAGE === "cams" ? $("section.card:has(#btn-scan)")
                   : (PAGE === "live" ? ($("#wt-card") && $("main>section")) : $("#statcard"))));
  // 639zzzzzzzzzzz: the page shows when the rows stand (after the tab is built) - only where the rows have their place (not /gopro, /hp …)
  try { if (window.MWBAU && anchorOf()) MWBAU.warte("ms"); } catch (e) {}   // (:has() unknown to an old browser: do not hold the page)
  const L = () => { try { return (typeof LANG !== "undefined" && LANG) || document.documentElement.lang || "de"; } catch (e) { return "de"; } };
  const tr = k => ((TX[L()] || {})[k]) || ((TX.en || {})[k]) || k;
  const tt = k => (typeof t === "function" ? t(k) : tr(k));
  const E = (tag, cls, txt) => { const e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; };
  const get = k => { try { return localStorage.getItem("mw-ms-" + k); } catch (e) { return null; } };
  const put = (k, v) => { try { localStorage.setItem("mw-ms-" + k, v); } catch (e) {} };
  // ---- the state of each row: ONE function each, from the setting (c), the state at run time (s) and the rest (j) -> [text, colour] or null
  // [text, colour, off]: green «on» = it really works, yellow «warn» = switched on but something is missing, grey «off» = switched off (only these
  // go into the drawer «Ausgeschaltet»), no colour = a plain fact (no switch). 29.12.2026 (moveeye-1): the row, its window and the old word on the
  // cards (mainPaint, 530) all ask here - before, two tables (here and MAINSW) said different things
  const ON = v => v ? [tr("on"), "on"] : [tr("off"), "off", 1], MISS = k => [tr(k), "warn"];
  const spkOf = s => !!((s.audio && s.audio.spk) || (s.soundev && (s.soundev.spk || s.soundev.spk_sim))), headOf = s => !!s.servo_backend && s.servo_backend !== "none";
  const micOf = s => !!(s.audio && s.audio.mic), ZS = s => s.zst || {};
  const need = (on, ok, k) => !on ? ON(false) : (ok ? ON(true) : MISS(k));                       // on, but <k> is missing
  const auto = (on, c) => !on ? ON(false) : (c.detection_on ? [tr("automatic"), "on"] : MISS("detection off"));   // helpers of the detection
  const ST = {
    source: (c, s) => s.source_label ? [s.source_label + (s.source_status && s.source_status !== "connected" ? " · " + tr("not connected") : ""), s.source_status === "connected" ? "" : "warn"] : null,
    cams: (c, s) => { const n = (s.extra || []).length; return n ? [n + " " + (n === 1 ? tr("camera") : tr("cameras")), ""] : null; },
    servo: (c, s) => !headOf(s) ? [tr("no head"), c.track_person ? "warn" : ""] : (s.servo && s.servo.estop ? [tr("emergency stop"), "bad"]
             : (c.track_person ? (c.detection_on ? [tr("follows persons"), "on"] : MISS("detection off")) : [tr("ready"), ""])),
    headauto: (c, s) => need(c.kopf_on, headOf(s), "no head"),
    patrol: (c, s) => need(c.patrol, headOf(s), "no head"), timelapse: c => ON(c.timelapse_on), zf: c => ON(c.zf_on),
    mover: (c, s) => s.mover && (s.mover.hw || s.mover.sim) ? [tr("ready"), ""] : [tr("no motor driver"), ""],
    profile: (c, s) => s.det_profile && s.det_profile.id ? [s.det_profile.name || s.det_profile.id, ""] : [tr("by hand"), ""],
    detection: (c, s) => need(c.detection_on, !s.source_status || s.source_status === "connected", "no picture"),
    ai: (c, s) => !c.ai_enabled ? ON(false) : (/no model/.test(s.ai_status || "") ? MISS("model missing") : need(true, c.detection_on, "detection off")),
    thermal: (c, s) => need(c.thermal_on || c.thermal_alarm, s.thermal === "connected", "not connected"),
    thalarm: (c, s) => need(c.thermal_alarm, s.thermal === "connected", "not connected"), thview: (c, s) => need(c.thermal_on, s.thermal === "connected", "not connected"),
    thcam: (c, s) => s.thermal === "connected" ? [tr("connected"), ""] : [tr("not connected"), ""],
    car: c => need(c.car_filter, c.detection_on, "detection off"), wind: c => auto(c.wind_auto, c),
    rain: c => c.rain_mode ? need(true, c.detection_on, "detection off") : auto(c.rain_auto, c),
    lowlight: c => c.nightvision ? [tr("night vision"), "on"] : (c.nightvision_auto ? [tr("automatic"), "on"] : auto(c.lowlight_auto, c)),
    autotune: c => need(c.auto_tune, c.detection_on, "detection off"),
    lights: (c, s) => { const l = s.light_cfg || {}, on = (l.white || "off") !== "off" || (l.ir || "off") !== "off"; return !l.white_out && !l.ir_out ? [tr("no light connected"), on ? "warn" : ""] : ON(on); },
    // the loudspeaker is «on» when there is one (voice, radio, siren …); without one: yellow when something wants to play
    spk: (c, s) => spkOf(s) ? ON(true) : need((c.siren_on && c.siren_on !== "off") || c.wake_on, false, "no loudspeaker"),
    mic: (c, s) => need(c.audio_in, micOf(s), "no microphone"),
    clap: (c, s) => need(c.clap_on, micOf(s), "no microphone"),
    bless: (c, s) => !c.sneeze_on ? ON(false) : (!micOf(s) ? MISS("no microphone") : need(true, !s.soundev || s.soundev.runtime !== false, "model missing")),
    wake: (c, s) => need(c.wake_on, spkOf(s) || (c.wake_light && s.light_cfg && s.light_cfg.white_out), "no loudspeaker"),
    led: (c, s) => need(c.led_on, !s.led || s.led.hw !== "none", "not connected"), cled: (c, s) => need(c.cled_on, !s.cled || s.cled.hw !== "none", "not connected"),
    stv: (c, s) => need(c.stv_on, ZS(s).stv, "no display"), btn: (c, s) => need(c.btn_on, ZS(s).btn !== false, "not connected"),
    pad: (c, s) => { const z = ZS(s).pad; return z ? (!z.on ? ON(false) : (z.ok ? [tr("connected"), "on"] : MISS("not connected"))) : null; },
    qrk: (c, s) => need(c.qrk_on, !s.source_status || s.source_status === "connected", "no picture"), mk: (c, s) => need(c.mk_on, headOf(s), "no head"),
    flipper: (c, s) => !c.flipper_on ? ON(false) : (ZS(s).flp ? [tr("connected"), "on"] : MISS("not connected")),
    hk: (c, s) => { const z = ZS(s).hk; return z ? need(z.on, z.ok, "not running") : null; },
    guide: (c, s) => need(c.fuehrer_on, ZS(s).guide !== false, "no cloud"), cloud: (c, s) => { const z = ZS(s).cloud; return z ? need(z.on, z.ok, "not set up") : null; },
    guests: (c, s) => need(c.gl_on, s.light_cfg && s.light_cfg.white_out, "no light connected"),
    relay: (c, s, j) => { const n = (j.relays || []).filter(r => r.mode && r.mode !== "off").length; return !c.relays_on ? ON(false) : (n ? [n + " " + tr("relay"), "on"] : MISS("no relay in use")); },
    sensors: c => { const n = (c.sensors || []).length; return !c.sens_on ? ON(false) : (n ? [n + " " + tr("sensors"), "on"] : MISS("no sensor")); },
    storm: (c, s) => need(c.storm_on, s.storm && (s.storm.p != null || s.storm.meter_ok || (c.storm_forecast && s.storm.fc != null)), "no sensor"),
    gps: (c, s) => { const g = (s.gpsmod || {}).status || ""; return !c.gpsmod_on ? ON(false) : (g === "fix" ? ON(true) : MISS(/^searching/.test(g) ? "searching …" : "not connected")); },
    batt: (c, s) => { const b = s.battery || {}; if (!(b.on && typeof b.pct === "number")) return [tr("no battery"), ""];
      if (b.unclear) return ["🔋 " + Math.round(b.pct) + " % ?", ""];
      const plug = (b.src === "ups" && !b.on_battery) || !!b.charging; return [(plug ? "🔌 " : "🔋 ") + Math.round(b.pct) + " %", !plug && b.pct < 15 ? "bad" : (!plug && b.pct < 30 ? "warn" : "")]; },
    eco: (c, s) => !c.eco_on ? ON(false) : (s.eco === "saving" ? [tr("saving now"), "on"] : ON(true)),
    solar: (c, s) => need(c.solar_on, s.solar && s.solar.ok, "no sensor"),
    system: (c, s) => typeof s.cpu === "number" ? ["CPU " + Math.round(s.cpu) + " %", s.cpu >= 85 ? "bad" : (s.cpu >= 70 ? "warn" : "")] : null,
    setup: (c, s) => s.time_status === "ok" ? [tr("time ok"), ""] : [tr("check the time"), "warn"],
    wifi: (c, s) => { const h = s.hotspot || {}, w = s.wifi; return h.on ? [tr("hotspot on"), "on"] : (w && w.connected ? [tr("connected"), "on"] : [w ? tr("not connected") : tr("not available"), ""]); },
    stream: c => ON(c.web_stream), guest: (c, s) => s.guest && s.guest.active ? [tr("active"), "on"] : ON(false),
    mqtt: (c, s) => !c.mqtt_on ? ON(false) : (s.mqtt && s.mqtt.status === "connected" ? [tr("connected"), "on"] : MISS("not connected")),
    security: (c, s) => s.pw_set ? [tr("password set"), ""] : [tr("no password"), "warn"],
    rucksack: c => ON(c.tausch_on),
    sheet: () => [window.MWFX && MWFX.label ? MWFX.label() : "", ""],
    icons: () => { let v = "color"; try { v = localStorage.getItem("mw-icons") || "color"; } catch (e) {} return [v === "plain" ? tr("plain") : tr("coloured"), ""]; },
    updates: (c, s) => { const n = s.update_new && s.update_new.version; if (n) return [n + " · " + tr("ready to install"), "on"];
      const m = {auto: [tr("automatic"), "on"], dev: [tr("developer"), "on"], off: [tr("by hand"), ""]}[c.update_mode || "off"] || [String(c.update_mode), ""];
      return (c.update_url || "").trim() ? m : [m[0] + " · " + tr("no source"), "warn"]; },
    push: (c, s) => !c.notify_on ? ON(false) : ({off: MISS("not set up"), paused: MISS("paused"), "quiet hours": [tr("quiet hours"), ""]}[s.notify_status] || ON(true)),
    deter: (c, s) => { const lamp = !!(s.light_cfg && s.light_cfg.white_out), A = ["person", "big", "small", "warm"].map(g => c["deter_" + g + "_act"]).filter(a => a && a !== "off");
      return need(A.length, A.some(a => (a === "sound" && spkOf(s)) || (a === "light" && lamp) || (a === "both" && (spkOf(s) || lamp))), "not connected"); },
    rec: c => ON(c.record), report: c => ON(c.report_on),
    // lifting / tilting needs the motion sensor; the camera (tamper_on) and «power gone» work without it
    theft: (c, s) => need(c.tamper_on || c.tamper_motion || c.tamper_power, !c.tamper_motion || (s.tamper && s.tamper.sensor), "no sensor"),
    refscan: c => ON(c.refscan_on_arm || +c.refscan_every > 0), backup: (c, s) => need(c.backup_type && c.backup_type !== "off", !/^⚠/.test(s.backup_status || ""), "failed"),
    sched: (c, s, j) => { const n = (j.schedules || []).filter(x => x.enabled).length; return n ? [n + " " + tr("schedules active"), "on"] : ON(false); },
    presence: (c, s) => s.presence === "here" ? [tr("here"), ""] : (s.presence === "away" ? [tr("away"), ""] : null),
    camping: (c, s) => ON(!!s.camping),
    chain: (c, s) => { const P = s.protect || {}; return P.level ? [{off: tt("Off"), watch: tt("Watchful"), full: tt("Full protection")}[P.level] || P.level, P.level === "off" ? "" : "on"] : null; },
    siren: (c, s) => !ZS(s).esc ? ON(false) : (spkOf(s) ? [(c.escalate_siren_s || 30) + " s", "on"] : MISS("no loudspeaker")),
    health: (c, s) => { const h = s.health || {}; return h.bad ? [h.bad + " " + (h.bad === 1 ? tr("1 problem").replace(/^1 /, "") : tr("problems")), "bad"] : [tr("all ok"), "on"]; },
    fleet: c => { const n = (c.fleet || []).length; return n ? [n + " " + tr("devices"), ""] : null; },
    simconn: (c, s) => { const m = s.sim || {}; return m.on ? (m.connected || m.ok ? [tr("connected"), "on"] : [tr("not connected"), "warn"]) : ON(false); },
  };
  window.MS_ST = ST;
  // ---- 29.12.2026 (moveeye-1): only the display - MS_PAGES (also read by the Pi window, Blinki, the simulator's list) stays as it is -----------
  // rows with a switch but without a state function in MS_PAGES get one here
  const SK2 = {"sec:Automatic head movement": "headauto", "sec:Status LED": "led", "sec:Charge LED": "cled", "sec:Extra display": "stv", "sec:Buttons": "btn", "sec:Game controller": "pad",
    "sec:QR command cards": "qrk", "sec:Marker cards": "mk", "sec:Flipper Zero": "flipper", applehome: "hk", "sec:Guide": "guide", "z:cloud": "cloud", "sec:Guests expected": "guests"};
  // several topics in one row: the first one carries it (its id, its star), the others stay reachable by link, ★ and 🔍
  const MERGE = {"sec:Thermal camera": {ids: ["th:alarm", "th:view", "th:cam"]},                     // (these three lie inside its card)
    "sec:Rain": {ids: ["sec:Wind", "sec:Low light"], ti: "Rain, wind, night", dk: "d:wetter"}, "sec:Status LED": {ids: ["sec:Charge LED"], ti: "Status & charge LED", dk: "d:leds"}};
  // the main switch of a topic (what stays when it is off) and its neighbours that work without it (they stay too while they are on)
  // not in the list: «Lautsprecher» (its voices also speak in the browser, without a loudspeaker at the device) and «Cloud & Modell» (the chat
  // with Claude uses address, key and costs there without this switch). «#id» = a switch of its own without data-key («Powermodus»)
  const HS = {"sec:Automatic head movement": [["kopf_on"]], "sec:Patrol": [["patrol"]], "sec:Recording": [["record"], ["loop_on", "snapshot_on_person"]], "sec:Timelapse": [["timelapse_on"]],
    "sec:Window to the past": [["zf_on"]], "sec:Detection": [["detection_on"]], "sec:AI detection": [["ai_enabled"]], "sec:Thermal camera": [["thermal_alarm", "thermal_on"]],
    "sec:Vehicle filter": [["car_filter"]], "sec:Rain": [["rain_auto", "rain_mode"]], "sec:Wind": [["wind_auto"]], "sec:Low light": [["lowlight_auto", "nightvision", "nightvision_auto"]],
    "sec:Auto-tune": [["auto_tune"]], "sec:Microphone": [["audio_in"]], "sec:Clap switch": [["clap_on"]], "sec:Bless you": [["sneeze_on"]],
    "sec:Wake-up alarm": [["wake_on"]], "sec:Status LED": [["led_on"]], "sec:Charge LED": [["cled_on"]], "sec:Extra display": [["stv_on"]],
    "sec:Buttons": [["btn_on"], ["xbtn1_on", "xbtn2_on", "xbtn3_on", "xbtn4_on"]], "sec:QR command cards": [["qrk_on"]], "sec:Marker cards": [["mk_on"]], relayset: [["relays_on"]],
    "sec:Extra sensors": [["sens_on"]], "sec:Storm warning": [["storm_on"]], "sec:GPS module": [["gpsmod_on"]], "sec:Flipper Zero": [["flipper_on"]], "sec:Power saving": [["eco_on", "#pr-turbo"], ["sleep_mode"]],
    "sec:Solar panel": [["solar_on"]], "sec:MQTT / Home Assistant": [["mqtt_on"]], "sec:Guide": [["fuehrer_on"]], ["sec:File " + "ex" + "change"]: [["tausch_on"]],
    "sec:Notifications": [["notify_on"]], "sec:Deterrence": [["deter_person_act", "deter_big_act", "deter_small_act", "deter_warm_act"], ["deter_always"]], report: [["report_on"], ["weekrep_on", "diary_on"]],
    "sec:Theft protection": [["tamper_on", "tamper_motion", "tamper_power"]], "sec:Reference scan": [["refscan_on_arm", "refscan_every"]], "sec:Backup": [["backup_type"]], "sec:Guests expected": [["gl_on"]]};
  const FACH = PAGE === "settings" || PAGE === "protect";
  const SKOF = {}; (CONF || []).forEach(g => g[1].forEach(x => { SKOF[x[0]] = x[2] || SK2[x[0]] || ""; }));
  const zu1 = (id, d) => { const f = ST[SKOF[id]]; if (!f) return null; try { return f(d[0], d[1], d[2]) || null; } catch (e) { return null; } };
  // the state of a topic, or of all topics of a row: all on -> as the first, a yellow one wins, else «2 von 3 an»
  function zustand(id, d, alle) {
    d = d || data(); const M = alle && MERGE[id]; if (!M || !M.ti) return zu1(id, d);
    const v = [id].concat(M.ids).map(k => zu1(k, d)).filter(Boolean), an = v.filter(z => !z[2]); if (!v.length) return null;
    return an.find(z => z[1] === "warn") || (!an.length ? ON(false) : (an.length === v.length ? ON(true) : [tr("{n} of {m} on").replace("{n}", an.length).replace("{m}", v.length), "on"]));
  }
  window.MS_ZUSTAND = id => (id in SKOF && SKOF[id] ? zustand(id, null, false) : undefined);        // undefined: no row knows it (530 asks its own table)
  // the values as the page shows them right now: /api/state leaves some settings out (e.g. update_mode, update_url) - the switches,
  // selects and fields of the page have them (the old row state read only /api/state: «Updates: aus» although automatic)
  const data = () => { const j = (typeof MAINJ !== "undefined" && MAINJ) || window.__msJ || {}, c = Object.assign({}, j.cfg || {});
    try { Object.entries(typeof ctrl !== "undefined" ? ctrl : {}).forEach(([k, x]) => { if (x && x.input) c[k] = x.type === "bool" ? x.input.checked : +x.input.value; }); } catch (e) {}
    document.querySelectorAll("select[data-key]").forEach(x => { c[x.dataset.key] = x.value; });
    document.querySelectorAll(".sl[data-key] > input, .sl[data-key] input").forEach(x => { const k = x.closest("[data-key]").dataset.key;
      c[k] = x.value || (x.type === "password" && /^••/.test(x.placeholder || "") ? "(set)" : ""); });
    return [c, j.state || window.__lastState || {}, j]; };
  // ---- the rows -----------------------------------------------------------------------------------------------------------
  let host = null, list = null, page = null, hideBox = null, cur = null; const rows = [];
  function virtFine(gv) {                                  // the unnamed fine settings of a group (no data-view of their own)
    const g = document.querySelector('[data-view="' + gv + '"]'); if (!g) return null;
    return [...g.querySelectorAll(":scope > details.sub")].find(d => !d.dataset.view) || null;
  }
  // 06.12.2026: a group with only one topic shows it directly (530 regroup, data-main) - the row finds it there (before: «Weitere»)
  const byView = id => document.querySelector('[data-view="' + id + '"]') || document.querySelector('details.grp[data-main="' + id + '"]');
  const target = id => id.startsWith("?") ? $(id.slice(1)) : id.startsWith("[") ? $(id) : id.startsWith("#") ? $(id) : (id.startsWith("~") ? virtFine(id.slice(1)) : (id.startsWith("@") ? null : byView(id)));
  // a shortcut «→ …» (href, id «@<part>»): the part lives at its main place - here it counts as shown, nothing lands under «Weitere»
  const away = x => !!x.href && x.id[0] === "@";              // (a row with its own id AND an address, «wifi»: its part on this page only says whether it is shown)
  const covers = x => { try { return x.href && x.id[0] === "@" ? (x.id.length > 1 ? target(x.id.slice(1)) : null) : target(x.id); } catch (e) { return null; } };
  function iconOf(el) {
    const sm = el && (el.querySelector(":scope > summary") || el.querySelector(":scope > h2, :scope > h3"));
    const ie = sm && sm.querySelector(".gi .ie, .ie, svg"); if (ie) return ie.cloneNode(true);
    const m = sm && /^\s*(\p{Extended_Pictographic}️?)/u.exec(sm.textContent); return document.createTextNode(m ? m[1] : "•");
  }
  function titleOf(el) {
    const sm = el && (el.querySelector(":scope > summary") || el.querySelector(":scope > h2, :scope > h3")); if (!sm) return el && el.id ? el.id : "";
    const cl = sm.cloneNode(true); cl.querySelectorAll(".mst, small, .gi").forEach(n => n.remove());
    const sn = cl.querySelector(".sn, b, h2, h3, span[data-i18n]"); let x = (sn || cl).textContent;
    x = x.replace(/^\s*(\p{Extended_Pictographic}️?\s*)+/u, "").replace(/\s*\(\d+\)\s*$/, "");
    return x.trim().split("\n")[0].trim().slice(0, 60);
  }
  function build() {
    // Live (owner 30.11.2026): no rows any more - «Gehtest» is under Einstellungen › Erkennung (and Mehr), «Tipps & Tricks» under the
    // «?» on top (and Mehr › Hilfe); render_page does not add this layer to Live (_MS_ACTIVE). The branches for PAGE "live" stay unused.
    const anchor = anchorOf();
    if (!anchor || !anchor.parentNode) return false;
    host = PAGE === "live" ? anchor : anchor.parentNode;
    // 15.12.2026 (owner, iPad: «Simulator-Seite komisch dargestellt»): the page Simulator is a 2-column grid (main.simp) for its old
    // cards - with the rows everything (tips, 🔍, groups, «Programme und Downloads») goes in ONE column like the other tabs
    if (PAGE === "sim") host.classList.add("ms-one");
    list = E("div", "ms-list"); list.id = "ms-list";
    page = E("div"); page.id = "ms-page"; const bar = E("div"); bar.id = "ms-bar"; const back = E("button", "sec", tr("‹ Back")); back.type = "button"; back.id = "ms-back";
    back.onclick = () => (history.state && history.state.ms ? history.back() : close()); bar.append(back, E("b")); page.append(bar, E("div", "ms-body"));
    hideBox = E("div", "ms-hidebox"); hideBox.id = "ms-hide";
    if (PAGE === "live") host.appendChild(list); else anchor.before(list);
    if (PAGE === "settings" || PAGE === "protect") { anchor.classList.add("ms-hidebox"); document.body.classList.add("ms-on"); }
    host.append(page, hideBox);
    CONF.forEach(([gk, items]) => {
      const sec = E("section", "mg"); sec.append(E("h2", "mgh", tr(gk))); const box = E("div", "mgl"); sec.appendChild(box); list.appendChild(sec);
      if (items[0]) sec.dataset.ms1 = items[0][0];
      items.forEach(([id, dk, sk, ic, ti, href]) => {
        const r = E(href ? "a" : "button", "mi"); if (href) r.href = href; else r.type = "button"; r.dataset.ms = id; if (id === "wifi") r.dataset.fxTitle = "Connection";
        const i = E("i"), sp = E("span"), b = E("b"); sp.append(b, E("small", "", dk ? tr(dk) : ""));
        const st = E("span", "ms-st"); r.append(i, sp, st, E("span", "ar", "›")); box.appendChild(r);
        const row = {id, dk, sk, ic, ti, href, r, i, b, st}; rows.push(row);
        if (!href) r.onclick = () => open(row, true);
      });
    });
    if (FACH) Object.entries(MERGE).forEach(([k, M]) => { const lead = rows.find(x => x.id === k); if (!lead) return;
      if (M.ti) { lead.ti0 = lead.ti; lead.ti = M.ti; lead.dk = M.dk; lead.r.querySelector("small").textContent = tr(M.dk); }
      lead.teile = M.ids.map(id => rows.find(x => x.id === id)).filter(Boolean); lead.teile.forEach(x => { x.in = lead; x.r.hidden = true; }); });
    if (FACH) list.addEventListener("pointerdown", () => { griff = true; }, {passive: true});
    // nothing gets lost: every group / topic of this tab that no row shows gets a row under «More topics»
    if (PAGE === "settings" || PAGE === "protect") {
      const mine = el => ((el.closest(".grp") || el).dataset.tabOf || "settings") === PAGE;
      const covered = el => rows.some(x => { const t_ = covers(x); return t_ && (t_ === el || t_.contains(el) || el.contains(t_)); });
      const extra = [...document.querySelectorAll("#settings details.grp, #settings details.grp > details.sub")].filter(d => mine(d) && !covered(d)
        && !(d.classList.contains("grp") && d.querySelector(":scope > details.sub")) && d.id !== "pr-card");
      if (extra.length) { const sec = E("section", "mg"); sec.append(E("h2", "mgh", tr("More topics"))); const box = E("div", "mgl"); sec.appendChild(box); list.appendChild(sec);
        extra.forEach(d => { if (!d.dataset.view) d.dataset.msx = "x" + rows.length; const id = d.dataset.view || ("[data-msx=" + d.dataset.msx + "]");
          const r = E("button", "mi"); r.type = "button"; r.dataset.ms = id; const i = E("i"), sp = E("span"), b = E("b"); sp.append(b, E("small", "", ""));
          const st = E("span", "ms-st"); r.append(i, sp, st, E("span", "ar", "›")); box.appendChild(r);
          const row = {id, dk: "", sk: "", r, i, b, st}; rows.push(row); r.onclick = () => open(row, true); }); }
    }
    if (PAGE === "live") return true;
    // the 🔍 top right: searches all rows (also the texts inside their pages)
    const nav = $("header>nav.subnav");
    const find = E("button", "sec", "🔍"); find.type = "button"; find.id = "ms-find"; find.title = tr("Search all settings"); find.setAttribute("aria-label", find.title);
    const q = E("div"); q.id = "ms-q"; const qi = E("input"); qi.type = "search"; qi.id = "ms-qi"; qi.placeholder = tr("Search all settings") + " …"; q.appendChild(qi); list.before(q);
    find.onclick = () => { const o = !q.classList.contains("on"); q.classList.toggle("on", o); if (o) { if (cur) close(); qi.focus(); } else { qi.value = ""; filter(""); } };
    qi.oninput = () => filter(qi.value);
    const tb = document.getElementById("mwbar");                // 639o (4.x): the 🔍 joins the tools at the right end of the row
    if (nav && tb && tb.parentNode === nav) tb.appendChild(find); else if (nav) nav.appendChild(find); else { const rr = E("div"); rr.style.cssText = "display:flex;justify-content:flex-end"; rr.appendChild(find); list.before(rr); }
    return true;
  }
  let none = null;
  function filter(v) {
    const w = v.trim().toLowerCase();
    list.classList.toggle("ms-such", !!w);                   // 🔍 also shows what lies in the drawer «Ausgeschaltet»
    rows.forEach(x => { const els = away(x) ? [] : teile(x);
      const txt = [x.b.textContent, x.dk ? tr(x.dk) : "", x.st.textContent].concat((x.teile || []).map(y => y.dk ? tr(y.dk) : ""), els.map(e => e.textContent)).join(" ").toLowerCase(); x.hit = !w || txt.includes(w); });
    paint(); let any = false;
    list.querySelectorAll(".mg").forEach(g => { const n = [...g.querySelectorAll(".mi:not(.ms-aus)")].some(m => !m.hidden); g.classList.toggle("ms-none", !n); if (n) any = true; });
    if (!none) { none = E("div", "ms-q-none", tr("Nothing found")); list.appendChild(none); } none.hidden = any || !w;
  }
  // a row is shown when its part exists and the page would show it (Simple / Expert, rights, data-need …)
  function shown(el) { if (!el || el.hidden) return false; return getComputedStyle(el).display !== "none"; }
  // the parts of a row on this page (a merged row has several; parts inside another part do not count twice)
  function teile(x) {
    const a = [x].concat(x.teile || []).map(y => (y.href ? null : target(y.id))).filter(Boolean);
    return a.filter((e, i) => a.indexOf(e) === i && !a.some(o => o !== e && o.contains(e)));
  }
  // ---- the drawer «Ausgeschaltet» at the end of each group (moveeye-1): decided ONCE per visit, when a row shows for the first time with its
  // values - a row switched off (or on) now stays under the finger and moves at the next opening of the page. Yellow rows never go in
  let griff = false;                                            // the list was touched before the values came: nothing moves any more
  function einordnen(zu) {
    if (!FACH) return; const da = !!((typeof MAINJ !== "undefined" && MAINJ) || window.__msJ);
    if (da) zu.forEach(([x, z]) => { if (x.fach != null) return; x.fach = !griff && !!(z && z[2]); if (x.fach) x.r.classList.add("ms-fach"); });
    list.querySelectorAll(".mgl").forEach(box => {
      const f = [...box.querySelectorAll(":scope > .ms-fach")]; let h = box.querySelector(":scope > .ms-aus"); if (!f.length) return;
      if (!h) { h = E("button", "mi ms-aus"); h.type = "button"; const i = E("i"), sp = E("span"); i.innerHTML = AUS_SVG; sp.append(E("b"), E("small")); h.append(i, sp, E("span", "ms-st"), E("span", "ar", "▸"));                         // ▸ = opens here, › = opens a window
        h.setAttribute("aria-expanded", "false"); h.onclick = () => fachAuf(box, !box.classList.contains("ms-auf")); }
      // order: what is on (or yellow), the drawer, what is off - each in the order of the list; written only when it changes
      if (h.parentNode !== box || f.some(m => !(h.compareDocumentPosition(m) & 4)) || [...box.children].some(m => m !== h && !m.classList.contains("ms-fach") && (h.compareDocumentPosition(m) & 4))) { box.append(h, ...f); }
      const n = rows.filter(x => x.fach && x.r.parentNode === box && !x.r.hidden), aus = n.filter(x => x.aus);
      const put_ = (e, v) => { if (e.textContent !== v) e.textContent = v; };
      h.hidden = !n.length; put_(h.querySelector("b"), tr("Switched off")); put_(h.querySelector("small"), n.map(x => x.b.textContent).join(", ")); put_(h.querySelector(".ms-st"), String(aus.length));
    });
  }
  const AUS_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M12 3v8M6.6 6.6a7.6 7.6 0 1 0 10.8 0"/></svg>';
  function fachAuf(box, on) { box.classList.toggle("ms-auf", on); const h = box.querySelector(":scope > .ms-aus"); if (h) h.setAttribute("aria-expanded", on ? "true" : "false"); }
  function paint() {
    if (!list) return;
    const d = data();
    // Seiten-Tempo (18.12.2026): first read for every row whether its part is shown, then write - before, every row wrote between two
    // reads and the browser had to work out the styles of the long page again for each row (~200 ms on /settings)
    const seen = rows.map(x => { if (x.in) return [null, false]; if (away(x)) return [null, x.hit !== false];
      const el = target(x.id); return [el, (x === cur || shown(el) || (x.teile || []).some(y => shown(target(y.id)))) && x.hit !== false]; });
    const zu = [];
    rows.forEach((x, i) => {
      const [el, vis] = seen[i];
      if (x.r.hidden !== !vis) x.r.hidden = !vis; if (!vis) return;
      if (!x.i.firstChild) x.i.appendChild(x.ic ? document.createTextNode(x.ic) : iconOf(el));
      const ti = x.ti ? ((TX[L()] || {})[x.ti] ? tr(x.ti) : tt(x.ti)) : titleOf(el); if (ti && x.b.textContent !== ti) x.b.textContent = ti;
      const v = x.sk || SK2[x.id] ? zustand(x.id, d, true) : null; x.aus = !!(v && v[2]); zu.push([x, v]); zeig(x.st, v, "ms-st");
    });
    einordnen(zu);
    list.querySelectorAll(".mg").forEach(g => { g.hidden = ![...g.querySelectorAll(".mi:not(.ms-aus)")].some(m => !m.hidden); });
    fensterMalen(d);
  }
  function zeig(e, v, k) { const tx = v ? v[0] : "", cl = k + (v && v[1] ? " " + v[1] : ""); if (e.textContent !== tx) e.textContent = tx; if (e.className !== cl) e.className = cl; }
  // ---- the open window: the same state as its row in the title line; a topic that is off = its main switch and one sentence (.ms-kurz) -------
  const an_ = v => !!v && v !== "off" && v !== "none" && v !== "0";
  function fensterMalen(d) {
    if (!cur || !page) return; d = d || data(); const bar = page.querySelector("#ms-bar"); let bs = bar.querySelector(":scope > .ms-bst");
    if (!bs) { bs = E("span", "ms-bst"); bar.querySelector(":scope > b").after(bs); }
    zeig(bs, !weg.some(m => m.st) && (cur.sk || SK2[cur.id]) ? zustand(cur.id, d, true) : null, "ms-bst");   // (several topics: each has its own beside its title)
    weg.forEach(m => { const el = m.el, x = m.x; if (!page.contains(el)) return; const z = zustand(x.id, d, false), h = HS[x.id];
      if (m.st) zeig(m.st, z, "ms-st");
      const zu = !!(z && z[2] && h && !m.ganz); let n = 0;
      if (zu) { [[h[0], true], [h[1] || [], false]].forEach(([ks, immer]) => ks.forEach(k => { const q = el.querySelector(k[0] === "#" ? k : '[data-key="' + k + '"]'), w = q && (q.closest("label.row, .sl, .row") || q);
          if (!w || !el.contains(w)) return; const on = immer || an_(d[0][k]); w.classList.toggle("ms-haupt", on); if (on && immer) n++;
          for (let p = on ? w.parentElement : null; p && p !== el; p = p.parentElement) if (p.tagName === "DETAILS" && !p.open) p.open = true; }));
        if (n && !el.querySelector(":scope > .ms-satz")) el.appendChild(E("p", "ms-satz", tr("Switch it on to see all settings – your values stay saved."))); }
      if (el.classList.contains("ms-kurz") !== (zu && n > 0)) el.classList.toggle("ms-kurz", zu && n > 0); });
  }
  // a link, 🔍 or a jump leads to a setting that the short view hides: show everything of this topic until the window closes
  function ganz(el) { let g = false; weg.forEach(m => { if (!el || m.el.contains(el)) { m.ganz = true; if (m.el.classList.contains("ms-kurz")) { m.el.classList.remove("ms-kurz"); g = true; } } }); return g; }
  // ---- one page per topic: the part moves into #ms-page and back to its place ---------------------------------------------
  let weg = [];                                             // the parts in the window: {el, mark (their place), x (row), war (was open), st, ganz}
  // 639zzzzx (owner 15.11.2026): #ms-page is a window over the list; 09.12.2026 (owner, «alle Untermenüs wie Radio»): in every style,
  // «Ganze Seite» = the whole screen, also on the Sim tab - symbol + title top left, the round ✕ top right (Live: no rows)
  const fxOn = () => PAGE !== "live" && !!(window.MWFX && MWFX.on && MWFX.on());
  function open(row, push) {
    if (row.href && !away(row)) { row.r.click(); return; }   // «Verbindung»: the row keeps its id (favourites, ?open=wifi), its page opens
    if (row.in) { open(row.in, push); const e = target(row.id); if (e && cur === row.in) reveal(e, false); return; }   // a merged topic: the window of its row, at its place
    const els = row.href ? [] : teile(row); if (!els.length) return; const el = els[0];
    const was = !!cur, fx = fxOn() || page.classList.contains("fx-win");
    if (cur) close(true);
    const h = list.parentNode; if (h && h !== host) { host.classList.remove("ms-pg"); host = h; }      // Live moves its parts (536): the list's place counts
    if (page.parentNode !== host) host.appendChild(page); if (hideBox.parentNode !== host) host.appendChild(hideBox);
    cur = row; const vis = els.length > 1 ? els.filter(e => shown(e) || e === el) : els, such = list.classList.contains("ms-such");
    const box = vis.length > 1 ? E("div", "ms-teile") : page.lastChild; if (box !== page.lastChild) page.lastChild.appendChild(box);
    vis.forEach(e => { const mark = document.createComment("ms"), x = [row].concat(row.teile || []).find(y => target(y.id) === e) || row, m = {el: e, mark, x, war: "", st: null, ganz: such};
      if (box !== page.lastChild) { const th = E("h3", "ms-th", x.ti0 ? (tr(x.ti0) !== x.ti0 ? tr(x.ti0) : tt(x.ti0)) : titleOf(e)); m.st = E("span", "ms-st"); th.appendChild(m.st); box.appendChild(th); }
      e.before(mark); box.appendChild(e); weg.push(m); if (e.tagName === "DETAILS") { m.war = e.open; e.open = true; } e.hidden = false; });
    page.querySelector("#ms-bar b").textContent = row.b.textContent || titleOf(el);
    if (window.MWFX && MWFX.head) MWFX.head(page.querySelector("#ms-bar"), row.i.firstChild || iconOf(el), null);
    fensterMalen();
    document.body.classList.add("ms-sub");
    if (fx) MWFX.show(page, {bar: page.querySelector("#ms-bar"), x: page.querySelector("#ms-back"), ret: row.r, close: () => page.querySelector("#ms-back").onclick()});
    else host.classList.add("ms-pg");
    // a window already open (tabOpen, a hit of 🔍): its content changes, no second window in the history
    if (push) { try { history[was && fx ? "replaceState" : "pushState"]({ms: row.id}, "", "#s=" + encodeURIComponent(row.id)); } catch (e) {} }
    if (!fx) window.scrollTo(0, 0);
  }
  function close(keep) {
    if (!cur) return;
    if (!keep && page.classList.contains("fx-win")) { const w = cur; MWFX.hide(page, () => { if (cur === w) shut(false, true); }); return; }
    shut(keep, false);
  }
  function shut(keep, fx) {
    if (!cur) return;
    weg.forEach(m => { const e = m.el; e.classList.remove("ms-kurz"); e.querySelectorAll(".ms-haupt").forEach(h => h.classList.remove("ms-haupt")); e.querySelectorAll(":scope > .ms-satz").forEach(h => h.remove());
      if (!page.contains(e)) { m.mark.remove(); return; }           // (regroup() took it to its new place)
      if (m.mark.parentNode) { m.mark.replaceWith(e); if (e.tagName === "DETAILS" && !m.war) e.open = false; } else hideBox.appendChild(e); });
    weg = []; page.lastChild.textContent = ""; const was = cur; cur = null;
    if (!keep) { host.classList.remove("ms-pg"); document.body.classList.remove("ms-sub"); paint();
      const bx = was.r.parentNode; if (was.fach && bx && !bx.classList.contains("ms-auf")) fachAuf(bx, true);      // opened by a link: its row lies in the drawer
      if (!fx) setTimeout(() => was.r.scrollIntoView({block: "center"}), 0);
      if (location.hash.startsWith("#s=")) { try { history.replaceState(null, "", location.pathname + location.search); } catch (e) {} } }
  }
  window.addEventListener("popstate", e => { const id = e.state && e.state.ms; if (id) { const r = rows.find(x => x.id === id); if (r) open(r, false); } else close(); });
  // haupt-42 (owner 27.12.2026): a row tapped before the tab was built (slow device) - regroup() (530) took the card out of the open window and left
  // it empty. Now the window gets the finished card, after initSections() (it folds the cards) and before the next picture; a part that is gone closes it.
  // Cards that regroup() leaves alone (Symbole, Unterseiten, Stil) stay where they are
  if ((PAGE === "settings" || PAGE === "protect") && typeof regroup === "function") { const rg = regroup; regroup = function () {
    const r = rg.apply(this, arguments);
    if (cur) queueMicrotask(() => { if (!cur || weg.every(m => page.contains(m.el))) return; const was = cur; open(was, false); if (cur && !weg.some(m => page.contains(m.el))) close(); });
    return r; }; }
  // old links: ?open=<view> and #s=<id> open the subpage (also when the view sits inside a row's part)
  // 4.x (tote Links, 29.11.2026): a jump finds its row also by id (#c-hub, c-<tool>), by the topic name of a card (data-secview)
  // and by an element inside the row's part (a setting, a sub-topic) - before, ?setting=… and #anchors scrolled to the hidden list
  const viewEls = v => { try { return [...document.querySelectorAll('[data-view="' + CSS.escape(v) + '"], [data-secview="' + CSS.escape(v) + '"]')]; } catch (e) { return []; } };
  function rowOf(els) {
    els = els.filter(Boolean); if (!els.length) return null;
    return rows.find(x => { const t_ = x.href ? null : target(x.id); return t_ && els.some(el => t_ === el || t_.contains(el)); }) || null;
  }
  function rowFor(v) {
    if (!v) return null;
    return rows.find(x => x.id === v || x.id === "#" + v) || rowOf([document.getElementById(v), document.getElementById("c-" + v)].concat(viewEls(v)));
  }
  function reveal(el, mark_) {                             // inside the open subpage: unfold the way to it, scroll there, mark it shortly
    if (!el) return;
    if (el.tagName !== "DETAILS" || !weg.some(m => m.el === el)) { if (!el.closest(".ms-haupt")) ganz(el); }
    for (let p = el.parentElement; p && p.id !== "ms-page"; p = p.parentElement) if (p.tagName === "DETAILS" && !p.open) {
      const sm = p.querySelector(":scope > summary"); if (sm) sm.click(); else p.open = true; }
    if (el.tagName === "DETAILS" && !el.open) el.open = true;
    el.hidden = false;
    if (mark_) { el.classList.remove("mw-hl"); void el.offsetWidth; el.classList.add("mw-hl"); }
    setTimeout(() => el.scrollIntoView({behavior: "smooth", block: mark_ ? "center" : "start"}), 80);
  }
  function openId(v, push) {
    let r = rowFor(v); if (r && !r.href && !target(r.id)) r = null;   // the row's part is not on the page («Einfach»)
    if (!r) { const sc = rows.find(x => x.href && x.id === "@" + v); if (sc) { location.href = sc.href; return true; } }   // 06.12.2026: a shortcut «→ …»
    if (!r) {                                              // a whole group (grp:sys …): show its first row in the list and mark it
      const g = viewEls(v).find(e => e.classList.contains("grp")); if (!g) return false;
      const fr = rows.find(x => { const t_ = x.href ? null : target(x.id); return t_ && g.contains(t_) && !x.r.hidden && !x.fach; }) || rows.find(x => { const t_ = x.href ? null : target(x.id); return t_ && g.contains(t_) && !x.r.hidden; }); if (!fr) return false;
      if (cur) close(); if (fr.fach) fachAuf(fr.r.parentNode, true); fr.r.classList.remove("mw-hl"); void fr.r.offsetWidth; fr.r.classList.add("mw-hl");
      for (let p = fr.r.parentElement; p && p !== list; p = p.parentElement) if (p.tagName === "DETAILS" && !p.open) p.open = true;   // 639wl: its group folded
      setTimeout(() => fr.r.scrollIntoView({behavior: "smooth", block: "center"}), 80); return true;
    }
    if (cur !== (r.in || r)) open(r, push);
    const el = [document.getElementById(v)].concat(viewEls(v)).find(e => e && page.contains(e) && (weg.length > 1 ? !!cur && v !== cur.id : !weg.some(m => m.el === e)));
    if (el) reveal(el, false);
    return true;
  }
  window.msOpen = v => openId(v, true);
  window.msFind = v => !!rowFor(v);
  const tabOf = d => { if (d && d.closest("#ms-page")) return document.body.dataset.tab;   // already on this page's subpage
    if (d && (PAGE === "settings" || PAGE === "protect") && rowOf([d])) return document.body.dataset.tab;   // 07.12.2026: a row of this page shows it (Aufnahme: Einstellungen › Aufnahme)
    const g = d && (d.closest(".grp") || d); return g ? (g.dataset.tabOf || "settings") : ""; };
  if (typeof tabOpen === "function") { const o = tabOpen; tabOpen = function (v) {
    const d = viewEls(v).find(e => e.closest("#settings, #ms-page"));
    if (d && tabOf(d) === document.body.dataset.tab && openId(v, true)) return; return o.apply(this, arguments); }; }
  // ?setting=<key> (keyOpen, 530): open the subpage with the setting, then mark it there (another tab: go there)
  if (typeof keyOpen === "function") { const ko = keyOpen; keyOpen = function (k, again) {
    let r_ = null; try { r_ = document.querySelector('#settings [data-key="' + CSS.escape(k) + '"]:not(select):not(input), #ms-page [data-key="' + CSS.escape(k) + '"]:not(select):not(input)')
      || document.querySelector('#settings [data-key="' + CSS.escape(k) + '"], #ms-page [data-key="' + CSS.escape(k) + '"]'); } catch (e) {}
    if (!r_) return ko.apply(this, arguments);
    const row = r_.closest(".row, .sl, label") || r_, tab = tabOf(row);
    if (tab && tab !== document.body.dataset.tab) { location.href = "/" + tab + "?setting=" + encodeURIComponent(k); return true; }
    const rr = rowOf([row]);
    if (!rr) { const sc = rows.find(x => { if (!x.href || x.id.length < 2 || x.id[0] !== "@") return false; const t_ = target(x.id.slice(1)); return t_ && (t_ === row || t_.contains(row)); });
      if (sc) { location.href = sc.href.split("#")[0].split("?")[0] + "?setting=" + encodeURIComponent(k); return true; }   // 07.12.2026: only a shortcut «→ …» here - to its main place
      return ko.apply(this, arguments); }
    if (cur !== (rr.in || rr)) open(rr.in || rr, true);
    if (!again) reveal(row, true); else setTimeout(() => row.scrollIntoView({behavior: "auto", block: "center"}), 60);
    return true; }; }
  // ---- Schutz: the big card (Off / Watchful / Full, one status line, the problems), the mode tiles ---------------------------
  let top = null, stl = null, probs = null, mode = null; const virt = {};
  function protectTop() {
    if (PAGE !== "protect" || !list) return;
    const pb = $("#protect-box"); if (!pb) return;
    if (!top) { top = E("div", "card sk-card"); top.id = "sk-top"; stl = E("div", "sk-status"); stl.id = "sk-status"; stl.setAttribute("role", "status");
      probs = E("div"); probs.id = "sk-probs"; probs.hidden = get("probs") !== "1";
      stl.onclick = () => { if (!/bad|hint/.test(stl.className)) return; probs.hidden = !probs.hidden; put("probs", probs.hidden ? "0" : "1"); stl.dataset.k = ""; skPaint(); };
      mode = E("div", "card sk-card"); mode.id = "sk-mode";
      // 5.18.0 (owner 21.12.2026): «Schutz-Werkzeuge» without the shortcuts Gehtest, Platz einrichten, Uhrzeit/Standort/Temperatur and
      // Selbstdiagnose (main places: Einst. › Erkennung, sub tab «Platz einrichten», Einst. › Ort & Uhr, Einstellungen / 🩺) - «where» has no row now
      ["tools", "siren", "dev", "where"].forEach(k => { const v = E("div", "card"); v.id = "sk-v-" + k; v.style.padding = "12px 14px"; v.textContent = "⏳ …"; hideBox.appendChild(v); virt[k] = v; });   // «⏳ …» until its parts are there (below)
      const q = $("#ms-q"); (q || list).before(top, mode); }
    const keep = (box, el) => { if (el && el.parentNode !== box) box.appendChild(el); };
    keep(top, pb); keep(top, stl); keep(top, probs); keep(top, $("#pr-night")); keep(top, $("#pr-err")); keep(mode, $("#mode-box"));
    const amp = pb.querySelector(":scope > .prt-amp"); if (amp) { probs.textContent = ""; probs.appendChild(amp); }
    const parts = {tools: [".btns", ".prt-test"], siren: ["details.more"], dev: [".prt-dev", ".prt-things"]};
    if ([".btns", ".prt-test", "details.more", ".prt-dev", ".prt-things"].some(q => pb.querySelector(":scope > " + q)))
      Object.entries(parts).forEach(([k, qs]) => { virt[k].textContent = "";
        qs.forEach(q => { const x = pb.querySelector(":scope > " + q); if (x) { virt[k].appendChild(x); if (x.tagName === "DETAILS") { x.open = true; x.firstChild.style.display = "none"; } } }); });
    if (virt.where.firstChild && virt.where.firstChild.nodeType === 3) virt.where.textContent = "";
    const ps = $("#pr-state"); [ps && ps.parentNode, $("#pr-disarm") && $("#pr-disarm").parentNode, $("#pr-time"), $("#pr-gps"), $("#pr-env")]
      .forEach(x => { if (x && x.closest("#pr-card")) virt.where.appendChild(x); });
    if (!$("#sk-to-setup")) { const a = E("a", "btn sec", "⚙ " + tr("d:to:setup")); a.id = "sk-to-setup"; a.href = "/settings#s=sec%3ASetup";   // 06.12.2026: one main place
      a.style.cssText = "display:inline-block;margin-top:8px"; virt.where.appendChild(a); }
    [$("#pl-card"), $("#pr-wt"), $("#hcard"), $("#alarm-chain")].forEach(x => { if (x && !x.closest("#ms-hide, #ms-page")) hideBox.appendChild(x); });
    skPaint();
  }
  function skPaint() {
    if (!stl) return;
    const S = window.__lastState || {}, P = S.protect || {}, b = S.battery || {};
    const items = P.items || [], bad = items.filter(x => !x.minor).length, minor = items.length - bad, parts = [];
    if (b.on && typeof b.pct === "number") { const plug = (b.src === "ups" && !b.on_battery && !b.unclear) || !!b.charging;
      parts.push((plug ? "🔌 " : "🔋 ") + Math.round(b.pct) + " %"); if (plug) parts.push(b.charging ? tt("charging") : tr("on mains power")); if (b.unclear) parts.push(tt("Mains or battery? Unclear")); }
    const key = [parts.join("|"), bad, minor, probs.hidden, L()].join("~"); if (stl.dataset.k === key) return; stl.dataset.k = key;
    stl.textContent = ""; stl.className = "sk-status" + (bad ? " bad" : (minor ? " hint" : ""));
    const sp = E("span", "sk-s"); if (parts.length) sp.append(parts.join(" · ") + " · ");
    if (bad) sp.append(E("b", "", "🔴 " + (bad === 1 ? tr("1 problem") : bad + " " + tr("problems"))));
    else sp.append("✅ " + tr("all ok") + (minor ? " · " + (minor === 1 ? tr("1 hint") : minor + " " + tr("hints")) : ""));
    stl.appendChild(sp);
    if (bad || minor) { const f = E("button", bad ? "" : "sec", (bad ? tr("Fix") + " " : "") + (probs.hidden ? "›" : "⌄")); f.type = "button"; stl.appendChild(f); }
    if (!(bad || minor)) probs.hidden = true;
  }
  document.addEventListener("change", e => { if (cur && page.contains(e.target)) setTimeout(paint, 0); });      // (the row and the window follow at once)
  window.addEventListener("pageshow", e => { if (e.persisted && FACH && list && !cur) { griff = false;       // «Zurück» of the browser: this is a new opening of the page
    list.querySelectorAll(".ms-aus").forEach(h => h.remove()); rows.forEach(x => { x.fach = null; x.r.classList.remove("ms-fach"); });
    list.querySelectorAll(".mgl").forEach(b => { b.classList.remove("ms-auf"); rows.filter(x => x.r.parentNode === b).forEach(x => b.appendChild(x.r)); }); paint(); } });
  // ---- start: when the page has built its parts ----------------------------------------------------------------------------
  function tick() { if (!list && !build()) { if (window.MWBAU && MWBAU.wartet("ms") && !MWBAU.wartet("seite")) MWBAU.fertig("ms"); return; }   // nothing to build: do not hold the page
    try { protectTop(); } catch (e) {}
    if (PAGE === "sim" || PAGE === "history" || PAGE === "cams" || PAGE === "live") rows.forEach(x => { const el = x.href ? null : target(x.id);   // the cards of the rows: out of sight, at hand for their page
      if (el && x !== cur && !el.closest("#ms-hide, #ms-page")) { const m = document.createComment("ms-home"); el.before(m); x.home = m; hideBox.appendChild(el); } });
    paint(); if (window.MWBAU && MWBAU.wartet("ms") && !MWBAU.wartet("seite")) MWBAU.fertig("ms"); }
  // 639zzzzzzzzzzz: the tab is built («seite») - build / paint the rows at once instead of waiting for the next tick (0.7 / 1 s; only while hidden)
  document.addEventListener("mwbau", e => { if (e.detail === "seite" && window.MWBAU && MWBAU.wartet("ms")) tick();
    else if (list && /^(mz|pl)$/.test(e.detail)) tick(); });   // 18.12.2026: late cards are there (mz: /api/zentral 639zzzzzzzzz, pl: «Platz» 537) -
                                                                // their rows before the page shows
  // 07.12.2026: #s=<topic> that only «Experte» shows (Morse & Funk, Simulator, Claude, Cloud, Homepage …): switch there first - like ?open= / ?setting= (530)
  function expertFor(v) {
    if (!window.MWB || !document.querySelector("#settings [data-key]")) return;
    const sec = /^sec:/.test(v) ? v.slice(4) : "", z = /^z:/.test(v) ? v.slice(2) : "";
    const sw = ok => { if (ok && !cur && !openId(v, false)) MWB.setSimple(false); };   // setSimple(false) does nothing when «Experte» is on already
    if (sec) fetch("/api/schema?simple=0&lang=en", {cache: "no-store"}).then(r => r.json()).then(j => sw((j || []).some(x => x && x.id === sec))).catch(() => {});
    else if (z) fetch("/api/zentral", {cache: "no-store"}).then(r => r.json()).then(j => sw(!!(j && j.ok && (j.cards || []).some(c => c.id === z)))).catch(() => {});
  }
  // 5.38.0: like ?open= / ?setting= (linkWarten, 530) - Einstellungen / Schutz: open the link only when the tab is built; before, on a slow device the
  // card went into the window and regroup() took it out again (empty window «Akku»). Who opens something himself meanwhile keeps it
  let started = false, wt = 0; const lw = (PAGE === "settings" || PAGE === "protect") && typeof linkWarten === "function" ? linkWarten() : () => 0;
  const go = () => { tick(); link(); };
  const link = () => { if (!list || started || wt) return; const w = lw();
    if (w === 1) { wt = setTimeout(() => { wt = 0; link(); }, 200); return; }
    started = true; if (w === 2) return;
    const h = decodeURIComponent((location.hash.match(/^#s=(.+)$/) || [])[1] || "");
    // 30.11.2026: a part made late by its script (#wt-card after the first /api/walktest) - try for a few seconds (links from Live / Mehr)
    if (h) { let n_ = 0; const tryS = () => { if (cur || openId(h, false) || ++n_ >= 12) return; if (n_ === 3) expertFor(h); setTimeout(tryS, 400); }; tryS(); return; }
    // 4.x (tote Links): old anchors (/sim#c-hub, /protect#sec:Notifications, /protect#sched-list …) open their subpage
    let a_ = ""; try { a_ = decodeURIComponent(location.hash.slice(1)); } catch (e) {}
    if (!a_ || /[=&]/.test(a_)) return;
    let n = 0; const h0 = location.hash;
    const tryA = () => {                                   // the page may still build the part (push cards …): try for a few seconds
      if (cur || location.hash !== h0) return;             // the user went on meanwhile
      const r = rowFor(a_); paint();
      if (r && !(r.in || r).r.hidden && (r.href || target(r.id))) { openId(a_, false); if (!r.href) try { history.replaceState({ms: r.id}, "", location.pathname + location.search + "#s=" + encodeURIComponent(r.id)); } catch (e) {} return; }
      if (++n < 12) { setTimeout(tryA, 400); return; }
      if (!r && (PAGE === "settings" || PAGE === "protect") && typeof tabOpen === "function" && viewEls(a_).length) tabOpen(a_); };
    tryA(); };
  setTimeout(go, 700); setInterval(() => { if (!started) go(); else tick(); }, 1000);
  if (PAGE === "sim" || PAGE === "history" || PAGE === "cams") { const f = async () => { try { window.__msJ = await (await fetch("/api/state", {cache: "no-store"})).json(); } catch (e) {} };
    f(); setInterval(f, 3000); }
})();
</script>"""


# ---- 29.12.2026 (moveeye-1): what the rows need to know and /api/state did not say (only yes / no, no names, no addresses) ----------------
MS_HK = {"run": False}


def ms_hk_ok():
    """does Homebridge run? the last known answer - hk_active() asks systemd (may take seconds), so it is asked beside /api/state, not in it"""
    if time.time() - HK["active"][0] > 30 and not MS_HK["run"]:
        MS_HK["run"] = True

        def ask():
            try:
                hk_active()
            except Exception as e:
                log_quiet("ms-hk", e)
            finally:
                MS_HK["run"] = False
        threading.Thread(target=ask, daemon=True, name="ms-hk").start()
    return bool(HK["active"][1])


def ms_zst(admin=True):
    """{topic: state} for MS_ST: is the part behind a switch really there? A part that is missing or fails is left out"""
    G, out = globals(), {}

    def put(k, f):
        try:
            out[k] = f()
        except KeyError:                                       # quiet: this part of the program is not there (no zip) - the row shows no guess
            pass
        except Exception as e:
            log_quiet("ms-zst " + k, e)
    put("esc", lambda: bool(CFG.get("escalate_on")))
    put("stv", lambda: any((G["STV"]["devs"].get(e["id"]) is not None and G["STV"]["devs"][e["id"]].h.get("ok") is not False) for e in G["stv_entries"]()))
    put("btn", lambda: not str(G["LEDBTN"].get("msg") or "").startswith(("no GPIO", "error")))
    put("flp", lambda: bool(G["FLP"].get("connected")))
    put("pad", lambda: {"on": bool(CFG.get("padpi_on", True)), "ok": bool(G["PADPI"].get("fd") is not None)})
    if admin:
        put("hk", lambda: {"on": bool(CFG.get("hk_on")), "ok": bool(CFG.get("hk_on")) and not G["HK"].get("err") and ms_hk_ok()})
        put("cloud", lambda: {"on": bool(CFG.get("blinki_cloud_on")), "ok": bool(G["blinki_cloud_ready"]())})
        put("guide", lambda: bool(G["cc_cloud_ok"]()))
    return out


def ms_tx():
    keys = list(_HX_MS) + list(_DX_MS)
    out = {"de": {k: DE.get(k, k) for k in keys}, "en": dict({k: k for k in _HX_MS}, **_DX_EN)}
    out["en"].update({"Device & battery": "Battery & power", "Device: tamper and backup": "Tamper & backup"})   # 5.8.0 (Menü V1): clear names
    for L in ("fr", "it", "rm"):
        out[L] = {k: TRX[L].get(k) or k for k in keys}
    return out


# ---- the TV view under «Mehr» (the same buttons as before in the card «Modus») -------------------------------------------
SK_TV_JS = r"""<script>
(function () {                                             // 639zzzg: «📺 TV-Anzeige» under «Mehr»
  const main = document.querySelector("main"); if (!main || document.getElementById("sk-tv")) return;
  const c = document.createElement("div"); c.id = "sk-tv"; c.className = "mi"; c.style.cssText = "display:block;cursor:default"; c.hidden = true;
  const ab = document.getElementById("m-about"); if (ab) ab.before(c); else main.appendChild(c);
  const E = (tag, cls, txt) => { const e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; };
  let k0 = "";
  async function go() {
    let j = null; try { j = await (await fetch("/api/state", {cache: "no-store"})).json(); } catch (e) {}
    const T = j && j.state && j.state.tv; if (!T) { setTimeout(go, 15000); return; }
    const key = [T.on, T.browser, T.auto, T.url, T.msg, T.sim, T.sim_ok, typeof LANG !== "undefined" ? LANG : ""].join("|");
    if (key !== k0) { k0 = key; c.hidden = false; c.textContent = "";
      const h = E("div", "", ""); h.style.cssText = "display:flex;align-items:center;gap:12px"; h.append(E("i", "", "📺"), E("b", "", t("TV view"))); c.appendChild(h);
      const r = E("div", "row"); r.style.cssText = "margin-top:10px;flex-wrap:wrap;gap:6px;display:flex";
      const tv = async b => { const x = await post("/api/tv", b); if (!x || !x.ok) alert("⚠ " + ((x && x.error) || "error")); k0 = ""; go(); };
      if (T.browser) { const b = E("button", T.on ? "" : "sec", T.on ? t("Stop on the HDMI") : t("Show on the HDMI")); b.type = "button"; b.onclick = () => tv({on: !T.on}); r.append(b); }
      if (T.sim_ok) { const b = E("button", T.sim ? "" : "sec", T.sim ? t("Stop the TV mode of the simulator") : "🎮 " + t("TV mode in the 3D simulator")); b.type = "button"; b.onclick = () => tv({sim: !T.sim}); r.append(b); }
      const a = E("a", "btn sec", "🔗 " + t("Open the link")); a.href = T.url; a.target = "_blank"; r.append(a);
      const cp = E("button", "sec", "📋"); cp.type = "button"; cp.title = t("Copy the link");
      cp.onclick = () => { try { navigator.clipboard.writeText(location.origin + T.url); } catch (e) {} }; r.append(cp);
      if (typeof qrBtn === "function") r.append(qrBtn(location.origin + T.url, t("TV view"), {secret: true}));
      c.appendChild(r);
      const l = E("label", "row pr-sw"); l.style.cssText = "display:flex;gap:10px;align-items:center;margin-top:8px"; const cb = E("input", "sw"); cb.type = "checkbox"; cb.checked = !!T.auto;
      cb.onchange = () => post("/api/tv", {auto: cb.checked}); const sp = E("span", "mut", t("tv-auto")); sp.style.flex = "1"; l.append(sp, cb); c.appendChild(l);
      if (T.msg && T.msg !== "on" && T.msg !== "off") c.appendChild(E("div", "err", t(T.msg))); }
    setTimeout(go, 5000);
  }
  go();
})();
</script>"""


def _sk_tv_de():
    """the German TV texts of the main page (530) - the page «Mehr» has its own I18N.de"""
    m = re.search(r'Object\.assign\(I18N\.de, (\{"TV view".*?\})\);', WEB_PAGE)
    try:
        d = json.loads(m.group(1)) if m else {}
    except Exception:
        d = {}
    return {k: v for k, v in d.items() if k in ("TV view", "Stop on the HDMI", "Show on the HDMI", "Open the link", "Copy the link", "Link copied",
                                                  "Stop the TV mode of the simulator", "TV mode in the 3D simulator", "tv-auto")}


# 30.11.2026 (owner): not on Live any more - the block «Gehtest & Tipps» moved (Gehtest -> Einstellungen › Erkennung, Tipps -> «?»)
_MS_ACTIVE = {"settings": "settings", "protect": "protect", "sim": "sim", "rec": "history", "cams": "cams"}


# PAGE_FILTERS (P8b): früher Hülle um render_page
def _pf_639zzzg(out, active, page):                                 # + 639zzzg: «Mehr-Stil» on Einstellungen, Schutz, Sim, Verlauf; the TV view under «Mehr»
    pg = _MS_ACTIVE.get(active)
    if pg == "history" and 'id="statcard"' not in out:
        pg = None                                              # the other pages of «Verlauf» (timeline, diary …) stay as they are
    if pg in ("settings", "protect") and 'id="settings"' not in out:
        pg = None
    if pg and MS_PAGES and "</body>" in out and "</head>" in out:
        out = out.replace("</head>", MS_CSS + "</head>", 1)
        i = out.rfind("</body>")
        tag = ("<script>window.MS_PAGE=" + json.dumps(pg) + ";window.MS_CONF=" + json.dumps(MS_PAGES, ensure_ascii=False) + ";window.MS_TX="
               + json.dumps(ms_tx(), ensure_ascii=False).replace("</", "<\\/") + ";</script>")
        out = out[:i] + tag + MS_JS + out[i:]
    elif active == "more" and 'id="m-about"' in out and "</body>" in out:
        de = "<script>try{Object.assign(I18N.de," + json.dumps(_sk_tv_de(), ensure_ascii=False).replace("</", "<\\/") + ")}catch(e){}</script>"
        i = out.rfind("</body>")
        out = out[:i] + de + SK_TV_JS + out[i:]
    return out


PAGE_FILTERS.append(_pf_639zzzg)


def ms_selftest():
    for k in list(_HX_MS) + list(_DX_MS):
        assert DE.get(k) and all(TRX[L].get(k) for L in ("fr", "it", "rm")), "639zzzg: text " + k
    assert set(_DX_EN) == set(_DX_MS), "639zzzg: English row lines"
    for pg, groups in MS_PAGES.items():
        for g, items in groups:
            assert g in _HX_MS, "639zzzg: group " + g
            for it in items:
                assert not it[1] or it[1] in _DX_MS, "639zzzg: line " + it[1]
                assert not it[2] or ("    " + it[2] + ": ") in MS_JS or (", " + it[2] + ": ") in MS_JS, "639zzzg: state function " + it[2]
    p = render_page(WEB_PAGE, "settings")
    assert "ms-css" in p and "msInit" in p and 'MS_PAGE="settings"' in p, "639zzzg: settings"
    m = render_page(MORE_PAGE, "more")
    assert "sk-tv" in m and '"TV view"' in m, "639zzzg: TV view under «Mehr»"
    return "rows with one state function each, one page per topic, 🔍 over all rows; Schutz on top; TV view under «Mehr»"


SELFTEST_EXTRA.append(("«Mehr» style on all pages (639zzzg)", ms_selftest))


# ---- the window (Tkinter): the same rows - a click shows ONE topic with «‹ Zurück» (570 _build_sidebar calls _ms_tk_rows) ----------
def _mst(on):
    return (tr("on"), "on") if on else (tr("off"), "")


def _ms_tk_servo():
    sb = str(STATE.get("servo_backend") or "")
    if not sb or sb == "none":
        return tr("no head"), ""
    if (STATE.get("servo") or {}).get("estop"):
        return tr("emergency stop"), "bad"
    return (tr("follows persons"), "on") if CFG.get("track_person") else (tr("ready"), "")


def _ms_tk_batt():
    b = STATE.get("battery") or {}
    if not (b.get("on") and isinstance(b.get("pct"), (int, float))):
        return tr("no battery"), ""
    p = b["pct"]
    if b.get("unclear"):                                    # mains or battery not readable (100)
        return "🔋 %d %% ?" % round(p), ""
    plug = (b.get("src") == "ups" and not b.get("on_battery")) or bool(b.get("charging"))
    return ("🔌 " if plug else "🔋 ") + "%d %%" % round(p), "" if plug else ("bad" if p < 15 else ("warn" if p < 30 else ""))


def _ms_tk_updates():
    m = {"auto": (tr("automatic"), "on"), "dev": (tr("developer"), "on"), "off": (tr("by hand"), "")}.get(CFG.get("update_mode") or "off", (str(CFG.get("update_mode")), ""))
    return m if str(CFG.get("update_url") or "").strip() else (m[0] + " · " + tr("no source"), "warn")


def _ms_tk_push():
    if not CFG.get("notify_on"):
        return _mst(False)
    return {"off": (tr("not set up"), "warn"), "paused": (tr("paused"), "warn"), "quiet hours": (tr("quiet hours"), "")}.get(STATE.get("notify_status"), _mst(True))


# one function per topic (the same rules as MS_ST on the web page)
MS_TK_ST = {
    "Camera / Servos": _ms_tk_servo, "Patrol": lambda: _mst(CFG.get("patrol")), "Timelapse": lambda: _mst(CFG.get("timelapse_on")),
    "Window to the past": lambda: _mst(CFG.get("zf_on")), "Detection": lambda: _mst(CFG.get("detection_on")),
    "AI detection": lambda: _mst(False) if not CFG.get("ai_enabled") else ((tr("model missing"), "warn") if "no model" in str(STATE.get("ai_status") or "") else _mst(True)),
    "Thermal camera": lambda: _mst(False) if not (CFG.get("thermal_on") or CFG.get("thermal_alarm")) else (_mst(True) if STATE.get("thermal") == "connected" else (tr("not connected"), "warn")),
    "Vehicle filter": lambda: _mst(CFG.get("car_filter")), "Rain": lambda: (tr("automatic"), "on") if CFG.get("rain_auto") else _mst(False),
    "Wind": lambda: (tr("automatic"), "on") if CFG.get("wind_auto") else _mst(False),
    "Low light": lambda: (tr("night vision"), "on") if CFG.get("nightvision") else ((tr("automatic"), "on") if CFG.get("lowlight_auto") or CFG.get("nightvision_auto") else _mst(False)),
    "Auto-tune": lambda: _mst(CFG.get("auto_tune")),
    "Lights": lambda: (tr("no light connected"), "") if not ((STATE.get("light_cfg") or {}).get("white_out") or (STATE.get("light_cfg") or {}).get("ir_out"))
    else _mst((STATE.get("light_cfg") or {}).get("white") != "off" or (STATE.get("light_cfg") or {}).get("ir") != "off"),
    "Loudspeaker": lambda: (tr("no loudspeaker"), "") if not (STATE.get("audio") or {}).get("spk") else _mst(CFG.get("siren_on") and CFG.get("siren_on") != "off"),
    "Microphone": lambda: _mst(False) if not CFG.get("audio_in") else (_mst(True) if (STATE.get("audio") or {}).get("mic") else (tr("no microphone"), "")),
    "Clap switch": lambda: _mst(CFG.get("clap_on")), "Bless you": lambda: _mst(CFG.get("sneeze_on")), "Wake-up alarm": lambda: _mst(CFG.get("wake_on")),
    "Relays": lambda: _mst(CFG.get("relays_on") and any((r or {}).get("mode", "off") != "off" for r in (CFG.get("relays") or []))),
    "Extra sensors": lambda: _mst(CFG.get("sens_on") and CFG.get("sensors")),
    "Storm warning": lambda: _mst(False) if not CFG.get("storm_on") else (_mst(True) if (STATE.get("storm") or {}).get("p") is not None or (STATE.get("storm") or {}).get("meter_ok") else (tr("no sensor"), "")),
    "GPS module": lambda: _mst(CFG.get("gpsmod_on")), "Battery": _ms_tk_batt, "Power saving": lambda: _mst(CFG.get("eco_on")),
    "Solar panel": lambda: _mst(CFG.get("solar_on")), "Web stream": lambda: _mst(CFG.get("web_stream")),
    "Guest access": lambda: (tr("active"), "on") if (STATE.get("guest") or {}).get("active") else _mst(False),
    "MQTT / Home Assistant": lambda: _mst(CFG.get("mqtt_on")), "Updates": _ms_tk_updates, "Notifications": _ms_tk_push,
    "Recording": lambda: _mst(CFG.get("record")), "Night report": lambda: _mst(CFG.get("report_on")), "Theft protection": lambda: _mst(CFG.get("tamper_on")),
    "Reference scan": lambda: _mst(CFG.get("refscan_on_arm") or float(CFG.get("refscan_every") or 0) > 0),
    "Backup": lambda: _mst(CFG.get("backup_type") and CFG.get("backup_type") != "off"), "Camping / protection": lambda: _mst(STATE.get("camping")),
}


# 4.97.1: the symbol of a group card in the window (ids of ui_gemeinsam.json «einstellungen»); simple signs like TK_GROUP_ICONS,
# coloured (accent) or plain (grey) after «Symbole: farbig / einfach» (tk_icons)
MS_TK_GIC = {"camhead": "▣", "record": "●", "detect": "◎", "lightsound": "☀", "display": "▤", "extras": "◉", "device": "⚡", "net": "📶",
             "assist": "?", "look": "◐", "system": "⚙"}


TK_ROW_TITLES = {}                                             # 07.12.2026: topic -> English title of its row (the same as the web row, filled by 639zzzzzzzzzz)
TK_ROW_WORDS = {}                                              # topic -> more English words for the 🔍 search (cards without TOGGLES, e.g. Blinki)


def ms_tk_title(sec):
    return tr(TK_ROW_TITLES.get(sec) or MENU_TITLES.get(sec, sec))


def ms_tk_state(sec):
    """(text, level) of a topic in the window, or ("", "") when it has no state; a group never has one"""
    f = MS_TK_ST.get(sec)
    try:
        return f() if f else ("", "")
    except Exception:
        return "", ""


def _ms_tk_rows(self, inner, tab, groups):
    """570 _build_sidebar: instead of the cards with the topics inside - the rows; one chosen topic = its page with «‹ Zurück»"""
    def secs(items):
        return [x for x in items if x and (x in TK_PSEUDO or (x in SECTIONS and self.is_shown("sec:" + x) and (tab == "sim" or not simple_hidden(None, x))))]
    allg = [(gid, name, secs(items)) for gid, name, items in groups]
    allg = [g for g in allg if g[2]]
    cur = getattr(self, "_ms_cur", None)
    if cur and any(cur in g[2] for g in allg):
        card = self._panel(inner); card.pack(fill="x", pady=(0, 8))
        top = tk.Frame(card, bg=C["panel"]); top.pack(fill="x")
        b = ttk.Button(top, text=tr("‹ Back"), command=lambda: self._ms_go(None)); b.pack(side="left")
        self._ms_back = b
        tk.Label(top, text=ms_tk_title(cur), bg=C["panel"], fg=C["txt"], font=("DejaVu Sans", 11, "bold"), anchor="w").pack(side="left", padx=10)
        body = tk.Frame(card, bg=C["panel"]); body.pack(fill="x", pady=(8, 0))
        self._build_section(cur, body)
        self._ms_rows, self._ms_groups = [], []
        return True
    self._ms_cur = None
    self._ms_groups = allg
    self._ms_tab = tab
    if tk_apple() and tab != "sim":                           # 5.18.0 style «Apple» (like the web page): the large title of the page
        lab = {k: l for k, _h, l, _s in NAV_ITEMS}.get(tab, "")
        if lab:
            tk.Label(inner, text=tr(lab), bg=C["bg"], fg=C["txt"], font=("DejaVu Sans", 22, "bold"), anchor="w").pack(fill="x", padx=4, pady=(0, 4))
    self._ms_box = tk.Frame(inner, bg=C["bg"]); self._ms_box.pack(fill="x")
    self._ms_fill("")
    self._ms_tick()
    return True


def _ms_fill(self, q):
    """the rows (only those with the search word); a group heading above its card - no state on a group"""
    box = self._ms_box
    for w in list(box.winfo_children() or []):
        w.destroy()
    self._ms_rows = []
    q = (q or "").strip().lower()
    # 5.18.0 style «Apple» (like the web page, 639zzzzzzzzzzzzzv ST_BREAKS): the groups in blocks - inside a block the groups touch with a
    # fine line between them, a new block starts with a gap; the symbols on a calm grey square, rows in normal weight, a grey › on the right
    ap = tk_apple()
    brk = (globals().get("ST_BREAKS") or {}).get(getattr(self, "_ms_tab", "settings"), []) if ap else []
    nblk = 0
    for gid, name, secs in self._ms_groups:
        hit = []
        for sec in secs:
            words = " ".join([tr(name), ms_tk_title(sec), tr(MENU_TITLES.get(sec, sec)), tr(sec)] + [tr(w_) for w_ in TK_ROW_WORDS.get(sec, ())] + [tr(t_[2]) for lst in (TOGGLES, SLIDERS, TEXTS) for t_ in lst if t_[0] == sec]).lower()
            if not q or q in words:
                hit.append(sec)
        if not hit:
            continue
        # 4.97.1 (owner's sketch 15.12.2026, like the web page): the group is a card - symbol, title, a grey line with its first topics,
        # then the rows (the window has no folding here: every group stays open, no ▸ / ▾)
        if tk_kacheln():                                      # Kacheln (owner 25.12.2026, draft F): a heading, then the topics as round fields in
            _ka_ms_gruppe(self, box, gid, name, secs, hit, nblk == 0)   # columns (639zzzzzzzzzzzzzy) - the same topics in the same order
            nblk += 1
            continue
        if ap:
            new = nblk == 0 or name in brk or tr(name) in [tr(x) for x in brk]   # (the window may name a group in other English words)
            if not new:                                       # the fine line between two groups of one block (from the text on)
                hl = tk.Frame(box, bg=C["panel"]); hl.pack(fill="x")
                tk.Frame(hl, bg=C["line"], height=1).pack(fill="x", padx=(58, 0))
            card = tk.Frame(box, bg=C["panel"], highlightthickness=0); card.pack(fill="x", pady=((4 if nblk == 0 else 22) if new else 0, 0))
            nblk += 1
        else:
            card = tk.Frame(box, bg=C["panel"], highlightthickness=1, highlightbackground=C["line"]); card.pack(fill="x", pady=(6, 0))
        hd = tk.Frame(card, bg=C["panel"], padx=12 if ap else 10, pady=9 if ap else 6); hd.pack(fill="x")
        gsym = MS_TK_GIC.get(gid) or TK_GROUP_ICONS.get(gid, "•")
        if ap:                                                # the symbol on a calm grey square (variant «B» of the web page)
            tk.Label(hd, text=gsym, bg=C.get("ap_ic", C["field"]), fg=C["mut"] if tk_icons() == "plain" else C["acc"], font=("DejaVu Sans", 13),
                     width=2, padx=3, pady=2).pack(side="left")
        else:
            tk.Label(hd, text=gsym, bg=C["panel"], fg=C["mut"] if tk_icons() == "plain" else C["acc"], font=("DejaVu Sans", 13),
                     width=2).pack(side="left")
        tx = tk.Frame(hd, bg=C["panel"]); tx.pack(side="left", fill="x", expand=True, padx=(12 if ap else 6, 0))
        tk.Label(tx, text=tr(name), bg=C["panel"], fg=C["txt"], font=("DejaVu Sans", 12) if ap else ("DejaVu Sans", 11, "bold"), anchor="w").pack(fill="x")
        first = [ms_tk_title(x) for x in secs[:3]]
        tk.Label(tx, text=", ".join(first) + (" …" if len(secs) > 3 else ""), bg=C["panel"], fg=C["mut"], font=("DejaVu Sans", 9 if ap else 8),
                 anchor="w").pack(fill="x")
        for n, sec in enumerate(hit):
            tk.Frame(card, bg=C["line"], height=1).pack(fill="x", padx=(58, 0) if ap else 0)
            r = tk.Frame(card, bg=C["panel"], cursor="hand2", padx=12 if ap else 10, pady=7 if ap else 8); r.pack(fill="x", padx=(24, 0) if ap else 0)
            if ap:
                ic = tk.Label(r, text=TK_SUB_ICONS.get(sec, "•"), bg=C.get("ap_ic", C["field"]), fg=C["txt"], font=("DejaVu Sans", 11), width=2, padx=2,
                              pady=1, cursor="hand2")
                ar = tk.Label(r, text="›", bg=C["panel"], fg=C.get("ap_chev", C["mut"]), font=("DejaVu Sans", 16, "bold"), cursor="hand2")
            else:
                ic = tk.Label(r, text=TK_SUB_ICONS.get(sec, "•"), bg=C["panel"], fg=C["txt"], font=("DejaVu Sans", 12), width=2, cursor="hand2")
                ar = tk.Label(r, text="›", bg=C["panel"], fg=C["mut"], font=("DejaVu Sans", 13), cursor="hand2")
            st = tk.Label(r, text="", bg=C["panel"], fg=C["mut"], font=("DejaVu Sans", 10 if ap else 9), cursor="hand2")
            tl = tk.Label(r, text=ms_tk_title(sec), bg=C["panel"], fg=C["txt"], font=("DejaVu Sans", 11) if ap else ("DejaVu Sans", 10, "bold"), anchor="w",
                          cursor="hand2")
            ic.pack(side="left"); ar.pack(side="right"); st.pack(side="right", padx=(6, 6)); tl.pack(side="left", fill="x", expand=True, padx=(12 if ap else 6, 0))
            for w_ in (r, ic, ar, st, tl):
                w_.bind("<Button-1>", lambda e, s=sec: self._ms_go(s))
            self._ms_rows.append((sec, st))
    if q and not self._ms_rows:
        tk.Label(box, text=tr("Nothing found"), bg=C["bg"], fg=C["mut"], font=("DejaVu Sans", 9), anchor="w").pack(fill="x", pady=(8, 0))
    self._ms_paint()


def _ms_paint(self):
    for sec, st in getattr(self, "_ms_rows", []):
        try:
            if not st.winfo_exists():
                continue
            txt, lv = ms_tk_state(sec)
            col = {"on": C["mut"] if tk_apple() else C["grn"], "warn": C["yel"], "bad": C["red"]}.get(lv, C["mut"])   # 5.18.0 Apple: «an» grey (web)
            if st.cget("text") != txt or st.cget("fg") != col:
                st.config(text=txt, fg=col)
        except Exception:
            pass


def _ms_tick(self):
    if getattr(self, "_ms_job", None):
        return
    def run():
        self._ms_job = None
        if getattr(self, "_ms_rows", None):
            self._ms_paint()
            self._ms_job = self.root.after(2000, run)
    self._ms_job = self.root.after(2000, run)


def _ms_go(self, sec):
    """open one topic (or back to the rows): the panel is built again"""
    self._ms_cur = sec
    self._rebuild()


_ms_tk_search_before = None


def _ms_tk_search(self):
    """the search field: in the rows view it filters the rows (a click opens the topic)"""
    if getattr(self, "_ms_box", None) is not None and getattr(self, "_ms_groups", None) and not getattr(self, "_ms_cur", None):
        try:
            q = self.search_var.get()
            try:
                self.search_ph.place_forget() if q.strip() else self.search_ph.place(in_=self.search_ph.master.winfo_children()[1], x=1, rely=0.5, anchor="w")
            except (tk.TclError, IndexError):
                pass
            self._ms_fill(q)
            return
        except Exception:
            pass
    return _ms_tk_search_before(self)


def _ms_tk_tab(self, tid):
    self._ms_cur = getattr(self, "_ms_next", None)             # another tab: the rows of that tab (a favourite may name its topic, 639zzzi)
    self._ms_next = None
    return _ms_tk_tab_before(self, tid)


if "App" in globals():
    _ms_tk_search_before = App._search
    # wraps: App._search
    _ms_tk_tab_before = App._tab
    # wraps: App._tab
    App._ms_tk_rows, App._ms_fill, App._ms_paint, App._ms_tick, App._ms_go = _ms_tk_rows, _ms_fill, _ms_paint, _ms_tick, _ms_go
    App._search, App._tab = _ms_tk_search, _ms_tk_tab
