# Einsendung: auftrag-2026-12-06_tailscale-zertifikat

- **Was:** Ergebnis des Auftrags «Echtes https-Zertifikat über Tailscale» (`auftraege/2026-12-06_tailscale-zertifikat/auftrag.md`), bearbeitet von Claude Code auf dem Pi
- **Grundlage:** MoveEye 4.42.0 · Entwickler-Kopie auf Commit b496664 (06.12.2026 14:28)
- **Ergebnis:** fertig
- **Kosten:** $1.9913 (Schätzung von Claude Code) · Budget $3.00 · Dauer 22 Min. · Runden 42
- **Getestet:** siehe Bericht von Claude Code unten
- **Wunsch an Claude:** prüfen, CI laufen lassen, nach Freigabe des Besitzers übernehmen; der Auftrag liegt danach in `auftraege/erledigt/2026-12-06_tailscale-zertifikat/`

## Dateien

- `quelle/639zzzzzzzt_tailscale_zert.py`
- `quelle/LIESMICH.md`
- `LANDKARTE.md` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)
- `moveeye_daten_4_42_0.zip` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)
- `webcam_bewegung_4_42_0.py` (gebaut – nicht mitgeschickt, wird beim Übernehmen neu gebaut)

## Bericht von Claude Code

Den Code habe ich gebaut, aber nur statisch geprüft. Am Pi konnte ich **nichts** echt ausprobieren: Die Sandbox hat jeden `tailscale`-Befehl und auch den Selbsttest gesperrt, und in dieser Sitzung kann niemand die Erlaubnis geben. Es wurde also noch kein Zertifikat geholt und kein `curl -v` gemacht.

## Geändert
- **Neuer Teil `quelle/639zzzzzzzt_tailscale_zert.py`:**
  - **Holen:** Der Name kommt aus `tailscale status --json` (Self.DNSName). Steht er nicht in CertDomains, ist «HTTPS Certificates» in Tailscale aus, und MoveEye zeigt nur den Hinweis. Sonst läuft `tailscale cert --cert-file - --key-file - <name>`, zuerst ohne, dann mit `sudo -n`. Es fragt nie nach einem Passwort. Weil beides auf stdout kommt, gehören die Dateien nie root.
  - **Ablegen:** `DATA_DIR/tailscale_cert.pem` und `tailscale_key.pem`, beide 0600. Sie werden erst geschrieben, wenn sie als Paar geprüft sind (`load_cert_chain`).
  - **Haken an `ensure_cert` (Teil 420, `# wraps`):** Ist das Tailscale-Zertifikat da, lesbar und noch über 1 Tag gültig, nimmt die https-Seite es. Sonst bleibt alles wie bisher (selbst ausgestellt). Eigene `--cert/--key` gehen weiterhin vor. Teil 420 und Teil 550 selbst habe ich nicht angefasst.
  - **Erneuern:** Die erste Prüfung kommt 45 s nach dem Start, danach alle 6 Stunden. Neu geholt wird, wenn es fehlt, der Name anders ist oder weniger als 30 Tage übrig sind. Das neue Zertifikat wird ohne Neustart in den laufenden https-Server gesetzt und gilt für neue Verbindungen. Der Web-Wächter (Teil 145) startet ebenfalls mit dem neuen Paar.
  - **Rückfall:** Ist das Zertifikat bald abgelaufen und kommt kein neues, geht es zurück zum selbst ausgestellten.
  - **Anzeige im Web und im Fenster:** Sie zeigt den Zertifikat-Stand mit «gültig bis», die Adresse `https://<name>.ts.net:<port>/` zum Kopieren, den Hinweis «In Tailscale ‹HTTPS Certificates› einschalten», einen Rechte-Hinweis (`sudo tailscale set --operator=<benutzer>`) und den Knopf «🔄 Zertifikat jetzt holen». Dazu gibt es `GET/POST /api/ts_cert`, nur für den Administrator (kein App-Schlüssel, nicht im Bedienermodus).
  - Texte in 5 Sprachen, ein Abschnitt in der Anleitung (de/en/fr/it/rm), ein eigener Selbsttest `tsc_selftest`.
  - Ausschalten ohne Menü: `CFG["ts_cert"] = False`.
- `quelle/LIESMICH.md`: Zeile für den neuen Teil.
- Neu gebaut: `webcam_bewegung_4_42_0.py`, `moveeye_daten_4_42_0.zip`, `LANDKARTE.md` (keine neue Nummer).

## Tests
- `python3 werkzeuge/bauen.py` und `--pruefen`: ok (LANDKARTE aktuell, noch 265 KiB bis zur 4-MiB-Grenze).
- `python3 werkzeuge/ci_lauf.py --pruefen`: ok.
- `py_compile` für den neuen Teil und die gebaute Datei: ok.
- **Nicht getestet:**
  - der Selbsttest (`--self-test`, also auch `tsc_selftest`) und das Laden des Programms für einen Einzeltest: von der Sandbox gesperrt;
  - am Pi das Holen des Zertifikats, `curl -v` gegen die https-Seite und Safari: Die `tailscale`-Befehle waren gesperrt;
  - das Umschalten im laufenden Server: Es benutzt Python-Interna (`SSLSocket.context` bzw. `_context`). Klappt es nicht, schreibt MoveEye einen Eintrag ins Protokoll, und das Zertifikat gilt erst beim nächsten Start.

## Offen / Fragen
1. **Bitte am Pi nachholen:** `tailscale cert --cert-file - --key-file - <name>.ts.net` ausprobieren und prüfen, ob beides auf stdout kommt. Danach den Knopf drücken und `curl -v https://<name>.ts.net:5001/` laufen lassen.
2. **Ort der Anzeige:** Einen Bereich «System › Netz» gibt es nicht. Ich habe die Anzeige unter **Netz & Zugang › Web-Stream** eingebaut, weil dort der Tailscale-Stand schon steht. Soll sie woanders hin?
3. **Rechte:** Erlaubt `sudo -n` den Befehl nicht, braucht es einmal `sudo tailscale set --operator=<benutzer>` im Terminal. MoveEye zeigt das an, macht es aber nicht selbst.
4. **Grenze:** Ohne Warnung geht es nur über die `.ts.net`-Adresse. Über die IP oder über `<pi>.local` warnt der Browser weiter. Andere Links, die `https://<ip>:port` bauen (z.B. «Anmelden nur verschlüsselt», Blinki, Funk), habe ich nicht umgestellt. Sollen sie, wenn das Zertifikat da ist, die `.ts.net`-Adresse zeigen?

Dateien für die Einsendung: `quelle/639zzzzzzzt_tailscale_zert.py`, `quelle/LIESMICH.md`, `LANDKARTE.md`, `webcam_bewegung_4_42_0.py`, `moveeye_daten_4_42_0.zip`.

_Eingesandt aus MoveEye (Aufträge an den Pi-Claude) am 06.12.2026 14:58._

## Übernahme (07.12.2026, Helfer)

**Übernommen** für MoveEye 4.47.0 (Zweig real-einsendungen): Teil 639zzzzzzzt_tailscale_zert neu, Zeile in quelle/LIESMICH.md. Ort der Anzeige bleibt Netz & Zugang › Web-Stream (gibt es nach dem Menü-Umbau weiter). Offen wie im Bericht: Holen am Pi nicht echt getestet.
