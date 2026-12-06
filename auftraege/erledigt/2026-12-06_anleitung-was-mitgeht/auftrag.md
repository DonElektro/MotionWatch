# Auftrag: Anleitung «Was mitgeht» im Claude-Chat nachführen

- **Von:** Koordinator (Claude), freigegeben von Elektro
- **Budget USD:** 1.00
- **Dateien:** Anleitung (HELP_PAGE und HELP_X am Dateiende bzw. die Teile in quelle/, die den Abschnitt «Was mitgeht» / «What is sent» zum Claude-Chat enthalten – mit `grep -rn "Was mitgeht\|What is sent" quelle/` finden), ggf. Texte in TRX fr/it/rm

## Was

Der Abschnitt «Was mitgeht» (Claude-Chat) in der Anleitung sagt in allen 5 Sprachen noch sinngemäss «keine Werkzeuge, Claude kann
nichts schalten». Das stimmt seit 4.42.0 nicht mehr. Bitte so nachführen, dass er den heutigen Stand richtig und kurz beschreibt:
- Was an die Cloud geht: die Nachrichten, Regeln 📏 und Erinnerungen 🧠, Anhänge; Dateien aus «🤖 Claude» nur, wenn Claude sie liest;
  das Kamerabild nur, wenn du ausdrücklich danach fragst; Bilder aus Aufnahmen nur mit eingeschaltetem Schalter (ab Werk aus);
  Websuche/Webseiten und Code-Ausführung nur mit den jeweiligen Schaltern.
- Was Claude tun kann: Werkzeuge unter ⚙️ Werkzeuge (Ordner, Code, Internet, Kamera, Aufnahmen, Erinnerungen, Radio, MoveEye
  steuern mit der Rechteliste von Blinki und «So sei es»); was nie geht (Löschen von Aufnahmen, Zugänge/Passwörter).
- Kosten: alles läuft über deinen API-Schlüssel, siehe 💰 Cloud-Kosten.
Alle 5 Sprachen (de, fr, it, rm, en), gleicher Inhalt, kurz. Sonst nichts ändern.

## Wie testen

- `python3 werkzeuge/bauen.py` und `python3 werkzeuge/bauen.py --pruefen`
- `python3 werkzeuge/ci_lauf.py --pruefen`
- Im Bericht die geänderten Stellen nennen.

## Ergebnis (MoveEye)

- fertig · Einsendung `einsendung/2026-12-06_auftrag-2026-12-06_anleitung-was-mitgeht-2` · Kosten $0.6759 · 06.12.2026 22:39
