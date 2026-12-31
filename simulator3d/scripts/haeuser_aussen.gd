extends RefCounted
## Häuser (Nr. haeuser-1): die Gebäude von aussen, gebaut mit haeuser_netz.gd. Masse, Türen und Platz wie in bib_objekte.gd
## (_k_chalet, _k_reception): Ursprung am Boden in der Mitte, vorn und Tür = +z. baue(art, q, stufe) -> Haeuser-Netz oder null.
## q wie in der Bibliothek (w, d, col …), dazu «saat» (kleine Unterschiede), «schnee» (m auf dem Dach), «offen» (Tür 0 … 1).

const Netz = preload("res://scripts/haeuser_netz.gd")
const Innen = preload("res://scripts/haeuser_innen.gd")

const LADEN := ["3f7550", "94392c", "557a98", "5b4632"]          # Fensterläden: grün, rot, blau, braun
const ZIEGEL := ["9a5038", "a4583c", "8c4c38", "7a584a"]
const ARTEN := ["chalet", "reception"]


static func hat(art: String) -> bool:
	return art in ARTEN


static func baue(art: String, q := {}, stufe := 2):
	match art:
		"chalet":
			return chalet(q, stufe)
		"reception":
			return rezeption(q, stufe)
	return null


static func seite(k: int, w: float, d: float) -> Transform3D:
	"""die vier Wände: 0 vorn, 1 rechts, 2 hinten, 3 links (Ursprung unten in der Wandmitte, z nach aussen)"""
	var b := Basis(Vector3.UP, [0.0, PI / 2.0, PI, -PI / 2.0][k])
	return Transform3D(b, b * Vector3(0, 0, (d if k % 2 == 0 else w) / 2.0))


static func chalet(q: Dictionary, stufe: int):
	var w := float(q.get("w", 7.0))
	var d := float(q.get("d", 9.0))
	var saat := float(q.get("saat", 0.0))
	var holz := Color.html("#" + str(q.get("col", "7a4b2a"))).lerp(Color.html("#9a7650"), 0.45)      # etwas ruhiger als die alte glatte Farbe
	var n = Netz.new(stufe, saat)
	var iv := int(saat * 10.0)
	var laden: String = LADEN[iv % LADEN.size()]
	var schnee := float(q.get("schnee", 0.0))
	var hell := holz.lightened(0.16)
	var i := Transform3D()
	var tr := w + 2.2                                          # Traufe bis Traufe, First auf 8 m wie bisher
	var dach := func(x: float) -> float: return 5.6 + 2.4 * (1.0 - absf(x) / (tr / 2.0)) - 0.12
	var kante := 5.72                                          # hier beginnt der Giebel mit senkrechten Brettern
	# Sockel aus Bruchstein
	for k in range(4):
		var t := seite(k, w + 0.24, d + 0.24)
		n.wand(n.STEIN, t, (w if k % 2 == 0 else d) + 0.24, func(_x): return 1.0, [], "a39c90", 0.0)
	n.kiste(n.STEIN, Vector3(0, 0.99, 0), Vector3(w + 0.30, 0.07, d + 0.30), "bdb7ab")
	# vorn: Erdgeschoss, Balkontür, Giebel
	var v := seite(0, w, d)
	var f1 := {"laden": laden, "blumen": true, "sprossen": [2, 1], "rahmen": "f2ece0"}
	var l := []
	for s in [-1.0, 1.0]:
		l.append(n.fenster(v, s * w * 0.30, 1.82, 0.95, 1.12, f1))
		l.append(n.fenster(v, s * w * 0.30, 4.22, 0.9, 1.08, {"laden": laden, "sprossen": [2, 1], "rahmen": "f2ece0"}))
	l.append(n.tuer(v, 0, 1.0, 1.0, 2.1, "5a3820"))
	l.append(n.fenster(v, 0, 3.80, 0.95, 1.86, {"sprossen": [3, 1], "rahmen": "f2ece0", "sims": false, "einfass": hell}))
	n.wand(n.BRETTER, v, w, func(_x): return kante + 0.55, l.filter(func(e): return e[1] < kante), holz, 0.14)
	var g := [n.fenster(v * Transform3D(Basis(), Vector3(0, 0, 0.05)), 0, 6.22, 0.7, 0.78, {"sprossen": [1, 1], "rahmen": "f2ece0", "einfass": hell})]
	n.wand(n.BRETTER, v * Transform3D(Basis(), Vector3(0, 0, 0.05)), w, dach, g, holz.lightened(0.07), 0.14, true, kante, true)
	n.kiste(n.BALKEN, Vector3(0, kante, d / 2.0 + 0.06), Vector3(w + 0.1, 0.2, 0.14), hell)
	# Seiten und hinten
	for k in [1, 3]:
		var t := seite(k, w, d)
		var ls := []
		for x in [-d * 0.29, 0.0, d * 0.29]:
			ls.append(n.fenster(t, x, 1.82, 0.85, 1.08, {"laden": laden, "sprossen": [2, 1], "rahmen": "f2ece0", "blumen": x == 0.0}))
			if x != 0.0:
				ls.append(n.fenster(t, x, 4.2, 0.8, 1.0, {"laden": laden, "sprossen": [2, 1], "rahmen": "f2ece0"}))
		n.wand(n.BRETTER, t, d, func(_x): return dach.call(w / 2.0), ls, holz, 0.14)
	var h := seite(2, w, d)
	n.wand(n.BRETTER, h, w, dach, [n.fenster(h, 0, 4.2, 0.85, 1.05, {"laden": laden, "sprossen": [2, 1]}), n.fenster(h, -w * 0.28, 1.82, 0.85, 1.05, {"laden": laden, "sprossen": [2, 1]})], holz, 0.14, false, 0.0, true)
	for x in [-1.0, 1.0]:                                      # Eckpfosten
		for z in [-1.0, 1.0]:
			n.kiste(n.BALKEN, Vector3(x * (w / 2.0 - 0.02), 1.0 + 2.55, z * (d / 2.0 - 0.02)), Vector3(0.22, 5.1, 0.22), hell)
	# Balkenlage zwischen den Geschossen
	if stufe > 0:
		for k in [1, 3]:
			var t := seite(k, w, d)
			n.kiste(n.BALKEN, t * Vector3(0, 3.62, 0.03), Vector3(d, 0.2, 0.1), hell, t.basis)
	_balkon(n, w, d / 2.0, 3.7, 1.4, holz, schnee)
	_treppe(n, 0.0, d / 2.0 + 0.12, 1.0, 1.5)
	n.satteldach(i, tr, d + 1.6, 5.6, 2.4, ZIEGEL[(iv + 1) % ZIEGEL.size()], {"holz": holz.lightened(0.05), "schnee": schnee, "wandx": w / 2.0, "rohr": [[1.0, d / 2.0 - 0.25], [-1.0, d / 2.0 - 0.25]]})
	n.kamin(i, Vector3(w * 0.22, 6.5, -d * 0.15), Vector3(0.62, 1.9, 0.62), "a39c90", schnee)
	# Lampe neben der Tür, Holzbeige an der Seite
	if stufe > 0:
		n.kiste(n.BLECH, Vector3(0.86, 2.95, d / 2.0 + 0.10), Vector3(0.05, 0.05, 0.2), "2e2c2a")
		n.leuchte(Vector3(0.86, 2.80, d / 2.0 + 0.19), Vector3(0.13, 0.2, 0.13))
		n.kiste(n.BLECH, Vector3(0.86, 2.92, d / 2.0 + 0.19), Vector3(0.18, 0.03, 0.18), "2e2c2a")
	return n


static func _balkon(n, w: float, z0: float, y: float, tief: float, holz: Color, schnee := 0.0) -> void:
	"""Balkon über die ganze Breite: Bohlen, Konsolen, Geländer mit gesägten Brettern, Blumenkästen"""
	var hell := holz.lightened(0.10)
	n.kiste(n.BRETTER, Vector3(0, y, z0 + tief / 2.0), Vector3(w, 0.10, tief), hell)
	n.kiste(n.BALKEN, Vector3(0, y - 0.06, z0 + tief - 0.05), Vector3(w + 0.04, 0.22, 0.12), hell)
	var kn := 4 if n.stufe > 0 else 2
	for i in range(kn):
		var x := -w / 2.0 + 0.12 + (w - 0.24) * i / (kn - 1.0)
		n.kiste(n.BALKEN, Vector3(x, y - 0.14, z0 + tief / 2.0 - 0.04), Vector3(0.14, 0.18, tief - 0.1), holz)
		if n.stufe > 0:                                          # schräge Stütze zur Wand
			var a := Vector3(x, y - 0.95, z0 + 0.04)
			var b := Vector3(x, y - 0.2, z0 + 0.82)
			var dd := b - a
			n.kiste(n.BALKEN, (a + b) / 2.0, Vector3(0.11, 0.12, dd.length()), holz, Basis(Vector3.RIGHT, -atan2(dd.y, dd.z)))
		n.kiste(n.BALKEN, Vector3(x, y + 0.5, z0 + tief - 0.08), Vector3(0.11, 1.0, 0.11), hell)
	for s in [-1.0, 1.0]:                                      # seitlich
		n.kiste(n.BALKEN, Vector3(s * (w / 2.0 - 0.05), y + 0.96, z0 + tief / 2.0), Vector3(0.12, 0.09, tief), hell)
		_bretter(n, Vector3(s * (w / 2.0 - 0.05), y, z0 + 0.06), Vector3(s * (w / 2.0 - 0.05), y, z0 + tief - 0.1), hell)
	n.kiste(n.BALKEN, Vector3(0, y + 0.98, z0 + tief - 0.06), Vector3(w + 0.06, 0.09, 0.17), hell)
	n.kiste(n.BALKEN, Vector3(0, y + 0.17, z0 + tief - 0.08), Vector3(w, 0.07, 0.07), hell)
	_bretter(n, Vector3(-w / 2.0 + 0.1, y, z0 + tief - 0.06), Vector3(w / 2.0 - 0.1, y, z0 + tief - 0.06), hell)
	if schnee > 0.0:
		n.kiste(n.SCHNEE, Vector3(0, y + 1.05, z0 + tief - 0.06), Vector3(w + 0.04, 0.09, 0.16), "f4f7fb")
	else:
		var k := 3
		for i in range(k):
			n.blumenkasten(Transform3D(Basis(), Vector3(-w / 2.0 + w * (i + 0.5) / k, y + 0.86, z0 + tief + 0.10)), w / k - 0.12)


static func _bretter(n, a: Vector3, b: Vector3, holz: Color) -> void:
	"""Geländerbretter mit Taille (Laubsäge-Muster) von a nach b"""
	var L := a.distance_to(b)
	var dir := (b - a).normalized()
	var ba := Basis(dir, Vector3.UP, dir.cross(Vector3.UP))
	if n.stufe == 0:
		n.kiste(n.BRETTER, (a + b) / 2.0 + Vector3(0, 0.55, 0), Vector3(L, 0.72, 0.03), holz, ba)
		return
	var z := maxi(1, int(L / 0.185))
	for i in range(z):
		var m: Vector3 = a + dir * (L * (i + 0.5) / z)
		var b0 := L / z - 0.03
		var c := holz.darkened(0.12 * n.zahl())
		if n.stufe < 2:                                          # von weitem ohne Taille
			n.kiste(n.BALKEN, m + Vector3(0, 0.55, 0), Vector3(b0 * 0.75, 0.78, 0.028), c, ba)
			continue
		n.kiste(n.BALKEN, m + Vector3(0, 0.27, 0), Vector3(b0, 0.24, 0.028), c, ba)
		n.kiste(n.BALKEN, m + Vector3(0, 0.45, 0), Vector3(b0 * 0.66, 0.14, 0.026), c, ba)
		n.kiste(n.BALKEN, m + Vector3(0, 0.56, 0), Vector3(b0 * 0.42, 0.10, 0.026), c, ba)
		n.kiste(n.BALKEN, m + Vector3(0, 0.67, 0), Vector3(b0 * 0.66, 0.14, 0.026), c, ba)
		n.kiste(n.BALKEN, m + Vector3(0, 0.84, 0), Vector3(b0, 0.22, 0.028), c, ba)


static func _treppe(n, x: float, z0: float, hoch: float, breit: float) -> void:
	"""Steintreppe von vorn zur Tür, mit Handlauf"""
	var st := 5
	var auf := 0.29
	n.kiste(n.STEIN, Vector3(x, hoch / 2.0 - 0.01, z0 + 0.45), Vector3(breit, hoch - 0.02, 0.9), "a39c90")
	n.kiste(n.STEIN, Vector3(x, hoch - 0.02, z0 + 0.46), Vector3(breit + 0.08, 0.06, 0.96), "c4beb2")
	for i in range(st - 1):
		var h := hoch * (st - 1 - i) / st
		var z := z0 + 0.9 + auf * (i + 0.5)
		n.kiste(n.STEIN, Vector3(x, h / 2.0, z), Vector3(breit, h, auf), "a39c90")
		n.kiste(n.STEIN, Vector3(x, h, z + 0.02), Vector3(breit + 0.08, 0.05, auf + 0.04), "c4beb2")
	if n.stufe > 0:
		var a := Vector3(x + breit / 2.0 - 0.06, hoch, z0 + 0.8)
		var b := Vector3(x + breit / 2.0 - 0.06, 0.2, z0 + 0.9 + auf * (st - 1.4))
		for s in [0.0, -breit + 0.12]:
			var o := Vector3(s, 0, 0)
			n.stange(n.BLECH, a + o, a + o + Vector3(0, 0.92, 0), 0.02, "33312e")
			n.stange(n.BLECH, b + o, b + o + Vector3(0, 0.92, 0), 0.02, "33312e")
			n.stange(n.BLECH, a + o + Vector3(0, 0.92, 0), b + o + Vector3(0, 0.92, 0), 0.024, "33312e")
			n.stange(n.BLECH, a + o + Vector3(0, 0.46, 0), b + o + Vector3(0, 0.46, 0), 0.014, "33312e")


static func rezeption(q: Dictionary, stufe: int):
	var w := float(q.get("w", 12.0))
	var d := float(q.get("d", 8.0))
	var n = Netz.new(stufe, float(q.get("saat", 0.3)))
	var schnee := float(q.get("schnee", 0.0))
	var putz := "efe7d6"
	var laerche := Color.html("#a87c50")
	var i := Transform3D()
	var v := seite(0, w, d)
	var klar := stufe > 0
	var tx := w * 0.3                                          # Tür wie bisher
	# grosse Fensterfront: vier Felder, links Bruchstein, rechts Lärche
	var fx0 := -w * 0.12 - w * 0.3
	var fb := w * 0.6 / 4.0
	var lo := []
	for k in range(4):
		lo.append(n.fenster(v, fx0 + fb * (k + 0.5), 0.32, fb - 0.10, 2.2, {"sprossen": [0, 0], "rahmen": "3f4a4c", "sims": false, "klar": klar, "licht": 1.0, "tief": 0.10}))
	var tl := [tx - 0.8, 0.0, tx + 0.8, 2.2]
	if stufe == 0 or q.has("offen"):                           # sonst eigene Knoten (haeuser_begehbar.gd); «offen»: nur für Bilder
		var auf := float(q.get("offen", 0.0))
		for s in [-1.0, 1.0]:                                      # Schiebetür aus Glas, zwei Flügel
			var mx: float = tx + s * (0.40 + 0.72 * auf)
			_glasfluegel(n, Vector3(mx, 0, d / 2.0 - 0.13), 0.8, 2.2, klar)
	n.kiste(n.BLECH, Vector3(tx, 2.26, d / 2.0 + 0.02), Vector3(1.9, 0.14, 0.12), "3f4a4c")
	n.kiste(n.FLIESEN, Vector3(tx, 0.015, d / 2.0 + 0.45), Vector3(1.9, 0.03, 0.9), "4a4a48")
	var hoch := func(_x): return 3.42
	var stein_b := fx0 - 0.05 + w / 2.0
	var vs := v * Transform3D(Basis(), Vector3(-w / 2.0 + stein_b / 2.0, 0, 0.06))
	n.wand(n.STEIN, vs, stein_b, hoch, [], "a89f90", 0.0)
	var ab := fx0 - 0.05                                       # der Rest der Front: Lärche senkrecht
	var br := w / 2.0 - ab
	var vm := v * Transform3D(Basis(), Vector3(ab + br / 2.0, 0, 0))
	var vers := func(l): return [l[0] - ab - br / 2.0, l[1], l[2] - ab - br / 2.0, l[3]]
	var alle := lo.duplicate()
	alle.append(tl)
	n.wand(n.BRETTER, vm, br, hoch, alle.map(vers), laerche, 0.16, true)
	n.kiste(n.STEIN, Vector3(fx0 + fb * 2.0, 0.15, d / 2.0 + 0.05), Vector3(fb * 4.0 + 0.1, 0.30, 0.16), "a89f90")
	n.kiste(n.STEIN, Vector3(fx0 + fb * 2.0, 0.315, d / 2.0 + 0.07), Vector3(fb * 4.0 + 0.16, 0.05, 0.24), "c4beb2")
	for k in [1, 2, 3]:
		var t := seite(k, w, d)
		var bb := w if k == 2 else d
		var ls := []
		if k != 2:
			for x in [-d * 0.235, 0.0, d * 0.235]:
				ls.append(n.fenster(t, x, 1.3, 1.2, 1.0, {"sprossen": [0, 1], "rahmen": "3f4a4c", "klar": klar, "licht": 1.0, "simsfarbe": "8a8f90"}))
		else:
			for x in [-w * 0.3, w * 0.3]:
				ls.append(n.fenster(t, x, 1.6, 1.2, 0.7, {"sprossen": [0, 1], "rahmen": "3f4a4c", "klar": klar, "licht": 1.0, "simsfarbe": "8a8f90"}))
		n.wand(n.PUTZ, t, bb, hoch, ls, putz, 0.14)
		n.kiste(n.STEIN, t * Vector3(0, 0.25, 0.03), Vector3(bb + 0.12, 0.5, 0.08), "a89f90", t.basis)
		if stufe > 0:                                            # Holzband unter dem Dach
			n.kiste(n.BRETTER, t * Vector3(0, 3.05, 0.03), Vector3(bb + 0.06, 0.62, 0.05), laerche, t.basis)
	# Flachdach: Holz am Rand, Blech, Kies
	n.kiste(n.BRETTER, Vector3(0, 3.47, 0), Vector3(w + 1.1, 0.10, d + 1.1), laerche.lightened(0.06))
	for k in range(4):
		var t := seite(k, w + 1.2, d + 1.2)
		var bb: float = (w if k % 2 == 0 else d) + 1.2
		n.kiste(n.BALKEN, t * Vector3(0, 3.58, 0), Vector3(bb + 0.05, 0.26, 0.05), laerche.darkened(0.08), t.basis)
		n.kiste(n.BLECH, t * Vector3(0, 3.725, -0.05), Vector3(bb + 0.10, 0.035, 0.20), "4c4f50", t.basis)
	n.kiste(n.KIES, Vector3(0, 3.62, 0), Vector3(w + 1.1, 0.06, d + 1.1), "a7a39a")
	if schnee > 0.0:
		n.kiste(n.SCHNEE, Vector3(0, 3.73 + schnee / 2.0, 0), Vector3(w + 1.1, schnee, d + 1.1), "f4f7fb")
	for s in [-1.0, 1.0]:                                      # Fallrohre hinten
		n.stange(n.BLECH, Vector3(s * (w / 2.0 + 0.08), 0.05, -d / 2.0 + 0.3), Vector3(s * (w / 2.0 + 0.08), 3.45, -d / 2.0 + 0.3), 0.045, "6f7678")
	# Vordach: rotes Blech auf Holzbalken, zwei Stützen (Platz wie bisher)
	var cx := -w * 0.05
	var cb := w * 0.7
	var z1 := d / 2.0
	n.kiste(n.BLECH, Vector3(cx, 3.02, z1 + 1.5), Vector3(cb, 0.05, 3.0), "b23a2c")
	n.kiste(n.BRETTER, Vector3(cx, 2.97, z1 + 1.5), Vector3(cb - 0.1, 0.04, 2.9), laerche.lightened(0.1))
	n.kiste(n.BLECH, Vector3(cx, 2.98, z1 + 3.0), Vector3(cb + 0.04, 0.20, 0.05), "a03225")
	for s in [-1.0, 1.0]:
		n.kiste(n.BLECH, Vector3(cx + s * cb / 2.0, 2.98, z1 + 1.5), Vector3(0.05, 0.20, 3.0), "a03225")
	if stufe > 0:
		for k in range(7):
			n.kiste(n.BALKEN, Vector3(cx - cb / 2.0 + 0.2 + (cb - 0.4) * k / 6.0, 2.88, z1 + 1.5), Vector3(0.09, 0.15, 2.9), laerche)
	n.kiste(n.BALKEN, Vector3(cx, 2.74, z1 + 2.86), Vector3(cb - 0.1, 0.16, 0.12), laerche.darkened(0.06))
	for x in [-w * 0.38, w * 0.28]:
		n.kiste(n.BALKEN, Vector3(x, 1.42, z1 + 2.86), Vector3(0.15, 2.5, 0.15), laerche.darkened(0.06))
		n.kiste(n.BLECH, Vector3(x, 0.09, z1 + 2.86), Vector3(0.2, 0.18, 0.2), "4c4f50")
		if stufe > 0:
			for s in [-1.0, 1.0]:
				n.kiste(n.BALKEN, Vector3(x + s * 0.26, 2.44, z1 + 2.86), Vector3(0.09, 0.72, 0.09), laerche.darkened(0.06), Basis(Vector3.BACK, -s * PI / 4.0))
	if schnee > 0.0:
		n.kiste(n.SCHNEE, Vector3(cx, 3.05 + schnee * 0.4, z1 + 1.5), Vector3(cb, schnee * 0.8, 3.0), "f4f7fb")
	# Schild
	n.kiste(n.GLATT, Vector3(0, 4.05, z1 + 0.4), Vector3(3.4, 0.7, 0.10), "1f4f78")
	if stufe > 0:
		for e in [[0, 0.33, 3.5, 0.06], [0, -0.33, 3.5, 0.06], [-1.72, 0, 0.06, 0.7], [1.72, 0, 0.06, 0.7]]:
			n.kiste(n.BLECH, Vector3(e[0], 4.05 + e[1], z1 + 0.41), Vector3(e[2], e[3], 0.13), "c9ccce")
		for s in [-1.2, 1.2]:
			n.stange(n.BLECH, Vector3(s, 3.6, z1 + 0.34), Vector3(s, 3.8, z1 + 0.34), 0.03, "4c4f50")
	# Fahnenmasten
	for x in [-w / 2.0 - 1.5, -w / 2.0 - 3.0]:
		n.stange(n.BLECH, Vector3(x, 0, z1 + 1.0), Vector3(x, 6.0, z1 + 1.0), 0.05, "d8d8dc", 0, 0.035)
		n.kiste(n.STEIN, Vector3(x, 0.06, z1 + 1.0), Vector3(0.4, 0.12, 0.4), "a89f90")
		n.kugel(n.GLATT, Vector3(x, 6.05, z1 + 1.0), Vector3.ONE * 0.07, "d8b040")
	if stufe > 0:
		_vor_rezeption(n, w, z1, laerche, schnee)
		n.innen = true
		Innen.rezeption(n, w, d, tl)
		n.innen = false
	return n


static func _glasfluegel(n, o: Vector3, b: float, h: float, klar: bool) -> void:
	var c := "3f4a4c"
	for e in [[0, 0.05, b, 0.1], [0, h - 0.04, b, 0.08], [-b / 2 + 0.03, h / 2, 0.06, h], [b / 2 - 0.03, h / 2, 0.06, h]]:
		n.kiste(n.BLECH, o + Vector3(e[0], e[1], 0), Vector3(e[2], e[3], 0.05), c)
	if klar:
		n.scheibe(o + Vector3(-b / 2, 0, 0), o + Vector3(b / 2, 0, 0), o + Vector3(b / 2, h, 0), o + Vector3(-b / 2, h, 0))
		n.kiste(n.GLATT, o + Vector3(0, 1.25, 0.004), Vector3(b - 0.12, 0.05, 0.004), "e8eef0")
	else:
		var fb := Color(b / 4.0, h / 4.0, 1.0)
		n.viereck(n.FENSTER, [o + Vector3(-b / 2, 0, 0.14), o + Vector3(b / 2, 0, 0.14), o + Vector3(b / 2, h, 0.14), o + Vector3(-b / 2, h, 0.14)], Vector3.BACK,
				[Vector2(), Vector2(b, 0), Vector2(b, h), Vector2(0, h)], [fb, fb, fb, fb], 0.3)


static func _vor_rezeption(n, w: float, z1: float, holz: Color, schnee: float) -> void:
	"""Bank, Pflanztröge, Prospektständer und Infotafel unter dem Vordach"""
	var bx := -w * 0.30
	for k in range(4):
		n.kiste(n.BALKEN, Vector3(bx, 0.46, z1 + 0.42 + k * 0.115), Vector3(1.8, 0.04, 0.10), holz.lightened(0.1))
	for k in range(3):
		n.kiste(n.BALKEN, Vector3(bx, 0.62 + k * 0.13, z1 + 0.34 - k * 0.02), Vector3(1.8, 0.10, 0.035), holz.lightened(0.1))
	for s in [-0.75, 0.75]:
		n.kiste(n.BLECH, Vector3(bx + s, 0.22, z1 + 0.60), Vector3(0.05, 0.44, 0.42), "3a3d3e")
		n.kiste(n.BLECH, Vector3(bx + s, 0.66, z1 + 0.33), Vector3(0.05, 0.5, 0.04), "3a3d3e")
	for x in [w * 0.3 - 1.35, w * 0.3 + 1.35]:                 # Tröge neben der Tür
		n.kiste(n.BRETTER, Vector3(x, 0.25, z1 + 0.42), Vector3(0.55, 0.5, 0.55), holz.darkened(0.15))
		n.kugel(n.GLATT, Vector3(x, 0.82, z1 + 0.42), Vector3(0.23, 0.34, 0.23), "2c4a26", 9, 6)
		n.blaetter(Transform3D(Basis(), Vector3(x, 0.82, z1 + 0.42)), Vector3(0.29, 0.40, 0.29), 420 if n.stufe > 1 else 120, "5f9648", 0.075)
		if schnee <= 0.0:
			for k in range(9):
				n.blaetter(Transform3D(Basis(), Vector3(x + 0.24 * cos(k * 0.7), 0.55 + 0.05 * n.zahl(), z1 + 0.42 + 0.24 * sin(k * 0.7))), Vector3.ONE * 0.05, 12, ["e8b832", "d85a28", "f0e8d8"][k % 3], 0.055)
	# Infotafel mit Platzplan links
	var tx := -w * 0.43 - 0.55
	for s in [-0.55, 0.55]:
		n.kiste(n.BALKEN, Vector3(tx + s, 1.0, z1 + 1.6), Vector3(0.1, 2.0, 0.1), holz.darkened(0.1))
	n.kiste(n.BALKEN, Vector3(tx, 1.45, z1 + 1.6), Vector3(1.1, 0.95, 0.05), holz)
	n.kiste(n.GLATT, Vector3(tx, 1.45, z1 + 1.632), Vector3(0.98, 0.83, 0.01), "dfe8d2")
	n.kiste(n.GLATT, Vector3(tx, 1.76, z1 + 1.640), Vector3(0.98, 0.20, 0.006), "6fa3c4")
	for k in range(14):
		n.kiste(n.GLATT, Vector3(tx - 0.40 + 0.8 * n.zahl(), 1.10 + 0.5 * n.zahl(), z1 + 1.640), Vector3(0.05 + 0.06 * n.zahl(), 0.05, 0.006), ["c8553a", "d8b04a", "7f9f5a", "8a7a6a"][k % 4])
	n.kiste(n.BLECH, Vector3(tx, 2.06, z1 + 1.62), Vector3(1.4, 0.04, 0.34), "4c4f50")
