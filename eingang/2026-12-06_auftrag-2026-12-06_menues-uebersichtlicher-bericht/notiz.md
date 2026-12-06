# Einsendung: auftrag-2026-12-06_menues-uebersichtlicher-bericht

- **Was:** Ergebnis des Auftrags «Menüs übersichtlicher – Bericht (nichts ändern)» (`auftraege/2026-12-06_menues-uebersichtlicher-bericht/auftrag.md`), bearbeitet von Claude Code auf dem Pi
- **Grundlage:** MoveEye 4.43.0 · Entwickler-Kopie auf Commit ff1b819 (06.12.2026 17:02)
- **Ergebnis:** fertig
- **Kosten:** $1.0276 (Schätzung von Claude Code) · Budget $3.00 · Dauer 4 Min. · Runden 39
- **Getestet:** siehe Bericht von Claude Code unten
- **Wunsch an Claude:** prüfen, CI laufen lassen, nach Freigabe des Besitzers übernehmen; der Auftrag liegt danach in `auftraege/erledigt/2026-12-06_menues-uebersichtlicher-bericht/`

## Dateien

- `berichte/menues_uebersichtlicher_2026-12-06.md`

## Bericht von Claude Code

Der Bericht ist geschrieben. Im Programm habe ich nichts geändert.

**Wichtigster Befund:** In «Einfach» kommt alles ausser den Hauptschaltern in einen einzigen zugeklappten Block «Feineinstellungen». In «Experte» gibt es gar keine Unterteilung, dort steht alles flach untereinander. Am längsten sind (Zahlen von Hand gezählt, ±2; geht ein Abschnitt nicht in einem Wort, steht er auf Englisch wie im Code):
- **Kopf (Servos):** 57 Einträge, weil drei Abschnitte zu einer Karte zusammengelegt sind.
- **Status-LED & Tasten:** 43 Einträge.
- **Push-Nachrichten:** 37 Einträge.
- **Lade-LED:** 35 Einträge.
- **Gruppe «Licht & Ton»:** zusammen etwa 138 Einträge in 8 Karten.

**Vorschläge im Bericht:**
- **Faustregel:** in «Einfach» höchstens 7 offene Einträge pro Karte, in «Experte» höchstens 12 pro Unterabschnitt, höchstens 6 Karten pro Gruppe.
- **Neues Feld `sub` (Unterabschnitt):** pro Einstellung in `quelle/`, dazu ein Block `subs` in `ui_gemeinsam.json`. So zeigen Web, Fenster und Simulator die gleichen Unterabschnitte.
- **Aufwand:** Web mittel, Fenster mittel, Simulator klein bis mittel.

## Geändert
- Neu: `berichte/menues_uebersichtlicher_2026-12-06.md`
- Dafür habe ich den Ordner `berichte/` neu angelegt.

## Tests
- Keine Tests, wie im Auftrag verlangt.
- Die Zahlen habe ich mit grep aus `quelle/` gezählt (nur Einträge mit eigenem Schlüssel), nicht im laufenden Programm. Die Zahlen für «Einfach» habe ich von Hand gegen SIMPLE_KEYS und MENU_MAIN abgeglichen. Deshalb sind sie nur ungefähr; Einstellungen, die je nach Gerät nur manchmal erscheinen, sind nicht berücksichtigt.
- Welche Stellen im Code ich angeschaut habe, steht im Bericht unter «Angeschaut».

## Offen / Fragen
- **Menü-Bericht vom 06.12. nicht gelesen:** Er liegt nur im Zweig `einsendung/…menue-pruefen`, und git-Befehle wurden in dieser Sitzung ohne Freigabe abgelehnt. Deshalb habe ich nur gegen die Entscheide in den Aufträgen `menue-umbau-web(-2)` geprüft.
- **Bericht «Einstellungen zentral»:** In der Kopie noch nicht vorhanden. Mögliche Konflikte habe ich nur vermutet.
- **Zähl-Skript abgelehnt:** Ein genaueres Skript mit `ast` (nur lesen) durfte ich nicht ausführen. Man kann die Zählung später mit einem kleinen Test genauer machen.
- **Zum Entscheiden für Elektro:**
  - Soll «Licht & Ton» geteilt werden, also eine neue Gruppe «Anzeigen & Tasten»?
  - Soll «Kopf (Servos)» wieder in drei Unterkarten aufgeteilt werden?
  - Wie hoch sollen die Grenzen der Faustregel sein (7 / 12 / 6)?
- **Lade-LED doppelt:** Der Lade-LED-Schalter steht auch im Akku (`charge_led_on` / `charge_led_gpio`). Ob das gewollt ist, habe ich nicht geprüft.

_Eingesandt aus MoveEye (Aufträge an den Pi-Claude) am 06.12.2026 17:11._
