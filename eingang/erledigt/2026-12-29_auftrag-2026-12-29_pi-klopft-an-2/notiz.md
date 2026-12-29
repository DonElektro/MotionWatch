# Einsendung: auftrag-2026-12-29_pi-klopft-an-2

- **Was:** Ergebnis des Auftrags «Der Pi klopft an, Nachbesserung – Titel «Es braucht dich!», hohe Wichtigkeit, Antippen startet «Sprung»» (`auftraege/2026-12-29_pi-klopft-an-2/auftrag.md`), bearbeitet von Claude Code auf dem Pi
- **Grundlage:** MoveEye 5.44.0 · Entwickler-Kopie auf Commit 33dce4f7 (29.12.2026 12:42)
- **Ergebnis:** fertig
- **Kosten:** $0.7104 (Schätzung von Claude Code) · Budget $6.00 · Dauer 3 Min. · Runden 37
- **Getestet:** siehe «Automatisch erfasst» und den Bericht von Claude Code unten
- **Wunsch an Claude:** prüfen, volles CI laufen lassen, bei Grün übernehmen (ohne Freigabe, Regel des Besitzers ab 07.12.2026); der Auftrag liegt danach in `auftraege/erledigt/2026-12-29_pi-klopft-an-2/`

## Dateien

- `werkzeuge/ci_tests.txt`
- `werkzeuge/pi_klopft_an.py`
- `werkzeuge/pi_klopft_an_test.py`

## Bericht von Claude Code

Ergebnis: fertig

# Bericht 2026-12-29_pi-klopft-an-2

Die drei Wünsche sind umgesetzt, der Test läuft durch. Ob das Antippen am iPhone wirklich «Sprung» startet, ist nicht getestet.

## Geändert
- **Vorgänger:** geholt (Exit 0) und zusammen mit der Arbeit lokal committet (`fe07251e`, nicht gepusht).
- **`werkzeuge/pi_klopft_an.py`:**
  - Oben im Skript stehen jetzt feste Werte: `TITEL = "Es braucht dich!"`, `PRIO = 4` und `KLICK = "shortcuts://run-shortcut?name=Sprung"`.
  - Diese Werte gelten für jede Meldung: Wartendes, Problem, Morgen-Sammlung und `--probe`. Sie kommen nie aus dem gelesenen Stand oder aus den Einstellungen.
  - Weiterhin kein Markdown, keine Aktionen, kein Anhang.
  - **Text:** je Punkt eine Zeile «<Chat>: <Text>», bei Problemen «<Chat>, Problem: <Text>». Am Morgen eine Zeile je Chat.
  - **`--probe`:** sieht aus wie eine echte Meldung, mit «Probe: Tippe mich an, dann solltest du springen.»
  - Der Kommentar im Kopf des Skripts ist nachgezogen.
  - Alles andere bleibt wie vorher: nie doppelt, nachts nur Probleme, Kürzen auf 120 Zeichen, Links entschärft, Thema und Adresse in keiner Ausgabe.
- **`werkzeuge/pi_klopft_an_test.py`:** Jede Art von Meldung wird jetzt auf Titel, Priorität 4 und den festen `Click` geprüft, dazu der genaue Text. Neu geprüft wird auch: `Click` bleibt fest, wenn im gelesenen Text oder in den Einstellungen eine andere Adresse steht.

## Abweichungen
- Die 120 Zeichen gelten für den gelesenen Text. Der Chat-Name steht davor, die ganze Zeile ist also etwas länger.
- Die Emoji je Art bleiben (⏳ wartet, ⚠️ Problem, 🌅 Morgen). Die Probe zeigt ⏳, wie eine echte Meldung «wartet».

## Tests
- `python3 werkzeuge/pi_klopft_an_test.py`: alle Prüfungen bestanden. Er lief nur im Temp-Ordner, mit nachgestelltem ntfy-Server und nachgestelltem systemctl; die echten Einstellungen wurden nicht gelesen.
- `python3 -m py_compile` für beide Dateien: ok.
- Browser-Tests: nicht nötig, kein Web-Teil betroffen.
- **Nicht getestet:** Antippen am iPhone, echter Versand an ntfy, echter Timer.

## Offen / Fragen
- In `werkzeuge/ci_tests.txt` sagt die Beschreibung der Zeile vom Vorgänger noch «ohne Click / Actions». Ich habe sie nicht geändert, weil der Auftrag nur die zwei Skripte erlaubt. Der Integrator sollte sie nachziehen.
- Was passiert, wenn der Kurzbefehl «Sprung» nicht startet, entscheiden iOS bzw. die ntfy-App, nicht das Skript. Möglicherweise erscheint eine Fehlermeldung von Kurzbefehle statt ntfy. Am besten einmal mit `--probe` am iPhone ausprobieren.
- Ist das Skript schon eingerichtet, läuft die alte Kopie weiter, bis der Besitzer `--einrichten` nochmals ausführt.

## Automatisch erfasst (MoveEye)

- **Geändert:** 3 Dateien mitgeschickt, 0 gebaut / nicht mitgeschickt, 0 gelöscht
- **Tests gelaufen:** ja (2 Befehle)
  - `python3 werkzeuge/pi_klopft_an_test.py`
  - `python3 -m py_compile werkzeuge/pi_klopft_an.py werkzeuge/pi_klopft_an_test.py`

_Eingesandt aus MoveEye (Aufträge an den Pi-Claude) am 29.12.2026 12:59._

## Übernommen (Haupt-Chat, 29.12.2026)

Unverändert nach `werkzeuge/` übernommen, ohne neue MoveEye-Nummer. Zusätzlich geprüft: eigener Test grün, `--trocken` am echten
Zweig `briefkasten`. Nicht getestet: echter Versand, echter Timer, Antippen am iPhone.
