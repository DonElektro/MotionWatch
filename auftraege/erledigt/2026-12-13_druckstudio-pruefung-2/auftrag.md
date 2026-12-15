# Auftrag: Druck-Studio – Prüfung am Pi, 2. Versuch (mit Lese-Rechten)

- **Von:** Koordinator (Claude), Besitzer 13.12.2026 11:03: «Mach das bitte für mich so schnell wie irgendwie möglich.»
- **Budget USD:** 6.00
- **Zeitlimit Min.:** 60
- **Pausiert:** nein
- **Lesen erlaubt:** ja
- **Nach:** –
- **Dateien:** keine Änderung an MoveEye; nur der Bericht `eingang/…/bericht_druckstudio.md`

## Was

NUR PRÜFEN UND BERICHTEN – nichts an MoveEye ändern, nichts installieren, nichts an den Drucker schicken. Neu darfst du lesende
System-Befehle (flatpak list/info, `flatpak run com.bambulab.BambuStudio …`, ip neigh, nc -z, vcgencmd, which, free, df, uname,
avahi-browse, ls) und die Ordner ~/.var/app/com.bambulab.BambuStudio, ~/Downloads, ~/Applications, /opt lesen (MoveEye 4.83.0).
Bekannt aus dem 1. Versuch: Bambu Studio ist als Flatpak `com.bambulab.BambuStudio` installiert; eigene Profile gibt es keine
(nur die Standardprofile von Bambu); xvfb fehlt; OpenSCAD/CadQuery/trimesh fehlen.

1. `flatpak info com.bambulab.BambuStudio` (Version) und `flatpak run com.bambulab.BambuStudio --help` (gibt es --slice /
   --export-3mf / --load-settings?).
2. Testwürfel 20 mm als ASCII-STL mit python3 in der Kopie schreiben, dann ohne Bildschirm slicen versuchen (für den Bambu Lab H2D,
   Standardprofil aus dem System-Ordner des Flatpaks unter ~/.var/app/com.bambulab.BambuStudio/config/BambuStudio/system, falls nötig;
   nur Namen nennen). Dauer messen (python3 time). Fehlermeldungen wörtlich, gekürzt. Geht es nicht ohne DISPLAY: so melden.
3. Drucker im Netz: `ip neigh`, `avahi-browse -a -t -r` falls vorhanden; bei Kandidaten `nc -z -w2 <ip> 8883` und `990`. Keine
   Anmeldung, kein Zugangscode, nichts senden. Seriennummern durch «…» ersetzen.
4. `vcgencmd measure_temp` vor und direkt nach dem Slicen, `free -h`.

## Wie testen

Kein Test. Bericht kurz auf Deutsch (Schweiz): je Punkt «geht / geht nicht / unklar», Befehl + gekürzte Ausgabe. Keine Zugangscodes,
Seriennummern, Passwörter oder Kontodaten.

## Ergebnis (MoveEye)

- auf dem Pi nicht ausgeführt (keine Einsendung), überholt durch 2026-12-13_druckstudio-pruefung-jetzt – abgelegt 15.12.2026
