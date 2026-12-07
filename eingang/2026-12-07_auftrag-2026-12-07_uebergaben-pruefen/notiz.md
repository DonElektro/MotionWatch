# Einsendung: auftrag-2026-12-07_uebergaben-pruefen

- **Was:** Ergebnis des Auftrags «Übergaben prüfen (Pi-Seite) – Schwachstellen-Bericht + Tests» (`auftraege/2026-12-07_uebergaben-pruefen/auftrag.md`), bearbeitet von Claude Code auf dem Pi
- **Grundlage:** MoveEye 4.47.2 · Entwickler-Kopie auf Commit 97c63b0 (07.12.2026 23:01)
- **Ergebnis:** fertig
- **Kosten:** $1.7222 (Schätzung von Claude Code) · Budget $10.00 · Dauer 7 Min. · Runden 53
- **Getestet:** siehe «Automatisch erfasst» und den Bericht von Claude Code unten
- **Wunsch an Claude:** prüfen, CI laufen lassen, nach Freigabe des Besitzers übernehmen; der Auftrag liegt danach in `auftraege/erledigt/2026-12-07_uebergaben-pruefen/`

## Dateien

- `werkzeuge/ci_tests.txt`
- `werkzeuge/uebergaben_test.py`

## Bericht von Claude Code

**Ergebnis:** fertig

Ich habe den ganzen Weg Auftrag → Runner → Claude Code → Einsendung → Übernahme geprüft und einen neuen Test geschrieben, der die Schwachstellen nachstellt. In `quelle/` habe ich nichts geändert. Der Test ist absichtlich rot: von 18 Prüfungen schlagen 15 fehl, das sind die nachgewiesenen Schwachstellen. Neustart mitten im Lauf und zwei parallele Läufe habe ich nicht wirklich ausprobiert, das stammt nur aus dem Code.

| Nr | Schwachstelle | Wo (Datei/Ablauf) | Risiko | Vorschlag (1 Zeile) |
|---|---|---|---|---|
| 1 | `python3 *` ist frei erlaubt, also auch `python3 -c` mit beliebigem Code. Das umgeht alle Verbote (rm, curl, Netz, push). Auf dem Pi nachgewiesen: der Befehl lief ohne Rückfrage und sieht den Anthropic-Schlüssel in der Umgebung | PA_ALLOW | 🔴 | nur `python3 werkzeuge/*.py` und `-m py_compile` erlauben |
| 2 | Das Lese-Werkzeug liest auch ausserhalb der Kopie (nachgewiesen). Damit sind die MoveEye-Einstellungen mit GitHub-Schlüssel und ntfy-Thema lesbar | PA_ALLOW «Read» | 🔴 | `Read(./**)`, dazu `~/.config` sperren |
| 3 | Woher ein Auftrag kommt, wird nicht geprüft: jeder Ordner auf main startet ab Werk von selbst (bis $30). Zusammen mit Nr. 1 und 2 kann jeder mit Schreibrecht auf main den Pi fernsteuern | _pa_poll_work, pa_auto | 🔴 | Autor/Signatur prüfen; «selbst annehmen» ab Werk aus |
| 4 | Die Einsendung schickt ganze Dateien statt den Unterschied. Beim Übernehmen werden so parallele Änderungen überschrieben | pa_submit, einsendung_holen.py | 🔴 | Patch ab der Grundlage mitschicken, beim Übernehmen 3-Wege-Merge |
| 5 | Zwei Aufträge mit denselben «Dateien:» laufen gleichzeitig, ohne Warnung | pa_auto_tick, pa_start | 🟡 | bei Überschneidung warten oder Hinweis in der Notiz |
| 6 | «Ergebnis: teilweise» im Bericht ergibt trotzdem «fertig» (der Fall von heute) | pa_verdict | 🔴 | die Ergebnis-Zeile aus dem Bericht auswerten |
| 7 | Der Prompt verlangt «nicht fertig: <Grund>» in «…» – genau das überliest der Runner als Zitat und meldet «fertig» | PA_PROMPT, _pa_unquote | 🔴 | im Prompt ohne Anführungszeichen schreiben lassen |
| 8 | Das Hol-Werkzeug sucht «**Ergebnis:** fertig» in der ganzen notiz.md, also auch im Bericht unten, statt nur im Kopf | einsendung_holen.py | 🔴 | gleiche Regel wie der Runner (nur der Kopf zählt) |
| 9 | Das Hol-Werkzeug findet eine zweite Einsendung vom selben Tag («…-2») nicht | einsendung_holen.py | 🟡 | Suchmuster erweitern und die Kopfzeile prüfen |
| 10 | «Nach:» gilt schon bei einer Einsendung als erfüllt, auch wenn sie nie übernommen wurde | pa_deps_missing | 🟡 | erst zählen, wenn der Auftrag in auftraege/erledigt/ auf main liegt |
| 11 | Gelöschte Dateien werden nur aufgezählt, nicht mitgeschickt; das Löschen geht beim Übernehmen verloren | pa_submit | 🟡 | Löschliste maschinenlesbar mitschicken oder Patch (Nr. 4) |
| 12 | Die Notiz sagt noch «nach Freigabe des Besitzers» | pa_notiz | 🟢 | Satz anpassen |
| 13 | Geschwärzt wird nur der Anthropic-Schlüssel. GitHub-Schlüssel und ntfy-Adressen nicht, und die mitgeschickten Dateien werden gar nicht geprüft | _pa_scrub, pa_submit | 🟡 | Muster ergänzen, alle Dateien vor dem Hochladen prüfen |
| 14 | Abgelehnte Befehle stehen nirgends | pa_run_claude | 🟡 | die abgelehnten Befehle in «Automatisch erfasst» aufführen |
| 15 | Nötiges fehlt: `journalctl` und `systemctl status` (heute abgelehnt) | PA_ALLOW | 🟡 | nur lesend erlauben |
| 16 | `git branch -D` und `-f` sind erlaubt; ein Auftrag kann so geparkte Zweige anderer Aufträge löschen | PA_DENY | 🟡 | verbieten |
| 17 | Startet MoveEye neu, läuft Claude in einer eigenen Prozessgruppe weiter. Die Rettung räumt den Arbeitsordner trotzdem weg | pa_rescue | 🟡 | Prozessgruppe merken und zuerst beenden |
| 18 | Nach einem Neustart wird ein laufender Auftrag zu «failed», ohne «➕ Weiter» | pa_rescue | 🟢 | stattdessen «wartet auf mehr Zeit» |
| 19 | Die Datei `<name>.out.json` wird bei jedem Lauf desselben Auftrags überschrieben, nie aufgeräumt und ist erst am Ende geschützt (0600) | pa_run_claude | 🟡 | Zeit im Dateinamen, 0600 beim Anlegen, nach 30 Tagen löschen |
| 20 | «Grundlage» stimmt nicht mehr, wenn Claude während des Laufs main einmischt | pa_notiz | 🟢 | Grundlage beim Einsenden neu bestimmen |
| 21 | Höchstens 5 Einsendungen pro Auftrag und Tag | pa_submit | 🟢 | Zähler erhöhen |
| 22 | Version 4.44.1 hat «selbst annehmen» einmal zwangsweise wieder eingeschaltet, gegen die Wahl des Besitzers | pa_auto | 🟢 | nur mit Hinweis umschalten |
| 23 | Der Prompt sagt «lokal committen erlaubt», aber im Arbeitsordner fehlen Name und E-Mail und `git config` ist gesperrt. Mein Commit schlug darum fehl | pa_wt_add | 🟢 | Name und E-Mail beim Anlegen des Arbeitsordners setzen |

Am dringendsten sind Nr. 1–3 zusammen: ein Auftrag kann den Pi praktisch frei steuern, Schlüssel lesen und hochladen. Für die Übergaben selbst wiegen Nr. 4 (ganze Dateien) und Nr. 6–8 (falsches «fertig» bricht Ketten) am schwersten. Gut gelöst sind: nie direkt auf main, gebaute Dateien werden nicht mitgeschickt, die Gesehen-Liste ist robust, und bei Budget oder Zeitlimit wird sauber geparkt. Die Protokolle sind sonst ausreichend: Tagesprotokoll mit Archiv, dazu der vollständige Verlauf pro Auftrag in `DATA_DIR/pi_claude/`.

**Geändert**
- Neu: `werkzeuge/uebergaben_test.py`. Er stellt die Schwachstellen nach (Urteil, Notiz, Schwärzen, Rechte und das Hol-Werkzeug gegen ein lokales Ersatz-Repository) und braucht kein Netz und kein MoveEye.
- `werkzeuge/ci_tests.txt`: eine Zeile in der Gruppe «hand» mit Grund; nach dem Beheben gehört der Test in kern-3.
- Beide Dateien sind vorgemerkt, aber nicht committet (siehe Nr. 23). MoveEye committet sie beim Parken selbst.

**Tests**
- `python3 werkzeuge/uebergaben_test.py`: 15 rot, 3 Kontrollen ok. Rot heisst hier: die Schwachstelle ist da.
- `python3 werkzeuge/ci_lauf.py --pruefen`: OK
- `python3 werkzeuge/bauen.py --pruefen`: ok. Hinweis: die Kurzübersicht in `LANDKARTE.md` ist wegen des neuen Tests veraltet; ich habe nicht neu gebaut.

**Offen / Fragen**
- Läuft MoveEye über systemd mit KillMode=control-group? Davon hängt Nr. 17 ab. Ich konnte es nicht prüfen, weil `systemctl` und `journalctl` gesperrt sind.
- Darf der GitHub-Schlüssel der Entwickler-Kopie auf main schreiben? Dann könnte ein Auftrag über Nr. 1 und 2 selbst neue Aufträge auf main ablegen.
- Wer hat ausser dem Besitzer und dem Koordinator Schreibrecht auf main (Nr. 3)?

## Automatisch erfasst (MoveEye)

- **Geändert:** 2 Dateien mitgeschickt, 0 gebaut / nicht mitgeschickt, 0 gelöscht
- **Tests gelaufen:** ja (3 Befehle)
  - `python3 werkzeuge/uebergaben_test.py`
  - `python3 werkzeuge/ci_lauf.py --pruefen`
  - `python3 werkzeuge/bauen.py --pruefen`

_Eingesandt aus MoveEye (Aufträge an den Pi-Claude) am 07.12.2026 23:23._
