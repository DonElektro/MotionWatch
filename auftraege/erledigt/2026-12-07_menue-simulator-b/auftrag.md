# Auftrag: Menü-Umbau – Teil 4 von 4 (Simulator gleich wie MoveEye)

- **Von:** Koordinator (Claude), freigegeben von Elektro
- **Nach:** 2026-12-07_menue-fenster-b
- **Budget USD:** 6.00
- **Zeitlimit Min.:** 90
- **Dateien:** `simulator3d/scripts/main_einstellungen.gd`, `main_menues.gd`, `mehr.gd`, `simulator3d/ui_gemeinsam.json` (nur lesen
  oder ergänzen), `werkzeuge/ui_gemeinsam_test.gd`, Simulator-Texte (`sim_texte.py`). NICHT: MoveEye-Teile ausser ui_gemeinsam.json.

## Start (zuerst!)

**Jeden Befehl einzeln aufrufen** – ohne `cd`, `&&`, `;`, `|`, Here-Docs (sonst ohne Freigabe abgelehnt). Python so:
`python3 werkzeuge/<name>.py <argumente>`.

1. Nacheinander `python3 werkzeuge/einsendung_holen.py 2026-12-07_menue-web-1`, `… 2026-12-07_menue-web-2-b`,
   `… 2026-12-07_menue-fenster-b`. **Exit 1 bei einem davon → sofort aufhören**, nur berichten.
2. Lesen: `auftraege/2026-12-07_menue-web-1/hinweise.md` und die Berichte von Teil 1–3.
3. Bericht früh anlegen (`auftraege/2026-12-07_menue-simulator-b/bericht.md`).

## Was

- Wo der Simulator dieselben Einstellungen / Gruppen wie MoveEye zeigt: gleiche Namen, Reihenfolge, Unterabschnitte «▸» aus dem
  Block `subs` in ui_gemeinsam.json (statt eigener Teil-Namen).
- Hell/Dunkel/Rotlicht aus «Mehr» nach Einstellungen › System › Grafik (wie im Web unter Darstellung) – am alten Ort «→ …».
- «Updates» nur einmal (heute dreimal: Mehr, System, Entwickler) – Hauptort System, sonst «→ …». Nichts entfernen ohne Nachfrage.
- Sim-eigene Einstellungen (Spiel, Besuch, Wetter, Mover): nur Faustregel (≤ 12 pro Unterabschnitt) – wo nötig Unterabschnitte.
- KEINE neue Sim-Nummer setzen (macht der Koordinator).

## Wie testen

`python3 werkzeuge/sim_texte.py --pruefen`; Godot-Tests, wenn `godot` da ist (`godot --headless -s werkzeuge/ui_gemeinsam_test.gd`),
sonst im Bericht sagen – sie laufen danach auf GitHub.

## Ergebnis (MoveEye)

- fertig · Einsendung `einsendung/2026-12-07_auftrag-2026-12-07_menue-simulator-b` · Kosten $6.9284 · 07.12.2026 07:17
