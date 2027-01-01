extends RefCounted
## Fahrzeuge (Nr. haeuser-3, Punkt 4): Baukasten für runde Fahrzeugteile aus EINEM Netz (dazu eines für die Scheiben), wie haeuser_netz.gd.
## Masse in Metern, vorn = -z, rechts = +x, Boden = y 0 (wie actor.gd und scenes.gd static_car). stufe: 2 nah, 1 mittel, 0 leicht.
## Stoffe stehen in den Ecken (shaders/auto.gdshader). Die Normalen zeigen nach aussen, die Drehrichtung richtet sich danach.
## Form: schlauch() Querschnitte entlang einer Linie, dreh() Drehteile, polster() runde Quader, platte() Umriss mit Dicke, gitter() freie Fläche.

const SCHATTIERER = preload("res://shaders/auto.gdshader")
## Stoff: [Rauheit, Metall, Art im Schattierer]
const STOFF := {"lack": [0.22, 0.42, 1.0], "matt": [0.7, 0.0, 0.0], "gummi": [0.88, 0.0, 0.0], "chrom": [0.16, 0.85, 0.0], "alu": [0.34, 0.6, 0.0],
		"glanz": [0.1, 0.0, 0.0], "innen": [0.9, 0.0, 2.0], "leder": [0.55, 0.0, 2.0]}

var stufe := 2
var _v := PackedVector3Array()
var _n := PackedVector3Array()
var _u := PackedVector2Array()
var _w := PackedVector2Array()
var _c := PackedColorArray()
var _gv := PackedVector3Array()                # Scheiben
var _gn := PackedVector3Array()
const LACK := Color(1, 0, 1)                    # steht für die Lackfarbe (auch abgedunkelt): der Schattierer färbt, das Netz gilt für alle Farben
static var _stoffe := {}                         # Lackfarbe -> Material
static var _glas: StandardMaterial3D
static var _aussen: Shader


func _init(stufe_ := 2) -> void:
	stufe = stufe_


static func material(farbe := Color(0.6, 0.1, 0.1), innen := true) -> ShaderMaterial:
	"""innen = auch die Rückseiten zeichnen (offene Türen der fahrenden Wagen); parkiert und fern braucht es sie nicht"""
	var k := farbe.to_html(false) + ("" if innen else "|aussen")
	if not _stoffe.has(k):
		var m := ShaderMaterial.new()
		if not innen and _aussen == null:
			_aussen = Shader.new()
			_aussen.code = SCHATTIERER.code.replace("cull_disabled", "cull_back")
		m.shader = SCHATTIERER if innen else _aussen
		m.set_shader_parameter("lack", farbe)
		_stoffe[k] = m
	return _stoffe[k]


static func nass(w: float) -> void:
	for m: ShaderMaterial in _stoffe.values():
		m.set_shader_parameter("nass", w)


static func glas() -> StandardMaterial3D:
	if _glas == null:
		_glas = StandardMaterial3D.new()
		_glas.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		_glas.albedo_color = Color(0.16, 0.21, 0.23, 0.3)
		_glas.roughness = 0.04
		_glas.metallic_specular = 0.9
		_glas.cull_mode = BaseMaterial3D.CULL_DISABLED
	return _glas


func seg(viel: int, mittel: int, wenig: int) -> int:
	return [wenig, mittel, viel][stufe]


# ---- Grundformen --------------------------------------------------------------------------------------------------------
func dreieck(st: String, a: Vector3, b: Vector3, c: Vector3, na: Vector3, nb: Vector3, nc: Vector3, ca: Color, cb: Color, cc: Color) -> void:
	var k := (b - a).cross(c - a)
	if k.length_squared() < 1e-14:
		return
	var dreh_um := k.dot(na + nb + nc) > 0.0             # Godot: Vorderseite im Uhrzeigersinn
	if st == "glas":
		_gv.append_array([a, c, b] if dreh_um else [a, b, c])
		_gn.append_array([na, nc, nb] if dreh_um else [na, nb, nc])
		return
	_v.append_array([a, c, b] if dreh_um else [a, b, c])
	_n.append_array([na, nc, nb] if dreh_um else [na, nb, nc])
	_c.append_array([ca, cc, cb] if dreh_um else [ca, cb, cc])
	var s: Array = STOFF[st]
	var u := Vector2(s[0], s[1])
	_u.append_array([u, u, u])
	for f: Color in ([ca, cc, cb] if dreh_um else [ca, cb, cc]):
		_w.append(Vector2(s[2], f.r if f.g == 0.0 and f.r == f.b else 0.0))        # Anteil Lackfarbe


func viereck(st: String, a: Vector3, b: Vector3, c: Vector3, d: Vector3, n: Vector3, col: Color) -> void:
	dreieck(st, a, b, c, n, n, n, col, col, col)
	dreieck(st, a, c, d, n, n, n, col, col, col)


static func normalen(p: Array, mitte, rund := false) -> Array:
	"""weiche Normalen eines Gitters p[Reihe][Spalte]; mitte = Punkt (oder je Reihe einer), von dem sie wegzeigen; rund = Spalten geschlossen"""
	var out := []
	var nr := p.size()
	for i in range(nr):
		var z := PackedVector3Array()
		var ns: int = (p[i] as PackedVector3Array).size()
		for j in range(ns):
			var l := (j - 1 + ns - (1 if rund and j == 0 else 0)) % ns if rund else maxi(0, j - 1)
			var r := (j + 1 + (1 if rund and j == ns - 1 else 0)) % ns if rund else mini(ns - 1, j + 1)
			var du: Vector3 = p[i][r] - p[i][l]
			var dv: Vector3 = p[mini(nr - 1, i + 1)][j] - p[maxi(0, i - 1)][j]
			if du.length_squared() < 1e-10:                     # zusammengezogene Spitze: von der Nachbarreihe
				var i2 := i + 1 if i == 0 else i - 1
				du = p[i2][r] - p[i2][l]
			if dv.length_squared() < 1e-10:
				var j2 := mini(ns - 1, j + 1) if j < ns / 2 else maxi(0, j - 1)
				dv = p[mini(nr - 1, i + 1)][j2] - p[maxi(0, i - 1)][j2]
			var n := du.cross(dv).normalized()
			var von: Vector3 = mitte[i] if mitte is Array else mitte
			if n.dot(p[i][j] - von) < 0.0:
				n = -n
			z.append(n)
		out.append(z)
	return out


func gitter(st: String, p: Array, n: Array, col, weg := Callable()) -> void:
	"""ein Gitter aus Punkten und Normalen; col = Farbe oder func(Punkt) -> Farbe; weg(i, j) = dieses Feld auslassen"""
	for i in range(p.size() - 1):
		for j in range((p[i] as PackedVector3Array).size() - 1):
			if weg.is_valid() and weg.call(i, j):
				continue
			var a: Vector3 = p[i][j]
			var b: Vector3 = p[i][j + 1]
			var c: Vector3 = p[i + 1][j + 1]
			var d: Vector3 = p[i + 1][j]
			var f: Array = [col, col, col, col] if col is Color else [col.call(a), col.call(b), col.call(c), col.call(d)]
			dreieck(st, a, b, c, n[i][j], n[i][j + 1], n[i + 1][j + 1], f[0], f[1], f[2])
			dreieck(st, a, c, d, n[i][j], n[i + 1][j + 1], n[i + 1][j], f[0], f[2], f[3])


func kiste(st: String, mitte: Vector3, g: Vector3, col: Color, b := Basis()) -> void:
	var h := g * 0.5
	for ax in range(3):
		for s: float in [-1.0, 1.0]:
			var n := Vector3.ZERO
			n[ax] = s
			var u := Vector3.ZERO
			u[(ax + 1) % 3] = h[(ax + 1) % 3]
			var v := Vector3.ZERO
			v[(ax + 2) % 3] = h[(ax + 2) % 3]
			var c := n * h[ax]
			viereck(st, mitte + b * (c - u - v), mitte + b * (c + u - v), mitte + b * (c + u + v), mitte + b * (c - u + v), b * n, col)


func polster(st: String, mitte: Vector3, g: Vector3, r: float, col: Color, b := Basis(), bauch := 0.0) -> void:
	"""ein Quader mit runden Kanten (Radius r); bauch = so weit wölben sich die grossen Flächen"""
	if stufe == 0 or (stufe == 1 and minf(g.x, minf(g.y, g.z)) < 0.115 and r < 0.04):      # mittel: dünne Teile ohne runde Kanten
		kiste(st, mitte, g, col, b)
		return
	var h := g * 0.5
	r = minf(r, minf(h.x, minf(h.y, h.z)) * 0.999)
	var k := 2 if stufe > 1 and r >= 0.045 else 1
	var teil := PackedFloat32Array()                            # -1 … 1, in den Ecken dicht
	for i in range(k + 1):
		teil.append(-1.0 - 1.0 + float(i) / k)                    # -2 … -1: Ecke
	if bauch > 0.0:
		teil.append(0.0)
	for i in range(k + 1):
		teil.append(1.0 + float(i) / k)
	for ax in range(3):
		for s: float in [-1.0, 1.0]:
			var iu := (ax + 1) % 3
			var iv := (ax + 2) % 3
			var p := []
			var n := []
			for a in teil:
				var zp := PackedVector3Array()
				var zn := PackedVector3Array()
				for e in teil:
					var kern := Vector3.ZERO
					var q := Vector3.ZERO
					kern[ax] = s * (h[ax] - r)
					q[ax] = 1.0 * s
					for w in [[iu, a], [iv, e]]:
						var t: float = w[1]
						kern[w[0]] = clampf(t, -1.0, 1.0) * (h[w[0]] - r)
						q[w[0]] = tan(clampf(absf(t) - 1.0, 0.0, 1.0) * PI / 4.0) * signf(t)
					q = q.normalized()
					var wo := Vector3(cos(PI * 0.5 * clampf(a, -1.0, 1.0)), 0, cos(PI * 0.5 * clampf(e, -1.0, 1.0)))
					zp.append(mitte + b * (kern + q * r + Vector3(s if ax == 0 else 0.0, s if ax == 1 else 0.0, s if ax == 2 else 0.0) * bauch * wo.x * wo.z))
					zn.append((b * q).normalized())
				p.append(zp)
				n.append(zn)
			gitter(st, p, n, col)


func schlauch(st: String, ringe: Array, n: int, col, deckel := true) -> void:
	"""Querschnitte entlang einer Linie: ringe = [[Mitte, halbe Breite, halbe Höhe, Eckigkeit (2 = rund, 4 = eckig), Basis (z = Richtung)], …]"""
	var p := []
	var m := []
	for r in ringe:
		var z := PackedVector3Array()
		var b: Basis = r[4] if r.size() > 4 else Basis()
		var e: float = 2.0 / (float(r[3]) if r.size() > 3 else 2.0)
		for i in range(n + 1):
			var a := TAU * (i + 0.5) / n
			z.append((r[0] as Vector3) + b * Vector3(signf(cos(a)) * pow(absf(cos(a)), e) * float(r[1]), signf(sin(a)) * pow(absf(sin(a)), e) * float(r[2]), 0))
		p.append(z)
		m.append(r[0])
	gitter(st, p, normalen(p, m, true), col)
	if deckel:
		for i in [0, ringe.size() - 1]:
			var c: Vector3 = ringe[i][0]
			var nach: Vector3 = (c - (ringe[1 if i == 0 else i - 1][0] as Vector3)).normalized()
			for j in range(n):
				var f: Color = col if col is Color else col.call(c)
				dreieck(st, c, p[i][j], p[i][j + 1], nach, nach, nach, f, f, f)


static func lauf(punkte: Array, r, n_zwischen := 4, flach := 1.0, oben := Vector3.UP) -> Array:
	"""Ringe für schlauch() entlang einer weichen Kurve durch die Punkte; r = Radius oder je Punkt einer"""
	var wo := PackedVector3Array()
	var rr := PackedFloat32Array()
	var k := punkte.size()
	for i in range(k - 1):
		for j in range(n_zwischen):
			var t := float(j) / n_zwischen
			var a: Vector3 = punkte[i]
			var b: Vector3 = punkte[i + 1]
			var v: Vector3 = punkte[i - 1] if i > 0 else a * 2.0 - b
			var w: Vector3 = punkte[i + 2] if i + 2 < k else b * 2.0 - a
			wo.append(a.cubic_interpolate(b, v, w, t))
			rr.append(lerpf(r[i], r[i + 1], t) if r is Array else float(r))
	wo.append(punkte[-1])
	rr.append(float(r[-1]) if r is Array else float(r))
	var out := []
	for i in range(wo.size()):
		var d := (wo[mini(i + 1, wo.size() - 1)] - wo[maxi(0, i - 1)]).normalized()
		var x := oben.cross(d)
		if x.length() < 0.05:
			x = Vector3.RIGHT.cross(d)
		x = x.normalized()
		out.append([wo[i], rr[i], rr[i] * flach, 2.0, Basis(x, d.cross(x), d)])
	return out


func rohr(st: String, punkte: Array, r, col: Color, n := 0, zwischen := 4) -> void:
	schlauch(st, lauf(punkte, r, zwischen if stufe > 0 else 1), n if n > 0 else seg(10, 7, 5), col)


func dreh(st: String, profil: Array, n: int, t: Transform3D, col: Color) -> void:
	"""ein Drehteil um die x-Achse von t: profil = [[x, Radius], …]. Gleiche Nachbarpunkte trennen die Glättung (harte Kante)"""
	var teil := [[]]
	for i in range(profil.size()):
		if i > 0 and absf(profil[i][0] - profil[i - 1][0]) < 1e-6 and absf(profil[i][1] - profil[i - 1][1]) < 1e-6:
			teil.append([])
		teil[-1].append(profil[i])
	for stueck: Array in teil:
		for i in range(stueck.size() - 1):
			var nn := []
			for k in [i, i + 1]:
				var a: Array = stueck[maxi(0, k - 1)]
				var b: Array = stueck[mini(stueck.size() - 1, k + 1)]
				nn.append(Vector2(-(float(b[1]) - float(a[1])), float(b[0]) - float(a[0])).normalized())
			for j in range(n):
				var q := []
				for e in [[i, 0, j], [i + 1, 1, j], [i + 1, 1, j + 1], [i, 0, j + 1]]:
					var w := TAU * float(e[2]) / n
					var d := Vector3(0, cos(w), sin(w))
					q.append([t * (Vector3(stueck[e[0]][0], 0, 0) + d * float(stueck[e[0]][1])), (t.basis * (Vector3(nn[e[1]].x, 0, 0) + d * nn[e[1]].y)).normalized()])
				dreieck(st, q[0][0], q[1][0], q[2][0], q[0][1], q[1][1], q[2][1], col, col, col)
				dreieck(st, q[0][0], q[2][0], q[3][0], q[0][1], q[2][1], q[3][1], col, col, col)


func platte(st: String, umriss: PackedVector2Array, dick: float, t: Transform3D, col: Color, fase := 0.0) -> void:
	"""ein Umriss in x / y von t mit Dicke entlang z (auch nicht gewölbte Umrisse); fase = angeschrägte Kante"""
	var u := umriss
	if Geometry2D.is_polygon_clockwise(u):
		u = u.duplicate()
		u.reverse()
	var n := u.size()
	var innen := PackedVector2Array()
	for i in range(n):
		var d := (u[(i + 1) % n] - u[(i - 1 + n) % n]).normalized()
		innen.append(u[i] - Vector2(d.y, -d.x) * fase)
	var drei := Geometry2D.triangulate_polygon(innen)
	for s: float in [1.0, -1.0]:
		var nn := (t.basis.z * s).normalized()
		for i in range(0, drei.size(), 3):
			var e := []
			for k in range(3):
				e.append(t * Vector3(innen[drei[i + k]].x, innen[drei[i + k]].y, s * dick / 2.0))
			dreieck(st, e[0], e[1], e[2], nn, nn, nn, col, col, col)
		for i in range(n if fase > 0.0 else 0):
			var j := (i + 1) % n
			var d2 := (u[j] - u[i]).normalized()
			var nf := (t.basis * Vector3(d2.y, -d2.x, s)).normalized()
			viereck(st, t * Vector3(u[i].x, u[i].y, s * (dick / 2.0 - fase)), t * Vector3(u[j].x, u[j].y, s * (dick / 2.0 - fase)),
					t * Vector3(innen[j].x, innen[j].y, s * dick / 2.0), t * Vector3(innen[i].x, innen[i].y, s * dick / 2.0), nf, col)
	var h := dick / 2.0 - fase
	for i in range(n):
		var j := (i + 1) % n
		var d3 := (u[j] - u[i]).normalized()
		viereck(st, t * Vector3(u[i].x, u[i].y, -h), t * Vector3(u[j].x, u[j].y, -h), t * Vector3(u[j].x, u[j].y, h), t * Vector3(u[i].x, u[i].y, h),
				(t.basis * Vector3(d3.y, -d3.x, 0)).normalized(), col)


static func rund_eck(x0: float, y0: float, x1: float, y1: float, r: float, n := 4) -> PackedVector2Array:
	var out := PackedVector2Array()
	for e in [[x0 + r, y0 + r, PI], [x1 - r, y0 + r, 1.5 * PI], [x1 - r, y1 - r, 0.0], [x0 + r, y1 - r, 0.5 * PI]]:
		for k in range(n + 1):
			var a: float = float(e[2]) + 0.5 * PI * k / n
			out.append(Vector2(e[0], e[1]) + Vector2(cos(a), sin(a)) * r)
	return out


# ---- Räder --------------------------------------------------------------------------------------------------------------
func rad(t: Transform3D, r: float, breit: float, felge: float, art := "stern", farbe := Color(0.72, 0.74, 0.77)) -> void:
	"""ein Autorad um die x-Achse von t, +x = Aussenseite; felge = Radius der Felge"""
	var n := seg(26, 14, 9)
	var b := breit / 2.0
	var gummi := Color(0.085, 0.085, 0.09)
	if stufe == 0:                                                 # fern: Reifen, heller Felgenring, dunkle Mitte
		dreh("gummi", [[-b, felge * 0.9], [-b * 0.9, r], [b * 0.9, r], [b, r - 0.04], [b * 0.72, felge]], n, t, gummi)
		dreh("alu", [[b * 0.72, felge], [b * 0.84, felge * 0.97], [b * 0.6, felge * 0.87]], n, t, farbe)
		dreh("alu", [[b * 0.6, felge * 0.87], [b * 0.66, 0.0]], n, t, farbe.darkened(0.45))
		return
	var pr := [[-b * 0.92, felge * 0.96], [-b, felge + (r - felge) * 0.55], [-b * 0.86, r - 0.008]] if stufe == 1 else [[-b * 0.7, felge * 0.96], [-b * 0.92, felge + (r - felge) * 0.25], [-b, felge + (r - felge) * 0.55], [-b * 0.93, r - 0.022], [-b * 0.8, r - 0.005]]
	if stufe > 1:
		for x: float in [-0.3, 0.3]:                       # Längsrillen
			pr += [[x * b * 1.0 - 0.007, r], [x * b * 1.0 - 0.005, r - 0.009], [x * b * 1.0 + 0.005, r - 0.009], [x * b * 1.0 + 0.007, r]]
	pr += [[b * 0.86, r - 0.008], [b, felge + (r - felge) * 0.55], [b * 0.7, felge * 0.96]] if stufe == 1 else [[b * 0.8, r - 0.005], [b * 0.93, r - 0.022], [b, felge + (r - felge) * 0.55], [b * 0.92, felge + (r - felge) * 0.25], [b * 0.7, felge * 0.96]]
	dreh("gummi", pr, n, t, gummi)
	# Felgenbett und Horn
	dreh("alu", [[b * 0.72, felge * 1.0], [b * 0.84, felge * 0.995], [b * 0.84, felge * 0.93], [b * 0.6, felge * 0.9], [-b * 0.4, felge * 0.86]], n, t, farbe)
	dreh("matt", [[-b * 0.38, felge], [-b * 0.38, 0.0]], n, t, Color(0.05, 0.05, 0.055))
	if stufe > 1:
		dreh("chrom", [[-b * 0.1, felge * 0.66], [-b * 0.02, felge * 0.66], [-b * 0.02, felge * 0.66], [-b * 0.02, 0.0]], n, t, Color(0.5, 0.5, 0.52))      # Bremsscheibe
	if art == "stern":                                             # fünf Doppelspeichen
		for i in range(5):
			for s: float in [-1.0, 1.0]:
				var w0 := TAU * i / 5.0 + s * 0.16
				var w1 := TAU * i / 5.0 + s * 0.24
				var d0 := Vector3(0, cos(w0), sin(w0))
				var d1 := Vector3(0, cos(w1), sin(w1))
				var qu := Vector3(0, -d1.z, d1.y)
				var ringe := []
				for k in range(seg(4, 3, 2)):
					var q := float(k) / (seg(4, 3, 2) - 1)
					var wo := (d0 * felge * 0.16).lerp(d1 * felge * 0.95, q) + Vector3(b * (0.66 + 0.16 * sin(PI * q * 0.9)), 0, 0)
					ringe.append([t * wo, lerpf(0.030, 0.020, q) * felge / 0.22, 0.016, 3.0, t.basis * Basis(qu, Vector3.RIGHT, qu.cross(Vector3.RIGHT))])
				schlauch("alu", ringe, seg(6, 4, 4), farbe, false)
	else:                                                       # Scheibe mit Löchern (Stahlfelge, Nutzfahrzeug)
		dreh("lack", [[b * 0.62, felge * 0.9], [b * 0.35, felge * 0.72], [b * 0.35, felge * 0.72], [b * 0.55, felge * 0.45], [b * 0.55, 0.0]], n, t, farbe)
		for i in range(seg(8, 8, 0)):
			var w := TAU * i / 8.0
			var d := Vector3(0, cos(w), sin(w))
			dreh("matt", [[b * 0.475, 0.0], [b * 0.475, felge * 0.1]], seg(8, 5, 4), t * Transform3D(Basis(), d * felge * 0.62 + Vector3(0.004, 0, 0)), Color(0.04, 0.04, 0.04))
	dreh("alu", [[b * 0.6, felge * 0.25], [b * 0.84, felge * 0.23], [b * 0.9, felge * 0.17], [b * 0.9, 0.0]], seg(16, 12, 8), t, farbe)
	for i in range(5 if stufe > 1 else 0):
		var w2 := TAU * (i + 0.5) / 5.0
		dreh("chrom", [[b * 0.8, 0.008], [b * 0.9, 0.008], [b * 0.9, 0.008], [b * 0.9, 0.0]], 6, t * Transform3D(Basis(), Vector3(0, cos(w2), sin(w2)) * felge * 0.3), Color(0.55, 0.55, 0.57))


# ---- fertig ---------------------------------------------------------------------------------------------------------------
func dazu(o: RefCounted, t := Transform3D()) -> void:
	"""ein anderes Netz dieser Art dazunehmen (Räder, Türen, Lampen am parkierten Fahrzeug)"""
	var d: Basis = t.basis.inverse().transposed()
	for e: Vector3 in o._v:
		_v.append(t * e)
	for e: Vector3 in o._n:
		_n.append((d * e).normalized())
	_u.append_array(o._u)
	_w.append_array(o._w)
	_c.append_array(o._c)
	for e: Vector3 in o._gv:
		_gv.append(t * e)
	for e: Vector3 in o._gn:
		_gn.append((d * e).normalized())


func zahl() -> int:
	return (_v.size() + _gv.size()) / 3


func daten() -> Array:
	"""[Blech, Scheiben] als Flächen mit gemeinsamen Ecken (oder null). Darf in einem Faden laufen"""
	var out := [null, null]
	for g in range(2):
		var v := _v if g == 0 else _gv
		if v.is_empty():
			continue
		var arr := []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = v
		arr[Mesh.ARRAY_NORMAL] = _n if g == 0 else _gn
		if g == 0:
			arr[Mesh.ARRAY_COLOR] = _c
			arr[Mesh.ARRAY_TEX_UV] = _u
			arr[Mesh.ARRAY_TEX_UV2] = _w
		var st := SurfaceTool.new()
		st.create_from_arrays(arr)
		st.index()
		st.optimize_indices_for_cache()
		out[g] = st.commit_to_arrays()
	return out


static func schnee_daten(d: Array) -> Array:
	"""nur die Flächen des Blechs, auf denen Schnee liegen kann (zeigen nach oben, nicht im Innenraum). Darf im Faden laufen"""
	if d[0] == null:
		return [null, null]
	var v: PackedVector3Array = d[0][Mesh.ARRAY_VERTEX]
	var n: PackedVector3Array = d[0][Mesh.ARRAY_NORMAL]
	var w: PackedVector2Array = d[0][Mesh.ARRAY_TEX_UV2]
	var ix: PackedInt32Array = d[0][Mesh.ARRAY_INDEX]
	var neu := PackedInt32Array()
	for i in range(0, ix.size(), 3):
		var a := ix[i]
		var b := ix[i + 1]
		var c := ix[i + 2]
		if w[a].x < 1.5 and maxf(n[a].y, maxf(n[b].y, n[c].y)) > 0.22:
			neu.append_array([a, b, c])
	if neu.is_empty():
		return [null, null]
	var st := SurfaceTool.new()                                   # nur die gebrauchten Ecken behalten
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in neu:
		st.set_normal(n[i])
		st.add_vertex(v[i])
	st.index()
	return [st.commit_to_arrays(), null]


static func aus_daten(d: Array, farbe := Color(0.6, 0.1, 0.1), welche := [0, 1]) -> ArrayMesh:
	var am := ArrayMesh.new()
	for g: int in welche:
		if d[g] != null:
			am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, d[g])
			am.surface_set_material(am.get_surface_count() - 1, material(farbe) if g == 0 else glas())
	return am


func netz(farbe := Color(0.6, 0.1, 0.1)) -> ArrayMesh:
	return aus_daten(daten(), farbe)
