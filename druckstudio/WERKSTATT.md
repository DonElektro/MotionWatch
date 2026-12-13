# DruckStudio ↔ Werkstatt (MoveEye Sim)

Stand 0.2.2 – Schnittstelle; ab MoveEye 4.86.0 / Sim 3.99.0 eingebaut («Bauen» → Drucken → «Platte zusammenstellen» → «An DruckStudio senden»). Bis 0.2.1 nur Beschreibung und Vorschlag. Der Knopf im Simulator ist **noch nicht eingebaut** (das wäre ein
Simulator-Release, eigene Spur «Sim»); der Einbau folgt erst nach Rückfrage beim Besitzer.

## Schnittstelle

**Ab 0.2.2 aus dem Browser (MoveEye-Webseite vom Pi):** DruckStudio beantwortet die Vorabfrage `OPTIONS` nur für Adressen aus
Einstellungen → «MoveEye-Adresse» (dazu immer `http://localhost:<port>` / `http://127.0.0.1:<port>`) mit
`Access-Control-Allow-Origin: <genau diese Adresse>`, `Access-Control-Allow-Headers: Content-Type, X-DruckStudio`,
`Access-Control-Allow-Methods: GET, POST, OPTIONS` und `Access-Control-Allow-Private-Network: true` (Chrome, Pi → localhost).
Andere Seiten: 403, nie `*`. Der Simulator (Godot) braucht das nicht.

DruckStudio läuft auf demselben Laptop wie der Simulator und hört nur auf `127.0.0.1`.

```
POST http://localhost:5180/api/auftrag
Kopfzeilen:  Content-Type: application/json
             X-DruckStudio: 1          (Pflicht – Schutz gegen fremde Webseiten)
Inhalt:      {
               "name":  "Kamerahalter v6",        Name des Auftrags (höchstens 80 Zeichen)
               "stl":   "<STL als base64>",        ODER  "pfad": "C:\\…\\teil.stl"  (nur .stl / .3mf)
               "menge": 2,                         1 … 50 (Kopien auf der Platte)
               "herkunft": "werkstatt",            erscheint in der Auftragsliste (frei)
               "oeffnen": true                     Browser auf der Auftragsseite öffnen (Standard: ja)
             }
             statt "stl" auch "datei_b64" + "datei_name" (z. B. "teil.3mf")

Mehrere Teile auf eine Platte (ab 0.2.0, «Platte zusammenstellen»):
             {
               "name": "Gehäuse v6 – alle Teile",
               "teile": [ {"name": "Deckel", "pfad": "C:\\…\\deckel.stl", "menge": 1},
                          {"name": "Clip",   "stl": "<base64>",            "menge": 4} ],   höchstens 60 Teile, Menge 1 … 50
               "herkunft": "werkstatt", "oeffnen": true
             }
             DruckStudio verteilt alles auf das X2D-Bett (weitere Platten, wenn es nicht passt) und zeigt die Draufsicht.
             In der Antwort steht unter "auftrag" → "anordnung" → "platten" die Verteilung, unter "zu_gross" was nicht passt.
Antwort 200: {"ok": true, "id": "20261213-153012-a1b2c3", "url": "http://localhost:5180/#auftrag=…", "auftrag": {…}}
Fehler:      {"ok": false, "fehler": "…"}  (400 Eingabe, 403 Kopfzeile/Host fehlt)
```

Wichtig:

- Der Auftrag wird nur **angelegt** (Status «neu»). Slicen und Drucken passieren erst auf der Seite in DruckStudio –
  **Drucken nie ohne Klick des Besitzers** (die API hat keinen Weg zum automatischen Drucken).
- Läuft DruckStudio nicht, kommt keine Verbindung zustande → der Simulator zeigt einen Hinweis («DruckStudio starten»).
- Abfragen, ob DruckStudio läuft: `GET http://localhost:5180/api/info` → `{"ok": true, "version": "0.1.0", …}`.
- Auftrag abfragen: `GET /api/auftrag/<id>` (Status: neu, slicen, bereit, gesperrt, fehler, senden, gesendet).

## Vorschlag: Knopf «🖨 Drucken» in der Werkstatt (simulator3d)

Ort: in der Werkstatt beim gewählten Gehäuse-Teil (gleiche Leiste wie die bestehenden Teil-Knöpfe), gleiches Aussehen wie
die anderen Knöpfe, Texte in de / fr / it / rm / en.

Ablauf beim Klick:

1. `GET /api/info` mit kurzem Zeitlimit (1 s). Keine Antwort → Meldung «DruckStudio läuft nicht – auf dem Laptop
   DruckStudio starten» mit ×.
2. STL des gewählten Teils nehmen (die Werkstatt hat sie bereits in `simulator3d/inhalte/gehaeuse/…` bzw. aus dem
   Gehäuse-Paket) und als `pfad` schicken (spart base64); liegt sie nur im Speicher, als `stl` (base64).
3. `POST /api/auftrag` mit `name` = Teilname + Gehäuse-Version (z. B. «Deckel v6.3.2»), `menge` aus einem kleinen
   Zahlenfeld (Standard 1), `herkunft` = «werkstatt».
4. Antwort `ok` → kurze Meldung «An DruckStudio übergeben» (der Browser öffnet die Auftragsseite von selbst).

Godot-Skizze (GDScript 4, `HTTPRequest`):

```gdscript
func _an_druckstudio(name: String, stl_pfad: String, menge: int) -> void:
	var http := HTTPRequest.new()
	add_child(http)
	http.timeout = 5.0
	http.request_completed.connect(func(result, code, _h, body):
		http.queue_free()
		if result != HTTPRequest.RESULT_SUCCESS:
			_meldung(tr("DruckStudio läuft nicht – auf dem Laptop starten"))
		elif code != 200:
			_meldung(JSON.parse_string(body.get_string_from_utf8()).get("fehler", "Fehler"))
		else:
			_meldung(tr("An DruckStudio übergeben")))
	var daten := JSON.stringify({"name": name, "pfad": ProjectSettings.globalize_path(stl_pfad),
		"menge": menge, "herkunft": "werkstatt"})
	http.request("http://127.0.0.1:5180/api/auftrag",
		["Content-Type: application/json", "X-DruckStudio: 1"], HTTPClient.METHOD_POST, daten)
```

Offen für den Einbau (Rückfrage): Port fest 5180 oder in den Simulator-Einstellungen; Knopf nur unter Windows zeigen
oder überall (auf dem Pi läuft DruckStudio nicht); Menge-Feld ja/nein.
