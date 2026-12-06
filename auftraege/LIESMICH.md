# auftraege/ – Aufträge an den Pi-Claude

Hier legen der Koordinator (Claude) oder der Besitzer kleine, klar umrissene Aufträge für **Claude Code auf dem Pi** ab:
je Auftrag ein Ordner `auftraege/<name>/` (Name: a-z 0-9 . _ -, z. B. `knopf-schutz-gross`) mit einer `auftrag.md` nach der
Vorlage `_vorlage/auftrag.md` (Titel, Von, Budget USD, Dateien, Was, Wie testen).

- MoveEye (Einstellungen › System › Entwickler-Kopie) schaut höchstens alle 15 Min. nach, zeigt neue Aufträge und schickt
  einen Push. **Gestartet wird nur nach dem Klick des Administrators** («▶ Starten»), gearbeitet nur, wenn der Schutz aus ist
  und kein Alarm läuft.
- Budget: Feld «Budget USD» (Standard 1, höchstens 10); das Monatsbudget der Cloud-Kosten gilt zusätzlich.
- Ergebnis: eine Einsendung `einsendung/<Datum>_auftrag-<name>` (Dateien unter `eingang/…`, Bericht in `notiz.md`, auch bei
  Fehler / Abbruch). In derselben Einsendung wandert der Auftrag nach `auftraege/erledigt/<name>/` – nie direkt auf main.
- Der Ordner wird nie gebaut, signiert oder verteilt; `ci_auswahl.py` zählt ihn wie `eingang/` (nur Grundprüfungen).
