extends RefCounted
## Park-Dinge (Nr. haeuser-3, Punkt 7): Boote mit gewölbtem Rumpf. Ruderboot, Pedalo, Segelboot, umgedrehtes Boot am Ufer, versunkenes Boot.
## Masse und Lage wie in bib_objekte.gd (_k_rowboat, _k_pedalboat, _k_sailboat) und scenes.gd prop(«boat»): Bug = +z, Wasserlinie = y 0.
## q: len, col wie dort; tief = so weit reicht der Rumpf unter y 0 (im Wasser 0.12, an Land 0), das Boot wird darum nicht höher.

const Netz = preload("res://scripts/park_netz.gd")
const HOLZ := Color("77502f")
const HELL := Color("96704a")
const DUNKEL := Color("523622")
const EISEN := Color("6c7076")
const SEIL := Color("cbbd98")


static func bauen(art: String, stufe := 2, q := {}) -> Netz:
	var n := Netz.new(stufe, 0.3)
	match art:
		"rowboat":
			_ruderboot(n, float(q.get("len", 3.6)), Netz.f(q.get("col", "d8d8d0")), float(q.get("tief", 0.0)), true)
		"sunken_boat":
			_ruderboot(n, 4.0, Color("4a4a3e"), 0.0, false)
			n.stab(Netz.HOLZ, Vector3(0, 0.1, 0.4), Vector3(0, 1.5, 1.15), 0.05, Color("4a3c2c"), 0, 0.035)      # der Stumpf des Masts
			n.stab(Netz.HOLZ, Vector3(0, 1.5, 1.15), Vector3(0.03, 1.62, 1.19), 0.03, Color("6a5a44"), 4, 0.004)
		"pedalboat":
			_pedalo(n, Netz.f(q.get("col", "f2c22e")))
		"sailboat":
			_segelboot(n, float(q.get("len", 7.0)))
		"boat":
			_ufer(n, Netz.f(q.get("col", "d8d8d0")))
	return n


# ---- Rumpf ------------------------------------------------------------------------------------------------------------------
## o: z0 Heck, z1 Bug, breit, bord (Höhe der Bordkante in der Mitte), tief, bug (so viel höher vorn), heckhoch, heck (Breite am Heck 0 … 1),
## fall (so weit liegt der Steven unten zurück), voll (klein = bauchig), spitz (klein = voller Bug)
static func _spant(o: Dictionary, s: float) -> Array:
	"""[halbe Breite, Kiel, Bordkante, Rundung] bei s = 0 Heck … 1 Bug"""
	var b: float = lerpf(o["heck"], 1.0, sin(minf(s / 0.45, 1.0) * PI / 2.0)) if s < 0.45 else pow(maxf(0.0, cos((s - 0.45) / 0.55 * PI / 2.0)), o["spitz"])
	var h: float = float(o["bord"]) + float(o["bug"]) * pow(maxf(0.0, (s - 0.35) / 0.65), 2.0) + float(o["heckhoch"]) * pow(maxf(0.0, (0.35 - s) / 0.35), 2.0)
	var k: float = -float(o["tief"]) + 0.10 * pow(maxf(0.0, (s - 0.72) / 0.28), 2.0)
	return [b * float(o["breit"]) / 2.0, k, h, lerpf(o["voll"], 1.0, smoothstep(0.55, 1.0, s))]


static func _punkt(o: Dictionary, s: float, t: float) -> Vector3:
	"""t = 0 Kiel … 1 Bordkante (rechte Seite)"""
	var e := _spant(o, s)
	var a := t * PI / 2.0
	var z: float = lerpf(o["z0"], float(o["z1"]) - float(o["fall"]), s) + float(o["fall"]) * s * s * s * t
	return Vector3(float(e[0]) * pow(sin(a), float(e[3])), lerpf(e[1], e[2], 1.0 - pow(maxf(0.0, cos(a)), 0.85)), z)


static func _bei(o: Dictionary, z: float, t := 0.9) -> float:
	"""das s, bei dem der Rumpf auf der Höhe t an der Stelle z ist"""
	var a := 0.0
	var b := 1.0
	for i in range(14):
		var m := (a + b) / 2
		if _punkt(o, m, t).z < z:
			a = m
		else:
			b = m
	return (a + b) / 2


static func _innen_breite(o: Dictionary, s: float, y: float) -> float:
	var e := _spant(o, s)
	var g := clampf((y - float(e[1])) / (float(e[2]) - float(e[1])), 0.0, 1.0)
	return float(e[0]) * pow(sin(acos(pow(1.0 - g, 1.0 / 0.85))), float(e[3]))


static func _schale(o: Dictionary, ns: int, ts: Array) -> Array:
	"""[Punkte, Normalen] der ganzen Aussenhaut, Spalten von der linken Bordkante über den Kiel zur rechten"""
	var p := []
	var m := []
	for i in range(ns + 1):
		var s := float(i) / ns
		s = s + 0.10 * sin(s * PI)                          # vorn dichter
		var z := PackedVector3Array()
		for k in range(ts.size() - 1, 0, -1):
			z.append(_punkt(o, s, ts[k]) * Vector3(-1, 1, 1))
		for k in range(ts.size()):
			z.append(_punkt(o, s, ts[k]))
		p.append(z)
		m.append(Vector3(0, float(o["bord"]) + 0.5, lerpf(o["z0"], o["z1"], s * 0.9)))
	return [p, Netz.normalen(p, m)]


static func _rumpf(n: Netz, o: Dictionary, aussen: Callable, art: int, innen: Variant, dick := 0.03) -> void:
	"""Aussenhaut, Spiegel am Heck und (innen = Farbe) die Innenseite"""
	var ns := n.seg(18, 11, 7)
	var ts: Array = o["ts"] if n.stufe > 0 else [0.0, 0.45, 0.8, 1.0]
	var a := _schale(o, ns, ts)
	n.gitter(art, a[0], a[1], aussen)
	n.faecher(art, a[0][0], Vector3.FORWARD, o.get("spiegel", aussen.call(0, ts.size())))
	if innen == null:
		return
	var o2 := o.duplicate()
	o2["breit"] = float(o["breit"]) - 2.0 * dick
	o2["tief"] = float(o["tief"]) - dick
	o2["z0"] = float(o["z0"]) + dick
	o2["z1"] = float(o["z1"]) - dick * 2.5
	var b := _schale(o2, ns, [0.0, 0.35, 0.62, 0.84, 1.0] if n.stufe > 0 else [0.0, 0.6, 1.0])
	n.gitter(Netz.HOLZ if n.stufe < 2 else Netz.BRETTER, b[0], Netz.umgekehrt(b[1]), innen)
	n.faecher(Netz.HOLZ, b[0][0], Vector3.BACK, innen)


static func _bordkante(n: Netz, o: Dictionary, r: float, col: Color, art := 6) -> void:
	"""die Leiste oben auf der Bordwand, rundum mit dem Heck"""
	for s: float in [-1.0, 1.0]:
		var l := PackedVector3Array()
		for i in range(n.seg(18, 11, 7) + 1):
			var q := float(i) / n.seg(18, 11, 7)
			l.append(_punkt(o, q + 0.10 * sin(q * PI), 1.0) * Vector3(s, 1, 1))
		n.flach(art, l, r * 2.2, r * 1.5, Vector3.RIGHT, col)
	var h := _punkt(o, 0.0, 1.0)
	n.leiste(art, Vector3(0, h.y, h.z + 0.01), Vector3(h.x * 2.0 + r * 2.0, r * 1.5, r * 2.2), col)


static func _planken(n: Netz, o: Dictionary, ts: Array, farbe: Callable) -> void:
	"""nah: die Fugen der Planken als feine dunkle Linien auf der Aussenhaut"""
	if n.stufe < 2:
		return
	for k in range(ts.size()):
		for s: float in [-1.0, 1.0]:
			var l := PackedVector3Array()
			for i in range(15):
				var q := float(i) / 14
				l.append(_punkt(o, minf(0.995, q + 0.10 * sin(q * PI)), ts[k]) * Vector3(s, 1, 1))
			n.rohr(Netz.LACK, l, 0.0045, farbe.call(k), 3, -1.0, false)


static func _boden(n: Netz, o: Dictionary, y: float, col: Color, s0 := 0.02, s1 := 0.9) -> void:
	"""Bodenbretter innen, so breit wie der Rumpf auf dieser Höhe"""
	var p := []
	var m := []
	var k := n.seg(12, 8, 5)
	for i in range(k + 1):
		var s := lerpf(s0, s1, float(i) / k)
		var b := maxf(0.004, _innen_breite(o, s, y) - 0.03)
		var z := _punkt(o, s, 0.5).z
		p.append(PackedVector3Array([Vector3(-b, y, z), Vector3(0, y, z), Vector3(b, y, z)]))
		m.append(PackedVector3Array([Vector3.UP, Vector3.UP, Vector3.UP]))
	n.gitter(Netz.BRETTER, p, m, col)


static func _ruder(n: Netz, a: Vector3, d: Vector3, l: float) -> void:
	"""ein Ruder von a (Griff) in Richtung d, flaches Blatt am Ende"""
	d = d.normalized()
	n.stab(Netz.HOLZ, a, a + d * 0.12, 0.016, DUNKEL, n.seg(8, 6, 4))
	n.stab(Netz.HOLZ, a + d * 0.12, a + d * (l - 0.5), 0.024, HELL, n.seg(8, 6, 4), 0.02)
	n.stab(Netz.LACK, a + d * 0.55, a + d * 0.72, 0.027, Color("2a2a2c"), n.seg(8, 6, 4))
	var b := Basis(Vector3.UP.cross(d).normalized(), d.cross(Vector3.UP.cross(d)).normalized(), d)
	var re := []
	var nn := []
	var un := []
	for e: Array in [[0.0, 0.022, 0.018], [0.10, 0.045, 0.012], [0.25, 0.065, 0.008], [0.48, 0.07, 0.006], [0.50, 0.06, 0.004]]:
		var c := a + d * (l - 0.5 + float(e[0]))
		re.append(PackedVector3Array([c - b.x * e[1], c + b.y * e[2], c + b.x * e[1]]))
		un.append(PackedVector3Array([c - b.x * e[1], c - b.y * e[2], c + b.x * e[1]]))
		nn.append(c)
	n.gitter(Netz.HOLZ, re, Netz.normalen(re, a - b.y * 9.0), HELL)
	n.gitter(Netz.HOLZ, un, Netz.normalen(un, a + b.y * 9.0), HELL)


# ---- Ruderboot --------------------------------------------------------------------------------------------------------------
static func _ruderboot(n: Netz, l: float, col: Color, tief: float, ganz: bool) -> void:
	var o := {"z0": -0.5 * l, "z1": 0.505 * l, "breit": 1.10, "bord": 0.44, "tief": tief, "bug": 0.09, "heckhoch": 0.05, "heck": 0.70, "fall": 0.26, "voll": 0.62, "spitz": 0.72,
			"ts": [0.0, 0.16, 0.32, 0.48, 0.64, 0.82, 1.0]}
	var streif := Color("2c5876") if col.get_luminance() > 0.55 and ganz else Color("ece8dc") if ganz else col.darkened(0.2)
	var letzte := n.seg(11, 11, 5)
	n.leiste(Netz.HOLZ, Vector3(0, -tief + 0.005, -l * 0.08), Vector3(0.05, 0.05, l * 0.78), DUNKEL)
	_rumpf(n, o, func(_i: int, j: int) -> Color: return streif if (j == 0 or j == letzte) and n.stufe > 0 else col, Netz.LACK, Color("80592f") if ganz else Color("45402f"))
	_planken(n, o, [0.32, 0.48, 0.64, 0.82], func(k: int) -> Color: return (streif if k == 3 else col).darkened(0.45))
	_bordkante(n, o, 0.022, HOLZ if ganz else Color("4c4434"))
	var by := maxf(0.06, 0.09 - tief)
	_boden(n, o, by, Color("7a5430") if ganz else Color("3f3a2c"))
	for e: Array in [[0.0, 0.25], [-0.30, 0.25], [0.27, 0.22]]:          # Sitzbretter mit Knien
		var z := l * float(e[0])
		var b := _innen_breite(o, _bei(o, z + float(e[1]) * (0.5 if z > 0.0 else -0.5)), 0.33) - 0.03
		n.leiste(Netz.HOLZ, Vector3(0, 0.345, z), Vector3(b * 2.0, 0.035, e[1]), HELL if ganz else Color("57503c"))
		if n.stufe > 1:
			n.leiste(Netz.HOLZ, Vector3(0, (0.33 + by) / 2, z), Vector3(0.05, 0.33 - by, 0.05), HOLZ)
	if n.stufe > 1:                                                    # Spanten
		for i in range(9):
			var s := 0.06 + 0.092 * i
			for k: float in [-1.0, 1.0]:
				var li := PackedVector3Array()
				for t: float in [0.5, 0.62, 0.76, 0.9, 0.99]:
					var p := _punkt(o, s, t)
					li.append(Vector3((p.x - 0.045) * k, p.y, p.z))
				if li[0].x * k > 0.05:
					n.flach(Netz.HOLZ, li, 0.03, 0.025, Vector3.BACK, HOLZ.darkened(0.15))
	if not ganz:
		return
	for k: float in [-1.0, 1.0]:                                       # Ruder liegen auf den Sitzbrettern, Dollen
		_ruder(n, Vector3(k * 0.20, 0.395, 0.31 * l), Vector3(k * 0.045, 0.012, -1.0), 2.35)
		var d := _punkt(o, 0.53, 1.0)
		if n.stufe > 0:
			n.stab(Netz.LACK, Vector3(d.x * k, d.y, d.z), Vector3(d.x * k, d.y + 0.055, d.z), 0.011, EISEN, 6)
			for g: float in [-1.0, 1.0]:
				n.rohr(Netz.LACK, Netz.kurve([Vector3(d.x * k, d.y + 0.05, d.z), Vector3(d.x * k, d.y + 0.07, d.z + g * 0.035), Vector3(d.x * k, d.y + 0.12, d.z + g * 0.04)], 3), 0.008, EISEN, 5)
	if n.stufe > 1:                                                    # Ring am Bug mit aufgerolltem Seil
		var b2 := _punkt(o, 1.0, 0.75)
		n.stab(Netz.LACK, b2 + Vector3(0, 0, -0.03), b2 + Vector3(0, 0, 0.03), 0.02, EISEN, 8)
		_seilrolle(n, Vector3(0, by + 0.02, l * 0.30), 0.11, 4)


static func _seilrolle(n: Netz, m: Vector3, r: float, runden: int) -> void:
	var l := PackedVector3Array()
	for i in range(runden * 12 + 1):
		var w := TAU * i / 12.0
		l.append(m + Vector3(cos(w) * (r - 0.006 * i / 12.0), 0.014 * i / 12.0, sin(w) * (r - 0.006 * i / 12.0)))
	n.rohr(Netz.GLATT, l, 0.010, SEIL, 5)


static func _ufer(n: Netz, col: Color) -> void:
	"""umgedreht ans Ufer gezogen, der Kiel oben (scenes.gd prop «boat»), ein Ruder daneben"""
	var o := {"z0": -2.28, "z1": 2.32, "breit": 1.52, "bord": 0.54, "tief": 0.0, "bug": 0.0, "heckhoch": 0.0, "heck": 0.70, "fall": 0.30, "voll": 0.62, "spitz": 0.72, "ts": [0.0, 0.16, 0.32, 0.48, 0.64, 0.82, 1.0]}
	var b := Netz.new(n.stufe, 0.6)
	_rumpf(b, o, func(_i: int, j: int) -> Color: return col.darkened(0.25) if (j == 0 or j == b.seg(11, 11, 5)) and b.stufe > 0 else col, Netz.LACK, null)
	_planken(b, o, [0.16, 0.32, 0.48, 0.64, 0.82], func(_k: int) -> Color: return col.darkened(0.45))
	_bordkante(b, o, 0.026, HOLZ)
	b.leiste(Netz.HOLZ, Vector3(0, -0.02, -0.25), Vector3(0.06, 0.07, 3.5), DUNKEL)
	if n.stufe > 0:
		for x: float in [-0.30, 0.30]:                                   # Kufen
			b.leiste(Netz.HOLZ, Vector3(x, 0.03, -0.35), Vector3(0.045, 0.05, 2.5), DUNKEL.lightened(0.05))
	n.dazu(b, Transform3D(Basis(Vector3.BACK, PI), Vector3(0, 0.575, 0)))
	_ruder(n, Vector3(0.86, 0.045, 1.4), Vector3(0.02, 0.0, -1.0), 2.4)


# ---- Pedalo -----------------------------------------------------------------------------------------------------------------
static func _koerper(n: Netz, art: int, ringe: Array, k: int, col: Variant) -> void:
	"""ein runder Körper längs z: Ringe [z, x, y, halbe Breite, halbe Höhe, Rundung (1 rund … 0.5 kastig)]"""
	var p := []
	var m := []
	for r: Array in ringe:
		var z := PackedVector3Array()
		for j in range(k + 1):
			var w := TAU * ((j % k) + 0.5) / k
			z.append(Vector3(r[1] + signf(cos(w)) * pow(absf(cos(w)), r[5]) * r[3], r[2] + signf(sin(w)) * pow(absf(sin(w)), r[5]) * r[4], r[0]))
		p.append(z)
		m.append(Vector3(r[1], r[2], r[0]))
	var nn := Netz.normalen(p, m, true)
	n.gitter(art, p, nn, col)
	n.faecher(art, (p[0] as PackedVector3Array).slice(0, k), Vector3.FORWARD, col if col is Color else col.call(0, k / 4))
	n.faecher(art, (p[-1] as PackedVector3Array).slice(0, k), Vector3.BACK, col if col is Color else col.call(0, k / 4))


static func _pedalo(n: Netz, col: Color) -> void:
	var weiss := Color("eeeeea")
	var grau := Color("3c4046")
	var k := n.seg(20, 12, 8)
	for s: float in [-1.0, 1.0]:                                       # zwei Schwimmer, vorn hochgezogen
		var x := s * 0.65
		_koerper(n, Netz.LACK, [[-1.30, x, 0.27, 0.20, 0.16, 0.7], [-1.24, x, 0.24, 0.27, 0.24, 0.7], [-1.0, x, 0.22, 0.31, 0.29, 0.72], [0.0, x, 0.22, 0.32, 0.29, 0.72], [0.8, x, 0.23, 0.31, 0.28, 0.76],
				[1.2, x, 0.29, 0.25, 0.22, 0.85], [1.45, x, 0.36, 0.15, 0.13, 0.95], [1.58, x, 0.40, 0.05, 0.05, 1.0]], k, col)
		if n.stufe > 0:                                                 # Scheuerleiste
			n.leiste(Netz.LACK, Vector3(s * 0.965, 0.25, -0.15), Vector3(0.03, 0.05, 1.9), weiss)
	# Deck mit Fussraum, Mittelkonsole und zwei Sitzschalen
	n.leiste(Netz.LACK, Vector3(0, 0.53, -0.75), Vector3(1.56, 0.07, 0.72), weiss, Basis(), 0.025)
	n.leiste(Netz.LACK, Vector3(0, 0.53, 0.84), Vector3(1.40, 0.07, 0.30), weiss, Basis(), 0.025)
	for s: float in [-1.0, 1.0]:
		n.leiste(Netz.LACK, Vector3(s * 0.70, 0.53, 0.15), Vector3(0.16, 0.07, 1.10), weiss, Basis(), 0.025)
	n.kiste(Netz.LACK, Vector3(0, 0.36, 0.15), Vector3(1.26, 0.04, 1.10), grau)
	n.leiste(Netz.LACK, Vector3(0, 0.50, 0.15), Vector3(0.18, 0.28, 1.12), weiss, Basis(), 0.03)
	for s: float in [-1.0, 1.0]:
		_sitz(n, Vector3(s * 0.38, 0.56, -0.52), col)
		if n.stufe > 0:                                                 # Pedale mit Kurbel
			var c := Vector3(s * 0.38, 0.52, 0.42)
			n.stab(Netz.LACK, Vector3(s * 0.09, 0.52, 0.42), Vector3(s * 0.64, 0.52, 0.42), 0.014, EISEN, 6)
			for g: float in [-1.0, 1.0]:
				var e := c + Vector3(g * 0.09, g * 0.11, g * 0.05)
				n.stab(Netz.LACK, c + Vector3(g * 0.09, 0, 0), e, 0.012, EISEN, 5)
				n.leiste(Netz.GLATT, e + Vector3(g * 0.045, 0, 0), Vector3(0.10, 0.03, 0.09), Color("1c1c1e"))
	# Steuerhebel in der Mitte
	n.rohr(Netz.LACK, Netz.kurve([Vector3(0, 0.62, 0.05), Vector3(0, 0.78, -0.02), Vector3(0, 0.88, -0.12)], n.seg(4, 2, 1)), 0.014, EISEN)
	n.stab(Netz.GLATT, Vector3(0, 0.87, -0.11), Vector3(0, 0.90, -0.20), 0.02, Color("1c1c1e"))
	# Schaufelrad unter einer runden Haube hinten
	var p := []
	var hb := 0.27
	for i in range(n.seg(12, 8, 5) + 1):
		var w := PI * i / n.seg(12, 8, 5)
		p.append(PackedVector3Array([Vector3(-hb, 0.50 + 0.33 * sin(w), -1.06 + 0.32 * cos(w)), Vector3(hb, 0.50 + 0.33 * sin(w), -1.06 + 0.32 * cos(w))]))
	var blau := Color("2a6fb0")
	n.gitter(Netz.LACK, p, Netz.normalen(p, Vector3(0, 0.4, -1.06)), blau)
	for s: float in [-1.0, 1.0]:
		var r := PackedVector3Array()
		for z: PackedVector3Array in p:
			r.append(z[0] if s < 0.0 else z[1])
		n.faecher(Netz.LACK, r, Vector3(s, 0, 0), blau.darkened(0.08))
	if n.stufe > 0:
		for i in range(6):                                                # Schaufeln, unten zu sehen
			var w := TAU * i / 6.0
			n.leiste(Netz.LACK, Vector3(0, 0.38 + 0.18 * sin(w), -1.06 + 0.18 * cos(w)), Vector3(0.44, 0.015, 0.16), Color("d8d8d4"), Basis(Vector3.RIGHT, -w))
	# Griffbügel vorn und hinten
	for z: Array in [[0.82, 0.55, 0.24, Color("c0392b")], [-1.02, 0.62, 0.34, EISEN]]:
		var b: float = z[1]
		n.rohr(Netz.LACK, Netz.kurve([Vector3(-b, 0.55, z[0]), Vector3(-b, 0.55 + float(z[2]) * 0.75, z[0]), Vector3(-b * 0.85, 0.55 + float(z[2]), z[0]), Vector3(b * 0.85, 0.55 + float(z[2]), z[0]), Vector3(b, 0.55 + float(z[2]) * 0.75, z[0]), Vector3(b, 0.55, z[0])], n.seg(4, 2, 1)), 0.018, z[3])


static func _sitz(n: Netz, m: Vector3, col: Color) -> void:
	"""eine Sitzschale: Sitzfläche und Lehne in einem Bogen, seitlich hochgezogen"""
	var li := Netz.kurve([Vector3(0, 0.02, 0.24), Vector3(0, 0.05, 0.16), Vector3(0, 0.03, -0.02), Vector3(0, 0.10, -0.17), Vector3(0, 0.32, -0.25), Vector3(0, 0.52, -0.30)], n.seg(3, 2, 1))
	var p := []
	var h := []
	var k := n.seg(8, 6, 4)
	for i in range(li.size()):
		var d := n._richtung(li, i)
		var hin := Vector3(0, -d.z, d.y)                             # zur sitzenden Person
		if hin.y < 0.0 and hin.z < 0.0:
			hin = -hin
		var b := 0.235 - 0.05 * pow(float(i) / (li.size() - 1), 3.0)
		var z := PackedVector3Array()
		var y := PackedVector3Array()
		for j in range(k + 1):
			var u := 2.0 * j / k - 1.0
			var q := m + li[i] + Vector3(u * b, 0, 0) + hin * 0.07 * pow(absf(u), 3.0)
			z.append(q)
			y.append(q - hin * 0.022)
		p.append(z)
		h.append(y)
	var vorn := m + Vector3(0, 1.5, 1.5)
	n.gitter(Netz.LACK, p, Netz.umgekehrt(Netz.normalen(p, vorn)), col)
	n.gitter(Netz.LACK, h, Netz.normalen(h, vorn), col.darkened(0.15))
	for e: int in [0, k]:
		var l := PackedVector3Array()
		for i in range(p.size()):
			l.append(((p[i][e] as Vector3) + h[i][e]) / 2.0)
		n.rohr(Netz.LACK, l, 0.014, col, n.seg(6, 5, 3))
	n.rohr(Netz.LACK, PackedVector3Array(p[-1]), 0.014, col, n.seg(6, 5, 3))
	n.rohr(Netz.LACK, PackedVector3Array(p[0]), 0.014, col, n.seg(6, 5, 3))


# ---- Segelboot --------------------------------------------------------------------------------------------------------------
static func _segel(n: Netz, hals: Vector3, kopf: Vector3, schot: Vector3, bauch: float, col: Color) -> void:
	"""ein dreieckiges Segel mit Wölbung; von beiden Seiten gebaut (die leichte Fassung zeichnet keine Rückseiten)"""
	var ni := n.seg(12, 8, 5)
	var nj := n.seg(8, 5, 3)
	var p := []
	for i in range(ni + 1):
		var v := float(i) / ni
		var vorn := hals.lerp(kopf, v)
		var hint := schot.lerp(kopf, v) + (schot - hals).normalized() * 0.10 * sin(PI * v) * schot.distance_to(hals) * 0.5
		var z := PackedVector3Array()
		for j in range(nj + 1):
			var u := float(j) / nj
			z.append(vorn.lerp(hint, u) + Vector3(bauch * sin(PI * pow(u, 0.7)) * (1.0 - v * 0.8), 0, 0))
		p.append(z)
	var streif := func(i: int, _j: int) -> Color: return col if i % 3 != 2 or n.stufe < 2 else col.darkened(0.045)
	var nn := Netz.normalen(p, hals + Vector3(-50, 0, 0))
	n.gitter(Netz.GLATT, p, nn, streif)
	n.gitter(Netz.GLATT, p, Netz.umgekehrt(nn), streif)


static func _segelboot(n: Netz, l: float) -> void:
	var weiss := Color("efefec")
	var blau := Color("1f4a7a")
	var alu := Color("c4c8cc")
	var mast := l * 1.3
	var teak := Color("9a6c40")
	var o := {"z0": -0.475 * l, "z1": 0.53 * l, "breit": 2.2, "bord": 0.62, "tief": 0.22, "bug": 0.16, "heckhoch": 0.03, "heck": 0.74, "fall": 0.09 * l, "voll": 0.66, "spitz": 0.80, "spiegel": weiss,
			"ts": [0.0, 0.2, 0.4, 0.52, 0.62, 0.72, 0.86, 1.0]}
	var j1 := 13
	var anstrich := func(_i: int, j: int) -> Color:
		if n.stufe == 0:
			return blau if j == 0 or j == 5 else weiss
		var k := mini(j, j1 - j)                                          # 0 = an der Bordkante
		if k == 1:
			return blau
		return Color("7c2a22") if k >= 5 else weiss
	_rumpf(n, o, anstrich, Netz.LACK, null)
	# Deck in Streifen; hinter der Kajüte eine Plicht mit Bänken
	var kz := -0.1 * l
	var p0: float = (kz - 1.1 - float(o["z0"])) / (float(o["z1"]) - float(o["z0"]))
	var deck := func(s: float, innen: float) -> Array:
		var e := _punkt(o, s, 1.0)
		var z := PackedVector3Array()
		for u: float in [-1.0, -innen, innen, 1.0]:
			z.append(Vector3(e.x * u, e.y - 0.01 + 0.05 * (1.0 - u * u), e.z))
		return [z]
	var p := []
	var nz := n.seg(16, 10, 6)
	for i in range(nz + 1):
		p.append(deck.call(lerpf(p0, 1.0, float(i) / nz), 0.4)[0])
	n.gitter(Netz.LACK, p, Netz.normalen(p, Vector3(0, -20, 0)), Color("dfe0dc"))
	var pl := []
	for s: float in [0.0, 0.03, 0.03, p0]:
		pl.append(deck.call(s, 0.66)[0])
	n.gitter(Netz.LACK, [pl[0], pl[1]], Netz.normalen([pl[0], pl[1]], Vector3(0, -20, 0)), Color("dfe0dc"))
	n.gitter(Netz.LACK, [pl[2], pl[3]], Netz.normalen([pl[2], pl[3]], Vector3(0, -20, 0)), Color("dfe0dc"), false)
	var y0 := 0.60
	var za: float = pl[2][0].z
	var zb: float = pl[3][0].z
	# die Plicht ist aufgesetzt (Süllrand), ihr Boden liegt auf dem Deck: kein Loch im Netz nötig
	for s: float in [-1.0, 1.0]:
		n.leiste(Netz.HOLZ, Vector3(s * 0.62, y0 + 0.17, (za + zb) / 2), Vector3(0.05, 0.24, zb - za), teak)
		n.leiste(Netz.HOLZ, Vector3(s * 0.45, y0 + 0.16, (za + zb) / 2), Vector3(0.30, 0.04, zb - za), teak.lightened(0.08))
	n.kiste(Netz.BRETTER, Vector3(0, y0 + 0.065, (za + zb) / 2), Vector3(1.2, 0.02, zb - za), teak)
	n.leiste(Netz.HOLZ, Vector3(0, y0 + 0.14, za), Vector3(1.28, 0.2, 0.05), teak)
	# Kajüte
	_koerper(n, Netz.LACK, [[kz - 1.1, 0.0, 0.86, 0.66, 0.34, 0.35], [kz + 0.3, 0.0, 0.86, 0.68, 0.35, 0.35], [kz + 0.85, 0.0, 0.82, 0.60, 0.30, 0.4], [kz + 1.12, 0.0, 0.74, 0.50, 0.16, 0.5]], n.seg(28, 20, 12), weiss)
	if n.stufe > 0:
		for s: float in [-1.0, 1.0]:
			for z: float in [-0.75, -0.25, 0.25]:
				n.leiste(Netz.LACK, Vector3(s * 0.672, 0.95, kz + z), Vector3(0.03, 0.15, 0.34), Color("1a222a"))
			n.leiste(Netz.HOLZ, Vector3(s * 0.48, 1.20, kz - 0.25), Vector3(0.03, 0.04, 1.3), teak)
		n.leiste(Netz.HOLZ, Vector3(0, 0.90, kz - 1.115), Vector3(0.5, 0.5, 0.03), teak.darkened(0.1))
		n.leiste(Netz.LACK, Vector3(0, 1.215, kz - 0.75), Vector3(0.56, 0.04, 0.62), Color("c9ccc8"))
	_bordkante(n, o, 0.022, teak)
	# Mast, Baum, Wanten
	var mz := 0.05 * l
	var top := Vector3(0, 0.7 + mast, mz)
	n.stab(Netz.LACK, Vector3(0, 0.62, mz), top, 0.07, alu, n.seg(10, 7, 5), 0.045)
	var baum := Vector3(0, 1.9, mz - l * 0.45)
	n.stab(Netz.LACK, Vector3(0, 1.9, mz - 0.05), baum, 0.05, alu, n.seg(8, 6, 4), 0.04)
	var bug := _punkt(o, 0.985, 1.0)
	n.stab(Netz.LACK, top, Vector3(0, bug.y, bug.z), 0.010, EISEN, 3, -1.0, false)
	if n.stufe > 0:
		n.stab(Netz.LACK, top, Vector3(0, 0.66, float(o["z0"]) + 0.05), 0.007, EISEN, 3, -1.0, false)
		var sal := 0.7 + mast * 0.55
		for s: float in [-1.0, 1.0]:
			n.stab(Netz.LACK, Vector3(0, sal, mz), Vector3(s * 0.62, sal + 0.05, mz - 0.1), 0.02, alu, 5)
			n.stab(Netz.LACK, top, Vector3(s * 0.62, sal + 0.05, mz - 0.1), 0.006, EISEN, 3, -1.0, false)
			n.stab(Netz.LACK, Vector3(s * 0.62, sal + 0.05, mz - 0.1), Vector3(s * 1.03, 0.66, mz - 0.1), 0.006, EISEN, 3, -1.0, false)
		n.stab(Netz.GLATT, baum + Vector3(0, 0, 0.5), Vector3(0, 0.85, baum.z + 0.6), 0.012, SEIL, 4)           # Grossschot
		n.stab(Netz.HOLZ, Vector3(0, 0.86, za + 0.02), Vector3(0.12, 0.98, za + 0.85), 0.022, teak, 6)           # Pinne
		for s: float in [-1.0, 1.0]:                                      # Bugkorb
			var e := _punkt(o, 0.80, 1.0)
			n.rohr(Netz.LACK, Netz.kurve([Vector3(e.x * s, e.y, e.z), Vector3(e.x * s, e.y + 0.42, e.z + 0.04), Vector3(e.x * s * 0.55, e.y + 0.47, lerpf(e.z, bug.z, 0.6)), Vector3(0, e.y + 0.48, bug.z - 0.02)], 4), 0.014, alu, 6)
			n.stab(Netz.LACK, Vector3(0, bug.y, bug.z - 0.1), Vector3(0, e.y + 0.48, bug.z - 0.02), 0.014, alu, 6)
	var ss := Color("f3f1ea")
	_segel(n, Vector3(0, 2.0, mz - 0.07), Vector3(0, 0.55 + mast, mz - 0.06), baum + Vector3(0, 0.08, 0.15), 0.28, ss)
	_segel(n, Vector3(0, 1.0, bug.z - 0.12).lerp(top, 0.02), Vector3(0, bug.y, bug.z).lerp(top, 0.82), Vector3(0.35, 1.25, mz + 0.25), 0.22, ss.darkened(0.02))
	# Ruderblatt
	n.leiste(Netz.LACK, Vector3(0, 0.22, float(o["z0"]) - 0.04), Vector3(0.05, 0.85, 0.20 * 0.5), weiss)
