# Übergaben («Handshakes») – Prüfung Koordinator-, Helfer- und Release-Seite

Stand 09.12.2026 (Auftrag des Besitzers, Fragebogen ✅). Bericht und Tests; **P3, P2, P1 behoben** in der Nacht 07./08.12.;
**offene 🟡-Punkte am 09.12.2026 abgearbeitet** (MoveEye 4.63.0, Zweig `real-schwachstellen`): behoben bis auf Nr 4 (Ruleset – nur
der Besitzer), Nr 16 (HP-Fenster endet 13.12.) und den CLAUDE.md-Teil von Nr 18 (Koordinator).
(Spalte «Stand»; Freigabe «🔴 beheben»). Die Pi-Seite (Runner,
Rechte, Protokolle) prüft der Pi-Claude im Auftrag `auftraege/2026-12-07_uebergaben-pruefen/`. Überschneidungen sind mit «→ Pi» markiert.

Nachgestellt mit `python3 werkzeuge/uebergabe_test.py` (Fall-Kürzel in der Spalte «Wo»; `--netz` für S1). Ab 4.63.0 läuft der
ganze Test in «basis» (alle Fälle grün); nur S1 (`--nur S1 --netz`, braucht GitHub) steht in «hand», bis das Ruleset gesetzt ist.
Dazu `werkzeuge/geheimnis_scan.py` in «basis».

## Schwachstellen (sortiert nach Risiko)

| Nr | Schwachstelle | Wo | Risiko | Vorschlag (1 Zeile) | Paket | Stand |
|----|---------------|----|--------|---------------------|-------|------|
| 1 | Einsendung übernehmen kopiert ganze Dateien: eine parallele Änderung auf main geht still verloren (heute beinahe bei 639p_ui_gemeinsam.py, ui_gemeinsam.json, ci_tests.txt) | `werkzeuge/einsendung_holen.py` `aus_einsendung` – **E1** | 🔴 | 3-Wege-Merge mit dem Commit aus «Grundlage» (`git merge-file`), bei Konflikt Exit 1 und Liste | P1 | ✅ behoben (P1, Commit bccca389: 3 Wege mit «Grundlage», Konflikt → Exit 1, nichts geschrieben) |
| 2 | `bauen.py` ohne Argumente und `bauen.py --signieren` bauen die schon veröffentlichte Version neu (der Schutz `veroeffentlichte_veraendert` gilt nur für `--neue-version`) | `werkzeuge/bauen.py` `main` – **H1** | 🔴 | Schutz vor JEDEM Schreiben der Programmdatei/ZIP, wenn die Nummer in versions.json steht | P2 | ✅ behoben (P2, Commit de08af14: Schutz vor jedem Schreiben) |
| 3 | Signieren signiert eine veröffentlichte Nummer mit neuem Inhalt still neu: Geräte haben unter derselben Nummer verschiedene Programme | `quelle/390` `make_manifest` – **R1** | 🔴 | `--make-manifest` bricht ab, wenn eine Nummer aus dem alten versions.json eine andere SHA-256 bekommt | P2 | ✅ behoben (P2 im Release-Weg; 4.63.0 auch Teil 390: `--make-manifest` bricht ab, nichts geschrieben – R1p grün) |
| 4 | Pi-Aufträge ohne Herkunftsprüfung: jeder, der auf main schreiben kann, startet Claude Code auf dem Pi (python3 erlaubt). main hat weder Branch-Schutz noch Ruleset; der GitHub-Schlüssel des Pi («Contents: read and write», ganzes Repository) kann selbst auf main schreiben | `quelle/639zzzzzzzt_pi_claude.py` `_pa_poll_work`; GitHub-Einstellungen – **S2, S1** | 🔴 | Ruleset für main (nur Besitzer/Integrator), Pi-Schlüssel nur `einsendung/*`, Auftrag nur aus Commits eines erlaubten Autors (verifiziert) → Pi | P4 | 🟡 Herkunft geprüft (P4, 4.50.0). **Offen, nur der Besitzer kann es:** Ruleset für main (GitHub → Settings → Rules → Rulesets → «New branch ruleset», Ziel `main`, «Restrict updates» + «Block force pushes», Bypass nur Besitzer) – Helfer haben dafür keine Admin-Rechte; danach S1 grün (`uebergabe_test.py --nur S1 --netz`). Pi-Schlüssel: GitHub kennt keine Rechte pro Zweig für fein-granulare Schlüssel – das Ruleset ist der Schutz |
| 5 | `ci_status.sh --warten` wartet auf den neusten Lauf des **Zweigs**, nicht auf den des gepushten Commits: erscheint der neue Lauf verzögert (oder hängt bei GitHub-Störung), meldet es Grün vom alten Stand | `werkzeuge/ci_status.sh` – **R3** | 🔴 | Lauf über `headSha == git rev-parse HEAD` wählen, sonst warten; Exit 2 statt Grün | P3 | ✅ behoben (P3, Commit f4b4b96b) |
| 6 | Arbeitszweige werden nicht rot, wenn eine veröffentlichte Datei neu gebaut ist (nur Hinweis «Arbeitsstand»); rot erst auf main nach dem Merge – so kam 4.47.2 heute zweimal neu gebaut ins Release | `werkzeuge/update_uebergang_test.py` ohne `--streng` – **H2** | 🟡 | Auf allen Zweigen rot, wenn eine Datei einer **anderen** Nummer als der unveröffentlichten neuesten abweicht | P2 | ✅ behoben (P2, Commit de08af14: `bauen.py --pruefen` + `update_uebergang_test --nur stand` auf jedem Zweig rot) |
| 7 | Signieren nimmt jede `webcam_bewegung_*.py` im Ordner – eine fremde Datei (z. B. aus einem Helfer-Zweig mit eigener Nummer) wird als neueste signiert und verteilt | `quelle/390` `make_manifest` / `quelle/380` `local_versions` – **R2** | 🟡 | Nur Nummern signieren, die schon in versions.json stehen oder = `APP_VERSION` aus quelle/ sind | P2 | ✅ behoben (P2 im Release-Weg; 4.63.0 auch Teil 390: fremde, neuere Nummer → Abbruch – R2p grün) |
| 8 | Kette «Nach:»: `einsendung_holen` sucht «**Ergebnis:** fertig» im ganzen notiz.md – ein zitierter Auftrag im Bericht reicht, auch bei Kopf «nicht fertig» | `einsendung_holen.py` – **E3** | 🟡 | Nur die Kopfzeile prüfen (wie `pa_fertig_notiz` auf dem Pi) | P1 | ✅ behoben (P1, Commit bccca389: nur Kopfzeile) |
| 9 | Kopf «fertig», Bericht «teilweise»: weder `einsendung_holen` noch MoveEye (`PA_STOP_HARD`) erkennen «teilweise»; die Kette läuft weiter | `einsendung_holen.py`, `639zzzzzzzt_pi_claude.py` `pa_verdict` – **E4** | 🟡 | «teilweise / partially» in PA_STOP_HARD, Kopf dann «teilweise», das zählt nicht als fertig → Pi | P1 | ✅ behoben (P1 einsendung_holen; 4.63.0 Pi: «Ergebnis: teilweise / partially» im Bericht → Kopf «teilweise: …», nicht «fertig» – E4p grün) |
| 10 | Eine auf main gelöschte oder umbenannte Datei kommt mit der Einsendung still zurück | `einsendung_holen.py` – **E2** | 🟡 | Ändern/Löschen-Konflikt melden (Datei fehlt auf main, war in der Grundlage da) | P1 | ✅ behoben (P1, Commit bccca389: Ändern/Löschen-Konflikt) |
| 11 | Übernahme- und Release-Werkzeuge liegen ausserhalb des Repositorys (`merge3.sh` mit festem Pfad, `rel_mw.sh`, `rel_sim.sh`, `pub.sh`, `UEBERGABE_INTEGRATOR.md`): ungetestet, nach Neustart der Umgebung evtl. weg, kein CI | `/home/claude/einsend_tools/`, Release-Skripte | 🟡 | Ins Repository (`werkzeuge/`), mit Test; `merge3.sh` geht in P1 auf | P6 | ✅ behoben (4.63.0): die Prüfungen der verlorenen `rel_*.sh` stehen jetzt in `werkzeuge/release_pruefen.py` (im Repository, Test P12); die Skripte selbst sind nach dem Neustart der Umgebung weg – der Ablauf steht in CLAUDE.md |
| 12 | Halbes Release: Push auf main ist nicht an «alles bereit» gebunden (02.12.: f396b854 mit main.gd 3.88.0 unsigniert ~1 Min. auf main, weil `git add` fehlschlug, der Push aber lief) | Release-Skripte | 🟡 | Vor `git push main` lokal `update_uebergang_test.py --nur stand --streng` + `versionen.py --pruefen` mit `set -e` | P6 | ✅ behoben (4.63.0): `werkzeuge/release_pruefen.py` vor dem Push auf main (nichts halb, `--streng`, `versionen.py --pruefen`, Geheimnis-Scan, CI des Commits); `--hook` richtet es als pre-push hook ein (nur Pushes auf main) – Test P12 |
| 13 | Release geht vor dem vollen main-CI an die Geräte: signiert wird auf dem Release-Zweig nach `git merge origin/main` – der zusammengeführte Stand ist nie geprüft, main-CI läuft erst danach | Release-Ablauf CLAUDE.md | 🟡 | Nach dem letzten Merge `ci_status.sh <commit> --warten` auf genau diesen Commit, erst dann signieren | P3 | ✅ behoben (4.63.0): `release_pruefen.py` wartet auf das CI GENAU des zu pushenden Commits (`ci_status.sh --sha`) – erst dann signieren / pushen |
| 14 | GitHub-Störung (Läufe stundenlang «queued» / «startup_failure»): `gh run watch` ohne Zeitgrenze; bricht das lokale Werkzeug ab, ist der Zustand unklar | `ci_status.sh` | 🟡 | `--max-min N`, Exit 3 «hängt» getrennt von rot; «queued» > 30 Min. melden | P3 | ✅ behoben (P3, Commit f4b4b96b: `--max-min`, Exit 3 «hängt», Schlange-Warnung, startup_failure) |
| 15 | Kein Geheimnis-Scan: Einsendungen landen sofort als öffentlicher Zweig, CI prüft weder dort noch auf main auf Schlüssel (`github_pat_`, `sk-ant-`, ntfy-Themen) | Einsenden (639zzzzzzzt_entwickler_kopie), CI | 🟡 | Scan vor dem Hochladen auf dem Pi (→ Pi) + Test in «basis» über alle geänderten Dateien | P4 | ✅ behoben (4.63.0): Pi prüft jede Datei + notiz.md vor dem Hochladen (`dk_secret_hit`: echte Schlüssel-Formate und die Geheimnisse DIESES Geräts, auch lange ntfy-Themen) → nichts gesendet; CI «basis»: `geheimnis_scan.py` über alle Dateien |
| 16 | HP-Testweg: Code jedes `hp-test/*`-Zweigs läuft auf dem HP als Runner-Benutzer; der dauerhafte Zwischenspeicher (`cache/hp_helfer/venv`, Godot) ist für ihn beschreibbar → ein Lauf kann den nächsten (auch eines anderen Helfers) verändern | `hp_helfer.yml` | 🟡 | venv/Godot schreibgeschützt (eigener Benutzer oder Prüfsumme vor jedem Lauf), Fenster wie heute befristet halten | P4 | ⏸ begründet offen: das HP-Fenster endet So 13.12.2026 22:00 (danach läuft nichts mehr); ein schreibgeschützter Zwischenspeicher braucht einen eigenen Benutzer auf dem HP (Handarbeit des Besitzers) – nur nötig, falls das Fenster nochmals verlängert wird |
| 17 | Bericht ≠ Wirklichkeit: übernommen wird der Kopf von `real-*`, nicht der gemeldete Commit; pusht der Helfer nach dem Bericht (oder nach einer abgelehnten Freigabe halb), kommt Ungeprüftes mit | Koordinator-Ablauf | 🟡 | Nur den gemeldeten Commit mergen (`git merge <sha>`), Abweichung des Zweigkopfs melden | P3 | ✅ behoben (4.63.0): `werkzeuge/zweig_uebernehmen.py <zweig> <commit>` mergt nur den gemeldeten Commit, meldet einen neueren Zweigkopf – Test K17 |
| 18 | Widersprüchliche Regeln: CLAUDE.md «Eingang: Nichts übernehmen ohne Freigabe» vs. «ab 07.12. ohne Freigabe»; «gestartet nur nach Klick» vs. «Aufträge selbst annehmen ab Werk an» (auftraege/LIESMICH.md); notiz.md des Pi schreibt weiter «nach Freigabe des Besitzers übernehmen» | `CLAUDE.md`, `auftraege/LIESMICH.md`, `pa_notiz` | 🟢 | Texte angleichen (Eingang des Besitzers ≠ Pi-Einsendung klar trennen) | P5 | 🟡 notiz.md des Pi angeglichen (4.63.0: «bei Grün übernehmen, ohne Freigabe, Regel 07.12.2026»), CLAUDE_PI.md nachgeführt. CLAUDE.md («Gestartet wird nur nach dem Klick», «Nichts übernehmen ohne Freigabe» im Abschnitt Eingang) ändert nur der Koordinator – Textvorschlag im Bericht 09.12.2026 |
| 19 | `einsendung_holen.py --zweig` kopiert beliebige Dateien aus beliebigen Zweigen ohne Prüfung (auch `.github/`) | `einsendung_holen.py` `aus_zweig` | 🟢 | Nur `einsendung/*` und `real-*`, `.github/` ablehnen | P1 | ✅ behoben (P1, Commit bccca389: nur `einsendung/`, `real-`, kein `.github/`) |
| 20 | `local_versions` nimmt die Nummer aus dem Dateiinhalt, nicht aus dem Namen: Name und Nummer können im Eintrag auseinanderfallen | `quelle/380` | 🟢 | In `make_manifest` Name ↔ Nummer erzwingen | P2 | ✅ behoben (P2 im Release-Weg; 4.63.0 auch Teil 390: Name ≠ Nummer → Abbruch) |
| 21 | Auf dem Gerät gilt eine lokal liegende `webcam_bewegung_*.py` als «installiert» und wird ohne Signatur gestartet | `quelle/390` `_installable` / `update_install` | 🟢 | Auch installierte Dateien gegen die signierte SHA prüfen → Pi | P4 | ✅ behoben (4.63.0): eine installierte Datei, deren Nummer signiert in der Liste steht, aber anders ist, wird nicht gestartet, sondern neu geholt (und geprüft); ältere Rückweg-Dateien ohne Eintrag wie bisher |

**Geprüft und in Ordnung:** Signatur auf den Geräten (Ed25519 über Version|Datei|SHA-256, nie eine ältere Nummer, «unsigniert»
schaltet sich nach 24 h aus, ZIP über `ZD_SHA256` mitverbürgt); halbes Release auf Geräteseite (Datei fehlt → Download
scheitert, Gerät bleibt; ZIP fehlt → Kernbetrieb, holt nach); Gehäuse-Beta (Pin in der signierten Hauptdatei, Release nie
überschrieben, nur von main, Rückholung geprüft); Vorstufe (befristet, rot wenn liegen geblieben); `hp_helfer.yml` startet
nur vom Stand main, prüft Testliste und Zweigkopf, ohne Token im Checkout.

## Pakete (Vorschlag)

| Paket | Inhalt | Grösse |
|-------|--------|--------|
| P1 Einsendung sicher übernehmen | Nr 1, 8, 9, 10, 19: 3-Wege mit «Grundlage», nur Kopfzeile, Lösch-Konflikte, `merge3.sh` ins Werkzeug; E1–E4 grün | mittel |
| P2 Veröffentlichtes unantastbar | Nr 2, 3, 6, 7, 20: Schutz in allen Bauwegen, `make_manifest` verweigert geänderte/fremde Nummern, Zweig-CI rot; H1, H2, R1, R2 grün | mittel |
| P3 Warten an den Commit binden | Nr 5, 13, 14, 17: `ci_status.sh` nach headSha, Zeitgrenze/«hängt», nur gemeldeten Commit mergen; R3 grün | klein |
| P4 Rechte und Herkunft | Nr 4, 15, 16, 21: Ruleset main (Besitzer, ein Klick), schmaler Pi-Schlüssel, Herkunft der Aufträge, Geheimnis-Scan; S1, S2 grün (zusammen mit dem Pi-Bericht) | mittel |
| P5 Regeln angleichen | Nr 18 (+ «teilweise» aus Nr 9): CLAUDE.md, LIESMICH, notiz-Text | klein |
| P6 Release-Ablauf ins Repository | Nr 11, 12: `rel_*.sh` als geprüftes `werkzeuge/release.py` mit `set -e`-Prüfungen vor dem Push | mittel |

Reihenfolge-Empfehlung: P3 und P2 zuerst (schützen jedes nächste Release), dann P1, P4 (mit Pi-Bericht), P6, P5.

## Tests

`werkzeuge/uebergabe_test.py` (nur Standardbibliothek + git, Wegwerf-Ordner, Wegwerf-Schlüssel, nie der echte):

| Fall | Stellt nach | Heute (07.12.) | Nach P1–P3 |
|------|-------------|-------|------------|
| E1 | Nr 1 | rot | grün |
| E2 | Nr 10 | rot | grün |
| E3 | Nr 8 | rot | grün |
| E4 | Nr 9 (einsendung_holen: Kopf und Bericht «teilweise») | rot | grün |
| E4p | Nr 9 (Pi: `PA_STOP_HARD` / `pa_verdict` / Kopf «teilweise») | rot | grün ab 4.63.0 |
| E8 | «Grundlage»-Zeile in 3 Schreibweisen (wörtlich «roboter-stimme» 08.12.), ganzer Zweig nie `eingang/_vorlage/`, `--auch-unfertig` | rot (09.12.) | grün ab 4.63.0 |
| E9 | Kette: Vorgänger übernommen und nachgebessert → Basis = Vorgänger-Einsendung, kein Konflikt; Gegenprobe ohne Übernahme | rot (09.12.) | grün ab 4.63.0 |
| K17 | Nr 17: `zweig_uebernehmen.py` mergt nur den gemeldeten Commit | – | grün ab 4.63.0 |
| P12 | Nr 12: `release_pruefen.py` hält bei halbem Stand / roter Prüfung an | – | grün ab 4.63.0 |
| E5 | Nr 1 (Konflikt: Exit 1, Liste, nichts halb geschrieben) | – | grün |
| E6 | Nr 1 (ohne «Grundlage» → Abbruch) | – | grün |
| E7 | Nr 19 + `einsendung/<zweig>` mit 3 Wegen (ersetzt `merge3.sh`) | – | grün |
| H1 | Nr 2 (ohne Argumente, `--signieren`, `--nur-signieren`; Gegenprobe `--neue-version`) | rot | grün |
| H2 | Nr 6 | rot | grün |
| R1 | Nr 3 über `bauen.py --signieren` / `--nur-signieren` | rot | grün |
| R2 | Nr 7 + 20 über `bauen.py` | rot | grün |
| R1p | Nr 3, Programm `--make-manifest` direkt (Teil 390) | rot | grün ab 4.63.0 |
| R2p | Nr 7, Programm `--make-manifest` direkt (Teil 390) | rot | grün ab 4.63.0 |
| R3 | Nr 5 / 14 (gh-Ersatz: alter Lauf, kurzer Commit, startup_failure, hängt, Gegenproben) | rot | grün |
| S1 | Nr 4, Branch-Schutz (nur `--netz`) | rot | rot, bis der Besitzer das Ruleset setzt |
| S2 | Nr 4, Herkunft (Verhalten: `pi_claude_test.py` Teil 13) | rot | grün (P4) |

Laufzeit lokal ~1 Min. Ab 4.63.0 läuft `uebergabe_test.py` ganz in «basis»; S1 bleibt in «hand» (`--nur S1 --netz`).

**Ursache «ohne Grundlage» (08.12.2026, «roboter-stimme»):** die Zeile war richtig; `einsendung_holen.py einsendung/<zweig>`
nahm die LETZTE notiz.md auf Tiefe 2 – das war `eingang/_vorlage/notiz.md` (ohne Commit). Jetzt: genau `eingang/<zweig>/`,
nie `_vorlage` / `erledigt`. Mit dem neuen Werkzeug ergibt die Einsendung auf dem Stand vor 4.55.0 Byte für Byte das, was
damals von Hand zusammengeführt wurde.
