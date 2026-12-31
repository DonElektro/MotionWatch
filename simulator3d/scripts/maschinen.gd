extends RefCounted
## Maschinen und Geräte in der Welt (Nr. sim-74), selbst gebaut mit dem Baukasten haeuser_netz.gd: ein Netz je Gegenstand, vorn = +z,
## Boden = y 0, Masse in Metern. netz(art, stufe, saat) baut, ARTEN nennt Name, Grundfläche und Höhe. Wo etwas steht: maschinen_orte.gd.
## Alles steht nur da. Marken und Schriften kommen keine vor.

const Netz = preload("res://scripts/haeuser_netz.gd")
const ARTEN := {                                    # Name, Breite x, Länge z, Höhe
	"balkenmaeher": ["Balkenmäher", 1.6, 1.9, 1.0]}

const GLATT := Netz.GLATT
const SCHWARZ := Color(0.085, 0.085, 0.09)
const GUMMI := Color(0.07, 0.068, 0.065)
const STAHL := Color(0.52, 0.54, 0.56)
const ROT := Color(0.66, 0.085, 0.06)
const GELB := Color(0.86, 0.62, 0.07)

var n                                               # haeuser_netz.gd
var fein := true


static func netz(art: String, stufe := 2, saat := 0.0) -> ArrayMesh:
	var b = load("res://scripts/maschinen.gd").new()
	b.n = Netz.new(stufe, saat)
	b.fein = stufe > 0
	b.call(art)
	return b.n.netz()


# ---- Grundformen --------------------------------------------------------------------------------------------------------
func rohr(a: Vector3, b: Vector3, r: float, c: Color, r2 := -1.0) -> void:
	n.stange(GLATT, a, b, r, c, 0 if fein else 5, r2)


func zug(p: Array, r: float, c: Color) -> void:
	"""ein gebogenes Rohr durch diese Punkte"""
	for i in range(p.size() - 1):
		rohr(p[i], p[i + 1], r, c)
		if i > 0 and fein:
			n.kugel(GLATT, p[i], Vector3(r, r, r), c, 7, 4)


func dreh(a: Vector3, achse: Vector3, profil: Array, farben, ecken := 24) -> void:
	"""Drehkörper: profil = [[Weg auf der Achse, Radius], …], farben = eine Farbe oder je Abschnitt eine"""
	var y := achse.normalized()
	var x := y.cross(Vector3.UP if absf(y.y) < 0.9 else Vector3.RIGHT).normalized()
	var z := x.cross(y)
	var m := ecken if fein else maxi(8, ecken / 3)
	for i in range(profil.size() - 1):
		var p: Array = profil[i]
		var q: Array = profil[i + 1]
		var d := Vector2(float(q[0]) - float(p[0]), float(q[1]) - float(p[1]))
		if d.length() < 0.0002:
			continue
		var nn := Vector2(-d.y, d.x).normalized()           # (Achse, aussen)
		if nn.y < 0.0 or (absf(nn.y) < 0.0001 and false):
			nn = -nn if d.x < 0.0 else nn
		var c: Color = farben[i] if farben is Array else farben
		for k in range(m):
			var w0 := TAU * k / m
			var w1 := TAU * (k + 1) / m
			var r0 := x * cos(w0) + z * sin(w0)
			var r1 := x * cos(w1) + z * sin(w1)
			var P := [a + y * p[0] + r0 * p[1], a + y * p[0] + r1 * p[1], a + y * q[0] + r1 * q[1], a + y * q[0] + r0 * q[1]]
			var N := [y * nn.x + r0 * nn.y, y * nn.x + r1 * nn.y, y * nn.x + r1 * nn.y, y * nn.x + r0 * nn.y]
			_vier(P, N, c)


func _vier(P: Array, N: Array, c: Color) -> void:
	var u := [Vector2.ZERO, Vector2.RIGHT, Vector2.ONE, Vector2.DOWN]
	for t in [[0, 1, 2], [0, 2, 3]]:
		var p := [P[t[0]], P[t[1]], P[t[2]]]
		if (p[1] - p[0]).cross(p[2] - p[0]).length() > 1e-9:
			n.dreieck(GLATT, p, [N[t[0]], N[t[1]], N[t[2]]], [u[t[0]], u[t[1]], u[t[2]]], [c, c, c], 0.0)


func weich(m: Vector3, g: Vector3, c: Color, fase := 0.02, b := Basis()) -> void:
	"""Kiste mit runden Kanten (fase = Breite der Rundung)"""
	var h := g * 0.5
	var f := minf(fase, minf(h.x, minf(h.y, h.z)) * 0.95)
	var pt := func(s: Vector3, ax: int) -> Vector3:
		var v := Vector3(s.x * (h.x - f), s.y * (h.y - f), s.z * (h.z - f))
		v[ax] = s[ax] * h[ax]
		return m + b * v
	var nr := func(s: Vector3, ax: int) -> Vector3:
		var v := Vector3.ZERO
		v[ax] = s[ax]
		return b * v
	for ax in range(3):
		var i := (ax + 1) % 3
		var j := (ax + 2) % 3
		for sa in [-1.0, 1.0]:
			var P := []
			var N := []
			for e in [[-1.0, -1.0], [1.0, -1.0], [1.0, 1.0], [-1.0, 1.0]]:
				var s := Vector3.ZERO
				s[ax] = sa
				s[i] = e[0]
				s[j] = e[1]
				P.append(pt.call(s, ax))
				N.append(nr.call(s, ax))
			_vier(P, N, c)
			for sb in [-1.0, 1.0]:                             # Kante zwischen ax und i
				var s0 := Vector3.ZERO
				s0[ax] = sa
				s0[i] = sb
				s0[j] = -1.0
				var s1 := s0
				s1[j] = 1.0
				_vier([pt.call(s0, ax), pt.call(s1, ax), pt.call(s1, i), pt.call(s0, i)], [nr.call(s0, ax), nr.call(s1, ax), nr.call(s1, i), nr.call(s0, i)], c)
	if fein:
		for sx in [-1.0, 1.0]:
			for sy in [-1.0, 1.0]:
				for sz in [-1.0, 1.0]:
					var s := Vector3(sx, sy, sz)
					n.dreieck(GLATT, [pt.call(s, 0), pt.call(s, 1), pt.call(s, 2)], [nr.call(s, 0), nr.call(s, 1), nr.call(s, 2)], [Vector2.ZERO, Vector2.RIGHT, Vector2.ONE], [c, c, c], 0.0)


func rad(m: Vector3, r: float, breit: float, felge: Color, stollen := 0, naben := 0.32) -> void:
	"""ein Rad an der Achse x: runder Reifen, Felge mit Rand und Nabe; stollen = Anzahl Stollen je Seite (0 = glatt)"""
	var h := breit * 0.5
	var ri := r * 0.56
	var fl := breit * 0.62
	dreh(m, Vector3.RIGHT, [[-h * 0.72, ri], [-h, r * 0.72], [-h * 0.92, r * 0.88], [-h * 0.6, r * 0.97], [0.0, r], [h * 0.6, r * 0.97], [h * 0.92, r * 0.88], [h, r * 0.72], [h * 0.72, ri]], GUMMI, 28)
	for s in [-1.0, 1.0]:
		dreh(m, Vector3.RIGHT * s, [[h * 0.72, ri * 1.02], [h * 0.8, ri * 0.98], [h * 0.76, ri * 0.88], [fl * 0.35, ri * 0.8], [fl * 0.3, ri * naben], [fl * 0.75, ri * naben * 0.9], [fl * 0.75, 0.0]],
				[felge.lightened(0.1), felge, felge, felge.darkened(0.12), felge, felge.darkened(0.3)], 20)
		if fein:
			for k in range(5):
				var w := TAU * k / 5.0
				n.kugel(GLATT, m + Vector3(s * fl * 0.32, cos(w) * ri * 0.52, sin(w) * ri * 0.52), Vector3.ONE * r * 0.035, STAHL, 6, 3)
	if stollen > 0:                                                # Traktorprofil: schräge Klötze, links und rechts versetzt
		for s in [-1.0, 1.0]:
			for k in range(stollen):
				var w := TAU * (k + (0.5 if s > 0.0 else 0.0)) / stollen
				var b := Basis(Vector3.RIGHT, w) * Basis(Vector3.UP, s * 0.62)
				n.kiste(GLATT, m + Basis(Vector3.RIGHT, w) * Vector3(s * h * 0.46, r * 0.985, 0.0), Vector3(h * 1.05, r * 0.075, r * 0.075), GUMMI.lightened(0.02), b)


# ---- die Geräte -----------------------------------------------------------------------------------------------------------
func balkenmaeher() -> void:
	"""Einachser mit Mähbalken: vorn quer der Balken mit Fingern, roter Motor, zwei Stollenräder mit gelben Felgen, lange Holmen"""
	var R := 0.21
	for s in [-1.0, 1.0]:
		rad(Vector3(s * 0.235, R, -0.05), R, 0.13, GELB, 13)
	rohr(Vector3(-0.2, R, -0.05), Vector3(0.2, R, -0.05), 0.022, STAHL)
	weich(Vector3(0, 0.27, -0.06), Vector3(0.19, 0.2, 0.34), SCHWARZ.lightened(0.06), 0.03)                  # Getriebe
	weich(Vector3(0, 0.24, 0.24), Vector3(0.11, 0.12, 0.3), STAHL.darkened(0.45), 0.025)                       # Antrieb nach vorn
	# Motor: Kurbelgehäuse, Zylinder mit Kühlrippen, Deckel, Tank, Auspuff
	weich(Vector3(0, 0.44, 0.02), Vector3(0.27, 0.2, 0.32), ROT, 0.045)
	for i in range(7 if fein else 1):
		weich(Vector3(0, 0.36 + i * 0.026, 0.2), Vector3(0.2, 0.012, 0.13), STAHL.darkened(0.15), 0.005)
	weich(Vector3(0, 0.44, 0.2), Vector3(0.14, 0.2, 0.09), STAHL.darkened(0.35), 0.01)
	weich(Vector3(0, 0.585, 0.02), Vector3(0.25, 0.1, 0.3), SCHWARZ, 0.045)
	dreh(Vector3(0, 0.63, -0.05), Vector3.UP, [[0.0, 0.034], [0.022, 0.034], [0.028, 0.028], [0.028, 0.0]], STAHL, 14)
	dreh(Vector3(-0.135, 0.45, 0.02), Vector3.LEFT, [[0.0, 0.1], [0.05, 0.098], [0.064, 0.08], [0.064, 0.0]], SCHWARZ.lightened(0.04), 22)
	for i in range(8 if fein else 0):
		var w := TAU * i / 8.0
		n.kiste(GLATT, Vector3(-0.2005, 0.45 + cos(w) * 0.052, 0.02 + sin(w) * 0.052), Vector3(0.004, 0.042, 0.009), STAHL.darkened(0.3), Basis(Vector3.RIGHT, w))
	zug([Vector3(0.09, 0.5, 0.26), Vector3(0.1, 0.52, 0.3), Vector3(0.1, 0.52, 0.34)], 0.014, STAHL.darkened(0.3))
	dreh(Vector3(0.1, 0.52, 0.32), Vector3(0.0, 0.0, 1.0), [[0.0, 0.0], [0.0, 0.036], [0.11, 0.036], [0.12, 0.028], [0.12, 0.0]], STAHL.darkened(0.42), 16)
	rohr(Vector3(0.1, 0.52, 0.44), Vector3(0.12, 0.535, 0.49), 0.012, STAHL.darkened(0.5))
	# Mähbalken: Rücken, Messer, Finger, Schuhe aussen, Halter in der Mitte
	var zb := 0.62
	weich(Vector3(0, 0.075, zb), Vector3(1.58, 0.022, 0.075), STAHL, 0.008)
	weich(Vector3(0, 0.092, zb + 0.022), Vector3(1.54, 0.01, 0.035), STAHL.lightened(0.18), 0.003)
	var f := 21 if fein else 9
	for i in range(f):
		var x := lerpf(-0.76, 0.76, i / float(f - 1))
		rohr(Vector3(x, 0.072, zb + 0.03), Vector3(x, 0.06, zb + 0.135), 0.0125, STAHL.darkened(0.1), 0.003)
		if fein and i < f - 1:                                       # Messerklingen: Dreiecke zwischen den Fingern
			var xm := x + 0.038
			var P := [Vector3(xm - 0.034, 0.0975, zb + 0.035), Vector3(xm + 0.034, 0.0975, zb + 0.035), Vector3(xm, 0.0955, zb + 0.1)]
			n.dreieck(GLATT, P, [Vector3.UP, Vector3.UP, Vector3.UP], [Vector2.ZERO, Vector2.RIGHT, Vector2.ONE], [STAHL.lightened(0.3), STAHL.lightened(0.3), STAHL.lightened(0.3)], 0.0)
	for s in [-1.0, 1.0]:
		weich(Vector3(s * 0.8, 0.05, zb + 0.01), Vector3(0.035, 0.07, 0.2), ROT.darkened(0.1), 0.012)
		zug([Vector3(s * 0.8, 0.02, zb + 0.1), Vector3(s * 0.8, 0.035, zb + 0.17), Vector3(s * 0.8, 0.09, zb + 0.2)], 0.013, STAHL.darkened(0.2))
		rohr(Vector3(s * 0.8, 0.02, zb - 0.09), Vector3(s * 0.8, 0.02, zb + 0.1), 0.013, STAHL.darkened(0.2))
		zug([Vector3(s * 0.05, 0.2, 0.38), Vector3(s * 0.16, 0.11, 0.54), Vector3(s * 0.2, 0.085, zb)], 0.016, SCHWARZ.lightened(0.05))
	weich(Vector3(0, 0.15, 0.48), Vector3(0.16, 0.1, 0.2), ROT, 0.03)
	weich(Vector3(0, 0.115, zb - 0.01), Vector3(0.24, 0.05, 0.07), SCHWARZ.lightened(0.05), 0.012)
	# Holmen: vom Getriebe schräg nach hinten oben, Gummigriffe, Hebel, Querrohr, Seilzüge
	for s in [-1.0, 1.0]:
		zug([Vector3(s * 0.07, 0.38, -0.17), Vector3(s * 0.14, 0.56, -0.4), Vector3(s * 0.25, 0.88, -0.86), Vector3(s * 0.27, 0.96, -1.0), Vector3(s * 0.275, 0.975, -1.09)], 0.015, SCHWARZ)
		dreh(Vector3(s * 0.27, 0.962, -1.01), Vector3(s * 0.02, 0.09, -1.0), [[0.0, 0.0], [0.0, 0.021], [0.02, 0.019], [0.1, 0.019], [0.13, 0.022], [0.135, 0.0]], GUMMI.lightened(0.04), 12)
		zug([Vector3(s * 0.262, 0.92, -0.93), Vector3(s * 0.262, 0.9, -0.97), Vector3(s * 0.268, 0.915, -1.11)], 0.006, STAHL)
		if fein:
			zug([Vector3(s * 0.258, 0.91, -0.93), Vector3(s * 0.19, 0.72, -0.6), Vector3(s * 0.1, 0.56, -0.3), Vector3(s * 0.05, 0.5, -0.1)], 0.0045, SCHWARZ.lightened(0.08))
	rohr(Vector3(-0.19, 0.71, -0.615), Vector3(0.19, 0.71, -0.615), 0.012, SCHWARZ)
	zug([Vector3(0.02, 0.36, -0.18), Vector3(0.03, 0.62, -0.42), Vector3(0.03, 0.72, -0.5)], 0.008, STAHL)          # Schalthebel
	n.kugel(GLATT, Vector3(0.03, 0.73, -0.508), Vector3.ONE * 0.02, ROT, 9, 6)
