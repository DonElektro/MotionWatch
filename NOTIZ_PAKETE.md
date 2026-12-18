# NOTIZ_PAKETE – Zwischenstand Helfer «📦 Pakete» (vor dem Release entfernen)

Auftrag: Einstellungen › 📦 Pakete (nur Admin), zentrale Liste aller optionalen Pakete, «Alle laden» / «Ausgewählte laden»,
Platzprüfung, Pause bei Alarm, Hinweis nach Erst-Einrichtung, 5 Sprachen, Anleitung. Nur quelle/ + Test, KEINE neue Version
(Bündel 5.4.0 baut der Integrator). Commits mit «[skip ci]» (ohne neue Nummer wäre bauen.py --pruefen rot).

## Stand
- [x] Pakete und ihre Lade-Funktionen gesammelt (siehe unten)
- [x] Teil quelle/639zzzzzzzzzzzp_pakete_nachladen.py («nachladen» = Thema update im CI) (Register PAKETE, Warteschlange, /api/pakete, Web, Fenster, Anleitung, Texte)
- [x] Test werkzeuge/pakete_test.py + Zeile in werkzeuge/ci_tests.txt
- [ ] durchklicken.py --seiten /settings (Handy + iPad + Hülle)

## Lokal testen (ohne Nummer im Arbeitszweig)
Zweiter Arbeitsordner /home/claude/wt-pakete-bau (git worktree, detached): quelle/ + werkzeuge/ hineinkopieren, dort
`python3 werkzeuge/bauen.py --neue-version Probe --version 5.99.0` (nie committen), Tests mit `--datei webcam_bewegung_5_99_0.py`.

## Pakete (Lade-Funktion · Stand)
Karten: kq_download (Offline-Karte inkl. Topo/Relief) · kh_download (Höhendaten) · op_download(trinkwasser|draussen) · wc_download · bk_download
Stimmen: piper_download(vid) · blinki_stt_download
KI: ai_model_download (SSD, 170) · own_ai_download (195) · bio_download · blinki_download
Spiele: fs_download(gid) · fotaq_download
Weggelassen: Tierarten 180 (eigene Adresse, kein festes Paket), Videos von GitHub (kein Paket, Token, laufend)
