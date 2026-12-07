# Auftrag: PS5-Controller (DualSense) direkt am Pi

- **Von:** Koordinator (Claude), Fragebogen des Besitzers 07.12.2026 (Wer = Pi)
- **Budget USD:** 15.00
- **Zeitlimit Min.:** 180
- **Pausiert:** nein
- **Nach:** –
- **Dateien:** neuer Teil in quelle/ (z. B. 639zzzzzzzzx_controller_pi.py), Belegung wie quelle/542_web_padmap.py (MWPad), Kopf/Licht/Aufnahme-Funktionen der bestehenden Teile, Einstellungen 020 / 030 / 639c, Fenster, werkzeuge/…_test.py

## Was

Der Besitzer koppelt seinen DualSense **direkt per Bluetooth mit dem Pi**. MoveEye liest ihn ohne Browser (evdev / /dev/input) und steuert:
- Kopf drehen (Stick) + Kopf in die Mitte
- Licht weiss + Infrarot ein/aus
- Foto auslösen, Video-Aufnahme start/stopp
- Folgen + Patrouille ein/aus
- **Nicht:** Schutz (Alarmanlage) – der Controller schaltet Schutz weder ein noch aus. Kein Rover.

Regeln:
- **Belegung frei einstellbar** (Einstellungen, Web + Fenster), ab Werk wie die Controller-Ansicht (MWPad: linker Stick Kopf, L3 Mitte, A/B/X/Y = Licht/IR/Foto/Folgen, R2 Video; Patrouille auf einer freien Taste). «Zurück auf Standard».
- **Vorrang:** Controller vor der Automatik (wie Handy-Steuerung: Automatik pausiert kurz, danach weiter). Sicherheitsgrenzen des Kopfs (Not-Halt, Grenzen, Tempo, Transportmodus) gelten immer.
- **Rückmeldung:** kurz vibrieren bei Aktionen (Foto, Licht …), Lichtleiste zeigt den Zustand (z. B. Schutz an / Alarm rot / aus), falls über Linux (hid-playstation, /sys/class/leds, force feedback) möglich; sonst melden.
- **Koppeln:** Knopf «🎮 Controller koppeln» in MoveEye (Web + Fenster) mit Anleitung «PS + Create gedrückt halten, bis die Leiste blinkt»; Kopplung über bluetoothctl / den bestehenden Weg für Root-Schritte (keine neuen Root-Rechte ohne Rückfrage); Status «verbunden / Akku %» anzeigen; «Entkoppeln».
- Hinweis in der Anleitung: der DualSense merkt sich nur ein Gerät – zum Spielen an der PS5 neu koppeln.
- Läuft im Hintergrund, auch ohne offene Webseite; kein Einfluss auf Alarm/Push, wenn kein Controller da ist; CPU sparsam.
- Texte in 5 Sprachen, Anleitung (HELP_PAGE) ergänzen. Nichts entfernen. Keine neue Versionsnummer, nicht signieren.
- Jeden Befehl einzeln, ohne cd/&&/;/|/Here-Docs. Keine Schlüssel/Adressen (MAC des Controllers) in Notiz oder Commit.

## Wie testen

- Mit dem echten Controller auf diesem Pi (Besitzer hilft beim Koppeln auf Rückfrage): jede Funktion einmal.
- `python3 werkzeuge/bauen.py --pruefen`, `python3 werkzeuge/ci_lauf.py --pruefen`
- Neuer Test (Eingaben über ein nachgestelltes evdev-Gerät / uinput oder Ersatz): Belegung, Vorrang, «Schutz nie», Grenzen; Zeile in werkzeuge/ci_tests.txt.
- Ergebnis in `notiz.md` mit «**Ergebnis:** fertig» oder «teilweise».

## Ergebnis (MoveEye)

- fertig · Einsendung `einsendung/2026-12-07_auftrag-2026-12-07_controller-pi` · Kosten $5.4933 · 07.12.2026 21:52
