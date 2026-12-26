#@ MoveEye – Teil 602: Übersetzungen der Alarm-Extras (Teil 066 / 571, 2.98.13). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: programm, push, web
#@ Einstieg: _HX_ALARM (über hx_register (560): Deutsch + TRX fr / it / rm) – Texte der Alarm-Extras (066 / 571)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: i18n_selftest
#@ Entscheide: –
_HX_ALARM = {
    # settings
    'Buttons in the push message: False alarm · Siren · Off (needs the address of this page for links)': (
        'Knöpfe in der Push-Nachricht: Fehlalarm · Sirene · Aus (braucht die Adresse dieser Seite für Links)',
        'Boutons dans la notification : Fausse alarme · Sirène · Arrêt (il faut l’adresse de cette page pour les liens)',
        'Pulsanti nella notifica: Falso allarme · Sirena · Spento (serve l’indirizzo di questa pagina per i link)',
        'Buttuns en l’avis push: Fals alarm · Sirena · Ora (basegna l’adressa da questa pagina per colliaziuns)'),
    'Double confirmation: a person alarm only when the AI and the thermal camera agree or the AI sees the person twice in a row (otherwise only a pre-alarm)': (
        'Doppelte Bestätigung: ein Personen-Alarm erst, wenn KI und Wärmebild übereinstimmen oder die KI die Person zweimal nacheinander sieht (sonst nur Voralarm)',
        'Double confirmation : alarme personne seulement si l’IA et la caméra thermique sont d’accord ou si l’IA voit la personne deux fois de suite (sinon seulement pré-alarme)',
        'Doppia conferma: allarme persona solo se l’IA e la termocamera concordano o se l’IA vede la persona due volte di seguito (altrimenti solo preallarme)',
        'Confirmaziun dubla: in alarm da persuna pir, sche la IA e la camera termica èn d’accord u sche la IA vesa la persuna duas giadas en ina (uschiglio mo pre-alarm)'),
    'Announcement when arming: the loudspeaker says battery, Wi-Fi and camera - or what is missing': (
        'Ansage beim Einschalten: der Lautsprecher sagt Akku, WLAN und Kamera – oder was fehlt',
        'Annonce à l’activation : le haut-parleur dit batterie, Wi-Fi et caméra – ou ce qui manque',
        'Annuncio all’attivazione: l’altoparlante dice batteria, Wi-Fi e telecamera – o cosa manca',
        'Annunzia cun envidar: il autpledader di accu, WLAN e camera – u tge che manca'),
    '«Is it you?»: when my phone comes back, person alarms wait and a push message asks (button Off)': (
        '«Bist du\'s?»: kommt mein Handy zurück, warten Personen-Alarme und eine Push-Nachricht fragt (Knopf Aus)',
        '«C’est toi ?» : quand mon téléphone revient, les alarmes personne attendent et une notification demande (bouton Arrêt)',
        '«Sei tu?»: quando il mio telefono torna, gli allarmi persona aspettano e una notifica chiede (pulsante Spento)',
        '«Es ti quai?»: cur che mes telefonin returna, spetgan ils alarms da persuna ed in avis push dumonda (buttun Ora)'),
    'Morning push short: one sentence and a picture strip of the night': (
        'Morgen-Push kurz: ein Satz und ein Bildstreifen der Nacht',
        'Notification du matin courte : une phrase et une bande de photos de la nuit',
        'Notifica del mattino breve: una frase e una striscia di foto della notte',
        'Avis da la damaun curt: ina frasa ed ina strivla da fotografias da la notg'),
    '«Is it you?»: person alarms wait (s)': ('«Bist du\'s?»: Personen-Alarme warten (s)', '«C’est toi ?» : les alarmes personne attendent (s)',
                                             '«Sei tu?»: gli allarmi persona aspettano (s)', '«Es ti quai?»: ils alarms da persuna spetgan (s)'),
    # push buttons
    'False alarm': ('Fehlalarm', 'Fausse alarme', 'Falso allarme', 'Fals alarm'),
    'Siren': ('Sirene', 'Sirène', 'Sirena', 'Sirena'),
    'Off': ('Aus', 'Arrêt', 'Spento', 'Ora'),
    'Thanks - marked as false alarm, MoveEye learns from it.': ('Danke – als Fehlalarm markiert, MoveEye lernt daraus.',
        'Merci – marqué comme fausse alarme, MoveEye en tient compte.', 'Grazie – segnato come falso allarme, MoveEye impara.',
        'Grazia – marcà sco fals alarm, MoveEye emprenda da quai.'),
    'Thanks - noted as false alarm.': ('Danke – als Fehlalarm notiert.', 'Merci – noté comme fausse alarme.', 'Grazie – annotato come falso allarme.',
                                       'Grazia – notà sco fals alarm.'),
    'No loudspeaker chosen': ('Kein Lautsprecher gewählt', 'Aucun haut-parleur choisi', 'Nessun altoparlante scelto', 'Nagin autpledader tschernì'),
    'Siren on': ('Sirene ein', 'Sirène en marche', 'Sirena accesa', 'Sirena en'),
    'Protection off': ('Schutz aus', 'Protection désactivée', 'Protezione spenta', 'Protecziun ora'),
    'This button is no longer valid.': ('Dieser Knopf gilt nicht mehr.', 'Ce bouton n’est plus valable.', 'Questo pulsante non è più valido.',
                                        'Quest buttun na vala betg pli.'),
    'This button was already used.': ('Dieser Knopf wurde schon gedrückt.', 'Ce bouton a déjà été utilisé.', 'Questo pulsante è già stato usato.',
                                      'Quest buttun è gia vegnì smatgà.'),
    'Tap to confirm.': ('Zum Bestätigen tippen.', 'Touche pour confirmer.', 'Tocca per confermare.', 'Tutga per confermar.'),
    'not found': ('nicht gefunden', 'introuvable', 'non trovato', 'betg chattà'),
    'unknown answer': ('unbekannte Antwort', 'réponse inconnue', 'risposta sconosciuta', 'resposta nunenconuschenta'),
    # «Was war das?»
    'What was it?': ('Was war das?', 'Qu’est-ce que c’était ?', 'Che cos’era?', 'Tge era quai?'),
    'Person': ('Person', 'Personne', 'Persona', 'Persuna'),
    'Animal': ('Tier', 'Animal', 'Animale', 'Animal'),
    'Nothing': ('Nichts', 'Rien', 'Niente', 'Nagut'),
    'Thanks - MoveEye learns from it.': ('Danke – MoveEye lernt daraus.', 'Merci – MoveEye en tient compte.', 'Grazie – MoveEye impara.',
                                         'Grazia – MoveEye emprenda da quai.'),
    'Your answer': ('Deine Antwort', 'Ta réponse', 'La tua risposta', 'Tia resposta'),
    'Alarm': ('Alarm', 'Alarme', 'Allarme', 'Alarm'),
    'simulation': ('Simulation', 'simulation', 'simulazione', 'simulaziun'),
    'Zoomed box - tap for large': ('Rahmen vergrössert – antippen für gross', 'Cadre agrandi – touche pour l’afficher en grand',
                                   'Riquadro ingrandito – tocca per vederlo grande', 'Rom engrondì – tutga per vesair grond'),
    'Answers are kept as training pictures (picture + boxes); «Nothing» counts as a false alarm.': (
        'Die Antworten werden als Trainingsbilder gespeichert (Bild + Rahmen); «Nichts» zählt als Fehlalarm.',
        'Les réponses sont gardées comme images d’entraînement (image + cadres) ; «Rien» compte comme fausse alarme.',
        'Le risposte vengono salvate come immagini di addestramento (immagine + riquadri); «Niente» conta come falso allarme.',
        'Las respostas vegnan memorisadas sco maletgs da trenament (maletg + rom); «Nagut» quinta sco fals alarm.'),
    # battery forecast
    'Battery {pct} % · on mains power': ('Akku {pct} % · am Strom', 'Batterie {pct} % · sur secteur', 'Batteria {pct} % · alla rete', 'Accu {pct} % · vi da la current'),
    'still calculating …': ('rechnet noch …', 'calcul en cours …', 'sto ancora calcolando …', 'quinta anc …'),
    'Battery {pct} %': ('Akku {pct} %', 'Batterie {pct} %', 'Batteria {pct} %', 'Accu {pct} %'),
    'Battery lasts {d} days at {level}': ('Akku reicht {d} Tage bei {level}', 'La batterie tient {d} jours en {level}',
                                          'La batteria dura {d} giorni in {level}', 'L’accu tegna {d} dis cun {level}'),
    'Battery lasts until {t} at {level}': ('Akku reicht bis {t} bei {level}', 'La batterie tient jusqu’à {t} en {level}',
                                           'La batteria dura fino alle {t} in {level}', 'L’accu tegna fin {t} cun {level}'),
    'tomorrow': ('morgen', 'demain', 'domani', 'damaun'),
    'sunrise {t}': ('Sonnenaufgang {t}', 'lever du soleil {t}', 'alba {t}', 'levada dal sulegl {t}'),
    'Tip: switch on power saving (Settings → Device & battery) - it lasts longer.': (
        'Tipp: Stromsparen einschalten (Einstellungen → Gerät & Akku) – dann reicht er länger.',
        'Astuce : active l’économie d’énergie (Réglages → Appareil et batterie) – elle tient plus longtemps.',
        'Consiglio: attiva il risparmio energetico (Impostazioni → Dispositivo e batteria) – dura di più.',
        'Tip: envidar spargnar current (Parameters → Provediment da current) – lura tegna el pli ditg.'),
    # announcement
    'battery {pct} percent': ('Akku {pct} Prozent', 'batterie {pct} pour cent', 'batteria {pct} per cento', 'accu {pct} pertschient'),
    'the battery does not last the night': ('der Akku reicht nicht für die Nacht', 'la batterie ne tiendra pas la nuit', 'la batteria non basta per la notte',
                                            'l’accu na tanscha betg per la notg'),
    'own Wi-Fi on': ('eigenes WLAN an', 'Wi-Fi propre allumé', 'Wi-Fi proprio acceso', 'agen WLAN en'),
    'Wi-Fi weak': ('WLAN schwach', 'Wi-Fi faible', 'Wi-Fi debole', 'WLAN flaivel'),
    'Wi-Fi good': ('WLAN gut', 'Wi-Fi bon', 'Wi-Fi buono', 'WLAN bun'),
    'no Wi-Fi': ('kein WLAN', 'pas de Wi-Fi', 'nessun Wi-Fi', 'nagin WLAN'),
    'no internet': ('kein Internet', 'pas d’internet', 'nessun internet', 'nagin internet'),
    'the camera has no picture': ('die Kamera hat kein Bild', 'la caméra n’a pas d’image', 'la telecamera non ha immagine', 'la camera n’ha nagin maletg'),
    'the lens is blurred': ('die Linse ist trüb', 'l’objectif est flou', 'l’obiettivo è appannato', 'la lentilla è tschorventada'),
    'camera clear': ('Kamera frei', 'caméra dégagée', 'telecamera libera', 'camera libra'),
    'push messages are not set up': ('Push-Nachrichten sind nicht eingerichtet', 'les notifications ne sont pas configurées',
                                     'le notifiche non sono configurate', 'ils avis push n’èn betg installads'),
    'not ok': ('nicht in Ordnung', 'pas en ordre', 'non a posto', 'betg en urden'),
    'Attention': ('Achtung', 'Attention', 'Attenzione', 'Attenziun'),
    # «Bist du's?»
    'Is it you?': ('Bist du\'s?', 'C’est toi ?', 'Sei tu?', 'Es ti quai?'),
    'Your phone is back. Person alarms wait {s} s. Not you? Do nothing - the alarm comes.': (
        'Dein Handy ist zurück. Personen-Alarme warten {s} s. Nicht du? Nichts tun – der Alarm kommt.',
        'Ton téléphone est de retour. Les alarmes personne attendent {s} s. Pas toi ? Ne fais rien – l’alarme viendra.',
        'Il tuo telefono è tornato. Gli allarmi persona aspettano {s} s. Non sei tu? Non fare nulla – l’allarme arriva.',
        'Tes telefonin è enavos. Ils alarms da persuna spetgan {s} s. Betg ti? Far nagut – l’alarm vegn.'),
    # morning push
    'Night': ('Nacht', 'Nuit', 'Notte', 'Notg'),
    '{n} animals': ('{n} Tiere', '{n} animaux', '{n} animali', '{n} animals'),
    '{n} animal': ('{n} Tier', '{n} animal', '{n} animale', '{n} animal'),
    '{n} persons': ('{n} Personen', '{n} personnes', '{n} persone', '{n} persunas'),
    '{n} person': ('{n} Person', '{n} personne', '{n} persona', '{n} persuna'),
    'battery {pct} %': ('Akku {pct} %', 'batterie {pct} %', 'batteria {pct} %', 'accu {pct} %'),
    # zones by kind
    'Zones: applies to': ('Zonen: gilt für', 'Zones : s’applique à', 'Zone: vale per', 'Zonas: vala per'),
    'everything': ('alles', 'tout', 'tutto', 'tut'),
    'persons only': ('nur Personen', 'personnes seulement', 'solo persone', 'mo persunas'),
    'animals only': ('nur Tiere', 'animaux seulement', 'solo animali', 'mo animals'),
    'Applies to: everything': ('Gilt für: alles', 'S’applique à : tout', 'Vale per: tutto', 'Vala per: tut'),
    'Applies to: persons only': ('Gilt für: nur Personen', 'S’applique à : personnes seulement', 'Vale per: solo persone', 'Vala per: mo persunas'),
    'Applies to: animals only': ('Gilt für: nur Tiere', 'S’applique à : animaux seulement', 'Vale per: solo animali', 'Vala per: mo animals'),
    'z-kinds': ('Eine Ignorier- oder Nur-hier-Zone kann nur für Personen oder nur für Tiere gelten – für die anderen gibt es sie dann nicht (z. B. Weg: Personen ignorieren, Tiere melden).',
                'Une zone ignorée ou «seulement ici» peut ne valoir que pour les personnes ou que pour les animaux – pour les autres elle n’existe pas (p. ex. chemin : ignorer les personnes, signaler les animaux).',
                'Una zona da ignorare o «solo qui» può valere solo per le persone o solo per gli animali – per gli altri non esiste (p. es. sentiero: ignorare le persone, segnalare gli animali).',
                'Ina zona d’ignorar u «mo qua» po valair mo per persunas u mo per animals – per ils auters n’exista ella betg (p.ex. senda: ignorar persunas, annunziar animals).'),
    'Ignore zone': ('Ignorier-Zone', 'Zone ignorée', 'Zona da ignorare', 'Zona d’ignorar'),
    'Only-here zone': ('Nur-hier-Zone', 'Zone «seulement ici»', 'Zona «solo qui»', 'Zona «mo qua»'),
    'no zones': ('keine Zonen', 'aucune zone', 'nessuna zona', 'naginas zonas'),
}
hx_register(_HX_ALARM)
