# Auftrag: Aufträge zuverlässig – «Nach:»-Sperre, falsches «fertig», alte Aufträge, Befehle im Auftrag

- **Von:** Koordinator (Claude), freigegeben von Elektro
- **Budget USD:** 8.00
- **Zeitlimit Min.:** 90
- **Dateien:** `quelle/639zzzzzzzt_pi_claude.py`, `werkzeuge/pi_claude_test.py`, `CLAUDE_PI.md`, `auftraege/LIESMICH.md`.
  NICHT: andere Teile. Grundlage ist main (MoveEye 4.44.1) – kein Hol-Schritt nötig.

**Wichtig für dich:** jeden Befehl **einzeln** aufrufen, ohne `cd`, `&&`, `;`, `|`, Here-Docs (sonst wird er ohne Freigabe
abgelehnt). Python-Skripte so: `python3 werkzeuge/<name>.py <argumente>`. Bericht früh anlegen
(`auftraege/2026-12-07_auftrag-fix/bericht.md`) und laufend nachführen.

## Was (Fehler vom 06.12.2026, Besitzer)

1. **Alte Aufträge liefen nochmals:** `pa_poll` behält nur die 20 neusten beendeten Aufträge (`for n in done[20:]: d["tasks"].pop(n)`);
   ältere werden vergessen und beim nächsten Prüfen wieder «neu» (auto-start startete sie). Beheben: eine kompakte Liste aller je
   gesehenen Ordner (Name + sha, z. B. `seen_names`, höchstens ~2000) bleibt immer; ein Ordner mit vorhandener Einsendung
   `einsendung/*_auftrag-<ordner>` oder in `auftraege/erledigt/` gilt nie mehr als «neu». Erneut nur über «↻ Nochmal starten».
2. **«Nach:»-Sperre hielt nicht:** am 06.12. 22:50 starteten menue-web-2 / -fenster / -simulator / ruhemodus-einfach, obwohl
   menue-web-1 «abgebrochen (Zeitlimit)» war. Im Code sehen `pa_deps_missing` / `_pa_remote_done` richtig aus – mit einem Test
   nachstellen, wie es passieren konnte (Zustand aus 4.43.1 ohne Feld `nach`; Aufgaben vor dem Update eingelesen und nicht neu
   geparst; Liste gekürzt …) und beheben. Regel: starten nur, wenn **jeder** Vorgänger als Einsendung mit «**Ergebnis:** fertig»
   vorliegt (oder erledigt auf main mit diesem Ergebnis).
3. **Falsches «fertig»:** diese Aufträge hörten nach 1 Min. auf, ohne etwas zu ändern, und wurden als «fertig» eingesandt.
   «fertig» nur, wenn Claude Code das ausdrücklich meldet bzw. der Bericht nicht «nicht fertig» / «aufgehört» sagt; ohne geänderte
   Programmdatei und mit Abbruch-Text → «nicht fertig: <Grund>». Reine Berichts-Aufträge: der Bericht zählt als Änderung.
4. **Befehle im Auftrag:** Claude Code verkettete Befehle (`cd … && python3 …`, `;`, Here-Docs) – die wurden ohne Freigabe
   abgelehnt. In `PA_PROMPT` und `CLAUDE_PI.md` deutlich sagen: jeder Befehl einzeln, kein cd/&&/;/|/Here-Doc. Prüfen, ob
   `Bash(cd *)` harmlos erlaubt werden kann (nur innerhalb des Arbeitsordners) – sonst nur der Hinweis.
5. Tests in `pi_claude_test.py` für 1–3.

## Wie testen

`python3 werkzeuge/bauen.py`, `python3 werkzeuge/bauen.py --pruefen`, `python3 werkzeuge/ci_lauf.py --pruefen`,
`python3 werkzeuge/pi_claude_test.py --nur a`.

## Ergebnis (MoveEye)

- fertig · Einsendung `einsendung/2026-12-07_auftrag-2026-12-07_auftrag-fix` · Kosten $4.3006 · 07.12.2026 01:28
