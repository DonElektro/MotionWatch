extends Node3D
## Mehr Blumen und Büschel im Bergtal für das Fenster des Spielers (bergtal_stil.gd, Besitzer 24.12.2026): Blumen in Flecken auf den Wiesen, Büschel in
## den Lücken, um die Kamera herum, Felder von 12 m wie boden_nah.gd (dessen Büschel, Blumen und Steine bleiben unverändert). Alles auf Ebene 128
## (main.HELPER_LAYER): die Kameras von MoveEye sehen nichts davon; kein Schatten (auch der wäre in ihrem Bild) und nie näher als
## FREI m am Lagerplatz. Jedes Feld ist aus seinem Ort berechnet (immer gleich).

const Streu = preload("res://scripts/boden_streu.gd")
const Nah = preload("res://scripts/boden_nah.gd")
const FELD := 12.0
const T := 4
const FREI := 26.0
const WEIT := {"medium": 36.0, "high": 48.0}
const JE_M2 := 2.2                     # flowers: tries per m² (most fall away outside the patches)
const HALME := {"medium": 2.8, "high": 3.6}   # tufts per m² besides those of boden_nah.gd

var bt
var m
var nah
var BT
var menge := 1.0
var halme := 1.0
var felder := {}
var offen: Array = []
var n_blumen := 0
var n_halme := 0
var _mat: ShaderMaterial
var _mat_h: ShaderMaterial
static var _sh: Shader = null
var _letzte := Vector2(1e9, 1e9)
var _weit := 36.0
var _wind := -1.0
var _nz: FastNoiseLite


func aufsetzen(bt_, nah_, menge_: float, halme_: float) -> void:
	bt = bt_
	m = bt.m
	nah = nah_
	BT = bt.get_script()
	menge = menge_
	halme = halme_ * float(HALME.get(str(m.quality), HALME["high"]))
	name = "bergtal_stil_flora"
	_weit = float(WEIT.get(str(m.quality), WEIT["high"]))
	_nz = FastNoiseLite.new()
	_nz.seed = 411
	_nz.frequency = 1.0 / 30.0
	_mat = ShaderMaterial.new()
	if _sh == null:                                            # matt: stems and petals mirrored the sky (blue-grey)
		_sh = Shader.new()
		_sh.code = (load("res://shaders/blumen_streu.gdshader") as Shader).code.replace("ROUGHNESS = 0.75;", "ROUGHNESS = 1.0;\n	SPECULAR = 0.04;") \
				.replace("vec3 c = pow(COLOR.rgb, vec3(2.2));", "vec3 c = pow(COLOR.rgb, vec3(2.2));\n	if (c.g > c.r && c.g > c.b) { c = mix(vec3(dot(c, vec3(0.3, 0.55, 0.15))), c, 0.55) * 1.4; }")     # (stems: dark posts otherwise)
	_mat.shader = _sh
	_mat.set_shader_parameter("noise_tex", m.noise_tex)
	_mat.set_shader_parameter("fade_far", _weit)
	_mat_h = nah._mat_g.duplicate()
	_mat_h.set_shader_parameter("fade_far", _weit)
	Streu.weather_mats(m, [_mat, _mat_h], true)


func weg() -> void:
	if m != null and is_instance_valid(m):
		for mt in [_mat, _mat_h]:
			m.ground_mats.erase(mt)
			if m.get("wind_fx") != null:
				m.wind_fx.blade_mats.erase(mt)
	queue_free()


func _process(_dt: float) -> void:
	if bt == null or not is_instance_valid(bt.tal) or not is_instance_valid(nah) or m.view_cam == null:
		return
	if absf(float(m.wind) - _wind) > 0.5:
		_wind = float(m.wind)
		_mat.set_shader_parameter("wind", maxf(_wind, 0.01))
		_mat_h.set_shader_parameter("wind", maxf(_wind, 0.01))
	var lp: Vector3 = bt.tal.global_transform.affine_inverse() * m.view_cam.global_position
	var c := Vector2(lp.x, lp.z)
	if c.distance_to(_letzte) > 2.0:
		_letzte = c
		var will: Array = nah._wanted(c, _weit)
		for k in felder.keys():
			if ((Vector2(k) + Vector2(0.5, 0.5)) * FELD).distance_to(c) > _weit + FELD * 1.6:
				for n in felder[k]:
					(n as Node).queue_free()
				felder.erase(k)
		offen = will.filter(func(k): return not felder.has(k))
		offen.sort_custom(func(a, b): return ((Vector2(a) + Vector2(0.5, 0.5)) * FELD).distance_squared_to(c) > ((Vector2(b) + Vector2(0.5, 0.5)) * FELD).distance_squared_to(c))
	var n := 4 if offen.size() > 20 else 1
	while n > 0 and not offen.is_empty():
		_feld(offen.pop_back())
		n -= 1


func alles_jetzt() -> void:
	"""tools / tests: all the missing cells at once"""
	_letzte = Vector2(1e9, 1e9)
	_process(0.0)
	while not offen.is_empty():
		_feld(offen.pop_back())


func am_pass(x: float, z: float) -> bool:
	"""round the Hospiz: no trees stand there, but the map calls it forest (bare brown ground). Free: house, way to the door, parking,
	road, mule track"""
	var p := Vector2(x, z)
	var d: Vector2 = (p - BT.HOSPICE).abs()
	if p.distance_to(BT.HOSPICE) > 95.0 or (d.x < 9.0 and d.y < 13.0) or (d.y < 3.0 and x > BT.HOSPICE.x and x < BT.HOSPICE.x + 22.0):
		return false
	if p.distance_to(BT.PARKINGS[0][0]) < 20.0 or bt._near_way(x, z, 4.0):
		return false
	var sm: Array = bt.Orte.SAUM
	for i in range(sm.size() - 1):
		if Geometry2D.get_closest_point_to_segment(p, sm[i], sm[i + 1]).distance_to(p) < 1.6:
			return false
	return true


func _farbe(x: float, z: float) -> Color:
	var c: Color = nah._col(x, z)
	if c.g < 0.4 and am_pass(x, z):
		return Color(0.4, 0.47, 0.2, c.a)
	return c


func _feld(key: Vector2i) -> void:
	felder[key] = []
	var x0 := key.x * FELD
	var z0 := key.y * FELD
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(key) ^ 0x2b7e
	var art := []                                              # zone, height, forest, stream on a 3-m grid (slow to ask)
	var gibt := false
	for j in range(T):
		for i in range(T):
			var x := x0 + (i + 0.5) * FELD / T
			var z := z0 + (j + 0.5) * FELD / T
			var zn: String = BT.zone(x, z)
			var h: float = BT.H(x, z)
			var ok: bool = zn in ["meadow", "pasture", "flowers"] and h < 760.0 and not nah._busy(x, z) and bt.forest_k(x, z, h) < 0.3
			ok = ok or (zn == "meadow" and am_pass(x, z))
			gibt = gibt or ok
			art.append({"ok": ok, "zn": zn, "h": h, "sd": Streu._stream_d(BT, x, z) if ok else Vector2(99, 0)})
	if not gibt:
		return
	_buesche(key, x0, z0, rng, art)
	var bl := {}
	var platz_frei := maxf(FREI, float(bt.place_r) + 8.0)
	for i in range(int(FELD * FELD * JE_M2 * menge)):
		var x := x0 + rng.randf() * FELD
		var z := z0 + rng.randf() * FELD
		var r1 := rng.randf()
		var rot := rng.randf() * TAU
		var sc := rng.randf_range(0.9, 1.5)
		var a: Dictionary = art[mini(int((z - z0) / FELD * T), T - 1) * T + mini(int((x - x0) / FELD * T), T - 1)]
		if not a["ok"]:
			continue
		var gross := _nz.get_noise_2d(x, z)                    # big patches, small groups inside them
		var klein := _nz.get_noise_2d(x * 5.0 + 70.0, z * 5.0)
		var p := 0.05 + 0.6 * smoothstep(-0.05, 0.4, gross) * smoothstep(-0.25, 0.3, klein)
		if a["zn"] == "flowers":
			p += 0.2
		if r1 > p * (1.0 - 0.5 * smoothstep(520.0, 700.0, float(a["h"]))):
			continue
		var q := Vector2(x, z)
		if q.distance_to(bt.spot_xz) < platz_frei or q.distance_to(bt.place_c) < platz_frei or bt._near_way(x, z, 0.9):
			continue
		if (a["sd"] as Vector2).x < 9.0 and Streu._stream_d(BT, x, z).x < (a["sd"] as Vector2).y + 0.6:
			continue
		var c := _farbe(x, z)
		if c.g - c.b < 0.13 or c.a < 0.5 or absf(nah._h(x + 1.5, z) - nah._h(x - 1.5, z)) + absf(nah._h(x, z + 1.5) - nah._h(x, z - 1.5)) > 2.0:
			continue
		var f := 0 if klein > 0.18 else (1 if _nz.get_noise_2d(x * 2.0, z * 2.0 + 300.0) > 0.0 and float(a["h"]) < 330.0 else 2)
		if not bl.has(f):
			bl[f] = []
		bl[f].append(Transform3D(Basis(Vector3.UP, rot).scaled(Vector3.ONE * sc), Vector3(x, nah._h(x, z) - 0.02, z)))
	for f in bl:
		n_blumen += _viele(key, Streu.flowers_mesh(f), bl[f], [], _mat)


func _viele(key: Vector2i, mesh: Mesh, xs: Array, cs: Array, mat: Material) -> int:
	if xs.is_empty():
		return 0
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true                                       # (always, see schlucht_optik._viele: without it flowers turn bluish)
	mm.mesh = mesh
	mm.instance_count = xs.size()
	for i in range(xs.size()):
		mm.set_instance_transform(i, xs[i])
		mm.set_instance_color(i, cs[i] if not cs.is_empty() else Color.WHITE)
	var vi := MultiMeshInstance3D.new()
	vi.multimesh = mm
	vi.layers = m.HELPER_LAYER | m.FOTO_LAYER            # (the saved photo of the photo mode shows them too)
	vi.material_override = mat
	vi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	vi.visibility_range_end = _weit + FELD * 0.71 + 2.0
	add_child(vi)
	(felder[key] as Array).append(vi)
	if m.boden_frei != null:                                   # not through the floor of a tent (Nr. sim-86)
		m.boden_frei.neu(vi)
	return xs.size()


func _buesche(key: Vector2i, x0: float, z0: float, rng: RandomNumberGenerator, art: Array) -> void:
	"""more tufts between those of boden_nah.gd, on a shaken grid (no bare holes); far fewer towards the sleeping spot"""
	var je := int(round(FELD * sqrt(halme)))
	var xs := [[], []]
	var cs := [[], []]
	var ab := maxf(FREI, float(bt.place_r) + 8.0)
	for q in range(je * je):
		var x := x0 + clampf((q % je + rng.randf_range(-0.2, 1.2)) / je, 0.0, 0.9999) * FELD
		var z := z0 + clampf((q / je + rng.randf_range(-0.2, 1.2)) / je, 0.0, 0.9999) * FELD
		var r1 := rng.randf()
		var rot := rng.randf() * TAU
		var gr := rng.randf_range(0.7, 1.15)
		var a: Dictionary = art[mini(int((z - z0) / FELD * T), T - 1) * T + mini(int((x - x0) / FELD * T), T - 1)]
		if not a["ok"]:
			continue
		var p := Vector2(x, z)
		var d := minf(p.distance_to(bt.spot_xz), p.distance_to(bt.place_c))
		if d < ab or r1 > smoothstep(ab - 2.0, ab + 16.0, d) * (1.0 - 0.6 * smoothstep(520.0, 700.0, float(a["h"]))) or bt._near_way(x, z, 1.1):
			continue
		if (a["sd"] as Vector2).x < 9.0:
			var sd: Vector2 = Streu._stream_d(BT, x, z)
			if sd.x < sd.y + 0.5:
				continue
		var c := _farbe(x, z)
		if c.g - c.b < 0.13 or c.a < 0.5:
			continue
		var no := Vector3(nah._h(x - 2.0, z) - nah._h(x + 2.0, z), 4.0, nah._h(x, z - 2.0) - nah._h(x, z + 2.0)).normalized()
		if no.y < 0.8:
			continue
		var bx := Vector3(cos(rot), 0, sin(rot))
		bx = (bx - no * bx.dot(no)).normalized()
		var v := 1 if float(a["h"]) > 430.0 or r1 < 0.3 else 0
		xs[v].append(Transform3D(Basis(bx * gr, no * gr, bx.cross(no).normalized() * gr), Vector3(x, nah._h(x, z) - 0.02, z)))
		cs[v].append(Color(c.r, c.g, c.b, 1.0))
	for v in range(2):
		n_halme += _viele(key, Nah.tuft_mesh(v), xs[v], cs[v], _mat_h)
