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
