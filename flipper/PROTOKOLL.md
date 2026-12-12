# MoveEye ↔ Flipper Zero – Protokoll (Paket 1)

Gilt für beide Seiten: MoveEye auf dem Pi (Teil `quelle/639zzzzzzzzzzs_flipper.py`) und die Flipper-App «MoveEye»
(`flipper/moveeye_app/`, `me_proto.h`). Entscheide des Besitzers: Fragebögen 12.12.2026.

## Verbindung

- Bluetooth LE, Serial-Dienst der offiziellen Firmware (1.5.1). Die App startet das Serial-Profil (`ble_profile_serial`);
  **nur mit offener App** (Besitzer).
- Dienst `8fe5b3d5-2e7f-4a98-2a48-7acc60fe0000`
- Daten-Merkmale `19ed82ae-ed21-4c9d-4145-228e61fe0000` (erwartet: der Pi schreibt) und `…62fe0000` (erwartet: der Flipper
  meldet, notify / indicate). Der Pi liest die Eigenschaften beim Verbinden und nimmt das beschreibbare Merkmal zum Schreiben –
  sind die Namen RX / TX andersherum gemeint, stimmt es trotzdem.
- Flusskontrolle `…63fe0000`: freier Puffer im Flipper (uint32, big-endian). Der Pi schickt nie mehr, als frei ist.
- Koppeln: Bonding «Just Works», **keine PIN** (Besitzer). Gekoppelt wird nur vom Administrator (Seite Einstellungen ›
  Zusatzgeräte › Flipper Zero).
- **Ungeprüft** mit echtem Flipper (UUIDs aus der Firmware / Flipper-App nachgeschaut, 12.12.2026).

## Zeilen

- Text UTF-8, jede Zeile endet mit `\n` (ein `\r` davor wird ignoriert), **höchstens 200 Byte** ohne `\n`; längere Zeilen
  werden verworfen.
- Felder durch `|`, erstes Feld = Typ. Ein Feld enthält nie `|` oder einen Zeilenumbruch; Listen-Einträge (durch `,`) nie
  ein Komma. Fehlender Wert = `-`.
- Unbekannte Typen / Befehle werden still übergangen (spätere Pakete können neue Zeilen bringen).
- Der Flipper zeigt nur ASCII: Umlaute wandelt die App um (ä → ae …).

### Pi → Flipper

| Zeile | Bedeutung |
|---|---|
| `ST\|modus\|akku%\|laedt\|solar_W\|temp_C\|co_ppm\|wetter\|stoerungen\|aufn\|gaeste\|licht\|letzte_art\|letzte_richtung\|letzte_vor_s` | Status. `modus` = `aus` / `wach` / `voll`; `laedt`, `aufn`, `gaeste`, `licht` = `0` / `1`; Zahlen mit Punkt (`12.5`); `wetter` kurz (z. B. `Sturm`) oder `-`; `stoerungen` Komma-Liste (höchstens 3) oder `-`; `letzte_art` = `tier` / `mensch` / `-`; `letzte_vor_s` = Sekunden seit der letzten Meldung beim Senden. Kommt beim Verbinden, nach jedem Befehl, auf `GET` und alle `status_s` Sekunden. |
| `AL\|id\|art\|richtung\|text` | Alarm, sofort. Der Flipper vibriert und antwortet `OK\|id`. Ohne `OK` innert `alarm_ms` schickt der Pi dieselbe Zeile nochmals (höchstens 3 Mal). `id` = kurze Hex-Zahl. |
| `CF\|status_s\|alarm_ms` | Einstellungen (ab Werk 30 s, 1500 ms = «unter 2 Sekunden»). Kommt beim Verbinden und auf `HI`. Bis dahin nimmt die App eigene Standardwerte. |
| `DIRS\|Zelt,Feuer,Weg` | Feste Richtungen = die benannten Teach-in-Punkte von MoveEye (höchstens 12, je höchstens 15 Zeichen), `-` = keine. |
| `PONG` | Antwort auf `PING`. |

### Flipper → Pi

| Zeile | Wirkung in MoveEye |
|---|---|
| `HI\|appversion` | App ist da; der Pi antwortet `CF`, `DIRS`, `ST`. |
| `CMD\|MODE\|aus` / `wach` / `voll` | Schutz Aus / Wachsam / Voll (`protect_set`). **Aus ohne PIN** (Besitzer «Immer ohne PIN»). |
| `CMD\|LICHT` | weisses Licht ein / aus |
| `CMD\|GAESTE` | «Gäste erwartet» ein / aus |
| `CMD\|KOPF\|dx\|dy` | Kopf einen Schritt (`dx`, `dy` je −1 / 0 / 1; rechts / oben positiv; Schrittweite in MoveEye einstellbar, ab Werk 5 %). Grenzen, Not-Halt und Transportmodus gelten. |
| `CMD\|ZIEL\|name` | Kopf zum Teach-in-Punkt mit diesem Namen (aus `DIRS`). |
| `GET` | Pi schickt `ST`. |
| `OK\|id` | Alarm angekommen. |
| `PING` | Pi antwortet `PONG`. |

## Abbruch

- Flipper: vibriert und zeigt «Keine Verbindung».
- MoveEye: Protokoll; nach 20 s ohne Verbindung **eine stille Meldung** aufs Handy (niedrige Priorität, höchstens alle 15 Min.),
  verbindet von selbst neu (3 / 5 / 15 / 30 / 60 s). Alarme während des Abbruchs (höchstens 5, höchstens 5 Min. alt) kommen nach dem
  Wiederverbinden.

## Signal / Anwesenheit

- MoveEye misst alle 10 s die Signalstärke (dBm) der Verbindung und zeigt sie an. Einstellung «Anwesenheit über das Signal»
  (ab Werk aus) und Schwelle «nah ab» (ab Werk −70 dBm): in Paket 1 nur Anzeige «nah / fern», Alarme ändern sich noch nicht.
