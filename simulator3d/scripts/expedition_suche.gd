extends Node
## Expedition: Suchen und Retten (Aufträge 3 und 4). Im letzten Teil des Wegs beginnt das Suchgebiet: der Pfeil geht aus, gefunden wird mit dem
## Wärmebild am Roboter (eigene kleine Ansicht derselben Welt, nur die Wärme-Ebene). Es geht immer gut aus: Niemand ist schwer
## verletzt, und nach HILFE_S Sekunden zeigt der Pfeil doch noch hin.
##   * Personen: actor.gd als «puppet» (hier geführt, dort nur bewegt). Sie sitzen, stehen auf, sobald der Roboter da ist,
##     und gehen bei Auftrag 4 hinter ihm her zurück zur Seilbahn.
##   * Plätze: jedes Mal zufällig im Suchgebiet, nur wo der Roboter hinkommt (platz_ok).

const T = preload("res://scripts/i18n.gd")
const ActorS = preload("res://scripts/actor.gd")
const FUND := 4.5                      # m bis zum Roboter
const HILFE_S := 75.0
const NACH := 2.6                      # m Abstand beim Mitgehen

var ex                                 # expedition.gd
var leute: Array = []                  # [{a: actor, ort: Vector2, da: bool}]
var laeuft := false                    # im Suchgebiet
var zeit := 0.0
var nebel := 0.0                       # Ziel-Dichte, 0 = keiner
var bild_an := false
var _nebel := 0.0
var _vp: SubViewport = null
var _cam: Camera3D = null
var _spur: Array = []                  # Weg des Roboters fürs Mitgehen (Tal-Meter)


func bauen(au: Dictionary) -> void:
	nebel = float(au.get("nebel", 0.0))
	var rng := RandomNumberGenerator.new()
	rng.randomize()
	var orte := orte_suchen(au, rng)
	for i in range(orte.size()):
		var w: Vector3 = ex.hl.bt.WG(orte[i].x, orte[i].y)
		var a = ActorS.new()
		a.name = "expedition_person_%d" % i
		ex.main.add_child(a)
		var h := rng.randf() * TAU
		a.setup(ex.main, "person", w, w + Vector3(-sin(h), 0, -cos(h)), 1.2)
		a.puppet = true
		a.crouch = 1.0
		a.cur_speed = 0.0
		leute.append({"a": a, "ort": orte[i], "da": false})


func orte_suchen(au: Dictionary, rng: RandomNumberGenerator) -> Array:
	"""zufällige Plätze: am See neben dem Uferweg, in der Schlucht dem Grund entlang"""
	var out := []
	var n := int(au.get("leute", 1))
	for versuch in range(4000):
		if out.size() >= n:
			break
		var g: Vector2 = au["gebiet_s"]                      # Meter auf dem Weg: von … bis
		var s := lerpf(g.x, g.y, (out.size() + rng.randf()) / n)
		var p: Vector2 = ex.A.punkt(ex._weg, s)
		var q := p + Vector2(rng.randf_range(-1.2, 1.2), rng.randf_range(-1.2, 1.2))
		if au.has("seite"):                                  # neben dem Weg, so viele Meter
			var d: Vector2 = (ex.A.punkt(ex._weg, s + 2.0) - ex.A.punkt(ex._weg, s - 2.0)).normalized().orthogonal()
			q = p + d * rng.randf_range(au["seite"].x, au["seite"].y) * (1.0 if rng.randf() < 0.5 else -1.0)
			if not platz_ok(p, q):
				continue
		if out.any(func(o): return o.distance_to(q) < 12.0):
			continue
		out.append(q)
	if out.is_empty():
		out.append(ex.A.punkt(ex._weg, au["gebiet_s"].y))
	return out


func platz_ok(von: Vector2, q: Vector2) -> bool:
	"""trocken, flach, frei, und gerade hin ohne steile Stelle"""
	var Bt = ex.hl.bt.get_script()
	var w: Vector3 = ex.hl.bt.WG(q.x, q.y)
	if ex.main.keep_out(Vector2(w.x, w.z), 0.8, true, true).distance_to(Vector2(w.x, w.z)) > 0.01:
		return false
	for i in range(1, 21):
		var p := von.lerp(q, i / 20.0)
		if Bt.slope_deg(p.x, p.y, 2.0) > 24.0:
			return false
		for lk in Bt.LAKES:
			if Bt._ell(p, lk) < 1.04:
				return false
	return true


func weg() -> void:
	for l in leute:
		if is_instance_valid(l["a"]):
			l["a"].queue_free()
	leute = []
	bild(false)


func offen() -> int:
	return leute.filter(func(l): return not l["da"]).size()


func bild(on: bool) -> void:
	"""die kleine Wärme-Ansicht"""
	bild_an = on
	if on and _vp == null:
		_vp = SubViewport.new()
		_vp.size = Vector2i(200, 134)
		_vp.msaa_3d = Viewport.MSAA_DISABLED
		add_child(_vp)
		_cam = Camera3D.new()
		_cam.cull_mask = 2
		_cam.fov = 58.0
		_cam.near = 0.06
		_cam.far = 400.0
		_cam.environment = ex.main.th_env
		_vp.add_child(_cam)
	if _vp != null:
		_vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS if on else SubViewport.UPDATE_DISABLED


func textur() -> Texture2D:
	return _vp.get_texture() if _vp != null else null


func _process(dt: float) -> void:
	if ex == null or ex.robo() == null or ex.main == null:
		return
	if bild_an and _cam != null:
		var f: Vector3 = ex.robo().richtung()
		var p: Vector3 = ex.robo().model.com() + Vector3(0, maxf(0.35, ex.robo().umriss().y * 0.6), 0)
		_cam.global_position = p + f * 0.35
		_cam.look_at(p + f * 10.0 - Vector3(0, 0.6, 0), Vector3.UP)
	if nebel > 0.0 and not ex.auf_seilbahn():
		_nebel = move_toward(_nebel, nebel, dt * nebel / 6.0)
		ex.main.env.fog_density = maxf(ex.main.env.fog_density, _nebel)
	if laeuft:
		zeit += dt
	var r: Vector3 = ex.robo().tal_pos()
	var q := Vector2(r.x, r.z)
	if _spur.is_empty() or (_spur[-1] as Vector2).distance_to(q) > 0.4:
		_spur.append(q)
		if _spur.size() > 80:
			_spur.pop_front()
	var nr := 0
	for l in leute:
		var a = l["a"]
		if not is_instance_valid(a):
			continue
		if not l["da"]:
			if laeuft and q.distance_to(l["ort"]) < FUND:
				l["da"] = true
				ex.gefunden(offen())
			continue
		nr += 1
		a.crouch = move_toward(a.crouch, 0.0, dt * 1.2)
		_mitgehen(l, a, q, nr, dt)


func _mitgehen(l: Dictionary, a, q: Vector2, nr: int, dt: float) -> void:
	"""auf der Spur des Roboters hinterher, sonst zu ihm schauen"""
	var o: Vector2 = l["ort"]
	var soll := NACH + 1.3 * (nr - 1)
	var ziel := q
	if ex.phase == "geleiten" and a.crouch < 0.2:
		var rest := soll
		for i in range(_spur.size() - 1, 0, -1):             # der Punkt «soll» Meter hinter dem Roboter
			var d := (_spur[i] as Vector2).distance_to(_spur[i - 1])
			ziel = _spur[i - 1]
			rest -= d
			if rest <= 0.0:
				break
	var weit := o.distance_to(ziel) if ziel != q else 0.0
	var v := 0.0
	if weit > 0.4 and o.distance_to(q) > soll * 0.8:
		v = clampf(weit * 1.2, 0.6, 3.2)                    # sie kommen nach, auch wenn er schnell ist
		o = o.move_toward(ziel, v * dt)
		l["ort"] = o
	var b = ex.hl.bt
	var w: Vector3 = b.WG(o.x, o.y)
	var hin: Vector3 = b.WG(ziel.x, ziel.y) - w if v > 0.0 else b.WG(q.x, q.y) - w
	if Vector2(hin.x, hin.z).length() > 0.2:
		a.heading = lerp_angle(a.heading, atan2(-hin.x, -hin.z), clampf(dt * 6.0, 0.0, 1.0))
	a.rotation.y = a.heading
	a.global_position = w
	a.cur_speed = v


func hinweis_ort():
	"""nach langer Suche: wo die nächste vermisste Person ist (Vector2), sonst null"""
	if zeit < HILFE_S:
		return null
	for l in leute:
		if not l["da"]:
			return l["ort"]
	return null
