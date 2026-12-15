# Einsendung: auftrag-2026-12-13_druckstudio-pruefung-jetzt

- **Was:** Ergebnis des Auftrags «Druck-Studio – Prüfung am Pi JETZT (mit python3, Erlaubnis des Besitzers)» (`auftraege/2026-12-13_druckstudio-pruefung-jetzt/auftrag.md`), bearbeitet von Claude Code auf dem Pi
- **Grundlage:** MoveEye 4.82.0 · Entwickler-Kopie auf Commit 0bd4f2d (13.12.2026 11:21)
- **Ergebnis:** fertig
- **Kosten:** $0.8169 (Schätzung von Claude Code) · Budget $6.00 · Dauer 4 Min. · Runden 33
- **Getestet:** siehe «Automatisch erfasst» und den Bericht von Claude Code unten
- **Wunsch an Claude:** prüfen, volles CI laufen lassen, bei Grün übernehmen (ohne Freigabe, Regel des Besitzers ab 07.12.2026); der Auftrag liegt danach in `auftraege/erledigt/2026-12-13_druckstudio-pruefung-jetzt/`

## Dateien

- `druck_pruefen.py`
- `eingang/2026-12-13_druckstudio-pruefung-jetzt/bericht_druckstudio.md`
- `profile_flach/0.20mm Standard @BBL H2D.json`
- `profile_flach/Bambu Lab H2D 0.4 nozzle.json`
- `profile_flach/Bambu PLA Basic @BBL H2D.json`
- `result.json`
- `wuerfel.gcode.3mf`
- `wuerfel.stl`

## Bericht von Claude Code

**Ergebnis: Slicen auf dem Pi geht teilweise. Ohne Bildschirm klappt es, aber die G-Code-Datei für die H2D ist noch nicht druckbar. Einen Drucker habe ich im Netz nicht gefunden.**

## Geändert
- Neu: das Prüfskript `druck_pruefen.py` (liest nur) und der Bericht `eingang/2026-12-13_druckstudio-pruefung-jetzt/bericht_druckstudio.md`. Beides ist lokal im Auftragszweig committet.
- An MoveEye ist nichts geändert. Die Testdateien `wuerfel.stl`, `wuerfel.gcode.3mf`, `profile_flach/` und `result.json` (beim Slicen entstanden) liegen nur in der Kopie und sind nicht committet.

## Tests
1. **Bambu Studio** ist Version 2.8.2.61 (Flatpak, aarch64). `--help` läuft auch ohne Bildschirm. Die Optionen `--slice`, `--export-3mf`, `--load-settings` und `--load-filaments` gibt es.
2. **Slicen ohne Bildschirm** mit einem Testwürfel von 20 mm:
   - **Ohne Profile:** Das Programm stürzt ab (Exit 139, Meldung «DISPLAY environment variable is missing / glfwInit»).
   - **H2D-Profile direkt geladen:** Abbruch mit Exit 190: «some filaments can not be mapped … multi extruder printer». Das Filament lässt sich keiner der zwei Düsen zuordnen.
   - **Gegenprobe mit X1C-Profil (eine Düse):** Das geht, Exit 0 in 0,3 s, eine 3MF-Datei mit 214 KB G-Code entsteht. Der fehlende Bildschirm stört also nur beim Vorschaubild, xvfb braucht es nicht.
   - **H2D mit Profilen, die mein Skript vollständig zusammengesetzt hat** (Grundprofile eingerechnet, liegen in `profile_flach/`): Exit 0 in 0,3 s, G-Code mit 282 KB, Prognose 14 Min., 3,69 g PLA. Aber:
     - Im Log stehen viele Fehler «group_nozzle_info fehlt».
     - Im G-Code stehen ungültige Werkzeugbefehle `T65535` und `T65279`.
     - Die Drucker-Modellnummer ist leer.

     **So darf der G-Code nicht an den Drucker.**
   - Vorhandene H2D-Druckerprofile: `Bambu Lab H2D.json`, `Bambu Lab H2D 0.2/0.4/0.6/0.8 nozzle.json` und dieselben als «Pro». Dazu gibt es 64 Druckprofile (Qualität) und 744 Filamentprofile für die H2D.
3. **Netz:** `ip neigh` zeigt 12 Adressen im Bereich 192.168.1.x. Bei allen sind die Ports 8883 und 990 zu, also kein Drucker. Diese Liste enthält aber nur Geräte, mit denen der Pi kürzlich Kontakt hatte; ein ausgeschalteter oder schlafender Drucker fehlt darin.
4. **Temperatur und Speicher:** 51–54 °C vor und nach dem Slicen, kaum Erwärmung. 4,9 GB Arbeitsspeicher frei, Auslagerungsspeicher unbenutzt.
- Browser-Tests waren nicht nötig, weil MoveEye nicht geändert ist.

## Offen / Fragen
- **H2D:** Mein Vorschlag ist, einmal im Bambu Studio am Bildschirm ein H2D-Projekt mit Drucker und Filament als 3MF zu speichern. Diese Datei könnte der Slicer ohne Bildschirm als Vorlage nehmen, dann stimmen Düsenzuordnung und Modellnummer wahrscheinlich. Soll ein nächster Auftrag das prüfen?
- **Drucker:** Ist die H2D eingeschaltet und im gleichen WLAN (192.168.1.x)? Wenn du die IP vom Drucker-Display nennst, prüfe ich gezielt nur diese.

## Automatisch erfasst (MoveEye)

- **Geändert:** 8 Dateien mitgeschickt, 0 gebaut / nicht mitgeschickt, 0 gelöscht
- **Tests gelaufen:** keine erkannt

_Eingesandt aus MoveEye (Aufträge an den Pi-Claude) am 13.12.2026 11:27._

## Abgelegt

- übernommen in DruckStudio (T65535-Sperre, druckstudio/ds/modell3mf.py gcode_pruefen + Test) – abgelegt 15.12.2026
