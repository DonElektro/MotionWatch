# Übergabe Haupt-Chat (Stand 02.01.2027, 13:15)
Läuft seit 31.12., 12:48, **2 ×** zusammengefasst. Mehr: Seite «Regeln», `Uebergabe.md`, Ordner `uebergabe_0201/`.
## Offenes
- **Kanex, MoveEye 5.50.0:** `real-5500` eb03d908, Vorlauf 53125000845 zweimal an denselben zwei Stellen rot (VON 177, 178). MoveEye sucht die Ursache (`moveeye/AN.md` 57 bis 59). Nach FERTIG: hereinnehmen, neu bauen, Vorlauf, «[voll]», Plan vorlegen. Kein Test des Besitzers vorher. Danach die Kopie am Pi mit `--zurueck` auf main, Einsendungen bilder-messen und kanex-testversion übernehmen, `vor-kanex-4` bis dahin behalten.
- **Sim 3.160.0, nichts begonnen:** Fahrzeuge 18132b3b, Packen a4c33a68, dazu sim-85 (Sprung, `wip-sim-sprung`, läuft) und haeuser-11 (`wip-haeuser-vier`, läuft). **Vorher Erkennungstest auf dem HP** wegen der neuen Autos.
- **Flüssigere Bilder:** nach Kanex am Pi nochmals messen (`moveeye/VON.md` 66).
- **Gehäuse:** `gehaeuse-kabel` e4bc321f, neue Beta-Nummer, Veröffentlichen nicht freigegeben. Danach `wip-moveeye-kabel` d3494164.
- **Fällig:** haupt-63 · haupt-149, Punkt 7 (So 3.1.) · Bericht zu «Auto» · alte Zweige · Prüfungen messen (8.2).
## Zuerst beheben: drei offene Fehler, vom Besitzer weitergegeben
1. `wechsel_faellig.py` kennt «neuer Haupt-Chat gestartet» nicht, darum galt das alte «BEREIT» weiter. 10 Min.
2. `staende.py`, `wechsel_faellig.py`: «Wartet auf Besitzer: nein» gilt nicht als leer. 5 Min.
3. Der Berater darf nach einem bestätigten Plan den zuständigen Chat oft nicht wecken. Vorschlag: Das Wecken steht schon im Text des Fensters. 10 Min.
## Laufendes
main ffb01e92 (Sim 3.159.0, MoveEye 5.49.0), Prüfung grün. Kein Helfer. Der Langzeittest auf dem HP brach am 2.1., 04:30 ab, Testdienst beendet.
Nächste Nummern: haupt-168, sim-86, moveeye-17, haeuser-12, gehaeuse-6, robi-8, expedition-3.
Gelesen: robi 23 · gehaeuse 19 · moveeye 67 · sim 203 · expedition 10 · haeuser 57.
## Lehren
- `release.py` begleiten, bis der Signier-Commit auf main ist, die Prüfung danach von Hand ansehen.
- `pruefen.py` nur auf die neuen Zeilen loslassen.
