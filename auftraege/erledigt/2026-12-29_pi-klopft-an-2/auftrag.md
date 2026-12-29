# Auftrag: Der Pi klopft an, Nachbesserung – Titel «Es braucht dich!», hohe Wichtigkeit, Antippen startet «Sprung»

- **Von:** Koordinator (Claude), für den Besitzer
- **Budget USD:** 6.00
- **Zeitlimit Min.:** 60
- **Pausiert:** nein
- **Lesen erlaubt:** nein
- **Nach:** 2026-12-29_pi-klopft-an
- **Dateien:** nur `werkzeuge/pi_klopft_an.py` und `werkzeuge/pi_klopft_an_test.py`

Zuerst `python3 werkzeuge/einsendung_holen.py 2026-12-29_pi-klopft-an` (holt Skript, Test und die Zeile in `werkzeuge/ci_tests.txt`).

## Anforderungen (freigegeben, Nr. haupt-95, Zusatz zu haupt-94 Teil B, sinngemäss)

1. Der Titel der ntfy heisst «Es braucht dich!», darunter Chat und Auftrag, z. B. «Haupt-Chat: Sim 3.149.0 freigeben, 1 Min.».
2. Die Meldung kommt mit hoher Wichtigkeit, damit der Besitzer sie hört.
3. Antippen startet direkt seinen Kurzbefehl «Sprung». Klappt das nicht, öffnet der Tipp einfach ntfy.

## Was

- **Titel** aller Meldungen genau `Es braucht dich!`, auch bei Problemen, bei der Morgen-Sammlung und bei `--probe`.
- **Text:** je Punkt eine Zeile «<Chat>: <Text>», bei Problemen «<Chat>, Problem: <Text>». Wartet am Morgen mehreres: eine Zeile je Chat.
- **Wichtigkeit** hoch (ntfy-Priorität 4) für alle Meldungen.
- **Antippen:** Kopfzeile `Click` mit dem festen Wert `shortcuts://run-shortcut?name=Sprung`, als Konstante oben im Skript. Nie aus
  dem gelesenen Stand oder aus Einstellungen gebildet. Weiter kein Markdown, keine Aktionen, kein Anhang.
- `--probe` sieht genau so aus wie eine echte Meldung, mit dem Text «Probe: Tippe mich an, dann solltest du springen.»
- Alles andere bleibt: nie doppelt, nachts nur Probleme, Kürzen auf 120 Zeichen, Links im gelesenen Text entschärft, Thema und
  Adresse in keiner Ausgabe. Kommentar im Kopf des Skripts nachziehen.

**Nicht einrichten:** `--einrichten`, `--entfernen` und `--probe` nur gegen den Temp-Ordner und den nachgestellten Server testen. Die
echten Einstellungen nicht lesen.

## Wie testen

`python3 werkzeuge/pi_klopft_an_test.py`, angepasst und ergänzt: Titel, Priorität und `Click` bei Wartendem, Problem, Morgen-Sammlung und
Probe; `Click` bleibt auch dann der feste Wert, wenn im gelesenen Text eine andere Adresse steht. Dazu `python3 -m py_compile`.

Im Bericht ehrlich nennen, was nicht getestet ist (Antippen am iPhone, echter Versand, echter Timer).

## Ergebnis (MoveEye)

- fertig · Einsendung `einsendung/2026-12-29_auftrag-2026-12-29_pi-klopft-an-2` · Kosten $0.7104 · 29.12.2026 12:59
