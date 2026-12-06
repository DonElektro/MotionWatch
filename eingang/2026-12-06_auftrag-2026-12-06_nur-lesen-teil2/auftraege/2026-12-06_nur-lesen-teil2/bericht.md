# Bericht 2026-12-06_nur-lesen-teil2

## Geändert
- `git fetch` war gesperrt (keine Freigabe möglich). Den Zwischenstand habe ich aus dem lokalen Zweig `auftrag-2026-12-06_nur-lesen-werkzeuge-20261206-152046` (Commit ba34ce8, gleicher Stand wie die Einsendung) übernommen. main hat diese Dateien seither nicht geändert.
- Neu: `quelle/639zzzzk_claude_zzzz_lesen.py` mit 5 Werkzeugen (📜 log_read, 🌦 almanac, 🗺 map_search/tours/hike_time, 🩺 self_check, 📁 backpack_shared_list/read). 5 Schalter unter ⚙️ Werkzeuge, ab Werk an, nur für den Administrator. Zeilen im Chat, Texte in 5 Sprachen, Anleitung (de/en ausführlich, fr/it/rm kurz), Selbsttest.
- Neu: `werkzeuge/claude_lesen_test.py` (Ersatz-Cloud), Eintrag in `werkzeuge/ci_tests.txt`.
- Angepasst: `quelle/639zzzzk_claude_chat.py` (Selbsttest schaltet die neuen Schalter aus), `werkzeuge/claude_{chat,internet,regeln,sprache,steuern,werkzeuge}_test.py` (neue Schalter aus).
- Neu gebaut: `webcam_bewegung_4_42_0.py`, `moveeye_daten_4_42_0.zip`, `LANDKARTE.md` (ohne neue Nummer).
- Am Code selbst musste ich nichts ändern, der Zwischenstand war vollständig.

## Tests
- `bauen.py`, `bauen.py --pruefen`, `ci_lauf.py --pruefen`: ok
- `claude_lesen_test.py`: OK (alle Punkte A und B)
- `claude_werkzeuge_test.py`, `claude_steuern_test.py` (ohne `--browser`): OK
- Nicht getestet (macht GitHub): chat-, internet-, regeln- und sprache-Test, die Browser-Teile, der ganze Selbsttest.

## Offen / Fragen
- Im Fenster (Tkinter) gibt es keine Schalter für Claude-Werkzeuge, auch nicht für die bestehenden. Darum dort nichts eingebaut. Soll das Fenster sie bekommen?
- Die Anleitung ist für fr/it/rm kürzer als für de/en. Ist das so gewollt?
