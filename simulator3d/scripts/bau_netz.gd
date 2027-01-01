extends RefCounted
## Baustelle (Nr. haeuser-3, Punkt 6): ein Bauteil aus höchstens vier Flächen in EINEM Netz: haus (Wände, Holz, Stahlträger, haeuser_netz.gd),
## auto (runde Teile und Lack, auto_netz.gd), glas (Scheiben) und gewebe (Gerüstnetz, Zaungitter: durchsichtig, das Bild entsteht im Code).
## Masse in Metern, Boden = y 0, vorn = +z (wie scenes.gd _baustelle). stufe: 2 nah, 1 mittel, 0 leichte Fassung (Pi, Handy, Browser, fern).
## Kein Zufall der Szene: zahl() von haeuser_netz.gd hängt nur an der saat. daten() darf in einem Faden laufen, aber nur in EINEM
## (faden_sperre.gd): feste Listen gleichzeitig aus zwei Fäden zu lesen stürzt in Godot 4.3 ab.

const Haus = preload("res://scripts/haeuser_netz.gd")
const Auto = preload("res://scripts/auto_netz.gd")
const LACK := Color(1, 0, 1)                     # wie auto_netz.gd: die Lackfarbe setzt das Material

var stufe := 2
var h: Haus
var a: Auto
var _gv := PackedVector3Array()
var _gn := PackedVector3Array()
var _gu := PackedVector2Array()
var _gc := PackedColorArray()
static var _gewebe: StandardMaterial3D


func _init(stufe_ := 2, saat := 0.0) -> void:
	stufe = stufe_
	h = Haus.new(stufe_, saat)
	a = Auto.new(stufe_)


static func gewebe() -> StandardMaterial3D:
	"""Maschen als kleines Bild aus dem Code: in der Ferne wird daraus von selbst ein Schleier (Mipmaps)"""
	if _gewebe == null:
		var n := 32
		var b := Image.create(n, n, false, Image.FORMAT_RGBA8)
		for y in range(n):
			for x in range(n):
				var faden := x % 16 < 3 or y % 16 < 3
				b.set_pixel(x, y, Color(1, 1, 1, 1.0 if faden else 0.0))
		b.generate_mipmaps()
		_gewebe = StandardMaterial3D.new()
		_gewebe.albedo_texture = ImageTexture.create_from_image(b)
		_gewebe.vertex_color_use_as_albedo = true
		_gewebe.vertex_color_is_srgb = true
		_gewebe.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		_gewebe.cull_mode = BaseMaterial3D.CULL_DISABLED
		_gewebe.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		_gewebe.roughness = 0.9
	return _gewebe


func tuch(p0: Vector3, p1: Vector3, p2: Vector3, p3: Vector3, col: Color, masche: Vector2) -> void:
	"""ein Stück Gewebe (p0 unten links, im Kreis herum); masche = Breite und Höhe einer Masche in m"""
	var n := (p1 - p0).cross(p3 - p0).normalized()
	var u := p0.distance_to(p1) / masche.x / 2.0
	var v := p0.distance_to(p3) / masche.y / 2.0
	for e in [[p0, 0.0, 0.0], [p1, u, 0.0], [p2, u, v], [p0, 0.0, 0.0], [p2, u, v], [p3, 0.0, v]]:
		_gv.append(e[0])
		_gn.append(n)
		_gu.append(Vector2(e[1], e[2]))
		_gc.append(col)


# ---- Formen, die es in den beiden Baukästen nicht gibt ------------------------------------------------------------------
func stab(p: Vector3, q: Vector3, b: float, col: Color, art := 0) -> void:
	"""ein Vierkantstab ohne Enden (8 Dreiecke): Gitterträger, Streben, Seile"""
	var d := (q - p).normalized()
	var u := d.cross(Vector3.UP if absf(d.y) < 0.9 else Vector3.RIGHT).normalized()
	var w := d.cross(u)
	var l := p.distance_to(q)
	for k in range(4):
		var w0 := PI / 4.0 + PI / 2.0 * k
		var e0 := (u * cos(w0) + w * sin(w0)) * b * 0.7071
		var e1 := (u * cos(w0 + PI / 2.0) + w * sin(w0 + PI / 2.0)) * b * 0.7071
		h.viereck(art, [p + e0, p + e1, q + e1, q + e0], (e0 + e1).normalized(), [Vector2(0, 0), Vector2(0, b), Vector2(l, b), Vector2(l, 0)], [col, col, col, col], 0.5)


func rohr(p: Vector3, q: Vector3, r: float, col: Color) -> void:
	"""ein Gerüstrohr: nah rund mit Enden, sonst ein Stab"""
	if stufe > 1:
		h.stange(0, p, q, r, col, 8)
	else:
		stab(p, q, r * 1.8, col)


func steine(mitte: Vector3, g: Vector3, stein: Vector2, versatz: float, col: Color, b := Basis()) -> void:
	"""eine Schicht Backsteine: ein Quader, dessen Fugen der Schattierer zeichnet (Muster FLIESEN, auf die Steinmasse gestreckt)"""
	var ab := h._v.size()
	h.kiste(11, Vector3.ZERO, g, col)
	for i in range(ab, h._v.size()):
		var p := h._v[i]
		var n := h._n[i]
		var u := p.x if absf(n.x) < 0.5 else p.z
		var v := 0.5 if absf(n.y) < 0.5 else 0.0
		h._u[i] = Vector2((u / stein.x + versatz) * 0.4, (p.y / g.y + v) * 0.4 if absf(n.y) < 0.5 else (p.z / stein.y + 0.5) * 0.4)
		h._v[i] = mitte + b * p
		h._n[i] = b * n


func haufen(mitte: Vector3, rx: float, rz: float, hoch: float, col: Color, saat := 0.0, hinten := INF) -> void:
	"""ein Schütthaufen (Kies, Sand) mit unruhiger Oberfläche, Rand auf dem Boden; hinten = so weit reicht er höchstens nach -z (Wand)"""
	var n: int = [10, 18, 30][stufe]
	var k: int = [3, 6, 9][stufe]
	var p := []
	for i in range(k + 1):
		var z := PackedVector3Array()
		var t := float(i) / k
		for j in range(n + 1):
			var w := TAU * (j % n) / n
			var un := 1.0 + 0.10 * sin(w * 3.0 + saat * 9.0) + 0.05 * sin(w * 7.0 + saat * 4.0)
			var y := (1.01 - sqrt(t * t + 0.02)) / 0.869 * hoch              # Schüttkegel mit runder Spitze
			y *= 1.0 + 0.10 * sin(w * 4.0 + t * 9.0 + saat) * t
			if i == k:
				y = -0.02
			z.append(mitte + Vector3(cos(w) * rx * t * un, y, maxf(sin(w) * rz * t * un, -hinten)))
		p.append(z)
	var nn := Auto.normalen(p, mitte + Vector3(0, -rx * 2.0, 0), true)
	for j in range(n + 1):
		nn[0][j] = Vector3.UP
	for i in range(k):
		for j in range(n):
			var q := [p[i][j], p[i][j + 1], p[i + 1][j + 1], p[i + 1][j]]
			var m := [nn[i][j], nn[i][j + 1], nn[i + 1][j + 1], nn[i + 1][j]]
			var uv := []
			var cc := []
			for e: Vector3 in q:                            # Muster den Hang hinunter, nicht von oben gestreckt
				var von := Vector2(e.x - mitte.x, e.z - mitte.z)
				var weg := Vector2(von.length(), hoch - (e.y - mitte.y)).length()
				uv.append(von.normalized() * weg * 1.9 + Vector2(saat, saat))
				cc.append(col.darkened(0.06 + 0.06 * sin(e.x * 7.0 + e.z * 5.0 + saat)))
			if i > 0:
				h.dreieck(10, [q[0], q[1], q[2]], [m[0], m[1], m[2]], [uv[0], uv[1], uv[2]], [cc[0], cc[1], cc[2]], 0.5)
			h.dreieck(10, [q[0], q[2], q[3]], [m[0], m[2], m[3]], [uv[0], uv[2], uv[3]], [cc[0], cc[2], cc[3]], 0.5)


static func hoch(p: Vector3) -> Transform3D:
	"""Drehteil von auto_netz.gd stehend: seine x-Achse zeigt nach oben"""
	return Transform3D(Basis(Vector3.UP, Vector3.LEFT, Vector3.BACK), p)


# ---- fertig -------------------------------------------------------------------------------------------------------------
func dazu(o: RefCounted, t := Transform3D()) -> void:
	"""ein anderes Bauteil dieser Art dazunehmen (nur gedreht und verschoben, nicht gestreckt)"""
	h._v.append_array(t * (o.h._v as PackedVector3Array))
	h._n.append_array(Transform3D(t.basis, Vector3.ZERO) * (o.h._n as PackedVector3Array))
	h._u.append_array(o.h._u)
	h._w.append_array(o.h._w)
	h._c.append_array(o.h._c)
	h._gv.append_array(t * (o.h._gv as PackedVector3Array))
	h._gn.append_array(Transform3D(t.basis, Vector3.ZERO) * (o.h._gn as PackedVector3Array))
	a.dazu(o.a, t)
	_gv.append_array(t * (o._gv as PackedVector3Array))
	_gn.append_array(Transform3D(t.basis, Vector3.ZERO) * (o._gn as PackedVector3Array))
	_gu.append_array(o._gu)
	_gc.append_array(o._gc)


func zahl() -> int:
	return (h._v.size() + h._gv.size() + _gv.size()) / 3 + a.zahl()


func daten() -> Array:
	"""[haus, auto, glas, gewebe] als Flächen (oder null)"""
	var glas_v := h._gv + a._gv
	var glas_n := h._gn + a._gn
	var out := [null, null, null, null]
	# Die Zufallszahl des Teils kommt im Schattierer leicht verrauscht an, auf Brettern und Fliesen gibt das Pünktchen. Darum dort 0, und
	# das Muster wird stattdessen um ganze Steine / Bretter verschoben.
	var u := h._u.duplicate()
	var w := h._w.duplicate()
	for i in range(w.size()):
		var art := int(w[i].x + 0.5) % 100
		if art == 11 or art == 1:
			var um := floorf(w[i].y * 50.0)
			u[i] += Vector2(um * 0.4, 0.0) if art == 11 else Vector2(0.0, um * 0.17)
			w[i].y = 0.0
	out[0] = _flaeche(h._v, h._n, _farben(h._c, h._w), u, w)
	out[1] = _flaeche(a._v, a._n, a._c, a._u, a._w)
	out[2] = _flaeche(glas_v, glas_n, PackedColorArray(), PackedVector2Array(), PackedVector2Array())
	out[3] = _flaeche(_gv, _gn, _gc, _gu, PackedVector2Array())
	return out


static func _farben(c: PackedColorArray, w: PackedVector2Array) -> PackedColorArray:
	"""haeuser.gdshader rechnet die Farbe immer um; die Kompatibilitäts-Grafik (ohne RenderingDevice) tut es nicht noch einmal zurück, darum wäre
	Gelb dort orange. Hier ausgeglichen, damit die Farben stimmen und zu auto.gdshader passen. Fenster (Art 5) tragen dort ihre Masse."""
	if RenderingServer.get_rendering_device() != null:
		return c
	var out := c.duplicate()
	for i in range(c.size()):
		if int(w[i].x + 0.5) % 100 != 5:
			out[i] = Color(pow(c[i].r, 0.4545), pow(c[i].g, 0.4545), pow(c[i].b, 0.4545))
	return out


static func _flaeche(v: PackedVector3Array, n: PackedVector3Array, c: PackedColorArray, u: PackedVector2Array, w: PackedVector2Array) -> Variant:
	if v.is_empty():
		return null
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v
	arr[Mesh.ARRAY_NORMAL] = n
	if not c.is_empty():
		arr[Mesh.ARRAY_COLOR] = c
	if not u.is_empty():
		arr[Mesh.ARRAY_TEX_UV] = u
	if not w.is_empty():
		arr[Mesh.ARRAY_TEX_UV2] = w
	var st := SurfaceTool.new()
	st.create_from_arrays(arr)
	st.index()
	return st.commit_to_arrays()


static func aus_daten(d: Array, lack := Color(0.95, 0.68, 0.1)) -> ArrayMesh:
	var am := ArrayMesh.new()
	var mat := [Haus.stoff(), Auto.material(lack), Auto.glas(), gewebe()]
	for i in range(4):
		if d[i] != null:
			am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, d[i])
			am.surface_set_material(am.get_surface_count() - 1, mat[i])
	return am


func netz(lack := Color(0.95, 0.68, 0.1)) -> ArrayMesh:
	return aus_daten(daten(), lack)
