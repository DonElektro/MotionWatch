# Bericht Auftrag 2026-12-07_menue-web-2-b (Menü-Umbau Web, Teil 2 von 4)

Teil 2 ist gebaut. Die Tests ohne Browser sind grün, ausser zwei Fehlern im Selbsttest, die es schon vorher gab. Browser-Tests liefen keine.

## Geändert
- **Start:** `einsendung_holen.py 2026-12-07_menue-web-1` endete mit Exit 0 und hat den Stand von Teil 1 übernommen. Den Inhalt von `hinweise.md` und den Bericht von Teil 1 habe ich aus dem Einsende-Zweig gelesen (`auftraege/erledigt/…`).
- **1. Unterabschnitte «Name ▸»:** Die verlangten Unterabschnitte gab es schon aus Teil 1 in `ui_gemeinsam.json` «subs» (Farben, Signale, Kanäle & Anschluss nur Experte, Laden & Kälte, USV, KI-Modell, Tierart, Ausrichtung, Schwellen, Nachführen, Grenzen & Richtung).
  - Der neue Faustregel-Test prüft: Jedes Muster trifft mindestens eine Einstellung, und jeder Name ist in 5 Sprachen da. Beides ist ok.
  - Die Suche im Kasten der Einstellungen (530) und `?setting=` (keyOpen / reveal) öffnen den Unterabschnitt schon, weil es ein `details.sub` ist.
  - **Neu (639zzzzzzzzz, MZ_JS):** Wer mit der 🔍-Suche im Mehr-Stil eine Zeile öffnet, sieht die Unterabschnitte und Push-Karten mit dem Suchwort aufgeklappt.
- **2. Push (531a):** Jede Dienst-Karte ist ein Unterabschnitt (`data-sub`). Beim Öffnen sind nur die eingeschalteten Dienste offen. Markiert `?setting=…` oder die Suche ein Feld in einer Karte, öffnet sich die Karte (MutationObserver auf `mw-hl` / `s-hit`, `pxOpenMatching`).
- **3. Doppelte Werte:** Der Hauptort ist jetzt immer unter Einstellungen. An der zweiten Stelle stehen der Wert und der Knopf «→ Einstellungen» (`/settings?setting=<Schlüssel>`; keyOpen springt selbst in den richtigen Reiter):
  - `refscan_every`: Werkzeug Referenz-Scan (460), der Regler wurde zum Link.
  - `qrk_on`: Karten-Werkstatt (639zzp), der Schalter wurde zum Link.
  - `mk_on`: Markier-Karten in der Werkstatt (639zzzzm), der Schalter wurde zum Link. Die Anleitung de/en sagt neu «einschalten unter Einstellungen …».
  - `zf_mask_top`: Zeitfenster auf Live (639zzzz), der Regler wurde zur Wertanzeige mit Link.
  - `browser_alarm`: Der Schalter ist wieder sichtbar in Push › Erweitert. Die Glocke 🔔 zeigt nur noch den Zustand und «→ Einstellungen».
  - Entfernt wurde nichts, was es nur einmal gab. Der neue Text «→ Settings» steht in 5 Sprachen in `_HX_MZ`.
- **4. Neuer Test `werkzeuge/menue_faustregel_test.py`:** Er lädt das gebaute Programm und zählt mit dem echten `/api/schema`:
  - Einfach: höchstens 7 offene Einträge pro Karte.
  - Experte: höchstens 12 pro Unterabschnitt, der Rest einer Karte zählt wie ein Unterabschnitt.
  - Höchstens 6 Karten pro Gruppe.
  - Dazu kommen die Prüfungen der Unterabschnitte (siehe 1).
  - Verstösse sind nur gelb (Exit 0); mit `--streng` werden sie rot. Die Zeile steht in `ci_tests.txt` in der Gruppe basis.
- **5. Texte und Anleitung:**
  - **Hilfsskript:** `auftraege/2026-12-07_menue-web-2-b/orte_nachziehen.py` hat 179 Stellen in 29 Teilen geändert, in allen 5 Sprachen:
    - «Einstellungen → System» heisst neu «… → System & Updates».
    - «Kameras & Kopf» heisst neu «Kamera & Kopf».
    - «Stromversorgung» heisst neu «Gerät & Akku».
    - Englischer Schlüssel, Verwendung und Übersetzung ändern sich überall gleich, damit keine Übersetzung verloren geht.
    - Ausgenommen sind die Änderungsliste (000), 639zzzb (alter Schlüssel bleibt absichtlich), 639p und 639v (gebaut aus Daten).
  - **Von Hand:**
    - Anleitung «6 Reiter» de/en mit den neuen Gruppen.
    - SmallTV → «Anzeigen & Tasten» (562), Wecker → «Licht & Ton» (610), rm-Text der QR-Karten.
  - **Neues Kapitel in der Anleitung** «Einstellungen: alles an einem Ort» (de/en in HELP_PAGE, fr/it/rm in HELP_X; in 639zzzzzzzzz). Es erklärt Gruppen, Unterabschnitte, Push und «→ …».
- Neu gebaut: `webcam_bewegung_4_44_2.py`, `moveeye_daten_4_44_2.zip`, `LANDKARTE.md` (ohne neue Nummer).

## Tests
- `bauen.py --pruefen`: ok, noch 224 KiB Platz bis zur Warnung.
- `ci_lauf.py --pruefen`: OK (152 Tests).
- `menue_gruppen_test.py`: grün, 5 Warnungen (Faustregel Karten pro Gruppe).
- `menue_faustregel_test.py`: grün, 8 Warnungen:
  - Einfach: Karte «Aufnahme» hat 13 offene Einträge. Das ist gewollt (MENU_NO_FINE 3.88).
  - Experte: «Aufnahme» hat 13, «Simulator» 14 Einträge ohne Unterabschnitt.
  - Zu viele Karten pro Gruppe: Kamera & Kopf 13, Erkennung 15, Netz & Zugang 7, System & Updates 9, Schutz-Werkzeuge 8.
- `landkarte_test.py`: OK. `web_rauchtest.py`: OK.
- `--self-test .`: alles grün ausser zwei bekannten Fehlern:
  - Signaturen: normal, weil der Bau nicht signiert ist.
  - Startbilder (639zzzzf): Das hängt am Gerät (Sim-Paket im Datenordner) und war schon in Teil 1 rot.
- **Nicht getestet:**
  - Browser-Tests. Damit ist das JavaScript nicht ausgeführt worden; auf dem Pi fehlt node, darum gibt es auch keine JS-Syntaxprüfung.
  - Das Verhalten im Browser: Push-Karten offen/zu, Suche → Unterabschnitt, die Links «→ Einstellungen».
  - `qr_karten_test`, `markier_karte_test`, `zeitfenster_test`, `live_tipps_test`. Sie suchen nicht nach den entfernten Schaltern (grep), sollten aber auf GitHub laufen.

## Offen / Fragen
- **zf_mask_top auf Live:** Der Regler war mit der Live-Vorschau «Änderungen markieren» verbunden. Jetzt muss man in die Einstellungen und zurück. Ist das so gewollt, oder soll der Regler auf Live als Ausnahme bleiben?
- **browser_alarm:** Hauptort ist jetzt Push › Erweitert. Die Glocke 🔔 hatte seit 30.10.2026 den Schalter (Wunsch des Besitzers); jetzt zeigt sie nur noch den Link. Bitte bestätigen.
- **refscan_every in «Einfach»:** Der Abschnitt Referenz-Scan zeigt in «Einfach» nur den Assistenten (MENU_NO_FOLD). Der Link schaltet darum nach etwa 3 s auf «Experte» (so arbeitet keyOpen schon heute).
- **Nicht nachgezogen (Fenster und Simulator benutzen sie noch):**
  - «Einstellungen → Sicherheit → Benutzer»: im Web neu «Netz & Zugang › Passwort & Benutzer».
  - «Einstellungen → Entwickler»: im Web unter «System & Updates».
  - «Einstellungen → Geräte & Sensoren» an anderen Stellen.
  - `simulator3d/fehler_katalog.json`: «Stromversorgung», «Sicherheit»; daraus wird 639u gebaut.
  - Gehäuse-Daten (639v): «System → Updates».
- **Nicht committet:** Lokal committen ging nicht, weil die git-Identität fehlt (wie in Teil 1). Die Identität setze ich nicht selbst. Alle Änderungen sind gestaged (`git add`).
- **Aufräumen:** `.selftest.log` im Hauptordner kann weg (Ausgabe des Selbsttests), gehört nicht zur Einsendung.

## Unterschiede Web ↔ Fenster ↔ Simulator (für Teil 3 und 4)
1. **Gruppen der Einstellungen:**
   - Web: 10 Gruppen (`ui_gemeinsam.json` «einstellungen», MS_PAGES): Kamera & Kopf, Erkennung, Licht & Ton, Anzeigen & Tasten, Zusatzgeräte, Gerät & Akku, Netz & Zugang, Fragen & Assistenten, Darstellung & Sprache, System & Updates.
   - Fenster: noch TK_GROUPS (alte Gruppen inkl. Stromversorgung, Sicherheit, System, Entwickler).
   - Simulator: eigene Gruppen («groups» mit sim).
2. **Neue Abschnitte:** Tasten, Führer, Morse & Funk, Fernzugriff, Simulator stehen im Fenster in den alten Gruppen (`_MZ_TK`: lightsound / sys / net). Im Web stehen sie in Anzeigen & Tasten, Fragen & Assistenten, Netz & Zugang und Zusatzgeräte.
3. **Kopf:** Web hat 3 Karten (Kopf / Automatik / Sicherheit). Das Fenster hat einen Teil «Kopf (Servos)» (TK_MENU_MERGE), der Simulator hat keinen Kopf-Teil.
4. **Unterabschnitte «Name ▸» (28, «subs»):** gibt es nur im Web. Das Fenster hat nur «Feineinstellungen», der Simulator keine.
5. **Karten von /api/zentral** (Blinki, Blinki steuern, Claude, Cloud & Modell, Homepage): nur im Web. Fenster und Simulator haben dafür keine Karten unter Einstellungen.
6. **Push:**
   - Web: Karten je Dienst, nur aktive offen, Suche / `?setting=` öffnet die Karte.
   - Fenster (571a): Karten Kopf · Wohin · Was · Wann · Erweitert; ob nur aktive offen sind, ist zu prüfen.
   - `browser_alarm`: Web neu in Erweitert plus Link bei der Glocke. Im Fenster ist er schon in Erweitert (571a); Label «… (oben mit der Glocke einschalten)» passt weiter (Ton pro Browser).
7. **Doppelte Werte «→ Einstellungen»:** nur im Web. Im Fenster gibt es keine Werkstatt- und Live-Panels dieser Art; die Werte stehen dort nur im Abschnitt.
8. **Texte:** Gemeinsame Texte nennen jetzt «System & Updates», «Kamera & Kopf» und «Gerät & Akku». Das Fenster zeigt seine Gruppen noch mit den alten Namen (System, Kameras & Kopf, Stromversorgung), bis Teil 3 sie umbenennt. Der Simulator (`fehler_katalog.json`, `mehr.gd`, `devtool_schalter.gd`, `werkstatt_daten.gd`) nennt noch die alten Orte.
9. **«Mehr»:** Web hat «Fragen & Assistenten» und «Werkzeuge & Gerät»; Simulator `mehr.gd` noch alt. «Werkseinstellungen» stehen im Web unter System & Updates, im Simulator unter «Mehr» (Abweichung schon gemeldet).
10. **Faustregel:** Die Warnungen oben (Kamera & Kopf 13, Erkennung 15 Karten …) gelten für das Web. Das Fenster sollte beim Umbau gleich aufgeteilt werden.
