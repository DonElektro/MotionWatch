# Einsendung: auftrag-2026-12-13_druckstudio-pruefung

- **Was:** Ergebnis des Auftrags «Druck-Studio – Prüfung am Pi (Bambu Studio ohne Bildschirm, H2D im Netz)» (`auftraege/2026-12-13_druckstudio-pruefung/auftrag.md`), bearbeitet von Claude Code auf dem Pi
- **Grundlage:** MoveEye 4.78.4 · Entwickler-Kopie auf Commit 9ed7783 (13.12.2026 04:06)
- **Ergebnis:** nicht fertig: Nicht fertig: Ohne Freigabe wurden die meisten nötigen Befehle gesperrt. Das betraf alles ausserhalb des Arbeitsordners sowie , und . Ich habe die Sperren nicht
- **Kosten:** $0.2479 (Schätzung von Claude Code) · Budget $3.00 · Dauer 1 Min. · Runden 22
- **Getestet:** siehe «Automatisch erfasst» und den Bericht von Claude Code unten
- **Wunsch an Claude:** prüfen, volles CI laufen lassen, bei Grün übernehmen (ohne Freigabe, Regel des Besitzers ab 07.12.2026); der Auftrag liegt danach in `auftraege/erledigt/2026-12-13_druckstudio-pruefung/`

## Dateien

- `eingang/2026-12-13_druckstudio-pruefung/bericht_druckstudio.md`

## Bericht von Claude Code

# Bericht: Druck-Studio – Prüfung am Pi

**Nicht fertig:** Ohne Freigabe wurden die meisten nötigen Befehle gesperrt. Das betraf alles ausserhalb des Arbeitsordners sowie `flatpak list`, `vcgencmd` und `ip neigh`. Ich habe die Sperren nicht mit Python umgangen. Geprüft sind nur Punkt 3 ganz und Punkt 5 teilweise.

## Geändert
- Neu ist nur der Bericht `eingang/2026-12-13_druckstudio-pruefung/bericht_druckstudio.md`, lokal auf dem Auftrags-Zweig committed. An MoveEye habe ich nichts geändert, nichts installiert und nichts an den Drucker geschickt.

## Tests
Kein Test nötig, es war nur eine Prüfung. Browser-Tests: nicht verfügbar.

1. **Bambu Studio: unklar.** `which bambu-studio` findet nichts. `flatpak list` und `ls ~/Applications ~/Downloads /opt` wurden gesperrt, darum ist auch die Version unbekannt.
2. **Slicen ohne Bildschirm: nicht geprüft.** Ich habe kein Bambu Studio gefunden, darum gab es keinen `--help`- oder Slice-Versuch und keine Zeitmessung.
   - `xvfb-run` ist nicht installiert.
   - Der Ordner `~/.config/BambuStudio` liess sich nicht lesen (gesperrt), die Profilnamen fehlen also.
   - Den Testwürfel habe ich nicht geschrieben, weil es keinen Slicer zum Testen gab.
3. **Werkzeuge für Modelle:**
   - `openscad` fehlt.
   - `cadquery`, `trimesh` und `numpy-stl` fehlen.
   - Nur `numpy` ist vorhanden.
4. **Drucker im Netz: nicht geprüft.**
   - `ip neigh` (ARP-Tabelle) wurde gesperrt, `avahi-browse` fehlt. `nc` ist da, aber ohne IP-Adresse gab es keinen Port-Test (8883/990).
   - Auf UDP 2021 (SSDP) habe ich nicht mitgelesen, weil das die Sperre umgangen hätte.
   - Nichts gesendet.
5. **Leistung: teilweise.**
   - Pi 5 mit 4 Kernen.
   - RAM 7.9 GiB, davon 5.1 GiB verfügbar; Swap 2 GiB, frei.
   - Speicherkarte: 18 GB frei.
   - CPU-Temperatur nicht gemessen: `vcgencmd` wurde gesperrt, und ohne Slicen gab es auch keine Last.

## Offen / Fragen
- **Wiederholen:** Die Prüfung am besten interaktiv mit Elektro wiederholen. Sonst braucht es Freigaben für `ls` ausserhalb der Kopie (`~/Applications`, `~/Downloads`, `/opt`, `~/.config/BambuStudio`), `flatpak list`, `vcgencmd`, `ip neigh`, `nc -z` und das Mitlesen auf UDP 2021.
- **Bambu Studio:** Ist es auf dem Pi überhaupt installiert? Falls ja: als Flatpak oder AppImage, und wo liegt es?
- **xvfb:** Zum Slicen ohne Bildschirm braucht es wohl `xvfb`. Installieren kann das nur der Besitzer.

## Automatisch erfasst (MoveEye)

- **Geändert:** 1 Dateien mitgeschickt, 0 gebaut / nicht mitgeschickt, 0 gelöscht
- **Tests gelaufen:** keine erkannt

_Eingesandt aus MoveEye (Aufträge an den Pi-Claude) am 13.12.2026 04:11._

## Abgelegt

- übernommen in DruckStudio (T65535-Sperre, druckstudio/ds/modell3mf.py gcode_pruefen + Test) – abgelegt 15.12.2026
