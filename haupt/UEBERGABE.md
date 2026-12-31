# Übergabe Haupt-Chat (Stand 31.12.2026, 12:43)
Läuft seit 31.12., 01:30, **2 ×** zusammengefasst. Einzelheiten: Seite «Regeln», `Uebergabe.md`; Arbeitsplan und Merkliste im Archiv (`uebergabe_3112b/`).
## Offenes
- **MoveEye 5.49.0** (ersetzt 5.48.0 und 5.48.1): `wip-5490` 99f9190e = Kanex auf der Live-Seite, Kopf kommt immer zurück, Menüs als Seiten, Livebild als Spalte, mit Sim 3.156.0. Selbsttest grün. Vorlauf grün → `real-5490`, leerer Commit «[voll]», `gross_start.py`, Probe, dann dem Besitzer vorlegen. Kommt danach nur ein Sim-Release dazu: Art «kurz», mit `ci_kurz.py` prüfen.
- **Sim 3.157.0:** `wip-sim-31570` 6482ed8c = Robi 78e613d, Besucher/Dreibein/Maschinen 2f3bb467, Himmel b8357a97, main 3.156.0. Texte `v3157.json` («Regeln», `uebergabe_3112b/`), Rumantsch nicht gegengelesen. Vorlauf grün → `real-sim-31570`, `sim_version.py`, `sim_vor_push.py`, Prüfung nach Thema.
- **Danach:** Kanex (moveeye-14, moveeye-15), Schnee (haeuser-7), Bäume (haeuser-8). Bilder-Freigabe Besucher/Dreibein/Maschinen: genauer Wortlaut fehlt (`sim/VON.md` 188), dann sim-82.
- **Gehäuse:** `gehaeuse-kabel` e4bc321f, neue Beta-Nummer, `--pin`, `--daten`; Veröffentlichen nicht freigegeben. Danach `wip-moveeye-kabel` d3494164.
- **haupt-149, Punkt 7:** Kontrolle So 3.1. · **haupt-63** ab Sa 2.1., 17:00 (Nr. haupt-161) · Bericht zu «Auto» · Regel 10.17 nach heute 22:00 löschen · Kapitel 8 aufräumen · Prüfungen neu messen (8.2) · Pi-Messung wartet auf ihn.
## Laufendes
main bc8c114f (Sim 3.156.0), Schlussprüfung 52957456625. Vorläufe: 52958342196 (`vor-5490`), 52958365725 (`vor-sim-31570`), 52934039286 (Himmel, roter Teil wiederholt). Kein Helfer.
Gelesen: robi 23 · gehaeuse 19 · moveeye 55 · sim 189 · expedition 10 · haeuser 26. Nächste Nummern: haupt-160, sim-82, moveeye-16, haeuser-9, gehaeuse-6, robi-8, expedition-3, vorher nachsehen.
## Lehren
- `hospiz_wege_test` wackelt bei Last; «im ersten Anlauf grün» erst sagen, wenn auch Wiederholungen im Lauf geprüft sind.
- Vor jeder Frage an den Besitzer `freigaben` frisch lesen.
- Nichts mit MoveEye-Teilen in ein Sim-Release bündeln, solange eine MoveEye-Version auf «kurz» wartet.
