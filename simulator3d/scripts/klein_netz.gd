extends RefCounted
## Kleine Objekte (Nr. haeuser-4): die Netze. Alles selbst gebaut, ohne Bilddatei; einmal gebaut, dann gemerkt.
## Steine, Strünke, Äste und Stämme kommen aus den vorhandenen Bausteinen (boden_streu.gd) und werden hier nur umgefärbt (_um), damit alles
## denselben Schattierer hat (shaders/klein.gdshader). Alles andere ist neu: Laub, Zapfen, Pilze, Kraut, Halme, Farn, Sträucher, Schilf,
## Wiesenblumen, Beete, Töpfe, Obstkiste, Heu, Bretter, Becher, Holzstapel.
## Zwei Fassungen ohne Sprung: jede Ecke trägt in CUSTOM0 ihren Ort in der groben Form. Zwischen MORPH_AB und MORPH_BIS m wandert sie dorthin
## (Nebensächliches schrumpft auf einen Punkt), danach zeichnet grob() nur noch die Hauptdreiecke an genau denselben Orten.
## Vertex-Farbe sRGB, Alpha = Höhe im Wind; UV.x = 1 Pflanze, 0 fest, UV.y = ohne Schnee. Kein Zufall der Szene: jede Art hat ihren festen Startwert.

const Streu = preload("res://scripts/boden_streu.gd")
const GRUEN := Color(0.27, 0.42, 0.14)
# Name -> [Anzahl Fassungen, Sichtweite m, Höhe m, wirft Schatten]
const ARTEN := {
	"kiesel": [3, 16.0, 0.12, false], "steine": [3, 34.0, 0.32, false], "rund": [3, 28.0, 0.2, false], "strunk": [1, 42.0, 0.5, true],
	"aeste": [2, 30.0, 0.19, false], "stamm": [1, 45.0, 0.58, true], "treibholz": [2, 42.0, 0.35, true], "zapfen": [2, 16.0, 0.07, false],
	"laub": [3, 30.0, 0.05, false], "altlaub": [2, 24.0, 0.04, false], "pilz": [3, 20.0, 0.14, false], "farn": [2, 36.0, 0.5, false],
	"kraut": [3, 21.0, 0.2, false], "halme": [3, 26.0, 0.42, false], "nessel": [2, 34.0, 0.7, false], "schilf": [2, 30.0, 1.9, false],
	"wiese": [4, 27.0, 0.38, false], "gaense": [2, 17.0, 0.07, false], "fruehling": [2, 26.0, 0.16, false], "duerr": [2, 28.0, 0.4, false],
	"tulpe": [3, 34.0, 0.4, false], "sommer": [4, 34.0, 0.38, false], "aster": [2, 34.0, 0.34, false], "salat": [1, 30.0, 0.16, false],
	"erde": [1, 42.0, 0.1, false], "randstein": [2, 32.0, 0.12, false], "topf": [1, 42.0, 0.34, true], "kanne": [1, 42.0, 0.36, true],
	"apfel": [1, 20.0, 0.08, false], "streu": [2, 24.0, 0.03, false], "moos": [2, 26.0, 0.07, false], "strauch": [3, 42.0, 0.52, true],
	"reisig": [2, 36.0, 0.5, false], "heu": [2, 28.0, 0.07, false], "kiste": [2, 42.0, 0.34, true], "becher": [3, 22.0, 0.11, false],
	"brett": [2, 36.0, 0.1, true], "holzstapel": [1, 45.0, 0.62, true]}
const MORPH_AB := 4.0
const MORPH_BIS := 7.0

static var _netze := {}
static var _mats := {}


const GROB := ["laub", "altlaub", "farn", "kraut", "halme", "nessel", "schilf", "wiese", "gaense", "fruehling", "duerr", "tulpe", "sommer", "aster",
		"salat", "strauch", "reisig", "heu"]


static func grob(art: String, v: int) -> ArrayMesh:
	"""dieselbe Pflanze für weiter weg: nur die Hauptdreiecke von netz(), dort wo sie ab MORPH_BIS m ohnehin stehen"""
	var key := "%s%dg" % [art, v]
	if not _netze.has(key):
		var fein := netz(art, v)
		var haupt: PackedByteArray = fein.get_meta("haupt")
		var arr := fein.surface_get_arrays(0)
		var fern: PackedFloat32Array = arr[Mesh.ARRAY_CUSTOM0]
		var b := Bau.new()
		for t in range(haupt.size()):
			if haupt[t] == 0:
				continue
			for i in range(t * 3, t * 3 + 3):
				b.ecke(Vector3(fern[i * 3], fern[i * 3 + 1], fern[i * 3 + 2]), arr[Mesh.ARRAY_NORMAL][i], arr[Mesh.ARRAY_COLOR][i], arr[Mesh.ARRAY_TEX_UV][i],
						Vector3(fern[i * 3], fern[i * 3 + 1], fern[i * 3 + 2]))
			b.haupt.append(1)
		_netze[key] = b.fertig()
	return _netze[key]


static func dreiecke(me: ArrayMesh) -> int:
	return me.surface_get_array_len(0) / 3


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
	return b.fertig()


static func mat(weit: float, noise: Texture2D) -> ShaderMaterial:
	var key := roundi(weit)
	if not _mats.has(key):
		var mt := ShaderMaterial.new()
		mt.shader = load("res://shaders/klein.gdshader")
		mt.set_shader_parameter("fade_far", weit)
		mt.set_shader_parameter("morph", Vector2(MORPH_AB, MORPH_BIS))
		_mats[key] = mt
	_mats[key].set_shader_parameter("noise_tex", noise)
	return _mats[key]


static func alle_mats() -> Array:
	return _mats.values()


# ---- Werkzeug -------------------------------------------------------------------------------------------------------------
class Bau:
	var v := PackedVector3Array()
	var n := PackedVector3Array()
	var c := PackedColorArray()
	var u := PackedVector2Array()
	var r := RandomNumberGenerator.new()
	var weich := 1.0                      # UV.x der Blätter und Stiele: 1 verschwindet im tiefen Schnee, 0,5 schaut noch heraus

	var nackt := 0.0                      # UV.y: so viel weniger Schnee bleibt daran hängen (Halme)
	var neben := false                    # was jetzt kommt, gibt es weiter weg nicht mehr (schrumpft auf seinen Anfang)
	var fern := PackedFloat32Array()      # CUSTOM0: derselbe Punkt in der groben Form
	var haupt := PackedByteArray()        # je Dreieck: 1 = auch in der groben Form

	func ecke(p: Vector3, nn: Vector3, cc: Color, uv: Vector2, f: Vector3) -> void:
		v.append(p)
		n.append(nn)
		c.append(cc)
		u.append(uv)
		fern.append_array([f.x, f.y, f.z])

	func dreieck(p: Array, nn: Array, cc: Array, pflanze: float, weg: Variant = null) -> void:
		"""Vorderseite dorthin, wohin die Normalen zeigen (Godot: im Uhrzeigersinn). weg: null = bleibt, drei Punkte = die grobe Form,
		ein Punkt = dorthin schrumpft es"""
		var f: Vector3 = ((p[2] as Vector3) - (p[0] as Vector3)).cross((p[1] as Vector3) - (p[0] as Vector3))
		var m: Vector3 = nn[0] + nn[1] + nn[2]
		if neben:
			weg = p[0]
		for i: int in ([0, 1, 2] if f.dot(m) >= 0.0 else [0, 2, 1]):
			ecke(p[i], (nn[i] as Vector3).normalized(), cc[i], Vector2(pflanze, nackt), p[i] if weg == null else (weg if weg is Vector3 else weg[i]))
		haupt.append(0 if weg is Vector3 else 1)

	func blatt(a: Vector3, spitze: Vector3, breit: float, farbe: Color, wind := 0.0, flach := Vector3.UP, mitte := 0.45, breit_fern := 0.0) -> void:
		"""ein Blatt aus zwei Dreiecken, weiter weg eines (so breit wie breit_fern, sonst wie nah); wind: Anteil der Höhe, der im Wind schwankt"""
		var d := spitze - a
		var q := d.cross(flach)
		q = (q if q.length() > 0.0001 else d.cross(Vector3.RIGHT)).normalized() * 0.5
		var b := a + d * mitte + flach * breit * 0.15
		var qf := q * 0.9 * (breit_fern if breit_fern > 0.0 else breit)
		var hell := farbe.lightened(0.12)
		for s: float in [-1.0, 1.0]:
			var p := [a, b + q * breit * s, spitze]
			var cc := []
			for i in range(3):
				var k: Color = [farbe.darkened(0.1), farbe, hell][i]
				cc.append(Color(k.r, k.g, k.b, maxf((p[i] as Vector3).y, 0.0) * wind))
			dreieck(p, [flach, flach, flach], cc, weich, [a + d * 0.25 + qf, a + d * 0.25 - qf, spitze] if s < 0.0 else spitze)

	func stiel(a: Vector3, b: Vector3, dick: float, farbe: Color, wind := 1.0, dick_fern := 0.0) -> void:
		var ca := Color(farbe.r * 0.8, farbe.g * 0.8, farbe.b * 0.8, maxf(a.y, 0.0) * wind)
		var cb := Color(farbe.r, farbe.g, farbe.b, maxf(b.y, 0.0) * wind)
		var q := Vector3(dick, 0, 0)
		var qf := Vector3(1, 0, 1) * (dick_fern if dick_fern > 0.0 else dick)
		dreieck([a - q, b, a + q], [Vector3.UP, Vector3.UP, Vector3.UP], [ca, cb, ca], weich, [a - qf, b, a + qf])
		q = Vector3(0, 0, dick)
		dreieck([a - q, b, a + q], [Vector3.UP, Vector3.UP, Vector3.UP], [ca, cb, ca], weich, a)

	func bluete(p: Vector3, rad: float, blaetter: int, farbe: Color, mitte: Color, neig: Vector3, kelch := 0.25) -> void:
		"""ein Dreieck je Blütenblatt, eines für die Mitte; weiter weg ein oder zwei grosse"""
		var o := (Vector3.UP + neig).normalized()
		var x := o.cross(Vector3.FORWARD).normalized()
		var z := x.cross(o)
		var w := p.y
		var gross := [0, blaetter / 2] if rad > 0.03 else [0]
		for i in range(blaetter):
			var a := TAU * i / blaetter
			var e := TAU * 0.4 / blaetter
			var l := p + (x * cos(a - e) + z * sin(a - e)) * rad + o * rad * kelch
			var t := p + (x * cos(a + e) + z * sin(a + e)) * rad + o * rad * kelch
			var f1 := Color(farbe.r, farbe.g, farbe.b, w)
			var f0 := farbe.darkened(0.15)
			f0.a = w
			var weg: Variant = p
			if i in gross:
				weg = []
				for k: float in [PI, -PI / 3.0, PI / 3.0]:
					weg.append(p + (x * cos(a + k) + z * sin(a + k)) * rad * 1.15 + o * rad * kelch * (0.6 + 0.1 * gross.find(i)))
			dreieck([p, l, t], [o, o, o], [f0, f1, f1], weich, weg)
		if mitte.a > 0.0:
			var m := Color(mitte.r, mitte.g, mitte.b, w)
			var q := []
			for i in range(3):
				var a := TAU * i / 3.0 + 0.5
				q.append(p + (x * cos(a) + z * sin(a)) * rad * 0.42 + o * rad * (kelch * 0.5 + 0.12))
			dreieck(q, [o, o, o], [m, m, m], weich, p)

	func dreh(profil: Array, seg: int, xf: Transform3D, rauh := 0.0) -> void:
		"""Drehkörper: profil = [[Radius, Höhe, Farbe], …] von unten nach oben"""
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

	func kiste(m: Vector3, g: Vector3, farbe: Color, dreh_ := Basis()) -> void:
		"""Quader: Mitte, Grösse"""
		for ax in range(3):
			for s: float in [-1.0, 1.0]:
				var nn := Vector3.ZERO
				nn[ax] = s
				var x := Vector3.ZERO
				x[(ax + 1) % 3] = g[(ax + 1) % 3] * 0.5
				var z := Vector3.ZERO
				z[(ax + 2) % 3] = g[(ax + 2) % 3] * 0.5
				var o := nn * g[ax] * 0.5
				var q := [m + dreh_ * (o - x - z), m + dreh_ * (o + x - z), m + dreh_ * (o + x + z), m + dreh_ * (o - x + z)]
				nn = dreh_ * nn
				dreieck([q[0], q[1], q[2]], [nn, nn, nn], [farbe, farbe, farbe], 0.0)
				dreieck([q[0], q[2], q[3]], [nn, nn, nn], [farbe, farbe, farbe], 0.0)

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
		arr[Mesh.ARRAY_CUSTOM0] = fern
		var me := ArrayMesh.new()
		me.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr, [], {}, Mesh.ARRAY_CUSTOM_RGB_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
		me.set_meta("haupt", haupt)
		return me


static func _um(quelle: Mesh, farbe: Callable, pflanze: float, lage := Transform3D()) -> ArrayMesh:
	"""ein vorhandenes Netz mit eigenen Farben; farbe(alte Farbe, Ort) -> Farbe"""
	var arr := quelle.surface_get_arrays(0)
	var v: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
	var ix: PackedInt32Array = arr[Mesh.ARRAY_INDEX] if arr[Mesh.ARRAY_INDEX] != null else PackedInt32Array(range(v.size()))
	var b := Bau.new()
	for i in ix:
		var p := lage * v[i]
		b.ecke(p, (lage.basis * (arr[Mesh.ARRAY_NORMAL][i] as Vector3)).normalized(), farbe.call(arr[Mesh.ARRAY_COLOR][i], p), Vector2(pflanze, 0.0), p)
	b.haupt.resize(ix.size() / 3)
	b.haupt.fill(1)
	return b.fertig()


static func _fest(k: Color, fuss := 0.55) -> Callable:
	"""Steine und Holz der vorhandenen Bausteine: dort ist Rot die Höhe über dem Boden, Blau die Schnittfläche"""
	return func(alt: Color, _p: Vector3) -> Color:
		var f := k.darkened((1.0 - alt.r) * fuss)
		if alt.b > 0.5:
			f = Color(0.62, 0.54, 0.42)
		return Color(f.r, f.g, f.b, 0.0)


# ---- die Arten ------------------------------------------------------------------------------------------------------------
static func _bauen(art: String, v: int) -> ArrayMesh:
	var b := Bau.new()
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
		"farn":
			_farn(b, v)
		"streu", "moos", "strauch", "reisig", "heu", "kiste", "becher", "brett", "holzstapel":
			_weitere(b, art, v)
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
	return b.fertig()


static func _stein(b: Bau, ort: Vector3, gross: Vector3, farbe: Color, buckel: float, fein: int) -> void:
	"""runder Stein (Kugel mit Rauschen, glatte Normalen), unten im Boden"""
	var d: Array = Streu._rock_pts(b.r, fein, Vector3.ONE, 0, buckel)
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
	for i in range(7 + v):
		var s := b.r.randf_range(0.1, 0.19) if i < 2 else b.r.randf_range(0.035, 0.085)
		var a := b.r.randf() * TAU
		var d := b.r.randf_range(0.0, 0.25) if i < 1 else b.r.randf_range(0.18, 0.75)
		_stein(b, Vector3(cos(a) * d, s * 0.18, sin(a) * d), Vector3(s * b.r.randf_range(1.0, 1.35), s * b.r.randf_range(0.5, 0.75), s), farben[b.r.randi() % 5], 0.1, 0)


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
	for i in range(22 if not duerr else 13):
		b.neben = i % 5 in [1, 3]                                # weiter weg weniger, dafür breitere Halme
		var a := b.r.randf() * TAU
		var d := 0.2 * sqrt(b.r.randf())
		var p := Vector3(cos(a) * d * 1.5, -0.01, sin(a) * d)
		var h := b.r.randf_range(0.18, 0.42) * (0.8 + 0.1 * v)
		var k := GRUEN.lerp(Color(0.46, 0.54, 0.22), b.r.randf()) if not duerr else Color(0.6, 0.5, 0.31).lerp(Color(0.48, 0.38, 0.24), b.r.randf())
		if not duerr and b.r.randf() < 0.15:
			k = Color(0.62, 0.56, 0.32)
		var w := Vector3(cos(a), 0, sin(a)) * b.r.randf_range(0.02, 0.14) + Vector3(b.r.randf_range(-0.05, 0.05), 0, b.r.randf_range(-0.05, 0.05))
		b.blatt(p, p + w + Vector3(0, h, 0), b.r.randf_range(0.011, 0.018), k, 1.0, Vector3(cos(a), 0.9, sin(a)).normalized(), 0.35, 0.025)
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
			b.neben = k % 2 == 1
			var t := (k + 1.3) / (n + 0.6)
			var q := p.lerp(o, t)
			for s in range(2):
				var a := k * PI / 2.0 + s * PI + i
				var l := lerpf(0.14, 0.055, t)
				b.blatt(q, q + Vector3(cos(a), -0.28, sin(a)).normalized() * l, l * 0.55, Color(0.2, 0.35, 0.12).lerp(Color(0.33, 0.46, 0.17), t), 1.0, Vector3.UP, 0.35, l * 0.8)
		b.neben = false


static func _schilf(b: Bau, v: int) -> void:
	b.weich = 0.0                                                # steht auch im Winter
	b.nackt = 0.85
	for i in range(20 + 3 * v):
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
		if i % 7 == 0:                                        # Rohrkolben
			b.stiel(o - Vector3(0, 0.17, 0), o, 0.004, Color(0.32, 0.2, 0.11), 0.0, 0.017)
			b.neben = true
			var xf := Transform3D(Basis(), o - Vector3(0, 0.17, 0))
			b.dreh([[0.0, 0.0, Color(0.3, 0.18, 0.1, 0.0)], [0.016, 0.01, Color(0.32, 0.2, 0.11, 0.0)], [0.016, 0.13, Color(0.32, 0.2, 0.11, 0.0)], [0.0, 0.15, Color(0.3, 0.18, 0.1, 0.0)]], 4, xf)
			b.neben = false
		elif i % 7 in [1, 4]:                                 # Rispe
			for s in range(3):
				var w := s * 2.1
				b.neben = s > 1
				b.blatt(o - Vector3(0, 0.03 * s, 0), o + Vector3(cos(w) * 0.06, 0.07 - 0.03 * s, sin(w) * 0.06), 0.018, Color(0.5, 0.4, 0.3), 0.5)
			b.neben = false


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
	for i in range(12):
		b.neben = i % 3 == 2
		var a := b.r.randf() * TAU
		var d := b.r.randf_range(0.02, 0.1)
		var p := Vector3(cos(a) * d * 0.5, 0, sin(a) * d * 0.5)
		b.blatt(p, p + Vector3(cos(a) * 0.1, b.r.randf_range(0.1, 0.22), sin(a) * 0.1), 0.045 if art == "tulpe" else 0.05, laub.lerp(Color(0.34, 0.5, 0.2), b.r.randf()), 0.6)
	b.neben = false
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
			for k in range(5):
				b.neben = k % 2 == 1
				var h := o + Vector3(0, 0.017 * k - 0.03, 0)
				b.bluete(h, 0.014, 3, Color(0.44, 0.34, 0.7), Color(0, 0, 0, 0), neig, 0.3)
		elif v == 2:                                            # Tagetes
			b.bluete(o, 0.036, 9, Color(0.9, 0.45, 0.06), Color(0.72, 0.25, 0.04), neig, 0.4)
			b.bluete(o + Vector3(0, 0.008, 0), 0.024, 7, Color(0.94, 0.58, 0.08), Color(0, 0, 0, 0), neig, 0.6)
		else:                                                   # Geranie: Dolde
			for k in range(5):
				b.neben = k % 2 == 1
				var w := TAU * k / 5.0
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


static func _farn(b: Bau, v: int) -> void:
	"""gebogene Wedel mit Fiedern; weiter weg je Wedel zwei breite Blätter"""
	for i in range(9 + v):
		var a := TAU * i / (9.0 + v) + b.r.randf_range(-0.22, 0.22)
		var d := Vector3(cos(a), 0, sin(a))
		var q := Vector3(-sin(a), 0, cos(a))
		var lang := b.r.randf_range(0.42, 0.66)
		var hoch := b.r.randf_range(0.27, 0.42)
		var g := Color(0.25, 0.37, 0.11).lerp(Color(0.36, 0.45, 0.15), b.r.randf())
		var wo := func(f: float) -> Vector3: return d * lang * f + Vector3(0, hoch * sin(minf(f * 2.3, 2.75)), 0)
		b.blatt(wo.call(0.02), wo.call(0.58), 0.014, g.darkened(0.15), 0.5, Vector3.UP, 0.7, 0.14)
		b.blatt(wo.call(0.42), wo.call(1.0), 0.012, g, 0.5, Vector3.UP, 0.25, 0.15)
		b.neben = true
		for k in range(11):
			var f := 0.08 + k * 0.082
			var p: Vector3 = wo.call(f)
			var p2: Vector3 = wo.call(f + 0.06)
			var br := 0.135 * sin(clampf(f * 1.05 + 0.14, 0.0, 1.0) * PI) * lang / 0.6
			for s: float in [-1.0, 1.0]:
				var sp := p2 + q * s * br + d * 0.04 - Vector3(0, br * 0.35, 0)
				var c := g.lightened(0.1 * f)
				c.a = p.y * 0.5
				var nn := (Vector3.UP + d * 0.25).normalized()
				b.dreieck([p, sp, p2], [nn, nn, nn], [c, c.lightened(0.06), c], 1.0)
		b.neben = false


static func _weitere(b: Bau, art: String, v: int) -> void:
	match art:
		"streu":                                                # Waldboden: einzelne Nadeln und Blattstücke, weit verteilt, je ein Dreieck
			for i in range(44):
				var a := b.r.randf() * TAU
				var d := 1.25 * sqrt(b.r.randf())
				var p := Vector3(cos(a) * d, b.r.randf_range(0.008, 0.018), sin(a) * d)
				var w := b.r.randf() * TAU
				var l := b.r.randf_range(0.025, 0.055)
				var x := Vector3(cos(w), 0, sin(w)) * l
				var z := Vector3(-sin(w), 0, cos(w)) * l * (0.16 if (i + v) % 3 == 0 else 0.42)
				var k: Color = [Color(0.4, 0.34, 0.25), Color(0.34, 0.29, 0.22), Color(0.47, 0.4, 0.3), Color(0.36, 0.34, 0.23)][b.r.randi() % 4]
				k.a = 0.0
				b.dreieck([p - x - z, p - x * 0.3 + z, p + x], [Vector3.UP, Vector3.UP, Vector3.UP], [k, k, k], 1.0)
		"moos":                                                 # flache Polster, am Rand im Boden
			for i in range(4 + v):
				var a := b.r.randf() * TAU
				var d := b.r.randf_range(0.1, 0.5)
				var m := Vector3(cos(a) * d, b.r.randf_range(0.03, 0.055), sin(a) * d)
				var rad := b.r.randf_range(0.14, 0.3)
				var k := Color(0.33, 0.41, 0.19, 0.0).lerp(Color(0.4, 0.47, 0.23, 0.0), b.r.randf())
				var ring := []
				for j in range(8):
					var w := TAU * j / 8.0
					var rr := rad * b.r.randf_range(0.65, 1.15)
					ring.append(Vector3(m.x + cos(w) * rr, -0.012, m.z + sin(w) * rr))
				for j in range(8):
					var n0 := ((ring[j] as Vector3) - m + Vector3(0, rad * 1.4, 0)).normalized()
					var n1 := ((ring[(j + 1) % 8] as Vector3) - m + Vector3(0, rad * 1.4, 0)).normalized()
					b.dreieck([m, ring[j], ring[(j + 1) % 8]], [Vector3.UP, n0, n1], [k.lightened(0.05), k.darkened(0.1), k.darkened(0.1)], 0.3)
		"strauch", "reisig":                                    # niedriger Strauch, 45 bis 52 cm; Reisig = derselbe im Winter
			var kahl := art == "reisig"
			b.weich = 0.0 if kahl else 0.35
			b.nackt = 0.6 if kahl else 0.0
			var laub: Color = [Color(0.25, 0.37, 0.15), Color(0.33, 0.42, 0.16), Color(0.23, 0.36, 0.2)][v]
			for i in range(11):                                   # Äste
				var a := TAU * i / 11.0 + b.r.randf_range(-0.2, 0.2)
				var o := Vector3(cos(a) * b.r.randf_range(0.08, 0.3), b.r.randf_range(0.28, 0.46), sin(a) * b.r.randf_range(0.08, 0.3))
				b.neben = not kahl
				b.stiel(Vector3(o.x * 0.15, -0.01, o.z * 0.15), o, 0.008, Color(0.36, 0.28, 0.2), 0.2, 0.01)
				if kahl:
					b.neben = i % 2 == 1
					for s: float in [-0.7, 0.8]:
						b.stiel(o * Vector3(0.7, 0.65, 0.7), o * Vector3(0.7, 0.65, 0.7) + Vector3(cos(a + s) * 0.12, 0.13, sin(a + s) * 0.12), 0.005, Color(0.4, 0.31, 0.22), 0.2)
			b.neben = false
			if not kahl:
				for i in range(64):                                 # Blätter auf einer Halbkugel, innen dunkler
					b.neben = i % 2 == 1
					var w := b.r.randf() * TAU
					var h := b.r.randf_range(0.02, 1.0)
					var rr := sqrt(1.0 - h * h * 0.9) * b.r.randf_range(0.75, 1.0)
					var aus := Vector3(cos(w) * rr, h, sin(w) * rr)
					var p := Vector3(aus.x * 0.31, 0.05 + aus.y * 0.37, aus.z * 0.31)
					var t := (aus + Vector3(b.r.randf_range(-0.7, 0.7), 0.35, b.r.randf_range(-0.7, 0.7))).normalized()
					b.blatt(p, p + t * 0.1, 0.06, laub.darkened(0.25 * (1.0 - h)).lerp(laub.lightened(0.15), b.r.randf() * 0.6), 0.25, (aus + Vector3(0, 0.8, 0)).normalized(), 0.5, 0.15)
				b.neben = false
				if v == 1:                                          # einer blüht
					for i in range(12):
						var w := i * 2.4
						var h := 0.35 + 0.6 * fposmod(i * 0.37, 1.0)
						var rr := sqrt(1.0 - h * h * 0.9)
						b.bluete(Vector3(cos(w) * rr * 0.33, 0.08 + h * 0.38, sin(w) * rr * 0.33), 0.026, 5, Color(0.9, 0.84, 0.86), Color(0.85, 0.7, 0.3), Vector3(cos(w), 0, sin(w)) * 0.8)
		"heu":                                                  # verstreute Halme
			for i in range(34):
				b.neben = i % 3 == 2
				var a := b.r.randf() * TAU
				var d := 0.6 * sqrt(b.r.randf()) * b.r.randf_range(0.4, 1.0)
				var p := Vector3(cos(a) * d, b.r.randf_range(0.006, 0.05) * (1.0 - d), sin(a) * d)
				var w := b.r.randf() * TAU
				var l := b.r.randf_range(0.14, 0.3)
				b.blatt(p, p + Vector3(cos(w) * l, b.r.randf_range(-0.004, 0.015), sin(w) * l), 0.011, Color(0.64, 0.57, 0.4).lerp(Color(0.54, 0.48, 0.34), b.r.randf()), 0.0, Vector3.UP, 0.5, 0.019)
		"kiste":                                                # Obstkiste aus Latten, mit Äpfeln oder leer
			var h := Color(0.6, 0.49, 0.34, 0.0)
			for x: float in [-0.25, 0.25]:
				for z: float in [-0.155, 0.155]:
					b.kiste(Vector3(x * 0.94, 0.135, z * 0.9), Vector3(0.028, 0.27, 0.028), h.darkened(0.12))
			for k in range(3):
				var y := 0.05 + 0.09 * k
				for s: float in [-1.0, 1.0]:
					b.kiste(Vector3(0, y, 0.155 * s), Vector3(0.52, 0.066, 0.012), h.darkened(0.06 * k))
					b.kiste(Vector3(0.255 * s, y, 0), Vector3(0.012, 0.066, 0.31), h.darkened(0.06 * (2 - k)))
			b.kiste(Vector3(0, 0.02, 0), Vector3(0.5, 0.014, 0.3), h.darkened(0.3))
			if v == 0:
				for i in range(15):
					var c: Color = [Color(0.66, 0.14, 0.09), Color(0.62, 0.5, 0.14), Color(0.6, 0.22, 0.1)][i % 3]
					_stein(b, Vector3(-0.2 + 0.1 * (i % 5), 0.235 + 0.018 * ((i * 7) % 3), -0.1 + 0.1 * (i / 5)), Vector3(0.05, 0.047, 0.05), c, 0.02, 0)
		"becher":
			var weiss := Color(0.72, 0.71, 0.68, 0.0)
			for i in range(2 + v):
				var p := Vector3(b.r.randf_range(-0.5, 0.5), 0.036, b.r.randf_range(-0.5, 0.5))
				var k: Color = [weiss, Color(0.66, 0.2, 0.16, 0.0), Color(0.3, 0.45, 0.6, 0.0)][(i + v) % 3]
				var steht := i == 0 and v == 1
				var xf := Transform3D(Basis(Vector3.UP, b.r.randf() * TAU) * (Basis() if steht else Basis(Vector3.BACK, PI / 2.0 - 0.1)), p if not steht else p * Vector3(1, 0, 1))
				b.dreh([[0.0, 0.002, k], [0.026, 0.0, k], [0.037, 0.1, k.lightened(0.08)], [0.033, 0.1, k], [0.024, 0.012, k.darkened(0.4)], [0.0, 0.012, k.darkened(0.45)]], 8, xf)
			for i in range(2):                                    # Papierserviette
				var p := Vector3(b.r.randf_range(-0.6, 0.6), 0.014, b.r.randf_range(-0.6, 0.6))
				b.blatt(p, p + Vector3(0.1, 0.012, 0.06), 0.12, weiss, 0.0, Vector3.UP, 0.5)
		"brett":
			for i in range(2 + v):
				var w := 0.25 * (i - 1) + b.r.randf_range(-0.08, 0.08)
				var h := Color(0.6, 0.5, 0.36, 0.0).darkened(0.08 * i)
				b.kiste(Vector3(0.1 * i, 0.015 + 0.028 * i, 0.14 * (i - 1)), Vector3(1.5 - 0.2 * i, 0.027, 0.14), h, Basis(Vector3.UP, w))
		"holzstapel":                                           # 1,3 m lang, gut 30 cm tief, an eine Wand
			for reihe in range(5):
				for k in range(10 - reihe % 2):
					var rad := b.r.randf_range(0.05, 0.062)
					var h := Color(0.4, 0.33, 0.25, 0.0).lerp(Color(0.5, 0.42, 0.32, 0.0), b.r.randf())
					var schnitt := Color(0.66, 0.54, 0.37, 0.0).darkened(b.r.randf() * 0.15)
					var xf := Transform3D(Basis(Vector3.RIGHT, PI / 2.0), Vector3(-0.58 + k * 0.128 + 0.064 * (reihe % 2), 0.06 + reihe * 0.11, -0.16 + b.r.randf_range(-0.015, 0.015)))
					b.dreh([[rad, 0.0, h], [rad, 0.32, h]], 6, xf)
					b.dreh([[rad, 0.32, schnitt], [0.0, 0.322, schnitt.darkened(0.1)]], 6, xf)
