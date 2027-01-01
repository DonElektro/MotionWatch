extends RefCounted
## Fahrzeuge (Nr. haeuser-3, Punkt 4): Traktor mit Kabine. Masse wie actor.gd _build_tractor: Hinterräder 0,75 m bei (±0,95, 0,75), Vorderräder
## 0,42 m bei (±0,75, -1,25), Dach 2,66 m, Auspuff rechts vorn, Lampen wie fahrzeuge.gd GEO «tractor». Erfundene Form, keine Marke.

const Netz = preload("res://scripts/auto_netz.gd")
const Pkw = preload("res://scripts/auto_pkw.gd")
const DUNKEL := Color(0.13, 0.13, 0.14)
const GRAU := Color(0.27, 0.28, 0.29)
const FELGE := Color(0.80, 0.79, 0.74)          # helles Grau: Grün mit Gelb wäre die Farbe einer echten Marke


static func bauen(stufe := 2, lack := Color(0.15, 0.5, 0.2)) -> Dictionary:
	"""alles ausser den Rädern: haupt, licht, schluss, blink_l, blink_r"""
	var h := Netz.new(stufe)
	var t := {"haupt": h, "licht": Netz.new(stufe), "schluss": Netz.new(stufe), "blink_l": Netz.new(stufe), "blink_r": Netz.new(stufe)}
	_haube(h, t["licht"], lack)
	_unterbau(h, lack)
	_kabine(h, lack)
	if stufe > 0:
		_innen(h)
	_heck(h, t, lack)
	return t


static func _haube(h: Netz, licht: Netz, lack: Color) -> void:
	# Motorhaube: hinten breit und hoch, vorn abfallend mit runder Nase
	var rr := []
	for e in [[0.16, 0.44, 1.10, 0.36, 5.0], [-0.3, 0.435, 1.10, 0.355, 5.0], [-0.8, 0.42, 1.085, 0.345, 4.6], [-1.2, 0.405, 1.065, 0.33, 4.4], [-1.45, 0.39, 1.045, 0.315, 4.2],
			[-1.58, 0.37, 1.03, 0.295, 4.0], [-1.66, 0.345, 1.02, 0.27, 3.8], [-1.70, 0.31, 1.01, 0.24, 3.6], [-1.715, 0.27, 1.005, 0.205, 3.4]]:
		rr.append([Vector3(0, e[2], e[0]), e[1], e[3], e[4]])
	h.schlauch("lack", rr, h.seg(40, 24, 14), lack)
	h.polster("matt", Vector3(0, 0.99, -1.69), Vector3(0.46, 0.42, 0.06), 0.028, DUNKEL)                       # Kühlergitter
	if h.stufe > 0:
		for i in range(7):
			h.polster("matt", Vector3(0, 0.84 + 0.05 * i, -1.722), Vector3(0.42, 0.014, 0.012), 0.005, GRAU)
		h.polster("lack", Vector3(0, 1.0, -1.725), Vector3(0.05, 0.40, 0.022), 0.01, lack)
		for s: float in [-1.0, 1.0]:                                # Lüftungsschlitze und Zierstreifen
			h.polster("matt", Vector3(0.408 * s, 1.07, -1.02), Vector3(0.02, 0.26, 0.56), 0.009, DUNKEL, Basis(Vector3.UP, 0.04 * s))
			for i in range(6):
				h.polster("matt", Vector3(0.416 * s, 0.97 + 0.04 * i, -1.02), Vector3(0.014, 0.014, 0.52), 0.006, GRAU, Basis(Vector3.UP, 0.04 * s) * Basis(Vector3.BACK, 0.5 * s))
			h.polster("lack", Vector3(0.438 * s, 1.27, -0.28), Vector3(0.012, 0.045, 0.72), 0.005, Color(0.92, 0.9, 0.84), Basis(Vector3.UP, 0.02 * s))
		h.polster("lack", Vector3(0, 1.440, -0.55), Vector3(0.24, 0.03, 1.25), 0.014, lack, Basis(Vector3.RIGHT, -0.035))
	for s: float in [-1.0, 1.0]:                                    # Scheinwerfer
		h.polster("glanz", Vector3(0.335 * s, 1.20, -1.625), Vector3(0.17, 0.13, 0.10), 0.03, DUNKEL, Basis(Vector3.UP, -0.35 * s))
		licht.polster("glanz", Vector3(0.345 * s, 1.20, -1.675), Vector3(0.13, 0.09, 0.02), 0.009, Color(1, 1, 0.94), Basis(Vector3.UP, -0.35 * s))
	# Auspuff: Topf, Rohr, Klappe
	var ax := 0.35
	h.dreh("matt", [[1.35, 0.0], [1.35, 0.045], [1.43, 0.05], [1.47, 0.068], [1.86, 0.068], [1.90, 0.045]], h.seg(16, 12, 7), _hoch(ax, -1.2), Color(0.16, 0.16, 0.165))
	h.dreh("chrom", [[1.88, 0.036], [2.46, 0.036], [2.50, 0.038], [2.50, 0.03], [2.40, 0.03]], h.seg(14, 10, 6), _hoch(ax, -1.2), Color(0.6, 0.6, 0.62))
	h.rohr("matt", [Vector3(-0.3, 1.38, -0.95), Vector3(-0.3, 1.62, -0.95)], 0.045, DUNKEL, 12, 1)                  # Luftansaugung
	h.dreh("matt", [[1.60, 0.0], [1.60, 0.085], [1.66, 0.09], [1.72, 0.05], [1.73, 0.0]], h.seg(16, 10, 6), _hoch(-0.3, -0.95), DUNKEL)


static func _hoch(x: float, z: float) -> Transform3D:
	"""Drehteil stehend: seine x-Achse zeigt nach oben"""
	return Transform3D(Basis(Vector3.UP, Vector3.LEFT, Vector3.BACK), Vector3(x, 0, z))


static func _unterbau(h: Netz, lack: Color) -> void:
	# Motor und Getriebe unter der Haube, Vorderachse, Gewichte vorn, Trittstufen, Tank
	h.polster("matt", Vector3(0, 0.70, -0.75), Vector3(0.46, 0.36, 1.5), 0.05, GRAU)
	h.polster("matt", Vector3(0, 0.68, 0.45), Vector3(0.56, 0.52, 1.25), 0.07, GRAU)
	h.polster("matt", Vector3(0, 0.55, -1.3), Vector3(0.34, 0.16, 0.75), 0.03, DUNKEL)
	h.rohr("matt", [Vector3(-0.62, 0.42, -1.25), Vector3(-0.25, 0.47, -1.25), Vector3(0.25, 0.47, -1.25), Vector3(0.62, 0.42, -1.25)], [0.05, 0.075, 0.075, 0.05], GRAU)
	h.rohr("matt", [Vector3(-0.85, 0.75, 0.75), Vector3(0.85, 0.75, 0.75)], 0.13, GRAU, 0, 1)
	for i in range(6):
		h.polster("lack", Vector3(-0.2 + 0.08 * i, 0.63, -1.79), Vector3(0.07, 0.30, 0.16), 0.025, GRAU)
	if h.stufe > 0:
		for s: float in [-1.0, 1.0]:                                  # Ölfilter, Leitungen
			h.rohr("lack", [Vector3(0.25 * s, 0.62, -0.55), Vector3(0.25 * s, 0.82, -0.55)], 0.05, Color(0.75, 0.73, 0.68) if s > 0.0 else Color(0.5, 0.12, 0.1), 12, 1)
			h.rohr("matt", [Vector3(0.24 * s, 0.7, -1.1), Vector3(0.28 * s, 0.56, -0.8), Vector3(0.26 * s, 0.6, -0.2), Vector3(0.3 * s, 0.7, 0.1)], 0.014, DUNKEL, 6)
	h.polster("matt", Vector3(0.47, 0.72, 0.02), Vector3(0.28, 0.42, 0.62), 0.07, DUNKEL)                     # Tank rechts
	for i in range(3):                                                 # Tritte links
		h.polster("matt", Vector3(-0.60 - 0.03 * (2 - i), 0.40 + 0.24 * i, -0.02), Vector3(0.24, 0.03, 0.32), 0.012, DUNKEL)
	for z: float in [-0.19, 0.15]:
		h.polster("matt", Vector3(-0.55, 0.66, z), Vector3(0.03, 0.56, 0.03), 0.01, DUNKEL)


static func _bogen(h: Netz, st: String, m: Vector3, r: float, x0: float, x1: float, a0: float, a1: float, dick: float, col: Color) -> void:
	"""ein Kotflügel um das Rad bei m: von Winkel a0 bis a1 (0 = vorn, PI/2 = oben)"""
	var n := h.seg(18, 12, 7)
	var ringe := []
	for i in range(n + 1):
		var a := lerpf(a0, a1, float(i) / n)
		var d := Vector3(0, sin(a), -cos(a))
		var l := Vector3(0, cos(a), sin(a))
		ringe.append([Vector3((x0 + x1) / 2.0, m.y, m.z) + d * r, absf(x1 - x0) / 2.0, dick / 2.0, 6.0, Basis(Vector3.RIGHT, d, Vector3.RIGHT.cross(d))])
		if l.is_zero_approx():
			break
	h.schlauch(st, ringe, h.seg(20, 12, 8), col)


static func _kabine(h: Netz, lack: Color) -> void:
	for s: float in [-1.0, 1.0]:
		_bogen(h, "lack", Vector3(0, 0.75, 0.75), 0.835, 0.60 * s, 1.17 * s, 0.30, 2.75, 0.035, lack)
		_bogen(h, "matt", Vector3(0, 0.42, -1.25), 0.475, 0.61 * s, 0.90 * s, 0.55, 2.5, 0.022, DUNKEL)
		# Innenseite des Kotflügels bis zum Kabinenboden
		var u := PackedVector2Array()
		for i in range(13):
			var a := lerpf(0.30, 2.75, i / 12.0)
			u.append(Vector2(-cos(a), sin(a)) * 0.83 + Vector2(0.75, 0.75))
		h.platte("lack", u, 0.02, Transform3D(Basis(Vector3(0, 0, 1), Vector3.UP, Vector3.LEFT), Vector3(0.61 * s, 0, 0)), lack.darkened(0.1))
	h.polster("matt", Vector3(0, 0.95, 0.62), Vector3(1.24, 0.12, 1.16), 0.03, DUNKEL)                     # Boden
	h.polster("lack", Vector3(0, 1.18, 0.09), Vector3(1.0, 0.44, 0.07), 0.03, lack)                          # Stirnwand
	# Säulen: [unten, oben] vorn, Mitte, hinten
	var vu := Vector3(0.575, 0.98, 0.09)
	var vo := Vector3(0.545, 2.56, 0.16)
	var hu := Vector3(0.575, 1.35, 1.24)
	var ho := Vector3(0.545, 2.56, 1.16)
	var mu := Vector3(0.59, 1.0, 0.70)
	var mo := Vector3(0.555, 2.56, 0.68)
	for s: float in [-1.0, 1.0]:
		var sp := Vector3(s, 1, 1)
		for p in [[vu, vo], [mu, mo], [hu, ho]]:
			h.rohr("lack", [p[0] * sp, ((p[0] as Vector3).lerp(p[1], 0.5) + Vector3(0.012, 0, 0)) * sp, p[1] * sp], 0.028, DUNKEL, h.seg(10, 7, 5), 2)
		h.rohr("lack", [vo * sp, mo * sp, ho * sp], 0.03, DUNKEL, h.seg(10, 7, 5), 1)
		h.rohr("lack", [hu * sp, Vector3(0.585, 1.56, 0.95) * sp, Vector3(0.59, 1.58, 0.70) * sp], 0.022, DUNKEL, h.seg(8, 6, 4), 2)
		_scheibe(h, vu * sp, mu * sp, mo * sp, vo * sp, Vector3(s, 0, 0))
		_scheibe(h, Vector3(0.59, 1.58, 0.70) * sp, hu * sp + Vector3(0, 0.10, 0), ho * sp, mo * sp, Vector3(s, 0, 0))
		if h.stufe > 0:                                              # Türgriff, Haltestange
			h.polster("matt", Vector3(0.61 * s, 1.35, 0.60), Vector3(0.03, 0.04, 0.13), 0.012, DUNKEL)
			h.rohr("chrom", [Vector3(0.60 * s, 1.15, 0.13), Vector3(0.645 * s, 1.20, 0.13), Vector3(0.64 * s, 1.75, 0.15), Vector3(0.59 * s, 1.80, 0.15)], 0.011, Color(0.6, 0.6, 0.62), 8, 2)
	_scheibe(h, Vector3(-0.575, 1.40, 0.09), Vector3(0.575, 1.40, 0.09), vo, vo * Vector3(-1, 1, 1), Vector3(0, 0, -1))
	_scheibe(h, hu * Vector3(-1, 1, 1), hu, ho, ho * Vector3(-1, 1, 1), Vector3(0, 0, 1))
	h.rohr("lack", [vo, vo * Vector3(-1, 1, 1)], 0.03, DUNKEL, h.seg(10, 7, 5), 1)
	h.rohr("lack", [ho, ho * Vector3(-1, 1, 1)], 0.03, DUNKEL, h.seg(10, 7, 5), 1)
	h.rohr("lack", [hu, hu * Vector3(-1, 1, 1)], 0.03, DUNKEL, h.seg(10, 7, 5), 1)
	h.polster("lack", Vector3(0, 1.13, 1.235), Vector3(1.14, 0.42, 0.05), 0.02, lack)
	# Dach mit Überstand, Arbeitslampen, Drehlicht
	h.polster("lack", Vector3(0, 2.615, 0.65), Vector3(1.30, 0.11, 1.30), 0.05, lack, Basis(), 0.03)
	h.polster("innen", Vector3(0, 2.55, 0.66), Vector3(1.06, 0.03, 1.0), 0.012, Color(0.6, 0.58, 0.55))
	for s: float in [-1.0, 1.0]:
		for z: float in [-0.015, 1.315]:
			h.polster("matt", Vector3(0.47 * s, 2.60, z), Vector3(0.17, 0.085, 0.05), 0.02, DUNKEL)
			h.polster("glanz", Vector3(0.47 * s, 2.60, z + 0.022 * signf(z - 0.5)), Vector3(0.145, 0.06, 0.016), 0.007, Color(0.82, 0.85, 0.87))
	h.dreh("matt", [[2.66, 0.055], [2.685, 0.055], [2.685, 0.055], [2.685, 0.0]], h.seg(16, 10, 6), _hoch(0, 0.65), DUNKEL)
	h.dreh("glanz", [[2.685, 0.046], [2.745, 0.043], [2.765, 0.03], [2.772, 0.0]], h.seg(16, 10, 6), _hoch(0, 0.65), Color(0.98, 0.52, 0.06))
	if h.stufe > 0:                                                  # Spiegel an Armen, Wischer
		for s: float in [-1.0, 1.0]:
			h.rohr("matt", [Vector3(0.56 * s, 2.25, 0.13), Vector3(0.72 * s, 2.28, -0.02), Vector3(0.83 * s, 2.22, -0.06)], 0.012, DUNKEL, 7)
			h.polster("matt", Vector3(0.84 * s, 2.06, -0.06), Vector3(0.17, 0.30, 0.05), 0.024, DUNKEL, Basis(Vector3.UP, 0.15 * s))
			h.polster("chrom", Vector3(0.84 * s, 2.06, -0.036), Vector3(0.14, 0.26, 0.012), 0.005, Color(0.75, 0.8, 0.85), Basis(Vector3.UP, 0.15 * s))
		h.rohr("matt", [Vector3(0.05, 1.44, 0.065), Vector3(-0.3, 1.86, 0.085)], 0.009, DUNKEL, 6, 1)


static func _scheibe(h: Netz, a: Vector3, b: Vector3, c: Vector3, d: Vector3, n: Vector3) -> void:
	if h.stufe == 0:
		h.viereck("glanz", a, b, c, d, n, Color(0.15, 0.2, 0.25))
	else:
		h.viereck("glas", a, b, c, d, n, Color.WHITE)


static func _innen(h: Netz) -> void:
	Pkw.sitz(h, Vector3(0, 1.43, 0.72), 0.5, Color(0.22, 0.22, 0.24), Color(0.36, 0.36, 0.37), 0.50, 0.14)
	h.polster("innen", Vector3(0, 1.17, 0.74), Vector3(0.34, 0.34, 0.36), 0.05, DUNKEL)
	h.polster("innen", Vector3(0, 1.33, 0.17), Vector3(0.46, 0.34, 0.14), 0.05, GRAU)                         # Armaturen
	h.polster("glanz", Vector3(0, 1.50, 0.205), Vector3(0.32, 0.12, 0.03), 0.012, Color(0.04, 0.06, 0.07), Basis(Vector3.RIGHT, -0.7))
	for x: float in [-0.08, 0.08]:
		h.dreh("glanz", [[0.0, 0.042], [0.006, 0.042], [0.006, 0.0]], 16, Transform3D(Basis(Vector3(0, sin(0.7), cos(0.7)), Vector3.RIGHT, Vector3(0, sin(0.7), cos(0.7)).cross(Vector3.RIGHT)), Vector3(x, 1.512, 0.224)), Color(0.85, 0.85, 0.82))
	Pkw.lenkrad(h, Vector3(0, 1.60, 0.38), 0.19, 0.95, Vector3(0, 1.36, 0.20))
	h.polster("innen", Vector3(0.36, 1.30, 0.75), Vector3(0.18, 0.5, 0.6), 0.05, DUNKEL)                     # Bedienpult rechts mit Hebeln
	for i in range(4):
		var z := 0.56 + 0.11 * i
		h.rohr("alu", [Vector3(0.36, 1.54, z), Vector3(0.355, 1.66, z - 0.03)], 0.007, Color(0.6, 0.6, 0.62), 6, 1)
		h.polster("lack", Vector3(0.355, 1.675, z - 0.032), Vector3(0.035, 0.05, 0.035), 0.016, [Color(0.1, 0.1, 0.1), Color(0.75, 0.15, 0.1), Color(0.85, 0.65, 0.1), Color(0.1, 0.1, 0.1)][i])
	for x: float in [-0.17, 0.13, 0.22]:                                # Pedale
		h.polster("matt", Vector3(x, 1.08, 0.22), Vector3(0.07, 0.09, 0.02), 0.008, GRAU, Basis(Vector3.RIGHT, -0.5))


static func _heck(h: Netz, t: Dictionary, lack: Color) -> void:
	for s: float in [-1.0, 1.0]:
		h.polster("matt", Vector3(0.86 * s, 1.31, 1.345), Vector3(0.30, 0.12, 0.05), 0.02, DUNKEL)               # Rücklichter am Kotflügel
		t["schluss"].polster("glanz", Vector3(0.80 * s, 1.31, 1.372), Vector3(0.12, 0.08, 0.016), 0.007, Color(0.75, 0.04, 0.03))
		t["blink_r" if s > 0.0 else "blink_l"].polster("glanz", Vector3(0.94 * s, 1.31, 1.372), Vector3(0.09, 0.08, 0.016), 0.007, Color(0.85, 0.45, 0.05))
		t["blink_r" if s > 0.0 else "blink_l"].polster("glanz", Vector3(1.10 * s, 1.55, 0.36), Vector3(0.07, 0.05, 0.03), 0.012, Color(0.85, 0.45, 0.05))
		h.rohr("matt", [Vector3(0.22 * s, 0.52, 0.95), Vector3(0.30 * s, 0.50, 1.25), Vector3(0.36 * s, 0.50, 1.55)], [0.035, 0.03, 0.03], DUNKEL, 8)      # Unterlenker
		h.rohr("matt", [Vector3(0.28 * s, 1.0, 1.12), Vector3(0.31 * s, 0.52, 1.35)], 0.016, GRAU, 6, 1)
		if h.stufe > 0:
			h.dreh("matt", [[-0.03, 0.022], [-0.03, 0.05], [0.03, 0.05], [0.03, 0.022]], 14, Transform3D(Basis(), Vector3(0.36 * s, 0.50, 1.58)), GRAU)
	h.polster("matt", Vector3(0, 0.72, 1.15), Vector3(0.42, 0.44, 0.2), 0.05, GRAU)
	h.rohr("matt", [Vector3(0, 0.95, 1.2), Vector3(0, 0.9, 1.52)], 0.022, GRAU, 8, 1)                          # Oberlenker
	h.rohr("alu", [Vector3(0, 0.62, 1.22), Vector3(0, 0.62, 1.36)], 0.025, Color(0.6, 0.6, 0.62), 10, 1)          # Zapfwelle
	h.polster("matt", Vector3(0, 0.38, 1.32), Vector3(0.1, 0.035, 0.42), 0.012, DUNKEL)                       # Anhängung
	h.polster("matt", Vector3(0, 1.0, 1.275), Vector3(0.36, 0.13, 0.02), 0.008, DUNKEL)
	h.polster("matt", Vector3(0, 1.0, 1.285), Vector3(0.33, 0.10, 0.014), 0.004, Color(0.9, 0.9, 0.88))         # Kennzeichen ohne Nummer
	h.kiste("lack", Vector3(0, 0.98, 1.2), Vector3(0.9, 0.06, 0.1), lack)


static func rad(stufe: int, r: float, breit: float, felge: float, stollen: int) -> Netz:
	"""Ackerreifen mit schrägen Stollen, tiefe Felge; +x = aussen"""
	var h := Netz.new(stufe)
	var n := h.seg(36, 24, 14)
	var b := breit / 2.0
	var gummi := Color(0.1, 0.1, 0.105)
	var tief := 0.05 * r
	h.dreh("gummi", [[-b * 0.72, felge], [-b * 0.95, lerpf(felge, r, 0.3)], [-b, lerpf(felge, r, 0.55)], [-b * 0.94, r - tief * 2.0], [-b * 0.78, r - tief],
			[0.0, r - tief * 0.75], [b * 0.78, r - tief], [b * 0.94, r - tief * 2.0], [b, lerpf(felge, r, 0.55)], [b * 0.95, lerpf(felge, r, 0.3)], [b * 0.72, felge]], n, Transform3D(), gummi)
	if stufe > 0:
		for i in range(stollen):
			for s: float in [-1.0, 1.0]:
				var w := TAU * (i + (0.25 if s > 0.0 else -0.25)) / stollen
				var ringe := []
				for k in range(4):                                     # von der Mitte schräg nach aussen und über die Schulter
					var q := float(k) / 3.0
					var x := s * lerpf(-0.06, 1.0, minf(1.0, q * 1.15)) * b * 0.95
					var ww := w + q * 0.30 * (0.42 / r + 0.45) * 0.75
					var d := Vector3(0, cos(ww), sin(ww))
					var rr: float = r - tief * 0.55 - (0.0 if k < 3 else tief * 1.9)
					var vor := Vector3(0, -d.z, d.y)
					ringe.append([Vector3(x, 0, 0) + d * rr, r * 0.036, tief * 0.55, 5.0, Basis(vor, d, vor.cross(d))])
				h.schlauch("gummi", ringe, 8 if stufe > 1 else 6, gummi)
	h.dreh("lack", [[b * 0.72, felge * 1.03], [b * 0.80, felge * 1.02], [b * 0.80, felge * 0.95], [b * 0.66, felge * 0.90], [b * 0.1, felge * 0.84], [b * 0.1, felge * 0.84], [b * 0.1, felge * 0.72],
			[b * 0.42, felge * 0.42], [b * 0.42, felge * 0.42], [b * 0.42, 0.0]], n, Transform3D(), FELGE)
	h.dreh("lack", [[-b * 0.1, 0.0], [-b * 0.1, felge * 0.5], [-b * 0.3, felge * 0.86], [-b * 0.80, felge * 0.95], [-b * 0.80, felge * 1.02], [-b * 0.72, felge * 1.03]], n, Transform3D(), FELGE.darkened(0.3))
	h.dreh("matt", [[b * 0.42, felge * 0.24], [b * 0.66, felge * 0.21], [b * 0.72, felge * 0.14], [b * 0.72, 0.0]], h.seg(16, 10, 6), Transform3D(), GRAU)
	if stufe > 0:
		for i in range(8):
			var a := TAU * i / 8.0
			h.dreh("alu", [[b * 0.4, 0.016], [b * 0.50, 0.016], [b * 0.50, 0.016], [b * 0.50, 0.0]], 6, Transform3D(Basis(), Vector3(0, cos(a), sin(a)) * felge * 0.33), Color(0.55, 0.55, 0.57))
	return h


static func raeder(stufe := 2) -> Array:
	"""[[Netz, Lage], …]: hinten, hinten, vorn, vorn"""
	var gross := rad(stufe, 0.75, 0.45, 0.42, 18)
	var klein := rad(stufe, 0.42, 0.30, 0.22, 14)
	var out := []
	for e in [[gross, 0.90, 0.75, 0.75], [klein, 0.75, 0.42, -1.25]]:
		for s: float in [1.0, -1.0]:
			out.append([e[0], Transform3D(Basis(Vector3.UP, 0.0 if s > 0.0 else PI), Vector3(float(e[1]) * s, e[2], e[3]))])
	return out


static func parkiert(stufe := 2, lack := Color(0.15, 0.5, 0.2)) -> Netz:
	var a := Netz.new(stufe)
	var t := bauen(stufe, lack)
	for k: String in t:
		a.dazu(t[k])
	for r: Array in raeder(stufe):
		a.dazu(r[0], r[1])
	return a
