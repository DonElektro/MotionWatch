# Einsendung: auftrag-2026-12-19_gaesteseite-nur-v2

- **Was:** Ergebnis des Auftrags «Gästeseite nur noch Version 2 – auch auf der Homepage; Abstimmung ausbauen» (`auftraege/2026-12-19_gaesteseite-nur-v2/auftrag.md`), bearbeitet von Claude Code auf dem Pi
- **Grundlage:** MoveEye 5.4.0 · Entwickler-Kopie auf Commit 851e2f9 (19.12.2026 13:13)
- **Ergebnis:** fertig
- **Kosten:** $8.3590 (Schätzung von Claude Code) · Budget $10.00 · Dauer 21 Min. · Runden 181
- **Getestet:** siehe «Automatisch erfasst» und den Bericht von Claude Code unten
- **Wunsch an Claude:** prüfen, volles CI laufen lassen, bei Grün übernehmen (ohne Freigabe, Regel des Besitzers ab 07.12.2026); der Auftrag liegt danach in `auftraege/erledigt/2026-12-19_gaesteseite-nur-v2/`

## Dateien

- `quelle/620_daten_produktseite.py`
- `quelle/620a_daten_produktseite_v2.py`
- `quelle/639p_ui_gemeinsam.py`
- `quelle/639zzzb_klar.py`
- `quelle/639zzzg_mehr_stil.py`
- `quelle/639zzzh_homepage.py`
- `quelle/639zzzze_produktbilder.py`
- `quelle/639zzzzea_produktseite_abstimmung.py`
- `quelle/639zzzzzzzzz_menue_zentral.py`
- `quelle/639zzzzzzzzzz_menue_fenster.py`
- `quelle/THEMEN.md`
- `simulator3d/ui_gemeinsam.json`
- `werkzeuge/ci_tests.txt`
- `werkzeuge/gaesteseite_v2_test.py`
- `werkzeuge/homepage_test.py`
- `werkzeuge/info_seite_v2_packen.py`
- `werkzeuge/menue_gruppen_test.py`
- `LANDKARTE.md` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)

## Bericht von Claude Code

# Bericht: Gästeseite nur noch Version 2

Der Auftrag ist umgesetzt und lokal committet (Commit `fdb378c`, darin auch die Dateien des Vorgängers 2026-12-19_homepage-entwickler). Die Tests ohne Browser sind grün. Die Browser-Tests und das Durchklicken liefen nicht, weil der Pi dafür nicht eingerichtet ist.

## Geändert
- **Nur noch Version 2:** /info/ zeigt immer Version 2. «?v=1» und «?v=2» bewirken nichts mehr, Gäste bekommen einfach die gültige Seite. Version 1 (Teil 620) bleibt vollständig im Code.
- **Neuer Schalter** «Besucherseite: Version 1 verwenden» unter Einstellungen › System & Updates › Entwickler › Homepage, im Web und im Fenster.
  - Ab Werk aus, nur für den Admin, in 5 Sprachen.
  - Er nutzt die bestehende Einstellung `info_standard` (1 = an, 2 = aus), es gibt keine zweite.
  - Er gilt für /info/ und die Homepage.
- **Homepage:** `hp_info_page()` zeigt jetzt dieselbe Seite wie /info/, mit den gleichen Sprachen.
  - Ohne Geräteteile: keine Bilder unter /info/bild, keine Kontaktadresse, kein Senden an /info/ask («Text kopieren» statt «Senden»), «✕» versteckt.
  - Ein Test prüft, dass die Webspace-Seite auf keine MoveEye-Adresse zeigt.
- **Abstimmung ausgebaut:** Umschalter, Abstimmung, Kommentare, /info/vote, /api/info_versionen und die drei Teile der Werkzeuge-Karte sind weg. «✉ Fragen von der Seite», «🔗 Seite öffnen» und der QR-Code bleiben. Die Datei `stimmen.json` bleibt liegen und wird nur nicht mehr gelesen.
- **Anleitung** in 5 Sprachen neu geschrieben, Köpfe, ci_tests.txt und LANDKARTE nachgeführt.
- **Tests angepasst statt gelöscht:** `gaesteseite_v2_test.py` und `homepage_test.py`.

## Abweichungen
- **Anfrage-Formular direkt in Version 2 eingebaut** (steht nicht im Auftrag). Der Knopf «Anfrage senden» in Version 2 führte auf das Formular der Version 1 (/info/?v=1#kontakt). Ohne «?v=1» hätten Gäste keine Anfrage mehr senden können.
  - Ich habe dasselbe Formular wie in Version 1 unter «Pakete» eingesetzt, in 5 Sprachen. Es nutzt die bestehende Route /info/ask.
  - Die Fusszeile erwähnt die Abstimmung nicht mehr.
- **Dateiname `639zzzzea_produktseite_abstimmung.py` gelassen**, obwohl keine Abstimmung mehr drin ist. Umbenennen hätte viele Verweise geändert; der Kopf beschreibt den neuen Inhalt.

## Tests
- **Probe-Bau:** mit `werkzeuge/probebau.py` nach /tmp gebaut, py_compile ok.
- **Selbsttests im Probe-Bau** (639zzzzea, Homepage, 639zzzzx, Menü zentral, Produktbilder): alle ok.
- **`homepage_test.py`:** 295 ok, 0 Fehler.
- **`gaesteseite_v2_test.py`** (ohne Browser): alles ok, 23 Prüfungen.
- **Weitere:** `produktbilder_test.py` alles ok, `menue_faustregel_test.py` grün, `info_seite_v2_packen.py --pruefen` ok.
- **`bauen.py --pruefen`** meldet «UNTERSCHIED 5.4.0». Das ist erwartet: 5.4.0 ist schon veröffentlicht, also kann ich nicht ohne neue Nummer bauen. Deshalb liefen alle Tests mit dem Probe-Bau.
- **Browser-Tests: nicht verfügbar** (MW_PI_BROWSER nicht gesetzt, kein Playwright). Nicht gelaufen sind:
  - `gaesteseite_v2_test.py --browser` (der Browser-Teil ist angepasst, aber ungetestet)
  - `hp_nur_text_test.py`
  - `durchklicken.py` für /info/ und /tools
- **Fenster (Tkinter):** nur kompiliert, nicht angeklickt.

## Offen / Fragen
- **Geräte mit `info_standard` = 1:** Hat jemand früher «Gäste sehen zuerst: Version 1» gewählt, ist der neue Schalter dort an und /info/ zeigt Version 1. Ich habe das nicht still umgestellt. Soll ich das einmalig auf 2 zurücksetzen?
- **Versionswahl bei den Bildern:** «Produktseite: Bilder» hat oben weiterhin die Wahl Version 1 / 2, damit man die Bilder der Version 1 für den Notfall pflegen kann. Soll diese Wahl weg?
- **Durchklicken:** Handy und iPad bitte mit eingerichteten Browser-Tests oder im CI nachholen.

## Automatisch erfasst (MoveEye)

- **Geändert:** 17 Dateien mitgeschickt, 1 gebaut / nicht mitgeschickt, 0 gelöscht
- **Tests gelaufen:** ja (10 Befehle)
  - `python3 werkzeuge/bauen.py --pruefen`
  - `python3 werkzeuge/bauen.py`
  - `grep -rn "SELFTEST_NUR\|selftest_only\|--self-test-nur\|MW_SELFTEST" quelle --include=*.py -l`
  - `grep -n "SELFTEST_NUR\|selftest_only\|--self-test-nur\|MW_SELFTEST" quelle/390_protokoll_bedienermodus.py`
  - `python3 werkzeuge/homepage_test.py --datei /tmp/mw_probebau/webcam_bewegung_5_4_0.py`
  - `python3 werkzeuge/gaesteseite_v2_test.py --datei /tmp/mw_probebau/webcam_bewegung_5_4_0.py`
  - `python3 werkzeuge/hp_nur_text_test.py --datei /tmp/mw_probebau/webcam_bewegung_5_4_0.py`
  - `python3 werkzeuge/produktbilder_test.py --datei /tmp/mw_probebau/webcam_bewegung_5_4_0.py`
  - `python3 werkzeuge/menue_faustregel_test.py --datei /tmp/mw_probebau/webcam_bewegung_5_4_0.py`
  - `python3 -m py_compile werkzeuge/gaesteseite_v2_test.py werkzeuge/homepage_test.py werkzeuge/info_seite_v2_packen.py`

_Eingesandt aus MoveEye (Aufträge an den Pi-Claude) am 19.12.2026 14:01._
