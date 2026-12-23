extends Node
## Kapitel 7, Station 2: die hohe Stufe zu dritt. raeuberleiter (Lia hebt die Figur, oben zieht sie sich hoch) → maggie_hinauf
## (Lia reicht Maggie hinauf, die Figur nimmt sie) → lia_hochziehen (die Figur gibt ihr die Hand). Alles in Ruhe, kein
## Scheitern: die Aktion startet den Ablauf, Eingaben warten solange (umschauen geht). Wer ohne die anderen weitergeht, wird
## nicht aufgehalten: nach WEIT m sind sie auch oben (keine Sackgasse). Springt man nachher hinunter, gibt es die Leiter wieder.

const G = preload("res://scripts/kit_k7_gelaende.gd")
const WEIT := 22.0

var k7
var kit
var par
var main
var K := {}                            # the edge: {fuss, kante, ziel, dir, h …} (kit_k7.kante)
var ablauf := ""                       # "" | raeuberleiter | maggie_hinauf | lia_hochziehen
var t := 0.0
var ph := 0
var _f0 := Vector3.ZERO
var _m0 := Vector3.ZERO
var _side := Vector3.RIGHT
var _hand := {}                        # the hands of figure / Lia onto points (after kit_figur.gd)
var _geduckt := false
var _kam_t := 0.0
var _kam_von := Transform3D()


func _init(k) -> void:
	k7 = k
	kit = k.kit
	par = k.par
	main = k.main
	name = "stufe"
	process_priority = 97


func da() -> bool:
	return not K.is_empty()


func laeuft() -> bool:
	return ablauf != ""


func _v2(p: Vector3) -> Vector2:
	return par.tal_von(p)


func fuss(ab: float, seite := 0.0) -> Vector2:
	"""a place ab m before the wall, seite m to the right (going up)"""
	var d: Vector2 = K["dir"]
	return (K["fuss"] as Vector2) - d * ab + Vector2(-d.y, d.x) * seite


func oben(ab: float, seite := 0.0) -> Vector2:
	var d: Vector2 = K["dir"]
	return (K["kante_tal"] as Vector2) + d * ab + Vector2(-d.y, d.x) * seite


func ist_oben(p: Vector2) -> bool:
	return (p - (K["kante_tal"] as Vector2)).dot(K["dir"]) > 0.0 and k7.hoehe(p) > float(K["y1"]) - 1.0


func unten_nah(p: Vector2) -> bool:
	return absf(k7.hoehe(p) - float(K["y0"])) < 1.0 and p.distance_to(K["fuss"]) < 7.0


func bedingung(id: String) -> bool:
	if not da() or laeuft():
		return false
	var p: Vector2 = _v2(kit.figur.pos())
	match id:
		"raeuberleiter":
			return unten_nah(p) and not ist_oben(p)
		"maggie_hinauf":
			return kit.erledigt.has("raeuberleiter") and not kit.erledigt.has(id) and ist_oben(p)
		"lia_hochziehen":
			return kit.erledigt.has("maggie_hinauf") and not kit.erledigt.has(id) and ist_oben(p)
	return false


func fertig_alles() -> bool:
	return kit.erledigt.has("lia_hochziehen")


func start(id: String) -> void:
	ablauf = id
	_kam_t = 0.0
	_kam_von = main.view_cam.global_transform
	t = 0.0
	ph = 0
	var d: Vector2 = K["dir"]
	_side = Vector3(-d.y, 0, d.x)
	var L = k7.lia
	if not L.da or not L.ok():
		L.holen(fuss(1.2, 1.0))
	L._abbrechen()
	L.modus = "skript"
	kit._person_ziel.erase("lia")
	if not ist_oben(L.pos()) and L.pos().distance_to(fuss(0.4, 0.6)) > 5.0 or id != "raeuberleiter" and ist_oben(L.pos()):
		L.setzen(fuss(2.2, 1.6))
		L.modus = "skript"
	_f0 = kit.figur.pos()
	kit.figur.geh_zu("steuern")
	if id == "raeuberleiter":
		if kit.hund != null and not ist_oben(par.tal_von(kit.hund.welt())):
			kit.hund.modus = "warten"


func sofort(id: String) -> void:
	"""«Zum nächsten Abschnitt springen», tests: done, everybody where they belong"""
	_ende()
	if not da():
		return
	var L = k7.lia
	match id:
		"raeuberleiter":
			kit.figur.setzen(par.W(par.G(oben(0.9).x, oben(0.9).y)))
			kit.figur.geh_zu("boden")
			L.setzen(fuss(1.0, 0.6))
			L.modus = "wartet"
			if kit.hund != null:
				kit.hund.setzen_welt(par.W(par.G(fuss(1.4, -0.7).x, fuss(1.4, -0.7).y)))
				kit.hund.modus = "warten"
		"maggie_hinauf":
			_maggie_oben()
		"lia_hochziehen":
			_maggie_oben()
			L.setzen(oben(0.9, 1.0))
			L.modus = "folgen"
	k7.fertig(id)


func _maggie_oben() -> void:
	if kit.hund != null:
		var p := oben(1.0, -0.9)
		kit.hund.setzen_welt(par.W(par.G(p.x, p.y)))


func _ende() -> void:
	if ablauf in ["maggie_hinauf", "lia_hochziehen"]:
		kit.regie.zur_folge(0.9)
	ablauf = ""
	_hand = {}
	_geduckt = false
	if kit.figur != null and kit.figur.ok() and kit.figur.zustand in ["steuern", "klettern"]:
		kit.figur.geh_zu("boden")


func _figur_zu(ziel: Vector2, spd: float, dt: float) -> bool:
	"""the figure walks to a valley point (kit_figur «steuern» keeps the height of the ground)"""
	var a = kit.figur.a
	var p: Vector2 = _v2(a.global_position)
	var d := ziel - p
	if d.length() < 0.05:
		a.cur_speed = 0.0
		return true
	par.turn_to(a, Vector3(d.x, 0, d.y), dt, 9.0)
	a.cur_speed = spd
	var s := d.limit_length(spd * dt)
	var w: Vector3 = par.W(Vector3(p.x + s.x, 0, p.y + s.y))
	a.position.x = w.x
	a.position.z = w.z
	kit.figur._p0 = a.position
	return false


func _maggie_zu(ziel: Vector2, dt: float) -> bool:
	var h = kit.hund
	if h == null:
		return true
	h.modus = "gesteuert"                                   # (this script moves her)
	return h.walk(h.hund, Vector3(ziel.x, 0, ziel.y), 3.2, dt)


func _maggie_an(p: Vector3) -> void:
	kit.hund.place(kit.hund.hund, kit.hund.VL(p), true)
	kit.hund.hund.cur_speed = 0.0


func tick(dt: float) -> void:
	"""the running part (kit_k7.tick, before the actors)"""
	if not laeuft():
		if da() and kit.erledigt.has("raeuberleiter") and not fertig_alles():
			var p: Vector2 = _v2(kit.figur.pos())
			if (p - (K["kante_tal"] as Vector2)).dot(K["dir"]) > 0.0 and p.distance_to(K["kante_tal"]) > WEIT:
				for id in ["maggie_hinauf", "lia_hochziehen"]:   # gone on without them: they come after (no dead end)
					if not kit.erledigt.has(id):
						sofort(id)
				k7.lia.setzen(k7.lia._hinter(6.0))
				if kit.hund != null:
					var q: Vector2 = k7.lia._hinter(4.0)
					kit.hund.setzen_welt(par.W(par.G(q.x, q.y)))
		return
	t += dt
	var L = k7.lia
	if not L.ok():
		sofort(ablauf)
		return
	var f = kit.figur
	kit.regie.drag_t = kit.uhr
	var d2: Vector2 = K["dir"]
	var d3 := Vector3(d2.x, 0, d2.y)
	var hinauf: float = float(atan2(-d2.x, -d2.y))
	match ablauf:
		"raeuberleiter":
			kit.regie.yaw = rotate_toward(float(kit.regie.yaw), hinauf + 0.75, dt * 1.2)
			match ph:
				0:                                             # both to their places: Lia beside, turned to the figure
					var l_da: bool = L.gehen(fuss(0.42, 0.62), 2.4, dt)
					var f_da := _figur_zu(fuss(0.62, -0.02), 1.6, dt)
					if l_da:
						L.schauen(fuss(0.42, -1.0), dt)
					if f_da:
						par.turn_to(f.a, d3, dt, 9.0)
					if l_da and f_da and t > 0.6 or t > 4.0:
						L._stelle(fuss(0.42, 0.62))
						L.schauen(fuss(0.42, -1.0))
						_naechste()
						L.a.aktion("ansatz", 1.0, 1.0)            # down on her knees, the hands ready
				1:
					par.turn_to(f.a, d3, dt, 9.0)
					var tr := _tritt(0.35)
					_hand["lia"] = [tr + d3 * 0.05 - _side * 0.05, tr - d3 * 0.05 - _side * 0.05]
					if t > 0.55:
						_naechste()
						_f0 = f.pos()
						f.geh_zu("klettern")
						f.akt = {"art": "k7", "von": _f0, "nach": _f0, "dauer": 1.0e6}
						f.a.aktion("stufe", 1.3)
						kit.ton("greifen")
				2:                                             # the foot in her hands, up
					var u := clampf(t / 1.35, 0.0, 1.0)
					var hub := smoothstep(0.3, 0.95, u) * 0.95
					var fz := fuss(0.4, 0.05)
					var wz: Vector3 = par.W(Vector3(fz.x, 0, fz.y))
					var p := _f0.lerp(Vector3(wz.x, _f0.y, wz.z), smoothstep(0.0, 0.5, u))
					p.y = _f0.y + hub
					f.akt["von"] = p
					f.akt["nach"] = p
					var tr2 := _tritt(maxf(0.35, hub + 0.02))
					_hand["lia"] = [tr2 + d3 * 0.05 - _side * 0.05, tr2 - d3 * 0.05 - _side * 0.05]
					_hand["figur"] = [_an_wand(1.5 + hub, -0.2), _an_wand(1.5 + hub, 0.2)]
					if u > 0.25 and not _geduckt:
						_geduckt = true
						L.a.aktion("heben", 1.7)
					if u >= 1.0:
						_naechste()
						_hand.erase("figur")
						f._hochziehen(K["ziel"], K["kante"])
				3:                                             # kit_figur.gd pulls her over the edge
					_hand["lia"] = null
					if f.zustand == "boden" or t > 5.0:
						_ende()
						L.modus = "wartet"
						k7.fertig("raeuberleiter")
		"maggie_hinauf":
			kit.regie.yaw = rotate_toward(float(kit.regie.yaw), hinauf + 0.8, dt * 2.4)
			match ph:
				0:
					var fd := _figur_zu(oben(0.42, 0.0), 1.6, dt)
					var ld: bool = L.gehen(fuss(0.75, 0.0), 2.4, dt)
					var mw: Vector2 = par.tal_von(kit.hund.welt()) if kit.hund != null else fuss(1.0)
					if kit.hund != null and t < dt * 1.5 and (mw.distance_to(fuss(1.0)) > 5.0 or ist_oben(mw)):
						kit.hund.setzen_welt(par.W(par.G(fuss(2.4, -1.0).x, fuss(2.4, -1.0).y)))
					var md := _maggie_zu(fuss(1.3, 0.0), dt)
					if fd:
						par.turn_to(f.a, -d3, dt, 6.0)
					if ld:
						L.schauen(fuss(2.0, 0.0), dt)
					if fd and ld and md and t > 0.7 or t > 5.0:
						_naechste()
						_m0 = kit.hund.welt() if kit.hund != null else Vector3.ZERO
						L.a.aktion("aufheben", 1.0)
				1:                                             # Lia picks her up and turns to the wall
					var u1 := clampf(t / 1.1, 0.0, 1.0)
					if u1 > 0.4:
						par.turn_to(L.a, d3, dt, 6.0)
					if kit.hund != null:
						var vor: Vector3 = L.a.global_position - Vector3(sin(L.a.heading), 0, cos(L.a.heading)) * 0.32 + Vector3(0, 0.85, 0)
						_maggie_an(_m0.lerp(vor, smoothstep(0.2, 1.0, u1)))
						_hand["lia"] = [_m(-0.1), _m(0.1)] if u1 > 0.3 else null
					if t > 0.4 and not _geduckt:
						_geduckt = true
						f.a.aktion("aufheben", 3.6)             # the figure kneels at the edge
					if u1 >= 1.0:
						_naechste()
						_m0 = kit.hund.welt() if kit.hund != null else Vector3.ZERO
						L.a.aktion("heben", 1.9)
				2:                                             # up, the figure takes her
					var u2 := clampf(t / 1.5, 0.0, 1.0)
					if kit.hund != null:
						var kz: Vector3 = K["kante"]
						var hoch := Vector3(kz.x, float(K["y1"]) - 0.45, kz.z) - d3 * 0.34
						var auf := Vector3(kz.x, float(K["y1"]), kz.z) + d3 * 0.35 - _side * 0.75
						var p2 := _m0.lerp(hoch, smoothstep(0.0, 0.55, u2))
						if u2 > 0.55:
							p2 = hoch.lerp(auf, smoothstep(0.55, 1.0, u2)) + Vector3(0, 0.3 * sin(clampf((u2 - 0.55) / 0.45, 0.0, 1.0) * PI), 0)
						_maggie_an(p2)
						_hand["lia"] = [_m(-0.1), _m(0.1)] if u2 < 0.6 else null
						_hand["figur"] = [_m(-0.1), _m(0.1)] if u2 > 0.45 else null
					if u2 >= 1.0:
						if kit.hund != null:
							var mp: Vector2 = oben(0.9, -0.9)
							kit.hund.setzen_welt(kit.hund.welt())
							kit.hund.zur_figur_laufen(par.W(par.G(mp.x, mp.y)))
							k7.bellen(kit.hund.welt(), 1)
						_ende()
						L.modus = "wartet"
						k7.fertig("maggie_hinauf")
		"lia_hochziehen":
			kit.regie.yaw = rotate_toward(float(kit.regie.yaw), hinauf + 0.8, dt * 2.4)
			match ph:
				0:
					var fd3 := _figur_zu(oben(0.4, 0.62), 1.6, dt)
					var ld3: bool = L.gehen(fuss(0.42, 0.0), 2.4, dt)
					if fd3:
						par.turn_to(f.a, -d3 - _side * 0.7, dt, 6.0)
					if ld3:
						par.turn_to(L.a, d3, dt, 6.0)
					if fd3 and ld3 and t > 0.6 or t > 5.0:
						_naechste()
						f.a.aktion("aufheben", 4.2)
				1:
					var gr: Vector3 = (K["kante"] as Vector3) + _side * 0.28 - d3 * 0.05
					_hand["figur"] = [Vector3(gr.x, float(K["y1"]) + 0.02, gr.z), null]
					if t > 0.5:
						_naechste()
						L.hochziehen(K["ziel"], K["kante"], func(): _lia_ist_oben())
						kit.ton("greifen")
				2:                                             # her arm in the hand of the figure
					var ar: Vector3 = L.a.global_position + Vector3(0, 1.3, 0) + _side * 0.25
					ar.y = minf(ar.y, float(K["y1"]) + 1.0)
					_hand["figur"] = [ar, null]
					if t > 6.0:
						_lia_ist_oben()


func _lia_ist_oben() -> void:
	if ablauf != "lia_hochziehen":
		return
	_ende()
	var L = k7.lia
	if not ist_oben(L.pos()):
		L.setzen(oben(0.8, 0.0))
	L.kern = L.pos()
	L.off = Vector2.ZERO
	L.spur.clear()
	L.modus = "folgen"
	L.a.aktion("freude", 1.3)
	k7.fertig("lia_hochziehen")


func _naechste() -> void:
	ph += 1
	t = 0.0
	_geduckt = false


func _tritt(h: float) -> Vector3:
	"""the hands of Lia: before the wall, h m over the ground"""
	var p := fuss(0.42, 0.12)
	var w: Vector3 = par.W(Vector3(p.x, 0, p.y))
	return Vector3(w.x, float(K["y0"]) + h, w.z)


func _an_wand(h: float, seite: float) -> Vector3:
	var p := fuss(0.03, seite)
	var w: Vector3 = par.W(Vector3(p.x, 0, p.y))
	return Vector3(w.x, float(K["y0"]) + h, w.z)


func _m(seite: float) -> Vector3:
	return kit.hund.welt() + _side * seite + Vector3(0, 0.12, 0)


func _kamera(dt: float) -> void:
	"""Maggie and Lia come up: seen from below beside the wall, the edge with both of them in the picture (kit_regie would stand
	behind the figure, and the edge would hide the others)"""
	_kam_t += dt
	var best := Vector2.INF
	for sd in [1.0, -1.0]:                                  # where there is dry, free ground
		for ab in [3.8, 3.2, 2.6]:
			var p := fuss(ab, 2.7 * float(sd))
			if best == Vector2.INF and G.abstand(p.x, p.y) > 0.7 and k7.hoehe(p) < float(K["y0"]) + 1.0:
				best = p
	if best == Vector2.INF:
		return
	var at: Vector3 = par.W(Vector3(best.x, 0, best.y))
	at.y = float(K["y0"]) + 2.3
	var kz: Vector3 = K["kante"]
	var zu := Transform3D(Basis.IDENTITY, at).looking_at(Vector3(kz.x, float(K["y1"]) - 0.25, kz.z), Vector3.UP)
	var cam: Camera3D = main.view_cam
	cam.fov = 58.0
	cam.global_transform = _kam_von.interpolate_with(zu, smoothstep(0.0, 1.0, clampf(_kam_t / 1.1, 0.0, 1.0)))


func _process(dt: float) -> void:
	"""after kit_figur.gd: the hands on their points"""
	if ablauf in ["maggie_hinauf", "lia_hochziehen"] and kit.running and kit.phase == "spiel":
		_kamera(dt)
	if not laeuft() or not kit.running or kit.phase != "spiel" or _hand.is_empty():
		return
	for wer in ["lia", "figur"]:
		var hd = _hand.get(wer, null)
		if not (hd is Array):
			continue
		var ac = k7.lia.a if wer == "lia" else kit.figur.a
		if ac == null or not is_instance_valid(ac):
			continue
		hand_an(ac, hd)


static func hand_an(ac, hd: Array) -> void:
	"""[left, right] world points (null = free): anim_mensch.gd IK, only as far as the arm reaches"""
	if ac.anim == null or ac.arms.size() < 2:
		return
	var ik := {}
	var lang: float = 0.62 * float(ac.body_root.scale.y) if ac.body_root != null else 0.6
	for i in range(2):
		if hd[i] is Vector3:
			var dd: float = (ac.arms[i][0] as Node3D).global_position.distance_to(hd[i])
			ik["h%d" % i] = [hd[i], 1.0 - smoothstep(lang * 1.1, lang * 1.7, dd)]
	ac.anim.ik = ik
	ac.anim.ik_spaet()
	ac.anim.ik = {}
