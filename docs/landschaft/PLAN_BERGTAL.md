# Bauplan: Bergtal frei, Maggie und Umgebung des Hospizes im Stil von Kapitel 7

Stand 23.12.2026, Karten-Chat. **Nur gelesen und geplant, nichts gebaut, kein Godot-Lauf.** Grundlage: `wip-land-probe` 819078c.
Gebaut wird erst nach dem Startsignal des Haupt-Chats, am besten **nach** Kapitel 1 bis 5. Schwesterpläne: `PLAN_K2_K4_K5.md`, `PLAN_K1_K3.md`.

## 1. Kurz
| Teil | Was sich ändert | Aufwand |
|---|---|---|
| Bergtal frei | wärmeres Bild **nur im Fenster**, satteres Grün, mehr Blumen fern vom Lagerplatz | 90 bis 120 Min. |
| Maggie | je Jahreszeit eigene Werte, kein zweites System | 45 bis 60 Min. |
| Hospiz-Umgebung | Fels und Wiese am Pass bei Tag; Grusel-Nächte unverändert | 30 bis 45 Min. |

Mit 2 Assistenten etwa **2 bis 3 Std.**, dazu 1 bis 2 Std. Bilder und Tests auf dem HP. Unsicherheit **mittel bis gross**, weil hier alle Spiele und MoveEye dieselbe Karte benutzen.

**Einfachste Lösung:** nur das Licht im Fenster (Abschnitt 4). Das ist der grösste Gewinn fürs Auge mit dem kleinsten Risiko für die Erkennung.

## 2. Was ich im Code gefunden habe
1. **Das Bergtal ist schon weit:** Relief-Boden, Grasbüschel, Blumen, Geröll, neuer See, Bäche mit Strömung, Dunst. `StilWiese` und `StilWasser` bringen hier wenig. **Es fehlt vor allem Licht und Farbe.**
2. **Alle Kameras teilen Licht und Umgebung.** Fenster, Kopf- und Weitwinkelkamera zeichnen dieselbe Welt mit `main.env`. Wer `main.env` ändert, ändert auch, was MoveEye bei Tag sieht. Das Wärmebild hat eine eigene Umgebung (`th_env`), nachts gibt es eigene Kopien (`night_envs`).
3. **Es gibt ein Vorbild für getrennte Umgebungen:** `grafik_hoch.gd` `_pre_draw()` gibt den MoveEye-Kameras eine Kopie von `main.env` und gleicht sie laufend ab.
4. **Die Sonne ist gemeinsam.** Eine eigene Umgebung trennt Umgebungslicht, Belichtung und Dunst, aber nicht das Sonnenlicht.
5. **Pflanzen um den Lagerplatz** stehen auf Ebene 1, die MoveEye sieht (`boden_nah.gd`, 24 m fest um den Platz). Ebene 128 (`HELPER_LAYER`) sieht nur das Fenster.
6. **Jahreszeiten:** `_season_params()` setzt `grass_tint` und Schneegrenze je Jahreszeit. Im Winter gibt es kein Nahfeld. `StilWiese.C_SAFTIG` ist Sommer und wäre im Herbst und Winter falsch.
7. **Viele setzen den Nebel jedes Bild:** `bergtal.gd` `_tick()`, `bergtal_aussicht.gd` (Stimmungen, Nebelmeer), `maggie_gefahr.gd` (je Jahreszeit), `bergtal_horror.gd` (`maxf`). `StilLicht.setzen()` schreibt feste Werte und würde das alles überschreiben. Es kennt auch **kein Wetter**.
8. **Aufnahmen in `bergtal_horror.gd`** und die Hospiz-Räume (`bergtal_orte.gd`) haben eigene Lichter. Nicht anfassen.

## 3. MoveEye-Erkennung
| Messung | Welt und Grafik | Folge |
|---|---|---|
| **Prüfstand** (`pruefstand.py`) | `stellplatz`, Qualität `simple` (Vorgabe); die anderen Pläne laden eigene Szenen, im Skript kommt `bergtal` nicht vor | bleibt gleich, solange nichts Gemeinsames geändert wird |
| **Erkennungstest** (`werkzeuge/erkennungstest`) | «wald» und «wild» **im Bergtal**, aber `simple` und `lite` | bleibt gleich, solange der Stil erst ab «mittel» gilt |
| **Alltag**: MoveEye schaut dem Bergtal bei «mittel» oder «hoch» zu | sieht Licht und Pflanzen mit | darum das Fensterlicht getrennt halten |

**Drei feste Regeln, damit die Zahlen gleich bleiben:**
1. Der Stil gilt nur in der Szene `bergtal`, nur ab «mittel», nie bei Lite oder Web.
2. `main.gd`, `grafik_natur.gd`, `baeume.gd`, `gras.gd`, `colors.gd`, `licht.gd` und `wetter.gd` werden **nicht** geändert, sie gelten für alle Szenen.
3. Im Umkreis von 24 m um den Lagerplatz ändert sich an Pflanzen und Steinen nichts. Zusätzliche Blumen kommen auf Ebene 128 und werfen keinen Schatten.

**Nachweis:** Prüfstand `quick` vor und nach dem Umbau, gleicher Zufallsstart. Einzelne Zahlen schwanken durch die Rechenzeit; «zahlengleich» lässt sich darum am sichersten am Bild zeigen: feste Kamera, feste Uhrzeit, Bild von `cams[0]` und `cams[1]` mit und ohne Stil Punkt für Punkt vergleichen (Wind und Wolken angehalten).

## 4. Bauweise
**Neu `scripts/bergtal_stil.gd`**, ein Knoten am Tal, von `bergtal.gd` mit einem Aufruf angelegt.
- **Fensterlicht:** eigene Umgebung für `view_cam`, Kopie von `main.env`, jedes Bild abgeglichen (wie `grafik_hoch.gd`), **danach** werden nur in der Kopie Umgebungslicht, Farbe und Belichtung verschoben. Dichte und Höhe des Nebels bleiben immer die von `main.env`. So bleiben Wetter, Nebelmeer, Stimmungen und Maggies Nebel erhalten, und nichts summiert sich auf.
- **Verschiebung statt fester Werte:** mal Faktor (Start: Umgebung × 1.25, Belichtung × 1.05, Farbe 30 % wärmer), voll bei klarem Wetter, null bei Regen, Nebel, Schneefall und Nacht.
- **Sonne unverändert.** Reicht das im Bild nicht, ist eine wärmere Sonnenfarbe ein **eigener Entscheid des Besitzers**, weil MoveEye sie mitsieht.
- **Aus**, wenn ein Kapitel läuft (`kit`, eigenes Licht), im Horror-Modus und im Fotomodus.

**Boden:** `grass_tint` je Jahreszeit in `_season_params()`. Achtung: Den Boden sieht auch MoveEye. Darum höchstens etwa 8 % Änderung und nur bei eingeschaltetem Stil.

**Jahreszeiten (Maggie und frei):**
| | Bild im Fenster | Wiese |
|---|---|---|
| Frühling | klar, leicht kühl, frisches Grün | mehr Blumen, Ebene 128 |
| Sommer | warm, abends golden | mehr Blumen in Flecken |
| Herbst | tief und golden, Nebel bleibt | keine neuen Blumen |
| Winter | **nur Schatten etwas blauer, keine Wärme, Belichtung × 1.0** | nichts, Schnee bleibt |

Maggie bekommt keine eigene Lichtdatei: Sie lädt dieselbe Szene mit `bt_season`, die Tabelle oben gilt automatisch. In den Höhlen- und Gefahr-Szenen prüfen, ob es dunkel genug bleibt.

**Hospiz:** Die Umgebung am Pass bekommt das Fensterlicht wie der Rest, bei Tag und ohne Horror-Modus. Innenräume, Lampen, Türen und Nebel der Nächte unverändert.

## 5. Pakete
| | Dateien | Reihenfolge |
|---|---|---|
| **H6** Licht und Jahreszeiten | `scripts/bergtal_stil.gd` (neu), `scripts/bergtal.gd` (Aufruf und `_season_params`), `werkzeuge/bergtal_stil_test.gd` (neu) | zuerst |
| **H7** Blumen und Pass | `scripts/bergtal_stil_flora.gd` (neu), von `bergtal_stil.gd` geladen | gleichzeitig |
| **Prüfer** | ändert nichts: Bilder, Prüfstand, Tests | danach |

Nicht angefasst: `bergtal_horror.gd`, `bergtal_orte.gd`, `maggie_*.gd`, `bergtal_abenteuer.gd`, `boden_nah.gd`.

## 6. Prüfen
- **Neuer Test:** `main.env` vor und nach dem Stil gleich (alle Werte); `cams[0]`, `cams[1]` und Wärmebild haben nie die Fenster-Umgebung; aus bei Lite, «einfach», `MW_STIL=alt`, Nacht, Regen, Kapitel und Horror-Modus; Wechsel der vier Jahreszeiten und der Szene lässt nichts zurück; kein neuer Halm auf Ebene 1.
- **Vorhandene:** `bergtal_morgen`, `boden_streu`, `grafik_natur`, `hospiz`, `hospiz_spiel`, `maggie_spiel`, `maggie_zaun`, `erkunden_*`, `frei_erkunden`, `person_tempo`, `bergkarte`, `k6_welt`, `kit_figur`, `kit_k1`, `kit_k3`, `kit_k7`, `wildcamp_test.py`, `hospiz_test.py`. `boden_streu_test` prüft Büschel und Blumen und muss ohne Anpassung grün bleiben.
- **Bilder:** Hütte, See, Pass mit Hospiz, Moor, Gipfel; je Sommer und Winter, zwei davon in allen vier Jahreszeiten; dazu ein Bild der Kopfkamera mit und ohne Stil.
- **Bildrate:** bei «mittel» und «hoch». Eine zweite Umgebung kann bei «hoch» (SDFGI) Speicher und Zeit kosten, das ist **ungeprüft**.

## 7. Probleme und Vorschläge
| Problem | Vorschlag |
|---|---|
| **MoveEye sieht das neue Licht** | eigene Umgebung nur für das Fenster, `main.env` nie ändern |
| **Fenster und MoveEye-Bild sehen verschieden aus** | nur leicht verschieben; eine echte Kamera zeigt auch nicht dieselben Farben wie das Auge |
| **Zweite Umgebung bremst bei «hoch»** | zuerst messen; ist es langsamer: bei «hoch» weglassen, dort ist das Bild schon reich |
| **Andere Ansichten kopieren die Umgebung** (`fotomodus.gd`, `padview.gd`, `devtool_extra.gd`) | je einmal öffnen und schliessen, danach muss alles wie vorher sein |
| **Winter wird gelb oder überstrahlt** | keine Wärme, Belichtung nicht erhöhen, Bild mit Schnee als Pflicht |
| **`bergtal.gd` ändern löst viele Tests aus** | gebündelt mit den Kapiteln veröffentlichen, nicht einzeln |

## 8. Entscheidet der Besitzer am Bild
1. Reicht das Licht im Fenster, oder soll auch die Sonne wärmer werden (dann sieht MoveEye es mit)?
2. Sollen die zusätzlichen Blumen nur im Fenster stehen? Vorschlag: ja.
