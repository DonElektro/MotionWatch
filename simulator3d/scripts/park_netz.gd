extends "res://scripts/haeuser_netz.gd"
## Park-Dinge (Nr. haeuser-3, Punkt 7): Baukasten für Boote, Spielplatz, Hecken, Brunnen, Bänke und Lampen. Wände, Kisten und Stäbe kommen aus
## haeuser_netz.gd, dazu hier gewölbte Flächen, weiche Rohre, Flachstahl, Drehteile, Leisten mit gebrochenen Kanten und Blatt-Karten.
## Ein Ding = höchstens fünf Flächen in EINEM Netz: haus (alles Feste, ein Zeichenaufruf), glas, laub (Zweige wie auf dem Campingplatz,
## baum_karten.gdshader), licht (leuchtet nachts, Material setzt der Einbau: scenes.gd glow_mat) und wasser (park_wasser.gdshader).
## Masse in Metern, Boden = y 0, vorn = +z (wie bib_objekte.gd). stufe: 2 nah, 1 mittel, 0 leichte Fassung (Pi, Handy, Browser, fern).
## Kein Zufall der Szene: zahl() hängt nur an der saat. Alles entsteht beim Bauen der Szene im Hauptfaden.

const LACK := 8                                # Art 8 (Blech) mit UV 0: glatter, leicht glänzender Lack ohne Falze
const HOLZ := 6
const LIGUSTER := "res://texturen/baum_liguster.webp"
enum { F_HAUS, F_GLAS, F_LAUB, F_LICHT, F_WASSER, F_BLATT }

var _lv := PackedVector3Array()                # Licht
var _ln := PackedVector3Array()
var _wv := PackedVector3Array()                # Wasser
var _wn := PackedVector3Array()
var _wu := PackedVector2Array()
var _ws := PackedVector2Array()
var _wc := PackedColorArray()
var _bv := PackedVector3Array()                # Blatt-Karten (je 4 Ecken)
var _bn := PackedVector3Array()
var _bu := PackedVector2Array()
var _b0 := PackedFloat32Array()
var _b1 := PackedFloat32Array()
var blattbild := false                         # Hecke: das Feste bekommt das Blattbild aus dem Code (blatt_stoff) statt der Haus-Oberfläche
static var _blatt: StandardMaterial3D
static var _wasser: ShaderMaterial
static var _lampe: StandardMaterial3D


func seg(viel: int, mittel: int, wenig: int) -> int:
	return [wenig, mittel, viel][stufe]


# ---- gewölbte Flächen -----------------------------------------------------------------------------------------------------
static func normalen(p: Array, mitte: Variant, rund := false) -> Array:
	"""weiche Normalen eines Gitters p[Reihe][Spalte]; mitte = Punkt (oder je Reihe einer), von dem sie wegzeigen; rund = Spalten geschlossen"""
	var out := []
	var nr := p.size()
	for i in range(nr):
		var z := PackedVector3Array()
		var ns: int = (p[i] as PackedVector3Array).size()
		for j in range(ns):
			var l: int = (ns - 2 if rund else 0) if j == 0 else j - 1
			var r: int = (1 if rund else ns - 1) if j == ns - 1 else j + 1
			var du: Vector3 = p[i][r] - p[i][l]
			var dv: Vector3 = p[mini(nr - 1, i + 1)][j] - p[maxi(0, i - 1)][j]
			if du.length_squared() < 1e-9:                      # zusammengezogene Reihe (Spitze): von der Nachbarreihe
				var i2 := i + 1 if i == 0 else i - 1
				du = p[i2][r] - p[i2][l]
			var n := du.cross(dv).normalized()
			var von: Vector3 = mitte[i] if mitte is Array else mitte
			if n.length_squared() < 0.5:
				n = (p[i][j] - von).normalized()
			if n.dot(p[i][j] - von) < 0.0:
				n = -n
			z.append(n)
		out.append(z)
	return out


static func umgekehrt(n: Array) -> Array:
	var out := []
	for z: PackedVector3Array in n:
		var q := PackedVector3Array()
		for e in z:
			q.append(-e)
		out.append(q)
	return out


func gitter(art: int, p: Array, n: Array, col: Variant, quer := false) -> void:
	"""ein Gitter aus Punkten und Normalen; col = Farbe oder func(i, j) -> Farbe je Feld; die Faser läuft von Reihe zu Reihe (quer: von
	Spalte zu Spalte)"""
	var z := zahl()
	var lu := PackedFloat32Array([0.0])
	var lv := PackedFloat32Array([0.0])
	var mj: int = (p[0] as PackedVector3Array).size() / 2
	var mi: int = p.size() / 2
	for i in range(1, p.size()):
		lu.append(lu[i - 1] + (p[i][mj] as Vector3).distance_to(p[i - 1][mj]))
	for j in range(1, (p[0] as PackedVector3Array).size()):
		lv.append(lv[j - 1] + (p[mi][j] as Vector3).distance_to(p[mi][j - 1]))
	for i in range(p.size() - 1):
		for j in range((p[i] as PackedVector3Array).size() - 1):
			var c: Color = col if col is Color else (col as Callable).call(i, j)
			var uv := []
			for e: Vector2i in [Vector2i(i, j), Vector2i(i, j + 1), Vector2i(i + 1, j + 1), Vector2i(i + 1, j)]:
				var w := Vector2(lu[e.x], lv[e.y])
				uv.append(Vector2(w.y, w.x) if quer else w)
			_drei(art, p[i][j], p[i][j + 1], p[i + 1][j + 1], n[i][j], n[i][j + 1], n[i + 1][j + 1], uv[0], uv[1], uv[2], c, z)
			_drei(art, p[i][j], p[i + 1][j + 1], p[i + 1][j], n[i][j], n[i + 1][j + 1], n[i + 1][j], uv[0], uv[2], uv[3], c, z)


func _drei(art: int, a: Vector3, b: Vector3, c: Vector3, na: Vector3, nb: Vector3, nc: Vector3, ua: Vector2, ub: Vector2, uc: Vector2, col: Color, z: float) -> void:
	if (b - a).cross(c - a).length_squared() < 1e-13:
		return
	dreieck(art, [a, b, c], [na, nb, nc], [ua, ub, uc], [col, col, col], z)


func faecher(art: int, p: PackedVector3Array, n: Vector3, col: Color) -> void:
	"""eine ebene Fläche als Fächer um ihre Mitte"""
	var m := Vector3.ZERO
	for e in p:
		m += e / p.size()
	var u := n.cross(Vector3.UP if absf(n.y) < 0.9 else Vector3.BACK).normalized()
	var w := n.cross(u)
	var z := zahl()
	for i in range(p.size()):
		var a := p[i]
		var b := p[(i + 1) % p.size()]
		_drei(art, m, a, b, n, n, n, Vector2(m.dot(u), m.dot(w)), Vector2(a.dot(u), a.dot(w)), Vector2(b.dot(u), b.dot(w)), col, z)


# ---- Linien ---------------------------------------------------------------------------------------------------------------
static func kurve(punkte: Array, zwischen: int) -> PackedVector3Array:
	"""eine weiche Linie durch die Punkte"""
	var out := PackedVector3Array()
	var k := punkte.size()
	for i in range(k - 1):
		var a: Vector3 = punkte[i]
		var b: Vector3 = punkte[i + 1]
		var v: Vector3 = punkte[i - 1] if i > 0 else a * 2.0 - b
		var w: Vector3 = punkte[i + 2] if i + 2 < k else b * 2.0 - a
		for j in range(zwischen):
			out.append(a.cubic_interpolate(b, v, w, float(j) / zwischen))
	out.append(punkte[-1])
	return out


func _richtung(l: PackedVector3Array, i: int) -> Vector3:
	return (l[mini(i + 1, l.size() - 1)] - l[maxi(0, i - 1)]).normalized()


func rohr(art: int, l: PackedVector3Array, r: float, col: Color, n := 0, r2 := -1.0, enden := true) -> void:
	"""ein rundes Rohr entlang der Linie l (kurve()), am Ende mit Radius r2"""
	var k: int = n if n > 0 else seg(10, 6, 4)
	if r2 < 0.0:
		r2 = r
	var p := []
	var nn := []
	var x := Vector3.ZERO
	for i in range(l.size()):
		var d := _richtung(l, i)
		if i == 0:
			x = d.cross(Vector3.UP if absf(d.y) < 0.9 else Vector3.RIGHT).normalized()
		else:
			x = (x - d * x.dot(d)).normalized()                  # ohne Verdrehung mitgenommen
		var y := d.cross(x)
		var zp := PackedVector3Array()
		var zn := PackedVector3Array()
		var rr := lerpf(r, r2, float(i) / (l.size() - 1))
		for j in range(k + 1):
			var w := TAU * (j % k) / k
			var q := x * cos(w) + y * sin(w)
			zp.append(l[i] + q * rr)
			zn.append(q)
		p.append(zp)
		nn.append(zn)
	gitter(art, p, nn, col)
	if enden:
		for e: int in [0, l.size() - 1]:
			faecher(art, (p[e] as PackedVector3Array).slice(0, k), _richtung(l, e) * (-1.0 if e == 0 else 1.0), col)


func stab(art: int, a: Vector3, b: Vector3, r: float, col: Color, n := 0, r2 := -1.0, enden := true) -> void:
	rohr(art, PackedVector3Array([a, b]), r, col, n, r2, enden)


func flach(art: int, l: PackedVector3Array, breit: float, dick: float, quer: Vector3, col: Color) -> void:
	"""Flachstahl entlang l: breit in Richtung quer, dick senkrecht dazu"""
	var q := quer.normalized()
	var re := []
	for i in range(l.size()):
		var d := _richtung(l, i)
		var h := d.cross(q).normalized()
		re.append([l[i] + q * breit / 2 + h * dick / 2, l[i] - q * breit / 2 + h * dick / 2, l[i] - q * breit / 2 - h * dick / 2, l[i] + q * breit / 2 - h * dick / 2, h])
	var z := zahl()
	var v := 0.0
	for i in range(re.size() - 1):
		var v2 := v + l[i].distance_to(l[i + 1])
		for s in range(4):
			var t := (s + 1) % 4
			var n0: Vector3 = [re[i][4], -q, -re[i][4], q][s]
			var n1: Vector3 = [re[i + 1][4], -q, -re[i + 1][4], q][s]
			var b: float = breit if s % 2 == 0 else dick
			_drei(art, re[i][s], re[i][t], re[i + 1][t], n0, n0, n1, Vector2(v, 0), Vector2(v, b), Vector2(v2, b), col, z)
			_drei(art, re[i][s], re[i + 1][t], re[i + 1][s], n0, n1, n1, Vector2(v, 0), Vector2(v2, b), Vector2(v2, 0), col, z)
		v = v2
	for e: int in [0, re.size() - 1]:
		var d2 := _richtung(l, e) * (-1.0 if e == 0 else 1.0)
		viereck(art, [re[e][0], re[e][1], re[e][2], re[e][3]], d2, [Vector2(), Vector2(breit, 0), Vector2(breit, dick), Vector2(0, dick)], [col, col, col, col], z)


func leiste(art: int, mitte: Vector3, g: Vector3, col: Color, b := Basis(), fase := 0.012) -> void:
	"""ein Brett oder Balken mit gebrochenen Längskanten (nah), sonst ein Quader"""
	if stufe < 2:
		kiste(art, mitte, g, col, b)
		return
	var la := 0
	if g.y > g[la]:
		la = 1
	if g.z > g[la]:
		la = 2
	var iu := (la + 1) % 3
	var iv := (la + 2) % 3
	var hu := g[iu] / 2
	var hv := g[iv] / 2
	var f2 := minf(fase, minf(hu, hv) * 0.7)
	var ring := [Vector2(hu, hv - f2), Vector2(hu - f2, hv), Vector2(-hu + f2, hv), Vector2(-hu, hv - f2), Vector2(-hu, -hv + f2), Vector2(-hu + f2, -hv), Vector2(hu - f2, -hv), Vector2(hu, -hv + f2)]
	var z := zahl()
	var umfang := 0.0
	var enden := [PackedVector3Array(), PackedVector3Array()]
	for i in range(8):
		var q0: Vector2 = ring[i]
		var q1: Vector2 = ring[(i + 1) % 8]
		var e := []
		for s in [[q0, -1.0], [q1, -1.0], [q1, 1.0], [q0, 1.0]]:
			var p := Vector3.ZERO
			p[iu] = s[0].x
			p[iv] = s[0].y
			p[la] = s[1] * g[la] / 2
			e.append(mitte + b * p)
		var nq := Vector2(q1.y - q0.y, q0.x - q1.x).normalized()
		if nq.dot(q0 + q1) < 0.0:
			nq = -nq
		var n := Vector3.ZERO
		n[iu] = nq.x
		n[iv] = nq.y
		var w := umfang + q0.distance_to(q1)
		viereck(art, e, b * n, [Vector2(0, umfang) + Vector2(z * 7.0, z * 3.0), Vector2(0, w) + Vector2(z * 7.0, z * 3.0), Vector2(g[la], w) + Vector2(z * 7.0, z * 3.0), Vector2(g[la], umfang) + Vector2(z * 7.0, z * 3.0)], [col, col, col, col], z)
		umfang = w
		enden[0].append(e[0])
		enden[1].append(e[3])
	var laengs := Vector3.ZERO
	laengs[la] = 1.0
	faecher(art, enden[0], b * -laengs, col.darkened(0.12))
	faecher(art, enden[1], b * laengs, col.darkened(0.12))


func dreh(art: int, profil: Array, n: int, t: Transform3D, col: Variant, verdreht := 0.0) -> void:
	"""ein Drehteil um die y-Achse von t: profil = [[Höhe, Radius], …], zweimal derselbe Punkt = harte Kante. n klein = Vieleck mit flachen
	Seiten (n < 9). Die Aussenseite liegt links der Linie: unten beginnen und hinauf gehen"""
	var eckig := n < 9
	var umf := 0.0
	var z := zahl()
	for i in range(profil.size() - 1):
		var h0: float = profil[i][0]
		var r0: float = profil[i][1]
		var h1: float = profil[i + 1][0]
		var r1: float = profil[i + 1][1]
		if absf(h0 - h1) < 1e-6 and absf(r0 - r1) < 1e-6:
			continue
		var c: Color = col if col is Color else (col as Callable).call(i, 0)
		var m := Vector2(h1 - h0, r0 - r1).normalized()           # [nach aussen, nach oben]
		var n0 := m
		var n1 := m
		if i > 0 and not _gleich(profil[i], profil[i - 1]):
			n0 = (m + Vector2(h0 - float(profil[i - 1][0]), float(profil[i - 1][1]) - r0).normalized()).normalized()
		if i + 2 < profil.size() and not _gleich(profil[i + 1], profil[i + 2]):
			n1 = (m + Vector2(float(profil[i + 2][0]) - h1, r1 - float(profil[i + 2][1])).normalized()).normalized()
		var v2 := umf + Vector2(h1 - h0, r1 - r0).length()
		for j in range(n):
			var w0 := TAU * j / n + verdreht
			var w1 := TAU * (j + 1) / n + verdreht
			var d0 := Vector3(cos(w0), 0, sin(w0))
			var d1 := Vector3(cos(w1), 0, sin(w1))
			var e0 := (d0 + d1).normalized() if eckig else d0
			var e1 := (d0 + d1).normalized() if eckig else d1
			var rm := maxf(r0, r1)
			var s := TAU * rm / n
			var p := [t * (d0 * r0 + Vector3(0, h0, 0)), t * (d1 * r0 + Vector3(0, h0, 0)), t * (d1 * r1 + Vector3(0, h1, 0)), t * (d0 * r1 + Vector3(0, h1, 0))]
			var q := [e0 * n0.x + Vector3(0, n0.y, 0), e1 * n0.x + Vector3(0, n0.y, 0), e1 * n1.x + Vector3(0, n1.y, 0), e0 * n1.x + Vector3(0, n1.y, 0)]
			for k in range(4):
				q[k] = (t.basis * q[k]).normalized()
			var uv := [Vector2(j * s, umf), Vector2((j + 1) * s, umf), Vector2((j + 1) * s, v2), Vector2(j * s, v2)]
			if art == HOLZ:                                          # Faser läuft hinauf
				uv = uv.map(func(e: Vector2) -> Vector2: return Vector2(e.y, e.x))
			_drei(art, p[0], p[1], p[2], q[0], q[1], q[2], uv[0], uv[1], uv[2], c, z)
			_drei(art, p[0], p[2], p[3], q[0], q[2], q[3], uv[0], uv[2], uv[3], c, z)
		umf = v2


static func _gleich(a: Array, b: Array) -> bool:
	return absf(float(a[0]) - float(b[0])) < 1e-6 and absf(float(a[1]) - float(b[1])) < 1e-6


func kette(a: Vector3, b: Vector3, col: Color) -> void:
	"""eine Kette: nah einzelne Glieder, sonst ein dünner Stab"""
	if stufe < 2:
		stab(LACK, a, b, 0.008 if stufe > 0 else 0.011, col, 4 if stufe > 0 else 3, -1.0, false)
		return
	var l := a.distance_to(b)
	var n := int(l / 0.052)
	var d := (b - a) / n
	var x := d.normalized().cross(Vector3.BACK).normalized()
	for i in range(n):
		var m := a + d * (i + 0.5)
		var q := x if i % 2 == 0 else d.normalized().cross(x)
		for s: float in [-1.0, 1.0]:
			stab(LACK, m - d * 0.62 + q * s * 0.011, m + d * 0.62 + q * s * 0.011, 0.0042, col, 3, -1.0, false)


# ---- Licht, Glas, Wasser, Laub --------------------------------------------------------------------------------------------
func licht_viereck(a: Vector3, b: Vector3, c: Vector3, d: Vector3, n: Vector3) -> void:
	for t: Array in [[a, b, c], [a, c, d]]:
		var um: bool = (t[1] - t[0]).cross(t[2] - t[0]).dot(n) > 0.0
		for i: int in ([0, 2, 1] if um else [0, 1, 2]):
			_lv.append(t[i])
			_ln.append(n)


func licht_koerper(profil: Array, n: int, t: Transform3D, verdreht := 0.0) -> void:
	"""ein leuchtender Körper um die y-Achse: profil = [[Höhe, Radius], …] von unten nach oben"""
	for i in range(profil.size() - 1):
		for j in range(n):
			var e := []
			for k: Array in [[i, j], [i, j + 1], [i + 1, j + 1], [i + 1, j]]:
				var w: float = TAU * k[1] / n + verdreht
				e.append(t * Vector3(cos(w) * profil[k[0]][1], profil[k[0]][0], sin(w) * profil[k[0]][1]))
			var wm := TAU * (j + 0.5) / n + verdreht
			var m := Vector2(float(profil[i + 1][0]) - float(profil[i][0]), float(profil[i][1]) - float(profil[i + 1][1])).normalized()
			licht_viereck(e[0], e[1], e[2], e[3], (t.basis * Vector3(cos(wm) * m.x, m.y, sin(wm) * m.x)).normalized())


func wasser_flaeche(p: PackedVector3Array, deckung := 0.9) -> void:
	"""eine ebene Wasserfläche"""
	var m := Vector3.ZERO
	for e in p:
		m += e / p.size()
	for i in range(p.size()):
		var t := [m, p[i], p[(i + 1) % p.size()]]
		if ((t[1] as Vector3) - m).cross(t[2] - m).y > 0.0:
			t = [m, t[2], t[1]]
		for e: Vector3 in t:
			_wv.append(e)
			_wn.append(Vector3.UP)
			_wu.append(Vector2(e.x, e.z))
			_ws.append(Vector2.ZERO)
			_wc.append(Color(1, 1, 1, deckung))


func strahl(von: Vector3, richtung: Vector3, tief: float, r := 0.014) -> void:
	"""Wasser aus einer Röhre: von dort in einem Bogen hinunter bis auf die Höhe tief, unten etwas breiter, mit Ringen auf dem Wasser"""
	var l := PackedVector3Array()
	var fall := sqrt(2.0 * (von.y - tief) / 9.81)
	var n := seg(8, 5, 3)
	for i in range(n + 1):
		var t := fall * i / n
		l.append(von + richtung * t - Vector3(0, 0.5 * 9.81 * t * t, 0))
	var k := seg(8, 5, 3)
	var weg := 0.0
	for i in range(n):
		var w2 := weg + l[i].distance_to(l[i + 1])
		for j in range(k):
			var e := []
			for q: Array in [[i, j, weg], [i, j + 1, weg], [i + 1, j + 1, w2], [i + 1, j, w2]]:
				var d := _richtung(l, q[0])
				var x := d.cross(Vector3.RIGHT if absf(d.x) < 0.7 else Vector3.BACK).normalized()
				var y := d.cross(x)
				var w: float = TAU * q[1] / k
				var nn := x * cos(w) + y * sin(w)
				e.append([l[q[0]] + nn * r * (1.0 + 0.5 * q[0] / n), nn, Vector2(float(q[1]) / k * 0.08, q[2])])
			for q2: int in [0, 1, 2, 0, 2, 3]:
				_wv.append(e[q2][0])
				_wn.append(e[q2][1])
				_wu.append(e[q2][2])
				_ws.append(Vector2(1, 0))
				_wc.append(Color(1, 1, 1, 0.95))
		weg = w2
	if stufe > 0:                                                # weisser Schaum, wo er auftrifft
		var c := l[-1] + Vector3(0, 0.004, 0)
		for j in range(8):
			for e: Array in [[c, 0.9], [c + Vector3(cos(TAU * j / 8.0), 0, sin(TAU * j / 8.0)) * r * 7.0, 0.0], [c + Vector3(cos(TAU * (j + 1) / 8.0), 0, sin(TAU * (j + 1) / 8.0)) * r * 7.0, 0.0]]:
				_wv.append(e[0])
				_wn.append(Vector3.UP)
				_wu.append(Vector2((e[0] as Vector3).x, (e[0] as Vector3).z))
				_ws.append(Vector2(1, 0))
				_wc.append(Color(1, 1, 1, e[1]))


func zweig(ort: Vector3, oben: Vector3, aussen: Vector3, gross: float, mitte: Vector3) -> void:
	"""eine Blatt-Karte (Bild baum_liguster.webp), oben = Wuchsrichtung, aussen = dorthin schaut sie, mitte = Mitte der Krone"""
	var y := oben.normalized()
	var zz := aussen - y * aussen.dot(y)
	zz = zz.normalized() if zz.length() > 0.01 else y.cross(Vector3.RIGHT).normalized()
	var x := y.cross(zz).normalized()
	for q: Vector2 in [Vector2(-0.5, 0.5), Vector2(0.5, 0.5), Vector2(0.5, -0.5), Vector2(-0.5, -0.5)]:
		_bv.append(ort + x * q.x * gross + y * q.y * gross)
		_bn.append(zz)
		_bu.append(Vector2(q.x + 0.5, 0.5 - q.y))
		_b0.append_array([mitte.x, mitte.y, mitte.z, 0.0])
		_b1.append_array([ort.x, ort.y, ort.z, 0.0])


# ---- Materialien ------------------------------------------------------------------------------------------------------------
static func laub_stoff(farbe: Color, rauschen: Texture2D) -> ShaderMaterial:
	"""Material der Zweige wie bei den Hecken des Campingplatzes (baeume.gd _karten_mat); ohne Bild (Pi-Paket) null. farbe = Farbe der Hecke
	in der Bibliothek; die Zweige sind heller und wärmer, weil ein Teil im eigenen Schatten liegt (am Bild abgeglichen)"""
	if not ResourceLoader.exists(LIGUSTER):
		return null
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/baum_karten.gdshader")
	m.set_shader_parameter("netz", 1.0)
	m.set_shader_parameter("noise_tex", rauschen)
	m.set_shader_parameter("near_d", 400.0)
	m.set_shader_parameter("backlight_k", 0.15)
	m.set_shader_parameter("foto", 1.0)
	m.set_shader_parameter("foto_tex", load(LIGUSTER))
	m.set_shader_parameter("foto_ref", Color(0.1443, 0.1604, 0.0702).linear_to_srgb())
	var f := PackedColorArray()
	var s := PackedColorArray()
	var hell := Color(minf(farbe.r * 2.15, 1.0), minf(farbe.g * 1.70, 1.0), minf(farbe.b * 1.90, 1.0))
	for i in range(16):
		f.append(hell)
		s.append(Color(0, 0, 0, 0))
	m.set_shader_parameter("cols", f)
	m.set_shader_parameter("states", s)
	return m


static func blatt_stoff() -> StandardMaterial3D:
	"""dichtes Laub als kleines Bild aus dem Code (keine Datei, 0.6 m breit, schliesst ringsum an) für den Körper der Hecken: in der
	leichten Fassung allein, sonst hinter den Zweigen. Viel schneller als die Haus-Oberfläche, deren leichtes Muster grobe Klötzchen gäbe. Die Farbe kommt aus den Ecken"""
	if _blatt == null:
		var n := 128
		var b := Image.create(n, n, false, Image.FORMAT_RGB8)
		b.fill(Color(0.42, 0.44, 0.40))
		var z := RandomNumberGenerator.new()
		z.seed = 11
		for i in range(420):
			var m := Vector2(z.randf() * n, z.randf() * n)
			var d := Vector2.from_angle(z.randf() * TAU)
			var hell := lerpf(0.55, 1.0, float(i) / 420.0) * z.randf_range(0.82, 1.0)        # später gemalt = weiter vorn = heller
			var l := z.randf_range(5.0, 8.0)
			for y in range(-8, 9):
				for x in range(-8, 9):
					var q := Vector2(x, y)
					var u := q.dot(d) / l
					var v := q.dot(d.orthogonal()) / (l * 0.45)
					if u * u + absf(v) < 1.0:
						var s := hell * (0.88 if absf(v) < 0.16 else (1.0 if v > 0.0 else 0.93))
						b.set_pixel(posmod(int(m.x) + x, n), posmod(int(m.y) + y, n), Color(s, s, s * 0.9))
		b.generate_mipmaps()
		_blatt = StandardMaterial3D.new()
		_blatt.albedo_texture = ImageTexture.create_from_image(b)
		_blatt.albedo_color = Color(1.25, 1.25, 1.25)
		_blatt.uv1_scale = Vector3(1.0 / 0.6, 1.0 / 0.6, 1.0)
		_blatt.vertex_color_use_as_albedo = true
		_blatt.vertex_color_is_srgb = true
		_blatt.roughness = 0.9
	return _blatt


static func wasser_stoff() -> ShaderMaterial:
	if _wasser == null:
		_wasser = ShaderMaterial.new()
		_wasser.shader = load("res://shaders/park_wasser.gdshader")
	return _wasser


static func lampen_stoff() -> StandardMaterial3D:
	"""nur fürs Studio und als Vorgabe; im Spiel setzt der Einbau das gemeinsame Lampen-Material (scenes.gd glow_mat)"""
	if _lampe == null:
		_lampe = StandardMaterial3D.new()
		_lampe.albedo_color = Color("ffe2a8")
		_lampe.emission_enabled = true
		_lampe.emission = Color("ffe2a8")
		_lampe.emission_energy_multiplier = 0.0
	return _lampe


# ---- fertig -----------------------------------------------------------------------------------------------------------------
func dazu(o: RefCounted, t := Transform3D()) -> void:
	"""das Feste und die Scheiben eines anderen Netzes dazunehmen (gedreht und verschoben, nicht gestreckt)"""
	var d := Transform3D(t.basis, Vector3.ZERO)
	_v.append_array(t * (o._v as PackedVector3Array))
	_n.append_array(d * (o._n as PackedVector3Array))
	_u.append_array(o._u)
	_w.append_array(o._w)
	_c.append_array(o._c)
	_gv.append_array(t * (o._gv as PackedVector3Array))
	_gn.append_array(d * (o._gn as PackedVector3Array))


func zahl_dreiecke() -> int:
	return (_v.size() + _gv.size() + _lv.size() + _wv.size()) / 3 + _bv.size() / 2


func daten() -> Array:
	"""[haus, glas, laub, licht, wasser, blatt] als Flächen (oder null)"""
	var u := _u.duplicate()
	var w := _w.duplicate()
	for i in range(w.size()):                                   # wie bau_netz.gd: Bretter und Fliesen ohne verrauschte Zahl, Lack ohne Falze
		var art := int(w[i].x + 0.5) % 100
		if art == LACK:
			u[i] = Vector2.ZERO
		elif art == BRETTER or art == FLIESEN:
			var um := floorf(w[i].y * 50.0)
			u[i] += Vector2(um * 0.4, 0.0) if art == FLIESEN else Vector2(0.0, um * 0.17)
			w[i].y = 0.0
	var c := _c
	if RenderingServer.get_rendering_device() == null:            # Farben für die Kompatibilitäts-Grafik (Begründung: bau_netz.gd _farben)
		c = _c.duplicate()
		for i in range(c.size()):
			if int(w[i].x + 0.5) % 100 != FENSTER:
				c[i] = Color(pow(c[i].r, 0.4545), pow(c[i].g, 0.4545), pow(c[i].b, 0.4545))
	var leer := PackedVector2Array()
	if blattbild:
		return [null, null, _blaetter(), null, null, _flaeche(_v, _n, _c, _u, leer)]
	return [_flaeche(_v, _n, c, u, w), _flaeche(_gv, _gn, PackedColorArray(), leer, leer), _blaetter(),
			_flaeche(_lv, _ln, PackedColorArray(), leer, leer), _flaeche(_wv, _wn, _wc, _wu, _ws), null]


static func _flaeche(v: PackedVector3Array, n: PackedVector3Array, c: PackedColorArray, u: PackedVector2Array, w: PackedVector2Array) -> Variant:
	if v.is_empty():
		return null
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v
	arr[Mesh.ARRAY_NORMAL] = n
	if not c.is_empty():
		arr[Mesh.ARRAY_COLOR] = c
	if not u.is_empty():
		arr[Mesh.ARRAY_TEX_UV] = u
	if not w.is_empty():
		arr[Mesh.ARRAY_TEX_UV2] = w
	var st := SurfaceTool.new()
	st.create_from_arrays(arr)
	st.index()
	return st.commit_to_arrays()


func _blaetter() -> Variant:
	if _bv.is_empty():
		return null
	var ix := PackedInt32Array()
	for i in range(0, _bv.size(), 4):
		ix.append_array([i, i + 1, i + 2, i, i + 2, i + 3])
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = _bv
	arr[Mesh.ARRAY_NORMAL] = _bn
	arr[Mesh.ARRAY_TEX_UV] = _bu
	arr[Mesh.ARRAY_CUSTOM0] = _b0
	arr[Mesh.ARRAY_CUSTOM1] = _b1
	arr[Mesh.ARRAY_INDEX] = ix
	return arr


static func aus_daten(d: Array, laub: Material = null, licht: Material = null) -> ArrayMesh:
	"""ein Netz aus daten(); ohne laub-Material bleiben die Zweige weg (Pi-Paket ohne texturen/)"""
	var am := ArrayMesh.new()
	for i in range(6):
		if d[i] == null or (i == F_LAUB and laub == null):
			continue
		var art := 0
		if i == F_LAUB:
			art = (Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT) | (Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT)
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, d[i], [], {}, art)
		var mt: Material = [stoff(), glas(), laub, licht if licht != null else lampen_stoff(), wasser_stoff(), blatt_stoff()][i]
		am.surface_set_material(am.get_surface_count() - 1, mt)
	return am


func netz() -> ArrayMesh:
	return aus_daten(daten())
