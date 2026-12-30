# Übergabe Gehäuse-Chat (Stand 30.12.2026, 02:47, Zusammenfassungen: 1)
Zuerst alle Regeln lesen (Kurzregeln, Teil Gehäuse), dann das hier.

## Erledigt
- gehaeuse-1: v7 Beta-2 untersucht, Rangliste (`dateien/RANGLISTE.md`).
- gehaeuse-2: alle Komponenten im 3D-Modell v7, Zweig `gehaeuse-komponenten`, feebbb86.
- gehaeuse-3 (15 Punkte) und gehaeuse-4 (Bandhaken 8 mm bis zum Rahmen): v7 Beta-3, Zweig `gehaeuse-beta3` (enthält gehaeuse-komponenten). Commit: 3a513bf438e096d3813161506f15143b71ba6b1a

## Offen beim Haupt-Chat, MoveEye- und Simulator-Chat (vor dem Veröffentlichen)
1. Nummer: Release `geh7-beta-3` gibt es seit 16.12.2026. Neue Nummer in `v7_beta.json` «download.tag», danach `gehaeuse_v7_beta.py --pin`. MoveEye leitet den angezeigten Namen aus der Nummer ab, die Texte sagen «Beta-3». Name und Nummer legt der Haupt-Chat fest. Der Workflow startet, sobald `erwartet.json` auf main liegt.
2. `--daten` (`quelle/639vg_daten_v7_beta.py`) nach `--pin`, dafür braucht es eine neue MoveEye-Version. Bis dahin meldet `--pruefen` genau diesen einen Punkt.
3. Knöpfe zum Ausblenden (`art`) und Farbteile (`teil_von`) in `quelle/639wd_gehaeuse_v6_beta.py` und `simulator3d/scripts/werkstatt_v6.gd`, siehe VON.md Nr. 5.
4. Kommentare und Testtexte mit «Beta-2» in `gehaeuse.gd`, `werkstatt_v7_test`, `werkstatt_haube_test`, `quelle/639wg`.

## Offen beim Besitzer
- Bilder von Beta-3 ansehen (Aussen und innen, liegen im alten Gehäuse-Chat, neu erzeugen mit `dateien/bilder3.py`).
- Eigene Entscheide, noch nicht freigegeben: Halter für MOSFET-Module, Sicherung und geplante Teile, Öffnung für die Lade-LED, Kamera-Fehler in v6 (schaut dort 12° nach oben), weisse Lampe 3,6° von der Haube angeschnitten (bekannt).

## Ungeprüft
Nichts gedruckt, kein Slicer. Bandzug geschätzt (40 N / 15 N). Haken PETG Faktor 2,21 kurz und 1,02 dauernd, ASA 1,98 / 0,77, darum nur PETG. Masse von Kamera, Soundkarte, Steckern und X1206 angenommen. Werkstatt im Simulator und auf der Webseite, GitHub-Prüfung. Texte fr, it, rm nicht gegengelesen. An den unteren USB-Buchsen des Pi bleiben nur 11,7 mm, dort braucht es Winkelstecker.

## Lehren
- Vor jeder verschobenen Kamera oder Halterung gegen das Modell mit allen Komponenten rechnen (`dateien/b3_check.py`), nicht nur gegen das Gehäuse.
- `--paket` rechnet die ganze Prüfung mit, rund 20 bis 35 Min. Lange Läufe brauchen einen Helfer, der wach bleibt.
- Die Haubenwand ist an den Wangen dünner als der Wert im Code (radial gemessen).
- `git fetch origin main` dauert im flachen Klon mehrere Minuten.
- Eigene Regelfehler: nach der Zusammenfassung zuerst geantwortet und die Regeln erst danach gelesen; zweimal die Schlussbox weggelassen; einmal eine Uhrzeit nicht nachgesehen.
- Ändert der Besitzer nach einem Plan nichts, kann trotzdem eine alte Taste kommen: immer prüfen, welcher Plan gilt.
