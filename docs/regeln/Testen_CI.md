# MoveEye – Testen, CI und HP-Testweg

Ausgelagert aus `CLAUDE.md` (12.12.2026, Besitzer: «nichts geht verloren, nur verschoben»). Gilt verbindlich wie `CLAUDE.md`;
bei Widerspruch gilt `CLAUDE.md` (Kurzfassung oben dort).

## Testen (vor jeder Auslieferung)

- `python3 webcam_bewegung_X_Y_Z.py --self-test .` (im Repository: prüft auch alle Signaturen in versions.json). Läuft zusätzlich
  automatisch auf GitHub (Actions → «CI», ohne Signaturen) bei jedem Push auf `real-*`, `integration`, `main`.

- **Bildtests nur bei Bedarf**: Live- bzw. Bild-Läufe (Playwright-Bildschirmfotos, allp, Live-Läufe des
  Simulators) nur bei sichtbaren Änderungen, sonst nur Tests ohne Bild. Gilt auch für die Release-Kette.
- **Tests auf GitHub**: Export, Godot-Tests und Prüfstand laufen in GitHub Actions (ab 3.28.1: «CI»,
  ersetzt «Selbsttest»; «Prüfstand» bleibt eigener Workflow). Nach jedem Push mit `werkzeuge/ci_status.sh <commit> --warten
  --fehler` auf das CI warten statt dieselben schweren Tests lokal zu wiederholen. Lokal bleiben: Signieren, Selbsttest mit
  Signatur, Simulator-Export und ZIP.
- **CI statt lokal rechnen** (Workflow `.github/workflows/ci.yml`, Name «CI»): bei Push auf `real-*` laufen parallel
  `bauen.py --pruefen`, Selbsttest (ohne Signaturen), Web-Rauchtest mit Browser (`web_rauchtest.py --browser`, Playwright),
  Godot-4.3-Parse-Check («Schnittstelle: OK»), jeder `werkzeuge/*_test.gd` und `sim_texte.py --pruefen`; auf `integration` /
  `main` (oder von Hand, oder «[export]» in der Commit-Nachricht) dazu der Export Linux + Windows ohne Signatur als Artefakt. Helfer und Integrator pushen und warten:
  `werkzeuge/ci_status.sh [zweig|commit] --warten --fehler` (Exit 0 = grün; ohne `--warten` nur die letzten Läufe;
  `--start` startet von Hand nach den Regeln, `--start --voll` alles; geht erst wenn ci.yml auf main ist). Signieren bleibt lokal, der Schlüssel kommt nie ins CI.
- **Release in zwei Stufen** (Workflow muss von main laufen und legt Release-Dateien an, deren Prüfsummen erst danach in die
  signierte Fassung kommen – fertige Spiele 3.74.0, Offline-Karten 3.81.0): Stufe 1 = Quelle + gebaute Datei + Workflow auf main,
  OHNE Eintrag in versions.json, dazu `vorstufe.json` neben versions.json (`{"version": "X.Y.Z", "grund": "…", "bis":
  "JJJJ-MM-TT"}`, höchstens 3 Tage voraus). Nur damit bleibt die strenge Prüfung auf main grün (`update_uebergang_test.py --nur stand
  --streng`, laute Warnung «VORSTUFE»); Geräte sehen nichts, sie folgen versions.json. Stufe 2 = Prüfsummen eintragen, neu bauen,
  signieren, `vorstufe.json` LÖSCHEN (bleibt sie liegen, läuft sie ab oder nennt sie eine andere Nummer: rot). Die alten
  Versions-Dateien bleiben in Stufe 1 liegen (`versionen.py --aufraeumen` erst mit dem signierten Eintrag).
- **Betroffene Tests zuerst** (Besitzer 23.12.2026, «Neue Reihenfolge»): Umbau → Tests gleich mit anpassen → betroffene laufen lassen →
  Rotes beheben → die grosse Prüfung **einmal** am Schluss.
  - `python3 werkzeuge/betroffen.py` nennt zu den Änderungen des Zweigs alle betroffenen Tests mit Grund: Test oder Hilfsdatei geändert,
    Datei im Test genannt, Teil (Landkarte, `#@ Tests`), Adresse, Kennung (id / Klasse / Funktion) und Titel aus den geänderten Zeilen,
    Tests, die die ganze Quelle lesen oder durch viele Seiten gehen. `--befehle` = Befehle zum lokalen Laufenlassen, `--warum WORT` = alle Gründe,
    `--basis <commit>` = nur seit diesem Stand (z. B. nach einem roten CI).
  - **Starten immer mit `python3 werkzeuge/vorlauf.py`** (Besitzer 25.12.2026, 01:51, Codewort: «Neues immer an einer Probe-Version prüfen.»),
    im Arbeitsordner des Zweigs, alles committet; `--probe` zeigt nur, was es täte. Ist `quelle/` geändert, baut es in einem Wegwerf-Ordner eine
    Probe-Version und legt sie nur auf `vor-<name>` ab (Commit «Nur Vorlauf: …», nie übernehmen); sonst pusht es ohne Bau. Der eigene Zweig
    bleibt unverändert. Setzt der Zweig auf einer gebauten, noch nicht veröffentlichten Version auf (ihr Zweig `real-XYZ` liegt auf origin),
    erkennt es das und nimmt die nächste Nummer. Von Hand gepusht ohne Probe-Version: der Vorlauf ist gleich am Anfang rot und nennt diesen Befehl.
  - Ein Push auf `vor-<name>` lässt auf GitHub genau diese laufen (Workflow «Vorlauf», `vorlauf.yml` ruft `ci.yml` auf, Art «vorlauf»);
    warten: `CI_NAME=Vorlauf werkzeuge/ci_status.sh vor-<name> --warten --fehler`. Eigener Workflow: `release.py`, `ci_status.sh` und die
    Auswahl auf main sehen ihn nicht, er zählt **nie** für eine Veröffentlichung.
  - Rückschau auf 8 rote Läufe vom 20. bis 23.12.2026: 21 von 22 roten Tests waren dabei; der fehlende war ein Zeitlimit unter Last. Bei
    kleinen Änderungen 5 bis 45 Tests, bei einer ganzen Version rund zwei Drittel. Ein grüner Vorlauf heisst darum nicht «alles gut».
- **Startschutz für die grosse Prüfung** (Besitzer 24.12.2026, 22:35, Codewort): ein Zweig `real-*` mit «[voll]» wird nicht mehr von Hand
  gepusht, sondern im Arbeitsordner des Zweigs mit `python3 werkzeuge/gross_start.py --zweig real-xyz` (`--nur-pruefen` = ohne Push). Es
  pusht erst, wenn der Stand sauber ist, Landkarte / Themen stimmen, ein grüner Vorlauf zu genau diesem Inhalt da ist (gleicher Commit oder
  gleicher Git-Baum; rot ist rot, auch bei nur einem erwarteten Test) und `release.py --probe --vor-push` kein Rot zeigt. Danach prüft es
  den Push mit `git ls-remote` und nennt die Lauf-Nummer. «[voll]» darf schon beim Vorlauf in der Commit-Meldung stehen, er beachtet es nicht.
- **Ausgelassene Teile laut:** überspringt ein Test einen Teil, weil etwas fehlt (tkinter, Xvfb, Browser), meldet er es mit
  `ausgelassen.melden("Pi-Fenster", "tkinter fehlt")`: letzte Zeile «AUSGELASSEN: …», Ergebnis grün / rot unverändert. «OK» mit
  dieser Zeile heisst: dieser Teil ist **nicht** geprüft. `gross_start.py` zeigt solche Zeilen aus dem Vorlauf.
- **Zeiten im «St» rechnet ein Skript** (Besitzer 23.12.2026): `python3 werkzeuge/stand.py` zeigt laufende CI-Läufe mit Restzeit und die
  gemessenen Zeiten je Art; `--plan "arbeit 30-60, voll, release-mw"` rechnet offene Schritte zu einer Spanne «fertig HH:MM–HH:MM» (Schweizer
  Zeit), Arbeit und Warten getrennt, dazu die Reserve für einen roten Lauf. Nur die Arbeit ist geschätzt, das Warten gemessen (20 bis 80 %
  der letzten Läufe). Steht dort «zu wenig Daten» oder «offen», kommt genau das in den «St», keine erfundene Uhrzeit.
- **Zweite grosse Prüfung** (Besitzer 23.12.2026, 13:16; für Versionen nach MoveEye 5.25.0): ist seit der grünen grossen Prüfung nur der
  schon veröffentlichte Simulator dazugekommen, läuft die Art «kurz»: alle Grundprüfungen und alle Tests, in denen MoveEye und Simulator
  zusammenarbeiten (`ci_kurz.py gemeinsame_tests`: Thema «simulator», «Simulator · läuft», Tests, die Dateien der anderen Seite lesen);
  in jedem anderen Fall alles. Wortlaut und Bedingungen: `Release.md`.
- **Reiner Simulator-Stand** (Besitzer 23.12.2026): Ändert ein Zweig gegenüber main nur den Simulator (nichts in `quelle/`, `hardware/`,
  `games/`, keine gebaute Datei, keine CI-Datei), prüft `ci_auswahl.py` von selbst nur nach Thema. «[voll]» wirkt dort nicht und gibt
  oben in der Zusammenfassung einen Hinweis. Trotzdem alles: `werkzeuge/ci_status.sh <zweig> --start --voll`. Werkzeuge, die sonst
  niemand benutzt (z. B. `koepfe_paket.py`), zählen dabei zum Simulator.
- **CI in Gruppen** (ab Nov. 2026, nach Thema ab 06.12.2026): die Tests stehen in `werkzeuge/ci_tests.txt` – **neuer Test =
  eine Zeile dort** (`Gruppe | Limit | Nochmal | Themen | Befehl | Name`), `ci.yml` bleibt wie es ist. Jede `werkzeuge/*_test.py`
  muss dort stehen (in einer Gruppe oder in «hand» mit Grund), sonst ist `python3 werkzeuge/ci_lauf.py --pruefen` rot.
  **Themen** (Spalte 4, durch Komma, Liste im Kopf von ci_tests.txt / `ci_lauf.py THEMEN`): wofür der Test da ist (z. B.
  `erkennung,hardware`); «programm» = läuft bei jeder Änderung in quelle/ (Rauchtest, deutsche Lücken).
  Gruppen = parallele Jobs (Ziel höchstens ~10 Min. je Job, neu verteilt 13.12.2026 nach den gemessenen Zeiten in
  `werkzeuge/ci_dauer.json`): `basis`, `basis-2` (ohne Browser, laufen IMMER ganz), `kern` … `kern-7`, `rechte` … `rechte-4`,
  `live` … `live-3`, `daten` … `daten-5` (nur dort das Web-Paket der Offline-Karte: Karten-Tests bleiben in `daten*`),
  `spiele-1` … `spiele-3`, `simlive` (gegen einen laufenden Simulator), `pidienst`. Ein Test über ~9 Min. wird geteilt statt
  allein gelassen (z. B. `spiele_test.py --ohne wasnun --teil 1/2` und `--teil 2/2`); Themen bleiben möglichst in einer Gruppe
  (sonst starten bei einer Änderung mehr Jobs). Länger bleibt nur `roboter_test.gd` (~12 Min., Schritte bauen aufeinander auf). Tests dürfen frei zwischen den Web-Gruppen wandern (ffmpeg gibt es in jeder ausser den Spielen); neue Gruppe =
  Name in `ci_lauf.py GRUPPEN` und in der Ersatzliste der Matrix «web» in ci.yml (der Selbsttest prüft das), dazu
  `hp_helfer.py GRUPPEN_HP`. Lokal eine Gruppe wie im CI: `python3 werkzeuge/ci_lauf.py --gruppe live [--themen erkennung]`.
  **Was läuft**, entscheidet `werkzeuge/ci_auswahl.py` (Vergleich des ganzen Zweigs mit main; `--dateien …` zeigt es lokal):
  jede geänderte Datei → Themen (quelle/ nach den Wörtern im Namen, `THEMA_WORT`; Kern-Teile wie 010/020/410/450/500/550/640
  `KERN_QUELLE` = alles; `simulator3d/scripts`, Szenen, Modelle = simulator + sim-bewegung; `simulator3d/inhalte/gehaeuse/` und
  `hardware/` = nur gehaeuse; `games/` = spiele; ein Test = die Themen seiner Zeile …). Es laufen nur die Web-Gruppen mit einem
  Test dieser Themen, darin nur diese Tests (CI_THEMEN), die Godot-Tests der Themen (`THEMA_GD`: `roboter*`, `kit_*`,
  `frei_erkunden`, `person_tempo` = sim-bewegung, `werkstatt_*` = gehaeuse, sonst simulator) in **Paketen von ~10 Min.**
  (die langen zuerst, GitHub lässt nur ~20 Jobs gleichzeitig laufen), «Simulator · läuft» nur bei simulator. **Immer ALLES:**
  main (Nachtlauf, von Hand, jeder Push ausser nach einer Veröffentlichung – siehe unten), `integration`, `real-integrator-mw`,
  Änderungen an den CI-Dateien (`ci.yml`, `werkzeuge/ci_*`),
  «[voll]» in der Commit-Nachricht und **jede Datei ohne sichere Zuordnung**. Gebaute Datei, `moveeye_daten_*.zip`,
  `LANDKARTE.md`, Prüfstand-Ergebnisse, `feedback/` lösen allein nichts aus (nur die Grundprüfungen). Wanduhr vorher /
  nachher schätzen: `ci_auswahl.py --simulieren 20`, `--integration 10` (mit `werkzeuge/ci_dauer.json`). Übersprungenes steht
  mit «übersprungen, weil …» in der Zusammenfassung des Laufs; der Job «Ergebnis» ist der eine Haken (auf main rot, sobald
  irgendetwas übersprungen wurde – ausser Art «signier» / «geprueft», siehe unten). «1x» in der Liste = genau ein zweiter
  Versuch für Tests, die unter Last wackeln (wird als Warnung gemeldet).
  Die **Art** jedes Laufs steht in der Zusammenfassung der Auswahl («Art: voll · thema · signier · geprueft · doppelt · probe»,
  Ausgabe `art`; seit 23.12.2026 dazu «kurz» und im Vorlauf «vorlauf»); `release.py` entscheidet damit, ob ein Lauf für ein Release zählt (`docs/regeln/Release.md`).
- **Schnellere Releases ohne Qualitätsverlust** (Besitzer 22.11.2026, `ci_auswahl.py`):
  - **main:** jeder Push ALLES, dazu **jede Nacht ein voller Lauf** (`schedule` 01:37 UTC, eigene concurrency-Gruppe,
    ersetzt nie einen wartenden Push-Lauf). **Ausnahme ab 13.12.2026** (Besitzer: «Nach Veröffentlichung auf main nur
    Grundprüfungen + Signatur»): der Signier-Commit von `release.py` (erkannt an der Dateiliste, Inhalt grün) = Grundprüfungen +
    Job «Signatur» (Art «signier»); ein schon grün geprüfter Commit (Art «geprueft») = nur Grundprüfungen; beide ohne Export.
    Vorher lief nach jedem Release ein voller Lauf auf main (~47 Jobs, ~6,7 h Jobzeit; bei Sim zwei).
  - **Releases nur Sim / Gehäuse / Werkzeuge / Texte** (Besitzer 13.12.2026): CI nach Thema genügt (`release.py`), kein «[voll]»;
    vor MoveEye bleibt das volle CI Pflicht.
  - **Zwischenspeicher** (13.12.2026, Besitzer: «Zwischenspeicher (Pakete, Browser, Godot)»): fertige Python-Umgebung der
    Web-Jobs (`~/venv-ci`, Schlüssel: Runner-Abbild + Python + `ci_pakete.txt`; fehlt ein Paket, wird sie neu gebaut), Chromium
    und seine Systempakete (Schlüssel mit der Playwright-Version aus `ci_pakete.txt`), ffmpeg, Godot + Export-Vorlagen und
    `simulator3d/.godot` (Schlüssel über den ganzen Ordner `simulator3d`: genauer Treffer = kein Import, sonst Import wie bisher).
    Gemessen vorher: Einrichten je Job ~1,1 Min. (Checkout ~35 s ist der grösste Teil und lässt sich nicht zwischenspeichern).
  - **integration** (und der Release-Zweig `real-integrator-mw`): ab 06.12.2026 wieder **immer ALLES** (Besitzer), dazu auf
    integration der Export; ist derselbe Commit schon auf main, nur die Grundprüfungen. Die Auswahl nach Thema gilt für die
    Arbeitszweige (siehe «CI in Gruppen»); «[voll]» in der Commit-Nachricht oder von Hand mit Haken «alles» = alles.
  - **Von Hand** (`werkzeuge/ci_status.sh --start`, Actions → Run workflow): ab jetzt nach den Regeln, der Haken «alles» ist ab
    Werk aus; alles = `werkzeuge/ci_status.sh <zweig> --start --voll`.
  - `kern` ist geteilt in **`kern` + `kern-2`** (allein 28 Min., bestimmte die Wanduhr; jetzt je ~14 Min., die Wanduhr ~20
    statt ~31 Min.). Lokal: `python3 werkzeuge/ci_auswahl.py --integration 10` (letzte Stände von main als integration, mit
    geschätzter Zeit), `--selbsttest`.
  - Chromium-Systempakete liegen als .deb im Cache (`werkzeuge/ci_chromium.sh`, Schlüssel = Runner-Abbild + Playwright): fehlt
    nichts, läuft kein apt.
  - **Spuren im Job** (Besitzer 18.12.2026: «volles CI schneller, ohne weniger zu prüfen»; vorher 54 Jobs, ~28 Min. Wanduhr,
    GitHub rechnet nur ~20 Jobs gleichzeitig): ein Job hat 4 Kerne, die Tests liefen nacheinander (~70 % frei, Godot ~90 %).
    Jetzt laufen in jedem Web-Job **2 Tests gleichzeitig** (`ci_lauf.py --spuren 2`, in ci.yml `CI_SPUREN` = `ci_auswahl.py
    WEB_SPUREN`; mit 3 war die CPU voll und zeitkritische Tests wurden rot) und in jedem
    Godot-Paket **5** (`werkzeuge/ci_godot.py`, ersetzt die Schleife in ci.yml, gleiche Regeln), jeder in **eigener Spur**
    (`werkzeuge/ci_spur.sh`: eigener Netz-Namensraum = eigenes localhost / eigene Ports, Internet über NAT, eigenes /tmp; gleicher
    Benutzer, gleiche Umgebung). Die Web-Gruppen bleiben wie sie sind (Themen, `ci_tests.txt`), werden aber zu Jobs **gebündelt**
    (`ci_auswahl.py web_jobs`, Ausgabe `web_jobs`, z. B. «kern,kern-2»; Ziel ~13 Min. je Job (Spuren + ALLEIN) wie das längste Godot-Paket,
    Spiele nur unter sich),
    die Godot-Tests in Paketen mit Spuren (`gd_pakete`: «spuren» = «a b|c|d»), die 5 USB-Prüfungen in einem Job. Zeiten in
    `ci_dauer.json` («web_spur» = in 2 Spuren gemessen). Tests, die nur mit dem Job für sich bestehen (Zeit im Browser: Doppeltipp,
    Animationen, «nichts liegt darüber» beim Einblenden, Karten mit WebGL – je mindestens einmal rot in einem Lauf mit Spuren),
    stehen in `ci_lauf.py ALLEIN` und laufen nach den Spuren allein wie bisher (werkstatt_solo, mehrstil, animation,
    untermenues_wie_radio, dateimanager, bergkarte, sim_intern, claude_sprechmodus, karte_3d). Die Gruppen `daten-2` und `daten-5` (Karten mit WebGL) laufen ganz ohne Spuren
    nacheinander wie früher (`ci_lauf.py OHNE_SPUREN`, Besitzer 19.12.2026; am 24.12.2026 aus `daten-2` (25–36 Min.) geteilt: `daten-2` Höhe, 3D,
    Ebenen, Wetter, Stil ~15 Min., `daten-5` Trinkwasser, Tour, Umsehen, Vollbild ~16 Min.). Ein neuer solcher Test: dort eintragen, die Spuren nicht abschalten. Lokal und auf dem HP ohne `--spuren` wie bisher nacheinander; ohne sudo /
    netns fällt es laut auf «nacheinander» zurück. Ein Test, der unter Last wackelt: die Ursache beheben (wie unten), nicht die
    Spuren abschalten. Die Basis-Gruppen laufen weiter nacheinander.
  - **Hängender Checkout** (25.12.2026: viermal blieb `git fetch` 20 bis 37 Min. stehen, kein Testfehler): in `ci.yml` (damit auch im
    Vorlauf), `sim_pi.yml` und `ps5_bruecke.yml` besteht jeder Checkout aus drei Schritten: «Quelltext holen» (Grenze 6 Min.,
    `continue-on-error`), nur nach einem Misserfolg «Hängendes git beenden» (unter Linux überlebt es die Grenze und schreibt sonst in den
    zweiten Versuch) und «Quelltext nochmals holen» (Grenze 10 Min.; scheitert er, ist der Job rot).
    Normal 15 bis 125 s, längster von 1219 gemessenen 191 s. Neuer Job: alle drei übernehmen, gleiches `with:`;
    `ci_auswahl.py --selbsttest` prüft es. Keine lokale Action: sie wäre erst nach dem Checkout da.
  - Wackelnde Tests: die Ursache beheben (auf den Zustand warten statt einmal lesen / feste Wartezeit, eigener Port / Ordner),
    nicht «1x» oder ein längeres Limit. «1x» steht nur noch, wo die letzten 200 Läufe einen zweiten Versuch zeigen.
- `python3 -m py_compile` und JavaScript-Prüfung (`node --check` der gerenderten Seiten).
- Programm mit simulierter Kamera starten (`open_source` ersetzen) und mit Playwright prüfen:
  Handy hoch (390 × 844) und quer, PC; keine JS-Fehler; Bildschirmfotos ansehen.
- Echte Prozess-Tests für Neustart/Pause/Update (`os.execv`, gleiche PID).
- Fenster ohne Bildschirm: Xvfb, oder notfalls ein Tkinter-Ersatz (nur Rauchtest).

## HP-Testweg (drei Testrechner)

Tests dürfen auf drei Geräten rechnen: alter HP (`hp`), HP-Laptop (`laptop`), Tablet (`tablet`). Workflow `.github/workflows/hp_helfer.yml`
(Besitzer 15.11.2026; drei Geräte und **ohne Ablaufzeit** seit 28.12.2026, Nr. sim-51).
- **Schalter:** auf jedem Gerät «Tests erlaubt: Ein / Aus». Er bleibt, bis der Besitzer ihn umstellt, und er allein entscheidet. Bei «Aus» ist
  das Gerät für Tests nicht da; ein laufender Test bricht ab («Gerät weg?») und wird vom Chat **neu gestartet** (`ci_status.sh hp-test/<name> --start`).
  Laptop und Tablet rechnen nur am Strom.
- **Gerät wählen:** eine Zeile `geraet: hp | laptop | tablet | frei` in `hp_test.txt`; ohne sie `frei` = das nächste freie. Ein Test pro Gerät,
  weitere warten. Nimmt 20 Min. lang keines an, bricht der Wächter ab.
- **Tablet nur leichte Tests:** Gruppen `basis`, `basis-2` und ihre einzelnen Skripte, nie Bilder, Browser, Godot oder Langzeit (`leicht()` in
  `hp_helfer.py`). `frei` gibt ihm von selbst nur solche.
- **Vergleiche alt gegen neu immer auf demselben Gerät:** beide Messungen in EINE `hp_test.txt` oder beide Male dasselbe `geraet:` nennen. Das Gerät
  steht in der Zusammenfassung des Laufs («Gerechnet auf …»). Messreihen, die schon laufen, bleiben auf `geraet: hp`.
- **Stand fürs Büro** (Nr. sim-54): Jeder Ablauf mit einem Testrechner bindet `testrechner_stand.yml` zweimal ein (`phase: beginn` und `ende`). Ein Rechner
  von GitHub schreibt dann `hp.json` / `laptop.json` / `tablet.json` auf den Zweig `testrechner-stand` (frei, test, nebenbei). Der Zweig ist öffentlich:
  Der Testname ist der Name nach `hp-test/`, darum dort nichts Privates. Ein neuer Ablauf ohne die beiden Aufrufe macht `testrechner_stand.py --selbsttest` rot.
- Dauerrechnen, Erkennungstest, Prüfstand und Bilder/s laufen weiter nur auf dem alten HP. Die grosse Prüfung vor dem Veröffentlichen bleibt bei GitHub.
- **Starten:** der Zweig muss main mit `hp_helfer.yml` enthalten (`git merge origin/main`), dann
  `git push origin HEAD:hp-test/<name>` (`<name>`: A-Z a-z 0-9 . _ -). Was läuft: `hp_test.txt` im Wurzelordner des Zweigs
  (eine Zeile pro Befehl, nur `python3 werkzeuge/….py …`, `python3 werkzeuge/ci_lauf.py --gruppe X`, `godot werkzeuge/…_test.gd`,
  keine Shell – Regeln im Kopf von `werkzeuge/hp_helfer.py`); ohne die Datei die Gruppen wie im CI (`ci_auswahl.py`: basis +
  was die Änderung betrifft). Höchstens 50 Min. pro Lauf – lieber gezielt wenige Gruppen / Tests.
- **Ergebnis:** `werkzeuge/ci_status.sh hp-test/<name> --warten --fehler` (Exit 0 = grün; Protokolle und Bildschirmfotos als
  Artefakt «hp-test-<name>-<nr>»). Ein Gerät rechnet einen Job aufs Mal: Warten in der Schlange ist normal. Kein Lauf nach
  dem Push? `werkzeuge/ci_status.sh hp-test/<name> --start`.
- **PS5-Brücke Linux** (Sim 3.110.0): `python3 werkzeuge/ps5_bruecke_hp_check.py` in `hp_test.txt` meldet Sitzungsart (X11 / Wayland),
  ob `/dev/uinput` beschreibbar ist, mss / Xlib / evdev / gi, chiaki-ng und ob die Brücke startet und `/frame.jpg` liefert (Exit 0 = Bild kommt).
- `hp-test/*`-Zweige werden **nie gemergt** (auch `hp_test.txt` nicht in den Arbeitszweig übernehmen); der Integrator
  löscht sie danach (`git push origin --delete hp-test/<name>`). **Ab 22.11.2026 automatisch:** Workflow «Zweige aufräumen» (`aufraeumen.yml`) löscht jede Nacht
  `hp-test/*`-Zweige ohne laufenden Lauf, deren letzter Commit älter als 6 h ist; von Hand (Actions → «Zweige aufräumen» →
  «Run workflow») auch `auftrag-*` und – angehakt – erledigte `einsendung/*` (nur mit `eingang/erledigt/<name>` auf main, 12.12.2026), mit Alter in Stunden und «nur anzeigen». Grün auf einem Testrechner ersetzt nicht das CI auf GitHub.
