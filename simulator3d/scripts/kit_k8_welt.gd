extends Node
## Kapitel 8: das BILD des Tals der Hirten – gebaut in die laufende Szene «Bergtal», solange das Kapitel läuft (das Bergtal selbst ist
## so lange unsichtbar). Wie kit_k8_welt.gd, Form: kit_k8_gelaende.gd, Orte: kit_k8_orte.gd, Bauten: kit_k8_kulissen.gd. Teile:
##   * Boden (1 m), Hang über den Wänden, Felswände (Linien D = 0), dazu die Wände der beiden Schluchten unter der Kante, die Dächer
##     der vier Höhlen mit ihren Mündern, sieben Bäche, Wasserfälle, Bäume, Blumen, Gras, Blöcke, helle Steine am Pfad
##   * Licht: warme Sonne den ganzen Weg, in den Höhlen dunkel; Tiere und Vögel nur in der Nähe
## teile[name] -> Node3D für alles, was das Spiel bewegt (Lage und Achsen: Kopf von kit_k8_kulissen.gd).
## «einfach» / Lite / Web: gleiches Tal, gröber, wenig Gras und Blumen, keine Schwebeteilchen, keine Gischt.

const G = preload("res://scripts/kit_k8_gelaende.gd")
const Bt = preload("res://scripts/bergtal.gd")
const Bib = preload("res://scripts/kit_k6_bib.gd")
const Quality = preload("res://scripts/quality.gd")
const Texturen = preload("res://scripts/bergtal_texturen.gd")
const Streu = preload("res://scripts/boden_streu.gd")
const Nah = preload("res://scripts/boden_nah.gd")
const Natur = preload("res://scripts/grafik_natur.gd")

const Kulissen = preload("res://scripts/kit_k8_kulissen.gd")
const O = preload("res://scripts/kit_k8_orte.gd")

const TIEF := 430.0                    # the meshes with the ground material lie in a node lifted by this: the shader of the
                                       # Bergtal draws lush meadow only below ~300 m (valley height), this valley is at 680
const FELS_TON := Color(0.44, 0.375, 0.275)
const SICHT := 170.0                   # nothing here is seen farther (the longest view is ~75 m)

var bt
var m
var lite := false                      # Lite, «einfach», Web: fewer plants, coarser walls
var holder: Node3D
var bib
var info_d := {}
var fels_mt: ShaderMaterial
var _fertig := false
var _versteckt: Array = []
var _lauer: Array = []                 # hidden when we came
var _wieder := {}                      # of those: shown by the Bergtal in the meantime
var _season_alt = null
var _kugeln: Array = []
var _absaetze: Array = []              # [point, normal] of ledges in the walls: plants
var _faelle: Array = []
var _motten: CPUParticles3D = null
var _amb := -1.0
var _wand: Array = []                  # per line: {n, m, p: PackedVector3Array} - the grid of the wall (falls, tests)
var kul = null
var teile := {}                        # name -> Node3D the game may move or ask for (kit_k8_kulissen.gd)
var kronen: Array = []                 # [place, turn, size] of arolla pines the scenery wants
var decks: Array = []                  # what we added to bt.decks (the ledge of the ibex goats)
var tiere: Array = []                  # {n: actor, i: index in BEWOHNER}
var kahl_extra: Array = []             # [Vector2, r]: nothing grows here (kit_k8_kulissen.gd)
var _nz: FastNoiseLite
var _nz2: FastNoiseLite
var _zell: FastNoiseLite


func bauen(bt_, lite_ := false) -> void:
	var t0 := Time.get_ticks_msec()
	bt = bt_
	m = bt.m
	lite = lite_ or bool(bt.lite) or Quality.lite() or str(m.quality) == "simple"
	G.generate()
	G.alle_kacheln()
	info_d["kacheln_ms"] = Time.get_ticks_msec() - t0
	if m.get("season") != null:
		_season_alt = str(m.season)
		m.season = "6"
	Bt.aussen_fn = Callable(self, "_h")
	var R: Rect2i = G.bereich()
	Bt.aussen_rect = Rect2(R.position.x * G.K, R.position.y * G.K, R.size.x * G.K, R.size.y * G.K)
	name = "k8_welt"
	process_priority = 100                                   # after kit_abenteuer._licht
	bt.tal.add_child(self)
	holder = Node3D.new()
	holder.name = "k8_tal"
	bt.tal.add_child(holder)
	_bergtal_weg()
	_nz = FastNoiseLite.new()
	_nz.seed = 17
	_nz.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	_nz.frequency = 1.0 / 11.0
	_nz.fractal_octaves = 3
	_nz2 = FastNoiseLite.new()
	_nz2.seed = 18
	_nz2.frequency = 1.0 / 2.6
	_nz2.fractal_octaves = 2
	_zell = FastNoiseLite.new()
	_zell.seed = 19
	_zell.noise_type = FastNoiseLite.TYPE_CELLULAR
	_zell.cellular_return_type = FastNoiseLite.RETURN_CELL_VALUE
	_zell.cellular_jitter = 0.9
	_zell.frequency = 1.0 / 3.4
	_zell.domain_warp_enabled = true
	_zell.domain_warp_amplitude = 2.5
	_zell.domain_warp_frequency = 0.09
	_fels_material()
	_boden_netz()
	_hang_netz()
	var t1 := Time.get_ticks_msec()
	_waende_netz()
	_schluchtwaende()
	_daecher()
	_ferne()
	var t2 := Time.get_ticks_msec()
	bib = Bib.new(m, bt.s, holder, bt.tal.transform)
	_wasser()
	kul = Kulissen.new(self)
	kul.bauen()
	_baeume()
	_steine()
	if not kronen.is_empty():
		bib.many("arve", kronen, {"col": "33522c"})
	bib.finish()
	var t3 := Time.get_ticks_msec()
	_wiese()
	_hoehlenboden()
	if not lite:
		_schweben()
	_voegel_bauen()
	_fertig = true
	info_d = {"ms": Time.get_ticks_msec() - t0, "netze_ms": t1 - t0, "waende_ms": t2 - t1, "dinge_ms": t3 - t2, "wiese_ms": Time.get_ticks_msec() - t3, "lite": lite}.merged(info_d)
	print("K8-Welt: ", info_d)


func _h(x: float, z: float) -> float:
	return G.hoehe(x, z) if G.nah(x, z) else 700.0


func _bergtal_weg() -> void:
	"""the Bergtal is not drawn while one is behind the rock wall (its ring of far
	mountains neither: from up here its peaks are bare triangles - _ferne() draws ours)"""
	for c in bt.tal.get_children():
		if c == self or c == holder or not (c is Node3D) or str(c.name).begins_with("kit_") or str(c.name).begins_with("maggie"):
			continue
		if not (c as Node3D).visible:                            # hidden already - but the Bergtal may show it again (_bleibt_weg)
			_lauer.append(c)
			continue
		(c as Node3D).visible = false
		_versteckt.append([c, c.process_mode])
		c.process_mode = Node.PROCESS_MODE_DISABLED
	info_d["versteckt"] = _versteckt.size()


func _bleibt_weg() -> void:
	"""what the Bergtal shows again while we are here (rock teeth on the ridges, trees by distance) goes away again"""
	var n := 0
	for v in _versteckt:
		if is_instance_valid(v[0]) and (v[0] as Node3D).visible:
			(v[0] as Node3D).visible = false
			n += 1
	for c in _lauer:
		if is_instance_valid(c) and (c as Node3D).visible:
			(c as Node3D).visible = false
			n += 1
			_wieder[c] = true
	info_d["wieder_weg"] = int(info_d.get("wieder_weg", 0)) + n


func aufraeumen() -> void:
	if not _fertig:
		return
	_fertig = false
	if Bt.aussen_fn == Callable(self, "_h"):
		Bt.aussen_fn = Callable()
		Bt.aussen_rect = Rect2()
	for v in _versteckt:
		if is_instance_valid(v[0]):
			(v[0] as Node3D).visible = true
			(v[0] as Node).process_mode = v[1]
	_versteckt.clear()
	for c in _wieder:
		if is_instance_valid(c):
			(c as Node3D).visible = true
	_wieder.clear()
	_lauer.clear()
	for a in tiere:
		if is_instance_valid(a["n"]):
			a["n"].queue_free()
	tiere.clear()
	for v in _voegel:
		if is_instance_valid(v["n"]):
			v["n"].queue_free()
	_voegel.clear()
	if bt != null:
		for dk in decks:
			bt.decks.erase(dk)
	decks.clear()
	teile.clear()
	G.sperren.clear()
	if holder != null and is_instance_valid(holder):
		holder.queue_free()
	if m != null and m.env != null:
		m.env.fog_density = 0.0035
		m.env.fog_sky_affect = 0.35
		m.env.fog_aerial_perspective = 0.35
	if m != null and _season_alt != null:
		m.season = _season_alt
	if is_inside_tree():
		queue_free()


func _exit_tree() -> void:
	if Bt.aussen_fn == Callable(self, "_h"):
		Bt.aussen_fn = Callable()
		Bt.aussen_rect = Rect2()


func info() -> Dictionary:
	return info_d


func kugeln_welt() -> Array:
	return _kugeln


# =======================================================================================================================
# ground
# =======================================================================================================================
const C_WIESE := Color(0.35, 0.5, 0.16)
const C_SAFTIG := Color(0.27, 0.45, 0.14)
const C_GOLD := Color(0.5, 0.55, 0.2)
const C_MOOS := Color(0.22, 0.3, 0.11)
const C_FUSS := Color(0.26, 0.4, 0.13)                   # at the foot of the walls: moss and grass, no bare grey
const C_KIES := Color(0.62, 0.57, 0.47)
const C_ERDE := Color(0.47, 0.385, 0.26)
const C_DUNKEL := Color(0.42, 0.37, 0.30)


func _dunkel(p: Vector2) -> float:
	"""1 = deep in a cave … 0 = outside"""
	return G.dunkel(p)


const C_GEROELL := Color(0.78, 0.73, 0.65)


func _geroell(p: Vector2, s: float) -> float:
	"""0 … 1: the bare scree of station 5 (the ways beside it are far enough away)"""
	return smoothstep(758.0, 768.0, s) * (1.0 - smoothstep(836.0, 858.0, s)) * clampf(1.15 + _nz.get_noise_2dv(p * 0.9) * 1.2, 0.0, 1.0)


func _farbe(x: float, z: float, D: float, s: float) -> Color:
	var p := Vector2(x, z)
	var n := _nz.get_noise_2d(x * 0.6, z * 0.6)
	var n2 := _nz2.get_noise_2d(x, z)
	var du := _dunkel(p)
	var c := C_WIESE.lerp(C_GOLD, clampf(0.45 + n * 1.3 + float(_abschnitt(s + n * 14.0)[2]), 0.0, 1.0) * 0.8)
	var b: Vector2 = G.bach_bei(p)
	c = c.lerp(C_SAFTIG, 1.0 - smoothstep(2.0, 6.0, b.x))
	c = c.lerp(C_FUSS, (1.0 - smoothstep(0.6, 3.6, D + n * 2.0)) * 0.85)
	c = c.lerp(C_KIES, (1.0 - smoothstep(1.3, 2.1, b.x + n2 * 0.7)))
	var ge := _geroell(p, s)
	c = c.lerp(C_GEROELL * (0.86 + 0.5 * n2), ge * 0.92)
	var pf: float = G.pfad_d(p)
	c = c.lerp(C_ERDE.lerp(C_KIES, 0.45 + n2), (1.0 - smoothstep(0.4, 1.15, pf + n2 * 0.5 + n * 0.3)) * 0.95 * (1.0 - du) * (1.0 - 0.7 * ge))
	c = c.lerp(C_ERDE.lerp(C_KIES, 0.3 + n2), _kahl(p) * 0.8)
	c = c.lerp(C_KIES.darkened(0.25), 0.8 * (1.0 - smoothstep(2.2, 3.6, G.wert(x, z, 4))) * (1.0 if s < 60.0 or (s > 1320.0 and s < 1350.0) else 0.0))
	if G.tiefe(p) > 0.5:                                      # the ground of a gorge: gravel and wet moss
		c = C_KIES.darkened(0.3).lerp(C_MOOS, clampf(0.4 + n * 1.5, 0.0, 0.8))
	return c.lerp(C_DUNKEL if x < -800.0 else Color(0.62, 0.52, 0.36) * (0.85 + 0.6 * n2), du if x < -800.0 else minf(1.0, du * 2.4))


# trodden or bare ground: [place, place, r] (names of kit_k8_orte.gd)
const KAHL := [["rast_feuer", "rast_feuer", 2.6], ["zeichen", "rast", 0.7], ["mauer_zeichen", "mauer_zeichen", 1.0], ["rutsch_oben", "rutsch_oben", 3.4], ["stamm_a", "stamm_a", 4.6], ["stamm_b", "stamm_b", 3.0],
		["band_auf", "band_auf", 1.1], ["ritz_1", "ritz_1", 0.9], ["ritz_2", "ritz_2", 0.9], ["ritz_3", "ritz_3", 0.9], ["drehstein_1", "drehstein_3", 1.5], ["griffe_unten", "griffe_unten", 2.0],
		["griffe_oben", "griffe_oben", 1.2], ["bruecke_a", "bruecke_a", 1.8], ["bruecke_b", "bruecke_b", 1.8], ["hoehle_ein", "hoehle_ein", 2.0]]
var _kahl_l: Array = []


func _kahl(p: Vector2) -> float:
	if _kahl_l.is_empty():
		for e in KAHL:
			_kahl_l.append([O.ort(e[0]), O.ort(e[1]) + Vector2(0.01, 0), float(e[2])])
		for e in kahl_extra:
			_kahl_l.append([e[0], e[0] + Vector2(0.01, 0), float(e[1])])
	var k := 0.0
	for e in _kahl_l:
		if absf(p.x - e[0].x) < 16.0 and absf(p.y - e[0].y) < 16.0:
			k = maxf(k, 1.0 - smoothstep(e[2] * 0.6, e[2] * 1.35, p.distance_to(Geometry2D.get_closest_point_to_segment(p, e[0], e[1]))))
	return k


func _raster(step: float, nimm: Callable, hoch: Callable, farbe: Callable, tief: float, schatten: bool, weich := 0.0) -> int:
	"""a ground mesh in pieces of 32 m: nimm(D) = is this corner wanted (a square is drawn when all four are), hoch /
	farbe(x, z, D)"""
	var R: Rect2i = G.bereich()
	var per := int(G.K / step)
	var tri := 0
	var pp := per + 3                                        # with one more row round the tile: the normals
	for kz in range(R.position.y, R.end.y):
		for kx in range(R.position.x, R.end.x):
			if not G.nah((kx + 0.5) * G.K, (kz + 0.5) * G.K):
				continue
			var x0 := kx * G.K
			var z0 := kz * G.K
			var ok := []
			var idx := {}
			var v := PackedVector3Array()
			var c := PackedColorArray()
			var no := PackedVector3Array()
			var uv := PackedVector2Array()
			var ix := PackedInt32Array()
			var Dn := PackedFloat32Array()
			Dn.resize((per + 1) * (per + 1))
			var hat := false
			for j in range(per + 1):
				for i in range(per + 1):
					var D: float = G.abstand(x0 + i * step, z0 + j * step)
					var q: bool = nimm.call(D)
					Dn[j * (per + 1) + i] = D
					hat = hat or q
					ok.append(q)
			if not hat:
				continue
			var H := PackedFloat32Array()
			H.resize(pp * pp)
			H.fill(INF)
			var hole := func(i: int, j: int) -> float:           # (i, j from −1)
				var o := (j + 1) * pp + i + 1
				if H[o] == INF:
					var x: float = x0 + i * step
					var z: float = z0 + j * step
					H[o] = hoch.call(x, z, G.abstand(x, z))
				return H[o]
			for j in range(per):
				for i in range(per):
					var o := j * (per + 1) + i
					if not (ok[o] and ok[o + 1] and ok[o + per + 1] and ok[o + per + 2]):
						continue
					var e := []
					for q in [o, o + 1, o + per + 1, o + per + 2]:
						if not idx.has(q):
							var x: float = x0 + (q % (per + 1)) * step
							var z: float = z0 + (q / (per + 1)) * step
							var qi: int = q % (per + 1)
							var qj: int = q / (per + 1)
							var D := Dn[q]
							var h: float = hole.call(qi, qj)
							var n := Vector3(hole.call(qi - 1, qj) - hole.call(qi + 1, qj), 2.0 * step, hole.call(qi, qj - 1) - hole.call(qi, qj + 1)).normalized()
							n = (n + Vector3.UP * weich).normalized()        # banks stay meadow and moss (the shader paints steep ground grey)
							idx[q] = v.size()
							v.append(Vector3(x, h - tief, z))
							no.append(n)
							uv.append(Vector2(n.x, n.z))
							c.append(farbe.call(x, z, D))
						e.append(idx[q])
					ix.append_array([e[0], e[1], e[2], e[1], e[3], e[2]])
			if ix.is_empty():
				continue
			tri += ix.size() / 3
			var arr := []
			arr.resize(Mesh.ARRAY_MAX)
			arr[Mesh.ARRAY_VERTEX] = v
			arr[Mesh.ARRAY_NORMAL] = no
			arr[Mesh.ARRAY_COLOR] = c
			arr[Mesh.ARRAY_TEX_UV] = uv
			arr[Mesh.ARRAY_INDEX] = ix
			var am := ArrayMesh.new()
			am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
			var mi: MeshInstance3D = m.add_mesh(holder, am, Vector3(0, tief, 0), bt._gm, "ground" if m.tmats.has("ground") else "x")
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if schatten and not lite else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.visibility_range_end = SICHT
	return tri


func _boden_netz() -> void:
	info_d["boden_dreiecke"] = _raster(1.0, func(D: float): return D > -1.8, func(x: float, z: float, _D: float): return G.boden(x, z),
			func(x: float, z: float, D: float): return _farbe(x, z, D, G.wert(x, z, 3)), TIEF, false, 0.9)


func hang_y(x: float, z: float, D: float) -> float:
	"""the slope above the walls: from just under their rounded edge gently up, away from the valley"""
	return G.boden(x, z) + G.tiefe(Vector2(x, z)) + G.wert(x, z, 2) + 0.4 - 3.5 * (1.0 - smoothstep(4.5, 7.0, -D)) + 0.42 * maxf(-D - 6.0, 0.0) \
			+ _nz.get_noise_2d(x * 0.5, z * 0.5) * minf(-D * 0.3, 4.0)


func _hang_netz() -> void:
	info_d["hang_dreiecke"] = _raster(4.0 if lite else 2.0, func(D: float): return D < -2.6 and D > -38.0, hang_y,
			func(x: float, z: float, _D: float): return C_MOOS.lerp(C_WIESE, clampf(0.5 + _nz.get_noise_2d(x, z) * 1.5, 0.0, 1.0) * 0.7), TIEF, true, 0.35)


# =======================================================================================================================
# walls
# =======================================================================================================================
func _fels_material() -> void:
	fels_mt = ShaderMaterial.new()
	fels_mt.shader = load("res://shaders/k7_fels.gdshader")
	fels_mt.set_shader_parameter("noise_tex", m.noise_tex)
	Texturen.relief(m, fels_mt)
	m.ground_mats.append(fels_mt)                             # rain, snow, a change of the quality (main_start._apply_quality)


func _wand_versatz(p: Vector3, hoch: float, am: float, H: float) -> float:
	"""how far the wall stands back (m, + = into the rock) at a point p (on the foot line, but at its height), hoch m over the
	foot: leaning back, beds of different hardness, blocks and ledges"""
	var q := Vector3(p.x, p.y * 1.7, p.z)
	var lehnt := 0.13 * hoch + 0.004 * hoch * hoch
	var bett := _nz.get_noise_2d(p.y * 3.1, (p.x + p.z) * 0.13 + 77.0)        # beds: nearly level, all along the wall
	var gross := _nz.get_noise_3d(p.x * 0.8, p.y * 0.45, p.z * 0.8)          # pillars and bays
	var block := _zell.get_noise_3dv(q)                                       # broken blocks
	var fein := _nz2.get_noise_3dv(q)
	var o := lehnt + (bett * 1.5 + gross * 3.0) * smoothstep(0.0, 5.0, hoch) + block * 0.85 + fein * 0.35
	o *= am
	return maxf(o, -0.1 - 0.9 * smoothstep(3.0, 7.0, hoch) * am)              # low down nothing sticks out into the way


func _waende_netz() -> void:
	var ds := 1.5 if lite else 0.85
	var dy := 1.7 if lite else 0.95
	var tris := 0
	var rng := RandomNumberGenerator.new()
	rng.seed = 7001
	for L in G.waende(ds):
		var n: int = L.size()
		var N := PackedVector2Array()
		var maxo := PackedFloat32Array()
		var hh := PackedFloat32Array()
		var fy := PackedFloat32Array()
		var am := PackedFloat32Array()
		var du := PackedFloat32Array()
		var mo := PackedFloat32Array()
		for i in range(n):
			N.append(-G.grad_d(L[i], 1.6))
		for _r in range(3):                                      # the direction of the rock, smooth along the wall
			var M := N.duplicate()
			for i in range(n):
				M[i] = (N[i] + N[(i + 1) % n] + N[(i - 1 + n) % n]).normalized()
			N = M
		for i in range(n):
			var p: Vector2 = L[i]
			var o := 0.5                                         # room in the rock behind (a thin nose: its middle)
			while o < 9.0 and -G.abstand(p.x + N[i].x * (o + 0.7), p.y + N[i].y * (o + 0.7)) > o + 0.7 * 0.35:
				o += 0.7
			maxo.append(o)
			hh.append(G.wert(p.x + N[i].x * 2.0, p.y + N[i].y * 2.0, 2))
			fy.append(G.boden(p.x, p.y) + G.tiefe(p))              # (in a gorge: the height of its rim)
			am.append(lerpf(0.32, 1.0, smoothstep(2.0, 5.0, G.wert(p.x, p.y, 4))))
			mo.append(float(_abschnitt(G.wert(p.x, p.y, 3))[3]))
			du.append(maxf(_dunkel(p), _dunkel(p - N[i] * 1.5)))
		for _r in range(4):
			var M := maxo.duplicate()
			var M2 := hh.duplicate()
			for i in range(n):
				M[i] = minf(maxo[i], (maxo[i] + maxo[(i + 1) % n] + maxo[(i - 1 + n) % n]) / 3.0 + 0.3)
				M2[i] = (hh[i] + hh[(i + 1) % n] + hh[(i - 1 + n) % n]) / 3.0
			maxo = M
			hh = M2
		var hm := 0.0
		for h in hh:
			hm = maxf(hm, h)
		var rows := int(ceil(hm / dy)) + 1
		var alle := rows + 4                                      # + the rounded edge on top
		var P := PackedVector3Array()
		P.resize(n * alle)
		for i in range(n):
			var p: Vector2 = L[i]
			var ot := 0.0
			for r in range(rows):
				var t := float(r) / (rows - 1)
				var hoch := t * hh[i] - 0.7 * (1.0 - t)              # the foot starts in the ground
				var y := fy[i] + hoch
				var o := minf(_wand_versatz(Vector3(p.x, y, p.y), maxf(hoch, 0.0), am[i], hh[i]), maxo[i] * lerpf(0.75, 0.95, t))
				ot = o
				P[r * n + i] = Vector3(p.x + N[i].x * o, y, p.y + N[i].y * o)
			var y1 := fy[i] + hh[i]
			var extra := [[1.0, 0.45], [2.4, 0.75], [4.4, 0.55], [7.0, 0.1]]
			for r in range(4):
				var o2 := minf(ot + float(extra[r][0]), maxo[i] + 0.4)
				var q2 := p + N[i] * o2
				var yy := y1 + (float(extra[r][1]) + _nz.get_noise_2dv(q2 * 1.7) * 0.7) * smoothstep(1.0, 5.0, hh[i])
				if r == 3:                                           # the last row meets the slope behind: no gap under it
					var d2: float = G.abstand(q2.x, q2.y)
					yy = hang_y(q2.x, q2.y, d2) + 0.1 if d2 < -4.0 else minf(yy, hang_y(q2.x, q2.y, minf(d2, -3.0)) - 0.35)
				P[(rows + r) * n + i] = Vector3(q2.x, yy, q2.y)
		_wand.append({"n": n, "m": alle, "rows": rows, "p": P, "l": L, "nn": N, "fy": fy, "hh": hh, "am": am, "mo": mo, "maxo": maxo})
		var NO := PackedVector3Array()
		var CO := PackedColorArray()
		NO.resize(n * alle)
		CO.resize(n * alle)
		for r in range(alle):
			for i in range(n):
				var a := P[r * n + (i + 1) % n] - P[r * n + (i - 1 + n) % n]
				var b := P[mini(r + 1, alle - 1) * n + i] - P[maxi(r - 1, 0) * n + i]
				var nn := b.cross(a).normalized()
				var zum_tal := Vector3(-N[i].x, 0.35, -N[i].y)
				if nn.dot(zum_tal) < 0.0:
					nn = -nn
				NO[r * n + i] = nn
				# light: recesses darker (compared with the neighbours), the foot a little, the passage dark
				var c := P[r * n + i]
				var rund := (P[mini(r + 2, alle - 1) * n + i] + P[maxi(r - 2, 0) * n + i] + P[r * n + (i + 2) % n] + P[r * n + (i - 2 + n) % n]) * 0.25
				var tief := clampf((rund - c).dot(nn) / 0.9, -0.6, 1.0)
				var ao := clampf(1.0 - 0.5 * maxf(tief, 0.0) + 0.12 * maxf(-tief, 0.0), 0.35, 1.1)
				ao *= lerpf(0.82, 1.0, smoothstep(0.0, 3.5, c.y - fy[i]))
				ao = lerpf(ao, 0.34 + 0.2 * smoothstep(6.0, 11.0, c.y - fy[i]), du[i])
				var hoch2 := c.y - fy[i]
				var moos := clampf(0.55 + mo[i] + 0.35 * (1.0 - smoothstep(0.5, 5.0, hoch2)) - 0.22 * smoothstep(8.0, 18.0, hoch2) + _nz.get_noise_3dv(c * 0.7) * 0.5, 0.0, 1.0)
				CO[r * n + i] = Color(ao, moos * (1.0 - du[i] * 0.7), 0.0, 1.0)
				if r > 2 and nn.y > 0.62 and du[i] < 0.3:
					_absaetze.append([c, nn, hoch2, r >= rows])
		var teil := 24 if lite else 40
		var i0 := 0
		while i0 < n:
			var i1 := mini(i0 + teil, n)
			var w := i1 - i0 + 1
			var v := PackedVector3Array()
			var no := PackedVector3Array()
			var co := PackedColorArray()
			var ix := PackedInt32Array()
			for r in range(alle):
				for i in range(w):
					var o := r * n + (i0 + i) % n
					v.append(P[o])
					no.append(NO[o])
					co.append(CO[o])
			for r in range(alle - 1):
				for i in range(w - 1):
					var a := r * w + i
					ix.append_array([a, a + w, a + 1, a + 1, a + w, a + w + 1])
			tris += ix.size() / 3
			var arr := []
			arr.resize(Mesh.ARRAY_MAX)
			arr[Mesh.ARRAY_VERTEX] = v
			arr[Mesh.ARRAY_NORMAL] = no
			arr[Mesh.ARRAY_COLOR] = co
			arr[Mesh.ARRAY_INDEX] = ix
			var ms := ArrayMesh.new()
			ms.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
			var mi: MeshInstance3D = m.add_mesh(holder, ms, Vector3.ZERO, fels_mt, 11.0)
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED if not lite else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.visibility_range_end = SICHT
			i0 = i1
	info_d["wand_dreiecke"] = tris
	if not lite:
		_schattenwand()


func _schattenwand() -> void:
	"""only for the shadow: a plain wall 1.2 m inside the rock - without it a bright seam of sun runs along the foot of the walls
	(the bias of the shadow map lets the light through where wall and ground meet)"""
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for w in _wand:
		var n: int = w["n"]
		var P: PackedVector3Array = w["p"]
		for i in range(0, n, 2):
			var k := (i + 2) % n
			var e := []
			for q in [i, k]:
				var t: Vector2 = w["nn"][q]
				var o := Vector3(t.x, 0, t.y) * 0.8
				e.append(P[q] + o - Vector3(0, 1.5, 0))
				e.append(P[4 * n + q] + o)
			for t in [0, 1, 2, 2, 1, 3]:
				st.add_vertex(e[t])
	var mi: MeshInstance3D = m.add_mesh(holder, st.commit(), Vector3.ZERO, fels_mt, 11.0)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY


func _schluchtwaende() -> void:
	"""the walls of the two gorges under their rim: where a wall line runs through a gorge, the rock goes on down to its ground"""
	var tris := 0
	for w in _wand:
		var n: int = w["n"]
		var L: PackedVector2Array = w["l"]
		var T := PackedFloat32Array()
		for i in range(n):
			var nn: Vector2 = w["nn"][i]
			T.append(maxf(G.tiefe(L[i]), G.tiefe(L[i] - nn * 0.6)))
		var i := 0
		while i < n:
			if T[i] < 0.3:
				i += 1
				continue
			var i0 := i - 1
			while i < n and T[i] >= 0.3:
				i += 1
			var i1 := i
			var tm := 0.0
			for k in range(i0, i1 + 1):
				tm = maxf(tm, T[posmod(k, n)])
			var rows := int(ceil(tm / (1.0 if not lite else 2.2))) + 1
			var P := []
			var C := []
			for q in range(rows + 1):
				var t := float(q) / rows
				var zp := PackedVector3Array()
				var zc := PackedColorArray()
				for k in range(i0, i1 + 1):
					var e := posmod(k, n)
					var p := L[e]
					var nn: Vector2 = w["nn"][e]
					var top: Vector3 = (w["p"] as PackedVector3Array)[n + e]
					var o0 := (Vector2(top.x, top.z) - p).dot(nn)
					var tief := T[e] + 0.9
					var y := top.y - tief * t
					var v3 := Vector3(p.x, y, p.y)
					var o := lerpf(o0, 0.0, t) + (_nz.get_noise_2d(y * 3.1, (p.x + p.y) * 0.13 + 77.0) * 1.1 + _nz.get_noise_3dv(v3 * 0.8) * 1.9 + _zell.get_noise_3d(p.x, y * 1.7, p.y) * 0.8) \
							* smoothstep(0.0, 2.0, tief * t) * smoothstep(0.0, 2.0, tief) * float(w["am"][e])
					o = clampf(o, -0.9, float(w["maxo"][e]))
					zp.append(Vector3(p.x + nn.x * o, y, p.y + nn.y * o))
					zc.append(Color(lerpf(0.95, 0.5, t), clampf(0.45 + 0.35 * t + _nz.get_noise_3dv(v3 * 0.7) * 0.6, 0.0, 1.0), 0.25 * t))
				P.append(zp)
				C.append(zc)
			var st := SurfaceTool.new()
			st.begin(Mesh.PRIMITIVE_TRIANGLES)
			var b: int = P[0].size()
			for q in range(P.size()):
				for k in range(b):
					st.set_color(C[q][k])
					st.add_vertex(P[q][k])
			for q in range(P.size() - 1):
				for k in range(b - 1):
					var a := q * b + k
					for x in [a, a + 1, a + b, a + 1, a + b + 1, a + b]:
						st.add_index(x)
					tris += 2
			st.generate_normals()
			var ms := st.commit_to_arrays()
			var no: PackedVector3Array = ms[Mesh.ARRAY_NORMAL]
			var su := 0.0
			for k in range(b):
				var nn: Vector2 = w["nn"][posmod(i0 + k, n)]
				su += no[(rows / 2) * b + k].dot(Vector3(-nn.x, 0, -nn.y))
			if su < 0.0:                                         # look into the gorge
				for k in range(no.size()):
					no[k] = -no[k]
				ms[Mesh.ARRAY_NORMAL] = no
			var am := ArrayMesh.new()
			am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ms)
			var mi: MeshInstance3D = m.add_mesh(holder, am, Vector3.ZERO, fels_mt, 11.0)
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED if not lite else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.visibility_range_end = SICHT
	info_d["schlucht_dreiecke"] = tris


func _ferne() -> void:
	"""three chains of mountains far round the valley, paler the farther (one mesh, no light, no shadow)"""
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var c := Vector2.ZERO
	var n := 160 if lite else 420
	for e in [[1120.0, 100.0, 175.0, Color(0.66, 0.74, 0.85), 5.0], [930.0, 66.0, 115.0, Color(0.52, 0.62, 0.70), 9.0], [740.0, 34.0, 66.0, Color(0.40, 0.51, 0.47), 15.0]]:
		var hoch := func(i: int) -> float:
			var d := Vector2.from_angle(TAU * i / n) * float(e[4])
			var r: float = 1.0 - absf(_nz.get_noise_2d(d.x * 6.0 + 300.0, d.y * 6.0)) * 1.7
			return float(e[1]) + float(e[2]) * (0.75 * r * r + 0.35 * _nz.get_noise_2d(d.x * 2.0, d.y * 2.0 + 90.0)) + 5.0 * _nz2.get_noise_2d(d.x * 9.0, d.y * 9.0)
		for i in range(n):
			var a: float = TAU * i / n
			var b: float = TAU * (i + 1) / n
			var p := c + Vector2.from_angle(a) * float(e[0])
			var q := c + Vector2.from_angle(b) * float(e[0])
			var hp: float = hoch.call(i)
			var hq: float = hoch.call((i + 1) % n)
			var oben: Color = e[3]
			oben = oben.lightened(clampf((hq - hp) / float(e[0]) * 9.0, 0.0, 0.05)) if hq > hp else oben.darkened(clampf((hp - hq) / float(e[0]) * 7.0, 0.0, 0.04))
			var unten := (e[3] as Color).lerp(Color(0.80, 0.84, 0.86), 0.55)
			for v in [[p, -160.0, unten], [q, -160.0, unten], [p, hp, oben], [p, hp, oben], [q, -160.0, unten], [q, hq, oben]]:
				var o: Vector2 = v[0]
				st.set_color(v[2])
				st.add_vertex(Vector3(o.x, v[1], o.y))
	var mt := StandardMaterial3D.new()
	mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mt.vertex_color_use_as_albedo = true
	mt.vertex_color_is_srgb = true
	mt.cull_mode = BaseMaterial3D.CULL_DISABLED
	mt.disable_fog = true
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	mi.material_override = mt
	mi.layers = 1
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	holder.add_child(mi)
	_berge = mi                                              # goes with the camera (_process): always equally far
	_berge.position = Vector3(-1226.0, 697.0, 32.0)
	# a small box round the camera instead of 2,2 km: so large it touched every light of the Bergtal, and the mountains flickered
	# (dark blue in two pictures out of three, 29.12.2026)
	_berge.custom_aabb = AABB(Vector3(-40, -60, -40), Vector3(80, 120, 80))


func _daecher() -> void:
	"""the roofs of the caves: low at the walls, high in the middle, broken; at an open mouth the rock goes up to the top of the wall"""
	var step := 0.8 if not lite else 1.4
	var tris := 0
	for hi in range(G._hl.size()):
		var H: Array = G._hl[hi]
		var hp: PackedVector2Array = H[0]
		var box: Rect2 = H[4]
		var nx := int(box.size.x / step) + 1
		var nz := int(box.size.y / step) + 1
		var Y := PackedFloat32Array()
		var L := PackedFloat32Array()
		Y.resize(nx * nz)
		L.resize(nx * nz)
		for j in range(nz):
			for i in range(nx):
				var p := box.position + Vector2(i, j) * step
				var o := j * nx + i
				Y[o] = INF
				var h: Vector2 = G.hoehle(p)
				if int(h.y) != hi or h.x < -1.7:
					continue
				var D: float = G.abstand(p.x, p.y)
				var tor := minf(p.distance_to(hp[0]), p.distance_to(hp[-1]) if not H[3] else INF)
				if D < -7.5 or (h.x < 1.0 and tor > 7.5):
					continue
				var b: float = G.boden(p.x, p.y)
				var y := b + 3.0 + 0.62 * maxf(D, 0.0) + 0.5 * G._n2.get_noise_2d(p.x * 1.3 + 31.0, p.y * 1.3) + 0.55 * _zell.get_noise_3d(p.x, hi * 9.0, p.y) + 0.3 * _nz2.get_noise_2dv(p)
				if D < 0.0:
					y -= minf(-D * 0.2, 0.5) + 4.5 * smoothstep(-3.2, -7.5, D)    # behind the walls down: no sun comes in between
				var vorn := smoothstep(0.9, -0.7, h.x)           # the brow over the mouth
				y = lerpf(y, b + G.wert(p.x, p.y, 2) + 1.6, vorn * vorn * (0.55 + 0.45 * vorn))
				if hi == G._hl.size() - 1:                         # the hole where the light comes in: a chimney
					var r := p.distance_to(Vector2(G.LICHTLOCH[0], G.LICHTLOCH[1])) + 0.5 * _nz2.get_noise_2dv(p * 1.4)
					y += 5.0 * (1.0 - smoothstep(float(G.LICHTLOCH[2]) - 0.5, float(G.LICHTLOCH[2]) + 1.3, r))
					if r < float(G.LICHTLOCH[2]) - 0.5:
						continue
				Y[o] = y
				L[o] = lerpf(0.34 + 0.05 * _nz.get_noise_2dv(p), 0.95, maxf(vorn, 1.0 - smoothstep(0.0, 5.0, h.x)))
				if hi == G._hl.size() - 1:
					L[o] = maxf(L[o], 1.15 * (1.0 - smoothstep(2.0, 8.0, p.distance_to(Vector2(G.LICHTLOCH[0], G.LICHTLOCH[1])))))
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var idx := {}
		var add := func(i: int, j: int) -> int:
			var o := j * nx + i
			if not idx.has(o):
				idx[o] = idx.size()
				var p := box.position + Vector2(i, j) * step
				var x0 := Y[o - 1] if i > 0 and Y[o - 1] < INF else Y[o]
				var x1 := Y[o + 1] if i < nx - 1 and Y[o + 1] < INF else Y[o]
				var z0 := Y[o - nx] if j > 0 and Y[o - nx] < INF else Y[o]
				var z1 := Y[o + nx] if j < nz - 1 and Y[o + nx] < INF else Y[o]
				st.set_normal(Vector3((x1 - x0) / (2.0 * step), -1.0, (z1 - z0) / (2.0 * step)).normalized())
				st.set_color(Color(L[o], 0.3 if L[o] < 0.6 else 0.7, 0.0))
				st.add_vertex(Vector3(p.x, Y[o], p.y))
			return idx[o]
		for j in range(nz - 1):
			for i in range(nx - 1):
				var o := j * nx + i
				if Y[o] == INF or Y[o + 1] == INF or Y[o + nx] == INF or Y[o + nx + 1] == INF:
					continue
				var a: int = add.call(i, j)
				var b: int = add.call(i + 1, j)
				var c: int = add.call(i, j + 1)
				var d: int = add.call(i + 1, j + 1)
				for k in [a, c, b, b, c, d]:
					st.add_index(k)
				tris += 2
		var mi: MeshInstance3D = m.add_mesh(holder, st.commit(), Vector3.ZERO, fels_mt, 11.0)
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
		mi.visibility_range_end = SICHT
	info_d["dach_dreiecke"] = tris


func wand_bei(p: Vector2, d: Vector2) -> Array:
	"""the wall seen from p in the direction d: [line, index of the foot point] or []"""
	var l: float = G.strahl(p, d)
	var q := p + d * l
	var best := []
	var bd := INF
	for w in _wand:
		var L: PackedVector2Array = w["l"]
		for i in range(L.size()):
			var a := L[i].distance_squared_to(q)
			if a < bd:
				bd = a
				best = [w, i]
	return best


# =======================================================================================================================
# water
# =======================================================================================================================
func _wasser() -> void:
	var neu: bool = Natur.stufe(m) > 0 and not lite
	var mt: Material = Natur.bach_material(m, false) if neu else bt._water_mat(false)
	if neu:
		(mt as ShaderMaterial).set_shader_parameter("tiefe_farbe", Vector3(0.03, 0.19, 0.175))
	for e in G.bach_i:
		_bach_band(e[0], e[1], mt, 1.0)
	# the falls: [from, direction, width]
	_fall(Vector2(-1222.0, -126.0), Vector2(-1.0, -0.2), 1.1, mt, neu)
	_fall(Vector2(-1138.0, -195.0), Vector2(1.0, -0.1), 1.3, mt, neu)
	_fall(Vector2(-1240.0, -308.0), Vector2(-1.0, -0.1), 1.2, mt, neu)
	_fall(Vector2(-1122.0, -634.0), Vector2(-1.0, 0.1), 1.0, mt, neu)
	_fall(Vector2(-1120.0, -686.0), Vector2(-1.0, 0.0), 1.2, mt, neu)
	_fall(O.ort("nische7"), Vector2(0.75, 0.66), 2.6, mt, neu)       # the rainbow (side place 7)
	_fall(Vector2(-846.0, -826.0), Vector2(-0.2, 1.0), 1.0, mt, neu)
	info_d["bach_m"] = G.bach.size()


func _bach_band(i0: int, i1: int, mt: Material, richtung: float) -> void:
	"""the water of one stream, in pieces (sight); richtung −1: the points go against the flow"""
	var acc := 0.0
	var rei := []
	for i in range(i0, i1):
		var a: Vector2 = G.bach[maxi(i - 1, i0)]
		var b: Vector2 = G.bach[mini(i + 1, i1 - 1)]
		var d := (b - a).normalized()
		var q := Vector2(-d.y, d.x)
		if i > i0:
			acc += G.bach[i].distance_to(G.bach[i - 1])
		var dy: float = absf(G.bach_y[maxi(i - 1, i0)] - G.bach_y[mini(i + 1, i1 - 1)])
		var steil := clampf((dy if dy < 1.0 else 0.0) / 2.0 * 6.0 + 0.12, 0.0, 1.0)
		var w: float = G.bach_w[i] + 0.55 + 0.35 * sin(acc * 0.31)
		rei.append([G.bach[i], q * w * richtung, G.bach_y[i], acc * richtung, steil, w])
	var n := rei.size()
	var k := 0
	while k < n - 1:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var leer := true
		for i in range(k, mini(k + 48, n - 1)):
			if absf(float(rei[i][2]) - float(rei[i + 1][2])) > 0.8:       # over a step: the sheet of kit_k8_kulissen.gd
				continue
			leer = false
			for t in ([[0, -1], [1, -1], [0, 1], [0, 1], [1, -1], [1, 1]] if richtung > 0.0 else [[0, -1], [0, 1], [1, -1], [0, 1], [1, 1], [1, -1]]):   # (its upper side up)
				var e: Array = rei[i + t[0]]
				var p: Vector2 = e[0] + e[1] * float(t[1])
				st.set_normal(Vector3.UP)
				st.set_uv(Vector2(float(t[1]) * e[5], e[3]))
				st.set_uv2(Vector2(float(t[1]), e[4]))
				st.add_vertex(Vector3(p.x, e[2], p.y))
		if not leer:
			var mi: MeshInstance3D = m.add_mesh(holder, st.commit(), Vector3.ZERO, mt, "pond")
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.visibility_range_end = SICHT
		k += 48


func _gischt(zahl: int, box: Vector3, gross: float) -> CPUParticles3D:
	"""spray that never dips into the water: a cloud cut by the surface shows a hard level edge (H3's pictures, 23.12.2026)"""
	var gi := Natur.gischt(zahl, box, gross)
	gi.gravity = Vector3(0.12, 0.04, 0.0)                    # it only drifts and rises
	gi.spread = 60.0
	gi.initial_velocity_min = 0.15
	gi.initial_velocity_max = 0.8
	gi.scale_amount_max = 1.1
	gi.position.y = gross * 1.1 * 1.6 * 0.5 + box.y + 0.05   # half of the biggest one over the water
	return gi


func _fall(von: Vector2, d: Vector2, breite: float, wasser_mt: Material, neu: bool) -> void:
	var wb := wand_bei(von, d.normalized())
	if wb.is_empty():
		return
	var w: Dictionary = wb[0]
	var n: int = w["n"]
	var i: int = wb[1]
	var P: PackedVector3Array = w["p"]
	var nn: Vector2 = w["nn"][i]
	var rows: int = w["rows"]
	var quer := Vector3(-nn.y, 0, nn.x)
	var vor := Vector3(-nn.x, 0, -nn.y)
	# the water leaps off the edge and off each bulge: never behind the rock
	var linie := []
	var halb := int(ceil(breite / 1.2))
	var fuss: float = w["fy"][i]
	var mitte := Vector3(w["l"][i].x, 0, w["l"][i].y)
	var weit := 9.0
	for r in range(rows, -1, -1):
		var o := INF
		for k in range(-halb, halb + 1):
			var q := P[r * n + (i + k + n) % n]
			o = minf(o, (q - mitte).dot(-vor))                       # how far back the rock is
		weit = minf(weit, o)
		linie.append([mitte - vor * (weit - 0.22 - 0.012 * (rows - r)), P[r * n + i].y])
	# one calm curve out over the bulges instead of a kink at each of them
	var o0 := (linie[0][0] as Vector3 - mitte).dot(vor)
	var o1 := (linie[-1][0] as Vector3 - mitte).dot(vor)
	for r in range(linie.size()):
		var u := float(r) / (linie.size() - 1)
		var e2: Vector3 = linie[r][0]
		linie[r][0] = e2 + vor * maxf(0.0, lerpf(o0, o1, sqrt(u)) - (e2 - mitte).dot(vor))
	var oben: float = linie[0][1]
	var h := oben - fuss
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for r in range(linie.size() - 1):
		var v0 := (oben - float(linie[r][1])) / h
		var v1 := (oben - float(linie[r + 1][1])) / h
		for t in [[r, -1.0, v0], [r, 1.0, v0], [r + 1, -1.0, v1], [r + 1, -1.0, v1], [r, 1.0, v0], [r + 1, 1.0, v1]]:
			var e: Array = linie[t[0]]
			var hb: float = breite * 0.5 * (0.7 + 0.6 * float(t[2])) * float(t[1])
			var p: Vector3 = e[0] + quer * hb
			st.set_normal((vor + Vector3(0, 0.3, 0)).normalized())
			st.set_uv(Vector2(0.5 + 0.5 * float(t[1]), clampf(float(t[2]), 0.0, 1.0)))
			st.add_vertex(Vector3(p.x, e[1], p.z))
	var fm: Material
	if neu:
		fm = Natur.fall_material(m, breite, h, false)
	else:
		var wm := StandardMaterial3D.new()
		wm.albedo_color = Color(0.86, 0.91, 0.95, 0.85)
		wm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		wm.cull_mode = BaseMaterial3D.CULL_DISABLED
		fm = wm
	var mi: MeshInstance3D = m.add_mesh(holder, st.commit(), Vector3.ZERO, fm, "pond")
	mi.visibility_range_end = SICHT
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# the pool at its foot and a rill to the stream
	var u: Vector3 = linie[-1][0] + vor * 0.9
	var c := Vector2(u.x, u.z)
	var bb: Vector2 = G.bach_bei(c)
	var y: float = maxf(G.boden(c.x, c.y) + 0.06, bb.y)
	_faelle.append({"p": Vector3(c.x, y, c.y), "vor": vor, "h": h, "b": breite})
	var ziel := c
	var bd := INF
	for q in G.bach:
		if q.distance_to(c) < bd:
			bd = q.distance_to(c)
			ziel = q
	st = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var seg := maxi(3, int(bd / 0.7))
	var dr := (ziel - c).normalized() if bd > 0.5 else Vector2(vor.x, vor.z)
	var qr := Vector2(-dr.y, dr.x)
	var y2: float = G.bach_bei(ziel).y
	var letzte := y + 0.1
	var rei := []
	for k in range(seg + 1):
		var t := float(k) / seg
		var p := c.lerp(ziel, t) + qr * sin(t * 6.0) * 0.5 * sin(t * PI)
		var g := INF
		for o in [-0.5, 0.0, 0.5]:
			g = minf(g, G.boden(p.x + qr.x * o, p.y + qr.y * o))
		letzte = minf(letzte, maxf(g + 0.16, y2))
		rei.append([p, letzte, lerpf(breite * 0.8, 0.75, smoothstep(0.0, 0.4, t))])
	for k in range(seg):
		for t in [[0, -1], [1, -1], [0, 1], [0, 1], [1, -1], [1, 1]]:
			var e: Array = rei[k + t[0]]
			var p: Vector2 = e[0] + qr * float(t[1]) * float(e[2])
			st.set_normal(Vector3.UP)
			st.set_uv(Vector2(float(t[1]) * float(e[2]), (k + t[0]) * 0.7))
			st.set_uv2(Vector2(float(t[1]), 0.5))
			st.add_vertex(Vector3(p.x, e[1], p.y))
	mi = m.add_mesh(holder, st.commit(), Vector3.ZERO, wasser_mt, "pond")
	mi.visibility_range_end = 90.0
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if neu:
		var gi := _gischt(int(18 + breite * 12), Vector3(breite * 0.5, 0.15, breite * 0.4), 0.6 + breite * 0.3)
		gi.position += Vector3(c.x, y, c.y)
		gi.visibility_range_end = 70.0
		holder.add_child(gi)
	m.add_sound(-14.0 + breite * 2.0, bt.W(Vector3(c.x, y, c.y)), 1.0e7)
	# wet blocks round the pool
	var bl := []
	for k in range(5):
		var sd := -1.0 if k % 2 == 0 else 1.0
		var pp := c + Vector2(quer.x, quer.z) * sd * (breite * 0.7 + 0.5 + 0.35 * k) + Vector2(vor.x, vor.z) * (0.5 * (k - 1))
		if G.abstand(pp.x, pp.y) > -0.3:
			bl.append([Vector3(pp.x, G.boden(pp.x, pp.y) - 0.15, pp.y), k * 1.7, 0.45 + 0.13 * k])
	_bloecke(["karst0"], [bl], 90.0)


# =======================================================================================================================
# plants, rocks
# =======================================================================================================================
func _frei(p: Vector2, pfad_r: float, bach_r: float) -> bool:
	return G.pfad_d(p) > pfad_r and G.bach_bei(p).x > bach_r and _ort_d(p) > 2.6 and G.tiefe(p) < 0.01 and G.hoehle(p).x < -2.0 and _kahl(p) < 0.05


var _orte_l := PackedVector2Array()


func _ort_d(p: Vector2) -> float:
	"""distance to the nearest place of the chapter (and to the second lanes): nothing big stands there"""
	if _orte_l.is_empty():
		for n in O.ANKER:
			_orte_l.append(O.ort(n))
		for i in range(1, 15, 2):
			var b := O.bruecke(i)
			_orte_l.append(Vector2(b.x, b.z))
		for S in G.SPUREN:
			for e in G._linie(S["p"], 3.0):
				_orte_l.append(Vector2(e[0], e[1]))
		for L in G.NISCHEN:
			for e in G._linie(L, 2.0):
				_orte_l.append(Vector2(e[0], e[1]))
	var bd := INF
	for q in _orte_l:
		bd = minf(bd, p.distance_squared_to(q))
	return sqrt(bd)

# the character of each piece of the valley: [up to s, the trees, flowers (added), gold of the meadow (added), moss of the walls (added)]
const ABSCHNITTE := [[60.0, ["arve", "larch", "arve", "larch"], 0.2, 0.3, 0.0],              # the resting place in the morning
		[185.0, ["arve", "pine_shrub", "arve", "pine_shrub"], 0.0, 0.45, -0.1],            # the old walls: dry, golden pasture
		[300.0, ["larch", "larch", "spruce", "larch"], 0.3, 0.1, 0.0],
		[470.0, ["spruce", "spruce", "arve", "spruce"], -0.1, -0.35, 0.3],                   # after the gorge: dark spruces, deep moss
		[600.0, ["larch", "larch", "pine_shrub", "larch"], 0.9, 0.0, 0.05],                  # the sea of flowers
		[755.0, ["larch", "arve", "larch", "pine_shrub"], 0.35, 0.4, -0.1],                 # up to the edge: light, golden
		[870.0, ["pine_shrub", "pine_shrub", "pine_shrub", "arve"], -0.3, 0.3, -0.38],      # the scree: bare, bright rock
		[1000.0, ["spruce", "arve", "spruce", "larch"], 0.15, -0.1, 0.1],
		[1110.0, ["larch", "arve", "larch", "spruce"], 0.4, 0.2, 0.0],
		[1330.0, ["spruce", "larch", "spruce", "pine_shrub"], 0.15, -0.35, 0.35],            # along the stream: lush, wet, green
		[1408.0, ["pine_shrub", "arve", "pine_shrub", "pine_shrub"], -0.1, 0.35, -0.3],     # the wall
		[1520.0, ["larch", "pine_shrub", "larch", "arve"], 0.55, 0.3, -0.05],                # high meadows
		[1610.0, ["arve", "arve", "pine_shrub", "arve"], -0.1, 0.25, -0.2],                 # the great gorge: old, wind-worn pines
		[9999.0, ["arve", "larch", "arve", "arve"], 0.35, -0.05, 0.25]]                       # up to the cave: quiet, old, mossy


func _abschnitt(s: float) -> Array:
	for a in ABSCHNITTE:
		if s < float(a[0]):
			return a.slice(1)
	return ABSCHNITTE[-1].slice(1)


func _baeume() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 7707
	var L := {"spruce": [], "larch": [], "arve": [], "pine_shrub": [], "dwarf_shrub": []}
	# along the upper edge of the walls (the silhouette) and the slope behind
	for w in _wand:
		var i := 0
		while i < int(w["n"]):
			var p: Vector2 = w["l"][i]
			var nn: Vector2 = w["nn"][i]
			i += rng.randi_range(3, 7) if not lite else rng.randi_range(5, 9)
			var t := rng.randf_range(4.5, 9.0) if rng.randf() < 0.55 else rng.randf_range(9.0, 26.0)
			var q := p + nn * t
			var D: float = G.abstand(q.x, q.y)
			if D > -4.0 or D < -34.0:
				continue
			var y := hang_y(q.x, q.y, D)
			var r := rng.randf()
			var ab: Array = _abschnitt(G.wert(p.x, p.y, 3))[0]
			var art: String = ab[rng.randi() % 4] if r < 0.72 else "spruce" if r < 0.42 else ("larch" if r < 0.68 else ("arve" if r < 0.84 else "pine_shrub"))
			(L[art] as Array).append([Vector3(q.x, y - 0.3, q.y), rng.randf() * TAU, rng.randf_range(0.55, 1.05)])
	# a few in the valley, at the foot of the walls: larches and dwarf pines (they also break the long views)
	var n := 0
	var tries := 0
	while n < (44 if lite else 100) and tries < 5000:
		tries += 1
		var s := rng.randf_range(56.0, G.laenge() - 36.0)
		var p: Vector2 = G.punkt(s, rng.randf_range(-15.0, 15.0))
		var D: float = G.abstand(p.x, p.y)
		if D < 1.2 or D > 3.4 or not _frei(p, 2.2, 1.9) or _ort_d(p) < 4.6:
			continue
		var nah := false
		for a in L:
			for e in L[a]:
				if Vector2(e[0].x, e[0].z).distance_to(p) < 6.0:
					nah = true
		if nah:
			continue
		var art: String = _abschnitt(s)[0][n % 4]
		(L[art] as Array).append([Vector3(p.x, G.boden(p.x, p.y) - 0.15, p.y), rng.randf() * TAU, rng.randf_range(0.4, 0.75) if art != "pine_shrub" else rng.randf_range(0.6, 1.0)])
		n += 1
	# bushes on the ledges and at the foot
	for a in _absaetze:
		if a[3] and rng.randf() < (0.012 if lite else 0.02) and float(a[2]) > 2.0 and (a[1] as Vector3).y > 0.85:
			(L["pine_shrub"] as Array).append([a[0] - Vector3(0, 0.15, 0), rng.randf() * TAU, rng.randf_range(0.3, 0.55)])
	for k in range(300 if lite else 900):
		var s := rng.randf_range(0.0, G.laenge() - 32.0)
		var p: Vector2 = G.punkt(s, rng.randf_range(-16.0, 16.0))
		var D: float = G.abstand(p.x, p.y)
		if D < 0.3 or D > 2.6 or not _frei(p, 1.5, 1.6):
			continue
		if k % 5 == 0:                                       # (the library's alpenrose is a flat disc from afar)
			(L["pine_shrub"] as Array).append([Vector3(p.x, G.boden(p.x, p.y) - 0.1, p.y), rng.randf() * TAU, rng.randf_range(0.3, 0.55)])
	var z := 0
	for a in L:
		z += (L[a] as Array).size()
		bib.many(a, L[a], {"season": "sommer", "noob": lite and a == "dwarf_shrub"} if a != "arve" else {"col": "33522c"})
	info_d["baeume"] = z


func _steine() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 7711
	var gr := [[], [], []]
	var kl := []
	# fallen blocks at the foot of the walls, in groups
	var s := 50.0
	while s < G.laenge() - 30.0:
		s += rng.randf_range(5.0, 10.0) * (1.6 if lite else 1.0)
		var sd := -1.0 if rng.randf() < 0.5 else 1.0
		var c0: Vector2 = G.punkt(s)
		var q: Vector2 = G.quer(G.naechst(c0)) * sd
		var l: float = G.strahl(c0, q, 30.0)
		var base := c0 + q * (l - rng.randf_range(0.4, 1.6))
		for k in range(rng.randi_range(1, 4)):
			var p := base + Vector2(rng.randf_range(-2.0, 2.0), rng.randf_range(-2.0, 2.0))
			var D: float = G.abstand(p.x, p.y)
			if D < 0.1 or not _frei(p, 2.0, 1.2):
				continue
			var g := rng.randf_range(0.35, 0.9) if k > 0 else rng.randf_range(0.9, 1.7)
			gr[rng.randi() % 3].append([Vector3(p.x, G.boden(p.x, p.y) - 0.28 * g, p.y), rng.randf() * TAU, g])
	_bloecke(["round", "slab", "block"], gr, 120.0)
	# stones in and along the stream
	for i in range(0, G.bach.size(), 2 if not lite else 5):
		var d: Vector2 = (G.bach[mini(i + 1, G.bach.size() - 1)] - G.bach[maxi(i - 1, 0)]).normalized()
		var p: Vector2 = G.bach[i] + Vector2(-d.y, d.x) * rng.randf_range(-2.0, 2.0)
		if G.abstand(p.x, p.y) < 0.4 or (G.pfad_d(p) < 0.9 and G.tiefe(p) < 0.1):
			continue
		kl.append([Vector3(p.x, G.boden(p.x, p.y) - 0.06, p.y), rng.randf() * TAU, rng.randf_range(0.18, 0.55)])
	_bloecke(["karst3"], [kl], 80.0)
	# the light stones beside the trail: the way without a sign
	var hell := []
	var a := 14.0
	while a < G.laenge() - 8.0:
		var k: int = G.naechst(G.punkt(a))
		var p: Vector2 = G.pfad[k] + G.quer(k) * (1.25 if int(a) % 2 == 0 else -1.15)
		if G.abstand(p.x, p.y) > 0.6 and G.tiefe(p) < 0.01 and _ort_d(p) > 0.8:
			hell.append(Transform3D(Basis(Vector3.UP, a).scaled(Vector3(0.42, 0.3, 0.38) * rng.randf_range(0.7, 1.25)), Vector3(p.x, G.boden(p.x, p.y) + 0.02, p.y)))
		a += rng.randf_range(6.0, 10.0)
	var mt := StandardMaterial3D.new()
	mt.albedo_color = Color(0.45, 0.4, 0.31)
	mt.roughness = 0.9
	_mm(Streu.rock_mesh("round"), hell, mt if lite else Streu.rock_mat(m, Color(0.66, 0.58, 0.45), false), 90.0, true)
	info_d["steine"] = (gr[0] as Array).size() + (gr[1] as Array).size() + (gr[2] as Array).size() + kl.size()


func _bloecke(formen: Array, listen: Array, weit: float) -> void:
	"""rocks in the warm colour of the walls (the library paints them blue-grey: they look strange in this light)"""
	var mat: Material
	if lite:                                                 # the same shapes, a plain colour (the library's are white in this light)
		mat = StandardMaterial3D.new()
		mat.albedo_color = Color(0.37, 0.33, 0.255)
		mat.roughness = 0.95
	else:
		mat = Streu.rock_mat(m, FELS_TON, false)
		Streu.weather_mats(m, [mat], false)
	for v in range(formen.size()):
		var xs := []
		var d: Dictionary = bib.make("boulder", {"rock": "kalk", "v": v}) if not str(formen[v]).begins_with("karst") else {}
		for e in listen[v]:
			if not d.is_empty():                               # the big ones are in the way, like those of the library
				bib._extras(d, Transform3D(Basis(Vector3.UP, float(e[1])).scaled(Vector3.ONE * float(e[2])), e[0]), float(e[1]))
			xs.append(Transform3D(Basis(Vector3.UP, float(e[1])).scaled(Vector3.ONE * float(e[2])), e[0]))
		_mm(Streu.rock_mesh(formen[v]), xs, mat, weit, true)


func _mm(mesh: Mesh, xs: Array, mat: Material, weit: float, schatten := false, cols := []) -> void:
	"""a MultiMesh in cells of 16 m (visibility range, culling)"""
	var zellen := {}
	for i in range(xs.size()):
		var o: Vector3 = (xs[i] as Transform3D).origin
		var k := Vector2i(floori(o.x / 16.0), floori(o.z / 16.0))
		if not zellen.has(k):
			zellen[k] = []
		zellen[k].append(i)
	for k in zellen:
		var L: Array = zellen[k]
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = not cols.is_empty()
		mm.mesh = mesh
		mm.instance_count = L.size()
		for i in range(L.size()):
			mm.set_instance_transform(i, xs[L[i]])
			if not cols.is_empty():
				mm.set_instance_color(i, cols[L[i]])
		var vi := MultiMeshInstance3D.new()
		vi.multimesh = mm
		vi.layers = 1
		vi.material_override = mat
		vi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if schatten and not lite else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		vi.visibility_range_end = weit + 11.4
		holder.add_child(vi)


func _wiese() -> void:
	"""grass and flowers (the tufts and flowers of the Bergtal: boden_nah.gd, boden_streu.gd)"""
	var rng := RandomNumberGenerator.new()
	rng.seed = 7720
	var weit := 20.0 if lite else (42.0 if str(m.quality) == "medium" else 60.0)
	var gm := ShaderMaterial.new()
	gm.shader = load("res://shaders/halme_nah.gdshader")
	gm.set_shader_parameter("noise_tex", m.noise_tex)
	gm.set_shader_parameter("t_halme", load("res://texturen/boden_halme.png") if ResourceLoader.exists("res://texturen/boden_halme.png") else null)
	gm.set_shader_parameter("fade_far", weit)
	gm.set_shader_parameter("tal_inv", bt.tal.transform.affine_inverse())
	gm.set_shader_parameter("grass_tint", Vector3(1.04, 1.0, 0.88))
	Streu.flower_mat(m).set_shader_parameter("fade_far", weit)
	Streu.weather_mats(m, [gm, Streu.flower_mat(m)], true)
	var hoch := []
	var hc := []
	var kurz := []
	var kc := []
	var bl := [[], [], []]
	var dichte := 1.3 if lite else (3.4 if str(m.quality) == "medium" else 5.0)
	var R: Rect2i = G.bereich()
	for kz in range(R.position.y, R.end.y):
		for kx in range(R.position.x, R.end.x):
			if not G.nah((kx + 0.5) * G.K, (kz + 0.5) * G.K):
				continue
			var zellen := []                                   # the 4-m cells with free ground
			for k in range(64):
				if G.abstand(kx * G.K + (k % 8) * 4.0 + 2.0, kz * G.K + (k / 8) * 4.0 + 2.0) > -3.0:
					zellen.append(Vector2(kx * G.K + (k % 8) * 4.0, kz * G.K + (k / 8) * 4.0))
			for k in range(int(zellen.size() * 16 * dichte)):
				var ze: Vector2 = zellen[k % zellen.size()]
				var x := ze.x + rng.randf() * 4.0
				var z := ze.y + rng.randf() * 4.0
				var r1 := rng.randf()
				var r2 := rng.randf()
				var D: float = G.abstand(x, z)
				if D < 0.15:
					continue
				var s: float = G.wert(x, z, 3)
				var p := Vector2(x, z)
				var pf: float = G.pfad_d(p)
				var bb: float = G.bach_bei(p).x
				if pf < 0.55 + 0.6 * r1 or bb < 1.75 + 0.3 * r1 or _kahl(p) > 0.25 + 0.5 * r1 or G.dunkel(p) > 0.02 or _geroell(p, s) > 0.12 + 0.6 * r1:
					continue
				var c := _farbe(x, z, D, s)
				var hy: float = G.boden(x, z)
				var e := 0.5
				var no := Vector3(G.boden(x - e, z) - G.boden(x + e, z), 2.0 * e, G.boden(x, z - e) - G.boden(x, z + e)).normalized()
				var rot := rng.randf() * TAU
				var bx := Vector3(cos(rot), 0, sin(rot))
				bx = (bx - no * bx.dot(no)).normalized()
				var sc := rng.randf_range(0.75, 1.3) * (0.7 + 0.5 * smoothstep(0.8, 2.6, pf)) * (1.0 + 0.45 * _nz.get_noise_2d(x * 1.5, z * 1.5))
				var xf := Transform3D(Basis(bx * sc, no * sc * rng.randf_range(0.85, 1.35), bx.cross(no).normalized() * sc), Vector3(x, hy - 0.02, z))
				var knapp := _kurz_gras(p)
				if knapp:
					xf.basis = xf.basis.scaled(Vector3.ONE * 0.38)
				if r2 < 0.6 and pf > 1.4 and not knapp:
					hoch.append(xf)
					hc.append(c)
				else:
					kurz.append(xf)
					kc.append(c)
				if not knapp and rng.randf() < _blumen_k(p, s) * (0.42 if pf > 1.1 else 0.1):
					var v := 0 if _nz2.get_noise_2dv(p * 0.25) > 0.05 else (1 if _nz.get_noise_2dv(p * 0.9) > 0.0 else 2)
					bl[v].append(Transform3D(Basis(Vector3.UP, rot).scaled(Vector3.ONE * rng.randf_range(0.95, 1.6)), Vector3(x + 0.2, G.boden(x + 0.2, z) - 0.02, z)))
	# grass and flowers on the ledges of the walls
	for a in _absaetze:
		if not lite and G.dunkel(Vector2(a[0].x, a[0].z)) < 0.02 and not _kurz_gras(Vector2(a[0].x, a[0].z)) and rng.randf() < (0.55 if not a[3] else 0.8):
			var no: Vector3 = a[1]
			var rot := rng.randf() * TAU
			var bx := Vector3(cos(rot), 0, sin(rot))
			bx = (bx - no * bx.dot(no)).normalized()
			var sc := rng.randf_range(1.0, 2.0)
			hoch.append(Transform3D(Basis(bx * sc, Vector3.UP * sc * 0.9, bx.cross(Vector3.UP).normalized() * sc), a[0] - no * 0.06))
			hc.append(C_MOOS.lerp(C_WIESE, rng.randf()))
	_mm(Nah.tuft_mesh(0), hoch, gm, weit, false, hc)
	_mm(Nah.tuft_mesh(1), kurz, gm, weit, false, kc)
	for v in range(3):
		_mm(Streu.flowers_mesh(v), bl[v], Streu.flower_mat(m), weit)
	info_d["bueschel"] = hoch.size() + kurz.size()
	info_d["blumen"] = bl[0].size() + bl[1].size() + bl[2].size()


func _kurz_gras(p: Vector2) -> bool:
	"""places where one must see somebody low on the ground: Maggie's ledge (from where one comes up to a little behind her), the
	edge of the bridge where Lia kneels"""
	if p.distance_to(O.ort("bruecke_griff")) < 3.2:
		return true
	var a: Vector2 = O.ort("band_zu")
	var b: Vector2 = O.ort("band_maggie")
	if absf(p.x - b.x) > 12.0 or absf(p.y - b.y) > 16.0:
		return false
	return Geometry2D.get_closest_point_to_segment(p, a, b + (b - a).normalized() * 2.0).distance_to(p) < 1.6


func _blumen_k(p: Vector2, s: float) -> float:
	"""0 … 1: how many flowers here - patches everywhere, a sea of them in the clearing"""
	var w := 1.0 - smoothstep(18.0, 34.0, p.distance_to(G.WIESE_C))
	var f := smoothstep(0.0, 0.4, _nz.get_noise_2d(p.x * 0.8 + 40.0, p.y * 0.8))
	return clampf(0.1 + 0.6 * f + w * 0.8 + float(_abschnitt(s)[1]) * (0.35 + 0.65 * f), 0.0, 1.0)


func _hoehlenboden() -> void:
	"""the caves: fallen stones along their walls, a little light so that one finds the way"""
	var rng := RandomNumberGenerator.new()
	rng.seed = 8831
	var xs := []
	var gr := []
	for H in G._hl:
		var box: Rect2 = H[4]
		for k in range(int(box.get_area() * (0.35 if lite else 1.1))):
			var p := box.position + Vector2(rng.randf(), rng.randf()) * box.size
			if G.hoehle(p).x < 0.5:
				continue
			var D: float = G.abstand(p.x, p.y)
			if D < 0.05 or D > 2.2 or G.pfad_d(p) < 0.8 or rng.randf() < D * 0.35 or _ort_d(p) < 0.9:
				continue
			if rng.randf() < 0.72:
				xs.append(Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * rng.randf_range(0.7, 1.3)), Vector3(p.x, G.boden(p.x, p.y), p.y)))
			elif D < 1.1:
				gr.append(Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * rng.randf_range(0.2, 0.5)), Vector3(p.x, G.boden(p.x, p.y) - 0.05, p.y)))
	var mt: Material
	if lite:
		mt = StandardMaterial3D.new()
		(mt as StandardMaterial3D).albedo_color = Color(0.3, 0.27, 0.21)
	else:
		mt = Streu.rock_mat(m, FELS_TON, false)
	_mm(Streu.pebbles_mesh(0), xs, mt, 30.0)
	_mm(Streu.rock_mesh("block"), gr, mt, 40.0)


func _licht_punkt(p: Vector3, farbe: Color, kraft: float, weit: float) -> void:
	var l := OmniLight3D.new()
	l.position = p
	l.light_color = farbe
	l.light_energy = kraft
	l.omni_range = weit
	l.shadow_enabled = false
	l.distance_fade_enabled = true
	l.distance_fade_begin = 35.0
	l.distance_fade_length = 10.0
	holder.add_child(l)


func _schweben() -> void:
	"""pollen and small insects in the morning sun, round the camera"""
	_motten = CPUParticles3D.new()
	_motten.amount = 70
	_motten.lifetime = 9.0
	_motten.preprocess = 9.0
	_motten.local_coords = false
	_motten.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	_motten.emission_box_extents = Vector3(11, 2.2, 11)
	_motten.direction = Vector3(1, 0.3, 0.4)
	_motten.spread = 60.0
	_motten.gravity = Vector3.ZERO
	_motten.initial_velocity_min = 0.05
	_motten.initial_velocity_max = 0.3
	_motten.scale_amount_min = 0.5
	_motten.scale_amount_max = 1.2
	var qm := QuadMesh.new()
	qm.size = Vector2(0.035, 0.035)
	var pm := StandardMaterial3D.new()
	pm.albedo_texture = Natur.tex("tropfen")
	pm.albedo_color = Color(1.0, 0.9, 0.62, 0.8)
	pm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	pm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	pm.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	qm.material = pm
	_motten.mesh = qm
	_motten.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	holder.add_child(_motten)


# =======================================================================================================================
# light, the ibex
# =======================================================================================================================
func spieler_tal():
	var k = m.get("kit")
	if k != null and bool(k.get("running")) and k.figur != null and k.figur.ok():
		return bt.V(k.figur.pos())
	return null


var blick_cam: Camera3D = null         # tools: this camera instead of the one of the window


func _process(dt: float) -> void:
	if not _fertig or m == null:
		return
	var cam: Camera3D = blick_cam if blick_cam != null else m.view_cam
	var v_cam: Vector3 = bt.V(cam.global_position) if cam != null else Vector3.INF
	if _motten != null and cam != null:
		_motten.global_position = cam.global_position - cam.global_transform.basis.z * 7.0
	if _berge != null and v_cam != Vector3.INF:
		_berge.position = Vector3(v_cam.x, 697.0, v_cam.z)
	_tiere_tick(dt)
	_voegel_tick()
	if kul != null:
		kul.tick(dt, v_cam)
	if m.env == null or m.sun == null or cam == null:
		return
	var v: Vector3 = bt.V(cam.global_position)
	var du := 0.0
	if G.nah(v.x, v.z):
		du = _dunkel(Vector2(v.x, v.z))
	_amb = du if _amb < 0.0 or blick_cam != null else move_toward(_amb, du, dt * 0.7)   # the eyes get used to the light: 1.5 s
	# a warm, low morning sun, the shade cool and clear (kit_abenteuer._licht runs before: absolute values, nothing adds up)
	# towards the evening (the chapter sets the hour) deeper and more golden; after sunset the light of main counts
	var sp: Vector2 = m.sun_pos() if m.has_method("sun_pos") else Vector2(40, 100)
	var ab := (1.0 - smoothstep(8.0, 34.0, sp.x)) if sp.y > 180.0 else 0.0
	var tag := smoothstep(-3.0, 5.0, sp.x)
	m.sun.light_color = Color(1.0, 0.86, 0.62).lerp(Color(1.0, 0.66, 0.36), ab)
	m.sun.light_energy = lerpf(1.95 if not lite else 1.6, 2.3, ab) * tag
	m.env.ambient_light_color = Color(0.74, 0.79, 0.82).lerp(Color(0.95, 0.79, 0.62), ab).lerp(Color(0.62, 0.62, 0.64), _amb)
	m.env.ambient_light_energy = lerpf(lerpf(2.35 if not lite else 1.95, 2.9, ab), 1.6, _amb) * lerpf(0.4, 1.0, tag)
	m.env.tonemap_exposure = lerpf(lerpf(1.06, 1.22, ab), 1.25, _amb)
	m.env.fog_enabled = true
	m.env.fog_density = 0.0022
	m.env.fog_light_color = Color(0.86, 0.85, 0.76).lerp(Color(0.95, 0.76, 0.55), ab) * lerpf(0.25, 1.0, tag)
	m.env.fog_sky_affect = 0.05
	m.env.fog_aerial_perspective = 0.3
	m.env.fog_height_density = 0.0


# [actor, how many, place, r, size] - there only while one is near (as in Kapitel 6)
const BEWOHNER := [["chamois", 3, "gaemsen", 5.0, 1.0], ["chamois", 1, "gaemsen", 4.0, 0.55], ["berg_marmot", 4, "nische2", 3.6, 1.0], ["hare", 1, "gabel1_wiese", 8.0, 1.0],
		["berg_marmot", 2, "bruecke_a", 5.0, 1.0], ["berg_stoat", 1, "ritz_3", 3.0, 0.7], ["chamois", 2, "griffe_oben", 7.0, 1.0]]
# circling birds: [kind, place, how high over the ground, radius, how many]
const VOEGEL := [["geier", "nische4", 30.0, 22.0, 2], ["dohlen", "bruecke_unten", 32.0, 20.0, 6], ["adler", "gabel1_wiese", 60.0, 45.0, 1]]
var _tier_t := 0.0
var _berge: MeshInstance3D = null
var _voegel: Array = []


func _tiere_tick(dt: float) -> void:
	_tier_t -= dt
	if _tier_t > 0.0:
		return
	_tier_t = 1.0
	_bleibt_weg()
	var p = spieler_tal()
	if p == null:
		return
	var pv := Vector2(p.x, p.z)
	for i in range(BEWOHNER.size()):
		var b: Array = BEWOHNER[i]
		var c := O.ort(b[2])
		var da := false
		for a in tiere:
			da = da or int(a["i"]) == i
		var weit := pv.distance_to(c)
		if not da and weit < 85.0:
			_tiere_holen(i, b, c)
		elif da and weit > 130.0:
			for k in range(tiere.size() - 1, -1, -1):
				if int(tiere[k]["i"]) == i:
					if is_instance_valid(tiere[k]["n"]):
						tiere[k]["n"].queue_free()
					tiere.remove_at(k)
	for a in tiere:                                          # they stay where they live: a new point now and then
		var v = a["n"]
		if is_instance_valid(v) and v.route.size() < 1 and v.position.distance_to(v.target) < 1.2:
			var b: Array = BEWOHNER[a["i"]]
			v.route = [[_platz(O.ort(b[2]), float(b[3])), randf_range(6.0, 22.0), 0.0]]


func _platz(c: Vector2, r: float) -> Vector3:
	for _k in range(12):
		var q := c + Vector2(randf_range(-1, 1), randf_range(-1, 1)) * r
		if G.nah(q.x, q.y) and G.abstand(q.x, q.y) > 0.9 and G.tiefe(q) < 0.01 and G.tiefe(q + Vector2(1.5, 1.5)) < 0.01 and G.bach_bei(q).x > 1.6 and absf(G.boden(q.x, q.y) - G.boden(c.x, c.y)) < 1.8:
			return bt.W(Vector3(q.x, G.boden(q.x, q.y), q.y))
	return bt.W(Vector3(c.x, G.boden(c.x, c.y), c.y))


func _tiere_holen(i: int, b: Array, c: Vector2) -> void:
	for _k in range(1 if lite else int(b[1])):
		var art := str(b[0])
		var at := _platz(c, float(b[3]))
		var v = m.spawn({"berg_marmot": "badger", "berg_stoat": "marten"}.get(art, art), at, at + Vector3(0.1, 0, 0))
		if v == null or not is_instance_valid(v):
			continue
		if art == "berg_marmot":                                # Murmeltier like bergtal._marmot
			v.body_root.scale *= 0.85
			bt._recolor(v, Color(0.56, 0.44, 0.3))
		elif art == "berg_stoat":
			bt._recolor(v, Color(0.45, 0.28, 0.16))
		if float(b[4]) != 1.0 and v.get("body_root") != null:
			v.body_root.scale *= float(b[4])
		v.speed *= 0.5
		v.set_meta("k8_tier", art)
		v.route = [[_platz(c, float(b[3])), randf_range(5.0, 20.0), 0.0]]
		v.target = at
		tiere.append({"n": v, "i": i})


func _voegel_bauen() -> void:
	for e in VOEGEL:
		var spec: Array = {"adler": [2.1, Color(0.3, 0.22, 0.14)], "geier": [2.8, Color(0.55, 0.42, 0.3)], "dohlen": [0.8, Color(0.06, 0.06, 0.07)]}[e[0]]
		var c := O.ort(e[1])
		for k in range(1 if lite else int(e[4])):
			var b: Node3D = bt._bird_node(float(spec[0]), spec[1], 38.0)
			bt.s.root.add_child(b)
			_voegel.append({"n": b, "art": e[0], "c": c, "h": G.boden(c.x, c.y) + float(e[2]) + k * 1.3, "r": float(e[3]) * (1.0 + 0.16 * k), "ph": k * 1.7})


func _voegel_tick() -> void:
	var t: float = m.now()
	for b in _voegel:
		var n: Node3D = b["n"]
		if not is_instance_valid(n):
			continue
		var a: float = t * {"adler": 0.1, "geier": 0.12, "dohlen": 0.35}[b["art"]] + float(b["ph"])
		var c: Vector2 = b["c"]
		n.global_position = bt.W(Vector3(c.x + cos(a) * float(b["r"]), float(b["h"]) + 2.0 * sin(t * 0.3 + float(b["ph"])), c.y + sin(a) * float(b["r"])))
		n.rotation = Vector3(0, -a + bt.tal.rotation.y, 0.3 if b["art"] != "dohlen" else 0.15)
		for w in n.get_children():
			if str(w.name).begins_with("wing_"):
				(w as Node3D).rotation.z = sin(t * (3.0 if b["art"] != "dohlen" else 14.0)) * (0.15 if b["art"] != "dohlen" else 0.9) * (1.0 if str(w.name) == "wing_r" else -1.0)
