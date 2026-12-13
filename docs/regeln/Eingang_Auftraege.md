# MoveEye – Eingang und Aufträge an den Pi-Claude

Ausgelagert aus `CLAUDE.md` (12.12.2026, Besitzer: «nichts geht verloren, nur verschoben»). Gilt verbindlich wie `CLAUDE.md`;
bei Widerspruch gilt `CLAUDE.md` (Kurzfassung oben dort).

## Eingang (Einsendungen des Besitzers, ab 05.12.2026)

- Im Ordner `eingang/` (auf main) legt der Besitzer geänderte Module ab: je Einsendung ein Unterordner `eingang/JJJJ-MM-TT_name/`
  mit den Dateien und einer `notiz.md` (Vorlage `eingang/_vorlage/notiz.md`). Der Ordner wird nie gebaut, signiert oder verteilt;
  `ci_auswahl.py` zählt ihn wie `feedback/` (nur Grundprüfungen).
- **Claude prüft bei jedem «St» und vor jedem Release**, ob es neue Unterordner gibt (`git log origin/main -- eingang/`), und
  meldet sie unter «Wartet auf dich» («Einsendung X: prüfen und übernehmen?»).
- **Nichts übernehmen ohne Freigabe des Besitzers** (gilt für Einsendungen des Besitzers; Pi-Einsendungen ohne Freigabe, 07.12.2026). Nach der Freigabe: Einsendung lesen (notiz.md zuerst), mit dem aktuellen
  Stand vergleichen (die Einsendung kann auf einer älteren Version beruhen – nur die gewollten Änderungen übernehmen, nichts
  Neueres überschreiben), in die passenden Dateien einarbeiten (`quelle/`, `games/` …, nie die grosse Datei), Tests,
  Sprachen (de/fr/it/rm/en), Regeln dieses Dokuments wie bei jeder Änderung, dann in einem neuen Release mit eigener NEU-Zeile.
- Danach den Unterordner nach `eingang/erledigt/` verschieben (nicht löschen) und in seiner notiz.md vermerken: übernommen in
  Version X.Y.Z (oder: nicht übernommen, Grund).
- Unklarheiten oder Abweichungen vom Konzept: vorher mit Fragebogen nachfragen.

## Aufträge an den Pi-Claude (ab 4.42.0, Besitzer 05.12.2026)

- **Claude Code auf dem Pi** arbeitet in der Entwickler-Kopie (Teil 639zzzzzzzt_entwickler_kopie) nach den kurzen Regeln
  **`CLAUDE_PI.md`** (aus dieser Datei abgeleitet; bei Regeländerungen hier dort mitziehen) und liest zuerst `LANDKARTE.md`.
  Läuft Claude Code in der Entwickler-Kopie auf dem Pi, gilt `CLAUDE_PI.md` vor dieser Datei (der Kurzbefehl `claude-api` und die
  Aufträge geben sie als Systemanweisung mit). Einrichten: Einstellungen › System › Entwickler-Kopie › «🤖 Claude Code einrichten»
  (Teil 639zzzzzzzt_pi_claude: Schlüssel von Blinki-Cloud nach `~/.config/claude-api/key`, 0600; normales `claude` bleibt beim Abo).
- **Aufträge schreiben** (Koordinator oder Besitzer): je Auftrag ein Ordner `auftraege/<name>/` auf main (Name a-z 0-9 . _ -) mit
  `auftrag.md` nach `auftraege/_vorlage/auftrag.md`: Titel, Von, **Budget USD** (Standard 5, höchstens 30; das Monatsbudget der
  Cloud-Kosten gilt zusätzlich), **Zeitlimit Min.** (Standard 120, 10–240), optional **Lesen erlaubt: ja** (ab 4.83.0: zusätzlich nur lesende
  System-Befehle und die Bambu-/Download-Ordner ausserhalb der Kopie, `PA_ALLOW_LESEN` in Teil 639zzzzzzzt_pi_claude), Dateien, Was, Wie testen. **Klein und klar umrissen** (eine Sache, die betroffenen Teile genannt,
  was nicht angefasst werden soll, kleine Tests – der Pi ist langsam, grosse Tests laufen danach auf GitHub). `auftraege/` zählt
  in `ci_auswahl.py` wie `eingang/` (nur Grundprüfungen).
- **Ablauf:** MoveEye schaut höchstens alle 15 Min. nach, zeigt neue Aufträge mit «▶ Starten» / «Ablehnen» und schickt einen Push.
  Gestartet wird ab Werk **ohne Klick** («Aufträge selbst annehmen», 06.12.2026), gearbeitet nur bei Schutz aus und ohne Alarm (`claude -p`, headless,
  ohne Rückfragen, `--max-budget-usd`, git push / signieren verboten). **Zeitlimit** Standard 120 Min., eigenes mit
  `- **Zeitlimit Min.:** 90` in `auftrag.md` (10–240); angehaltene Zeit zählt nicht; am Limit kein Abbruch, sondern
  «⏳ wartet auf mehr Zeit» + Push, «➕ Weiter mit mehr Zeit» (×1.5, dieselbe Sitzung mit `--resume`).
- **Ergebnis kommt als Einsendung** `einsendung/<Datum>_auftrag-<name>` (Dateien unter `eingang/…`, `notiz.md` mit Bericht: was
  geändert, Tests, Kosten – auch bei Fehler oder Abbruch); in derselben Einsendung wandert der Auftrag nach
  `auftraege/erledigt/<name>/`. Weiter wie bei jeder Einsendung (Abschnitt «Eingang»): prüfen, CI, Release. **Ab 07.12.2026 ohne Freigabe** (Besitzer):
  der Koordinator holt Einsendungen selbst ab, kontrolliert, integriert und veröffentlicht bei ganz grünem CI. Bei «St» und vor jedem Release auch neue `einsendung/…auftrag-…`-Zweige unter «Wartet auf dich» melden.
