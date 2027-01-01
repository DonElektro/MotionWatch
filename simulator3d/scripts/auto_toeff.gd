extends RefCounted
## Fahrzeuge (Nr. haeuser-3, Punkt 4): Töff mit oder ohne Fahrer. Masse wie actor.gd _build_moto: Räder 0,32 m bei z ±0,72, Lenker auf 1,05 m,
## Helm oben auf 1,70 m. Erfundene Form, keine Marke. Teile: haupt, licht, schluss, blink_l, blink_r, fahrer.

const Netz = preload("res://scripts/auto_netz.gd")
const DUNKEL := Color(0.10, 0.10, 0.11)
const GRAU := Color(0.33, 0.34, 0.35)
const CHROM := Color(0.68, 0.69, 0.71)


static func bauen(stufe := 2, lack := Color(0.8, 0.1, 0.1), mit_fahrer := true) -> Dictionary:
	var h := Netz.new(stufe)
	var t := {"haupt": h, "licht": Netz.new(stufe), "schluss": Netz.new(stufe), "blink_l": Netz.new(stufe), "blink_r": Netz.new(stufe)}
	_rahmen(h, lack, mit_fahrer)
	_motor(h)
	_front(h, t, lack)
	_heck(h, t, lack)
	if mit_fahrer:
		t["fahrer"] = fahrer(stufe)
	return t


static func _rahmen(h: Netz, lack: Color, faehrt: bool) -> void:
	# Tank: hinten schmal zwischen den Knien, vorn breit und hoch
	var rr := []
	for e in [[0.13, 0.055, 0.80, 0.05], [0.10, 0.085, 0.80, 0.075], [0.02, 0.11, 0.81, 0.10], [-0.10, 0.145, 0.825, 0.125], [-0.22, 0.165, 0.835, 0.135], [-0.32, 0.16, 0.835, 0.125], [-0.39, 0.13, 0.83, 0.10], [-0.43, 0.085, 0.825, 0.065], [-0.445, 0.04, 0.82, 0.03]]:
		rr.append([Vector3(0, e[2], e[0]), e[1], e[3], 2.6])
	h.schlauch("lack", rr, h.seg(28, 18, 10), lack)
	h.dreh("chrom", [[0.945, 0.04], [0.965, 0.04], [0.970, 0.034], [0.970, 0.0]], h.seg(16, 10, 6), Transform3D(Basis(Vector3.UP, Vector3.LEFT, Vector3.BACK), Vector3(0, 0, -0.2)), CHROM)
	# Sitzbank mit Stufe und Höcker
	rr = []
	for e in [[0.06, 0.07, 0.80, 0.03], [0.10, 0.10, 0.80, 0.045], [0.20, 0.135, 0.79, 0.05], [0.32, 0.14, 0.795, 0.055], [0.40, 0.125, 0.825, 0.06], [0.52, 0.115, 0.85, 0.05], [0.62, 0.09, 0.865, 0.035], [0.65, 0.06, 0.865, 0.02]]:
		rr.append([Vector3(0, e[2], e[0]), e[1], e[3], 3.0])
	h.schlauch("leder", rr, h.seg(22, 14, 8), DUNKEL)
	rr = []
	for e in [[0.16, 0.10, 0.73, 0.045], [0.34, 0.12, 0.755, 0.05], [0.54, 0.105, 0.80, 0.045], [0.70, 0.075, 0.835, 0.035], [0.76, 0.05, 0.845, 0.022]]:
		rr.append([Vector3(0, e[2], e[0]), e[1], e[3], 2.8])
	h.schlauch("lack", rr, h.seg(22, 14, 8), lack)
	# Rahmen, Schwinge, Federbeine, Seitendeckel
	for s: float in [-1.0, 1.0]:
		h.rohr("lack", [Vector3(0.03 * s, 0.86, -0.46), Vector3(0.10 * s, 0.70, -0.30), Vector3(0.115 * s, 0.62, 0.02), Vector3(0.10 * s, 0.45, 0.17)], 0.021, DUNKEL, 9)
		h.rohr("lack", [Vector3(0.03 * s, 0.80, -0.47), Vector3(0.09 * s, 0.50, -0.36), Vector3(0.10 * s, 0.27, -0.24), Vector3(0.10 * s, 0.26, 0.10), Vector3(0.10 * s, 0.42, 0.18)], 0.017, DUNKEL, 8)
		h.rohr("lack", [Vector3(0.11 * s, 0.60, 0.05), Vector3(0.10 * s, 0.72, 0.36), Vector3(0.07 * s, 0.79, 0.62)], 0.014, DUNKEL, 8)
		h.rohr("lack", [Vector3(0.10 * s, 0.40, 0.15), Vector3(0.095 * s, 0.355, 0.45), Vector3(0.095 * s, 0.32, 0.74)], [0.026, 0.022, 0.018], GRAU, 9)
		h.rohr("chrom", [Vector3(0.12 * s, 0.37, 0.60), Vector3(0.115 * s, 0.70, 0.43)], 0.013, CHROM, 8, 1)
		if h.stufe > 0:
			var feder := []                                          # die Feder als Wendel
			var a := Vector3(0.12 * s, 0.42, 0.575)
			var b := Vector3(0.1165 * s, 0.65, 0.455)
			for i in range(49 if h.stufe > 1 else 25):
				var q := i / (48.0 if h.stufe > 1 else 24.0)
				var w := TAU * 6.0 * q
				feder.append(a.lerp(b, q) + Vector3(cos(w), 0, sin(w)) * 0.028)
			h.schlauch("lack", Netz.lauf(feder, 0.006, 1), 5, lack.darkened(0.1), false)
		h.polster("matt", Vector3(0.105 * s, 0.63, 0.17), Vector3(0.035, 0.17, 0.24), 0.017, DUNKEL, Basis(Vector3.RIGHT, -0.15))
		h.rohr("matt", [Vector3(0.10 * s, 0.33, 0.10), Vector3(0.24 * s, 0.33, 0.10)], 0.013, GRAU, 8, 1)          # Fussrasten
		h.polster("gummi", Vector3(0.235 * s, 0.335, 0.10), Vector3(0.10, 0.026, 0.035), 0.012, DUNKEL)
	h.polster("matt", Vector3(0.105, 0.345, 0.42), Vector3(0.03, 0.05, 0.50), 0.014, DUNKEL, Basis(Vector3.RIGHT, 0.10))          # Kettenschutz
	h.rohr("matt", [Vector3(-0.10, 0.29, 0.02), Vector3(-0.13, 0.24, 0.20), Vector3(-0.14, 0.25, 0.36)] if faehrt else
			[Vector3(-0.10, 0.29, 0.02), Vector3(-0.17, 0.16, 0.10), Vector3(-0.235, 0.01, 0.17)], 0.011, GRAU, 7)                        # Seitenständer


static func _motor(h: Netz) -> void:
	h.polster("alu", Vector3(0, 0.39, -0.05), Vector3(0.25, 0.20, 0.40), 0.06, GRAU)                          # Kurbelgehäuse
	for s: float in [-1.0, 1.0]:
		h.dreh("alu", [[0.10, 0.085], [0.145, 0.082], [0.16, 0.065], [0.163, 0.0]], h.seg(20, 14, 8), Transform3D(Basis(Vector3.UP, 0.0 if s > 0.0 else PI), Vector3(0, 0.40, 0.03 if s > 0.0 else -0.10)), Color(0.45, 0.46, 0.47))
	var b := Basis(Vector3.RIGHT, -0.30)                          # Zylinder leicht nach vorn, mit Kühlrippen
	var m := Vector3(0, 0.46, -0.10)
	h.polster("alu", m + b * Vector3(0, 0.10, 0), Vector3(0.17, 0.20, 0.15), 0.03, GRAU.darkened(0.2), b)
	for i in range(7 if h.stufe > 1 else 4):
		var k := i / (6.0 if h.stufe > 1 else 3.0)
		h.polster("alu", m + b * Vector3(0, 0.035 + 0.155 * k, 0), Vector3(0.235, 0.009, 0.205), 0.004, Color(0.48, 0.49, 0.50), b)
	h.polster("alu", m + b * Vector3(0, 0.215, 0), Vector3(0.24, 0.045, 0.19), 0.02, Color(0.42, 0.43, 0.44), b)
	# Auspuff: Krümmer vorn herunter, unter dem Motor durch, Topf rechts hinten
	h.rohr("chrom", [Vector3(0.05, 0.57, -0.24), Vector3(0.075, 0.50, -0.34), Vector3(0.11, 0.32, -0.34), Vector3(0.14, 0.235, -0.18), Vector3(0.16, 0.25, 0.10), Vector3(0.175, 0.32, 0.30)], 0.021, CHROM, h.seg(12, 8, 6), 5)
	var d := Vector3(0.02, 0.105, 0.50).normalized()
	var a := Vector3(0.18, 0.335, 0.30)
	h.schlauch("chrom", [[a - d * 0.05, 0.022, 0.022], [a, 0.046, 0.05], [a + d * 0.03, 0.05, 0.056], [a + d * 0.42, 0.054, 0.062], [a + d * 0.46, 0.045, 0.052], [a + d * 0.465, 0.028, 0.03], [a + d * 0.40, 0.024, 0.026]].map(
			func(r: Array) -> Array: return [r[0], r[1], r[2], 2.2, Basis(Vector3.UP.cross(d).normalized(), d.cross(Vector3.UP.cross(d).normalized()), d)]), h.seg(18, 12, 8), CHROM.darkened(0.15))


static func _front(h: Netz, t: Dictionary, lack: Color) -> void:
	var achse := Vector3(0, 0.32, -0.72)
	var kopf := Vector3(0, 0.98, -0.475)
	var d := (kopf - achse).normalized()
	for s: float in [-1.0, 1.0]:
		var x := Vector3(0.092 * s, 0, 0)
		h.rohr("chrom", [achse + x + d * 0.22, kopf + x + d * 0.04], 0.017, CHROM, h.seg(12, 8, 6), 1)
		h.rohr("lack", [achse + x - d * 0.03, achse + x + d * 0.30], 0.027, DUNKEL, h.seg(12, 8, 6), 1)
		# Lenker, Griffe, Hebel, Spiegel
		h.rohr("matt", [kopf + Vector3(0.05 * s, 0.05, 0), kopf + Vector3(0.14 * s, 0.085, 0.01), kopf + Vector3(0.24 * s, 0.085, 0.05), kopf + Vector3(0.37 * s, 0.07, 0.10)], 0.012, DUNKEL, 9)
		h.rohr("gummi", [kopf + Vector3(0.26 * s, 0.084, 0.056), kopf + Vector3(0.375 * s, 0.07, 0.10)], 0.018, DUNKEL, 10, 1)
		if h.stufe > 0:
			h.rohr("alu", [kopf + Vector3(0.22 * s, 0.07, 0.02), kopf + Vector3(0.27 * s, 0.065, 0.0), kopf + Vector3(0.37 * s, 0.055, 0.04)], 0.006, CHROM, 6)
			h.rohr("matt", [kopf + Vector3(0.21 * s, 0.09, 0.03), kopf + Vector3(0.25 * s, 0.19, 0.01), kopf + Vector3(0.30 * s, 0.23, 0.01)], 0.006, DUNKEL, 6)
		var sp := kopf + Vector3(0.325 * s, 0.245, 0.01)
		h.schlauch("matt", [[sp + Vector3(0, 0, -0.022), 0.03, 0.02], [sp + Vector3(0, 0, -0.012), 0.056, 0.038], [sp + Vector3(0, 0, 0.008), 0.06, 0.042]], h.seg(18, 12, 8), DUNKEL)
		h.schlauch("chrom", [[sp + Vector3(0, 0, 0.0085), 0.054, 0.036], [sp + Vector3(0, 0, 0.010), 0.053, 0.035]], h.seg(18, 12, 8), Color(0.75, 0.8, 0.85))
		t["blink_r" if s > 0.0 else "blink_l"].polster("glanz", Vector3(0.185 * s, 0.84, -0.60), Vector3(0.06, 0.04, 0.05), 0.018, Color(0.85, 0.45, 0.05))
		h.rohr("matt", [Vector3(0.08 * s, 0.84, -0.58), Vector3(0.16 * s, 0.84, -0.60)], 0.008, DUNKEL, 6, 1)
	for k: float in [0.53, 0.68]:                                       # Gabelbrücken
		h.polster("alu", achse + d * k, Vector3(0.24, 0.035, 0.07), 0.015, GRAU)
	# Schutzblech vorn: schmaler Bogen dicht am Rad
	var ringe := []
	for i in range(h.seg(15, 10, 7)):
		var w := lerpf(0.75, 2.75, float(i) / (h.seg(15, 10, 7) - 1))
		var q := Vector3(0, sin(w), -cos(w))
		ringe.append([achse + q * 0.352, 0.066, 0.011, 2.4, Basis(Vector3.RIGHT, q, Vector3.RIGHT.cross(q))])
	h.schlauch("lack", ringe, h.seg(14, 10, 6), lack)
	# Scheinwerfer rund, Instrument
	var l := Vector3(0, 0.87, -0.62)
	h.dreh("lack", [[-0.10, 0.0], [-0.095, 0.04], [-0.06, 0.080], [0.0, 0.098], [0.055, 0.102]], h.seg(24, 16, 10), Transform3D(Basis(Vector3.UP, PI / 2.0), l), DUNKEL)
	h.dreh("chrom", [[0.05, 0.103], [0.07, 0.104], [0.078, 0.098], [0.07, 0.088]], h.seg(24, 16, 10), Transform3D(Basis(Vector3.UP, PI / 2.0), l), CHROM)
	t["licht"].dreh("glanz", [[0.066, 0.090], [0.082, 0.06], [0.088, 0.03], [0.090, 0.0]], h.seg(24, 16, 10), Transform3D(Basis(Vector3.UP, PI / 2.0), l), Color(1, 1, 0.95))
	var ib := Basis(Vector3(0, cos(0.55), sin(0.55)), Vector3.RIGHT, Vector3(0, cos(0.55), sin(0.55)).cross(Vector3.RIGHT))
	h.dreh("matt", [[-0.04, 0.02], [0.0, 0.044], [0.018, 0.046], [0.022, 0.041], [0.015, 0.039]], h.seg(20, 14, 8), Transform3D(ib, Vector3(0, 1.045, -0.525)), DUNKEL)
	h.dreh("glanz", [[0.016, 0.040], [0.016, 0.0]], h.seg(20, 14, 8), Transform3D(ib, Vector3(0, 1.045, -0.525)), Color(0.82, 0.83, 0.80))


static func _heck(h: Netz, t: Dictionary, lack: Color) -> void:
	var ringe := []
	var achse := Vector3(0, 0.32, 0.72)
	for i in range(h.seg(13, 9, 6)):
		var w := lerpf(1.25, 2.55, float(i) / (h.seg(13, 9, 6) - 1))
		var q := Vector3(0, sin(w), -cos(w))
		ringe.append([achse + q * 0.37, 0.075, 0.010, 2.6, Basis(Vector3.RIGHT, q, Vector3.RIGHT.cross(q))])
	h.schlauch("matt", ringe, h.seg(14, 10, 6), DUNKEL)
	h.polster("matt", Vector3(0, 0.77, 0.77), Vector3(0.05, 0.14, 0.03), 0.012, DUNKEL, Basis(Vector3.RIGHT, 0.3))
	h.polster("glanz", Vector3(0, 0.835, 0.775), Vector3(0.13, 0.055, 0.05), 0.02, DUNKEL)
	t["schluss"].polster("glanz", Vector3(0, 0.835, 0.798), Vector3(0.11, 0.038, 0.016), 0.007, Color(0.75, 0.04, 0.03))
	h.polster("matt", Vector3(0, 0.66, 0.95), Vector3(0.19, 0.15, 0.012), 0.004, DUNKEL, Basis(Vector3.RIGHT, 0.25))
	h.polster("matt", Vector3(0, 0.66, 0.957), Vector3(0.175, 0.135, 0.010), 0.004, Color(0.9, 0.9, 0.88), Basis(Vector3.RIGHT, 0.25))           # ohne Nummer
	h.rohr("matt", [Vector3(0, 0.73, 0.78), Vector3(0, 0.72, 0.93)], 0.014, DUNKEL, 7, 1)
	for s: float in [-1.0, 1.0]:
		h.rohr("matt", [Vector3(0.03 * s, 0.76, 0.78), Vector3(0.12 * s, 0.76, 0.79)], 0.008, DUNKEL, 6, 1)
		t["blink_r" if s > 0.0 else "blink_l"].polster("glanz", Vector3(0.145 * s, 0.76, 0.79), Vector3(0.06, 0.04, 0.05), 0.018, Color(0.85, 0.45, 0.05))


static func rad(stufe: int, breit: float, scheibe_s: float) -> Netz:
	"""runder Reifen, schmale Felge, Speichen, gelochte Bremsscheibe"""
	var h := Netz.new(stufe)
	var n := h.seg(40, 26, 14)
	var b := breit / 2.0
	h.dreh("gummi", [[-b * 0.62, 0.222], [-b * 0.95, 0.245], [-b, 0.265], [-b * 0.86, 0.295], [-b * 0.5, 0.313], [0.0, 0.32], [b * 0.5, 0.313], [b * 0.86, 0.295], [b, 0.265], [b * 0.95, 0.245], [b * 0.62, 0.222]], n, Transform3D(), DUNKEL)
	for s: float in [-1.0, 1.0]:
		var pr := [[s * b * 0.62, 0.228], [s * b * 0.66, 0.218], [s * b * 0.45, 0.206], [0.0, 0.203]]
		if s < 0.0:                                                  # immer von aussen rechts nach links: dann zeigt das Bett zur Achse
			pr.reverse()
		h.dreh("alu", pr, n, Transform3D(), Color(0.20, 0.20, 0.21))
	h.dreh("alu", [[-0.055, 0.0], [-0.055, 0.034], [-0.03, 0.045], [0.03, 0.045], [0.055, 0.034], [0.055, 0.0]], h.seg(16, 10, 6), Transform3D(), GRAU)
	for i in range(h.seg(10, 10, 5)):                                    # Gussspeichen, paarweise
		var w := TAU * (i / 2) / 5.0 + (0.17 if i % 2 == 0 else -0.17)
		var w0 := TAU * (i / 2) / 5.0
		var d0 := Vector3(0, cos(w0), sin(w0))
		var d1 := Vector3(0, cos(w), sin(w))
		var q := Vector3(0, -d1.z, d1.y)
		h.schlauch("alu", [[d0 * 0.035, 0.014, 0.020, 3.0, Basis(q, Vector3.RIGHT, q.cross(Vector3.RIGHT))], [d0.lerp(d1, 0.5) * 0.12, 0.011, 0.016, 3.0, Basis(q, Vector3.RIGHT, q.cross(Vector3.RIGHT))],
				[d1 * 0.208, 0.010, 0.014, 3.0, Basis(q, Vector3.RIGHT, q.cross(Vector3.RIGHT))]], 8, Color(0.20, 0.20, 0.21), false)
	if stufe > 0:
		var bs := [[0.066, 0.085], [0.066, 0.145], [0.066, 0.145], [0.071, 0.145], [0.071, 0.145], [0.071, 0.085]]
		h.dreh("chrom", bs, h.seg(30, 20, 10), Transform3D(Basis(Vector3.UP, 0.0 if scheibe_s > 0.0 else PI), Vector3.ZERO), Color(0.58, 0.58, 0.6))
		for i in range(5):
			var a := TAU * i / 5.0
			h.rohr("matt", [Vector3(scheibe_s * 0.05, cos(a) * 0.03, sin(a) * 0.03), Vector3(scheibe_s * 0.066, cos(a) * 0.095, sin(a) * 0.095)], 0.009, DUNKEL, 6, 1)
	return h


static func raeder(stufe := 2) -> Array:
	return [[rad(stufe, 0.115, -1.0), Transform3D(Basis(), Vector3(0, 0.32, -0.72))], [rad(stufe, 0.145, -1.0), Transform3D(Basis(), Vector3(0, 0.32, 0.72))]]


static func fahrer(stufe: int, jacke := Color(0.17, 0.18, 0.20), helm := Color(0.88, 0.88, 0.86)) -> Netz:
	"""sitzt leicht vorgebeugt, Hände am Lenker, Füsse auf den Rasten"""
	var h := Netz.new(stufe)
	var n := h.seg(18, 12, 8)
	var hose := Color(0.15, 0.17, 0.22)
	var streif := Color(0.72, 0.73, 0.74)
	var r := []
	for e in [[0.84, 0.24, 0.155, 0.125], [0.92, 0.235, 0.165, 0.125], [1.04, 0.17, 0.160, 0.118], [1.18, 0.085, 0.185, 0.125], [1.29, 0.015, 0.205, 0.120], [1.36, -0.035, 0.175, 0.095], [1.405, -0.07, 0.085, 0.070], [1.44, -0.09, 0.06, 0.06]]:
		r.append([Vector3(0, e[0], e[1]), e[2], e[3], 2.5, Basis(Vector3.RIGHT, 0.5) * Basis(Vector3.RIGHT, -PI / 2.0)])
	h.schlauch("leder", r, h.seg(24, 16, 10), jacke)
	for s: float in [-1.0, 1.0]:
		h.rohr("leder", [Vector3(0.09 * s, 1.325, 0.0), Vector3(0.185 * s, 1.315, -0.01), Vector3(0.265 * s, 1.235, -0.06), Vector3(0.325 * s, 1.115, -0.16), Vector3(0.335 * s, 1.08, -0.27), Vector3(0.325 * s, 1.062, -0.36)], [0.060, 0.082, 0.070, 0.058, 0.050, 0.040], jacke, n)
		h.rohr("leder", [Vector3(0.325 * s, 1.066, -0.335), Vector3(0.322 * s, 1.064, -0.375), Vector3(0.322 * s, 1.052, -0.425)], [0.046, 0.044, 0.036], DUNKEL, n)        # Handschuh am Griff
		h.rohr("leder", [Vector3(0.095 * s, 0.875, 0.22), Vector3(0.175 * s, 0.835, 0.0), Vector3(0.205 * s, 0.765, -0.205), Vector3(0.205 * s, 0.68, -0.20), Vector3(0.20 * s, 0.55, -0.06), Vector3(0.20 * s, 0.43, 0.065)], [0.105, 0.092, 0.074, 0.068, 0.062, 0.050], hose, n)
		h.rohr("leder", [Vector3(0.20 * s, 0.55, -0.055), Vector3(0.20 * s, 0.44, 0.06), Vector3(0.20 * s, 0.395, 0.10)], [0.066, 0.058, 0.056], DUNKEL, n)                     # Stiefel
		h.schlauch("leder", [[Vector3(0.20 * s, 0.392, 0.155), 0.034, 0.030], [Vector3(0.20 * s, 0.39, 0.13), 0.046, 0.044], [Vector3(0.20 * s, 0.385, 0.05), 0.048, 0.042], [Vector3(0.20 * s, 0.375, -0.04), 0.046, 0.032], [Vector3(0.20 * s, 0.37, -0.085), 0.030, 0.020]], n, DUNKEL)
	if stufe > 0:                                                    # heller Streifen auf dem Rücken
		h.polster("matt", Vector3(0, 1.19, 0.183), Vector3(0.22, 0.035, 0.03), 0.012, streif, Basis(Vector3.RIGHT, -0.5))
	# Helm: Schale mit Kinn, darauf das Visier (dieselbe Form, 4 mm weiter aussen)
	var k := h.seg(14, 9, 6)
	var nq := h.seg(28, 18, 12)
	var sch := []
	for i in range(k + 1):
		var z := PackedVector3Array()
		for j in range(nq + 1):
			z.append(_helm(PI * i / k, TAU * j / nq, 0.0))
		sch.append(z)
	h.gitter("lack", sch, Netz.normalen(sch, HELM, true), helm)
	var v := []
	var nv := h.seg(15, 11, 7)
	for i in range(6):
		var z := PackedVector3Array()
		for j in range(nv):
			var q := lerpf(-1.0, 1.0, float(j) / (nv - 1))
			var eng := 1.0 - 0.45 * pow(absf(q), 5.0)
			z.append(_helm(PI / 2.0 - lerpf(-0.36, 0.44, i / 5.0) * eng, q * 1.3, 0.004))
		v.append(z)
	var vn := Netz.normalen(v, HELM)
	h.gitter("glanz", v, vn, Color(0.05, 0.06, 0.08))
	return h


static func parkiert(stufe := 2, lack := Color(0.8, 0.1, 0.1)) -> Netz:
	"""ohne Fahrer"""
	var a := Netz.new(stufe)
	var t := bauen(stufe, lack, false)
	for k: String in t:
		a.dazu(t[k])
	for r: Array in raeder(stufe):
		a.dazu(r[0], r[1])
	return a


const HELM := Vector3(0, 1.555, -0.135)


static func _helm(a: float, w: float, hub: float) -> Vector3:
	"""Punkt auf dem Helm: a = 0 oben … PI unten, w = 0 vorn"""
	var q := maxf(0.02, sin(a))
	var unten := clampf(-cos(a), 0.0, 1.0)
	return HELM + Vector3(sin(w) * (0.122 * pow(q, 0.8) + hub), cos(a) * (0.143 + hub * 0.5), -cos(w) * (0.148 * pow(q, 0.8 - 0.2 * unten) + hub) - 0.016 * unten)
