extends RefCounted
## Kapitel 7: die KULISSEN des Tals (Teil von kit_k7_welt.gd, dort in bauen() gerufen): Felskanten (Stufe, Band, obere Spur), Trittsteine,
## Felsplatten, Ringstein und drei stehende Steine, Efeu vor den verborgenen Durchgängen, Öffnungen des Bachs und des niedrigen Gangs,
## Nischen 1–6, der Rastplatz mit dem Zeichen. Orte: kit_k7_orte.gd.
## Bewegliche Teile für das Spiel: welt.teile[name] → Node3D (Tal-Koordinaten, position.y = Boden):
##   "stein_a" "stein_b" "stein_c" "ring"  – stein_b.position verschieben (Start: stein_b_start, Ziel: stein_b)
##   "efeu_durchgang5" "efeu_durchgang6"   – Kinder «l» und «r» (die beiden Hälften, an den Seiten aufgehängt: scale.x kleiner = offen);
##                                           oder welt.efeu_auf("durchgang5", sekunden): schiebt zur Seite und gibt G.sperren frei
##   (alle auch als Kinder von welt.holder mit genau diesem Namen)
##   "geiss" "geiss2" "kitz" (Tiere), "zeichen" (Node3D vor der Platte)

const G = preload("res://scripts/kit_k7_gelaende.gd")
const O = preload("res://scripts/kit_k7_orte.gd")
const Natur = preload("res://scripts/grafik_natur.gd")
const Streu = preload("res://scripts/boden_streu.gd")

var w                                   # kit_k7_welt.gd
var m
var lite := false
var tafel_mt: Material            # smooth slabs, hardly any moss
var stein_mt: ShaderMaterial            # like the walls, but the pattern goes with the stone (it can be moved)
var dunkel_mt: StandardMaterial3D
var ritz_mt: StandardMaterial3D
var tris := 0


func _init(welt) -> void:
	w = welt
	m = w.m
	lite = w.lite


func bauen() -> void:
	stein_mt = w.fels_mt.duplicate()
	stein_mt.set_shader_parameter("lokal", 1.0)
	m.ground_mats.append(stein_mt)
	tafel_mt = stein_mt.duplicate() if not lite else StandardMaterial3D.new()
	if lite:                                                 # a plain colour: the sign and the stepping stones stand out
		(tafel_mt as StandardMaterial3D).albedo_color = Color(0.37, 0.325, 0.25)
		(tafel_mt as StandardMaterial3D).roughness = 0.95
		(tafel_mt as StandardMaterial3D).cull_mode = BaseMaterial3D.CULL_DISABLED
	else:
		(tafel_mt as ShaderMaterial).set_shader_parameter("moos_k", 0.12)
		(tafel_mt as ShaderMaterial).set_shader_parameter("tint", Vector3(0.54, 0.475, 0.37))
		m.ground_mats.append(tafel_mt)
	dunkel_mt = StandardMaterial3D.new()
	dunkel_mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	dunkel_mt.vertex_color_use_as_albedo = true
	dunkel_mt.cull_mode = BaseMaterial3D.CULL_DISABLED
	_kanten()
	_tritte()
	_loecher()
	_raetsel()
	_efeu("efeu_durchgang5", O.ort("durchgang5") + Vector2(0.0, 1.3), Vector2(0.03, 1.0), 4.2, 5.2)
	_efeu("efeu_durchgang6", O.ort("durchgang6") + Vector2(-1.9, 0.3), Vector2(-1.0, 0.1), 4.0, 4.6)
	_ammoniten()
	_spring()
	_arve()
	_geissen()
	_mauer()
	_uralt()
	_rast()
	# the side places lie in the shade: the light of the sky comes in from above (lite: no lights)
	if not lite:
		for e in [["nische2", 1.5, 10.0], ["nische3", 1.2, 9.0], ["nische4", 1.5, 11.0], ["nische5", 1.0, 10.0], ["nische6", 1.4, 10.0], ["gang_vor", 1.2, 9.0], ["gang_aus", 1.2, 9.0],
				["gabel2_sack", 0.9, 8.0], ["durchgang5", 1.1, 8.0]]:
			var p := O.ort(e[0])
			w._licht_punkt(Vector3(p.x, G.boden(p.x, p.y) + 4.2, p.y), Color(1.0, 0.92, 0.74), float(e[1]) * 2.0, e[2])
	w.info_d["kulissen_dreiecke"] = tris


func _netz(st: SurfaceTool, pos: Vector3, mat: Material, weit := 110.0, schatten := true, eltern: Node3D = null) -> MeshInstance3D:
	var ms := st.commit()
	for i in range(ms.get_surface_count()):
		tris += ms.surface_get_array_len(i) / 3 if ms.surface_get_array_index_len(i) <= 0 else ms.surface_get_array_index_len(i) / 3
	var mi: MeshInstance3D = m.add_mesh(eltern if eltern != null else w.holder, ms, pos, mat, 11.0)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED if schatten and not lite else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.visibility_range_end = weit
	return mi


func _gitter(P: Array, C: Array, zu := false, aussen := Vector3.ZERO) -> SurfaceTool:
	"""a net out of rows of points (all the same length); zu: the rows are closed rings. aussen: where its outer side looks to
	(ZERO: away from the middle of each row)"""
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n: int = P[0].size()
	var mitten := []
	for r in range(P.size()):
		var mi := Vector3.ZERO
		for i in range(n):
			mi += P[r][i]
			st.set_color(C[r][i])
			st.add_vertex(P[r][i])
		mitten.append(mi / n)
	var probe := 0.0
	for r in range(P.size() - 1):
		for i in range(n if zu else n - 1):
			var a: Vector3 = P[r][i]
			var no: Vector3 = (P[r + 1][i] - a).cross(P[r][(i + 1) % n] - a)
			probe += no.dot(aussen if aussen != Vector3.ZERO else (a - mitten[r]).normalized())
	for r in range(P.size() - 1):
		for i in range(n if zu else n - 1):
			var a := r * n + i
			var b := r * n + (i + 1) % n
			for k in ([a, b, a + n, b, b + n, a + n] if probe >= 0.0 else [a, a + n, b, b, a + n, b + n]):
				st.add_index(k)
	st.generate_normals()
	return st


# ---- edges of rock --------------------------------------------------------------------------------------------------------------
func _quer_linie(o: Vector2, d: Vector2) -> Array:
	"""from wall to wall through o, across d: points every 0.5 m, with the direction down (−d)"""
	var q := Vector2(-d.y, d.x)
	var out := []
	var a := 0.0
	while a > -20.0 and G.abstand(o.x + q.x * a, o.y + q.y * a) > -1.6:
		a -= 0.5
	var b := 0.0
	while b < 20.0 and G.abstand(o.x + q.x * b, o.y + q.y * b) > -1.6:
		b += 0.5
	while a <= b:
		out.append([o + q * a, -d])
		a += 0.5 if not lite else 1.0
	return out


func _eck_linie(L: Array) -> Array:
	"""along the corners of L: points every 0.5 m; down = to the left, going on (rounded at the corners)"""
	var out := []
	for i in range(L.size() - 1):
		var a: Vector2 = L[i]
		var b: Vector2 = L[i + 1]
		var n := maxi(2, int(a.distance_to(b) / (0.5 if not lite else 1.0)))
		var t := (b - a).normalized()
		for k in range(n if i < L.size() - 2 else n + 1):
			out.append([a.lerp(b, float(k) / n), Vector2(t.y, -t.x)])
	for _r in range(2):
		var M := out.duplicate(true)
		for i in range(1, out.size() - 1):
			M[i][1] = (out[i - 1][1] + out[i][1] + out[i + 1][1]).normalized()
		out = M
	return out


func _kanten() -> void:
	for s in G.STUFEN:
		_felskante(_quer_linie(Vector2(s[2], s[3]), Vector2(s[4], s[5]).normalized()), 0.9 if str(s[0]) == "stufe" else 0.62)
	# the ledges of the band: the first round its corner, the second on it
	_felskante(_eck_linie([Vector2(-1286.0, 79.5), Vector2(-1292.5, 79.5), Vector2(-1292.5, 67.5)]), 0.62)
	_felskante(_eck_linie([Vector2(-1286.0, 73.5), Vector2(-1289.5, 73.5), Vector2(-1289.5, 66.5)]), 0.62)
	# the streams fall over the two steps across the valley
	for e in [["stufe", 2.4], ["band", 2.2]]:
		_kantenfall(str(e[0]), float(e[1]))


func _felskante(L: Array, vor: float) -> void:
	"""the rock of a step: in front of the ground that rises there within a metre, broken, moss on its edge"""
	var lo := PackedFloat32Array()
	var hi := PackedFloat32Array()
	for e in L:
		var p: Vector2 = e[0]
		var d: Vector2 = e[1]
		lo.append(G.boden(p.x + d.x * 1.3, p.y + d.y * 1.3))
		hi.append(maxf(lo[-1] + 0.1, G.boden(p.x - d.x * 1.1, p.y - d.y * 1.1)))
	var hm := 0.0
	for i in range(lo.size()):
		hm = maxf(hm, hi[i] - lo[i])
	var rows := maxi(4, int(ceil(hm / (0.32 if not lite else 0.7))))
	var P := []
	var C := []
	for r in range(rows + 4):
		var zp := PackedVector3Array()
		var zc := PackedColorArray()
		for i in range(L.size()):
			var p: Vector2 = L[i][0]
			var d: Vector2 = L[i][1]
			var t := minf(1.0, float(r) / rows)
			var h := hi[i] - lo[i]
			var y := lo[i] - 0.5 + (h + 0.5) * t
			var o := vor - (vor - 0.08) * t
			var n3 := Vector3(p.x, y * 1.4, p.y)
			var riss: float = w._zell.get_noise_3dv(n3 * 1.6)
			o += (0.16 * riss + 0.14 * w._nz2.get_noise_3dv(n3) + 0.25 * maxf(0.0, w._nz.get_noise_3dv(n3 * 1.5))) * (1.0 - 0.75 * t)
			if r > rows:
				o = [0.0, -0.45, -1.1, -1.7][r - rows]
				y = hi[i] + [0.0, 0.05, 0.03, -0.35][r - rows] + 0.05 * w._nz2.get_noise_2dv(p * 1.5)
			elif r == rows:
				y -= 0.05
			zp.append(Vector3(p.x + d.x * o, y, p.y + d.y * o))
			zc.append(Color(0.72 + 0.3 * t + 0.18 * riss * (1.0 - t), 0.35 + 0.45 * t * t + 0.25 * w._nz.get_noise_2dv(p * 2.0), 0.0))
		P.append(zp)
		C.append(zc)
	for i in range(L.size()):                                # grass right up to the edge and hanging over it (kit_k7_welt._wiese)
		for o in [0.06, -0.35, -0.8]:
			var q: Vector2 = L[i][0] + (L[i][1] as Vector2) * float(o) + Vector2(0.13 * sin(i * 2.3), 0.13 * cos(i * 1.7))
			if G.abstand(q.x, q.y) > 0.2 and G.bach_bei(q).x > 1.7:
				w._absaetze.append([Vector3(q.x, hi[i] + 0.04, q.y), Vector3(0, 1, 0), -1.0, true])
	var md: Vector2 = L[L.size() / 2][1]
	_netz(_gitter(P, C, false, Vector3(md.x, 0.6, md.y)), Vector3.ZERO, w.fels_mt, 120.0)


func _kantenfall(name: String, breite: float) -> void:
	"""the second stream comes over a step: a bent sheet of water, spray and wet blocks at its foot"""
	var s: Array
	for e in G.STUFEN:
		if str(e[0]) == name:
			s = e
	var d := Vector2(s[4], s[5]).normalized()
	var o := Vector2(s[2], s[3])
	var bp := Vector2.ZERO
	var oben := 0.0
	var bd := INF
	for i in range(G.bach_2, G.bach.size()):                # where the stream crosses the line
		var a: float = (G.bach[i] - o).dot(d)
		if a > 0.6 and a < 2.2 and G.bach[i].distance_to(o) < 14.0 and a < bd:
			bd = a
			bp = G.bach[i]
			oben = G.bach_y[i]
	bp -= d * (bp - o).dot(d)
	var unten: float = G.bach_bei(bp - d * 1.8).y
	var q := Vector2(-d.y, d.x)
	var h := oben - unten
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var L := []
	for k in range(4):
		L.append([1.3 - 0.5 * k, oben + 0.02, 0.0])
	for k in range(1, 11):
		var t := k / 10.0
		L.append([-0.2 - 1.25 * sqrt(t) - 0.12 * t, oben - h * t * t, t])
	for k in range(L.size() - 1):
		for t in [[0, -1], [1, -1], [0, 1], [0, 1], [1, -1], [1, 1]]:
			var e: Array = L[k + t[0]]
			var p := bp + d * float(e[0]) + q * float(t[1]) * breite * 0.5 * (0.85 + 0.2 * float(e[2]))
			st.set_normal(Vector3(-d.x, 0.4, -d.y).normalized())
			st.set_uv(Vector2(0.5 + 0.5 * t[1], clampf(0.04 + float(e[2]) * 0.96, 0.0, 1.0)))
			st.add_vertex(Vector3(p.x, e[1], p.y))
	var neu: bool = Natur.stufe(m) > 0 and not lite
	var fm: Material
	if neu:
		fm = Natur.fall_material(m, breite, h, false)
	else:
		var sm := StandardMaterial3D.new()
		sm.albedo_color = Color(0.72, 0.84, 0.88, 0.62)
		sm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		sm.cull_mode = BaseMaterial3D.CULL_DISABLED
		fm = sm
	var mi := _netz(st, Vector3.ZERO, fm, 120.0, false)
	mi.layers = 1
	var f := bp - d * 1.7
	if neu:
		var gi := Natur.gischt(int(14 + breite * 8), Vector3(breite * 0.5, 0.15, 0.6), 0.7 + breite * 0.35)
		gi.position = Vector3(f.x, unten + 0.25, f.y)
		gi.visibility_range_end = 70.0
		w.holder.add_child(gi)
	m.add_sound(-12.0, w.bt.W(Vector3(f.x, unten, f.y)), 1.0e7)
	var bl := []
	for k in range(7):
		var p := f + q * (breite * 0.6 + 0.35 + 0.3 * (k / 2)) * (-1.0 if k % 2 == 0 else 1.0) - d * (0.9 - 0.45 * (k / 2))
		bl.append([Vector3(p.x, G.boden(p.x, p.y) - 0.12, p.y), k * 1.9, 0.35 + 0.13 * (k % 3)])
	w._bloecke(["karst0"], [bl], 90.0)


# ---- stones to step on -----------------------------------------------------------------------------------------------------------
func _flachstein(rx: float, rz: float, dick: float, saat: int) -> SurfaceTool:
	"""a flat stone, its top at y = 0"""
	var n := 16 if not lite else 9
	var P := []
	var C := []
	for e in [[0.8, -dick], [1.08, -dick * 0.62], [1.1, -dick * 0.3], [0.99, -0.05], [0.84, 0.0], [0.45, 0.012], [0.02, 0.0]]:
		var zp := PackedVector3Array()
		var zc := PackedColorArray()
		for i in range(n):
			var a := TAU * i / n
			var u: float = 1.0 + 0.2 * w._nz2.get_noise_3d(cos(a) * 3.0 + saat * 7.1, sin(a) * 3.0, saat) + 0.1 * w._nz.get_noise_2d(cos(a) * 9.0 + saat * 31.0, sin(a) * 9.0)
			zp.append(Vector3(cos(a) * rx * e[0] * u, e[1], sin(a) * rz * e[0] * u))
			zc.append(Color(0.62 if e[1] < -0.1 else 1.0, 0.16, 0.35 if e[1] < -dick * 0.25 else 0.0))
		P.append(zp)
		C.append(zc)
	return _gitter(P, C, true)


func _tritte() -> void:
	var i := 0
	for p in O.reihe("steine"):
		var mi := _netz(_flachstein(0.55 + 0.05 * (i % 2), 0.5 + 0.04 * ((i + 1) % 3), 0.85, 11 + i), Vector3(p.x, O.HOEHEN["steine"], p.y), tafel_mt, 90.0)
		mi.rotation.y = i * 1.3
		w.teile["steine_%d" % (i + 1)] = mi
		i += 1
	for k in range(G.PLATTEN.size()):
		var pl: Array = G.PLATTEN[k]
		var p := Vector2(pl[0], pl[1])
		var mi := _netz(_flachstein(float(pl[2]) + 0.35, 1.15, 0.6, 31 + k), Vector3(p.x, G.boden(p.x, p.y) + 0.07, p.y), stein_mt, 90.0)
		# across the stream
		var b := INF
		var bi := 1
		for j in range(G.bach_2 + 1, G.bach.size() - 1):
			if G.bach[j].distance_to(p) < b:
				b = G.bach[j].distance_to(p)
				bi = j
		var t: Vector2 = G.bach[bi + 1] - G.bach[bi - 1]
		mi.rotation.y = atan2(-t.x, -t.y)


# ---- openings in the rock ----------------------------------------------------------------------------------------------------------
func _portal(p: Vector2, hinein: Vector2, y: float, breite: float, hoch: float, saat: int) -> void:
	"""a low dark opening at the foot of a wall: an arch of broken rock, black behind it"""
	var q := Vector2(-hinein.y, hinein.x)
	var n := 15 if not lite else 9
	var nk := 9 if not lite else 6
	var P := []
	var C := []
	for i in range(n):
		var a := PI * i / (n - 1)
		var dick: float = 0.36 + 0.13 * w._nz2.get_noise_2d(i * 1.7, saat * 9.0) + 0.12 * w._zell.get_noise_2d(i * 2.3, saat * 5.0)
		var rr := Vector2(cos(a) * (breite * 0.5 + 0.38), sin(a) * (hoch + 0.36))
		var weg := Vector2(cos(a) / maxf(breite, 0.1), sin(a) / maxf(hoch, 0.1)).normalized()
		var zp := PackedVector3Array()
		var zc := PackedColorArray()
		for k in range(nk):
			var b := TAU * k / nk
			var aus := cos(b) * dick * (1.5 if cos(b) > 0.0 else 0.62)
			var tie := sin(b) * dick * 1.5
			var u := rr + weg * aus
			var o := p + q * u.x + hinein * (tie + 0.35)
			zp.append(Vector3(o.x, y - 0.25 + u.y, o.y))
			zc.append(Color(0.42 if cos(b) < -0.3 else 0.95, 0.75, 0.0))
		P.append(zp)
		C.append(zc)
	_netz(_gitter(P, C, true), Vector3.ZERO, w.fels_mt, 90.0)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in range(n - 1):
		for a in [-1.0, float(i), float(i + 1)]:
			var v := Vector2.ZERO
			if a >= 0.0:
				var g: float = PI * a / (n - 1)
				v = Vector2(cos(g) * (breite * 0.5 + 0.45), sin(g) * (hoch + 0.45))
			var o := p + q * v.x + hinein * 0.42
			st.set_color(Color(0.012, 0.012, 0.012) if a < 0.0 or v.y > 0.35 else Color(0.03, 0.028, 0.024))
			st.add_vertex(Vector3(o.x, y - 0.3 + v.y, o.y))
	_netz(st, Vector3.ZERO, dunkel_mt, 90.0, false)


func _loecher() -> void:
	# where a stream goes into the rock or comes out of it
	var i0 := 0
	for k in range(G.bach.size()):
		if k < G.bach_2 and G.bach_bei(G.bach[k]).y < 674.1 and i0 == 0:
			i0 = k
	var alt := true
	var n := 0
	for i in range(i0, G.bach.size()):
		var D: float = G.abstand(G.bach[i].x, G.bach[i].y)
		if i == G.bach_2:
			alt = D > 0.0
		var innen := D > 0.0
		if innen != alt:
			var j := clampi(i + (6 if alt else -6), 0, G.bach.size() - 1)
			if G.abstand(G.bach[j].x, G.bach[j].y) < -2.0:
				var p: Vector2 = G.bach[i]
				var hinein: Vector2 = -G.grad_d(p, 1.5)
				_portal(p - hinein * 0.5, hinein, G.bach_y[i], 2.0 * G.bach_w[i] + 0.5, 0.95, 60 + n)
				n += 1
			alt = innen
	w.info_d["bachloecher"] = n
	# the low gang only Maggie fits through
	for e in [["gang_ein", "gang_vor"], ["gang_aus", "maggie_wartet"]]:
		var a := O.ort(e[1])
		var d := (O.ort(e[0]) - a).normalized()
		var p := a + d * (G.strahl(a, d, 14.0) - 0.45)
		_portal(p, d, G.boden(p.x, p.y) + 0.12, 1.05, O.HOEHEN["gang"], 80)


# ---- the riddle -------------------------------------------------------------------------------------------------------------------
func _stehstein(h: float, r: float, saat: int) -> SurfaceTool:
	"""a standing stone (foot at y = 0, goes 0.4 m into the ground): four worn sides, narrower and slanting on top"""
	var n := 18 if not lite else 10
	var rows := 13 if not lite else 6
	var P := []
	var C := []
	for k in range(rows + 2):
		var t := minf(1.0, float(k) / rows)
		var zp := PackedVector3Array()
		var zc := PackedColorArray()
		for i in range(n):
			var a := TAU * i / n
			var eck := 1.0 / pow(pow(absf(cos(a)), 3.4) + pow(absf(sin(a)), 3.4), 1.0 / 3.4)
			var rr := r * eck * (1.06 - 0.34 * t * t - 0.12 * smoothstep(0.86, 1.0, t))
			if k == rows + 1:
				rr = 0.02
			var y := -0.4 + (h + 0.4) * t
			rr *= 1.0 + 0.16 * w._nz2.get_noise_3d(cos(a) * 2.2 + saat * 11.0, y * 1.7, sin(a) * 2.2) + 0.1 * w._zell.get_noise_3d(cos(a) * 3.0, y * 3.0 + saat * 9.0, sin(a) * 3.0)
			var x := cos(a) * rr
			zp.append(Vector3(x + 0.05 * sin(y * 1.3 + saat), y + (0.22 * x / r + 0.06) * smoothstep(0.7, 1.0, t), sin(a) * rr * 0.72))
			zc.append(Color(0.75 + 0.3 * minf(1.0, y), 0.28 + 0.35 * smoothstep(0.75, 1.0, t) + 0.3 * (1.0 - smoothstep(0.0, 0.7, y)), 0.0))
		P.append(zp)
		C.append(zc)
	return _gitter(P, C, true)


func _knoten(name: String, p: Vector2, y = null) -> Node3D:
	var n := Node3D.new()
	n.name = name
	n.position = Vector3(p.x, G.boden(p.x, p.y) if y == null else float(y), p.y)
	w.holder.add_child(n)
	w.teile[name] = n
	return n


func _raetsel() -> void:
	var linie := O.ort("durchgang5") - O.ort("ring_blick")
	var dreh := atan2(-linie.x, -linie.y)
	for e in [["stein_a", "stein_a", 1.55, 0.42, 1], ["stein_b", "stein_b_start", 2.05, 0.46, 2], ["stein_c", "stein_c", 2.75, 0.5, 3]]:
		var n := _knoten(e[0], O.ort(e[1]))
		n.rotation.y = dreh
		_netz(_stehstein(e[2], e[3], e[4]), Vector3.ZERO, stein_mt, 110.0, true, n)
		# one dot in each: together the three dots of the sign
		_ritz(n, "punkt", Vector3(0.0, float(e[2]) * 0.66, float(e[3]) * 0.72 + 0.03), 0.34)
	# the bed the loose one came from: a groove in the grass, small stones
	var a := O.ort("stein_b_start")
	var b := O.ort("stein_b")
	var bl := []
	for k in range(9):
		var p := a.lerp(b, k / 8.0) + Vector2(0.1, 0.75 if k % 2 == 0 else -0.75)
		bl.append([Vector3(p.x, G.boden(p.x, p.y) - 0.04, p.y), k * 2.2, 0.16 + 0.05 * (k % 3)])
	w._bloecke(["karst3"], [bl], 50.0)
	# the stone with the round hole
	var n := _knoten("ring", O.ort("ring"))
	n.rotation.y = dreh
	var c: float = O.HOEHEN["ring_loch"]
	var na := 40 if not lite else 18
	var nk := 12 if not lite else 7
	var P := []
	var C := []
	for i in range(na):
		var g := TAU * i / na
		var d := Vector2(cos(g), sin(g))
		# from the hole to the outline: up 0.72, to the sides 0.95, down into the ground
		var ra: float = 1.0 / pow(pow(absf(d.x) / 1.08, 2.6) + pow(absf(d.y) / (0.9 if d.y > 0.0 else 1.95), 2.6), 1.0 / 2.6)
		ra *= 1.0 + 0.13 * w._nz2.get_noise_2d(d.x * 4.0 + 50.0, d.y * 4.0) + 0.08 * w._zell.get_noise_2d(d.x * 6.0, d.y * 6.0 + 20.0)
		var ri := 0.42 + 0.012 * sin(g * 3.0)
		var zp := PackedVector3Array()
		var zc := PackedColorArray()
		for k in range(nk):
			var b2 := TAU * k / nk
			var f := 0.5 - 0.5 * cos(b2)                       # 0 at the hole, 1 outside
			f = pow(f, 0.8)
			var dick: float = 0.27 * pow(absf(sin(b2)), 0.55) * signf(sin(b2)) * (1.0 + 0.25 * w._nz2.get_noise_3d(d.x * 3.0, d.y * 3.0, f * 4.0 + (9.0 if sin(b2) > 0 else 0.0)))
			var r := lerpf(ri, ra, f)
			zp.append(Vector3(d.x * r, c + d.y * r, dick))
			zc.append(Color(0.8 + 0.25 * f, 0.18 + 0.4 * f * maxf(d.y, 0.0) + 0.35 * maxf(0.0, -d.y) * f, 0.0))
		P.append(zp)
		C.append(zc)
	P.append(P[0])
	C.append(C[0])
	_netz(_gitter(P, C, true), Vector3.ZERO, stein_mt, 110.0, true, n)
	m.add_obstacle(w.bt.W(n.position), 0.75)
	m.set_obstacle_height(2.2)


func _ritz_bild(was: String) -> ImageTexture:
	"""a sign scratched into the rock: «zeichen» (circle, three dots, line up), «punkt», «kreis» – rough edges, dark"""
	var sz := 256
	var img := Image.create(sz, sz, true, Image.FORMAT_RGBA8)
	var r := 0.25
	var c := Vector2(0.5, 0.66)
	for y in range(sz):
		for x in range(sz):
			var p := Vector2(x + 0.5, y + 0.5) / sz
			p += Vector2(w._nz2.get_noise_2d(x * 0.11, y * 0.11), w._nz2.get_noise_2d(x * 0.11 + 90.0, y * 0.11)) * 0.012
			var d := 1.0
			if was == "punkt":
				d = p.distance_to(Vector2(0.5, 0.5)) - 0.3
			else:
				d = absf(p.distance_to(c) - r) - 0.019
				for k in range(3):
					var a := -PI * 0.5 + k * TAU / 3.0
					d = minf(d, p.distance_to(c + Vector2(cos(a), sin(a)) * r * 0.48) - 0.036)
				if was == "zeichen":
					d = minf(d, maxf(absf(p.x - 0.5) - 0.018, maxf(0.05 - p.y, p.y - (c.y - r))))
			var kk := 1.0 - smoothstep(-0.004, 0.008, d)
			kk *= 0.82 + 0.35 * w._nz2.get_noise_2d(x * 0.35, y * 0.35)
			img.set_pixel(x, y, Color(1, 1, 1, clampf(kk, 0.0, 1.0)))
	img.generate_mipmaps()
	return ImageTexture.create_from_image(img)


var _ritze := {}


func _ritz(eltern: Node3D, was: String, p: Vector3, gross: float, dreh := Vector3.ZERO) -> MeshInstance3D:
	"""the sign as a thin picture in front of a stone (looks to +z)"""
	if not _ritze.has(was):
		var mt := StandardMaterial3D.new()
		mt.albedo_texture = _ritz_bild(was)
		mt.albedo_color = Color(0.085, 0.07, 0.05, 0.9)
		mt.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mt.roughness = 1.0
		mt.metallic_specular = 0.0
		_ritze[was] = mt
	var qm := QuadMesh.new()
	qm.size = Vector2(gross, gross)
	var mi := MeshInstance3D.new()
	mi.mesh = qm
	mi.material_override = _ritze[was]
	mi.layers = 1
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.position = p
	mi.rotation = dreh
	mi.visibility_range_end = 60.0
	eltern.add_child(mi)
	return mi


# ---- ivy ---------------------------------------------------------------------------------------------------------------------------
func _efeu(name: String, p: Vector2, vorne: Vector2, breite: float, hoch: float) -> void:
	"""a curtain of ivy before a hidden passage, in two halves (children «l» and «r», hung up at the sides)"""
	var n := _knoten(name, p)
	n.rotation.y = atan2(vorne.x, vorne.y)                     # its local +z looks to who comes
	var rng := RandomNumberGenerator.new()
	rng.seed = name.hash()
	var blatt := SurfaceTool.new()
	blatt.begin(Mesh.PRIMITIVE_TRIANGLES)
	var L := [Vector3(0, 0.5, 0), Vector3(0.42, 0.22, 0.06), Vector3(0.26, -0.18, 0.04), Vector3(0, -0.6, -0.05), Vector3(-0.26, -0.18, 0.04), Vector3(-0.42, 0.22, 0.06)]
	for t in [[0, 1, 2], [0, 2, 3], [0, 3, 4], [0, 4, 5]]:
		for i in t:
			blatt.set_normal(Vector3(L[i].x * 0.6, 0.35, 1.0).normalized())
			blatt.add_vertex(L[i])
	var bm := blatt.commit()
	var mt := StandardMaterial3D.new()
	mt.vertex_color_use_as_albedo = true
	mt.cull_mode = BaseMaterial3D.CULL_DISABLED
	mt.roughness = 0.62
	mt.metallic_specular = 0.35
	for sd in [-1.0, 1.0]:
		var h := Node3D.new()
		h.name = "l" if sd < 0.0 else "r"
		h.position = Vector3(sd * breite * 0.5, 0, 0)
		n.add_child(h)
		var zahl := 420 if lite else 2100
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.mesh = bm
		mm.instance_count = zahl
		for i in range(zahl):
			# strands: many leaves share one line down; all edges frayed
			var strang := rng.randi_range(0, 15)
			var x := (strang + 0.5 + rng.randf_range(-0.55, 0.55)) / 16.0 * (breite * 0.5 + 0.1)
			var ob := hoch * (0.9 + 0.12 * sin(strang * 1.3 + sd * 2.0) + 0.1 * cos(strang * 0.37))
			var tief := ob * (0.9 + 0.1 * sin(strang * 2.7 + sd))
			var y := ob - tief * pow(rng.randf(), 0.92)
			var aussen := 0.32 * sin(y * 1.7 + sd) + 0.2 * sin(y * 4.1)          # (the outer edge: in and out over the rock)
			var z: float = 0.14 * sin(strang * 1.9 + sd) + 0.35 * sin(PI * clampf(y / hoch, 0.0, 1.0)) + rng.randf_range(-0.1, 0.12)
			var px: float = -sd * (x + aussen * (1.0 - x / (breite * 0.5 + 0.1)))
			mm.set_instance_transform(i, Transform3D(_blatt_lage(rng), Vector3(px, y, z)))
			mm.set_instance_color(i, _blatt_farbe(rng).lerp(Color(0.02, 0.035, 0.012), 0.5 * clampf(0.1 - z, 0.0, 1.0)))
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		mi.material_override = mt
		mi.layers = 1
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if lite else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		mi.visibility_range_end = 100.0
		h.add_child(mi)
		tris += zahl * 4
		# behind the leaves: dark, one does not see through
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var bw := breite * 0.5 + 0.1
		for v in [Vector3(0, 0.25, -0.14), Vector3(-sd * bw, 0.45, -0.1), Vector3(-sd * bw, hoch * 0.6, -0.1), Vector3(0, 0.25, -0.14), Vector3(-sd * bw, hoch * 0.6, -0.1), Vector3(0, hoch * 0.7, -0.14)]:
			st.set_color(Color(0.016, 0.024, 0.01))
			st.add_vertex(v)
		_netz(st, Vector3.ZERO, dunkel_mt, 100.0, false, h).layers = 1


	# the same ivy on the rock round it (stays there): thinner, the farther away
	var xs := []
	var cs := []
	for g in w._wand:
		var gn: int = g["n"]
		var P: PackedVector3Array = g["p"]
		for i in range(gn):
			if (g["l"][i] as Vector2).distance_to(p) > 5.5:
				continue
			for r in range(int(g["rows"])):
				var a := P[r * gn + i]
				var weg := Vector2(Vector2(a.x, a.z).distance_to(p), (a.y - n.position.y) * 0.75).length()
				var k := 1.0 - smoothstep(1.5, 6.0, weg + 1.2 * w._nz.get_noise_3dv(a * 2.0))
				for _j in range(int(k * (6.0 if lite else 26.0))):
					var o := a.lerp(P[r * gn + (i + 1) % gn], rng.randf()).lerp(P[(r + 1) * gn + i], rng.randf() * 0.7)
					var nn: Vector2 = g["nn"][i]
					var lage := Basis(Vector3.UP, atan2(-nn.x, -nn.y)) * _blatt_lage(rng)
					xs.append(Transform3D(lage, o - Vector3(nn.x, 0, nn.y) * rng.randf_range(0.05, 0.2)))
					cs.append(_blatt_farbe(rng))
	w._mm(bm, xs, mt, 70.0, false, cs)
	tris += xs.size() * 4


func _blatt_lage(rng: RandomNumberGenerator) -> Basis:
	return Basis.from_euler(Vector3(rng.randf_range(-0.7, 0.35), rng.randf_range(-0.8, 0.8), rng.randf_range(-0.6, 0.6))).scaled(Vector3.ONE * rng.randf_range(0.1, 0.19) * (1.6 if lite else 1.0))


func _blatt_farbe(rng: RandomNumberGenerator) -> Color:
	var hell := rng.randf()
	return Color(0.085, 0.13, 0.035).lerp(Color(0.24, 0.31, 0.085), hell * hell)


# ---- side places ---------------------------------------------------------------------------------------------------------------------
func _wandpunkt(p: Vector2, d: Vector2, hoch: float) -> Array:
	"""[point on the wall seen from p in the direction d, hoch m over its foot, normal]"""
	var wb: Array = w.wand_bei(p, d.normalized())
	var g: Dictionary = wb[0]
	var n: int = g["n"]
	var i: int = wb[1]
	var P: PackedVector3Array = g["p"]
	var r := 1
	while r < int(g["rows"]) - 2 and P[r * n + i].y < float(g["fy"][i]) + hoch:
		r += 1
	var a := P[r * n + (i + 1) % n] - P[r * n + (i - 1 + n) % n]
	var b := P[(r + 1) * n + i] - P[(r - 1) * n + i]
	var nn := b.cross(a).normalized()
	if nn.dot(Vector3(d.x, 0, d.y)) > 0.0:
		nn = -nn
	return [P[r * n + i], nn]


func _ammonit(fein: int) -> SurfaceTool:
	"""an ammonite, 1 m across, lying in the xy plane: a coil with ribs"""
	var P := []
	var C := []
	var n := int(26 * 3.1) if fein > 6 else 36
	for i in range(n + 1):
		var u := float(i) / n
		var a := u * TAU * 3.1
		var R := 0.03 * exp(a * 0.137)                         # the coil opens
		var dick := R * 0.33
		var rippe := 1.0 + 0.13 * sin(a * 9.0) * smoothstep(0.15, 0.4, u)
		var mitte := Vector3(cos(a), sin(a), 0) * R
		var zp := PackedVector3Array()
		var zc := PackedColorArray()
		for k in range(fein):
			var b := TAU * k / fein
			zp.append(mitte + Vector3(cos(a), sin(a), 0) * cos(b) * dick * rippe + Vector3(0, 0, sin(b) * dick * 0.85 * rippe))
			var t := clampf(0.55 + 0.4 * sin(a * 9.0) + 0.25 * cos(b), 0.15, 1.0)
			zc.append(Color(0.13, 0.085, 0.05).lerp(Color(0.50, 0.36, 0.20), t))
		P.append(zp)
		C.append(zc)
	return _gitter(P, C, true)


func _ammoniten() -> void:
	"""2: a slab of rock full of ammonites"""
	var p := O.ort("nische2")
	var mt := StandardMaterial3D.new()
	mt.vertex_color_use_as_albedo = true
	mt.roughness = 0.55
	mt.metallic_specular = 0.45
	mt.cull_mode = BaseMaterial3D.CULL_DISABLED
	var ms := _ammonit(8 if not lite else 5).commit()
	var d := Vector2(1.0, 0.25).normalized()
	var fuss := p + d * (G.strahl(p, d, 14.0) - 1.25)
	# a smooth slab, a little leaning, stands before the wall
	var n := _knoten("ammoniten", fuss)
	n.rotation = Vector3(-0.16, atan2(-d.x, -d.y), 0)
	_netz(_tafel(4.6, 3.1, 0.7, 5), Vector3.ZERO, tafel_mt, 70.0, true, n)
	var rng := RandomNumberGenerator.new()
	rng.seed = 217
	var orte := []
	var xs := []
	for k in range(260):
		var g := 1.15 if k == 0 else (0.72 if k < 4 else rng.randf_range(0.14, 0.44))
		var q := Vector2(-0.5, 1.6) if k == 0 else Vector2(rng.randf_range(-1.95, 1.95), rng.randf_range(0.35, 2.7))
		var ok := true
		for o in orte:
			ok = ok and q.distance_to(o[0]) > (g + o[1]) * 0.52
		if not ok or orte.size() > (24 if not lite else 12):
			continue
		orte.append([q, g])
		xs.append(Transform3D(Basis.from_euler(Vector3(rng.randf_range(-0.12, 0.12), rng.randf_range(-0.12, 0.12), rng.randf() * TAU)).scaled(Vector3.ONE * g), Vector3(q.x, q.y, 0.35 + 0.02)))
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = ms
	mm.instance_count = xs.size()
	for i in range(xs.size()):
		mm.set_instance_transform(i, xs[i])
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.material_override = mt
	mi.layers = 1
	mi.visibility_range_end = 45.0
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.add_child(mi)
	w._licht_punkt(n.position + Vector3(-d.x * 2.6, 2.6, -d.y * 2.6), Color(1.0, 0.88, 0.66), 0.9, 6.0)


func _tafel(b: float, h: float, dick: float, saat: int) -> SurfaceTool:
	"""an upright slab, its face at z = dick / 2 nearly flat, broken edges (foot y = 0)"""
	var nx := 14 if not lite else 7
	var ny := 10 if not lite else 5
	var P := []
	var C := []
	for r in range(ny + 3):
		var zp := PackedVector3Array()
		var zc := PackedColorArray()
		for i in range(nx + 3):
			var u := clampf(float(i - 1) / nx, 0.0, 1.0)
			var v := clampf(float(r - 1) / ny, 0.0, 1.0)
			var rand_x: float = 0.24 * w._nz2.get_noise_2d(saat * 13.0 + (0.0 if u < 0.5 else 70.0), v * 7.0) * smoothstep(0.35, 0.5, absf(u - 0.5))
			var rand_y: float = 0.4 * w._nz2.get_noise_2d(u * 8.0, saat * 17.0) * smoothstep(0.6, 1.0, v) - 0.35 * pow(absf(u * 2.0 - 1.0), 3.0) * v
			var hinten := i == 0 or i == nx + 2 or r == ny + 2
			var z: float = -dick * 0.5 if hinten else dick * 0.5 - 0.1 * pow(absf(u * 2.0 - 1.0), 6.0) - 0.1 * pow(v, 8.0) + 0.02 * w._nz2.get_noise_2d(u * 9.0 + saat, v * 9.0)
			zp.append(Vector3((u - 0.5) * b + rand_x, -0.4 + v * (h + 0.4) + rand_y, z))
			zc.append(Color(0.75 if hinten else 1.05, (0.75 if v > 0.95 or hinten else 0.0) + 0.35 * (1.0 - smoothstep(0.05, 0.25, v)), 0.0))
		P.append(zp)
		C.append(zc)
	return _gitter(P, C, false, Vector3(0, 0, 1))


func _teich(c: Vector2, r: float, y: float) -> void:
	"""a still, clear pool"""
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 28 if not lite else 14
	for i in range(n):
		for a in [-1, i + 1, i]:
			var g := TAU * float(a) / n
			var u: float = 0.0 if a < 0 else r * (1.0 + 0.12 * sin(g * 3.0 + 1.0))
			st.set_normal(Vector3.UP)
			st.set_color(Color(0.05, 0.2, 0.19, 0.78) if a < 0 else Color(0.16, 0.32, 0.26, 0.5))
			st.add_vertex(Vector3(cos(g) * u, 0, sin(g) * u))
	var mt := StandardMaterial3D.new()
	mt.vertex_color_use_as_albedo = true
	mt.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mt.roughness = 0.05
	mt.metallic_specular = 0.7
	mt.cull_mode = BaseMaterial3D.CULL_DISABLED
	var mi := _netz(st, Vector3(c.x, y, c.y), mt, 70.0, false)
	mi.layers = 1


func _spring() -> void:
	"""3: the still spring: a round pool under the rock, moss, water dripping"""
	var b: Array = G.BECKEN[0]
	var c := Vector2(b[0], b[1])
	var y: float = G.boden(c.x, c.y) + float(b[3]) * 0.72
	_teich(c, float(b[2]) + 0.25, y)
	var bl := []
	var bk := []
	for k in range(17):
		var g := TAU * k / 17.0
		var p := c + Vector2(cos(g), sin(g)) * (float(b[2]) + 0.45 + 0.2 * sin(k * 2.3))
		if p.distance_to(O.ort("nische3")) < 1.5:
			continue
		(bl if k % 3 == 0 else bk).append([Vector3(p.x, G.boden(p.x, p.y) - 0.1, p.y), k * 1.7, 0.42 + 0.12 * (k % 3)])
	w._bloecke(["karst1", "karst3"], [bl, bk], 60.0)
	var hinten := (c - O.ort("nische3")).normalized()
	w._licht_punkt(Vector3(c.x, y + 1.6, c.y), Color(0.72, 0.95, 0.9), 0.8, 5.5)
	# a thread of water out of the rock
	var wp := _wandpunkt(c, hinten, 1.5)
	var o: Vector3 = wp[0] + (wp[1] as Vector3) * 0.12
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var q := Vector3(-hinten.y, 0, hinten.x) * 0.045
	var u := Vector3(o.x - hinten.x * 0.45, y, o.z - hinten.y * 0.45)
	for v in [[o - q, 0, 0], [o + q, 1, 0], [u - q, 0, 1], [u - q, 0, 1], [o + q, 1, 0], [u + q, 1, 1]]:
		st.set_normal(Vector3(-hinten.x, 0.3, -hinten.y))
		st.set_uv(Vector2(v[1], v[2]))
		st.add_vertex(v[0])
	if Natur.stufe(m) > 0 and not lite:
		var fm := StandardMaterial3D.new()
		fm.albedo_color = Color(0.75, 0.88, 0.9, 0.4)
		fm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		fm.cull_mode = BaseMaterial3D.CULL_DISABLED
		fm.roughness = 0.1
		_netz(st, Vector3.ZERO, fm, 40.0, false).layers = 1
	m.add_sound(-20.0, w.bt.W(u), 1.0e7)


func _arve() -> void:
	"""4: the ancient hollow arolla pine: a thick gnarled trunk, open on the side of who comes, its crown over the place"""
	var p := O.ort("arve")
	var zu := (O.ort("nische4") - p).normalized()
	var n := _knoten("arve", p, G.boden(p.x, p.y) - 0.15)
	n.rotation.y = atan2(zu.x, zu.y)
	n.scale = Vector3.ONE * 1.4
	var mt := StandardMaterial3D.new()
	mt.vertex_color_use_as_albedo = true
	mt.roughness = 1.0
	mt.metallic_specular = 0.1
	mt.cull_mode = BaseMaterial3D.CULL_DISABLED
	var na := 56 if not lite else 24
	var rows := 34 if not lite else 14
	var hoch := 8.5
	for innen in [false, true]:
		var P := []
		var C := []
		for r in range(rows + 1):
			var y := hoch * pow(float(r) / rows, 1.35)
			var zp := PackedVector3Array()
			var zc := PackedColorArray()
			var rad := 0.72 + 0.62 * exp(-y * 1.25) - 0.045 * y
			var luecke := 0.6 * sqrt(maxf(0.0, 1.0 - pow(y / 2.15, 2.0)))      # half angle of the opening, pointed on top
			for i in range(na + 1):
				var g := luecke + (TAU - 2.0 * luecke) * float(i) / na
				var gn := Vector2(sin(g), cos(g))
				var furche := absf(sin(g * 9.0 + y * 0.5 + 1.2 * w._nz2.get_noise_2d(g * 2.0, y * 0.9)))
				var wulst: float = 0.16 * sin(g * 3.0 + y * 0.35) * (0.5 + exp(-y)) + 0.1 * w._nz2.get_noise_3d(gn.x * 2.0, y * 0.8, gn.y * 2.0)
				var rr := rad + wulst - 0.07 * (1.0 - furche)
				if innen:
					rr = maxf(0.1, rad * 0.8 + wulst * 0.7)
				var rand := 1.0 - smoothstep(0.0, 0.22, minf(g - luecke, TAU - luecke - g)) if luecke > 0.01 else 0.0
				rr -= rand * (0.02 if innen else -0.05)
				zp.append(Vector3(gn.x * rr + 0.05 * y * sin(y * 0.6), y, gn.y * rr))
				var c := Color(0.16, 0.125, 0.09).lerp(Color(0.40, 0.33, 0.255), furche * (0.6 + 0.4 * absf(sin(y * 2.3 + g * 4.0))))
				c = c.lerp(Color(0.13, 0.17, 0.05), clampf(0.75 - y * 0.6 + 0.6 * w._nz.get_noise_3d(gn.x * 6.0, y * 3.0, gn.y * 6.0), 0.0, 0.8))
				if innen:
					c = Color(0.09, 0.065, 0.042) * clampf(1.15 - y * 0.35, 0.12, 1.0)
				elif rand > 0.4:
					c = Color(0.46, 0.38, 0.28)
				zc.append(c)
			P.append(zp)
			C.append(zc)
		_netz(_gitter(P, C), Vector3.ZERO, mt, 110.0, not innen, n)
	# thick roots
	var P2 := []
	for k in range(7):
		var g := 0.75 + (TAU - 1.5) * k / 6.0
		P2.clear()
		var C2 := []
		for r in range(9):
			var t := r / 8.0
			var o := Vector2(sin(g + 0.35 * t * sin(k * 2.0)), cos(g + 0.35 * t * sin(k * 2.0))) * (0.85 + 2.0 * t)
			var wo := Vector2(p.x, p.y) + o.rotated(-n.rotation.y) * 1.4
			var yb: float = (G.boden(wo.x, wo.y) - n.position.y) / 1.4
			var dick := lerpf(0.34, 0.07, t)
			var zp := PackedVector3Array()
			var zc := PackedColorArray()
			for i in range(7):
				var a := TAU * i / 7.0
				var qv := Vector2(o.y, -o.x).normalized()
				zp.append(Vector3(o.x + qv.x * cos(a) * dick, yb + lerpf(0.42, -0.02, sqrt(t)) + sin(a) * dick, o.y + qv.y * cos(a) * dick))
				zc.append(Color(0.33, 0.27, 0.2).lerp(Color(0.15, 0.2, 0.06), 0.55 * maxf(0.0, sin(a))))
			P2.append(zp)
			C2.append(zc)
		_netz(_gitter(P2, C2, true), Vector3.ZERO, mt, 60.0, true, n)
	# the crown: several old arolla pines out of one trunk
	for e in [[0.0, 6.6, 0.0, 1.2], [0.35, 4.6, 0.2, 0.9], [-0.3, 5.6, -0.25, 1.0]]:
		var o := Vector2(e[0], e[2]).rotated(-n.rotation.y)
		w.kronen.append([Vector3(p.x + o.x, n.position.y + float(e[1]), p.y + o.y), e[0] * 2.0, e[3]])
	m.add_obstacle(w.bt.W(n.position), 1.8)
	m.set_obstacle_height(8.0)


func _geissen() -> void:
	"""5: two ibex goats and a kid high up on the edge of the rock"""
	var p := O.ort("nische5")
	var d := (O.ort("geissen") - p).normalized()
	var k := 0
	for e in [["geiss", -0.16, 1.0], ["geiss2", 0.3, 0.92], ["kitz", 0.02, 0.5]]:
		var wb: Array = w.wand_bei(p, d.rotated(e[1]))
		if wb.is_empty():
			return
		var g: Dictionary = wb[0]
		var n: int = g["n"]
		var i: int = wb[1]
		var P: PackedVector3Array = g["p"]
		var r: int = int(g["rows"])
		var o: Vector3 = P[r * n + i].lerp(P[(r + 1) * n + i], 0.4)
		var dk := [Vector2(o.x, o.z), Vector2(1.1, 1.1), 0.0, o.y + 0.02]     # what she stands on
		w.bt.decks.append(dk)
		w.decks.append(dk)
		var at: Vector3 = w.bt.W(o)
		var a = m.spawn("ibex", at, at + Vector3(0.1, 0, 0))
		if a == null or not is_instance_valid(a):
			continue
		w.bt._recolor(a, [Color(0.56, 0.45, 0.33), Color(0.5, 0.41, 0.31), Color(0.63, 0.5, 0.36)][k])
		a.scale = Vector3.ONE * float(e[2])
		a.set_meta("k7_tier", e[0])
		var b: Vector3 = w.bt.W(Vector3(p.x, o.y, p.y)) + Vector3(3.0 * (k - 1), 0, 0)
		a.route = [[at, 1.0e6, 0.0, b]]
		a.target = at
		w.tiere.append(a)
		w.teile[e[0]] = a
		k += 1


func _mauer() -> void:
	"""6: what is left of a wall of set stones, and a hearth, from a very old time"""
	var c := O.ort("nische6")
	var e: Array = G.NISCHEN[5][-1]
	var mitte := Vector2(e[0], e[1])
	var d := (mitte - c).normalized()
	if d.length() < 0.5:
		d = Vector2(0.5, 0.86)
	var q := Vector2(-d.y, d.x)
	var bl := [[], []]
	var rng := RandomNumberGenerator.new()
	rng.seed = 61
	var o := mitte + d * 1.6
	for schenkel in [[o - q * 2.9, q, 11, 1.7], [o + q * 2.4 - d * 0.5, -d, 6, 1.2]]:
		for x in range(int(schenkel[2])):
			var hm: float = float(schenkel[3]) * (0.55 + 0.45 * absf(sin(x * 0.9 + 0.6))) * (1.0 - 0.55 * smoothstep(0.55, 1.0, float(x) / int(schenkel[2])))
			var y := 0.0
			var reihe := 0
			while y < hm:
				var p: Vector2 = schenkel[0] + (schenkel[1] as Vector2) * (x * 0.52 + 0.26 * (reihe % 2)) + Vector2(rng.randf_range(-0.06, 0.06), rng.randf_range(-0.06, 0.06))
				if G.abstand(p.x, p.y) > 0.2:
					bl[(x + reihe) % 2].append([Vector3(p.x, G.boden(mitte.x, mitte.y) - 0.15 + y, p.y), rng.randf_range(-0.25, 0.25) + atan2(-(schenkel[1] as Vector2).y, (schenkel[1] as Vector2).x), rng.randf_range(0.36, 0.44)])
				y += 0.2
				reihe += 1
	for k in range(9):                                       # fallen down
		var p := o + q * rng.randf_range(-3.0, 3.0) - d * rng.randf_range(0.5, 1.7)
		bl[0].append([Vector3(p.x, G.boden(p.x, p.y) - 0.08, p.y), rng.randf() * 6.0, rng.randf_range(0.22, 0.36)])
	w._bloecke(["karst1", "karst1"], bl, 70.0)
	var f := mitte - d * 0.2 - q * 0.6
	w.bib.add("feuerring", Vector3(f.x, G.boden(f.x, f.y) + 0.02, f.y), 0.4, {"scale": 1.25})
	w.teile["feuerstelle"] = f


func _uralt() -> void:
	"""1, beside the crystals: strange traces from long ago - three set stones and the circle with three dots"""
	var e: Array = G.NISCHEN[0][-1]
	var c := Vector2(e[0], e[1])
	var d := (c - Vector2(G.NISCHEN[0][-2][0], G.NISCHEN[0][-2][1])).normalized()
	var sm := c - d * 0.6 + Vector2(-d.y, d.x) * 2.4
	var n := _knoten("uralt", sm)
	var zu := (Vector2(G.NISCHEN[0][-2][0], G.NISCHEN[0][-2][1]) - sm).normalized()
	n.rotation.y = atan2(zu.x, zu.y)
	var t := _netz(_tafel(1.5, 1.7, 0.4, 9), Vector3(0, 0, -0.35), tafel_mt, 50.0, true, n)
	t.rotation.x = -0.12
	_ritz(t, "kreis", Vector3(0.0, 0.78, 0.225), 1.4)
	for k in range(3):
		var mi := _netz(_stehstein([0.52, 0.68, 0.46][k], [0.15, 0.17, 0.14][k], 20 + k), Vector3(-1.7 + 0.46 * k, 0.0, 0.25 + 0.14 * (k % 2)), stein_mt, 50.0, true, n)
		mi.rotation.y = k * 0.9


# ---- the resting place ------------------------------------------------------------------------------------------------------------------
func _rast() -> void:
	"""8: the sign on a slab of rock at the north end (its line points north), stones to sit on round an old hearth"""
	var p := O.ort("zeichen")
	var d := Vector2(0.0, -1.0)
	var fuss := p + d * (G.strahl(p, d, 12.0) - 1.3)
	var n := _knoten("zeichen", fuss)
	var t := _netz(_tafel(4.4, 4.6, 0.9, 3), Vector3.ZERO, tafel_mt, 120.0, true, n)
	t.rotation.x = -0.1
	_ritz(t, "zeichen", Vector3(0.0, 2.25, 0.475), 3.1).visibility_range_end = 90.0
	var f := O.ort("rast_feuer")
	w.bib.add("feuerring", Vector3(f.x, G.boden(f.x, f.y) + 0.02, f.y), 0.0)
	var i := 0
	for g in [0.5, 1.5, 2.6, 3.9, 5.2]:
		var s: Vector2 = f + Vector2(cos(g), sin(g)) * 2.1
		var mi := _netz(_flachstein(0.55 + 0.08 * (i % 3), 0.42, 0.62, 70 + i), Vector3(s.x, G.boden(s.x, s.y) + 0.42, s.y), stein_mt, 70.0)
		mi.rotation.y = -g + PI * 0.5
		m.add_obstacle(w.bt.W(mi.position), 0.45)
		m.set_obstacle_height(0.45)
		w.teile["sitz_%d" % (i + 1)] = mi
		i += 1
