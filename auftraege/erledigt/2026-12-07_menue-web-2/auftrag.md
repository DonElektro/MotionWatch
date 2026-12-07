# Auftrag: Menü-Umbau Web – Teil 2 von 4 (Unterabschnitte, Push, Doppeltes, Faustregel, Anleitung)

- **Von:** Koordinator (Claude), freigegeben von Elektro
- **Nach:** 2026-12-07_menue-web-1
- **Budget USD:** 12.00
- **Zeitlimit Min.:** 120
- **Dateien:** wie Teil 1 (`639zzzzzzzzz_menue_zentral.py`, `639zzzg_mehr_stil.py`, `ui_gemeinsam.json`), dazu `531a` (Push-Karten),
  Teile mit Doppelwerten (460 Werkzeugseite, 639zzp, 639zzzzm, 639zzzz), Anleitung (HELP_PAGE de/en, HELP_X fr/it/rm),
  `werkzeuge/menue_faustregel_test.py`, `ci_tests.txt`. NICHT: Fenster, Simulator-Skripte.

## Start (zuerst!)

**Jeden Befehl einzeln aufrufen** – ohne `cd`, `&&`, `;`, `|`, Here-Docs (sonst ohne Freigabe abgelehnt). Python so:
`python3 werkzeuge/<name>.py <argumente>`.

1. `python3 werkzeuge/einsendung_holen.py 2026-12-07_menue-web-1` – holt das Ergebnis von Teil 1. **Exit 1 → sofort aufhören**,
   nur im Bericht vermerken («Teil 1 nicht fertig»), nichts ändern.
2. Lesen: `auftraege/2026-12-07_menue-web-1/hinweise.md` (Entscheide A–D, Fallen) und der Bericht von Teil 1
   (`git show origin/einsendung/…_auftrag-2026-12-07_menue-web-1`, notiz.md / bericht.md).
3. Bericht früh anlegen (`auftraege/2026-12-07_menue-web-2/bericht.md`) und laufend nachführen.

## Was

1. Unterabschnitte «Name ▸» fertig: Status-LED/Lade-LED («Farben ▸», «Signale ▸», «Kanäle/Anschluss ▸» Experte), Akku («Laden &
   Kälte ▸», «USV ▸»), KI («KI-Modell ▸», «Tierart ▸»), Wärmebild («Ausrichtung ▸», «Schwellen ▸»), Kopf («Nachführen ▸», «Grenzen &
   Richtung ▸»). Suche / `?setting=` öffnet den Unterabschnitt.
2. Push: je Dienst ein Unterabschnitt, nur aktive Dienste offen (531a).
3. Doppelwerte refscan_every, qrk_on, mk_on, zf_mask_top, browser_alarm: Hauptort zentral, andere Stelle «→ …» (nichts entfernen,
   was es nur einmal gibt).
4. `werkzeuge/menue_faustregel_test.py`: zählt Einfach ≤ 7 / Karte, Experte ≤ 12 / Unterabschnitt, ≤ 6 Karten / Gruppe; Verstösse
   nur als Warnung (Exit 0) + Zeile in `ci_tests.txt` (basis).
5. Anleitung und alle Texte, die alte Orte nennen («Einstellungen › System», «Daten & Updates» …), in allen 5 Sprachen nachziehen.
6. Im Bericht: Liste der Unterschiede Web ↔ Fenster ↔ Simulator für Teil 3 und 4.

## Wie testen

Wie Teil 1, dazu `python3 werkzeuge/menue_faustregel_test.py` und, wenn es nicht zu lange dauert, `python3 werkzeuge/web_rauchtest.py`.

## Ergebnis (MoveEye)

- nicht fertig: Nicht fertig: Teil 1 ist nicht fertig. Der erste Startschritt endete mit Exit 1 («Keine Einsendung für gefunden.»). Wie der Auftrag es verlangt, habe ich danach · Einsendung `einsendung/2026-12-07_auftrag-2026-12-07_menue-web-2` · Kosten $0.0969 · 07.12.2026 03:34
