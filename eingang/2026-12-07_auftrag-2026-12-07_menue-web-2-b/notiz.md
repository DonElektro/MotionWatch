# Einsendung: auftrag-2026-12-07_menue-web-2-b

- **Was:** Ergebnis des Auftrags «Menü-Umbau Web – Teil 2 von 4 (Unterabschnitte, Push, Doppeltes, Faustregel, Anleitung)» (`auftraege/2026-12-07_menue-web-2-b/auftrag.md`), bearbeitet von Claude Code auf dem Pi
- **Grundlage:** MoveEye 4.44.2 · Entwickler-Kopie auf Commit 102a106 (07.12.2026 04:35)
- **Ergebnis:** fertig
- **Kosten:** $6.2341 (Schätzung von Claude Code) · Budget $12.00 · Dauer 33 Min. · Runden 149
- **Getestet:** siehe «Automatisch erfasst» und den Bericht von Claude Code unten
- **Wunsch an Claude:** prüfen, CI laufen lassen, nach Freigabe des Besitzers übernehmen; der Auftrag liegt danach in `auftraege/erledigt/2026-12-07_menue-web-2-b/`

## Dateien

- `.selftest.log`
- `auftraege/2026-12-07_menue-web-2-b/bericht.md`
- `auftraege/2026-12-07_menue-web-2-b/orte_nachziehen.py`
- `moveeye_start.json`
- `moveeye_start.py`
- `quelle/066_alarm_extras.py`
- `quelle/460_web_werkzeugseite.py`
- `quelle/470_web_simulatorseite.py`
- `quelle/516_web_guide2.py`
- `quelle/525_web_mehr_seite.py`
- `quelle/531a_web_push_karten.py`
- `quelle/540_web_anleitung_aufnahmen.py`
- `quelle/562_uebersetzungen_smalltv.py`
- `quelle/572_fenster_reiter.py`
- `quelle/585_fenster_guide2.py`
- `quelle/599c_fenster_led.py`
- `quelle/602_uebersetzungen_alarm.py`
- `quelle/610_anleitung_ergaenzungen.py`
- `quelle/633_uebersetzungen_guide2.py`
- `quelle/639c_menu_struktur.py`
- `quelle/639p_ui_gemeinsam.py`
- `quelle/639q_schalter.py`
- `quelle/639zb_ui_abgleich.py`
- `quelle/639zi_lade_led.py`
- `quelle/639zzc_datentausch.py`
- `quelle/639zzd_bestimmen.py`
- `quelle/639zzi_kamerawahl.py`
- `quelle/639zzp_qr_karten.py`
- `quelle/639zzy_digitaler_rucksack.py`
- `quelle/639zzzb_klar.py`
- `quelle/639zzzg_mehr_stil.py`
- `quelle/639zzzi_favoriten.py`
- `quelle/639zzzn_rucksack_netz.py`
- `quelle/639zzzt_transportmodus.py`
- `quelle/639zzzz_zeitfenster.py`
- `quelle/639zzzzk_claude_zzz_fuehrer.py`
- `quelle/639zzzzm_markier_karte.py`
- `quelle/639zzzzzzzl_lade_led_rgb.py`
- `quelle/639zzzzzzzs_statusbox.py`
- `quelle/639zzzzzzzt_entwickler_kopie.py`
- `quelle/639zzzzzzzt_pi_claude.py`
- `quelle/639zzzzzzzu_testversion.py`
- `quelle/639zzzzzzzzv_videos_holen.py`
- `quelle/639zzzzzzzzz_menue_zentral.py`
- `simulator3d/ui_gemeinsam.json`
- `werkzeuge/ci_tests.txt`
- `werkzeuge/live_tipps_test.py`
- `werkzeuge/menue_faustregel_test.py`
- `werkzeuge/menue_gruppen_test.py`
- `LANDKARTE.md` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)
- `moveeye_daten_4_44_2.zip` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)
- `webcam_bewegung_4_44_2.py` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)

## Bericht von Claude Code

Teil 2 ist umgesetzt und gebaut. Die Tests ohne Browser sind grün, ausser zwei Fehlern im Selbsttest, die es schon vor diesem Auftrag gab. Browser-Tests liefen keine. Committen ging nicht, weil auf dem Pi die git-Identität fehlt (wie in Teil 1). Alle Änderungen sind darum nur gestaged.

## Geändert
- **Start:** `einsendung_holen.py 2026-12-07_menue-web-1` endete mit Exit 0. Hinweise und Bericht von Teil 1 habe ich aus dem Einsende-Zweig gelesen.
- **1. Unterabschnitte:** Die verlangten Unterabschnitte gab es schon aus Teil 1. Neu prüft der Faustregel-Test, dass jedes Muster eine Einstellung trifft und jeder Name in 5 Sprachen da ist; beides ist ok.
  - Die normale Suche und `?setting=` öffnen den Unterabschnitt schon.
  - Neu klappt auch die 🔍-Suche im Mehr-Stil die passenden Unterabschnitte auf, wenn man eine Zeile öffnet (Teil 639zzzzzzzzz).
- **2. Push (531a):** Jeder Dienst ist ein eigener Unterabschnitt. Beim Öffnen sind nur die eingeschalteten Dienste offen. `?setting=…` oder die Suche öffnen die Karte des Dienstes.
- **3. Doppelte Werte:** Der Hauptort ist jetzt immer unter Einstellungen. An der zweiten Stelle stehen der Wert und ein Knopf «→ Einstellungen»:
  - `refscan_every`: Werkzeug Referenz-Scan (Teil 460)
  - `qrk_on`: Karten-Werkstatt (639zzp)
  - `mk_on`: Markier-Karten (639zzzzm)
  - `zf_mask_top`: Zeitfenster auf Live (639zzzz)
  - `browser_alarm`: Der Schalter ist wieder sichtbar in Push › Erweitert; die Glocke 🔔 zeigt nur noch den Zustand und den Link.
  - Entfernt habe ich nichts, was es nur einmal gab.
- **4. Neuer Test `werkzeuge/menue_faustregel_test.py`:** Er zählt mit dem echten Schema: Einfach höchstens 7 offene Einträge pro Karte, Experte höchstens 12 pro Unterabschnitt, höchstens 6 Karten pro Gruppe. Verstösse sind nur Warnungen (Exit 0). Die Zeile steht in `ci_tests.txt` in der Gruppe basis.
- **5. Texte und Anleitung:**
  - Ein Hilfsskript (`auftraege/2026-12-07_menue-web-2-b/orte_nachziehen.py`) hat 179 Stellen in 29 Teilen geändert, in allen 5 Sprachen: «System» heisst neu «System & Updates», «Kameras & Kopf» neu «Kamera & Kopf», «Stromversorgung» neu «Gerät & Akku».
  - Der englische Schlüssel, seine Verwendung und die Übersetzungen ändern sich überall gleich, damit keine Übersetzung verloren geht.
  - Von Hand: die Aufzählung der Gruppen in der Anleitung, der SmallTV unter «Anzeigen & Tasten», der Wecker unter «Licht & Ton».
  - Neues Kapitel in der Anleitung «Einstellungen: alles an einem Ort», in allen 5 Sprachen.
- Die Programmdatei, die ZIP und `LANDKARTE.md` sind neu gebaut, ohne neue Nummer.

## Tests
- `bauen.py --pruefen`, `ci_lauf.py --pruefen` (152 Tests), `landkarte_test.py` und `web_rauchtest.py`: OK.
- `menue_gruppen_test.py`: grün mit 5 Warnungen; `menue_faustregel_test.py`: grün mit 8 Warnungen.
  - Zu viele Karten pro Gruppe: Kamera & Kopf 13, Erkennung 15, System & Updates 9, Netz & Zugang 7, Schutz-Werkzeuge 8.
  - «Aufnahme» hat in «Einfach» 13 offene Einträge. Das ist seit 3.88 gewollt (dort keine «Feineinstellungen»).
  - «Simulator» hat in «Experte» 14 Einträge ohne Unterabschnitt.
- Selbsttest: alles grün ausser den zwei bekannten Fehlern. Die Signaturen fehlen, weil der Bau nicht signiert ist. Der Startbilder-Test hängt am Gerät und war schon in Teil 1 rot.
- **Nicht getestet:**
  - Das neue JavaScript lief nie: keine Browser-Tests, und weil auf dem Pi node fehlt, gab es auch keine Syntaxprüfung.
  - Nicht gelaufen sind auch die Tests zu QR-Karten, Markier-Karten, Zeitfenster und Live-Tipps. Sie suchen nicht nach den entfernten Schaltern, sollten aber auf GitHub laufen.

## Offen / Fragen
- **Zeitfenster auf Live:** Der Regler «Oben nicht beachten» wirkte direkt auf die Vorschau «Änderungen markieren». Jetzt ist er nur noch ein Link in die Einstellungen. Soll er als Ausnahme auf Live bleiben?
- **Glocke 🔔:** Seit dem 30.10. lag der Schalter für den Alarmton in allen Browsern bei der Glocke (Wunsch des Besitzers). Jetzt zeigt die Glocke nur noch den Link. Bitte bestätigen.
- **Referenz-Scan in «Einfach»:** Der Link für «Vergleichen alle …» schaltet nach kurzer Zeit auf «Experte», weil der Abschnitt in «Einfach» nur den Assistenten zeigt. So arbeiten solche Links schon heute.
- **Nicht nachgezogen,** weil Fenster und Simulator diese Namen noch benutzen:
  - «Einstellungen → Sicherheit» und «→ Entwickler»
  - `simulator3d/fehler_katalog.json`: wird beim Bauen in Teil 639u eingebettet, darum gingen Änderungen direkt in 639u verloren.
  - Gehäuse-Daten (639v): werden aus Daten gebaut, darum nicht angefasst.
- **Übergang Fenster:** Gemeinsame Texte nennen jetzt «System & Updates», «Kamera & Kopf» und «Gerät & Akku». Das Fenster zeigt seine Gruppen bis Teil 3 noch mit den alten Namen.
- **Aufräumen:** `.selftest.log` im Hauptordner (Ausgabe des Selbsttests) kann weg und gehört nicht zur Einsendung. Die Datei liegt ausserhalb von git; löschen ist mir nicht erlaubt.

Die Liste der Unterschiede Web ↔ Fenster ↔ Simulator für Teil 3 und 4 (10 Punkte) steht im Bericht. Die wichtigsten:
- Das Fenster hat noch die alten Gruppen.
- Die Unterabschnitte und die zentralen Karten (Blinki, Claude, Cloud & Modell, Homepage) gibt es nur im Web.
- Der Kopf ist im Web in 3 Karten geteilt, im Fenster noch ein Teil.
- Im Fenster ist zu prüfen, ob bei den Push-Karten auch nur die aktiven Dienste offen sind.
- Die Seite «Mehr» und der Fehler-Katalog im Simulator sind noch alt.

Den vollständigen Bericht findest du in `.auftrag_bericht.md` und `auftraege/2026-12-07_menue-web-2-b/bericht.md`.

## Automatisch erfasst (MoveEye)

- **Geändert:** 49 Dateien mitgeschickt, 3 gebaut / nicht mitgeschickt, 0 gelöscht
- **Tests gelaufen:** ja (9 Befehle)
  - `python3 werkzeuge/bauen.py`
  - `python3 werkzeuge/menue_faustregel_test.py`
  - `python3 werkzeuge/ci_lauf.py --pruefen`
  - `python3 werkzeuge/bauen.py --pruefen`
  - `python3 werkzeuge/menue_gruppen_test.py`
  - `python3 webcam_bewegung_4_44_2.py --self-test .`
  - `python3 webcam_bewegung_4_44_2.py --self-test . > .selftest.log 2>&1`
  - `python3 werkzeuge/web_rauchtest.py`
  - `python3 werkzeuge/landkarte_test.py`

_Eingesandt aus MoveEye (Aufträge an den Pi-Claude) am 07.12.2026 05:20._
