#@ MoveEye – Teil 639: Übersetzungen des einen Controller-Konzepts (542 MWPad, 538 Controller-Ansicht, 470). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: hardware, programm, web
#@ Einstieg: _HX_pad2 (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (deutsche Texte vor <style id="pv-css">)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: i18n_selftest
#@ Entscheide: –
_HX_pad2 = {
    'Turn / tilt the head of MoveEye': ('Kopf von MoveEye drehen / neigen', 'Tourner / incliner la tête de MoveEye', 'Ruotare / inclinare la testa di MoveEye', 'Volver / sbassar il chau da MoveEye'),
    'Drive the mover (without mover: move the view)': ('Mover fahren (ohne Mover: Ansicht bewegen)', 'Conduire le mover (sans mover : déplacer la vue)', 'Guidare il mover (senza mover: muovere la vista)', 'Manischar il mover (senza mover: muventar la vista)'),
    'Hold R1: turn the view': ('R1 halten: Ansicht drehen', 'Maintenir R1 : tourner la vue', 'Tenere R1: ruotare la vista', 'Tegnair R1: volver la vista'),
    'Shutter in a game round (otherwise zoom in)': ('Auslöser in einer Spielrunde (sonst hineinzoomen)', 'Déclencheur pendant une manche (sinon zoom avant)', 'Scatto in una manche (altrimenti zoom avanti)', 'Releschader en ina runda da gieu (uschiglio zoom enavant)'),
    'Zoom out': ('Herauszoomen', 'Zoom arrière', 'Zoom indietro', 'Zoom enavos'),
    'Tap R1: zoom in': ('R1 tippen: hineinzoomen', 'Toucher R1 : zoom avant', 'Premere R1: zoom avanti', 'Tutgar R1: zoom enavant'),
    'Light on / off': ('Licht ein / aus', 'Lumière marche / arrêt', 'Luce accesa / spenta', 'Glisch en / ora'),
    'IR light on / off': ('IR-Licht ein / aus', 'Lumière IR marche / arrêt', 'Luce IR accesa / spenta', 'Glisch IR en / ora'),
    'Photo': ('Foto', 'Photo', 'Foto', 'Foto'),
    'Follow on / off': ('Folgen ein / aus', 'Suivre marche / arrêt', 'Seguire acceso / spento', 'Suandar en / ora'),
    'Head to the centre': ('Kopf zur Mitte', 'Tête au centre', 'Testa al centro', 'Chau al center'),
    'Next view': ('Nächste Ansicht', 'Vue suivante', 'Vista successiva', 'Proxima vista'),
    'Swap pictures / views': ('Bilder / Ansichten tauschen', 'Échanger images / vues', 'Scambiare immagini / viste', 'Barattar maletgs / vistas'),
    'Menu (control panel)': ('Menü (Bedienfeld)', 'Menu (panneau de commande)', 'Menu (pannello di comando)', 'Menu (panela da manipulaziun)'),
    'Hold 1 s: leave': ('1 s halten: beenden', 'Maintenir 1 s : quitter', 'Tenere 1 s: uscire', 'Tegnair 1 s: terminar'),
    'Head in small steps': ('Kopf in kleinen Schritten', 'Tête par petits pas', 'Testa a piccoli passi', 'Chau en pitschens pass'),
    'Hold L2 + ✚ ↑↓: camera higher / lower': ('L2 halten + ✚ ↑↓: Höhe der Kamera + / −', 'Maintenir L2 + ✚ ↑↓ : caméra plus haut / plus bas', 'Tenere L2 + ✚ ↑↓: telecamera più alta / più bassa', 'Tegnair L2 + ✚ ↑↓: camera pli aut / pli bass'),
    'Hold 1.5 s: emergency stop of the servos': ('1,5 s halten: Not-Aus der Servos', 'Maintenir 1,5 s : arrêt d’urgence des servos', 'Tenere 1,5 s: arresto d’emergenza dei servo', 'Tegnair 1,5 s: stop d’urgenza dals servos'),
    'Menu (the bar)': ('Menü (die Leiste)', 'Menu (la barre)', 'Menu (la barra)', 'Menu (la trav)'),
    'Choose a button of the bar (A = press, B = back)': ('Knopf der Leiste wählen (A = drücken, B = zurück)', 'Choisir un bouton de la barre (A = appuyer, B = retour)', 'Scegliere un pulsante della barra (A = premere, B = indietro)', 'Tscherner in buttun da la trav (A = smatgar, B = enavos)'),
    'Turn / tilt the head (the camera)': ('Kopf (die Kamera) drehen / neigen', 'Tourner / incliner la tête (la caméra)', 'Ruotare / inclinare la testa (la telecamera)', 'Volver / sbassar il chau (la camera)'),
    'Aim finely (slow)': ('Fein zielen (langsam)', 'Viser finement (lent)', 'Mirare con precisione (lento)', 'Mirar fin (plaun)'),
    'Shutter: a shot at the middle of the picture': ('Auslöser: Schuss auf die Bildmitte', 'Déclencheur : un tir au centre de l’image', 'Scatto: un colpo al centro dell’immagine', 'Releschader: in sit sin il center dal maletg'),
    'Zoom (tool)': ('Zoom (Werkzeug)', 'Zoom (outil)', 'Zoom (strumento)', 'Zoom (utensil)'),
    'Light': ('Licht', 'Lumière', 'Luce', 'Glisch'),
    'Scan (tool)': ('Scan (Werkzeug)', 'Scan (outil)', 'Scansione (strumento)', 'Scan (utensil)'),
    '«Caught!»': ('«Erwischt!»', '« Attrapé ! »', '«Preso!»', '«Tschiffà!»'),
    'Siren (tool)': ('Sirene (Werkzeug)', 'Sirène (outil)', 'Sirena (strumento)', 'Sirena (utensil)'),
    'Head back to the start direction': ('Kopf zurück in die Startrichtung', 'Tête vers la direction de départ', 'Testa di nuovo nella direzione di partenza', 'Chau enavos en la direcziun da partenza'),
    'Replay (after the round)': ('Wiederholung (nach der Runde)', 'Ralenti (après la manche)', 'Replay (dopo la manche)', 'Repetiziun (suenter la runda)'),
    'Pause menu · start the round': ('Pause-Menü · Runde starten', 'Menu pause · lancer la manche', 'Menu pausa · avviare la manche', 'Menu da pausa · cumenzar la runda'),
    'Hold 1 s: leave the game': ('1 s halten: Spiel verlassen', 'Maintenir 1 s : quitter le jeu', 'Tenere 1 s: lasciare il gioco', 'Tegnair 1 s: bandunar il gieu'),
    'Head in steps · menus: choose': ('Kopf in Schritten · Menüs: wählen', 'Tête par pas · menus : choisir', 'Testa a passi · menu: scegliere', 'Chau en pass · menus: tscherner'),
    'Drive the mover': ('Mover fahren', 'Conduire le mover', 'Guidare il mover', 'Manischar il mover'),
    '«Found!»': ('«Gefunden!»', '« Trouvé ! »', '«Trovato!»', '«Chattà!»'),
    'Look around': ('Umschauen', 'Regarder autour', 'Guardarsi intorno', 'Guardar enturn'),
    'Walk': ('Gehen', 'Marcher', 'Camminare', 'Ir'),
    'Run (hold)': ('Rennen (halten)', 'Courir (maintenir)', 'Correre (tenere)', 'Currer (tegnair)'),
    'Lamp': ('Lampe', 'Lampe', 'Lampada', 'Lampa'),
    'Crouch': ('Ducken', 'S’accroupir', 'Accovacciarsi', 'Sa bassar'),
    'Throw a stone (hunter: press the thing)': ('Stein werfen (Jäger: Ding drücken)', 'Lancer une pierre (chasseur : appuyer sur l’objet)', 'Lanciare un sasso (cacciatore: premere l’oggetto)', 'Bittar in crap (chatschader: smatgar la chaussa)'),
    'Crawl': ('Kriechen', 'Ramper', 'Strisciare', 'Ruschnar'),
    'Look straight ahead': ('Geradeaus schauen', 'Regarder tout droit', 'Guardare dritto', 'Guardar dretg ora'),
    'Walk · menus: choose': ('Gehen · Menüs: wählen', 'Marcher · menus : choisir', 'Camminare · menu: scegliere', 'Ir · menus: tscherner'),
    'Choose (left stick too)': ('Wählen (auch linker Stick)', 'Choisir (aussi stick gauche)', 'Scegliere (anche stick sinistro)', 'Tscherner (er stick sanester)'),
    'Select': ('Auswählen', 'Sélectionner', 'Selezionare', 'Tscherner'),
    'Back / close': ('Zurück / schliessen', 'Retour / fermer', 'Indietro / chiudere', 'Enavos / serrar'),
    'L1 / R1: control panel ⇄ dock': ('L1 / R1: Bedienfeld ⇄ Leiste', 'L1 / R1 : panneau ⇄ barre', 'L1 / R1: pannello ⇄ barra', 'L1 / R1: panela ⇄ trav'),
    'Close the menu': ('Menü schliessen', 'Fermer le menu', 'Chiudere il menu', 'Serrar il menu'),
    'everything': ('alles', 'tout', 'tutto', 'tut'),
    'guard (head)': ('Wächter (Kopf)', 'gardien (tête)', 'guardiano (testa)', 'guardian (chau)'),
    'sneaker': ('Schleicher', 'furtif', 'furtivo', 'sfugider'),
    'mover': ('Mover', 'mover', 'mover', 'mover'),
    # 538 / 470 (Controller-Ansicht, simulator page)
    'Controllers': ('Controller', 'Manettes', 'Controller', 'Controllers'),
    'Head': ('Kopf', 'Tête', 'Testa', 'Chau'),
    'Mover': ('Mover', 'Mover', 'Mover', 'Mover'),
    'Settings': ('Einstellungen', 'Réglages', 'Impostazioni', 'Parameters'),
    'Dead zone': ('Totzone', 'Zone morte', 'Zona morta', 'Zona morta'),
    'Sensitivity': ('Empfindlichkeit', 'Sensibilité', 'Sensibilità', 'Sensibilitad'),
    'Invert Y (look)': ('Y umkehren (schauen)', 'Inverser Y (regard)', 'Invertire Y (sguardo)', 'Invertir Y (guardar)'),
    'Swap the sticks': ('Sticks tauschen', 'Échanger les sticks', 'Scambiare gli stick', 'Barattar ils sticks'),
    'Vibration': ('Vibration', 'Vibration', 'Vibrazione', 'Vibraziun'),
    'Start = menu of the simulator, left stick = head, right stick = mover': (
        'Start = Menü des Simulators, linker Stick = Kopf, rechter Stick = Mover', 'Start = menu du simulateur, stick gauche = tête, stick droit = mover',
        'Start = menu del simulatore, stick sinistro = testa, stick destro = mover', 'Start = menu dal simulatur, stick sanester = chau, stick dretg = mover'),
}
hx_register(_HX_pad2)
# the German texts into the main page (I18N.de, only where it has no own text yet - like 628 for 538)
WEB_PAGE = WEB_PAGE.replace('<style id="pv-css">', '<script>try { const D = ' + json.dumps({_k: _v[0] for _k, _v in _HX_pad2.items()}, ensure_ascii=False)
                            + '; for (const k in D) if (!(k in I18N.de)) I18N.de[k] = D[k]; } catch (e) {}</script><style id="pv-css">', 1)
