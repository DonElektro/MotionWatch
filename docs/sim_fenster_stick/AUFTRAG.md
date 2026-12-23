# Simulator: ein Fenster, Stick umkehren (Sim 3.130.0)

**0. ZUERST ALLE REGELN LESEN und sich die ganze Zeit daran halten:** Interna `Kurzregeln.md` (zuoberst der Merkzettel) und `CLAUDE_intern.md`, im Repository `CLAUDE.md` und alles in `docs/regeln`, im Zweig `wip-briefkasten` die `LIES_MICH.md`. Erst danach arbeiten.

Codewort des Besitzers: 23.12.2026, 16:22. Weitere Wünsche kommen über `sim/AN.md`, jeder mit eigener Freigabe.
**Mehrere Assistenten sind erlaubt** (Besitzer 16:21: «gib dem anderen Chat auch die Anweisungen er darf mehrere Assistenten verwenden»).

## Entscheide des Besitzers (wörtlich)
- 16:15: «Im Simulator stört mich wenn ich zum Beispiel zuerst Spiele drücke geht ein Fenster auf und wenn ich dann spielen drücke geht ein zweites Fenster und überdeckt das andere. Kannst du das so anpassen, dass immer nur ein Fenster offen ist. Und ausserdem hab ich gemerkt, dass für mich die Kamerasteuerung also der rechte Stick die Höhe umgekehrt sein müsste. Ich weiss nicht ob man das irgendwo einstellen kann.»
- Fragebogen 16:18: Wer «Ich würde das gerne in einem separaten Chat abhandeln» · Version «Mit 3.130.0 bündeln» · Wo zusätzlich «Im Pausenmenü der Spiele»
- 16:21: «Ich möchte, dass er ab Werk an ist» (= Y umkehren)

## Bestätigter Plan
1. **Ein Fenster:** Öffnet ein grosses Fenster (Spiel-Assistent, Spielen, Entdeckungen usw.), geht das vorherige von selbst zu. Kleine schwebende Fenster (Karte, Kompass, SmallTV und alle anderen aus `fenster.gd`) bleiben offen. Rückfragen erscheinen weiter über dem Fenster. Die Auswahl im Spiel-Assistenten bleibt erhalten. Zuerst ALLE grossen Fenster vollständig zusammensuchen (Maus, Touch, Tastatur, Controller, `/control`, MoveEye) und die Liste in die Rückgabe schreiben.
2. **Y umkehren, ein Schalter für alles:** Ansicht, alle Geschichten, «Maggie und der Bergkristall», «Frei erkunden». Ort wie bisher Mover › Controller, neu auch im Pausenmenü der Spiele (gleich wirksam).
3. **Ab Werk an.** `pad_inv_y` ist gespeichert (KEEP, heute false): beim Update EINMAL einschalten, danach gilt die eigene Wahl. War es schon an, bleibt es an.
4. «Frei erkunden»: Wer dort «Achsen umkehren» für den rechten Stick selbst gesetzt hat, behält seine Richtung. Nie doppelt umkehren.
5. **Roboter-Labor unverändert** (eigene Belegung).

## Schon nachgesehen
`main.gd` (`pad_inv_y`, KEEP), `main_einstellungen.gd` 386, `padmap.gd` (look, `_ps5_tick`), `kit_abenteuer.gd` ~1358 (wirkt), `maggie_story.gd` ~1541 (wirkt NICHT), `erkunden_tasten.gd` (eigene «umkehren» pro Profil), `spielbereich.gd` (open/close/is_open), `gamewiz.gd` (open_wiz/close_wiz), `fenster.gd` (schwebende Fenster), `fenster_waechter.gd`. Prüfen: PS5-Durchreichen (`_ps5_tick`, L2 = Kopf von MoveEye) und Controller-Ansicht im Browser (`padmap.gd`, `inv` pro Gerät). Kehrt der neue Standard dort etwas ungewollt um: anhalten und in `sim/VON.md` fragen.

## Arbeit
- Zweig `wip-sim-3130-fenster` (Grundlage main 63c6bd3). `news.gd` und `tasten.gd` ändert gerade ein Helfer des Haupt-Chats (`wip-sim-3130-neu`): `news.gd` nicht anfassen, `tasten.gd` nur wenn nötig und melden. Das Neuigkeiten-Fenster muss in Punkt 1 mitgezählt werden, aber nie ein Spiel unterbrechen.
- Texte in de/fr/it/rm/en; Tests im selben Schritt anpassen und ergänzen (zwei Fenster nacheinander, Rückfrage darüber, Auswahl bleibt, Umkehrung in jedem Spiel, einmaliger Umzug der Einstellung). Schwere Godot-Läufe auf GitHub nach Thema oder über den HP-Testweg.
- Neues am Bild ansehen (Handy-Format und PC). Dem Besitzer hier im Chat einmal das Pausenmenü mit dem neuen Schalter zeigen.
- Keine Versionsnummer, kein Export, nichts veröffentlichen, nichts löschen, nichts auf main: das macht der Haupt-Chat. Nie nach dem Signierschlüssel fragen oder suchen.
- Am Schluss `docs/sim_fenster_stick/RUECKGABE.md` (Commit, Liste der Fenster, Tests, Ungeprüftes, «So testest du») und FERTIG in `sim/VON.md`.
