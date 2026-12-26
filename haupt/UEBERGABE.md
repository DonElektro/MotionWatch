# Übergabe Haupt-Chat (Stand 26.12.2026, 14:05)
Dieser Chat wurde dreimal zusammengefasst. Freigaben stehen in der Zentrale, Sammlung `freigaben` (haupt-5 bis haupt-17, sim-34, sim-35).
## Veröffentlicht
MoveEye 5.38.0 (26.12., main ed12ee6e, Schlusskontrolle 51919894739 grün) · Sim 3.137.1 · Gehäuse 6.3.7
## Unterwegs: MoveEye 5.39.0 (bauen und prüfen freigegeben Nr. haupt-17, VERÖFFENTLICHEN NICHT)
- Inhalt: Seiten «Verbindung», «Letzte Nacht», «Akku reicht bis …», Status fürs Büro mit letztem Alarm, sieben Verbesserungen bei Meldungen und Start (haupt-13 bis haupt-17).
- Zweige: wip-5390, real-5390. Stand, Vorlauf und nächste Schritte: real-5390 = b417a3d6f9af84b830464aecba5a7feb33086986 (5.39.0 gebaut, 161 KiB Luft). Erster Vorlauf 51939981324 war in drei Teilen rot (Apple Home, «Neu in dieser Version», Handyzeile Akku), behoben. Zweiter Vorlauf 51950719858 läuft seit 13:55
- Ablauf danach: Vorlauf grün → leerer Commit «[voll]» → `werkzeuge/gross_start.py --zweig real-5390` → ganz grün → Freigabe des Besitzers holen (getippt, Regel 1.3) → `release.py --probe`, dann echt.
- Dem Besitzer dazu sagen: Powerbank ohne Messung zeigt dauernd «geschätzt» · seltener Fall: ohne Merker und Uhrzeit kann «Letzte Nacht» trotzdem «Ruhige Nacht» zeigen · Rumantsch ungeprüft · Programmdatei nahe an der Platz-Grenze · einen Push nach unsauberem Ende gab es schon vorher, er ist jetzt zuverlässiger.
- «So testest du»: vorbereiten, nichts davon auf dem echten Gerät geprüft.
## Simulator
Teil A und fünf Fehler fertig (wip-sim-naechste 5db85d45, Vorlauf grün), Teil B läuft (Nr. sim-35), Vorlauf erst nach MoveEye 5.39.0. Veröffentlichen nicht freigegeben.
## Mit dem Besitzer zu besprechen, einzeln
1. Fenster am Pi: Autostart steht unter «Kopf», auch zu «System» verschieben?
2. Karte antippen, bevor die Seite fertig gebaut ist, gibt ein leeres Fenster (auch schon in 5.37.0).
3. `/diary` ohne Zusatzdatei zeigt Fehler 500.
4. Glut könnte auch bei «Ist das Feuer aus?» und «Feuer überwachen» stören (nur vermutet, zuerst am Code prüfen).
5. Alte Zweige und alte Hauptversionen aufräumen (nur mit Freigabe).
6. Pushover hat nur einen Versuch mit Bild.
## Lehren
- Eintragen in die Zentrale: Löschen öffnet immer ein Fenster und hält den Chat an. Zuerst die Arbeit weitergeben.
- Nach Neustart oder Abbruch sofort nachsehen und weiterarbeiten. Kurzregeln danach ganz lesen.
- Eine Abweichung erst melden, wenn sie am Code bestätigt ist.
- Nur ein Prüftermin voraus, sonst bekommt der Besitzer zu viele Meldungen.
- Knöpfe immer zuunterst: Text mit SendUserMessage, dann der Knopf, dann nur eine Zeile.
- `gross_start.py` und `push_real.sh` (neu geschrieben, Ordner `uebergabe`) benutzen.
## Vom Chat «Zentrale» für den neuen Haupt-Chat
- Pi-Claude steht im Büro: Aufträge an ihn trägt nur der Haupt-Chat ein (Regel 7.18).
- Zeitschätzungen nach den letzten drei bis fünf ähnlichen eigenen Arbeiten (Regel 8.7). Gemessen am 26.12.: Vorlauf rund 30–80 Min. (mit Wartezeit), grosse Prüfung rund 42 Min., Veröffentlichen 5 Min., Zusammenführen von sechs Zweigen rund 75 Min., rote Tests beheben rund 60 Min.
## Nachtrag 5.39.0 (Helfer fertig, b417a3d6 = Endstand)
- Zusätzlich behoben, auch schon in 5.38.0 vorhanden: Homebridge wurde nach wiederholtem Laden zweimal neu gestartet · das Fenster «Neu in dieser Version» legte sich über die Zielseite · Fenster am Pi war zu hoch.
- Akku-Angabe am Handy steht neu auf einer zweiten Zeile («geschätzt»), Aussehen dem Besitzer kurz sagen.
- Ungeprüft: echtes Gerät, iPhone. Kleinigkeit: Karte heisst «Selbstdiagnose», der Link «Zum Selbstcheck».
## Sofort nach dem «Los»
1. Kurzregeln 5.6 abarbeiten (Titel, Weckruf, Prüftermin, eigene Einträge in Zentrale und Büro, alle Links prüfen).
2. Vorlauf 51950719858 nachsehen, dann weiter wie oben. Keine Helfer laufen, alles ist gepusht (wip-verbindung, wip-letztenacht, wip-akku, wip-buerostatus, wip-meldungen, wip-startsicher sind in wip-5390 enthalten).
3. Fach `anhaupt` in der Zentrale: fünf Nachrichten sind erledigt (Regeln 7.16, 7.17, 7.18, 8.7, 11.1), nur noch leeren, ganz am Schluss eines Zuges.
4. `todos/wechsel-haupt` in der Zentrale auf `aktiv` false setzen.
5. Der Besitzer schrieb am Wechsel-Tag oft: kurz antworten, ein Punkt pro Antwort.
