# Übergabe Haupt-Chat (Stand 26.12.2026, 22:26)
Dieser Chat lief seit 14:11 und wurde zweimal zusammengefasst. Freigaben stehen in der Zentrale, Sammlung `freigaben` (haupt-18 bis haupt-28, sim-36, sim-37). Privates und Adressen: Seite «Regeln», `Uebergabe.md`.
## Veröffentlicht
MoveEye 5.39.0 (26.12., 15:59, main 22d6d50b, Schlusskontrolle 51964900147 grün) · Sim 3.137.1 · Gehäuse 6.3.7
## 1. Unterwegs: Sim 3.138.0 (VERÖFFENTLICHEN NICHT freigegeben)
- Inhalt: Stil «Kacheln» für alle Menüs, fünf behobene Fehler (sim-34, sim-35), Aussehen bestätigt.
- Zweig real-sim-31380, Commit 90f7a7dcf5bac134ba1779e059bcc80b5ddb64bd. Vorlauf 52001883582 ganz grün im ersten Versuch. **Letzte Prüfung nach Thema: Lauf 52007125170**, seit 21:53, um 22:26 noch ein Teil offen (kit_k3), nichts rot.
- Ganz grün: Probe mit `release.py`, Neuerungen und «So testest du» zeigen (sim/VON.md Nr. 49), Freigabe vom Besitzer holen (getippt, Regel 1.3), dann veröffentlichen. Rot: Ursache suchen, melden.
- Danach **sofort** in der Zentrale: `versionen`, `demnaechst/sim-31380` (aktiv false), `teile/sim-kacheln` 100 %, `todos/test-3138`; sim/AN.md melden.
- Dem Besitzer dazu sagen, ungeprüft: echtes Handy und iPad, Schriften von Windows, Mac und Browser, Rumantsch. Bei sehr breiter Schrift stehen die Abzeichen im Entdeckungsbuch zu zweit. Ausgelassen im Vorlauf: X11-Prüfung (python-xlib oder mss fehlt).
- Ein echter Fehler kam erst in der ersten letzten Prüfung (51999553032) heraus: sieben Skripte fehlten im Paket «Roboter-Labor Web», behoben in 362a797d. Der Vorlauf wählt `roboter_web_test` nicht von selbst aus.
- `hospiz_wege_test` zweimal und `einst_karten_test` einmal erst im zweiten Versuch grün, Ursache nicht untersucht.
## 2. Danach, Simulator-Chat (schläft, erst nach Sim 3.138.0 wecken)
- Zuerst Wechsel des Simulator-Chats per Knopf empfehlen (Regel 5.13).
- **Pflanzen im Spiel** (sim-37): `sim/AUFTRAG_pflanzen.md`, AN.md Nr. 58. Zuerst der Fehler, dann der Film, dort wählt der Besitzer, dann der Schalter. Der Fehler ist nur gerechnet, nicht am Bild gesehen.
- **SpaceMouse** (sim-36): `sim/AUFTRAG_spacemouse.md`, AN.md Nr. 57. Erst nach den Pflanzen und nur, wenn die Probe des Besitzers am Laptop gut ist (Ergebnis offen).
## 3. Lebenszeichen auf der Startseite (haupt-26)
- Gebaut und getestet: wip-puls 0e84ae6a (orange nach 3,2 s, rot nach 8,2 s). Testversion: Zweig probe-puls 183b2c4b (Probe 5.40.0, nicht signiert). Wartet auf den Test des Besitzers am Pi, Schritte auf der Seite «Regeln».
- Bekannt: bei 3 bis 5 s Verzögerung mehrmals kurz orange, nie rot. Abweichung «kurz grau beim Laden» ist gemeldet.
- Kommt mit der nächsten MoveEye-Version, zusammen mit wip-qr-test c62124c8 (Test für die QR-Knöpfe, auf GitHub grün).
## 4. Mit dem Besitzer zu besprechen, einzeln
1. Fenster am Pi: Autostart steht unter «Kopf», auch zu «System» verschieben?
2. Karte antippen, bevor die Seite fertig gebaut ist, gibt ein leeres Fenster (auch schon in 5.37.0).
3. `/diary` ohne Zusatzdatei zeigt Fehler 500.
4. Glut könnte auch bei «Ist das Feuer aus?» und «Feuer überwachen» stören (nur vermutet, zuerst am Code prüfen).
5. Alte Zweige und alte Hauptversionen aufräumen: Liste nach 5.39.0 neu machen (Regel 10.18).
6. Pushover hat nur einen Versuch mit Bild.
7. Offene Sim-Punkte 2, 4, 5 und 7 (`sim/UEBERGABE.md`, Abschnitt 4).
## Lehren
- Nach einer Zusammenfassung zuerst die Kurzregeln ganz lesen, dann erst antworten. Uhrzeiten nie von Hand schreiben.
- Neue Arbeit: Prüftermin, STAND und Zentrale im selben Zug nachführen. Bei «Wer» immer auch den Pi-Claude nennen.
- Gemessen am 26.12.: Vorlauf Sim 29 bis 42 Min., Prüfung nach Thema rund 36 Min., grosse Prüfung MoveEye 31 Min., Veröffentlichen 5 Min., Lebenszeichen 48 Min. (geschätzt 30 bis 45).
## Sofort nach dem «Los»
1. Kurzregeln 5.6 abarbeiten. `chats/haupt`, `bereiche/haupt`, `wer/haupt`, `einstellung/hauptchat` samt Weckruf, alle Links prüfen.
2. Lauf 52007125170 nachsehen, dann weiter bei Punkt 1. Keine Helfer laufen, alles ist gepusht.
3. Fach `anhaupt`: alles bis 22:26 gelesen und eingearbeitet.
4. Dem alten Chat ENDE schicken (Regel 5.11).
