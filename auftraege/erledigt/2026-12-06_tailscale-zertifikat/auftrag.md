# Auftrag: Echtes https-Zertifikat über Tailscale

- **Von:** Koordinator (Claude), freigegeben von Elektro
- **Budget USD:** 3.00
## Was
Safari warnt nach jedem Neustart (selbst ausgestelltes Zertifikat, Teil 420: 3650 Tage, ohne IP-SAN). MoveEye soll per `tailscale cert <name>.ts.net`
ein echtes Zertifikat holen (Name aus `tailscale status --json` → Self.DNSName), in DATA_DIR ablegen (0600), für https verwenden und vor Ablauf
selbst erneuern; Rückfall auf das alte Zertifikat, wenn Tailscale/HTTPS fehlt. Anzeige in Einstellungen › System › Netz mit Adresse
`https://<name>.ts.net:<port>` und Hinweis «In Tailscale ‹HTTPS Certificates› einschalten». Rechte: `tailscale cert` braucht evtl. root bzw.
`tailscale set --operator=<benutzer>` – sudo -n wie bei PDF-Einrichten, nie Passwort fragen. Am Pi echt ausprobieren und im Bericht nennen.
Texte 5 Sprachen. Webserver-Start nur mit kleinem, sicherem Haken ändern (Teil 420).
## Wie testen
bauen.py + --pruefen, ci_lauf.py --pruefen, am Pi: Zertifikat holen, https-Seite mit `curl -v` prüfen.

## Ergebnis (MoveEye)

- fertig · Einsendung `einsendung/2026-12-06_auftrag-2026-12-06_tailscale-zertifikat` · Kosten $1.9913 · 06.12.2026 14:58
