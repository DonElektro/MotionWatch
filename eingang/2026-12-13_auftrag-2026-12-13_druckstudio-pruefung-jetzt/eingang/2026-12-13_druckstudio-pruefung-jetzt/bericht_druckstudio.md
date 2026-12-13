# Bericht Druck-Studio – Prüfung am Pi (13.12.2026)

**Ergebnis: Slicen auf dem Pi geht teilweise (ohne Bildschirm klappt es, für die H2D aber nur mit selbst aufgelösten Profilen und mit Fehlermeldungen im G-Code); Drucker gefunden: nein.**

Alle Prüfungen liefen über `python3 druck_pruefen.py <schritt>` (Schritte: sys, info, slice, slice_profil, netz). Nur gelesen, nichts installiert, nichts an einen Drucker gesendet. MAC-Adressen sind durch «…» ersetzt.

## 1. Bambu Studio

`flatpak info com.bambulab.BambuStudio`
```
Version: 2.8.2.61 Public Release   Arch: aarch64   Origin: flathub   Installed: 1.2 GB
Runtime: org.gnome.Platform/aarch64/50
```
`flatpak run com.bambulab.BambuStudio --help` → Exit 0, 4.7 s, läuft **ohne DISPLAY**.
Optionen vorhanden: `--slice` ja, `--export-3mf` ja, `--load-settings` ja, `--load-filaments` ja, `--outputdir` ja
(dazu `--load-filament-ids`, `--arrange`, `--orient`, `--export-png`, `--mstpp` …).

## 2. Slicen ohne Bildschirm (Testwürfel 20 mm, ASCII-STL, 1483 Bytes)

| Versuch | Ergebnis |
|---|---|
| a) ohne Profile (`--slice 0 --export-3mf … wuerfel.stl`) | Exit 139 (Absturz), 0.4 s, keine Datei. Meldung: `X11: The DISPLAY environment variable is missing` / `glfwInit return error, code 65550` |
| b) H2D-Systemprofile direkt (`Bambu Lab H2D 0.4 nozzle.json` + `0.20mm Standard @BBL H2D.json`, Filament `Bambu PLA Basic @BBL H2D.json`) | Exit 190, 0.2 s, keine Datei: `plate 1 : some filaments can not be mapped under auto mode for multi extruder printer` / `run found error, return -66` (auch mit `--filament-map-mode Manual --filament-map 1` bzw. `1,1` gleich, nur «manual mode») |
| c) Gegenprobe X1 Carbon (Systemprofile, 1 Düse) | **Exit 0, 0.3 s, `wuerfel.gcode.3mf` 47 731 Bytes, darin `plate_1.gcode` 214 545 Bytes.** Die DISPLAY-Meldung kommt, ist aber nur fürs Vorschaubild (glfw) – kein Abbruch. Aber: Gewicht leer, `printer_model_id` leer → Profile nicht vollständig (Vererbung nicht aufgelöst). |
| d) H2D mit **aufgelösten Profilen** (Python löst `inherits`/`include` auf, volle JSON in `profile_flach/` der Kopie) | **Exit 0, 0.3 s, `wuerfel.gcode.3mf` 45 692 Bytes, `plate_1.gcode` 281 688 Bytes**, Zeit-Prognose 845 s, 3.69 g PLA. Aber 1118 Zeilen Log mit Fehlern, und im G-Code stehen `T65535` und `T65279`; `printer_model_id` leer. |

Letzte Zeilen von d) (gekürzt):
```
[error] get_config_index, Line 1176: could not found group_nozzle_info corresponding to filament_id 1, layer_id 99   (viele Male)
[error] Invalid T command (T65535).
[error] Invalid T command (T65279).
[error] error_code 65550, description: X11: The DISPLAY environment variable is missing
[error] glfwInit return error, code 65550
-> Exit 0, Dauer 0.3 s
```

H2D-Profile in `/home/kevlaschef/.var/app/com.bambulab.BambuStudio/config/BambuStudio/system/BBL/machine` (gleich auch im Flatpak unter `files/share/BambuStudio/profiles`):
`Bambu Lab H2D.json`, `Bambu Lab H2D 0.2 nozzle.json`, `Bambu Lab H2D 0.4 nozzle.json`, `Bambu Lab H2D 0.6 nozzle.json`, `Bambu Lab H2D 0.8 nozzle.json`, dazu die «Pro»-Varianten und «… template …»-Dateien (G-Code-Bausteine, von der CLI als `unsupported` abgelehnt). 64 Prozess- und 744 Filament-Profile für H2D/H2DP.

**Fazit 2:** Der Slicer selbst läuft ohne Bildschirm und schnell (Würfel < 1 s). Kein xvfb nötig. Für die H2D (2 Düsen) fehlt aber die Düsen-/Extruder-Zuordnung: der G-Code für die H2D ist so **nicht sicher druckbar** (ungültige T-Befehle, Modell-ID leer). Nicht an den Drucker senden, bevor das gelöst ist.

## 3. Drucker im Netz

`ip neigh` → 12 IPv4-Nachbarn in 192.168.1.x (wlan0), davon 3 REACHABLE, Rest STALE/INCOMPLETE.
Port 8883 und 990 (Timeout 1 s, nur verbinden/schliessen): **bei allen 12 zu** → kein Drucker gefunden.
Hinweis: `ip neigh` kennt nur Geräte, mit denen der Pi kürzlich sprach. Ist der Drucker aus, im Schlaf oder hat der Pi ihn nie angesprochen, fehlt er in der Liste. Kein Netzscan gemacht (nicht erlaubt).

## 4. Temperatur und Speicher

- `vcgencmd measure_temp`: Start 51.6 °C; vor/nach den Slice-Läufen 51.0–53.8 °C (Slicen dauert < 1 s, kaum Erwärmung).
- `free -h`: 7.9 Gi total, 3.0 Gi belegt, 4.9 Gi verfügbar, Swap 2.0 Gi unbenutzt (vorher und nachher gleich).

## Offen / Fragen

1. H2D-Zuordnung: Am besten im Bambu Studio am Bildschirm einmal ein H2D-Projekt (Drucker + Filament) als 3MF speichern und dieses als Vorlage für die CLI nehmen (`… vorlage.3mf` statt STL + Profile) – dann stimmen Düsen-Infos und Modell-ID. Soll ein nächster Auftrag das prüfen?
2. Drucker: Ist die H2D eingeschaltet und im gleichen WLAN (192.168.1.x)? Welche IP zeigt sie am Display (Einstellungen › Netzwerk)? Dann gezielt nur diese IP prüfen.
3. Im LAN-Modus braucht das Senden später den Zugangscode – hier bewusst nicht angefasst.
