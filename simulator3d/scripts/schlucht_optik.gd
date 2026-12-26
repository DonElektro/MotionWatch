extends Node3D
## Landschaft (Besitzer 23.12.2026, 21:01 und 23:32): Kapitel 2 (Schlucht), 4 (Couloir) und 5 (Grat) im Stil von Kapitel 7 – NUR DAS BILD.
## Höhen, Wege, Decks, Gefahren, Kamera-Kugeln und Aktionen kommen weiter aus kit_schlucht.gd / kit_parcours.gd und bleiben Zahl für
## Zahl gleich; hier werden nur Netze und Materialien der sichtbaren Ebene 1 ausgetauscht (das Wärmebild auf Ebene 2 bleibt).
## Eigene Werte je Kapitel: k2_optik.gd, k4_optik.gd, k5_optik.gd (erben von hier). Aufruf: kit_abenteuer.gd nach dem Aufbau.
## Aus bei Lite, «einfach», Web / 16 Textur-Plätze und mit MW_STIL=alt: dann läuft hier nichts, alles sieht aus wie bisher.
## Aufbau:   _netz()    dasselbe Höhenfeld feiner gerechnet; hoch oben (über Kopfhöhe) weicht die Wand bis 0,8 m in den Fels zurück
##           _felsteile()  Stufen, Wände, Trittsteine: gleiche Masse, rauer Stein; helle Kante an jeder Kletterstufe
##           _streu()   Blöcke, Simse, Geröll an den alten Orten (Listen von kit_schlucht.gd) mit den Felsformen des Bergtals
##           _pflanzen()  Gras, Blumen, Farn, Bäume     _wasser()  je Kapitel     _process()  Licht je Kapitel
## Farbe der Ecken: r Licht, g Moos, b nass, a Rasen; UV: x Erde (Weg), y trockene Alpweide (shaders/stil_schlucht.gdshader).

const Bt = preload("res://scripts/bergtal.gd")
const Streu = preload("res://scripts/boden_streu.gd")
const Nah = preload("res://scripts/boden_nah.gd")
const Texturen = preload("res://scripts/bergtal_texturen.gd")
const Quality = preload("res://scripts/quality.gd")
const StilFels = preload("res://scripts/stil_fels.gd")
const StilLicht = preload("res://scripts/stil_licht.gd")
const StilWasser = preload("res://scripts/stil_wasser.gd")
const Bib = preload("res://scripts/kit_k6_bib.gd")
const KitS = preload("res://scripts/kit_schlucht.gd")

class BaumWurzel extends RefCounted:
	"""stands for the scene in flora.gd / bib_objekte.gd: the same main, but an own root for the trees"""
	var m
	var s
	var root: Node3D

	func glow_mat(c, a = null):
		return s.glow_mat(c) if a == null else s.glow_mat(c, a)


const GRAS_TON := Vector3(1.04, 1.0, 0.88)
const ZELLE := 26.0

var kit
var par
var sch
var m
var bt
var holder: Node3D                     # (this node; the name stil_wasser.gd expects)
var an_ist := false
var info_d := {}
var boden_mt: ShaderMaterial
var fels_mt: ShaderMaterial            # pieces of rock (k7_fels.gdshader)
var kante_mt: ShaderMaterial           # the light edge one can grab
var _alt: Array = []                   # [node, property, value before]
var _mats: Array = []                  # ours in m.ground_mats
var _wind_mats: Array = []
var _nz: FastNoiseLite
var _zell: FastNoiseLite
var _licht_k := 0.0
var _weg_l: Array = []                 # the way in [s, q]
var _bib


# ---- values of the chapter (overwritten) -------------------------------------------------------------------------------------
const GRUND := {"ton": Vector3(0.6, 0.5, 0.36), "warm": Vector3(1.3, 1.02, 0.7), "moos": 1.0, "hell": 1.0, "nass": 0.0, "dunkel": 1.75, "nacht": 2.0, "schatten": 1.35, "erde": 0.85, "teil": 1.0, "kies": Vector3(0.3, 0.255, 0.18), "versatz": 0.8, "gras": 3.4,
		"blumen": 0.2, "farn": 0, "stein": Color(0.5, 0.43, 0.32), "licht": {}}


func werte() -> Dictionary:
	return {}


func w_() -> Dictionary:
	"""the values of the chapter, what it does not name comes from GRUND"""
	return werte().merged(GRUND)


func _wasser() -> void:
	pass


static var _bach_sh: Shader = null


func wasser_mt(still := false) -> ShaderMaterial:
	"""the water of Kapitel 7, but less of a mirror: down here it reflects the walls, not the bright sky (white in the rain)"""
	var mt := StilWasser.see_material(m) if still else StilWasser.material(m)
	if _bach_sh == null:
		_bach_sh = Shader.new()
		_bach_sh.code = mt.shader.code.replace("SPECULAR = 0.5;", "SPECULAR = 0.16;").replace("mix(0.06, 0.6, foam)", "mix(0.16, 0.6, foam)")
	mt.shader = _bach_sh
	return mt


func _eigenes() -> void:
	pass


func nass_bei(_s: float, _q: float) -> float:
	return 0.0


func rasen_bei(_s: float, _q: float, _rel: float) -> float:
	return 0.5


func tiefer(_s: float, _q: float) -> float:
	"""how much lower the ground is DRAWN (under water)"""
	return 0.0


func kahl(_s: float, _q: float) -> bool:
	"""no plants here"""
	return false


# ---- on / off ----------------------------------------------------------------------------------------------------------------
static func moeglich(main) -> bool:
	return main != null and not Quality.lite() and str(main.quality) != "simple" and OS.get_environment("MW_STIL") != "alt" and Texturen.relief_on(main)


static func einbauen(k) -> Node3D:
	"""for the chapter that is running: the picture in the new style, null = as before"""
	if int(k.kapitel) in [1, 3]:                             # in the Bergtal itself
		return load("res://scripts/tal_optik.gd").einbauen_tal(k)
	if not int(k.kapitel) in [2, 4, 5] or k.par == null or k.par.schlucht == null or k.par.lite or not moeglich(k.main):
		return null
	var o: Node3D = load("res://scripts/k%d_optik.gd" % int(k.kapitel)).new()
	o.start(k)
	return o


func start(k) -> void:
	kit = k
	par = k.par
	sch = par.schlucht
	m = k.main
	bt = par.bt
	holder = self
	name = "schlucht_optik"
	process_priority = 101                                   # after kit_abenteuer._licht and k. 7's; kit_k4 / kit_k5 (1000) win
	par.holder.add_child(self)
	aufbauen()


func aufbauen() -> void:
	if an_ist:
		return
	var t0 := Time.get_ticks_msec()
	an_ist = true
	_rauschen_bauen()
	_weg_l.clear()
	var wege: Dictionary = par.daten.get_script_constant_map().get("WEGE", {})
	var schon := {}
	for L in [par.daten.WEG] + wege.values():
		for i in range(L.size() - 1):
			var a := Vector2(L[i][0], L[i][1])
			var b := Vector2(L[i + 1][0], L[i + 1][1])
			if not schon.has([a, b]):                              # (the scenes share most of their way)
				schon[[a, b]] = true
				_weg_l.append([a, b, minf(a.x, b.x) - 4.0, maxf(a.x, b.x) + 4.0, minf(a.y, b.y) - 4.0, maxf(a.y, b.y) + 4.0])
	var w := w_()
	boden_mt = ShaderMaterial.new()
	boden_mt.shader = load("res://shaders/stil_schlucht.gdshader")
	boden_mt.set_shader_parameter("noise_tex", m.noise_tex)
	for e in [["tint", "ton"], ["warm", "warm"], ["moos_k", "moos"], ["nass_k", "nass"], ["c_kies", "kies"]]:
		boden_mt.set_shader_parameter(e[0], w[e[1]])
	Texturen.relief(m, boden_mt)
	_merken(boden_mt)
	fels_mt = _fels((w["ton"] as Vector3) * float(w["teil"]), float(w["moos"]))
	kante_mt = _fels(Vector3(0.95, 0.88, 0.74), 0.0, 0.85)
	var bw := BaumWurzel.new()                                  # the trees (flora.gd) hang under us, so abbauen() takes them away too
	bw.m = m
	bw.s = bt.s
	bw.root = Node3D.new()
	bw.root.name = "baeume"
	bw.root.top_level = true                                    # (flora.gd counts in world coordinates)
	add_child(bw.root)
	_bib = Bib.new(m, bw, self, bt.tal.transform)
	_netz(float(w["versatz"]))
	_verdecker()
	var t1 := Time.get_ticks_msec()
	_felsteile()
	var t2 := Time.get_ticks_msec()
	_streu(w["stein"])
	_wasser()
	_eigenes()
	var t3 := Time.get_ticks_msec()
	_pflanzen(w)
	info_d["teile_ms"] = t2 - t1
	info_d["streu_ms"] = t3 - t2
	_bib.finish()
	for c in get_children():                                  # MoveEye's thermal picture stays exactly as before: no twins of ours
		if c is VisualInstance3D and (c as VisualInstance3D).layers == 2:
			c.free()
	info_d["ms"] = Time.get_ticks_msec() - t0
	info_d["netz_ms"] = t1 - t0
	print("SCHLUCHT-OPTIK k", kit.kapitel, " ", info_d)


func _rauschen_bauen() -> void:
	_nz = _rausch(17, 1.0 / 11.0, 3)
	_zell = FastNoiseLite.new()
	_zell.seed = 19
	_zell.noise_type = FastNoiseLite.TYPE_CELLULAR
	_zell.cellular_return_type = FastNoiseLite.RETURN_CELL_VALUE
	_zell.cellular_jitter = 0.9
	_zell.frequency = 1.0 / 2.6
	_zell.domain_warp_enabled = true
	_zell.domain_warp_amplitude = 1.6
	_zell.domain_warp_frequency = 0.12


func abbauen() -> void:
	"""back to the picture before (tests, comparison, end of the chapter)"""
	if not an_ist:
		return
	an_ist = false
	for i in range(_alt.size() - 1, -1, -1):
		var e: Array = _alt[i]
		if is_instance_valid(e[0]):
			e[0].set(e[1], e[2])
	_alt.clear()
	for mt in _mats:
		m.ground_mats.erase(mt)
	for mt in _wind_mats:
		if m.get("wind_fx") != null:
			m.wind_fx.blade_mats.erase(mt)
	_mats.clear()
	_wind_mats.clear()
	for c in get_children() + _eigene_kinder:
		if is_instance_valid(c):
			c.queue_free()
	_eigene_kinder.clear()
	_fels_extra.clear()
	_gras_mt = null
	_farn_mt = null
	_licht_aus()


func _exit_tree() -> void:
	if an_ist and m != null:
		for e in _alt:                                          # (the view belongs to the program, not to the scene)
			if is_instance_valid(e[0]) and e[0] is Viewport:
				e[0].set(e[1], e[2])
		for mt in _mats:
			m.ground_mats.erase(mt)
		for mt in _wind_mats:
			if m.get("wind_fx") != null:
				m.wind_fx.blade_mats.erase(mt)
		_licht_aus()


func _setzen(n: Object, prop: String, wert) -> void:
	_alt.append([n, prop, n.get(prop)])
	n.set(prop, wert)


func _merken(mt: Material, wind := false) -> void:
	if not m.ground_mats.has(mt):
		m.ground_mats.append(mt)                             # rain, snow, wet
	_mats.append(mt)
	if wind and m.get("wind_fx") != null and not m.wind_fx.blade_mats.has(mt):
		m.wind_fx.blade_mats.append(mt)
		_wind_mats.append(mt)


static var _matt_sh := {}


func _matt(mt: ShaderMaterial, spec := 0.06) -> ShaderMaterial:
	"""an own copy that does not mirror the sky: between the walls grass, stones and wood turned blue-white from it"""
	var o: ShaderMaterial = mt.duplicate()
	var key := mt.shader.code.hash()
	if not _matt_sh.has(key):
		var sh := Shader.new()
		var code := mt.shader.code
		var re := RegEx.create_from_string("\\tSPECULAR = [0-9.]+;")
		code = re.sub(code, "", true)
		var e := code.rfind("}")
		sh.code = code.substr(0, e) + "\tSPECULAR = %.3f;\n}\n" % spec
		_matt_sh[key] = sh
	o.shader = _matt_sh[key]
	return o


func _stein_mt(ton: Color) -> ShaderMaterial:
	var mt := _matt(Streu.rock_mat(m, ton, false))
	_merken(mt)
	return mt


func _fels(ton: Vector3, moos: float, deckel := 0.62) -> ShaderMaterial:
	"""rock for a piece: the shader of the walls, without ground on the flat top"""
	var mt := ShaderMaterial.new()
	mt.shader = load("res://shaders/stil_schlucht.gdshader")
	mt.set_shader_parameter("noise_tex", m.noise_tex)
	mt.set_shader_parameter("tint", ton)
	mt.set_shader_parameter("warm", w_()["warm"])
	mt.set_shader_parameter("moos_k", moos)
	mt.set_shader_parameter("nur_fels", 1.0)
	mt.set_shader_parameter("deckel", deckel)
	Texturen.relief(m, mt)
	_merken(mt)
	return mt


static func _rausch(saat: int, f: float, okt: int) -> FastNoiseLite:
	var n := FastNoiseLite.new()
	n.seed = saat
	n.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	n.frequency = f
	n.fractal_octaves = okt
	return n


# ---- light -------------------------------------------------------------------------------------------------------------------
# Kapitel 7 has dark rock and grass and twice the light. Where the light must stay as it is (rain, fog, night, sunrise) the colours are
# brighter instead: «dunkel» without our light, «nacht» at night. Then the ground is as easy to see as before.
var _hell := -1.0
var _gras_mt: ShaderMaterial = null
var _farn_mt: ShaderMaterial = null
var _nah_alt: Node3D = null              # boden_nah.gd of the Bergtal: its grass lies in the air over the gorge


func _licht_an() -> bool:
	return true


func _licht_aus() -> void:
	_schatten_an()
	if m != null and m.env != null and _licht_k > 0.0:
		m.env.fog_sky_affect = 0.35
		m.env.fog_aerial_perspective = 0.35
	_licht_k = 0.0
	_hell = -1.0
	if _nah_alt != null and is_instance_valid(_nah_alt):
		_nah_alt.visible = true
	_nah_alt = null


func _ist_nacht() -> float:
	return 1.0 - smoothstep(-6.0, 6.0, (m.sun_pos() as Vector2).x)


func _process(dt: float) -> void:
	if not an_ist or m == null or not kit.running:
		return
	var w := w_()
	var L: Dictionary = w["licht"]
	if L.is_empty():
		_licht_k = 0.0
	else:
		_licht_k = StilLicht.nachfuehren(_licht_k, dt, m, not _licht_an())
		StilLicht.setzen(m, _licht_k, L)
	_hell_tick(dt, w)
	_nah_tick()
	_schatten_tick()


func _hell_tick(dt: float, w: Dictionary) -> void:
	"""the brightness of rock and ground for the light that is"""
	var tag := lerpf(1.0, float(w["schatten"]), float(m.sun_behind_hills()))         # (the sun behind the mountain: all in the shade)
	var ziel: float = lerpf(lerpf(float(w["dunkel"]), tag, _licht_k), float(w["nacht"]), _ist_nacht()) * float(w["hell"])
	var h := ziel if _hell < 0.0 or _licht_k > 0.0 and _licht_k < 1.0 else move_toward(_hell, ziel, dt * 1.5)
	if absf(h - _hell) > 0.004:
		_hell = h
		for mt in [boden_mt, fels_mt, kante_mt] + _fels_extra:
			if mt == null:
				continue
			mt.set_shader_parameter("hell", h)
		if _gras_mt != null:
			_gras_mt.set_shader_parameter("grass_tint", GRAS_TON * h)
		if _farn_mt != null:
			_farn_mt.set_shader_parameter("hell", h)


var _schatten_aus := false


func _schatten_tick() -> void:
	"""the sun behind the mountain (or at night) has the strength 0, but the graphics card still drew all its shadows in every picture:
	off as long as it does not shine. The picture is exactly the same"""
	if m.sun == null:
		return
	var weg_: bool = float(m.sun.light_energy) < 0.002
	if weg_ and m.sun.shadow_enabled:
		m.sun.shadow_enabled = false
		_schatten_aus = true
	elif not weg_ and _schatten_aus:
		_schatten_an()


func _schatten_an() -> void:
	if _schatten_aus and m != null and m.sun != null:
		m.sun.shadow_enabled = str(m.quality) != "simple"            # (like main_start._apply_quality)
	_schatten_aus = false


var _fels_extra: Array = []


func _nah_tick() -> void:
	"""deep in the gorge the grass of the Bergtal is not drawn (it grew on the old surface, 15 m over the head)"""
	if m.view_cam == null or not sch.grat.is_empty():
		return
	var v: Vector3 = bt.V(m.view_cam.global_position)
	var tief: bool = sch.drin(Vector2(v.x, v.z)) and v.y < Bt.H(v.x, v.z) - 2.5
	if _nah_alt == null:
		_nah_alt = bt.tal.get_node_or_null("boden_nah")
	if _nah_alt != null and is_instance_valid(_nah_alt) and _nah_alt.visible == tief:
		_nah_alt.visible = not tief


# ---- the ground and the walls ------------------------------------------------------------------------------------------------
func _breite(s: float) -> float:
	return sch._tab(sch._breite_tab, s)


func _weg_d(p: Vector2) -> float:
	"""distance to the way (exact up to 4 m, more than that = 4)"""
	var d := 16.0
	for e in _weg_l:
		if p.x < e[2] or p.x > e[3] or p.y < e[4] or p.y > e[5]:
			continue
		d = minf(d, p.distance_squared_to(Geometry2D.get_closest_point_to_segment(p, e[0], e[1])))
	return sqrt(d)


func _ding_nah(s: float, q: float, y: float) -> float:
	"""0 at the things of the course (walls, steps: the rock must meet them) … 1 free"""
	var k := 1.0
	for id in par.dinge:
		var e: Dictionary = par.dinge[id]
		var d: Dictionary = e["d"]
		if not str(d["art"]) in ["wand", "block", "tor", "leiter", "bruecke", "fall"]:
			continue
		var ds := absf(s - float(d.get("s", 1.0e6))) - float(d.get("ls", 0.6))
		var dq := absf(q - float(d.get("q", 0.0))) - float(d.get("lq", 1.0))
		if y < float(e["top"]) + 2.0:
			k = minf(k, smoothstep(0.3, 2.2, maxf(ds, dq * 0.5)))
	return k


func _versatz(p: Vector3) -> float:
	"""0 … 1: how far the wall stands back at a point – beds, bays, broken blocks (idea: kit_k7_welt._wand_versatz)"""
	var bett := _nz.get_noise_2d(p.y * 3.4, (p.x + p.z) * 0.13 + 77.0)
	var gross := _nz.get_noise_3d(p.x * 0.9, p.y * 0.5, p.z * 0.9)
	var block := _zell.get_noise_3d(p.x, p.y * 1.6, p.z)
	return clampf(0.45 + bett * 0.6 + gross * 0.8 + block * 0.35, 0.0, 1.0)


func _netz(tief: float) -> void:
	var s0: float = sch.s0
	var s1: float = sch.s1
	var qm: float = sch.qmax
	var ist_grat: bool = not sch.grat.is_empty()
	var werte_ := w_()
	var step := 0.5
	var innen := float(sch.grat.get("innen", 22.0))
	var ns := int(ceil((s1 - s0) / step)) + 1
	var qs := PackedFloat32Array()
	var qv := -qm
	while qv < qm:
		qs.append(qv)
		qv += step if absf(qv) < innen else 1.5
	qs.append(qm)
	var nq := qs.size()
	var H := PackedFloat32Array()
	H.resize(ns * nq)
	for i in range(ns):
		for j in range(nq):
			H[i * nq + j] = sch.boden_sq(minf(s0 + i * step, s1), qs[j])
	_gh = H
	_gq = qs
	var v := PackedVector3Array()
	var no := PackedVector3Array()
	var c := PackedColorArray()
	var uv := PackedVector2Array()
	v.resize(ns * nq)
	no.resize(ns * nq)
	c.resize(ns * nq)
	uv.resize(ns * nq)
	for i in range(ns):
		var s := minf(s0 + i * step, s1)
		var F: float = sch._tab(sch._boden_tab, s) if not ist_grat else 0.0
		var wd := _breite(s)
		for j in range(nq):
			var q := qs[j]
			var k := i * nq + j
			var h := H[k]
			var t: Vector2 = sch.tal(s, q)
			var hs := (H[mini(i + 1, ns - 1) * nq + j] - H[maxi(i - 1, 0) * nq + j]) / (step * 2.0)
			var ja := maxi(j - 1, 0)
			var jb := mini(j + 1, nq - 1)
			var hq := (H[i * nq + jb] - H[i * nq + ja]) / maxf(qs[jb] - qs[ja], 0.1)
			var steil := sqrt(hs * hs + hq * hq)
			var ny := 1.0 / sqrt(1.0 + steil * steil)
			var o := Vector3(t.x, h - tiefer(s, q), t.y)
			var rel := h - F if not ist_grat else 0.0
			if tief > 0.0 and not ist_grat and rel > 2.6 and steil > 0.5 and absf(q) < qm - 5.0 and s > s0 + 6.0 and s < s1 - 6.0:
				var am := smoothstep(2.6, 5.0, rel) * smoothstep(0.5, 1.2, steil) * _ding_nah(s, q, h)
				var weg_ := (_versatz(o) * tief) * am                          # only INTO the rock: nothing sticks out
				var d2: Vector2 = sch.qd * signf(q) * weg_
				o.x += d2.x
				o.z += d2.y
			v[k] = o
			# light: recesses and the foot of the walls darker
			var sum := 0.0
			for e in [[-3, 0], [3, 0], [0, -3], [0, 3], [-5, 0], [5, 0]]:
				sum += H[clampi(i + e[0], 0, ns - 1) * nq + clampi(j + e[1], 0, nq - 1)]
			var conc := clampf((sum / 6.0 - h) / 1.5, 0.0, 1.0)
			c[k] = _ecke(s, q, h, rel, ny, conc, wd)
			var n2 := _nz.get_noise_2d(t.x * 1.4, t.y * 1.4)
			var erde := 1.0 - smoothstep(0.35, 1.0, _weg_d(Vector2(s, q)) + n2 * 0.6)
			uv[k] = Vector2(erde * float(werte_["erde"]) + (n2 * 0.5 if erde > 0.3 else 0.0), _weide(s, q, rel))
	var ix := PackedInt32Array()
	for i in range(ns - 1):
		for j in range(nq - 1):
			var a := i * nq + j
			var cc := a + nq
			ix.append_array([a, cc, a + 1, a + 1, cc, cc + 1])
	for t3 in range(0, ix.size(), 3):                          # normals of the shape as it is drawn
		var a := v[ix[t3]]
		var fn := (v[ix[t3 + 2]] - a).cross(v[ix[t3 + 1]] - a)
		for z in range(3):
			no[ix[t3 + z]] += fn
	for k in range(no.size()):
		no[k] = no[k].normalized() * (1.0 if no[k].y >= 0.0 else -1.0)
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v
	arr[Mesh.ARRAY_NORMAL] = no
	arr[Mesh.ARRAY_COLOR] = c
	arr[Mesh.ARRAY_TEX_UV] = uv
	arr[Mesh.ARRAY_INDEX] = ix
	var am2 := ArrayMesh.new()
	am2.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	var mi := MeshInstance3D.new()
	mi.name = "schlucht_netz"
	mi.mesh = am2
	mi.material_override = boden_mt
	add_child(mi)
	_setzen(sch.mesh_mi, "visible", false)
	info_d["ecken"] = v.size()


var _gh := PackedFloat32Array()           # the heights of _netz (0,5 m along s), for thousands of plants: much faster than boden_sq
var _gq := PackedFloat32Array()


func _h(s: float, q: float) -> float:
	var nq := _gq.size()
	var a := clampf((s - float(sch.s0)) / 0.5, 0.0, _gh.size() / nq - 1.001)
	var i := int(a)
	var j := clampi(_gq.bsearch(q, false) - 1, 0, nq - 2)
	var g := clampf((q - _gq[j]) / (_gq[j + 1] - _gq[j]), 0.0, 1.0)
	var o := i * nq + j
	return lerpf(lerpf(_gh[o], _gh[o + 1], g), lerpf(_gh[o + nq], _gh[o + nq + 1], g), a - i)


func _verdecker() -> void:
	"""the walls hide the whole valley behind them from the graphics card (occlusion culling, only the view of the player). The
	hiding surface lies 1 m under the lowest ground within 1,5 m: it never hides anything one could see"""
	var ns := int(ceil((sch.s1 - sch.s0) / 2.0))
	var nq := int(ceil(sch.qmax * 2.0 / 2.0))
	var v := PackedVector3Array()
	var ix := PackedInt32Array()
	for i in range(ns + 1):
		for j in range(nq + 1):
			var s := lerpf(sch.s0, sch.s1, float(i) / ns)
			var q := lerpf(-sch.qmax, sch.qmax, float(j) / nq)
			var h := INF
			for o in [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [-1, -1], [1, -1], [-1, 1]]:      # the lowest around
				h = minf(h, float(sch.boden_sq(s + o[0] * 1.5, q + o[1] * 1.5)))
			var t: Vector2 = sch.tal(s, q)
			v.append(Vector3(t.x, h - 1.0, t.y))
	for i in range(ns):
		for j in range(nq):
			var a := i * (nq + 1) + j
			var b := a + nq + 1
			ix.append_array([a, b, a + 1, a + 1, b, b + 1])
	var oc := ArrayOccluder3D.new()
	oc.set_arrays(v, ix)
	var oi := OccluderInstance3D.new()
	oi.name = "verdecker"
	oi.occluder = oc
	add_child(oi)
	_setzen(m.get_viewport(), "use_occlusion_culling", true)


func _weide(_s: float, _q: float, rel: float) -> float:
	return smoothstep(5.0, 12.0, rel)


func _ecke(s: float, q: float, _h: float, rel: float, ny: float, conc: float, wd: float) -> Color:
	var fuss := (1.0 - smoothstep(0.0, 3.5, rel)) * smoothstep(wd - 2.0, wd + 0.4, absf(q))
	var licht := clampf(1.0 - 0.42 * conc - 0.28 * fuss, 0.0, 1.0)
	var moos := clampf(0.62 - 0.03 * rel + 0.3 * fuss, 0.25, 1.0)
	return Color(licht, moos, clampf(nass_bei(s, q), 0.0, 1.0), clampf(rasen_bei(s, q, rel), 0.0, 1.0) * smoothstep(0.5, 0.8, ny))


# ---- pieces of rock of the course --------------------------------------------------------------------------------------------
func _mauer(g: Vector3, saat: int, rau := 0.14, oben := 0.03) -> ArrayMesh:
	"""a block of the size g of broken rock: its top flat (one walks there), the sides stand back by at most rau"""
	var h := g * 0.5
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(0)
	var off := Vector3(saat * 3.7, saat * 1.3, saat * 5.1)
	for f in range(6):
		if f == 3:
			continue                                          # (the underside: in the ground)
		var ax := f / 2
		var sg := 1.0 if f % 2 == 0 else -1.0
		var u := (ax + 1) % 3
		var w := (ax + 2) % 3
		var nu := clampi(int(ceil(g[u] / 0.32)), 2, 60)
		var nw := clampi(int(ceil(g[w] / 0.32)), 2, 60)
		var P := []
		for i in range(nu + 1):
			for j in range(nw + 1):
				var p := Vector3.ZERO
				p[ax] = h[ax] * sg
				p[u] = lerpf(-h[u], h[u], float(i) / nu)
				p[w] = lerpf(-h[w], h[w], float(j) / nw)
				var a := p + off
				var tief := clampf(0.5 + _zell.get_noise_3d(a.x * 1.7, a.y * 2.6, a.z * 1.7) * 0.5 + _nz.get_noise_3dv(a * 4.0) * 0.5, 0.0, 1.0) * rau
				var hoch := h.y - p.y                                # the last centimetres under the edge: only a little broken
				tief *= 0.3 + 0.7 * smoothstep(0.1, 0.5, hoch)
				p.x -= signf(p.x) * tief * smoothstep(h.x - 0.3, h.x, absf(p.x))
				p.z -= signf(p.z) * tief * smoothstep(h.z - 0.3, h.z, absf(p.z))
				p.y -= smoothstep(h.y - 0.02, h.y, p.y) * oben * (0.5 + 0.5 * _nz.get_noise_2d(a.x * 6.0, a.z * 6.0))
				P.append(p)
		for i in range(nu):
			for j in range(nw):
				var a := i * (nw + 1) + j
				var b := a + nw + 1
				for k in ([a, b + 1, b, a, a + 1, b + 1] if sg > 0.0 else [a, b, b + 1, a, b + 1, a + 1]):
					var p: Vector3 = P[k]
					var unten := smoothstep(-h.y, minf(-h.y + 3.8, h.y), p.y)
					st.set_color(Color(lerpf(0.7, 1.0, unten), lerpf(0.85, 0.5, unten), 0.0))
					st.add_vertex(p)
	st.index()
	st.generate_normals()
	return st.commit()


func _rau(mesh: Mesh, saat: int, k: float, farbe := Color(1.0, 0.55, 0.0)) -> ArrayMesh:
	"""a round piece (sphere) made into a stone: pushed in and out by k (share of its size)"""
	var arr := mesh.surface_get_arrays(0)
	var vv: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
	var idx: PackedInt32Array = arr[Mesh.ARRAY_INDEX]
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(0)
	var o := Vector3(saat * 7.0, saat * 3.0, saat * 11.0)
	var r := maxf(mesh.get_aabb().size.x * 0.5, 0.01)
	for i in idx:
		var p := vv[i].snapped(Vector3.ONE * r * 0.001)
		var n := _nz.get_noise_3dv(p / r * 9.0 + o) + 0.5 * _zell.get_noise_3dv(p / r * 2.4 + o)
		st.set_color(Color(lerpf(0.72, 1.0, smoothstep(-r * 0.6, r * 0.3, p.y)), farbe.g, farbe.b))
		st.add_vertex(p * (1.0 - k * 0.5 + n * k))
	st.index()
	st.generate_normals()
	return st.commit()


func _tritt(rx: float, rz: float, tief: float, saat: int) -> ArrayMesh:
	"""a flat stone to step on: y 0 = its top, an uneven outline, wet and dark towards the water"""
	var n := 26
	var prof := [[0.0, 0.0, 1.0], [0.55, 0.0, 1.0], [0.84, -0.015, 1.0], [0.97, -0.07, 0.95], [1.05, -0.2, 0.75], [1.1, -tief * 0.6, 0.5], [1.16, -tief, 0.4]]
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(0)
	var P := []
	for r in range(prof.size()):
		for i in range(n):
			var a := TAU * i / n
			var e := 1.0 + 0.16 * _nz.get_noise_2d(cos(a) * 9.0 + saat * 13.0, sin(a) * 9.0) + 0.05 * sin(a * 5.0 + saat)
			var f := float(prof[r][0]) * e
			P.append(Vector3(cos(a) * rx * f, float(prof[r][1]) + 0.02 * _nz.get_noise_2d(cos(a) * f * 20.0 + saat, sin(a) * f * 20.0), sin(a) * rz * f))
	for r in range(prof.size() - 1):
		for i in range(n):
			var i2 := (i + 1) % n
			for k in [[r, i], [r, i2], [r + 1, i2], [r, i], [r + 1, i2], [r + 1, i]]:
				var l := float(prof[k[0]][2])
				st.set_color(Color(lerpf(0.7, 1.0, l), 0.35, smoothstep(0.9, 0.5, l)))
				st.add_vertex(P[int(k[0]) * n + int(k[1])])
	st.index()
	st.generate_normals()
	return st.commit()


func _felsteile() -> void:
	var saat := 0
	var alt_sh: Shader = KitS._fels_sh
	var netz = sch.mesh_mi if sch != null else null            # (Kapitel 3: no gorge)
	for x in par.holder.find_children("*", "MeshInstance3D", true, false):
		var mi: MeshInstance3D = x
		var am = mi.material_override
		if not (am is ShaderMaterial) or (am as ShaderMaterial).shader != alt_sh or mi == netz or is_ancestor_of(mi):
			continue
		saat += 1
		if mi.mesh is CylinderMesh:                            # the oval cap on a box: the new block needs none
			_setzen(mi, "visible", false)
			continue
		if mi.mesh is BoxMesh:
			var g: Vector3 = (mi.mesh as BoxMesh).size
			_setzen(mi, "mesh", _mauer(g, saat, clampf(minf(g.x, g.z) * 0.28, 0.04, 0.3)))
		elif mi.mesh is SphereMesh:                            # (Kapitel 3: the Seeblock keeps its shape, signs and box lie on it)
			_setzen(mi, "mesh", _rau(mi.mesh, saat, 0.2) if sch != null else StilFels.faerben(mi.mesh, Color(1.0, 0.4, 0.0)))
		_setzen(mi, "material_override", fels_mt)
	info_d["felsteile"] = saat
	for id in par.dinge:
		var e: Dictionary = par.dinge[id]
		var d: Dictionary = e["d"]
		if e.get("band") != null:                              # the edge one can grab: light, worn rock along the front and the back
			var b: MeshInstance3D = e["band"]
			_setzen(b, "visible", false)
			var g: Vector3 = (b.mesh as BoxMesh).size
			for z in [1.0, -1.0]:
				var k := MeshInstance3D.new()
				k.mesh = _mauer(Vector3(g.x, 0.13, 0.2), saat + int(z) + 2, 0.03, 0.012)
				k.material_override = kante_mt
				b.get_parent().add_child(k)
				k.position = Vector3(0, 0.04 - 0.055, z * (g.z * 0.5 - 0.09))
				_eigene_kinder.append(k)
		if str(d["art"]) == "stein" and e["node"] != null:       # (node = top − 0.35)
			for mi in (e["node"] as Node3D).get_children():
				if mi is MeshInstance3D and (mi as MeshInstance3D).layers & 1 and (mi as MeshInstance3D).material_override == fels_mt:
					saat += 1
					_setzen(mi, "mesh", _tritt(float(d["lq"]) * 1.2, float(d["ls"]) * 1.2, (float(d["top"]) if d.has("top") else maxf(float(e["top"]) - float(par._H(e["c"].x, e["c"].y)), 0.35)) + 0.45, saat))
					_setzen(mi, "scale", Vector3.ONE)
					_setzen(mi, "position", Vector3(0, 0.35 + 0.015, 0))


var _eigene_kinder: Array = []           # new nodes that hang under others (abbauen removes them)


# ---- scattered rock -----------------------------------------------------------------------------------------------------------
func _viele(mesh: Mesh, xs: Array, mt: Material, weit := 0.0, schatten := false, cols := []) -> void:
	"""a MultiMesh in cells of 26 m"""
	var zellen := {}
	for i in range(xs.size()):
		var o: Vector3 = (xs[i] as Transform3D).origin
		var z := Vector2i(floori(o.x / ZELLE), floori(o.z / ZELLE))
		if not zellen.has(z):
			zellen[z] = []
		zellen[z].append(i)
	for z in zellen:
		var L: Array = zellen[z]
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true                                   # (always: without colours of their own some copies took over the colour of
		                                                       # what was drawn before them - the ferns of Kapitel 4 were dark blue, 24.12.2026)
		mm.mesh = mesh
		mm.instance_count = L.size()
		for i in range(L.size()):
			mm.set_instance_transform(i, xs[L[i]])
			mm.set_instance_color(i, cols[L[i]] if not cols.is_empty() else Color.WHITE)
		var vi := MultiMeshInstance3D.new()
		vi.multimesh = mm
		vi.material_override = mt
		vi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if schatten else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if weit > 0.0:
			vi.visibility_range_end = weit + ZELLE * 0.71
		add_child(vi)


func _streu(ton: Color) -> void:
	"""the rocks of kit_schlucht.gd at the same places and as big as before (the camera counts on them), in real shapes"""
	var mt := _stein_mt(ton)
	var T: Dictionary = sch.streu
	for art in T:
		var e: Dictionary = T[art]
		if is_instance_valid(e["mi"]):
			_setzen(e["mi"], "visible", false)
	var wand_mt := _fels(w_()["ton"], float(w_()["moos"]) * 0.7)
	_fels_extra.append(wand_mt)
	var L := {"round": [], "block": [], "slab": []}
	var arten := ["round", "block", "slab"]
	var i := 0
	var W := {"round": [], "block": [], "slab": []}               # half in the wall: the rock of the wall, set in deeper
	for art in ["blk", "brocken"]:
		for xf in (T[art]["xs"] if T.has(art) else []):
			var t: Transform3D = xf
			if art == "brocken" or _ny(t.origin) < 0.75:
				var pq: Vector2 = sch.sq(Vector2(t.origin.x, t.origin.z))
				var hinein: Vector2 = sch.qd * signf(pq.y) * (0.35 * t.basis.get_scale().z if sch.grat.is_empty() else 0.0)
				t.origin += Vector3(hinein.x, 0, hinein.y)
				W[arten[i % 3]].append(Transform3D(t.basis * Basis.from_scale(Vector3(1.0, 1.05, 1.0)), t.origin - Vector3(0, 0.35 * t.basis.get_scale().y, 0)))
				i += 1
				continue
			var form: String = arten[i % 3]
			i += 1
			t.origin -= Vector3(0, 0.3 * t.basis.get_scale().y, 0)      # (their middle is higher than that of the ball)
			t.basis = t.basis * Basis.from_scale(Vector3(0.95, 0.95, 0.95) if form != "slab" else Vector3(0.8, 1.35, 0.95))
			L[form].append(t)
	for form in L:
		_viele(Streu.rock_mesh(form), L[form], mt, 0.0, true)
		_viele(Streu.rock_mesh(form), W[form], wand_mt, 0.0, true)
	var G := [[], [], []]
	for xf in (T["geroell"]["xs"] if T.has("geroell") else []):
		var t: Transform3D = xf
		if _ny(t.origin) < 0.8:                                # (nothing small sticks to a steep wall)
			continue
		var g := t.basis.get_scale().z
		G[i % 3].append(Transform3D(Basis(Vector3.UP, i * 2.4).scaled(Vector3.ONE * clampf(g * 3.4, 0.5, 1.15)), t.origin - Vector3(0, 0.04, 0)))
		i += 1
	for v in range(3):
		_viele(Streu.stones_mesh(v), G[v], mt, 45.0)
	# ledges and slabs that stick out of the walls: rough blocks in the rock of the wall
	var S := [[], [], []]
	for art in ["sims", "dach"]:
		for xf in (T[art]["xs"] if T.has(art) else []):
			S[i % 3].append(xf)
			i += 1
	for v in range(3):
		if not S[v].is_empty():
			_viele(_brocken(v), S[v], fels_mt, 0.0, true)
	var Z: Array = T["zaehne"]["xs"] if T.has("zaehne") else []
	if not Z.is_empty():
		var zz := []
		for xf in Z:
			var t: Transform3D = xf
			t.origin.y -= 0.45 * t.basis.get_scale().y
			t.basis = t.basis * Basis.from_scale(Vector3(0.95, 0.75, 0.95))
			zz.append(t)
		_viele(Streu.rock_mesh("karst2"), zz, mt, 0.0, true)


func _ny(o: Vector3) -> float:
	"""how level the ground is at a valley point (1 = flat)"""
	var p: Vector2 = sch.sq(Vector2(o.x, o.z))
	var hs: float = float(sch.boden_sq(p.x + 0.5, p.y)) - float(sch.boden_sq(p.x - 0.5, p.y))
	var hq: float = float(sch.boden_sq(p.x, p.y + 0.5)) - float(sch.boden_sq(p.x, p.y - 0.5))
	return 1.0 / sqrt(1.0 + hs * hs + hq * hq)


func _brocken(v: int) -> ArrayMesh:
	"""a rough slab in the unit box (scaled by its place)"""
	var b := BoxMesh.new()
	b.size = Vector3.ONE
	b.subdivide_width = 5
	b.subdivide_height = 4
	b.subdivide_depth = 7
	var arr := b.surface_get_arrays(0)
	var vv: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(0)
	for i in (arr[Mesh.ARRAY_INDEX] as PackedInt32Array):
		var p := vv[i].snapped(Vector3.ONE * 0.001)
		var r := p * 2.0
		var l := pow(pow(absf(r.x), 5.0) + pow(absf(r.y), 5.0) + pow(absf(r.z), 5.0), 0.2)      # a box with round corners
		var q := p / maxf(l, 0.6) * (1.0 + 0.28 * _nz.get_noise_3dv(p * 14.0 + Vector3.ONE * v * 31.0) + 0.12 * _zell.get_noise_3dv(p * 4.0 + Vector3.ONE * v * 9.0))
		st.set_color(Color(lerpf(0.7, 1.0, smoothstep(-0.5, 0.1, p.y)), 0.75, 0.0))
		st.add_vertex(q)
	st.index()
	st.generate_normals()
	return st.commit()


# ---- plants ------------------------------------------------------------------------------------------------------------------
static func farn_mesh(v: int) -> ArrayMesh:
	"""a fern: arched fronds, each with leaflets that get shorter towards the tip; colour a = height (wind)"""
	var rng := RandomNumberGenerator.new()
	rng.seed = 880 + v
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 9 + v * 2
	for i in range(n):
		var a := TAU * i / n + rng.randf_range(-0.25, 0.25)
		var d := Vector3(cos(a), 0, sin(a))
		var q := Vector3(-sin(a), 0, cos(a))
		var L := rng.randf_range(0.5, 0.85)
		var hoch := rng.randf_range(0.34, 0.55)
		var gr := Color(0.27, 0.4, 0.06).lerp(Color(0.45, 0.5, 0.1), rng.randf())
		var N := 9
		for k in range(N):
			var f := float(k) / N
			var g := float(k + 1) / N
			var p := d * L * f + Vector3(0, hoch * sin(minf(f * 2.3, 2.75)), 0)
			var p2 := d * L * g + Vector3(0, hoch * sin(minf(g * 2.3, 2.75)), 0)
			var br := 0.17 * sin(clampf(f * 1.05 + 0.16, 0.0, 1.0) * PI) * L / 0.7
			for sd in [-1.0, 1.0]:
				var sp: Vector3 = p2 + q * sd * br + d * 0.05 - Vector3(0, br * 0.35, 0)
				var c := gr.lightened(0.12 * f)
				for e in [[p, 0.8], [sp, 1.1], [p2 + (p2 - p) * 0.25, 0.95]]:
					st.set_normal((Vector3.UP + d * 0.25).normalized())
					var cc: Color = c * float(e[1])
					cc.a = (e[0] as Vector3).y * 0.5
					st.set_color(cc)
					st.add_vertex(e[0])
	return st.commit()


func _pflanzen(w: Dictionary) -> void:
	var weit := 27.0 if str(m.quality) == "medium" else 52.0
	var gm := ShaderMaterial.new()
	gm.shader = load("res://shaders/halme_nah.gdshader")
	gm = _matt(gm, 0.03)
	gm.set_shader_parameter("noise_tex", m.noise_tex)
	gm.set_shader_parameter("t_halme", load("res://texturen/boden_halme.png"))
	gm.set_shader_parameter("fade_far", weit)
	gm.set_shader_parameter("tal_inv", bt.tal.global_transform.affine_inverse())
	gm.set_shader_parameter("grass_tint", GRAS_TON)
	gm.set_shader_parameter("wind", maxf(float(m.wind), 0.01))
	_merken(gm, true)
	_gras_mt = gm
	var fm: ShaderMaterial = Streu.flower_mat(m).duplicate()
	fm.set_shader_parameter("fade_far", weit)
	fm.set_shader_parameter("wind", maxf(float(m.wind), 0.01))
	fm.set_shader_parameter("snow_amount", 0.0)
	_merken(fm, true)
	var rng := RandomNumberGenerator.new()
	rng.seed = 4711
	var X := [[], []]
	var C := [[], []]
	var B := [[], [], []]
	var ist_grat: bool = not sch.grat.is_empty()
	var dichte := float(w["gras"]) * (1.0 if str(m.quality) == "medium" else 1.4)
	var fl_s: float = sch.s1 - sch.s0
	var decks: Array = par._decks
	for _i in range(int(fl_s * sch.qmax * 2.0 * dichte)):
		var s := rng.randf_range(sch.s0, sch.s1)
		var q := rng.randf_range(-sch.qmax, sch.qmax)
		var r1 := rng.randf()
		var r2 := rng.randf()
		var rot := rng.randf() * TAU
		var gr := rng.randf_range(0.75, 1.3)
		if kahl(s, q):
			continue
		var h := _h(s, q)
		var rel: float = h - float(sch._tab(sch._boden_tab, s)) if not ist_grat else 0.0
		var d := rasen_bei(s, q, rel)
		if d < 0.22 + 0.6 * r1:
			continue
		var wd := _weg_d(Vector2(s, q))
		if wd < 0.5 + 0.6 * r1 or nass_bei(s, q) > 0.55 + 0.3 * r1:
			continue
		var e := 0.35
		var hs: float = _h(s + e, q) - _h(s - e, q)
		var hq: float = _h(s, q + e) - _h(s, q - e)
		var a: Vector2 = -(sch.d * hs + sch.qd * hq)
		var no := Vector3(a.x, 2.0 * e, a.y).normalized()
		if no.y < 0.74 + 0.1 * r2:
			continue
		var t: Vector2 = sch.tal(s, q)
		var auf := false
		for dk in decks:
			if absf(t.x - dk[0].x) + absf(t.y - dk[0].y) < 14.0 and par._in(dk, t, 0.15) and h < float(dk[3]) + 0.3:
				auf = true
				break
		if auf:
			continue
		var bx := Vector3(cos(rot), 0, sin(rot))
		bx = (bx - no * bx.dot(no)).normalized()
		var n := _nz.get_noise_2d(t.x * 1.5, t.y * 1.5)
		var sc := gr * (0.7 + 0.45 * smoothstep(0.6, 2.2, wd)) * (1.0 + 0.45 * n) * lerpf(0.7, 1.0, d)
		var v := 0 if r2 < 0.62 and wd > 1.3 and d > 0.5 else 1
		X[v].append(Transform3D(Basis(bx * sc, no * sc * (0.85 + 0.5 * r1), bx.cross(no).normalized() * sc), Vector3(t.x, h - 0.03, t.y)))
		var we := _weide(s, q, rel)
		C[v].append(Color(0.31, 0.44, 0.13).lerp(Color(0.5, 0.53, 0.21), clampf(we * 0.7 + 0.3 + n * 0.9, 0.0, 1.0)))
		if rng.randf() < float(w["blumen"]) * (0.25 + smoothstep(0.0, 0.35, _nz.get_noise_2d(t.x * 0.8 + 40.0, t.y * 0.8))) and wd > 0.9:
			B[0 if n > 0.1 else (1 if n > -0.12 else 2)].append(Transform3D(Basis(Vector3.UP, rot).scaled(Vector3.ONE * (0.8 + 0.5 * r1)), Vector3(t.x, h - 0.02, t.y)))
	_viele(Nah.tuft_mesh(0), X[0], gm, weit, false, C[0])
	_viele(Nah.tuft_mesh(1), X[1], gm, weit, false, C[1])
	for v in range(3):
		_viele(Streu.flowers_mesh(v), B[v], fm, weit)
	var fa := ShaderMaterial.new()
	fa.shader = load("res://shaders/farn.gdshader")
	fa.set_shader_parameter("noise_tex", m.noise_tex)
	fa.set_shader_parameter("fade_far", weit)
	fa.set_shader_parameter("wind", maxf(float(m.wind), 0.01))
	if int(w["farn"]) > 0:
		_merken(fa, true)
		_farn_mt = fa
	# fern: at the old places, and more of it at the foot of the walls
	var F := [[], []]
	var nf := int(w["farn"])
	if nf > 0:
		for xf in (sch.streu["farn"]["xs"] if sch.streu.has("farn") else []):
			F[F[0].size() % 2].append(Transform3D((xf as Transform3D).basis.scaled(Vector3.ONE * 0.95), (xf as Transform3D).origin - Vector3(0, 0.02, 0)))
		for _i in range(nf * 3):
			if F[0].size() + F[1].size() >= nf:
				break
			var s := rng.randf_range(sch.s0 + 4.0, sch.s1 - 4.0)
			var q := (-1.0 if rng.randf() < 0.5 else 1.0) * (_breite(s) + rng.randf_range(-1.3, 1.9))
			var t: Vector2 = sch.tal(s, q)
			if sch._kanal_bei(s, q) or nass_bei(s, q) > 0.7 or _nz.get_noise_2d(t.x, t.y) < -0.1 or kahl(s, q) or _weg_d(Vector2(s, q)) < 1.5:
				continue
			var auf := false
			for dk in decks:
				auf = auf or par._in(dk, t, 0.3)
			if auf:
				continue
			F[rng.randi() % 2].append(Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * rng.randf_range(0.6, 1.35)), Vector3(t.x, float(sch.boden_sq(s, q)) - 0.03, t.y)))
		for v in range(2):
			_viele(farn_mesh(v), F[v], fa, weit)
	info_d["gras"] = X[0].size() + X[1].size()
	info_d["blumen"] = B[0].size() + B[1].size() + B[2].size()
	info_d["farn"] = F[0].size() + F[1].size()
	# the trees on the rim: the same places and heights
	var baeume := {"larch": [], "arve": [], "spruce": []}
	var i := 0
	for xf in (sch.streu["stamm"]["xs"] if sch.streu.has("stamm") else []):
		var o: Vector3 = (xf as Transform3D).origin
		var hb: float = (xf as Transform3D).basis.get_scale().y
		var art: String = ["larch", "arve", "larch", "spruce"][i % 4]
		baeume[art].append([Vector3(o.x, o.y - hb * 0.5 - 0.2, o.z), i * 1.7, hb * 1.25 / 10.0])
		i += 1
	for art in baeume:
		if not baeume[art].is_empty():
			_bib.many(art, baeume[art], {"season": "sommer", "noob": true} if art != "arve" else {"col": "33522c", "noob": true})


func info() -> Dictionary:
	return info_d.merged({"an": an_ist, "licht": snappedf(_licht_k, 0.01)})
