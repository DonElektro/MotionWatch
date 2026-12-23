STATUS: BEREIT ZUR ÜBERNAHME

Stand: 23.12.2026, 06:28 · Zweig wip-kapitel7 · letzter Commit mit Inhalt: 164af66 (alles gepusht)

## Gebaut: Kapitel 7 «Das Tal der drei Steine», vom Spalt bis zum Rastplatz (1676 m Weg)
- 8 Stationen nach dem freigegebenen Ablauf-Plan, 6 Nischen mit Foto-Funden, 2 Gabelungen, 4 Abzeichen.
- Neu: Lia läuft den ganzen Weg mit, Räuberleiter, Rätsel mit dem Ringstein, Maggies Bellen (Ton und sichtbare Ringe).
- Texte in de / fr / it / rm / en, 29 neue Stimmen (deutsch, Erzähler und Lia). PC- und Handy-Stufe.
- Kein Eingriff in gemeinsame Skripte. Einzige gemeinsame Dateien: `i18n/texte.json`, `i18n/abdeckung.txt`, `klang/stimmen/`, `shaders/bach.gdshader`
  (neuer Wert mit altem Standard).

## Am Bild geprüft
PC «mittel»: Probestück und die neuen Stationen, dazu Ring-Blick, Räuberleiter, Klangringe und Rastplatz im laufenden Spiel. Handy-Stufe: 6 Orte.

## Tests (03:51, dieser Stand): alle grün
Kapitel 1, 3, 4, 5, 6 (vier Tests) und 7 (ganz durchgespielt, beide Spuren jeder Gabelung, alle Nischen), Nebel, Stand, Kette, Sicht, Punkt, Haltung, Figur.
Sim-Texte und Geheimnis-Scan sauber. (Kapitel 1 und 5 sind nur mit «--fixed-fps» rot, auch ohne Kapitel 7.) CI auf GitHub: noch nicht gelaufen.

## Nicht geprüft
Echtes Handy, Browser, Controller, echtes Tempo auf einem PC, Stimmen angehört, Filme in voller Länge mit allen Teilen, Spieldauer 15–20 Min.,
fr / it / rm / en gegengelesen, zusammen mit dem neuen main (73acc70).

## Bekannte Fehler und Schwächen
- Lia kommt der Kamera beim Stehenbleiben manchmal nahe.
- Beim Hinaufziehen von Lia steht die Figur auf den Standbildern zu aufrecht; in Echtzeit ansehen.
- Ring-Blick: Man sieht zwei Steine statt drei, der hinterste ist verdeckt.
- Aufbau des Tals: rund 8 s ohne Grafikkarte (Probestück 2 s).
- Handy-Stufe: 0,32–0,46 Mio. Dreiecke, etwas mehr als die angepeilten 0,3 Mio.

## Für den Haupt-Chat bei der Übernahme
- Zusammenführen mit main: ein Konflikt, nur in `simulator3d/i18n/abdeckung.txt` (wird erzeugt: neu erzeugen, danach `sim_texte.py --pruefen`).
- Kapitel 7 aus `KAPITEL_PROBE` (`kit_abenteuer.gd`) nehmen, damit es ins Menü kommt; die Kapitel-Folge 6 → 7 prüfen.
- `kit_k7_test.gd` braucht rund 8 Min. (Zeitlimit im CI).
- Vorschläge, nicht gemacht: (1) `maggie_hund.gd` `bellen()`: Ton liegt auf Talhöhe 0, darum in hohen Tälern kaum hörbar.
  (2) `kit_abenteuer.gd` `maggie_boden_frei()`: frei gesteuert kennt Maggie die Felswände eines Kapitels nicht.
  (3) «Hängst du fest?» kommt nach festen 90 s; je Schritt einstellbar machen.

## So testest du
1. Simulator starten, im Entwickler-Aufruf `{"action": "kit", "do": "start", "kapitel": 7, "name": "Nina"}` (nach der Übernahme: im Menü Kapitel 7).
2. Durch den Spalt bis zur hohen Stufe gehen, dort mit Lia hinauf.
3. Beim Ringstein durchschauen und Lia mit links / rechts dirigieren, bis die Steine in einer Linie stehen.
4. Maggie in den Gang schicken und ihrem Bellen folgen, dann über das Felsband zum Rastplatz.

## Freigabe mit dem Codewort
Karte und Probestück 22.12. 20:33 · Rest von Kapitel 7 22:55 · Ablauf-Plan 23:19. Stimmen und Titel bestätigt 23.12. 00:47.
**Fertiges Kapitel 7: freigegeben mit dem Codewort am 23.12.2026 um 06:28**, nachdem Elektro die 9 Bilder und die Schwächen oben gezeigt
bekommen hat (Übernahme so, ohne vorheriges Nachbessern).
