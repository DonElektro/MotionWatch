extends RefCounted
## Stil «Landschaft» (Probestück 23.12.2026), Teil Wasser: Bäche mit Tiefe und Strömung, Wasserfälle mit Fäden und Gischt, kleine
## Seen mit klarem Ufer – dieselben Shader wie Kapitel 7 und das Bergtal (grafik_natur.gd). Nur ab «mittel»; bei «einfach» /
## Lite gibt an() false zurück und die Welt nimmt ihr bisheriges Wasser.

const Natur = preload("res://scripts/grafik_natur.gd")
const TIEFE := Vector3(0.03, 0.17, 0.15)


static func an(m, lite: bool) -> bool:
	return not lite and Natur.stufe(m) > 0


static func material(m) -> ShaderMaterial:
	var mt := Natur.bach_material(m, false)
	mt.set_shader_parameter("tiefe_farbe", TIEFE)
	return mt


static func ueber_boden(pts: PackedVector2Array, hs: PackedFloat32Array, hoehe: Callable) -> PackedFloat32Array:
	"""the level lifted where the ground would hide the water (a stream that only ever falls runs under the small rises of a coarse height
	map); smooth along the stream"""
	var n := pts.size()
	var o := hs.duplicate()
	for k in range(n):
		var d := (pts[mini(k + 1, n - 1)] - pts[maxi(k - 1, 0)]).normalized()
		var hoch := -INF
		for q in [-1.1, 0.0, 1.1]:
			var p := pts[k] + Vector2(-d.y, d.x) * float(q)
			hoch = maxf(hoch, float(hoehe.call(p.x, p.y)))
		o[k] = maxf(o[k], hoch + 0.1)
	for _r in range(3):
		var g := o.duplicate()
		for k in range(1, n - 1):
			o[k] = maxf((g[k - 1] + g[k] + g[k + 1]) / 3.0, g[k] - 0.06)
	return o


static func band(welt, pts: PackedVector2Array, hs: PackedFloat32Array, w: float, mt: Material, richtung := 1.0, sicht := 260.0) -> int:
	"""one stream: pts and heights along the middle, w = width of the open water; richtung −1: the points go against the flow. In
	pieces of 40 points (visibility). The shader frays the bank itself, so the band is wider than the water."""
	var n := pts.size()
	var rei := []
	var acc := 0.0
	for i in range(n):
		var a := pts[maxi(i - 1, 0)]
		var b := pts[mini(i + 1, n - 1)]
		var d := (b - a).normalized()
		if i > 0:
			acc += pts[i].distance_to(pts[i - 1])
		var dy := absf(hs[maxi(i - 1, 0)] - hs[mini(i + 1, n - 1)])
		var steil := clampf(dy / maxf(a.distance_to(b), 0.1) * 2.2 + 0.05, 0.0, 0.42)
		var b2 := w * 0.5 + 0.75 + 0.3 * sin(acc * 0.31)
		rei.append([pts[i], Vector2(-d.y, d.x) * b2 * richtung, hs[i], acc * richtung, steil, b2])
	var stuecke := 0
	var k := 0
	while k < n - 1:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var leer := true
		for i in range(k, mini(k + 40, n - 1)):
			if pts[i].distance_to(pts[i + 1]) > 6.0:
				continue
			leer = false
			for t in ([[0, -1], [1, -1], [0, 1], [0, 1], [1, -1], [1, 1]] if richtung > 0.0 else [[0, -1], [0, 1], [1, -1], [0, 1], [1, 1], [1, -1]]):
				var e: Array = rei[i + t[0]]
				var p: Vector2 = e[0] + e[1] * float(t[1])
				st.set_normal(Vector3.UP)
				st.set_uv(Vector2(float(t[1]) * e[5], e[3]))
				st.set_uv2(Vector2(float(t[1]), e[4]))
				st.add_vertex(Vector3(p.x, e[2], p.y))
		if not leer:
			var mi: MeshInstance3D = welt.m.add_mesh(welt.holder, st.commit(), Vector3.ZERO, mt, "pond")
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.visibility_range_end = sicht
			stuecke += 1
		k += 40
	return stuecke


static func gischt(welt, p: Vector3, breite: float) -> void:
	"""spray at the foot of a fall (it only drifts and rises, never cuts the surface: like kit_k7_welt._gischt)"""
	var gross := 0.7 + breite * 0.25
	var gi := Natur.gischt(int(18 + breite * 10), Vector3(breite * 0.45, 0.2, breite * 0.4), gross)
	gi.gravity = Vector3(0.12, 0.04, 0.0)
	gi.spread = 60.0
	gi.initial_velocity_min = 0.15
	gi.initial_velocity_max = 0.9
	gi.position = p + Vector3(0, gross * 0.9 + 0.25, 0)
	gi.visibility_range_end = 120.0
	welt.holder.add_child(gi)


static func see(welt, lk: Array, y: float, mt: Material) -> void:
	"""a little lake: the water of the stream, almost still - UV in metres, UV2.x = 0 in the middle … 1 at the shore, in rings"""
	var c: Vector2 = lk[0]
	var ringe := [0.0, 0.3, 0.55, 0.72, 0.84, 0.93, 1.02, 1.12]
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for r in range(ringe.size() - 1):
		for i in range(56):
			for t in [[0, 0], [1, 1], [0, 1], [0, 0], [1, 0], [1, 1]]:
				var e: float = ringe[r + t[1]]
				var a := TAU * float(i + t[0]) / 56.0
				var o := Vector2(cos(a) * float(lk[1]), sin(a) * float(lk[2])).rotated(float(lk[3]))
				var q := c + o * e
				st.set_normal(Vector3.UP)
				st.set_uv(q - c)
				st.set_uv2(Vector2(e / 1.12, 0.0))
				st.add_vertex(Vector3(q.x, y, q.y))
	var mi: MeshInstance3D = welt.m.add_mesh(welt.holder, st.commit(), Vector3.ZERO, mt, "pond")
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


static func see_material(m) -> ShaderMaterial:
	var mt := material(m)
	mt.set_shader_parameter("tempo", 0.12)
	mt.set_shader_parameter("tiefe_farbe", Vector3(0.02, 0.2, 0.19))
	return mt
