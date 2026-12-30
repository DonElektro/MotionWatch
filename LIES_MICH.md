# Briefkasten der MoveEye-Chats
Hier steht nur der **Ablauf des Briefkastens**. Alle Regeln stehen auf der privaten Seite «Regeln», jede nur dort. Jeder Chat liest die kurze Seite `Kurzregeln.md` und seinen eigenen Teil (`Teil_….md`), bei einem Anlass die passende Datei `Anlass_….md`. Wer die Seite nicht lesen kann (Helfer), hält sich an `REGELBLATT.md` und an den eigenen Auftrag.

## Fächer und Dateien
Ein Fach je laufendem Chat: `haupt/` · `sim/` (Simulator) · `moveeye/` · `gehaeuse/` · `k8/` (Kapitel 8, fertig, bis zur Veröffentlichung) · `robi/` (Robi, auf Zeit) · `expedition/` (Expedition, auf Zeit) · `haeuser/` (Häuser, auf Zeit).
| Datei | Wer schreibt | Was |
|---|---|---|
| `<fach>/AN.md` | nur der Haupt-Chat | Nachrichten an diesen Chat; `haupt/AN.md`: offene Punkte des Haupt-Chats |
| `<fach>/VON.md` | nur dieser Chat | Nachrichten an den Haupt-Chat; `haupt/VON.md`: Mitteilungen an alle Chats |
| `<fach>/STATUS.md` | nur dieser Chat | der eigene Stand, wird jedes Mal ganz ersetzt |
| `<fach>/UEBERGABE.md` | nur dieser Chat | nur bei einem Wechsel |
| `<fach>/bilder/` | nur dieser Chat | höchstens 5 Bilder, je unter 500 KB, nichts Privates |

## Nachrichten
- Neue kommen immer **unten** dazu: `## Nr. · TT.MM.JJJJ, HH:MM · Art`. Arten: FRAGE, ANTWORT, AUFTRAG, FREIGABE, BILDER, STAND, FERTIG, REGEL, HINWEIS, UMZUG, HALT, ENDE. Die Nummern laufen weiter, auch wenn Erledigtes entfernt ist.
- **FREIGABE** ohne Uhrzeit: `## Nr. · TT.MM.JJJJ · FREIGABE`, im Text nur «freigegeben, Nr. X» und worum es geht. X ist Fach und laufende Nummer, zum Beispiel sim-33. Wortlaut und Zeit stehen in der Zentrale, Sammlung `freigaben`; jeder Chat liest sie bei jedem Termin auch selbst und schreibt «FREIGABE übernommen, Nr. X» in sein `VON.md`.
- **Neue Regel:** nur «Regel N ist neu», der Text steht auf der Seite «Regeln», im eigenen Teil oder in der Anlass-Datei.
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
Daraus tragen der Haupt-Chat (solange gebaut wird, bei jedem Termin) und der Chat Zentrale die Stände ein. Darunter dürfen, wenn es zutrifft, noch diese Zeilen stehen: `Danach: …` · `Zusammengefasst: Zahl` · `Freigabe: übernommen, Nr. X` · `Teile: Name | Prozent | fertig`, eine Zeile je Teil · `Veröffentlicht: Version | Tag und Uhrzeit | was neu ist` · `Test: Titel | hält auf oder wenn du magst | Schritte`. Alles ohne Wortlaut von Freigaben und nichts Privates.
Nur eintragen, was wirklich nachgesehen ist. Wann: neuer Auftrag, fertig, Problem, «wartet auf Besitzer», Chat zusammengefasst. Solange gebaut wird, dazu bei jedem Termin «Zeit», «Prozent», «Macht gerade» und «Fertig», aber nur, wenn sich Prozent oder Fertigzeit geändert haben. Sonst nicht (Regel 1.19).

## Schreiben
Zweig `briefkasten` holen, nur die eigene Datei ergänzen, committen mit `[skip ci]`, `git pull --rebase`, pushen, nachsehen, ob es angekommen ist. Nie überschreiben, nie erzwingen, nie in einen anderen Zweig mischen.

## Was hier nie steht (das Projekt ist öffentlich)
Freigaben im Wortlaut oder mit Uhrzeit · Adressen von Chats und privaten Seiten, Kennungen von Terminen · Passwörter, Schlüssel, Kontaktdaten, Namen, Orte, Gerätenamen, Netz-Adressen, private Fotos.

## Aufbewahrung
- Erledigtes geht nach **1 Tag** weg, es räumt auf, wer die Datei schreibt. Es bleibt alles Offene und jeder Eintrag, auf den eine Zeile `Test: …` in einer `STATUS.md` verweist. Entferntes steht auf GitHub im Verlauf, ein Archiv gibt es hier nicht.
- Bei **ENDE** entfernt der Haupt-Chat das ganze Fach, sobald der letzte Status «beendet» da ist und Offenes übernommen wurde.
- Bilder und Neuerungs-Texte gehen weg, sobald ihre Version veröffentlicht ist.

## Wo die Regeln stehen
Im eigenen Teil: Freigaben, Wecken und Takt: Abschnitte 1 und 3 · Prüftermine: Abschnitt 4 · HALT: Abschnitt 5 · Aufbau und wer was darf: Abschnitt 6 · Zentrale und «St»: Abschnitte 7 und 8 · Antworten an den Besitzer: Abschnitte 1 und 9 · Arbeit und Helfer: Abschnitt 10 · Sicherheit: Abschnitt 12. In den Anlass-Dateien: Wechsel, neuer Chat, ENDE und schwerer Fehler (`Anlass_Wechsel.md`) · Veröffentlichen · Bilder · Pi-Auftrag · Nacht · Umbau. Die Nummern sind gleich geblieben. Fehlt eine Nummer im eigenen Teil, steht der Fundort dort ganz am Ende.
