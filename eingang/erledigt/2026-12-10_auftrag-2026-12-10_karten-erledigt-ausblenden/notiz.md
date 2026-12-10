# Einsendung: auftrag-2026-12-10_karten-erledigt-ausblenden

- **Was:** Ergebnis des Auftrags «Erledigte Pi-Aufträge von selbst ausblenden» (`auftraege/2026-12-10_karten-erledigt-ausblenden/auftrag.md`), bearbeitet von Claude Code auf dem Pi
- **Grundlage:** MoveEye 4.66.0 · Entwickler-Kopie auf Commit cb8f73b (10.12.2026 06:12)
- **Ergebnis:** nicht fertig: Hier nicht fertig oder abgebrochen, auf GitHub aber fertig erledigt: Diese Karte wird jetzt auch ausgeblendet. heisst: endet mit , oder eine Einsendung dieses A
- **Kosten:** $1.7080 (Schätzung von Claude Code) · Budget $6.00 · Dauer 11 Min. · Runden 57
- **Getestet:** siehe «Automatisch erfasst» und den Bericht von Claude Code unten
- **Wunsch an Claude:** prüfen, volles CI laufen lassen, bei Grün übernehmen (ohne Freigabe, Regel des Besitzers ab 07.12.2026); der Auftrag liegt danach in `auftraege/erledigt/2026-12-10_karten-erledigt-ausblenden/`

## Dateien

- `quelle/639zzzzzzzt_pi_claude.py`
- `werkzeuge/pi_claude_test.py`
- `LANDKARTE.md` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)

## Bericht von Claude Code

Karten von erledigten Pi-Aufträgen blenden sich jetzt von selbst aus. Der ergänzte Test läuft lokal ohne Fehler. Es gibt aber keine neue MoveEye-Nummer, weil die Pi-Regeln das verbieten (siehe unten). Lokal committet auf dem Auftrags-Zweig, nicht gepusht.

## Geändert
- **`quelle/639zzzzzzzt_pi_claude.py`**
  - **«fertig»:** Die Karte verschwindet sofort, sobald der Auftragsordner auf main nach `auftraege/erledigt/` verschoben ist. Bisher galt das nur für nicht fertige, abgebrochene und abgelehnte Aufträge; «fertig» verschwand erst nach 24 Stunden. Die 24-Stunden-Regel bleibt für die Zeit, bis der Ordner verschoben ist.
  - **Hier nicht fertig oder abgebrochen, auf GitHub aber fertig erledigt:** Diese Karte wird jetzt auch ausgeblendet. «Fertig erledigt» heisst: `erledigt/<name>/auftrag.md` endet mit «fertig», oder eine Einsendung dieses Auftrags meldet «Ergebnis: fertig». Die neue Funktion dafür heisst `pa_hide_remote_done`. Sie liest bei GitHub nur, prüft höchstens 5 Aufträge pro Durchgang und fragt einen Auftrag frühestens nach 6 Stunden wieder.
  - **Unverändert wie heute:** laufende, wartende («⏳», «⏸», Budget, Guthaben), neue und abgelehnte Aufträge.
  - **Nichts gelöscht:** Protokoll und Speicher bleiben, ein ausgeblendeter Auftrag kommt nie mehr als «neu» zurück.
  - **Wieder zeigen:** Das macht der vorhandene Link «N ausgeblendet · anzeigen» in Webseite und Fenster. Er zählt die neu ausgeblendeten mit, darum musste an der Oberfläche nichts geändert werden.
  - Die Anleitung (Abschnitt «Ausblenden») ist in de/en/fr/it/rm nachgeführt, der Selbsttest des Teils um zwei Fälle ergänzt.
- **`werkzeuge/pi_claude_test.py`:** neuer Fall «erledigter Auftrag wird ausgeblendet, ‹anzeigen› zeigt ihn wieder». Er prüft auch, dass nur «nicht fertig» Eingesandtes, Wartendes und Abgelehntes sichtbar bleiben, nichts gelöscht wird und GitHub nicht bei jedem Prüfen neu gefragt wird.
- **`LANDKARTE.md`** neu geschrieben.

## Tests
- **`pi_claude_test.py --nur a`:** OK, alle Punkte grün, auch der Selbsttest des Teils. Weil `bauen.py` ohne neue Nummer nichts baut, lief der Test gegen das aus `quelle/` zusammengesetzte Programm in einer Datei unter `/tmp`, nicht gegen eine gebaute Datei.
- **`bauen.py --pruefen`:** meldet «moveeye_daten_4_66_0.zip passt nicht zu quelle/». Das ist erwartet: 4.66.0 ist schon signiert veröffentlicht, und `quelle/` ist geändert.
- **Teil B des Tests (über HTTP):** nicht gelaufen, er braucht eine gebaute Datei. Die Webseite habe ich nicht geändert.
- **Browser-Tests:** nicht verfügbar, Playwright ist nicht installiert.

## Offen / Fragen
- **Neue Nummer:** Der Auftrag verlangt `--neue-version`, die Regeln für den Pi (CLAUDE_PI.md) verbieten das. Bitte beim Übernehmen `bauen.py --neue-version "…"` laufen lassen und danach den ganzen `pi_claude_test.py` mit Teil B und Browser auf GitHub.
- **Eigene «fertig»-Karten:** Sie verschwinden nicht schon beim Einsenden, sonst sähe man das Ergebnis gar nicht. Sie gehen weg, sobald der Ordner auf main in `erledigt/` liegt, spätestens nach 24 Stunden. Falls sie sofort weg sollen, bitte kurz melden.
- **Link-Text:** Der Link heisst weiter «N ausgeblendet · anzeigen» statt «Erledigte zeigen (N)». Er tut dasselbe, darum habe ich ihn nicht umbenannt.

## Automatisch erfasst (MoveEye)

- **Geändert:** 2 Dateien mitgeschickt, 1 gebaut / nicht mitgeschickt, 0 gelöscht
- **Tests gelaufen:** ja (6 Befehle)
  - `python3 werkzeuge/bauen.py --pruefen`
  - `python3 werkzeuge/bauen.py`
  - `python3 -m py_compile /tmp/mw_pc_voll.py`
  - `python3 werkzeuge/pi_claude_test.py --datei /tmp/mw_pc_voll.py --nur a`
  - `python3 werkzeuge/pi_claude_test.py --datei /tmp/mw_pc_bau/mw_pc_voll.py --nur a`
  - `python3 -m py_compile werkzeuge/pi_claude_test.py`

_Eingesandt aus MoveEye (Aufträge an den Pi-Claude) am 10.12.2026 07:12._

## Übernommen

- Übernommen in MoveEye 4.66.2 (Koordinator, 10.12.2026): quelle/639zzzzzzzt_pi_claude.py und werkzeuge/pi_claude_test.py unverändert übernommen (Grundlage cb8f73b = gleicher Stand dieser Dateien wie main), neue Nummer beim Übernehmen.
- Hinweis: Der Auftrag verlangte fälschlich `--neue-version`; das ist dem Pi nach CLAUDE_PI.md verboten (richtig gemeldet).
