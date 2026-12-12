#@ MoveEye – Teil 626: Übersetzungen der neu angeordneten Live-Seite (536, Web) und des Fensters (570). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: erkennung, programm, web
#@ Einstieg: _HX_live (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (/*LVDE*/ = deutsche Texte)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: i18n_selftest
#@ Entscheide: –
_HX_live = {
    'Always': ('Immer', 'Toujours', 'Sempre', 'Adina'),
    'Never': ('Nie', 'Jamais', 'Mai', 'Mai'),
    'Automatic': ('Automatisch', 'Automatique', 'Automatico', 'Automatic'),
    'At most 8 favourites': ('Höchstens 8 Lieblingsknöpfe', 'Au maximum 8 favoris', 'Al massimo 8 preferiti', 'Al pli 8 favurits'),
    'Back to the standard view of the live page?': ('Zurück zur Standard-Ansicht der Live-Seite?', 'Revenir à l’affichage standard de la page Direct ?', 'Tornare alla vista standard della pagina Live?', 'Turnar a la vista da standard da la pagina Live?'),
    'Cards': ('Karten', 'Cartes', 'Schede', 'Cartas'),
    'Centre': ('Mitte', 'Centre', 'Centro', 'Center'),
    'Close': ('Schliessen', 'Fermer', 'Chiudi', 'Serrar'),
    'Controls and cards': ('Bedienung und Karten', 'Commandes et cartes', 'Comandi e schede', 'Manaschament e cartas'),
    'Done': ('Fertig', 'Terminé', 'Fatto', 'Finì'),
    'Finish': ('Fertig', 'Terminer', 'Fine', 'Finir'),
    'View of the live page …': ('Ansicht der Live-Seite …', 'Affichage de la page Direct …', 'Vista della pagina Live …', 'Vista da la pagina Live …'),
    'Draw the zones': ('Zonen zeichnen', 'Dessiner les zones', 'Disegnare le zone', 'Dissegnar las zonas'),
    'Draw where MoveEye should watch, then check the range with the walk test.': (
        'Zeichnen, wo MoveEye aufpassen soll, dann mit dem Gehtest die Reichweite prüfen.',
        'Dessine où MoveEye doit surveiller, puis vérifie la portée avec le test de marche.',
        'Disegna dove MoveEye deve sorvegliare, poi verifica la portata con il test di camminata.',
        'Dissegna nua che MoveEye duai far attenziun, lura controllescha la distanza cun il test da chaminar.'),
    'Edit': ('Bearbeiten', 'Modifier', 'Modifica', 'Elavurar'),
    'Edit: move the cards with ▲ ▼, ✕ hides one (👁 shows it again). Tap a quick switch = favourite ★ (max. 8).': (
        'Bearbeiten: Karten mit ▲ ▼ verschieben, ✕ blendet eine aus (👁 wieder ein). Schnellschalter antippen = Liebling ★ (höchstens 8).',
        'Modifier : déplacer les cartes avec ▲ ▼, ✕ en masque une (👁 la réaffiche). Toucher un bouton rapide = favori ★ (max. 8).',
        'Modifica: sposta le schede con ▲ ▼, ✕ ne nasconde una (👁 la mostra di nuovo). Tocca un interruttore rapido = preferito ★ (max. 8).',
        'Elavurar: spustar las cartas cun ▲ ▼, ✕ zuppenta ina (👁 la mussa puspè). Tutgar in interruptur svelt = favurit ★ (max. 8).'),
    'Favourite buttons (4–8)': ('Lieblingsknöpfe (4–8)', 'Boutons favoris (4–8)', 'Pulsanti preferiti (4–8)', 'Buttuns favurits (4–8)'),
    'Full screen (double click on the picture, Esc = back)': ('Vollbild (Doppelklick ins Bild, Esc = zurück)', 'Plein écran (double-clic sur l’image, Échap = retour)', 'Schermo intero (doppio clic sull’immagine, Esc = indietro)', 'Maletg entir (clic dubel en il maletg, Esc = enavos)'),
    'In the controls': ('In der Bedienung', 'Dans les commandes', 'Nei comandi', 'En il manaschament'),
    'In the picture': ('Im Bild', 'Dans l’image', 'Nell’immagine', 'En il maletg'),
    'In the picture in landscape': ('Im Bild bei Querformat', 'Dans l’image en paysage', 'Nell’immagine in orizzontale', 'En il maletg en format orizontal'),
    'Joystick': ('Joystick', 'Joystick', 'Joystick', 'Joystick'),
    'Just watching': ('Nur schauen', 'Seulement regarder', 'Solo guardare', 'Mo guardar'),
    'Operating': ('Bedienen', 'Utiliser', 'Comandare', 'Manar'),
    'Setting up': ('Einrichten', 'Configurer', 'Configurare', 'Installar'),
    'big picture': ('grosses Bild', 'grande image', 'immagine grande', 'grond maletg'),
    'everything': ('alles', 'tout', 'tutto', 'tut'),
    'walk test, zones': ('Gehtest, Zonen', 'test de marche, zones', 'test di camminata, zone', 'test da chaminar, zonas'),
    'Landscape': ('Querformat', 'Paysage', 'Orizzontale', 'Format orizontal'),
    'Portrait': ('Hochformat', 'Portrait', 'Verticale', 'Format vertical'),
    'Picture only': ('Nur Bild', 'Image seule', 'Solo immagine', 'Mo maletg'),
    'Layout': ('Anordnung', 'Disposition', 'Disposizione', 'Disposiziun'),
    'Now': ('Jetzt', 'Maintenant', 'Ora', 'Ussa'),
    'Picture size': ('Bildgrösse', 'Taille de l’image', 'Dimensione dell’immagine', 'Grondezza dal maletg'),
    'Ready-made views': ('Fertige Ansichten', 'Vues prêtes', 'Viste pronte', 'Vistas preparadas'),
    'Reset': ('Zurücksetzen', 'Réinitialiser', 'Ripristina', 'Reinizialisar'),
    'Set up': ('Einrichten', 'Configurer', 'Configurare', 'Installar'),
    'Simulator tile': ('Simulator-Kachel', 'Tuile du simulateur', 'Riquadro del simulatore', 'Platta dal simulatur'),
    'Stored only in this browser (this phone / PC).': ('Nur in diesem Browser gespeichert (dieses Handy / dieser PC).', 'Enregistré seulement dans ce navigateur (ce téléphone / PC).', 'Salvato solo in questo browser (questo telefono / PC).', 'Memorisà mo en quest navigatur (quest telefonin / PC).'),
    'The other quick switches stay behind «… more». Hide a switch everywhere: «✏️ Arrange» in the quick switches.': (
        'Die übrigen Schnellschalter bleiben hinter «… mehr». Einen Schalter überall ausblenden: «✏️ Anpassen» bei den Schnellschaltern.',
        'Les autres boutons rapides restent derrière « … plus ». Masquer un bouton partout : « ✏️ Arranger » dans les boutons rapides.',
        'Gli altri interruttori rapidi restano dietro «… altro». Nascondere un interruttore ovunque: «✏️ Disponi» negli interruttori rapidi.',
        'Ils ulteriurs interruptur svelts restan davos «… dapli». Zuppentar in interruptur dapertut: «✏️ Adattar» tar ils interruptur svelts.'),
    'View of the live page': ('Ansicht der Live-Seite', 'Affichage de la page Direct', 'Vista della pagina Live', 'Vista da la pagina Live'),
    'View: layout, picture size, buttons, cards': ('Ansicht: Anordnung, Bildgrösse, Knöpfe, Karten', 'Affichage : disposition, taille de l’image, boutons, cartes', 'Vista: disposizione, dimensione dell’immagine, pulsanti, schede', 'Vista: disposiziun, grondezza dal maletg, buttuns, cartas'),
    'Walk test': ('Gehtest', 'Test de marche', 'Test di camminata', 'Test da chaminar'),
    'What was that?': ('Was war das?', 'Qu’est-ce que c’était ?', 'Che cos’era?', 'Tge era quai?'),
    'only the picture (☰ = cards)': ('nur das Bild (☰ = Karten)', 'seulement l’image (☰ = cartes)', 'solo l’immagine (☰ = schede)', 'mo il maletg (☰ = cartas)'),
    'picture left, cards right': ('Bild links, Karten rechts', 'image à gauche, cartes à droite', 'immagine a sinistra, schede a destra', 'maletg a sanestra, cartas a dretga'),
    'picture on top, cards below': ('Bild oben, Karten darunter', 'image en haut, cartes en dessous', 'immagine sopra, schede sotto', 'maletg sura, cartas sutvart'),
    'Up': ('Hinauf', 'Monter', 'Su', 'Ensi'),
    'Down': ('Hinunter', 'Descendre', 'Giù', 'Engiu'),
    'Hide / show': ('Aus- / einblenden', 'Masquer / afficher', 'Nascondi / mostra', 'Zuppentar / mussar'),
    'more': ('mehr', 'plus', 'altro', 'dapli'),
    'less': ('weniger', 'moins', 'meno', 'damain'),
    'Show only the favourites': ('Nur die Lieblingsknöpfe zeigen', 'Afficher seulement les favoris', 'Mostra solo i preferiti', 'Mussar mo ils favurits'),
    'Show all quick switches': ('Alle Schnellschalter zeigen', 'Afficher tous les boutons rapides', 'Mostra tutti gli interruttori rapidi', 'Mussar tut ils interruptur svelts'),
    'Landscape: how wide the picture is next to the cards (it never gets higher than the window).': (
        'Querformat: wie breit das Bild neben den Karten ist (höher als das Fenster wird es nie).',
        'Paysage : largeur de l’image à côté des cartes (elle ne dépasse jamais la hauteur de la fenêtre).',
        'Orizzontale: quanto è larga l’immagine accanto alle schede (non diventa mai più alta della finestra).',
        'Format orizontal: quant lad ch’il maletg è sper las cartas (el na vegn mai pli aut che la fanestra).'),
    'Portrait: how high the picture may be.': ('Hochformat: wie hoch das Bild sein darf.', 'Portrait : hauteur maximale de l’image.', 'Verticale: quanto può essere alta l’immagine.', 'Format vertical: quant aut ch’il maletg dastga esser.'),
    'pan / tilt head found': ('Schwenk-/Neigekopf gefunden', 'tête panoramique trouvée', 'testa brandeggiabile trovata', 'chau da sviar / inclinar chattà'),
    'no pan / tilt head found': ('kein Schwenk-/Neigekopf gefunden', 'pas de tête panoramique', 'nessuna testa brandeggiabile', 'nagin chau da sviar / inclinar'),
    # window (570)
    'no pan / tilt head - joystick hidden (Settings → Camera / Servos → Servo driver)': (
        'kein Schwenk-/Neigekopf – Joystick ausgeblendet (Einstellungen → Kamera / Servos → Servo-Treiber)',
        'pas de tête panoramique – joystick masqué (Réglages → Caméra / Servos → Pilote des servos)',
        'nessuna testa brandeggiabile – joystick nascosto (Impostazioni → Camera / Servo → Driver servo)',
        'nagin chau da sviar / inclinar – joystick zuppentà (Parameters → Camera / Servos → Driver dals servos)'),
}
hx_register(_HX_live)
# the German texts into the page (I18N.de of the main page, only where it has no own text yet - see 536)
WEB_PAGE = WEB_PAGE.replace("/*LVDE*/{}", json.dumps({_k: _v[0] for _k, _v in _HX_live.items()}, ensure_ascii=False), 1)
