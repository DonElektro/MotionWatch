# Übergabe Simulator-Chat · 31.12.2026, 00:15
**Zuerst alle Regeln lesen** (Seite «Regeln»: `Kurzregeln.md`, `Teil_Simulator.md`, `Anlass_Wechsel.md`; dann `LIES_MICH.md`, `REGELBLATT.md`, `CLAUDE.md`). Dieser Chat: **2 Zusammenfassungen**. Gelesen bis `AN.md` 156, `haupt/VON.md` 136.

## Offen
- **1. Sofort, sim-79 nachbessern** (`AN.md` 156): Leiste, Karte, Gerät und Hinweise nur bei `dock=1` und `clean=1` zusammen weglassen, sonst wie früher (`padview.gd chrome()`, Meta `nur_fenster`, `main_kamera.gd view_request`; `compose()` kopierte die Leiste früher extra). `padview_bild_test` für beide Fälle. Eigener Commit auf `wip-sim-menue3`, kleiner Vorlauf, melden: Erst dann wird veröffentlicht.
- **2. sim-75 Punkt 12** nach `moveeye/VON.md` 29: `fps=`, Feld in `/info`. Verkleinern und JPEG laufen im Hauptfaden (`_view_capture`).
- **Gemeinsames FERTIG** (sim-68, 69, 70, 75 Punkt 8, 79): `VON.md` 171, `wip-sim-menue3` 45ed646e (Vorlauf grün), sonst nichts mehr ändern. Kommt als Sim 3.155.0 nach MoveEye 5.47.0.
- **Reihenfolge danach:** sim-76, sim-81, sim-77, sim-78, sim-71 mit sim-72, sim-74 (alles selbst gebaut). Nichts davon ist begonnen, Wortlaute in `freigaben`. sim-73 baut der Häuser-Chat.
- **Fremde Dateien:** `roboter_robi*`, `roboter_fahrzeug_wagen*`, `roboter_fahrzeug_wanderer.gd`, Robi-Block in `roboter_symbole.gd` (Robi) · `expedition_*` · `haeuser_*`, bald auch `bib_objekte.gd`, `geo.gd`, `scenes.gd` (Häuser) · Kapitel 8.
- **Vorschlag an den Besitzer:** Springen und Turbo auf die Startseite des Labors, wenn Power an ist.

## Ungeprüft
Echte Geräte, SpaceMouse, Controller, Bildrate, Browser, Rumantsch. Der Vierbeiner Pro kippt an der Treppe noch in 1 von 277 Fahrten; wird der Test wieder rot: melden, nicht wiederholen.

## Lehren
- Bewegungen erst nach vielen gestörten Fahrten beurteilen. Messskripte: `wip-sim-bilder`, `uebergabe_3112/` (`mess/pro_viele.gd`, `pv.sh`).
- Tests genau mit den Argumenten aus ihrem Kopf starten (`-- --no-update --no-tour`, Takt aus `## CI:`).
- Neue Farben auch im hellen Stil prüfen: `sim_kacheln_k3b_test -- --nur labor`.
- Hintergrundläufe enden mit dem Zug. Lange Arbeit in mehrere Züge teilen, sonst wartet der Besitzer (heute 38 Min. auf ein «St»).
- In Arbeitskopien mit nur lokal anderen `*.import` nie `git add -A`.

## Zweige
Offen: `wip-sim-menue3`, `wip-sim-bilder`. Darin enthalten und erledigt: `wip-sim-labor2` samt `-a` bis `-d`, `wip-sim-start2`, `wip-sim-menue2`, `wip-sim-bild`, `wip-sim-bild2` samt `vor-`. `testrechner-stand` nie löschen. Helfer: keine.
