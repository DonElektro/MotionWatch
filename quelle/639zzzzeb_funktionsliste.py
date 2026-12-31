#@ MoveEye – Teil 639zzzzeb: «Alle Funktionen» seit MoveEye 4.44 (Ergänzung zur gepackten Liste in 620 / 620a) und die Kartenreihe «Neu dazugekommen» der Gästeseite. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: homepage, programm
#@ Einstieg: FL_NEU_TXT (eine Zeile je Funktion, fünf Sprachen), FL_KARTEN (sechs Karten, fünf Sprachen), fl_liste() (gepackte Liste + Ergänzung),
#@    _if_639zzzzeb() (INFO_FILTERS, 620: Liste und Zahlen in v1 und v2, Kartenreihe nur v2)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/gaesteseite_v2_test.py, werkzeuge/produktbilder_test.py, werkzeuge/claude_nachschlagen_test.py, werkzeuge/aktuell_pruefen.py, funktionsliste_selftest
#@ Entscheide: Liste mit allem seit 4.44, Marke «neu» und Zahl neu, nichts Internes, Reihe «Neu dazugekommen» mit Wetter, Karte und
#@    Touren, Panorama, Tresor, Letzte Nacht, Spurlos im heutigen Stil, fünf Sprachen (Besitzer 30.12.2026, Freigabe moveeye-10)
# ----------------------------------------------------------------------------
# Stand Funktionsliste: MoveEye 5.48.0 · Sim 3.154.0
# (Diese Zeile liest werkzeuge/aktuell_pruefen.py: bis zu dieser Nummer ist die Liste nachgeführt. Bei jedem Nachführen anpassen,
#  auch wenn nichts dazukommt.)
#
# Als Ergänzung statt neu gepackter Seiten (wie 639zzzzea, 4.85.1): die gepackten Seiten 620 / 620a bleiben Byte für Byte gleich,
# das Repository wächst nicht um beide ganzen Seiten (ablage_test). Eine Zeile von FL_NEU_TXT, getrennt mit « | »:
#   seit | gruppe | Deutsch: Name | Zeile | English | … | Français | … | Italiano | … | Rumantsch | …
#   seit = Version, mit der die Funktion kam (S = Simulator) -> Marke «neu», ans Ende der Gruppe.
#   seit vor 4.44 = fehlte bisher in der Liste: kommt dazu, aber ohne Marke «neu» (Besitzer 31.12.2026: Apple Home).
#   =Alter Name | … = ein Eintrag der gepackten Liste mit neuem Text (gleicher Platz, ohne Marke).
# Alle übrigen Einträge der gepackten Liste (Stand 4.44) verlieren die Marke «neu». Zahl und Anzahl «neu» rechnet das Programm.
# ----------------------------------------------------------------------------

FL_NEU_TXT = """
5.23 | schutz | «Warum kein Alarm?» | Zeigt, ob jetzt eine Nachricht käme, was sie verhindert und warum eine frühere ausblieb. | «Why no alarm?» | Shows whether a message would come now, what stops it and why an earlier one did not come. | «Pourquoi pas d'alarme ?» | Montre si un message viendrait maintenant, ce qui l'empêche et pourquoi un autre n'est pas venu. | «Perché nessun allarme?» | Mostra se ora arriverebbe un messaggio, che cosa lo impedisce e perché uno precedente non è arrivato. | «Pertge nagin alarm?» | Mussa, sch'in messadi vegniss ussa, tge ch'al impedescha e pertge ch'in auter n'è betg arrivà.
5.38 | schutz | Vor dem Schlafen: Feuer und Wetter | «Heute Nacht bewachen» zeigt, ob das Feuer aus ist, und warnt vor Regen, Frost und Böen. Das Wetter kommt mit Internet. | Before you sleep: fire and weather | «Guard tonight» shows whether the fire is out and warns of rain, frost and gusts. The weather needs internet. | Avant de dormir : feu et météo | «Surveiller cette nuit» montre si le feu est éteint et avertit de la pluie, du gel et des rafales. La météo vient par internet. | Prima di dormire: fuoco e meteo | «Sorvegliare stanotte» mostra se il fuoco è spento e avvisa di pioggia, gelo e raffiche. Il meteo arriva con internet. | Avant che durmir: fieu ed aura | «Survegliar questa notg» mussa, sch'il fieu è stizzà, ed avertescha da plievgia, schelira e buffadas. L'aura vegn cun internet.
4.58 | mel | Nachrichten nach Themen | Alarm, Info, Gerät und Claude kommen getrennt; du wählst, was aufs Handy kommt. | Messages by topic | Alarm, info, device and Claude come separately; you choose what reaches your phone. | Messages par thème | Alarme, info, appareil et Claude arrivent séparément ; tu choisis ce qui vient sur ton téléphone. | Messaggi per tema | Allarme, info, dispositivo e Claude arrivano separati; scegli tu che cosa arriva sul telefono. | Messadis tenor temas | Alarm, infos, apparat e Claude arrivan separadamain; ti tschernas tge che vegn sin il telefonin.
5.39 | mel | Alarm auch bei schwachem Netz | Der Alarm kommt zuerst mit Bild und sonst sofort als Text. | Alarm even on a weak network | The alarm comes with a picture first, otherwise at once as text. | Alarme même avec un réseau faible | L'alarme arrive d'abord avec image, sinon tout de suite en texte. | Allarme anche con rete debole | L'allarme arriva prima con immagine, altrimenti subito come testo. | Alarm era cun rait flaivla | L'alarm arriva l'emprim cun maletg, uschiglio immediat sco text.
5.39 | mel | Bericht nach dem Stromunterbruch | Nach dem Neustart sagt dir MoveEye, von wann bis wann es aus war. | Report after a power cut | After the restart MoveEye tells you from when to when it was off. | Rapport après une coupure de courant | Après le redémarrage, MoveEye te dit de quand à quand il était éteint. | Rapporto dopo l'interruzione di corrente | Dopo il riavvio MoveEye ti dice da quando a quando era spento. | Rapport suenter l'interrupziun dal current | Suenter il restart di MoveEye, da cura fin cura ch'el era stizzà.
4.93 | mel | Wer schaut von unterwegs zu? | Eine Meldung nennt den Benutzer und das Gerät, das von aussen zuschaut. | Who is watching from afar? | A message names the user and the device that is watching from outside. | Qui regarde à distance ? | Un message nomme l'utilisateur et l'appareil qui regarde de l'extérieur. | Chi guarda da lontano? | Un messaggio indica l'utente e il dispositivo che guarda da fuori. | Tgi guarda or da la distanza? | In messadi numna l'utilisader e l'apparat che guarda da dadora.
4.78 | mel | Flipper Zero als Fernbedienung | Das kleine Gerät vibriert bei Alarm und schaltet Schutz und Licht über Bluetooth. | Flipper Zero as remote control | The little device vibrates on an alarm and switches protection and light over Bluetooth. | Flipper Zero comme télécommande | Le petit appareil vibre en cas d'alarme et commande protection et lumière par Bluetooth. | Flipper Zero come telecomando | Il piccolo apparecchio vibra in caso di allarme e comanda protezione e luce via Bluetooth. | Flipper Zero sco telecumond | Il pitschen apparat vibrescha tar in alarm e cumonda protecziun e glisch via Bluetooth.
4.82 | mel | Funk-Klingeln | Über den Flipper Zero läuten deine Funk-Klingeln, ab Werk nur bei Menschen. | Radio doorbells | Your radio bells ring through the Flipper Zero, by default only for people. | Sonnettes radio | Tes sonnettes radio retentissent via le Flipper Zero, par défaut seulement pour des personnes. | Campanelli radio | I tuoi campanelli radio suonano tramite il Flipper Zero, di serie solo per le persone. | Scalins da radio | Tes scalins da radio tunan via il Flipper Zero, da fabrica mo tar persunas.
5.10 | kopf | Panorama und 360°-Foto | Der Kopf dreht sich rundum und setzt die Bilder nahtlos zusammen. | Panorama and 360° photo | The head turns all around and joins the pictures without seams. | Panorama et photo à 360° | La tête tourne tout autour et assemble les images sans raccord. | Panorama e foto a 360° | La testa gira tutt'intorno e unisce le immagini senza giunture. | Panorama e foto da 360° | Il chau sa volva enturn enturn e metta ensemen ils maletgs senza cunfins.
5.14 | kopf | Kamera-Assistent | Tipp im Live-Bild auf eine Person oder einen Gegenstand, und der Kopf folgt sanft. | Camera assistant | Tap a person or an object in the live picture and the head follows gently. | Assistant caméra | Touche une personne ou un objet dans l'image en direct et la tête suit en douceur. | Assistente telecamera | Tocca una persona o un oggetto nell'immagine live e la testa segue dolcemente. | Assistent da camera | Tutga ina persuna u in object en il maletg live, ed il chau suonda levamain.
4.48 | kopf | PS5-Controller am Gerät | Steuert Kopf, Licht, Foto und Video direkt am Gerät, mit eigener Belegung. | PS5 controller on the device | Controls head, light, photo and video right on the device, with your own button layout. | Manette PS5 sur l'appareil | Commande tête, lumière, photo et vidéo directement sur l'appareil, avec tes propres touches. | Controller PS5 sul dispositivo | Comanda testa, luce, foto e video direttamente sul dispositivo, con tasti a scelta. | Controller PS5 vi da l'apparat | Cumonda chau, glisch, foto e video directamain vi da l'apparat, cun atgna occupaziun da las tastas.
4.89 | kopf | Servo-Typ wählen | Wähl für jede Achse den eingebauten Motor, auch einen mit 280°. | Choose the servo type | Pick the built-in motor for each axis, also one with 280°. | Choisir le type de servo | Choisis pour chaque axe le moteur monté, aussi un modèle à 280°. | Scegliere il tipo di servo | Scegli per ogni asse il motore montato, anche uno da 280°. | Tscherner il tip da servo | Tscherna per mintga axa il motor montà, era in cun 280°.
5.8 | kopf | Zusatzkamera pausieren | Halte eine einzelne Kamera an oder gib ihr einen eigenen Namen. | Pause an extra camera | Stop a single camera or give it a name of its own. | Mettre une caméra en pause | Arrête une seule caméra ou donne-lui son propre nom. | Mettere in pausa una telecamera | Ferma una singola telecamera o dalle un nome tuo. | Far pausa cun ina camera | Ferma ina suletta camera u dal'la in agen num.
4.79 | licht | Eigene Tasten | Bis zu vier weitere Tasten, je mit einer Aufgabe für kurz, lang und doppelt. | Your own buttons | Up to four more buttons, each with a job for short, long and double press. | Tes propres touches | Jusqu'à quatre touches de plus, chacune avec une tâche pour appui court, long et double. | Tasti personali | Fino a quattro tasti in più, ognuno con un compito per pressione breve, lunga e doppia. | Atgnas tastas | Fin quatter ulteriuras tastas, mintgina cun ina incumbensa per curt, lung e dubel.
5.39 | strom | «Akku reicht bis …» | Zeigt, ob der Akku bis Sonnenaufgang reicht und wie er länger hält. | «Battery lasts until …» | Shows whether the battery lasts until sunrise and how to make it last longer. | «La batterie tient jusqu'à …» | Montre si la batterie tient jusqu'au lever du soleil et comment la faire durer. | «La batteria dura fino a …» | Mostra se la batteria dura fino all'alba e come farla durare di più. | «L'accu tegna fin …» | Mussa, sche l'accu tanscha fin la levada dal sulegl e co ch'el tegna pli ditg.
4.87 | sens | Regenradar und Satellit | Zeigt Regen und Wolken der letzten Stunden auf der Karte, mit Internet. | Rain radar and satellite | Shows rain and clouds of the last hours on the map, with internet. | Radar de pluie et satellite | Montre la pluie et les nuages des dernières heures sur la carte, avec internet. | Radar pioggia e satellite | Mostra pioggia e nuvole delle ultime ore sulla carta, con internet. | Radar da plievgia e satellit | Mussa plievgia e nivels da las ultimas uras sin la charta, cun internet.
4.87 | sens | Wind und Temperatur auf der Karte | Bewegte Linien zeigen den Wind, Farben die Temperatur, mit Internet. | Wind and temperature on the map | Moving lines show the wind, colours the temperature, with internet. | Vent et température sur la carte | Des lignes animées montrent le vent, des couleurs la température, avec internet. | Vento e temperatura sulla carta | Linee in movimento mostrano il vento, i colori la temperatura, con internet. | Vent e temperatura sin la charta | Lingias en moviment mussan il vent, colurs la temperatura, cun internet.
5.6 | sens | Vorhersage auf der Karte | Schieb die Zeit bis zu drei Tage voraus, für Regen, Wind, Wolken und Temperatur, mit Internet. | Forecast on the map | Move the time up to three days ahead, for rain, wind, clouds and temperature, with internet. | Prévisions sur la carte | Avance le temps jusqu'à trois jours, pour pluie, vent, nuages et température, avec internet. | Previsioni sulla carta | Sposta il tempo fino a tre giorni avanti, per pioggia, vento, nuvole e temperatura, con internet. | Prognosa sin la charta | Stuscha il temp fin trais dis enavant, per plievgia, vent, nivels e temperatura, cun internet.
4.87 | sens | Wetter-Warnungen | Warnt vor Gewitter, nahem Regen, Frost und Hitze, mit Internet. | Weather warnings | Warns of thunderstorms, rain on its way, frost and heat, with internet. | Alertes météo | Avertit des orages, de la pluie proche, du gel et de la chaleur, avec internet. | Avvisi meteo | Avvisa di temporali, pioggia in arrivo, gelo e caldo, con internet. | Avertiments da l'aura | Avertescha da urizis, plievgia datiers, schelira e chalira, cun internet.
4.99 | sens | Wetter Tag für Tag | Tipp auf einen Tag und sieh ihn genauer, mit Internet. | Weather day by day | Tap a day to see it in more detail, with internet. | Météo jour par jour | Touche un jour pour le voir plus en détail, avec internet. | Meteo giorno per giorno | Tocca un giorno per vederlo più in dettaglio, con internet. | L'aura di per di | Tutga in di e guarda el pli exact, cun internet.
5.39 | auf | Letzte Nacht | Sagt in einem Satz, was in der Nacht war, mit Bild und Zeitband. | Last night | Says in one sentence what happened at night, with a picture and a time band. | La nuit dernière | Dit en une phrase ce qui s'est passé la nuit, avec image et bande horaire. | La notte scorsa | Dice in una frase che cosa è successo di notte, con immagine e fascia oraria. | La notg passada | Di en ina frasa tge ch'è capità la notg, cun maletg e bindel dal temp.
5.10 | auf | Zeitraffer aus Panoramas | Macht aus deinen Panoramas und 360°-Fotos einen schnellen Film. | Time-lapse from panoramas | Turns your panoramas and 360° photos into a fast film. | Accéléré de panoramas | Fait un film rapide de tes panoramas et photos à 360°. | Timelapse dai panorami | Trasforma i tuoi panorami e le foto a 360° in un film veloce. | Temp accelerà or da panoramas | Fa in film svelt or da tes panoramas e fotos da 360°.
5.35 | live | Stil «Kacheln» | Die Menüs als grosse runde Felder mit Linien-Symbolen, hell oder dunkel. | Style «Tiles» | The menus as big round fields with line symbols, light or dark. | Style «Tuiles» | Les menus en grands champs arrondis avec symboles au trait, clairs ou sombres. | Stile «Riquadri» | I menu come grandi campi arrotondati con simboli al tratto, chiari o scuri. | Stil «Quadrels» | Ils menus sco gronds champs radunds cun simbols da lingias, clers u stgirs.
5.16 | live | Stil «Liste» | Die Menüs als klare Liste, wie man sie vom Handy kennt. | Style «List» | The menus as a clear list, as you know it from your phone. | Style «Liste» | Les menus en liste claire, comme sur ton téléphone. | Stile «Elenco» | I menu come elenco chiaro, come li conosci dal telefono. | Stil «Glista» | Ils menus sco glista clera, sco ch'ins als enconuscha dal telefonin.
5.28 | live | Tasten neben dem Live-Bild | Im Vollbild stehen Uhr, Akku, Radio und eigene Tasten in den Streifen neben dem Bild. | Buttons beside the live picture | In full screen the clock, battery, radio and your own buttons sit in the strips beside the picture. | Touches à côté de l'image en direct | En plein écran, l'heure, la batterie, la radio et tes touches sont dans les bandes à côté de l'image. | Tasti accanto all'immagine live | A schermo intero ora, batteria, radio e i tuoi tasti stanno nelle strisce accanto all'immagine. | Tastas sper il maletg live | En l'entir visur stattan ura, accu, radio ed atgnas tastas en las strivlas sper il maletg.
5.40 | live | Puls der Verbindung | Eine kleine Linie schlägt grün, solange frische Daten kommen, und wird sonst orange oder rot. | Pulse of the connection | A small line beats green while fresh data arrives, otherwise it turns orange or red. | Pouls de la connexion | Une petite ligne bat en vert tant que des données fraîches arrivent, sinon elle passe à l'orange ou au rouge. | Battito della connessione | Una piccola linea batte in verde finché arrivano dati nuovi, altrimenti diventa arancione o rossa. | Puls da la connexiun | Ina pitschna lingia batta verd uschè ditg che novas datas arrivan, uschiglio daventa ella oransch u cotschna.
5.27 | live | Neuerungen mit Link | Tipp nach einem Update auf eine Neuerung, und die richtige Stelle öffnet sich. | News with a link | After an update tap something new and the right place opens. | Nouveautés avec lien | Après une mise à jour, touche une nouveauté et le bon endroit s'ouvre. | Novità con link | Dopo un aggiornamento tocca una novità e si apre il punto giusto. | Novaziuns cun link | Tutga suenter in'actualisaziun ina novaziun, ed il dretg lieu s'avra.
5.45 | live | Fach «Ausgeschaltet» | Was aus ist, liegt zuunterst in jeder Gruppe; Farben zeigen, was läuft. | Drawer «Switched off» | What is off sits at the bottom of each group; colours show what is running. | Tiroir «Désactivés» | Ce qui est désactivé se trouve en bas de chaque groupe ; des couleurs montrent ce qui tourne. | Cassetto «Spenti» | Ciò che è spento sta in fondo a ogni gruppo; i colori mostrano che cosa è in funzione. | Truclet «Deactivads» | Tge ch'è deactivà è giudim en mintga gruppa; colurs mussan tge che funcziunescha.
4.96 | live | Lange Seiten zum Aufklappen | Lange Seiten zeigen zuerst nur die Titel, ein Tipp öffnet den Rest. | Long pages to unfold | Long pages show only the titles first, a tap opens the rest. | Longues pages à déplier | Les longues pages montrent d'abord les titres, un toucher ouvre le reste. | Pagine lunghe da aprire | Le pagine lunghe mostrano prima solo i titoli, un tocco apre il resto. | Paginas lungas per avrir | Paginas lungas mussan l'emprim mo ils titels, in tutg avra il rest.
3.96 | netz | Apple Home (Beta) | Zeigt Kamera, Bewegungsmelder und Schalter in Apples App «Home», über den Zusatz Homebridge auf dem Gerät. | Apple Home (beta) | Shows camera, motion sensor and switches in Apple's Home app, through the add-on Homebridge on the device. | Apple Home (bêta) | Montre caméra, détecteur de mouvement et interrupteurs dans l'app Maison d'Apple, par le module Homebridge sur l'appareil. | Apple Home (beta) | Mostra telecamera, sensore di movimento e interruttori nell'app Casa di Apple, tramite il modulo Homebridge sul dispositivo. | Apple Home (beta) | Mussa camera, sensur da moviment ed interrupturs en l'app «Home» dad Apple, cun il supplement Homebridge sin l'apparat.
5.39 | netz | Alles zur Verbindung auf einer Seite | WLAN, Handy-Hotspot und eigenes WLAN; vor jedem Wechsel steht, wie du wieder hineinkommst. | All about the connection on one page | Wi-Fi, phone hotspot and own Wi-Fi; before each change it says how to get back in. | Toute la connexion sur une page | Wi-Fi, partage du téléphone et propre Wi-Fi ; avant chaque changement, on te dit comment revenir. | Tutta la connessione su una pagina | Wi-Fi, hotspot del telefono e Wi-Fi propria; prima di ogni cambio c'è scritto come rientrare. | Tut davart la connexiun sin ina pagina | WLAN, hotspot dal telefonin ed agen WLAN; avant mintga midada stat scrit, co che ti vegns puspè en.
5.3 | netz | Bildschirm des Geräts im Browser | Sieh und bediene den Bildschirm des Raspberry Pi vom Handy oder PC aus. | Screen of the device in the browser | See and use the screen of the Raspberry Pi from your phone or PC. | Écran de l'appareil dans le navigateur | Vois et commande l'écran du Raspberry Pi depuis ton téléphone ou PC. | Schermo del dispositivo nel browser | Guarda e usa lo schermo del Raspberry Pi dal telefono o dal PC. | Visur da l'apparat en il navigatur | Guarda e manischescha il visur dal Raspberry Pi dal telefonin u dal PC anor.
5.9 | netz | Terminal im Browser | Für Geübte: Befehle auf dem Gerät vom Handy aus, nur mit Administrator-Passwort. | Terminal in the browser | For experts: commands on the device from your phone, only with the administrator password. | Terminal dans le navigateur | Pour les initiés : des commandes sur l'appareil depuis le téléphone, seulement avec le mot de passe administrateur. | Terminale nel browser | Per esperti: comandi sul dispositivo dal telefono, solo con la password di amministratore. | Terminal en il navigatur | Per experts: cumonds sin l'apparat dal telefonin anor, mo cun il pled-clav d'administratur.
5.31 | sich | Tresor | Dokumente, Fotos, Notizen und Zugangsdaten liegen verschlüsselt auf dem Gerät. | Vault | Documents, photos, notes and logins are kept encrypted on the device. | Coffre-fort | Documents, photos, notes et accès sont chiffrés sur l'appareil. | Cassaforte | Documenti, foto, note e accessi restano cifrati sul dispositivo. | Tresor | Documents, fotos, notizias e datas d'access èn criptads sin l'apparat.
5.31 | sich | Notfall-Papier für den Tresor | Ein ausgedruckter Code öffnet den Tresor, wenn das Passwort weg ist. | Emergency paper for the vault | A printed code opens the vault when the password is lost. | Papier d'urgence pour le coffre-fort | Un code imprimé ouvre le coffre-fort si le mot de passe est perdu. | Foglio d'emergenza per la cassaforte | Un codice stampato apre la cassaforte se la password è persa. | Palpiri d'urgenza per il tresor | In code stampà avra il tresor, sch'il pled-clav è pers.
4.97 | sich | Wer hat was geändert? | Das Protokoll zeigt, wer wann welche Einstellung geändert und sich angemeldet hat. | Who changed what? | The log shows who changed which setting when, and who logged in. | Qui a changé quoi ? | Le journal montre qui a changé quel réglage et quand, et qui s'est connecté. | Chi ha cambiato che cosa? | Il registro mostra chi ha cambiato quale impostazione e quando, e chi è entrato. | Tgi ha midà tge? | Il protocol mussa tgi che ha midà cura tge parameter e tgi ch'è s'annunzià.
4.93 | sich | Vertraute Geräte ordnen | Gib deinen Geräten Namen, fasse Doppelte zusammen und sieh, welche alt sind. | Tidy up trusted devices | Name your devices, merge duplicates and see which ones are old. | Ranger les appareils de confiance | Donne un nom à tes appareils, réunis les doublons et vois lesquels sont anciens. | Ordinare i dispositivi fidati | Dai un nome ai tuoi dispositivi, unisci i doppi e vedi quali sono vecchi. | Ordinar ils apparats fidads | Dà nums a tes apparats, unescha ils dubels e guarda tgenins ch'èn vegls.
5.23 | sich | Protokoll in deiner Sprache | Das Logbuch erscheint in der Sprache, die du für MoveEye gewählt hast. | Log in your language | The logbook appears in the language you chose for MoveEye. | Journal dans ta langue | Le journal s'affiche dans la langue choisie pour MoveEye. | Registro nella tua lingua | Il registro appare nella lingua che hai scelto per MoveEye. | Protocol en tia lingua | Il cudesch da bord cumpara en la lingua che ti has tschernì per MoveEye.
5.19 | unt | Karte von swisstopo | Die Landeskarte der Schweiz als Offline-Paket, neben den anderen Karten. | Map by swisstopo | The national map of Switzerland as an offline package, next to the other maps. | Carte de swisstopo | La carte nationale de la Suisse en paquet hors ligne, à côté des autres cartes. | Carta di swisstopo | La carta nazionale della Svizzera come pacchetto offline, accanto alle altre carte. | Charta da swisstopo | La charta naziunala da la Svizra sco pachet offline, sper las autras chartas.
5.26 | unt | Karte «Höhe» | Farben zeigen, wie hoch das Gelände liegt; antippen zeigt die genaue Höhe. | Map «Altitude» | Colours show how high the land lies; a tap shows the exact height. | Carte «Altitude» | Des couleurs montrent l'altitude du terrain ; un toucher donne l'altitude exacte. | Carta «Quota» | I colori mostrano l'altezza del terreno; un tocco mostra la quota esatta. | Charta «Autezza» | Colurs mussan l'autezza dal terren; in tutg mussa l'autezza exacta.
5.29 | unt | Umsehen in 3D | Dreh und neig das Handy: Die 3D-Karte zeigt Gipfel, Kompass, Sonne und Mond. | Look around in 3D | Turn and tilt your phone: the 3D map shows peaks, compass, sun and moon. | Regarder autour en 3D | Tourne et incline ton téléphone : la carte 3D montre sommets, boussole, soleil et lune. | Guardarsi intorno in 3D | Gira e inclina il telefono: la carta 3D mostra cime, bussola, sole e luna. | Guardar enturn en 3D | Volva ed inclinescha il telefonin: la charta 3D mussa pizs, busla, sulegl e glina.
5.27 | unt | Tour abspielen | Deine Tour als Flug über die 3D-Karte, mit Tempo in Farben und Höhenprofil. | Play a tour | Your tour as a flight over the 3D map, with speed in colours and a height profile. | Lire une randonnée | Ta randonnée en survol de la carte 3D, avec la vitesse en couleurs et le profil d'altitude. | Riprodurre un'escursione | La tua escursione come volo sulla carta 3D, con velocità a colori e profilo altimetrico. | Far ir ina tura | Tia tura sco sgol sur la charta 3D, cun il tempo en colurs ed il profil d'autezza.
5.20 | unt | Folge mir (im Simulator) | Im Simulator fährt der kleine Rover deiner Spur nach und trägt dein Gepäck. | Follow me (in the simulator) | In the simulator the little rover follows your track and carries your luggage. | Suis-moi (dans le simulateur) | Dans le simulateur, le petit rover suit ta trace et porte tes bagages. | Seguimi (nel simulatore) | Nel simulatore il piccolo rover segue la tua traccia e porta i tuoi bagagli. | Suonda mai (en il simulatur) | En il simulatur suonda il pitschen rover tes fastiz e porta tia bagascha.
5.2 | unt | Almanach in fünf Sprachen | Der ganze Almanach zum Lesen und Vorlesen, in jeder Sprache von MoveEye. | Almanac in five languages | The whole almanac to read or have read aloud, in every language of MoveEye. | Almanach en cinq langues | Tout l'almanach à lire ou à écouter, dans chaque langue de MoveEye. | Almanacco in cinque lingue | Tutto l'almanacco da leggere o ascoltare, in ogni lingua di MoveEye. | Almanac en tschintg linguas | L'entir almanac per leger u tadlar, en mintga lingua da MoveEye.
5.2 | unt | Almanach: Hilfe bei Gefahr | Verletzungen, Erfrierungen, Höhenkrankheit, Hochwasser, Steinschlag und Wiederbelebung. | Almanac: help in danger | Injuries, frostbite, altitude sickness, floods, rockfall and resuscitation. | Almanach : aide en cas de danger | Blessures, gelures, mal des montagnes, crues, chutes de pierres et réanimation. | Almanacco: aiuto nei pericoli | Ferite, congelamenti, mal di montagna, piene, caduta sassi e rianimazione. | Almanac: agid en privel | Blessuras, schelentadas, malsogna da l'autezza, auas grondas, crudada da crappa e reanimaziun.
5.2 | unt | Almanach: Winter, Sagen, Sterne | Neue Kapitel über Winter, Sagen, Mond und Planeten, dazu Kompass und Tarp. | Almanac: winter, legends, stars | New chapters on winter, legends, moon and planets, plus compass and tarp. | Almanach : hiver, légendes, étoiles | Nouveaux chapitres sur l'hiver, les légendes, la lune et les planètes, plus boussole et bâche. | Almanacco: inverno, leggende, stelle | Nuovi capitoli su inverno, leggende, luna e pianeti, più bussola e telo. | Almanac: enviern, dittas, stailas | Novs chapitels davart enviern, dittas, glina e planets, latiers busla e tarp.
5.24 | ruck | Blatt-Scanner | Leg ein Blatt vor die Kamera: Das Foto wird ausgeschnitten und gerade gerechnet. | Sheet scanner | Put a sheet in front of the camera: the photo is cut out and straightened. | Scanner de feuilles | Pose une feuille devant la caméra : la photo est découpée et redressée. | Scanner di fogli | Metti un foglio davanti alla telecamera: la foto viene ritagliata e raddrizzata. | Scanner da fegls | Metta in fegl davant la camera: la foto vegn tagliada or e drizzada.
5.24 | ruck | Blatt schwärzen und lösen lassen | Deck Stellen ab und lass Claude die Aufgabe lösen, mit Internet und erst nach deinem OK. | Black out and solve a sheet | Cover parts and let Claude solve the task, with internet and only after your OK. | Masquer et faire résoudre une feuille | Cache des passages et laisse Claude résoudre l'exercice, avec internet et seulement après ton OK. | Oscurare e far risolvere un foglio | Copri delle parti e lascia risolvere il compito a Claude, con internet e solo dopo il tuo OK. | Annairir e laschar schliar in fegl | Cuvra parts e lascha schliar Claude l'incumbensa, cun internet e pir suenter tes OK.
4.49 | hilfe | Claude zeigt Bilder und Videos | Im Gespräch erscheinen Bilder und Videos aus Rucksack, Aufnahmen und Kamera. Mit Internet. | Claude shows pictures and videos | Pictures and videos from backpack, recordings and camera appear in the chat. With internet. | Claude montre images et vidéos | Des images et vidéos du sac à dos, des enregistrements et de la caméra s'affichent dans la discussion. Avec internet. | Claude mostra immagini e video | Nella chat appaiono immagini e video da zaino, registrazioni e telecamera. Con internet. | Claude mussa maletgs e videos | En il discurs cumparan maletgs e videos or dal satgados, da registraziuns e da la camera. Cun internet.
4.49 | hilfe | Claude fragt zum Antippen | Statt zu tippen wählst du deine Antwort auf einer kleinen Karte. Mit Internet. | Claude asks, you tap | Instead of typing you pick your answer on a small card. With internet. | Claude demande, tu touches | Au lieu d'écrire, tu choisis ta réponse sur une petite carte. Avec internet. | Claude chiede, tu tocchi | Invece di scrivere scegli la risposta su una piccola scheda. Con internet. | Claude dumonda, ti tutgas | Empè da scriver tschernas ti la resposta sin ina pitschna carta. Cun internet.
4.59 | hilfe | Claude liest im Rucksack | Claude liest deine Dateien im Rucksack und schreibt erst, wenn du Ja sagst. Mit Internet. | Claude reads your backpack | Claude reads your files in the backpack and only writes when you say yes. With internet. | Claude lit dans le sac à dos | Claude lit tes fichiers dans le sac à dos et n'écrit que si tu dis oui. Avec internet. | Claude legge nello zaino | Claude legge i tuoi file nello zaino e scrive solo se dici di sì. Con internet. | Claude legia en il satgados | Claude legia tias datotecas en il satgados e scriva pir, cur che ti dis gea. Cun internet.
5.18 | hilfe | Claude kennt MoveEye | Bei Fragen zu MoveEye schlägt Claude in der Anleitung und in den Menüs nach. Mit Internet. | Claude knows MoveEye | For questions about MoveEye, Claude looks them up in the manual and the menus. With internet. | Claude connaît MoveEye | Pour les questions sur MoveEye, Claude cherche dans le mode d'emploi et les menus. Avec internet. | Claude conosce MoveEye | Per domande su MoveEye, Claude cerca nelle istruzioni e nei menu. Con internet. | Claude enconuscha MoveEye | Tar dumondas davart MoveEye tschertga Claude en l'instrucziun ed en ils menus. Cun internet.
4.66 | hilfe | Gesicht und Untertitel nach Wunsch | Blende das Gesicht oder den Text im Gespräch aus, auf jedem Gerät für sich. | Face and subtitles as you like | Hide the face or the text in the conversation, separately on each device. | Visage et sous-titres au choix | Masque le visage ou le texte dans la conversation, séparément sur chaque appareil. | Viso e sottotitoli a piacere | Nascondi il viso o il testo nella conversazione, separatamente su ogni dispositivo. | Fatscha e suttitels sco giavischà | Zuppenta la fatscha u il text en il discurs, sin mintga apparat separadamain.
4.48 | hilfe | Tipps ausblenden | Kennst du einen Tipp schon, schliesst du ihn mit einem ✕. | Hide tips | If you already know a tip, close it with an ✕. | Masquer les astuces | Si tu connais déjà une astuce, ferme-la avec un ✕. | Nascondere i consigli | Se conosci già un consiglio, chiudilo con una ✕. | Zuppentar tips | Sche ti enconuschas gia in tip, al serras ti cun in ✕.
5.4 | ger | Pakete zum Nachladen | Karten, Stimmen, KI und Spiele auf einer Seite, mit Grösse und Stand. | Packages to add | Maps, voices, AI and games on one page, with size and status. | Paquets à ajouter | Cartes, voix, IA et jeux sur une page, avec taille et état. | Pacchetti da aggiungere | Carte, voci, IA e giochi su una pagina, con dimensione e stato. | Pachets per chargiar suenter | Chartas, vuschs, IA e gieus sin ina pagina, cun grondezza e stadi.
4.84 | ger | Betriebssystem aktualisieren | Prüft und installiert die Updates des Raspberry Pi, nur wenn du es willst. | Update the operating system | Checks and installs the updates of the Raspberry Pi, only when you want it. | Mettre à jour le système | Vérifie et installe les mises à jour du Raspberry Pi, seulement si tu le veux. | Aggiornare il sistema operativo | Controlla e installa gli aggiornamenti del Raspberry Pi, solo se lo vuoi. | Actualisar il sistem operativ | Controllescha ed installescha las actualisaziuns dal Raspberry Pi, mo sche ti vuls.
4.51 | ger | Gehäuse mit Platz für alles | Das neue Gehäuse hat Platz für Akku, Lautsprecher, Tasten und einen Lüfter. | Case with room for everything | The new case has room for battery, speaker, buttons and a fan. | Boîtier avec de la place pour tout | Le nouveau boîtier a de la place pour batterie, haut-parleur, touches et ventilateur. | Custodia con posto per tutto | La nuova custodia ha posto per batteria, altoparlante, tasti e una ventola. | Chascha cun plazza per tut | La nova chascha ha plazza per accu, autpledader, tastas ed in ventilatur.
4.53 | ger | Einkaufsliste je Paket | Alle Teile für Basis, Komplett oder Autark auf einer Liste, mit Gesamtpreis. | Shopping list per package | All parts for Basic, Complete or Off-grid on one list, with the total price. | Liste d'achats par formule | Toutes les pièces pour Base, Complet ou Autonome sur une liste, avec le prix total. | Lista della spesa per pacchetto | Tutti i pezzi per Base, Completo o Autonomo in una lista, con il prezzo totale. | Glista da cumpras per pachet | Tut las parts per Basa, Cumplet u Autonom sin ina glista, cun il pretsch total.
4.86 | ger | Druckplatte selbst füllen | Hak die Teile an, und MoveEye legt sie passend auf die Platte des 3D-Druckers. | Fill the print plate yourself | Tick the parts and MoveEye arranges them on the plate of the 3D printer. | Remplir soi-même le plateau | Coche les pièces et MoveEye les dispose sur le plateau de l'imprimante 3D. | Riempire da sé il piatto di stampa | Spunta i pezzi e MoveEye li dispone sul piatto della stampante 3D. | Emplenir sez la platta da stampa | Marca las parts e MoveEye las metta adattadamain sin la platta da la stampadra 3D.
4.85 | ger | Pin-Belegung und Stromlaufplan | Beide Pläne gross ansehen und hineinzoomen, direkt beim Verkabeln. | Pin layout and circuit diagram | View both plans big and zoom in, right where you do the wiring. | Brochage et schéma électrique | Vois les deux plans en grand et zoome, directement pendant le câblage. | Piedinatura e schema elettrico | Guarda i due schemi in grande e ingrandisci, direttamente durante il cablaggio. | Plan da pins e schema electric | Guarda omadus plans en grond e zoomescha, directamain durant il cablar.
4.88 | ger | Kopf in 3D bewegen | Dreh den Kopf im 3D-Modell und sieh in Rot, wo etwas anstossen würde. | Move the head in 3D | Turn the head in the 3D model and see in red where something would collide. | Bouger la tête en 3D | Tourne la tête dans le modèle 3D et vois en rouge où cela toucherait. | Muovere la testa in 3D | Gira la testa nel modello 3D e vedi in rosso dove urterebbe. | Mover il chau en 3D | Volva il chau en il model 3D e guarda en cotschen, nua ch'insatge pitgass en.
4.69 | ger | Nur gewählte Teile zeigen | Wähl mehrere Teile im 3D-Modell und blende den Rest aus. | Show only chosen parts | Pick several parts in the 3D model and hide the rest. | Montrer seulement les pièces choisies | Choisis plusieurs pièces dans le modèle 3D et masque le reste. | Mostrare solo i pezzi scelti | Scegli più pezzi nel modello 3D e nascondi il resto. | Mussar mo las parts tschernidas | Tscherna pliras parts en il model 3D e zuppenta il rest.
4.65 | ger | Transport-Haube zum Drucken | Schützt den Kopf unterwegs; die Teile sind noch nicht erprobt. | Transport cover to print | Protects the head on the way; the parts are not tried out yet. | Capot de transport à imprimer | Protège la tête en route ; les pièces ne sont pas encore éprouvées. | Coperchio da trasporto da stampare | Protegge la testa in viaggio; i pezzi non sono ancora collaudati. | Capitsch da transport per stampar | Protegia il chau sin viadi; las parts n'èn betg anc empruvadas.
5.22 | ger | Zwei Simulatoren gleichzeitig | Beide bleiben verbunden, und oben steht, welchen MoveEye gerade benutzt. | Two simulators at once | Both stay connected, and the top line says which one MoveEye is using. | Deux simulateurs à la fois | Les deux restent connectés, et en haut on lit lequel MoveEye utilise. | Due simulatori insieme | Entrambi restano collegati, e in alto c'è scritto quale usa MoveEye. | Dus simulaturs a medem temp | Omadus restan colliads, e sisum stat scrit tgenin che MoveEye dovra.
S3.154 | sim | Roboter Robi | Ein 1,8 m grosser Zweibeiner, der selbst das Gleichgewicht hält und nach einem Sturz aufsteht. | Robot Robi | A two-legged robot, 1.8 m tall, that keeps its own balance and gets up after a fall. | Robot Robi | Un bipède de 1,8 m qui garde seul l'équilibre et se relève après une chute. | Robot Robi | Un bipede alto 1,8 m che sta in equilibrio da solo e si rialza dopo una caduta. | Robot Robi | In bipedi da 1,8 m che tegna sez l'equiliber e stat si suenter ina crudada.
S3.154 | sim | Roboter bis viermal so gross | Bau jeden Roboter doppelt oder viermal so gross und schalte den Power-Mode ein. | Robots up to four times as big | Build every robot twice or four times as big and switch on the power mode. | Robots jusqu'à quatre fois plus grands | Construis chaque robot deux ou quatre fois plus grand et active le mode Power. | Robot fino a quattro volte più grandi | Costruisci ogni robot due o quattro volte più grande e attiva la modalità Power. | Robots fin quatter giadas uschè gronds | Construescha mintga robot dubel u quatter giadas uschè grond ed activescha il modus Power.
S3.132 | sim | Vierbeiner Pro | Läuft, trabt, krabbelt, klettert über Treppen und trägt eine Kamera am Arm. | Quadruped Pro | Walks, trots, crawls, climbs stairs and carries a camera on its arm. | Quadrupède Pro | Marche, trotte, rampe, grimpe des escaliers et porte une caméra au bras. | Quadrupede Pro | Cammina, trotta, striscia, sale le scale e porta una telecamera sul braccio. | Quadruped Pro | Va, trotta, ruschna, raiva sur stgalas e porta ina camera vid il bratsch.
S3.119 | sim | Quad und Mover | Zwei Fahrzeuge mit echter Fahrdynamik für Gelände, Rampen und Hindernisse. | Quad and Mover | Two vehicles with real driving physics for rough ground, ramps and obstacles. | Quad et Mover | Deux véhicules à la conduite réaliste pour terrain, rampes et obstacles. | Quad e Mover | Due veicoli con una guida realistica per terreno, rampe e ostacoli. | Quad e Mover | Dus vehichels cun vaira dinamica da charrar per terren, rampas ed obstachels.
S3.122 | sim | Wanderwagen | Ein motorisierter Gepäckwagen, den eine Figur beim Wandern hinter sich herzieht. | Hiking cart | A motorised luggage cart that a figure pulls along while hiking. | Chariot de randonnée | Un chariot à bagages motorisé qu'un personnage tire en randonnée. | Carrello da escursione | Un carrello motorizzato per i bagagli che una figura tira durante l'escursione. | Char da viandar | In char da bagascha motorisà ch'ina figura tira suenter sai viandond.
S3.140 | sim | SpaceMouse | Beweg Ansicht, Kopf, Fahrzeug oder Figur mit der 3D-Maus, am PC und nicht im Browser. | SpaceMouse | Move the view, head, vehicle or figure with the 3D mouse, on the PC and not in the browser. | SpaceMouse | Bouge vue, tête, véhicule ou personnage avec la souris 3D, sur PC et pas dans le navigateur. | SpaceMouse | Muovi vista, testa, veicolo o figura con il mouse 3D, sul PC e non nel browser. | SpaceMouse | Mova vista, chau, vehichel u figura cun la mieur 3D, sin il PC e betg en il navigatur.
S3.109 | sim | Controller an die PS5 weitergeben | Spiel auf deiner PS5 mit dem Controller am MoveEye, über den Simulator am PC. | Pass the controller on to the PS5 | Play on your PS5 with the controller on MoveEye, through the simulator on the PC. | Transmettre la manette à la PS5 | Joue sur ta PS5 avec la manette de MoveEye, via le simulateur sur PC. | Passare il controller alla PS5 | Gioca sulla tua PS5 con il controller di MoveEye, tramite il simulatore sul PC. | Dar vinavant il controller a la PS5 | Gioga sin tia PS5 cun il controller da MoveEye, via il simulatur sin il PC.
S3.146 | sim | Schieber für die Jahreszeit | Geh mit einem Schieber stufenlos durchs ganze Jahr, im Winter mit Schnee. | Slider for the season | Move smoothly through the whole year with a slider, with snow in winter. | Curseur des saisons | Parcours toute l'année en continu avec un curseur, avec de la neige en hiver. | Cursore delle stagioni | Percorri tutto l'anno senza scatti con un cursore, d'inverno con la neve. | Regulatur da las stagiuns | Va cun in regulatur tras tut l'onn, l'enviern cun naiv.
S3.149 | sim | Ruhig, Normal oder Belebt | Du bestimmst, wie viel in der Szene los ist. | Calm, normal or lively | You decide how much is going on in the scene. | Calme, normal ou animé | Tu décides de l'animation dans la scène. | Tranquillo, normale o animato | Decidi tu quanto movimento c'è nella scena. | Quiet, normal u animà | Ti decidas, quant ch'i va e vegn en la scena.
S3.150 | sim | Gamen oder MoveEye testen | Beim Start wählst du, ob du spielen oder MoveEye ausprobieren willst. | Play or test MoveEye | At the start you choose whether to play or to try out MoveEye. | Jouer ou tester MoveEye | Au démarrage, tu choisis si tu veux jouer ou essayer MoveEye. | Gioca o prova MoveEye | All'avvio scegli se giocare o provare MoveEye. | Giugar u testar MoveEye | A l'entschatta tschernas ti, sche ti vuls giugar u empruvar MoveEye.
S3.151 | sim | Menüs als Seiten | Jedes Menü öffnet als eigene Seite mit «Zurück», wie am Handy. | Menus as pages | Each menu opens as a page of its own with «Back», like on a phone. | Menus en pages | Chaque menu s'ouvre comme une page avec «Retour», comme sur un téléphone. | Menu come pagine | Ogni menu si apre come una pagina con «Indietro», come sul telefono. | Menus sco paginas | Mintga menu s'avra sco atgna pagina cun «Enavos», sco sin il telefonin.
S3.152 | sim | Schalter «Tablet» | Grössere Schrift, breitere Balken und Listen zum Wischen. | Switch «Tablet» | Bigger text, wider bars and lists to swipe. | Interrupteur «Tablette» | Texte plus grand, barres plus larges et listes à faire défiler du doigt. | Interruttore «Tablet» | Testo più grande, barre più larghe ed elenchi da scorrere col dito. | Interruptur «Tablet» | Scrittira pli gronda, travs pli ladas e glistas per stritgar cun il det.
S3.136 | sim | Tagestouren im Bergtal | Wähl eine von vier Touren; ein Pfeil im Kompass führt dich zu Funden und Aussichten. | Day tours in the mountain valley | Choose one of four tours; an arrow in the compass leads you to finds and views. | Randonnées dans la vallée | Choisis l'une des quatre randonnées ; une flèche dans la boussole te mène aux trouvailles et aux vues. | Escursioni nella valle | Scegli una di quattro escursioni; una freccia nella bussola ti porta a ritrovamenti e panorami. | Turas dal di en la val | Tscherna ina da quatter turas; ina frizza en la busla ta maina a scuvertas e vistas.
S3.128 | sim | Eigene Spielfigur | Gestalte Gesicht, Haare, Hut und Kleider deiner Figur selbst. | Your own character | Design the face, hair, hat and clothes of your character yourself. | Ton propre personnage | Crée toi-même le visage, les cheveux, le chapeau et les habits de ton personnage. | Il tuo personaggio | Crea tu stesso viso, capelli, cappello e vestiti del tuo personaggio. | Atgna figura | Furmescha sez fatscha, chavels, chapè e vestgids da tia figura.
S3.135 | sim | Klettern | Spring an eine Kante, und deine Figur hält sich fest und zieht sich hoch. | Climbing | Jump to an edge and your character grabs it and pulls itself up. | Grimper | Saute vers un rebord : ton personnage s'accroche et se hisse. | Arrampicarsi | Salta verso un bordo: il tuo personaggio si aggrappa e si tira su. | Rampignar | Siglia tar in ur, e tia figura sa tegna e sa tira si.
S3.141 | sim | Pflanzen im Spiel beruhigen | Wähl, ob sich die Pflanzen normal, ruhig oder gar nicht zeigen. | Calm the plants in the game | Choose normal or calm plants, or switch them off. | Calmer les plantes dans le jeu | Choisis des plantes normales ou calmes, ou désactive-les. | Calmare le piante nel gioco | Scegli piante normali o tranquille, oppure spegnile. | Quietar las plantas en il gieu | Tscherna plantas normalas u quietas, u deactivescha ellas.
S3.127 | gesch | Kapitel 7: Das Tal der drei Steine | «Die Karte des Grossvaters» führt dich mit Lia und Maggie durch ein enges, grünes Tal. | Chapter 7: The valley of the three stones | «Grandfather's map» leads you with Lia and Maggie through a narrow, green valley. | Chapitre 7 : La vallée des trois pierres | «La carte du grand-père» te mène avec Lia et Maggie dans une vallée étroite et verte. | Capitolo 7: La valle delle tre pietre | «La mappa del nonno» ti porta con Lia e Maggie in una valle stretta e verde. | Chapitel 7: La val dals trais craps | «La charta dal tat» ta maina cun Lia e Maggie tras ina val stretga e verda.
S3.153 | gesch | Kapitel 8: Das Tal der Hirten | Durch ein Moostal und über eine Felsbrücke bis zu einer uralten Höhle. | Chapter 8: The valley of the shepherds | Through a mossy valley and over a rock bridge to an ancient cave. | Chapitre 8 : La vallée des bergers | Par un vallon moussu et un pont de roche jusqu'à une grotte très ancienne. | Capitolo 8: La valle dei pastori | Per una valle di muschio e un ponte di roccia fino a una grotta antichissima. | Chapitel 8: La val dals pasturs | Tras ina val da mistgel e sur ina punt da grip fin ad ina tauna fitg veglia.
S3.132 | gesch | Alle Figuren sprechen | In «Die Karte des Grossvaters» hat jede Figur eine eigene Stimme, vorerst auf Deutsch. | All characters speak | In «Grandfather's map» every character has a voice of its own, in German for now. | Tous les personnages parlent | Dans «La carte du grand-père», chaque personnage a sa voix, pour l'instant en allemand. | Tutti i personaggi parlano | Ne «La mappa del nonno» ogni personaggio ha la sua voce, per ora in tedesco. | Tut las figuras discurran | En «La charta dal tat» ha mintga figura in'atgna vusch, per ussa per tudestg.
S3.136 | gesch | Fundbuch | Sammelt alle Funde der Kapitel, auch die neun neuen. | Book of finds | Collects all the finds of the chapters, including the nine new ones. | Carnet de trouvailles | Rassemble toutes les trouvailles des chapitres, aussi les neuf nouvelles. | Libro dei ritrovamenti | Raccoglie tutti i ritrovamenti dei capitoli, anche i nove nuovi. | Cudesch dals chats | Rimna tut las scuvertas dals chapitels, era las nov novas.
S3.137 | gesch | Das Hospiz selbst begehen | Folge Maggie zur Hütte, öffne den Wandkasten und geh durch Halle und Gaststube. | Walk through the hospice yourself | Follow Maggie to the hut, open the wall box and walk through the hall and the guest room. | Parcourir l'hospice soi-même | Suis Maggie jusqu'à la cabane, ouvre la boîte au mur et traverse le hall et la salle. | Percorrere l'ospizio da sé | Segui Maggie fino alla capanna, apri la cassetta sul muro e attraversa l'atrio e la sala. | Ir sez tras l'ospizi | Suonda Maggie fin a la chamona, avra la stgatla vi da la paraid e va tras l'entrada e la stiva.
5.43 | spiele | Spurlos | Ein Agent flieht, drei Jäger suchen ihn – allein oder mit bis zu vier Handys. | Without a trace | One agent flees, three hunters search – alone or with up to four phones. | Sans laisser de trace | Un agent fuit, trois chasseurs le cherchent – seul ou avec jusqu'à quatre téléphones. | Senza traccia | Un agente fugge, tre cacciatori lo cercano – da soli o con fino a quattro telefoni. | Senza fastiz | In agent fugia, trais chatschaders al tschertgan – sulet u cun fin quatter telefonins.
5.46 | spiele | Ein iPad leitet das Spiel | Bei «Spurlos» zeigt das iPad das Spielfeld und erklärt jeden Schritt, auf Wunsch mit Stimme. | An iPad leads the game | In «Without a trace» the iPad shows the board and explains every step, with a voice if you like. | Un iPad mène le jeu | Dans «Sans laisser de trace», l'iPad montre le plateau et explique chaque étape, avec une voix si tu veux. | Un iPad guida il gioco | In «Senza traccia» l'iPad mostra il campo e spiega ogni passo, a scelta con la voce. | In iPad maina il gieu | Tar «Senza fastiz» mussa l'iPad il champ da gieu ed explitga mintga pass, sin giavisch cun vusch.
5.20 | spiele | Gipfeltreffen mit zwei Handys | Spielt zu zweit auf zwei Handys, verbunden mit einem QR-Code. Vorerst auf Deutsch. | Gipfeltreffen with two phones | Play as a pair on two phones, linked by a QR code. In German for now. | Gipfeltreffen avec deux téléphones | Jouez à deux sur deux téléphones, reliés par un code QR. Pour l'instant en allemand. | Gipfeltreffen con due telefoni | Giocate in due su due telefoni, collegati con un codice QR. Per ora in tedesco. | Gipfeltreffen cun dus telefonins | Giugai en dus sin dus telefonins, colliads cun in code QR. Per ussa per tudestg.
5.24 | spiele | Spiele auf deiner Homepage | Viele Spiele laufen auch auf deiner eigenen Homepage, ohne Verbindung zum Gerät. | Games on your homepage | Many games also run on your own homepage, without a link to the device. | Des jeux sur ton site | Beaucoup de jeux marchent aussi sur ton propre site, sans liaison avec l'appareil. | Giochi sulla tua homepage | Molti giochi girano anche sulla tua homepage, senza collegamento al dispositivo. | Gieus sin tia pagina d'internet | Blers gieus van era sin tia atgna pagina d'internet, senza connexiun cun l'apparat.
5.25 | spiele | Spiele suchen | Finde ein Spiel über die Suche oder nach Gruppen. | Search for games | Find a game with the search or by group. | Chercher un jeu | Trouve un jeu avec la recherche ou par groupe. | Cercare un gioco | Trova un gioco con la ricerca o per gruppo. | Tschertgar gieus | Chatta in gieu cun la tschertga u tenor gruppas.
=Wetter | sens | Wetter | Zeigt das Wetter und die Vorhersage für deinen Platz, mit Internet. | Weather | Shows the weather and the forecast for your spot, with internet. | Météo | Affiche la météo et les prévisions pour ton emplacement, avec internet. | Meteo | Mostra il meteo e le previsioni per il tuo posto, con internet. | Aura | Mussa l'aura e la prognosa per tia plazza, cun internet.
=Über MoveEye | hilfe | Über MoveEye | Die Geschichte von MoveEye und eine Zeitleiste mit den wichtigsten Schritten. | About MoveEye | The story of MoveEye and a timeline with the most important steps. | À propos de MoveEye | L'histoire de MoveEye et une frise avec les étapes les plus importantes. | Informazioni su MoveEye | La storia di MoveEye e una linea del tempo con le tappe più importanti. | Davart MoveEye | L'istorgia da MoveEye ed ina lingia da temp cun ils pass ils pli impurtants.
=Kosten im Blick | hilfe | Kosten im Blick | Cloud-Kosten mit Budget, Warnung bei 80 % und Hinweis, wenn es aufgebraucht ist. | Costs at a glance | Cloud costs with a budget, a warning at 80 % and a note when it is used up. | Coûts sous contrôle | Coûts du cloud avec budget, alerte à 80 % et avis quand il est épuisé. | Costi sotto controllo | Costi del cloud con budget, avviso all'80 % e un'indicazione quando è esaurito. | Custs en egl | Custs dal cloud cun budget, avertiment tar 80 % ed in avis, cur ch'el è consumà.
=Grossvater neu: Kapitel 1 und 2 | gesch | Grossvater neu: Kapitel 1 bis 8 | Das Abenteuer im neuen Spielmodus mit eigener Figur, Musik und Stimmen. | Grandfather new: chapters 1 to 8 | The adventure in the new game mode with your own figure, music and voices. | Grand-père : chapitres 1 à 8 | L'aventure dans le nouveau mode avec ton personnage, musique et voix. | Nonno nuovo: capitoli da 1 a 8 | L'avventura nella nuova modalità con personaggio, musica e voci. | Il tat nov: chapitels 1 fin 8 | L'aventura en il nov modus da gieu cun agena figura, musica e vuschs.
=Grossvater im Browser | gesch | Grossvater im Browser | «Die Karte des Grossvaters» als eigene Seite, Kapitel 1 bis 8. | Grandfather in the browser | «Grandfather's map» as its own page, chapters 1 to 8. | Grand-père dans le navigateur | « La carte du grand-père » sur sa propre page, chapitres 1 à 8. | Il nonno nel browser | «La mappa del nonno» come pagina a sé, capitoli da 1 a 8. | Il tat en il navigatur | «La charta dal tat» sco agena pagina, chapitels 1 fin 8.
"""

# Einträge der gepackten Liste, die es nicht mehr gibt (Besitzer 31.12.2026: das Spiel «Racer» ist seit 5.24.0 entfernt)
FL_WEG = ("Racer",)

# sechs Karten: (Schlüssel des Fensters, Symbol, (Titel, Zeile, Absätze …)), jeder Text (Deutsch, Français, Italiano, Rumantsch, English)
FL_KARTEN = (
    ("neu0", "⛅", (
        ("Wetter", "Météo", "Meteo", "Aura", "Weather"),
        ("Regenradar, Wind und Vorhersage – mit Internet", "Radar de pluie, vent et prévisions – avec internet", "Radar pioggia, vento e previsioni – con internet",
         "Radar da plievgia, vent e prognosa – cun internet", "Rain radar, wind and forecast – with internet"),
        ("Auf der Karte siehst du, wo es gerade regnet, wie der Wind weht und was in den nächsten Tagen kommt.",
         "Sur la carte, tu vois où il pleut, comment souffle le vent et ce qui arrive ces prochains jours.",
         "Sulla carta vedi dove piove, come soffia il vento e che cosa arriva nei prossimi giorni.",
         "Sin la charta vesas ti, nua ch'i plova, co ch'il vent suffla e tge che vegn ils proxims dis.",
         "On the map you see where it is raining, how the wind blows and what comes in the next days."),
        ("MoveEye warnt dich auf Wunsch vor Gewitter, nahem Regen, Frost und Hitze.",
         "Si tu veux, MoveEye t'avertit des orages, de la pluie proche, du gel et de la chaleur.",
         "Se vuoi, MoveEye ti avvisa di temporali, pioggia in arrivo, gelo e caldo.",
         "Sin giavisch t'avertescha MoveEye d'urizis, plievgia datiers, schelira e chalira.",
         "If you like, MoveEye warns you of thunderstorms, rain on its way, frost and heat."),
        ("Neue Wetterdaten brauchen Internet. Ohne Netz siehst du die zuletzt gespeicherten.",
         "Les nouvelles données météo ont besoin d'internet. Sans réseau, tu vois les dernières enregistrées.",
         "I nuovi dati meteo hanno bisogno di internet. Senza rete vedi gli ultimi salvati.",
         "Novas datas da l'aura dovran internet. Senza rait vesas ti las ultimas memorisadas.",
         "New weather data needs internet. Without a network you see the last saved data."))),
    ("neu1", "🗺️", (
        ("Karte und Touren", "Carte et randonnées", "Carta ed escursioni", "Charta e turas", "Map and tours"),
        ("Offline-Karte, 3D-Gelände und Touren als Flug", "Carte hors ligne, relief 3D et randonnées en survol", "Carta offline, rilievo 3D ed escursioni in volo",
         "Charta offline, terren 3D e turas sco sgol", "Offline map, 3D terrain and tours as a flight"),
        ("Die Karte der Schweiz liegt auf Wunsch auf dem Gerät und geht auch ohne Internet.",
         "La carte de la Suisse peut être enregistrée sur l'appareil et marche aussi sans internet.",
         "La carta della Svizzera, se vuoi, sta sul dispositivo e funziona anche senza internet.",
         "La charta da la Svizra è sin giavisch sin l'apparat e funcziuna era senza internet.",
         "If you like, the map of Switzerland is stored on the device and works without internet too."),
        ("In 3D drehst du das Handy und siehst Gipfel, Kompass, Sonne und Mond.",
         "En 3D, tu tournes le téléphone et tu vois sommets, boussole, soleil et lune.",
         "In 3D giri il telefono e vedi cime, bussola, sole e luna.",
         "En 3D volvas ti il telefonin e vesas pizs, busla, sulegl e glina.",
         "In 3D you turn your phone and see peaks, compass, sun and moon."),
        ("Deine Tour spielst du als Flug über das Gelände ab, mit Tempo in Farben und Höhenprofil.",
         "Tu revois ta randonnée en survol du terrain, avec la vitesse en couleurs et le profil d'altitude.",
         "Rivedi la tua escursione come volo sul terreno, con velocità a colori e profilo altimetrico.",
         "Tia tura vesas ti sco sgol sur il terren, cun il tempo en colurs ed il profil d'autezza.",
         "You play your tour as a flight over the land, with speed in colours and a height profile."))),
    ("neu2", "🌄", (
        ("Panorama", "Panorama", "Panorama", "Panorama", "Panorama"),
        ("Rundum-Bild und 360°-Foto auf Knopfdruck", "Vue panoramique et photo à 360° d'une touche", "Vista panoramica e foto a 360° con un tocco",
         "Maletg enturn enturn e foto da 360° cun in tutg", "All-round picture and 360° photo at the touch of a button"),
        ("Ein Tipp genügt: Der Kopf dreht sich rundum und macht Bild um Bild.",
         "Un toucher suffit : la tête tourne tout autour et prend image après image.",
         "Basta un tocco: la testa gira tutt'intorno e scatta un'immagine dopo l'altra.",
         "In tutg basta: il chau sa volva enturn enturn e fa maletg per maletg.",
         "One tap is enough: the head turns all around and takes picture after picture."),
        ("MoveEye setzt die Bilder nahtlos zu einem Panorama oder 360°-Foto zusammen.",
         "MoveEye assemble les images sans raccord en un panorama ou une photo à 360°.",
         "MoveEye unisce le immagini senza giunture in un panorama o in una foto a 360°.",
         "MoveEye metta ensemen ils maletgs senza cunfins ad in panorama u ina foto da 360°.",
         "MoveEye joins the pictures without seams into a panorama or a 360° photo."),
        ("Aus mehreren Panoramas entsteht auf Wunsch ein Zeitraffer.",
         "Si tu veux, plusieurs panoramas deviennent un accéléré.",
         "Se vuoi, da più panorami nasce un timelapse.",
         "Sin giavisch daventa or da plirs panoramas in film accelerà.",
         "If you like, several panoramas become a time-lapse."))),
    ("neu3", "🔐", (
        ("Tresor", "Coffre-fort", "Cassaforte", "Tresor", "Vault"),
        ("Dokumente und Zugangsdaten verschlüsselt dabei", "Documents et accès chiffrés, toujours avec toi", "Documenti e accessi cifrati, sempre con te",
         "Documents e datas d'access criptads adina cun tai", "Documents and logins with you, encrypted"),
        ("Im Tresor liegen Dokumente, Fotos, Notizen und Zugangsdaten verschlüsselt auf dem Gerät.",
         "Dans le coffre-fort, documents, photos, notes et accès sont chiffrés sur l'appareil.",
         "Nella cassaforte documenti, foto, note e accessi sono cifrati sul dispositivo.",
         "En il tresor èn documents, fotos, notizias e datas d'access criptads sin l'apparat.",
         "The vault keeps documents, photos, notes and logins encrypted on the device."),
        ("Er öffnet nur mit deinem Passwort oder mit dem Notfall-Papier, das du ausdruckst.",
         "Il ne s'ouvre qu'avec ton mot de passe ou avec le papier d'urgence que tu imprimes.",
         "Si apre solo con la tua password o con il foglio d'emergenza che stampi.",
         "El s'avra mo cun tes pled-clav u cun il palpiri d'urgenza che ti stampas.",
         "It opens only with your password or with the emergency paper you print."),
        ("Sind beide verloren, kann niemand helfen. Leg das Papier darum sicher weg.",
         "Si les deux sont perdus, personne ne peut aider. Range donc bien le papier.",
         "Se perdi entrambi, nessuno può aiutarti. Conserva quindi bene il foglio.",
         "Sche omadus èn pers, na po nagin gidar. Metta perquai il palpiri en in lieu segir.",
         "If both are lost, nobody can help. So keep the paper in a safe place."))),
    ("neu4", "🌙", (
        ("Letzte Nacht", "La nuit dernière", "La notte scorsa", "La notg passada", "Last night"),
        ("Am Morgen in einem Satz, was war", "Le matin, en une phrase, ce qui s'est passé", "Al mattino, in una frase, che cosa è successo",
         "La damaun en ina frasa, tge ch'è capità", "In the morning, one sentence on what happened"),
        ("Am Morgen siehst du zuoberst in einem Satz, was in der Nacht war, mit dem besten Bild.",
         "Le matin, tu vois tout en haut, en une phrase, ce qui s'est passé la nuit, avec la meilleure image.",
         "Al mattino vedi in alto, in una frase, che cosa è successo di notte, con l'immagine migliore.",
         "La damaun vesas ti sisum en ina frasa, tge ch'è capità la notg, cun il meglier maletg.",
         "In the morning you see at the top, in one sentence, what happened at night, with the best picture."),
        ("Ein Zeitband zeigt, wann Tiere oder Menschen da waren und wann der Schutz lief.",
         "Une bande horaire montre quand des animaux ou des personnes étaient là et quand la protection était active.",
         "Una fascia oraria mostra quando c'erano animali o persone e quando la protezione era attiva.",
         "In bindel dal temp mussa, cura ch'animals u persunas eran qua e cura che la protecziun era activa.",
         "A time band shows when animals or people were there and when the protection was on."),
        ("War MoveEye zeitweise aus, steht das ehrlich dabei.",
         "Si MoveEye était éteint un moment, c'est indiqué honnêtement.",
         "Se MoveEye è rimasto spento per un po', c'è scritto onestamente.",
         "Sche MoveEye era stizzà in mument, stat quai scrit sinceramain.",
         "If MoveEye was off for a while, it says so honestly."))),
    ("neu5", "🕵️", (
        ("Spurlos", "Sans laisser de trace", "Senza traccia", "Senza fastiz", "Without a trace"),
        ("Neues Spiel: ein Agent, drei Jäger", "Nouveau jeu : un agent, trois chasseurs", "Nuovo gioco: un agente, tre cacciatori",
         "Nov gieu: in agent, trais chatschaders", "New game: one agent, three hunters"),
        ("Ein Agent flieht, drei Jäger suchen ihn. Du spielst allein oder mit bis zu vier Handys.",
         "Un agent fuit, trois chasseurs le cherchent. Tu joues seul ou avec jusqu'à quatre téléphones.",
         "Un agente fugge, tre cacciatori lo cercano. Giochi da solo o con fino a quattro telefoni.",
         "In agent fugia, trais chatschaders al tschertgan. Ti giogas sulet u cun fin quatter telefonins.",
         "One agent flees, three hunters search for him. You play alone or with up to four phones."),
        ("Ein iPad oder Monitor zeigt das Spielfeld. Die Handys kommen mit einem QR-Code dazu.",
         "Un iPad ou un écran montre le plateau. Les téléphones se joignent avec un code QR.",
         "Un iPad o un monitor mostra il campo di gioco. I telefoni si uniscono con un codice QR.",
         "In iPad u in monitur mussa il champ da gieu. Ils telefonins vegnan latiers cun in code QR.",
         "An iPad or monitor shows the board. The phones join with a QR code."),
        ("Es läuft im WLAN von MoveEye, ohne Internet. Die Texte im Spiel sind vorerst nur auf Deutsch.",
         "Il marche dans le Wi-Fi de MoveEye, sans internet. Les textes du jeu sont pour l'instant seulement en allemand.",
         "Funziona nel Wi-Fi di MoveEye, senza internet. I testi del gioco per ora sono solo in tedesco.",
         "El va en il WLAN da MoveEye, senza internet. Ils texts en il gieu èn per ussa mo per tudestg.",
         "It runs in the Wi-Fi of MoveEye, without internet. The texts in the game are only in German for now."))),
)


FL_PY = r'''
def _fl_zeilen():
    return [[y.strip() for y in x.split(" | ")] for x in FL_NEU_TXT.strip().splitlines() if x.strip() and not x.startswith("#")]


def _fl_ist_neu(seit):
    """the mark «neu»: what came with 4.44 or later (S = simulator: always)"""
    return 1 if seit[:1] == "S" or tuple(int(x) for x in seit.split(".")) >= (4, 44) else 0


def fl_liste(feats):
    """the packed list (rows as in v1: group, de, de text, en, …, rm text, new) + FL_NEU_TXT -> the list of today (new rows)"""
    da = {f[1] for f in feats}
    if any(r[0][:1] != "=" and r[2] in da for r in _fl_zeilen()):
        return feats                                          # already in (a newly packed page has the list of today)
    korr = {r[0][1:]: r[1:] for r in _fl_zeilen() if r[0][:1] == "="}
    neu = {}
    for r in _fl_zeilen():
        if r[0][:1] != "=":
            neu.setdefault(r[1], []).append(r[1:] + [_fl_ist_neu(r[0])])
    out, grp = [], []
    for f in feats:
        if f[0] not in grp:
            grp.append(f[0])
    for g in grp:
        out += [korr[f[1]] + [0] if f[1] in korr else list(f[:11]) + [0] for f in feats if f[0] == g and f[1] not in FL_WEG] + neu.get(g, [])
    return out


def _fl_js(x):
    return json.dumps(x, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def _fl_reihe():
    """the row of cards «Neu dazugekommen» and its windows (German, INFO2_TX translates) -> (row, windows)"""
    row = "".join('<button type="button" class="tile" data-t="%s"><span class="ic" aria-hidden="true">%s</span><b>%s</b><span class="t">%s</span>'
                  '<i>Mehr erfahren →</i></button>' % (k, ic, t[0][0], t[1][0]) for k, ic, t in FL_KARTEN)
    win = "".join('<template id="tp-%s" data-title="%s"><div class="big-ic">%s</div>%s</template>\n'
                  % (k, t[0][0], ic, "".join("<p>%s</p>" % x[0] for x in t[2:])) for k, ic, t in FL_KARTEN)
    return ('<div class="row-h rv" id="neu-dazu"><h3>Neu dazugekommen</h3><small>%d Karten</small></div><div class="rail">%s</div>\n'
            % (len(FL_KARTEN), row), win)


_FL_C = {}                                                    # packed list (text) -> (list of today as JSON, number, number new, number before)


def _fl_neu(js, v2):
    if (v2, js) not in _FL_C:
        d = json.loads(js)
        alt = d["x"]["f"] if v2 else d
        f = fl_liste(alt)
        if v2:
            d["x"]["f"] = f
            d["f"] = [[r[0], r[1], r[2], r[11]] for r in f]
        if len(_FL_C) > 3:
            _FL_C.clear()
        _FL_C[(v2, js)] = (_fl_js(d if v2 else f), len(f), sum(r[11] for r in f), len(alt), sum(r[11] for r in alt))
    return _FL_C[(v2, js)]


def _if_639zzzzeb(h, ver):                                    # INFO_FILTERS (620)
    v2 = ver == 2
    a, b = ('<script type="application/json" id="af-data">', "</script>") if v2 else ("\nconst AFF = ", "\n")
    i = h.find(a)
    j = h.find(b, i + len(a)) if i >= 0 else -1
    if j < 0:
        return h
    seg = h[i + len(a):j]
    k = len(seg) if v2 else seg.rfind("];") + 1               # v1: «const AFF = […];», a comment may follow in the line
    js, n, neu, n0, neu0 = _fl_neu(seg[:k], v2)
    h = h[:i + len(a)] + js + h[i + len(a) + k:]
    if v2:
        _fl_woerter(n, neu)
    else:
        h = h.replace('data-to="%d" id="af-cnt">%d<' % (n0, n0), 'data-to="%d" id="af-cnt">%d<' % (n, n), 1)
        h = h.replace('<b class="af-big">%d</b>' % n0, '<b class="af-big">%d</b>' % n, 1)
        h = h.replace('· davon %d neu<' % neu0, '· davon %d neu<' % neu, 1)
        return h.replace("Alle Funktionen ansehen (%d)" % n0, "Alle Funktionen ansehen (%d)" % n, 1)
    h = h.replace("Alle %d Funktionen" % n0, "Alle %d Funktionen" % n)
    h = h.replace("heute schon kann – %d davon neu." % neu0, "heute schon kann – %d davon neu." % neu, 1)
    row, win = _fl_reihe()
    p = '<div class="row-h rv"><h3>Ausstattung</h3>'
    q = '<template id="tp-alle"'
    if 'id="neu-dazu"' not in h and h.count(p) == 1 and h.count(q) == 1:      # after «Highlights»
        h = h.replace(p, row + p, 1).replace(q, win + q, 1)
    return h


# first in the list: the numbers must be in the dictionary before _if_639zzzzea (639zzzzea) puts it into the page
INFO_FILTERS.insert(0, _if_639zzzzeb)
INFO2_TX["Neu dazugekommen"] = ("Nouveautés", "Novità", "Nov vegnì latiers", "Newly added")
for _k, _ic, _t in FL_KARTEN:
    for _x in _t:
        INFO2_TX.setdefault(_x[0], tuple(_x[1:]))


def _fl_woerter(n, neu):
    """the texts with the numbers into the dictionary of v2 (INFO2_TX, 639zzzzea: German -> fr, it, rm, en)"""
    a, b = "Alle %d Funktionen" % n, "Alles, was MoveEye heute schon kann – %d davon neu. Mit Suche." % neu
    if a in INFO2_TX and b in INFO2_TX:
        return
    INFO2_TX[a] = ("Les %d fonctions" % n, "Tutte le %d funzioni" % n, "Tut las %d funcziuns" % n, "All %d features" % n)
    INFO2_TX[b] = ("Tout ce que MoveEye sait déjà faire – dont %d nouveautés. Avec recherche." % neu,
                   "Tutto quello che MoveEye sa già fare – %d novità. Con ricerca." % neu,
                   "Tut quai che MoveEye sa gia far oz – %d da quellas novas. Cun tschertga." % neu,
                   "Everything MoveEye can already do – %d of them new. With search." % neu)
    _GV_TXC.clear()                                           # the page gets the dictionary with the new texts


def funktionsliste_selftest():
    z = _fl_zeilen()
    grp = {"erk", "schutz", "mel", "kopf", "licht", "strom", "sens", "auf", "live", "netz", "sich", "unt", "ruck", "hilfe", "ger", "sim", "gesch", "spiele"}
    assert z and all(len(r) == 12 and all(r) and r[1] in grp for r in z), "list: 12 fields per line, known group: %s" % [r[:3] for r in z if len(r) != 12][:3]
    assert all(r[0][:1] == "=" or re.match(r"^S?\d+\.\d+$", r[0]) for r in z), "list: since which version"
    assert all(len(t) >= 3 and all(len(x) == 5 and all(x) for x in t) for _k, _ic, t in FL_KARTEN), "cards: five languages"
    assert "ß" not in FL_NEU_TXT and not any("ß" in x[0] for _k, _ic, t in FL_KARTEN for x in t), "German with ß"
    if not (INFO_HTML_GZ and INFO2_HTML_GZ):
        return "no data file"
    old = CFG.get("info_standard")
    try:
        CFG["info_standard"] = 2
        h = info_html(2)
        d = json.loads(h.split('id="af-data">', 1)[1].split("</script>", 1)[0])
        n, neu = len(d["f"]), sum(f[3] for f in d["f"])
        plus = [r for r in z if r[0][:1] != "="]
        namen = [f[1] for f in d["f"]]
        assert neu == sum(_fl_ist_neu(r[0]) for r in plus) and not set(FL_WEG) & set(namen) and n == len(d["x"]["f"]) and len(set(namen)) == n, "list: %d, %d new, names only once" % (n, neu)
        assert all(r[2] in namen for r in z) and not any(r[0][1:] in namen for r in z if r[0][:1] == "=" and r[0][1:] != r[2]), "list: every line is in"
        assert h.count("<b>Alle %d Funktionen</b>" % n) == 1 and "– %d davon neu." % neu in h, "card «Alle Funktionen»: numbers"
        assert h.count('id="neu-dazu"') == 1 and all(h.count('data-t="%s"' % k) == 1 and h.count('id="tp-%s"' % k) == 1 for k, _ic, _t in FL_KARTEN), "row of cards"
        assert '"Alle %d Funktionen"' % n in h.split("window.MW2TX=", 1)[1][:400000], "dictionary with the numbers"
        CFG["info_standard"] = 1
        h1 = info_html(1)
        assert 'id="af-cnt">%d<' % n in h1 and '<b class="af-big">%d</b>' % n in h1 and "neu-dazu" not in h1, "version 1: list and number"
    finally:
        CFG["info_standard"] = old
    return "%d features, %d new" % (n, neu)


SELFTEST_EXTRA.append(("Guest page: list of features and row «Neu dazugekommen» (639zzzzeb)", funktionsliste_selftest))
'''
zd_exec(FL_PY and "\n" * 243 + FL_PY, "639zzzzeb_funktionsliste.py")   # the line numbers are those of this file
