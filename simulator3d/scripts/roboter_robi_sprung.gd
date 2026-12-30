extends RefCounted
## Roboter-Labor «Robi»: der beidbeinige Sprung aus dem Stand, hoch und weit (roboter_robi_modell.gd, freigegeben, Nr. robi-3).
## Nur mit den Antrieben und dem Bodenkontakt: hier wird keinem Körper eine Kraft, ein Tempo oder eine Lage gegeben, nur Winkel-Ziele
## und Bein-Momente. Die Grenzen der Antriebe sind die normalen (Moment und Tempo; nahe am höchsten Tempo geben sie nichts mehr).
##
## Benutzung: er steht (roboter_robi_bewegung.gd, phase «stand»). miss() misst, was vor ihm liegt, und schlägt weite und hoehe vor oder
## sagt in «grund», warum es nicht geht. start(weite, hoehe) -> bool, dann jeden Physik-Schritt step(dt) statt bewegung.step(dt), danach
## modell.step(dt). Wenn «fertig»: uebergib(bewegung), ab dann wieder bewegung.step(dt). «gescheitert»: er liegt, roboter_robi_aufstehen.gd.
##
## Ablauf (phase = kurzer Text für die Anzeige):
##   «duckt sich»       Schwerpunkt tiefer und etwas vor die Mitte der Sohlen, Rumpf nach vorne, Arme nach hinten
##   «stösst sich ab»   die Beine geben die Bodenkraft, die ihn in _tp auf das Tempo vx / vy bringt. Dazu bekommt er einen Drehimpuls
##                      nach hinten (_drall_soll): die Beine schwingen im Flug nach vorne und heben ihn auf, sonst fiele er auf das Gesicht
##   «fliegt»           Wurfbahn; er zieht die Füsse hoch und stellt sie vor sich, dorthin, wo er das Tempo auffangen kann, aber
##                      nie zu nahe an die Kante
##   «federt ab», «richtet sich auf», «steht»   Gleichgewicht am Fangpunkt wie im Stand, Knie federn, dann hoch auf Stehhöhe
## Alles in den Massen des kleinen Robi (bei 2 × / 4 × antwortet roboter_robi_masse.gd). Messwerte: hub, hoch, weit, luft_t.

var G := 9.81                          # Schwerkraft (Regler im Labor)
# gesucht in der echten Physik (30.12.2026), je Wert mehrere Weiten und Höhen mit gestörten Startlagen
var DUCK := 0.20                       # m: so tief duckt er sich (tiefer: der Knöchel ist am Anschlag)
var DUCK_T := 0.7                      # s
var NEIG := -30.0                      # ° Rumpf beim Ducken
var X0_MAX := 0.07                     # m: höchstens so weit lehnt er sich vorher über die Zehen
var VY_MIN := 1.7                      # m/s beim Abheben, für höhere Sohlen mehr
var AB_H := 0.05                       # m: so weit unter der Stehhöhe hebt er ab
var LANG := 160.0                      # ° Knie: gestreckter stösst er nicht mehr
var V_STOSS := 1.1                     # m/s: so viel Tempo gibt der Abstoss allein; mehr holt er vorher beim Kippen nach vorne
var A_KIPP := 2.0                      # m/s²
var DRALL0 := 4.0                      # Nms: Drehimpuls beim Abheben …
var DRALL := 7.0                       # … mehr je m/s nach vorne …
var DRALL_H := 15.0                    # … und weniger je m Sohlenhöhe (angezogene Beine schwingen leichter)
var K_DRALL := 25.0                    # 1/s
var ARM_VOR := 80.0                    # ° Arme beim Abstossen …
var ARM_LUFT := -40.0                  # … und im Flug: sie schwingen zurück und halten den Rumpf auf
var Y_AB := 0.6                        # Anteil des Flugs, ab dem die Füsse wieder nach unten gehen
var M0 := 0.4                          # Tempo der Füsse am Anfang und …
var M1 := 0.6                          # … am Ende des Flugs (1 = still über dem Boden)
var LANDE_H := 0.90                    # m: Schwerpunkt über dem Boden beim Aufsetzen
var FANG := 0.6                        # so weit stellt er die Füsse voraus (Anteil des Fangpunkts)
var FEDER := 0.20                      # m: so tief federt er ein
var HOLEN := 40.0                      # 1/s²: … und so fest
const TEMPO_GRENZE := 0.92             # ab diesem Anteil des höchsten Tempos lässt das Moment nach
const SICHT := 2.0                     # m: so weit schaut miss() voraus
const RASTER := 0.02
const RAND := 0.05                     # m: so viel Boden bleibt vor und hinter der Sohle frei
const LUFT := 0.07                     # m: so viel höher als das Hindernis zieht er die Sohlen
# was er sicher kann: [normal, Power-Mode]
const HOCH_MAX := [0.25, 0.25]         # m: höchstes Hindernis
const WEIT_MAX := [1.05, 1.20]         # m: von Sohlenmitte zu Sohlenmitte
const SOHLE_MAX := [0.42, 0.60]        # m: so hoch zieht er die Sohlen höchstens
const STUFE_MAX := 0.15                # m: so viel höher oder tiefer darf der Landeplatz liegen

var m
var fertig := false
var gescheitert := false
var phase := ""
var grund := ""                        # warum start() nicht springt
var teil := ""                         # duck | kipp | stoss | luft | lande
var t := 0.0
var weite := 0.0
var hoehe := 0.0
var h_voll := 0.97
var yaw := 0.0
var hub := 0.0                         # gemessen: m, so viel höher als im Stand kommt der Schwerpunkt
var hoch := 0.0                        # gemessen: m, tiefste Sohle über dem Absprungboden am höchsten Punkt
var weit := 0.0                        # gemessen: m, von Sohlenmitte zu Sohlenmitte
var luft_t := 0.0
var info := {}
var vx := 0.0                          # Soll beim Abheben
var vy := 0.0
var H := Basis()
var _o := Vector3.ZERO                 # Mitte zwischen den Sohlen beim Absprung
var _z := Vector3.ZERO                 # Mitte am Ziel
var _c0 := Vector3.ZERO
var _tf := 0.4
var _tp := 0.3
var _v1 := 0.0
var _drall_soll := 0.0
var _x1 := 0.0
var _spiel := 0.0                      # m: so viel weiter vorne dürfte er auch landen
var _breit := {}
var _ab := {}
var _ruhig := 0.0
var _von := {}


func _init(modell) -> void:
	m = modell


func miss() -> Dictionary:
	"""was liegt vor ihm (Strahlen alle 2 cm auf drei Linien, bis SICHT)? {art: "frei" | "luecke" | "hindernis" | "stufe", ab: m von der Sohlenmitte bis dorthin,
	breite, hoch: m über seinem Boden, weite, hoehe: so ruft man start() auf, grund: "" oder warum er nicht springt}"""
	var x: Vector3 = flach(m.frame_of(m.becken).basis.x).normalized()
	var z := x.cross(Vector3.UP)
	var o := (sohle(-1) + sohle(1)) * 0.5
	var hs := []                                               # Boden je Stelle: höchster und tiefster Punkt der drei Linien (−9: keiner)
	for i in range(int(SICHT / RASTER)):
		var hi := -9.0
		var lo := 9.0
		for k in [-1.0, 0.0, 1.0]:
			var q: Vector3 = o + x * (RASTER * i) + z * (0.17 * k)
			var hit: Dictionary = m.strahl(q + Vector3(0, 1.2, 0), q - Vector3(0, 0.6, 0))
			var y := -9.0 if hit.is_empty() else float((hit["position"] as Vector3).y) - o.y
			hi = maxf(hi, y)
			lo = minf(lo, y)
		hs.append(Vector2(lo, hi))
	var r := {"art": "frei", "ab": 0.0, "breite": 0.0, "hoch": 0.0, "weite": 0.0, "hoehe": 0.15, "grund": ""}
	var i0 := -1                                               # hier beginnt es
	for i in range(hs.size()):
		if hs[i].x < -0.05 or hs[i].y > 0.05:
			i0 = i
			break
	if i0 < 0:
		return r
	r["ab"] = i0 * RASTER
	r["art"] = "luecke" if hs[i0].x < -0.05 else "hindernis"
	var n := int(ceil((_halb() + RAND) / RASTER))              # so viel ebener Boden vor und hinter der Sohlenmitte
	var ziel := -1
	for i in range(i0 + n, hs.size() - n):
		var lo := 9.0
		var hi := -9.0
		for k in range(i - n, i + n + 1):
			lo = minf(lo, hs[k].x)
			hi = maxf(hi, hs[k].y)
		if hi - lo < 0.02 and lo > -0.6 and (r["art"] == "luecke" or lo < 0.05 or i - i0 >= n + 2):
			ziel = i
			r["boden"] = hi
			break
	var gipfel := 0.0
	for i in range(i0, hs.size() if ziel < 0 else ziel - n + 1):
		gipfel = maxf(gipfel, hs[i].y)
	r["hoch"] = gipfel
	if gipfel > HOCH_MAX[_kraft()] + 0.005:
		r["grund"] = "zu hoch (%d cm)" % int(round(gipfel * 100.0))
		return r
	if ziel < 0:
		r["grund"] = "zu weit: kein Boden zum Landen in Sicht"
		return r
	if r["boden"] > 0.05:
		r["art"] = "stufe"
	r["breite"] = (ziel - n - i0) * RASTER
	r["weite"] = ziel * RASTER
	r["hoehe"] = maxf(0.15, gipfel + LUFT)
	if r["weite"] > WEIT_MAX[_kraft()]:
		r["grund"] = "zu weit (%d cm)" % int(round(r["weite"] * 100.0))
	elif absf(r["boden"]) > STUFE_MAX:
		r["grund"] = "Landeplatz zu hoch (%d cm)" % int(round(r["boden"] * 100.0)) if r["boden"] > 0.0 else "Landeplatz zu tief (%d cm)" % int(round(-r["boden"] * 100.0))
	return r


func _kraft() -> int:
	return 1 if m.power else 0


func _halb() -> float:
	return (m.u("fuss_vorne") + m.u("fuss_hinten")) * 0.5


func start(weite_m := 0.0, hoehe_m := 0.15) -> bool:
	"""springt nach vorne (0 = auf der Stelle): weite_m von Sohlenmitte zu Sohlenmitte, hoehe_m = so hoch zieht er die Sohlen über seinen Boden.
	false: er springt nicht, «grund» sagt warum, nichts ist verändert"""
	G = m.schwere()
	fertig = false
	gescheitert = false
	info = {}
	hoch = 0.0
	hub = 0.0
	weit = 0.0
	luft_t = 0.0
	grund = ""
	weite = maxf(weite_m, 0.0)
	hoehe = maxf(hoehe_m, 0.12)
	if weite > WEIT_MAX[_kraft()]:
		grund = "zu weit (%d cm)" % int(round(weite * 100.0))
	elif hoehe > SOHLE_MAX[_kraft()]:
		grund = "zu hoch (%d cm)" % int(round(hoehe * 100.0))
	elif not (m.fuss_kontakt(-1) and m.fuss_kontakt(1)) or m.com_tempo().length() > 0.25 or m.frame_of(m.becken).basis.y.y < 0.95:
		grund = "steht nicht ruhig"
	var x: Vector3 = flach(m.frame_of(m.becken).basis.x).normalized()
	yaw = atan2(-x.z, x.x)
	H = Basis(Vector3.UP, yaw)
	_o = (sohle(-1) + sohle(1)) * 0.5
	var ab := H.inverse() * (sohle(1) - sohle(-1))
	if grund == "" and absf(ab.x) > 0.10:
		grund = "Füsse stehen nicht nebeneinander"
	_z = _o + H.x * weite
	var hit: Dictionary = m.strahl(_z + Vector3(0, 0.6, 0), _z - Vector3(0, 0.6, 0))
	if grund == "" and hit.is_empty():
		grund = "kein Boden am Ziel"
	if grund != "":
		return false
	_z.y = float((hit["position"] as Vector3).y)
	_c0 = m.com()
	# Tempo beim Abheben: hoch genug für das Hindernis, dann weit genug
	vy = VY_MIN + 3.0 * clampf(hoehe - 0.20, 0.0, 0.40 if m.power else 0.12)
	vy = maxf(vy, sqrt(2.0 * G * maxf(0.02, _z.y - _o.y + 0.10)))
	_tf = _flug(vy)
	_tp = 2.0 * (DUCK - AB_H) / vy
	var lo := -3.0
	var hi := 3.0
	for k in range(24):                                    # Tempo, mit dem die Füsse dort landen
		vx = (lo + hi) * 0.5
		if _reicht(vx) < weite:
			lo = vx
		else:
			hi = vx
	_v1 = _vor_v(vx)
	_drall_soll = DRALL0 + DRALL * vx - DRALL_H * maxf(0.0, hoehe - 0.15)
	for s in [-1, 1]:
		_breit[s] = clampf((H.inverse() * (sohle(s) - _o)).z, -0.2, 0.2)
		m.bein[s]["art"] = "moment"
		m.bein[s]["reib"] = 0.0
	_merke()
	_neu("duck", "duckt sich")
	return true


func _acc_ref(a: float) -> float:
	return (60.0 * a - 180.0 * a * a + 120.0 * a * a * a) / (DUCK_T * DUCK_T) if a < 1.0 else 0.0


func _vorlage(v: float) -> float:
	"""m: so weit liegt der Schwerpunkt beim Beginn des Abstossens vor der Sohlenmitte"""
	return clampf(v * maxf(0.0, 0.86 / (G * _tp + vy) - _tp * 0.25), -X0_MAX, X0_MAX)


func _vor_v(v: float) -> float:
	return signf(v) * maxf(0.0, absf(v) - V_STOSS)


func _reicht(v: float) -> float:
	"""so weit kommen die Füsse mit dem Tempo v (m/s)"""
	var v1 := _vor_v(v)
	return _vorlage(v) + v1 * absf(v1) / A_KIPP * 0.5 + (v1 + v) * 0.5 * _tp + v * (_tf + FANG * sqrt(LANDE_H / G))


func _flug(v: float) -> float:
	return (v + sqrt(maxf(0.0, v * v + 2.0 * G * (h_voll - AB_H - LANDE_H - (_z.y - _o.y))))) / G


func _neu(x: String, text: String) -> void:
	teil = x
	phase = text
	t = 0.0


static func flach(v: Vector3) -> Vector3:
	return Vector3(v.x, 0, v.z)


func sohle(s: int) -> Vector3:
	return m.fuss_xf(s) * Vector3((m.u("fuss_vorne") - m.u("fuss_hinten")) * 0.5, -m.u("fuss_hoehe"), 0)


func _in_sohle(s: int, q: Vector3, rand := 0.012) -> Vector3:
	var F: Transform3D = m.fuss_xf(s)
	var o := sohle(s)
	var x := flach(F.basis.x).normalized()
	var z := flach(F.basis.z).normalized()
	var d := flach(q - o)
	var lx: float = (m.u("fuss_vorne") + m.u("fuss_hinten")) * 0.5 - rand
	var lz: float = m.u("fuss_breite") * 0.5 - rand
	return o + F.basis.x * clampf(d.dot(x), -lx, lx) + F.basis.z * clampf(d.dot(z), -lz, lz)


func _merke() -> void:
	_von = {}
	for sv in m.servos:
		_von[sv["id"]] = float(sv["target"])


func _arme(sk: float, el: float, tk: float, a: float) -> void:
	a = clampf(a, 0.0, 1.0)
	a = a * a * (3.0 - 2.0 * a)
	for q in ["l", "r"]:
		m.set_target("sk" + q, lerpf(_von["sk" + q], sk, a))
		m.set_target("el" + q, lerpf(_von["el" + q], el, a))
		m.set_target("sx" + q, lerpf(_von["sx" + q], 8.0, a))
	m.set_target("tk", lerpf(_von["tk"], tk, a))


func step(dt: float) -> void:
	if fertig or gescheitert:
		return
	G = m.schwere()
	t += dt
	var c: Vector3 = m.com()
	var v: Vector3 = m.com_tempo()
	var P: Transform3D = m.frame_of(m.becken)
	hoch = maxf(hoch, minf(sohle(-1).y, sohle(1).y) - _o.y) if teil in ["luft", "lande"] else 0.0
	match teil:
		"duck":
			var a := clampf(t / DUCK_T, 0.0, 1.0)
			var g := a * a * a * (10.0 - 15.0 * a + 6.0 * a * a)
			var gv := 30.0 * a * a * (1.0 - a) * (1.0 - a) / DUCK_T
			var ziel := _o + H.x * _vorlage(vx)
			ziel.y = _o.y + h_voll - DUCK
			var weg := ziel - _c0
			_arme(-45.0, 25.0, 0.0, a)
			var om := sqrt(G / maxf(c.y - _o.y, 0.4))
			var xs := flach(_c0 + weg * g)
			var acc := (flach(c) - (xs + (flach(c - xs) + flach(v) / om) * 2.2)) * om * om      # Fangpunkt halten
			acc.y = (_c0.y + weg.y * g - c.y) * 60.0 + (weg.y * gv - v.y) * 14.0 + _acc_ref(a) * weg.y
			_drueck(c, v, P, acc, deg_to_rad(NEIG) * g, 0.0, {-1: 0.5, 1: 0.5}, 1.0)
			if a >= 1.0 and (v.length() < 0.08 and absf(_neig() - NEIG) < 6.0 and flach(c - ziel).length() < 0.02 or t > DUCK_T + 0.6):
				_merke()
				_neu("kipp", "stösst sich ab")
		"kipp":
			var a := Vector3(signf(vx) * A_KIPP, 0, 0)
			var acc: Vector3 = H * (a + (a * t - H.inverse() * flach(v)) * 8.0)
			acc.y = (h_voll - DUCK + _o.y - c.y) * 60.0 - v.y * 14.0
			_drueck(c, v, P, acc, deg_to_rad(NEIG), 0.0, {-1: 0.5, 1: 0.5}, 1.0)
			if (H.inverse() * v).x * signf(vx) >= absf(_v1) or t > 0.5:
				_x1 = (H.inverse() * v).x
				_neu("stoss", "stösst sich ab")
		"stoss":
			var n := clampf(t / _tp, 0.0, 1.2)
			var ay := vy / _tp
			var ax := (vx - _x1) / _tp
			var b := Vector3(ax, 0, 0)
			var wv := Vector3(_x1 + ax * minf(t, _tp), 0, 0)
			var acc: Vector3 = H * (b + (wv - H.inverse() * flach(v)) * 10.0)
			acc.y = ay + (ay * t - v.y) * 12.0
			_arme(ARM_VOR, 45.0, 0.0, n * 1.1)
			var k := clampf((n - 0.1) / 0.9, 0.0, 1.0)
			var mz := _drall_soll * 6.0 * k * (1.0 - k) / (0.9 * _tp) + K_DRALL * (_drall_soll * k * k * (3.0 - 2.0 * k) - drall(c, v))
			_drueck(c, v, P, acc, deg_to_rad(NEIG) * (1.0 - n * n * 0.6), mz, {-1: 0.5, 1: 0.5}, 0.3, true)
			var lang := 0.0
			for s in [-1, 1]:
				lang = maxf(lang, float(m.servos[m.bein[s]["si"][3]]["angle"]) + 180.0)
			if v.y >= vy or lang > LANG or t > _tp * 1.6 or (t > 0.1 and not m.fuss_kontakt(-1) and not m.fuss_kontakt(1)):
				_abheben(c, v)
		"luft":
			luft_t += dt
			hub = maxf(hub, c.y - _o.y - h_voll)
			_in_luft(c, v, P, dt)
		"lande":
			_landen(c, v, P, dt)
	if teil != "luft" and (P.basis.y.y < 0.35 or c.y - minf(sohle(-1).y, sohle(1).y) < 0.40) or c.y < minf(_o.y, _z.y) - 0.1 or t > 8.0:
		gescheitert = true
		phase = "ist gestürzt"
		for s in m.bein:
			m.bein[s]["tau"] = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]


func _abheben(c: Vector3, v: Vector3) -> void:
	info["ab"] = {"v": v, "c": H.inverse() * (c - _o), "t": t, "tp": _tp, "vx": vx, "vy": vy, "L": drall(c, v), "w": m.dreh_von(m.becken).dot(H.z), "neig": _neig()}
	_merke()
	_neu("luft", "fliegt")
	luft_t = 0.0
	_spiel = 0.0                                               # so viel weiter vorne dürfte er auch landen (gleich hoher Boden)
	while _spiel < 0.34:
		var q := _z + H.x * (_spiel + 0.03 + _halb() + 0.02)
		var hit: Dictionary = m.strahl(q + Vector3(0, 0.4, 0), q - Vector3(0, 0.2, 0))
		if hit.is_empty() or absf(float((hit["position"] as Vector3).y) - _z.y) > 0.02:
			break
		_spiel += 0.03
	for s in [-1, 1]:
		_ab[s] = [sohle(s), m.fuss_xf(s).basis.orthonormalized()]
		m.bein[s]["art"] = "lage"
		m.bein[s]["tau"] = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
		for si in m.bein[s]["si"]:
			m.servos[si]["cmd"] = m.servos[si]["angle"]
	_tf = maxf(0.15, (v.y + sqrt(maxf(0.0, v.y * v.y + 2.0 * G * (c.y - _z.y - LANDE_H)))) / G)


func drall(c: Vector3, v: Vector3) -> float:
	"""Drehimpuls um den Schwerpunkt, um die Querachse (+ = nach hinten)"""
	var L := Vector3.ZERO
	for i in range(m.bodies.size()):
		L += (m.mitte_von(i) - c).cross(m.tempo_von(i) - v) * m.masse_von(i) + m.drall_von(i)
	return L.dot(H.z)


func _neig() -> float:
	return rad_to_deg(asin(clampf(m.frame_of(m.becken).basis.x.y, -1, 1)))


func _in_luft(c: Vector3, v: Vector3, P: Transform3D, dt: float) -> void:
	var rest := maxf(0.0, (v.y + sqrt(maxf(0.0, v.y * v.y + 2.0 * G * (c.y - _z.y - LANDE_H)))) / G)
	var a := clampf(luft_t / maxf(luft_t + rest, 0.01), 0.0, 1.0)
	# wo er die Füsse braucht: vor dem Schwerpunkt, am Fangpunkt
	var fang := c + flach(v) * (rest + FANG * sqrt(LANDE_H / G))
	var ziel := flach(fang)
	var d := (H.inverse() * (ziel - _z)).x
	ziel = flach(_z) + H.x * clampf(d, -0.04, _spiel) + H.z * clampf((flach(fang) - flach(_z)).dot(H.z), -0.08, 0.08)
	# der Weg der Füsse gegenüber dem Schwerpunkt: weich von hinten nach vorne, beim Aufsetzen stehen sie über dem Boden fast still
	var T := luft_t + rest
	var a2 := a * a
	var a3 := a2 * a
	var weg := -flach(v) * T
	var c0 := flach(c) - flach(v) * luft_t
	var c1 := flach(c) + flach(v) * rest
	var auf := clampf(a / 0.38, 0.0, 1.0)
	var ab := clampf((a - Y_AB) / (1.0 - Y_AB), 0.0, 1.0)
	_arme(ARM_LUFT, 20.0, 0.0, a * 1.1)
	for s in [-1, 1]:
		var von: Vector3 = _ab[s][0]
		var r0 := flach(von) - c0
		var r1 := ziel + H.z * float(_breit[s]) - c1
		var q := flach(c) + r0 * (2.0 * a3 - 3.0 * a2 + 1.0) + weg * M0 * (a3 - 2.0 * a2 + a) + r1 * (3.0 * a2 - 2.0 * a3) + weg * M1 * (a3 - a2)
		var oben: float = maxf(_o.y + hoehe, _z.y + LUFT)
		oben = minf(oben, c.y - 0.36)
		q.y = lerpf(von.y, oben, auf * (2.0 - auf)) if a < Y_AB else lerpf(oben, _z.y, ab * ab * (2.0 - ab))
		if rest <= 0.0:
			q.y -= 0.03
		var R: Basis = (_ab[s][1] as Basis).slerp(H, clampf(a / 0.4, 0.0, 1.0))
		var F := Transform3D(R, q + R * Vector3(-(m.u("fuss_vorne") - m.u("fuss_hinten")) * 0.5, m.u("fuss_hoehe"), 0))
		var w: Array = m.bein_ik(s, P.affine_inverse() * F)
		for k in range(6):
			m.servos[m.bein[s]["si"][k]]["target"] = w[k]
	if luft_t > 0.12 and a > 0.5 and (m.fuss_kontakt(-1) or m.fuss_kontakt(1)) or luft_t > 1.5:
		info["auf"] = {"v": v, "c": H.inverse() * (c - (sohle(-1) + sohle(1)) * 0.5), "neig": _neig(), "luft": luft_t}
		weit = (H.inverse() * ((sohle(-1) + sohle(1)) * 0.5 - _o)).x
		_merke()
		_neu("lande", "federt ab")
		_c0 = c
		_ruhig = 0.0


func _landen(c: Vector3, v: Vector3, P: Transform3D, dt: float) -> void:
	var last := {-1: 0.0, 1: 0.0}
	for s in [-1, 1]:
		if m.bein[s]["art"] == "lage" and (m.fuss_kontakt(s) or t > 0.06):
			m.bein[s]["art"] = "moment"
		if m.bein[s]["art"] == "moment":
			last[s] = 1.0
	var su: float = last[-1] + last[1]
	if su == 0.0:
		return
	last[-1] /= su
	last[1] /= su
	var boden: float = sohle(-1).y * last[-1] + sohle(1).y * last[1]
	var mitte := flach(sohle(-1)) * float(last[-1]) + flach(sohle(1)) * float(last[1])
	var h := c.y - boden
	var om := sqrt(G / maxf(h, 0.3))
	var xi := flach(c) + flach(v) / om
	# senkrecht: weich einfedern, dann langsam hoch
	var h_soll := lerpf(h_voll - FEDER, h_voll, smoothstep(0.35, 1.3, t))
	var ay := (h_soll - h) * HOLEN + (0.0 - v.y) * 9.0
	var ax := (flach(c) - (mitte + (xi - mitte) * 1.9)) * om * om
	_arme(0.0, 18.0, 0.0, t / 0.8)
	var acc := ax
	acc.y = ay
	_drueck(c, v, P, acc, 0.0, 0.0, last, 0.7)
	if t > 0.6:
		phase = "richtet sich auf"
	_ruhig = _ruhig + dt if absf(h - h_voll) < 0.04 and v.length() < 0.08 and P.basis.y.y > 0.985 else 0.0
	if _ruhig > 0.25:
		fertig = true
		phase = "steht"


func _drueck(c: Vector3, v: Vector3, P: Transform3D, acc: Vector3, neig: float, mz: float, last: Dictionary, opfer := 0.3, abstoss := false) -> void:
	"""die Beine geben genau die Momente, die die Bodenkraft M · (acc + g) und das Moment für den Rumpf ergeben (wie roboter_robi_bewegung.gd)"""
	var M: float = m.total_mass
	var fz := M * clampf(G + acc.y, 0.2 * G, 4.0 * G)
	var q := (H * Basis(Vector3.BACK, neig) * P.basis.orthonormalized().inverse()).get_rotation_quaternion()
	if q.w < 0:
		q = -q
	var e := Vector3(q.x, q.y, q.z) * 2.0
	var w: Vector3 = m.dreh_von(m.becken)
	var Mo := e * 700.0 - w * 100.0
	Mo = Vector3(clampf(Mo.x, -150, 150), clampf(e.y * 200.0 - w.y * 25.0, -30.0, 30.0), clampf(Mo.z, -150, 150))
	if abstoss:                                                # der Drehimpuls zählt, nicht mehr die Lage des Rumpfs
		Mo += H.z * (clampf(mz, -220.0, 220.0) - Mo.dot(H.z))
	var A := flach(sohle(-1))
	var B := flach(sohle(1))
	var boden: float = sohle(-1).y * last[-1] + sohle(1).y * last[1]
	var h := maxf(c.y - boden, 0.3)
	var pc := flach(c) - flach(acc) * M * h / fz
	var schub := Vector3(Mo.z, 0, -Mo.x) / fz
	var pt := pc + schub
	if last[-1] > 0.0 and last[1] > 0.0:
		var l := clampf((pt - A).dot(B - A) / maxf((B - A).length_squared(), 0.001), 0.05, 0.95)
		last = {-1: 1.0 - l, 1: l}
	var ab := pt - (A * float(last[-1]) + B * float(last[1]))
	var pf := {}
	var pi := Vector3.ZERO
	for s in [-1, 1]:
		pf[s] = _in_sohle(s, flach(sohle(s)) + ab)
		pi += flach(pf[s]) * float(last[s])
	var zuviel := pt - pi
	if zuviel.length() > 0.001:
		schub -= zuviel.limit_length(schub.length()) * opfer
	var f := (flach(c) - (pi - schub)) * (fz / h)
	f = f.limit_length(fz * 0.6)
	f.y = fz
	for s in [-1, 1]:
		if m.bein[s]["art"] == "moment":
			_momente(s, f * float(last[s]), pf[s], Mo.y * float(last[s]))


func _momente(s: int, f: Vector3, wo: Vector3, my: float) -> void:
	var L: Dictionary = m.bein[s]
	var kr := f
	var mo := wo.cross(f) + Vector3(0, my, 0)
	var vmax := deg_to_rad(float(m.p["tempo_servo"])) * (1.6 if m.power else 1.0) * float(m.stoss)
	for k in range(5, -1, -1):
		var bi: int = L["bi"][k]
		var sv: Dictionary = m.servos[L["si"][k]]
		var g := Vector3(0, -G * m.masse_von(bi), 0)
		kr += g
		mo += m.mitte_von(bi).cross(g)
		var pa: Transform3D = m.frame_of(sv["parent"])
		var ax: Vector3 = pa.basis * (sv["axis"] as Vector3)
		var o: Vector3 = m.frame_of(bi).origin
		var tau := -(mo - o.cross(kr)).dot(ax)
		var rel: float = (m.dreh_von(bi) - m.dreh_von(sv["parent"])).dot(ax)
		tau -= rel * 2.0
		info["tempo"] = maxf(info.get("tempo", 0.0), absf(rel) / vmax)
		if tau * rel > 0.0:                                    # nahe am höchsten Tempo gibt der Antrieb nichts mehr
			tau *= clampf((1.0 - absf(rel) / vmax) / (1.0 - TEMPO_GRENZE), 0.0, 1.0)
		if absf(rel) > vmax:
			tau -= signf(rel) * (absf(rel) - vmax) * 40.0
		if k == 3 and float(sv["angle"]) > -4.0:
			tau -= (float(sv["angle"]) + 4.0) * 12.0
		var o1 := float(sv["max"]) - (4.0 if k == 3 else 0.0)
		if k != 3 and float(sv["angle"]) > o1:
			tau -= (float(sv["angle"]) - o1) * 12.0
		elif float(sv["angle"]) < float(sv["min"]):
			tau += (float(sv["min"]) - float(sv["angle"])) * 12.0
		if teil == "stoss":
			var lim: float = float(m.p[sv["mk"]]) * (2.5 if m.power else 1.0) * float(m.stoss_kraft)
			info["last"] = maxf(info.get("last", 0.0), minf(1.0, absf(tau) / lim))
		L["tau"][k] = tau


func uebergib(b) -> bool:
	"""gibt an das Gleichgewicht zurück (roboter_robi_bewegung.gd). false = es übernimmt noch nicht: weiter step(), später nochmals"""
	if not b.uebernimm():
		fertig = false
		_ruhig = 0.0
		return false
	return true
