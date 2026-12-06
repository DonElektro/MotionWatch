# Menü-Bericht MoveEye – 06.12.2026

Nur gelesen, nichts geändert. Grundlage: `quelle/` (Stand Entwickler-Kopie) und `simulator3d/scripts/`.

## 1. Was man ändern sollte (nach Wichtigkeit)

| Punkt | heute | Vorschlag | Grund |
|---|---|---|---|
| Entwickler-Kopie (Web) | Einstellungen › **Darstellung & Sprache** (wird hinter «Gerät & Hilfe» eingefügt, 639zzzzzzzt Z. 930–935) | **Daten & Updates** (neben Updates / Protokoll) | Fenster hat sie unter System, der eigene Hinweistext sagt «Einstellungen → System → Entwickler-Kopie» |
| Gerät & Hilfe (Name, Symbol, Hilfe) | Darstellung & Sprache | Gerät & Akku (oder neue Gruppe «System», s. Idee 1) | im Fenster und im Simulator unter «System» |
| Rest der Gruppe System (`~grp:sys`, «Symbol auf dem Handy») | Darstellung & Sprache | bleibt dort – aber nur das App-Symbol, nicht die ganze Restgruppe | was später an «System» angehängt wird, landet sonst unbemerkt in «Darstellung» |
| Gruppe «Entwickler» (Entwickler, Servo-Treiber) | in keiner Zeile von Mehr-Stil → fällt in «Weitere» | eigene Zeile in «Daten & Updates» (nur mit dev_area) | Fenster und Simulator haben eine Gruppe «Entwickler» |
| Hinweis unten auf «Mehr» | «Einrichten, Rundgänge und Werkseinstellungen: Einstellungen › System» | Text auf «Einstellungen › Daten & Updates» | im Web gibt es keine Gruppe «System» mehr (Zeile `g2:setup` steht in «Daten & Updates») |
| Chatten mit Claude | Mehr › **Unterwegs** (nach Karte, 639zzzzk_claude_chat Z. 726) | Mehr › Hilfe & Drucken, neben «Blinki fragen» | hat mit unterwegs nichts zu tun |
| Blinki fragen, Homepage, Homepage (Host) | in keiner Gruppe von MORE_GROUPS → landen als Rest in «Gerät» | Blinki → Hilfe; Homepage(s) → Gerät ausdrücklich | heute Zufall durch Reihenfolge |
| Nachrichten, SMS (LTE-Stick) | Web: in GROUPS «Bei Alarm», aber keine Mehr-Stil-Zeile (→ vermutlich «Weitere» auf Schutz) | Zeile in «Bei Alarm» | im Fenster stehen sie in «Push-Nachrichten» (TK_INSIDE) – **im Browser nachprüfen** |

## 2. Doppelt, fast gleich, verwirrend

- **Gehtest** dreimal: Einstellungen › Erkennung (`#wt-card`), Schutz › Schutz-Werkzeuge (`#pr-wt`), Mehr › Gerät (`m-walk`).
- **Aufnahme**: Einstellungen › Kamera & Kopf **und** Schutz › Bei Alarm (dieselbe Sektion `sec:Recording`).
- **Ort**: «Ort & Uhr» (Gerät & Akku), «Platz einrichten» (Unterreiter Schutz **und** Zeile in Schutz-Werkzeuge), «Zeit, Ort, Temperatur» (Schutz-Werkzeuge).
- **Zonen**: Unterreiter Schutz › Zonen **und** Zeile in «Zeit & Anwesenheit»; **Kameras**: Unterreiter **und** Zeile in «Kamera & Kopf».
- **Protokoll**: Verlauf › Protokoll **und** Einstellungen › Daten & Updates; im Simulator unter Mehr.
- **Spielen**: Unterreiter Mehr › Spielen **und** Gruppe «Spielen» in der Mehr-Übersicht.
- Namen: «Gerät» (Mehr-Gruppe), «Gerät & Akku», «Gerät & Hilfe», «Gerätewarnungen» – vier Mal «Gerät». «Schutz» / «Diebstahlschutz» / «Sicherheit» (Passwort) sind leicht zu verwechseln; Vorschlag «Sicherheit» → «Passwort & Benutzer».

## 3. Abweichungen MoveEye ↔ Simulator ↔ Fenster

- **Einstellungen**: Web (Mehr-Stil, 639zzzg) hat 8 Gruppen (Kamera & Kopf · Erkennung · Licht & Ton · Zusatzgeräte · Gerät & Akku · Netz & Zugang · Darstellung & Sprache · Daten & Updates). Fenster (TK_GROUPS, 639c) hat noch die alten 10 + Entwickler (Mover, Strom, Sicherheit, System je eigene Gruppe). Laut Kopf von 639zzzg kommt das Fenster «nach der Freigabe» – also bewusst offen, aber gross.
- Der Selbsttest 639p vergleicht TK_GROUPS mit `GROUPS` (530) und der gemeinsamen Menü-Datei – nicht mit den sichtbaren Mehr-Stil-Gruppen. Darum fällt die Abweichung keinem Test auf.
- **Simulator** (main.gd GROUPS): «Mover» eigene Gruppe (Web: in Kamera & Kopf), «Strom» und «Netz» unter Zusatzgeräte (Web: Gerät & Akku / Netz & Zugang), «Gerät & Hilfe» unter System; «Updates» steht in **System und Entwickler**.
- **Mehr**: Web 4 Gruppen (Unterwegs · Spielen · Hilfe & Drucken · Gerät); Simulator (mehr.gd ITEMS) eine Liste ohne Gruppen, mit Werkseinstellungen, Protokoll, Hell/Dunkel; Fenster (`_tk_more_bar`, viele Wrapper) eine Leiste ohne Gruppen.
- Hauptleiste Web hat zusätzlich ⭐ Favoriten vorne (639zzzi) – im Fenster / Simulator nicht geprüft.

## 4. Grössere Ideen (höchstens 3)

1. Gruppe **«Daten & Updates» → «System & Updates»** umbenennen und dort sammeln: Gerät & Hilfe, Updates, Protokoll, Einrichten/Werkseinstellungen, Entwickler-Kopie, Entwickler. Dann stimmen alte Hinweise («… › System») wieder, und es passt zu Fenster und Simulator.
2. **Mehr-Stil-Gruppen auch ins Fenster** (TK_GROUPS) und in `ui_gemeinsam.json` übernehmen, damit der Selbsttest 639p die sichtbare Struktur prüft.
3. Mehr: neue Gruppe **«Fragen & Assistenten»** (Blinki, Chatten mit Claude, Anleitung, Tipps) statt Verteilung auf Unterwegs / Gerät; und jede neue Mehr-Zeile muss in MORE_GROUPS stehen (Selbsttest statt Rest-Regel).

## Angeschaut

`530_web_hauptseite` (GROUPS), `639zzzg_mehr_stil` (MS_TEXT_JS «pages», Rest-Regel «Weitere»), `639zzzzzzzt_entwickler_kopie` (Einfügen der Zeile), `570_fenster` (TK_GROUPS, SECTIONS), `639c_menu_struktur` (TK_GROUPS neu, Einfach), `639p_ui_gemeinsam`, `470_web_simulatorseite` (NAV_ITEMS / NAV_SUB), `639i`, `639zzo`, `639zzzi_favoriten`, `525_web_mehr_seite`, `639zzzb_klar` (MORE_GROUPS), `639zzzzk_claude_chat`, `639zzzzk_blinki_web`, `639zzzh_homepage`, `639zzzzw_hp_selbst`, `572_fenster_reiter`; Simulator `scripts/mehr.gd` (ITEMS), `scripts/main.gd` (GROUPS). Nichts im Browser angeschaut – Aussagen aus dem Code.
