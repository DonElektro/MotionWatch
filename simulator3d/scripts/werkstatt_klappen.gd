extends RefCounted
## Werkstatt «Bauen»: einklappbare Bereiche (real-werkstatt-klappen, Besitzer 14.12.2026 21:47–22:07; wie MoveEye Teil 639wa).
## fold(parent, id, titel, offen) = UI.sub_fold mit Titel (Anzahl in Klammern); ab Werk «offen» des Aufrufers, danach merkt sich der
## Simulator den Zustand pro id (user://werkstatt_klappen.json – wie localStorage «mwbau-zu» in MoveEye). Weil jede Seite beim Neuzeichnen
## wieder fold() ruft, bleibt der Zustand erhalten. Gleiche ids wie MoveEye: g6-warn, g6-einzel, g6-platten, wu-nr-<gruppe>, wp-box, g-wire.

const UI = preload("res://scripts/ui_style.gd")
const PFAD := "user://werkstatt_klappen.json"

static var _m := {}
static var _geladen := false


static func _laden() -> void:
	if _geladen:
		return
	_geladen = true
	if FileAccess.file_exists(PFAD):
		var d = JSON.parse_string(FileAccess.get_file_as_string(PFAD))
		if d is Dictionary:
			_m = d


static func ist_offen(id: String, offen: bool) -> bool:
	_laden()
	return bool(_m[id]) if _m.has(id) else offen


static func merken(id: String, offen: bool) -> void:
	_laden()
	if _m.has(id) and bool(_m[id]) == offen:
		return
	_m[id] = offen
	var f := FileAccess.open(PFAD, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(_m))


static func vergessen() -> void:
	"""tests: back to the defaults"""
	_m = {}
	_geladen = true
	if FileAccess.file_exists(PFAD):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(PFAD))


static func fold(parent: Control, id: String, titel: String, offen: bool) -> VBoxContainer:
	var body := UI.sub_fold(parent, titel, ist_offen(id, offen))
	var mc: Control = body.get_meta("fold")
	mc.visibility_changed.connect(func(): merken(id, mc.visible))
	body.set_meta("wk", id)
	return body


static func offen(body: Control) -> bool:
	return (body.get_meta("fold") as Control).visible


static func erster_satz(s: String) -> Array:
	"""[first sentence, rest] – like the page (/^(.+?[.!?])\\s+(.*)$/)"""
	var re := RegEx.new()
	re.compile("^(.+?[.!?])\\s+([\\s\\S]+)$")
	var m := re.search(s)
	return [m.get_string(1), m.get_string(2)] if m != null else [s, ""]
