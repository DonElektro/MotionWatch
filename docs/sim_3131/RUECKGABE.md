# Rückgabe Sim 3.131.0 (Zweig `wip-sim-3131`, von 5a7c3c5)

Auftrag: Briefkasten `sim/AN.md` Nr. 6, Bericht `docs/sim_fenster_stick/PRUEFUNG.md`. Keine Versionsnummer, `ui_gemeinsam.json` nicht angefasst.

| Punkt | Umgesetzt |
|---|---|
| 1 Grossvater | «Neu beginnen» (Karte, `/control`, Assistent) startet Kapitel 1 des neuen Spiels. Der frühere Ablauf hat den Knopf «Freie Tour». Nichts entfernt; «Neu beginnen» und «Ganzes Spiel ab Kapitel 1» machen jetzt dasselbe |
| 2, 3 Pause der Kapitel | offene Karten und Rätsel sind weg und kommen wieder; Rätsel lesen in der Pause keine Tasten; der Countdown wartet |
| 4, 5 Hospiz | Start am Controller = Pause; danach ist genau dieselbe Karte wieder da |
| 6 Handy | Assistent: eine Spalte hoch, zwei quer, normale Schrift; «Controller zuteilen» passt, Hilfe rollt |
| 7 Pausenmenüs | überall: Weiterspielen · Eigenes · Steuerung · Y umkehren · Beenden; «Steuerung» neu in Maggie, Hospiz, Spiel am PC. Mit dem Controller bedienbar (✚ / Stick, A, B) |
| 8 Kachel | «Spiel-Assistent» |
| 9 Neuigkeiten | schon mit 3.130.0 gelöst (`news.gd` neu gebaut), nichts geändert |
| 10 Hinweise | nur das benutzte Gerät (Kapitel, Maggie); auf dem Handy keine Tastatur-Zeile bei Maggie |
| Schliessen | Esc und Controller B schliessen jedes grosse Fenster (`ein_fenster.gd`), ✕ oben rechts auch bei Planer, Prüfstand, Controller zuteilen, Rucksack, Camp |
| Kleineres | Karten von Hospiz / Maggie rollen, wenn das Bild zu niedrig ist; runde Knöpfe und Schild «nicht verbunden» auf dem Handy weg, solange ein Fenster offen ist; Untertitel und Schild von MoveEye bei Maggie getrennt; Leistungshinweis erst nach dem Spiel; Abzeichen auf zwei Zeilen; «Beenden» in den Kapiteln öffnet «Spielen»; Kindermodus als Schalter |

**Bewusst so:** «Figur gestalten» behält «Fertig». In «Controller zuteilen» heisst B weiterhin «nicht dabei», dort schliessen Esc und ✕.

## Tests
`ein_fenster_test.gd` erweitert (Esc und B für 13 Fenster, Karte über der Pause, Countdown, Hospiz-Karte, Grossvater). GitHub nach Thema: Ergebnis in `sim/VON.md`.

## Ungeprüft
Echter Controller, echtes Handy; Rätsel der Kapitel 4–7 einzeln in der Pause; Spielstand aus der Zeit vor 3.131.0 mit «Neu beginnen».

## So testest du
1. Kapitel starten, Pause: gleiche Reihenfolge wie bei Maggie und im Hospiz. «Beenden» führt zu «Spielen».
2. Am Kapitel-Ende Pause drücken: Der Countdown bleibt stehen.
3. «Spielen» öffnen, Esc oder B: zu. Dasselbe bei Gegenstände und Planer.
4. Auf dem Handy den Spiel-Assistenten öffnen: eine Spalte, gut lesbar.
