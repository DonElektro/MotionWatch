extends SceneTree
## Kapitel 8: Karte und Zahlen des Tals ohne Bild und ohne Spiel (Sekunden):
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/kit_k8_karte.gd" -- --aus /tmp/k8_karte.png
## Breite quer zum Weg, längste freie Sicht von jedem Punkt der Achse und des Pfads aus.

const G = preload("res://scripts/kit_k8_gelaende.gd")


var fehler := 0
# places that lie in the rock face or the air on purpose
const NICHT_FREI := ["horst", "stamm_unten", "bruecke_unten", "bruecke_griff", "gaemsen"]


func _orte() -> void:
	var O = load("res://scripts/kit_k8_orte.gd")
	for n in O.ANKER:
		var p: Vector2 = O.ort(n)
		var bb: Vector2 = G.bach_bei(p)
		var D: float = G.abstand(p.x, p.y)
		var schlecht: bool = not n in NICHT_FREI and (D < 0.7 or (bb.x < G.BACH_W + 0.2 and G.tiefe(p) < 0.1) or G.tiefe(p) > 0.1)
		fehler += 1 if schlecht else 0
		print("%s%-18s %s D %5.1f boden %.2f s %4.0f pfad %4.1f bach %4.1f (%.2f)" % ["FEHLER " if schlecht else "", n, str(p), D, G.boden(p.x, p.y), G.s_bei(p), G.pfad_d(p), minf(bb.x, 99.0), bb.y])
	for n in O.KANTEN:
		var e: Dictionary = O.KANTEN[n]
		var z: float = (e["z"][0] + e["z"][1]) * 0.5
		print("Kante %-8s unten %.2f (%.2f) oben %.2f (%.2f)" % [n, G.boden(e["x"] - 1.0, z), e["unten"], G.boden(e["x"] + 0.9, z), e["oben"]])
	print("Stamm oben ", O.stamm_y(), " Brücke 1 / 7 / 14 ", O.bruecke(1), O.bruecke(7), O.bruecke(14))


func _weg() -> void:
	"""every way on foot: free of rock, never steeper than 0.62 (the scree 0.62), except gorges and the wall; ways from the outside closed"""
	var wege := [["Hauptweg", G.pfad]]
	for S in G.SPUREN:
		var L := PackedVector2Array()
		for e in G._linie(S["p"], 1.0):
			L.append(Vector2(e[0], e[1]))
		wege.append(["Nebenweg %d" % S["id"], L])
	for i in range(G.NISCHEN.size()):
		var L := PackedVector2Array()
		for e in G._linie(G.NISCHEN[i], 1.0):
			L.append(Vector2(e[0], e[1]))
		wege.append(["Nische %d" % (i + 1), L])
	for w in wege:
		var L: PackedVector2Array = w[1]
		var eng := INF
		var steil := 0.0
		var wo := Vector2.ZERO
		var wo2 := Vector2.ZERO
		var luecke := 0
		for k in range(L.size() - 1):
			var p := L[k]
			var q := L[k + 1]
			var vor := (q - p).normalized() * 1.5
			if G.tiefe(p + vor) > 0.01 or G.tiefe(p - vor) > 0.01 or G.tiefe(p) > 0.01 or (absf(p.x + 1000.0) < 2.2 and absf(p.y + 735.0) < 14.0):
				luecke += 1
				continue
			if G.abstand(p.x, p.y) < eng:
				eng = G.abstand(p.x, p.y)
				wo = p
			var st: float = absf(G.hoehe(q.x, q.y) - G.hoehe(p.x, p.y)) / maxf(p.distance_to(q), 0.2)
			if st > steil:
				steil = st
				wo2 = p
		var schlecht := eng < 0.6 or steil > 0.62
		fehler += 1 if schlecht else 0
		print("%s%-12s %4d m, engste Stelle %.1f bei %s, steilste %.2f bei %s, über Schlucht / Wand %d m" % ["FEHLER " if schlecht else "", w[0], L.size(), eng, wo.round(), steil, wo2.round(), luecke])
	# nobody gets out: from the axis every ray ends in rock at least 2.5 m high before 60 m
	var offen := 0
	for k in range(0, G.pts.size(), 4):
		for r in range(24):
			var d := Vector2.from_angle(r * TAU / 24.0)
			var l: float = G.strahl(G.pts[k], d)
			var p: Vector2 = G.pts[k] + d * l
			if l < 199.0 and G.tiefe(p) < 0.01 and G.tiefe(p - d) < 0.01 and G.tiefe(p + d * 1.2) < 0.01 and G.hoehe(p.x + d.x * 1.2, p.y + d.y * 1.2) - G.hoehe(p.x - d.x * 0.5, p.y - d.y * 0.5) < 1.2 and G.abstand(p.x + d.x * 1.2, p.y + d.y * 1.2) < -0.8:
				offen += 1
				print("offen bei ", p.round(), " s ", G.ss[k])
	fehler += 1 if offen > 0 else 0
	print("offene Wandstellen ", offen)


func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	var i := a.find("--aus")
	var t0 := Time.get_ticks_msec()
	G.generate()
	if "--orte" in a:                                        # every place: free ground, floor, nearest trail and water
		_orte()
	if "--weg" in a:
		_weg()
	if i < 0 and not "--breite" in a:
		print("K8 ", G.info(), " Fehler ", fehler)
		quit(1 if fehler > 0 else 0)
		return
	var W: Array = G.waende(0.8)
	var g := 0
	for L in W:
		g += L.size()
	print("K8 ", G.info(), " ms ", Time.get_ticks_msec() - t0, " Wände ", W.size(), " Punkte ", g)
	var mx := 0.0
	for k in range(0, G.pts.size(), 5):
		var p: Vector2 = G.pts[k]
		var q: Vector2 = G.quer(k)
		var b: float = G.strahl(p, q) + G.strahl(p, -q)
		var best := 0.0
		var bw := 0.0
		for r in range(180):
			var d := Vector2.from_angle(r * TAU / 180.0)
			var l: float = maxf(G.strahl(p, d), G.strahl(G.pfad[k], d))
			if l > best:
				best = l
				bw = rad_to_deg(d.angle())
		mx = maxf(mx, best)
		print("s %5.1f  %s  breit %4.1f  sicht %4.1f (%d°)" % [G.ss[k], str(p.round()), b, best, bw])
	print("längste Sicht ", mx)
	if i >= 0:
		var R: Rect2i = G.bereich()
		var sc := int(a[a.find("--sc") + 1]) if "--sc" in a else 4
		var img := Image.create(R.size.x * G.K * sc, R.size.y * G.K * sc, false, Image.FORMAT_RGB8)
		for y in range(img.get_height()):
			for x in range(img.get_width()):
				var px := R.position.x * G.K + float(x) / sc
				var pz := R.position.y * G.K + float(y) / sc
				var D: float = G.abstand(px, pz)
				var c := Color(0.35, 0.33, 0.3).lightened(clampf(G.wert(px, pz, 2) / 60.0, 0.0, 0.5)) if D < 0.0 else Color(0.5, 0.65, 0.3).darkened(clampf(1.0 - D / 5.0, 0.0, 1.0) * 0.4)
				if D > 0.0 and G.tiefe(Vector2(px, pz)) > 0.5:
					c = Color(0.3, 0.25, 0.3)
				elif D > 0.0 and G.hoehle(Vector2(px, pz)).x > 0.0:
					c = Color(0.55, 0.45, 0.6)
				if D > 0.0:
					if G.bach_bei(Vector2(px, pz)).x < G.BACH_W:
						c = Color(0.3, 0.6, 0.85)
					elif G.pfad_d(Vector2(px, pz)) < 0.8:
						c = Color(0.85, 0.75, 0.55)
				img.set_pixel(x, y, c)
		img.save_png(a[i + 1])
	quit(0)
