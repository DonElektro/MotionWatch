# Bericht Auftrag 2026-12-07_menue-simulator-b (Menü-Umbau Teil 4 von 4, Simulator)

Fertig, aber **ohne Godot getestet** – auf dem Pi gibt es kein `godot`. Die Godot-Tests laufen erst auf GitHub.

## Geändert
- **Start:** `einsendung_holen.py` für menue-web-1, menue-web-2-b und menue-fenster-b: alle Exit 0. Die Berichte von Teil 1–3 habe ich aus den Einsende-Zweigen gelesen.
- **Hell / Dunkel / Rotlicht → System › Grafik:**
  - Neue Wahl `ui_theme` im Teil «Grafik» der Karte System (`main_einstellungen.gd`). Reihenfolge wie MoveEye: Hell, Rotlicht, Dunkel. Sie ist auch in «Einfach» sichtbar, wie bisher in «Mehr».
  - Gespeichert wird weiter über `mehr.gd` (`ui_theme`), die Wahl bleibt auf diesem PC.
  - In «Mehr» ist die Zeile jetzt nur noch eine Abkürzung mit dem Text «→ System › Grafik». Ein Klick öffnet System › Grafik.
  - ◐ in der Leiste und im Kopf-Menü schalten weiter direkt um.
- **«Updates» nur einmal:** Der Hauptort ist System › Updates.
  - Die Zeile in «Mehr» zeigt «→ System › Updates · Version …» und springt wie bisher dorthin.
  - `dev_updates` kommt nicht mehr in einen Teil «Updates» der Karte Entwickler, sondern nach System › Updates. Die Einstellung ist im Fenster ohnehin versteckt; das betrifft nur die Simulator-Seite von MoveEye.
- **Unterabschnitte «Name ▸» innerhalb eines Teils** (eine Ebene, `main_menues.gd`; MoveEye-Gruppe = Sim-Karte, MoveEye-Karte = Sim-Teil):
  - **Aus ui_gemeinsam.json «subs»** (`_ug_sub` in `main_einstellungen.gd`): Eine Sim-Einstellung gehört über «subs.<id>.sim» oder über «shared» dazu («sim» = Kennung, «mw» = CFG-Schlüssel passend zu «keys»).
  - Heute trifft das zwei Einstellungen:
    - `stimme_modus` → Licht & Ton › Lautsprecher › «Stimme (Piper) ▸»
    - `tour_auto` → System › Gerät & Hilfe › «Tipps & Rundgänge ▸»
  - «x» (nur Experte) wird beachtet.
  - **Faustregel bei den Sim-eigenen Teilen** (höchstens 12 Einträge pro Unterabschnitt):
    - Besuch › Verhalten (14) geteilt in «Menschen ▸» und «Tiere ▸»
    - Besuch › Von selbst (13–15) mit «Statisten ▸»
    - Besuch › Abläufe und Wetter › Mehr Wetter (im Bergtal 14–16) mit «Bergtal ▸» für die Bergtal-Abläufe
  - Die Einträge in diesen Unterabschnitten bleiben in «Einfach» erreichbar (zugeklappt, wie «Feineinstellungen»).
- **`ui_gemeinsam.json`:** Bei `subs.voice` steht neu `"sim": ["stimme_modus"]`, dazu eine Beschreibung in «_felder.subs». `bauen.py` hat die Datei neu in `639p` eingebettet; einen anderen Teil von MoveEye habe ich nicht angefasst.
- **Texte:** 6 neue Texte in `simulator3d/i18n/texte.json` mit en/fr/it/rm; `abdeckung.txt` ist nachgeführt.
- **`werkzeuge/ui_gemeinsam_test.gd`:** Neuer Abschnitt `_menue_umbau`. Er prüft:
  - die Zuordnung zu den Unterabschnitten
  - jede «sim»-Kennung gibt es im Simulator
  - Hell / Dunkel / Rotlicht steht in System › Grafik
  - `dev_updates` ist bei System
  - die Zeile in «Mehr» ist eine Abkürzung «→»
- Keine neue Sim-Nummer, keine neue MoveEye-Nummer.

## Tests
- `python3 werkzeuge/sim_texte.py --pruefen`: OK (0 neu, 0 Lücken).
- `python3 werkzeuge/bauen.py` und `--pruefen`: OK.
- `python3 werkzeuge/menue_faustregel_test.py`: grün, dieselben 8 Warnungen wie nach Teil 3. Das Feld «sim» stört MoveEye nicht.
- **Nicht getestet:** Godot fehlt auf dem Pi, darum liefen weder `godot --headless -s werkzeuge/ui_gemeinsam_test.gd` noch der Simulator selbst. Ich habe den GDScript-Code nur von Hand durchgesehen, ohne Parser. Die Godot-Tests auf GitHub sind deshalb wichtig.
- Die Zahlen zur Faustregel habe ich von Hand aus dem Code gezählt, nicht im laufenden Simulator.
- Den MoveEye-Selbsttest habe ich nicht laufen lassen; an MoveEye hat sich nur die eingebettete JSON-Datei geändert.

## Offen / Fragen
1. **Testkanal-Knöpfe im Entwickler-Fenster** (`devtool_extra.gd`, «🧪 Neuste Testversion holen» / «⏪ Zurück»): Sie gibt es auch unter System › Updates. Wegen «Nichts entfernen ohne Nachfrage» habe ich sie dort nicht durch «→ System › Updates» ersetzt; die Datei gehört auch nicht zum Auftrag. Sollen sie im Entwickler-Fenster bleiben?
2. **Gruppennamen:** Die Sim-Karte heisst weiter «System», im Web «System & Updates». Ein Umbenennen müsste in der Datei, in `main.gd` (GROUPS) und in der Prüfung 639p mitziehen, also auch in MoveEye. Dasselbe gilt für «Anzeigen & Tasten»: Die Status-LED und den SmallTV hat der Simulator noch unter Licht & Ton bzw. Zusatzgeräte. Beides wäre ein eigener Auftrag, zusammen mit Frage 1 aus Teil 3 (IDs in TK_GROUPS).
3. Die Namen der Unterabschnitte aus «subs» erscheinen auf Deutsch, wie die anderen Teil-Namen im Bedienfeld. Diese werden heute auch nicht übersetzt.
4. Der Text des Rundgangs (`tour.gd`) nennt in «Mehr» noch «Hell / Rotlicht / Dunkel». Die Zeile gibt es dort weiter als Abkürzung, darum ist der Text nicht falsch; ich habe ihn nicht angepasst.
5. Die Kennungen in `main.gd` (GROUPS: Teil «Updates» bei Entwickler) habe ich nicht angefasst, weil die Datei nicht zum Auftrag gehört. Der Teil bleibt im Fenster leer und erscheint nicht.
6. Committet: Den Stand des ersten Laufs hat MoveEye nach dem Budget-Ende selbst lokal committet (2b46a9e). Im zweiten Lauf habe ich nur noch nachgeprüft (`sim_texte --pruefen` und `bauen --pruefen` wieder OK), die Änderungen am GDScript noch einmal von Hand durchgesehen und den Bericht nachgeführt.
