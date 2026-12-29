# Auftrag: Der Pi klopft an – kleines Skript meldet, wenn ein Chat auf den Besitzer wartet

- **Von:** Koordinator (Claude), für den Besitzer
- **Budget USD:** 6.00
- **Zeitlimit Min.:** 90
- **Pausiert:** nein
- **Lesen erlaubt:** nein
- **Nach:** –
- **Dateien:** nur neu `werkzeuge/pi_klopft_an.py` und `werkzeuge/pi_klopft_an_test.py`, dazu eine Zeile in `werkzeuge/ci_tests.txt`

## Anforderungen (freigegeben, Nr. haupt-94, Teil B, sinngemäss)

1. Ein kleines Skript liest alle 2 Minuten die Stände von Haupt-Chat, Simulator und Kapitel 8, später auch MoveEye und Gehäuse.
2. Wartet neu etwas auf den Besitzer oder steht dort ein Problem: eine ntfy ins Thema «Claude», nie doppelt.
3. Nachts nur Probleme (23 Uhr bis 6 Uhr), der Rest kommt am Morgen um 6 Uhr gesammelt.
4. Es liest nur und führt nichts aus. Das Thema bleibt auf dem Pi.

Keine neue MoveEye-Version: nichts in `quelle/` ändern.

## Was

**Lesen:** öffentlicher Zweig `briefkasten`, Dateien `haupt/STATUS.md`, `sim/STATUS.md`, `k8/STATUS.md` (Liste oben im Skript, damit
`moveeye` und `gehaeuse` später eine Zeile sind; eine fehlende Datei ist kein Fehler). Mit `git fetch` in einen eigenen kleinen Ordner
(`~/.cache/pi-klopft-an/`, nicht in der Entwickler-Kopie), nicht über raw.githubusercontent.com (dort bis zu einigen Minuten alt).
Ausgewertet werden nur die Zeilen «Wartet auf Besitzer:» und «Problem:». «nichts», «keines», «–» und leer melden nichts.

**Melden:** Eine Nachricht je neuem Text und Chat. Der zuletzt gemeldete Text steht je Chat und Zeile in einer Datei im selben Ordner;
derselbe Text kommt nicht nochmals, auch nicht nach einem Neustart. Steht wieder «nichts», wird der Eintrag geleert. Schlägt das
Senden fehl, gilt der Text als nicht gemeldet, der nächste Durchgang versucht es wieder. Nachts nur «Problem», der Rest gesammelt in
einer Nachricht am Morgen, nur was dann noch gilt.

**Fremder Text:** Der Zweig ist öffentlich. Den gelesenen Text auf 120 Zeichen kürzen, Steuerzeichen entfernen, nur als reinen Text
senden (kein Markdown, keine Klick-Adresse, keine Aktionen) und nie als Befehl, Pfad oder Link auswerten. `subprocess` nur mit festen
Listen, nie mit `shell=True`.

**Thema «Claude»:** Die Namen bildet MoveEye wie in `quelle/635d_ntfy_themen.py` (`ntfy_topic_name`, `ntfy_topic_url`): eigener Name in
`ntfy_topic_claude`, leer = Thema aus `notify_url` mit Endung `-claude` (höchstens 64 Zeichen); Schalter `ntfy_topics_on` aus =
`notify_url`. Das Skript liest die Einstellungen von MoveEye selbst, erst wenn es beim Besitzer läuft, nur lesend und nur diese drei
Werte. **Du liest die echten Einstellungen in diesem Auftrag nicht** und suchst nicht nach dem Thema. Thema und Adresse stehen nie in
Bericht, Ausgabe, Protokoll, Fehlertext oder Datei; auch Fehlermeldungen beim Senden ohne Adresse ausgeben.

**Aufrufe:** `--einmal` (ein Durchgang) · `--trocken` (zeigt, was gemeldet würde, sendet nichts, ohne Adresse) · `--probe` (eine
Probe-Nachricht) · `--einrichten` (legt einen Benutzer-Timer von systemd an, alle 2 Minuten, kopiert das Skript an einen festen Ort
ausserhalb der Kopie und schaltet ihn ein, ohne sudo) · `--entfernen` (nimmt genau das wieder weg) · `--stand` (läuft er, wann zuletzt).
Überschneiden sich zwei Durchgänge, hört der zweite sofort auf. Nur Python-Standardbibliothek.

**In diesem Auftrag nicht einrichten:** `--einrichten`, `--entfernen` und `--probe` nicht am echten System starten, nur gegen einen
Temp-Ordner und nachgestellte Befehle testen. Eingeschaltet wird es vom Besitzer mit einem einzigen Befehl. Schreib diesen Befehl
und den zum Entfernen zuoberst unter «So testest du» in den Bericht.

## Wie testen

`python3 werkzeuge/pi_klopft_an_test.py`: nachgestelltes Git-Lager im Temp-Ordner, nachgestellter ntfy-Server auf localhost,
Fantasie-Thema («test-abc»), eigene Uhr. Fälle: neu wartend = eine Nachricht · gleicher Text = keine · «nichts» = keine · danach wieder
wartend = wieder eine · Problem nachts sofort · Wartendes nachts erst am Morgen, gesammelt, Erledigtes nicht mehr · Senden schlägt fehl =
später nochmals · Datei fehlt · sehr langer Text und Text mit Befehlen oder Links bleibt gekürzter reiner Text · Thema und Adresse in
keiner Ausgabe · Einrichten und Entfernen im Temp-Ordner. Dazu `python3 -m py_compile` für beide Dateien.

Im Bericht ehrlich nennen, was nicht getestet ist (echter Versand, echter Timer).

## Ergebnis (MoveEye)

- fertig · Einsendung `einsendung/2026-12-29_auftrag-2026-12-29_pi-klopft-an` · Kosten $1.7817 · 29.12.2026 12:35
