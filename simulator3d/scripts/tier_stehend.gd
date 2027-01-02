extends Node
## Die stehenden Tiere der Höfe (bib_objekte.gd «cow», «goat», «sheep»: Ferienpark, Hofladen) als Modell mit Skelett (haeuser-3,
## Punkt 5, 02.01.2027). Die Kisten bleiben im Wärmebild, als Hindernis und für die Zufallsfolge, im Kamerabild steht das Modell.
## Es frisst, wenn der alte Kopf nickt (dieselbe Bewegung wie im Wärmebild), sonst schaut es. Grösse wie die Kisten.
## Wie früher (Kisten): leichte Fassung, Pi (ohne Modelle), --quality, MW_TIERE=alt; im Testlauf, im Prüfstand und mit
## MW_HOFTIERE=alt schaltet der Knoten zurück (tier_modell.gd soll_alt()).

const TierModell = preload("res://scripts/tier_modell.gd")
const Flora = preload("res://scripts/flora.gd")
const RUECKEN := {"cow": 1.45, "goat": 0.82, "sheep": 1.0}        # m, wie die Kisten von bib_objekte.gd
const KUH := {"f2f0ea": 0, "8a5a3a": 1, "6a4a2a": 2, "2a2420": 3}  # Farbe der Kiste -> Farbschlag (TierModell.VARIANTEN)
const WEIT := 120.0                                                # m: Sichtweite wie die Kisten

var m
var art := ""
var schlag := 0                                                    # Nummer des Farbschlags
var kopf: Node3D
var ap: AnimationPlayer
var mi: MeshInstance3D
var holder: Node3D
var fein: Mesh
var grob: Mesh
var kisten: Array = []
var eigene: Array = []
var amp := 0.6
var alt := false
var ir := false
var _t := 0.0
var _n := 1
var _bild := 0
var _acc := 0.0
var _cur := ""


static func hat(kind: String) -> bool:
	return RUECKEN.has(kind)


static func bauen(bib, n: Node3D, kind: String, d: Dictionary) -> Node:
	"""das Modell an die Figur hängen; null = es bleiben die Kisten"""
	if bib.m == null or not TierModell.an(Flora.stufe(bib.m)) or not TierModell.verfuegbar(kind):
		return null
	var vi := 0
	if kind == "cow":
		vi = int(KUH.get(str(d["p"][0][7]), 0))
	var v: Dictionary = TierModell.VARIANTEN[kind][vi]
	var e: Dictionary = TierModell._datei_laden(str(v["datei"]))
	var sc := TierModell.szene(e)
	if sc == null:
		return null
	var s = load("res://scripts/tier_stehend.gd").new()
	s.name = "tier_stehend"
	s.schlag = vi
	s._aufbauen(bib.m, n, kind, v, e, sc, float(d.get("nod", 0.6)))
	return s


func _aufbauen(main, n: Node3D, kind: String, v: Dictionary, e: Dictionary, sc: Node3D, nick: float) -> void:
	m = main
	art = kind
	amp = maxf(0.1, nick)
	for c in n.find_children("*", "MeshInstance3D", true, false):
		if (c as MeshInstance3D).layers == 1:
			kisten.append(c)
			(c as MeshInstance3D).visible = false
			if kopf == null and c.get_parent() != n:
				kopf = c.get_parent()
	var meta: Dictionary = e["meta"]
	var einheit: float = float(RUECKEN[kind]) / float(meta["ruecken"])
	holder = Node3D.new()
	holder.name = "modell"
	holder.basis = Basis(Vector3.UP, PI / 2.0).scaled(Vector3.ONE * einheit)      # das Modell schaut nach +z, die Kisten nach +x
	n.add_child(holder)
	holder.add_child(sc)
	mi = sc.find_children("*", "MeshInstance3D", true, false)[0]
	ap = sc.find_children("*", "AnimationPlayer", true, false)[0]
	var nz := TierModell.netze(e, mi)
	fein = nz[0]
	grob = nz[1]
	mi.mesh = fein
	mi.set_surface_override_material(0, TierModell.fell_hof(kind, v, meta, einheit, false))
	mi.layers = 1
	mi.extra_cull_margin = 1.0
	mi.visibility_range_end = WEIT
	TierModell.schatten(mi, grob).visibility_range_end = WEIT
	_augen(sc.find_children("*", "Skeleton3D", true, false)[0], meta, float(TierModell.ARTEN[kind]["auge_m"]) / einheit)
	for c in holder.find_children("*", "MeshInstance3D", true, false):
		eigene.append(c)
	for a in ap.get_animation_list():
		ap.get_animation(a).loop_mode = Animation.LOOP_LINEAR
	ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	_play("Idle_2", 0.0)
	ap.seek(fposmod(n.position.x * 1.7 + n.position.z * 2.3, 3.0), true)            # (kein randf(): die Zufallsfolge bleibt gleich)
	n.add_child(self)


func _augen(sk: Skeleton3D, meta: Dictionary, r: float) -> void:
	var ba := BoneAttachment3D.new()
	ba.bone_name = "Head"
	sk.add_child(ba)
	var inv := sk.get_bone_global_rest(sk.find_bone("Head")).affine_inverse()
	var kugel := SphereMesh.new()
	kugel.radius = r
	kugel.height = r * 1.5
	kugel.radial_segments = 8
	kugel.rings = 4
	var em := StandardMaterial3D.new()
	em.albedo_color = Color(0.03, 0.025, 0.02)
	em.roughness = 0.1
	var p: Array = meta["augen"]
	for s: float in [-1.0, 1.0]:
		var a := MeshInstance3D.new()
		a.mesh = kugel
		a.material_override = em
		a.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		a.visibility_range_end = 40.0
		a.position = inv * Vector3(float(p[0]) * s, float(p[1]), float(p[2]) + r * 0.4)
		ba.add_child(a)


func _play(n: String, blend := 0.6) -> void:
	if n != _cur and ap.has_animation(n):
		ap.play(n, blend)
		_cur = n


func _alt_stellen(a: bool) -> void:
	alt = a
	holder.visible = not a
	for c: MeshInstance3D in eigene:
		c.visible = not a
	for c: MeshInstance3D in kisten:
		c.visible = a


func _ir_stellen(an: bool) -> void:
	ir = an
	var fm := mi.get_surface_override_material(0) as ShaderMaterial
	if an:
		fm.set_shader_parameter("ir_ziel", TierModell.ir_ziel(kisten, "hof_" + art, schlag))
	fm.set_shader_parameter("infrarot", 1.0 if an else 0.0)


func _process(dt: float) -> void:
	_t -= dt
	if _t <= 0.0:
		_t = 0.25
		var soll: bool = TierModell.soll_alt(m)
		if soll != alt:
			_alt_stellen(soll)
		if TierModell.infrarot(m) != ir:
			_ir_stellen(not ir)
		var d := INF
		for c in [m.get("head"), m.get("view_cam")]:
			if c != null and (not (c is Camera3D) or (c as Camera3D).current):
				d = minf(d, (c as Node3D).global_position.distance_to(holder.global_position))
		_n = 1 if d < 30.0 else (3 if d < 70.0 else (6 if d < WEIT + 10.0 else 0))
		var nz: Mesh = grob if d > (TierModell.GROB_AB if mi.mesh == fein else TierModell.GROB_AB - 2.0) else fein
		if mi.mesh != nz:
			mi.mesh = nz
	if alt or _n == 0:
		return
	_acc += dt
	_bild += 1
	if _bild % _n == 0:
		if kopf != null and -kopf.rotation.z > amp * 0.45:
			_play("Eating")
		else:
			_play("Idle_2")
		ap.advance(_acc)
		_acc = 0.0
