# Übergabe Simulator-Chat · 30.12.2026, 01:58
**Zuerst alle Regeln lesen** (Seite «Regeln»: `Kurzregeln.md`, `Teil_Simulator.md`, `Anlass_Wechsel.md`; dann `LIES_MICH.md`, `REGELBLATT.md`, `CLAUDE.md`). Dieser Chat: **2 Zusammenfassungen**. Gelesen bis `AN.md` 133, `haupt/VON.md` 102.

## Offen
- **sim-67** (Roboter-Labor 1): FERTIG, `VON.md` 152, `wip-sim-labor` 22905b58, nicht mehr ändern. Gemeldet: Der Vierbeiner k4 schaukelt im Trab bei 2 × / 4 × stark, Vorschlag «Schritt statt Trab», Antwort in `AN.md` abwarten. main 452f4645 (Sim 3.153.0) ist noch nicht drin, `VON.md` 154.
- **sim-68** (Roboter-Labor 2 mit Auto-Power): freigegeben, **nichts gebaut**, Wortlaut in `freigaben/sim-68`. Basis `wip-sim-labor`. Grob 10–16 Std., zuletzt waren Schätzungen zu hoch (sim-67: 6–10 geschätzt, rund 3½ gebraucht).
- **Robi** baut auf `wip-sim-labor` auf (`roboter_robi*.gd`); Änderungen an `roboter_labor.gd` absprechen.
- `erkunden_touren_test` teilen: Vorschlag `VON.md` 144, wartet auf den Besitzer.
- Offene Fragen an ihn, einzeln: `git show 9a04c2b:sim/UEBERGABE.md`, Abschnitt 4.
- Kapitel 8 (`kit_k8*`, `KAPITEL_PROBE`) nie anfassen.

## Ungeprüft
Echte SpaceMouse, Laptop-Bildrate, echtes Tablet, Rumantsch.

## Lehren
- Roboter: `simulator3d/UEBERGABE.md`, erster Abschnitt. Messskripte und Bilder-Skript: `wip-sim-bilder`, `uebergabe_3012/`.
- Vor dem Vorlauf: `sim_striche_test.py`, `sim_texte.py --pruefen`, `roboter_web_test` (neue Skripte in `export_presets.cfg`), `roboter_menue_test` (jeder Knopf braucht ein Symbol).
- Tests unter 5 Min. halten, sonst fallen im selben Paket andere aus der Zeit.
- Bewegungen nie an einem Lauf beurteilen: 6 leicht gestörte Läufe, der schlechteste zählt.
- Höchstens zwei Godot-Läufe gleichzeitig. Nach Zusammenfassungen zuerst die Regeln lesen (zweimal vergessen).

## Zweige
Offen: `wip-sim-labor`, `vor-sim-labor`, `wip-sim-bilder`. Erledigt: `wip-sim-tablet`, `wip-sim-seiten` samt `vor-`. `testrechner-stand` nie löschen. Helfer: keine.
