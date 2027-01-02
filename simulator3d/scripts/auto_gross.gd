extends RefCounted
## Fahrzeuge (Nr. haeuser-3, Punkt 4): Lieferwagen und Wohnmobil, erfundene Formen. Masse wie actor.gd _build_car «van» und fahrzeuge.gd
## build_camper, parkiert wie bib_objekte.gd _k_car «van» und _k_motorhome (Länge, Aufbau Alkoven oder integriert). Vorn = -z.

const Netz = preload("res://scripts/auto_netz.gd")
const Karosserie = preload("res://scripts/auto_karosserie.gd")
const Pkw = preload("res://scripts/auto_pkw.gd")
const SCHWARZ := Karosserie.SCHWARZ
const HELL := Color(0.95, 0.96, 0.98)
const ROT := Color(0.75, 0.04, 0.03)
const ORANGE := Color(0.85, 0.45, 0.05)

const VAN := {"vorn": -2.175, "hinten": 2.30, "halb": 0.965, "bug": [0.55, 2.9], "heck": [0.22, 4.5], "unten": 0.22, "kante": 0.06, "gurt": 0.17,
		"oben": [[-2.175, 0.86], [-2.0, 0.93], [-1.6, 1.05], [-1.3, 1.10], [0.0, 1.12], [2.30, 1.12]], "wolb": [0.04, 0.0],
		"raeder": [-1.35, 1.35], "rad_y": 0.33, "bogen": 0.385, "kasten": 0.52,
		"einzug": {"v": [[0.2, 0.07], [0.32, 0.0], [0.5, 0.0], [0.58, 0.02], [0.9, 0.09]], "h": [[0.2, 0.03], [0.34, 0.0], [0.5, 0.0], [0.56, 0.02], [1.1, 0.02]],
			"s": [[0.22, 0.04], [0.32, 0.01], [0.6, 0.0], [0.95, 0.004], [1.12, 0.02]]},
		"saeulen": [[0.80, -1.40, 0.70, -0.72, "lack"], [0.875, -1.02, 0.80, -0.50, "glas"], [0.905, -0.16, 0.845, -0.14, "lack"],
			[0.91, 0.9, 0.85, 0.9, "lack"], [0.905, 2.10, 0.845, 2.06, "lack"], [0.80, 2.255, 0.76, 2.20, "glas"]],
		"dach": {"y": 2.03, "wolb": 0.045, "breit": 0.90, "mitte": 0.7, "lang": 1.6, "fall": 0.05, "fuss": [0.13, 0.015], "bauch": 0.02, "kante": 0.09},
		"glas_oben": 0.72, "haube_bis": -1.40, "heck_ab": 2.255, "fuss": [0.17, 0.02], "tuer": [-1.0, -0.1], "tuer_saeule": [0, 0, 0]}


static func lieferwagen(stufe := 2, lack := Netz.LACK, einzeln := false) -> Karosserie:
	var k := Karosserie.new(VAN, stufe, lack, einzeln)
	k.haut()
	k.aufbau()
	var ende := k.laenge()
	# Front: Stossfänger schwarz, Gitter, hohe Scheinwerfer
	k.fleck("haupt", "matt", 0.0, k.s_z(-1.76), [0.24, 0.475, 0.24, 0.475], 0.005, Color(0.11, 0.11, 0.115), {"na": 14, "nb": 3, "ganz": true})
	k.fleck("haupt", "glanz", 0.0, k.s_x(0.47, true), [0.56, 0.75, 0.57, 0.73], 0.005, SCHWARZ, {"na": 8, "nb": 3})
	if stufe > 0:
		for i in range(3):
			var y := 0.60 + 0.045 * i
			k.fleck("haupt", "alu", 0.0, k.s_x(0.45, true), [y, y + 0.014, y + 0.003, y + 0.016], 0.012, Color(0.45, 0.46, 0.48), {"na": 8, "nb": 1})
	var l0 := k.s_x(0.505, true)
	var l1 := k.s_z(-1.86)
	k.fleck("haupt", "glanz", l0, l1, [0.575, 0.765, 0.655, 0.875], 0.006, Color(0.1, 0.105, 0.115), {"na": 14, "nb": 4, "rund": 4.5})
	for e in [[0.60, 0.685, 0.048], [0.72, 0.715, 0.036]]:
		var s := k.s_x(e[0], true)
		k.fleck("haupt", "chrom", s - e[2] * 1.3, s + e[2] * 1.3, [e[1] - e[2] * 1.3, e[1] + e[2] * 1.3, e[1] - e[2] * 1.3, e[1] + e[2] * 1.3], 0.009, Color(0.6, 0.62, 0.65), {"na": 12, "nb": 2, "rund": 2.0})
		k.fleck("licht", "glanz", s - e[2], s + e[2], [e[1] - e[2], e[1] + e[2], e[1] - e[2], e[1] + e[2]], 0.012, HELL, {"na": 12, "nb": 4, "rund": 2.0, "dom": 0.012})
	k.fleck("blink", "glanz", l1 - 0.15, l1 - 0.035, [0.70, 0.80, 0.72, 0.83], 0.010, ORANGE, {"na": 6, "nb": 2, "rund": 5.0})
	# Heck: schmale hohe Leuchten, Stossfänger, Flügeltüren, Kennzeichen
	k.fleck("haupt", "matt", k.s_z(2.10), ende, [0.24, 0.45, 0.24, 0.45], 0.006, Color(0.11, 0.11, 0.115), {"na": 12, "nb": 3, "ganz": true})
	var h0 := k.s_x(0.90, false)
	var h1 := k.s_x(0.79, false)
	k.fleck("haupt", "glanz", h0, h1, [0.66, 1.05, 0.66, 1.05], 0.005, Color(0.22, 0.012, 0.012), {"na": 6, "nb": 6, "rund": 6.0})
	k.fleck("schluss", "glanz", h0 + 0.012, h1 - 0.012, [0.86, 1.02, 0.86, 1.02], 0.010, ROT, {"na": 6, "nb": 3, "rund": 6.0})
	k.fleck("blink", "glanz", h0 + 0.015, h1 - 0.015, [0.765, 0.84, 0.765, 0.84], 0.010, ORANGE, {"na": 4, "nb": 1})
	k.fleck("haupt", "glanz", h0 + 0.015, h1 - 0.015, [0.69, 0.745, 0.69, 0.745], 0.010, Color(0.85, 0.85, 0.85), {"na": 4, "nb": 1})
	_schild(k, 0.0, k.s_x(0.255, true), 0.36)
	_schild(k, k.s_x(0.255, false), ende, 0.56)
	var h := k.teil("haupt")
	h.polster("lack", Vector3(0, 1.57, 2.262), Vector3(0.07, 0.94, 0.05), 0.02, k.lack)                        # Steg zwischen den Heckscheiben
	h.kiste("matt", Vector3(0, 0.79, 2.285), Vector3(0.008, 0.62, 0.012), k.lack.darkened(0.82))
	h.kiste("matt", Vector3(0, 1.57, 2.288), Vector3(0.008, 0.90, 0.004), k.lack.darkened(0.82))
	h.polster("matt", Vector3(0.10, 0.92, 2.295), Vector3(0.13, 0.05, 0.03), 0.012, SCHWARZ)
	# Seite: Leiste, Türfugen, Schiebetür rechts mit Schiene, Griffe
	k.fleck("haupt", "matt", k.s_z(-0.95), k.s_z(0.95), [0.24, 0.30, 0.24, 0.30], 0.004, SCHWARZ, {"na": 12, "nb": 1})
	k.fleck("tuer", "matt", k.s_z(-0.93), k.s_z(-0.13), [0.56, 0.625, 0.56, 0.625], 0.010, Color(0.11, 0.11, 0.115), {"na": 8, "nb": 2})
	k.fleck("haupt", "matt", k.s_z(-0.07), k.s_z(0.93), [0.56, 0.625, 0.56, 0.625], 0.010, Color(0.11, 0.11, 0.115), {"na": 8, "nb": 2})
	k.fleck("haupt", "matt", k.s_z(1.76), k.s_z(2.08), [0.56, 0.625, 0.56, 0.625], 0.010, Color(0.11, 0.11, 0.115), {"na": 4, "nb": 2})
	k.fuge(-1.0, 0.73, 1.10)
	k.fuge(-0.1, 0.32, 1.11)
	k.fuge(1.0, 0.56, 1.11)
	for seite: float in [1.0, -1.0]:
		var tn := k.teil(("tuer_r" if seite > 0.0 else "tuer_l") if einzeln else "haupt")
		if stufe > 0:
			for g in [[-0.22, tn], [0.06 if seite > 0.0 else 99.0, h]]:
				if float(g[0]) < 9.0:
					g[1].polster("matt", k.ort(k.s_z(g[0]), 0.96, seite) + Vector3(0.018 * seite, 0, 0), Vector3(0.022, 0.03, 0.17), 0.01, SCHWARZ)
			for e in [[-0.1, 1.15, 1.90], [1.0, 1.15, 1.90]]:             # Fugen im Aufbau
				h.kiste("matt", Vector3(seite * 0.918, (e[1] + e[2]) / 2.0, e[0]), Vector3(0.006, e[2] - e[1], 0.007), k.lack.darkened(0.82), Basis(Vector3.BACK, seite * 0.066))
			h.kiste("matt", Vector3(seite * 0.935, 1.16, 1.52), Vector3(0.02, 0.022, 0.96), SCHWARZ)
			for e in [[0.10, 0.90], [1.12, 1.96]]:                          # eingeprägte Felder
				h.polster("lack", Vector3(seite * 0.914, 1.50, (e[0] + e[1]) / 2.0), Vector3(0.018, 0.52, e[1] - e[0]), 0.008, k.lack, Basis(Vector3.BACK, seite * 0.066))
		_spiegel(tn, Vector3(0.90 * seite, 1.17, -0.93), seite, k.lack)
	if stufe > 0:
		for e in [[-0.55, 0.04], [0.06, 0.60]]:
			h.rohr("matt", [Vector3(e[0], 1.135, -1.555 + 0.16 * absf(e[0])), Vector3(e[1], 1.25, -1.45 + 0.12 * absf(e[1]))], 0.008, SCHWARZ, 5, 1)
		h.kiste("innen", Vector3(0, 0.50, -0.6), Vector3(1.74, 0.03, 1.5), Color(0.1, 0.1, 0.105))
		h.kiste("innen", Vector3(0, 0.72, -1.16), Vector3(1.70, 0.6, 0.03), Pkw.DUNKEL)
		h.kiste("innen", Vector3(0, 1.25, -0.02), Vector3(1.72, 1.52, 0.03), Color(0.42, 0.42, 0.42))             # Trennwand
		Pkw.vorn_innen(h, Vector3(0, 0.24, -0.52), 0.80, 0.56)
		h.polster("glanz", Vector3(0, 1.80, -0.80), Vector3(0.2, 0.06, 0.02), 0.009, Color(0.06, 0.06, 0.065))
		for s: float in [1.0, -1.0]:
			h.polster("lack", Vector3(0.87 * s, 0.34, -0.55), Vector3(0.12, 0.16, 0.95), 0.03, k.lack.darkened(0.2))
			h.polster("lack", Vector3(0.865 * s, 0.75, -0.06), Vector3(0.1, 0.72, 0.08), 0.02, k.lack.darkened(0.2))
			h.polster("lack", Vector3(0.865 * s, 0.85, -1.03), Vector3(0.1, 0.46, 0.06), 0.02, k.lack.darkened(0.2))
			var tn := k.teil(("tuer_r" if s > 0.0 else "tuer_l") if einzeln else "haupt")
			tn.polster("innen", Vector3(0.87 * s, 0.80, -0.55), Vector3(0.05, 0.56, 0.82), 0.02, Pkw.DUNKEL)
			tn.polster("leder", Vector3(0.83 * s, 0.93, -0.50), Vector3(0.07, 0.05, 0.5), 0.022, Pkw.NAHT)
	return k


static func _schild(k: Karosserie, a: float, b: float, y: float) -> void:
	"""Kennzeichen ohne Nummer"""
	k.fleck("haupt", "matt", a, b, [y - 0.065, y + 0.065, y - 0.065, y + 0.065], 0.012 + (0.014 if k.stufe == 0 else 0.007 if k.stufe == 1 else 0.0), SCHWARZ, {"na": 4, "nb": 1})
	k.fleck("haupt", "matt", a + (0.012 if a > 0.0 else 0.0), b - (0.012 if a == 0.0 else 0.0), [y - 0.055, y + 0.055, y - 0.055, y + 0.055], 0.021 + (0.015 if k.stufe == 0 else 0.005 if k.stufe == 1 else 0.0), Color(0.9, 0.9, 0.88), {"na": 4, "nb": 1})


static func _spiegel(h: Netz, m: Vector3, s: float, lack: Color, hoch := 0.15) -> void:
	"""hoher Spiegel für Lieferwagen und Wohnmobil"""
	h.rohr("matt", [m, m + Vector3(0.05 * s, 0.03, -0.02)], 0.022, SCHWARZ, h.seg(8, 6, 4), 1)
	var b := Basis(Vector3.UP, 0.12 * s)
	var c := m + Vector3(0.105 * s, hoch * 0.9, -0.01)
	h.polster("lack", c, Vector3(0.15, hoch * 2.0, 0.085), 0.035, lack, b)
	h.polster("chrom", c + b * Vector3(0, 0, 0.042), Vector3(0.125, hoch * 1.75, 0.012), 0.005, Color(0.75, 0.8, 0.85), b)


static func van_raeder() -> Array:
	return Pkw.raeder(1.0, 0.33, 0.84)


static func van_rad(stufe := 2) -> Netz:
	var n := Netz.new(stufe)
	n.rad(Transform3D(), 0.33, 0.22, 0.215, "stahl", Color(0.62, 0.63, 0.65))
	return n


static func van_parkiert(stufe := 2, lack := Netz.LACK, mass := Vector3(0.95, 1.035, 1.11)) -> Netz:
	"""auf die Masse der Bibliothek gestreckt (5,0 × 1,8 × 2,15 m)"""
	var a := Netz.new(stufe)
	a.dazu(lieferwagen(stufe, lack).alles(), Transform3D(Basis.from_scale(mass), Vector3(0, 0, -0.07)))
	var r := van_rad(stufe)
	for t: Transform3D in Pkw.raeder(mass.z, 0.33, 0.84 * mass.x):
		a.dazu(r, t.translated(Vector3(0, 0, -0.07)))
	return a


# ---- Wohnmobil ------------------------------------------------------------------------------------------------------------
static func _kabine_form(z: float, rad_z: float, integriert: bool) -> Dictionary:
	"""Führerhaus mit steiler Front; z = Front, rad_z = Vorderachse. Hinten steckt es im Aufbau"""
	var f := {"vorn": z, "hinten": z + 2.3, "halb": 1.075, "bug": [0.34, 3.4], "heck": [0.1, 6.0], "unten": 0.36, "kante": 0.05, "gurt": 0.16,
			"oben": [[z, 1.08], [z + 0.14, 1.16], [z + 0.4, 1.22], [z + 2.3, 1.23]], "wolb": [0.0, 0.0], "raeder": [rad_z], "rad_y": 0.38, "bogen": 0.435, "kasten": 0.66,
			"einzug": {"v": [[0.36, 0.05], [0.44, 0.0], [0.62, 0.0], [0.68, 0.025], [1.1, 0.055]], "h": [[0.36, 0.0], [1.1, 0.0]], "s": [[0.36, 0.03], [0.46, 0.0], [0.9, 0.0], [1.23, 0.03]]},
			"saeulen": [[0.86, z + 0.17, 0.80, z + 0.72, "lack"], [0.985, z + 0.30, 0.91, z + 0.84, "glas"], [1.0, z + 1.20, 0.935, z + 1.22, "lack"],
				[1.0, z + 1.95, 0.935, z + 1.95, "lack"], [0.9, z + 2.2, 0.85, z + 2.2, "lack"]],
			"dach": {"y": 2.22, "wolb": 0.03, "breit": 0.97, "mitte": z + 1.4, "lang": 1.0, "fall": 0.02, "fuss": [0.07, 0.0], "bauch": 0.02, "kante": 0.05},
			"glas_oben": 0.8, "haube_bis": z + 0.17, "heck_ab": z + 2.2, "fuss": [0.09, 0.0], "tuer": [z + 0.21, z + 1.21], "tuer_saeule": [0, 0, 0]}
	if integriert:
		f["halb"] = 1.13
		f["bug"] = [0.45, 2.8]
		f["saeulen"] = [[0.90, z + 0.24, 0.84, z + 0.60, "lack"], [1.04, z + 0.42, 1.0, z + 0.74, "glas"], [1.055, z + 1.20, 1.03, z + 1.22, "lack"],
				[1.055, z + 1.95, 1.03, z + 1.95, "lack"], [0.95, z + 2.2, 0.9, z + 2.2, "lack"]]
		f["dach"] = {"y": 3.02, "wolb": 0.05, "breit": 1.07, "mitte": z + 1.6, "lang": 1.3, "fall": 0.10, "fuss": [0.12, 0.0], "bauch": 0.05, "kante": 0.14}
		f["glas_oben"] = 0.55
		f["haube_bis"] = z + 0.24
		f["fuss"] = [0.12, 0.0]
	return f


static func wohnmobil(stufe := 2, lack := Netz.LACK, einzeln := false, lang := 6.75, o := {}) -> Dictionary:
	"""Teile ohne Räder, Mitte der Länge bei z 0. o: achse_v, achse_h (Abstand von Front und Heck), integriert, bib (Fenster liefert die Bibliothek),
	hoch (Oberkante), streifen"""
	var z := -lang / 2.0
	var hinten := lang / 2.0
	var integriert := bool(o.get("integriert", false))
	var oben := float(o.get("hoch", 3.0))
	var dunkel := Color(0.24, 0.25, 0.27)
	var achse_v := z + float(o.get("achse_v", 0.91))
	var achse_h := hinten - float(o.get("achse_h", 1.27))
	var k := Karosserie.new(_kabine_form(z, achse_v, integriert), stufe, lack, einzeln)
	k.haut()
	k.aufbau()
	var h := k.teil("haupt")
	# Front: Stossfänger, Gitter, Lampen wie GEO «camper» (x 0,78 auf 0,78 m)
	k.fleck("haupt", "matt", 0.0, k.s_z(achse_v - 0.45), [0.38, 0.56, 0.38, 0.56], 0.006, Color(0.11, 0.11, 0.115), {"na": 14, "nb": 3, "ganz": true})
	k.fleck("haupt", "glanz", 0.0, k.s_x(0.56, true), [0.70, 0.90, 0.70, 0.89], 0.005, SCHWARZ, {"na": 8, "nb": 3})
	if stufe > 0:
		for i in range(4):
			var y := 0.73 + 0.04 * i
			k.fleck("haupt", "alu", 0.0, k.s_x(0.54, true), [y, y + 0.012, y, y + 0.012], 0.012, Color(0.45, 0.46, 0.48), {"na": 8, "nb": 1})
	k.fleck("haupt", "glanz", k.s_x(0.60, true), k.s_x(1.02, true), [0.67, 0.89, 0.69, 0.92], 0.006, Color(0.1, 0.105, 0.115), {"na": 14, "nb": 4, "rund": 4.5})
	for e in [[0.72, 0.78, 0.062], [0.88, 0.78, 0.045]]:
		var s := k.s_x(e[0], true)
		k.fleck("haupt", "chrom", s - e[2] * 1.25, s + e[2] * 1.25, [e[1] - e[2] * 1.25, e[1] + e[2] * 1.25, e[1] - e[2] * 1.25, e[1] + e[2] * 1.25], 0.009, Color(0.6, 0.62, 0.65), {"na": 12, "nb": 2, "rund": 2.0})
		k.fleck("licht", "glanz", s - e[2], s + e[2], [e[1] - e[2], e[1] + e[2], e[1] - e[2], e[1] + e[2]], 0.012, HELL, {"na": 12, "nb": 4, "rund": 2.0, "dom": 0.012})
	k.fleck("blink", "glanz", k.s_x(0.965, true), k.s_x(1.01, true), [0.73, 0.86, 0.73, 0.87], 0.011, ORANGE, {"na": 4, "nb": 2})
	_schild(k, 0.0, k.s_x(0.255, true), 0.47)
	if stufe > 0:
		for e in [[-0.60, 0.04], [0.06, 0.66]]:
			h.rohr("matt", [Vector3(e[0], 1.24, z + 0.07), Vector3(e[1], 1.38, z + (0.16 if integriert else 0.19))], 0.009, SCHWARZ, 5, 1)
		h.kiste("innen", Vector3(0, 0.66, z + 1.2), Vector3(1.9, 0.03, 1.9), Color(0.1, 0.1, 0.105))
		h.kiste("innen", Vector3(0, 1.45, z + 1.92), Vector3(1.94, 1.6, 0.03), Color(0.50, 0.46, 0.40))
		Pkw.vorn_innen(h, Vector3(0, 0.36, z + 1.02), 0.90, 0.58)
		for s: float in [1.0, -1.0]:
			var tn := k.teil(("tuer_r" if s > 0.0 else "tuer_l") if einzeln else "haupt")
			tn.polster("innen", Vector3(0.965 * s, 1.03, z + 0.78), Vector3(0.05, 0.36, 0.72), 0.02, Pkw.DUNKEL)
			tn.polster("matt", k.ort(k.s_z(z + 1.08), 1.06, s) + Vector3(0.018 * s, 0, 0), Vector3(0.022, 0.03, 0.17), 0.01, SCHWARZ)
			h.polster("lack", Vector3(0.96 * s, 0.84, z + 1.27), Vector3(0.1, 0.72, 0.08), 0.02, lack.darkened(0.2))
	k.fuge(z + 1.21, 0.9, 1.2)
	for s: float in [1.0, -1.0]:
		_spiegel(k.teil(("tuer_r" if s > 0.0 else "tuer_l") if einzeln else "haupt"), Vector3((1.03 if integriert else 0.99) * s, 1.36, z + 0.46), s, lack, 0.17)
	if einzeln:                                                     # rechts ist die Kabinentür fest, dort dreht die Wohnraumtür (fahrzeuge.gd DOORS)
		h.dazu(k.teile["tuer_r"])
		k.teile.erase("tuer_r")
	# Aufbau
	var a0 := z + 1.76
	var unten := 0.5
	h.polster("lack", Vector3(0, (unten + oben) / 2.0, (a0 + hinten) / 2.0), Vector3(2.3, oben - unten, hinten - a0), 0.09, lack)
	h.polster("matt", Vector3(0, 0.50, (a0 + hinten) / 2.0), Vector3(2.2, 0.16, hinten - a0 - 0.1), 0.05, Color(0.2, 0.2, 0.21))
	if not integriert:                                              # Alkoven mit runder Nase
		var p := PackedVector2Array()
		for e in [[2.05, 2.24], [0.62, 2.24], [0.46, 2.29], [0.39, 2.40], [0.38, 2.52], [0.42, 2.66], [0.53, 2.82], [0.70, 2.93], [0.92, 2.985], [1.2, 3.0], [2.05, 3.0]]:
			p.append(Vector2(z + e[0], e[1] + (oben - 3.0)))
		h.platte("lack", p, 2.28, Transform3D(Basis(Vector3.BACK, Vector3.UP, Vector3.LEFT), Vector3.ZERO), lack, 0.05 if stufe > 0 else 0.0)
	var st: Color = o.get("streifen", Color(0.35, 0.38, 0.42))
	for s: float in [1.0, -1.0]:
		var x := 1.15 * s
		h.polster("matt", Vector3(x, 1.15, (a0 + hinten) / 2.0), Vector3(0.012, 0.12, hinten - a0 - 0.14), 0.004, st)
		if stufe > 0:
			h.polster("matt", Vector3(x, 1.02, (a0 + hinten) / 2.0 + 0.3), Vector3(0.012, 0.035, hinten - a0 - 0.8), 0.004, st.lightened(0.25))
		# Radlauf hinten: dunkler Ausschnitt mit Kante
		var bogen := PackedVector2Array([Vector2(-0.47, 0.42), Vector2(0.47, 0.42)])
		var n := h.seg(12, 8, 5)
		for i in range(n + 1):
			var w := PI * i / n
			bogen.append(Vector2(cos(w) * 0.47, 0.42 + sin(w) * 0.40))
		h.platte("matt", bogen, 0.02, Transform3D(Basis(Vector3(0, 0, -s), Vector3.UP, Vector3(s, 0, 0)), Vector3(x, 0, achse_h)), SCHWARZ)
	# Fenster: [Seite, Mitte z, Breite]; bei der Bibliothek leuchten ihre eigenen Scheiben, hier steht nur der Rahmen
	var bib := bool(o.get("bib", false))
	for e in ([[1.0, 1.6, 1.3], [-1.0, 2.2, 1.1]] if bib else [[1.0, 2.15, 0.95], [1.0, -0.35, 0.95], [-1.0, 2.15, 0.95], [-1.0, -0.35, 0.95]]):
		_fenster(h, Vector3(1.15 * float(e[0]), 2.0 if bib else 2.05, e[1]), Basis(Vector3(0, 0, -float(e[0])), Vector3.UP, Vector3(float(e[0]), 0, 0)), e[2], 0.6, bib)
	_fenster(h, Vector3(0, 2.0, hinten), Basis(), 1.4 if bib else 1.2, 0.9 if bib else 0.7, bib)
	# Heck: Leuchten, Stossfänger, Kennzeichen, Leiter
	h.polster("matt", Vector3(0, 0.47, hinten + 0.02), Vector3(2.22, 0.2, 0.12), 0.05, Color(0.15, 0.15, 0.155))
	for s: float in [1.0, -1.0]:
		h.polster("glanz", Vector3(1.0 * s, 0.92, hinten), Vector3(0.18, 0.46, 0.05), 0.02, Color(0.22, 0.012, 0.012))
		k.teil("schluss").polster("glanz", Vector3(1.0 * s, 1.02, hinten + 0.02), Vector3(0.14, 0.18, 0.025), 0.01, ROT)
		k.teil("blink_r" if s > 0.0 else "blink_l").polster("glanz", Vector3(1.0 * s, 0.86, hinten + 0.02), Vector3(0.14, 0.1, 0.025), 0.01, ORANGE)
		h.polster("glanz", Vector3(1.0 * s, 0.75, hinten + 0.02), Vector3(0.14, 0.06, 0.025), 0.01, Color(0.85, 0.85, 0.85))
	h.polster("matt", Vector3(0, 0.80, hinten + 0.004), Vector3(0.53, 0.13, 0.014), 0.005, SCHWARZ)
	h.polster("matt", Vector3(0, 0.80, hinten + 0.010), Vector3(0.50, 0.11, 0.014), 0.005, Color(0.9, 0.9, 0.88))
	if stufe > 0:
		for x: float in [-0.95, -0.72]:                                # Leiter links hinten
			h.rohr("alu", [Vector3(x, 1.25, hinten), Vector3(x, 1.28, hinten + 0.05), Vector3(x, oben, hinten + 0.05), Vector3(x, oben + 0.06, hinten - 0.12)], 0.013, Color(0.7, 0.71, 0.73), 6, 2)
		for i in range(6):
			h.rohr("alu", [Vector3(-0.95, 1.4 + 0.27 * i, hinten + 0.05), Vector3(-0.72, 1.4 + 0.27 * i, hinten + 0.05)], 0.011, Color(0.7, 0.71, 0.73), 6, 1)
	# Dach: Luken, Solarplatte; Markise rechts; Klappen
	h.polster("matt", Vector3(0, oben + 0.03, 0.9), Vector3(0.75, 0.08, 0.6), 0.03, Color(0.85, 0.85, 0.85))
	h.polster("glanz", Vector3(0, oben + 0.02, 2.05), Vector3(1.25, 0.035, 0.75), 0.01, Color(0.05, 0.07, 0.14))
	h.polster("lack", Vector3(1.19, oben - 0.13, (a0 + hinten) / 2.0 + 0.2), Vector3(0.12, 0.12, hinten - a0 - 1.0), 0.04, lack.darkened(0.06))
	if stufe > 0:
		for e in [[-1.0, 0.55, 0.8, 0.7, 0.42], [1.0, hinten - 0.42, 0.85, 0.5, 0.5]]:
			_klappe(h, Vector3(1.15 * float(e[0]), e[2], e[1]), float(e[0]), e[3], e[4], lack)
	# Wohnraumtür rechts (fahrzeuge.gd DOORS: z 0,35 … 1,07, Anschlag vorn; Bibliothek: Mitte bei z -0,3)
	var tz := -0.3 if bib else 0.96
	var tb := 0.75 if bib else 0.72
	var tn2 := k.teil("tuer_r" if einzeln else "haupt")
	h.polster("matt", Vector3(1.148, 1.4, tz), Vector3(0.014, 1.97, tb + 0.05), 0.004, lack.darkened(0.55))
	tn2.polster("lack", Vector3(1.165, 1.4, tz), Vector3(0.035, 1.93, tb), 0.015, lack.darkened(0.04))
	_fenster(tn2, Vector3(1.182, 1.92, tz), Basis(Vector3(0, 0, -1), Vector3.UP, Vector3.RIGHT), 0.42, 0.5, false)
	tn2.polster("matt", Vector3(1.19, 1.35, tz + tb / 2.0 - 0.1), Vector3(0.03, 0.05, 0.13), 0.012, SCHWARZ)
	return k.teile


static func _klappe(h: Netz, m: Vector3, s: float, b: float, hoch: float, lack: Color) -> void:
	h.polster("matt", m, Vector3(0.008, hoch + 0.014, b + 0.014), 0.003, lack.darkened(0.6))
	h.polster("lack", m + Vector3(0.003 * s, 0, 0), Vector3(0.010, hoch, b), 0.004, lack)
	h.polster("matt", m + Vector3(0.008 * s, hoch * 0.36, 0), Vector3(0.012, 0.03, 0.08), 0.005, SCHWARZ)


static func _fenster(h: Netz, m: Vector3, b: Basis, breit: float, hoch: float, nur_rahmen: bool) -> void:
	"""Wohnraumfenster mit runden Ecken, Rahmen und Vorhängen; b.z = nach aussen"""
	var t := Transform3D(b, m)
	h.platte("matt", Netz.rund_eck(-breit / 2.0 - 0.045, -hoch / 2.0 - 0.045, breit / 2.0 + 0.045, hoch / 2.0 + 0.045, 0.08, h.seg(4, 2, 1)), 0.022, t, Color(0.16, 0.17, 0.18))
	if nur_rahmen:
		return
	h.platte("glanz", Netz.rund_eck(-breit / 2.0, -hoch / 2.0, breit / 2.0, hoch / 2.0, 0.055, h.seg(4, 2, 1)), 0.03, t, Color(0.10, 0.125, 0.15))
	if h.stufe > 0:
		for s: float in [1.0, -1.0]:
			h.platte("glanz", Netz.rund_eck(s * breit * 0.40 - breit * 0.07, -hoch / 2.0 + 0.03, s * breit * 0.40 + breit * 0.07, hoch / 2.0 - 0.03, 0.02, 1), 0.033, t, Color(0.42, 0.40, 0.36))


static func wm_raeder(lang: float, achse_v: float, achse_h: float) -> Array:
	var out := []
	for z: float in [-lang / 2.0 + achse_v, lang / 2.0 - achse_h]:
		for s: float in [1.0, -1.0]:
			out.append(Transform3D(Basis(Vector3.UP, 0.0 if s > 0.0 else PI), Vector3(0.96 * s, 0.38, z)))
	return out


static func wm_rad(stufe := 2) -> Netz:
	var n := Netz.new(stufe)
	n.rad(Transform3D(), 0.38, 0.25, 0.235, "stahl", Color(0.66, 0.67, 0.69))
	return n


static func wm_parkiert(stufe := 2, lack := Netz.LACK, lang := 7.0, o := {}) -> Netz:
	var q := {"achse_v": 1.1, "achse_h": 1.3, "hoch": 3.1, "bib": true}
	q.merge(o, true)
	var a := Netz.new(stufe)
	var t := wohnmobil(stufe, lack, false, lang, q)
	for k: String in t:
		a.dazu(t[k])
	var r := wm_rad(stufe)
	for l: Transform3D in wm_raeder(lang, q["achse_v"], q["achse_h"]):
		a.dazu(r, l)
	return a
