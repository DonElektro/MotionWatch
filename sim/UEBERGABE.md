# Übergabe Simulator-Chat · 31.12.2026, 18:01
**Zuerst alle Regeln lesen** (Seite «Regeln»: `Kurzregeln.md`, `Teil_Simulator.md`, `Anlass_Wechsel.md`; dann `LIES_MICH.md`, `REGELBLATT.md`, `CLAUDE.md`).
Dieser Chat: **3 Zusammenfassungen**. Gelesen bis `AN.md` 181, `haupt/VON.md` 166, `moveeye/VON.md` 38, Freigaben bis sim-83.
**Offenes**
- sim-83 Finger-Tasten: `wip-sim-finger` 6f50896b (enthält main a48510ed und `wip-sim-last` e88e59c2), `VON.md` 197, Vorlauf 52995596477 grün. Wartet auf Version des Haupt-Chats, danach Test des Besitzers am Tablet, 3 Min. Alles in `simulator3d/UEBERGABE.md`, Abschnitt sim-83.
- Meldet das Tablet nur einen Finger: Der Umweg (Stick los, gleich Springen) ist drin. Gehen und Umsehen zugleich ginge dann nicht, dafür braucht es einen neuen Plan.
- Vorschlag, noch nicht gefragt: zweiter Finger auf den Knöpfen beim Grossvater auch für iPad und Handy (heute nur bei «Tablet»).
- Ungeprüft: echter Kanex, SpaceMouse und Tablet am Gerät, Leistung auf Pi, Handy, iPad, Radio mit echtem Sender, Rumantsch nicht gegengelesen.
- Der Häuser-Chat macht Schnee und Bäume, Robi und Expedition ihre eigenen Dateien: nicht anfassen.
**Laufendes**
- keine Prüfungen, keine Helfer.
**Lehren**
- Briefkasten nie `git pull --rebase` (flache Kopie): `git fetch`, `git merge --ff-only`, hochladen nur mit einem kleinen Skript.
- Test im Takt laufen lassen, der in seiner Kopfzeile steht (`## CI: --fixed-fps N`), sonst falsches Rot.
- Countdown einer Runde und `main.now()` zählen nach der Uhr, nicht nach Bildern: im Test nach der Uhr warten, im Spiel mit `dt` zählen.
- Bilderläufe ohne Grafikkarte: Zeichnen ausschalten und nur fürs Foto ein, sonst läuft die Zeit ab.
- GDScript: Werte aus Arrays nie mit `:=` ableiten. Zeichen «✔» und «✕» fehlen in der Schrift.
- Freigaben zu Bildern gleich im selben Zug eintragen.
- Hilfsskripte (Tests im richtigen Takt, Bilder, Briefkasten): Zweig `wip-sim-skripte`, Ordner `uebergabe_3112b/`, nie nach main. Pfade darin anpassen.
