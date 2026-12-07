# Bericht Auftrag 2026-12-07_menue-fenster-b (Menü-Umbau Teil 3 von 4: Pi-Fenster gleich wie Web)

Fertig. Das Fenster zeigt unter «Einstellungen» dieselben 10 Gruppen, dieselbe Reihenfolge, dieselben Namen und Zeilen wie die Web-Seite.
Die Unterabschnitte «Name ▸» kommen aus derselben Quelle. Tests ohne Browser sind grün (ausser zwei Fehlern, die es schon vorher gab).

## Geändert
- **Start:** `einsendung_holen.py 2026-12-07_menue-web-1` und `… menue-web-2-b` → beide Exit 0, Stand übernommen. `hinweise.md` und die
  Berichte von Teil 1 und 2 habe ich aus den Einsende-Zweigen gelesen (im Arbeitsordner lagen sie nicht).
- **Wichtiger Entscheid (bitte prüfen):** `TK_GROUPS` behält die alten IDs und Namen (alarm … sys, dev). Sonst wird die Prüfung 639p rot:
  Sie verlangt gleiche IDs in Web-`GROUPS` (530), `TK_GROUPS` und `ui_gemeinsam.json` «groups». Die Web-Teile durfte ich nicht ändern.
  Auch viele Teile hängen ihre Abschnitte über diese IDs an. Das Web macht es gleich: `GROUPS` bleibt alt, sichtbar ist der Mehr-Stil
  (MS_PAGES). Das Fenster zeigt deshalb jetzt die Liste `einstellungen` aus `ui_gemeinsam.json`. Das ist dieselbe Quelle, es gibt keine zweite Liste.
- **Neu `quelle/639zzzzzzzzzz_menue_fenster.py`:**
  - `mf_groups()`: Diese Funktion macht die Gruppen des Reiters «Einstellungen» aus `ui_gemeinsam.json` «einstellungen»:
    - `sec:` ist ein Abschnitt, `grp:` alle Abschnitte einer TK-Gruppe, `~grp:` der Rest einer TK-Gruppe.
    - Web-Karten zeigen auf den passenden Fenster-Teil (zum Beispiel source → Videoquelle, system → «System», #wt-card → Gehtest, g2:setup → Einrichtung).
    - Was keine Zeile hat, kommt in die letzte Gruppe, wie bisher.
    - Die Reiter «Schutz» und «Simulator» sind unverändert.
  - Die Zeilentitel kommen wie im Web aus MS_PAGES, zum Beispiel «Kopf / Automatik / Sicherheit» und «Passwort & Benutzer».
  - **Fragen & Assistenten / Homepage:** Die Karten Blinki, Blinki steuern, Claude, Cloud & Modell und Homepage gibt es jetzt auch im Fenster.
    - Sie benutzen dieselben Setzer wie `/api/zentral` (`mz_set`, also die Prüfungen der Teile).
    - Schalter, Auswahl, Zahl und Text sind direkt einstellbar.
    - Der Cloud-Schlüssel geht nur hinein: Das Feld bleibt leer, daneben steht «(gesetzt)».
    - Die Unterabschnitte «Dateien & Internet», «Werkzeuge» und «Kosten» sind auch da.
    - Einfach / Experte wie im Web: Karten und Einträge, die das Web in «Einfach» nicht zeigt, fehlen auch im Fenster. Dafür steht dort der Hinweis «Weitere Einstellungen in «Experte»».
    - Im Bedienermodus steht nur «nur der Administrator» da.
    - Was nur im Web geht (Preisliste, «dieser Browser», Rechte-Tabelle, Seiten) hat Knöpfe «🌐 … ›». Diese Links stehen in `MZ_CARDS`.
    - Blinki hat zusätzlich «💬 Blinki fragen …», das öffnet das Fenster `_blinki_win`.
  - **Darstellung & Sprache:** eine Zeile «Farben, Sprache, Symbole» mit Hell/Dunkel, Sprache, Symbole farbig/schlicht und einem Link zu «Unterseiten» (gibt es nur im Web).
  - **Web-eigene Zeilen** («Kameras», «Protokoll», «Apple Home»): eine Seite mit «🌐 Im Browser öffnen».
  - **Blinki-Fenster** (`_blinki_win`): neuer Knopf «⚙ Einstellungen» unten. Er öffnet die Zeile Blinki in den Einstellungen.
  - **KI-Modell / Tierart:** `TK_AI_MODEL_KEYS` und `TK_SPECIES_KEYS` kommen jetzt aus «subs» (aimodel / species).
  - **Anleitung:** eine Zeile «Pi-Fenster» im Kapitel «Einstellungen: alles an einem Ort», in 5 Sprachen. Neue Texte stehen in `_HX_MF` in 5 Sprachen.
  - Neuer Selbsttest `mf_selftest`. Er prüft:
    - Gruppen und Namen gleich wie «einstellungen» (5 Sprachen)
    - jeder Abschnitt hat eine Zeile, keine Zeile doppelt
    - Kopf in 3 Zeilen
    - Fragen & Assistenten
    - Unterabschnitte
    - Anleitung
- **`639c_menu_struktur.py`:**
  - **Kopf in 3 Teilen:** Automatik und Sicherheit stehen jetzt als eigene Abschnitte in der TK-Gruppe camera. `TK_MENU_MERGE = {}` (die Funktion `_menu_tk_sub` bleibt). `TK_INSIDE` enthält nur noch Messages / SMS.
    - Nebenbei behoben: Im Zeilen-Fenster (Mehr-Stil) waren diese zwei Abschnitte vorher gar nicht erreichbar.
  - **Unterabschnitte «Name ▸»:** neue Funktionen `tk_subs`, `tk_sub_of`, `tk_sub_name`, `tk_sub_keys`, `_menu_tk_subs`, `_menu_tk_keys`.
    - Die Quelle ist `MENU_SUB`. Ohne ZIP gilt dieselbe Regel direkt aus `ui_gemeinsam.json` «subs».
    - Reihenfolge, Namen in 5 Sprachen und «x» = nur Experte sind gleich wie im Web.
    - Die Feineinstellungen enthalten die Einträge der Unterabschnitte nicht mehr.
    - Push (571a, eigene Karten) habe ich ausgelassen.
  - `_menu_tk_fold(…, raw=False)`: Mit raw ist der Titel schon übersetzt (Namen aus der JSON-Datei).
- **`570_fenster.py`:**
  - In `_build_sidebar` gibt es einen Haken `self._tk_groups_view(tab, groups)`.
  - Der Kasten «KI-Modell» ist jetzt ein Unterabschnitt «KI-Modell ▸» (`_menu_tk_fold`, Name aus «subs»). Die alte Form bleibt als Rückfall.
- **`593_fenster_aufraeumen.py`:** «Tierart» ist jetzt ein Unterabschnitt «Tierart ▸».
- **`639zzzg_mehr_stil.py`, nur der Fenster-Teil:** neu `TK_ROW_TITLES`, `TK_ROW_WORDS` und `ms_tk_title()`. Damit tragen die Zeilen den Web-Titel, und die 🔍-Suche findet auch die Einträge der Karten.
- **`639zzzzzzzzz_menue_zentral.py`:** nur der Kommentar bei `TK_MENU_MERGE`.
- Neu gebaut, ohne neue Nummer: `webcam_bewegung_4_44_2.py`, `moveeye_daten_4_44_2.zip`, `LANDKARTE.md`.
- **Hilfsskripte im Auftragsordner** (lesen nur):
  - `inspekt.py`
  - `fenster_probe.py`: Fenster mit Ersatz-tkinter, jede Zeile in Einfach und Experte.
  - `selbsttest_kurz.py`

## Tests
- `bauen.py --pruefen`: ok, noch 209 KiB Platz bis zur Warnung.
- `ci_lauf.py --pruefen`: OK (152 Tests).
- `menue_gruppen_test.py`: GRÜN mit 5 Warnungen, gleich wie vorher (Faustregel).
- `menue_faustregel_test.py`: GRÜN mit 8 Warnungen, gleich wie vorher.
- `--self-test .`: 188 ✓, 2 ✗. Beide Fehler gab es schon vorher:
  - Signaturen: der Bau ist nicht signiert.
  - Startbilder 639zzzzf: hängt am Sim-Paket im Datenordner.
  - Grün sind unter anderem 639p (gleiche IDs Web / Fenster / ui_gemeinsam), 639c, 639zzzzzzzzz und der neue 639zzzzzzzzzz.
- **Fenster mit Ersatz-tkinter** (`fenster_probe.py`, Muster aus lupe_test / mehrstil_test):
  - Alle Zeilen in Einfach (65) und Experte (69) gebaut.
  - Die Unterabschnitte erscheinen, zum Beispiel Status-LED «Farben / Signale / Kanäle & Anschluss», Akku «Laden & Kälte / USV», Claude «Dateien & Internet / Werkzeuge», KI «KI-Modell / Tierart».
  - Fehler gab es nur bei Relais, WLAN und Updates. Sie kommen vom Ersatz-Fenster (fehlendes `watch.ai`, Combobox) und haben mit diesem Umbau nichts zu tun.
- **Nicht getestet:**
  - Ein echtes Fenster unter Xvfb: Ich konnte nicht prüfen, ob Xvfb da ist (`ls /usr/bin` ausserhalb des Ordners wurde abgelehnt).
  - Die Klicks selbst: Speichern über `mz_set` aus dem Fenster, der Knopf «⚙ Einstellungen» im Blinki-Fenster, das Springen zur Zeile.
  - Der Start ohne ZIP (sollte gehen: alles mit `globals().get`).
  - Browser-Tests (`mehrstil_test`, `favoriten_test`, `leiste_test`, `led_blinksprache_test`): Sie laufen auf GitHub.
- Hinweis: Beim Laden des Programms für die Tests hat libcamera die Kameras kurz angesprochen. Das meldete «busy», weil MoveEye läuft. Schaden ist keiner entstanden.

## Offen / Fragen
1. **TK_GROUPS:** Ist es gut so, dass die IDs der Fenster-Gruppen innen alt bleiben und nur die sichtbaren Gruppen neu sind (siehe oben)? Ganz umstellen
   geht nur, wenn Web-`GROUPS` (530), `ui_gemeinsam.json` «groups» und der Simulator mitziehen. Das wäre ein eigener Auftrag, zum Beispiel Teil 4.
2. **Abschreckung:** In «subs» gibt es keinen Unterabschnitt dafür. Die Tabelle 4 Klassen × Reaktion / Klang bleibt wie bisher (Reiter «Schutz», der laut Besitzer
   bleibt, wie er ist). Soll es einen Unterabschnitt geben? Dann zuerst in `ui_gemeinsam.json` «subs» eintragen.
3. **Push im Fenster (571a):** Die Push-Karten des Fensters haben noch keine Unterabschnitte je Dienst (ntfy / Telegram …). Ich habe sie bewusst ausgelassen (Schutz-Reiter, eigene Karten).
4. **Cloud-Schlüssel im Fenster:** Man kann ihn eingeben, so wie die anderen geheimen Felder des Fensters. Er wird nie angezeigt. Ist das gewollt, oder nur im Browser?
5. **«Einfach»:** Im Fenster zeigen die Unterabschnitte in «Einfach» alle ihre Einträge (zugeklappt), ausser «x» = nur Experte. Das Web macht es gleich.
   Bei KI-Modell und Tierart bleibt es wie vorher (Tierart nur in «Experte»).
6. Faustregel-Warnungen (Kamera & Kopf 13 Zeilen, Erkennung 15 …) gelten jetzt auch für das Fenster, weil es dieselben Zeilen hat.
7. **Nicht committet:** Die git-Identität fehlt, wie schon in Teil 1 und 2. Ich setze sie nicht selbst. Alle Änderungen sind gestaged (`git add`).
8. Hilfsskripte im Auftragsordner (`inspekt.py`, `fenster_probe.py`, `selbsttest_kurz.py`): Sie dürfen weg oder als Muster bleiben.
