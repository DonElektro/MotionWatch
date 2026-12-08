# Auftrag: Roboter-Gespräch – neues Gesicht, Gefühle, Anordnung C (Sprechblase)

- **Von:** Koordinator (Claude), Fragebogen des Besitzers 08.12.2026 (Wer = Pi)
- **Budget USD:** 20.00
- **Zeitlimit Min.:** 240
- **Pausiert:** nein
- **Nach:** –
- **Dateien:** Roboter-/Avatar-Ansicht im Chat (quelle/639zzzzk_claude_zzzzzz_roboter.py und das Gesicht-Zeichnen im Web-JS des Chats), Texte 5 Sprachen, werkzeuge/…_test.py

(Der Koordinator setzt «Pausiert» auf nein, sobald MoveEye 4.52.0 – Chat-Eingabe unten – veröffentlicht ist.)

## Was

1. **Neues Gesicht** (vom Besitzer gewählt, Vorlage vom Koordinator): Rahmen dunkel (#1b2030) mit Bildschirm (#0b0f19, blauer Rand #3b82f6), kleine Antenne mit Lampe (orange #f59e0b; grün #4ade80 beim Sprechen), seitliche Lichter links/rechts (blau, beim Sprechen hell #5fd0ff). **Keine Wangen.**
   Augen: runde helle Augen (#dff4ff) mit blauer Pupille (#1e88e5) + weissem Glanzpunkt; **Oberlid und Unterlid** (dunkel, mit heller Lidlinie #5fd0ff), **bewegliche Brauen** (Lage, Neigung «innen hoch/tief», Krümmung). Mund: weiche Linie (Krümmung = Lächeln/traurig), «O» bei überrascht; **beim Sprechen Equalizer-Balken** (6 Balken, tanzen).
2. **Gefühle** (alle jetzigen + mehr): ruhig, freudig, nachdenklich, überrascht, traurig, verlegen, konzentriert, schlafend (Zzz wie heute) und zusätzlich neugierig, stolz, müde, erleichtert, verwirrt, aufgeregt. Werte je Gefühl (Brauen dy/Winkel/Krümmung, Oberlid 0..1, Unterlid 0..1, Pupille x/y/Grösse, Mund-Krümmung/Breite/O) als eine Tabelle.
   Vorlage-Werte (aus der Vorschau, Gesicht 140×140, Augen bei (48,62)/(92,62) r 13): ruhig {lt .15, mc 4}; freudig {Brauen −5, Krümmung 6, lb .42, mc 14}; nachdenklich {L-Braue −9/−6°, Pupille (−4,−5), lt .28, Mund klein seitlich}; überrascht {Brauen −10, r 15, Pupille 4, Mund O}; traurig {Brauen innen hoch 16°, lt .38, Pupille +4, mc −10}; verlegen {innen hoch 8°, lt .42, lb .18, Pupille (5,5), mc 3}; konzentriert {innen tief 14°, dy +3, lt .45, lb .15, mc 0}.
3. **Animation:** weiche Übergänge zwischen Gefühlen (kein Springen, ca. 0.3–0.5 s), natürliches Blinzeln (alle 2,5–6 s, ab und zu doppelt), kleine Blickbewegungen beim Zuhören, flüssiger Equalizer beim Sprechen. requestAnimationFrame, sparsam (keine Last, wenn nicht sichtbar; prefers-reduced-motion: ruhiger).
4. **Claude wählt das Gefühl** passend zur Antwort (z. B. traurig bei Fehler/Alarm, freudig bei Erfolg, nachdenklich beim Überlegen) – z. B. über ein kurzes Kennzeichen in der Antwort oder ein Werkzeug; nie als Text vorlesen/anzeigen. Ohne Angabe: ruhig/spricht/hört zu/denkt nach/schläft nach den bisherigen Regeln.
5. **Anordnung C (Sprechblase)** im Roboter-Gespräch (Handy hoch): ohne Bilder/Karten Kopf gross wie heute; sobald Bilder, Videos oder Fragebogen-Karten gezeigt werden, wird der Kopf klein (ca. 30 % Breite) links oben, daneben der Untertitel als **Sprechblase**, darunter der Inhalt in voller Breite. Weicher Wechsel. Handy quer und PC sinnvoll (z. B. Kopf links, Inhalt rechts). Eingabezeile unten wie in 4.52.0 (nicht ändern).
6. Nichts entfernen ohne Rückfrage. Texte 5 Sprachen, Anleitung ergänzen. Keine Versionsnummer, nicht signieren. Jeden Befehl einzeln, ohne cd/&&/;/|/Here-Docs.

## Wie testen

- Auf diesem Pi im echten Roboter-Gespräch: Gefühle durchgehen, Bild zeigen lassen (Wechsel zu C), Sprechen.
- `python3 werkzeuge/bauen.py --pruefen`, `python3 werkzeuge/ci_lauf.py --pruefen`; Browser-Test (Gefühl wechselt, Anordnung C bei Bild, kein Überlauf 390×844); Zeile in werkzeuge/ci_tests.txt. Bildschirmfotos in den Bericht (berichte/).
- Ergebnis in `notiz.md` mit «**Ergebnis:** fertig» oder «teilweise».

## Ergebnis (MoveEye)

- fertig · Einsendung `einsendung/2026-12-08_auftrag-2026-12-08_roboter-gesicht` · Kosten $8.3574 · 08.12.2026 20:43
