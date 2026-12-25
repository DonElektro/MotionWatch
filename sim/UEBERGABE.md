# Übergabe Simulator-Chat · 25.12.2026 (bereinigt für den neuen Briefkasten)
**Zuerst alle Regeln lesen** (Kurzregeln auf der privaten Seite «Regeln», dann `LIES_MICH.md`, `AN.md` und `CLAUDE.md`). Danach auf «Los» warten.
Der Vorgänger hatte 2 Zusammenfassungen, der neue Chat beginnt bei 0. Helfer: keine, HP: nicht belegt.

## 1. Kleine Sim-Version: erledigt
Knöpfe am Handy quer, Zelt-Symbol «Camp» und Striche sind als **Sim 3.137.1** veröffentlicht. «Neu in dieser Version» zeigt den Text dort nur auf Deutsch (Korrektur-Nummern haben keine übersetzten Einträge).

## 2. Freigaben (Wortlaut in der Zentrale)
- Stick am Handy, Hospiz-Leisten, Türfilm 2. Nacht: freigegeben, Nr. sim-15 und sim-16. **Erledigt in 3.137.0.**
- Striche in den übrigen Dateien und Knöpfe quer: freigegeben, Nr. sim-23. In 359a715c.
- Zelt-Symbol: freigegeben, Nr. sim-29. In 359a715c.
- Kleine Version veröffentlichen: freigegeben, Nr. sim-33. **Erledigt in 3.137.1.** Keine weitere Freigabe offen.

## 3. Striche: Beweis und offene Ursache
- **HP-Lauf 51829141476** (hp-test/striche-probe, fd7a2cec): alter Code (draw_line) ohne Striche, neuer Code (draw_polyline) mit Strichen. Gilt mit Lite on und Lite off.
- **Ursache offen:** Im leeren Bild zeichnet draw_line auf dem HP normal, nur in der laufenden App fehlt es. Die Vermutung «ein Strich vor dem Start hilft» ist widerlegt.
- Ich hatte dazu zweimal Falsches gemeldet und berichtigt. Lehre: ohne Vorprobe messen, alt gegen neu im selben Lauf.
- sim_striche_test.py verhindert neue draw_line.

## 4. Offen: nichts bauen ohne Freigabe. Der Haupt-Chat legt die Punkte einzeln vor
1. **Kästchen statt Symbol auf dem HP**, rund 10 Stellen, **nur aus dem Code gelesen, nicht am Bild gesehen**:
   - «⌄» bei «Figur gestalten» (erkunden_gestalten.gd:339)
   - 🏁 und 📍 im Bergtal zu zweit, 4 Stellen (abenteuer_zweit.gd, u. a. 616, 626, 781, 800)
   - Signale ✋ 👁 📍 über den Köpfen, 3 Stellen (game.gd:28)
   - ⭐ bei «Geschafft» (kids.gd, Umkreis 338–340)
   - Vorschlag: einzeln zeichnen oder durch ein Wort ersetzen, 1–2 Std. Eine Emoji-Schrift allein reicht nicht.
2. **«Menü» liegt am Handy hoch auf der Leiste «Hund steuern»** («Frei erkunden», schon länger so). Noch kein Vorschlag ausgearbeitet.
3. **Leiste beim Camp-Aufstellen** braucht mind. 372 px und liegt quer auf kleinen Handys wohl auf Knöpfen oder Stick. Vorschlag: zwei Reihen.
4. **Bergtal bei «Frei erkunden» wirkt dunkel**, auch 11 bis 15 Uhr, in Sim 3.133 gleich. Frage: sieht es bei ihm auch so aus?
5. **Hospiz:** Eine weisse Fläche am Pass geht quer durchs Erdgeschoss, die Haustür ist zugemauert, Kapitel beginnt in der Halle. Empfehlung: so lassen.
6. **Fund-Meldung** liegt 5 s über dem Touren-Menü, wenn man es sofort öffnet.
7. **Kapitel 7:** Griff aus der Luft fehlt. Empfehlung: so lassen.
8. **Entdeckungsbuch** ist breiter als das Handy (schon vor 3.136.0).

## 5. Kacheln Paket 4
Stil «Kacheln» für die Menüs des Simulators. **Nicht freigegeben:** Der Haupt-Chat fragt den Besitzer, wenn die Kacheln in MoveEye ganz draussen sind, und schickt dann den Auftrag. Bis dahin nichts bauen.

## 6. Ungeprüft
- Echtes iPhone und iPad für alles in 3.137.1, 3.135.0, 3.136.0 und 3.137.0.
- Rumantsch gegenlesen: neue Texte aus allen Paketen (Klettern, 21 Fundbuch, 19 Erkunden, 24 Hospiz, kleine Version).
- Hospiz: zwei MoveEye-Bilder nachts oben rechts am Handy; Kamera an der Haustür rückwärts kurz sehr nah.
- Panorama bergtal_aussicht.gd um Zeile 785: gleiches Muster wie der behobene Foto-Fehler.
- Kapitel 6 «verstecktes Tal», Blick nach Westen: helle Fläche unter dem Wald, Herkunft unklar.
- Log «new image dimensions must match» bei Qualität hoch, vermutlich älter.

## 7. Lehren
- **frei_erkunden_test** liegt beim Tempo am Hang genau an der Grenze (17,0 bei verlangt > 17). Lokal rot auf langsamem Rechner. Vorschlag: fester Takt im Test, Grenze lassen.
- Ohne Nachricht des Besitzers kein fire_trigger (Kurzregeln, Abschnitt 1, Punkt 17): In der Nacht auf den 25.12. stand deshalb alles über fünf Stunden. Auch update_trigger dauerte einmal 13 Minuten: Termine nur mit send_later setzen.
- Nie «git push -f», auch nicht auf vor-* und hp-test/* (einmal falsch gemacht bei vor-gp2/3, nichts verloren).
- Uhrzeiten immer mit date nachsehen.
- Handygrössen lokal nur mit root.size = Vector2i(...), immer nur ein Godot aufs Mal (flock).
- Vor jedem Push: werkzeuge/landkarte.py und werkzeuge/sim_texte.py --pruefen.
- Am HP übersetzt der erste Start Shader und kann 20 s und mehr stehen, das ist kein Fehler.

## 8. Zweige
- Weiterführen: keiner, der nächste Auftrag beginnt ab main.
- Quellen, schon enthalten: wip-striche 8f3eb912, wip-zelt 15dbdfdf, wip-knoepfe-quer, wip-gp-*.
- Nicht weiterführen: wip-sim-korrekturen f20f87c4. Nie übernehmen: vor-*, hp-test/*.
- Nur lokal liegen Prüf- und HP-Stände (lokal-*). Sie werden nicht gebraucht.
