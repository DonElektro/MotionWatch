extends Node3D
## Mehr Blumen im Bergtal für das Fenster des Spielers (bergtal_stil.gd, Besitzer 24.12.2026): in Flecken auf den Wiesen, um die Kamera
## herum, Felder von 12 m wie boden_nah.gd (dessen Büschel, Blumen und Steine bleiben unverändert). Alles auf Ebene 128
## (main.HELPER_LAYER): die Kameras von MoveEye sehen nichts davon; kein Schatten (auch der wäre in ihrem Bild) und nie näher als
## FREI m am Lagerplatz. Jedes Feld ist aus seinem Ort berechnet (immer gleich).

const Streu = preload("res://scripts/boden_streu.gd")
const FELD := 12.0
const FREI := 26.0
const WEIT := {"medium": 36.0, "high": 48.0}
const JE_M2 := 2.2                     # tries per m² (most fall away outside the patches)

var bt
var m
var nah
var BT
var menge := 1.0
var felder := {}
var offen: Array = []
var n_blumen := 0
var _mat: ShaderMaterial
var _letzte := Vector2(1e9, 1e9)
var _weit := 36.0
var _wind := -1.0
var _nz: FastNoiseLite


func aufsetzen(bt_, nah_, menge_: float) -> void:
	bt = bt_
	m = bt.m
	nah = nah_
	BT = bt.get_script()
	menge = menge_
	name = "bergtal_stil_flora"
	_weit = float(WEIT.get(str(m.quality), WEIT["high"]))
	_nz = FastNoiseLite.new()
	_nz.seed = 411
	_nz.frequency = 1.0 / 30.0
	_mat = ShaderMaterial.new()
	_mat.shader = load("res://shaders/blumen_streu.gdshader")
	_mat.set_shader_parameter("noise_tex", m.noise_tex)
	_mat.set_shader_parameter("fade_far", _weit)
	Streu.weather_mats(m, [_mat], true)


func weg() -> void:
	if m != null and is_instance_valid(m):
		m.ground_mats.erase(_mat)
		if m.get("wind_fx") != null:
			m.wind_fx.blade_mats.erase(_mat)
	queue_free()


func _process(_dt: float) -> void:
	if bt == null or not is_instance_valid(bt.tal) or not is_instance_valid(nah) or m.view_cam == null:
		return
	if absf(float(m.wind) - _wind) > 0.5:
		_wind = float(m.wind)
		_mat.set_shader_parameter("wind", _wind)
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


func _feld(key: Vector2i) -> void:
	felder[key] = []
	var x0 := key.x * FELD
	var z0 := key.y * FELD
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(key) ^ 0x2b7e
	const T := 4
	var art := []                                              # zone, height, forest, stream on a 3-m grid (slow to ask)
	var gibt := false
	for j in range(T):
		for i in range(T):
			var x := x0 + (i + 0.5) * FELD / T
			var z := z0 + (j + 0.5) * FELD / T
			var zn: String = BT.zone(x, z)
			var h: float = BT.H(x, z)
			var ok: bool = zn in ["meadow", "pasture", "flowers"] and h < 760.0 and not nah._busy(x, z) and bt.forest_k(x, z, h) < 0.3
			gibt = gibt or ok
			art.append({"ok": ok, "zn": zn, "h": h, "sd": Streu._stream_d(BT, x, z) if ok else Vector2(99, 0)})
	if not gibt:
		return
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
		var c: Color = nah._col(x, z)
		if c.g - c.b < 0.13 or c.a < 0.5 or absf(nah._h(x + 1.5, z) - nah._h(x - 1.5, z)) + absf(nah._h(x, z + 1.5) - nah._h(x, z - 1.5)) > 2.0:
			continue
		var f := 0 if klein > 0.18 else (1 if _nz.get_noise_2d(x * 2.0, z * 2.0 + 300.0) > 0.0 and float(a["h"]) < 330.0 else 2)
		if not bl.has(f):
			bl[f] = []
		bl[f].append(Transform3D(Basis(Vector3.UP, rot).scaled(Vector3.ONE * sc), Vector3(x, nah._h(x, z) - 0.02, z)))
	for f in bl:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true                                   # (always, see schlucht_optik._viele: without it flowers turn bluish)
		mm.mesh = Streu.flowers_mesh(f)
		mm.instance_count = (bl[f] as Array).size()
		for i in range(mm.instance_count):
			mm.set_instance_transform(i, bl[f][i])
			mm.set_instance_color(i, Color.WHITE)
		var vi := MultiMeshInstance3D.new()
		vi.multimesh = mm
		vi.layers = m.HELPER_LAYER
		vi.material_override = _mat
		vi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		vi.visibility_range_end = _weit + FELD * 0.71 + 2.0
		add_child(vi)
		(felder[key] as Array).append(vi)
		n_blumen += mm.instance_count
