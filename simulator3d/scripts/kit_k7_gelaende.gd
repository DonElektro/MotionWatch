extends RefCounted
## Kapitel 7 (Probestück, 22.12.2026): das Gelände des verwinkelten Tals – nur Rechnung, kein Bild (das baut kit_k7_welt.gd).
## Eigene kleine Welt statt des Rasters von Kapitel 6: ein SCHLAUCH entlang eines Weges, gespeichert in Kacheln von 32 m nur
## dort, wo das Tal ist. Darum kostet Länge fast nichts (3 km × ~90 m statt 1,4 × 2 km Fläche) und der Weg darf irgendwohin
## gehen (Tal-Koordinaten wie bergtal.gd: x = Osten, z = Süden, y = m ü. M. − 1500); keine Grenzen X0 / X1 / Z0 / Z1.
## Kern ist D(x, z) = Abstand zur Felswand in m (> 0 im Tal, < 0 im Fels):
##   Kreise entlang ACHSE (halbe Breite je Punkt) ∪ LICHTUNGEN ∪ NISCHEN − NASEN (Felsnasen, Felsblöcke), dazu Rauschen.
## Die Wand steht genau auf der Linie D = 0 (waende(): Linien aus dem 1-m-Raster) – dadurch sind Nischen, Gabelungen und
## freistehende Felsen kein Sonderfall. hoehe(x, z) = Talboden, im Fels steil hinauf (Figur, Maggie und Kamera kommen nicht durch).

const Bt = preload("res://scripts/bergtal.gd")

const K := 32                          # tile (m), 1-m cells
# the axis of the valley: [x, z, half width, height of the floor, height of the walls]. Sketch 3 (k7_weg.json) ± 30 m, with
# more bends than the sketch line (every 40–60 m, Entscheide «Breite»)
const ACHSE := [
	[-1404.0, 884.0, 1.35, 683.6, 10.0], [-1406.5, 893.0, 1.3, 683.5, 10.0], [-1403.0, 902.0, 1.35, 683.4, 11.0],
	[-1406.5, 910.0, 1.7, 683.2, 13.0], [-1412.0, 916.0, 5.0, 682.4, 16.0], [-1422.0, 923.0, 8.5, 680.6, 18.0],
	[-1438.0, 928.0, 10.5, 679.9, 21.0], [-1452.0, 919.0, 9.0, 679.4, 20.0], [-1457.0, 902.0, 8.0, 679.0, 18.0],
	[-1470.0, 888.0, 9.5, 678.5, 21.0], [-1488.0, 887.0, 8.5, 678.0, 22.0], [-1500.0, 900.0, 8.0, 677.6, 19.0],
	[-1504.0, 920.0, 8.0, 677.2, 18.0], [-1519.0, 935.0, 9.5, 676.8, 20.0], [-1543.0, 934.0, 15.5, 676.5, 21.0],
	[-1563.0, 923.0, 10.0, 676.1, 20.0], [-1571.0, 904.0, 8.5, 675.6, 19.0], [-1562.0, 886.0, 8.0, 675.2, 19.0],
	[-1547.0, 874.0, 7.0, 674.8, 18.0]]
const SPALT_S := 29.0                  # up to here the dark passage (m along the axis)
const DACH_S := [2.0, 23.5]            # the roof over it
const WIESE_C := Vector2(-1543.0, 934.0)
# side places: chains of [x, z, half width, floor above the valley floor there]
const NISCHEN := [
	[[-1463.0, 891.0, 4.5, 0.0], [-1459.0, 880.0, 2.5, 0.5], [-1452.5, 873.0, 3.2, 0.9], [-1445.0, 871.0, 5.2, 1.0]]]
# rock noses and free blocks: [x, z, r] or a chain of them (taken out of the free ground)
const NASEN := [[-1428.0, 912.0, 5.5], [-1467.0, 905.0, 8.0], [-1447.0, 903.0, 5.0], [-1478.0, 877.0, 4.5], [-1488.5, 904.0, 8.0],
		[-1514.0, 911.0, 8.0], [-1498.0, 934.0, 5.5], [-1525.0, 920.5, 6.5], [-1553.0, 913.5, 6.5], [-1580.0, 911.0, 4.5], [-1561.0, 899.0, 4.5]]
# the stream: distance from the axis (− = left, going on), by s; the trail likewise
const BACH_Q := [[52.0, -8.5], [60.0, -6.0], [75.0, -4.6], [95.0, -4.2], [112.0, -3.2], [128.0, -3.0], [145.0, -4.2], [165.0, -5.0],
		[185.0, -7.5], [200.0, -6.0], [215.0, -4.0], [240.0, -3.4], [280.0, -3.0]]
const PFAD_Q := [[0.0, 0.0], [30.0, 0.0], [45.0, 1.5], [60.0, 2.5], [80.0, 2.8], [100.0, 2.4], [120.0, 2.8], [150.0, 2.2], [180.0, 3.5],
		[210.0, 2.5], [240.0, 2.5], [280.0, 1.5]]
const BACH_W := 1.35                   # half width of the water
const WAND_K := 0.68                    # height of the walls in the valley (22.12.2026, first pictures: no sky to be seen)
const SONNE := Vector2(0.96, 0.28)     # towards the morning sun (x, z): the walls on that side are lower, the light comes in

static var pts := PackedVector2Array()  # the axis, every metre
static var ss := PackedFloat32Array()   # s at each point
static var ws := PackedFloat32Array()   # half width
static var ys := PackedFloat32Array()   # floor
static var hs := PackedFloat32Array()   # wall height
static var kreise: Array = []           # [p, r, floor y, wall height, s] - all discs (axis, side places)
static var _grid := {}                  # Vector2i (16 m) -> indices of discs near it
static var _kach := {}                  # Vector2i (32 m) -> [D, floor] PackedFloat32Array (K + 1)²
static var bach := PackedVector2Array()
static var bach_y := PackedFloat32Array()
static var pfad := PackedVector2Array()
static var _bgrid := {}                 # Vector2i (8 m) -> indices of the stream within 8 … 16 m
static var _n1: FastNoiseLite
static var _n2: FastNoiseLite
static var gen_ms := 0


static func _tab(t: Array, x: float) -> float:
	if x <= float(t[0][0]):
		return float(t[0][1])
	for i in range(t.size() - 1):
		if x <= float(t[i + 1][0]):
			return lerpf(float(t[i][1]), float(t[i + 1][1]), smoothstep(0.0, 1.0, (x - float(t[i][0])) / (float(t[i + 1][0]) - float(t[i][0]))))
	return float(t[-1][1])


static func _cr(a: float, b: float, c: float, d: float, t: float) -> float:
	return 0.5 * (2.0 * b + (c - a) * t + (2.0 * a - 5.0 * b + 4.0 * c - d) * t * t + (3.0 * b - a - 3.0 * c + d) * t * t * t)


static func _linie(L: Array, step: float) -> Array:
	"""a smooth curve (Catmull-Rom) through the points of L, the other values blended: [[x, z, …], …] every step m"""
	var roh := []
	for i in range(L.size() - 1):
		var p0: Array = L[maxi(i - 1, 0)]
		var p1: Array = L[i]
		var p2: Array = L[i + 1]
		var p3: Array = L[mini(i + 2, L.size() - 1)]
		var n := maxi(4, int(Vector2(p1[0], p1[1]).distance_to(Vector2(p2[0], p2[1])) * 4.0))
		for k in range(n):
			var t := float(k) / n
			var e := [_cr(p0[0], p1[0], p2[0], p3[0], t), _cr(p0[1], p1[1], p2[1], p3[1], t)]
			for v in range(2, p1.size()):
				e.append(lerpf(float(p1[v]), float(p2[v]), smoothstep(0.0, 1.0, t)))
			roh.append(e)
	roh.append(L[-1].duplicate())
	var out := [roh[0]]
	for e in roh:
		if Vector2(e[0], e[1]).distance_to(Vector2(out[-1][0], out[-1][1])) >= step:
			out.append(e)
	return out


static func generate() -> void:
	if not pts.is_empty():
		return
	var t0 := Time.get_ticks_msec()
	_n1 = FastNoiseLite.new()
	_n1.seed = 707
	_n1.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	_n1.frequency = 1.0 / 22.0
	_n1.fractal_octaves = 3
	_n2 = FastNoiseLite.new()
	_n2.seed = 71
	_n2.frequency = 1.0 / 6.0
	_n2.fractal_octaves = 2
	var acc := 0.0
	for e in _linie(ACHSE, 1.0):
		var p := Vector2(e[0], e[1])
		if not pts.is_empty():
			acc += p.distance_to(pts[-1])
		pts.append(p)
		ss.append(acc)
		ws.append(e[2])
		ys.append(e[3])
		hs.append(e[4])
		if pts.size() % 2 == 1:
			kreise.append([p, float(e[2]), float(e[3]), float(e[4]), acc])
	for L in NISCHEN:
		var i0 := naechst(Vector2(L[0][0], L[0][1]))
		for e in _linie(L, 2.0):
			kreise.append([Vector2(e[0], e[1]), float(e[2]), ys[i0] + float(e[3]), hs[i0] * 0.6, ss[i0]])
	for i in range(kreise.size()):
		var p: Vector2 = kreise[i][0]
		for a in range(int(floor((p.x - 48.0) / 16.0)), int(floor((p.x + 48.0) / 16.0)) + 1):
			for b in range(int(floor((p.y - 48.0) / 16.0)), int(floor((p.y + 48.0) / 16.0)) + 1):
				var key := Vector2i(a, b)
				if not _grid.has(key):
					_grid[key] = PackedInt32Array()
				_grid[key].append(i)
	for k in range(pts.size()):
		var q := quer(k)
		pfad.append(pts[k] + q * _tab(PFAD_Q, ss[k]))
		if ss[k] >= float(BACH_Q[0][0]):
			bach.append(pts[k] + q * (_tab(BACH_Q, ss[k]) + 0.9 * sin(ss[k] * 0.21) + 0.4 * sin(ss[k] * 0.53)))
			bach_y.append(ys[k] - 0.32)
	for k in range(1, bach_y.size()):                       # water never runs uphill
		bach_y[k] = minf(bach_y[k], bach_y[k - 1] - 0.004)
	for k in range(bach.size()):
		var c := Vector2i(int(floor(bach[k].x / 8.0)), int(floor(bach[k].y / 8.0)))
		for a in range(-1, 2):
			for b in range(-1, 2):
				if not _bgrid.has(c + Vector2i(a, b)):
					_bgrid[c + Vector2i(a, b)] = PackedInt32Array()
				_bgrid[c + Vector2i(a, b)].append(k)
	gen_ms = Time.get_ticks_msec() - t0


static func quer(k: int) -> Vector2:
	"""to the right (going on) at point k of the axis"""
	var d := (pts[mini(k + 2, pts.size() - 1)] - pts[maxi(k - 2, 0)]).normalized()
	return Vector2(-d.y, d.x)


static func naechst(p: Vector2) -> int:
	var b := 0
	var bd := INF
	for i in range(pts.size()):
		var d := p.distance_squared_to(pts[i])
		if d < bd:
			bd = d
			b = i
	return b


static func s_bei(p: Vector2) -> float:
	return ss[naechst(p)] if not pts.is_empty() else 0.0


static func laenge() -> float:
	return ss[-1]


static func punkt(s: float, q := 0.0) -> Vector2:
	"""the point at s m along the axis, q m to the right"""
	var k := clampi(int(round(s / maxf(laenge(), 1.0) * (pts.size() - 1))), 0, pts.size() - 1)
	while k > 0 and ss[k] > s:
		k -= 1
	while k < pts.size() - 1 and ss[k + 1] <= s:
		k += 1
	return pts[k] + quer(k) * q


static func _form(p: Vector2) -> Array:
	"""[D, floor y, wall height, s] at a point, from the discs near it ([-60, …] far away)"""
	var idx = _grid.get(Vector2i(int(floor(p.x / 16.0)), int(floor(p.y / 16.0))), null)
	if idx == null:
		return [-60.0, 680.0, 12.0, 0.0]
	var best := -INF
	var bi := 0
	var vs := PackedFloat32Array()
	vs.resize(idx.size())
	var o := 0
	for i in idx:
		var kr: Array = kreise[i]
		var v: float = kr[1] - p.distance_to(kr[0])
		vs[o] = v
		o += 1
		if v > best:
			best = v
			bi = i
	var wsum := 0.0
	var y := 0.0
	var h := 0.0
	for k in range(vs.size()):
		if best - vs[k] < 7.0:
			var kr: Array = kreise[idx[k]]
			var w := exp((vs[k] - best) / 1.6)
			wsum += w
			y += kr[2] * w
			h += kr[3] * w
	y /= wsum
	h /= wsum
	var breit := float(kreise[bi][1])
	var D := best
	var am := clampf((breit - 1.5) / 6.0, 0.0, 1.0)            # the narrow passage keeps its width
	D += am * (_n1.get_noise_2dv(p) * 3.2 + _n2.get_noise_2dv(p) * 0.8)
	for n in NASEN:
		if absf(p.x - n[0]) > 14.0 or absf(p.y - n[1]) > 14.0:
			continue
		var a := p.distance_to(Vector2(n[0], n[1])) - float(n[2]) + _n2.get_noise_2dv(p) * 1.1
		var k := clampf(0.5 + 0.5 * (a - D) / 1.6, 0.0, 1.0)      # smooth minimum: noses grow out of the wall
		D = lerpf(a, D, k) - 1.6 * k * (1.0 - k)
	return [D, y, h, float(kreise[bi][4]), kreise[bi][0]]


static func _boden(p: Vector2, D: float, y: float, s: float) -> float:
	"""the walkable floor: gentle bumps, a bank of soil and scree at the foot of the walls, the bed of the stream"""
	var am := smoothstep(SPALT_S - 2.0, SPALT_S + 14.0, s)
	var h := y + am * (_n1.get_noise_2d(p.x * 1.3 + 50.0, p.y * 1.3) * 0.75 + _n2.get_noise_2d(p.x * 0.8, p.y * 0.8 + 9.0) * 0.14)
	var u := 1.0 - clampf(D / 4.5, 0.0, 1.0)
	h += am * 1.25 * u * u
	var b := bach_bei(p)
	if b.x < 5.0:
		var bett := b.y - 0.38 + 0.12 * _n2.get_noise_2dv(p * 2.0)
		h = lerpf(minf(h, bett), h, smoothstep(BACH_W * 0.75, BACH_W + 1.9, b.x))
	return h


static func bach_bei(p: Vector2) -> Vector2:
	"""(distance to the middle of the stream, level of the water there)"""
	var bd := INF
	var bi := 0
	for i in _bgrid.get(Vector2i(int(floor(p.x / 8.0)), int(floor(p.y / 8.0))), []):
		var d := p.distance_squared_to(bach[i])
		if d < bd:
			bd = d
			bi = i
	return Vector2(sqrt(bd), bach_y[bi] if bach_y.size() > 0 else 0.0)


static func pfad_d(p: Vector2) -> float:
	var bd := INF
	for q in pfad:
		bd = minf(bd, p.distance_squared_to(q))
	return sqrt(bd)


static func _werte(p: Vector2) -> Array:
	"""[D, floor, wall height, s] at a point"""
	var f := _form(p)
	var D: float = f[0]
	var b: float = _boden(p, maxf(D, 0.0), f[1], f[3]) if D > -6.0 else float(f[1]) + 1.2
	var h: float = f[2]
	if f.size() > 4:
		var weg := (p - (f[4] as Vector2)).normalized()
		h += _n1.get_noise_2d(p.x * 0.55, p.y * 0.55 + 300.0) * 7.0
		h -= 7.0 * maxf(0.0, weg.dot(SONNE.normalized())) * smoothstep(40.0, 60.0, float(f[3])) * smoothstep(-22.0, -10.0, D)
	h *= lerpf(1.0, WAND_K, smoothstep(SPALT_S - 6.0, SPALT_S + 16.0, float(f[3])))   # sky over the walls also from the follow camera
	return [D, b, maxf(8.0, h), f[3]]


static func kachel(key: Vector2i) -> Array:
	"""the 32-m tile: [D, floor, wall height, s] in a (K + 1)² raster - computed when somebody first asks, then kept"""
	if _kach.has(key):
		return _kach[key]
	var n := K + 1
	var A := PackedFloat32Array()
	var B := PackedFloat32Array()
	var C := PackedFloat32Array()
	var S := PackedFloat32Array()
	A.resize(n * n)
	B.resize(n * n)
	C.resize(n * n)
	S.resize(n * n)
	# first a 4-m raster; deep in the rock (nobody goes there) that is enough
	var m := K / 4 + 1
	var gr := []
	for j in range(m):
		for i in range(m):
			gr.append(_werte(Vector2(key.x * K + i * 4, key.y * K + j * 4)))
	for j in range(n):
		for i in range(n):
			var gi := mini(i / 4, m - 2)
			var gj := mini(j / 4, m - 2)
			var a: Array = gr[gj * m + gi]
			var b: Array = gr[gj * m + gi + 1]
			var c: Array = gr[gj * m + m + gi]
			var d: Array = gr[gj * m + m + gi + 1]
			var o := j * n + i
			var e: Array
			if maxf(maxf(a[0], b[0]), maxf(c[0], d[0])) < -9.0:
				var u := (i - gi * 4) * 0.25
				var v := (j - gj * 4) * 0.25
				e = []
				for q in range(4):
					e.append(lerpf(lerpf(a[q], b[q], u), lerpf(c[q], d[q], u), v))
			else:
				e = _werte(Vector2(key.x * K + i, key.y * K + j))
			A[o] = e[0]
			B[o] = e[1]
			C[o] = e[2]
			S[o] = e[3]
	_kach[key] = [A, B, C, S]
	return _kach[key]


static func wert(x: float, z: float, was: int) -> float:
	"""bilinear from the tiles: was 0 = D, 1 = floor, 2 = wall height, 3 = s"""
	var i := int(floor(x))
	var j := int(floor(z))
	var kx := floori(x / K)
	var kz := floori(z / K)
	var T: PackedFloat32Array = kachel(Vector2i(kx, kz))[was]
	var o := (j - kz * K) * (K + 1) + (i - kx * K)
	var u := x - i
	var v := z - j
	return lerpf(lerpf(T[o], T[o + 1], u), lerpf(T[o + K + 1], T[o + K + 2], u), v)


static func nah(x: float, z: float) -> bool:
	"""is there anything of this valley round the point?"""
	return _grid.has(Vector2i(int(floor(x / 16.0)), int(floor(z / 16.0))))


static func abstand(x: float, z: float) -> float:
	return wert(x, z, 0) if nah(x, z) else -60.0


static func boden(x: float, z: float) -> float:
	return wert(x, z, 1)


static func hoehe(x: float, z: float) -> float:
	"""what one stands on (figure, Maggie, camera): the floor, in the rock steeply up to the top of the wall"""
	if not nah(x, z):
		return 700.0
	var D := wert(x, z, 0)
	var h := wert(x, z, 1)
	if D < 0.25:
		h += minf((0.25 - D) * 7.0, wert(x, z, 2) + 0.35 * maxf(-D - 4.0, 0.0))
	return h


static func grad_d(p: Vector2, r := 1.5) -> Vector2:
	var g := Vector2(abstand(p.x + r, p.y) - abstand(p.x - r, p.y), abstand(p.x, p.y + r) - abstand(p.x, p.y - r))
	return g.normalized() if g.length() > 0.0001 else Vector2(0, 1)


static func bereich() -> Rect2i:
	"""the tiles that hold the valley (32-m tiles)"""
	var r := Rect2(pts[0], Vector2.ZERO)
	for kr in kreise:
		r = r.expand(kr[0])
	r = r.grow(56.0)
	return Rect2i(int(floor(r.position.x / K)), int(floor(r.position.y / K)), int(ceil(r.size.x / K)) + 1, int(ceil(r.size.y / K)) + 1)


static func waende(ds: float) -> Array:
	"""the foot of the walls: closed lines D = 0 out of the 1-m raster (marching squares), smoothed, a point every ds m; the
	valley lies on the left of the line. Returns PackedVector2Array …"""
	var nxt := {}
	var pos := {}
	var R := bereich()
	for kz in range(R.position.y, R.end.y):
		for kx in range(R.position.x, R.end.x):
			var key := Vector2i(kx, kz)
			if not nah((kx + 0.5) * K, (kz + 0.5) * K):
				continue
			var A: PackedFloat32Array = kachel(key)[0]
			for j in range(K):
				for i in range(K):
					var o := j * (K + 1) + i
					var v := [A[o], A[o + 1], A[o + K + 2], A[o + K + 1]]
					var c := (1 if v[0] > 0.0 else 0) | (2 if v[1] > 0.0 else 0) | (4 if v[2] > 0.0 else 0) | (8 if v[3] > 0.0 else 0)
					if c == 0 or c == 15:
						continue
					var x := kx * K + i
					var z := kz * K + j
					# edges of the cell: 0 top (x, z)-(x+1, z), 1 right, 2 bottom, 3 left; ids shared with the neighbours
					var eid := [Vector3i(x, z, 0), Vector3i(x + 1, z, 1), Vector3i(x, z + 1, 0), Vector3i(x, z, 1)]
					var ep := [Vector2(x + v[0] / (v[0] - v[1]) if v[0] != v[1] else x + 0.5, z), Vector2(x + 1, z + v[1] / (v[1] - v[2]) if v[1] != v[2] else z + 0.5),
							Vector2(x + v[3] / (v[3] - v[2]) if v[3] != v[2] else x + 0.5, z + 1), Vector2(x, z + v[0] / (v[0] - v[3]) if v[0] != v[3] else z + 0.5)]
					var seg: Array = {1: [[3, 0]], 2: [[0, 1]], 4: [[1, 2]], 8: [[2, 3]], 3: [[3, 1]], 6: [[0, 2]], 12: [[1, 3]], 9: [[2, 0]],
							14: [[0, 3]], 13: [[1, 0]], 11: [[2, 1]], 7: [[3, 2]], 5: [[3, 0], [1, 2]], 10: [[0, 1], [2, 3]]}[c]
					for sg in seg:
						nxt[eid[sg[0]]] = eid[sg[1]]
						pos[eid[sg[0]]] = ep[sg[0]]
						pos[eid[sg[1]]] = ep[sg[1]]
	var out := []
	while not nxt.is_empty():
		var a = nxt.keys()[0]
		var L := PackedVector2Array()
		var e = a
		while nxt.has(e):
			L.append(pos[e])
			var f = nxt[e]
			nxt.erase(e)
			e = f
		if L.size() < 8:
			continue
		for _r in range(2):
			var M := L.duplicate()
			for i in range(L.size()):
				M[i] = L[i] * 0.5 + (L[(i + 1) % L.size()] + L[(i - 1 + L.size()) % L.size()]) * 0.25
			L = M
		var g := 0.0
		for i in range(L.size()):
			g += L[i].distance_to(L[(i + 1) % L.size()])
		var n := maxi(8, int(round(g / ds)))
		var st := g / n
		var Q := PackedVector2Array()
		var rest := 0.0
		for i in range(L.size()):
			var p := L[i]
			var q := L[(i + 1) % L.size()]
			var l := p.distance_to(q)
			while rest < l and Q.size() < n:
				Q.append(p.lerp(q, rest / maxf(l, 0.0001)))
				rest += st
			rest -= l
		out.append(Q)
	return out


static func strahl(p: Vector2, d: Vector2, maxl := 200.0) -> float:
	"""how far one sees from p in the direction d until a wall (m)"""
	var t := 0.0
	while t < maxl:
		var D := abstand(p.x + d.x * t, p.y + d.y * t)
		if D <= 0.0:
			return t
		t += clampf(D * 0.7, 0.4, 6.0)
	return maxl


static func info() -> Dictionary:
	return {"gen_ms": gen_ms, "laenge": snappedf(laenge(), 0.1), "kacheln": _kach.size()}
