# Übergabe Haupt-Chat (Stand 27.12.2026, 01:58)
Dieser Chat lief seit 26.12., 22:32 und wurde **zweimal** zusammengefasst. Freigaben im Wortlaut: Zentrale, Sammlung `freigaben` (haupt-29 bis haupt-33, sim-39 bis sim-41). Nächste freie Nummern: haupt-34, sim-42, vor dem Vergeben immer nachsehen. Privates und Adressen: Seite «Regeln», `Uebergabe.md`, und Zentrale.
## Veröffentlicht
MoveEye 5.39.0 · Sim 3.138.0 (main 548cf730) · Gehäuse 6.3.7
## 1. MoveEye 5.40.0: fertig geprüft, VERÖFFENTLICHEN NICHT freigegeben
- Inhalt: Puls auf der Startseite (haupt-26), dazu der Test für die QR-Knöpfe. Zweig real-5400, Commit **1ebc2f6a5a3ae2520c8178d42ad411b8e8da0c42**.
- Grosse Prüfung **52030710427 ganz grün** im ersten Versuch (01:20 bis 01:56). `release.py --probe`: 0 rot. **Ausgelassen: X11-Prüfung** (echtes Pi-Fenster).
- **Nächster Schritt:** dem Besitzer mit «So testest du» und Ungeprüftem vorlegen, getipptes Codewort holen (Regel 1.3), dann `release.sh`. Vorher `Anlass_Veroeffentlichen.md` lesen.
- Ungeprüft: echter Pi, echtes Handy im schwachen WLAN (den Test am Pi hat der Besitzer gestrichen), Pi-Fenster, Rumantsch. Bekannt: bei 3 bis 5 s Verzögerung mehrmals kurz orange, nie rot.
- **Sofort danach** in der Zentrale: `versionen`, `demnaechst/mw-5400` aktiv false, `teile/mw-puls` 100 % und aktiv false, `todos/test-puls` aktiv false (vom Besitzer verlangt), neu `todos/test-5400`. «Bauen» ist nicht geändert.
- Danach vorlegen (alt, auch in 5.39.0): zwei Warnungen im Selbsttest bei «Bauen» (Unterlagen 639ve und Simulator-Modelle passen nicht zur Quelle). Zuerst nachsehen, was abweicht, dann fragen, ob nachziehen.
## 2. Mitteilungen aufs iPhone (haupt-33)
- Regeln 1.15, 1.17, 9.5 sind hochgeladen (01:49), zusammen mit haupt-31 (Knöpfe unten: 1.17, 8.9, 9.5) und haupt-32 (Büro-Knopf: 5.6, 5.13, Starttext Simulator).
- **Bestätigt: Simulator** (sim/VON.md Nr. 67). **Offen: Zentrale** (geweckt 01:50, Antwort im Fach oder dort im Chat), **Berater und Gus & Co** (der Besitzer tippt im Büro auf «Regeln»). **Erst wenn alle vier bestätigt haben, dem Besitzer sagen, dass er «Fertige Antworten» ausschalten kann.**
- Probe um 01:54 in einem Zug ohne seine Nachricht: kein Fenster, Werkzeug meldet «Mobile push requested». Ob sie ankam, hat er noch nicht gesagt: fragen.
## 3. Simulator-Chat (neu seit 01:12, arbeitet, drei Helfer)
- Baut zusammen in einer Version: heller Start (sim-40), Pflanzen (sim-37) mit Schalter (sim-41). Seine Zeit: 02:30–03:25, bei Rot bis 03:55. Danach **SpaceMouse** (sim-39, ersetzt sim-36) als eigene Version. Aufträge: `sim/AUFTRAG_*.md`.
- Ist die SpaceMouse-Testversion fertig: `brauchtdich` (Wichtigstes in den ersten 20 Zeichen) und todo «👉 HÄLT AUF: …» (Regel 7.7), Ampel auf der Seite prüfen.
- Zwei alte Simulator-Chats haben ENDE (AN.md Nr. 66). Der per Knopf gestartete hat noch einen eigenen Weckruf und einen Prüftermin um 04:00, er hört dann von selbst auf.
## 4. Mit dem Besitzer zu besprechen, einzeln
1. Fenster am Pi: Autostart steht unter «Kopf», auch zu «System» verschieben?
2. Karte antippen, bevor die Seite fertig gebaut ist, gibt ein leeres Fenster (auch schon in 5.37.0).
3. `/diary` ohne Zusatzdatei zeigt Fehler 500.
4. Glut könnte auch bei «Ist das Feuer aus?» und «Feuer überwachen» stören (nur vermutet, zuerst am Code prüfen).
5. Alte Zweige und alte Hauptversionen: Liste neu machen (Regel 10.18), auch nach Sim 3.138.0.
6. Pushover hat nur einen Versuch mit Bild.
7. Offene Sim-Punkte 2, 4, 5 und 7 (`sim/UEBERGABE.md`, Abschnitt 4; dort nachsehen, ob noch aktuell).
8. `DOPPELT.md` auf der Seite «Regeln», zuerst A1 (10.1/10.6 und 1.3), dann A2 (3.2 und 1.17).
## 5. Nicht gemacht
- Merkliste: der ältere Teil (bis 26.12., 00:39) ist nur teilweise durchgesehen.
- Nutzungs-Anteile: brauchen eine Zahl vom Besitzer, nie schätzen.
- Beim ersten «St» am Tag Prüfungen neu messen (8.2): am 27.12. noch nicht gemacht.
## Lehren
- 22 Regelfehler, zweimal «R». Häufigster: behauptet statt nachgesehen. Zuletzt: «alle Links stimmen», obwohl in der Sammlung `wer` noch ein alter stand. **Link-Prüfung immer mit `bereiche`, `wer`, `einstellung/hauptchat` und Büro `chats`.**
- Vor jeder Antwort das Fach frisch holen und `vor_antwort.py` laufen lassen, den Text danach nicht mehr ändern.
- Gemessen: grosse Prüfung 36 Min., Vorlauf MoveEye rund 25 Min., Regeländerung samt Hochladen 1 bis 2 Min.
## Sofort nach dem «Los»
1. Regel 5.6 abarbeiten: Titel, Weckruf, Prüftermin, `einstellung/hauptchat`, `wer/haupt`, `bereiche/haupt`, `chats/haupt` samt `weck`, alle Links prüfen.
2. Punkt 1 oben vorlegen, Punkt 2 nachfragen. Keine Helfer laufen, alles ist gepusht.
3. Fach `anhaupt`: alles bis 01:54 gelesen.
4. Dem alten Chat ENDE schicken (Regel 5.11).
