# Bericht Auftrag 2026-12-07_auftrag-fix

## Ursache «Nach:»-Sperre (Punkt 2)

Wahrscheinlichste Ursache: um 22:50 lief auf dem Pi noch **4.43.1**. Diese Version kannte «Nach:» überhaupt nicht
(`git grep` auf c93a3ce~1: kein `pa_deps_missing`, Zeitlimit fest 45 Min. – genau der Text «abgebrochen (Zeitlimit 45 Min.)»
von menue-web-1). 4.44.0 kam um 21:34 heraus, aber das automatische Update wartet, solange ein Auftrag läuft
(`update_wait_reason`). Als menue-web-1 am Zeitlimit endete, startete 4.43.1 die nächsten Aufträge nacheinander (ohne
«Nach:»); erst danach (ca. 22:58) kam das Update auf 4.44.0, das dann die alten Aufträge nochmals startete (Punkt 1).

Dazu Schwachstellen im Code von 4.44.x, die zum gleichen Fehler führen konnten (im Test nachgestellt):
- `_pa_remote_done` suchte «**Ergebnis:** fertig» irgendwo in der notiz.md – auch im Bericht von Claude Code darunter
  (zitiert ein Bericht die Regel, zählte ein abgebrochener Vorgänger als fertig). Das wurde dauerhaft in `remote_done` gemerkt.
- Das Muster `_auftrag-<name>(-\d)?` nahm auch die Einsendung eines anderen Auftrags `<name>-2` als Einsendung von `<name>`.
- Ein gespeichertes `nach: []` (oder ein Zustand einer älteren Version) wurde nicht nochmals aus dem Text gelesen.

## Geändert

- `quelle/639zzzzzzzt_pi_claude.py`
  1. **Alte Aufträge:** neue Liste `seen` (Name → sha, höchstens 2000) in `pi_auftraege.json`; `pa_trim` kürzt die Liste wie
     bisher auf die 20 neusten beendeten, aber alle bleiben in `seen`. Ein unbekannter Ordner mit einer Einsendung
     `einsendung/*_auftrag-<ordner>` oder einem Ordner in `auftraege/erledigt/` gilt nie als neu (Protokollzeile). Antwortet
     GitHub bei dieser Prüfung nicht, wird der Ordner nicht auf Verdacht neu, sondern beim nächsten Nachschauen geprüft.
  2. **«Nach:»:** immer auch aus dem Text gelesen; «fertig» zählt nur im Kopf der notiz.md (`- **Ergebnis:** fertig` vor dem
     ersten `## `) bzw. im letzten «## Ergebnis (MoveEye)» von `erledigt/…/auftrag.md`; Einsendungen mit «-k»-Endung (oder
     Namen, die so enden) nur mit passender Kopfzeile `# Einsendung: auftrag-<name>`; neues Merkfeld `remote_fertig` (das alte
     `remote_done` wird nicht mehr verwendet); kurz vor dem Lauf wird «Nach:» nochmals geprüft – fehlt ein Vorgänger, geht der
     Auftrag zurück auf neu.
  3. **Falsches «fertig»:** neue Funktion `pa_verdict`. Sagen Schlussantwort / laufender Bericht / letzter Text «nicht fertig»
     oder «aufgehört» → «nicht fertig»; ohne geänderte Datei (ohne `.auftrag_bericht.md` und gebaute Dateien) und mit
     Abbruch-Text («Exit 1», «höre auf», «abgebrochen», «Vorgänger … nicht», «keine Änderungen» …) → «nicht fertig»; ohne
     Änderung und ganz ohne Bericht → «nichts geändert, kein Bericht». Zitate in «…», „…“, "…", `…` zählen nicht.
     Dann: notiz.md «**Ergebnis:** nicht fertig: <Grund>», erledigt/…/auftrag.md «- nicht fertig: <Grund>», Zustand
     «nicht fertig», Push «⚠». Eine Berichtsdatei (z. B. `auftraege/<name>/bericht.md`) zählt als Änderung.
  4. **Befehle:** `PA_PROMPT` sagt deutlich: jeden Befehl einzeln, kein cd / && / ; / | / Here-Doc / $( ); dazu: beim
     Aufhören «nicht fertig: <Grund>» in den Bericht. `Bash(cd *)` habe ich **nicht** erlaubt: die Regel lässt sich nicht auf
     den Arbeitsordner beschränken, und mit `cd ..` davor würden die erlaubten git-Befehle (switch, commit …) in der
     Entwickler-Kopie des Besitzers statt im Arbeitsordner laufen. Darum nur der Hinweis.
  - Anleitung (HELP_PC de/en/fr/it/rm): ein Satz zu «fertig» und «einmal gesehen = nie mehr von selbst». Neuer Text
    «nothing changed, no report» in 5 Sprachen. Selbsttest des Teils ergänzt.
- `werkzeuge/pi_claude_test.py`: Abschnitt 11 (Tests zu 1–4); der GitHub-Ersatz kann jetzt `git/matching-refs`,
  `eingang/<ordner>/notiz.md?ref=einsendung/<ordner>` und `auftraege/erledigt/`; neue Modi des nachgestellten Claude
  («quit»: hört sofort ohne Änderung auf, «bericht»: reiner Berichts-Auftrag).
- `CLAUDE_PI.md`: Abschnitt «Befehle (headless: jeder einzeln)», Hinweis «nicht fertig: <Grund>».
- `auftraege/LIESMICH.md`: «fertig» nur, wenn es stimmt; einmal ist einmal; Befehle im Auftrag; neue Felder erst nach dem Update.
- Gebaut (`webcam_bewegung_4_44_1.py`, ZIP, LANDKARTE.md) – keine neue Nummer.

## Tests

- `python3 werkzeuge/bauen.py` und `--pruefen`: ok
- `python3 werkzeuge/ci_lauf.py --pruefen`: ok
- `python3 werkzeuge/pi_claude_test.py --nur a`: OK (alle bisherigen und die neuen Prüfungen, zweimal gelaufen), u. a.:
  gekürzte Liste → nicht wieder neu; Zustand weg + Einsendung da → nicht neu; Ordner in erledigt/ → nicht neu; GitHub stumm →
  nicht neu; 25 alte fertige → keiner neu; Zustand ohne `nach` / mit `nach: []` → wartet; Vorgänger abgebrochen mit «fertig»
  nur im Bericht und fremder «-2»-Einsendung → wartet (auch mit altem `remote_done`); Vorgänger fertig → startet; Lauf ohne
  Änderung mit «Exit 1 … höre auf» → «nicht fertig: …», Nachfolger wartet; reiner Berichts-Auftrag → fertig.
- Nicht gelaufen: Teil B (HTTP/Browser), der grosse Selbsttest der ganzen Datei. Dass die neuen Tests mit dem alten Code
  fehlschlagen, habe ich aus dem Code abgeleitet, nicht ausgeführt.

## Offen / Fragen

- `werkzeuge/einsendung_holen.py` prüft ebenfalls nur `"**Ergebnis:** fertig" in notiz` (gleiche Schwäche) – nicht in meiner
  Dateiliste, darum nicht geändert. Vorschlag: dort ebenfalls nur den Kopf der notiz.md prüfen.
- Aufträge, die 4.44.x schon fälschlich als «fertig» gemerkt hat (`done_names`, Zustand «done», z. B. menue-web-2), bleiben auf
  dem Pi «fertig» – ein Nachfolger mit «Nach: menue-web-2» würde starten. Soll MoveEye solche Einträge einmalig neu auf GitHub
  prüfen? Nicht gemacht (nichts entfernen ohne Nachfrage).
- Ein Ordner, der nur noch in `seen` steht, hat keinen «↻ Nochmal starten»-Knopf (er ist nicht mehr in der Liste). Nochmal
  geht dann nur über einen neuen Ordner. Ist das recht, oder sollen gekürzte Aufträge in einer Kurzliste mit Knopf bleiben?
- Die Wortliste für Abbruch-Text ist bewusst eher streng (lieber einmal «nicht fertig» zu viel). Steht in einem fertigen Bericht
  ausserhalb von Zitaten z. B. «Punkt 4 noch nicht fertig» (ohne Anführungszeichen), wird er als «nicht fertig» eingesandt.
- Gegen den eigentlichen Auslöser (alte Version kennt neue Felder nicht) hilft Code in der neuen Version nicht; Hinweis steht in
  LIESMICH.md (Ketten erst nach dem Update ablegen oder «Pausiert: ja»).
