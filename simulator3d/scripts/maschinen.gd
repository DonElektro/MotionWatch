extends RefCounted
## Maschinen und Geräte in der Welt (Nr. sim-74), selbst gebaut mit dem Baukasten haeuser_netz.gd: ein Netz je Gegenstand, vorn = +z,
## Boden = y 0, Masse in Metern. netz(art, stufe, saat) baut, ARTEN nennt Name, Grundfläche und Höhe. Wo etwas steht: maschinen_orte.gd.
## Alles steht nur da. Marken und Schriften kommen keine vor.

const Netz = preload("res://scripts/haeuser_netz.gd")
const ARTEN := {                                    # Name, Breite x, Länge z, Höhe
	"balkenmaeher": ["Balkenmäher", 1.6, 1.9, 1.0],
	"heureihe": ["Heureihe", 0.9, 5.0, 0.35],
	"transporter": ["Transporter", 1.75, 4.6, 2.05],
	"bandrechen": ["Bandrechen", 2.3, 2.0, 1.05],
	"milchkannen": ["Milchkannen", 1.0, 0.5, 0.6],
	"zaungeraet": ["Weidezaun-Gerät", 0.35, 0.3, 0.9],
	"spaltbock": ["Holzspaltbock mit Axt", 1.5, 1.3, 0.9],
	"motorsaege": ["Motorsäge", 0.28, 0.9, 0.3],
	"rueckewagen": ["Rückewagen mit Stämmen", 2.0, 5.6, 2.3],
	"leiterwagen": ["Leiterwagen", 0.65, 1.7, 0.75],
	"auffahrkeile": ["Auffahrkeile", 0.8, 0.65, 0.12],
	"kanister": ["Wasserkanister", 0.45, 0.3, 0.42],
	"motorroller": ["Motorroller", 0.7, 1.75, 1.1],
	"schneefraese": ["Schneefräse", 0.72, 1.5, 1.05],
	"schneeschaufeln": ["Schneeschaufeln", 0.9, 0.4, 1.4],
	"schlitten": ["Schlitten", 0.38, 1.05, 0.3]}

const GLATT := Netz.GLATT
const SCHWARZ := Color(0.085, 0.085, 0.09)
const GUMMI := Color(0.07, 0.068, 0.065)
const STAHL := Color(0.52, 0.54, 0.56)
const ROT := Color(0.66, 0.085, 0.06)
const GELB := Color(0.84, 0.66, 0.08)
const HOLZ := Color(0.62, 0.5, 0.35)
const HOLZ_ALT := Color(0.5, 0.45, 0.39)
const RINDE := Color(0.43, 0.36, 0.3)
const SCHNITT := Color(0.84, 0.72, 0.52)
const GRUEN := Color(0.17, 0.42, 0.22)
const CREME := Color(0.8, 0.77, 0.68)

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


func brett(m: Vector3, g: Vector3, c: Color, b := Basis()) -> void:
	n.kiste(Netz.BRETTER if fein else GLATT, m, g, c, b)


func stamm(a: Vector3, b: Vector3, r: float) -> void:
	"""ein Baumstamm: Rinde aussen, helle Schnittflächen mit Jahrringen"""
	var d := b - a
	var c := RINDE.lightened(n.zahl() * 0.1)
	dreh(a, d, [[0.0, r], [d.length() * 0.35, r * 0.98], [d.length() * 0.7, r * 0.95], [d.length(), r * 0.9]], c, 14)
	for e in [[a, -d, r], [b, d, r * 0.9]]:
		dreh(e[0], e[1], [[0.0, e[2]], [0.003, e[2] * 0.9], [0.0031, e[2] * 0.62], [0.0032, e[2] * 0.3], [0.0033, 0.0]], [RINDE.lightened(0.15), SCHNITT, SCHNITT.darkened(0.1), SCHNITT.darkened(0.22)], 14)


func heureihe() -> void:
	"""ein Schwad Heu, 5 m lang: flacher Wall, darüber viele Halme"""
	var L := 5.0
	var q := 12 if fein else 5
	var h := func(z: float) -> float: return 0.26 + 0.06 * sin(z * 2.1 + n.saat * 9.0) + 0.035 * sin(z * 5.3)
	var x0 := func(z: float) -> float: return 0.09 * sin(z * 1.3 + n.saat * 5.0)
	var pt := func(i: int, k: int) -> Vector3:
		var z: float = -L / 2.0 + L * i / q
		var w := PI * k / 6.0
		var e: float = 0.25 if i == 0 or i == q else 1.0
		return Vector3(x0.call(z) - cos(w) * 0.42 * lerpf(0.6, 1.0, e), sin(w) * h.call(z) * e - 0.02, z)
	for i in range(q):
		for k in range(6):
			var P := [pt.call(i, k), pt.call(i + 1, k), pt.call(i + 1, k + 1), pt.call(i, k + 1)]
			var N := []
			for kk in [k, k, k + 1, k + 1]:
				N.append(Vector3(-cos(PI * kk / 6.0) * 0.7, sin(PI * kk / 6.0) + 0.3, 0.0).normalized())
			_vier(P, N, Color(0.68, 0.63, 0.4).lightened(n.zahl() * 0.09))
	for i in range(1700 if fein else 90):                            # Halme
		var z: float = (n.zahl() - 0.5) * L * 0.99
		var w: float = PI * (0.04 + 0.92 * n.zahl())
		var m := Vector3(x0.call(z) - cos(w) * 0.42, sin(w) * h.call(z), z)
		var nn := Vector3(-cos(w), sin(w) + 0.35, 0.0).normalized()
		var d: Vector3 = Vector3(n.zahl() - 0.5, (n.zahl() - 0.45) * 0.55, n.zahl() - 0.5).normalized() * (0.07 + 0.12 * n.zahl()) * (1.0 if fein else 1.8)
		var s: Vector3 = d.cross(nn).normalized() * (0.0075 if fein else 0.018)
		var c: Color = [Color(0.82, 0.76, 0.52), Color(0.74, 0.7, 0.44), Color(0.66, 0.67, 0.42), Color(0.88, 0.82, 0.6)][int(n.zahl() * 3.99)]
		n.dreieck(GLATT, [m - d + s, m - d - s, m + d + nn * 0.02], [nn, nn, nn], [Vector2.ZERO, Vector2.RIGHT, Vector2.ONE], [c.darkened(0.12), c.darkened(0.12), c], 0.0)


func transporter() -> void:
	"""Bergtransporter: Kabine vorn, Ladebrücke mit Holzboden und Gattern, grobe Räder"""
	for s in [-1.0, 1.0]:
		for z in [1.35, -1.25]:
			rad(Vector3(s * 0.7, 0.38, z), 0.38, 0.27, GELB, 15)
	weich(Vector3(0, 0.55, 0.0), Vector3(0.5, 0.18, 4.0), SCHWARZ.lightened(0.05), 0.02)
	for z in [1.35, -1.25]:
		rohr(Vector3(-0.62, 0.38, z), Vector3(0.62, 0.38, z), 0.05, SCHWARZ.lightened(0.05))
	# Kabine
	weich(Vector3(0, 0.86, 1.62), Vector3(1.5, 0.52, 1.16), GRUEN, 0.07)
	weich(Vector3(0, 0.62, 2.22), Vector3(1.5, 0.16, 0.1), SCHWARZ.lightened(0.08), 0.03)
	weich(Vector3(0, 1.98, 1.55), Vector3(1.5, 0.09, 1.25), CREME, 0.04)
	for s in [-1.0, 1.0]:
		zug([Vector3(s * 0.7, 1.1, 2.12), Vector3(s * 0.68, 1.95, 1.98)], 0.032, GRUEN)
		zug([Vector3(s * 0.7, 1.1, 1.08), Vector3(s * 0.69, 1.95, 1.06)], 0.032, GRUEN)
		n.scheibe(Vector3(s * 0.7, 1.12, 1.1), Vector3(s * 0.7, 1.12, 2.1), Vector3(s * 0.685, 1.94, 1.97), Vector3(s * 0.685, 1.94, 1.08))
		dreh(Vector3(s * 0.52, 0.92, 2.185), Vector3(0, 0, 1), [[0.0, 0.095], [0.03, 0.095], [0.035, 0.08], [0.028, 0.0]], [STAHL, STAHL.lightened(0.2), Color(0.93, 0.92, 0.85)], 18)
		weich(Vector3(s * 0.66, 0.72, 2.21), Vector3(0.07, 0.05, 0.03), Color(0.85, 0.4, 0.05), 0.01)
		zug([Vector3(s * 0.71, 1.5, 2.04), Vector3(s * 0.86, 1.52, 2.1)], 0.012, SCHWARZ)
		weich(Vector3(s * 0.9, 1.5, 2.1), Vector3(0.13, 0.22, 0.03), SCHWARZ, 0.012)
		weich(Vector3(s * 0.752, 0.98, 1.24), Vector3(0.02, 0.025, 0.12), SCHWARZ, 0.008)
		weich(Vector3(s * 0.7, 0.82, 1.38), Vector3(0.2, 0.07, 0.9), SCHWARZ.lightened(0.04), 0.03)
	n.scheibe(Vector3(-0.68, 1.12, 2.13), Vector3(0.68, 1.12, 2.13), Vector3(0.66, 1.94, 1.99), Vector3(-0.66, 1.94, 1.99))
	n.scheibe(Vector3(-0.68, 1.12, 1.07), Vector3(0.68, 1.12, 1.07), Vector3(0.66, 1.94, 1.05), Vector3(-0.66, 1.94, 1.05))
	for i in range(5 if fein else 0):
		weich(Vector3(0, 0.78 + i * 0.045, 2.2), Vector3(0.62, 0.018, 0.02), SCHWARZ, 0.006)
	weich(Vector3(0.34, 1.2, 1.35), Vector3(0.46, 0.12, 0.46), SCHWARZ.lightened(0.06), 0.04)
	weich(Vector3(0.34, 1.45, 1.13), Vector3(0.46, 0.45, 0.1), SCHWARZ.lightened(0.06), 0.04)
	weich(Vector3(-0.34, 1.2, 1.35), Vector3(0.46, 0.12, 0.46), SCHWARZ.lightened(0.06), 0.04)
	weich(Vector3(-0.34, 1.45, 1.13), Vector3(0.46, 0.45, 0.1), SCHWARZ.lightened(0.06), 0.04)
	rohr(Vector3(0.34, 1.15, 1.98), Vector3(0.34, 1.36, 1.8), 0.018, SCHWARZ)
	var lk := Vector3(0, 0.75, -0.66).normalized()
	for i in range(16 if fein else 6):
		var m := 16 if fein else 6
		var q := func(k: int) -> Vector3: return Vector3(0.34, 1.37, 1.79) + Vector3.RIGHT * cos(TAU * k / m) * 0.18 + Vector3(0, 0.66, 0.75) * sin(TAU * k / m) * 0.18
		rohr(q.call(i), q.call(i + 1), 0.014, SCHWARZ)
	rohr(Vector3(0.16, 1.37, 1.79), Vector3(0.52, 1.37, 1.79), 0.011, SCHWARZ)
	# Ladebrücke
	weich(Vector3(0, 0.72, -0.78), Vector3(1.62, 0.07, 3.0), GRUEN.darkened(0.2), 0.015)
	for i in range(8 if fein else 1):
		brett(Vector3(-0.7 + i * 0.2, 0.77, -0.78) if fein else Vector3(0, 0.77, -0.78), Vector3(0.19 if fein else 1.58, 0.035, 2.96), HOLZ_ALT.lightened(n.zahl() * 0.08))
	for s in [-1.0, 1.0]:
		for i in range(3):
			brett(Vector3(s * 0.8, 0.88 + i * 0.16, -0.78), Vector3(0.03, 0.12, 2.98), HOLZ.lightened(n.zahl() * 0.06))
		for z in [0.62, -0.3, -1.25, -2.18]:
			weich(Vector3(s * 0.825, 0.98, z), Vector3(0.035, 0.52, 0.06), GRUEN, 0.01)
	for z in [0.7, -2.27]:
		for i in range(3):
			brett(Vector3(0, 0.88 + i * 0.16, z), Vector3(1.6, 0.12, 0.03), HOLZ.lightened(n.zahl() * 0.06))
	for s in [-1.0, 1.0]:
		weich(Vector3(s * 0.6, 0.62, -2.3), Vector3(0.22, 0.1, 0.04), Color(0.5, 0.05, 0.04), 0.012)
	weich(Vector3(0, 0.6, -2.31), Vector3(0.36, 0.12, 0.015), Color(0.86, 0.86, 0.84), 0.005)


func bandrechen() -> void:
	"""Bandrechen am Einachser: schräges Band mit Zinken zwischen zwei Rollen, zwei Räder, Holmen"""
	for s in [-1.0, 1.0]:
		rad(Vector3(s * 0.24, 0.2, -0.25), 0.2, 0.12, CREME, 12)
	rohr(Vector3(-0.2, 0.2, -0.25), Vector3(0.2, 0.2, -0.25), 0.022, STAHL)
	weich(Vector3(0, 0.3, -0.22), Vector3(0.2, 0.2, 0.36), SCHWARZ.lightened(0.06), 0.03)
	weich(Vector3(0, 0.48, -0.2), Vector3(0.28, 0.2, 0.32), Color(0.16, 0.36, 0.6), 0.05)
	weich(Vector3(0, 0.61, -0.2), Vector3(0.24, 0.07, 0.28), SCHWARZ, 0.03)
	dreh(Vector3(0.145, 0.48, -0.2), Vector3.RIGHT, [[0.0, 0.095], [0.05, 0.09], [0.06, 0.07], [0.06, 0.0]], SCHWARZ.lightened(0.05), 18)
	weich(Vector3(0, 0.36, 0.18), Vector3(0.1, 0.1, 0.55), Color(0.16, 0.36, 0.6), 0.02)
	var O := Vector3(0, 0.0, 0.66)
	weich(O + Vector3(0, 0.5, 0), Vector3(2.16, 0.08, 0.1), Color(0.16, 0.36, 0.6), 0.02)
	weich(O + Vector3(0, 0.42, -0.1), Vector3(0.24, 0.2, 0.14), Color(0.16, 0.36, 0.6), 0.03)
	for s in [-1.0, 1.0]:
		dreh(O + Vector3(s * 0.98, 0.42, 0), Vector3.UP, [[-0.07, 0.0], [-0.07, 0.12], [-0.05, 0.13], [0.05, 0.13], [0.07, 0.12], [0.07, 0.0]], STAHL.darkened(0.3), 18)
		zug([O + Vector3(s * 0.98, 0.48, -0.02), O + Vector3(s * 0.98, 0.5, -0.24), O + Vector3(s * 0.98, 0.16, -0.26)], 0.016, SCHWARZ)
		rad(O + Vector3(s * 0.98, 0.1, -0.26), 0.1, 0.06, STAHL)
	var z := 24 if fein else 10
	for z0 in [0.13, -0.13]:                                          # Band vorn und hinten, daran die Zinken
		n.kiste(GLATT, O + Vector3(0, 0.42, z0), Vector3(1.96, 0.07, 0.012), GUMMI.lightened(0.05))
		for i in range(z):
			var x := lerpf(-0.93, 0.93, i / float(z - 1))
			zug([O + Vector3(x, 0.42, z0), O + Vector3(x, 0.14, z0 * 1.08), O + Vector3(x, 0.03, z0 * 1.08 + 0.035)], 0.0055, STAHL.lightened(0.1))
	for s in [-1.0, 1.0]:
		zug([Vector3(s * 0.08, 0.46, -0.36), Vector3(s * 0.2, 0.78, -0.75), Vector3(s * 0.25, 0.98, -1.05), Vector3(s * 0.255, 1.0, -1.16)], 0.015, SCHWARZ)
		dreh(Vector3(s * 0.25, 0.985, -1.07), Vector3(0, 0.12, -1), [[0.0, 0.0], [0.0, 0.021], [0.1, 0.019], [0.13, 0.022], [0.135, 0.0]], GUMMI.lightened(0.04), 12)
	rohr(Vector3(-0.2, 0.78, -0.75), Vector3(0.2, 0.78, -0.75), 0.012, SCHWARZ)


func milchkannen() -> void:
	"""drei Kannen mit Deckel und Griffen, eine kleiner"""
	var A := Color(0.66, 0.68, 0.7)
	for e in [[Vector3(-0.28, 0, 0.02), 1.0, 0.3], [Vector3(0.08, 0, -0.09), 1.0, -0.5], [Vector3(0.38, 0, 0.1), 0.78, 1.1]]:
		var p: Vector3 = e[0]
		var k: float = e[1]
		dreh(p, Vector3.UP, [[0.0, 0.0], [0.0, 0.142 * k], [0.03 * k, 0.15 * k], [0.05 * k, 0.144 * k], [0.32 * k, 0.144 * k], [0.335 * k, 0.15 * k], [0.35 * k, 0.144 * k], [0.4 * k, 0.12 * k], [0.445 * k, 0.085 * k], [0.5 * k, 0.082 * k], [0.51 * k, 0.095 * k], [0.525 * k, 0.095 * k]], A, 26)
		dreh(p + Vector3(0, 0.525 * k, 0), Vector3.UP, [[0.0, 0.102 * k], [0.022 * k, 0.102 * k], [0.03 * k, 0.09 * k], [0.05 * k, 0.03 * k], [0.05 * k, 0.0]], A.lightened(0.07), 22)
		var b := Basis(Vector3.UP, float(e[2]))
		zug([p + b * Vector3(-0.04, 0.57, 0) * k, p + b * Vector3(-0.035, 0.6, 0) * k, p + b * Vector3(0.035, 0.6, 0) * k, p + b * Vector3(0.04, 0.57, 0) * k], 0.007 * k, A.darkened(0.15))
		for s in [-1.0, 1.0]:
			zug([p + b * Vector3(s * 0.08, 0.48, 0) * k, p + b * Vector3(s * 0.15, 0.485, 0) * k, p + b * Vector3(s * 0.168, 0.44, 0) * k, p + b * Vector3(s * 0.15, 0.35, 0) * k, p + b * Vector3(s * 0.138, 0.34, 0) * k], 0.009 * k, A.darkened(0.12))


func zaungeraet() -> void:
	"""Weidezaun-Gerät am Pfosten: Kasten mit kleinem Solarfeld, Isolator, Erdstab"""
	n.kiste(Netz.BALKEN if fein else GLATT, Vector3(0, 0.42, 0), Vector3(0.07, 0.96, 0.07), HOLZ_ALT)
	weich(Vector3(0, 0.64, 0.09), Vector3(0.24, 0.24, 0.11), Color(0.8, 0.36, 0.05), 0.02)
	weich(Vector3(0, 0.64, 0.148), Vector3(0.18, 0.1, 0.012), SCHWARZ, 0.005)
	dreh(Vector3(0.055, 0.56, 0.143), Vector3(0, 0, 1), [[0.0, 0.017], [0.014, 0.015], [0.014, 0.0]], SCHWARZ, 12)
	n.kugel(GLATT, Vector3(-0.06, 0.56, 0.148), Vector3.ONE * 0.008, Color(0.2, 0.9, 0.3), 8, 5)
	var b := Basis(Vector3.RIGHT, -0.6)
	weich(Vector3(0, 0.86, 0.09), Vector3(0.3, 0.018, 0.2), STAHL, 0.006, Basis(Vector3.RIGHT, 0.6))
	n.kiste(GLATT, Vector3(0, 0.868, 0.0955), Vector3(0.275, 0.01, 0.178), Color(0.05, 0.08, 0.2), Basis(Vector3.RIGHT, 0.6))
	for s in [-1.0, 1.0]:
		dreh(Vector3(s * 0.035, 0.45, 0), Vector3.RIGHT * s, [[0.0, 0.012], [0.03, 0.012], [0.032, 0.024], [0.045, 0.024], [0.05, 0.012], [0.07, 0.01], [0.07, 0.0]], SCHWARZ, 12)
	zug([Vector3(-0.07, 0.53, 0.1), Vector3(-0.1, 0.46, 0.06), Vector3(-0.1, 0.45, 0.0)], 0.004, Color(0.75, 0.1, 0.08))
	zug([Vector3(0.07, 0.53, 0.1), Vector3(0.12, 0.3, 0.1), Vector3(0.15, 0.25, 0.06)], 0.004, GRUEN)
	rohr(Vector3(0.15, -0.05, 0.06), Vector3(0.15, 0.27, 0.06), 0.007, STAHL)


func spaltbock() -> void:
	"""Spaltstock mit Axt, darum gespaltene Scheite"""
	stamm(Vector3(0, 0, 0), Vector3(0, 0.46, 0), 0.24)
	var d := Vector3(0.52, 0.42, 0.12).normalized()                   # Stiel
	var k := Vector3(-0.02, 0.5, 0.0)
	zug([k + d * 0.02, k + d * 0.3 + Vector3(0, 0.015, 0), k + d * 0.62, k + d * 0.74 - Vector3(0, 0.02, 0)], 0.015, HOLZ.lightened(0.12))
	var q := d.cross(Vector3(0, 0, 1)).normalized()                   # Klinge: Keil quer zum Stiel, steckt im Holz
	var se := d.cross(q)
	var a := k + d * 0.05
	var P0 := [a - d * 0.035 - q * 0.05, a + d * 0.035 - q * 0.05]
	for s in [-1.0, 1.0]:
		var o: Vector3 = se * 0.018 * s
		var sp := [a + d * 0.07 + q * 0.11, a - d * 0.06 + q * 0.11]
		_vier([P0[0] + o, P0[1] + o, a + d * 0.035 + q * 0.03 + o, a - d * 0.035 + q * 0.03 + o], [se * s, se * s, se * s, se * s], ROT.darkened(0.1))
		_vier([a + d * 0.035 + q * 0.03 + o, a - d * 0.035 + q * 0.03 + o, sp[1], sp[0]], [se * s, se * s, se * s, se * s], STAHL.lightened(0.25))
	_vier([P0[0] + se * 0.018, P0[1] + se * 0.018, P0[1] - se * 0.018, P0[0] - se * 0.018], [-q, -q, -q, -q], STAHL.darkened(0.2))
	for e in [[-0.5, 0.28, 0.4], [-0.62, 0.06, 1.3], [0.42, 0.38, 2.2], [0.55, -0.1, 0.2], [-0.32, 0.5, 2.8], [0.2, 0.52, 1.0], [-0.45, 0.2, 1.9, 0.12]]:
		_scheit(Vector3(e[0], 0.0 if e.size() < 4 else e[3], e[1]), e[2])


func _scheit(p: Vector3, w: float) -> void:
	"""ein Viertel eines Rugels: zwei helle Spaltflächen, aussen Rinde"""
	var b := Basis(Vector3.UP, w)
	var r: float = 0.13 + 0.03 * n.zahl()
	var h := 0.17
	var m := 5 if fein else 3
	var E := func(z: float, k: int) -> Vector3: return p + b * Vector3(cos(PI * 0.5 * k / m) * r, sin(PI * 0.5 * k / m) * r, z)
	var S0: Vector3 = p + b * Vector3(0, 0.004, -h)
	var S1: Vector3 = p + b * Vector3(0, 0.004, h)
	var hell := SCHNITT.lightened(n.zahl() * 0.12)
	for k in range(m):
		var nn: Vector3 = (b * Vector3(cos(PI * 0.5 * (k + 0.5) / m), sin(PI * 0.5 * (k + 0.5) / m), 0)).normalized()
		_vier([E.call(-h, k), E.call(h, k), E.call(h, k + 1), E.call(-h, k + 1)], [nn, nn, nn, nn], RINDE.lightened(0.08))
		for z in [-1.0, 1.0]:
			var nz: Vector3 = b * Vector3(0, 0, z)
			n.dreieck(GLATT, [S0 if z < 0 else S1, E.call(h * z, k), E.call(h * z, k + 1)], [nz, nz, nz], [Vector2.ZERO, Vector2.RIGHT, Vector2.ONE], [hell, hell.darkened(0.12), hell.darkened(0.12)], 0.0)
	for e in [[0, Vector3(0, -1, 0)], [m, Vector3(-1, 0, 0)]]:
		var nf: Vector3 = b * (e[1] as Vector3).normalized()
		_vier([S0, S1, E.call(h, e[0]), E.call(-h, e[0])], [nf, nf, nf, nf], hell)


func motorsaege() -> void:
	"""Motorsäge: oranger Körper, Bügel, Schwert mit Kette nach vorn (+z)"""
	var O := Color(0.82, 0.3, 0.04)
	weich(Vector3(0, 0.12, -0.16), Vector3(0.17, 0.15, 0.24), O, 0.035)
	weich(Vector3(0, 0.055, -0.17), Vector3(0.18, 0.06, 0.26), SCHWARZ.lightened(0.05), 0.02)
	weich(Vector3(0.005, 0.2, -0.17), Vector3(0.13, 0.05, 0.18), CREME, 0.02)
	dreh(Vector3(-0.085, 0.12, -0.15), Vector3.LEFT, [[0.0, 0.066], [0.025, 0.063], [0.032, 0.05], [0.032, 0.0]], SCHWARZ.lightened(0.05), 20)
	weich(Vector3(0.095, 0.1, -0.09), Vector3(0.03, 0.1, 0.14), SCHWARZ.lightened(0.04), 0.012)
	zug([Vector3(-0.1, 0.07, -0.1), Vector3(-0.115, 0.2, -0.11), Vector3(-0.07, 0.27, -0.12), Vector3(0.05, 0.27, -0.12), Vector3(0.09, 0.22, -0.12), Vector3(0.09, 0.14, -0.12)], 0.012, SCHWARZ)
	zug([Vector3(0, 0.05, -0.26), Vector3(0, 0.05, -0.41), Vector3(0, 0.08, -0.44), Vector3(0, 0.15, -0.42), Vector3(0, 0.18, -0.27)], 0.016, SCHWARZ)
	weich(Vector3(0, 0.25, -0.045), Vector3(0.17, 0.1, 0.014), SCHWARZ, 0.006, Basis(Vector3.RIGHT, 0.25))
	weich(Vector3(0.085, 0.1, 0.18), Vector3(0.007, 0.07, 0.46), STAHL.lightened(0.15), 0.003)
	dreh(Vector3(0.0815, 0.1, 0.41), Vector3.RIGHT, [[0.0, 0.0], [0.0, 0.035], [0.007, 0.035], [0.007, 0.0]], STAHL.lightened(0.15), 16)
	var P := []
	for i in range(13):
		P.append(Vector3(0.085, 0.138, -0.05 + 0.46 * i / 12.0))
	for i in range(1, 7):
		P.append(Vector3(0.085, 0.1 + cos(PI * i / 7.0) * 0.038, 0.41 + sin(PI * i / 7.0) * 0.038))
	for i in range(13):
		P.append(Vector3(0.085, 0.062, 0.41 - 0.46 * i / 12.0))
	for i in range(P.size() - 1):
		var m: Vector3 = (P[i] + P[i + 1]) * 0.5
		n.kiste(GLATT, m, Vector3(0.009, 0.007, P[i].distance_to(P[i + 1]) * 0.8), SCHWARZ.lightened(0.1), Basis.looking_at((P[i + 1] - P[i]).normalized(), Vector3.RIGHT) * Basis(Vector3.BACK, PI / 2))


func rueckewagen() -> void:
	"""Rückewagen: Rahmen auf vier grossen Rädern, Rungen, Deichsel nach vorn, darauf ein Stapel Stämme"""
	for s in [-1.0, 1.0]:
		for z in [-0.75, -1.65]:
			rad(Vector3(s * 0.78, 0.42, z), 0.42, 0.34, Color(0.7, 0.68, 0.62), 14)
		weich(Vector3(s * 0.78, 0.5, -1.2), Vector3(0.12, 0.16, 1.0), GRUEN.darkened(0.1), 0.03)
	rohr(Vector3(-0.7, 0.5, -1.2), Vector3(0.7, 0.5, -1.2), 0.06, GRUEN.darkened(0.1))
	weich(Vector3(0, 0.68, -0.4), Vector3(0.22, 0.2, 3.8), GRUEN, 0.03)
	zug([Vector3(0, 0.62, 1.4), Vector3(0, 0.5, 2.1), Vector3(0, 0.46, 2.65)], 0.055, GRUEN)
	dreh(Vector3(0, 0.44, 2.72), Vector3.UP, [[-0.02, 0.035], [-0.02, 0.075], [0.02, 0.075], [0.02, 0.035]], STAHL.darkened(0.2), 16)
	rohr(Vector3(0.16, 0.0, 1.75), Vector3(0.16, 0.72, 1.75), 0.03, STAHL)
	dreh(Vector3(0.16, 0.0, 1.75), Vector3.UP, [[0.0, 0.0], [0.0, 0.1], [0.015, 0.1], [0.02, 0.0]], STAHL.darkened(0.2), 14)
	for z in [0.85, -0.55, -1.95]:
		weich(Vector3(0, 0.8, z), Vector3(1.75, 0.1, 0.12), GRUEN, 0.02)
		for s in [-1.0, 1.0]:
			zug([Vector3(s * 0.84, 0.82, z), Vector3(s * 0.88, 1.75, z)], 0.035, GRUEN)
	for i in range(4):                                                  # Stirngitter
		weich(Vector3(0, 0.95 + i * 0.25, 1.15), Vector3(1.6, 0.05, 0.05), GRUEN, 0.012)
	for x in [-0.78, 0.0, 0.78]:
		weich(Vector3(x, 1.28, 1.15), Vector3(0.05, 0.96, 0.05), GRUEN, 0.012)
	var y := 0.86
	for reihe in [[5, 0.155], [4, 0.155], [3, 0.15]]:
		var a: int = reihe[0]
		var r: float = reihe[1]
		for i in range(a):
			var x := (i - (a - 1) / 2.0) * r * 2.02
			var rr: float = r * (0.86 + 0.14 * n.zahl())
			var v: float = (n.zahl() - 0.5) * 0.35
			stamm(Vector3(x, y + r, -2.55 + v), Vector3(x + (n.zahl() - 0.5) * 0.04, y + r, 1.02 + v * 0.2), rr)
		y += r * 1.76


func leiterwagen() -> void:
	"""kleiner Leiterwagen aus Holz: Speichenräder, Leitern als Seiten, Deichsel nach vorn"""
	var H := HOLZ.lightened(0.05)
	for e in [[0.42, 0.19], [-0.42, 0.21]]:
		var r: float = e[1]
		rohr(Vector3(-0.27, r, e[0]), Vector3(0.27, r, e[0]), 0.018, SCHWARZ.lightened(0.1))
		for s in [-1.0, 1.0]:
			var m := Vector3(s * 0.285, r, e[0])
			dreh(m, Vector3.RIGHT, [[-0.018, r * 0.84], [-0.018, r * 0.97], [0.018, r * 0.97], [0.018, r * 0.84], [-0.018, r * 0.84]], H, 22)
			dreh(m, Vector3.RIGHT, [[-0.019, r * 0.965], [-0.019, r], [0.019, r], [0.019, r * 0.965]], SCHWARZ.lightened(0.12), 22)
			dreh(m, Vector3.RIGHT * s, [[-0.035, 0.0], [-0.035, 0.035], [0.035, 0.032], [0.04, 0.0]], H.darkened(0.15), 12)
			for k in range(8):
				var w := TAU * k / 8.0
				rohr(m + Vector3(0, cos(w), sin(w)) * 0.02, m + Vector3(0, cos(w), sin(w)) * r * 0.88, 0.0095, H)
	brett(Vector3(0, 0.29, 0), Vector3(0.36, 0.025, 1.06), H)
	for z in [0.42, -0.42]:
		weich(Vector3(0, 0.25, z), Vector3(0.44, 0.06, 0.06), H.darkened(0.12), 0.012)
	for s in [-1.0, 1.0]:                                              # Leitern, leicht nach aussen geneigt
		var u := Vector3(s * 0.19, 0.31, 0)
		var o := Vector3(s * 0.3, 0.62, 0)
		for p in [u, o]:
			rohr(p + Vector3(0, 0, -0.56), p + Vector3(0, 0, 0.56), 0.016, H.darkened(0.05))
		for i in range(9):
			var z := lerpf(-0.5, 0.5, i / 8.0)
			rohr(u + Vector3(0, 0, z), o + Vector3(0, 0, z), 0.009, H)
	for z in [0.54, -0.54]:
		for i in range(3):
			brett(Vector3(0, 0.36 + i * 0.095, z), Vector3(0.4 + i * 0.065, 0.075, 0.016), H.lightened(n.zahl() * 0.06))
	zug([Vector3(0, 0.22, 0.45), Vector3(0, 0.28, 0.75), Vector3(0, 0.62, 1.1)], 0.015, H.darkened(0.08))
	rohr(Vector3(-0.11, 0.63, 1.11), Vector3(0.11, 0.63, 1.11), 0.014, H)


func auffahrkeile() -> void:
	"""zwei gelbe Keile mit Stufen, wie sie unter die Wohnmobil-Räder kommen"""
	for s in [-1.0, 1.0]:
		var b := Basis(Vector3.UP, s * 0.08)
		var p := Vector3(s * 0.24, 0, 0)
		var st := [[-0.3, 0.012], [-0.12, 0.045], [-0.1, 0.045], [0.02, 0.08], [0.06, 0.08], [0.16, 0.115], [0.28, 0.115], [0.3, 0.09]]
		for i in range(st.size() - 1):
			var z0: float = st[i][0]
			var z1: float = st[i + 1][0]
			var h0: float = st[i][1]
			var h1: float = st[i + 1][1]
			var nn := b * Vector3(0, z1 - z0, h0 - h1).normalized()
			_vier([p + b * Vector3(-0.1, h0, z0), p + b * Vector3(0.1, h0, z0), p + b * Vector3(0.1, h1, z1), p + b * Vector3(-0.1, h1, z1)], [nn, nn, nn, nn], GELB if i % 2 == 0 else GELB.darkened(0.08))
			for q in [-0.1, 0.1]:
				var ns := b * Vector3(signf(q), 0, 0)
				_vier([p + b * Vector3(q, 0, z0), p + b * Vector3(q, 0, z1), p + b * Vector3(q, h1, z1), p + b * Vector3(q, h0, z0)], [ns, ns, ns, ns], GELB.darkened(0.12))
		var ne := b * Vector3(0, 0, 1)
		_vier([p + b * Vector3(-0.1, 0, 0.3), p + b * Vector3(0.1, 0, 0.3), p + b * Vector3(0.1, 0.09, 0.3), p + b * Vector3(-0.1, 0.09, 0.3)], [ne, ne, ne, ne], GELB.darkened(0.1))
		for i in range(7 if fein else 0):                                 # Rippen gegen Rutschen
			var z := -0.27 + i * 0.024
			n.kiste(GLATT, p + b * Vector3(0, 0.02 + i * 0.0045, z), Vector3(0.17, 0.006, 0.007), GELB.lightened(0.1), b)


func kanister() -> void:
	"""zwei Wasserkanister, einer mit Hahn"""
	for e in [[Vector3(-0.12, 0, 0), 0.15, Color(0.55, 0.72, 0.82), 1.0], [Vector3(0.15, 0, 0.05), -0.5, Color(0.86, 0.87, 0.86), 0.8]]:
		var p: Vector3 = e[0]
		var b := Basis(Vector3.UP, float(e[1]))
		var c: Color = e[2]
		var k: float = e[3]
		weich(p + Vector3(0, 0.16 * k, 0), Vector3(0.18, 0.32, 0.26) * k, c, 0.035 * k, b)
		for y in [0.09, 0.16, 0.23]:
			weich(p + Vector3(0, y * k, 0), Vector3(0.183, 0.016, 0.263) * k, c.darkened(0.06), 0.009 * k, b)
		zug([p + b * Vector3(0, 0.31, -0.09) * k, p + b * Vector3(0, 0.375, -0.07) * k, p + b * Vector3(0, 0.375, 0.03) * k, p + b * Vector3(0, 0.31, 0.05) * k], 0.014 * k, c.darkened(0.04))
		dreh(p + b * Vector3(0, 0.31, 0.095) * k, Vector3.UP, [[0.0, 0.028 * k], [0.035 * k, 0.026 * k], [0.035 * k, 0.034 * k], [0.06 * k, 0.034 * k], [0.064 * k, 0.03 * k], [0.064 * k, 0.0]], Color(0.1, 0.25, 0.6), 16)
		if k == 1.0:
			var h := p + b * Vector3(0, 0.05, 0.13)
			dreh(h, b * Vector3(0, 0, 1), [[0.0, 0.02], [0.02, 0.018], [0.05, 0.012], [0.055, 0.0]], Color(0.1, 0.25, 0.6), 12)
			rohr(h + b * Vector3(0, 0, 0.045), h + b * Vector3(0, -0.035, 0.05), 0.009, Color(0.1, 0.25, 0.6))
			weich(h + b * Vector3(0, 0.022, 0.035), Vector3(0.035, 0.012, 0.012), ROT, 0.004, b)


func motorroller() -> void:
	"""Roller im alten Stil: Beinschild, Trittbrett, runde Backen, Sitzbank"""
	var F := Color(0.42, 0.66, 0.58)
	for z in [0.62, -0.55]:
		rad(Vector3(0, 0.215, z), 0.215, 0.1, CREME)
	# Heck: zwei runde Backen, Sitz
	n.kugel(GLATT, Vector3(0, 0.45, -0.5), Vector3(0.14, 0.24, 0.42), F, 22 if fein else 10, 14 if fein else 6)
	for s in [-1.0, 1.0]:
		n.kugel(GLATT, Vector3(s * 0.125, 0.4, -0.48), Vector3(0.095, 0.175, 0.3), F, 20 if fein else 9, 12 if fein else 5)
		if fein:
			for i in range(4):
				n.kiste(GLATT, Vector3(s * 0.222, 0.41 + i * 0.022, -0.42), Vector3(0.006, 0.007, 0.13), F.darkened(0.5))
	weich(Vector3(0, 0.53, -0.36), Vector3(0.2, 0.24, 0.34), F, 0.06)
	weich(Vector3(0, 0.735, -0.43), Vector3(0.25, 0.1, 0.62), Color(0.24, 0.13, 0.08), 0.045)
	weich(Vector3(0, 0.75, -0.18), Vector3(0.2, 0.06, 0.14), Color(0.24, 0.13, 0.08), 0.028)
	# Trittbrett und Beinschild (gewölbt)
	weich(Vector3(0, 0.25, 0.03), Vector3(0.36, 0.05, 0.58), F.darkened(0.04), 0.02)
	for x in [-0.1, -0.03, 0.04, 0.11]:
		weich(Vector3(x, 0.279, 0.02), Vector3(0.022, 0.01, 0.5), GUMMI.lightened(0.04), 0.004)
	var m := 8 if fein else 4
	var sch := func(i: int, y: float) -> Vector3:
		var u := -1.0 + 2.0 * i / m
		var t := (y - 0.25) / 0.62
		return Vector3(u * lerpf(0.2, 0.23, sin(t * PI)) * (1.0 - 0.25 * pow(t, 4.0)), y, 0.31 + t * 0.12 + 0.05 * (1.0 - u * u) + (0.03 if t < 0.05 else 0.0))
	for i in range(m):
		for k in range(m):
			var y0 := 0.25 + 0.62 * k / m
			var y1 := 0.25 + 0.62 * (k + 1) / m
			var P := [sch.call(i, y0), sch.call(i + 1, y0), sch.call(i + 1, y1), sch.call(i, y1)]
			var N := []
			for ii in [i, i + 1, i + 1, i]:
				N.append(Vector3((-1.0 + 2.0 * ii / m) * 0.45, -0.15, 1.0).normalized())
			_vier(P, N, F)
			_vier(P.map(func(v): return v - Vector3(0, 0, 0.012)), N.map(func(v): return -v), F.darkened(0.06))
	var ra := []
	for k in range(m + 1):
		ra.append(sch.call(0, 0.25 + 0.62 * k / m))
	for i in range(1, m + 1):
		ra.append(sch.call(i, 0.87))
	for k in range(1, m + 1):
		ra.append(sch.call(m, 0.87 - 0.62 * k / m))
	zug(ra, 0.009, STAHL.lightened(0.2))
	# Lenkung, Kotflügel, Lampe
	rohr(Vector3(0, 0.22, 0.6), Vector3(0, 0.95, 0.42), 0.026, F)
	var kf := []
	for i in range(9):
		var w := deg_to_rad(-65.0 + 150.0 * i / 8.0)
		kf.append([w, 0.25])
	for i in range(8):
		for s in [-1.0, 1.0]:
			var A := func(w: float, x: float, r: float) -> Vector3: return Vector3(x, 0.215 + cos(w) * r, 0.62 + sin(w) * r)
			var w0: float = kf[i][0]
			var w1: float = kf[i + 1][0]
			var n0 := Vector3(s * 0.25, cos(w0), sin(w0)).normalized()
			var n1 := Vector3(s * 0.25, cos(w1), sin(w1)).normalized()
			_vier([A.call(w0, 0.0, 0.262), A.call(w1, 0.0, 0.262), A.call(w1, s * 0.07, 0.245), A.call(w0, s * 0.07, 0.245)], [Vector3(0, n0.y, n0.z), Vector3(0, n1.y, n1.z), n1, n0], F)
			var nx := Vector3(s, 0, 0)
			_vier([A.call(w0, s * 0.07, 0.245), A.call(w1, s * 0.07, 0.245), A.call(w1, s * 0.074, 0.17), A.call(w0, s * 0.074, 0.17)], [n0, n1, nx, nx], F)
	n.kugel(GLATT, Vector3(0, 0.98, 0.42), Vector3(0.085, 0.075, 0.12), F, 16, 10)
	dreh(Vector3(0, 0.985, 0.5), Vector3(0, -0.05, 1), [[0.0, 0.07], [0.035, 0.07], [0.04, 0.062], [0.05, 0.0]], [STAHL.lightened(0.2), STAHL.lightened(0.2), Color(0.94, 0.93, 0.86)], 18)
	for s in [-1.0, 1.0]:
		zug([Vector3(s * 0.05, 0.99, 0.41), Vector3(s * 0.2, 1.0, 0.37), Vector3(s * 0.32, 0.99, 0.33)], 0.013, STAHL.lightened(0.1))
		dreh(Vector3(s * 0.22, 1.0, 0.364), Vector3(s, -0.08, -0.33), [[0.0, 0.0], [0.0, 0.02], [0.11, 0.019], [0.13, 0.023], [0.135, 0.0]], GUMMI.lightened(0.04), 12)
		zug([Vector3(s * 0.12, 1.0, 0.4), Vector3(s * 0.2, 1.14, 0.36)], 0.006, STAHL)
		dreh(Vector3(s * 0.21, 1.17, 0.355), Vector3(0, 0, 1), [[-0.01, 0.0], [-0.01, 0.045], [0.006, 0.045], [0.012, 0.0]], [STAHL.lightened(0.25), STAHL, STAHL], 14)
		n.kugel(GLATT, Vector3(s * 0.075, 0.45, -0.855), Vector3(0.022, 0.018, 0.016), Color(0.85, 0.4, 0.05), 8, 5)
	n.kugel(GLATT, Vector3(0, 0.55, -0.895), Vector3(0.045, 0.03, 0.02), Color(0.55, 0.04, 0.03), 10, 6)
	zug([Vector3(0.12, 0.17, -0.35), Vector3(0.15, 0.15, -0.6), Vector3(0.15, 0.16, -0.86)], 0.026, STAHL)
	rohr(Vector3(-0.08, 0.26, -0.1), Vector3(-0.2, 0.0, -0.13), 0.009, STAHL.darkened(0.2))


func schneefraese() -> void:
	"""Schneefräse: Trommel mit Schnecke vorn, Auswurf, Motor, zwei Räder, Holmen"""
	for s in [-1.0, 1.0]:
		rad(Vector3(s * 0.25, 0.19, -0.18), 0.19, 0.12, CREME, 13)
	rohr(Vector3(-0.2, 0.19, -0.18), Vector3(0.2, 0.19, -0.18), 0.02, STAHL)
	weich(Vector3(0, 0.27, -0.1), Vector3(0.26, 0.2, 0.5), ROT.darkened(0.12), 0.03)
	weich(Vector3(0, 0.45, -0.14), Vector3(0.3, 0.18, 0.34), SCHWARZ.lightened(0.05), 0.04)
	weich(Vector3(0, 0.57, -0.14), Vector3(0.24, 0.08, 0.26), STAHL.darkened(0.2), 0.03)
	dreh(Vector3(0, 0.46, -0.31), Vector3(0, 0, -1), [[0.0, 0.085], [0.05, 0.08], [0.06, 0.06], [0.06, 0.0]], SCHWARZ, 18)
	dreh(Vector3(0.13, 0.5, 0.03), Vector3(0, 0, 1), [[0.0, 0.0], [0.0, 0.04], [0.1, 0.04], [0.11, 0.0]], STAHL.darkened(0.35), 14)
	# Räumkasten: Seiten, Rückwand gewölbt, oben offen nach vorn
	var B := 0.35
	for s in [-1.0, 1.0]:
		weich(Vector3(s * B, 0.24, 0.42), Vector3(0.02, 0.44, 0.34), ROT, 0.008)
		weich(Vector3(s * (B + 0.02), 0.03, 0.36), Vector3(0.03, 0.05, 0.2), STAHL.darkened(0.2), 0.01)
	var m := 7
	for i in range(m):
		var w0 := deg_to_rad(200.0 - 200.0 * i / m)
		var w1 := deg_to_rad(200.0 - 200.0 * (i + 1) / m)
		var A := func(w: float, x: float) -> Vector3: return Vector3(x, 0.235 + cos(w) * 0.215 * -1.0, 0.44 - sin(w) * 0.2)
		var n0 := Vector3(0, -cos(w0), -sin(w0))
		var n1 := Vector3(0, -cos(w1), -sin(w1))
		_vier([A.call(w0, -B), A.call(w0, B), A.call(w1, B), A.call(w1, -B)], [n0, n0, n1, n1], ROT)
		var i0 := [A.call(w0, -B), A.call(w0, B), A.call(w1, B), A.call(w1, -B)].map(func(v): return v + Vector3(0, (0.235 - v.y) * 0.05, (0.44 - v.z) * 0.06))
		_vier(i0, [-n0, -n0, -n1, -n1], ROT.darkened(0.35))
	rohr(Vector3(-B, 0.2, 0.46), Vector3(B, 0.2, 0.46), 0.02, STAHL.darkened(0.2))
	for s in [-1.0, 1.0]:                                             # Schnecke, links und rechts gegenläufig
		var z := 26 if fein else 10
		for i in range(z):
			var a := float(i) / z
			var b := float(i + 1) / z
			var S := func(q: float, r: float) -> Vector3: return Vector3(s * (0.03 + 0.31 * q), 0.2 + cos(q * TAU * 1.6) * r, 0.46 + sin(q * TAU * 1.6) * r)
			var P := [S.call(a, 0.02), S.call(b, 0.02), S.call(b, 0.155), S.call(a, 0.155)]
			var nn := Vector3(s, 0, 0)
			_vier(P, [nn, nn, nn, nn], STAHL)
			_vier(P.map(func(v): return v - Vector3(s * 0.006, 0, 0)), [-nn, -nn, -nn, -nn], STAHL.darkened(0.15))
	# Auswurf
	dreh(Vector3(0, 0.42, 0.3), Vector3.UP, [[0.0, 0.085], [0.06, 0.085], [0.06, 0.07], [0.3, 0.06]], ROT, 18)
	var ka := [Vector3(0, 0.7, 0.3), Vector3(0.0, 0.84, 0.31), Vector3(0.0, 0.93, 0.37), Vector3(0.0, 0.95, 0.46)]
	for i in range(3):
		var d: Vector3 = (ka[i + 1] - ka[i]).normalized()
		var o := Vector3.RIGHT.cross(d).normalized()
		if o.z > 0.0:
			o = -o
		weich((ka[i] + ka[i + 1]) * 0.5 + o * 0.05, Vector3(0.13, 0.012, ka[i].distance_to(ka[i + 1]) + 0.02), ROT, 0.005, Basis(Vector3.RIGHT, d.cross(o).normalized() * -1.0 if false else o, d) if Vector3.RIGHT.cross(o).dot(d) > 0.0 else Basis(-Vector3.RIGHT, o, d))
		for s in [-1.0, 1.0]:
			weich((ka[i] + ka[i + 1]) * 0.5 + Vector3(s * 0.06, 0, 0) + o * 0.01, Vector3(0.01, 0.09, ka[i].distance_to(ka[i + 1]) + 0.02), ROT.darkened(0.08), 0.004, Basis(Vector3.RIGHT, o, d) if Vector3.RIGHT.cross(o).dot(d) > 0.0 else Basis(-Vector3.RIGHT, o, d))
	for s in [-1.0, 1.0]:
		zug([Vector3(s * 0.13, 0.32, -0.32), Vector3(s * 0.24, 0.72, -0.62), Vector3(s * 0.27, 0.94, -0.78), Vector3(s * 0.27, 0.97, -0.92)], 0.015, SCHWARZ)
		dreh(Vector3(s * 0.27, 0.955, -0.83), Vector3(0, 0.14, -1), [[0.0, 0.0], [0.0, 0.021], [0.1, 0.019], [0.13, 0.022], [0.135, 0.0]], GUMMI.lightened(0.04), 12)
		zug([Vector3(s * 0.265, 0.99, -0.76), Vector3(s * 0.265, 1.02, -0.93)], 0.007, STAHL)
	weich(Vector3(0, 0.84, -0.7), Vector3(0.5, 0.1, 0.05), SCHWARZ.lightened(0.05), 0.02, Basis(Vector3.RIGHT, -0.5))
	for x in [-0.1, 0.06]:
		zug([Vector3(x, 0.86, -0.69), Vector3(x, 0.96, -0.66)], 0.006, STAHL)
		n.kugel(GLATT, Vector3(x, 0.97, -0.657), Vector3.ONE * 0.016, ROT, 8, 5)


func schneeschaufeln() -> void:
	"""zwei Schneeschaufeln, an eine Wand hinter ihnen (-z) gelehnt"""
	for e in [[-0.25, Color(0.1, 0.22, 0.5), 0.5, 1.42], [0.24, STAHL.lightened(0.12), 0.42, 1.34]]:
		var x: float = e[0]
		var c: Color = e[1]
		var br: float = e[2]
		var o := Vector3(x + 0.03, e[3], -0.17)                       # Griff oben an der Wand
		var u := Vector3(x, 0.36, 0.09)
		rohr(u, o, 0.0145, HOLZ.lightened(0.1))
		var d := (o - u).normalized()
		rohr(o - Vector3.RIGHT * 0.055, o + Vector3.RIGHT * 0.055, 0.014, SCHWARZ)
		zug([o - Vector3.RIGHT * 0.055, o - d * 0.09, o + Vector3.RIGHT * 0.055], 0.008, SCHWARZ)
		var vor := Vector3.RIGHT.cross(d).normalized()
		if vor.z < 0.0:
			vor = -vor
		var m := 6
		var p0 := u + d * 0.05
		var B := func(i: int, k: int) -> Vector3:
			var t := k / 4.0
			var q := -1.0 + 2.0 * i / m
			return p0 - d * 0.41 * t + Vector3.RIGHT * q * br * 0.5 + vor * (0.05 * q * q + 0.035 * (1.0 - t) * (1.0 - t) + 0.02 * t)
		for i in range(m):
			for k in range(4):
				var P := [B.call(i, k), B.call(i + 1, k), B.call(i + 1, k + 1), B.call(i, k + 1)]
				var N := []
				for ii in [i, i + 1, i + 1, i]:
					N.append((vor - Vector3.RIGHT * (-1.0 + 2.0 * ii / m) * 0.4).normalized())
				_vier(P, N, c if k < 3 or c.b > c.r + 0.2 else c.darkened(0.05))
				_vier(P.map(func(v): return v - vor * 0.006), N.map(func(v): return -v), c.darkened(0.2))
		if fein:
			for q in [-0.6, -0.2, 0.2, 0.6]:
				rohr(p0 - d * 0.05 + Vector3.RIGHT * q * br * 0.5 + vor * (0.05 * q * q + 0.026), p0 - d * 0.36 + Vector3.RIGHT * q * br * 0.5 + vor * (0.05 * q * q + 0.022), 0.005, c.lightened(0.06))
			rohr(B.call(0, 4), B.call(m, 4), 0.003, STAHL)


func schlitten() -> void:
	"""Holzschlitten: zwei gebogene Kufen mit Eisen, Latten, Böcke, Seil"""
	var H := HOLZ.lightened(0.12)
	for s in [-1.0, 1.0]:
		var P := [Vector3(s * 0.17, 0.022, -0.5), Vector3(s * 0.17, 0.018, 0.22), Vector3(s * 0.17, 0.045, 0.36), Vector3(s * 0.165, 0.11, 0.47), Vector3(s * 0.16, 0.2, 0.52), Vector3(s * 0.155, 0.26, 0.47), Vector3(s * 0.15, 0.265, 0.36)]
		zug(P, 0.0135, H)
		if fein:
			zug(P.slice(0, 5).map(func(v): return v + (Vector3(0, -0.012, 0) if v.z < 0.3 else Vector3(0, -0.009, 0.009))), 0.0065, STAHL)
		for z in [-0.36, 0.14]:
			zug([Vector3(s * 0.17, 0.02, z), Vector3(s * 0.145, 0.235, z)], 0.0125, H.darkened(0.06))
		weich(Vector3(s * 0.14, 0.245, -0.06), Vector3(0.026, 0.026, 0.92), H.darkened(0.04), 0.006)
	for z in [-0.36, 0.14]:
		weich(Vector3(0, 0.225, z), Vector3(0.31, 0.028, 0.032), H.darkened(0.06), 0.006)
	for i in range(6):
		weich(Vector3(-0.1375 + i * 0.055, 0.267, -0.08), Vector3(0.036, 0.014, 0.94), H.lightened(n.zahl() * 0.08), 0.004)
	rohr(Vector3(-0.16, 0.235, 0.5), Vector3(0.16, 0.235, 0.5), 0.0125, H.darkened(0.05))
	zug([Vector3(-0.12, 0.235, 0.51), Vector3(-0.09, 0.1, 0.62), Vector3(0.0, 0.012, 0.74), Vector3(0.1, 0.012, 0.66), Vector3(0.12, 0.235, 0.51)], 0.005, Color(0.62, 0.1, 0.08))
