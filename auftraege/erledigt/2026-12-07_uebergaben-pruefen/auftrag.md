# Auftrag: Übergaben prüfen (Pi-Seite) – Schwachstellen-Bericht + Tests

- **Von:** Koordinator (Claude), Fragebogen des Besitzers 07.12.2026 (Wer = beide; dies ist der Pi-Teil)
- **Budget USD:** 10.00
- **Zeitlimit Min.:** 120
- **Pausiert:** nein
- **Nach:** –
- **Dateien:** quelle/639zzzzzzzt_pi_claude.py (Runner), werkzeuge/einsendung_holen.py, auftraege/LIESMICH.md, auftraege/_vorlage/, neue werkzeuge/…_test.py

## Was

Nur PRÜFEN und BERICHTEN, nichts in quelle/ umbauen (Beheben kommt danach in Paketen nach Okay des Besitzers). Tests, die eine
Schwachstelle nachstellen, dürfen neu dazukommen (in werkzeuge/, Zeile in ci_tests.txt oder «hand» mit Grund).

Prüfe direkt auf diesem Pi den ganzen Weg Auftrag → Runner → Claude Code → Einsendung → Übernahme, und die Rechte:
1. **Runner:** Start/Autostart, «Pausiert», «Nach:»-Kette (verlässt sich auf «Ergebnis: fertig» – Fall heute: Kopf «fertig», Bericht «teilweise»),
   parallele Aufträge (Worktrees, gleiche Dateien in zwei Aufträgen), Zeitlimit/Budget/«wartet auf mehr», gesehen-Liste, Neustart von MoveEye/Pi mitten im Lauf,
   was passiert bei abgelehnter Freigabe einer Aktion.
2. **Einsendung:** Was wird mitgeschickt (ganze Dateien statt Unterschied → überschreibt beim Übernehmen parallele Änderungen), Grundlage-Commit,
   gebaute Dateien, Text «nach Freigabe des Besitzers» (seit 07.12. gilt: Koordinator übernimmt ohne Freigabe), Name/Zweig-Kollisionen.
3. **Rechte + Sicherheit:** Was darf Claude Code auf dem Pi (Befehle, Ordner, Netz)? Fehlt Nötiges (z. B. `journalctl` für Homebridge – heute blind gesucht)?
   Ist zu viel erlaubt? Können Schlüssel/Token/ntfy-Themen in Einsendung, Protokoll, Notiz oder Commit geraten? Kann ein Auftrag aus fremder Quelle laufen
   (wer darf auf main / auftraege schreiben, wird die Herkunft geprüft)?
4. **Protokolle:** Wo landen sie, wie lange, sind sie für die Fehlersuche ausreichend?

Jeden Befehl einzeln, ohne cd/&&/;/|/Here-Docs. Keine Schlüssel, Adressen, Themen in Notiz oder Commit.

## Ergebnis

`notiz.md`: Tabelle «Nr | Schwachstelle | Wo (Datei/Ablauf) | Risiko 🔴🟡🟢 | Vorschlag (1 Zeile)», darunter höchstens 5 Sätze.
Mit «**Ergebnis:** fertig» oder «teilweise» – und den Kopf so setzen, wie es wirklich ist.

## Wie testen

- `python3 werkzeuge/bauen.py --pruefen`, `python3 werkzeuge/ci_lauf.py --pruefen`
- neue Tests einmal laufen lassen (dürfen rot sein, wenn sie eine echte Schwachstelle zeigen – dann im Bericht so vermerken und in «hand» mit Grund eintragen).

## Ergebnis (MoveEye)

- fertig · Einsendung `einsendung/2026-12-07_auftrag-2026-12-07_uebergaben-pruefen` · Kosten $1.7222 · 07.12.2026 23:23
