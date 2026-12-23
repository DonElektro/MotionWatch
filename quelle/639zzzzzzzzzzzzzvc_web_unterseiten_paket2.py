#@ MoveEye – Teil 639zzzzzzzzzzzzzvc: Unterseiten im neuen Aufbau, Paket 2 (Funk und Spiele, Kamera und Codes, Technik): meldet die Seiten
#@   bei den gemeinsamen Bausteinen (639zzzzzzzzzzzzzva) an. Der Aufbau selbst steht im Teil der Seite. Wird von werkzeuge/bauen.py mit den anderen
#@   Teilen zu einer Datei zusammengesetzt.
#@ Thema: programm, web
#@ Einstieg: UI_PAGES (639zzzzzzzzzzzzzva)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: ui_selftest, werkzeuge/morse_test.py, werkzeuge/spiele_ordnen_test.py
#@ Entscheide: Paket 2 der Unterseiten nach den gezeigten Skizzen (Besitzer 23.12.2026 00:20, Codewort)
# ----------------------------------------------------------------------------
UI_PAGES += ["MORSE_PAGE", "PLAY_PAGE", "SERVO_PAGE", "TALIGN_PAGE", "GOPRO_PAGE", "QR_PAGE", "QRK_PAGE",
             "PL_PAGE", "HP_PAGE", "HS_PAGE", "HPR_PAGE", "VNC_PAGE", "TERM_PAGE", "PB_PAGE", "TRL_PAGE",
             "GEH_PAGE", "WEB_PAGE"]   # WEB_PAGE: the card «Users» (547); /party: 550 calls ui_look

# the words of the new game corner (460, partyPaint): Deutsch, français, italiano, rumantsch
_HX_P2 = {
    "Game evening": ("Spieleabend", "Soirée jeux", "Serata di giochi", "Saira da gieus"),
    "Several phones play together": ("Mehrere Handys spielen zusammen", "Plusieurs téléphones jouent ensemble", "Più telefoni giocano insieme", "Plirs telefonins giogan ensemen"),
    "Search a game": ("Spiel suchen", "Chercher un jeu", "Cercare un gioco", "Tschertgar in gieu"),
    "All": ("Alle", "Tous", "Tutti", "Tuts"),
    "Board": ("Brett", "Plateau", "Tavolo", "Brett"),
    "Action": ("Action", "Action", "Azione", "Acziun"),
    "Puzzles": ("Knobeln", "Réflexion", "Rompicapo", "Tircals"),
    "No game found.": ("Kein Spiel gefunden.", "Aucun jeu trouvé.", "Nessun gioco trovato.", "Chattà nagin gieu."),
    "On-screen buttons": ("Tasten am Bildschirm", "Touches à l’écran", "Tasti sullo schermo", "Tastas sin il visur"),
    "Needs a keyboard": ("Braucht eine Tastatur", "Clavier nécessaire", "Serve una tastiera", "Dovra ina tastatura"),
    "Show all {n} games": ("Alle {n} Spiele zeigen", "Afficher les {n} jeux", "Mostrare tutti i {n} giochi", "Mussar tut ils {n} gieus"),
    "Load more games": ("Spiele nachladen", "Charger d’autres jeux", "Caricare altri giochi", "Chargiar ulteriurs gieus"),
    "Rest mode": ("Ruhemodus", "Mode repos", "Modalità riposo", "Modus da paus"),
    "How it works": ("So geht es", "Comment ça marche", "Come funziona", "Uschia funcziuni"),
}
hx_register(_HX_P2)
# servos (541), thermal alignment (557)
hx_register({
    "Does the head move correctly?": ("Bewegt sich der Kopf richtig?", "La tête bouge-t-elle correctement ?", "La testa si muove bene?", "Sa mova il chau endretg?"),
    "Keep fingers and cables away.": ("Halte Finger und Kabel weg.", "Éloigne les doigts et les câbles.", "Tieni lontano dita e cavi.", "Tegna davent ils dets ed ils cabels."),
    "Export data": ("Daten exportieren", "Exporter les données", "Esporta i dati", "Exportar las datas"),
    "Faults": ("Fehler", "Erreurs", "Errori", "Errurs"),
    "empty": ("leer", "vide", "vuota", "vida"),
    "Store the position of now here": ("Jetzige Stellung hier speichern", "Enregistrer ici la position actuelle", "Salva qui la posizione attuale", "Memorisar qua la posiziun actuala"),
    "Hold your hand about one metre in front of the camera.": ("Halte deine Hand etwa einen Meter vor die Kamera.", "Tiens ta main à environ un mètre devant la caméra.", "Tieni la mano a circa un metro davanti alla telecamera.", "Tegna tes maun var in meter davant la camera."),
    "Move your hand slowly into all corners.": ("Bewege die Hand langsam in alle Ecken.", "Déplace lentement la main dans tous les coins.", "Muovi lentamente la mano in tutti gli angoli.", "Mova plaun il maun en tut ils chantuns."),
    "Both pictures now lie on top of each other.": ("Beide Bilder liegen jetzt übereinander.", "Les deux images sont maintenant superposées.", "Le due immagini ora sono sovrapposte.", "Omadus maletgs èn ussa in sur l’auter."),
})
hx_register({                                                 # users (547), workshop (639w)
    "Add a person": ("Person hinzufügen", "Ajouter une personne", "Aggiungere una persona", "Agiuntar ina persuna"),
    "Pins and plan": ("Pins und Plan", "Broches et plan", "Pin e schema", "Pins e plan"),
    "Set up the Pi": ("Pi einrichten", "Configurer le Pi", "Configurare il Pi", "Endrizzar il Pi"),
    "SSD, cleaning": ("SSD, Reinigung", "SSD, nettoyage", "SSD, pulizia", "SSD, nettegiar"),
    "What to do if …": ("Was tun, wenn …", "Que faire si …", "Che fare se …", "Tge far, sche …"),
    "First start": ("Erster Start", "Premier démarrage", "Primo avvio", "Emprima partenza"),
    "Open points": ("Offene Punkte", "Points ouverts", "Punti aperti", "Puncts averts"),
})
if "GEH_KEYS" in globals():
    GEH_KEYS = sorted(set(GEH_KEYS) | {"Pins and plan", "Set up the Pi", "SSD, cleaning", "What to do if …", "First start", "Open points"})
_HX_P2U = {"Role": ("Rolle", "Rôle", "Ruolo", "Rolla"), "How it works": ("So geht es", "Comment ça marche", "Come funziona", "Uschia funcziuni"), "Add a person": ("Person hinzufügen", "Ajouter une personne", "Aggiungere una persona", "Agiuntar ina persuna")}
hx_register(_HX_P2U)
WEB_PAGE = WEB_PAGE.replace("const USER_ROLES_UI", "Object.assign(I18N.de, " + json.dumps({k: v[0] for k, v in _HX_P2U.items()}, ensure_ascii=False) + ");\nconst USER_ROLES_UI", 1)
_HX_P2G = {                                                   # GoPro (639zzzzzze)
    "Your GoPros": ("Deine GoPros", "Tes GoPro", "Le tue GoPro", "Tias GoPros"),
    "Prepare once": ("Einmal vorbereiten", "Préparer une fois", "Preparare una volta", "Preparar ina giada"),
    "3 steps": ("3 Schritte", "3 étapes", "3 passi", "3 pass"),
    "Name": ("Name", "Nom", "Nome", "Num"),
    "Model": ("Modell", "Modèle", "Modello", "Model"),
    "Connection": ("Verbindung", "Connexion", "Collegamento", "Colliaziun"),
    "ready": ("bereit", "prêt", "pronto", "pront"),
    "missing": ("fehlt", "manque", "manca", "manca"),
}
hx_register(_HX_P2G)
GOPRO_PAGE = GOPRO_PAGE.replace('let S = null, SIG = "", NEW', "Object.assign(I18N.de, " + json.dumps({k: v[0] for k, v in _HX_P2G.items()}, ensure_ascii=False) + ');\nlet S = null, SIG = "", NEW', 1)
TOOLS_PAGE = TOOLS_PAGE.replace("let GC = null;", "Object.assign(I18N.de, " + json.dumps({k: v[0] for k, v in _HX_P2.items()}, ensure_ascii=False) + ");\nlet GC = null;", 1)


def _pf_p2(out, active, page):                                # + 639zzzzzzzzzzzzzvc: in the shell the title is in its title row (also when the row says it shorter: «Pi-Bildschirm»)
    return out.replace("</head>", "<style>html.mw-fenster main.ui>.u-h{display:none!important}</style></head>", 1) if 'class="u-h"' in out and 'id="ui-css"' in out else out


PAGE_FILTERS.append(_pf_p2)
