# Auftrag: Druck-Studio – Prüfung am Pi (Bambu Studio ohne Bildschirm, H2D im Netz)

- **Von:** Koordinator (Claude), Besitzer-Entscheid 13.12.2026 (Projekt «DruckStudio», eigenes Repository, läuft auf dem Pi)
- **Budget USD:** 3.00
- **Zeitlimit Min.:** 60
- **Pausiert:** nein
- **Nach:** –
- **Dateien:** keine Änderung an MoveEye; nur ein Bericht `eingang/…/bericht_druckstudio.md` (in der Einsendung)

## Was

NUR PRÜFEN UND BERICHTEN – nichts an MoveEye ändern, nichts installieren, nichts an den Drucker schicken.

1. **Bambu Studio auf dem Pi:** Wo ist es installiert und wie (Paket, Flatpak, AppImage, selbst gebaut)? `which bambu-studio`,
   `flatpak list | grep -i bambu`, `ls ~/Applications ~/Downloads /opt 2>/dev/null | grep -i bambu`. Version.
2. **Ohne Bildschirm slicen:** gibt es einen Befehlszeilen-Modus (`--help`, z. B. `--slice`, `--export-3mf`, `--load-settings`)?
   Versuch mit einem Testwürfel (20 mm, mit Python als STL schreiben) und, falls vorhanden, den Profilen aus
   `~/.config/BambuStudio/` (nur Namen der Profile nennen, nichts daraus kopieren). Dauer messen. Läuft es ohne `DISPLAY`,
   mit `xvfb-run`, oder gar nicht? Fehlermeldungen wörtlich (gekürzt).
3. **Werkzeuge für Modelle:** ist `openscad` vorhanden? Python-Pakete `cadquery`, `trimesh`, `numpy-stl` importierbar?
4. **Drucker im Netz (nur schauen):** einen Bambu-Drucker im lokalen Netz finden (SSDP-Anzeige auf UDP 2021 mitlesen, oder
   `avahi-browse -a -t` / ARP-Tabelle). Nur IP-Adresse und ob die Ports 8883 (MQTT) und 990 (FTPS) offen sind (`nc -z -w2`).
   KEINE Anmeldung, KEIN Zugangscode, nichts senden.
5. **Leistung:** freier Speicher, CPU-Temperatur während des Slicens.

## Wie testen

Kein Test nötig. Bericht kurz auf Deutsch (Schweiz): je Punkt «geht / geht nicht / unklar» mit dem Befehl und der Ausgabe
(gekürzt). Keine Zugangscodes, Seriennummern, Passwörter oder Kontodaten in den Bericht – die Seriennummer des Druckers
(aus SSDP) durch «…» ersetzen.

## Ergebnis (MoveEye)

- nicht fertig: Nicht fertig: Ohne Freigabe wurden die meisten nötigen Befehle gesperrt. Das betraf alles ausserhalb des Arbeitsordners sowie , und . Ich habe die Sperren nicht · Einsendung `einsendung/2026-12-13_auftrag-2026-12-13_druckstudio-pruefung` · Kosten $0.2479 · 13.12.2026 04:11
