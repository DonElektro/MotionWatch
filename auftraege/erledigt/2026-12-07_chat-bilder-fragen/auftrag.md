# Auftrag: Chat mit Claude – Bilder/Videos zeigen + Fragebogen-Karte

- **Von:** Koordinator (Claude), Fragebogen des Besitzers 07.12.2026 (Wer = Pi)
- **Budget USD:** 20.00
- **Zeitlimit Min.:** 240
- **Pausiert:** nein
- **Nach:** –
- **Dateien:** Chat «Chatten mit Claude» (quelle/639zzzzk_claude_*, Werkzeuge des Chats, Web-Chat-JS), Rucksack-Teile (639zzc_datentausch, 639zzzzr_rucksack_io), Aufnahmen, werkzeuge/…_test.py

## Was

1. **Bilder + Videos im Chat zeigen** (neues Chat-Werkzeug, z. B. «zeigen»): Claude kann Bilder und Videos direkt im Chat anzeigen
   - Quellen (nur diese): Rucksack (auch «Für alle», z. B. 🎬 Videos › Gus), Ordner «Claude», Aufnahmen (Alarm-Fotos, Videos) und das aktuelle Kamerabild.
   - Einzeln: Bild antippen → gross; Video mit Abspielknopf (playsinline, iPhone tauglich, richtige Content-Type wie 4.47.2).
   - Galerie: bis 6 Stück als kleine Kacheln.
   - Nur für den Admin (wie heute der Chat). Pfade streng prüfen (kein ../, nur die freigegebenen Wurzeln), Auslieferung über die bestehenden geschützten Adressen.
   - Beispiel des Besitzers: «Kannst du mir das Video hier im Chat zur Verfügung stellen?» → Claude zeigt Gus_Scraping_Car_Windows.mp4 im Chat (heute antwortet er «kann ich nicht»).
2. **Fragebogen-Karte** (neues Chat-Werkzeug, z. B. «fragen»): Claude kann Fragen mit Auswahl-Knöpfen zeigen, genau nach den Fragebogen-Regeln des Besitzers:
   - zuerst ankündigen (Thema, Runden, Fragen), dann «Los / Noch nicht» – erst nach «Los» die Fragen;
   - pro Runde höchstens 4 Fragen, je 2–4 Möglichkeiten, empfohlene zuerst «(Empfohlen)», einfache oder mehrfache Auswahl, eigene Antwort tippbar;
   - am Schluss «🏁 Schlussfrage» ✅ OK / ❌ Nicht OK / ✏️ Ergänzen;
   - die Antworten gehen als Nachricht an Claude zurück; Karte bleibt im Verlauf sichtbar (beantwortet = grau).
   - Die Regeln auch in die Anweisungen des Chat-Claude schreiben (Ankündigen, Los, Schlussfrage, «Wer»-Frage).
3. Web zuerst (Handy 390 × 844 und PC); Fenster: soweit es einen Chat hat, gleich oder Hinweis. Texte in 5 Sprachen, Anleitung ergänzen.
4. Nichts entfernen. Keine Versionsnummer, nicht signieren. Jeden Befehl einzeln, ohne cd/&&/;/|/Here-Docs. Keine Schlüssel in Notiz/Commit.

## Wie testen

- Im echten Chat auf diesem Pi: Video aus Rucksack › Videos › Gus zeigen, Galerie der letzten Alarm-Fotos, ein Fragebogen mit 2 Runden + Schlussfrage.
- `python3 werkzeuge/bauen.py --pruefen`, `python3 werkzeuge/ci_lauf.py --pruefen`
- Neuer Browser-Test (Pfade ausserhalb abgelehnt, Nicht-Admin bekommt nichts, Karte → Antwort kommt an); Zeile in werkzeuge/ci_tests.txt.
- Ergebnis in `notiz.md` mit «**Ergebnis:** fertig» oder «teilweise».

## Ergebnis (MoveEye)

- fertig · Einsendung `einsendung/2026-12-07_auftrag-2026-12-07_chat-bilder-fragen` · Kosten $10.2664 · 07.12.2026 22:52
