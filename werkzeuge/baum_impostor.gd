extends SceneTree
## 3D-Bilder (Impostor) der Bäume für den MoveEye Sim (Grafik «Bäume fern», 21.12.2026): baut je Art einen Baum mit genau dem
## Code des Simulators (Stufe Hoch, Foto-Zweige) und fotografiert ihn orthogonal aus 8 Richtungen und 2 Höhen (0°, 40°), je in
## vier Durchgängen (alles / nur Blätter / nur Rinde / Normalen, nur Umgebungslicht). Schreibt Rohbilder nach <aus>/<art>_{alles,
## blatt,rinde,normal}.png und <aus>/<art>.json; werkzeuge/baum_impostor.py macht daraus texturen/baum_imp_<art>.webp,
## baum_imp_<art>_n.webp und texturen/baum_imp.json (Rahmen für scripts/baeume.gd).
##   cd simulator3d && HOME=<test-home> xvfb-run -a -s "-screen 0 1280x720x24" <godot> --rendering-driver opengl3 --path . \
##       -s "$PWD/../werkzeuge/baum_impostor.gd" -- --no-update --grafik lite [--aus /tmp/baum_imp] [--arten fichte,berg_fichte]
##   python3 werkzeuge/baum_impostor.py /tmp/baum_imp
## Jahreszeit: immer Sommer (Monat 7), egal an welchem Datum gebacken wird – die Laubbäume brauchen ihre Blätter im Bild;
## Herbst / Winter macht der Shader (baum_fern.gdshader «v_bare»: Blätter weg, dahinter die gebackene Rinde). Am 22.12.2026
## liefen sie ohne das im Dezember: 8 Arten waren auch im Sommer kahl. Eine kahle Krone bricht jetzt ab.
## Mit --kahl das Gegenteil: Winterbilder der Laubbäume (Monat 1, nur Äste) für baum_impostor.py --kahl (baeume.gd IMP_KAHL).
## Arten der Szenen wie werkzeuge/flora_fernbilder.gd (Startwert), dazu die Bergtal-Bäume aus bib_berg.gd («berg_…»).

const ARTEN := {"fichte": 4, "buche": 7, "hasel": 3, "kiefer": 5, "birke": 6, "eiche": 8, "tanne": 4, "laerche": 9, "ahorn": 11,
		"esche": 12, "obst": 13, "holunder": 14}
const BERG := {"berg_fichte": "spruce", "berg_laerche": "larch", "berg_arve": "arve", "berg_legfoehre": "pine_shrub"}
const NA := 8
const NE := 2
const ELEV := 40.0
const PX_H := 192

var main
var out := "/tmp/baum_imp/"
var only: Array = []
var kahl := false


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var i := args.find("--aus")
	if i >= 0:
		out = args[i + 1].trim_suffix("/") + "/"
	i = args.find("--arten")
	if i >= 0:
		only = Array(args[i + 1].split(","))
	kahl = args.has("--kahl")
	DirAccess.make_dir_recursive_absolute(out)
	root.disable_3d = true                                      # only the own SubViewport (much faster without a graphics card)
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func _frames(n: int) -> void:
	for k in range(n):
		await process_frame


func _shot(vp: SubViewport) -> Image:
	vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	await process_frame
	await process_frame
	await RenderingServer.frame_post_draw
	return vp.get_texture().get_image()


func _parts(holder: Node) -> Array:
	var out_l := []
	for n in holder.find_children("*", "GeometryInstance3D", true, false):
		out_l.append(n)
	return out_l


func _show(holder: Node, names: Array) -> void:
	for n in _parts(holder):
		var g := n as GeometryInstance3D
		if g.layers != 1 or not g.has_meta("flora_teil"):
			g.visible = false
			continue
		g.visible = names.has(str(g.get_meta("flora_teil")))


func _bake_n(holder: Node, on: bool) -> void:
	for n in _parts(holder):
		var g := n as GeometryInstance3D
		if g.has_meta("flora_teil") and g.material_override is ShaderMaterial:
			(g.material_override as ShaderMaterial).set_shader_parameter("bake_normal", 1.0 if on else 0.0)
			(g.material_override as ShaderMaterial).set_shader_parameter("bake_occ", 1.0)
			(g.material_override as ShaderMaterial).set_shader_parameter("fade_band", 0.0)
			(g.material_override as ShaderMaterial).set_shader_parameter("near_d", 10000.0)   # never the far switch


func _bounds(holder: Node) -> AABB:
	var bb := AABB()
	var first := true
	for n in _parts(holder):
		var g := n as GeometryInstance3D
		if not g.has_meta("flora_teil") or not str(g.get_meta("flora_teil")) in ["rinde", "baum_karten"]:
			continue
		var a: AABB
		if g is MultiMeshInstance3D:
			a = (g as MultiMeshInstance3D).multimesh.get_aabb()
		elif g is MeshInstance3D:
			a = (g as MeshInstance3D).mesh.get_aabb()
		else:
			continue
		a = g.transform * a
		bb = a if first else bb.merge(a)
		first = false
	return bb


func _env(vp: SubViewport) -> void:
	var we := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_CLEAR_COLOR
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(1, 1, 1)
	env.ambient_light_energy = 1.0
	env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	we.environment = env
	vp.add_child(we)


func _run() -> void:
	await process_frame
	main.season = "1" if kahl else "7"                                          # summer: full crowns (jahreszeiten.gd: bare = 0, no blossom)
	main._sun_cache = [-1.0, Vector2.ZERO]
	await create_timer(3.0).timeout
	var Flora = load("res://scripts/flora.gd")
	var Baeume = load("res://scripts/baeume.gd")
	var Veg = load("res://scripts/vegetation.gd")
	var BibBerg = load("res://scripts/bib_berg.gd")
	Flora.modus = "hoch"
	Baeume.bake = true
	load("res://scripts/quality.gd").set_lite(false)            # started with --grafik lite (less memory), the trees as on Hoch
	main.wind = 0.0
	for fm in main.foliage_mats:
		fm.set_shader_parameter("wind", 0.0)
	var sc = main.scenes
	var old_root: Node3D = sc.root
	var info := {}
	var all := ARTEN.keys()
	all.append_array(BERG.keys())
	for art: String in all:
		if not only.is_empty() and not only.has(art):
			continue
		var vp := SubViewport.new()
		vp.size = Vector2i(64, 64)
		vp.own_world_3d = true
		vp.transparent_bg = true
		vp.msaa_3d = Viewport.MSAA_4X
		vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
		root.add_child(vp)
		_env(vp)
		var holder := Node3D.new()
		vp.add_child(holder)
		sc.root = holder
		var crown_col := Color(0.2, 0.4, 0.15)
		var rinde_art: String = art
		if BERG.has(art):
			var kind: String = BERG[art]
			var bib = BibBerg.new(main, sc, holder, Transform3D())
			Flora.bib(bib, kind, [[Vector3.ZERO, 0.0, 1.0]], {"season": "sommer"})
			var d: Dictionary = bib.make(kind, {"season": "sommer"})
			for part in d["p"]:
				if str(part[0]) in ["k", "s"]:
					crown_col = Color("#" + str(part[7]))
					break
			rinde_art = {"spruce": "fichte", "larch": "laerche", "arve": "arve", "pine_shrub": "legfoehre"}[kind]
		else:
			sc.rng.seed = int(ARTEN[art])
			Baeume.force = art
			match art:
				"fichte", "tanne", "laerche":
					sc.tree(holder, Vector3.ZERO, 1.0, 1)
				"buche", "ahorn", "esche":
					sc.tree(holder, Vector3.ZERO, 1.0, 0)
				"hasel":
					Veg.bush(sc, holder, Vector3.ZERO, "hasel", 1.0)
				"holunder":
					Veg.bush(sc, holder, Vector3.ZERO, "beeren", 1.0)
				_:
					Veg.tree(sc, holder, Vector3.ZERO, art, 1.0)
			Baeume.force = ""
		await _frames(3)                                           # Flora flushes on the next frame
		var last: Dictionary = Baeume.last
		if last.has("crown") and last["crown"] != null:
			var cv = last["crown"].get_shader_parameter("color")
			if cv != null:
				crown_col = cv
			var bare = last["crown"].get_shader_parameter("bare")
			if (float(bare) if bare != null else 0.0) != (1.0 if kahl else 0.0):
				printerr("SCRIPT ERROR: baum_impostor: %s hat bare %s, gewünscht %s - Jahreszeit prüfen" % [art, bare, "kahl" if kahl else "belaubt"])
				quit(1)
				return
		_bake_n(holder, false)
		var foot := Vector3.ZERO
		var bb := _bounds(holder)
		var w2 := 0.0
		for c in [bb.position, bb.end, Vector3(bb.position.x, 0, bb.end.z), Vector3(bb.end.x, 0, bb.position.z)]:
			w2 = maxf(w2, maxf(absf(c.x - foot.x), absf(c.z - foot.z)))
		var top := bb.end.y - foot.y
		var bot := minf(0.0, bb.position.y - foot.y)
		var mid := (top + bot) * 0.5
		var half := maxf((top - bot) * 0.5, (top - bot) * 0.5 * cos(deg_to_rad(ELEV)) + w2 * sin(deg_to_rad(ELEV))) * 1.03
		var hf := half * 2.0
		var wf := w2 * 2.0 * 1.04
		var fw := maxi(48, int(round(PX_H * wf / hf / 4.0)) * 4)
		wf = hf * fw / PX_H                                        # exactly the pixels
		vp.size = Vector2i(fw, PX_H)
		var cam := Camera3D.new()
		cam.projection = Camera3D.PROJECTION_ORTHOGONAL
		cam.size = hf
		cam.keep_aspect = Camera3D.KEEP_HEIGHT
		cam.cull_mask = 1
		cam.near = 1.0
		cam.far = 200.0
		vp.add_child(cam)
		cam.current = true
		var ctr := foot + Vector3(0, mid, 0)
		var atl := {}
		for nm in ["alles", "blatt", "rinde", "normal"]:
			atl[nm] = Image.create(fw * NA, PX_H * NE, false, Image.FORMAT_RGBA8)
		for r in range(NE):
			for i in range(NA):
				var phi := TAU * i / NA
				var e := deg_to_rad(ELEV * r)
				var dirv := Vector3(sin(phi) * cos(e), sin(e), cos(phi) * cos(e))
				cam.look_at_from_position(ctr + dirv * 40.0, ctr, Vector3.UP)
				var dst := Vector2i(i * fw, r * PX_H)
				_bake_n(holder, false)
				_show(holder, ["rinde", "baum_karten"])
				var ia := await _shot(vp)
				atl["alles"].blit_rect(ia.duplicate(), Rect2i(0, 0, fw, PX_H), dst)
				_show(holder, ["baum_karten"])
				var ib := await _shot(vp)
				atl["blatt"].blit_rect(ib, Rect2i(0, 0, fw, PX_H), dst)
				_show(holder, ["rinde"])
				var ic := await _shot(vp)
				atl["rinde"].blit_rect(ic, Rect2i(0, 0, fw, PX_H), dst)
				_bake_n(holder, true)
				_show(holder, ["rinde", "baum_karten"])
				var nn := await _shot(vp)
				atl["normal"].blit_rect(nn, Rect2i(0, 0, fw, PX_H), dst)
		for nm in atl:
			atl[nm].save_png(out + "%s_%s.png" % [art, nm])
		var bc: Color = Baeume.RINDE.get(rinde_art, Baeume.RINDE["fichte"])
		info[art] = {"w": snappedf(wf, 0.001), "h": snappedf(hf, 0.001), "mid": snappedf(mid, 0.001), "baum_h": snappedf(float(last.get("h", top)), 0.001),
				"px": PX_H, "fw": fw, "na": NA, "ne": NE, "elev": ELEV, "crown": [crown_col.r, crown_col.g, crown_col.b],
				"bark": [bc.r, bc.g, bc.b]}
		print("IMP ", art, " ", info[art])
		var fi := FileAccess.open(out + "%s.json" % art, FileAccess.WRITE)      # per species: a stopped run keeps what is done
		fi.store_string(JSON.stringify(info[art]))
		fi.close()
		for ch in holder.get_children():
			ch.free()
		vp.queue_free()
		await _frames(2)
	sc.root = old_root
	print("IMP fertig")
	quit(0)
