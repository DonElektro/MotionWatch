extends RefCounted
## «Frei erkunden», steile Wände (Nr. sim-81, B): bis 35 Grad geht die Figur normal, bis 42 Grad langsam mit den Händen, darüber
## rutscht sie zurück, auch nach einem Sprung. Gemessen wird die Neigung des Geländes, nicht die Laufrichtung: Schräg hinauf hilft nicht.
## Eine Stufe, ein Mäuerchen oder ein Brückenrand ist kein Hang (steigung() nimmt je Achse die flachere Seite).
## Gilt nur beim freien Erkunden als Person (explore_person.gd): nicht in Geschichten, nicht für Hund, Mover, Roboter und Grossvater.
## Entwickler-Schalter «Überall hochlaufen» (main.ex_ueberall): aus = diese Regeln, ein = wie früher.

const T = preload("res://scripts/i18n.gd")
const Touren = preload("res://scripts/erkunden_touren.gd")
const Worlds = preload("res://scripts/worlds.gd")

const SANFT := 0.7                       # tan 35°: bis hier normal
const HAENDE := 0.9                      # tan 42°: bis hier langsam, mit den Händen; steiler rutscht man
const HALT := 0.78                       # tan 38°: hier hört das Rutschen auf (kein Zittern an der Grenze)
const D := 0.6                           # m: so weit nach jeder Seite wird gemessen ...
const WEIT := 1.6                        # ... und so weit, damit ein kurzer Buckel nicht zählt


const V_HAENDE := 1.0                    # m/s dem Hang nach, mit den Händen
const V_STEIG := 1.5                     # m/s auf einem Klettersteig (rennen: das 2,5-fache, Schnelllauf entsprechend)
const V_RUTSCH := 5.0
const G := 9.0

var person                               # explore_person.gd
var main
var haende := false                      # gerade mit den Händen unterwegs
var rutscht := false
var hinunter := false                    # am Klettersteig hinab: rückwärts, das Gesicht zur Wand
var m := 0.0                             # Steigung unter der Figur
var auf := Vector2.ZERO                  # ... bergauf (Welt x / z)
var gesichert := false                   # auf einem Wanderweg oder Klettersteig
var _v := 0.0                            # m/s beim Rutschen
var _netz := {}
var _netz_von = null                     # das Bergtal, zu dem _netz gehört
var _hinweis_t := -100.0


func _init(p) -> void:
	person = p
	main = p.main


func gilt() -> bool:
	"""nur als Person beim freien Erkunden: nicht in einer Geschichte, nicht als Hund, nicht mit «Überall hochlaufen»"""
	main = person.main
	return main != null and not bool(main.ex_ueberall) and person.ok() and main.hilly() and not person.hund_steuert() and person.story() == null \
			and not (main.get("kit") != null and bool(main.kit.running))


func _weg(w: Vector3) -> bool:
	if main.scene != "bergtal" and Worlds.world_of(str(main.scene)) != "bergtal":
		return false
	var b = main.scenes.data.get("bergtal")
	if b == null:
		return false
	if _netz_von != b:
		_netz_von = b
		_netz = wege(b)
	var v: Vector3 = b.V(w)
	return auf_weg(_netz, Vector2(v.x, v.z))


func _los() -> void:
	person.figur.steil = person.figur.STEIL
	person.figur.grenze = Callable()
	haende = false
	rutscht = false
	_v = 0.0


func vor(dt: float, ein: Dictionary) -> void:
	"""before the actor: what the slope makes of the wishes of this frame"""
	var a: Node3D = person.actor
	if not gilt() or person.wasser != "" or not person._abseil.is_empty():
		_los()
		a.hang_lage = lerpf(a.hang_lage, 0.0, clampf(dt * 6.0, 0.0, 1.0))
		return
	var p: Vector3 = a.global_position
	var s := steigung(main, p.x, p.z)
	m = s.length()
	auf = s.normalized()
	gesichert = _weg(p)
	person.figur.grenze = _darf
	person.figur.steil = 8.0 if gesichert else person.figur.STEIL
	var mv: Vector2 = ein.get("mv", Vector2.ZERO)
	var hinauf := mv.dot(auf)
	if rutscht:
		ein["mv"] = Vector2.ZERO
		ein["sprung"] = false
	hinunter = hinauf < -0.05 * mv.length()
	haende = not rutscht and str(person.figur.zustand) == "boden" and person.haltung == "stehen" and mv.length() > 0.08 \
			and ((m > SANFT and hinauf > 0.2 * mv.length()) or (gesichert and m > HAENDE))
	if haende:
		var v := V_HAENDE
		if gesichert:
			v = V_STEIG * ((maxf(2.5, person.renn_tempo(main) * 0.6)) if bool(ein.get("run", false)) else 1.0)
		a.ctl_posture = 2
		a.gear_speed = v * cos(atan(m)) / float(a.PLAYER_SPEED[2])
		ein["sprung"] = false
	elif rutscht:
		a.ctl_posture = 1
	a.hang_lage = lerpf(a.hang_lage, atan(m) if haende else 0.0, clampf(dt * 6.0, 0.0, 1.0))


func _darf(von: Vector3, nach: Vector3) -> bool:
	"""kit_figur.gd: one step up. From the foot of a wall one still gets onto it - and slides back; on it not a step higher"""
	if _weg(nach):
		return true
	return steigung(main, von.x, von.z).length() <= HAENDE or steigung(main, nach.x, nach.z).length() <= HAENDE


func nach(dt: float) -> void:
	"""after the actor and the ground: sliding"""
	if not person.ok() or not gilt() or person.wasser != "" or str(person.figur.zustand) != "boden":
		if rutscht:
			rutscht = false
			_v = 0.0
		return
	var a: Node3D = person.actor
	if haende and hinunter:
		a.rotation.y = float(a.heading) + PI
	var p: Vector3 = a.position
	var s := steigung(main, p.x, p.z)
	var st := s.length()
	var h := float(a.heading)
	var rennt_ab: bool = not rutscht and float(a.cur_speed) > 3.0 and Vector2(-sin(h), -cos(h)).dot(s) < 0.0     # running down over it: on it goes
	if (st > HAENDE or (rutscht and st > HALT)) and not rennt_ab and not _weg(p):
		if not rutscht:
			rutscht = true
			_v = 0.6
			if main.now() - _hinweis_t > 20.0:
				_hinweis_t = main.now()
				main.start_info = T.t("Zu steil, hier rutschst du ab. Such einen Weg oder einen Klettersteig.")
		_v = minf(V_RUTSCH, _v + G * dt * 0.6)
		var ab := -s.normalized() * _v * dt * cos(atan(st))
		person._setz_xz(p + Vector3(ab.x, 0, ab.y))
		person._waende(p)
		person._setz_xz(a.position)
		a.cur_speed = 0.0
	elif rutscht:
		rutscht = false
		_v = 0.0


func info() -> Dictionary:
	return {"grad": snappedf(rad_to_deg(atan(m)), 0.1), "haende": haende, "rutscht": rutscht, "gesichert": gesichert}


static func steigung(main, x: float, z: float) -> Vector2:
	"""the slope of the ground (rise / run), pointing uphill (world x / z); a step or a bump of a metre or two counts as flat:
	per axis the flattest of four measures (0.6 m and 1.6 m to both sides)"""
	var h: float = main.ground_y(x, z)
	var sx := _achse(float(main.ground_y(x + D, z)) - h, h - float(main.ground_y(x - D, z)), D)
	var sz := _achse(float(main.ground_y(x, z + D)) - h, h - float(main.ground_y(x, z - D)), D)
	if Vector2(sx, sz).length() <= SANFT:
		return Vector2(sx, sz)
	return Vector2(_kleiner(sx, _achse(float(main.ground_y(x + WEIT, z)) - h, h - float(main.ground_y(x - WEIT, z)), WEIT)),
			_kleiner(sz, _achse(float(main.ground_y(x, z + WEIT)) - h, h - float(main.ground_y(x, z - WEIT)), WEIT)))


static func _achse(vor: float, zurueck: float, d: float) -> float:
	return _kleiner(vor, zurueck) / d


static func _kleiner(a: float, b: float) -> float:
	if a * b <= 0.0:
		return 0.0
	return a if absf(a) < absf(b) else b


# ---- gesicherte Wege: auf den Wanderwegen und Klettersteigen kommt man überall hinauf ------------------------------------
const BREIT := 3.0                       # m: so weit neben der Linie gilt der Weg noch
# Klettersteige zu Zielen ohne Wanderweg (Tal-Meter, wie Bt.TRAILS): [Name, Punkte]. Geprüft mit werkzeuge/erkunden_hang_karte.gd.
const STEIGE := [
		["Chanzlesteig", [Vector2(206, -430), Vector2(262, -430)]],
		["Nüdelisteig", [Vector2(720, 450), Vector2(752, 380), Vector2(764, 260), Vector2(768, 140), Vector2(768, 40)]],
		["Schafgratsteig", [Vector2(596, -450), Vector2(560, -450)]]]


static func wege(b) -> Dictionary:
	"""Vector2i (4 m, Tal-Meter) -> [[a, c], …]: the pieces of the trails and climbing routes near each cell"""
	var o := {}
	for tr in b.TRAILS + STEIGE + ([["Klettersteig Gratspitz", b.via_ferrata]] if b.via_ferrata.size() > 1 else []) + Touren.WEGE.values().map(func(w): return ["", w]):
		var pts: Array = tr[1]
		for i in range(pts.size() - 1):
			var a: Vector2 = pts[i]
			var c: Vector2 = pts[i + 1]
			var n := maxi(1, int(ceil(a.distance_to(c) / 2.0)))
			for j in range(n + 1):
				var k := Vector2i((a.lerp(c, float(j) / n) / 4.0).floor())
				for dx in [-1, 0, 1]:
					for dz in [-1, 0, 1]:
						var kk := k + Vector2i(dx, dz)
						if not o.has(kk):
							o[kk] = []
						if not [a, c] in o[kk]:
							o[kk].append([a, c])
	return o


static func auf_weg(netz: Dictionary, q: Vector2, breit := BREIT) -> bool:
	for s in netz.get(Vector2i((q / 4.0).floor()), []):
		if Geometry2D.get_closest_point_to_segment(q, s[0], s[1]).distance_squared_to(q) < breit * breit:
			return true
	return false
