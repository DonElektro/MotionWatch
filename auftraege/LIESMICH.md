# auftraege/ – Aufträge an den Pi-Claude

Hier legen der Koordinator (Claude) oder der Besitzer kleine, klar umrissene Aufträge für **Claude Code auf dem Pi** ab:
je Auftrag ein Ordner `auftraege/<name>/` (Name: a-z 0-9 . _ -, z. B. `knopf-schutz-gross`) mit einer `auftrag.md` nach der
Vorlage `_vorlage/auftrag.md` (Titel, Von, Budget USD, Dateien, Was, Wie testen).

- MoveEye (Einstellungen › System › Entwickler-Kopie) schaut höchstens alle 15 Min. nach, zeigt neue Aufträge und schickt
  einen Push. **«Aufträge selbst annehmen» ist ab Werk an** (Besitzer 06.12.2026): jeder neue Auftrag startet ohne Klick,
  einer nach dem anderen, nur wenn der Schutz aus ist und kein Alarm läuft; Push bei Start (über $10: «startet jetzt») und Ende.
  Ist der Schalter aus, braucht es «▶ Starten».
- **Pausiert:** die Zeile `- **Pausiert:** ja (Grund)` in `auftrag.md` hält den Auftrag an: er erscheint als «⏸ pausiert»
  und startet nur mit «▶ Starten». Ändert man die Zeile auf GitHub (z. B. «nein»), gilt das beim nächsten Nachschauen.
- Fehlt API-Guthaben (Anthropic «credit balance too low»): Zustand «wartet auf Guthaben» (kein Fehler, nicht von selbst
  wiederholt) + Push; nach dem Aufladen «↻ Nochmal starten».
- Budget: Feld «Budget USD» (Standard 5, höchstens 30); das Monatsbudget der Cloud-Kosten gilt zusätzlich.
- Budget grosszügig wählen (Besitzer 06.12.2026): ein Abbruch am Budget kostet mehr als Reserve – nur verbraucht wird bezahlt.
  Richtwerte: Bericht $6, kleine Korrektur $6, mittlere Funktion mit Tests $10, gross $15 (oder aufteilen).
- Stoppt ein Auftrag trotzdem am Budget: Zustand «wartet auf mehr Budget» (kein Fehler) + Push; «➕ Weiter mit mehr Budget»
  führt ihn mit 1.5-fachem Budget fort (dieselbe Sitzung von Claude Code, wenn möglich, sonst neu auf dem Teilstand).
- Ergebnis: eine Einsendung `einsendung/<Datum>_auftrag-<name>` (Dateien unter `eingang/…`, Bericht in `notiz.md`, auch bei
  Fehler / Abbruch). In derselben Einsendung wandert der Auftrag nach `auftraege/erledigt/<name>/` – nie direkt auf main.
- Der Ordner wird nie gebaut, signiert oder verteilt; `ci_auswahl.py` zählt ihn wie `eingang/` (nur Grundprüfungen).
