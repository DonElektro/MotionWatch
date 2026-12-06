# Menü-Bericht MoveEye (06.12.2026)

Ich habe nur gelesen und nichts geändert. Grundlage ist der Quelltext in `quelle/`. Die Webseite und das Fenster habe ich nicht gestartet.

## 1. Was man ändern sollte (nach Wichtigkeit)

| Punkt | heute | Vorschlag | Grund |
|---|---|---|---|
| Entwickler-Kopie, Videos von GitHub | Web: Einstellungen › Darstellung & Sprache (hinter «Gerät & Hilfe»); Fenster: System | eigene Zeile oder Gruppe «Entwickler» (nur mit Entwicklerbereich an), in Web und Fenster gleich | sind Werkzeuge für Entwickler und haben nichts mit der Darstellung zu tun |
| «Gerät & Hilfe» (Gerätename, Einsatzzweck, Tipps, Rundgang, Blinki, Desktop-Hinweis, Protokoll-Tage, Entwicklerbereich an/aus) | Darstellung & Sprache | aufteilen: Name und Einsatzzweck → «Gerät & Akku»; Tipps, Rundgang und Blinki bleiben; Protokoll-Tage → «Daten & Updates»; Entwicklerbereich → Entwickler | hier ist vieles zusammengemischt; «Hilfe» passt nur zu einem Teil |
| Zeile «Symbol auf dem Handy» (`~grp:sys`) | Darstellung & Sprache; öffnet den ganzen **Rest der Gruppe System** | eigene Zeile nur für das App-Symbol, den Rest richtig einteilen | laut Code landet hier alles, was keiner Gruppe zugeteilt ist (530: «not listed → System»). Der Name verrät das nicht |
| Markierkarten · «Gäste erwartet» · Lade-LED | Fenster: Kamera / Schutz / Licht & Ton. Web: fehlen in `MS_PAGES`, landen wohl im Rest von System (nicht ausprobiert) | Web wie das Fenster: Kamera & Kopf / Schutz-Werkzeuge / Licht & Ton (bei der Status-LED) | gleiche Menüstruktur überall |
| Gruppe «Darstellung & Sprache» | hat keine Zeile für die Sprache (die gibt es nur im Kopf mit «DE») | Zeile «Sprache» dazu, oder die Gruppe nur «Darstellung» nennen | der Name verspricht etwas, das fehlt |
| Sicherheit (Passwort, Benutzer) | Web: in «Netz & Zugang»; Fenster: eigene Gruppe | in beiden gleich, eher als eigene Gruppe | ist wichtig und soll nicht versteckt sein |
| «Chatten mit Claude» (/claude) | Mehr › Unterwegs (nach der Karte) | Mehr › Hilfe & Drucken (neben «Blinki fragen») | hat mit «Unterwegs» nichts zu tun |
| Einrichtung / Werkseinstellungen | Daten & Updates | eher in «Gerät & Akku» neben «Ort & Uhr» | Einrichtung hat mit Daten wenig zu tun |

## 2. Doppelte oder verwirrende Einträge

- **Gehtest** steht an 3 Orten: Einstellungen › Erkennung, Schutz › Schutz-Werkzeuge und Mehr › Gerät.
- **Ort einrichten** hat 3 Namen: «Ort & Uhr» (Gerät & Akku), «Platz einrichten» (Unterreiter und Zeile bei Schutz) und «Zeit, Ort, Temperatur». «Ort» (Standort, Uhr) und «Platz» (Zonen im Bild) klarer trennen.
- **Aufnahme** steht in Kamera & Kopf und in Bei Alarm. **Sicherung** steht in Diebstahlschutz und in «Gerät: Sabotage und Sicherung».
- **Protokoll** gibt es unter Verlauf › Protokoll und unter Daten & Updates.
- **Kameras**: einmal als Unterreiter von Einstellungen und einmal als Zeile in Kamera & Kopf. **Werkzeuge** und **Anleitung**: einmal als Unterreiter von Mehr und zusätzlich als Zeile in der Übersicht.
- **Nachtzeit** (Zeit & Anwesenheit) und **Nachtbericht** (Bei Alarm) haben ähnliche Namen.
- Die Gruppennamen sind nicht gleich: «Kameras & Kopf» (Fenster, JSON) ↔ «Kamera & Kopf» (Web); «Was passiert bei Alarm?» ↔ «Bei Alarm»; «Zonen, Zeitplan, Anwesenheit» ↔ «Zeit & Anwesenheit».

## 3. Abweichungen MoveEye ↔ Simulator ↔ Fenster

- **Web-Einstellungen** (Mehr-Stil, `MS_PAGES`): 8 Gruppen. «System» ist aufgeteilt in Gerät & Akku / Darstellung & Sprache / Daten & Updates. Mover ist eine Zeile in Kamera & Kopf, Sicherheit steht in Netz & Zugang.
- **Fenster** (`TK_GROUPS` aus 639c): noch die alten 14 Gruppen (Stromversorgung, Mover, Sicherheit, System und Entwickler je für sich). Auch **`ui_gemeinsam.json`** hat noch die alten Gruppen; der Mehr-Stil ist dort nicht nachgetragen.
- **Simulator-Einstellungen**: Kamerabild, Mover, Licht & Ton, Zusatzgeräte, System und Entwickler, dazu eigene (Szene, Wetter, Besuch, Spiel, Wildtier, Testen). «Kamerabild» heisst in MoveEye «Kamera & Kopf».
- **Mehr**: MoveEye hat 4 Gruppen (Unterwegs · Spielen · Hilfe & Drucken · Gerät). Im Simulator ist es eine Liste ohne Gruppen, dazu mit Rundgang, Selbstdiagnose, Protokoll, Updates, Hell/Dunkel, Roboter und Werkseinstellungen (Werkseinstellungen sind in MoveEye in den Einstellungen; im JSON als Abweichung vermerkt).
- **Entwickler im Simulator**: Laut `mehr.gd` gibt es «Entwickler» nur einmal (Zeile in Mehr). Das JSON führt aber auch eine Gruppe «Entwickler» für den Simulator. Das ist zu klären.

## 4. Grössere Ideen

1. **Eine Liste für alle drei**: die Mehr-Stil-Gruppen in `ui_gemeinsam.json` eintragen und daraus Web (`MS_PAGES`), Fenster (`TK_GROUPS`) und Simulator bauen. Neue Teile tragen sich nur dort ein, damit nichts mehr unbemerkt im Rest von System landet.
2. **Gruppe «Entwickler»** auch im Web (Mehr-Stil), nur sichtbar mit Entwicklerbereich an: Entwickler-Kopie, Videos von GitHub, Servotreiber, unsignierte Updates, Protokoll-Status.
3. **«Darstellung & Sprache» in «Bedienung» umbenennen** (Sprache, Symbole, Unterseiten, Tipps, Rundgang, Blinki). Gerätename und Einsatzzweck nach «Gerät & Akku» (diese Gruppe vielleicht «Gerät» nennen).

## Angeschaute Stellen im Code

`quelle/530_web_hauptseite.py` (JS `GROUPS`, nicht Eingeteiltes → System), `570_fenster.py` (`TK_GROUPS`, `SECTIONS`), `639c_menu_struktur.py` (neue `TK_GROUPS`, `_MENU_MOVES`),
`639zzzg_mehr_stil.py` (`MS_PAGES`, Zeilen im Fenster), `639zzzb_klar.py` (`MORE_GROUPS`), `470_web_simulatorseite.py` (`NAV_ITEMS`, `NAV_SUB`),
`639zzzzzzzt_entwickler_kopie.py`, `639zzzzzzzzv_videos_holen.py`, alle Teile, die etwas in `TK_GROUPS` einfügen, `simulator3d/ui_gemeinsam.json`, `simulator3d/scripts/mehr.gd`.
Nicht angeschaut: das fertige Menü im Browser oder im Fenster (nichts gestartet). Was im Rest von System landet, habe ich aus dem Code abgeleitet und nicht ausprobiert.
