# quelle/ – MoveEye in Teilen

Hier wird MoveEye bearbeitet (interne Namen bleiben: `webcam_bewegung_X_Y_Z.py`, `~/.config/motionwatch/`). Die Teile werden von `werkzeuge/bauen.py` Byte für Byte zu der einen Datei
`webcam_bewegung_X_Y_Z.py` zusammengesetzt, die der Pi, die Update-Funktion und die Signatur kennen. Die grosse Datei
nie von Hand ändern: GitHub prüft bei jedem Hochladen, dass sie genau zu `quelle/` passt.

Alle Teile zusammen sind **ein** Python-Programm (gemeinsame Namen, keine Importe zwischen den Teilen). Die Reihenfolge
der Nummern ist die Reihenfolge in der Datei – ein Name muss weiter oben stehen als dort, wo er beim Start gebraucht wird.
Die Kopfzeilen am Anfang jedes Teils (`#@ …`) sind nur Beschreibung und fallen beim Bauen weg (`bauen.py`, `lesen()`):
an ihnen ändert sich die gebaute Datei nie (Pflichtfelder: Abschnitt «Kopf eines Teils» unten).

**Keine Funktion / Klasse zweimal** (ab 2.98.18): definiert ein späterer Teil denselben Namen noch einmal, ersetzt er den
früheren still (so ging 2.98.16 die Lautsprecher-Suche `bt_scan` verloren). `bauen.py` und `bauen.py --pruefen` (GitHub)
brechen dann ab. Welche Namen so überschrieben werden und welche Fassung am Schluss gilt, steht in `LANDKARTE.md` («Ketten», je Teil
«überschreibt» / «wird überschrieben von»). Erlaubt ist nur ein **gewollter Wrapper**, im späteren Teil markiert mit
`_<name>_base = <name>` über dem neuen `def` oder mit dem Kommentar `# wraps: <name>` auf der Zeile davor. Besser: die
Logik direkt in die ursprüngliche Funktion schreiben (so wurden 2.98.18 apply_settings, health_check, set_cfg,
text_choice_pairs, tools_state / tools_cfg und _tunea_autotune_base zusammengeführt; Gleichheit geprüft mit
`werkzeuge/gleichheit_pruefen.py`). **Seiten** (Phase 2, P8b): `render_page` nie hüllen – ein späterer Teil hängt seine
Änderung an die fertige Seite als `PAGE_FILTERS.append(fn)` an (Teil 510; `fn(html, active, page) -> html`, Aufruf in
Teil-Reihenfolge; `werkzeuge/seiten_gleich_test.py` ist rot bei einer neuen Hülle). Einstellungs-Listen (TOGGLES, SLIDERS, TEXTS) nicht in späteren Teilen umbauen, sondern
den Eintrag dort ändern, wo er steht.

**Listen zum Eintragen statt Hüllen** (Phase 2, ab 4.72.0): neue Web-Adressen eines Teils kommen in eine eigene Funktion
`def _<teil>_routes(app, reply, body): …` und werden mit `ROUTE_HOOKS.append(_<teil>_routes)` eingetragen (Liste in Teil 550,
`WebStream.start` ruft alle Einträge in Teil-Reihenfolge auf) – keine Hülle um `smalltv_routes` mehr (das ist nur noch der
SmallTV, 552, erster Eintrag). Die ganze Liste in Reihenfolge: `LANDKARTE.md` «Listen zum Eintragen». Gleichheit der Flask-Tabelle
prüft `werkzeuge/routen_gleich_test.py` (Stand `werkzeuge/routen_stand.json`, neue Adressen erlaubt, keine darf fehlen).
**Umzüge alter Einstellungen** (Phase 2, P8c, ab 4.74.0): `_settings_migrations` nie hüllen – ein späterer Teil schreibt
seinen Umzug (alter Schlüssel → neuer, Standardwert einmal nachziehen …) in eine eigene Funktion `def _um_<teil>(cfg_in): …`
(`cfg_in` = das «cfg» der geladenen Datei oder None; Fehler selbst mit `try` abfangen und ins Protokoll) und trägt sie mit
`CFG_MIGRATIONS.append(_um_<teil>)` ein (Liste in Teil 040, Aufruf nach dem eigenen Teil von 040 in Teil-Reihenfolge; auch
in einem `…_PY`-Literal, dann beim `zd_exec` – ein Umzug, der ohne ZIP gelten muss, gehört aber ausserhalb des Literals).
`werkzeuge/umzuege_gleich_test.py` ist rot bei einer neuen Hülle.
**Auswahl-Paare der Text-Einstellungen** (Phase 2, P8d, ab 4.75.0): `text_choice_pairs` nie hüllen – ein späterer Teil schreibt
die Auswahl seiner enum-Einstellungen in eine eigene Funktion `def _tcp_<teil>(key): …`, die `[(wert, text), …]` zurückgibt oder
`None` (= nicht meine Einstellung), und trägt sie mit `TEXT_CHOICE_HOOKS.append(_tcp_<teil>)` ein (Liste in Teil 030; der zuletzt
eingetragene Eintrag fragt zuerst, die erste Antwort ausser `None` gilt, sonst Teil 030). Wer die fertige Auswahl ändern will
(etwas dazu, umstellen), nimmt `TEXT_CHOICE_FILTERS.append(fn)` mit `fn(key, pairs) -> pairs` (Aufruf danach, in Teil-Reihenfolge).
Auch in einem `…_PY`-Literal (Eintrag beim `zd_exec`). `werkzeuge/textpaare_gleich_test.py` ist rot bei einer neuen Hülle.
**Rollenrechte** (Phase 2, P8e, ab 4.76.0; Sicherheit): `role_allows` nie hüllen – ein späterer Teil schreibt seine Regel in eine
eigene Funktion `def _ra_<teil>(role, path, method, d, perms=None): …`, die `True` / `False` zurückgibt oder `ROLE_NEXT` (= nicht
meine Adresse, der nächste entscheidet), und trägt sie mit `ROLE_HOOKS.append(_ra_<teil>)` ein (Liste in Teil 040; der zuletzt
eingetragene fragt zuerst, die erste Antwort ausser `ROLE_NEXT` gilt – auch `None` = verboten –, sonst Teil 040; eine Ausnahme
geht unverändert hinaus, nie «erlaubt»). Am Ende immer `return ROLE_NEXT` schreiben, nie den alten Ablauf selbst rufen.
**Was ohne ZIP gelten muss** (nur der Administrator, Verbote, Sperren) wird **ausserhalb** eines `…_PY`-Literals eingetragen; im
Literal nur Regeln, deren Adressen es ohne ZIP gar nicht gibt. `werkzeuge/rollen_gleich_test.py` ist rot bei einer neuen Hülle.

**Protokoll in der gewählten Sprache** (ab 5.23.0): `log_event(…)` schreibt weiter englischen Text – gespeichert, exportiert und
ausgewertet wird nur dieses Original. Übersetzt wird beim Anzeigen mit `log_text_show(text, lang)` (Teil 390, Liste `LOG_TEXT_HOOKS`)
aus der Tabelle `PRT_TAB` (Teil 639zzzzzzzzzzzzzzp). Neuer `log_event`: `python3 werkzeuge/protokoll_sprache.py --fehlt > neu.txt`,
unter jede Zeile `de …`, `fr …`, `it …`, `rm …` schreiben (Platzhalter `{0}`, `{a}` behalten), dann `--einfuegen neu.txt`. Ohne
Übersetzung erscheint die Zeile im Original (Hinweis im Test, nicht Rot).

**Zusatzdatei** (ab dem Paket «MoveEye-Datei verkleinern», 31.10.2026): beim Bauen kommen die grossen Literale (ab 4 KB:
Web-Seiten, JavaScript, Bilder als base64, Übersetzungen fr/it/rm, ältere Änderungen) in `moveeye_daten_X_Y_Z.zip`; in der
grossen Datei steht an ihrer Stelle `_zd("<teil>/<name>", <Ersatz>)`. Hier in `quelle/` ändert sich nichts – Texte und Seiten
weiter wie bisher bearbeiten. Was in der Datei bleibt, steht in `bauen.py` (`ZD_KEEP_PARTS`, `ZD_KEEP_NAMES`, `ZD_KEEP_PREFIX`:
Einstellungen, deutsche Texte, `_HX…`-Tabellen, Menü). Wer den eigenen Quelltext lesen will, nimmt `zd_source()` (Teil 012).
`python3 werkzeuge/bauen.py --groessen` zeigt, was am meisten Platz braucht.
**Schlank** (für 3.59.0): dazu kommen statische Inhalte schon ab 1 KB in die ZIP (Übersetzungen `_HX…` / `TRX[…]` / `HELP_…`,
Texte `…_PAGE` / `_HTML` / `_JS` / `_CSS`); die `_HX…`-Tabellen behalten in der Datei nur Deutsch (`_zd_hx`, Teil 012). Die
gebaute Datei hat keine Kommentare und keine Docstrings von Funktionen / Klassen und ist mit Tabs eingerückt – jede Zeile
bleibt an ihrer Nummer (Fehlermeldungen zeigen dieselben Zeilen), die Originalzeilen stehen in der ZIP (`zeilen`).
Hier in `quelle/` bleibt alles wie gewohnt (Leerzeichen, Kommentare). Grenze der Hauptdatei: Warnung ab 4 MiB, Abbruch ab 5 MiB.
**Hauptdatei kleiner** (12.11.2026): auch Zeilen, die in Klammern weitergehen, haben in der gebauten Datei Tabs; die
Funktionen `…_selftest`, die nur «--self-test» benutzt, stehen als Quelltext in der ZIP (in der Datei bleibt
`name = _zd_fn("<teil>/name()")` und leere Zeilen, Teil 012) – sie darum nie im Betrieb aufrufen; vom Almanach bleibt nur das
Kapitel «Notfall» in der Datei (`ALMANAC`), die anderen Kapitel sind `ALMANAC_WEITER`. Grosse Daten immer als ein Literal auf
oberster Ebene schreiben. Jeder Bau zeigt die Luft bis zur Warnung; `werkzeuge/hauptdatei_groesse_test.py` verlangt 150 KiB.
**Zweite Runde** (13.11.2026): auch Hilfsfunktionen, die nur der Prüf-Code benutzt (nicht, wenn ein Werkzeug in `werkzeuge/`
oder ein Text sie beim Namen nennt); Französisch / Italienisch / Romanisch schon ab 256 Bytes (`ZD_MIN_TR`: Tabellen `_HX…`,
`TRX['fr'|'it'|'rm'].update`), auch Tabellen `_HX…` mit Namen als Schlüssel (`_zd_hxk`, Teil 012: Schlüssel und Deutsch
bleiben); Ergänzungen der Anleitung per Ersetzen (`for _a, _b in ((alt, neu), …): HELP_PAGE = …`, `ZD_ANLEITUNG`). Deutsch
bleibt immer in der Datei.
Tests: `werkzeuge/zusatzdaten_test.py` (ZIP gültig / verändert / fehlt, Signatur, Kern ohne ZIP),
`werkzeuge/update_uebergang_test.py` (altes Gerät → neue Version über einen lokalen HTTPS-Server),
`werkzeuge/update_neustart_test.py` (nach dem Update kommt die Webseite wieder: os.execv, belegter Port, der eigene Dienst wird
nie gestoppt, Start-Wächter 140 `start_watchdog_arm`).

## Kopf eines Teils (Pflichtfelder, ab Phase 1, 10.12.2026)

Jeder Teil beginnt mit einem Kopf aus `#@`-Zeilen. Er fällt beim Bauen weg (`bauen.py`, `lesen()`): an ihm ändert sich die
gebaute Datei nie. Er ist für Helfer da: wer den Teil öffnet, sieht sofort, wofür er da ist, wo man einsteigt, was er von
anderen Teilen ersetzt und welche Tests ihn prüfen.

```
#@ MoveEye – Teil 163a: <Kurztext: was der Teil macht>. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: hardware, programm
#@ Einstieg: led_flash(), led_frame(), led_button_event()
#@ Überschreibt: Hardware._lights (163), light_out_pairs (163), log_event (020), push_alert (020)
#@ Startet: –
#@ Tests: werkzeuge/led_blinksprache_test.py, werkzeuge/x1206_test.py, led_selftest
#@ Entscheide: Status-LED oben auf dem Kopf (30.10.2026); Taste «Schutz» auf GPIO 12 bei X1206 (16.11.2026)
```

- **Zeile 1** (wie bisher): `#@ MoveEye – Teil <Nummer>: <Kurztext>.` – erscheint in `LANDKARTE.md` und `quelle/THEMEN.md`.
- **Thema**: die Themen des CI für diesen Teil (`werkzeuge/ci_auswahl.py`: `KERN_QUELLE` = «alle (Kern)», sonst `THEMA_WORT` nach
  den Wörtern im Namen; «alle (keine sichere Zuordnung)», wenn kein Wort passt). Bestimmt, welche Tests eine Änderung auslöst.
- **Einstieg**: wo man anfängt zu lesen – die Funktionen / Klassen / Tabellen, die andere Teile benutzen, oder die Routen.
- **Überschreibt**: Namen, die ein früherer Teil schon definiert (in Klammern der direkte Vorgänger), auch `Klasse.methode = …`.
  Muss zum Code passen (`LANDKARTE.md` «überschreibt», ganze Kette unter «Ketten»).
- **Startet**: was beim Laden schon läuft (`threading.Thread(...).start()`, `threading.Timer`, `atexit.register`) – Name des Ziels.
  Muss zum Code passen.
- **Tests**: Testdateien (`werkzeuge/…_test.py` / `.gd`) und Selbsttests (`…_selftest`), die diesen Teil prüfen. Jeder genannte Test
  muss es geben (`werkzeuge/landkarte_test.py`, CI «basis»).
- **Entscheide**: Entscheide des Besitzers, die hier gelten (mit Datum), sonst `–`.
- Leeres Feld = `–`. Ein langes Feld geht auf der nächsten Zeile weiter: `#@` und mindestens zwei Leerzeichen.

Vorschlag aus dem Code: `python3 werkzeuge/landkarte.py --koepfe 411 499` (schreibt nichts; Thema, Überschreibt, Startet, Tests
kommen aus dem Code, Einstieg und Entscheide von Hand prüfen). `bauen.py --pruefen` meldet fehlende Felder und Köpfe, die nicht
mehr zum Code passen («Überschreibt», «Startet»), nur als **WARNUNG** – nie rot. Seit 12.12.2026 haben alle Teile
ihre Felder; ausgenommen sind nur Daten-Teile, die ein Werkzeug ganz schreibt (erste Zeile «Erzeugt von werkzeuge/…»: 639v, 639vb,
639vd, 639wb – das Werkzeug vergleicht sie genau). Wer einen Teil ändert, zieht seinen Kopf mit nach; ein neuer Teil kommt mit Kopf.

## Ablauf

```
python3 werkzeuge/bauen.py --neue-version "Was neu ist"            # Nummer +1, Zeile in der Änderungsliste, bauen
python3 werkzeuge/bauen.py --neue-version "Was neu ist" --stufe funktion   # ab 3.0.0: X.Y+1.0 (Regeln: CLAUDE.md «Versionierung»)
python3 werkzeuge/bauen.py --signieren SCHLUESSELDATEI               # versions.json signieren + Selbsttest (Schlüssel nie ins Repository)
python3 werkzeuge/bauen.py --pruefen                                # passt die Datei zu quelle/? keine Funktion doppelt?
python3 werkzeuge/web_rauchtest.py                                  # jede Web-Adresse ohne / mit Anmeldung (auch auf GitHub)
python3 werkzeuge/bildstrom_test.py                                 # Kamerabilder im Browser: Verbindungen, Selbstheilung (auch auf GitHub)
python3 pruefstand/pruefstand.py --godot GODOT                      # Erkennung messen (siehe pruefstand/LIESMICH.md)
```

## Die Teile – wo steht was?

Zurzeit rund **400 Teile**. Eine Liste von Hand veraltet zu schnell (bis 4.68.0 stand hier eine Tabelle mit 377 Teilen,
doppelten und toten Einträgen) – darum nur noch erzeugte Übersichten, die `bauen.py` bei jedem Bau neu schreibt und
`bauen.py --pruefen` (GitHub, bei jedem Push) prüft:

- **`LANDKARTE.md`** (Wurzelordner, `werkzeuge/landkarte.py`): pro Teil Kurztext (aus dem Kopf), Funktionen / Klassen (auch
  im Programmtext-Literal `…_PY`), Routen, Einstellungs-Schlüssel, wen er nutzt und wie viele Teile ihn nutzen.
- **`quelle/THEMEN.md`**: nach Thema (die Themen des CI, `werkzeuge/ci_auswahl.py`) – welche Teile, Einstiege, Tests.

Suchen: `grep -n "def name" quelle/*.py`, oder in `LANDKARTE.md` nach dem Namen.

Grob nach Nummern: **Grundlagen** (000–068: Kopf, Importe, Zusatzdaten, Einstellungen, Speichern, Push, Alarm-Extras),
**Geräte** (070–100, 230–280: Servos, Licht, Wärmebild, Akku, Audio, Sensoren), **Netz** (110–160), **KI und Erkennung**
(170–232, 310–318, 410–418z), **Simulator und Prüfungen** (285–360), **Updates und Selbsttest** (380–400), **Webseiten**
(420–550), **Fenster** (570–599f), **Übersetzungen** (560–639l), **spätere Funktionen** (639m … 639zzzzzzzzzzr, je ein
Teil pro Funktion), **Start** (640).
