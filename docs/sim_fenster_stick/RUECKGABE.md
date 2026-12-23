# Rückgabe: ein Fenster, Stick umkehren (für Sim 3.130.0)

Zweig `wip-sim-3130-fenster`. Keine Versionsnummer, kein Export, `news.gd` und `tasten.gd` nicht angefasst.

## Entscheide des Besitzers (Stand 23.12.2026, 16:51, ersetzt Punkt 3 im Auftrag)
Stick hoch = Blick hoch, überall. «Y umkehren» ab Werk **aus**, einmaliger Umzug auf aus. Der Kopf von MoveEye bleibt normal.

## 1. Ein Fenster
Neu `simulator3d/scripts/ein_fenster.gd`: schaut in jedem Bild, was offen ist, darum egal, womit geöffnet wurde (Maus, Touch, Taste, Controller, `/control`, MoveEye). Neues grosses Fenster = eine Zeile in `_gross()`. Nachsehen: `/control {"action": "ein_fenster"}`.

| Art | Fenster |
|---|---|
| Gross, schliessen sich gegenseitig | «Mehr»-Fenster (Anleitung, Über, Selbstdiagnose, Protokoll, Fehler-Hilfe, Spielen, Neu beginnen / Spielstand, Entdeckungen, Werkseinstellungen, Wiederherstellen) · Spiel-Assistent · Karte des Grossvaters (alter Ablauf) · Echter Ort · Vorlagen · Gegenstände · Aufstell-Planer · Prüfstand · Neu in dieser Version · Rückmeldung · Bauen · Kapitelwähler · Heldenwahl · Hospiz (vor dem Spiel) · Maggie «Weiter spielen?» · Controller zuteilen · Ergebnis Parcours / Sieger / Vergleich · F1-Tastenhilfe · Handy: Blätter und «gross» |
| Bleiben offen | alle schwebenden Fenster (`fenster.gd`: Karte, Kompass, Livebild, SmallTV, Gerät, Mover, Kopf, Kameras, Blinki, Entwickler), Handy-Simulator, Controller testen, Bedienfeld |
| Rückfragen, liegen darüber | Frage für Erwachsene, Patrouille, Datei-Dialoge, Simulator-PC, Spieltest-Frage, Camp-Fragen, Update, Testversion |
| Werkzeug | «Mein Zuhause bauen» und Rundgang: schliessen beim Start das grosse Fenster; geht danach ein Fenster auf, macht der Rundgang Pause, der Baukasten bleibt |
| Spiele | beginnt eine Geschichte oder das Roboter-Labor, geht das grosse Fenster zu; im TV-Modus bleibt der Assistent offen (der TV zeigt ihn) |

- Der Spiel-Assistent behält Schritt und Auswahl, wenn ein anderes Fenster ihn schliesst. Mit ✕ geschlossen beginnt er wie bisher vorn.
- «Neu in dieser Version» wartet nach dem Start, solange ein Spiel läuft oder ein Fenster offen ist.
- Folge: Der Assistent auf der MoveEye-Seite ist derselbe wie am PC. Öffnet jemand am PC ein anderes Fenster, geht er auch dort zu, die Auswahl bleibt.

## 2. Stick
- Eine Stelle für die Richtung: `padmap.blick_y`. Die Grossvater-Kapitel liefen als einzige verkehrt und sind angeglichen.
- «Y umkehren (Stick hoch = Blick runter)» wirkt auf Ansicht, Flugkamera, «Frei erkunden», Grossvater-Kapitel, Maggie (beide Spieler), Zu-zweit-Spiel, Schleicher am PC, Hospiz (zu Fuss = «Frei erkunden»).
- Schalter in den Pausenmenüs: Grossvater-Kapitel, Maggie, Hospiz, Spiel am PC. Derselbe wie Mover › Controller. Das Pausenmenü der Kapitel hat auf dem Handy quer zwei Spalten. Die Karten von Maggie und vom Hospiz waren auf dem Handy hoch breiter als das Bild (Knöpfe abgeschnitten, Schalter nicht erreichbar): jetzt höchstens so breit wie das Bild, Knöpfe brechen um. Am PC unverändert.
- «Achsen umkehren» in «Frei erkunden» bleibt eigene Wahl, nie doppelt. Roboter-Labor unverändert.
- Unverändert: Controller direkt am Handy / Tablet im Browser (eigener Schalter pro Gerät, gleicher Text wie MoveEye Teil 542).

## Tests
- Neu `werkzeuge/ein_fenster_test.gd`: Fenster nacheinander, Rückfragen, schwebende Fenster, Auswahl, Neuigkeiten, Umzug der Einstellung, Blickrichtung am Kamerabild gemessen (auch Ich-Sicht), alle vier Pausenmenüs.
- `kit_kette_test.gd`: wartet bei «Zurück zum Menü» auf den Zustand statt feste 2 s (fiel verkürzt auch auf main 63c6bd3 durch).
- GitHub nach Thema: Ergebnis steht in `sim/VON.md` (FERTIG).

## Ungeprüft
- Echter Controller. Maggie liest ihn direkt, geprüft ist dort nur die Rechnung mit der Kamera.
- Von den grossen Fenstern hat der Test nicht einzeln geöffnet: Heldenwahl, Hospiz und Maggie vor dem Spiel, Ergebnis-Karten, Karte des Grossvaters (alter Ablauf), Handy-Blätter.
- Echtes Handy / iPad.

## So testest du
1. Kachel «Spiel» antippen, dann «Spielen»: Es ist nur noch «Spielen» offen. Karte und Kompass bleiben.
2. Wieder «Spiel»: Der Assistent zeigt deine Auswahl von vorher.
3. Grossvater-Kapitel starten, rechten Stick nach oben: Der Blick geht nach oben. Dasselbe in «Frei erkunden» und bei Maggie.
4. Pause öffnen, «Y umkehren» einschalten: Jetzt geht der Blick überall umgekehrt.
