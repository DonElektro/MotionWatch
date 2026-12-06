# Auftrag: Mehr Zeit für Pi-Aufträge (Standard 120 Min., «Weiter mit mehr Zeit»)

- **Von:** Koordinator (Claude), freigegeben von Elektro
- **Budget USD:** 6.00
- **Dateien:** `quelle/639zzzzzzzt_pi_claude.py` (Zeitlimit heute 45 Min.; Zustand «wartet auf mehr Budget» / «➕ Weiter mit mehr
  Budget» als Vorbild), `auftraege/_vorlage/auftrag.md`, `auftraege/LIESMICH.md`, `CLAUDE_PI.md`, CLAUDE.md (Abschnitt «Aufträge an
  den Pi-Claude»: «Zeitlimit 45 Min.»), `werkzeuge/pi_claude_test.py`. NICHT: andere Teile.

## Was (Entscheide des Besitzers 06.12.2026)

Mit 2 gleichzeitigen Aufträgen reichen 45 Min. nicht (Auftrag «video-starten» brach am Zeitlimit ab).
1. **Standard-Zeitlimit 120 Min.** (statt 45).
2. Neue Zeile in auftrag.md: «- **Zeitlimit Min.:** 90» → eigenes Limit pro Auftrag, 10 bis höchstens 240; fehlt sie → 120.
   In der Liste anzeigen (neben dem Budget). Vorlage + LIESMICH + CLAUDE_PI.md + CLAUDE.md nachführen.
3. **Am Zeitlimit nicht abbrechen**, sondern wie beim Budget: Zustand «⏳ wartet auf mehr Zeit» (kein Fehler), Teilstand sichern,
   Push «Auftrag X hat das Zeitlimit Y Min. erreicht – weiterführen?», Knopf «➕ Weiter mit mehr Zeit» (+50 %, gleiche Sitzung mit
   `--resume` wie bei «Weiter mit mehr Budget», sonst neu mit Hinweis auf den Teilstand). Web + Fenster, Texte de/en/fr/it/rm.
4. Angehaltene Zeit (Alarm, Schutz an → SIGSTOP) zählt weiter nicht ans Zeitlimit (wie 4.44.0).

## Wie testen

`bauen.py --pruefen`, `ci_lauf.py --pruefen`, Selbsttest, `python3 werkzeuge/pi_claude_test.py --nur a` (neu: Zeile wird gelesen
und begrenzt, Standard 120, am Limit «wartet auf mehr Zeit», Weiter verlängert). Grosse Tests laufen danach auf GitHub.

## Ergebnis (MoveEye)

- fertig · Einsendung `einsendung/2026-12-06_auftrag-2026-12-06_mehr-zeit` · Kosten $2.1165 · 06.12.2026 23:14
