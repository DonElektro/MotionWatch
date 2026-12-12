#@ MoveEye – Teil 639zzzzk_blinki_texte: «Blinki fragen» – Texte (Deutsch, Französisch, Italienisch, Rätoromanisch), Abschnitt der Anleitung, Selbsttest. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: blinki, programm
#@ Einstieg: BKFRAG_TX, _HELP_BKFRAG (Abschnitt der Anleitung), bkfrag_selftest
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/dateimanager_test.py, werkzeuge/schliessen_alle_test.py, bkfrag_selftest, bks_selftest
#@ Entscheide: iPhone / Safari spielt erst nach einem Tipp; «läuft schon» in der Seite statt Popup (Besitzer 03.12.2026)
BKFRAG_TX = {
    "Ask Blinki": ("Blinki fragen", "Demander à Blinki", "Chiedi a Blinki", "Dumandar Blinki"),
    "Questions about MoveEye, troubleshooting": ("Fragen zu MoveEye, Fehlersuche", "Questions sur MoveEye, dépannage", "Domande su MoveEye, ricerca guasti",
                                                 "Dumondas davart MoveEye, tschertga da sbagls"),
    "Ask MoveEye": ("Frag MoveEye", "Demande à MoveEye", "Chiedi a MoveEye", "Dumonda MoveEye"),
    "Troubleshooting": ("Fehlersuche", "Dépannage", "Ricerca guasti", "Tschertga da sbagls"),
    "Send": ("Senden", "Envoyer", "Invia", "Trametter"),
    "Hold to speak": ("Gedrückt halten und sprechen", "Maintenir et parler", "Tieni premuto e parla", "Tegnair smatgà e discurrer"),
    "Questions about MoveEye - answers from the manual": ("Fragen zur Bedienung – Antworten aus der Anleitung", "Questions d’utilisation – réponses tirées du mode d’emploi",
                                                          "Domande sull’uso – risposte dalle istruzioni", "Dumondas davart il manaschi – respostas ord l’instrucziun"),
    "Blinki reads the log and the self-check - and only suggests": ("Blinki liest Protokoll und Selbstdiagnose – und schlägt nur vor",
                                                                    "Blinki lit le journal et l’autodiagnostic – et ne fait que proposer",
                                                                    "Blinki legge il registro e l’autodiagnosi – e propone soltanto",
                                                                    "Blinki legia il protocol e l’autodiagnosa – e propona mo"),
    "Ask something about MoveEye …": ("Frag etwas über MoveEye …", "Demande quelque chose sur MoveEye …", "Chiedi qualcosa su MoveEye …", "Dumonda insatge davart MoveEye …"),
    "What does not work? (or just send)": ("Was geht nicht? (oder einfach senden)", "Qu’est-ce qui ne marche pas ? (ou envoie directement)",
                                           "Cosa non funziona? (o invia e basta)", "Tge na funcziuna betg? (u simplamain trametter)"),
    "How loud is the siren?": ("Wie laut ist die Sirene?", "Quel est le volume de la sirène ?", "Quanto è forte la sirena?", "Quant ferm è la sirena?"),
    "What does the clap switch do?": ("Was macht der Klatschschalter?", "Que fait l’interrupteur à claquements ?", "Cosa fa l’interruttore a battito di mani?",
                                      "Tge fa l’interruptur da batter las mauns?"),
    "How do I set up push messages?": ("Wie richte ich Push-Nachrichten ein?", "Comment configurer les notifications push ?", "Come imposto le notifiche push?",
                                       "Co endrizz jau messadis push?"),
    "Why does it alarm at night?": ("Warum gibt es nachts Alarm?", "Pourquoi y a-t-il une alarme la nuit ?", "Perché c’è un allarme di notte?", "Pertge datti alarm la notg?"),
    "Why are there no push messages?": ("Warum kommen keine Push-Nachrichten?", "Pourquoi je ne reçois pas de notifications ?", "Perché non arrivano notifiche push?",
                                        "Pertge na vegnan nagins messadis push?"),
    "The picture is black": ("Das Bild ist schwarz", "L’image est noire", "L’immagine è nera", "Il maletg è nair"),
    "Check everything": ("Alles prüfen", "Tout vérifier", "Controlla tutto", "Controllar tut"),
    "The language model is missing - Blinki shows the places of the manual": ("Sprachmodell fehlt – Blinki zeigt die passenden Stellen der Anleitung",
        "Modèle de langue absent – Blinki montre les passages du mode d’emploi", "Manca il modello linguistico – Blinki mostra i passaggi delle istruzioni",
        "Il model da lingua manca – Blinki mussa ils lieus da l’instrucziun"),
    "Cloud": ("Cloud", "Cloud", "Cloud", "Cloud"),
    "offline on this device": ("Offline · auf dem Gerät", "Hors ligne · sur l’appareil", "Offline · sul dispositivo", "Offline · sin l’apparat"),
    "Hello! I know the manual of MoveEye. Ask me how something works - I show you where to find it.": (
        "Hallo! Ich kenne die Anleitung von MoveEye. Frag mich, wie etwas geht – ich zeige dir, wo du es findest.",
        "Salut ! Je connais le mode d’emploi de MoveEye. Demande-moi comment faire – je te montre où le trouver.",
        "Ciao! Conosco le istruzioni di MoveEye. Chiedimi come si fa – ti mostro dove trovarlo.",
        "Allegra! Jau enconusch l’instrucziun da MoveEye. Dumonda co che insatge funcziuna – jau ta mussel nua che ti chattas quai."),
    "I look at the self-check and the log of MoveEye and explain what is wrong. I change nothing by myself: a fix only runs after your OK.": (
        "Ich schaue Selbstdiagnose und Protokoll von MoveEye an und erkläre, was nicht stimmt. Ich ändere selbst nichts: eine Behebung läuft erst nach deinem OK.",
        "Je regarde l’autodiagnostic et le journal de MoveEye et j’explique ce qui ne va pas. Je ne change rien moi-même : une correction ne se fait qu’après ton OK.",
        "Guardo l’autodiagnosi e il registro di MoveEye e spiego cosa non va. Non cambio niente da solo: una correzione parte solo dopo il tuo OK.",
        "Jau guard l’autodiagnosa ed il protocol da MoveEye ed explitgel tge che na va betg. Jau na mid nagut sez: ina correctura cumenza pir suenter tes OK."),
    "Set up Blinki": ("Blinki einrichten", "Configurer Blinki", "Configurare Blinki", "Endrizzar Blinki"),
    "For free answers Blinki needs a language model on this device (about 1 GB, loaded once, then offline) and the engine llama.cpp.": (
        "Für freie Antworten braucht Blinki ein Sprachmodell auf dem Gerät (etwa 1 GB, einmal laden, danach offline) und den Motor llama.cpp.",
        "Pour répondre librement, Blinki a besoin d’un modèle de langue sur l’appareil (env. 1 Go, chargé une fois, puis hors ligne) et du moteur llama.cpp.",
        "Per risposte libere Blinki ha bisogno di un modello linguistico sul dispositivo (circa 1 GB, caricato una volta, poi offline) e del motore llama.cpp.",
        "Per respostas libras dovra Blinki in model da lingua sin l’apparat (circa 1 GB, chargiar ina giada, lura offline) ed il motor llama.cpp."),
    "licence": ("Lizenz", "licence", "licenza", "licenza"),
    "checked with a fixed checksum": ("geprüft mit fester Prüfsumme", "vérifié avec une somme de contrôle fixe", "verificato con checksum fissa", "controllà cun ina summa da controlla fixa"),
    "loading …": ("lade …", "chargement …", "caricamento …", "chargiar …"),
    "building the engine …": ("baue den Motor …", "construction du moteur …", "costruzione del motore …", "construir il motor …"),
    "model ready": ("Modell bereit", "modèle prêt", "modello pronto", "model pront"),
    "model missing": ("Modell fehlt", "modèle absent", "modello mancante", "model manca"),
    "engine ready": ("Motor bereit", "moteur prêt", "motore pronto", "motor pront"),
    "engine missing": ("Motor fehlt", "moteur absent", "motore mancante", "motor manca"),
    "free": ("frei", "libre", "libero", "liber"),
    "The administrator sets Blinki up (Mehr › Blinki fragen).": ("Der Administrator richtet Blinki ein (Mehr › Blinki fragen).",
        "L’administrateur configure Blinki (Plus › Demander à Blinki).", "L’amministratore configura Blinki (Altro › Chiedi a Blinki).",
        "L’administratur endrizza Blinki (Dapli › Dumandar Blinki)."),
    "Load the model": ("Modell laden", "Charger le modèle", "Carica il modello", "Chargiar il model"),
    "Set up the engine": ("Motor einrichten", "Installer le moteur", "Installa il motore", "Endrizzar il motor"),
    "The engine llama.cpp is built once on this device from the checked source (15-30 min, the protection keeps running). Start?": (
        "Der Motor llama.cpp wird einmal auf dem Gerät aus dem geprüften Quelltext gebaut (15–30 Min., der Schutz läuft weiter). Starten?",
        "Le moteur llama.cpp est construit une fois sur l’appareil à partir de la source vérifiée (15–30 min, la protection continue). Démarrer ?",
        "Il motore llama.cpp viene costruito una volta sul dispositivo dal codice verificato (15–30 min, la protezione continua). Avviare?",
        "Il motor llama.cpp vegn construì ina giada sin l’apparat ord il code controllà (15–30 min, la protecziun cuntinuescha). Cumenzar?"),
    "Blinki settings": ("Blinki einstellen", "Réglages de Blinki", "Impostazioni di Blinki", "Parameters da Blinki"),
    "Read the answers aloud in this browser": ("Antworten in diesem Browser vorlesen", "Lire les réponses dans ce navigateur", "Leggi le risposte in questo browser",
                                               "Leger las respostas en quest navigatur"),
    "cores": ("Kerne", "cœurs", "core", "nuclis"),
    "Cores for Blinki": ("Kerne für Blinki", "Cœurs pour Blinki", "Core per Blinki", "Nuclis per Blinki"),
    "2 cores are fastest on the Pi 5 (the memory is the limit); the detection keeps the other cores. Blinki pauses at an alarm, while MoveEye follows a movement and over 80 °C.": (
        "2 Kerne sind auf dem Pi 5 am schnellsten (der Speicher bremst); die Erkennung behält die anderen. Blinki pausiert bei Alarm, solange MoveEye einer Bewegung folgt und über 80 °C.",
        "2 cœurs sont les plus rapides sur le Pi 5 (la mémoire limite) ; la détection garde les autres. Blinki fait une pause en cas d’alarme, quand MoveEye suit un mouvement et au-dessus de 80 °C.",
        "2 core sono i più veloci sul Pi 5 (la memoria limita); il rilevamento tiene gli altri. Blinki si ferma in caso di allarme, mentre MoveEye segue un movimento e sopra 80 °C.",
        "2 nuclis èn ils pli svelts sin il Pi 5 (la memoria limitescha); l’identificaziun tegna ils auters. Blinki fa pausa tar in alarm, durant che MoveEye suonda in moviment e sur 80 °C."),
    "Delete the model": ("Modell löschen", "Supprimer le modèle", "Elimina il modello", "Stizzar il model"),
    "Delete the language model? Blinki then only shows the places of the manual.": ("Sprachmodell löschen? Blinki zeigt dann nur noch die Stellen der Anleitung.",
        "Supprimer le modèle de langue ? Blinki ne montrera plus que les passages du mode d’emploi.",
        "Eliminare il modello linguistico? Blinki mostrerà solo i passaggi delle istruzioni.",
        "Stizzar il model da lingua? Blinki mussa lura mo pli ils lieus da l’instrucziun."),
    "Read aloud": ("Vorlesen", "Lire à voix haute", "Leggi ad alta voce", "Leger ad auta vusch"),
    "stopped": ("gestoppt", "arrêté", "fermato", "fermà"),
    "Open": ("Öffnen", "Ouvrir", "Apri", "Avrir"),
    "Suggestion": ("Vorschlag", "Proposition", "Proposta", "Proposta"),
    "Blinki suggests:": ("Blinki schlägt vor:", "Blinki propose :", "Blinki propone:", "Blinki propona:"),
    "Run it now?": ("Jetzt ausführen?", "L’exécuter maintenant ?", "Eseguire ora?", "Exequir ussa?"),
    "Read": ("Gelesen", "Lu", "Letto", "Legì"),
    "From the manual": ("Aus der Anleitung", "Du mode d’emploi", "Dalle istruzioni", "Ord l’instrucziun"),
    "Answer in": ("Antwort in", "Réponse en", "Risposta in", "Resposta en"),
    "On the loudspeaker": ("Am Lautsprecher", "Sur le haut-parleur", "Sull’altoparlante", "Sin l’autpledader"),
    "Copied": ("Kopiert", "Copié", "Copiato", "Copià"),
    "waiting - questions before you:": ("wartet – Fragen vor dir:", "en attente – questions avant toi :", "in attesa – domande prima di te:", "spetga – dumondas avant tai:"),
    "Blinki wakes up …": ("Blinki wacht auf …", "Blinki se réveille …", "Blinki si sveglia …", "Blinki sa dasda …"),
    "Blinki thinks …": ("Blinki überlegt …", "Blinki réfléchit …", "Blinki ci pensa …", "Blinki ponderescha …"),
    "Blinki waits: alarm - the protection goes first": ("Blinki wartet: Alarm – der Schutz geht vor", "Blinki attend : alarme – la protection passe avant",
                                                        "Blinki aspetta: allarme – la protezione ha la precedenza", "Blinki spetga: alarm – la protecziun ha la precedenza"),
    "Blinki waits: MoveEye follows a movement": ("Blinki wartet: MoveEye verfolgt eine Bewegung", "Blinki attend : MoveEye suit un mouvement",
                                                 "Blinki aspetta: MoveEye segue un movimento", "Blinki spetga: MoveEye suonda in moviment"),
    "Blinki waits: the processor is too hot (over 80 °C)": ("Blinki wartet: der Prozessor ist zu heiss (über 80 °C)", "Blinki attend : le processeur est trop chaud (plus de 80 °C)",
                                                           "Blinki aspetta: il processore è troppo caldo (oltre 80 °C)", "Blinki spetga: il processur è memia chaud (sur 80 °C)"),
    "Without the language model Blinki can only show what the self-check finds:": ("Ohne Sprachmodell kann Blinki nur zeigen, was die Selbstdiagnose findet:",
        "Sans modèle de langue, Blinki ne peut montrer que ce que trouve l’autodiagnostic :", "Senza modello linguistico Blinki può solo mostrare cosa trova l’autodiagnosi:",
        "Senza model da lingua po Blinki mo mussar tge che l’autodiagnosa chatta:"),
    "the self-check finds no problem right now": ("die Selbstdiagnose findet gerade kein Problem", "l’autodiagnostic ne trouve aucun problème pour l’instant",
                                                  "l’autodiagnosi al momento non trova problemi", "l’autodiagnosa na chatta per il mument nagin problem"),
    "I found nothing about this in the manual. Try other words - or open the manual.": ("Dazu habe ich in der Anleitung nichts gefunden. Versuch andere Worte – oder öffne die Anleitung.",
        "Je n’ai rien trouvé dans le mode d’emploi. Essaie d’autres mots – ou ouvre le mode d’emploi.",
        "Non ho trovato niente nelle istruzioni. Prova altre parole – o apri le istruzioni.",
        "Jau n’hai chattà nagut en l’instrucziun. Emprova auters pleds – u avra l’instrucziun."),
    "Blinki cannot answer freely yet (the language model is missing). These places of the manual fit best:": (
        "Blinki kann noch nicht frei antworten (das Sprachmodell fehlt). Diese Stellen der Anleitung passen am besten:",
        "Blinki ne peut pas encore répondre librement (le modèle de langue manque). Ces passages du mode d’emploi conviennent le mieux :",
        "Blinki non può ancora rispondere liberamente (manca il modello linguistico). Questi passaggi delle istruzioni sono i più adatti:",
        "Blinki na po anc betg respunder libramain (il model da lingua manca). Quests lieus da l’instrucziun cunvegnan il meglier:"),
    "Does my MoveEye have a problem? Please check it.": ("Hat mein MoveEye ein Problem? Bitte prüfen.", "Mon MoveEye a-t-il un problème ? Vérifie, s’il te plaît.",
                                                         "Il mio MoveEye ha un problema? Controlla, per favore.", "Ha mes MoveEye in problem? Per plaschair controllar."),
    "Ask": ("Fragen", "Demander", "Chiedi", "Dumandar"),
    "Open in the browser": ("Im Browser öffnen", "Ouvrir dans le navigateur", "Apri nel browser", "Avrir en il navigatur"),
    "The language model is missing - set it up in the browser (Mehr → Blinki fragen).": ("Sprachmodell fehlt – im Browser einrichten (Mehr → Blinki fragen).",
        "Le modèle de langue manque – configure-le dans le navigateur (Plus → Demander à Blinki).",
        "Manca il modello linguistico – configuralo nel browser (Altro → Chiedi a Blinki).",
        "Il model da lingua manca – endrizzar en il navigatur (Dapli → Dumandar Blinki)."),
    "This model is not pinned yet (comes with an update)": ("Dieses Modell ist noch nicht festgelegt (kommt mit einem Update)",
        "Ce modèle n’est pas encore fixé (viendra avec une mise à jour)", "Questo modello non è ancora fissato (arriverà con un aggiornamento)",
        "Quest model n’è anc betg fixà (vegn cun in update)"),
    "the file is not a GGUF model": ("die Datei ist kein GGUF-Modell", "le fichier n’est pas un modèle GGUF", "il file non è un modello GGUF", "la datoteca n’è nagin model GGUF"),
    "no engine": ("kein Motor (llama.cpp)", "pas de moteur (llama.cpp)", "nessun motore (llama.cpp)", "nagin motor (llama.cpp)"),
    "no model": ("kein Sprachmodell", "pas de modèle de langue", "nessun modello linguistico", "nagin model da lingua"),
    "not enough free memory (RAM)": ("zu wenig freier Arbeitsspeicher (RAM)", "pas assez de mémoire vive libre (RAM)", "memoria libera insufficiente (RAM)",
                                     "memia pauca memoria libra (RAM)"),
    "the engine did not start in 3 min": ("der Motor ist in 3 Min. nicht gestartet", "le moteur n’a pas démarré en 3 min", "il motore non è partito in 3 min",
                                          "il motor n’è betg partì en 3 min"),
    "the engine does not run": ("der Motor läuft nicht", "le moteur ne tourne pas", "il motore non funziona", "il motor na funcziuna betg"),
    "no answer in time": ("keine Antwort in der Zeit", "pas de réponse à temps", "nessuna risposta in tempo", "nagina resposta a temp"),
    "Blinki is busy - try again in a minute": ("Blinki ist beschäftigt – in einer Minute nochmals versuchen", "Blinki est occupé – réessaie dans une minute",
                                               "Blinki è occupato – riprova tra un minuto", "Blinki è occupà – emprova anc ina giada en ina minuta"),
    "needs your OK": ("braucht dein OK", "nécessite ton OK", "serve il tuo OK", "dovra tes OK"),
    "this problem is not there any more": ("dieses Problem besteht nicht mehr", "ce problème n’existe plus", "questo problema non c’è più", "quest problem n’exista betg pli"),
    "unknown setting": ("unbekannte Einstellung", "réglage inconnu", "impostazione sconosciuta", "parameter nunenconuschent"),
    "speech failed": ("Sprachausgabe fehlgeschlagen", "échec de la synthèse vocale", "sintesi vocale non riuscita", "la vusch n’ha betg funcziunà"),
    "Campfire stories": ("Lagerfeuer-Geschichten", "Histoires au coin du feu", "Storie attorno al fuoco", "Istorgias al fieu da campa"),
    "Nature guide": ("Naturführer", "Guide nature", "Guida natura", "Guid da la natira"),
    "Quizmaster": ("Quizmaster", "Maître du quiz", "Quizmaster", "Quizmaster"),
    "A story for the campfire - for children or adults": ("Eine Geschichte fürs Lagerfeuer – für Kinder oder Erwachsene", "Une histoire pour le feu de camp – pour enfants ou adultes",
                                                          "Una storia per il fuoco – per bambini o adulti", "Ina istorgia per il fieu – per uffants u creschids"),
    "About the animals MoveEye saw near the camp": ("Über die Tiere, die MoveEye am Platz gesehen hat", "Sur les animaux que MoveEye a vus près du camp",
                                                    "Sugli animali che MoveEye ha visto vicino al campo", "Davart ils animals che MoveEye ha vis datiers dal plaz"),
    "New questions for the quiz of the game corner": ("Neue Fragen fürs Quiz der Spielecke", "Nouvelles questions pour le quiz du coin jeux",
                                                      "Nuove domande per il quiz dell’angolo giochi", "Novas dumondas per il quiz dal chantun da gieus"),
    "What about? (or just send)": ("Worüber? (oder einfach senden)", "Sur quoi ? (ou envoie directement)", "Su cosa? (o invia e basta)", "Davart tge? (u simplamain trametter)"),
    "Which animal? (or just send)": ("Welches Tier? (oder einfach senden)", "Quel animal ? (ou envoie directement)", "Quale animale? (o invia e basta)", "Tge animal? (u simplamain trametter)"),
    "Topic? (or just send)": ("Thema? (oder einfach senden)", "Thème ? (ou envoie directement)", "Tema? (o invia e basta)", "Tema? (u simplamain trametter)"),
    "A fox who wants to camp": ("Ein Fuchs, der zelten will", "Un renard qui veut camper", "Una volpe che vuole campeggiare", "Ina vulp che vul campar"),
    "The night the stars went out": ("Die Nacht, in der die Sterne ausgingen", "La nuit où les étoiles se sont éteintes", "La notte in cui si spensero le stelle",
                                     "La notg che las stailas èn sa stizzadas"),
    "Blinki and the lost tent peg": ("Blinki und der verlorene Hering", "Blinki et la sardine perdue", "Blinki e il picchetto perduto", "Blinki ed il pal da tenda pers"),
    "What did MoveEye see this week?": ("Was hat MoveEye diese Woche gesehen?", "Qu’a vu MoveEye cette semaine ?", "Cosa ha visto MoveEye questa settimana?",
                                        "Tge ha MoveEye vis quest’emna?"),
    "How do I watch foxes without disturbing them?": ("Wie beobachte ich Füchse, ohne sie zu stören?", "Comment observer les renards sans les déranger ?",
                                                      "Come osservo le volpi senza disturbarle?", "Co observ jau vulps senza las disturbar?"),
    "Animals of the Alps": ("Tiere der Alpen", "Animaux des Alpes", "Animali delle Alpi", "Animals da las Alps"),
    "Stars and moon": ("Sterne und Mond", "Étoiles et lune", "Stelle e luna", "Stailas e glina"),
    "Switzerland": ("Schweiz", "Suisse", "Svizzera", "Svizra"),
    "Lean back - I tell you a story. Choose for whom, and if you like a place of your site.": (
        "Lehn dich zurück – ich erzähle dir eine Geschichte. Wähle für wen und, wenn du magst, einen Ort deines Platzes.",
        "Installe-toi – je te raconte une histoire. Choisis pour qui et, si tu veux, un lieu de ton emplacement.",
        "Mettiti comodo – ti racconto una storia. Scegli per chi e, se vuoi, un luogo del tuo posto.",
        "Sa metta cumadaivel – jau ta raquint ina istorgia. Tscherna per tgi e, sche ti vuls, in lieu da tes plaz."),
    "I look at what MoveEye saw in the last 7 days and tell you about these animals.": ("Ich schaue, was MoveEye in den letzten 7 Tagen gesehen hat, und erzähle dir von diesen Tieren.",
        "Je regarde ce que MoveEye a vu ces 7 derniers jours et je te parle de ces animaux.", "Guardo cosa ha visto MoveEye negli ultimi 7 giorni e ti racconto di questi animali.",
        "Jau guard tge che MoveEye ha vis ils ultims 7 dis e ta raquint da quests animals."),
    "I write new questions for the quiz of the game corner. You check them and take the good ones.": ("Ich schreibe neue Fragen fürs Quiz der Spielecke. Du prüfst sie und übernimmst die guten.",
        "J’écris de nouvelles questions pour le quiz du coin jeux. Tu les vérifies et tu prends les bonnes.",
        "Scrivo nuove domande per il quiz dell’angolo giochi. Tu le controlli e prendi quelle buone.",
        "Jau scriv novas dumondas per il quiz dal chantun da gieus. Ti las controllas e prendas las bunas."),
    "Children": ("Kinder", "Enfants", "Bambini", "Uffants"),
    "Adults": ("Erwachsene", "Adultes", "Adulti", "Creschids"),
    "Place": ("Ort", "Lieu", "Luogo", "Lieu"),
    "anywhere": ("irgendwo", "n’importe où", "ovunque", "insanua"),
    "Send the camera picture to the cloud (only this once)": ("Kamerabild an die Cloud senden (nur dieses Mal)", "Envoyer l’image de la caméra au cloud (cette fois seulement)",
                                                              "Invia l’immagine della telecamera al cloud (solo questa volta)", "Trametter il maletg da la camera al cloud (mo questa giada)"),
    "Number of questions": ("Anzahl Fragen", "Nombre de questions", "Numero di domande", "Dumber da dumondas"),
    "questions": ("Fragen", "questions", "domande", "dumondas"),
    "questions of Blinki in the game corner": ("Fragen von Blinki in der Spielecke", "questions de Blinki dans le coin jeux", "domande di Blinki nell’angolo giochi",
                                               "dumondas da Blinki en il chantun da gieus"),
    "questions in the game corner": ("Fragen in der Spielecke", "questions dans le coin jeux", "domande nell’angolo giochi", "dumondas en il chantun da gieus"),
    "Into the game corner": ("In die Spielecke", "Dans le coin jeux", "Nell’angolo giochi", "En il chantun da gieus"),
    "No usable questions - try again.": ("Keine brauchbaren Fragen – nochmals versuchen.", "Pas de questions utilisables – réessaie.", "Nessuna domanda utilizzabile – riprova.",
                                         "Naginas dumondas utilisablas – emprova anc ina giada."),
    "no usable questions": ("keine brauchbaren Fragen", "pas de questions utilisables", "nessuna domanda utilizzabile", "naginas dumondas utilisablas"),
    "one camera picture was sent to the cloud": ("ein Kamerabild ging an die Cloud", "une image de la caméra a été envoyée au cloud", "un’immagine della telecamera è stata inviata al cloud",
                                                 "in maletg da la camera è ì al cloud"),
    "Send ONE picture of the camera to the cloud service now?": ("Jetzt EIN Kamerabild an den Cloud-Dienst senden?", "Envoyer maintenant UNE image de la caméra au service cloud ?",
                                                                 "Inviare ora UNA immagine della telecamera al servizio cloud?", "Trametter ussa IN maletg da la camera al servetsch da cloud?"),
    "Cloud instead of the device": ("Cloud statt Gerät", "Cloud au lieu de l’appareil", "Cloud invece del dispositivo", "Cloud empè da l’apparat"),
    "Faster and better answers - but the question goes over the internet to the service you choose. Pictures only with your OK each time.": (
        "Schnellere und bessere Antworten – aber die Frage geht übers Internet an den Dienst, den du wählst. Bilder nur mit deinem OK, jedes Mal.",
        "Réponses plus rapides et meilleures – mais la question passe par internet vers le service choisi. Images seulement avec ton OK, à chaque fois.",
        "Risposte più veloci e migliori – ma la domanda va via internet al servizio che scegli. Immagini solo con il tuo OK, ogni volta.",
        "Respostas pli sveltas e meglras – ma la dumonda va sur l’internet al servetsch che ti tschernas. Maletgs mo cun tes OK, mintga giada."),
    "OpenAI-compatible": ("OpenAI-kompatibel", "Compatible OpenAI", "Compatibile OpenAI", "Cumpatibel cun OpenAI"),
    "Anthropic Messages": ("Anthropic Messages", "Anthropic Messages", "Anthropic Messages", "Anthropic Messages"),
    "Use the cloud": ("Cloud benutzen", "Utiliser le cloud", "Usa il cloud", "Utilisar il cloud"),
    "Format": ("Format", "Format", "Formato", "Format"),
    "Address of the service (https://…)": ("Adresse des Dienstes (https://…)", "Adresse du service (https://…)", "Indirizzo del servizio (https://…)", "Adressa dal servetsch (https://…)"),
    "Model name (as the service names it)": ("Name des Modells (wie der Dienst es nennt)", "Nom du modèle (comme le service le nomme)", "Nome del modello (come lo chiama il servizio)",
                                             "Num dal model (sco ch’il servetsch al numna)"),
    "Key (API key) - only the administrator, never shown again": ("Schlüssel (API-Key) – nur der Administrator, wird nie mehr angezeigt",
        "Clé (API key) – seulement l’administrateur, jamais réaffichée", "Chiave (API key) – solo l’amministratore, mai più mostrata",
        "Clav (API key) – mo l’administratur, na vegn mai pli mussada"),
    "first the address, the model and the key of the cloud service": ("zuerst Adresse, Modell und Schlüssel des Cloud-Dienstes eintragen",
        "d’abord l’adresse, le modèle et la clé du service cloud", "prima indirizzo, modello e chiave del servizio cloud", "l’emprim l’adressa, il model e la clav dal servetsch da cloud"),
    "only https:// (http:// only inside your own network)": ("nur https:// (http:// nur im eigenen Netz)", "seulement https:// (http:// seulement dans ton réseau)",
                                                             "solo https:// (http:// solo nella tua rete)", "mo https:// (http:// mo en l’agen rait)"),
    "invalid address": ("ungültige Adresse", "adresse invalide", "indirizzo non valido", "adressa nunvalida"),
    "Cloud: key refused - check the key": ("Cloud: Schlüssel abgelehnt – Schlüssel prüfen", "Cloud : clé refusée – vérifie la clé",
                                           "Cloud: chiave rifiutata – controlla la chiave", "Cloud: clav refusada – controllar la clav"),
    "Cloud: not found - check the format or the address": ("Cloud: nicht gefunden – Format oder Adresse prüfen", "Cloud : introuvable – vérifie le format ou l’adresse",
                                                           "Cloud: non trovato – controlla il formato o l’indirizzo", "Cloud: betg chattà – controllar il format u l’adressa"),
    "Cloud: too many requests or credit used up - try again later": ("Cloud: zu viele Anfragen oder Guthaben aufgebraucht – später nochmals versuchen",
        "Cloud : trop de requêtes ou crédit épuisé – réessaie plus tard", "Cloud: troppe richieste o credito esaurito – riprova più tardi",
        "Cloud: memia bleras dumondas u il credit è consumà – empruvar pli tard"),
    "Cloud: the service is disturbed right now - try again later": ("Cloud: der Dienst ist gerade gestört – später nochmals versuchen",
        "Cloud : le service est perturbé en ce moment – réessaie plus tard", "Cloud: il servizio ha problemi in questo momento – riprova più tardi",
        "Cloud: il servetsch è disturbà en quest mument – empruvar pli tard"),
    "Cloud: request refused": ("Cloud: Anfrage abgelehnt", "Cloud : requête refusée", "Cloud: richiesta rifiutata", "Cloud: dumonda refusada"),
    "The address belongs to Anthropic: the format «Anthropic Messages» is set automatically.": (
        "Die Adresse gehört zu Anthropic: das Format «Anthropic Messages» gilt automatisch.",
        "L’adresse appartient à Anthropic : le format « Anthropic Messages » s’applique automatiquement.",
        "L’indirizzo appartiene ad Anthropic: il formato «Anthropic Messages» vale automaticamente.",
        "L’adressa tutga tar Anthropic: il format «Anthropic Messages» vala automaticamain."),
    "the cloud service does not answer:": ("der Cloud-Dienst antwortet nicht:", "le service cloud ne répond pas :", "il servizio cloud non risponde:", "il servetsch da cloud na respunda betg:"),
    "For this Blinki needs the language model on the device (or the cloud). The administrator sets it up here.": (
        "Dafür braucht Blinki das Sprachmodell auf dem Gerät (oder die Cloud). Der Administrator richtet es hier ein.",
        "Pour cela, Blinki a besoin du modèle de langue sur l’appareil (ou du cloud). L’administrateur le configure ici.",
        "Per questo Blinki ha bisogno del modello linguistico sul dispositivo (o del cloud). L’amministratore lo configura qui.",
        "Per quai dovra Blinki il model da lingua sin l’apparat (u il cloud). L’administratur l’endrizza qua."),
    "Tell a campfire story.": ("Erzähl eine Lagerfeuer-Geschichte.", "Raconte une histoire au coin du feu.", "Racconta una storia attorno al fuoco.", "Raquinta ina istorgia al fieu."),
    "What did MoveEye see, and what should I know about these animals?": ("Was hat MoveEye gesehen, und was sollte ich über diese Tiere wissen?",
        "Qu’a vu MoveEye, et que dois-je savoir sur ces animaux ?", "Cosa ha visto MoveEye, e cosa dovrei sapere su questi animali?",
        "Tge ha MoveEye vis, e tge duess jau savair davart quests animals?"),
    "New questions, please.": ("Neue Fragen, bitte.", "De nouvelles questions, s’il te plaît.", "Nuove domande, per favore.", "Novas dumondas, per plaschair."),
    "Sightings": ("Sichtungen", "Observations", "Avvistamenti", "Observaziuns"),
    "Hmm, this story went the wrong way - Blinki tells you another one. Tap 🔥 again!": ("Hm, diese Geschichte ging in die falsche Richtung – Blinki erzählt dir eine andere. Tipp nochmals auf 🔥!",
        "Hum, cette histoire est partie dans la mauvaise direction – Blinki t’en raconte une autre. Touche 🔥 encore !",
        "Hmm, questa storia è andata nella direzione sbagliata – Blinki te ne racconta un’altra. Tocca di nuovo 🔥!",
        "Hm, questa istorgia è ida en la faussa direcziun – Blinki ta raquinta in’autra. Smatga anc ina giada 🔥!"),
    "Blinki listens at the device": ("Blinki hört am Gerät zu", "Blinki écoute sur l’appareil", "Blinki ascolta sul dispositivo", "Blinki taidla sin l’apparat"),
    "2× clapped": ("2× geklatscht", "2 claquements", "2 battiti di mani", "2× battì las mauns"),
    "button": ("Knopf", "bouton", "pulsante", "buttun"),
    "QR card": ("QR-Karte", "carte QR", "scheda QR", "carta QR"),
    "web test": ("Test im Browser", "test dans le navigateur", "prova nel browser", "test en il navigatur"),
    "The microphone of the browser needs a secure connection (https). iPhone: open MoveEye with https://": (
        "Das Mikrofon des Browsers braucht eine sichere Verbindung (https). iPhone: MoveEye mit https:// öffnen",
        "Le micro du navigateur exige une connexion sécurisée (https). iPhone : ouvre MoveEye avec https://",
        "Il microfono del browser richiede una connessione sicura (https). iPhone: apri MoveEye con https://",
        "Il microfon dal navigatur dovra ina colliaziun segira (https). iPhone: avrir MoveEye cun https://"),
    "No access to the microphone.": ("Kein Zugriff aufs Mikrofon.", "Pas d’accès au micro.", "Nessun accesso al microfono.", "Nagin access al microfon."),
    "Hold the button while you speak.": ("Knopf gedrückt halten, während du sprichst.", "Maintiens le bouton pendant que tu parles.",
                                         "Tieni premuto il pulsante mentre parli.", "Tegna smatgà il buttun durant che ti discurras."),
    "Blinki listens to your recording …": ("Blinki hört sich deine Aufnahme an …", "Blinki écoute ton enregistrement …", "Blinki ascolta la tua registrazione …",
                                           "Blinki taidla tia registraziun …"),
    "Speak now - let go to send": ("Jetzt sprechen – loslassen zum Senden", "Parle maintenant – relâche pour envoyer", "Parla ora – rilascia per inviare",
                                   "Discurra ussa – laschar liber per trametter"),
    "Speaking": ("Sprechen", "Parler", "Parlare", "Discurrer"),
    "speech recognition ready": ("Spracherkennung bereit", "reconnaissance vocale prête", "riconoscimento vocale pronto", "renconuschientscha da vusch pronta"),
    "speech recognition missing": ("Spracherkennung fehlt", "reconnaissance vocale absente", "riconoscimento vocale mancante", "renconuschientscha da vusch manca"),
    "Load the speech recognition": ("Spracherkennung laden", "Charger la reconnaissance vocale", "Carica il riconoscimento vocale", "Chargiar la renconuschientscha da vusch"),
    "Set up whisper.cpp": ("whisper.cpp einrichten", "Installer whisper.cpp", "Installa whisper.cpp", "Endrizzar whisper.cpp"),
    "Listen at the device now (test)": ("Jetzt am Gerät zuhören (Test)", "Écouter maintenant sur l’appareil (test)", "Ascolta ora sul dispositivo (prova)",
                                        "Tadlar ussa sin l’apparat (test)"),
    # «already running» of «Listen at the device now (test)» inline instead of a popup (Besitzer 03.12.2026)
    "MoveEye already listens at the device - started by %s (now: %s).": ("MoveEye hört am Gerät schon zu – gestartet durch %s (gerade: %s).",
        "MoveEye écoute déjà sur l’appareil – lancé par %s (en ce moment : %s).", "MoveEye sta già ascoltando sul dispositivo – avviato da %s (ora: %s).",
        "MoveEye taidla gia sin l’apparat – avvià da %s (ussa: %s)."),
    "It stops by itself after a short silence - or stop it here.": ("Es hört nach kurzer Stille von selbst auf – oder hier beenden.",
        "Il s’arrête tout seul après un court silence – ou arrête-le ici.", "Si ferma da solo dopo un breve silenzio – oppure fermalo qui.",
        "El chala sez suenter in curt silenzi – u terminar qua."),
    "the test from this page": ("den Test auf dieser Seite", "le test de cette page", "il test di questa pagina", "il test da questa pagina"),
    "a voice conversation with Claude": ("ein Sprach-Gespräch mit Claude", "une conversation vocale avec Claude", "una conversazione vocale con Claude",
                                         "in discurs a vusch cun Claude"),
    "a conversation with Blinki": ("ein Gespräch mit Blinki", "une conversation avec Blinki", "una conversazione con Blinki", "in discurs cun Blinki"),
    "a QR card": ("eine QR-Karte", "une carte QR", "una carta QR", "ina carta QR"),
    "the button «Acknowledge»": ("die Taste «Quittieren»", "le bouton «Acquitter»", "il tasto «Conferma»", "la tasta «Quittar»"),
    "clapping 2×": ("2× klatschen", "2 claquements", "2 battiti di mani", "2× batter las mauns"),
    "a trigger at the device": ("einen Auslöser am Gerät", "un déclencheur sur l’appareil", "un comando sul dispositivo", "in impuls sin l’apparat"),
    "recognises the words": ("erkennt die Worte", "reconnaît les mots", "riconosce le parole", "renconuscha ils pleds"),
    "thinks about the answer": ("denkt über die Antwort nach", "réfléchit à la réponse", "pensa alla risposta", "pensa a la resposta"),
    "Stop listening": ("Zuhören beenden", "Arrêter l’écoute", "Smetti di ascoltare", "Chalar da tadlar"),
    "nothing is listening": ("gerade hört nichts zu", "rien n’écoute en ce moment", "al momento nulla è in ascolto", "ussa na taidla nagut"),
    "Listening stopped.": ("Zuhören beendet.", "Écoute arrêtée.", "Ascolto interrotto.", "Tadlar terminà."),
    "Blinki listens at the device - speak after the beep.": ("Blinki hört am Gerät zu – nach dem Piepton sprechen.",
        "Blinki écoute sur l’appareil – parle après le bip.", "Blinki ascolta sul dispositivo – parla dopo il bip.",
        "Blinki taidla sin l’apparat – discurrer suenter il bip."),
    "MoveEye can not listen now: %s.": ("MoveEye kann jetzt nicht zuhören: %s.", "MoveEye ne peut pas écouter maintenant : %s.",
                                         "MoveEye non può ascoltare ora: %s.", "MoveEye na po betg tadlar ussa: %s."),
    "an alarm is running": ("ein Alarm läuft", "une alarme est en cours", "è in corso un allarme", "in alarm è en funcziun"),
    "the siren is sounding": ("die Sirene läuft", "la sirène retentit", "la sirena suona", "la sirena tuna"),
    "the wake-up alarm is ringing": ("der Wecker klingelt", "le réveil sonne", "la sveglia suona", "il svegliarin tschintschna"),
    "Morse / radio reception is running": ("Morse- / Funk-Empfang läuft", "la réception morse / radio est en cours", "è in corso la ricezione morse / radio",
                                           "la recepziun morse / radio è en funcziun"),
    "the radio is playing": ("das Radio spielt", "la radio joue", "la radio è accesa", "il radio suna"),
    "no microphone is chosen (settings: microphone)": ("kein Mikrofon gewählt (Einstellungen: Mikrofon)", "aucun microphone choisi (réglages : microphone)",
                                                       "nessun microfono scelto (impostazioni: microfono)", "nagin microfon tschernì (parameters: microfon)"),
    "it was just stopped": ("es wurde gerade beendet", "il vient d’être arrêté", "è appena stato fermato", "el è gist vegnì terminà"),
    "Remove the key": ("Schlüssel entfernen", "Supprimer la clé", "Rimuovi la chiave", "Stizzar la clav"),
    # reading aloud on the phone: iPhone / Safari only plays after a tap (Besitzer 03.12.2026)
    "Listen to the answer": ("Antwort anhören", "Écouter la réponse", "Ascolta la risposta", "Tadlar la resposta"),
    "The phone blocked the sound - tap «Listen to the answer».": ("Das Handy hat den Ton gesperrt – auf «Antwort anhören» tippen.",
        "Le téléphone a bloqué le son – touche «Écouter la réponse».", "Il telefono ha bloccato l’audio – tocca «Ascolta la risposta».",
        "Il telefonin ha bloccà il tun – tutgar «Tadlar la resposta»."),
    "Clapping 2× starts Blinki": ("2× klatschen startet Blinki", "2 claquements lancent Blinki", "2 battiti di mani avviano Blinki", "2× batter las mauns avvia Blinki"),
    "Only when clapping twice does nothing else (clap switch, wake-up alarm stay as they are). Off by default.": (
        "Nur wenn 2× klatschen sonst nichts tut (Klatschschalter und Wecker bleiben, wie sie sind). Ab Werk aus.",
        "Seulement si 2 claquements ne font rien d’autre (interrupteur à claquements et réveil restent inchangés). Désactivé d’origine.",
        "Solo se 2 battiti non fanno nient’altro (interruttore e sveglia restano come sono). Spento di fabbrica.",
        "Mo sche 2× batter las mauns na fa nagut auter (interruptur e svegliarin restan sco ch’els èn). Da fabrica ora."),
    "Long press on «Acknowledge» starts Blinki": ("Langer Druck auf «Quittieren» startet Blinki", "Appui long sur «Acquitter» lance Blinki",
                                                  "Pressione lunga su «Conferma» avvia Blinki", "Smatgar ditg «Quittar» avvia Blinki"),
    "Only when there is nothing to acknowledge - the button acknowledges first as always; the protection button stays as it is. Off by default.": (
        "Nur wenn nichts zu quittieren ist – der Knopf quittiert zuerst wie immer; der Schutz-Knopf bleibt, wie er ist. Ab Werk aus.",
        "Seulement s’il n’y a rien à acquitter – le bouton acquitte d’abord comme toujours ; le bouton de protection reste inchangé. Désactivé d’origine.",
        "Solo se non c’è niente da confermare – il pulsante conferma prima come sempre; il pulsante protezione resta com’è. Spento di fabbrica.",
        "Mo sch’i n’ha nagut da quittar – il buttun quittescha l’emprim sco adina; il buttun da protecziun resta sco ch’el è. Da fabrica ora."),
    "QR card: in the card workshop the command «💬 Blinki listens».": ("QR-Karte: in der Karten-Werkstatt der Befehl «💬 Blinki hört zu».",
        "Carte QR : dans l’atelier des cartes, la commande «💬 Blinki écoute».", "Scheda QR: nel laboratorio delle schede il comando «💬 Blinki ascolta».",
        "Carta QR: en l’ufficina da cartas il cumond «💬 Blinki taidla»."),
    "Card workshop": ("Karten-Werkstatt", "Atelier des cartes", "Laboratorio schede", "Ufficina da cartas"),
    "Never while an alarm, the siren, Morse / radio reception, the radio or the wake-up alarm runs. Recordings are never stored.": (
        "Nie während Alarm, Sirene, Morse- / Funk-Empfang, Radio oder Wecker. Aufnahmen werden nie gespeichert.",
        "Jamais pendant une alarme, la sirène, la réception morse / radio, la radio ou le réveil. Les enregistrements ne sont jamais conservés.",
        "Mai durante allarme, sirena, ricezione Morse / radio, radio o sveglia. Le registrazioni non vengono mai salvate.",
        "Mai durant in alarm, la sirena, la recepziun da morse / radio, il radio u il svegliarin. Las registraziuns na vegnan mai memorisadas."),
    "Cloud speech recognition: model name (empty = only offline)": ("Spracherkennung in der Cloud: Name des Modells (leer = nur offline)",
        "Reconnaissance vocale cloud : nom du modèle (vide = hors ligne seulement)", "Riconoscimento vocale cloud: nome del modello (vuoto = solo offline)",
        "Renconuschientscha da vusch en il cloud: num dal model (vid = mo offline)"),
    "Blinki listens": ("Blinki hört zu", "Blinki écoute", "Blinki ascolta", "Blinki taidla"),
    "Sorry, I did not understand that.": ("Entschuldigung, das habe ich nicht verstanden.", "Désolé, je n’ai pas compris.", "Scusa, non ho capito.",
                                          "Perstgisa, quai n’hai jau betg chapì."),
    "no speech recognition (set it up under Blinki)": ("keine Spracherkennung (unter Blinki einrichten)", "pas de reconnaissance vocale (à configurer sous Blinki)",
                                                       "nessun riconoscimento vocale (da configurare sotto Blinki)", "nagina renconuschientscha da vusch (endrizzar sut Blinki)"),
    "the recording is too long": ("die Aufnahme ist zu lang", "l’enregistrement est trop long", "la registrazione è troppo lunga", "la registraziun è memia lunga"),
    "the recording could not be read": ("die Aufnahme konnte nicht gelesen werden", "l’enregistrement n’a pas pu être lu", "la registrazione non è leggibile",
                                        "la registraziun n’ha betg pudì vegnir legida"),
    "nothing understood": ("nichts verstanden", "rien compris", "niente capito", "nagut chapì"),
    "speech recognition failed": ("Spracherkennung fehlgeschlagen", "échec de la reconnaissance vocale", "riconoscimento vocale non riuscito",
                                  "la renconuschientscha da vusch n’ha betg funcziunà"),
    "nothing heard": ("nichts gehört", "rien entendu", "niente sentito", "nagut udì"),
    "Chat freely": ("Plaudern", "Bavarder", "Chiacchierare", "Discurrer"),
    "Ask Blinki anything - knowledge, ideas, small talk": ("Frag Blinki, was du willst – Wissen, Ideen, Plaudern", "Demande ce que tu veux à Blinki – savoir, idées, bavardage",
                                                           "Chiedi a Blinki quello che vuoi – sapere, idee, chiacchiere", "Dumonda Blinki tut – savida, ideas, discurs"),
    "Ask me anything …": ("Frag mich, was du willst …", "Demande-moi ce que tu veux …", "Chiedimi quello che vuoi …", "Dumonda mai tut quai che ti vuls …"),
    "Why is the sky blue?": ("Warum ist der Himmel blau?", "Pourquoi le ciel est-il bleu ?", "Perché il cielo è blu?", "Pertge è il tschiel blau?"),
    "A game for a rainy day?": ("Ein Spiel für einen Regentag?", "Un jeu pour un jour de pluie ?", "Un gioco per una giornata di pioggia?", "In gieu per in di da plievgia?"),
    "How far away is the moon?": ("Wie weit ist der Mond weg?", "À quelle distance est la Lune ?", "Quanto è lontana la luna?", "Quant lontan è la glina?"),
    "Tell me a joke": ("Erzähl mir einen Witz", "Raconte-moi une blague", "Raccontami una barzelletta", "Raquinta in spass"),
    "Let's chat! Ask me anything - I keep your last questions in mind for a while. I do not know today's news, and I can be wrong.": (
        "Lass uns plaudern! Frag mich, was du willst – deine letzten Fragen merke ich mir eine Weile. Die Nachrichten von heute kenne ich nicht, und ich kann mich irren.",
        "Bavardons ! Demande-moi ce que tu veux – je garde tes dernières questions en tête un moment. Je ne connais pas les nouvelles du jour, et je peux me tromper.",
        "Chiacchieriamo! Chiedimi quello che vuoi – ricordo per un po’ le tue ultime domande. Non conosco le notizie di oggi e posso sbagliare.",
        "Discurrain! Dumonda mai tut – jau ma regord in temp da tias ultimas dumondas. Las novitads dad oz na enconusch jau betg, e jau poss m’enganar."),
    "New conversation": ("Neues Gespräch", "Nouvelle conversation", "Nuova conversazione", "Nov discurs"),
    "Blinki remembers the last %n questions, only in memory - gone after %m min without a question.": (
        "Blinki merkt sich die letzten %n Fragen, nur im Speicher – nach %m Min. ohne Frage ist alles weg.",
        "Blinki retient les %n dernières questions, seulement en mémoire – effacées après %m min sans question.",
        "Blinki ricorda le ultime %n domande, solo in memoria – cancellate dopo %m min senza domande.",
        "Blinki sa regorda da las ultimas %n dumondas, mo en la memoria – davent suenter %m min senza dumonda."),
    "Small offline model - it can be wrong. The cloud gives better answers.": (
        "Kleines Offline-Modell – es kann sich irren. Mit der Cloud sind die Antworten besser.",
        "Petit modèle hors ligne – il peut se tromper. Le cloud donne de meilleures réponses.",
        "Piccolo modello offline – può sbagliare. Con il cloud le risposte sono migliori.",
        "Pitschen model offline – el po sa sbagliar. Il cloud dat meglras respostas."),
    "At the device Blinki answers as": ("Am Gerät antwortet Blinki als", "Sur l’appareil, Blinki répond en mode", "Sul dispositivo Blinki risponde come",
                                        "Sin l’apparat respunda Blinki sco"),
}
hx_register(BKFRAG_TX)
_BKFRAG_DE = {_k: DE.get(_k, _k) for _k in BKFRAG_TX}             # without the data zip: empty (the page is in the zip too)
_BKFRAG_DE.update({k: DE[k] for k in ("More", "Stop", "Cancel", "Copy", "Fix", "done", "No connection to MoveEye.", "set") if DE.get(k)})
MORE_DE.update({k: DE[k] for k in ("Ask Blinki", "Questions about MoveEye, troubleshooting") if DE.get(k)})

# ---- the manual: a section «Blinki fragen» ---------------------------------------------------------------------------------------
_HELP_BKFRAG = {
    "de": ('<section id="blinki" data-icon="💬"><h2>Blinki fragen</h2><ul>'
           '<li><b>Was:</b> Mehr → Übersicht → «💬 Blinki fragen». Blinki beantwortet Fragen zur Bedienung (<b>💬 Frag MoveEye</b>) aus dieser Anleitung und der '
           'Hilfe der Einstellungen; «Öffnen» führt direkt zur passenden Stelle. <b>🔧 Fehlersuche</b> (nur Administrator) liest Selbstdiagnose und Protokoll und '
           'erklärt, was nicht stimmt. Blinki ändert selbst nichts: eine Behebung läuft erst nach deinem OK, und nie schaltet Blinki den Schutz aus.</li>'
           '<li><b>Offline:</b> das Sprachmodell (Qwen 2.5, 1.5 B, Lizenz Apache-2.0, etwa 1 GB) wird auf Knopfdruck einmal geladen und mit fester Prüfsumme geprüft; '
           'der Motor llama.cpp wird einmal aus dem geprüften Quelltext gebaut (15–30 Min.). Danach braucht Blinki kein Internet. Ohne Modell zeigt Blinki die passenden '
           'Stellen der Anleitung.</li>'
           '<li><b>Der Schutz geht vor:</b> bei Alarm, solange MoveEye einer Bewegung folgt und über 80 °C hält Blinki an und schreibt danach weiter. Blinki rechnet mit '
           '2 Kernen und tiefer Priorität; nach 15 Minuten ohne Frage gibt er den Speicher wieder frei. Eine Antwort dauert auf dem Pi 5 etwa 20–40 s (geschätzt).</li>'
           '<li><b>Vorlesen:</b> 🔊 liest eine Antwort mit der Piper-Stimme im Browser vor, 📢 am Lautsprecher des Geräts (Recht «Gegensprechen»).</li>'
           '<li><b>Rechte:</b> Frag MoveEye dürfen alle angemeldeten Benutzer ausser Kindern; Fehlersuche, Modell und Einstellungen nur der Administrator. '
           'Blinki kann sich irren – im Zweifel gilt die Anleitung. Pi-Fenster: Mehr → «💬 Blinki fragen».</li>'
           '<li><b>Mehr Arten:</b> <b>🔥 Lagerfeuer-Geschichten</b> (für Kinder oder Erwachsene, auf Wunsch an einem Ort deines Platzes; Kinder-Benutzer hören nur die Kinder-Fassung), <b>🦌 Naturführer</b> (erklärt die Tiere, die MoveEye in den letzten 7 Tagen gesehen hat) und <b>🎤 Quizmaster</b> (neue Fragen; geprüfte Fragen kommen mit «In die Spielecke» ins Quiz).</li><li><b>💬 Plaudern:</b> frag Blinki, was du willst – nicht nur zu MoveEye, getippt oder gesprochen. Kurze, freundliche Antworten, familientauglich (Kinder ab 10 lesen mit); keine Nachrichten von heute, keine Arzt-, Rechts- oder Geldberatung, nie eine Anleitung, Schutz, Alarm oder Kamera auszuschalten. Das kleine Offline-Modell kann sich irren – mit der Cloud sind die Antworten besser. Blinki merkt sich die letzten 4 Fragen nur im Speicher; nach 15 Minuten ohne Frage oder mit «🆕 Neues Gespräch» ist alles weg. Am Gerät wählt der Administrator, ob der Auslöser «Frag MoveEye» oder «Plaudern» fragt (ab Werk «Plaudern»).</li><li><b>Cloud</b> (Administrator, Blinki einstellen): Format «OpenAI-kompatibel» oder «Anthropic Messages» (bei der Adresse https://api.anthropic.com gilt automatisch «Anthropic Messages»), Adresse, Modell und Schlüssel. Meldet der Dienst einen Fehler, sagt Blinki, was zu prüfen ist (Schlüssel, Format / Adresse, Guthaben). Der Schlüssel wird nie mehr angezeigt, steht nie im Protokoll und im Diagnose-Paket nur als «***». Die Frage geht dann übers Internet an diesen Dienst; ein Kamerabild nur im Naturführer und nur mit deinem OK, jedes Mal. Ohne Netz antwortet Blinki offline, wenn das Modell da ist.</li>'
           '<li><b>Sprechen:</b> 🎙 auf dem Handy gedrückt halten, sprechen, loslassen – die Antwort kommt als Text und Stimme (iPhone: nur über https://). Am Gerät hört Blinki nur nach einem Auslöser einen Satz lang zu: QR-Karte «💬 Blinki hört zu», und – nur wenn der Administrator es einschaltet, ab Werk aus – 2× klatschen (nur wenn 2× klatschen sonst nichts tut) oder die Taste «Alarm quittieren» lange drücken, wenn nichts zu quittieren ist. Nie während Alarm, Sirene, Morse-/Funk-Empfang, Radio oder Wecker. Spracherkennung offline mit whisper.cpp (Modell «tiny», 74 MB, feste Prüfsumme); Aufnahmen werden nie gespeichert.</li>'
           '</ul></section>\n'),
    "en": ('<section id="blinki" data-icon="💬"><h2>Ask Blinki</h2><ul>'
           '<li><b>What:</b> More → Overview → «💬 Ask Blinki». Blinki answers questions about using MoveEye (<b>💬 Ask MoveEye</b>) from this manual and the help of the '
           'settings; «Open» goes straight to the right place. <b>🔧 Troubleshooting</b> (administrator only) reads the self-check and the log and explains what is wrong. '
           'Blinki changes nothing by itself: a fix only runs after your OK, and Blinki never switches the protection off.</li>'
           '<li><b>Offline:</b> the language model (Qwen 2.5, 1.5 B, licence Apache-2.0, about 1 GB) is loaded once on request and checked with a fixed checksum; the engine '
           'llama.cpp is built once from the checked source (15–30 min). After that Blinki needs no internet. Without the model Blinki shows the matching places of the manual.</li>'
           '<li><b>The protection goes first:</b> at an alarm, while MoveEye follows a movement and over 80 °C Blinki pauses and writes on afterwards. Blinki uses 2 cores with low '
           'priority and frees the memory after 15 minutes without a question. An answer takes about 20–40 s on the Pi 5 (estimated).</li>'
           '<li><b>Read aloud:</b> 🔊 reads an answer with the Piper voice in the browser, 📢 on the loudspeaker of the device (right «talk»).</li>'
           '<li><b>Rights:</b> every logged-in user except children may ask; troubleshooting, model and settings only the administrator. Blinki can be wrong – the manual counts. '
           'Pi window: More → «💬 Ask Blinki».</li>'
           '<li><b>More modes:</b> <b>🔥 Campfire stories</b> (for children or adults, if you like at a place of your site; child users only hear the children’s version), <b>🦌 Nature guide</b> (explains the animals MoveEye saw in the last 7 days) and <b>🎤 Quizmaster</b> (new questions; checked ones go into the quiz with «Into the game corner»).</li><li><b>💬 Chat freely:</b> ask Blinki anything – not only about MoveEye, typed or spoken. Short, friendly answers, family-friendly (children from 10 read along); no news of today, no medical, legal or financial advice, never instructions to switch the protection, the alarm or the camera off. The small offline model can be wrong – the cloud gives better answers. Blinki remembers the last 4 questions only in memory; after 15 minutes without a question or with «🆕 New conversation» everything is gone. At the device the administrator chooses whether the trigger asks «Ask MoveEye» or «Chat freely» (by default «Chat freely»).</li><li><b>Cloud</b> (administrator, Blinki settings): format «OpenAI-compatible» or «Anthropic Messages» (with the address https://api.anthropic.com «Anthropic Messages» applies automatically), address, model and key. When the service reports an error, Blinki says what to check (key, format / address, credit). The key is never shown again, never in the log and only «***» in the diagnosis package. The question then goes over the internet to this service; a camera picture only in the nature guide and only with your OK, each time. Without network Blinki answers offline when the model is there.</li>'
           '<li><b>Speaking:</b> hold 🎙 on the phone, speak, let go – the answer comes as text and voice (iPhone: only over https://). At the device Blinki only listens for one sentence after a trigger: the QR card «💬 Blinki listens», and – only when the administrator switches it on, off by default – clapping twice (only when it does nothing else) or a long press on «Acknowledge» when there is nothing to acknowledge. Never during an alarm, the siren, Morse / radio reception, the radio or the wake-up alarm. Recognition offline with whisper.cpp (model «tiny», 74 MB, fixed checksum); recordings are never stored.</li>'
           '</ul></section>\n'),
    "fr": ('<section id="blinki" data-icon="💬"><h2>Demander à Blinki</h2><ul>'
           '<li>Plus → Vue d’ensemble → «💬 Demander à Blinki» : Blinki répond aux questions d’utilisation à partir de ce mode d’emploi ; «Ouvrir» mène au bon endroit. '
           '«🔧 Dépannage» (administrateur) lit l’autodiagnostic et le journal. Blinki ne change rien lui-même : une correction ne se fait qu’après ton OK, jamais la protection n’est coupée.</li>'
           '<li>Hors ligne : le modèle (Qwen 2.5, 1.5 B, Apache-2.0, env. 1 Go) est chargé une fois et vérifié par une somme de contrôle fixe ; le moteur llama.cpp est construit une fois. '
           'Sans modèle, Blinki montre les passages du mode d’emploi.</li>'
           '<li>La protection passe avant : en cas d’alarme, de mouvement suivi ou au-dessus de 80 °C, Blinki fait une pause.</li>'
           '<li>💬 Bavarder : demande ce que tu veux, tapé ou parlé ; réponses courtes et adaptées aux familles, pas d’actualités ; le petit modèle hors ligne peut se tromper. Les 4 dernières questions restent seulement en mémoire (effacées après 15 min ou avec «Nouvelle conversation»).</li>'
           '<li>Aussi : 🔥 histoires au coin du feu, 🦌 guide nature, 🎤 maître du quiz ; cloud (OpenAI-compatible / Anthropic Messages, clé jamais affichée) ; 🎙 parler (iPhone : https://). Sur l’appareil, Blinki n’écoute qu’après un déclencheur (carte QR ; claquements et bouton désactivés d’origine), jamais pendant une alarme.</li></ul></section>\n'),
    "it": ('<section id="blinki" data-icon="💬"><h2>Chiedi a Blinki</h2><ul>'
           '<li>Altro → Panoramica → «💬 Chiedi a Blinki»: Blinki risponde alle domande sull’uso partendo da queste istruzioni; «Apri» porta al punto giusto. '
           '«🔧 Ricerca guasti» (amministratore) legge l’autodiagnosi e il registro. Blinki non cambia niente da solo: una correzione parte solo dopo il tuo OK, mai spegne la protezione.</li>'
           '<li>Offline: il modello (Qwen 2.5, 1.5 B, Apache-2.0, circa 1 GB) viene caricato una volta e verificato con una checksum fissa; il motore llama.cpp viene costruito una volta. '
           'Senza modello Blinki mostra i passaggi delle istruzioni.</li>'
           '<li>La protezione ha la precedenza: con un allarme, un movimento seguito o sopra 80 °C Blinki si ferma.</li>'
           '<li>💬 Chiacchierare: chiedi quello che vuoi, scritto o parlato; risposte brevi e adatte alle famiglie, niente notizie di oggi; il piccolo modello offline può sbagliare. Le ultime 4 domande restano solo in memoria (cancellate dopo 15 min o con «Nuova conversazione»).</li>'
           '<li>Inoltre: 🔥 storie attorno al fuoco, 🦌 guida natura, 🎤 quizmaster; cloud (OpenAI-compatibile / Anthropic Messages, chiave mai mostrata); 🎙 parlare (iPhone: https://). Sul dispositivo Blinki ascolta solo dopo un comando (scheda QR; battiti e pulsante spenti di fabbrica), mai durante un allarme.</li></ul></section>\n'),
    "rm": ('<section id="blinki" data-icon="💬"><h2>Dumandar Blinki</h2><ul>'
           '<li>Dapli → Survista → «💬 Dumandar Blinki»: Blinki respunda a dumondas davart il manaschi ord questa instrucziun; «Avrir» maina al dretg lieu. '
           '«🔧 Tschertga da sbagls» (administratur) legia l’autodiagnosa ed il protocol. Blinki na mida nagut sez: ina correctura cumenza pir suenter tes OK, mai na stizza el la protecziun.</li>'
           '<li>Offline: il model (Qwen 2.5, 1.5 B, Apache-2.0, circa 1 GB) vegn chargià ina giada e controllà cun ina summa da controlla fixa; il motor llama.cpp vegn construì ina giada. '
           'Senza model mussa Blinki ils lieus da l’instrucziun.</li>'
           '<li>La protecziun ha la precedenza: tar in alarm, in moviment suandà u sur 80 °C fa Blinki pausa.</li>'
           '<li>💬 Discurrer: dumonda tut quai che ti vuls, tippà u discurrì; respostas curtas e adattadas per famiglias, naginas novitads dad oz; il pitschen model offline po sa sbagliar. Las ultimas 4 dumondas restan mo en la memoria (davent suenter 15 min u cun «Nov discurs»).</li>'
           '<li>Ultra da quai: 🔥 istorgias al fieu, 🦌 guid da la natira, 🎤 quizmaster; cloud (OpenAI-cumpatibel / Anthropic Messages, la clav na vegn mai mussada); 🎙 discurrer (iPhone: https://). Sin l’apparat taidla Blinki mo suenter in signal (carta QR; batter las mauns e buttun da fabrica ora), mai durant in alarm.</li></ul></section>\n'),
}


def _help_bkfrag(doc, lang):
    if 'id="blinki"' in doc or not _HELP_BKFRAG.get(lang):
        return doc
    i = doc.find('<section id="tips"')
    return doc[:i] + _HELP_BKFRAG[lang] + doc[i:] if i >= 0 else doc


_hp_en_bkfrag = HELP_PAGE.find('<div lang="en">') if isinstance(HELP_PAGE, str) else -1
if _hp_en_bkfrag > 0:
    HELP_PAGE = _help_bkfrag(HELP_PAGE[:_hp_en_bkfrag], "de") + _help_bkfrag(HELP_PAGE[_hp_en_bkfrag:], "en")
for _L in ("fr", "it", "rm"):
    if isinstance(HELP_X, dict) and HELP_X.get(_L):
        HELP_X[_L] = _help_bkfrag(HELP_X[_L], _L)


# ---- self-test (no network, no process) -------------------------------------------------------------------------------------------
def bkfrag_selftest():
    m = BLINKI_MODELS[BLINKI_MODEL_DEFAULT]
    assert blinki_pinned(BLINKI_MODEL_DEFAULT) and m["size"] > 9e8 and "Apache-2.0" in m["licence"], "the model: pinned revision, size, checksum, licence"
    assert re.fullmatch(r"[0-9a-f]{40}", BLINKI_LLAMA["commit"]) and blinki_model_url(BLINKI_MODEL_DEFAULT).startswith("https://huggingface.co/Qwen/")
    assert blinki_words("Wie laut ist die Sirene?") == ["laut", "siren"], blinki_words("Wie laut ist die Sirene?")
    hits = blinki_search("Wie laut ist die Sirene?", "de", 3)
    assert hits and all(h["href"].startswith("/") for h in hits), "the search finds something with an address in MoveEye"
    assert blinki_search("", "de") == [] and blinki_pieces("Eins. Zwei **fett**! " + "x" * 400)[0] == "Eins. Zwei fett!" and all(len(x) <= 180 for x in blinki_pieces("y " * 400)), "pieces for the voice"
    assert not blinki_mode_ok("fehler", "family") and blinki_mode_ok("frag", "view") and not blinki_mode_ok("frag", "kid") and blinki_mode_ok("fehler", "admin")
    assert role_allows("view", "/api/ki/ask", "POST", {"mode": "frag"}) and not role_allows("family", "/api/ki/ask", "POST", {"mode": "fehler"})
    assert not role_allows("family", "/api/ki/model", "POST", {"action": "load"}) and not role_allows("family", "/api/ki/set", "POST", {})
    assert not role_allows("view", "/api/ki/say", "POST", {"where": "pi"}) and role_allows("family", "/api/ki/say", "POST", {"where": "pi"})
    assert role_allows("view", "/blinki", "GET", {}) and role_allows("view", "/api/ki/job/0123456789ab", "GET", {})
    assert blinki_fix("X", False)[0] is False and blinki_fix("X", "true")[0] is False, "a fix only with the OK (True)"
    assert all(BLINKI_FIX_DENY.search(a) for a in ("protect_off", "disarm", "schutz_aus", "alarm_off")), "never the protection off"
    assert blinki_piece({"choices": [{"delta": {"content": "Hi"}}]}) == "Hi" and blinki_piece({"type": "content_block_delta", "delta": {"text": "Yo"}}) == "Yo"
    assert all(DE.get(k) and all(TRX[L].get(k) for L in ("fr", "it", "rm")) for k in BKFRAG_TX), "texts in 5 languages"
    assert blinki_mode_ok("plaudern", "view") and not blinki_mode_ok("plaudern", "kid") and "plaudern" in BLINKI_EXTRA_MODES, "💬 Plaudern: rights"
    for k_ in range(6):
        blinki_chat_add("selftest", "q%d" % k_, "a")
    assert [x[0] for x in blinki_chat_turns("selftest")] == ["q2", "q3", "q4", "q5"] and blinki_chat_forget("selftest") == 1 and not blinki_chat_turns("selftest"), "chat history"
    assert all(x in BLINKI_CHAT_RULES for x in ("at most 8 sentences", "children from 10", "current events", "protection", "Health, law and money")), "chat rules"
    return "pins, search, rights, fix only with OK, stream pieces, texts, chat"


SELFTEST_EXTRA.append(("Blinki fragen: pins, search, rights (639zzzzk)", bkfrag_selftest))
