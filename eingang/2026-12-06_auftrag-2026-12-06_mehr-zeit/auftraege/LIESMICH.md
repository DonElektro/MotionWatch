# auftraege/ – Aufträge an den Pi-Claude

Hier legen der Koordinator (Claude) oder der Besitzer kleine, klar umrissene Aufträge für **Claude Code auf dem Pi** ab:
je Auftrag ein Ordner `auftraege/<name>/` (Name: a-z 0-9 . _ -, z. B. `knopf-schutz-gross`) mit einer `auftrag.md` nach der
Vorlage `_vorlage/auftrag.md` (Titel, Von, Budget USD, Zeitlimit Min., Pausiert, Nach, Dateien, Was, Wie testen).

- MoveEye (Einstellungen › System › Entwickler-Kopie) schaut höchstens alle 15 Min. nach, zeigt neue Aufträge und schickt
  einen Push. **«Aufträge selbst annehmen» ist ab Werk an** (Besitzer 06.12.2026): jeder neue Auftrag startet ohne Klick,
  solange kein Alarm läuft; Push bei Start (über $10: «startet jetzt») und Ende. Ist der Schalter aus, braucht es «▶ Starten».
- **Gleichzeitig:** Einstellung «Aufträge gleichzeitig» 1–4 (Standard 2). Jeder Auftrag arbeitet in einem eigenen Arbeitsordner
  (`git worktree` neben der Entwickler-Kopie: `…/Claude/auftraege-arbeit/<name>/`, Zweig `auftrag-<name>-<Zeit>` ab origin/main);
  die Entwickler-Kopie selbst bleibt für den Besitzer frei. Danach wird nur dieser Ordner weggeräumt, der Zweig bleibt.
- **Schutz an:** höchstens **ein** Auftrag, gedrosselt (nice 19, ionice -c3, ein Kern; Push «▶ läuft gedrosselt»). Laufen beim
  Einschalten mehrere, läuft der älteste gedrosselt weiter, die anderen werden angehalten und laufen nach dem Ausschalten weiter.
  **Bei Alarm** werden alle angehalten und danach fortgesetzt – Erkennung und Alarm haben immer Vorrang.
- **Ketten:** die Zeile `- **Nach:** <ordner>[, <ordner>]` lässt den Auftrag erst starten, wenn alle genannten Aufträge als
  Einsendung mit «Ergebnis: fertig» vorliegen; sonst steht er als «⏸ wartet auf <ordner>» in der Liste (kein Fehler).
  Im Auftrag selbst holt `python3 werkzeuge/einsendung_holen.py <ordner>` das Ergebnis des Vorgängers in den Arbeitsordner
  (Exit 1, wenn es fehlt oder nicht fertig ist – dann nicht weiterarbeiten, nur berichten).
- **Pausiert:** die Zeile `- **Pausiert:** ja (Grund)` in `auftrag.md` hält den Auftrag an: er erscheint als «⏸ pausiert»
  und startet nur mit «▶ Starten». Ändert man die Zeile auf GitHub (z. B. «nein»), gilt das beim nächsten Nachschauen.
- Fehlt API-Guthaben (Anthropic «credit balance too low»): Zustand «wartet auf Guthaben» (kein Fehler, nicht von selbst
  wiederholt) + Push; nach dem Aufladen «↻ Nochmal starten».
- Budget: Feld «Budget USD» (Standard 5, höchstens 30); das Monatsbudget der Cloud-Kosten gilt zusätzlich, für alle laufenden
  Aufträge zusammen (vor jedem weiteren Start geprüft).
- Budget grosszügig wählen (Besitzer 06.12.2026): ein Abbruch am Budget kostet mehr als Reserve – nur verbraucht wird bezahlt.
  Richtwerte: Bericht $6, kleine Korrektur $6, mittlere Funktion mit Tests $10, gross $15 (oder aufteilen).
- Stoppt ein Auftrag trotzdem am Budget: Zustand «wartet auf mehr Budget» (kein Fehler) + Push; «➕ Weiter mit mehr Budget»
  führt ihn mit 1.5-fachem Budget fort (dieselbe Sitzung von Claude Code, wenn möglich, sonst neu auf dem Teilstand).
- **Zeitlimit** (Besitzer 06.12.2026): Feld «Zeitlimit Min.» (Standard 120, 10 bis 240), in der Liste neben dem Budget.
  Angehaltene Zeit (Alarm, Schutz an) zählt nicht. Am Zeitlimit wird nicht abgebrochen: Zustand «⏳ wartet auf mehr Zeit»
  (kein Fehler, Teilstand im Zweig) + Push; «➕ Weiter mit mehr Zeit» führt ihn mit 1.5-fachem Zeitlimit fort (höchstens 240,
  dieselbe Sitzung, wenn möglich, sonst neu auf dem Teilstand).
- Ergebnis: eine Einsendung `einsendung/<Datum>_auftrag-<name>` (Dateien unter `eingang/…`, Bericht in `notiz.md`, auch bei
  Fehler / Abbruch). In derselben Einsendung wandert der Auftrag nach `auftraege/erledigt/<name>/` – nie direkt auf main.
- Der Ordner wird nie gebaut, signiert oder verteilt; `ci_auswahl.py` zählt ihn wie `eingang/` (nur Grundprüfungen).
