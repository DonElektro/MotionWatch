extends RefCounted
## Roboter-Labor: das Aussehen von Quad und Mover (Besitzer 22.12.2026, Stil «Expedition», Vorlage Skizze 2). NUR BILD: Masse,
## Schwerpunkt, Kollision, Federung und Kopf stehen in roboter_fahrzeug_modell.gd und wissen von diesen Netzen nichts.
##   Beide:  Karosserie mit abgeschrägter Nase und Kanten (matt olivgrün, helles Oberdeck), Reifen mit Stollen und Felge, tiefe
##           Gepäckablage mit niedrigem Rohrgeländer, Rolltasche mit Riemen, Stossstange mit Winde.
##   Quad:   Längsschwingen, Federbeine (Feder + Dämpfer, bewegen sich mit), Kotflügel (hängen am Radträger: sie federn und
##           lenken mit dem Rad, darum streifen sie nie). Mover: Wippen aus einem Stück, Kanister, keine Kotflügel.
## Alle Räder lenken bei der Allradlenkung bis 90°: ein Rad braucht rundum einen Zylinder mit dem Halbmesser schwenk(). Dort steht
## kein anderes Teil: die Karosserie ist neben den Rädern schmal, Schwingen und Wippen enden innen davor, und ein Bügel führt
## oben über den Reifen zum Lenkzapfen (wie bei den Mars-Rovern).
## Wenige Netze: alles, was sich zusammen bewegt, ist EIN Netz mit zwei Materialien (matt, Metall; Lite: eines), die Farben stehen in den Punkten.
## Koordinaten wie im Modell: X vorne, Y oben, Z rechts; Ursprung = Mitte des Rumpfs. Masse aus der Skizze (2,4 Punkte = 1 cm).

const OLIV := Color("#5d6b4c")
const DECK := Color("#78876a")
const DUNKEL := Color("#33383a")
const RAHMEN := Color("#4a5052")
const REIFEN := Color("#1f2123")
const STOLLEN := Color("#4a4e52")
const ALU := Color("#9aa1a6")
const KOTFL := Color("#2f3436")
const GELB := Color("#e0b52a")
const ORANGE := Color("#e08a1e")
const TASCHE := Color("#a5794b")
const RIEMEN := Color("#6b4a29")
const ROT := Color("#b5452c")
const MATT := 0
const METALL := 1
const RAND := 0.01                     # m Luft um ein schwenkendes Rad

# je Art, aus der Skizze: Seitenprofil der Karosserie [x als Anteil der halben Rumpflänge, y m], Unterkante Deck, Ablage, Tasche …
const FORM := {
	"q4": {"oben": [[-1.07, -0.038], [-0.99, 0.08], [0.916, 0.08], [1.12, 0.016]], "unten": [[-1.07, -0.04], [-0.916, -0.08], [0.968, -0.08], [1.12, -0.05]],
			"deck": 0.048, "ablage": 0.0, "gelaender": 0.083, "ab": [-0.98, 0.25], "pfosten": [-0.55, -0.15], "tasche": [-0.84, 0.0, 0.112],
			"riemen": [-0.635, -0.205], "stoss": [0.108, 0.024, -0.056]},
	"mover": {"oben": [[-1.04, -0.036], [-0.98, 0.08], [0.86, 0.08], [1.024, 0.021]], "unten": [[-1.04, -0.038], [-0.92, -0.08], [0.90, -0.08], [1.024, -0.038]],
			"deck": 0.051, "ablage": 0.033, "gelaender": 0.117, "ab": [-1.0, 0.185], "pfosten": [-0.614, -0.225], "tasche": [-0.92, -0.287, 0.121],
			"riemen": [-0.757, -0.45], "stoss": [0.097, 0.029, -0.054], "kanister": [-0.205, 0.04, 0.10]}}
const PLATTE := 0.021                  # Dicke der Ablage


# ==== Netz-Baukasten: sammelt Dreiecke, zwei Materialien, Farbe je Punkt ========================================================
class Bau:
	var v := [PackedVector3Array(), PackedVector3Array()]
	var n := [PackedVector3Array(), PackedVector3Array()]
	var c := [PackedColorArray(), PackedColorArray()]

	func tri(k: int, col: Color, a: Vector3, b: Vector3, d: Vector3, na: Vector3, nb: Vector3, nd: Vector3) -> void:
		if (b - a).cross(d - a).dot(na + nb + nd) > 0.0:       # Godot: the front side is clockwise
			var t := b
			b = d
			d = t
			t = nb
			nb = nd
			nd = t
		for e in [[a, na], [b, nb], [d, nd]]:
			v[k].append(e[0])
			n[k].append(e[1])
			c[k].append(col)

	func eck(k: int, col: Color, pts: Array, aussen: Vector3) -> void:
		"""a flat convex polygon; aussen = roughly the direction it is seen from"""
		var nn := Vector3.ZERO
		for i in range(1, pts.size() - 1):
			nn += (pts[i] - pts[0]).cross(pts[i + 1] - pts[0])
		if nn.length_squared() < 1.0e-14:
			return
		nn = nn.normalized()
		if nn.dot(aussen) < 0.0:
			nn = -nn
		for i in range(1, pts.size() - 1):
			if (pts[i] - pts[0]).cross(pts[i + 1] - pts[0]).length_squared() > 1.0e-16:
				tri(k, col, pts[0], pts[i], pts[i + 1], nn, nn, nn)

	func loft(k: int, cols: Array, ringe: Array, deckel := true, innen := false) -> void:
		"""rings of the same number of points (convex), flat faces; cols: one colour per side (or one for all)"""
		var mi := []
		for r in ringe:
			var s := Vector3.ZERO
			for p in r:
				s += p
			mi.append(s / float(r.size()))
		for i in range(ringe.size() - 1):
			var a: Array = ringe[i]
			var b: Array = ringe[i + 1]
			for j in a.size():
				var j2: int = (j + 1) % a.size()
				var q := [a[j], a[j2], b[j2], b[j]]
				var au: Vector3 = (q[0] + q[1] + q[2] + q[3]) * 0.25 - (mi[i] + mi[i + 1]) * 0.5
				eck(k, cols[j % cols.size()], q, -au if innen else au)
		if deckel:
			eck(k, cols[0], ringe[0], mi[0] - mi[1])
			eck(k, cols[0], ringe[-1], mi[-1] - mi[-2])

	func kasten(k: int, col: Color, m: Vector3, g: Vector3, fase := 0.0) -> void:
		"""a box (centre, size); fase = bevelled edges along the longest axis"""
		var ax := g.max_axis_index()
		var e := [Vector3(1, 0, 0), Vector3(0, 1, 0), Vector3(0, 0, 1)]
		var u: Vector3 = e[(ax + 1) % 3]
		var w: Vector3 = e[(ax + 2) % 3]
		var hu := g[(ax + 1) % 3] * 0.5
		var hw := g[(ax + 2) % 3] * 0.5
		var f := minf(fase, minf(hu, hw) * 0.6)
		var ring := []
		for q in ([[-hu, -hw], [hu, -hw], [hu, hw], [-hu, hw]] if f <= 0.0 else [[-hu + f, -hw], [hu - f, -hw], [hu, -hw + f], [hu, hw - f],
				[hu - f, hw], [-hu + f, hw], [-hu, hw - f], [-hu, -hw + f]]):
			ring.append(m + u * q[0] + w * q[1])
		var d: Vector3 = (e[ax] as Vector3) * g[ax] * 0.5
		loft(k, [col], [ring.map(func(p): return p - d), ring.map(func(p): return p + d)])

	func rohr(k: int, col: Color, a: Vector3, b: Vector3, r1: float, seg: int, r2 := -1.0, deckel := true) -> void:
		"""a round bar / cone from a to b"""
		if r2 < 0.0:
			r2 = r1
		var d := (b - a).normalized()
		var u := d.cross(Vector3.UP if absf(d.y) < 0.9 else Vector3.RIGHT).normalized()
		var w := d.cross(u)
		var ra := []
		var rb := []
		var nn := []
		for i in seg:
			var t := TAU * (float(i) + 0.5) / float(seg)
			var q := u * cos(t) + w * sin(t)
			nn.append(q)
			ra.append(a + q * r1)
			rb.append(b + q * r2)
		for i in seg:
			var j := (i + 1) % seg
			tri(k, col, ra[i], ra[j], rb[j], nn[i], nn[j], nn[j])
			tri(k, col, ra[i], rb[j], rb[i], nn[i], nn[j], nn[i])
		if deckel:
			eck(k, col, ra, -d)
			eck(k, col, rb, d)

	func zug(k: int, col: Color, pts: Array, r1: float, seg: int, zu := false) -> void:
		"""a bent tube along the points (the pieces overlap a little at the corners)"""
		for i in range(pts.size() if zu else pts.size() - 1):
			var a: Vector3 = pts[i]
			var b: Vector3 = pts[(i + 1) % pts.size()]
			var d := (b - a).normalized() * r1 * 0.7
			rohr(k, col, a - d, b + d, r1, seg)

	func dreh(k: int, profil: Array, seg: int, von := 0.0, bis := TAU, aussen := 1.0) -> void:
		"""turned round the axle (z): profil = [[z, radius, colour of the piece to the next point] …], smooth round, flat across"""
		for p in range(profil.size() - 1):
			var z1: float = profil[p][0]
			var r1: float = profil[p][1]
			var z2: float = profil[p + 1][0]
			var r2: float = profil[p + 1][1]
			var nz := -(r2 - r1)
			var nr := z2 - z1
			var ln := maxf(sqrt(nz * nz + nr * nr), 1.0e-6)
			nz *= aussen / ln
			nr *= aussen / ln
			for i in seg:
				var a1 := lerpf(von, bis, float(i) / float(seg))
				var a2 := lerpf(von, bis, float(i + 1) / float(seg))
				var e1 := Vector3(cos(a1), sin(a1), 0)
				var e2 := Vector3(cos(a2), sin(a2), 0)
				var n1 := e1 * nr + Vector3(0, 0, nz)
				var n2 := e2 * nr + Vector3(0, 0, nz)
				var za := Vector3(0, 0, z1)
				var zb := Vector3(0, 0, z2)
				if r1 > 1.0e-5:
					tri(k, profil[p][2], e1 * r1 + za, e2 * r1 + za, e2 * r2 + zb, n1, n2, n2)
				if r2 > 1.0e-5:
					tri(k, profil[p][2], e1 * r1 + za, e2 * r2 + zb, e1 * r2 + zb, n1, n2, n1)

	func netz(mats: Array) -> ArrayMesh:
		var m := ArrayMesh.new()
		if mats.size() == 1:                                 # Lite: one material = one draw call per net
			v = [v[0] + v[1]]
			n = [n[0] + n[1]]
			c = [c[0] + c[1]]
		for k in v.size():
			if (v[k] as PackedVector3Array).is_empty():
				continue
			var a := []
			a.resize(Mesh.ARRAY_MAX)
			a[Mesh.ARRAY_VERTEX] = v[k]
			a[Mesh.ARRAY_NORMAL] = n[k]
			a[Mesh.ARRAY_COLOR] = c[k]
			m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
			m.surface_set_material(m.get_surface_count() - 1, mats[k])
		return m


# ==== Masse der Bild-Teile =====================================================================================================
static func masse(m) -> Dictionary:
	"""all numbers the parts share, from the sliders (rad_d, spur, radstand, federweg)"""
	var r: float = m.r()
	var b: float = m.rad_b()
	var hs := float(m.bp["spur"]) * 0.5
	var quad: bool = m.art == "q4"
	var hw := b * 0.5 + 0.012                              # half width of the fender
	var rf := r * 1.22                                     # its outer radius
	var ende := asin(1.0 / 3.48)                           # it ends 1/3 radius above the hub (sketch)
	var s := Vector2(r, b * 0.5).length()
	if quad:
		s = maxf(s, maxf(Vector2(r * 1.17 * cos(ende), hw).length(), Vector2(rf * cos(ende), hw - 0.02).length()))
	s += RAND
	var dick := 0.022 if quad else 0.026                   # swing arm / rocker (across)
	# from outside to inside: wheel (all the way round), arm, body. Very narrow track with big wheels: there is no room for a wheel
	# turned by 90° - then the parts at least keep clear of the straight wheel
	var z_arm := maxf(hs - s - dick * 0.5, minf(0.072, hs - b * 0.5 - 0.012 - dick * 0.5))
	z_arm = maxf(z_arm, 0.03)
	var z_nase := maxf(z_arm - dick * 0.5 - 0.012, 0.02)
	return {"r": r, "b": b, "hs": hs, "hw": hw, "rf": rf, "ende": ende, "s": s, "dick": dick, "z_arm": z_arm, "z_nase": z_nase,
			"z_ablage": maxf(z_arm - 0.018, 0.02), "hx": absf(float((m._rad_x() as Array)[0])), "platz": hs - s - dick * 0.5 >= 0.03,
			"oben": rf if quad else r + 0.008}


static func schwenk(m) -> float:
	return float(masse(m)["s"])


static func _bei(profil: Array, x: float) -> float:
	for i in range(profil.size() - 1):
		if x <= float(profil[i + 1][0]) or i == profil.size() - 2:
			var a: Array = profil[i]
			var b: Array = profil[i + 1]
			return lerpf(float(a[1]), float(b[1]), clampf((x - float(a[0])) / maxf(float(b[0]) - float(a[0]), 1.0e-6), 0.0, 1.0))
	return 0.0


static func materialien(m) -> Array:
	"""two materials for everything: matt paint / rubber / cloth and metal (Lite: only one); the colours are in the points"""
	if not m._mat_cache.has("form"):
		var out := []
		for e in ([[0.8, 0.0]] if m.vereinfacht else [[0.88, 0.0], [0.5, 0.35]]):
			var mt := StandardMaterial3D.new()
			mt.vertex_color_use_as_albedo = true
			mt.vertex_color_is_srgb = true
			mt.roughness = e[0]
			mt.metallic = e[1]
			out.append(mt)
		m._mat_cache["form"] = out
	return m._mat_cache["form"]


static func _setze(m, par: Node3D, bau: Bau, nm: String) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.name = nm
	mi.mesh = bau.netz(materialien(m))
	par.add_child(mi)
	return mi


# ==== Karosserie, Ablage, Stossstange (ein Netz) ================================================================================
static func rumpf(m, rb: Node3D, rm: Vector3) -> void:
	var f: Dictionary = FORM[m.art]
	var g := masse(m)
	var bau := Bau.new()
	var hl := rm.x * 0.5
	var seg := 4 if m.vereinfacht else 7
	_karosserie(bau, f, g, hl, rm.z * 0.5, m.art == "q4")
	_ablage(bau, f, g, hl, rm.y * 0.5, seg, m.vereinfacht)
	_stossstange(bau, f, g, hl, seg)
	if m.art == "q4":
		for sx in [-1.0, 1.0]:                             # bolts of the swing arms and the springs
			for sz in [-1.0, 1.0]:
				var p := schwinge_fuss(m, g, sx)
				bau.rohr(METALL, DUNKEL, Vector3(p.x, p.y, sz * float(g["z_nase"]) * 0.8), Vector3(p.x, p.y, sz * (float(g["z_arm"]) + 0.015)), 0.017, seg)
				var o := feder_oben(m, g, sx)
				bau.rohr(METALL, DUNKEL, Vector3(o.x, o.y, sz * float(g["z_nase"]) * 0.8), Vector3(o.x, o.y, sz * (float(g["z_arm"]) + 0.017)), 0.010, seg)
	else:
		var geo: Dictionary = m._wippen_geo(1)
		var piv: Vector2 = geo["piv"]
		for sz in [-1.0, 1.0]:
			bau.rohr(METALL, DUNKEL, Vector3(piv.x, piv.y, sz * float(g["z_nase"]) * 0.8), Vector3(piv.x, piv.y, sz * (float(g["z_arm"]) + 0.012)), 0.018, seg)
		# the differential bar on the deck, free under the luggage rack
		bau.kasten(METALL, ALU, Vector3(-0.12 * float(m.bp["radstand"]) / 0.82, rm.y * 0.5 + 0.016, 0), Vector3(0.036, 0.022, 2.0 * float(g["z_arm"])), 0.005)
	_setze(m, rb, bau, "karosserie")


static func _karosserie(bau: Bau, f: Dictionary, g: Dictionary, hl: float, hb: float, quad: bool) -> void:
	var oben: Array = f["oben"]
	var unten: Array = f["unten"]
	var deck: float = f["deck"]
	var zn: float = g["z_nase"]
	var xs := []
	for p in oben + unten:
		xs.append(float(p[0]) * hl)
	# where the slopes at the front and at the back cross the edge of the light deck
	for i in [0, oben.size() - 2]:
		var a: Array = oben[i]
		var b: Array = oben[i + 1]
		xs.append(lerpf(float(a[0]), float(b[0]), (deck - float(a[1])) / (float(b[1]) - float(a[1]))) * hl)
	# Quad: wider in the middle, narrow between the wheels
	var x2: float = float(g["hx"]) - 1.17 * float(g["r"]) - 0.025
	var x1 := x2 - 0.055
	var breit := quad and x1 > 0.015 and hb > zn + 0.01
	if breit:
		xs.append_array([-x2, -x1, x1, x2])
	xs.sort()
	var ringe := []
	var letzte := -INF
	for x in xs:
		if x - letzte < 0.0005:
			continue
		letzte = x
		var yo := _bei(oben, x / hl)
		var yu := _bei(unten, x / hl)
		var w := zn
		if breit:
			w = lerpf(hb, zn, clampf((absf(x) - x1) / (x2 - x1), 0.0, 1.0))
		var h := yo - yu
		var cu := minf(0.018, h * 0.4)
		var yd := clampf(minf(deck, yo - 0.002), yu + cu, yo)
		var co := clampf(yo - yd, 0.0, 0.032) * 0.8
		ringe.append([Vector3(x, yu, -w + cu), Vector3(x, yu, w - cu), Vector3(x, yu + cu, w), Vector3(x, yd, w), Vector3(x, yo, w - co),
				Vector3(x, yo, -w + co), Vector3(x, yd, -w), Vector3(x, yu + cu, -w)])
	var o := OLIV
	var d := DECK
	for i in range(ringe.size() - 1):                      # (light: only the pieces above the edge of the deck)
		var hell: bool = minf((ringe[i][4] as Vector3).y, (ringe[i + 1][4] as Vector3).y) >= deck - 0.001
		bau.loft(MATT, [o, o, o, d, d, d, o, o] if hell else [o], [ringe[i], ringe[i + 1]], false)
	bau.eck(MATT, o, ringe[0], Vector3.LEFT)
	bau.eck(MATT, o, ringe[-1], Vector3.RIGHT)


static func _ablage(bau: Bau, f: Dictionary, g: Dictionary, hl: float, deck_y: float, seg: int, lite: bool) -> void:
	var za: float = g["z_ablage"]
	var x1 := float(f["ab"][0]) * hl
	var x2 := float(f["ab"][1]) * hl
	var y0 := deck_y + float(f["ablage"])
	var y1 := y0 + PLATTE
	var yg := deck_y + float(f["gelaender"])
	var rr := 0.0085
	for sz in [-1.0, 1.0]:                                 # frame and slats
		bau.kasten(METALL, RAHMEN, Vector3((x1 + x2) * 0.5, (y0 + y1) * 0.5, sz * (za - 0.009)), Vector3(x2 - x1, PLATTE, 0.018))
	for x in [x1 + 0.009, x2 - 0.009]:
		bau.kasten(METALL, RAHMEN, Vector3(x, (y0 + y1) * 0.5, 0), Vector3(0.018, PLATTE, 2.0 * za))
	if lite:
		bau.kasten(METALL, RAHMEN, Vector3((x1 + x2) * 0.5, y1 - 0.006, 0), Vector3(x2 - x1, 0.006, 2.0 * za))
	else:
		for i in 5:
			bau.kasten(METALL, RAHMEN, Vector3((x1 + x2) * 0.5, y1 - 0.005, za * (-0.64 + 0.32 * i)), Vector3(x2 - x1, 0.008, minf(0.026, za * 0.24)))
	# the low rail: one closed tube on posts; on the Mover the posts stand on the deck (the one over the differential on the frame)
	var zg := za - rr
	bau.zug(METALL, DUNKEL, [Vector3(x1 + rr, yg, -zg), Vector3(x2 - rr, yg, -zg), Vector3(x2 - rr, yg, zg), Vector3(x1 + rr, yg, zg)], rr, seg, true)
	var px := [x1 + rr, float(f["pfosten"][0]) * hl, float(f["pfosten"][1]) * hl, x2 - rr]
	for i in 4:
		for sz in [-1.0, 1.0]:
			bau.rohr(METALL, DUNKEL, Vector3(px[i], y0 + 0.004 if i == 2 else deck_y - 0.003, sz * zg), Vector3(px[i], yg, sz * zg), rr, 3 if lite else seg, -1.0, false)
	# roll bag with two straps, along the vehicle
	var t: Array = f["tasche"]
	var tx1 := float(t[0]) * hl
	var tx2 := float(t[1]) * hl
	var h := minf(float(t[2]), (tx2 - tx1) * 0.8)
	var tw := minf(0.115, zg - rr - 0.006)
	var my := y1 + h * 0.5
	var n := 8 if lite else 12
	var ringe := []
	var ec := minf(0.03, (tx2 - tx1) * 0.2)
	for e in ([[0.0, 0.7], [ec, 1.0]] if lite else [[0.0, 0.62], [ec * 0.25, 0.84], [ec * 0.6, 0.96], [ec, 1.0]]):
		ringe.append(_oval(tx1 + float(e[0]), my, tw, h * 0.5, float(e[1]), n))
	var ende := ringe.size()
	for i in range(ende - 1, -1, -1):
		var q: Vector3 = ringe[i][0]
		ringe.append(ringe[i].map(func(p): return Vector3(tx1 + tx2 - q.x, p.y, p.z)))
	bau.loft(MATT, [TASCHE], ringe)
	for rx in f["riemen"]:
		var x := float(rx) * hl
		bau.loft(MATT, [RIEMEN], [_oval(x - 0.0085, my, tw + 0.003, h * 0.5 + 0.003, 1.0, n), _oval(x + 0.0085, my, tw + 0.003, h * 0.5 + 0.003, 1.0, n)])
	if f.has("kanister"):
		var k: Array = f["kanister"]
		var kx := (float(k[0]) + float(k[1])) * 0.5 * hl
		var kl := (float(k[1]) - float(k[0])) * hl
		var kw := minf(0.15, zg * 1.5)
		var kh: float = k[2]
		bau.kasten(MATT, ROT, Vector3(kx, y1 + kh * 0.5, 0), Vector3(kl, kh, kw), 0.007)
		if not lite:
			bau.rohr(MATT, DUNKEL, Vector3(kx, y1 + kh, kw * 0.3), Vector3(kx, y1 + kh + 0.012, kw * 0.3), 0.012, seg)
			bau.zug(MATT, ROT, [Vector3(kx, y1 + kh, kw * 0.08), Vector3(kx, y1 + kh + 0.014, 0.0), Vector3(kx, y1 + kh + 0.014, -kw * 0.25), Vector3(kx, y1 + kh, -kw * 0.33)], 0.005, 4)


static func _oval(x: float, my: float, a: float, b: float, k: float, n: int) -> Array:
	"""a soft rounded rectangle across the vehicle"""
	var out := []
	for i in n:
		var t := TAU * (float(i) + 0.5) / float(n)
		out.append(Vector3(x, my + b * k * signf(sin(t)) * pow(absf(sin(t)), 0.62), a * k * signf(cos(t)) * pow(absf(cos(t)), 0.62)))
	return out


static func _stossstange(bau: Bau, f: Dictionary, g: Dictionary, hl: float, seg: int) -> void:
	"""bent tube bumper between the front wheels with a small winch"""
	var s: Array = f["stoss"]
	var oben: Array = f["oben"]
	var nase := float(oben[-1][0]) * hl
	var xv := maxf(float(g["hx"]) + minf(float(s[0]), float(g["r"]) * 0.72), nase + 0.06)
	var zb := maxf(float(g["z_nase"]) - 0.012, 0.018)
	var y1 := float(s[1])
	var y2 := float(s[2])
	for sz in [-1.0, 1.0]:
		bau.zug(METALL, DUNKEL, [Vector3(nase - 0.035, y1, sz * zb), Vector3(xv, y1, sz * zb), Vector3(xv, y2, sz * zb), Vector3(nase - 0.035, y2, sz * zb)], 0.012, seg)
	for y in [y1, y2]:
		bau.rohr(METALL, DUNKEL, Vector3(xv, y, -zb), Vector3(xv, y, zb), 0.012, seg)
	# winch: drum between two orange cheeks
	var ym := (y1 + y2) * 0.5
	var xw := clampf((nase + xv) * 0.5, nase + 0.028, xv - 0.02)
	var zw := minf(0.055, zb - 0.02)
	bau.rohr(METALL, ALU, Vector3(xw, ym, -zw), Vector3(xw, ym, zw), 0.017, seg)
	for sz in [-1.0, 1.0]:
		bau.kasten(MATT, ORANGE, Vector3(xw, ym, sz * zw), Vector3(minf(0.056, (xv - nase)), 0.044, 0.016), 0.006)
	bau.kasten(METALL, DUNKEL, Vector3(xw - 0.012, ym - 0.016, 0), Vector3(0.03, 0.012, 2.0 * zb))


# ==== Räder ====================================================================================================================
static func rad(m, rb: Node3D, i: int) -> void:
	var w: Dictionary = m.raeder[i]
	var g := masse(m)
	var lite: bool = m.vereinfacht
	var s := float(w["s"])
	var k := Node3D.new()                                  # wheel centre (follows the spring)
	k.name = "rad_" + str(w["key"])
	rb.add_child(k)
	var lenk := Node3D.new()                               # steering (about Y)
	lenk.name = "lenk"
	k.add_child(lenk)
	var dreh := Node3D.new()                               # spinning (about Z)
	dreh.name = "dreh"
	lenk.add_child(dreh)
	# every kind of net once per vehicle, used by all wheels
	if not m._netze.has("rad"):
		var br := Bau.new()
		_reifen(br, g, lite)
		m._netze["rad"] = br.netz(materialien(m))
	_teil(dreh, m._netze["rad"], "reifen")
	var seite := "_l" if s < 0.0 else "_r"
	if not m._netze.has("traeger" + seite):
		var bt := Bau.new()
		_traeger(bt, g, s, m.art == "q4", lite)
		m._netze["traeger" + seite] = bt.netz(materialien(m))
		var bb := Bau.new()
		_buegel(bb, g, s, lite)
		m._netze["buegel" + seite] = bb.netz(materialien(m))
	_teil(lenk, m._netze["traeger" + seite], "traeger")
	_teil(k, m._netze["buegel" + seite], "buegel")
	w["knoten"] = k
	w["lenk"] = lenk
	w["dreh"] = dreh
	if m.art != "q4":
		return
	if not m._netze.has("schwinge"):
		var ba := Bau.new()                                # length 1 along x (stretched)
		ba.loft(METALL, [ALU], [_balken_ring(0.0, 0.040, float(g["dick"])), _balken_ring(1.0, 0.030, float(g["dick"]))])
		m._netze["schwinge"] = ba.netz(materialien(m))
		var bf := Bau.new()
		_federbein(bf, lite)
		m._netze["feder"] = bf.netz(materialien(m))
	w["arm"] = _teil(rb, m._netze["schwinge"], "schwinge_" + str(w["key"]))
	w["feder"] = _teil(rb, m._netze["feder"], "federbein_" + str(w["key"]))


static func _teil(par: Node3D, mesh: Mesh, nm: String) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.name = nm
	mi.mesh = mesh
	par.add_child(mi)
	return mi


static func _reifen(bau: Bau, g: Dictionary, lite: bool) -> void:
	var r: float = g["r"]
	var b: float = g["b"]
	var seg := 14 if lite else 28
	var ra := r * (1.0 if lite else 0.93)
	var q := b * 0.5
	bau.dreh(MATT, [[-q * 0.8, r * 0.50, REIFEN], [-q, r * 0.64, REIFEN], [-q, r * 0.82, STOLLEN if lite else REIFEN], [-q * 0.8, ra, REIFEN], [q * 0.8, ra, STOLLEN if lite else REIFEN],
			[q, r * 0.82, REIFEN], [q, r * 0.64, REIFEN], [q * 0.8, r * 0.50, REIFEN]], seg)
	# rim: a dish on both sides, five dark openings (one sees it turn), dark hub
	for s in [-1.0, 1.0]:
		var z1: float = q * 0.8 * s
		var z2: float = q * 0.62 * s
		bau.dreh(METALL, [[z1, r * 0.50, ALU], [z1 * 1.04, r * 0.47, ALU], [z2, r * 0.42, ALU], [z2, 0.0, ALU]], 8 if lite else 16, 0.0, TAU, s)
		for j in 5:
			var a := TAU * float(j) / 5.0
			var pts := []
			for e in [[-0.34, 0.22], [0.34, 0.22], [0.40, 0.37], [-0.40, 0.37]]:
				pts.append(Vector3(cos(a + e[0]) * r * e[1], sin(a + e[0]) * r * e[1], z2 + s * 0.0015))
			bau.eck(MATT, DUNKEL, pts, Vector3(0, 0, s))
		bau.rohr(METALL, DUNKEL, Vector3(0, 0, z2 * 0.9), Vector3(0, 0, q * 0.84 * s), r * 0.167, 6 if lite else 12)
	if lite:
		return
	# tread: 14 blocks per side, staggered and slanted, pulled down over the shoulder
	var n := 14
	var hb := PI / float(n) * 0.6                           # half a block (rad)
	var rk := cos(hb)                                       # (the corners stay inside the radius)
	for s in [-1.0, 1.0]:
		for j in n:
			var a := TAU * (float(j) + (0.25 if s > 0.0 else -0.25)) / float(n)
			var quer := [[0.04, 0.90, 0.10], [0.04, 1.0, 0.10], [0.86, 1.0, -0.03], [1.0, 0.94, -0.05], [1.0, 0.78, -0.05], [0.9, 0.80, -0.04]]
			var wa := []
			for d in [-hb, hb]:
				var ring := []
				for e in quer:
					var w: float = a + d + float(e[2])
					ring.append(Vector3(cos(w) * r * float(e[1]), sin(w) * r * float(e[1]), s * q * float(e[0])))
				wa.append(ring)
			var radial := Vector3(cos(a), sin(a), 0)
			var tang := Vector3(-sin(a), cos(a), 0)
			bau.eck(MATT, STOLLEN, wa[0], -tang)
			bau.eck(MATT, STOLLEN, wa[1], tang)
			for i in 4:
				var au: Vector3 = [Vector3(0, 0, -s), radial, radial + Vector3(0, 0, s), Vector3(0, 0, s)][i]
				bau.eck(MATT, STOLLEN, [wa[0][i], wa[0][i + 1], wa[1][i + 1], wa[1][i]], au)


static func _traeger(bau: Bau, g: Dictionary, s: float, quad: bool, lite: bool) -> void:
	"""turns with the steering: axle stub, flat bar on the inner side up over the tyre, king pin; Quad: the fender"""
	var hw: float = g["hw"]
	var zi := -s * (hw + 0.010)
	var yo: float = g["oben"]
	bau.rohr(METALL, DUNKEL, Vector3(0, 0, zi - s * 0.004), Vector3(0, 0, -s * float(g["b"]) * 0.28), minf(0.016, float(g["r"]) * 0.2), 6 if lite else 10)
	bau.kasten(METALL, DUNKEL, Vector3(0, (yo + 0.008) * 0.5 - 0.008, zi), Vector3(0.034, yo + 0.024, 0.010), 0.003)
	bau.kasten(METALL, DUNKEL, Vector3(0, yo + 0.004, zi * 0.5), Vector3(0.030, 0.008, absf(zi) + 0.01))
	bau.rohr(METALL, DUNKEL, Vector3(0, yo, 0), Vector3(0, yo + 0.012, 0), 0.014, 6 if lite else 10)
	if not quad:
		return
	var r: float = g["r"]
	var ro: float = g["rf"]
	var a1: float = g["ende"]
	var a2 := PI - a1
	var seg := 7 if lite else 16
	var li := r * 1.06                                      # the lips on both sides reach down to here
	var ks := r * 1.17
	var f := KOTFL
	if lite:                                                # a plain strip, seen from both sides
		bau.dreh(MATT, [[-hw, li, f], [-hw + 0.004, ro, f], [hw - 0.004, ro, f], [hw, li, f]], seg, a1, a2)
		bau.dreh(MATT, [[-hw, li, f], [-hw + 0.004, ro - 0.003, f], [hw - 0.004, ro - 0.003, f], [hw, li, f]], seg, a1, a2, -1.0)
		return
	bau.dreh(MATT, [[-hw, li, f], [-hw, ks, f], [-hw + 0.02, ro, f], [hw - 0.02, ro, f], [hw, ks, f], [hw, li, f]], seg, a1, a2)
	var d := 0.006
	bau.dreh(MATT, [[-hw + d, li, f], [-hw + d, ks - d, f], [-hw + 0.02, ro - d, f], [hw - 0.02, ro - d, f], [hw - d, ks - d, f], [hw - d, li, f]], seg, a1, a2, -1.0)
	for sz in [-1.0, 1.0]:                                  # the edges of the lips and of the ends
		bau.dreh(MATT, [[sz * hw, li, f], [sz * (hw - d), li, f]], seg, a1, a2, sz)
	for a in [a1, a2]:
		var e := Vector3(cos(a), sin(a), 0)
		var z := Vector3(0, 0, 1)
		var au := Vector3(sin(a1), -cos(a1), 0) if a == a1 else Vector3(-sin(a1), -cos(a1), 0)
		var pa := [e * li - z * hw, e * ks - z * hw, e * ro - z * (hw - 0.02), e * ro + z * (hw - 0.02), e * ks + z * hw, e * li + z * hw]
		var pi_ := [e * li - z * (hw - d), e * (ks - d) - z * (hw - d), e * (ro - d) - z * (hw - 0.02), e * (ro - d) + z * (hw - 0.02), e * (ks - d) + z * (hw - d), e * li + z * (hw - d)]
		for i in 5:
			bau.eck(MATT, f, [pa[i], pa[i + 1], pi_[i + 1], pi_[i]], au)


static func _buegel(bau: Bau, g: Dictionary, s: float, lite: bool) -> void:
	"""goes up and down with the wheel, does not turn: from the arm up over the tyre to the king pin"""
	var z := -s * (float(g["hs"]) - float(g["z_arm"]))
	var yo := float(g["oben"]) + 0.012 + 0.006
	var seg := 4 if lite else 8
	bau.rohr(METALL, ALU, Vector3(0, 0, z - s * (float(g["dick"]) * 0.5 + 0.003)), Vector3(0, 0, z + s * (float(g["dick"]) * 0.5 + 0.003)), 0.021, seg * 2)
	bau.zug(METALL, DUNKEL, [Vector3(0, 0, z), Vector3(0, yo, z), Vector3(0, yo, 0)], 0.009, seg)


static func _federbein(bau: Bau, lite: bool) -> void:
	"""length 1 along y, 0.5 below to 0.5 above the middle (stretched): damper inside, yellow coil round it"""
	bau.rohr(METALL, DUNKEL, Vector3(0, -0.5, 0), Vector3(0, 0.05, 0), 0.0105, 6 if lite else 8)
	bau.rohr(METALL, ALU, Vector3(0, 0.0, 0), Vector3(0, 0.5, 0), 0.006, 6)
	for y in [-0.40, 0.42]:
		bau.rohr(METALL, DUNKEL, Vector3(0, y - 0.03, 0), Vector3(0, y + 0.03, 0), 0.019, 6 if lite else 10)
	if lite:
		bau.rohr(MATT, GELB, Vector3(0, -0.36, 0), Vector3(0, 0.38, 0), 0.016, 6, -1.0, false)
		return
	var wind := 6
	var n := wind * 8
	var alt := []
	for i in n + 1:
		var t := TAU * float(wind) * float(i) / float(n)
		var y := lerpf(-0.37, 0.39, float(i) / float(n))
		var e := Vector3(cos(t), 0, sin(t))
		var ring := []
		for q in [[0.0, 0.028], [0.0033, 0.0], [0.0, -0.028], [-0.0033, 0.0]]:   # (y is squeezed by the length ~ 0.13 m)
			ring.append(e * (0.0155 + float(q[0])) + Vector3(0, y + float(q[1]), 0))
		if i > 0:
			bau.loft(MATT, [GELB], [alt, ring], false)
		alt = ring


static func _balken_ring(x: float, h: float, d: float) -> Array:
	"""cross section of an arm (height h, thickness d) with bevelled edges"""
	var f := 0.006
	var a := h * 0.5
	var b := d * 0.5
	return [Vector3(x, -a, -b + f), Vector3(x, -a, b - f), Vector3(x, -a + f, b), Vector3(x, a - f, b), Vector3(x, a, b - f), Vector3(x, a, -b + f), Vector3(x, a - f, -b), Vector3(x, -a + f, -b)]


static func schwinge_fuss(m, g: Dictionary, sx: float) -> Vector3:
	"""Quad: where the swing arm is hinged on the body (z = 0)"""
	var hx: float = g["hx"]
	return Vector3(sx * maxf(hx - 1.2 * float(g["r"]), hx * 0.3), clampf(m.feder_oben_lokal(0).y + 0.02, -0.055, 0.02), 0)


static func feder_oben(_m, g: Dictionary, sx: float) -> Vector3:
	var hx: float = g["hx"]
	return Vector3(sx * maxf(hx - 1.17 * float(g["r"]), hx * 0.3), 0.062, 0)


static func strecke(a: Vector3, b: Vector3, laengs: int) -> Transform3D:
	"""a net of length 1 (laengs 0: along x from a to b, 1: along y centred) between two points; the thickness stays"""
	var d := b - a
	var ln := maxf(d.length(), 0.001)
	var e := d / ln
	var z := Vector3(0, 0, 1)                              # (all of these lie in planes along the vehicle)
	if laengs == 0:
		return Transform3D(Basis(e * ln, z.cross(e).normalized(), z), a)
	return Transform3D(Basis(e.cross(z).normalized(), e * ln, z), (a + b) * 0.5)


static func quad_rad(m, w: Dictionary, nabe: Vector3) -> void:
	"""every step: swing arm from the body to the wheel, spring from the body to the arm"""
	if not w.has("anker"):                                 # (fixed points: once per wheel)
		var g := masse(m)
		var z := Vector3(0, 0, float(w["s"]) * float(g["z_arm"]))
		var sx := signf(float(w["x"]))
		w["anker"] = [schwinge_fuss(m, g, sx) + z, feder_oben(m, g, sx) + z]
	var fuss: Vector3 = w["anker"][0]
	var ende := Vector3(nabe.x, nabe.y, fuss.z)
	(w["arm"] as Node3D).transform = strecke(fuss, ende, 0)
	(w["feder"] as Node3D).transform = strecke(fuss.lerp(ende, 0.52), w["anker"][1], 1)


# ==== Wippen des Movers ==========================================================================================================
static func wippen(m, rb: Node3D) -> void:
	"""per side the rocker (front wheel - pivot - bogie) and the bogie (middle and rear wheel), each one rigid net"""
	var geo: Dictionary = m._wippen_geo(1)
	var g := masse(m)
	var lite: bool = m.vereinfacht
	var d: float = g["dick"]
	var h := Bau.new()
	_arm(h, geo["f"], d, 0.044, 0.034)
	_arm(h, geo["b"], d, 0.044, 0.036)
	_scheibe(h, Vector2.ZERO, 0.033, d + 0.010, lite)
	var b := Bau.new()
	_arm(b, geo["m"], d - 0.004, 0.040, 0.032)
	_arm(b, geo["h"], d - 0.004, 0.040, 0.032)
	_scheibe(b, Vector2.ZERO, 0.029, d + 0.012, lite)
	var nh := h.netz(materialien(m))
	var nb := b.netz(materialien(m))
	m.wippen_knoten = []
	for s in [-1, 1]:
		m.wippen_knoten.append([_teil(rb, nh, "wippe_%s" % ("l" if s < 0 else "r")), _teil(rb, nb, "bogie_%s" % ("l" if s < 0 else "r"))])
	m._netze["z_arm"] = g["z_arm"]


static func _arm(bau: Bau, ziel: Vector2, d: float, h1: float, h2: float) -> void:
	"""a tapered bar from the pivot (origin) to ziel"""
	var ln := maxf(ziel.length(), 0.001)
	var bas := Basis(Vector3(0, 0, 1), ziel.angle())
	var ringe := []
	for e in [[0.0, h1], [0.75, lerpf(h1, h2, 0.85)], [1.0, h2]]:
		ringe.append(_balken_ring(float(e[0]) * ln, float(e[1]), d).map(func(p): return bas * p))
	bau.loft(METALL, [ALU], ringe)


static func _scheibe(bau: Bau, p: Vector2, r: float, d: float, lite: bool) -> void:
	bau.rohr(METALL, DUNKEL, Vector3(p.x, p.y, -d * 0.5), Vector3(p.x, p.y, d * 0.5), r, 8 if lite else 16)


static func wippen_stellen(m) -> void:
	for i in 2:
		var s := -1 if i == 0 else 1
		var g: Dictionary = m._wippen_geo(s)
		var rho: float = m.wippe * (1.0 if s < 0 else -1.0)
		var z := float(s) * float(m._netze["z_arm"])
		var piv: Vector2 = g["piv"]
		var bpv: Vector2 = piv + (g["b"] as Vector2).rotated(rho)
		(m.wippen_knoten[i][0] as Node3D).transform = Transform3D(Basis(Vector3(0, 0, 1), rho), Vector3(piv.x, piv.y, z))
		(m.wippen_knoten[i][1] as Node3D).transform = Transform3D(Basis(Vector3(0, 0, 1), rho + float(m.bogie[i])), Vector3(bpv.x, bpv.y, z))
