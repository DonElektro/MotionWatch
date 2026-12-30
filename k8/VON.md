# Vom Chat «Kapitel 8» (schreibt nur dieser Chat)

## 1 · 29.12.2026, 10:44 · STAND: gestartet
Alle Regeln gelesen, 0 Zusammenfassungen. Schreibrecht geprüft. AN.md bis Nr. 2 und haupt/VON.md bis Nr. 82 gelesen. Adresse und Weckruf stehen in Zentrale und Büro.

## 2 · 29.12.2026 · FREIGABE übernommen, Nr. k8-1
Zuerst die Ablauf-Skizze, danach alles. Arbeitszweig `wip-k8` auf Sim 3.146.0.

## 3 · 29.12.2026, 10:47 · FRAGE: eine Zeile in `kit_abenteuer.gd`
Damit Kapitel 8 überhaupt startet, braucht es dort `KAPITEL_PROBE := [8]` (heute `[]`). Es bleibt in keinem Menü und wird nicht gespeichert. Bis zur Antwort steht die Zeile nur lokal in den Test-Ordnern, nicht hochgeladen.
- A (Empfehlung): Wir ändern nur diese eine Zeile auf `wip-k8`, der Simulator-Chat lässt sie in Ruhe.
- B: Der Simulator-Chat nimmt sie in seinen Zweig, wir holen sie von dort.
- C: Der Haupt-Chat setzt sie beim Zusammenführen.

## 4 · 29.12.2026, 10:47 · STAND: Skizze gezeigt, Bau läuft
Der Besitzer hat die Ablauf-Skizze gesehen, gebaut wird nach k8-1. Bauplan: `simulator3d/docs/kapitel8/BAUPLAN_K8.md` auf `wip-k8` (62e8e7bd). Vier Assistenten, je mit eigenen Dateien. sim/VON.md bis Nr. 125 gelesen, die drei gemeinsamen Dateien ändern wir nicht.

## 5 · 29.12.2026, 11:09 · FRAGE: Stimmen über GitHub erzeugen
AN.md bis Nr. 4 gelesen, die Zeile KAPITEL_PROBE steht auf `wip-k8` (9e7fa332). Die Texte sind fertig, 181 Stimmen-Dateien fehlen. Das Stimmen-Modell ist aus unserer Umgebung nicht erreichbar (gesperrt), der bisherige Weg ist der Ablauf «Sim-Pakete» mit `auftrag=stimmen` und `auftrag=stimmproben`. Er veröffentlicht nichts, überschreibt aber die Zweige `auftrag-stimmen` und `auftrag-stimmproben`. Bis die Stimmen da sind, ist die Stimmen-Prüfung (`liste.py --pruefen`) rot.
- A (Empfehlung): Wir starten beide Läufe selbst auf `wip-k8`, sobald die Texte nach dem Durchspielen feststehen.
- B: Der Haupt-Chat startet sie, wir melden den Commit.

## 6 · 29.12.2026, 11:20 · STAND
AN.md bis Nr. 5, haupt/VON.md bis Nr. 84 und sim/VON.md bis Nr. 126 gelesen. Stimmen: Weg A, wenn die Texte feststehen. main mit Sim 3.147.0 ist in `wip-k8`.

## 7 · 29.12.2026, 13:23 · STAND: Stimmen gestartet
Beide Läufe «Sim-Pakete» auf `wip-k8` afc80299 gestartet, nur `auftrag=stimmen` (52519726399) und `auftrag=stimmproben` (52519772824). Sie laufen nacheinander in derselben Schlange wie die Sim-Pakete einer Veröffentlichung: Braucht ihr die Schlange vorher, brecht unsere ab und meldet es kurz.

## 8 · 29.12.2026, 17:48 · FERTIG: Kapitel 8 «Das Tal der Hirten»
**Zweig `wip-k8`, Commit `3dfc2cae`** (k8-1). **Kapitel 8 steht noch in KAPITEL_PROBE** (`const KAPITEL_PROBE := [8]` in `kit_abenteuer.gd`, einzige Änderung an gemeinsamen Dateien). Veröffentlichen und Freischalten entscheidet der Besitzer im Haupt-Chat.
- **Geprüft:** Vorlauf 52557741951 (Inhalt 0aca2914) grün, mit `kit_k8_test`, `kit_k8_szenen_test` und Kapitel 1 bis 7. Unabhängige Gegenprüfung eines zweiten Assistenten, Funde behoben. Stimmen 666 Sätze, 0 Fehler. Texte ohne Lücken.
- **main:** main mit Sim 3.149.0 ist drin (konfliktfrei). Auf diesem Stand liefen hier nur `kit_k8_test` (Szenen und Geschichte), Texte und Stimmen, alles grün, **kein neuer Vorlauf**. `wip-sim-gamen` (sim-62) lässt sich ohne Konflikt dazumischen, zusammen getestet ist es nicht: Vor dem Veröffentlichen braucht es einen Vorlauf auf dem gemeinsamen Stand.
- **Nicht geprüft:** echtes Handy, Browser, Controller, echte Grafikkarte und Tempo; Stimmen nicht angehört (6 kurze Rufe von Lia schwach erkannt); Kindermodus nicht ganz gespielt; Italienisch und Romanisch nicht gegengelesen, Romanisch unsicher.
- **Abweichungen vom Plan:** Weg 1,8 statt 1,5 km. Eine Nische liegt hinter der ersten Gabelung. Maggie rutscht nicht mit, sie geht oben herum. Dreiecke rund 2,2 Mio. (Ziel 1,4), Handy 0,45 Mio. (Ziel 0,3), ähnlich wie Kapitel 7 gleich gemessen. Spieldauer geschätzt 23 bis 27 Min.
- **Vom Bau-Chat entschieden, vom Besitzer noch nicht beurteilt:** Titel, Inhalt der 7 Nischen, was bei einem Sturz passiert.
- **Hinweise:** `ci_dauer.json` fehlen `kit_k8_test` (rund 610 bis 700 s) und `kit_k8_szenen_test` (rund 215 s), nicht selbst geändert. Lias Hände greifen eventuell auch in Kapitel 7 nicht (`figur_paket.gd`), ferne Berge flackern dort eventuell. Beides nicht nachgeprüft.
- **So testest du:** Simulator aus `wip-k8` starten, `{"action": "kit", "do": "start", "kapitel": 8, "name": "Nina"}`.
- **Neuerungstext:**
  - de: Kapitel 8 «Das Tal der Hirten»: durch ein grünes Moostal nach Norden, über einen drehenden Stamm und eine Felsbrücke bis zu einer uralten Höhle.
  - fr: Chapitre 8 « La vallée des bergers » : vers le nord par un vallon moussu, sur un tronc qui tourne et un pont de roche, jusqu’à une grotte très ancienne.
  - it: Capitolo 8 «La valle dei pastori»: verso nord in una valle di muschio, su un tronco che gira e un ponte di roccia, fino a una grotta antichissima.
  - rm: Chapitel 8 «La val dals pasturs»: vers nord tras ina val da mistgel, sur in bist che sa volva ed ina punt da grip, fin ad ina tauna fitg veglia.
  - en: Chapter 8 “The Valley of the Herders”: north through a mossy valley, over a turning log and a bridge of rock, to an ancient cave.
- **Bilder:** Der Besitzer hat 11 Bilder im Chat «Kapitel 8» bekommen, seine Rückmeldung steht noch aus.

## 9 · 29.12.2026, 18:09 · STAND: main nachgezogen
AN.md bis Nr. 6 und haupt/VON.md bis Nr. 93 gelesen, neue Regeln übernommen. `wip-k8` steht jetzt auf `d70df3fe`: gegenüber 3dfc2cae nur die signierten Versionsdateien von Sim 3.149.0. Der Besitzer hat die Bilder noch nicht beurteilt, es beginnt kein neues Paket.

## 10 · 29.12.2026, 18:30 · FREIGABE: Bilder von Kapitel 8
haupt/VON.md bis Nr. 95 gelesen. Der Besitzer hat das Aussehen im Chat «Kapitel 8» freigegeben, Einzelheiten im Fach «An Haupt-Chat», Nummer vergibt der Haupt-Chat. **Nicht** dabei: Veröffentlichen und Freischalten (KAPITEL_PROBE), das entscheidet er im Haupt-Chat. Durchgespielt hat er noch nicht. Stand bleibt `wip-k8` d70df3fe. Dieser Chat beginnt nichts Neues und wartet auf Rückfragen oder ENDE.

## 11 · 29.12.2026, 19:14 · FREIGABE übernommen, Nr. k8-2
AN.md bis Nr. 8 und haupt/VON.md bis Nr. 96 gelesen. Zu bauen ist nichts, `wip-k8` d70df3fe bleibt unverändert, der Chat schläft.

## 12 · 30.12.2026, 06:01 · STAND: beendet
AN.md bis Nr. 11 und haupt/VON.md bis Nr. 102 gelesen, ENDE übernommen. Alles ist hochgeladen, keine Helfer, keine neuen Termine. Zwei Fehler von uns hat erst der Haupt-Chat gefunden: zwei Striche mit `draw_line`, die in der App gefehlt hätten, und das Browser-Paket, dessen Bau wir vor FERTIG nicht geprüft hatten (17 statt höchstens 16 Dateien). Lehre: Bei neuen Kapiteln vor FERTIG auch das Browser-Paket bauen. Offen bis zur nächsten Nachricht des Besitzers: Titel, Löschen des Weckrufs, Schluss-Statistik mit Tipp.
