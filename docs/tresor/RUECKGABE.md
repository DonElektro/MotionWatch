# Rückgabe: Tresor im Digitalen Rucksack (für 5.31.0)

Zweig `wip-531-tresor`, Basis `real-5290` (7f47d87). Codewort des Besitzers 24.12.2026 00:17. Format und Grenzen: `docs/tresor/FORMAT.md`.

## Dateien
| Datei | Inhalt |
|---|---|
| `quelle/639zzzzzzzzzzzzzma_tresor_kern.py` | Verschlüsselung, Ablage, Sitzungen, Wartezeit, Papierkorb, Sicherungsdatei |
| `quelle/639zzzzzzzzzzzzzmb_tresor_wege.py` | Adressen, Rechte, Push, Protokoll, «MoveEye sichern», Erinnerung |
| `quelle/639zzzzzzzzzzzzzmc_tresor_seite.py` | Seite, Kachel, Gäste-Hinweis, Texte in 5 Sprachen, Anleitung |
| `quelle/639zzzzzzzzzzzzzva_…bausteine.py` | nur `TRESOR_PAGE` in `UI_PAGES` |
| `quelle/639zzzzzzzzzzzzzzp_protokoll_sprache.py` | Protokollzeilen in 5 Sprachen |
| `werkzeuge/tresor_oeffnen.py` | öffnet die Sicherung ohne MoveEye |
| `werkzeuge/tresor_test.py`, `ci_tests.txt` | Test, Gruppe `daten-3` |

`webcam_bewegung_5_29_0.py` und die ZIP sind nur zum Testen neu gebaut, **ohne neue Versionsnummer und ohne Signatur**. Beim Einmischen deine eigene Fassung nehmen und neu bauen.

## So habe ich es verstanden, bitte prüfen
1. **Der benutzte Notfall-Code gilt weiter, bis ein neuer bestätigt ist.** Sonst sperrt ein nie gedrucktes Papier alle aus. Der Tresor zeigt bis dahin einen Hinweis.
2. **Beide Codes verloren:** Der Administrator legt den alten Tresor beiseite (`tresor.alt-<Zeit>`) und beginnt neu. Es wird nichts gelöscht. Dasselbe beim Einspielen einer Sicherung.
3. **Kinder** haben keinen Zugang zum Rucksack und darum keine Kachel. Die Adresse `/tausch/tresor` geht für sie trotzdem.
4. **Gäste** sehen nur, dass es einen Tresor gibt. Öffnen geht nur nach dem Anmelden.
5. **Zurückspielen** ändert nie, ob der Schutz ein- oder ausgeschaltet ist. Es braucht danach einen Neustart von MoveEye.
6. **Fenster:** kein eigener Knopf; der bestehende Knopf «🎒 Digitaler Rucksack ↗» öffnet den Browser, dort ist die Kachel.
7. **Keine Vorschaubilder** in der Liste. Bilder, Ton, Film, Text und PDF öffnen sich beim Antippen.

## Für die Sicherheitsprüfung
- Einstieg: `gate()`, `ses()` und `guarded()` in `_trs_routes`, `trs_try`, `trs_stream`, `trs_imp_open`, `trs_change`.
- Bewusst angenommen: Wer das laufende Gerät als root beherrscht, während der Tresor offen ist, kann mitlesen. Ein älterer Stand des Ordners oder einzelner Dateien wird nicht erkannt (FORMAT.md).
- Ist kein Web-Passwort gesetzt, sind alle «Administrator» und teilen sich die Wartezeit nach falschen Passwörtern; der Notfall-Code zählt dann je Netzwerk-Adresse.

## Nicht getestet
- Auf einem echten Pi: Dauer beim Öffnen (geschätzt etwa eine halbe Sekunde, hier 0,3 s), WLAN-Passwörter lesen und zurückspielen (nur nachgestellt), Tailscale.
- Auf einem echten iPhone / iPad: Drucken in der App vom Startbildschirm, Teilen-Menü beim Speichern, HEIC-Fotos, grosse Filme.
- USB-Stick mit exFAT und echter Stromausfall (hier an jeder Schreibstelle nachgestellt).

## So testest du
1. Mehr → Digitaler Rucksack → **Tresor**, Passwort zweimal eingeben, einrichten, Papier drucken.
2. Ein Foto und einen Zugang hinzufügen, antippen, «Jetzt schliessen».
3. Mit dem **Notfall-Code** öffnen: Es kommt sofort eine Push-Nachricht.
4. «Sicherungsdatei des Tresors» herunterladen.
