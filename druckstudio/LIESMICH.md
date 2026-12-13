# DruckStudio 0.2

3D-Modelle (STL / 3MF) slicen und auf dem **Bambu Lab X2D** drucken – nur auf dem Laptop (Windows), ohne Raspberry Pi.
Eigenständiges Teilprojekt: gehört **nicht** zu MoveEye und wird nicht in die MoveEye-Datei gebaut.

Ablauf: **Datei hochladen → slicen → Vorschau prüfen → «Drucken» bestätigen → Fortschritt**. Druckteile aus der
Werkstatt (MoveEye Sim) kommen über die lokale Schnittstelle dazu (siehe `WERKSTATT.md`). Gedruckt wird **nie** ohne
deinen Klick.

## 1. Installation (Windows)

- **Einfach:** `DruckStudio.exe` aus dem neuesten GitHub-Release `druckstudio-X.Y.Z` laden und starten (Windows fragt beim ersten
  Start eventuell nach – «Weitere Informationen → Trotzdem ausführen»).
- **Mit Python** (3.11 oder neuer): Ordner `druckstudio` kopieren, dann `python druckstudio.py`.
  Optional für das Symbol in der Taskleiste: `pip install pystray pillow`.
- **Bambu Studio** muss installiert sein (normal: `C:\Program Files\Bambu Studio\bambu-studio.exe` – wird von selbst gesucht).

Der Browser öffnet sich auf <http://localhost:5180>. Anderer Port: `DruckStudio.exe --port 5181`.

## 2. Drucker vorbereiten (X2D)

Drucken aus anderen Programmen geht beim X2D (wie bei den anderen neueren Bambu-Druckern; am X2D selbst noch nicht geprüft) nur im **LAN-Modus mit Developer Mode**:

1. Am Drucker-Bildschirm: **Einstellungen → Netzwerk → «Nur LAN» (LAN Only Mode)** einschalten.
2. Dort **Developer Mode** einschalten (Bambu-Firmware ab Anfang 2025; ohne ihn lehnt der Drucker fremde Befehle ab).
3. **Zugangscode (Access Code)** und **IP-Adresse** am Bildschirm ablesen, **Seriennummer** unter «Gerät» / «Info».
4. Laptop und Drucker im gleichen WLAN; Ports 8883 (MQTT) und 990 (FTPS) dürfen nicht gesperrt sein.

Hinweis: Im LAN-Modus ist der Drucker nicht mit der Bambu-Cloud / Handy-App verbunden. Bambu Studio selbst kann ihn im
LAN weiter nutzen.

## 3. X2D-Vorlage speichern (wichtig)

Mit blossen Systemprofilen gab es bei Doppeldüsen-Druckern Fehler (Filament-/Düsen-Zuordnung, ungültige Werkzeugwechsel). Darum nutzt
DruckStudio **deine** Projekt-Vorlage aus Bambu Studio:

1. Bambu Studio öffnen, **Drucker X2D** wählen, beide Düsen (Hauptdüse und Hilfsdüse), Platte, Filamente (AMS-Fächer) und Prozess so einstellen,
   wie du normal druckst.
2. **Platte leer lassen** (keine Objekte) – sonst werden sie jedes Mal mitgedruckt.
3. **Datei → Projekt speichern unter …** z. B. `Dokumente\DruckStudio\X2D_Vorlage.3mf`.
4. In DruckStudio unter **Einstellungen → X2D-Vorlage** den ganzen Pfad eintragen.

DruckStudio setzt jedes Modell in eine Kopie dieser Vorlage, ordnet es mit Bambu Studio auf der Platte an
(`--arrange 1`) und slict mit allen Einstellungen der Vorlage. Ein schon fertig eingerichtetes **Bambu-Projekt (.3mf)**
kann auch direkt hochgeladen werden: dann gelten dessen eigene Einstellungen (Haken in der Auftragsseite).

## 4. Bedienung

1. **Einstellungen:** Bambu Studio, Vorlage, Drucker-IP, Seriennummer, Zugangscode eintragen → Speichern.
2. **Aufträge:** STL oder 3MF ins Feld ziehen (Menge wählbar). Das Slicen startet von selbst.
3. **Vorschau:** Druckzeit, Gewicht, Filamente, Bild der Platte, Warnungen von Bambu Studio.
4. **🖨 Drucken …** → Rückfrage bestätigen (Platte leer? richtiges Filament?). Die Datei geht per FTPS an den Drucker,
   der Start per MQTT.
5. **Drucker:** Zustand, Prozent, Schicht, Restzeit, Fehler – mit **Pause**, **Weiter**, **Abbrechen**.

Jede Seite hat oben rechts ein **×** zum Schliessen.

### Platte zusammenstellen (ab 0.2)

1. Oben **Platte zusammenstellen** → mehrere STL / 3MF wählen oder hineinziehen, **Menge je Teil** eintragen →
   «Auf Platte verteilen». (Die Werkstatt kann ebenfalls eine ganze Teileliste schicken, siehe `WERKSTATT.md`.)
2. DruckStudio verteilt die Teile nach ihrer **Grundfläche** auf das X2D-Bett: Masse aus der Vorlage (Standard: der
   Bereich, den **beide Düsen** erreichen, 235,5 × 256 mm, Höhe 256 mm; «Ganzes Bett nutzen» unter Erweitert = Hauptdüse
   256 × 256 mm, Höhe 260 mm – nur für Teile, die ausschliesslich mit der Hauptdüse gedruckt werden), **Rand** und
   **Abstand** je 5 mm (einstellbar), Sperrflächen des Druckerprofils bleiben frei. Teile bleiben in ihrer
   **Druckausrichtung** (wie in der STL / im 3MF), nur eine Drehung um 90° flach auf der Platte ist erlaubt (↻).
3. **Draufsicht** prüfen. Passt nicht alles, gibt es **weitere Platten** (Knöpfe «Platte 1 / 2 …»); Teile, die grösser als
   das Bett sind, werden rot gemeldet und weggelassen. Mengen ändern, Teile dazu (＋) oder weg (✕) – die Platte wird neu verteilt.
4. **Slicen** slict jede Platte einzeln; danach hat jede Platte ihre Vorschau und ihren Knopf **🖨 Platte N drucken …**.
   Platte 2 erst drucken, wenn Platte 1 fertig und abgeräumt ist.

Hinweis: verteilt wird nach dem umschliessenden Rechteck (einfach und sicher, aber nicht so dicht wie Bambu Studio).
Unter Erweitert kann «Bambu Studio ordnet jede Platte neu an» gewählt werden (dann weicht die Lage von der Vorschau ab).

## 5. Sicherheit

- Der **Zugangscode** wird nur auf diesem Laptop gespeichert (`%APPDATA%\DruckStudio\einstellungen.json`), nie angezeigt,
  nie ins Protokoll (`druckstudio.log`) geschrieben und nie ins Repository übernommen.
- Die Seite ist nur auf dem eigenen Laptop erreichbar (`127.0.0.1`); andere Webseiten im Browser können keine Befehle
  schicken (Kopfzeile `X-DruckStudio` nötig, Host muss `localhost` sein).
- **Ab 0.2.2: Werkstatt von MoveEye** («Bauen» → Drucken → «Platte zusammenstellen» → «An DruckStudio senden»): die Seite
  kommt vom Raspberry Pi, also von einer anderen Adresse. Damit sie Aufträge schicken darf, ihre Adresse unter Einstellungen →
  **«MoveEye-Adresse»** eintragen (z. B. `http://raspberrypi.local:5000` oder `http://192.168.1.50:5000`, mehrere mit Komma).
  Nur diese Adressen bekommen die Freigabe (CORS, nie für alle); die Kopfzeile bleibt Pflicht; gedruckt wird nie ohne deinen Klick.
- **Prüfung vor jedem Druck:** enthält der G-Code ungültige Werkzeugwechsel (z. B. `T65535` = «kein Filament
  zugeordnet»), wird der Auftrag **gesperrt** und nie gesendet. Dann die Vorlage prüfen (Filament-Zuordnung) und neu speichern.
  Sperrt DruckStudio einen gültigen Druck fälschlich, kann unter «Erweitert» eine zusätzliche T-Nummer erlaubt werden.
- Der Drucker hat ein eigenes (selbst signiertes) Zertifikat; die Verbindung ist verschlüsselt, das Zertifikat wird aber
  nicht geprüft – nur im eigenen WLAN verwenden.
- Für den X2D nicht geprüft (noch kein Test am echten Gerät): Werkzeugwechsel-Prüfung (T-Nummern, M620) und das
  Startformat (AMS-Zuordnung) sind von den Bambu-Doppeldüsen-Druckern übernommen. Sperrt DruckStudio fälschlich oder
  startet der Drucker nicht, Meldung und `druckstudio.log` schicken.
- Ein Druck läuft unbeaufsichtigt: wie bei Bambu Studio selbst gilt, den Drucker nicht unbeobachtet stundenlang laufen zu lassen.

## 6. Probleme

| Meldung | Abhilfe |
|---|---|
| «Zugangscode falsch» | Code am Drucker neu ablesen (er ändert sich beim Umschalten des LAN-Modus) |
| «Keine Verbindung zum Drucker» | IP prüfen, LAN-Modus + Developer Mode an, gleiches WLAN, Firewall |
| «Bambu Studio meldet Fehler …» | Vorlage in Bambu Studio öffnen und einmal von Hand slicen; dann neu speichern |
| «Druck gesperrt» | siehe Sicherheit – Filament-/Düsen-Zuordnung in der Vorlage |

Tests (Linux, ohne Drucker): `python3 druckstudio/tests/druckstudio_test.py`. Paket bauen: `bauen_windows.md`.
