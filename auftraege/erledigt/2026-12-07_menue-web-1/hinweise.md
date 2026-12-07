# Hinweise zum Menü-Umbau (vom Helfer, 06.12.2026)

## Entscheide des Besitzers (Fragebogen 06.12.)
A) Menü-Umbau Web nach `auftraege/2026-12-06_menue-umbau-web-2/auftrag.md`.
B) Alles zentral unter «Einstellungen»: neue Gruppe «Fragen & Assistenten» (Blinki, Blinki steuern [Experte, nur Admin], Claude-Werkzeuge
   + Sprech-Pause, Führer [aus Gerät & Hilfe], Cloud & Modell inkl. Kosten). Homepage (hp_*, hs_*) → System & Updates › Homepage.
   Morse & Funk-Vorgaben → «Morse & Funk». Radio-Lautstärke → Lautsprecher. Funnel-Höchstdauer → Netz & Zugang › Fernzugriff.
   Sektion «Simulator» ZUSÄTZLICH unter Einstellungen. Schutz-Reiter bleibt wie er ist. Am alten Ort Link «⚙ Einstellungen».
   Geheimnisse nie ins Schema / /api/state (USER_SETTINGS_DENY). Doppelte Werte (refscan_every, qrk_on, mk_on, zf_mask_top,
   browser_alarm): ein Hauptort, sonst «→ …». Nichts entfernen, was es nur einmal gibt.
C) Faustregel: Einfach ≤ 7 offene Einträge pro Karte, Experte ≤ 12 pro Unterabschnitt, ≤ 6 Karten pro Gruppe; Test meldet gelb.
D) Unterabschnitte «Name ▸» über ein Feld (MENU_SUB + Block `subs` in ui_gemeinsam.json). Kopf in 3 Karten (Kopf / Automatik /
   Sicherheit). Neue Gruppe «Anzeigen & Tasten» (Status-LED, Lade-LED, Display, Tasten). Push: je Dienst ein Unterabschnitt, nur
   aktive offen. Aufnahme/Scharf stellen ohne Feineinstellungen (3.88).

## Stand des Helfers (WIP-Commit 65235e76 auf real-menue-umbau, nie gebaut)
- Neuer Teil `639zzzzzzzzz_menue_zentral.py`: btn_* → «Buttons», fuehrer_* → «Guide»; Morse → «Morse & radio», radio_volume →
  Lautsprecher, game_funnel_hours → «Remote access», nacht_auto_* → «Simulator»; neue Abschnitte in TK_GROUPS;
  SECTIONS_ON_SIM_PAGE leer. Web-GROUPS: Kopf in 3 Karten. `/api/zentral` (nur Admin) ruft vorhandene Setzer (blinki_set,
  bks_set_texts, ck_set, hp_action, CCF_SET); Code als `MZ_PY` in der ZIP. `MZ_JS` hängt an mnMark/mnFold (Unterabschnitte,
  Karten unter grp:zentral). `MZ_LINK_JS` = Link «⚙ Einstellungen» auf alten Seiten.
- `639zzzg` MS_PAGES: Gruppen «Anzeigen & Tasten», «Fragen & Assistenten», «System & Updates»; «→» für Aufnahme, Gehtest, Zonen,
  Kameras, Protokoll; Zeilen für Markier-Karten, Lade-LED, Apple Home; target() findet Ein-Karten-Gruppen über data-main.
  ui_gemeinsam.json: Blöcke `subs` (28) und `einstellungen`.

## Fallen
- Viele Teile ersetzen Zeilen von `GROUPS` per Text mit festen Ankern: `_LED_GROUP_NEW` und Titel «Status LED & buttons» müssen
  im Text bleiben (Selbsttests 599c, 639zzl). Titel nur über die Zeilen-Überschrift in MS_PAGES ändern, nicht GROUPS.
- 639p verlangt gleiche Gruppen-IDs/Namen in GROUPS, TK_GROUPS, ui_gemeinsam.json → neue sichtbare Gruppen nur in MS_PAGES.
- 639c menu_selftest: jede Sektion in TK_GROUPS und als `sec: "X"` in WEB_PAGE.
- «Entwickler-Kopie» / «Videos von GitHub» hängen sich selbst hinter «Gerät & Hilfe» an (639zzzzzzzt nicht anfassen).
- Hauptdatei: Luft ~240 KiB, Test rot unter 150 KiB → grosse Texte als Literal auf oberster Ebene (ZIP).
- Erwartete Faustregel-Warnungen: Kamera & Kopf 13 Karten, Erkennung 15, System & Updates 7–9, Netz & Zugang 7, Aufnahme 13.
