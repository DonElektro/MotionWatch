extends RefCounted
## Roboter-Labor «Robi»: Kunststücke (Schritt 2, freigegeben, Nr. robi-3): Rolle vorwärts und Salto rückwärts.
## Nur mit den Antrieben und dem Bodenkontakt; hier wird keine Kraft auf einen Körper gegeben, nur Winkel-Ziele und Bein-Momente.
##
##   «rolle»  Haltungen (ROLLE) wie beim Aufstehen, weitergeschaltet, sobald der Rumpf sich weit genug gedreht hat (phi) oder die Zeit
##            um ist: Hocke -> Hände auf -> über Kopf, Schultern und Rucksack abrollen -> Knie an -> auf die Füsse. Dort fangen ihn die Beine
##            mit Momenten (FANG, gleiche Rechnung wie im Stand) und er richtet sich auf (_hoch). Geht mit den normalen Antrieben; ist der
##            Power-Mode an, arbeitet er während der Rolle mit normaler Kraft (ende() stellt zurück).
##   «salto»  rückwärts, nur im Power-Mode: duck (tief in die Hocke) -> stoss (die Beine drücken vor der Fussmitte, das gibt den Drall, die
##            Arme schwingen hoch) -> luft (angehockt) -> strecken (Beine unter den Schwerpunkt) -> feder -> aufrichten. Werte: SALTO.
##            Überschlag: rund 3.6 m/s beim Absprung = 0.75 s in der Luft, Drall rund 73 kg·m²/s, angehockt rund 8 kg·m² = 9 rad/s.
##            Rückwärts, weil er vor dem Knöchel 17 cm Fuss hat und dahinter nur 9: nach vorne reicht der Hebel nicht so gut.
##   Misslingt etwas, steht er mit roboter_robi_aufstehen.gd auf wie nach jedem Sturz (dann ist «direkt» false).
##   Die Werte hat ein Suchlauf in der gleichen Physik gefunden (werkzeuge/roboter_robi_kunst_suchlauf.gd). Gemessen 30.12.2026 mit andern
##   Startlagen, Stössen bis 24 N·s kurz vorher und Reibung 0.7 bis 1.3: direkt auf die Füsse Rolle 258 von 264, Salto 285 von 288.
## Benutzung: start("rolle") aus dem ruhigen Stand (false: er beginnt nicht, «grund» sagt warum), dann jeden Physik-Schritt step(dt) statt
## bewegung.step(dt), danach modell.step(dt); wenn «fertig»: uebergib(bewegung) (false: einfach weiter mit step). Bricht jemand ab: ende().

const Auf = preload("res://scripts/roboter_robi_aufstehen.gd")
# Rolle: [Name, Dauer s, weiter ab dieser Drehung des Rumpfs (°, 0 = nie), spätestens nach s, Winkel-Ziele (Kennungen wie beim Aufstehen)]
const ROLLE := [
	["geht in die Hocke", 0.649, 96.3, 1.20, {"hy": 87.2, "kn": -99.5, "fk": 39.4, "hx": 0.0, "fn": 0.0, "tk": -38.6, "ah": -49.2, "sk": 56.9, "sx": -0.2, "el": 15.5}],
	["setzt die Hände auf", 0.184, 175.1, 0.92, {"hy": 88.0, "kn": -16.2, "fk": -16.4, "hx": 0.0, "fn": 0.0, "tk": -28.6, "ah": -10.7, "sk": 144.1, "sx": -10.0, "el": 17.0}],
	["rollt ab", 0.373, 231.7, 1.53, {"hy": 109.5, "kn": -36.5, "fk": -0.7, "hx": 8.0, "fn": -8.0, "tk": -60.0, "ah": -44.1, "sk": 100.6, "sx": 18.2, "el": 60.7}],
	["rollt ab", 0.259, 304.9, 1.21, {"hy": 111.9, "kn": -138.0, "fk": 4.2, "hx": 8.0, "fn": -8.0, "tk": -49.4, "ah": -50.0, "sk": 78.0, "sx": -5.5, "el": 52.5}],
	["kommt auf die Füsse", 0.795, 0.0, 0.87, {"hy": 116.6, "kn": -139.0, "fk": 50.0, "hx": 8.0, "fn": -8.0, "tk": -56.6, "ah": -5.6, "sk": 49.5, "sx": -7.8, "el": 6.0}],
]
# nach der Rolle: Schwerpunkt über den Sohlen einfangen (Höhe m, Feder 1/s², Dämpfung 1/s, Rumpf °, ab dieser Lage des Fangpunkts m)
var FANG := {"h": 0.62, "k": 40.0, "d": 12.0, "neig": 5.0, "mo": 200.0, "ab": -0.05, "sk": 60.0, "tk": -35.0, "dreh_d": 120.0, "schritt": 0.10}
# Salto rückwärts: [Wert, Schrittweite beim Suchen, kleinster, grösster]
const SALTO := {
	"duck_t": [0.787, 0.1, 0.3, 0.9], "duck_h": [0.563, 0.05, 0.5, 0.85], "duck_neig": [-21.1, 10.0, -70.0, 0.0], "duck_tk": [-4.259, 8.0, -50.0, 10.0], "arm_ab": [17.6, 15.0, -110.0, 20.0],
	"stoss_a": [22.2, 4.0, 12.0, 45.0], "stoss_x": [0.112, 0.02, -0.08, 0.12], "stoss_vx": [0.574, 0.2, -1.2, 1.8], "stoss_kn": [-22.1, 5.0, -50.0, -5.0], "stoss_tk": [-1.239, 8.0, -40.0, 20.0],
	"arm_auf": [150.7, 15.0, 40.0, 179.0],
	"zug_hy": [98.0, 10.0, 40.0, 119.0], "zug_kn": [-137.8, 10.0, -139.0, -50.0], "zug_tk": [-27.7, 10.0, -60.0, 15.0], "zug_sk": [80.9, 20.0, -60.0, 170.0], "zug_el": [89.3, 20.0, 0.0, 130.0],
	"auf_k": [7.683, 0.8, 1.0, 12.0], "auf_dreh": [324.3, 15.0, 240.0, 400.0], "auf_rest": [0.460, 0.05, 0.2, 0.9],
	"lande_h": [0.913, 0.04, 0.6, 0.97], "lande_x": [-0.068, 0.03, -0.25, 0.3], "lande_tk": [-27.0, 10.0, -60.0, 10.0], "lande_sk": [57.6, 20.0, -60.0, 160.0],
	"feder_h": [0.744, 0.05, 0.5, 0.95], "feder_k": [88.1, 15.0, 10.0, 200.0], "feder_d": [10.3, 3.0, 3.0, 30.0], "feder_neig": [-8.331, 8.0, -60.0, 0.0],
}
const ZEIT := 1.0 / 120.0
const WEG_ROLLE := 3.2                 # m: so weit nach vorne braucht er Platz
const HOCH_SALTO := 1.8                # m: so viel Luft über dem Schwerpunkt im Stand
const UNEBEN := 0.03                   # m
const H_STAND := 0.98                  # m: Schwerpunkt im Stand
const GROSS_X := {2.0: -0.010, 4.0: -0.017}      # m: bei 2 × und 4 × drückt er beim Absprung etwas weniger weit vorne (feinere Zeitschritte)
const DREH_VOLL := 0.6                 # bis zu diesem Teil des grössten Tempos gibt ein Antrieb das volle Moment, danach fällt es auf 0
var m
var auf                                # roboter_robi_aufstehen.gd
var fertig := false
var gescheitert := false
var phase := ""
var grund := ""
var name := ""
var direkt := true                     # ohne das Aufstehen auf die Füsse gekommen
var folge: Array = ROLLE
var salto: Dictionary = SALTO
var gemessen := {}                     # Salto: v_ab, flug_t, hoehe, dreh_auf (Drehung beim Aufsetzen), drall
var art := ""
var _h0 := 0.6
var _neig0 := 0.0
var _yaw := 0.0
var _luft_y := 0.0
var _gross_x := 0.0
var i := 0
var ruhig := 0.0
var t := 0.0
var zeit := 0.0
var vorn := Vector3.RIGHT
var phi := 0.0                         # ° Drehung des Rumpfs nach vorne seit dem Start
var _von := {}


func _init(modell) -> void:
	m = modell
	auf = Auf.new(modell)
	var gross = modell.get("w")                                # the stand-in for 2 × / 4 × knows the real one
	if gross != null:
		_gross_x = float(GROSS_X.get(float(gross.g), 0.0))


func start(was: String) -> bool:
	"""«rolle» or «salto», out of the calm stand. false = he does not begin, «grund» says why (gescheitert is true, nothing was moved)"""
	name = was
	fertig = false
	gescheitert = false
	direkt = true
	zeit = 0.0
	gemessen = {}
	grund = ""
	auf.G = m.schwere()
	m.read_angles()
	var x: Vector3 = m.frame_of(m.becken).basis.x
	vorn = Vector3(x.x, 0, x.z).normalized()
	_yaw = atan2(-vorn.z, vorn.x)
	phi = _kipp()
	grund = _warum_nicht(was)
	if grund != "":
		gescheitert = true
		phase = grund
		return false
	if was == "salto":
		_h0 = m.com().y - _boden()
		_neig0 = _becken_neigung()
		_merke()
		for s in [-1, 1]:
			m.bein[s]["art"] = "moment"
			m.bein[s]["reib"] = 0.0
		_neu("duck", "holt Schwung")
		return true
	_normal()
	art = "folge"
	i = 0
	_anfang()
	return true


func _normal() -> void:
	"""roll and getting up are worked out for the normal drives: the Power-Mode rests meanwhile"""
	if m.power:
		m.stoss = 1.0 / 1.6
		m.stoss_kraft = 1.0 / 2.5


func ende() -> void:
	"""drives as usual again (also when somebody breaks the trick off)"""
	m.stoss = 1.0
	m.stoss_kraft = 1.0


func _warum_nicht(was: String) -> String:
	if not was in ["rolle", "salto"]:
		return "Dieses Kunststück kennt er nicht"
	if was == "salto" and not m.power:
		return "Der Salto geht nur im Power-Mode"
	if not (m.fuss_kontakt(-1) and m.fuss_kontakt(1)) or m.com_tempo().length() > 0.35 or m.frame_of(m.becken).basis.y.y < 0.95:
		return "Zuerst muss er ruhig stehen"
	var y := _boden()
	var mi: Vector3 = Auf.flach(auf.sohle(-1) + auf.sohle(1)) * 0.5
	var quer := Vector3.UP.cross(vorn)
	var von := -0.4 if was == "rolle" else -0.9
	var bis := WEG_ROLLE if was == "rolle" else 0.9
	for k in range(int((bis - von) / 0.1) + 1):
		for q in [-0.35, 0.0, 0.35]:
			var g: float = auf._boden_y(mi + vorn * (von + 0.1 * k) + quer * q + Vector3(0, y + 0.8, 0))
			if is_nan(g) or absf(g - y) > UNEBEN:
				return "Hier ist der Boden nicht eben genug"
	var c: Vector3 = m.com()
	for h in [0.0, 0.6]:
		if not m.strahl(c + Vector3(0, h, 0), c + Vector3(0, h, 0) + vorn * bis).is_empty() or not m.strahl(c + Vector3(0, h, 0), c + Vector3(0, h, 0) + vorn * von).is_empty():
			return "Zu wenig Platz für das Kunststück"
	if was == "salto" and not m.strahl(c, c + Vector3(0, HOCH_SALTO, 0)).is_empty():
		return "Zu wenig Höhe für den Salto"
	return ""


func _neu(a: String, text: String) -> void:
	art = a
	phase = text
	t = 0.0


func _merke() -> void:
	_von = {}
	for sv in m.servos:
		_von[sv["id"]] = float(sv["target"])


func w(k: String) -> float:
	return float(salto[k][0])


func _boden() -> float:
	return (auf.sohle(-1).y + auf.sohle(1).y) * 0.5


func _becken_neigung() -> float:
	"""° (− = forward)"""
	var x: Vector3 = m.frame_of(m.becken).basis.x
	return rad_to_deg(atan2(x.y, x.dot(vorn)))


func _begrenze() -> void:
	"""a real drive loses its torque near its highest speed"""
	var vmax: float = deg_to_rad(float(m.p["tempo_servo"]) * (1.6 if m.power else 1.0) * m.stoss)
	for s in [-1, 1]:
		var L: Dictionary = m.bein[s]
		for k in range(6):
			var sv: Dictionary = m.servos[L["si"][k]]
			var ax: Vector3 = m.frame_of(sv["parent"]).basis * (sv["axis"] as Vector3)
			var om: float = (m.dreh_von(sv["child"]) - m.dreh_von(sv["parent"])).dot(ax)
			var tau := float(L["tau"][k])
			if tau * om > 0.0:
				var lim: float = float(m.p[sv["mk"]]) * (2.5 if m.power else 1.0) * m.stoss_kraft * clampf((1.0 - absf(om) / vmax) / (1.0 - DREH_VOLL), 0.0, 1.0)
				L["tau"][k] = clampf(tau, -lim, lim)


func _stuetze(ay: float, neig: float, px, vx: float, mo_max: float) -> void:
	"""both legs press on the ground: ay = wanted acceleration of the centre of mass (m/s², without gravity), neig = pitch of the pelvis (°).
	px = null: keep the balance (capture point); else the force acts px in front of the middle of the soles and nobody holds the trunk"""
	var c: Vector3 = m.com()
	var v: Vector3 = m.com_tempo()
	var A: Vector3 = Auf.flach(auf.sohle(-1))
	var B: Vector3 = Auf.flach(auf.sohle(1))
	var mitte := (A + B) * 0.5
	var h := maxf(c.y - _boden(), 0.3)
	var fz: float = m.total_mass * maxf(auf.G + ay, 0.0)
	if fz < 1.0:
		fz = 1.0
	var q: Quaternion = (Basis(Vector3.UP, _yaw) * Basis(Vector3.BACK, deg_to_rad(neig)) * m.frame_of(m.becken).basis.orthonormalized().inverse()).get_rotation_quaternion()
	if q.w < 0:
		q = -q
	var e := Vector3(q.x, q.y, q.z) * 2.0
	var om: Vector3 = m.dreh_von(m.becken)
	var Mo: Vector3 = e * 700.0 - om * FANG["dreh_d"]
	Mo = Vector3(clampf(Mo.x, -120, 120), clampf(e.y * 200.0 - om.y * 25.0, -30.0, 30.0), clampf(Mo.z, -120, 120))
	var quer := Vector3.UP.cross(vorn)
	if px == null:
		var xi := Auf.flach(c) + Auf.flach(v) / sqrt(auf.G / h)
		Mo = Vector3(Mo.x, Mo.y, Mo.z).limit_length(mo_max)
		var pc := mitte + (xi - mitte) * 1.9
		var schub := Vector3(Mo.z, 0, -Mo.x) / fz
		_verteile(pc + schub, schub, fz, h, Mo.y, A, B)
		return
	# take-off: the trunk may turn about the lateral axis, only sideways he is held
	var laengs := vorn * (Mo.dot(vorn))
	var schub := Vector3(laengs.z, 0, -laengs.x) / fz
	var xi_q: float = (c + v / sqrt(auf.G / h) - mitte).dot(quer)
	var pt: Vector3 = mitte + vorn * float(px) + quer * (xi_q * 1.9) + schub
	var f: Vector3 = vorn * (m.total_mass * clampf((vx - v.dot(vorn)) * 8.0, -12.0, 12.0))
	_auf_beine(pt, f + Vector3(0, fz, 0) + quer * ((Auf.flach(c) - (pt - schub)).dot(quer) * fz / h), Mo.y, A, B)


func _verteile(pt: Vector3, schub: Vector3, fz: float, h: float, my: float, A: Vector3, B: Vector3) -> void:
	var l := clampf((pt - A).dot(B - A) / maxf((B - A).length_squared(), 0.001), 0.02, 0.98)
	var ab := pt - (A * (1.0 - l) + B * l)
	var pi := Vector3.ZERO
	for s in [-1, 1]:
		pi += Auf.flach(auf._in_sohle(s, Auf.flach(auf.sohle(s)) + ab)) * (l if s > 0 else 1.0 - l)
	var zuviel := pt - pi
	if zuviel.length() > 0.001:
		schub -= zuviel.limit_length(schub.length()) * 0.7
	var f := (Auf.flach(m.com()) - (pi - schub)) * (fz / h)
	f = f.limit_length(fz * 0.6)
	f.y = fz
	_auf_beine(pt, f, my, A, B)


func _auf_beine(pt: Vector3, f: Vector3, my: float, A: Vector3, B: Vector3) -> void:
	var l := clampf((pt - A).dot(B - A) / maxf((B - A).length_squared(), 0.001), 0.02, 0.98)
	var ab := pt - (A * (1.0 - l) + B * l)
	for s in [-1, 1]:
		var g := l if s > 0 else 1.0 - l
		auf._momente(s, f * g, auf._in_sohle(s, Auf.flach(auf.sohle(s)) + ab), my * g)
	_begrenze()


func _arme(sk: float, el: float, a: float) -> void:
	_ziele({"sk": sk, "el": el, "sx": 8.0, "sz": 0.0, "hd": 0.0}, a)


func _drall() -> float:
	"""angular momentum about the centre of mass, backwards = + (kg·m²/s)"""
	var c: Vector3 = m.com()
	var v: Vector3 = m.com_tempo()
	var L := Vector3.ZERO
	for bi in range(m.bodies.size()):
		L += (m.mitte_von(bi) - c).cross(m.tempo_von(bi) - v) * m.masse_von(bi) + m.drall_von(bi)
	return L.dot(vorn.cross(Vector3.UP))


func _salto() -> void:
	var c: Vector3 = m.com()
	var v: Vector3 = m.com_tempo()
	var dreh := -phi                                          # ° rückwärts
	match art:
		"duck":
			var T := w("duck_t")
			var a := clampf(t / T, 0.0, 1.0)
			var g := a * a * (3.0 - 2.0 * a)
			var h := lerpf(_h0, w("duck_h"), g)
			var hv := (w("duck_h") - _h0) * 6.0 * a * (1.0 - a) / T
			_arme(w("arm_ab"), 15.0, a)
			_ziele({"tk": w("duck_tk")}, a)
			_stuetze(120.0 * (h - (c.y - _boden())) + 20.0 * (hv - v.y), lerpf(_neig0, w("duck_neig"), g), null, 0.0, 200.0)
			if t > T + 0.12:
				_merke()
				_neu("stoss", "springt ab")
		"stoss":
			_arme(w("arm_auf"), 15.0, clampf(t / 0.12, 0.0, 1.0))
			_ziele({"tk": w("stoss_tk")}, clampf(t / 0.15, 0.0, 1.0))
			_stuetze(w("stoss_a"), 0.0, w("stoss_x") + _gross_x, w("stoss_vx"), 0.0)
			var kn := (float(m.servos[m.bein[-1]["si"][3]]["angle"]) + float(m.servos[m.bein[1]["si"][3]]["angle"])) * 0.5
			var weg: bool = t > 0.08 and not m.fuss_kontakt(-1) and not m.fuss_kontakt(1)
			if kn > w("stoss_kn") or weg or t > 0.6:
				gemessen = {"v_ab": v.y, "vx_ab": v.dot(vorn), "drall": _drall(), "neig_ab": dreh, "hoehe": 0.0, "h_ab": c.y - _boden()}
				_luft_y = c.y
				for s in [-1, 1]:
					m.bein[s]["art"] = "lage"
				m.read_angles()
				_merke()
				_neu("luft", "dreht sich in der Luft")
		"luft":
			gemessen["hoehe"] = maxf(gemessen["hoehe"], c.y - _luft_y)
			_ziele({"hy": w("zug_hy"), "kn": w("zug_kn"), "fk": 10.0, "tk": w("zug_tk"), "sk": w("zug_sk"), "el": w("zug_el"), "ah": -20.0, "hx": 0.0, "hz": 0.0, "fn": 0.0}, clampf(t / 0.12, 0.0, 1.0))
			var fall: float = c.y - _grund(c) - w("lande_h")
			var rest: float = (v.y + sqrt(maxf(v.y * v.y + 2.0 * auf.G * fall, 0.0))) / auf.G
			gemessen["drall"] = _drall()
			if t > 0.12 and rest < w("auf_rest") and (dreh + rad_to_deg(_drall() / w("auf_k")) * rest > w("auf_dreh") or rest < 0.16 or _beruehrt()):
				_merke()
				_neu("strecken", "streckt sich zum Landen")
		"strecken":
			gemessen["hoehe"] = maxf(gemessen["hoehe"], c.y - _luft_y)
			_ziele({"tk": w("lande_tk"), "sk": w("lande_sk"), "el": 15.0, "ah": 0.0}, clampf(t / 0.12, 0.0, 1.0))
			_beine_unter(c, v)
			if _beruehrt() and v.y < 0.0 or t > 1.5:
				gemessen["dreh_auf"] = dreh
				gemessen["v_auf"] = v.y
				gemessen["x_auf"] = ((auf.sohle(-1) + auf.sohle(1)) * 0.5 - c).dot(vorn)
				_merke()
				_neu("feder", "federt die Landung ab")
				ruhig = 0.0
		"feder":
			for s in [-1, 1]:
				m.bein[s]["art"] = "moment"
				m.bein[s]["reib"] = 0.0
			_arme(20.0, 20.0, clampf(t / 0.5, 0.0, 1.0))
			_ziele({"tk": w("lande_tk")}, 1.0)
			_stuetze(clampf(w("feder_k") * (w("feder_h") - (c.y - _boden())) - w("feder_d") * v.y, -7.0, 45.0), w("feder_neig"), null, 0.0, 300.0)
			ruhig = ruhig + ZEIT if v.length() < 0.25 and auf._bereit() else 0.0
			if ruhig > 0.1:
				_richte()
			elif t > 2.5 or c.y - _grund(c) < 0.33 or m.frame_of(m.becken).basis.y.y < 0.2:
				_hinlegen()


func _xi() -> Vector3:
	"""capture point against the middle between the soles"""
	var c: Vector3 = m.com()
	return Auf.flach(c + m.com_tempo() / sqrt(auf.G / maxf(c.y - _boden(), 0.3)) - (auf.sohle(-1) + auf.sohle(1)) * 0.5)


func _kann_fangen() -> bool:
	"""rolled onto the feet: both soles on the ground and the capture point comes over them"""
	for s in [-1, 1]:
		if not m.fuss_kontakt(s) or m.fuss_xf(s).basis.y.y < 0.9:
			return false
	return _xi().dot(vorn) > FANG["ab"] and m.com().y - _boden() > 0.35


func _sohle_eben() -> void:
	"""the ankles hold the soles level, whatever the trunk does"""
	for s in [-1, 1]:
		var L: Dictionary = m.bein[s]
		var x: Vector3 = m.frame_of(L["bi"][3]).basis.x         # the shin
		var id: String = "fk" + ("l" if s < 0 else "r")
		m.set_target(id, -rad_to_deg(atan2(x.y, x.dot(vorn))))


func _richte() -> void:
	"""from the crouch to the stand, from the pitch the pelvis has now (no jerk)"""
	_neig0 = _becken_neigung()
	_h0 = m.com().y - _boden()
	_merke()
	ruhig = 0.0
	_neu("hoch", "richtet sich auf")


func _hoch(dt: float) -> void:
	var c: Vector3 = m.com()
	var v: Vector3 = m.com_tempo()
	var h := c.y - _boden()
	if _xi().length() < 0.09:
		_h0 = minf(minf(H_STAND, _h0 + 0.35 * dt), h + 0.10)
	var auf_a := clampf((h - 0.55) / (H_STAND - 0.55), 0.0, 1.0)
	var a := clampf(t / 0.8, 0.0, 1.0)
	_arme(40.0 * (1.0 - auf_a), 18.0, a)
	_ziele({"tk": -25.0 * (1.0 - auf_a), "ah": 0.0, "tz": 0.0, "ay": 0.0}, a)
	_stuetze(clampf(60.0 * (_h0 - h) - 14.0 * v.y, -6.0, 10.0), lerpf(_neig0, 0.0, clampf(t / 1.2, 0.0, 1.0)), null, 0.0, 170.0)
	ruhig = ruhig + dt if h > H_STAND - 0.03 and v.length() < 0.06 and absf(_becken_neigung()) < 6.0 else 0.0
	if ruhig > 0.3:
		fertig = true
		phase = "steht"
	elif _xi().length() > FANG["schritt"] and h > 0.63 and v.length() < 0.33 and m.frame_of(m.becken).basis.y.y > 0.9:
		fertig = true                                          # he tips over an edge of the soles: the gait takes over, it can make a step
		phase = "steht"
	elif h < 0.33 or _xi().length() > 0.45 or t > 6.0:
		_hinlegen()


func _hinlegen() -> void:
	"""it did not work: he gets up like after every fall"""
	_normal()
	direkt = false
	gemessen["misslungen"] = str([phase, snappedf(t, 0.1), snappedf(_xi().dot(vorn), 0.01), roundf(_becken_neigung())])      # (s, m, °: for the tests)
	auf.start()
	art = "auf"
	phase = auf.phase


func _beruehrt() -> bool:
	return m.fuss_kontakt(-1) or m.fuss_kontakt(1)


func _grund(c: Vector3) -> float:
	"""the ground under the centre of mass"""
	var y: float = auf._boden_y(c)
	return _luft_y - float(gemessen.get("h_ab", 0.95)) if is_nan(y) else y


func _beine_unter(c: Vector3, v: Vector3) -> void:
	"""in the air: legs out, soles level, below the place where the centre of mass will be"""
	var P: Transform3D = m.frame_of(m.becken)
	var H := Basis(Vector3.UP, _yaw)
	var a := clampf(t / 0.12, 0.0, 1.0)
	for s in [-1, 1]:
		var o: Vector3 = c + H * Vector3(w("lande_x") + 0.1 * v.dot(vorn), m.u("fuss_hoehe") - w("lande_h"), s * 0.11) - H.x * ((m.u("fuss_vorne") - m.u("fuss_hinten")) * 0.5)
		var x: Array = m.bein_ik(s, P.affine_inverse() * Transform3D(H, o))
		if x[2] < -120.0:                                      # (behind him and all round: the same angle the other way)
			x[2] += 360.0
		for k in range(6):
			var id: String = m.TEILE_BEIN[k] + ("l" if s < 0 else "r")
			m.set_target(id, lerpf(_von[id], x[k], a))


static func new_werte(was: String):
	"""the values as they stand here (for the search)"""
	return SALTO if was == "salto" else ROLLE


func werte(was: String, v) -> void:
	"""other values (for the search)"""
	if was == "salto":
		salto = v
	else:
		folge = v


func _kipp() -> float:
	var y: Vector3 = m.frame_of(m.rumpf).basis.y
	return rad_to_deg(atan2(y.dot(vorn), y.y))


func _anfang() -> void:
	t = 0.0
	phase = folge[i][0]
	for s in m.bein:
		m.bein[s]["art"] = "lage"
	_von = {}
	for sv in m.servos:
		_von[sv["id"]] = float(sv["angle"] if i == 0 else sv["target"])


func _ziele(p: Dictionary, a: float) -> void:
	a = a * a * (3.0 - 2.0 * a)
	for k in p:
		if k in Auf.BEIDE:
			for s in [-1, 1]:
				var id: String = k + ("l" if s < 0 else "r")
				m.set_target(id, lerpf(_von[id], float(p[k]) * (-s if k in Auf.SPIEGEL else 1), a))
		else:
			m.set_target(k, lerpf(_von[k], float(p[k]), a))


func step(dt: float) -> void:
	if fertig or gescheitert:
		return
	t += dt
	zeit += dt
	phi += wrapf(_kipp() - phi, -180.0, 180.0)
	auf.G = m.schwere()
	match art:
		"duck", "stoss", "luft", "strecken", "feder":
			_salto()
		"folge":
			var q: Array = folge[i]
			_ziele(q[4], clampf(t / float(q[1]), 0.0, 1.0))
			var letzte := i == folge.size() - 1
			if letzte or phi > 300.0:
				_sohle_eben()
			if phi > 300.0 and _kann_fangen():
				_merke()
				_neu("fang", "fängt sich in der Hocke")
				ruhig = 0.0
			elif t >= float(q[3]) or (float(q[2]) > 0.0 and phi >= float(q[2])):
				if letzte:
					_hinlegen()
				else:
					i += 1
					_anfang()
		"fang":
			for s in [-1, 1]:
				m.bein[s]["art"] = "moment"
				m.bein[s]["reib"] = 0.0
			var c: Vector3 = m.com()
			var v: Vector3 = m.com_tempo()
			_arme(FANG["sk"], 15.0, clampf(t / 0.3, 0.0, 1.0))
			_ziele({"tk": FANG["tk"], "ah": 0.0}, clampf(t / 0.3, 0.0, 1.0))
			_stuetze(clampf(FANG["k"] * (FANG["h"] - (c.y - _boden())) - FANG["d"] * v.y, -6.0, 10.0), FANG["neig"], null, 0.0, FANG["mo"])
			ruhig = ruhig + dt if v.length() < 0.45 and auf._bereit() else 0.0
			if ruhig > 0.02:
				_richte()
			elif t > 2.5 or c.y - _boden() < 0.3 or m.frame_of(m.becken).basis.y.y < 0.1 or _xi().length() > 0.45:
				_hinlegen()
		"hoch":
			_hoch(dt)
		"auf":
			auf.step(dt)
			phase = auf.phase
			fertig = auf.fertig
			gescheitert = auf.gescheitert
			if gescheitert:
				ende()


func uebergib(b) -> bool:
	if not auf.uebergib(b):
		fertig = false
		return false
	ende()
	return true
