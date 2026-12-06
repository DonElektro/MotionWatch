# Auftrag: Mehrere Pi-Aufträge gleichzeitig, «Nach:»-Ketten, gedrosselt bei Schutz an

- **Von:** Koordinator (Claude), freigegeben von Elektro
- **Budget USD:** 12.00
- **Dateien:** `quelle/639zzzzzzzt_pi_claude.py` (Runner, Liste Web + Fenster), `quelle/639zzzzzzzt_entwickler_kopie.py` (nur wenn
  für Arbeitsordner nötig), Update-Haken in Teil 390 (wartet auf laufende Aufträge), Texte de/en/fr/it/rm, `auftraege/LIESMICH.md`,
  `auftraege/_vorlage/auftrag.md`, `CLAUDE_PI.md`, Tests `werkzeuge/pi_claude_test.py`. NICHT: Menü-Teile, Video-Teile.

## Was (Entscheide des Besitzers 06.12.2026)

1. **Gleichzeitig:** neue Einstellung «Aufträge gleichzeitig» 1–4, Standard 2 (Admin). Jeder laufende Auftrag bekommt einen eigenen
   Arbeitsordner (`git worktree add` aus der Entwickler-Kopie auf origin/main, unter einem eigenen Ordner neben der Kopie, z. B.
   `…/Claude/auftraege-arbeit/<name>/`), Einsendung wie bisher aus diesem Ordner, danach den Worktree mit `git worktree remove`
   wegräumen (nur den eigenen, nie per Wildcard). Die Entwickler-Kopie selbst bleibt für den Besitzer frei. Rettung nach Neustart
   und «Weiter mit mehr Budget» pro Worktree.
2. **Ketten:** neue Zeile in auftrag.md «- **Nach:** <ordner>[, <ordner>]» → startet erst, wenn alle genannten Aufträge als
   Einsendung mit «Ergebnis: fertig» vorliegen; ist einer nicht fertig / abgebrochen → «⏸ wartet auf <ordner>» (kein Fehler).
   Anzeige in der Liste. Vorlage + LIESMICH + CLAUDE_PI.md ergänzen. `werkzeuge/einsendung_holen.py` (holt eine fertige
   Einsendung in den Arbeitsordner) im Hinweis erwähnen.
3. **Schutz an:** dann läuft **höchstens 1** Auftrag, gedrosselt: `nice 19` + `ionice -c3`, auf 1 Kern beschränkt (taskset /
   os.sched_setaffinity, wo verfügbar), Push beim Start («▶ läuft gedrosselt, Schutz ist an») und beim Ende. Laufen beim
   Einschalten des Schutzes mehrere: der älteste läuft gedrosselt weiter, die anderen werden angehalten (SIGSTOP) und laufen nach
   dem Ausschalten weiter (SIGCONT) – oder, falls das nicht sicher geht, sauber beenden + «↻ Nochmal starten» mit Teilstand.
   **Bei Alarm** werden alle Aufträge angehalten (SIGSTOP) und nach dem Alarm fortgesetzt. Erkennung / Alarm haben immer Vorrang.
4. Update/Neustart wartet weiter, bis kein Auftrag mehr läuft (alle Arbeitsordner).
5. Kostenkontrolle: Monatsbudget gilt für alle zusammen; vor dem Start eines weiteren Auftrags prüfen.

## Wie testen

`python3 werkzeuge/bauen.py --pruefen`, `python3 werkzeuge/ci_lauf.py --pruefen`, `python3 werkzeuge/pi_claude_test.py` (mit
nachgestelltem `claude`: 2 gleichzeitig in 2 Worktrees, «Nach:» wartet, Schutz an → nur 1 und gedrosselt, Alarm → angehalten /
fortgesetzt), Selbsttest. Grosse Tests laufen danach auf GitHub.

## Ergebnis (MoveEye)

- fertig · Einsendung `einsendung/2026-12-06_auftrag-2026-12-06_parallel-auftraege` · Kosten $6.6269 · 06.12.2026 19:57
