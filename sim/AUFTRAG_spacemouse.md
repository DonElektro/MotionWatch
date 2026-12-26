# Auftrag: SpaceMouse Pro als zusätzliche Steuerung (freigegeben, Nr. sim-36, geändert mit Nr. sim-39, nur Bauen und Testen)
Zuerst alle Regeln lesen (Kurzregeln, `REGELBLATT.md` für Helfer). **Noch nicht beginnen.** Start, **sobald der Film zu den Pflanzen (sim-37) fertig ist und dort auf den Besitzer gewartet wird**; dafür braucht es keine Meldung des Haupt-Chats. Die Probe am Laptop entfällt (Nr. sim-39). Wählt der Besitzer beim Film, geht die Arbeit an den Pflanzen daneben weiter.

## Entscheide des Besitzers (sinngemäss, Wortlaut in der Zentrale)
- Gerät: 3Dconnexion SpaceMouse Pro, USB-Kabel. Zwei Funktionen, jede einzeln ein- und ausschaltbar, jede mit eigenen Reglern: Tempo, Totzone, hoch / runter umkehren.
  1. **Ansicht:** Kappe schieben und drehen bewegt die Ansicht, Taste FIT setzt sie zurück. Gilt auch im Roboter-Labor: drehen = kreisen, schieben = verschieben, wie heute mit zwei Fingern; danach folgt die Kamera dem Roboter erst wieder nach FIT.
  2. **Kopf und Rover:** drehen und kippen = Kopf, schieben = Rover. Tasten 1–4 = Licht, IR, Foto, Folgen wie A / B / X / Y.
- MENU wechselt zwischen 1 und 2, der Bildschirm zeigt kurz, was aktiv ist. Ausgeschaltetes wird übersprungen. Im Labor gilt immer die Ansicht.
- **Der Roboter wird NICHT gesteuert** (Körper verschieben fällt weg).
- Einstellungen bei den Controller-Reglern (Mover › Controller), als eine einklappbare Gruppe «SpaceMouse». Der normale Controller bleibt unverändert und geht daneben weiter. Ohne SpaceMouse ändert sich nichts.
- Hilfsprogramm als Beilage wie bei der PS5-Brücke, liest das Gerät direkt über USB. Zuerst Windows, danach der Simulator-PC (Linux). Browser-Version vorerst weglassen.
- Freigabe des Geräts am Simulator-PC ohne Tippen für den Besitzer.

## Ersatz für die Probe (Nr. sim-39, 27.12.)
- **Zeile «Gerät erkannt»** in der Gruppe «SpaceMouse»: Live-Werte aller sechs Achsen und Tasten, Knopf **«Werte kopieren»** (Text: Gerät mit Kennung, Achsen mit kleinstem und grösstem Wert, Tasten, Treiber läuft ja / nein, Mausrad-Meldungen, Paketarten, Fassung, System). Der Besitzer schickt diesen Text, wenn etwas klemmt; keine Namen oder Gerätenamen darin.
- **Meldung «Treiber blockiert»:** Mit laufendem 3Dconnexion-Treiber kann das Gerät da sein und trotzdem nichts senden. Lässt es sich nicht öffnen, das klar melden. Kommt nichts an und läuft der Treiber: «Bitte Kappe bewegen. Bleibt alles auf 0, blockiert der Treiber», dazu, was zu tun ist.
- **Meldung «Mausrad»:** Der Treiber kann zusätzlich Mausrad auslösen, das sieht aus wie ein echtes Mausrad. Melden, wenn beides gleichzeitig kommt, mit Abhilfe. Dreht der Besitzer selbst am Rad, kann die Meldung falsch sein, das ist ihm bekannt.
- **Testversion:** Windows-Paket aus dem Prüflauf für den Laptop des Besitzers, mit «So testest du» (3–4 Schritte). Danach anhalten und in `VON.md` melden. Veröffentlicht wird erst nach seinem Test.

## Am Code nachgesehen (26.12., Stand Sim 3.138.0)
- Muster: `beilagen/ps5_bruecke/`, `scripts/ps5_bruecke.gd`, Workflow `ps5_bruecke.yml` (PyInstaller), `windows_paket.sh`, `linux_paket.sh`. Das Hilfsprogramm startet nur, wenn eine Funktion eingeschaltet ist.
- Simulator-PC: `werkzeuge/test_runner/hp_update.sh`, Muster `ps5_uinput()` (HP_FASSUNG 10): udev-Regel aus dem signierten Paket, streng geprüft, nur für genau dieses Gerät (046d:c62b, hidraw, uaccess).
- Ansicht: `main.gd _fly()` (und `explore.gd`), Labor `roboter_labor.gd _camera()` mit `target`, `dist`, `yaw`, `pitch`, `follow`; Höhle `hoehle_labor.gd _kamera()`.
- Tasten: `padmap.gd` (light, ir, photo, follow). Regler: `main_einstellungen.gd`, Gruppe «Mover», sub «Controller» (schon rund zehn Zeilen, darum die Gruppe).
- Neue Skripte, die `roboter_labor.gd` lädt, gehören in `export_presets.cfg` («Roboter-Labor Web»), `roboter_web_test` selbst laufen lassen.
- Der Treiber des Herstellers kann zusätzlich Mausrad auslösen: siehe «Ersatz für die Probe».

## Prüfen und Abgabe
Test mit nachgeahmtem Gerät (wie die Attrappe der PS5-Brücke): alle sechs Achsen, Tasten, Totzone, Umkehren, MENU, Gerät abziehen und wieder einstecken (nichts läuft weiter), Gerät da, aber ohne Daten (Treiber blockiert), Mausrad gleichzeitig mit der Kappe, «Werte kopieren», Controller daneben, ohne Gerät alles wie vorher. Texte in fünf Sprachen, Stil Klassisch, Liste und Kacheln. Geschätzt 2 bis 3 Std. Arbeit, dazu Prüfungen; Dauer im Arbeitsplan notieren. Gestoppt wird mit HALT in `AN.md`. Weicht etwas ab: anhalten und melden.
