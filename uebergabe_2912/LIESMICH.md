# Werkzeuge des Simulator-Chats, 29.12.2026
Nach `/home/claude/arbeit/` kopieren, die Pfade darin gelten für die Klone `/home/claude/sim` (Projekt) und `/home/claude/bk2` (Zweig `briefkasten`).
- `termin.sh` / `termin_text.sh <arbeitet|schläft|steht> "<woran>"`: Prüftermin abarbeiten und den Text für den nächsten machen. `PLAN.md` mit der Zeile «Zusammenfassungen: 0» anlegen.
- `plan.sh "<Text>"`: Zeile mit echter Uhrzeit in `PLAN.md`. `brief_push.sh "<Text>"`: Briefkasten hochladen und nachprüfen.
- `vor_fertig.sh <Klon> <letzte AN-Nr.>`: muss vor jedem FERTIG «BEREIT» zeigen. `an_gelesen.txt` mit der letzten Nummer anlegen (103).
- `lauf_b.sh <test> …`: Godot-Test ohne Bild, Protokolle unter `nv/`. `neu.py <seit_ms> <Datei>`: neue Freigaben aus einer gespeicherten Liste.
- `vor_antwort_einfach.py` ist die alte Fassung, die neue liegt auf der Seite «Regeln».
- `jahr_bild.png` (Schieber Jahreszeit) und `laden_bild.png` (Herzschlag): dem Besitzer noch nicht gezeigt.
