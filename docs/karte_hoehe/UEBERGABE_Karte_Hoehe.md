# Übergabe: Karte – neue Ansicht «Höhe» mit farbigen Höhenlinien (23.12.2026, 10:25)

Von: MoveEye-Haupt-Chat. An: eigener Chat nur für die Karte. Auftraggeber: Elektro (der Besitzer).
Zweig: `wip-karte-hoehe` im Repo DonElektro/MotionWatch. Basis: `wip-525` (MoveEye 5.25.0 mit neuem Aussehen der Unterseiten, noch nicht veröffentlicht).

## 0. ZUERST DIE REGELN LESEN – vorher nichts bauen (Auftrag des Besitzers, 10:22)
Bevor irgendetwas anderes passiert, vollständig und in dieser Reihenfolge lesen:
1. `Kurzregeln.md` und `CLAUDE_intern.md` auf der privaten Seite «MoveEye Interna» (Link im Starttext)
2. `CLAUDE.md` im Repo
3. `docs/regeln/Software.md`, `Versionierung.md`, `Release.md`, `Testen_CI.md`, `Eingang_Auftraege.md`
4. diese Übergabe
5. `docs/karte_hoehe/SKIZZE.html` im Browser öffnen und durchklicken
Danach dem Besitzer in höchstens fünf Zeilen bestätigen, was gelesen ist und was als Erstes gemacht wird. **Erst nach seiner Antwort anfangen.**

Besonders wichtig: zuerst melden, dann machen · kurz schreiben, fürs Handy · gebaut wird nur nach dem Codewort (für diesen Umfang
liegt es vor, 10:21) · Abweichungen vorher melden · nur Fertiges zeigen, vorher selbst am Bild geprüft · keine Systemmeldungen ·
jede Sachantwort endet mit der Ampel.

## 1. Entscheide des Besitzers (Fragebogen 10:19, Skizze und Codewort 10:21)
Wunsch (10:15): eine zusätzliche Ansicht, in der er «die Höhenlinie farbig sehe», sodass er «gleich an der Farbe quasi die Höhe ablesen kann».

| Teil | Entscheid |
|---|---|
| Darstellung | neue Karte «Höhe», darin umschaltbar **Linien** (farbige Höhenlinien) und **Fläche** (eingefärbtes Gelände, dunkle Linien) |
| Farben | feste Skala: gleiche Farbe = gleiche Höhe in der ganzen Schweiz; Farbskala unten auf der Karte |
| Antippen | zeigt die genaue Höhe samt Farbe oben links |
| Schutzgebiete | in «Höhe» graue, gestrichelte Umrisse; Antippen zeigt weiter die Regeln. In Standard / Topo farbig wie heute |
| Karten | Schweiz UND Bergtal (Bergtal mit eigener Skala) |
| Bedienung | EIN Ebenen-Knopf oben links: Karte (Standard, Topo, Höhe, swisstopo), Linien / Fläche, 2D / 3D. Ersetzt die heutigen Umschalter auf der Karte |
| Setzen | die Leiste «📌 Setzen» liegt neu unter der Karte statt darauf |
| Merken | letzte Wahl pro Gerät |
| Version | 5.26.0, veröffentlicht der Haupt-Chat |
| **Aufteilung (10:26)** | **Dieser Chat macht nur die Karte selbst. Die Bedienung (Ebenen-Knopf, Umschalter, «Setzen») baut der Haupt-Chat** |

Die Skizze ist die Vorlage. Die Landschaft darin ist erfunden, Farben und Stützwerte (C, R) gelten als Vorschlag und dürfen für die
Lesbarkeit leicht angepasst werden. «swisstopo» erscheint nur, wenn das Paket geladen ist (wie heute).

### Wer macht was
| Teil | Wer |
|---|---|
| Farbige Linien, Fläche, Farbskala auf der Karte, Höhe beim Antippen, graue Schutzgebiete, Bergtal, 3D dazu | **dieser Chat** |
| Ebenen-Knopf mit Kartenwahl, «Linien / Fläche», «2D / 3D», Leiste «Setzen» unter der Karte | **Haupt-Chat** (Zweig `wip-526-kartenmenue`) – hier NICHT bauen |

**Schnittstelle, damit beides zusammenpasst (bitte genau so, Änderungen vorher über FRAGEN.md):**
- Kartenwahl: `K.pref()` / `K.setPref(v)` kennt neu den Wert `"hoehe"` (Speicher `mw-kq-style`, wie bisher).
- Darstellung: `K.hoeheArt()` liefert `"linien"` oder `"flaeche"`, `K.setHoeheArt(v)` schaltet um und merkt es (Speicher `mw-kq-hoehe`, ab Werk `linien`).
- Verfügbar: `K.hoeheDa()` = true, wenn die Ansicht möglich ist (Topo-Paket da, bzw. Bergtal).
- Nach jedem Wechsel ein Ereignis `document.dispatchEvent(new CustomEvent("kq-ansicht"))`, damit das Menü sich nachführt.
- Die Bergtal-Karte benutzt dieselben Namen.
Bis das Menü da ist, zum Testen diese Funktionen direkt aufrufen; keinen eigenen Knopf in die Seite bauen. Die Bilder für den Besitzer so aufnehmen.

## 2. Wie es heute ist (im Code gelesen, am Bild NICHT geprüft)
| Datei in `quelle/` | Inhalt |
|---|---|
| `639zzq_offline_karten.py` | Kern `K`: `pref / cur / file / styleOf / make / restyle / switchUI / paintSwitch / legend`, Speicher `mw-kq-style` (std, topo, swt), Seite `/karte` |
| `639zzzzzz_karte_ch_3d.py` | «2D / 3D» Schweiz (`mw-kq-3d`), Höhen-Kacheln |
| `639zzzzzt_bergtal_karte.py` | Bergtal-Karte, eigenes Paket mit Höhen und Linien |
| `639zzzzzw_wildcamp.py` | Schutzgebiete: `KAT` (Farben), `addLayers()`, Ebenen `wc-*-f` und `wc-*-l` |
| `639zzx_karten_touren.py` | Touren, Höhenabfrage, Profile |
| `639zzzzzzzzzzzzzva_web_unterseiten_bausteine.py` | gemeinsame Bausteine (u-seg, u-tile …) für das neue Aussehen |

- Höhenlinien: Quelle `topo`, Ebene `contour` mit `ele` (Meter), `lvl` (100 / 50 / 20 / 10), `gl` (Gletscher); Ebenen im Stil `topo_hk` und `topo_hk_label`.
- Relief: Quelle `relief` (raster-dem, terrarium).
- Eingebaut ist MapLibre GL JS 5.24.0; `color-relief` steckt in der Datei. Damit sollte «Fläche» ohne neues Datenpaket gehen (nicht ausprobiert).

## 3. Vorschlag für das Vorgehen
1. Die Stil-Dateien liegen in einem veröffentlichten Paket mit fester Prüfsumme (`karte-web-2.zip`): **nicht ändern**. «Höhe» in der Seite aus dem
   Topo-Stil ableiten (Kopie in `styleOf`): `line-color` von `topo_hk` als `interpolate` über `ele`, für «Fläche» eine Ebene `color-relief` unter den Linien.
2. Zuerst ein **Probestück** (Schweiz, Linien und Fläche, hell und dunkel) mit echten Kartendaten am Handy-Format zeigen, dann der Rest.
3. Antippen, Skala, Schutzgebiete, Bergtal, 3D, Vollbild (ohne die Bedienung, die macht der Haupt-Chat). Kleine Karten auf anderen Seiten (Standort, Aufnahmen) müssen weiter gehen.
4. Ohne Topo-Paket: «Höhe» nicht anbieten oder kurz sagen, was fehlt. Beim Host (Homepage) nur das Bergtal.
5. Texte in fünf Sprachen. Aussehen Apple UND Klassisch, hell und dunkel. Farben auch bei Farbsehschwäche unterscheidbar (Höhe zusätzlich als Zahl).

**Aufpassen:** Programmdatei nahe an 4 MiB (Warnung) · Tempo auf dem Handy bei «Fläche» plus 3D messen · Seen und Gletscher erkennbar lassen ·
Wanderwege (gelb, rot, blau) müssen sich in «Höhe» von den Höhenfarben abheben · Klicks dürfen Touren und Setzen nicht stören.

## 4. Umgebung und Tests
- Repo nur flach holen (volle Geschichte über 12 GB): `git clone --depth 60 --branch wip-karte-hoehe <Repo>`
- Bauen mit `werkzeuge/bauen.py`. Tests: `karten_test.py`, `karten_mehr_test.py`, `karte_3d_test.py`, `karte_vollbild_test.py`, `bergkarte_test.py`,
  `swisstopo_karte_test.py`, dazu die Tests zu Wildcamp und Touren (`grep -l /karte werkzeuge/*_test.py`). Neuer Test für «Höhe».
- `wip-*` löst kein CI aus. 5.25.0 kann sich noch ändern: vor der Rückgabe `origin/main` einmischen, sobald 5.25.0 veröffentlicht ist.

## 5. Grenzen
- **Nicht veröffentlichen**, kein `release.py`, keine Versionsnummer, main nicht anfassen; nur `wip-karte-hoehe` pushen.
- Signierschlüssel wird nicht gebraucht. Keine Passwörter, Schlüssel, privaten Namen oder Orte in Dateien, Bildern und Commits (Repo ist öffentlich).
  Vor jedem Commit `python3 werkzeuge/geheimnis_scan.py`.

## 6. Rückgabe an den Haupt-Chat
Datei `docs/karte_hoehe/RUECKGABE.md` im Zweig, erste Zeile immer `STATUS: IN ARBEIT`, `STATUS: WARTET AUF ELEKTRO` oder `STATUS: BEREIT ZUR ÜBERNAHME`.
Dazu: Commit, was gebaut und am Bild geprüft ist, was nicht, bekannte Fehler, Freigabe mit Uhrzeit, 3–4 Schritte «So testest du».
Der Haupt-Chat schaut die Datei regelmässig an und übernimmt bei «BEREIT». Technische Fragen als `docs/karte_hoehe/FRAGEN.md`, Antworten kommen in `ANTWORT.md`.
