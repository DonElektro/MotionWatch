# Bauplan: Landschaft von Kapitel 1 und 3 im Stil von Kapitel 7

Stand 23.12.2026, Karten-Chat. **Nur gelesen und geplant, nichts gebaut, kein Godot-Lauf.** Grundlage: `wip-land-probe` 819078c.
Gebaut wird erst nach dem Startsignal des Haupt-Chats. Schwesterpläne: `PLAN_K2_K4_K5.md`, `PLAN_BERGTAL.md`.

## 1. Kurz
| Kapitel | Ort | Wetter, Zeit | Was sich ändert | Aufwand |
|---|---|---|---|---|
| 1 | Hütte Alp Tschuggen (`HUT`, 60 / 0) | Regen 15:30, bewölkt 17:00, klar 19:36 und 20:18, Morgen 9:00 | Wiese um die Hütte, satteres Grün, Licht nur bei klarem Wetter | 60 bis 90 Min. |
| 3 | Südufer Gumpisee (`LAKE1`) | klar, 10:12 bis 19:42 | dichteres Ufer, Fels am Seeblock, warmes Licht | 60 bis 90 Min. |

Beide Kapitel spielen in der **gemeinsamen Karte** (`bergtal.gd`). Alles Neue hängt an einem Zusatz, der mit dem Kapitel kommt und geht.
2 Assistenten gleichzeitig, danach 30 bis 60 Min. zusammenführen und Bilder. Unsicherheit **mittel**.

## 2. Was ich im Code gefunden habe
1. **Warum die Wiese an der Hütte kahl ist:** `bergtal.gd` `_vegetation()` hält um `HUT` einen Kreis von **30 m** frei (`_busy_pts`). `boden_nah.gd` setzt dort weder Gras noch Blumen. Weiter draussen steht das Gras schon (3,6 Büschel je m² bei «mittel»).
2. **Die Höhe ist kein Problem:** Die Trick-Tieferlegung aus Kapitel 6 (`StilWiese.boden()`, 430 m) braucht es nicht. Der Boden malt erst ab etwa 300 m steinige Alp, die Hütte liegt bei etwa 150 m, der See bei etwa 70 m.
3. **`StilLicht.setzen()` kennt kein Wetter.** Es setzt die Sonne fest auf 1.5, auch bei Regen. In Kapitel 1 wäre die **Regenstimmung weg**. Darum nur bei `weather == "clear"`.
4. **Licht gilt auch drinnen.** Umgebung 1.12 statt höchstens 0.75 macht die dunkle Stube und den Dachboden hell. Dort leben Laterne, Ofen und Stirnlampe (`nur_lampe`) vom Dunkel.
5. **Kapitel 1 hat eine eigene Mondnacht** in `kit_abenteuer._licht()`. Bleibt unverändert.
6. **Name wichtig:** `kit_abenteuer.gd` lädt `kit_k<N>.gd` automatisch als Kapitel-Modul und ruft darin viele Funktionen auf (`tick`, `ziel`, `film` …). Ein `kit_k1.gd` nur für die Optik würde das Kapitel stören. `k1_optik.gd` ist richtig.
7. **Seeblock:** Zeichen, Riss und Kiste liegen über die Formel `_flaeche()` auf dem Ellipsoid. Neue Form hiesse schwebende Zeichen. Also **nur das Material** tauschen.
8. **Schilf gibt es schon** (`reeds` in `bib_objekte.gd`), ebenso Steine (`boden_streu.gd`). Es braucht keine neuen Netze.
9. Nach dem Kapitel lädt `stop()` die Szene neu. Trotzdem räumt der Zusatz selbst auf (Szenen-Sprung, Abbruch).

## 3. Bauweise
**Einhängen** in `kit_abenteuer.gd`, an drei Stellen: nach dem Kapitel-Modul `res://scripts/k%d_optik.gd` laden, wenn vorhanden; nach `_licht()` `optik.licht()`; beim Beenden `optik.aufraeumen()`.
**Diese Datei gehört H3 aus `PLAN_K2_K4_K5.md`.** Er baut die drei Stellen gleich mit ein, die Assistenten hier fassen sie nicht an.

**Schnittstelle:** `_init(kit)`, `bauen()`, `licht()`, `aufraeumen()`. Nichts tun bei Lite, Web, «einfach» oder `MW_STIL=alt`.

### Kapitel 1, `scripts/k1_optik.gd`
- **Wiese:** Ring von der Hauswand bis 32 m, Netze und Shader aus `boden_nah.gd` (`tuft_mesh`, `halme_nah.gdshader`), Felder von 12 m mit Sichtweite. Etwa 3000 m², also rund 10 000 Büschel, dazu Blumen in Flecken. Höhe wie `boden_nah._h()`, sonst schweben die Halme.
- **Frei bleiben:** Hütte mit 0,6 m Rand, Vorplatz und Tür, Wege (`_near_way`), Holzstapel und **Kartenecke** (s 0.5, q 5.6), Trog, Stall, Bank, 4 m um MoveEye (`LAGER`).
- **Boden:** `grass_tint` satter, auf `bt._gm`, auf den Kopien in `m.ground_mats` und auf dem Material von `boden_nah`. Alte Werte merken und zurückgeben.
- **Licht:** nur `clear`, nur Tag, nur wenn die Kamera draussen ist. Unter Dach alles wie heute, Übergang in etwa 1,5 s wie `_amb` in Kapitel 7. Regen und bewölkt: nichts.

### Kapitel 3, `scripts/k3_optik.gd`
- **Ufer:** Schilf in Gruppen, Büschel und Steine, nur ausserhalb des Parcours.
- **Frei bleiben:** Duftspur, Trittsteine, Blöcke, Strand mit den drei Stämmen, Feuer, Lias Zelt, Floss-Strecke mit Bojen und 14 m um den Seeblock (dort sind die See-Hindernisse ausgeschaltet).
- **Fels:** Seeblock und Buckel mit `StilFels.faerben()` und `StilFels.material(m, TON_KALK, 0.4)`. Der Zusatz läuft **nach** `kit_k3.bauen()` und tauscht nur das Material, `kit_k3.gd` bleibt unberührt.
- **Trittsteine und Blöcke** kommen aus `kit_parcours.gd` (H2 im anderen Plan). `stil_an()` muss dafür auch Kapitel 3 einschliessen.
- **See:** `landschaft.lake_material` ist schon neu, bleibt.
- **Licht:** `StilLicht` mit eigenen Werten: Sonne 1.45, Umgebung 1.05, Belichtung 1.0. Der Feuerabend 19:42 bekommt den goldenen Teil, den Feuerschein am Bild prüfen.

## 4. Pakete
| | Dateien | Braucht zuerst |
|---|---|---|
| **H4** Kapitel 1 | `scripts/k1_optik.gd`, `werkzeuge/k1_optik_test.gd` | Einhängen durch H3 |
| **H5** Kapitel 3 | `scripts/k3_optik.gd`, `werkzeuge/k3_optik_test.gd` | Einhängen durch H3, `stil_an()` von H1 |

Beide lesen `stil_*.gd`, `boden_nah.gd` und `boden_streu.gd` nur. Niemand ändert `bergtal.gd`.

## 5. Prüfen
- **Neue Tests, je Kapitel:** Bodenhöhe an 200 Punkten gleich, gleiche Hindernisse und Decks, kein Büschel in den freien Zonen; nach `aufraeumen()` sind `grass_tint`, `ground_mats` und Licht wie vorher; bei Lite, «einfach» und `MW_STIL=alt` ist nichts da; Kapitel 1 bei Regen: Sonne und Umgebung gleich wie ohne Zusatz.
- **Vorhandene:** `kit_k1`, `kit_k3`, `kit_figur`, `kit_weg`, `kit_punkt`, `kit_sicht`, `kit_spielpruefung`, `kit_maggie_frei`, `kit_rollen`, `kit_kette`, `kit_stand`, `boden_streu`, `grossvater_web`. `betroffen.py` nennt nicht alle (siehe anderer Plan), darum von Hand.
- **Bilder:** `kit_land_bilder.gd` hat für Kapitel 1 nur den Morgen (9:42). Zusätzlich nötig: Ankunft im Regen, Stube, Dachboden mit Stirnlampe, Abend. Für Kapitel 3 zusätzlich Seeblock mit Zeichen und Feuerabend.
- **Bildrate:** nicht schlechter als `MW_STIL=alt` auf dem HP bei «mittel».

## 6. Probleme und Vorschläge
| Problem | Vorschlag |
|---|---|
| **Hohes Gras verdeckt Funde** (Kartenecke, Stämme) | 1,5 m um jeden Fund frei, kurze Büschel bis 4 m |
| **Gras wächst durch Boden oder Wand der Hütte** | Grundriss mit Rand ausschneiden, Bild von innen als Pflicht |
| **Harte Kante** zwischen neuem Ring und altem Gras bei 30 m | die letzten 6 m ausdünnen und mit `boden_nah` überlappen |
| **Licht springt** beim Gang durch die Tür | weicher Übergang, kein Schalter |
| **`kit_abenteuer.gd` wird von zwei Plänen gebraucht** | nur H3 ändert sie |
| **Zeichen am Seeblock schlechter lesbar** auf Relief-Fels | Bild der drei Zeichen prüfen, sonst Moos und Relief dort zurücknehmen |

**Einfachste Lösung, falls es schnell gehen soll:** nur die Wiese in Kapitel 1 und das Ufer in Kapitel 3, ohne Licht. Das ist etwa die halbe Arbeit und das kleinste Risiko.
