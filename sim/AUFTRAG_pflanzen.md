# Auftrag: Pflanzen im Spiel ruhiger (freigegeben, Nr. sim-37, nur Bauen und Testen)
Zuerst alle Regeln lesen (Kurzregeln, `REGELBLATT.md` für Helfer). **Noch nicht beginnen.** Start, sobald Sim 3.138.0 veröffentlicht ist; der Haupt-Chat meldet es in `AN.md` und weckt. Reihenfolge: vor der SpaceMouse (sim-36).

## Entscheide des Besitzers (sinngemäss, Wortlaut in der Zentrale)
1. **Zuerst der Fehler:** Pflanzen springen bei jeder Windänderung. Überall beheben, auch in den normalen MoveEye-Szenen. Vorher und nachher ein Vergleich auf Fehlalarme.
2. **Dann ein kurzer Film** im Vergleich: heute · Normal ohne Fehler · zwei Stärken von «Ruhig» · Aus. **Hier anhalten:** Der Besitzer wählt die Stärke von «Ruhig» und die Stufe ab Werk (Vorschlag: Normal).
3. **Dann die Einstellung «Pflanzen im Spiel»:** Aus (ganz still) · Ruhig (deutlich kleiner UND langsamer, kein Blattflattern) · Normal. Umschaltbar im Pausenmenü jedes Spiels, mit Controller und Finger, und bei System → Grafik. Wirkt sofort, bleibt gespeichert, beim Umschalten springt nichts.
- Gilt nur beim Spielen, «Frei erkunden» zählt als Spiel. Patrouille mit echter Erkennung: immer Normal. Normale Szenen: Wind bleibt echt.
- Zelte, Tücher, Fahnen, Wasser, Wetter, Windgeräusche und Spielablauf ändern sich nicht.

## Am Code nachgesehen (26.12., Stand Sim 3.138.0)
- **Fehler, nur gerechnet, noch nicht am Bild gesehen:** Die Shader rechnen `sin(TIME * (x + wind/60))`, `main.gd _update_sky()` setzt den böigen Wind alle 0,5 s neu. So springt die Phase um TIME × Δ, immer stärker, je länger der Simulator läuft. Bitte zuerst am Bild bestätigen (kurz nach dem Start und nach 20 Min.).
- **Muster für die Lösung:** `wetter.gd`, `_phase` aufsummiert (bei Tuch und Zelt schon so).
- **Pflanzen-Shader:** foliage, blatt_karten, baum_karten, baum_fern, rinde (+ `baum_wind.gdshaderinc`), gras_halme, halme_nah, grass_wind, grass, `gras_boden.gdshaderinc` (nur Glanz), farn, blumen_streu (bewegt sich auch bei Wind 0).
- **Vorschlag:** ein gemeinsamer Wert für Stärke und aufsummierten Takt für alle (`global uniform`; bisher gibt es keine, Renderer gl_compatibility, darum zuerst im Browser- und Handy-Paket prüfen).
- **Wind direkt gesetzt** (nicht über `wind_fx.gd`): stil_wiese, bergtal_stil_flora, boden_nah, schlucht_optik, simreal, scenes, tal_optik, objects, boden_streu, gelaende, camping_umgebung, main.
- **Pausenmenü:** `padmap.gd pause_schluss()` und `kit_hud.gd` (Zeile 315), Muster `y_schalter()`. **Einstellungen:** `main_einstellungen.gd` bei `ui_stil`, speichern über die KEEP-Liste in `main.gd`.
- **«Spielen» erkennen:** `spielbereich.gd playing()` kennt nur zwei Spiele, es braucht eine gemeinsame Abfrage für alle.
- Neue Skripte, die `roboter_labor.gd` lädt, gehören in `export_presets.cfg`; `roboter_web_test` selbst laufen lassen.

## Prüfen und Abgabe
Test, der mit der alten Fassung rot ist (Sprung bei Windänderung nach langer Laufzeit), Umschalten ohne Sprung, alle Spiele, Patrouille bleibt Normal, normale Szenen unverändert, Bildrate vorher und nachher, Vergleich auf Fehlalarme. Texte in fünf Sprachen, Stil Klassisch, Liste und Kacheln. Geschätzt 1½ bis 2½ Std. Arbeit samt Film, dazu rund 80 Min. Prüfungen; Dauer im Arbeitsplan notieren. Gestoppt wird mit HALT in `AN.md`. Weicht etwas ab oder verschlechtern sich die Fehlalarme: anhalten und melden.
