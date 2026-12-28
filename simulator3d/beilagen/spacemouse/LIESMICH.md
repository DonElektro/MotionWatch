# SpaceMouse-Hilfsprogramm (Beilage des Simulators, Windows und Linux)

Es liest eine **3Dconnexion SpaceMouse Pro** (USB-Kabel, Kennung 046d:c62b) direkt über USB und meldet dem Simulator Kappe und
Tasten. Der Simulator startet und beendet es selbst, sobald unter **Mover › Controller › SpaceMouse** eine Funktion eingeschaltet
ist. Es spricht nur mit dem Simulator auf demselben PC (127.0.0.1), schreibt nichts ans Gerät und legt keine Datei an.

Im Paket: `MoveEyeSim3D/spacemouse/spacemouse.exe` (Windows) bzw. `MoveEyeSim3D/spacemouse.x86_64` (Linux).

## Bedienung

| | Ansicht | Kopf und Rover |
|---|---|---|
| Kappe schieben | Ansicht verschieben | vor / zurück fahren, seitlich = drehen |
| Kappe drehen und kippen | Ansicht drehen und neigen | Kopf von MoveEye drehen und neigen |
| FIT | Ansicht zurücksetzen | – |
| 1 · 2 · 3 · 4 | – | Licht · IR · Foto · Folgen |

**MENU** wechselt zwischen beiden (ausgeschaltete werden übersprungen). Im Roboter-Labor gilt immer die Ansicht; der Roboter wird
nicht gesteuert.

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
