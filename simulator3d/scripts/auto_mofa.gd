extends RefCounted
## Fahrzeuge (Nr. haeuser-3, Punkt 4): Mofa mit tiefem Durchstieg, Pedalen und Gepäckträger, mit oder ohne Fahrer. So gross wie der Töff in
## actor.gd _build_moto (Lenker auf 1,05 m), Räder schmal mit Speichen. Erfundene Form, keine Marke.

const Netz = preload("res://scripts/auto_netz.gd")
const Toeff = preload("res://scripts/auto_toeff.gd")
const DUNKEL := Color(0.10, 0.10, 0.11)
const GRAU := Color(0.42, 0.43, 0.44)
const CHROM := Color(0.70, 0.71, 0.73)
const CREME := Color(0.88, 0.85, 0.76)
const RAD_Z := 0.68
const RAD_R := 0.31


static func bauen(stufe := 2, lack := Netz.LACK, mit_fahrer := true) -> Dictionary:
	var h := Netz.new(stufe)
	var t := {"haupt": h, "licht": Netz.new(stufe), "schluss": Netz.new(stufe), "blink_l": Netz.new(stufe), "blink_r": Netz.new(stufe)}
	var n := h.seg(12, 8, 6)
	# Rahmen: dickes Rohr vom Lenkkopf hinunter und wieder zum Sattel, hinten der Tank im Rahmen
	h.rohr("lack", [Vector3(0, 0.88, -0.465), Vector3(0, 0.70, -0.38), Vector3(0, 0.45, -0.20), Vector3(0, 0.40, 0.02), Vector3(0, 0.52, 0.18), Vector3(0, 0.72, 0.25)], [0.036, 0.042, 0.052, 0.056, 0.046, 0.034], lack, h.seg(16, 10, 7), 6)
	var tank := []
	for e in [[0.10, 0.03, 0.55, 0.04], [0.14, 0.07, 0.57, 0.08], [0.24, 0.085, 0.58, 0.10], [0.40, 0.08, 0.58, 0.095], [0.52, 0.06, 0.575, 0.07], [0.57, 0.03, 0.57, 0.035]]:
		tank.append([Vector3(0, e[2], e[0]), e[1], e[3], 3.0])
	h.schlauch("lack", tank, h.seg(22, 14, 8), lack)
	h.polster("matt", Vector3(0, 0.60, 0.33), Vector3(0.174, 0.03, 0.26), 0.01, CREME)
	h.dreh("chrom", [[0.668, 0.03], [0.69, 0.03], [0.694, 0.025], [0.694, 0.0]], n, Transform3D(Basis(Vector3.UP, Vector3.LEFT, Vector3.BACK), Vector3(0, 0, 0.40)), CHROM)
	h.rohr("chrom", [Vector3(0, 0.66, 0.235), Vector3(0, 0.79, 0.265)], 0.016, CHROM, n, 1)
	var sattel := []
	for e in [[0.06, 0.025, 0.02], [0.09, 0.04, 0.032], [0.18, 0.07, 0.038], [0.29, 0.125, 0.045], [0.37, 0.13, 0.045], [0.41, 0.09, 0.03]]:
		sattel.append([Vector3(0, 0.815 + 0.02 * float(e[0]), e[0]), e[1], e[2], 2.6])
	h.schlauch("leder", sattel, h.seg(18, 12, 8), DUNKEL)
	if stufe > 0:
		for s: float in [1.0, -1.0]:
			h.rohr("chrom", _feder(Vector3(0.07 * s, 0.715, 0.34), Vector3(0.07 * s, 0.785, 0.34), 0.018, 3.0, h.seg(24, 14, 8)), 0.004, CHROM, 4, 1)
	# Motor klein und tief, Auspuff, Kettenschutz, Pedale, Ständer
	h.polster("alu", Vector3(0, 0.33, 0.05), Vector3(0.15, 0.16, 0.26), 0.045, GRAU)
	h.dreh("alu", [[0.07, 0.085], [0.10, 0.08], [0.11, 0.06], [0.112, 0.0]], h.seg(18, 12, 8), Transform3D(Basis(Vector3.UP, PI), Vector3(0, 0.33, 0.10)), GRAU.lightened(0.15))
	for i in range(h.seg(5, 4, 2)):
		h.kiste("alu", Vector3(0, 0.335, -0.095 - 0.028 * i), Vector3(0.13, 0.12, 0.01), GRAU.lightened(0.1))
	h.polster("alu", Vector3(0, 0.335, -0.14), Vector3(0.09, 0.08, 0.16), 0.02, GRAU.darkened(0.2))
	h.rohr("chrom", [Vector3(0.03, 0.29, -0.16), Vector3(0.07, 0.235, -0.10), Vector3(0.10, 0.225, 0.10), Vector3(0.115, 0.25, 0.28)], 0.014, CHROM, n)
	h.rohr("chrom", [Vector3(0.115, 0.25, 0.26), Vector3(0.116, 0.255, 0.30), Vector3(0.12, 0.30, 0.72), Vector3(0.12, 0.303, 0.75)], [0.018, 0.032, 0.032, 0.016], CHROM.darkened(0.1), n, 2)
	h.polster("lack", Vector3(-0.085, 0.345, 0.40), Vector3(0.022, 0.075, 0.50), 0.01, lack, Basis(Vector3.RIGHT, 0.06))
	for s: float in [1.0, -1.0]:
		var v := 0.10 * s
		h.rohr("chrom", [Vector3(0.10 * s, 0.33, 0.05), Vector3(0.145 * s, 0.33 + v * 0.45, 0.05 - v * 0.9)], 0.009, CHROM, 7, 1)
		h.polster("gummi", Vector3(0.20 * s, 0.33 + v * 0.45, 0.05 - v * 0.9), Vector3(0.10, 0.022, 0.055), 0.01, DUNKEL)
		# Schwinge, Streben, Gepäckträger
		h.rohr("lack", [Vector3(0.05 * s, 0.36, 0.14), Vector3(0.07 * s, 0.33, 0.45), Vector3(0.07 * s, RAD_R, RAD_Z)], 0.014, lack.darkened(0.15), 8, 2)
		h.rohr("chrom", [Vector3(0.075 * s, RAD_R + 0.02, RAD_Z), Vector3(0.075 * s, 0.68, 0.50)], 0.012, CHROM, 8, 1)
		h.rohr("chrom", [Vector3(0.07 * s, 0.66, 0.36), Vector3(0.085 * s, 0.70, 0.50), Vector3(0.085 * s, 0.70, 0.86), Vector3(0.0, 0.70, 0.90)], 0.008, CHROM, 6, 3)
		h.rohr("chrom", [Vector3(0.085 * s, 0.70, 0.78), Vector3(0.078 * s, RAD_R + 0.02, RAD_Z + 0.01)], 0.006, CHROM, 5, 1)
		h.rohr("matt", [Vector3(0.05 * s, 0.27, 0.10), Vector3(0.10 * s, 0.17, 0.33)] if mit_fahrer else [Vector3(0.05 * s, 0.27, 0.16), Vector3(0.13 * s, 0.01, 0.24)], 0.010, GRAU, 6, 1)
	for z: float in [0.56, 0.68, 0.80]:
		h.rohr("chrom", [Vector3(-0.085, 0.70, z), Vector3(0.085, 0.70, z)], 0.006, CHROM, 5, 1)
	_front(h, t, lack, n)
	_bleche(h, lack)
	# Rücklicht, Kennzeichen ohne Nummer
	h.polster("matt", Vector3(0, 0.56, 0.985), Vector3(0.05, 0.06, 0.05), 0.015, DUNKEL)
	t["schluss"].polster("glanz", Vector3(0, 0.575, 1.012), Vector3(0.07, 0.045, 0.02), 0.009, Color(0.75, 0.04, 0.03))
	h.polster("matt", Vector3(0, 0.48, 1.0), Vector3(0.11, 0.13, 0.010), 0.004, Color(0.92, 0.80, 0.25))
	if mit_fahrer:
		t["fahrer"] = Toeff.fahrer(stufe, Color(0.20, 0.34, 0.40), Color(0.80, 0.52, 0.16))
	return t


static func _feder(a: Vector3, b: Vector3, r: float, gaenge: float, n: int) -> Array:
	var out := []
	for i in range(n + 1):
		var q := float(i) / n
		out.append(a.lerp(b, q) + Vector3(cos(TAU * gaenge * q), 0, sin(TAU * gaenge * q)) * r)
	return out


static func _front(h: Netz, t: Dictionary, lack: Color, n: int) -> void:
	var achse := Vector3(0, RAD_R, -RAD_Z)
	var kopf := Vector3(0, 0.98, -0.475)
	h.rohr("lack", [Vector3(0, 0.74, -0.53), Vector3(0, 0.93, -0.475)], 0.03, lack, n, 1)
	for s: float in [1.0, -1.0]:
		h.rohr("lack", [achse + Vector3(0.055 * s, 0, 0), achse + Vector3(0.06 * s, 0.38, 0.14), Vector3(0.03 * s, 0.78, -0.515)], 0.017, lack, n, 2)
		h.rohr("chrom", [kopf + Vector3(0, -0.04, 0), kopf + Vector3(0.07 * s, 0.05, 0.0), kopf + Vector3(0.20 * s, 0.09, 0.03), kopf + Vector3(0.37 * s, 0.07, 0.10)], 0.011, CHROM, 8)
		h.rohr("gummi", [kopf + Vector3(0.26 * s, 0.084, 0.052), kopf + Vector3(0.375 * s, 0.07, 0.10)], 0.018, DUNKEL, 9, 1)
		if h.stufe > 0:
			h.rohr("alu", [kopf + Vector3(0.22 * s, 0.075, 0.02), kopf + Vector3(0.27 * s, 0.068, 0.0), kopf + Vector3(0.36 * s, 0.055, 0.04)], 0.006, CHROM, 5)
			h.polster("matt", Vector3(0.10 * s, RAD_R + 0.02, RAD_Z - 0.005), Vector3(0.02, 0.05, 0.03), 0.008, Color(0.85, 0.45, 0.05))     # Strahler
	h.rohr("chrom", [kopf + Vector3(-0.21, 0.09, 0.03), kopf + Vector3(-0.25, 0.19, 0.01), kopf + Vector3(-0.30, 0.23, 0.01)], 0.005, CHROM, 5)
	var sp := kopf + Vector3(-0.325, 0.245, 0.01)                     # ein Spiegel links
	h.schlauch("matt", [[sp + Vector3(0, 0, -0.018), 0.03, 0.03], [sp + Vector3(0, 0, -0.008), 0.05, 0.05], [sp + Vector3(0, 0, 0.008), 0.052, 0.052]], h.seg(16, 10, 8), DUNKEL)
	h.schlauch("chrom", [[sp + Vector3(0, 0, 0.0085), 0.046, 0.046], [sp + Vector3(0, 0, 0.010), 0.045, 0.045]], h.seg(16, 10, 8), Color(0.75, 0.8, 0.85))
	var l := Vector3(0, 0.89, -0.585)
	var vor := Transform3D(Basis(Vector3.UP, PI / 2.0), l)
	h.dreh("lack", [[-0.10, 0.0], [-0.09, 0.03], [-0.05, 0.058], [0.0, 0.070], [0.04, 0.073]], h.seg(20, 14, 9), vor, lack)
	h.dreh("chrom", [[0.035, 0.074], [0.05, 0.075], [0.056, 0.070], [0.05, 0.062]], h.seg(20, 14, 9), vor, CHROM)
	t["licht"].dreh("glanz", [[0.047, 0.064], [0.058, 0.045], [0.064, 0.02], [0.065, 0.0]], h.seg(20, 14, 9), vor, Color(1, 1, 0.95))


static func _bleche(h: Netz, lack: Color) -> void:
	"""Schutzbleche vorn und hinten, dicht am Rad"""
	for e in [[-RAD_Z, 0.95, 2.95], [RAD_Z, 0.55, 2.75]]:
		var ringe := []
		var k := h.seg(15, 10, 7)
		for i in range(k):
			var w := lerpf(e[1], e[2], float(i) / (k - 1))
			var q := Vector3(0, sin(w), -cos(w))
			ringe.append([Vector3(0, RAD_R, e[0]) + q * (RAD_R + 0.025), 0.045, 0.009, 2.4, Basis(Vector3.RIGHT, q, Vector3.RIGHT.cross(q))])
		h.schlauch("lack", ringe, h.seg(12, 8, 6), lack)


static func rad(stufe: int) -> Netz:
	var h := Netz.new(stufe)
	var n := h.seg(36, 24, 14)
	h.dreh("gummi", [[-0.018, 0.262], [-0.027, 0.275], [-0.026, 0.292], [-0.014, 0.306], [0.0, RAD_R], [0.014, 0.306], [0.026, 0.292], [0.027, 0.275], [0.018, 0.262]], n, Transform3D(), DUNKEL)
	h.dreh("chrom", [[0.019, 0.268], [0.020, 0.256], [0.010, 0.250], [-0.010, 0.250], [-0.020, 0.256], [-0.019, 0.268]], n, Transform3D(), CHROM)
	h.dreh("alu", [[0.045, 0.0], [0.045, 0.02], [0.04, 0.045], [-0.04, 0.045], [-0.045, 0.02], [-0.045, 0.0]].map(func(p: Array) -> Array: return [-float(p[0]), p[1]]), h.seg(14, 10, 6), Transform3D(), GRAU)
	for i in range(h.seg(24, 16, 8)):                                  # Drahtspeichen, abwechselnd links und rechts
		var s := 1.0 if i % 2 == 0 else -1.0
		var w := TAU * i / h.seg(24, 16, 8)
		var v := w + (0.35 if (i / 2) % 2 == 0 else -0.35)
		h.rohr("chrom", [Vector3(0.035 * s, cos(v) * 0.04, sin(v) * 0.04), Vector3(0.006 * s, cos(w) * 0.252, sin(w) * 0.252)], 0.0032, CHROM, 3, 1)
	return h


static func raeder(stufe := 2) -> Array:
	var r := rad(stufe)
	return [[r, Transform3D(Basis(), Vector3(0, RAD_R, -RAD_Z))], [r, Transform3D(Basis(), Vector3(0, RAD_R, RAD_Z))]]


static func parkiert(stufe := 2, lack := Netz.LACK) -> Netz:
	"""ohne Fahrer, auf dem Ständer"""
	var a := Netz.new(stufe)
	var t := bauen(stufe, lack, false)
	for k: String in t:
		a.dazu(t[k])
	for r: Array in raeder(stufe):
		a.dazu(r[0], r[1])
	return a
