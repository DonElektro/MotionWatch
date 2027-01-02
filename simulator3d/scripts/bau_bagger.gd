extends RefCounted
## Baustelle (Nr. haeuser-3, Punkt 6): Raupenbagger. Masse wie scenes.gd _baustelle: Raupen 3 × 4 m, 0,8 m hoch, Aufbau bis 2,4 m, Ausleger
## rechts der Mitte bis 4,6 m nach vorn und 3,9 m hoch. vorn = +z. Die Schaufel bleibt über 1,9 m: dort geht man heute unter dem
## Ausleger durch, das Hindernis (3,2 × 4,2 m) endet vorher. Erfundene Form, keine Marke. Gebaut mit auto_netz.gd.

const Netz = preload("res://scripts/bau_netz.gd")
const Auto = preload("res://scripts/auto_netz.gd")
const Pkw = preload("res://scripts/auto_pkw.gd")
const DUNKEL := Color(0.13, 0.13, 0.14)
const GRAU := Color(0.28, 0.29, 0.30)
const STAHL := Color(0.62, 0.62, 0.64)
const AX := 0.52                                    # Mitte des Auslegers
const ZY := Basis(Vector3(0, 0, 1), Vector3(0, 1, 0), Vector3(-1, 0, 0))      # Umriss in (z, y), Dicke quer


static func bauen(stufe := 2, lack := Netz.LACK) -> Netz:
	var b := Netz.new(stufe)
	_raupen(b.a)
	_aufbau(b.a, lack)
	_kabine(b.a, lack)
	_ausleger(b.a, lack)
	return b


static func _raupen(a: Auto) -> void:
	var r := 0.37
	var zl := 2.0 - r - 0.03
	for s: float in [-1.0, 1.0]:
		var x := 1.18 * s
		var um := 4.0 * zl + TAU * r
		var n := a.seg(46, 44, 18)
		var ringe := []
		for i in range(n + 1):                            # das Band, darauf die Platten
			var p := _bahn(um * i / n, zl, r - 0.02 if a.stufe > 0 else r + 0.005)
			ringe.append([Vector3(x, 0.40 + p[0].y, p[0].x), 0.28, 0.022, 6.0, Basis(Vector3.RIGHT, Vector3(0, p[1].y, p[1].x), Vector3.RIGHT.cross(Vector3(0, p[1].y, p[1].x)))])
		a.schlauch("gummi", ringe, 8 if a.stufe > 0 else 4, DUNKEL, false)
		if a.stufe > 0:
			for i in range(n):
				var p := _bahn(um * (i + 0.5) / n, zl, r + 0.005)
				var b := Basis(Vector3.RIGHT, Vector3(0, p[1].y, p[1].x), Vector3.RIGHT.cross(Vector3(0, p[1].y, p[1].x)))
				a.kiste("matt", Vector3(x, 0.40 + p[0].y, p[0].x), Vector3(0.62, 0.025, um / n * 0.86), GRAU, b)
				if a.stufe > 1:
					a.kiste("matt", Vector3(x, 0.40 + p[0].y, p[0].x) + b.y * 0.018, Vector3(0.62, 0.022, 0.03), DUNKEL, b)
		a.polster("matt", Vector3(x, 0.42, 0), Vector3(0.40, 0.34, 2.9), 0.05, GRAU)
		for e in [[-zl, 0.27], [zl, 0.29]]:                # Antriebsrad hinten, Leitrad vorn
			a.dreh("matt", [[-0.2, 0.0], [-0.2, e[1]], [-0.2, e[1]], [0.2, e[1]], [0.2, e[1]], [0.2, 0.16], [0.24, 0.13], [0.24, 0.0]], a.seg(22, 14, 8), Transform3D(Basis(Vector3.UP, 0.0 if s > 0.0 else PI), Vector3(x, 0.40, e[0])), GRAU)
		if a.stufe > 0:
			for i in range(6):                             # Laufrollen unten, Stützrollen oben
				a.dreh("matt", [[-0.22, 0.0], [-0.22, 0.10], [0.22, 0.10], [0.22, 0.10], [0.22, 0.0]], a.seg(14, 9, 6), Transform3D(Basis(Vector3.UP, 0.0 if s > 0.0 else PI), Vector3(x, 0.155, -1.2 + 0.48 * i)), DUNKEL)
			a.polster("lack", Vector3(x + 0.19 * s, 0.47, 0), Vector3(0.05, 0.16, 2.3), 0.02, Netz.LACK * Color(0.8, 0, 0.8))
	a.polster("matt", Vector3(0, 0.45, 0), Vector3(1.9, 0.28, 1.5), 0.06, GRAU)
	a.dreh("matt", [[0.55, 0.0], [0.55, 0.72], [0.55, 0.72], [0.84, 0.72], [0.84, 0.72], [0.84, 0.0]], a.seg(30, 20, 12), Netz.hoch(Vector3.ZERO), DUNKEL)


static func _bahn(s: float, zl: float, r: float) -> Array:
	"""Weg s auf der Raupe -> [Ort (z, y), Richtung nach aussen (z, y)]; oben hängt das Band leicht durch"""
	if s < 2.0 * zl:                                         # oben, nach vorn
		return [Vector2(-zl + s, r - 0.025 * sin(PI * s / (2.0 * zl))), Vector2(0, 1)]
	s -= 2.0 * zl
	if s < PI * 0.37:
		var w := PI / 2.0 - s / 0.37
		return [Vector2(zl + cos(w) * r, sin(w) * r), Vector2(cos(w), sin(w))]
	s -= PI * 0.37
	if s < 2.0 * zl:
		return [Vector2(zl - s, -r), Vector2(0, -1)]
	s -= 2.0 * zl
	var w2 := -PI / 2.0 - s / 0.37
	return [Vector2(-zl + cos(w2) * r, sin(w2) * r), Vector2(cos(w2), sin(w2))]


static func _flach(y: float) -> Transform3D:
	"""Umriss in (x, z), Dicke nach oben"""
	return Transform3D(Basis(Vector3.RIGHT, Vector3(0, 0, 1), Vector3(0, -1, 0)), Vector3(0, y, 0))


static func _bogen_heck(breit: float, z_vorn: float, z_hinten: float, r: float, n: int) -> PackedVector2Array:
	"""Grundriss: vorn gerade, hinten rund (schwenkt knapp über die Raupen)"""
	var u := PackedVector2Array([Vector2(breit, z_vorn), Vector2(-breit, z_vorn)])
	for i in range(n + 1):
		var w := lerpf(PI, TAU, float(i) / n)
		var c := Vector2(cos(w), sin(w))
		u.append(Vector2(signf(c.x) * pow(absf(c.x), 0.45) * breit, z_hinten + r + signf(c.y) * pow(absf(c.y), 0.9) * r))
	return u


static func _aufbau(a: Auto, lack: Color) -> void:
	a.platte("matt", _bogen_heck(1.27, 1.22, -1.3, 0.55, a.seg(16, 10, 6)), 0.16, _flach(0.92), DUNKEL, 0.02 if a.stufe > 0 else 0.0)
	# Gegengewicht hinten, darüber die Motorhaube
	a.platte("lack", _bogen_heck(1.29, -0.72, -1.3, 0.50, a.seg(18, 12, 6)), 0.78, _flach(1.39), DUNKEL if lack != Netz.LACK else Color(0.22, 0.22, 0.23), 0.05 if a.stufe > 0 else 0.0)
	a.polster("lack", Vector3(0, 1.38, -0.38), Vector3(2.52, 0.76, 0.72), 0.06, lack)
	a.platte("lack", _bogen_heck(1.20, -0.06, -1.14, 0.40, a.seg(16, 10, 6)), 0.16, _flach(1.84), lack, 0.05 if a.stufe > 0 else 0.0)
	a.polster("lack", Vector3(1.03, 1.28, 0.55), Vector3(0.46, 0.60, 1.25), 0.06, lack)                       # Tank und Staukasten rechts
	a.polster("lack", Vector3(AX, 1.10, 0.62), Vector3(0.52, 0.24, 1.15), 0.04, lack * Color(0.9, 0, 0.9))           # Lager des Auslegers
	a.dreh("matt", [[1.88, 0.0], [1.88, 0.062], [2.12, 0.062], [2.16, 0.05], [2.34, 0.05], [2.36, 0.0]], a.seg(16, 10, 6), Netz.hoch(Vector3(0.95, 0, -0.75)), DUNKEL)      # Auspuff
	if a.stufe == 0:
		return
	for s: float in [-1.0, 1.0]:                             # Lüftungsgitter
		a.polster("matt", Vector3(1.262 * s, 1.42, -0.38), Vector3(0.02, 0.44, 0.50), 0.008, DUNKEL)
		for i in range(6):
			a.polster("matt", Vector3(1.272 * s, 1.25 + 0.07 * i, -0.38), Vector3(0.016, 0.018, 0.46), 0.006, GRAU, Basis(Vector3.BACK, 0.5 * s))
	for i in range(5):                                     # Warnstreifen am Heck
		a.platte("matt", PackedVector2Array([Vector2(-0.07, -0.10), Vector2(0.03, -0.10), Vector2(0.09, 0.10), Vector2(-0.01, 0.10)]), 0.012, Transform3D(Basis(), Vector3(-0.5 + 0.25 * i, 1.38, -1.302)), Color(0.95, 0.72, 0.08))
	for e in [[1.10, 0.95, 0.06], [1.10, 0.95, 1.12]]:          # Handlauf und Tritte rechts
		a.rohr("matt", [Vector3(e[0], 1.57, e[2]), Vector3(e[0], 1.95, e[2])], 0.016, DUNKEL, 7, 1)
	a.rohr("matt", [Vector3(1.10, 1.95, 0.06), Vector3(1.10, 1.95, 1.12)], 0.016, DUNKEL, 7, 1)
	a.polster("matt", Vector3(1.03, 1.60, 0.35), Vector3(0.16, 0.06, 0.16), 0.02, DUNKEL)                       # Tankdeckel
	a.polster("matt", Vector3(1.03, 1.12, 1.19), Vector3(0.36, 0.03, 0.10), 0.01, GRAU)
	for x: float in [0.80, 1.24]:                                # Arbeitslampe und Spiegel
		a.polster("matt", Vector3(x, 1.50, 1.18), Vector3(0.14, 0.10, 0.06), 0.02, DUNKEL)
		a.polster("glanz", Vector3(x, 1.50, 1.213), Vector3(0.115, 0.075, 0.012), 0.005, Color(0.82, 0.85, 0.87))


static func _kabine(a: Auto, lack: Color) -> void:
	"""links vorn, mit grossen Scheiben, Sitz und Hebeln"""
	var x0 := -1.27
	var x1 := 0.16
	var vu := [Vector3(x0, 1.0, 1.24), Vector3(x1, 1.0, 1.24)]
	var vk := [Vector3(x0, 1.52, 1.27), Vector3(x1, 1.52, 1.27)]
	var vo := [Vector3(x0 + 0.05, 2.33, 1.0), Vector3(x1 - 0.05, 2.33, 1.0)]
	var hu := [Vector3(x0, 1.0, -0.02), Vector3(x1, 1.0, -0.02)]
	var ho := [Vector3(x0 + 0.05, 2.33, 0.03), Vector3(x1 - 0.05, 2.33, 0.03)]
	var mu := [Vector3(x0, 1.0, 0.42), Vector3(x1, 1.0, 0.42)]
	var mo := [Vector3(x0 + 0.05, 2.33, 0.42), Vector3(x1 - 0.05, 2.33, 0.42)]
	var n := a.seg(9, 7, 4)
	a.polster("matt", Vector3((x0 + x1) / 2.0, 1.0, 0.61), Vector3(x1 - x0 + 0.02, 0.10, 1.28), 0.03, DUNKEL)
	a.polster("lack", Vector3((x0 + x1) / 2.0, 2.355, 0.50), Vector3(x1 - x0 + 0.02, 0.10, 1.20), 0.045, lack, Basis(), 0.01)
	for i in range(2):
		var s := -1.0 if i == 0 else 1.0
		for w in [[vu[i], vk[i], vo[i]], [mu[i], (mu[i] as Vector3).lerp(mo[i], 0.5), mo[i]], [hu[i], (hu[i] as Vector3).lerp(ho[i], 0.5), ho[i]]]:
			a.rohr("lack", w, 0.034, DUNKEL, n, 2)
		a.rohr("lack", [vo[i], ho[i]], 0.034, DUNKEL, n, 1)
		var bx: float = x0 if i == 0 else x1
		a.polster("lack", Vector3(bx, 1.26, 0.20), Vector3(0.05, 0.46, 0.42), 0.02, lack)
		a.polster("lack", Vector3(bx, 1.20, 0.82), Vector3(0.05, 0.34, 0.78), 0.02, lack)
		_scheibe(a, Vector3(bx, 1.37, 0.42), Vector3(bx, 1.37, 1.25), vo[i], mo[i], Vector3(s, 0, 0))
		_scheibe(a, Vector3(bx, 1.49, -0.01), Vector3(bx, 1.49, 0.42), mo[i], ho[i], Vector3(s, 0, 0))
		if a.stufe > 0 and i == 0:                            # Türgriff, Haltestange, Tritt
			a.polster("matt", Vector3(bx - 0.035, 1.42, 0.50), Vector3(0.025, 0.035, 0.13), 0.01, DUNKEL)
			a.rohr("matt", [Vector3(bx, 1.35, 1.27), Vector3(bx - 0.05, 1.42, 1.30), Vector3(bx - 0.03, 2.0, 1.15), Vector3(bx + 0.03, 2.05, 1.10)], 0.014, DUNKEL, 7, 2)
	_scheibe(a, vu[0], vu[1], vk[1], vk[0], Vector3(0, 0, 1))
	_scheibe(a, vk[0], vk[1], vo[1], vo[0], Vector3(0, 0.3, 1).normalized())
	_scheibe(a, Vector3(x0, 1.76, 0.01), Vector3(x1, 1.76, 0.01), ho[1], ho[0], Vector3(0, 0, -1))
	a.kiste("lack", Vector3((x0 + x1) / 2.0, 1.38, 0.0), Vector3(x1 - x0, 0.78, 0.05), DUNKEL)
	for q in [[vk[0], vk[1]], [vo[0], vo[1]], [vu[0], vu[1]]]:
		a.rohr("lack", q, 0.026, DUNKEL, n, 1)
	if a.stufe == 0:
		return
	# innen: auto_pkw.gd baut den Sitz nach -z, hier umgedreht
	var sitz := Auto.new(a.stufe)
	Pkw.sitz(sitz, Vector3.ZERO, 0.5, Color(0.20, 0.20, 0.22), Color(0.34, 0.34, 0.36), 0.52, 0.14)
	a.dazu(sitz, Transform3D(Basis(Vector3.UP, PI), Vector3(-0.56, 1.44, 0.50)))
	a.polster("innen", Vector3(-0.56, 1.20, 0.46), Vector3(0.36, 0.32, 0.40), 0.05, DUNKEL)
	for s: float in [-1.0, 1.0]:
		a.polster("innen", Vector3(-0.56 + 0.36 * s, 1.46, 0.58), Vector3(0.15, 0.22, 0.52), 0.045, GRAU)
		a.rohr("matt", [Vector3(-0.56 + 0.36 * s, 1.56, 0.76), Vector3(-0.56 + 0.36 * s, 1.72, 0.80)], [0.016, 0.026], DUNKEL, 8, 2)
		a.rohr("matt", [Vector3(-0.56 + 0.10 * s, 1.06, 0.98), Vector3(-0.56 + 0.10 * s, 1.34, 0.92)], 0.012, DUNKEL, 6, 1)       # Fahrhebel
		a.polster("matt", Vector3(-0.56 + 0.10 * s, 1.07, 1.02), Vector3(0.11, 0.02, 0.18), 0.008, GRAU, Basis(Vector3.RIGHT, -0.4))
	a.polster("glanz", Vector3(0.02, 1.62, 1.02), Vector3(0.05, 0.18, 0.24), 0.02, Color(0.04, 0.06, 0.07), Basis(Vector3.UP, 0.5))
	a.rohr("matt", [Vector3(-0.85, 1.55, 1.30), Vector3(-0.45, 1.95, 1.165)], 0.010, DUNKEL, 6, 1)                        # Wischer
	a.rohr("matt", [Vector3(x0 + 0.02, 2.05, 1.12), Vector3(x0 - 0.10, 2.06, 1.30)], 0.012, DUNKEL, 6, 1)                 # Spiegel
	a.polster("matt", Vector3(x0 - 0.11, 1.95, 1.31), Vector3(0.14, 0.26, 0.05), 0.02, DUNKEL, Basis(Vector3.UP, -0.3))
	for x: float in [-1.0, -0.12]:
		a.polster("matt", Vector3(x, 2.36, 1.11), Vector3(0.17, 0.085, 0.05), 0.02, DUNKEL)
		a.polster("glanz", Vector3(x, 2.36, 1.137), Vector3(0.145, 0.06, 0.012), 0.005, Color(0.82, 0.85, 0.87))
	a.dreh("glanz", [[2.40, 0.0], [2.40, 0.05], [2.46, 0.046], [2.48, 0.03], [2.485, 0.0]], a.seg(14, 9, 6), Netz.hoch(Vector3(-0.95, 0, 0.12)), Color(0.98, 0.52, 0.06))


static func _scheibe(a: Auto, p: Vector3, q: Vector3, r: Vector3, s: Vector3, n: Vector3) -> void:
	a.viereck("glanz" if a.stufe == 0 else "glas", p, q, r, s, n, Color(0.15, 0.2, 0.25))


static func _traeger(punkte: Array, dicken: Array, zw: int) -> PackedVector2Array:
	"""Umriss eines gebogenen Kastenträgers aus seiner Mittellinie"""
	var m := []
	var d := []
	var k := punkte.size()
	for i in range(k - 1):
		for j in range(zw):
			var t := float(j) / zw
			var v: Vector2 = punkte[i - 1] if i > 0 else punkte[i] * 2.0 - punkte[i + 1]
			var w: Vector2 = punkte[i + 2] if i + 2 < k else punkte[i + 1] * 2.0 - punkte[i]
			m.append((punkte[i] as Vector2).cubic_interpolate(punkte[i + 1], v, w, t))
			d.append(lerpf(dicken[i], dicken[i + 1], t))
	m.append(punkte[-1])
	d.append(dicken[-1])
	var eine := PackedVector2Array()
	var andere := PackedVector2Array()
	for i in range(m.size()):
		var r: Vector2 = ((m[mini(i + 1, m.size() - 1)] as Vector2) - (m[maxi(0, i - 1)] as Vector2)).normalized()
		eine.append(m[i] + r.orthogonal() * float(d[i]) / 2.0)
		andere.append(m[i] - r.orthogonal() * float(d[i]) / 2.0)
	andere.reverse()
	return eine + andere


static func _zylinder(a: Auto, p: Vector3, q: Vector3, r: float, aus := 0.45) -> void:
	"""Hydraulikzylinder von p nach q, Kolbenstange blank"""
	var m := p.lerp(q, 1.0 - aus)
	a.rohr("matt", [p, m], r, GRAU, 0, 1)
	a.rohr("chrom", [m, q], r * 0.52, STAHL, 0, 1)
	if a.stufe > 0:
		for e: Vector3 in [p, q]:
			a.dreh("matt", [[-r * 1.3, 0.0], [-r * 1.3, r * 1.25], [-r * 1.3, r * 1.25], [r * 1.3, r * 1.25], [r * 1.3, r * 1.25], [r * 1.3, 0.0]], a.seg(12, 8, 6), Transform3D(Basis(), e), DUNKEL)


static func _bolzen(a: Auto, z: float, y: float, breit: float, r: float) -> void:
	a.dreh("matt", [[-breit, 0.0], [-breit, r], [-breit, r], [breit, r], [breit, r], [breit, 0.0]], a.seg(16, 10, 6), Transform3D(Basis(), Vector3(AX, y, z)), DUNKEL)


static func _ausleger(a: Auto, lack: Color) -> void:
	var fuss := Vector2(0.85, 1.32)
	var spitze := Vector2(3.28, 3.52)
	var ende := Vector2(4.10, 2.72)
	var t := Transform3D(ZY, Vector3(AX, 0, 0))
	var f := 0.025 if a.stufe > 0 else 0.0
	a.platte("lack", _traeger([fuss, Vector2(1.45, 2.55), Vector2(2.25, 3.35), spitze], [0.28, 0.46, 0.46, 0.24], a.seg(5, 3, 1)), 0.32, t, lack, f)
	a.platte("lack", _traeger([Vector2(2.96, 3.72), spitze, Vector2(3.66, 3.18), ende], [0.16, 0.38, 0.32, 0.18], a.seg(3, 2, 1)), 0.25, t, lack, f)
	for e in [[fuss, 0.26, 0.10], [spitze, 0.20, 0.085], [ende, 0.17, 0.06]]:
		_bolzen(a, e[0].x, e[0].y, e[1], e[2])
	for s: float in [-1.0, 1.0]:
		_zylinder(a, Vector3(AX + 0.24 * s, 1.16, 1.12), Vector3(AX + 0.24 * s, 2.86, 1.86), 0.065)
	_bolzen(a, 1.86, 2.86, 0.27, 0.05)
	_zylinder(a, Vector3(AX, 3.62, 1.72), Vector3(AX, 3.74, 2.98), 0.06, 0.4)
	a.platte("lack", PackedVector2Array([Vector2(1.58, 3.05), Vector2(1.98, 3.3), Vector2(1.76, 3.69), Vector2(1.66, 3.69)]), 0.17, t, lack)
	# Löffelzylinder vor dem Stiel, Umlenkung, Schaufel
	_zylinder(a, Vector3(AX, 3.66, 3.52), Vector3(AX, 3.02, 4.14), 0.05, 0.4)
	a.platte("lack", PackedVector2Array([Vector2(3.36, 3.55), Vector2(3.62, 3.42), Vector2(3.58, 3.70), Vector2(3.48, 3.72)]), 0.13, t, lack)
	for s: float in [-1.0, 1.0]:
		a.platte("matt", _traeger([Vector2(3.92, 2.88), Vector2(4.14, 3.02)], [0.07, 0.07], 1), 0.03, Transform3D(ZY, Vector3(AX + 0.15 * s, 0, 0)), GRAU)
		a.platte("matt", _traeger([Vector2(4.14, 3.02), Vector2(4.33, 2.74)], [0.07, 0.07], 1), 0.03, Transform3D(ZY, Vector3(AX + 0.11 * s, 0, 0)), GRAU)
	if a.stufe > 0:                                        # Schläuche, Lampe
		for s: float in [-0.05, 0.05]:
			a.rohr("gummi", [Vector3(AX + s, 2.35, 1.05), Vector3(AX + s, 3.15, 1.52), Vector3(AX + s, 3.62, 2.35), Vector3(AX + s, 3.70, 2.72), Vector3(AX + s, 3.66, 3.02)], 0.018, DUNKEL, 6, 4)
		a.polster("matt", Vector3(AX - 0.22, 2.55, 1.66), Vector3(0.12, 0.10, 0.08), 0.02, DUNKEL)
	_schaufel(a, ende + Vector2(0.0, -0.02))


static func _schaufel(a: Auto, p: Vector2) -> void:
	"""offen zum Bagger, Zähne nach innen; p = Drehpunkt (z, y)"""
	var breit := 0.84
	var prof := [Vector2(-0.14, 0.02), Vector2(0.10, 0.06), Vector2(0.28, -0.02), Vector2(0.42, -0.22), Vector2(0.44, -0.44), Vector2(0.32, -0.63), Vector2(0.10, -0.73), Vector2(-0.26, -0.74)]
	var fein := []
	var zw := a.seg(3, 2, 1)
	for i in range(prof.size() - 1):
		for j in range(zw):
			var v: Vector2 = prof[maxi(0, i - 1)]
			var w: Vector2 = prof[mini(prof.size() - 1, i + 2)]
			fein.append((prof[i] as Vector2).cubic_interpolate(prof[i + 1], v, w, float(j) / zw))
	fein.append(prof[-1])
	var col := Color(0.30, 0.30, 0.31)
	for innen: float in [0.0, 1.0]:                            # Mantel aussen und innen
		var g := []
		var nn := []
		for i in range(fein.size()):
			var r: Vector2 = ((fein[mini(i + 1, fein.size() - 1)] as Vector2) - (fein[maxi(0, i - 1)] as Vector2)).normalized()
			var n := Vector2(-r.y, r.x)
			if n.dot((fein[i] as Vector2) - Vector2(0.05, -0.36)) < 0.0:
				n = -n
			var q: Vector2 = p + fein[i] - n * 0.03 * innen
			var z := PackedVector3Array()
			var zn := PackedVector3Array()
			for s: float in [-0.5, 0.5]:
				z.append(Vector3(AX + s * breit, q.y, q.x))
				zn.append(Vector3(0, n.y, n.x) * (1.0 - 2.0 * innen))
			g.append(z)
			nn.append(zn)
		a.gitter("matt", g, nn, col if innen < 0.5 else Color(0.45, 0.43, 0.41))
	var wange := PackedVector2Array()
	for v: Vector2 in fein:
		wange.append(p + v)
	for s: float in [-1.0, 1.0]:
		a.platte("matt", wange, 0.035, Transform3D(ZY, Vector3(AX + s * breit / 2.0, 0, 0)), col)
		a.platte("matt", PackedVector2Array([p + Vector2(-0.07, -0.10), p + Vector2(0.28, -0.06), p + Vector2(0.27, 0.07), p + Vector2(0.0, 0.10), p + Vector2(-0.08, 0.05)]), 0.03, Transform3D(ZY, Vector3(AX + 0.17 * s, 0, 0)), DUNKEL)
	a.polster("matt", Vector3(AX, p.y - 0.735, p.x - 0.28), Vector3(breit + 0.03, 0.045, 0.14), 0.015, DUNKEL)
	for i in range(5):
		a.polster("matt", Vector3(AX - 0.36 + 0.18 * i, p.y - 0.735, p.x - 0.40), Vector3(0.075, 0.05, 0.20), 0.02, STAHL, Basis(Vector3.RIGHT, 0.12))
