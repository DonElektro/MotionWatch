#@ MoveEye – Teil 627: Übersetzungen zu 2.98.29 Live-Seite (ein Bearbeiten-Modus, «Für alle Geräte», Grösse) und Fenster-«Ansicht» (536, 581). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: erkennung, programm, web
#@ Einstieg: _HX_live2 (über hx_register (560): Deutsch + TRX fr / it / rm), WEB_PAGE (/*LVDE2*/ = deutsche Texte)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: i18n_selftest
#@ Entscheide: –
_HX_live2 = {
    'Quick switches': ('Schnellschalter', 'Boutons rapides', 'Interruttori rapidi', 'Interruptur svelts'),
    'Favourite (shown without «… more»)': ('Liebling (ohne «… mehr» sichtbar)', 'Favori (visible sans « … plus »)', 'Preferito (visibile senza «… altro»)', 'Favurit (visibel senza «… dapli»)'),
    '★ = favourite (max. 8), ▲ ▼ = order, ✕ = hide': ('★ = Liebling (höchstens 8), ▲ ▼ = Reihenfolge, ✕ = ausblenden', '★ = favori (max. 8), ▲ ▼ = ordre, ✕ = masquer',
                                                      '★ = preferito (max. 8), ▲ ▼ = ordine, ✕ = nascondi', '★ = favurit (max. 8), ▲ ▼ = urden, ✕ = zuppentar'),
    'Use this arrangement (favourites, order, hidden switches and cards) for all devices that have no own arrangement?': (
        'Diese Anordnung (Lieblingsknöpfe, Reihenfolge, ausgeblendete Schalter und Karten) für alle Geräte übernehmen, die keine eigene haben?',
        'Utiliser cette disposition (favoris, ordre, boutons et cartes masqués) pour tous les appareils sans disposition propre ?',
        'Usare questa disposizione (preferiti, ordine, interruttori e schede nascosti) per tutti i dispositivi senza una propria?',
        'Utilisar quest urden (favurits, successiun, interruptur e cartas zuppentads) per tut ils apparats senza agen urden?'),
    'Saved on MoveEye for all devices': ('Auf MoveEye für alle Geräte gespeichert', 'Enregistré sur MoveEye pour tous les appareils', 'Salvato su MoveEye per tutti i dispositivi', 'Memorisà sin MoveEye per tut ils apparats'),
    'Delete the arrangement for all devices? Devices without an own arrangement get the standard again.': (
        'Anordnung für alle Geräte löschen? Geräte ohne eigene Anordnung bekommen wieder den Standard.',
        'Supprimer la disposition pour tous les appareils ? Les appareils sans disposition propre reprennent le standard.',
        'Eliminare la disposizione per tutti i dispositivi? I dispositivi senza una propria tornano allo standard.',
        'Stizzar l’urden per tut ils apparats? Apparats senza agen urden survegnan puspè il standard.'),
    'Delete the arrangement for all devices': ('Anordnung für alle Geräte löschen', 'Supprimer la disposition pour tous les appareils', 'Eliminare la disposizione per tutti i dispositivi', 'Stizzar l’urden per tut ils apparats'),
    'Default for all': ('Standard für alle', 'Standard pour tous', 'Standard per tutti', 'Standard per tuts'),
    'Edit: cards ▲ ▼ move, ✕ hides (👁 shows again). Quick switches: tap = favourite ★ (max. 8), the list below them = order and hide. Stored on this device.': (
        'Bearbeiten: Karten mit ▲ ▼ verschieben, ✕ blendet aus (👁 wieder ein). Schnellschalter: antippen = Liebling ★ (höchstens 8), die Liste darunter = Reihenfolge und ausblenden. Gilt für dieses Gerät.',
        'Modifier : cartes ▲ ▼ déplacer, ✕ masquer (👁 réafficher). Boutons rapides : toucher = favori ★ (max. 8), la liste dessous = ordre et masquer. Pour cet appareil.',
        'Modifica: schede ▲ ▼ spostare, ✕ nascondere (👁 mostrare). Interruttori rapidi: toccare = preferito ★ (max. 8), la lista sotto = ordine e nascondere. Per questo dispositivo.',
        'Elavurar: cartas ▲ ▼ spustar, ✕ zuppentar (👁 mussar). Interruptur svelts: tutgar = favurit ★ (max. 8), la glista sutvart = successiun e zuppentar. Per quest apparat.'),
    'Use for all devices': ('Für alle Geräte übernehmen', 'Utiliser pour tous les appareils', 'Usare per tutti i dispositivi', 'Utilisar per tut ils apparats'),
    'Store this arrangement on MoveEye as the default for devices without an own arrangement': (
        'Diese Anordnung auf MoveEye als Standard für Geräte ohne eigene Anordnung speichern',
        'Enregistrer cette disposition sur MoveEye comme standard pour les appareils sans disposition propre',
        'Salvare questa disposizione su MoveEye come standard per i dispositivi senza una propria',
        'Memorisar quest urden sin MoveEye sco standard per apparats senza agen urden'),
    'Size of text and buttons': ('Grösse von Schrift und Knöpfen', 'Taille du texte et des boutons', 'Dimensione di testo e pulsanti', 'Grondezza da scrittira e buttuns'),
    'Like a resolution: everything except the picture gets smaller or bigger (only on this device).': (
        'Wie eine Auflösung: alles ausser dem Bild wird kleiner oder grösser (nur auf diesem Gerät).',
        'Comme une résolution : tout sauf l’image devient plus petit ou plus grand (seulement sur cet appareil).',
        'Come una risoluzione: tutto tranne l’immagine diventa più piccolo o più grande (solo su questo dispositivo).',
        'Sco ina resoluziun: tut auter ch’il maletg vegn pli pitschen u pli grond (mo sin quest apparat).'),
    '★ = always visible, the others behind «… more». ✕ hides a switch on this device.': (
        '★ = immer sichtbar, die anderen hinter «… mehr». ✕ blendet einen Schalter auf diesem Gerät aus.',
        '★ = toujours visible, les autres derrière « … plus ». ✕ masque un bouton sur cet appareil.',
        '★ = sempre visibile, gli altri dietro «… altro». ✕ nasconde un interruttore su questo dispositivo.',
        '★ = adina visibel, ils auters davos «… dapli». ✕ zuppenta in interruptur sin quest apparat.'),
    'The small simulator tile only shows when the «Simulator control» is hidden.': (
        'Die kleine Simulator-Kachel erscheint nur, wenn die «Simulator-Steuerung» ausgeblendet ist.',
        'La petite tuile du simulateur n’apparaît que si la « commande du simulateur » est masquée.',
        'La piccola tessera del simulatore appare solo se il «comando del simulatore» è nascosto.',
        'La pitschna plattina dal simulatur cumpara mo, sch’il «manaschament dal simulatur» è zuppentà.'),
    'This device has its own arrangement (only in this browser). «Reset» = back to the arrangement for all devices.': (
        'Dieses Gerät hat eine eigene Anordnung (nur in diesem Browser). «Zurücksetzen» = zurück zur Anordnung für alle Geräte.',
        'Cet appareil a sa propre disposition (seulement dans ce navigateur). « Réinitialiser » = retour à la disposition pour tous.',
        'Questo dispositivo ha una propria disposizione (solo in questo browser). «Reimposta» = torna alla disposizione per tutti.',
        'Quest apparat ha in agen urden (mo en quest navigatur). «Reinizialisar» = enavos a l’urden per tut ils apparats.'),
    'This device uses the arrangement for all devices (stored on MoveEye). A change makes it its own.': (
        'Dieses Gerät nutzt die Anordnung für alle Geräte (auf MoveEye gespeichert). Eine Änderung macht daraus eine eigene.',
        'Cet appareil utilise la disposition pour tous (enregistrée sur MoveEye). Une modification en fait la sienne.',
        'Questo dispositivo usa la disposizione per tutti (salvata su MoveEye). Una modifica la rende propria.',
        'Quest apparat dovra l’urden per tuts (memorisà sin MoveEye). Ina midada fa in agen urden.'),
    'This window has its own arrangement. «Reset» = back to the arrangement for all devices.': (
        'Dieses Fenster hat eine eigene Anordnung. «Zurücksetzen» = zurück zur Anordnung für alle Geräte.',
        'Cette fenêtre a sa propre disposition. « Réinitialiser » = retour à la disposition pour tous.',
        'Questa finestra ha una propria disposizione. «Reimposta» = torna alla disposizione per tutti.',
        'Questa fanestra ha in agen urden. «Reinizialisar» = enavos a l’urden per tut ils apparats.'),
    'This window uses the arrangement for all devices (stored on MoveEye). A change makes it its own.': (
        'Dieses Fenster nutzt die Anordnung für alle Geräte (auf MoveEye gespeichert). Eine Änderung macht daraus eine eigene.',
        'Cette fenêtre utilise la disposition pour tous (enregistrée sur MoveEye). Une modification en fait la sienne.',
        'Questa finestra usa la disposizione per tutti (salvata su MoveEye). Una modifica la rende propria.',
        'Questa fanestra dovra l’urden per tuts (memorisà sin MoveEye). Ina midada fa in agen urden.'),
    'Stored in the settings of this window.': ('Gespeichert in den Einstellungen dieses Fensters.', 'Enregistré dans les réglages de cette fenêtre.', 'Salvato nelle impostazioni di questa finestra.', 'Memorisà en ils parameters da questa fanestra.'),
    'Calibrate': ('Kalibrieren', 'Calibrer', 'Calibrare', 'Calibrar'),
    'Learn the picture again (after moving the camera)': ('Bild neu lernen (nach dem Verschieben der Kamera)', 'Réapprendre l’image (après avoir déplacé la caméra)', 'Imparare di nuovo l’immagine (dopo aver spostato la camera)', 'Emprender danovamain il maletg (suenter avair spustà la camera)'),
    'Recalibrating - keep the picture empty for a few seconds': ('Kalibriere neu – ein paar Sekunden niemand ins Bild', 'Recalibrage – personne dans l’image pendant quelques secondes', 'Ricalibrazione – nessuno nell’immagine per qualche secondo', 'Calibrar da nov – in pèr secundas nagin en il maletg'),
    'Standard': ('Standard', 'Standard', 'Standard', 'Standard'),
    # 4.x (Elektro): the head controls as their own fold inside «Bedienung» (536)
    'Steer the head': ('Kopf steuern', 'Diriger la tête', 'Guidare la testa', 'Guidar il chau'),
    'Show or hide the head controls': ('Kopf-Steuerung ein- oder ausklappen', 'Afficher ou masquer les commandes de la tête',
                                       'Mostrare o nascondere i comandi della testa', 'Mussar u zuppentar la direcziun dal chau'),
}
hx_register(_HX_live2)
# the German texts into the page (I18N.de of the main page, only where it has no own text yet - see 536)
WEB_PAGE = WEB_PAGE.replace("/*LVDE2*/{}", json.dumps({_k: _v[0] for _k, _v in _HX_live2.items()}, ensure_ascii=False), 1)
