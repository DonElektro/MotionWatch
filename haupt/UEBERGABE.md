# Übergabe Haupt-Chat (Stand 29.12.2026, 18:19)
Dieser Chat läuft seit 29.12., 13:47 und wurde **einmal** zusammengefasst.
Wortlaut der Entscheide: Zentrale. Nächste Nummer: haupt-109, vor dem Vergeben immer in der Zentrale nachsehen.
Privates und Adressen: Seite «Regeln», `Uebergabe.md`, und Zentrale.
## Veröffentlicht
MoveEye 5.44.0 (28.12., 22:20) · **Sim 3.149.0** (29.12., 17:52, main 059773bd, ruhiger Start, haupt-107) · Gehäuse 6.3.7. Die Schlussprüfung auf main ist ganz grün (Lauf 52567821097).
## 1. Läuft gerade
- **«Der Pi klopft an»** (haupt-94, haupt-95, Logos aus haupt-105): Zweig `real-pi-klopft-an`, Commit `5982799572e1eb028579a9c1efb1170a3d3f0b29`, enthält main 059773bd, Test lokal grün. **Prüfung: Lauf 52569263420**, seit 17:57, läuft. Dann:
  1. Rote Teile einmal mit `gh run rerun … --failed` wiederholen. Bekannte Wackler: `nachtstart_test`, Spurlos mit 4 Handys, Untermenü «Gesundheit!» in `kern-6`. Wieder rot: untersuchen.
  2. Ganz grün: `release.py --spur keine --zweig real-pi-klopft-an --commit 5982799572e1eb028579a9c1efb1170a3d3f0b29 --probe` (ohne Schlüssel). Ist main vorher weitergegangen: main hereinnehmen, `landkarte.py`, neue Prüfung.
  3. Entscheid in die Zentrale, rote Box, eine 👉-Mitteilung. Auf main erst nach dem getippten Ja des Besitzers.
  4. Einschalten muss der Besitzer selbst auf dem Pi: `python3 <Entwickler-Kopie>/werkzeuge/pi_klopft_an.py --einrichten`, dann `--probe`. Ungeprüft: echter Versand, echter Timer, Antippen am iPhone.
- **Simulator-Chat:** neu seit 18:12, der alte ist beendet (`sim/VON.md` 138 und 139). Im Büro bei `chats/simulator` Weckruf und Zahl der Zusammenfassungen nachgeführt.
- **Weitere Wechsel fällig:** Kapitel 8 (1 Zusammenfassung, sein Auftrag ist aber fertig, eher ENDE nach dem Veröffentlichen) und Berater (1).
- **sim-62 «Gamen»:** FERTIG (`sim/VON.md` 135), `wip-sim-gamen` 543ab952. Wird **Sim 3.150.0**, die Prüfung ist noch nicht begonnen, weil hier kein neues Paket mehr beginnt (haupt-104). Aussehen vom Besitzer bestätigt.
- **sim-63 «Menüs als Seiten»:** im zweiten Vorlauf, Bilder hat der Besitzer noch nicht gesehen. Danach sim-64 bis sim-66 im neuen Simulator-Chat.
- **Kapitel 8:** FERTIG (`k8/VON.md` 8), `wip-k8` d70df3fe (main 059773bd drin). 11 Bilder liegen beim Besitzer. Reihenfolge: sim-62, sim-63, Kapitel 8, jedes einzeln. Vor dem Veröffentlichen ein Vorlauf auf dem gemeinsamen Stand. Freischalten (KAPITEL_PROBE) entscheidet der Besitzer. Danach Ausnahme in Regel 6.1, Fach `k8/` und Starttext entfernen.
## 2. Ablauf einer Sim-Version
FERTIG in `sim/VON.md` lesen, Worktree ab origin/main, Bau-Zweig mergen (Konflikt meist nur `simulator3d/UEBERGABE.md`), `sim_version.py DATEI.json` (Vorlage `v3149.json`), `sim_vor_push.py` im Worktree aufrufen, **`werkzeuge/landkarte.py`**, Commit mit [skip ci], `push_real.sh ZWEIG` (prüft die Landkarte selbst), `gh workflow run ci.yml --ref ZWEIG` (rund 45 bis 60 Min.). Bei Grün vorlegen, nach dem getippten Ja zuerst den Rücksprung stellen (haupt-108), dann `release.sh ZWEIG COMMIT PROTOKOLL "NOTIZ"`. Danach STATUS «Veröffentlicht», `haupt/VON.md`, im Büro `wissen/simulator`, 📦-Mitteilung, `entscheide` leeren.
## 3. Fest versprochen
- **Bericht zu «Auto»** (haupt-50), überfällig: seit 28.12., 12:33. Daten, Regeln und Erinnerungen gingen ohne Fenster. Ein Fenster durch WebFetch, 18 Min. Von der Sicherheitsprüfung abgelehnt: Wecken anderer Chats (dreimal, zuletzt 29.12., 13:53), haupt-59 (zweimal), stündlicher Termin (zweimal). Vorschlag: Auto behalten, WebFetch verboten lassen. Bei der nächsten Gelegenheit einzeln zeigen.
- **haupt-63 «Kleinere Modelle»** erst ab Sa 2.1.2027, 05:00 (haupt-90). Messung zu haupt-57 braucht die Zahl aus dem Nutzungs-Ring des Besitzers.
- Vorschlag offen: Signierschlüssel künftig als ZIP anhängen, weil eine Textdatei beim Anhängen automatisch in den Chat geladen wird.
- Übernahmen prüfen: Zentrale gibt die Erinnerung beim Warten an Toolbox und Spiele weiter (`haupt/VON.md` 93).
## 4. Mit dem Besitzer zu besprechen, einzeln
1. GitHub-Einstellung «Require approval for all outside collaborators» nachsehen lassen (Testrechner).
2. Regel 10.17 (Testfenster bis 31.12.) ist mit dem Schalter «Tests erlaubt» überholt, Ändern braucht eine Freigabe.
3. Seite Zentrale: Schlafende Chats zeigt sie nach 4 Std. grau als «kein neuer Stand». Vorschlag versprochen.
4. Voralarm-Test wackelt (`nachtstart_test.py`, Teil C). Vorschlag: auf GitHub je 5 Läufe mit 5.42.0 und 5.42.1.
5. Whitepaper-Ansicht: Im kleinen Fenster von MoveEye fehlt eine Leiste zum Vergrössern.
6. Fenster am Pi: Autostart auch zu «System» verschieben? (alt)
7. Zwei Warnungen im Selbsttest bei «Bauen». Zuerst nachsehen. (alt)
8. Bricht ein Alarm die Glut-Messung ab, fährt der Kopf nicht selbst zurück. (alt)
9. Pushover hat nur einen Versuch mit Bild. (alt)
10. actionlint-Hinweis in `spacemouse.yml`, eine Zeile.
11. Fragen aus `sim/UEBERGABE.md`, Abschnitt 4, und `DOPPELT.md`: zuerst nachsehen, was noch gilt.
12. Alte Zweige: 714 stecken ganz in main, Liste im Archiv (`uebergabe_2812b/zweige_drin.txt`). Löschen kann nur der Besitzer.
13. Die Regeln nennen das Büro noch «Dons Büro», es heisst «⭐ BÜRO ⭐».
14. Vorschlag des Pi: Thema für `werkzeuge/pi_klopft_an*` in `ci_auswahl.py`, damit kleine Änderungen nicht fast alles prüfen.
15. Kachel «Entdeckungen» bricht im schmalen Bedienfeld im Wort um (steht in `sim/AN.md` Nr. 116).
16. Zwei Fragen aus dem Simulator-Chat, halten nichts auf: Ging das Wischen am Tablet früher im Programm oder im Browser? Dazu die Liste in `sim/UEBERGABE.md`, Abschnitt 4.
17. Der Spurlos-Test wird rot, wenn die erste Partie zufällig vor Runde 3 endet (Fehler im Test, nicht im Spiel). Beheben mit der nächsten MoveEye-Version.

## 5. Nicht gemacht und ungeprüft
- Prüfungen, Nutzung je Bereich und Nutzung der Tage nicht neu gemessen, Stand 28.12., 05:04. Es gab hier kein «St». Bitte beim ersten «St» nachholen.
- Erinnerung beim Warten, Link in der Notiz, «⏰ Wechsel» und Rücksprung sofort (haupt-102, haupt-105, haupt-106, haupt-108) am iPhone noch nie benutzt.
- Sim 3.149.0 auf echten Geräten, SpaceMouse am echten Gerät, Spurlos mit echtem iPad.
- Laptop als Testrechner: ein Test, grün. Mehr ist dort noch nicht gelaufen.
## 6. Eigene Regelfehler (RTFM, 18:08)
Zwei kleine, kein schwerer: Landkarte bei Sim 3.149.0 zurückgesetzt, dadurch eine Prüfung umsonst (jetzt prüft `push_real.sh`) · eine Zeit in der Zentrale zwei Minuten vorausgeschrieben, korrigiert.
## 7. Lehren
- **Veröffentlichen im selben Zug bis «Signier-Commit» begleiten.** Bricht der Upload zu GitHub ab (29.12., HTTP 408): nachsehen, dass kein Release sim-X da ist, dann denselben Befehl nochmals. Ist das Release mit 6 Dateien schon da: `--ohne-sim-pakete --nicht-beobachten`.
- Ändert eine Version den Stil ab Werk, brauchen Tests mit festen Massen ausdrücklich «Klassisch».
- Einzelner Godot-Test lokal: Godot 4.3 holen, Kopie von `simulator3d` importieren, `--headless --path . --script`. Rund 2 Min. statt 45 auf GitHub.
- WebFetch nie benutzen. Die Werkzeuge für die Erinnerungen gibt es nur am Anfang eines Zuges nach einer Nachricht vom iPhone, darum den Rücksprung zuerst stellen.
- Vor dem Hochladen der Regeln die Version der Seite vergleichen. Basis der nächsten Änderung: die neuste Version der Seite.
- Ein Weckruf heisst fast immer: neue Freigabe. Zuerst `freigaben` lesen und vergleichen.
## Sofort nach dem «Los»
1. Regel 5.6 abarbeiten: Titel, Weckruf, Prüftermin, eigene Adresse, `einstellung/hauptchat`, `wer/haupt`, `bereiche/haupt`, `chats/haupt` samt `weck` und `angelegt`, alle Links prüfen.
2. Den alten Haupt-Chat genau einmal wecken (abgelehnt: nicht umgehen, Stück D der Box). Danach nachsehen, dass seine Termine weg sind.
3. Alles übernommen bis haupt-108, sim-66 und k8-1. Gelesen: `haupt/VON.md` bis 94, `sim/VON.md` bis 139, `sim/AN.md` bis 121, `k8/VON.md` bis 9, `k8/AN.md` bis 6.
