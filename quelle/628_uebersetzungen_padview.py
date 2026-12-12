#@ MoveEye – Teil 628: Übersetzungen der «Controller-Ansicht» der Live-Seite (538). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: hardware, programm, web
#@ Einstieg: _HX_padview (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (/*PVDE*/ = deutsche Texte)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: i18n_selftest
#@ Entscheide: –
_HX_padview = {
    'Controller view': ('Controller-Ansicht', 'Vue manette', 'Vista controller', 'Vista controller'),
    'Open the controller view': ('Controller-Ansicht öffnen', 'Ouvrir la vue manette', 'Aprire la vista controller', 'Avrir la vista controller'),
    'Open the controller view?': ('Controller-Ansicht öffnen?', 'Ouvrir la vue manette ?', 'Aprire la vista controller?', 'Avrir la vista controller?'),
    'Controller view (phone / tablet, game controller)': ('Controller-Ansicht (Handy / Tablet, Game-Controller)', 'Vue manette (téléphone / tablette, manette de jeu)',
                                                          'Vista controller (telefono / tablet, controller di gioco)', 'Vista controller (telefonin / tablet, controller da gieu)'),
    'Full screen for phone and tablet: live picture and simulator, steered with a game controller or the fingers.': (
        'Vollbild für Handy und Tablet: Live-Bild und Simulator, gesteuert mit einem Game-Controller oder den Fingern.',
        'Plein écran pour téléphone et tablette : image en direct et simulateur, pilotés avec une manette ou les doigts.',
        'Schermo intero per telefono e tablet: immagine live e simulatore, comandati con un controller o con le dita.',
        'Visur cumplet per telefonin e tablet: maletg live e simulatur, manischads cun in controller u cun ils dets.'),
    'Ask again when a controller connects': ('Wieder fragen, wenn ein Controller verbunden wird', 'Redemander quand une manette se connecte',
                                             'Chiedere di nuovo quando si collega un controller', 'Puspè dumandar cura ch’in controller vegn collià'),
    'Controller connected': ('Controller verbunden', 'Manette connectée', 'Controller collegato', 'Controller collià'),
    'Open': ('Öffnen', 'Ouvrir', 'Apri', 'Avrir'),
    'Not now': ('Jetzt nicht', 'Pas maintenant', 'Non ora', 'Betg ussa'),
    "Don't ask again": ('Nicht mehr fragen', 'Ne plus demander', 'Non chiedere più', 'Betg pli dumandar'),
    'The controller view stays in «View» (◫) and the 🎮 on the picture': ('Die Controller-Ansicht bleibt unter «Ansicht» (◫) und beim 🎮 im Bild',
        'La vue manette reste dans « Affichage » (◫) et sous 🎮 sur l’image', 'La vista controller resta in «Vista» (◫) e nel 🎮 sull’immagine',
        'La vista controller resta sut «Vista» (◫) e tar il 🎮 en il maletg'),
    'More buttons': ('Weitere Knöpfe', 'Autres boutons', 'Altri pulsanti', 'Ulteriurs buttuns'),
    'Head to the middle': ('Kopf in die Mitte', 'Tête au milieu', 'Testa al centro', 'Chau en il center'),
    'Mover': ('Mover', 'Mover', 'Mover', 'Mover'),
    'The mover in the simulator on / off': ('Mover im Simulator ein / aus', 'Mover dans le simulateur oui / non', 'Mover nel simulatore acceso / spento', 'Mover en il simulatur en / ora'),
    'Swap': ('Tauschen', 'Échanger', 'Scambia', 'Barattar'),
    'Swap the pictures (long tap on a picture, Select)': ('Bilder tauschen (lange auf ein Bild tippen, Select)', 'Échanger les images (appui long sur une image, Select)',
                                                          'Scambiare le immagini (tocco lungo su un’immagine, Select)', 'Barattar ils maletgs (tutgar ditg in maletg, Select)'),
    'Pictures swapped': ('Bilder getauscht', 'Images échangées', 'Immagini scambiate', 'Maletgs barattads'),
    'Help': ('Hilfe', 'Aide', 'Aiuto', 'Agid'),
    'Controller and gestures': ('Controller und Gesten', 'Manette et gestes', 'Controller e gesti', 'Controller e gests'),
    'Exit': ('Beenden', 'Quitter', 'Esci', 'Terminar'),
    'Leave the controller view': ('Controller-Ansicht verlassen', 'Quitter la vue manette', 'Uscire dalla vista controller', 'Bandunar la vista controller'),
    'Tap here to close. Stored on this device only.': ('Hier tippen zum Schliessen. Nur auf diesem Gerät gespeichert.', 'Toucher ici pour fermer. Enregistré seulement sur cet appareil.',
                                                       'Tocca qui per chiudere. Salvato solo su questo dispositivo.', 'Tutgar qua per serrar. Memorisà mo sin quest apparat.'),
    'Right stick: drive the mover (up = forward, sideways = steer) - the view follows behind it': (
        'Rechter Stick: Mover fahren (hoch = vorwärts, seitlich = lenken) – die Ansicht fährt hinterher',
        'Stick droit : conduire le mover (haut = avant, côté = diriger) – la vue suit derrière',
        'Stick destro: guidare il mover (su = avanti, lato = sterzare) – la vista segue da dietro',
        'Stick dretg: manar il mover (ensi = enavant, da la vart = dirigir) – la vista suonda davos'),
    'Zoom out / in (L2 = zoom out too)': ('Verkleinern / vergrössern (L2 verkleinert auch)', 'Zoom arrière / avant (L2 aussi en arrière)', 'Zoom indietro / avanti (anche L2 indietro)', 'Zoom enavos / enavant (er L2 enavos)'),
    'A Photo · B Record · X Lamp · Y Follow': ('A Foto · B Aufnahme · X Licht · Y Folgen', 'A Photo · B Enregistrer · X Lampe · Y Suivre',
                                              'A Foto · B Registra · X Lampada · Y Segui', 'A Foto · B Registrar · X Lampa · Y Suandar'),
    'Choose a button of the bar, ↑ presses it, ↓ this help': ('Knopf der Leiste wählen, ↑ drückt ihn, ↓ diese Hilfe', 'Choisir un bouton de la barre, ↑ l’active, ↓ cette aide',
                                                               'Scegliere un pulsante della barra, ↑ lo preme, ↓ questo aiuto', 'Tscherner in buttun da la trav, ↑ al smatga, ↓ quest agid'),
    'Swap the pictures': ('Bilder tauschen', 'Échanger les images', 'Scambiare le immagini', 'Barattar ils maletgs'),
    'Bar on / off · hold 1 s = leave': ('Leiste ein / aus · 1 s halten = beenden', 'Barre oui / non · maintenir 1 s = quitter', 'Barra sì / no · tenere 1 s = uscire', 'Trav en / ora · tegnair 1 s = terminar'),
    'Simulator picture: one finger = turn, two fingers = zoom, double tap = next view, long tap = swap the pictures': (
        'Simulator-Bild: ein Finger = drehen, zwei Finger = zoomen, Doppeltipp = nächste Ansicht, lange tippen = Bilder tauschen',
        'Image du simulateur : un doigt = tourner, deux doigts = zoom, double appui = vue suivante, appui long = échanger les images',
        'Immagine del simulatore: un dito = ruotare, due dita = zoom, doppio tocco = vista successiva, tocco lungo = scambiare le immagini',
        'Maletg dal simulatur: in det = volver, dus dets = zoom, tutgar dubel = proxima vista, tutgar ditg = barattar ils maletgs'),
    'Behind the mover': ('Hinter dem Mover', 'Derrière le mover', 'Dietro il mover', 'Davos il mover'),
    "Driver's view": ('Fahrersicht', 'Vue du conducteur', 'Vista del conducente', 'Vista dal manischunz'),
    'From above': ('Von oben', 'D’en haut', 'Dall’alto', 'Dad ensi'),
    'Head camera': ('Kopfkamera', 'Caméra de la tête', 'Camera della testa', 'Camera dal chau'),
    'Free view': ('Freie Ansicht', 'Vue libre', 'Vista libera', 'Vista libra'),
    'Photo saved': ('Foto gespeichert', 'Photo enregistrée', 'Foto salvata', 'Foto memorisada'),
}
hx_register(_HX_padview)
# the German texts into the page (I18N.de of the main page, only where it has no own text yet - see 538)
WEB_PAGE = WEB_PAGE.replace("/*PVDE*/{}", json.dumps({_k: _v[0] for _k, _v in _HX_padview.items()}, ensure_ascii=False), 1)
