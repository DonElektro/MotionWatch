# Werkzeuge des Simulator-Chats, Stand 28.12.2026
Nach `/home/claude/arbeit` kopieren, `chmod +x *.sh`, Pfade prüfen (Briefkasten in `/home/claude/briefkasten`, Arbeitszweig in `/home/claude/sim`, Ordner `nv` anlegen, `an_gelesen.txt`, `PLAN.md` und `versprochen.txt` anlegen).
- `termin_text.sh <Zustand> "<woran>"`: fertiger Text für `send_later`. Braucht in `PLAN.md` die Stelle «Zusammenfassungen: N».
- `termin.sh`: Uhrzeit, neue Nachrichten in `AN.md`, Plan und Merkliste.
- `vor_fertig.sh <Worktree> <zuletzt gelesene Nr.>`: muss «BEREIT» zeigen, bevor FERTIG gemeldet wird.
- `brief_push.sh "<Text>"`: Briefkasten hochladen, meldet «ANGEKOMMEN».
- `W=<Worktree> lauf_b.sh <Test> …`: Godot-Tests, Ergebnis in `nv/ergebnis.txt`. `godot2.sh`: höchstens zwei Godot gleichzeitig.
- `linux_probe.sh`: Linux-Paket hier packen und prüfen (für die SpaceMouse gebraucht).
