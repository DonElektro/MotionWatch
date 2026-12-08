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
  (Exit 1, wenn es fehlt oder nicht fertig ist – dann nicht weiterarbeiten, nur berichten). Ab 07.12.2026 (Übergaben P1):
  «fertig» zählt nur im Kopf der notiz.md, «teilweise» (Kopf oder Ergebnis-Zeile im Bericht) hält an; übernommen wird mit
  3 Wegen über den Commit aus «Grundlage» – bei Konflikt, fehlender Grundlage oder einer im Arbeitsstand gelöschten Datei
  Exit 1 mit Liste, nichts geschrieben.
- **Herkunft (ab MoveEye 4.50.0, Übergaben P4):** ein Auftrag startet nur, wenn der letzte Commit an seiner `auftrag.md` auf main
  von einem erlaubten Absender stammt (Liste nur auf dem Pi: Einstellungen → Entwickler-Kopie → «Erlaubte Absender», ab Werk
  aus den Commits von `auftraege/erledigt/`). Sonst «Herkunft unbekannt – ▶ trotzdem starten» (nur Klick des Administrators) + Push.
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
- **«fertig» nur, wenn es stimmt** (seit 07.12.2026): sagt der Bericht oder die Schlussantwort «nicht fertig» / «aufgehört»,
  oder endet der Lauf ohne geänderte Datei und spricht von Abbruch («Exit 1», «höre auf», «Vorgänger … nicht»), sendet MoveEye
  «**Ergebnis:** nicht fertig: <Grund>» ein. Für reine Berichts-Aufträge zählt die Berichtsdatei (z. B.
  `auftraege/<name>/bericht.md`) als Änderung. Text in «…» oder `…` zählt nicht (Zitate).
- **Einmal ist einmal:** jeder Ordner, den MoveEye einmal gesehen hat, startet nie mehr von selbst (auch nicht, wenn die Liste
  gekürzt wurde oder der Zustand fehlt und es schon eine Einsendung `einsendung/*_auftrag-<name>` bzw. einen Ordner in
  `auftraege/erledigt/` gibt). Nochmal nur mit «↻ Nochmal starten» – oder als neuer Ordner mit neuem Namen.
- **Befehle im Auftrag:** Claude Code läuft headless – jeder Befehl muss einzeln stehen, **kein `cd`, `&&`, `;`, `|`, keine
  Here-Docs**, sonst wird er ohne Freigabe abgelehnt. Im Auftrag Befehle so schreiben: `python3 werkzeuge/<name>.py <argumente>`.
- **Neue Felder erst nach dem Update:** eine ältere MoveEye-Version kennt neue Zeilen (z. B. «Nach:» vor 4.44.0) nicht und startet
  den Auftrag trotzdem. Ketten erst ablegen, wenn der Pi die passende Version hat – sonst `- **Pausiert:** ja` setzen.
- Der Ordner wird nie gebaut, signiert oder verteilt; `ci_auswahl.py` zählt ihn wie `eingang/` (nur Grundprüfungen).
