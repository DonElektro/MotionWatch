extends Node
## Kapitel 7 (Probestück, 22.12.2026): das BILD des verwinkelten Tals – gebaut in die laufende Szene «Bergtal», solange das
## Kapitel läuft; das Bergtal selbst ist so lange unsichtbar (nur die fernen Berge und der Himmel bleiben), darum kostet das
## Tal nicht mehr als Kapitel 6. Form: kit_k7_gelaende.gd. Teile:
##   * Boden (1-m-Netz, Material des Bergtals), Hang über den Wänden (2,5-m-Netz) mit Nadelbäumen
##   * Felswände: Netz aus Linien D = 0 (waende()), Reihe um Reihe hinauf, in 3D verschoben (Schichten, Blöcke, Absätze) –
##     keine Höhenkarte, darum nichts gestreckt; Material shaders/k7_fels.gdshader (Moos); Pflanzen auf den Absätzen
##   * das Dach des dunklen Gangs, Bach, drei Wasserfälle, Blumen, Gras, Blöcke, helle Steine am Pfad, die Nische (Kristalle)
##   * Licht: warme, tiefe Morgensonne, leichter Dunst; im Gang dunkel. Der Steinbock steht einmal vorne am Weg.
## «einfach» / Lite / Web: gleiches Tal, gleiche Wände (gröber), wenig Gras und Blumen (nur bis 20 m), keine Schwebeteilchen, keine Gischt.

const G = preload("res://scripts/kit_k7_gelaende.gd")
const Bt = preload("res://scripts/bergtal.gd")
const Bib = preload("res://scripts/kit_k6_bib.gd")
const Quality = preload("res://scripts/quality.gd")
const Texturen = preload("res://scripts/bergtal_texturen.gd")
const Streu = preload("res://scripts/boden_streu.gd")
const Nah = preload("res://scripts/boden_nah.gd")
const Natur = preload("res://scripts/grafik_natur.gd")

const Kulissen = preload("res://scripts/kit_k7_kulissen.gd")
const O = preload("res://scripts/kit_k7_orte.gd")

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
var steinbock = null
var _stb_weg := false
var _fertig := false
var _versteckt: Array = []
var _season_alt = null
var _kugeln: Array = []
var _absaetze: Array = []              # [point, normal] of ledges in the walls: plants
var _faelle: Array = []
var _motten: CPUParticles3D = null
var _amb := -1.0
var _wand: Array = []                  # per line: {n, m, p: PackedVector3Array} - the grid of the wall (falls, tests)
var teile := {}                        # name -> Node3D the game may move or ask for (kit_k7_kulissen.gd)
var kronen: Array = []                 # [place, turn, size] of arolla pines the scenery wants
var decks: Array = []                  # what we added to bt.decks (the ledge of the ibex goats)
var tiere: Array = []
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
	name = "k7_welt"
	process_priority = 100                                   # after kit_abenteuer._licht
	bt.tal.add_child(self)
	holder = Node3D.new()
	holder.name = "k7_tal"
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
	_dach()
	var t2 := Time.get_ticks_msec()
	bib = Bib.new(m, bt.s, holder, bt.tal.transform)
	_wasser()
	_baeume()
	_steine()
	_nische()
	Kulissen.new(self).bauen()
	if not kronen.is_empty():
		bib.many("arve", kronen, {"col": "33522c"})
	bib.finish()
	var t3 := Time.get_ticks_msec()
	_wiese()
	_steinbock_bauen()
	if not lite:
		_gang()
		_schweben()
	_fertig = true
	info_d = {"ms": Time.get_ticks_msec() - t0, "netze_ms": t1 - t0, "waende_ms": t2 - t1, "dinge_ms": t3 - t2, "wiese_ms": Time.get_ticks_msec() - t3, "lite": lite}.merged(info_d)
	print("K7-Welt: ", info_d)


func _h(x: float, z: float) -> float:
	return G.hoehe(x, z) if G.nah(x, z) else 700.0


func _bergtal_weg() -> void:
	"""the Bergtal is not drawn while one is behind the rock wall - except the ring of far mountains"""
	for c in bt.tal.get_children():
		if c == self or c == holder or not (c is Node3D) or not (c as Node3D).visible or str(c.name) == "kit_dinge" or c.name == "kit_dinge":
			continue
		if c is MeshInstance3D and (c as MeshInstance3D).get_aabb().size.x > 5000.0 and (c as MeshInstance3D).mesh != Bt._apron_mesh:
			continue                                         # (_far_mountains: 7,8 km wide)
		(c as Node3D).visible = false
		_versteckt.append([c, c.process_mode])
		c.process_mode = Node.PROCESS_MODE_DISABLED
	info_d["versteckt"] = _versteckt.size()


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
	if steinbock != null and is_instance_valid(steinbock):
		steinbock.queue_free()
	steinbock = null
	for a in tiere:
		if is_instance_valid(a):
			a.queue_free()
	tiere.clear()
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


func efeu_auf(durchgang: String, sekunden := 2.5) -> void:
	"""the ivy before a hidden passage («durchgang5», «durchgang6») moves to both sides; opens the passage for everybody (G.sperren)"""
	G.sperren[durchgang] = false
	var n = teile.get("efeu_" + durchgang)
	if n == null or not is_instance_valid(n):
		return
	for h in (n as Node3D).get_children():
		var tw := (h as Node3D).create_tween().set_trans(Tween.TRANS_SINE)
		tw.tween_property(h, "scale", Vector3(0.24, 1.0, 1.0), maxf(sekunden, 0.05))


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
const C_DUNKEL := Color(0.27, 0.235, 0.185)


func _dunkel(s: float) -> float:
	"""1 = deep in the passage … 0 = outside"""
	return 1.0 - smoothstep(15.0, G.SPALT_S - 1.0, s)


func _farbe(x: float, z: float, D: float, s: float) -> Color:
	var p := Vector2(x, z)
	var n := _nz.get_noise_2d(x * 0.6, z * 0.6)
	var n2 := _nz2.get_noise_2d(x, z)
	var c := C_WIESE.lerp(C_GOLD, clampf(0.45 + n * 1.3 + float(_abschnitt(s + n * 14.0)[2]), 0.0, 1.0) * 0.8)
	var b: Vector2 = G.bach_bei(p)
	c = c.lerp(C_SAFTIG, 1.0 - smoothstep(2.0, 6.0, b.x))
	c = c.lerp(C_FUSS, (1.0 - smoothstep(0.6, 3.6, D + n * 2.0)) * 0.85)
	c = c.lerp(C_KIES, (1.0 - smoothstep(1.3, 2.1, b.x + n2 * 0.7)))
	var pf: float = G.pfad_d(p)
	c = c.lerp(C_ERDE.lerp(C_KIES, 0.45 + n2), (1.0 - smoothstep(0.4, 1.15, pf + n2 * 0.5 + n * 0.3)) * 0.95 * (1.0 - _dunkel(s)))
	c = c.lerp(C_ERDE.lerp(C_KIES, 0.3 + n2), _kahl(p) * 0.8)
	c = c.lerp(C_KIES.darkened(0.25), (1.0 - smoothstep(30.0, 40.0, s)) * 0.8)
	return c.lerp(C_DUNKEL, _dunkel(s))


# trodden or bare ground: [place, place, r] (names of kit_k7_orte.gd)
const KAHL := [["gang_vor", "gang_ein", 1.0], ["gang_aus", "maggie_wartet", 0.9], ["rast_feuer", "rast_feuer", 2.6], ["stein_b_start", "stein_b", 0.55],
		["ring_blick", "ring", 0.75], ["band1_1", "band1_2", 0.8], ["steine_ufer1", "steine_1", 0.9], ["steine_5", "steine_ufer2", 0.9], ["durchgang5", "durchgang5", 1.6],
		["stufe_unten", "stufe_lia", 0.9], ["zeichen", "rast", 0.7]]
var _kahl_l: Array = []


func _kahl(p: Vector2) -> float:
	if _kahl_l.is_empty():
		for e in KAHL:
			_kahl_l.append([O.ort(e[0]), O.ort(e[1]) + Vector2(0.01, 0), float(e[2])])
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
	return G.boden(x, z) + G.wert(x, z, 2) + 0.4 - 3.5 * (1.0 - smoothstep(4.5, 7.0, -D)) + 0.42 * maxf(-D - 6.0, 0.0) \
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
			var s: float = G.wert(p.x, p.y, 3)
			hh.append(G.wert(p.x + N[i].x * 2.0, p.y + N[i].y * 2.0, 2))
			fy.append(G.boden(p.x, p.y))
			am.append(lerpf(0.3, 1.0, smoothstep(G.SPALT_S - 1.0, G.SPALT_S + 8.0, s)))
			du.append(_dunkel(s))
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
		_wand.append({"n": n, "m": alle, "rows": rows, "p": P, "l": L, "nn": N, "fy": fy, "hh": hh})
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
				var moos := clampf(0.55 + 0.35 * (1.0 - smoothstep(0.5, 5.0, hoch2)) - 0.22 * smoothstep(8.0, 18.0, hoch2) + _nz.get_noise_3dv(c * 0.7) * 0.5, 0.0, 1.0)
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


func _dach() -> void:
	"""the roof of the dark passage: rock over it, at its end a thick edge up to the top of the wall"""
	var v := PackedVector3Array()
	var co := PackedColorArray()
	var ix := PackedInt32Array()
	var zeilen := []
	var s: float = G.DACH_S[0]
	while s <= float(G.DACH_S[1]):
		zeilen.append([s, 4.4 + 0.7 * _nz.get_noise_1d(s * 2.0), 0.05])
		s += 0.8
	for e in [[0.35, 0.25], [0.55, 0.9], [0.5, 2.0], [0.2, 3.4], [-0.5, 5.0], [-2.0, 6.6]]:
		zeilen.append([float(G.DACH_S[1]) + e[0], 4.4 + e[1], 0.16 + e[1] * 0.12])
	var nq := 11
	for e in zeilen:
		var c: Vector2 = G.punkt(e[0])
		var k: int = G.naechst(c)
		var q: Vector2 = G.quer(k)
		for j in range(nq):
			var u := lerpf(-1.0, 1.0, float(j) / (nq - 1))
			var p := c + q * u * 3.6
			var y: float = G.ys[k] + float(e[1]) - 0.9 * u * u + _nz2.get_noise_2dv(p * 1.3) * 0.45 + _zell.get_noise_3d(p.x, e[1] * 3.0, p.y) * 0.4
			v.append(Vector3(p.x, y, p.y))
			co.append(Color(float(e[2]), 0.35, 0.0))
	for r in range(zeilen.size() - 1):
		for j in range(nq - 1):
			var a := r * nq + j
			ix.append_array([a, a + 1, a + nq, a + 1, a + nq + 1, a + nq])
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in range(v.size()):
		st.set_color(co[i])
		st.add_vertex(v[i])
	for i in ix:
		st.add_index(i)
	st.generate_normals()
	var mi: MeshInstance3D = m.add_mesh(holder, st.commit(), Vector3.ZERO, fels_mt, 11.0)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED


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
	_bach_band(0, G.bach_2, mt, 1.0)
	_bach_band(G.bach_2, G.bach.size(), mt, -1.0)
	# the falls: [from, direction, width] - the first is what one sees out of the cleft; the wall behind each is wet
	var q0: Vector2 = G.bach[0]
	_fall(Vector2(-1420.0, 920.0), Vector2(-0.90, 0.44), 1.9, mt, neu)
	_fall(Vector2(-1478.0, 887.0), Vector2(-0.35, -0.94), 1.1, mt, neu)
	_fall(Vector2(-1543.0, 934.0), Vector2(-0.45, 0.9), 1.3, mt, neu)
	_fall(Vector2(-1560.0, 803.0), Vector2(-1.0, 0.1), 1.0, mt, neu)
	_fall(Vector2(-1314.0, 146.0), Vector2(1.0, 0.0), 1.2, mt, neu)
	_fall(Vector2(-1479.0, 266.0), Vector2(-1.0, 0.15), 0.9, mt, neu)
	_fall(O.ort("quelle"), Vector2(0.93, -0.25), 1.7, mt, neu)       # the spring of the second stream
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
			if absf(float(rei[i][2]) - float(rei[i + 1][2])) > 0.8:       # over a step: the sheet of kit_k7_kulissen.gd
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
	return G.pfad_d(p) > pfad_r and G.bach_bei(p).x > bach_r and _ort_d(p) > 2.6 and G.s_bei(p) < G.laenge() - 0.5


var _orte_l := PackedVector2Array()


func _ort_d(p: Vector2) -> float:
	"""distance to the nearest place of the chapter (and to the second lanes): nothing big stands there"""
	if _orte_l.is_empty():
		for n in O.ANKER:
			if str(n) != "nische1":
				_orte_l.append(O.ort(n))
		for i in range(8):                                     # the line of the three stones
			_orte_l.append(O.ort("ring_blick").lerp(O.ort("durchgang5"), i / 8.0))
		for S in G.SPUREN:
			for e in G._linie(S["p"], 3.0):
				_orte_l.append(Vector2(e[0], e[1]))
		for L in G.NISCHEN.slice(1):
			for e in G._linie(L, 2.0):
				_orte_l.append(Vector2(e[0], e[1]))
	var bd := INF
	for q in _orte_l:
		bd = minf(bd, p.distance_squared_to(q))
	return sqrt(bd)

# the character of each piece of the valley: [up to s, the trees, flowers (added), gold of the meadow (added)]
const ABSCHNITTE := [[306.0, ["larch", "arve", "pine_shrub", "spruce"], 0.0, 0.0],        # as built first
		[470.0, ["larch", "larch", "pine_shrub", "larch"], 0.15, 0.25],                     # light larches over the step
		[640.0, ["pine_shrub", "arve", "spruce", "pine_shrub"], 0.3, -0.2],                 # the ford: lush, wet
		[740.0, ["arve", "larch", "arve", "pine_shrub"], 0.1, 0.1],
		[910.0, ["spruce", "spruce", "arve", "spruce"], -0.25, -0.35],                       # the lower way: dark spruces, moss
		[1040.0, ["larch", "arve", "larch", "pine_shrub"], 0.55, 0.3],                      # a sea of flowers
		[1100.0, ["arve", "arve", "pine_shrub", "arve"], -0.1, -0.1],                        # the place of the stones: quiet
		[1290.0, ["larch", "spruce", "larch", "arve"], 0.35, 0.35],                         # golden larches
		[1400.0, ["pine_shrub", "pine_shrub", "arve", "pine_shrub"], 0.1, 0.45],            # the height: dry and warm
		[1560.0, ["larch", "arve", "spruce", "larch"], 0.45, 0.0],
		[9999.0, ["arve", "larch", "arve", "larch"], 0.3, 0.4]]                             # over the band: the evening meadow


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
			if G.wert(p.x, p.y, 3) < 16.0 and rng.randf() < 0.5:
				continue
			var t := rng.randf_range(4.5, 9.0) if rng.randf() < 0.55 else rng.randf_range(9.0, 26.0)
			var q := p + nn * t
			var D: float = G.abstand(q.x, q.y)
			if D > -4.0 or D < -34.0:
				continue
			var y := hang_y(q.x, q.y, D)
			var r := rng.randf()
			var ab: Array = _abschnitt(G.wert(p.x, p.y, 3))[0]
			var art: String = ab[rng.randi() % 4] if G.wert(p.x, p.y, 3) > 306.0 and r < 0.7 else "spruce" if r < 0.42 else ("larch" if r < 0.68 else ("arve" if r < 0.84 else "pine_shrub"))
			(L[art] as Array).append([Vector3(q.x, y - 0.3, q.y), rng.randf() * TAU, rng.randf_range(0.55, 1.05)])
	# a few in the valley, at the foot of the walls: larches and dwarf pines (they also break the long views)
	var n := 0
	var tries := 0
	while n < (44 if lite else 100) and tries < 5000:
		tries += 1
		var s := rng.randf_range(42.0, G.laenge() - 6.0)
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
		if a[3] and rng.randf() < (0.012 if lite else 0.02) and float(a[2]) > 2.0 and (a[1] as Vector3).y > 0.85 and Vector2(a[0].x, a[0].z).distance_to(Vector2(-1557.5, 529.0)) > 9.0:
			(L["pine_shrub"] as Array).append([a[0] - Vector3(0, 0.15, 0), rng.randf() * TAU, rng.randf_range(0.3, 0.55)])
	for k in range(300 if lite else 900):
		var s := rng.randf_range(36.0, G.laenge())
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
	var s := 34.0
	while s < G.laenge():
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
		if G.abstand(p.x, p.y) < 0.4 or G.pfad_d(p) < 0.9:
			continue
		kl.append([Vector3(p.x, G.boden(p.x, p.y) - 0.06, p.y), rng.randf() * TAU, rng.randf_range(0.18, 0.55)])
	_bloecke(["karst3"], [kl], 80.0)
	# the light stones beside the trail: the way without a sign
	var hell := []
	var a := 40.0
	while a < G.laenge() - 8.0:
		var k: int = G.naechst(G.punkt(a))
		var p: Vector2 = G.pfad[k] + G.quer(k) * (1.25 if int(a) % 2 == 0 else -1.15)
		if G.abstand(p.x, p.y) > 0.6:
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
				if s < G.SPALT_S + 4.0 + 6.0 * r1:
					continue
				var p := Vector2(x, z)
				var pf: float = G.pfad_d(p)
				var bb: float = G.bach_bei(p).x
				if pf < 0.55 + 0.6 * r1 or bb < 1.75 + 0.3 * r1 or _kahl(p) > 0.25 + 0.5 * r1:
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
				if r2 < 0.6 and pf > 1.4:
					hoch.append(xf)
					hc.append(c)
				else:
					kurz.append(xf)
					kc.append(c)
				if rng.randf() < _blumen_k(p, s) * (0.42 if pf > 1.1 else 0.1):
					var v := 0 if _nz2.get_noise_2dv(p * 0.25) > 0.05 else (1 if _nz.get_noise_2dv(p * 0.9) > 0.0 else 2)
					bl[v].append(Transform3D(Basis(Vector3.UP, rot).scaled(Vector3.ONE * rng.randf_range(0.95, 1.6)), Vector3(x + 0.2, G.boden(x + 0.2, z) - 0.02, z)))
	# grass and flowers on the ledges of the walls
	for a in _absaetze:
		if not lite and rng.randf() < (0.55 if not a[3] else 0.8):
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


func _blumen_k(p: Vector2, s: float) -> float:
	"""0 … 1: how many flowers here - patches everywhere, a sea of them in the clearing"""
	var w := 1.0 - smoothstep(12.0, 21.0, p.distance_to(G.WIESE_C))
	var f := smoothstep(0.0, 0.4, _nz.get_noise_2d(p.x * 0.8 + 40.0, p.y * 0.8))
	return clampf(0.1 + 0.6 * f + w * 0.8 + float(_abschnitt(s)[1]) * (0.35 + 0.65 * f), 0.0, 1.0)


func _nische() -> void:
	"""the little side place: round a corner, a crystal pocket in the rock at its end (the old traces beside it: kit_k7_kulissen.gd)"""
	var L: Array = G.NISCHEN[0]
	var e: Array = L[-1]
	var c := Vector2(e[0], e[1])
	var d := (c - Vector2(L[-2][0], L[-2][1])).normalized()
	var l: float = G.strahl(c, d, 20.0)
	var p := c + d * (l - 0.7)
	var mt := StandardMaterial3D.new()
	mt.albedo_color = Color(0.5, 0.86, 0.9)
	mt.vertex_color_use_as_albedo = true                       # (solid: see-through ones ran together into one pale spot)
	mt.roughness = 0.16
	mt.metallic_specular = 0.7
	mt.emission_enabled = true
	mt.emission = Color(0.12, 0.5, 0.55)
	mt.emission_energy_multiplier = 0.05
	mt.cull_mode = BaseMaterial3D.CULL_DISABLED
	var rng := RandomNumberGenerator.new()
	rng.seed = 55
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in range(26):
		var hh := rng.randf_range(0.25, 1.0) * (1.5 if k == 0 else 1.0)
		var r := hh * rng.randf_range(0.11, 0.17)
		var ax := (Vector3(-d.x, 1.1, -d.y) + Vector3(rng.randf_range(-0.8, 0.8), rng.randf_range(-0.3, 0.6), rng.randf_range(-0.8, 0.8))).normalized()
		var u := ax.cross(Vector3.RIGHT).normalized()
		var w := ax.cross(u)
		var o := Vector3(p.x, G.boden(p.x, p.y) + 0.05, p.y) + Vector3(rng.randf_range(-0.6, 0.6), rng.randf_range(0.0, 0.3), rng.randf_range(-0.6, 0.6))
		for i in range(6):
			var a0 := TAU * i / 6.0
			var a1 := TAU * (i + 1) / 6.0
			var q0 := (u * cos(a0) + w * sin(a0)) * r
			var q1 := (u * cos(a1) + w * sin(a1)) * r
			var nn := (q0 + q1).normalized()
			var t0 := o + ax * hh * 0.78
			for tr in [[o + q0, t0 + q0, o + q1], [o + q1, t0 + q0, t0 + q1], [t0 + q0, o + ax * hh, t0 + q1]]:
				var hell := 0.35 + 0.65 * absf(sin(i * 2.1 + k)) if tr[1] == t0 + q0 else 1.0       # every face another tone
				for x in tr:
					st.set_color(Color(hell * 0.8, hell, hell))
					st.set_normal(nn)
					st.add_vertex(x)
	var mi: MeshInstance3D = m.add_mesh(holder, st.commit(), Vector3.ZERO, mt, 11.0)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var bl := []
	for k in range(6):
		var q := p + Vector2(-d.y, d.x) * (k - 2.5) * 0.55 - d * (0.1 + 0.25 * absf(k - 2.5) * 0.3)
		bl.append([Vector3(q.x, G.boden(q.x, q.y) - 0.1, q.y), k * 2.1, 0.3 + 0.12 * (k % 3)])
	_bloecke(["karst2"], [bl], 60.0)
	_licht_punkt(Vector3(p.x, G.boden(p.x, p.y) + 1.3, p.y) - Vector3(d.x, 0, d.y) * 1.2, Color(0.5, 0.9, 1.0), 1.1, 5.5)
	info_d["nische"] = [snappedf(c.x, 0.1), snappedf(c.y, 0.1)]


func _gang() -> void:
	"""the dark passage: fallen stones along its walls, light through two cracks in the roof"""
	var rng := RandomNumberGenerator.new()
	rng.seed = 7731
	var xs := []
	var gr := []
	var s := 3.0
	while s < G.SPALT_S + 5.0:
		for sd in [-1.0, 1.0]:
			var p: Vector2 = G.punkt(s + rng.randf_range(-0.4, 0.4), sd * rng.randf_range(0.75, 1.3))
			if G.abstand(p.x, p.y) > 0.05:
				xs.append(Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * rng.randf_range(0.7, 1.3)), Vector3(p.x, G.boden(p.x, p.y), p.y)))
			if rng.randf() < 0.35 and G.abstand(p.x, p.y) < 0.5:
				gr.append(Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * rng.randf_range(0.2, 0.42)), Vector3(p.x, G.boden(p.x, p.y) - 0.05, p.y)))
		s += 0.9
	var mt := Streu.rock_mat(m, FELS_TON, false)
	_mm(Streu.pebbles_mesh(0), xs, mt, 30.0)
	_mm(Streu.rock_mesh("block"), gr, mt, 40.0)
	for e in [[8.0, 1.0], [17.0, 1.3], [25.0, 1.6]]:
		var p: Vector2 = G.punkt(e[0])
		_licht_punkt(Vector3(p.x, G.boden(p.x, p.y) + 3.0, p.y), Color(1.0, 0.84, 0.6), e[1], 7.0)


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
	if _motten != null and cam != null:
		_motten.global_position = cam.global_position - cam.global_transform.basis.z * 7.0
	_steinbock_tick()
	if m.env == null or m.sun == null or cam == null:
		return
	var v: Vector3 = bt.V(cam.global_position)
	var du := 0.0
	if G.nah(v.x, v.z):
		du = _dunkel(G.wert(v.x, v.z, 3))
	_amb = du if _amb < 0.0 or blick_cam != null else move_toward(_amb, du, dt * 0.7)   # the eyes get used to the light: 1.5 s
	# a warm, low morning sun, the shade cool and clear (kit_abenteuer._licht runs before: absolute values, nothing adds up)
	# towards the evening (the chapter sets the hour) deeper and more golden; after sunset the light of main counts
	var sp: Vector2 = m.sun_pos() if m.has_method("sun_pos") else Vector2(40, 100)
	var ab := (1.0 - smoothstep(8.0, 34.0, sp.x)) if sp.y > 180.0 else 0.0
	var tag := smoothstep(-3.0, 5.0, sp.x)
	m.sun.light_color = Color(1.0, 0.86, 0.62).lerp(Color(1.0, 0.66, 0.36), ab)
	m.sun.light_energy = lerpf(1.7, 2.3, ab) * tag
	m.env.ambient_light_color = Color(0.74, 0.79, 0.82).lerp(Color(0.95, 0.79, 0.62), ab).lerp(Color(0.62, 0.62, 0.64), _amb)
	m.env.ambient_light_energy = lerpf(lerpf(1.95, 2.9, ab), 1.5, _amb) * lerpf(0.4, 1.0, tag)
	m.env.tonemap_exposure = lerpf(lerpf(1.06, 1.22, ab), 1.25, _amb)
	m.env.fog_enabled = true
	m.env.fog_density = 0.0022
	m.env.fog_light_color = Color(0.86, 0.85, 0.76).lerp(Color(0.95, 0.76, 0.55), ab) * lerpf(0.25, 1.0, tag)
	m.env.fog_sky_affect = 0.05
	m.env.fog_aerial_perspective = 0.3
	m.env.fog_height_density = 0.0


func _steinbock_bauen() -> void:
	var k: int = G.naechst(G.punkt(71.0))                    # in the open, seen from the first bend on (scene 1, «Da vorne steht er»)
	var p: Vector2 = G.pfad[k] - G.quer(k) * 0.5
	var w: Vector3 = bt.W(Vector3(p.x, G.boden(p.x, p.y), p.y))
	steinbock = m.spawn("ibex", w, w + Vector3(0.1, 0, 0))
	if steinbock == null or not is_instance_valid(steinbock):
		steinbock = null
		return
	bt._recolor(steinbock, Color(0.80, 0.77, 0.70))
	steinbock.set_meta("k7_tier", "steinbock_weiss")
	steinbock.speed = 1.6
	var b: Vector2 = G.punkt(60.0, 9.0)                        # half turned: his side with the horns, looking back at who comes
	steinbock.route = [[w, 1.0e6, 0.0, bt.W(Vector3(b.x, G.boden(b.x, b.y), b.y))]]
	steinbock.target = w


func _steinbock_tick() -> void:
	if steinbock == null or not is_instance_valid(steinbock):
		return
	var p = spieler_tal()
	if p == null:
		return
	var d: Vector3 = bt.V(steinbock.global_position)
	var e := Vector2(d.x, d.z).distance_to(Vector2(p.x, p.z))
	if not _stb_weg and e < 9.0:                              # he goes on ahead round the bend, once
		_stb_weg = true
		var r := []
		for s in [77.0, 84.0, 92.0, 100.0, 108.0, 117.0, 126.0]:
			var k: int = G.naechst(G.punkt(s))
			var q: Vector2 = G.pfad[k]
			r.append([bt.W(Vector3(q.x, G.boden(q.x, q.y), q.y)), 0.0, 0.0])
		steinbock.target = r[0][0]
		steinbock.route = r.slice(1)
		steinbock.wait_until = 0.0
	elif _stb_weg and Vector2(d.x, d.z).distance_to(G.punkt(126.0, 2.8)) < 4.0 and e > 16.0:
		steinbock.queue_free()
		steinbock = null
