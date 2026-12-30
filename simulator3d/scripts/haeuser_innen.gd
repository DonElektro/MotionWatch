extends RefCounted
## Häuser (Nr. haeuser-1): die Innenräume der begehbaren Gebäude im Ferienpark, mit haeuser_netz.gd gebaut.
## Rezeption: Schalter mit Schlüsselbrett, Prospektwand, Sitzecke, Platzplan. Raum innen: Wand 0.2 m, Decke 3.0 m.


static func raum(n, w: float, d: float, h: float, waende: Dictionary, boden: Array, wand, decke) -> void:
	"""Boden, Innenwände (mit denselben Löchern wie aussen) und Decke; waende = {Seite: Löcher}"""
	n.kiste(boden[0], Vector3(0, 0.0, 0), Vector3(w - 0.3, 0.04, d - 0.3), boden[1])
	n.kiste(n.BRETTER, Vector3(0, h + 0.03, 0), Vector3(w - 0.3, 0.06, d - 0.3), decke)
	for k in range(4):
		var b := Basis(Vector3.UP, [0.0, PI / 2.0, PI, -PI / 2.0][k])
		var br: float = (w if k % 2 == 0 else d) - 0.32
		var t := Transform3D(b * Basis(Vector3.UP, PI), b * Vector3(0, 0, (d if k % 2 == 0 else w) / 2.0 - 0.18))
		var l := []
		for e in waende.get(k, []):                              # von innen gesehen gespiegelt
			l.append([-e[2], e[1], -e[0], e[3]])
		n.wand(n.PUTZ, t, br, func(_x): return h, l, wand, 0.0)
		n.kiste(n.BALKEN, t * Vector3(0, 0.07, 0.01), Vector3(br, 0.1, 0.02), "6a4a30", t.basis) if l.is_empty() else null


static func rezeption(n, w: float, d: float, tuer: Array) -> void:
	var fx0 := -w * 0.42
	var fb := w * 0.15
	var vorn := [tuer]
	for k in range(4):
		vorn.append([fx0 + fb * k + 0.05, 0.32, fx0 + fb * (k + 1) - 0.05, 2.52])
	var seiten := []
	for x in [-d * 0.235, 0.0, d * 0.235]:
		seiten.append([x - 0.6, 1.3, x + 0.6, 2.3])
	raum(n, w, d, 3.0, {0: vorn, 1: seiten, 3: seiten, 2: [[-w * 0.3 - 0.6, 1.6, -w * 0.3 + 0.6, 2.3], [w * 0.3 - 0.6, 1.6, w * 0.3 + 0.6, 2.3]]},
			[n.FLIESEN, "b9ad98"], "f3ecdd", "c79a66")
	var holz := Color.html("#b07f4e")
	for x in [-4.0, -1.35, 1.35, 4.0]:                         # Deckenbalken
		n.kiste(n.BALKEN, Vector3(x, 2.91, 0), Vector3(0.16, 0.18, d - 0.34), "8a5a34")
	# Schalter: vor der Rückwand, gegenüber der Tür
	var sz := -d * 0.20
	n.kiste(n.BRETTER, Vector3(2.2, 0.52, sz), Vector3(4.6, 1.0, 0.55), holz)
	n.kiste(n.STEIN, Vector3(2.2, 0.10, sz + 0.02), Vector3(4.64, 0.2, 0.55), "8d877c")
	n.kiste(n.GLATT, Vector3(2.2, 1.07, sz + 0.04), Vector3(4.8, 0.06, 0.75), "e9e4da")
	n.kiste(n.BRETTER, Vector3(-0.05, 0.52, sz - 0.75), Vector3(0.5, 1.0, 1.2), holz)
	n.kiste(n.GLATT, Vector3(-0.05, 1.07, sz - 0.72), Vector3(0.62, 0.06, 1.3), "e9e4da")
	for x in [1.2, 3.3]:                                       # zwei Bildschirme, Tastatur
		n.kiste(n.GLATT, Vector3(x, 1.36, sz - 0.10), Vector3(0.52, 0.32, 0.03), "22262a", Basis(Vector3.UP, PI * 0.96))
		n.kiste(n.GLATT, Vector3(x, 1.15, sz - 0.08), Vector3(0.05, 0.14, 0.04), "22262a")
		n.kiste(n.GLATT, Vector3(x, 1.11, sz - 0.08), Vector3(0.22, 0.015, 0.16), "22262a")
	n.kugel(n.BLECH, Vector3(2.3, 1.115, sz + 0.22), Vector3(0.055, 0.045, 0.055), "d8b040", 10, 6)       # Glocke
	n.kiste(n.GLATT, Vector3(4.2, 1.20, sz + 0.15), Vector3(0.20, 0.24, 0.02), "f6f2e8", Basis(Vector3.RIGHT, -0.25))
	for k in range(5):                                         # Prospekte auf dem Schalter
		n.kiste(n.GLATT, Vector3(2.75 + k * 0.012, 1.105 + k * 0.006, sz + 0.18), Vector3(0.12, 0.006, 0.21), ["d8553a", "f0e8d0", "4f8fb8"][k % 3], Basis(Vector3.UP, 0.1 * k))
	# Rückwand: Schlüsselbrett, Regal, Uhr, Schild
	var hz := -d / 2.0 + 0.2
	n.kiste(n.BRETTER, Vector3(1.6, 1.75, hz + 0.02), Vector3(1.9, 1.05, 0.04), "7a5230")
	for r in range(4):
		for k in range(9):
			var o := Vector3(0.8 + k * 0.2, 2.16 - r * 0.25, hz + 0.05)
			n.kiste(n.BLECH, o, Vector3(0.02, 0.02, 0.04), "d8c080")
			if n.zahl() > 0.3:
				n.kiste(n.BLECH, o + Vector3(0, -0.05, 0.015), Vector3(0.02, 0.09, 0.006), "c9ccce")
				n.kiste(n.GLATT, o + Vector3(0.012, -0.12, 0.018), Vector3(0.045, 0.06, 0.01), ["c8402c", "2f6f9a", "3f7f4a", "e0b030"][r])
	for r in range(4):
		n.kiste(n.BALKEN, Vector3(5.1, 0.45 + r * 0.42, hz + 0.16), Vector3(1.1, 0.035, 0.3), holz)
		for k in range(8):
			if n.zahl() > 0.2:
				n.kiste(n.GLATT, Vector3(4.65 + k * 0.125, 0.61 + r * 0.42, hz + 0.16), Vector3(0.07, 0.28, 0.22), ["3b6a8f", "b8452f", "d9b24a", "567d4a", "efe6d2"][int(n.zahl() * 4.99)])
	# Prospektwand links von der Tür an der rechten Seite? -> linke Rückwand: Ständer mit vielen Prospekten
	var px := -1.9
	n.kiste(n.BRETTER, Vector3(px, 1.15, hz + 0.05), Vector3(1.9, 2.0, 0.05), "8a5a34")
	for r in range(5):
		n.kiste(n.BALKEN, Vector3(px, 0.42 + r * 0.37, hz + 0.17), Vector3(1.86, 0.10, 0.02), holz)
		n.kiste(n.BALKEN, Vector3(px, 0.37 + r * 0.37, hz + 0.12), Vector3(1.86, 0.02, 0.12), holz)
		for k in range(12):
			var c: String = ["c8452f", "2f7fae", "e2b43a", "4f8a4a", "8a5a9a", "e8e0cc", "d87a34"][int(n.zahl() * 6.99)]
			var o2 := Vector3(px - 0.84 + k * 0.153, 0.52 + r * 0.37, hz + 0.12)
			var ba := Basis(Vector3.RIGHT, -0.16)
			n.kiste(n.GLATT, o2, Vector3(0.115, 0.24, 0.02), c, ba)
			if n.stufe > 1:
				n.kiste(n.GLATT, o2 + ba * Vector3(0, 0.02, 0.012), Vector3(0.095, 0.10, 0.003), ["dfeaf0", "f4efe0", "b8d0a0"][k % 3], ba)
	# Platzplan an der Rückwand ganz links
	n.kiste(n.BALKEN, Vector3(-4.6, 1.15, hz + 0.02), Vector3(1.5, 0.75, 0.04), "6a4a30")
	n.kiste(n.GLATT, Vector3(-4.6, 1.15, hz + 0.045), Vector3(1.4, 0.65, 0.01), "d9e6c8")
	n.kiste(n.GLATT, Vector3(-4.6, 1.40, hz + 0.052), Vector3(1.4, 0.15, 0.008), "6fa3c4")
	for k in range(22):
		n.kiste(n.GLATT, Vector3(-5.2 + 1.2 * n.zahl(), 0.9 + 0.4 * n.zahl(), hz + 0.052), Vector3(0.05, 0.035, 0.008), ["c8553a", "d8b04a", "8a7a6a"][k % 3])
	# Sitzecke vor dem grossen Fenster links: Teppich, Sofa, zwei Sessel, Tisch, Pflanze
	n.kiste(n.LAUB, Vector3(-3.7, 0.03, 0.9), Vector3(3.2, 0.02, 2.5), "8f4a3a")
	_sofa(n, Vector3(-5.2, 0, 0.9), PI / 2.0, 2.0, "4a6b62")
	_sofa(n, Vector3(-3.0, 0, -0.35), 0.15, 0.85, "c08a4a")
	_sofa(n, Vector3(-2.35, 0, 1.6), -PI / 2.0 - 0.3, 0.85, "c08a4a")
	n.stange(n.BALKEN, Vector3(-3.75, 0.40, 0.95), Vector3(-3.75, 0.45, 0.95), 0.48, "a87444", 20 if n.stufe > 1 else 10)
	for k in range(3):
		n.stange(n.BALKEN, Vector3(-3.75 + 0.3 * cos(k * TAU / 3), 0.02, 0.95 + 0.3 * sin(k * TAU / 3)), Vector3(-3.75 + 0.2 * cos(k * TAU / 3), 0.41, 0.95 + 0.2 * sin(k * TAU / 3)), 0.022, "7a5230")
	for k in range(3):
		n.kiste(n.GLATT, Vector3(-3.85 + 0.03 * k, 0.458 + k * 0.008, 0.9), Vector3(0.21, 0.008, 0.29), ["2f7fae", "f0e8d0", "c8452f"][k], Basis(Vector3.UP, 0.4 * k))
	n.stange(n.GLATT, Vector3(-3.5, 0.45, 1.15), Vector3(-3.5, 0.54, 1.15), 0.04, "f4f0e6", 12)
	pflanze(n, Vector3(-5.45, 0, -0.75), 1.5)
	pflanze(n, Vector3(5.35, 0, 3.3), 1.3)
	# Lampen: Kugeln über der Sitzecke und dem Schalter
	for o3 in [Vector3(-3.75, 2.15, 0.95), Vector3(1.0, 2.2, sz), Vector3(2.4, 2.2, sz), Vector3(3.8, 2.2, sz)]:
		n.stange(n.BLECH, o3 + Vector3(0, 0.12, 0), Vector3(o3.x, 2.98, o3.z), 0.008, "2e2c2a", 4)
		n.stange(n.BLECH, o3, o3 + Vector3(0, 0.16, 0), 0.17, "2f4a42", 14, 0.05)
		n.kugel(n.FENSTER, o3 + Vector3(0, -0.01, 0), Vector3(0.07, 0.07, 0.07), Color(0.03, 0.03, 1.0), 10, 6)
	n.kiste(n.LAUB, Vector3(3.6, 0.03, 3.1), Vector3(1.5, 0.02, 1.0), "4a4642")                      # Fussmatte


static func _sofa(n, o: Vector3, dreh: float, b: float, col: String) -> void:
	var t := Transform3D(Basis(Vector3.UP, dreh), o)
	var c := Color.html("#" + col)
	n.kiste(n.LAUB, t * Vector3(0, 0.24, 0), Vector3(b, 0.24, 0.8), c.darkened(0.15), t.basis)
	var k := maxi(1, int(round(b / 0.9)))
	for i in range(k):
		var x := -b / 2 + b * (i + 0.5) / k
		n.kiste(n.LAUB, t * Vector3(x, 0.42, 0.06), Vector3(b / k - 0.03, 0.15, 0.68), c, t.basis)
		n.kiste(n.LAUB, t * Vector3(x, 0.70, -0.28), Vector3(b / k - 0.03, 0.46, 0.16), c, t.basis * Basis(Vector3.RIGHT, -0.2))
	for s in [-1.0, 1.0]:
		n.kiste(n.LAUB, t * Vector3(s * (b / 2 + 0.07), 0.38, 0), Vector3(0.14, 0.5, 0.82), c.darkened(0.08), t.basis)
		for z in [-0.32, 0.32]:
			n.stange(n.BALKEN, t * Vector3(s * (b / 2 - 0.02), 0, z), t * Vector3(s * (b / 2 - 0.05), 0.14, z), 0.025, "5a3a22")


static func pflanze(n, o: Vector3, h: float) -> void:
	"""eine grosse Topfpflanze"""
	n.stange(n.GLATT, o, o + Vector3(0, 0.38, 0), 0.17, "b9603c", 14, 0.21)
	for i in range(26 if n.stufe > 1 else 10):
		var a: float = n.zahl() * TAU
		var r: float = 0.12 + 0.26 * n.zahl()
		var y: float = 0.5 + (h - 0.6) * n.zahl()
		var p := o + Vector3(cos(a) * r, y, sin(a) * r)
		n.stange(n.GLATT, o + Vector3(0, 0.36, 0), p, 0.006, "4a6b34", 3)
		n.kugel(n.LAUB, p, Vector3(0.10, 0.025 + 0.06 * n.zahl(), 0.10), Color.html("#3f7a3a").lightened(0.12 * n.zahl()), 7, 3)
