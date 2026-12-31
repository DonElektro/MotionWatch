extends Node3D
## F5 «Figuren-Paket» (31.10.2026): Menschen aus einem nachladbaren Paket (Quaternius, CC0) mit echtem Skelett und
## echten Bewegungen (Gehen, Joggen, Rennen, Schleichen, Stehen, Sitzen, Telefonieren, Tragen) statt der Figur aus Ringen.
## The pack is NOT in the simulator ZIP: a small ZIP (figuren_v1.zip, ~4 MB, werkzeuge/figuren_paket.py) next to the .exe,
## in user:// (button «Figuren-Paket laden», System → Grafik) or in simulator3d/pakete/ (tests from the repository).
## Without the pack, on Lite and on Grafik «einfach» nothing changes: figur.gd (rings) or the old shapes (actor.gd).
##
## actor.gd stays the one place for the behaviour: it moves its joints (hips, torso, head, legs, arms) and its variables
## (cur_speed, crouch, prone, emote, carry, phone_out, idle_kind …) as before. Here, every frame (sync, like figur.gd):
##   * a clip is chosen from that state and played at the speed of the steps (no sliding feet),
##   * where there is no clip (crawling, on the bike / e-scooter, hands up, waving, door handle, pram …) the joints of
##     actor.gd are copied onto the bones (retarget: the turn of the joint × the bone in a standing reference pose),
##   * the head looks where actor.gd turns its head, things on the joints (hood, cap, backpack, lamp, umbrella, stick)
##     ride on the bones, the box of the pose is written for the training pictures (like figur.gd).
## Same interface as figur.gd: build(actor, p), sync(dt), recolour(jacket, trousers), mi / th.

const Laden = preload("res://scripts/laden.gd")       # der Herzschlag beim Laden (Nr. sim-59)
const T = preload("res://scripts/i18n.gd")
const Waerme = preload("res://scripts/waerme.gd")
const PACK := "figuren_v1.zip"
const PACK_URL := "https://raw.githubusercontent.com/DonElektro/MotionWatch/main/simulator3d/pakete/figuren_v1.zip"
const PACK_SIZE := 3817330
const PACK_SHA := "b9a602ccef2deb292ba4773b6221cf263cda29929cf6eec847247bb350834b4b"
const MANNEQUIN_PELVIS := 0.9167          # height of the pelvis in the animation files (rest)
# clips: [name, speed of the steps in m/s at speed_scale 1 (0 = stands)]
const CLIP_SPEED := {"Walk_Loop": 1.15, "Jog_Fwd_Loop": 3.4, "Sprint_Loop": 6.0, "Crouch_Fwd_Loop": 0.7, "Walk_Carry_Loop": 1.05,
		"Walk_Formal_Loop": 1.15}
const CHAINS := ["root", "pelvis", "spine_01", "spine_02", "spine_03", "neck_01", "Head", "clavicle_l", "upperarm_l", "lowerarm_l",
		"hand_l", "clavicle_r", "upperarm_r", "lowerarm_r", "hand_r", "thigh_l", "calf_l", "foot_l", "thigh_r", "calf_r", "foot_r"]
# Kriechende (31.10.2026): the Idle pose is no neutral pose - thighs 16-25°, a calf 20°, neck / head 13-21° off the
# straight limbs of actor.gd (joints at 0). Lying, that bowed the head into the ground and lifted a foot ~0.3 m.
# _reference() measures each segment (bone -> child, Head: its own axis) and straightens it once for the joints.
const STRAIGHT := {"pelvis": ["spine_01", 1.0], "spine_01": ["spine_03", 1.0], "Head": ["", 1.0],
		"thigh_l": ["calf_l", -1.0], "calf_l": ["foot_l", -1.0], "thigh_r": ["calf_r", -1.0], "calf_r": ["foot_r", -1.0],
		"upperarm_l": ["lowerarm_l", -1.0], "lowerarm_l": ["hand_l", -1.0], "upperarm_r": ["lowerarm_r", -1.0], "lowerarm_r": ["hand_r", -1.0]}
# «Kleidung nach Jahreszeit» (kleidung.gd, 31.10.2026): the pack has only long clothes (trousers, long sleeves, boots), but
# the body under them (Superhero_*, from kopf_*.glb) is a little bigger than the clothes of the women - its bare legs, hips
# and arms showed through the trousers. Now the body keeps only the head and the neck (_cut_body). Short clothes (summer,
# kleidung.gd «gemischt») are made from the long ones: the triangles of the trousers below SHORTS_Y, of the boots above
# ANKLE_Y and of the sleeves beyond SLEEVE_X become bare skin (own surface «Bare_*», warm in the thermal picture).
# Heights in the rest pose of the pack (T-pose, metres, figures ~1.77-1.81 m): knee ~0.5, ankle ~0.1, shoulder |x| ~0.17,
# elbow |x| ~0.47 (measured from the meshes, 31.10.2026).
const SHORTS_Y := 0.60                   # hem of the shorts (a hand above the knee)
const ANKLE_Y := 0.13                    # above this the boots become bare legs (low shoes)
const SLEEVE_X := 0.33                   # hem of the short sleeves (T-pose)
static var _cut := {}                    # "mesh id|kind" -> ArrayMesh (made once, shared by all figures)
const ARM_BONES := ["clavicle_l", "upperarm_l", "lowerarm_l", "hand_l", "clavicle_r", "upperarm_r", "lowerarm_r", "hand_r"]

static var setting := "auto"             # «Figuren»: auto (pack if there) | paket (same, tells when missing) | eigen (never)
static var mode := ""                    # tests: "" | "an" | "aus"
static var _st := {}                     # the loaded pack: man, scenes {file: PackedScene}, libs {sex: AnimationLibrary}
static var _tried := ""                  # path tried last ("" = not yet)
static var last_error := ""
static var cost_us := 0
static var cost_n := 0

var a                                    # the actor
var root3: Node3D                        # the model (turned to -z)
var skel: Skeleton3D
var ap: AnimationPlayer
var mi: MeshInstance3D                   # the main visible mesh (pose_parts) - like figur.gd
var th: MeshInstance3D
var meshes: Array = []                   # visible MeshInstance3D
var twins: Array = []                    # thermal twins (layer 2)
var sex := "m"
var outfit := ""
var clip := ""
var _bi := {}                            # bone name -> index
var _ref_local := {}                     # bone -> local rotation in the standing reference pose (Idle, t = 0)
var _ref_body := {}                      # bone -> rotation in the space of body_root (reference pose)
var _ref_fix := {}                       # bone -> swing (body space): segment in the Idle pose -> straight like actor.gd
var _ref_pelvis := Vector3.ZERO
var _K := Basis()                        # skeleton -> body_root (rotation only)
var _Ki := Basis()
var _w_full := 0.0                       # 0 = clip, 1 = all bones from the joints of actor.gd
var _w_arm := [0.0, 0.0]
var _boxes: Array = []                   # bone -> AABB (bone space)
var _mats := {}                          # tint key -> [StandardMaterial3D …]
var _hair_c := Color.BLACK
var _attached := false
var _n := 0


# ---- the pack --------------------------------------------------------------------------------------------------------
static func pack_paths() -> Array:
	var out := []
	var exe_dir := OS.get_executable_path().get_base_dir()
	out.append(exe_dir.path_join(PACK))
	out.append(exe_dir.path_join("figuren").path_join(PACK))
	out.append(ProjectSettings.globalize_path("user://" + PACK))
	out.append(ProjectSettings.globalize_path("res://").path_join("pakete").path_join(PACK))    # tests from the repository
	return out


static func pack_path() -> String:
	for p in pack_paths():
		if FileAccess.file_exists(p):
			return p
	return ""


static func wanted(main) -> bool:
	"""a figure from the pack? (actor.gd asks this before building the figure with a skeleton)"""
	load_setting()
	if mode == "aus" or (mode == "" and setting == "eigen"):
		return false
	if mode != "an":
		var Quality = load("res://scripts/quality.gd")
		if Quality.lite() or str(main.quality) == "simple":
			return false
	return ensure_loaded()


static func ensure_loaded() -> bool:
	if not _st.is_empty():
		return true
	var p := pack_path()
	if p == "" or p == _tried:
		return false
	_tried = p
	var t0 := Time.get_ticks_msec()
	var zr := ZIPReader.new()
	if zr.open(p) != OK:
		last_error = "Paket lässt sich nicht öffnen: " + p
		push_warning(last_error)
		return false
	var man = JSON.parse_string(zr.read_file("figuren.json").get_string_from_utf8())
	if typeof(man) != TYPE_DICTIONARY or int(man.get("version", 0)) < 1:
		last_error = "figuren.json fehlt oder ist kaputt"
		zr.close()
		return false
	var scenes := {}
	var files := []
	for grp in ["kleider", "haare"]:
		for k in man[grp]:
			files.append(str(man[grp][k]["file"]))
	for k in man["koepfe"]:
		files.append(str(man["koepfe"][k]))
	for f in files:
		var n := _gen(zr.read_file(f))
		if n == null:
			last_error = "Datei im Paket kaputt: " + f
			zr.close()
			return false
		var ps := PackedScene.new()
		ps.pack(n)
		n.free()
		scenes[f] = ps
	# animations: the tracks onto «Skeleton3D:bone», the way of the pelvis to the height of each body (man / woman)
	var libs := _libs_from(zr, man)
	zr.close()
	_st = {"man": man, "scenes": scenes, "libs": libs, "path": p}
	print("Figuren-Paket: %s geladen (%d Teile, %d Bewegungen, %d ms)" % [p, scenes.size(), (libs.get("m", AnimationLibrary.new()) as AnimationLibrary).get_animation_list().size(), Time.get_ticks_msec() - t0])
	last_error = ""
	return true


static var _clips := {}                  # «Figuren menschlicher»: the clips only (from menschen_v1.zip, figur_mensch.gd)


static func clip_libs() -> Dictionary:
	"""the animation libraries (sex -> AnimationLibrary): from this pack, else from the Menschen-Paket"""
	if not _st.is_empty():
		return _st["libs"]
	return _clips.get("libs", {})


static func load_clips(p: String, manifest: String) -> bool:
	"""only the clips (anim_*.glb) of a ZIP with the same «anims» table (figur_mensch.gd: menschen_v1.zip)"""
	if not _st.is_empty() or not _clips.is_empty():
		return true
	var zr := ZIPReader.new()
	if zr.open(p) != OK:
		return false
	var man = JSON.parse_string(zr.read_file(manifest).get_string_from_utf8())
	if typeof(man) != TYPE_DICTIONARY or not man.has("anims"):
		zr.close()
		return false
	var libs := _libs_from(zr, man)
	zr.close()
	if libs.is_empty():
		return false
	_clips = {"libs": libs, "path": p}
	return true


static func _libs_from(zr: ZIPReader, man: Dictionary) -> Dictionary:
	var base := AnimationLibrary.new()
	var done := {}
	for nm in man["anims"]:
		var f := str(man["anims"][nm])
		if done.has(f):
			continue
		done[f] = true
		var an := _gen(zr.read_file(f))
		if an == null:
			continue
		var ap0: AnimationPlayer = an.find_child("AnimationPlayer", true, false)
		if ap0 != null:
			for n2 in ap0.get_animation_list():
				var A: Animation = ap0.get_animation(n2).duplicate(true)
				for t in range(A.get_track_count() - 1, -1, -1):
					var tp := A.track_get_path(t)
					var bone := str(tp.get_name(tp.get_name_count() - 1)) if tp.get_subname_count() == 0 else str(tp.get_subname(0))
					if bone == "root":
						A.remove_track(t)                       # facing and place: actor.gd
						continue
					A.track_set_path(t, NodePath("Skeleton3D:" + bone))
				base.add_animation(n2, A)
		an.free()
	var libs := {}
	if base.get_animation_list().is_empty():
		return libs
	for sx in ["m", "f"]:
		var hp := 0.9491 if sx == "m" else 0.9318              # rest height of the pelvis of the bodies of the pack
		var lib := AnimationLibrary.new()
		for n3 in base.get_animation_list():
			var A2: Animation = base.get_animation(n3).duplicate(true)
			for t in range(A2.get_track_count()):
				if A2.track_get_type(t) == Animation.TYPE_POSITION_3D:
					for k in range(A2.track_get_key_count(t)):
						A2.track_set_key_value(t, k, (A2.track_get_key_value(t, k) as Vector3) * (hp / MANNEQUIN_PELVIS))
			if n3.ends_with("_Loop"):
				A2.loop_mode = Animation.LOOP_LINEAR
			lib.add_animation(n3, A2)
		libs[sx] = lib
	return libs


static func _gen(bytes: PackedByteArray) -> Node:
	if bytes.is_empty():
		return null
	var doc := GLTFDocument.new()
	var st := GLTFState.new()
	if doc.append_from_buffer(bytes, "", st) != OK:
		return null
	return doc.generate_scene(st)


static func info() -> Dictionary:
	return {"setting": setting, "mode": mode, "loaded": not _st.is_empty(), "path": _st.get("path", pack_path()),
			"error": last_error, "sync_us": snappedf(float(cost_us) / maxf(1.0, cost_n), 0.1)}


static func reset() -> void:
	"""a new pack was put in place: load it again with the next figure"""
	_st = {}
	_tried = ""
	_cut = {}


# ---- building --------------------------------------------------------------------------------------------------------
static func _inst(f: String) -> Node:
	var ps: PackedScene = _st["scenes"].get(f, null)
	return ps.instantiate() if ps != null else null


static func _skel_of(n: Node) -> Skeleton3D:
	return n.find_child("Skeleton3D", true, false) as Skeleton3D if not (n is Skeleton3D) else n


func build(actor, p: Dictionary) -> void:
	a = actor
	name = "figur"
	var man: Dictionary = _st["man"]
	var v: String = a.variant
	var kid: bool = v == "child"
	sex = "f" if randf() < (0.45 if not v in ["police", "burglar", "courier"] else 0.25) else "m"
	var fest: bool = bool(p.get("fest", false))                    # the hero of the story (kit_figur.gd): not by chance
	if fest:
		sex = str(p["sex"])
	var hooded: bool = v == "burglar"                              # the hood of the ranger only for the burglar
	var warm: bool = str(p.get("stufe", "")) == "warm"                   # Winter: the ranger (jacket, belts) more often
	var kl := "ranger" if (hooded or (v in ["", "elderly"] and randf() < (0.5 if warm else 0.25))) else "peasant"
	outfit = "kleid_%s_%s" % [sex, kl]
	if not man["kleider"].has(outfit):
		outfit = man["kleider"].keys()[0]
	root3 = _inst(str(man["kleider"][outfit]["file"]))
	add_child(root3)
	root3.rotation.y = PI                                         # the model looks to +z, actor.gd to -z
	skel = _skel_of(root3)
	skel.name = "Skeleton3D"
	for i in range(skel.get_bone_count()):
		_bi[skel.get_bone_name(i)] = i
	_take(str(man["koepfe"].get(sex, man["koepfe"].values()[0])), false)
	if kl != "ranger" or not hooded:
		var hs := []
		for h in man["haare"]:
			if str(man["haare"][h].get("sex", "m")) == sex and (h != "haar_bart" or randf() < 0.3):
				hs.append(h)
		if fest and man["haare"].has("haar_" + str(p.get("haar", ""))):
			hs = ["haar_" + str(p["haar"])]
		if not hs.is_empty():
			_take(str(man["haare"][hs[randi() % hs.size()]]["file"]), true)
	if kl == "ranger" and not hooded:
		for c in skel.get_children():
			if c is MeshInstance3D and str(c.name).contains("Hood"):
				skel.remove_child(c)
				c.free()
	ap = AnimationPlayer.new()
	root3.add_child(ap)
	ap.root_node = ap.get_path_to(skel.get_parent())
	ap.add_animation_library("", _st["libs"][sex])
	ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	ap.playback_default_blend_time = 0.25
	_reference()
	Laden.puls()
	_clothes(p)
	Laden.puls()
	_dress(p)
	Laden.puls()
	_thermal(p)
	_bone_boxes()
	_play("Idle_Loop", 0.0, 1.0)
	ap.seek(randf() * 2.0, true)
	sync(0.0)


func _take(f: String, hair: bool) -> void:
	"""the meshes of another file of the pack onto this skeleton (same bones, same order)"""
	Laden.puls()
	var n := _inst(f)
	if n == null:
		return
	var s := _skel_of(n)
	for c in s.get_children():
		if c is MeshInstance3D:
			s.remove_child(c)
			c.owner = null
			skel.add_child(c)
			c.skeleton = NodePath("..")
			if hair:
				c.set_meta("hair", true)
	n.free()


func _reference() -> void:
	"""the standing pose (Idle, first frame) = the pose of actor.gd with all joints at 0"""
	ap.play("Idle_Loop")
	ap.seek(0.0, true)
	var xf: Transform3D = (root3.transform * skel.get_parent().transform * skel.transform)
	_K = xf.basis.orthonormalized()
	_Ki = _K.inverse()
	var glob := {}
	for b in CHAINS:
		if not _bi.has(b):
			continue
		var i: int = _bi[b]
		var q := skel.get_bone_pose_rotation(i)
		_ref_local[b] = q
		var pi_ := skel.get_bone_parent(i)
		var pq: Quaternion = glob.get(skel.get_bone_name(pi_), _parent_global(pi_)) if pi_ >= 0 else Quaternion.IDENTITY
		glob[b] = pq * q
		_ref_body[b] = Quaternion(_K) * (glob[b] as Quaternion)
	if _bi.has("pelvis"):
		_ref_pelvis = skel.get_bone_pose_position(_bi["pelvis"])
	for b in STRAIGHT:
		if not _bi.has(b) or not _ref_body.has(b):
			continue
		var cn: String = STRAIGHT[b][0]
		var d: Vector3
		if cn == "":
			d = (_ref_body[b] as Quaternion) * Vector3.UP                 # the head: along its bone
		elif _bi.has(cn):
			d = _K * (skel.get_bone_global_pose(_bi[cn]).origin - skel.get_bone_global_pose(_bi[b]).origin)
		else:
			continue
		var want := Vector3(0.0, float(STRAIGHT[b][1]), 0.0)
		if d.length() < 0.001 or d.normalized().dot(want) < 0.5:          # more than 60° off: not a limb - leave it
			continue
		_ref_fix[b] = Quaternion(d.normalized(), want)


func _parent_global(i: int) -> Quaternion:
	var q := Quaternion.IDENTITY
	while i >= 0:
		q = skel.get_bone_pose_rotation(i) * q
		i = skel.get_bone_parent(i)
	return q


func _dress(p: Dictionary) -> void:
	"""colours of actor.gd: jacket (body, sleeves, hood), trousers, shoes, skin, hair - the textures of the clothes are grey"""
	var skin: Color = p.get("skin", Color(0.85, 0.66, 0.55))
	_hair_c = p.get("hair", Color(0.3, 0.2, 0.1))
	var skin_k: Color = Color(skin.r / 0.85, skin.g / 0.66, skin.b / 0.55)
	for m in skel.get_children():
		if not (m is MeshInstance3D):
			continue
		var mi3 := m as MeshInstance3D
		mi3.layers = 1
		meshes.append(mi3)
		var nm := str(mi3.name)
		for si in range(mi3.mesh.get_surface_count()):
			var src = mi3.mesh.surface_get_material(si)
			if not (src is StandardMaterial3D):
				continue
			var mt: StandardMaterial3D = (src as StandardMaterial3D).duplicate()
			mt.metallic_specular = 0.18                                  # «Figuren matt» (Idee #45): kaum Glanz
			mt.rim_enabled = false
			var mn := str(src.resource_name)
			var key := "skin"
			if mn.begins_with("Bare"):                                    # kleidung.gd: bare legs / arms (short clothes)
				mt.albedo_color = skin
				mt.roughness = 0.78
			elif mn.contains("Hair"):
				key = "hair"
				mt.albedo_color = _hair_c.lightened(0.1)
				mt.roughness = 0.75
			elif mn.contains("Eye"):
				key = "eye"
			elif mn.contains("Regular") or mn.contains("Superhero"):
				mt.albedo_color = Color(clampf(skin_k.r, 0.4, 1.15), clampf(skin_k.g, 0.4, 1.15), clampf(skin_k.b, 0.4, 1.15))
				mt.roughness = 0.78
			else:
				key = "trousers" if nm.contains("Legs") else ("shoe" if nm.contains("Feet") else ("belt" if nm.contains("Belt") else "jacket"))
				var c: Color = p.get(key, Color(0.3, 0.3, 0.3)) if key != "belt" else Color(0.25, 0.17, 0.1)
				mt.albedo_color = c * 1.25
				mt.roughness = 0.97 if key != "shoe" else 0.85
			mi3.set_surface_override_material(si, mt)
			if not _mats.has(key):
				_mats[key] = []
			_mats[key].append(mt)
	mi = meshes[0] if not meshes.is_empty() else null
	for m2 in meshes:
		if str(m2.name).contains("Body"):
			mi = m2


func _thermal(p: Dictionary) -> void:
	"""the twin for the thermal camera: skin warm, clothes as warm as actor.gd says, hair cooler"""
	var ct: float = p.get("cloth_t", 26.0)
	var main = a.main
	var amb: float = float(main.ambient)
	var act: bool = p.get("active", false)
	var gloves: bool = p.get("gloves", false)
	var real: bool = main.simreal != null and main.simreal.th_real
	for m in meshes:
		var t := MeshInstance3D.new()
		t.mesh = m.mesh
		t.skin = m.skin
		t.layers = 2
		t.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		skel.add_child(t)
		t.skeleton = NodePath("..")
		t.transform = m.transform
		for si in range(m.mesh.get_surface_count()):
			var src = m.mesh.surface_get_material(si)
			var mn := str(src.resource_name) if src != null else ""
			var temp := ct
			if mn == "Bare_Leg":                                         # bare skin is warmer than clothes (waerme.gd)
				temp = Waerme.skin("leg", amb, act)
			elif mn == "Bare_Arm":
				temp = Waerme.skin("arm", amb, act)
			elif mn.contains("Hair"):
				temp = 30.0 if not gloves else 27.0
			elif mn.contains("Eye"):
				temp = 34.5
			elif mn.contains("Superhero"):                               # the body: head and neck only (_cut_body)
				temp = Waerme.skin("face", amb, act) if real else 34.5
			elif mn.contains("Regular"):                                 # hands (and forearms of some outfits)
				temp = (Waerme.skin("hand", amb, act) if real else 32.0) if not gloves else 24.0
			t.set_surface_override_material(si, main.tmat_fixed(temp))
		twins.append(t)
	th = twins[meshes.find(mi)] if mi != null and not twins.is_empty() else null


func _clothes(p: Dictionary) -> void:
	"""kleidung.gd: the body under the clothes away (head and neck stay); short trousers / sleeves from the long ones"""
	var shorts: bool = p.get("shorts", false)
	var short_sl: bool = p.get("short_sleeves", false)
	for c in skel.get_children():
		if not (c is MeshInstance3D) or (c as MeshInstance3D).mesh == null:
			continue
		var m3 := c as MeshInstance3D
		var nm := str(m3.name)
		var body := false
		for si in range(m3.mesh.get_surface_count()):
			var mt = m3.mesh.surface_get_material(si)
			if mt != null and str(mt.resource_name).contains("Superhero"):
				body = true
		if body:
			m3.mesh = _cut_mesh(m3.mesh, "body")
		elif shorts and nm.contains("Legs"):
			m3.mesh = _cut_mesh(m3.mesh, "legs")
		elif shorts and nm.contains("Feet"):
			m3.mesh = _cut_mesh(m3.mesh, "feet")
		elif short_sl and nm.contains("Bracer"):
			m3.visible = false                                         # no bracers on bare forearms
			skel.remove_child(m3)
			m3.queue_free()
		elif short_sl and nm.contains("Arms"):
			m3.mesh = _cut_mesh(m3.mesh, "arms")


static func _cut_mesh(src: Mesh, kind: String) -> Mesh:
	"""a copy of the mesh with the triangles split: body = only head and neck; legs / feet / arms = the bare part as an
	own surface «Bare_Leg» / «Bare_Arm» (same vertices, bones and weights - only the index lists differ)"""
	var key := "%d|%s" % [src.get_instance_id(), kind]
	if _cut.has(key):
		return _cut[key]
	var out := ArrayMesh.new()
	if src is ArrayMesh:
		out.blend_shape_mode = (src as ArrayMesh).blend_shape_mode
	var nbs: int = src.get_blend_shape_count()
	if src is ArrayMesh:
		for b in range(nbs):
			out.add_blend_shape((src as ArrayMesh).get_blend_shape_name(b))
	var neck := _neck_y(src) if kind == "body" else 0.0
	var bare_mat := StandardMaterial3D.new()
	bare_mat.resource_name = "Bare_Arm" if kind == "arms" else "Bare_Leg"
	for si in range(src.get_surface_count()):
		var arr: Array = src.surface_get_arrays(si)
		var mat: Material = src.surface_get_material(si)
		var V: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
		var I = arr[Mesh.ARRAY_INDEX]
		if I == null or (I as PackedInt32Array).is_empty():
			I = PackedInt32Array(range(V.size()))
		var skin_surf: bool = mat != null and str(mat.resource_name).contains("Regular")    # already skin: leave it
		var keep := PackedInt32Array()
		var bare := PackedInt32Array()
		for t in range(0, I.size() - 2, 3):
			var a0: Vector3 = V[I[t]]
			var a1: Vector3 = V[I[t + 1]]
			var a2: Vector3 = V[I[t + 2]]
			var is_bare := false
			match kind:
				"body":
					is_bare = minf(a0.y, minf(a1.y, a2.y)) < neck              # below the neck: away (under the clothes)
				"legs":
					is_bare = maxf(a0.y, maxf(a1.y, a2.y)) < SHORTS_Y
				"feet":
					is_bare = minf(a0.y, minf(a1.y, a2.y)) > ANKLE_Y
				"arms":
					is_bare = minf(absf(a0.x), minf(absf(a1.x), absf(a2.x))) > SLEEVE_X
			if is_bare and not skin_surf:
				bare.append_array([I[t], I[t + 1], I[t + 2]])
			else:
				keep.append_array([I[t], I[t + 1], I[t + 2]])
		var W = arr[Mesh.ARRAY_WEIGHTS]
		var flags := 0
		if W != null and V.size() > 0 and (W as PackedFloat32Array).size() >= V.size() * 8:
			flags = Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS
		var bsa: Array = src.surface_get_blend_shape_arrays(si) if nbs > 0 else []
		for part in [[keep, mat], [bare, null if kind == "body" else bare_mat]]:
			var idx: PackedInt32Array = part[0]
			if idx.is_empty() or (kind == "body" and part[1] == null):
				continue
			var a2r := arr.duplicate()
			a2r[Mesh.ARRAY_INDEX] = idx
			out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a2r, bsa, {}, flags)
			out.surface_set_material(out.get_surface_count() - 1, part[1])
	_cut[key] = out
	return out


static func _neck_y(src: Mesh) -> float:
	"""the narrowest place between the shoulders and the head (rest pose) minus 4 cm: there the body is cut"""
	var w := {}
	for si in range(src.get_surface_count()):
		var V: PackedVector3Array = src.surface_get_arrays(si)[Mesh.ARRAY_VERTEX]
		for v in V:
			if v.y < 1.38 or v.y > 1.72 or absf(v.x) > 0.3:
				continue
			var b := int((v.y - 1.38) / 0.02)
			w[b] = maxf(float(w.get(b, 0.0)), absf(v.x))
	var best := 1.5
	var bw := 9.0
	for b in w:
		if float(w[b]) < bw:
			bw = float(w[b])
			best = 1.38 + (int(b) + 0.5) * 0.02
	return best - 0.04


func _bone_boxes() -> void:
	"""the box of every bone (bone space at rest) from the vertices of the meshes - for the box of the pose"""
	_boxes.resize(skel.get_bone_count())
	for m in meshes:
		var sk: Skin = m.skin
		if sk == null or m.mesh == null:
			continue
		var binds := {}
		for bi in range(sk.get_bind_count()):
			var bn := sk.get_bind_name(bi)
			var idx: int = skel.find_bone(bn) if bn != "" else sk.get_bind_bone(bi)
			binds[bi] = [idx, sk.get_bind_pose(bi)]
		for si in range(m.mesh.get_surface_count()):
			var arr: Array = m.mesh.surface_get_arrays(si)
			var V: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
			var B = arr[Mesh.ARRAY_BONES]
			var W = arr[Mesh.ARRAY_WEIGHTS]
			if B == null or W == null or V.is_empty():
				continue
			var nb: int = B.size() / V.size()
			for vi in range(0, V.size(), 3):                 # every third vertex is enough for a box
				var best := 0
				for j in range(1, nb):
					if W[vi * nb + j] > W[vi * nb + best]:
						best = j
				var bb = binds.get(int(B[vi * nb + best]), null)
				if bb == null or int(bb[0]) < 0:
					continue
				var lp: Vector3 = (bb[1] as Transform3D) * V[vi]
				var bi2: int = bb[0]
				_boxes[bi2] = AABB(lp, Vector3.ZERO) if _boxes[bi2] == null else (_boxes[bi2] as AABB).expand(lp)


func recolour(jacket, trousers) -> void:
	"""vielfalt.gd: new clothes for the training pictures"""
	if jacket != null:
		for mt in _mats.get("jacket", []):
			mt.albedo_color = (jacket as Color) * 1.25
	if trousers != null:
		for mt in _mats.get("trousers", []):
			mt.albedo_color = (trousers as Color) * 1.25


# ---- every frame -----------------------------------------------------------------------------------------------------
func _play(n: String, blend: float, spd: float) -> void:
	if not ap.has_animation(n):
		n = "Idle_Loop"
	if n != clip:
		clip = n
		ap.play(n, blend)
	ap.speed_scale = spd


func _choose(now: float) -> Array:
	"""clip, speed scale, weight «all from the joints», weight of the arms from the joints [left, right]"""
	var spd: float = a.cur_speed
	var v: String = a.variant
	var pr: float = clampf(a.prone, 0.0, 1.0)
	var cr: float = clampf(a.crouch, 0.0, 1.0)
	var idle: String = a.idle_kind if now < a.idle_until else ""
	var em: String = a.emote if now < a.emote_until else ""
	var arms := [0.0, 0.0]
	if v in ["cyclist", "escooter", "wheelchair"] or pr > 0.35 or a.stars != null or idle == "bend" or a.anim_voll:
		return ["Idle_Loop", 1.0, 1.0, arms]
	var c := "Idle_Loop"
	var k := 1.0
	var sitting: bool = (now < a.wait_until and cr > 0.4 and cr < 0.85 and spd < 0.15) or (idle in ["sit", "sitdrink"] and spd < 0.15)
	if idle == "tie" and spd < 0.15 and ap.has_animation("Crouch_Idle_Loop"):
		return ["Crouch_Idle_Loop", 1.0, 0.0, [1.0, 1.0]]          # Statisten: tying a shoe - crouched, the hands from actor.gd
	if sitting:
		c = "Sitting_Idle_Loop"
	elif cr > 0.5:
		c = "Crouch_Fwd_Loop" if spd > 0.08 else "Crouch_Idle_Loop"
	elif spd > 0.12:
		if spd > 4.4:
			c = "Sprint_Loop"
		elif spd > 2.1:
			c = "Jog_Fwd_Loop"
		elif a.carry:
			c = "Walk_Carry_Loop"
		else:
			c = "Walk_Loop"
	elif idle == "phone" and ap.has_animation("Idle_TalkingPhone_Loop"):
		c = "Idle_TalkingPhone_Loop"
	if CLIP_SPEED.has(c):
		k = clampf(spd / CLIP_SPEED[c], 0.45, 1.9)
	if v == "elderly":
		k *= 0.9
	# the arms do something of their own (actor.gd): copy them from the joints
	var own: bool = em != "" or now < a.startle_until or (a.carry and c != "Walk_Carry_Loop") or v == "stroller" \
			or idle == "wave" or idle == "photo" or a.anim_arme
	if own:
		arms = [1.0, 1.0]
	elif idle in ["drink", "sitdrink", "talk"]:
		arms[1] = 1.0                                              # Statisten: drinking / a gesture while talking (actor.gd joints)
	elif (a.phone_out or (now < a.wait_until and cr == 0.0 and a._at_door())) and c != "Idle_TalkingPhone_Loop":
		arms[1] = 1.0                                              # right hand: phone light ahead / door handle
	return [c, k, 0.0, arms]


func sync(dt: float) -> void:
	if skel == null or ap == null:
		return
	var t0 := Time.get_ticks_usec()
	var now: float = a.now_s() if a.main != null else 0.0
	var ch: Array = _choose(now) if not a.preview else ["Idle_Loop", 1.0, 0.0, [0.0, 0.0]]
	var kk: float = clampf(dt * 4.0, 0.0, 1.0) if dt > 0.0 else 1.0
	_w_full = move_toward(_w_full, ch[2], kk)
	_w_arm[0] = move_toward(_w_arm[0], ch[3][0], kk * 1.5)
	_w_arm[1] = move_toward(_w_arm[1], ch[3][1], kk * 1.5)
	_play(ch[0], 0.3, ch[1])
	ap.advance(dt)
	_nach_clip()
	# body_root: actor.gd lowers / tilts it for its own crouch, bob and crawl - the clip does that itself
	var br: Node3D = a.body_root
	var wf := _w_full
	var keep_x: float = br.position.x if a.variant == "drunk" else 0.0
	br.position = Vector3(lerpf(keep_x, br.position.x, wf), br.position.y * wf, br.position.z * wf)
	br.rotation = Vector3(br.rotation.x * wf, 0.0, br.rotation.z if a.variant == "drunk" else br.rotation.z * wf + a.kurve_lage * (1.0 - wf))   # (kurve_lage: Nr. sim-76)
	if a.controlled:                                             # the player: ik_nach() may retarget once more this frame
		_clip_pose()
	_retarget(wf)
	_n += 1
	if dt == 0.0 or _n % 2 == 0:
		_pose_box()
	if not _attached and dt > 0.0:
		_attach()
	cost_us += Time.get_ticks_usec() - t0
	cost_n += 1


func _nach_clip() -> void:
	"""figur_mensch.gd: after the clip (pelvis height of the body, bent back of the older ones)"""
	pass


# ---- Hände und Füsse an Zielpunkten (Klettern und Hüpfen echt, 28.11.2026) --------------------------------------------
# anim_mensch.gd (ik) knows the points: kit_figur.gd sets them after it moved the figure and calls anim.ik_spaet(), which
# solves the joints of actor.gd and then calls ik_nach() here: the joints once more onto the bones (from the pose of the
# clip of this frame), then two bones each exactly onto the points (in the space of the skeleton: the build may be wide),
# the feet flat, and no foot under the ground. Only the player figure, only while kit_figur.gd asks for it.
var _clip_q := {}                         # bone -> local rotation after the clip (this frame), before _retarget
var _clip_pel := Vector3.ZERO
var _ank_h := -1.0                        # ankle above the sole (body_root space, reference pose)
const IK_HAND := {"h0": ["upperarm_l", "lowerarm_l", "hand_l"], "h1": ["upperarm_r", "lowerarm_r", "hand_r"]}
const IK_FUSS := {"f0": ["thigh_l", "calf_l", "foot_l"], "f1": ["thigh_r", "calf_r", "foot_r"]}
var ik_fehler := {}                       # tests: key -> distance of the bone to its point after the pass (m)


func _clip_pose() -> void:
	for b in CHAINS:
		if _bi.has(b):
			_clip_q[b] = skel.get_bone_pose_rotation(_bi[b])
	if _bi.has("pelvis"):
		_clip_pel = skel.get_bone_pose_position(_bi["pelvis"])


func ik_nach() -> void:
	if skel == null or a.anim == null or _clip_q.is_empty():
		return
	for b in _clip_q:
		skel.set_bone_pose_rotation(_bi[b], _clip_q[b])
	if _bi.has("pelvis"):
		skel.set_bone_pose_position(_bi["pelvis"], _clip_pel)
	_retarget(_w_full)
	_ik_pass()


func fuss_welt(i: int):
	"""kit_figur.gd: where the sole of foot i (0 left, 1 right) is now (world), null without a skeleton"""
	var b: String = "foot_l" if i == 0 else "foot_r"
	if skel == null or not _bi.has(b):
		return null
	var up_w: float = a.body_root.global_transform.basis.get_scale().y
	return skel.global_transform * skel.get_bone_global_pose(_bi[b]).origin - Vector3(0, _ankle_h() * up_w, 0)


func _ankle_h() -> float:
	if _ank_h < 0.0:
		_ank_h = 0.08
		if _bi.has("foot_l"):
			_ank_h = clampf(_bone_rest_body("foot_l").y, 0.03, 0.16)
	return _ank_h


func _ik_pass() -> void:
	var A = a.anim
	var ziele: Dictionary = A.ik
	ik_fehler = {}
	if ziele.is_empty():
		return
	var sx: Transform3D = skel.global_transform
	var inv := sx.affine_inverse()
	var up_w: float = a.body_root.global_transform.basis.get_scale().y
	var ank: Vector3 = Vector3(0, _ankle_h() * up_w, 0)
	var bi := inv.basis                                       # directions world -> skeleton
	var vor: Vector3 = -a.global_transform.basis.z.normalized()
	var rechts: Vector3 = a.global_transform.basis.x.normalized()
	for hk in IK_HAND:
		if not ziele.has(hk) or not _bi.has(IK_HAND[hk][2]):
			continue
		var e: Array = ziele[hk]
		var T: Vector3 = e[0]
		var sh_w: Vector3 = sx * skel.get_bone_global_pose(_bi[IK_HAND[hk][0]]).origin
		var hand_l: float = 0.075 * up_w                        # wrist -> middle of the palm
		var wrist: Vector3 = T - (T - sh_w).normalized() * hand_l
		var aus := rechts * (1.0 if hk == "h1" else -1.0)
		_zwei(IK_HAND[hk], inv * wrist, float(e[1]), bi * (Vector3(0, -0.8, 0) + aus * 0.55 - vor * 0.2))
		if float(e[1]) > 0.99:
			ik_fehler[hk] = (sx * skel.get_bone_global_pose(_bi[IK_HAND[hk][2]]).origin).distance_to(wrist)
	for fk in IK_FUSS:
		var bones: Array = IK_FUSS[fk]
		if not _bi.has(bones[2]):
			continue
		var kk: String = "k" + str(fk).substr(1)
		if ziele.has(kk):                                       # a knee onto a ledge: the thigh to the knee, the shin along
			var e2: Array = ziele[kk]
			_zielen(bones[0], bones[1], inv * (e2[0] as Vector3), float(e2[1]))
			_zielen(bones[1], bones[2], inv * (e2[2] as Vector3), float(e2[1]))
			if float(e2[1]) > 0.99:
				ik_fehler[kk] = (sx * skel.get_bone_global_pose(_bi[bones[1]]).origin).distance_to(e2[0])
			continue
		var aus2 := rechts * (1.0 if fk == "f1" else -1.0)
		var pol2: Vector3 = bi * (vor + aus2 * 0.12)
		if ziele.has(fk):
			var e3: Array = ziele[fk]
			var tgt: Vector3 = (e3[0] as Vector3) + ank
			var w := float(e3[1])
			var ferse: float = float(e3[2]) if e3.size() > 2 else 0.0      # heel up (push-off from the forefoot)
			if ferse > 0.0:
				tgt += Vector3(0, 0.13 * up_w * sin(ferse), 0) - vor * 0.13 * up_w * (1.0 - cos(ferse))
			_zwei(bones, inv * tgt, w, pol2)
			_flach(bones[2], w, ferse)
			if w > 0.99:
				ik_fehler[fk] = (sx * skel.get_bone_global_pose(_bi[bones[2]]).origin).distance_to(tgt)
		if bool(ziele.get("boden", false)):                     # never a sole under the ground
			var fw: Vector3 = sx * skel.get_bone_global_pose(_bi[bones[2]]).origin
			var g: float = A.boden(fw.x, fw.z, a.main.ground_y(fw.x, fw.z))
			if fw.y - ank.y < g - 0.004:
				_zwei(bones, inv * (Vector3(fw.x, g, fw.z) + ank), 1.0, pol2)
				_flach(bones[2], 1.0)


func _glob_q(i: int) -> Quaternion:
	return skel.get_bone_global_pose(i).basis.get_rotation_quaternion()


func _setz_glob(i: int, gq: Quaternion, w: float) -> void:
	var pi_ := skel.get_bone_parent(i)
	var pq: Quaternion = _glob_q(pi_) if pi_ >= 0 else Quaternion.IDENTITY
	var loc: Quaternion = (pq.inverse() * gq).normalized()
	if w < 0.999:
		loc = skel.get_bone_pose_rotation(i).slerp(loc, w)
	skel.set_bone_pose_rotation(i, loc)


func _zielen(b0: String, b1: String, t: Vector3, w: float) -> void:
	"""turn bone b0 so that the origin of b1 lies on the line to t (skeleton space)"""
	var i0: int = _bi[b0]
	var i1: int = _bi[b1]
	var r: Vector3 = skel.get_bone_global_pose(i0).origin
	var m: Vector3 = skel.get_bone_global_pose(i1).origin
	if (m - r).length() < 0.0001 or (t - r).length() < 0.0001:
		return
	_setz_glob(i0, Quaternion((m - r).normalized(), (t - r).normalized()) * _glob_q(i0), w)


func _zwei(bones: Array, t: Vector3, w: float, pol = null) -> void:
	"""two-bone IK (skeleton space): the joint bends towards pol (skeleton space: knees forward, elbows down and out),
	without pol to the side where it is now (actor.gd solved it already)"""
	var i0: int = _bi[bones[0]]
	var i1: int = _bi[bones[1]]
	var i2: int = _bi[bones[2]]
	var r: Vector3 = skel.get_bone_global_pose(i0).origin
	var m: Vector3 = skel.get_bone_global_pose(i1).origin
	var e: Vector3 = skel.get_bone_global_pose(i2).origin
	var la := (m - r).length()
	var lb := (e - m).length()
	var dv := t - r
	if la < 0.001 or lb < 0.001 or dv.length() < 0.001:
		return
	var u := dv.normalized()
	var d := clampf(dv.length(), absf(la - lb) + 0.002, la + lb - 0.002)
	var perp := (m - r) - u * (m - r).dot(u)
	if pol is Vector3:
		var pp: Vector3 = (pol as Vector3) - u * (pol as Vector3).dot(u)
		if pp.length() > 0.05:
			perp = pp
	if perp.length() < 0.0005:
		perp = (e - m) - u * (e - m).dot(u)
	if perp.length() < 0.0005:
		perp = u.cross(Vector3(1, 0, 0))
	var pn := perp.normalized()
	var x := (la * la - lb * lb + d * d) / (2.0 * d)
	var h := sqrt(maxf(0.0, la * la - x * x))
	var m2 := r + u * x + pn * h
	_setz_glob(i0, Quaternion((m - r).normalized(), (m2 - r).normalized()) * _glob_q(i0), w)
	var m3: Vector3 = skel.get_bone_global_pose(i1).origin
	var e3: Vector3 = skel.get_bone_global_pose(i2).origin
	var e2 := r + u * d
	if (e3 - m3).length() > 0.0001 and (e2 - m3).length() > 0.0001:
		_setz_glob(i1, Quaternion((e3 - m3).normalized(), (e2 - m3).normalized()) * _glob_q(i1), w)


func _flach(b: String, w: float, ferse := 0.0) -> void:
	"""the foot flat as when standing (the yaw of the figure), whatever the body does; ferse: the heel up (radians)"""
	if not _ref_body.has(b):
		return
	var rb := Quaternion(a.body_root.global_transform.basis.orthonormalized())
	var ra := Quaternion(a.global_transform.basis.orthonormalized())
	var kipp := Quaternion(Vector3.RIGHT, -ferse)          # body space: toes stay, the heel comes up
	_setz_glob(_bi[b], ((rb * Quaternion(_K)).inverse() * ra * kipp * (_ref_body[b] as Quaternion)).normalized(), w)


func _joint_q(b: String) -> Variant:
	"""the turn of the joint of actor.gd that moves bone b, in the space of body_root (null = none)"""
	var hq: Quaternion = a.hips.quaternion if a.hips != null else Quaternion.IDENTITY
	var tq: Quaternion = a.torso.quaternion if a.torso != null else Quaternion.IDENTITY
	match b:
		"pelvis":
			return hq
		"spine_01":
			return tq
		"Head":
			return tq * a.head.quaternion
		"upperarm_l", "upperarm_r":
			var A = a.arms[0 if b.ends_with("_l") else 1]
			return tq * (A[0] as Node3D).quaternion
		"lowerarm_l", "lowerarm_r":
			var A2 = a.arms[0 if b.ends_with("_l") else 1]
			return tq * (A2[0] as Node3D).quaternion * (A2[2] as Node3D).quaternion
		"thigh_l", "thigh_r":
			var L = a.legs[0 if b.ends_with("_l") else 1]
			return hq * (L[0] as Node3D).quaternion
		"calf_l", "calf_r":
			var L2 = a.legs[0 if b.ends_with("_l") else 1]
			return hq * (L2[0] as Node3D).quaternion * (L2[2] as Node3D).quaternion
	return null


func _retarget(wf: float) -> void:
	"""bones from the joints of actor.gd (weight wf for all, _w_arm for the arms), the head looks where actor.gd says"""
	var glob := {}
	var Kq := Quaternion(_K)
	var Kiq := Quaternion(_Ki)
	var head_extra := Quaternion.IDENTITY
	if a.head != null and wf < 1.0:
		var hx: float = a.head.rotation.x
		var idle: String = a.idle_kind if a.now_s() < a.idle_until else ""
		if a.kind == "person" and idle == "":
			hx -= 1.05 * clampf(a.prone, 0.0, 1.0) + 0.5 * clampf(a.crouch, 0.0, 1.0) * (1.0 - clampf(a.prone, 0.0, 1.0))
		head_extra = Quaternion(Vector3.UP, a.head.rotation.y) * Quaternion(Vector3.RIGHT, clampf(hx, -1.0, 0.6) * 0.8)
	for b in CHAINS:
		if not _bi.has(b):
			continue
		var i: int = _bi[b]
		var pi_ := skel.get_bone_parent(i)
		var pg: Quaternion = glob.get(skel.get_bone_name(pi_), Quaternion.IDENTITY) if pi_ >= 0 else Quaternion.IDENTITY
		if pi_ >= 0 and not glob.has(skel.get_bone_name(pi_)):
			pg = _parent_global(pi_)
		var local := skel.get_bone_pose_rotation(i)
		var w := wf
		if b in ARM_BONES:
			w = maxf(wf, _w_arm[0 if b.ends_with("_l") else 1])
		if w > 0.001:
			var jq = _joint_q(b)
			var lr: Quaternion = _ref_local.get(b, local)
			if jq != null:
				var gd: Quaternion = Kiq * (jq as Quaternion) * (_ref_fix.get(b, Quaternion.IDENTITY) as Quaternion) * (_ref_body[b] as Quaternion)
				lr = (pg.inverse() * gd).normalized()
			local = local.slerp(lr, w)
		if b == "Head" and head_extra != Quaternion.IDENTITY:
			var gh: Quaternion = pg * local
			gh = Kiq * head_extra * Kq * gh
			local = local.slerp((pg.inverse() * gh).normalized(), 1.0 - wf)
		skel.set_bone_pose_rotation(i, local)
		glob[b] = pg * local
	if _bi.has("pelvis") and wf > 0.001:
		var pp := skel.get_bone_pose_position(_bi["pelvis"])
		skel.set_bone_pose_position(_bi["pelvis"], pp.lerp(_ref_pelvis, wf))


func _attach() -> void:
	"""what actor.gd hung onto its joints (hood, cap, backpack, umbrella, lamp, stick, coat …) rides on the bones now;
	its hair from shapes is hidden (the pack has real hair)"""
	_attached = true
	var pairs := []
	if a.head != null:
		pairs.append([a.head, "Head"])
	if a.torso != null:
		pairs.append([a.torso, "spine_02"])
	if a.hips != null:
		pairs.append([a.hips, "pelvis"])
	for k in range(a.arms.size()):
		var sfx := "_l" if k == 0 else "_r"
		pairs.append([a.arms[k][0], "upperarm" + sfx])
		pairs.append([a.arms[k][2], "lowerarm" + sfx])
	for k in range(a.legs.size()):
		var sfx2 := "_l" if k == 0 else "_r"
		pairs.append([a.legs[k][0], "thigh" + sfx2])
		pairs.append([a.legs[k][2], "calf" + sfx2])
	var has_hair := false
	for m in meshes:
		if m.has_meta("hair"):
			has_hair = true
	for pr in pairs:
		var pv: Node3D = pr[0]
		var bn: String = pr[1]
		if pv == null or not _bi.has(bn):
			continue
		var kids := []
		for c in pv.get_children():
			if c is Node3D and not (c in [a.head, a.torso, a.hips]) and not _is_pivot(c):
				kids.append(c)
		if kids.is_empty():
			continue
		var ba := BoneAttachment3D.new()
		ba.bone_name = bn
		skel.add_child(ba)
		# joint (rest of actor.gd) -> bone (reference pose): same place in body space
		var pivot_body: Transform3D = _rest_in_body(pv)
		var bone_body: Transform3D = Transform3D(Basis(_ref_body.get(bn, Quaternion(_K))), _bone_rest_body(bn))
		var off := bone_body.affine_inverse() * pivot_body
		var skip_next := false
		var kids_sorted := kids
		for c in kids_sorted:
			if skip_next:
				skip_next = false
				c.visible = false
				continue
			if has_hair and bn == "Head" and c is MeshInstance3D and c.material_override is StandardMaterial3D \
					and ((c.material_override as StandardMaterial3D).albedo_color.is_equal_approx(_hair_c)):
				c.visible = false                                   # hair from shapes: the twin (next) goes too
				skip_next = true
				continue
			var lt: Transform3D = c.transform
			pv.remove_child(c)
			ba.add_child(c)
			c.transform = off * lt


func _is_pivot(n: Node) -> bool:
	for k in range(a.arms.size()):
		if n == a.arms[k][0] or n == a.arms[k][2]:
			return true
	for k in range(a.legs.size()):
		if n == a.legs[k][0] or n == a.legs[k][2]:
			return true
	return false


func _rest_in_body(pv: Node3D) -> Transform3D:
	"""the joint at rest (all joints of actor.gd at 0) in the space of body_root - positions only"""
	var p := Vector3.ZERO
	var n: Node = pv
	while n != null and n != a.body_root:
		p += (n as Node3D).position
		n = n.get_parent()
	return Transform3D(Basis(), p)


func _bone_rest_body(bn: String) -> Vector3:
	"""the bone in the reference pose, in the space of body_root"""
	var i: int = _bi[bn]
	var xf := Transform3D()
	var chain := []
	while i >= 0:
		chain.push_front(i)
		i = skel.get_bone_parent(i)
	for j in chain:
		var nm := skel.get_bone_name(j)
		var q: Quaternion = _ref_local.get(nm, skel.get_bone_rest(j).basis.get_rotation_quaternion())
		var pos: Vector3 = _ref_pelvis if nm == "pelvis" else skel.get_bone_rest(j).origin
		xf = xf * Transform3D(Basis(q), pos)
	var m: Transform3D = root3.transform * skel.get_parent().transform * skel.transform
	return (m * xf).origin


func _pose_box() -> void:
	"""like figur.gd: the box of the pose (skeleton space) for the training pictures and the camera"""
	var out := AABB()
	var first := true
	var parts := []
	for i in range(_boxes.size()):
		if _boxes[i] == null:
			continue
		var gp := skel.get_bone_global_pose(i)
		var b2: AABB = gp * (_boxes[i] as AABB)
		parts.append([gp, _boxes[i]])
		out = b2 if first else out.merge(b2)
		first = false
	if first:
		return
	for m in meshes:
		m.set_meta("pose_aabb", out)
		m.custom_aabb = out.grow(0.1)
	for t in twins:
		t.set_meta("pose_aabb", out)
		t.custom_aabb = out.grow(0.1)
	if mi != null:
		mi.set_meta("pose_parts", parts)


# ---- setting, download (System → Grafik) -----------------------------------------------------------------------------
const SAVE := "user://figuren_einst.json"
static var _busy := false
static var _loaded_setting := false


static func load_setting() -> void:
	if _loaded_setting:
		return
	_loaded_setting = true
	var f := FileAccess.open(SAVE, FileAccess.READ)
	if f != null:
		var d = JSON.parse_string(f.get_as_text())
		if typeof(d) == TYPE_DICTIONARY and str(d.get("setting", "auto")) in ["auto", "quaternius", "eigen"]:
			setting = str(d.get("setting", "auto"))


static func set_setting(v: String) -> void:
	setting = v if v in ["auto", "quaternius", "eigen"] else "auto"
	var f := FileAccess.open(SAVE, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify({"setting": setting}))


static func status_text() -> String:
	if setting == "eigen":
		return T.t("Figuren: eigene (aus Ringen)")
	var FM = load("res://scripts/figur_mensch.gd")
	if setting == "auto" and FM.mpack_path() != "":
		return T.t("Menschen-Paket da (%s)%s", [FM.mpack_path().get_file(), "" if FM.mlast_error == "" else T.t(" – Fehler: ") + FM.mlast_error])
	var p := pack_path()
	if p == "":
		return T.t("Figuren-Paket fehlt – «Figuren-Paket laden» holt es (%.1f MB)", [PACK_SIZE / 1048576.0])
	return T.t("Figuren-Paket da (%s)%s", [p.get_file(), "" if last_error == "" else T.t(" – Fehler: ") + last_error])


static func add_controls(main) -> void:
	load_setting()
	var G := {"sub": "Grafik", "options": [["auto", "echte Menschen (Menschen-Paket, MakeHuman) – sonst Quaternius, sonst eigene"],
			["quaternius", "aus dem Figuren-Paket (Quaternius, echte Bewegungen) – sonst eigene"], ["eigen", "eigene (aus Ringen, ohne Paket)"]]}
	main.add_control("select", "fig_pack", "Figuren der Menschen (gilt für neue Besucher; Lite und «einfach»: einfache Figuren – die Spielfigur ist immer die schöne)",
			func(): return setting, func(v): set_setting(str(v)); main.start_info = status_text(), "System", G)
	var FM = load("res://scripts/figur_mensch.gd")
	main.add_control("button", "fig_mensch_load", "Menschen-Paket laden (%.1f MB, einmalig)" % (FM.MPACK_SIZE / 1048576.0), null,
			func(): fetch(main, FM.MPACK, FM.MPACK_URL, FM.MPACK_SIZE, FM.MPACK_SHA, "Menschen-Paket", func(): FM.mreset()), "System", {"sub": "Grafik"})
	main.add_control("button", "fig_pack_load", "Figuren-Paket laden (%.1f MB, einmalig)" % (PACK_SIZE / 1048576.0), null,
			func(): download(main), "System", {"sub": "Grafik"})


static func download(main) -> void:
	fetch(main, PACK, PACK_URL, PACK_SIZE, PACK_SHA, "Figuren-Paket", func(): reset())


static func fetch(main, file: String, url: String, size: int, sha: String, what: String, done: Callable, prog := Callable()) -> void:
	"""a pack from GitHub into user:// (curl.exe on Windows like update.gd, else HTTPRequest), checked with SHA-256;
	prog(percent) while it loads (figur_pflicht.gd «Schöne Figur wird geladen … 42 %»)"""
	if _busy:
		return
	var have := ProjectSettings.globalize_path("user://" + file)
	if FileAccess.file_exists(have) and _sha_ok(have, size, sha):
		main.start_info = T.t("%s ist schon da: ", [T.t(what)]) + have
		return
	_busy = true
	main.start_info = T.t("%s wird geladen …", [T.t(what)])
	var to := ProjectSettings.globalize_path("user://" + file + ".part")
	var ok := false
	if OS.get_name() == "Windows":
		var th := Thread.new()
		th.start(func(): return OS.execute("curl.exe", ["-L", "--fail", "-s", "-S", "--retry", "2", "-o", to, url], [], true, false))
		while th.is_alive():
			await main.get_tree().create_timer(0.3).timeout
			_prog(prog, to, -1, size)
		ok = int(th.wait_to_finish()) == 0
	if not ok:
		var http := HTTPRequest.new()
		main.add_child(http)
		http.download_file = to
		http.body_size_limit = size + 4096
		if http.request(url) == OK:
			var r: Array = []
			http.request_completed.connect(func(a0, a1, _a2, _a3): r.append_array([a0, a1]), CONNECT_ONE_SHOT)
			while r.is_empty():
				await main.get_tree().create_timer(0.3).timeout
				_prog(prog, "", http.get_downloaded_bytes(), size)
			ok = r[0] == HTTPRequest.RESULT_SUCCESS and r[1] == 200
		http.queue_free()
	_busy = false
	if not ok or not _sha_ok(to, size, sha):
		DirAccess.remove_absolute(to)
		main.start_info = T.t("%s: Download fehlgeschlagen oder Prüfsumme falsch – nichts geändert.", [T.t(what)])
		return
	var dst := ProjectSettings.globalize_path("user://" + file)
	DirAccess.remove_absolute(dst)
	DirAccess.rename_absolute(to, dst)
	done.call()
	main.start_info = T.t("%s geladen – neue Besucher kommen mit den neuen Figuren.", [T.t(what)])


static func _prog(prog: Callable, part: String, got: int, size: int) -> void:
	"""the percent so far: the bytes of HTTPRequest, or the size of the .part file (curl.exe)"""
	if not prog.is_valid():
		return
	if got < 0 and part != "" and FileAccess.file_exists(part):
		var f := FileAccess.open(part, FileAccess.READ)
		got = f.get_length() if f != null else 0
	if got >= 0:
		prog.call(clampi(int(100.0 * got / maxf(1.0, size)), 0, 99))


static func _sha_ok(p: String, size := PACK_SIZE, sha := PACK_SHA) -> bool:
	var f := FileAccess.open(p, FileAccess.READ)
	if f == null or f.get_length() != size:
		return false
	var h := HashingContext.new()
	h.start(HashingContext.HASH_SHA256)
	while not f.eof_reached():
		h.update(f.get_buffer(1 << 20))
	f.close()
	return h.finish().hex_encode() == sha
