# «Umsehen»: die 3D-Karte mit dem Handy steuern (MoveEye 5.29.0)

**0. Zuerst die Regeln nochmals lesen** (Merkzettel, `CLAUDE.md`, `docs/regeln`, `LIES_MICH.md`).
Codewort des Besitzers: 23.12.2026, 17:02, zu Skizze (`SKIZZE.txt`) und Plan. Wer: Karten-Chat.

## Entscheide des Besitzers (wörtlich)
- 16:56: «Ich bin begeistert von der neuen Karte aber ich hätte es noch gerne eine zusätzliche Funktion und zwar möchte ich gerne mit dem Handy das Bild steuern können. D.h. ich drehe mein Handy und sehe direkt auf dem Bildschirm den richtigen Kartenausschnitt grundsätzlich von dort wo ich gerade stehe aber für die Höhe möchte ich noch einen Regler haben, dass ich die Höhe etwas erstellen [verstellen] kann und so ein besseren Übersicht bekomme»
- Fragebogen 17:00: Wer «Karten-Chat» · Version «Eigene Version 5.29.0» · Anzeigen «Namen von Gipfeln und Orten, Entfernung zu den Gipfeln, Himmelsrichtung oben am Rand, Meine Höhe über Meer und über Boden» · Finger «Richtung zurechtschieben und zoomen» (korrigiert den Kompass; du bleibst an deinem Standort) · Schlussfrage «✅ OK»

## Bestätigter Plan
| Teil | Plan |
|---|---|
| Start | Knopf «Umsehen» auf der 3D-Karte, auch im Vollbild |
| Handy | drehen = Richtung, neigen = Blick hoch oder runter |
| Höhe | senkrechter Regler rechts, 2 bis 1000 m über Boden, Start bei 120 m |
| Finger | seitlich schieben korrigiert den Kompass (bleibt gemerkt), zwei Finger zoomen |
| Anzeigen | Gipfel mit Höhe und Entfernung, Orte, Himmelsrichtung, eigene Höhe (ü. M. und über Boden) |
| Standort | läuft mit, wenn er geht |
| ✕ | zurück zur Karte wie vorher (Ausschnitt, 2D / 3D, Ebenen, Vollbild) |
- Bekannt und so bestätigt: Der Blick endet knapp unter dem Horizont. Geht mit der vorhandenen Kartenbibliothek mehr, melden, nicht still ändern.
- Ohne verschlüsselten Zugang (http): klarer Hinweis wie beim 360°-Bild. Erlaubnis für Bewegungssensor auf iOS nur direkt aus dem Tipp heraus.
- Sensoren und Standort hören auf beim Verlassen, bei ✕ und wenn die Seite im Hintergrund ist (Akku). Der Standort bleibt im Browser, wird weder gespeichert noch protokolliert.

## Bestehendes benutzen (nachgesehen)
`639zzzzzzzzzzzzzf_panorama.py` ab ~2012 (`gyroOn` / `onOri` / `gyroApply`, `requestPermission`, Hinweistexte in 5 Sprachen; Achsen hoch und quer) · `639zzzzzzi_karte_flug.py` (`calculateCameraOptionsFromTo`, `setCenterClampedToGround`, Orte / Gipfel / Hütten, `K.hoeheFeld`, Zustand wiederherstellen) · `639zzzzzz_karte_ch_3d.py` (`setMaxPitch(80)`, Überhöhung 1.3: Höhe und Kamera müssen dazu passen) · `watchPosition` in `639zzzzzzw`. Nicht doppelt bauen, lieber gemeinsam benutzen.
Nord: iOS `webkitCompassHeading`, Android `deviceorientationabsolute`; ohne Nord mit dem Finger ausrichten. Glätten ohne spürbare Verzögerung.

## Arbeit
1. Zweig `wip-karte-umsehen` (Grundlage `wip-karte-flug`; nach 5.27.0 main einmischen). **Zuerst nur ein Probestück**, das der Besitzer auf seinem Handy ausprobieren kann. Bewegungssensor in einer eingebetteten Vorschau kann gesperrt sein: vorher prüfen, welcher Weg auf dem iPhone wirklich geht, sonst fragen. Keine echten Standorte in Bildern, Tests oder Dateien.
2. Nach seiner Freigabe in deinem Chat fertig bauen: Texte de/fr/it/rm/en, Anleitung, Tests im selben Schritt (nachgestellte Sensorwerte, hoch und quer, Höhe, Zustand danach gleich), Programmtext in die ZIP (Hauptdatei hat kaum noch Luft).
3. Ein Eintrag in `neu_punkte` (5.29.0) mit Link. RUECKGABE.md, FERTIG in `VON.md`. Keine Versionsnummer, nichts veröffentlichen.
**Reihenfolge:** Die Tests für 5.28.0 (Nachricht 8) haben Vorrang, sobald BEREIT_ZUM_TESTEN.md da ist. Helfer sind erlaubt.
