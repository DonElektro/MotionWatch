# Einsendung: auftrag-2026-12-29_pi-klopft-an

- **Was:** Ergebnis des Auftrags «Der Pi klopft an – kleines Skript meldet, wenn ein Chat auf den Besitzer wartet» (`auftraege/2026-12-29_pi-klopft-an/auftrag.md`), bearbeitet von Claude Code auf dem Pi
- **Grundlage:** MoveEye 5.44.0 · Entwickler-Kopie auf Commit f6af6373 (29.12.2026 12:12)
- **Ergebnis:** fertig
- **Kosten:** $1.7817 (Schätzung von Claude Code) · Budget $6.00 · Dauer 8 Min. · Runden 45
- **Getestet:** siehe «Automatisch erfasst» und den Bericht von Claude Code unten
- **Wunsch an Claude:** prüfen, volles CI laufen lassen, bei Grün übernehmen (ohne Freigabe, Regel des Besitzers ab 07.12.2026); der Auftrag liegt danach in `auftraege/erledigt/2026-12-29_pi-klopft-an/`

## Dateien

- `werkzeuge/ci_tests.txt`
- `werkzeuge/pi_klopft_an.py`
- `werkzeuge/pi_klopft_an_test.py`

## Bericht von Claude Code

Ergebnis: fertig

# Bericht: Der Pi klopft an (haupt-94, Teil B)

Das Skript ist gebaut und lokal committet. Der eigene Test läuft grün. Nicht ausprobiert sind der echte Versand an ntfy, der echte Timer und der echte Zweig `briefkasten`.

## So testest du
- **Einschalten** (ein Befehl, sobald der Stand in der Entwickler-Kopie ist):
  `python3 ~/Desktop/Claude/MotionWatch/werkzeuge/pi_klopft_an.py --einrichten`
- **Entfernen:** `python3 ~/.local/share/pi-klopft-an/pi_klopft_an.py --entfernen`
- **Weitere Aufrufe**, alle mit dem Skript unter `~/.local/share/pi-klopft-an/pi_klopft_an.py`:
  - `--stand`: läuft er, wann zuletzt, mit welchem Ergebnis.
  - `--trocken`: zeigt, was gemeldet würde, und sendet nichts.
  - `--probe`: schickt eine Probe-Nachricht ins Thema «Claude».
- **Hinweis auf linger:** Zeigt `--einrichten` diesen Hinweis, einmal `sudo loginctl enable-linger <Benutzer>` eingeben. Sonst läuft der Timer nur, solange du angemeldet bist. Das Skript selbst ruft nie sudo auf.

## Geändert
- **Neu `werkzeuge/pi_klopft_an.py`** (nur Standardbibliothek):
  - **Lesen:** Holt mit `git fetch --depth 1` den Zweig `briefkasten` in den Ordner `~/.cache/pi-klopft-an/`. Die Liste `CHATS` steht oben im Skript; MoveEye und Gehäuse sind schon als auskommentierte Zeile vorbereitet. Ausgewertet werden nur «Wartet auf Besitzer:» und «Problem:».
  - **Nie doppelt:** Ein Merkzettel je Chat und Zeile verhindert doppelte Meldungen, auch nach einem Neustart. Steht wieder «nichts», wird der Eintrag geleert. Schlägt das Senden fehl, versucht es der nächste Durchgang wieder.
  - **Nachts:** Von 23 bis 6 Uhr kommen nur Probleme, mit hoher Priorität. Was sonst wartet, kommt beim ersten Durchgang ab 6 Uhr in einer einzigen Nachricht, nur was dann noch gilt.
  - **Fremder Text:**
    - Steuerzeichen werden entfernt und der Text auf 120 Zeichen gekürzt.
    - «://» und «www.» sind entschärft, damit kein Link entsteht.
    - Gesendet wird nur reiner Text: kein Markdown, keine Klick-Adresse, keine Aktionen.
    - `subprocess` läuft nur mit festen Listen.
  - **Thema «Claude»:** Wird wie in `quelle/635d_ntfy_themen.py` gebildet, aus nur drei Einstellungen. Thema und Adresse stehen nie in einer Ausgabe oder Datei.
  - **Überschneidung:** Läuft schon ein Durchgang, hört ein zweiter sofort auf (Sperre mit flock).
  - **Einrichten und Entfernen:** Die Timer-Dateien liegen unter `~/.config/systemd/user/`. `--entfernen` löscht nur Dateien, die das Skript selbst angelegt hat.
- **Neu `werkzeuge/pi_klopft_an_test.py`**.
- **`werkzeuge/ci_tests.txt`:** eine Zeile in der Gruppe kern-3, Themen `pi-claude,push`.
- Nichts in `quelle/`, keine neue Version.

## Tests
- `python3 -m py_compile` für beide Dateien: ok.
- `python3 werkzeuge/pi_klopft_an_test.py`: alles grün, alle Fälle aus dem Auftrag. Dazu kommen:
  - fehlender Zweig
  - fehlendes ntfy-Thema
  - zwei Chats in einer Morgen-Nachricht
  - Prüfung, dass Thema und Adresse auch in keiner Datei stehen
- `ci_lauf.py --pruefen` und `geheimnis_scan.py`: ok.
- Browser-Tests und Durchklicken braucht es nicht: in MoveEye ist nichts Sichtbares geändert.
- **Nicht getestet:** echter Versand an ntfy, echter Timer unter systemd, der echte Zweig `briefkasten` und das Aussehen in der ntfy-App. Echte Einstellungen und Internet habe ich nicht angefasst.

## Abweichungen
- **Kein reines ntfy-Thema:** Ist `notify_url` keine reine ntfy-Themen-Adresse (z. B. ein Webhook), sendet das Skript nichts und meldet «kein ntfy-Thema». MoveEye würde an diese Adresse senden, aber ein Webhook versteht keine ntfy-Nachricht. So ist es sicherer.
- **Mehr Wörter für «nichts»:** Auch «Nichts.», «-» und «—» melden nichts.
- **Merkzettel bleibt:** `--entfernen` lässt den Merkzettel stehen, damit nach einem neuen Einrichten nichts doppelt kommt.

## Offen / Fragen
- **Ganzes CI bei kleinen Änderungen:** `werkzeuge/pi_klopft_an.py` hat in `ci_auswahl.py` (THEMA_PFAD) kein Thema. Ein Zweig, der nur dieses Skript ändert, startet darum das ganze CI. Vorschlag: eine Zeile `("werkzeuge/pi_klopft_an*", ["pi-claude"])` in THEMA_PFAD. Ich durfte die Datei nicht ändern.
- **Format von STATUS.md:** Den Zweig `briefkasten` und seine STATUS.md konnte ich nicht sehen. Angenommen sind Zeilen wie `Wartet auf Besitzer: …` oder `- **Problem:** …`.
- **Dauernde Fehler:** Kein Internet oder ein fehlender Zweig kommen nicht per ntfy, nur in `--stand` und im Journal. Ist das so gewünscht?
- **Links in der App:** Die ntfy-App auf Android macht aus «beispiel.ch» ohne «https://» eventuell trotzdem einen Link.

## Automatisch erfasst (MoveEye)

- **Geändert:** 3 Dateien mitgeschickt, 0 gebaut / nicht mitgeschickt, 0 gelöscht
- **Tests gelaufen:** ja (3 Befehle)
  - `python3 -m py_compile werkzeuge/pi_klopft_an.py werkzeuge/pi_klopft_an_test.py`
  - `python3 werkzeuge/pi_klopft_an_test.py`
  - `python3 werkzeuge/ci_lauf.py --pruefen`

_Eingesandt aus MoveEye (Aufträge an den Pi-Claude) am 29.12.2026 12:34._

## Übernommen (Haupt-Chat, 29.12.2026)

Unverändert nach `werkzeuge/` übernommen, ohne neue MoveEye-Nummer. Zusätzlich geprüft: eigener Test grün, `--trocken` am echten
Zweig `briefkasten` liest alle drei Stände. Nicht getestet: echter Versand, echter Timer.
