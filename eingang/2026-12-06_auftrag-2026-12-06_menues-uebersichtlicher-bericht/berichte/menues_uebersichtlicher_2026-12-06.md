# Menüs übersichtlicher – Bericht (06.12.2026)

Nur gelesen, nichts geändert. Zahlen = Einstellungen pro Abschnitt (TOGGLES / SLIDERS / TEXTS, statisch aus `quelle/` gezählt,
±2). «Einfach» = Hauptschalter, die offen sichtbar sind (SIMPLE_KEYS ∪ MENU_MAIN); der Rest steckt heute in **einer**
zugeklappten «Feineinstellungen (n)». **In «Experte» gibt es keine Unterteilung: alle Einträge stehen flach untereinander.**

## 1. Die längsten Abschnitte

| Abschnitt (Gruppe) | Einträge Einfach / Experte | Problem | Vorschlag |
|---|---|---|---|
| Kopf (Servos) = Camera / Servos + Automatische Kopfbewegung + Servo-Bewegung & Sicherheit (Kameras & Kopf) | ≈ 6 / **57** | drei Abschnitte zu einer Karte zusammengelegt (`also` / TK_MENU_MERGE); in Experte die längste Seite | **c** wieder 3 Unterkarten: «Kopf», «Automatik», «Sicherheit»; **a** in «Kopf»: «Nachführen ▸» (track_*), «Grenzen & Richtung ▸» (pan/tilt/limit/invert) |
| Status-LED & Tasten (Licht & Ton) | 7 / **43** | Farben, Signale, Tasten, Nacht gemischt; «Feineinstellungen (36)» ist selbst wieder lang | **c** «Tasten» als eigene Karte (btn_*, 10); **a** «Farben ▸», «Signale ▸», «Kanäle/Anschluss ▸» (led_ch_*, led_common → **b** nur Experte) |
| Notifications / Push-Nachrichten (Schutz) | 18 / **37** | Ntfy, Telegram, Pushover, E-Mail, Web-Push alle in einer Liste; in Einfach schon 18 sichtbar | **a** je Dienst ein Unterabschnitt «Telegram ▸» usw., nur der gewählte offen; **b** Cooldowns, Clip-Grösse, public_url nach Experte |
| Lade-LED (Licht & Ton) | 3 / **35** | gleiches Muster wie Status-LED (Farben/Signale/Schwellen) | **a** wie Status-LED; **d** Lade-LED-Schalter steht zusätzlich im Akku (charge_led_on/gpio) → zusammenlegen, im Akku nur «→ Lade-LED» |
| Akku (Stromversorgung) | 4 / 22 | Akku, Laden (chg_*), USV (ups_*) gemischt | **a** «Laden & Kälte ▸», «USV ▸» (nur offen, wenn ups_on) |
| KI-Erkennung (Erkennung) | 0 / 17 | in Einfach ganz weg, in Experte lang | **a** es gibt im Fenster schon «KI-Modell» und «Tierart» (TK_AI_MODEL_KEYS / TK_SPECIES_KEYS) → gleich im Web und Sim als Unterabschnitte |
| Wärmebild (Erkennung) | 5 / 17 | Ausrichtung (dx/dy/zoom/rotate) neben Alarmwerten | **a** «Ausrichtung ▸», «Schwellen ▸» |
| Referenz-Scan (Diebstahlschutz) | 1 / 15 | Experte: 15 Zahlenregler | **a** «Schwenkbereich ▸» (pan/tilt_*), **b** settle/min_area nur Experte (heute schon) |
| Gäste erwartet (Schutz) | ? / 11 | eigene Karte unter «Schutz» | **b** Zeiten (fade, lost, still) nach Experte |
| Licht · Aufnahme · Stromsparen · Nachtbericht · Abschreckung · Lautsprecher | 2–9 / 11–14 | knapp über der Grenze; Aufnahme/Scharf stellen haben bewusst keine Feineinstellungen (MENU_NO_FINE, 3.88) | ok lassen bzw. nur **b**; Lautsprecher: «Stimme (Piper) ▸» |

Ganze Gruppen: **Licht & Ton** ≈ 138 Einträge in 8 Karten (Status-LED + Lade-LED allein 78) → **c** neue Gruppe
«Anzeigen & Tasten» (Status-LED, Lade-LED, Extra-Display) oder diese drei unter «Zusatzgeräte». **Erkennung** ≈ 81 in 10 Karten
(die «fine»-Trennlinie hilft schon). **Simulator** (main_einstellungen.gd): «Spiel» 52, «Besuch» 48, «Mover» 29, «Wetter» 19 –
der Sim hat schon Unterkarten (PLACE → Teil) und dasselbe «Feineinstellungen»-Klappen.

## 2. Faustregel (Vorschlag)

- **Einfach: höchstens 7 offene Einträge pro Karte**, Rest in «Feineinstellungen» (≤ 2 → nicht klappen, wie heute).
- **Experte: höchstens 12 Einträge pro Unterabschnitt.** Mehr → thematische Unterabschnitte (Weg a), nicht eine grosse
  «Feineinstellungen».
- **Höchstens 6 Karten pro Gruppe**, sonst teilen (Weg c).
- Jede Einstellung genau **ein** Hauptort, sonst «→ …» (passt zum Menü-Bericht).
- Ein kleiner Selbsttest zählt das und meldet Verstösse (gelb, nicht rot).

## 3. Gleiches Aussehen MoveEye ↔ Simulator

- Heute: Unterteilung *in* einer Karte gibt es dreimal verschieden – Web (`also`, mnFold), Fenster (TK_MENU_MERGE,
  `_menu_tk_sub`, TK_AI_MODEL_KEYS), Sim (PLACE mit Teil, `sub_fold`). Damit es gleich bleibt, sollte es **eine Quelle** geben.
- Vorschlag Schema: neues Feld **`sub`** (Unterabschnitt) pro Einstellung, z. B. Tabelle `MENU_SUB = {key: "Colours"}`
  neben `MENU_MAIN` in `quelle/` (englischer Text = Schlüssel, Übersetzung in DE/TRX). `web_schema` gibt `sub` mit, Web und
  Fenster bauen daraus «Farben ▸». Kein Feld «erweitert» nötig – das deckt Einfach/Experte schon ab.
- `ui_gemeinsam.json` kennt heute nur Gruppen und Sim-«parts», keine einzelnen Einstellungen. Für gleiche Namen reicht ein
  neuer Block **`subs`** (ID → Namen de/en/fr/it/rm, Reihenfolge), den beide Seiten nutzen; der Sim ordnet seine Steuerelemente
  darüber zu (statt eigener Teil-Namen). Für Sim-eigene Einstellungen (Spiel, Besuch, Wetter) gilt nur die Faustregel.

## 4. Passt zu den anderen Berichten?

- **Menü (06.12.)**: Konnte den Bericht selbst nicht lesen (liegt nur im Zweig `einsendung/…menue-pruefen`, git war hier
  gesperrt); geprüft gegen die Entscheide im Auftrag `menue-umbau-web(-2)`: «System & Updates», «Passwort & Benutzer»,
  ein Hauptort + «→ …». **Passt.** Achtung: Gruppe «System & Updates» bekommt viele Karten (Gerät & Hilfe, Updates,
  Protokoll, Einrichten, Entwickler-Kopie, Videos, Datentausch, Entwickler) → verletzt die Regel «≤ 6 Karten» → dort selbst
  Unterteilung oder Datentausch/Videos woanders hin.
- **Einstellungen zentral**: noch nicht eingesandt (kein Bericht in der Kopie). Möglicher Konflikt: holt man Blinki, Spiele,
  Claude usw. alle nach «Einstellungen», werden Gruppen länger – das geht nur zusammen mit dieser Faustregel (neue Gruppe
  «Fragen & Assistenten» unter Einstellungen statt alles in «System»).
- Konflikt mit 3.88 (Besitzer): Aufnahme und Scharf stellen bewusst ohne Feineinstellungen – so lassen.
- Der Web-Umbau verletzt die Gleichheit vorübergehend; Unterabschnitte erst nach dem Nachziehen von Fenster/Sim einführen.

## 5. Schätzung

| | Aufwand | Warum |
|---|---|---|
| Web | **mittel** | mnFold kann schon klappen; `sub` lesen und mehrere Folds bauen, Suche/`?setting=` muss in Unter-Folds öffnen (macht es schon für «Feineinstellungen») |
| Fenster | **mittel** | `_menu_tk_fold` vorhanden; `_menu_tk_sub` / TK_MENU_MERGE und die Sonderfälle (KI-Modell, Tierart, Abschreckung) auf `sub` umstellen |
| Simulator | **klein–mittel** | Teile + `sub_fold` vorhanden; Zuordnung aus `ui_gemeinsam.json` lesen, Test `ui_gemeinsam_test.gd` erweitern |
| Gruppe «Licht & Ton» teilen | klein | nur GROUPS / TK_GROUPS / ui_gemeinsam.json + Übersetzungen |

Plus Übersetzungen der Unterabschnitt-Namen (≈ 25 Namen × 4 Sprachen) und Anleitung.

## Angeschaut

`quelle/570_fenster.py` (SLIDERS, TOGGLES, TK_GROUPS, SECTIONS), `030_…` (TEXTS), `130_scharf_profile_modi.py`
(SIMPLE_SECTIONS/KEYS, simple_hidden), `639c_menu_struktur.py` (MENU_MAIN, MENU_NO_FINE, Fold Fenster), `530_web_hauptseite.py`
(GROUPS, mnFold, MN_NO_FINE), Ergänzungen in 571a, 583, 588, 599b/c, 639f, 639zz, 639zzc, 639zzp, 639zzzz, 639zzzzzg,
639zzzzzzzl/t, 639zzzzzzzzv; LANDKARTE (639zzzg Mehr-Stil); `simulator3d/ui_gemeinsam.json`, `scripts/main_einstellungen.gd`,
`scripts/main_menues.gd`. Nicht im Detail: `mehr.gd` (die Mehr-Seite hat keine langen Einstellungslisten).
