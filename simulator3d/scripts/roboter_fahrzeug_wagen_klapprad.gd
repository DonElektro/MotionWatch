extends RefCounted
## Roboter-Labor, Wanderwagen Schritt 2: das Klapprad (Ø 30 cm), das vorne ausfährt - Bodenkraft, Lenkung und Bild. Gebraucht von
## roboter_fahrzeug_wagen_fahren.gd (Mitfahren und Zugbügel); beim Ziehen an der Deichsel gibt es dieses Objekt nicht.
##
## Kraft: gerechnet wie die beiden grossen Räder (roboter_fahrzeug_modell.gd: Kugel entlang der Federachse, Feder + Dämpfer, Haft-Anker
## mit Haftkreis und Stribeck, Stufen über _rad_geometrie), aber ohne Motor: es rollt, lenkt, trägt und bremst. Kleineres Rad = mehr
## Rollwiderstand (× 25 / 15). Die Kraft geht am Berührpunkt auf den Wagen, sonst nichts.
## Bremse: eine kleine Scheibe (bremse in N·m, von roboter_fahrzeug_wagen_fahren.gd). In Fahrt höchstens BREMS_HAFT der Haftung am Boden, und
## rutscht es, lässt sie nach (ABS), damit es weiter lenkt; bremse_v = Tempo, auf das sie bremst (sanft anhalten). Im Stand hält sie das Rad fest, soweit es haftet.
## Ausfahren (f = 0 … 1): das Rad liegt flach unter dem Bug, senkt sich und stellt sich dabei auf, fährt zwischen den beiden Gummi-Kufen nach
## vorne und drückt sich am Schluss auf den Boden. Es hängt an einem Joch, das links und rechts aus dem Rahmen gleitet.

const R := 0.15                        # m
const BREIT := 0.06
const X_VORN := 0.62                   # m vor der Mitte des Wagens
const X_KLAPP := 0.32
const H_KLAPP := 0.31                  # Höhe der Nabe eingeklappt
const H_UNTEN := 0.185                 # … aufgestellt unter der Wanne (die Wanne beginnt bei 0.34)
const FEDERWEG := 0.06
const RUHE := 0.17                     # Einfederung in Ruhe (Anteil)
const FEDER := 15000.0                 # N/m
const DAEMPFER := 900.0                # N·s/m
const MASSE := 1.2                     # kg (das Rad allein, für seine Drehträgheit)
const BREMSE := 120.0                  # N·m: mehr schafft die Scheibe nicht (am 30°-Hang liegen rund 900 N auf diesem Rad)
const BREMS_HAFT := 0.9
const LENK_TEMPO := 90.0               # °/s
const JOCH_H := 0.36                   # Höhe des Jochs über dem Boden
const AUF := 0.4                       # bis hier steht es auf, danach fährt es nach vorne

var w                                  # roboter_fahrzeug_wagen.gd
var f := 0.0                           # ausgefahren 0 … 1
var phi := 0.0                         # rad, + = links
var phi_t := 0.0
var fn := 0.0                          # N
var pc := Vector3.ZERO                 # Berührpunkt (Welt)
var kontakt := false
var gleitet := false
var kraft := Vector3.ZERO              # N, dieser Schritt auf den Wagen
var spin := 0.0
var bremse := 0.0                      # N·m, verlangt
var bremse_v := 0.0                    # m/s: langsamer bremst sie es nicht
var abs_f := 1.0
var bremskraft := 0.0                  # N am Boden, dieser Schritt
var _q: PhysicsShapeQueryParameters3D
var _d := {}                           # what _rad_geometrie() wants to know of a wheel
var _teile := {}                       # pictures
var _bei: Node3D


func _init(wagen) -> void:
	w = wagen
	null_stellen()


func null_stellen() -> void:
	_d = {"steil": false, "comp": FEDERWEG * RUHE, "fax": 0.0, "w": 0.0, "e": [Vector2.ZERO, Vector2.ZERO], "zug": 0.0}
	phi = 0.0
	phi_t = 0.0
	fn = 0.0
	kontakt = false
	kraft = Vector3.ZERO
	bremse = 0.0
	bremse_v = 0.0
	bremskraft = 0.0


# ---- Lage ---------------------------------------------------------------------------------------------------------------------
func stellung() -> Array:
	"""[x, Höhe der frei hängenden Nabe, aufgestellt 0 … 1] zu f"""
	if f < AUF:
		var a := smoothstep(0.0, AUF, f)
		var t := a * PI * 0.5
		# (as low as the tilted wheel needs it: its top edge never touches the tub)
		return [X_KLAPP, minf(H_KLAPP, 0.335 - (R - 0.03) * sin(t) - 0.03), a]
	var b := smoothstep(AUF, 1.0, f)
	return [lerpf(X_KLAPP, X_VORN, b), lerpf(H_UNTEN, R - FEDERWEG * RUHE, smoothstep(0.75, 1.0, f)), 1.0]


func oben_lokal() -> Vector3:
	"""oberes Ende des Federwegs (Wagen-Koordinaten)"""
	var s := stellung()
	return Vector3(s[0], w.h_lokal(s[1]) + FEDERWEG, 0)


func nabe_lokal() -> Vector3:
	return oben_lokal() - Vector3(0, FEDERWEG - (float(_d["comp"]) if kontakt else 0.0), 0)


func traegt() -> bool:
	return f >= 1.0


func hinstellen(last: float) -> void:
	"""im Stand mit dieser Last (N)"""
	null_stellen()
	_d["comp"] = clampf(last / FEDER, 0.0, FEDERWEG)
	fn = last
	pc = w._xf() * (nabe_lokal() - Vector3(0, R, 0))
	kontakt = true


# ---- Kraft --------------------------------------------------------------------------------------------------------------------
func schritt(dt: float) -> void:
	"""ein Physik-Schritt: Lenkwinkel nachführen, Kraft am Boden auf den Wagen geben"""
	phi = move_toward(phi, phi_t if traegt() else 0.0, deg_to_rad(LENK_TEMPO) * dt)
	kraft = Vector3.ZERO
	kontakt = false
	gleitet = false
	fn = 0.0
	bremskraft = 0.0
	var st = w._strahlen()
	if st == null or f <= AUF:
		return
	if _q == null:
		var ku := SphereShape3D.new()
		ku.radius = R * w.g
		_q = PhysicsShapeQueryParameters3D.new()
		_q.shape = ku
		_q.collision_mask = w.LAYER_GELAENDE
		_q.exclude = [w.chassis.get_rid()]
	var xf: Transform3D = w._xf()
	var bas := xf.basis.orthonormalized()
	var up := bas.y
	var h := bas.x * cos(phi) - bas.z * sin(phi)
	var achse := up.cross(h).normalized()
	var oben := xf * oben_lokal()
	var c_w: Vector3 = xf * w.com_lokal
	var v: Vector3 = w._v()
	var om: Vector3 = w._om()
	var q_alt = w._q                                       # the geometry asks with the sphere of this wheel
	w._q = _q
	var geo: Dictionary = w._rad_geometrie(st, _d, oben, up, h, achse, FEDERWEG, R, FEDER, DAEMPFER, dt)
	w._q = q_alt
	_d["comp"] = geo["comp"]
	var m_rad: float = w.total_mass / 3.0
	var K := []
	if str(geo["boden"]) != "":
		var nrm: Vector3 = geo["nrm"]
		var p: Vector3 = geo["pc"]
		var xdot := clampf(-(v + om.cross(oben - c_w)).dot(nrm) / maxf(nrm.dot(up), 0.3), -3.0, 3.0)
		var fs := maxf(0.0, FEDER * float(geo["comp"]) + DAEMPFER * xdot)
		var plus := 0.0
		if float(geo["tief"]) > 0.0:                         # bottomed out: the rubber stop
			var ks := minf(FEDER * 20.0, 0.2 * m_rad / (dt * dt))
			plus = maxf(0.0, ks * minf(float(geo["tief"]), 0.05) - sqrt(ks * m_rad) * (v + om.cross(p - c_w)).dot(nrm))
		var ft0 := achse.cross(nrm).normalized()
		var n := maxf(0.0, fs - float(_d["fax"])) / maxf(nrm.dot(up) + float(_d["zug"]) * ft0.dot(up), 0.3) + plus
		if n > 0.0:
			K.append({"slot": 0, "p": p, "n": nrm, "fn": n, "boden": str(geo["boden"]), "seite": false})
	var wand: Dictionary = geo["wand"]
	if not wand.is_empty():
		var kw := minf(w.WAND_K, 0.3 * m_rad / (dt * dt))
		var nw := maxf(0.0, kw * minf(float(wand["pen"]), 0.06) - sqrt(kw * m_rad) * (v + om.cross((wand["p"] as Vector3) - c_w)).dot(wand["n"]))
		if nw > 0.0:
			K.append({"slot": 1, "p": wand["p"], "n": wand["n"], "fn": nw, "boden": str(wand["boden"]), "seite": bool(wand["seite"])})
	_d["fax"] = 0.0
	if K.is_empty():
		_d["e"] = [Vector2.ZERO, Vector2.ZERO]
		_d["zug"] = 0.0
		return
	kontakt = true
	var a := (0.5 * MASSE * R * R + 5.0e-4) / dt
	var w_alt := float(_d["w"])
	var sA := 0.0
	var sAv := 0.0
	for c in K:                                            # the tyre as a brush with an anchor, exactly like the big wheels
		var ft := achse.cross(c["n"])
		if bool(c["seite"]) or ft.length() < 0.3:
			continue
		ft = ft.normalized()
		var bd: Dictionary = w.BODEN.get(str(c["boden"]), w.BODEN["labor"])
		var haft: float = w.bp["haftung"]
		var vc := v + om.cross((c["p"] as Vector3) - c_w)
		var re := maxf(R - float(bd["sinken"]), 0.05) if int(c["slot"]) == 0 else R
		var mu := float(bd["mu"]) * haft
		var m_t: float = minf(maxf(float(c["fn"]), 1.0) / 9.81, m_rad) * w.haft_masse
		var k := maxf(minf(mu * float(c["fn"]) / w.ANKER_WEG, 0.3 * m_t / (dt * dt)), 1.0)
		var sigma := maxf(mu * float(c["fn"]) / k / float(bd["v0"]), 0.01)
		c["ft"] = ft
		c["lt"] = (c["n"] as Vector3).cross(ft).normalized()
		c["vx"] = vc.dot(ft)
		c["vy"] = vc.dot(c["lt"])
		c["r"] = re
		c["k"] = k
		c["lam"] = absf(w_alt * re) * dt / sigma
		var cd := minf(1.2 * sqrt(k * m_t), 0.3 * m_t / dt) / (1.0 + maxf(absf(float(c["vx"])), absf(w_alt * re)) / 0.3)
		c["A"] = k * dt / (1.0 + float(c["lam"])) + cd
		var e: Vector2 = _d["e"][int(c["slot"])]
		c["B"] = k * e / (1.0 + float(c["lam"]))
		c["mu"] = mu
		c["mug"] = float(bd["gleit"]) * haft
		c["roll"] = float(bd["roll"]) * 0.25 / R
		sA += re * re * float(c["A"])
		sAv += re * (float(c["A"]) * float(c["vx"]) - (c["B"] as Vector2).x)
	var tb := clampf(bremse, 0.0, BREMSE) if traegt() else 0.0
	if absf(w_alt * R) > 0.15:                             # rolling: it never locks
		var haelt := 0.0
		for c in K:
			if c.has("ft"):
				haelt += float(c["mu"]) * float(c["fn"]) * float(c["r"])
		tb = minf(tb, BREMS_HAFT * abs_f * haelt)
	var traege := a + sA
	var frei := (a * w_alt + sAv) / traege
	var wn := _gebremst(a * w_alt + sAv, a + sA, tb)
	for lauf in 2:                                         # the second time with the sliding contacts at their limit
		var fest := 0.0
		var sA2 := 0.0
		var sAv2 := 0.0
		for c in K:
			if not c.has("ft"):
				continue
			var s := Vector2(wn * float(c["r"]) - float(c["vx"]), -float(c["vy"]))
			var f2: Vector2 = s * float(c["A"]) + (c["B"] as Vector2)
			var lim: float = (float(c["mug"]) + (float(c["mu"]) - float(c["mug"])) * exp(-s.length() / w.STRIBECK_V)) * float(c["fn"])
			c["fest"] = f2.length() > lim
			c["s"] = s
			c["f2"] = f2.limit_length(lim)
			if c["fest"]:
				fest += float(c["r"]) * (c["f2"] as Vector2).x
				gleitet = true
			else:
				sA2 += float(c["r"]) * float(c["r"]) * float(c["A"])
				sAv2 += float(c["r"]) * (float(c["A"]) * float(c["vx"]) - (c["B"] as Vector2).x)
		if lauf == 0 and gleitet:
			wn = _gebremst(a * w_alt + sAv2 - fest, a + sA2, tb)
			traege = a + sA2
			frei = (a * w_alt + sAv2 - fest) / traege
		else:
			break
	var ee := [Vector2.ZERO, Vector2.ZERO]
	for c in K:
		var fo: Vector3 = (c["n"] as Vector3) * float(c["fn"])
		if c.has("ft"):
			var f2: Vector2 = c["f2"]
			var i := int(c["slot"])
			ee[i] = f2 / float(c["k"]) if c["fest"] else ((_d["e"][i] as Vector2) + (c["s"] as Vector2) * dt) / (1.0 + float(c["lam"]))
			var fr := -float(c["roll"]) * float(c["fn"]) * tanh(float(c["vx"]) / 0.05) if i == 0 else 0.0
			fo += (c["ft"] as Vector3) * (f2.x + fr) + (c["lt"] as Vector3) * f2.y
			if i == 0:
				_d["zug"] = lerpf(float(_d["zug"]), clampf(f2.x / maxf(float(c["fn"]), 0.1), -1.5, 1.5), 0.3)
		w._kraft(fo, (c["p"] as Vector3) - xf.origin)
		kraft += fo
		if int(c["slot"]) == 1:
			_d["fax"] = float(_d["fax"]) + fo.dot(up)
	_d["e"] = ee
	_d["w"] = wn
	abs_f = abs_neu(abs_f, absf(wn * R - (v + om.cross((K[0]["p"] as Vector3) - c_w)).dot(h)), dt)
	bremskraft = absf(frei - wn) * traege / R
	fn = K[0]["fn"]
	pc = K[0]["p"]
	spin = wrapf(spin + wn * dt, -PI, PI)


static func abs_neu(f: float, gleiten: float, dt: float) -> float:
	"""ABS: gleiten = m/s, um die der Reifen am Boden rutscht -> Anteil der Bremse"""
	return maxf(0.7, f * (1.0 - 25.0 * dt)) if gleiten > 0.2 else minf(1.0, f + 4.0 * dt)


func _gebremst(moment: float, traege: float, tb: float) -> float:
	"""rad/s des Rads nach diesem Schritt: die Scheibe nimmt höchstens tb N·m und dreht es nie rückwärts"""
	var frei := moment / traege
	var soll := signf(frei) * minf(absf(frei), maxf(0.0, bremse_v) / R)
	return move_toward(frei, soll, tb / traege)


# ---- Bild ---------------------------------------------------------------------------------------------------------------------
func bild_bauen(bei: Node3D) -> void:
	_bei = bei
	var alu: Material = w._mat(Color(0.62, 0.64, 0.66), 0.4, 0.5)
	var dunkel: Material = w._mat(Color(0.12, 0.13, 0.13))
	var lenk := Node3D.new()                               # steering (about the upright axis) > wheel > spin
	bei.add_child(lenk)
	var kipp := Node3D.new()
	lenk.add_child(kipp)
	var dreh := Node3D.new()
	kipp.add_child(dreh)
	w._torus(dreh, R - BREIT, R, Transform3D(), w._mat(Color(0.08, 0.08, 0.08), 0.95))
	w._zyl(dreh, 0.095, 0.03, Transform3D(), alu)
	for i in 5:                                            # one sees it turn
		var q := TAU * i / 5.0
		w._kasten(dreh, Vector3(0.02, 0.034, 0.02), Vector3(cos(q), 0, sin(q)) * 0.07, w._mat(Color(0.9, 0.55, 0.1)) if i == 0 else dunkel)
	w._zyl(dreh, 0.066, 0.004, Transform3D(Basis(), Vector3(0, -0.038, 0)), w._mat(Color(0.75, 0.76, 0.78), 0.25, 0.8))    # brake disc
	w._kasten(kipp, Vector3(0.034, 0.012, 0.034), Vector3(-0.055, -0.038, 0.0), w._mat(Color(0.75, 0.15, 0.1)))            # caliper (does not turn)
	w._zyl(kipp, 0.012, 0.11, Transform3D(), dunkel)
	_teile = {"lenk": lenk, "kipp": kipp, "dreh": dreh}
	for s in ["gl", "gr", "kopf"]:
		_teile[s] = w._zyl(bei, 0.011 if s != "kopf" else 0.02, 1.0, Transform3D(), alu if s != "kopf" else dunkel)
	_teile["bruecke"] = w._kasten(bei, Vector3(0.03, 0.02, 0.13), Vector3.ZERO, alu)
	_teile["joch"] = w._kasten(bei, Vector3(0.035, 0.03, 0.36), Vector3.ZERO, alu)
	for s in [-1, 1]:
		_teile["rohr%d" % s] = w._kasten(bei, Vector3(0.30, 0.022, 0.022), Vector3.ZERO, w._mat(Color(0.35, 0.36, 0.38), 0.4, 0.5))


func weg() -> void:
	for t in _teile.values():
		if is_instance_valid(t) and (t as Node).get_parent() == _bei:
			(t as Node).queue_free()
	_teile = {}


func stab(mi: MeshInstance3D, a: Vector3, b: Vector3) -> void:
	"""ein Rohr der Länge 1 zwischen zwei Punkte legen"""
	var y := b - a
	if y.length() < 1e-4:
		y = Vector3(0, 1e-4, 0)
	var x := y.cross(Vector3(0.02, 0.01, 1)).normalized()
	mi.transform = Transform3D(Basis(x, y, x.cross(y).normalized()), (a + b) * 0.5)


func bild() -> void:
	if _teile.is_empty():
		return
	var s := stellung()
	var n := nabe_lokal()
	var bd: Dictionary = w.BODEN.get("labor")
	(_teile["lenk"] as Node3D).transform = Transform3D(Basis(Vector3.UP, phi), n - Vector3(0, float(bd["sinken"]), 0))
	(_teile["kipp"] as Node3D).rotation = Vector3(PI * 0.5 * float(s[2]), 0, 0)
	(_teile["dreh"] as Node3D).rotation = Vector3(0, -spin, 0)
	# the yoke slides out of the frame with the wheel
	var jx := lerpf(0.517, X_VORN, smoothstep(AUF, 1.0, f))
	var jo := Vector3(jx, w.h_lokal(JOCH_H), 0)
	(_teile["joch"] as Node3D).position = jo
	for q in [-1, 1]:
		(_teile["rohr%d" % q] as Node3D).position = jo + Vector3(-0.15, 0, q * 0.162)
	var quer := Basis(Vector3.UP, phi) * (Vector3.UP.lerp(Vector3(0, 0, 1), float(s[2]))).normalized() * lerpf(0.022, 0.047, float(s[2]))
	var kopf := jo - Vector3(0, 0.018, 0)
	(_teile["bruecke"] as Node3D).transform = Transform3D(Basis(Vector3.UP, phi), kopf)
	(_teile["bruecke"] as Node3D).scale.z = quer.length() * 2.0 / 0.11
	var br := Basis(Vector3.UP, phi) * Vector3(0, 0, quer.length())
	stab(_teile["gl"], n - quer, kopf - br)
	stab(_teile["gr"], n + quer, kopf + br)
	stab(_teile["kopf"], jo - Vector3(0, 0.02, 0), jo + Vector3(0, 0.05, 0))
