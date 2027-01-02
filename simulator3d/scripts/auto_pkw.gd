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

## Kombi: bis zur vorderen Tür dasselbe Auto, das Dach läuft bis hinten durch
const KOMBI_SAEULEN := [[0.71, -0.86, 0.53, -0.28, "lack"], [0.775, -0.62, 0.595, -0.14, "glas"], [0.795, 0.34, 0.615, 0.36, "schwarz"],
		[0.795, 0.43, 0.615, 0.45, "glas"], [0.785, 1.12, 0.612, 1.06, "schwarz"], [0.782, 1.19, 0.61, 1.13, "glas"], [0.755, 1.80, 0.592, 1.62, "lack"], [0.68, 2.02, 0.54, 1.76, "glas"]]
const KOMBI_DACH := {"y": 1.342, "wolb": 0.062, "breit": 0.64, "mitte": 0.5, "lang": 1.25, "fall": 0.035, "fuss": [0.1, 0.05], "bauch": 0.02, "kante": 0.045}


static func form(kombi: bool) -> Dictionary:
	if not kombi:
		return AUTO
	var f := AUTO.duplicate()
	f.merge({"saeulen": KOMBI_SAEULEN, "dach": KOMBI_DACH, "heck_ab": 2.02, "fuss": [0.2, 0.05]}, true)
	return f


static func auto(stufe := 2, lack := Netz.LACK, einzeln := false, kombi := false) -> Karosserie:
	"""alle Teile ausser den Rädern"""
	var k := Karosserie.new(form(kombi), stufe, lack, einzeln)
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
		k.fleck("haupt", "matt", a2, b2, [0.395, 0.505, 0.395, 0.505], 0.016 if stufe > 0 else 0.008, Color(0.9, 0.9, 0.88), {"na": 4, "nb": 1})
	_fugen(k, kombi)
	_anbauten(k, 1.55 if kombi else 0.92)
	if stufe > 0:
		innenraum(k, kombi)
	if kombi:                                                     # Dachreling, Spoiler
		var h := k.teil("haupt")
		for s: float in [1.0, -1.0]:
			h.rohr("alu", [Vector3(0.565 * s, 1.36, -0.05), Vector3(0.57 * s, 1.392, 0.08), Vector3(0.57 * s, 1.395, 1.25), Vector3(0.56 * s, 1.355, 1.42)], 0.013, Color(0.55, 0.56, 0.58), 6, 2)
		var lippe := []
		for i in range(h.seg(11, 7, 5)):
			var x := lerpf(-0.50, 0.50, float(i) / (h.seg(11, 7, 5) - 1))
			var rund := 1.0 - pow(absf(x) / 0.52, 4.0)
			lippe.append([Vector3(x, k.dach_y(x, 1.78) + 0.004 * rund, 1.755 + 0.05 * rund), 0.045 + 0.03 * rund, 0.011, 2.6, Basis(Vector3.FORWARD, Vector3.UP, Vector3.RIGHT)])
		h.schlauch("lack", lippe, h.seg(10, 8, 6), k.lack)
	if einzeln:
		_tuer_innen(k)
	return k


static func _fugen(k: Karosserie, kombi := false) -> void:
	k.fuge(-0.62, 0.285, 0.935)
	k.fuge(0.43, 0.285, 0.945)
	k.fuge(0.975, 0.40, 0.955, 0.12)
	k.deck_linie([[0.0, -2.02], [0.42, -2.0], [0.63, -1.9], [0.74, -1.6], [0.775, -0.95]])
	if not kombi:
		k.deck_linie([[0.66, 1.62], [0.72, 2.02]])
	var ende := k.laenge()
	if k.stufe > 1:
		for s: float in [1.0]:                                       # Kofferraum hinten, Tankdeckel
			k.fleck("haupt", "matt", k.s_x(0.38, false), k.s_x(0.373, false), [0.545, 0.94, 0.545, 0.94], 0.0015, k.lack.darkened(0.8), {"na": 1, "nb": 8})
			k.fleck("haupt", "matt", k.s_x(0.38, false), ende, [0.545, 0.552, 0.545, 0.552], 0.0015, k.lack.darkened(0.8), {"na": 6, "nb": 1})
			k.fleck("haupt", "matt", k.s_z(1.335), k.s_z(1.465), [0.795, 0.905, 0.795, 0.905], 0.0015, k.lack.darkened(0.8), {"na": 12, "nb": 2, "rund": 5.0, "seiten": [s]})
			k.fleck("haupt", "lack", k.s_z(1.342), k.s_z(1.458), [0.801, 0.899, 0.801, 0.899], 0.003, k.lack, {"na": 12, "nb": 2, "rund": 5.0, "seiten": [s]})


static func _anbauten(k: Karosserie, flosse := 0.92) -> void:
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
					g[1].kiste("lack", m + n * 0.01 + Vector3(0, 0, dz), Vector3(0.03, 0.016, 0.018), k.lack)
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
	h.platte("lack", fl, 0.022, Transform3D(Basis(Vector3.UP, -PI / 2.0), Vector3(0, k.dach_y(0, flosse) - 0.004, flosse)), k.lack, 0.006)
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
	var n := h.seg(24, 16, 10)
	for i in range(n + 1):
		var a := TAU * i / n
		var d := b * Vector3(cos(a), sin(a), 0)
		ring.append([m + d * r, 0.014, 0.014, 2.0, Basis(d, b.z, d.cross(b.z))])
	h.schlauch("leder", ring, h.seg(6, 5, 4), Color(0.05, 0.05, 0.055), false)
	for a: float in [0.1, PI - 0.1, -PI / 2.0]:
		var d := b * Vector3(cos(a), sin(a), 0)
		h.rohr("matt", [m - b.z * 0.02, m + d * r * 0.55 - b.z * 0.012, m + d * r], [0.018, 0.014, 0.011], Color(0.13, 0.13, 0.14), 6, 2)
	h.polster("leder", m - b.z * 0.01, Vector3(0.13, 0.1, 0.045), 0.02, Color(0.08, 0.08, 0.085), b)
	h.rohr("matt", [m - b.z * 0.03, saeule], 0.03, Color(0.07, 0.07, 0.075), 8, 1)


static func vorn_innen(h: Netz, v: Vector3, breit: float, lehne := 0.52) -> void:
	"""Armaturen, Konsole, Lenkrad, Pedale, zwei Sitze; v = Versatz gegenüber dem Auto, breit = halbe Breite des Armaturenbretts"""
	var d := DUNKEL
	var q := Basis(Vector3.UP, PI / 2.0)
	h.schlauch("innen", [[v + Vector3(-breit, 0.83, -0.66), 0.17, 0.11, 3.2, q], [v + Vector3(-0.38, 0.845, -0.68), 0.185, 0.115, 3.2, q],
			[v + Vector3(0.38, 0.845, -0.68), 0.185, 0.115, 3.2, q], [v + Vector3(breit, 0.83, -0.66), 0.17, 0.11, 3.2, q]], h.seg(18, 12, 8), d)
	h.polster("innen", v + Vector3(-0.38, 0.955, -0.58), Vector3(0.36, 0.05, 0.2), 0.022, d.darkened(0.25))
	h.polster("glanz", v + Vector3(-0.38, 0.915, -0.505), Vector3(0.27, 0.075, 0.02), 0.008, Color(0.03, 0.05, 0.07), Basis(Vector3.RIGHT, -0.25))
	h.polster("glanz", v + Vector3(0.0, 0.925, -0.485), Vector3(0.25, 0.13, 0.016), 0.007, Color(0.04, 0.07, 0.10), Basis(Vector3.RIGHT, -0.2))
	if h.stufe > 1:                                                # Anzeigen, Lüftung mit Lamellen, Tasten, Handschuhfach
		for x: float in [-0.45, -0.31]:
			h.dreh("matt", [[0.0, 0.030], [0.003, 0.030], [0.003, 0.0]], 14, Transform3D(Basis(Vector3.UP, -PI / 2.0), v + Vector3(x, 0.917, -0.497)), Color(0.72, 0.74, 0.76))
		h.kiste("glanz", v + Vector3(0.0, 0.94, -0.4755), Vector3(0.21, 0.035, 0.002), Color(0.16, 0.34, 0.46), Basis(Vector3.RIGHT, -0.2))
		for x: float in [-0.09, -0.03, 0.03, 0.09]:
			h.kiste("matt", v + Vector3(x, 0.835, -0.488), Vector3(0.045, 0.02, 0.012), Color(0.1, 0.1, 0.105))
		h.kiste("innen", v + Vector3(0.40, 0.765, -0.515), Vector3(0.40, 0.006, 0.02), d.darkened(0.6))
		for s: float in [-1.0, 1.0]:
			for i in range(3):
				h.kiste("alu", v + Vector3((breit - 0.085) * s, 0.87 + 0.016 * i, -0.480), Vector3(0.09, 0.005, 0.008), Color(0.5, 0.5, 0.52))
	h.polster("alu", v + Vector3(0.38, 0.845, -0.492), Vector3(0.56, 0.018, 0.014), 0.006, Color(0.5, 0.5, 0.52))
	for s: float in [-1.0, 1.0]:
		h.polster("matt", v + Vector3((breit - 0.085) * s, 0.885, -0.495), Vector3(0.11, 0.06, 0.02), 0.008, Color(0.04, 0.04, 0.045))
	h.polster("innen", v + Vector3(0, 0.46, 0.02), Vector3(0.2, 0.3, 1.0), 0.04, d)                  # Mittelkonsole, Schalthebel, Armlehne
	h.polster("leder", v + Vector3(0, 0.63, 0.28), Vector3(0.17, 0.05, 0.3), 0.022, NAHT)
	h.rohr("alu", [v + Vector3(0, 0.6, -0.2), v + Vector3(0, 0.69, -0.19)], 0.008, Color(0.6, 0.6, 0.62), 6, 1)
	h.polster("leder", v + Vector3(0, 0.71, -0.19), Vector3(0.045, 0.055, 0.045), 0.02, Color(0.06, 0.06, 0.06))
	if h.stufe > 1:
		for z: float in [-0.04, 0.06]:                               # Becherhalter
			h.dreh("matt", [[0.0, 0.040], [0.004, 0.040], [0.004, 0.034], [0.001, 0.0]], 12, Transform3D(Basis(Vector3.UP, Vector3.LEFT, Vector3.BACK), v + Vector3(0, 0.611, z)), Color(0.05, 0.05, 0.055))
		for x: float in [-0.46, -0.36, -0.28]:                       # Pedale
			h.kiste("alu", v + Vector3(x, 0.42, -0.50), Vector3(0.05, 0.08, 0.012), Color(0.45, 0.45, 0.47), Basis(Vector3.RIGHT, -0.5))
	lenkrad(h, v + Vector3(-0.38, 0.875, -0.33), 0.172, 0.42, v + Vector3(-0.38, 0.80, -0.56))
	for x: float in [-0.38, 0.38]:
		sitz(h, v + Vector3(x, 0.60, 0.02), 0.5, STOFF, NAHT, lehne)
		if h.stufe > 1:                                              # Gurtschloss, Gurt an der Säule
			h.kiste("matt", v + Vector3(x - 0.27 * signf(x), 0.60, 0.20), Vector3(0.025, 0.09, 0.03), Color(0.5, 0.08, 0.06))


const DUNKEL := Color(0.24, 0.24, 0.25)
const STOFF := Color(0.47, 0.45, 0.42)
const NAHT := Color(0.31, 0.30, 0.30)


static func innenraum(k: Karosserie, kombi := false) -> void:
	var h := k.teil("haupt")
	h.kiste("innen", Vector3(0, 0.29, 0.25), Vector3(1.62, 0.03, 1.5), Color(0.1, 0.1, 0.105))
	h.kiste("innen", Vector3(0, 0.6, -0.56), Vector3(1.52, 0.62, 0.03), DUNKEL)                       # Spritzwand
	if kombi:                                                       # Laderaum hinter der Rückbank
		h.kiste("innen", Vector3(0, 0.62, 1.62), Vector3(1.0, 0.03, 0.72), Color(0.16, 0.16, 0.165))
		for s: float in [1.0, -1.0]:
			h.polster("innen", Vector3(0.63 * s, 0.76, 1.62), Vector3(0.28, 0.32, 0.72), 0.04, DUNKEL)
		h.polster("innen", Vector3(0, 0.90, 1.50), Vector3(1.24, 0.03, 0.42), 0.012, DUNKEL)
		h.kiste("innen", Vector3(0, 0.76, 1.99), Vector3(1.24, 0.34, 0.03), DUNKEL)
	else:
		h.kiste("innen", Vector3(0, 0.6, 1.27), Vector3(1.52, 0.62, 0.03), DUNKEL)
		h.polster("innen", Vector3(0, 0.90, 1.30), Vector3(1.46, 0.04, 0.34), 0.015, DUNKEL)                # Hutablage
	vorn_innen(h, Vector3.ZERO, 0.745)
	h.polster("leder", Vector3(0, 0.50, 0.93), Vector3(1.28, 0.16, 0.48), 0.05, STOFF, Basis(Vector3.RIGHT, 0.12), 0.01)      # Rückbank
	h.polster("leder", Vector3(0, 0.77, 1.17), Vector3(1.26, 0.5, 0.13), 0.05, STOFF, Basis(Vector3.RIGHT, 0.3), 0.012)
	if h.stufe > 1:
		for x: float in [-0.21, 0.21]:                                # Nähte der Rückbank
			h.kiste("leder", Vector3(x, 0.775, 1.088), Vector3(0.012, 0.44, 0.012), NAHT, Basis(Vector3.RIGHT, 0.3))
	for x: float in [-0.4, 0.4]:
		h.polster("leder", Vector3(x, 1.03, 1.24), Vector3(0.25, 0.13, 0.08), 0.035, NAHT, Basis(Vector3.RIGHT, 0.2))
	h.polster("glanz", Vector3(0, 1.265, -0.33), Vector3(0.2, 0.055, 0.02), 0.009, Color(0.06, 0.06, 0.065))                    # Rückspiegel
	# Einstieg: Schweller innen und Türpfosten, damit die offene Tür auf Blech schaut
	for s: float in [-1.0, 1.0]:
		h.polster("lack", Vector3(0.80 * s, 0.27, 0.0), Vector3(0.12, 0.1, 1.5), 0.02, k.lack.darkened(0.2))
		h.polster("lack", Vector3(0.79 * s, 0.58, 0.49), Vector3(0.1, 0.58, 0.1), 0.02, k.lack.darkened(0.2))
		h.polster("lack", Vector3(0.79 * s, 0.57, -0.66), Vector3(0.1, 0.56, 0.06), 0.02, k.lack.darkened(0.2))
		if not k.tuer_einzeln:
			_verkleidung(h, s, -0.55, 0.38, DUNKEL, NAHT)
		_verkleidung(h, s, 0.56, 1.0, DUNKEL, NAHT)


static func _verkleidung(h: Netz, s: float, z0: float, z1: float, dunkel: Color, naht: Color) -> void:
	h.polster("innen", Vector3(0.79 * s, 0.63, (z0 + z1) / 2.0), Vector3(0.05, 0.6, z1 - z0), 0.02, dunkel)
	h.polster("leder", Vector3(0.755 * s, 0.70, (z0 + z1) / 2.0 + 0.04), Vector3(0.06, 0.05, (z1 - z0) * 0.7), 0.022, naht)
	if h.stufe > 1:
		h.kiste("alu", Vector3(0.757 * s, 0.82, lerpf(z0, z1, 0.3)), Vector3(0.02, 0.018, 0.10), Color(0.55, 0.55, 0.57))
		h.dreh("matt", [[0.0, 0.075], [0.006, 0.072], [0.006, 0.0]], 14, Transform3D(Basis(Vector3.UP, PI if s > 0.0 else 0.0), Vector3(0.766 * s, 0.47, lerpf(z0, z1, 0.25))), Color(0.07, 0.07, 0.075))


static func _tuer_innen(k: Karosserie) -> void:
	for s: float in [-1.0, 1.0]:
		var h := k.teil("tuer_r" if s > 0.0 else "tuer_l")
		_verkleidung(h, s, -0.60, 0.41, DUNKEL, NAHT)


static func raeder(dz := 1.0, r := 0.33, x := 0.775) -> Array:
	"""Lage der vier Räder (x-Achse nach aussen)"""
	var out := []
	for z: float in [-1.35, 1.35]:
		for s: float in [1.0, -1.0]:
			out.append(Transform3D(Basis(Vector3.UP, 0.0 if s > 0.0 else PI), Vector3(x * s, r, z * dz)))
	return out


static func rad(stufe := 2, r := 0.33) -> Netz:
	var n := Netz.new(stufe)
	n.rad(Transform3D(), r, 0.21, r * 0.673)
	return n


static func parkiert(stufe := 2, lack := Netz.LACK, kombi := false, mass := Vector3.ONE) -> Netz:
	"""alles in EINEM Netz; mass streckt das Blech auf die Masse der Bibliothek, die Räder bleiben rund"""
	var a := Netz.new(stufe)
	a.dazu(auto(stufe, lack, false, kombi).alles(), Transform3D(Basis.from_scale(mass), Vector3.ZERO))
	var r := rad(stufe)
	for t: Transform3D in raeder(mass.z):
		a.dazu(r, t)
	return a


static func gelaende(stufe := 2, lack := Netz.LACK) -> Netz:
	"""bib_objekte.gd «suv» (4,6 × 1,8 × 1,7 m): der Kombi höher gesetzt, grosse Räder, breite schwarze Radläufe und Schürzen bis tief hinunter"""
	var a := Netz.new(stufe)
	var s := Vector3(1.0, 1.10, 1.055)
	var hoch := 0.135
	a.dazu(auto(stufe, lack, false, true).alles(), Transform3D(Basis.from_scale(s), Vector3(0, hoch, 0)))
	var r := rad(stufe, 0.385)
	for t: Transform3D in raeder(s.z, 0.385, 0.785):
		a.dazu(r, t)
	var schwarz := Color(0.075, 0.075, 0.08)
	for v: float in [1.0, -1.0]:
		for m: float in [-1.35, 1.35]:                                # Radlauf: ein Bogen aus Kunststoff deckt die Lücke über dem Rad
			var ringe := []
			var n := a.seg(12, 10, 6)
			for i in range(n + 1):
				var w := lerpf(-0.22, PI + 0.22, float(i) / n)
				var q := Vector3(0, sin(w), -cos(w))
				ringe.append([Vector3(0.865 * v, 0.395, m * s.z) + q * 0.428, 0.055, 0.032, 3.5, Basis(Vector3.RIGHT, q, Vector3.RIGHT.cross(q))])
			a.schlauch("matt", ringe, a.seg(8, 6, 4), schwarz)
		a.polster("matt", Vector3(0.845 * v, 0.325, 0), Vector3(0.15, 0.16, 1.94), 0.05, schwarz)                 # Schweller
		a.polster("matt", Vector3(0, 0.345, 2.085 * v), Vector3(1.50, 0.17, 0.30), 0.08, schwarz)                  # Schürze vorn und hinten
		a.polster("matt", Vector3(0, 0.345, 1.95 * v), Vector3(1.72, 0.15, 0.16), 0.05, schwarz)
		a.polster("alu", Vector3(0, 0.30, 2.215 * v), Vector3(0.72, 0.07, 0.06), 0.025, Color(0.6, 0.61, 0.63))
	return a
