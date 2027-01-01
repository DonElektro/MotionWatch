extends RefCounted
## Kleine Objekte (Nr. haeuser-4): die Netze. Alles selbst gebaut, ohne Bilddatei; einmal gebaut, dann gemerkt.
## Steine, Strünke, Äste, Stämme, Wiesenblumen und Farn kommen aus den vorhandenen Bausteinen (boden_streu.gd, schlucht_optik.gd) und
## werden hier nur umgefärbt (_um), damit alles denselben Schattierer hat (shaders/klein.gdshader). Neu sind Laub, Zapfen, Pilze, Kraut,
## Halme, Brennnesseln, Schilf, Treibholz, runde Steine, Beet, Beetblumen, Topf, Giesskanne, Fallobst.
## Vertex-Farbe sRGB, Alpha = Höhe im Wind; UV.x = 1 Pflanze, 0 fest, UV.y = ohne Schnee. Kein Zufall der Szene: jede Art hat ihren festen Startwert.

const Streu = preload("res://scripts/boden_streu.gd")
const Schlucht = preload("res://scripts/schlucht_optik.gd")
const GRUEN := Color(0.27, 0.42, 0.14)
# Name -> [Anzahl Fassungen, Sichtweite m, Höhe m, wirft Schatten]
const ARTEN := {
	"kiesel": [3, 16.0, 0.12, false], "steine": [3, 34.0, 0.32, false], "rund": [3, 28.0, 0.2, false], "strunk": [1, 42.0, 0.5, true],
	"aeste": [2, 30.0, 0.19, false], "stamm": [1, 45.0, 0.58, true], "treibholz": [2, 42.0, 0.35, true], "zapfen": [2, 16.0, 0.07, false],
	"laub": [3, 30.0, 0.05, false], "altlaub": [2, 24.0, 0.04, false], "pilz": [3, 20.0, 0.14, false], "farn": [2, 36.0, 0.5, false],
	"kraut": [3, 21.0, 0.2, false], "halme": [3, 26.0, 0.42, false], "nessel": [2, 34.0, 0.7, false], "schilf": [2, 40.0, 1.9, false],
	"wiese": [4, 27.0, 0.38, false], "gaense": [2, 17.0, 0.07, false], "fruehling": [2, 26.0, 0.16, false], "duerr": [2, 28.0, 0.4, false],
	"tulpe": [3, 34.0, 0.4, false], "sommer": [4, 34.0, 0.38, false], "aster": [2, 34.0, 0.34, false], "salat": [1, 30.0, 0.16, false],
	"erde": [1, 42.0, 0.1, false], "randstein": [2, 32.0, 0.12, false], "topf": [1, 42.0, 0.34, true], "kanne": [1, 42.0, 0.36, true],
	"apfel": [1, 20.0, 0.08, false]}

static var _netze := {}
static var _mats := {}


const GROB := ["laub", "altlaub", "farn", "kraut", "halme", "nessel", "schilf", "wiese", "gaense", "fruehling", "duerr", "tulpe", "sommer", "aster", "salat", "rund", "zapfen"]


static func grob(art: String, v: int) -> ArrayMesh:
	"""dieselbe Pflanze für weiter weg, rund ein Drittel der Dreiecke"""
	var key := "%s%dg" % [art, v]
	if not _netze.has(key):
		_netze[key] = _bauen(art, v, true)
	return _netze[key]


static func netz(art: String, v := 0, leicht := false) -> ArrayMesh:
	"""leicht (Pi, Handy, Browser): nur Beetpflanzen, Erde, Topf und Kanne haben eine eigene, sehr einfache Form"""
	var key := "%s%d%s" % [art, v, "l" if leicht else ""]
	if not _netze.has(key):
		_netze[key] = _leichte(art, v) if leicht else _bauen(art, v)
	return _netze[key]


static func _leichte(art: String, v: int) -> ArrayMesh:
	var b := Bau.new()
	b.r.seed = art.hash() + v * 101
	match art:
		"topf":
			_topf(b, 6)
		"erde", "kanne":
			return _bauen(art, v)
		"salat":
			for i in range(5):
				var a := TAU * i / 5.0
				b.blatt(Vector3(0, 0.01, 0), Vector3(cos(a) * 0.14, 0.09, sin(a) * 0.14), 0.15, Color(0.42, 0.6, 0.22), 0.0, Vector3.UP, 0.7)
		_:
			var f: Color = {"tulpe": [Color(0.8, 0.12, 0.1), Color(0.92, 0.72, 0.1), Color(0.85, 0.42, 0.55)], "aster": [Color(0.52, 0.34, 0.7), Color(0.78, 0.42, 0.14)],
					"sommer": [Color(0.9, 0.89, 0.84), Color(0.44, 0.34, 0.7), Color(0.9, 0.45, 0.06), Color(0.82, 0.1, 0.14)]}.get(art, [Color(0.55, 0.4, 0.6)])[v % (4 if art == "sommer" else (3 if art == "tulpe" else (2 if art == "aster" else 1)))]
			if art == "duerr":
				f = Color(0.45, 0.35, 0.22)
			for i in range(4):
				var a := TAU * i / 4.0 + v
				b.blatt(Vector3.ZERO, Vector3(cos(a) * 0.12, 0.2, sin(a) * 0.12), 0.07, Color(0.27, 0.43, 0.17) if art != "duerr" else f, 0.6)
				b.bluete(Vector3(cos(a + 0.7) * 0.08, 0.26 + 0.03 * (i % 2), sin(a + 0.7) * 0.08), 0.05, 3, f, Color(0, 0, 0, 0), Vector3(cos(a), 0, sin(a)) * 0.3, 0.2)
	return gemeinsam(b.fertig())


static func mat(weit: float, noise: Texture2D) -> ShaderMaterial:
	var key := roundi(weit)
	if not _mats.has(key):
		var mt := ShaderMaterial.new()
		mt.shader = load("res://shaders/klein.gdshader")
		mt.set_shader_parameter("fade_far", weit)
		_mats[key] = mt
	_mats[key].set_shader_parameter("noise_tex", noise)
	return _mats[key]


static func alle_mats() -> Array:
	return _mats.values()


static func gemeinsam(me: ArrayMesh) -> ArrayMesh:
	"""gleiche Ecken nur einmal: die Grafik rechnet je Ecke"""
	var st := SurfaceTool.new()
	st.create_from(me, 0)
	if (me.surface_get_arrays(0)[Mesh.ARRAY_INDEX]) == null:
		st.index()
	return st.commit()


# ---- Werkzeug -------------------------------------------------------------------------------------------------------------
class Bau:
	var v := PackedVector3Array()
	var n := PackedVector3Array()
	var c := PackedColorArray()
	var u := PackedVector2Array()
	var r := RandomNumberGenerator.new()
	var weich := 1.0                      # UV.x der Blätter und Stiele: 1 verschwindet im tiefen Schnee, 0,5 schaut noch heraus

	var grob := false                     # Fassung für weiter weg: ein Dreieck je Blatt und Stiel, zwei je Blüte
	var nackt := 0.0                      # UV.y: so viel weniger Schnee bleibt daran hängen (Halme)

	func dreieck(p: Array, nn: Array, cc: Array, pflanze: float) -> void:
		"""Vorderseite dorthin, wohin die Normalen zeigen (Godot: im Uhrzeigersinn)"""
		var f: Vector3 = ((p[2] as Vector3) - (p[0] as Vector3)).cross((p[1] as Vector3) - (p[0] as Vector3))
		var m: Vector3 = nn[0] + nn[1] + nn[2]
		for i: int in ([0, 1, 2] if f.dot(m) >= 0.0 else [0, 2, 1]):
			v.append(p[i])
			n.append((nn[i] as Vector3).normalized())
			c.append(cc[i])
			u.append(Vector2(pflanze, nackt))

	func blatt(a: Vector3, spitze: Vector3, breit: float, farbe: Color, wind := 0.0, flach := Vector3.UP, mitte := 0.45) -> void:
		"""ein Blatt aus zwei Dreiecken; wind: Anteil der Höhe, der im Wind schwankt"""
		var d := spitze - a
		var q := d.cross(flach)
		q = (q if q.length() > 0.0001 else d.cross(Vector3.RIGHT)).normalized() * breit * 0.5
		var b := a + d * mitte + flach * breit * 0.15
		var hell := farbe.lightened(0.12)
		if grob:
			var f := Color(farbe.r, farbe.g, farbe.b, maxf(a.y, 0.0) * wind)
			dreieck([a + d * 0.25 - q * 0.9, a + d * 0.25 + q * 0.9, spitze], [flach, flach, flach], [f, f, Color(hell.r, hell.g, hell.b, maxf(spitze.y, 0.0) * wind)], weich)
			return
		for s: float in [-1.0, 1.0]:
			var p := [a, b + q * s, spitze]
			var cc := []
			for i in range(3):
				var k: Color = [farbe.darkened(0.2), farbe, hell][i]
				cc.append(Color(k.r, k.g, k.b, maxf((p[i] as Vector3).y, 0.0) * wind))
			var nn := flach                                          # beide Hälften gleich: gemeinsame Ecken, weniger Arbeit
			dreieck(p, [nn, nn, nn], cc, weich)

	func stiel(a: Vector3, b: Vector3, dick: float, farbe: Color, wind := 1.0) -> void:
		for q: Vector3 in ([Vector3(dick, 0, 0), Vector3(0, 0, dick)] if not grob else [Vector3(dick, 0, dick)]):
			var ca := Color(farbe.r * 0.8, farbe.g * 0.8, farbe.b * 0.8, maxf(a.y, 0.0) * wind)
			var cb := Color(farbe.r, farbe.g, farbe.b, maxf(b.y, 0.0) * wind)
			dreieck([a - q, b, a + q], [Vector3.UP, Vector3.UP, Vector3.UP], [ca, cb, ca], weich)

	func bluete(p: Vector3, rad: float, blaetter: int, farbe: Color, mitte: Color, neig: Vector3, kelch := 0.25) -> void:
		var o := (Vector3.UP + neig).normalized()
		var x := o.cross(Vector3.FORWARD).normalized()
		var z := x.cross(o)
		var w := p.y
		if grob:
			var ff := Color(farbe.r, farbe.g, farbe.b, w).lerp(Color(mitte.r, mitte.g, mitte.b, w), 0.12 * mitte.a)
			for k in range(2 if rad > 0.03 else 1):
				var q := []
				for i in range(3):
					var a := TAU * i / 3.0 + k * PI / 3.0
					q.append(p + (x * cos(a) + z * sin(a)) * rad * 1.15 + o * rad * kelch * (0.6 + 0.1 * k))
				dreieck(q, [o, o, o], [ff, ff, ff], weich)
			return
		for i in range(blaetter):                                 # ein Dreieck je Blütenblatt: aus 2 m sieht man den Unterschied nicht
			var a := TAU * i / blaetter
			var e := TAU * 0.4 / blaetter
			var l := p + (x * cos(a - e) + z * sin(a - e)) * rad + o * rad * kelch
			var t := p + (x * cos(a + e) + z * sin(a + e)) * rad + o * rad * kelch
			var f1 := Color(farbe.r, farbe.g, farbe.b, w)
			var f0 := farbe.darkened(0.25)
			f0.a = w
			dreieck([p, l, t], [o, o, o], [f0, f1, f1], weich)
		if mitte.a > 0.0:
			var m := Color(mitte.r, mitte.g, mitte.b, w)
			var q := []
			for i in range(3):
				var a := TAU * i / 3.0 + 0.5
				q.append(p + (x * cos(a) + z * sin(a)) * rad * 0.42 + o * rad * (kelch * 0.5 + 0.12))
			dreieck(q, [o, o, o], [m, m, m], weich)

	func dreh(profil: Array, seg: int, xf: Transform3D, rauh := 0.0) -> void:
		"""Drehkörper: profil = [[Radius, Höhe, Farbe], …] von unten nach oben"""
		if grob:
			seg = 3
		for i in range(profil.size() - 1):
			var a: Array = profil[i]
			var b: Array = profil[i + 1]
			var steig := Vector2(float(b[1]) - float(a[1]), float(a[0]) - float(b[0])).normalized()
			for k in range(seg):
				var w0 := TAU * k / seg
				var w1 := TAU * (k + 1) / seg
				var n0 := Vector3(cos(w0) * steig.x, steig.y, sin(w0) * steig.x)
				var n1 := Vector3(cos(w1) * steig.x, steig.y, sin(w1) * steig.x)
				var h0 := 1.0 + rauh * (float((k * 7 + i * 3) % 5) / 2.5 - 1.0)
				var h1 := 1.0 + rauh * (float(((k + 1) % seg * 7 + i * 3) % 5) / 2.5 - 1.0)
				var p00 := xf * Vector3(cos(w0) * float(a[0]) * h0, float(a[1]), sin(w0) * float(a[0]) * h0)
				var p01 := xf * Vector3(cos(w1) * float(a[0]) * h1, float(a[1]), sin(w1) * float(a[0]) * h1)
				var p10 := xf * Vector3(cos(w0) * float(b[0]) * h0, float(b[1]), sin(w0) * float(b[0]) * h0)
				var p11 := xf * Vector3(cos(w1) * float(b[0]) * h1, float(b[1]), sin(w1) * float(b[0]) * h1)
				n0 = xf.basis * n0
				n1 = xf.basis * n1
				if float(a[0]) > 0.0001:
					dreieck([p00, p01, p11], [n0, n1, n1], [a[2], a[2], b[2]], 0.0)
				if float(b[0]) > 0.0001:
					dreieck([p00, p11, p10], [n0, n1, n0], [a[2], b[2], b[2]], 0.0)

	func rohr(pts: Array, rad: float, farbe: Color, seg := 6) -> void:
		for i in range(pts.size() - 1):
			var d: Vector3 = (pts[i + 1] as Vector3) - (pts[i] as Vector3)
			var y := d.normalized()
			var x := y.cross(Vector3.FORWARD if absf(y.z) < 0.9 else Vector3.RIGHT).normalized()
			dreh([[rad, 0.0, farbe], [rad, d.length(), farbe]], seg, Transform3D(Basis(x, y, x.cross(y)), pts[i]))

	func fertig() -> ArrayMesh:
		var arr := []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = v
		arr[Mesh.ARRAY_NORMAL] = n
		arr[Mesh.ARRAY_COLOR] = c
		arr[Mesh.ARRAY_TEX_UV] = u
		var me := ArrayMesh.new()
		me.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		return me


static func _um(quelle: Mesh, farbe: Callable, pflanze: float, lage := Transform3D()) -> ArrayMesh:
	"""ein vorhandenes Netz mit eigenen Farben; farbe(alte Farbe, Ort) -> Farbe"""
	var arr := quelle.surface_get_arrays(0)
	var v: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
	var n: PackedVector3Array = arr[Mesh.ARRAY_NORMAL]
	var c: PackedColorArray = arr[Mesh.ARRAY_COLOR]
	var u := PackedVector2Array()
	u.resize(v.size())
	u.fill(Vector2(pflanze, 0.0))
	for i in range(v.size()):
		v[i] = lage * v[i]
		n[i] = (lage.basis * n[i]).normalized()
		c[i] = farbe.call(c[i], v[i])
	var neu := []
	neu.resize(Mesh.ARRAY_MAX)
	neu[Mesh.ARRAY_VERTEX] = v
	neu[Mesh.ARRAY_NORMAL] = n
	neu[Mesh.ARRAY_COLOR] = c
	neu[Mesh.ARRAY_TEX_UV] = u
	neu[Mesh.ARRAY_INDEX] = arr[Mesh.ARRAY_INDEX]
	var me := ArrayMesh.new()
	me.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, neu)
	return gemeinsam(me)


static func _fest(k: Color, fuss := 0.55) -> Callable:
	"""Steine und Holz der vorhandenen Bausteine: dort ist Rot die Höhe über dem Boden, Blau die Schnittfläche"""
	return func(alt: Color, _p: Vector3) -> Color:
		var f := k.darkened((1.0 - alt.r) * fuss)
		if alt.b > 0.5:
			f = Color(0.62, 0.54, 0.42)
		return Color(f.r, f.g, f.b, 0.0)


# ---- die Arten ------------------------------------------------------------------------------------------------------------
static func _bauen(art: String, v: int, grob_ := false) -> ArrayMesh:
	var b := Bau.new()
	b.grob = grob_
	b.r.seed = art.hash() + v * 101
	match art:
		"kiesel":
			return _um(Streu.pebbles_mesh(v), _fest([Color(0.55, 0.54, 0.5), Color(0.5, 0.47, 0.42), Color(0.58, 0.56, 0.53)][v], 0.35), 0.0,
					Transform3D(Basis().scaled(Vector3.ONE * 0.55), Vector3.ZERO))
		"steine":
			return _um(Streu.pebbles_mesh(v), _fest(Color(0.54, 0.53, 0.49)), 0.0, Transform3D(Basis().scaled(Vector3(1.3, 1.5, 1.3)), Vector3.ZERO))
		"strunk":
			return _um(Streu.wood_mesh("stump"), _fest(Color(0.47, 0.43, 0.37)), 0.0)
		"stamm":
			return _um(Streu.wood_mesh("log0"), _fest(Color(0.47, 0.43, 0.37)), 0.0)
		"aeste":
			return _um(Streu.wood_mesh("sticks"), _fest([Color(0.42, 0.38, 0.32), Color(0.47, 0.43, 0.37)][v]), 0.0, Transform3D(Basis(Vector3.UP, v * 1.3).scaled(Vector3.ONE * 0.85), Vector3.ZERO))
		"wiese":
			_wiese(b, v)
		"farn" when grob_:
			for i in range(9):
				var a := TAU * i / 9.0 + v
				var d := Vector3(cos(a), 0, sin(a))
				var g := Color(0.33, 0.46, 0.1).lerp(Color(0.42, 0.52, 0.13), b.r.randf())
				b.grob = false
				b.blatt(d * 0.03, d * b.r.randf_range(0.28, 0.36) + Vector3(0, 0.38, 0), 0.13, g, 0.5, Vector3.UP, 0.7)
				b.blatt(d * 0.27 + Vector3(0, 0.34, 0), d * b.r.randf_range(0.5, 0.64) + Vector3(0, 0.22, 0), 0.17, g, 0.5, Vector3.UP, 0.25)
		"farn":
			return _um(Schlucht.farn_mesh(v), func(a: Color, _p: Vector3) -> Color: return Color(a.r * 0.95, a.g * 1.05, a.b * 1.1, a.a), 1.0,
					Transform3D(Basis().scaled(Vector3.ONE * 0.8), Vector3.ZERO))
		"rund":
			_runde(b, v)
		"treibholz":
			_treibholz(b, v)
		"zapfen":
			for i in range(3 + v):
				var p := Vector3(b.r.randf_range(-0.3, 0.3), 0.022, b.r.randf_range(-0.3, 0.3))
				_zapfen(b, p, b.r.randf() * TAU, b.r.randf_range(0.07, 0.12))
		"laub", "altlaub":
			_laub(b, v, art == "altlaub")
		"pilz":
			_pilze(b, v)
		"kraut":
			_kraut(b, v)
		"halme", "duerr":
			_halme(b, v, art == "duerr")
		"nessel":
			_nessel(b, v)
		"schilf":
			_schilf(b, v)
		"fruehling":
			_fruehling(b, v)
		"gaense":
			for i in range(15 + 4 * v):                       # Gänseblümchen im Rasen
				var a := b.r.randf() * TAU
				var d := 0.7 * sqrt(b.r.randf())
				var p := Vector3(cos(a) * d, b.r.randf_range(0.035, 0.065), sin(a) * d)
				b.bluete(p, b.r.randf_range(0.015, 0.021), 3, Color(0.93, 0.92, 0.88), Color(0.9, 0.7, 0.1), Vector3(b.r.randf_range(-0.3, 0.3), 0, b.r.randf_range(-0.3, 0.3)), 0.05)
		"tulpe", "sommer", "aster", "salat":
			_beetpflanze(b, art, v)
		"erde":
			_erde(b)
		"randstein":
			_stein(b, Vector3(0, 0.035, 0), Vector3(0.1, 0.07, 0.075), [Color(0.56, 0.55, 0.51), Color(0.5, 0.48, 0.44)][v], 0.1, 0)
		"topf":
			_topf(b)
		"kanne":
			_kanne(b)
		"apfel":
			for i in range(3):
				var p := Vector3(b.r.randf_range(-0.35, 0.35), 0.03, b.r.randf_range(-0.35, 0.35))
				_stein(b, p, Vector3(0.036, 0.033, 0.036), [Color(0.7, 0.14, 0.08), Color(0.66, 0.5, 0.12), Color(0.62, 0.2, 0.08)][i], 0.02, 1)
	return gemeinsam(b.fertig())


static func _stein(b: Bau, ort: Vector3, gross: Vector3, farbe: Color, buckel: float, fein: int) -> void:
	"""runder Stein (Kugel mit Rauschen, glatte Normalen), unten im Boden"""
	var d: Array = Streu._rock_pts(b.r, 0 if b.grob else fein, Vector3.ONE, 0, buckel)
	var dreh := Basis(Vector3.UP, b.r.randf() * TAU)
	for t: Array in d[1]:
		var p := []
		var nn := []
		var cc := []
		var ganz_unten := true
		for i: int in t:
			var q: Vector3 = d[0][i]
			p.append(ort + dreh * (q * gross))
			nn.append(dreh * (q / gross))
			var k := farbe.darkened(0.35 * clampf(0.3 - q.y, 0.0, 1.0))
			cc.append(Color(k.r, k.g, k.b, 0.0))
			ganz_unten = ganz_unten and q.y < -0.3
		if not ganz_unten:
			b.dreieck(p, nn, cc, 0.0)


static func _runde(b: Bau, v: int) -> void:
	"""Steine am See: rund geschliffen, hell, ein grosser und einige kleine"""
	var farben := [Color(0.6, 0.59, 0.56), Color(0.5, 0.5, 0.49), Color(0.62, 0.57, 0.49), Color(0.44, 0.45, 0.46), Color(0.57, 0.52, 0.48)]
	for i in range((7 + v) if not b.grob else 5):
		var s := b.r.randf_range(0.1, 0.19) if i < 2 else b.r.randf_range(0.035, 0.085)
		var a := b.r.randf() * TAU
		var d := b.r.randf_range(0.0, 0.25) if i < 1 else b.r.randf_range(0.18, 0.75)
		_stein(b, Vector3(cos(a) * d, s * 0.18, sin(a) * d), Vector3(s * b.r.randf_range(1.0, 1.35), s * b.r.randf_range(0.5, 0.75), s), farben[b.r.randi() % 5], 0.1, 1 if i < 2 else 0)


static func _treibholz(b: Bau, v: int) -> void:
	"""ausgebleichter Ast, ohne Rinde, mit Stummeln"""
	var hell := Color(0.63, 0.59, 0.52)
	var lang := 1.5 if v == 0 else 0.95
	var pts := []
	for i in range(8):
		var t := i / 7.0
		pts.append(Vector3((t - 0.5) * lang, 0.05 + 0.05 * sin(t * 5.0 + v) * t, 0.12 * sin(t * 4.0 + v * 2.0)))
	for i in range(7):
		var r0 := lerpf(0.065, 0.02, i / 7.0)
		b.rohr([pts[i], pts[i + 1]], r0, hell.darkened(0.06 * (i % 3)), 7)
	b.rohr([pts[2], pts[2] + Vector3(0.12, 0.13, 0.16), pts[2] + Vector3(0.28, 0.2, 0.22)], 0.022, hell.darkened(0.08), 5)
	b.rohr([pts[4], pts[4] + Vector3(0.14, 0.05, -0.2), pts[4] + Vector3(0.32, -0.01, -0.34)], 0.02, hell, 5)
	for p: Vector3 in [pts[0]]:
		b.dreh([[0.066, 0.0, hell.darkened(0.2)], [0.0, 0.012, hell.darkened(0.35)]], 7, Transform3D(Basis(Vector3.BACK, PI / 2.0), p))


static func _zapfen(b: Bau, ort: Vector3, w: float, lang: float) -> void:
	var xf := Transform3D(Basis(Vector3.UP, w) * Basis(Vector3.BACK, PI / 2.0 - 0.1), ort)
	var prof := []
	for i in range(8):
		var t := i / 7.0
		var r := lang * 0.24 * sin(clampf(t * 0.86 + 0.12, 0.0, 1.0) * PI) * (1.18 if i % 2 == 0 else 0.84)
		prof.append([maxf(r, 0.0) if i > 0 and i < 7 else 0.0, (t - 0.5) * lang, Color(0.48, 0.34, 0.2, 0.0) if i % 2 == 0 else Color(0.25, 0.16, 0.09, 0.0)])
	b.dreh(prof, 5, xf, 0.12)


static func _laub(b: Bau, v: int, alt_: bool) -> void:
	"""gefallene Blätter, rund 1 m breit, in der Mitte dichter; jedes liegt ein wenig anders"""
	var farben := [Color(0.62, 0.46, 0.25), Color(0.68, 0.58, 0.31), Color(0.55, 0.37, 0.23), Color(0.5, 0.4, 0.28), Color(0.63, 0.43, 0.24)]
	if alt_:
		farben = [Color(0.42, 0.34, 0.24), Color(0.47, 0.38, 0.27), Color(0.37, 0.3, 0.22), Color(0.51, 0.42, 0.31)]
	for i in range(28):
		var a := b.r.randf() * TAU
		var d := 0.62 * sqrt(b.r.randf()) * b.r.randf_range(0.5, 1.15)
		var p := Vector3(cos(a) * d, b.r.randf_range(0.008, 0.028), sin(a) * d)
		var w := b.r.randf() * TAU
		var s := b.r.randf_range(0.04, 0.078)
		var oben := Vector3(b.r.randf_range(-0.35, 0.35), 1.0, b.r.randf_range(-0.35, 0.35)).normalized()
		var ri := Vector3(cos(w), 0, sin(w))
		ri = (ri - oben * ri.dot(oben)).normalized()
		b.blatt(p - ri * s * 0.5, p + ri * s * 0.5, s * (0.62 if (i + v) % 3 > 0 else 0.85), farben[b.r.randi() % farben.size()], 0.0, oben, 0.5)


static func _pilze(b: Bau, v: int) -> void:
	var hut: Color = [Color(0.45, 0.28, 0.14), Color(0.72, 0.1, 0.06), Color(0.82, 0.55, 0.14)][v]
	var creme := Color(0.8, 0.76, 0.64, 0.0)
	hut.a = 0.0
	for i in range([3, 2, 6][v]):
		var s := b.r.randf_range(0.65, 1.1) * (1.0 if v < 2 else 0.55)
		var p := Vector3(b.r.randf_range(-0.16, 0.16), 0, b.r.randf_range(-0.16, 0.16))
		var xf := Transform3D(Basis.from_euler(Vector3(b.r.randf_range(-0.2, 0.2), b.r.randf() * TAU, b.r.randf_range(-0.2, 0.2))).scaled(Vector3.ONE * s), p)
		if v == 2:                                            # Eierschwamm: Trichter
			b.dreh([[0.014, -0.01, hut], [0.016, 0.04, hut], [0.05, 0.085, hut.lightened(0.1)], [0.0, 0.07, hut.darkened(0.15)]], 8, xf, 0.14)
			continue
		b.dreh([[0.024, -0.01, creme], [0.019, 0.05, creme], [0.016, 0.085, creme]], 7, xf)
		b.dreh([[0.016, 0.078, creme.darkened(0.15)], [0.06, 0.08, hut.darkened(0.2)], [0.054, 0.1, hut], [0.032, 0.122, hut.lightened(0.05)], [0.0, 0.13, hut.lightened(0.08)]], 9, xf)
		if v == 1:
			for k in range(7):
				var a := k * 2.4
				var rr := 0.018 + 0.03 * (k % 3) / 2.0
				_stein(b, xf * Vector3(cos(a) * rr, 0.128 - rr * rr * 9.0, sin(a) * rr), Vector3.ONE * 0.006, Color(0.9, 0.88, 0.82), 0.0, 0)


static func _kraut(b: Bau, v: int) -> void:
	"""Löwenzahn, Wegerich, Klee: flache Rosetten"""
	for k in range(2 + v):
		var m := Vector3(b.r.randf_range(-0.28, 0.28), 0, b.r.randf_range(-0.28, 0.28))
		var n := 10 if v != 1 else 8
		for i in range(n):
			var a := TAU * i / n + b.r.randf_range(-0.2, 0.2)
			var l := b.r.randf_range(0.06, 0.14)
			var d := Vector3(cos(a), b.r.randf_range(0.2, 0.9), sin(a)).normalized()
			b.blatt(m + Vector3(cos(a), 0.2, sin(a)) * 0.01, m + d * l, 0.045 if v != 1 else 0.07, Color(0.31, 0.46, 0.17).lerp(Color(0.42, 0.55, 0.24), b.r.randf()), 0.3, Vector3.UP, 0.62)
		if v == 0:
			for i in range(2):
				var t := m + Vector3(b.r.randf_range(-0.06, 0.06), b.r.randf_range(0.1, 0.19), b.r.randf_range(-0.06, 0.06))
				b.stiel(m, t, 0.004, Color(0.42, 0.5, 0.2))
				b.bluete(t, 0.022, 9, Color(0.93, 0.74, 0.08), Color(0.85, 0.6, 0.05), Vector3.ZERO, 0.2)
		elif v == 1:
			for i in range(3):
				var t := m + Vector3(b.r.randf_range(-0.05, 0.05), b.r.randf_range(0.14, 0.22), b.r.randf_range(-0.05, 0.05))
				b.stiel(m, t, 0.004, Color(0.4, 0.45, 0.2))
				b.stiel(t - Vector3(0, 0.05, 0), t + Vector3(0, 0.01, 0), 0.008, Color(0.36, 0.28, 0.17))


static func _halme(b: Bau, v: int, duerr: bool) -> void:
	"""hohes Gras, wo der Mäher nicht hinkommt"""
	b.weich = 0.5 if duerr else 1.0
	b.nackt = 0.7 if duerr else 0.0
	var mehr := 1.7 if b.grob else 1.0                          # weniger, dafür breitere Halme
	for i in range(int((22 if not duerr else 13) / mehr)):
		var a := b.r.randf() * TAU
		var d := 0.2 * sqrt(b.r.randf())
		var p := Vector3(cos(a) * d * 1.5, -0.01, sin(a) * d)
		var h := b.r.randf_range(0.18, 0.42) * (0.8 + 0.1 * v)
		var k := GRUEN.lerp(Color(0.46, 0.54, 0.22), b.r.randf()) if not duerr else Color(0.6, 0.5, 0.31).lerp(Color(0.48, 0.38, 0.24), b.r.randf())
		if not duerr and b.r.randf() < 0.15:
			k = Color(0.62, 0.56, 0.32)
		var w := Vector3(cos(a), 0, sin(a)) * b.r.randf_range(0.02, 0.14) + Vector3(b.r.randf_range(-0.05, 0.05), 0, b.r.randf_range(-0.05, 0.05))
		b.blatt(p, p + w + Vector3(0, h, 0), b.r.randf_range(0.011, 0.018) * mehr, k, 1.0, Vector3(cos(a), 0.9, sin(a)).normalized(), 0.35)
		if duerr and i % 3 == 0:
			b.stiel(p + w + Vector3(0, h - 0.03, 0), p + w + Vector3(0, h + 0.05, 0), 0.01, Color(0.4, 0.29, 0.17))


static func _nessel(b: Bau, v: int) -> void:
	for i in range(6 + v):
		var p := Vector3(b.r.randf_range(-0.28, 0.28), 0, b.r.randf_range(-0.2, 0.2))
		var h := b.r.randf_range(0.38, 0.7)
		var o := p + Vector3(b.r.randf_range(-0.08, 0.08), h, b.r.randf_range(-0.08, 0.08))
		b.stiel(p, o, 0.006, Color(0.3, 0.38, 0.15))
		var n := 6
		for k in range(n):
			var t := (k + 1.3) / (n + 0.6)
			var q := p.lerp(o, t)
			for s in range(2):
				var a := k * PI / 2.0 + s * PI + i
				var l := lerpf(0.14, 0.055, t)
				b.blatt(q, q + Vector3(cos(a), -0.28, sin(a)).normalized() * l, l * 0.55, Color(0.2, 0.35, 0.12).lerp(Color(0.33, 0.46, 0.17), t), 1.0, Vector3.UP, 0.35)


static func _schilf(b: Bau, v: int) -> void:
	b.weich = 0.0                                                # steht auch im Winter
	b.nackt = 0.85
	for i in range(24 + 4 * v):
		var a := b.r.randf() * TAU
		var d := 0.62 * sqrt(b.r.randf())
		var p := Vector3(cos(a) * d * 1.4, -0.25, sin(a) * d)
		var h := b.r.randf_range(1.0, 1.75)
		var k := Color(0.42, 0.5, 0.2).lerp(Color(0.6, 0.58, 0.32), b.r.randf())
		var o := p + Vector3(b.r.randf_range(-0.14, 0.14), h + 0.25, b.r.randf_range(-0.14, 0.14))
		b.stiel(p, o, 0.009, k, 0.5)
		for s in range(2):
			var q := p.lerp(o, 0.28 + 0.28 * s + b.r.randf() * 0.1)
			var w := b.r.randf() * TAU
			b.blatt(q, q + Vector3(cos(w) * 0.2, b.r.randf_range(0.22, 0.45), sin(w) * 0.2), 0.036, k.darkened(0.08), 0.5, Vector3(cos(w), 0.8, sin(w)).normalized(), 0.4)
		if i % 7 == 0 and b.grob:
			b.stiel(o - Vector3(0, 0.17, 0), o, 0.02, Color(0.32, 0.2, 0.11), 0.0)
		elif i % 7 == 0:                                      # Rohrkolben
			var xf := Transform3D(Basis(), o - Vector3(0, 0.17, 0))
			b.dreh([[0.0, 0.0, Color(0.3, 0.18, 0.1, 0.0)], [0.016, 0.01, Color(0.32, 0.2, 0.11, 0.0)], [0.016, 0.13, Color(0.32, 0.2, 0.11, 0.0)], [0.0, 0.15, Color(0.3, 0.18, 0.1, 0.0)]], 6, xf)
		elif i % 7 in [1, 4]:                                 # Rispe
			for s in range(5 if not b.grob else 2):
				var w := s * 1.3
				b.blatt(o - Vector3(0, 0.03 * s, 0), o + Vector3(cos(w) * 0.06, 0.07 - 0.03 * s, sin(w) * 0.06), 0.018, Color(0.5, 0.4, 0.3), 0.5)


static func _wiese(b: Bau, v: int) -> void:
	"""Wiesenblumen in den Farben der Alpenblumen (boden_streu.gd FLOWER_COLS), dazu Blätter am Fuss"""
	var farben: Array = Streu.FLOWER_COLS[v]
	for i in range(9):
		var p := Vector3(b.r.randf_range(-0.38, 0.38), 0, b.r.randf_range(-0.38, 0.38))
		var o := p + Vector3(b.r.randf_range(-0.04, 0.04), b.r.randf_range(0.13, 0.32), b.r.randf_range(-0.04, 0.04))
		b.stiel(p, o, 0.0035, Color(0.34, 0.46, 0.2))
		for k in range(2):
			var a := k * PI + b.r.randf()
			b.blatt(p, p + Vector3(cos(a) * 0.07, b.r.randf_range(0.05, 0.13), sin(a) * 0.07), 0.02, Color(0.31, 0.46, 0.17).lerp(Color(0.42, 0.55, 0.24), b.r.randf()), 0.6)
		var f: Color = farben[i % farben.size()]
		var gross := f.get_luminance() > 0.5
		b.bluete(o, b.r.randf_range(0.026, 0.036) if gross else b.r.randf_range(0.02, 0.028), 8 if gross else 5, f, Color(0.88, 0.66, 0.1) if gross else f.lightened(0.3),
				Vector3(b.r.randf_range(-0.35, 0.35), 0, b.r.randf_range(-0.35, 0.35)), 0.2)


static func _fruehling(b: Bau, v: int) -> void:
	"""Krokusse oder Schlüsselblumen"""
	for i in range(8):
		var p := Vector3(b.r.randf_range(-0.3, 0.3), 0, b.r.randf_range(-0.3, 0.3))
		for k in range(4):
			var a := k * PI / 2.0 + b.r.randf()
			b.blatt(p, p + Vector3(cos(a) * 0.05, 0.07, sin(a) * 0.05), 0.014 if v == 0 else 0.035, Color(0.3, 0.46, 0.16), 0.5)
		var o := p + Vector3(b.r.randf_range(-0.02, 0.02), b.r.randf_range(0.07, 0.11) + 0.03 * v, b.r.randf_range(-0.02, 0.02))
		b.stiel(p, o, 0.004, Color(0.45, 0.54, 0.3))
		if v == 0:
			b.bluete(o, 0.032, 6, [Color(0.5, 0.3, 0.72), Color(0.88, 0.86, 0.9), Color(0.9, 0.68, 0.12)][b.r.randi() % 3], Color(0.9, 0.55, 0.1), Vector3.ZERO, 1.3)
		else:
			for k in range(3):
				var a := k * TAU / 3.0
				b.bluete(o + Vector3(cos(a) * 0.022, 0, sin(a) * 0.022), 0.018, 5, Color(0.93, 0.82, 0.25), Color(0.85, 0.6, 0.1), Vector3(cos(a), 0, sin(a)) * 0.7, 0.3)


static func _beetpflanze(b: Bau, art: String, v: int) -> void:
	"""eine Staude fürs Beet, 25 bis 38 cm"""
	var laub := Color(0.24, 0.4, 0.15)
	if art == "salat":
		for ring in range(3):
			for i in range(8):
				var a := TAU * i / 8.0 + ring * 0.4
				var l := 0.15 - 0.035 * ring
				b.blatt(Vector3(0, 0.01, 0), Vector3(cos(a) * l, 0.06 + 0.04 * ring, sin(a) * l), 0.1, Color(0.4, 0.58, 0.2).lightened(0.07 * ring), 0.0, Vector3.UP, 0.7)
		return
	var n := 6 if art == "tulpe" else 7
	for i in range(12 if not b.grob else 8):
		var a := b.r.randf() * TAU
		var d := b.r.randf_range(0.02, 0.1)
		var p := Vector3(cos(a) * d * 0.5, 0, sin(a) * d * 0.5)
		b.blatt(p, p + Vector3(cos(a) * 0.1, b.r.randf_range(0.1, 0.22), sin(a) * 0.1), 0.045 if art == "tulpe" else 0.05, laub.lerp(Color(0.34, 0.5, 0.2), b.r.randf()), 0.6)
	for i in range(n):
		var a := TAU * i / n + b.r.randf_range(-0.3, 0.3)
		var d := b.r.randf_range(0.03, 0.14)
		var o := Vector3(cos(a) * d, b.r.randf_range(0.22, 0.34), sin(a) * d)
		b.stiel(Vector3(o.x * 0.3, 0, o.z * 0.3), o, 0.005, laub)
		var neig := Vector3(cos(a), 0, sin(a)) * 0.35
		if art == "tulpe":
			b.bluete(o, 0.034, 6, [Color(0.8, 0.12, 0.1), Color(0.92, 0.72, 0.1), Color(0.85, 0.42, 0.55)][v], Color(0.2, 0.15, 0.1), neig * 0.3, 1.5)
		elif art == "aster":
			b.bluete(o, 0.034, 11, [Color(0.52, 0.34, 0.7), Color(0.78, 0.42, 0.14)][v], Color(0.85, 0.65, 0.12), neig, 0.15)
		elif v == 0:                                            # Margerite
			b.bluete(o, 0.04, 10, Color(0.9, 0.89, 0.84), Color(0.9, 0.68, 0.08), neig, 0.1)
		elif v == 1:                                            # Lavendel
			for k in range(5 if not b.grob else 3):
				var h := o + Vector3(0, 0.017 * k - 0.03, 0)
				b.bluete(h, 0.014, 3, Color(0.44, 0.34, 0.7), Color(0, 0, 0, 0), neig, 0.3)
		elif v == 2:                                            # Tagetes
			b.bluete(o, 0.036, 9, Color(0.9, 0.45, 0.06), Color(0.72, 0.25, 0.04), neig, 0.4)
			b.bluete(o + Vector3(0, 0.008, 0), 0.024, 7, Color(0.94, 0.58, 0.08), Color(0, 0, 0, 0), neig, 0.6)
		else:                                                   # Geranie: Dolde
			for k in range(5 if not b.grob else 3):
				var w := TAU * k / (5.0 if not b.grob else 3.0)
				b.bluete(o + Vector3(cos(w) * 0.026, 0.008 * (k % 2), sin(w) * 0.026), 0.024, 4, Color(0.82, 0.1, 0.14), Color(0, 0, 0, 0), Vector3(cos(w), 0, sin(w)) * 0.6, 0.2)


static func _erde(b: Bau) -> void:
	"""1 m Beet, 0,5 m tief, flach gewölbt; wird in der Länge gestreckt"""
	var k := Color(0.25, 0.18, 0.12, 0.0)
	var q := [[-0.27, -0.03], [-0.2, 0.05], [0.0, 0.075], [0.2, 0.05], [0.27, -0.03]]
	for i in range(4):
		for x in range(4):
			var p := []
			for e: Array in [[x, i], [x + 1, i], [x + 1, i + 1], [x, i + 1]]:
				p.append(Vector3(e[0] / 4.0 - 0.5, q[e[1]][1], q[e[1]][0]))
			var n: Vector3 = Vector3(0, 0.27, (float(q[i][0]) + float(q[i + 1][0])) * 0.3).normalized()
			b.dreieck([p[0], p[1], p[2]], [n, n, n], [k, k, k], 0.0)
			b.dreieck([p[0], p[2], p[3]], [n, n, n], [k, k, k], 0.0)


static func _topf(b: Bau, seg := 10) -> void:
	var t := Color(0.55, 0.35, 0.25, 0.0)
	b.dreh([[0.0, 0.0, t], [0.12, 0.0, t], [0.165, 0.25, t], [0.185, 0.25, t.lightened(0.05)], [0.185, 0.305, t.lightened(0.05)], [0.16, 0.305, t.darkened(0.1)],
			[0.155, 0.27, t.darkened(0.3)], [0.0, 0.285, Color(0.2, 0.14, 0.09, 0.0)]], seg, Transform3D())


static func _kanne(b: Bau) -> void:
	"""Giesskanne aus Zink"""
	var z := Color(0.5, 0.54, 0.56, 0.0)
	b.dreh([[0.0, 0.0, z], [0.1, 0.0, z.darkened(0.15)], [0.105, 0.02, z], [0.098, 0.03, z.darkened(0.1)], [0.095, 0.21, z], [0.102, 0.215, z.lightened(0.1)], [0.1, 0.225, z],
			[0.045, 0.255, z.darkened(0.1)], [0.0, 0.25, z.darkened(0.5)]], 14, Transform3D())
	b.rohr([Vector3(0.09, 0.05, 0), Vector3(0.2, 0.16, 0), Vector3(0.3, 0.29, 0)], 0.016, z, 7)
	b.dreh([[0.016, 0.0, z], [0.045, 0.045, z.lightened(0.05)], [0.0, 0.055, z.darkened(0.3)]], 9, Transform3D(Basis(Vector3.BACK, -0.85), Vector3(0.295, 0.28, 0)))
	var g := []
	for i in range(8):
		var a := lerpf(-0.5, PI * 0.95, i / 7.0)
		g.append(Vector3(-0.07 - 0.1 * sin(a), 0.21 - 0.1 * cos(a) + 0.03, 0))
	b.rohr(g, 0.009, z.darkened(0.1), 6)
	b.rohr([Vector3(0.06, 0.24, 0), Vector3(0.03, 0.33, 0), Vector3(-0.05, 0.345, 0), Vector3(-0.1, 0.33, 0)], 0.009, z.darkened(0.1), 6)
