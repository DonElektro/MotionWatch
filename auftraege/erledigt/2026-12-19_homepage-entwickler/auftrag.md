# Auftrag: «🌐 Homepage» in den Entwicklerbereich verschieben

- **Von:** Koordinator (Claude) im Auftrag des Besitzers, 19.12.2026
- **Budget USD:** 6.00
- **Zeitlimit Min.:** 90
- **Pausiert:** nein
- **Lesen erlaubt:** nein
- **Nach:** –
- **Dateien:** quelle/639zzzg_mehr_stil.py (Eintrag `z:homepage` in «Mehr»), simulator3d/ui_gemeinsam.json («einstellungen» → System & Updates: `z:homepage`, `grp:dev`), quelle/639zzzzzzzzz_menue_zentral.py, quelle/639zzzzzzzzzz_menue_fenster.py (Pi-Fenster gleich), quelle/639zzzh_homepage.py (nur falls die Einstiege dort stehen), Anleitung (Stelle, wo «Mehr → Homepage» erklärt ist)

## Entscheide des Besitzers (wörtlich)

- «Ich möchte zum einen, dass die Homepage Seite in den Entwicklerbereich geht.»
- Wohin: «Einstellungen › Entwickler (Recommended)»
- Homepage-Einstellungen (heute Einstellungen › System & Updates): «Mit in Entwickler (Recommended)»
- Wer: «Pi-Claude in MoveEye» · Schlussfrage: «✅ OK»

## Was

1. Der Eintrag «🌐 Homepage» (Mehr › Werkzeuge & Gerät) steht nicht mehr in «Mehr», sondern in der Gruppe **Entwickler**
   (Einstellungen › System & Updates › Entwickler, nur sichtbar, wenn der Entwicklerbereich an ist, nur Admin).
2. Die Homepage-Einstellungen (`z:homepage`, heute in System & Updates) ziehen ebenfalls in die Gruppe Entwickler. Eine Stelle.
3. Die Seite /homepage selbst und ihre Funktion bleiben unverändert. Nichts entfernen ausser den zwei alten Einstiegen.
4. Gleiche Menüstruktur im Pi-Fenster (Regel 10). Simulator: hat keine Homepage – nur melden, falls ui_gemeinsam.json-Tests etwas verlangen.
5. Keine neue Version bauen (macht der Koordinator beim Bündeln).

## Wie testen

- `python3 werkzeuge/bauen.py --pruefen`
- Selbsttests: `mz_selftest`, `mf_selftest`, `homepage_selftest` (über `--self-test`, wenn zu langsam: nur diese)
- `python3 werkzeuge/durchklicken.py --seiten /more,/settings --geraete handy` (falls Browser-Tests eingerichtet)
- Am Schluss Punkt für Punkt gegen die wörtlichen Entscheide oben prüfen und Abweichungen im Bericht melden.

## Ergebnis (MoveEye)

- fertig · Einsendung `einsendung/2026-12-19_auftrag-2026-12-19_homepage-entwickler` · Kosten $3.2796 · 19.12.2026 13:38
