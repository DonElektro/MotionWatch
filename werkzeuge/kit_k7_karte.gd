extends SceneTree
## Kapitel 7: Karte und Zahlen des Tals ohne Bild und ohne Spiel (Sekunden):
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/kit_k7_karte.gd" -- --aus /tmp/k7_karte.png
## Breite quer zum Weg, längste freie Sicht von jedem Punkt der Achse und des Pfads aus.

const G = preload("res://scripts/kit_k7_gelaende.gd")


func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	var i := a.find("--aus")
	var t0 := Time.get_ticks_msec()
	G.generate()
	if "--orte" in a:                                        # every place: free ground, floor, nearest trail and water
		var O = load("res://scripts/kit_k7_orte.gd")
		for n in O.ANKER:
			var p: Vector2 = O.ort(n)
			var bb: Vector2 = G.bach_bei(p)
			print("%-16s %s D %5.1f boden %.2f s %4.0f pfad %4.1f bach %4.1f (%.2f)" % [n, str(p), G.abstand(p.x, p.y), G.boden(p.x, p.y), G.s_bei(p), G.pfad_d(p), minf(bb.x, 99.0), bb.y])
		for n in O.KANTEN:
			var e: Dictionary = O.KANTEN[n]
			var z: float = (e["z"][0] + e["z"][1]) * 0.5
			print("Kante %-8s unten %.2f (%.2f) oben %.2f (%.2f)" % [n, G.boden(e["x"] - 1.2, z), e["unten"], G.boden(e["x"] + 1.2, z), e["oben"]])
		quit(0)
		return
	var W: Array = G.waende(0.8)
	var g := 0
	for L in W:
		g += L.size()
	print("K7 ", G.info(), " ms ", Time.get_ticks_msec() - t0, " Wände ", W.size(), " Punkte ", g)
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
				if D > 0.0:
					if G.bach_bei(Vector2(px, pz)).x < G.BACH_W:
						c = Color(0.3, 0.6, 0.85)
					elif G.pfad_d(Vector2(px, pz)) < 0.8:
						c = Color(0.85, 0.75, 0.55)
				img.set_pixel(x, y, c)
		img.save_png(a[i + 1])
	quit(0)
