extends RefCounted
## Kleine Objekte (Nr. haeuser-4): was für ein Boden ist wo, und was steht dort fest (Beete, Töpfe, Obstkisten, Holzstapel)? Nur lesen:
## Ferienpark und die kompakten Orte (kompakt*.gd) aus ihren eigenen Regeln (Wege, Plätze, Uferlinie, Bach), Camping-Platz aus gelaende.gd,
## alle anderen Szenen aus den flachen Platten, die scenes.gd hinlegt (Strasse, Weg, Terrasse, Kies). Liefert klein_streu.gd:
##   boden(x, z) -> ein Boden aus klein_streu.gd NESTER, «nass» (nur Schilf und Steine) oder "" (nichts hinlegen)
##   fest        -> [[Art, Fassung, Lage, Farbe], …] in der Welt, nahe()  -> Uferlinie und Bach in einem Feld

const Worlds = preload("res://scripts/worlds.gd")
const Wege = preload("res://scripts/wege.gd")
var m
var sc
var fp = null                            # ferienpark.gd, wenn er die Welt ist
var k = null                             # kompakt.gd: Pfadilager, Hofladen, Bergdorf, Festival
var szene := ""
var im_ort := 0.0                        # Radius des Orts, wenn er in einer Welt liegt (0 = allein)
var im_tal := false                      # die Welt ist das Bergtal: ausserhalb des Orts nichts (es hat eigene Dinge)
var boden_y: Callable                    # Höhe genau wie gezeichnet
var platten: Array = []                  # [Lage umgekehrt, halbe Breite, halbe Tiefe]: hier liegt nichts
var tabu: Array = []                     # [Vector2, Radius]: Türen, Sensoren, Velo, Wege der Besucher
var fest: Array = []
var alte: Array = []                     # Blütenkugeln der alten Beete: nur noch im Wärmebild
var _rect: Array = []
var _raeume: Array = []                  # [Lage umgekehrt, Rect2]: Innenräume begehbarer Häuser
var _netze: Array = []                   # [Netz im Wärmebild, AABB in der Welt, Stoff | Haus | Holz]: noch nicht eingelesen
var _dach := {}                          # Vector2i (RASTER m) -> unter Zelt, Vordach aus Stoff, Fahrzeug, Laube oder Bühne
const RASTER := 0.25


func _init(main) -> void:
	m = main
	sc = m.scenes
	fp = sc.data.get("ferienpark")
	k = sc.data.get("kompakt")
	szene = str(m.scene)
	if Worlds.is_place(szene) and not Worlds.solo(m, szene) and Worlds.world_of(szene) != "daheim":
		im_ort = float(Worlds.PLACES[szene][5])
		im_tal = Worlds.world_of(szene) == "bergtal"
	boden_y = func(x: float, z: float) -> float: return float(m.ground_y(x, z))
	if fp != null:
		var g: Callable = Wege.grid_fn(Callable(fp, "H"), -fp.NEAR, 6.4 if fp.lite else 4.0)
		boden_y = func(x: float, z: float) -> float:
			var q: Vector3 = fp.inv * Vector3(x, 0, z)
			return float(g.call(q.x, q.z)) - float(fp.h0)
		_rect = fp._paved_rects()
	elif k != null and not k.flat:
		var gk: Callable = Wege.grid_fn(Callable(k, "H"), -k.NEAR, 4.0 if k.lite else 2.5)
		boden_y = func(x: float, z: float) -> float:
			var q: Vector3 = k.inv * Vector3(x, 0, z)
			return float(gk.call(q.x, q.z)) - float(k.h0)
	elif m.gelaende != null and m.gelaende.on:
		boden_y = Wege.grid_fn(Callable(m.gelaende, "height"), -m.gelaende.half, m.gelaende.step)
	if k != null and k.flat:                                       # auf der Scheibe des Orts (kompakt.gd _ground_place)
		var g0 := boden_y
		boden_y = func(x: float, z: float) -> float: return float(g0.call(x, z)) + (0.035 if _von_mitte(x, z) < float(k.place_r) else 0.0)
	_platten()
	_tabu()
	_drinnen()
	if fp != null and str(fp.place) == "":
		_park()
	_sonstige()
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
		if szene == "baustelle" and s.x > 40.0 and s.z > 20.0 and s.z < 30.0:
			continue                                                  # der Bauplatz selbst: dort liegen Kies und Bretter
		platten.append([g.global_transform.orthonormalized().affine_inverse(), s.x / 2.0, s.z / 2.0])


func _drinnen() -> void:
	"""Zelte, Vorzelte, Häuser, Fahrzeuge: die alten Formen stehen alle im Wärmebild (Ebene 2), ihr Stoff verrät, was es ist"""
	var arten := {m.tmat("tent"): "stoff", m.tmat("caravan"): "haus", m.tmat("tree"): "holz"}
	if m.tmats.has("car"):
		arten[m.tmats["car"]] = "haus"
	for n: Node in sc.root.find_children("*", "MeshInstance3D", true, false):
		var g := n as MeshInstance3D
		if (g.layers & 2) == 0 or g.mesh == null or g.is_queued_for_deletion() or not arten.has(g.material_override):
			continue
		if arten[g.material_override] == "holz" and not (g.mesh is ArrayMesh or g.mesh is BoxMesh):
			continue                                                   # Kronen, Stämme
		_netze.append([g, g.global_transform * g.mesh.get_aabb(), arten[g.material_override]])
	for n: Node in sc.root.find_children("begehbar", "", true, false):
		if n.get("plan") is Dictionary and (n.plan as Dictionary).has("raum"):
			_raeume.append([(n as Node3D).global_transform.affine_inverse(), (n.plan["raum"] as Rect2).grow(0.15)])


func einlesen(von: Vector2, gross: float) -> void:
	"""vor dem Bau eines Felds: die Dächer, die es berühren, ins Raster"""
	var feld := Rect2(von, Vector2(gross, gross)).grow(1.0)
	var rest := []
	for e: Array in _netze:
		var a: AABB = e[1]
		if not feld.intersects(Rect2(a.position.x, a.position.z, a.size.x, a.size.z)):
			rest.append(e)
		elif is_instance_valid(e[0]):
			_dach_dazu(e[0], str(e[2]))
	_netze = rest


func _dach_dazu(g: MeshInstance3D, art: String) -> void:
	var f := g.mesh.get_faces()
	var t := g.global_transform
	for i in range(0, f.size(), 3):
		var a := t * f[i]
		var b := t * f[i + 1]
		var c := t * f[i + 2]
		var fl := (b.x - a.x) * (c.z - a.z) - (b.z - a.z) * (c.x - a.x)      # doppelte Fläche von oben
		if absf(fl) < 0.02:
			continue
		var y := (a.y + b.y + c.y) / 3.0 - float(m.ground_y((a.x + b.x + c.x) / 3.0, (a.z + b.z + c.z) / 3.0))
		if y < 0.12 or y > ({"stoff": 6.0, "haus": 2.25, "holz": 1.3}[art] as float) or (art == "holz" and absf(fl) < 0.5):
			continue                                                   # Dachvorsprünge der Häuser zählen nicht: dort wächst Gras an der Wand
		for z in range(floori(minf(a.z, minf(b.z, c.z)) / RASTER), floori(maxf(a.z, maxf(b.z, c.z)) / RASTER) + 1):
			for x in range(floori(minf(a.x, minf(b.x, c.x)) / RASTER), floori(maxf(a.x, maxf(b.x, c.x)) / RASTER) + 1):
				if _dach.has(Vector2i(x, z)):
					continue
				var px := (x + 0.5) * RASTER
				var pz := (z + 0.5) * RASTER
				var u := ((b.x - px) * (c.z - pz) - (b.z - pz) * (c.x - px)) / fl
				var v := ((c.x - px) * (a.z - pz) - (c.z - pz) * (a.x - px)) / fl
				if u > -0.08 and v > -0.08 and u + v < 1.08:
					_dach[Vector2i(x, z)] = true


func drinnen(x: float, z: float, luft: float) -> bool:
	"""in oder unter Zelt, Vorzelt, Haus, Fahrzeug (luft: so weit ragt das Ding zur Seite)"""
	for r: Array in _raeume:
		var q: Vector3 = r[0] * Vector3(x, 0, z)
		if (r[1] as Rect2).has_point(Vector2(q.x, q.z)):
			return true
	var n := ceili(luft / RASTER)
	var k0 := Vector2i(floori(x / RASTER), floori(z / RASTER))
	for j in range(-n, n + 1):
		for i in range(-n, n + 1):
			if _dach.has(k0 + Vector2i(i, j)):
				return true
	return false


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
	for was: String in ["door", "pir", "bike", "tent"]:
		if m.obj.has(was) and m.obj[was] is Vector3:
			tabu.append([Vector2(m.obj[was].x, m.obj[was].z), 1.5 if was != "pir" else 2.0])
	if sc.data.has("gate"):
		for i in range(4):
			tabu.append([Vector2(sc.data["gate"].x, sc.data["gate"].z + i * 1.2 - 1.2), 1.1])
	if sc.data.has("platz"):
		tabu.append([Vector2(sc.data["platz"][0].x, sc.data["platz"][0].z), 2.2])
	for wo: Variant in [fp, k]:
		if wo == null:
			continue
		for d: Array in wo.bib.doors:
			var v: Vector3 = wo.park.transform * ((d[0] as Vector3) + Basis(Vector3.UP, float(d[1])) * Vector3(0, 0, 1.1))
			tabu.append([Vector2(v.x, v.z), 1.5])
	if fp != null:
		for e: Array in fp.ERLEBNIS:                            # dort spielen die Abläufe der Erlebniswelt
			if float(e[5]) > 0.0:
				var v: Vector3 = fp.WG(e[3], e[4])
				tabu.append([Vector2(v.x, v.z), minf(float(e[5]), 3.0)])


func _von_mitte(x: float, z: float) -> float:
	"""m von der Mitte des Orts (kompakte Orte: MoveEye steht nicht in der Mitte)"""
	if k != null:
		var q: Vector3 = k.inv * Vector3(x, 0, z)
		return Vector2(q.x, q.z).length()
	return Vector2(x, z).length()


func boden(x: float, z: float) -> String:
	if im_ort > 0.0 and _von_mitte(x, z) > im_ort - (0.5 if im_tal else 0.0):
		if im_tal or fp == null:
			return ""
	elif im_ort > 0.0 or fp == null:
		return _kompakt(x, z) if k != null else _ort(x, z)
	var q: Vector3 = fp.inv * Vector3(x, 0, z)
	return park_boden(q.x, q.z)


func _ort(x: float, z: float) -> String:
	"""die alten Szenen von scenes.gd und szenenplus.gd; MoveEye steht im Nullpunkt"""
	match szene:
		"wald":
			return "wald" if absf(z + 12.0) > 1.9 else ""
		"wild":
			return "wald" if z < -32.0 or absf(x) > 28.0 else "weide"
		"seeufer":
			if im_tal:                                               # der echte Bergsee, nicht die Platte der alten Szene
				if _im_see(x, z):
					return "nass" if _see_nah(x, z, 1.7, false) else ""
				return "ufer" if _see_nah(x, z, 4.0, true) else "wiese"
			return "" if z < -26.4 else ("nass" if z < -24.9 else ("ufer" if z < -21.5 else "wiese"))
		"bauernhof":
			return "hof" if Vector2(x - 9.0, (z + 20.0) * 1.3).length() < 11.0 else ("weide" if x < -14.0 else "wiese")
		"baustelle":
			return "bau" if absf(x) < 21.8 and z < -4.1 and z > -29.8 else "wiese"
		"camping", "camping_voll", "stellplatz", "velodieb", "parkplatz":
			if m.gelaende != null and m.gelaende.on_path(Vector2(x, z), 0.25):
				return ""
			if szene == "camping_voll" and absf(z + 14.8) < 1.7:
				return ""
			return "camp"
	return "wiese"


func _im_see(x: float, z: float) -> bool:
	var bt = sc.data["bergtal"]
	var q: Vector3 = bt.inv * Vector3(x, 0, z)
	return str(bt.zone(q.x, q.z)) == "lake" or (z < -24.6 and z > -95.5)      # dort liegt die Wasserplatte der alten Szene


func _see_nah(x: float, z: float, weit: float, see: bool) -> bool:
	"""ist weit m daneben See (see) oder Land?"""
	for i in range(6):
		if _im_see(x + cos(i * TAU / 6.0) * weit, z + sin(i * TAU / 6.0) * weit) == see:
			return true
	return false


func _kompakt(x: float, z: float) -> String:
	"""Park-Koordinaten des Orts: Wege, Bach und die gemalten Flächen (kompakt_*.gd paint)"""
	var q3: Vector3 = k.inv * Vector3(x, 0, z)
	var q := Vector2(q3.x, q3.z)
	if k._on_way(q.x, q.y, 0.15):
		return ""
	for c: Array in k.creeks:
		var d: float = k.seg_dist(c[0], q.x, q.y) - float(c[1]) * 0.5
		if d < 1.6:
			return "nass" if d > 0.1 else ""
	match szene:
		"pfadilager":
			if q.length() < 6.0 or q.distance_to(Vector2(-6, -14)) < 9.0 or (q.x > -26.0 and q.x < 8.0 and q.y > 14.0 and q.y < 21.0):
				return "rasen"
			return "weide" if k._in_clearing(q.x, q.y) else "wald"
		"hofladen":
			for x0: float in k.PITCH_X:
				if absf(q.x - x0) < 3.6 and q.y > 24.0 and q.y < 36.0:
					return "kies"
			if (q.x > -26.0 and q.x < 22.0 and q.y > -26.0 and q.y < 14.0) or (q.x > 18.0 and q.x < 32.0 and q.y > -30.0 and q.y < -18.0):
				return "hof"
			return "weide" if q.x > 20.0 and q.y > -10.0 and q.y < 20.0 else "wiese"
		"bergdorf":
			if q.distance_to(Vector2(10, 0)) < 15.2:
				return ""
			if (q.x > -6.0 and q.x < 30.0 and q.y > -58.0 and q.y < -36.0) or (q.x > -32.0 and q.x < -16.0 and q.y > -30.0 and q.y < -4.0):
				return "kies"
			return "alp"
		"festival":
			if (absf(q.x) < 34.0 and q.y > -66.0 and q.y < -24.0) or (q.x > 50.0 and q.x < 72.0 and q.y > -16.0 and q.y < 24.0) or (absf(q.x) < 30.0 and q.y > -16.0 and q.y < 0.0):
				return "fest"
			if q.length() > 125.0:
				return "wald"
			return "zeltstadt" if q.y > 38.0 and q.y < 112.0 else "wiese"
	return "wiese"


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
	var feld := Rect2(von, Vector2(gross, gross))
	if k != null:
		for b: Array in k.creeks:
			var pts: Array = b[0]
			for i in range(pts.size() - 1):
				var a0: Vector2 = pts[i]
				var n: Vector2 = ((pts[i + 1] as Vector2) - a0)
				var t := 0.6
				while t < n.length():
					var s_ := 1.0 if int(t / 1.2) % 2 == 0 else -1.0
					var q := a0 + n.normalized() * t + n.normalized().orthogonal() * s_ * (float(b[1]) * 0.5 + 0.7)
					var w: Vector3 = k.WG(q.x, q.y)
					if feld.has_point(Vector2(w.x, w.z)):
						out.append([w, "bach"])
					t += 1.2
	if szene == "seeufer" and im_tal:
		for j in range(ceili(von.y / 1.7), ceili((von.y + gross) / 1.7)):
			for i in range(ceili(von.x / 1.7), ceili((von.x + gross) / 1.7)):
				var p := Vector3(i * 1.7, 0, j * 1.7)
				var b := boden(p.x, p.z) if p.length() < im_ort else ""
				if b == "nass" and _zahl(p, 2.0) < 0.75:
					out.append([p, "schilf"])
				elif (b == "ufer" and _zahl(p) < 0.5) or b == "nass":
					out.append([p, "boeschung"])
	elif szene == "seeufer":
		for i in range(40):
			var x := -33.0 + i * 1.7
			if absf(x - 4.0) > 2.6:                                   # dort ist der Steg
				for e: Array in [[Vector3(x, 0, -25.3), "schilf"], [Vector3(x, 0, -23.2 + 1.4 * _zahl(Vector3(x, 0, 0))), "boeschung"]]:
					if feld.has_point(Vector2(x, e[0].z)):
						out.append(e)
	if fp == null or (str(fp.place) != "" and im_ort <= 0.0):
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
	return out.filter(func(e: Array) -> bool: return feld.has_point(Vector2(e[0].x, e[0].z)))


# ---- feste Dinge ----------------------------------------------------------------------------------------------------------
func _lage(p: Vector3, rot: float, gross := 1.0) -> Transform3D:
	p.y = float(boden_y.call(p.x, p.z))
	return Transform3D(Basis(Vector3.UP, rot).scaled(Vector3.ONE * gross), p)


static func _zahl(p: Vector3, saat := 0.0) -> float:
	return fposmod(sin(p.x * 12.9898 + p.z * 78.233 + saat * 37.719) * 43758.5453, 1.0)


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
	var reihen := maxi(1, int(tief / 0.24))
	for i in range(int(lang / 0.27)):
		for j in range(reihen):
			var q := Vector3(-lang / 2.0 + 0.16 + i * 0.27, 0, (j + 0.5) / reihen * tief - tief / 2.0)
			var w := mitte + b * q
			var z := _zahl(w, 1.0)
			if z < 0.13:
				continue                                           # eine Lücke
			w += b * Vector3((_zahl(w, 2.0) - 0.5) * 0.13, 0, (_zahl(w, 3.0) - 0.5) * 0.1)
			var l := _lage(w, z * TAU, 0.72 + 0.4 * _zahl(w, 4.0))
			l.origin.y += 0.05 if erde else 0.1
			fest.append(["beet", int(i / 4.0 + _zahl(mitte) * 7.0) + j * 2, l, Color.WHITE])


func topf(p: Vector3, gross := 1.0) -> void:
	var z := _zahl(p)
	fest.append(["topf", 0, _lage(p, z * TAU, gross), Color(1, 1, 1).darkened(0.18 * z)])
	var l := _lage(p, z * 9.0, gross * 0.95)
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
		_beet_frei(dort.call(x + 1.65, 9.35), r0, 2.4)                  # vor dem Geländer der Laube, neben dem Aufgang
		if i % 3 == 0:
			_beet_frei(dort.call(x - 3.55, 16.5), r0 + PI / 2.0, 3.0)
	for i in range(6):                                           # Chalets
		_beet_frei(dort.call(-160.0 + 24.0 * i + 2.1, 53.0), r0, 2.2)
		_beet_frei(dort.call(-160.0 + 24.0 * i - 2.1, 53.0), r0, 2.2)
	for e: Array in [[-23.0, -99.3, 5.0], [-37.0, -99.3, 5.0], [12.0, -101.2, 3.0], [-201.0, -75.4, 0.0], [-201.0, -61.0, 0.0], [-90.0, -78.0, 0.0]]:
		if float(e[2]) > 0.0:
			_beet_frei(dort.call(e[0], e[1]), r0, e[2])
		else:
			topf(dort.call(e[0], e[1]), 1.25)
	for x: float in [-4.5, 4.5]:                                 # beidseits der Treppe auf jeder Terrasse
		for z: float in [-62.5, -18.5, 23.5, 67.5]:
			_beet_frei(dort.call(x, z), r0, 2.2, true, 0.7)


func _geht(p: Vector3, luft: float) -> bool:
	"""ist hier Platz für etwas Festes?"""
	einlesen(Vector2(p.x, p.z) - Vector2.ONE, 2.0)
	if drinnen(p.x, p.z, 0.0):
		return false
	for o: Dictionary in m._ob_near(Vector2(p.x, p.z)):
		if float(m._ob_closest(o, Vector2(p.x, p.z))[1]) < luft:
			return false
	for t: Array in tabu:
		if Vector2(p.x, p.z).distance_to(t[0]) < float(t[1]) * 0.75:
			return false
	return not auf(platten_bei(p.x, p.z, 1.0), p.x, p.z, 0.1)


func _beet_frei(mitte: Vector3, rot: float, lang: float, erde := true, tief := 0.5) -> void:
	"""nur, wenn dort nichts steht (parkierte Autos, Zelte)"""
	for t: float in [-0.5, 0.0, 0.5]:
		if not _geht(mitte + Basis(Vector3.UP, rot) * Vector3(lang * t, 0, 0), 0.1):
			return
	beet(mitte, rot, lang, erde, tief)


func _beet_wenn(mitte: Vector3, rot: float, lang: float, tief := 0.5) -> void:
	var b := Basis(Vector3.UP, rot)
	for t: float in [-0.5, 0.0, 0.5]:
		if not _geht(mitte + b * Vector3(lang * t, 0, 0), 0.1) or boden(mitte.x + (b * Vector3(lang * t, 0, 0)).x, mitte.z + (b * Vector3(lang * t, 0, 0)).z) == "":
			return
	beet(mitte, rot, lang, true, tief)


func _ding(art: String, p: Vector3, rot: float, luft: float, gross := 1.0) -> bool:
	if not _geht(p, luft):
		return false
	fest.append([art, int(_zahl(p, 6.0) * 7.0), _lage(p, rot, gross), Color.WHITE.darkened(0.15 * _zahl(p, 8.0))])
	return true


func _an_tueren(was: Callable) -> void:
	"""was(Lage der Türe, Breite) für jede Haustüre eines kompakten Orts (keine Wohnmobile)"""
	for d: Array in k.bib.doors:
		var t: Transform3D = k.park.transform * Transform3D(Basis(Vector3.UP, float(d[1])), d[0])
		for o: Dictionary in m._ob_near(Vector2(t.origin.x, t.origin.z)):
			if o.has("h") and minf(o["h"].x, o["h"].y) > 2.2 and float(m._ob_closest(o, Vector2(t.origin.x, t.origin.z))[1]) < 0.8:
				was.call(t, float(d[2][3]))
				break


func _waende(art: String, tiefe: float, je: int) -> void:
	"""Holzstapel, Obstkisten: an die Seitenwand der Häuser (Hindernisse ab 4,5 × 4,5 m)"""
	for o: Dictionary in m.obstacles:
		if not o.has("h") or minf(o["h"].x, o["h"].y) < 2.2 or minf(o["h"].x, o["h"].y) > 7.0 or o.get("wasser", false):
			continue
		var b: Basis = o["b"]
		var h: Vector2 = o["h"]
		var mitte := Vector3(o["c"].x, 0, o["c"].y)
		var n := 0
		for s: float in [1.0, -1.0]:
			for t: float in [-0.45, 0.4]:
				var p := mitte + b * Vector3((h.x + tiefe) * s, 0, h.y * t)
				if n < je and boden(p.x, p.z) != "" and _ding(art, p, b.get_euler().y + PI / 2.0 * s, tiefe * 0.5):
					n += 1


func _sonstige() -> void:
	"""die übrigen Welten"""
	match szene:
		"bergdorf":                                              # Geranien neben den Türen, Holz an den Häusern
			_an_tueren(func(t: Transform3D, breit: float) -> void:
				for s: float in [-1.0, 1.0]:
					var p := t * Vector3((breit * 0.5 + 0.5) * s, 0, 0.3)
					var q: Vector3 = k.inv * p
					if not k._on_way(q.x, q.z, 0.1):
						topf(p, 1.15))
			_waende("holzstapel", 0.24, 1)
		"hofladen":                                              # Obstkisten neben den Türen und an den Wänden
			_an_tueren(func(t: Transform3D, breit: float) -> void:
				for i in range(2):
					_ding("kiste", t * Vector3(-breit * 0.5 - 0.75 - 0.62 * i, 0, 0.34), t.basis.get_euler().y + 0.12 * i, -0.3))
			_waende("kiste", 0.28, 2)
		"bauernhof":
			_waende("kiste", 0.28, 2)
			_waende("holzstapel", 0.24, 1)
		"camping":                                               # Beet vor der niedrigen Hecke, im Blick von MoveEye, aber niedrig genug
			_beet_wenn(Vector3(7.25, 0, -9.6), -0.32, 3.2)
			_beet_wenn(Vector3(-14.0, 0, -20.2), 0.03, 4.0)
		"camping_voll":
			_beet_wenn(Vector3(-21.3, 0, -24.0), PI / 2.0, 2.6)
			_beet_wenn(Vector3(9.5, 0, -17.4), 0.0, 3.0)
			_beet_wenn(Vector3(-11.0, 0, -17.4), 0.0, 3.0)
		"stellplatz":
			_beet_wenn(Vector3(8.0, 0, -13.2), 0.0, 2.6)
			_beet_wenn(Vector3(-19.9, 0, -8.0), PI / 2.0, 2.4)
			_beet_wenn(Vector3(-10.0, 0, -28.0), 0.0, 3.0)
			_beet_wenn(Vector3(15.0, 0, -28.0), 0.0, 3.0)
		"velodieb":
			_beet_wenn(Vector3(18.0, 0, -20.1), 0.0, 4.0)
			_beet_wenn(Vector3(-14.0, 0, -20.1), 0.0, 4.0)


func _haus() -> void:
	"""Garten, Mein Zuhause: Töpfe neben der Haustüre, Beet an der Hauswand, Giesskanne beim Beet"""
	if fp != null or k != null or m.door_node == null or not is_instance_valid(m.door_node) or not str(m.scene) in ["garten", "zuhause"]:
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
			for j in range(von, fest.size()):                       # das zweite Beet: Salat und Kräuter zwischen den Blumen
				if fest[j][0] == "beet" and int(fest[j][1]) % 3 != 0:
					fest[j][0] = "salatbeet"
		if i == 0:
			var p := b * Vector3(-lang / 2.0 - 0.3, 0, 0.25)
			fest.append(["kanne", 0, _lage(p, 2.3), Color.WHITE])
		i += 1
