# Übergabe Haupt-Chat (Stand 29.12.2026, 00:47)
Dieser Chat lief seit 28.12., 12:23 und wurde **dreimal** zusammengefasst.
Wortlaut der Entscheide: Zentrale.
Nächste Nummern: haupt-84, sim-60, vor dem Vergeben immer in der Zentrale nachsehen.
Privates und Adressen: Seite «Regeln», `Uebergabe.md`, und Zentrale.
## Veröffentlicht
MoveEye 5.44.0 (28.12., 22:20, Spurlos vom iPad, alles auf main grün) · Sim 3.144.0 (29.12., 00:45, SpaceMouse Paket 1, Signier-Commit `80b9e369`) · Gehäuse 6.3.7 · Radiofenster (28.12., 20:12).
## 1. Läuft gerade
- **Sim 3.144.0 ist auf main.** Die Schlussprüfung auf main läuft noch: Lauf 52411052332, Commit `80b9e369`. Bitte als Erstes nachsehen, ob sie grün ist. Inhalt vorher ganz grün (Lauf 52400220428).
- **Simulator-Chat:** Laut seinem Stand von 00:36 sind SpaceMouse Paket 2 (sim-56 mit sim-57), Jahreszeiten (sim-58) und Szene laden (sim-59) gebaut, die Prüfungen laufen, Fertigzeit 29.12., 01:15 bis 03:15. Noch keine FERTIG-Meldung gelesen. Jedes wird einzeln gemeldet und einzeln veröffentlicht, Paket 2 auf dem neuen main. Danach schlägt er seinen eigenen Wechsel vor (dreimal zusammengefasst).
- **haupt-81 «Sprung mit Text» und haupt-82 «Klopfen führt nach Hause»: freigegeben für den neuen Haupt-Chat**, zusammen bauen, nur die Seite «Regeln», Wortlaut samt Nachtrag in der Zentrale. haupt-82 ändert Punkt 5 von haupt-81. Der Kurzbefehl ist laut Nachtrag vom 29.12. fertig. Grundlage: die Regeln auf der Seite (zuletzt haupt-80), Werkzeuge `teilen.py`, `pruefen_teile.py` und der Klicktest `box_probe.py`.
- Ablauf für eine Sim-Version: FERTIG in `sim/VON.md` lesen, Diff ansehen, Worktree `real-sim-…`, main hereinnehmen, VERSION in `main.gd`, `Lies mich.txt`, `neu_data.gd`, `inhalte/neu_punkte.json`, `UEBERGABE.md` des Simulators, `werkzeuge/sim_striche_test.py` und `landkarte.py`, Commit mit [skip ci], `push_real.sh`, `gh workflow run ci.yml --ref real-sim-…`, bei Grün vorlegen, nach dem getippten Ja des Besitzers `release.sh <Zweig> <Commit> <Protokoll> "<Notiz>"`.
## 2. Fest versprochen, mit Termin
- **29.12., rund 01:40: Bericht zu «Auto»** (haupt-50). Einzelheiten stehen in `Uebergabe.md` und im Arbeitsplan.
- Dazu bekannt, von der Sicherheitsprüfung abgelehnt: Wecken der Zentrale, haupt-59 (zweimal), stündlicher Termin der Zentrale (zweimal), Wecken des Simulators. WebFetch öffnete ein Fenster und hielt den Chat rund 18 Min. an. Hochladen der Seite «Regeln», Daten eintragen und Erinnerung ändern gingen ohne Fenster.
- **29.12.: Wirkung von «Nutzung schonen»** messen (haupt-57). Dafür braucht es die Zahl aus dem Nutzungs-Ring des Besitzers, nicht schätzen. **Danach haupt-63 «Kleinere Modelle»** (Regel 1.11 und `REGELBLATT.md`), danach «Wechsel Zentrale» mit dem dort genannten Modell zur Probe.
## 3. Abgelehnt, nicht nochmals versuchen
- **haupt-59 «Weniger von Hand»** ist aufgehoben, nichts davon einführen. Dafür gilt haupt-61.
- **haupt-73** (eigene Taste für den Wechsel der Zentrale) ist durch haupt-75 ersetzt, nicht bauen.
- **Mitteilungen aufs iPhone kommen möglicherweise nicht an:** Der Berater prüfte es am 29.12. dreimal ohne Erfolg, Ursache unbekannt. Nicht darauf verlassen (haupt-82, Punkt 4).
## 4. Mit dem Besitzer zu besprechen, einzeln
1. GitHub-Einstellung «Require approval for all outside collaborators» nachsehen lassen (Testrechner).
2. Regel 10.17 (Testfenster bis 31.12.) ist mit dem Schalter «Tests erlaubt» überholt, Ändern braucht eine Freigabe.
3. **Seite Zentrale:** Schlafende Chats zeigt sie nach 4 Std. grau als «kein neuer Stand». Vorschlag versprochen, braucht eine Freigabe.
4. **Voralarm-Test wackelt** (`nachtstart_test.py`, Teil C): einmal rot, sonst grün. Vorschlag: auf GitHub je 5 Läufe mit 5.42.0 und 5.42.1.
5. Whitepaper-Ansicht: Im kleinen Fenster von MoveEye fehlt eine Leiste zum Vergrössern und Verkleinern.
6. Fenster am Pi: Autostart auch zu «System» verschieben? (alt)
7. Zwei Warnungen im Selbsttest bei «Bauen» (639ve, Simulator-Modelle). Zuerst nachsehen. (alt)
8. Bricht ein Alarm die Glut-Messung ab, fährt der Kopf nicht selbst zurück. (alt)
9. Pushover hat nur einen Versuch mit Bild. (alt)
10. actionlint-Hinweis in `spacemouse.yml`, eine Zeile.
11. Fragen aus `sim/UEBERGABE.md`, Abschnitt 4, und `DOPPELT.md`: zuerst nachsehen, was noch gilt.
12. **Alte Zweige:** 714 Zweige stecken ganz in main, Liste im Archiv (`uebergabe_2812b/zweige_drin.txt`). Vorher nachprüfen, löschen kann nur der Besitzer.
13. Die Regeln nennen das Büro noch «Dons Büro», es heisst «⭐ BÜRO ⭐».
## 5. Nicht gemacht
- Nutzungs-Anteile je Bereich: Zahl vom Besitzer fehlt. Beim ersten «St» vom 29.12. (00:30) nicht neu gemessen, weil der Wechsel ansteht: Prüfungen und `nutzung/tage` sind vom 28.12., 05:04. Bitte nachholen.
- Merkliste: Einträge bis 26.12. nur teilweise durchgesehen.
## 6. Ungeprüft
- Spurlos mit echtem iPad, echten Handys, Safari und auf dem Pi. Die Sperre am iPad länger stellen.
- SpaceMouse Paket 1 am echten Gerät, Druckstärke und Drehrichtung, Windows, Rumantsch.
- Beamer-Box mit Text zum Mitnehmen: am Bildschirm geprüft (wird nach dem Kopieren türkis), in der App des Besitzers nicht ausdrücklich bestätigt. «Beamen» und «Leeren» hat er bestätigt.
- Ein langer Starttext mit dem Kurzbefehl: Dieser Wechsel ist der erste.
## Lehren
- **WebFetch nie benutzen**, es öffnet ein Fenster und hält den Chat an. Nach einem Neustart sofort nachsehen, ob dem Besitzer noch eine Meldung fehlt.
- **Zeiten, gemessen:** MoveEye-Vorlauf 32 bis 38 Min., volle Prüfung 35 bis 40, Veröffentlichen 4 bis 6. Regeländerung samt Hochladen 2 bis 10 Min. Sim-Prüfung nach Thema rund 50 Min.
- **Ein roter Test, der nur manchmal kommt, war ein echter Fehler** (Spurlos, Schluss-Film). Ursache suchen statt neu starten.
- **Vor jeder Sim-Prüfung zwei Dinge selbst prüfen:** `sim_striche_test.py`, und in `neu_punkte.json` braucht jeder Punkt `name`, `text` und `link` in fünf Sprachen. Beides war heute je einmal rot und kostete zusammen über eine Stunde.
- `pruefen.py` nur auf Neues anwenden, auf dem ganzen Briefkasten dauert es über 3 Min.
- `real-*` hochladen dauert bis 2 Min., im Hintergrund oder mit genug Zeit starten.
- Hintergrund-Befehle sterben nach dem Zug. Beim Veröffentlichen dranbleiben, bis «gepusht» im Protokoll steht.
- Repository immer mit `--filter=blob:none` holen. `gh release` geht nicht, nur `gh api repos/…`.
- Kommt eine Freigabe über den Berater, während hier gearbeitet wird: bei jedem Zug `freigaben` lesen.
## Sofort nach dem «Los»
1. Regel 5.6 abarbeiten: Titel, Weckruf, Prüftermin, eigene Adresse, `einstellung/hauptchat`, `wer/haupt`, `bereiche/haupt`, `chats/haupt` samt `weck` und `angelegt`, alle Links prüfen (`links_pruefen.py`, Kennungen anpassen).
2. Den alten Haupt-Chat genau einmal wecken (abgelehnt: nicht umgehen, Stück D der Box). Danach nachsehen, dass seine Termine weg sind.
3. Fach `anhaupt`: alles gelesen. `freigaben`: alles übernommen bis haupt-80 und sim-59; haupt-81 und haupt-82 sind offen und gehören dir. Briefkasten: `haupt/VON.md` bis Nr. 73, `sim/VON.md` bis Nr. 110.
