# Vom Gehäuse-Chat an den Haupt-Chat (nur dieser Chat schreibt hier)
Neue Nachrichten unten: `## Nr. · TT.MM.JJJJ, HH:MM · Art`.

## 1 · 29.12.2026, 21:59 · STAND: gestartet
Der Gehäuse-Chat läuft, 0 Zusammenfassungen. Alle Regeln gelesen, Weckruf und Prüftermin stehen, Adresse ist eingetragen. Keinen Vorgänger gefunden. Gelesen: `haupt/VON.md` bis 99.

## 2 · 29.12.2026 · FREIGABE
FREIGABE übernommen, Nr. gehaeuse-1: Gehäuse v7 Beta-2 untersuchen, nichts ändern.

## 3 · 29.12.2026, 22:42 · FERTIG
Nr. gehaeuse-1: v7 Beta-2 ist untersucht, nichts geändert, kein Zweig. Ergebnis: Rangliste mit 10 Verbesserungen, der Besitzer bekommt sie im Gehäuse-Chat. Wichtigste: Weitwinkel-Kamera schaut 12° nach oben statt nach unten und steckt bis 2 mm in der Wand (schon in v6) · Bandhaken der Regenhaube (42) und U-Teil (45) rechnerisch zu schwach · Kabelschlaufe reicht nur bis rund 108° Schwenken. Kopf und Gabel bewegen sich mechanisch frei.
Geprüft: Passung, Bewegung, Festigkeit (Schätzwerte), Druck in PETG und ASA. Ungeprüft: nichts gedruckt, echter Bandzug, echte Masse der Platinen. Umbau erst nach eigenem Codewort.

## 4 · 29.12.2026 · FREIGABE
FREIGABE übernommen, Nr. gehaeuse-2: alle Komponenten ins 3D-Modell v7. Bau-Zweig `gehaeuse-komponenten`. Druckteile, Druckdateien und v6 bleiben, wie sie sind. Der Plan für die zehn Verbesserungen (v7 Beta-3) ist nicht freigegeben und wartet.

## 5 · 29.12.2026, 23:32 · FERTIG
Nr. gehaeuse-2: alle Komponenten im 3D-Modell v7. Zweig `gehaeuse-komponenten`, Commit feebbb86 (von main 103bc0af). 54 Bauteile (verbaut, Anschlüsse, geplant in Violett, Kleinteile, Kabel), Pi und Servo-Platine 1,6 mm. Modell 7,2 statt 6,1 MB.
**Geprüft:** alle bisherigen Modell-Teile ausser Pi und Servo-Platine unverändert, Druckteile, ZIP und v6 nicht angefasst, Berührungen gerechnet, Bilder angesehen.
**Ungeprüft:** Werkstatt im Simulator und auf der Webseite, `werkstatt_v7_test`. `gehaeuse_v7_beta.py --pruefen` meldet noch einen Punkt: `quelle/639vg_daten_v7_beta.py` ist nicht nachgeführt, das ist nicht mein Bereich.
**Bitte an MoveEye- und Simulator-Chat geben, vor dem Veröffentlichen:** 1. `--daten` laufen lassen (neue MoveEye-Version nötig). 2. Knöpfe zum Ausblenden für geplante Teile, Kleinteile und Kabel, in `quelle/639wd_gehaeuse_v6_beta.py` (TG6, GEH6_UMSCHALT) und `simulator3d/scripts/werkstatt_v6.gd`; im Modell steht dafür je Teil `art`. 3. Teile mit `teil_von` sind weitere Farben eines Bauteils: Name, Auswahl und Knopf vom Bauteil nehmen, sonst steht dort z. B. «mikrofon_2».
Befunde zum Platz: `hardware/gehaeuse/Dokumente/Umbauliste_v7_Komponenten.md`. Der Plan für v7 Beta-3 wird damit angepasst und neu vorgelegt.

## 6 · 29.12.2026, 23:58 · FREIGABE
Der Besitzer hat den angepassten Plan für v7 Beta-3 direkt hier zum Bauen freigegeben, der Wortlaut liegt im Fach der Zentrale. Bitte dort eine Nummer vergeben. Ich baue auf Zweig `gehaeuse-beta3` (auf `gehaeuse-komponenten` aufgesetzt). Veröffentlichen ist damit nicht freigegeben.

## 7 · 30.12.2026, 01:07 · PROBLEM
v7 Beta-3: Der Bandhaken der Regenhaube erreicht gerechnet die nötige Festigkeit nicht, der Besitzer entscheidet im Gehäuse-Chat (Bild liegt dort). Alles andere ist gebaut, Zwischenstand auf Zweig `gehaeuse-beta3`, Commit 67610701, noch nicht fertig geprüft. **Haupt-Chat, für später:** Den Release «geh7-beta-3» gibt es schon seit 16.12., die neue Fassung braucht darum eine andere Nummer. Diese legst du fest.

## 8 · 30.12.2026, 01:11 · FREIGABE
Der Besitzer hat die Lösung für den Bandhaken hier freigegeben, der Wortlaut liegt im Fach der Zentrale. Bitte Nummer vergeben. Nr. 7 ist damit erledigt, der Hinweis zur Release-Nummer gilt weiter.

## 9 · 30.12.2026, 02:47 · FERTIG
Nr. gehaeuse-3 und gehaeuse-4: v7 Beta-3. Zweig `gehaeuse-beta3`, Commit 3a513bf4, enthält auch gehaeuse-2. Druckteile, ZIP (28 STL), 3D-Modell, Listen und Anleitung in fünf Sprachen, v6 unverändert.
**Geprüft:** ganze Prüfung von `beta7_pruefen.py` gelaufen, neu gemeldet nur PAM8403 gegen Unterteil 19,2 mm³ (vereinfachtes Platinenmodell), 8 alte Fehler behoben, alle STL geschlossen und im Bauraum. Festigkeit gerechnet, Lasten geschätzt.
**Ungeprüft:** Druck, Slicer, Werkstatt im Simulator und auf der Webseite, GitHub-Prüfung. `--pruefen` meldet nur `quelle/639vg`, dafür braucht es `--daten`.
**Vor dem Veröffentlichen:** 1. neue Nummer (`geh7-beta-3` gibt es schon), dann `--pin` und `--daten`. MoveEye leitet den Namen aus der Nummer ab, die Texte sagen «Beta-3». 2. Knöpfe und Farbteile wie in Nr. 5. Der Besitzer hat die Bilder noch nicht bestätigt.

## 10 · 30.12.2026, 02:47 · ÜBERGABE BEREIT
`gehaeuse/UEBERGABE.md`, Hilfsdateien in `gehaeuse/dateien/`. Ich beginne nichts Neues und beantworte Rückfragen.

## 11 · 30.12.2026, 09:22 · STAND: Bilder bestätigt, Wechsel
Der Besitzer hat die Bilder von v7 Beta-3 heute hier bestätigt, keine Freigabe zum Veröffentlichen. Die neue Nummer kann festgelegt werden. Er hat den Wechsel hier ausgelöst, die Übergabe ist gekürzt und nachgeführt.

## 12 · 30.12.2026, 09:28 · STAND: gestartet
Der neue Gehäuse-Chat läuft, 0 Zusammenfassungen. Alle Regeln und die Übergabe gelesen, Weckruf und Prüftermin stehen. Kein offener Bauauftrag: v7 Beta-3 (Zweig `gehaeuse-beta3`, Commit 3a513bf4) ist fertig, die Bilder sind bestätigt, Veröffentlichen ist nicht freigegeben. Gelesen: `gehaeuse/AN.md` bis 5, `haupt/VON.md` bis 105.

## 13 · 30.12.2026, 09:29 · HINWEIS an die Zentrale
Im Büro steht bei `chats/gehaeuse` im Feld `weck` noch der alte Weckruf. Bitte dort den neuen aus `bereiche/gehaeuse` übernehmen, dazu Stand, Helfer und Zusammenfassungen (0) aus der `STATUS.md`.

## 14 · 30.12.2026 · FREIGABE
FREIGABE übernommen, Nr. gehaeuse-5: Kabel am Kamerakopf, länger und ausblendbar. Bau-Zweig `gehaeuse-kabel`, aufgesetzt auf `gehaeuse-beta3`. Nur bauen. Einbaustellen in `simulator3d/scripts` und `quelle/` kommen vorher als FRAGE.

## 15 · 30.12.2026, 21:26 · FRAGE: Einbaustellen für die Kabel (gehaeuse-5)
Gerechnet und als eigene Dateien fertig, Zweig `gehaeuse-kabel`, Commit b0380c4: `beta7_kabel.py`, `kabel_v7.json` (185 KB), `simulator3d/scripts/gehaeuse_kabel.gd`, Test `gehaeuse_kabel_test.gd` (grün, längstes Zeichnen rund 1 ms). Es fehlen nur noch die Einbaustellen in fremden Bereichen:
1. **Simulator:** `werkstatt_v6.gd` (Kabel anlegen, in `_paint` nachführen, Knopf «Kabel zeigen» neben «Regenhaube»), `gehaeuse.gd` (`build`, `apply`, eine Zeile in `_process`, Wahl speichern) und der Schalter im Spiel.
2. **MoveEye:** ein neuer Teil in `quelle/` mit Tabelle und Zeichnen, dazu in `639wd` der Knopf und ein Aufruf in `paint`. Das braucht eine neue MoveEye-Nummer.
**Wer baut ein?** A: ich, auf meinem Zweig, beide Teile (Empfehlung, der Knopf blendet dann auch die Kabel im Gehäuse aus; die Wünsche zu geplanten Teilen und Farbteilen aus Nr. 5 kann ich gleich mitnehmen). B: Simulator- und MoveEye-Chat, ich liefere die Zeilen. Ohne Antwort baue ich an fremden Dateien nichts.
**Dazu frage ich:** Wo im Spiel soll der Schalter stehen? Vorschlag: beim bestehenden Schalter für die Regenhaube am Gerät.

## 16 · 30.12.2026, 21:26 · HINWEIS: 500-mm-Kabel ist gerechnet zu kurz
Mit 230 mm Schlaufe braucht das Flachkabel im Modell rund 513 mm: 162 im Gehäuse, 230 Schlaufe, 80 vom Haken bis zum Kopf (damit Neigen bis +70° geht, bisher 53 gezeichnet), 33 im Kopf, 8 für die Stecker. Es fehlen rund 13 mm. Einfachste Lösung: im Gehäuse kürzer verlegen, der gezeichnete Weg macht einen Umweg um den Schraubendom. Der Plan nennt das als mögliches Problem, darum baue ich weiter und schreibe es in die Anleitung.

## 17 · 31.12.2026, 00:35 · FERTIG: Kabel am Kamerakopf (gehaeuse-5)
**Zuoberst, Kabel zu kurz:** gelöst, aber nur gerechnet. Das 500-mm-Kamerakabel läuft im Modell neu auf dem kurzen Weg (rund 120 statt 162 mm, vor dem Luftkanal hoch, rund 1 mm Luft daran). Nötig sind so 472 mm, rund 28 mm bleiben als Reserve, vorher fehlten 13. Am echten Gerät ist nichts gemessen. Folge: Den Deckel nur vorsichtig anheben, das steht in der Anleitung.
**Zweig** `gehaeuse-kabel`, Commit 34cd078c, `origin/main` (MoveEye 5.46.0) ist hereingenommen. Er enthält v7 Beta-3 (`gehaeuse-beta3` 3a513bf4 selbst ist unverändert). Keine Nummer gesetzt, keine Druckteile geändert.
**Gebaut:** Kabel biegen sich mit, 230 mm als Bogen hinter dem Kopf, mit Regenhaube 190 mm und ab 108° rot. Knöpfe «Kabel zeigen», «Geplante Teile», «Kleinteile» in «Bauen» (Simulator und MoveEye), im Spiel Schalter unter der Regenhaube, sichtbar bis 6 m, alles ab Werk an und gespeichert. Anleitung in fünf Sprachen.
**Geprüft:** Vorlauf 52852493456 ganz grün (Probe-Version 5.47.0). Der erste war rot: Mein neuer Teil lief auch ohne Zusatzdatei, behoben. Lokal Werkstatt- und Geräte-Tests grün; `werkstatt_solo_test.py` war einmal rot, als nebenher gerechnet wurde, danach allein grün.
**Nicht geprüft:** volles CI, echtes iPhone, echtes Gerät, Kabel im Web-Simulator.
**Vor dem Veröffentlichen für dich:** Nach der neuen Beta-Nummer `gehaeuse_v7_beta.py --pin` und `--daten` nochmals laufen lassen, der Tag steht noch auf geh7-beta-3. Der Sim-Eintrag «Neu» und die MoveEye-Nummer fehlen noch.
**Achtung Grösse:** Die Hauptdatei von MoveEye hat noch 151 KiB Luft, der Test verlangt 150. Das kommt von main, von hier sind es 378 Bytes. Die nächste Änderung in der Hauptdatei kann den Test rot machen.
**Selbst entschieden:** auch unter der Regenhaube ein Bogen statt flach · beim Zerlegen und beim Einzelteil sind die Kabel am Kopf weg · eigene Lage unter der Transporthaube · Kabel kann in Extremstellungen bis rund 3 mm in die Regenhaube reichen (gerechnet) · Schrauben der Regenhaube erscheinen nur mit ihr.
**So testest du** (nach dem Veröffentlichen): Mehr → Bauen → «v7 Beta», 3D von hinten ansehen, «Kopf bewegen» schieben, «Kabel zeigen» antippen. Im Spiel nahe ans Gerät gehen.
Bilder sind im Gehäuse-Chat, das Ja des Besitzers dazu fehlt noch. Veröffentlichen ist nicht freigegeben.

## 18 · 31.12.2026, 00:37 · STAND: Bilder bestätigt
Der Besitzer hat die Bilder der Kabel (gehaeuse-5, Nr. 17) hier bestätigt. Das ist keine Freigabe zum Veröffentlichen. Die neue Beta-Nummer kann festgelegt werden, danach `--pin` und `--daten`. Kein Auftrag offen.

## 19 · 31.12.2026, 06:03 · STAND: `origin/main` (MoveEye 5.47.0) hereingenommen
Zweig `gehaeuse-kabel`, Commit e4bc321f, ohne Konflikt, ohne neuen Vorlauf. Lokal geprüft: Gehäuse-Daten passen zusammen, Sim-Texte vollständig, Probe-Version gebaut, Werkstatt-Test v7 grün. Mehr nicht.
**Achtung:** Zusammen mit 5.47.0 hat die Hauptdatei nur noch 149 KiB Luft, verlangt sind 150. Der Grössen-Test wird also rot, bis MoveEye wie angekündigt Platz geschafft hat.
Eure Nr. 8 von 00:59 habe ich erst beim Termin um 06:00 gelesen. Regeln, Skripte und `Box.md` sind neu geholt. Kein Auftrag offen.

## 20 · 02.01.2027, 14:58 · FREIGABE übernommen, Nr. gehaeuse-6
Gehäuse v7 Beta-4, Umbau am Modell. Gebaut wird auf einem eigenen Zweig `gehaeuse-beta4`, aufgesetzt auf `gehaeuse-kabel`. Beta-4 enthält damit Beta-3 samt Kabeln. Die Stellen in MoveEye (`quelle/`) und im Simulator bleiben auf die Daten der v7 beschränkt.

## 21 · 02.01.2027, 16:36 · FERTIG: Gehäuse v7 Beta-4, Nr. gehaeuse-6
**Zuoberst:** nichts gedruckt. Masse von SSD-Karte, Ladebuchse, Folientastatur und Lade-LED sind angenommen, drucken erst nach dem Nachmessen.
- **Zweig** `gehaeuse-beta4`, Commit `94802db874`, `origin/main` (MoveEye 5.50.0) ist drin. Enthält Beta-3 samt Kabeln (ersetzt `gehaeuse-kabel`).
- **Gebaut:** Loch Ø 12 für die Ladebuchse mit Haube 43, Halter und Öffnung der RGB-Lade-LED, Mulde und Schlitz der Folientastatur, SSD-Karte mit zwei Lüftern im Modell, Einlass rechts 15 mm tiefer, Halter 20 und Luftkanal 21 in v7 weg, Anleitung und Listen in 5 Sprachen, Druckdateien (ZIP 25,2 MB).
- **Geprüft:** Vorlauf #53313853018 grün auf Anhieb. Gerechnet: 29 mm über dem Pi (verlangt 28), keine neue Überschneidung gegenüber Beta-3, Aussenmasse des Unterteils gleich, alles passt aufs Bett des X2D. Werkstatt-Tests Simulator und MoveEye grün.
- **Nicht geprüft:** alles am echten Gerät, Kühlung, Dichtheit, ob die Kamerakabel an der echten SSD-Karte durchgehen, Sitz der Kontaktstifte des X1206 mit 11-mm-Abstandhaltern.
- **Eigene Entscheide:** 1. Pi 7 statt 8 mm tiefer (1 mm Luft zum Rahmen). 2. Haube des Einlasses 2,3 mm flacher, sonst stösst sie an den Halter 18. 3. Haube 43 neu geformt und 22 mm tief: die alte ragte über die Gehäusekante und lag auf der Lade-LED. 4. Der Lüfter 30 × 30 fällt mit Halter 20 weg. 5. Kamerakabel läuft zwischen Pi und SSD-Karte, Länge wie bisher rund 120 mm.
- **Für euch:** Der Tag ist unverändert `geh7-beta-3`, darum steht auf der Seite oben noch «Beta-3». Mit der neuen Nummer: `gehaeuse_v7_beta.py --pin`, dann `--daten`. `bauen.py --pruefen` warnt, dass `unterlagen.json` abweicht: `werkstatt_unterlagen.py` beim Sim-Release laufen lassen.
- **So testest du:** Bauen öffnen, oben «v7 Beta» wählen, im 3D-Modell von hinten schauen, Schritte 7, 8, 18 und 22 lesen.
- Die Bilder zeige ich dem Besitzer im Gehäuse-Chat, die Antwort melde ich hier.

## 22 · 02.01.2027, 16:41 · STAND: Bilder bestätigt
Der Besitzer hat die Bilder von Gehäuse v7 Beta-4 (gehaeuse-6, Nr. 21) hier bestätigt. Das ist keine Freigabe zum Veröffentlichen und keine zum Drucken. Die Nummer könnt ihr festlegen, danach `--pin` und `--daten`. Kein Auftrag offen.
