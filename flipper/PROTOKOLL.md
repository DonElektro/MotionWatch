# MoveEye ↔ Flipper Zero – Protokoll (Paket 1 + 2)

Gilt für beide Seiten: die Flipper-App `flipper/moveeye_app/` und MoveEye auf dem Pi. Stand 13.12.2026, App 0.2.1 (Paket 2; ▲ auf der Startseite = Klingel 1 ab 0.2.1: Funk-Klingeln; abwärtskompatibel – eine App 0.1.x überliest die `RF|…`-Zeilen, MoveEye
zeigt dann «Klingeln brauchen die App 0.2.0»).

## Verbindung

- **Bluetooth LE, Serial-Profil der offiziellen Firmware** (1.5.1, API 88.2). Die Symbole `bt_profile_start`,
  `bt_profile_restore_default`, `ble_profile_serial` (Variable), `ble_profile_serial_tx`,
  `ble_profile_serial_set_event_callback`, `ble_profile_serial_notify_buffer_is_empty`, `bt_set_status_changed_callback`,
  `bt_keys_storage_set_storage_path` stehen mit «+» in `targets/f7/api_symbols.csv` (Tag 1.5.1) – also für Apps freigegeben.
- **Nur mit offener App** (Besitzer 12.12.2026): beim Start übernimmt die App das Serial-Profil, beim Beenden stellt sie das
  Standard-Profil wieder her (wie die Firmware-App «Remote»). Solange sie offen ist, geht die Flipper-Handy-App nicht über
  Bluetooth.
- **Eigene Kopplung:** die App speichert ihre Kopplungen in `/ext/apps_data/moveeye/.moveeye.keys` (nicht in denen des
  Handys). Der Pi koppelt einmal, während die App offen ist; der Flipper zeigt dabei eine PIN, die am Pi einzugeben ist
  (Passkey). Die Merkmale verlangen eine verschlüsselte, authentisierte Verbindung.
- **Rollen:** der Flipper wirbt (Name wie in den Einstellungen, z. B. «Flipper Abcd»), der **Pi verbindet sich** (Zentrale).
  Bricht die Verbindung ab, wirbt der Flipper weiter, der Pi verbindet neu.
- **GATT** (Dienst der Firmware, `targets/f7/ble_glue/services/serial_service_uuid.inc`):

  | Zweck | UUID | Eigenschaften |
  |---|---|---|
  | Dienst | `8fe5b3d5-2e7f-4a98-2a48-7acc60fe0000` | |
  | Pi → Flipper (RX) | `19ed82ae-ed21-4c9d-4145-228e62fe0000` | write / write without response |
  | Flipper → Pi (TX) | `19ed82ae-ed21-4c9d-4145-228e61fe0000` | indicate (abonnieren!) |
  | Flusskontrolle | `19ed82ae-ed21-4c9d-4145-228e63fe0000` | notify, uint32 big-endian = freie Bytes |
  | RPC-Status | `19ed82ae-ed21-4c9d-4145-228e64fe0000` | **nicht schreiben** |

  (Die Firmware schreibt die UUID-Bytes in umgekehrter Reihenfolge; oben steht die übliche Schreibweise. Im Zweifel nach
  der Endung `…fe61…` / `…fe62…` suchen.)
- **Reihenfolge nach dem Verbinden:** der Pi abonniert TX und **wartet auf `HI|…`**, bevor er selbst etwas schickt (bis dahin
  hängt noch die RPC-Sitzung der Firmware am Dienst). Danach schickt der Flipper `GET`; der Pi antwortet mit `CF`, `DIRS`, `ST`.

## Zeilen

- Text **UTF-8**, jede Zeile endet mit `\n` (ein `\r` davor wird ignoriert), **höchstens 200 Byte** ohne `\n`; längere
  Zeilen verwirft der Flipper ganz. Felder durch `|` getrennt, `|` und Zeilenumbrüche kommen in Feldern nicht vor.
- Ein Feld `-` (oder leer) heisst «unbekannt / nichts». Zahlen mit Punkt (`12.5`), ein Komma wird auch angenommen.
- Der Flipper zeigt nur ASCII: `ä ö ü` → `ae oe ue`, `ß` → `ss`, Akzente ohne Akzent, andere Zeichen → `?`, `°` fällt weg.
- Unbekannte Zeilen werden ignoriert (neue Befehle stören alte Apps nicht). Fehlen am Ende von `ST` Felder, gelten sie als `-`.

### Pi → Flipper

| Zeile | Bedeutung |
|---|---|
| `ST\|modus\|akku%\|laedt\|solar_W\|temp_C\|co_ppm\|wetter\|stoerungen\|aufn\|gaeste\|licht\|letzte_art\|letzte_richtung\|letzte_vor_s` | Status. `modus` = `aus` / `wach` / `voll`; `laedt`, `aufn`, `gaeste`, `licht` = `0` / `1`; `wetter` kurz oder `-`; `stoerungen` durch Komma oder `-`; `letzte_art` = `tier` / `mensch` / `-`; `letzte_vor_s` = Sekunden seit der letzten Meldung (der Flipper zählt selbst weiter). Alle `status_s` Sekunden und sofort bei einer Änderung. |
| `AL\|id\|art\|richtung\|text` | Alarm: Flipper vibriert (3 ×), Licht an, rote LED, Fenster «ALARM», antwortet **sofort** `OK\|id`. `id` höchstens 15 Zeichen. Kommt kein `OK`, darf der Pi nach `alarm_ms` noch einmal senden (gleiche `id`). |
| `CF\|status_s\|alarm_ms` | Takt: `status_s` (1–600, ab Werk 5) = so oft kommt `ST`; `alarm_ms` (100–30000, **ab Werk 1500 = unter 2 Sekunden**, Besitzer 12.12.2026) = so schnell soll ein Alarm am Flipper sein. Eingestellt wird in MoveEye; der Flipper zeigt es unter «Info». |
| `DIRS\|Zelt,Feuer,Weg` | feste Richtungen für «Kopf zu Ziel» (höchstens 12, je 15 Zeichen). |
| `PING` / `PONG` | Lebenszeichen; auf `PING` antwortet die Gegenseite `PONG`. |
| `OK\|id` | Bestätigung (reserviert). |

### Flipper → Pi

| Zeile | Bedeutung |
|---|---|
| `HI\|appversion` | nach dem Verbinden (z. B. `HI\|0.1.0`) |
| `GET` | bitte `CF`, `DIRS` und `ST` schicken |
| `CMD\|MODE\|aus` / `wach` / `voll` | Modus setzen |
| `CMD\|LICHT` | Licht umschalten |
| `CMD\|GAESTE` | «Gäste erwartet» umschalten |
| `CMD\|KOPF\|dx\|dy` | Kopf **einen Schritt**: `dx` −1 = links, 1 = rechts; `dy` −1 = runter, 1 = hoch (Taste halten = mehrere Zeilen) |
| `CMD\|ZIEL\|name` | Kopf zu einer festen Richtung aus `DIRS` |
| `OK\|id` | Alarm erhalten |
| `PING` / `PONG` | Lebenszeichen |

Auf `CMD|…` antwortet der Pi mit einem frischen `ST` (der Flipper zeigt so den neuen Zustand).

### Funk-Klingeln (Paket 2, ab App 0.2.0)

Besitzer 12./13.12.2026: «MoveEye-Alarm → Flipper → Funk-Klingel (433/868 MHz) und Flipper-Taste → Klingel; Auslöser pro Ereignis
in den Einstellungen wählbar; mehrere Klingeln mit je eigenem Ton (Codes einmal einlernen). Nur eigene Geräte, erlaubte Bänder.»

- **Nur feste Codes.** Die App nimmt beim Anlernen nur Protokolle mit `SubGhzProtocolTypeStatic` **und** `SubGhzProtocolFlag_Send`
  (z. B. Princeton / EV1527, CAME, Nice FLO …). Rolling-Code (`SubGhzProtocolTypeDynamic`, z. B. KeeLoq) spielt die offizielle
  Firmware nicht ab – die App meldet ihn (`RF|ERR|rolling|<Protokoll>`) und speichert nichts.
- **Nur über die Firmware-API** (`subghz_devices_*`, `SubGhzReceiver`, `SubGhzTransmitter`, `subghz_protocol_registry` – alle mit
  «+» in `api_symbols.csv` 1.5.1, API 88.2). Die Firmware setzt beim Senden die Region durch (`subghz_devices_set_tx` /
  `start_async_tx` geben ausserhalb der Bänder `false` zurück; EU: 433,05–434,79 und 868,15–868,55 MHz); die App fragt zusätzlich
  vorher `furi_hal_region_is_frequency_allowed()`. Keine Umgehung, keine eigenen Register-Werte (Custom-Presets nimmt die App nicht).
- **Anlernen:** der Flipper hört abwechselnd 1.5 s auf **433.92 MHz** und **868.35 MHz** (OOK 650 kHz, deckt 868.30 mit ab), höchstens
  60 s. Ein Code zählt, wenn er zweimal innert 3 s gleich dekodiert wird (gegen Störungen).
- **Wo die Codes liegen: auf dem Flipper** (SD) als normale Sub-GHz-Schlüsseldatei `/ext/apps_data/moveeye/klingeln/<id>.sub`
  (Kopf `Flipper SubGhz Key File`, `Frequency`, `Preset`, `Protocol`, `Bit`, `Key` …, dazu `Name`). Begründung: der Sender braucht die
  Datei ohnehin im Flipper-Format, «Flipper-Taste → Klingel» geht so auch ohne MoveEye (Menü «Funk-Klingeln», auch ohne
  Verbindung), die Firmware-App «Sub-GHz» kann die Dateien öffnen, und es geht kein Code über Bluetooth. MoveEye merkt sich nur
  **Nummer, Name, Frequenz, Protokoll und die Auslöser** (welche Ereignisse welche Klingel läuten) – ohne Code.
- `id` = `k` + 1–3 Ziffern (`k1` … `k999`, kleinste freie Nummer); andere Ids nimmt die App nie an (sicher als Dateiname).
  Höchstens 32 Klingeln. Namen höchstens 15 Zeichen, auf dem Flipper ASCII (MoveEye behält seinen Namen mit Umlauten).

Pi → Flipper:

| Zeile | Bedeutung |
|---|---|
| `RF\|LEARN\|name` | anlernen starten (`name` darf `-` sein: «Klingel N»). Antwort `RF\|LISTEN\|freq`, dann `RF\|LEARNED\|…` oder `RF\|ERR\|…`. |
| `RF\|STOP` | anlernen abbrechen (Antwort `RF\|ERR\|stop\|-`) |
| `RF\|SEND\|id` | läuten. Antwort `RF\|SENT\|id` oder `RF\|ERR\|wort\|id`. Mehrere warten der Reihe nach (höchstens 8). |
| `RF\|DEL\|id` | vergessen (Datei weg), Antwort: die Liste |
| `RF\|NAME\|id\|name` | umbenennen, Antwort: die Liste |
| `RF\|LIST` | Liste schicken. MoveEye schickt es nach `GET` mit (eine App 0.1.x überliest es). |

Flipper → Pi:

| Zeile | Bedeutung |
|---|---|
| `RF\|LISTEN\|freq` | hört (Frequenz in Hz beim Start) – auch wenn am Flipper im Menü angelernt wird |
| `RF\|LEARNED\|id\|name\|freq\|protokoll` | neue Klingel gespeichert (auch nach Anlernen im Menü des Flippers) |
| `RF\|KL\|id\|name\|freq\|protokoll` | eine Zeile der Liste … |
| `RF\|END\|n` | … Ende der Liste (`n` Klingeln). MoveEye gleicht ab: neue kommen dazu, fehlende werden «fehlt auf dem Flipper» (nicht gelöscht). |
| `RF\|SENT\|id` | geläutet (auch vom Menü des Flippers aus) |
| `RF\|ERR\|wort\|detail` | `rolling` (Rolling-Code, detail = Protokoll), `nosend` (fester Code, Firmware kann ihn nicht senden), `region` (Band nicht erlaubt), `timeout` (60 s nichts gehört), `unknown` (keine solche Klingel, detail = id), `full` (32), `sd`, `busy` (hört schon / Warteschlange voll), `tx`, `stop` |

Am Flipper: Bedienung › **Funk-Klingeln**: Liste (OK = läuten) und «+ Neu anlernen» (Name «Klingel N», umbenennen in MoveEye).
Das Fenster «Keine Verbindung» liegt nicht über den Klingeln.

## Zeiten und Abbruch

- Hört der Flipper `status_s` Sekunden nichts, schickt er `PING` (höchstens alle `status_s`).
- **Erster Gruss kann verloren gehen (ab 4.78.2):** die App schickt `HI` im Moment des Verbindens, MoveEye hört aber erst nach dem
  Einrichten (Dienste suchen, Benachrichtigung einschalten) zu. Darum zählt bei MoveEye jede Zeile der App (`PING`, `GET`, `OK`,
  `CMD`) als Gruss; spätestens mit dem nächsten `PING` (nach `status_s`) steht die Verbindung.
- Nach `max(3 × status_s, 10 s)` ohne Zeile: Anzeige «alt?» neben dem Modus.
- Nach dem Doppelten davon: der Flipper vibriert zweimal, trennt und wirbt neu (der Pi verbindet wieder).
- Bricht Bluetooth ab: zweimal vibrieren, Fenster «Keine Verbindung» (OK = neu werben, Zurück = Fenster zu).

## Test

`python3 werkzeuge/flipper_app_test.py` übersetzt `me_proto.c` und `me_ui.c` mit gcc und prüft die Zeilen in beide Richtungen
und dass kein Bildschirm über 128 × 64 hinausragt.

## MoveEye (Pi-Seite, Teil `quelle/639zzzzzzzzzzs_flipper.py`)

- **Funk-Klingeln (Paket 2):** Einstellungen › Zusatzgeräte › Flipper Zero › «🔔 Funk-Klingeln»: «Klingel anlernen» (Flipper hört →
  Taste der Klingel drücken → Name), je Klingel die Auslöser (Mensch · Tier · Bewegung · Geräusch · Veränderung am Platz; **ab Werk nur
  Mensch**), «Jetzt läuten», Umbenennen, Löschen. Ein Alarm läutet jede passende Klingel höchstens alle `flipper_bell_gap_s`
  Sekunden (ab Werk 20); Schalter «Funk-Klingeln bei Alarm läuten» (ab Werk an). Ohne Verbindung läutet nichts (kein Nachholen).
  MoveEye schickt `RF|SEND|id` gleich nach `AL|…` (der Alarm am Flipper zuerst).

- **Merkmale finden:** MoveEye sucht die Merkmale `…62fe0000` (schreiben) und `…61fe0000` (abonnieren) in allen Diensten und
  prüft ihre Eigenschaften (beschreibbar / indicate) – die Dienst-UUID muss dafür nicht stimmen. Die Flusskontrolle `…63fe0000`
  wird beachtet (nie mehr schicken als frei), `…64fe0000` nie angefasst.
- **Koppeln mit PIN (Passkey):** Die App verlangt eine authentisierte Verbindung, der Flipper zeigt beim Koppeln eine
  6-stellige Zahl. Das Koppeln «ohne PIN» (Wunsch des Besitzers) geht darum nicht: in MoveEye (Einstellungen › Zusatzgeräte ›
  Flipper Zero, nur Administrator) «Suchen», Flipper wählen, «Koppeln» – dann **einmal die 6-stellige Zahl vom Flipper** eingeben.
  MoveEye koppelt über `bluetoothctl` (Agent «KeyboardOnly», danach «trust»); später verbindet es ohne Zahl.
- **Reihenfolge:** nach dem Verbinden schickt MoveEye nichts, bis `HI|…` kommt. Alarme in dieser Zeit werden gemerkt und
  gleich nach `HI` gesendet. Auf `GET` antwortet MoveEye mit `CF`, `DIRS`, `ST`, auf jedes `CMD|…` mit einem frischen `ST`.
- **Takt:** MoveEye schickt `CF|30|1500` (ab Werk, einstellbar: Status alle 5–300 s, Alarm innert 500–5000 ms).
- **Alarme:** Personen, Wärme, Bewegung, Geräusch, Veränderung am Platz (dieselben Alarme wie im Browser) und Tiere (Regel
  «melden», nur bei Schutz an, nicht bei «Gäste erwartet») mit `art` = `mensch` / `tier` / `-`, Richtung = nächster benannter
  Teach-in-Punkt (höchstens 12 % daneben) oder links / vorne / rechts, Text = Tiername bzw. Art. Ohne `OK` nach `alarm_ms`
  nochmals (höchstens 3 Mal, gleiche `id`). Während eines Abbruchs: höchstens 5 Alarme, höchstens 5 Min. alt, kommen nach.
- **DIRS** = die benannten Teach-in-Punkte von MoveEye; `CMD|ZIEL|name` fährt dorthin. `CMD|KOPF` = ein Schritt
  (ab Werk 5 %, einstellbar), Grenzen / Not-Halt / Transportmodus gelten.
- **Schutz «Aus» ohne PIN** (Besitzer «Immer ohne PIN»).
- **Abbruch:** nach 20 s ohne Verbindung eine stille Meldung aufs Handy (höchstens alle 15 Min.), MoveEye verbindet von selbst neu
  (3 / 5 / 15 / 30 / 60 s).
- **App aufspielen:** die App kommt **mit MoveEye** (ab 4.78.1): `werkzeuge/bauen.py` bettet `flipper/dist/moveeye.fap` als
  `FLIPPER_FAP_B64` in `quelle/639zzzzzzzzzzs_flipper_fap.py` ein, der Text landet in der Zusatz-ZIP (über `ZD_SHA256` durch die
  Signatur der Hauptdatei gedeckt; Grösse + SHA-256 prüft MoveEye nochmals). `bauen.py --pruefen` meldet «UNTERSCHIED», wenn
  die .fap neuer ist als der eingebettete Stand. Nur ohne Zusatzdaten nimmt MoveEye eine lokale Datei (`flipper/dist/` neben dem
  Programm oder `~/.config/motionwatch/flipper/moveeye.fap`), nie etwas aus dem Netz. Download auf der Seite
  oder «App per USB aufspielen» nach `/ext/apps/Bluetooth/moveeye.fap` (Flipper-CLI: `storage mkdir`, `remove`, `write_chunk`,
  `md5` zum Prüfen; qFlipper muss zu sein).
- **Signal:** alle 10 s dBm der Verbindung (`btmgmt conn-info`, sonst `hcitool rssi`); «Anwesenheit über das Signal» ab Werk aus,
  in Paket 1 nur Anzeige «nah / fern».
- **Anzeige (ab 4.78.1):** «Verbunden · gekoppelt ✓ · App 0.1.0» erst, wenn die App `HI|…` geschickt hat; Bluetooth steht, aber
  kein `HI` → «Bluetooth verbunden – die App MoveEye antwortet nicht»; BlueZ meldet «nicht gekoppelt» (`bluetoothctl info`, alle
  15 s im Faden) → «Verbunden, aber noch nicht gekoppelt – Zahl vom Flipper eingeben». Ein altes «Koppeln fehlgeschlagen»
  verschwindet, sobald gekoppelt ist oder die App antwortet; `Failed to pair: …AlreadyExists` gilt als gekoppelt.
- **Ungeprüft mit echtem Flipper:** Koppeln mit `bluetoothctl`, Signalstärke, USB-CLI. Getestet mit einem nachgestellten Flipper
  (`werkzeuge/flipper_test.py`).
