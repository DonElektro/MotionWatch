# Motion Watch – Schnittstelle für einen Simulator (Protokoll 1)

Der Simulator ist ein **eigenes Python-Programm**. Er zeigt zwei simulierte Kameras und eine Wärmebildkamera. Motion Watch schickt ihm laufend, wo die Servos stehen und welche Lichter brennen, und der Simulator zeichnet sein Bild entsprechend.

Alles steht in **einer Datei**: `motionwatch_sim_interface.py`. Beide Seiten können sie benutzen:

- **Simulator-Seite:** eine eigene Klasse von `SimServer` ableiten und zwei Methoden schreiben, `render_camera()` und `render_thermal()`.
- **Motion-Watch-Seite:** mit `SimClient` den Zustand schicken und das Wärmebild sowie die Sensor-Ereignisse holen.

Die Verbindung läuft über einfaches HTTP auf einem Port (Standard **8765**). Dafür braucht es nur Python mit numpy und OpenCV, keine weiteren Pakete.

## Was hin und her geht

| Richtung | Adresse | Inhalt |
|---|---|---|
| Motion Watch → Simulator | `POST /state` | Servos (Prozent **und** Grad), Licht weiss / IR, Relais, Ton, scharf, Bildmodus. Etwa 10 × pro Sekunde und bei jeder Änderung. |
| Simulator → Motion Watch | Antwort auf `/state` | Tag/Nacht, Simulationszeit, Lufttemperatur, Luftdruck, Wind, Nummer des letzten Ereignisses |
| Simulator → Motion Watch | `GET /info` | welche Kameras (Auflösung, Blickwinkel, auf dem Schwenkkopf oder fest), Wärmebildkamera, Sensoren |
| Simulator → Motion Watch | `GET /cam/0/video.mjpg`, `/cam/1/video.mjpg` | Kamerabild als MJPEG-Stream. Motion Watch liest das **heute schon** als Netzwerkkamera. |
| Simulator → Motion Watch | `GET /cam/<n>/snapshot.jpg` | ein Einzelbild |
| Simulator → Motion Watch | `GET /thermal.bin` | Wärmebild in °C (float32, Grösse in den Kopfzeilen `X-Width` / `X-Height`) |
| Simulator → Motion Watch | `GET /events?since=<nr>` | Sensor-Ereignisse (PIR, Tür, Gas …) |

## Regeln, damit beide Seiten gleich rechnen

- **Schwenk und Neigung** werden in Prozent übertragen, 0 bis 100. 50 ist die Mitte. Schwenk 100 heisst rechts, Neigung 100 heisst oben.
- Zusätzlich gibt es die Werte in **Grad ab der Mitte**: `pan_deg = (pan − 50) / 50 × pan_limit`. Die Grenzen `pan_limit` / `tilt_limit` kommen aus den Einstellungen von Motion Watch und werden mitgeschickt.
- **Kamera 0** sitzt auf dem Schwenkkopf, **Kamera 1** ist fest montiert. Die Wärmebildkamera sitzt neben Kamera 0. Was davon gilt, legt `/info` fest.
- Bilder werden als `numpy`-Array übergeben, im **BGR**-Format (OpenCV). Das Wärmebild ist ein `float32`-Array in **°C**.
- Unbekannte Felder werden auf beiden Seiten ignoriert. So lassen sich neue Felder ergänzen, ohne dass sich die Protokollnummer ändert.

## Eigenen Simulator schreiben (Gerüst)

```python
from motionwatch_sim_interface import SimServer, SimInfo, CamInfo

class MeinSimulator(SimServer):
    def render_camera(self, cam, state, t):
        # state.servo.pan_deg / tilt_deg, state.lights.white / ir, state.relays ...
        return bild_bgr                     # numpy H x W x 3, uint8

    def render_thermal(self, state, t):
        return temperaturen_celsius         # numpy h x w, float32 (oder None)

MeinSimulator(SimInfo(cameras=[CamInfo(0, "Kopf"), CamInfo(1, "Fest", on_head=False)])).serve_forever()
```

Sensor-Ereignisse löst du mit `self.add_event("Wohnwagen-Tür", "door", True)` aus.

## Demo ausprobieren

```
python3 motionwatch_sim_interface.py --night
```

- Die Demo zeichnet eine Camping-Landschaft. Kamera 0 schaut je nach Servostellung auf einen anderen Ausschnitt.
- Nachts ist es dunkel. Das weisse Licht beleuchtet einen Kegel, IR macht das Bild grau-hell.
- Ab und zu läuft eine Person vorbei. Im Wärmebild ist sie warm.
- Alle 45 Sekunden geht die Wohnwagentür auf.
- Mit `--day` ist es immer Tag.

## Simulation starten (ab Motion Watch 2.69.0)

0. **Am einfachsten** (ab Motion Watch 2.70.0): in Motion Watch unter *System & Netz → 🧪 Simulator* auf **«Simulator auf dem Pi installieren»** drücken. Danach mit **«Simulator hier starten»** starten. Es gibt dann auch ein Symbol auf dem Desktop und einen Eintrag im Menü. **«Für einen PC herunterladen (ZIP)»** lädt beide Dateien für einen PC herunter.
1. Von Hand: beide Dateien in einen Ordner legen: `motionwatch_sim_interface.py` und `motionwatch_simulator.py`.
2. Simulator starten: `python3 motionwatch_simulator.py`. Es öffnet sich ein Bedienfenster mit:
   - der Vorschau beider Kameras,
   - Tag / Dämmerung / Nacht,
   - Knöpfen für Besuch (Person, Fuchs, Wildschwein, Reh),
   - den Sensoren (Wohnwagentür, PIR Zelt, Gas, Velo),
   - Reglern für Temperatur, Luftdruck und Wind.
   Ohne Fenster geht es mit `--no-window`.
3. In Motion Watch unter *System & Netz → 🧪 Simulator* die Adresse eintragen. Auf demselben Gerät ist das `http://127.0.0.1:8765`, sonst die Adresse des PCs.
4. Die Taste **«🧪 Simulation»** in der Kamerasteuerung drücken (im Pi-Fenster auch **F9**). Dann passiert Folgendes:
   - Kamera 0, Kamera 1 und das Wärmebild kommen aus dem Simulator.
   - Die Sensoren des Simulators erscheinen als Zusatz-Sensoren.
   - Tag/Nacht, Temperatur, Luftdruck und Wind kommen ebenfalls aus der Simulation.
   - Motion Watch schickt dem Simulator laufend Servos, Licht, Relais, Ton und scharf/unscharf.
   - Oben steht gelb **«🧪 SIMULATION»**.
5. Nochmals drücken: Motion Watch nimmt wieder die echten Kameras. Die Simulator-Sensoren werden entfernt.

Lampen funktionieren in der Simulation auch ohne angeschlossene Lampe. Tiere laufen davon, wenn die Sirene ertönt oder nachts das weisse Licht angeht. So lässt sich die Abschreckung testen.

## Simulator 2: was er kann (ab Motion Watch 2.71.0)

Das Bedienfenster hat vier Reiter:

| Reiter | Inhalt |
|---|---|
| **Szene** | Uhrzeit einstellen (Mittag / Abend / Nacht / Morgen), Zeit schneller laufen lassen (bis 120×), Mond. Besuch: Person, Fuchs, Wildschwein, Reh, Katze, Auto mit Scheinwerfern. Eigenes 360°-Foto laden. Richtung von Kamera 1. |
| **Wetter** | klar, Regen, Nebel, Schnee. Wind (die Bäume bewegen sich), Temperatur, Feuchte, Luftdruck. «Sturm zieht auf» senkt den Luftdruck. |
| **Kamera** | Tau auf der Linse und Spinnennetz (zum Testen der Linsen-Prüfung), Kamera abgedeckt (Sabotage-Alarm), Insekten im IR-Licht (typischer Fehlalarm), Bildrauschen, Datum/Zeit im Bild |
| **Sensoren** | Wohnwagentür, Gas, Velo, PIR. Dazu **«Nacht-Test starten»**: ein fertiger Ablauf von etwa 2 Minuten mit Fuchs, Wildschwein, Auto, Person beim Zelt, Tür, Velo und Gas. |

**Echter 3D-Blick:** Die Kameras schauen in eine 360°-Welt. Die Besucher laufen in echten Abständen (Meter) und werden richtig verdeckt.

**Realistischer mit eigenen Bildern:**
- **360°-Foto:** ein Foto im Format 2:1, z. B. von einer 360°-Kamera oder einer Handy-Panorama-App. Du lädst es im Reiter «Szene» oder legst es als `sim_assets/pano.jpg` neben den Simulator. Dann siehst du deinen echten Platz, und die Kamera schwenkt darin.
- **Ausgeschnittene Fotos (PNG mit durchsichtigem Hintergrund):** in die Ordner `sim_assets/person/`, `sim_assets/fox/`, `sim_assets/boar/`, `sim_assets/deer/` und `sim_assets/cat/`. Dann laufen echte Bilder statt gezeichneter Figuren durchs Bild. Gut geeignet zum Testen der KI.

**Kameraeffekte:** automatische Belichtung, Rauschen bei Nacht, abgedunkelte Ecken und Bewegungsunschärfe beim Schwenken.

## Simulator 3: noch echter (ab Motion Watch 2.73.0)

**Automatisch aktuell:** Motion Watch bringt immer die passende Simulator-Version mit.
- Ist der Simulator auf dem Pi installiert, ersetzt Motion Watch ihn beim Start von selbst durch die neue Version. Läuft er gerade, wird er neu gestartet.
- Läuft der Simulator auf einem PC, merkt er beim Verbinden, dass Motion Watch eine neuere Version hat. Er lädt sie dann selbst von Motion Watch (`/sim/simulator.zip`), prüft jede Datei mit einer Prüfsumme und startet neu. Im Fenster steht kurz «Aktualisiert – startet neu …».
- Wer das nicht will, startet den Simulator mit `--no-update`.

**Was neu echter aussieht:**
- Jeder Bildpunkt kennt seine Entfernung. Dadurch werden Licht und Dunst richtig berechnet.
- Das Licht der Lampen nimmt mit der Entfernung ab: Nahes ist hell, Fernes bleibt dunkel. Das gilt für das weisse Licht, das IR-Licht, das Licht aus der offenen Wohnwagentür und die Scheinwerfer.
- Wiese mit Muster in der Perspektive, Berge mit Schneegipfeln, Wolken, die Sonne mit Blendung, Sterne und Mond in der Nacht.
- Dunst und Nebel nehmen mit der Entfernung zu. Bei Nebel sieht man etwa 45 m weit, bei Schnee etwa 250 m, bei Regen etwa 500 m. Neues Wetter: «bewölkt».
- Bessere Figuren: Menschen mit schwingenden Armen und verschiedenen Jacken, Fuchs mit Ohren und buschigem Schwanz, Wildschwein mit Rüssel, Reh mit Hals.
- Kamera: leichte Verzerrung wie bei einem Weitwinkel, farbiges Rauschen in der Nacht, Belichtung wird am unteren Bildteil gemessen.

**Wärmebild mit Physik:**
- Ein klarer Himmel ist sehr kalt (bis etwa 35 °C kälter als die Luft), ein bewölkter fast so warm wie die Luft.
- Der Boden wird an der Sonne warm und kühlt in klaren Nächten ab. Steine sind am Tag heiss und geben die Wärme am Abend ab.
- Wohnwagen-Wände sind am Abend warm. Aus der offenen Tür kommt warme Luft.
- Menschen: das Gesicht ist am wärmsten, die Jacke deutlich kühler. Tiere haben warme Augen.
- Beim Auto sind Motor und Auspuff heiss. Regen und Nebel machen alles gleichmässiger.
- Dazu kommen Rauschen und feine Streifen wie bei einem echten Wärmesensor.

## CPU schonen (ab Motion Watch 2.74.0)

- Der Simulator zeichnet jedes Bild **nur einmal**, auch wenn Motion Watch, ein Browser und das Bedienfenster gleichzeitig zuschauen. Das Fenster zeigt die Bilder, die Motion Watch abholt, statt eigene zu zeichnen.
- Motion Watch holt in der Simulation nur so viele Bilder, wie unter *Simulator → Bilder pro Sekunde* eingestellt sind (Standard 6). Die feste Kamera und das Wärmebild bekommen halb so viele. Das schaltest du mit «CPU schonen während der Simulation» ein und aus.
- Die Kamerabilder sind normal 960 × 540 (Kamera 1: 640 × 360). Wer grössere Bilder will, startet den Simulator mit `--hd`. Das braucht aber deutlich mehr CPU.
- Im Fenster steht, wie viele Bilder pro Sekunde gerade abgeholt werden.
- Ab 2.74.1 läuft die KI-Erkennung in der Simulation mit «CPU schonen» nur halb so oft.

## Video-Szenarien: echte Bilder statt gezeichneter Welt (ab Motion Watch 2.75.0)

Statt der gezeichneten Welt kann der Simulator ein **Video** abspielen. Die Kameras schauen darin herum, wie die Servos stehen. Das braucht wenig Rechenleistung und liefert echte Bilder. Das ist ideal, um die KI zu testen.

**So geht es:**
1. Im Simulator-Fenster, Reiter «Szene», auf **«Video-Ordner öffnen»** drücken. Dort die Videos hineinkopieren (mp4, mov, mkv, webm, avi). Auf dem Pi ist das der Ordner `simulator/sim_assets/videos` im Datenordner von Motion Watch.
2. Mit **↻** die Liste neu laden, das Video auswählen und **«Abspielen»** drücken. Mit **«Stopp»** geht es zurück zur gezeichneten Welt.
3. Das Video läuft in einer Schlaufe.

**Welche Videos:**
- **360°-Videos** (Format 2:1, z. B. von einer 360°-Kamera wie Insta360 oder Ricoh Theta): Die Kamera kann rundherum schwenken. Das ist am echtesten.
- **Normale Videos** (Handy, Überwachungskamera): Sie liegen geradeaus, standardmässig 90° breit. Schwenkt die Kamera weiter, sieht sie einen dunklen, unscharfen Rand.
- Kostenlose 360°-Videos gibt es im Internet, zum Beispiel auf Pixabay (Suchwort «360»). Am besten eignen sich Nachtaufnahmen, Waldwege und Parkplätze.
- Grosse Videos (4K) werden beim ersten Abspielen **einmal verkleinert**: 2048 Pixel breit, 15 Bilder pro Sekunde. Das dauert auf dem Pi einige Minuten, danach läuft es flüssig. Dafür braucht es `ffmpeg`, auf dem Pi ist es meist schon da.

**Einstellungen pro Video (freiwillig):** Eine Textdatei mit dem gleichen Namen und der Endung `.json` neben das Video legen, zum Beispiel `wald_nacht.json`:

```json
{"name": "Wald in der Nacht", "night": true, "hour": 23, "ambient": 9, "fov": 90, "yaw": 0,
 "events": [{"t": 12.5, "sensor": "PIR Zelt", "kind": "pir"},
            {"t": 40, "sensor": "Wohnwagen-Tür", "kind": "door", "active": true}]}
```

| Eintrag | Bedeutung |
|---|---|
| `name` | Name in der Liste |
| `night` | `true` = Nacht, `false` = Tag. Ohne Angabe wird es an der Helligkeit erkannt. |
| `hour`, `ambient` | Uhrzeit und Lufttemperatur der Szene |
| `fov` | nur bei normalen Videos: wie breit das Bild ist (Grad) |
| `yaw` | welche Richtung im 360°-Video «geradeaus» ist (Grad) |
| `events` | Sensor-Meldungen bei dieser Sekunde des Videos, bei jeder Schlaufe |

**Was echt ist und was nicht:**
- Echt: die Bilder, die Bewegungen, das Licht, wie es gefilmt wurde.
- Das weisse Licht und das IR-Licht hellen in der Nacht den nahen Boden auf. Das ist eine Schätzung, weil das Video keine Entfernungen kennt.
- Das Wärmebild ist **grob geschätzt**: Der Himmel ist kalt, der Boden etwa so warm wie die Luft, und was sich bewegt, wird warm (Menschen, Tiere).
- Tiere im Video flüchten **nicht** vor der Sirene. Das Video läuft einfach weiter.
- Mit «gezeichnete Besucher zusätzlich ins Video» laufen die gezeichneten Figuren und Autos zusätzlich durchs Video.
- Start ohne Fenster mit Video: `python3 motionwatch_simulator.py --no-window --video wald.mp4`

**Von der Webseite aus (ab Motion Watch 2.76.0, Simulator 3.3):** Unter *System & Netz → 🧪 Simulator → 🎬 Video-Szenarien* stehen die Videos des Simulators zur Auswahl.
- Mit **Abspielen**, **Stopp** und **Löschen** steuerst du sie.
- Mit dem Häkchen laufen zusätzlich gezeichnete Besucher durchs Video.
- Mit **«Datei auswählen»** lädst du ein Video direkt vom Handy oder PC in den Video-Ordner des Simulators. Das geht auch, wenn der Simulator auf einem anderen PC läuft. Motion Watch reicht die Datei nur weiter und behält sie nicht.
- Der Bereich erscheint, sobald der Simulator verbunden ist oder auf dem Pi läuft.

## Fernsteuerung von der Webseite: das CONTROL-Protokoll (ab Motion Watch 2.77.0)

Damit lässt sich jeder Simulator von der Webseite von Motion Watch aus bedienen, auch ein späterer 3D-Simulator auf einem PC. Der Simulator **beschreibt sich selbst**: welche Szenarien er hat und welche Regler, Schalter und Knöpfe. Motion Watch zeichnet diese unter *System & Netz → 🧪 Simulator → 🎮 Simulator-Steuerung*, ohne sie vorher zu kennen. Für einen neuen Simulator muss man in Motion Watch also nichts ändern.

**Auf dem PC:** In Motion Watch als Adresse die des PCs eintragen, zum Beispiel `http://<IP-des-PCs>:8765`. Auf dem PC muss die Windows-Firewall den Port 8765 erlauben.

### GET /control – was der Simulator anbietet

```json
{"ok": true, "v": 1, "name": "Mein 3D-Simulator 1.0",
 "scenarios": [{"id": "wald", "name": "Wald", "kind": "world", "deletable": false},
               {"id": "video:parkplatz.mp4", "name": "Parkplatz", "kind": "video", "deletable": true}],
 "scenario": "wald",
 "status": "23:10 · Nacht · 2 Rehe im Bild",
 "controls": [
   {"type": "slider", "id": "hour", "label": "Uhrzeit", "group": "Szene", "min": 0, "max": 24, "step": 0.25, "unit": "h", "value": 23.1},
   {"type": "select", "id": "weather", "label": "Wetter", "group": "Wetter", "options": [["clear", "klar"], ["rain", "Regen"]], "value": "clear"},
   {"type": "toggle", "id": "auto", "label": "Tiere von selbst", "group": "Besuch", "value": true},
   {"type": "button", "id": "spawn_fox", "label": "Fuchs", "group": "Besuch"},
   {"type": "text", "id": "say", "label": "Notiz", "group": "Szene", "value": ""}],
 "upload": {"accept": [".mp4", ".mov"], "max_mb": 4096, "label": "Video hochladen"}}
```

### POST /control – etwas schalten (die Antwort ist wieder dasselbe wie GET /control)

| Senden | Bedeutung |
|---|---|
| `{"action": "scenario", "id": "wald"}` | Szenario laden |
| `{"action": "delete", "id": "video:parkplatz.mp4"}` | Szenario löschen (nur wenn `deletable`) |
| `{"action": "set", "id": "hour", "value": 22.5}` | Regler, Auswahl, Schalter oder Text setzen |
| `{"action": "press", "id": "spawn_fox"}` | Knopf drücken |
| `{"action": "get"}` | nur abfragen |

Bei einem Fehler: `{"ok": false, "error": "warum"}`. Die Webseite fragt etwa alle 4 Sekunden neu ab, solange der Bereich offen ist.

### POST /upload?name=datei.mp4 – eine Datei in den Simulator

Der Inhalt der Datei kommt als Körper der Anfrage (`Content-Length` gesetzt). Motion Watch reicht hochgeladene Dateien von der Webseite direkt weiter und behält nichts. Die Antwort ist wie bei `GET /control`, zusätzlich mit `"saved": "dateiname"`.

**In Python** ist das alles in `motionwatch_sim_interface.py` schon fertig. Man ruft `self.add_control("slider", "hour", "Uhrzeit", get, set, "Szene", min=0, max=24, step=0.25, unit="h")` auf und schreibt `scenarios()`, `scenario()`, `load_scenario(id)`, `status_text()` und `upload_info()` / `upload(...)`. Ein Simulator in einer anderen Sprache (zum Beispiel Godot) muss nur diese drei Adressen mit dem gleichen JSON beantworten.

## Beispiel-Videoszenen (ab Motion Watch 2.77.0)

Drei fertige 360°-Szenen zum Ausprobieren. Sie werden **auf dem eigenen Gerät erzeugt**, aus dem Internet wird nichts geladen:

| Szene | Was passiert |
|---|---|
| **Wald in der Nacht (Infrarot)** | dunkler Wald im IR-Licht. Ein Fuchs läuft vorbei, dann zwei Rehe, dann ein Wildschwein. Die Augen leuchten. |
| **Parkplatz in der Nacht** | Strassenlampen, zwei Reihen Autos. Zuerst geht jemand normal vorbei. Dann kommt jemand, kauert sich an ein Auto, leuchtet mit einer Taschenlampe, geht zum nächsten Auto und rennt weg. Dazu meldet ein Sensor «Auto: Erschütterung». |
| **Camping am nebligen Morgen** | Zelt, Wohnwagen, Bäume im Nebel. Ein Reh grast, eine Person geht mit Hund vorbei, eine Katze kommt nahe an die Kamera. |

**Erzeugen:**
- im Simulator-Fenster mit **«Beispiel-Videoszenen erzeugen»**,
- oder auf der Webseite unter *Simulator-Steuerung → Szenarien*,
- oder von Hand: `python3 motionwatch_demo_scenes.py`

Auf einem PC dauert das etwa eine halbe Minute, auf dem Pi einige Minuten. Danach stehen die Szenen in der Liste. Es sind einfache, gezeichnete Szenen zum Testen der Funktionen, keine echten Filmaufnahmen.

## Handy- und Tablet-Ansicht (ab Motion Watch 2.80.0)

Die Seite `/preview` von Motion Watch zeigt die aktuelle Webseite so, wie sie auf einem **Handy** (390 × 844) oder einem **Tablet** (820 × 1180) aussieht.
- Umschaltbar: Hoch- oder Querformat, mit oder ohne **Vollbild** (das Kamerabild füllt den Bildschirm, mit dem Joystick darüber).
- Öffnen kannst du sie:
  - im Simulator mit **«Handy- / Tablet-Ansicht öffnen (Browser)»** (Python-Simulator, Reiter «Szene») bzw. **«Handy- / Tablet-Ansicht (Browser)»** (3D-Simulator),
  - auf der Webseite unter *System & Netz → Simulator → «📱 Handy- / Tablet-Ansicht»*,
  - oder direkt mit `http://<Adresse von Motion Watch>:5000/preview`.
- Die Ansicht ist echt: Man kann darin alles bedienen. Sie zählt als ein Zuschauer.

## Automatisch finden (ab Motion Watch 2.81.0)

- Jeder Simulator, ob der Python-Simulator auf Pi oder PC oder der 3D-Simulator, schickt **alle 2 Sekunden** eine kleine Nachricht ins Netz, an UDP-Port **8764**: `{"mwsim": 1, "name": "...", "port": 8765, "version": "..."}`.
- Motion Watch hört darauf.
  - Unter *System & Netz → Simulator* stehen alle gefundenen Simulatoren. Mit **«Verwenden»** übernimmst du einen.
  - Ist **«Simulator im Netz selbst finden»** eingeschaltet (Standard) und hat Motion Watch gerade keine funktionierende Verbindung, übernimmt es die Adresse eines gefundenen Simulators von selbst. Ein Simulator auf einem PC hat dabei Vorrang vor einem auf dem Pi.
- Ein eigener Simulator muss dafür nur diese Nachricht senden. In Python macht das `SimServer` schon von selbst.
- Funktioniert nur im gleichen Netz (gleiches WLAN / LAN). Gäste-WLANs blockieren solche Nachrichten oft. Dann die Adresse von Hand eintragen.

## Mover: ein Kettenfahrzeug im Simulator (ab Motion Watch 2.94.0, Position ab 2.95.43)

Der Mover ist ein Kettenfahrzeug, auf dem der ganze Kamerakopf sitzt (Kopfkamera, Wärmebild, Lampen). Motion Watch fährt ihn mit dem
**zweiten Steuerknüppel** auf der Live-Seite. Ein Simulator kann ihn nachspielen. Der 3D-Simulator macht das seit 3D-3.11
(Schalter «Mover simulieren»).

**Motion Watch → Simulator** (in jedem `POST /state`):

```json
"drive": {"l": 0.6, "r": 0.2}
```

- `l` / `r`: linke und rechte Kette, je −1 (voll rückwärts) … 0 … 1 (voll vorwärts). Hier fährt er eine Rechtskurve.
- Motion Watch setzt beide auf 0, wenn 0,6 s lang niemand den Knüppel bewegt. Der Simulator soll zusätzlich anhalten, wenn
  2,5 s lang kein `POST /state` mehr kommt.
- So rechnet der 3D-Simulator (bitte gleich, damit sich beide gleich fahren):
  `v = (l + r) / 2 × Höchstgeschwindigkeit` (Standard 0,8 m/s),
  Drehung `ω = (l − r) / 0,74 m × Höchstgeschwindigkeit` (Kettenabstand 0,74 m, links schneller = dreht nach rechts).
- Schwenken (`pan_deg`) gilt **relativ zum Fahrzeug**: Dreht der Mover, dreht der Kopf mit. Die feste Kamera 1 bleibt, wo sie ist.

**Simulator → Motion Watch** (Antwort auf `POST /state`):

| Feld | Pflicht? | Inhalt |
|---|---|---|
| `"mover": true` | ja, wenn der Mover an ist | Motion Watch zeigt dann den zweiten Knüppel und schickt `drive`. Ohne Mover das Feld weglassen. |
| `"mover_pose"` | freiwillig (ab 2.95.43) | `{"x": 3.2, "y": -1.5, "yaw": 35.0, "odo": 12.4, "blocked": false}`: Position in Metern ab dem Startpunkt (x = rechts, y = vorwärts in Startrichtung), `yaw` in Grad (0 = Startrichtung, + = nach rechts gedreht), `odo` = gefahrene Meter, `blocked` = steht an einem Hindernis. Motion Watch zeigt es in `/api/state` (`mover.pose`) und braucht es später für selbst geplante Rundgänge. Für «🎒 Folge mir» (MoveEye 5.19.0) freiwillig dazu: `"pitch"` / `"roll"` (Grad, + = Nase hoch / rechte Seite hoch), `"obst": [links, Mitte, rechts]` (freie Meter vor dem Rover, Abstandssensoren ±30°, höchstens 4 m), `"load_kg"`, `"stall"` (der Motor schafft die Last am Hang nicht), `"vmax"` (m/s bei vollen Ketten), `"track"` (Spurbreite in m). Fehlt ein Feld, rechnet MoveEye ohne (z. B. ohne Sensoren keine Hindernis-Halte). |

**Motion Watch → Simulator, «🎒 Folge mir»** (ab MoveEye 5.19.0, im `POST /state`): `"follow": {"on": true, "vehicle": "mover", "v": 0.9, "w": -0.2, "st": "follow"}`
– `v` in m/s (vorwärts), `w` in rad/s (+ = nach rechts), `vehicle` = `mover` oder `quad`, `st` = search | follow | wait | lost | halt | paused, `full` = Höchsttempo von «Folge mir» in m/s
(höchstens 1,4): solange «Folge mir» fährt, gilt es im Simulator als Tempo bei vollen Ketten (danach wieder der eingestellte Wert).
`vehicle` = `quad` ohne angebundenen Quad: der Mover bleibt stehen (MoveEye startet dann gar nicht). `mover_pose` meldet dazu `hand`
(im Simulator selbst gefahren → «Folge mir» pausiert) und `quad` (der Quad ist angebunden). «Folge mir» startet nur in der Simulation
mit gemeldetem Mover; fehlende oder kaputte Felder (`obst` mit 3 Werten, `pitch`, `roll`, `stall`, `vmax`, `track`) = Halt.
Für den Mover gelten weiter die Ketten in `drive` (dieselben Befehle); ein anderes Fahrzeug (der Quad des Roboter-Labors) nimmt `v` / `w`
(3D-Simulator: `main.quad_hook = Callable(v, w)` – dann steht der Mover). Ohne «Folge mir»: `{"on": false}`; MoveEye ohne Zusatzdatei: `null`.

**Fernsteuerung** (CONTROL-Protokoll, Gruppe `"Mover"`):

- Schalter `id: "mover_on"`: Mover an / aus. Wird in Motion Watch der zweite Knüppel bewegt und der Mover ist aus, schaltet
  Motion Watch ihn über genau diese `id` selbst ein. Darum bitte genau so nennen.
- Schieber `id: "mover_max"`: Höchstgeschwindigkeit in m/s (0,2–2,0), freiwillig.
- Beim Ausschalten fährt das Fahrzeug zurück an den Startplatz (Kamera wieder dort, wo sie ohne Mover steht).

**Hindernisse:** Das Fahrzeug soll nicht durch Häuser, Bäume oder Zelte fahren (3D-Simulator: mindestens 0,55 m Abstand, dann
`blocked: true`), und nicht aus der Welt hinaus.
