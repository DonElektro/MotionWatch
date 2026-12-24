# MoveEye – Release-Ablauf

Ausgelagert aus `CLAUDE.md` (12.12.2026, Besitzer: «nichts geht verloren, nur verschoben»). Gilt verbindlich wie `CLAUDE.md`;
bei Widerspruch gilt `CLAUDE.md` (Kurzfassung oben dort).

- **Release-Ablauf** (nur der Integrator, Schlüssel nur beim Besitzer; Werkzeuge ausserhalb des Repositorys: `rel_mw.sh`,
  `rel_sim.sh`, `rel_geh.sh`, `pub.sh`; die alte `rel_kette.sh` nur noch mit `ALTE_KETTE=1`):
  - **Veröffentlichen NUR über `werkzeuge/release.py`** (Besitzer 09.12.2026 17:30, alle drei Spuren; die `rel_*.sh` /
    `pub.sh` nicht mehr direkt): `python3 werkzeuge/release.py --zweig real-x --commit <gemeldeter Commit> --schluessel <Datei>`
    (Sim dazu `--notiz "…"`, Gehäuse ohne Schlüssel), vorher `--probe` (schreibt nichts, zeigt jeden Schritt und was rot wäre).
    Hält beim ersten Rot hart an: Geheimnis-Scan des Commits → Spur + «nur eine Version unterwegs» → **grünes CI genau dieses
    Commits, je nach Spur** (Besitzer 13.12.2026, siehe unten) → main nur per fast-forward → Signieren (danach nur
    `versions.json`, Sim auch `simulator3d/version.json` geändert) → `release_pruefen.py --ohne-ci` → Push → CI des
    Signier-Commits auf main beobachten (Rot = laut, Exit 4; blockiert nicht, weil der Inhalt grün war) → «Zuletzt
    veröffentlicht: MoveEye … · Sim … · Gehäuse …». Nie Befehle mit «;» an einen Push hängen. Test: `release_skript_test.py`.
  - **Bündeln** (Besitzer 15.12.2026): Kleine MoveEye-Änderungen werden gesammelt und gemeinsam mit EINEM vollen CI
    veröffentlicht, statt jede einzeln. Ausnahme: Der Besitzer sagt ausdrücklich, dass er es schnell braucht («schnell») →
    eigenes Release sofort. (Ergänzt «Je Spur eine Version unterwegs» und «volles CI vor MoveEye», CLAUDE.md Regel 4 / 5.)
  - **Welches CI vor dem Release** (Besitzer 13.12.2026, Fragebogen: «Vor einer MoveEye-Veröffentlichung: Voller Test bleibt
    Pflicht», «Sim-/Gehäuse-/Werkzeug-/Text-Releases nur nach Thema»): `release.py` liest die Art des Laufs aus dem Job
    «Auswahl» (Zeile «Art: …», `ci_auswahl.py ARTEN`).
    - 📷 **MoveEye dabei** (allein, Stufe 1 oder zusammen mit dem Gehäuse): **volles** CI (Art «voll»; fehlt es, startet es
      `ci_status.sh <zweig> --start --voll`). Ein Lauf nach Thema zählt nicht.
    - 🎮 / 🧩 / 🔧 / 📝 **nur Sim, nur Gehäuse, nur Werkzeuge (`--spur keine`), reine Texte**: grünes CI **nach Thema** genügt
      (Art «thema»: betroffene Gruppen + Grundprüfungen, verglichen mit main; ein voller Lauf zählt auch). Fehlt es, startet es
      einen Lauf nach den Regeln (`--start` ohne `--voll`). Nie zählen «doppelt» (gleicher Commit wie main) und «probe».
    - **Zweite grosse Prüfung** (Besitzer 23.12.2026, 13:16; für Versionen nach MoveEye 5.25.0): «Hat eine MoveEye-Version ihre grosse
      Prüfung bestanden und ist seither nur der schon veröffentlichte Simulator dazugekommen, genügen vor dem Veröffentlichen alle
      Grundprüfungen und alle Tests, in denen MoveEye und Simulator zusammenarbeiten; in jedem anderen Fall läuft nochmals alles.»
      So geht es: `origin/main` einmischen, wie bisher mit «[voll]» pushen; `ci_auswahl.py` erkennt den Fall und startet die Art «kurz».
      Geprüft wird: grünes **volles** CI eines früheren Commits des Zweigs; seither nur Dateien, die allein dem Simulator gehören und
      gleich sind wie auf main; in `versions.json` nur der Block `sim`. Eine gemeinsame Datei (`GEMEINSAM` in `werkzeuge/ci_kurz.py`),
      etwas von MoveEye, ein anderes Werkzeug oder eine CI-Datei: alles. `release.py` prüft die Bedingungen selber nochmals mit git.
      Vorher fragen: `python3 werkzeuge/ci_kurz.py <Commit der grossen Prüfung> <neuer Commit>`. Ausschalten: `AN = False` dort.
    - Der neueste fertige Lauf, der zählt, entscheidet (rot bleibt rot, auch wenn ein älterer grün war).
  - **CI auf main nach dem Release** (Besitzer 13.12.2026: «Nach Veröffentlichung auf main nur Grundprüfungen + Signatur»):
    `ci_auswahl.py` erkennt den **Signier-Commit** an seiner **Dateiliste** (genau ein Elternteil, nur `versions.json` /
    `simulator3d/version.json`, nur geändert – dieselbe Liste `SIGNIER_DATEIEN` wie `release.py` / `release_pruefen.py`) und
    verlangt ein grünes CI seines Inhalts-Commits: dann laufen nur die Grundprüfungen (basis, basis-2, Simulator-Texte) und der
    Job «Signatur» (Selbsttest MIT Signaturen, `versionen.py --pruefen`), ohne Export. Ein Push eines schon grün geprüften Commits
    (z. B. der Inhalt von Sim / Gehäuse / Werkzeugen, den `release.py` vor dem Signieren nach main schiebt) = nur Grundprüfungen.
    Alles andere auf main, von Hand und **jede Nacht: ALLES** (Nachtlauf 01:37 UTC). Ist der Nachtlauf rot: sofort melden,
    Fehler beheben, neue Version.
  - **Signierte Simulator-Einträge gehen nie still verloren** (23.12.2026; «sim.pi» fehlte ab 5.26.0): liegt das Pi-Paket nicht
    lokal, behält `make_manifest` den bisherigen, gültig signierten Eintrag, wenn er genau zu `version.json` «pi» passt; sonst steht
    «WARNUNG: «sim.pi» … FEHLT» in der Ausgabe von `bauen.py`. `release_pruefen.py` ist rot, sobald ein signierter Eintrag von
    origin/main (`win`, `linux`, `pi`, alle unter `anhang`) im neuen Stand fehlt.
  - **Veröffentlichtes nie neu bauen** (Besitzer 07.12.2026): `bauen.py --neue-version` bricht ab, wenn eine Datei aus
    versions.json (Programmdatei oder Zusatz-ZIP) nicht mehr zu ihrer signierten Prüfsumme passt – meist hat ein gemergter
    Helfer-Zweig die damals aktuelle Version neu gebaut; dann `git checkout origin/main -- <dateien>` und neu starten.
    **Ab Übergaben P2 (07.12.2026) überall:** jeder Bau (`bauen.py` ohne Argumente, `--signieren`, `--neue-version`) schreibt
    nie eine Datei aus versions.json mit anderem Inhalt (Abbruch, nichts geschrieben); `--signieren` / `--nur-signieren`
    signieren nur Nummern aus versions.json (unverändert) und `APP_VERSION`, Name = Nummer, sonst Abbruch vor
    `--make-manifest`; `bauen.py --pruefen` und `update_uebergang_test.py --nur stand` sind auf **jedem** Zweig rot, wenn
    eine veröffentlichte Datei abweicht. Folge für Helfer: Änderungen in `quelle/` brauchen eine **neue Nummer**
    (`--neue-version`), nie einen Neubau der veröffentlichten Datei. Ausnahme nur bewusst: `MW_BAU_VEROEFFENTLICHT=1` (laut).
  - **CI an den Commit binden** (Übergaben P3, 07.12.2026): `ci_status.sh <commit> --warten` zählt nur den Lauf GENAU
    dieses Commits (Zweig = sein Kopf auf origin, `--sha` bindet fest); kein Lauf innert `--frist` (5 Min.) → Exit 2, hängt
    über `--max-min` (90) → Exit 3, `startup_failure` → rot. Vor dem Signieren: nach dem letzten `git merge origin/main`
    pushen und auf genau diesen Commit warten. Übernommen wird nur der gemeldete Commit (`git merge <sha>`), nicht der Zweigkopf.
  - 📷 **MoveEye allein:** `bauen.py --version X.Y.Z --neue-version "Was neu ist"` (bettet den aktuellen Simulator als
    Rückfall ein), `versionen.py --pruefen`, `bauen.py --signieren …` (schreibt auch den Block `sim`), Selbsttest, Rauchtest,
    committen, pushen. Kein Sim-Export, kein Bausatz.
  - 🎮 **Simulator allein, ab der Version nach 3.67.2 (Simulator-Anhang):** Nummer in `main.gd`, `NEU IN X.Y.Z`, `UEBERGABE.md`,
    `versionen.py --neu-data`; committen, main pushen (kein Export, keine ZIP) → Workflow «Sim-Pakete» (`ver=X.Y.Z`, Probe aus)
    → `sim_anhang.py holen X.Y.Z`, `pi_asset.py holen X.Y.Z`, `versionen.py --anhang-json X.Y.Z "Notiz"`,
    `bauen.py --nur-signieren …`, Selbsttest; `version.json` + `versions.json` committen, pushen. Bis 3.67.2 wie folgt:
  - 🎮 **Simulator allein:** `VERSION := "X.Y.Z"` in `main.gd`, Block `NEU IN X.Y.Z` in «Lies mich», Kopf von `UEBERGABE.md`;
    exportieren (Windows + Linux), ZIP + Linux-Paket, `versionen.py --neu-data`, `versionen.py --sim-json X.Y.Z "Notiz"`,
    dann `bauen.py --nur-signieren …` (baut nichts, die MoveEye-Datei bleibt Byte für Byte; Block `sim` neu signiert),
    Selbsttest, committen, pushen. Der Prüfstand läuft auch bei einer neuen Sim-Nummer.
  - 🧩 **Gehäuse allein:** `"version"` in `bau.json` erhöhen, `bau_pruefen.py` (nach Freigabe `--festhalten`), committen,
    pushen: der Workflow «Bausatz» baut den Release `geh-X.Y.Z` mit der neusten signierten MoveEye
    (`releases/latest/download/MoveEye_Bausatz.zip` bleibt). Kein MoveEye-Bau, kein Signieren.
  - *(erledigt, nur noch Geschichte)* **Erstes Mal nach dem Umbau** (Reihenfolge zählt): zuerst MoveEye mit der neuen Prüfung (zusammen mit einem Sim-Paket, das
    das neue `hp_update.sh` enthält: `rel_sim.sh … SIGNIEREN=0`, dann `rel_mw.sh`), erst danach Releases einer Spur allein.
  - **Projektschalter «Projekt veröffentlicht»:** Beim Veröffentlichen `projekt_veroeffentlicht` auf `true` setzen
    (`simulator3d/ui_gemeinsam.json`, oberste Ebene; gilt für MoveEye und Simulator, danach `bauen.py` bettet sie ein).
    `false` = Entwicklung: die Links zu Neuerungen im Fenster «Neu in …» sind standardmässig an; `true` = standardmässig aus.
    Eine eigene Wahl im Entwickler-Bereich («Links zu Neuerungen», auto / an / aus) überschreibt den Standard. Die
    Zeilen des Fensters stehen in derselben Datei unter `neu_punkte` (ab 5.27.0, je Spur): **jede neue X.Y.0 von MoveEye braucht dort
    ihre grossen Neuerungen mit Link und den kurzen Text «klein», in 5 Sprachen, oder ausdrücklich `"keine": "Grund"`** – sonst ist
    `werkzeuge/neu_in_test.py` rot (Besitzer 23.12.2026). `neu_ziele` liest nur noch der Simulator bis 3.129.
