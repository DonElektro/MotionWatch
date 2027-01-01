extends RefCounted
## Park-Dinge (Nr. haeuser-3, Punkt 7): Spielgeräte aus Rundholz, Brettern und lackiertem Stahl. Schaukel, Rutschbahn, Sandkasten, Klettergerüst,
## Wippe. Masse, Lage und Parameter wie bib_objekte.gd (_k_swing, _k_slide, _k_sandpit, _k_climbing, _k_seesaw); nichts bewegt sich (wie heute).

const Netz = preload("res://scripts/park_netz.gd")
const RUND := Color("92704c")
const BRETT := Color("835f3d")
const DUNKEL := Color("5e4029")
const STAHL := Color("84898f")
const SCHWARZ := Color("1e1f22")
const ROT := Color("c0392b")
const BLAU := Color("2a6fb0")
const GELB := Color("e8b21e")
const GRUEN := Color("2f9a68")


static func bauen(art: String, stufe := 2, q := {}) -> Netz:
	var n := Netz.new(stufe, 0.5)
	match art:
		"swing":
			_schaukel(n, int(q.get("seats", 2)))
		"slide":
			_rutsche(n, float(q.get("h", 2.0)))
		"sandpit":
			_sand(n, float(q.get("w", 4.0)))
		"climbing":
			_klettern(n)
		"seesaw":
			_wippe(n)
	return n


static func _pfosten(n: Netz, a: Vector3, b: Vector3, r: float, kappe := true) -> void:
	"""ein runder Holzpfosten, unten in einem Schuh aus Stahl, oben gerundet"""
	var k := n.seg(12, 8, 5)
	n.stab(Netz.HOLZ, a, b, r, RUND, k, r * 0.94, not kappe)
	var d := (b - a).normalized()
	if kappe:
		n.stab(Netz.HOLZ, b, b + d * r * 0.5, r * 0.94, RUND.darkened(0.1), k, r * 0.5)
	if n.stufe > 0:
		n.stab(Netz.LACK, a, a + d * 0.16, r * 1.12, STAHL, k)


static func _schaukel(n: Netz, sitze: int) -> void:
	var b := 1.4 * sitze + 0.6
	n.stab(Netz.HOLZ, Vector3(-b / 2 - 0.12, 2.4, 0), Vector3(b / 2 + 0.12, 2.4, 0), 0.07, RUND, n.seg(12, 8, 5))
	for s: float in [-1.0, 1.0]:
		var x := s * b / 2
		for g: float in [-1.0, 1.0]:
			_pfosten(n, Vector3(x, 0, g * 0.80), Vector3(x, 2.42, g * 0.055), 0.06, false)
		n.stab(Netz.HOLZ, Vector3(x, 0.85, -0.55), Vector3(x, 0.85, 0.55), 0.04, RUND.darkened(0.08), n.seg(8, 6, 4))      # Querholz
		if n.stufe > 0:
			n.stab(Netz.LACK, Vector3(x - 0.08, 2.40, 0), Vector3(x + 0.08, 2.40, 0), 0.10, STAHL, n.seg(14, 8, 6))      # Kopfschelle
	for i in range(sitze):
		var x2 := -b / 2 + 0.3 + 1.4 * (i + 0.5)
		var col := ROT if i % 2 == 0 else BLAU
		for g: float in [-1.0, 1.0]:
			var oben := Vector3(x2 + g * 0.24, 2.33, 0)
			if n.stufe > 0:
				n.stab(Netz.LACK, oben + Vector3(-0.02, 0.07, 0), oben + Vector3(0.02, 0.07, 0), 0.085, STAHL, n.seg(12, 8, 5))
				n.stab(Netz.LACK, oben + Vector3(0, 0.02, 0), oben + Vector3(0, -0.05, 0), 0.014, STAHL, 5)
			n.kette(oben + Vector3(0, -0.04, 0), Vector3(x2 + g * 0.24, 0.54, 0), STAHL)
			if n.stufe > 1:                                            # Dreieck am Sitz
				for z: float in [-0.08, 0.08]:
					n.stab(Netz.LACK, Vector3(x2 + g * 0.24, 0.60, 0), Vector3(x2 + g * 0.24, 0.51, z), 0.006, STAHL, 4)
		var li := PackedVector3Array()                               # Gummisitz, leicht durchgebogen
		for k in range(n.seg(9, 5, 3)):
			var u := 2.0 * k / (n.seg(9, 5, 3) - 1) - 1.0
			li.append(Vector3(x2 + u * 0.255, 0.49 + 0.025 * u * u, 0))
		n.flach(Netz.LACK, li, 0.21, 0.035, Vector3.BACK, col)
		if n.stufe > 1:
			for z: float in [-0.098, 0.098]:
				var l2 := PackedVector3Array()
				for e in li:
					l2.append(e + Vector3(0, 0, z))
				n.rohr(Netz.LACK, l2, 0.02, SCHWARZ, 6)


static func _rutsche(n: Netz, h: float) -> void:
	for x: float in [-0.55, 0.55]:
		for z: float in [-0.55, 0.55]:
			n.leiste(Netz.HOLZ, Vector3(x, (h + 1.5) / 2, z), Vector3(0.10, h + 1.5, 0.10), RUND)
			if n.stufe > 0:
				n.leiste(Netz.LACK, Vector3(x, 0.08, z), Vector3(0.115, 0.16, 0.115), STAHL)
	# Plattform: Bretter auf zwei Balken
	for x: float in [-0.5, 0.5]:
		n.leiste(Netz.HOLZ, Vector3(x, h - 0.09, 0), Vector3(0.06, 0.12, 1.2), DUNKEL)
	if n.stufe > 0:
		for i in range(8):
			n.leiste(Netz.HOLZ, Vector3(0, h + 0.015, -0.525 + 0.15 * i), Vector3(1.2, 0.05, 0.138), BRETT.lightened(0.08 * n.zahl()))
	else:
		n.kiste(Netz.BRETTER, Vector3(0, h + 0.015, 0), Vector3(1.2, 0.05, 1.2), BRETT)
	# Brüstung links und rechts: Bretter mit Lücken
	for s: float in [-1.0, 1.0]:
		n.leiste(Netz.HOLZ, Vector3(s * 0.55, h + 0.82, 0), Vector3(0.06, 0.10, 1.0), RUND)
		for i in range(n.seg(7, 5, 3)):
			var z2 := lerpf(-0.42, 0.42, float(i) / (n.seg(7, 5, 3) - 1))
			n.leiste(Netz.HOLZ, Vector3(s * 0.56, h + 0.42, z2), Vector3(0.025, 0.72, [0.2, 0.15, 0.10][n.stufe]), [GELB, GRUEN][i % 2] if n.stufe > 0 else GRUEN)
	n.leiste(Netz.HOLZ, Vector3(0, h + 1.02, 0.55), Vector3(1.0, 0.09, 0.05), RUND)
	# Dach: First längs z, rote Schindeln, Bretter am Giebel
	var l := Vector2(0.75, 0.8).length()
	var w := atan2(0.8, 0.75)
	for s: float in [-1.0, 1.0]:
		var b := Basis(Vector3.BACK, -s * w)
		var m := Vector3(s * 0.375, h + 1.9, 0)
		n.kiste(Netz.BRETTER, m - b.y * 0.02, Vector3(l, 0.03, 1.46), DUNKEL, b)
		var reihen := n.seg(6, 4, 1)
		for i in range(reihen):                                     # jede Reihe liegt auf der unteren
			var u := (-0.5 + (i + 0.5) / reihen) * l * s * -1.0
			n.leiste(Netz.HOLZ, m + b * Vector3(u, 0.018 if reihen > 1 else 0.01, 0), Vector3(l / reihen + 0.03, 0.02, 1.52), ROT.darkened(0.12 * n.zahl()), b * Basis(Vector3.BACK, s * (0.07 if reihen > 1 else 0.0)))
	n.leiste(Netz.HOLZ, Vector3(0, h + 2.31, 0), Vector3(0.10, 0.05, 1.54), ROT.darkened(0.25))
	for z: float in [-0.66, 0.66]:
		var g := [Vector3(-0.66, h + 1.52, z), Vector3(0.66, h + 1.52, z), Vector3(0, h + 2.24, z)]
		for s: float in [-1.0, 1.0]:
			n.faecher(Netz.BRETTER, PackedVector3Array(g), Vector3(0, 0, s), BRETT)
	# Leiter hinten
	for s: float in [-1.0, 1.0]:
		n.stab(Netz.LACK, Vector3(s * 0.30, 0, -1.02), Vector3(s * 0.30, h, -0.60), 0.022, GRUEN, n.seg(10, 7, 4))
		n.rohr(Netz.LACK, Netz.kurve([Vector3(s * 0.30, h, -0.60), Vector3(s * 0.32, h + 0.55, -0.56), Vector3(s * 0.40, h + 0.80, -0.52)], n.seg(4, 2, 1)), 0.022, GRUEN, n.seg(10, 7, 4))
	for i in range(int(h / 0.3)):
		var t := 0.3 * (i + 1) / h
		if t < 0.97:
			n.leiste(Netz.HOLZ, Vector3(0, h * t, -1.02 + 0.42 * t), Vector3(0.60, 0.035, 0.10), BRETT)
	# Rutschbahn: Mulde aus blankem Stahl mit grünen Wangen, unten flach auslaufend
	var li := Netz.kurve([Vector3(0, h + 0.03, 0.56), Vector3(0, h - 0.04, 0.80), Vector3(0, h * 0.52, 1.95), Vector3(0, 0.36, 3.02), Vector3(0, 0.27, 3.42), Vector3(0, 0.25, 3.80)], n.seg(5, 3, 2))
	var k := n.seg(8, 6, 4)
	var p := []
	var un := []
	var wl := [PackedVector3Array(), PackedVector3Array()]
	for e in li:
		var z := PackedVector3Array()
		var y := PackedVector3Array()
		for j in range(k + 1):
			var u := 2.0 * j / k - 1.0
			var q := e + Vector3(u * 0.285, 0.045 * pow(absf(u), 4.0), 0)
			z.append(q)
			y.append(q + Vector3(0, -0.02, 0))
		p.append(z)
		un.append(y)
		wl[0].append(e + Vector3(-0.30, 0.09, 0))
		wl[1].append(e + Vector3(0.30, 0.09, 0))
	n.gitter(Netz.LACK, p, Netz.normalen(p, Vector3(0, -30, -20)), Color("c6cacd"))
	n.gitter(Netz.LACK, un, Netz.normalen(un, Vector3(0, 40, 30)), Color("8f9498"))
	for s in range(2):
		var g := []                                                  # Wange, senkrecht, mit rundem Rand oben
		for e: Vector3 in wl[s]:
			g.append(PackedVector3Array([e + Vector3(0, -0.14, 0), e + Vector3(0, 0.10, 0)]))
		var nn := Netz.normalen(g, Vector3(0, 1, 2))
		var aus := []
		for z: PackedVector3Array in g:
			aus.append(PackedVector3Array([z[0] + Vector3(0.02 * (s * 2 - 1), 0, 0), z[1] + Vector3(0.02 * (s * 2 - 1), 0, 0)]))
		n.gitter(Netz.LACK, aus, nn, GRUEN)
		n.gitter(Netz.LACK, g, Netz.umgekehrt(nn), GRUEN)
		var r := PackedVector3Array()
		for e: Vector3 in wl[s]:
			r.append(e + Vector3(0.01 * (s * 2 - 1), 0.10, 0))
		n.rohr(Netz.LACK, r, 0.022, GRUEN, n.seg(8, 6, 4))
	for x: float in [-0.24, 0.24]:                                   # Stützen unter der Bahn
		n.stab(Netz.LACK, Vector3(x, 0, 2.30), Vector3(x, h * 0.40, 2.30), 0.025, STAHL, n.seg(8, 6, 4))
		n.stab(Netz.LACK, Vector3(x, 0, 3.55), Vector3(x, 0.24, 3.55), 0.025, STAHL, n.seg(8, 6, 4))


static func _sand(n: Netz, b: float) -> void:
	var f := b / 4.0                                                 # Spielzeug und Haufen rücken bei kleinen Kästen zusammen
	# Rahmen aus Kantholz mit Sitzbrettern in den Ecken
	for i in range(4):
		var bs := Basis(Vector3.UP, PI / 2 * i)
		n.leiste(Netz.HOLZ, bs * Vector3(0, 0.08, b / 2), Vector3(b + 0.15, 0.155, 0.15), RUND.darkened(0.05 * (i % 2)), bs, 0.02)
		n.leiste(Netz.HOLZ, bs * Vector3(0, 0.225, b / 2), Vector3(b - 0.15 if i % 2 == 0 else b + 0.15, 0.14, 0.14), RUND, bs, 0.02)
		if n.stufe > 0:
			for k in range(3):                                      # Eck-Sitz: drei Bretter schräg
				var l := (0.95 - 0.26 * k) * minf(1.0, f * 1.3)
				n.leiste(Netz.HOLZ, bs * (Vector3(b / 2 - 0.28 + 0.09 * k, 0.315, b / 2 - 0.28 + 0.09 * k)), Vector3(l, 0.035, 0.12), BRETT.lightened(0.06 * k), bs * Basis(Vector3.UP, PI / 4))
	# Sand mit Mulden und einem Haufen
	var k2 := n.seg(22, 13, 6)
	var p := []
	for i in range(k2 + 1):
		var z := PackedVector3Array()
		for j in range(k2 + 1):
			var q := Vector2(-0.5 + float(j) / k2, -0.5 + float(i) / k2) * (b - 0.14)
			var y := 0.12 + 0.018 * sin(q.x * 5.1 + q.y * 2.3) + 0.014 * sin(q.y * 6.7 - q.x * 3.1)
			y += 0.20 * exp(-(q - Vector2(-0.75, -0.45) * f).length_squared() / 0.16) - 0.05 * exp(-(q - Vector2(0.55, 0.65) * f).length_squared() / 0.10)
			z.append(Vector3(q.x, y, q.y))
		p.append(z)
	n.gitter(Netz.PUTZ, p, Netz.normalen(p, Vector3(0, -30, 0)), Color("d8c08a"))
	# Spielzeug
	var e2 := Transform3D(Basis(), Vector3(0.5 * f, 0.12, 0.3 * f))
	var m := e2.origin - Vector3(0.5, 0.12, 0.3)
	n.dreh(Netz.LACK, [[0.0, 0.085], [0.20, 0.115], [0.205, 0.122], [0.215, 0.122], [0.215, 0.122], [0.215, 0.108], [0.215, 0.108], [0.03, 0.08]], n.seg(16, 10, 9), e2, GELB)
	if n.stufe > 0:
		n.faecher(Netz.PUTZ, _kreis(m + Vector3(0.5, 0.29, 0.3), 0.102, 12), Vector3.UP, Color("cdb47c"))
		n.rohr(Netz.LACK, Netz.kurve([m + Vector3(0.385, 0.32, 0.3), m + Vector3(0.40, 0.40, 0.34), m + Vector3(0.5, 0.45, 0.37), m + Vector3(0.60, 0.40, 0.34), m + Vector3(0.615, 0.32, 0.3)], 3), 0.006, Color("f2f2f2"), 5)
		n.stab(Netz.LACK, m + Vector3(0.80, 0.16, 0.05), m + Vector3(0.62, 0.17, -0.12), 0.012, ROT, 6)                       # Schaufel
		n.leiste(Netz.LACK, m + Vector3(0.565, 0.165, -0.172), Vector3(0.09, 0.012, 0.12), ROT, Basis(Vector3.UP, atan2(0.18, 0.17)))
		for g: Array in [[Vector3(-0.28 * f, 0.13, 0.75 * f), BLAU], [Vector3(0.02, 0.13, 1.02 * f), ROT]]:                       # Förmchen
			n.dreh(Netz.LACK, [[0.0, 0.075], [0.06, 0.05], [0.06, 0.05], [0.065, 0.0]], n.seg(10, 7, 6), Transform3D(Basis(), g[0]), g[1])
		n.dreh(Netz.PUTZ, [[0.0, 0.115], [0.16, 0.085], [0.16, 0.085], [0.161, 0.0]], n.seg(14, 9, 9), Transform3D(Basis(), Vector3(0.15, 0.12, -0.75 * f)), Color("d2b980"))    # Sandkuchen


static func _kreis(m: Vector3, r: float, k: int) -> PackedVector3Array:
	var out := PackedVector3Array()
	for i in range(k):
		out.append(m + Vector3(cos(TAU * i / k), 0, sin(TAU * i / k)) * r)
	return out


static func _klettern(n: Netz) -> void:
	for x: float in [-1.0, 0.0, 1.0]:
		for z: float in [-1.0, 0.0, 1.0]:
			n.stab(Netz.LACK, Vector3(x, 0, z), Vector3(x, 1.97, z), 0.042, BLAU, n.seg(12, 8, 5))
			if n.stufe > 0:
				n.kugel(Netz.LACK, Vector3(x, 2.0, z), Vector3.ONE * 0.058, BLAU, n.seg(10, 7, 5), n.seg(6, 4, 3))
				n.dreh(Netz.GLATT, [[0.0, 0.11], [0.03, 0.10], [0.05, 0.045]], n.seg(12, 9, 9), Transform3D(Basis(), Vector3(x, 0, z)), Color("8a8780"))
	for y: float in [0.7, 1.4, 2.0]:
		for z: float in [-1.0, 0.0, 1.0]:
			if z == 0.0 and y < 2.0 and n.stufe == 0:
				continue
			n.stab(Netz.LACK, Vector3(-1, y, z), Vector3(1, y, z), 0.026, GELB, n.seg(8, 6, 4), -1.0, false)
		for x: float in [-1.0, 1.0]:
			n.stab(Netz.LACK, Vector3(x, y, -1), Vector3(x, y, 1), 0.026, GELB, n.seg(8, 6, 4), -1.0, false)
		if n.stufe > 0:
			for x: float in [-1.0, 0.0, 1.0]:                             # Schellen an den Knoten
				for z: float in [-1.0, 0.0, 1.0]:
					if y < 2.0:
						n.stab(Netz.LACK, Vector3(x, y - 0.035, z), Vector3(x, y + 0.035, z), 0.052, STAHL, n.seg(10, 7, 5))
	# oben Sprossen zum Hangeln, hinten ein Kletternetz aus roten Seilen
	for i in range(n.seg(5, 5, 3)):
		var z := -1.0 + 2.0 * (i + 1) / (n.seg(5, 5, 3) + 1)
		if absf(z) > 0.05:
			n.stab(Netz.LACK, Vector3(-1, 2.0, z), Vector3(0, 2.0, z), 0.020, GELB, n.seg(8, 6, 4), -1.0, false)
	var m := n.seg(5, 5, 3)
	for i in range(1, m):
		var u := float(i) / m
		n.stab(Netz.GLATT, Vector3(u, 0.72, -1), Vector3(u, 2.0, -1), 0.010, ROT, n.seg(5, 4, 3), -1.0, false)
		n.stab(Netz.GLATT, Vector3(0, 0.7 + 1.3 * u, -1), Vector3(1, 0.7 + 1.3 * u, -1), 0.010, ROT, n.seg(5, 4, 3), -1.0, false)
		if n.stufe > 1:
			for j in range(1, m):
				n.kugel(Netz.LACK, Vector3(u, 0.7 + 1.3 * j / m, -1), Vector3.ONE * 0.02, SCHWARZ, 6, 4)


static func _wippe(n: Netz) -> void:
	var t := Transform3D(Basis(Vector3.BACK, deg_to_rad(8.0)), Vector3(0, 0.55, 0))
	# Bock aus Stahl mit Lager, Fundament aus Holz
	n.leiste(Netz.HOLZ, Vector3(0, 0.05, 0), Vector3(0.36, 0.10, 0.50), DUNKEL)
	for s: float in [-1.0, 1.0]:
		for g: float in [-1.0, 1.0]:
			n.stab(Netz.LACK, Vector3(g * 0.13, 0.08, s * 0.19), Vector3(0, 0.50, s * 0.19), 0.022, BLAU, n.seg(8, 6, 4))
	n.stab(Netz.LACK, Vector3(0, 0.50, -0.23), Vector3(0, 0.50, 0.23), 0.032, STAHL, n.seg(12, 8, 5))
	n.leiste(Netz.HOLZ, t * Vector3.ZERO, Vector3(3.2, 0.085, 0.16), RUND, t.basis, 0.02)
	for s: float in [-1.0, 1.0]:
		n.leiste(Netz.LACK, t * Vector3(s * 1.42, 0.06, 0), Vector3(0.34, 0.04, 0.27), ROT, t.basis, 0.015)
		if n.stufe > 0:
			n.leiste(Netz.LACK, t * Vector3(s * 1.57, 0.15, 0), Vector3(0.035, 0.17, 0.25), ROT, t.basis, 0.012)
		n.stab(Netz.LACK, t * Vector3(s * 1.17, 0.03, 0), t * Vector3(s * 1.13, 0.30, 0), 0.016, GELB, n.seg(8, 6, 4))
		n.stab(Netz.LACK, t * Vector3(s * 1.13, 0.30, -0.15), t * Vector3(s * 1.13, 0.30, 0.15), 0.016, GELB, n.seg(8, 6, 4))
		if n.stufe > 1:
			for g: float in [-1.0, 1.0]:
				n.stab(Netz.GLATT, t * Vector3(s * 1.13, 0.30, g * 0.06), t * Vector3(s * 1.13, 0.30, g * 0.16), 0.021, SCHWARZ, 8)
		# halber Reifen im Boden als Puffer
		var l := PackedVector3Array()
		for i in range(n.seg(10, 7, 4) + 1):
			var w := PI * i / n.seg(10, 7, 4)
			l.append(Vector3(s * 1.36 + 0.15 * cos(w), 0.155 * sin(w), 0))
		n.rohr(Netz.GLATT, l, 0.055, SCHWARZ, n.seg(10, 7, 4))
