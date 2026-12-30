extends Node3D
## Häuser (Nr. haeuser-1): Laden, Restaurant und Rezeption zum Hineingehen. Ein Knoten je Haus, Kind von «haus_<art>», angelegt vom
## Verwalter (haeuser_einbau.gd). Der Plan (Möbel, Plätze, Tür, Lampen) kommt aus haeuser_gast.gd innen_plan().
##   * Tür: zwei Flügel als eigene Knoten, gehen auf, wenn die eigene Figur, ihr Hund oder ein Besucher näher als 2 m ist. Standort
##     «rezeption» («nodoor»): das Türblatt des Türsensors schwenkt mit, ohne eine Meldung an MoveEye.
##   * Hindernisse: solange niemand hinein will, gilt der alte volle Hausblock – die Welt ist für Besucher, Mover und Testläufe wie
##     früher. Erst wenn die eigene Figur (oder ein Spieler am Handy) unter NAH_DRAN ist, treten Wände mit Türlücke, Tür und Möbel
##     an seine Stelle, danach wieder der Block.
##   * Boden: main.ground_fn wird solange ergänzt (Boden im Haus, Stufen als sanfte Rampe), danach ist sie wieder die alte.
##   * Leute: Figuren von actor.gd, erst ab 40 m (leichte Fassung 10 m), nur auf der Ebene der Ansicht (main.HELPER_LAYER), ohne Wärmebild, ohne Schatten
##     und nicht in main.visitors: MoveEye sieht und zählt sie nie.
##   * Licht: höchstens zwei Lampen ohne Schatten, nur wenn jemand nah ist; in der leichten Fassung keine.

const Gast = preload("res://scripts/haeuser_gast.gd")
const Person = preload("res://scripts/explore_person.gd")
const Stil = preload("res://scripts/menschen_stil.gd")

const TUER_AUF := 2.0                        # m bis zur Türmitte
const TUER_ZU := 2.6
const TUER_S := 0.7                          # so lange dauert Öffnen oder Schliessen
const NAH_DRAN := 8.0                        # m bis zur Hauswand: ab hier Wände statt Block
const WEG := 12.0
const LEUTE_AB := 40.0
const LEUTE_WEG := 50.0
const LEUTE_LEICHT := 10.0                   # leichte Fassung: eine Figur sind rund 60 Zeichenaufrufe
const LICHT_AB := 16.0
const PARK := Vector2(1.0e6, 1.0e6)          # ein Hindernis, das gerade nicht gilt
const ARM := 3.0                             # Kamera im Haus: kürzerer Arm

static var ohne_luecke := false              # nur für den Test: Wand ohne Türlücke
static var _innen_an: Array = []             # Häuser, deren Boden gerade gilt
static var _grund := Callable()              # die Bodenhöhe der Szene

var m
var e: Dictionary                            # Eintrag des Verwalters (Stufe, q)
var plan: Dictionary
var w := 0.0
var d := 0.0
var auf := 0.0                               # Tür 0 … 1
var offen_soll := false
var getauscht := false
var leute: Array = []
var _bloecke: Array = []                     # die alten Hindernisse [[Eintrag, Ort], …]
var _innen: Array = []                       # die neuen, beim ersten Mal angelegt
var _gesucht := false
var _gemaeht := false
var _tuer_ob := {}
var _fluegel: Array = []                     # [Knoten, Ort, Weise, Weg]
var _lampen: Array = []
var _hell := 0.0
var _t := 0.0
var _lage := Transform3D()
var _lage_i := Transform3D()
var _raum_von = null                         # explore_person.gd, solange die Kamera den Raum kennt
var _par_vorher = null
var _arm_vorher := 0.0


class Raum extends Person.ParLeer:
	## explore_person.par im Haus: s = x, q = z des Hauses (kit_regie.gd rechnet Räume in s / q)
	var xf := Transform3D()

	func sq_von(p: Vector3) -> Vector2:
		var l := xf.affine_inverse() * p
		return Vector2(l.x, l.z)

	func welt(s: float, q: float) -> Vector3:
		return xf * Vector3(s, 0, q)


static func neu(main, eintrag: Dictionary, nodoor: bool) -> Node3D:
	var b = load("res://scripts/haeuser_begehbar.gd").new()
	b.name = "begehbar"
	b.m = main
	b.e = eintrag
	b.plan = Gast.innen_plan(eintrag["art"], eintrag["q"])
	b.d = float(b.plan["tuer"][1]) * 2.0
	b.w = (b.plan["raum"] as Rect2).size.x + 0.36
	b.set_meta("nodoor", nodoor)
	(eintrag["node"] as Node3D).add_child(b)
	return b


func _ready() -> void:
	_lage = global_transform
	_lage_i = _lage.affine_inverse()


func _exit_tree() -> void:
	_boden_an(false)
	_kamera(false)


# ---- wer ist da -------------------------------------------------------------------------------------------------------
func _figur():
	"""die eigene Figur von «Frei erkunden» (explore_person.gd) oder null"""
	var ex = m.get("explore")
	if ex == null or not is_instance_valid(ex):
		return null
	var p = ex.get("person")
	return p if p != null and is_instance_valid(p) and p.ok() else null


func _eigene() -> Array:
	"""wer hinein darf (im Rahmen des Hauses): die eigene Figur, ihr Hund, Spieler am Handy"""
	var out := []
	var p = _figur()
	if p != null:
		out.append(_lage_i * (p.actor as Node3D).global_position)
		if p.hund != null and p.hund.has_method("bereit") and p.hund.bereit():
			out.append(_lage_i * (p.hund_pos() as Vector3))
	for v in m.visitors.get_children():
		if v.get("controlled") == true:
			out.append(_lage_i * (v as Node3D).global_position)
	return out


func abstand(p: Vector3) -> float:
	"""m bis zur Hauswand (Rahmen des Hauses), innen 0"""
	return Vector2(maxf(0.0, absf(p.x) - w / 2.0), maxf(0.0, absf(p.z) - d / 2.0)).length()


func drinnen(p: Vector3) -> bool:
	return (plan["raum"] as Rect2).grow(0.05).has_point(Vector2(p.x, p.z))


# ---- jedes Bild -------------------------------------------------------------------------------------------------------
func _process(dt: float) -> void:
	if m == null or m.visitors == null:
		return
	var da := _eigene()
	var nah := INF
	for p in da:
		nah = minf(nah, abstand(p))
	if nah < (WEG if getauscht else NAH_DRAN):
		if not getauscht:
			tauschen(true)
	elif getauscht:
		tauschen(false)
	_tuer(dt, da)
	_kamera(getauscht)
	var sicht := nah
	if m.view_cam != null and m.view_cam.is_inside_tree():
		sicht = minf(sicht, abstand(_lage_i * m.view_cam.global_position))
	_licht(dt, sicht)
	_t -= dt
	if _t <= 0.0:
		_t = 0.25
		_leute_tick(sicht)
		_boden_an(getauscht or not leute.is_empty())


# ---- Tür --------------------------------------------------------------------------------------------------------------
func _tuer(dt: float, da: Array) -> void:
	var t: Array = plan["tuer"]
	var mitte := Vector2(t[0], t[1])
	var r := TUER_ZU if offen_soll else TUER_AUF
	offen_soll = false
	for p in da:
		if Vector2(p.x, p.z).distance_to(mitte) < r:
			offen_soll = true
	if not offen_soll:
		for v in m.visitors.get_children():
			if v.get("kind") == "person":
				var p2: Vector3 = _lage_i * (v as Node3D).global_position
				if Vector2(p2.x, p2.z).distance_to(mitte) < r:
					offen_soll = true
					break
	var sensor: bool = get_meta("nodoor") and is_instance_valid(m.door_node)
	if sensor and m.door_open:
		offen_soll = true
	auf = move_toward(auf, 1.0 if offen_soll else 0.0, dt / TUER_S)
	var k := smoothstep(0.0, 1.0, auf)
	if sensor and auf > 0.0 and not m.door_open:                # main.gd setzt das Türblatt jedes Bild auf offen / zu
		m.door_node.rotation.y = -1.3 * k
	if not _tuer_ob.is_empty():
		_tuer_ob["c"] = PARK if auf > 0.5 or not getauscht else _tuer_ob["ort"]
	var st := int(e["stufe"])
	if st > 0 and _fluegel.is_empty():
		for f in Gast.fluegel(e["art"], e["q"], st):
			var mi := MeshInstance3D.new()
			mi.name = "fluegel%d" % _fluegel.size()
			mi.mesh = f[0].netz()
			mi.layers = 1
			add_child(mi)
			_fluegel.append([mi, f[1], f[2], f[3]])
	for f in _fluegel:                                          # in der fernen Fassung ist die Tür im Hausnetz
		var mi: MeshInstance3D = f[0]
		mi.visible = st > 0
		mi.position = f[1]
		if f[2] == "dreh":
			mi.rotation.y = deg_to_rad(float(f[3]) * k)
		else:
			mi.position.x += float(f[3]) * k


# ---- Hindernisse ------------------------------------------------------------------------------------------------------
func _finde(ort: Vector3, gx: float, gz: float) -> Dictionary:
	"""ein Hindernis der Bibliothek (bib_objekte.gd «ob») an seiner Stelle"""
	var c := _lage * ort
	var c2 := Vector2(c.x, c.z)
	for o in m._ob_near(c2):
		if o.has("h") and (o["c"] as Vector2).distance_to(c2) < 0.05 and (o["h"] as Vector2).distance_to(Vector2(gx, gz) / 2.0) < 0.02:
			return o
	return {}


func _kasten(x: float, z: float, gx: float, gz: float, h: float) -> Dictionary:
	m.add_obstacle_box(_lage * Vector3(x, 0, z), gx, gz, _lage.basis.get_euler().y)
	m.set_obstacle_height(h)
	return _merken()


func _kreis(x: float, z: float, r: float, h: float) -> void:
	m.add_obstacle(_lage * Vector3(x, 0, z), r)
	m.set_obstacle_height(h)
	_merken()


func _merken() -> Dictionary:
	var o: Dictionary = m.obstacles[-1]
	o["ort"] = o["c"]
	_innen.append(o)
	return o


func _bauen() -> void:
	"""Wände (aussen genau wie der alte Block, innen bis zum Raum), Tür, Möbel, Leute"""
	var ax := w / 2.0 + 0.1
	var az := d / 2.0 + 0.1
	var dick := 0.28
	var t: Array = plan["tuer"]
	var h: float = {"reception": 3.8, "shop": 3.5}.get(e["art"], 6.0)
	_kasten(-ax + dick / 2.0, 0, dick, 2.0 * az, h)
	_kasten(ax - dick / 2.0, 0, dick, 2.0 * az, h)
	_kasten(0, -az + dick / 2.0, 2.0 * ax, dick, h)
	var x0: float = t[0] - t[2] / 2.0
	var x1: float = t[0] + t[2] / 2.0
	_kasten((-ax + x0) / 2.0, az - dick / 2.0, x0 + ax, dick, h)
	_kasten((x1 + ax) / 2.0, az - dick / 2.0, ax - x1, dick, h)
	_tuer_ob = _kasten(t[0], az - dick / 2.0, t[2], dick, h)
	if ohne_luecke:
		_kasten(t[0], az - dick / 2.0, t[2], dick, h)
	var y0 := float(plan["boden"])
	for o in plan["hindernisse"]:
		_kasten(o[0], o[1], o[2], o[3], y0 + float(o[4]))
	for p in _plaetze():
		if p[3] != "sitzt":
			_kreis(p[0], p[1], 0.25, y0 + 1.7)
	if plan.has("treppe"):                                      # Handläufe und Kübel neben den Stufen
		var b: float = plan["treppe"][0]
		for s in [-1.0, 1.0]:
			_kasten(s * (b / 2.0 - 0.05), d / 2.0 + 0.9, 0.06, 1.7, 1.4)
			_kreis(s * 1.55, d / 2.0 + 0.45, 0.27, 1.1)
	if e["art"] == "shop":                                      # Obstkisten und Glacetruhe: nur dort, wo sie stehen
		_kasten(-0.135 * w + 0.075, d / 2.0 + 0.5, 0.43 * w + 0.75, 0.8, 0.9)


func tauschen(an: bool) -> void:
	"""an: Wände und Möbel statt des vollen Blocks; aus: wieder der Block"""
	if not _gesucht:
		_gesucht = true
		var b = _finde(Vector3.ZERO, w + 0.2, d + 0.2)
		if b.is_empty():                                           # ausserhalb des gebauten Ausschnitts: kein Haus zum Hineingehen
			return
		_bloecke.append([b, b["c"]])
		if e["art"] == "shop":
			var k = _finde(Vector3(0, 0, d / 2.0 + 0.5), w * 0.8, 0.8)
			if not k.is_empty():
				_bloecke.append([k, k["c"]])
	if _bloecke.is_empty():
		return
	getauscht = an
	if an and _innen.is_empty():
		_bauen()
	for b in _bloecke:
		b[0]["c"] = PARK if an else b[1]
	for o in _innen:
		o["c"] = o["ort"] if an else PARK
	_boden_an(an or not leute.is_empty())


# ---- Boden ------------------------------------------------------------------------------------------------------------
func _boden_an(an: bool) -> void:
	_innen_an = _innen_an.filter(func(h): return is_instance_valid(h) and h.is_inside_tree() and h != self)
	if an:
		_innen_an.append(self)
	var unsere: bool = m != null and m.ground_fn == Callable(get_script(), "boden_welt")
	if _innen_an.is_empty():
		if unsere:
			m.ground_fn = _grund
		_grund = Callable()
	elif not unsere and m.ground_fn.is_valid():                  # flache Szenen ohne eigene Bodenhöhe: der Boden liegt nur 2 cm tiefer
		_grund = m.ground_fn
		m.ground_fn = Callable(get_script(), "boden_welt")


static func boden_welt(x: float, z: float) -> float:
	var g: float = _grund.call(x, z) if _grund.is_valid() else 0.0
	for h in _innen_an:
		if is_instance_valid(h):
			g = h.boden(x, z, g)
	return g


func boden(x: float, z: float, g: float) -> float:
	if absf(x - _lage.origin.x) > 14.0 or absf(z - _lage.origin.z) > 14.0:
		return g
	var p := _lage_i * Vector3(x, _lage.origin.y, z)
	var y0 := float(plan["boden"])
	if absf(p.x) <= w / 2.0 + 0.1 and absf(p.z) <= d / 2.0 + 0.1:
		return _lage.origin.y + y0
	if plan.has("treppe") and absf(p.x) <= float(plan["treppe"][0]) / 2.0 + 0.04 and p.z > 0.0:
		var r := y0 - (p.z - d / 2.0 - 0.8) * 0.5                # durch die Mitte der Tritte
		if r > 0.0:
			return maxf(g, _lage.origin.y + minf(r, y0))
	return g


# ---- Kamera im Haus ---------------------------------------------------------------------------------------------------
func _kamera(an: bool) -> void:
	"""wie im Hospiz (hospiz_wege.gd _raum_kamera): die Kamera der Figur kennt Raum und Decke, kurzer Arm"""
	var p = _figur() if an else null
	var rein: bool = p != null and drinnen(_lage_i * (p.actor as Node3D).global_position)
	if rein and _raum_von == null:
		_raum_von = p
		_par_vorher = p.par
		var r := Raum.new()
		r.xf = _lage
		p.par = r
		_arm_vorher = float(p.regie.dist)
		p.regie.dist = minf(_arm_vorher, ARM)
		p.regie._decken = [{"id": e["art"], "s": 0.0, "q": 0.0, "ls": w / 2.0 - 0.18, "lq": d / 2.0 - 0.18}]
		p.regie._decken_ok = true
		p.decke_haken.append(_decke)
	elif not rein and _raum_von != null:
		if is_instance_valid(_raum_von):
			_raum_von.par = _par_vorher
			_raum_von.regie.dist = _arm_vorher
			_raum_von.regie._decken = []
			_raum_von.regie._raum = {}
			_raum_von.regie._um_dk = []
			_raum_von.decke_haken.erase(_decke)
		_raum_von = null
		_par_vorher = null


func _decke(p: Vector3, _figur_y: float) -> float:
	return _lage.origin.y + float(plan["decke"]) if drinnen(_lage_i * p) else INF


# ---- Licht ------------------------------------------------------------------------------------------------------------
func _leicht() -> bool:
	return load("res://scripts/haeuser_einbau.gd").leicht(m)


func _licht(dt: float, sicht: float) -> void:
	var soll := 1.0 if sicht < LICHT_AB and not _leicht() else 0.0
	_hell = move_toward(_hell, soll, dt * 1.5)
	if _hell > 0.0 and _lampen.is_empty():
		for s in [-1.0, 1.0]:                                     # je Raumhälfte eine
			var li := OmniLight3D.new()
			li.position = Vector3(s * w * 0.24, float(plan["decke"]) - 0.75, -d * 0.04)
			li.omni_range = maxf(w * 0.42, d * 0.62)
			li.omni_attenuation = 0.8
			li.light_color = Color(1.0, 0.86, 0.66)
			li.shadow_enabled = false
			add_child(li)
			_lampen.append(li)
	for li in _lampen:
		li.visible = _hell > 0.0
		li.light_energy = 1.0 * _hell


# ---- Leute ------------------------------------------------------------------------------------------------------------
func _plaetze() -> Array:
	return (plan["plaetze"] as Array).slice(0, 2 if _leicht() else 4)


func _leute_tick(sicht: float) -> void:
	var ab := LEUTE_LEICHT if _leicht() else LEUTE_AB
	if sicht > (LEUTE_LEICHT + 5.0 if _leicht() else LEUTE_WEG):
		for a in leute:
			if is_instance_valid(a):
				a.queue_free()
		leute = []
		return
	if sicht < LEUTE_AB and not _gemaeht:
		_gemaeht = true
		_maehen()
	var pl := _plaetze()
	if leute.size() < pl.size() and (sicht < ab or not leute.is_empty()):
		_boden_an(true)                                            # sie stehen auf dem Boden des Hauses
		leute.append(_jemand(pl[leute.size()]))                    # eine Figur aufs Mal: kein Ruck
	for a in leute:
		if is_instance_valid(a):
			_ebene(a)
			_tun(a)
			_hinsetzen(a)


func _maehen() -> void:
	"""die Wiese der Szene (Gruppe «meadow») wächst auch unter dem Haus: Büschel im Haus und auf den Stufen weg"""
	var fuss := Rect2(-w / 2.0 - 0.1, -d / 2.0 - 0.1, w + 0.2, d + 0.2)
	var stufen := Rect2(-1.2, 0, 2.4, d / 2.0 + 1.9) if plan.has("treppe") else fuss
	for n in get_tree().get_nodes_in_group("meadow"):
		var mi := n as MultiMeshInstance3D
		if mi == null or mi.multimesh == null or mi.multimesh.transform_format != MultiMesh.TRANSFORM_3D:
			continue
		var zu_mir := _lage_i * mi.global_transform
		if not (zu_mir * mi.get_aabb()).grow(1.0).intersects(AABB(Vector3(-w / 2.0, -2.0, -d / 2.0), Vector3(w, 5.0, d + 2.0))):
			continue
		for i in range(mi.multimesh.instance_count):
			var t := mi.multimesh.get_instance_transform(i)
			var p := zu_mir * t.origin
			var p2 := Vector2(p.x, p.z)
			if fuss.has_point(p2) or stufen.has_point(p2):
				mi.multimesh.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), t.origin - Vector3(0, 3.0, 0)))


func _jemand(p: Array) -> Node3D:
	var ort := _lage * Vector3(p[0], 0, p[1])
	var kurs: float = deg_to_rad(p[2]) + PI + _lage.basis.get_euler().y                      # actor.gd schaut nach -z
	var a = m.Actor.new()
	var alt: Dictionary = m.Actor.npc_look
	m.Actor.npc_look = {"pack": false, "umbrella": false, "hood": false, "lamp": ""}
	var stil := Stil.force
	Stil.force = "arbeit" if p[3] == "arbeitet" else "freizeit"      # drinnen keine Wanderstöcke
	a.top_level = true
	add_child(a)
	a.setup(m, "person", Vector3(ort.x, m.ground_y(ort.x, ort.z), ort.z), ort + Vector3(-sin(kurs), 0, -cos(kurs)), 1.2)
	m.Actor.npc_look = alt
	Stil.force = stil
	a.puppet = true
	a.heading = kurs
	a.rotation.y = kurs
	a.set_meta("nachbar", true)
	a.set_meta("tut", p[3])
	a.set_meta("seit", a.now_s())
	if p[3] == "sitzt":
		a.sit_seat = float(plan.get("sitzhoehe", 0.45))
		a._sit_k = 1.0
	if a.lamp != null:
		a.lamp.light_energy = 0.0
		a.lamp = null
		a.phone_out = false
	_ebene(a)
	_tun(a)
	return a


func _hinsetzen(a) -> void:
	"""das Becken über die Mitte des Sitzes: die Sitz-Animation des Figuren-Pakets hat es rund 0.35 m hinter der Figur"""
	if a.get_meta("tut") != "sitzt" or a.has_meta("sitzt_richtig") or a.now_s() < float(a.get_meta("seit")) + 0.8:
		return
	a.set_meta("sitzt_richtig", true)
	for sk in a.find_children("*", "Skeleton3D", true, false):
		var i: int = sk.find_bone("pelvis")
		if i >= 0:
			var z: float = (a.global_transform.affine_inverse() * sk.global_transform * sk.get_bone_global_pose(i).origin).z
			a.global_position -= a.global_transform.basis.z * (z - (0.08 if e["art"] == "restaurant" else -0.10))      # auf dem Sofa weiter vorn: die Beine davor
			return


func _ebene(a: Node) -> void:
	"""nur für die Ansicht: nie auf Ebene 1 (Kameras von MoveEye) oder 2 (Wärmebild)"""
	for n in a.find_children("*", "VisualInstance3D", true, false):
		if n is Light3D:
			(n as Light3D).visible = false
			continue
		var g := n as GeometryInstance3D
		if g == null or g.layers & 3 == 0:
			continue
		g.layers = m.HELPER_LAYER if g.layers & 1 else 0
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _tun(a) -> void:
	var now: float = a.now_s()
	if now < a.idle_until:
		return
	var was: Array = {"sitzt": ["sit", "sit", "sitdrink"], "arbeitet": ["talk", "", "look"]}.get(a.get_meta("tut"), ["look", "", "phone"])
	a.idle_kind = was[randi() % was.size()]
	a.look_yaw = randf_range(-0.5, 0.5)
	a.idle_until = now + randf_range(5.0, 12.0)
