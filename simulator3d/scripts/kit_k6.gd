extends Node
## «Die Karte des Grossvaters», Kapitel 6 «Das versteckte Tal»: die neuen Teile (gleiche Schnittstelle wie kit_k3.gd /
## kit_k4.gd; kit_abenteuer.gd lädt je Kapitel kit_k<n>.gd):
##   * das Tal: Boden aus k6_boden.gd (H6W-Gelände oder Platzhalter), die Kammer mit drei Rissen, der Gang (niedrig:
##     kriechen), Steinmannli des {bezug}s (drei Steine und ein Zeiger), Arven, Gumpen, Steg, Spalt mit Brett, Rastplatz,
##     die helle Kalkwand mit dem fremden Zeichen (erscheint nur im Streiflicht der untergehenden Sonne)
##   * Morgennebel, der an der Kanzel aufreisst; die Tageszeit läuft vom Morgen bis zur Dämmerung (ZEITEN je Szene)
##   * Wärmebild (wie Kapitel 4) für den Luftzug im Riss, den Luchs in der Wand und den Hohlraum hinter dem Zweiten Fall;
##     IR-Licht (wie Kapitel 2) für das Zeichen über dem Riss; Stirnlampe (wie Kapitel 1) für den Rauchquarz
##   * Figur und Hund: Taste H / Pfote wechselt (der andere folgt). Maggie holt Dosen aus Ritzen, schnüffelt die Spur des
##     Steinbocks, springt über den Spalt und beisst sich am Seil fest; die Figur hebt sie eine hohe Stufe hinunter und trägt
##     sie über den Steg. Jede Stelle geht auch mit einer Aktion der Figur (Blinki sagt es nach 20 s). Gibt es das allgemeine
##     «Maggie steuern» im Kit (kit.hund_steuern_allgemein), nimmt dieses Skript es, sonst seinen eigenen Wechsel.
##   * Funde werden fotografiert, nicht mitgenommen (Aktion «Fotografieren»); das Tier-Album zählt Fotos mit dem Tier im Bild.
##   * der weisse Steinbock: leise geheimnisvoll, taucht an den schwierigen Stellen auf (Filmschlüssel «steinbock»).
##   * am Ende: das Tal im «Frei erkunden» freigeschaltet (Spielstand k6_tal_frei) – nur über die Kammer, nie auf der Karte.
## Lite / Pi: weniger Bäume und Blumen, keine Lichter, das Zeichen blendet einfach ein.

const T = preload("res://scripts/i18n.gd")
const UI = preload("res://scripts/ui_style.gd")
const K4 = preload("res://scripts/kit_k4.gd")            # the thermal picture: the same shaders as Kapitel 4
const Haltung = preload("res://scripts/figur_haltung.gd")
const SS = preload("res://scripts/spielstand.gd")
const Quality = preload("res://scripts/quality.gd")

var kit
var par
var main
var daten
var _layer: CanvasLayer
var _root: Control
var lite := false

var nebel_an := false
var _nebel_k := 0.0                    # 0..1 how thick (the fog lifts slowly at the pulpit)
var _nebel_v := 0.0
var waerme_an := false
var _waerme_lab: Label
var _schirm: ColorRect
var _glut_mat: ShaderMaterial
var _glut_t := 0.0
var _nur_waerme: Array = []            # cold air, the cool strip in the curtain: only in the thermal picture
var _karte_buch: PanelContainer = null # the diary card
var _skizze: Control = null
var skizze_an := false
var _skizze_gut := 0.0
var _pfote: Button = null
var _hund_lab: Label

var hund_an := false                   # the player steers Maggie (the K6 switch; the kit's general one wins when there)
var _h_alt := false
var tragen := false                    # Maggie in the arms (the footbridge)
var brett := false                     # the board lies across the gap
var warten_an := false
var steinbock: Node3D = null
var _sb := {}                          # the ibex moving: {von, nach (valley), t, d, h0, h1, weg}
var tiere := {}                        # album id -> node
var _tier_info := {}                   # album id -> {kind, node, base, art}
var album := {}                        # album id -> true (photographed)
var fotos_fund := {}                   # photo finds -> true
var steinmannli := {}                  # index -> true (seen)
var _sm_nodes: Array = []
var _zeichen_mat: StandardMaterial3D = null
var _zeichen_k := 0.0
var _zeichen_v := 0.0
var _ok_pos := Vector3.ZERO            # the last allowed position of the figure (the passage, the curtain)
var _beob := {}                        # the watching place: {t}
var _flucht := {}                      # album id -> time until it comes back
var _nass_alt := 0
var _skizze_hilfe := false
var _uhr_ziel := -1.0
var _sitzt_t := -1.0
var _riss_meldung := {}


func _init(k) -> void:
	kit = k
	process_priority = 1000                                # after bergtal.gd: its fog tick would undo the morning fog
	par = k.par
	main = k.main
	daten = k.daten
	name = "kit_k6"


# =======================================================================================================================
# the set
# =======================================================================================================================
func bauen() -> void:
	lite = Quality.lite() or str(main.quality) == "simple"
	_layer = CanvasLayer.new()
	_layer.layer = 118
	add_child(_layer)
	_root = Control.new()
	_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.theme = UI.theme()
	_layer.add_child(_root)
	_waerme_lab = _label(20, Color(1.0, 0.7, 0.3))
	_waerme_lab.text = T.t("WÄRMEBILD · MoveEye")
	_waerme_lab.visible = false
	_hund_lab = _label(17, Color(1.0, 0.85, 0.5))
	_hund_lab.visible = false
	_pfote = Button.new()
	_pfote.name = "k6_pfote"
	_pfote.text = "🐾"
	_pfote.tooltip_text = T.t("Figur / Maggie wechseln (H)")
	_pfote.focus_mode = Control.FOCUS_NONE
	_pfote.custom_minimum_size = Vector2(64, 64)
	_pfote.add_theme_font_size_override("font_size", 28)
	_pfote.pressed.connect(func(): hund_schalten(not hund_an))
	_root.add_child(_pfote)
	par._bedingung = func(a): return _bedingung(a)
	var echt: bool = par.boden != null and par.boden.echt != null
	if not echt:
		_kammer_bauen()
	_risse_bauen()
	_steinmannli_bauen()
	_wald_bauen()
	_schlucht_bauen()
	_wiese_bauen()
	_talende_bauen()
	_fotos_bauen()
	_tiere_bauen()


func _label(sz: int, col: Color) -> Label:
	var l := Label.new()
	l.add_theme_font_size_override("font_size", sz)
	l.add_theme_color_override("font_color", col)
	l.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.85))
	l.add_theme_constant_override("outline_size", 6)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(l)
	return l


func _g(x: float, z: float, dy := 0.0) -> Vector3:
	"""a valley point on the ground (valley space: the holder of the course)"""
	return par.G(x, z, dy)


func _box(p: Vector3, size: Vector3, col: Color, ry := 0.0, tk = "stone") -> MeshInstance3D:
	var n: Node3D = par.node(par.holder, p, ry)
	var mi: MeshInstance3D = par.part(n, par.boxm(size.x, size.y, size.z), Vector3.ZERO, col, tk)
	return mi


func _kammer_bauen() -> void:
	"""PLACEHOLDER (until the chamber of H5 and the terrain of H6W): the roof over the chamber and the passage"""
	var fels := Color(0.36, 0.34, 0.33)
	var kc: Vector3 = _g(-848.0, 490.0)
	par.fels(_box(Vector3(kc.x, kc.y + 3.1, kc.z), Vector3(12.0, 0.5, 7.0), fels))
	var x := -854.0
	while x > -887.0:
		var z := 491.5 + (x + 854.0) / (-886.0 + 854.0) * 2.5
		var low := false
		for kr in daten.KRIECHEN:
			if x <= float(kr[0]) and x >= float(kr[1]):
				low = true
		var g: Vector3 = _g(x, z)
		var h := 0.62 if low else 1.3
		par.fels(_box(Vector3(g.x, g.y + h + 0.5, g.z), Vector3(1.05, 1.0, 2.2), fels))
		x -= 1.0
	for i in range(4):                                     # crystals in the chamber (the Kristallkluft of K5)
		var p: Vector3 = _g(-844.0 - i * 1.6, 488.0 + (i % 2) * 4.0)
		var n: Node3D = par.node(par.holder, p, 0.4 * i)
		par.light_part(n, par.cylm(0.0, 0.12, 0.7, 6), Vector3(0, 0.35, 0), par.glow_mat(Color(0.75, 0.85, 1.0), 0.8, 0.85))


func _risse_bauen() -> void:
	"""three dark cracks at the back of the chamber; the cold air of the left one (thermal only), the sign above it (IR only),
	a cobweb in the right one"""
	var dunkel := Color(0.04, 0.04, 0.05)
	for r in [["riss_links", 491.5, 1.6], ["riss_mitte", 490.0, 1.3], ["riss_rechts", 488.5, 1.2]]:
		var g: Vector3 = _g(-853.6, float(r[1]))
		var mi := _box(Vector3(g.x, g.y + float(r[2]) * 0.5, g.z), Vector3(0.12, float(r[2]), 0.42 if str(r[0]) != "riss_rechts" else 0.16), dunkel)
		mi.material_override = par.m.mat(dunkel)
	# the cold air flowing out of the left crack: black in the thermal picture (cold), invisible otherwise
	var gl: Vector3 = _g(-853.0, 491.5)
	var kalt := MeshInstance3D.new()
	kalt.mesh = par.boxm(1.6, 0.9, 0.5)
	var km := StandardMaterial3D.new()
	km.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	km.albedo_color = Color(0, 0, 0)
	kalt.material_override = km
	par.holder.add_child(kalt)
	kalt.position = Vector3(gl.x + 0.6, gl.y + 0.6, gl.z)
	kalt.visible = false
	_nur_waerme.append(kalt)
	# the sign of Kapitel 2 above the left crack: two lines and a cross, only in the IR light
	var zn: Node3D = par.node(par.holder, Vector3(gl.x - 0.55, gl.y + 1.85, gl.z), 0.0)
	var ir_col := par.glow_mat(Color(0.95, 0.95, 1.0), 1.4)
	for dz in [-0.08, 0.08]:
		par.light_part(zn, par.boxm(0.02, 0.32, 0.025), Vector3(0, 0, dz), ir_col)
	var kr1: MeshInstance3D = par.light_part(zn, par.boxm(0.02, 0.22, 0.025), Vector3(0, -0.3, 0), ir_col)
	kr1.rotation.x = 0.785
	var kr2: MeshInstance3D = par.light_part(zn, par.boxm(0.02, 0.22, 0.025), Vector3(0, -0.3, 0), ir_col)
	kr2.rotation.x = -0.785
	zn.visible = false
	par._nur_ir.append(zn)
	var gr: Vector3 = _g(-853.4, 488.5)                    # the cobweb of the right one
	var netz := MeshInstance3D.new()
	netz.mesh = par.boxm(0.02, 0.5, 0.3)
	var nm := StandardMaterial3D.new()
	nm.albedo_color = Color(0.9, 0.9, 0.9, 0.35)
	nm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	netz.material_override = nm
	par.holder.add_child(netz)
	netz.position = Vector3(gr.x, gr.y + 0.6, gr.z)


func _steinmann(p: Vector3, zu: Vector2, echt: bool) -> Node3D:
	"""a cairn: three stones and a small pointer on top (his kind), or a round heap of natural rubble"""
	var n: Node3D = par.node(par.holder, p, 0.0)
	var col := Color(0.6, 0.57, 0.52)
	if echt:
		var y := 0.0
		for i in range(3):
			var r := 0.3 - i * 0.06
			par.fels(par.part(n, par.sphm(1.0, -1.0, 8), Vector3(0, y + r * 0.45, 0), col, "stone", Vector3(0, i * 1.1, 0), Vector3(r, r * 0.7, r * 0.9)))
			y += r * 0.9
		var d := Vector2(zu.x - (n.position.x), zu.y - n.position.z).normalized()
		var zeiger: MeshInstance3D = par.part(n, par.boxm(0.07, 0.07, 0.36), Vector3(d.x * 0.1, y + 0.04, d.y * 0.1), col.darkened(0.1), "stone")
		zeiger.rotation.y = atan2(d.x, d.y)
	else:
		for i in range(7):
			var a := i * 1.7
			par.fels(par.part(n, par.sphm(1.0, -1.0, 7), Vector3(cos(a) * 0.25 * (i % 3), 0.12 + 0.08 * (i % 2), sin(a) * 0.22 * (i % 3)), col.darkened(0.08 * (i % 3)),
					"stone", Vector3(0, a, 0), Vector3(0.2, 0.15, 0.18)))
	return n


func _steinmannli_bauen() -> void:
	_sm_nodes.clear()
	for s in daten.STEINMANNLI:
		_sm_nodes.append(_steinmann(_g(float(s[0]), float(s[1])), Vector2(float(s[2]), float(s[3])), true))
	_steinmann(_g(-948.0, 473.5), Vector2(-948.0, 480.0), false)   # the two heaps of rubble at the fork
	_steinmann(_g(-953.0, 472.5), Vector2(-953.0, 480.0), false)


const ARVEN := {"arve1": [-1132.0, 432.0, 2.0], "arve2": [-1146.0, 448.0, 2.5], "arve3": [-1141.0, 470.0, 3.0], "arve4": [-1158.0, 472.0, 3.5],
		"arve5": [-1166.0, 484.0, 4.0]}
var _arve_zeichen: Node3D = null


func _wald_bauen() -> void:
	"""the old stone pines (five big ones to measure, one with a split from the lightning), larches, logs, moss"""
	var rng := RandomNumberGenerator.new()
	rng.seed = 6611
	for id in ARVEN:
		var a: Array = ARVEN[id]
		var r := float(a[2]) * 1.6 / TAU                     # arm spans (1.6 m) -> the radius of the trunk
		_baum(_g(float(a[0]), float(a[1])), r, 16.0 + r * 4.0, true)
	var a5: Array = ARVEN["arve5"]
	var g5: Vector3 = _g(float(a5[0]), float(a5[1]))
	_arve_zeichen = par.node(par.holder, g5 + Vector3(0, 1.7, 0), 0.0)   # his sign at the height of his eyes, under the moss
	var r5 := float(a5[2]) * 1.6 / TAU
	for dz in [-0.07, 0.07]:
		par.part(_arve_zeichen, par.boxm(0.03, 0.3, 0.03), Vector3(r5 + 0.01, 0, dz), Color(0.2, 0.14, 0.08), "tree")
	var moos: MeshInstance3D = par.part(_arve_zeichen, par.sphm(0.32, 0.2, 8), Vector3(r5 + 0.02, 0, 0), Color(0.3, 0.42, 0.18), "tree")
	moos.name = "moos"
	var n := 0 if lite else 34
	for i in range(n):
		var t := rng.randf_range(0.0, 1.0)
		var x := lerpf(-1105.0, -1185.0, t) + rng.randf_range(-6.0, 6.0)
		var z := lerpf(400.0, 500.0, t) + rng.randf_range(-22.0, 22.0)
		var nn: Array = par.boden.naechst(Vector2(x, z))
		if float(nn[0]) > float(nn[3]) - 2.0 or Vector2(x, z).distance_to(Vector2(-1112.0, 408.0)) < 5.0:
			continue
		var nah := false
		for id in ARVEN:
			nah = nah or Vector2(x, z).distance_to(Vector2(float(ARVEN[id][0]), float(ARVEN[id][1]))) < 4.0
		if nah:
			continue
		_baum(_g(x, z), rng.randf_range(0.25, 0.55), rng.randf_range(10.0, 17.0), rng.randf() < 0.6)
	for i in range(6 if not lite else 2):                  # fallen logs lying across
		var x2 := lerpf(-1120.0, -1175.0, i / 5.0)
		var z2 := lerpf(415.0, 495.0, i / 5.0) + (8.0 if i % 2 == 0 else -9.0)
		var nd: Node3D = par.node(par.holder, _g(x2, z2, 0.25), i * 0.9)
		par.part(nd, par.cylm(0.28, 0.32, 6.0, 9), Vector3.ZERO, Color(0.35, 0.27, 0.19), "tree", Vector3(PI * 0.5, 0, 0))


func _baum(p: Vector3, r: float, h: float, arve: bool) -> void:
	var n: Node3D = par.node(par.holder, p, 0.0)
	par.part(n, par.cylm(r * 0.55, r, h * 0.55, 10), Vector3(0, h * 0.275, 0), Color(0.36, 0.26, 0.18), "tree")
	var krone := Color(0.18, 0.32, 0.16) if arve else Color(0.42, 0.55, 0.22)
	par.part(n, par.cylm(0.1, maxf(2.2, r * 3.4), h * 0.6, 9), Vector3(0, h * 0.62, 0), krone, "tree")
	if arve and r > 0.5:
		par.part(n, par.sphm(r * 2.6, r * 2.0, 8), Vector3(0, h * 0.92, 0), krone.darkened(0.1), "tree")
	main.add_obstacle(par.W(p), r + 0.15, false)
	main.set_obstacle_height(h)


var _wasser_mi: Array = []


func _wasser(c: Vector2, r: float, tief: float) -> void:
	var g: Vector3 = par.boden.naechst(c)
	var y := float(g[2]) - tief * 0.25
	var mi := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(r * 2.0, r * 2.0)
	mi.mesh = pm
	var wm := StandardMaterial3D.new()
	wm.albedo_color = Color(0.1, 0.45, 0.48, 0.78)
	wm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	wm.roughness = 0.1
	wm.metallic_specular = 0.8
	mi.material_override = wm
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	par.holder.add_child(mi)
	mi.position = Vector3(c.x, y, c.y)
	_wasser_mi.append(mi)


var _brett_n: Node3D = null
var _seil_n: MeshInstance3D = null


func _schlucht_bauen() -> void:
	"""the pools (water planes), the light and the dark stones, the plank on the wall, the board with its rope beyond the gap"""
	if par.boden.echt == null:
		_wasser(Vector2(-1199.0, 526.0), 5.2, 0.7)
		_wasser(Vector2(-1207.0, 541.0), 4.8, 0.9)
		_wasser(Vector2(-1386.0, 814.0), 3.8, 0.8)
	for id in par.dinge:
		var e: Dictionary = par.dinge[id]
		if str(id).begins_with("hell") or str(id).begins_with("dunkel"):
			var col := Color(0.78, 0.76, 0.7) if str(id).begins_with("hell") else Color(0.16, 0.26, 0.15)
			var nd = e.get("node", null)
			if nd != null:
				for mi in (nd as Node).find_children("*", "MeshInstance3D", true, false):
					(mi as MeshInstance3D).material_override = par.m.mat(col)
	var sg = par.dinge.get("steg", {}).get("node", null)
	if sg != null:
		(sg as Node3D).visible = false                      # (a log along the axis) - the plank: across, a board on two hooks
		var e2: Dictionary = par.dinge["steg"]
		var c2: Vector2 = e2["c"]
		var bn: Node3D = par.node(par.holder, Vector3(c2.x, float(e2["top"]) - 0.04, c2.y), 0.0)
		par.part(bn, par.boxm(0.42, 0.06, 6.2), Vector3.ZERO, Color(0.55, 0.4, 0.24), "tree")
		for dz in [-2.4, 0.0, 2.4]:
			par.part(bn, par.boxm(0.5, 0.05, 0.05), Vector3(-0.1, -0.06, dz), Color(0.35, 0.35, 0.37), 10.0)
	var S: Dictionary = daten.SPALT
	var dr: Vector2 = S["drueben"]
	_brett_n = par.node(par.holder, _g(dr.x, dr.y, 0.05), 0.0)
	par.part(_brett_n, par.boxm(0.5, 0.06, 3.0), Vector3(0, 0, 1.0), Color(0.55, 0.4, 0.24), "tree")
	_seil_n = MeshInstance3D.new()
	_seil_n.mesh = par.cylm(0.02, 0.02, 1.0, 6)
	_seil_n.material_override = par.m.mat(Color(0.8, 0.68, 0.42))
	par.holder.add_child(_seil_n)
	var sp: Vector2 = S["seil"]
	var a3: Vector3 = _g(dr.x, dr.y, 0.08)
	var b3: Vector3 = _g(sp.x, sp.y, 0.08) + Vector3(0, 0, -1.6)
	_seil_n.position = (a3 + b3) * 0.5
	_seil_n.scale = Vector3(1, a3.distance_to(b3), 1)
	_seil_n.look_at_from_position(_seil_n.position, b3, Vector3.UP)
	_seil_n.rotate_object_local(Vector3.RIGHT, PI * 0.5)
	# the cool strip in the second fall: where the curtain is thin (thermal only)
	var f2: Vector2 = daten.ANKER["fall2"]
	var kalt := MeshInstance3D.new()
	kalt.mesh = par.boxm(0.7, 2.4, 0.2)
	var km := StandardMaterial3D.new()
	km.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	km.albedo_color = Color(0, 0, 0)
	kalt.material_override = km
	par.holder.add_child(kalt)
	var gk: Vector3 = _g(-1235.0, f2.y)
	kalt.position = gk + Vector3(0, 1.2, -0.1)
	kalt.visible = false
	_nur_waerme.append(kalt)
	# the ladder of branches (the {bezug} built it): two poles, rungs of branches
	var gl: Vector3 = _g(-1235.0, 615.75)
	var ln: Node3D = par.node(par.holder, gl, 0.0)
	for dx in [-0.25, 0.25]:
		par.part(ln, par.cylm(0.05, 0.06, 7.6, 7), Vector3(dx, 3.8, 0.1), Color(0.4, 0.3, 0.2), "tree")
	var k := 0.35
	while k < 7.3:
		par.part(ln, par.cylm(0.03, 0.03, 0.58, 6), Vector3(0, k, 0.06), Color(0.45, 0.33, 0.21), "tree", Vector3(0, 0, PI * 0.5))
		k += 0.34


func _brett_legen(sofort: bool) -> void:
	"""Maggie pulled the rope: the board slides over the gap - a deck for the figure"""
	if brett:
		return
	brett = true
	var S: Dictionary = daten.SPALT
	var c: Vector2 = S["brett"]
	var top: float = par._H(c.x, c.y - 1.6) + 0.05
	var dk: Array = par._deck(c, 1.6, 0.25, top)          # (half along q = z, across the gap; half along s = x)
	par.dinge["brett"] = {"d": {"id": "brett", "art": "block"}, "c": c, "top": top, "decks": [dk], "node": _brett_n}
	var ziel := Vector3(c.x, top, c.y - 1.0)
	if _seil_n != null:
		_seil_n.visible = false
	if sofort or _brett_n == null:
		if _brett_n != null:
			_brett_n.position = ziel
		return
	var tw := _brett_n.create_tween()
	tw.tween_property(_brett_n, "position", ziel, 1.4).set_trans(Tween.TRANS_SINE)


var _rast: Node3D = null


func _wiese_bauen() -> void:
	"""the resting place: the overhanging block, the fire ring, the stone bench, the cup on its hook, the notches; the big block
	of the sketch; flowers"""
	var rp: Vector2 = daten.ANKER["rastplatz"]
	var g: Vector3 = _g(rp.x, rp.y)
	_rast = par.node(par.holder, g, 0.4)
	var fels := Color(0.62, 0.6, 0.55)
	par.fels(par.part(_rast, par.boxm(4.0, 2.0, 3.0), Vector3(-1.2, 2.6, 0.8), fels, "stone"))
	par.fels(par.part(_rast, par.boxm(1.4, 2.6, 3.0), Vector3(-2.6, 1.3, 0.8), fels, "stone"))
	for i in range(9):
		var a := i * TAU / 9.0
		par.fels(par.part(_rast, par.sphm(0.16, 0.12, 6), Vector3(1.2 + cos(a) * 0.5, 0.05, -0.6 + sin(a) * 0.5), Color(0.4, 0.38, 0.35), "stone"))
	par.part(_rast, par.boxm(1.6, 0.42, 0.45), Vector3(0.8, 0.21, 0.9), fels.darkened(0.1), "stone")
	par.part(_rast, par.cylm(0.05, 0.04, 0.1, 10), Vector3(-1.6, 1.25, 0.2), Color(0.7, 0.7, 0.72), 10.0)
	for i in range(23):
		par.part(_rast, par.boxm(0.015, 0.12, 0.01), Vector3(-1.9 + i * 0.035, 1.6, -0.71), Color(0.25, 0.23, 0.2), "stone")
	main.add_obstacle(par.W(g + Vector3(-1.2, 0, 0.8)), 1.4, false)
	main.set_obstacle_height(3.6)
	var bl: Vector3 = _g(-1292.0, 711.0)                   # the big block in the front left of the sketch
	var bn: Node3D = par.node(par.holder, bl, 0.3)
	par.fels(par.part(bn, par.sphm(1.0, -1.0, 9), Vector3(0, 1.2, 0), fels, "stone", Vector3.ZERO, Vector3(2.4, 1.8, 2.0)))
	main.add_obstacle(par.W(bl), 2.2, false)
	main.set_obstacle_height(3.0)
	if lite:
		return
	var rng := RandomNumberGenerator.new()               # flowers: gentian, arnica, alpenrose (one multimesh each)
	rng.seed = 2150
	for fc in [Color(0.2, 0.3, 0.9), Color(1.0, 0.75, 0.15), Color(0.9, 0.3, 0.45), Color(0.95, 0.95, 0.9)]:
		var xs: Array = []
		for i in range(140):
			var t := rng.randf()
			var p := (daten.ANKER["skizzen_platz"] as Vector2).lerp(Vector2(-1262.0, 655.0), t * 0.9) + Vector2(rng.randf_range(-40.0, 40.0), rng.randf_range(-30.0, 30.0))
			var nn: Array = par.boden.naechst(p)
			if float(nn[0]) > float(nn[3]) - 1.0:
				continue
			xs.append(Transform3D(Basis.from_scale(Vector3.ONE * rng.randf_range(0.6, 1.2)), _g(p.x, p.y, 0.12)))
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = par.sphm(0.06, 0.08, 5)
		mm.instance_count = xs.size()
		for i in range(xs.size()):
			mm.set_instance_transform(i, xs[i])
		var mmi := MultiMeshInstance3D.new()
		mmi.multimesh = mm
		var mt := StandardMaterial3D.new()
		mt.albedo_color = fc
		mmi.material_override = mt
		mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		par.holder.add_child(mmi)


func _talende_bauen() -> void:
	"""the bright limestone wall at the head of the valley, the strange sign (a picture of its own, invisible in full light),
	the notch «G» beside it"""
	var w: Vector2 = daten.ANKER["talende_wand"]
	var g: Vector3 = _g(w.x, w.y)
	var ry := atan2(1.0, 1.0)                              # the wall faces north-east (to the valley)
	var n: Node3D = par.node(par.holder, g, ry)
	par.fels(par.part(n, par.boxm(20.0, 30.0, 2.0), Vector3(0, 15.0, -0.6), Color(0.86, 0.84, 0.78), "stone"))
	var img := _zeichen_bild(256)
	var tex := ImageTexture.create_from_image(img)
	_zeichen_mat = StandardMaterial3D.new()
	_zeichen_mat.albedo_texture = tex
	_zeichen_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_zeichen_mat.albedo_color = Color(0.25, 0.18, 0.12, 0.0)
	_zeichen_mat.emission_enabled = true
	_zeichen_mat.emission = Color(1.0, 0.55, 0.25)
	_zeichen_mat.emission_energy_multiplier = 0.0
	_zeichen_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED if lite else BaseMaterial3D.SHADING_MODE_PER_PIXEL
	var q := MeshInstance3D.new()
	var qm := QuadMesh.new()
	qm.size = Vector2(4.0, 4.0)
	q.mesh = qm
	q.material_override = _zeichen_mat
	q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.add_child(q)
	q.position = Vector3(0, 6.0, 0.42)
	var gl := Label3D.new()
	gl.text = "G"
	gl.font_size = 48
	gl.pixel_size = 0.004
	gl.modulate = Color(0.35, 0.3, 0.25)
	n.add_child(gl)
	gl.position = Vector3(2.8, 1.6, 0.42)


static func _zeichen_bild(sz: int) -> Image:
	"""the strange sign: a circle, three dots in a triangle in it, a line up from the circle ending in a point"""
	var img := Image.create(sz, sz, false, Image.FORMAT_RGBA8)
	img.fill(Color(0, 0, 0, 0))
	var c := Vector2(sz * 0.5, sz * 0.62)
	var r := sz * 0.26
	for y in range(sz):
		for x in range(sz):
			var p := Vector2(x, y)
			var d := p.distance_to(c)
			var on := absf(d - r) < sz * 0.018
			for k in range(3):
				var a := -PI * 0.5 + k * TAU / 3.0
				on = on or p.distance_to(c + Vector2(cos(a), -sin(a)) * r * 0.45) < sz * 0.035
			var top := c.y - r
			if y < top and y > sz * 0.06 and absf(x - c.x) < sz * 0.016 + maxf(0.0, (y - sz * 0.06) - sz * 0.12) * 0.0:
				on = true
			if y <= sz * 0.14 and y > sz * 0.04 and absf(x - c.x) < (y - sz * 0.04) * 0.45:
				on = true
			if on:
				img.set_pixel(x, y, Color(1, 1, 1, 1))
	return img


# ---- photo finds ----------------------------------------------------------------------------------------------------------
var _foto_nodes := {}


func _fotos_bauen() -> void:
	"""what one photographs (and leaves): crystals, fossils, his things; a viewpoint has no object. Each is an action
	«Fotografieren» (once)"""
	for f in daten.FOTOS:
		var id := str(f[0])
		var p: Vector3 = _g(float(f[1]), float(f[2]))
		var n: Node3D = par.node(par.holder, p, 0.0)
		match str(f[3]):
			"kristall":
				var col := {"rauchquarz": Color(0.45, 0.38, 0.32), "bergkristall": Color(0.85, 0.92, 1.0), "fluorit": Color(0.35, 0.85, 0.5)}.get(id, Color.WHITE)
				for i in range(5):
					var mi: MeshInstance3D = par.light_part(n, par.cylm(0.0, 0.05, 0.28, 6), Vector3(0.06 * (i - 2), 0.4 + 0.05 * (i % 2), 0.0),
							par.glow_mat(col, 0.5 if id != "bergkristall" else 0.2, 0.9))
					mi.rotation.z = 0.25 * (i - 2)
			"fossil":
				par.part(n, par.cylm(0.18, 0.2, 0.08, 14), Vector3(0, 0.05, 0), Color(0.72, 0.66, 0.55), "stone")
				par.part(n, par.cylm(0.1, 0.1, 0.09, 12), Vector3(0, 0.06, 0), Color(0.6, 0.55, 0.45), "stone")
		_foto_nodes[id] = n
		if str(f[6]) == "lampe":
			n.visible = false
			par.nur_lampe.append(n)
		var d := {"id": "foto_" + id, "art": "foto_fund", "prompt": "Fotografieren", "einmal": true, "bedingung": "foto:" + id, "foto": id}
		par.aktionen.append({"id": "foto_" + id, "art": "foto_fund", "p": Vector2(float(f[1]), float(f[2])), "r": float(f[7]), "d": d})


# ---- the animals ----------------------------------------------------------------------------------------------------------
func _tiere_bauen() -> void:
	for t in daten.TIERE:
		var id := str(t[0])
		if id == "steinbock":
			continue
		var p: Vector3 = _g(float(t[3]), float(t[4]))
		var look: Vector3 = p + Vector3(1, 0, 0.4)
		var n: Node3D = null
		match str(t[1]):
			"adler", "geier", "haeher", "amsel":
				var span: float = {"adler": 2.1, "geier": 2.8, "haeher": 0.55, "amsel": 0.3}[str(t[1])]
				var col: Color = {"adler": Color(0.3, 0.22, 0.14), "geier": Color(0.55, 0.42, 0.3), "haeher": Color(0.35, 0.25, 0.2), "amsel": Color(0.2, 0.15, 0.12)}[str(t[1])]
				n = par.bt._bird_node(span, col, 38.0)
				par.holder.add_child(n)
				n.position = p + Vector3(0, 30.0 if str(t[1]) in ["adler", "geier"] else 0.25, 0)
			"marmot":
				n = par.marmot(p, look)
			_:
				n = par.actor(str(t[1]), p, look, 1.0)
				if str(t[0]) == "luchs":
					par.place(n, p + Vector3(0, 7.5, 0), true)   # asleep on a sunny ledge high in the wall
					par.idle(n, "lie")
				elif str(t[6]) != "":
					par.idle(n, "graze" if str(t[1]) in ["chamois", "deer"] else "sit")
		if n == null:
			continue
		n.name = "k6_" + id
		tiere[id] = n
		_tier_info[id] = {"art": str(t[5]), "base": (n as Node3D).position, "szene": str(t[6]), "kind": str(t[1])}
		if str(t[5]) == "beobachten":
			n.visible = false                                  # the watching place shows them (deer, fox)


func _steinbock_sicher() -> Node3D:
	if steinbock != null and is_instance_valid(steinbock):
		return steinbock
	var p: Vector3 = _g(-1030.0, 440.0)
	steinbock = par.actor("ibex", p, p + Vector3(1, 0, 0), 1.0)
	steinbock.name = "k6_steinbock"
	var f: Array = daten.STEINBOCK["farbe"]
	par.bt._recolor(steinbock, Color(float(f[0]), float(f[1]), float(f[2])), 37.0)
	tiere["steinbock"] = steinbock
	_tier_info["steinbock"] = {"art": "steinbock", "base": p, "szene": "", "kind": "ibex"}
	return steinbock


func kugeln_welt() -> Array:
	return []


# =======================================================================================================================
# hooks from kit_abenteuer.gd
# =======================================================================================================================
func schritt_start(st: Dictionary) -> void:
	_riss_meldung = {}
	if str(st.get("bis", "")) == "aktion:skizze":
		_skizze_hilfe = false


func ziel():
	return null


func haltung_erlaubt() -> bool:
	return not tragen and not warten_an


func _szene() -> String:
	return str(daten.SZENEN[kit.szene_i]["id"]) if kit.szene_i >= 0 else ""


func _bedingung(a: Dictionary) -> bool:
	var b := str(a["d"].get("bedingung", ""))
	match b:
		"ir":
			return _szene() == "s02_risse"
		"riss":
			return kit.erledigt.has("riss_links")
		"seite1":
			return kit.funde.has("seite1")
		"tragen":
			return not tragen and not kit.erledigt.has("tragen")
		"steg":
			return tragen
		"arve5":
			return kit.erledigt.has("arve5")
		"skizze":
			return kit.funde.has("seite4") and not kit.erledigt.has("skizze")
		"seite5":
			return kit.funde.has("seite5")
		"warten":
			return _szene() == "s19_talende" and kit.schritt_i >= 2
	if b.begins_with("foto:"):
		var id := b.substr(5)
		var n = _foto_nodes.get(id, null)
		if n != null and not (n as Node3D).visible:
			return false                                     # the smoky quartz: only in the headlamp
		if id == "bergkristall" and absf(main.hour() - 12.6) > 1.6:
			return false                                     # only with the sun in the gorge
		return true
	return true


func tick(dt: float, ein: Dictionary) -> Dictionary:
	if not kit.running or kit.phase in ["pause", "laden"]:
		return ein
	_tasten()
	_ui_tick()
	if kit.phase == "spiel":
		ein = _sperren(ein)
		_steinmannli_tick()
		_tiere_tick(dt, ein)
		_schlucht_tick()
		_skizze_tick(dt)
		_beob_tick(dt)
		if hund_an:
			_hund_ein(ein)
	_steinbock_tick(dt)
	if tragen and kit.hund != null and kit.hund.hund != null:
		var fp: Vector3 = kit.figur.pos()
		var vorn: Vector3 = fp + kit.figur.vorne() * 0.32 + Vector3(0, 0.95, 0)
		kit.hund.modus = "warten"
		kit.hund.place(kit.hund.hund, kit.hund.VL(vorn), true)
		kit.hund.hund.rotation.y = kit.figur.a.rotation.y + PI * 0.5
	if waerme_an:
		_glut_t -= dt
		if _glut_t <= 0.0:
			_glut_t = 0.5
			_glut_setzen(true)
	return ein


func _process(dt: float) -> void:
	if not kit.running or main.env == null:
		return
	if _nebel_v != 0.0:
		_nebel_k = clampf(_nebel_k + _nebel_v * dt, 0.0, 1.0)
		if _nebel_k <= 0.0 or _nebel_k >= 1.0:
			_nebel_v = 0.0
			nebel_an = _nebel_k > 0.0
	if nebel_an or _nebel_k > 0.0:
		var d := lerpf(0.0035, 0.07, _nebel_k)
		main.env.fog_density = d * (0.3 if waerme_an else 1.0)
		if kit.bt != null and kit.bt.get("_fog_k") != null:
			kit.bt._fog_k = 0.0
	if kit.phase == "spiel" and kit.szene_i >= 0:
		_zeit_tick(dt)
	_zeichen_k = clampf(_zeichen_k + _zeichen_v * dt, 0.0, 1.0)
	if _zeichen_mat != null:
		_zeichen_mat.albedo_color.a = _zeichen_k * 0.92
		_zeichen_mat.emission_energy_multiplier = _zeichen_k * 0.6


func _zeit_tick(dt: float) -> void:
	"""a whole day: the hour runs on towards the hour of the scene (a minute of the game a few minutes of the day); waiting at
	the last cairn: fast - until the sun touches the Riedspitz"""
	var h: float = main.hour()
	if warten_an:
		h = minf(h + dt * 0.06, 19.7)
		main.set_hour(h)
		if h >= 19.65 and not kit.erledigt.has("sonne"):
			kit.aktion_fertig("sonne")
			warten_an = false
		return
	var z := float(daten.ZEITEN.get(_szene(), -1.0))
	if z < 0.0 or h >= z:
		return
	main.set_hour(minf(z, h + dt * 0.004))


func _tasten() -> void:
	"""H: the figure or Maggie (like «Frei erkunden»)"""
	var h: bool = Input.is_key_pressed(KEY_H) and not main.typing()
	if h and not _h_alt and kit.phase == "spiel":
		hund_schalten(not hund_an)
	_h_alt = h


func _ui_tick() -> void:
	var vs: Vector2 = _layer.get_viewport().get_visible_rect().size
	_waerme_lab.position = Vector2((vs.x - _waerme_lab.size.x) * 0.5, 64)
	var touch: bool = kit.hud != null and kit.hud.touch
	_pfote.visible = kit.phase == "spiel" and not kit.regie.film_an
	_pfote.position = Vector2(vs.x - 80.0, vs.y * (0.42 if touch else 0.5))
	_hund_lab.visible = hund_an and kit.phase == "spiel"
	if _hund_lab.visible:
		_hund_lab.text = T.t("Du bist Maggie · H / Pfote = zurück · Aktion = holen / festbeissen · Leertaste = springen · C = schnüffeln")
		_hund_lab.position = Vector2((vs.x - _hund_lab.size.x) * 0.5, vs.y - 52.0)
	if _karte_buch != null:
		_karte_buch.position = Vector2(maxf(8.0, vs.x - _karte_buch.size.x - maxf(16.0, vs.x * 0.03)), vs.y * 0.1)


# ---- the passage: Maggie first, crawling, the curtain ---------------------------------------------------------------------
func _sperren(ein: Dictionary) -> Dictionary:
	"""places the figure may not (yet) go: the passage before Maggie found the page, its low parts upright, the thick parts
	of the curtain (wet: back to the checkpoint)"""
	if kit.figur.zustand != "boden" or hund_an:
		_ok_pos = kit.figur.pos()
		return ein
	var p: Vector3 = kit.figur.pos()
	var v: Vector2 = par.tal_von(p)
	var stop := ""
	if v.x < -854.4 and v.x > -888.0 and absf(v.y - 493.0) < 3.0:
		if not kit.funde.has("seite1"):
			stop = "Maggie zuerst – sie passt besser durch."
		else:
			for kr in daten.KRIECHEN:
				if v.x <= float(kr[0]) + 0.3 and v.x >= float(kr[1]) - 0.3 and kit.halt.haltung != "kriechen":
					stop = "Zu niedrig. Kriechen! (C – zweimal; Handy: Ducken)"
	if v.x < -885.6 and v.x > -888.0 and not kit.erledigt.has("zwaengen"):
		stop = "Zu eng. Seitwärts durchzwängen (Aktion)."
	if stop != "":
		if not bool(_riss_meldung.get(stop, false)):
			_riss_meldung[stop] = true
			kit.sag(kit.tx(stop), "blinki")
		kit.figur.a.position.x = _ok_pos.x
		kit.figur.a.position.z = _ok_pos.z
		ein = ein.duplicate()
		ein["mv"] = Vector2.ZERO
		return ein
	_ok_pos = p
	return ein


func _schlucht_tick() -> void:
	"""the dark stones are slippery; the curtain is thin only at one place; the gorge counts every wet foot"""
	var sz := _szene()
	if not sz in ["s12_gumpe", "s13_steg", "s14_spalt", "s15_fall1", "s16_vorhang"]:
		_nass_alt = int(kit.figur.nass)
		return
	if int(kit.figur.nass) > _nass_alt:
		kit.merke("nass_schlucht")
	_nass_alt = int(kit.figur.nass)
	var id: String = par.ding_bei(kit.figur.pos())
	if id.begins_with("dunkel") and kit.figur.zustand == "boden":
		kit.ton("platsch")
		kit.merke("nass_schlucht")
		kit.sag(kit.tx("Grün und glatt! … zurück. Nur die hellen Steine."), "blinki")
		kit.figur.nass += 1
		_nass_alt = int(kit.figur.nass)
		kit.figur.zurueck()
		return
	var v: Vector2 = par.tal_von(kit.figur.pos())
	var f2: Vector2 = daten.ANKER["fall2"]
	if absf(v.y - f2.y) < 0.45 and v.x > -1236.5 and v.x < -1231.0 and kit.figur.zustand == "boden":
		if absf(v.x + 1235.0) > 0.55:
			kit.ton("platsch")
			kit.merke("nass_vorhang")
			kit.merke("nass_schlucht")
			kit.sag(kit.tx("Brrr! Da ist der Vorhang dick. Klatschnass – zurück."), "blinki")
			kit.figur.nass += 1
			_nass_alt = int(kit.figur.nass)
			kit.figur.zurueck()


func _steinmannli_tick() -> void:
	var v: Vector2 = par.tal_von(kit.figur.pos())
	for i in range(daten.STEINMANNLI.size()):
		if steinmannli.has(i):
			continue
		var s: Array = daten.STEINMANNLI[i]
		if v.distance_to(Vector2(float(s[0]), float(s[1]))) < 4.0:
			steinmannli[i] = true
			kit.hud.toast(T.t("Steinmannli %d / 12") % steinmannli.size(), 2.2)
			if steinmannli.size() == daten.STEINMANNLI.size():
				kit.merke("alle_steinmannli")


# ---- Maggie: the switch, steering, what she can do --------------------------------------------------------------------------
func hund_schalten(on: bool) -> void:
	"""the figure or Maggie; the general switch of the kit (when another part brings it) wins"""
	if kit.hund == null or tragen:
		return
	if kit.has_method("hund_steuern_allgemein"):
		kit.hund_steuern_allgemein(on)
		hund_an = on
		return
	if on == hund_an:
		return
	hund_an = on
	kit.steuer_maggie = on
	kit._maggie_auto = false
	if on:
		kit.hund.modus = "gesteuert"
		kit.regie.zu_maggie(true)
		kit.hud.toast(T.t("Du steuerst jetzt Maggie"), 2.5)
	else:
		kit.hund.modus = "folgen"
		kit.regie.zu_maggie(false)
		kit.hud.toast(T.t("Du steuerst wieder die Figur"), 2.0)
	kit._log("hund:" + str(on))


func figur_beim_hund(_dt: float) -> Dictionary:
	"""while one steers Maggie: the figure follows her (not into places only she can go)"""
	var ein := {"mv": Vector2.ZERO, "run": false, "sprung": false, "sprung_h": false, "aktion": false, "vor": 0.0, "quer": 0.0}
	if kit.hund == null or kit.figur.zustand != "boden":
		return ein
	var hp: Vector3 = kit.hund.welt()
	var fp: Vector3 = kit.figur.pos()
	var d := Vector2(hp.x - fp.x, hp.z - fp.z)
	var hv: Vector2 = par.tal_von(hp)
	var fv: Vector2 = par.tal_von(fp)
	if not maggie_frei(fv, hv):
		return ein                                         # she is beyond the gap / below the step: the figure waits
	if hv.x < -854.4 and hv.x > -888.0 and not kit.funde.has("seite1"):
		return ein
	if d.length() > 2.4:
		ein["mv"] = d.normalized() * clampf((d.length() - 1.8) / 1.2, 0.35, 1.0)
		ein["run"] = d.length() > 6.0
		ein["vor"] = 1.0
	return ein


func _kreuzt(a: Vector2, b: Vector2, p: Vector2, q: Vector2) -> bool:
	var r := b - a
	var s := q - p
	var den := r.cross(s)
	if absf(den) < 1e-6:
		return false
	var t := (p - a).cross(s) / den
	var u := (p - a).cross(r) / den
	return t >= 0.0 and t <= 1.0 and u >= 0.0 and u <= 1.0


func maggie_frei(a: Vector2, b: Vector2) -> bool:
	"""the gap (until the board lies), the high step (until the figure lifted her down)"""
	var S: Dictionary = daten.SPALT
	if not brett and _kreuzt(a, b, S["von"], S["bis"]):
		return false
	if not kit.erledigt.has("maggie_runter") and _kreuzt(a, b, Vector2(-1046.4, 412.0), Vector2(-1046.4, 426.0)):
		return false
	return true


func maggie_boden(von: Vector2, nach: Vector2, y_jetzt: float):
	"""steering Maggie: anywhere in the valley; up only small steps, never into the gap (she jumps it), on stones their top"""
	if par.boden.hoehe(nach.x, nach.y) == null and nach.x < -840.0:
		return false
	var S: Dictionary = daten.SPALT
	if not brett and _kreuzt(von, nach, S["von"], S["bis"]):
		return false
	var id: String = par.ding_bei(par.welt_abs(nach.x, nach.y, 0.0))
	var cur: float = y_jetzt if y_jetzt > -1.0e8 else par._H(von.x, von.y)
	if id != "" and par.dinge.has(id):
		var top := float(par.dinge[id]["top"])
		if top - cur > 0.6:
			return false
		return top
	var g: float = par._H(nach.x, nach.y)
	if g - cur > 0.6:
		return false
	if not kit.erledigt.has("maggie_runter") and _kreuzt(von, nach, Vector2(-1046.4, 412.0), Vector2(-1046.4, 426.0)):
		return false
	return null


func _hund_ein(ein: Dictionary) -> void:
	"""Maggie's own buttons while one steers her: Aktion = fetch / bite the rope, Space = jump (the gap), C = sniff"""
	var h = kit.hund
	if h == null or h.zustand_hund == "aktion" or h.modus == "getragen":
		return
	var hp: Vector3 = h.welt()
	var hv: Vector2 = par.tal_von(hp)
	var S: Dictionary = daten.SPALT
	if bool(ein.get("sprung", false)):
		var hier: Vector2 = S["hier"]
		if not brett and hv.distance_to(hier) < 2.6 and hv.y < 556.6:
			_maggie_springt(false)
			return
		h.bellen(hp, 1)
	if bool(kit._hw.get("haltung", false)):
		kit._hw.erase("haltung")
		h.idle(h.hund, "sniff", 1.6)
		var sp: Dictionary = par.aktion("spur")
		if not sp.is_empty() and hv.distance_to(sp["p"]) < 6.0 and not kit.erledigt.has("spur"):
			kit.aktion_fertig("spur")
	if bool(ein.get("aktion", false)):
		if not kit.funde.has("seite1") and hv.distance_to(Vector2(-863.0, 493.0)) < 1.6:
			_maggie_bringt("seite1")
		elif not kit.funde.has("seite3") and kit.erledigt.has("arve5") and hv.distance_to(Vector2(-1166.0, 486.4)) < 2.0:
			_maggie_bringt("seite3")
		elif not brett and hv.y > 557.0 and hv.distance_to(S["seil"]) < 2.4:
			_maggie_zieht(true)
		else:
			h.bellen(hp, 1)


func _maggie_bringt(id: String) -> void:
	"""steered Maggie at the tin: she digs it out, then the figure has it (the page counts)"""
	var h = kit.hund
	h._aktion([{"t": "idle", "k": "dig", "s": 1.4}, {"t": "bark", "n": 1}, {"t": "call", "fn": func(): kit.fund(id)}])
	kit.sag(kit.tx("Gefunden! Maggie hat die Dose."), "figur")


func _maggie_springt(dann_ziehen: bool) -> void:
	"""Maggie over the gap: a jump (an arc), then on the far side"""
	var h = kit.hund
	var S: Dictionary = daten.SPALT
	var hier: Vector2 = S["hier"]
	var dr: Vector2 = S["seil"]
	var a: Vector3 = h.ppos(h.hund)
	var b := Vector3(dr.x, par._H(dr.x, dr.y), dr.y)
	var von := Vector3(hier.x, par._H(hier.x, hier.y), hier.y)
	kit.merke("maggie_drueben")
	var schritte: Array = []
	if Vector2(a.x, a.z).distance_to(hier) > 0.6:
		schritte.append({"t": "walk", "p": Vector3(hier.x, 0, hier.y), "spd": 2.4})
	schritte.append({"t": "call", "fn": func(): _bogen(von, b, 0.9)})
	schritte.append({"t": "wait", "s": 1.0})
	if dann_ziehen:
		schritte.append_array(_zieh_schritte())
	h._aktion(schritte)
	kit.ton("sprung")


func _bogen(a: Vector3, b: Vector3, d: float) -> void:
	var h = kit.hund
	var tw := create_tween()
	tw.tween_method(func(f: float):
		if h == null or h.hund == null or not is_instance_valid(h.hund):
			return
		var p := a.lerp(b, f)
		p.y = lerpf(a.y, b.y, f) + sin(f * PI) * 0.9
		h.place(h.hund, p, true), 0.0, 1.0, d)
	tw.tween_callback(func():
		if h != null and h.hund != null and is_instance_valid(h.hund):
			h.place(h.hund, Vector3(b.x, 0, b.z)))


func _zieh_schritte() -> Array:
	var S: Dictionary = daten.SPALT
	var sp: Vector2 = S["seil"]
	return [{"t": "walk", "p": Vector3(sp.x, 0, sp.y), "spd": 1.8}, {"t": "face", "p": Vector3(sp.x, 0, sp.y + 2.0)},
		{"t": "idle", "k": "knurren", "s": 0.8}, {"t": "call", "fn": func():
			_brett_legen(false)
			kit.merke("festgebissen")},
		{"t": "idle", "k": "root", "s": 1.4}, {"t": "bark", "n": 2},
		{"t": "call", "fn": func(): kit.aktion_fertig("brett")}]


func _maggie_zieht(selbst: bool) -> void:
	"""Maggie bites the rope and pulls: the board slides over the gap"""
	kit.hund._aktion(_zieh_schritte())
	kit.sag(kit.tx("Festbeissen, Maggie – und ziehen!") if not selbst else kit.tx("Grrr – sie hat das Seil! Sie zieht!"), "figur")


# ---- photos -------------------------------------------------------------------------------------------------------------------
func foto() -> void:
	"""a photo with MoveEye: the animals of the album in the picture (and near enough) count"""
	var cam: Camera3D = main.view_cam
	var neu: Array = []
	for id in tiere:
		if album.has(id):
			continue
		var n = tiere[id]
		if n == null or not is_instance_valid(n) or not (n as Node3D).is_visible_in_tree():
			continue
		var p: Vector3 = (n as Node3D).global_position + Vector3(0, 0.4, 0)
		var weit := 140.0 if str(_tier_info[id]["kind"]) in ["adler", "geier", "wolf"] else 45.0
		if cam.global_position.distance_to(p) < weit and cam.is_position_in_frustum(p) and not cam.is_position_behind(p):
			album[id] = true
			neu.append(id)
	if neu.is_empty():
		kit.hud.toast(kit.tx("Foto im Rucksack (Tagebuch)"), 2.5)
		return
	var namen: Array = []
	for id in neu:
		namen.append(T.t(_tier_name(id)))
	kit.hud.toast(T.t("Tier-Album: %s (%d / 12)") % [", ".join(namen), album.size()], 3.5)
	kit.ton("fund")


func _tier_name(id: String) -> String:
	for t in daten.TIERE:
		if str(t[0]) == id:
			return str(t[2])
	return id


# ---- the animals: idle, flee from a running figure, the ibex ---------------------------------------------------------------
func _tiere_tick(dt: float, ein: Dictionary) -> void:
	var fp: Vector3 = kit.figur.pos()
	var renn: bool = bool(ein.get("run", false)) and Vector2(ein.get("mv", Vector2.ZERO)).length() > 0.3
	var zeit := kit.uhr
	for id in tiere:
		var n = tiere[id]
		if n == null or not is_instance_valid(n):
			continue
		var inf: Dictionary = _tier_info[id]
		match str(inf["art"]):
			"kreisen":
				var b: Vector3 = inf["base"]
				var a := zeit * 0.1 + float(hash(id) % 7)
				(n as Node3D).position = b + Vector3(cos(a) * 35.0, 4.0 * sin(zeit * 0.3), sin(a) * 35.0)
				(n as Node3D).rotation = Vector3(0, -a, 0.35)
			"huepfen":
				var b2: Vector3 = inf["base"]
				(n as Node3D).position = b2 + Vector3(0, absf(sin(zeit * 3.0 + float(hash(id) % 5))) * 0.15, 0)
		if id in ["adler", "steinadler", "bartgeier", "steinbock", "luchs"]:
			continue
		if renn and (n as Node3D).is_visible_in_tree() and fp.distance_to((n as Node3D).global_position) < 14.0 and not _flucht.has(id):
			_flucht[id] = 20.0                               # it runs off a little and comes back after 20 s
			(n as Node3D).visible = false
			kit.merke("aufgescheucht")
			kit.hud.toast(T.t("Zu schnell – das Tier ist weg. Es kommt wieder, wenn du leise bist."), 2.5)
	for id in _flucht.keys():
		_flucht[id] = float(_flucht[id]) - dt
		if float(_flucht[id]) <= 0.0:
			_flucht.erase(id)
			var n2 = tiere.get(id, null)
			if n2 != null and is_instance_valid(n2) and (str(_tier_info[id]["art"]) != "beobachten" or bool(_beob.get("fertig", false))):
				(n2 as Node3D).visible = true


func _steinbock_tick(dt: float) -> void:
	if _sb.is_empty() or steinbock == null or not is_instance_valid(steinbock):
		return
	_sb["t"] = float(_sb["t"]) + dt
	var f := clampf(float(_sb["t"]) / float(_sb["d"]), 0.0, 1.0)
	var a: Vector2 = _sb["von"]
	var b: Vector2 = _sb["nach"]
	var p := a.lerp(b, f)
	var y: float = par._H(p.x, p.y) + lerpf(0.0, float(_sb.get("steigen", 0.0)), f)
	par.place(steinbock, Vector3(p.x, y, p.y), true)
	steinbock.cur_speed = 1.4 if f < 1.0 else 0.0
	if b.distance_to(a) > 0.1:
		par.face(steinbock, Vector3(b.x - a.x, 0, b.y - a.y))
	if f >= 1.0:
		if bool(_sb.get("weg", false)):
			steinbock.visible = false
		_sb = {}


func _steinbock_setzen(e: Dictionary, sprung: bool) -> void:
	var sb := _steinbock_sicher()
	sb.visible = true
	var t: Array = e["tal"]
	var p := Vector2(float(t[0]), float(t[1]))
	sb.body_root.scale = Vector3.ONE * (0.7 if bool(e.get("jung", false)) else 1.0)
	par.idle(sb, "lie" if bool(e.get("liegt", false)) else "look")
	if e.has("nach_tal") and not sprung:
		var nt: Array = e["nach_tal"]
		_sb = {"von": p, "nach": Vector2(float(nt[0]), float(nt[1])), "t": 0.0, "d": maxf(2.0, p.distance_to(Vector2(float(nt[0]), float(nt[1]))) / 1.6),
			"steigen": float(e.get("steigen", 0.0))}
		par.idle(sb, "")
		return
	var ziel := p
	if e.has("nach_tal"):
		ziel = Vector2(float(e["nach_tal"][0]), float(e["nach_tal"][1]))
	par.place(sb, Vector3(ziel.x, par._H(ziel.x, ziel.y) + (float(e.get("steigen", 0.0)) if e.has("nach_tal") else 0.0), ziel.y), true)
	if e.has("blick_tal"):
		var bl: Array = e["blick_tal"]
		par.face(sb, Vector3(float(bl[0]) - ziel.x, 0, float(bl[1]) - ziel.y))


# ---- the sketch over the landscape (puzzle 5) ------------------------------------------------------------------------------
const SKIZZE_BLICK := Vector2(-1395.0, 829.0)              # the thin waterfall of the valley head (between two peaks)


func _skizze_zeigen(on: bool) -> void:
	skizze_an = on
	if on and _skizze == null:
		_skizze = Control.new()
		_skizze.set_anchors_preset(Control.PRESET_FULL_RECT)
		_skizze.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_skizze.draw.connect(_skizze_draw)
		_root.add_child(_skizze)
	if _skizze != null:
		_skizze.visible = on
	_skizze_gut = 0.0
	kit.figur.geh_zu("boden")


func _skizze_draw() -> void:
	var s: Vector2 = _skizze.size
	var col := Color(0.25, 0.2, 0.12, 0.55).lerp(Color(0.3, 0.75, 0.35, 0.8), clampf(_skizze_gut, 0.0, 1.0))
	var pts := PackedVector2Array()
	for p in [[0.0, 0.48], [0.18, 0.4], [0.3, 0.3], [0.4, 0.36], [0.47, 0.22], [0.5, 0.3], [0.53, 0.21], [0.62, 0.34], [0.75, 0.28], [0.88, 0.38], [1.0, 0.45]]:
		pts.append(Vector2(float(p[0]) * s.x, float(p[1]) * s.y))
	_skizze.draw_polyline(pts, col, 4.0, true)
	_skizze.draw_line(Vector2(0.5 * s.x, 0.29 * s.y), Vector2(0.5 * s.x, 0.62 * s.y), col, 2.0, true)   # the thin waterfall
	_skizze.draw_arc(Vector2(0.14 * s.x, 0.82 * s.y), s.y * 0.15, PI, TAU, 24, col, 4.0, true)           # the big block, front left
	_skizze.draw_line(Vector2(0.14 * s.x - s.y * 0.15, 0.82 * s.y), Vector2(0.14 * s.x + s.y * 0.15, 0.82 * s.y), col, 3.0)
	_skizze.draw_string(ThemeDB.fallback_font, Vector2(s.x * 0.04, s.y * 0.1), T.t("Skizze · Seite 4") + ("  ✓ " + T.t("passt!") if _skizze_gut >= 1.0 else ""),
			HORIZONTAL_ALIGNMENT_LEFT, -1, 22, col)


func _skizze_tick(dt: float) -> void:
	if str(kit.schritt.get("bis", "")) != "aktion:skizze":
		if skizze_an:
			_skizze_zeigen(false)
		return
	var t0 := float(kit.schritt.get("_t0", kit.uhr))
	if not _skizze_hilfe and (kit.uhr - t0 > 60.0 or kit.kinder) and kit.hund != null:
		_skizze_hilfe = true                                # Maggie smells the old smoke at the fire ring
		kit.hund.riechen(par.welt(float(daten.ANKER["skizzen_platz"].x), float(daten.ANKER["skizzen_platz"].y)), 40.0)
	if not skizze_an:
		return
	var cam: Camera3D = main.view_cam
	var fw: Vector3 = par.bt.tal.global_transform.basis.inverse() * (-cam.global_transform.basis.z)
	var me: Vector2 = par.tal_von(kit.figur.pos())
	var to: Vector2 = SKIZZE_BLICK - me
	var diff := absf(wrapf(atan2(to.x, -to.y) - atan2(fw.x, -fw.z), -PI, PI))
	var nah: bool = me.distance_to(daten.ANKER["skizzen_platz"]) < 2.5
	var ziel := 1.0 if nah and diff < deg_to_rad(9.0) else (0.4 if diff < deg_to_rad(9.0) else 0.0)
	_skizze_gut = move_toward(_skizze_gut, ziel, dt * 1.5)
	_skizze.queue_redraw()
	if _skizze_gut >= 1.0:
		_skizze_zeigen(false)
		kit.ton("fund")
		var s5 = par.dinge.get("seite5", {}).get("node", null)
		if s5 != null:
			(s5 as Node3D).visible = true
		kit.aktion_fertig("skizze")


# ---- the watching place in the forest ----------------------------------------------------------------------------------------
func _beob_tick(dt: float) -> void:
	if _beob.is_empty() or bool(_beob.get("fertig", false)):
		return
	var still: bool = float(kit.figur.a.cur_speed) < 0.15 and kit.halt.haltung in ["geduckt", "sitzen", "kriechen", "liegen"]
	if not still:
		if float(_beob["t"]) > 1.0:
			kit.hud.toast(T.t("Ducken und still sein …"), 1.5)
		_beob["t"] = 0.0
		return
	_beob["t"] = float(_beob["t"]) + dt
	if float(_beob["t"]) >= 20.0:
		_beob["fertig"] = true
		for id in ["rothirsch", "fuchs"]:
			if tiere.has(id):
				(tiere[id] as Node3D).visible = true
		kit.sag(kit.tx("Da – eine Hirschkuh mit Kalb. Und ein Fuchs, der Mäuse springt. Foto!"), "blinki")


# =======================================================================================================================
# actions
# =======================================================================================================================
func aktion(art: String, ak: Dictionary) -> void:
	var id := str(ak.get("id", ""))
	var d: Dictionary = ak.get("d", {})
	match art:
		"waerme":
			_nicht_erledigt(id)
			waerme_schalten(not waerme_an)
		"riss":
			match id:
				"riss_links":
					kit.sag(kit.tx("Kalte Luft. Und darüber – sein Zeichen."), "figur")
				"riss_mitte":
					_nicht_erledigt(id)
					kit.sag(kit.tx("Eine Sackgasse. Nach einem Meter ist Schluss."), "figur")
				_:
					_nicht_erledigt(id)
					kit.sag(kit.tx("Viel zu eng. Maggie schnuppert – und kommt mit einem Spinnennetz auf der Nase zurück."), "figur")
					if kit.hund != null:
						kit.hund.bellen(kit.hund.welt(), 1)
		"zwaengen":
			var z: Vector3 = par.welt(-889.0, 493.6)
			kit.figur.a.aktion("heben", 0.8)
			kit.hud.blende(0.7)
			get_tree().create_timer(0.35).timeout.connect(func():
				if kit.running and kit.figur != null:
					kit.figur.setzen(z)
					_ok_pos = z)
		"steinmann":
			if id == "sm_a":
				kit.sag(kit.tx("Drei Steine und oben ein Zeiger. Das ist seins."), "figur")
			else:
				_nicht_erledigt(id)
				kit.sag(kit.tx("Rund und unordentlich. Einfach Schutt."), "figur")
		"maggie_reichen":
			if kit.hund == null:
				return
			var na: Array = d["nach"]
			kit.hund.heben(kit.figur.pos() + kit.figur.vorne() * 0.6, Vector3(float(na[0]), par._H(float(na[0]), float(na[1])), float(na[1])))
			kit.sag(kit.tx("Hopp – runter mit dir."), "figur")
			get_tree().create_timer(2.2).timeout.connect(func():
				if kit.running and kit.hund != null and kit.hund.modus == "oben":
					kit.hund.modus = "folgen")
		"spur":
			if kit.hund != null:
				var nx: Array = d["nach"]
				kit.hund.riechen(par.welt(float(nx[0]), float(nx[1])), 20.0)
			kit.sag(kit.tx("Maggie, such die Spur!"), "figur")
		"umarmen":
			var a: Array = ARVEN.get(id, [0, 0, 2.0])
			kit.figur.a.aktion("heben", 1.6)
			var n := float(a[2])
			kit.hud.toast(T.t("%s Armlängen") % (str(int(n)) if n == floorf(n) else str(n).replace(".", ",")), 3.0)
			if id != "arve5":
				_nicht_erledigt(id)
				kit.merke("umarmt_" + id)
			else:
				if _arve_zeichen != null:
					var mo = _arve_zeichen.get_node_or_null("moos")
					if mo != null:
						mo.visible = false
		"beobachten":
			_beob = {"t": 0.0}
			kit.sag(kit.tx("Ducken, Maggie bei Fuss, und ganz still sein. Zwanzig Sekunden."), "blinki")
		"tragen":
			tragen = true
			if hund_an:
				hund_schalten(false)
			kit.sag(kit.tx("Komm, Maggie. Ich trag dich."), "figur")
		"seil_beissen":
			if kit.hund == null:
				_brett_legen(true)
				kit.aktion_fertig("brett")
				return
			_maggie_springt(true)
			kit.sag(kit.tx("Maggie – hol das Seil!"), "figur")
		"rufen":
			_nicht_erledigt(id)
			kit.sag(kit.tx("Hallo! … hallo … hallo …"), "figur")
			if kit.hund != null:
				get_tree().create_timer(1.6).timeout.connect(func():
					if kit.running and kit.hund != null:
						kit.hund.bellen(kit.hund.welt(), 3))
		"skizze":
			_nicht_erledigt(id)
			_skizze_zeigen(not skizze_an)
			if skizze_an:
				kit.hud.toast(T.t("Dreh dich, bis die Skizze passt – und such den Platz"), 3.0)
		"bank":
			kit.halt.main = main
			kit.halt.actor = kit.figur.a
			kit.halt.figur = kit.figur
			Haltung.setzen(kit.halt, "sitzen")
			if kit.hund != null:
				kit.hund.idle(kit.hund.hund, "lie", 6.0)
			kit.sag(kit.tx("Einfach sitzen. Und schauen."), "figur")
			kit.hud.blende(2.0)
			get_tree().create_timer(1.0).timeout.connect(func():
				if kit.running:
					main.set_hour(18.0))
		"warten":
			_nicht_erledigt(id)
			warten_an = not warten_an
			kit.sag(kit.tx("Warten. Die Sonne wandert zum Riedspitz.") if warten_an else kit.tx("Noch nicht."), "blinki")
		"wand":
			_nicht_erledigt(id)
			if kit.ir_an:
				kit.sag(kit.tx("Mein Infrarot ist ratlos. Das ist neu."), "blinki")
			else:
				kit.sag(kit.tx("Nur Fels. Schöner Fels. Aber nur Fels."), "blinki")
		"foto_fund":
			var fid := str(d.get("foto", ""))
			fotos_fund[fid] = true
			kit.foto()
			for f in daten.FOTOS:
				if str(f[0]) == fid:
					kit.hud.toast(T.t("Foto: %s") % T.t(str(f[4])), 3.0)
					kit.sag(kit.tx(str(f[5])), "blinki")


func _nicht_erledigt(id: String) -> void:
	"""an action that may be pressed again (a switch, a wrong answer)"""
	kit.erledigt.erase(id)
	par.erledigt.erase(id)


func waerme_schalten(on: bool) -> void:
	"""MoveEye's thermal picture (the shaders of Kapitel 4): cold air black, warm bodies orange, through the fog"""
	waerme_an = on
	if _schirm == null:
		var sm := ShaderMaterial.new()
		var sh := Shader.new()
		sh.code = K4.WAERME_SCHIRM
		sm.shader = sh
		_schirm = ColorRect.new()
		_schirm.material = sm
		_schirm.set_anchors_preset(Control.PRESET_FULL_RECT)
		_schirm.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var lay := CanvasLayer.new()
		lay.layer = 1
		add_child(lay)
		lay.add_child(_schirm)
		_glut_mat = ShaderMaterial.new()
		var gs := Shader.new()
		gs.code = K4.WAERME_GLUT
		_glut_mat.shader = gs
	_schirm.visible = on
	for n in _nur_waerme:
		if is_instance_valid(n):
			(n as Node3D).visible = on
	_glut_setzen(on)
	_waerme_lab.visible = on
	if on:
		kit.erledigt["waerme"] = true
		par.erledigt["waerme"] = true
		kit.hud.toast(T.t("Wärmebild an – Aktion schaltet zurück"), 2.5)


func _glut_setzen(on: bool) -> void:
	var koerper: Array = []
	if kit.figur != null and kit.figur.ok():
		koerper.append(kit.figur.a)
	if kit.hund != null and kit.hund.hund != null and is_instance_valid(kit.hund.hund):
		koerper.append(kit.hund.hund)
	for id in tiere:
		if tiere[id] != null and is_instance_valid(tiere[id]):
			koerper.append(tiere[id])
	for n in koerper:
		for mi in (n as Node).find_children("*", "MeshInstance3D", true, false):
			if (mi as MeshInstance3D).layers & 1:
				(mi as MeshInstance3D).material_overlay = _glut_mat if on else null


# =======================================================================================================================
# film keys
# =======================================================================================================================
func film(e: Dictionary, sprung: bool) -> void:
	match str(e.get("k", "")):
		"nebel6":
			var an := bool(e.get("an", true))
			var s := float(e.get("s", 0.0))
			if sprung or s <= 0.0:
				_nebel_k = 1.0 if an else 0.0
				_nebel_v = 0.0
				nebel_an = an
				main.weather = "fog" if an else "clear"
				if not an and main.env != null:
					main.env.fog_density = 0.0035
			else:
				_nebel_v = (1.0 if an else -1.0) / s
				nebel_an = true
				if not an:
					main.weather = "clear"
		"waerme6":
			waerme_schalten(bool(e.get("an", false)))
		"lampe6":
			if kit.lampe_an != bool(e.get("an", false)):
				kit.lampe_schalten(bool(e.get("an", false)))
		"person_k6":
			var d: Dictionary = (daten.LIA as Dictionary).duplicate(true)
			d["s"] = e["s"]
			d["q"] = e["q"]
			d["blick"] = e.get("blick", [float(e["s"]) - 1.0, float(e["q"])])
			kit._person(str(e["id"]), d)
		"tagebuch":
			_tagebuch_zeigen(str(e["id"]))
		"tagebuch_weg":
			_tagebuch_zeigen("")
		"hufspuren":
			if not sprung:
				for i in range(6):
					var p: Vector3 = _g(-893.0 - i * 0.55, 493.4 - i * 0.15, 0.02)
					var mi: MeshInstance3D = par.part(par.holder, par.cylm(0.05, 0.05, 0.01, 8), p + Vector3(0, 0, 0.12 * (i % 2)), Color(0.15, 0.13, 0.12), "stone")
					mi.scale = Vector3(1.0, 1.0, 1.4)
		"steinbock":
			_steinbock_setzen(e, sprung)
			if e.has("tal") and _szene() == "s07_kanzel":
				album["steinbock"] = true                    # Blinki takes the photo
		"steinbock_weg":
			if steinbock != null and is_instance_valid(steinbock):
				var nt: Array = e["nach_tal"]
				var von: Vector2 = par.tal_von(steinbock.global_position)
				if sprung:
					steinbock.visible = false
					_sb = {}
				else:
					_sb = {"von": von, "nach": Vector2(float(nt[0]), float(nt[1])), "t": 0.0, "d": 3.0, "weg": true}
		"bartgeier":
			if tiere.has("bartgeier") and not sprung:
				_tier_info["bartgeier"]["base"] = _g(-1040.0, 420.0, 6.0)
		"absetzen":
			if tragen:
				tragen = false
				if kit.hund != null:
					kit.hund.setzen_welt(kit.figur.pos() + kit.figur.vorne().cross(Vector3.UP) * 0.8)
		"warten_aus":
			warten_an = false
		"zeichen":
			if sprung or lite:
				_zeichen_k = 1.0 if sprung else _zeichen_k
				_zeichen_v = 1.0 / maxf(0.5, float(e.get("s", 6.0)))
			else:
				_zeichen_v = 1.0 / maxf(0.5, float(e.get("s", 6.0)))
		"tal_frei":
			tal_freischalten()


func tal_freischalten() -> void:
	"""the end: the valley stays secret - in «Frei erkunden» only through the chamber (never on the map, no fast travel)"""
	SS.set_setting("k6_tal_frei", true)
	kit.abzeichen_geben("talhueter")
	if not kit.merker.has("aufgescheucht"):
		kit.abzeichen_geben("leise_pfoten")
	if steinmannli.size() >= daten.STEINMANNLI.size():
		kit.abzeichen_geben("steinmannli_leser")


func _tagebuch_zeigen(id: String) -> void:
	if _karte_buch != null and is_instance_valid(_karte_buch):
		_karte_buch.queue_free()
	_karte_buch = null
	if id == "" or not daten.TAGEBUCH.has(id):
		return
	var tb: Array = daten.TAGEBUCH[id]
	_karte_buch = PanelContainer.new()
	_karte_buch.name = "k6_tagebuch"
	_karte_buch.add_theme_stylebox_override("panel", UI.box(Color(0.9, 0.85, 0.7, 0.96), Color(0.45, 0.3, 0.18, 0.9), 8, 20, 2))
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 8)
	_karte_buch.add_child(v)
	var vs: Vector2 = _layer.get_viewport().get_visible_rect().size
	var breit := minf(460.0, vs.x * 0.86)
	for i in range(tb.size()):
		var l := Label.new()
		l.text = kit.tx(str(tb[i]))
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.custom_minimum_size = Vector2(breit, 0)
		l.add_theme_font_size_override("font_size", 21 if i == 0 else (16 if vs.x > 600.0 else 14))
		l.add_theme_color_override("font_color", Color(0.25, 0.16, 0.1) if i < 2 else Color(0.35, 0.24, 0.14))
		v.add_child(l)
	_root.add_child(_karte_buch)
	_karte_buch.reset_size()


# =======================================================================================================================
# remote control, state, cleaning up
# =======================================================================================================================
func control(d: Dictionary) -> Dictionary:
	match str(d.get("was", "info")):
		"waerme":
			waerme_schalten(bool(d.get("an", true)))
		"hund":
			hund_schalten(bool(d.get("an", true)))
		"hund_aktion":                                      # tests: Maggie's own button (aktion | sprung | schnueffeln)
			var w := str(d.get("art", "aktion"))
			if w == "schnueffeln":
				kit._hw["haltung"] = true
				_hund_ein({})
			else:
				_hund_ein({w: true})
		"zeit":
			main.set_hour(float(d.get("h", 12.0)))
		"warten":
			warten_an = bool(d.get("an", true))
		"tal_frei":
			tal_freischalten()
	return {"ok": true, "info": info()}


func info() -> Dictionary:
	return {"nebel": nebel_an, "nebel_k": snappedf(_nebel_k, 0.01), "waerme": waerme_an, "hund": hund_an, "tragen": tragen,
		"brett": brett, "warten": warten_an, "album": album.keys(), "fotos": fotos_fund.keys(), "steinmannli": steinmannli.size(),
		"skizze": skizze_an, "skizze_gut": snappedf(_skizze_gut, 0.01), "zeichen": snappedf(_zeichen_k, 0.01), "stunde": snappedf(main.hour(), 0.01),
		"boden": par.boden.info() if par.boden != null else {}, "tagebuch": _karte_buch != null,
		"steinbock": steinbock != null and is_instance_valid(steinbock) and steinbock.visible}


func aufraeumen() -> void:
	waerme_schalten(false)
	if hund_an and kit.has_method("hund_steuern_allgemein"):
		kit.hund_steuern_allgemein(false)
	hund_an = false
	if _layer != null and is_instance_valid(_layer):
		_layer.queue_free()
	if par != null:
		par._bedingung = Callable()
