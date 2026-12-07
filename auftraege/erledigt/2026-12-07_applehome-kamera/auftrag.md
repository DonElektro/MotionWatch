# Auftrag: Apple Home – Kamera fehlt in der Home-App

- **Von:** Koordinator (Claude), Fragebogen des Besitzers 07.12.2026 (Wer = Pi, mittel)
- **Budget USD:** 10.00
- **Zeitlimit Min.:** 120
- **Pausiert:** nein
- **Nach:** –
- **Dateien:** quelle/639zzzo_apple_home.py (Homebridge-Konfiguration `hk_config`, Teil 420 RTSP), werkzeuge/apple_home_test.py

## Was

MoveEye 4.47.2: Apple Home «läuft – mit der Home-App gekoppelt», MoveEye zeigt «Kamera mit Live-Bild und Bewegungsmelder» + «Schutz».
In der Home-App hat die Bridge «MoveEye» aber nur **1 Gerät** (Schalter Schutz). Die Kamera fehlt in jedem Raum, auch nach zweimal
«Neu koppeln». Kamera-Qualität = «Videostrom kopieren», mediamtx ist seit 4.47.2 installiert.

1. Ursache auf diesem Pi finden – jeden Befehl einzeln, ohne cd/&&/;/|/Here-Docs:
   - Homebridge-Protokoll lesen (`journalctl -u <Dienst von MoveEye für Homebridge> -n 300 --no-pager`; Dienstname aus Teil 639zzzo, HK_UNIT_TEXT).
   - Prüfen: lädt `homebridge-camera-ffmpeg` (3.1.4)? Wird die Kamera veröffentlicht (bridged, `unbridge: false`)? Gibt es ffmpeg unter
     `videoProcessor`? Fehler beim Plugin-Laden (fehlende Abhängigkeit wegen `--ignore-scripts`, z. B. ffmpeg-for-homebridge)?
     Zwischenspeicher `cachedAccessories` / `accessories/` von Homebridge alt?
   - Keine Schlüssel, PIN, Setup-Codes oder Passwörter in Notiz, Protokollauszug oder Commit (vor dem Kopieren unkenntlich machen).
2. In `quelle/` beheben (z. B. Konfiguration, Plugin-Installation, Zwischenspeicher beim Neu-Koppeln leeren), Fenster und Web
   gleich, Texte in 5 Sprachen falls neu. Status-Seite soll künftig melden, wenn Homebridge die Kamera NICHT veröffentlicht
   (statt «Kamera mit Live-Bild» anzuzeigen).
3. Mit dem echten Gerät testen: nach dem Beheben neu koppeln → erscheint die Kamera mit Live-Bild in der Home-App? (Besitzer hilft auf Rückfrage.)
4. Nichts entfernen ohne Rückfrage. Keine neue Versionsnummer, nicht signieren.

## Wie testen

- `python3 werkzeuge/bauen.py --pruefen`
- `python3 werkzeuge/apple_home_test.py` (neuer Teil, der den gefundenen Fall nachstellt)
- Ergebnis in `notiz.md` mit «**Ergebnis:** fertig» oder «teilweise» und kurzer Ursache.

## Ergebnis (MoveEye)

- fertig · Einsendung `einsendung/2026-12-07_auftrag-2026-12-07_applehome-kamera` · Kosten $3.2143 · 07.12.2026 21:18
