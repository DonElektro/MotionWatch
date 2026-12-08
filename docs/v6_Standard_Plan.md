# Gehäuse v6 wird der Standard – Plan (VORBEREITET, nicht veröffentlicht)

Auftrag des Besitzers 07.12.2026. Zweig `real-v6standard` (Arbeitszweig `mw-v6standard`, von `origin/main` 97c63b06,
dazu `origin/real-v6-luefter` eingemischt). Nichts ist signiert oder veröffentlicht, keine Nummer festgehalten
(`bau_pruefen.py --festhalten` **nicht** gelaufen), die veröffentlichten Dateien (`webcam_bewegung_*`, `moveeye_daten_*`)
sind wie auf main.

**Grundidee: eine Weiche in den Daten, kein Umbau.** Ob v6 oder 5.4 der Standard ist, steht an genau einer Stelle:
`hardware/gehaeuse/bau.json` → Block `gehaeuse_standard` (id `v6`) + `version` 6.x. MoveEye, Simulator, Bausatz, Prüfungen
und Tests lesen das. Ohne den Block (und mit `version` 5.x) ist alles wieder wie vorher – der Rückweg ist eine Datenänderung.

---

## 1. Was umgestellt ist

### Daten (Gehäuse-Spur)
| Datei | Änderung |
|---|---|
| `hardware/gehaeuse/bau.json` | `version` **6.0.0** (vorbereitet, nicht festgehalten), neu `version_v5` 5.4.1, neuer Block `gehaeuse_standard` (id v6, `daten` → `simulator3d/inhalte/gehaeuse/v6_beta.json`, `quelle` → `Quellcode/v6/`, Namen «v6 (Standard)», `aeltere`: id v5, 5.4.1, Name «5.4 (ältere Version)» + Hinweis – alles 5 Sprachen). Variante v5.3 heisst «v5.3 / 5.4 (ältere Version)», Hinweis v5.3 nachgezogen (5 Sprachen). `variante_standard` bleibt v53 (gilt nur noch innerhalb von 5.x). **5.x-Geometrie unverändert.** |
| `hardware/gehaeuse/Quellcode/v6/` | v6-Quelle von `geh-v6-entwurf` @3aa69f5e (Runde 12, Lüfterhalter) übernommen: `v6_entwurf.py`, `v6_druck.py`, `v6_lampe10.py`, `v6_luefter12.py`, `check6.py`, `gabel_konzepte.py` (nur Python, keine STL / Bilder – die Druckdaten bleiben EIN ZIP). |
| `simulator3d/inhalte/gehaeuse/v6_beta.json` | Daten Runde 12 / `geh6-beta-5` (aus `real-v6-luefter`); Titel «Gehäuse v6 (Standard)», Hinweis ohne «BETA» (noch nicht gedruckt, Probestück, Lochbild LED-Sterne GESCHÄTZT, Lüfter-Löcher nachmessen, 5.4 bleibt wählbar), «Elektronik wie 5.3 / 5.4» – 5 Sprachen. |
| `hardware/gehaeuse/LIESMICH.md` | Kopf: v6 ist Standard (Wo steht was), alles darunter = ältere Version 5.x. |
| `simulator3d/inhalte/gehaeuse/modelle.json`, `hardware/gehaeuse/Modelle/gehaeuse_transport.json` | nur Prüfsumme der Quelle neu gestempelt; die glb (5.x, Lite, Transport) sind Byte für Byte gleich, `modelle.json` trägt die 5.x-Nummer (`version_v5`). |

### MoveEye (braucht ein MoveEye-Release)
| Teil | Änderung |
|---|---|
| 639v / 639vb (erzeugt) | `gehaeuse_bauen.py --texte`: neue Schlüssel `version_v5`, `gehaeuse_standard` in GEH_BAU. |
| 639vd (erzeugt) | `gehaeuse_v6_beta.py --daten` aus der neuen v6_beta.json (Pin `geh6-beta-5`, 19 048 404 Bytes). |
| 639wd | `geh6_std()`: v6 ab Werk, wenn bau.json es sagt; eine gemerkte Wahl des Browsers (`mwbau-geh`) gilt weiter. Auswahl «v6 (Standard) · 5.4 (ältere Version)» (v6 vorne), Überschriften ohne «Beta», Kopf «6.0.0 · noch nicht gedruckt», Absatz in der Anleitung (5 Sprachen, `_HELP6_STD`). Selbsttest: Nummer 6.x ⇔ Standard v6, ältere Version 5.4 mit Namen in 5 Sprachen. Ohne den Block: Verhalten wie bisher (beide Textsätze bleiben). |
| 639w | 5.x zeigt seine eigene Nummer (`version_v5`) im Kopf und in der CSV; Meldung im Selbsttest angepasst. |

### Simulator (braucht ein Sim-Release – eigener Commit, kann zurückgestellt werden)
| Datei | Änderung |
|---|---|
| `werkstatt_v6.gd` | `std()` liest `werkstatt_daten.gd` BAU «gehaeuse_standard»: Auswahl «v6 (Standard) · 5.4 (ältere Version)», Überschriften ohne «Beta». |
| `werkstatt.gd` | `_v6_ab_werk()`: ohne eigene Wahl gilt der Standard. «Mein Bau» merkt eine eigene Wahl (`geh_gewaehlt`) – die alte Datei schrieb bei jedem Speichern «v5», darum zählt das alte «v5» ohne `geh_gewaehlt` nicht. Titel «Bauen – Gehäuse v6». |
| `werkstatt_daten.gd`, `i18n/texte.json` | erzeugt (`gehaeuse_bauen.py --texte`) + 8 neue Texte mit fr / it / rm / en. |

### Werkzeuge, Prüfungen, Tests
| Datei | Änderung |
|---|---|
| `werkzeuge/gehaeuse_bauen.py` | `BAU_KEYS` + `version_v5`, `gehaeuse_standard`; `modelle.json` mit der 5.x-Nummer. |
| `werkzeuge/gehaeuse_v6_beta.py` | Texte (Kopf von 639vd, Release-Befehl); Prüfung unverändert (Tag `geh6-beta-N`). `--modell` findet die Quelle jetzt im Repository (Standard `--quelle`). |
| `werkzeuge/bau_pruefen.py` | Teil 4: ist v6 Standard, zählt `Quellcode/v6/*.py` zum festgehaltenen Stand (meldet sie bis zum Festhalten als «neu» – **6 Warnungen, gewollt**), v6-Daten / Modell / 639vd stimmen, Nummer 6.x ⇔ Standard v6, `version_v5` = `aeltere.version`. |
| `werkzeuge/bausatz.py` | ist v6 Standard: `2_MoveEye_v6_Druck_X.Y.Z/` = Inhalt des geprüften Druck-ZIP (SHA-256 gegen den Pin), 5.4 nach `5_Aeltere_Version_v5-3_Druck_X.Y.Z/`, Kapitel «Gehäuse v6 (Standard)» vorne in der Anleitung (Hinweis, Nachmessen, Druckteile, Platten, Einkauf, Montage – 5 Sprachen), Drucken / Montage 5.4 als «ältere Version», Bestellliste `MoveEye_Bestellliste_v6_Gehaeuse_X.Y.Z.csv`, LIESMICH.txt. Bildunterschrift: die 3D-Bilder zeigen noch 5.4. |
| `werkzeuge/werkstatt_v6_test.py` | beide Fälle: v6 ab Werk, v6 vorne, 5.4 wählbar + gemerkt nach Neuladen, Kopf-Nummern, 5 Sprachen; 5.x-Geometrie-Vergleich ohne Texte; Lampen-Schritt dynamisch (Runde 12: Schritt 8). |
| `werkzeuge/werkstatt_v6_test.gd`, `bauen_test.gd`, `werkstatt_solo_test.gd` | ab Werk nach Standard; alte «Mein Bau»-Datei; bauen_test prüft 5.x ausdrücklich; Pan-Schritt dynamisch (Runde 12: 12). |
| `werkzeuge/ci_tests.txt` | Beschreibung des v6-Tests. |

**Fehler aus `real-v6-luefter` mitbehoben:** Runde 12 schiebt die Montage-Schritte um eins (Lüfter = 6) – `werkstatt_v6_test.py`
(Schritt 7 «Lampen») und `werkstatt_solo_test.gd` (Schritt 11 «Pan-Servo») wären dort rot gewesen.

### Tests (lokal, in einer Kopie mit gebauter Datei – die echte Datei im Zweig bleibt wie auf main)
| Test | Ergebnis |
|---|---|
| `bauen.py` (Kopie) | baut; Hauptdatei 3.82 MiB, 183 KiB Luft bis zur Warnung |
| Selbsttest `--self-test .` (Kopie) | 194 ✓, 1 ✗ = Signatur 4.47.2 (erwartet: Datei neu gebaut, nicht signiert) |
| `werkstatt_v6_test.py` mit Browser (Handy + PC, 5 Sprachen) | OK |
| `werkstatt_solo_test.py` mit Browser | OK |
| Godot 4.3: `werkstatt_v6_test.gd`, `bauen_test.gd`, `werkstatt_solo_test.gd`, Parse-Check («Schnittstelle: OK») | OK |
| `bausatz.py --sprachen de,fr,it,rm,en --unsigniert` | Paket 82 MB, PDF in 5 Sprachen, v6-Ordner 55 Dateien, PDF angesehen |
| `gehaeuse_bauen.py --pruefen`, `gehaeuse_v6_beta.py --pruefen`, `sim_texte.py --pruefen`, `ci_lauf.py --pruefen` | OK |
| `bau_pruefen.py` | Exit 0, 6 Warnungen «Gehäuse-Quelle v6/…: neu» (bis zum Festhalten, gewollt) |
| `versionen.py --pruefen` | ok, Warnungen «MoveEye / Simulator geändert, Nummer nicht erhöht» (gewollt) |
| `bauen.py --pruefen` im Zweig | **rot, gewollt**: quelle/ ist weiter als die veröffentlichte 4.47.2 – erst das MoveEye-Release baut die Datei |

---

## 2. Entscheide des Besitzers (08.12.2026: F1 A, F2 A, F3 6.0.0, F4 A – Sim-Nummer setzt der Koordinator, F5 A, F6 A, F7 B, F8 Fragebogen, F9 Folgeauftrag, F10 bleibt)

**F1 – Was passiert mit v5 in der Werkstatt?**
- **A (vorbereitet, Empfehlung):** Weiche bleibt; v6 vorne «v6 (Standard)», daneben «5.4 (ältere Version)» – alles von 5.4 (3D, Teile, Drucken, Montage, Varianten v5.1/5.2/5.3) bleibt ein Tippen entfernt.
- B: 5.4 nur noch im Bausatz und im Repository, Weiche weg (= Entfernen, nur mit ausdrücklicher Zustimmung).
- C: 5.4 hinter «Ältere Versionen» im Entwickler-Bereich (Einfach/Experte), sonst unsichtbar.

**F2 – Beta-Weiche 639vd / 639wd behalten oder umbenennen?** (betrifft auch `v6_beta.json`, `werkstatt_v6.gd`, `/build/v6beta*`, `/api/v6beta`, `geh6-beta-N`, `gehaeuse_v6_beta.glb`)
- **A (vorbereitet, Empfehlung):** interne Namen bleiben (wie die Regel «interne Namen bleiben» bei MoveEye), nur sichtbare Texte geändert. Kein Risiko für Adressen, Cache, Pins, Tests.
- B: jetzt umbenennen (`v6.json`, `639vd_daten_v6`, `/build/v6.zip` mit Umleitung der alten Adressen) – grösserer Umbau, viele Tests.
- C: Umbenennen beim Zusammenführen der Spuren (zusammen mit «eine Nummer für alles»).

**F3 – Gehäuse-Nummer?**
- **A (vorbereitet, Empfehlung):** 6.0.0 (passt zu «v6», die Beta-Texte sagten schon «Freigabe kommt als Gehäuse 6.0.0»).
- B: 5.5.0 (v6 Standard, aber «6» erst nach dem ersten Probedruck).
- C: Standard erst nach dem Probedruck umstellen (Zweig liegen lassen).

**F4 – Simulator gleich mitziehen?**
- **A (vorbereitet als eigener Commit, Empfehlung):** ja, im selben Durchgang ein Sim-Release – sonst zeigt MoveEye v6, der Simulator 5.4 (Regel «Gleiches Aussehen MoveEye ↔ Simulator»).
- B: Sim später; bis dahin Abweichung (wird gemeldet).

**F5 – Wort «Beta» und Hinweis?**
- **A (vorbereitet, Empfehlung):** «Beta» weg, Hinweis bleibt (noch nicht gedruckt, Probestück, nachmessen), Etikett «noch nicht gedruckt» im Kopf.
- B: «Beta» bleibt bis zum Probedruck (dann ist v6 «Standard (Beta)»).
- C: Hinweis ganz weg.

**F6 – Wo liegen die Druckdaten v6?**
- **A (vorbereitet, Empfehlung):** wie jetzt: Vorabversion `geh6-beta-5` (gepinnt in MoveEye / Sim) – der Bausatz `geh-6.0.0` (latest) enthält denselben Inhalt.
- B: eigener Tag (z. B. `geh6-6.0.0` oder Assets am Release `geh-6.0.0`) – dann Pin-Regel (`TAG_RE`, Selbsttest 639wd, Workflow «Gehäuse Beta») anpassen.

**F7 – Wer früher «5.4» angetippt hat …** → **entschieden 08.12.2026: B, umgesetzt**
- A: bleibt auf 5.4.
- **B (umgesetzt):** einmalig alle auf v6, danach darf man wieder 5.4 wählen und es bleibt. MoveEye: Browser-Merker
  `mwbau-geh-v6std`; Simulator: «Mein Bau» `geh_v6std` (die frühere Zwischenlösung `geh_gewaehlt` ist ersetzt).

**F8 – Bestelllisten der Pakete (Basis / Komplett / Autark)**
- A (vorbereitet): v6-Gehäuseteile als eigene CSV zusätzlich; die Pakete enthalten weiter Teile, die nur 5.4 braucht (z. B. LED-Module Ø 18,8, deren MOSFET-/Vorwiderstands-Zeilen, Licht-Gruppe «an der Gabel»).
- **B (Empfehlung, nächster Schritt):** in `v6_beta.json` pro Einkauf «ersetzt» die bau.json-Einträge nennen, die bei v6 wegfallen; dann rechnen Pakete, Bausatz und «Bauen» die v6-Liste richtig. Braucht eine Klärung pro Teil (Fragebogen).

**F8 – umgesetzt (Besitzer 08.12.2026 11:40):** `v6_beta.json` «einkauf» neu: Hohlstecker-Einbaubuchse 5,5/2,1, 3 × Taster 12 mm
(Ein/Aus, Schutz, Reserve), RGB-Lade-LED, Vorwiderstand der Sterne (Platzhalter «Wert nach Stern-Datenblatt»), Lautsprecher
«Runder Lautsprecher Ø 40 mm, 4 Ω, 3 W (z. B. XLY)» (08.12.2026; vorher Visaton-Rechteck, passte nicht in den Ring), ASA / TPU und Lüfter «wenn nicht vorhanden». «einkauf_ohne»
nennt die Zeilen der Grundliste, die bei v6 nicht bestellt werden (ledw, ledir, res, cooler, gx16, chled, cled, psw, taster, mpu,
bme, relay, m12, sdext, irled5, insert, tripodscrew, ductfoam, schrauben, spk). Bausatz: Pakete für v6 unter dem gewohnten
Namen, 5.4 als `*_5-4_*.csv`; die 5.4-Liste (bau.json) ist unverändert. **Erledigt 08.12.2026:** runder Lautsprecher Ø 40 mm statt Visaton-Rechteck (passte nicht in den Ring); «Netzteil 12 V mit GX16-Stecker» und «Solar-Regler … GX16» in der Grundliste nennen für v6 noch GX16.

**F9 – Bilder von v6 im Bausatz, Offline-Werkstatt, Szene**
- **A (Empfehlung, Folgeauftrag):** Titel- und Explosionsbild im Bausatz-PDF aus `gehaeuse_v6_beta.glb` rendern; die Offline-Datei `MoveEye_Werkstatt.html` (Release-Asset) bekommt v6 (heute fehlt v6 dort ganz); Szene «Echtes Gehäuse am Gerät» im Simulator mit v6.
- B (vorbereitet): so lassen – Bildunterschrift «Bild: älteres Gehäuse 5.4».

**F10 – CLAUDE.md**: Abschnitt «Gehäuse v5.x» der drei Spuren auf «Gehäuse v6.x (bau.json version; 5.4 = ältere Version)» ändern? (Datei des Besitzers – nicht angefasst.)

**F11 – Wer löst den Rest?** (Release, F8, F9) – Empfehlung: Claude hier (mehrere Spuren, Signatur, Reihenfolge).

---

## 3. Release-Reihenfolge (für später)

Vorher: F1–F7 entschieden, Zweig auf main nachgezogen (`git merge origin/main`), auf dem HP oder im CI grün.
**Achtung:** jeder Push auf main, der `hardware/gehaeuse/**` ändert, startet den Workflow «Bausatz»; mit `version` 6.0.0
legt er sofort den Release `geh-6.0.0` (latest) an – mit der **neusten signierten MoveEye im selben Stand**. Darum
gehen Daten und das signierte MoveEye-Release in **einem** Push auf main (oder `version` bis Schritt 4 auf 5.4.1 lassen).
Ebenso startet eine Änderung von `hardware/gehaeuse_v6_beta/erwartet.json` auf main den Workflow «Gehäuse Beta».

1. **Druckdaten `geh6-beta-5`** (aus `real-v6-luefter`, steckt in diesem Zweig): `erwartet.json` + ZIP + glb auf main →
   Workflow «Gehäuse Beta» legt die Vorabversion an (nie latest). **Muss vor** dem MoveEye-Release da sein, sonst findet
   MoveEye das gepinnte ZIP / Modell nicht. Prüfen: `gehaeuse_v6_beta.py --zip <geholtes ZIP>`.
   (Ein MoveEye-Release ist dafür nötig, weil der Pin in der signierten Hauptdatei steht – sonst bleibt `geh6-beta-4`.)
2. **📷 MoveEye** (neue Funktion → zweite Zahl +1, z. B. 4.48.0): `bauen.py --version X.Y.Z --neue-version "Gehäuse v6 ist der Standard, 5.4 bleibt als ältere Version"`,
   `versionen.py --pruefen`, `bauen.py --signieren …`, Selbsttest mit Signatur, Rauchtest. Im selben Push:
   `bau_pruefen.py --festhalten` (nach Freigabe) – dann baut «Bausatz» `geh-6.0.0` gleich mit dieser MoveEye.
3. **🎮 Simulator** (Anhang-Weg, nächste Sim-Nummer): `main.gd` VERSION, `NEU IN X.Y.Z` («Bauen: v6 ist der Standard»),
   `UEBERGABE.md`, `versionen.py --neu-data`, Workflow «Sim-Pakete», `sim_anhang.py holen`, `--anhang-json`,
   `bauen.py --nur-signieren`. `MW_MIN` / `SIM_MIN` müssen nicht steigen (Schnittstelle unverändert).
   Bis dahin zeigt der Simulator 5.4 als Standard (F4).
4. **🧩 Gehäuse 6.0.0**: entsteht mit Schritt 2 (Workflow «Bausatz», Release `geh-6.0.0`, `releases/latest/download/MoveEye_Bausatz.zip`
   zeigt dann auf v6). Danach prüfen: Paket enthält `2_MoveEye_v6_Druck_…` (55 Dateien) und `5_Aeltere_Version_v5-3_Druck_…`,
   PDF Kapitel «Gehäuse v6 (Standard)», Bestellliste v6. Hinweis: `MoveEye_Werkstatt.html` hat noch kein v6 (F9).
5. Aufräumen: Zweige `geh-v6-luefter`, `real-v6-luefter`, `real-v6standard` nach dem Merge; F8 / F9 als nächste Aufträge.

**Rückweg** (falls nötig): in `bau.json` den Block `gehaeuse_standard` entfernen und `version` wieder 5.x – MoveEye, Simulator,
Bausatz und Tests verhalten sich dann wie vor diesem Umbau (beide Fälle sind getestet).

---

## Nachtrag 08.12.2026 (Besitzer, Fragebogen 18:05): nur noch v6, eine vollständige Einkaufsliste

- `bau.json` «gehaeuse_standard.aeltere.angeboten» = false: MoveEye «Bauen» ohne Auswahl 5.4 / v6 (`geh6_nur()`, 639wd), Simulator
  ebenso (`werkstatt_v6.gd nur()`), eine gemerkte Wahl 5.4 wird v6. Bausatz ohne `5_Aeltere_Version_…`, ohne `*_5-4_*.csv`, ohne
  Drucken / Montage / Anhang und Bilder von 5.4 in der Anleitung, ohne Offline-Werkstatt (sie kennt nur 5.4, F9). Die 5.4-Dateien
  bleiben im Repository.
- Einkauf v6 = EINE Liste je Paket (Basis / Komplett / Autark) mit Gesamtpreis: Grundliste des Pakets ohne «einkauf_ohne» + die
  v6-Zeilen (`ersetzt`: nur in den Paketen des ersetzten Eintrags). Dieselbe Rechnung in MoveEye (`geh6_pakete`), Simulator
  (`pakete()`) und Bausatz (`paket_zeilen`); `werkstatt_v6_test.py` vergleicht MoveEye und Bausatz. Texte der Pakete für v6:
  v6_beta.json «pakete_text». Lautsprecher: «Runder Lautsprecher Ø 40 mm, 4 Ω, 3 W (z. B. XLY)» (wie real-chatlayout).
