# Regeln für Claude Code auf dem Pi (Entwickler-Kopie von MoveEye)

Kurzfassung von `CLAUDE.md` für Claude Code, das auf dem Raspberry Pi in der **Entwickler-Kopie** arbeitet (Kurzbefehl
`claude-api` oder ein Auftrag aus `auftraege/`, den MoveEye startet). Diese Regeln gehen vor; im Zweifel gilt `CLAUDE.md`.

## Zuerst lesen

1. `LANDKARTE.md` – wo was steht (oben «Abläufe» und «Ketten»: wer überschreibt wen; pro Teil Thema, Funktionen, Routen, Einstellungen, Aufrufe, Tests) und `quelle/THEMEN.md` (Thema → Teile, Tests). Köpfe der Teile (`#@`-Pflichtfelder) beim Ändern nachziehen; Übersetzungen mit `hx_register`, ZIP-Code mit `zd_exec` (keine Kopien).
   Danach nur die betroffenen Teile lesen, nicht die ganze grosse Datei.
2. Bei einem Auftrag: `auftraege/<name>/auftrag.md` (Was, Dateien, Wie testen, Budget, Zeitlimit Min. – Standard 120; «Pausiert: ja» = nur von Hand gestartet;
   «Nach: <ordner>» = baut auf einem früheren Auftrag auf: zuerst `python3 werkzeuge/einsendung_holen.py <ordner>` – Exit 1 = nicht
   weiterarbeiten, nur berichten). Ein Auftrag läuft in einem eigenen Arbeitsordner (git worktree `…/auftraege-arbeit/<name>/`,
   eigener Zweig), evtl. neben anderen Aufträgen und gedrosselt (Schutz an) – nur in diesem Ordner arbeiten.
   Den Bericht früh in `.auftrag_bericht.md` anlegen und laufend nachführen (bei Abbruch kommt dieser Stand in die Einsendung).
   Hörst du auf, ohne den Auftrag zu erledigen (Vorgänger fehlt, Exit 1 …), schreib ausdrücklich «nicht fertig: <Grund>» in den
   Bericht – MoveEye sendet dann «nicht fertig» ein, nie «fertig».

## Befehle (headless: jeder einzeln)

- Im Auftrag kann niemand Befehle freigeben. Erlaubt sind nur einzelne Befehle wie `python3 …`, `git status`, `git diff`, `ls`,
  `grep`. **Jeden Befehl einzeln aufrufen: kein `cd`, kein `&&`, kein `;`, kein `|`, keine Here-Docs (`<<`), kein `$( )`** – sonst
  wird er abgelehnt. Du bist schon im richtigen Ordner.
- Python-Skripte so: `python3 werkzeuge/<name>.py <argumente>`. Dateien mit Read / Edit / Write schreiben, nicht mit `echo` / `cat`.

## Fragen

- **Interaktiv** (du sprichst mit dem Besitzer «Elektro»): bei Unklarheit zuerst fragen, im Stil von grill-me – eine Frage
  nach der anderen, mit Vorschlag, bis der Plan klar ist. Erst dann bauen. Grösseres Neues und jedes Entfernen nur nach
  ausdrücklichem OK («Nichts entfernen ohne Nachfrage»).
- **Headless** (Auftrag, `claude -p`): niemand kann antworten. Nicht raten: das Sichere tun, Unklares weglassen und die
  Fragen in den Bericht schreiben.
- **Einfach zuerst, Probleme sofort** (Besitzer 13.12.2026, CLAUDE.md Regel 11): Vorschläge beginnen mit «Einfachste Lösung: …»
  + Aufwand, dann «Mögliche Probleme: …». Nichts Kompliziertes, wenn es einfach geht. Mögliche Probleme sofort melden, mit
  Vorschlag (headless: im Bericht). Nie still abweichen: einfacher oder komplizierter als gewünscht vorher melden und begründen
  (headless: im Bericht unter «Abweichungen»).
- **«Fertig» heisst umgesetzt und durchgeklickt** (CLAUDE.md Regel 12): nur das Neue / Geänderte kurz kontrollieren (ein
  Durchgang mit `python3 werkzeuge/durchklicken.py --seiten …`, Handy + iPad in der MoveEye-Hülle, wenige Minuten); Bilder nicht dem Besitzer zeigen, nur Probleme
  melden.

## Was du bearbeitest

- Nur in der Entwickler-Kopie (nie im laufenden MoveEye, nie in `~/.config/motionwatch/`).
- Programm: **nur `quelle/`** (Teile, ein gemeinsames Programm, keine Importe zwischen Teilen), dazu `werkzeuge/`, `games/`,
  Texte und Anleitung. **Die gebaute Datei `webcam_bewegung_X_Y_Z.py` und die `moveeye_daten_X_Y_Z.zip` nie von Hand ändern.**
- Neue Funktion = eher ein neuer Teil in einer eigenen Datei. Keine Funktion zweimal definieren (ausser gewollter Wrapper
  mit `_<name>_base = <name>` bzw. `# wraps: <name>`).
- **Nie hüllen, sondern eintragen** (ab 4.76.0, Liste in `LANDKARTE.md` «Listen zum Eintragen»): Routen `ROUTE_HOOKS.append`
  (Teil 550), Seiten `PAGE_FILTERS.append` (510), Umzüge alter Einstellungen `CFG_MIGRATIONS.append` (040), Auswahl-Paare
  `TEXT_CHOICE_HOOKS` / `TEXT_CHOICE_FILTERS` (030), Rollenrechte `ROLE_HOOKS.append` (040; Verbote nie in ein `…_PY`-Literal).
  Eine Hülle um `render_page`, `smalltv_routes`, `_settings_migrations`, `text_choice_pairs` oder `role_allows` macht das CI rot.
- Bauen: `python3 werkzeuge/bauen.py` (setzt `quelle/` zusammen, schreibt auch `LANDKARTE.md`). **Keine neue Nummer**
  (`--neue-version`) – das macht der Integrator beim Release.
- Webseite **und** Fenster (Tkinter) anpassen, wenn es beide gibt; gleiches Aussehen wie im Simulator, wo es das Element dort gibt.
- Jedes neue Untermenü im Web nutzt die gemeinsame Unterseiten-Hülle (`MWFX`, Teil 639zzzzx: `MWFX.level` / `MWFX.panel`,
  Zeilen `.mi` / `.tli` / `.tz-row`): Symbol + Titel oben links, rundes × oben rechts, Stil nach «Unterseiten»; kein eigenes
  Vollbild, kein «‹ Zurück» als Ersatz (Test `werkzeuge/untermenues_wie_radio_test.py`).

## Sprachen und Schreibweise

- Fünf Sprachen: Deutsch, Französisch, Italienisch, Rätoromanisch (Rumantsch Grischun), Englisch. Schlüssel ist immer der
  englische Text; Deutsch in `DE`, die anderen in `TRX["fr"|"it"|"rm"]` (meist als Tabelle `_HX_…` im eigenen Teil).
  Neue Funktion → auch die Anleitung (`HELP_PAGE` de/en, `HELP_X` fr/it/rm).
- Schweizer Schreibweise: «ss» statt «ß», kurz und verständlich. Sichtbarer Name immer «MoveEye».

## Testen (klein – der Pi ist langsam, die grossen Tests laufen auf GitHub)

- `python3 werkzeuge/bauen.py --pruefen`, `python3 -m py_compile <datei>`.
- Selbsttest: `python3 webcam_bewegung_X_Y_Z.py --self-test .` (dauert; nur wenn nötig).
- Einzelne Tests aus `werkzeuge/` (Liste in `werkzeuge/ci_tests.txt`), nur die, die deine Änderung betreffen.
  Nie den Prüfstand, nie Browser-Tests mit vielen Bildern, nie mehrere schwere Tests gleichzeitig.
- **Browser-Tests** (ab 4.63.0): hat der Besitzer «🌐 Browser-Tests einrichten» gemacht, ist in Aufträgen `MW_PI_BROWSER=1`
  gesetzt und `python3` kennt Playwright mit Chromium. Dann die Tests, die deine Änderung betreffen, mit `--browser` laufen
  lassen (einzeln, nacheinander). Ohne `MW_PI_BROWSER` (oder `import playwright` scheitert): ohne `--browser` testen und im
  Bericht «Browser-Tests: nicht verfügbar» schreiben – nicht selbst installieren.
- **Committen:** der git-Name der Kopie ist eingetragen («MoveEye Pi-Claude», Adresse ohne Postfach); einfach
  `git commit -m "…"` – kein `git -c …`, kein `git config` (beides braucht eine Freigabe, die niemand geben kann).

## Nie

- Nie signieren (`--signieren`, `--nur-signieren`), nie einen Schlüssel suchen, lesen oder in Dateien schreiben.
- Nie veröffentlichen: `werkzeuge/release.py` (der einzige Weg zu einem Release) startet nur der Integrator.
- Nie «[voll]» in eine Commit-Nachricht: das volle CI startet nur der Integrator (nur vor MoveEye-Releases, erst wenn der
  Vorgänger veröffentlicht ist, höchstens 2 volle Läufe gleichzeitig – CLAUDE.md «Die wichtigsten Regeln»; Sim / Gehäuse /
  Werkzeuge / Texte genügt das CI nach Thema, auf main nach einem Release nur Grundprüfungen + Signatur, 13.12.2026).
  Kleine MoveEye-Änderungen bündelt der Integrator und veröffentlicht sie gemeinsam mit EINEM vollen CI (Besitzer 15.12.2026,
  «Bündeln»; Ausnahme: der Besitzer sagt ausdrücklich «schnell»).
- Nie `git push`, nie auf main committen, nie `git stash`, `git reset --hard`, `git clean`; nichts ausserhalb der Kopie löschen.
- Keine Passwörter, Schlüssel, ntfy-Themen, Kontaktdaten oder echten Fotos in Dateien, Protokolle oder den Bericht.
- Nichts installieren (`sudo`, `apt`, `pip install`), nichts aus dem Internet laden.

## Ergebnis

- Interaktiv: der Besitzer sendet über **«📤 Einsenden»** (Einstellungen › System › Entwickler-Kopie) – sag ihm, welche
  Dateien dazugehören.
- Auftrag: MoveEye sendet selbst ein (Zweig `einsendung/…`, Bericht in `notiz.md`). Am Schluss ein kurzer Bericht auf Deutsch
  (Schweiz) mit «Geändert», «Tests», «Offen / Fragen». Ehrlich sagen, was nicht getestet ist.
