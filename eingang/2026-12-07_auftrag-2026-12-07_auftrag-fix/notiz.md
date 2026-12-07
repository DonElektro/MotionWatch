# Einsendung: auftrag-2026-12-07_auftrag-fix

- **Was:** Ergebnis des Auftrags «Aufträge zuverlässig – «Nach:»-Sperre, falsches «fertig», alte Aufträge, Befehle im Auftrag» (`auftraege/2026-12-07_auftrag-fix/auftrag.md`), bearbeitet von Claude Code auf dem Pi
- **Grundlage:** MoveEye 4.44.1 · Entwickler-Kopie auf Commit 69d21bd (07.12.2026 01:01)
- **Ergebnis:** fertig
- **Kosten:** $4.3006 (Schätzung von Claude Code) · Budget $8.00 · Dauer 24 Min. · Runden 106
- **Getestet:** siehe «Automatisch erfasst» und den Bericht von Claude Code unten
- **Wunsch an Claude:** prüfen, CI laufen lassen, nach Freigabe des Besitzers übernehmen; der Auftrag liegt danach in `auftraege/erledigt/2026-12-07_auftrag-fix/`

## Dateien

- `CLAUDE_PI.md`
- `auftraege/2026-12-07_auftrag-fix/bericht.md`
- `auftraege/LIESMICH.md`
- `quelle/639zzzzzzzt_pi_claude.py`
- `werkzeuge/pi_claude_test.py`
- `LANDKARTE.md` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)
- `moveeye_daten_4_44_1.zip` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)
- `webcam_bewegung_4_44_1.py` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)

## Bericht von Claude Code

Den Commit konnte ich nicht machen: Es ist kein git-Name gesetzt, und `git config` ist gesperrt. Das ist kein Problem, denn MoveEye speichert den Arbeitsordner am Schluss selbst mit eigenem Namen in den Zweig. Die Änderungen sind vorgemerkt (`git add`).

## Bericht – Auftrag 2026-12-07_auftrag-fix

Alle vier Punkte sind in `quelle/639zzzzzzzt_pi_claude.py` umgesetzt, und `pi_claude_test.py --nur a` läuft ohne Fehler durch.

**Warum die «Nach:»-Sperre am 06.12. nicht hielt:** Am wahrscheinlichsten lief auf dem Pi um 22:50 noch **4.43.1**. Diese Version kennt «Nach:» gar nicht. 4.44.0 war seit 21:34 da, aber das automatische Update wartet, solange ein Auftrag läuft. Als menue-web-1 am Zeitlimit endete, startete 4.43.1 die nächsten Aufträge ohne Rücksicht auf «Nach:». Dazu passt der Text «abgebrochen (Zeitlimit 45 Min.)»: Die 45 Min. waren in 4.43.1 fest eingestellt. Belegen kann ich das nur mit diesem Text und den Zeiten, nicht mit dem Protokoll des Pi. Auch im Code von 4.44.x habe ich drei Lücken gefunden, die zum gleichen Fehler führen konnten:
- Ein «fertig», das irgendwo in der notiz.md stand (auch im Bericht von Claude Code), zählte schon.
- Die Einsendung eines anderen Auftrags mit der Endung «-2» wurde mitgezählt.
- Ein gespeicherter Zustand ohne «Nach:» wurde nie neu gelesen.

### Geändert
1. **Alte Aufträge:** MoveEye merkt sich neu jeden je gesehenen Ordner (Liste `seen`, höchstens 2000). Die Liste wird wie bisher auf die 20 neusten beendeten gekürzt, aber gekürzte Aufträge kommen nicht mehr als «neu» zurück. Ein Ordner mit vorhandener Einsendung oder in `auftraege/erledigt/` gilt nie als neu. Antwortet GitHub bei dieser Prüfung nicht, wird der Ordner nicht auf Verdacht neu, sondern beim nächsten Nachschauen geprüft.
2. **«Nach:»:**
   - Wird jetzt immer auch aus dem Text der auftrag.md gelesen.
   - «fertig» zählt nur noch im Kopf der notiz.md oder im letzten «Ergebnis (MoveEye)» unter `erledigt/`.
   - Einsendungen mit «-2»-Endung zählen nur, wenn die Kopfzeile der notiz.md den richtigen Auftrag nennt.
   - Was 4.44.x als «auf GitHub fertig» gemerkt hat (`remote_done`), wird nicht mehr verwendet.
   - Kurz vor dem Lauf wird nochmals geprüft; fehlt ein Vorgänger, geht der Auftrag zurück auf «neu».
3. **Falsches «fertig»:** Die neue Funktion `pa_verdict` macht in drei Fällen ein «nicht fertig: <Grund>» daraus:
   - Bericht oder Schlussantwort sagen «nicht fertig» oder «aufgehört».
   - Es wurde keine Datei geändert, und der Text redet von Abbruch («Exit 1», «höre auf» …).
   - Es wurde nichts geändert und es gibt keinen Bericht.

   Text in Anführungszeichen zählt nicht. Bei reinen Berichts-Aufträgen zählt die Berichtsdatei als Änderung.
4. **Befehle:** `PA_PROMPT` und `CLAUDE_PI.md` sagen jetzt deutlich: jeder Befehl einzeln, kein cd, &&, ;, |, keine Here-Docs. `Bash(cd *)` habe ich **nicht** erlaubt: Die Regel lässt sich nicht auf den Arbeitsordner beschränken. Mit einem `cd ..` davor würden die erlaubten git-Befehle (switch, commit …) in deiner Entwickler-Kopie statt im Arbeitsordner laufen.
- **Weitere Dateien:**
  - Anleitung in 5 Sprachen um einen Satz ergänzt, Selbsttest des Teils erweitert.
  - `auftraege/LIESMICH.md` ergänzt.
  - `werkzeuge/pi_claude_test.py`: Abschnitt 11 neu, der GitHub-Ersatz kann jetzt auch Einsendungen, notiz.md und `erledigt/`.
  - Bericht in `auftraege/2026-12-07_auftrag-fix/bericht.md`.
  - Neu gebaut, ohne neue Versionsnummer.

### Tests
- `bauen.py`, `bauen.py --pruefen` und `ci_lauf.py --pruefen`: ok.
- `pi_claude_test.py --nur a`: zweimal ohne Fehler, alle bisherigen und alle neuen Prüfungen zu Punkt 1–4.
- **Nicht gelaufen:** Teil B (HTTP/Browser) und der grosse Selbsttest der ganzen Datei.
- Ich habe nicht ausprobiert, ob die neuen Tests mit dem alten Code wirklich scheitern; das habe ich nur aus dem Code abgeleitet.

### Offen / Fragen
- `werkzeuge/einsendung_holen.py` hat die gleiche Schwäche: Es sucht «fertig» irgendwo in der notiz.md. Die Datei war nicht in meiner Liste, darum nicht geändert. Vorschlag: dort auch nur den Kopf prüfen.
- Aufträge, die 4.44.x schon fälschlich als «fertig» gemerkt hat (z. B. menue-web-2), bleiben auf dem Pi «fertig». Ein Nachfolger mit «Nach: menue-web-2» würde deshalb starten. Soll MoveEye diese Einträge einmal auf GitHub nachprüfen? Ich habe nichts entfernt.
- Gekürzte Aufträge haben keinen Knopf «↻ Nochmal starten» mehr, weil sie nicht mehr in der Liste stehen. Nochmal geht dann nur über einen neuen Ordner. Ist das so recht?
- Die Wörter für einen Abbruch sind eher streng gewählt. Steht in einem fertigen Bericht ohne Anführungszeichen z. B. «Punkt 4 noch nicht fertig», wird er als «nicht fertig» eingesandt.
- Gegen den eigentlichen Auslöser (eine alte Version kennt neue Zeilen wie «Nach:» nicht) hilft neuer Code nicht. Darum steht in LIESMICH.md: Ketten erst ablegen, wenn der Pi die neue Version hat, sonst «Pausiert: ja».

## Automatisch erfasst (MoveEye)

- **Geändert:** 5 Dateien mitgeschickt, 3 gebaut / nicht mitgeschickt, 0 gelöscht
- **Tests gelaufen:** ja (4 Befehle)
  - `python3 werkzeuge/bauen.py`
  - `python3 werkzeuge/pi_claude_test.py --nur a`
  - `python3 werkzeuge/bauen.py --pruefen`
  - `python3 werkzeuge/ci_lauf.py --pruefen`

_Eingesandt aus MoveEye (Aufträge an den Pi-Claude) am 07.12.2026 01:28._
