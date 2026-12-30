extends RefCounted
## Roboter-Labor: das Aussehen von Robi (Besitzer 29.12.2026, freigegeben, Nr. robi-1, Entwurf A «Wanderer», Stil «Expedition» wie Quad
## und Mover). NUR BILD: Kollision, Masse, Trägheit und Gelenke stehen in roboter_robi_modell.gd und wissen von diesen Netzen nichts.
##   Kopf:   kantige orange Kamera, grosse Linse oben in der Mitte, zwei kleine darunter, kurzer dunkler Hals
##   Rumpf:  olivgrün, oben breit, zur Taille schmal, dunkles Brustfeld; brauner Rucksack mit Trägern, oben quer eine helle Rolltasche
##   Glieder: olivgrün, Vorderseite heller; dunkle runde Gelenke mit hellem Rand; Hand mit zwei Fingern und Daumen; breite dunkle Schuhe
## Gelenke ohne Lücke: im Gelenkpunkt sitzt eine Trommel, beide Teile beginnen INNEN in der Trommel. So klafft bei keinem Winkel etwas.
## Günstig: je Körper EIN Netz mit EINEM gemeinsamen Material (die Farben stehen in den Punkten), dazu eines für das Glas der Linsen.
## Netze und Material bleiben im Modell (m.netze) und werden beim Neuaufbau wiederverwendet. Lite: weniger Ecken, ohne Kleinteile.
## Koordinaten = Rahmen des Körpers im Modell: Ursprung im tragenden Gelenk, X vorne, Y oben, Z rechts, Meter.

const Bau = preload("res://scripts/roboter_fahrzeug_form.gd").Bau
const Quality = preload("res://scripts/quality.gd")

const OLIV := Color("#6b7a4b")
const HELL := Color("#87966a")         # Platten vorne an den Gliedern
const FELD := Color("#454f33")         # Brustfeld
const DUNKEL := Color("#33383a")
const STAHL := Color("#4a5052")
const RAND := Color("#aeb3a8")         # heller Rand der Gelenke
const ORANGE := Color("#f59a4a")
const ORANGE_D := Color("#c9762f")
const SACK := Color("#8a5a2b")
const SACK_D := Color("#6c4420")
const ROLLE := Color("#b9793b")
const RIEMEN := Color("#54361b")
const SCHUH := Color("#3b4042")
const SOHLE := Color("#1f2123")
const GLAS := Color("#15222e")
const GLANZ := Color("#7fa6c4")
const LINSE := Vector3(0.128, 0.120, 0)    # Mitte der grossen Linse, vorderste Stelle (Rahmen des Kopfs): hier sitzt die Roboterkamera
const SOHLE_TIEF := 0.008              # m: Godot lets bodies sink up to 1 cm into each other (measured for Robi: mostly 8 to 10 mm). The
                                       # visible sole lies that much above the collision box: it stands ON the ground, not in it (like the Pro)
const K := 0


static func netz(m, rb: Node3D, kind: String, s: int) -> MeshInstance3D:
	"""the visible part of one body; the returned net is the one that turns red on a collision (meta «mat»)"""
	var lite: bool = Quality.lite()
	var key := "%s|%d|%s" % [kind, s, lite]
	if not m.netze.has("mat"):
		m.netze["mat"] = _material(0.82, 0.0)
		m.netze["glas"] = _material(0.12, 0.25)
	if not m.netze.has(key):
		var b := Bau.new()
		_bau(m, b, kind, float(s), lite)
		m.netze[key] = b.netz([m.netze["mat"]])
	var mi := _mi(rb, m.netze[key], m.netze["mat"], "form")
	if kind == "kopf":
		var kg := "glas" + str(lite)
		if not m.netze.has(kg):
			var g := Bau.new()
			_glas(g, 12 if lite else 24)
			m.netze[kg] = g.netz([m.netze["glas"]])
		_mi(rb, m.netze[kg], m.netze["glas"], "glas")
	return mi


static func _material(rauh: float, metall: float) -> StandardMaterial3D:
	var mt := StandardMaterial3D.new()
	mt.vertex_color_use_as_albedo = true
	mt.vertex_color_is_srgb = true
	mt.roughness = rauh
	mt.metallic = metall
	return mt


static func _mi(par: Node3D, mesh: Mesh, mat: Material, nm: String) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.name = nm
	mi.mesh = mesh
	mi.material_override = mat
	mi.set_meta("mat", mat)
	par.add_child(mi)
	return mi


static func _bau(m, b: Bau, kind: String, s: float, lite: bool) -> void:
	var seg := 10 if lite else 20
	match kind:
		"becken": _becken(m, b, seg)
		"bauch": _bauch(b, seg)
		"rumpf": _rumpf(m, b, seg, lite)
		"hals": _hals(b, seg)
		"kopf": _kopf(b, seg, lite)
		"huefte1": _trommel(b, Vector3.ZERO, Vector3.RIGHT, 0.052, 0.080, seg)
		"huefte2": _trommel(b, Vector3(0, 0, s * 0.014), Vector3.BACK, 0.070, 0.062, seg, -int(s))
		"ober": _ober(b, m.u("oberschenkel"), seg)
		"unter": _unter(b, m.u("unterschenkel"), seg)
		"knoechel": _trommel(b, Vector3.ZERO, Vector3.RIGHT, 0.030, 0.052, seg)
		"fuss": _fuss(m, b, lite)
		"schulter1": _trommel(b, Vector3(0, 0, -s * 0.008), Vector3.BACK, 0.056, 0.058, seg, -int(s))
		"schulter2": _trommel(b, Vector3.ZERO, Vector3.RIGHT, 0.044, 0.066, seg)
		"oberarm": _oberarm(b, m.u("oberarm"), seg)
		"unterarm": _unterarm(b, m.u("unterarm"), seg)
		"hand": _hand(b, s, 8 if lite else 14)


# ==== Bausteine ==================================================================================================================
static func _dazu(b: Bau, t: Bau, xf: Transform3D) -> void:
	"""append the triangles of t, moved by xf (a pure rotation + shift)"""
	b.v[K].append_array(xf * (t.v[K] as PackedVector3Array))
	b.n[K].append_array(Transform3D(xf.basis, Vector3.ZERO) * (t.n[K] as PackedVector3Array))
	b.c[K].append_array(t.c[K])


static func _trommel(b: Bau, mitte: Vector3, achse: Vector3, r: float, hw: float, seg: int, dunkle_seite := 0) -> void:
	"""a joint: dark drum along «achse», both faces with a light rim and a bolt in the middle (dunkle_seite -1 / 1: no light rim there)"""
	var t := Bau.new()
	var f := minf(0.007, hw * 0.2)
	var ende := [[hw - 0.002, 0.0, STAHL], [hw - 0.002, 0.32 * r, STAHL], [hw - 0.006, 0.36 * r, DUNKEL], [hw - 0.006, 0.66 * r, DUNKEL],
			[hw, 0.70 * r, RAND], [hw, r - f * 0.8, RAND], [hw - f, r, RAND]]
	var pr := []
	for e in ende:
		pr.append([-float(e[0]), e[1], e[2]])
	pr[0][2] = STAHL
	pr[1][2] = DUNKEL
	pr[3][2] = RAND
	pr[6][2] = DUNKEL                                       # the mantle
	for i in range(ende.size() - 1, -1, -1):
		pr.append([ende[i][0], ende[i][1], ende[i][2]])
	pr[-4][2] = DUNKEL
	pr[-3][2] = DUNKEL
	for i in pr.size():
		if dunkle_seite != 0 and pr[i][2] == RAND and (i < ende.size()) == (dunkle_seite < 0):
			pr[i][2] = DUNKEL
	t.dreh(K, pr, seg)
	var q := Basis()
	if absf(achse.x) > 0.5:
		q = Basis(Vector3.UP, PI * 0.5)
	elif absf(achse.y) > 0.5:
		q = Basis(Vector3.RIGHT, -PI * 0.5)
	_dazu(b, t, Transform3D(q, mitte))


static func _ring(y: float, xv: float, xh: float, z1: float, z2: float, f: float) -> Array:
	"""horizontal cross section with bevelled corners. Sides: 0 back, 2 right (+z), 4 front, 6 left, odd = bevels"""
	return [Vector3(xh, y, z1 + f), Vector3(xh, y, z2 - f), Vector3(xh + f, y, z2), Vector3(xv - f, y, z2), Vector3(xv, y, z2 - f),
			Vector3(xv, y, z1 + f), Vector3(xv - f, y, z1), Vector3(xh + f, y, z1)]


static func _glied(b: Bau, cols: Array, profil: Array) -> void:
	"""profil = [[y, x front, x back, half width, bevel] …]"""
	b.loft(K, cols, profil.map(func(p): return _ring(p[0], p[1], p[2], -float(p[3]), float(p[3]), p[4])))


static func _platte(b: Bau, col: Color, dicke: float, profil: Array) -> void:
	"""a plate lying on the front: profil = [[y, x of the surface, half width] …]"""
	b.loft(K, [col], profil.map(func(p):
		var x := float(p[1])
		var w := float(p[2])
		return [Vector3(x - 0.012, p[0], -w), Vector3(x - 0.012, p[0], w), Vector3(x + dicke, p[0], w - 0.005), Vector3(x + dicke, p[0], -w + 0.005)]))


# ==== Becken, Taille, Rumpf, Rucksack ============================================================================================
static func _becken(m, b: Bau, seg: int) -> void:
	var hy: float = -m.u("becken_hoehe") * 0.35
	_glied(b, [OLIV], [[0.088, 0.066, -0.066, 0.080, 0.022], [0.070, 0.084, -0.084, 0.104, 0.026], [0.020, 0.088, -0.088, 0.118, 0.028],
			[hy + 0.030, 0.076, -0.078, 0.092, 0.026]])
	_glied(b, [DUNKEL], [[hy + 0.034, 0.060, -0.062, 0.046, 0.016], [hy - 0.030, 0.050, -0.052, 0.036, 0.014], [hy - 0.062, 0.030, -0.032, 0.022, 0.008]])
	_platte(b, HELL, 0.005, [[0.066, 0.084, 0.050], [0.022, 0.088, 0.044], [hy + 0.044, 0.080, 0.030]])
	b.rohr(K, DUNKEL, Vector3(0, 0.080, 0), Vector3(0, 0.098, 0), 0.066, seg)       # bearing of the waist


static func _bauch(b: Bau, seg: int) -> void:
	b.rohr(K, STAHL, Vector3(0, -0.044, 0), Vector3(0, 0.0, 0), 0.054, seg)
	_trommel(b, Vector3.ZERO, Vector3.BACK, 0.060, 0.082, seg)


static func _rumpf(m, b: Bau, seg: int, lite: bool) -> void:
	var h: float = m.u("rumpf_hoehe")
	var sy := h - 0.05                                     # shoulder
	var sz: float = m.u("schulter_z")
	_glied(b, [OLIV], [[0.040, 0.066, -0.070, 0.078, 0.020], [0.062, 0.080, -0.082, 0.094, 0.026], [0.150, 0.096, -0.092, 0.118, 0.032],
			[sy - 0.095, 0.122, -0.104, 0.170, 0.040], [sy, 0.126, -0.106, 0.180, 0.042], [sy + 0.048, 0.106, -0.096, 0.168, 0.040], [h + 0.028, 0.066, -0.074, 0.110, 0.030]])
	b.rohr(K, DUNKEL, Vector3(0.01, h + 0.018, 0), Vector3(0.01, h + 0.036, 0), 0.054, seg)       # collar
	for s in [-1.0, 1.0]:                                   # bearing of the shoulder
		b.rohr(K, STAHL, Vector3(0, sy, s * 0.150), Vector3(0, sy, s * (sz - 0.045)), 0.048, seg)
	# chest: the dark field, two slots
	_platte(b, FELD, 0.005, [[sy + 0.004, 0.126, 0.094], [sy - 0.095, 0.122, 0.088], [0.168, 0.0995, 0.052]])
	if not lite:
		for i in 3:
			var y := sy - 0.120 - 0.022 * i
			b.kasten(K, DUNKEL, Vector3(lerpf(0.0995, 0.122, (y - 0.168) / (sy - 0.263)) + 0.004, y, 0), Vector3(0.006, 0.008, 0.074 - 0.010 * i))
	_rucksack(b, h, sy, lite)


static func _rucksack(b: Bau, h: float, sy: float, lite: bool) -> void:
	# a bag, wider than the waist: seen from the front on both sides
	_glied(b, [SACK], [[0.078, -0.085, -0.205, 0.166, 0.030], [0.104, -0.080, -0.232, 0.196, 0.042], [0.250, -0.088, -0.240, 0.200, 0.044],
			[h - 0.030, -0.085, -0.224, 0.176, 0.040], [h - 0.004, -0.085, -0.200, 0.156, 0.034]])
	_glied(b, [SACK_D], [[h - 0.090, -0.100, -0.244, 0.190, 0.044], [h - 0.034, -0.090, -0.236, 0.183, 0.042], [h + 0.006, -0.088, -0.204, 0.160, 0.034]])      # lid
	_glied(b, [SACK_D], [[0.120, -0.200, -0.262, 0.108, 0.020], [0.132, -0.200, -0.270, 0.116, 0.022], [0.262, -0.200, -0.264, 0.114, 0.022], [0.276, -0.200, -0.250, 0.106, 0.018]])   # pocket
	for s in [-1.0, 1.0]:
		if not lite:                                        # side pockets, straps of the lid with buckles
			b.loft(K, [SACK_D], [_ring(0.108, -0.115, -0.205, s * 0.200 - 0.014, s * 0.200 + 0.014, 0.010), _ring(0.220, -0.115, -0.205, s * 0.203 - 0.016, s * 0.203 + 0.016, 0.010)])
			b.kasten(K, RIEMEN, Vector3(-0.244, h - 0.120, s * 0.075), Vector3(0.010, 0.150, 0.022))
			b.kasten(K, RAND, Vector3(-0.249, h - 0.128, s * 0.075), Vector3(0.008, 0.020, 0.030))
		# carrying straps: over the shoulder, down the chest beside the dark field, under the arm back to the bag
		var z: float = s * 0.112
		var zu: float = s * 0.126
		var pf := [Vector3(-0.100, h + 0.004, z * 0.92), Vector3(-0.060, h + 0.030, z * 0.86), Vector3(0.060, h + 0.024, z * 0.86), Vector3(0.106, sy + 0.048, z * 0.94), Vector3(0.127, sy, z),
				Vector3(0.123, sy - 0.095, zu), Vector3(0.104, 0.205, zu), Vector3(0.050, 0.150, s * 0.130), Vector3(-0.100, 0.125, s * 0.136)]
		_band(b, RIEMEN, pf, 0.015, 0.006)
		if not lite:
			b.kasten(K, RAND, Vector3(0.130, sy - 0.080, s * 0.124), Vector3(0.008, 0.014, 0.036))
	# the roll bag on top, across
	var n := 10 if lite else 16
	var my := h + 0.056
	var mx := -0.166
	var pr := []
	for e in [[0.236, 0.62], [0.230, 0.86], [0.214, 1.0]]:
		pr.append([-float(e[0]), e[1]])
	for e in [[0.214, 1.0], [0.230, 0.86], [0.236, 0.62]]:
		pr.append(e)
	b.loft(K, [ROLLE], pr.map(func(e): return _kreis(mx, my, e[0], 0.058 * float(e[1]), n)))
	for z in [-0.125, 0.125]:
		b.loft(K, [RIEMEN], [_kreis(mx, my, z - 0.011, 0.0605, n), _kreis(mx, my, z + 0.011, 0.0605, n)])
	if not lite:                                            # the wound end
		for s in [-1.0, 1.0]:
			b.loft(K, [SACK], [_kreis(mx, my, s * 0.235, 0.024, n), _kreis(mx, my, s * 0.239, 0.021, n)])


static func _kreis(x: float, y: float, z: float, r: float, n: int) -> Array:
	var out := []
	for i in n:
		var a := TAU * (float(i) + 0.5) / float(n)
		out.append(Vector3(x + cos(a) * r, y + sin(a) * r, z))
	return out


static func _band(b: Bau, col: Color, pts: Array, hz: float, d: float) -> void:
	"""a strap along the points (its width across the body), d = how far it stands out"""
	var ringe := []
	for i in pts.size():
		var a: Vector3 = pts[maxi(i - 1, 0)]
		var c: Vector3 = pts[mini(i + 1, pts.size() - 1)]
		var t := c - a
		var nn := Vector3(-t.y, t.x, 0).normalized()        # (outwards: the path runs back -> top -> front -> down)
		var p: Vector3 = pts[i]
		ringe.append([p - nn * 0.010 - Vector3(0, 0, hz), p - nn * 0.010 + Vector3(0, 0, hz), p + nn * d + Vector3(0, 0, hz), p + nn * d - Vector3(0, 0, hz)])
	b.loft(K, [col], ringe)


# ==== Hals, Kopf =================================================================================================================
static func _hals(b: Bau, seg: int) -> void:
	b.rohr(K, STAHL, Vector3(0, -0.050, 0), Vector3(0, 0.016, 0), 0.040, seg)
	b.rohr(K, DUNKEL, Vector3(0, -0.026, 0), Vector3(0, -0.012, 0), 0.046, seg)
	_trommel(b, Vector3(0, 0.020, 0), Vector3.BACK, 0.032, 0.046, seg)


static func _kopf(b: Bau, seg: int, lite: bool) -> void:
	# the angular camera body, the lower part is drawn in a little
	_glied(b, [ORANGE], [[0.018, 0.070, -0.050, 0.074, 0.016], [0.034, 0.092, -0.068, 0.092, 0.018], [0.168, 0.096, -0.072, 0.100, 0.018], [0.185, 0.080, -0.058, 0.086, 0.016]])
	b.kasten(K, DUNKEL, Vector3(0, 0.022, 0), Vector3(0.060, 0.026, 0.070), 0.008)                 # foot on the neck
	var lx := Basis(Vector3.UP, PI * 0.5)                   # (turned parts: z -> x)
	var t := Bau.new()                                      # big lens: barrel with a light ring, glass sunk in
	t.dreh(K, [[0.080, 0.054, DUNKEL], [0.106, 0.054, DUNKEL], [0.108, 0.050, DUNKEL], [LINSE.x - 0.003, 0.050, RAND], [LINSE.x, 0.047, RAND], [LINSE.x, 0.042, DUNKEL], [LINSE.x - 0.012, 0.038, DUNKEL]], seg)
	_dazu(b, t, Transform3D(lx, Vector3(0, LINSE.y, 0)))
	for s in [-1.0, 1.0]:
		t = Bau.new()
		t.dreh(K, [[0.080, 0.021, DUNKEL], [0.106, 0.021, RAND], [0.109, 0.018, RAND], [0.109, 0.015, DUNKEL], [0.102, 0.013, DUNKEL]], maxi(8, seg / 2))
		_dazu(b, t, Transform3D(lx, Vector3(0, 0.046, s * 0.044)))
		# sides: dark plate with a round cap
		b.kasten(K, ORANGE_D, Vector3(0.006, 0.100, s * 0.097), Vector3(0.104, 0.086, 0.010), 0.004)
		t = Bau.new()
		t.dreh(K, [[0.095, 0.030, DUNKEL], [0.110, 0.030, RAND], [0.113, 0.026, RAND], [0.113, 0.019, DUNKEL], [0.108, 0.017, DUNKEL], [0.108, 0.0, DUNKEL]], seg)
		_dazu(b, t, Transform3D(Basis() if s > 0.0 else Basis(Vector3.UP, PI), Vector3(0.006, 0.100, 0)))
	b.kasten(K, DUNKEL, Vector3(-0.071, 0.100, 0), Vector3(0.010, 0.096, 0.130), 0.004)              # back plate with ribs
	if not lite:
		for i in 4:
			b.kasten(K, STAHL, Vector3(-0.077, 0.070 + 0.020 * i, 0), Vector3(0.006, 0.007, 0.100))


static func _glas(g: Bau, seg: int) -> void:
	"""the glass of the three lenses, slightly domed, with a painted reflection"""
	var lx := Basis(Vector3.UP, PI * 0.5)
	for e in [[LINSE.y, 0.0, 0.039, LINSE.x - 0.012, 0.006], [0.046, -0.044, 0.014, 0.102, 0.003], [0.046, 0.044, 0.014, 0.102, 0.003]]:
		var r: float = e[2]
		var x: float = e[3]
		var d: float = e[4]
		var t := Bau.new()
		t.dreh(K, [[x, r, GLAS], [x + d * 0.6, r * 0.62, Color("#223a4e")], [x + d, r * 0.30, GLAS], [x + d, 0.0, GLAS]], seg)
		var pts := []
		for i in 8:
			var a := TAU * float(i) / 8.0
			pts.append(Vector3(-r * 0.34 + cos(a) * r * 0.17, r * 0.40 + sin(a) * r * 0.17, x + d * 0.6 + 0.0015))
		t.eck(K, GLANZ, pts, Vector3.BACK)
		_dazu(g, t, Transform3D(lx, Vector3(0, e[0], e[1])))


# ==== Bein =======================================================================================================================
static func _ober(b: Bau, l: float, seg: int) -> void:
	_glied(b, [OLIV], [[0.0, 0.044, -0.044, 0.040, 0.014], [-0.050, 0.064, -0.064, 0.058, 0.020], [-0.120, 0.082, -0.076, 0.068, 0.026], [-l * 0.62, 0.072, -0.062, 0.062, 0.024],
			[-l + 0.052, 0.048, -0.044, 0.048, 0.016], [-l, 0.034, -0.034, 0.044, 0.012]])
	_platte(b, HELL, 0.006, [[-0.088, 0.0738, 0.032], [-0.120, 0.082, 0.040], [-l * 0.62, 0.072, 0.035], [-l + 0.082, 0.0567, 0.026]])
	_trommel(b, Vector3(0, -l, 0), Vector3.BACK, 0.056, 0.060, seg)


static func _unter(b: Bau, l: float, seg: int) -> void:
	_glied(b, [OLIV], [[0.0, 0.032, -0.032, 0.040, 0.012], [-0.050, 0.046, -0.044, 0.046, 0.016], [-0.120, 0.058, -0.078, 0.058, 0.024], [-l * 0.55, 0.054, -0.064, 0.052, 0.021],
			[-l + 0.050, 0.036, -0.036, 0.036, 0.012], [-l, 0.022, -0.022, 0.030, 0.008]])
	_platte(b, HELL, 0.007, [[-0.058, 0.047, 0.030], [-0.120, 0.058, 0.037], [-l * 0.55, 0.054, 0.031], [-l + 0.074, 0.040, 0.020]])
	_trommel(b, Vector3(0, -l, 0), Vector3.BACK, 0.040, 0.046, seg)


static func _fuss(m, b: Bau, lite: bool) -> void:
	"""a wide boot; its underside: see SOHLE_TIEF"""
	var xv: float = m.u("fuss_vorne")
	var xh: float = -m.u("fuss_hinten")
	var y0: float = -m.u("fuss_hoehe") + SOHLE_TIEF
	var w: float = m.u("fuss_breite") * 0.5
	_glied(b, [SOHLE], [[y0, xv - 0.022, xh + 0.010, w - 0.004, 0.020], [y0 + 0.010, xv - 0.004, xh, w, 0.026], [y0 + 0.022, xv, xh - 0.002, w + 0.002, 0.028]])
	_glied(b, [RAND], [[y0 + 0.021, xv - 0.002, xh, w, 0.027], [y0 + 0.026, xv - 0.002, xh, w, 0.027]])
	# upper: flat over the toes, rising to the ankle (rings along x)
	var r := []
	for e in [[xh + 0.004, 0.036, w - 0.014], [xh + 0.022, 0.066, w - 0.008], [0.030, 0.070, w - 0.006], [0.078, 0.052, w - 0.005], [xv - 0.034, 0.040, w - 0.009], [xv - 0.008, 0.030, w - 0.032]]:
		var x: float = e[0]
		var o: float = y0 + float(e[1])
		var z: float = e[2]
		r.append([Vector3(x, y0 + 0.018, -z), Vector3(x, y0 + 0.018, z), Vector3(x, lerpf(y0 + 0.018, o, 0.55), z), Vector3(x, o, z * 0.62), Vector3(x, o, -z * 0.62), Vector3(x, lerpf(y0 + 0.018, o, 0.55), -z)])
	b.loft(K, [SCHUH], r)
	if not lite:
		b.kasten(K, STAHL, Vector3(0.104, y0 + 0.046, 0), Vector3(0.012, 0.008, 0.070))
		b.kasten(K, STAHL, Vector3(0.080, y0 + 0.053, 0), Vector3(0.012, 0.008, 0.072))


# ==== Arm ========================================================================================================================
static func _oberarm(b: Bau, l: float, seg: int) -> void:
	_glied(b, [OLIV], [[0.0, 0.032, -0.032, 0.030, 0.010], [-0.046, 0.044, -0.044, 0.042, 0.014], [-0.100, 0.055, -0.055, 0.051, 0.019], [-l * 0.70, 0.048, -0.048, 0.046, 0.016],
			[-l + 0.034, 0.034, -0.034, 0.036, 0.011], [-l, 0.024, -0.024, 0.032, 0.008]])
	_platte(b, HELL, 0.005, [[-0.074, 0.0497, 0.023], [-0.100, 0.055, 0.028], [-l * 0.70, 0.048, 0.024], [-l + 0.056, 0.0405, 0.018]])
	_trommel(b, Vector3(0, -l, 0), Vector3.BACK, 0.043, 0.046, seg)


static func _unterarm(b: Bau, l: float, seg: int) -> void:
	_glied(b, [OLIV], [[0.0, 0.024, -0.024, 0.032, 0.008], [-0.038, 0.036, -0.036, 0.036, 0.012], [-0.088, 0.049, -0.049, 0.047, 0.017], [-l + 0.072, 0.038, -0.038, 0.037, 0.013],
			[-l + 0.036, 0.031, -0.031, 0.031, 0.010]])
	_platte(b, HELL, 0.005, [[-0.052, 0.0385, 0.018], [-0.088, 0.049, 0.026], [-l + 0.082, 0.0385, 0.019]])
	b.rohr(K, DUNKEL, Vector3(0, -l + 0.040, 0), Vector3(0, -l - 0.004, 0), 0.026, seg)
	b.rohr(K, RAND, Vector3(0, -l + 0.022, 0), Vector3(0, -l + 0.013, 0), 0.030, seg)


static func _hand(b: Bau, s: float, seg: int) -> void:
	"""palm, two fingers and a thumb on the inner side, a little bent"""
	b.rohr(K, STAHL, Vector3(0, 0.004, 0), Vector3(0, -0.020, 0), 0.022, seg)
	_glied(b, [STAHL], [[-0.012, 0.018, -0.018, 0.028, 0.008], [-0.026, 0.023, -0.021, 0.041, 0.009], [-0.060, 0.022, -0.020, 0.042, 0.009], [-0.070, 0.016, -0.016, 0.038, 0.007]])
	_platte(b, OLIV, 0.004, [[-0.026, 0.023, 0.030], [-0.058, 0.022, 0.030]])
	for z in [-0.022, 0.022]:
		_finger(b, Vector3(0.002, -0.070, z), Basis(Vector3.BACK, 0.16), 0.034, 0.032, seg)
	_finger(b, Vector3(0.006, -0.040, -s * 0.044), Basis(Vector3.RIGHT, s * 0.62) * Basis(Vector3.BACK, 0.25), 0.030, 0.026, seg)


static func _finger(b: Bau, wo: Vector3, dreh: Basis, l1: float, l2: float, seg: int) -> void:
	var t := Bau.new()
	t.rohr(K, RAND, Vector3(0, 0, -0.0125), Vector3(0, 0, 0.0125), 0.012, seg)
	_glied(t, [DUNKEL], [[0.0, 0.009, -0.009, 0.010, 0.003], [-l1, 0.008, -0.008, 0.0095, 0.003]])
	var t2 := Bau.new()
	t2.rohr(K, RAND, Vector3(0, 0, -0.0115), Vector3(0, 0, 0.0115), 0.010, seg)
	_glied(t2, [DUNKEL], [[0.0, 0.008, -0.008, 0.0095, 0.003], [-l2 * 0.7, 0.0075, -0.0075, 0.009, 0.003], [-l2, 0.005, -0.004, 0.006, 0.002]])
	_dazu(t, t2, Transform3D(Basis(Vector3.BACK, 0.45), Vector3(0, -l1, 0)))
	_dazu(b, t, Transform3D(dreh, wo))
