# Übergabe Haupt-Chat (Stand 29.12.2026, 13:45)
Dieser Chat lief seit 29.12., 01:05 und wurde **zweimal** zusammengefasst.
Wortlaut der Entscheide: Zentrale. Nächste Nummer: haupt-99, vor dem Vergeben immer in der Zentrale nachsehen.
Privates und Adressen: Seite «Regeln», `Uebergabe.md`, und Zentrale.
## Veröffentlicht
MoveEye 5.44.0 (28.12., 22:20) · Sim 3.148.0 (29.12., 12:07, SpaceMouse nachgebessert, Schlussprüfung auf main ganz grün) · Gehäuse 6.3.7. Am 29.12. vorher: Sim 3.145.0, 3.146.0, 3.147.0, alle auf main ganz grün.
## 1. Läuft gerade
- **«Der Pi klopft an»** (haupt-94 Teil B und haupt-95), Skript `werkzeuge/pi_klopft_an.py`, vom Pi in zwei Aufträgen gebaut, von mir gelesen und übernommen. Zweig `real-pi-klopft-an`, Commit `003ef4b35088f0c432d5a99ae12c11e4e3a40bdf`. **Prüfung: Lauf 52517497065, seit 13:09, läuft noch** (bei 13:45 17 grün, 14 in Arbeit). Der Lauf prüft fast alles, weil das Skript in `ci_auswahl.py` kein Thema hat; das ist erwartet. Dann:
  1. Bei ganz Grün `release.py --spur keine --zweig real-pi-klopft-an --commit 003ef4b35088f0c432d5a99ae12c11e4e3a40bdf --probe` (kein Schlüssel nötig, `release.sh` kennt `--spur` nicht).
  2. Entscheid in die Zentrale, rote Box, eine 👉-Mitteilung. Auf main kommt es nur nach dem getippten Ja des Besitzers.
  3. **Abweichung, dem Besitzer schon gesagt:** Der Pi-Claude darf nichts installieren. Einschalten muss der Besitzer selbst mit einem Befehl auf dem Pi: `python3 <Entwickler-Kopie>/werkzeuge/pi_klopft_an.py --einrichten`, danach `--probe`. Der Ordner der Kopie steht im Bericht der ersten Einsendung.
  4. Ungeprüft: echter Versand, echter Timer, ob das Antippen am iPhone «Sprung» startet (ntfy-App ab 1.7.0). Klappt es nicht, öffnet der Tipp nur ntfy, das ist so freigegeben.
  5. Später MoveEye und Gehäuse in die Liste `CHATS` nehmen, sobald diese Chats laufen.
- **Simulator-Chat:** sim-61 «Start» (Zweig `wip-sim-start`) ist noch nicht FERTIG gemeldet, laut seinem Stand 13:45 bis 14:45. Er wird **Sim 3.149.0**. Danach sim-62 «Gamen» (17:00 bis 21:00) und sim-63 «Menüs als Seiten», jedes einzeln.
- **Kapitel-8-Chat** (k8-1, auf Zeit): 68 %, fertig 19:00 bis 01:00, Unsicherheit gross. Seine zwei Stimmen-Läufe (52519726399, 52519772824) stehen in derselben Schlange wie die Sim-Pakete einer Veröffentlichung: Braucht 3.149.0 sie vorher, dort abbrechen und in `k8/AN.md` melden. Beim Zusammenführen auf die Zeile KAPITEL_PROBE achten. Ist Kapitel 8 fertig: Ausnahme in Regel 6.1, Fach `k8/` und Starttext entfernen.
- main ist `33dce4f7` (nur der zweite Pi-Auftrag seit 3.148.0), dazu läuft dort noch eine Prüfung.
## 2. Ablauf einer Sim-Version
FERTIG in `sim/VON.md` lesen, Worktree ab origin/main, Bau-Zweig mergen (Konflikt meist nur `simulator3d/UEBERGABE.md`), `sim_version.py DATEI.json` (Vorlage `v3148.json`: alt, neu, datum, zweig, id, ziel, name, text und link in fünf Sprachen), `sim_vor_push.py`, Commit mit [skip ci], `push_real.sh ZWEIG`, `gh workflow run ci.yml --ref ZWEIG` (rund 35 bis 45 Min.). Bei Grün vorlegen, nach dem getippten Ja des Besitzers `release.sh ZWEIG COMMIT PROTOKOLL "NOTIZ"`. Danach STATUS «Veröffentlicht», `haupt/VON.md`, im Büro `wissen/simulator`, 📦-Mitteilung, `entscheide` leeren.
## 3. Fest versprochen
- **Bericht zu «Auto»** (haupt-50), überfällig, das ist die 📬 1: seit 28.12., 12:33. Daten, Regeln und Erinnerungen gingen ohne Fenster. Ein Fenster durch WebFetch, 18 Min. Von der Sicherheitsprüfung abgelehnt: Wecken von Zentrale und Simulator, haupt-59 (zweimal), stündlicher Termin (zweimal). Vorschlag: Auto behalten, WebFetch verboten lassen. Bei der nächsten Gelegenheit einzeln zeigen.
- **haupt-63 «Kleinere Modelle»** erst ab Sa 2.1.2027, 05:00 (haupt-90). Messung zu haupt-57 braucht die Zahl aus dem Nutzungs-Ring des Besitzers.
- Vorschlag offen: Signierschlüssel künftig als ZIP anhängen, weil eine Textdatei beim Anhängen automatisch in den Chat geladen wird.
- Büro `einstellung/pi` auf «frei» setzen (7.18), Fach-Einträge der Zentrale vom 29.12., 13:27 und 13:29 auf gelesen setzen.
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
## 5. Nicht gemacht und ungeprüft
- Prüfungen, Nutzung je Bereich und Nutzung der Tage beim ersten «St» vom 29.12. nicht neu gemessen, Stand 28.12., 05:04. Bitte nachholen.
- SpaceMouse am echten Gerät, Spurlos mit echtem iPad, Beamen mit der neuen Aufschrift (haupt-97) am Handy.
- `sim_kacheln_k1_test` ist wacklig (Wörter 1 bis 3 px zu breit), der Simulator behebt es mit sim-61. `erkunden_touren_test` lief bei 3.146.0 einmal in die Zeitgrenze, Ursache unklar.
## 6. Eigene Regelfehler (RTFM, 13:45)
Zwei kleine: einmal zwei Prüftermine gleichzeitig gesetzt (13:07 und 13:10), einmal eine Zeit in der STAND-Zeile vorausgeschrieben statt nachgesehen. Kein schwerer Fehler.
## 7. Lehren
- **Veröffentlichen im selben Zug bis «Signier-Commit» begleiten.** Hintergrund-Befehle enden mit der Umgebung: Sim 3.146.0 brach mittendrin ab. Wiederaufnahme mit `--ohne-sim-pakete --nicht-beobachten`, wenn das Release sim-X mit 6 Dateien schon da ist.
- WebFetch nie benutzen. Die Werkzeuge für die Erinnerungen gibt es nur in Zügen nach einer Nachricht vom iPhone.
- Vor dem Hochladen der Regeln mit `list_files` die Prüfsummen vergleichen, die Zentrale ändert dort eigene Dateien.
- Ein Weckruf heisst fast immer: neue Freigabe. Zuerst `freigaben` lesen und mit `neues.py` vergleichen.
- Der Pi nimmt Aufträge auf main in wenigen Minuten auf und war in 3 bis 8 Min. fertig.
## Sofort nach dem «Los»
1. Regel 5.6 abarbeiten: Titel, Weckruf, Prüftermin, eigene Adresse, `einstellung/hauptchat`, `wer/haupt`, `bereiche/haupt`, `chats/haupt` samt `weck` und `angelegt`, alle Links prüfen (`links_pruefen.py`, Kennungen anpassen).
2. Den alten Haupt-Chat genau einmal wecken (abgelehnt: nicht umgehen, Stück D der Box). Danach nachsehen, dass seine Termine weg sind.
3. Alles übernommen bis haupt-98, sim-63 und k8-1. Gelesen: `haupt/VON.md` bis 89, `sim/VON.md` bis 126, `sim/AN.md` bis 116, `k8/VON.md` bis 7, `k8/AN.md` bis 5.
