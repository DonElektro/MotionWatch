extends RefCounted
## Roboter-Labor «Vierbeiner Pro»: der Kamera-Arm (Besitzer 23.12.2026). 3 Antriebe (ay schwenken, ah heben, ak knicken); die Kamera
## schaut entlang des Unterarms. «auto»: er schaut in Laufrichtung und hält das Bild ruhig (die Neigung des Körpers wird jeden Schritt
## weggerechnet), blick = von Hand dazu (rechter Stick). «mulde»: zusammengefaltet im Körper, unter der Oberseite.
## Auf dem Rücken: um 180° geschwenkt und auf der anderen Seite nach oben - das Bild ist wieder aufrecht.

const HEBEL := {"normal": 55.0, "flach": 0.0, "hoch": 90.0, "tief": -90.0}   # ° Oberarm über der Waagrechten: wie weit oben die Kamera ist
const MULDE := {"ay": 0.0, "ah": 180.0, "ak": -180.0}

var m                                  # roboter_pro_modell.gd
var art := "auto"                      # auto | mulde | hand (Regler)
var hebel := "normal"                  # normal | hoch | tief (unter den Körper)
var hoehe := 0.0                       # ° dazu von Hand (SpaceMouse: Kamera-Arm höher / tiefer)
var fest := false                      # the look was set with the slider: it stays, also while walking
var blick := Vector2.ZERO              # ° von Hand: x + = links, y + = hoch
var lauf := 0.0                        # ° wohin er läuft, gegen die Körper-Richtung (+ links), weich
var flach := false                     # the body is low (crawling): the camera stays low, too
var kopf := false                      # stands / walks on its back (from the motion, so that it does not flicker while it falls)
var _az := 0.0
var _h := 55.0
var _el := 0.0


func step(dt: float, richtung: float) -> void:
	"""richtung: ° of the walk against the heading of the body (+ left); called before the model"""
	if m == null or m.arm_bi.is_empty() or art == "hand":
		return
	if art == "mulde":
		_falten()
		return
	lauf = rad_to_deg(lerp_angle(deg_to_rad(lauf), deg_to_rad(richtung), clampf(dt * 2.0, 0.0, 1.0)))
	var tief := hebel == "tief"
	_az = move_toward(_az, clampf(wrapf(lauf + blick.x, -180.0, 180.0), -170.0, 170.0) if not tief else 180.0 + clampf(blick.x, -60.0, 60.0), 180.0 * dt)
	_el = move_toward(_el, clampf(blick.y + (-25.0 if tief else 0.0), -80.0, 80.0), 120.0 * dt)
	var B: Basis = m.body_xf().basis.orthonormalized()
	var fx := B.x
	fx.y = 0.0
	fx = fx.normalized() if fx.length() > 0.1 else Vector3.RIGHT
	var lvl := Basis(fx, Vector3.UP, fx.cross(Vector3.UP))
	var a := deg_to_rad(_az)
	var e := deg_to_rad(_el)
	var d: Vector3 = B.inverse() * (lvl * Vector3(cos(e) * cos(a), sin(e), -cos(e) * sin(a)))
	var ay := rad_to_deg(atan2(-d.z, d.x))
	var eb := rad_to_deg(asin(clampf(d.y, -1.0, 1.0)))
	var hb: float = HEBEL["flach"] if flach and hebel == "normal" else float(HEBEL.get(hebel, 55.0))
	_h = move_toward(_h, hb if hoehe == 0.0 else clampf(hb + hoehe, 0.0, 90.0), 160.0 * dt)
	var h := _h
	if kopf:                                                # the other solution: turned by 180°, over the other side
		ay = wrapf(ay + 180.0, -180.0, 180.0)
		var ah := h - 180.0 if h - 180.0 >= -140.0 else h + 180.0
		_ziel(_nah(ay, float(_sv("ay")["cmd"])), ah, (-180.0 if ah < 0.0 else 180.0) - eb - ah)
	else:
		_ziel(_nah(ay, float(_sv("ay")["cmd"])), h, eb - h)


func _falten() -> void:
	"""first turn straight, then lift back over the front edge into the trough"""
	var ay: Dictionary = _sv("ay")
	var gerade := absf(float(ay["angle"])) < 12.0
	_ziel(0.0, MULDE["ah"] if gerade else maxf(90.0, float(_sv("ah")["cmd"])), MULDE["ak"])


func waehle(a: String) -> void:
	"""normal | hoch | tief (unter den Körper) | mulde"""
	art = "mulde" if a == "mulde" else "auto"
	hebel = a if HEBEL.has(a) else "normal"
	hoehe = 0.0


func hoeher(grad: float) -> void:
	"""den Oberarm von Hand heben (+) oder senken (−), zwischen flach und senkrecht; aus der Mulde und von unten nur nach oben"""
	if art == "mulde" or hebel == "tief":
		if grad <= 0.0:
			return
		waehle("flach")
	art = "auto"
	hoehe = clampf(hoehe + grad, -float(HEBEL[hebel]), 90.0 - float(HEBEL[hebel]))


func in_mulde() -> bool:
	return absf(float(_sv("ah")["angle"]) - 180.0) < 12.0 and absf(float(_sv("ak")["angle"]) + 180.0) < 15.0 and absf(float(_sv("ay")["angle"])) < 12.0


static func _nah(w: float, ref: float) -> float:
	"""the same angle, as near as possible to ref, inside ± 200"""
	for k in [-360.0, 360.0]:
		if absf(w + k) <= 200.0 and absf(w + k - ref) < absf(w - ref):
			return w + k
	return w


func _sv(id: String) -> Dictionary:
	return m.servos[m.servo_index(id)]


func _ziel(ay: float, ah: float, ak: float) -> void:
	m.set_target("ay", ay)
	m.set_target("ah", ah)
	m.set_target("ak", ak)


func kamera_rollen() -> float:
	"""° the picture is tilted (0 = upright) - tests"""
	var b: Basis = m.robot_cam.global_transform.basis
	return rad_to_deg(b.y.angle_to(Vector3.UP))
