# Auftrag: Simulator startet hell, 12:00 Uhr (freigegeben, Nr. sim-40, nur Bauen und Testen)
Zuerst alle Regeln lesen (kurze Seite und `Teil_Simulator.md`, `REGELBLATT.md` für Helfer). **Start:** sobald der Film zu den Pflanzen (sim-37) fertig ist, **vor** der SpaceMouse (sim-39). **Bündeln** mit den Pflanzen in der nächsten Sim-Version, nicht mit der SpaceMouse.

## Entscheide des Besitzers (sinngemäss, Wortlaut in der Zentrale)
1. Startet der Besitzer den Simulator, lädt er einen neuen Platz oder beginnt er «Frei erkunden», ist es **12:00 Uhr** («Mittag»).
2. Die Tageszeit bleibt danach einstellbar und gilt, bis er wieder einen Platz lädt.
3. Geschichten, Nacht-Runden und andere Spiele mit eigener Uhrzeit bleiben unverändert, auch dunkle Stellen.
4. Der Schalter «Echte Uhrzeit» bleibt. Ist er an, gilt weiter die echte Zeit.
- Freigegeben auch so: Beginnt er «Frei erkunden» nach dem Umstellen, springt es auf 12:00. Anderer Schlafplatz oder Standort im gleichen Platz zählt nicht als neuer Platz, die Zeit bleibt. Auch nach einem Neustart durch ein Update ist es 12:00.

## Am Code nachgesehen (27.12., main 548cf730, nur gelesen)
- **Nicht in `set_scene()` einbauen** (läuft auch beim Neuaufbau). Eine kleine Funktion, z. B. `platz_laden(id)`: ohne `real_time` erst `set_hour(12.0)`, dann `set_scene(id)`. Nur an diesen Stellen: `main_einstellungen.gd` 173 und 176 (Szene, Platz), `handy.gd _pick_scene`, `kids.gd` 256, `templates.gd` 283 und 322, `main.gd place_loaded` (dort vorsichtig: wird beim Start auch aus dem Speicher gerufen), `spielbereich.gd start_adventure` nur im Zweig ohne Haken, `main_steuerung.gd` «scenario» nur **ohne** `solo` (mit `solo` sind es Übungen von MoveEye). Bitte selbst nachzählen, ob eine Stelle fehlt.
- **«Frei erkunden»:** `explore.frei_erkunden()` wird auch von `horror_spiel.gd` 251 und `bergtal_aussicht.gd` 156 gerufen. Darum an den Knöpfen setzen (`spielbereich.gd` frei und frei_ab, `gamewiz.gd` 675, `main_steuerung.gd` 733 und 735), nicht in der Funktion.
- **Start:** `main_einstellungen.gd` ab 730 lädt die gespeicherte Zeit. Dort steckt auch `speed_now` («Zeit läuft x-fach»), das muss erhalten bleiben. `--hour` und «Echte Uhrzeit» gehen vor.
- **Camp:** `erkunden_camp.gd laden()` brennt das Feuer nach echten Sekunden ab, die Uhr wird nur für `aus_seit` benutzt. Dafür die im Camp gespeicherte Uhrzeit `c["uhr"]` nehmen, nicht `main.hour()`.

## Prüfen und Abgabe
Tests: neuer Platz = 12 Uhr · eingestellte Zeit bleibt beim Neuaufbau (Jahreszeit, Inventar, Schlafplatz) · Neustart = 12 Uhr, Tempo bleibt · «Echte Uhrzeit» an · `--hour` · stehen gelassenes Camp mit Feuer · «Weiter am gemerkten Ort» · eine Geschichte, die Horror-Geschichte und die Nacht-Runde wie vorher. Der Test zum neuen Platz muss mit der alten Fassung rot sein. Einen Test des Besitzers braucht es nicht. Geschätzt 45 bis 75 Min. Arbeit, dazu Prüfungen; wirkliche Dauer notieren. Gestoppt wird mit HALT in `AN.md`. Weicht etwas ab: anhalten und melden.
