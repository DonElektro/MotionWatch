extends Label
## Ton-Ausgang (Nr. sim-61): eine Zeile unter Licht & Ton → Lautsprecher, nur sichtbar, wenn der PC keinen Ton-Ausgang hat.
## Godot 4.3 fällt ohne Ton-Dienst und ohne Soundkarte still auf den Ersatz-Treiber «Dummy» zurück (eine Warnung im Protokoll,
## sonst nichts) und versucht es bis zum nächsten Start nicht mehr. Der Name des Treibers ist in GDScript nicht abfragbar, wohl
## aber die Liste der Ausgänge: mit einem Ausgang steht darin immer mehr als nur «Default». «auto_null» ist der Platzhalter von
## PulseAudio / PipeWire ohne Soundkarte.
## Im Browser gibt es keine Liste. MERKE Browser: neue Busse nur mit «AudioServer.bus_count += 1», nie mit add_bus():
## Godot 4.3 reiht einen mit add_bus() angehängten Bus auf der Web-Seite falsch ein (Platz -1), die Busse speisen sich dann im
## Kreis, und kein Ton erreicht den Lautsprecher. Test: werkzeuge/ton_ausgang_test.gd.

const T = preload("res://scripts/i18n.gd")
const TAKT := 3.0                      # s zwischen zwei Blicken, nur bei offenem Menü
var _t := 0.0


static func fehlt(geraete: PackedStringArray) -> bool:
	"""kein echter Ausgang in der Liste von AudioServer.get_output_device_list()"""
	for g in geraete:
		if g != "Default" and not g.contains("auto_null"):
			return false
	return true


static func fehlt_hier() -> bool:
	if OS.has_feature("web") or OS.has_feature("mobile") or DisplayServer.get_name() == "headless":
		return false                                     # keine Liste, bzw. ein Test ohne Bild und Ton
	return fehlt(AudioServer.get_output_device_list())


static func text_fehlt() -> String:
	return T.t("Kein Ton-Ausgang gefunden. Lautsprecher oder Kopfhörer anschliessen und den Simulator neu starten.")


static func anhaengen(parent: Control, ui) -> Label:
	var l: Label = ui.small("", ui.ORG)
	l.set_script(load("res://scripts/ton_ausgang.gd"))
	parent.add_child(l)
	parent.move_child(l, 0)
	return l


func _ready() -> void:
	name = "ton_ausgang"
	set_process(true)
	pruefen(fehlt_hier())


func pruefen(f: bool) -> void:
	visible = f
	text = text_fehlt() if f else ""


func _process(dt: float) -> void:
	_t -= dt
	if _t <= 0.0:
		_t = TAKT
		var p := get_parent() as Control
		if p != null and p.is_visible_in_tree():
			pruefen(fehlt_hier())
