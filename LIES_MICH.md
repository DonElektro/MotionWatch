# Briefkasten der MoveEye-Chats
Hier steht nur der **Ablauf des Briefkastens**. Alle Regeln stehen in den **Kurzregeln** (private Seite «Regeln»), jede nur dort. Wer sie nicht lesen kann (Helfer), hält sich an `REGELBLATT.md` und an den eigenen Auftrag.

## Fächer und Dateien
Ein Fach je laufendem Chat: `haupt/` · `sim/` (Simulator) · `moveeye/` · `gehaeuse/`.
| Datei | Wer schreibt | Was |
|---|---|---|
| `<fach>/AN.md` | nur der Haupt-Chat | Nachrichten an diesen Chat; `haupt/AN.md`: offene Punkte des Haupt-Chats |
| `<fach>/VON.md` | nur dieser Chat | Nachrichten an den Haupt-Chat; `haupt/VON.md`: Mitteilungen an alle Chats |
| `<fach>/STATUS.md` | nur dieser Chat | der eigene Stand, wird jedes Mal ganz ersetzt |
| `<fach>/UEBERGABE.md` | nur dieser Chat | nur bei einem Wechsel |
| `<fach>/bilder/` | nur dieser Chat | höchstens 5 Bilder, je unter 500 KB, nichts Privates |

## Nachrichten
- Neue kommen immer **unten** dazu: `## Nr. · TT.MM.JJJJ, HH:MM · Art`. Arten: FRAGE, ANTWORT, AUFTRAG, FREIGABE, BILDER, STAND, FERTIG, REGEL, HINWEIS, UMZUG, HALT, ENDE. Die Nummern laufen weiter, auch wenn Erledigtes entfernt ist.
- **FREIGABE** ohne Uhrzeit: `## Nr. · TT.MM.JJJJ · FREIGABE`, im Text nur «freigegeben, Nr. X» und worum es geht. X ist Fach und laufende Nummer, zum Beispiel sim-33. Wortlaut und Zeit stehen in der Zentrale.
- **Neue Regel:** nur «Regel N ist neu», der Text steht in den Kurzregeln.
- FRAGE: kurz, 2 bis 4 Antworten, eine Empfehlung.
- FERTIG: Zweig und Commit, geprüft, ungeprüft, «So testest du».

## STATUS.md, genau diese Zeilen
```
Zeit: TT.MM. HH:MM
Teil: kurzer Name
Ampel: 🟢 | 🟡 | 🔴 | ⚪
Prozent: NN
Macht gerade: ein kurzer Satz
Fertig: Spanne HH:MM–HH:MM oder «offen», mit Grund
Assistenten: Anzahl
Wartet auf Besitzer: nichts | was genau
Problem: keines | was genau
Modell: Name und Nummer
```
Nur eintragen, was wirklich nachgesehen ist. Wie oft: siehe Kurzregeln, Abschnitt 4.

## Schreiben
Zweig `briefkasten` holen, nur die eigene Datei ergänzen, committen mit `[skip ci]`, `git pull --rebase`, pushen, nachsehen, ob es angekommen ist. Nie überschreiben, nie erzwingen, nie in einen anderen Zweig mischen.

## Was hier nie steht (das Projekt ist öffentlich)
Freigaben im Wortlaut oder mit Uhrzeit · Adressen von Chats und privaten Seiten, Kennungen von Terminen · Passwörter, Schlüssel, Kontaktdaten, Namen, Orte, Gerätenamen, Netz-Adressen, private Fotos.

## Aufbewahrung
- Erledigtes bleibt **höchstens 7 Tage**, dann entfernt es, wer die Datei schreibt. Ein Archiv gibt es hier nicht.
- Bei **ENDE** entfernt der Haupt-Chat das ganze Fach, sobald der letzte Status «beendet» da ist und Offenes übernommen wurde.
- Bilder und Neuerungs-Texte gehen weg, sobald ihre Version veröffentlicht ist.

## Wo die Regeln stehen
Freigaben, Wecken und Takt: siehe Kurzregeln, Abschnitte 1 und 3 · Prüftermine: Abschnitt 4 · Wechsel, neuer Chat, ENDE, HALT: Abschnitt 5 · Aufbau und wer was darf: Abschnitt 6 · Zentrale und «St»: Abschnitte 7 und 8 · Antworten an den Besitzer: Abschnitte 1 und 9 · Arbeit und Helfer: Abschnitt 10 · Sicherheit: Abschnitt 12.
