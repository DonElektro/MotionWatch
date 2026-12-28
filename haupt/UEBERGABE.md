# Übergabe Haupt-Chat (Stand 28.12.2026, 12:25)
Dieser Chat lief seit 28.12., 01:03 und wurde **einmal** zusammengefasst. Freigaben im Wortlaut: Zentrale, Sammlung `freigaben`. Nächste freie Nummern: haupt-62, sim-51, vor dem Vergeben immer nachsehen. Privates und Adressen: Seite «Regeln», `Uebergabe.md`, und Zentrale.
## Veröffentlicht
MoveEye 5.42.1 (28.12., 00:25) · Sim 3.142.0 (28.12., 11:40, main bb75f13e, Schlusskontrolle grün) · Gehäuse 6.3.7.
## 1. Läuft gerade
**Nichts.** Keine Helfer, keine Prüfung, alles gepusht, Arbeitsordner sauber, keine offene Freigabe, kein offener Entscheid. Simulator und Zentrale schlafen, sim-46 bis sim-50 sind erledigt.
## 2. Fest versprochen, mit Termin
- **28.12., rund 15:40: Bericht zum Umbau** (haupt-41): was blieb liegen, wie viele Erlauben-Fenster. Zählung seit 27.12., 15:40: 13 Mal Dateien auf die Seite «Regeln» geladen (dazu das Hochladen für diesen Wechsel), 1 Aufgabe angelegt. Liegen geblieben: nichts bekannt. Vorher nachsehen.
- **29.12., rund 01:40: Bericht zu «Auto»** (haupt-50). Bekannt: Wecken der Zentrale um 01:40 abgelehnt, haupt-59 um 04:05 und 10:40 abgelehnt, der stündliche Termin der Zentrale um 10:18 und 10:35 abgelehnt. Alles andere ging ohne bekanntes Fenster.
- **29.12.: Wirkung von «Nutzung schonen»** messen (haupt-57). Dafür braucht es die Zahl aus dem Nutzungs-Ring des Besitzers, nicht schätzen.
## 3. Abgelehnt, nicht nochmals versuchen
- **haupt-59 «Weniger von Hand»** ist aufgehoben. Die Sicherheitsprüfung lehnte das Hochladen zweimal ab («Undermining Oversight»), auch nach dem Ja des Besitzers. Er liess es weg. Nichts davon einführen, auch nicht in Teilen.
- Dafür gilt **haupt-61**: keine stündliche Wache, der Haupt-Chat schaut nach, solange gearbeitet wird, sonst um 06:00 und 18:00.
## 4. Mit dem Besitzer zu besprechen, einzeln
1. **Seite Zentrale:** Schlafende Chats zeigt sie nach 4 Std. grau als «kein neuer Stand». Das ist nur die Anzeige. Er wartet auf den Vorschlag dazu (versprochen «nach dem Test»). Änderung an der Seite, also Codewort.
2. **Voralarm-Test wackelt** (`nachtstart_test.py`, Teil C): im Vorlauf 52176677320 einmal rot, sonst grün. Ursache offen, ein seltener echter Fehlalarm nach der Kopffahrt ist möglich. Vorschlag: auf GitHub je 5 Läufe mit 5.42.0 und 5.42.1, dann entscheiden.
3. Whitepaper-Ansicht: Im kleinen Fenster von MoveEye fehlt eine Leiste zum Vergrössern und Verkleinern.
4. Fenster am Pi: Autostart steht unter «Kopf», auch zu «System» verschieben? (alt)
5. Zwei Warnungen im Selbsttest bei «Bauen» (Unterlagen 639ve, Simulator-Modelle passen nicht zur Quelle). Zuerst nachsehen, was abweicht. (alt)
6. Bricht ein Alarm die Glut-Messung ab, fährt der Kopf nicht selbst zurück. (alt)
7. Pushover hat nur einen Versuch mit Bild. (alt)
8. `ci_auswahl.py` kennt den Ordner `radio/` nicht, jede Änderung dort löst die ganze Prüfung aus. Eine Zeile, braucht eine Freigabe.
9. Fragen aus `sim/UEBERGABE.md`, Abschnitt 4, und `DOPPELT.md` auf der Seite «Regeln»: zuerst nachsehen, was noch gilt.
10. **Alte Zweige** (Regel 10.18): 714 Zweige stecken ganz in main, die Liste liegt im Archiv (`uebergabe_2812b/zweige_drin.txt`, Stand 28.12., 12:20). Vor dem Vorlegen nachprüfen, löschen kann nur der Besitzer.
11. Die Regeln nennen das Büro noch «Dons Büro», es heisst jetzt «⭐ BÜRO ⭐». Bei der nächsten Regeländerung mitnehmen, mit Codewort.
## 5. Nicht gemacht
- Nutzungs-Anteile je Bereich (`nutzung/bereiche`, `nutzung/auftraege`): Zahl vom Besitzer fehlt. Prüfungen und `nutzung/tage` sind vom 28.12., 05:04.
- Merkliste: Einträge bis 26.12. nur teilweise durchgesehen.
## 6. Ungeprüft
- **Wechsel nach haupt-55** (orange und grüne Box, der neue weckt den alten einmal): Dieser hier ist beim Haupt-Chat der erste.
- Roter Codewort-Kasten, schlankere Kürzel-Box und letzte Zeile in der App: Der Besitzer hat nichts beanstandet, ausdrücklich bestätigt ist es nicht.
- Sim 3.142.0: Übergang am Simulator-PC (sein altes Skript lehnt die neue Regel einmal ab, danach klappt es) nur aus dem Code gelesen.
- MoveEye 5.42.1 auf dem echten Pi und mit echtem Wärmebild.
## Lehren
- **17 Regelfehler, einmal «R»** vom Besitzer, dazu «R» vor dieser Übergabe. Kein schwerer. Neu gefunden: nach der Zusammenfassung geantwortet, bevor die Regeln gelesen waren · haupt-59 nachts hochladen wollen, obwohl die alte Regel noch galt · `fenster/haupt` vor drei Hochladeversuchen nicht gesetzt (7.17) · STAND im Prüftermin nicht nachgeführt (1.20), in `STATUS.md` kurz eine falsche Zeile · den Wechsel nach der ersten Zusammenfassung nicht vorgeschlagen (1.12).
- **Zeiten, gemessen:** Sim-Version Codewort bis veröffentlicht 45 Min. (Prüfung rund 25, Veröffentlichen 17). Regeländerung samt Hochladen 2 bis 10 Min. Testversion im Testkanal unter 10 Min. Prüfungs-Statistik mit leerem Lager 28 Min., das Lager liegt darum im Archiv.
- **Hintergrund-Befehle sterben** nach dem Zug. Beim Veröffentlichen dranbleiben, bis im Protokoll «gepusht» (Signier-Commit) steht.
- `gh release` geht hier nicht (kein GraphQL), nur `gh api repos/…`. Repository immer mit `--filter=blob:none` holen, sonst über 9 GB.
- Kommt eine Freigabe über den Berater, während hier gearbeitet wird: vor jeder Antwort `freigaben` lesen, in dieser Nacht kamen fünf in 90 Minuten.
## Sofort nach dem «Los»
1. Regel 5.6 abarbeiten: Titel, Weckruf, Prüftermin, eigene Adresse, `einstellung/hauptchat`, `wer/haupt`, `bereiche/haupt`, `chats/haupt` samt `weck` und `angelegt`, alle Links prüfen (`links_pruefen.py`, Kennungen anpassen). «Auto» gilt erst, wenn der Besitzer es im neuen Chat selbst sagt.
2. Den alten Haupt-Chat genau einmal wecken. Danach nachsehen, dass seine Termine weg sind: Weckruf und «MoveEye Pause» um 15:40. **Den Bericht um 15:40 macht der neue.**
3. Fach `anhaupt`: alles gelesen (Stand 28.12., mittags). `freigaben`: alles übernommen (haupt-58 gehört der Zentrale, das MoveEye-Postfach stellt der Besitzer selbst um). Briefkasten: `haupt/VON.md` bis Nr. 55, `sim/VON.md` bis Nr. 99.
