# Übergabe Simulator-Chat · 27.12.2026
**Zuerst alle Regeln lesen** (private Seite «Regeln»: `Kurzregeln.md`, `Teil_Simulator.md`, `Anlass_Wechsel.md`; dann `LIES_MICH.md`, `AN.md`, `CLAUDE.md`).
Der Vorgänger hatte **2 Zusammenfassungen**, der neue Chat beginnt bei 0. Zuletzt veröffentlicht: **Sim 3.138.0** (main 548cf730).

## 1. Aufträge, Reihenfolge fest (Wortlaut in der Zentrale, Sammlung `freigaben`)
| Nr. | Was | Stand |
|---|---|---|
| sim-37 | Pflanzen im Spiel ruhiger, `AUFTRAG_pflanzen.md` | Korrektur und Film fertig, **Fehlalarm-Vergleich fehlt**, wartet auf die Wahl des Besitzers, siehe 2 |
| sim-40 | Simulator startet hell, `AUFTRAG_hell.md` | nicht begonnen. Start, sobald der Film fertig ist, mit den Pflanzen bündeln |
| sim-39 (ändert sim-36) | SpaceMouse, `AUFTRAG_spacemouse.md` | nicht begonnen. Nach dem hellen Start, **eigener Zweig**, am Schluss Testversion für Windows, dann anhalten |

Alle drei nur bauen und testen, **Veröffentlichen nicht freigegeben**. Achtung: sim-38 ist etwas anderes (Sim 3.138.0, erledigt). Erledigt: sim-34, sim-35, sim-38.

## 2. Pflanzen (sim-37): Zweig `wip-sim-pflanzen` 0a5e3233 (Grundlage main 548cf730)
**Gebaut:** Alle Pflanzen folgen einem gemeinsamen, aufsummierten Takt (`wind_fx.gd _takt()`, `shaders/pflanzen_wind.gdshaderinc`, `global uniform` in `project.godot`). Einzelheiten: `simulator3d/UEBERGABE.md` im Zweig. Die Windstärke kommt neu weich an (0.4 s) statt in Stufen.
**Selbst nachgeprüft (27.12.):** `sim_pflanzen_test.gd` ohne Bild: alte Fassung rot (16 Fehler), neue grün (33 ok). Mit Bild nur vom Helfer gemessen: alt nach 20 Min. Sprung von 0.136 auf 4.022, neu 0.133 auf 0.111. Auf GitHub läuft der Test nur ohne Bild.
**Film:** `wip-sim-bilder`, `sim-37/pflanzen_film.mp4` (37 s, stumm) und `pflanzen_blatt.jpg`. Nur an Einzelbildern angesehen, **dem Besitzer noch nicht gezeigt**.

| Fassung | Stärke | Tempo | Flattern | Bewegung je Bild |
|---|---|---|---|---|
| Heute | – | – | – | 6.4 |
| Normal | 1 | 1 | 1 | 6.5 |
| Ruhig A | 0.45 | 0.5 | 0 | 3.1 |
| Ruhig B | 0.2 | 0.25 | 0 | 1.8 |
| Aus | 0 | 0 | 0 | 0.3 (nur die Figur) |

**Als Erstes, in dieser Reihenfolge:**
1. Nach einer Nachricht des Besitzers den Film im Chat zeigen und fragen: Ruhig A oder B, und welche Stufe ab Werk (Vorschlag Normal). Vorher `Anlass_Bilder.md` lesen.
   Dazu sagen: «Heute» wirkt im Film eher mild. Der Film ist kürzer als die 40 bis 60 s im Auftrag. «Aus» ist 1 s gerechnet und hin und her abgespielt. Rund 30 von 200 Bildern je Fassung sind nachbearbeitet, nur der Dunst an den Bergen (siehe unten).
2. **Vergleich der Fehlalarme vorher und nachher fehlt ganz**, er gehört zum Auftrag. Das KI-Modell gibt es hier nicht: Prüfstand auf GitHub oder HP. Für den Bewegungsmelder ohne KI liegen `pflanzen_alarm.gd` (nie gelaufen) und `pflanzen_alarm.py` bereit (`wip-sim-bilder`, `uebergabe_2712/film/`).
3. Bestehende Tests laufen lassen, noch keiner lief: zuerst `boden_streu_test`, `baeume_gfx_test`, `camping_schoen_test`, `bergtal_stil_test`, `roboter_web_test`. Danach Vorlauf. Bildrate, Web-Paket, Handy und echte Grafikkarte sind ungeprüft.
4. In allen Filmläufen, auch mit der alten Fassung, stand «SCRIPT ERROR … ALT_PORTS []», vermutlich von der Film-Uhr. An einem normalen Start gegenprüfen.

**Für den Schalter, erst nach seiner Wahl:** `wind_fx.staerke`, `tempo`, `flattern` setzen, der Wechsel ist schon weich. Stellen: `padmap.gd pause_schluss()`, `kit_hud.gd` um Zeile 315, `main_einstellungen.gd` bei `ui_stil`, KEEP-Liste in `main.gd`. Es fehlt eine gemeinsame Abfrage «wird gespielt» für alle Spiele (`spielbereich.gd playing()` kennt nur zwei). Patrouille immer Normal. Texte in fünf Sprachen.

**Funde ausserhalb, nicht geändert, nicht freigegeben:** Der Dunst an den Bergen flackert etwa alle 0.5 s kurz, auch in 3.138.0 (nur mit Software-Renderer gesehen, am HP nachsehen). `tent_wind` und `zeltstoff` rechnen gleich falsch wie vorher die Pflanzen, `cloth`, `tuch_schoen` und `flap` nur ohne eigenen Takt. Die Wolken springen wohl beim Verstellen des Windreglers (nur am Code gesehen).

## 3. Den Besitzer einzeln fragen, ein Punkt pro Antwort, nichts davon ist freigegeben
1. Kurze Texte mit «…» in den Kacheln: ganzer Text erst beim Antippen. Gut so?
2. Digitaler Rucksack: Kopf oben fest stehen lassen?
3. Pausenmenüs, Figur, Kinder-Modus und TV haben kein sichtbares ×.
4. Handy quer, Stil Klassisch und Liste: ☰ und nach dem Drehen auch Figur und Karte liegen ungünstig.
5. Roboter-Labor quer: Teile überlappen.
6. Dunkle Pünktchen im hellen Aussehen.
7. Logo im Kinder-Modus.

Ihm schon gesagt (27.12.): Bei breiter Schrift stehen die Abzeichen im Entdeckungsbuch zu zweit statt zu dritt, einige Titel sind kleiner. **Noch nicht gesagt:** Bedienfeld im Labor wird bei 360 px verkleinert (alt) · beim Zeigen der Kacheln-Bilder nicht erwähnt: gewähltes Feld mit blauem Rahmen (Szene, Tageszeit), Reiter als runde Knöpfe, Fundbuch ohne Papierfarbe, Prüfstand mit − und +, neutrale Kacheln im Kinder-Modus.
Die älteren offenen Punkte (Bergtal wirkt dunkel, «Menü» über «Hund steuern», Hospiz, Griff in Kapitel 7) sind weiter nicht entschieden. Nichts bauen ohne Freigabe, auch wenn der helle Start den ersten vielleicht löst.

## 4. Ungeprüft
- Echtes iPhone und iPad für alles seit 3.135.0, auch für die Kacheln.
- Schriften von Windows, Mac und Browser. Hier läuft Inter, GitHub sehr wahrscheinlich DejaVu (breiter).
- Rumantsch aller neuen Texte.
- `hospiz_wege_test` war zweimal erst im zweiten Versuch grün, nicht untersucht.

## 5. Lehren
- **Neue Skripte, die `roboter_labor.gd` lädt,** gehören in `export_presets.cfg` («Roboter-Labor Web»). `roboter_web_test` vor jedem FERTIG selbst laufen lassen: bei den Kacheln fehlten sieben Dateien.
- Oberflächen-Tests auch mit DejaVu laufen lassen (`lauf_dejavu.sh`). Rollbalken, die auf und zu gehen, können den Simulator endlos anhalten.
- Grenze je Godot-Test auf GitHub: 900 s, darum lange Tests aufteilen, Kopfzeile `## CI: --fixed-fps 60`.
- Test-Ergebnis nie am Text «EXIT 0» ablesen: Rückgabewert, OK-Zeilen und Skriptfehler zählen (`lauf_b.sh`).
- Aufträge an Helfer mit dem genauen Wortlaut der Freigabe. «Behoben» erst melden, wenn die Belege selbst geprüft sind.
- Reihenfolge bei Termin und Wecken hält `termin.sh` ein, Uhrzeiten nur aus `date`.
- Höchstens zwei Godot gleichzeitig (`godot2.sh`), eigenes HOME je Lauf, jeder Worktree braucht einmal den Import.
- Pflanzen-Shader: nie `TIME`, neue Tempi nur ganze Vielfache von 1/200 (Zeit) und 1/24000 (Wind). Lange Summen in GDScript-Zahlen, nicht in `Vector4`.
- Film rechnen: rund 5 s je Bild bei 720 × 1280 und zwei Läufen gleichzeitig, der Pflanzen-Film brauchte rund 1¼ Std.
- Dauer: Pflanzen, Korrektur und Film rund 1 Std. 40 Min. (geschätzt 2¼ bis 4¾ Std.). Kacheln Teil B vom Beginn bis ganz grün rund 11 Std. (26.12.).
- Weiter gültig: nie `push -f`, Termine nur mit `send_later`, vor dem Push `landkarte.py` und `sim_texte.py --pruefen`, am HP übersetzt der erste Start die Shader und kann 20 s und mehr stehen.

## 6. Zweige
- **Weiterführen:** `wip-sim-pflanzen` (Pflanzen und heller Start).
- **Bilder und Werkzeuge:** `wip-sim-bilder` 719974b5 (öffentlich): `sim-37/` (Film), `uebergabe_2712/` (`termin.sh`, `lauf_b.sh`, `lauf_dejavu.sh`, `godot2.sh`, Vorlage für Helfer, siehe `LIESMICH.md` dort).
- **Erledigt, schon in 3.138.0:** `wip-sim-naechste` e3a6865e, `wip-sim-kacheln`, `-k1`, `-k2`, `-k3`, `wip-sim-kaestchen`, `wip-sim-fehler`, `vor-sim-naechste`. Löschen kann nur der Besitzer.
- Laufende Prüfungen auf GitHub: keine von uns. HP nicht belegt.
- Helfer: keine mehr. Nur lokal beim Vorgänger: Protokolle und Einzelbilder, werden nicht gebraucht.

## 7. Beim Besitzer nachzuholen
Der Stand in der Zentrale (`bereiche/simulator`) ist von 00:37 und nennt noch den laufenden Film.
