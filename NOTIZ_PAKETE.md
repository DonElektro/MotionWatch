# NOTIZ_PAKETE – Zwischenstand Helfer «📦 Pakete» (vor dem Release entfernen)

Auftrag: Einstellungen › 📦 Pakete (nur Admin), zentrale Liste aller optionalen Pakete, «Alle laden» / «Ausgewählte laden»,
Platzprüfung, Pause bei Alarm, Hinweis nach Erst-Einrichtung, 5 Sprachen, Anleitung. Nur quelle/ + Test, KEINE neue Version
(Bündel 5.4.0 baut der Integrator). Commits mit «[skip ci]» (ohne neue Nummer wäre bauen.py --pruefen rot).

## Stand
- [x] Pakete und ihre Lade-Funktionen gesammelt (siehe unten)
- [x] Teil quelle/639zzzzzzzzzzzp_pakete_nachladen.py («nachladen» = Thema update im CI) (Register PAKETE, Warteschlange, /api/pakete, Web, Fenster, Anleitung, Texte)
- [x] Test werkzeuge/pakete_test.py + Zeile in werkzeuge/ci_tests.txt
- [x] durchklicken.py --seiten "/settings?open=sec:Packages,/settings": nur Fund (b) in der Hülle – derselbe Fund kommt bei
      «Pi system update» auch (Eigenheit des Werkzeugs bei ?open=sec:…), nicht von Pakete; nichts «zu lang»
- [x] Selbsttest (Probe-Bau 5.99.0) OK, inkl. pk_selftest; rollen/routen/umzuege/seiten_gleich, landkarte, hauptdatei_groesse OK
- [x] pakete_test.py --browser grün (A + B, Handy + iPad, Pi-Fenster mit Ersatz-tkinter)

- [x] Entscheid Besitzer 19.12.2026 00:47: KI-Modell (170) und eigenes Modell (195) nicht vorgewählt, nie in «Alle laden»
      (nur angehakt + «Ausgewählte laden»), Hinweis «schaltet nach dem Laden die KI-Erkennung ein» in 5 Sprachen (Web, Fenster,
      Anleitung); Test angepasst, pakete_test --browser + Selbsttest grün

## Offen / nächster Schritt
- Integrator: in Bündel 5.4.0 übernehmen (nach 5.3.0), dann volles CI; NOTIZ_PAKETE.md vor dem Release löschen.
- Nicht getestet: echte Downloads auf dem Pi (nur nachgestellt), Pi-Fenster mit echtem tkinter (hier keins installiert).

## Lokal testen (ohne Nummer im Arbeitszweig)
Zweiter Arbeitsordner /home/claude/wt-pakete-bau (git worktree, detached): quelle/ + werkzeuge/ hineinkopieren, dort
`python3 werkzeuge/bauen.py --neue-version Probe --version 5.99.0` (nie committen), Tests mit `--datei webcam_bewegung_5_99_0.py`.

## Pakete (Lade-Funktion · Stand)
Karten: kq_download (Offline-Karte inkl. Topo/Relief) · kh_download (Höhendaten) · op_download(trinkwasser|draussen) · wc_download · bk_download
Stimmen: piper_download(vid) · blinki_stt_download
KI: ai_model_download (SSD, 170) · own_ai_download (195) · bio_download · blinki_download
Spiele: fs_download(gid) · fotaq_download
Weggelassen: Tierarten 180 (eigene Adresse, kein festes Paket), Videos von GitHub (kein Paket, Token, laufend)
