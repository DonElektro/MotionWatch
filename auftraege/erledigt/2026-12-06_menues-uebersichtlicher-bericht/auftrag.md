# Auftrag: Menüs übersichtlicher – Bericht (nichts ändern)

- **Von:** Koordinator (Claude), freigegeben von Elektro
- **Budget USD:** 3.00
- **Dateien:** nur lesen – LANDKARTE.md zuerst, dann gezielt: `SECTIONS`, `TOGGLES` / `SLIDERS` / `TEXTS`, `GROUPS` (JS),
  `TK_GROUPS`, `_build_section`, Mehr-Übersicht; Simulator: `simulator3d/scripts/mehr.gd` und Einstellungs-Menü;
  `simulator3d/ui_gemeinsam.json`. Einzige neue Datei: `berichte/menues_uebersichtlicher_2026-12-06.md`.

## Was

Der Besitzer findet manche Menüabschnitte zu lang und überladen. Ziel: übersichtlicher, Menüs nicht überladen.
Klappbare **Gruppen** gibt es schon («Alle zuklappen · Nur Gruppen · Alle aufklappen») – hier geht es um das, was
**innerhalb** einer Gruppe / Karte zu lang ist. Bitte Web, Desktop-Fenster und Simulator durchgehen.

Bericht, **kurz** (höchstens ca. 1.5 Seiten), Deutsch (Schweiz, ss):
1. Tabelle «Abschnitt | Anzahl Einträge (Einfach / Experte) | Problem | Vorschlag» – die längsten zuerst.
   Vorschläge aus diesen vier Wegen (gern kombiniert):
   a) klappbare Unterabschnitte innerhalb einer Gruppe (z. B. «Erweitert ▸»),
   b) selten Gebrauchtes nach «Experte» (Einfach-Ansicht kürzer),
   c) lange Gruppen in zwei kleinere Gruppen / Karten teilen,
   d) Doppeltes zusammenlegen.
2. Ein Vorschlag für eine Faustregel (z. B. «höchstens N Einträge pro Abschnitt in Einfach»).
3. Was das für das gleiche Aussehen MoveEye ↔ Simulator heisst (Regel in CLAUDE.md), und ob das Schema
   (`SECTIONS` / `ui_gemeinsam.json`) dafür ein neues Feld braucht (z. B. Unterabschnitt / «erweitert»).
4. Passt zu den Berichten «Menü» (06.12.) und «Einstellungen zentral» (falls schon eingesandt)? Konflikte nennen.
5. Grobe Schätzung des Umbaus (klein / mittel / gross) für Web, Fenster, Simulator getrennt.

**Nichts im Programm ändern.** Nur der Bericht.

## Wie testen

Keine Tests nötig. Im Bericht kurz nennen, welche Stellen im Code angeschaut wurden.

## Ergebnis (MoveEye)

- fertig · Einsendung `einsendung/2026-12-06_auftrag-2026-12-06_menues-uebersichtlicher-bericht` · Kosten $1.0276 · 06.12.2026 17:11
