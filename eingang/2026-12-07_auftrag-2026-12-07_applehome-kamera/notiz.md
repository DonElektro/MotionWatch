# Einsendung: auftrag-2026-12-07_applehome-kamera

- **Was:** Ergebnis des Auftrags «Apple Home – Kamera fehlt in der Home-App» (`auftraege/2026-12-07_applehome-kamera/auftrag.md`), bearbeitet von Claude Code auf dem Pi
- **Grundlage:** MoveEye 4.47.2 · Entwickler-Kopie auf Commit 96c1aba (07.12.2026 20:51)
- **Ergebnis:** fertig
- **Kosten:** $3.2143 (Schätzung von Claude Code) · Budget $10.00 · Dauer 17 Min. · Runden 86
- **Getestet:** siehe «Automatisch erfasst» und den Bericht von Claude Code unten
- **Wunsch an Claude:** prüfen, CI laufen lassen, nach Freigabe des Besitzers übernehmen; der Auftrag liegt danach in `auftraege/erledigt/2026-12-07_applehome-kamera/`

## Dateien

- `quelle/639zzzo_apple_home.py`
- `werkzeuge/apple_home_test.py`
- `LANDKARTE.md` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)
- `moveeye_daten_4_47_2.zip` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)
- `webcam_bewegung_4_47_2.py` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)

## Bericht von Claude Code

# Bericht: 2026-12-07_applehome-kamera

**Ergebnis:** teilweise. Die Ursache ist gefunden, in `quelle/` behoben und im Test nachgestellt. Ob die Kamera in der echten Home-App erscheint, ist noch nicht geprüft.

## Ursache
- Die Unit startet Homebridge mit `-P …/node_modules -P …/plugins --strict-plugin-resolution`.
- Homebridge 1.8.5 merkt sich nur **einen** `-P`, nämlich den letzten (`lib/cli.js`). Mit «strict» sucht es nur in diesem Ordner (`lib/pluginManager.js`).
- Darum lädt nur `homebridge-moveeye` (Schalter «Schutz»). `homebridge-camera-ffmpeg` lädt nie, die Bridge zeigt nur 1 Gerät, und «Neu koppeln» hilft nicht.
- Geprüft habe ich das, indem ich die installierten Dateien auf dem Pi gelesen habe: die Unit, die Homebridge-Dateien, das Kamera-Plugin 3.1.4 und `ffmpeg-for-homebridge`.
- Keine Ursache sind: `unbridge: false` ist richtig, `videoProcessor` ist gesetzt. `ffmpeg-for-homebridge` bricht ohne Installationsskript nicht ab. Der Zwischenspeicher wird beim Neu-Koppeln schon geleert.
- **Das Homebridge-Protokoll (`journalctl`) konnte ich nicht lesen**, der Befehl wurde im Auftrag nicht freigegeben.

## Geändert
- **`quelle/639zzzo_apple_home.py`**
  - **Unit:** Sie hat jetzt nur noch einen `-P` (`…/plugins`). Dort liegt neu ein Verweis auf das Kamera-Plugin. Er steht auch in den Befehlen für «ohne Rechte».
  - **Alte Installationen:** Nach dem Update erkennt MoveEye beim Start die alte Unit und richtet einmal im Hintergrund neu ein (Plugin, Verweis, Unit, Neustart). Dasselbe passiert bei «Nochmals prüfen» und «Neu koppeln».
  - **Status-Meldung:** Das eigene Plugin (jetzt Version 1.1.0) liest den Zwischenspeicher von Homebridge (`accessories/cachedAccessories`). Es meldet MoveEye, ob die Kamera wirklich an der Bridge hängt. Fehlt sie, zeigen Karte (Web) und Fenster eine Warnung und den Knopf «Homebridge neu einrichten» statt «Kamera mit Live-Bild». Texte in 5 Sprachen.
  - **Bewegungsmelder (zusätzlich gefunden):** Er wäre wohl auch nach dem Fix nicht ausgelöst worden. MoveEye rief `127.0.0.1` auf, das Kamera-Plugin hört aber auf `localhost`, und Node 18 nimmt dafür oft `::1`. MoveEye ruft jetzt `localhost` auf.
- **`werkzeuge/apple_home_test.py`**
  - Stellt die Plugin-Suche von Homebridge nach, auch den Fall von 4.47.2 (zwei `-P`, nur «Schutz» lädt) und dessen Reparatur beim Start.
  - Prüft die Status-Meldung und, im Node-Teil, die Meldung des Plugins.
- Neu gebaut, ohne neue Nummer: `webcam_bewegung_4_47_2.py`, `moveeye_daten_4_47_2.zip`, `LANDKARTE.md`.

## Tests
- `bauen.py --pruefen`: ok.
- `apple_home_test.py`: **198 ok, 0 Fehler**, der Node-Teil lief mit echtem Node.
  - Vorher gab es 1 Fehler («eigener Systembenutzer»). Auf diesem Pi gibt es den echten Benutzer `moveeye-hb` schon, der Fehler kam also nicht von meiner Änderung. Diese Prüfung lässt den Fall jetzt zu.
- Die Selbsttest-Funktion des Teils lief einzeln ok. Den ganzen `--self-test` habe ich nicht laufen lassen.
- **Nicht getestet:** echtes Homebridge mit der neuen Unit und die Kamera in der Home-App.

## Offen / Fragen
- **Test am echten Gerät:** Nach dem Einspielen MoveEye neu starten. Die Unit wird dann automatisch ersetzt, sonst «Nochmals prüfen» oder «Neu koppeln». Dann in der Home-App schauen, ob die Kamera mit Live-Bild erscheint. Falls nicht, bitte das Homebridge-Protokoll schicken (`journalctl -u moveeye-homebridge -n 300 --no-pager`), vorher Code und PIN unkenntlich machen.
- **Nicht committet:** Git hat auf dem Pi keinen Namen, und `git -c user.name=…` wurde nicht freigegeben. Die Dateien sind nur vorgemerkt (`git add`), MoveEye übernimmt sie bei der Einsendung.
- **Frage zum automatischen Reparieren:** Beim Start macht MoveEye einmal ungefragt einen Schritt mit Root-Rechten und erzeugt dabei einen neuen App-Schlüssel für Homebridge. Ist das so recht, oder lieber nur ein Hinweis auf der Karte?
- **Frage zur Anleitung:** Ich habe `HELP_PAGE` nicht angepasst, weil es ein Fehler-Fix mit einer Warnzeile ist und keine neue Bedienung. Soll ich es trotzdem dort erwähnen?

## Automatisch erfasst (MoveEye)

- **Geändert:** 2 Dateien mitgeschickt, 3 gebaut / nicht mitgeschickt, 0 gelöscht
- **Tests gelaufen:** ja (4 Befehle)
  - `python3 werkzeuge/bauen.py --help`
  - `python3 werkzeuge/bauen.py`
  - `python3 werkzeuge/bauen.py --pruefen`
  - `python3 werkzeuge/apple_home_test.py`

_Eingesandt aus MoveEye (Aufträge an den Pi-Claude) am 07.12.2026 21:18._
