extends RefCounted
## Roboter-Labor «Vierbeiner Pro», Schritt 2: Klettern (Besitzer 23.12.2026, 21:18). Kein Takt wie beim Gehen, sondern Tritt für
## Tritt, immer im Gleichgewicht: Gewicht über drei Füsse, der vierte sucht sich eine flache Trittfläche (nie auf einer Kante), hebt
## über das Hindernis, setzt ab. Alles ist in der Welt verankert: die Füsse bleiben, wo sie stehen, der Körper bewegt sich dazwischen.
## Höhe und Neigung des Körpers folgen aus der Reichweite aller Beine und daraus, dass der Bauch über den Boden kommt.
## Geht ein Tritt nicht (zu hoch, zu weit, keine Fläche), bleibt er stehen und sagt warum (grund) - er mogelt nicht.
## Grenze, gemessen 24.12.2026 mit verschiedenen Anläufen: 20 cm 6 von 6, 24 cm 15 von 16 (einmal blieb er stehen), 28 cm rund 19
## von 24 (sonst meist stehen geblieben, einmal umgefallen). Höher als STUFE_MAX versucht er nicht: den Beinen fehlt die Länge.

const ANZ = preload("res://scripts/roboter_anzeige.gd")
const REICH_MAX := 0.422               # m Hüfte bis Knöchel (gestreckt 45 cm)
const REICH_MIN := 0.085
const SOHLE := 0.046                   # m um den Knöchel muss es flach sein
const SCHRITT := 0.10                  # m vor der Mittellage setzt er den Fuss
const STUFE_SICHER := 0.24
const STUFE_MAX := 0.285                # m höher (tiefer) als der Fuss jetzt steht: mehr probiert er gar nicht
const RAND := 0.045                    # m Kipp-Reserve im Dreieck der stehenden Füsse
const FOLGE := [[1, -1], [0, -1], [1, 1], [0, 1]]      # hinten links, vorne links, hinten rechts, vorne rechts

var m
var b                                  # roboter_pro_bewegung.gd
var an := false
var teil := ""                         # last | hub | halt
var t := 0.0
var fuss := {}                         # leg id -> Vector3 (ankle, world)
var c := Vector3.ZERO                  # wanted middle of the body (world)
var nick := 0.0
var kurs := 0.0
var _c0 := Vector3.ZERO
var _n0 := 0.0
var _c1 := Vector3.ZERO
var _n1 := 0.0
var _c2 := Vector3.ZERO
var _n2 := 0.0
var _last := Vector3.ZERO              # where the centre of mass has to be (x, z)
var _korr := Vector3.ZERO
var _dauer := 0.5
var _k := 0                            # index in FOLGE
var _bein := ""
var _p0 := Vector3.ZERO
var _p1 := Vector3.ZERO
var _hoch := 0.0
var _versatz := Vector3.ZERO           # centre of mass − middle of the body, smoothed
var grund := ""                        # why it does not go on ("" = all well)
var spur := false
var _fehl := 0
var _profile := {}                     # ground under the body for one place (only while one step is planned)
var _luft := 0.03                      # m between a leg and the edge of a step (first with room, then tighter)
var _eng := 0                          # so many steps the tighter room still holds
var _zurueck := false
var _versuch := []
var _vorher := []
var tritte := 0
var zu_hoch := 0.0                     # m: the step he saw but does not try
var hoechste := 0.0                    # m: highest single step up it has made (display, tests)
var _warte := 0.0
var _nein := {}                        # leg id -> refusals in a row since its last step
var _fest := ""                        # this leg is left behind in a ditch: the other pair comes back towards it until it gets out
var _fest_n := 0


func start() -> void:
	an = true
	teil = "halt"
	grund = ""
	t = 0.0
	var bx: Transform3D = m.body_xf()
	c = bx.origin
	nick = asin(clampf(bx.basis.x.y, -1.0, 1.0))
	kurs = atan2(-bx.basis.x.z, bx.basis.x.x)
	for i in range(2):
		for s in [-1, 1]:
			var p: Vector3 = m.knoechel(i, s)
			if not m.foot_contact(i, s):                    # (was just in the air: it stands where it is above the ground)
				var h := _boden(p, p.y)
				if h > -90.0:
					p.y = h + float(m.u("fuss_hoehe"))
			fuss[b.bein(i, s)] = p
	_versatz = m.com() - c
	_k = 0
	_luft = 0.03
	_eng = 0
	_zurueck = false
	_fehl = 0
	_nein = {}
	_fest = ""


func ende() -> void:
	an = false


func verschoben(d: Vector3) -> void:
	for k in fuss:
		fuss[k] += d
	for n in ["c", "_c0", "_c1", "_c2", "_p0", "_p1", "_last"]:
		set(n, get(n) + d)
	_hoch += d.y


func _lvl() -> Basis:
	return Basis(Vector3.UP, kurs)


func _boden(p: Vector3, von: float) -> float:
	return b._ground_at(p, von, -99.0)


func _s(q: int) -> int:
	return int(q * b.lage)


# ---- Trittfläche suchen ---------------------------------------------------------------------------------------------------------
func _flach(p: Vector3, von: float) -> float:
	"""height of the ground under the sole if it is flat there (± 1.2 cm to a plane), else −99"""
	var h := _boden(p, von)
	if h < -90.0:
		return -99.0
	var r := []
	for k in range(8):
		var d := Vector2.from_angle(TAU * k / 8.0) * SOHLE
		var g := _boden(p + Vector3(d.x, 0, d.y), von)
		if g < -90.0:
			return -99.0
		r.append(g)
	for k in range(4):                                     # opposite points: their middle has to be the middle
		if absf((r[k] + r[k + 4]) * 0.5 - h) > 0.012 or absf(r[k] - r[k + 4]) > 0.055:
			return -99.0
	return h


func _mitte() -> Vector3:
	var s := Vector3.ZERO
	for k in fuss:
		s += fuss[k]
	return s / 4.0


func _tritte(i: int, q: int, weg: Vector2) -> Array:
	"""the places for this foot (ankle, world), best first"""
	var l := _lvl()
	var id: String = b.bein(i, _s(q))
	var mi := _mitte()
	var v := weg.normalized() if weg.length() > 0.01 else Vector2.ZERO
	var nom: Vector3 = mi + l * Vector3(m.leg_x(i) + v.x * SCHRITT, 0, q * b.stand_z() + v.y * SCHRITT)
	var von := c.y + 0.22
	var jetzt: Vector3 = fuss[id]
	var holen: bool = _fest != "" and i != int(_fest.left(1))
	if holen:                                               # back towards the leg that is left behind, but not onto the foot behind him
		var v0 := l * Vector3(v.x, 0, v.y)
		var ab: float = maxf((fuss[_fest] as Vector3).dot(v0) + absf(m.leg_x(0) * 2.0) + 0.04, (fuss[id.replace(str(i), str(1 - i))] as Vector3).dot(v0) + 0.22)
		nom += v0 * (ab - nom.dot(v0))
	var liste := []
	var hinten := Vector3.ZERO                              # the other pair: do not run away from it (else its legs get too short)
	for s2 in [-1, 1]:
		hinten += (fuss[b.bein(1 - i, s2)] as Vector3) * 0.5
	var v3 := l * Vector3(v.x, 0, v.y)
	var weitest: float = (hinten - l * Vector3(m.leg_x(1 - i), 0, 0) + l * Vector3(m.leg_x(i), 0, 0)).dot(v3) + 0.20
	for a in range(-20, 13):
		for z in [0.0, 0.03, -0.03]:
			var o := a * 0.015
			var p: Vector3 = nom + l * (Vector3(v.x, 0, v.y) * o + Vector3(-v.y, 0, v.x) * float(z))
			var vor := (p - jetzt).dot(l * Vector3(v.x, 0, v.y))
			if holen and vor > -0.03:
				continue
			if v != Vector2.ZERO and (vor < (-0.20 if holen or _zurueck else 0.03) or absf(vor) < 0.03 or p.dot(v3) > weitest):
				continue
			var h := _flach(p, von)
			if h < -90.0:
				continue
			var y: float = h + float(m.u("fuss_hoehe"))
			if absf(y - jetzt.y) > STUFE_MAX:
				zu_hoch = maxf(zu_hoch, absf(y - jetzt.y))
				continue
			# (rather over a ditch than down into it: a lower place only when there is no other)
			liste.append([absf(o) + absf(z) * 0.5 + 1.5 * maxf(0.0, jetzt.y - y - 0.05), Vector3(p.x, y, p.z)])
	liste.sort_custom(func(x, y): return x[0] < y[0])
	return liste.map(func(e): return e[1])


# ---- Körper --------------------------------------------------------------------------------------------------------------------------
func _haltung(ziel: Vector3, ohne := "") -> Array:
	"""[middle of the body, pitch, problem] for this place (x, z of the centre of mass) and the feet as planned"""
	var l := _lvl()
	var xz: Vector3 = ziel - Vector3(_versatz.x, 0, _versatz.z)
	var h := [0.0, 0.0]
	var lo := [0.0, 0.0]
	var hi := [0.0, 0.0]
	var oben := [-9.0, -9.0]
	var tief: float = REICH_MAX
	for i in range(2):
		var su := 0.0
		lo[i] = 1.0e9
		hi[i] = -1.0e9
		for q in [-1, 1]:
			var id: String = b.bein(i, _s(q))
			var f: Vector3 = fuss[id]
			var hp: Vector3 = xz + l * Vector3(m.leg_x(i), 0, q * float(m.u("huefte_z")))
			var quer := Vector2(f.x - hp.x, f.z - hp.z)
			var weit := maxf(0.0, quer.length_squared() - pow(float(m.u("huefte_versatz")), 2.0))
			lo[i] = minf(lo[i], f.y + sqrt(maxf(0.0, tief * tief - weit)))
			hi[i] = maxf(hi[i], f.y + sqrt(maxf(0.0, REICH_MIN * REICH_MIN - weit)))
			su += f.y * 0.5
			oben[i] = maxf(oben[i], f.y)
		h[i] = su + 0.33
	var d: float = h[0] - h[1]
	var L: float = m.leg_x(0) * 2.0
	for i in range(2):
		if hi[i] > lo[i] + 0.002:
			return [Vector3(xz.x, (lo[0] + lo[1]) * 0.5, xz.z), atan2(lo[0] - lo[1], L), "weit", 9.0]
	# the ground under the body once, then the best pair of hip heights: belly free, little pitch, legs in the middle of their reach
	var profil: Array = _profile.get(xz, [])
	if profil.is_empty():
		for k in range(-7, 8):
			var g := -99.0
			for z in [-0.09, 0.0, 0.09]:
				g = maxf(g, _boden(xz + l * Vector3(k * 0.05, 0, z), c.y + 0.10))
			profil.append(g)
		_profile[xz] = profil
	var bw := 1.0e9
	var bh := h
	for u in range(9):
		var hf: float = lerpf(hi[0], lo[0], u / 8.0)
		for v in range(9):
			var hr: float = lerpf(hi[1], lo[1], v / 8.0)
			var frei := 1.0
			for k in range(-7, 8):
				frei = minf(frei, lerpf(hr, hf, (k * 0.05 + L * 0.5) / L) - float(m.u("halbe_hoehe")) - float(profil[k + 7]))
			var w: float = maxf(0.0, 0.03 - frei) * 100.0 + absf(hf - hr) * 0.3 + absf(hf - h[0] + 0.2 * d) * 0.5 + absf(hr - h[1] - 0.2 * d) * 0.5
			w += (maxf(0.0, 0.27 - hf + oben[0]) + maxf(0.0, 0.27 - hr + oben[1])) * 3.0      # (folded legs: the knees would hit the edge)
			w += maxf(0.0, hf - lo[0] + 0.02) * 2.0 + maxf(0.0, hr - lo[1] + 0.02) * 2.0
			if w < bw:
				bw = w
				bh = [hf, hr]
	return [Vector3(xz.x, (bh[0] + bh[1]) * 0.5, xz.z), atan2(bh[0] - bh[1], L), "bauch" if bw >= 1.0 else "", bw]


func _beine_frei(h: Array, ohne: String) -> bool:
	"""no thigh or shank inside the ground (the edge of a step) in this attitude"""
	var B := _lvl() * Basis(Vector3.BACK, float(h[1])) * Basis(Vector3.RIGHT, 0.0 if b.lage > 0.0 else PI)
	var xf := Transform3D(B, h[0])
	for i in range(2):
		for s in [-1, 1]:
			var id: String = b.bein(i, s)
			if id == ohne:
				continue
			var a: Vector3 = xf.affine_inverse() * (fuss[id] as Vector3)
			var w: Array = b.bein_ik(i, s, a)
			var hu: Vector3 = xf * m.hip(i, s)
			var kn: Vector3 = xf * b.knie_punkt(i, s, w[0], w[1])
			for p in [hu.lerp(kn, 0.55), hu.lerp(kn, 0.8), kn, kn.lerp(fuss[id], 0.17), kn.lerp(fuss[id], 0.33), kn.lerp(fuss[id], 0.5), kn.lerp(fuss[id], 0.66), kn.lerp(fuss[id], 0.82)]:
				if _boden(p, c.y + 0.12) > p.y - _luft:
					return false
	return true


func _last_ziel(ohne: String, wunsch: Vector3) -> Vector3:
	"""the place for the centre of mass: as near as possible to the wish, but RAND inside the triangle of the other three feet"""
	var pts := PackedVector2Array()
	var mi := Vector2.ZERO
	for k in fuss:
		if k != ohne:
			pts.append(Vector2(fuss[k].x, fuss[k].z))
			mi += Vector2(fuss[k].x, fuss[k].z) / 3.0
	var hu := ANZ.hull(pts)
	# incentre: the safest point
	var A: Vector2 = pts[0]
	var B: Vector2 = pts[1]
	var C: Vector2 = pts[2]
	var a := B.distance_to(C)
	var bb := A.distance_to(C)
	var cc := A.distance_to(B)
	var ic := (A * a + B * bb + C * cc) / maxf(1.0e-4, a + bb + cc)
	var w := Vector2(wunsch.x, wunsch.z)
	for k in range(21):
		var p := w.lerp(ic, k / 20.0)
		if ANZ.signed_margin(p, hu) >= RAND:
			return Vector3(p.x, 0, p.y)
	return Vector3(ic.x, 0, ic.y)


# ---- jeder Schritt -------------------------------------------------------------------------------------------------------------------------
func step(dt: float, weg: Vector2, dreh: float) -> void:
	"""weg: x fore, y right (−1 … 1)"""
	t += dt
	_versatz = _versatz.lerp(m.com() - m.body_xf().origin, clampf(dt * 3.0, 0.0, 1.0))
	match teil:
		"halt":
			if (weg.length() > 0.15 or absf(dreh) > 0.15) and t > _warte:
				_naechster(weg, dreh)
		"last":
			var k := smoothstep(0.0, 1.0, t / _dauer)
			c = _c0.lerp(_c1, k) + _korr
			nick = lerpf(_n0, _n1, k)
			if t > _dauer * 0.8:
				_nachfuehren(dt)
			# lift only when the real centre of mass is well inside the three feet and the body is calm
			var reserve := _reserve(_bein)
			if t >= _dauer + 0.8 and (reserve < 0.022 or _schief() > 5.0 or t >= _dauer + 1.5 and reserve < 0.030):      # he does not get there, or something blocks him: do not lift, try another leg
				_aufhoeren("weit")
			elif t >= _dauer + 0.10 and (reserve > 0.036 and _schief() < 4.0 and m.torso_drehung().length() < 0.25 or t > _dauer + 1.5):
				teil = "hub"
				t = 0.0
				_dauer = 0.6 + absf(_hoch - _p0.y) * 1.8 + absf(_hoch - _p1.y) * 1.8 + Vector2(_p1.x - _p0.x, _p1.z - _p0.z).length() * 1.2 + absf(_n2 - _n1) * 2.5 + absf(_c2.y - _c1.y) * 4.0
		"hub":
			_hub(dt)
	_beine()


func _naechster(weg: Vector2, dreh: float) -> void:
	kurs += clampf(dreh, -1.0, 1.0) * 0.06
	if weg.length() > 0.15 and b.mauer < (0.50 if absf(weg.x) > absf(weg.y) else 0.45):      # nose at a wall: it makes no sense to push
		zu_hoch = 1.0
		grund = "tritt"
		teil = "halt"
		t = 0.0
		_warte = 0.4
		return
	var f: Array = _wer(weg)
	var id: String = b.bein(f[0], _s(f[1]))
	t = 0.0
	# start from where he really is: small slips and sagging do not add up from step to step
	# (only if the step is really made - a refused plan changes nothing, else he would sink a little with every try)
	_vorher = [c, nick, fuss.duplicate()]
	for i in range(2):
		for s in [-1, 1]:
			if m.foot_contact(i, s):
				fuss[b.bein(i, s)] = m.knoechel(i, s)
	var bx: Transform3D = m.body_xf()
	c = bx.origin
	nick = asin(clampf(bx.basis.x.y, -1.0, 1.0))
	_versatz = m.com() - c
	_bein = id
	_p0 = fuss[id]
	if _fehl == 0:
		zu_hoch = 0.0
	var liste := _tritte(f[0], f[1], weg)
	# only a deeper place left (the edge of a ditch or of a step): first the other feet come nearer, perhaps he then reaches across
	# (down there the leg is nearly stretched, and when it comes out again its knee catches on the edge: only if nothing else works)
	if not _zurueck:
		liste = liste.filter(func(q): return _p0.y - q.y <= 0.08)
	if liste.is_empty():
		_aufhoeren("tritt")
		return
	# the whole step has to work out: the body above the three feet, before (foot below) and after (foot on top)
	var v3 := _lvl() * Vector3(clampf(weg.x, -1, 1), 0, clampf(weg.y, -1, 1))
	var geht := false
	var h := []
	var nach := []
	var last := Vector3.ZERO
	var pr := "weit"
	_profile = {}
	# several places for the weight, the most comfortable one for the legs (before and after the step) wins
	var bg := 1.0e9
	for vor in [0.03, -0.04, -0.12, -0.20, 0.10]:
		var la := _last_ziel(id, _mitte() + v3 * float(vor))
		var h1 := _haltung(la)
		if str(h1[2]) != "" or not _beine_frei(h1, ""):
			pr = h1[2] if str(h1[2]) != "" else "weit"
			continue
		for ti in range(liste.size()):
			if ti > 5 and ti % 4 != 0:
				continue
			fuss[id] = liste[ti]
			var n1 := _haltung(la)
			if str(n1[2]) == "" and not _beine_frei(n1, ""):
				n1[2] = "weit"
			fuss[id] = _p0
			if str(n1[2]) != "":
				pr = n1[2]
				continue
			var g: float = float(h1[3]) + float(n1[3]) + ti * 0.02 + absf(vor) * 0.3
			if g < bg:
				bg = g
				last = la
				h = h1
				nach = n1
				_p1 = liste[ti]
				geht = true
			break
	if spur:
		print("kipp PLAN ", _fest, " ", id, " geht ", geht, " pr ", pr, " n ", liste.size(), " p1 %.2v last %.2v h %s nach %s fuss %s" % [_p1, last, str(h), str(nach), str(fuss)])
	if not geht:
		_aufhoeren(pr)
		return
	# before: the height that suits the foot while it still stands; the rest of the way up (or down) while it is in the air
	_c0 = c
	_n0 = nick
	_c1 = h[0]
	_n1 = h[1]
	_c2 = nach[0]
	_last = last
	_korr = Vector3.ZERO
	_n2 = nach[1]
	_dauer = clampf((_c1 - _c0).length() / 0.16 + absf(_n1 - _n0) * 2.0, 0.35, 2.5)
	_hoch = maxf(_p0.y, _p1.y) + 0.035
	for k in range(9):
		_hoch = maxf(_hoch, _boden(_p0.lerp(_p1, k / 8.0), c.y + 0.12) + float(m.u("fuss_hoehe")) + 0.035)
	grund = ""
	teil = "last"
	_k = (FOLGE.find(f) + 1) % 4
	_versuch = f
	_vorher = []


func _wer(weg: Vector2) -> Array:
	"""the leg that is farthest behind goes next (after a refusal the next one); on the level that is the order of FOLGE"""
	if weg.length() < 0.15:
		return FOLGE[_k]
	var v := _lvl() * Vector3(weg.normalized().x, 0, weg.normalized().y)
	var l := []
	for n in range(4):
		var f: Array = FOLGE[(_k + n) % 4]
		var platz := _lvl() * Vector3(m.leg_x(f[0]), 0, 0)
		l.append([snappedf(((fuss[b.bein(f[0], _s(f[1]))] as Vector3) - platz).dot(v), 0.03) + n * 0.001, f])
	l.sort_custom(func(x, y): return x[0] < y[0])
	return l[mini(_fehl, 3)][1]


func _zurueckgeblieben(id: String) -> bool:
	"""this foot stands down in a ditch, its neighbour is already far ahead on the other side"""
	var i := int(id.left(1))
	var n: Vector3 = fuss[b.bein(i, 1 if id.ends_with("l") else -1)]
	var f: Vector3 = fuss[id]
	return n.y - f.y > 0.06 and Vector2(n.x - f.x, n.z - f.z).length() > Vector2(0.24, 2.0 * b.stand_z()).length()


func _aufhoeren(g: String) -> void:
	if teil == "halt" and not _vorher.is_empty():
		c = _vorher[0]
		nick = _vorher[1]
		fuss = _vorher[2]
	_vorher = []
	grund = g
	teil = "halt"
	t = 0.0
	_nein[_bein] = int(_nein.get(_bein, 0)) + 1
	if _fest == "" and int(_nein[_bein]) >= 6 and _zurueckgeblieben(_bein):
		_fest = _bein
		_fest_n = 0
	_fehl += 1                                              # (perhaps another leg can go on first)
	_warte = 0.05
	if _fehl >= 4:
		_fehl = 0
		_warte = 1.0
		if _luft > 0.021:                                   # no way with much room at the edges: once more with less
			_luft = 0.02
			_eng = 6
			_warte = 0.05
		elif not _zurueck:                                  # still none: put a foot somewhere better, also backwards
			_zurueck = true
			_warte = 0.05
	else:
		grund = ""


func _hub(dt: float) -> void:
	var k := clampf(t / _dauer, 0.0, 1.0)
	var p := _p0
	# first straight up, then across, then straight down: on a high step the edge must not catch the foot
	var steil := clampf(absf(_p1.y - _p0.y) / 0.08, 0.0, 1.0)
	var k1 := smoothstep(0.0, 0.42, k)
	var k2 := smoothstep(lerpf(0.25, 0.36, steil), lerpf(0.78, 0.74, steil), k)
	var k3 := smoothstep(lerpf(0.65, 0.70, steil), 1.0, k)
	var kc := smoothstep(0.10, 0.80, k)
	# the lifted leg is a sixth of his weight: keep the real centre of mass over the three feet while it swings
	_nachfuehren(dt)
	c = _c1.lerp(_c2, kc) + _korr
	nick = lerpf(_n1, _n2, kc)
	p = _p0.lerp(_p1, k2)
	p.y = lerpf(lerpf(_p0.y, _hoch, k1), _p1.y, k3)
	fuss[_bein] = p
	var i := int(_bein.left(1))
	var s := -1 if _bein.ends_with("l") else 1
	if k >= 0.80 and m.foot_contact(i, s) or t > _dauer + 0.05:
		if not m.foot_contact(i, s) and t < _dauer + 0.7:   # not there yet: a little further down
			fuss[_bein] = _p1 - Vector3(0, (t - _dauer) * 0.06, 0)
			return
		if _p1.y - _p0.y > 0.02:
			hoechste = maxf(hoechste, _p1.y - _p0.y)
		fuss[_bein] = m.knoechel(i, s)
		tritte += 1
		_nein[_bein] = 0
		if _fest != "":
			_fest_n += 1
			if _bein == _fest or _fest_n > 8:
				_nein = {}
				_fest = ""
		_fehl = 0
		_zurueck = false
		_eng -= 1
		if _eng <= 0:
			_luft = 0.03
		teil = "halt"
		_warte = 0.05
		t = 0.0


func _reserve(ohne: String) -> float:
	"""m: how far inside the triangle of the other feet the centre of mass is now"""
	var pts := PackedVector2Array()
	for k in fuss:
		if k != ohne:
			pts.append(Vector2(fuss[k].x, fuss[k].z))
	var cm: Vector3 = m.com()
	return ANZ.signed_margin(Vector2(cm.x, cm.z), ANZ.hull(pts))


func _schief() -> float:
	"""° between the attitude he wants and the one he has"""
	var y: Vector3 = (_lvl() * Basis(Vector3.BACK, nick)).y * b.lage
	return rad_to_deg(y.angle_to(m.body_xf().basis.y))


func _nachfuehren(dt: float) -> void:
	var fehl: Vector3 = _last - m.com()
	_korr = (_korr + Vector3(fehl.x, 0, fehl.z) * 5.0 * dt).limit_length(0.03)


func schwingt(id: String) -> bool:
	return an and teil == "hub" and id == _bein


func _beine() -> void:
	var B := _lvl() * Basis(Vector3.BACK, nick) * Basis(Vector3.RIGHT, 0.0 if b.lage > 0.0 else PI)
	var ist: Transform3D = m.body_xf().orthonormalized()
	var d := {}
	for i in range(2):
		for s in [-1, 1]:
			var id: String = b.bein(i, s)
			if b.fuss_z.has(id):
				b.fuss_z[id]["schwingt"] = schwingt(id)
			var a: Vector3 = B.inverse() * ((fuss[id] as Vector3) - c)
			if schwingt(id):
				a = a.lerp(ist.affine_inverse() * (fuss[id] as Vector3), 0.5)
			b._setze_gang(d, i, s, a)
	b.apply(d)


func grund_text(T) -> String:
	match grund:
		"tritt":
			return T.t("Klettern: zu hoch oder zu tief (Stufen bis %d cm)") % int(STUFE_MAX * 100.0) if zu_hoch > 0.0 else T.t("Klettern: kein Tritt in Reichweite")
		"weit", "bauch":
			return T.t("Klettern: so weit reichen die Beine nicht")
	return ""

