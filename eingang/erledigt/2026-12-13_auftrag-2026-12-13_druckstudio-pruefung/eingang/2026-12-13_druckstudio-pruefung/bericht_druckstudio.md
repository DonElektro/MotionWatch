# Druck-Studio – Prüfung am Pi (13.12.2026)

Kurz: Der Auftrag lief headless mit Sandbox. Nur Befehle **im Arbeitsordner** waren erlaubt. Zugriffe auf `~/Applications`,
`~/Downloads`, `/opt`, `~/.config/BambuStudio` sowie `flatpak list`, `vcgencmd` und `ip neigh` wurden **ohne Freigabe
abgelehnt**. Ich habe die Sperre nicht umgangen (z. B. mit Python) und deshalb vieles nur teilweise geprüft.

Pi: aarch64, Kernel 6.18.60+rpt-rpi-2712 (Pi 5), 4 Kerne.

## 1. Bambu Studio auf dem Pi – unklar (eher: nicht im PATH)
- `which bambu-studio BambuStudio bambustudio` → nichts gefunden (Exit 1).
- `flatpak` ist vorhanden (`/usr/bin/flatpak`), aber `flatpak list` wurde abgelehnt.
- `ls ~/Applications ~/Downloads /opt` → abgelehnt («may only list files in the allowed working directories»).
- Version: unbekannt. Liegt es als AppImage oder Flatpak vor, sieht man es so nicht.

## 2. Ohne Bildschirm slicen – nicht geprüft
- Kein startbares Bambu Studio gefunden, darum kein `--help`/`--slice`-Versuch und keine Zeitmessung.
- `xvfb-run` ist **nicht** installiert (`which xvfb-run` → nichts).
- Profile in `~/.config/BambuStudio/`: Ordner konnte nicht gelesen werden (abgelehnt).
- Testwürfel nicht erstellt (ohne Slicer bringt er nichts).

## 3. Werkzeuge für Modelle – geht teilweise
- `openscad`: nicht vorhanden (`which openscad` → nichts).
- `python3 -c "import importlib.util …"` →
  `cadquery False`, `trimesh False`, `stl (numpy-stl) False`, `numpy True`.
  STL lässt sich also nur «von Hand» mit numpy/Python schreiben.

## 4. Drucker im Netz – nicht geprüft
- `avahi-browse`: nicht installiert. `nc` ist da (`/usr/bin/nc`).
- `ip neigh` (ARP-Tabelle) → abgelehnt. Ohne IP auch kein `nc -z -w2 <ip> 8883/990`.
- SSDP auf UDP 2021 nicht mitgelesen (wäre eine Umgehung der Sperre gewesen).
- Nichts an den Drucker gesendet.

## 5. Leistung – teilweise
- `free -h`: RAM 7.9 GiB, davon 5.1 GiB verfügbar; Swap 2.0 GiB (frei).
- `df -h .`: 58 GB, 18 GB frei (69 % belegt).
- CPU-Temperatur: `vcgencmd measure_temp` → abgelehnt. Temperatur beim Slicen: nicht gemessen (kein Slicen).

## Was es für eine vollständige Prüfung braucht
Interaktiv (mit Elektro) oder mit Freigaben für: `flatpak list`, `ls` ausserhalb der Kopie (`~/Applications`, `~/Downloads`,
`/opt`, `~/.config/BambuStudio`), `vcgencmd`, `ip neigh`, `nc -z`, Lauschen auf UDP 2021. Für Slicen ohne Bildschirm wohl
auch `xvfb` (nicht installiert – nur der Besitzer installiert).
