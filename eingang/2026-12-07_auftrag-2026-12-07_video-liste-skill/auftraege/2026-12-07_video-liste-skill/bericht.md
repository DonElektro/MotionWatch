# Bericht 2026-12-07_video-liste-skill

Fertig.

## Geändert
- quelle/639zzzzzzzzw_video_starten.py: Die Liste «Bereits gemacht» wird zuerst aus den Skill-Dateien gelesen
  (.claude/skills/gus-videos/SKILL.md und .claude/skills/robi-videos/SKILL.md, Contents-API/base64).
  Neu: vs_skill_path, vs_parse_section, vs_skill_lists. Der Abschnitt reicht von einer Überschrift mit «Bereits gemacht» bis zur nächsten
  Überschrift gleicher oder höherer Stufe (bei «## …» also bis zur nächsten «## »). Tabellenzeilen -> erste Spalte (Kopfzeile =
  Zeile vor der Trennzeile, die Trennzeile fällt weg; reine Zahlen-/Datumsspalten werden übersprungen), sonst die Listenpunkte «- / * / 1.».
  Die Reihe kommt aus dem Ordnernamen. Hat keine Skill-Datei den Abschnitt, greift wie bisher die Suche nach einer eigenen Datei.
  Pfad auf der Seite: beide Skill-Dateien, mit Komma getrennt.
- Meldung, wenn gar nichts gefunden wird: nennt neu die gesuchten Orte (5 Sprachen, Schlüssel VS_LIST_NONE).
- Selbsttest vs_selftest: Tabelle mit Kopf-/Trennzeile, Listenpunkte mit Unterüberschrift, fehlender/leerer Abschnitt.
- quelle/639zzzzk_claude_zzzz_video.py: Werkzeug-Text «DATA, from <Pfade>» statt «file» (es können zwei Dateien sein).
- werkzeuge/videos_holen_test.py: nachgestellte Skill-Dateien (Gus: Tabelle mit Kopf-/Trennzeile + zweite Tabelle «Ablauf»,
  Robi: Listenpunkte); Robi ohne Abschnitt -> nur Gus; beide ohne Abschnitt -> eigene Datei; nichts gefunden -> klare Meldung;
  dazu ein Aufruf von vs_selftest.
- Gebaut (bauen.py, ohne neue Nummer): webcam_bewegung_4_47_0.py, moveeye_daten_4_47_0.zip, LANDKARTE.md.

## Tests
- python3 werkzeuge/bauen.py: ok
- python3 werkzeuge/bauen.py --pruefen: ok
- python3 werkzeuge/ci_lauf.py --pruefen: ok
- python3 werkzeuge/videos_holen_test.py: OK (alle Punkte, inkl. Selbsttest des Teils)
- Nicht getestet: ganzer Selbsttest (--self-test), Browser-Teil (--browser), echtes Repository (privat, nicht erreichbar).

## Offen / Fragen
- Das echte Format bei Robi kenne ich nicht: Genommen wird die erste nicht-numerische Spalte. Hat Robi z. B. «Nr | Titel», passt das;
  steht der Titel erst in einer späteren Textspalte (z. B. «Figur | Titel»), käme die falsche Spalte.
- Hat eine Skill-Datei den Abschnitt, wird eine alte eigene Datei nicht mehr dazugenommen (kein Mischen).
- Nicht committet: Git hat auf dem Pi keinen Autor eingetragen, und `git -c user.name=… commit` braucht eine Freigabe, die headless
  niemand geben kann. Die Änderungen sind nur bereitgestellt (git add) – MoveEye nimmt sie beim Einsenden mit.
- Anleitung (HELP) nicht geändert: Sie sagt weiterhin «Liste der gemachten Themen aus dem Repository» – das stimmt immer noch.
