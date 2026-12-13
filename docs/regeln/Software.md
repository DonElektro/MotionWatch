# MoveEye – Software im Detail

Ausgelagert aus `CLAUDE.md` (12.12.2026, Besitzer: «nichts geht verloren, nur verschoben»). Gilt verbindlich wie `CLAUDE.md`;
bei Widerspruch gilt `CLAUDE.md` (Kurzfassung oben dort).

## Software

- **Bearbeitet wird in `quelle/`** (ab 2.95.63): das Programm in rund 400 Teilen nach Thema (Übersicht `LANDKARTE.md` / `quelle/THEMEN.md`, Regeln in `quelle/LIESMICH.md`;
  wo was steht – Funktionen, Routen, Einstellungen, Aufrufe – in `LANDKARTE.md`, von `bauen.py` bei jedem Bau neu geschrieben
  und von `bauen.py --pruefen` geprüft: nach Änderungen in `quelle/` mitcommitten).
  `python3 werkzeuge/bauen.py` setzt sie Byte für Byte zur **einen Datei** `webcam_bewegung_X_Y_Z.py` zusammen (ca. 51'000 Zeilen),
  die der Pi, die Update-Funktion und die Signatur kennen. **Die grosse Datei nie von Hand ändern** – GitHub prüft bei jedem Push
  (`bauen.py --pruefen`), dass sie zu `quelle/` passt. Alle Teile sind zusammen *ein* Programm (gemeinsame Namen, keine Importe).
- **Wo was steht** (Phase 1, 10.12.2026): `LANDKARTE.md` (oben «Abläufe» – Start, Alarm/Push, Update, Web, Einstellungen, Selbsttest – und
  «Ketten»: wer überschreibt wen, welche Fassung gilt; je Teil Funktionen, Routen, Einstellungen, überschreibt / wird überschrieben von,
  startet beim Laden, Themen (CI), Tests) und `quelle/THEMEN.md` (Thema → Teile, Einstiege, Tests) schreibt `werkzeuge/landkarte.py` bei
  jedem Bau; `bauen.py --pruefen` prüft sie. **Kopf eines Teils** (`quelle/LIESMICH.md`): `#@`-Zeilen mit den Pflichtfeldern Thema ·
  Einstieg · Überschreibt · Startet · Tests · Entscheide (fallen beim Bau weg). Wer einen Teil ändert, zieht seinen Kopf nach (Vorschlag:
  `landkarte.py --koepfe NNN NNN`); fehlende Felder = WARNUNG, genannte Tests müssen existieren (`landkarte_test.py`). Ändert sich ein
  Name in einem Ablauf: `ABLAEUFE` in `werkzeuge/landkarte.py` nachführen. Übersetzungen registrieren mit `hx_register(_HX_…)` (Teil 560),
  Programmtext aus der ZIP mit `zd_exec` (Teil 012) – keine eigenen Kopien.
- Jede Änderung = **neue Version und neue Datei** (Nummern-Regeln: Abschnitt «Versionierung», drei Spuren): `python3 werkzeuge/bauen.py --neue-version "Was neu ist" --stufe fehler|funktion` (oder `--version X.Y.Z`; ohne eines davon bricht es ab, ab 12.12.2026) erhöht die MoveEye-Nummer an
  allen Stellen (`APP_VERSION`, Fenstertitel, `{tr('Build')}`, Dateiname in der Hilfe), schreibt die Zeile in die Änderungsliste
  (`quelle/000_kopf_aenderungen.py`), übernimmt den Simulator aus `simulator3d/version.json` als eingebetteten Rückfall, baut die
  Datei und entfernt die ältere Datei derselben Hauptversion. `--version X.Y.Z` für eine bestimmte Nummer.
- **Prüfstand** (`pruefstand/`): misst die Erkennung mit dem 3D-Simulator (feste Testläufe) und schreibt `pruefstand/VERLAUF.md` – **ab 13.12.2026 auf den Zweig
  `pruefstand-ergebnisse`** (= neuester main + ein Commit mit allen Ergebnissen; Besitzer: sonst kostet jeder Prüfstand-Commit auf main
  den nächsten Release eine Stunde CI). Lesen: `git fetch origin pruefstand-ergebnisse && git show FETCH_HEAD:pruefstand/VERLAUF.md`.
  Vor Änderungen an der Erkennung und danach laufen lassen und vergleichen; auf GitHub: Actions → «Prüfstand».
  Ab 2.98.13: Szene «stellplatz», Besucher gehen durchs Bild der Kopfkamera, `--mal 2`, `--realismus an,aus` (Zeilen
  «· ohne Kamera-Effekte» zeigen, ob ein Rückgang am Simulator-Bild oder an MoveEye liegt). Lokal nur aussagekräftig, wenn der
  Rechner frei ist (unter ~3 Bilder/s erkennt MoveEye kaum etwas). Fehlersuche: Umgebungsvariable `MW_DEBUG_TRACKS=<datei>`
  schreibt pro Bild Bewegungsflächen und Spuren (410).
  Prüfstand 2: Hauptzahl sind die echten **Pushes richtig / falsch** (Test-Postfach, Teil 068 → `det.pushes`), das alte
  «Fehlalarme» heisst «Flackern»; nachts zählt das Wärmebild als Wahrheit und Sensor; Plan `nacht` (ganze Nacht im Zeitraffer),
  `--seeds 3` (Streuung), Schleichwege aus `feedback/` automatisch, echte Nächte in `simulator3d/pruefnaechte/` (pruefstand/LIESMICH.md).
- **Prüfstand sparsam:** pro Version läuft auf GitHub nur «quick»; die grossen Läufe sonntags oder von Hand
  (Actions → Prüfstand → Run workflow).
- **Sprachen** (ab 2.28.0): Deutsch, Französisch, Italienisch, Rätoromanisch (Rumantsch Grischun), Englisch. Schlüssel ist immer der
  englische Text. Deutsch: `DE` (Python) bzw. `I18N.de` / `TX` / `ALT` / `WZ` (Web). Französisch / Italienisch / Romanisch: Tabellen
  `TRX["fr"|"it"|"rm"]` und die Anleitung `HELP_X` am Dateiende (das Web lädt sie über `/i18n/<sprache>.js`). Neue Texte in
  allen Sprachen ergänzen; fehlt ein romanischer Text, erscheint Deutsch, bei Französisch / Italienisch Englisch.
  Der Bereich `/tausch` heisst am Bildschirm **«Digitaler Rucksack»** (früher «Datentausch»; en «Digital backpack», fr «Sac à dos
  numérique», it «Zaino digitale», rm «Satgados digital») – Adressen, Schlüssel und Rechte heissen weiter `tausch…` / `files_…`;
  der Selbsttest bricht ab, wenn ein Text den alten Namen nennt (Teil 639zzy).
  Der Selbsttest bricht ab, wenn ein benutzter Text in fr / it / rm fehlt (Teil 395; Lücken geschlossen in 639zzm).
- Danach im Repository: `python3 werkzeuge/bauen.py --signieren SCHLUESSELDATEI` (schreibt und **signiert** `versions.json`
  samt Block `sim`, dann Selbsttest; nur Simulator: `--nur-signieren`, baut nichts), committen, pushen. Ab 2.4.0 installieren die Geräte nur signierte Versionen. Den geheimen Schlüssel
  (`MotionWatch_Signierschluessel.txt`, 64 Hex-Zeichen) hat nur der Besitzer – bei Bedarf danach fragen; **nie ins Repository** legen.
  Ohne Schlüssel: Version trotzdem hochladen, der Besitzer signiert später (oder vorübergehend «Auch nicht signierte Versionen annehmen»).
  Der Pi holt Updates von `https://raw.githubusercontent.com/DonElektro/MotionWatch/main/versions.json`.
- **Nur die Hauptversionen** im Repository behalten: pro Hauptversion X.Y nur die neueste Datei (z. B. 2.58.2 statt 2.58.0/2.58.1),
  höchstens die letzten 10 Hauptversionen. Danach Manifest neu signieren. Ältere Versionen bleiben
  in der Git-Geschichte.
- **Schliessen-Knopf überall** (Besitzer 05.12.2026): der Besitzer nutzt einen Vollbild-Browser ohne Zurück-Taste. Jede Seite,
  jedes Fenster, jede Vorschau / Ansicht (auch SVG, Bild, PDF, Text, die direkt im Browser geöffnet werden) braucht einen
  sichtbaren «×» oder «‹ Zurück». Prüfung: `werkzeuge/schliessen_alle_test.py`.
- **Webseite und Desktop-Fenster immer beide anpassen**, in allen 5 Sprachen (de/fr/it/rm/en, siehe «Sprachen»):
  - Web (Flask, Handy zuerst): Seiten-Vorlagen `WEB_PAGE`, `CAMS_PAGE`, `ZONES_PAGE`, `REC_PAGE`, `DIARY_PAGE`, `HELP_PAGE`, `GUEST_PAGE`;
    gemeinsame Teile `/*BASECSS*/`, `/*COMMON*/` (COMMON_JS), `<!--NAV-->`, `/*ALERTS*/` (HEADER_JS + ALERT_JS) über `render_page()`.
    Die Hauptseite hat ein eigenes `I18N.de`-Wörterbuch (kein COMMON_JS).
  - Desktop (Tkinter): Klasse `App`, Gruppen `TK_GROUPS`, Abschnitte in `_build_section`, Status über `self._status(...)`.
  - Einstellungen sind schema-basiert: `CFG` (Standardwerte) + `TOGGLES` / `SLIDERS` / `TEXTS` + Abschnitt in `SECTIONS`,
    Web-Gruppen in `GROUPS` (JS), Fenster-Gruppen in `TK_GROUPS`. Übersetzungen im Python-Wörterbuch `DE` (Fenster + Server).
  - Einstellungen bleiben bei neuen Versionen erhalten (`~/.config/motionwatch/`); `VOLATILE` wird nie geladen.
  - **Untermenüs: eine Hülle** (Besitzer 09.12.2026): Jedes neue Untermenü/Unterseite im Web nutzt die gemeinsame
    Unterseiten-Hülle (Einstellung «Unterseiten»: Ganze Seite / Von unten / Mitte / Von der Seite) mit Symbol + Titel oben links
    und rundem × oben rechts; keine eigene Hülle, kein eigenes Vollbild, kein «‹ Zurück» als Ersatz. Vollbild nur bei «Ganze
    Seite». Im Code: `window.MWFX` in Teil 639zzzzx (`UF_JS`): Zeilen in Mehr und ihren Seiten (`a.mi`, `a.tli`, `a.tz-row`,
    `a.tz-card`, Links eine Ebene tiefer) öffnen von selbst im Rahmen; Bereiche in einer Seite mit
    `MWFX.level(el, {ic, title, back, hide})` (in einem offenen Fenster eine Ebene, × = ein Schritt zurück; sonst wird `el`
    selbst zum Fenster); Inhalt auf Abruf mit `MWFX.panel({ic, title})`; Einstellungs-Abschnitte über `#ms-page` (Teil 639zzzg).
    Der Test `werkzeuge/untermenues_wie_radio_test.py` prüft jedes Untermenü (sammelt sie selbst: Zeilen `.mi`, `.tli`,
    `.tz-row`, `a.tz-card` und jeder Knopf / Link mit «›» am Ende).
- Anleitung (`HELP_PAGE`, Abschnitte `<section id=…>`, Deutsch/Englisch dort, fr/it/rm in `HELP_X`) bei neuen Funktionen ergänzen.
