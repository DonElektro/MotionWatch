extends RefCounted
## Park-Dinge (Nr. haeuser-3, Punkt 7): Hecke, Dorfbrunnen aus Stein, Brunnen-Trog der Alp, Bank mit Gusseisen, Laternen.
## Masse, Lage und Parameter wie bib_objekte.gd (_k_hedge, _k_fountain, _k_bench, _k_lamp), bib_berg.gd (_b_trough) und scenes.gd (bench,
## lamp_post). Die Hecke ist ein dichter Kern (verdeckt wie heute) mit denselben Liguster-Zweigen wie auf dem Campingplatz (vegetation.gd).

const Netz = preload("res://scripts/park_netz.gd")
const STEIN := Color("a9a397")
const EISEN := Color("25282c")
const MESSING := Color("8a6c3c")
const HOLZ := Color("7c5232")


static func bauen(art: String, stufe := 2, q := {}) -> Netz:
	var n := Netz.new(stufe, 0.2)
	match art:
		"hedge":
			_hecke(n, float(q.get("len", 2.5)), float(q.get("h", 1.6)), Netz.f(q.get("col", "2f5a24")), float(q.get("dick", 0.9)))
		"fountain":
			_brunnen(n, float(q.get("r", 2.0)), bool(q.get("blumen", true)))
		"trough":
			_trog(n, float(q.get("len", 3.0)), bool(q.get("ice", false)))
		"bench":
			_bank(n, Netz.f(q.get("col", HOLZ)))
		"lamp":
			match str(q.get("style", "lantern")):
				"path":
					_poller(n)
				"street":
					_strasse(n)
				_:
					_laterne(n, float(q.get("h", 3.5)))
	return n


# ---- Hecke ------------------------------------------------------------------------------------------------------------------
static func _hecke(n: Netz, l: float, h: float, col: Color, dick: float) -> void:
	"""längs x, von -l/2 bis l/2; die Wellen wiederholen sich an den Enden, gleiche Stücke schliessen darum ohne Fuge an"""
	var fein := n.stufe > 0
	var b := dick / 2 - (0.095 if fein else 0.0)
	var o := h - (0.05 if fein else 0.0)
	var ni := maxi(2, int(l / [0.85, 0.45, 0.28][n.stufe]))
	var profil := [Vector2(-0.90, 0.0), Vector2(-1.0, 0.30), Vector2(-1.0, 0.62), Vector2(-0.95, 0.88), Vector2(-0.72, 0.985), Vector2(0.0, 1.0),
			Vector2(0.72, 0.985), Vector2(0.95, 0.88), Vector2(1.0, 0.62), Vector2(1.0, 0.30), Vector2(0.90, 0.0)]
	if n.stufe == 0:
		profil = [Vector2(-0.94, 0.0), Vector2(-1.0, 0.45), Vector2(-0.98, 0.88), Vector2(-0.7, 1.0), Vector2(0.7, 1.0), Vector2(0.98, 0.88), Vector2(1.0, 0.45), Vector2(0.94, 0.0)]
	var p := []
	for i in range(ni + 1):
		var u := float(i % ni) / ni * TAU
		var z := PackedVector3Array()
		for k in range(profil.size()):
			var e: Vector2 = profil[k]
			var w := 0.030 * sin(u * 2.0 + k * 1.7) + 0.022 * sin(u * 3.0 + k * 2.9 + 1.0)
			z.append(Vector3(-l / 2 + l * i / ni, e.y * o + w * e.y * 0.8, e.x * (b + w)))
		p.append(z)
	var nn := Netz.normalen(p, Vector3(0, h * 0.45, 0))
	for j in range(profil.size()):                                # an den Enden wie im Inneren: keine Naht
		nn[0][j] = Vector3(0, nn[0][j].y, nn[0][j].z).normalized()
		nn[ni][j] = nn[0][j]
	var dunkel := col.darkened(0.25)
	var hell := dunkel.lightened(0.05) if fein else col.lightened(0.05)
	var grund := dunkel if fein else col.darkened(0.12)
	var farbe := func(_i: int, j: int) -> Color:
		var c := grund.lerp(hell, ((profil[j] as Vector2).y + (profil[j + 1] as Vector2).y) / 2)
		return c
	n.gitter(Netz.LAUB, p, nn, farbe)
	for s: int in [0, ni]:
		n.faecher(Netz.LAUB, p[s], Vector3.LEFT if s == 0 else Vector3.RIGHT, grund)
	if not fein:
		n.blattbild = true
		return
	var schritt: float = [0.0, 0.28, 0.185][n.stufe]
	var gross: float = [0.0, 0.60, 0.46][n.stufe]
	var nx := maxi(1, int(l / schritt))
	var ny := maxi(1, int(h / schritt))
	for ix in range(nx):
		for s: float in [-1.0, 1.0]:
			for iy in range(ny):                                       # versetzt wie Dachziegel, damit keine Lücken bleiben
				var x := clampf(-l / 2 + (ix + 0.25 + 0.5 * (iy % 2) + 0.5 * (n.zahl() - 0.5)) * l / nx, -l / 2 + gross * 0.2, l / 2 - gross * 0.2)
				var y := clampf((iy + 0.3 + 0.5 * n.zahl()) * h / ny, gross * 0.42, h - gross * 0.25)
				var aus := Vector3(0, 0, s).rotated(Vector3.UP, 1.0 * (n.zahl() - 0.5)).rotated(Vector3.RIGHT, -s * 0.5 * n.zahl())
				var ort := Vector3(x, y, s * (dick * (0.41 + 0.08 * n.zahl())))
				n.zweig(ort, Vector3.UP.rotated(Vector3.BACK, 1.5 * (n.zahl() - 0.5)) + Vector3(0, 0, s * 0.25), aus, gross * (0.85 + 0.3 * n.zahl()), ort - Vector3(0, 0, s * 0.45))
	for ix in range(int(l / schritt * 1.2)):                       # oben: liegende und stehende Zweige
		for k in range(3):
			var ort := Vector3((l - gross * 0.4) * (n.zahl() - 0.5), h - 0.05 + 0.03 * n.zahl(), dick * (0.84 * (k + n.zahl()) / 3.0 - 0.42))
			var hin := Vector3(n.zahl() - 0.5, 0.25 + 0.5 * n.zahl(), n.zahl() - 0.5)
			n.zweig(ort, hin, Vector3.UP, gross * (0.65 + 0.3 * n.zahl()), ort - Vector3(0, 0.5, 0))
	for s: float in [-1.0, 1.0]:                                     # Enden
		for iy in range(ny):
			for k in range(maxi(1, int(dick / schritt))):
				var y := clampf((iy + 0.1 + 0.8 * n.zahl()) * h / ny, gross * 0.42, h - gross * 0.25)
				var ort := Vector3(s * (l / 2 - 0.04), y, dick * 0.8 * (n.zahl() - 0.5))
				n.zweig(ort, Vector3.UP.rotated(Vector3.RIGHT, 1.2 * (n.zahl() - 0.5)), Vector3(s, 0.1, 0.5 * (n.zahl() - 0.5)), gross * (0.7 + 0.25 * n.zahl()), ort - Vector3(s * 0.45, 0, 0))


# ---- Brunnen ------------------------------------------------------------------------------------------------------------------
static func _brunnen(n: Netz, r: float, blumen: bool) -> void:
	"""achteckiger Steintrog mit Sims, in der Mitte der Stock mit vier Röhren, das Wasser läuft immer"""
	var mitte := Transform3D()
	var e := PI / 8
	var hell := STEIN.lightened(0.10)
	n.dreh(Netz.PUTZ, [[0.0, r], [0.07, r], [0.07, r], [0.09, r - 0.03], [0.09, r - 0.03], [0.09, r - 0.09]], 8, mitte, STEIN.darkened(0.12), e)
	n.dreh(Netz.PUTZ, [[0.09, r - 0.09], [0.13, r - 0.12], [0.13, r - 0.12], [0.44, r - 0.09], [0.44, r - 0.09], [0.47, r - 0.03]], 8, mitte, STEIN, e)
	n.dreh(Netz.PUTZ, [[0.47, r - 0.03], [0.48, r], [0.48, r], [0.58, r], [0.58, r], [0.60, r - 0.02], [0.60, r - 0.02], [0.60, r - 0.24], [0.60, r - 0.24], [0.58, r - 0.26]], 8, mitte, hell, e)
	n.dreh(Netz.PUTZ, [[0.58, r - 0.26], [0.30, r - 0.28]], 8, mitte, STEIN.darkened(0.35), e)
	if n.stufe > 0:
		for i in range(8):                                                # Felder auf den acht Seiten, Fugen an den Ecken
			var w := TAU * (i + 0.5) / 8 + e
			var d := Vector3(cos(w), 0, sin(w))
			var innen := (r - 0.105) * cos(e)
			var br := 2.0 * r * sin(e) - 0.34
			var b := Basis(d.cross(Vector3.UP), Vector3.UP, -d)
			if i % 2 == 0 or n.stufe > 1:
				n.leiste(Netz.PUTZ, d * (innen + 0.004) + Vector3(0, 0.285, 0), Vector3(br, 0.22, 0.03), hell, b, 0.014)
	var w0 := PackedVector3Array()
	for i in range(8):
		w0.append(Vector3(cos(TAU * i / 8 + e), 0, sin(TAU * i / 8 + e)) * (r - 0.265) + Vector3(0, 0.52, 0))
	n.wasser_flaeche(w0, 0.86 if n.stufe > 0 else 1.0)
	if n.stufe > 0:                                                      # Grund im Trog
		var g := PackedVector3Array()
		for p in w0:
			g.append(Vector3(p.x, 0.31, p.z))
		n.faecher(Netz.PUTZ, g, Vector3.UP, Color("5b625a"))
	# Stock: Sockel, achteckiger Schaft mit Ringen, Kapitell
	var k := n.seg(20, 12, 8)
	n.dreh(Netz.PUTZ, [[0.28, 0.34], [0.62, 0.34], [0.62, 0.34], [0.68, 0.29], [0.68, 0.29], [0.70, 0.22]], 8, mitte, STEIN, e)
	n.dreh(Netz.PUTZ, [[0.70, 0.22], [0.74, 0.185], [0.74, 0.185], [1.34, 0.165], [1.34, 0.165]], 8, mitte, hell, e)
	n.dreh(Netz.PUTZ, [[1.34, 0.165], [1.36, 0.20], [1.40, 0.20], [1.42, 0.17], [1.42, 0.17], [1.48, 0.18], [1.54, 0.25], [1.54, 0.25], [1.60, 0.25], [1.60, 0.25], [1.60, 0.0]], maxi(k, 9), mitte, hell, e)
	# Schale mit Geranien (im Winter leer)
	n.dreh(Netz.PUTZ, [[1.60, 0.12], [1.63, 0.10], [1.67, 0.17], [1.73, 0.23], [1.76, 0.24], [1.76, 0.24], [1.76, 0.20], [1.72, 0.19], [1.72, 0.0]], maxi(k, 9), mitte, STEIN, e)
	if blumen:
		if n.stufe == 0:
			n.kugel(Netz.LAUB, Vector3(0, 1.78, 0), Vector3(0.24, 0.09, 0.24), "4f8038", 7, 3)
			n.kugel(Netz.LAUB, Vector3(0, 1.84, 0), Vector3(0.18, 0.07, 0.18), "d83040", 6, 3)
		else:
			n.blaetter(Transform3D(Basis(), Vector3(0, 1.76, 0)), Vector3(0.26, 0.09, 0.26), 130 if n.stufe > 1 else 46, "5c9440", 0.085 if n.stufe > 1 else 0.12)
			for i in range(13 if n.stufe > 1 else 7):
				var w := TAU * i * 0.381966
				var q := 0.22 * sqrt((i + 0.5) / (13.0 if n.stufe > 1 else 7.0))
				n.blaetter(Transform3D(Basis(), Vector3(cos(w) * q, 1.855 - q * 0.25, sin(w) * q)), Vector3.ONE * 0.04, 12 if n.stufe > 1 else 5, ["e8303c", "f05060", "d82038"][i % 3], 0.055 if n.stufe > 1 else 0.08)
	# vier Röhren aus Messing mit Rosette, darunter zwei Eisen zum Abstellen der Eimer
	for i in range(4):
		var w := PI / 2 * i
		var d := Vector3(cos(w), 0, sin(w))
		if n.stufe > 0:
			n.stab(Netz.LACK, d * 0.155 + Vector3(0, 1.16, 0), d * 0.20 + Vector3(0, 1.16, 0), 0.055, MESSING, n.seg(12, 8, 6))
		n.rohr(Netz.LACK, Netz.kurve([d * 0.17 + Vector3(0, 1.16, 0), d * 0.34 + Vector3(0, 1.19, 0), d * 0.45 + Vector3(0, 1.17, 0), d * 0.49 + Vector3(0, 1.11, 0)], n.seg(4, 3, 1)), 0.022, MESSING, n.seg(8, 6, 4))
		n.strahl(d * 0.49 + Vector3(0, 1.115, 0), d * 0.25, 0.522)
		if n.stufe > 0 and i % 2 == 0:
			for s: float in [-0.09, 0.09]:
				var q := Vector3(-d.z, 0, d.x) * s
				n.flach(Netz.LACK, PackedVector3Array([d * 0.30 + q + Vector3(0, 0.605, 0), d * ((r - 0.16) * cos(e)) + q + Vector3(0, 0.605, 0)]), 0.03, 0.012, Vector3(-d.z, 0, d.x), EISEN)


static func _trog(n: Netz, l: float, eis: bool) -> void:
	"""ausgehöhlter Stamm auf zwei Böcken, Stock mit Röhre"""
	var rinde := Color("6a4a2c")
	var innen := Color("7c5a38")
	var k := n.seg(14, 9, 6)
	var ni := n.seg(8, 4, 1)
	var p := []
	var q := []
	for i in range(ni + 1):
		var z := PackedVector3Array()
		var y := PackedVector3Array()
		var x := -l / 2 + l * i / ni
		var un := 1.0 + 0.02 * sin(x * 3.1)
		for j in range(k + 1):
			var w := PI * j / k
			z.append(Vector3(x, 0.695 - 0.55 * pow(sin(w), 0.72), -cos(w) * 0.35 * un))
			y.append(Vector3(clampf(x, -l / 2 + 0.12, l / 2 - 0.12), 0.695 - 0.38 * pow(sin(w), 0.5), -cos(w) * 0.27))
		p.append(z)
		q.append(y)
	n.gitter(Netz.HOLZ, p, Netz.normalen(p, Vector3(0, 0.8, 0)), rinde)
	n.gitter(Netz.HOLZ, q, Netz.umgekehrt(Netz.normalen(q, Vector3(0, 0.8, 0))), innen)
	for s: float in [-1.0, 1.0]:
		n.faecher(Netz.HOLZ, p[0 if s < 0.0 else ni], Vector3(s, 0, 0), innen.lightened(0.12))
		n.faecher(Netz.HOLZ, q[0 if s < 0.0 else ni], Vector3(-s, 0, 0), innen.darkened(0.1))
		n.kiste(Netz.HOLZ, Vector3(s * (l / 2 - 0.06), 0.694, 0), Vector3(0.12, 0.004, 0.56), innen)
		n.leiste(Netz.HOLZ, Vector3(0, 0.694, s * 0.31), Vector3(l - 0.01, 0.012, 0.085), innen.lightened(0.08))
		n.leiste(Netz.HOLZ, Vector3(s * (l / 2 - 0.35), 0.10, 0), Vector3(0.18, 0.20, 0.66), rinde.darkened(0.15))
	var f2 := PackedVector3Array([Vector3(-l / 2 + 0.12, 0.66, -0.265), Vector3(l / 2 - 0.12, 0.66, -0.265), Vector3(l / 2 - 0.12, 0.66, 0.265), Vector3(-l / 2 + 0.12, 0.66, 0.265)])
	if eis:
		n.faecher(Netz.PUTZ, f2, Vector3.UP, Color("d8e8f0"))
	else:
		n.wasser_flaeche(f2, 0.9 if n.stufe > 0 else 1.0)
	var sx := -l / 2 - 0.10
	n.leiste(Netz.HOLZ, Vector3(sx, 0.64, 0), Vector3(0.20, 1.28, 0.20), rinde, Basis(), 0.03)
	n.leiste(Netz.HOLZ, Vector3(sx, 1.30, 0), Vector3(0.26, 0.05, 0.26), innen, Basis(), 0.015)
	n.stab(Netz.LACK, Vector3(sx + 0.08, 1.14, 0), Vector3(-l / 2 + 0.38, 1.12, 0), 0.025, Color("6a6a66"), n.seg(10, 7, 4))
	n.strahl(Vector3(-l / 2 + 0.38, 1.11, 0), Vector3(0.28, 0, 0), 0.664, 0.017)


# ---- Bank ---------------------------------------------------------------------------------------------------------------------
static func _bank(n: Netz, col: Color) -> void:
	"""Parkbank: Holzlatten auf zwei Seitenteilen aus Gusseisen mit Schnörkeln; Sitzhöhe 0.48, vorn = +z"""
	var sitz := [[0.205, 0.462], [0.115, 0.460], [0.025, 0.452], [-0.065, 0.445]]
	var lehne := [[-0.165, 0.60], [-0.190, 0.71], [-0.215, 0.82], [-0.238, 0.92]]
	if n.stufe == 0:
		n.kiste(Netz.HOLZ, Vector3(0, 0.455, 0.07), Vector3(1.8, 0.045, 0.37), col)
		n.kiste(Netz.HOLZ, Vector3(0, 0.76, -0.20), Vector3(1.8, 0.38, 0.035), col, Basis(Vector3.RIGHT, -0.22))
		for x: float in [-0.78, 0.78]:
			n.kiste(Netz.GLATT, Vector3(x, 0.22, 0.17), Vector3(0.045, 0.44, 0.05), EISEN)
			n.kiste(Netz.GLATT, Vector3(x, 0.45, -0.20), Vector3(0.045, 0.94, 0.05), EISEN, Basis(Vector3.RIGHT, -0.10))
			n.kiste(Netz.GLATT, Vector3(x, 0.66, 0.0), Vector3(0.05, 0.035, 0.42), EISEN)
		return
	for e: Array in sitz:
		n.leiste(Netz.HOLZ, Vector3(0, e[1], e[0]), Vector3(1.8, 0.035, 0.078), col.lightened(0.10 * n.zahl() - 0.03), Basis(Vector3.RIGHT, -0.08), 0.01)
	for e: Array in lehne:
		n.leiste(Netz.HOLZ, Vector3(0, e[1], e[0]), Vector3(1.8, 0.078, 0.030), col.lightened(0.10 * n.zahl() - 0.03), Basis(Vector3.RIGHT, -0.22), 0.01)
	var z := n.seg(5, 3, 1)
	for s: float in [-1.0, 1.0]:
		var x := s * 0.78
		var li := func(l: Array) -> PackedVector3Array: return Netz.kurve(l.map(func(e: Vector2) -> Vector3: return Vector3(x, e.y, e.x)), z)
		# Hinterbein und Lehne in einem Zug, Vorderbein, Sitzträger, Armlehne mit Schnecke
		n.flach(Netz.LACK, li.call([Vector2(-0.245, 0.0), Vector2(-0.20, 0.12), Vector2(-0.145, 0.30), Vector2(-0.125, 0.44), Vector2(-0.155, 0.62), Vector2(-0.205, 0.80), Vector2(-0.250, 0.95)]), 0.045, 0.030, Vector3.RIGHT, EISEN)
		n.flach(Netz.LACK, li.call([Vector2(0.235, 0.0), Vector2(0.20, 0.10), Vector2(0.165, 0.24), Vector2(0.185, 0.36), Vector2(0.225, 0.44)]), 0.045, 0.030, Vector3.RIGHT, EISEN)
		n.flach(Netz.LACK, li.call([Vector2(-0.13, 0.422), Vector2(0.0, 0.424), Vector2(0.235, 0.438)]), 0.045, 0.024, Vector3.RIGHT, EISEN)
		n.flach(Netz.LACK, li.call([Vector2(-0.165, 0.655), Vector2(-0.05, 0.685), Vector2(0.09, 0.680), Vector2(0.19, 0.655), Vector2(0.235, 0.60), Vector2(0.215, 0.545), Vector2(0.165, 0.540), Vector2(0.150, 0.580), Vector2(0.180, 0.600)]), 0.050, 0.020, Vector3.RIGHT, EISEN)
		n.flach(Netz.LACK, li.call([Vector2(0.20, 0.45), Vector2(0.185, 0.50), Vector2(0.20, 0.55)]), 0.040, 0.022, Vector3.RIGHT, EISEN)
		# Schnörkel zwischen den Beinen
		n.flach(Netz.LACK, li.call([Vector2(0.175, 0.20), Vector2(0.10, 0.27), Vector2(0.02, 0.24), Vector2(-0.01, 0.16), Vector2(0.03, 0.11), Vector2(0.075, 0.13), Vector2(0.065, 0.18)]), 0.030, 0.016, Vector3.RIGHT, EISEN)
		n.flach(Netz.LACK, li.call([Vector2(-0.155, 0.27), Vector2(-0.09, 0.33), Vector2(-0.01, 0.33), Vector2(0.02, 0.28), Vector2(0.10, 0.27)]), 0.030, 0.016, Vector3.RIGHT, EISEN)
		for f2: float in [-0.245, 0.235]:
			n.leiste(Netz.LACK, Vector3(x, 0.010, f2), Vector3(0.07, 0.02, 0.07), EISEN)
		if n.stufe > 1:                                                    # Schrauben
			for e: Array in sitz:
				n.stab(Netz.LACK, Vector3(x, float(e[1]) + 0.014, e[0]), Vector3(x, float(e[1]) + 0.021, e[0]), 0.010, MESSING, 6)
			for e: Array in lehne:
				n.stab(Netz.LACK, Vector3(x, e[1], float(e[0]) + 0.012), Vector3(x, float(e[1]) + 0.002, float(e[0]) + 0.020), 0.010, MESSING, 6)
	n.stab(Netz.LACK, Vector3(-0.78, 0.25, -0.01), Vector3(0.78, 0.25, -0.01), 0.011, EISEN, n.seg(8, 5, 4))                  # Zugstange


# ---- Lampen --------------------------------------------------------------------------------------------------------------------
static func _laterne(n: Netz, licht: float) -> void:
	"""Laterne aus Gusseisen; licht = Höhe der Mitte des Glases (Bibliothek 3.5 m; scenes.gd lamp_post: h - 0.1)"""
	var k := n.seg(16, 10, 6)
	var u := licht - 0.31                                                 # hier beginnt der Kopf
	var profil := [[0.0, 0.15], [0.05, 0.15], [0.05, 0.15], [0.09, 0.125], [0.24, 0.115], [0.28, 0.13], [0.31, 0.10], [0.36, 0.075], [0.80, 0.066], [0.80, 0.066], [0.82, 0.080], [0.86, 0.080], [0.88, 0.058], [0.88, 0.058],
			[u - 0.52, 0.042], [u - 0.52, 0.042], [u - 0.50, 0.056], [u - 0.46, 0.056], [u - 0.44, 0.038], [u - 0.44, 0.038], [u - 0.08, 0.036], [u - 0.04, 0.060], [u, 0.095], [u, 0.095], [u, 0.0]]
	if n.stufe == 0:
		profil = [[0.0, 0.15], [0.28, 0.12], [0.33, 0.075], [u - 0.05, 0.042], [u, 0.095], [u, 0.0]]
	n.dreh(Netz.LACK, profil, maxi(k, 9) if n.stufe > 0 else 6, Transform3D(), EISEN)
	if n.stufe > 1:                                                         # Kanneluren und Querstange für die Leiter
		for i in range(8):
			var w := TAU * i / 8
			n.stab(Netz.LACK, Vector3(cos(w) * 0.060, 0.90, sin(w) * 0.060), Vector3(cos(w) * 0.042, u - 0.54, sin(w) * 0.042), 0.007, EISEN.lightened(0.05), 4, 0.005, false)
	if n.stufe > 0:
		n.stab(Netz.LACK, Vector3(-0.30, u - 0.27, 0), Vector3(0.30, u - 0.27, 0), 0.012, EISEN, n.seg(8, 5, 4))
		for s: float in [-1.0, 1.0]:
			n.kugel(Netz.LACK, Vector3(s * 0.31, u - 0.27, 0), Vector3.ONE * 0.022, EISEN, n.seg(8, 5, 4), n.seg(5, 3, 3))
			n.flach(Netz.LACK, Netz.kurve([Vector3(s * 0.20, u - 0.27, 0), Vector3(s * 0.15, u - 0.15, 0), Vector3(s * 0.05, u - 0.07, 0)], n.seg(4, 2, 1)), 0.018, 0.010, Vector3.BACK, EISEN)
	# Kopf: vier schräge Scheiben zwischen Eisenstäben, darin ein milchiger Leuchtkörper, Dach mit Kappe und Spitze
	var g0 := u + 0.05
	var g1 := u + 0.47
	var r0 := 0.115 * sqrt(2.0)
	var r1 := 0.170 * sqrt(2.0)
	n.dreh(Netz.LACK, [[u - 0.01, 0.09], [u + 0.01, r0 + 0.01], [u + 0.01, r0 + 0.01], [g0, r0 + 0.01], [g0, r0 + 0.01], [g0, 0.0]], 4, Transform3D(), EISEN, PI / 4)
	if n.stufe == 0:
		n.licht_koerper([[g0, r0], [g1, r1]], 4, Transform3D(), PI / 4)
	else:
		n.licht_koerper([[g0 + 0.005, 0.085], [g0 + 0.33, 0.118], [g0 + 0.385, 0.06], [g0 + 0.39, 0.0]], n.seg(14, 9, 6), Transform3D())
	for i in range(4):
		var w0 := PI / 4 + PI / 2 * i
		var w1 := w0 + PI / 2
		var a := Vector3(cos(w0), 0, sin(w0))
		var b := Vector3(cos(w1), 0, sin(w1))
		n.stab(Netz.LACK, a * r0 + Vector3(0, g0, 0), a * r1 + Vector3(0, g1, 0), 0.013, EISEN, n.seg(6, 4, 3), -1.0, false)
		n.stab(Netz.LACK, a * r1 + Vector3(0, g1, 0), b * r1 + Vector3(0, g1, 0), 0.013, EISEN, n.seg(6, 4, 3), -1.0, false)
		if n.stufe > 0:
			n.scheibe(a * (r0 - 0.005) + Vector3(0, g0, 0), b * (r0 - 0.005) + Vector3(0, g0, 0), b * (r1 - 0.005) + Vector3(0, g1, 0), a * (r1 - 0.005) + Vector3(0, g1, 0))
			n.stab(Netz.LACK, a.lerp(b, 0.5) * lerpf(r0, r1, 0.72) + Vector3(0, lerpf(g0, g1, 0.72), 0) + (a - b) * lerpf(r0, r1, 0.72) * 0.5, a.lerp(b, 0.5) * lerpf(r0, r1, 0.72) + Vector3(0, lerpf(g0, g1, 0.72), 0) - (a - b) * lerpf(r0, r1, 0.72) * 0.5, 0.006, EISEN, 4, -1.0, false)
	n.dreh(Netz.LACK, [[g1 - 0.005, 0.0], [g1 - 0.005, r1 + 0.045], [g1 - 0.005, r1 + 0.045], [g1 + 0.015, r1 + 0.045], [g1 + 0.015, r1 + 0.045], [g1 + 0.13, 0.115]], 4, Transform3D(), EISEN, PI / 4)
	n.dreh(Netz.LACK, [[g1 + 0.13, 0.115], [g1 + 0.13, 0.085], [g1 + 0.17, 0.085], [g1 + 0.175, 0.105], [g1 + 0.19, 0.09], [g1 + 0.215, 0.045], [g1 + 0.235, 0.014], [g1 + 0.25, 0.020], [g1 + 0.265, 0.020], [g1 + 0.29, 0.0]] if n.stufe > 0 else [[g1 + 0.13, 0.10], [g1 + 0.18, 0.09], [g1 + 0.28, 0.0]], maxi(k, 9) if n.stufe > 0 else 5, Transform3D(), EISEN)


static func _poller(n: Netz) -> void:
	"""Wegleuchte 1 m: runder Pfosten, Lichtring unter Lamellen, flacher Deckel"""
	var k := n.seg(20, 12, 9)
	var grau := Color("3a3c40")
	n.dreh(Netz.LACK, [[0.0, 0.135], [0.02, 0.135], [0.02, 0.135], [0.03, 0.10], [0.03, 0.10], [0.87, 0.10], [0.87, 0.10], [0.875, 0.108], [0.89, 0.108], [0.89, 0.108], [0.89, 0.0]], k, Transform3D(), grau)
	n.licht_koerper([[0.88, 0.088], [1.00, 0.088]], k, Transform3D())
	if n.stufe > 0:
		for y: float in [0.925, 0.962]:
			n.dreh(Netz.LACK, [[y - 0.006, 0.090], [y - 0.006, 0.112], [y - 0.006, 0.112], [y + 0.004, 0.112], [y + 0.004, 0.112], [y + 0.010, 0.090]], k, Transform3D(), grau)
	n.dreh(Netz.LACK, [[0.995, 0.0], [0.995, 0.115], [0.995, 0.115], [1.01, 0.115], [1.02, 0.10], [1.03, 0.0]], k, Transform3D(), grau)


static func _strasse(n: Netz) -> void:
	"""Strassenlampe 6 m: konischer Mast, gebogener Arm nach +x, flacher Kopf, das Licht schaut nach unten"""
	var grau := Color("7c8288")
	var k := n.seg(14, 9, 6)
	n.dreh(Netz.LACK, [[0.0, 0.16], [0.03, 0.16], [0.03, 0.16], [0.03, 0.105], [0.03, 0.105], [1.10, 0.10], [1.14, 0.085], [1.14, 0.085], [5.35, 0.060]], maxi(k, 9) if n.stufe > 0 else 6, Transform3D(), grau)
	if n.stufe > 0:
		n.leiste(Netz.LACK, Vector3(0, 0.72, 0.097), Vector3(0.09, 0.34, 0.012), grau.darkened(0.15))                           # Klappe
		for i in range(4):
			n.stab(Netz.LACK, Vector3(cos(PI / 4 + PI / 2 * i), 0, sin(PI / 4 + PI / 2 * i)) * 0.13 + Vector3(0, 0.02, 0), Vector3(cos(PI / 4 + PI / 2 * i), 0, sin(PI / 4 + PI / 2 * i)) * 0.13 + Vector3(0, 0.055, 0), 0.012, EISEN, 6)
	n.rohr(Netz.LACK, Netz.kurve([Vector3(0, 5.35, 0), Vector3(0.03, 5.65, 0), Vector3(0.22, 5.88, 0), Vector3(0.60, 5.96, 0), Vector3(1.05, 5.95, 0)], n.seg(5, 3, 1)), 0.055, grau, k, 0.038)
	# Kopf: flacher, vorn gerundeter Körper
	var p := []
	var j1 := n.seg(14, 10, 6)
	for e: Array in [[0.98, 0.045, 0.040, 5.945], [1.04, 0.10, 0.055, 5.935], [1.14, 0.145, 0.062, 5.925], [1.36, 0.155, 0.056, 5.915], [1.50, 0.13, 0.040, 5.905], [1.575, 0.07, 0.020, 5.895]]:
		var z := PackedVector3Array()
		for j in range(j1 + 1):
			var w := TAU * (j % j1) / j1
			z.append(Vector3(e[0], float(e[3]) + maxf(sin(w), -0.55) * float(e[2]), cos(w) * float(e[1])))
		p.append(z)
	n.gitter(Netz.LACK, p, Netz.normalen(p, [Vector3(0.98, 5.945, 0), Vector3(1.04, 5.935, 0), Vector3(1.14, 5.925, 0), Vector3(1.36, 5.915, 0), Vector3(1.50, 5.905, 0), Vector3(1.575, 5.895, 0)], true), grau.darkened(0.25))
	n.faecher(Netz.LACK, (p[0] as PackedVector3Array).slice(0, j1), Vector3.LEFT, grau.darkened(0.25))
	n.faecher(Netz.LACK, (p[-1] as PackedVector3Array).slice(0, j1), Vector3.RIGHT, grau.darkened(0.25))
	n.kiste(Netz.LACK, Vector3(1.30, 5.875, 0), Vector3(0.46, 0.030, 0.23), EISEN)
	n.licht_koerper([[5.835, 0.0], [5.835, 0.135], [5.862, 0.155]], 4, Transform3D(Basis.from_scale(Vector3(1.9, 1, 0.92)), Vector3(1.30, 0, 0)), PI / 4)
