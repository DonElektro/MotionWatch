# Auftrag: Gästeseite nur noch Version 2 – auch auf der Homepage; Abstimmung ausbauen

- **Von:** Koordinator (Claude) im Auftrag des Besitzers, 19.12.2026 (Absender korrigiert 13:15)
- **Budget USD:** 10.00
- **Zeitlimit Min.:** 150
- **Pausiert:** nein
- **Lesen erlaubt:** nein
- **Nach:** 2026-12-19_homepage-entwickler
- **Dateien:** quelle/620_daten_produktseite.py (`info_ver()`, `info_html(ver)`, CFG `info_standard`), quelle/620a_daten_produktseite_v2.py,
  quelle/639zzzzea_produktseite_abstimmung.py (Umschalter v1/v2, Abstimmung, /info/vote, /api/info_versionen, Karte in Werkzeuge),
  quelle/639zzzh_homepage.py (`hp_info_page()` nimmt heute fest `INFO_HTML_GZ` = Version 1), Gruppe Entwickler (Einstellungen), Anleitung

## Entscheide des Besitzers (wörtlich)

- «Ich habe gesehen, dass auf der Homepage nicht die aktuelle Besucherseite verlinkt ist.»
- «Ich möchte die Auswahl zwischen Version 1 und Version 2 nicht mehr. Ich möchte nur noch die Version 2 laufen haben die Version eins aber nicht löschen. Ich möchte darauf zurückgreifen können. Sie soll aber nicht mehr zur Auswahl stehen das selbe auf der Homepage sie soll den gleichen Stand haben.»
- Version 1 zurückholen: «Schalter im Entwickler (Recommended)» – Vorschlag dazu war: «Besucherseite: Version 1 verwenden», ab Werk aus; gilt für /info/ und Homepage
- Abstimmung «Welche Version gefällt dir besser?» und Ergebnisse: «Ausbauen, brauch ich nicht mehr…»
- Wer: «Pi-Claude in MoveEye» · Schlussfrage: «✅ OK»

## Was

1. /info/ zeigt nur noch **eine** Seite: Version 2. Kein Umschalter v1/v2 mehr für Gäste, «?v=1» / «?v=2» wirken nicht mehr
   (führen auf die gültige Seite).
2. **Version 1 bleibt im Code** (Teil 620 nicht löschen). Neuer Schalter in Einstellungen › … › **Entwickler**:
   «Besucherseite: Version 1 verwenden» (ab Werk aus, nur Admin, 5 Sprachen). An = /info/ UND Homepage zeigen Version 1.
   Den bestehenden CFG `info_standard` dafür weiterverwenden (2 = aus, 1 = an), keine zweite Einstellung.
3. **Homepage = gleicher Stand wie /info/:** `hp_info_page()` lädt die Seite, die /info/ gerade zeigt (`info_html(info_ver())`
   bzw. gleichwertig), mit denselben INFO_FILTERS (Sprachen der v2), aber ohne Geräteteile – wie heute bei v1: keine eigenen
   Kamerabilder, keine Kontaktadresse, kein Senden an /info/ask, «✕» versteckt. Prüfen, dass auf dem Webspace nichts auf
   MoveEye-Adressen zeigt, die es dort nicht gibt.
4. **Abstimmung ganz ausbauen:** Abstimmung, Kommentare, Route /info/vote, /api/info_versionen, die Teile «Gästeseite: zwei Versionen»,
   «📊 Abstimmung», «💬 Kommentare» der Karte in Werkzeuge › Infoseite für Gäste. Der Rest der Karte (z. B. «✉ Fragen von der Seite»,
   «🔗 Seite öffnen») bleibt. Gespeicherte Abstimmungsdaten auf dem Pi NICHT löschen (Datei bleibt liegen, wird nur nicht mehr gelesen).
5. Anleitung und Texte nachziehen (5 Sprachen). Tests, die Abstimmung / Umschalter verlangen, anpassen statt löschen, wo möglich.
6. Keine neue Version bauen (macht der Koordinator beim Bündeln).

## Wie testen

- `python3 werkzeuge/bauen.py --pruefen`
- Selbsttests der betroffenen Teile (`homepage_selftest`, Selbsttest von 639zzzzea bzw. Nachfolger), `werkzeuge/homepage_test.py`,
  `werkzeuge/hp_nur_text_test.py`
- `python3 werkzeuge/durchklicken.py --seiten /info/,/tools --geraete handy` (falls Browser-Tests eingerichtet)
- Am Schluss Punkt für Punkt gegen die wörtlichen Entscheide oben prüfen und Abweichungen im Bericht melden.

## Ergebnis (MoveEye)

- fertig · Einsendung `einsendung/2026-12-19_auftrag-2026-12-19_gaesteseite-nur-v2` · Kosten $8.3590 · 19.12.2026 14:01
