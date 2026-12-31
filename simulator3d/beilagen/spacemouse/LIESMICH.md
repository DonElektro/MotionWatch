# SpaceMouse-Hilfsprogramm (Beilage des Simulators, Windows und Linux)

Es liest eine **3Dconnexion SpaceMouse Pro** (USB-Kabel, Kennung 046d:c62b) direkt über USB und meldet dem Simulator Kappe und
Tasten. Der Simulator startet und beendet es selbst, sobald unter **Mover › Controller › SpaceMouse** eine Funktion eingeschaltet
ist. Es spricht nur mit dem Simulator auf demselben PC (127.0.0.1), schreibt nichts ans Gerät und legt keine Datei an.

Im Paket: `MoveEyeSim3D/spacemouse/spacemouse.exe` (Windows) bzw. `MoveEyeSim3D/spacemouse.x86_64` (Linux).

## Bedienung

**Kappe:** Ausserhalb des Roboter-Labors bewegt sie ohne gehaltene Taste die Ansicht. Halten und die Kappe bewegen, Loslassen heisst
immer zurück zur Ansicht, und was fährt, bleibt stehen. **Im Roboter-Labor fährt die Kappe direkt**, ohne eine Taste zu halten:

| Halten | Kappe bewegt draussen | Kappe bewegt im Roboter-Labor |
|---|---|---|
| nichts | Ansicht | den Roboter: schieben = fahren, drehen = lenken |
| ALT | Kopf von MoveEye, hochziehen / runterdrücken = Stange höher / tiefer | Ansicht (umschauen) |
| CTRL | Fahren: der Rover | Blick und Kamera-Arm (Vierbeiner Pro), sonst auch fahren |
| SHIFT | – | Körper des Laufroboters verschieben und neigen |

Dafür muss **Kopf, Rover und Roboter steuern** eingeschaltet sein.

**Tasten:** drei Belegungen, sie wechseln von selbst. Im Bild der Maus sind sie nach Gruppen gefärbt: grün 1 und 2 = Bewegung ·
orange 3 und 4 = Können · blau rechter Block = Ansicht · violett linker Block = Umschalten, was die Kappe bewegt · rot ESC = Stopp oder zurück.

| Taste | Ansicht | Laufroboter (Labor) | Fahrzeug (Labor) |
|---|---|---|---|
| 1 | Licht | Gehen ein / aus, lang: neu aufstellen | langsamer, lang: neu hinstellen |
| 2 | IR-Licht | nächste Gangart, lang: vorherige | schneller, lang: vorherige Lenkart |
| 3 | Foto | Spezialkönnen | nächste Lenkart |
| 4 | Folgen | Power-Mode, lang: Grösse 1 × / 2 × / 4 × | Power-Mode, lang: Grösse 1 × / 2 × / 4 × |
| T | von oben | von oben | von oben |
| F | von vorne, lang: hinten | freie Ansicht | freie Ansicht |
| R | von rechts, lang: links | von der Seite | von der Seite |
| ROLL | um 90° drehen | Roboter-Kamera | Roboter-Kamera |
| ROT | Drehen sperren | Drehen sperren | Drehen sperren |
| FIT | Ansicht zurück | Ansicht zurück | Ansicht zurück |
| ALT kurz | Kopfkamera / frei | Pause | Pause |
| ESC | Erkunden oder Flug beenden | Stopp | Stopp |

**MENU** kurz wechselt: ausserhalb des Labors Ansicht / Fahren (schieben = fahren, drehen = der Mover dreht), im Labor Roboter / Ansicht. **MENU lang** schaltet das kleine
Bild der Maus weiter: vier Tasten und Kappe, alle Tasten, aus. Oben in der Mitte steht, was die Kappe gerade bewegt; antippen wechselt wie MENU. Mit **Eigene Belegung** (gleiche Gruppe) bekommt jede Taste ausser MENU und ESC eine andere Funktion.

**Spiele, Geschichten, Menüs und grosse Fenster:** Die SpaceMouse meldet sich von selbst wie ein normaler Controller.

| SpaceMouse | Controller |
|---|---|
| Kappe schieben | linker Stick: gehen, in Menüs wählen |
| Kappe drehen, kippen | rechter Stick: umschauen (es gilt immer nur die stärkere Bewegung) |
| FIT · ESC | A (OK, springen) · B (zurück) |
| 1 · 2 · 3 · 4 | bei einer Entscheidung Antwort 1 bis 4, sonst X · Y · L2 · R2 |
| SHIFT · CTRL · ALT | L1 · R1 · Select |
| ROT kurz · lang | R3 · L3 |
| T · F · ROLL · R | Steuerkreuz hoch · runter · links · rechts |
| MENU | Start (Pause) |

- **Als Figur in «Frei erkunden»:** schieben = gehen, dabei drehen = lenken (Regler «Lenken», weich bis direkt), im Stehen drehen = umschauen,
  1 = Rennen ein / aus, 2 = Ducken, 3 = Aktion (lang: Camp), 4 = Springen, FIT = Ansicht zurück, ESC = Erkunden beenden.
- **In den Geschichten:** 1 = Rennen (Grossvater lang: Foto), 2 = Ducken (lang: Maggie), 3 = Aktion, 4 = Springen, FIT = A. Als Maggie: 2 = Kristall, 4 = nichts.
  Bei einer Entscheidung wählen 1 bis 4 die Antwort. Die Hinweise nennen die Tasten der SpaceMouse, solange sie zuletzt benutzt wurde.
- **Zeiger:** Auf der Karte, im Planer, bei «Bauen», der Patrouille, der Rätselkarte und im Camp-Fenster bewegt die Kappe einen Zeiger. FIT klickt,
  gehalten zieht es, hochziehen und runterdrücken zoomt, ESC schliesst.
- **ESC** öffnet draussen das Menü, wenn gerade nichts zu beenden ist.
- Texte eintippen geht nur mit der Tastatur.

## Mögliche Probleme

- **Alles bleibt auf 0:** Läuft der Treiber von 3Dconnexion (3DxWare), kann er das Gerät für sich behalten. Treiber beenden
  (Task-Manager, Programme mit «3Dx» am Anfang), dann die SpaceMouse aus- und wieder einstecken.
- **Es scrollt oder zoomt zusätzlich:** Der Treiber kann beim Bewegen der Kappe auch Mausrad auslösen. In den Einstellungen von
  3Dconnexion das Mausrad für dieses Programm ausschalten oder den Treiber beenden.
- **Linux, das Leserecht fehlt:** Der Simulator fragt «SpaceMouse einrichten?». Nach dem Klick kommt das Passwort-Fenster von Linux, der
  Rest geht von selbst, höchstens einmal neu einstecken. Er legt dafür genau eine Datei an
  (`/etc/udev/rules.d/70-moveeye-spacemouse.rules`), sie bleibt auch nach Updates. Fehlt das Passwort-Fenster (`pkexec`), steht in
  `70-moveeye-spacemouse.rules`, wie es von Hand geht. Am Simulator-PC kommt die Regel mit dem Update.
- **Linux, die Kappe bewegt den Mauszeiger:** Das schaltet dieselbe Regel ab (nur für dieses Gerät).
- Klemmt etwas: «Werte kopieren» in der Gruppe «SpaceMouse» und den Text schicken (ohne Namen).

## Woher das Format stammt

Berichte, Achsen und Tasten: pyspacemouse 2.2.0 (MIT-Lizenz), Datei `devices.toml`, Eintrag «SpaceMousePro». Bereich −350 … 350:
Descriptor des verwandten SpaceNavigator (https://www.cs.cornell.edu/~curran/articles/space_navigator_quirk). Am echten Gerät
noch nicht geprüft.

Windows nutzt das Paket hidapi 0.16.0 unter der BSD-Lizenz (`LIZENZ_hidapi.txt`), feste Fassung mit Prüfsumme in
`requirements_windows.txt`. Linux braucht kein Zusatzpaket.
