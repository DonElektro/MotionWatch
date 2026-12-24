extends Node3D
## Bergtal frei, Maggie und Umgebung des Hospizes im Stil von Kapitel 7 (Besitzer 24.12.2026, 12:32; Plan docs/landschaft/PLAN_BERGTAL.md).
## NUR das Fenster des Spielers. Die Kameras von MoveEye sehen genau dasselbe wie vorher:
##   * Licht: eigene Umgebung an m.view_cam, eine Kopie von main.env, jedes Bild abgeglichen; danach werden nur in der Kopie Farbe und
##     Stärke des Umgebungslichts, Belichtung und Farbe des Dunstes verschoben (Faktoren, keine festen Werte: Wetter, Nebelmeer,
##     Stimmungen und Maggies Nebel bleiben). Dichte und Höhe des Nebels, die Sonne und main.env fasst dieser Teil nicht an.
##   * Grün: fenster_ton.gdshaderinc im Boden und in den Büscheln, wirkt nur in Kameras mit der Ebene 128 (main.HELPER_LAYER).
##   * Blumen und Büschel dazu: bergtal_stil_flora.gd, Ebene 128, nie näher als 26 m am Lagerplatz.
##   * Hinter dem Berg (keine Sonne) etwas mehr Umgebungslicht; im Winter bei Sonne etwas knapper belichtet (Schnee war reinweiss).
## Voll bei klarem Wetter, null bei Regen, Nebel, Schneefall, Nacht und in Räumen. Aus bei Lite, «einfach», Web, MW_STIL=alt, wenn ein
## Kapitel (kit) oder der Horror-Modus läuft und im Fotomodus. Werte je Jahreszeit: TAFEL (Winter: nur die Schatten etwas blauer).
## Angelegt von bergtal.gd _build (hängt am Tal und geht mit ihm).

const Quality = preload("res://scripts/quality.gd")
const Texturen = preload("res://scripts/bergtal_texturen.gd")
const Flora = preload("res://scripts/bergtal_stil_flora.gd")

# umg: ambient light × · bel: exposure × · farbe, farb_k: its colour towards … · dunst, dunst_k: haze colour towards … (× day light) ·
# satt, ton: the green in the window, how far towards which colour (fenster_ton.gdshaderinc) · blumen, halme: how many more
# flowers and tufts (0 = none) · berg: more ambient light where a mountain hides the sun × · schnee: exposure × in full sun
const TAFEL := {
	"fruehling": {"umg": 1.25, "bel": 1.03, "farbe": Color(0.74, 0.78, 0.8), "farb_k": 0.4, "dunst": Color(0.78, 0.81, 0.82), "dunst_k": 0.35,
		"satt": 0.55, "ton": Vector3(0.72, 1.4, 0.22), "blumen": 1.0, "halme": 1.0, "berg": 1.5, "schnee": 1.0},
	"sommer": {"umg": 1.25, "bel": 1.02, "farbe": Color(0.88, 0.79, 0.64), "farb_k": 0.55, "dunst": Color(0.87, 0.82, 0.71), "dunst_k": 0.45,
		"satt": 0.6, "ton": Vector3(0.86, 1.31, 0.17), "blumen": 1.0, "halme": 1.0, "berg": 1.5, "schnee": 1.0},
	"herbst": {"umg": 1.35, "bel": 1.05, "farbe": Color(0.93, 0.77, 0.58), "farb_k": 0.6, "dunst": Color(0.9, 0.8, 0.65), "dunst_k": 0.4,
		"satt": 0.55, "ton": Vector3(1.3, 1.05, 0.2), "blumen": 0.0, "halme": 0.8, "berg": 1.5, "schnee": 1.0},
	"winter": {"umg": 1.0, "bel": 1.0, "farbe": Color(0.5, 0.66, 1.0), "farb_k": 0.22, "dunst": Color(0.72, 0.74, 0.78), "dunst_k": 0.0,
		"satt": 0.0, "ton": Vector3.ONE, "blumen": 0.0, "halme": 0.0, "berg": 1.0, "schnee": 0.72},
}
const WETTER := {"clear": 1.0, "cloudy": 0.4}
# rooms (bergtal_orte.gd building(), local coordinates): lamps, candles and stoves keep their light
const RAEUME := {"huette": [Vector3(-4.5, -0.3, -3.75), Vector3(4.5, 5.0, 3.75)], "biwak": [Vector3(-1.4, -0.3, -1.6), Vector3(1.4, 2.4, 1.6)],
	"kapelle": [Vector3(-2.5, -0.3, -3.5), Vector3(2.5, 4.5, 3.5)], "hospiz": [Vector3(-10, -0.3, -6), Vector3(10, 7.0, 6)],
	"sennerei": [Vector3(-3.5, -0.3, -2.5), Vector3(3.5, 3.5, 2.5)], "bunker": [Vector3(-4.5, -0.3, -16), Vector3(4.5, 3.0, 0.0)],
	"baracke": [Vector3(-6, -0.3, -3), Vector3(6, 3.4, 3)], "hoehle": [Vector3(-2.2, -0.5, -11), Vector3(2.2, 3.0, 0.0)],
	"seilbahn": [Vector3(-1.5, -0.3, -1.3), Vector3(1.5, 2.6, 1.3)], "seilbahn_oben": [Vector3(-1.5, -0.3, -1.3), Vector3(1.5, 2.6, 1.3)]}

static var test_aus := false           # tools and tests: the picture as before

var bt
var m
var flora: Node3D = null
var kraft := 0.0                       # 0 … 1: how strong the style is now
var _da := false                       # possible at all (0.5 s check)
var _pruef_t := 0.0
var _umg: Environment = null
var _props: Array = []
var _gruen := -1.0


static func anlegen(bt_) -> Node3D:
	if bt_.lite or Quality.lite() or OS.get_environment("MW_STIL") == "alt":
		return null
	var o: Node3D = load("res://scripts/bergtal_stil.gd").new()
	o.name = "bergtal_stil"
	o.bt = bt_
	o.m = bt_.m
	o.process_priority = 1000                                  # after main, weather, viewpoints, Maggie: copy what holds in this picture
	bt_.tal.add_child(o)
	return o


func moeglich() -> bool:
	"""is the style allowed now (weather and hour only change its strength)"""
	if test_aus or m == null or m.env == null or m.view_cam == null or Quality.lite() or str(m.quality) == "simple" or not Texturen.relief_on(m):
		return false
	if m.kit != null and bool(m.kit.running):                  # the chapters have their own light
		return false
	if m.horror != null and (bool(m.horror.running) or str(m.horror.phase) in ["intro", "night", "morning", "ending", "clips"]):
		return false
	return m.zwilling == null or m.zwilling.get("fm") == null or not bool(m.zwilling.fm.on)      # (photo world of the owner)


func innen(wp: Vector3) -> bool:
	if bt.orte == null:
		return false
	var p: Vector3 = bt.V(wp)
	for k in RAEUME:
		if bt.orte._xf.has(k):
			var q: Vector3 = (bt.orte._xf[k] as Transform3D).affine_inverse() * p
			if AABB(RAEUME[k][0], RAEUME[k][1] - RAEUME[k][0]).has_point(q):
				return true
	return false


func ziel() -> float:
	if m.is_dark() or innen(m.view_cam.global_position):
		return 0.0
	return float(WETTER.get(str(m.weather), 0.0))


func tafel() -> Dictionary:
	return TAFEL.get(str(bt.season), TAFEL["sommer"])


func sofort() -> void:
	"""tools / tests: no fading in"""
	_pruef_t = 0.0
	_da = moeglich()
	kraft = ziel() if _da else 0.0
	_process(0.0)


func _process(dt: float) -> void:
	if bt == null or m == null or bt.tal == null or not is_instance_valid(bt.tal):
		return
	_pruef_t -= dt
	if _pruef_t <= 0.0 or test_aus:
		_pruef_t = 0.5
		_da = moeglich()
	if not _da or (m.kit != null and bool(m.kit.running)):
		aus()
		return
	kraft = move_toward(kraft, ziel(), dt * 0.5)
	var el: float = m.sun_pos().x
	var k := kraft * smoothstep(-1.0, 6.0, el)
	_flora_setzen()
	_gruen_setzen(k)
	if k <= 0.001:
		_licht_aus()
		return
	_licht(k, el)


func aus() -> void:
	kraft = 0.0
	_licht_aus()
	_gruen_setzen(0.0)
	if flora != null and is_instance_valid(flora):
		flora.weg()
		flora = null


func _exit_tree() -> void:
	aus()


# ---- light ---------------------------------------------------------------------------------------------------------------------
func _licht_aus() -> void:
	if _umg != null and m != null and is_instance_valid(m) and is_instance_valid(m.view_cam) and m.view_cam.environment == _umg:
		m.view_cam.environment = null
	_umg = null


func _licht(k: float, el: float) -> void:
	if m.view_cam.environment != null and m.view_cam.environment != _umg:        # somebody else gave the window its own surroundings
		return
	if _umg == null:
		_umg = m.env.duplicate()                               # (the sky itself stays the common one)
	if _props.is_empty():
		for e in _umg.get_property_list():
			if int(e["usage"]) & PROPERTY_USAGE_STORAGE and not str(e["name"]) in ["resource_name", "resource_path", "script", "resource_local_to_scene"]:
				_props.append(str(e["name"]))
	for p in _props:
		var v = m.env.get(p)
		if _umg.get(p) != v:
			_umg.set(p, v)
	var w := tafel()
	var tag := clampf((el + 6.0) / 18.0, 0.0, 1.0)             # like main._update_sky
	_umg.ambient_light_energy = m.env.ambient_light_energy * lerpf(1.0, float(w["umg"]) * lerpf(1.0, float(w["berg"]), float(m.sun_behind_hills())), k)
	_umg.ambient_light_color = (m.env.ambient_light_color as Color).lerp(w["farbe"], float(w["farb_k"]) * k)
	_umg.tonemap_exposure = m.env.tonemap_exposure * lerpf(1.0, float(w["bel"]) * lerpf(1.0, float(w["schnee"]), clampf(m.sun.light_energy, 0.0, 1.0)), k)
	var d: Color = w["dunst"]
	var hell := 0.05 + 0.95 * tag
	_umg.fog_light_color = (m.env.fog_light_color as Color).lerp(Color(d.r * hell, d.g * hell, d.b * hell), float(w["dunst_k"]) * k)
	if m.view_cam.environment == null:
		m.view_cam.environment = _umg


# ---- green, flowers ------------------------------------------------------------------------------------------------------------
func boden_mats() -> Array:
	"""ground (also the copy with the rooms cut out) and tufts of the near field"""
	var out := []
	for cell in bt._chunk_mi:
		var mt = (bt._chunk_mi[cell][0] as MeshInstance3D).material_override if is_instance_valid(bt._chunk_mi[cell][0]) else null
		if mt is ShaderMaterial and not out.has(mt):
			out.append(mt)
	var nah = bt.tal.get_node_or_null("boden_nah")
	if nah != null and nah.get("_mat_g") != null:
		out.append(nah._mat_g)
	if flora != null and is_instance_valid(flora):
		out.append(flora._mat_h)
	return out


func _gruen_setzen(k: float) -> void:
	if absf(k - _gruen) < 0.01 and not (k == 0.0 and _gruen != 0.0):
		return
	var w := tafel()
	_gruen = k
	for mt in boden_mats():
		mt.set_shader_parameter("fenster_satt", float(w["satt"]) * k)
		mt.set_shader_parameter("fenster_ton", w["ton"])


func _flora_setzen() -> void:
	if flora != null or float(tafel()["blumen"]) + float(tafel()["halme"]) <= 0.0:
		return
	var nah = bt.tal.get_node_or_null("boden_nah")
	if nah == null:
		return
	flora = Flora.new()
	bt.tal.add_child(flora)
	flora.aufsetzen(bt, nah, float(tafel()["blumen"]), float(tafel()["halme"]))
	_gruen = -1.0                                              # (its tufts get the colour too)
