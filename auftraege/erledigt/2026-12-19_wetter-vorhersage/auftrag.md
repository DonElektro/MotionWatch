# Auftrag: Wetterkarten mit Vorhersage – Zeitleiste über «jetzt» hinaus (Variante A)

- **Von:** Koordinator (Claude) im Auftrag des Besitzers, 19.12.2026
- **Budget USD:** 10.00
- **Zeitlimit Min.:** 120
- **Pausiert:** nein
- **Lesen erlaubt:** nein
- **Nach:** –
- **Dateien:** quelle/639zzzzzzzzzzw_wetter.py (Seite /wetter, Open-Meteo-Abfrage, Zeitleiste, Karten Regenradar / Temperatur / Satellit / Wind / Vorhersage), Anleitung, Texte 5 Sprachen, Test der Wetterseite (werkzeuge/…wetter…_test.py)

## Entscheide des Besitzers (wörtlich)

- «Beim Wetter kann ich momentan nur in die Vergangenheit blättern. Ich möchte auch einen vorhersage Bereich, wo mir angezeigt wird, wie die einzelnen Bereiche in der Zukunft aussehen werden. Eine Voraussage quasi.»
- Auf die Beschreibung des Koordinators («Die Zeitleiste soll nicht bei «jetzt» aufhören, sondern in die Zukunft weiterlaufen: Regen, Temperatur, Wind und Wolken siehst du auf der Karte so, wie sie in einigen Stunden oder Tagen voraussichtlich aussehen.»): «Ja, genau so»
- Skizze gewählt: «A» = ein Schieber durch die Zeit: links Vergangenheit (blau), weisser Strich = jetzt, rechts Vorhersage (orange); Abzeichen «Vorhersage» oben rechts auf der Karte, solange ein Zukunftsbild gezeigt wird; Zeit unten links (z. B. «So. 03:00»); Knöpfe «2 Std.» / «24 Std.» / «3 Tage» (Spanne nach vorne; die Vergangenheit bleibt wie heute)
- Wer: «Pi so sei es» (Pi-Claude)

## Was

1. Zeitleiste jeder Karte geht über «jetzt» hinaus (Variante A wie oben). Vergangenheit bleibt unverändert (Radar-Bilder, Vorschaubilder).
2. Daten der Zukunft aus **Open-Meteo** (schon im Teil verwendet, nicht kommerziell, CC BY 4.0, Nennung bleibt):
   - Regen: Niederschlag des Modells als durchsichtige Farbschicht (gleiche Farbskala wie das Radar, wo sinnvoll), stündlich, bis 3 Tage.
     Hinweis klein unter der Karte im Vorhersage-Teil: «Vorhersage aus dem Wettermodell – gröber als das Radar».
     (Das Radar-Nowcast von RainViewer gibt es seit 1.1.2026 nicht mehr gratis – nicht verwenden.)
   - Temperatur und Wind: wie die heutigen Karten, aber für die künftigen Stunden (bis 3 Tage über die Knöpfe).
   - Satellit: Zukunft nur als «Wolkendecke» aus dem Modell (cloud_cover), deutlich so beschriftet.
   - Raster: so grob wie nötig für Handy/Pi (z. B. ein Gitter über dem sichtbaren Ausschnitt, gleiche Methode wie heute bei Wind/Temperatur), sparsam
     abfragen (einmal pro Stunde, zwischenspeichern), offline: letzte gespeicherte Vorhersage mit Hinweis «offline».
3. Abspielen (▶) läuft von der Vergangenheit über «jetzt» in die Vorhersage. Ausserhalb der Schweiz / ohne Kartenpaket wie heute.
4. Nichts entfernen. Warnungen (Regen kommt näher usw.) unverändert lassen. 5 Sprachen, Anleitung ergänzen, × und Hülle wie bisher.
5. Keine neue Version bauen (macht der Koordinator).

## Wie testen

- Probe-Bau (`werkzeuge/probebau.py`), Selbsttest des Teils 639zzzzzzzzzzw, bestehende Wetter-Tests (ohne Netz: Open-Meteo-Antwort nachstellen).
- Neue Prüfungen: Zeitleiste hat Vergangenheit + jetzt + Zukunft, Abzeichen «Vorhersage» nur in der Zukunft, Knöpfe 2 Std./24 Std./3 Tage, offline-Fall.
- Am Schluss Punkt für Punkt gegen die wörtlichen Entscheide oben prüfen und Abweichungen im Bericht melden.

## Ergebnis (MoveEye)

- fertig · Einsendung `einsendung/2026-12-19_auftrag-2026-12-19_wetter-vorhersage` · Kosten $4.5072 · 19.12.2026 16:35
