extends RefCounted
## Fahrzeuge (Nr. haeuser-3, Punkt 4): eine gewölbte Karosserie aus Umriss (von oben), Höhenlinie (von der Seite) und Aufbau (Scheiben, Dach).
## Die Haut ist EINE Fläche ort(s, y): s = Weg auf dem Umriss von der Mitte vorn zur Mitte hinten, y = Höhe. Radläufe, Türen, Lampen, Griffe
## und Fugen liegen darum immer genau auf dem Blech. Vorn = -z, rechts = +x; die linke Seite ist gespiegelt.
## form: vorn, hinten (z), halb (halbe Breite), bug / heck [Länge der Rundung, Eckigkeit], unten, oben [[z, y], …], wolb [Motorhaube, Heck],
## raeder [z, z], rad_y, bogen (Radius Radlauf), einzug {v, h, s} [[y, m], …], kante (Rundung oben), saeulen [[x unten, z, x oben, z, Art], …],
## dach {y, wolb, breit, mitte, fall}, haube_bis, heck_ab, tuer [z, z] (vordere Tür), fuss (Bogen des Scheibenfusses vorn, hinten)

const Netz = preload("res://scripts/auto_netz.gd")
const SCHWARZ := Color(0.055, 0.055, 0.06)
const HIMMEL := Color(0.56, 0.55, 0.53)        # helle Innenverkleidung

var f: Dictionary
var stufe := 2
var lack := Netz.LACK
var teile := {}                                # Name -> Netz: haupt, tuer_l, tuer_r, licht, schluss, blink_l, blink_r
var tuer_einzeln := false                      # Türen als eigene Netze (fahrend), sonst im Hauptnetz
var _pkt := PackedVector2Array()               # Umriss rechts: (x, z)
var _nrm := PackedVector2Array()
var _weg := PackedFloat32Array()
var _tiefe: Array = []                         # so weit ist die Oberkante vorn und hinten eingezogen


func _init(form: Dictionary, stufe_ := 2, lack_ := Netz.LACK, einzeln := false) -> void:
	f = form
	stufe = stufe_
	lack = lack_
	tuer_einzeln = einzeln
	_umriss()


func teil(name: String) -> Netz:
	if not teile.has(name):
		teile[name] = Netz.new(stufe)
	return teile[name]


func seg(a: int, b: int, c: int) -> int:
	return [c, b, a][stufe]


# ---- die Fläche ---------------------------------------------------------------------------------------------------------
func _umriss() -> void:
	var w := float(f["halb"])
	var z0 := float(f["vorn"])
	var z1 := float(f["hinten"])
	var n := 48
	for i in range(n + 1):
		var a := 0.5 * PI * i / n
		var e := 2.0 / float(f["bug"][1])
		_pkt.append(Vector2(w * pow(sin(a), e), z0 + float(f["bug"][0]) * (1.0 - pow(maxf(0.0, cos(a)), e))))
	for i in range(1, 24):
		_pkt.append(Vector2(w, lerpf(z0 + float(f["bug"][0]), z1 - float(f["heck"][0]), i / 24.0)))
	for i in range(n + 1):
		var a := 0.5 * PI * (1.0 - float(i) / n)
		var e := 2.0 / float(f["heck"][1])
		_pkt.append(Vector2(w * pow(sin(a), e), z1 - float(f["heck"][0]) * (1.0 - pow(maxf(0.0, cos(a)), e))))
	var zm := (z0 + z1) / 2.0
	var l := 0.0
	for i in range(_pkt.size()):                                 # die Seite ist leicht bauchig
		_pkt[i].x *= 1.0 - 0.016 * pow((_pkt[i].y - zm) / (z1 - zm), 2.0)
		if i > 0:
			l += _pkt[i].distance_to(_pkt[i - 1])
		_weg.append(l)
	for i in range(_pkt.size()):
		var d := (_pkt[mini(i + 1, _pkt.size() - 1)] - _pkt[maxi(i - 1, 0)]).normalized()
		_nrm.append(Vector2(d.y, -d.x))
	_nrm[0] = Vector2(0, -1)
	_nrm[-1] = Vector2(0, 1)


func laenge() -> float:
	return _weg[-1]


func _bei(s: float) -> Array:
	var i := clampi(_weg.bsearch(s) - 1, 0, _weg.size() - 2)
	var t := clampf((s - _weg[i]) / maxf(1e-6, _weg[i + 1] - _weg[i]), 0.0, 1.0)
	return [_pkt[i].lerp(_pkt[i + 1], t), _nrm[i].lerp(_nrm[i + 1], t).normalized()]


func s_z(z: float) -> float:
	for i in range(1, _pkt.size()):
		if _pkt[i].y >= z:
			return lerpf(_weg[i - 1], _weg[i], clampf((z - _pkt[i - 1].y) / maxf(1e-6, _pkt[i].y - _pkt[i - 1].y), 0.0, 1.0))
	return _weg[-1]


func s_x(x: float, vorn: bool) -> float:
	for i in range(1, _pkt.size()):
		var k := i if vorn else _pkt.size() - 1 - i
		var k0 := i - 1 if vorn else _pkt.size() - i
		if _pkt[k].x >= x:
			return lerpf(_weg[k0], _weg[k], clampf((x - _pkt[k0].x) / maxf(1e-6, _pkt[k].x - _pkt[k0].x), 0.0, 1.0))
	return 0.0


static func linie(p: Array, x: float) -> float:
	"""weiche Linie durch die Punkte [[x, y], …], ohne Überschwingen"""
	if x <= float(p[0][0]):
		return float(p[0][1])
	for i in range(1, p.size()):
		if x <= float(p[i][0]):
			var st := []
			for k in [i - 1, i]:
				var a: Array = p[maxi(0, k - 1)]
				var b: Array = p[mini(p.size() - 1, k + 1)]
				var m0: float = (float(p[k][1]) - float(a[1])) / maxf(1e-6, float(p[k][0]) - float(a[0])) if k > 0 else 0.0
				var m1: float = (float(b[1]) - float(p[k][1])) / maxf(1e-6, float(b[0]) - float(p[k][0])) if k < p.size() - 1 else 0.0
				st.append(0.0 if m0 * m1 <= 0.0 else 2.0 * m0 * m1 / (m0 + m1))
			var h := float(p[i][0]) - float(p[i - 1][0])
			var t := (x - float(p[i - 1][0])) / h
			var t2 := t * t
			var t3 := t2 * t
			return (2 * t3 - 3 * t2 + 1) * float(p[i - 1][1]) + (t3 - 2 * t2 + t) * h * float(st[0]) + (3 * t2 - 2 * t3) * float(p[i][1]) + (t3 - t2) * h * float(st[1])
	return float(p[-1][1])


func oben(z: float) -> float:
	return linie(f["oben"], z)


func ort(s: float, y: float, seite := 1.0) -> Vector3:
	var b := _bei(s)
	var p: Vector2 = b[0]
	var n: Vector2 = b[1]
	var e: Dictionary = f["einzug"]
	var wv := pow(maxf(0.0, -n.y), 2.0)
	var wh := pow(maxf(0.0, n.y), 2.0)
	var ein := wv * linie(e["v"], y) + wh * linie(e["h"], y) + n.x * n.x * linie(e["s"], y)
	var r := float(f["kante"])
	var d := clampf(oben(p.y) - y, 0.0, r)
	if d < r:
		ein += r - sqrt(maxf(0.0, r * r - (r - d) * (r - d)))
	for z: float in f["raeder"]:                                # der Radlauf steht etwas vor
		var ab := Vector2(p.y - z, y - float(f["rad_y"])).length() - float(f["bogen"])
		if ab < 0.17:
			ein -= float(f.get("lippe", 0.013)) * (1.0 - smoothstep(0.0, 0.17, maxf(0.0, ab)))
	return Vector3((p.x - n.x * ein) * seite, y, p.y - n.y * ein)


func nach(s: float, y: float, seite := 1.0) -> Vector3:
	var h := 0.004
	var yo := oben((_bei(s)[0] as Vector2).y) - 0.001
	var y0 := minf(y - h, yo - 2.0 * h)
	var hs := 0.03                                                # breiter als die Stücke des Umrisses, sonst flimmert der Glanz
	var ds := ort(minf(s + hs, laenge()), minf(y, yo)) - ort(maxf(s - hs, 0.0), minf(y, yo))
	var dy := ort(s, minf(y + h, yo)) - ort(s, y0)
	var n := dy.cross(ds).normalized()
	var aus: Vector2 = _bei(s)[1]
	if n.dot(Vector3(aus.x, 0.02, aus.y)) < 0.0:
		n = -n
	if s < h or s > laenge() - h:
		n.x = 0.0
		n = n.normalized()
	return Vector3(n.x * seite, n.y, n.z)


# ---- Haut ---------------------------------------------------------------------------------------------------------------
func _deck_y(x: float, z: float) -> float:
	"""Höhe von Haube und Heckdeckel"""
	var b := float((_bei(s_z(z))[0] as Vector2).x) - float(f["kante"])
	var k := clampf(absf(x) / maxf(0.05, b), 0.0, 1.0)
	var w: float = f["wolb"][0] if z < 0.0 else f["wolb"][1]
	w *= smoothstep(0.0, 0.5, z - float(f["vorn"])) if z < 0.0 else smoothstep(0.0, 0.25, float(f["hinten"]) - z)
	# vorn und hinten ist die Oberkante um die Rundung eingezogen: dort gilt die Höhe der Blechkante, sonst entsteht eine Stufe
	if _tiefe.is_empty():
		_tiefe = [ort(0.0, oben(float(f["vorn"]))).z - float(f["vorn"]), float(f["hinten"]) - ort(laenge(), oben(float(f["hinten"]))).z]
	var von_vorn := z - float(f["vorn"])
	var von_hinten := float(f["hinten"]) - z
	var zo := z - float(_tiefe[0]) * (1.0 - smoothstep(float(_tiefe[0]), float(_tiefe[0]) * 5.0, von_vorn)) + float(_tiefe[1]) * (1.0 - smoothstep(float(_tiefe[1]), float(_tiefe[1]) * 5.0, von_hinten))
	return oben(zo) + w * (1.0 - k * k) + w * 0.35 * exp(-pow((k - 0.66) / 0.10, 2.0))


func haut() -> void:
	var zt: Array = f.get("tuer", [])
	var marken := []                                              # [s, Unterkante]
	var unten := float(f["unten"])
	var ss := {}
	for i in range(seg(12, 7, 5) + 1):
		ss[snappedf(s_z(float(f["vorn"]) + 0.0) + s_z(float(f["vorn"]) + float(f["bug"][0])) * i / seg(12, 7, 5), 0.0001)] = true
	var sh0 := s_z(float(f["hinten"]) - float(f["heck"][0]))
	for i in range(seg(12, 7, 5) + 1):
		ss[snappedf(lerpf(sh0, laenge(), float(i) / seg(12, 7, 5)), 0.0001)] = true
	var nz := seg(9, 5, 2)                                        # die Seite ist fast gerade
	for i in range(nz + 1):
		ss[snappedf(s_z(lerpf(float(f["vorn"]) + float(f["bug"][0]), float(f["hinten"]) - float(f["heck"][0]), float(i) / nz)), 0.0001)] = true
	for z in zt + [f["haube_bis"], f["heck_ab"]]:
		ss[snappedf(s_z(float(z)), 0.0001)] = true
	var r := float(f["bogen"])
	var ry := float(f["rad_y"])
	for s: float in ss.keys():
		var z: float = (_bei(s)[0] as Vector2).y
		var drin := false
		for zr: float in f["raeder"]:
			if absf(z - zr) < r + 0.012:
				drin = true
		if not drin:
			marken.append([s, unten])
	var nb := seg(18, 10, 7)
	for zr: float in f["raeder"]:
		marken.append([s_z(zr - r) - 0.00002, unten])
		marken.append([s_z(zr + r) + 0.00002, unten])
		for i in range(nb + 1):
			var a := PI * i / nb
			marken.append([s_z(zr - r * cos(a)), ry + r * sin(a)])
	marken.sort_custom(func(a, b): return a[0] < b[0])
	# Zwei Bänder: unten bis zur Gurtlinie (folgt dem Radlauf), darüber gleich hohe Reihen, sonst zackt der Glanz auf dem Kotflügel
	var gurt := float(f.get("gurt", 0.15))
	var t: Array = [[0.0, 0.07, 0.2, 0.36, 0.52, 0.68, 0.84, 1.0], [0.0, 0.15, 0.4, 0.7, 1.0], [0.0, 0.2, 0.55, 1.0]][2 - stufe]
	var band: Array = [[0.72, 0.52, 0.36, 0.22, 0.11, 0.04, 0.0], [0.55, 0.28, 0.1, 0.0], [0.33, 0.0]][2 - stufe]
	var rp := []
	var rn := []
	for seite: float in [1.0, -1.0]:
		var p := []
		var n := []
		for k in range(t.size() + band.size()):
			if seite < 0.0:                                          # links: gespiegelt statt neu gerechnet
				p.append(_gespiegelt(rp[k]))
				n.append(_gespiegelt(rn[k]))
				continue
			var zp := PackedVector3Array()
			var zn := PackedVector3Array()
			for m: Array in marken:
				var yo := oben((_bei(m[0])[0] as Vector2).y)
				var y: float = lerpf(m[1], yo - gurt, t[k]) if k < t.size() else yo - gurt * float(band[k - t.size()])
				zp.append(ort(m[0], y, seite))
				zn.append(nach(m[0], y, seite))
			p.append(zp)
			n.append(zn)
		rp = p
		rn = n
		var in_tuer := func(j: int) -> bool:
			var zm: float = ((_bei(marken[j][0])[0] as Vector2).y + (_bei(marken[j + 1][0])[0] as Vector2).y) / 2.0
			return not zt.is_empty() and zm > float(zt[0]) and zm < float(zt[1])
		if tuer_einzeln and not zt.is_empty():
			teil("haupt").gitter("lack", p, n, _farbe, func(_i, j): return in_tuer.call(j))
			teil("tuer_r" if seite > 0.0 else "tuer_l").gitter("lack", p, n, _farbe, func(_i, j): return not in_tuer.call(j))
		else:
			teil("haupt").gitter("lack", p, n, _farbe)
		for zr: float in f["raeder"]:
			_radkasten(zr, seite)
	# Haube und Heckdeckel: Linien quer von Seite zu Seite
	for vorn: bool in [true, false]:
		var reihen := []
		for m: Array in marken:
			var z: float = (_bei(m[0])[0] as Vector2).y
			if (vorn and z <= float(f["haube_bis"]) + 0.0005) or (not vorn and z >= float(f["heck_ab"]) - 0.0005):
				if reihen.is_empty() or float(m[0]) - float(reihen[-1]) > 0.004:
					reihen.append(m[0])
		var p := []
		var nq := seg(16, 8, 4)
		var fuss: float = f["fuss"][0 if vorn else 1]
		for s: float in reihen:
			var rand := ort(s, oben((_bei(s)[0] as Vector2).y))
			var z: float = (_bei(s)[0] as Vector2).y
			var nah: float = smoothstep(0.55, 0.0, (float(f["haube_bis"]) - z) if vorn else (z - float(f["heck_ab"])))
			var zp := PackedVector3Array()
			for j in range(nq + 1):
				var u := -1.0 + 2.0 * j / nq
				var x := rand.x * u
				var zz := rand.z + (-fuss if vorn else fuss) * nah * (1.0 - pow(absf(u), 2.5))
				zp.append(Vector3(x, _deck_y(x, rand.z) if absf(u) < 0.999 else rand.y, zz))
			p.append(zp)
		var nn := []
		for i in range(p.size()):
			var zn := PackedVector3Array()
			for q: Vector3 in p[i]:
				var h := 0.01
				zn.append(Vector3(_deck_y(q.x - h, q.z) - _deck_y(q.x + h, q.z), 2.0 * h, _deck_y(q.x, q.z - h) - _deck_y(q.x, q.z + h)).normalized())
			nn.append(zn)
		if p.size() > 1:
			teil("haupt").gitter("lack", p, nn, lack)
	# Schulter: vom Blech zum Fuss der Seitenscheiben
	for seite: float in [1.0, -1.0]:
		var alt := []
		for m: Array in marken:
			var z: float = (_bei(m[0])[0] as Vector2).y
			if z < float(f["haube_bis"]) - 0.0005 or z > float(f["heck_ab"]) + 0.0005:
				continue
			var a := ort(m[0], oben(z), seite)
			var b := Vector3((_fuss_x(z) - 0.012) * seite, a.y + 0.006, a.z)
			if not alt.is_empty() and float(m[0]) - float(alt[2]) > 0.0001:
				var zm: float = (a.z + (alt[0] as Vector3).z) / 2.0
				var wo := "haupt"
				if tuer_einzeln and not zt.is_empty() and zm > float(zt[0]) and zm < float(zt[1]):
					wo = "tuer_r" if seite > 0.0 else "tuer_l"
				teil(wo).viereck("lack", alt[0], a, b, alt[1], Vector3(0.25 * seite, 1, 0).normalized(), lack)
			alt = [a, b, m[0]]
	if stufe > 0:
		_boden(marken)


static func _gespiegelt(z: PackedVector3Array) -> PackedVector3Array:
	return Transform3D(Basis.from_scale(Vector3(-1, 1, 1)), Vector3.ZERO) * z


func _farbe(p: Vector3) -> Color:
	return lack.darkened(0.45 * (1.0 - smoothstep(float(f["unten"]), float(f["unten"]) + 0.16, p.y)))


func _radkasten(zr: float, seite: float) -> void:
	var nb := seg(18, 10, 7)
	var r := float(f["bogen"])
	var ry := float(f["rad_y"])
	var innen := float(f.get("kasten", 0.5))
	var aussen := PackedVector3Array()
	var rand := PackedVector3Array()
	var tief := PackedVector3Array()
	var n := PackedVector3Array()
	for i in range(-1, nb + 2):
		var a := PI * clampf(float(i) / nb, 0.0, 1.0)
		var y := ry + r * sin(a) if i >= 0 and i <= nb else float(f["unten"])
		var e := ort(s_z(zr - r * cos(a)), y, seite)
		aussen.append(e)
		rand.append(Vector3(e.x - 0.035 * seite, e.y, e.z))
		tief.append(Vector3(innen * seite, e.y, e.z))
		n.append(Vector3(0, -sin(a), cos(a)) if i >= 0 and i <= nb else Vector3(0, 0, 1.0 if i < 0 else -1.0))
	var h := teil("haupt")
	h.gitter("lack", [aussen, rand], [n, n], lack.darkened(0.35))
	h.gitter("matt", [rand, tief], [n, n], SCHWARZ)
	var m := Vector3(innen * seite, ry, zr)
	for i in range(tief.size() - 1 if stufe > 0 else 0):           # fern verdeckt das Rad die Rückwand
		h.dreieck("matt", m, tief[i], tief[i + 1], Vector3(seite, 0, 0), Vector3(seite, 0, 0), Vector3(seite, 0, 0), SCHWARZ, SCHWARZ, SCHWARZ)


func _boden(marken: Array) -> void:
	"""der Unterboden: in der Mitte durchgehend, seitlich nur zwischen den Radkästen"""
	var h := teil("haupt")
	var innen := float(f.get("kasten", 0.5))
	var y := float(f["unten"]) + 0.02
	for i in range(marken.size() - 1):
		var a := ort(marken[i][0], y)
		var b := ort(marken[i + 1][0], y)
		var zm := (a.z + b.z) / 2.0
		var xa := a.x
		var xb := b.x
		for zr: float in f["raeder"]:
			if absf(zm - zr) < float(f["bogen"]):
				xa = minf(xa, innen)
				xb = minf(xb, innen)
		h.viereck("matt", Vector3(-xa, y, a.z), Vector3(xa, y, a.z), Vector3(xb, y, b.z), Vector3(-xb, y, b.z), Vector3.DOWN, SCHWARZ)


# ---- Aufbau: Scheiben, Säulen, Dach ----------------------------------------------------------------------------------------
var _sp: Array = []                            # Spalten rechts von vorn Mitte bis hinten Mitte: [x unten, z, x oben, z, Art bis zur nächsten]


func _spalten() -> Array:
	if not _sp.is_empty():
		return _sp
	var q: Array = f["saeulen"]                                 # vordere Ecke, …, hintere Ecke; dazwischen gerade
	var n := seg(7, 4, 3)
	var fu: Array = f["fuss"]
	var fo: Array = f["dach"]["fuss"]
	for i in range(n):
		var u := float(i) / n
		var k := 1.0 - pow(u, 2.5)
		_sp.append([q[0][0] * u, q[0][1] - fu[0] * k, q[0][2] * u, q[0][3] - fo[0] * k, "glas"])
	for i in range(q.size() - 1):
		var m := seg(5, 2, 1) if str(q[i][4]) == "glas" else seg(3, 1, 1)
		for j in range(m):
			var t := float(j) / m
			_sp.append([lerpf(q[i][0], q[i + 1][0], t), lerpf(q[i][1], q[i + 1][1], t), lerpf(q[i][2], q[i + 1][2], t), lerpf(q[i][3], q[i + 1][3], t), q[i][4]])
	var l: Array = q[-1]
	for i in range(n + 1):
		var u := 1.0 - float(i) / n
		var k := 1.0 - pow(u, 2.5)
		_sp.append([l[0] * u, l[1] + fu[1] * k, l[2] * u, l[3] + fo[1] * k, l[4]])
	return _sp


func _fuss_x(z: float) -> float:
	var q: Array = f["saeulen"]
	if z <= float(q[0][1]):
		return float(q[0][0])
	for i in range(1, q.size()):
		if z <= float(q[i][1]):
			return lerpf(q[i - 1][0], q[i][0], (z - float(q[i - 1][1])) / maxf(1e-6, float(q[i][1]) - float(q[i - 1][1])))
	return float(q[-1][0])


func dach_y(x: float, z: float) -> float:
	var d: Dictionary = f["dach"]
	var k := clampf(absf(x) / float(d["breit"]), 0.0, 1.0)
	return float(d["y"]) - float(d["fall"]) * pow((z - float(d["mitte"])) / float(d["lang"]), 2.0) + float(d["wolb"]) * (1.0 - k * k)


func aufbau() -> void:
	var sp := _spalten()
	var reihen := [0.0, 0.05, 0.28, 0.5, 0.7, 0.87, 0.93, 0.97, 0.99, 1.0]
	var g0 := 1
	var g1 := 5
	if stufe == 1:
		reihen = [0.0, 0.05, 0.45, 0.87, 0.95, 1.0]
		g1 = 3
	elif stufe == 0:
		reihen = [0.0, 0.05, 0.87, 1.0]
		g1 = 2
	var go := float(f.get("glas_oben", 0.87))                     # so hoch reichen die Scheiben
	for i in range(reihen.size()):
		if float(reihen[i]) > 0.06 and float(reihen[i]) < 0.88:
			reihen[i] = float(reihen[i]) * go / 0.87
	var bauch := float(f["dach"].get("bauch", 0.025))
	var kante := float(f["dach"].get("kante", 0.05))
	var zt: Array = f.get("tuer", [])
	for seite: float in [1.0, -1.0]:
		var p := []
		for t: float in reihen:
			var z := PackedVector3Array()
			for i in range(sp.size()):
				var e: Array = sp[i]
				var vorn: bool = i == 0 or float(e[1]) < float(f["haube_bis"]) or float(e[1]) > float(f["heck_ab"])
				var yu := (_deck_y(e[0], clampf(e[1], float(f["vorn"]), float(f["hinten"]))) if vorn else oben(e[1])) - 0.012
				var yo := dach_y(e[2], e[3])
				var y := lerpf(yu, yo, t)
				var a := Vector2(sp[mini(i + 1, sp.size() - 1)][0] - sp[maxi(i - 1, 0)][0], sp[mini(i + 1, sp.size() - 1)][1] - sp[maxi(i - 1, 0)][1]).normalized()
				var aus := Vector2(a.y, -a.x)
				if i == 0 or i == sp.size() - 1:
					aus = Vector2(0, -1.0 if i == 0 else 1.0)
				var d := clampf(yo - y, 0.0, kante)
				var weit := bauch * sin(PI * t) - (kante - sqrt(maxf(0.0, kante * kante - (kante - d) * (kante - d)))) * 0.6 + kante * 0.6
				if t == 0.0:
					weit = 0.0
				elif t < 0.2:
					weit *= t / 0.2
				z.append(Vector3((lerpf(e[0], e[2], t) + aus.x * weit) * seite, y, lerpf(e[1], e[3], t) + aus.y * weit))
			p.append(z)
		var m := []
		for t: float in reihen:
			m.append(Vector3(0, 0.6, float(f["dach"]["mitte"])))
		var n := Netz.normalen(p, m)
		for z: PackedVector3Array in n:                         # in der Mitte stossen beide Hälften glatt zusammen
			for j in [0, z.size() - 1]:
				z[j] = Vector3(0, z[j].y, z[j].z).normalized()
		for i in range(reihen.size() - 1):
			for j in range(sp.size() - 1):
				var art := str(sp[j][4])
				var st := "lack"
				var c := lack
				if art == "glas" and i >= g0 and i < g1:
					st = "glas" if stufe > 0 else "glanz"
					c = Color(0.07, 0.085, 0.1)
				elif (art == "glas" and i < g0) or (art == "schwarz" and i < g1):
					st = "glanz"
					c = SCHWARZ
				var wo := "haupt"
				if tuer_einzeln and j >= int(f["tuer_saeule"][2]) and not zt.is_empty():
					var zm: float = (float(sp[j][1]) + float(sp[j + 1][1])) / 2.0
					if zm > float(zt[0]) - 0.001 and zm < float(zt[1]) + 0.001 and i < g1:
						wo = "tuer_r" if seite > 0.0 else "tuer_l"
				var h := teil(wo)
				h.dreieck(st, p[i][j], p[i][j + 1], p[i + 1][j + 1], n[i][j], n[i][j + 1], n[i + 1][j + 1], c, c, c)
				h.dreieck(st, p[i][j], p[i + 1][j + 1], p[i + 1][j], n[i][j], n[i + 1][j + 1], n[i + 1][j], c, c, c)
		if stufe > 0:                                              # innen: Säulen, von den Scheiben aus zu sehen
			for i in range(g1 + 1):
				for j in range(sp.size() - 1):
					if str(sp[j][4]) == "glas" and i < g1:
						continue
					var q := []
					for e in [[i, j], [i, j + 1], [i + 1, j + 1], [i + 1, j]]:
						q.append(p[e[0]][e[1]] - n[e[0]][e[1]] * 0.012)
					var ni: Vector3 = -(n[i][j] as Vector3)
					var zm: float = (float(sp[j][1]) + float(sp[j + 1][1])) / 2.0
					var in_tuer: bool = tuer_einzeln and not zt.is_empty() and zm > float(zt[0]) - 0.001 and zm < float(zt[1]) + 0.001 and i < g1
					teil(("tuer_r" if seite > 0.0 else "tuer_l") if in_tuer else "haupt").viereck("innen", q[0], q[1], q[2], q[3], ni, HIMMEL)
		_rand = p[-1] if seite > 0.0 else _rand
	# das Dach selbst
	var dp := []
	var dn := []
	var nq := seg(14, 8, 4)
	for q: Vector3 in _rand:
		var zp := PackedVector3Array()
		var zn := PackedVector3Array()
		for j in range(nq + 1):
			var x := q.x * (-1.0 + 2.0 * j / nq)
			zp.append(Vector3(x, dach_y(x, q.z), q.z))
			var h := 0.02
			zn.append(Vector3(dach_y(x - h, q.z) - dach_y(x + h, q.z), 2.0 * h, dach_y(x, q.z - h) - dach_y(x, q.z + h)).normalized())
		dp.append(zp)
		dn.append(zn)
	teil("haupt").gitter("lack", dp, dn, lack)
	if stufe > 0:                                                  # Dachhimmel
		for i in range(0, dp.size() - 1):
			for j in range(0, nq, 2):
				var q := [dp[i][j], dp[i][mini(j + 2, nq)], dp[i + 1][mini(j + 2, nq)], dp[i + 1][j]]
				teil("haupt").viereck("innen", q[0] + Vector3(0, -0.014, 0), q[1] + Vector3(0, -0.014, 0), q[2] + Vector3(0, -0.014, 0), q[3] + Vector3(0, -0.014, 0), Vector3.DOWN, HIMMEL)


var _rand := PackedVector3Array()


# ---- Dinge auf dem Blech ----------------------------------------------------------------------------------------------------
func fleck(wo: String, st: String, s0: float, s1: float, hoehen: Array, hub: float, col: Color, o := {}) -> void:
	"""ein Stück Fläche auf dem Blech von s0 bis s1; hoehen = [unten bei s0, oben bei s0, unten bei s1, oben bei s1]. o: seiten [1, -1],
	rund (Eckigkeit, 2 = Ellipse), na, nb (Feinheit), dom (Wölbung)"""
	var na: int = seg(int(o.get("na", 10)), maxi(2, int(o.get("na", 10)) * 2 / 3), maxi(1, int(o.get("na", 10)) / (3 if s1 - s0 < 0.7 else 2)))
	var nb: int = seg(int(o.get("nb", 4)), maxi(1, int(o.get("nb", 4)) / 2), 1)
	if bool(o.get("ganz", false)):                                 # läuft um die Ecke: immer gleich fein, sonst schaut das Blech durch
		na = int(o["na"])
		nb = maxi(nb, 2)
	var eck := float(o.get("rund", 0.0))
	hub += [0.016 if s1 - s0 < 0.7 else (0.026 if bool(o.get("ganz", false)) else 0.026), 0.013 if bool(o.get("ganz", false)) else 0.007, 0.0][stufe]                              # gröberes Blech steht weiter neben der genauen Fläche
	for seite: float in o.get("seiten", [1.0, -1.0]):
		var p := []
		var n := []
		for i in range(nb + 1):
			var b := -1.0 + 2.0 * i / nb
			var zp := PackedVector3Array()
			var zn := PackedVector3Array()
			for j in range(na + 1):
				var a := -1.0 + 2.0 * j / na
				var eng := 1.0
				if eck > 0.0:
					a = sin(a * PI / 2.0)
					eng = pow(maxf(0.0, 1.0 - pow(absf(a), eck)), 1.0 / eck)
				var k := (a + 1.0) / 2.0
				var u := lerpf(hoehen[0], hoehen[2], k)
				var ob := lerpf(hoehen[1], hoehen[3], k)
				var y := (u + ob) / 2.0 + (ob - u) / 2.0 * b * eng
				var s := lerpf(s0, s1, k)
				var nn := nach(s, y, seite)
				zp.append(ort(s, y, seite) + nn * (hub + float(o.get("dom", 0.0)) * (1.0 - b * b) * (1.0 - a * a)))
				zn.append(nn)
			p.append(zp)
			n.append(zn)
		var w := wo
		if w == "tuer":
			w = ("tuer_r" if seite > 0.0 else "tuer_l") if tuer_einzeln else "haupt"
		elif w == "blink":
			w = "blink_r" if seite > 0.0 else "blink_l"
		teil(w).gitter(st, p, n, col)


func fuge(z: float, y0: float, y1: float, zu := 0.0) -> void:
	"""eine schmale dunkle Linie im Blech, senkrecht von y0 bis y1 (zu = so weit schräg nach hinten)"""
	if stufe < 2:
		return
	var h := teil("haupt")
	for seite: float in [1.0, -1.0]:
		var p := [PackedVector3Array(), PackedVector3Array()]
		var n := [PackedVector3Array(), PackedVector3Array()]
		for i in range(17):
			var y := lerpf(y0, y1, i / 16.0)
			var s := s_z(z + zu * i / 16.0)
			for k in range(2):
				var nn := nach(s, y, seite)
				p[k].append(ort(s + (k - 0.5) * 0.007, y, seite) + nn * 0.0035)
				n[k].append(nn)
		h.gitter("matt", p, n, lack.darkened(0.82))


func deck_linie(punkte: Array, breit := 0.007) -> void:
	"""eine Fuge auf Haube oder Heckdeckel durch die Punkte [x, z] (rechts, links gespiegelt)"""
	if stufe < 2:
		return
	for seite: float in [1.0, -1.0]:
		var p := [PackedVector3Array(), PackedVector3Array()]
		var n := [PackedVector3Array(), PackedVector3Array()]
		for i in range(punkte.size() - 1):
			for j in range(7):
				var q := Vector2(punkte[i][0], punkte[i][1]).lerp(Vector2(punkte[i + 1][0], punkte[i + 1][1]), j / 6.0)
				var d := (Vector2(punkte[i + 1][0], punkte[i + 1][1]) - Vector2(punkte[i][0], punkte[i][1])).normalized().orthogonal() * breit * 0.5
				for k in range(2):
					var e := q + d * (1.0 if k == 1 else -1.0)
					p[k].append(Vector3(e.x * seite, _deck_y(e.x, e.y) + 0.002, e.y))
					n[k].append(Vector3.UP)
		teil("haupt").gitter("matt", p, n, lack.darkened(0.82))


func alles() -> Netz:
	"""ein einziges Netz aus allen Teilen (parkiert)"""
	var a := Netz.new(stufe)
	for k in teile:
		a.dazu(teile[k])
	return a
