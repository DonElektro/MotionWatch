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
UI_PAGES += ["MORSE_PAGE", "PLAY_PAGE"]                        # (/party = TOOLS_PAGE with only the game corner: 550 calls ui_look)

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
TOOLS_PAGE = TOOLS_PAGE.replace("let GC = null;", "Object.assign(I18N.de, " + json.dumps({k: v[0] for k, v in _HX_P2.items()}, ensure_ascii=False) + ");\nlet GC = null;", 1)
