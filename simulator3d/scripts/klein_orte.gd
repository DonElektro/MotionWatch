extends RefCounted
## Kleine Objekte (Nr. haeuser-4): was für ein Boden ist wo, und was steht dort fest (Beete, Töpfe, Giesskanne)? Nur lesen: Ferienpark aus den
## Regeln von ferienpark.gd (Wege, Plätze, Uferlinie), alle anderen Szenen aus den flachen Platten, die scenes.gd hinlegt (Strasse, Weg,
## Terrasse, Kies). Liefert klein_streu.gd:
##   boden(x, z) -> wiese | wald | sand | ufer | nass | kies | rasen | weide | "" (nichts hinlegen)
##   fest        -> [[Art, Fassung, Lage, Farbe], …] in der Welt, nahe()  -> Uferlinie und Bach in einem Feld

var m
var sc
var fp = null                            # ferienpark.gd, wenn er die Welt ist
var boden_y: Callable                    # Höhe genau wie gezeichnet
var platten: Array = []                  # [Lage umgekehrt, halbe Breite, halbe Tiefe]: hier liegt nichts
var tabu: Array = []                     # [Vector2, Radius]: Türen, Sensoren, Velo, Wege der Besucher
var fest: Array = []
var alte: Array = []                     # Blütenkugeln der alten Beete: nur noch im Wärmebild
var _rect: Array = []


func _init(main) -> void:
	m = main
	sc = m.scenes
	fp = sc.data.get("ferienpark")
	boden_y = func(x: float, z: float) -> float: return float(m.ground_y(x, z))
	if fp != null:
		var g: Callable = load("res://scripts/wege.gd").grid_fn(Callable(fp, "H"), -fp.NEAR, 6.4 if fp.lite else 4.0)
		boden_y = func(x: float, z: float) -> float:
			var q: Vector3 = fp.inv * Vector3(x, 0, z)
			return float(g.call(q.x, q.z)) - float(fp.h0)
		_rect = fp._paved_rects()
	_platten()
	_tabu()
	if fp != null:
		_park()
	_haus()
	_alte_beete()


# ---- Boden ----------------------------------------------------------------------------------------------------------------
func _platten() -> void:
	for n: Node in sc.root.find_children("*", "MeshInstance3D", true, false):
		var g := n as MeshInstance3D
		if (g.layers & 2) == 0 or not g.mesh is BoxMesh or g.is_queued_for_deletion():      # die Platte im Wärmebild: die sichtbare Strasse ist oft ersetzt
			continue
		var s: Vector3 = (g.mesh as BoxMesh).size * g.global_transform.basis.get_scale()
		if s.y > 0.13 or minf(s.x, s.z) < 0.4 or absf(g.global_position.y - float(m.ground_y(g.global_position.x, g.global_position.z))) > 0.2:
			continue
		platten.append([g.global_transform.orthonormalized().affine_inverse(), s.x / 2.0, s.z / 2.0])


func platten_bei(x: float, z: float, r: float) -> Array:
	return platten.filter(func(p: Array) -> bool:
		var q: Vector3 = p[0] * Vector3(x, 0, z)
		return absf(q.x) < float(p[1]) + r and absf(q.z) < float(p[2]) + r)


static func auf(liste: Array, x: float, z: float, luft: float) -> bool:
	for p: Array in liste:
		var q: Vector3 = p[0] * Vector3(x, 0, z)
		if absf(q.x) < float(p[1]) + luft and absf(q.z) < float(p[2]) + luft:
			return true
	return false


func _tabu() -> void:
	for k: String in ["door", "pir", "bike", "tent"]:
		if m.obj.has(k) and m.obj[k] is Vector3:
			tabu.append([Vector2(m.obj[k].x, m.obj[k].z), 1.5 if k != "pir" else 2.0])
	if sc.data.has("gate"):
		for i in range(4):
			tabu.append([Vector2(sc.data["gate"].x, sc.data["gate"].z + i * 1.2 - 1.2), 1.1])
	if sc.data.has("platz"):
		tabu.append([Vector2(sc.data["platz"][0].x, sc.data["platz"][0].z), 2.2])
	if fp != null:
		for d: Array in fp.bib.doors:
			var v: Vector3 = fp.park.transform * ((d[0] as Vector3) + Basis(Vector3.UP, float(d[1])) * Vector3(0, 0, 1.1))
			tabu.append([Vector2(v.x, v.z), 1.5])
		for e: Array in fp.ERLEBNIS:                            # dort spielen die Abläufe der Erlebniswelt
			if float(e[5]) > 0.0:
				var v: Vector3 = fp.WG(e[3], e[4])
				tabu.append([Vector2(v.x, v.z), minf(float(e[5]), 3.0)])


func boden(x: float, z: float) -> String:
	if fp == null:
		return "wiese"
	var q: Vector3 = fp.inv * Vector3(x, 0, z)
	if str(fp.place) != "" and Vector2(q.x, q.z).distance_to(fp.place_c) < float(fp.place_r):
		return "wiese"
	return park_boden(q.x, q.z)


func park_boden(x: float, z: float) -> String:
	if absf(x) > 315.0 or absf(z) > 310.0:
		return ""
	var d: float = z - float(fp.zs(x))
	var strand := x > -168.0 and x < 66.0
	if d < 1.6:
		return "nass" if d > -2.2 else ""
	if absf(d - 30.0) < 1.7:
		return ""                                                # die Promenade
	if fp._on_way(x, z, 2.45) or (x > -189.0 and x < -181.0 and z > -106.0 and z < 74.0) or (x < -184.0 and absf(z + 58.0) < 3.5) \
			or (absf(x + 291.0) < 3.5 and z > -60.0 and z < 37.0) or (x > -264.0 and x < -212.0 and z > -92.0 and z < -64.0):
		return ""
	var cd: float = absf(x - float(fp.creek_x(z)))
	if cd < 4.5:
		return "nass" if cd > 1.1 else ""
	for p: Array in _rect:
		if x > float(p[0]) - 0.3 and x < float(p[2]) + 0.3 and z > float(p[1]) - 0.3 and z < float(p[3]) + 0.3:
			if p[4] == fp.C_PITCH:
				return "rasen"
			if float(p[1]) == -38.0:
				return "kies"                                       # Stellplätze der Wohnmobile
			if float(p[1]) in [44.0, 88.0, -45.0]:
				return "weide"                                      # Streichelzoo, Pfadilager, Dorf
			return ""
	if d < 26.0 and strand:
		return "sand"
	if d < 7.0:
		return "ufer"
	return "wald" if z > 111.0 + 5.0 * sin(x * 0.05) + 3.0 * sin(x * 0.13) else "wiese"


func wasserlinien(von: Vector2, gross: float) -> Array:
	"""[Ort in der Welt, strand | schilf | boeschung | bach] in diesem Feld"""
	var out := []
	if fp == null:
		return out
	var c: Vector3 = fp.inv * Vector3(von.x + gross / 2.0, 0, von.y + gross / 2.0)
	var r := gross * 0.75
	var x := ceilf((c.x - r) / 1.7) * 1.7
	while x < c.x + r:
		var z: float = float(fp.zs(x))
		if absf(z - c.z) < r and absf(x) < 310.0 and absf(x - float(fp.creek_x(z))) > 5.0 and absf(x - 80.0) > 4.0:
			out.append([fp.WG(x, z + 0.7), "strand" if x > -168.0 and x < 66.0 else "schilf"])
			if x <= -168.0 or x >= 66.0:
				out.append([fp.WG(x, z + 2.5 + 2.6 * _zahl(Vector3(x, 0, 0))), "boeschung"])
		x += 1.7
	var z2 := ceilf((c.z - r) / 2.3) * 2.3
	while z2 < c.z + r:
		var bx: float = float(fp.creek_x(z2))
		if absf(bx - c.x) < r and z2 > float(fp.zs(bx)) + 3.0 and z2 < 300.0:
			out.append([fp.WG(bx + (2.2 if int(roundf(z2 / 2.3)) % 2 == 0 else -2.2), z2), "bach"])
		z2 += 2.3
	return out.filter(func(e: Array) -> bool: return e[0].x >= von.x and e[0].x < von.x + gross and e[0].z >= von.y and e[0].z < von.y + gross)


# ---- feste Dinge ----------------------------------------------------------------------------------------------------------
func _lage(p: Vector3, rot: float, gross := 1.0) -> Transform3D:
	p.y = float(boden_y.call(p.x, p.z))
	return Transform3D(Basis(Vector3.UP, rot).scaled(Vector3.ONE * gross), p)


static func _zahl(p: Vector3, k := 0.0) -> float:
	return fposmod(sin(p.x * 12.9898 + p.z * 78.233 + k * 37.719) * 43758.5453, 1.0)


func beet(mitte: Vector3, rot: float, lang: float, erde := true, tief := 0.5, steine := true) -> void:
	"""ein Blumenbeet: Erde, Steine rundum, Stauden in Gruppen (je drei bis fünf gleiche beieinander)"""
	var b := Basis(Vector3.UP, rot)
	if erde:
		var l := _lage(mitte, rot)
		l.basis = b * Basis.from_scale(Vector3(lang, 1.0, tief / 0.5))
		fest.append(["erde", 0, l, Color.WHITE])
	if steine:
		var n := int((lang + tief) * 2.0 / 0.21)
		for i in range(n):
			var t := (lang + tief) * 2.0 * i / n
			var q := Vector3(-lang / 2.0 + t, 0, -tief / 2.0 - 0.06)
			if t > lang * 2.0 + tief:
				q = Vector3(-lang / 2.0 - 0.06, 0, tief / 2.0 - (t - lang * 2.0 - tief))
			elif t > lang + tief:
				q = Vector3(lang / 2.0 - (t - lang - tief), 0, tief / 2.0 + 0.06)
			elif t > lang:
				q = Vector3(lang / 2.0 + 0.06, 0, -tief / 2.0 + (t - lang))
			var w := mitte + b * q
			var z := _zahl(w)
			fest.append(["randstein", i % 2, _lage(w, z * TAU, 0.65 + 0.7 * _zahl(w, 5.0)), Color.WHITE.darkened(0.15 * z)])
	var k := 0
	var reihen := maxi(1, int(tief / 0.24))
	for i in range(int(lang / 0.27)):
		for j in range(reihen):
			var q := Vector3(-lang / 2.0 + 0.16 + i * 0.27, 0, (j + 0.5) / reihen * tief - tief / 2.0)
			var w := mitte + b * q
			var z := _zahl(w, 1.0)
			k += 1
			if z < 0.13:
				continue                                           # eine Lücke
			w += b * Vector3((_zahl(w, 2.0) - 0.5) * 0.13, 0, (_zahl(w, 3.0) - 0.5) * 0.1)
			var l := _lage(w, z * TAU, 0.72 + 0.4 * _zahl(w, 4.0))
			l.origin.y += 0.05 if erde else 0.1
			fest.append(["beet", int(i / 4.0 + _zahl(mitte) * 7.0) + j * 2, l, Color.WHITE])


func topf(p: Vector3, gross := 1.0) -> void:
	var z := _zahl(p)
	fest.append(["topf", 0, _lage(p, z * TAU, gross), Color(1, 1, 1).darkened(0.18 * z)])
	var l := _lage(p, z * 9.0, gross * 1.25)
	l.origin.y += 0.27 * gross
	fest.append(["topfblume", 3, l, Color.WHITE])


func _park() -> void:
	"""Ferienpark: Beete vor den Bungalows, beim Restaurant, bei der Rezeption, beim Laden; Töpfe beim Kiosk und beim WC"""
	var dort := func(x: float, z: float) -> Vector3: return fp.WG(x, z)
	var r0: float = fp.park.rotation.y
	for i in range(16):
		var x := -150.0 + 20.0 * i
		if absf(x - 170.0) < 12.0:
			continue
		beet(dort.call(x + 1.65, 9.35), r0, 2.4)                  # vor dem Geländer der Laube, neben dem Aufgang
		if i % 3 == 0:
			beet(dort.call(x - 3.55, 16.5), r0 + PI / 2.0, 3.0)
	for i in range(6):                                           # Chalets
		beet(dort.call(-160.0 + 24.0 * i + 2.1, 53.0), r0, 2.2)
		beet(dort.call(-160.0 + 24.0 * i - 2.1, 53.0), r0, 2.2)
	for e: Array in [[-23.0, -99.3, 5.0], [-37.0, -99.3, 5.0], [12.0, -101.2, 3.0], [-201.0, -75.4, 0.0], [-201.0, -61.0, 0.0], [-90.0, -78.0, 0.0]]:
		if float(e[2]) > 0.0:
			beet(dort.call(e[0], e[1]), r0, e[2])
		else:
			topf(dort.call(e[0], e[1]), 1.25)
	for x: float in [-4.5, 4.5]:                                 # beidseits der Treppe auf jeder Terrasse
		for z: float in [-62.5, -18.5, 23.5, 67.5]:
			beet(dort.call(x, z), r0, 2.2, true, 0.7)


func _haus() -> void:
	"""Garten, Mein Zuhause: Töpfe neben der Haustüre, Beet an der Hauswand, Giesskanne beim Beet"""
	if fp != null or m.door_node == null or not is_instance_valid(m.door_node) or not str(m.scene) in ["garten", "zuhause"]:
		return
	var h: Node3D = (m.door_node as Node3D).get_parent()
	if h == null or not (m.door_node as Node3D).position.is_equal_approx(Vector3(-0.5, 0, 3.52)):
		return
	var t := h.global_transform.orthonormalized()
	var r := t.basis.get_euler().y
	for x: float in [-1.35, 1.3]:
		topf(t * Vector3(x, 0, 3.82), 1.1)
	beet(t * Vector3(-3.05, 0, 3.92), r, 2.7, true, 0.55)
	beet(t * Vector3(4.82, 0, 0.4), r + PI / 2.0, 4.5, true, 0.5)
	topf(t * Vector3(5.6, 0, 7.35), 1.0)
	topf(t * Vector3(5.1, 0, 7.5), 0.75)


func _alte_beete() -> void:
	"""die Beete von scenes.gd (flache braune Kiste mit Kugeln): an jeder Kugel eine Blume, am Rand Steine, die Kugel nur noch im Wärmebild"""
	if fp != null:
		return
	var beete := []
	for n: Node in sc.root.find_children("*", "MeshInstance3D", true, false):
		var g := n as MeshInstance3D
		if (g.layers & 1) == 0 or g.is_queued_for_deletion():
			continue
		if g.mesh is BoxMesh and absf((g.mesh as BoxMesh).size.y - 0.12) < 0.001 and absf((g.mesh as BoxMesh).size.z - 1.0) < 0.001 and (g.mesh as BoxMesh).size.x >= 4.0:
			beete.append(g)
		elif g.mesh is SphereMesh and absf((g.mesh as SphereMesh).radius - 0.12) < 0.001 and g.position.y < 0.5:
			alte.append([g, g.layers])
	if beete.is_empty():
		alte.clear()
		return
	var i := 0
	for g: MeshInstance3D in beete:
		var b := g.global_transform.orthonormalized()
		var lang: float = (g.mesh as BoxMesh).size.x * g.global_transform.basis.get_scale().x
		var gemuese := i % 2 == 1
		if not gemuese:
			beet(b.origin, b.basis.get_euler().y, lang, false, 0.95)
		else:
			var von := fest.size()
			beet(b.origin, b.basis.get_euler().y, lang, false, 0.95)
			for k in range(von, fest.size()):                       # das zweite Beet: Salat und Kräuter zwischen den Blumen
				if fest[k][0] == "beet" and int(fest[k][1]) % 3 != 0:
					fest[k][0] = "salatbeet"
		if i == 0:
			var p := b * Vector3(-lang / 2.0 - 0.3, 0, 0.25)
			fest.append(["kanne", 0, _lage(p, 2.3), Color.WHITE])
		i += 1
