# Übergabe Haupt-Chat (Stand 28.12.2026, 01:01)
Dieser Chat lief seit 27.12., 02:04 und wurde **dreimal** zusammengefasst. Freigaben im Wortlaut: Zentrale, Sammlung `freigaben`. Nächste freie Nummern: haupt-50, sim-47, vor dem Vergeben immer nachsehen. Privates und Adressen: Seite «Regeln», `Uebergabe.md`, und Zentrale.
## Veröffentlicht
MoveEye 5.42.1 (28.12., 00:25, main 87378194, Schlusskontrolle grün) · Sim 3.140.0 · Gehäuse 6.3.7. Dazu ohne Nummer: Mini-Seite Radio (main 782c6ae9), online auf den GitHub-Webseiten, vom Besitzer mit «Geht» getestet.
## 1. Läuft gerade
- **Haupt-Chat: nichts.** Keine Helfer, keine Prüfung, alles gepusht, alle Arbeitsordner sauber.
- **Simulator-Chat:** Pflanzen-Schalter, freigegeben, Nr. sim-46. Nur bauen und prüfen. **Veröffentlichen ist NICHT freigegeben**, das braucht die getippte Freigabe des Besitzers beim Haupt-Chat. Meldet er FERTIG: prüfen, vorlegen.
- **Chat Zentrale:** soll das Radio ins Büro setzen (VON.md Nr. 31), braucht dort die Zustimmung des Besitzers. Nachsehen, ob es drin ist.
- **Berater:** hat zwei vorgemerkte Pläne, sie kommen nach dem Wechsel.
## 2. Fest versprochen
- **28.12., rund 15:40: Bericht zum Umbau** (haupt-41): was blieb liegen, wie viele Erlauben-Fenster. Bisher seit 27.12., 15:40: 6 Mal Dateien veröffentlicht (die letzten zwei für diesen Wechsel), 1 Aufgabe angelegt. Liegen geblieben: nichts bekannt. haupt-42 wurde 18 Min. nach dem Eintragen übernommen, seit haupt-43 (Berater weckt selbst) nach rund 22 Sekunden. Vorher nochmals nachsehen.
## 3. Mit dem Besitzer zu besprechen, einzeln
1. **Voralarm-Test wackelt:** `nachtstart_test.py`, Teil C («kein Fehlalarm durch die eigene Fahrt und die Glut») war im Vorlauf 52176677320 einmal rot, mit Push und Sirene «prealarm». Danach grün: Wiederholung, grosse Prüfung, ein Lauf hier. In fünf früheren Läufen (5.40 bis 5.42.0) immer grün. **Ursache offen.** Laut Code ändert 5.42.1 diesen Weg nicht (`glut_head_to` mit `until`), bewiesen ist das nicht: Der Vergleich mit 5.42.0 brach ab. Es kann ein seltener echter Fehlalarm nach der Kopffahrt sein. Vorschlag: auf GitHub je 5 Läufe mit beiden Versionen, dann entscheiden.
2. Whitepaper-Ansicht: Im kleinen Fenster von MoveEye fehlt eine Leiste zum Vergrössern und Verkleinern.
3. Fenster am Pi: Autostart steht unter «Kopf», auch zu «System» verschieben? (alt)
4. Zwei Warnungen im Selbsttest bei «Bauen» (Unterlagen 639ve, Simulator-Modelle passen nicht zur Quelle). Zuerst nachsehen, was abweicht. (alt)
5. Bricht ein Alarm die Glut-Messung ab, fährt der Kopf nicht selbst zurück. (alt, dem Besitzer am 27.12. gesagt)
6. Pushover hat nur einen Versuch mit Bild. (alt)
7. Offene Sim-Punkte (`sim/UEBERGABE.md`), `DOPPELT.md` auf der Seite «Regeln»: beide vor dem Umbau, zuerst nachsehen, was noch gilt.
8. Liste alter Zweige neu machen (Regel 10.18), löschen kann nur der Besitzer.
## 4. Noch sagen
- Die SpaceMouse wird zusätzlich am Hersteller und Namen erkannt (mehr als verlangt, `sim/VON.md` Nr. 86).
- «Fertige Antworten» in den Mitteilungen kann er ausschalten, sobald Gus & Co die neuen Regeln bestätigt hat. Das ist offen.
## 5. Nicht gemacht
- Prüfungen und Nutzung neu messen (Regel 8.2): am 27.12. nicht nachgewiesen, beim ersten «St» am 28.12. machen. Nutzungs-Anteile brauchen eine Zahl vom Besitzer.
- Merkliste: der ältere Teil (bis 26.12.) ist nur teilweise durchgesehen.
- Neuer Ordner `radio/`: Er löst bei jeder Änderung die ganze Prüfung aus, weil `ci_auswahl.py` ihn nicht kennt. Vorschlag: eine Zeile ergänzen, braucht eine Freigabe.
## 6. Ungeprüft
MoveEye 5.42.1 auf dem echten Pi und mit echtem Wärmebild · Radio-Seite auf dem Sperrbildschirm (der Besitzer sagte nur «Geht») · der Wechsel nach haupt-47: Dieser hier ist der erste richtige Test.
## Lehren
- **23 Regelfehler, dreimal «R»,** kein schwerer. Häufigster: Ablauf vergessen, zum Beispiel Fach, Knöpfe und Prüftermine. Zuletzt: eine angekündigte Gegenprüfung brach ab, und es ging trotzdem weiter.
- **Hintergrund-Befehle sterben**, sobald der Zug endet und die Umgebung schläft. Lange Tests nur auf GitHub (`vor-*`).
- **MoveEye-Version, gemessen am 27.12.:** Freigabe bis veröffentlicht 105 Min., davon Vorlauf 25, Wiederholung 23, grosse Prüfung 36. Im Plan immer den Vorlauf mitrechnen.
- Der Vorlauf fing alle Fehler ab, die grosse Prüfung war danach im ersten Versuch grün. Ohne Vorlauf (Radio) waren es drei grosse Läufe.
- Tests können von der Uhrzeit abhängen: sonntags ab 18 Uhr kam der Wochenbericht dazwischen (behoben).
- Steht im obersten Commit `[skip ci]`, startet beim Push auf main kein Webseiten-Lauf: «Funk-Seite» von Hand starten.
## Sofort nach dem «Los»
1. Regel 5.6 abarbeiten: Titel, Weckruf, Prüftermin, eigene Adresse, `einstellung/hauptchat`, `wer/haupt`, `bereiche/haupt`, `chats/haupt` samt `weck` und `angelegt`, alle Links prüfen (`links_pruefen.py`, Kennungen anpassen).
2. Den alten Haupt-Chat beendet der Besitzer dort mit «Ende». Danach nachsehen, dass seine Termine weg sind.
3. Fach `anhaupt`: alles bis 28.12., 01:01 gelesen. `freigaben`: alles übernommen.
