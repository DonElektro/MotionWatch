# PS5-Brücke – Schnittstelle (MoveEye · Simulator · Brücke)

Stand 19.12.2026, Auftrag «PS5-Brücke» (Besitzer, bestätigt mit dem Codewort).

## Entscheide des Besitzers (wörtlich)

- «Ich möchte das Live Bild vom Spiel zum Training von Move I verwenden. D.h. ich möchte das Live Bild in Movie integrieren.»
- «Ich möchte gerne Weg B einschlagen» (Remote Play mit chiaki-ng, kleines Tool macht daraus Bild für MoveEye, keine Hardware).
- «Der übersetze soll es auf dem Laptop laufen Und das ganze soll hier umgesetzt werden. Bitte die aktuelle Version von Movie dazu studieren, dass die Schnittstellen auch sicher passen.»
- «Der auf dem Laptop läuft Windows ich hab dort auch schon den Simulator installiert.»
- «Am liebsten will ich die ganze Steuerung wenn der Controller mit dem Move I verbunden ist über Remote play weitergeben so wie irgendwie möglich ist…»
- Fragebogen: Umschalten = «Tastenkombi am Controller (Empfohlen)» · Kopf = «Nein, Kopf bleibt still (Empfohlen)» ·
  Bild = «Wir fangen mit deinen Empfehlungen an, aber es soll einstellbar sein» (Start 720p, 10 fps) · Wer = «Du hier (mit Helfern)».
- «Das Windows du soll auch gleich im Simulator integriert sein so dass die Funktion automatisch aktiviert werden kann, wenn Movie mit dem Simulator verbunden ist…»
- Plan bestätigt: Übersetzer als Beilage des Simulators, vom Simulator gestartet/gestoppt; Bild im Simulator-Modus als Simulator-Kamera;
  Steuerung über eigenen schnellen Kanal (~60/s); Einstellungen (An/Aus, Auflösung, fps) als Karte im Simulator;
  ein Sim-Release und ein MoveEye-Release (gebündelt, volles CI), nacheinander.

## Teile

| Teil | Wo | Aufgabe |
|---|---|---|
| Brücke | `simulator3d/beilagen/ps5_bruecke/` (Python, als `ps5_bruecke.exe` gebaut) | Fenster von chiaki-ng aufnehmen → JPEG; Steuerpakete empfangen → virtueller Controller (ViGEmBus, DS4) |
| Simulator | `simulator3d/scripts/ps5_bruecke.gd` + Karte | Brücke starten/stoppen, Einstellungen, Bild als Kamera an MoveEye, Zugang (Port + Schlüssel) an MoveEye melden |
| MoveEye | Teil `639zzzzzzzzx_controller_pi.py` (+ neuer Teil, falls nötig) | Modus «🎮 An PS5 durchreichen»: Tastenkombi, Vibration, alle Eingaben per UDP an die Brücke, Kopf bleibt still |

## 1. Simulator ↔ Brücke (nur 127.0.0.1)

Start: `ps5_bruecke.exe --port-bild 8772 --port-steuer 8771 --schluessel <16 hex> --breite 1280 --hoehe 720 --fps 10 --fenster "chiaki"`
Der Simulator erzeugt den Schlüssel bei jedem Start der Brücke neu (Zufall, nie gespeichert, nie im Protokoll).

HTTP der Brücke (nur 127.0.0.1:8772):
- `GET /status` → `{"v":1,"ok":true,"fenster":true|false,"fps":9.8,"bild":[1280,720],"steuer":{"pakete":1234,"letztes_ms":16,"pad":"ok"|"kein_vigem"|"aus"},"fehler":""}`
- `GET /frame.jpg` → neuestes Bild (JPEG, Qualität 80). Ohne chiaki-Fenster: graues Testbild mit Text «PS5: chiaki-ng nicht gefunden».
- `GET /stream.mjpg` → dasselbe als MJPEG (multipart/x-mixed-replace), für Tests und als Notweg für MoveEye (`url:`-Quelle).
- `POST /einstellungen` `{"breite","hoehe","fps"}` → ändert ohne Neustart.
- `POST /ende` → beendet sauber (gibt den virtuellen Controller frei).

## 2. MoveEye → Brücke: Steuerkanal (UDP, LAN)

- Ziel: Host = Host aus `sim_url` (der Laptop), Port und Schlüssel aus der Simulator-Antwort (unten).
- Takt: bei Änderung sofort, sonst 20/s als Lebenszeichen; höchstens 125/s.
- Paket (UTF-8 JSON, < 512 Byte):
  `{"v":1,"k":"<schluessel>","n":<laufende Nummer>,"lx":-1..1,"ly":-1..1,"rx":-1..1,"ry":-1..1,"l2":0..1,"r2":0..1,"b":<Bitfeld>}`
- Bitfeld `b` (Bit = Taste gedrückt): 0 ✕ · 1 ○ · 2 □ · 3 △ · 4 L1 · 5 R1 · 6 L3 · 7 R3 · 8 Create/Share · 9 Options · 10 PS ·
  11 Touchpad-Klick · 12 ↑ · 13 ↓ · 14 ← · 15 →
- Die Brücke nimmt nur Pakete mit richtigem Schlüssel und steigender Nummer. **Sicherheit:** kommt 500 ms kein gültiges Paket,
  stellt die Brücke alles auf Ruhe (Sticks Mitte, nichts gedrückt).
- Die Tastenkombi zum Umschalten (PS + Options 1 s halten) wird **nicht** weitergegeben.

## 3. Simulator → MoveEye (bestehender Kanal, Antwort auf `/state`)

Neues Feld in der Welt-Antwort (`world_reply`, `simulator3d/schnittstelle.json` nachtragen):
`"ps5": {"an": true, "bereit": true|false, "port": 8771, "k": "<schluessel>", "fenster": true|false, "fps": 9.8}`
- Fehlt das Feld oder `an` ist false → MoveEye bietet das Durchreichen nicht an (Kombi zeigt kurz «PS5-Brücke aus»).
- Der Schlüssel erscheint in MoveEye nie im Protokoll, auf einer Seite oder in einer Datei.

## 4. Bild an MoveEye

Im Simulator-Modus holt MoveEye die Kamerabilder wie bisher vom Simulator. Ist «Bild von der PS5» an, liefert der Simulator für
die **Kopfkamera** (`sim:0`) das Bild der Brücke statt der 3D-Welt (Weitwinkel und Wärmebild bleiben 3D-Welt). Auflösung/fps
aus der Karte (ab Werk 1280 × 720, 10 fps).

## 5. Verhalten in MoveEye

- Kombi PS + Options 1 s halten: Durchreichen an ⇄ aus. Bestätigung: an = 2 × kurz vibrieren + Lichtleiste blau; aus = 1 × lang + Lichtleiste wie vorher.
- Während «an»: keine MoveEye-Aktion vom Controller (Kopf bleibt still, kein Licht/Foto …), alles geht an die Brücke.
- Wechselt die Verbindung zum Simulator weg (oder `ps5.an` false), schaltet MoveEye selbst auf «aus» (1 × lang vibrieren).
- Anzeige im Bereich «🎮 Game-Controller»: Zustand «Durchreichen an PS5: an/aus/nicht verfügbar», Pakete/s. Texte de/fr/it/rm/en.

## Versionen und Reihenfolge (Besitzer 19.12.2026 23:52)

- Sim **3.109.0**, MoveEye **5.11.0**.
- Vor dem Integrieren origin/main mergen; veröffentlichen erst, wenn MoveEye 5.10.0 (Panorama) durch ist (ca. 00:45).

## Linux-Fassung (Sim 3.110.0, Besitzer 20.12.2026)

Fragebogen 20.12.2026 (wörtlich): «Ja, gleiche Funktionen wie Windows (Empfohlen)» · «Nach Sim 3.109.0 als eigene Sim-Version
(Empfohlen)» · Anzeige: «Weiss nicht – beides unterstützen (Empfohlen)» · Wer: «Du hier (mit Helfern) (Empfohlen)».

- Abschnitte 1 und 2 gelten unverändert (gleicher Aufruf, gleiche HTTP-Antworten, gleiches UDP-Paket; ly / ry roh wie DualSense,
  +1 = unten). Einziger Zusatz: `/status` `"pad"` kann auf Linux `"kein_uinput"` sein (kein Schreibrecht auf /dev/uinput, Brücke
  läuft weiter); `"fehler"` nennt auf Linux auch den Grund, warum kein Bild geht (z. B. Wayland ohne Bildschirmfreigabe).
- Paket: `MoveEyeSim3D/ps5_bruecke.x86_64` + `ps5_bruecke_LIESMICH.md` + `60-moveeye-ps5-bruecke.rules` (oben im Ordner, weil
  moveeye-hp-update nur dort einspielt). Bild: X11 direkt (python-xlib / mss), Wayland über XWayland oder Portal + PipeWire.
  Pad: uinput, «Sony Interactive Entertainment Wireless Controller» 054c:09cc (DS4), Belegung wie hid-sony.
