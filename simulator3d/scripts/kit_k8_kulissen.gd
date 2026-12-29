extends RefCounted
## Kapitel 8: die KULISSEN des Tals der Hirten (Teil von kit_k8_welt.gd, dort in bauen() gerufen). Orte: kit_k8_orte.gd.
## Bewegliche Teile: welt.teile[name] → Node3D (Kinder von welt.holder, Tal-Koordinaten):
##   "stamm"            Mitte der Achse, lokale z = quer über die Schlucht (a → b): Drehen = rotation um die eigene z-Achse
##   "griff_1…9"        Griffsteine, Ursprung auf der Wandfläche (O.griff(i)); "griff_absatz_1", "…_2" die sicheren Absätze
##   "bruecke_1…14"     Segmente von a nach b, Ursprung = Mitte der Oberseite (O.bruecke(i)), lokale z = a → b
##   "ritz_1…3"         Steinplatten mit Kreis / Punkten / Strich, +z schaut zum Leser
##   "drehstein_1…3"    dreiseitige Steine, von links nach rechts; Drehung 0 = Kreis zur Figur, + TAU/3 = Punkte, + 2·TAU/3 = Strich
##   "ritz_tor"         Steinplatte im Durchgang (senken: position.y, 3,4 m); gesperrt über G.sperren["ritz_tor"]
##   "rutsch_fels_1…5"  Felsblöcke in der Geröllrutsche · "zeichen", "mauer_zeichen", "hoehle_zeichen", "wandkarte" Platten mit Zeichnung

const G = preload("res://scripts/kit_k8_gelaende.gd")
const O = preload("res://scripts/kit_k8_orte.gd")
const Natur = preload("res://scripts/grafik_natur.gd")
const Streu = preload("res://scripts/boden_streu.gd")

var w                                   # kit_k8_welt.gd
var m
var lite := false
var tafel_mt: Material            # smooth slabs, hardly any moss
var stein_mt: ShaderMaterial            # like the walls, but the pattern goes with the stone (it can be moved)
var dunkel_mt: StandardMaterial3D
var farb_mt: StandardMaterial3D         # plain, colour of the corners (wood, crystals no)
var fels_l: Material                    # loose rocks
var tris := 0
var _falter: Array = []                 # butterflies: [node, wing, wing, place, phase]
var _t := 0.0


func _init(welt) -> void:
	w = welt
	m = w.m
	lite = w.lite


func bauen() -> void:
	stein_mt = w.fels_mt.duplicate()
	stein_mt.set_shader_parameter("lokal", 1.0)
	m.ground_mats.append(stein_mt)
	tafel_mt = stein_mt.duplicate() if not lite else StandardMaterial3D.new()
	if lite:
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
	farb_mt = StandardMaterial3D.new()
	farb_mt.vertex_color_use_as_albedo = true
	farb_mt.roughness = 1.0
	farb_mt.metallic_specular = 0.1
	farb_mt.cull_mode = BaseMaterial3D.CULL_DISABLED
	if lite:
		fels_l = StandardMaterial3D.new()
		(fels_l as StandardMaterial3D).albedo_color = Color(0.31, 0.275, 0.21)
		(fels_l as StandardMaterial3D).roughness = 0.95
	else:
		fels_l = Streu.rock_mat(m, w.FELS_TON.lightened(0.08), false)
	_kanten()
	_platten()
	_loecher()
	_rast()
	_mauern()
	_huette()
	_murmeltiere()
	_stamm()
	_tropfstein()
	_kristallhoehle()
	_wiese()
	_horst()
	_rutsche()
	_salamander()
	_haende()
	_ritzzeichen()
	_tor()
	_griffe()
	_regenbogen()
	_bruecke()
	_hoehle()
	w._kahl_l.clear()
	if not lite:
		for e in [["nische1", 1.0, 10.0], ["nische2", 1.0, 11.0], ["nische4", 1.1, 11.0], ["nische5", 1.0, 10.0], ["ritz_2", 0.9, 9.0]]:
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


# ---- edges of rock ----
func _quer_linie(o: Vector2, d: Vector2, weit := 20.0) -> Array:
	"""from wall to wall through o, across d: points every 0.5 m, with the direction down (−d)"""
	var q := Vector2(-d.y, d.x)
	var out := []
	var a := 0.0
	while a > -weit and G.abstand(o.x + q.x * a, o.y + q.y * a) > -1.6:
		a -= 0.5
	var b := 0.0
	while b < weit and G.abstand(o.x + q.x * b, o.y + q.y * b) > -1.6:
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
		_felskante(_quer_linie(Vector2(s[2], s[3]), Vector2(s[4], s[5]).normalized()), 1.15)
	for S in G.SCHLUCHTEN:                                   # both rims of the gorges
		var d := Vector2(S[2], S[3])
		var c := Vector2(S[0], S[1])
		for sd in [-1.0, 1.0]:
			_felskante(_quer_linie(c + d * float(S[4]) * sd, d * sd, 60.0), 1.3 if float(S[5]) < 12.0 else 2.4)
	# Maggie's ledge: three steps
	for a in G.ABSAETZE:
		_felskante(_eck_linie([Vector2(-1190.0, a[3]), Vector2(a[0], a[3]), Vector2(a[0], a[1]), Vector2(-1190.0, a[1])]), 0.6)
	for f in G.FAELLE:
		_kantenfall(int(f[0]), int(f[1]))


func _felskante(L: Array, vor: float) -> void:
	"""the rock of a step: in front of the ground that rises there within a metre, broken, moss on its edge"""
	var lo := PackedFloat32Array()
	var hi := PackedFloat32Array()
	for e in L:
		var p: Vector2 = e[0]
		var d: Vector2 = e[1]
		lo.append(G.boden(p.x + d.x * 1.6, p.y + d.y * 1.6))
		hi.append(maxf(lo[-1] + 0.1, G.boden(p.x - d.x * 1.1, p.y - d.y * 1.1)))
	var hm := 0.0
	for i in range(lo.size()):
		hm = maxf(hm, hi[i] - lo[i])
	var gross := clampf(hm / 3.5, 1.0, 3.2)                  # a high face: bigger blocks, deeper bays
	var rows := maxi(4, int(ceil(hm / ((0.32 if not lite else 0.7) * minf(gross, 2.2)))))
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
			var riss: float = w._zell.get_noise_3dv(n3 * 1.6 / gross)
			o += (0.16 * riss + 0.14 * w._nz2.get_noise_3dv(n3) + 0.25 * maxf(0.0, w._nz.get_noise_3dv(n3 * 1.5 / gross))) * (1.0 - 0.75 * t) * gross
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
			if hi[i] - lo[i] > 0.5 and G.abstand(q.x, q.y) > 0.2 and G.bach_bei(q).x > 1.7:
				w._absaetze.append([Vector3(q.x, hi[i] + 0.04, q.y), Vector3(0, 1, 0), -1.0, true])
	var md: Vector2 = L[L.size() / 2][1]
	_netz(_gitter(P, C, false, Vector3(md.x, 0.6, md.y)), Vector3.ZERO, w.fels_mt, 120.0)


func _kantenfall(von: int, zu: int) -> void:
	"""a stream comes over an edge: a bent sheet of water, spray and wet blocks at its foot"""
	var i1: int = int(G.bach_i[von][1]) - 1
	var bp: Vector2 = G.bach[i1]
	var d: Vector2 = (G.bach[i1 - 3] - bp).normalized()     # back up the stream
	var oben: float = G.bach_y[i1]
	var unten := INF
	var bd := INF
	for i in range(G.bach_i[zu][0], G.bach_i[zu][1]):
		var a: float = G.bach[i].distance_to(bp - d * 2.0)
		if a < bd:
			bd = a
			unten = G.bach_y[i]
	var f := bp - d * 2.0
	unten = maxf(unten, G.boden(f.x, f.y) + 0.05)
	_wasserfall(bp, d, oben, unten, 2.0)


func _wasserfall(bp: Vector2, d: Vector2, oben: float, unten: float, breite: float) -> void:
	"""water leaps over an edge at bp, falling away from d"""
	var q := Vector2(-d.y, d.x)
	var h := oben - unten
	var weit := 1.6 + 0.16 * h                                # well clear of the bulges
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var L := []
	for k in range(4):
		L.append([1.3 - 0.5 * k, oben + 0.02, 0.0])
	for k in range(1, 15):
		var t := k / 14.0
		L.append([-0.2 - weit * sqrt(t) - 0.12 * t, oben - h * t * t, t])
	for k in range(L.size() - 1):
		for t in [[0, -1], [1, -1], [0, 1], [0, 1], [1, -1], [1, 1]]:
			var e: Array = L[k + t[0]]
			var p := bp + d * float(e[0]) + q * float(t[1]) * breite * 0.5 * (0.85 + 0.35 * float(e[2]))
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
	_netz(st, Vector3.ZERO, fm, 160.0, false).layers = 1
	var f := bp - d * (weit + 0.4)
	if neu:
		var gi: CPUParticles3D = w._gischt(34, Vector3(breite * 0.45, 0.06, 0.35), 0.5 + 0.05 * h)
		gi.position += Vector3(f.x, unten, f.y)
		gi.visibility_range_end = 90.0
		w.holder.add_child(gi)
	m.add_sound(-12.0, w.bt.W(Vector3(f.x, unten, f.y)), 1.0e7)
	var bl := []
	for k in range(7):
		var p := f + q * (breite * 0.6 + 0.35 + 0.3 * (k / 2)) * (-1.0 if k % 2 == 0 else 1.0) - d * (0.9 - 0.45 * (k / 2))
		if G.boden(p.x, p.y) < unten + 1.0:
			bl.append([Vector3(p.x, G.boden(p.x, p.y) - 0.12, p.y), k * 1.9, 0.35 + 0.13 * (k % 3)])
	w._bloecke(["karst0"], [bl], 90.0)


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


func _platten() -> void:
	for k in range(G.PLATTEN.size()):
		var pl: Array = G.PLATTEN[k]
		var p := Vector2(pl[0], pl[1])
		var mi := _netz(_flachstein(float(pl[2]) + 0.35, 1.15, 0.6, 31 + k), Vector3(p.x, G.boden(p.x, p.y) + 0.07, p.y), stein_mt, 90.0)
		var b := INF
		var bi := 1
		for j in range(1, G.bach.size() - 1):
			if G.bach[j].distance_to(p) < b:
				b = G.bach[j].distance_to(p)
				bi = j
		var t: Vector2 = G.bach[bi + 1] - G.bach[bi - 1]
		mi.rotation.y = atan2(-t.x, -t.y)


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
	"""where a stream goes into the rock or comes out of it"""
	var n := 0
	for e in G.bach_i:
		var alt: bool = G.abstand(G.bach[e[0]].x, G.bach[e[0]].y) > 0.0
		for i in range(int(e[0]) + 1, int(e[1])):
			var innen: bool = G.abstand(G.bach[i].x, G.bach[i].y) > 0.0
			if innen != alt:
				var j := clampi(i + (4 if alt else -5), int(e[0]), int(e[1]) - 1)
				if G.abstand(G.bach[j].x, G.bach[j].y) < -1.2 and G.tiefe(G.bach[i]) < 0.1:
					var p: Vector2 = G.bach[i]
					var hinein: Vector2 = -G.grad_d(p, 1.5)
					_portal(p - hinein * 0.5, hinein, G.bach_y[i], 2.0 * G.bach_w[i] + 0.5, 0.95, 60 + n)
					n += 1
				alt = innen
	w.info_d["bachloecher"] = n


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


func _fleck(D: PackedFloat32Array, sz: int, a: Vector2, b: Vector2, r: float) -> void:
	"""a line from a to b (0 … 1), r thick, into a map of distances"""
	var x0 := maxi(0, int((minf(a.x, b.x) - r - 0.03) * sz))
	var x1 := mini(sz - 1, int((maxf(a.x, b.x) + r + 0.03) * sz))
	var y0 := maxi(0, int((minf(a.y, b.y) - r - 0.03) * sz))
	var y1 := mini(sz - 1, int((maxf(a.y, b.y) + r + 0.03) * sz))
	for y in range(y0, y1 + 1):
		for x in range(x0, x1 + 1):
			var p := Vector2(x + 0.5, y + 0.5) / sz
			p += Vector2(w._nz2.get_noise_2d(x * 0.11, y * 0.11), w._nz2.get_noise_2d(x * 0.11 + 90.0, y * 0.11)) * 0.012
			var d: float = p.distance_to(Geometry2D.get_closest_point_to_segment(p, a, b)) - r if a != b else p.distance_to(a) - r
			var o := y * sz + x
			if d < D[o]:
				D[o] = d


func _kreislinie(D: PackedFloat32Array, sz: int, c: Vector2, r: float, dick: float, von := 0.0, bis := TAU) -> void:
	var n := maxi(8, int(36 * (bis - von) / TAU))
	for i in range(n):
		_fleck(D, sz, c + Vector2.from_angle(lerpf(von, bis, float(i) / n)) * r, c + Vector2.from_angle(lerpf(von, bis, float(i + 1) / n)) * r, dick)


func _tierbild(D: PackedFloat32Array, sz: int, c: Vector2, g: float, art: String, sp := 1.0) -> void:
	"""an animal as somebody drew it long ago: goat, cow, dog, herdsman"""
	var P := func(x: float, y: float) -> Vector2: return c + Vector2(x * sp, y) * g
	if art == "hirt":
		_fleck(D, sz, P.call(0, -0.95), P.call(0, -0.95), 0.15 * g)
		_fleck(D, sz, P.call(0, -0.75), P.call(0, -0.1), 0.085 * g)
		_fleck(D, sz, P.call(0, -0.1), P.call(-0.25, 0.6), 0.06 * g)
		_fleck(D, sz, P.call(0, -0.1), P.call(0.25, 0.6), 0.06 * g)
		_fleck(D, sz, P.call(0, -0.6), P.call(0.5, -0.45), 0.05 * g)
		_fleck(D, sz, P.call(0, -0.6), P.call(-0.35, -0.2), 0.05 * g)
		_fleck(D, sz, P.call(0.52, -1.1), P.call(0.5, 0.6), 0.035 * g)
		return
	var hoch := 0.22 if art == "kuh" else 0.16
	_fleck(D, sz, P.call(-0.5, -0.1), P.call(0.45, -0.16), hoch * g)
	for x in [-0.55, -0.36, 0.3, 0.5]:
		_fleck(D, sz, P.call(x, 0.0), P.call(x * 1.06, 0.55 if art != "hund" else 0.42), 0.055 * g)
	_fleck(D, sz, P.call(0.45, -0.2), P.call(0.68, -0.48), 0.1 * g)
	_fleck(D, sz, P.call(0.68, -0.5), P.call(0.92, -0.42), 0.085 * g)
	if art == "bock":                                        # the big bent horn
		_fleck(D, sz, P.call(0.7, -0.56), P.call(0.6, -0.95), 0.045 * g)
		_fleck(D, sz, P.call(0.6, -0.95), P.call(0.32, -1.1), 0.04 * g)
		_fleck(D, sz, P.call(0.32, -1.1), P.call(0.08, -0.98), 0.03 * g)
	elif art == "kuh":
		_fleck(D, sz, P.call(0.72, -0.56), P.call(0.86, -0.82), 0.035 * g)
		_fleck(D, sz, P.call(0.66, -0.56), P.call(0.56, -0.82), 0.035 * g)
		_fleck(D, sz, P.call(-0.66, -0.2), P.call(-0.78, 0.25), 0.03 * g)
	else:
		_fleck(D, sz, P.call(-0.6, -0.15), P.call(-0.85, -0.5), 0.045 * g)
		_fleck(D, sz, P.call(0.66, -0.56), P.call(0.62, -0.74), 0.05 * g)


func _ritz_bild(was: String) -> ImageTexture:
	"""a sign in the rock: «zeichen» (circle, three dots, line up), «kreis», «punkte», «strich» (single), «herde», «herde2», «karte», «hand»"""
	var sz := 256 if not was in ["karte", "herde", "herde2", "leute"] else 512
	var D := PackedFloat32Array()
	D.resize(sz * sz)
	D.fill(1.0)
	var c := Vector2(0.5, 0.66)
	match was:
		"zeichen":
			_kreislinie(D, sz, c, 0.25, 0.019)
			for k in range(3):
				var g := c + Vector2.from_angle(-PI * 0.5 + k * TAU / 3.0) * 0.12
				_fleck(D, sz, g, g, 0.036)
			_fleck(D, sz, Vector2(0.5, 0.41), Vector2(0.5, 0.06), 0.018)
		"kreis":
			_kreislinie(D, sz, Vector2(0.5, 0.5), 0.34, 0.035)
		"punkte":
			for k in range(3):
				var g := Vector2(0.5, 0.54) + Vector2.from_angle(-PI * 0.5 + k * TAU / 3.0) * 0.24
				_fleck(D, sz, g, g, 0.075)
		"strich":
			_fleck(D, sz, Vector2(0.5, 0.86), Vector2(0.5, 0.14), 0.036)
		"herde":
			for e in [[0.16, 0.3, 0.1, "bock", 1.0], [0.38, 0.24, 0.085, "bock", 1.0], [0.29, 0.5, 0.11, "bock", 1.0], [0.56, 0.42, 0.13, "kuh", 1.0], [0.8, 0.55, 0.14, "kuh", 1.0], [0.52, 0.72, 0.11, "bock", 1.0],
					[0.24, 0.76, 0.08, "hund", 1.0], [0.09, 0.68, 0.15, "hirt", 1.0], [0.77, 0.24, 0.075, "bock", 1.0]]:
				_tierbild(D, sz, Vector2(e[0], e[1]), e[2], e[3], e[4])
		"herde2":
			for e in [[0.3, 0.38, 0.17, "bock", -1.0], [0.68, 0.3, 0.12, "bock", -1.0], [0.6, 0.66, 0.16, "hirt", -1.0], [0.8, 0.72, 0.14, "hirt", -1.0], [0.36, 0.78, 0.09, "hund", -1.0]]:
				_tierbild(D, sz, Vector2(e[0], e[1]), e[2], e[3], e[4])
			_kreislinie(D, sz, Vector2(0.88, 0.14), 0.05, 0.012)
			for k in range(8):
				_fleck(D, sz, Vector2(0.88, 0.14) + Vector2.from_angle(k * TAU / 8.0) * 0.075, Vector2(0.88, 0.14) + Vector2.from_angle(k * TAU / 8.0) * 0.105, 0.007)
		"leute":                                             # the whole sign, and round it the herdsmen, their children, the animals, the mountains
			var o := Vector2(0.5, 0.56)
			_kreislinie(D, sz, o, 0.17, 0.013)
			for k in range(3):
				var g := o + Vector2.from_angle(-PI * 0.5 + k * TAU / 3.0) * 0.08
				_fleck(D, sz, g, g, 0.024)
			_fleck(D, sz, Vector2(0.5, 0.39), Vector2(0.5, 0.17), 0.012)
			for e in [[0.17, 0.5, 0.115, "hirt", 1.0], [0.27, 0.56, 0.06, "hirt", 1.0], [0.84, 0.5, 0.115, "hirt", -1.0], [0.74, 0.57, 0.055, "hirt", -1.0], [0.34, 0.86, 0.1, "hirt", 1.0], [0.44, 0.9, 0.055, "hirt", 1.0],
					[0.16, 0.8, 0.095, "bock", 1.0], [0.62, 0.86, 0.09, "bock", -1.0], [0.84, 0.8, 0.11, "kuh", -1.0], [0.52, 0.91, 0.05, "hund", 1.0]]:
				_tierbild(D, sz, Vector2(e[0], e[1]), e[2], e[3], e[4])
			for e in [[0.1, 0.24, 0.09], [0.24, 0.18, 0.12], [0.37, 0.24, 0.08], [0.64, 0.23, 0.09], [0.77, 0.17, 0.12], [0.9, 0.24, 0.08]]:
				_fleck(D, sz, Vector2(e[0] - e[2] * 0.8, e[1] + e[2]), Vector2(e[0], e[1] - e[2] * 0.6), 0.008)
				_fleck(D, sz, Vector2(e[0], e[1] - e[2] * 0.6), Vector2(e[0] + e[2] * 0.8, e[1] + e[2]), 0.008)
		"karte":                                             # the valleys (circles), their stones (dots) and the ways between them (lines)
			var T := [[0.2, 0.8, 0.075, 3], [0.4, 0.58, 0.085, 3], [0.33, 0.27, 0.06, 2], [0.63, 0.36, 0.07, 4], [0.82, 0.62, 0.065, 1], [0.78, 0.16, 0.05, 2], [0.62, 0.82, 0.055, 5]]
			for t in T:
				var o := Vector2(t[0], t[1])
				_kreislinie(D, sz, o, t[2], 0.0075)
				for k in range(int(t[3])):
					var g := o + (Vector2.from_angle(-PI * 0.5 + k * TAU / int(t[3])) * float(t[2]) * 0.5 if int(t[3]) > 1 else Vector2.ZERO)
					_fleck(D, sz, g, g, 0.011)
			for e in [[0, 1], [1, 2], [1, 3], [3, 4], [3, 5], [1, 6]]:
				var a := Vector2(T[e[0]][0], T[e[0]][1])
				var b := Vector2(T[e[1]][0], T[e[1]][1])
				var u := (b - a).normalized()
				a += u * float(T[e[0]][2])
				b -= u * float(T[e[1]][2])
				var q := Vector2(-u.y, u.x)
				for k in range(6):                                 # winding, like the valleys
					var f := func(x: float) -> Vector2: return a.lerp(b, x) + q * 0.018 * sin(x * TAU)
					_fleck(D, sz, f.call(k / 6.0), f.call((k + 1) / 6.0), 0.006)
			for e in [[0.08, 0.5], [0.13, 0.42], [0.5, 0.12], [0.56, 0.07], [0.93, 0.36], [0.96, 0.44], [0.42, 0.93], [0.83, 0.9]]:      # mountains
				_fleck(D, sz, Vector2(e[0] - 0.04, e[1] + 0.05), Vector2(e[0], e[1] - 0.03), 0.006)
				_fleck(D, sz, Vector2(e[0], e[1] - 0.03), Vector2(e[0] + 0.04, e[1] + 0.05), 0.006)
		"hand":
			_fleck(D, sz, Vector2(0.44, 0.68), Vector2(0.56, 0.68), 0.13)
			_fleck(D, sz, Vector2(0.5, 0.8), Vector2(0.5, 0.95), 0.085)
			for e in [[0.37, 0.55, 0.28, 0.24, 0.04], [0.46, 0.5, 0.43, 0.13, 0.043], [0.55, 0.5, 0.58, 0.12, 0.043], [0.63, 0.55, 0.72, 0.22, 0.038], [0.66, 0.7, 0.86, 0.52, 0.045]]:
				_fleck(D, sz, Vector2(e[0], e[1]), Vector2(e[2], e[3]), e[4])
	var img := Image.create(sz, sz, true, Image.FORMAT_RGBA8)
	img.fill(Color(1, 1, 1, 0))
	for y in range(sz):
		for x in range(sz):
			var d := D[y * sz + x]
			var kk := 1.0 - smoothstep(-0.004, 0.008, d)
			if kk > 0.0:
				kk *= 0.82 + 0.35 * w._nz2.get_noise_2d(x * 0.35, y * 0.35)
				img.set_pixel(x, y, Color(1, 1, 1, clampf(kk, 0.0, 1.0)))
	img.generate_mipmaps()
	return ImageTexture.create_from_image(img)


const RITZ := Color(0.085, 0.07, 0.05, 0.9)
const OCKER := Color(0.42, 0.13, 0.045, 0.92)
const RUSS := Color(0.05, 0.04, 0.035, 0.9)
var _bilder := {}
var _ritze := {}


func _ritz(eltern: Node3D, was: String, p: Vector3, gross: float, dreh := Vector3.ZERO, farbe := RITZ) -> MeshInstance3D:
	"""a sign as a thin picture in front of a stone (looks to +z)"""
	if not _bilder.has(was):
		_bilder[was] = _ritz_bild(was)
	var key := was + farbe.to_html()
	if not _ritze.has(key):
		var mt := StandardMaterial3D.new()
		mt.albedo_texture = _bilder[was]
		mt.albedo_color = farbe
		mt.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mt.roughness = 1.0
		mt.metallic_specular = 0.0
		_ritze[key] = mt
	var qm := QuadMesh.new()
	qm.size = Vector2(gross, gross)
	var mi := MeshInstance3D.new()
	mi.mesh = qm
	mi.material_override = _ritze[key]
	mi.layers = 1
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.position = p
	mi.rotation = dreh
	mi.visibility_range_end = 70.0
	eltern.add_child(mi)
	return mi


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


# ---- 2 the walls of the herdsmen ----------------------------------------------------------------------------------------------------
func _trocken(L: Array, h: float, oben := 0.0) -> void:
	"""a wall of set stones along L (points), h high; its top crumbles by «oben»; one does not walk through"""
	var rng := RandomNumberGenerator.new()
	rng.seed = int(absf(L[0].x) * 10.0)
	var bl := []
	var hin := 0
	var kern := SurfaceTool.new()
	kern.begin(Mesh.PRIMITIVE_TRIANGLES)
	var schritt := 0.5 if not lite else 0.8
	var vor := Vector2.INF
	var vor_h := 0.0
	for i in range(L.size() - 1):
		var a: Vector2 = L[i]
		var b: Vector2 = L[i + 1]
		var t := (b - a).normalized()
		var x := 0.0
		while x < a.distance_to(b):
			var p := a + t * x
			x += schritt
			hin += 1
			if G.abstand(p.x, p.y) < -0.6 or G.bach_bei(p).x < 1.5:
				vor = Vector2.INF
				continue
			var g: float = G.boden(p.x, p.y)
			var hm: float = h * (1.0 - oben * clampf(0.25 + 1.3 * w._nz.get_noise_2d(p.x * 2.5, p.y * 2.5), 0.0, 1.0))
			var y := 0.0
			var reihe := 0
			while y < hm:
				var q := p + t * (schritt * 0.5 * (reihe % 2)) + Vector2(rng.randf_range(-0.05, 0.05), rng.randf_range(-0.05, 0.05))
				bl.append([Vector3(q.x, g - 0.08 + y, q.y), atan2(-t.y, t.x) + rng.randf_range(-0.22, 0.22), rng.randf_range(0.29, 0.47) * (schritt / 0.5) ** 0.6])
				y += 0.19 * (schritt / 0.5) ** 0.6
				reihe += 1
			if hin % 2 == 0:
				m.add_obstacle(w.bt.W(Vector3(p.x, g, p.y)), 0.55)
				m.set_obstacle_height(hm)
			if vor != Vector2.INF:                               # dark behind the joints
				for v in [[vor, 0.0], [p, 0.0], [vor, vor_h], [vor, vor_h], [p, 0.0], [p, hm]]:
					var c: Vector2 = v[0]
					kern.set_color(Color(0.05, 0.045, 0.035))
					kern.add_vertex(Vector3(c.x, G.boden(c.x, c.y) + maxf(float(v[1]) - 0.15, -0.1), c.y))
			vor = p
			vor_h = hm
	_steinhaufen(bl, 75.0)
	_netz(kern, Vector3.ZERO, dunkel_mt, 75.0, false)


var _netze := {}


func _stein_netz(fein: int, sz: Vector3) -> ArrayMesh:
	"""a plain stone with few corners (20 / 80 triangles): there are hundreds of them"""
	if not _netze.has(fein):
		var rng := RandomNumberGenerator.new()
		rng.seed = 5 + fein
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var r := Streu._rock_pts(rng, fein, sz, 6, 0.16)
		Streu._add_tris(st, r[0], r[1], Transform3D(Basis(), Vector3(0, sz.y * 0.35, 0)), Streu._foot_col(-0.05), true)
		_netze[fein] = st.commit()
	return _netze[fein]


func _steinhaufen(bl: Array, weit: float) -> void:
	"""set stones: flat blocks without a body of their own"""
	var xs := []
	for e in bl:
		xs.append(Transform3D(Basis(Vector3.UP, float(e[1])).scaled(Vector3(1.25, 1.15, 1.1) * float(e[2])), e[0]))
	w._mm(_stein_netz(1 if not lite else 0, Vector3(1.05, 0.45, 0.85)), xs, fels_l, weit, true)
	tris += xs.size() * (80 if not lite else 20)


func _schild(name: String, ort: String, was: String, breit: float, hoch: float, weg: float, farbe := RITZ, gross := 0.0) -> Node3D:
	"""an upright slab with a sign near the wall beside a place, looking at who stands there"""
	var p := O.ort(ort)
	var g: Vector2 = G.grad_d(p, 2.0)                          # out of the wall
	var l := minf(weg, G.strahl(p, -g, 12.0) - 0.3)
	var n := _knoten(name, p - g * l)
	n.rotation.y = atan2(g.x, g.y)
	var t := _netz(_tafel(breit, hoch, 0.5, name.hash() % 37), Vector3.ZERO, tafel_mt, 100.0, true, n)
	t.rotation.x = -0.1
	var gr := gross if gross > 0.0 else minf(breit, hoch) * 0.78
	_ritz(t, was, Vector3(0.0, hoch * 0.52, 0.275), gr, Vector3.ZERO, farbe)
	m.add_obstacle(w.bt.W(n.position), breit * 0.42)
	m.set_obstacle_height(hoch)
	w.kahl_extra.append([p - g * l * 0.6, 1.0])
	return n


func _mauern() -> void:
	# a wall right across the pasture, the trail goes through its gate: two standing stones and a lintel
	var k: int = G.naechst(Vector2(-1246.0, -49.0))
	var c: Vector2 = G.pfad[k]
	var d: Vector2 = (G.pts[k + 3] - G.pts[k - 3]).normalized()
	var q: Vector2 = G.quer(k)
	var li: float = G.strahl(c, -q, 24.0)
	var re: float = G.strahl(c, q, 24.0)
	_trocken([c - q * 1.7, c - q * li], 1.5, 0.45)
	_trocken([c + q * 1.7, c + q * re], 1.6, 0.3)
	for sd in [-1.0, 1.0]:
		var p: Vector2 = c + q * 1.45 * sd
		_netz(_stehstein(2.5, 0.36, 41 + int(sd)), Vector3(p.x, G.boden(p.x, p.y), p.y), stein_mt, 110.0)
	var ob := _netz(_flachstein(2.05, 0.42, 0.42, 43), Vector3(c.x, G.boden(c.x, c.y) + 2.86, c.y), stein_mt, 110.0)
	ob.rotation.y = atan2(-q.y, q.x)
	w.kahl_extra.append([c, 1.6])
	# the pen: a ring, open towards the trail
	var m0 := O.ort("pferch")
	var zu := (O.ort("mauer_zeichen") - m0).angle()
	var L := []
	for i in range(21):
		L.append(m0 + Vector2.from_angle(zu + 0.36 + (TAU - 0.72) * i / 20.0) * 4.1)
	_trocken(L, 1.5, 0.3)
	w.kahl_extra.append([m0, 1.8])
	# a second wall going up the pasture
	_trocken([Vector2(-1246.5, -98.5), Vector2(-1244.0, -89.5), Vector2(-1246.0, -88.0)], 1.0, 0.7)
	_schild("mauer_zeichen", "mauer_zeichen", "zeichen", 2.1, 2.5, 1.9, RITZ, 1.75)


func _huette() -> void:
	"""side place 1: a hut of set stones, round, its roof a vault of stones, grass on it"""
	var e: Array = G.NISCHEN[0][-1]
	var c := Vector2(e[0] + 1.6, e[1] - 0.6)
	var zu := (O.ort("nische1") - c).normalized()
	var n := _knoten("huette", c)
	var y0 := n.position.y
	var bl := []
	var rng := RandomNumberGenerator.new()
	rng.seed = 91
	var y := 0.0
	var reihe := 0
	var R := 2.2
	var rad := func(h: float) -> float: return R if h < 1.35 else R * sqrt(maxf(0.0, 1.0 - pow((h - 1.35) / 1.75, 2.0)))
	while y < 3.05:
		var r: float = rad.call(y)
		var z := maxi(3, int(TAU * r / 0.47))
		for i in range(z):
			var a := TAU * (i + 0.5 * (reihe % 2)) / z
			var v := Vector2.from_angle(a)
			if y < 1.5 and v.dot(zu) > cos(0.36) and r > 1.0:
				continue
			var p := c + v * (r + rng.randf_range(-0.05, 0.05))
			bl.append([Vector3(p.x, y0 - 0.1 + y, p.y), -a + PI * 0.5 + rng.randf_range(-0.2, 0.2), rng.randf_range(0.37, 0.45)])
			if y > 1.7 and rng.randf() < 0.55:
				w._absaetze.append([Vector3(p.x, y0 + y + 0.2, p.y), Vector3(v.x * 0.4, 0.9, v.y * 0.4).normalized(), -1.0, true])
		y += 0.2
		reihe += 1
	_steinhaufen(bl, 75.0)
	var st := SurfaceTool.new()                                # dark inside
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in range(24):
		for j in range(8):
			for t in [[0, 0], [1, 0], [0, 1], [0, 1], [1, 0], [1, 1]]:
				var h: float = (j + t[1]) / 8.0 * 3.0
				var a: float = TAU * (i + t[0]) / 24.0
				var v := Vector2.from_angle(a)
				var r: float = maxf(0.05, float(rad.call(h)) - 0.12)
				if v.dot(zu) > cos(0.34) and h < 1.5:
					r = 0.9
				st.set_color(Color(0.035, 0.03, 0.024))
				st.add_vertex(Vector3(c.x + v.x * r, y0 + h, c.y + v.y * r))
	_netz(st, Vector3.ZERO, dunkel_mt, 75.0, false)
	var tp := c + zu * (R + 0.05)                              # the lintel
	var ls := _netz(_flachstein(0.95, 0.4, 0.26, 44), Vector3(tp.x, y0 + 1.72, tp.y), stein_mt, 75.0)
	ls.rotation.y = atan2(zu.x, zu.y)
	m.add_obstacle(w.bt.W(n.position), R + 0.2)
	m.set_obstacle_height(3.0)
	w.kahl_extra.append([c + zu * 3.2, 1.4])
	# a stone to sit on and a hearth before the door
	var f := c + zu * 3.9 + Vector2(-zu.y, zu.x) * 2.2
	w.bib.add("feuerring", Vector3(f.x, G.boden(f.x, f.y) + 0.02, f.y), 0.4)
	var s := f + Vector2(-zu.y, zu.x) * 1.3
	_netz(_flachstein(0.7, 0.4, 0.55, 45), Vector3(s.x, G.boden(s.x, s.y) + 0.4, s.y), stein_mt, 70.0)


func _murmeltiere() -> void:
	"""side place 2: burrows and mounds of earth"""
	var e: Array = G.NISCHEN[1][-1]
	var c := Vector2(e[0], e[1])
	for k in range(7):
		var p := c + Vector2.from_angle(k * 2.4) * (1.6 + 0.62 * k)
		if G.abstand(p.x, p.y) > 0.7:
			w.bib.add("burrow", Vector3(p.x, G.boden(p.x, p.y) + 0.02, p.y), k * 1.3)
			w.kahl_extra.append([p, 0.8])
	var bl := []
	for k in range(3):
		var p := c + Vector2(2.2 - k * 1.9, 1.4 + 0.8 * (k % 2))
		bl.append([Vector3(p.x, G.boden(p.x, p.y) - 0.15, p.y), k * 2.0, 0.9 - 0.2 * k])
	w._bloecke(["slab"], [bl], 90.0)


# ---- 3 the trunk over the gorge -----------------------------------------------------------------------------------------------------
func _stamm() -> void:
	var a := O.ort("stamm_a")
	var b := O.ort("stamm_b")
	var d := (b - a).normalized()
	var r: float = O.STAMM["dick"]
	var l: float = O.STAMM["lang"]
	var n := _knoten("stamm", (a + b) * 0.5, O.stamm_y() - r)
	n.rotation.y = atan2(d.x, d.y)
	var na := 20 if not lite else 9
	var rows := 34 if not lite else 9
	var P := []
	var C := []
	for k in range(rows + 3):
		var t := clampf(float(k - 1) / rows, 0.0, 1.0)
		var ende := k == 0 or k == rows + 2
		var zp := PackedVector3Array()
		var zc := PackedColorArray()
		for i in range(na):
			var g := TAU * i / na
			var fu := absf(sin(g * 5.0 + t * 2.0 + 0.8 * w._nz2.get_noise_2d(g * 2.0, t * 14.0)))
			var rr: float = 0.03 if ende else r * (1.0 + 0.16 * pow(t, 6.0) - 0.1 * (1.0 - t)) - 0.035 * (1.0 - fu) + 0.03 * w._nz2.get_noise_3d(cos(g) * 2.0, sin(g) * 2.0, t * 9.0)
			zp.append(Vector3(cos(g) * rr, sin(g) * rr, (t - 0.5) * l))
			var c := Color(0.27, 0.215, 0.16).lerp(Color(0.66, 0.56, 0.43), fu)
			c = c.lerp(Color(0.16, 0.22, 0.06), clampf(sin(g) * 1.0 - 0.6 + 0.9 * w._nz.get_noise_2d(t * 60.0, g * 3.0), 0.0, 0.85))      # moss on top
			if ende:
				c = Color(0.52, 0.42, 0.29)
			zc.append(c)
		P.append(zp)
		C.append(zc)
	_netz(_gitter(P, C, true), Vector3.ZERO, farb_mt, 120.0, true, n)
	# stumps of branches at the sides and below, a plate of roots where it once stood
	for e in [[-2.6, 2.6, 0.5], [-0.7, 4.2, 0.62], [1.4, 3.6, 0.45], [2.9, 5.6, 0.6], [4.3, 2.9, 0.4]]:
		_ast(n, Vector3(cos(e[1]) * r * 0.8, sin(e[1]) * r * 0.8, e[0]), Vector3(cos(e[1]), sin(e[1]), 0.35), e[2], 0.07)
	for k in range(11):
		var g := TAU * k / 11.0
		_ast(n, Vector3(cos(g) * 0.25, sin(g) * 0.25, l * 0.5 - 0.1), Vector3(cos(g), sin(g), 0.35 + 0.3 * sin(k * 2.0)), 1.05 + 0.4 * sin(k * 1.7), 0.12)
	# stones under both ends
	var bl := []
	for sd in [-1.0, 1.0]:
		for k in range(2):
			var p: Vector2 = (a + b) * 0.5 + d * sd * 5.4 + Vector2(-d.y, d.x) * (0.75 if k == 0 else -0.75)
			bl.append([Vector3(p.x, G.boden(p.x, p.y) - 0.15, p.y), k * 2.0 + sd, 0.5])
	w._bloecke(["karst1"], [bl], 80.0)


func _ast(eltern: Node3D, von: Vector3, dir: Vector3, lang: float, dick: float) -> void:
	var u := dir.normalized()
	var a := u.cross(Vector3(0.3, 1.0, 0.2)).normalized()
	var b := u.cross(a)
	var P := []
	var C := []
	for k in range(4):
		var t := minf(k / 2.0, 1.0)
		var r := 0.004 if k == 3 else dick * (1.0 - 0.55 * t)
		var zp := PackedVector3Array()
		var zc := PackedColorArray()
		for i in range(6):
			var g := TAU * i / 6.0
			zp.append(von + u * lang * t + (a * cos(g) + b * sin(g)) * r)
			zc.append(Color(0.33, 0.27, 0.2) * (0.75 + 0.35 * absf(sin(g * 2.0))))
		P.append(zp)
		C.append(zc)
	_netz(_gitter(P, C, true), Vector3.ZERO, farb_mt, 70.0, true, eltern)


# ---- caves --------------------------------------------------------------------------------------------------------------------------
func _zapfen_netz() -> ArrayMesh:
	"""a dripstone, 1 m long, tip down at y = −1"""
	var P := []
	var C := []
	var n := 9 if not lite else 6
	for k in range(9):
		var t := k / 8.0
		var r := 0.17 * pow(1.0 - t, 0.75) + 0.012
		r *= 1.0 + 0.05 * sin(t * 21.0)
		var zp := PackedVector3Array()
		var zc := PackedColorArray()
		for i in range(n):
			var g := TAU * i / n
			var rr := r * (1.0 + 0.14 * sin(g * 3.0 + t * 4.0))
			zp.append(Vector3(cos(g) * rr, 0.12 - 1.12 * t, sin(g) * rr))
			zc.append(Color(0.21, 0.165, 0.11).lerp(Color(0.44, 0.35, 0.235), clampf(t * 0.8 + 0.25 * sin(t * 21.0), 0.0, 1.0)))
		P.append(zp)
		C.append(zc)
	var st := _gitter(P, C, true)
	return st.commit()


func _zapfen(hi: int, zahl: int, gross: float, saat: int) -> void:
	"""dripstones in cave hi: from the roof, and their fellows on the ground"""
	var rng := RandomNumberGenerator.new()
	rng.seed = saat
	var xs := []
	var box: Rect2 = G._hl[hi][4]
	var n := 0
	for _k in range(9000):
		if n >= zahl:
			break
		var p := box.position + Vector2(rng.randf(), rng.randf()) * box.size
		var h: Vector2 = G.hoehle(p)
		if int(h.y) != hi or h.x < 1.5:
			continue
		var D: float = G.abstand(p.x, p.y)
		if D < 0.1 or w._nz.get_noise_2d(p.x * 3.0, p.y * 3.0) < -0.12:                       # in groups
			continue
		if hi == G._hl.size() - 1 and p.distance_to(Vector2(G.LICHTLOCH[0], G.LICHTLOCH[1])) < float(G.LICHTLOCH[2]) + 2.0:
			continue
		var y0: float = G.boden(p.x, p.y)
		var y1: float = G.decke(p.x, p.y)
		var frei: bool = G.pfad_d(p) < 1.3 or w._ort_d(p) < 1.2
		var l: float = minf(rng.randf_range(0.35, 1.0) * gross * (1.6 if n % 9 == 0 else 1.0), (y1 - y0 - 2.7) if frei else (y1 - y0) * 0.8)
		if l < 0.2:
			continue
		var b := rng.randf_range(0.8, 1.5) * (0.6 + 0.4 * l)
		xs.append(Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(b, l, b)), Vector3(p.x, y1 + 0.1, p.y)))
		if not frei and D > 0.2 and rng.randf() < 0.36:
			var g := l * rng.randf_range(0.4, 0.85)
			xs.append(Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(b * 1.35, -g, b * 1.35)), Vector3(p.x, y0 - 0.05, p.y)))
		n += 1
	var mt := StandardMaterial3D.new()
	mt.vertex_color_use_as_albedo = true
	mt.roughness = 0.75
	mt.metallic_specular = 0.25
	mt.cull_mode = BaseMaterial3D.CULL_DISABLED
	w._mm(_zapfen_netz(), xs, mt, 60.0)
	tris += xs.size() * 150


func _tropfstein() -> void:
	"""side place 3: the cave of dripstones, a small still pool in it"""
	_zapfen(1, 34 if lite else 120, 1.7, 303)
	var e: Array = G.NISCHEN[2][-1]
	var c := Vector2(e[0], e[1])
	var y: float = G.boden(c.x, c.y)
	w._licht_punkt(Vector3(c.x - 1.5, y + 2.6, c.y - 1.0), Color(1.0, 0.80, 0.52), 1.7, 9.0)
	w._licht_punkt(Vector3(c.x + 3.0, y + 1.2, c.y - 2.5), Color(0.5, 0.85, 0.95), 1.0, 6.0)
	var p := O.ort("nische3").lerp(c, 0.0) + Vector2(0.4, 6.5)
	w._licht_punkt(Vector3(p.x, G.boden(p.x, p.y) + 2.4, p.y), Color(1.0, 0.86, 0.62), 0.9, 7.0)
	m.add_sound(-22.0, w.bt.W(Vector3(c.x, y, c.y)), 1.0e7)


func _kristalle(p: Vector2, d: Vector2, zahl: int, gross: float, farbe: Color, saat: int) -> void:
	"""a cluster of crystals growing towards d"""
	var mt := StandardMaterial3D.new()
	mt.albedo_color = farbe
	mt.vertex_color_use_as_albedo = true
	mt.roughness = 0.14
	mt.metallic_specular = 0.75
	mt.emission_enabled = true
	mt.emission = farbe * 0.7
	mt.emission_energy_multiplier = 0.32
	mt.cull_mode = BaseMaterial3D.CULL_DISABLED
	var rng := RandomNumberGenerator.new()
	rng.seed = saat
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in range(zahl):
		var hh := gross * rng.randf_range(0.25, 0.8) * (1.5 if k == 0 else 1.0)
		var r := hh * rng.randf_range(0.10, 0.16)
		var ax := (Vector3(d.x, 1.3, d.y) + Vector3(rng.randf_range(-0.9, 0.9), rng.randf_range(-0.4, 0.6), rng.randf_range(-0.9, 0.9))).normalized()
		var u := ax.cross(Vector3.RIGHT).normalized()
		var v := ax.cross(u)
		var o2 := p + Vector2(rng.randf_range(-0.6, 0.6), rng.randf_range(-0.6, 0.6)) * gross
		var o := Vector3(o2.x, G.boden(o2.x, o2.y) - 0.08 - 0.16 * gross, o2.y)
		for i in range(6):
			var a0 := TAU * i / 6.0
			var a1 := TAU * (i + 1) / 6.0
			var q0 := (u * cos(a0) + v * sin(a0)) * r
			var q1 := (u * cos(a1) + v * sin(a1)) * r
			var nn := (q0 + q1).normalized()
			var t0 := o + ax * hh * 0.78
			for tr in [[o + q0, t0 + q0, o + q1], [o + q1, t0 + q0, t0 + q1], [t0 + q0, o + ax * hh, t0 + q1]]:
				var hell := 0.35 + 0.65 * absf(sin(i * 2.1 + k)) if tr[1] == t0 + q0 else 1.0
				for x in tr:
					st.set_color(Color(hell, hell, hell))
					st.set_normal(nn)
					st.add_vertex(x)
	_netz(st, Vector3.ZERO, mt, 70.0, false)


func _kristallhoehle() -> void:
	"""station 4, the way through the rock: a chamber full of crystals, dripstones, drops"""
	_zapfen(0, 24 if lite else 90, 1.1, 404)
	var c := Vector2(G.SPUREN[0]["p"][3][0], G.SPUREN[0]["p"][3][1])
	var k := 0
	for e in [[2.6, 2.6, Color(0.45, 0.85, 0.95), 15], [3.7, 1.7, Color(0.72, 0.55, 0.95), 10], [0.4, 2.0, Color(0.5, 0.92, 0.85), 11], [5.3, 1.3, Color(0.95, 0.72, 0.42), 8], [1.5, 1.2, Color(0.72, 0.55, 0.95), 7]]:
		var d := Vector2.from_angle(e[0])
		var l: float = G.strahl(c, d, 14.0)
		var p := c + d * (l - 0.8)
		if G.pfad_d(p) > 1.6:
			_kristalle(p, -d, int(e[3]), e[1], e[2], 50 + k)
			w._licht_punkt(Vector3(p.x - d.x * 1.4, G.boden(p.x, p.y) + 1.5, p.y - d.y * 1.4), e[2], 1.5 + float(e[1]) * 0.4, 5.0 + float(e[1]) * 1.6)
		k += 1
	# small ones on the way there and on
	for e in [[-1184.0, -286.0, 1.0, Color(0.5, 0.92, 0.85)], [-1167.0, -323.0, 1.5, Color(0.45, 0.85, 0.95)], [-1160.5, -333.0, 0.8, Color(0.72, 0.55, 0.95)]]:
		var o := Vector2(e[0], e[1])
		var d: Vector2 = -G.grad_d(o + Vector2(0.7, 0.4), 1.0)
		var p := o + d * (G.strahl(o, d, 12.0) - 0.6)
		_kristalle(p, -d, 8, e[2], e[3], 60 + k)
		w._licht_punkt(Vector3(p.x - d.x, G.boden(p.x, p.y) + 1.2, p.y - d.y), e[3], 1.4, 6.0)
		k += 1
	m.add_sound(-22.0, w.bt.W(Vector3(c.x, G.boden(c.x, c.y), c.y)), 1.0e7)


func _haende() -> void:
	"""side place 6: a smooth wall full of hands, red and black"""
	var p := O.ort("nische6")
	var e: Array = G.NISCHEN[5][-1]
	var c := Vector2(e[0], e[1])
	var d := (c - Vector2(G.NISCHEN[5][-2][0], G.NISCHEN[5][-2][1])).normalized()
	var fuss := p + d * (G.strahl(p, d, 14.0) - 0.75)
	var n := _knoten("haende", fuss)
	n.rotation = Vector3(-0.08, atan2(-d.x, -d.y), 0)
	_netz(_tafel(5.4, 3.0, 0.7, 7), Vector3.ZERO, tafel_mt, 60.0, true, n)
	var rng := RandomNumberGenerator.new()
	rng.seed = 616
	var orte := []
	for k in range(140):
		var g := rng.randf_range(0.34, 0.48)
		var q := Vector2(rng.randf_range(-2.2, 2.2), rng.randf_range(0.6, 2.35))
		var ok := true
		for o in orte:
			ok = ok and q.distance_to(o) > 0.46
		if not ok or orte.size() > (15 if not lite else 9):
			continue
		orte.append(q)
		var mi := _ritz(n, "hand", Vector3(q.x, q.y, 0.365 + 0.002 * orte.size()), g, Vector3(0, 0, rng.randf_range(-0.6, 0.6)), [OCKER, RUSS, Color(0.62, 0.34, 0.08, 0.9)][k % 3])
		mi.scale.x = -1.0 if rng.randf() < 0.5 else 1.0
	# one small hand, low down: a child's
	_ritz(n, "hand", Vector3(0.3, 0.42, 0.40), 0.17, Vector3(0, 0, 0.2), OCKER)
	w._licht_punkt(n.position + Vector3(-d.x * 2.6, 2.0, -d.y * 2.6), Color(1.0, 0.84, 0.58), 4.5, 8.5)
	var v := Vector2(-1121.5, -557.5)
	w._licht_punkt(Vector3(v.x, G.boden(v.x, v.y) + 2.2, v.y), Color(1.0, 0.86, 0.62), 0.8, 6.0)


# ---- 4 the meadow ---------------------------------------------------------------------------------------------------------------------
func _wiese() -> void:
	"""three standing stones in the flowers, butterflies"""
	var c := O.ort("gabel1_wiese") + Vector2(6.0, -7.0)
	for k in range(3):
		var p := c + Vector2.from_angle(-PI * 0.5 + k * TAU / 3.0) * 2.4
		if G.abstand(p.x, p.y) < 0.8:
			continue
		var mi := _netz(_stehstein([1.9, 1.45, 1.65][k], 0.34, 51 + k), Vector3(p.x, G.boden(p.x, p.y), p.y), stein_mt, 110.0)
		mi.rotation.y = k * 1.1
		m.add_obstacle(w.bt.W(mi.position), 0.45)
		m.set_obstacle_height(1.6)
	var rng := RandomNumberGenerator.new()
	rng.seed = 77
	var fl := SurfaceTool.new()                                # one wing, 1 long, hinge at x = 0
	fl.begin(Mesh.PRIMITIVE_TRIANGLES)
	for t in [[0, 0, -0.5], [0.95, 0, -0.75], [0.7, 0, 0.0], [0, 0, -0.5], [0.7, 0, 0.0], [0, 0, 0.45], [0, 0, 0.45], [0.7, 0, 0.0], [0.62, 0, 0.62]]:
		fl.set_normal(Vector3.UP)
		fl.set_color(Color(1, 1, 1) if t[0] < 0.6 else Color(0.35, 0.3, 0.3))
		fl.add_vertex(Vector3(t[0], t[1], t[2]))
	var fm := fl.commit()
	for k in range(5 if lite else 18):
		var p := O.ort("gabel1_wiese") + Vector2(rng.randf_range(-9, 9), rng.randf_range(-13, 13))
		if G.abstand(p.x, p.y) < 1.0:
			continue
		var mt := StandardMaterial3D.new()
		mt.albedo_color = [Color(0.98, 0.93, 0.6), Color(0.45, 0.62, 0.98), Color(0.98, 0.55, 0.16), Color(0.97, 0.96, 0.92)][k % 4]
		mt.vertex_color_use_as_albedo = true
		mt.cull_mode = BaseMaterial3D.CULL_DISABLED
		mt.roughness = 1.0
		var n := Node3D.new()
		w.holder.add_child(n)
		var fg := []
		for sd in [1.0, -1.0]:
			var h := Node3D.new()
			n.add_child(h)
			var mi := MeshInstance3D.new()
			mi.mesh = fm
			mi.material_override = mt
			mi.layers = 1
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.visibility_range_end = 45.0
			mi.scale = Vector3(sd, 1, 1) * 0.055
			h.add_child(mi)
			fg.append(h)
		_falter.append([n, fg[0], fg[1], p, rng.randf() * TAU])


func tick(dt: float, cam: Vector3) -> void:
	"""the butterflies (called by kit_k8_welt._process)"""
	if _falter.is_empty() or cam == Vector3.INF or Vector2(cam.x, cam.z).distance_to(O.ort("gabel1_wiese")) > 65.0:
		return
	_t += dt
	for f in _falter:
		var ph: float = f[4]
		var p: Vector2 = f[3]
		var o := p + Vector2(sin(_t * 0.31 + ph) * 2.4 + sin(_t * 1.1 + ph * 3.0) * 0.6, cos(_t * 0.27 + ph * 2.0) * 2.4 + cos(_t * 0.9 + ph) * 0.6)
		var n: Node3D = f[0]
		var neu := Vector3(o.x, G.boden(o.x, o.y) + 0.85 + 0.35 * sin(_t * 0.8 + ph) + 0.09 * sin(_t * 7.0 + ph), o.y)
		var v := neu - n.position
		if Vector2(v.x, v.z).length() > 0.0005:
			n.rotation.y = atan2(-v.x, -v.z)
		n.position = neu
		var s := 0.25 + 0.95 * absf(sin(_t * 9.0 + ph))
		(f[1] as Node3D).rotation.z = s
		(f[2] as Node3D).rotation.z = -s


func _horst() -> void:
	"""side place 4: the eyrie of the bearded vultures, high up on the edge of the rock: branches, wool, bones"""
	var p := O.ort("nische4")
	var d := (O.ort("horst") - p).normalized()
	var wb: Array = w.wand_bei(p, d)
	if wb.is_empty():
		return
	var g: Dictionary = wb[0]
	var n: int = g["n"]
	var i: int = wb[1]
	var P: PackedVector3Array = g["p"]
	var r := 1
	while r < int(g["rows"]) - 1 and P[r * n + i].y < float(g["fy"][i]) + 5.2:
		r += 1
	var nn: Vector2 = g["nn"][i]
	var o := P[r * n + i] - Vector3(nn.x, 0, nn.y) * 0.35
	var k0 := _knoten("horst", Vector2(o.x, o.z), o.y)
	k0.scale = Vector3.ONE * 1.6
	var sims := _netz(_flachstein(1.9, 1.3, 0.8, 81), Vector3(0, 0.02, 0), stein_mt, 110.0, true, k0)
	sims.rotation.y = atan2(-nn.y, nn.x) + PI * 0.5
	var rng := RandomNumberGenerator.new()
	rng.seed = 40
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in range(60 if lite else 190):
		var a := rng.randf() * TAU
		var rr := rng.randf_range(0.65, 1.15)
		var m0 := Vector3(cos(a) * rr, 0.08 + 0.5 * rng.randf() * (1.0 if rr > 0.8 else 0.5), sin(a) * rr)
		var u := Vector3(-sin(a), rng.randf_range(-0.25, 0.25), cos(a)).rotated(Vector3.UP, rng.randf_range(-0.6, 0.6)).normalized() * rng.randf_range(0.3, 0.7)
		var q := u.cross(Vector3.UP).normalized() * 0.022
		var c := Color(0.46, 0.37, 0.26) * rng.randf_range(0.6, 1.4)
		if k % 21 == 0:
			c = Color(0.86, 0.82, 0.7)                              # a bone
		for e in [[-u - q, 0], [u - q, 0], [-u + q, 0], [-u + q, 0], [u - q, 0], [u + q, 0], [-u + Vector3(0, 0.03, 0), 1], [u + Vector3(0, 0.03, 0), 1], [-u - Vector3(0, 0.03, 0), 1], [-u - Vector3(0, 0.03, 0), 1], [u + Vector3(0, 0.03, 0), 1], [u - Vector3(0, 0.03, 0), 1]]:
			st.set_color(c)
			st.set_normal(Vector3(cos(a) * 0.4, 0.9, sin(a) * 0.4).normalized())
			st.add_vertex(m0 + (e[0] as Vector3))
	_netz(st, Vector3(0, 0.05, 0), farb_mt, 110.0, true, k0)
	var kn := []                                               # bones on the ground below
	var f := p + d * (G.strahl(p, d, 14.0) - 1.4)
	for k in range(6):
		var q := f + Vector2.from_angle(k * 1.9) * (0.4 + 0.2 * k)
		kn.append(q)
	for q in kn:
		var nd := Node3D.new()
		nd.position = Vector3(q.x, G.boden(q.x, q.y) + 0.05, q.y)
		nd.rotation = Vector3(0, q.x * 3.0, 0)
		w.holder.add_child(nd)
		var mi := MeshInstance3D.new()
		var cm := CapsuleMesh.new()
		cm.radius = 0.028
		cm.height = 0.34
		cm.radial_segments = 6
		cm.rings = 2
		mi.mesh = cm
		mi.rotation.x = PI * 0.5
		mi.layers = 1
		mi.visibility_range_end = 40.0
		var mt := StandardMaterial3D.new()
		mt.albedo_color = Color(0.86, 0.82, 0.71)
		mi.material_override = mt
		nd.add_child(mi)


# ---- 5 the scree ----------------------------------------------------------------------------------------------------------------------
func _rutsche() -> void:
	for i in range(1, 6):
		var p := O.ort("rutsch_fels_%d" % i)
		var n := _knoten("rutsch_fels_%d" % i, p)
		var mi := MeshInstance3D.new()
		mi.mesh = Streu.rock_mesh(["block", "round", "slab"][i % 3])
		mi.material_override = fels_l
		mi.layers = 1
		mi.scale = Vector3(1.0, 1.15, 0.9) * (1.35 if i % 3 != 2 else 1.5)
		mi.position.y = -0.35
		mi.rotation.y = i * 1.9
		mi.visibility_range_end = 120.0
		n.add_child(mi)
	var rng := RandomNumberGenerator.new()
	rng.seed = 505
	var kl := []
	var gr := []
	var s0: float = G.s_bei(O.ort("rutsch_oben"))
	var s1: float = G.s_bei(O.ort("rutsch_unten"))
	for k in range(600 if lite else 4200):
		var s := lerpf(s0 + 3.0, s1 + 8.0, rng.randf())
		var p: Vector2 = G.punkt(s, rng.randf_range(-9.0, 9.0)) + Vector2(rng.randf_range(-0.6, 0.6), rng.randf_range(-0.6, 0.6))
		if G.abstand(p.x, p.y) < 0.1:
			continue
		var am := smoothstep(0.0, 3.5, G.pfad_d(p))
		var g := rng.randf_range(0.07, 0.22) + 0.5 * am * pow(rng.randf(), 4.0)
		var xf := Transform3D(Basis.from_euler(Vector3(rng.randf_range(-0.4, 0.4), rng.randf() * TAU, rng.randf_range(-0.4, 0.4))).scaled(Vector3(g, g * 0.75, g)), Vector3(p.x, G.boden(p.x, p.y) - g * 0.1, p.y))
		(gr if g > 0.24 else kl).append(xf)
	var hell: Material = fels_l if lite else Streu.rock_mat(m, Color(0.52, 0.46, 0.36), false)
	w._mm(_stein_netz(0, Vector3(1.0, 0.8, 0.9)), kl, hell, 60.0)
	w._mm(_stein_netz(1, Vector3(1.05, 0.45, 0.85)), gr, hell, 90.0, true)
	# the broken edge: slabs of rock across the valley, tilted, the ground gone behind them
	var x := -8.0
	while x < 8.5:
		var p: Vector2 = G.punkt(s0 + 3.4 + 0.7 * sin(x * 1.7), x)
		if G.abstand(p.x, p.y) > 0.3:
			var mi := _netz(_flachstein(rng.randf_range(0.8, 1.25), rng.randf_range(0.6, 0.9), 0.55, 100 + int(x * 2.0)), Vector3(p.x, G.boden(p.x, p.y) + 0.22, p.y), tafel_mt, 110.0)
			mi.rotation = Vector3(rng.randf_range(-0.16, 0.16), rng.randf() * TAU, rng.randf_range(-0.16, 0.16))
		x += rng.randf_range(1.4, 1.9)
	# trees the last slide took with it
	for e in [[24.0, 5.5, 0.7], [52.0, -5.0, 2.3]]:
		var p: Vector2 = G.punkt(s0 + float(e[0]), e[1])
		if G.abstand(p.x, p.y) > 0.8:
			w.bib.add("stamm", Vector3(p.x, G.boden(p.x, p.y) + 0.1, p.y), e[2], {"l": 5.0, "r": 0.2, "moos": "7a6a52"})


func _salamander() -> void:
	"""side place 5: a dark pool, black and yellow salamanders on the wet stones round it"""
	var b: Array = G.BECKEN[0]
	var c := Vector2(b[0], b[1])
	var y: float = G.boden(c.x, c.y) + float(b[3]) * 0.72
	_teich(c, float(b[2]) + 0.25, y)
	var bl := []
	var bk := []
	var pl := O.ort("nische5")
	for k in range(22):
		var g := TAU * k / 22.0
		var p := c + Vector2.from_angle(g) * (float(b[2]) + 0.5 + 0.2 * sin(k * 2.3))
		if p.distance_to(pl) < 1.6:
			continue
		(bl if k % 3 == 0 else bk).append([Vector3(p.x, G.boden(p.x, p.y) - 0.1, p.y), k * 1.7, 0.42 + 0.12 * (k % 3)])
	w._bloecke(["karst1", "karst3"], [bl, bk], 60.0)
	var zu := (pl - c).normalized()
	for k in range(4):
		var p: Vector2 = c + zu.rotated([-0.55, 0.5, 0.95, -1.1][k]) * (float(b[2]) + [0.15, 0.2, 0.5, 0.45][k])
		var stein := _netz(_flachstein(0.42, 0.3, 0.3, 61 + k), Vector3(p.x, maxf(y, G.boden(p.x, p.y)) + 0.13, p.y), stein_mt, 40.0)
		var n := _knoten("salamander_%d" % (k + 1), p, stein.position.y + 0.012)
		n.rotation.y = k * 2.1 + 0.4
		_netz(_salamander_netz(), Vector3.ZERO, _sal_mt(), 30.0, true, n)
	w._licht_punkt(Vector3(c.x, y + 1.8, c.y), Color(0.72, 0.95, 0.86), 0.9, 5.5)
	m.add_sound(-22.0, w.bt.W(Vector3(c.x, y, c.y)), 1.0e7)


func _sal_mt() -> StandardMaterial3D:
	var mt := StandardMaterial3D.new()
	mt.vertex_color_use_as_albedo = true
	mt.roughness = 0.22
	mt.metallic_specular = 0.6
	mt.cull_mode = BaseMaterial3D.CULL_DISABLED
	return mt


func _salamander_netz() -> SurfaceTool:
	"""0.24 m long, lies along z (head at +z), a bent tail, yellow spots"""
	var P := []
	var C := []
	var prof := [[-0.13, 0.002], [-0.09, 0.006], [-0.04, 0.011], [-0.015, 0.016], [0.02, 0.0185], [0.055, 0.016], [0.07, 0.0115], [0.085, 0.0155], [0.1, 0.0135], [0.112, 0.003]]
	for e in prof:
		var z: float = e[0]
		var r: float = e[1]
		var x := 0.035 * sin(minf(z + 0.02, 0.0) * 24.0)
		var zp := PackedVector3Array()
		var zc := PackedColorArray()
		for i in range(10):
			var g := TAU * i / 10.0
			zp.append(Vector3(x + cos(g) * r * 1.15, 0.018 + sin(g) * r * 0.8, z))
			var fl: float = w._nz2.get_noise_2d(z * 160.0 + 7.0, cos(g) * 2.2)
			zc.append(Color(0.95, 0.72, 0.05) if sin(g) > 0.15 and fl > 0.08 else Color(0.02, 0.02, 0.022))
		P.append(zp)
		C.append(zc)
	var st := _gitter(P, C, true)
	var v0 := prof.size() * 10
	for e in [[0.055, 1], [0.055, -1], [-0.012, 1], [-0.012, -1]]:
		var a := Vector3(0.014 * e[1], 0.018, e[0])
		var b := Vector3(0.045 * e[1], 0.002, e[0] + 0.012)
		for x in [a + Vector3(0, 0, 0.005), a - Vector3(0, 0, 0.005), b, a + Vector3(0, 0.006, 0)]:
			st.set_normal(Vector3.UP)
			st.set_color(Color(0.02, 0.02, 0.022))
			st.add_vertex(x)
		for x in [0, 1, 2, 0, 2, 3, 3, 2, 1]:
			st.add_index(v0 + x)
		v0 += 4
	return st


# ---- 7 the three signs and the gate ------------------------------------------------------------------------------------------------------
func _ritzzeichen() -> void:
	_schild("ritz_1", "ritz_1", "kreis", 1.7, 2.1, 1.7)
	_schild("ritz_2", "ritz_2", "punkte", 1.6, 1.9, 1.3)
	_schild("ritz_3", "ritz_3", "strich", 1.7, 2.2, 1.7)


func _tor() -> void:
	var z := O.ort("ritz_tor")
	var k: int = G.naechst(z)
	var hin: Vector2 = (G.pts[k + 3] - G.pts[k - 3]).normalized()
	var q := Vector2(-hin.y, hin.x)
	var y: float = G.boden(z.x, z.y)
	var dreh := atan2(-hin.x, -hin.y)                          # +z looks at who comes
	# the gate: a slab with the whole sign; two pillars and a lintel before it
	var tor := _knoten("ritz_tor", z + hin * 0.4)
	tor.rotation.y = dreh
	var t := _netz(_tafel(4.9, 3.1, 0.5, 71), Vector3.ZERO, tafel_mt, 120.0, true, tor)
	_ritz(t, "zeichen", Vector3(0, 1.5, 0.272), 2.3)
	for sd in [-1.0, 1.0]:
		var p: Vector2 = z - hin * 0.35 + q * 2.15 * sd
		var mi := _netz(_stehstein(3.3, 0.55, 72 + int(sd)), Vector3(p.x, minf(y, G.boden(p.x, p.y)), p.y), stein_mt, 130.0)
		mi.rotation.y = dreh
	var c := z - hin * 0.35
	var ob := _netz(_flachstein(3.2, 0.62, 0.62, 74), Vector3(c.x, y + 3.75, c.y), stein_mt, 130.0)
	ob.rotation.y = dreh
	# the three stones to turn, each on a round foot
	var O1 := O.ort("drehstein_1")
	var O3 := O.ort("drehstein_3")
	var reihe := (O3 - O1).normalized()                        # left to right for who looks at them
	var vor := Vector2(-reihe.y, reihe.x)                      # towards the figure
	if G.abstand(O1.x + vor.x * 2.5, O1.y + vor.y * 2.5) < G.abstand(O1.x - vor.x * 2.5, O1.y - vor.y * 2.5):
		vor = -vor
	for i in range(1, 4):
		var p := O.ort("drehstein_%d" % i)
		_netz(_flachstein(0.62, 0.62, 0.4, 75 + i), Vector3(p.x, G.boden(p.x, p.y) + 0.16, p.y), stein_mt, 70.0)
		var n := _knoten("drehstein_%d" % i, p, G.boden(p.x, p.y) + 0.17)
		n.rotation.y = atan2(vor.x, vor.y)
		_netz(_dreiseit(0.5, 1.35, i), Vector3.ZERO, tafel_mt, 80.0, true, n)
		for s in range(3):
			var g := -TAU / 3.0 * s
			_ritz(n, ["kreis", "punkte", "strich"][s], Vector3(sin(g) * 0.268, 0.92, cos(g) * 0.268), 0.52, Vector3(0, g, 0))
		m.add_obstacle(w.bt.W(n.position), 0.5)
		m.set_obstacle_height(1.5)


func _dreiseit(r: float, h: float, saat: int) -> SurfaceTool:
	"""a stone with three flat sides (one looks to +z), blunt corners, a dull top"""
	var P := []
	var C := []
	var ri := r * 0.5
	for e in [[1.04, 0.0], [1.0, 0.12], [0.985, h * 0.5], [0.97, h * 0.88], [0.86, h * 0.98], [0.5, h * 1.04], [0.02, h * 1.05]]:
		var zp := PackedVector3Array()
		var zc := PackedColorArray()
		for i in range(24):
			var g := TAU * i / 24.0                                # angle from +z
			var a := fposmod(g + TAU / 6.0, TAU / 3.0) - TAU / 6.0   # from the middle of its side
			var rr: float = minf(ri / cos(a), r * 0.86) * float(e[0]) * (1.0 + 0.02 * w._nz2.get_noise_2d(i * 3.0, saat * 9.0 + float(e[1]) * 5.0))
			zp.append(Vector3(sin(g) * rr, e[1], cos(g) * rr))
			zc.append(Color(0.95 if e[1] > 0.05 else 0.6, 0.12 if e[1] < h * 0.9 else 0.5, 0.0))
		P.append(zp)
		C.append(zc)
	return _gitter(P, C, true)


# ---- 8 the wall with the holds ------------------------------------------------------------------------------------------------------------
func _griffe() -> void:
	var y0: float = O.boden("griffe_unten")
	var griff_mt: Material                                     # paler, warmer than the wall: one sees the way up
	if lite:
		griff_mt = StandardMaterial3D.new()
		(griff_mt as StandardMaterial3D).albedo_color = Color(0.62, 0.48, 0.3)
	else:
		griff_mt = tafel_mt.duplicate()
		(griff_mt as ShaderMaterial).set_shader_parameter("tint", Vector3(0.95, 0.72, 0.44))
		(griff_mt as ShaderMaterial).set_shader_parameter("moos_k", 0.0)
		m.ground_mats.append(griff_mt)
	for i in range(1, 10):
		var g: Vector3 = O.griff(i)
		var n := _knoten("griff_%d" % i, Vector2(g.x, g.z), g.y)
		var P := []
		var C := []
		for e in [[0.3, 0.1], [0.1, 0.2], [-0.08, 0.2], [-0.2, 0.17], [-0.3, 0.11], [-0.33, 0.01]]:   # out of the wall (−x)
			var zp := PackedVector3Array()
			var zc := PackedColorArray()
			for k in range(9):
				var a := TAU * k / 9.0
				var u: float = 1.0 + 0.3 * w._nz2.get_noise_3d(cos(a) * 4.0 + i * 13.0, sin(a) * 4.0, float(e[0]) * 9.0)
				zp.append(Vector3(e[0], sin(a) * float(e[1]) * u * 0.8 - 0.05, cos(a) * float(e[1]) * u * 1.6))
				zc.append(Color(1.75, 0.0, 0.0))
			P.append(zp)
			C.append(zc)
		_netz(_gitter(P, C, true), Vector3.ZERO, griff_mt, 90.0, true, n)
	for k in range(2):
		var g: Vector3 = O.griff([3, 6][k])
		var y := y0 + float(O.GRIFF_ABSATZ[k])
		var x: float = O.wand_x(float(O.GRIFF_ABSATZ[k]))
		var n := _knoten("griff_absatz_%d" % (k + 1), Vector2(x, g.z), y)
		_netz(_flachstein(0.72, 1.15, 0.5, 85 + k), Vector3(0.05, 0.0, 0), stein_mt, 110.0, true, n)


# ---- side place 7 ----------------------------------------------------------------------------------------------------------------------------
func _regenbogen() -> void:
	"""a pool under the fall and the bow in its spray"""
	var b: Array = G.BECKEN[1]
	var c := Vector2(b[0], b[1])
	_teich(c, float(b[2]) + 0.4, G.boden(c.x, c.y) + float(b[3]) * 0.72)
	var p := O.ort("nische7")
	var d := (c - p).normalized()
	var q := Vector2(-d.y, d.x)
	var m0 := c + d * 0.2
	var y: float = G.boden(p.x, p.y) - 0.4
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var F := [Color(0.0, 0.0, 0.0), Color(0.42, 0.10, 0.55), Color(0.12, 0.22, 0.8), Color(0.08, 0.62, 0.45), Color(0.45, 0.75, 0.12), Color(0.95, 0.80, 0.1), Color(1.0, 0.42, 0.06), Color(0.9, 0.08, 0.06), Color(0.0, 0.0, 0.0)]
	var n := 40
	for i in range(n):
		for k in range(F.size() - 1):
			for t in [[0, 0], [1, 0], [0, 1], [0, 1], [1, 0], [1, 1]]:
				var a: float = PI * (0.04 + 0.92 * (i + t[0]) / n)
				var r: float = 3.3 + 0.62 * (k + t[1]) / (F.size() - 1)
				var o := m0 + q * cos(a) * r
				st.set_color((F[k + t[1]] as Color) * (0.8 * smoothstep(0.0, 0.5, sin(a))))
				st.add_vertex(Vector3(o.x, y + sin(a) * r, o.y))
	var mt := StandardMaterial3D.new()
	mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mt.vertex_color_use_as_albedo = true
	mt.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mt.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	mt.cull_mode = BaseMaterial3D.CULL_DISABLED
	mt.disable_fog = true
	var mi := _netz(st, Vector3.ZERO, mt, 60.0, false)
	mi.layers = 1
	w.teile["regenbogen"] = mi


# ---- 9 the rock bridge ------------------------------------------------------------------------------------------------------------------------
func _bruecke() -> void:
	var a := O.ort("bruecke_a")
	var b := O.ort("bruecke_b")
	var d := (b - a).normalized()
	var N: int = O.BRUECKE["n"]
	var l := a.distance_to(b)
	var breit: float = O.BRUECKE["breit"]
	var na := 18 if not lite else 10
	var br_mt: Material = stein_mt.duplicate()                # bare, broken rock, moss only in its hollows
	(br_mt as ShaderMaterial).set_shader_parameter("moos_k", 0.3)
	(br_mt as ShaderMaterial).set_shader_parameter("tint", Vector3(0.56, 0.47, 0.35))
	m.ground_mats.append(br_mt)
	var ring := func(t: float, mitte: Vector3) -> Array:
		# the outline at t (0 … 1 of the whole bridge), relative to the middle of the segment
		var v := a.lerp(b, t)
		var yo: float = lerpf(O.boden("bruecke_a"), O.boden("bruecke_b"), t) + 0.7 * sin(PI * t)
		var dick := 1.25 + 5.0 * pow(absf(t - 0.5) * 2.0, 2.2)
		var halb: float = breit * 0.5 * (1.0 + 0.45 * pow(absf(t - 0.5) * 2.0, 3.0)) * (1.0 + 0.3 * w._nz.get_noise_1d(t * 160.0) + 0.22 * w._zell.get_noise_1d(t * 60.0))
		var zp := PackedVector3Array()
		var zc := PackedColorArray()
		for i in range(na):
			var g := TAU * i / na
			var c := cos(g)
			var s := sin(g)
			var ecke := 1.0 / pow(pow(absf(c), 3.0) + pow(absf(s), 3.0), 1.0 / 3.0)
			var x := c * ecke * halb
			var y := 0.0
			if s > 0.0:
				y = -0.28 * (1.0 - minf(1.0, s * ecke * 1.12))     # nearly flat in the middle
			else:
				y = -0.28 + s * ecke * dick
				x *= 1.0 - 0.3 * minf(1.0, -s)
			var n3 := Vector3(x + 40.0, y * 1.3, t * l)
			var rau: float = 0.4 * w._zell.get_noise_3dv(n3 * 1.2) + 0.25 * w._nz2.get_noise_3dv(n3)
			if s <= 0.05:
				x += rau * signf(c)
				y += rau * 0.8 * minf(1.0, -s * 3.0)
			else:
				var rand := smoothstep(0.55, 1.0, absf(x) / halb)
				y += (0.05 + 0.3 * rand) * w._nz2.get_noise_3dv(n3) + 0.22 * rand * rau
				x += rau * 0.7 * rand * signf(c)
			zp.append(Vector3(x, yo - mitte.y + y, (t - 0.5) * l - mitte.z))
			var riss := smoothstep(0.0, 0.09, absf(fposmod(t * N + 0.5 + 0.13 * w._nz2.get_noise_1d(x * 3.0), 1.0) - 0.5))      # cracks where the pieces meet
			zc.append(Color((1.15 if s > -0.1 else 0.72) * lerpf(0.25, 1.0, riss), 0.15 + 0.5 * maxf(0.0, w._nz.get_noise_3dv(n3 * 1.4)) if s > 0.3 else 0.1, 0.0))
		return [zp, zc]
	for i in range(1, N + 1):
		var o: Vector3 = O.bruecke(i)
		var n := _knoten("bruecke_%d" % i, Vector2(o.x, o.z), o.y)
		n.rotation.y = atan2(d.x, d.y)
		var t0 := float(i - 1) / N
		var t1 := float(i) / N
		var mitte := Vector3(0, o.y, ((t0 + t1) * 0.5 - 0.5) * l)
		var P := []
		var C := []
		var rr := 7 if not lite else 3
		for k in range(rr + 1):
			var e: Array = ring.call(lerpf(t0, t1, float(k) / rr), mitte)
			P.append(e[0])
			C.append(e[1])
		for ende in [0, -1]:                                      # closed at both ends: rough, fresh rock
			var E: PackedVector3Array = P[ende]
			var c := Vector3.ZERO
			for v in E:
				c += v / E.size()
			var zp := PackedVector3Array()
			var zc := PackedColorArray()
			for v in E:
				zp.append(c)
				zc.append(Color(0.9, 0.0, 0.0))
			if ende == 0:
				P.push_front(zp)
				C.push_front(zc)
			else:
				P.append(zp)
				C.append(zc)
		_netz(_gitter(P, C, true), Vector3.ZERO, br_mt, 170.0, true, n)
		if not lite and i > 1 and i < N:                          # a little grass that falls with its piece
			_gras(n, i, breit)
	# falls in the walls of the gorge, mist over its ground
	var S: Array = G.SCHLUCHTEN[1]
	var mi := Vector2(S[0], S[1])
	var q := Vector2(-d.y, d.x)
	for e in [[27.0, 1.0, 3.4], [-24.0, -1.0, 2.6], [36.0, -1.0, 1.8]]:
		var p := mi + q * float(e[0])
		var r: Vector2 = d * float(e[1])
		var kante := p + r * (G.strahl(p, r, 30.0) + 0.5)
		var oben: float = G.boden(kante.x, kante.y) + G.tiefe(kante) + 0.4
		_wasserfall(kante, r, oben, G.boden(p.x, p.y) + 0.3, e[2])
	if not lite and Natur.stufe(m) > 0:
		for x in [-26.0, 0.0, 26.0]:
			var p: Vector2 = mi + q * x
			var gi := Natur.gischt(16, Vector3(9.0, 0.8, 5.0), 5.0)
			gi.gravity = Vector3(0.1, 0.03, 0.0)
			gi.initial_velocity_max = 0.4
			gi.position = Vector3(p.x, G.boden(p.x, p.y) + 5.0, p.y)
			gi.visibility_range_end = 150.0
			w.holder.add_child(gi)
	m.add_sound(-6.0, w.bt.W(Vector3(mi.x, G.boden(mi.x, mi.y) + 6.0, mi.y)), 1.0e7)


func _gras(n: Node3D, saat: int, breit: float) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 900 + saat
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in range(16):
		var sd := -1.0 if rng.randf() < 0.5 else 1.0
		var x := sd * breit * rng.randf_range(0.33, 0.46)
		var o := Vector3(x, -0.05, rng.randf_range(-1.1, 1.1))
		for _j in range(3):
			var h := rng.randf_range(0.1, 0.24)
			var v := Vector3(rng.randf_range(-0.08, 0.08) + sd * 0.05, h, rng.randf_range(-0.08, 0.08))
			var c := Color(0.2, 0.3, 0.07).lerp(Color(0.42, 0.45, 0.13), rng.randf())
			for e in [Vector3(-0.014, 0, 0), Vector3(0.014, 0, 0.008), v]:
				st.set_normal(Vector3.UP)
				st.set_color(c)
				st.add_vertex(o + e)
	_netz(st, Vector3.ZERO, farb_mt, 40.0, false, n)


# ---- 10 the ancient cave ------------------------------------------------------------------------------------------------------------------------
func _hoehle() -> void:
	_zapfen(3, 8 if lite else 26, 1.2, 1010)
	var c := Vector2(-728.0, -832.0)
	var y: float = G.boden(c.x, c.y)
	# the sign, big, on the left; the herds on both sides of it; the map right in front of who comes in
	for e in [["hoehle_zeichen", "leute", 5.6, 4.7, 4.3, OCKER.darkened(0.35), 21], ["wandkarte", "karte", 6.0, 4.7, 4.3, OCKER, 22]]:
		var p := O.ort(e[0])
		var d := (p - c).normalized()
		var l: float = minf(G.strahl(p, d, 12.0) - 0.9, 3.0)
		var n := _knoten(e[0], p + d * l)
		n.rotation.y = atan2(-d.x, -d.y)
		var t := _netz(_tafel(e[2], e[3], 0.8, e[6]), Vector3.ZERO, tafel_mt, 80.0, true, n)
		t.rotation.x = -0.08
		_ritz(t, e[1], Vector3(0, float(e[3]) * 0.52, 0.425), e[4], Vector3.ZERO, e[5])
		var lp := p + d * (l - 2.2)
		w._licht_punkt(Vector3(lp.x, y + 2.7, lp.y), Color(1.0, 0.84, 0.58), 5.0, 8.5)
	for e in [[-0.35, "herde", 4.2, 2.9, OCKER, 23], [2.35, "herde2", 3.4, 2.7, RUSS, 24]]:
		var d := (O.ort("wandkarte") - c).normalized().rotated(float(e[0]) + (0.95 if e[1] == "herde" else 0.0) * 1.35)
		var l: float = G.strahl(c, d, 16.0) - 0.9
		var n := _knoten(e[1], c + d * l)
		n.rotation.y = atan2(-d.x, -d.y)
		var t := _netz(_tafel(e[2], e[3], 0.7, e[5]), Vector3.ZERO, tafel_mt, 80.0, true, n)
		t.rotation.x = -0.08
		_ritz(t, e[1], Vector3(0, float(e[3]) * 0.5, 0.375), float(e[3]) * 0.92, Vector3.ZERO, e[4])
	# the sun itself does not fall through the hole (its hard-edged patch looked like a mistake): the soft light below does
	var dk := BoxMesh.new()
	dk.size = Vector3(11.0, 0.3, 11.0)
	var di := MeshInstance3D.new()
	di.mesh = dk
	di.position = Vector3(G.LICHTLOCH[0], G.boden(G.LICHTLOCH[0], G.LICHTLOCH[1]) + 13.0, G.LICHTLOCH[1])
	di.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	w.holder.add_child(di)
	# light from above: a warm shaft of dust, a bright place on the ground, a little garden in it
	var L: Array = G.LICHTLOCH
	var o := Vector2(L[0], L[1])
	var gy: float = G.boden(o.x, o.y)
	var sp := SpotLight3D.new()
	sp.position = Vector3(o.x + 1.0, gy + 13.5, o.y + 1.2)
	sp.light_color = Color(1.0, 0.88, 0.62)
	sp.light_energy = 26.0
	sp.spot_range = 20.0
	sp.spot_angle = 15.0
	sp.spot_attenuation = 0.6
	sp.shadow_enabled = false
	sp.distance_fade_enabled = true
	sp.distance_fade_begin = 55.0
	sp.distance_fade_length = 15.0
	w.holder.add_child(sp)
	sp.rotation = Vector3(-PI * 0.5 + 0.08, 0.0, 0.0)
	w._licht_punkt(Vector3(o.x, gy + 1.6, o.y), Color(1.0, 0.86, 0.62), 3.4, 13.0)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for lage in range(3):
		var f := 1.0 - 0.26 * lage
		for i in range(24):
			for t in [[0, 0], [1, 0], [0, 1], [0, 1], [1, 0], [1, 1]]:
				var a: float = TAU * (i + t[0]) / 24.0
				var r: float = lerpf(2.7, 1.7, t[1]) * f
				st.set_color(Color(1.0, 0.86, 0.6) * lerpf(0.0, 0.05, t[1]))
				st.add_vertex(Vector3(o.x + cos(a) * r + 0.8 * t[1], gy + 0.05 + 11.5 * t[1], o.y + sin(a) * r + 0.9 * t[1]))
	var mt := StandardMaterial3D.new()
	mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mt.vertex_color_use_as_albedo = true
	mt.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mt.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	mt.cull_mode = BaseMaterial3D.CULL_DISABLED
	mt.disable_fog = true
	_netz(st, Vector3.ZERO, mt, 60.0, false).layers = 1
	# where they sat: a hearth, flat stones round it
	var fe := c + Vector2(3.4, 4.2)
	w.bib.add("feuerring", Vector3(fe.x, G.boden(fe.x, fe.y) + 0.02, fe.y), 0.0)
	for k in range(5):
		var s := fe + Vector2.from_angle(0.6 + k * 1.15) * 1.9
		if G.abstand(s.x, s.y) > 0.5 and s.distance_to(O.ort("wandkarte")) > 1.6 and s.distance_to(O.ort("hoehle_zeichen")) > 1.6:
			_netz(_flachstein(0.5, 0.4, 0.5, 90 + k), Vector3(s.x, G.boden(s.x, s.y) + 0.36, s.y), stein_mt, 50.0)
