# Prüfung: Fenster, Pop-ups und Bildschirme des Simulators (23.12.2026)

Nur geprüft, nichts umgebaut (Ausnahmen siehe unten). Grundlage: rund 160 Bilder (PC, Handy hoch und quer) und der Code. Einstellmenüs sind nicht dabei.
Zeichen: 📷 am Bild gesehen · 📄 nur im Code gelesen. Aufwand = Arbeit ohne Wartezeit auf die Tests.

## Die wichtigsten 10

| Nr. | Problem | Einfachste Lösung | Aufwand |
|---|---|---|---|
| 1 | Grossvater: «Neu beginnen» führt in den **alten Ablauf** (8 Schritte), «Ganzes Spiel» und «Kapitel 1–7» ins neue Spiel. Gleich aussehende Knöpfe, zwei verschiedene Spiele 📷 | «Neu beginnen» startet Kapitel 1 des neuen Spiels, der alte Ablauf bleibt als eigener Knopf «Freie Tour» | 20–40 Min. |
| 2 | Pause über Rätsel, Rucksack-Wahl und Kapitel-Ende: Das Pausenmenü liegt **unter** der Karte, beides ist halb verdeckt 📷 | Pausenmenü zuoberst, Karte darunter ausblenden, bei «Weiterspielen» wieder zeigen | 20–30 Min. |
| 3 | Kapitel-Ende: Der Countdown «Weiter in 5 s» läuft **in der Pause weiter** 📷 | Countdown in der Pause anhalten | 5–10 Min. |
| 4 | Hospiz: **Start** am Controller öffnet das Bedienfeld über dem Spiel statt der Pause 📷 | Start = Pause, wie in den Kapiteln und bei Maggie | 15–20 Min. |
| 5 | Hospiz: Pause in der verlassenen Hütte, danach ist man wieder auf der Karte «Morgen» 📷 | nach der Pause dieselbe Karte wieder zeigen | 15–25 Min. |
| 6 | Handy: Assistent, Echter Ort, Planer, Prüfstand, Gegenstände, Bauen werden nur **verkleinert**, Schrift kaum lesbar; «Controller zuteilen» ist links und rechts abgeschnitten 📷 | zuerst Controller zuteilen und Assistent umbrechen; die anderen einzeln danach | 30–60 Min. für die ersten zwei |
| 7 | Vier Pausenmenüs, vier Sprachen: «Weiterspielen / Weiter», «Abenteuer beenden / Beenden / Speichern und beenden / Spiel verlassen» 📷 | überall gleiche Reihenfolge und Namen: Weiterspielen · (Eigenes) · Steuerung · Y umkehren · Beenden | 30–45 Min. |
| 8 | Kacheln «Spiel» und «Spielen» nebeneinander, kaum zu unterscheiden 📷 | «Spiel» heisst «Spiel-Assistent» (Name des Fensters) | 5–10 Min. |
| 9 | «Neu in dieser Version»: lange Textblöcke ohne Absätze 📷 | je Neuerung eine kurze Zeile, Rest unter «Mehr» (liegt beim Haupt-Chat, `news.gd`) | 30–45 Min. |
| 10 | Handy: Hinweise nennen **Tastatur und Maus** (Steuerung im Pausenmenü, Zeile unten bei Maggie, Anleitung) 📷 | nur das benutzte Gerät zeigen; das Spiel weiss es schon (`eingabe_geraet`, `explore.device`) | 30–45 Min. |

## Weitere Punkte

**Fehler**
- Hospiz, Handy quer: Die Startkarte ist höher als das Bild, Titel und Startknopf sind abgeschnitten 📷. Karte scrollen lassen, 15–20 Min.
- Handy: Beim Assistenten bleiben die runden Knöpfe links und das Steuerkreuz über dem Fenster 📷. 10 Min.
- Handy: Das Schild «MoveEye nicht verbunden» verdeckt Titel (Neuigkeiten, Anleitung, Assistent) 📷. Bei offenem Fenster ausblenden, 5–10 Min.
- Maggie: Untertitel, Hinweis von MoveEye und Maggie-Knöpfe überdecken sich 📷. 20–30 Min.
- Leistungshinweis («Weniger Bilder pro Sekunde …») liegt über Spielanzeige, TV-Modus und Roboter-Labor 📷. 10–15 Min.
- Entdeckungsbuch: Das letzte Abzeichen ist abgeschnitten («schichten ge») 📷. 5 Min.

**Unlogisch oder uneinheitlich**
- Kapitel beendet mit «Abenteuer beenden»: man landet im leeren Simulator; mit «Zurück zum Menü» in «Spielen» 📷. Immer «Spielen» öffnen, 10 Min.
- «Kindermodus an / aus» zeigt nicht, was gerade gilt 📷. Als Schalter wie «Y umkehren», 10 Min.
- Maggie-Pause hat zwei Knöpfe für dasselbe («× Beenden», «Speichern und beenden») 📄. Mit Punkt 7 lösen.
- Schliessen heisst je nach Fenster ✕, «Schliessen», «Zu», «Fertig» oder «OK»; bei Planer und Prüfstand steht «Schliessen» oben rechts als Text 📷. Überall ✕ oben rechts, 30–45 Min.
- Esc schliesst Vorlagen, Gegenstände, Planer, Prüfstand und «Controller zuteilen» nicht, die anderen schon 📄. Eine Stelle (`ein_fenster.gd`), 15–20 Min.
- Controller B findet nur Fenster der untersten Ebene, «Spielen» und die anderen «Mehr»-Fenster nicht 📄. Gleiche Stelle, 15–20 Min.

**Geschmacksfragen**
- Assistent Schritt 1: Alle Karten sind blau gefüllt, nichts sticht hervor 📷.
- Neu beginnen (Grossvater): Karten mit viel kleinem Text 📷.
- Anleitung ist ein dichter Block, besser drei kurze Abschnitte 📷.

## Beim Prüfen schon behoben (hängt mit Auftrag 1 zusammen)
- Handy: Schloss sich ein «Mehr»-Fenster, blieb sein ✕ allein im Bild stehen, es wurden immer mehr.
- Der Rundgang startete von selbst mitten in einer Geschichte und hätte neu ein offenes Fenster geschlossen.
- Karten von Maggie und Hospiz waren auf dem Handy hoch breiter als das Bild.

## Nicht geprüft
Echter Controller, echtes Handy, Fenster mit verbundenem MoveEye, Rätsel der Kapitel 3–7 einzeln, Zu-zweit-Spiele. Die Bilder stammen von zwei unterbrochenen Assistenten; ihre Berichte fehlen, ich habe die Bilder selbst ausgewertet und Punkt 3 sowie die 📄-Punkte im Code nachgesehen.
