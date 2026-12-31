extends Node3D
## «Frei erkunden», Ende der Welt (Nr. sim-81, A). In den grossen Welten (Bergtal, Ferienpark) geht es bis an den echten Rand, in den
## kleinen gut 170 m weit.
##   * Wo eine Strasse oder der Pass den Rand erreicht, steht ein Wegweiser (tore()): Taste / Knopf «Weiterreisen» oder einfach bis ans
##     Ende der Strasse gehen. Man wählt die Welt (Seite «reisen» im Rucksack-Fenster), kurze Überblendung, dann steht man dort am Eingang.
##   * Daneben hält die Natur auf: Nebel und Wind werden auf den letzten BAND Metern stärker, am Rand bellt Maggie, die Figur dreht um und
##     geht ein paar Schritte zurück.
## Nur als Person beim freien Erkunden. In der Geschichte gilt die Leine zur Gruppe (explore_person.gd _bounds), der Mover hat seine
## eigene Grenze. Ein neuer Ort für einen Wegweiser: eine Zeile in tore(). Test: erkunden_rand_test.gd.

const T = preload("res://scripts/i18n.gd")
const UI = preload("res://scripts/ui_style.gd")
const KF = preload("res://scripts/kacheln_fenster.gd")
const Worlds = preload("res://scripts/worlds.gd")
const BibB = preload("res://scripts/bib_berg.gd")

const KLEIN := 178.0                     # m: kleine Welten, vom Nullpunkt aus
const GROSS := {"bergtal": 1006.0, "ferienpark": 312.0}      # m: grosse Welten, von ihrer Mitte aus (Bt.LO 1024, Ferienpark NEAR 320)
const BAND := 45.0                       # m vor dem Rand beginnen Nebel und Wind
const TOR := 14.0                        # m um einen Wegweiser: hier hält nichts auf
const TOR_NAH := 7.0                     # m: hier steht «Weiterreisen»
const UMKEHR_S := 2.4
# die Ziele in dieser Reihenfolge: [Szene, Name, Symbol (kacheln_fenster.gd)]
const ZIELE := [["bergtal", "Bergtal", "map"], ["ferienpark", "Ferienpark am See", "tent"], ["festival", "Festival", "star"],
		["camping", "Campingplatz", "tent"], ["garten", "Zuhause", "pin"]]
const NEBEL := "shader_type canvas_item;
uniform sampler2D rausch : repeat_enable, filter_linear;
uniform float staerke = 0.0;
uniform vec3 farbe = vec3(0.85, 0.88, 0.92);
void fragment() {
	float a = texture(rausch, UV * vec2(0.7, 0.45) + vec2(TIME * 0.10, 0.0)).r;
	float b = texture(rausch, UV * vec2(1.6, 0.9) + vec2(TIME * 0.23, TIME * 0.01)).r;
	float d = clamp(staerke * (0.72 + 0.75 * (a * 0.6 + b * 0.4)), 0.0, 0.93);
	COLOR = vec4(farbe, d);
}"

var person                               # explore_person.gd
var main
var staerke := 0.0                       # 0 … 1: so nah am Rand
var umkehr := 0.0                        # s: so lange geht die Figur noch von selbst zurück
var reist := false
var _dir := Vector2.ZERO                 # ins Innere (Welt x / z)
var _tore: Array = []
var _fuer := ""                          # Szene (und Bau), zu der _tore und die Schilder gehören
var _wurzel: Node3D = null
var _nebel: ColorRect
var _mat: ShaderMaterial
var _schwarz: ColorRect
var _gefragt := false                    # am Strassenende schon einmal gefragt (bis man wieder weg ist)
var _wind_t := 0.0


func _ready() -> void:
	var l := CanvasLayer.new()
	l.layer = 4                                              # under the hints and the compass
	add_child(l)
	_nebel = ColorRect.new()
	_nebel.set_anchors_preset(Control.PRESET_FULL_RECT)
	_nebel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sh := Shader.new()
	sh.code = NEBEL
	_mat = ShaderMaterial.new()
	_mat.shader = sh
	_mat.set_shader_parameter("rausch", main.noise_tex)
	_nebel.material = _mat
	_nebel.visible = false
	l.add_child(_nebel)
	var l2 := CanvasLayer.new()
	l2.layer = 118
	add_child(l2)
	_schwarz = ColorRect.new()
	_schwarz.set_anchors_preset(Control.PRESET_FULL_RECT)
	_schwarz.color = Color(0, 0, 0, 0)
	_schwarz.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_schwarz.visible = false
	l2.add_child(_schwarz)


# ---- the size of the world -------------------------------------------------------------------------------------------------
func welt() -> String:
	return Worlds.world_of(str(main.scene))


func _inst():
	"""bergtal.gd / ferienpark.gd of the world around, the festival (kompakt.gd), null = a small world (or a place alone)"""
	var w := welt()
	return main.scenes.data.get(w if w != "festival" else "kompakt") if GROSS.has(w) or w == "festival" else null


func _lokal(p: Vector3) -> Vector2:
	var b = _inst()
	if b == null:
		return Vector2(p.x, p.z)
	var v: Vector3 = b.inv * p
	return Vector2(v.x, v.z)


func _welt_dir(d: Vector2) -> Vector2:
	var b = _inst()
	if b == null:
		return d
	var v: Vector3 = b.inv.basis.inverse() * Vector3(d.x, 0, d.y)
	return Vector2(v.x, v.z).normalized()


func grenze() -> float:
	return float(GROSS.get(welt(), KLEIN)) if _inst() != null else KLEIN


func rest(p: Vector3) -> float:
	"""m to the edge of the world"""
	var q := _lokal(p)
	return grenze() - maxf(absf(q.x), absf(q.y))


func klemme(p: Vector3) -> Vector3:
	"""the nearest place inside (x, z)"""
	var q := _lokal(p)
	var g := grenze()
	var c := Vector2(clampf(q.x, -g, g), clampf(q.y, -g, g))
	if c == q:
		return p
	var b = _inst()
	var v := Vector3(c.x, 0, c.y)
	if b != null:
		v = b.inv.affine_inverse() * v
	return Vector3(v.x, p.y, v.z)


# ---- the signposts -----------------------------------------------------------------------------------------------------------
static func tore_von(w: String, data: Dictionary) -> Array:
	"""[[name, place of the signpost, place on the way beside it, heading into the world], …] in the coordinates of the world"""
	match w:
		"bergtal":
			return [["Talstrasse", Vector2(243.5, -990), Vector2(238.5, -984), PI], ["Furggapass", Vector2(74.5, 990), Vector2(69, 984), 0.0]]
		"ferienpark":
			return [["Zufahrt", Vector2(-297, -53), Vector2(-292, -58), -PI / 2.0]]
		"festival":
			return [["Zufahrt", Vector2(-131, 25), Vector2(-126, 20), -PI / 2.0]]
	if data.has("road_z"):
		var z := float(data["road_z"])
		return [["Strasse", Vector2(-164, z + 4.0), Vector2(-160, z + 1.0), -PI / 2.0], ["Strasse", Vector2(164, z + 4.0), Vector2(160, z + 1.0), PI / 2.0]]
	return []


func tore() -> Array:
	"""[{name, schild, p, h}] in world coordinates; builds the signposts when the scene is new"""
	var kenn := "%s|%d" % [main.scene, main.scenes.root.get_instance_id() if main.scenes != null and is_instance_valid(main.scenes.root) else 0]
	if kenn == _fuer:
		return _tore
	_fuer = kenn
	_tore = []
	if _wurzel != null and is_instance_valid(_wurzel):
		_wurzel.queue_free()
	_wurzel = null
	var w := welt()
	var b = _inst()
	if GROSS.has(w) and b == null:
		return _tore                                         # a place alone, without its world
	for e in tore_von(w, main.scenes.data):
		var h := float(e[3])
		var d := _welt_dir(Vector2(-sin(h), -cos(h)))
		_tore.append({"name": e[0], "schild": _boden(e[1]), "p": _boden(e[2]), "h": atan2(-d.x, -d.y)})
	if not _tore.is_empty():
		_schilder()
	return _tore


func _boden(q: Vector2) -> Vector3:
	var v := Vector3(q.x, 0, q.y)
	var b = _inst()
	if b != null:
		v = b.inv.affine_inverse() * v
	v.y = main.ground_y(v.x, v.z)
	return v


func _schilder() -> void:
	_wurzel = Node3D.new()
	_wurzel.name = "rand_wegweiser"
	main.scene_parent.add_child(_wurzel)
	var bib = BibB.new(main, main.scenes, _wurzel, Transform3D.IDENTITY)
	for t in _tore:
		var aus := Vector2(sin(t["h"]), cos(t["h"]))         # out of the world
		var arme := []
		for z in ziele():
			arme.append([T.t(str(z[1])), ""])
		bib.add("hiking_sign", t["schild"], 0.0, {"here": T.t("Weiterreisen"), "both": true, "noob": true,
				"groups": [[atan2(-aus.y, aus.x), 0, arme.slice(0, 2)], [atan2(-aus.y, aus.x), 0, arme.slice(2)]]})
	bib.finish()


func ziele() -> Array:
	var w := welt()
	return ZIELE.filter(func(z): return Worlds.world_of(str(z[0])) != w)


func am_tor(p: Vector3, m := TOR_NAH) -> Dictionary:
	for t in tore():
		for k in ["schild", "p"]:
			if Vector2(p.x - t[k].x, p.z - t[k].z).length() < m:
				return t
		if m > TOR_NAH:                                      # ... and the road from there to the edge
			var a := Vector2(t["p"].x, t["p"].z)
			if Geometry2D.get_closest_point_to_segment(Vector2(p.x, p.z), a, a + Vector2(sin(t["h"]), cos(t["h"])) * 40.0).distance_to(Vector2(p.x, p.z)) < m * 0.6:
				return t
	return {}


# ---- every frame (explore_person.gd) -------------------------------------------------------------------------------------------
func gilt() -> bool:
	return person.ok() and bool(person.active) and person.story() == null and not person.hund_steuert() \
			and not (main.get("kit") != null and bool(main.kit.running))


func vor(dt: float, ein: Dictionary) -> void:
	"""the wishes of this frame: while turning back the figure walks inward by itself"""
	if umkehr <= 0.0:
		return
	umkehr -= dt
	if not am_tor(person.actor.position, TOR).is_empty() or rest(person.actor.position) > 14.0:
		umkehr = 0.0                                         # (somewhere else now)
		return
	ein["mv"] = _dir
	ein["run"] = false
	ein["sprung"] = false


func nach(dt: float) -> void:
	if not gilt():
		staerke = 0.0
		_zeigen(dt)
		if person.ok() and person.story() == null and rest(person.actor.position) < 0.0:
			person._setz_xz(klemme(person.actor.position))   # (as the dog: the person stays inside too)
		return
	var p: Vector3 = person.actor.position
	var r := rest(p)
	var tor := {} if r > BAND + 30.0 else am_tor(p, TOR)
	if r <= 0.0:
		person._setz_xz(klemme(p))
	if tor.is_empty():
		staerke = clampf(1.0 - r / BAND, 0.0, 1.0)
		if am_tor(p, TOR * 1.6).is_empty():
			_gefragt = false
		if r < 4.0 and umkehr <= 0.0:
			_umkehren(p)
	else:
		staerke = clampf(1.0 - r / BAND, 0.0, 1.0) * 0.25
		if r < 2.0 and not _gefragt:
			_gefragt = true
			fragen()
	_zeigen(dt)


func _umkehren(p: Vector3) -> void:
	var q := _lokal(p)
	_dir = _welt_dir(Vector2(-signf(q.x), 0) if absf(q.x) > absf(q.y) else Vector2(0, -signf(q.y)))
	umkehr = UMKEHR_S
	main.start_info = T.t("Hier geht es nicht weiter. An der Strasse steht ein Wegweiser.") if not tore().is_empty() else T.t("Hier geht es nicht weiter.")
	if person.hund != null:
		person.hund._bellen()


func _zeigen(dt: float) -> void:
	var ist := float(_mat.get_shader_parameter("staerke")) if _mat.get_shader_parameter("staerke") != null else 0.0
	var neu := move_toward(ist, staerke, dt * 1.2)
	_mat.set_shader_parameter("staerke", neu)
	if neu > 0.01:                                           # as dark as the day
		var hell := lerpf(0.1, 1.0, smoothstep(-8.0, 8.0, float(main.sun_el())))
		_mat.set_shader_parameter("farbe", Vector3(0.85, 0.88, 0.92) * hell)
	_nebel.visible = neu > 0.01
	_wind_t -= dt
	if staerke > 0.25 and _wind_t <= 0.0:
		_wind_t = 6.0
		person.ton("wind")


# ---- travelling ------------------------------------------------------------------------------------------------------------------
func fragen() -> void:
	person.sachen.menu(true)
	person.sachen.seite = "reisen"
	person.sachen._menu_bauen()


func seite_bauen(box: VBoxContainer) -> void:
	"""the page of the rucksack window (erkunden_sachen.gd): where to?"""
	var kopf := HBoxContainer.new()
	box.add_child(kopf)
	var ti := Label.new()
	ti.text = T.t("Wohin?")
	ti.add_theme_font_override("font", UI.heading_font())
	ti.add_theme_font_size_override("font_size", 16)
	ti.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	kopf.add_child(ti)
	KF.titel(ti)
	var zu := Button.new()
	zu.text = "✕"
	zu.name = "zu"
	zu.tooltip_text = T.t("Schliessen")
	zu.focus_mode = Control.FOCUS_NONE
	zu.custom_minimum_size = Vector2(44, 40)
	zu.pressed.connect(func(): person.sachen.menu(false))
	kopf.add_child(zu)
	for z in ziele():
		var b := Button.new()
		b.name = "reise_" + str(z[0])
		b.focus_mode = Control.FOCUS_NONE
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.custom_minimum_size = Vector2(170, 48)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.text = T.t(str(z[1]))
		b.pressed.connect(func(): reisen(str(z[0])))
		KF.kachel(b, str(z[2]))
		box.add_child(b)


func reisen(szene: String) -> bool:
	if reist or not ZIELE.any(func(z): return z[0] == szene):
		return false
	reist = true
	person.sachen.menu(false)
	_schwarz.visible = true
	var tw := create_tween()
	tw.tween_property(_schwarz, "color:a", 1.0, 0.35)
	await tw.finished
	await get_tree().process_frame
	var ex = person.ex
	ex.set_on(false)
	main.set_scene(szene)
	var da: bool = ex.frei_erkunden()
	if da:
		var t := tore()
		if not t.is_empty():
			person.place(t[0]["p"])
			person.figur.setzen(person.figur.pos(), float(t[0]["h"]))
			person.regie.hinter_figur()
		_gefragt = true
	staerke = 0.0
	umkehr = 0.0
	for i in range(3):
		await get_tree().process_frame
	tw = create_tween()
	tw.tween_property(_schwarz, "color:a", 0.0, 0.5)
	await tw.finished
	_schwarz.visible = false
	reist = false
	return da


func info() -> Dictionary:
	return {"rest": snappedf(rest(person.actor.position), 0.1) if person.ok() else -1.0, "staerke": snappedf(staerke, 0.01), "umkehr": umkehr > 0.0,
			"tore": tore().size(), "am_tor": str(am_tor(person.actor.position).get("name", "")) if person.ok() else "", "reist": reist}
