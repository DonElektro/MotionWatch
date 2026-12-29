# Scrollen mit dem Finger am Tablet (Linux Mint, Godot 4.3) – Untersuchung 29.12.2026

## Ergebnis
**Keine Änderung gefunden**, die das Scrollen mit dem Finger oder am Balken verschlechtert hat (Sim 3.138.0 bis 3.148.0).
**Ziehen mit dem Finger auf einer Liste geht im Linux-Programm (X11) in keiner dieser Versionen**, das liegt an Godot 4.3.
Mit dem Finger geht dort nur der Rollbalken (10 px breit).

## Belegt
**Verlauf** (jede signierte Version gegen die Basis, `git diff 548cf730 8f2ee3c9`, `8f2ee3c9 80b9e369`, `80b9e369 04333d75`):
- `ui_style.gd` (scroll_box, Zeile 381), `kacheln.gd`, `kacheln_teile.gd`, `bedienleiste.gd`, `fenster.gd`, `tasten.gd`: 3.138 bis 3.148 unverändert.
  Balkenmasse in allen signierten Versionen 3.133 bis 3.148 gleich (Ränder 5 + 5 = 10 px; Stil «Kacheln» 8 px Luft dazu, seit 26.12.).
- `project.godot`: nur `[shader_globals]` (Wind) dazu. `emulate_touch_from_mouse`, `scroll_deadzone` kamen im Simulator nie vor.
- `handy.gd`: nur `set_scene` -> `platz_laden` (Zeile 917). `explore.gd`, `padmap.gd`: nur Controller-Liste und Uhrzeit.
- 3.144.0 (SpaceMouse Paket 1): keine Finger- oder Maus-Eingabe verschluckt. Das kleine Bild hat `MOUSE_FILTER_IGNORE` (spacemouse_bild.gd:39).
  `spacemouse.gd:725 _input` zählt nur Mausräder, setzt nichts auf «handled».
- 3.145.0 (`spacemouse_spiel.gd`): künstliche Mausklicks nur, wenn eine SpaceMouse Daten schickt (`sm.da()`), am Tablet ohne SpaceMouse nie.
- 3.147.0 (`laden.gd`): schliesst nach dem Laden eines am Gerät gewählten Platzes das Bedienfeld (Schalter «Fenster nach dem Laden schliessen»).
  Kein `mouse_filter`, kein «handled». Die Liste ist dann weg, das ist kein Scroll-Fehler, kann aber so wirken.
- 3.142.0 (udev-Regel): `LIBINPUT_IGNORE_DEVICE` nur für 046d:c62b (SpaceMouse), nicht für den Touchscreen.

**Godot 4.3** (Quelltext 4.3-stable):
- `scroll_container.cpp:157`: Ziehen zählt nur, wenn `DisplayServer.is_touchscreen_available()` wahr ist.
- `display_server.cpp:544`: liefert nur `emulate_touch_from_mouse`; X11 überschreibt das nicht. Ab Werk also **falsch, auch mit echtem Touchscreen**.
- Finger werden trotzdem zu Mausklicks (`emulate_mouse_from_touch`, ab Werk an): Tippen, Regler und Balken gehen darum.

**Eigener Test** (leeres Projekt, Godot 4.3, X11 unter Xvfb, nachgeahmter Finger, 100 px nach oben gezogen; Balken 100 px nach unten):

| Start auf | ab Werk | emulate_touch an | dazu Knopf/Regler auf PASS |
|---|---|---|---|
| Fläche, Text | 0 | scrollt (259) | scrollt |
| Knopf | 0 | 0 | scrollt (251), kein Klick |
| Regler | 0, Wert 50 -> 59 | 0, Wert 50 -> 59 | scrollt (247), **Wert trotzdem 50 -> 59** |
| Balken | scrollt | scrollt | scrollt |

## Nur vermutet (nicht am Tablet geprüft)
1. Früher war es etwas anderes: der Simulator im Browser (dort meldet Godot Touch, Ziehen scrollt), eine MoveEye-Seite oder Bild ↑/↓.
   Das Tablet läuft laut Notizen erst seit kurzem (28.12.) mit Linux Mint.
2. Der 10-px-Balken wird knapp verfehlt; daneben auf einem Regler verstellt der Finger den Wert statt zu scrollen.
3. Bedienfeld nach dem Laden zu (3.147.0, siehe oben).
4. System: Touch-Treiber oder ein Mint-Update. Dann ginge auch in anderen Programmen das Wischen nicht. Aus dem Code nicht feststellbar.

## Am Tablet probieren (höchstens 3 Schritte)
1. Im Bedienfeld den **Balken ganz rechts** mit dem Finger ziehen. Geht das, ist der Touchscreen in Ordnung und nichts kaputt.
2. Geht es nicht: in einem anderen Programm (Dateien, Einstellungen) wischen. Geht es auch dort nicht, liegt es am System.
3. Notlösung: Maus über die Liste und Bild ↑ / Bild ↓ auf einer Tastatur, oder Mausrad.

Rückfrage, die am meisten klärt: War das Scrollen vorher im **Programm** oder im **Browser**?

## Hinweise für den Schalter «Tablet»
- **Wischen:** `Input.emulate_touch_from_mouse = true`, zur Laufzeit umschaltbar, wirkt sofort auf alle ScrollContainer.
- **Nebenwirkung:** `is_touchscreen_available()` wird damit überall wahr: erkunden_touch.gd:187, fenster.gd:1521, hoehle_labor.gd:1019,
  hospiz_wege.gd:736, kit_abenteuer.gd:822, kit_hud.gd:1071, roboter_labor.gd:258, web_demo.gd:153/239/342 (Browser).
  Meist erwünscht (Touch-Knöpfe), aber je Stelle ansehen; einige fragen vielleicht nur einmal beim Aufbau.
  Eine echte Maus schickt dann zusätzlich Finger-Ereignisse: Stellen, die beides auswerten (legende.gd, geh_stick.gd, hund_rad.gd, gameshutter.gd),
  auf doppelte Wirkung prüfen.
- **Über Knöpfen und Karten:** `MOUSE_FILTER_PASS` nur innerhalb von Listen, sonst bleibt das Wischen dort hängen. Alten Wert merken (wie `kacheln.gd merk()`),
  damit Ausschalten alles zurückstellt. Neu gebaute Listen brauchen es auch.
- **Regler nicht verstellen:** PASS genügt nicht (Test oben). Vorschlag: Regler in Listen zuerst nur beobachten; seitliche Bewegung über ca. 12 px = Regler,
  senkrechte = Scrollen; oder nur am Knopf des Reglers anfassen. Einfachste Fassung: bei `scroll_started` den Wert vom Antippen zurücksetzen,
  dabei würde der Wert aber kurz springen (und gesetzt).
- **`scroll_deadzone`** steht überall auf 0: im Tablet-Modus ca. 12 px, sonst wird aus einem zittrigen Tippen ein Scrollen.
- **Balken 4-mal so breit:** `scroll_box` hat 5 + 5 px Rand, also 20 + 20 = 40 px (Kacheln: die 8 px Luft bleiben). Die Liste wird rund 30 px schmaler:
  Umbruch der Kacheln, Handy hochkant und `kacheln.gd ruhig()` (Balken kommt und geht) mitprüfen.
- **Test:** Finger mit `InputEventScreenTouch/Drag` über `Input.parse_input_event`, Fälle Fläche, Knopf, Regler, Balken, Schalter an und aus.
  Headless ist nicht X11, darum unter Xvfb. Am Schluss einmal am echten Tablet.
