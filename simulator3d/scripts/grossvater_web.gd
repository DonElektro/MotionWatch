extends Node
## «Die Karte des Grossvaters» im Browser (Besitzer 29.11.2026): die Hauptszene (grossvater.tscn) der eigenen Web-Ausgabe
## (Vorlage «Grossvater Web», Merkmal «grossvater», Paket grossvater-web.zip, werkzeuge/sim_web_paket.py packen-grossvater).
## Das Spiel braucht die Welt des Simulators (main.gd: Bergtal, Licht, Himmel, Wetter, Figuren, Ton) - sie läuft unverändert;
## dazu kommt nur dieser kleine Knoten. Weg bleiben im Paket: die Verbindung zu MoveEye (web_demo.gd, web_moveeye.gd), das
## Roboter-Labor, die Werkstatt und Dateien, die das Spiel nie öffnet (export_presets.cfg, Liste dort).
## Adresse auf dem Webspace (MoveEye Teil 639zzzh, Ordner Grossvater/):  Grossvater/  = der Kapitelwähler (vorher die
## Heldenwahl, wenn keiner gespeichert ist), Grossvater/?kapitel=N = gleich Kapitel N (web.gd grossvater_args).
## Der Spielstand liegt wie im Simulator im Browser (user://, dasselbe Projekt: derselbe Speicher wie Sim/).
## Endet das Spiel (Pause → Beenden, «Zurück zum Menü», ✕ im Wähler), geht hier der Kapitelwähler wieder auf: das Spiel ist
## die ganze Seite. Im Simulator (Sim/) gibt es diesen Knoten nicht - dort bleibt alles wie bisher.
## Solange kein Kapitel läuft (Laden, Heldenwahl, Kapitelwähler), deckt ein dunkler Hintergrund (Ebene 110: über dem Bedienfeld
## und den Fenstern des Simulators, unter dem Bildschirm des Spiels 115 und dem Wähler 116) den Simulator zu.

const T = preload("res://scripts/i18n.gd")

const NOCHMAL_S := 1.5

var _t := -1.0
var _zeile := ""
var _decke: CanvasLayer = null


func _ready() -> void:
	_decke = CanvasLayer.new()
	_decke.name = "GrossvaterDecke"
	_decke.layer = 110
	add_child(_decke)
	var bg := ColorRect.new()
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.color = Color(0.03, 0.04, 0.06)
	bg.mouse_filter = Control.MOUSE_FILTER_STOP
	_decke.add_child(bg)
	var l := Label.new()
	l.name = "titel"
	l.text = T.t("Die Karte des Grossvaters")
	l.add_theme_font_size_override("font_size", 26)
	l.add_theme_color_override("font_color", Color(1, 0.88, 0.6, 0.55))
	l.set_anchors_preset(Control.PRESET_CENTER_TOP)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.grow_horizontal = Control.GROW_DIRECTION_BOTH
	l.position.y = 28
	_decke.add_child(l)


func decke_an() -> bool:
	return _decke != null and _decke.visible


static func aktiv() -> bool:
	"""die eigene Web-Ausgabe des Spiels (Merkmal «grossvater» der Vorlage «Grossvater Web»)"""
	return OS.has_feature("grossvater")


func _process(dt: float) -> void:
	var m = get_parent()
	var k = m.get("kit") if m != null else null
	if k == null or not is_instance_valid(k):
		return                                              # (bis der Autostart von kit_abenteuer.gd das Spiel geöffnet hat)
	if _decke != null:
		_decke.visible = not (k.running and str(k.phase) in ["spiel", "film", "pause", "ende"])
		var l := _decke.get_node_or_null("titel") as Label
		if l != null and _decke.visible:
			l.text = T.t("Die Karte des Grossvaters")          # (the language comes after _ready: web.gd, ?sprache / the browser)
	var z := ""                                             # a line in the console (tests: werkzeuge/grossvater_web_browser_test.py)
	if k.running and str(k.phase) in ["spiel", "film"]:
		z = "k%d" % int(k.kapitel)
	elif k.waehler_offen():
		z = "w"
	elif bool(k.get("_start_karte_offen")):
		z = "h"
	if z != "" and z != _zeile:
		if z == "w":
			print("Grossvater: Kapitelwähler offen (eigene Web-Seite)")
		elif z == "h":
			print("Grossvater: Heldenwahl offen (eigene Web-Seite)")
		else:
			print("Grossvater: Kapitel %d läuft (eigene Web-Seite)" % int(k.kapitel))
	_zeile = z
	if k.running or k.waehler_offen() or bool(k.get("_start_karte_offen")):
		_t = -1.0
		return
	if _t < 0.0:
		_t = NOCHMAL_S
	_t -= dt
	if _t > 0.0:
		return
	_t = -1.0
	var sb = m.get("spielbereich")
	if sb != null and sb.has_method("is_open") and sb.is_open():
		sb.close()                                          # («Zurück zum Menü» öffnet sonst das Menü «Spielen» des Simulators)
	k.grossvater({"kapitel": 0})
