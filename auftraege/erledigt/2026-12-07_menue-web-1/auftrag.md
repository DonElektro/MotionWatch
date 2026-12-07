# Auftrag: Menü-Umbau Web – Teil 1 von 4 (Grundbau fertigstellen)

- **Von:** Koordinator (Claude), freigegeben von Elektro
- **Budget USD:** 12.00
- **Zeitlimit Min.:** 120
- **Dateien:** `quelle/639zzzzzzzzz_menue_zentral.py` (neu), `quelle/639zzzg_mehr_stil.py`, `simulator3d/ui_gemeinsam.json`,
  `quelle/525_web_mehr_seite.py`, `quelle/639zzzb_klar.py` (MORE_GROUPS), Übersetzungen, `werkzeuge/menue_gruppen_test.py`,
  `werkzeuge/ci_tests.txt`. NICHT: Desktop-Fenster (TK_GROUPS ausser neuen Abschnitten), Simulator-Skripte, Pi-Claude-Teile.

## Start (zuerst!)

**Jeden Befehl einzeln aufrufen** – ohne `cd`, `&&`, `;`, `|`, Here-Docs (sonst ohne Freigabe abgelehnt). Python so:
`python3 werkzeuge/<name>.py <argumente>`.

1. `python3 werkzeuge/einsendung_holen.py --zweig real-menue-umbau quelle/639zzzzzzzzz_menue_zentral.py quelle/639zzzg_mehr_stil.py simulator3d/ui_gemeinsam.json`
   – holt den halbfertigen Stand eines Helfers (nie gebaut, nie getestet).
2. Grundlage lesen: `auftraege/2026-12-07_menue-umbau-web-2/auftrag.md` (Entscheide 1–6, gelten alle) und
   `auftraege/2026-12-07_menue-web-1/hinweise.md` (Stand + Fallen des Helfers, Entscheide des Besitzers A–D).
3. **Bericht früh anlegen** (`auftraege/2026-12-07_menue-web-1/bericht.md`) und laufend nachführen.

## Was

1. Bauen (`python3 werkzeuge/bauen.py`), alle Fehler und Selbsttests grün machen (`--self-test` des gebauten Programms).
2. Mehr-Seite: Gruppe «Fragen & Assistenten» (Blinki fragen, Anleitung, Tipps), «Werkzeuge & Gerät», «Chatten mit Claude» bleibt
   in «Unterwegs» (Entscheide 3–4). Ideenquelle: `git show origin/einsendung/2026-12-06_auftrag-2026-12-07_menue-umbau-web-2`
   (abgebrochener Versuch; nicht blind übernehmen).
3. `werkzeuge/menue_gruppen_test.py` (jeder Menüpunkt hat eine Gruppe, keiner in «Weitere») + Zeile in `ci_tests.txt` (basis).
4. Alte Gruppen-Kennungen, Favoriten, Suche, `?setting=` müssen weiter gehen.

## Wie testen

`python3 werkzeuge/bauen.py --pruefen`, `python3 werkzeuge/ci_lauf.py --pruefen`, `python3 webcam_bewegung_*.py --self-test .`
(Signaturfehler der neu gebauten Datei ist normal), `python3 werkzeuge/menue_gruppen_test.py`. Grosse Tests laufen danach auf GitHub.

## Ergebnis (MoveEye)

- fertig · Einsendung `einsendung/2026-12-07_auftrag-2026-12-07_menue-web-1` · Kosten $0.7797 · 07.12.2026 03:33
