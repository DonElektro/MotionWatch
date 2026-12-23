# Übergabe: Spielfigur – Gesicht, Haare, Kopfbedeckung, Auswahl (22.12.2026, 22:18)

Von: MoveEye-Haupt-Chat. An: eigener Chat nur für die Spielfigur.
Zweig: `wip-spielfigur` im Repo DonElektro/MotionWatch (Basis: main, Sim 3.123.0). Auftraggeber: Elektro (der Besitzer).

## 0. Zuerst: ALLE Regeln lesen (Auftrag des Besitzers, 22:16)
Bevor irgendetwas anderes passiert, vollständig lesen:
1. `Kurzregeln.md` und `CLAUDE_intern.md` (private Seite «MoveEye Interna», Link im Starttext; sonst als Anhang)
2. `CLAUDE.md` im Repo
3. `docs/regeln/Software.md`, `Versionierung.md`, `Release.md`, `Testen_CI.md`, `Eingang_Auftraege.md`
4. diese Übergabe
Danach dem Besitzer in höchstens fünf Zeilen bestätigen, was gelesen ist und was als Erstes gemacht wird. Erst dann anfangen.

Besonders wichtig: zuerst melden, dann machen · kurz schreiben, fürs Handy · gebaut wird nur nach dem Codewort · Abweichungen
vorher melden · nur Fertiges zeigen, vorher selbst am Bild geprüft · jede Sachantwort endet mit der Ampel.

## 1. Entscheide des Besitzers (Fragebogen 22:13, Codewort 22:15)
Wunsch (22:11, diktiert): «Ich wollte noch das Gesicht der Spielfigur verbessern dazu gehört die Kopfbedeckung und alles was dazugehört. Das Ganze
echt aussehen und die Auswahlmöglichkeiten zum verändern sollen etwas besser sein.»

| Teil | Entscheid |
|---|---|
| Umfang | «Gesicht lebendig und echter, Haare und Kopfbedeckung neu, Mehr Auswahl beim Gestalten, Eigene Figur in der Geschichte» |
| Gesicht | glänzende Augen, Blinzeln, Blick, natürlichere Haut, leichte Mimik, Mund bewegt sich beim Sprechen |
| Haare | feiner, mit Strähnen, passen sich der Kopfbedeckung an |
| Kopfbedeckung | «Wanderhut und Filzhut, Strickmütze und Stirnband, Cap und Kapuze, Helm mit Stirnlampe»; Farbe wählbar |
| Verändern | «Fertige Gesichter und Regler»: 6–8 Gesichter, dazu Regler für Nase, Kinn, Wangen, Augen |
| Dazu | Augenfarbe, Brauen, Bartformen, Brille, Sommersprossen |
| Geschichte | einmal gestalten, überall damit spielen. Das Alter richtet sich dort nach der Rolle (Enkelin, Enkel, Tochter, Sohn) |
| Handy | gleiche Auswahl, einfacher dargestellt |
| Wer | dritter eigener Chat; veröffentlicht wird im Haupt-Chat |

## 2. Auftrag jetzt: nur das PROBESTÜCK
Eine Frau und ein Mann mit neuem Gesicht, neuen Haaren und je zwei Kopfbedeckungen. Dem Besitzer als Bilder **vorher / nachher**
zeigen (Nahaufnahme von vorn und schräg, dazu eine aus normaler Spielentfernung). Den Rest erst nach seinem Codewort bauen.

## 3. Wie es heute ist (im Code gelesen, NICHT am Bild geprüft)
| Datei | Inhalt |
|---|---|
| `simulator3d/scripts/erkunden_figur.gd` | alle Auswahlfelder (FELDER, OPT, Farben, DEFAULT): 4 Frisuren, 6 Haarfarben, 5 Hauttöne, ein Bart, Mütze / Hut / Cap / Kapuze |
| `simulator3d/scripts/erkunden_gestalten.gd` | Fenster «Figur gestalten» (Person · Kopf · Kleider · Ausrüstung · Unterwegs), Vorschau in der Welt |
| `simulator3d/scripts/figur_mensch.gd` | Menschen aus dem Paket: Netz zusammensetzen, Stoffe, Haut, Haare, Augen |
| `simulator3d/scripts/actor.gd` | `_hair_and_hat()`: Kopfbedeckungen nur aus Kugeln, Zylindern und Quadern |
| `simulator3d/scripts/kit_figur.gd` | `LOOKS`: festes Aussehen der vier Rollen in der Geschichte |
| `simulator3d/scripts/kit_abenteuer.gd` | `_start_karte()`: Wahl von Rolle und Name |
| `werkzeuge/menschen_paket.py` | baut `menschen_v1.zip` (8 Körper) aus MakeHuman / MPFB2, Lizenz CC0 |
| `anim_mensch.gd`, `figur.gd`, `figur_paket.gd`, `menschen_stil.gd`, `kleidung.gd` | Bewegung, ältere Figuren, Zufall, Jahreszeit |

Keine Gesichts-Formen (Blend Shapes), kein Blinzeln und keine Mimik gefunden. MakeHuman liefert dafür freie Formen («targets»), die
beim Bauen des Pakets als Blend Shapes mitkommen können.

## 4. Vorschlag für das Vorgehen
1. Nahaufnahmen von heute rechnen und ehrlich beurteilen.
2. Paket **`menschen_v2.zip`** bauen. `menschen_v1.zip` ist veröffentlicht: nie ändern, ältere Simulatoren laden es weiter.
   Verweise: `figur_mensch.gd` (MPACK), `werk.gd`, `menschen_ins_paket.sh`, `windows_paket.sh`, `linux_paket.sh`, `menschen_paket_test.py`.
3. Kopfbedeckungen als richtige Modelle selbst bauen (eigene Formen oder CC0; keine Marken, keine Logos).
4. Bilder prüfen, zeigen, entscheiden lassen.
Alte gespeicherte Figuren (`main.ex_figur`) müssen gültig bleiben. Alle anderen Menschen im Simulator benutzen dieselben Körper:
nichts darf dort schlechter werden. Rechenlast messen (vorher / nachher), auch einfache Stufe und Web.

## 5. Umgebung
- **Repo nur flach holen** (volle Geschichte über 12 GB): `git clone --depth 60 --branch wip-spielfigur <Repo>`
- Godot 4.3: `https://github.com/godotengine/godot/releases/download/4.3-stable/Godot_v4.3-stable_linux.x86_64.zip`; vor dem ersten Lauf
  einmal importieren (wie in `.github/workflows/ci.yml`), `HOME` für Tests auf einen Ordner unter `/tmp`.
- Rendern ohne Grafikkarte unter `xvfb-run` ist sehr langsam: kleine Szene nur mit dem Kopf, **nie zwei Godot gleichzeitig** (je bis 1,2 GB Speicher).
- Tests: `erkunden_figur_test.gd`, `kit_figur_test.gd`, `story_figuren_test.gd`, `figuren_matt_test.gd`, `anim_test.gd`, `menschen_paket_test.py`.
- Tests ohne Bild dürfen bis 31.12.2026 auf den HP (`docs/regeln/Testen_CI.md`, «HP-Testweg»), Zweig `hp-test/spielfigur`. Zwei andere
  Chats benutzen ihn auch: höchstens ein Lauf in der Schlange, nie fremde abbrechen.

## 6. Grenzen
- **Nicht veröffentlichen**, kein `release.py`, keine Versionsnummer, main nicht anfassen; nur `wip-spielfigur` und `hp-test/spielfigur` pushen.
- Kapitel 7 (`wip-kapitel7`) läuft in einem anderen Chat und fasst `kit_abenteuer.gd` an: dort nur das Nötigste ändern.
- Keine Passwörter, Schlüssel, privaten Namen, keine Fotos oder Gesichter echter Menschen. Vor jedem Commit `python3 werkzeuge/geheimnis_scan.py`.

## 7. Rückgabe an den Haupt-Chat
Kurzer Text zum Einfügen: Zweig, Commit, was gebaut und geprüft ist, was nicht, 3–4 Schritte «So testest du».
