# Übergabe Haupt-Chat (Stand 29.12.2026, 20:57)
Dieser Chat läuft seit 29.12., 18:20 und wurde **einmal** zusammengefasst.
Wortlaut der Entscheide: Zentrale. Nächste Nummer: haupt-112, vor dem Vergeben immer in der Zentrale nachsehen.
Privates und Adressen: Seite «Regeln», `Uebergabe.md`, und Zentrale.
## Veröffentlicht
MoveEye 5.44.0 (28.12., 22:20) · **Sim 3.150.0** (29.12., 19:56, main a93ea827, «Gamen», haupt-110) · **«Der Pi klopft an»** (29.12., 19:13, nur Werkzeug, haupt-109) · Gehäuse 6.3.7. Die Schlussprüfung auf main ist ganz grün (Lauf 52590928695).
## 1. Läuft gerade
Hier läuft nichts mehr, keine Prüfung, kein Helfer. **Als Erstes nach dem «Los»: Sim 3.151.0.**
- **sim-63 «Menüs als Seiten»:** FERTIG (`sim/VON.md` 145), Zweig `wip-sim-seiten`, Commit `b209ee4`, main a93ea827 ist drin (nachgeprüft), Vorlauf 52581538629 im 2. Versuch ganz grün. Texte, «So testest du», Entscheide des Bau-Chats und Ungeprüftes stehen in Nr. 145. Aussehen vom Besitzer bestätigt, Veröffentlichen nicht. Wird **Sim 3.151.0**, noch nichts begonnen (Sperre ab 1 Zusammenfassung).
- **sim-64 bis sim-66 «Tablet und SpaceMouse im Spiel»:** Zweig `wip-sim-tablet`, Vorlauf läuft beim Simulator-Chat, erwartet 21:45 bis 23:30. Bilder hat der Besitzer noch nicht gesehen. Wird danach Sim 3.152.0.
- **Kapitel 8:** FERTIG (`k8/VON.md` 8), `wip-k8` d70df3fe, Aussehen freigegeben (k8-2). Kommt nach sim-63 oder sim-66, jedes einzeln. Vorher main hereinnehmen und ein Vorlauf auf dem gemeinsamen Stand. **Beim Vorlegen nennen:** Abweichungen vom Plan, Titel, 7 Nischen, Sturz, nicht durchgespielt. Freischalten (KAPITEL_PROBE) eigens fragen. Danach Ausnahme in Regel 6.1, Fach `k8/` und Starttext entfernen, Chat mit ENDE beenden.
- **«Der Pi klopft an»** ist noch nicht eingeschaltet, das macht der Besitzer am Pi, freiwillig. Befehl: `werkzeuge/pi_klopft_an.py --einrichten`, dann `--probe`. Ungeprüft: Einrichten am Pi, echter Versand, Antippen.
- **Weitere Wechsel:** Kapitel 8 (1 Zusammenfassung, eher ENDE nach dem Veröffentlichen). Vor jedem Vorschlag `wechsel_faellig.py` laufen lassen.
## 2. Ablauf einer Sim-Version
FERTIG in `sim/VON.md` lesen, Worktree ab origin/main, Bau-Zweig mergen (Konflikt meist nur `simulator3d/UEBERGABE.md`), `sim_version.py DATEI.json` (Vorlage `v3150.json`), `sim_vor_push.py` im Worktree aufrufen, dazu `sim_striche_test.py` und `sim_texte.py --pruefen`, **`werkzeuge/landkarte.py`** (der ignorierte Ordner `simulator3d/anhang` darf dabei nicht im Worktree liegen, sonst wird die Landkarte falsch), Commit mit [skip ci], `push_real.sh ZWEIG`, `gh workflow run ci.yml --ref ZWEIG` (rund 45 bis 60 Min.). Bei Grün Probe, vorlegen, nach dem getippten Ja zuerst den Rücksprung stellen, dann `release.sh ZWEIG COMMIT PROTOKOLL "NOTIZ"`. Danach STATUS «Veröffentlicht», `haupt/VON.md`, im Büro `wissen/simulator`, 📦-Mitteilung, `entscheide` leeren.
## 3. Fest versprochen
- **Bericht zu «Auto»** (haupt-50), überfällig seit 28.12.: Daten, Regeln und Erinnerungen gingen ohne Fenster. Ein Fenster durch WebFetch, 18 Min. Von der Sicherheitsprüfung abgelehnt: Wecken anderer Chats (viermal, zuletzt 29.12., 18:30), haupt-59 (zweimal), stündlicher Termin (zweimal). Vorschlag: Auto behalten, WebFetch verboten lassen. Bei der nächsten Gelegenheit einzeln zeigen.
- **haupt-63 «Kleinere Modelle»** erst ab Sa 2.1.2027, 05:00 (haupt-90).
- **Nutzung** (`nutzung/bereiche`, `nutzung/auftraege`, Regel 8.2) neu messen, braucht die Zahl aus dem Ring des Besitzers, einzeln fragen. Die Prüfungen sind am 29.12., 20:22 neu gemessen und eingetragen.
- Übernahmen prüfen: Zentrale gibt die Erinnerung beim Warten an Toolbox und Spiele weiter (`haupt/VON.md` 93), laut Zentrale um 20:05 noch offen.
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
18. **Neu, zuerst fragen:** Der Simulator-Chat schlägt vor, `erkunden_touren_test` in zwei Dateien zu teilen, weil er auf GitHub oft in die Zeitgrenze läuft (`sim/VON.md` 144). Geprüft wird gleich viel, Aufwand rund 20 Min. Ja oder nein? Antwort nach `sim/AN.md`.

## 5. Nicht gemacht und ungeprüft
- Sim 3.150.0 und 3.149.0 auf echten Geräten, SpaceMouse am echten Gerät, Spurlos mit echtem iPad.
- Erinnerung beim Warten (haupt-105): von diesem Chat nie gestellt, «🏭 Haupt-Chat · …» gibt es in der Liste noch nicht.
- Laptop als Testrechner: ein Test, grün. Mehr ist dort noch nicht gelaufen.
## 6. Eigene Regelfehler (RTFM 19:28, 19:57 und 20:57)
Zehn, kein schwerer: Prüfskript für Antworten anfangs nicht benutzt · Fach nicht vor jeder Antwort gelesen · Erinnerung beim Warten nicht gestellt · Messung beim ersten «St» nicht gemacht · «St» nach der Freigabe weggelassen · türkise Box selbst gekürzt · Rücksprung zuerst auf die alte Berater-Adresse, gleich korrigiert · «Wartet auf Besitzer» beim Pi-Skript nicht eingetragen · 6 Min. im Zug gewartet · `git pull --rebase` ohne Ziel holte im Briefkasten-Ordner main, nur lokal, zurückgesetzt, nichts Falsches hochgeladen.
## 7. Lehren
- **Briefkasten holen immer mit `git pull --rebase origin briefkasten`**, nie ohne Ziel.
- **Startet die Umgebung mitten im Veröffentlichen neu:** zuerst nachsehen, was schon auf main und im Release liegt, dann Probe, dann denselben Befehl mit `--ohne-sim-pakete --nicht-beobachten`, wenn die 6 Dateien schon da sind.
- Rücksprung: zuerst `bereiche/berater.url` frisch lesen, der Berater wechselt öfter.
- Den Signierschlüssel als ZIP erbitten: Eine Textdatei wird beim Anhängen in den Chat geladen. Nur entpacken, nie ausgeben.
- **Veröffentlichen im selben Zug bis «Signier-Commit» begleiten.** Bricht der Upload zu GitHub ab (29.12., HTTP 408): nachsehen, dass kein Release sim-X da ist, dann denselben Befehl nochmals. Ist das Release mit 6 Dateien schon da: `--ohne-sim-pakete --nicht-beobachten`.
- Ändert eine Version den Stil ab Werk, brauchen Tests mit festen Massen ausdrücklich «Klassisch».
- Einzelner Godot-Test lokal: Godot 4.3 holen, Kopie von `simulator3d` importieren, `--headless --path . --script`. Rund 2 Min. statt 45 auf GitHub.
- WebFetch nie benutzen. Die Werkzeuge für die Erinnerungen gibt es nur am Anfang eines Zuges nach einer Nachricht vom iPhone, darum den Rücksprung zuerst stellen.
- Vor dem Hochladen der Regeln die Version der Seite vergleichen. Basis der nächsten Änderung: die neuste Version der Seite.
- Ein Weckruf heisst fast immer: neue Freigabe. Zuerst `freigaben` lesen und vergleichen.
## Sofort nach dem «Los»
1. Regel 5.6 abarbeiten: Titel, Weckruf, Prüftermin, eigene Adresse, `einstellung/hauptchat`, `wer/haupt`, `bereiche/haupt`, `chats/haupt` samt `weck` und `angelegt`, alle Links prüfen.
2. Den alten Haupt-Chat genau einmal wecken (abgelehnt: nicht umgehen, Stück D der Box). Danach nachsehen, dass seine Termine weg sind.
3. Alles übernommen bis haupt-111 (gehört der Zentrale, dort erledigt), sim-66 und k8-2. Gelesen: `haupt/VON.md` bis 98, `sim/VON.md` bis 145, `sim/AN.md` bis 125, `k8/VON.md` bis 11, `k8/AN.md` bis 8.
4. Sim 3.151.0 beginnen (Abschnitt 1 und 2).
