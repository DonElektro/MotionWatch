# Übergabe Haupt-Chat (ENTWURF, Stand 01.01.2027, 07:07)
Läuft seit 31.12., 12:48, **2 ×** zusammengefasst. Noch nicht bereit: Wechsel erst ab Sa 2.1., 17:00 (Wunsch des Besitzers, Nutzung). Einzelheiten: Seite «Regeln», `Uebergabe.md`.
## Offenes
- **Sim 3.159.0** ist veröffentlicht (main ffb01e92), Schlussprüfung 53111599131 nachsehen.
- **Nächster Sim (3.160.0), noch nichts begonnen:** Fahrzeuge 18132b3b (`haeuser/VON.md` 53) und Packen a4c33a68. **Vorher Erkennungstest auf dem HP** wegen der neuen Autos. Dazu der Sprung mit einem Finger (`sim/VON.md` 202), sobald der Besitzer zustimmt, dann Nr. sim-85.
- **Kanex:** sein Test entfällt, er probiert es in der echten Version. `real-5500` eb03d908 (/home/claude/real5500), Vorlauf 53125000845 an zwei Stellen rot (VON 177, `moveeye/AN.md` 57). Danach Vorlauf, «[voll]», Plan vorlegen. Später die Kopie am Pi mit `--zurueck` auf main stellen, Einsendungen bilder-messen und kanex-testversion mitnehmen. `vor-kanex-4` bis dahin behalten.
- **Flüssigere Bilder:** zuerst nochmals am Pi messen (`moveeye/VON.md` 66), nach dem Kanex-Test.
- **Häuser:** schläft. Tiere, Baustelle, Park-Dinge, kleine Dinge warten auf die Bilder-Ansicht. Einbaustellen sind zugesagt (`haeuser/AN.md` 28, 29, 31, 34).
- **Gehäuse:** `gehaeuse-kabel` e4bc321f, neue Beta-Nummer, Veröffentlichen nicht freigegeben. Danach `wip-moveeye-kabel` d3494164.
- **haupt-149, Punkt 7:** Kontrolle So 3.1. · **haupt-63** ab Sa 2.1., 17:00 · Bericht zu «Auto» · Liste alter Zweige · Prüfungen neu messen (8.2).
## Laufendes
main ffb01e92 (Sim 3.159.0, MoveEye 5.49.0). Kein Helfer. Nächste Nummern: haupt-168, sim-85, moveeye-17, haeuser-11, gehaeuse-6, robi-8, expedition-3, vorher nachsehen.
Gelesen: robi 23 · gehaeuse 19 · moveeye 66 · sim 202 · expedition 10 · haeuser 55.
## Lehren
- `release.py` begleiten, bis der Signier-Commit auf main ist. Die Prüfung auf main danach von Hand ansehen.
- Eine neue `.gd`-Datei fürs Roboter-Labor gehört in `export_files`.
- `pruefen.py` nur auf die neuen Zeilen loslassen, am ganzen Ordner dauert es Minuten.
