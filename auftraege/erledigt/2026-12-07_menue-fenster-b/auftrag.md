# Auftrag: Menü-Umbau – Teil 3 von 4 (Desktop-Fenster gleich wie Web)

- **Von:** Koordinator (Claude), freigegeben von Elektro
- **Nach:** 2026-12-07_menue-web-2-b
- **Budget USD:** 10.00
- **Zeitlimit Min.:** 120
- **Dateien:** `quelle/570_fenster.py`, `quelle/639c_menu_struktur.py` (TK_GROUPS, TK_MENU_MERGE, `_menu_tk_sub`, `_menu_tk_fold`),
  Fenster-Teile mit eigenen Einstellungen (Blinki `_blinki_tk_win`), Übersetzungen. NICHT: Web-Teile (nur lesen), Simulator.

## Start (zuerst!)

**Jeden Befehl einzeln aufrufen** – ohne `cd`, `&&`, `;`, `|`, Here-Docs (sonst ohne Freigabe abgelehnt). Python so:
`python3 werkzeuge/<name>.py <argumente>`.

1. `python3 werkzeuge/einsendung_holen.py 2026-12-07_menue-web-1` und danach `python3 werkzeuge/einsendung_holen.py 2026-12-07_menue-web-2-b`.
   **Exit 1 bei einem davon → sofort aufhören**, nur berichten.
2. Lesen: `auftraege/2026-12-07_menue-web-1/hinweise.md`, die Berichte von Teil 1 und 2 (Liste der Unterschiede).
3. Bericht früh anlegen (`auftraege/2026-12-07_menue-fenster-b/bericht.md`).

## Was

Regel CLAUDE.md «gleiches Aussehen / gleiche Menüstruktur»: das Fenster bekommt dieselben Gruppen, Reihenfolge, Namen, Karten und
Unterabschnitte wie das Web – aus derselben Quelle (MENU_SUB / `subs` in ui_gemeinsam.json), keine zweite Liste.
- TK_GROUPS auf die Web-Gruppen (System & Updates, Anzeigen & Tasten, Fragen & Assistenten …), Kopf in 3 Karten.
- Unterabschnitte «▸» über `_menu_tk_fold`; die Sonderfälle (KI-Modell, Tierart, Abschreckung) auf das gemeinsame Feld umstellen.
- «Fragen & Assistenten» im Fenster: die Blinki-/Claude-/Führer-Einstellungen, die es im Fenster gibt oder einfach geben kann; wo
  nur das Web geht (z. B. Blinki steuern), ein Knopf «Im Browser öffnen» wie bisher bei Claude.
- 639p-Prüfung (gleiche IDs Web/Fenster/ui_gemeinsam) grün halten.

## Wie testen

`bauen.py --pruefen`, `ci_lauf.py --pruefen`, Selbsttest, `menue_gruppen_test.py`, `menue_faustregel_test.py`; Fenster wenn möglich
mit Xvfb kurz öffnen (sonst im Bericht sagen). Bildschirmtests laufen danach auf GitHub.

## Ergebnis (MoveEye)

- fertig · Einsendung `einsendung/2026-12-07_auftrag-2026-12-07_menue-fenster-b` · Kosten $5.9801 · 07.12.2026 06:00
