# Einsendung: auftrag-2026-12-06_parallel-auftraege

- **Was:** Ergebnis des Auftrags «Mehrere Pi-Aufträge gleichzeitig, «Nach:»-Ketten, gedrosselt bei Schutz an» (`auftraege/2026-12-06_parallel-auftraege/auftrag.md`), bearbeitet von Claude Code auf dem Pi
- **Grundlage:** MoveEye 4.43.1 · Entwickler-Kopie auf Commit ab7554f (06.12.2026 19:18)
- **Ergebnis:** fertig
- **Kosten:** $6.6269 (Schätzung von Claude Code) · Budget $12.00 · Dauer 36 Min. · Runden 110
- **Getestet:** siehe «Automatisch erfasst» und den Bericht von Claude Code unten
- **Wunsch an Claude:** prüfen, CI laufen lassen, nach Freigabe des Besitzers übernehmen; der Auftrag liegt danach in `auftraege/erledigt/2026-12-06_parallel-auftraege/`

## Dateien

- `CLAUDE_PI.md`
- `auftraege/LIESMICH.md`
- `auftraege/_vorlage/auftrag.md`
- `quelle/639zzzzzzzt_pi_claude.py`
- `werkzeuge/pi_claude_test.py`
- `LANDKARTE.md` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)
- `moveeye_daten_4_43_1.zip` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)
- `webcam_bewegung_4_43_1.py` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)

## Bericht von Claude Code

# Bericht: Mehrere Pi-Aufträge gleichzeitig, «Nach:»-Ketten, gedrosselt bei Schutz an

Alles aus dem Auftrag ist umgesetzt, und die Tests auf dem Pi sind grün. **Nicht committet:** Auf dem Pi ist keine git-Identität gesetzt, und `git config` / `git -c …` sind im Auftrag gesperrt. Die Änderungen sind darum nur mit `git add` bereitgestellt, im Zweig `auftrag/2026-12-06_parallel-auftraege` (MoveEye committet sie beim Einsenden). Ein echter Lauf mit dem echten Claude Code ist nicht getestet.

## Geändert
- **`quelle/639zzzzzzzt_pi_claude.py`** (Web und Fenster, Texte in 5 Sprachen, Anleitung):
  - **Gleichzeitig:** neue Einstellung «Aufträge gleichzeitig» 1–4, Standard 2, nur für den Administrator.
    - Jeder Auftrag bekommt einen eigenen Arbeitsordner `…/Claude/auftraege-arbeit/<name>/` (`git worktree add` auf origin/main, vorher `git fetch`).
    - Die Entwickler-Kopie bleibt für dich frei. Nur die kurzen git-Schritte belegen sie für einen Moment.
    - Nach dem Lauf: Einsendung aus diesem Ordner, alles in den eigenen Zweig committen, dann nur genau diesen Ordner wegräumen (`git worktree remove`). Ein fremder Ordner wird nie gelöscht.
    - «➕ Weiter mit mehr Budget» und die Rettung nach einem Neustart funktionieren pro Arbeitsordner (Zweig `…-abgebrochen`).
  - **Ketten:** Die Zeile `- **Nach:** a, b` lässt einen Auftrag erst starten, wenn a und b mit «fertig» eingesandt sind. Das wird hier geprüft und auf GitHub (erledigt auf main oder Zweig `einsendung/…`).
    - Sonst steht er als «⏸ wartet auf a» in der Liste, ohne Fehler. «▶ Starten» ist dann gesperrt, und «selbst annehmen» überspringt ihn.
  - **Schutz an:** Es läuft höchstens 1 Auftrag, gedrosselt: nice 19, `ionice -c3` (wo vorhanden), nur 1 Kern. Push «▶ läuft gedrosselt, Schutz ist an» beim Start, die Push-Meldung am Ende sagt «gedrosselt».
    - Laufen beim Einschalten mehrere, läuft der älteste gedrosselt weiter. Die anderen werden angehalten (SIGSTOP) und laufen nach dem Ausschalten weiter (SIGCONT).
  - **Alarm:** Alle Aufträge werden angehalten und danach fortgesetzt.
    - Die angehaltene Zeit zählt nicht ans 45-Min.-Zeitlimit.
    - Wer länger als 24 h angehalten ist, wird sauber mit Bericht beendet.
    - «⏹ Abbrechen» gibt es pro Auftrag.
  - **Update / Neustart:** Er wartet auf alle laufenden Aufträge.
  - **Monatsbudget:** gilt für alle zusammen. Die Budgets der laufenden Aufträge werden vom Rest abgezogen und vor jedem Start geprüft.
- **Texte:** `auftraege/LIESMICH.md`, die Vorlage `auftraege/_vorlage/auftrag.md` (neue Zeile «Nach:») und `CLAUDE_PI.md` (Hinweis auf `werkzeuge/einsendung_holen.py` und die Arbeitsordner) sind ergänzt.
- **`werkzeuge/pi_claude_test.py`:**
  - Die bestehenden Teile sind auf die Arbeitsordner umgestellt. Das Warten wird jetzt mit einem Alarm geprüft statt mit «Schutz an».
  - Neu getestet: 2 Aufträge in 2 Arbeitsordnern, der dritte wird abgelehnt.
  - Neu getestet: Schutz an (einer gedrosselt mit nice 19 und 1 Kern, der andere angehalten), Schutz aus, Alarm.
  - Neu getestet: «Nach:»-Kette und Rettung im Arbeitsordner.
  - Der Test entfernt jetzt `ANTHROPIC_API_KEY` aus seiner Umgebung. In einem Auftrag war er sonst immer rot.
- Mit `bauen.py` neu gebaut, ohne neue Nummer. Teil 390 und `639zzzzzzzt_entwickler_kopie.py` habe ich nicht geändert: Die Update-Wartefunktion steckt schon im Teil pi_claude.

## Tests
- `bauen.py --pruefen`: ok
- `ci_lauf.py --pruefen`: ok
- `pi_claude_test.py --nur a`: OK, inklusive der neuen Teile
- `pi_claude_test.py --nur b` (über HTTP, ohne Browser): OK
- `pi_claude_install_test.py`: OK
- **Nicht gelaufen:** der ganze Selbsttest (`--self-test`; nur der Selbsttest dieses Teils lief im Test), der Browser-Test und ein echter Lauf mit Claude Code.

## Offen / Fragen
- «Aufträge gleichzeitig» ist in `pi_auftraege.json` gespeichert (wie «selbst annehmen»), nicht in den allgemeinen Einstellungen. Ist das ok so?
- Ich habe den Entscheid so gelesen, dass Aufträge bei «Schutz an» jetzt gedrosselt laufen statt zu warten. Ist das gewollt?
- Anhalten mitten in einem API-Aufruf: Bei sehr langem Anhalten kann ein Lauf mit Fehler enden, dann hilft «↻ Nochmal starten». Mit dem echten Claude Code nicht geprüft.
- nice 19 lässt sich ohne root nicht zurücknehmen. Nach dem Ausschalten des Schutzes bekommt ein Lauf wieder alle Kerne und normale I/O-Priorität, bleibt aber bei nice 19.
- Jeder Arbeitsordner ist ein voller Checkout. Vor dem Anlegen wird der freie Platz geprüft; bei wenig Platz eher 1 Auftrag gleichzeitig einstellen.
- Die Meldung nach «▶ Starten» («wartet, solange der Schutz an ist …») stimmt nicht mehr ganz. Ich habe sie nicht geändert, um nicht ohne Rückfrage fünf Übersetzungen umzuschreiben.
- Die Zweige `auftrag-<name>-…` bleiben wie bisher in der Kopie und müssen von Hand aufgeräumt werden.

## Automatisch erfasst (MoveEye)

- **Geändert:** 5 Dateien mitgeschickt, 3 gebaut / nicht mitgeschickt, 0 gelöscht
- **Tests gelaufen:** ja (17 Befehle)
  - `grep -c '"git is working on the copy …"\|"git could not do it"' quelle/639zzzzzzzt_entwickler_kopie.py; python3 - <<'PYEOF' p="quelle/639zzzzzzzt_pi_claude.py" s=open(p,encoding="utf-8").read() anchor`
  - `timeout 600 python3 werkzeuge/bauen.py --pruefen 2>&1 | tail -15`
  - `timeout 900 python3 werkzeuge/bauen.py 2>&1 | tail -15 && timeout 600 python3 werkzeuge/bauen.py --pruefen 2>&1 | tail -5; git status --short`
  - `timeout 900 python3 werkzeuge/bauen.py > .bau.log 2>&1; echo rc=$?; tail -15 .bau.log`
  - `timeout 900 python3 werkzeuge/bauen.py 2>&1 | tail -15`
  - `timeout 900 python3 werkzeuge/bauen.py --pruefen 2>&1 | tail -8; git status --short`
  - `python3 - <<'PYEOF' p="werkzeuge/pi_claude_test.py" s=open(p,encoding="utf-8").read() anchor='ok(ns["pi_claude_selftest"](), "Selbsttest des Teils")\n' new=r''' # ---- 9b. a restart in the middle of a`
  - `timeout 900 python3 werkzeuge/pi_claude_test.py --nur a 2>&1 | tail -60`
  - `timeout 900 python3 werkzeuge/pi_claude_test.py --nur a 2>&1 | grep -v "^ ok" | head -20`
  - `timeout 900 python3 werkzeuge/bauen.py 2>&1 | tail -2 && timeout 900 python3 werkzeuge/pi_claude_test.py --nur a 2>&1 | grep -v "^ ok" | head -20`
  - `timeout 600 python3 werkzeuge/pi_claude_test.py --nur b 2>&1 | tail -6; cat auftraege/_vorlage/auftrag.md; grep -n "Pausiert\|einsendung_holen\|Budget\|nacheinander\|gleichzeitig" auftraege/LIESMICH.m`
  - `python3 - <<'PYEOF' p="quelle/639zzzzzzzt_pi_claude.py" s=open(p,encoding="utf-8").read() i=s.index("HELP_PC = {"); j=s.index("\n}\n",i) H=s[i:j] R={"de":[("Er läuft nur nach deinem Klick auf «▶ Start`
  - `grep -rln 'PC\["run"\]\|pa_cancel()\|"running": PC' werkzeuge/ quelle/ | head; timeout 900 python3 werkzeuge/bauen.py 2>&1 | tail -1; timeout 900 python3 werkzeuge/bauen.py --pruefen 2>&1 | tail -3`
  - `timeout 600 python3 werkzeuge/ci_lauf.py --pruefen 2>&1 | tail -6`
  - `timeout 900 python3 werkzeuge/pi_claude_test.py --nur a 2>&1 | grep -v "^ ok" | head; timeout 300 python3 werkzeuge/pi_claude_install_test.py 2>&1 | tail -2`
  - `python3 - <<'PYEOF' open(".auftrag_bericht.md","w",encoding="utf-8").write("""# Bericht: 2026-12-06_parallel-auftraege ## Geändert - 'quelle/639zzzzzzzt_pi_claude.py' (Runner, Liste Web + Fenster, Tex`
  - `python3 - <<'PYEOF' open(".auftrag_bericht.md","w",encoding="utf-8").write("""# Bericht: 2026-12-06_parallel-auftraege ## Geändert - 'quelle/639zzzzzzzt_pi_claude.py' (Runner, Liste Web + Fenster, Tex`

_Eingesandt aus MoveEye (Aufträge an den Pi-Claude) am 06.12.2026 19:57._
