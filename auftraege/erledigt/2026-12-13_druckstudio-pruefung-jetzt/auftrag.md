# Auftrag: Druck-Studio – Prüfung am Pi JETZT (mit python3, Erlaubnis des Besitzers)

- **Von:** Koordinator (Claude) im Auftrag des Besitzers, 13.12.2026 11:21 – Besitzer wörtlich: «Ich möchte möglichst schnell eine Antwort, ob es geht oder nicht» und «Ich wähle Variante eins» (Auftrag auf main, der dem Pi-Claude die Lese-Prüfungen über python3 erlaubt)
- **Budget USD:** 6.00
- **Zeitlimit Min.:** 45
- **Pausiert:** nein
- **Nach:** –
- **Dateien:** keine Änderung an MoveEye; nur der Bericht `eingang/…/bericht_druckstudio.md`

## Erlaubnis des Besitzers (ausdrücklich, nur für diesen Auftrag)

Der 1. Versuch (2026-12-13_druckstudio-pruefung) brach ab, weil Befehle ausserhalb der Kopie gesperrt waren. Der Besitzer erlaubt
für DIESEN Auftrag ausdrücklich, die folgenden **nur lesenden** Prüfungen über `python3` (erlaubt) mit `subprocess` auszuführen.
Weiterhin verboten: etwas installieren, löschen oder ändern ausserhalb der Kopie, sudo, etwas an den Drucker senden, sich am Drucker
anmelden, Netzwerkzugriff ausser den Port-Tests unten. Schreibe dafür ein kleines Skript `druck_pruefen.py` in die Kopie und starte
es mit `python3 druck_pruefen.py`. Das echte Home des Besitzers ist `/home/kevlaschef` (dein HOME zeigt auf die Kopie).

## Was (bekannt: Bambu Studio ist Flatpak `com.bambulab.BambuStudio`, keine eigenen Profile, xvfb fehlt)

1. `flatpak info com.bambulab.BambuStudio` (Version) und `flatpak run com.bambulab.BambuStudio --help` (Zeitgrenze 60 s; gibt es
   --slice / --export-3mf / --load-settings?).
2. Testwürfel 20 mm als ASCII-STL in die Kopie schreiben (Python), dann ohne Bildschirm slicen versuchen:
   `flatpak run --filesystem=<kopie> com.bambulab.BambuStudio --slice 0 --export-3mf <kopie>/wuerfel.gcode.3mf <kopie>/wuerfel.stl`
   (Zeitgrenze 300 s). Falls es Druckerprofile braucht: in /home/kevlaschef/.var/app/com.bambulab.BambuStudio/config/BambuStudio/system
   nach einem Profil «Bambu Lab H2D» suchen (nur Dateinamen nennen) und mit --load-settings versuchen. Dauer messen.
   Kommt eine Ausgabedatei? Grösse? Fehlermeldungen wörtlich, gekürzt (letzte 15 Zeilen). Ohne DISPLAY nicht möglich → so melden.
3. Drucker im Netz: `ip neigh` lesen; für jede IP im lokalen Netz Port 8883 und 990 mit Python-socket (Timeout 1 s) prüfen –
   nur verbinden/schliessen, nichts senden. Drucker = beide offen. Seriennummern/MAC durch «…» ersetzen.
4. `vcgencmd measure_temp` vor und nach dem Slicen, `free -h`.

## Wie testen

Kein Test. Bericht kurz auf Deutsch (Schweiz), ganz oben EIN Satz «Ergebnis: Slicen auf dem Pi geht / geht nicht / teilweise;
Drucker gefunden ja/nein». Je Punkt Befehl + gekürzte Ausgabe. Keine Zugangscodes, Seriennummern, Passwörter.

## Ergebnis (MoveEye)

- fertig · Einsendung `einsendung/2026-12-13_auftrag-2026-12-13_druckstudio-pruefung-jetzt` · Kosten $0.8169 · 13.12.2026 11:27
