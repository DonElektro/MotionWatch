# PS5-Brücke (Beilage des Simulators, Windows)

Die Brücke holt das Bild der PS5 aus dem Fenster von **chiaki-ng** (Remote Play) für MoveEye und gibt die Eingaben des
Controllers, der an MoveEye hängt, als virtuellen PS4-Controller (DualShock 4) an chiaki-ng weiter.
Normalerweise startet und stoppt der Simulator sie selbst (Karte «PS5» im Simulator). Vertrag: `docs/PS5_Bruecke_Schnittstelle.md`.

Im Simulator-Paket liegt sie unter `MoveEyeSim3D/ps5_bruecke/ps5_bruecke.exe`.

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
