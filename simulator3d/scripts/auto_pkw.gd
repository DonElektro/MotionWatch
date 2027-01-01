extends RefCounted
## Fahrzeuge (Nr. haeuser-3, Punkt 4): Personenwagen. Masse wie scenes.gd static_car und actor.gd _build_car (4,4 × 1,8 × 1,4 m, Räder 0,33 m
## bei z ±1,35, Lampen und Türen wie fahrzeuge.gd GEO und DOORS). Erfundene Form, keine Marke, leeres Kennzeichen.

const Netz = preload("res://scripts/auto_netz.gd")
const Karosserie = preload("res://scripts/auto_karosserie.gd")

const AUTO := {"vorn": -2.175, "hinten": 2.175, "halb": 0.9, "bug": [0.62, 2.7], "heck": [0.5, 3.2], "unten": 0.2, "kante": 0.06,
		"oben": [[-2.175, 0.745], [-2.0, 0.785], [-1.5, 0.865], [-0.86, 0.925], [0.0, 0.945], [1.3, 0.965], [1.9, 0.975], [2.175, 0.95]], "wolb": [0.045, 0.02],
		"raeder": [-1.35, 1.35], "rad_y": 0.33, "bogen": 0.385,
		"einzug": {"v": [[0.2, 0.09], [0.3, 0.02], [0.44, 0.0], [0.54, 0.012], [0.6, 0.03], [0.75, 0.075]],
			"h": [[0.2, 0.09], [0.3, 0.015], [0.46, 0.0], [0.58, 0.012], [0.64, 0.045], [0.8, 0.04], [0.92, 0.03], [0.98, 0.035]],
			"s": [[0.2, 0.055], [0.28, 0.02], [0.4, 0.008], [0.62, 0.0], [0.755, 0.005], [0.785, 0.016], [0.95, 0.04]]},
		"saeulen": [[0.71, -0.86, 0.53, -0.28, "lack"], [0.775, -0.62, 0.595, -0.14, "glas"], [0.795, 0.34, 0.615, 0.36, "schwarz"],
			[0.795, 0.43, 0.615, 0.45, "glas"], [0.765, 1.12, 0.6, 0.82, "lack"], [0.68, 1.5, 0.53, 1.0, "glas"]],
		"dach": {"y": 1.342, "wolb": 0.062, "breit": 0.64, "mitte": 0.25, "lang": 0.8, "fall": 0.03, "fuss": [0.1, 0.06], "bauch": 0.02, "kante": 0.045},
		"haube_bis": -0.86, "heck_ab": 1.5, "fuss": [0.2, 0.09], "tuer": [-0.62, 0.43], "tuer_saeule": [0, 0, 0]}


static func auto(stufe := 2, lack := Color(0.6, 0.1, 0.1), einzeln := false) -> Karosserie:
	"""alle Teile ausser den Rädern"""
	var k := Karosserie.new(AUTO, stufe, lack, einzeln)
	k.haut()
	k.aufbau()
	var schwarz := Karosserie.SCHWARZ
	var ende := k.laenge()
	# Schweller, Stossfänger unten, Lufteinlass
	var r := 0.385
	k.fleck("haupt", "matt", k.s_z(-1.35 + r + 0.01), k.s_z(1.35 - r - 0.01), [0.2, 0.275, 0.2, 0.275], 0.004, schwarz, {"na": 12, "nb": 2})
	k.fleck("haupt", "matt", 0.0, k.s_x(0.60, true), [0.245, 0.385, 0.265, 0.375], 0.003, schwarz, {"na": 8, "nb": 3})
	k.fleck("haupt", "matt", k.s_x(0.66, true), k.s_x(0.82, true), [0.27, 0.40, 0.29, 0.43], 0.003, schwarz, {"na": 6, "nb": 3, "rund": 5.0})
	k.fleck("haupt", "matt", k.s_x(0.62, false), ende, [0.215, 0.33, 0.215, 0.33], 0.003, schwarz, {"na": 8, "nb": 3})
	# Kühlergrill mit Stäben und Zierleiste
	k.fleck("haupt", "glanz", 0.0, k.s_x(0.43, true), [0.525, 0.665, 0.545, 0.66], 0.004, schwarz, {"na": 8, "nb": 3})
	if stufe > 0:
		for i in range(4):
			var y := 0.55 + 0.028 * i
			k.fleck("haupt", "alu", 0.0, k.s_x(0.41, true), [y, y + 0.008, y + 0.006, y + 0.013], 0.010, Color(0.35, 0.36, 0.38), {"na": 8, "nb": 1})
		k.fleck("haupt", "chrom", 0.0, k.s_x(0.44, true), [0.665, 0.677, 0.66, 0.672], 0.008, Color(0.85, 0.86, 0.88), {"na": 8, "nb": 1})
		for i in range(2):
			k.fleck("haupt", "matt", 0.0, k.s_x(0.59, true), [0.285 + 0.04 * i, 0.295 + 0.04 * i, 0.295 + 0.035 * i, 0.305 + 0.035 * i], 0.010, Color(0.13, 0.13, 0.14), {"na": 8, "nb": 1})
	# Scheinwerfer: dunkles Gehäuse, zwei Linsen und ein Lichtband (das leuchtet), klare Abdeckung
	var l0 := k.s_x(0.455, true)
	var l1 := k.s_z(-1.90)
	k.fleck("haupt", "glanz", l0, l1, [0.565, 0.665, 0.625, 0.735], 0.005, Color(0.1, 0.105, 0.115), {"na": 14, "nb": 4, "rund": 4.0})
	var hell := Color(0.95, 0.96, 0.98)
	for e in [[0.535, 0.612, 0.032], [0.665, 0.628, 0.032]]:
		var s := k.s_x(e[0], true)
		k.fleck("haupt", "chrom", s - e[2] * 1.35, s + e[2] * 1.35, [e[1] - e[2] * 1.3, e[1] + e[2] * 1.3, e[1] - e[2] * 1.3, e[1] + e[2] * 1.3], 0.008, Color(0.6, 0.62, 0.65), {"na": 12, "nb": 2, "rund": 2.0})
		k.fleck("licht", "glanz", s - e[2], s + e[2], [e[1] - e[2], e[1] + e[2], e[1] - e[2], e[1] + e[2]], 0.011, hell, {"na": 12, "nb": 4, "rund": 2.0, "dom": 0.012})
	k.fleck("licht", "glanz", l0 + 0.035, l1 - 0.03, [0.648, 0.656, 0.706, 0.716], 0.009, hell, {"na": 12, "nb": 1})
	k.fleck("blink", "glanz", l1 - 0.13, l1 - 0.03, [0.652, 0.672, 0.67, 0.69], 0.009, Color(0.85, 0.45, 0.05), {"na": 4, "nb": 1})
	# Rückleuchten mit Blinker und Zierband
	var h0 := k.s_z(1.93)
	var h1 := k.s_x(0.40, false)
	k.fleck("haupt", "glanz", h0, h1, [0.735, 0.865, 0.70, 0.84], 0.005, Color(0.22, 0.012, 0.012), {"na": 14, "nb": 4, "rund": 5.0})
	k.fleck("schluss", "glanz", h0 + 0.03, h1 - 0.03, [0.80, 0.838, 0.785, 0.815], 0.010, Color(0.75, 0.04, 0.03), {"na": 12, "nb": 2, "rund": 7.0})
	k.fleck("blink", "glanz", h0 + 0.05, h1 - 0.19, [0.757, 0.78, 0.742, 0.765], 0.010, Color(0.85, 0.45, 0.05), {"na": 8, "nb": 1})
	k.fleck("haupt", "glanz", h1 - 0.16, h1 - 0.04, [0.73, 0.752, 0.726, 0.75], 0.010, Color(0.8, 0.8, 0.8), {"na": 6, "nb": 1})
	k.fleck("haupt", "glanz", k.s_x(0.40, false), ende, [0.765, 0.79, 0.765, 0.79], 0.005, schwarz, {"na": 8, "nb": 1})
	# Kennzeichen ohne Nummer
	for v: bool in [true, false]:
		var a := 0.0 if v else k.s_x(0.27, false)
		var b := k.s_x(0.27, true) if v else ende
		k.fleck("haupt", "matt", a, b, [0.385, 0.515, 0.385, 0.515], 0.006, schwarz, {"na": 4, "nb": 1})
		var a2 := 0.0 if v else k.s_x(0.255, false)
		var b2 := k.s_x(0.255, true) if v else ende
		k.fleck("haupt", "matt", a2, b2, [0.395, 0.505, 0.395, 0.505], 0.009, Color(0.9, 0.9, 0.88), {"na": 4, "nb": 1})
	_fugen(k)
	_anbauten(k)
	if stufe > 0:
		innenraum(k)
	if einzeln:
		_tuer_innen(k)
	return k


static func _fugen(k: Karosserie) -> void:
	k.fuge(-0.62, 0.285, 0.935)
	k.fuge(0.43, 0.285, 0.945)
	k.fuge(0.975, 0.40, 0.955, 0.12)
	k.deck_linie([[0.0, -2.02], [0.42, -2.0], [0.63, -1.9], [0.74, -1.6], [0.775, -0.95]])
	k.deck_linie([[0.66, 1.62], [0.72, 2.02]])
	var ende := k.laenge()
	if k.stufe > 1:
		for s: float in [1.0]:                                       # Kofferraum hinten, Tankdeckel
			k.fleck("haupt", "matt", k.s_x(0.38, false), k.s_x(0.373, false), [0.545, 0.94, 0.545, 0.94], 0.0015, k.lack.darkened(0.8), {"na": 1, "nb": 8})
			k.fleck("haupt", "matt", k.s_x(0.38, false), ende, [0.545, 0.552, 0.545, 0.552], 0.0015, k.lack.darkened(0.8), {"na": 6, "nb": 1})
			k.fleck("haupt", "matt", k.s_z(1.335), k.s_z(1.465), [0.795, 0.905, 0.795, 0.905], 0.0015, k.lack.darkened(0.8), {"na": 12, "nb": 2, "rund": 5.0, "seiten": [s]})
			k.fleck("haupt", "lack", k.s_z(1.342), k.s_z(1.458), [0.801, 0.899, 0.801, 0.899], 0.003, k.lack, {"na": 12, "nb": 2, "rund": 5.0, "seiten": [s]})


static func _anbauten(k: Karosserie) -> void:
	"""Griffe, Spiegel, Wischer, Antenne, Auspuff"""
	var h := k.teil("haupt")
	for seite: float in [1.0, -1.0]:
		var tn := k.teil(("tuer_r" if seite > 0.0 else "tuer_l") if k.tuer_einzeln else "haupt")
		if k.stufe > 0:
			for g in [[0.30, tn], [0.93, h]]:
				var s := k.s_z(g[0])
				var n := k.nach(s, 0.80, seite)
				var m := k.ort(s, 0.80, seite)
				g[1].polster("lack", m + n * 0.024, Vector3(0.016, 0.022, 0.17), 0.008, k.lack)
				for dz: float in [-0.065, 0.065]:
					g[1].polster("lack", m + n * 0.01 + Vector3(0, 0, dz), Vector3(0.03, 0.018, 0.02), 0.006, k.lack)
		# Spiegel: Fuss, Gehäuse, Glas
		var fuss := Vector3(0.775 * seite, 0.955, -0.50)
		tn.rohr("matt", [fuss, fuss + Vector3(0.05 * seite, 0.015, -0.01), fuss + Vector3(0.10 * seite, 0.035, -0.01)], 0.016, Karosserie.SCHWARZ)
		var mi := Vector3(0.898 * seite, 1.02, -0.50)
		var b := Basis(Vector3.UP, 0.12 * seite)
		tn.schlauch("lack", [[mi + Vector3(0, 0, -0.085), 0.035, 0.025, 2.4, b], [mi + Vector3(0, 0, -0.07), 0.062, 0.045, 2.6, b], [mi + Vector3(0, 0, -0.03), 0.082, 0.060, 3.0, b],
				[mi + Vector3(0, 0, 0.02), 0.085, 0.064, 3.4, b]], k.seg(20, 12, 8), k.lack)
		tn.schlauch("chrom", [[mi + Vector3(0, 0, 0.021), 0.076, 0.055, 3.4, b], [mi + Vector3(0, 0, 0.024), 0.075, 0.054, 3.4, b]], k.seg(20, 12, 8), Color(0.75, 0.8, 0.85))
	if k.stufe < 1:
		return
	for e in [[-0.52, 0.06], [0.06, 0.58]]:                            # Scheibenwischer
		var a := Vector3(e[0], 0.985, -1.03 + 0.10 * absf(e[0]))
		var z := Vector3(e[1], 1.045, -0.945 + 0.06 * absf(e[1]))
		h.rohr("matt", [a, z], 0.007, Karosserie.SCHWARZ, 5, 1)
	var fl := PackedVector2Array([Vector2(-0.07, 0), Vector2(0.06, 0), Vector2(0.065, 0.045), Vector2(0.045, 0.05)])
	h.platte("lack", fl, 0.022, Transform3D(Basis(Vector3.UP, -PI / 2.0), Vector3(0, k.dach_y(0, 0.92) - 0.004, 0.92)), k.lack, 0.006)
	h.dreh("chrom", [[-0.06, 0.03], [0.05, 0.032], [0.055, 0.028], [0.0, 0.024], [-0.06, 0.024]], 14, Transform3D(Basis(Vector3.UP, -PI / 2.0), Vector3(0.5, 0.235, 2.07)), Color(0.5, 0.5, 0.52))


static func sitz(h: Netz, m: Vector3, breit: float, col: Color, naht: Color, lehne := 0.58, neigung := 0.24) -> void:
	"""ein Sitz, m = Mitte der Sitzfläche oben, schaut nach vorn (-z)"""
	h.polster("leder", m + Vector3(0, -0.07, 0), Vector3(breit - 0.12, 0.15, 0.5), 0.05, col, Basis(Vector3.RIGHT, 0.10), 0.01)
	for s: float in [-1.0, 1.0]:
		h.polster("leder", m + Vector3(s * (breit / 2.0 - 0.04), -0.055, 0.0), Vector3(0.075, 0.15, 0.48), 0.035, naht, Basis(Vector3.RIGHT, 0.10) * Basis(Vector3.BACK, -0.25 * s))
	var b := Basis(Vector3.RIGHT, neigung)
	var u := m + Vector3(0, -0.02, 0.26)
	h.polster("leder", u + b * Vector3(0, lehne / 2.0, 0), Vector3(breit - 0.14, lehne, 0.12), 0.05, col, b, 0.012)
	for s: float in [-1.0, 1.0]:
		h.polster("leder", u + b * Vector3(s * (breit / 2.0 - 0.06), lehne * 0.42, -0.018), Vector3(0.07, lehne * 0.74, 0.13), 0.034, naht, b * Basis(Vector3.UP, 0.35 * s))
	if lehne > 0.45:
		for s: float in [-0.06, 0.06]:
			h.rohr("chrom", [u + b * Vector3(s, lehne - 0.03, 0.01), u + b * Vector3(s, lehne + 0.07, 0.01)], 0.007, Color(0.7, 0.7, 0.72), 6, 1)
		h.polster("leder", u + b * Vector3(0, lehne + 0.1, 0.0), Vector3(breit * 0.48, 0.14, 0.09), 0.04, col, b, 0.008)


static func lenkrad(h: Netz, m: Vector3, r: float, neigung: float, saeule: Vector3) -> void:
	"""Kranz, drei Speichen, Nabe; schaut zum Fahrer (+z)"""
	var b := Basis(Vector3.RIGHT, -neigung)
	var ring := []
	var n := h.seg(28, 18, 10)
	for i in range(n + 1):
		var a := TAU * i / n
		var d := b * Vector3(cos(a), sin(a), 0)
		ring.append([m + d * r, 0.014, 0.014, 2.0, Basis(d, b.z, d.cross(b.z))])
	h.schlauch("leder", ring, h.seg(8, 6, 4), Color(0.05, 0.05, 0.055), false)
	for a: float in [0.1, PI - 0.1, -PI / 2.0]:
		var d := b * Vector3(cos(a), sin(a), 0)
		h.rohr("matt", [m - b.z * 0.02, m + d * r * 0.55 - b.z * 0.012, m + d * r], [0.018, 0.014, 0.011], Color(0.13, 0.13, 0.14), 6, 2)
	h.polster("leder", m - b.z * 0.01, Vector3(0.13, 0.1, 0.045), 0.02, Color(0.08, 0.08, 0.085), b)
	h.rohr("matt", [m - b.z * 0.03, saeule], 0.03, Color(0.07, 0.07, 0.075), 8, 1)


static func innenraum(k: Karosserie) -> void:
	var h := k.teil("haupt")
	var dunkel := Color(0.24, 0.24, 0.25)
	var stoff := Color(0.47, 0.45, 0.42)
	var naht := Color(0.31, 0.30, 0.30)
	h.kiste("innen", Vector3(0, 0.29, 0.25), Vector3(1.62, 0.03, 1.5), Color(0.1, 0.1, 0.105))
	for z: float in [-0.56, 1.27]:                                   # Spritzwand, Wand zum Kofferraum
		h.kiste("innen", Vector3(0, 0.6, z), Vector3(1.52, 0.62, 0.03), dunkel)
	h.polster("innen", Vector3(0, 0.90, 1.30), Vector3(1.46, 0.04, 0.34), 0.015, dunkel)          # Hutablage
	# Armaturenbrett mit Haube über den Instrumenten, Bildschirm, Lüftung
	h.schlauch("innen", [[Vector3(-0.745, 0.83, -0.66), 0.17, 0.11, 3.2, Basis(Vector3.UP, PI / 2.0)], [Vector3(-0.38, 0.845, -0.68), 0.185, 0.115, 3.2, Basis(Vector3.UP, PI / 2.0)],
			[Vector3(0.38, 0.845, -0.68), 0.185, 0.115, 3.2, Basis(Vector3.UP, PI / 2.0)], [Vector3(0.745, 0.83, -0.66), 0.17, 0.11, 3.2, Basis(Vector3.UP, PI / 2.0)]], 20, dunkel)
	h.polster("innen", Vector3(-0.38, 0.955, -0.58), Vector3(0.36, 0.05, 0.2), 0.022, dunkel.darkened(0.2))
	h.polster("glanz", Vector3(-0.38, 0.915, -0.505), Vector3(0.27, 0.075, 0.02), 0.008, Color(0.03, 0.05, 0.07), Basis(Vector3.RIGHT, -0.25))
	h.polster("glanz", Vector3(0.0, 0.915, -0.485), Vector3(0.25, 0.13, 0.016), 0.007, Color(0.05, 0.09, 0.13), Basis(Vector3.RIGHT, -0.2))
	h.polster("alu", Vector3(0.38, 0.845, -0.492), Vector3(0.56, 0.018, 0.014), 0.006, Color(0.5, 0.5, 0.52))
	for x: float in [-0.66, 0.66]:
		h.polster("matt", Vector3(x, 0.885, -0.495), Vector3(0.11, 0.055, 0.02), 0.008, Color(0.04, 0.04, 0.045))
	# Mittelkonsole, Schalthebel
	h.polster("innen", Vector3(0, 0.46, 0.02), Vector3(0.2, 0.3, 1.0), 0.04, dunkel)
	h.polster("leder", Vector3(0, 0.63, 0.28), Vector3(0.17, 0.05, 0.3), 0.022, naht)
	h.rohr("alu", [Vector3(0, 0.6, -0.2), Vector3(0, 0.69, -0.19)], 0.008, Color(0.6, 0.6, 0.62), 6, 1)
	h.polster("leder", Vector3(0, 0.71, -0.19), Vector3(0.045, 0.055, 0.045), 0.02, Color(0.06, 0.06, 0.06))
	lenkrad(h, Vector3(-0.38, 0.875, -0.33), 0.178, 0.42, Vector3(-0.38, 0.80, -0.56))
	for x: float in [-0.38, 0.38]:
		sitz(h, Vector3(x, 0.60, 0.02), 0.5, stoff, naht, 0.52)
	h.polster("leder", Vector3(0, 0.50, 0.93), Vector3(1.28, 0.16, 0.48), 0.05, stoff, Basis(Vector3.RIGHT, 0.12), 0.01)      # Rückbank
	h.polster("leder", Vector3(0, 0.77, 1.17), Vector3(1.26, 0.5, 0.13), 0.05, stoff, Basis(Vector3.RIGHT, 0.3), 0.012)
	for x: float in [-0.4, 0.4]:
		h.polster("leder", Vector3(x, 1.03, 1.24), Vector3(0.25, 0.13, 0.08), 0.035, naht, Basis(Vector3.RIGHT, 0.2))
	h.polster("glanz", Vector3(0, 1.265, -0.33), Vector3(0.2, 0.055, 0.02), 0.009, Color(0.06, 0.06, 0.065))                    # Rückspiegel
	# Einstieg: Schweller innen und Türpfosten, damit die offene Tür auf Blech schaut
	for s: float in [-1.0, 1.0]:
		h.polster("lack", Vector3(0.80 * s, 0.27, 0.0), Vector3(0.12, 0.1, 1.5), 0.02, k.lack.darkened(0.2))
		h.polster("lack", Vector3(0.79 * s, 0.58, 0.49), Vector3(0.1, 0.58, 0.1), 0.02, k.lack.darkened(0.2))
		h.polster("lack", Vector3(0.79 * s, 0.57, -0.66), Vector3(0.1, 0.56, 0.06), 0.02, k.lack.darkened(0.2))
		if not k.tuer_einzeln:
			_verkleidung(h, s, -0.55, 0.38, dunkel, naht)
		_verkleidung(h, s, 0.56, 1.0, dunkel, naht)


static func _verkleidung(h: Netz, s: float, z0: float, z1: float, dunkel: Color, naht: Color) -> void:
	h.polster("innen", Vector3(0.79 * s, 0.63, (z0 + z1) / 2.0), Vector3(0.05, 0.6, z1 - z0), 0.02, dunkel)
	h.polster("leder", Vector3(0.755 * s, 0.70, (z0 + z1) / 2.0 + 0.04), Vector3(0.06, 0.05, (z1 - z0) * 0.7), 0.022, naht)


static func _tuer_innen(k: Karosserie) -> void:
	for s: float in [-1.0, 1.0]:
		var h := k.teil("tuer_r" if s > 0.0 else "tuer_l")
		_verkleidung(h, s, -0.60, 0.41, Color(0.24, 0.24, 0.25), Color(0.31, 0.30, 0.30))


static func raeder() -> Array:
	"""Lage der vier Räder (x-Achse nach aussen)"""
	var out := []
	for z: float in [-1.35, 1.35]:
		for s: float in [1.0, -1.0]:
			out.append(Transform3D(Basis(Vector3.UP, 0.0 if s > 0.0 else PI), Vector3(0.775 * s, 0.33, z)))
	return out


static func rad(stufe := 2) -> Netz:
	var n := Netz.new(stufe)
	n.rad(Transform3D(), 0.33, 0.21, 0.222)
	return n


static func parkiert(stufe := 2, lack := Color(0.6, 0.1, 0.1)) -> Netz:
	"""alles in EINEM Netz"""
	var a := auto(stufe, lack).alles()
	var r := rad(stufe)
	for t: Transform3D in raeder():
		a.dazu(r, t)
	return a
