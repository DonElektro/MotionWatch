# PS5-Brücke (Beilage des Simulators, Windows und Linux)

Die Brücke holt das Bild der PS5 aus dem Fenster von **chiaki-ng** (Remote Play) für MoveEye und gibt die Eingaben des
Controllers, der an MoveEye hängt, als virtuellen PS4-Controller (DualShock 4) an chiaki-ng weiter.
Normalerweise startet und stoppt der Simulator sie selbst (Karte «PS5» im Simulator). Vertrag: `docs/PS5_Bruecke_Schnittstelle.md`.

Im Simulator-Paket liegt sie unter `MoveEyeSim3D/ps5_bruecke/ps5_bruecke.exe` (Windows) bzw. `MoveEyeSim3D/ps5_bruecke.x86_64`
(Linux, ab Sim 3.110.0 – Linux-Teil siehe unten, Abschnitt «Linux»).

## 1. chiaki-ng einrichten (machst du selbst)

1. chiaki-ng für Windows von der offiziellen Seite (GitHub «streetpea/chiaki-ng», Releases) installieren.
2. An der PS5: Einstellungen → System → Remote Play → «Remote Play aktivieren».
3. chiaki-ng starten, die PS5 suchen lassen, «Registrieren» und mit dem PSN-Konto und dem Code von der PS5 koppeln
   (Einstellungen → System → Remote Play → «Gerät koppeln»). Zugangsdaten nur in chiaki-ng eingeben, nie in MoveEye oder hier.
4. Einmal verbinden und prüfen, dass das Spielbild im chiaki-ng-Fenster erscheint.

## 2. ViGEmBus installieren (für die Steuerung)

1. «ViGEmBus» (Treiber für virtuelle Controller, GitHub «nefarius/ViGEmBus», Releases) installieren, danach Windows neu starten.
2. Ohne ViGEmBus läuft die Brücke trotzdem – nur das Bild geht dann, `/status` zeigt `"pad":"kein_vigem"`.
3. Beim ersten Start fragt die Windows-Firewall: **Private Netzwerke erlauben** (MoveEye schickt die Steuerung über das
   WLAN an den Laptop, UDP-Port 8771). Das Bild bleibt auf dem Laptop (nur 127.0.0.1).

## 3. Von Hand testen

In einer Eingabeaufforderung im Ordner `ps5_bruecke`:

```
ps5_bruecke.exe --port-bild 8772 --port-steuer 8771 --schluessel 0123456789abcdef --breite 1280 --hoehe 720 --fps 10 --fenster "chiaki"
```

(Der Schlüssel hier ist nur zum Testen – im Betrieb erzeugt ihn der Simulator bei jedem Start neu.)

- **Bild:** im Browser `http://127.0.0.1:8772/stream.mjpg` öffnen. Läuft chiaki-ng, siehst du das Spiel; sonst ein graues
  Bild «PS5: chiaki-ng nicht gefunden». Das chiaki-ng-Fenster darf hinter anderen Fenstern liegen, aber nicht minimiert sein.
- **Zustand:** `http://127.0.0.1:8772/status` zeigt `fenster`, `fps`, `bild`, Pakete der Steuerung und `pad`.
- **Steuerung:** in MoveEye den Controller verbinden und «PS + Options» 1 s halten → Durchreichen an. In chiaki-ng
  muss der virtuelle Controller erscheinen; Sticks und Tasten bewegen das Spiel. Kommt 0,5 s nichts, lässt die Brücke alles los.
- **Beenden:** Fenster schliessen (oder der Simulator ruft `POST /ende`).

## Mögliche Probleme

- **Schwarzes Bild:** manche Grafikeinstellungen von chiaki-ng lassen sich nicht im Hintergrund aufnehmen. Dann das
  chiaki-ng-Fenster sichtbar lassen (nicht überdecken) – die Brücke nimmt dann den Bildschirmbereich auf.
- **Steuerung kommt nicht an:** ViGEmBus installiert? Firewall erlaubt? In chiaki-ng unter Einstellungen den Controller prüfen.
- **«Port belegt»:** eine alte Brücke läuft noch – die neue bittet sie selbst ums Beenden; sonst im Task-Manager beenden.
- `letztes_ms` in `/status` ist `-1`, solange noch kein gültiges Steuerpaket kam.

## Linux (ab Sim 3.110.0, z. B. der HP)

Gleiche Funktionen und gleiche Schnittstelle wie unter Windows. Der Simulator startet `ps5_bruecke.x86_64` neben
`MoveEyeSim3D.x86_64` selbst (Karte «PS5»). Statt ViGEmBus braucht Linux **Schreibrecht auf /dev/uinput**.

**Am Simulator-PC des Projekts (HP, ab Sim 3.111.0) ohne Befehle:** die udev-Regel richtet `moveeye-hp-update` beim Update
selbst ein (nur aus dem signierten Paket), und in der Karte «PS5-Brücke» installiert der Knopf **«chiaki-ng installieren»**
chiaki-ng über Flathub (der Dienst `moveeye-chiaki`, Fortschritt in der Karte); danach startet derselbe Knopf chiaki-ng. Die Karte
zeigt auch «Controller-Recht: ok / fehlt». Koppeln mit der PS5 dann in chiaki-ng (Maus). Auf anderen Linux-PCs:

1. **chiaki-ng** installieren (Flatpak «io.github.streetpea.Chiaki4deck» oder AppImage von GitHub «streetpea/chiaki-ng») und wie
   oben in Abschnitt 1 mit der PS5 koppeln.
2. **udev-Regel einrichten** (einmal, mit sudo – MoveEye selbst macht das nie). Im Simulator-Ordner:

   ```
   sudo cp 60-moveeye-ps5-bruecke.rules /etc/udev/rules.d/
   echo uinput | sudo tee /etc/modules-load.d/moveeye-uinput.conf
   sudo modprobe uinput && sudo udevadm control --reload-rules && sudo udevadm trigger --name-match=uinput
   ```

   Danach ab- und wieder anmelden. Die Regel gibt das Recht nur dem Benutzer, der am Bildschirm angemeldet ist («uaccess»).
   Ohne Regel läuft die Brücke trotzdem – nur das Bild geht, `/status` zeigt `"pad":"kein_uinput"`.
   Entfernen: `/etc/udev/rules.d/60-moveeye-ps5-bruecke.rules` und `/etc/modules-load.d/moveeye-uinput.conf` löschen.
3. **Bild:** Auf **X11** (Linux Mint, Kiosk des HP) nimmt die Brücke das chiaki-ng-Fenster direkt auf, ohne Frage.
   Auf **Wayland** versucht sie zuerst das chiaki-Fenster über XWayland; geht das nicht, fragt der Desktop **einmal**, welches
   Fenster geteilt werden soll («Bildschirmfreigabe») – chiaki-ng wählen. Kann der Desktop sich die Wahl merken, fragt er beim
   nächsten Mal nicht mehr (Token in `~/.config/motionwatch/ps5_bruecke_freigabe.token`, löschen = wieder fragen). Dafür braucht
   es `python3-gi`, `gir1.2-gstreamer-1.0` und `gstreamer1.0-pipewire`. Fehlt etwas oder wird die Freigabe abgelehnt: graues
   Testbild, Grund in `/status` unter `"fehler"`; Brücke aus und wieder an, um es nochmals zu versuchen.
4. **Steuerung:** In chiaki-ng erscheint ein «PS4 Controller» (Sony Interactive Entertainment Wireless Controller). Die
   Firewall (falls `ufw` an ist) muss UDP 8771 aus dem eigenen Netz erlauben: `sudo ufw allow from 192.168.0.0/16 to any port 8771 proto udp`.

Von Hand testen: im Simulator-Ordner

```
./ps5_bruecke.x86_64 --port-bild 8772 --port-steuer 8771 --schluessel 0123456789abcdef --breite 1280 --hoehe 720 --fps 10 --fenster "chiaki"
```

Prüfung auf dem HP (meldet Sitzungsart, Rechte auf /dev/uinput, Pakete, Bild): `python3 werkzeuge/ps5_bruecke_hp_check.py`.

### Mögliche Probleme (Linux)

- **Touchpad-Klick:** Die eingebaute Zuordnung von SDL (die chiaki-ng nutzt) kennt für diesen Controller keinen Touchpad-Knopf.
  Er kommt als zusätzliche Taste (b13) an; falls chiaki-ng ihn nicht nimmt, chiaki-ng mit dieser Umgebungsvariable starten:
  `SDL_GAMECONTROLLERCONFIG="030000004c050000cc09000011810000,PS4 Controller,a:b0,b:b1,back:b8,dpdown:h0.4,dpleft:h0.8,dpright:h0.2,dpup:h0.1,guide:b10,leftshoulder:b4,leftstick:b11,lefttrigger:a2,leftx:a0,lefty:a1,rightshoulder:b5,rightstick:b12,righttrigger:a5,rightx:a3,righty:a4,start:b9,touchpad:b13,x:b3,y:b2,platform:Linux,"`
- **chiaki-ng als Flatpak sieht den Controller nicht:** `flatpak override --user --device=all io.github.streetpea.Chiaki4deck`.
- **Fenster auf einer anderen Arbeitsfläche / minimiert:** dann gibt X11 kein Bild – chiaki-ng sichtbar lassen.
- **Schwarzes Bild:** die Brücke nimmt dann den Bildschirmbereich des Fensters (mss) – das Fenster nicht überdecken.
