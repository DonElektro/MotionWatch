extends Node3D
## Grafik «Campingplatz» (Besitzer 22.12.2026): Boden, kurzes Gras, Steine und Berge der Szene «Camping-Platz». Bewusst eigene
## Dateien (Besitzer 16:18 / 16:22: ein anderes Release bearbeitet gleichzeitig Bäume und Oberflächen): baeume.gd, boden_nah.gd,
## boden_streu.gd, bergtal_texturen.gd und grass.gdshader werden nur gelesen, nicht geändert.
##
##   - Berge: EIN Netz (shaders/camping_berge.gdshader) von 280 m bis 1,75 km: bewaldete Hügel, Voralpen, Schneegipfel (vor allem
##     in Blickrichtung, -z). Ersetzt die 14 Hügel-Kugeln von main.gd im Bild (deren Ebene 0; ihre Wärme-Zwillinge bleiben).
##     Schneegrenze, braune Wiesen und Herbstwald nach dem Monat. Alle Stufen («einfach» / Lite: gröberes Netz).
##   - Boden: grass.gdshader mit einem Zusatz (Relief-Rasen des Bergtals, üppige / trockene Flecken), beim Laden in den Code
##     eingesetzt (_boden_shader; fehlen die Ankerzeilen, bleibt der Boden wie er ist). Nur ab «mittel» (relief_on).
##   - Gras: Büschel des Bergtals (boden_nah.tuft_mesh, halme_nah.gdshader), kurz (10 … 20 cm: Igel und Hasen bleiben
##     sichtbar), dicht bis R_DICHT um den Platz. Die alten Halme im gleichen Ring gehen so lange auf Ebene 0.
## Der Knoten hängt an der Szene: beim Wechsel (exit_tree) ist alles wieder wie vorher; ein Wechsel der Qualität wirkt sofort.

const Schoen = preload("res://scripts/camping_schoen.gd")
const Nah = preload("res://scripts/boden_nah.gd")
const Streu = preload("res://scripts/boden_streu.gd")
const Texturen = preload("res://scripts/bergtal_texturen.gd")
const Veg = preload("res://scripts/vegetation.gd")
const Gras = preload("res://scripts/gras.gd")

const R_DICHT := 15.0                 # so weit das dichte Gras (m um den Kopf), danach dünner bis R_WEIT
const R_WEIT := 21.0
const GRAS_HELL := Vector3(3.3, 2.15, 1.9)   # halme_nah.gdshader ist auf die helleren Zonen-Farben des Bergtals abgestimmt
const DICHTE := 9.0                   # Büschel je m²
# Monat -> [Schneegrenze (m im Netz), Winter 0 … 1, Herbst 0 … 1]
const MONAT := {1: [25.0, 1.0, 0.0], 2: [25.0, 1.0, 0.0], 3: [70.0, 0.7, 0.0], 4: [125.0, 0.25, 0.0], 5: [160.0, 0.0, 0.0], 6: [200.0, 0.0, 0.0],
		7: [225.0, 0.0, 0.0], 8: [235.0, 0.0, 0.0], 9: [215.0, 0.0, 0.35], 10: [160.0, 0.15, 1.0], 11: [95.0, 0.6, 0.6], 12: [45.0, 0.9, 0.1]}

var sc
var m
var _t := 0.0
var _fein := -1
var _monat := -1
var _berg_mat: ShaderMaterial
var _gras_mat: ShaderMaterial
var _gras: Array = []
var _alt: Array = []                   # die alten Halme im dichten Ring
var _huegel: Array = []
var _gras0 := Vector3.ONE              # Farbe der Wiese beim Bauen (linear)
var n_bueschel := 0
static var _aktiv: Node3D = null       # die alte Szene wird erst NACH dem Bau der neuen frei: nur der aktive Knoten räumt auf


static func bauen(sc_) -> void:
	var n = load("res://scripts/camping_umgebung.gd").new()
	n.name = "camping_umgebung"
	n.sc = sc_
	n.m = sc_.m
	_aktiv = n
	sc_.root.add_child(n)
	n._berge()
	n._monat_setzen()


func _exit_tree() -> void:
	if _aktiv == self:
		_aktiv = null
		for h in _huegel:
			if is_instance_valid(h):
				h.layers = 1
		if m != null and m.grass_mat != null:
			_boden(false)
	_huegel.clear()
	for l in [m.ground_mats, m.wind_fx.blade_mats if m.get("wind_fx") != null else []]:
		l.erase(_berg_mat)
		l.erase(_gras_mat)


func _process(dt: float) -> void:
	_t -= dt
	if _t > 0.0:
		return
	_t = 0.5
	_monat_setzen()
	var f: int = Schoen.fein(m) if Texturen.relief_on(m) else 0
	if f != _fein:
		_fein = f
		_boden(f > 0)
		_berg_mat.shader = load("res://shaders/camping_berge.gdshader" if Schoen.fein(m) > 0 else "res://shaders/camping_berge_einfach.gdshader")
		if f > 0 and _gras.is_empty():
			_gras_bauen()
			_steine()
		for g in _gras:
			g.layers = 1 if f > 0 else 0
		for a in _alt:
			if is_instance_valid(a):
				a.layers = 0 if f > 0 else 1
	if _gras_mat != null:                                        # die Büschel folgen der Farbe der Wiese (Monat)
		var g3 := _lin(m.grass_mat.get_shader_parameter("grass"))
		_gras_mat.set_shader_parameter("grass_tint", g3 / _gras0 * GRAS_HELL)
		_gras_mat.set_shader_parameter("wind", maxf(float(m.wind), 0.01))


static func _lin(c) -> Vector3:
	var l: Color = (c if c is Color else Color(0.22, 0.42, 0.16)).srgb_to_linear()
	return Vector3(maxf(l.r, 0.004), maxf(l.g, 0.004), maxf(l.b, 0.004))


# ---- Berge -------------------------------------------------------------------------------------------------------------------
static var _n1: FastNoiseLite = null
static var _n2: FastNoiseLite = null


static func _hoehe(x: float, z: float) -> float:
	if _n1 == null:
		_n1 = FastNoiseLite.new()
		_n1.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
		_n1.seed = 23
		_n1.frequency = 1.0 / 260.0
		_n1.fractal_octaves = 4
		_n2 = FastNoiseLite.new()
		_n2.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
		_n2.fractal_type = FastNoiseLite.FRACTAL_RIDGED
		_n2.seed = 5
		_n2.frequency = 1.0 / 620.0
		_n2.fractal_octaves = 5
		_n2.fractal_gain = 0.48
	var r := sqrt(x * x + z * z)
	var vorn := 0.5 - 0.5 * z / maxf(r, 1.0)                       # 1 in Blickrichtung (-z), 0 hinten
	var a := 0.5 + 0.5 * _n1.get_noise_2d(x, z)
	var b := 0.5 + 0.5 * _n2.get_noise_2d(x, z)
	var h := smoothstep(290.0, 470.0, r) * (14.0 + 52.0 * a * a * 1.6)
	h += smoothstep(560.0, 860.0, r) * (110.0 * b * (0.45 + 0.55 * vorn) + 25.0 * a)
	h += smoothstep(960.0, 1400.0, r) * (330.0 * b * b + 45.0) * (0.12 + 0.88 * vorn * vorn)
	return h - 3.0 * (1.0 - smoothstep(280.0, 330.0, r))


func _berge() -> void:
	for i in range(2, m.flat_nodes.size()):
		var h = m.flat_nodes[i]
		if h is MeshInstance3D and h.mesh is SphereMesh and h.layers in [0, 1]:
			h.layers = 0
			_huegel.append(h)
	var f: int = Schoen.fein(m)
	var na := 300 if f > 0 else 150
	var nr := 38 if f > 0 else 19
	var v := PackedVector3Array()
	var nn := PackedVector3Array()
	var idx := PackedInt32Array()
	for j in range(nr + 1):
		var r := 280.0 * pow(1750.0 / 280.0, float(j) / nr)
		var e := r * TAU / na
		for i in range(na):
			var a := TAU * i / na
			var x := sin(a) * r
			var z := cos(a) * r
			v.append(Vector3(x, _hoehe(x, z), z))
			nn.append(Vector3(_hoehe(x - e, z) - _hoehe(x + e, z), 2.0 * e, _hoehe(x, z - e) - _hoehe(x, z + e)).normalized())
			if j < nr:
				var p := j * na + i
				var q := j * na + (i + 1) % na
				idx.append_array([p, p + na, q, q, p + na, q + na])
	# (Vorderseite nach oben: Godot zeichnet im Uhrzeigersinn)
	if (v[idx[1]] - v[idx[0]]).cross(v[idx[2]] - v[idx[0]]).y > 0.0:
		for k in range(0, idx.size(), 3):
			var t := idx[k + 1]
			idx[k + 1] = idx[k + 2]
			idx[k + 2] = t
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v
	arr[Mesh.ARRAY_NORMAL] = nn
	arr[Mesh.ARRAY_INDEX] = idx
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	_berg_mat = ShaderMaterial.new()
	_berg_mat.shader = load("res://shaders/camping_berge.gdshader" if f > 0 else "res://shaders/camping_berge_einfach.gdshader")
	_berg_mat.set_shader_parameter("noise_tex", m.noise_tex)
	var mi := MeshInstance3D.new()
	mi.name = "berge"
	mi.mesh = am
	mi.material_override = _berg_mat
	mi.layers = 1
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	m.ground_mats.append(_berg_mat)                                # Schnee und Nässe des Wetters


func _monat_setzen() -> void:
	var mo: int = m.colors.month() if m.colors != null else 7
	if mo == _monat:
		return
	_monat = mo
	var w: Array = MONAT[mo]
	_berg_mat.set_shader_parameter("schneegrenze", w[0])
	_berg_mat.set_shader_parameter("winter", w[1])
	_berg_mat.set_shader_parameter("herbst", w[2])


# ---- Boden -------------------------------------------------------------------------------------------------------------------
const GRUND := "res://shaders/grass.gdshader"
const ANKER_KOPF := "shader_type spatial;"
const ANKER := """\tc = mix(c, snow.rgb * (0.92 + 0.08 * fine), snow_amount);"""   # (dreifach: kein Text für die Übersetzung)
const ZUSATZ_KOPF := """shader_type spatial;
uniform sampler2D cb_rasen : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D cb_rasen_nh : hint_default_white, repeat_enable, filter_linear_mipmap_anisotropic;
uniform float cb_dicht = 15.0;

vec3 cb_paar(vec2 uv, vec2 dx, vec2 dy, float k, out vec3 nh) {
	float l = k * 8.0;
	float ia = floor(l);
	float t = smoothstep(0.25, 0.75, fract(l));
	vec2 oa = sin(vec2(3.0, 7.0) * ia);
	vec2 ob = sin(vec2(3.0, 7.0) * (ia + 1.0));
	nh = mix(textureGrad(cb_rasen_nh, uv + oa, dx, dy).rgb, textureGrad(cb_rasen_nh, uv + ob, dx, dy).rgb, t);
	return mix(textureGrad(cb_rasen, uv + oa, dx, dy).rgb, textureGrad(cb_rasen, uv + ob, dx, dy).rgb, t);
}
"""
const ZUSATZ := """	{	// Campingplatz (scripts/camping_umgebung.gd): Relief-Rasen, üppige und trockene Flecken, dunkler Fuss unter den Büscheln
		vec2 cdx = dFdx(w.xz) / 2.6;
		vec2 cdy = dFdy(w.xz) / 2.6;
		float cd = length(VERTEX);
		float cn = 1.0 - smoothstep(22.0, 55.0, cd);
		float rn = texture(noise_tex, w.xz * 0.009 + 0.71).r;
		float k2 = texture(noise_tex, w.xz * 0.0031 + 0.37).r;
		float trocken = smoothstep(0.32, 0.7, rn * 0.55 + k2 * 0.45 + 0.35 * (texture(noise_tex, w.xz * 0.06).r - 0.5));
		c *= mix(vec3(0.8, 0.92, 0.8), vec3(1.16, 1.06, 0.76), trocken);
		if (cn > 0.01) {
			vec3 nh;
			vec3 t = cb_paar(w.xz / 2.6, cdx, cdy, texture(noise_tex, w.xz * 0.011).r, nh);
			vec3 tm = max(textureLod(cb_rasen, vec2(0.5), 12.0).rgb, vec3(0.01));
			c = mix(c, c * clamp(t / tm, 0.0, 2.2), 0.75 * cn);
			c *= mix(1.0, 0.7 + 0.45 * nh.z, cn);
			vec2 nx = (nh.xy * 2.0 - 1.0) * 0.9 * cn * (1.0 - snow_amount);
			NORMAL = normalize(NORMAL + (VIEW_MATRIX * vec4(nx.x, 0.0, -nx.y, 0.0)).xyz);
		}
		c *= 1.08 - 0.08 * (1.0 - smoothstep(cb_dicht - 3.0, cb_dicht + 6.0, length(w.xz)));
	}
"""
static var _sh: Shader = null


static func _boden_shader() -> Shader:
	"""grass.gdshader + Zusatz; null, wenn sich die Vorlage so geändert hat, dass der Zusatz nicht mehr passt"""
	if _sh == null:
		var code: String = (load(GRUND) as Shader).code
		if code.count(ANKER) != 1 or code.count(ANKER_KOPF) != 1:
			push_warning("camping_umgebung.gd: anchor lines missing in grass.gdshader")
			return null
		_sh = Shader.new()
		_sh.code = code.replace(ANKER_KOPF, ZUSATZ_KOPF).replace(ANKER, ZUSATZ + ANKER)
	return _sh


func _boden(an: bool) -> void:
	var gm: ShaderMaterial = m.grass_mat
	var sh := _boden_shader() if an else null
	if sh == null:
		gm.shader = load(GRUND)
		return
	gm.shader = sh
	gm.set_shader_parameter("cb_rasen", Texturen.tex("boden_rasen"))
	gm.set_shader_parameter("cb_rasen_nh", Texturen.tex("boden_rasen_nh"))
	gm.set_shader_parameter("cb_dicht", R_DICHT)


# ---- Gras, Steine ------------------------------------------------------------------------------------------------------------
func _gras_bauen() -> void:
	Veg._meshes()
	for n in sc.root.get_children():                               # die alten Halme, die ganz im dichten Ring stehen
		var x := n as MultiMeshInstance3D
		if x == null or not x.is_in_group("meadow") or not x.multimesh.mesh in [Veg._clump, Veg._tall, Gras.fine_mesh()]:
			continue
		var weit := 0.0
		for i in range(x.multimesh.instance_count):
			var o := x.multimesh.get_instance_transform(i).origin
			weit = maxf(weit, Vector2(o.x, o.z).length())
		if weit <= R_DICHT + 0.6:
			_alt.append(x)
	_gras_mat = ShaderMaterial.new()
	_gras_mat.shader = load("res://shaders/halme_nah.gdshader")
	_gras_mat.set_shader_parameter("noise_tex", m.noise_tex)
	_gras_mat.set_shader_parameter("t_halme", load("res://texturen/boden_halme.png"))
	_gras_mat.set_shader_parameter("tal_inv", Transform3D.IDENTITY)
	_gras_mat.set_shader_parameter("fade_far", 42.0)
	Streu.weather_mats(m, [_gras_mat], true)
	var gc = m.grass_mat.get_shader_parameter("grass")
	_gras0 = _lin(gc)
	var col: Color = gc if gc is Color else Color(0.22, 0.42, 0.16)
	var kc: Callable = Veg.keep_clear_default(sc)
	var r := RandomNumberGenerator.new()
	r.seed = 2212
	var felder := {}
	var n := int(PI * R_WEIT * R_WEIT * DICHTE)
	for i in range(n):
		var d := sqrt(r.randf()) * R_WEIT
		var a := r.randf() * TAU
		var p := Vector3(sin(a) * d, 0, cos(a) * d)
		var z := r.randf()
		var sz := r.randf_range(0.5, 0.88)
		var rot := r.randf() * TAU
		if z > 1.0 - smoothstep(R_DICHT - 4.0, R_WEIT, d) or d < 0.85 or (d >= 2.5 and kc.call(p)):
			continue
		if m.gelaende != null and m.gelaende.on_path(Vector2(p.x, p.z), 0.15) or not Veg._free_of_obstacles(sc, p, 0.02 if z < 0.5 else 0.12):
			continue
		var tr := Gras.trodden(m, p)
		if tr < 0.6 and z > 0.35:
			continue
		sz *= tr
		p.y = m.ground_y(p.x, p.z) - 0.012
		var key := Vector2i(floori(p.x / 10.0), floori(p.z / 10.0))
		if not felder.has(key):
			felder[key] = []
		felder[key].append([Transform3D(Basis(Vector3.UP, rot).scaled(Vector3(sz * 1.25, sz * r.randf_range(0.8, 1.1), sz * 1.25)), p), col.lerp(Color(0.4, 0.46, 0.2), r.randf() * 0.2)])
	for key in felder:
		var l: Array = felder[key]
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.mesh = Nah.tuft_mesh(1)                                   # das kurze Büschel (0,22 m × 0,5 … 0,9)
		mm.instance_count = l.size()
		for i in range(l.size()):
			mm.set_instance_transform(i, l[i][0])
			mm.set_instance_color(i, l[i][1])
		_mm(mm, _gras_mat, 50.0, true)
		n_bueschel += l.size()


func _mm(mm: MultiMesh, mat: Material, weit: float, wiese: bool) -> void:
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.material_override = mat
	mi.layers = 1
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.visibility_range_end = weit
	if wiese:
		mi.add_to_group("meadow")
		mi.visible = m.meadow_on
	add_child(mi)
	_gras.append(mi)


func _steine() -> void:
	"""kleine Steine an den Rändern der Kieswege; die Steine der Szene (scenes.stones) bekommen die Felsform des Bergtals"""
	if not Streu.on(m):
		return
	var mat := Streu.rock_mat(m, Streu.GEROELL_TINT, false)
	var r := RandomNumberGenerator.new()
	r.seed = 815
	var l := []
	for pa in (m.gelaende.paths if m.gelaende != null else []):
		if str(pa[2]) != "kies":
			continue
		var line: PackedVector2Array = pa[0]
		for k in range(0, line.size() - 1, 2):
			if line[k].length() > R_WEIT or r.randf() > 0.55:
				continue
			var dir := (line[k + 1] - line[k]).normalized().orthogonal()
			var q := line[k] + dir * (float(pa[1]) + r.randf_range(-0.05, 0.3)) * (1.0 if r.randf() < 0.5 else -1.0)
			l.append(Transform3D(Basis(Vector3.UP, r.randf() * TAU).scaled(Vector3.ONE * r.randf_range(0.45, 0.9)), Vector3(q.x, m.ground_y(q.x, q.y) - 0.01, q.y)))
	if not l.is_empty():
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = Streu.pebbles_mesh(1)
		mm.instance_count = l.size()
		for i in range(l.size()):
			mm.set_instance_transform(i, l[i])
		_mm(mm, mat, 26.0, false)
	for n in sc.root.get_children():
		var mi := n as MeshInstance3D
		if mi == null or mi.layers != 1 or not mi.mesh is SphereMesh:
			continue
		var s := mi.mesh as SphereMesh
		if s.radius >= 0.15 and s.radius <= 0.35 and is_equal_approx(s.height, s.radius * 1.2):
			var st := MeshInstance3D.new()                          # gleiche Lage und Grösse, liegt etwas im Boden
			st.mesh = Streu.rock_mesh("round")
			st.material_override = mat
			st.position = mi.position - Vector3(0, s.radius * 0.35, 0)
			st.rotation.y = mi.position.x * 3.7
			st.scale = Vector3.ONE * s.radius * 0.95
			st.layers = 1
			add_child(st)
			_gras.append(st)
			_alt.append(mi)


func info() -> Dictionary:
	return {"fein": _fein, "bueschel": n_bueschel, "alt": _alt.size(), "huegel": _huegel.size(), "monat": _monat,
			"boden": m.grass_mat.shader == _sh and _sh != null}
