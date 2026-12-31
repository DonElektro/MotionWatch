extends RefCounted
## Roboter-Labor «Sechsbeiner»: im Power-Mode steile Felsen hinauf (Nr. sim-68, 30.12.2026). Kein Takt wie beim Gehen, sondern Tritt
## für Tritt: ein Fuss oder zwei schräg gegenüberliegende in der Luft, die anderen stehen fest in der Welt, der Körper schiebt sich dabei
## nahe am Hang und gleich geneigt wie er nach oben. Jeder Tritt wird mit Strahlen gesucht (flach genug, nicht auf einer Kante), die Lage des
## Körpers so gewählt, dass alle Beine reichen, der Bauch frei bleibt und der Schwerpunkt über den tragenden Füssen liegt.
## Nur mit den Antrieben und der normalen Reibung: keine zusätzliche Kraft, kein Festkleben, Reibwerte wie sie sind.
## Grenze der Reibung: Fuss 0.9 auf Fels 1.0 rechnet Godot mit dem kleineren Wert, 0.9 → auf einer glatten Schräge hält nichts über
## atan(0.9) = 42°. Steiler geht es nur, wo der Fels Tritte hat, die flacher sind.
## Es wirkt von selbst: im Power-Mode, sobald es unter oder vor ihm steil ist (steil()). Ohne Power-Mode läuft diese Datei nie.
## Alle Längen in den Massen des kleinen Roboters (roboter_masse.gd), Zeit wie dt in step().

const ANZ = preload("res://scripts/roboter_anzeige.gd")
const KLETTERT := 0.13                 # m: so hohe Absätze schafft er sicher (Können für Auto-Power)
const VERSUCHT := 1.17                 # × das: bis dahin (15 cm) versucht er es, fast immer mit Erfolg
const FELS_TAN := 0.80                 # so steil im Mittel darf ein ganzer Fels aus Stufen sein, den er Auto-Power zusagt zu versuchen (35°)
const KANTE_TAN := 0.55                # die Kante über einer glatten Schräge, die steiler ist als das
const ANLAUF := 0.30                   # m: so weit vor der Kante steht dabei seine Mitte
const REICH_MAX := 0.205               # m Hüfte bis Fuss (gestreckt 0.224)
const REICH_MIN := 0.060
const SPUR := 0.175                    # m Fuss seitlich von der Mitte (im Gehen 0.170)
const SCHUB := 0.040                   # m Körperweg je Tritt
const VORGRIFF := 0.050                # m vor der Mittellage setzt er den Fuss
const LUFT := 0.018                    # m Bauch über dem Fels, mindestens
const HOCH := 0.060                    # m Körpermitte über der Ebene der Füsse
const RAND := 0.025                    # m Kipp-Reserve in der Fläche der tragenden Füsse
const TRITT_TAN := 0.86                # steilere Tritte nimmt er nicht (Reibung 0.9)
const STUFE_MAX := 0.26                # m höher (tiefer) als der Fuss jetzt steht
const STEIL := 0.18                    # tan: so steil im Mittel, und stufig: dann klettert er statt zu gehen
const STUFE_AB := 0.055                # m: ab dieser einzelnen Stufe auch
const FOLGE := [[2, -1], [0, 1], [1, -1], [1, 1], [2, 1], [0, -1]]      # wer bei gleichem Rückstand zuerst geht

var m
var b                                  # roboter_klassisch_bewegung.gd
var an := false
var sicher := KLETTERT                 # (beim Messen höher gestellt)
var auftrag := false                   # Auto-Power hat ihn geschickt: allein hinauf bis oben
var auftrag_hoch := 0.0
var teil := "halt"                     # halt | hub
var t := 0.0
var tritte := 0
var grund := ""                        # "" | tritt | weit
var fuss := {}                         # leg key -> Vector3 (tip of the foot, world)
var kurs := 0.0
var _x := Transform3D()                # wanted body
var _xa := Transform3D()
var _xb := Transform3D()
var _hub := {}                         # leg key -> {p0, p1, hoch}: in the air now
var _dauer := 0.4
var _versatz := Vector3.ZERO           # centre of mass − middle of the body (body frame), smoothed
var _fehl := 0
var _warte := 0.0
var _blick := 0.0
var _steil := false
var _flach_t := 0.0
var _steh_t := 0.0
var _auftrag_t := 0.0
var spur := false                      # tests: keep the refused plans (werte())
var _abgelehnt := []
var _y0 := 0.0
var _lose := []                        # keys of the feet that touch nothing right now: they carry nothing
var _grenze := {}                      # leg key -> [min, max reach, min outward, max fore / aft]: a leg that is beyond its limits may stay so
var _frei_ab := 0
var _fest_t := 0.0                     # so long without getting on
var _fest_p := Vector3.ZERO
var _vorrang := -1                     # the body moved for this foot: it goes next
var _anlauf := 0.0
var _anlauf_h := {}
var _profil := []                      # highest ground across the body, along the heading, PROFIL_DX apart
const PROFIL_A := -0.36
const PROFIL_DX := 0.02
const PROFIL_N := 44


static func key(i: int, s: int) -> int:
	return i * 2 + (1 if s > 0 else 0)


func werte() -> Array:
	"""for the tests: [climbing, state, steps, refused in a row, why, pitch °, the refused plans since the last call]"""
	var l := _abgelehnt
	_abgelehnt = []
	return [an, teil, tritte, _fehl, grund, rad_to_deg(asin(clampf(_x.basis.x.y, -1, 1))), l]


# ---- wann --------------------------------------------------------------------------------------------------------------------------------
func braucht(dt: float, want: Vector3) -> bool:
	"""true: jetzt klettert er (und nicht der Gang)"""
	if auftrag:
		return true
	if not m.power:
		an = false
		return false
	_blick -= dt
	if _blick <= 0.0:
		_blick = 0.1
		_steil = steil(want)
	if _steil:
		_flach_t = 0.0
		if not an:
			start()
	elif an:
		_flach_t += dt
		if _flach_t > 0.25 and teil == "halt" and _eben():
			an = false
	return an


func steil(want: Vector3) -> bool:
	"""liegen unter ihm oder kurz vor ihm Felsstufen? Eine glatte Schräge gehört dem Gang: er schafft sie mit Power bis nahe an die
	Reibungsgrenze (gemessen 40° von 42°), schneller und so weit wie Tritt für Tritt. Nur über die Kante oben klettert er auch dort: im Gang
	blieb er manchmal mit dem Bauch auf ihr liegen"""
	var e := _stufig(want, 24)
	return e[0] or e[3]


func kletterbar(want: Vector3) -> bool:
	"""Felsstufen im Blick (1.2 m), und keine ist höher, als er sicher schafft"""
	var e := _stufig(want, 56)
	return e[0] and float(e[1]) <= sicher * VERSUCHT + 0.005


func fels_sicher(want: Vector3) -> bool:
	"""kletterbar und im Mittel nicht steiler als FELS_TAN: das verspricht er Auto-Power"""
	var e := _stufig(want, 56)
	return e[0] and float(e[1]) <= sicher * VERSUCHT + 0.005 and float(e[2]) <= FELS_TAN


func _stufig(want: Vector3, n: int) -> Array:
	"""[Stufen da, die höchste (m), mittlere Neigung (tan) auf dem steilsten halben Meter in der Mitte, steile Schräge hört hier oben auf] entlang der Fahrtrichtung"""
	var bx: Transform3D = m.body_xf()
	var l := Basis(Vector3.UP, atan2(-bx.basis.x.z, bx.basis.x.x))
	var v := l * Vector3(want.y, 0, -want.x)
	v = v.normalized() if v.length() > 0.1 else l.x
	var q := Vector3(-v.z, 0, v.x)
	var da := false
	var hoch := 0.0
	var steigt := 0.0
	var kante := false
	for z in [-0.14, 0.0, 0.14]:
		var alt := bx.origin.y
		var ta := 0.0
		var steilste := 0.0                                    # of the smooth ground up to here
		var hs := []
		for k in range(n):
			var p := bx.origin + v * (-0.20 + 0.025 * k) + q * float(z)
			var h: Dictionary = m.strahl(Vector3(p.x, alt + 0.6, p.z), Vector3(p.x, alt - 0.8, p.z))
			if h.is_empty():
				break                                          # (a hole or the edge of the lab: not rock)
			var y: float = (h["position"] as Vector3).y
			var no: Vector3 = h["normal"]
			var tb := -(no.x * v.x + no.z * v.z) / maxf(0.15, no.y)
			if k > 0:
				var d := absf(y - alt - (ta + tb) * 0.0125)     # what the slope of the ground itself does not explain
				hoch = maxf(hoch, d)
				if d > STUFE_AB and d < 0.45 or d > 0.02 and k >= 8 and absf(y - float(hs[k - 8])) > STEIL * 0.20:
					da = true
			steilste = maxf(steilste, tb)
			if k < 14 and steilste > KANTE_TAN and tb < steilste - KANTE_TAN * 0.8:
				kante = true
			hs.append(y)
			alt = y
			ta = tb
		if z == 0.0:
			for k in range(hs.size() - 20):                    # straight line through 21 points
				var sxy := 0.0
				for q2 in range(21):
					sxy += (q2 - 10) * float(hs[k + q2])
				steigt = maxf(steigt, sxy / (770.0 * 0.025))
	return [da, hoch, steigt, kante]


func _eben() -> bool:
	"""all feet at about the same height"""
	var lo := INF
	var hi := -INF
	for k in fuss:
		lo = minf(lo, fuss[k].y)
		hi = maxf(hi, fuss[k].y)
	return hi - lo < 0.05


func kommt_voran() -> bool:
	return _steh_t < 1.5


func am_hang() -> bool:
	return absf(asin(clampf((m.body_xf() as Transform3D).basis.x.y, -1.0, 1.0))) > 0.20 or not _eben()


func start() -> void:
	an = true
	teil = "halt"
	t = 0.0
	grund = ""
	_fehl = 0
	_warte = 0.0
	_flach_t = 0.0
	_steh_t = 0.0
	_hub = {}
	_vorrang = -1
	_frei_ab = tritte
	_fest_t = 0.0
	_fest_p = m.com()
	fuss = {}
	_messen()
	_versatz = _x.basis.inverse() * (m.com() - _x.origin)
	kurs = atan2(-_x.basis.x.z, _x.basis.x.x)


func ende() -> void:
	an = false
	auftrag = false
	_steil = false


func anlauf(h: Dictionary) -> float:
	"""so weit vor der «Kante» beginnt er. Auto-Power misst sie auf 0.6 der Höhe: bei einem schrägen Fels liegt sie dort weiter hinten als
	sein Fuss - um so viel steht er weiter davor"""
	if not is_same(h, _anlauf_h):
		_anlauf_h = h
		_anlauf = 0.0
		var bx: Transform3D = m.body_xf()
		var v := Basis(Vector3.UP, atan2(-bx.basis.x.z, bx.basis.x.x)).x
		var o := Vector3(bx.origin.x, float(h["boden"]) + float(h["hoehe"]) * 0.6, bx.origin.z)
		var hoch: Dictionary = m.strahl(o, o + v * (float(h["abstand"]) + 0.5))
		if not hoch.is_empty() and absf((hoch["normal"] as Vector3).y) < 0.5:
			_anlauf = maxf(0.0, ((hoch["position"] as Vector3) - o).length() - float(h["abstand"]))
	return ANLAUF + _anlauf


func start_auftrag(h: float) -> void:
	start()
	auftrag = true
	auftrag_hoch = h
	_auftrag_t = 0.0
	_y0 = (_x.origin as Vector3).y


# ---- Boden -----------------------------------------------------------------------------------------------------------------------------
func _boden(p: Vector3, von: float) -> float:
	var h: Dictionary = m.strahl(Vector3(p.x, von, p.z), Vector3(p.x, von - 1.2, p.z))
	return -99.0 if h.is_empty() else (h["position"] as Vector3).y


func _tritt_wert(p: Vector3, von: float) -> Array:
	"""[Höhe, wie schlecht (0 = gut, INF = kein Tritt)]"""
	var h: Dictionary = m.strahl(Vector3(p.x, von, p.z), Vector3(p.x, von - 1.2, p.z))
	if h.is_empty():
		return [-99.0, INF]
	var y: float = (h["position"] as Vector3).y
	var no: Vector3 = h["normal"]
	if no.y < 0.2:
		return [y, INF]
	var ta := sqrt(1.0 - no.y * no.y) / no.y
	if ta > TRITT_TAN:
		return [y, INF]
	for d in [Vector3(0.016, 0, 0), Vector3(-0.016, 0, 0), Vector3(0, 0, 0.016), Vector3(0, 0, -0.016)]:
		var g := _boden(p + d, von)
		if absf(g - (y - (no.x * d.x + no.z * d.z) / no.y)) > 0.010:      # an edge or a wall right beside it
			return [y, INF]
	return [y, ta * 0.05]


# ---- messen ----------------------------------------------------------------------------------------------------------------------------
func _messen() -> void:
	"""start from where he really is: small slips and sagging do not add up"""
	_x = (m.body_xf() as Transform3D).orthonormalized()
	_lose = []
	_grenze = {}
	var xi := _x.affine_inverse()
	for i in range(3):
		for s in [-1, 1]:
			var k := key(i, s)
			var p: Vector3 = m.foot_world(i, s)
			if not m.foot_contact(i, s):
				var g := _boden(p, p.y + 0.03)
				if g > -90.0 and absf(g - p.y) < 0.03:
					p.y = g - 0.002
				_lose.append(k)
			fuss[k] = p
			var d: Vector3 = xi * p - Vector3(m.leg_x(i), 0, s * float(m.u("halbe_breite")))
			_grenze[k] = [minf(REICH_MIN, d.length() - 0.003), maxf(REICH_MAX, minf(d.length() + 0.002, 0.221)), minf(0.02, d.z * s - 0.003), maxf(0.16, absf(d.x) + 0.003)]


func _profil_messen(l: Basis) -> void:
	_profil = []
	for k in range(PROFIL_N):
		var g := -99.0
		for z in [-0.05, 0.0, 0.05]:
			g = maxf(g, _boden(_x.origin + l.x * (PROFIL_A + PROFIL_DX * k) + l.z * float(z), _x.origin.y + 0.35))
		_profil.append(g)


func _unter(o: float) -> float:
	"""highest ground across the body at this distance along the heading (from where the body is now)"""
	var k := clampf((o - PROFIL_A) / PROFIL_DX, 0.0, PROFIL_N - 1.001)
	return maxf(_profil[int(k)], _profil[int(k) + 1])


# ---- Lage des Körpers ------------------------------------------------------------------------------------------------------------------------
func _lagen(ziel: Dictionary, luft: Array, v: Vector3, l: Basis, schub: float) -> Array:
	"""the bodies that suit the standing feet, best first: [[wert, body], …]; luft = keys of the feet that are in the air meanwhile
	(where they come down is checked afterwards)"""
	var c0: Vector3 = _x.origin
	# line through the feet along the heading, and the tilt to the side
	var sx := 0.0
	var sy := 0.0
	var sxx := 0.0
	var sxy := 0.0
	var quer := 0.0
	for k in ziel:
		var p: Vector3 = (ziel[k] as Vector3) - c0
		var o := p.dot(l.x)
		sx += o
		sy += p.y
		sxx += o * o
		sxy += o * p.y
		quer += p.y * (1.0 if int(k) % 2 == 1 else -1.0) / 3.0
	var st := (6.0 * sxy - sx * sy) / maxf(1.0e-6, 6.0 * sxx - sx * sx)
	var y0 := (sy - st * sx) / 6.0
	var roll := clampf(-atan2(quer, SPUR * 2.0) * 0.8, -0.35, 0.35)
	var nick0 := clampf(atan(st), -0.95, 0.95)
	var pts := PackedVector2Array()
	for k in ziel:
		if not luft.has(k) and not _lose.has(k):
			pts.append(Vector2(ziel[k].x, ziel[k].z))
	var hu := ANZ.hull(pts)
	var n0 := asin(clampf(_x.basis.x.y, -1.0, 1.0))
	var gut := []
	if pts.size() < 3:
		return gut
	var hz: float = m.u("halbe_breite")
	var hk: float = m.u("halbe_hoehe")
	var hl: float = m.u("koerper_laenge") * 0.5
	var lagen := []                                            # [cost, body]
	for a in [0.0, 0.3, 0.6]:                                  # as he stands now, only a little further
		lagen.append([0.9 + (1.0 - float(a)) * 1.2, Transform3D(_x.basis, c0 + v * (schub * float(a)) + Vector3(0, st * schub * float(a) * v.dot(l.x), 0))])
	for a in [1.0, 0.6, 0.25, 0.0, -0.5]:
		var c := c0 + v * (schub * float(a))
		var oc := (c - c0).dot(l.x)
		for dn in [0.0, 0.12, -0.12, 0.25, -0.25, 0.4, -0.4]:
			var ni: float = clampf(nick0 + float(dn), -1.05, 1.05)
			if absf(ni - n0) > 0.45:
				continue
			var B := l * Basis(Vector3.BACK, ni) * Basis(Vector3.RIGHT, roll)
			# lowest height with the belly free
			var mini_y := -INF
			var cn := cos(ni)
			var sn := sin(ni)
			for q in range(-6, 7):
				var xl := hl * q / 6.0
				mini_y = maxf(mini_y, _unter(oc + xl * cn + hk * sn) + LUFT - xl * sn + hk * cn + absf(roll) * hz)
			var soll := c0.y + y0 + st * oc + HOCH / maxf(0.5, cn)
			for u in range(6):
				var y := maxf(mini_y, soll - 0.02) + 0.018 * u
				lagen.append([(1.0 - float(a)) * 1.2 + absf(float(dn)) * 1.0 + absf(y - soll) * 6.0 + absf(ni - n0) * 0.3, Transform3D(B, Vector3(c.x, y, c.z))])
	for e in lagen:
		var w: float = e[0]
		var x: Transform3D = e[1]
		var cm := x * _versatz
		var rd: float = ANZ.signed_margin(Vector2(cm.x, cm.z), hu)
		if rd < RAND:
			continue
		w += maxf(0.0, 0.05 - rd) * 10.0
		var xi := x.affine_inverse()
		var geht := true
		for k in ziel:
			if luft.has(k):
				continue
			var s := 1 if int(k) % 2 == 1 else -1
			var d: Vector3 = xi * (ziel[k] as Vector3) - Vector3(m.leg_x(int(k) / 2), 0, s * hz)
			if not _im_mass(d, s, int(k), luft):
				geht = false
				break
			w += _muehe(d)
		if geht:
			gut.append([w, x])
	gut.sort_custom(func(p, q): return p[0] < q[0])
	return gut


func _muehe(d: Vector3) -> float:
	return maxf(0.0, d.length() - 0.18) * 12.0 + maxf(0.0, absf(d.x) - 0.10) * 6.0


func _im_mass(d: Vector3, s: int, k: int, luft: Array) -> bool:
	"""can the leg do this? d = hip → foot in the body frame"""
	var g: Array = [REICH_MIN, REICH_MAX, 0.02, 0.16] if luft.has(k) else _grenze[k]
	var r := d.length()
	return r <= float(g[1]) and r >= float(g[0]) and d.z * s >= float(g[2]) and absf(d.x) <= float(g[3])


func _knie(x: Transform3D, i: int, s: int, p: Vector3) -> Array:
	"""[hip, knee] in the world"""
	var a: Array = b.leg_ik(s, x.affine_inverse() * p - Vector3(m.leg_x(i), 0, 0))
	var hu := Vector3(m.leg_x(i), 0, s * float(m.u("halbe_breite")))
	var kn := hu + Basis(Vector3.UP, s * deg_to_rad(a[0])) * Basis(Vector3.RIGHT, -s * deg_to_rad(a[1])) * Vector3(0, 0, s * float(m.u("oberschenkel")))
	return [x * hu, x * kn]


func _bein_frei(x: Transform3D, k: int, p: Vector3) -> bool:
	"""thigh and shank not inside the rock"""
	var h := _knie(x, k / 2, 1 if k % 2 == 1 else -1, p)
	for q in [(h[0] as Vector3).lerp(h[1], 0.6), h[1], (h[1] as Vector3).lerp(p, 0.4), (h[1] as Vector3).lerp(p, 0.75)]:
		if _boden(q, q.y + 0.25) > q.y - 0.004:
			return false
	return true


# ---- der nächste Tritt ------------------------------------------------------------------------------------------------------------------------
func _tritte(k: int, v: Vector3, l: Basis, zurueck: bool, weit := false) -> Array:
	"""the places for this foot, best first (at most 6)"""
	var i := k / 2
	var s := 1 if k % 2 == 1 else -1
	var cn := maxf(0.6, cos(asin(clampf(_x.basis.x.y, -1.0, 1.0))))
	var nom: Vector3 = _x.origin + l * Vector3(m.leg_x(i) * cn, 0, s * SPUR) + v * (SCHUB + VORGRIFF)
	var jetzt: Vector3 = fuss[k]
	var q := Vector3(-v.z, 0, v.x) if v != Vector3.ZERO else l.z
	var w := v if v != Vector3.ZERO else l.x
	var von := maxf(_x.origin.y, jetzt.y) + 0.30
	var liste := []
	for a in range(-14 if weit else -8, 7):
		for z in [0.0, 0.025, -0.025, 0.05, -0.05]:
			var p := nom + w * (0.018 * a) + q * float(z)
			if v != Vector3.ZERO and not zurueck and (p - jetzt).dot(v) < 0.012:
				continue
			if (p - _x.origin).dot(l.z) * s < 0.09:
				continue
			var e := _tritt_wert(p, von)
			if e[1] == INF or absf(float(e[0]) - jetzt.y) > STUFE_MAX:
				continue
			p.y = e[0]
			liste.append([float(e[1]) + absf(0.018 * a) + absf(float(z)) * 0.7, p])
	liste.sort_custom(func(x, y): return x[0] < y[0])
	return liste.slice(0, 60 if weit else 24).map(func(e): return e[1])


func _rueckstand(k: int, v: Vector3, l: Basis) -> float:
	"""m along the way: how far the foot is from its middle place under the hip (− = behind). Measured along the body, not level: on a steep
	rock a hind foot that hangs far below counts as far behind"""
	var d: Vector3 = _x.affine_inverse() * (fuss[k] as Vector3) - Vector3(m.leg_x(k / 2), 0, (1.0 if k % 2 == 1 else -1.0) * SPUR)
	d.y = 0.0
	return d.dot(l.inverse() * v) if v != Vector3.ZERO else -d.length()


func _reihe(v: Vector3, l: Basis) -> Array:
	"""keys, the foot that is farthest behind first"""
	var out := []
	for n in range(6):
		var f: Array = FOLGE[(tritte + n) % 6]
		var k := key(f[0], f[1])
		out.append([snappedf(_rueckstand(k, v, l), 0.025) + n * 0.001, k])
	out.sort_custom(func(x, y): return x[0] < y[0])
	var o := out.map(func(e): return e[1])
	for k in _lose + ([_vorrang] if _vorrang >= 0 else []):       # a foot without hold first
		o.erase(k)
		o.push_front(k)
	return o


func _plan(k: int, orte: Array, v: Vector3, l: Basis, danach: int) -> Dictionary:
	"""the best place for this foot together with the best body: {p, x}; danach = the foot that goes next"""
	if orte.is_empty():
		return {}
	var ziel := fuss.duplicate()
	ziel[k] = orte[0]
	var lagen := _lagen(ziel, [k], v, l, SCHUB)
	var s := 1 if k % 2 == 1 else -1
	var hu := Vector3(m.leg_x(k / 2), 0, s * float(m.u("halbe_breite")))
	var wahl := []
	for n in range(orte.size()):
		var p: Vector3 = orte[n]
		var bw := INF
		var bx := Transform3D()
		for e in lagen:
			if float(e[0]) >= bw:
				break
			var d: Vector3 = (e[1] as Transform3D).affine_inverse() * p - hu
			if _im_mass(d, s, k, [k]) and float(e[0]) + _muehe(d) < bw:
				bw = float(e[0]) + _muehe(d)
				bx = e[1]
		if bw < INF:
			ziel[k] = p
			# afterwards every other foot should be free to lift, above all the next one (else a hind foot stays behind and blocks him)
			for j in range(6):
				if j != k:
					bw += clampf(RAND - _reserve(bx, [j], ziel), 0.0, 0.06) * (20.0 if j == danach else 10.0)
			wahl.append([bw + n * 0.05, p, bx])
	wahl.sort_custom(func(x, y): return x[0] < y[0])
	for e in wahl.slice(0, 5):
		if _bein_frei(e[2], k, e[1]):
			return {"p": e[1], "x": e[2]}
	return {}


func _naechster(want: Vector3) -> void:
	_messen()
	var bx := _x
	_versatz = _versatz.lerp(bx.basis.inverse() * (m.com() - bx.origin), 0.5)
	kurs = atan2(-bx.basis.x.z, bx.basis.x.x) + clampf(want.z, -1.0, 1.0) * 0.10
	var l := Basis(Vector3.UP, kurs)
	var v := l * Vector3(want.y, 0, -want.x)
	v = v.normalized() if v.length() > 0.12 else Vector3.ZERO
	_profil_messen(l)
	var reihe := _reihe(v, l)
	var k: int = reihe[_fehl % 6]
	if _lose.has(k) and _absetzen(k, l):
		return
	# the others have to carry him from the moment it lifts: if not, the body moves first
	if _reserve(bx, [k], fuss) < RAND * 0.8:
		if _vorrang != k:
			var e := _lagen(fuss, [k], v, l, SCHUB * 0.5).filter(func(q): return _im_mass((q[1] as Transform3D).affine_inverse() * (fuss[k] as Vector3) - Vector3(m.leg_x(k / 2), 0, (1 if k % 2 == 1 else -1) * float(m.u("halbe_breite"))), 1 if k % 2 == 1 else -1, k, []))
			if not e.is_empty():
				_vorrang = k
				_los(bx, e[0][1], {})
				return
		_vorrang = -1
		if (_fehl == 0 or _fehl < 6 and tritte >= _frei_ab and _rueckstand(k, v, l) < -0.05) and _befreien(k, v, l):
			return
		_geht_nicht("weit")
		return
	_vorrang = -1
	var orte := _tritte(k, v, l, _fehl >= 6)
	var plan := _plan(k, orte, v, l, reihe[1] if _fehl == 0 else -1)
	if plan.is_empty():
		_geht_nicht("tritt" if orte.is_empty() else "weit")
		return
	var p1: Vector3 = plan["p"]
	var xb: Transform3D = plan["x"]
	var hub := {k: _bahn(fuss[k], p1)}
	# the foot diagonally opposite at the same time, if everything stays safe
	var pk := _partner(k)
	if reihe.find(pk) <= 3 and _fehl == 0:
		for p in _tritte(pk, v, l, false).slice(0, 3):
			var ziel := fuss.duplicate()
			ziel[k] = p1
			ziel[pk] = p
			if _reicht(xb, ziel, [k, pk]) and _reserve(xb, [k, pk], ziel) > RAND and _reserve(bx, [k, pk], fuss) > RAND and _bein_frei(xb, pk, p):
				hub[pk] = _bahn(fuss[pk], p)
				break
	_fehl = 0
	grund = ""
	_los(bx, xb, hub)


func _absetzen(k: int, l: Basis) -> bool:
	"""after a slip: a foot that hangs in the air carries nothing, so nobody has to be moved for it: down to the next good place"""
	for p in _tritte(k, Vector3.ZERO, l, true, true):
		if _reicht(_x, {k: p}, [k]) and _bein_frei(_x, k, p):
			_vorrang = -1
			_los(_x, _x, {k: _bahn(fuss[k], p)})
			return true
	return false


func _geht_nicht(g: String) -> void:
	if spur:
		var l := Basis(Vector3.UP, kurs)
		_abgelehnt.append([_fehl, _reihe(l.x, l), g, _lose.duplicate(), fuss.values().map(func(q): return l.inverse() * (q - _x.origin))])
	grund = g
	_fehl += 1
	_warte = 0.03
	if _fehl >= 12:
		_fehl = 0
		_warte = 0.3


func _befreien(k: int, v: Vector3, l: Basis) -> bool:
	"""foot k is far behind, but without it he would tip over: another foot goes where it can carry him meanwhile, also backwards"""
	var best := {}
	var bw := 0.0
	for j in range(6):
		if j == k or _reserve(_x, [j], fuss) < RAND * 0.8:
			continue
		var ziel := fuss.duplicate()
		var orte := []
		for p in _tritte(j, v, l, true, true):
			ziel[j] = p
			var r := _reserve(_x, [k], ziel)
			if r > RAND:
				orte.append(p)
				if orte.size() >= 8:
					break
		if orte.is_empty():
			continue
		var e := _plan(j, orte, Vector3.ZERO, l, k)
		if e.is_empty():
			continue
		ziel[j] = e["p"]
		var w := _reserve(e["x"], [k], ziel)
		if w > maxf(bw, RAND * 0.8):
			bw = w
			best = {"j": j, "p": e["p"], "x": e["x"]}
	if best.is_empty():
		return false
	var j: int = best["j"]
	_vorrang = k
	_frei_ab = tritte + 4
	_los(_x, best["x"], {j: _bahn(fuss[j], best["p"])})
	return true


func _los(xa: Transform3D, xb: Transform3D, hub: Dictionary) -> void:
	_xa = xa
	_xb = xb
	_hub = hub
	_dauer = 0.12
	for q in _hub:
		var h: Dictionary = _hub[q]
		_dauer = maxf(_dauer, 0.24 + (float(h["hoch"]) - (h["p0"] as Vector3).y) * 1.3 + (float(h["hoch"]) - (h["p1"] as Vector3).y) * 1.0 + ((h["p1"] as Vector3) - (h["p0"] as Vector3)).length() * 0.6)
	_dauer = maxf(_dauer, (_xb.origin - _xa.origin).length() / 0.15 + _xa.basis.x.angle_to(_xb.basis.x) * 0.8)
	teil = "hub"
	t = 0.0


func _partner(k: int) -> int:
	"""vorne links + hinten rechts, vorne rechts + hinten links, die beiden mittleren"""
	return 5 - k


func _reicht(x: Transform3D, ziel: Dictionary, luft: Array) -> bool:
	var xi := x.affine_inverse()
	for k in ziel:
		var s := 1 if int(k) % 2 == 1 else -1
		if not _im_mass(xi * (ziel[k] as Vector3) - Vector3(m.leg_x(int(k) / 2), 0, s * float(m.u("halbe_breite"))), s, int(k), luft):
			return false
	return true


func _reserve(x: Transform3D, luft: Array, wo: Dictionary) -> float:
	var pts := PackedVector2Array()
	for k in wo:
		if not luft.has(k) and not _lose.has(k):
			pts.append(Vector2(wo[k].x, wo[k].z))
	if pts.size() < 3:
		return -1.0
	var cm := x * _versatz
	return ANZ.signed_margin(Vector2(cm.x, cm.z), ANZ.hull(pts))


func _bahn(p0: Vector3, p1: Vector3) -> Dictionary:
	var hoch := maxf(p0.y, p1.y) + 0.022
	var von := hoch + 0.25
	for q in range(9):
		hoch = maxf(hoch, _boden(p0.lerp(p1, q / 8.0), von) + 0.022)
	return {"p0": p0, "p1": p1, "hoch": hoch, "da": false}


# ---- jeder Schritt ---------------------------------------------------------------------------------------------------------------------------
func step(dt: float, want: Vector3) -> void:
	t += dt
	if auftrag:
		_auftrag_t += dt
		_fest_t += dt
		if ((m.com() as Vector3) - _fest_p).dot(Basis(Vector3.UP, kurs).x) > 0.02:
			_fest_p = m.com()
			_fest_t = 0.0
		want = Vector3(0, 1, 0)
		if teil == "halt" and _auftrag_t > 1.0:
			_blick -= dt
			if _blick <= 0.0:
				_blick = 0.1
				_steil = steil(want)
			if not _steil and _eben() and (m.body_xf() as Transform3D).origin.y > _y0 + 0.6 * auftrag_hoch:
				auftrag = false                                # up
				an = false
				return
		if _auftrag_t > 240.0 or _fest_t > 20.0 or _steh_t > 6.0 or (m.body_xf() as Transform3D).basis.y.y < 0.2:
			auftrag = false
			return
	if teil == "halt":
		_steh_t += dt
		_warte -= dt
		if want.length() > 0.12 and _warte <= 0.0:
			_naechster(want)
			if teil == "hub":
				_steh_t = 0.0
	if teil == "hub":
		_heben(dt)
	_beine()


func _heben(_dt: float) -> void:
	var k := clampf(t / _dauer, 0.0, 1.0)
	_x = _xa.interpolate_with(_xb, smoothstep(0.05, 0.95, k))
	var alle := true
	for q in _hub:
		var h: Dictionary = _hub[q]
		if h["da"]:
			continue
		var p0: Vector3 = h["p0"]
		var p1: Vector3 = h["p1"]
		var steil_ := clampf(absf(p1.y - p0.y) / 0.08, 0.0, 1.0)
		var k1 := smoothstep(0.0, 0.42, k)
		var k2 := smoothstep(lerpf(0.10, 0.30, steil_), 0.76, k)
		var k3 := smoothstep(0.66, 1.0, k)
		var p := p0.lerp(p1, k2)
		p.y = lerpf(lerpf(p0.y, h["hoch"], k1), p1.y - 0.003, k3)
		if t > _dauer:                                          # not there yet: a little further down
			p.y -= minf(0.03, (t - _dauer) * 0.10)
		fuss[q] = p
		if k >= 0.80 and m.foot_contact(q / 2, 1 if q % 2 == 1 else -1):
			h["da"] = true
		else:
			alle = false
	if (alle and k >= 0.97) or t > _dauer + 0.35:
		tritte += _hub.size()
		_hub = {}
		teil = "halt"
		t = 0.0


func _beine() -> void:
	var d := {}
	var xi := _x.affine_inverse()
	b.stuetz_fuesse = 6 - _hub.size()
	for i in range(3):
		for s in [-1, 1]:
			var a: Array = b.leg_ik(s, xi * (fuss[key(i, s)] as Vector3) - Vector3(m.leg_x(i), 0, 0))
			var sd := "l" if s < 0 else "r"
			d["hy%d%s" % [i, sd]] = a[0]
			d["hp%d%s" % [i, sd]] = a[1]
			d["kn%d%s" % [i, sd]] = a[2]
	b.apply(d)
