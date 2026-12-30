extends Node
## Kapitel 8: das Gemeinsame der fünf Action-Szenen (kit_k8_stamm / _rutsche / _maggie / _griffe / _bruecke.gd).
## Schnittstelle (Bauplan): _init(regeln), start(), laeuft(), tick(dt, ein) -> die Eingabe, die noch gilt, sofort(), zurueck(),
## info(), aufraeumen(). Dazu freiwillig für kit_k8.gd: prompt() (Text für den Aktions-Knopf, "" = keiner) und
## vorbereiten() (beim Beginn der Station: Teile und Tiere an ihren Platz).
## Ablauf: kit_k8.tick ruft tick VOR den Figuren (die Szene setzt die Figur, Zustand «k8» von kit_figur.gd: dort bewegt sie niemand
## sonst), _process hier läuft NACH kit_spaet.gd (Hände, Füsse, Kamera, fallende Teile, Lia und Maggie auf ihrem Weg).
## Wer fällt: _sturz() = kurze Blende, dann zurueck() (die Szene steht wieder am letzten sicheren Ort). Niemand verletzt sich.
## Springt etwas von aussen dazwischen («Zum letzten Checkpoint», ein Film, setzen), bricht die Szene ab und alles steht wieder.

const Quality = preload("res://scripts/quality.gd")
const GRAV := 13.0                     # like kit_figur.gd
const BLENDE_S := 0.55                 # s until the picture is dark (hud.blende(1.1))
const FALL_WEG := 4.0                  # s: a falling piece is out of the picture

var r                                  # the rules (kit_k8.gd)
var kit
var par
var main
var id := ""                           # the action this scene finishes
var an := false
var frei := false                      # the figure is in the hands of kit_figur.gd / the player just now
var ph := ""
var t := 0.0                           # s in the phase
var stuerze := 0
var versuche := 0
var _blende := -1.0
var _regie_alt := {}
var _ik := {}
var _info := {}
var _kipp_bild := 0.0                  # rad: the camera leans
var _fov := 0.0                        # added to the picture angle
var _kam := {}                         # an own camera: {zu, fov, t, d, von}
var _holder: Node3D = null
var _staub: Array = []
var _staub_i := 0
var _brocken: Array = []
var _brocken_i := 0
var _fall: Array = []                  # falling pieces: {n, v, w, t, tr}
var _haeng_t := -1.0                    # s one hangs (kept while the game pauses)
var _lia_y = null                       # her height in this picture (actor.gd puts her on the ground: again in _process)
var _zug: Array = []                   # Maggie on her way (kit_k8.gd reads «wer»): {wer, pts, s, v, fertig}


func _init(regeln) -> void:
	r = regeln
	kit = r.kit
	par = r.par
	main = r.main
	process_priority = 97                                   # after kit_spaet.gd (95) and Lia (96)


# =======================================================================================================================
# the interface
# =======================================================================================================================
func start() -> void:
	pass


func laeuft() -> bool:
	return an


func sofort() -> void:
	pass


func zurueck() -> void:
	pass


func prompt() -> String:
	return ""


func vorbereiten() -> void:
	pass


func orte():
	"""the script with the places (heights of the holds, the bridge, the trunk)"""
	return load("res://scripts/kit_k8_orte.gd")


func y_welt(y_tal: float) -> float:
	return float(par.y_welt(y_tal))


func info() -> Dictionary:
	return {"an": an, "ph": ph, "t": snappedf(t, 0.01), "stuerze": stuerze, "versuche": versuche}


func aufraeumen() -> void:
	an = false
	_zug.clear()
	alles_ganz()
	_regie_zurueck()
	if _holder != null and is_instance_valid(_holder):
		_holder.queue_free()
	_holder = null


func tick(dt: float, ein: Dictionary) -> Dictionary:
	if not an or kit.phase != "spiel" or kit.figur == null or not kit.figur.ok():
		return ein
	if _fremd():
		abbrechen()
		return ein
	t += dt
	if _blende >= 0.0:
		_blende -= dt
		if _blende < 0.0:
			zurueck()
		return nur_schauen()
	return _tick(dt, ein)


func _tick(_dt: float, ein: Dictionary) -> Dictionary:
	return ein


func _fremd() -> bool:
	var z := str(kit.figur.zustand)
	return z in ["zurueck", "film"] or (not frei and z == "boden")


func abbrechen() -> void:
	"""something else took the figure (checkpoint of the pause menu, a film): everything stands as before, the action is offered again"""
	an = false
	_blende = -1.0
	_haltung_weg()
	alles_ganz()
	_regie_zurueck()
	_gefaehrten_frei()


func _gefaehrten_frei() -> void:
	_zug.clear()
	if lia_ok() and str(r.lia.modus) == "skript":
		lia_frei(r.lia._hinter(2.6))                         # (behind the figure, not in her: 29.12.2026)
	if kit.hund != null and str(kit.hund.modus) == "gesteuert" and not kit.steuer_maggie:
		kit.hund.modus = "folgen"


func _sturz() -> void:
	"""fallen: a short fade, then back at the last safe place"""
	if _blende >= 0.0:
		return
	stuerze += 1
	kit.merke("sturz")
	kit.merke("sturz_" + id)
	_blende = BLENDE_S
	kit.hud.blende(1.1)


func ruf(key: String) -> void:
	"""a short call while the game goes on (kit_k8_daten.gd ZURUFE)"""
	var Z: Dictionary = kit.daten.get_script_constant_map().get("ZURUFE", {})
	if Z.has(key):
		kit.sag(kit.tx(str(Z[key][0])), str(Z[key][1]))


func _phase(p: String) -> void:
	ph = p
	t = 0.0


# =======================================================================================================================
# places, input
# =======================================================================================================================
func w3(p: Vector2, dy := 0.0) -> Vector3:
	"""valley point -> world, on the ground"""
	var w: Vector3 = par.W(Vector3(p.x, 0, p.y))
	return Vector3(w.x, float(main.ground_y(w.x, w.z)) + dy, w.z)


func boden(w: Vector3) -> float:
	return float(main.ground_y(w.x, w.z))


func tal(w: Vector3) -> Vector2:
	return par.tal_von(w)


func teil(n: String) -> Node3D:
	"""a moving part of the world (kit_k8_welt.gd teile), null = the scene builds a plain one"""
	var w = r.get("welt")
	if w == null or not is_instance_valid(w):
		return null
	var T = w.get("teile")
	if T is Dictionary and T.get(n) is Node3D and is_instance_valid(T[n]):
		return T[n]
	return null


func holder() -> Node3D:
	"""own things, in world coordinates"""
	if _holder == null or not is_instance_valid(_holder):
		_holder = Node3D.new()
		_holder.name = "k8_" + id
		_holder.top_level = true
		add_child(_holder)
		_holder.global_transform = Transform3D.IDENTITY
	return _holder


func handy() -> bool:
	return bool(kit.touch_an()) or Quality.lite()


static func flach(v: Vector3) -> Vector3:
	return Vector3(v.x, 0, v.z)


static func rechts(d: Vector3) -> Vector3:
	return d.cross(Vector3.UP).normalized()


func stick(ein: Dictionary, d: Vector3) -> Vector2:
	"""x: to the right of the direction d, y: along it (keyboard, controller and phone give the same «mv», relative to the camera)"""
	var mv: Vector2 = ein.get("mv", Vector2.ZERO)
	var v := Vector3(mv.x, 0, mv.y)
	return Vector2(v.dot(rechts(d)), v.dot(d))


func nur_schauen(ein := {}) -> Dictionary:
	return {"mv": Vector2.ZERO, "run": false, "sprung": false, "sprung_h": false, "aktion": false, "vor": 0.0, "quer": 0.0,
			"look": ein.get("look", Vector2.ZERO), "zoom": ein.get("zoom", 0.0)}


# =======================================================================================================================
# the figure
# =======================================================================================================================
func _nehmen() -> void:
	"""the scene moves the figure from now on"""
	frei = false
	kit.figur.geh_zu("k8")


func _lassen(w: Vector3, blick := Vector3.ZERO) -> void:
	"""the figure stands at w and belongs to the player again"""
	_haltung_weg()
	kit.figur.setzen(w, atan2(-blick.x, -blick.z) if blick.length() > 0.01 else null)
	kit.figur.geh_zu("boden")


func _haltung_weg() -> void:
	_ik = {}
	_info = {}
	if kit.figur != null and kit.figur.ok():
		var a = kit.figur.a
		if a.body_root != null:
			a.body_root.rotation.z = 0.0
			a.body_root.rotation.x = 0.0


func figur_an(p: Vector3, d: Vector3, tempo: float, dt: float, drehen := 9.0) -> void:
	var f = kit.figur
	var a = f.a
	a.position = p
	f.y = p.y
	f._p0 = p
	a.cur_speed = tempo
	if d.length() > 0.01:
		a.heading = rotate_toward(float(a.heading), atan2(-d.x, -d.z), drehen * dt)
		a.rotation.y = a.heading


# =======================================================================================================================
# Lia and Maggie
# =======================================================================================================================
func lia_ok() -> bool:
	var L = r.get("lia")
	return L != null and is_instance_valid(L) and bool(L.da) and bool(L.ok())


func lia_skript() -> bool:
	"""Lia belongs to the scene (she is fetched when she is not there)"""
	var L = r.get("lia")
	if L == null or not is_instance_valid(L):
		return false
	if not L.da or not L.ok():
		L.holen(tal(kit.figur.pos() - kit.figur.vorne() * 1.6))
		if not L.ok():
			return false
	L._abbrechen()
	L.modus = "skript"
	kit._person_ziel.erase("lia")
	return true


func lia_an(p: Vector3, d: Vector3, tempo: float, dt: float) -> void:
	if lia_ok():
		_puppe(r.lia.a, p, d, tempo, dt)
		_lia_y = p.y


func _puppe(a, p: Vector3, d: Vector3, tempo: float, dt: float) -> void:
	(a as Node3D).global_position = p
	a.cur_speed = tempo
	if flach(d).length() > 0.01:
		a.heading = rotate_toward(float(a.heading), atan2(-d.x, -d.z), 8.0 * dt)
		a.rotation.y = a.heading


func lia_frei(p: Vector2) -> void:
	if lia_ok():
		r.lia.setzen(p)
		r.lia.modus = "folgen"


func hund_da() -> bool:
	return kit.hund != null and is_instance_valid(kit.hund) and kit.hund.hund != null and is_instance_valid(kit.hund.hund)


func maggie_an(p: Vector3, d: Vector3, tempo: float, dt: float) -> void:
	"""this script moves her"""
	if not hund_da():
		return
	var h = kit.hund
	h.modus = "gesteuert"
	h.place(h.hund, h.VL(p), true)
	h.hund.cur_speed = tempo
	h.tempo = tempo
	if flach(d).length() > 0.01:
		h.hund.heading = rotate_toward(float(h.hund.heading), atan2(-d.x, -d.z), 8.0 * dt)
		h.hund.rotation.y = h.hund.heading


func maggie_frei(w: Vector3) -> void:
	if hund_da():
		kit.hund.setzen_welt(w)


func bellen(n := 1) -> void:
	if hund_da():
		kit.hund.bellen(kit.hund.ppos(kit.hund.hund), n)


func neben(w: Vector3, m := 1.1) -> Vector3:
	"""a place beside / behind w on about the same height"""
	for k in range(10):
		var q := w + Vector3(m, 0, 0).rotated(Vector3.UP, TAU * k / 10.0 + 0.4)
		if absf(boden(q) - boden(w)) < 0.4:
			return Vector3(q.x, boden(q), q.z)
	return w


func zug_start(wer: String, pts: PackedVector3Array, v: float, art := "", fertig := Callable()) -> void:
	"""Lia / Maggie goes along world points by herself, whatever the player does meanwhile (also over things in
	the air). art: what Lia does («balance»)"""
	if wer == "lia" and not lia_skript() or wer == "maggie" and not hund_da():
		return
	_zug = _zug.filter(func(z): return str(z["wer"]) != wer)
	_zug.append({"wer": wer, "art": art, "pts": pts, "s": 0.0, "v": v, "fertig": fertig})


static func auf_linie(pts: PackedVector3Array, s: float) -> Array:
	"""[point, direction, at the end?] after s metres"""
	for i in range(pts.size() - 1):
		var l := pts[i].distance_to(pts[i + 1])
		if s <= l or i == pts.size() - 2:
			var d := pts[i + 1] - pts[i]
			return [pts[i] + d * clampf(s / maxf(l, 0.001), 0.0, 1.0), flach(d).normalized(), s >= l]
		s -= l
	return [pts[0] if pts.size() > 0 else Vector3.ZERO, Vector3.ZERO, true]


func _zug_tick(dt: float) -> void:
	for z in _zug.duplicate():
		z["s"] = float(z["s"]) + float(z["v"]) * dt
		var e := auf_linie(z["pts"], float(z["s"]))
		var tempo := 0.0 if bool(e[2]) else float(z["v"])
		if str(z["wer"]) == "maggie":
			maggie_an(e[0], e[1], tempo, dt)
		else:
			lia_an(e[0], e[1], tempo, dt)
			if str(z["art"]) != "" and tempo > 0.0 and lia_ok():
				r.lia.a.aktion(str(z["art"]), 0.3)
		if bool(e[2]):
			_zug.erase(z)
			var cb: Callable = z["fertig"]
			if cb.is_valid():
				cb.call()
			elif str(z["wer"]) == "maggie":
				maggie_frei(e[0])
			else:
				lia_frei(tal(e[0]))


# =======================================================================================================================
# the picture: camera, dust, stones, falling pieces
# =======================================================================================================================
func kamera(d: Vector3, dt: float, dist: float, pitch: float, rate := 2.5) -> void:
	"""the follow camera stays behind the direction d (left on the stick is left in the picture)"""
	var g = kit.regie
	if _regie_alt.is_empty():
		_regie_alt = {"dist": g.dist, "pitch": g.pitch}
	g.drag_t = kit.uhr
	g.yaw = rotate_toward(float(g.yaw), atan2(-d.x, -d.z), rate * dt)
	g.dist = move_toward(float(g.dist), dist, 2.5 * dt)
	g.pitch = move_toward(float(g.pitch), pitch, 0.6 * dt)


func _regie_zurueck() -> void:
	_kipp_bild = 0.0
	_fov = 0.0
	if not _kam.is_empty():
		_kam = {}
		if kit.regie != null and kit.figur != null and kit.figur.ok():
			kit.regie.zur_folge(0.9)
	if not _regie_alt.is_empty() and kit.regie != null:
		kit.regie.dist = _regie_alt["dist"]
		kit.regie.pitch = _regie_alt["pitch"]
	_regie_alt = {}


func kam_zu(at: Vector3, blick: Vector3, dauer := 0.9, fov := 58.0) -> void:
	"""an own camera, softly from the picture of now; again with another place: it glides there"""
	at.y = maxf(at.y, boden(at) + 0.5)
	if at.distance_to(blick) < 0.3:
		return
	var zu := Transform3D(Basis.IDENTITY, at).looking_at(blick, Vector3.UP)
	if _kam.is_empty():
		_kam = {"von": main.view_cam.global_transform, "t": 0.0, "d": maxf(dauer, 0.01), "zu": zu, "fov": fov}
	else:
		_kam["zu"] = zu
		_kam["fov"] = fov


func kam_weg(blend := 0.9) -> void:
	if _kam.is_empty():
		return
	_kam = {}
	kit.regie.zur_folge(blend)


func ruhig() -> bool:
	return main.has_method("motion_reduced") and bool(main.motion_reduced())


func beben(st: float) -> void:
	kit.regie.schuetteln(st)


func staub(p: Vector3, gross := 1.0) -> void:
	"""a cloud of dust"""
	var n := 2 if handy() else 5
	if _staub.size() < n:
		var c := CPUParticles3D.new()
		c.one_shot = true
		c.emitting = false
		c.amount = 7 if handy() else 16
		c.lifetime = 1.5
		c.explosiveness = 0.85
		c.direction = Vector3(0, 1, 0)
		c.spread = 80.0
		c.gravity = Vector3(0, 0.25, 0)
		c.damping_min = 0.6
		c.damping_max = 1.2
		c.angle_max = 360.0
		c.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
		c.emission_sphere_radius = 0.35
		c.scale_amount_min = 0.7
		c.scale_amount_max = 1.7
		var qm := QuadMesh.new()
		qm.size = Vector2(0.9, 0.9)
		c.mesh = qm
		var mt := StandardMaterial3D.new()
		mt.albedo_color = Color(0.77, 0.72, 0.63, 0.27)
		mt.albedo_texture = par.get_script()._weich_tex()
		mt.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mt.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
		mt.vertex_color_use_as_albedo = true
		c.material_override = mt
		var gr := Gradient.new()
		gr.set_color(0, Color(1, 1, 1, 0.9))
		gr.set_color(1, Color(1, 1, 1, 0.0))
		c.color_ramp = gr
		c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		holder().add_child(c)
		_staub.append(c)
	var cp: CPUParticles3D = _staub[_staub_i % _staub.size()]
	_staub_i += 1
	cp.global_position = p
	cp.initial_velocity_min = 0.3 * gross
	cp.initial_velocity_max = 1.4 * gross
	cp.scale_amount_max = 1.7 * gross
	cp.restart()
	cp.emitting = true


func steine(p: Vector3, v := Vector3(0, 1, 0), kraft := 1.5) -> void:
	"""a handful of small stones"""
	var n := 1 if handy() else 4
	if _brocken.size() < n:
		var c := CPUParticles3D.new()
		c.one_shot = true
		c.emitting = false
		c.amount = 5 if handy() else 11
		c.lifetime = 1.7
		c.explosiveness = 0.8
		c.spread = 50.0
		c.gravity = Vector3(0, -9.8, 0)
		c.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
		c.emission_sphere_radius = 0.3
		c.angular_velocity_max = 300.0
		c.scale_amount_min = 0.4
		c.scale_amount_max = 1.4
		var bm := SphereMesh.new()
		bm.radius = 0.065
		bm.height = 0.1
		bm.radial_segments = 5
		bm.rings = 2
		c.mesh = bm
		var mt := StandardMaterial3D.new()
		mt.albedo_color = Color(0.27, 0.24, 0.19)
		mt.roughness = 1.0
		c.material_override = mt
		c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		holder().add_child(c)
		_brocken.append(c)
	var cp: CPUParticles3D = _brocken[_brocken_i % _brocken.size()]
	_brocken_i += 1
	cp.global_position = p
	cp.direction = v.normalized() if v.length() > 0.01 else Vector3.UP
	cp.initial_velocity_min = kraft * 0.4
	cp.initial_velocity_max = kraft
	cp.restart()
	cp.emitting = true


func fels(p: Vector3, gr: Vector3, eckig := true) -> MeshInstance3D:
	"""a plain rock of our own (only while the world has none), gr = size in m"""
	var mi := MeshInstance3D.new()
	var me: Mesh
	if eckig:
		me = BoxMesh.new()
	else:
		var sm := SphereMesh.new()
		sm.radius = 0.5
		sm.height = 1.0
		sm.radial_segments = 9
		sm.rings = 5
		me = sm
	mi.mesh = me
	holder().add_child(mi)
	mi.global_position = p
	mi.scale = gr
	par.fels(mi)
	return mi


func faellt(n: Node3D, v := Vector3.ZERO) -> void:
	"""a piece breaks off: it falls and turns, out of the picture after FALL_WEG s (alles_ganz() puts it back)"""
	if n == null or not is_instance_valid(n):
		return
	for e in _fall:
		if e["n"] == n:
			return
	_fall.append({"n": n, "v": v, "w": Vector3(randf_range(-1.4, 1.4), randf_range(-0.6, 0.6), randf_range(-1.4, 1.4)), "t": 0.0,
			"tr": n.global_transform, "da": n.visible})


func gefallen(n: Node3D) -> bool:
	for e in _fall:
		if e["n"] == n:
			return true
	return false


func alles_ganz() -> void:
	"""every fallen piece is in its place again"""
	for e in _fall:
		if is_instance_valid(e["n"]):
			(e["n"] as Node3D).global_transform = e["tr"]
			(e["n"] as Node3D).visible = e["da"]
	_fall.clear()


func _fall_tick(dt: float) -> void:
	for e in _fall:
		if float(e["t"]) > FALL_WEG or not is_instance_valid(e["n"]):
			continue
		e["t"] = float(e["t"]) + dt
		var n: Node3D = e["n"]
		if float(e["t"]) > FALL_WEG:
			n.visible = false
			continue
		e["v"] = (e["v"] as Vector3) + Vector3(0, -9.8 * dt, 0)
		n.global_position += (e["v"] as Vector3) * dt
		var w: Vector3 = e["w"]
		if w.length() > 0.01:
			n.global_basis = Basis(w.normalized(), w.length() * dt) * n.global_basis


func _process(dt: float) -> void:
	if kit == null or not kit.running or kit.phase in ["pause", "laden"]:
		if kit != null and kit.running and an and _haeng_t >= 0.0 and kit.figur != null and str(kit.figur.zustand) == "haengen":
			kit.figur.t = _haeng_t                           # (kit_figur.gd counts on in the pause menu and would let go)
		return
	_haeng_t = float(kit.figur.t) if an and kit.figur != null and str(kit.figur.zustand) == "haengen" else -1.0
	_fall_tick(dt)
	if _lia_y != null and lia_ok():
		(r.lia.a as Node3D).global_position.y = float(_lia_y)
	_lia_y = null
	if not _zug.is_empty():
		_zug_tick(dt)
		_lia_y = null
	if not an or kit.figur == null or not kit.figur.ok():
		return
	if str(kit.figur.zustand) == "k8":
		_glieder()
	_spaet(dt)
	if kit.phase == "spiel":
		_bild(dt)


func _spaet(_dt: float) -> void:
	pass


func _glieder() -> void:
	"""hands and feet on their points, only as far as they reach"""
	var a = kit.figur.a
	if a.anim == null:
		return
	a.anim.kit = _info
	if _ik.is_empty():
		return
	var sc: float = float(a.body_root.scale.y) if a.body_root != null else 0.95
	var ik := {}
	for i in range(2):
		var hk := "h%d" % i
		if _ik.has(hk) and a.arms.size() > i:
			var dd: float = (a.arms[i][0] as Node3D).global_position.distance_to(_ik[hk])
			ik[hk] = [_ik[hk], 1.0 - smoothstep(0.66 * sc, 0.95 * sc, dd)]
		var fk := "f%d" % i
		if _ik.has(fk) and a.legs.size() > i:
			var hp: Vector3 = (a.legs[i][0] as Node3D).global_position
			var fz: Vector3 = _ik[fk]
			if hp.distance_to(fz) > 0.82 * sc:
				fz = hp + (fz - hp).normalized() * 0.82 * sc
			ik[fk] = [fz, 1.0]
	a.anim.ik = ik
	a.anim.ik_spaet()
	a.anim.ik = {}


func _bild(dt: float) -> void:
	var cam: Camera3D = main.view_cam
	if cam == null:
		return
	if not _kam.is_empty():
		_kam["t"] = float(_kam["t"]) + dt
		var u := smoothstep(0.0, 1.0, clampf(float(_kam["t"]) / float(_kam["d"]), 0.0, 1.0))
		if u >= 1.0:                                          # there: on to a new place softly
			_kam["ist"] = (_kam.get("ist", _kam["zu"]) as Transform3D).interpolate_with(_kam["zu"], clampf(dt * 2.5, 0.0, 1.0))
			cam.global_transform = _kam["ist"]
		else:
			cam.global_transform = (_kam["von"] as Transform3D).interpolate_with(_kam["zu"], u)
		cam.fov = lerpf(62.0, float(_kam["fov"]), u)
		var k: float = float(kit.regie._sch) * 0.06
		cam.global_position += Vector3(randf_range(-k, k), randf_range(-k, k), randf_range(-k, k))
	elif str(kit.regie.art) == "folge" and str(kit.ansicht) == "folge" and not ruhig():
		cam.fov += _fov
		if absf(_kipp_bild) > 0.0005:
			cam.global_basis = cam.global_basis.rotated(-cam.global_basis.z.normalized(), _kipp_bild)
