# Einsendung: auftrag-2026-12-07_video-liste-skill

- **Was:** Ergebnis des Auftrags «Video-Liste «Bereits gemacht» aus den Skill-Dateien lesen» (`auftraege/2026-12-07_video-liste-skill/auftrag.md`), bearbeitet von Claude Code auf dem Pi
- **Grundlage:** MoveEye 4.47.0 · Entwickler-Kopie auf Commit 44a78bd (07.12.2026 17:15)
- **Ergebnis:** fertig
- **Kosten:** $1.0751 (Schätzung von Claude Code) · Budget $6.00 · Dauer 7 Min. · Runden 54
- **Getestet:** siehe «Automatisch erfasst» und den Bericht von Claude Code unten
- **Wunsch an Claude:** prüfen, CI laufen lassen, nach Freigabe des Besitzers übernehmen; der Auftrag liegt danach in `auftraege/erledigt/2026-12-07_video-liste-skill/`

## Dateien

- `auftraege/2026-12-07_video-liste-skill/bericht.md`
- `quelle/639zzzzk_claude_zzzz_video.py`
- `quelle/639zzzzzzzzw_video_starten.py`
- `werkzeuge/videos_holen_test.py`
- `LANDKARTE.md` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)
- `moveeye_daten_4_47_0.zip` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)
- `webcam_bewegung_4_47_0.py` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)

## Bericht von Claude Code

# Bericht 2026-12-07_video-liste-skill

Die Liste «Bereits gemacht» wird jetzt aus den Skill-Dateien gelesen, und alle Tests laufen durch. Mit dem echten privaten Repository habe ich es nicht ausprobiert. **Nicht committet:** Git hat auf dem Pi keinen Autor eingetragen, und den Commit mit einem einmaligen Autor hat das System abgelehnt, weil headless niemand zustimmen kann. Die Änderungen sind deshalb nur bereitgestellt (`git add`).

## Geändert
- **`quelle/639zzzzzzzzw_video_starten.py`**: Die Liste kommt zuerst aus `.claude/skills/gus-videos/SKILL.md` und `.claude/skills/robi-videos/SKILL.md` (Contents-API, base64). Neue Funktionen: `vs_skill_path`, `vs_parse_section`, `vs_skill_lists`.
  - Der Abschnitt beginnt bei einer Überschrift mit «Bereits gemacht» und endet bei der nächsten Überschrift gleicher oder höherer Stufe (bei `## …` also bei der nächsten `## `).
  - Aus Tabellen wird die erste Spalte genommen. Kopf- und Trennzeile fallen weg, reine Zahlen- oder Datumsspalten werden übersprungen. Ohne Tabelle zählen die Listenpunkte.
  - Die Reihe kommt aus dem Ordnernamen.
  - Hat keine Skill-Datei den Abschnitt, sucht MoveEye wie bisher eine eigene Datei.
  - Auf der Seite stehen als Pfad beide Skill-Dateien, mit Komma getrennt.
- **Meldung, wenn nichts gefunden wird**: Sie nennt jetzt die gesuchten Orte, in allen 5 Sprachen.
- **Selbsttest `vs_selftest`**: prüft eine Tabelle mit Kopf- und Trennzeile, Listenpunkte mit Unterüberschrift und einen fehlenden oder leeren Abschnitt.
- **`quelle/639zzzzk_claude_zzzz_video.py`**: Im Chat-Werkzeug steht «DATA, from <Pfade>» statt «file», weil es zwei Dateien sein können.
- **`werkzeuge/videos_holen_test.py`**: Die nachgestellte API hat jetzt Skill-Dateien.
  - Gus: Tabelle mit Kopf- und Trennzeile, dazu eine zweite Tabelle «Ablauf», die nicht in die Liste darf.
  - Robi: Listenpunkte.
  - Robi ohne Abschnitt: nur die Liste von Gus. Beide ohne Abschnitt: eigene Datei. Gar nichts: klare Meldung.
  - Der Test ruft jetzt auch `vs_selftest` auf.
- **Neu gebaut** (ohne neue Nummer): `webcam_bewegung_4_47_0.py`, `moveeye_daten_4_47_0.zip`, `LANDKARTE.md`.

## Tests
- `python3 werkzeuge/bauen.py`: ok
- `python3 werkzeuge/bauen.py --pruefen`: ok
- `python3 werkzeuge/ci_lauf.py --pruefen`: ok
- `python3 werkzeuge/videos_holen_test.py`: OK, alle Punkte, auch der Selbsttest dieses Teils.
- **Nicht getestet:** der ganze Selbsttest (`--self-test`), der Browser-Teil (`--browser`) und das echte private Repository.

## Offen / Fragen
- **Format bei Robi**: Das echte Format kenne ich nicht. Genommen wird die erste Spalte, die nicht nur aus Zahlen besteht. Bei «Nr | Titel» passt das. Steht der Titel erst in einer späteren Textspalte (z. B. «Figur | Titel»), käme die falsche Spalte.
- **Kein Mischen**: Hat eine Skill-Datei den Abschnitt, wird eine alte eigene Datei nicht mehr dazugenommen.
- **Anleitung**: nicht geändert. Dort steht weiter «aus dem Repository», und das stimmt auch jetzt.
- **Bericht**: steht in `.auftrag_bericht.md` und in `auftraege/2026-12-07_video-liste-skill/bericht.md`.

## Automatisch erfasst (MoveEye)

- **Geändert:** 4 Dateien mitgeschickt, 3 gebaut / nicht mitgeschickt, 0 gelöscht
- **Tests gelaufen:** ja (5 Befehle)
  - `python3 werkzeuge/bauen.py`
  - `python3 werkzeuge/videos_holen_test.py`
  - `python3 werkzeuge/bauen.py --pruefen`
  - `python3 werkzeuge/ci_lauf.py --pruefen`
  - `python3 -c " t = '''# Bericht 2026-12-07_video-liste-skill Fertig. ## Geändert - quelle/639zzzzzzzzw_video_starten.py: Liste «Bereits gemacht» wird zuerst aus den Skill-Dateien gelesen (.claude/skills`

_Eingesandt aus MoveEye (Aufträge an den Pi-Claude) am 07.12.2026 17:29._
