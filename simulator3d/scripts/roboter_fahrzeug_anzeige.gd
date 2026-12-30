extends Node3D
## Roboter-Labor, Fahrzeuge: Anzeigen in der 3D-Welt (Besitzer 21.12.2026 Nr. 46) - gleiche Schnittstelle wie roboter_anzeige.gd
##   · Last je Rad: Balken über dem Berührpunkt (Länge = Last, 1 × Standlast = 25 cm), Farbe = Schlupf (grün ≤ 10 %,
##     orange ≤ 40 %, rot darüber = dreht durch / rutscht)
##   · Schwerpunkt (gelb) mit dem Lot (Schwerkraft und Beschleunigung) und die Stützfläche der Räder (grün, rot bei Kippgefahr)
##   · Ziel (Klick in die Welt) als Ring am Boden

const GRUEN := Color("#3fcf6b")
const ORANGE := Color("#f59a4a")
const ROT := Color("#ff2d2d")

var m                                  # roboter_fahrzeug_modell.gd
var show_load := true
var show_support := true
var margin := 0.0
var tipping := false
var goal = null
var _im: ImmediateMesh
var _mi: MeshInstance3D
var _com: MeshInstance3D
var _goal: MeshInstance3D


func _ready() -> void:
	_im = ImmediateMesh.new()
	_mi = MeshInstance3D.new()
	_mi.mesh = _im
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.vertex_color_use_as_albedo = true
	mat.no_depth_test = true
	_mi.material_override = mat
	_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_mi)
	_com = MeshInstance3D.new()
	var sm := SphereMesh.new()
	sm.radius = 0.025
	sm.height = 0.05
	_com.mesh = sm
	var cm := StandardMaterial3D.new()
	cm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	cm.albedo_color = Color("#ffd43b")
	cm.no_depth_test = true
	_com.material_override = cm
	add_child(_com)
	_goal = MeshInstance3D.new()
	var tm := TorusMesh.new()
	tm.inner_radius = 0.22
	tm.outer_radius = 0.27
	_goal.mesh = tm
	var gm := StandardMaterial3D.new()
	gm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	gm.albedo_color = Color("#3b8cff")
	_goal.material_override = gm
	_goal.visible = false
	add_child(_goal)


static func schlupf_farbe(s: float) -> Color:
	s = absf(s)
	if s <= 0.1:
		return GRUEN
	if s <= 0.4:
		return ORANGE
	return ROT


func update_all() -> void:
	if m == null or not m.built_ok or _im == null:
		return
	margin = float(m.kipp_reserve)
	tipping = bool(m.kipp_warnung)
	_im.clear_surfaces()
	scale = Vector3.ONE * float(m.g)                     # (drawn in the measures of the small vehicle)
	var c: Vector3 = (m.com() as Vector3) / float(m.g)
	_com.visible = show_support
	_com.position = c
	var any := false
	var st: float = m.static_last()
	if show_load:
		for w in m.raeder:
			if not bool(w["kontakt"]):
				continue
			if not any:
				_im.surface_begin(Mesh.PRIMITIVE_LINES)
				any = true
			var pc: Vector3 = w["pc"]
			var top: Vector3 = pc + Vector3.UP * (float(m.r()) * 2.0 + 0.05)
			var col := schlupf_farbe(float(w["schlupf"]))
			var ln := clampf(float(w["fn"]) / maxf(st, 1.0), 0.0, 3.0) * 0.25
			for k in [-0.01, 0.0, 0.01]:
				_im.surface_set_color(col)
				_im.surface_add_vertex(top + Vector3(k, 0, 0))
				_im.surface_set_color(col)
				_im.surface_add_vertex(top + Vector3(k, ln, 0))
	if show_support:
		if not any:
			_im.surface_begin(Mesh.PRIMITIVE_LINES)
			any = true
		var col2 := ROT if tipping else GRUEN
		var poly: PackedVector2Array = m.stuetz
		var y: float = (m.lot as Vector3).y + 0.01
		for i in range(poly.size() - 1):
			_im.surface_set_color(col2)
			_im.surface_add_vertex(Vector3(poly[i].x, y, poly[i].y))
			_im.surface_set_color(col2)
			_im.surface_add_vertex(Vector3(poly[i + 1].x, y, poly[i + 1].y))
		_im.surface_set_color(Color("#ffd43b"))
		_im.surface_add_vertex(c)
		_im.surface_set_color(Color("#ffd43b"))
		var lt: Vector3 = m.lot
		if lt.distance_to(c) > 1.5:                      # (hard braking / jump: the plumb line would run far away)
			lt = c + (lt - c).normalized() * 1.5
		_im.surface_add_vertex(lt)
	if m.has_method("kraft_linien"):                      # Wanderwagen: Zug / Druck und Stützlast an der Kupplung
		for kl in m.kraft_linien():
			if not any:
				_im.surface_begin(Mesh.PRIMITIVE_LINES)
				any = true
			for kv in [kl[0], kl[1]]:
				_im.surface_set_color(kl[2])
				_im.surface_add_vertex(kv)
	if any:
		_im.surface_end()
	_goal.visible = goal != null
	if goal != null:
		_goal.position = (goal as Vector3) / float(m.g) + Vector3(0, 0.02, 0)


func currents() -> Dictionary:
	return {"total": float(m.total_current), "koerper": 0.0, "beine": float(m.total_current), "rest": 0.0}


func top_loads(_k: int) -> Array:
	return []
