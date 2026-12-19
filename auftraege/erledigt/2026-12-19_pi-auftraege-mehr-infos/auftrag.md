# Auftrag: Mehr Infos zu laufenden Pi-Aufträgen

- **Von:** Koordinator (Claude) im Auftrag des Besitzers, 19.12.2026
- **Budget USD:** 8.00
- **Zeitlimit Min.:** 120
- **Pausiert:** nein (Besitzer 19.12.2026 13:43: jetzt starten, Codewort)
- **Lesen erlaubt:** nein
- **Nach:** 2026-12-19_gaesteseite-nur-v2
- **Dateien:** quelle/639zzzzzzzt_pi_claude.py (Ablauf `claude -p`, Kosten, Zeitlimit), Karte «📨 Pi-Aufträge» (Einstellungen › Entwickler) und
  Seite «Entwickler-Kopie» (Teil 639zzzzzzzt_entwickler_kopie), Teil 639zzzzzzzzzzy_pi_auftraege_karte.py, Push-Themen (ntfy_topic_claude)

## Entscheide des Besitzers (wörtlich)

- «Ich hätte gerne in einem späteren Schritt mehr Informationen über die laufenden Aufträge auf dem Raspberrypie ich möchte diesen Auftrag zwar jetzt definieren, möchte ihn aber noch nicht starten, da meine Limite demnächst ausläuft»
- Vorschlag des Koordinators, vom Besitzer mit dem Codewort bestätigt (19.12.2026 13:37):
  | Info | Beispiel |
  | Was er gerade tut | «liest 639zzzh_homepage.py» (letzter Schritt von Claude Code) |
  | Kosten bisher, live | «$1.20 von $6» |
  | Restzeit | «noch 68 von 90 Min.» |
  | Geänderte Dateien | «3 Dateien» |
  | Push bei fertig / Fehler | ins Thema «Claude MoveEye» |
  Start 13:43: «Möchtest du ihn jetzt starten? … Wer: Pi-Claude (empfohlen)» → Besitzer: Codewort. Wer: Pi-Claude.

## Was

1. Bei einem laufenden Auftrag zeigen Karte «Pi-Aufträge» und Entwickler-Kopie zusätzlich: letzter Schritt (eine Zeile, z. B. Werkzeug +
   Datei, gekürzt, keine Geheimnisse), Kosten bisher / Budget, Restzeit / Zeitlimit (angehaltene Zeit zählt nicht), Anzahl geänderter Dateien.
   Aktualisierung höchstens alle 15–30 s, sparsam (Pi langsam).
2. Push bei «fertig», «Fehler / Abbruch» und «wartet auf mehr Zeit / Budget» ins Thema «Claude MoveEye» (ntfy_topic_claude), wenn es fehlt.
3. 5 Sprachen, Anleitung ergänzen. Nichts entfernen. Keine neue Version bauen (macht der Koordinator).

## Wie testen

- `python3 werkzeuge/bauen.py --pruefen`, Selbsttests der betroffenen Teile
- Am Schluss Punkt für Punkt gegen die wörtlichen Entscheide oben prüfen und Abweichungen im Bericht melden.

## Ergebnis (MoveEye)

- nicht fertig: git besetzt, fetch / Arbeitsordner fehlgeschlagen) – bisher stand das nur in der Liste. Für fertig / nicht fertig / Abbruch / Zeit / Budget / Guthaben · Einsendung `einsendung/2026-12-19_auftrag-2026-12-19_pi-auftraege-mehr-infos` · Kosten $3.6835 · 19.12.2026 14:22
