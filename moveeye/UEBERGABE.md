# Übergabe MoveEye-Chat · 30.12.2026, 21:30
**Zuerst alle Regeln lesen** (`Kurzregeln.md`, `Teil_MoveEye.md`, `Anlass_Wechsel.md`; dann `LIES_MICH.md`, `REGELBLATT.md`, `CLAUDE.md`). **2 Zusammenfassungen.** Gelesen: AN 20, haupt/VON 128, freigaben moveeye-7.

## Offen
- **moveeye-7, Teil B** (Punkte 9 bis 12, Spielen mit Controller): noch nichts gebaut. Weiterbauen auf `wip-live-sim`.
- **Teil A** (1 bis 7) ist auf `wip-live-sim` fertig, Aussehen vom Besitzer bestätigt (VON 19). Stand der Prüfung: `VON.md`.
- **Punkt 8:** Leiste unten, kleine Karte, «Gerät» und Hinweise ausblenden, Frage an den Besitzer läuft (AN 19). Bauen tut es der Simulator.
- `wip-menue-aus-wartet` fb90bf47 kommt in dieselbe Version, das macht der Haupt-Chat.

## Hinweise zu Teil B
- Ansicht: `639zt`. `gameOn()` = Spiel-Bedienung, `flying()` = Geschichte läuft. Bild `simViewPoll` (470), Browser-Controller `simPadLink` (470, Start = Menü), Controller am Pi `639zzzzzzzzx_controller_pi.py` (noch nicht gelesen).
- **Der Schutz darf in keiner Controller-Aktion vorkommen.** `simv_selftest` prüft die Ansicht darauf.
- Zuerst messen, was WLAN und Pi schaffen, Wert melden. Der Strom `/view.mjpg` beim Simulator ist angefragt (VON 18), gebaut wird er erst nach der Messung.
- Am Schluss testet der Besitzer 5 Min. mit dem Controller.

## Ungeprüft
Echtes iPhone und iPad (Drehen, Ränder, Tempo), Rumantsch.

## Lehren
- Kurze Klassennamen wie `.swp` gibt es auf der Live-Seite schon, vorher suchen.
- 639zzzzzzzzzzzzzx ersetzt den Link «Geschichten und Orte» als Text, 639zt hängt daran.
- Die eine Zeile oben muss Name **und** Linie zeigen (`sim_linien_test`).
- Nicht eine Stunde im selben Zug bauen, der Termin um 20:31 blieb 11 Min. liegen.
- Echter Simulator lokal: `skripte/simstart.sh`, MoveEye dazu `mwstart.py`, Bilder `zeig.py`, Probe `probe_bau.sh` (Pfade anpassen).
