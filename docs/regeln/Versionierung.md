# MoveEye – Versionierung (drei Spuren, Zusatzdatei, Brücke)

Ausgelagert aus `CLAUDE.md` (12.12.2026, Besitzer: «nichts geht verloren, nur verschoben»). Gilt verbindlich wie `CLAUDE.md`;
bei Widerspruch gilt `CLAUDE.md` (Kurzfassung oben dort).

## Versionierung: drei Spuren (Entscheid des Besitzers 03.11.2026, gilt bis zum Zusammenführen)

- **Drei Spuren im selben Repository, jede mit eigener Nummer**, veröffentlicht wird nur die geänderte Spur (kein Sim-Export,
  kein Bausatz ohne Grund). Berichte immer mit Vorsilben: «MoveEye 3.56.0 · Sim 3.55.4 · Gehäuse 5.3.1»
  (`python3 werkzeuge/versionen.py --spuren`).
  - 📷 **MoveEye 3.x**: `APP_VERSION` (Teil 010) + Eintrag in `versions.json` (signiert).
  - 🎮 **Simulator** (eigene Nummer, weiter ab 3.55.x): `VERSION` in `simulator3d/scripts/main.gd`, `simulator3d/version.json`
    (`ver`, Brücke `version`, Block `linux`, optional `mw_min`), Block `NEU IN X.Y.Z` in `simulator3d/Lies mich.txt`; signiert
    als Block `"sim"` in `versions.json`.
  - 🧩 **Gehäuse v5.x**: `"version"` in `hardware/gehaeuse/bau.json` (X.Y oder X.Y.Z), Release `geh-X.Y.Z` mit dem Bausatz.
- **Pausiert bis zum Zusammenführen:** «eine Nummer für alles» (ab 3.0.0), MoveEye = Sim angleichen, Kamera/Gehäuse überall
  nachziehen, Bausatz und Homepage-Prüfung bei jedem Release. **Weiter gültig:** Sicherheit, Signatur (gleicher Schlüssel,
  gleiches Verfahren), «So testest du», Name «Elektro», Fragebogen-Regeln. Am Schluss (Zusammenführen): gemeinsame Nummer +
  grosser Konzept-Check; dann diesen Abschnitt zurück auf «eine Nummer» stellen.
- **Zählen** (jede Spur für sich): neue Funktion = zweite Zahl +1, reine Fehlerkorrektur = dritte Zahl +1, grosser Sprung = erste
  Zahl +1. Jede Zahl höchstens 3 Ziffern (Update-Muster der Geräte). Keine Nummer wird je kleiner.
- **Verträglichkeit statt gleicher Nummer:** `SIM_MIN` (Teil 545, geht als `sim_min` im Zustand an den Simulator) und `MW_MIN`
  (`simulator3d/scripts/abgleich.gd`, geht als `mw_min` in `/info` und in `version.json`) nennen die älteste Version der
  anderen Spur, mit der es geht. Das Versions-Paar (Teil 639zb / `abgleich.gd`) warnt nur darunter. Erhöhen, wenn sich die
  Schnittstelle (`simulator3d/schnittstelle.json`, Teil 558 / `schnittstelle.gd`) so ändert, dass die ältere Seite nicht mitkommt.
- **Simulator für /sim und den HP aus der signierten Liste:** `make_manifest` (Teil 390, `bauen.py --signieren` oder
  `--nur-signieren`) schreibt `"sim": {"ver", "win": {file, size, sha256, ver, sig}, "linux": {…}}` in `versions.json`;
  Signatur wie bei den Programmdateien (Ed25519 über `MotionWatch|ver|file|sha256`). MoveEye (Teil 300 `sim_manifest_take`)
  nimmt nur einen richtig signierten Eintrag für genau diese Datei und nie eine ältere Nummer, sonst die eingebettete
  `SIM3D` / `SIM3D_LINUX` (Rückfall = Simulator des eigenen Releases). `moveeye-hp-update` (HP_FASSUNG 3) holt die Sim-Nummer
  ebenso aus dem Block `sim` und merkt MoveEye- und Sim-Nummer getrennt. **Alt:** MoveEye vor diesem Umbau kennt nur die
  eingebettete Prüfsumme – nach einem Sim-Release allein liefert es /sim erst nach dem eigenen Update wieder.
- **Simulator-Anhang (Besitzer 12.11.2026, «Ablage entlasten»):** ab der Version **nach Sim 3.67.2** kommen Windows- und
  Linux-Paket nicht mehr ins Repository (103 MB pro Version, git kann sie nicht vergleichen), sondern wie das Pi-Paket als
  Assets an den Release `sim-X.Y.Z` (Workflow «Sim-Pakete», `sim_pi.yml`; nie «latest»). **Die Pakete von Sim 3.67.2 bleiben
  für immer** unter `simulator3d/MotionWatch3D_Simulator.zip` / `MoveEyeSim3D_Linux.zip` liegen (wie die Brücke 3.0.2) und
  in `version.json` (oberste Felder, `linux`) und `versions.json` (`sim.win`, `sim.linux`) **eingefroren**: alte Simulatoren,
  alte MoveEye und ein alter HP holen sie wie bisher und kommen von dort weiter (zwei Schritte). Die neuste Version steht in
  `version.json` unter `anhang` {ver, version, notes, mw_min, win / linux: {file `simulator3d/anhang/…`, ver, size, sha256,
  url}} und signiert in `versions.json` unter `sim.anhang`. Regeln überall gleich (Teil 300, `update.gd`, `hp_update.sh`):
  eigener Dateiname, die Adresse muss genau `…/releases/download/sim-<Nummer>/<Name>` sein, das neuere gültige Paket gewinnt,
  ein Anhang, der nicht stimmt, wird nie benutzt. Werkzeuge: `werkzeuge/sim_anhang.py holen X.Y.Z` (Assets holen, nachrechnen,
  nach `simulator3d/anhang/`, `.gitignore`), `versionen.py --anhang-json X.Y.Z "Notiz"`, `bauen.py --nur-signieren` (behält
  eine gültige Signatur, wenn die geholte Datei wieder weg ist); `sim_anhang.py pfad linux` gibt Workflows das neuste Linux-Paket.
  **Zurück ins Repository** (Asset-Weg gestört): eine **neuere** Sim-Nummer wie früher exportieren und packen,
  `MW_SIM_IM_REPO=1 versionen.py --sim-json …` (schreibt `version.json` ohne `anhang`), signieren, beide ZIP committen –
  kein Gerät braucht dafür ein Update. Tests: `werkzeuge/sim_anhang_test.py`, `sim_anhang_test.gd`, `hp_update_test.sh` Teil 6.
- **Gehäuse-Daten** in MoveEye (Teil 639v) und im Simulator (`werkstatt_daten.gd`, Modelle) kommen mit deren nächstem Release
  (`gehaeuse_bauen.py --sim`); der Selbsttest meldet abweichende Gehäuse-Daten bis dahin nur als Warnung.
- **In MoveEye eingebettet** (dann braucht es auch ein MoveEye-Release): `simulator3d/ui_gemeinsam.json`,
  `simulator3d/fehler_katalog.json` (`bauen.py --pruefen` schlägt sonst fehl).
- **Dateiname bleibt** `webcam_bewegung_X_Y_Z.py`: alte Geräte suchen genau dieses Muster (`VFILE_RE`, Signatur über Version +
  Dateiname). Pro Hauptversion X.Y nur die neueste Datei, höchstens 10 Hauptversionen.
- **Brücke für alte Simulatoren:** sie lesen in `simulator3d/version.json` nur `version` und vergleichen «3D-A.B» als Zahlen.
  Darum steht dort immer `"version": "3D-(X+2).Y.Z"` zur Sim-Nummer `"ver": "X.Y.Z"` (3.55.4 → `3D-5.55.4`). Neue Simulatoren und
  MoveEye lesen `ver` und rechnen «3D-A.B» als (A−2).B (`simulator3d/scripts/versionen.gd`, `sim_vkey()` in Teil 300, `vnum`
  im Web-JS, Teil 470). Dieses Feld nie weglassen und **nie kleiner** werden lassen (`versionen.py --pruefen` prüft es).
- **Grösse:** Geräte bis 2.98.x nehmen nur Programmdateien bis 8 MiB an. Ab 3.0.0 gilt 32 MiB (`UPD_MAX_BYTES`, Teil 390).
- **Zusatzdatei**: `bauen.py` lagert grosse Literale
  (Web-Seiten, JavaScript, Bilder als base64, Übersetzungen fr/it/rm, ältere Einträge der Änderungsliste) in
  `moveeye_daten_X_Y_Z.zip` neben `webcam_bewegung_X_Y_Z.py` aus; `quelle/` bleibt unverändert. Die Hauptdatei kennt die
  SHA-256 der ZIP (`ZD_SHA256`, Teil 012) – die Signatur der Hauptdatei bürgt so auch für die ZIP; zusätzlich steht sie mit
  eigener Signatur unter `"data"` in versions.json. **Beide Dateien gehören zusammen ins Repository** (`git add` beider).
  Ohne ZIP startet MoveEye im Kern (Kamera, Erkennung, Alarm, Push, Fenster; Web-Seiten zeigen «Zusatzdaten fehlen – Update»)
  und holt sie über dieselbe Update-Quelle (Teil 397), dann ein Neustart. **Schlank (ab 3.59.0):** statische Inhalte schon
  ab 1 KiB in die ZIP, `_HX…`-Tabellen behalten nur Deutsch (Alarm, Push, Schutz …) oder nur die englischen Schlüssel; Tabellen,
  die das Programm nur mit `hx_register(…)` einträgt, stehen seit 24.12.2026 ganz in der ZIP (ohne ZIP Englisch wie vorher; darum in
  `quelle/` beim Laden `DE.get(k, k)`, nie `DE[k]`), die gebaute Datei ohne Kommentare / Docstrings und mit Tabs
  (gleiche Zeilennummern; Originalzeilen in der ZIP, `zd_source()`). Hauptdatei: Warnung ab 4 MiB, Abbruch ab 5 MiB
  (`bauen.py`, `versionen.py --pruefen`), äussere Grenze 8 MiB für Geräte bis 2.98.x. Tests: `werkzeuge/zusatzdaten_test.py`,
  `werkzeuge/update_uebergang_test.py`. **Regel für Helfer (Hauptdatei kleiner, Nov. 2026):** grosse Daten (Web-Seiten, JS,
  CSS, SVG, Tabellen, lange Texte) als **ein Literal auf oberster Ebene** schreiben (`NAME_PAGE` / `_HTML` / `_JS` / `_CSS`
  ab 1 KiB, andere ab 4 KiB; nicht in einer Funktion, nicht mit `+` oder f-Text gebaut) – dann lagert `bauen.py` sie von
  selbst aus; was ohne ZIP gebraucht wird (Start, Anmelden, Schutz, Alarm, Update, Reparatur), bleibt in der Hauptdatei.
  Prüfen: jeder Bau zeigt «Grösse: … Luft bis zur Warnung», `bauen.py --groessen` zeigt, was mit welchem Grund bleibt;
  `werkzeuge/hauptdatei_groesse_test.py` (CI «basis») wird rot unter 150 KiB Luft (`GROESSE_LUFT`). Die Funktionen
  `…_selftest` stehen als Quelltext in der ZIP (`ZD_PRUEFCODE`, `_zd_fn` in Teil 012): nur für «--self-test», nie im Betrieb
  aufrufen (sonst bleibt die Funktion in der Hauptdatei). **Programmtext in der ZIP (Nov. 2026, «Blinki fragen» 639zzzzk):**
  der ganze Programmtext eines Teils darf als **ein** Literal `NAME_PY = r'''…'''` auf oberster Ebene stehen, danach
  `zd_exec(NAME_PY, "<teil>.py")` (Teil 639zzzzk_blinki_kern). Der Text kommt nur über `_zd` (also nur aus einer ZIP, deren SHA-256
  zu `ZD_SHA256` passt), `compile` mit dem echten Dateinamen + linecache (lesbare Tracebacks). **Nur für Funktionen, die nicht zu
  Start, Schutz, Alarm, Update oder Reparatur gehören** – ohne ZIP fehlen sie einfach; was ohne ZIP gelten muss (z. B. Geheimnis-
  Schlüssel in `USER_SETTINGS_DENY`, Rückfall-Funktionen, die andere Teile aufrufen) bleibt ausserhalb des Literals. Code aus der
  ZIP **umhüllt keine** Funktion von Schutz / Alarm (Knöpfe, Klatschschalter, QR-Befehle): dort steht ein kleiner Haken in der
  Hauptdatei, der erst nach dem alten Ablauf und in `try` die ZIP-Funktion ruft (Beispiel Stufe 3: 163a `led_button_event`,
  250 `clap_action`, 639zzp `qrk_exec` → `blinki_listen`). Prüfung:
  `werkzeuge/ki_test.py` kompiliert jedes `…_PY`-Literal und prüft Texte fr / it / rm, doppelte Namen (Wrapper nur mit Alias), alte Namen.
  **Ablage entlasten (Nov. 2026):** `daten.json` steht **ungepackt** in der ZIP
  (`ZD_GEPACKT = False` in `bauen.py`, rund 10 MB statt 4.9 MB): git speichert so pro Version nur den Unterschied
  (rund 0.1 MB statt 4.9 MB; `werkzeuge/ablage_test.py` misst es). Nicht wieder packen, die ZIP nie von Hand neu packen.
  Die Geräte nehmen die Programmdatei von der Adresse `url` ihres Eintrags (seit 2.98.x) und suchen die ZIP **daneben**;
  `data.url` lesen sie nicht. Ab der nächsten Version findet eine MoveEye ohne ZIP sie auch über ihren eigenen Eintrag
  (`_zd_entry_urls`, Teil 397) – vorbereitet, **nicht in Gebrauch**: alles liegt weiter neben `versions.json`
  (`update_uebergang_test.py` Teil U stellt die andere Ablage mit lokalen Servern nach).
- **Brücke**: `webcam_bewegung_3_0_2.py` (eine Datei unter 8 MiB, ohne Zusatzdatei) bleibt
  **für immer** im Repository und in versions.json (`"bridge": true`, `BRUECKE` in `versionen.py`, `UPD_BRIDGE` in Teil 397).
  Beim Aufräumen («höchstens 10») nie löschen – `python3 werkzeuge/versionen.py --aufraeumen` lässt sie stehen (sie zählt mit).
  Wäre eine Hauptdatei je über 8 MiB, schreibt `--make-manifest` `"needs": "3.0.0"` in ihren Eintrag: Geräte ab dieser Fassung
  nehmen dann zuerst die Brücke und danach die neueste (`update_pick`, Teil 397). Ältere Geräte (2.98.x bis zur letzten Version ohne Zusatzdatei) wählen immer die
  neueste – für sie ist die 8-MiB-Grenze der Hauptdatei die eigentliche Sicherung, 3.0.2 von Hand in der Liste der Rückweg.
- **Prüfen:** `python3 werkzeuge/versionen.py --pruefen` prüft jede Spur für sich (Exit 1 nur bei Problemen: Brücke / Nummer
  kleiner, Minimum der anderen Spur nicht erfüllt, Grösse, Brücken-Datei) und **warnt**, wenn Dateien einer Spur seit ihrem
  letzten Release geändert sind, die Nummer aber nicht. Tests: `werkzeuge/versionen_spuren_test.py`, `werkzeuge/sim_manifest_test.py`.
