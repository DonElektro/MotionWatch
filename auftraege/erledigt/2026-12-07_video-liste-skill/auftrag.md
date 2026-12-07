# Auftrag: Video-Liste «Bereits gemacht» aus den Skill-Dateien lesen

- **Von:** Koordinator (Claude), freigegeben von Elektro
- **Budget USD:** 6.00
- **Zeitlimit Min.:** 90
- **Dateien:** `quelle/639zzzzzzzzw_video_starten.py` (Suche/Lesen der Liste, `vs_parse_list`, Selbsttest), ggf.
  `quelle/639zzzzk_claude_zzzz_video.py` (Texte), `werkzeuge/videos_holen_test.py`. NICHT: andere Teile.

**Jeden Befehl einzeln aufrufen** – ohne `cd`, `&&`, `;`, `|`, Here-Docs. Python so: `python3 werkzeuge/<name>.py <argumente>`.
Bericht früh anlegen (`auftraege/2026-12-07_video-liste-skill/bericht.md`).

## Was (Fehler, Besitzer 07.12.2026)

Im Claude-Chat und auf der Video-Seite kommt «Keine Liste «Bereits gemacht» in DonElektro/Videos gefunden». Grund: Die Liste ist
**keine eigene Datei**. Sie steht im privaten Repository Videos als Tabelle in den Skill-Dateien
`.claude/skills/gus-videos/SKILL.md` und `.claude/skills/robi-videos/SKILL.md`, Abschnitt `## Bereits gemacht (nicht wiederholen)`:

```
## Bereits gemacht (nicht wiederholen)
| Titel | Zähler | Pointe |
|---|---|---|
| What if you actually read the Terms and Conditions? | PAGES READ | Accept. |
```

(bei Robi kann die Tabelle andere Spalten haben – die erste Spalte ist der Titel; nimm sonst jede Listenzeile «- …»).
Der Workflow `video.yml` trägt neue Themen dort ein (`git add .claude/skills/*/SKILL.md`).
1. Liste pro Reihe zuerst aus `.claude/skills/<reihe>-videos/SKILL.md` lesen (Contents-API, base64), Abschnitt ab einer Überschrift,
   die «Bereits gemacht» enthält, bis zur nächsten `## `-Überschrift; Tabellenzeilen → erste Spalte (Kopf- und Trennzeile weglassen),
   sonst Listenpunkte. Reihen gus und robi (der Ordnername ist `<reihe>-videos`). Die bisherige Suche (eigene Datei) bleibt als Rückfall.
2. Ergebnis wie bisher: Liste je Reihe, auf der Seite zusammengeklappt, im Chat-Werkzeug als DATEN; «💡 3 Vorschläge» filtert dagegen.
3. Test in `videos_holen_test.py` (nachgestellte API) mit genau diesem Format (Tabelle mit Kopf/Trennzeile, zweite Reihe mit Listenpunkten,
   Abschnitt fehlt → Rückfall / klare Meldung). Selbsttest des Teils anpassen.

## Wie testen

`python3 werkzeuge/bauen.py`, `python3 werkzeuge/bauen.py --pruefen`, `python3 werkzeuge/ci_lauf.py --pruefen`,
`python3 werkzeuge/videos_holen_test.py`.

## Ergebnis (MoveEye)

- fertig · Einsendung `einsendung/2026-12-07_auftrag-2026-12-07_video-liste-skill` · Kosten $1.0751 · 07.12.2026 17:29
