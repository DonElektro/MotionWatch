# Übergabe Gehäuse-Chat (30.12.2026, 09:23, Zusammenfassungen: 1)

## Offen
- **v7 Beta-3 ist fertig gebaut**, Nr. gehaeuse-2, -3 und -4. Zweig `gehaeuse-beta3`, Commit 3a513bf4, noch nicht auf den neusten Stand von main gebracht. **Der Besitzer hat die Bilder am 30.12. um 09:22 bestätigt.** Das ist keine Freigabe zum Veröffentlichen.
- **Beim Haupt-Chat vor dem Veröffentlichen:** neue Nummer und Name festlegen (`geh7-beta-3` gibt es seit 16.12.), eintragen in `v7_beta.json` («download.tag»), dann `gehaeuse_v7_beta.py --pin`, dann `--daten` (`quelle/639vg`, braucht eine neue MoveEye-Version). Der Paketbau startet, sobald `erwartet.json` auf main liegt.
- **Beim MoveEye- und Simulator-Chat:** Knöpfe zum Ausblenden (`art`), Farbteile (`teil_von`), Kommentare mit «Beta-2» (VON.md Nr. 5 und 9).
- **Noch nicht freigegeben:** Halter für MOSFET-Module, Sicherung und geplante Teile, Öffnung für die Lade-LED, Kamera in v6 schaut 12° nach oben, weisse Lampe 3,6° von der Haube verdeckt.
- **Privater 3D-Entwurf** (Artefakt des Besitzers): zeigt noch Beta-2 ohne die neuen Komponenten. Nachführen nur, wenn er es will.

## Ungeprüft
Druck, Slicer, Bandzug (40 N kurz, 15 N dauernd geschätzt), Masse von Kamera, Soundkarte, Steckern und X1206, Werkstatt im Simulator und auf der Webseite, GitHub-Prüfung, Texte fr / it / rm. Haken in PETG gerechnet Faktor 2,21 kurz und 1,02 dauernd, nicht in ASA drucken. Untere USB-Buchsen des Pi: nur 11,7 mm, Winkelstecker nötig.

## Laufendes
Nichts. Keine Helfer, keine Prüfungen.

## Lehren
- Verschobene Teile gegen das Modell mit allen Komponenten rechnen (`dateien/b3_check.py`), nicht nur gegen das Gehäuse.
- `--paket` rechnet die ganze Prüfung mit, 20 bis 35 Min. Dafür einen Helfer wach halten.
- Die Haubenwand ist an den Wangen dünner als der Wert im Code (dort radial gemessen).
- Kommt eine alte Taste nach einem geänderten Plan: nicht danach bauen, den neuen Plan zeigen.
- Eigene Regelfehler: nach der Zusammenfassung geantwortet, bevor die Regeln gelesen waren; zweimal die Schlussbox weggelassen; eine Uhrzeit nicht nachgesehen; Stand der Zentrale nach FERTIG nicht nachgeprüft.
- Hilfsdateien: `dateien/` (Rangliste, Pläne, Notizen, Bilder- und Festigkeits-Skripte).
