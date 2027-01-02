# Übergabe MoveEye-Chat · 02.01.2027, 17:26
**Zuerst alle Regeln lesen** (`Kurzregeln.md`, `Teil_MoveEye.md`, `Anlass_Wechsel.md`; dann `LIES_MICH.md`, `REGELBLATT.md`, `CLAUDE.md`). **3 Zusammenfassungen.** Gelesen: AN 62, haupt/VON 184, freigaben moveeye-19.

## Offen
- **Freigegeben, Nr. moveeye-19: dein erster Auftrag**, noch nichts gebaut. Wortlaut und Hinweise in der Zentrale. Gehört zu sim-87. Ab dem 4. Januar gilt die Reihenfolge in `haupt/STATUS.md`.
- **Homepage** (moveeye-17, -18): FERTIG, VON 74, `wip-moveeye-homepage` 95cb2a04de. Rückfragen und Release beim Haupt-Chat.
- **Bildmessung am Pi** (AN 55, 56): zuerst nochmals messen, nichts bauen. `skripte/pi_bild_messen.py`, Fassung 2. Das veranlasst der Haupt-Chat.

## Laufendes
Keine Prüfung, kein Helfer.

## Ungeprüft
Echter Kanex, echte Servos, echtes iPhone und Safari, echter Webspace.

## Lehren
- Probe ohne Versionsnummer: `skripte/probe_hpg.sh` (Pfade anpassen), dann der betroffene Test mit `--datei`.
- Vorlauf: alles committen, `python3 werkzeuge/vorlauf.py --ziel vor-NAME`, dauert rund 50 bis 60 Min. Nur eine Gruppe rot und Ursache klar: `gh run rerun ID --failed`.
- Feste Wartezeiten in Tests (150 ms, 1,2 s) werden auf GitHub unter Last rot. Immer auf den Zustand warten.
- `anzeige_logo_test` (3× tippen) kann unter Last in die Zeitgrenze laufen, noch nicht behoben.
- `git fetch origin briefkasten` führt `origin/briefkasten` nicht nach: `git pull --rebase origin briefkasten`. Im Briefkasten nur `git add moveeye`.
- Den Haupt-Chat nicht selbst wecken (abgelehnt), Meldung über `VON.md`.
- Der Schutz darf in keiner Controller-Aktion vorkommen.

## RTFM
2 gefunden, 2 korrigiert: Helfer gestartet, bevor nach der dritten Zusammenfassung alle Regeln gelesen waren. Falsche Zahl im Termintext.
