extends Node
## «Die Karte des Grossvaters», Kapitel 6 «Das versteckte Tal»: die neuen Teile (gleiche Schnittstelle wie kit_k3.gd /
## kit_k4.gd; kit_abenteuer.gd lädt je Kapitel kit_k<n>.gd):
##   * das Tal: Boden aus k6_boden.gd (H6W-Gelände oder Platzhalter), die Kammer mit drei Rissen, der Gang (niedrig:
##     kriechen), Steinmannli des {bezug}s (drei Steine und ein Zeiger), Arven, Gumpen, Steg, Spalt mit Brett, Rastplatz,
##     die helle Kalkwand mit dem fremden Zeichen (erscheint nur im Streiflicht der untergehenden Sonne)
##   * ein klarer Tag ohne Nebel (Besitzer 02.12.2026; der Filmschlüssel «nebel6» bleibt, die Welt lässt den Nebel aus); die Tageszeit läuft vom Morgen bis zur Dämmerung (ZEITEN je Szene)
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
const G = preload("res://scripts/kit_k6_gelaende.gd")   # H6W: anchors, the gorge axis, the way

var kit
var par
var main
var daten
var _layer: CanvasLayer
var _root: Control
var lite := false

var welt = null                        # kit_k6_welt.gd (H6W), built by k6_boden.gd
var kammer = null                      # kit_kammer.gd (H5)
const KAMMER := "res://scripts/kit_kammer.gd"
var nebel_an := false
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
var _pfote_lab: Label = null            # the line under «Wechseln»: what it does (and the key)
var _hund_lab: Label

var hund_an := false                   # the player steers Maggie (the K6 switch; the kit's general one wins when there)
var _h_alt := false
var tragen := false                    # Maggie in the arms (the footbridge)
var brett := false                     # the board lies across the gap
var warten_an := false
var album := {}                        # album id -> true (photographed)
var fotos_fund := {}                   # photo finds -> true
var steinmannli := {}                  # index -> true (seen)
var _sm_nodes: Array = []
var _zeichen_mat: StandardMaterial3D = null
var _zeichen_k := 0.0
var _zeichen_v := 0.0
var _ok_pos := Vector3.ZERO            # the last allowed position of the figure (the passage, the curtain)
var _beob := {}                        # the watching place: {t}
var _nass_alt := 0
var _skizze_hilfe := false
var _uhr_ziel := -1.0
var _sitzt_t := -1.0
var _riss_meldung := {}                # text -> kit.uhr when it was said last
const SPERRE_WIEDER_S := 6.0
var _luft_vorher := false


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
	welt = par.boden.welt if par.boden != null else null
	if welt != null:
		welt.nebel_auto = false                          # no fog in the valley (02.12.2026; kit_k6_welt.NEBEL_IM_TAL)
		welt.nebel_setzen(0.0, 0.1)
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
	_hund_lab.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART   # (the phone: two lines instead of cut off)
	_hund_lab.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_hund_lab.visible = false
	_pfote = Button.new()
	_pfote.name = "k6_pfote"
	_pfote.text = T.t("Wechseln")                          # (30.11.: «🐾» had no glyph in the game font - an empty button)
	# 30.11.: the tooltip «Figur / Maggie wechseln (H)» lay over the button at the right edge (Windows, 1920) - the same text now
	# stands as a line under the button (_pfote_lab, _ui_tick), no tooltip
	_pfote.focus_mode = Control.FOCUS_NONE
	_pfote.custom_minimum_size = Vector2(64, 64)
	_pfote.add_theme_font_size_override("font_size", 17)
	_pfote.pressed.connect(func(): hund_schalten(not hund_an))
	_root.add_child(_pfote)
	_pfote_lab = _label(14, Color(1.0, 0.95, 0.85))
	_pfote_lab.name = "k6_pfote_lab"
	_pfote_lab.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_pfote_lab.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_pfote_lab.visible = false
	par._bedingung = func(a): return _bedingung(a)
	if ResourceLoader.exists(KAMMER):
		kammer = load(KAMMER).new()                     # the chamber of Kapitel 5 (H5) - in K6 without the end of the passage,
		kammer.bauen(par, main, {"gang_ende": false, "sperre": false, "mauer": false})   # the bar and the wall
		if kammer.has_method("gang_licht"):
			kammer.gang_licht(true)
	elif par.boden == null or par.boden.echt == null:
		_kammer_bauen()
	_risse_bauen()
	_steinmannli_bauen()
	_wald_bauen()
	_felsband_bauen()
	_schlucht_bauen()
	_wiese_bauen()
	_talende_bauen()
	_fotos_bauen()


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


func _gs(sv: float, qv: float) -> Vector2:
	"""[s, q] of the gorge (kit_k6_gelaende.SCHLUCHT) -> valley x, z"""
	return G.schlucht_tal(sv, qv)


func _sq(v: Vector2) -> Vector2:
	return G.schlucht_sq(v)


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
	"""the west wall of the chamber: the passage (H5) and two more dark cracks beside it; the cold air of the passage (thermal
	only), the sign above it (IR only), a cobweb in the narrow one"""
	var dunkel := Color(0.04, 0.04, 0.05)
	for r in [[491.4, 1.3, 0.4], [488.1, 1.2, 0.16]]:
		var g: Vector3 = _g(-856.0, float(r[0]))         # (in the face of the west wall of the chamber)
		var mi := _box(Vector3(g.x, 745.0 + float(r[1]) * 0.5, g.z), Vector3(0.12, float(r[1]), float(r[2])), dunkel)
		mi.material_override = par.m.mat(dunkel)
	var kalt := MeshInstance3D.new()                       # the cold air out of the passage: black in the thermal picture
	kalt.mesh = par.boxm(1.8, 0.9, 0.6)
	var km := StandardMaterial3D.new()
	km.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	km.albedo_color = Color(0, 0, 0)
	kalt.material_override = km
	par.holder.add_child(kalt)
	kalt.position = Vector3(-855.0, 745.7, 489.7)
	kalt.visible = false
	_nur_waerme.append(kalt)
	var zn: Node3D = par.node(par.holder, Vector3(-855.96, 745.0 + 1.75, 489.7), 0.0)   # the sign of Kapitel 2, IR only
	var ir_col: Material = par.glow_mat(Color(0.95, 0.95, 1.0), 1.4)
	for dz in [-0.08, 0.08]:
		par.light_part(zn, par.boxm(0.02, 0.32, 0.025), Vector3(0, 0, dz), ir_col)
	var kr1: MeshInstance3D = par.light_part(zn, par.boxm(0.02, 0.22, 0.025), Vector3(0, -0.3, 0), ir_col)
	kr1.rotation.x = 0.785
	var kr2: MeshInstance3D = par.light_part(zn, par.boxm(0.02, 0.22, 0.025), Vector3(0, -0.3, 0), ir_col)
	kr2.rotation.x = -0.785
	zn.visible = false
	par._nur_ir.append(zn)
	var netz := MeshInstance3D.new()                       # the cobweb of the narrow one
	netz.mesh = par.boxm(0.02, 0.5, 0.3)
	var nm := StandardMaterial3D.new()
	nm.albedo_color = Color(0.9, 0.9, 0.9, 0.35)
	nm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	netz.material_override = nm
	par.holder.add_child(netz)
	netz.position = Vector3(-855.75, 745.6, 488.1)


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
	for sm in daten.STEINMANNLI:
		_sm_nodes.append(_steinmann(_g(float(sm[0]), float(sm[1])), Vector2(float(sm[2]), float(sm[3])), true))
	_steinmann(_g(-959.0, 463.0), Vector2(-959.0, 470.0), false)   # the two heaps of rubble at the fork
	_steinmann(_g(-965.5, 463.0), Vector2(-965.5, 470.0), false)


const ARVEN := {"arve1": [-1134.0, 414.0, 2.0], "arve2": [-1155.5, 425.0, 2.5], "arve3": [-1166.0, 440.0, 3.0], "arve4": [-1173.0, 457.0, 3.5],
		"arve5": [-1174.0, 470.0, 4.0]}                  # the anchors arve_1 … arve_5 of kit_k6_gelaende.gd (arm spans)
var _arve_zeichen: Node3D = null


func _wald_bauen() -> void:
	"""the stone pines are the world's (kit_k6_welt.gd «riesenarve»): here only his sign in the thickest, under the moss"""
	var a5: Array = ARVEN["arve5"]
	var g5: Vector3 = _g(float(a5[0]), float(a5[1]))
	var r5 := float(a5[2]) * 1.6 / TAU
	var zu: Vector3 = _g(-1172.6, 471.2) - g5
	_arve_zeichen = par.node(par.holder, g5 + Vector3(0, 1.7, 0), atan2(zu.x, zu.z))   # on the side of the root hole, eye height
	for dz in [-0.07, 0.07]:
		par.part(_arve_zeichen, par.boxm(0.03, 0.3, 0.03), Vector3(dz, 0, r5 + 0.03), Color(0.2, 0.14, 0.08), "tree")
	var moos: MeshInstance3D = par.part(_arve_zeichen, par.sphm(0.32, 0.2, 8), Vector3(0, 0, r5 + 0.05), Color(0.3, 0.42, 0.18), "tree")
	moos.name = "moos"


func _felsband_bauen() -> void:
	"""the broken band: a gap of 0.9 m across it (dark), jump it; the chamois band along the wall beside it"""
	var B: Dictionary = daten.BRUCH
	var c: Vector2 = B["c"]
	var d: Vector2 = B["richtung"]
	var n: Node3D = par.node(par.holder, _g(c.x, c.y, 0.02), atan2(d.x, d.y))
	var mi: MeshInstance3D = par.part(n, par.boxm(float(B["breite"]) * 2.0, 0.06, float(B["halb"]) * 2.0), Vector3.ZERO, Color(0.02, 0.02, 0.03), "stone")
	mi.material_override = par.m.mat(Color(0.02, 0.02, 0.03))
	for k in range(5):                                      # loose stones at the broken edges
		par.fels(par.part(n, par.sphm(0.14, 0.1, 6), Vector3(-1.2 + k * 0.6, 0.06, (0.55 if k % 2 == 0 else -0.55)), Color(0.5, 0.47, 0.42), "stone"))


func _im_bruch(v: Vector2) -> bool:
	var B: Dictionary = daten.BRUCH
	var o: Vector2 = v - (B["c"] as Vector2)
	var d: Vector2 = B["richtung"]
	return absf(o.dot(d)) < float(B["halb"]) and absf(o.dot(Vector2(-d.y, d.x))) < float(B["breite"])


var _wasser_mi: Array = []


func _wasser(s0: float, s1: float, tief: float) -> void:
	"""a pool across the gorge floor from s0 to s1 (a water plane, turned with the gorge)"""
	var c := _gs((s0 + s1) * 0.5, 0.0)
	var y: float = par._H(c.x, c.y) - tief * 0.25
	var mi := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(9.0, s1 - s0)
	mi.mesh = pm
	var wm := StandardMaterial3D.new()
	wm.albedo_color = Color(0.1, 0.45, 0.48, 0.78)
	wm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	wm.roughness = 0.1
	wm.metallic_specular = 0.8
	mi.material_override = wm
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	par.holder.add_child(mi)
	var ax: Vector2 = (G.SCHLUCHT["achse"] as Vector2).normalized()
	mi.position = Vector3(c.x, y + tief * 0.25 + 0.04, c.y)
	mi.rotation.y = atan2(ax.x, ax.y)
	_wasser_mi.append(mi)


var _brett_n: Node3D = null
var _seil_n: MeshInstance3D = null


func _schlucht_bauen() -> void:
	"""the gorge of the world: here its course - the gap at the mouth with the board beyond (and its rope), the pool with the
	plank along the right wall, the pool with the light and the dark stones, the cool strip in the curtain (thermal only), the
	ladder of branches"""
	var S: Dictionary = daten.GORGE
	_wasser(float(S["gumpe1"][0]), float(S["gumpe1"][1]), 0.5)
	_wasser(float(S["gumpe2"][0]), float(S["gumpe2"][1]), 0.5)
	var ax: Vector2 = (G.SCHLUCHT["achse"] as Vector2).normalized()
	var ry := atan2(ax.x, ax.y)
	var sp: Array = S["spalt"]                              # the gap: dark across the floor
	var cs := _gs((float(sp[0]) + float(sp[1])) * 0.5, 0.0)
	var gn: Node3D = par.node(par.holder, _g(cs.x, cs.y, 0.03), ry)
	var gm: MeshInstance3D = par.part(gn, par.boxm(12.0, 0.06, float(sp[1]) - float(sp[0])), Vector3.ZERO, Color(0.02, 0.02, 0.03), "stone")
	gm.material_override = par.m.mat(Color(0.02, 0.02, 0.03))
	var i := 0
	var kette: Array = []
	for st in S["hell"] + S["dunkel"]:                      # the stepping stones (decks of the course)
		var hell: bool = i < (S["hell"] as Array).size()
		var v := _gs(float(st[0]), float(st[1]))
		var id := ("hell%d" if hell else "dunkel%d") % (i + 1 if hell else i - (S["hell"] as Array).size() + 1)
		par._ding({"id": id, "art": "stein", "s": v.x, "q": v.y, "ls": 0.42, "lq": 0.42, "top": 0.22})
		kette.append(id)
		var nd = par.dinge[id].get("node", null)
		if nd != null:
			for mi in (nd as Node).find_children("*", "MeshInstance3D", true, false):
				(mi as MeshInstance3D).material_override = par.m.mat(Color(0.8, 0.78, 0.72) if hell else Color(0.14, 0.26, 0.13))
		i += 1
	var g2: Array = S["gumpe2"]                             # the jumps from stone to stone (kit_figur: «steine», the bank after them)
	var ufer := _gs(float(g2[1]) + 0.9, 0.0)
	par.aktionen.append({"id": "steine", "art": "steine", "p": _gs((float(g2[0]) + float(g2[1])) * 0.5, 0.0), "r": 3.6,
		"d": {"id": "steine", "kette": kette, "nach": [ufer.x, ufer.y]}})
	var a0 := _gs(float(S["steg"][0][0]), float(S["steg"][0][1]))   # the plank along the right wall (balance with Maggie)
	var a1 := _gs(float(S["steg"][1][0]), float(S["steg"][1][1]))
	var mid := (a0 + a1) * 0.5
	var y0: float = par._H(a0.x, a0.y)
	var y1: float = par._H(a1.x, a1.y)
	var bn: Node3D = par.node(par.holder, Vector3(mid.x, (y0 + y1) * 0.5 + 0.12, mid.y), ry)
	var brett_m: MeshInstance3D = par.part(bn, par.boxm(0.42, 0.06, a0.distance_to(a1) + 0.4), Vector3.ZERO, Color(0.55, 0.4, 0.24), "tree")
	brett_m.rotation.x = -atan2(y1 - y0, a0.distance_to(a1))
	for k in [-1.6, 0.0, 1.6]:
		par.part(bn, par.boxm(0.5, 0.05, 0.05), Vector3(0.12, -0.08, k), Color(0.35, 0.35, 0.37), 10.0)
	par.dinge["steg"] = {"d": {"id": "steg", "art": "balken", "ls": a0.distance_to(a1) * 0.5, "von_tal": [a0.x, a0.y], "bis_tal": [a1.x, a1.y], "ueber": 0.15},
		"c": mid, "top": (y0 + y1) * 0.5 + 0.15, "decks": [], "node": bn}
	var dr := _gs(float(S["brett_drueben"][0]), float(S["brett_drueben"][1]))   # the board beyond the gap, with its rope
	_brett_n = par.node(par.holder, _g(dr.x, dr.y, 0.05), ry)
	par.part(_brett_n, par.boxm(0.5, 0.06, 2.6), Vector3(0, 0, 1.2), Color(0.55, 0.4, 0.24), "tree")
	_seil_n = MeshInstance3D.new()
	_seil_n.mesh = par.cylm(0.02, 0.02, 1.0, 6)
	_seil_n.material_override = par.m.mat(Color(0.8, 0.68, 0.42))
	par.holder.add_child(_seil_n)
	var se := _gs(float(S["seil"][0]), float(S["seil"][1]))
	var p3: Vector3 = _g(dr.x, dr.y, 0.08)
	var q3: Vector3 = _g(se.x, se.y, 0.04)
	_seil_n.position = (p3 + q3) * 0.5
	_seil_n.scale = Vector3(1, maxf(0.2, p3.distance_to(q3)), 1)
	if p3.distance_to(q3) > 0.05:
		_seil_n.look_at_from_position(_seil_n.position, q3, Vector3.UP)
		_seil_n.rotate_object_local(Vector3.RIGHT, PI * 0.5)
	var vh: Array = S["vorhang"]                             # the cool strip where the curtain is thin (its right end)
	var kv := _gs(float(vh[0]), float(vh[1]) + 0.2)
	var kalt := MeshInstance3D.new()
	kalt.mesh = par.boxm(0.6, 3.0, 0.2)
	var km := StandardMaterial3D.new()
	km.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	km.albedo_color = Color(0, 0, 0)
	kalt.material_override = km
	par.holder.add_child(kalt)
	kalt.position = Vector3(kv.x, par._H(kv.x, kv.y) + 1.5, kv.y)
	kalt.rotation.y = ry
	kalt.visible = false
	_nur_waerme.append(kalt)
	var al: Vector2 = G.anker_xz("astleiter")              # the ladder of branches (the {bezug} built it), beside the gully
	var ln: Node3D = par.node(par.holder, _g(al.x, al.y), ry)
	for dx in [-0.25, 0.25]:
		par.part(ln, par.cylm(0.05, 0.06, 6.0, 7), Vector3(dx, 3.0, 0.0), Color(0.4, 0.3, 0.2), "tree")
	var k := 0.35
	while k < 5.8:
		par.part(ln, par.cylm(0.03, 0.03, 0.58, 6), Vector3(0, k, 0.0), Color(0.45, 0.33, 0.21), "tree", Vector3(0, 0, PI * 0.5))
		k += 0.34


func _brett_legen(sofort: bool) -> void:
	"""Maggie pulled the rope: the board slides over the gap - a deck for the figure"""
	if brett:
		return
	brett = true
	var S: Dictionary = daten.GORGE
	var sp: Array = S["spalt"]
	var c := _gs((float(sp[0]) + float(sp[1])) * 0.5, 0.5)
	var a: Vector2 = _gs(float(sp[0]) - 0.6, 0.5)
	var b: Vector2 = _gs(float(sp[1]) + 0.6, 0.5)
	var top: float = maxf(par._H(a.x, a.y), par._H(b.x, b.y)) + 0.05
	var ax: Vector2 = (G.SCHLUCHT["achse"] as Vector2).normalized()
	var rot := atan2(ax.y, ax.x) - PI * 0.5                # (the deck: its half x across the gorge, half y along it)
	var dk := [c, Vector2(0.3, 1.6), rot + PI * 0.5, top]
	par.bt.decks.append(dk)
	par._decks.append(dk)
	par.dinge["brett"] = {"d": {"id": "brett", "art": "block"}, "c": c, "top": top, "decks": [dk], "node": _brett_n}
	var ziel := Vector3(c.x, top - 0.03, c.y) - Vector3(ax.x, 0, ax.y) * 1.2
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
	"""the resting place is the world's (block, overhang, bench, fire ring): here his cup on its hook and the 23 notches; the
	top of the world's look-out block as a thing of the course (one climbs it over the boulder in front)"""
	var ab: Vector2 = G.anker_xz("aussicht_block")
	var top: float = G.hoehe(ab.x, ab.y) + 2.8
	var dk: Array = par._deck(ab, 1.8, 2.0, top)
	par.dinge["aussicht_block"] = {"d": {"id": "aussicht_block", "art": "block", "s": ab.x, "q": ab.y, "ls": 2.0, "lq": 1.8},
		"c": ab, "top": top, "decks": [dk], "node": null}
	var rp: Vector2 = daten.ORTE["rastplatz"]
	var yaw := deg_to_rad(float(G.ANKER["rastplatz"][2]))
	var vorne := Vector2(sin(yaw), -cos(yaw))
	var w: Vector2 = rp - vorne * 2.0
	_rast = par.node(par.holder, _g(w.x, w.y), -yaw)
	par.part(_rast, par.cylm(0.05, 0.04, 0.1, 10), Vector3(0.6, 1.25, 0.0), Color(0.7, 0.7, 0.72), 10.0)
	for i in range(23):
		par.part(_rast, par.boxm(0.015, 0.12, 0.01), Vector3(-0.8 + i * 0.035, 1.6, -0.02), Color(0.25, 0.23, 0.2), "stone")


func _talende_bauen() -> void:
	"""the strange sign on the limestone wall of the world (welt.kalkwand) - invisible in full light; the notch «G» beside it"""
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
	qm.size = Vector2(5.0, 5.0)
	q.mesh = qm
	q.material_override = _zeichen_mat
	q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var gl := Label3D.new()
	gl.text = "G"
	gl.font_size = 64
	gl.pixel_size = 0.005
	gl.modulate = Color(0.35, 0.3, 0.25)
	var wand = welt.kalkwand if welt != null else null
	if wand != null and is_instance_valid(wand):
		wand.add_child(q)                                   # (the wall box: 20 x 30 x 3 m, its front is local -z)
		q.position = Vector3(0, -6.0, -1.53)
		q.rotation.y = PI
		wand.add_child(gl)
		gl.position = Vector3(3.6, -11.6, -1.53)
		gl.rotation.y = PI
	else:
		var zw: Vector2 = G.anker_xz("zeichen_wand")
		var n: Node3D = par.node(par.holder, _g(zw.x, zw.y), 0.0)
		n.add_child(q)
		q.position = Vector3(0, 7.0, 0)
		n.add_child(gl)
		gl.position = Vector3(3.6, 1.4, 0)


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
				var col: Color = {"rauchquarz": Color(0.45, 0.38, 0.32), "bergkristall": Color(0.85, 0.92, 1.0), "fluorit": Color(0.35, 0.85, 0.5)}.get(id, Color.WHITE)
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
func gang_decke_welt(v: Vector2) -> float:
	"""kit_regie.gd: the real roof of the passage over [s, q] (= valley x, z here), world height; INF outside"""
	var h := G.gang_decke(v.x, v.y)
	return par.y_welt(h) if h < INF else INF


func kugeln_welt() -> Array:
	return []


# =======================================================================================================================
# hooks from kit_abenteuer.gd
# =======================================================================================================================
var _weg := PackedVector2Array()


func _weg_setzen() -> void:
	"""the soft guide of the figure (kit_figur._fuehrung): the whole way, the chamber and the passage, then the way of the world
	(kit_k6_gelaende.weg_genau: over the ramps of the gorge) - [s, q] = valley x, z here"""
	if _weg.is_empty():
		var gw := G.weg_genau()
		if gw.size() > 0 and gw[0].x > -880.0:
			_weg.append(Vector2(-850.0, 489.7))                 # (the way of the world starts in the passage already)
		else:
			_weg.append_array(gang_weg())
		_weg.append_array(gw)
	if kit.weg.size() != _weg.size():
		kit.weg = _weg


func gang_weg() -> PackedVector2Array:
	"""the passage from the opening of the chamber to the cleft (its middle line)"""
	var out := PackedVector2Array()
	for t in daten.GANG_T:
		out.append(G.GANG_A.lerp(G.GANG_B, float(t)))
	return out


func schritt_start(st: Dictionary) -> void:
	_weg_setzen()
	_riss_meldung = {}
	if str(st.get("bis", "")) == "aktion:skizze":
		_skizze_hilfe = false
	_wegweisung(st)


const UEBER_ABSTAND := 6.0             # m: so dicht stehen die Zwischenziele auf einem Band (der Punkt ist immer nah)


func _wegweisung(st: Dictionary) -> void:
	"""22.12.2026 (Spielprüfung Z1 / Z2): the marker and the compass lead along the way instead of pointing at the end goal
	through the wall. «weg_schlucht» [s from, s to] = the points of kit_k6_gelaende.WEG_SCHLUCHT between them (the ledge
	beside the first fall, the ledge to the curtain, the gully), filled up to one every UEBER_ABSTAND m; «weg_bruch» = the
	edge of the broken band, then the far side; «punkt_schlucht» [s, q] = the place of a goal without one (the gap, where
	Maggie fetches the board). kit_abenteuer.gd does the rest (schritt «ueber» [x, z, r, height] / «punkt»)."""
	var U: Array = []
	if st.has("weg_schlucht"):
		var von := float(st["weg_schlucht"][0])
		var bis := float(st["weg_schlucht"][1])
		var W: Array = G.WEG_SCHLUCHT
		for i in range(W.size() - 1):                       # each piece of the way, cut to [von, bis] along s
			var p0 := Vector2(float(W[i][0]), float(W[i][1]))
			var p1 := Vector2(float(W[i + 1][0]), float(W[i + 1][1]))
			if p1.x < von or p0.x > bis:
				continue
			var ds := p1.x - p0.x
			var a := p0 if ds <= 0.001 else p0.lerp(p1, clampf((von - p0.x) / ds, 0.0, 1.0))
			var b := p1 if ds <= 0.001 else p0.lerp(p1, clampf((bis - p0.x) / ds, 0.0, 1.0))
			if U.is_empty():
				U.append(a)
			var n := maxi(1, int(ceil(a.distance_to(b) / UEBER_ABSTAND)))
			for j in range(1, n + 1):
				var z: Vector2 = a.lerp(b, float(j) / float(n))
				if z.distance_to(U[U.size() - 1]) > 0.3:
					U.append(z)
		for i in range(U.size()):
			var t: Vector2 = _gs((U[i] as Vector2).x, (U[i] as Vector2).y)
			U[i] = [t.x, t.y, 1.5, 1.2]
	elif bool(st.get("weg_bruch", false)):
		var B: Dictionary = daten.BRUCH
		var vorher: Vector2 = (B["c"] as Vector2) - (B["richtung"] as Vector2) * (float(B["halb"]) + 0.9)
		var drueben: Vector2 = (B["c"] as Vector2) + (B["richtung"] as Vector2) * (float(B["halb"]) + 1.1)
		U = [[vorher.x, vorher.y, 1.1, 1.2], [drueben.x, drueben.y, 1.2, 1.2]]
	if st.has("punkt_schlucht"):
		var pk: Vector2 = _gs(float(st["punkt_schlucht"][0]), float(st["punkt_schlucht"][1]))
		st["punkt"] = [pk.x, pk.y]
	if not U.is_empty():
		st["ueber"] = U
		st["_ueber_i"] = 0
	if not U.is_empty() or st.has("punkt"):
		kit._ueber_ziel()


func ziel():
	return null


func abschnitt_fertig(id: String) -> bool:
	"""«Zum nächsten Abschnitt springen» (22.12.2026): the puzzle really ends - true = done here"""
	match id:
		"skizze":
			_skizze_fertig()
		"brett":                                          # the board lies over the gap (the next step walks over it)
			_brett_legen(true)
			kit.aktion_fertig("brett")
		"sonne":
			warten_an = false
			main.set_hour(maxf(main.hour(), 19.7))
			kit.aktion_fertig("sonne")
		_:
			return false
	return true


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
			return kit.erledigt.has("riss_gang")
		"seite1":
			return kit.funde.has("seite1")
		"tragen":
			return not tragen and not kit.erledigt.has("tragen") and brett
		"steg":
			return tragen
		"arve5":
			return kit.erledigt.has("arve5")
		"skizze":
			return kit.funde.has("seite4") and not kit.erledigt.has("skizze")
		"seite5":
			return kit.funde.has("seite5")
		"warten":
			return _szene() == "s19_talende" and kit.schritt_i >= 3
	if b.begins_with("foto:"):
		var id := b.substr(5)
		var n = _foto_nodes.get(id, null)
		if n != null and not (n as Node3D).visible:
			return false                                     # the smoky quartz: only in the headlamp
		if id == "bergkristall" and absf(main.hour() - 12.6) > 1.6:
			return false                                     # only with the sun in the gorge
		if id == "steg_brett" and not brett:
			return false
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


var _gipfel_namen: Array = []


func _process(dt: float) -> void:
	if not kit.running or main.env == null:
		return
	if _gipfel_namen.is_empty() and par.bt != null:            # the peak names of the Bergtal view points show through the
		for l in par.bt.tal.find_children("*", "Label3D", true, false):   # rock of the chamber: never in Kapitel 6
			if (l as Label3D).no_depth_test:
				_gipfel_namen.append(l)
		_gipfel_namen.append(null)
	for l in _gipfel_namen:
		if l != null and is_instance_valid(l) and (l as Label3D).visible:
			(l as Label3D).visible = false
	if kit.phase == "spiel" and kit.szene_i >= 0:
		_zeit_tick(dt)
	_zeichen_k = clampf(_zeichen_k + _zeichen_v * dt, 0.0, 1.0)
	if _zeichen_mat != null:
		_zeichen_mat.albedo_color.a = _zeichen_k * 0.92
		_zeichen_mat.emission_energy_multiplier = _zeichen_k * 0.6


var _zeit_szene := ""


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
	if _szene() != _zeit_szene:                              # a new scene: after a jump (checkpoint, «next section», tests)
		_zeit_szene = _szene()                               # the hour would lag far behind - at least halfway from the
		var ids: Array = daten.ZEITEN.keys()                  # scene before (as in play, where it runs on slowly)
		var i := ids.find(_zeit_szene)
		if i > 0 and z >= 0.0:
			var z0 := float(daten.ZEITEN[ids[i - 1]])
			if h < z0:
				h = lerpf(z0, z, 0.5)
				main.set_hour(h)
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
	var py: float = vs.y * (0.42 if touch else 0.5)
	if touch and vs.x > vs.y:                              # phone across: above the round touch buttons (30.11.: lay on «Ducken»)
		py = vs.y * 0.2
	_pfote.position = Vector2(vs.x - _pfote.size.x - 16.0, py)
	_pfote_lab.visible = _pfote.visible
	if _pfote_lab.visible:
		_pfote_lab.text = T.t("Figur / Maggie") if touch else T.t("Figur / Maggie wechseln (H)")
		var lw := minf(230.0, vs.x * 0.45)
		_pfote_lab.size = Vector2(lw, 0.0)
		_pfote_lab.position = Vector2(_pfote.position.x + _pfote.size.x - lw, _pfote.position.y + _pfote.size.y + 4.0)
	_hund_lab.visible = hund_an and kit.phase == "spiel"
	if _hund_lab.visible:
		if touch:
			_hund_lab.text = T.t("Du bist Maggie · «Wechseln» = zurück · Aktion = holen / festbeissen")
		else:
			_hund_lab.text = T.t("Du bist Maggie · H / «Wechseln» = zurück · Aktion = holen / festbeissen · Leertaste = springen · C = schnüffeln")
		var bw := minf(vs.x - 32.0, 900.0)
		_hund_lab.size = Vector2(bw, 0.0)
		_hund_lab.position = Vector2((vs.x - bw) * 0.5, vs.y - (52.0 if not touch else vs.y * 0.24) - _hund_lab.size.y * 0.5)
	if _karte_buch != null:
		_karte_buch.position = Vector2(maxf(8.0, vs.x - _karte_buch.size.x - maxf(16.0, vs.x * 0.03)), vs.y * 0.1)


# ---- the passage: Maggie first, crawling, the curtain ---------------------------------------------------------------------
func _sperren(ein: Dictionary) -> Dictionary:
	"""places the figure may not (yet) go: the passage before Maggie found the page, its low parts upright, the gap of the
	band and of the gorge on foot (jump / the board), the pools on the floor (wet: back), into the curtain only ducked"""
	var gelandet := _luft_vorher
	_luft_vorher = kit.figur.zustand == "luft"
	if kit.figur.zustand != "boden" or hund_an:
		if hund_an:
			_ok_pos = kit.figur.pos()
		return ein
	var p: Vector3 = kit.figur.pos()
	var v: Vector2 = par.tal_von(p)
	var stop := ""
	if v.x < -856.2 and v.x > -886.0 and absf(v.y - 492.4) < 4.0:
		if not kit.funde.has("seite1"):
			stop = "Maggie zuerst – sie passt besser durch."
		else:
			var gb = G.gang_boden(v.x, v.y)
			if gb != null and G.gang_decke(v.x, v.y) - float(gb) < float(daten.KRIECH_HOEHE) and kit.halt.haltung != "kriechen":
				stop = "Zu niedrig. Kriechen! (C – zweimal; Handy: Ducken)"
	if v.x < -882.5 and v.x > -886.5 and absf(v.y - 494.9) < 2.0 and not kit.erledigt.has("zwaengen"):
		stop = "Zu eng. Seitwärts durchzwängen (Aktion)."
	if _im_bruch(v):
		if gelandet:                                         # landed in the gap (a jump too short): slipped - back
			kit.sag(kit.tx("Zu kurz gesprungen! … zurück."), "blinki")
			kit.figur.zurueck()
			return ein
		stop = "Eine Lücke! Nur mit einem Sprung (Leertaste)."
	var g := _sq(v)
	var S: Dictionary = daten.GORGE
	if absf(g.y) < 6.0 and g.x > -2.0 and g.x < 30.0:
		var sp: Array = S["spalt"]
		if not brett and g.x > float(sp[0]) - 0.1 and g.x < float(sp[1]) + 0.1:
			stop = "Zu breit zum Springen. Das Brett liegt drüben."
		elif _im_wasser(g):
			_nass("Platsch! Nasse Füsse … zurück zum letzten Punkt.")
			return ein
	var vh: Array = S["vorhang"]
	if absf(g.x - float(vh[0])) < 0.5 and g.y > -2.5 and g.y < 4.5:
		if g.y > float(vh[1]) - 0.4 and not kit.halt.haltung in ["geduckt", "kriechen"]:
			stop = "Hier ist der Vorhang dünn. Ducken (C) – dann an der Wand entlang."
		elif g.y <= float(vh[1]) - 0.4:
			kit.merke("nass_vorhang")
			_nass("Brrr! Da ist der Vorhang dick. Klatschnass – zurück.")
			return ein
	if stop != "":
		if kit.uhr - float(_riss_meldung.get(stop, -100.0)) > SPERRE_WIEDER_S:   # 22.12.2026: again while one keeps pushing (it came
			_riss_meldung[stop] = kit.uhr                                         # only once, then it was a silent invisible wall)
			kit.sag(kit.tx(stop), "blinki")
		kit.figur.a.position.x = _ok_pos.x
		kit.figur.a.position.z = _ok_pos.z
		ein = ein.duplicate()
		ein["mv"] = Vector2.ZERO
		return ein
	_ok_pos = p
	return ein


func _im_wasser(g: Vector2) -> bool:
	"""on the floor of a pool of the gorge (not on a stone, not on the plank)"""
	var S: Dictionary = daten.GORGE
	var drin := false
	for k in ["gumpe1", "gumpe2"]:
		drin = drin or (g.x > float(S[k][0]) and g.x < float(S[k][1]))
	if not drin or absf(g.y) > 5.0:
		return false
	return par.ding_bei(kit.figur.pos()) == ""


func _nass(text: String) -> void:
	kit.ton("platsch")
	kit.merke("nass_schlucht")
	kit.sag(kit.tx(text), "blinki")
	kit.figur.nass += 1
	_nass_alt = int(kit.figur.nass)
	kit.figur.zurueck()


func _schlucht_tick() -> void:
	"""the dark stones are slippery; the gorge counts every wet foot"""
	var sz := _szene()
	if not sz in ["s12_spalt", "s13_steg", "s14_gumpe", "s15_fall1", "s16_vorhang"]:
		_nass_alt = int(kit.figur.nass)
		return
	if int(kit.figur.nass) > _nass_alt:
		kit.merke("nass_schlucht")
	_nass_alt = int(kit.figur.nass)
	var id: String = par.ding_bei(kit.figur.pos())
	if id.begins_with("dunkel") and kit.figur.zustand == "boden":
		_nass("Grün und glatt! … zurück. Nur die hellen Steine.")


func _steinmannli_tick() -> void:
	var v: Vector2 = par.tal_von(kit.figur.pos())
	for i in range(daten.STEINMANNLI.size()):
		if steinmannli.has(i):
			continue
		var s: Array = daten.STEINMANNLI[i]
		if v.distance_to(Vector2(float(s[0]), float(s[1]))) < 9.0:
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
	"""the gap of the gorge (until the board lies), the high step (until the figure lifted her down), the pool under the plank
	(only in the arms)"""
	var ga := _sq(a)
	var gb := _sq(b)
	var S: Dictionary = daten.GORGE
	if absf(ga.y) < 7.0 and absf(gb.y) < 7.0:
		var sp: Array = S["spalt"]
		var mitte := (float(sp[0]) + float(sp[1])) * 0.5
		if not brett and (ga.x - mitte) * (gb.x - mitte) < 0.0:
			return false
		var g1: Array = S["gumpe1"]
		if not tragen and (ga.x - float(g1[0])) * (gb.x - float(g1[0])) < 0.0 and not kit.erledigt.has("steg_bal"):
			return false
	var L: Array = daten.STUFE["linie"]
	if not kit.erledigt.has("maggie_runter") and _kreuzt(a, b, L[0], L[1]):
		return false
	return true


func maggie_boden(von: Vector2, nach: Vector2, y_jetzt: float):
	"""steering Maggie: anywhere in the valley; up only small steps, never across the gap (she jumps it), on stones their top"""
	if not maggie_frei(von, nach):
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
	return null


func _hund_ein(ein: Dictionary) -> void:
	"""Maggie's own buttons while one steers her: Aktion = fetch / bite the rope, Space = jump (the gap), C = sniff"""
	var h = kit.hund
	if h == null or h.zustand_hund == "aktion" or h.modus == "getragen":
		return
	var hp: Vector3 = h.welt()
	var hv: Vector2 = par.tal_von(hp)
	var g := _sq(hv)
	var S: Dictionary = daten.GORGE
	var sp: Array = S["spalt"]
	if bool(ein.get("sprung", false)):
		if not brett and absf(g.y) < 5.0 and g.x > float(sp[0]) - 2.6 and g.x < float(sp[0]):
			_maggie_springt(false)
			return
		h.bellen(hp, 1)
	if bool(kit._hw.get("haltung", false)):
		kit._hw.erase("haltung")
		h.idle(h.hund, "sniff", 1.6)
		var spur: Dictionary = par.aktion("spur")
		if not spur.is_empty() and hv.distance_to(spur["p"]) < 7.0 and not kit.erledigt.has("spur"):
			kit.aktion_fertig("spur")
	if bool(ein.get("aktion", false)):
		var se := _gs(float(S["seil"][0]), float(S["seil"][1]))
		if not kit.funde.has("seite1") and hv.distance_to(G.anker_xz("gang_ritze")) < 1.8:
			_maggie_bringt("seite1")
		elif not kit.funde.has("seite3") and kit.erledigt.has("arve5") and hv.distance_to(Vector2(-1172.6, 471.2)) < 2.2:
			_maggie_bringt("seite3")
		elif not brett and g.x > float(sp[1]) and hv.distance_to(se) < 2.6:
			_maggie_zieht(true)
		else:
			h.bellen(hp, 1)


func _maggie_holt_weg(id: String, weg_: Array) -> void:
	"""«Maggie, such!» through the passage: along its way, digs out the tin, back to the figure - then the page counts"""
	if kit.hund == null:
		kit.fund(id)
		return
	var h = kit.hund
	var q: Array = []
	for p in weg_:
		q.append({"t": "walk", "p": Vector3(float(p[0]), 0, float(p[1])), "spd": 2.4})
	q.append({"t": "idle", "k": "sniff", "s": 1.0})
	q.append({"t": "idle", "k": "dig", "s": 1.4})
	q.append({"t": "bark", "n": 1})
	for i in range(weg_.size() - 2, -1, -1):
		q.append({"t": "walk", "p": Vector3(float(weg_[i][0]), 0, float(weg_[i][1])), "spd": 2.6})
	q.append({"t": "call", "fn": func(): kit.fund(id)})
	h.modus = "folgen"
	h._aktion(q)
	kit.sag(kit.tx("Maggie, such!"), "figur")


func _maggie_bringt(id: String) -> void:
	"""steered Maggie at the tin: she digs it out, then the figure has it (the page counts)"""
	var h = kit.hund
	h._aktion([{"t": "idle", "k": "dig", "s": 1.4}, {"t": "bark", "n": 1}, {"t": "call", "fn": func(): kit.fund(id)}])
	kit.sag(kit.tx("Gefunden! Maggie hat die Dose."), "figur")


func _maggie_springt(dann_ziehen: bool) -> void:
	"""Maggie over the gap: a jump (an arc), then on the far side"""
	var h = kit.hund
	var S: Dictionary = daten.GORGE
	var hier := _gs(float(S["brett_hier"][0]), float(S["brett_hier"][1]))
	var dr := _gs(float(S["brett_drueben"][0]), float(S["brett_drueben"][1]))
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
	var S: Dictionary = daten.GORGE
	var se := _gs(float(S["seil"][0]), float(S["seil"][1]))
	var dr := _gs(float(S["brett_drueben"][0]), float(S["brett_drueben"][1]))
	return [{"t": "walk", "p": Vector3(se.x, 0, se.y), "spd": 1.8}, {"t": "face", "p": Vector3(dr.x, 0, dr.y)},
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
	"""a photo with MoveEye: the animals of the album in the picture (and near enough) count - the animals and birds of the
	world (kit_k6_welt.gd) and the white ibex"""
	var cam: Camera3D = main.view_cam
	var neu: Array = []
	for e in _tiere_jetzt():
		var id := str(e[0])
		if album.has(id) or neu.has(id):
			continue
		var n: Node3D = e[1]
		var p: Vector3 = n.global_position + Vector3(0, 0.4, 0)
		var weit := 160.0 if id in ["steinadler", "bartgeier", "wolf"] else 50.0
		if cam.global_position.distance_to(p) < weit and cam.is_position_in_frustum(p) and not cam.is_position_behind(p):
			neu.append(id)
	if neu.is_empty():
		kit.hud.toast(kit.tx("Foto im Rucksack (Tagebuch)"), 2.5)
		return
	var namen: Array = []
	for id in neu:
		album[id] = true
		namen.append(T.t(_tier_name(id)))
	kit.hud.toast(T.t("Tier-Album: %s (%d / 12)") % [", ".join(namen), album.size()], 3.5)
	kit.ton("fund")


func _album_id(kind: String) -> String:
	for t in daten.TIERE:
		if kind in (t[2] as Array):
			return str(t[0])
	return ""


func _tiere_jetzt() -> Array:
	"""[album id, node] of the animals there now (visible)"""
	var out: Array = []
	if welt == null or not is_instance_valid(welt):
		return out
	for t in welt.tiere:
		var v = t["node"]
		if v != null and is_instance_valid(v) and (v as Node3D).is_visible_in_tree():
			var id := _album_id(str(t["kind"]))
			if id != "":
				out.append([id, v])
	for b in welt._voegel:
		var n = b["n"]
		if n != null and is_instance_valid(n) and (n as Node3D).is_visible_in_tree():
			var id2 := _album_id(str(b["art"]))
			if id2 != "":
				out.append([id2, n])
	if welt.steinbock != null and is_instance_valid(welt.steinbock) and welt.steinbock.visible:
		out.append(["steinbock", welt.steinbock])
	return out


func _tier_name(id: String) -> String:
	for t in daten.TIERE:
		if str(t[0]) == id:
			return str(t[1])
	return id


# ---- the animals: idle, flee from a running figure, the ibex ---------------------------------------------------------------
func _tiere_tick(_dt: float, ein: Dictionary) -> void:
	"""no fear while one walks; running close by scares them (actor.scare) - the badge «Leise Pfoten» is gone then"""
	var renn: bool = bool(ein.get("run", false)) and Vector2(ein.get("mv", Vector2.ZERO)).length() > 0.3
	if not renn or welt == null:
		return
	var fp: Vector3 = kit.figur.pos()
	for t in welt.tiere:
		var v = t["node"]
		if v == null or not is_instance_valid(v) or not (v as Node3D).is_visible_in_tree():
			continue
		if fp.distance_to((v as Node3D).global_position) < 14.0 and not v.has_meta("k6_scheu"):
			v.set_meta("k6_scheu", true)
			if v.has_method("scare"):
				v.scare()
			kit.merke("aufgescheucht")
			kit.hud.toast(T.t("Zu schnell – das Tier ist weg. Es kommt wieder, wenn du leise bist."), 2.5)


func _steinbock_setzen(e: Dictionary, sprung: bool) -> void:
	"""the white ibex of the world: at an anchor, or walking over anchors (kit_k6_gelaende.STEINBOCK)"""
	if welt == null or welt.steinbock == null or not is_instance_valid(welt.steinbock):
		return
	var sb = welt.steinbock
	if e.has("gehen"):
		var ids: Array = e["gehen"]
		if sprung:
			welt.steinbock_zeigen(str(ids[-1]))
		else:
			if e.has("von"):
				welt.steinbock_zeigen(str(e["von"]))
			welt.steinbock_gehen(ids, float(e.get("tempo", 1.1)))
	elif e.has("anker"):
		welt.steinbock_zeigen(str(e["anker"]))
	if sb.get("body_root") != null:
		sb.body_root.scale = Vector3.ONE * (0.7 if bool(e.get("jung", false)) else 1.0)
	if bool(e.get("liegt", false)):
		sb.idle_kind = "lie"
		sb.idle_until = sb.now_s() + 1.0e5


# ---- the sketch over the landscape (puzzle 5) ------------------------------------------------------------------------------
const SKIZZE_GRAD := 205.0                                  # from the place of the sketch: the thin waterfall between two peaks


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
	_skizze.draw_polyline(PackedVector2Array([Vector2(0.5 * s.x, 0.29 * s.y), Vector2(0.5 * s.x, 0.62 * s.y)]), col, 2.0, true)   # the thin waterfall
	_skizze.draw_arc(Vector2(0.14 * s.x, 0.82 * s.y), s.y * 0.15, PI, TAU, 24, col, 4.0, true)           # the big block, front left
	_skizze.draw_polyline(PackedVector2Array([Vector2(0.14 * s.x - s.y * 0.15, 0.82 * s.y), Vector2(0.14 * s.x + s.y * 0.15, 0.82 * s.y)]), col, 3.0)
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
		kit.hund.riechen(par.welt(float(daten.ANKER_K6["skizzen_platz"].x), float(daten.ANKER_K6["skizzen_platz"].y)), 40.0)
	if not skizze_an:
		return
	var cam: Camera3D = main.view_cam
	var fw: Vector3 = par.bt.tal.global_transform.basis.inverse() * (-cam.global_transform.basis.z)
	var me: Vector2 = par.tal_von(kit.figur.pos())
	var diff := absf(wrapf(deg_to_rad(SKIZZE_GRAD) - atan2(fw.x, -fw.z), -PI, PI))
	var nah: bool = me.distance_to(daten.ANKER_K6["skizzen_platz"]) < 3.0
	var ziel := 1.0 if nah and diff < deg_to_rad(9.0) else (0.4 if diff < deg_to_rad(9.0) else 0.0)
	_skizze_gut = move_toward(_skizze_gut, ziel, dt * 1.5)
	_skizze.queue_redraw()
	if _skizze_gut >= 1.0:
		_skizze_fertig()


func _skizze_fertig() -> void:
	_skizze_zeigen(false)
	kit.ton("fund")
	var s5 = par.dinge.get("seite5", {}).get("node", null)
	if s5 != null:
		(s5 as Node3D).visible = true
	kit.erledigt["skizze"] = true                          # (not aktion_fertig: that would hold the sketch up again)
	par.erledigt["skizze"] = true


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
		kit.merke("beobachtet")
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
				"riss_gang":
					kit.sag(kit.tx("Kalte Luft. Und darüber – sein Zeichen."), "figur")
				"riss_sack":
					_nicht_erledigt(id)
					kit.sag(kit.tx("Eine Sackgasse. Nach einem Meter ist Schluss."), "figur")
				_:
					_nicht_erledigt(id)
					kit.sag(kit.tx("Viel zu eng. Maggie schnuppert – und kommt mit einem Spinnennetz auf der Nase zurück."), "figur")
					if kit.hund != null:
						kit.hund.bellen(kit.hund.welt(), 1)
		"zwaengen":
			var z: Vector3 = par.welt(-886.6, 494.4)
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
		"maggie_hol":
			var wp: Array = []
			for p in gang_weg():
				wp.append([p.x, p.y])
			_maggie_holt_weg(str(d["ding"]), wp.slice(0, wp.size() - 1))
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
	for e in _tiere_jetzt():
		koerper.append(e[1])
	for n in koerper:
		for mi in (n as Node).find_children("*", "MeshInstance3D", true, false):
			if (mi as MeshInstance3D).layers & 1:
				(mi as MeshInstance3D).material_overlay = _glut_mat if on else null


# =======================================================================================================================
# film keys
# =======================================================================================================================
func film(e: Dictionary, sprung: bool) -> void:
	match str(e.get("k", "")):
		"nebel6":                                           # the morning fog of the world (kit_k6_welt.gd nebel_setzen)
			var an := bool(e.get("an", true))
			var sek := float(e.get("s", 0.0))
			nebel_an = an
			if welt != null:
				welt.nebel_setzen(1.0 if an else 0.0, 0.05 if sprung or sek <= 0.0 else sek)
			main.weather = "fog" if an else "clear"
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
			var la = kit.personen.get(str(e["id"]), null)
			if bool(e.get("sitzt", false)) and la != null and is_instance_valid(la):
				la.ctl_sit = true                              # Lia stays sitting in the chamber (she waits)
				la.sit_seat = 0.0
				la.idle_kind = "sit"
				la.idle_until = la.now_s() + 1.0e6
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
			if _szene() == "s07_kanzel":
				album["steinbock"] = true                    # Blinki takes the photo
		"steinbock_weg":
			if welt != null and welt.steinbock != null and is_instance_valid(welt.steinbock):
				welt.steinbock.visible = false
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
	return {"nebel": nebel_an, "nebel_k": snappedf(float(welt.nebel), 0.01) if welt != null else 0.0, "waerme": waerme_an, "hund": hund_an, "tragen": tragen,
		"brett": brett, "warten": warten_an, "album": album.keys(), "fotos": fotos_fund.keys(), "steinmannli": steinmannli.size(),
		"skizze": skizze_an, "skizze_gut": snappedf(_skizze_gut, 0.01), "zeichen": snappedf(_zeichen_k, 0.01), "stunde": snappedf(main.hour(), 0.01),
		"boden": par.boden.info() if par.boden != null else {}, "tagebuch": _karte_buch != null,
		"steinbock": welt != null and welt.steinbock != null and is_instance_valid(welt.steinbock) and welt.steinbock.visible,
		"welt": welt != null}


func aufraeumen() -> void:
	waerme_schalten(false)
	if hund_an and kit.has_method("hund_steuern_allgemein"):
		kit.hund_steuern_allgemein(false)
	hund_an = false
	if _layer != null and is_instance_valid(_layer):
		_layer.queue_free()
	if par != null:
		par._bedingung = Callable()
