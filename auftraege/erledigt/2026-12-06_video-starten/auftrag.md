# Auftrag: Video-Produktion aus MoveEye starten (Video-Seite + Claude-Werkzeug)

- **Von:** Koordinator (Claude), freigegeben von Elektro
- **Budget USD:** 12.00
- **Dateien:** `quelle/639zzzzzzzzv_videos_holen.py` (Video-Seite, Web + Fenster), Claude-Werkzeuge (`quelle/639zzzzk_claude_*`,
  z. B. neues kleines Werkzeug neben `…_steuern`), Texte de/en/fr/it/rm, Anleitung, Test `werkzeuge/videos_holen_test.py` erweitern.
  NICHT: Menü-Struktur (läuft als eigener Umbau), Pi-Claude-Teile.

## Was (Entscheide des Besitzers 06.12.2026)

1. **Video-Seite «🎬 Videos von GitHub»:** neues Feld «🎬 Neues Video» mit Reihe (Gus / Robi), Thema, Details (optional), Budget
   (Standard $2) und Knopf «▶ Erstellen». Er startet über die GitHub-REST-API den Workflow `video.yml` im Repository
   `video_fetch_repo` (`POST /repos/{repo}/actions/workflows/video.yml/dispatches`, ref = Standard-Zweig, inputs reihe, thema,
   details, budget – Namen im Workflow nachsehen, nur über die API lesen). Nur Administrator, nicht im Bedienermodus, nicht mit
   App-Schlüssel, nie während eines Alarms. Danach Hinweis «gestartet – das Video kommt in ca. 10–20 Min. in den Rucksack» und
   nach dem Start einmal früher holen (z. B. nach 15 Min. ein Abruf ausser der Reihe).
2. **Rechte:** dafür braucht der Schlüssel bei Videos «Actions: Read and write». Fehlt es (HTTP 403/404 beim Start): klare Meldung
   mit den Schritten auf GitHub (Fine-grained token → Videos → Actions: Read and write). «🔑 Zugriff prüfen» zeigt zusätzlich, ob
   Starten erlaubt ist (ohne einen Lauf zu starten, z. B. über die Berechtigungs-Kopfzeilen oder als «unbekannt, beim ersten Start»).
3. **Themen:** die Liste «Bereits gemacht» aus dem Videos-Repository lesen (Datei, die der Workflow nachführt – über die
   Contents-API suchen) und auf der Seite zusammengeklappt zeigen. Knopf «💡 3 Vorschläge» nutzt die vorhandene Cloud (wie Blinki /
   Claude-Chat, Kosten über die Kostenkontrolle) und schlägt 3 neue Themen je Reihe vor, die nicht in der Liste stehen; Tippen
   übernimmt Thema + Details ins Feld.
4. **Claude-Chat-Werkzeug** «video_starten»: Claude kann die Liste lesen, Themen vorschlagen und nach ausdrücklichem OK des
   Besitzers («So sei es» o. ä., wie bei den anderen Werkzeugen mit Rückfrage) ein Video starten. Werkzeug ab Werk an, nur Admin,
   in der Werkzeug-Liste von Claude (Einstellungen) schaltbar.
5. Der Schlüssel geht nur im Kopf «Authorization» an die GitHub-API, nie in Seiten, Protokoll oder Antworten.

## Wie testen

`python3 werkzeuge/bauen.py --pruefen`, `python3 werkzeuge/ci_lauf.py --pruefen`, `python3 werkzeuge/videos_holen_test.py`
(nachgestellte API: dispatch 204, 403 ohne Recht, Liste «Bereits gemacht»), Selbsttest. Kein echter Start auf GitHub.

## Ergebnis (MoveEye)

- nicht fertig: time limit reached · Einsendung `einsendung/2026-12-06_auftrag-2026-12-06_video-starten` · Kosten $7.4253 · 06.12.2026 22:27
