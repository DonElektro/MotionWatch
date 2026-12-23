extends RefCounted
## Grafik «Campingplatz» (Besitzer 22.12.2026): Baukasten für Dinge aus EINEM Netz (scripts/camping_schoen.gd). Alle Teile eines
## Dings landen in wenigen Oberflächen (glatt, matt, metall), die Farbe steht in den Ecken: ein Wohnwagen braucht so 3 statt
## rund 25 Zeichenaufrufe. fein = 1: runde Kanten und viele Ecken (ab «mittel»), 0: schlicht (Lite, «einfach»).

var fein := 1
var _f := {}                         # Oberfläche -> [Ecken, Normalen, Farben]
static var _mats := {}


func _init(fein_ := 1) -> void:
	fein = fein_


func seg(viel: int, wenig: int) -> int:
	return viel if fein > 0 else wenig


static func material(art: String) -> StandardMaterial3D:
	if _mats.has(art) and is_instance_valid(_mats[art]):
		return _mats[art]
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	m.vertex_color_is_srgb = true
	var p: Array = {"glatt": [0.28, 0.0, 0.5], "matt": [0.85, 0.0, 0.35], "metall": [0.35, 0.55, 0.5]}.get(art, [0.8, 0.0, 0.4])
	m.roughness = p[0]
	m.metallic = p[1]
	m.metallic_specular = p[2]
	_mats[art] = m
	return m


func dreieck(o: String, a: Vector3, b: Vector3, c: Vector3, na: Vector3, nb: Vector3, nc: Vector3, col: Color) -> void:
	if not _f.has(o):
		_f[o] = [PackedVector3Array(), PackedVector3Array(), PackedColorArray()]
	var x: Array = _f[o]
	if (b - a).cross(c - a).dot(na + nb + nc) > 0.0:           # Godot: Vorderseite im Uhrzeigersinn
		var t := b
		b = c
		c = t
		var tn := nb
		nb = nc
		nc = tn
	x[0].append_array([a, b, c])
	x[1].append_array([na, nb, nc])
	x[2].append_array([col, col, col])


func viereck(o: String, a: Vector3, b: Vector3, c: Vector3, d: Vector3, n: Vector3, col: Color) -> void:
	dreieck(o, a, b, c, n, n, n, col)
	dreieck(o, a, c, d, n, n, n, col)


func kiste(o: String, mitte: Vector3, g: Vector3, col: Color, b := Basis()) -> void:
	var h := g * 0.5
	for ax in range(3):
		for s in [-1.0, 1.0]:
			var n := Vector3.ZERO
			n[ax] = s
			var u := Vector3.ZERO
			u[(ax + 1) % 3] = h[(ax + 1) % 3]
			var v := Vector3.ZERO
			v[(ax + 2) % 3] = h[(ax + 2) % 3]
			var c := n * h[ax]
			viereck(o, mitte + b * (c - u - v), mitte + b * (c + u - v), mitte + b * (c + u + v), mitte + b * (c - u + v), b * n, col)


func stab(o: String, a: Vector3, b: Vector3, ra: float, col: Color, rb := -1.0, n_seg := 0, deckel := true) -> void:
	"""ein runder Stab von a nach b"""
	if rb < 0.0:
		rb = ra
	var n := n_seg if n_seg > 0 else seg(10, 5)
	var d := (b - a).normalized()
	var u := d.cross(Vector3.UP if absf(d.y) < 0.9 else Vector3.RIGHT).normalized()
	var w := d.cross(u)
	for i in range(n):
		var q0 := u * cos(TAU * i / n) + w * sin(TAU * i / n)
		var q1 := u * cos(TAU * (i + 1) / n) + w * sin(TAU * (i + 1) / n)
		dreieck(o, a + q0 * ra, a + q1 * ra, b + q1 * rb, q0, q1, q1, col)
		if rb > 0.0:
			dreieck(o, a + q0 * ra, b + q1 * rb, b + q0 * rb, q0, q1, q0, col)
		if deckel:
			dreieck(o, a, a + q0 * ra, a + q1 * ra, -d, -d, -d, col)
			if rb > 0.0:
				dreieck(o, b, b + q0 * rb, b + q1 * rb, d, d, d, col)


func rohr(o: String, punkte: Array, r: float, col: Color, n_seg := 0) -> void:
	"""mehrere Stäbe hintereinander (Lenker, Henkel)"""
	for i in range(punkte.size() - 1):
		stab(o, punkte[i], punkte[i + 1], r, col, r, n_seg)


func reif(o: String, mitte: Vector3, achse: Vector3, r: float, dick: float, col: Color, breit := 1.0) -> void:
	"""ein Ring (Reifen, Felge) um die Achse; dick = halbe Dicke"""
	var u := achse.cross(Vector3.UP if absf(achse.y) < 0.9 else Vector3.RIGHT).normalized()
	var w := achse.cross(u)
	var n := seg(28, 14)
	var k := seg(8, 4)
	for i in range(n):
		var e0 := u * cos(TAU * i / n) + w * sin(TAU * i / n)
		var e1 := u * cos(TAU * (i + 1) / n) + w * sin(TAU * (i + 1) / n)
		for j in range(k):
			var a0 := TAU * j / k
			var a1 := TAU * (j + 1) / k
			var n00 := e0 * cos(a0) + achse * sin(a0)
			var n01 := e0 * cos(a1) + achse * sin(a1)
			var n10 := e1 * cos(a0) + achse * sin(a0)
			var n11 := e1 * cos(a1) + achse * sin(a1)
			var p00 := mitte + e0 * (r + dick * cos(a0)) + achse * dick * breit * sin(a0)
			var p01 := mitte + e0 * (r + dick * cos(a1)) + achse * dick * breit * sin(a1)
			var p10 := mitte + e1 * (r + dick * cos(a0)) + achse * dick * breit * sin(a0)
			var p11 := mitte + e1 * (r + dick * cos(a1)) + achse * dick * breit * sin(a1)
			dreieck(o, p00, p10, p11, n00, n10, n11, col)
			dreieck(o, p00, p11, p01, n00, n11, n01, col)


func schale(o: String, mitte: Vector3, r: float, hoch: float, v0: float, v1: float, col: Color) -> void:
	"""ein Stück Kugel (v0 … v1 = -90° … 90° als -1 … 1), in der Höhe auf hoch gestaucht"""
	var n := seg(20, 10)
	var k := seg(7, 4)
	for j in range(k):
		var a0 := lerpf(v0, v1, float(j) / k) * PI / 2.0
		var a1 := lerpf(v0, v1, float(j + 1) / k) * PI / 2.0
		for i in range(n):
			var p := []
			var q := []
			for e in [[i, a0], [i + 1, a0], [i + 1, a1], [i, a1]]:
				var d := Vector3(cos(TAU * e[0] / n) * cos(e[1]), sin(e[1]), sin(TAU * e[0] / n) * cos(e[1]))
				p.append(mitte + Vector3(d.x * r, d.y * hoch, d.z * r))
				q.append(Vector3(d.x / r, d.y / hoch, d.z / r).normalized())
			dreieck(o, p[0], p[1], p[2], q[0], q[1], q[2], col)
			dreieck(o, p[0], p[2], p[3], q[0], q[2], q[3], col)


static func rund_eck(x0: float, y0: float, x1: float, y1: float, r: Array, n: int) -> PackedVector2Array:
	"""Rechteck mit runden Ecken; r = Radius unten links, unten rechts, oben rechts, oben links; n Stücke pro Ecke"""
	var out := PackedVector2Array()
	var ecken := [[Vector2(x0, y0), Vector2(1, 1), PI], [Vector2(x1, y0), Vector2(-1, 1), 1.5 * PI],
			[Vector2(x1, y1), Vector2(-1, -1), 0.0], [Vector2(x0, y1), Vector2(1, -1), 0.5 * PI]]
	for i in range(4):
		var rr := float(r[i])
		var c: Vector2 = ecken[i][0] + ecken[i][1] * rr
		for k in range(n + 1):
			var a: float = ecken[i][2] + 0.5 * PI * k / n
			out.append(c + Vector2(cos(a), sin(a)) * rr)
	return out


func platte(o: String, prof: PackedVector2Array, z0: float, z1: float, fase: float, col: Color, t := Transform3D(), nur_vorn := false) -> void:
	"""ein Umriss (gewölbt, in x / y, gegen den Uhrzeigersinn) von z0 bis z1, Kanten vorn und hinten um «fase» gerundet"""
	var n := prof.size()
	var ns := PackedVector2Array()
	for i in range(n):
		var d := (prof[(i + 1) % n] - prof[(i - 1 + n) % n]).normalized()
		ns.append(Vector2(d.y, -d.x))
	var ringe := []                                              # [z, Einzug, Anteil der Normalen nach aussen, nach z]
	var st := seg(3, 1) if fase > 0.0 else 0
	for k in range(st + 1):
		var a := 0.5 * PI * k / maxi(1, st)
		if fase > 0.0:
			ringe.append([z0 + fase * (1.0 - sin(a)), fase * (1.0 - cos(a)), cos(a), -sin(a)])
	ringe.reverse()
	if fase <= 0.0:
		ringe = [[z0, 0.0, 1.0, 0.0], [z1, 0.0, 1.0, 0.0]]
	else:
		for k in range(st + 1):
			var a := 0.5 * PI * k / maxi(1, st)
			ringe.append([z1 - fase * (1.0 - sin(a)), fase * (1.0 - cos(a)), cos(a), sin(a)])
	for j in range(ringe.size() - 1):
		var ra: Array = ringe[j]
		var rb: Array = ringe[j + 1]
		if absf(ra[0] - rb[0]) < 1e-6 and absf(ra[1] - rb[1]) < 1e-6:
			continue
		for i in range(n):
			var i2 := (i + 1) % n
			if prof[i].distance_to(prof[i2]) < 1e-5:
				continue
			var p := []
			var q := []
			for e in [[i, ra], [i2, ra], [i2, rb], [i, rb]]:
				var v: Vector2 = prof[e[0]] - ns[e[0]] * float(e[1][1])
				p.append(t * Vector3(v.x, v.y, e[1][0]))
				q.append((t.basis * Vector3(ns[e[0]].x * e[1][2], ns[e[0]].y * e[1][2], e[1][3])).normalized())
			dreieck(o, p[0], p[1], p[2], q[0], q[1], q[2], col)
			dreieck(o, p[0], p[2], p[3], q[0], q[2], q[3], col)
	for s in ([1] if nur_vorn else [0, 1]):                       # die Deckel
		var z := z1 if s == 1 else z0
		var nn := (t.basis * Vector3(0, 0, 1.0 if s == 1 else -1.0)).normalized()
		for i in range(1, n - 1):
			var a := prof[0] - ns[0] * fase
			var b := prof[i] - ns[i] * fase
			var c := prof[i + 1] - ns[i + 1] * fase
			if absf((b - a).cross(c - a)) > 1e-9:
				dreieck(o, t * Vector3(a.x, a.y, z), t * Vector3(b.x, b.y, z), t * Vector3(c.x, c.y, z), nn, nn, nn, col)


func fertig(eltern: Node3D, name_ := "schoen") -> MeshInstance3D:
	"""das Netz als EIN Knoten (nur sichtbares Bild, Ebene 1; der Wärme-Zwilling bleibt der alte)"""
	var am := ArrayMesh.new()
	for o in _f:
		var arr := []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = _f[o][0]
		arr[Mesh.ARRAY_NORMAL] = _f[o][1]
		arr[Mesh.ARRAY_COLOR] = _f[o][2]
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		am.surface_set_material(am.get_surface_count() - 1, material(o))
	var mi := MeshInstance3D.new()
	mi.name = name_
	mi.mesh = am
	mi.layers = 1
	eltern.add_child(mi)
	return mi
