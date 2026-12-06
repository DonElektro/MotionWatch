# Auftrag: Claude-Werkzeuge «nur lesen» – Teil 2 (fertig machen)

- **Von:** Koordinator (Claude), freigegeben von Elektro
- **Budget USD:** 5.00
- **Dateien:** wie im ersten Auftrag (auftraege/2026-12-06_nur-lesen-werkzeuge/auftrag.md) – zuerst lesen

## Was

Der erste Lauf hat das Budget aufgebraucht (Einsendung `einsendung/2026-12-06_auftrag-2026-12-06_nur-lesen-werkzeuge`, ohne Bericht).
1. Zwischenstand holen: `git fetch --depth=5 origin einsendung/2026-12-06_auftrag-2026-12-06_nur-lesen-werkzeuge`; die Dateien
   liegen dort unter `eingang/2026-12-06_auftrag-2026-12-06_nur-lesen-werkzeuge/…` – in die echten Pfade übernehmen
   (`quelle/639zzzzk_claude_zzzz_lesen.py`, `quelle/639zzzzk_claude_chat.py`, `werkzeuge/…`).
2. Prüfen, was fehlt oder nicht läuft, fertig machen (5 Werkzeuge, Schalter, Texte in 5 Sprachen, Anleitung kurz).
3. Zuerst sparsam testen: `bauen.py`, `--pruefen`, `ci_lauf.py --pruefen`, dann `python3 werkzeuge/claude_lesen_test.py`; die
   anderen Claude-Tests nur, wenn Zeit/Budget reicht – den Rest macht GitHub.
4. **Bericht früh schreiben** und laufend nachführen (falls das Budget wieder knapp wird).

## Wie testen

Wie oben unter 3.

## Ergebnis (MoveEye)

- fertig · Einsendung `einsendung/2026-12-06_auftrag-2026-12-06_nur-lesen-teil2` · Kosten $0.5187 · 06.12.2026 15:41
