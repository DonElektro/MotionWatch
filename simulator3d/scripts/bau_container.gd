extends RefCounted
## Baustelle (Nr. haeuser-3, Punkt 6): Lagercontainer (6,0 × 2,6 × 2,45 m, scenes.gd prop «container») und Bürocontainer (6,0 × 2,6 × 2,4 m,
## scenes.gd _baustelle). Ursprung am Boden in der Mitte, lang in x, vorn = +z. Beim Büro sitzen Tür (Angel bei x 1,5, z 1,22, 0,9 × 2,0 m)
## und Fenster (Mitte x -1,5, y 1,6, 1,0 × 0,6 m) genau dort, wo der Türsensor und die leuchtende Scheibe heute sind. Keine Aufschriften.

const Netz = preload("res://scripts/bau_netz.gd")
const STAHL := Color(0.60, 0.61, 0.62)
const DUNKEL := Color(0.16, 0.17, 0.18)
const BL := 0.10                                     # Dicke der Rahmen


static func lager(col: Color, stufe := 2) -> Netz:
	var b := Netz.new(stufe, col.r)
	var l := 6.0
	var ho := 2.6
	var t := 2.45
	var d := col.darkened(0.12)
	_rahmen(b, l, ho, t, d, true)
	for s: float in [-1.0, 1.0]:                          # Seiten und Stirnwand mit Sicken
		_sicken(b, Transform3D(Basis(Vector3(s, 0, 0), Vector3.UP, Vector3(0, 0, s)), Vector3(0, 0.18, s * (t / 2.0 - 0.02))), l - 0.24, ho - 0.30, col, [0.50, 0.30, 0.27][stufe])
	_sicken(b, Transform3D(Basis(Vector3(0, 0, 1), Vector3.UP, Vector3(-1, 0, 0)), Vector3(-l / 2.0 + 0.02, 0.18, 0)), t - 0.24, ho - 0.30, col, [0.55, 0.30, 0.27][stufe])
	b.h.kiste(0, Vector3(0, ho - 0.055, 0), Vector3(l - 0.16, 0.06, t - 0.16), col)
	if stufe > 0:
		for i in range(18):                               # Dach leicht gewellt
			b.h.kiste(0, Vector3(-2.72 + 0.32 * i, ho - 0.018, 0), Vector3(0.15, 0.025, t - 0.26), col, Basis(), ["y-"])
	_tueren(b, l, ho, t, col)
	return b


static func _rahmen(b: Netz, l: float, ho: float, t: float, d: Color, ecken: bool) -> void:
	for x: float in [-1.0, 1.0]:
		for z: float in [-1.0, 1.0]:
			b.h.kiste(0, Vector3(x * (l - BL) / 2.0, ho / 2.0, z * (t - BL) / 2.0), Vector3(BL, ho, BL), d)
			if ecken:                                       # Eckbeschläge mit Loch
				for y: float in [0.06, ho - 0.06]:
					b.h.kiste(0, Vector3(x * (l / 2.0 - 0.085), y, z * (t / 2.0 - 0.075)), Vector3(0.18, 0.12, 0.16), d.darkened(0.15))
					if b.stufe > 0:
						b.h.kiste(0, Vector3(x * (l / 2.0 - 0.09), y, z * (t / 2.0 + 0.006)), Vector3(0.07, 0.05, 0.004), DUNKEL.darkened(0.5))
						b.h.kiste(0, Vector3(x * (l / 2.0 + 0.006), y, z * (t / 2.0 - 0.08)), Vector3(0.004, 0.05, 0.07), DUNKEL.darkened(0.5))
	for z: float in [-1.0, 1.0]:
		b.h.kiste(0, Vector3(0, 0.09, z * (t / 2.0 - 0.05)), Vector3(l - BL, 0.16, BL), d)
		b.h.kiste(0, Vector3(0, ho - 0.06, z * (t / 2.0 - 0.04)), Vector3(l - BL, 0.11, 0.08), d)
		if b.stufe > 0 and ecken:                           # Staplertaschen
			for x: float in [-0.95, 0.95]:
				b.h.kiste(0, Vector3(x, 0.085, z * (t / 2.0 + 0.002)), Vector3(0.34, 0.10, 0.006), DUNKEL.darkened(0.5))
	for x: float in [-1.0, 1.0]:
		b.h.kiste(0, Vector3(x * (l / 2.0 - 0.05), 0.09, 0), Vector3(BL, 0.16, t - BL), d)
		b.h.kiste(0, Vector3(x * (l / 2.0 - 0.05), ho - 0.06, 0), Vector3(BL, 0.11, t - BL), d)
	b.h.kiste(0, Vector3(0, 0.12, 0), Vector3(l - 0.2, 0.06, t - 0.2), DUNKEL)


static func _sicken(b: Netz, t: Transform3D, breit: float, hoch: float, col: Color, teilung: float) -> void:
	"""Trapezblech in der Ebene t (x rechts, y hoch, z aussen): aussen, schräg zurück, innen, schräg vor"""
	var n := int(round(breit / teilung))
	var f := breit / n
	var tief := 0.045
	var x := -breit / 2.0
	for i in range(n):
		var p := [Vector2(x, 0), Vector2(x + f * 0.36, 0), Vector2(x + f * 0.50, -tief), Vector2(x + f * 0.86, -tief), Vector2(x + f, 0)]
		for k in range(4):
			var q0: Vector2 = p[k]
			var q1: Vector2 = p[k + 1]
			var r := (q1 - q0).normalized()
			var c := col if k == 0 else (col.darkened(0.05) if k == 2 else col.darkened(0.02))
			b.h.viereck(0, [t * Vector3(q0.x, 0, q0.y), t * Vector3(q1.x, 0, q1.y), t * Vector3(q1.x, hoch, q1.y), t * Vector3(q0.x, hoch, q0.y)], t.basis * Vector3(-r.y, 0, r.x),
					[Vector2(), Vector2(), Vector2(), Vector2()], [c.darkened(0.10), c.darkened(0.10), c, c], 0.5)
		x += f


static func _tueren(b: Netz, l: float, ho: float, t: float, col: Color) -> void:
	"""zwei Flügel am Ende +x mit vier Verschlussstangen"""
	var x := l / 2.0 - 0.03
	var tb := (t - 0.20) / 2.0
	for s: float in [-1.0, 1.0]:
		var z := s * tb / 2.0
		b.h.kiste(0, Vector3(x - 0.03, ho / 2.0, z), Vector3(0.05, ho - 0.28, tb - 0.012), col)
		if b.stufe == 0:
			continue
		for k in range(4):                                 # Querfelder
			b.h.kiste(0, Vector3(x - 0.002, 0.46 + 0.56 * k, z), Vector3(0.012, 0.44, tb - 0.14), col.lightened(0.03))
		for k in range(4):
			b.h.kiste(0, Vector3(x + 0.004, 0.42 + 0.58 * k, s * (tb - 0.02)), Vector3(0.03, 0.16, 0.08), col.darkened(0.25))    # Scharniere
		for q: float in [0.28, 0.72]:
			var zz := s * tb * q
			b.rohr(Vector3(x + 0.025, 0.14, zz), Vector3(x + 0.025, ho - 0.10, zz), 0.017, STAHL)
			for y: float in [0.24, 0.9, 1.7, ho - 0.24]:
				b.h.kiste(0, Vector3(x + 0.016, y, zz), Vector3(0.03, 0.05, 0.09), STAHL.darkened(0.2))
			b.rohr(Vector3(x + 0.032, 1.10, zz), Vector3(x + 0.032, 1.06, zz - s * 0.24), 0.012, STAHL)           # Griff
			b.h.kiste(0, Vector3(x + 0.016, 1.06, zz - s * 0.22), Vector3(0.03, 0.10, 0.06), STAHL.darkened(0.3))
	if b.stufe > 0:
		b.h.kiste(0, Vector3(x + 0.005, ho / 2.0, 0), Vector3(0.012, ho - 0.28, 0.03), DUNKEL)
		b.h.kiste(0, Vector3(x + 0.008, 1.50, -0.16), Vector3(0.006, 0.16, 0.22), Color(0.78, 0.79, 0.78))           # Schild ohne Text


static func buero(col := Color(0.15, 0.35, 0.65), stufe := 2, mit_scheibe := true, mit_tuer := false) -> Netz:
	"""mit_scheibe = eigenes Fensterglas; beim Einbau bleibt die heutige Scheibe (main.window_mat), sie leuchtet abends"""
	var b := Netz.new(stufe, 0.3)
	var l := 6.0
	var ho := 2.6
	var t := 2.4
	var hell := Color(0.80, 0.81, 0.79)
	_rahmen(b, l, ho, t, col, false)
	var oben := func(_x: float) -> float: return 2.46
	var vorn := Transform3D(Basis(), Vector3(0, 0, t / 2.0 - 0.03))
	var breit := l - 0.18
	var fe := [-2.0, 1.3, -1.0, 1.9]
	var tu := [1.5, 0.08, 2.4, 2.06]
	b.h.wand(8, vorn, breit, oben, [fe, tu], hell, 0.10, false, 0.14)
	if stufe > 0:                                        # Innenseite der Öffnungen dunkel
		b.h.kiste(0, Vector3(-1.5, 1.6, t / 2.0 - 0.16), Vector3(1.1, 0.7, 0.02), Color(0.10, 0.11, 0.12))
		b.h.kiste(0, Vector3(1.95, 1.07, t / 2.0 - 0.50), Vector3(1.0, 2.0, 0.02), Color(0.34, 0.33, 0.31))
		b.h.kiste(0, Vector3(1.95, 0.10, t / 2.0 - 0.28), Vector3(0.9, 0.03, 0.44), DUNKEL)
		for x: float in [1.47, 2.43]:
			b.h.kiste(0, Vector3(x, 1.07, t / 2.0 - 0.30), Vector3(0.02, 2.0, 0.42), Color(0.5, 0.5, 0.48))
	b.h.wand(8, Transform3D(Basis(Vector3.UP, PI), Vector3(0, 0, -t / 2.0 + 0.03)), breit, oben, [], hell, 0.0, false, 0.14)
	for s: float in [-1.0, 1.0]:
		b.h.wand(8, Transform3D(Basis(Vector3.UP, PI / 2.0 * s), Vector3(s * (l / 2.0 - 0.03), 0, 0)), t - 0.18, oben, [], hell, 0.0, false, 0.14)
	b.h.kiste(0, Vector3(0, ho - 0.05, 0), Vector3(l - 0.16, 0.05, t - 0.16), Color(0.55, 0.56, 0.56))
	if mit_scheibe:
		b.h.fenster(vorn, -1.5, 1.3, 1.0, 0.6, {"tief": 0.05, "rahmen": "e8e8e4", "sprossen": [0, 1], "sims": false, "licht": 1.0})
	var fr := Color(0.90, 0.90, 0.88)                         # Rahmen vor der Wand, Rollladenkasten, Türzarge
	var z := t / 2.0 - 0.005
	if stufe > 0:
		for e in [[-1.5, 1.955, 1.20, 0.15, 0.07], [-1.5, 1.28, 1.12, 0.05, 0.06], [-2.03, 1.6, 0.06, 0.62, 0.04], [-0.97, 1.6, 0.06, 0.62, 0.04]]:
			b.h.kiste(0, Vector3(e[0], e[1], z), Vector3(e[2], e[3], e[4]), fr)
		if not mit_scheibe:                                     # die heutige Scheibe steckt dahinter
			b.h.kiste(0, Vector3(-1.5, 1.6, z), Vector3(0.07, 0.62, 0.03), fr)
		for e in [[1.95, 2.10, 1.04, 0.07], [1.465, 1.07, 0.07, 2.0], [2.435, 1.07, 0.07, 2.0]]:
			b.h.kiste(0, Vector3(e[0], e[1], z), Vector3(e[2], e[3], 0.05), col.darkened(0.15))
		for x: float in [-2.86, 2.86]:                        # Fallrohre, Steckdose
			b.rohr(Vector3(x, 0.16, t / 2.0 + 0.01), Vector3(x, 2.48, t / 2.0 + 0.01), 0.025, Color(0.5, 0.52, 0.53))
		b.a.polster("matt", Vector3(2.68, 2.25, t / 2.0 + 0.01), Vector3(0.22, 0.13, 0.07), 0.03, DUNKEL)               # Aussenlampe
		b.a.polster("glanz", Vector3(2.68, 2.225, t / 2.0 + 0.035), Vector3(0.18, 0.09, 0.05), 0.02, Color(0.88, 0.88, 0.82))
		_schilder(b, t / 2.0 - 0.02)
		_klima(b, -l / 2.0, t)
	if mit_tuer:
		b.dazu(tuer(col.darkened(0.2), stufe), Transform3D(Basis(), Vector3(1.5, 0, 1.22)))
	return b


static func _schilder(b: Netz, z: float) -> void:
	"""Sicherheitstafel ohne Text: Helm-Kreis blau, Warndreieck gelb, Verbot rot"""
	b.a.kiste("matt", Vector3(0.45, 1.62, z + 0.012), Vector3(1.0, 0.66, 0.012), Color(0.93, 0.93, 0.91))
	var hin := Transform3D(Basis(Vector3.UP, -PI / 2.0), Vector3(0.14, 1.68, z + 0.018))
	b.a.dreh("matt", [[0.0, 0.14], [0.003, 0.14], [0.003, 0.14], [0.003, 0.0]], 20, hin, Color(0.06, 0.28, 0.66))
	b.a.dreh("matt", [[0.004, 0.055], [0.006, 0.055], [0.006, 0.055], [0.006, 0.0]], 14, Transform3D(hin.basis, hin.origin + Vector3(0, 0.02, 0)), Color(0.95, 0.95, 0.95))
	b.a.kiste("matt", Vector3(0.14, 1.675, z + 0.026), Vector3(0.15, 0.022, 0.004), Color(0.95, 0.95, 0.95))
	b.a.platte("matt", PackedVector2Array([Vector2(-0.16, -0.13), Vector2(0.16, -0.13), Vector2(0.0, 0.15)]), 0.006, Transform3D(Basis(), Vector3(0.45, 1.68, z + 0.020)), DUNKEL)
	b.a.platte("matt", PackedVector2Array([Vector2(-0.125, -0.11), Vector2(0.125, -0.11), Vector2(0.0, 0.108)]), 0.006, Transform3D(Basis(), Vector3(0.45, 1.68, z + 0.023)), Color(0.96, 0.76, 0.06))
	b.a.kiste("matt", Vector3(0.45, 1.67, z + 0.028), Vector3(0.022, 0.09, 0.004), DUNKEL)
	var rot := Transform3D(hin.basis, Vector3(0.76, 1.68, z + 0.018))
	b.a.dreh("matt", [[0.0, 0.14], [0.003, 0.14], [0.003, 0.105]], 20, rot, Color(0.80, 0.08, 0.07))
	b.a.kiste("matt", Vector3(0.76, 1.68, z + 0.024), Vector3(0.22, 0.03, 0.004), Color(0.80, 0.08, 0.07), Basis(Vector3.BACK, -0.78))
	for i in range(2):
		b.a.kiste("matt", Vector3(0.45, 1.42 - 0.05 * i, z + 0.020), Vector3(0.84 - 0.2 * i, 0.018, 0.004), Color(0.45, 0.45, 0.46))


static func _klima(b: Netz, x: float, _t: float) -> void:
	b.a.polster("matt", Vector3(x + 0.02, 1.95, 0.45), Vector3(0.10, 0.50, 0.72), 0.03, Color(0.84, 0.84, 0.81))
	b.a.dreh("matt", [[0.0, 0.19], [0.012, 0.19], [0.012, 0.0]], 18, Transform3D(Basis(Vector3.UP, PI), Vector3(x - 0.03, 1.95, 0.36)), DUNKEL)
	if b.stufe > 1:
		for i in range(7):
			b.a.kiste("matt", Vector3(x - 0.045, 1.80 + 0.05 * i, 0.36), Vector3(0.008, 0.010, 0.36), Color(0.6, 0.6, 0.58))


static func tuer(col := Color(0.12, 0.28, 0.5), stufe := 2) -> Netz:
	"""das Türblatt, Ursprung = Angel (main.door_node), 0,9 × 2,0 m nach +x"""
	var b := Netz.new(stufe, 0.6)
	b.h.kiste(0, Vector3(0.45, 1.05, 0), Vector3(0.88, 1.96, 0.05), col)
	if stufe > 0:
		for s: float in [-1.0, 1.0]:
			for y: float in [0.58, 1.58]:
				b.h.kiste(0, Vector3(0.45, y, 0.026 * s), Vector3(0.66, 0.78, 0.008), col.lightened(0.06))
			b.a.polster("matt", Vector3(0.80, 1.05, 0.032 * s), Vector3(0.045, 0.20, 0.014), 0.006, STAHL)
			b.a.rohr("chrom", [Vector3(0.80, 1.08, 0.03 * s), Vector3(0.80, 1.08, 0.075 * s), Vector3(0.68, 1.08, 0.08 * s)], 0.010, STAHL, 7, 2)
		for y: float in [0.3, 1.05, 1.8]:
			b.rohr(Vector3(0.0, y - 0.06, 0.03), Vector3(0.0, y + 0.06, 0.03), 0.014, STAHL)
	return b
