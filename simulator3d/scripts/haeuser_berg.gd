extends RefCounted
## Häuser (Nr. haeuser-1): Hof, Berg, Wald und Kirche von aussen, gebaut mit haeuser_netz.gd. Masse, Türen und Platz wie in
## bib_objekte.gd (_k_barn, _k_stable, _k_boathouse, _k_latrine, _k_shed, _k_cable_station, _k_church), bib_berg.gd (_b_alp_hut,
## _b_cowshed, _b_chapel, _b_stone_hut) und scenes.gd (hut). Ursprung am Boden in der Mitte, vorn = +z.
## baue(art, q, stufe) -> Haeuser-Netz oder null. q wie bisher (w, d, len, col, up, rise, warm), dazu «saat» (kleine Unterschiede),
## «schnee» (m auf dem Dach), «ohne_tuer» (nur Rahmen und dunkles Loch, wenn der Simulator die Tür selbst bewegt).
## Eigene Bauteile: deckdach (Steinplatten oder Holzschindeln), brettertor, bogen (Rundbogen: Fenster, Portal, Schallöffnung), uhr.

const Netz = preload("res://scripts/haeuser_netz.gd")

const ARTEN := ["barn", "stable", "boathouse", "latrine", "shed", "cable_station", "church", "alp_hut", "cowshed", "chapel", "stone_hut", "hut"]
const WEISS := "f2ece0"
const NACHTS := "15110d"
const EISEN := "33312e"
const SCHNEE := "f4f7fb"
const QUER := Transform3D(Basis(Vector3.UP, PI / 2.0), Vector3.ZERO)      # First längs x statt längs z


static func hat(art: String) -> bool:
	return art in ARTEN


static func baue(art: String, q := {}, stufe := 2):
	match art:
		"barn": return scheune(q, stufe)
		"stable": return stall(q, stufe)
		"boathouse": return bootshaus(q, stufe)
		"latrine": return plumpsklo(q, stufe)
		"shed": return schuppen(q, stufe)
		"cable_station": return seilbahn(q, stufe)
		"church": return kirche(q, stufe)
		"alp_hut": return alphuette(q, stufe)
		"cowshed": return kuhstall(q, stufe)
		"chapel": return kapelle(q, stufe)
		"stone_hut": return steinhuette(q, stufe)
		"hut": return huette(q, stufe)
	return null


# ---- Hilfen -----------------------------------------------------------------------------------------------------------
static func seite(k: int, w: float, d: float) -> Transform3D:
	"""die vier Wände: 0 vorn, 1 rechts, 2 hinten, 3 links (Ursprung unten in der Wandmitte, z nach aussen)"""
	var b := Basis(Vector3.UP, [0.0, PI / 2.0, PI, -PI / 2.0][k])
	return Transform3D(b, b * Vector3(0, 0, (d if k % 2 == 0 else w) / 2.0))


static func vor(t: Transform3D, z: float) -> Transform3D:
	return t * Transform3D(Basis(), Vector3(0, 0, z))


static func _farbe(q: Dictionary, wahl: Array) -> Color:
	"""die gewünschte Farbe, sonst je nach saat eine aus der Liste (saat 0 = die bisherige)"""
	if q.has("col"):
		return Netz.f(q["col"])
	return Netz.f(wahl[int(float(q.get("saat", 0.0)) * 9.99) % wahl.size()])


static func _dachlinie(y: float, hoch: float, breit: float, mitte := 0.0, dick := 0.16) -> Callable:
	"""Oberkante einer Wand unter dem Satteldach: Höhe nach Abstand vom First"""
	return func(x: float) -> float: return y + hoch * (1.0 - absf(x - mitte) / (breit / 2.0)) - dick * 0.75


static func _flach(h: float) -> Callable:
	return func(_x: float) -> float: return h


static func lampe(n, t: Transform3D, x: float, y: float, aus := 0.3) -> void:
	"""eine Stalllaterne an einem Arm, y = Höhe des Lichts"""
	if n.stufe == 0:
		return
	n.kiste(n.BLECH, t * Vector3(x, y + 0.20, aus / 2.0), Vector3(0.035, 0.035, aus), EISEN, t.basis)
	n.kiste(n.BLECH, t * Vector3(x, y + 0.12, aus), Vector3(0.20, 0.03, 0.20), EISEN, t.basis)
	n.kiste(n.FENSTER, t * Vector3(x, y, aus), Vector3(0.13, 0.20, 0.13), Color(0.03, 0.05, 1.0), t.basis)
	n.kiste(n.BLECH, t * Vector3(x, y - 0.11, aus), Vector3(0.16, 0.025, 0.16), EISEN, t.basis)


static func scheibe(n, t: Transform3D, x: float, y: float, b: float, h: float, z: float, licht := 0.6) -> void:
	"""eine Scheibe ohne Vorhang (Stall, Kirche, Gondel): das Muster sieht nur die Mitte des Fensters"""
	var f := Color(clampf(b / 4.0, 0.01, 1.0), clampf(h / 4.0, 0.01, 1.0), licht)
	var g := Vector2(f.r, f.g) * 4.0
	n.viereck(n.FENSTER, [t * Vector3(x - b / 2, y, z), t * Vector3(x + b / 2, y, z), t * Vector3(x + b / 2, y + h, z), t * Vector3(x - b / 2, y + h, z)],
			t.basis.z.normalized(), [Vector2(0.4 * g.x, 0), Vector2(0.6 * g.x, 0), Vector2(0.6 * g.x, g.y), Vector2(0.4 * g.x, g.y)], [f, f, f, f], n.zahl())


static func latte(n, art: int, t: Transform3D, a: Vector2, b: Vector2, z: float, breit: float, dick: float, col) -> void:
	"""ein Brett in der Wandebene von a nach b (auch schräg)"""
	var dd := b - a
	n.kiste(art, t * Vector3((a.x + b.x) / 2.0, (a.y + b.y) / 2.0, z), Vector3(dd.length(), breit, dick), col, t.basis * Basis(Vector3.BACK, atan2(dd.y, dd.x)))


static func brettertor(n, t: Transform3D, x: float, y: float, b: float, h: float, col, o := {}) -> void:
	"""ein Tor oder eine Stalltür aus senkrechten Brettern auf der Wand. o: fluegel (1, 2), kreuz («X», «Z», «»), leiste (Farbe der
	Leisten), rahmen (Farbe oder null), griff (-1, 1), schiene (Schiebetor)"""
	var c := Netz.f(col)
	var fl := int(o.get("fluegel", 1))
	var lc := Netz.f(o.get("leiste", c.lightened(0.14)))
	var kreuz := str(o.get("kreuz", "Z"))
	if n.stufe == 0:
		n.kiste(n.BALKEN, t * Vector3(x, y + h / 2, 0.03), Vector3(b, h, 0.06), c, t.basis, ["z-"])
		if kreuz == "X":
			for s in [-1.0, 1.0]:
				latte(n, n.GLATT, t, Vector2(x - s * b / 2.0 * 0.95, y + 0.05), Vector2(x + s * b / 2.0 * 0.95, y + h - 0.05), 0.07, 0.15, 0.02, lc)
		return
	var ra = o.get("rahmen", c.darkened(0.15))
	if ra != null:
		for e in [[0, h + 0.05, b + 0.24, 0.12], [-b / 2 - 0.06, h / 2, 0.12, h], [b / 2 + 0.06, h / 2, 0.12, h]]:
			n.kiste(n.BALKEN, t * Vector3(x + e[0], y + e[1], 0.05), Vector3(e[2], e[3], 0.10), ra, t.basis)
	var fb := b / fl
	for k in range(fl):
		var mx := x - b / 2 + fb * (k + 0.5)
		var innen := fb - 0.02
		var za := maxi(3, int(innen / (0.17 if n.stufe > 1 else 0.4)))
		for i in range(za):
			n.kiste(n.BALKEN, t * Vector3(mx - innen / 2 + innen * (i + 0.5) / za, y + h / 2, 0.025), Vector3(innen / za - 0.010, h - 0.01, 0.05), c.darkened(0.14 * n.zahl()), t.basis, ["z-"])
		var lb := 0.13 if h > 1.4 else 0.09
		for yy in [lb * 0.9, h - lb * 0.9]:
			n.kiste(n.BALKEN, t * Vector3(mx, y + yy, 0.065), Vector3(innen, lb, 0.035), lc, t.basis)
		var u := innen / 2 - 0.05
		var y0 := y + lb * 1.4
		var y1 := y + h - lb * 1.4
		if kreuz != "":
			var dr := 1.0 if k == 0 else -1.0
			latte(n, n.BALKEN, t, Vector2(mx - dr * u, y0), Vector2(mx + dr * u, y1), 0.062, lb, 0.03, lc)
			if kreuz == "X":
				latte(n, n.BALKEN, t, Vector2(mx + dr * u, y0), Vector2(mx - dr * u, y1), 0.066, lb, 0.03, lc)
		if kreuz == "X":
			for s in [-1.0, 1.0]:
				n.kiste(n.BALKEN, t * Vector3(mx + s * (innen / 2 - lb / 2), y + h / 2, 0.069), Vector3(lb, h, 0.03), lc, t.basis)
		var au := -1.0 if k == 0 else 1.0                      # Bänder an der Aussenkante
		if not bool(o.get("schiene", false)):
			for yy in [lb * 0.9, h - lb * 0.9]:
				n.kiste(n.BLECH, t * Vector3(mx + au * innen * 0.30, y + yy, 0.088), Vector3(innen * 0.38, 0.045, 0.012), EISEN, t.basis)
		var gx := mx - au * (innen / 2 - 0.12)
		n.kiste(n.BLECH, t * Vector3(gx, y + minf(1.05, h * 0.55), 0.10), Vector3(0.05, 0.20, 0.03), EISEN, t.basis)
	if bool(o.get("schiene", false)):
		n.kiste(n.BLECH, t * Vector3(x, y + h + 0.17, 0.12), Vector3(b + 0.9, 0.07, 0.05), EISEN, t.basis)
		for k in range(fl):
			for s in [-0.3, 0.3]:
				n.kiste(n.BLECH, t * Vector3(x - b / 2 + fb * (k + 0.5) + s * fb, y + h + 0.05, 0.12), Vector3(0.06, 0.26, 0.03), EISEN, t.basis)


static func deckdach(n, t: Transform3D, breit: float, lang: float, y: float, hoch: float, col, o := {}) -> void:
	"""Satteldach mit einzelnen Steinplatten (platten = true) oder Holzschindeln, First längs z von t. Masse wie n.satteldach.
	o: platten, holz, schnee, sparren, dick, rinne"""
	var dick := float(o.get("dick", 0.16))
	var holz := Netz.f(o.get("holz", "6a4a30"))
	var platten := bool(o.get("platten", true))
	var sd := float(o.get("schnee", 0.0))
	var L := Vector2(breit / 2.0, hoch).length()
	var wink := atan2(hoch, breit / 2.0)
	var h := 0.05 if platten else 0.028
	for s in [-1.0, 1.0]:
		var b := t.basis * Basis(Vector3.BACK, -s * wink)
		var m := t * Vector3(s * breit / 4.0, y + hoch / 2.0, 0)
		var nn := b.y.normalized()
		n.kiste(n.BRETTER, m - nn * dick * 0.5, Vector3(L, dick, lang - 0.02), holz, b, ["y+"])
		deckung(n, platten, m, b.x * s, b.z, nn, L, lang, col, sd > 0.05)
		if n.stufe > 0:
			for zz in [-1.0, 1.0]:                             # Ortgang
				n.kiste(n.BALKEN, m + b * Vector3(0, -0.10, zz * (lang / 2.0 + 0.0)), Vector3(L + 0.02, 0.22, 0.05), holz.lightened(0.06), b)
			if bool(o.get("sparren", true)):
				var z := maxi(2, int(lang / 0.85))
				for i in range(z + 1):
					n.kiste(n.BALKEN, m + b * Vector3(0, -dick - 0.06, -lang / 2.0 + 0.12 + (lang - 0.24) * i / z), Vector3(L - 0.12, 0.13, 0.11), holz.darkened(0.12), b)
			var fz := maxi(2, int(lang / 0.62)) if sd <= 0.05 else 0
			var fw := clampf(L * 0.14, 0.18, 0.38)
			for i in range(fz):                                # Firstplatten
				var fl := lang / fz
				n.kiste(n.PUTZ if platten else n.BALKEN, m + b * Vector3(-s * (L / 2.0 - fw * 0.42), h + 0.03, -lang / 2.0 + fl * (i + 0.5)), Vector3(fw, 0.045, fl - 0.015), Netz.f(col).lightened(0.10 * n.zahl()), b)
		if sd > 0.0:
			n.kiste(n.SCHNEE, m + nn * (sd * 0.5 + h * 0.8), Vector3(L + 0.10, sd, lang + 0.08), SCHNEE, b)
	if sd > 0.0:
		var a := Vector3(0, y + hoch + sd * 0.75 + h, 0)
		n.stange(n.SCHNEE, t * (a - Vector3(0, 0, lang / 2.0 + 0.04)), t * (a + Vector3(0, 0, lang / 2.0 + 0.04)), sd * 0.7, SCHNEE, 10)


static func deckung(n, platten: bool, m: Vector3, ab: Vector3, quer: Vector3, nn: Vector3, L: float, lang: float, col, nur_rand := false) -> void:
	"""eine Dachfläche (Mitte m, ab = den Hang hinunter) mit überlappenden Platten oder Schindeln, jede etwas anders"""
	var c := Netz.f(col)
	var ort := func(u: float, v: float, hh: float) -> Vector3: return m + quer * u + ab * (L / 2.0 - v) + nn * hh
	var g := c.darkened(0.45) if n.stufe > 0 else c
	var e := []
	var uv := []
	for q in [[-1, 0], [1, 0], [1, 1], [-1, 1]]:
		e.append(ort.call(q[0] * lang / 2.0, q[1] * L, 0.0))
		uv.append(Vector2(q[0] * lang / 2.0, q[1] * L) * (0.62 if platten else 0.8))
	n.viereck(n.GLATT if n.stufe > 0 else (n.STEIN if platten else n.BRETTER), e, nn, uv, [g, g, g, g], 0.3)
	if n.stufe == 0:
		return
	var h := 0.05 if platten else 0.028
	var rb := 0.62 if platten else 0.20
	var rh := 0.46 if platten else 0.30
	if n.stufe == 1:
		rb *= 1.9 if platten else 4.6
		rh *= 1.35 if platten else 1.7
	elif not platten and L * lang > 34.0:                      # grosse Schindeldächer: etwas breiter
		rb = 0.34
		rh = 0.36
	var reihen := maxi(2, int(round(L / rh)))
	rh = L / reihen
	var art: int = n.PUTZ if platten else n.BALKEN
	for r in range(1 if nur_rand else reihen):
		var u: float = -lang / 2.0 - 0.02
		var v0 := r * rh
		var erste := true
		while u < lang / 2.0 - 0.01:
			var b: float = rb * (0.70 + 0.65 * n.zahl())
			if erste:
				b *= 0.4 + 0.6 * n.zahl()
				erste = false
			if lang / 2.0 - u - b < rb * 0.35:
				b = lang / 2.0 + 0.02 - u
			var j0: float = v0 - (0.05 if platten else 0.025) * n.zahl()
			var j1: float = j0 + (0.03 * (n.zahl() - 0.5) if platten else 0.0)
			var hh: float = h * (0.8 + 0.6 * n.zahl())
			var sp := 0.008
			var p := [ort.call(u + sp, j0, hh), ort.call(u + b - sp, j1, hh), ort.call(u + b - sp, v0 + rh + 0.02, 0.012), ort.call(u + sp, v0 + rh + 0.02, 0.012)]
			var ton: float = n.zahl()
			var cc := c.darkened(0.30 * (1.0 - ton)).lightened(0.16 * ton)
			if n.zahl() > 0.82:                                # Flechten, Moos
				cc = cc.lerp(Color.html("#8a8a52"), 0.22)
			var z: float = n.zahl()
			var w := Vector2(z * 9.0, z * 4.0)
			var un := [Vector2(0, 0), Vector2(b, 0), Vector2(b, rh), Vector2(0, rh)]
			for i in range(4):
				un[i] = (un[i] if platten else Vector2(un[i].y, un[i].x)) + w
			n.viereck(art, p, nn, un, [cc, cc, cc, cc], z)
			var ck := cc.darkened(0.35)                        # Stirn und Seiten
			n.viereck(art, [p[0], p[1], ort.call(u + b - sp, j1, 0.0), ort.call(u + sp, j0, 0.0)], ab, un, [ck, ck, ck, ck], z)
			if n.stufe > 1 and platten:
				n.dreieck(art, [p[0], p[3], ort.call(u + sp, j0, 0.0)], [-quer, -quer, -quer], [un[0], un[1], un[2]], [ck, ck, ck], z)
				n.dreieck(art, [p[1], p[2], ort.call(u + b - sp, j1, 0.0)], [quer, quer, quer], [un[0], un[1], un[2]], [ck, ck, ck], z)
			u += b


static func bogen(n, t: Transform3D, x: float, y: float, b: float, h: float, o := {}) -> Array:
	"""eine Öffnung mit Rundbogen (Unterkante y, ganze Höhe h). was: «fenster», «tor» oder «lamellen»; wand [Art, Farbe], einfass
	(Farbe), tief, licht, sprossen. Gibt die Löcher für n.wand zurück (Stufe 0: keine, das Bild liegt auf der Wand)."""
	var was := str(o.get("was", "fenster"))
	var tief := float(o.get("tief", 0.22))
	var r := b / 2.0
	var ky := y + h - r
	var st: int = [4, 5, 12][n.stufe]
	var ein := Netz.f(o.get("einfass", "c9c0ae"))
	var licht := float(o.get("licht", 0.7))
	var g := t.basis
	var an := g.z.normalized()
	var rund := func(i: int, rr: float, z: float) -> Vector3: return t * Vector3(x + rr * cos(PI * i / st), ky + rr * sin(PI * i / st), z)
	if n.stufe == 0:
		var c0: Color = Color(b / 4.0, h / 4.0, licht) if was == "fenster" else Netz.f(o.get("col", "3a2c22"))
		var art: int = n.FENSTER if was == "fenster" else n.GLATT
		var um := Vector2(b / 2.0, h * 0.5)
		n.viereck(art, [t * Vector3(x - r, y, 0.02), t * Vector3(x + r, y, 0.02), t * Vector3(x + r, ky, 0.02), t * Vector3(x - r, ky, 0.02)], an, [um, um, um, um], [c0, c0, c0, c0], 0.4)
		for i in range(st):
			n.dreieck(art, [t * Vector3(x, ky, 0.02), rund.call(i, r, 0.02), rund.call(i + 1, r, 0.02)], [an, an, an], [um, um, um], [c0, c0, c0], 0.4)
		return []
	var wand: Array = o.get("wand", [n.PUTZ, "ece6da"])
	var wc := Netz.f(wand[1])
	var lc := wc.darkened(0.12)
	for i in range(st):                                        # Zwickel über dem Bogen und Leibung im Bogen
		var a0 := PI * i / st
		var a1 := PI * (i + 1) / st
		var p0 := Vector2(x + r * cos(a0), ky + r * sin(a0))
		var p1 := Vector2(x + r * cos(a1), ky + r * sin(a1))
		var oben := y + h
		n.viereck(wand[0], [t * Vector3(p0.x, p0.y, 0), t * Vector3(p1.x, p1.y, 0), t * Vector3(p1.x, oben, 0), t * Vector3(p0.x, oben, 0)], an, [p0, p1, Vector2(p1.x, oben), Vector2(p0.x, oben)], [wc, wc, wc, wc], 0.5)
		var ni: Vector3 = -(g * Vector3(cos((a0 + a1) / 2), sin((a0 + a1) / 2), 0)).normalized()
		n.viereck(wand[0], [rund.call(i, r, 0.0), rund.call(i + 1, r, 0.0), rund.call(i + 1, r, -tief), rund.call(i, r, -tief)], ni, [Vector2(0, 0), Vector2(0.2, 0), Vector2(0.2, tief), Vector2(0, tief)], [lc, lc, lc.darkened(0.25), lc.darkened(0.25)], 0.5)
		var am := (a0 + a1) / 2.0                              # Steinkranz
		var br := float(o.get("kranz", 0.16))
		n.kiste(n.PUTZ, t * Vector3(x + (r + br / 2) * cos(am), ky + (r + br / 2) * sin(am), 0.02), Vector3((r + br) * PI / st - 0.006, br, 0.07), ein.darkened(0.08 * n.zahl()), g * Basis(Vector3.BACK, am - PI / 2.0), ["z-"] if n.stufe > 1 else ["z-", "x+", "x-"])
	var bb := float(o.get("kranz", 0.16))
	for s in [-1.0, 1.0]:
		n.kiste(n.PUTZ, t * Vector3(x + s * (r + bb / 2), (y + ky) / 2, 0.02), Vector3(bb, ky - y, 0.07), ein, g)
	if was != "tor":
		n.kiste(n.PUTZ, t * Vector3(x, y - 0.05, 0.05), Vector3(b + 2.0 * bb + 0.1, 0.10, 0.18), ein.lightened(0.05), g)
	match was:
		"fenster":
			scheibe(n, t, x, y, b, h, -tief + 0.01, licht)
			var ra := Netz.f(o.get("rahmen", "4a4640"))
			var sp := int(o.get("sprossen", 4)) if n.stufe > 1 else 1
			n.kiste(n.BLECH, t * Vector3(x, y + h / 2, -tief + 0.035), Vector3(0.05, h, 0.05), ra, g)
			for i in range(sp):
				n.kiste(n.BLECH, t * Vector3(x, y + (h - r * 0.6) * (i + 1.0) / (sp + 0.0), -tief + 0.03), Vector3(b, 0.035, 0.04), ra, g)
			if n.stufe > 1:
				for s in [-0.5, 0.5]:
					n.kiste(n.BLECH, t * Vector3(x + s * r, y + h / 2, -tief + 0.03), Vector3(0.02, h, 0.03), ra, g)
		"tor":
			var c := Netz.f(o.get("col", "5a3a22"))
			var za := maxi(4, int(b / 0.18))
			for i in range(za):
				n.kiste(n.BALKEN, t * Vector3(x - r + b * (i + 0.5) / za, y + h / 2, -tief + 0.03), Vector3(b / za - 0.01, h, 0.05), c.darkened(0.12 * n.zahl()), g)
			for yy in [0.35, ky - y - 0.05]:
				n.kiste(n.BALKEN, t * Vector3(x, y + yy, -tief + 0.075), Vector3(b, 0.16, 0.04), c.lightened(0.08), g)
				for s in [-1.0, 1.0]:
					n.kiste(n.BLECH, t * Vector3(x + s * r * 0.58, y + yy, -tief + 0.10), Vector3(r * 0.75, 0.05, 0.012), EISEN, g)
			n.kiste(n.BALKEN, t * Vector3(x, y + h / 2, -tief + 0.07), Vector3(0.09, h, 0.04), c.lightened(0.05), g)
			n.stange(n.BLECH, t * Vector3(x + 0.16, y + 1.05, -tief + 0.06), t * Vector3(x + 0.16, y + 1.05, -tief + 0.14), 0.035, "c9a850")
			n.kiste(n.STEIN, t * Vector3(x, y + 0.03, 0.02), Vector3(b + 0.5, 0.06, 0.42), "a8a49c", g)
		"lamellen":
			var dk := Netz.f(NACHTS)
			n.viereck(n.GLATT, [t * Vector3(x - r, y, -tief), t * Vector3(x + r, y, -tief), t * Vector3(x + r, y + h, -tief), t * Vector3(x - r, y + h, -tief)], an, [Vector2(), Vector2(), Vector2(), Vector2()], [dk, dk, dk, dk], 0.5)
			var la := int(h / (0.16 if n.stufe > 1 else 0.30))
			for i in range(la):
				n.kiste(n.BALKEN, t * Vector3(x, y + h * (i + 0.5) / la, -tief * 0.6), Vector3(b, 0.13 if n.stufe > 1 else 0.24, 0.02), "6a5644", g * Basis(Vector3.RIGHT, -0.7))
	return [[x - r, y, x + r, y + h]]


static func uhr(n, t: Transform3D, y: float, r: float) -> void:
	"""eine Turmuhr mit Ring, Strichen und Zeigern"""
	n.stange(n.GLATT, t * Vector3(0, y, -0.02), t * Vector3(0, y, 0.06), r, "f0eadb", [12, 20, 36][n.stufe])
	var za: int = [0, 16, 32][n.stufe]
	for i in range(za):
		var a := TAU * (i + 0.5) / za
		n.kiste(n.BLECH, t * Vector3(r * cos(a), y + r * sin(a), 0.05), Vector3(TAU * r / za + 0.03, 0.09, 0.09), "b8933c", t.basis * Basis(Vector3.BACK, a + PI / 2.0))
	for i in range(12 if n.stufe > 0 else 4):
		var a := TAU * i / (12.0 if n.stufe > 0 else 4.0)
		var lg: float = r * (0.24 if i % 3 == 0 else 0.15)
		n.kiste(n.GLATT, t * Vector3((r * 0.9 - lg / 2) * cos(a), y + (r * 0.9 - lg / 2) * sin(a), 0.068), Vector3(lg, r * (0.075 if i % 3 == 0 else 0.045), 0.012), "26221e", t.basis * Basis(Vector3.BACK, a))
	for z in [[2.62, 0.50, 0.085, 0.078], [1.05, 0.76, 0.055, 0.088]]:
		latte(n, n.GLATT, t, Vector2(-0.12 * r * cos(z[0]), y - 0.12 * r * sin(z[0])), Vector2(z[1] * r * cos(z[0]), y + z[1] * r * sin(z[0])), z[3], z[2] * r, 0.012, "26221e")


static func helm(n, o: Vector3, ringe: Array, art: int, col) -> void:
	"""ein Turmhelm aus Ringen [[Höhe, halbe Breite, rund 0 … 1], …]: unten viereckig, oben achteckig; letzter Ring = Spitze"""
	var c := Netz.f(col)
	for j in range(ringe.size() - 1):
		for i in range(8):
			var p := []
			for e in [[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]]:
				var a: float = TAU * e[0] / 8.0
				var rg: Array = ringe[e[1]]
				var f: float = lerpf(sqrt(2.0) if e[0] % 2 == 1 else 1.0, 1.06, rg[2])
				p.append(o + Vector3(cos(a) * rg[1] * f, rg[0], sin(a) * rg[1] * f))
			var no: Vector3 = (p[1] - p[0]).cross(p[2] - p[0]).normalized() if ringe[j][1] > 0.0 else Vector3.UP
			var am := TAU * (i + 0.5) / 8.0
			if no.dot(Vector3(cos(am), 0.2, sin(am))) < 0.0:
				no = -no
			var b0: float = p[0].distance_to(p[1]) / 2.0
			var b1: float = p[2].distance_to(p[3]) / 2.0
			var cc := c.darkened(0.05 * (i % 2))
			n.viereck(art, p, no, [Vector2(-b0, ringe[j][0]), Vector2(b0, ringe[j][0]), Vector2(b1, ringe[j + 1][0]), Vector2(-b1, ringe[j + 1][0])], [cc, cc, cc, cc], 0.2)


static func kreuz(n, o: Vector3, h: float, col := "c8a43a") -> void:
	n.kiste(n.BLECH, o + Vector3(0, h / 2, 0), Vector3(0.08, h, 0.08), col)
	n.kiste(n.BLECH, o + Vector3(0, h * 0.72, 0), Vector3(h * 0.55, 0.08, 0.08), col)


static func ecken(n, w: float, d: float, y0: float, y1: float, g: float, col, art := -1) -> void:
	for x in [-1.0, 1.0]:
		for z in [-1.0, 1.0]:
			n.kiste(n.BALKEN if art < 0 else art, Vector3(x * (w / 2.0 - g / 2 + 0.03), (y0 + y1) / 2, z * (d / 2.0 - g / 2 + 0.03)), Vector3(g, y1 - y0, g), col)


static func scheite(n, t: Transform3D, breit: float, hoch: float, lang: float, r := 0.075) -> void:
	"""eine Holzbeige an der Wand: Scheite zeigen nach aussen (z), x = Breite"""
	if n.stufe == 0:
		n.kiste(n.BALKEN, t * Vector3(0, hoch / 2, lang / 2), Vector3(breit, hoch, lang), "8a6a48", t.basis)
		return
	if n.stufe == 1:
		r *= 1.7
	var rh := r * 1.75
	for j in range(int(hoch / rh)):
		var za := int(breit / (2.0 * r)) - (j % 2)
		for i in range(za):
			var o := t * Vector3((i - (za - 1) / 2.0) * 2.0 * r, r + j * rh, 0.02 * n.zahl())
			var rr: float = r * (0.85 + 0.17 * n.zahl())
			n.stange(n.BALKEN, o, o + t.basis.z * (lang - 0.05 * n.zahl()), rr, Color.html("#b48a5c").darkened(0.35 * n.zahl()), 5 if n.stufe > 1 else 4)


# ---- Hof --------------------------------------------------------------------------------------------------------------
static func scheune(q: Dictionary, stufe: int):
	var w := float(q.get("w", 14.0))
	var d := float(q.get("d", 10.0))
	var saat := float(q.get("saat", 0.0))
	var schnee := float(q.get("schnee", 0.0))
	var n = Netz.new(stufe, saat)
	var rot := _farbe(q, ["8b2a1f", "8b2a1f", "7a4a2c", "7c6a54"])
	var weiss := Netz.f("e8e0cc")
	var tr := d + 1.2                                          # Traufe 6 m, First 10 m, First längs x
	var linie := _dachlinie(6.0, 4.0, tr)
	var trauf: float = linie.call(d / 2.0)
	for k in range(4):
		var t := seite(k, w, d)
		var bb := w if k % 2 == 0 else d
		var l := []
		if k == 0:
			for x in [-w * 0.35, w * 0.35]:
				l.append(n.fenster(t, x, 1.9, 1.0, 1.1, {"sprossen": [1, 1], "einfass": weiss, "licht": 0.6}))
		elif k == 2:
			for x in [-w * 0.3, 0.0, w * 0.3]:
				l.append(n.fenster(t, x, 1.9, 1.0, 1.1, {"sprossen": [1, 1], "einfass": weiss, "licht": 0.4}))
		else:
			for x in [-d * 0.26, d * 0.26]:
				l.append(n.fenster(t, x, 1.9, 1.0, 1.1, {"sprossen": [1, 1], "einfass": weiss, "licht": 0.6}))
			l.append(n.fenster(t, 0, 6.7, 1.0, 1.2, {"sprossen": [1, 1], "einfass": weiss, "licht": 0.7}))
		n.wand(n.BRETTER, t, bb, linie if k % 2 == 1 else _flach(trauf), l, rot.darkened(0.05 * n.zahl()), 0.12, true, 0.0, k % 2 == 1)
		n.kiste(n.STEIN, t * Vector3(0, 0.25, 0.03), Vector3(bb + 0.12, 0.5, 0.08), "a39c90", t.basis)
		if k % 2 == 1:                                         # weisses Band am Giebel
			n.kiste(n.BALKEN, t * Vector3(0, 5.75, 0.04), Vector3(d, 0.18, 0.06), weiss, t.basis)
	ecken(n, w, d, 0.5, trauf, 0.2, weiss)
	var v := seite(0, w, d)
	brettertor(n, vor(v, 0.06), 0.0, 0.0, 4.0, 4.5, rot.darkened(0.12), {"fluegel": 2, "kreuz": "X", "leiste": weiss, "rahmen": weiss, "schiene": true})
	if stufe == 0:
		n.kiste(n.BALKEN, v * Vector3(0, 4.55, 0.08), Vector3(4.3, 0.14, 0.06), weiss)
	# Heuluke im Quergiebel über dem Tor
	var fy := 8.55
	var hi := d / 2.0 + 0.6
	var zb := hi * (1.0 - (fy - 6.0) / 4.0) - 0.1
	var hl := d / 2.0 - zb
	var kl := _dachlinie(7.7, 0.85, 2.5)
	n.wand(n.BRETTER, v, 1.96, kl, [], rot, 0.0, true, 6.1, true)
	for s in [-1.0, 1.0]:
		n.kiste(n.BRETTER, Vector3(s * 0.95, 7.0, zb + hl / 2.0 - 0.01), Vector3(0.06, 1.6, hl - 0.02), rot)
		n.kiste(n.BALKEN, v * Vector3(s * 0.93, 7.1, 0.02), Vector3(0.12, 1.4, 0.06), weiss)
	brettertor(n, v, 0.0, 6.52, 1.4, 1.15, "4a3626", {"kreuz": "X", "leiste": weiss, "rahmen": weiss, "fluegel": 2})
	n.satteldach(Transform3D(Basis(), Vector3(0, 0, zb + (hl + 0.45) / 2.0)), 2.5, hl + 0.45, 7.7, 0.85, "6a5048", {"holz": "7a5a40", "rinne": false, "sparren": false, "schnee": schnee, "dick": 0.10})
	if stufe > 0:                                              # Aufzugbalken mit Rolle
		n.kiste(n.BALKEN, v * Vector3(0, 8.12, 0.30), Vector3(0.14, 0.16, 0.7), "5a3d28")
		n.stange(n.BLECH, v * Vector3(-0.03, 7.92, 0.56), v * Vector3(0.03, 7.92, 0.56), 0.09, EISEN, 10)
		n.stange(n.LAUB, v * Vector3(0, 7.9, 0.64), v * Vector3(0, 6.7, 0.64), 0.014, "c8b088", 4)
		n.kiste(n.BLECH, v * Vector3(0, 6.68, 0.64), Vector3(0.05, 0.12, 0.05), EISEN)
	n.satteldach(QUER, tr, w + 1.2, 6.0, 4.0, "6a5048", {"holz": "7a5a40", "schnee": schnee, "wandx": d / 2.0, "rohr": [[-1.0, w / 2.0 - 0.25], [1.0, w / 2.0 - 0.25]]})
	for x in [-2.75, 2.75]:
		lampe(n, v, x, 3.6, 0.4)
	return n


static func stall(q: Dictionary, stufe: int):
	var w := float(q.get("w", 16.0))
	var d := float(q.get("d", 6.0))
	var saat := float(q.get("saat", 0.0))
	var schnee := float(q.get("schnee", 0.0))
	var n = Netz.new(stufe, saat)
	var holz := _farbe(q, ["9a6a42", "8a5c3a", "a07a50"])
	var hell := holz.lightened(0.18)
	var tr := d + 1.6                                          # First 0.3 m vor der Mitte (Vordach vorn), Traufe 3 m, First 4.5 m
	var za := int(w / 3.2)
	for k in range(4):
		var t := seite(k, w, d)
		var bb := w if k % 2 == 0 else d
		var mitte: float = [0.0, -0.3, 0.0, 0.3][k]
		var linie := _dachlinie(3.0, 1.5, tr, mitte)
		var l := []
		if k == 0:
			for i in range(za):
				var x := -w / 2.0 + w * (i + 0.5) / za
				l.append([x - 0.6, 0.0, x + 0.6, 2.1])
		else:
			for x in ([-w * 0.33, 0.0, w * 0.33] if k == 2 else [0.0]):
				l.append(n.fenster(t, x, 1.75, 0.8, 0.55, {"sprossen": [0, 1], "rahmen": hell, "licht": 0.7}))
			if k != 2:
				l.append([mitte, 3.0, mitte, 3.0])              # Knick der Wand unter dem First
		var ob: Callable = linie if k % 2 == 1 else _flach(3.0 + 1.5 * (1.0 - (d / 2.0 + (-0.3 if k == 0 else 0.3)) / (tr / 2.0)) - 0.12)
		n.wand(n.BRETTER, t, bb, ob, l, holz, 0.35 if k == 0 else 0.12, false)
		if k != 0:
			n.kiste(n.STEIN, t * Vector3(0, 0.2, 0.03), Vector3(bb + 0.12, 0.4, 0.08), "a39c90", t.basis)
	ecken(n, w, d, 0.0, 3.0, 0.18, hell)
	var v := seite(0, w, d)
	var dk := Netz.f("1c1610")
	for i in range(za):
		var x := -w / 2.0 + w * (i + 0.5) / za
		var zz := -0.35 if stufe > 0 else 0.01
		n.viereck(n.GLATT, [v * Vector3(x - 0.6, 0, zz), v * Vector3(x + 0.6, 0, zz), v * Vector3(x + 0.6, 2.1, zz), v * Vector3(x - 0.6, 2.1, zz)], Vector3.BACK, [Vector2(), Vector2(), Vector2(), Vector2()], [dk, dk, dk, dk], 0.5)
		scheibe(n, v, x, 1.12, 1.2, 0.98, zz + 0.01, 0.75)         # abends brennt im Stall Licht
		brettertor(n, v, x, 0.05, 1.2, 1.1, "6a4428", {"kreuz": "X", "leiste": hell, "rahmen": null})
		# obere Türhälfte: zwei Flügel, offen an die Wand geklappt
		if stufe > 0:
			for s in [-1.0, 1.0]:
				brettertor(n, v, x + s * 1.02, 1.2, 0.58, 0.9, "6a4428", {"kreuz": "Z", "leiste": hell, "rahmen": null})
			for e in [[0, 2.15, 1.44, 0.12], [-0.66, 1.05, 0.12, 2.1], [0.66, 1.05, 0.12, 2.1]]:
				n.kiste(n.BALKEN, v * Vector3(x + e[0], e[1], 0.03), Vector3(e[2], e[3], 0.09), hell)
			n.kiste(n.BLECH, v * Vector3(x, 2.42, 0.03), Vector3(0.30, 0.16, 0.02), "c8b27a")        # Namenstafel leer
			n.kiste(n.BALKEN, v * Vector3(x - 1.02, 1.72, 0.12), Vector3(0.26, 0.05, 0.05), hell)     # Halfterhaken
			n.stange(n.LAUB, v * Vector3(x - 0.96, 1.70, 0.15), v * Vector3(x - 1.00, 1.26, 0.13), 0.022, "8a3a2a", 5)
			n.stange(n.LAUB, v * Vector3(x - 1.08, 1.70, 0.15), v * Vector3(x - 1.00, 1.26, 0.13), 0.018, "8a3a2a", 5)
	n.kiste(n.STEIN, Vector3(0, 0.02, d / 2.0 + 0.45), Vector3(w, 0.05, 0.9), "a8a197")
	n.satteldach(Transform3D(QUER.basis, Vector3(0, 0, 0.3)), tr, w + 0.8, 3.0, 1.5, "7a5a4a", {"holz": holz.darkened(0.15), "schnee": schnee})
	lampe(n, v, 0.0 if za % 2 == 0 else w / za * 0.5, 2.62, 0.4)
	return n


static func kuhstall(q: Dictionary, stufe: int):
	var w := float(q.get("w", 16.0))
	var d := float(q.get("d", 8.0))
	var saat := float(q.get("saat", 0.0))
	var schnee := float(q.get("schnee", 0.0))
	var n = Netz.new(stufe, saat)
	var holz := Netz.f(["6a4a2c", "5f4530", "745238"][int(saat * 9.99) % 3]).lightened(0.08)
	var hell := holz.lightened(0.14)
	var tr := d + 1.4                                          # Traufe 3.2 m, First 5 m
	var linie := _dachlinie(3.2, 1.8, tr)
	var za := int(w / 4.0)
	for k in range(4):
		var bb := w if k % 2 == 0 else d
		n.wand(n.STEIN, seite(k, w, d), bb, _flach(1.0), [], "9a9286", 0.0)
		var t := seite(k, w - 0.1, d - 0.1)
		var l := []
		if k == 0:
			for i in range(za):
				l.append(n.fenster(t, -w / 2.0 + w * (i + 0.5) / za + 1.1, 2.22, 0.6, 0.35, {"sprossen": [0, 1], "rahmen": hell, "sims": false, "licht": 0.7, "tief": 0.10}))
		else:
			for x in ([-w * 0.33, 0.0, w * 0.33] if k == 2 else [-d * 0.22, d * 0.22]):
				l.append(n.fenster(t, x, 1.75, 0.7, 0.45, {"sprossen": [0, 1], "rahmen": hell, "sims": false, "licht": 0.5, "tief": 0.10}))
		n.wand(n.BRETTER, t, bb - 0.1, linie if k % 2 == 1 else _flach(linie.call(d / 2.0)), l, holz, 0.10, false, 1.0, k % 2 == 1)
	n.kiste(n.BALKEN, Vector3(0, 1.03, 0), Vector3(w - 0.02, 0.14, d - 0.02), hell)
	ecken(n, w - 0.1, d - 0.1, 1.0, linie.call(d / 2.0), 0.2, hell)
	var v := seite(0, w, d)
	for i in range(za):
		var x := -w / 2.0 + w * (i + 0.5) / za
		var h := 1.9
		brettertor(n, v, x, 0.1, 1.3, h * 0.52, "573a24", {"kreuz": "", "rahmen": null, "leiste": hell})
		brettertor(n, v, x, 0.1 + h * 0.53, 1.3, h * 0.47, "573a24", {"kreuz": "Z" if stufe > 0 else "", "rahmen": null, "leiste": hell})
		if stufe > 0:
			for e in [[0, h + 0.17, 1.6, 0.16], [-0.71, h / 2 + 0.08, 0.12, h], [0.71, h / 2 + 0.08, 0.12, h]]:
				n.kiste(n.BALKEN, v * Vector3(x + e[0], e[1], 0.04), Vector3(e[2], e[3], 0.12), hell)
			n.kiste(n.STEIN, v * Vector3(x, 0.05, 0.12), Vector3(1.5, 0.10, 0.4), "a8a197")
	if stufe > 0:                                              # Glocken an einem Balken unter dem Vordach
		var gx := -w / 2.0 + w * (maxi(za / 2 - 1, 0) + 0.5) / za + 2.7      # zwischen Fensterchen und nächster Tür
		n.kiste(n.BALKEN, Vector3(gx - 0.35, 2.98, d / 2.0 + 0.02), Vector3(1.5, 0.08, 0.08), hell)
		for k in range(3):
			var o := Vector3(gx - 0.8 + k * 0.45, 2.94, d / 2.0 + 0.06)
			var r: float = 0.11 - 0.015 * k
			n.kiste(n.LAUB, o + Vector3(0, -0.07, 0), Vector3(0.07, 0.16, 0.02), "7a3a22")
			n.stange(n.BLECH, o + Vector3(0, -0.15 - r * 2.0, 0.02), o + Vector3(0, -0.14, 0.02), r, "c09a48", 10, r * 0.55)
	deckdach(n, QUER, tr, w + 0.8, 3.2, 1.8, "8a867e", {"platten": true, "holz": holz.darkened(0.05), "schnee": schnee})
	return n


# ---- See, Garten, Wald ------------------------------------------------------------------------------------------------
static func bootshaus(q: Dictionary, stufe: int):
	var w := float(q.get("w", 6.0))
	var d := float(q.get("d", 8.0))
	var saat := float(q.get("saat", 0.0))
	var schnee := float(q.get("schnee", 0.0))
	var n = Netz.new(stufe, saat)
	var holz := _farbe(q, ["6a4a2e", "5a5f62", "7a5636"]).lightened(0.10)
	var tr := w + 0.8                                          # Traufe 3.2 m, First 5 m, First längs z
	var linie := _dachlinie(3.2, 1.8, tr)
	var blau := "3f6a86"
	for k in range(4):
		var t := seite(k, w, d)
		var bb := w if k % 2 == 0 else d
		var l := []
		if k == 0:
			for x in [-w * 0.24, w * 0.24]:
				l.append(n.fenster(t, x, 1.25, 0.95, 1.05, {"sprossen": [1, 1], "laden": blau, "rahmen": WEISS, "licht": 0.8, "blumen": schnee <= 0.0}))
			l.append(n.fenster(t, 0, 3.35, 0.6, 0.6, {"sprossen": [1, 1], "rahmen": WEISS, "einfass": WEISS, "licht": 0.8}))
		elif k == 1:                                           # rechts: Tür (z = d * 0.2), Fenster (z = -d * 0.2)
			l.append(_tuer(n, t, -d * 0.2, 0.0, 0.9, 2.0, blau, q))
			l.append(n.fenster(t, d * 0.2, 1.6, 0.7, 0.6, {"sprossen": [0, 1], "rahmen": WEISS, "einfass": WEISS, "licht": 1.0}))
		elif k == 3:
			for x in [-d * 0.2, d * 0.2]:
				l.append(n.fenster(t, x, 1.6, 0.7, 0.6, {"sprossen": [0, 1], "rahmen": WEISS, "einfass": WEISS, "licht": 0.7}))
		n.wand(n.BRETTER, t, bb, linie if k % 2 == 0 else _flach(linie.call(w / 2.0)), l, holz, 0.12, false, 0.0, k % 2 == 0)
		if k == 0 or k == 3:
			n.kiste(n.STEIN, t * Vector3(0, 0.15, 0.03), Vector3(bb + 0.12, 0.3, 0.08), "a39c90", t.basis)
		elif k == 1:                                           # Sockel rechts, neben der Tür unterbrochen
			var a := -d * 0.2 - 0.6
			n.kiste(n.STEIN, t * Vector3((-d / 2.0 + a) / 2, 0.15, 0.03), Vector3(a + d / 2.0, 0.3, 0.08), "a39c90", t.basis)
			n.kiste(n.STEIN, t * Vector3((a + 1.2 + d / 2.0) / 2, 0.15, 0.03), Vector3(d / 2.0 - a - 1.2, 0.3, 0.08), "a39c90", t.basis)
	ecken(n, w, d, 0.0, linie.call(w / 2.0), 0.18, holz.lightened(0.16))
	var h := seite(2, w, d)                                    # hinten zum Wasser: das grosse Tor
	brettertor(n, h, 0, 0.0, w * 0.7, 2.6, blau, {"fluegel": 2, "kreuz": "X", "leiste": WEISS, "rahmen": WEISS})
	var v := seite(0, w, d)
	if stufe > 0:                                              # gekreuzte Ruder und Rettungsring
		for s in [-1.0, 1.0]:
			latte(n, n.BALKEN, v, Vector2(-s * 0.95, 2.55), Vector2(s * 0.75, 3.05), 0.06 + 0.02 * s, 0.045, 0.035, "c9a06a")
			latte(n, n.GLATT, v, Vector2(s * 0.70, 3.035), Vector2(s * 1.10, 3.155), 0.06 + 0.02 * s, 0.14, 0.02, "c8402c")
		var r := seite(1, w, d)
		for i in range(16):
			var a := TAU * i / 16.0
			n.kiste(n.GLATT, r * Vector3(-0.1 + 0.27 * cos(a), 1.75 + 0.27 * sin(a), 0.06), Vector3(0.125, 0.11, 0.09), "d8482c" if i % 4 < 2 else "f4f0e8", r.basis * Basis(Vector3.BACK, a + PI / 2.0))
	lampe(n, seite(1, w, d), -d * 0.2, 2.45, 0.36)
	deckdach(n, Transform3D(), tr, d + 0.8, 3.2, 1.8, "7d6f60", {"platten": false, "holz": holz.darkened(0.12), "schnee": schnee})
	return n


static func _tuer(n, t: Transform3D, x: float, y: float, b: float, h: float, col, q: Dictionary) -> Array:
	"""Haustür; mit «ohne_tuer» nur Rahmen und dunkles Loch"""
	if not bool(q.get("ohne_tuer", false)):
		return n.tuer(t, x, y, b, h, col, {"tief": 0.10})
	return tuerloch(n, t, x, y, b, h, col, 0.12)


static func tuerloch(n, t: Transform3D, x: float, y: float, b: float, h: float, col, aussen := 0.12) -> Array:
	var dk := Netz.f(NACHTS)
	var zz := -0.12 if n.stufe > 0 else 0.005
	n.viereck(n.GLATT, [t * Vector3(x - b / 2, y, zz), t * Vector3(x + b / 2, y, zz), t * Vector3(x + b / 2, y + h, zz), t * Vector3(x - b / 2, y + h, zz)], t.basis.z.normalized(), [Vector2(), Vector2(), Vector2(), Vector2()], [dk, dk, dk, dk], 0.5)
	for e in [[0, h + 0.02 + aussen / 2, b + 0.04 + 2 * aussen, aussen], [-b / 2 - 0.02 - aussen / 2, h / 2 + 0.01, aussen, h + 0.02], [b / 2 + 0.02 + aussen / 2, h / 2 + 0.01, aussen, h + 0.02]]:
		n.kiste(n.BALKEN, t * Vector3(x + e[0], y + e[1], 0.02), Vector3(e[2], e[3], 0.09), Netz.f(col).lightened(0.12), t.basis)
	return [x - b / 2, y, x + b / 2, y + h]


static func plumpsklo(q: Dictionary, stufe: int):
	var saat := float(q.get("saat", 0.0))
	var schnee := float(q.get("schnee", 0.0))
	var n = Netz.new(stufe, saat)
	var holz := Netz.f(["7a5a3a", "856040", "6f5a44"][int(saat * 9.99) % 3]).lightened(0.08)
	var dach := func(z: float) -> float: return 2.24 + z * tan(deg_to_rad(10.0))      # vorn höher
	for k in range(4):
		var t := seite(k, 1.3, 1.3)
		var ob := _flach(dach.call(0.65 if k == 0 else -0.65))
		if k == 1:
			ob = func(x: float) -> float: return dach.call(-x)
		elif k == 3:
			ob = func(x: float) -> float: return dach.call(x)
		n.wand(n.BRETTER, t, 1.3, ob, [], holz, 0.0, true)
		if stufe > 0 and k % 2 == 1:                           # Lüftungsschlitz mit Brettchen
			n.kiste(n.GLATT, t * Vector3(0, 1.88, 0.005), Vector3(0.5, 0.18, 0.02), NACHTS, t.basis)
			for i in range(3):
				n.kiste(n.BALKEN, t * Vector3(0, 1.82 + i * 0.06, 0.02), Vector3(0.56, 0.035, 0.03), holz.lightened(0.1), t.basis * Basis(Vector3.RIGHT, 0.5))
	for x in [-1.0, 1.0]:
		for z in [-1.0, 1.0]:
			var yh: float = dach.call(z * 0.65)
			n.kiste(n.BALKEN, Vector3(x * 0.635, yh / 2.0, z * 0.635), Vector3(0.09, yh, 0.09), holz.lightened(0.12))
	var v := seite(0, 1.3, 1.3)
	brettertor(n, v, 0, 0.03, 0.8, 1.9, holz.darkened(0.12), {"kreuz": "Z", "rahmen": holz.lightened(0.12) if stufe > 0 else null, "leiste": holz.lightened(0.08)})
	# das Herz in der Tür
	var zf := 0.105 if stufe > 0 else 0.065
	var hz := Netz.f(NACHTS)
	var p := []
	var za := 24 if stufe > 1 else 12
	for i in range(za):
		var a := TAU * i / za
		p.append(v * Vector3(0.0075 * 16.0 * pow(sin(a), 3), 1.62 + 0.0075 * (13.0 * cos(a) - 5.0 * cos(2 * a) - 2.0 * cos(3 * a) - cos(4 * a)), zf))
	for i in range(za):
		n.dreieck(n.GLATT, [v * Vector3(0, 1.62, zf), p[i], p[(i + 1) % za]], [Vector3.BACK, Vector3.BACK, Vector3.BACK], [Vector2(), Vector2(), Vector2()], [hz, hz, hz], 0.5)
	# Pultdach mit Schindeln, vorn höher
	var b := Basis(Vector3.RIGHT, -deg_to_rad(10.0))
	var m := Vector3(0, 2.34, 0)
	n.kiste(n.BRETTER, m - b.y * 0.04, Vector3(1.6, 0.08, 1.7), holz.darkened(0.1), b, ["y+"])
	deckung(n, false, m, -b.z, b.x, b.y, 1.7, 1.6, "7a6a58", schnee > 0.05)
	if stufe > 0:
		for s in [-1.0, 1.0]:
			n.kiste(n.BALKEN, m + b * Vector3(0, -0.02, s * 0.85), Vector3(1.64, 0.12, 0.03), holz.lightened(0.06), b)
			n.kiste(n.BALKEN, m + b * Vector3(s * 0.80, -0.02, 0), Vector3(0.03, 0.12, 1.7), holz.lightened(0.06), b)
		n.kiste(n.STEIN, Vector3(0, 0.03, 0.80), Vector3(0.95, 0.07, 0.3), "a39c90")
		n.stange(n.BLECH, Vector3(0.45, 1.7, -0.69), Vector3(0.45, 2.75, -0.69), 0.045, "6f6a64")       # Entlüftung
		n.stange(n.BLECH, Vector3(0.45, 2.78, -0.69), Vector3(0.45, 2.85, -0.69), 0.085, "6f6a64", 0, 0.01)
	if schnee > 0.0:
		n.kiste(n.SCHNEE, m + b.y * (schnee * 0.5 + 0.02), Vector3(1.66, schnee, 1.76), SCHNEE, b)
	return n


static func schuppen(q: Dictionary, stufe: int):
	var w := float(q.get("w", 2.5))
	var d := float(q.get("d", 2.0))
	var saat := float(q.get("saat", 0.0))
	var schnee := float(q.get("schnee", 0.0))
	var n = Netz.new(stufe, saat)
	var c := _farbe(q, ["6d8a5a", "8a5a42", "6a8296", "8a7a5e"])
	var weiss := Netz.f(WEISS)
	var tr := w + 0.4                                          # Traufe 2.1 m, First 2.8 m, First längs z
	var linie := _dachlinie(2.1, 0.7, tr, 0.0, 0.10)
	for k in range(4):
		var t := seite(k, w, d)
		var bb := w if k % 2 == 0 else d
		var l := []
		if k == 1:
			l.append(n.fenster(t, 0, 1.1, 0.7, 0.6, {"sprossen": [1, 1], "rahmen": weiss, "einfass": weiss, "licht": 0.5, "tief": 0.08, "blumen": schnee <= 0.0}))
		n.wand(n.BRETTER, t, bb, linie if k % 2 == 0 else _flach(linie.call(w / 2.0)), l, c, 0.08, true, 0.0, k % 2 == 0)
		n.kiste(n.STEIN, t * Vector3(0, 0.05, 0.02), Vector3(bb + 0.08, 0.10, 0.06), "a39c90", t.basis)
	ecken(n, w, d, 0.05, linie.call(w / 2.0), 0.10, weiss)
	var v := seite(0, w, d)
	brettertor(n, v, 0, 0.02, 0.8, 1.8, c.darkened(0.18), {"kreuz": "Z", "leiste": weiss if stufe > 0 else c, "rahmen": weiss})
	if stufe > 0:                                              # Spaten und Rechen an der linken Wand
		var l3 := seite(3, w, d)
		n.kiste(n.BALKEN, l3 * Vector3(0, 1.62, 0.02), Vector3(1.0, 0.07, 0.03), weiss, l3.basis)
		for x in [-0.28, 0.28]:
			n.stange(n.BALKEN, l3 * Vector3(x, 0.55, 0.055), l3 * Vector3(x, 1.75, 0.055), 0.016, "c49a64", 6)
		n.kiste(n.BLECH, l3 * Vector3(-0.28, 0.42, 0.055), Vector3(0.19, 0.28, 0.015), "7f8488", l3.basis)
		n.stange(n.BALKEN, l3 * Vector3(-0.34, 1.76, 0.055), l3 * Vector3(-0.22, 1.76, 0.055), 0.016, "c49a64", 6)
		n.kiste(n.BLECH, l3 * Vector3(0.28, 0.54, 0.055), Vector3(0.36, 0.03, 0.03), "7f8488", l3.basis)
		for i in range(7):
			n.kiste(n.BLECH, l3 * Vector3(0.12 + i * 0.053, 0.49, 0.055), Vector3(0.012, 0.09, 0.012), "7f8488", l3.basis)
	deckdach(n, Transform3D(), tr, d + 0.4, 2.1, 0.7, "6f5a4a", {"platten": false, "holz": weiss, "schnee": schnee, "sparren": false, "dick": 0.10})
	return n


static func huette(q: Dictionary, stufe: int):
	"""die kleine Holzhütte aus scenes.gd (hut): die Tür (x 0.5 bis 1.3, z 1.62) bewegt der Simulator, hier nur Rahmen und Loch"""
	var w := 4.0
	var d := 3.2
	var saat := float(q.get("saat", 0.0))
	var schnee := float(q.get("schnee", 0.0))
	var n = Netz.new(stufe, saat)
	var c := Netz.f(q.get("col", Color(0.45, 0.3, 0.18)))
	var hell := c.lightened(0.22)
	var linie := _dachlinie(2.4, 1.3, 4.6, 0.0, 0.12)
	for k in range(4):
		var t := seite(k, w, d)
		var bb := w if k % 2 == 0 else d
		var l := []
		if k == 0:
			if n.stufe == 0 and bool(q.get("ohne_scheibe", false)):      # die Scheibe des Türsensors steht hier (haeuser_einbau.huette)
				l.append([-1.55, 1.2, -0.65, 1.8])
			else:
				l.append(n.fenster(t, -1.1, 1.2, 0.9, 0.6, {"sprossen": [0, 1], "rahmen": WEISS, "einfass": hell, "licht": 1.0, "blumen": schnee <= 0.0, "tief": 0.10}))
			l.append(tuerloch(n, t, 0.9, 0.0, 0.8, 1.9, hell, 0.11))
		elif k == 1:
			l.append(n.fenster(t, 0, 1.2, 0.8, 0.65, {"sprossen": [0, 1], "rahmen": WEISS, "einfass": hell, "licht": 0.8, "tief": 0.10}))
		n.wand(n.BRETTER, t, bb, linie if k % 2 == 0 else _flach(linie.call(w / 2.0)), l, c, 0.12, false, 0.0, k % 2 == 0)
	for k in [1, 2, 3]:
		var t := seite(k, w, d)
		n.kiste(n.STEIN, t * Vector3(0, 0.09, 0.03), Vector3((w if k == 2 else d) + 0.1, 0.18, 0.08), "a39c90", t.basis)
	n.kiste(n.STEIN, Vector3(-0.81, 0.09, d / 2.0 + 0.03), Vector3(2.38, 0.18, 0.08), "a39c90")
	n.kiste(n.STEIN, Vector3(1.75, 0.09, d / 2.0 + 0.03), Vector3(0.58, 0.18, 0.08), "a39c90")
	ecken(n, w, d, 0.0, linie.call(w / 2.0), 0.15, hell)
	scheite(n, seite(3, w, d) * Transform3D(Basis(), Vector3(0.35, 0.02, 0.05)), 1.9, 1.05, 0.38)
	if stufe > 0:
		var l3 := seite(3, w, d)
		for x in [-0.66, 1.36]:                                # Stützen der Holzbeige
			n.kiste(n.BALKEN, l3 * Vector3(x, 0.6, 0.24), Vector3(0.07, 1.2, 0.34), hell, l3.basis)
	deckdach(n, Transform3D(), 4.6, 3.6, 2.4, 1.3, c.darkened(0.12).lerp(Color.html("#7a6a5a"), 0.5), {"platten": false, "holz": c.darkened(0.1), "schnee": schnee, "dick": 0.12})
	n.kamin(Transform3D(), Vector3(1.2, 2.75, -0.6), Vector3(0.4, 0.73, 0.4), "9a948a", schnee * 0.6)
	return n


# ---- Seilbahn ---------------------------------------------------------------------------------------------------------
static func seilbahn(q: Dictionary, stufe: int):
	var w := float(q.get("w", 10.0))
	var d := float(q.get("d", 8.0))
	var up := float(q.get("up", 40.0))
	var rise := float(q.get("rise", 18.0))
	var schnee := float(q.get("schnee", 0.0))
	var n = Netz.new(stufe, float(q.get("saat", 0.0)))
	var holz := Netz.f("a87c50")
	var beton := "a5a39d"
	var stahl := "50565a"
	# Podest 1 m hoch, vorn eine Treppe im Grundriss eingelassen
	var tx := 1.6
	var tb := 2.0
	var tt := 1.5
	var z1 := d / 2.0
	n.kiste(n.STEIN, Vector3(0, 0.48, -tt / 2.0), Vector3(w, 0.96, d - tt), "a39c90")
	n.kiste(n.STEIN, Vector3((-w / 2.0 + tx - tb / 2) / 2, 0.48, z1 - tt / 2.0), Vector3(tx - tb / 2 + w / 2.0, 0.96, tt), "a39c90")
	n.kiste(n.STEIN, Vector3((w / 2.0 + tx + tb / 2) / 2, 0.48, z1 - tt / 2.0), Vector3(w / 2.0 - tx - tb / 2, 0.96, tt), "a39c90")
	n.kiste(n.FLIESEN, Vector3(0, 0.98, -tt / 2.0), Vector3(w, 0.05, d - tt), beton)
	n.kiste(n.FLIESEN, Vector3((-w / 2.0 + tx - tb / 2) / 2, 0.98, z1 - tt / 2.0), Vector3(tx - tb / 2 + w / 2.0, 0.05, tt), beton)
	n.kiste(n.FLIESEN, Vector3((w / 2.0 + tx + tb / 2) / 2, 0.98, z1 - tt / 2.0), Vector3(w / 2.0 - tx - tb / 2, 0.05, tt), beton)
	for i in range(5):
		var hh := (i + 1) / 6.0
		n.kiste(n.FLIESEN, Vector3(tx, hh / 2.0, z1 - tt * (i + 0.5) / 5.0), Vector3(tb, hh, tt / 5.0 + 0.01), "b4b1a9")
	n.kiste(n.GLATT, Vector3(2.2, 1.008, -z1 + 0.55), Vector3(2.6, 0.006, 0.12), "e0b030")               # Sicherheitslinie
	# Stützen und Dach
	for x in [-w / 2.0 + 0.3, w / 2.0 - 0.3]:
		for z in [-z1 + 0.3, z1 - 0.3]:
			n.kiste(n.STEIN, Vector3(x, 1.45, z), Vector3(0.5, 0.95, 0.5), "a39c90")
			n.kiste(n.BALKEN, Vector3(x, 4.2, z), Vector3(0.34, 4.8, 0.34), holz)
			if stufe > 0:
				for s in [[signf(-x), 0.0], [0.0, signf(-z)]]:
					var a := Vector3(x, 5.5, z)
					var b := a + Vector3(s[0], 1.05, s[1])
					n.stange(n.BALKEN, a, b, 0.09, holz.darkened(0.08), 4)
	for z in [-z1 + 0.3, z1 - 0.3]:
		n.kiste(n.BALKEN, Vector3(0, 6.48, z), Vector3(w - 0.1, 0.26, 0.24), holz.darkened(0.06))
	if stufe > 0:
		for i in range(7):
			n.kiste(n.BALKEN, Vector3(-w / 2.0 + 0.3 + (w - 0.6) * i / 6.0, 6.52, 0), Vector3(0.14, 0.18, d - 0.3), holz.darkened(0.06))
	n.kiste(n.BRETTER, Vector3(0, 6.64, 0), Vector3(w - 0.04, 0.08, d - 0.04), holz.lightened(0.06))
	for k in range(4):
		var t := seite(k, w, d)
		var bb := w if k % 2 == 0 else d
		n.kiste(n.BALKEN, t * Vector3(0, 6.80, -0.02), Vector3(bb + 0.03, 0.34, 0.05), "a03225", t.basis)
		n.kiste(n.BLECH, t * Vector3(0, 6.985, -0.06), Vector3(bb + 0.06, 0.03, 0.18), "3a3d40", t.basis)
	n.kiste(n.KIES, Vector3(0, 6.90, 0), Vector3(w - 0.1, 0.10, d - 0.1), "a7a39a")
	if schnee > 0.0:
		n.kiste(n.SCHNEE, Vector3(0, 6.95 + schnee / 2.0, 0), Vector3(w - 0.02, schnee, d - 0.02), SCHNEE)
	# Schildtafel vorn (Text kommt aus dem Simulator, z = d / 2 + 0.05)
	n.kiste(n.GLATT, Vector3(0, 6.28, z1 - 0.02), Vector3(5.2, 0.78, 0.09), "1f4f78")
	if stufe > 0:
		for e in [[0, 0.38, 5.3, 0.05], [0, -0.38, 5.3, 0.05], [-2.62, 0, 0.05, 0.8], [2.62, 0, 0.05, 0.8]]:
			n.kiste(n.BLECH, Vector3(e[0], 6.28 + e[1], z1 - 0.01), Vector3(e[2], e[3], 0.12), "c9ccce")
	# Seiten: Holzbrüstung und Glas
	for k in [1, 3]:
		var t := seite(k, w - 0.35, d)
		n.kiste(n.BRETTER, t * Vector3(0, 1.55, 0), Vector3(d - 1.0, 1.10, 0.08), holz, t.basis)
		n.kiste(n.BALKEN, t * Vector3(0, 2.13, 0), Vector3(d - 1.0, 0.08, 0.16), holz.lightened(0.1), t.basis)
		if stufe > 0:
			for i in range(5):
				n.kiste(n.BLECH, t * Vector3(-d / 2.0 + 0.5 + (d - 1.0) * i / 4.0, 3.3, 0), Vector3(0.06, 2.3, 0.06), stahl, t.basis)
			n.kiste(n.BLECH, t * Vector3(0, 4.45, 0), Vector3(d - 1.0, 0.06, 0.06), stahl, t.basis)
			var g := d / 2.0 - 0.5
			n.scheibe(t * Vector3(-g, 2.17, 0), t * Vector3(g, 2.17, 0), t * Vector3(g, 4.42, 0), t * Vector3(-g, 4.42, 0))
	# Geländer vorn und hinten
	for r in [[-w / 2.0 + 0.55, tx - tb / 2 - 0.05, z1 - 0.12], [tx + tb / 2 + 0.05, w / 2.0 - 0.55, z1 - 0.12], [-w / 2.0 + 0.55, 0.85, -z1 + 0.12]]:
		_gelaender(n, Vector3(r[0], 1.0, r[2]), Vector3(r[1], 1.0, r[2]), stahl)
	if stufe > 0:
		for s in [-1.0, 1.0]:
			n.stange(n.BLECH, Vector3(tx + s * (tb / 2 + 0.05), 2.0, z1 - tt), Vector3(tx + s * (tb / 2 + 0.05), 1.95, z1 - 0.12), 0.025, stahl)
	# Kommandoraum rechts hinten: hier brennt Licht
	var kx := w / 2.0 - 0.98
	var kz := 0.0
	n.kiste(n.BRETTER, Vector3(kx, 1.55, kz), Vector3(1.5, 1.1, 2.4), holz.darkened(0.12))
	n.kiste(n.BRETTER, Vector3(kx, 3.35, kz), Vector3(1.5, 0.30, 2.4), holz.darkened(0.12))
	n.kiste(n.BLECH, Vector3(kx, 3.53, kz), Vector3(1.7, 0.07, 2.6), "3a3d40")
	for k in [0, 2]:
		var kt := seite(k, 1.5, 2.4)
		kt.origin += Vector3(kx, 0, kz)
		scheibe(n, kt, 0, 2.1, 1.5, 1.1, -0.03, 1.0)
	var sl := Transform3D(seite(3, 1.5, 2.4).basis, seite(3, 1.5, 2.4).origin + Vector3(kx, 0, kz))
	scheibe(n, sl, 0, 2.1, 2.4, 1.1, -0.03, 1.0)
	if stufe > 0:
		for x in [-0.72, 0.72]:
			for z in [-1.17, 0.0, 1.17]:
				n.kiste(n.BALKEN, Vector3(kx + x, 2.65, kz + z), Vector3(0.08, 1.1, 0.08), holz)
	# Antrieb und Umlenkrad
	n.kiste(n.BLECH, Vector3(0, 4.9, 0), Vector3(1.4, 0.8, 1.4), "5f6a70")
	n.kiste(n.BLECH, Vector3(0, 5.35, 0), Vector3(0.9, 0.2, 0.9), "44494c")
	n.stange(n.BLECH, Vector3(0, 5.3, 0), Vector3(0, 6.6, 0), 0.16, "44494c", 0)
	for s in [-1.0, 1.0]:                                      # Aufhängung am Dach
		for z in [-0.6, 0.6]:
			if stufe > 0:
				n.stange(n.BLECH, Vector3(s * 0.62, 4.6, z), Vector3(s * 0.62, 5.46, z), 0.05, stahl, 6)
	_rad(n, Vector3(0, 5.6, 0), 2.2)
	for s in [-1.0, 1.0]:                                      # Seile den Hang hinauf
		n.stange(n.GLATT, Vector3(s * 2.2, 5.6, 0), Vector3(s * 2.2, 5.6 + rise, -up), 0.028, "1a1a1a", 4 if stufe < 2 else 6)
	# Kabinen: eine steht im Podest, eine fährt
	_gondel(n, Vector3(-w * 0.3, 2.3, d * 0.25), Vector3(1.8, 2.6, 2.4), 0.0)
	_gondel(n, Vector3(2.2, 3.3, -6.0), Vector3(1.8, 1.8, 2.2), 5.6 + rise * 6.0 / up)
	# Stütze unterwegs
	var my := 5.6 + rise * 0.5
	var mz := -up * 0.5
	n.stange(n.BLECH, Vector3(0, 0, mz), Vector3(0, my, mz), 0.25, "8a9094", 0, 0.19)
	n.kiste(n.STEIN, Vector3(0, 0.15, mz), Vector3(0.9, 0.7, 0.9), beton)
	n.kiste(n.BLECH, Vector3(0, my + 0.22, mz), Vector3(5.0, 0.26, 0.28), "8a9094")
	for s in [-1.0, 1.0]:
		n.kiste(n.BLECH, Vector3(s * 2.2, my - 0.03 + 0.06, mz), Vector3(0.10, 0.16, 1.7), stahl, Basis(Vector3.RIGHT, atan2(rise, up)))
		if stufe > 0:
			for i in range(4):
				var zz := -0.6 + 0.4 * i
				var o := Vector3(s * 2.2, my - 0.13 - zz * rise / up, mz + zz)
				n.stange(n.BLECH, o - Vector3(0.05, 0, 0), o + Vector3(0.05, 0, 0), 0.11, "2e3234", 10)
	if stufe > 1:
		for i in range(int(my / 0.4) - 2):
			n.kiste(n.BLECH, Vector3(0, 0.9 + i * 0.4, mz + 0.36), Vector3(0.36, 0.03, 0.03), stahl)
		for s in [-0.18, 0.18]:
			n.stange(n.BLECH, Vector3(s, 0.6, mz + 0.36), Vector3(s, my, mz + 0.36), 0.018, stahl, 5)
	return n


static func _gelaender(n, a: Vector3, b: Vector3, col) -> void:
	var L := a.distance_to(b)
	n.stange(n.BLECH, a + Vector3(0, 1.0, 0), b + Vector3(0, 1.0, 0), 0.028, col)
	if n.stufe == 0:
		return
	for h in [0.12, 0.42, 0.71]:
		n.stange(n.BLECH, a + Vector3(0, h, 0), b + Vector3(0, h, 0), 0.012, col, 5)
	var za := maxi(1, int(L / 1.2))
	for i in range(za + 1):
		var p := a.lerp(b, float(i) / za)
		n.stange(n.BLECH, p, p + Vector3(0, 1.0, 0), 0.024, col)


static func _rad(n, o: Vector3, r: float) -> void:
	"""das Umlenkrad, liegend, mit Rille und Speichen"""
	var za: int = [12, 20, 36][n.stufe]
	for i in range(za):
		var a := TAU * (i + 0.5) / za
		var b := Basis(Vector3.UP, -a)
		var lg := TAU * r / za + 0.02
		n.kiste(n.BLECH, o + Vector3(cos(a), 0, sin(a)) * (r - 0.12), Vector3(0.16, 0.12, lg), "c8b030", b)
		if n.stufe > 0:
			for s in [-0.09, 0.09]:
				n.kiste(n.BLECH, o + Vector3(cos(a) * (r - 0.05), s, sin(a) * (r - 0.05)), Vector3(0.18, 0.05, lg), "3a3d40", b)
	for i in range(6):
		var a := TAU * i / 6.0
		n.kiste(n.BLECH, o + Vector3(cos(a), 0, sin(a)) * r * 0.5, Vector3(r - 0.3, 0.16, 0.12), "c8b030", Basis(Vector3.UP, -a))
	n.stange(n.BLECH, o - Vector3(0, 0.18, 0), o + Vector3(0, 0.18, 0), 0.34, "3a3d40", 0)


static func _gondel(n, o: Vector3, g: Vector3, seil: float) -> void:
	"""eine rote Kabine, o = Mitte; seil = Höhe des Seils darüber (0 = sie steht)"""
	var rot := "c43c2c"
	var u := g.y * 0.44
	var y0 := o.y - g.y / 2.0
	n.kiste(n.GLATT, Vector3(o.x, y0 + u / 2.0, o.z), Vector3(g.x, u, g.z), rot)
	n.kiste(n.GLATT, Vector3(o.x, y0 + g.y - 0.10, o.z), Vector3(g.x, 0.20, g.z), "f0ede6")
	n.kiste(n.GLATT, Vector3(o.x, y0 + g.y + 0.03, o.z), Vector3(g.x - 0.25, 0.08, g.z - 0.25), "d8d5ce")
	var fh := g.y - u - 0.2
	for k in range(4):
		var t := seite(k, g.x, g.z)
		t.origin += Vector3(o.x, 0, o.z)
		var bb := g.x if k % 2 == 0 else g.z
		scheibe(n, t, 0, y0 + u, bb, fh, -0.03, 1.0 if k % 2 == 1 else 0.9)
		if n.stufe > 0:
			for x in [-bb / 2 + 0.05, 0.0, bb / 2 - 0.05]:
				n.kiste(n.GLATT, t * Vector3(x, y0 + u + fh / 2, -0.015), Vector3(0.10 if x != 0.0 else 0.05, fh + 0.02, 0.05), rot if x != 0.0 else "3a3d40", t.basis)
			n.kiste(n.GLATT, t * Vector3(0, y0 + u * 0.72, 0.005), Vector3(bb + 0.01, 0.14, 0.02), "f0ede6", t.basis)
			n.kiste(n.GLATT, t * Vector3(0, y0 + 0.08, 0.02), Vector3(bb + 0.08, 0.14, 0.06), "2e3234", t.basis)
	if n.stufe > 0:                                            # Türe zum Perron, Skihalter
		for s in [-1.0, 1.0]:
			for z in [-0.42, 0.0, 0.42]:
				n.kiste(n.GLATT, Vector3(o.x + s * (g.x / 2 + 0.012), y0 + u / 2, o.z + z), Vector3(0.01, u - 0.18, 0.02), "7a2218")
	if seil > 0.0:                                             # Gehänge bis zum Seil
		var oben := o.y + g.y / 2.0
		n.kiste(n.BLECH, Vector3(o.x, (oben + seil) / 2, o.z), Vector3(0.10, seil - oben, 0.12), "6a6f72")
		n.kiste(n.BLECH, Vector3(o.x, seil + 0.03, o.z), Vector3(0.16, 0.20, 0.7), "3a3d40")
		if n.stufe > 0:
			for s in [-1.0, 1.0]:
				n.stange(n.BLECH, Vector3(o.x, oben + 0.75, o.z), Vector3(o.x, oben + 0.05, o.z + s * 0.75), 0.035, "6a6f72")


# ---- Kirche und Kapelle -----------------------------------------------------------------------------------------------
static func kirche(q: Dictionary, stufe: int):
	var L := float(q.get("len", 20.0))
	var w := float(q.get("w", 10.0))
	var saat := float(q.get("saat", 0.0))
	var schnee := float(q.get("schnee", 0.0))
	var n = Netz.new(stufe, saat)
	var putz := Netz.f(["ece6da", "eee2c8", "e9e4e0"][int(saat * 9.99) % 3])
	var stein := Netz.f("c3b8a4")
	var tr := w + 1.0                                          # Traufe 9 m, First 14 m
	var linie := _dachlinie(9.0, 5.0, tr)
	for k in range(4):
		var t := seite(k, w, L)
		var bb := w if k % 2 == 0 else L
		var l := []
		if k % 2 == 1:
			for i in range(4):
				l.append_array(bogen(n, t, -L / 2.0 + L * (i + 0.5) / 4.0, 3.2, 1.2, 3.2, {"wand": [n.PUTZ, putz], "einfass": stein, "licht": 0.85}))
		elif k == 2:
			for x in [-w * 0.22, w * 0.22]:
				l.append_array(bogen(n, t, x, 3.2, 1.2, 3.2, {"wand": [n.PUTZ, putz], "einfass": stein, "licht": 0.85}))
			rundfenster(n, t, 0, 8.6, 0.85, stein)
		n.wand(n.PUTZ, t, bb, linie if k % 2 == 0 else _flach(linie.call(w / 2.0)), l, putz, 0.22, false, 0.0, k % 2 == 0)
		n.kiste(n.STEIN, t * Vector3(0, 0.45, 0.03), Vector3(bb + 0.12, 0.9, 0.08), "a39c90", t.basis)
		if stufe > 0 and k % 2 == 1:                           # Gesims unter der Traufe
			n.kiste(n.PUTZ, t * Vector3(0, float(linie.call(w / 2.0)) - 0.35, 0.05), Vector3(bb + 0.1, 0.22, 0.12), stein.lightened(0.1), t.basis)
	n.satteldach(Transform3D(), tr, L + 0.8, 9.0, 5.0, "6d5046", {"holz": "7a5c44", "schnee": schnee, "sparren": false, "wandx": w / 2.0, "rohr": [[1.0, -L / 2.0 + 0.3], [-1.0, -L / 2.0 + 0.3]]})
	# Turm 5 x 5 x 22
	var tz := L / 2.0 + 2.0
	var tp := putz.darkened(0.03)
	for k in range(4):
		var t := seite(k, 5.0, 5.0)
		t.origin += Vector3(0, 0, tz)
		var l := []
		var ow := {"wand": [n.PUTZ, tp], "einfass": stein}
		if k == 0:
			l.append_array(bogen(n, t, 0, 0.0, 1.8, 3.2, ow.merged({"was": "tor", "col": "5a3a22", "kranz": 0.24, "tief": 0.3})))
			l.append_array(bogen(n, t, 0, 9.4, 0.8, 2.0, ow.merged({"licht": 0.8})))
			uhr(n, t, 18.5, 1.0)
			for x in [-0.55, 0.55]:
				l.append_array(bogen(n, t, x, 19.95, 0.75, 1.3, ow.merged({"was": "lamellen", "kranz": 0.12})))
		elif k == 2:
			l.append_array(bogen(n, t, 0, 17.6, 1.2, 2.0, ow.merged({"was": "lamellen"})))
		else:
			l.append_array(bogen(n, t, 0, 9.4, 0.8, 2.0, ow.merged({"licht": 0.8})))
			l.append_array(bogen(n, t, 0, 17.6, 1.2, 2.0, ow.merged({"was": "lamellen"})))
		n.wand(n.PUTZ, t, 5.0, _flach(22.0), l, tp, 0.22 if k != 0 else 0.3)
		if k != 0:
			n.kiste(n.STEIN, t * Vector3(0, 0.45, 0.03), Vector3(5.12, 0.9, 0.08), "a39c90", t.basis)
		else:
			for s in [-1.0, 1.0]:
				n.kiste(n.STEIN, t * Vector3(s * 1.85, 0.45, 0.03), Vector3(1.42, 0.9, 0.08), "a39c90")
		for y in [8.6, 16.6, 21.75]:                           # Gesimse
			n.kiste(n.PUTZ, t * Vector3(0, y, 0.05), Vector3(5.24, 0.22 if y < 20.0 else 0.5, 0.14), stein, t.basis)
	if stufe > 1:                                              # Eckquader
		for x in [-1.0, 1.0]:
			for z in [-1.0, 1.0]:
				for i in range(41):
					var a := 0.62 if i % 2 == 0 else 0.38
					var b := 0.38 if i % 2 == 0 else 0.62
					n.kiste(n.PUTZ, Vector3(x * (2.53 - a / 2), 1.15 + i * 0.5, tz + z * (2.53 - b / 2)), Vector3(a, 0.48, b), stein.darkened(0.12 * n.zahl()), Basis(), ["y-"])
	elif stufe == 1:
		for x in [-1.0, 1.0]:
			for z in [-1.0, 1.0]:
				n.kiste(n.PUTZ, Vector3(x * 2.28, 11.0, tz + z * 2.28), Vector3(0.5, 21.6, 0.5), stein)
	var ho := Vector3(0, 0, tz)
	helm(n, ho, [[21.98, 2.86, 0.0], [22.25, 2.76, 0.0], [23.6, 1.72, 0.55], [25.2, 1.30, 1.0], [31.0, 0.03, 1.0]], n.BLECH, "7fa892")
	n.kiste(n.BRETTER, Vector3(0, 21.98, tz), Vector3(5.7, 0.05, 5.7), "7a5c44")
	if schnee > 0.0:
		helm(n, ho + Vector3(0, schnee * 0.5, 0), [[22.0, 2.84, 0.0], [22.25, 2.76, 0.0], [23.0, 2.12, 0.3], [23.05, 1.9, 0.35]], n.SCHNEE, SCHNEE)
	n.kugel(n.BLECH, ho + Vector3(0, 31.0, 0), Vector3.ONE * 0.20, "c8a43a", 8, 5)
	kreuz(n, ho + Vector3(0, 31.1, 0), 1.1)
	return n


static func rundfenster(n, t: Transform3D, x: float, y: float, r: float, ein) -> void:
	"""ein rundes Fenster mit Steinkranz und Kreuzsprossen, auf der Wand"""
	var za: int = [8, 12, 24][n.stufe]
	var an := t.basis.z.normalized()
	var f := Color(0.25, 0.25, 1.0)
	var um := Vector2(0.5, 0.6)
	for i in range(za):
		var a0 := TAU * i / za
		var a1 := TAU * (i + 1) / za
		n.dreieck(n.FENSTER, [t * Vector3(x, y, 0.012), t * Vector3(x + r * cos(a0), y + r * sin(a0), 0.012), t * Vector3(x + r * cos(a1), y + r * sin(a1), 0.012)], [an, an, an], [um, um, um], [f, f, f], 0.3)
		if n.stufe > 0:
			var am := (a0 + a1) / 2
			n.kiste(n.PUTZ, t * Vector3(x + (r + 0.05) * cos(am), y + (r + 0.05) * sin(am), 0.04), Vector3(TAU * (r + 0.12) / za, 0.15, 0.10), ein, t.basis * Basis(Vector3.BACK, am + PI / 2))
	if n.stufe > 0:
		for i in range(4):
			var a := PI * i / 4.0
			latte(n, n.BLECH, t, Vector2(x - r * cos(a), y - r * sin(a)), Vector2(x + r * cos(a), y + r * sin(a)), 0.03, 0.035, 0.03, "4a4640")


static func kapelle(q: Dictionary, stufe: int):
	var w := float(q.get("w", 5.0))
	var L := float(q.get("len", 7.0))
	var saat := float(q.get("saat", 0.0))
	var schnee := float(q.get("schnee", 0.0))
	var n = Netz.new(stufe, saat)
	var putz := Netz.f("f2eee4")
	var stein := Netz.f("c3b8a4")
	var tr := w + 0.8                                          # Traufe 3.6 m, First 6 m
	var linie := _dachlinie(3.6, 2.4, tr)
	for k in range(4):
		var t := seite(k, w, L)
		var bb := w if k % 2 == 0 else L
		var l := []
		if k == 0:
			l.append_array(bogen(n, t, 0, 0.0, 1.4, 2.4, {"was": "tor", "wand": [n.PUTZ, putz], "einfass": stein, "col": "5a3820", "kranz": 0.18}))
			rundfenster(n, t, 0, 4.4, 0.5, stein)
		elif k % 2 == 1:
			for x in [-L * 0.2, L * 0.2]:
				l.append_array(bogen(n, t, x, 1.55, 0.6, 1.3, {"wand": [n.PUTZ, putz], "einfass": stein, "licht": 1.0, "sprossen": 3, "kranz": 0.12}))
		n.wand(n.PUTZ, t, bb, linie if k % 2 == 0 else _flach(linie.call(w / 2.0)), l, putz, 0.22, false, 0.0, k % 2 == 0)
		if k == 0:
			for s in [-1.0, 1.0]:
				var a := w / 2.0 - 0.88
				n.kiste(n.STEIN, t * Vector3(s * (0.88 + a / 2), 0.25, 0.03), Vector3(a + 0.06, 0.5, 0.08), "a39c90")
		else:
			n.kiste(n.STEIN, t * Vector3(0, 0.25, 0.03), Vector3(bb + 0.12, 0.5, 0.08), "a39c90", t.basis)
	deckdach(n, Transform3D(), tr, L + 0.6, 3.6, 2.4, "81756a", {"platten": false, "holz": "7a5c44", "schnee": schnee, "sparren": false})
	# Dachreiter mit Glocke
	var o := Vector3(0, 0, -L / 2.0 + 0.6)
	n.kiste(n.PUTZ, o + Vector3(0, 5.72, 0), Vector3(1.2, 0.74, 1.2), putz)
	if stufe > 0:
		for x in [-1.0, 1.0]:
			for z in [-1.0, 1.0]:
				n.kiste(n.PUTZ, o + Vector3(x * 0.50, 6.5, z * 0.50), Vector3(0.20, 0.86, 0.20), putz)
		n.kiste(n.PUTZ, o + Vector3(0, 6.10, 0), Vector3(1.28, 0.07, 1.28), stein)
		n.kiste(n.BALKEN, o + Vector3(0, 6.86, 0), Vector3(1.0, 0.09, 0.09), "5a3d28")
		n.stange(n.BLECH, o + Vector3(0, 6.30, 0), o + Vector3(0, 6.42, 0), 0.27, "b08a3c", 14, 0.20)
		n.stange(n.BLECH, o + Vector3(0, 6.42, 0), o + Vector3(0, 6.74, 0), 0.20, "b08a3c", 14, 0.10)
		n.stange(n.BLECH, o + Vector3(0, 6.22, 0), o + Vector3(0, 6.4, 0), 0.03, EISEN, 6)
		n.kiste(n.PUTZ, o + Vector3(0, 6.95, 0), Vector3(1.28, 0.12, 1.28), stein)
	else:
		n.kiste(n.PUTZ, o + Vector3(0, 6.52, 0), Vector3(1.2, 0.95, 1.2), putz.darkened(0.12))
	helm(n, o, [[6.98, 0.74, 0.0], [7.25, 0.62, 0.2], [7.7, 0.42, 1.0], [9.0, 0.02, 1.0]], n.BRETTER, "81756a")
	if schnee > 0.0:
		helm(n, o + Vector3(0, 0.04, 0), [[7.0, 0.76, 0.0], [7.27, 0.63, 0.2], [7.6, 0.47, 0.8]], n.SCHNEE, SCHNEE)
	n.kugel(n.BLECH, o + Vector3(0, 9.0, 0), Vector3.ONE * 0.07, "c8a43a", 8, 4)
	kreuz(n, o + Vector3(0, 8.95, 0), 0.9)
	return n


# ---- Alp --------------------------------------------------------------------------------------------------------------
static func alphuette(q: Dictionary, stufe: int):
	var w := float(q.get("w", 9.0))
	var d := float(q.get("d", 7.5))
	var warm := bool(q.get("warm", true))
	var saat := float(q.get("saat", 0.0))
	var schnee := float(q.get("schnee", 0.0))
	var n = Netz.new(stufe, saat)
	var holz := Netz.f(["5a3a22", "644226", "54402e"][int(saat * 9.99) % 3]).lightened(0.12)
	var hell := holz.lightened(0.14)
	var licht := 1.0 if warm else 0.0                          # Selbstversorger, niemand da: dunkel
	var bunt: String = ["b8241c", "b8241c", "2f6a44"][int(saat * 9.99) % 3]
	var tr := d + 1.0                                          # Traufe 4.7 m, First 6.3 m, First längs x
	var linie := _dachlinie(4.7, 1.6, tr)
	var tx := -w * 0.25
	for k in range(4):                                         # unten Bruchstein
		var t := seite(k, w, d)
		var l := []
		if k == 0:
			if bool(q.get("ohne_tuer", false)):
				l.append(tuerloch(n, t, tx, 0.0, 1.0, 2.0, "4a3220"))
			else:
				l.append([tx - 0.5, 0.0, tx + 0.5, 2.0])
				n.tuer(t, tx, 0.0, 1.0, 2.0, "4a3220", {"tief": 0.12})
				if not warm and stufe > 0:                     # das Türfensterchen bleibt dunkel
					n.kiste(n.BALKEN, t * Vector3(tx, 1.58, -0.035), Vector3(0.68, 0.58, 0.05), "4a3220")
			l.append(n.fenster(t, w * 0.15, 1.325, 0.5, 0.35, {"sprossen": [0, 1], "rahmen": hell, "sims": false, "licht": licht * 0.4, "tief": 0.2}))
		elif k == 2:
			l.append(n.fenster(t, 0, 1.325, 0.5, 0.35, {"sprossen": [0, 1], "rahmen": hell, "sims": false, "licht": 0.0, "tief": 0.2}))
		n.wand(n.STEIN, t, w if k % 2 == 0 else d, _flach(2.4), l, "a49c90", 0.2)
	n.kiste(n.BALKEN, Vector3(0, 2.44, 0), Vector3(w + 0.02, 0.16, d + 0.02), hell)
	for k in range(4):                                         # oben Holz
		var t := seite(k, w - 0.1, d - 0.1)
		var bb := (w if k % 2 == 0 else d) - 0.1
		var l := []
		for x in ([-w * 0.3, 0.05, w * 0.3] if k == 0 else ([0.0] if k != 2 else [-w * 0.25, w * 0.25])):
			l.append(n.fenster(t, x, 3.3, 0.55, 0.6, {"sprossen": [1, 1], "rahmen": WEISS, "licht": licht, "tief": 0.12, "blumen": k == 0 and warm and schnee <= 0.0}))
			_zackenladen(n, t, x, 3.29, 0.55, 0.62, bunt)
		n.wand(n.BRETTER, t, bb, linie if k % 2 == 1 else _flach(linie.call(d / 2.0)), l, holz, 0.12, false, 2.4, k % 2 == 1)
	if stufe > 0:                                              # Blockbau: überstehende Balkenköpfe an den Ecken
		var hoch: float = linie.call(d / 2.0) - 2.55
		var za := int(hoch / (0.19 if stufe > 1 else 0.40))
		for i in range(za):
			var y := 2.62 + hoch * i / za
			for x in [-1.0, 1.0]:
				for z in [-1.0, 1.0]:
					var laengs := i % 2 == 0
					var gr := Vector3(0.34, 0.15, 0.15) if laengs else Vector3(0.15, 0.15, 0.34)
					if stufe == 1:
						gr.y = 0.26
					n.kiste(n.BALKEN, Vector3(x * (w / 2.0 - (0.08 if laengs else 0.14)), y, z * (d / 2.0 - (0.14 if laengs else 0.08))), gr, hell.darkened(0.12 * n.zahl()))
	deckdach(n, QUER, tr, w + 1.2, 4.7, 1.6, "8f8b83", {"platten": true, "holz": holz.darkened(0.06), "schnee": schnee})
	n.kamin(Transform3D(), Vector3(w * 0.3, 5.7, 0), Vector3(0.7, 1.03, 0.7), "9a948a", schnee)
	var v := seite(0, w, d)
	n.kiste(n.BALKEN, v * Vector3(tx, 2.3, 0.055), Vector3(1.6, 0.3, 0.05), "e0d2b4")                    # Namenstafel, leer
	if stufe > 0:
		for y in [-0.16, 0.16]:
			n.kiste(n.BALKEN, v * Vector3(tx, 2.3 + y, 0.055), Vector3(1.68, 0.04, 0.08), hell)
		# Bank wie bisher
		var bx := w * 0.18
		var z0 := d / 2.0 + 0.6
		for i in range(3):
			n.kiste(n.BALKEN, Vector3(bx, 0.45, z0 - 0.15 + i * 0.15), Vector3(2.0, 0.06, 0.135), "a07040")
		for s in [-0.9, 0.9]:
			n.kiste(n.BALKEN, Vector3(bx + s, 0.21, z0), Vector3(0.09, 0.42, 0.38), "6a4a2e")
		n.kiste(n.BALKEN, Vector3(bx, 0.2, z0), Vector3(1.8, 0.09, 0.05), "6a4a2e")
	else:
		n.kiste(n.BALKEN, Vector3(w * 0.18, 0.25, d / 2.0 + 0.6), Vector3(2.0, 0.48, 0.42), "8a5a32")
	lampe(n, v, tx + 0.95, 2.05, 0.28)
	return n


static func _zackenladen(n, t: Transform3D, x: float, y: float, b: float, h: float, col) -> void:
	"""die rot-weissen Läden der Alphütten: geflammtes Muster, 0.3 m breit wie bisher"""
	for s in [-1.0, 1.0]:
		var mx: float = x + s * (b / 2.0 + 0.18)
		n.kiste(n.GLATT, t * Vector3(mx, y + h / 2, 0.025), Vector3(0.30, h, 0.035), col, t.basis)
		var c := Netz.f("f2ece0")
		var an := t.basis.z.normalized()
		var zz := 0.045
		for e in [[-1.0, 1.0], [1.0, -1.0]]:                   # zwei Dreiecke, Spitze in der Mitte
			n.dreieck(n.GLATT, [t * Vector3(mx - 0.15, y + h / 2 + e[0] * h / 2, zz), t * Vector3(mx + 0.15, y + h / 2 + e[0] * h / 2, zz), t * Vector3(mx, y + h / 2, zz)], [an, an, an], [Vector2(), Vector2(), Vector2()], [c, c, c], 0.5)
		if n.stufe > 0:
			for e in [[0, 0.02, 0.32, 0.04], [0, h - 0.02, 0.32, 0.04], [-0.145, h / 2, 0.03, h], [0.145, h / 2, 0.03, h]]:
				n.kiste(n.BALKEN, t * Vector3(mx + e[0], y + e[1], 0.04), Vector3(e[2], e[3], 0.04), Netz.f(col).darkened(0.1), t.basis)


static func steinhuette(q: Dictionary, stufe: int):
	var w := float(q.get("w", 4.0))
	var d := float(q.get("d", 3.5))
	var saat := float(q.get("saat", 0.0))
	var schnee := float(q.get("schnee", 0.0))
	var n = Netz.new(stufe, saat)
	var stein := Netz.f(["8e887c", "968c7c", "88867f"][int(saat * 9.99) % 3]).lightened(0.05)
	var holz := Netz.f("7a5c42")
	var tr := w + 0.6                                          # Traufe 2.2 m, First 3.2 m, First längs z
	var linie := _dachlinie(2.2, 1.0, tr)
	for k in range(4):
		var t := seite(k, w, d)
		var bb := w if k % 2 == 0 else d
		var l := []
		if k == 0:
			l.append([-0.4, 0.0, 0.4, 1.7])
			l.append(n.fenster(t, w * 0.24, 1.15, 0.6, 0.5, {"sprossen": [0, 1], "rahmen": holz, "sims": false, "licht": 0.5, "tief": 0.2}))
			var tt := vor(t, -0.14) if stufe > 0 else t
			brettertor(n, tt, 0, 0.02, 0.8, 1.68, "6a4a30", {"kreuz": "Z", "rahmen": null})
			if stufe > 0:
				for e in [[0.0, 1.78, 1.3], [w * 0.24, 1.72, 0.85]]:   # Sturzbalken
					n.kiste(n.BALKEN, t * Vector3(e[0], e[1], 0.0), Vector3(e[2] if e[0] == 0.0 else 0.74, 0.15, 0.10), holz)
				n.kiste(n.STEIN, t * Vector3(0, 0.03, 0.08), Vector3(1.0, 0.07, 0.44), "a8a197")
		elif k != 2:
			l.append(n.fenster(t, 0, 1.15, 0.45, 0.4, {"sprossen": [0, 1], "rahmen": holz, "sims": false, "licht": 0.3, "tief": 0.2}))
			if stufe > 0:
				n.kiste(n.BALKEN, t * Vector3(0, 1.61, 0), Vector3(0.7, 0.13, 0.08), holz, t.basis)
		n.wand(n.STEIN, t, bb, linie if k % 2 == 0 else _flach(linie.call(w / 2.0)), l, stein, 0.22, false, 0.0, k % 2 == 0)
	deckdach(n, Transform3D(), tr, d + 0.6, 2.2, 1.0, "85817a", {"platten": true, "holz": holz.darkened(0.1), "schnee": schnee, "dick": 0.14})
	return n


# Name: [Haus, q, Auge, Ziel, Bildwinkel, Zeit, Stufe, Lampen]   (werkzeuge/haeuser_bilder.gd --modul haeuser_berg)
const ANSICHTEN := {
	"scheune": ["barn", {"w": 16.0, "d": 11.0}, Vector3(13.0, 3.2, 20.0), Vector3(0, 4.2, 1.0), 45.0, "tag", 2],
	"scheune_winter": ["barn", {"schnee": 0.22}, Vector3(-12.0, 2.6, 18.0), Vector3(0, 4.4, 1.0), 45.0, "abend", 2, [[Vector3(-2.75, 3.4, 5.8), 6.0, 1.0], [Vector3(2.75, 3.4, 5.8), 6.0, 1.0]]],
	"scheune_fern": ["barn", {}, Vector3(12.0, 3.2, 19.0), Vector3(0, 4.2, 1.0), 45.0, "tag", 0],
	"scheune_hinten": ["barn", {"saat": 0.2}, Vector3(-13.0, 9.0, -17.0), Vector3(0, 4.2, 0), 45.0, "tag", 1],
	"stall": ["stable", {"w": 14.0}, Vector3(8.0, 2.2, 12.5), Vector3(0, 1.8, 1.0), 48.0, "tag", 2],
	"stall_winter": ["stable", {"schnee": 0.2}, Vector3(-9.0, 2.4, 12.5), Vector3(0, 1.8, 1.0), 48.0, "abend", 2, [[Vector3(1.6, 2.6, 3.6), 7.0, 1.0]]],
	"stall_fern": ["stable", {}, Vector3(9.0, 2.6, 13.5), Vector3(0, 1.8, 1.0), 48.0, "tag", 0],
	"stall_hinten": ["stable", {}, Vector3(12.0, 5.5, -9.0), Vector3(0, 1.8, 0), 48.0, "tag", 1],
	"boot": ["boathouse", {}, Vector3(8.5, 2.2, 10.5), Vector3(0.3, 2.1, 0.8), 42.0, "tag", 2],
	"boot_tor": ["boathouse", {}, Vector3(-6.0, 3.4, -11.0), Vector3(0, 2.1, -1.0), 45.0, "tag", 2],
	"boot_winter": ["boathouse", {"schnee": 0.2}, Vector3(9.5, 2.2, 8.5), Vector3(0.3, 2.1, 0.6), 45.0, "abend", 2, [[Vector3(3.5, 2.4, 1.6), 5.0, 1.0]]],
	"boot_fern": ["boathouse", {"saat": 0.1}, Vector3(8.5, 2.2, 10.5), Vector3(0.3, 2.1, 0.8), 42.0, "tag", 0],
	"klo": ["latrine", {}, Vector3(1.9, 1.7, 4.2), Vector3(0, 1.3, 0), 45.0, "tag", 2],
	"klo_winter": ["latrine", {"schnee": 0.15, "saat": 0.1}, Vector3(-2.2, 1.7, 4.0), Vector3(0, 1.3, 0), 45.0, "abend", 2, [[Vector3(0.9, 2.2, 1.9), 4.0, 0.8]]],
	"klo_fern": ["latrine", {}, Vector3(1.9, 1.7, 4.2), Vector3(0, 1.3, 0), 45.0, "tag", 0],
	"schuppen": ["shed", {"w": 3.0, "d": 2.5, "col": "6a8aa0"}, Vector3(4.2, 1.9, 5.0), Vector3(0, 1.3, 0), 44.0, "tag", 2],
	"schuppen_links": ["shed", {}, Vector3(-4.0, 2.4, 3.4), Vector3(0, 1.3, 0), 44.0, "tag", 2],
	"schuppen_winter": ["shed", {"saat": 0.1, "schnee": 0.16}, Vector3(3.6, 1.8, 4.2), Vector3(0, 1.3, 0), 44.0, "abend", 2, [[Vector3(0.9, 2.2, 1.9), 4.0, 0.8]]],
	"schuppen_fern": ["shed", {}, Vector3(3.6, 1.8, 4.2), Vector3(0, 1.3, 0), 44.0, "tag", 0],
	"bahn": ["cable_station", {}, Vector3(10.5, 4.2, 15.0), Vector3(0, 3.8, 0), 48.0, "tag", 2],
	"bahn_hinten": ["cable_station", {}, Vector3(15.0, 7.5, -17.0), Vector3(0, 5.4, -5.0), 58.0, "tag", 2],
	"bahn_winter": ["cable_station", {"schnee": 0.22}, Vector3(-9.0, 3.4, 13.5), Vector3(0, 3.8, 0), 50.0, "abend", 2, [[Vector3(0, 6.0, 0.0), 9.0, 1.2]]],
	"bahn_fern": ["cable_station", {}, Vector3(10.5, 4.2, 15.0), Vector3(0, 3.8, 0), 48.0, "tag", 0],
	"kirche": ["church", {}, Vector3(26.0, 4.0, 40.0), Vector3(0, 15.0, 4.0), 50.0, "tag", 2],
	"kirche_nah": ["church", {}, Vector3(7.0, 2.2, 26.0), Vector3(0, 7.0, 12.0), 62.0, "tag", 2],
	"kirche_turm": ["church", {}, Vector3(9.0, 21.0, 27.0), Vector3(0, 20.5, 12.0), 50.0, "tag", 2],
	"kirche_winter": ["church", {"schnee": 0.25, "len": 18.0, "w": 9.0}, Vector3(-26.0, 4.0, 38.0), Vector3(0, 15.0, 4.0), 50.0, "abend", 2, [[Vector3(0, 3.8, 15.0), 9.0, 1.0]]],
	"kirche_fern": ["church", {}, Vector3(26.0, 4.0, 40.0), Vector3(0, 15.0, 4.0), 50.0, "tag", 0],
	"kirche_hinten": ["church", {}, Vector3(-20.0, 14.0, -26.0), Vector3(0, 9.0, 0), 52.0, "tag", 1],
	"alp": ["alp_hut", {}, Vector3(7.5, 2.6, 13.0), Vector3(0, 3.0, 1.0), 45.0, "tag", 2],
	"alp_dach": ["alp_hut", {"saat": 0.2}, Vector3(-9.5, 9.0, 11.0), Vector3(0, 3.8, 0), 42.0, "tag", 2],
	"alp_winter": ["alp_hut", {"schnee": 0.25}, Vector3(-8.0, 2.4, 13.0), Vector3(0, 3.0, 1.0), 45.0, "abend", 2, [[Vector3(-2.25, 2.4, 4.25), 5.0, 1.0]]],
	"alp_leer": ["alp_hut", {"warm": false}, Vector3(7.5, 2.6, 13.0), Vector3(0, 3.0, 1.0), 45.0, "abend", 1, []],
	"alp_fern": ["alp_hut", {}, Vector3(7.5, 2.6, 13.0), Vector3(0, 3.0, 1.0), 45.0, "tag", 0],
	"kuhstall": ["cowshed", {}, Vector3(10.0, 3.6, 13.5), Vector3(0, 2.0, 1.0), 48.0, "tag", 2],
	"kuhstall_winter": ["cowshed", {"schnee": 0.25}, Vector3(-9.5, 2.6, 13.0), Vector3(0, 2.0, 1.0), 48.0, "abend", 2, [[Vector3(0, 2.6, 5.0), 7.0, 1.0]]],
	"kuhstall_fern": ["cowshed", {}, Vector3(10.0, 3.6, 13.5), Vector3(0, 2.0, 1.0), 48.0, "tag", 0],
	"kapelle": ["chapel", {}, Vector3(6.8, 2.4, 11.0), Vector3(0, 4.0, 0), 50.0, "tag", 2],
	"kapelle_hinten": ["chapel", {}, Vector3(6.0, 6.8, -8.5), Vector3(0, 5.4, -1.5), 52.0, "tag", 2],
	"kapelle_winter": ["chapel", {"schnee": 0.2}, Vector3(-6.8, 2.2, 10.5), Vector3(0, 4.0, 0), 50.0, "abend", 2, [[Vector3(0, 2.8, 5.0), 5.0, 0.8]]],
	"kapelle_fern": ["chapel", {}, Vector3(6.8, 2.4, 11.0), Vector3(0, 4.0, 0), 50.0, "tag", 0],
	"stein": ["stone_hut", {"w": 5.0, "d": 4.0}, Vector3(4.2, 2.6, 7.0), Vector3(0, 1.5, 0), 44.0, "tag", 2],
	"stein_winter": ["stone_hut", {"schnee": 0.2}, Vector3(-4.0, 1.9, 6.0), Vector3(0, 1.5, 0), 44.0, "abend", 2, [[Vector3(0.9, 2.0, 3.0), 4.0, 0.8]]],
	"stein_fern": ["stone_hut", {}, Vector3(4.2, 2.6, 6.0), Vector3(0, 1.5, 0), 44.0, "tag", 0],
	"huette": ["hut", {}, Vector3(3.8, 2.0, 6.4), Vector3(0, 1.7, 0), 46.0, "tag", 2],
	"huette_links": ["hut", {"col": Color(0.82, 0.78, 0.7)}, Vector3(-6.0, 3.0, 4.6), Vector3(0, 1.6, 0), 46.0, "tag", 2],
	"huette_winter": ["hut", {"schnee": 0.18}, Vector3(3.4, 1.8, 6.4), Vector3(0, 1.7, 0), 46.0, "abend", 2, [[Vector3(0.9, 1.8, 2.2), 4.5, 1.0]]],
	"huette_fern": ["hut", {}, Vector3(3.8, 2.0, 6.4), Vector3(0, 1.7, 0), 46.0, "tag", 0],
}
