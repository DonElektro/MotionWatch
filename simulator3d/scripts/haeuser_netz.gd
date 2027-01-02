extends RefCounted
## Häuser (Nr. haeuser-1): Baukasten für schöne Gebäude aus EINEM Netz (ein Zeichenaufruf je Haus, dazu einer für klares Glas).
## Jede Fläche kennt ihre Art (Bretter, Bruchstein, Putz, Ziegel, Fenster …), Muster und Relief zeichnet shaders/haeuser.gdshader.
## Masse in Metern, vorn = +z, Boden = y 0 (wie bib_objekte.gd). stufe: 2 = nah, 1 = mittel, 0 = fern und leichte Fassung.
## wand() schneidet Öffnungen aus einer Wand (auch unter einem Giebel) und baut die Leibung; fenster() und tuer() füllen sie.

enum { GLATT, BRETTER, STEIN, PUTZ, ZIEGEL, FENSTER, BALKEN, SCHNEE, BLECH, LAUB, KIES, FLIESEN }

const SCHATTIERER = preload("res://shaders/haeuser.gdshader")

var stufe := 2
var saat := 0.0
var innen := false                              # im Raum: dort liegt kein Schnee und es wird nicht nass (UV2.x + 100)
var _v := PackedVector3Array()
var _n := PackedVector3Array()
var _u := PackedVector2Array()
var _w := PackedVector2Array()
var _c := PackedColorArray()
var _gv := PackedVector3Array()                # klares Glas (begehbare Räume)
var _gn := PackedVector3Array()
var _zaehler := 0
static var _stoff: ShaderMaterial
static var _leicht: Shader                       # derselbe Schattierer mit EINFACH
static var _glas: StandardMaterial3D


func _init(stufe_ := 2, saat_ := 0.0) -> void:
	stufe = stufe_
	saat = saat_


static func stoff() -> ShaderMaterial:
	if _stoff == null:
		_stoff = ShaderMaterial.new()
		_stoff.shader = SCHATTIERER
	return _stoff


static func einfach(an: bool) -> void:
	"""leichte Fassung: ein eigener, kurzer Schattierer (ein Schalter im grossen spart auf schwacher Grafik nichts)"""
	if an and _leicht == null:
		_leicht = Shader.new()
		_leicht.code = SCHATTIERER.code.replace("shader_type spatial;", "shader_type spatial;\n#define EINFACH").replace("render_mode cull_disabled;", "render_mode cull_back;")
	var soll: Shader = _leicht if an else SCHATTIERER
	if stoff().shader != soll:
		stoff().shader = soll


static func glas() -> StandardMaterial3D:
	if _glas == null:
		_glas = StandardMaterial3D.new()
		_glas.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		_glas.albedo_color = Color(0.72, 0.84, 0.88, 0.16)
		_glas.roughness = 0.05
		_glas.metallic_specular = 0.8
		_glas.cull_mode = BaseMaterial3D.CULL_DISABLED
	return _glas


func zahl() -> float:
	"""eine feste Zufallszahl 0 … 1 je Aufruf (gleiches Haus = gleiches Bild)"""
	_zaehler += 1
	return fposmod(sin(_zaehler * 12.9898 + saat * 78.233) * 43758.5453, 1.0)


static func f(c) -> Color:
	return c if typeof(c) == TYPE_COLOR else Color.html("#" + str(c))


# ---- Grundformen ------------------------------------------------------------------------------------------------------
func dreieck(art: int, p: Array, nn: Array, uv: Array, cc: Array, z: float) -> void:
	var o := [0, 1, 2]
	if (p[1] - p[0]).cross(p[2] - p[0]).dot(nn[0] + nn[1] + nn[2]) > 0.0:
		o = [0, 2, 1]
	for i in o:
		_v.append(p[i])
		_n.append(nn[i])
		_u.append(uv[i])
		_w.append(Vector2(art + (100 if innen else 0), z))
		_c.append(cc[i])


func viereck(art: int, p: Array, n: Vector3, uv: Array, cc: Array, z: float) -> void:
	dreieck(art, [p[0], p[1], p[2]], [n, n, n], [uv[0], uv[1], uv[2]], [cc[0], cc[1], cc[2]], z)
	dreieck(art, [p[0], p[2], p[3]], [n, n, n], [uv[0], uv[2], uv[3]], [cc[0], cc[2], cc[3]], z)


func kiste(art: int, mitte: Vector3, g: Vector3, col, b := Basis(), ohne := []) -> void:
	"""ein Quader; die Faser läuft bei Balken längs; ohne = weggelassene Seiten («x+», «y-» …)"""
	var h := g * 0.5
	var farbe := f(col)
	var z := zahl()
	var lang := 0
	if g.y > g[lang]:
		lang = 1
	if g.z > g[lang]:
		lang = 2
	for ax in range(3):
		for s in [-1.0, 1.0]:
			if ("xyz"[ax] + ("+" if s > 0.0 else "-")) in ohne:
				continue
			var n := Vector3.ZERO
			n[ax] = s
			var iu: int = [2, 0, 0][ax]
			var iv: int = [1, 2, 1][ax]
			if art == BALKEN and lang == iv:
				var t := iu
				iu = iv
				iv = t
			var ecken := []
			var uv := []
			for e in [[-1, -1], [1, -1], [1, 1], [-1, 1]]:
				var q := n * h[ax]
				q[iu] = e[0] * h[iu]
				q[iv] = e[1] * h[iv]
				ecken.append(mitte + b * q)
				uv.append(Vector2(q[iu] + (z * 7.0 if art == BALKEN else mitte[iu]), q[iv] + (z * 3.0 if art == BALKEN else mitte[iv])))
			viereck(art, ecken, b * n, uv, [farbe, farbe, farbe, farbe], z)


func stange(art: int, a: Vector3, b: Vector3, r: float, col, ecken := 0, r2 := -1.0) -> void:
	"""ein runder Stab von a nach b"""
	var n: int = ecken if ecken > 0 else [4, 6, 10][stufe]
	if r2 < 0.0:
		r2 = r
	var d := (b - a).normalized()
	var u := d.cross(Vector3.UP if absf(d.y) < 0.9 else Vector3.RIGHT).normalized()
	var w := d.cross(u)
	var c := f(col)
	var z := zahl()
	var L := a.distance_to(b)
	for i in range(n):
		var q0 := u * cos(TAU * i / n) + w * sin(TAU * i / n)
		var q1 := u * cos(TAU * (i + 1) / n) + w * sin(TAU * (i + 1) / n)
		var v0: float = TAU * r * i / n
		var v1: float = TAU * r * (i + 1) / n
		dreieck(art, [a + q0 * r, a + q1 * r, b + q1 * r2], [q0, q1, q1], [Vector2(0, v0), Vector2(0, v1), Vector2(L, v1)], [c, c, c], z)
		if r2 > 0.001:
			dreieck(art, [a + q0 * r, b + q1 * r2, b + q0 * r2], [q0, q1, q0], [Vector2(0, v0), Vector2(L, v1), Vector2(L, v0)], [c, c, c], z)
			dreieck(art, [b, b + q0 * r2, b + q1 * r2], [d, d, d], [Vector2(), Vector2(), Vector2()], [c, c, c], z)
		dreieck(art, [a, a + q0 * r, a + q1 * r], [-d, -d, -d], [Vector2(), Vector2(), Vector2()], [c, c, c], z)


func kugel(art: int, mitte: Vector3, r: Vector3, col, n := 7, k := 4) -> void:
	"""ein rundes Stück (Laub, Blüte, Kissen)"""
	var c := f(col)
	var z := zahl()
	for j in range(k):
		for i in range(n):
			var p := []
			var q := []
			var uv := []
			for e in [[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]]:
				var a: float = PI * e[1] / k - PI / 2.0
				var b: float = TAU * e[0] / n
				var d := Vector3(cos(b) * cos(a), sin(a), sin(b) * cos(a))
				p.append(mitte + d * r)
				q.append((d / r).normalized())
				uv.append(Vector2(b * r.x, a * r.y) + Vector2(z, z) * 5.0)
			dreieck(art, [p[0], p[1], p[2]], [q[0], q[1], q[2]], [uv[0], uv[1], uv[2]], [c, c, c], z)
			dreieck(art, [p[0], p[2], p[3]], [q[0], q[2], q[3]], [uv[0], uv[2], uv[3]], [c, c, c], z)


func scheibe(a: Vector3, b: Vector3, c: Vector3, d: Vector3) -> void:
	"""klares Glas, von beiden Seiten"""
	var n := (b - a).cross(d - a).normalized()
	for p in [a, b, c, a, c, d]:
		_gv.append(p)
		_gn.append(n)


# ---- Wand mit Öffnungen -----------------------------------------------------------------------------------------------
func wand(art: int, t: Transform3D, breit: float, oben: Callable, loecher: Array, col, tief := 0.18, hoch := false, unten := 0.0, giebel := false, leibung = null) -> void:
	"""eine Wand in der Ebene t (x = nach rechts, y = hoch, z = nach aussen, Ursprung unten in der Mitte). oben(x) = Höhe der
	Oberkante; loecher = [[x0, y0, x1, y1], …]; hoch = Bretter senkrecht. Unter dem Dach wird sie dunkler (Schatten)."""
	var xs := [-breit / 2.0, breit / 2.0]
	if giebel:
		xs.append(0.0)
	for l in loecher:
		xs.append(l[0])
		xs.append(l[2])
	xs.sort()
	var hell := f(col)
	var n := t.basis.z.normalized()
	var z := zahl()
	for i in range(xs.size() - 1):
		var x0: float = xs[i]
		var x1: float = xs[i + 1]
		if x1 - x0 < 0.002:
			continue
		var xm := (x0 + x1) / 2.0
		var hier := loecher.filter(func(l): return l[0] < xm and l[2] > xm)
		hier.sort_custom(func(p, q): return p[1] < q[1])
		var y := unten
		for l in hier:
			if l[1] - y > 0.002:
				_feld(art, t, x0, x1, y, y, l[1], l[1], oben, hell, n, z, hoch)
			y = l[3]
		_feld(art, t, x0, x1, y, y, oben.call(x0), oben.call(x1), oben, hell, n, z, hoch)
	if tief > 0.0 and stufe > 0:
		var lc := f(leibung) if leibung != null else hell.darkened(0.12)
		var la := art if art == PUTZ or art == STEIN else BALKEN
		for l in loecher:
			var e := [Vector3(l[0], l[1], 0), Vector3(l[2], l[1], 0), Vector3(l[2], l[3], 0), Vector3(l[0], l[3], 0)]
			for k in range(4):
				var p0: Vector3 = e[k]
				var p1: Vector3 = e[(k + 1) % 4]
				var innen := (Vector3((l[0] + l[2]) / 2.0, (l[1] + l[3]) / 2.0, 0) - (p0 + p1) / 2.0)
				innen = Vector3(signf(innen.x), 0, 0) if absf(p0.x - p1.x) < 0.001 else Vector3(0, signf(innen.y), 0)
				var L := p0.distance_to(p1)
				viereck(la, [t * p0, t * p1, t * (p1 - Vector3(0, 0, tief)), t * (p0 - Vector3(0, 0, tief))], t.basis * innen,
						[Vector2(0, 0), Vector2(L, 0), Vector2(L, tief), Vector2(0, tief)], [lc, lc, lc.darkened(0.25), lc.darkened(0.25)], z)


func _feld(art: int, t: Transform3D, x0: float, x1: float, u0: float, u1: float, o0: float, o1: float, oben: Callable, c: Color, n: Vector3, z: float, hoch: bool) -> void:
	var g0: float = oben.call(x0) - 0.55
	var g1: float = oben.call(x1) - 0.55
	var teile := [[u0, u1, o0, o1]]
	if u0 < g0 - 0.01 and u1 < g1 - 0.01 and o0 > g0 + 0.01 and o1 > g1 + 0.01 and stufe > 0:
		teile = [[u0, u1, g0, g1], [g0, g1, o0, o1]]
	for q in teile:
		if q[2] - q[0] < 0.002 and q[3] - q[1] < 0.002:
			continue
		var p := [Vector3(x0, q[0], 0), Vector3(x1, q[1], 0), Vector3(x1, q[3], 0), Vector3(x0, q[2], 0)]
		var e := []
		var uv := []
		var cc := []
		for v in p:
			e.append(t * v)
			uv.append(Vector2(v.y, v.x) if hoch else Vector2(v.x, v.y))
			cc.append(c.darkened(0.34 * clampf(1.0 - (float(oben.call(v.x)) - v.y) / 0.55, 0.0, 1.0)) if stufe > 0 else c)
		viereck(art, e, n, uv, cc, z)


# ---- Fenster und Türen ------------------------------------------------------------------------------------------------
func fenster(t: Transform3D, x: float, y: float, b: float, h: float, o := {}) -> Array:
	"""ein Fenster mit Mitte x, Unterkante y; gibt das Loch für wand() zurück. o: rahmen, laden (Farbe), sprossen [quer, hoch],
	blumen, sims, tief, klar (echtes Glas), licht 0 … 1, einfass (Farbe)"""
	var tief := float(o.get("tief", 0.14))
	var ra := f(o.get("rahmen", "f0ebe0"))
	var g := t.basis
	var ort := func(px, py, pz): return t * Vector3(x + px, y + py, pz)
	var z := zahl()
	var hin := -tief if stufe > 0 else 0.012
	var fb := Color(b / 4.0, h / 4.0, float(o.get("licht", 0.7)))
	if bool(o.get("klar", false)):
		scheibe(ort.call(-b / 2, 0, hin), ort.call(b / 2, 0, hin), ort.call(b / 2, h, hin), ort.call(-b / 2, h, hin))
	else:
		viereck(FENSTER, [ort.call(-b / 2, 0, hin), ort.call(b / 2, 0, hin), ort.call(b / 2, h, hin), ort.call(-b / 2, h, hin)], g.z,
				[Vector2(0, 0), Vector2(b, 0), Vector2(b, h), Vector2(0, h)], [fb, fb, fb, fb], z)
	var r := 0.065
	if stufe > 0:
		for e in [[0, r / 2, b, r], [0, h - r / 2, b, r], [-b / 2 + r / 2, h / 2, r, h - 2 * r], [b / 2 - r / 2, h / 2, r, h - 2 * r]]:
			kiste(BALKEN, ort.call(e[0], e[1], hin + 0.03), Vector3(e[2], e[3], 0.07), ra, g)
		var sp: Array = o.get("sprossen", [1, 1])
		for i in range(int(sp[0])):
			kiste(BALKEN, ort.call(0, h * (i + 1.0) / (sp[0] + 1.0), hin + 0.022), Vector3(b - 2 * r, 0.032, 0.04), ra, g)
		for i in range(int(sp[1])):
			var dick := 0.075 if int(sp[1]) % 2 == 1 and i == int(sp[1]) / 2 else 0.032
			kiste(BALKEN, ort.call(-b / 2 + b * (i + 1.0) / (sp[1] + 1.0), h / 2, hin + 0.026), Vector3(dick, h - 2 * r, 0.05), ra, g)
	if o.has("einfass"):                                       # Einfassung auf der Wand
		var ec := f(o["einfass"])
		for e in [[0, h + 0.05, b + 0.24, 0.12], [-b / 2 - 0.06, h / 2, 0.12, h], [b / 2 + 0.06, h / 2, 0.12, h]]:
			kiste(BALKEN, ort.call(e[0], e[1], 0.02), Vector3(e[2], e[3], 0.05), ec, g)
	if bool(o.get("sims", true)):
		kiste(BALKEN, ort.call(0, -0.03, 0.045), Vector3(b + 0.2, 0.06, 0.15), o.get("simsfarbe", ra), g)
	if o.has("laden"):
		_laden(t, x, y, b, h, f(o["laden"]))
	if bool(o.get("blumen", false)):
		blumenkasten(t * Transform3D(Basis(), Vector3(x, y - 0.17, 0.16)), b * 0.98)
	return [x - b / 2, y, x + b / 2, y + h]


func _laden(t: Transform3D, x: float, y: float, b: float, h: float, col: Color) -> void:
	"""zwei offene Fensterläden mit Rahmen und Lamellen"""
	var lb := b / 2.0
	for s in [-1.0, 1.0]:
		var mx: float = x + s * (b / 2.0 + lb / 2.0 + 0.07)
		if stufe < 2:
			kiste(GLATT, t * Vector3(mx, y + h / 2, 0.03), Vector3(lb, h, 0.03), col, t.basis, ["z-"])
			continue
		for e in [[0, 0.04, lb, 0.08], [0, h - 0.04, lb, 0.08], [0, h * 0.5, lb, 0.07], [-lb / 2 + 0.035, h / 2, 0.07, h], [lb / 2 - 0.035, h / 2, 0.07, h]]:
			kiste(BALKEN, t * Vector3(mx + e[0], y + e[1], 0.045), Vector3(e[2], e[3], 0.045), col, t.basis)
		kiste(GLATT, t * Vector3(mx, y + h / 2, 0.02), Vector3(lb - 0.1, h - 0.1, 0.015), col.darkened(0.45), t.basis)
		if stufe > 1:
			var n := int(h / 0.075)
			for i in range(n):
				var ly := 0.08 + (h - 0.16) * (i + 0.5) / n
				if absf(ly - h * 0.5) > 0.05:
					kiste(GLATT, t * Vector3(mx, y + ly, 0.042), Vector3(lb - 0.13, 0.055, 0.01), col.lightened(0.04), t.basis * Basis(Vector3.RIGHT, -0.6))


func blumenkasten(t: Transform3D, b: float, blueten := ["e8303c", "f05060", "d82038"]) -> void:
	"""ein Kasten mit Geranien, t = Mitte oben am Kasten"""
	kiste(BALKEN, t * Vector3(0, -0.02, 0), Vector3(b, 0.18, 0.2), "6b4226", t.basis)
	if stufe == 0:
		kiste(LAUB, t * Vector3(0, 0.14, 0), Vector3(b, 0.18, 0.2), blueten[0], t.basis)
		return
	var n := int(b * (120.0 if stufe > 1 else 34.0))
	blaetter(t * Transform3D(Basis(), Vector3(0, 0.14, 0.02)), Vector3(b / 2.0, 0.13, 0.13), n, "5c9440", 0.095)
	blaetter(t * Transform3D(Basis(), Vector3(0, -0.02, 0.13)), Vector3(b / 2.0 - 0.03, 0.12, 0.05), n / 2, "6aa048", 0.085)
	for i in range(int(b * (24.0 if stufe > 1 else 9.0))):    # Blütenbälle
		var o := t * Vector3((b - 0.08) * (zahl() - 0.5), 0.06 + 0.26 * zahl(), 0.06 + 0.12 * zahl())
		blaetter(Transform3D(Basis(), o), Vector3.ONE * 0.05, 14 if stufe > 1 else 4, blueten[int(zahl() * 2.99)], 0.062)


func blaetter(t: Transform3D, r: Vector3, anzahl: int, col, gross: float) -> void:
	"""ein Busch aus kleinen Blättern in einem Ellipsoid (Halbmesser r)"""
	var c := f(col)
	for i in range(anzahl):
		var a := zahl() * TAU
		var hoch := zahl() * 2.0 - 1.0
		var q := Vector3(cos(a) * sqrt(1.0 - hoch * hoch), hoch, sin(a) * sqrt(1.0 - hoch * hoch))
		var m := t * (q * r * (0.65 + 0.4 * zahl()))
		var nn := (t.basis * (q + Vector3(zahl() - 0.5, zahl(), zahl() - 0.5) * 0.9)).normalized()
		var u := nn.cross(Vector3(zahl() - 0.5, zahl() - 0.5, 0.31)).normalized() * gross * (0.7 + 0.5 * zahl()) * 0.5
		var w := nn.cross(u) * 0.8
		var cc := c.darkened(0.35 * zahl() * (1.0 - 0.5 * hoch)).lightened(0.10 * zahl())
		var z := zahl()
		dreieck(GLATT, [m - u, m - w * 0.9 + u * 0.2, m + u], [nn, nn, nn], [Vector2(), Vector2(), Vector2()], [cc, cc, cc], z)
		dreieck(GLATT, [m - u, m + u, m + w * 0.9 + u * 0.2], [nn, nn, nn], [Vector2(), Vector2(), Vector2()], [cc, cc, cc], z)


func tuer(t: Transform3D, x: float, y: float, b: float, h: float, col, o := {}) -> Array:
	"""eine Brettertür mit Rahmen, kleinem Fenster, Beschlag und Griff; gibt das Loch zurück"""
	var tief := float(o.get("tief", 0.14))
	var c := f(col)
	var g := t.basis
	var hin := -tief if stufe > 0 else 0.02
	kiste(BALKEN, t * Vector3(x, y + h / 2, hin), Vector3(b, h, 0.05), c, g)
	if stufe == 0:
		return [x - b / 2, y, x + b / 2, y + h]
	var ra := f(o.get("rahmen", c.lightened(0.18)))
	for e in [[0, h + 0.05, b + 0.26, 0.14], [-b / 2 - 0.06, h / 2, 0.14, h], [b / 2 + 0.06, h / 2, 0.14, h]]:
		kiste(BALKEN, t * Vector3(x + e[0], y + e[1], 0.02), Vector3(e[2], e[3], 0.07), ra, g)
	var n := int(b / 0.14)                                     # senkrechte Bretter
	for i in range(n):
		kiste(BALKEN, t * Vector3(x - b / 2 + b * (i + 0.5) / n, y + h * 0.29, hin + 0.035), Vector3(b / n - 0.012, h * 0.56, 0.03), c.lightened(0.05 * zahl()), g)
	kiste(BALKEN, t * Vector3(x, y + h * 0.60, hin + 0.05), Vector3(b - 0.04, 0.12, 0.05), c.darkened(0.1), g)
	kiste(BALKEN, t * Vector3(x, y + 0.08, hin + 0.05), Vector3(b - 0.04, 0.16, 0.05), c.darkened(0.1), g)
	fenster(t * Transform3D(Basis(), Vector3(0, 0, hin + 0.06)), x, y + h * 0.66, b * 0.62, h * 0.26, {"tief": 0.012, "rahmen": ra, "sims": false, "sprossen": [1, 1], "licht": 1.0})
	stange(BLECH, t * Vector3(x - b * 0.38, y + 1.02, hin + 0.05), t * Vector3(x - b * 0.38, y + 1.02, hin + 0.12), 0.012, "c9b98a")
	stange(BLECH, t * Vector3(x - b * 0.38, y + 1.02, hin + 0.12), t * Vector3(x - b * 0.24, y + 1.02, hin + 0.12), 0.012, "c9b98a")
	kiste(BLECH, t * Vector3(x - b * 0.38, y + 0.98, hin + 0.055), Vector3(0.05, 0.22, 0.012), "b8a878", g)
	kiste(STEIN, t * Vector3(x, y - 0.02, 0.05), Vector3(b + 0.2, 0.06, 0.4), "a8a49c", g)
	return [x - b / 2, y, x + b / 2, y + h]


func leuchte(m: Vector3, g: Vector3, b := Basis()) -> void:
	"""eine Lampe: am Tag beige, abends gleichmässig warm (ohne die Vorhangstreifen der Fenster)"""
	var ab := _v.size()
	kiste(FENSTER, m, g, "ffffff", b)
	for i in range(ab, _v.size()):
		_u[i] = Vector2(1.004, 3.6)
		_w[i] = Vector2(FENSTER, 0.3)
		_c[i] = Color(1.0, 1.0, 1.0)


# ---- Dach -------------------------------------------------------------------------------------------------------------
func satteldach(t: Transform3D, breit: float, lang: float, y: float, hoch: float, col, o := {}) -> void:
	"""Satteldach, First längs z. breit = Traufe bis Traufe, y = Höhe der Traufe, hoch = First über der Traufe. o: dick, holz
	(Untersicht), rinne, sparren, schnee (m), rohr [[Seite, z], …] mit wandx und unten"""
	var dick := float(o.get("dick", 0.16))
	var holz := f(o.get("holz", "6a4228"))
	var L := Vector2(breit / 2.0, hoch).length()
	var wink := atan2(hoch, breit / 2.0)
	var z := zahl()
	var c := f(col)
	for s in [-1.0, 1.0]:
		var b := t.basis * Basis(Vector3.BACK, -s * wink)
		var m := t * Vector3(s * breit / 4.0, y + hoch / 2.0, 0)
		var nn := b.y.normalized()
		var e := []
		var uv := []
		for q in [[-1, 1], [1, 1], [1, -1], [-1, -1]]:        # u längs der Traufe, v den Hang hinauf
			e.append(m + b * Vector3(-s * q[1] * L / 2.0 * -1.0, 0, q[0] * lang / 2.0))
			uv.append(Vector2(q[0] * lang / 2.0, L * (0.0 if q[1] > 0 else 1.0)))
		viereck(ZIEGEL, e, nn, uv, [c, c, c, c], z)
		kiste(BRETTER, m - nn * dick * 0.5, Vector3(L, dick, lang - 0.02), holz, b, ["y+"])
		if stufe > 0:
			for zz in [-1.0, 1.0]:                             # Ortgang: Brett und Blech am Giebel
				kiste(BALKEN, m + b * Vector3(0, -0.10, zz * (lang / 2.0 + 0.02)), Vector3(L + 0.05, 0.26, 0.05), holz.lightened(0.08), b)
				kiste(BLECH, m + b * Vector3(0, 0.045, zz * (lang / 2.0 + 0.0)), Vector3(L + 0.02, 0.03, 0.14), "4c4a48", b)
			if bool(o.get("sparren", true)):
				var n := int(lang / 0.85)
				for i in range(n + 1):
					var pz := -lang / 2.0 + 0.12 + (lang - 0.24) * i / n
					kiste(BALKEN, m + b * Vector3(0, -dick - 0.07, pz), Vector3(L - 0.12, 0.15, 0.1), holz.darkened(0.12), b)
			if bool(o.get("rinne", true)):
				var rx: float = s * (breit / 2.0 + 0.06)
				rinne(t * Vector3(rx, y - 0.03, -lang / 2.0), t * Vector3(rx, y - 0.03, lang / 2.0), 0.075)
				for ro in o.get("rohr", []):
					if float(ro[0]) == s:
						var wx: float = s * (float(o.get("wandx", breit / 2.0)) + 0.07)
						var pz2 := float(ro[1])
						var k := t * Vector3(wx, y - 0.65, pz2)
						stange(BLECH, t * Vector3(rx, y - 0.08, pz2), k, 0.045, "7a6a5c")
						stange(BLECH, k, t * Vector3(wx, float(o.get("unten", 0.0)), pz2), 0.045, "7a6a5c")
		if float(o.get("schnee", 0.0)) > 0.0:
			var sd := float(o["schnee"])
			kiste(SCHNEE, m + nn * sd * 0.5, Vector3(L + 0.10, sd, lang + 0.08), "f4f7fb", b)
	# First: runde Ziegel
	var fy := y + hoch + 0.0
	if stufe > 0:
		var n2 := int(lang / 0.4)
		for i in range(n2):
			var z0 := -lang / 2.0 + lang * i / n2
			stange(GLATT, t * Vector3(0, fy, z0), t * Vector3(0, fy, z0 + lang / n2 + 0.03), 0.10, c.darkened(0.14 * zahl()), 8, 0.115)
	if float(o.get("schnee", 0.0)) > 0.0:
		stange(SCHNEE, t * Vector3(0, fy + float(o["schnee"]) * 0.75, -lang / 2.0 - 0.04), t * Vector3(0, fy + float(o["schnee"]) * 0.75, lang / 2.0 + 0.04), float(o["schnee"]) * 0.7, "f4f7fb", 10)


func rinne(a: Vector3, b: Vector3, r: float) -> void:
	"""eine halbrunde Dachrinne von a nach b"""
	var d := (b - a).normalized()
	var u := d.cross(Vector3.UP).normalized()
	var n := 6 if stufe > 1 else 3
	var c := f("7a6a5c")
	for i in range(n):
		var a0 := PI + PI * i / n
		var a1 := PI + PI * (i + 1) / n
		var q0 := u * cos(a0) + Vector3.UP * sin(a0)
		var q1 := u * cos(a1) + Vector3.UP * sin(a1)
		for s in [1.0, -1.0]:
			var rr := r if s > 0.0 else r - 0.008
			viereck(GLATT, [a + q0 * rr, a + q1 * rr, b + q1 * rr, b + q0 * rr], (q0 + q1).normalized() * s, [Vector2(), Vector2(), Vector2(), Vector2()], [c, c, c, c], 0.5)


func kamin(t: Transform3D, ort: Vector3, g: Vector3, col := "9a948a", schnee := 0.0) -> void:
	"""ein gemauerter Kamin, ort = Mitte unten"""
	kiste(STEIN, t * (ort + Vector3(0, g.y / 2.0, 0)), g, col, t.basis)
	kiste(STEIN, t * (ort + Vector3(0, g.y + 0.05, 0)), Vector3(g.x + 0.16, 0.10, g.z + 0.16), "b4afa6", t.basis)
	if stufe > 0:
		for e in [[-1, -1], [1, -1], [1, 1], [-1, 1]]:
			kiste(GLATT, t * (ort + Vector3(e[0] * (g.x / 2 - 0.06), g.y + 0.22, e[1] * (g.z / 2 - 0.06))), Vector3(0.08, 0.26, 0.08), "6a6560", t.basis)
		kiste(STEIN, t * (ort + Vector3(0, g.y + 0.38, 0)), Vector3(g.x + 0.18, 0.07, g.z + 0.18), "8a857c", t.basis)
	if schnee > 0.0:
		kiste(SCHNEE, t * (ort + Vector3(0, g.y + 0.42 + schnee * 0.35, 0)), Vector3(g.x + 0.16, schnee * 0.7, g.z + 0.16), "f4f7fb", t.basis)


# ---- fertig -----------------------------------------------------------------------------------------------------------
func ecken() -> int:
	return _v.size()


func netz() -> ArrayMesh:
	var am := ArrayMesh.new()
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = _v
	arr[Mesh.ARRAY_NORMAL] = _n
	arr[Mesh.ARRAY_TEX_UV] = _u
	arr[Mesh.ARRAY_TEX_UV2] = _w
	arr[Mesh.ARRAY_COLOR] = _c
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	am.surface_set_material(0, stoff())
	if not _gv.is_empty():
		var ga := []
		ga.resize(Mesh.ARRAY_MAX)
		ga[Mesh.ARRAY_VERTEX] = _gv
		ga[Mesh.ARRAY_NORMAL] = _gn
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ga)
		am.surface_set_material(1, glas())
	return am
