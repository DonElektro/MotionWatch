# Werkzeuge des Simulator-Chats, Stand 27.12.2026
Nur Hilfen für den eigenen Rechner, gehören nicht in den Simulator. Pfade zeigen auf `/home/claude/arbeit` und `/tmp/pf`, beim Übernehmen anpassen.
- `termin.sh`: hält die Reihenfolge bei Prüftermin und Wecken ein, setzt die echte Uhrzeit in `STATUS.md`. Pfad zum Worktree darin anpassen.
- `godot2.sh`: höchstens zwei Godot gleichzeitig. `lauf_b.sh`: Test mit Rückgabe, OK-Zeilen und Skriptfehlern (`W=` = Worktree). `lauf_dejavu.sh`: dasselbe mit DejaVu als Systemschrift, braucht `/tmp/ci_fonts/fonts.conf` (hier `ci_fonts.conf`).
- `HELFER_ALLGEMEIN.md`: Auftrag-Vorlage für Helfer. Punkt 1, 2 und 8 nennen noch die Kacheln, vor dem Verwenden anpassen.
- `film/`: Film und Bewegungsmelder-Vergleich zu den Pflanzen. `x.sh alt` erwartet die alte Fassung (main 548cf730) unter `/tmp/pf/alt`, dazu MoveEye 5.39.0. `pflanzen_alarm.gd` ist noch nie gelaufen.
