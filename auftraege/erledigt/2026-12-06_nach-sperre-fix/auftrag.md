# Auftrag: Fehler «Nach:»-Sperre und falsches «fertig» beheben

- **Von:** Koordinator (Claude), freigegeben von Elektro
- **Nach:** 2026-12-06_mehr-zeit
- **Budget USD:** 8.00
- **Zeitlimit Min.:** 90
- **Dateien:** `quelle/639zzzzzzzt_pi_claude.py`, `werkzeuge/pi_claude_test.py`, ggf. `werkzeuge/einsendung_holen.py`, CLAUDE_PI.md.
  NICHT: andere Teile.

## Start (zuerst!)

`python3 werkzeuge/einsendung_holen.py 2026-12-06_mehr-zeit` (bringt die Änderungen des vorigen Auftrags in deinen Arbeitsordner;
Exit 1 → aufhören und nur berichten). Bericht früh anlegen (`auftraege/2026-12-06_nach-sperre-fix/bericht.md`).

## Was (Fehler in 4.44.0, Besitzer 06.12.2026)

Am 06.12. um 22:50 starteten `menue-web-2`, `menue-fenster`, `menue-simulator`, `ruhemodus-einfach`, obwohl ihr Vorgänger
`menue-web-1` mit «abgebrochen (Zeitlimit 45 Min.)» eingesandt war. Sie hörten richtig nach 1 Min. auf (einsendung_holen Exit 1),
wurden aber als **«Ergebnis: fertig»** eingesandt – ohne eine geänderte Datei.
1. **«Nach:»-Sperre:** ein Auftrag startet nur, wenn **jeder** genannte Vorgänger als Einsendung mit «**Ergebnis:** fertig» vorliegt
   (oder in `auftraege/erledigt/` auf main mit diesem Ergebnis). Abgebrochen / nicht fertig / wartet auf Budget oder Zeit /
   «nichts geändert» → «⏸ wartet auf <ordner>». Ursache finden und im Bericht nennen.
2. **Kein falsches «fertig»:** endet Claude Code ohne geänderte Datei und sagt der Bericht / die letzte Antwort, dass aufgehört wurde
   (z. B. «Vorgänger nicht fertig», «Exit 1», «aufhören»), dann Ergebnis **«nicht fertig: <Grund>»**, nicht «fertig». Allgemein:
   «fertig» nur, wenn Claude Code das ausdrücklich meldet; sonst «nicht fertig». Für reine Berichts-Aufträge zählt der neue Bericht
   als Änderung.
3. **Alte Aufträge liefen nochmals** (06.12. 22:59–23:11 nach dem Update auf 4.44.0: menue-pruefen, nur-lesen-teil2,
   schliessen-knopf-teil2 – längst erledigt). **Ursache (Koordinator, 06.12. 23:20):** `pa_poll` behält nur die 20 neusten beendeten Aufträge (`for n in done[20:]: d["tasks"].pop(n)`); ältere werden vergessen und beim nächsten Prüfen wieder als «neu» gelesen, solange ihr Ordner noch in `auftraege/` liegt (auto-start startete sie dann). Für «Nach:» gibt es `done_names`, für das Erkennen bekannter Ordner nichts.
   Zur «Nach:»-Sperre: im Code sieht `pa_deps_missing` / `_pa_remote_done` richtig aus – bitte mit einem Test nachstellen, wie web-2 trotzdem starten konnte (z. B. Zustand aus 4.43.1 ohne Feld `nach`, Liste gekürzt, Einsendung «-2»-Endung, Aufgaben vor dem Update geparst) und
   und beheben: ein Ordner, zu dem es schon eine Einsendung `einsendung/*_auftrag-<ordner>` gibt (oder der in `auftraege/erledigt/`
   liegt), gilt nie mehr als «neu» – auch ohne gespeicherten Zustand. Erneut nur über «↻ Nochmal starten».
4. Tests in `pi_claude_test.py`: Vorgänger abgebrochen → wartet; Vorgänger «fertig» → startet; Auftrag ohne Änderung, der aufhört →
   «nicht fertig»; Zustand gelöscht + Einsendung vorhanden → nicht neu.

## Wie testen

`bauen.py --pruefen`, `ci_lauf.py --pruefen`, Selbsttest, `python3 werkzeuge/pi_claude_test.py --nur a`.

## Ergebnis (MoveEye)

- fertig · Einsendung `einsendung/2026-12-06_auftrag-2026-12-06_nach-sperre-fix` · Kosten $0.0713 · 06.12.2026 23:19
