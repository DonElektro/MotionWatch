extends RefCounted
## Baustelle (Nr. haeuser-3, Punkt 6): ein Bauteil aus höchstens fünf Flächen in EINEM Netz: haus (Wände, Holz, Stahlträger, haeuser_netz.gd),
## auto (runde Teile und Lack, auto_netz.gd), glas (Scheiben), gewebe (Gerüstnetz) und draht (Zaungitter, weiche Ränder): durchsichtig, die Maschen entstehen im Code.
## Masse in Metern, Boden = y 0, vorn = +z (wie scenes.gd _baustelle). stufe: 2 nah, 1 mittel, 0 leichte Fassung (Pi, Handy, Browser, fern).
## Kein Zufall der Szene: zahl() von haeuser_netz.gd hängt nur an der saat. daten() darf in einem Faden laufen, aber nur in EINEM
## (faden_sperre.gd): feste Listen gleichzeitig aus zwei Fäden zu lesen stürzt in Godot 4.3 ab.

const Haus = preload("res://scripts/haeuser_netz.gd")
const Auto = preload("res://scripts/auto_netz.gd")
const LACK := Color(1, 0, 1)                     # wie auto_netz.gd: die Lackfarbe setzt das Material

var stufe := 2
var h: Haus
var a: Auto
var tuecher: Array[Tuch] = [Tuch.new(), Tuch.new()]      # Gerüstnetz, Zaun und Ränder
static var _maschen: Array[StandardMaterial3D] = [null, null]


class Tuch:
	var v := PackedVector3Array()
	var n := PackedVector3Array()
	var u := PackedVector2Array()
	var c := PackedColorArray()


func _init(stufe_ := 2, saat := 0.0) -> void:
	stufe = stufe_
	h = Haus.new(stufe_, saat)
	a = Auto.new(stufe_)


static func maschen(k: int) -> StandardMaterial3D:
	"""Maschen als kleines Bild aus dem Code: in der Ferne wird daraus von selbst ein Schleier (Mipmaps). k 0 = dichtes Gerüstnetz,
	1 = Zaundraht, so dünn (rund 12 % der Fläche), dass man auch von weitem klar hindurchsieht"""
	if _maschen[k] == null:
		var n: int = 32 if k == 0 else 64
		var feld := n / 2
		var dick: int = 3 if k == 0 else 2
		var b := Image.create(n, n, false, Image.FORMAT_RGBA8)
		for y in range(n):
			for x in range(n):
				b.set_pixel(x, y, Color(1, 1, 1, 1.0 if x % feld < dick or y % feld < dick else 0.0))
		b.generate_mipmaps()
		var mt := StandardMaterial3D.new()
		mt.albedo_texture = ImageTexture.create_from_image(b)
		mt.vertex_color_use_as_albedo = true
		mt.vertex_color_is_srgb = true
		mt.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mt.cull_mode = BaseMaterial3D.CULL_DISABLED
		mt.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED       # volle Beleuchtung je Bildpunkt kostete am Zaun ein Viertel der Bildzeit
		_maschen[k] = mt
	return _maschen[k]


static func tageslicht(w: float) -> void:
	"""die Maschen rechnen kein Licht: 0 Nacht … 1 Tag"""
	for k in range(2):
		var h := lerpf(0.05, 0.92, clampf(w, 0.0, 1.0))
		maschen(k).albedo_color = Color(h, h, h)


func tuch(p0: Vector3, p1: Vector3, p2: Vector3, p3: Vector3, col: Color, masche: Vector2, k := 0) -> void:
	"""ein Stück Gewebe (p0 unten links, im Kreis herum); masche = Breite und Höhe einer Masche in m"""
	var n := (p1 - p0).cross(p3 - p0).normalized()
	var u := p0.distance_to(p1) / masche.x / 2.0
	var v := p0.distance_to(p3) / masche.y / 2.0
	var t := tuecher[k]
	for e in [[p0, 0.0, 0.0], [p1, u, 0.0], [p2, u, v], [p0, 0.0, 0.0], [p2, u, v], [p3, 0.0, v]]:
		t.v.append(e[0])
		t.n.append(n)
		t.u.append(Vector2(e[1], e[2]))
		t.c.append(col)


func saum(innen: PackedVector3Array, aussen: PackedVector3Array, col: Color) -> void:
	"""ein Rand, der nach aussen durchsichtig wird (immer derselbe volle Punkt des Maschenbilds)"""
	var t := tuecher[1]
	for i in range(innen.size() - 1):
		for e in [[innen[i], 1.0], [aussen[i + 1], 0.0], [innen[i + 1], 1.0], [innen[i], 1.0], [aussen[i], 0.0], [aussen[i + 1], 0.0]]:
			t.v.append(e[0])
			t.n.append(Vector3.UP)
			t.u.append(Vector2(0.016, 0.25))
			t.c.append(Color(col.r, col.g, col.b, float(e[1]) * col.a))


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


func haufen(mitte: Vector3, rx: float, rz: float, hoch: float, col: Color, saat := 0.0, hinten := INF, rand := 0.0) -> void:
	"""ein Schütthaufen (Kies, Sand) mit unruhiger Oberfläche, Rand auf dem Boden; hinten = so weit reicht er höchstens nach -z (Wand); rand = so breit läuft er am Boden weich aus"""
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
	if rand > 0.0:
		var ri := PackedVector3Array()
		var ra := PackedVector3Array()
		for j in range(n + 1):
			var e: Vector3 = p[k][j]
			var i2: Vector3 = (p[k - 1][j] as Vector3).lerp(e, 0.55)
			var d := Vector3(e.x - mitte.x, 0, e.z - mitte.z)
			ri.append(Vector3(i2.x, mitte.y + 0.045, i2.z))
			var au := Vector3(e.x, mitte.y + 0.040, e.z) + d.normalized() * rand * (0.8 + 0.2 * sin(j * 2.1 + saat))
			ra.append(Vector3(clampf(au.x, mitte.x - rx - 0.1, mitte.x + rx + 0.1), au.y, au.z))
		saum(ri, ra, Color(col.r, col.g, col.b, 0.9))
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
				uv.append(von.normalized() * weg * 4.2 + Vector2(saat, saat))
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
	for k in range(2):
		var q: Tuch = o.tuecher[k]
		tuecher[k].v.append_array(t * q.v)
		tuecher[k].n.append_array(Transform3D(t.basis, Vector3.ZERO) * q.n)
		tuecher[k].u.append_array(q.u)
		tuecher[k].c.append_array(q.c)


func zahl() -> int:
	return (h._v.size() + h._gv.size() + tuecher[0].v.size() + tuecher[1].v.size()) / 3 + a.zahl()


func daten() -> Array:
	"""[haus, auto, glas, gewebe, draht] als Flächen (oder null)"""
	var glas_v := h._gv + a._gv
	var glas_n := h._gn + a._gn
	var out := [null, null, null, null, null]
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
	# Glatte Teile (Art 0: Stahl, Container, Rohre) in die einfache Oberfläche auto.gdshader: haeuser.gdshader rechnet für jeden Bildpunkt
	# auch Steine und Bretter mit, das kostete am Parkplatz rund ein Zehntel der Bildzeit. Muster bleiben in haeuser.gdshader.
	var hv := PackedVector3Array()
	var hn := PackedVector3Array()
	var hc := PackedColorArray()
	var hu := PackedVector2Array()
	var hw := PackedVector2Array()
	var av := a._v.duplicate()
	var an := a._n.duplicate()
	var ac := a._c.duplicate()
	var au := a._u.duplicate()
	var aw := a._w.duplicate()
	for i in range(w.size()):
		if int(w[i].x + 0.5) == 0:
			av.append(h._v[i])
			an.append(h._n[i])
			ac.append(h._c[i])
			au.append(Vector2(0.75, 0.0))
			aw.append(Vector2.ZERO)
		else:
			hv.append(h._v[i])
			hn.append(h._n[i])
			hc.append(h._c[i])
			hu.append(u[i])
			hw.append(w[i])
	out[0] = _flaeche(hv, hn, _farben(hc, hw), hu, hw)
	out[1] = _flaeche(av, an, ac, au, aw)
	out[2] = _flaeche(glas_v, glas_n, PackedColorArray(), PackedVector2Array(), PackedVector2Array())
	for k in range(2):
		out[3 + k] = _flaeche(tuecher[k].v, tuecher[k].n, tuecher[k].c, tuecher[k].u, PackedVector2Array())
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


static func aus_daten(d: Array, lack := Color(0.95, 0.68, 0.1), welche: Array = [0, 1, 2, 3, 4]) -> ArrayMesh:
	"""welche: nur diese Flächen; null, wenn es keine davon gibt"""
	var am := ArrayMesh.new()
	for i: int in welche:
		if d[i] != null:
			am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, d[i])
			var mt: Material = Haus.stoff() if i == 0 else (Auto.material(lack, false) if i == 1 else (Auto.glas() if i == 2 else maschen(i - 3)))
			am.surface_set_material(am.get_surface_count() - 1, mt)
	return am if am.get_surface_count() > 0 else null


func netz(lack := Color(0.95, 0.68, 0.1)) -> ArrayMesh:
	return aus_daten(daten(), lack)
