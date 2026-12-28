# Test-Runner: der Simulator-PC rechnet die langen Tests

Der HP (EliteDesk 800 G1 DM, Ubuntu-Kiosk mit MoveEye Sim) wird ein **eigener GitHub-Actions-Runner** mit dem Label
`moveeye-hp`. Er rechnet auf Abruf oder nach Zeitplan:

- **Erkennung (HP)** (`.github/workflows/erkennung_hp.yml`): der lange Erkennungstest (`werkzeuge/erkennungstest/`), Fall
  für Fall an mehreren Orten und bei mehreren Bedingungen. Von Hand oder jeden Samstag um 22:41 Uhr (Winterzeit) mit Plan «test3».
- **Prüfstand** (`.github/workflows/pruefstand.yml`): von Hand mit «rechner: hp» (sonst wie bisher auf GitHub).
- **Dauerrechnen (HP)** (`.github/workflows/dauer_hp.yml`, ab 3.55.0): rund um die Uhr, solange niemand spielt (Abschnitt unten).

Ergebnisse kommen als **Actions-Artefakt** (JSON und kurzer Bericht) und stehen in der Zusammenfassung des Laufs. Die
Erkennung schreibt nichts ins Repository.

## Drei Testrechner und der Schalter «Tests erlaubt» (Nr. sim-51)

| Gerät | Name / Label | Tests | Schalter |
|---|---|---|---|
| alter HP (Simulator-PC) | `moveeye-hp`, dazu `moveeye-test`, `moveeye-leicht` | alle, dazu Dauerrechnen | Simulator → Menü → Karte «Simulator-PC» |
| HP-Laptop (Linux Mint) | `moveeye-laptop`, dazu `moveeye-test`, `moveeye-leicht` | alle über den HP-Testweg | Startmenü → «MoveEye Tests» |
| Tablet (Linux Mint) | `moveeye-tablet`, dazu `moveeye-leicht` | nur leichte | Startmenü → «MoveEye Tests» |

**Schalter:** Er bleibt, wie er steht, auch nach einem Neustart. **Aus** hält den Runner sofort an, ein laufender Test bricht ab und wird vom Chat
neu gestartet. Laptop und Tablet rechnen nur am Strom (nach 1 Min. ohne Strom hält der Test an) und schlafen nicht ein, solange der Schalter auf
«Ein» steht. Im Terminal: `/usr/local/lib/moveeye-runner/tests_schalter.sh ein | aus | status`.

**Alter HP:** Er braucht auf GitHub (Settings → Actions → Runners → `moveeye-hp`) die drei Labels `moveeye-hp`, `moveeye-test` und `moveeye-leicht`
(vom Besitzer ergänzt am 28.12.2026). Den Schalter bekommt er mit dem automatischen Update.

**⚠️ Labels auf GitHub ändern:** Dabei verschwinden die Standard-Labels `self-hosted`, `linux` und `x64` und lassen sich nicht wieder anlegen. Das
macht nichts: Die Abläufe verlangen nur die `moveeye-…`-Labels, und diese müssen alle stehen bleiben. In einem Workflow darum nie `self-hosted`
verlangen (`hp_helfer.py --selbsttest` prüft das).

**Laptop oder Tablet einrichten (rund 15 Min., am Strom):**
1. GitHub → Settings → Actions → Runners → **New self-hosted runner** → Linux, x64: den Token aus der Zeile `--token …` kopieren (gilt 1 Std.).
2. Am Gerät im Terminal (beim Tablet `tablet` statt `laptop`), «j» und den Token eingeben:
   ```
   curl -fsSLO https://raw.githubusercontent.com/DonElektro/MotionWatch/main/werkzeuge/test_runner/runner_einrichten.sh
   sudo bash runner_einrichten.sh --geraet laptop
   ```
3. Startmenü → «MoveEye Tests»: Es steht «Ein». Einmal aus- und wieder einschalten.

Neue Fassungen der Hilfsprogramme kommen auf Laptop und Tablet, wenn der zweite Befehl nochmals läuft (kein nächtliches Update wie am HP).
Entfernen: `sudo bash /usr/local/lib/moveeye-runner/runner_entfernen.sh`. Ungetestet (Stand 28.12.2026): Linux Mint und das Tablet.

## So arbeiten Kiosk und Tests zusammen

Während eines Jobs **pausiert der Kiosk-Simulator**: der Runner legt vor dem Job die Datei `/run/moveeye-test/kiosk_pause`
an, die Kiosk-Schleife (`kiosk_sitzung.sh`) beendet den Simulator und startet ihn erst nach dem Job wieder (die Datei gilt
höchstens 7 Std., falls etwas hängen bleibt). Der Test startet einen **eigenen** Simulator vom getesteten Stand (Linux-Paket
aus dem Repository, Lite-Grafik, eigener virtueller Bildschirm Xvfb) mit eigenen Einstellungen.

Warum nicht den laufenden Kiosk-Simulator (Port 8765) benutzen? Dort liefe die installierte Version statt des getesteten
Stands, seine Einstellungen und das Bild würden verändert, ein Update oder ein Neustart der Kiosk-Schleife mitten im Test
verdürbe den Lauf, und 4 GB RAM reichen nicht für zwei Simulatoren. Mit Pause ist der Lauf wiederholbar und der Kiosk
bleibt unberührt.

**Testbild (ab 3.53.0):** statt eines dunklen Bildschirms zeigt der Kiosk während des Tests ein Dashboard: «Test läuft –
bitte nicht ausschalten», das Bild, das MoveEye gerade auswertet (mit MoveEyes Rahmen: Personen rot, KI-Objekte farbig mit
Prozent, Bewegung weiss), «Soll / Ist» des laufenden Falls, Fall N/M mit Balken, Start, Dauer und Rest, dazu die Bilanz
bisher (Personen erkannt, Tiere / Autos ignoriert, Leerlauf ruhig, Pushes). Nach dem Test bleibt 2 Min. die
Zusammenfassung stehen, dann startet der Simulator wieder. Die Daten schreibt der Test nach `/run/moveeye-test/`
(`fortschritt.json`, `bild.png`; `erkennungstest.py --fortschritt`, Teil `werkzeuge/erkennungstest/fortschritt.py`); das
Testbild (`simulator3d/beilagen_linux/testbild.py`, braucht `python3-tk`) liest sie nur als Daten. Andere Tests (Prüfstand)
zeigen Logo, Text und Dauer.

## Dauerrechnen (ab 3.55.0)

Der HP rechnet **rund um die Uhr**; der Kiosk ist nicht mehr die Hauptsache. Ohne besonderen Auftrag reihum
(`werkzeuge/test_runner/dauer.py`):

1. **Erkennung messen** – main gegen die Version davor (Tag) und aktive `real-erkennung*`-Zweige (letzte 14 Tage), Pläne
   ursache, kriechen, nacht, tier, wind, je **3 Läufe pro Fall**; ist ein Plan für zwei Stände fertig, steht `vergleich.md` im Artefakt.
   Sind alle Stände gemessen, misst es main zusätzlich mit jeder **Variante** (ab 3.60: `bestaetigung2` = doppelte Bestätigung an;
   Pläne ursache, nacht, wind; `erkennungstest.py --variante`, `dauer.py waehlen --varianten keine` schaltet ab, Umgebung
   `MW_DAUER_VARIANTEN`) und schreibt `varianten.md`: Erkennung, Pushes pro Stunde und falsche Pushes pro Stunde nebeneinander.
   Von Hand: Actions → «Erkennung (HP)» → Variante; `bericht.py --varianten standard=A/results.jsonl bestaetigung2=B/results.jsonl`.
   Stürzt der Simulator oder MoveEye ab, sichert der Test das Protokoll (`simulator_absturz_N.log` bzw.
   `motionwatch_absturz_N.log` im Artefakt), startet neu und rechnet beim selben Fall weiter; stürzt es beim selben Fall
   zweimal ab, wird der Fall übersprungen (`uebersprungen.jsonl`, im Bericht). Code 3 = 8 Abstürze in einem Lauf bzw.
   Neustart gescheitert (Grund mit Code/Signal und Ende von `simulator.log` im Job-Protokoll). Code 7 = Stand nicht brauchbar
   (MoveEye-Datei oder Simulator-Paket `simulator3d/MoveEyeSim3D_Linux.zip` fehlt, alte MoveEye-Fassung kennt die
   Start-Optionen nicht): das Paket wird sofort abgeschlossen, nicht dreimal versucht.
2. **KI-Trainingsbilder** – der Simulator macht Bildpakete (YOLO, Vielfalt hoch, alle Szenen), 6 × 150 Bilder pro Paket,
   höchstens 2 Pakete pro Stand von main. Die ZIPs kommen ins Artefakt; fürs Training von Hand ins Release «ki-daten»
   ziehen (`ki_training/README.md`). Unter Xvfb (ohne Grafikkarte) braucht ein Szenenwechsel bis rund 1 Min. – so lange
   wartet das Werkzeug (`MW_KI_ANTWORT_S`, `MW_KI_STILL_S`); stürzt der Simulator ab, werden die schon fertigen Bilder
   (ab 10) als Teilpaket gesichert und er wird neu gestartet (Protokoll `simulator_absturz_N.log` im Artefakt; 3-mal
   hintereinander ohne gesicherte Bilder = Schluss). Geht es nicht weiter,
   steht der Grund im Job-Protokoll (`::error::`, dazu das Ende von `dauer.log`) und in `fehler.txt` – nicht mehr nur
   «Code 1». Grafik: normal (`MW_KI_GRAFIK=lite` zum Ausprobieren).
3. **Langzeittest** – MoveEye und Simulator 3 Std. im Leerlauf (Nacht, Tag, Nacht mit Regen, Dämmerung je 30 Min.):
   Abstürze, Speicher (und wie er wächst), Fehlalarme pro Nacht, Bilder/s; einmal pro Tag.

Ein Lauf rechnet höchstens 3 Std. (`stunden`) und startet dann selbst den nächsten; der Zeitplan (alle 30 Min.) springt ein,
wenn nichts läuft. Wartet ein Auftrag von Hand (Erkennung (HP), Prüfstand), beginnt kein neues Paket – er kommt zuerst dran.
Gesichert wird pro Fall (Erkennung), pro Bildpaket (KI) bzw. pro Minute (Langzeittest); ein unterbrochener Fall wird beim
nächsten Mal neu gerechnet, nichts anderes geht verloren. Zustand: `/var/lib/mwrunner/dauer/` (die letzten 12 Pakete bleiben).

**Spielen:** Am HP eine Taste drücken oder die Maus bewegen – das Testbild zeigt gross «Spielen?» (Enter oder Klick = ja,
Esc = weiter rechnen); unten rechts steht immer der Knopf «Spielen». Auch Spielen ist: in **MoveEye** im Simulator-Betrieb
den Reiter **Live** bzw. die Sim-Ansicht offen und sichtbar haben (Browser, ebenso das Fenster am Pi: Reiter Live, nicht verkleinert) –
MoveEye meldet das dem HP alle 20 s (`POST /zuschauer` an Port 8761, nur eine Zeitmarke) –, oder ein Handy öffnet die
Spiel-Seite (Port 8770). **Eine Verbindung MoveEye ↔ Simulator allein zählt nicht** (Entscheid Besitzer 03.11.2026: der Pi
bleibt im Simulator-Betrieb dauernd verbunden), die Karte / Seite «HP rechnet» auch nicht. Dann hält der Test in wenigen
Sekunden an, der Test-Simulator ist zu, und der Kiosk-Simulator startet (nie beide zugleich – 4 GB RAM). **3 Min. ohne
Maus, Taste, Controller, Zuschauer und Spieler am Handy** rechnet der nächste Lauf genau dort weiter. Ein Controller
(Gamepad) am HP zählt als Spielen – auch während gerechnet wird (Abschnitt «Controller»).

**Bildschirm:** während des Rechnens schaltet er nach 10 Min. ohne Maus / Taste ab (DPMS), das Testbild zeichnet dann nicht
mehr; Maus oder Taste weckt ihn sofort. Beim Simulator bleibt er an wie bisher.

**Vom Handy zuschauen:** MoveEye → Reiter Simulator → Karte «HP rechnet» (Tipp = ganze Ansicht `/hp`), oder Einstellungen →
Entwickler → «HP rechnet». Nur zuschauen. MoveEye holt die Angaben im eigenen Netz vom HP (`hp_wache.py`, Port 8761, nur
GET, nur private Adressen; mit ufw nur fürs eigene Netz freigegeben) – das Handy redet nie direkt mit dem HP, unterwegs geht
es über den gewohnten Zugang zu MoveEye.

```bash
gh workflow run dauer_hp.yml -R DonElektro/MotionWatch -f arbeit=ki      # eine bestimmte Arbeit jetzt
gh run list -R DonElektro/MotionWatch -w "Dauerrechnen (HP)" -L 5
```

## Controller (PS5 DualSense) am HP

- **Per Kabel (geht immer):** Controller mit USB-C anstecken – Linux kennt ihn von selbst (Treiber `hid-playstation`).
- **Per Bluetooth, ohne Tippen:** Knopf **«Controller koppeln»** – im Testbild (oder Taste **K**), mit Tastatur **Ctrl+Alt+B**; auf Wunsch
  im Kiosk ein kleiner Knopf mit dem Controller-Symbol in einer Ecke (ab Werk aus, weil er über der Leiste des Simulators
  läge; einschalten mit `CONTROLLER_KNOPF=oben-links` o. ä. in `/etc/moveeye-kiosk.conf`, nur sichtbar ohne Controller). Das Fenster zeigt gross:
  **«PS-Taste und Create-Taste gedrückt halten, bis die Leiste schnell blau blinkt»**, sucht 60 s und koppelt den ersten
  Controller von selbst. Ergebnis: «Verbunden ✔», «Kein Controller gefunden» oder «Kein Bluetooth-Adapter gefunden –
  USB-Bluetooth-Stick einstecken oder Controller per USB-C-Kabel anschliessen». Danach genügt die PS-Taste.
- **Verwalten (HP_FASSUNG 7):** dasselbe Fenster zeigt die gekoppelten Controller mit **Akku**, dazu **«Trennen»** und
  **«Vergessen»** (zweimal drücken). Bedienen mit Maus / Finger, Tastatur (Pfeile, Enter, Esc) oder dem Controller selbst
  (Steuerkreuz, ✕ = wählen, ○ = zurück). Ist schon ein Controller verbunden, öffnet der Knopf zuerst diese Liste.
  Gekoppelt werden nur Gamepads: DualSense, DualSense Edge, DualShock 4, Xbox-Controller (Hersteller-Kennung bzw. Name und
  Geräteklasse) – nie Tastaturen, Kopfhörer, Handys.
- **Kein Bluetooth im HP?** (Stand HP-Diagnose 11.11.2026: kein Adapter.) Einen **USB-Bluetooth-Stick** einstecken – mehr
  braucht es nicht (der Dienst schaltet ihn von selbst ein, auch nach jedem Start). Geeignet: Sticks mit Bluetooth 5.0–5.3
  und Chip **Realtek RTL8761B / RTL8761BU** (die meisten «BT 5.0 / 5.1»-Sticks für ~10–15 CHF) oder Intel; Treiber `btusb`
  und Firmware (`linux-firmware`) sind in Linux dabei. Meiden: sehr billige «CSR 4.0»-Sticks (Nachbauten des CSR8510, oft
  wacklig) und Sticks ganz ohne Angabe zum Chip. Vorne am HP einstecken (freie Sicht zum Controller), nicht direkt neben
  einem USB-3-Gerät.
- **Spielen:** jede Taste und jede deutliche Stick-Bewegung zählt als Spielen – per Kabel und per Bluetooth gleich
  (`hp_wache.py` liest `/dev/input/js*`); das Rechnen hält an, der Simulator startet. Auch langsam geschobene und gehaltene
  Sticks zählen (gehalten höchstens 10 Min. ohne andere Eingabe). **Koppeln ist kein Spielen:** solange das Fenster offen
  ist, zählen Tasten am Controller nicht; ein verbundener, aber unbenutzter Controller zählt nie. Nach 20 Min. ohne Eingabe
  werden Bluetooth-Controller getrennt (schont den Akku; die PS-Taste verbindet wieder). Das Touchpad des Controllers ist im
  Kiosk keine Maus (udev-Regel). Der Simulator kennt den DualSense über die eingebaute SDL-Liste von Godot 4.3 (USB und
  Bluetooth), Tasten wie beim Xbox-Controller (Kreuz = A, Kreis = B, Viereck = X, Dreieck = Y, Create = Select, Options = Start).
- **Sicherheit:** der Kiosk-Benutzer bekommt kein root, kein sudo, keine polkit-Regel. Er legt nur **leere Dateien**
  `/run/moveeye-spiel/controller_*` an (es zählt nur der Name: `koppeln`, `abbrechen`, `liste`, `trennen.<Kürzel>`,
  `vergessen.<Kürzel>`, `ruhe`); die Pfad-Einheit `moveeye-controller-koppeln.path` startet dann den Dienst
  `moveeye-controller-koppeln.service` (root, `controller_koppeln.sh`). Das Kürzel stammt aus der Liste des Dienstes und gilt
  nur für Gamepads. Der HP selbst wird nicht sichtbar gemacht. Für den Bildschirm: `/run/moveeye-controller/status.json` und
  `liste.json` (feste Texte, keine Adressen, keine Namen aus dem Funk).
- **Von Hand / prüfen:** `sudo /usr/local/lib/moveeye-kiosk/controller_koppeln.sh`, Protokoll `journalctl -u
  moveeye-controller-koppeln`; aus der Ferne Actions → «HP-Diagnose» (Abschnitte «Bluetooth / Controller» und
  «Bluetooth-Hardware»: rfkill, lsusb, lspci, Treiber, Eingabegeräte). Eingerichtet wird alles von `moveeye-hp-update`
  (bluez, rfkill, usbutils, pciutils; fehlt der Treiber `hid-playstation` oder `btusb`: `linux-modules-extra` des Kerns;
  udev-Regel `/etc/udev/rules.d/71-moveeye-controller.rules`).
- **Test:** `bash werkzeuge/test_runner/controller_test.sh` (Ersatz-bluetoothctl, Ersatz-Controller, Ersatz-Tk). Das echte
  Koppeln mit dem echten Controller kann nur am HP geprüft werden.

## Ausschalten und Browser am HP (HP_FASSUNG 8)

Im Simulator am HP gibt es unten im Bedienfeld die Karte **«Simulator-PC»** (nur im Kiosk des HP – `kiosk_sitzung.sh` setzt
dafür `MOVEEYE_HP_KIOSK`): **«🎮 Controller koppeln»**, **«🌐 Browser»**, **«⏻ Ausschalten …»**.

- **Ausschalten:** Herunterfahren · Neu starten · Neu starten ins BIOS – jedes mit Rückfrage im Simulator. «Ins BIOS»
  erscheint nur, wenn der HP mit UEFI gestartet ist und die Firmware es kann; sonst steht dort «beim Einschalten Esc, dann
  F10». **Läuft ein Test**, steht «Test läuft – trotzdem ausschalten?»: der Job des Runners wird dann wie jeder Dienst
  beendet (auf GitHub «abgebrochen»), das Dauerrechnen hat nach jedem ganzen Fall gesichert und rechnet beim nächsten Lauf
  dort weiter. Während ein Test rechnet, zeigt der HP das Testbild: zuerst «Spielen» drücken (der Test hält sauber an), dann
  im Simulator ausschalten.
- **Wie (Rechte):** wie beim Koppeln. Der Simulator ruft `hp_knoepfe.sh aus …` (Benutzer des Kiosks, ohne Rechte); das legt
  nur die leere Datei `/run/moveeye-spiel/aus_herunterfahren` (`aus_neustart`, `aus_bios`) an. Die Pfad-Einheit
  `moveeye-aus.path` startet `moveeye-aus.service` (root, `hp_aus.sh`): drei feste Befehle, es zählt nur der Dateiname. Kein
  sudo, keine polkit-Regel, kein Passwort. `/run` ist nach jedem Start leer, ein Wunsch älter als 2 Min. zählt nicht.
  Protokoll: `journalctl -u moveeye-aus`.
- **Einschaltknopf am Gehäuse:** kurz drücken fährt im Kiosk normalerweise sauber herunter (logind `HandlePowerKey=poweroff`,
  im Kiosk fängt kein Desktop den Knopf ab) – am HP noch nicht nachgeprüft; die HP-Diagnose zeigt die Einstellung
  («Einschaltknopf kurz gedrückt»). Lang drücken (4 s) schaltet hart aus – nur im Notfall.
- **Browser:** öffnet den Browser, der schon installiert ist (Firefox, sonst Chromium; es wird nichts installiert), maximiert
  über dem Kiosk. Oben bleibt die Leiste **«‹ Zurück zum Simulator»**; **Ctrl+Alt+Z** tut dasselbe. Wird der Browser
  geschlossen oder stürzt er ab, ist der Simulator von selbst wieder da. Solange der Browser offen ist, ist der Simulator
  angehalten (kein Ton, keine Rechenlast; der HP hat nur 4 GB) und läuft danach genau dort weiter; der HP gilt als
  «Spielen» (es wird nicht gerechnet). Läuft ein Test, öffnet der Browser nicht. Nicht im Kinder-Modus.
- **Browser und Sicherheit:** eigenes Profil und eigener Download-Ordner in `~/MoveEye-Browser` (nur für den Benutzer des
  Kiosks), Passwörter werden nicht gespeichert, kein Firefox-Konto, nichts wird aus einem anderen Profil übernommen. Der
  Browser läuft als Benutzer des Kiosks: an die Dateien des Test-Runners (`/var/lib/mwrunner`, Rechte 750, Anmeldung des
  Runners) kommt er nicht – das Update prüft das und warnt im Protokoll, falls doch. **Restrisiko:** der Benutzer des Kiosks
  ist das normale Konto des HP. Eine Lücke im Browser oder eine heruntergeladene Datei, die man startet, läuft mit dessen
  Rechten (eigene Dateien, Simulator-Ordner, Knöpfe dieses Kiosks) – nicht als root und nicht als Runner, aber mit dem
  Passwort des Kontos wäre `sudo` möglich. Darum: im Browser des HP keine Passwörter für wichtige Konten (GitHub, Mail, Bank)
  eintippen, nichts Heruntergeladenes starten. ssh und Firewall bleiben unverändert.
- **Kommt der Simulator nicht zurück:** Ctrl+Alt+Z · dann Ctrl+Alt+R (Simulator neu) · dann Ctrl+Alt+D und wieder abmelden ·
  zuletzt den Einschaltknopf kurz drücken (fährt sauber herunter).
- **Test:** `bash werkzeuge/test_runner/hp_knoepfe_test.sh` (Ersatz-systemctl, Ersatz-Browser), Godot:
  `werkzeuge/hp_kiosk_test.gd`. Echtes Ausschalten, BIOS-Start, Firefox über Openbox: nur am HP prüfbar.

## PS5-Brücke und chiaki-ng (HP_FASSUNG 10, ohne Befehle)

Besitzer 20.12.2026 («Befehle eintippen auf dem HP geht sehr schlecht»). Kommt mit Sim 3.111.0 auf den HP:

- **Controller-Recht (udev):** enthält das signierte Simulator-Paket `60-moveeye-ps5-bruecke.rules`, legt `moveeye-hp-update` sie
  nach `/etc/udev/rules.d/` (nur wenn der Inhalt anders ist), dazu `/etc/modules-load.d/moveeye-uinput.conf`, lädt das Modul
  `uinput` und lädt udev neu. Vorher streng geprüft: ausser Kommentaren genau die eine erwartete Zeile (`uaccess`, kein `RUN`,
  kein `MODE`, kein `GROUP`), höchstens 4 KB, keine Verknüpfung - sonst nichts und eine FEHLER-Zeile im Protokoll.
- **Knopf «chiaki-ng installieren»** (Karte «PS5-Brücke» im Simulator): legt nur die leere Wunsch-Datei
  `/run/moveeye-spiel/chiaki_installieren` an. `moveeye-chiaki.path` startet `moveeye-chiaki.service` (root, `hp_chiaki.sh`):
  fehlt `flatpak`, apt-get install flatpak; Flathub systemweit (feste Adresse); `flatpak install --system flathub
  io.github.streetpea.Chiaki4deck`. Immer dasselbe, keine Angaben; es zählt nur der Dateiname (Verknüpfungen / alte Wünsche ohne
  Wirkung). Fortschritt: `/run/moveeye-chiaki/status.json` (root, für alle lesbar), Protokoll: `/var/log/moveeye-hp-update.log`
  (Zeilen «chiaki: …»). Danach heisst der Knopf «chiaki-ng starten» (flatpak run, als Benutzer des Kiosks). Koppeln mit der PS5
  in chiaki-ng (Maus).
- **Nachweis** (HP-Testweg, nur lesen): `python3 werkzeuge/ps5_bruecke_hp_check.py --nach-update`.
- **Test:** `hp_update_test.sh` (Regel, verfälschte Regeln, Einheiten), `hp_knoepfe_test.sh` Teil 7 (`hp_chiaki.sh` mit
  Ersatz-apt-get / -flatpak), Godot: `werkzeuge/ps5_bruecke_test.gd` Teil 15. Echtes Flathub / chiaki-ng-Fenster: nur am HP.

## Pakete für die Tests: ffmpeg, Node.js, Chromium (HP_FASSUNG 9, ohne Befehle)

Der Besitzer tippt dafür nichts (22.11.2026). Es kommt mit dem nächsten Simulator-Release auf den HP:

- **ffmpeg und Node.js** (Radio, Zeitraffer, Funkgerät, Botschaft im Bild, Apple Home): `moveeye-hp-update` prüft nach jedem
  Lauf (alle 15 Min., auch wenn es nichts Neues gibt), ob `ffmpeg` und `node` fehlen, und installiert nur dann die Pakete
  `ffmpeg` bzw. `nodejs` (apt, still, höchstens 15 Min.). Nur wenn der Test-Runner eingerichtet ist; nie, während gespielt wird
  oder ein Test läuft (dann eine Zeile «später», höchstens stündlich). Jede Installation steht im Protokoll
  `/var/log/moveeye-hp-update.log` («Pakete für die Tests installiert: …»). Neu eingerichtete HPs bekommen beides schon von
  `runner_einrichten.sh`.
- **Chromium** (Browser-Tests): lädt der HP-Testweg selbst, ohne sudo, in den Zwischenspeicher des Runners
  (`/var/lib/mwrunner/cache/hp_helfer/ms-playwright`). Ubuntu 26.04 kennt Playwright 1.55 noch nicht: es nimmt den Build für
  Ubuntu 24.04 (`PLAYWRIGHT_HOST_PLATFORM_OVERRIDE`). Fehlen diesem Chromium Bibliotheken (ldd), installiert
  `moveeye-hp-update` sie aus einer festen Liste (CHROMIUM_LIBS in `hp_update.sh`) – nur was fehlt.
- **Python 3.11** wie im CI (Ubuntu 26.04 hat 3.14, dafür gibt es onnxruntime / scipy der Tests nicht): der HP-Testweg holt
  es über uv in den Zwischenspeicher des Runners, ohne sudo.
- Prüfen (wer möchte): `moveeye-hp-update --status` zeigt die letzten Zeilen; ein HP-Testlauf meldet nicht mehr «auf dem HP
  fehlt: node ffmpeg».

Nur falls das automatische Update auf einem HP aus ist (`--entfernen`), von Hand dasselbe:

```
sudo apt-get install -y --no-install-recommends ffmpeg nodejs
```

## 0. Automatisches Update (einmal eintippen)

Am HP (Text-Konsole **Ctrl+Alt+F3** oder SSH), eine Zeile:

```bash
curl -sL github.com/DonElektro/MotionWatch/raw/main/hp | sudo bash
```

Das richtet `moveeye-hp-update` ein und lässt es gleich einmal laufen. Danach schaut der HP **alle 15 Min.** nach, ob gerade
eine **Pause** ist (kein Test, niemand spielt), und prüft dann – höchstens alle 6 Std. und **8 Min. nach jedem Start** – die
neueste **signierte** Version; ist die letzte Prüfung über 20 Std. her, lässt das Dauerrechnen den HP frei, bis sie gelaufen
ist (so mindestens einmal am Tag). Es spielt ein, was sich geändert hat:
Kiosk (`kiosk_sitzung.sh`, Testbild), Haken und Dienst-Einstellungen des Runners, fehlende Pakete, den Simulator im
Kiosk-Ordner und sich selbst (ab 3.55.0 auch `hp_wache.py` und den Ordner `/run/moveeye-spiel`, mit HP_FASSUNG 4 auch
«Controller koppeln»: bluez, Dienst, Ctrl+Alt+B, mit HP_FASSUNG 7 die Liste mit Trennen / Vergessen, den Knopf in der Ecke und die udev-Regel; mit HP_FASSUNG 8 «Ausschalten» und «Browser» (hp_knoepfe.sh, moveeye-aus, Ctrl+Alt+Z); mit HP_FASSUNG 5 den **Bildschirm für die Tests**, siehe unten). Die Anmeldung des Runners
(Token) fasst es nie an. Läuft ein Test oder wird gespielt, wird verschoben (nächster Blick in 15 Min.).
**Ab HP_FASSUNG 6 (08.11.2026):** der Zeitplan schaut jedes Mal kurz in die signierte `versions.json`; nichts Neues: höchstens
stündlich eine Zeile. Gibt es Neues und läuft ein Test, steht jedes Mal eine Zeile mit dem Grund im Protokoll und die Marke
`/var/lib/moveeye-hp-update/wartet` sagt dem Dauerrechnen, kein neues Paket zu starten – das Update kommt zwischen zwei Paketen
dran, spätestens nach 6 Std. auch während eines Tests (Neustarts erst danach). Spielen hat immer Vorrang. Vorher (bis Fassung 5)
prüfte der Zeitplan still nur alle 6 Std. und nur in einer Pause; beim Dauerrechnen kam ein Update so bis zu 20 Std. nicht dran.

Geprüft wird wie beim Pi: Signatur (Ed25519, öffentlicher Schlüssel im Skript) des Eintrags in `versions.json` →
Prüfsumme der Programmdatei → darin die Prüfsumme des Linux-Pakets (`SIM3D_LINUX`) → `MoveEyeSim3D_Linux.zip`, das den
Kiosk und den HP-Teil (`hp/`) enthält. Stimmt etwas nicht, wird nichts eingespielt; ältere Versionen werden abgelehnt.

```bash
sudo moveeye-hp-update --status      # eingespielte Version, nächster Termin, letzte Zeilen des Protokolls
sudo moveeye-hp-update               # jetzt sofort
moveeye-hp-update --pruefen          # nur laden und prüfen, nichts einspielen
sudo moveeye-hp-update --entfernen   # Zeitplan aus (eingespielte Dateien bleiben)
```

Protokoll: `/var/log/moveeye-hp-update.log`. Den Simulator nicht ersetzen: `SIMULATOR=nein` in
`/etc/moveeye-hp-update.conf`. `runner_einrichten.sh` und der USB-Installer richten das Update von selbst mit ein.

## 1. Einrichten (am HP, einmal, etwa 10 Min.)

Am HP eine Text-Konsole öffnen: **Ctrl+Alt+F3**, anmelden als `don`. (Zurück zum Kiosk: Ctrl+Alt+F1 bzw. F7.)
Einfacher ist SSH von einem anderen PC, dann lässt sich der Token einfügen: `ssh don@moveeye-sim`.
Tastatur falsch? `sudo loadkeys ch`. Das Zeichen `~` braucht es nirgends.

```bash
cd /home/don
curl -fLo runner_einrichten.sh https://raw.githubusercontent.com/DonElektro/MotionWatch/main/werkzeuge/test_runner/runner_einrichten.sh
sudo bash runner_einrichten.sh
```

(Vor dem Zusammenführen in main: in der Adresse `main` durch `real-test-runner` ersetzen und
`sudo bash runner_einrichten.sh --zweig real-test-runner` starten.)

Das Skript zeigt, was es tut, und fragt «Fortfahren? (j/n)». Danach fragt es nach dem **Token**:

1. Im Browser: <https://github.com/DonElektro/MotionWatch> → **Settings** → **Actions** → **Runners** →
   **New self-hosted runner**.
2. **Linux** und **x64** wählen. Im Abschnitt «Configure» steht eine Zeile `./config.sh --url … --token XXXX`.
   Nur **XXXX** kopieren (gilt 1 Stunde). Die Befehle «Download» und «Configure» dort **nicht** ausführen – das macht das Skript.
3. Token einfügen bzw. abtippen, Enter. Die Eingabe bleibt unsichtbar und wird nirgends gespeichert.

Danach einmal neu starten, damit der Kiosk die Pause-Funktion kennt: `sudo reboot`.

Optionen: `--bildschirm` erlaubt den Tests, den echten Bildschirm (Grafikkarte HD 4600) statt Xvfb zu benutzen
(Workflow-Eingabe «anzeige: bildschirm»). Das ist schneller, gibt dem Runner-Benutzer aber Zugriff auf die Anzeige –
nur einschalten, wenn am HP nichts anderes als der Kiosk läuft. `--name NAME` für einen anderen Runner-Namen.

**Bildschirm über das HP-Update (HP_FASSUNG 5, Besitzer 08.11.2026):** ohne Eintippen am HP setzt `moveeye-hp-update` in einer
Pause `TEST_BENUTZER=mwrunner` in `/etc/moveeye-kiosk-test.conf` (die anderen Zeilen bleiben) – wie `--bildschirm`. Läuft die
Sitzung des Kiosks, gibt es den Bildschirm sofort frei: als Benutzer des Kiosks `xhost +SI:localuser:mwrunner` (nur dieser
lokale Benutzer, nie `xhost +` für alle); sonst tut es `kiosk_sitzung.sh` beim nächsten Start der Sitzung. Danach geht die
Workflow-Eingabe «anzeige: bildschirm». Zurück: `runner_entfernen.sh` (entfernt die Datei, nimmt die Freigabe zurück).

## 2. Prüfen, ob der Runner online ist

- GitHub → Settings → Actions → **Runners**: `moveeye-hp` steht dort mit **Idle** (grün) bzw. **Active** während eines Jobs.
  «Offline» = HP aus, kein Netz oder Dienst gestoppt.
- Am HP: `systemctl status 'actions.runner.*'` (läuft = «active (running)»), Protokoll:
  `journalctl -u 'actions.runner.*' -n 50`.
- Von einem PC mit `gh`: `gh api repos/DonElektro/MotionWatch/actions/runners --jq '.runners[] | [.name, .status, .busy] | @tsv'`
  (braucht Admin-Rechte am Repository).
- Erster Test: Lauf mit Plan **kurz** (etwa 5 Min., siehe unten).

## 3. Einen Lauf starten und die Ergebnisse holen

Auf GitHub: **Actions → Erkennung (HP) → Run workflow**. Eingaben:

| Eingabe | Bedeutung |
|---|---|
| `stand` | Zweig oder Commit dieses Repositorys (MoveEye und Simulator von diesem Stand), Standard `main` |
| `plan` | `test3` (Test 3, etwa 2–3 Std.), `test3ruhig` (wie Test 3 – gleiche Fälle und Reihenfolge –, aber nach dem Wind-Leerlauf wartet der Test, bis MoveEye die Wind-Regel wieder aus meldet; etwa 25 Min. länger; Zusammenfassung «SUMME|…» am Ende des Job-Protokolls), `alle`, `wind`, `tier`, `kriechen`, `nacht`, `ursache`, `real` (echte Situationen: Dieb ums Zelt, Velo-Diebstahl; 6 Fälle à 2–5 Min.), `kurz` (etwa 5 Min.) |
| `laeufe` | Läufe pro Personenfall, 1–5 (der Simulator wählt die Richtung jedes Mal neu) |
| `simulator` | `paket` (Linux-Paket des Stands, Standard) oder `godot` (aus dem Quelltext – für noch nicht veröffentlichte Simulator-Änderungen; lädt Godot 4.3 einmal) |
| `anzeige` | `xvfb` (Standard) oder `bildschirm` (nur mit `--bildschirm` eingerichtet) |
| `warten` | so viele Minuten auf den HP warten, dann abbrechen (Standard 15) |

Mit `gh` (Besitzer oder Claude):

```bash
gh workflow run erkennung_hp.yml -R DonElektro/MotionWatch -f stand=real-mein-zweig -f plan=test3 -f laeufe=2
gh run list -R DonElektro/MotionWatch -w "Erkennung (HP)" -L 3          # Lauf-Nummer (ID) ablesen
gh run watch -R DonElektro/MotionWatch <ID>                             # zuschauen (optional)
gh run download -R DonElektro/MotionWatch <ID> -D erkennung_<ID>        # Artefakt holen
python3 werkzeuge/erkennungstest/bericht.py erkennung_<ID>/*/results.jsonl --vergleich ALT/results.jsonl
```

**Altes gegen neues KI-Modell** (Plan `kivergleich`, höchstens rund 3 Std.; `kiprobe` = dasselbe in rund 15 Min.): 120 Paare, jeder Fall
direkt nacheinander mit SSD und mit dem neuen Modell (`werkzeuge/erkennungstest/ki_modell.py`: offizielle Datei, feste Prüfsumme;
Programm aus `quelle/` des Stands nur für diesen Lauf gebaut). Infrarot «auto», Kopf fest, echte Dämmerung. Workflow und Stand vom
gleichen Zweig nehmen (`--ref`), solange der Plan nicht auf main ist:

```bash
gh workflow run erkennung_hp.yml -R DonElektro/MotionWatch --ref ZWEIG -f stand=ZWEIG -f plan=kivergleich
```

Im Job-Protokoll am Schluss: `SUMME|alt|…`, `SUMME|neu|…` und `SUMME|paare|…`.

Prüfstand auf dem HP: `gh workflow run pruefstand.yml -R DonElektro/MotionWatch -f rechner=hp -f plaene=quick,night`.
Seine Zeilen in `VERLAUF.md` heissen «HP EliteDesk 800 G1 …» und werden nur mit Läufen vom selben Rechner verglichen.

Im Artefakt `erkennung-<plan>-<nr>`: `results.jsonl` (ein Fall pro Zeile), `ergebnis.json` (Kennzahlen und Angaben zum
Lauf), `bericht.md` (kurzer Bericht, steht auch in der Zusammenfassung), `ablauf.log`, `motionwatch.log`,
`simulator.log`, `bilder/` (Bild beim Erkennen und in der Mitte jedes Falls). Aufbewahrt 30 Tage.

Ist der HP aus, bricht der **Wächter** den Lauf nach `warten` Minuten mit einem Hinweis ab (sonst bliebe er bis zu 24 Std.
in der Warteschlange). Rechnet der HP gerade etwas anderes, wartet der Wächter weiter. Es läuft immer nur ein Job
gleichzeitig; ein dritter Lauf ersetzt einen noch wartenden zweiten.

## 4. Entfernen

```bash
sudo bash /usr/local/lib/moveeye-runner/runner_entfernen.sh
```

Für das Abmelden bei GitHub fragt es nach einem **Entfernen-Token**: GitHub → Settings → Actions → Runners → `moveeye-hp`
→ **Remove** → Token aus der angezeigten Zeile kopieren. Ohne Token (Enter) wird nur am HP entfernt; den Runner danach auf
GitHub von Hand löschen. Entfernt werden Dienst, Haken, Pause-Einstellung, Benutzer `mwrunner` und `/var/lib/mwrunner`.
Pakete bleiben, der Kiosk läuft wie vorher.

## 5. Sicherheit (öffentliches Repository)

Ein eigener Runner an einem öffentlichen Repository führt Code aus GitHub auf dem HP aus. Darum:

- **Einstellung auf GitHub (bitte einmal setzen):** Settings → Actions → General → «Fork pull request workflows from outside
  collaborators» → **Require approval for all outside collaborators** (je nach Stand von GitHub auch «Approval for running
  fork pull request workflows from contributors» → «Require approval for all external contributors»). So startet ein Pull-Request von Fremden nie von
  selbst einen Workflow.
- Die Workflows für den HP laufen **nur** von Hand (`workflow_dispatch`), nach Zeitplan oder bei Push auf `main` – **nie**
  bei `pull_request` oder `pull_request_target`. Jeder Job hat `if: github.repository_owner == 'DonElektro'` (in Forks läuft nichts).
- Der Haken vor jedem Job lehnt zusätzlich alles ab, was nicht von Hand, nach Zeitplan oder per Push kommt, und Workflows,
  die nicht vom Stand `main` stammen (`/etc/moveeye-runner.conf`, `ERLAUBTE_REFS`). Welcher Code getestet wird, wählt die
  Eingabe `stand` – nur Zweige und Commits dieses Repositorys, keine Commits aus Forks oder Pull-Requests.
- Der Runner läuft als eigener Systembenutzer **`mwrunner`** ohne sudo, ohne Passwort und ohne Anmeldung, im Dienst mit
  `NoNewPrivileges`, ohne Zugriff auf `/home` (`ProtectHome`), `/usr` und `/etc` nur lesend, höchstens etwa 3,4 GB RAM.
- Nach jedem Job wird der Arbeitsordner geleert; der Token wird nie gespeichert (nur der Runner selbst hält seine eigenen
  Zugangsdaten in `/var/lib/mwrunner/runner`, lesbar nur für `mwrunner`).
- Keine Geheimnisse in diesen Workflows: der Signierschlüssel kommt nie auf einen Testrechner.
- Nicht mehr gebraucht? Entfernen (Abschnitt 4) oder auf GitHub den Runner löschen – dann läuft dort nichts mehr.
