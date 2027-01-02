extends Node3D
## A visitor: person (adult, child, jogger), animal (fox, deer, wild boar, cat, dog, badger, hare, hedgehog) or a car.
## Built from simple shapes, with a twin in the thermal picture (layer 2) for every part.
## From 3D-2.0: moves with inertia (turns smoothly, speeds up and slows down), goes round obstacles (main.avoid / main.keep_out),
## animals graze now and then and look up, people stop and look round; a dog can walk with its person (leader).

const Laden = preload("res://scripts/laden.gd")       # der Herzschlag beim Laden (Nr. sim-59)
const Waerme = preload("res://scripts/waerme.gd")   # 3D-4.26: the heat table (Paket P3)
var main
var kind := "person"
var variant := ""             # person: "" | child | jogger
var speed := 1.3              # wanted speed (m/s)
var cur_speed := 0.0
var heading := 0.0            # direction it walks (rotation.y)
var dir := Vector3.RIGHT
var target := Vector3.ZERO
var phase := 0.0
var fled := false
var done := false
var pir_done := false
var legs: Array = []          # [pivot, sign]
var ankles: Array = []        # «Gelenke»: persons from shapes - the ankle of each leg (keeps the foot flat), else empty
var _paws: Array = []         # «Gelenke»: animals - [hip pivot, knee pivot or null, centre of the paw, its radius] per leg
var _paw_rest := 0.0          # ... the lowest paw (body space) standing
var arms: Array = []
var lights: Array = []
var route: Array = []         # further points: Vector3, or [point, wait seconds, crouch, look at]
var wait_until := 0.0
var crouch := 0.0
var torch: SpotLight3D = null
var body_root: Node3D
var head: Node3D              # head (and neck) pivot: grazing, looking round
var tail: Node3D = null
var tail_wag := -1.0          # >= 0: Ausschlag des Schwanzes von aussen gesetzt (Maggie, maggie_hund.gd); -1 = wie bisher
var body_h := 0.9             # height of the body (for the rifle and the words above it)
var body_r := 0.5
var radius := 0.3             # keeps this far from obstacles
var dizzy_until := 0.0        # hit by the (bloodless) rifle: hops, sees stars, then runs away
var hop_t := -10.0
var stars: Node3D = null
var leader: Node3D = null     # a dog on a walk follows its person
var follow_off := Vector3(0.9, 0, 1.2)
var avoid_dir := Vector2.ZERO # steering, refreshed a few times a second
var avoid_t := 0.0
var avoid_side := 0.0         # going round an obstacle on this side (+1 / -1) ...
var side_until := 0.0         # ... until then
var idle_until := 0.0         # grazing / looking round: stands still until then
var next_idle := 0.0
var idle_kind := ""
var look_yaw := 0.0
var stuck_t := 0.0
var stuck_pos := Vector3.ZERO
var detour_until := 0.0
var detour_sign := 1.0
var preview := false          # only a picture for the list of visitors (does not move)
var privat := false           # Wunsch Nr. 2 (privatplatz.gd): a normal visitor - keeps off your pitch (main.visit, statisten, life)
# ---- a player of the game (game.gd, from 3D-2.4): moved by the phone instead of a route ----
var controlled := false
var player_color := Color(0, 0, 0, 0)  # jacket colour of the player (red, blue, green, yellow)
var look := {}                # a player's choice (3D-3.0): {"hat": "" | "cap" | "hood", "pack": bool, "camo": bool}
var ctl_move := Vector2.ZERO  # wanted direction in the world (x, z), length 0..1
var ctl_run := false
var ctl_posture := 0          # 0 standing, 1 crouching, 2 crawling
var prone := 0.0              # 0..1 lying (crawling)
var frozen := false           # stands still (countdown, at the goal, caught)
var puppet := false           # replay (recorder.gd, 3D-3.27): position and pose are set from outside, only the animation runs
# ---- joints and extras of a person (from 3D-2.7) ----
var hips: Node3D = null
var torso: Node3D = null
var lamp: SpotLight3D = null  # headlamp or phone light at night
var lamp_mat: StandardMaterial3D = null
var phone_out := false        # walks with the phone light in the hand (arm held forward)
var startle_until := 0.0      # the light went on: startled, arms up for a moment
var gait_amp := 0.0           # persons (3D-3.21): swing of the legs, matched to the speed (no sliding feet)
var gait_fs := 0.0            # steps per second
var want_heading := 0.0       # players: where the stick points (the head turns there first)
var last_spd := 0.0
var hang_lage := 0.0         # rad: am steilen Hang mit den Händen (kriechend): so weit ist der Körper aufgerichtet (Nr. sim-81)
var kurve_lage := 0.0        # rad: eine gesteuerte Figur neigt sich in die Kurve, + = nach links (Nr. sim-76)
var _kurve_hd := 0.0
var lean_acc := 0.0           # leaning into a start, back when stopping
var seed_t := randf() * 10.0  # standing: breathing and shifting the weight, not all in step
var power := ""               # players: «cloak» / «turbo» for a few seconds (game.gd, 3D-3.21)
var player_lamp := false      # players: the torch is on (night round, 3D-3.25)
var handicap := 0             # players: 0 … 2 - a little slower (game.gd, 3D-3.25)
var gear_speed := 1.0         # players: a camouflage thing or the stolen bike makes slower (gameplus.gd, 3D-4.x)
var gear_norun := false       # ... the cardboard box: no running
var gear_pmin := 0            # ... the postures it allows (box: only crouching, umbrella: no crawling)
var gear_pmax := 2
var ctl_sit := false           # «Frei erkunden» (explore_person.gd, 21.11.2026): a player sits (idle «sit», sit_seat) too
var run_top := 0.0            # ... > 0: the running speed of a standing player (fast run for tests, up to 40 m/s)
var water_ok := false         # ... may go into lakes (wading, swimming): keep_out lets it past the water obstacles
static var npc_camo := false   # szenenplus.gd «Tarnen»: the next figure built wears the camouflage clothes of the players
# P10 «Menschen» (menschen.gd): the look of the next visitor built - {jacket, trousers, height (m), hood, cap, pack, umbrella, lamp}
static var npc_look := {}
const LEG_1 := 0.46            # «Gelenke»: thigh (hip -> knee) and shin (knee -> ankle) of a person, body_root space
const LEG_2 := 0.4
const BASE_H := 1.86          # P10: height of a figure with body_root.scale.y = 1 (top of the head, measured in 3D)
var arm_hold := {}            # P10: side (-1 left, 1 right) -> Vector3(shoulder x, elbow x, shoulder z): a bag, an umbrella, a bike, a torch
var sit_seat := 0.45          # P10: idle «sit» - height of the seat (camping chair 0.45 m, ground 0.05 m)
var hold_post := -1           # P10: posture kept for the plain points of the route (-1 = stand up there, 1 crouch, 2 crawl)
var _sit_k := 0.0
var _crawl_m := 0.0           # «Frei erkunden» Robben: 0 lying still … 1 crawling (smoothed - the idle pose blends in)
const CRAWL_STROKE := 0.3     # m: one pull of an elbow (× body scale) - the cycle is tied to the speed (no skating)
var power_until := 0.0
var emote := ""               # players: caught / goal / throw (game.gd)
var emote_until := 0.0

const COLORS := {
	"jacket": [Color(0.24, 0.24, 0.6), Color(0.5, 0.31, 0.16), Color(0.16, 0.43, 0.24), Color(0.6, 0.6, 0.6), Color(0.16, 0.16, 0.16),
			Color(0.7, 0.36, 0.12), Color(0.75, 0.15, 0.15), Color(0.1, 0.45, 0.55)],
	"sport": [Color(0.95, 0.35, 0.1), Color(0.1, 0.6, 0.9), Color(0.85, 0.9, 0.2), Color(0.9, 0.2, 0.5)],
	"trousers": [Color(0.18, 0.17, 0.16), Color(0.25, 0.3, 0.45), Color(0.35, 0.3, 0.22), Color(0.12, 0.12, 0.14)],
	"skin": [Color(0.92, 0.75, 0.62), Color(0.85, 0.66, 0.55), Color(0.65, 0.47, 0.35), Color(0.45, 0.32, 0.24)],
	"hair": [Color(0.15, 0.12, 0.1), Color(0.45, 0.32, 0.18), Color(0.75, 0.6, 0.35), Color(0.6, 0.6, 0.6), Color(0.35, 0.15, 0.08)],
}


const PERSON_VARIANTS := ["child", "jogger", "cyclist", "stroller", "drunk", "courier", "police", "burglar", "elderly", "escooter", "wheelchair"]   # 3D-3.95: elderly; 3D-4.x: E-Trottinett, Rollstuhl (umgebung.gd)
var _eye_t := 0.0                          # 3D-3.95: eye shine follows where the animal looks
var _bike_lamps := false
var bike_lamp: Array = []                 # [spot, front material, rear material]
const CAR_VARIANTS := ["tractor", "moto", "van", "camper"]   # camper: fahrzeuge.gd (31.10.2026)
var wheels: Array = []        # cyclist, stroller: wheels that turn
var carry := false            # courier: holds the box in front with both hands
var _lie_k := 0.0             # 3D-4.4: 0 standing … 1 lying (deer bedded down, simreal.gd «deer_bedded»)
# ---- 3D-4.12 «Figuren»: a real figure with a skeleton (figur.gd) on «mittel» and better, the old one on «einfach» ----
const Figur = preload("res://scripts/figur.gd")
const FigurPaket = preload("res://scripts/figur_paket.gd")
const Kontakt = preload("res://scripts/kontaktschatten.gd")   # «Figuren matt»: weicher Schatten unter den Füssen (Menschen)
const FigurMensch = preload("res://scripts/figur_mensch.gd")   # «Figuren menschlicher»: MakeHuman-Körper (Menschen-Paket)
const FigurPflicht = preload("res://scripts/figur_pflicht.gd")  # «Spielfigur immer schön» (29.11.2026)
var schoen := false           # figur_pflicht.gd: immer die MakeHuman-Figur (Spieler: controlled; Story-Figur: npc_look «schoen»)
var schoen_neu := Callable()  # ... das Spiel baut die Figur damit neu, sobald das nachgeladene Menschen-Paket da ist
var _schoen_ok := false       # ... diese Figur ist die MakeHuman-Figur, weil sie es sein muss
const MenschStil = preload("res://scripts/menschen_stil.gd")   # «Figuren menschlicher»: Vielfalt pro Szene
const Kleidung = preload("res://scripts/kleidung.gd")   # «Kleidung nach Jahreszeit» (31.10.2026)
const Quality = preload("res://scripts/quality.gd")
const Flora = preload("res://scripts/flora.gd")            # «Flora und Fauna» Phase 1
const TierModell = preload("res://scripts/tier_modell.gd") # Tier als Modell mit Skelett (zuerst der Fuchs)
const AutoEinbau = preload("res://scripts/auto_einbau.gd")   # schöne Fahrzeuge (haeuser-3)
var kontakt: MeshInstance3D = null   # kontaktschatten.gd: die Scheibe unter den Füssen (Menschen, nicht in der Vorschau)
var _kontakt_t := 0.0
var fig = null                # the figure with a skeleton (null = built from shapes)
var demo := -1.0              # tests (figur.gd «row»): walks on the spot at this speed
var tag_p = null              # players: the dictionary of game.gd (name, role, team above the head)
var tag_col := Color.WHITE
var tag_lb: Label3D = null
var tag_ring: MeshInstance3D = null
var tag_t := 0.0
var _glance_until := 0.0      # persons look round now and then (towards the camera when sneaking)
var _glance_next := 0.0
var _glance_yaw := 0.0
var _want_c := 0.0            # visitors: the posture of the next point of the route - changes smoothly
var _want_p := 0.0
var _post_smooth := false
var _jacket_c := Color(0.3, 0.3, 0.3)
var _cloth_t := 26.0
var _short_sl := false            # kleidung.gd: short sleeves (summer)
var _kleid_stufe := ""            # kleidung.gd: warm | lang | gemischt
var stil := {}                    # menschen_stil.gd: {stil, bau, rucksack, kopf, stoecke, licht} («Figuren menschlicher»)
var sex := ""                     # «Figuren menschlicher»: m | f (Form der Figur; "" = Kind / nicht gewählt)
# «Animationen verbessern» (31.10.2026): eine Ergänzung nach der Grund-Animation - anim_mensch.gd / anim_tier.gd
const AnimMensch = preload("res://scripts/anim_mensch.gd")
const AnimTier = preload("res://scripts/anim_tier.gd")
var anim = null               # null = nur die Grund-Animation (Autos, Vorschau)
var anim_voll := false        # figur_paket.gd: diesen Augenblick alles aus den Gelenken (Handlung)
var anim_arme := false        # figur_paket.gd: die Arme aus den Gelenken (Arme verschränkt, Hände reiben …)


func setup(m, k: String, from: Vector3, to: Vector3, spd: float) -> void:
	main = m
	kind = k
	if kind in PERSON_VARIANTS:
		variant = kind
		kind = "person"
	elif kind in CAR_VARIANTS:                          # tractor, motorbike, van (3D-3.39): drive like a car
		variant = kind
		kind = "car"
	position = from
	target = to
	speed = spd
	body_root = Node3D.new()
	add_child(body_root)
	Laden.puls()
	match kind:
		"person":
			_build_person()
			radius = 0.3
			if not preview:
				kontakt = Kontakt.bauen(self)
		"car":
			_build_car()
			if not preview and AutoEinbau.an(main):
				AutoEinbau.fahrend(self)
			radius = 1.2 if variant != "moto" else 0.6
		_:
			_build_animal()
			if not preview and TierModell.DATEI.has(kind) and TierModell.an(Flora.stufe(main)):
				TierModell.bauen(self)                    # «Flora und Fauna»: model with skeleton (thermal twins stay)
	Laden.puls()
	var d := to - from
	heading = atan2(-d.x, -d.z) if d.length() > 0.05 else randf() * TAU
	rotation.y = heading
	dir = Vector3(-sin(heading), 0, -cos(heading))
	next_idle = now_s() + randf_range(4.0, 12.0)
	stuck_pos = position
	stuck_t = now_s()
	anim = AnimMensch.neu(self) if kind == "person" else (AnimTier.neu(self) if is_animal() else null)


func _face(p: Vector3) -> void:
	"""turn towards p (smoothly from 3D-2.0: only the wanted direction is set here)"""
	var d := p - position
	d.y = 0
	if d.length() > 0.05:
		dir = d.normalized()
		if preview:
			heading = atan2(-dir.x, -dir.z)
			rotation.y = heading


# ---- building ------------------------------------------------------------------------------------------------------
func _part(parent: Node3D, mesh: Mesh, pos: Vector3, color: Color, temp: float, rot := Vector3.ZERO, scl := Vector3.ONE) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.position = pos
	mi.rotation = rot
	mi.scale = scl
	mi.material_override = main.mat(color)
	mi.layers = 1
	parent.add_child(mi)
	var th := MeshInstance3D.new()                 # its twin for the thermal camera
	th.mesh = mesh
	th.position = pos
	th.rotation = rot
	th.scale = scl
	th.material_override = main.tmat_fixed(temp)
	th.layers = 2
	th.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(th)
	return mi


# «Gelenke» (31.10.2026): the shapes are shared - one mesh per size for all figures (less memory, less to upload);
# nobody changes a mesh after it is made (checked with grep), the colour is on the MeshInstance (material_override).
static var _mesh_cache := {}


func _box(x: float, y: float, z: float) -> BoxMesh:
	var key := "b%.4f/%.4f/%.4f" % [x, y, z]
	if _mesh_cache.has(key):
		return _mesh_cache[key]
	var b := BoxMesh.new()
	b.size = Vector3(x, y, z)
	_mesh_cache[key] = b
	return b


func _caps(r: float, h: float) -> CapsuleMesh:
	var key := "c%.4f/%.4f" % [r, h]
	if _mesh_cache.has(key):
		return _mesh_cache[key]
	var c := CapsuleMesh.new()
	c.radius = r
	c.height = max(h, 2.0 * r + 0.01)
	c.radial_segments = 12
	c.rings = 4
	_mesh_cache[key] = c
	return c


func _sph(r: float, h := -1.0) -> SphereMesh:
	var key := "s%.4f/%.4f" % [r, h]
	if _mesh_cache.has(key):
		return _mesh_cache[key]
	var s := SphereMesh.new()
	s.radius = r
	s.height = 2 * r if h < 0 else h
	s.radial_segments = 14
	s.rings = 7
	_mesh_cache[key] = s
	return s


func _cyl(rt: float, rb: float, h: float, seg := 10) -> CylinderMesh:
	var key := "y%.4f/%.4f/%.4f/%d" % [rt, rb, h, seg]
	if _mesh_cache.has(key):
		return _mesh_cache[key]
	var c := CylinderMesh.new()
	c.top_radius = rt
	c.bottom_radius = rb
	c.height = h
	c.radial_segments = seg
	c.rings = 1
	_mesh_cache[key] = c
	return c


func _ball(r: float) -> SphereMesh:
	"""«Gelenke»: a joint ball (knee, elbow, shoulder, hock …) - fewer corners than _sph, in Lite fewer again"""
	var lt := Quality.lite()
	var key := "j%.4f/%d" % [r, 1 if lt else 0]
	if _mesh_cache.has(key):
		return _mesh_cache[key]
	var s := SphereMesh.new()
	s.radius = r
	s.height = 2.0 * r
	s.radial_segments = 8 if lt else 10
	s.rings = 4 if lt else 5
	_mesh_cache[key] = s
	return s


func _limb(parent: Node3D, a: Vector3, b: Vector3, ra: float, rb: float, color: Color, temp: float) -> MeshInstance3D:
	"""«Gelenke»: a tapered limb from a (radius ra) to b (radius rb) in the space of parent - ends hidden in joint balls"""
	var d := b - a
	var rx := atan2(-d.z, -d.y)                      # a cylinder points along +y: tip it so its bottom points from a to b
	return _part(parent, _cyl(ra, rb, d.length(), 8 if Quality.lite() else 10), (a + b) * 0.5, color, temp, Vector3(rx, 0, 0))


func _pivot(parent: Node3D, pos: Vector3) -> Node3D:
	var p := Node3D.new()
	p.position = pos
	parent.add_child(p)
	return p


func _pick(key: String) -> Color:
	var a: Array = COLORS[key]
	return a[randi() % a.size()]


func _build_person() -> void:
	"""a person (from 3D-2.7): hips and upper body as own joints (they swing against each other when walking), a face,
	different builds and clothes, hood or cap in the cold, at night now and then a headlamp or a phone light"""
	var kid := variant == "child"
	var jog := variant == "jogger"
	# «Kleidung nach Jahreszeit» (kleidung.gd): Winter / Nacht / Berg lang, Sommer gemischt - für alle Figuren
	var kw: Dictionary = Kleidung.wahl(main, variant, kid, variant == "elderly", jog)
	var cold: bool = main.ambient < 10.0 or bool(kw["cold"])
	var wet: bool = main.weather == "rain"
	var camo: bool = (controlled and bool(look.get("camo", false))) or (npc_camo and not controlled)
	var jacket: Color = Color(0.33, 0.38, 0.22) if camo else (player_color if player_color.a > 0.0 else (_pick("sport") if jog else _pick("jacket")))
	if variant == "police":
		jacket = Color(0.1, 0.13, 0.25)
	elif variant == "burglar":                                  # dark clothes, hood up (3D-3.40)
		jacket = Color(0.1, 0.1, 0.11)
	elif variant == "courier":
		jacket = [Color(0.85, 0.15, 0.1), Color(0.95, 0.55, 0.1), Color(0.1, 0.55, 0.3)][randi() % 3]
	elif variant == "cyclist":
		jacket = _pick("sport")
	# a story figure (Lia, Grossvater, Toni …: npc_look «schoen», kit_abenteuer.gd _person) keeps the clothes the chapter gives it -
	# never the random style of a passer-by (Integrator 30.11.2026: Lia was grey-haired in a green jacket instead of her own)
	var story: bool = not controlled and not preview and bool(npc_look.get("schoen", false))
	var styled: bool = not controlled and not camo and not story and variant in ["", "elderly", "child", "stroller", "drunk"]
	if styled:                                                  # «Figuren menschlicher»: Kleidung, Bau, Zubehör pro Szene
		stil = npc_look["stil"] if npc_look.has("stil") else MenschStil.wahl(main, variant, variant == "child", variant == "elderly")
		jacket = stil["jacke"]
	var shirt: Color = [Color(0.9, 0.9, 0.88), Color(0.2, 0.25, 0.35), Color(0.6, 0.15, 0.15), Color(0.85, 0.75, 0.4)][randi() % 4]
	var trousers: Color = Color(0.3, 0.3, 0.2) if camo else (Color(0.1, 0.1, 0.12) if jog or variant == "burglar" else _pick("trousers"))
	if styled:
		trousers = stil["hose"]
	var skin := _pick("skin")
	var hair := _pick("hair")
	var shoe: Color = Color(0.95, 0.95, 0.95) if jog else [Color(0.12, 0.1, 0.09), Color(0.35, 0.22, 0.12), Color(0.2, 0.2, 0.22)][randi() % 3]
	var cloth_t := 26.0 - (3.0 if cold else 0.0) + (2.0 if jog else 0.0)
	if main.simreal != null:
		cloth_t = main.simreal.cloth_t(cloth_t, jog, variant)           # 3D-4.4: clothes insulate (3D-4.26: waerme.gd)
	var old_ := variant == "elderly"                                      # 3D-3.95: more kinds of people
	var shorts: bool = bool(kw["shorts"]) and not wet                 # bis 3D-4.79: ab 21 °C, egal welche Jahreszeit / Uhrzeit
	_short_sl = bool(kw["short_sleeves"]) and not cold and not wet
	_kleid_stufe = str(kw["stufe"])
	var coat: bool = cold and not jog and not kid and variant == "" and randf() < 0.3
	if old_:
		hair = Color(0.78, 0.78, 0.76) if randf() < 0.7 else Color(0.55, 0.55, 0.53)
	var wide := randf_range(0.9, 1.15) if not kid else 1.0                  # build: slim … sturdy
	if styled and not kid:                                                 # menschen_stil.gd: schlank / normal / kräftig
		wide = {"schlank": randf_range(0.9, 0.97), "normal": randf_range(0.97, 1.05), "kraeftig": randf_range(1.07, 1.15)}[str(stil["bau"])]
	sex = "f" if randf() < (0.5 if kid else (0.45 if not variant in ["police", "burglar", "courier"] else 0.25)) else "m"
	var tall := randf_range(0.93, 1.07)
	if controlled and not look.is_empty():                                 # 3D-4.12: the own look of a player
		var lc := str(look.get("col", ""))
		if Figur.LOOK_COLS.has(lc) and not camo and not bool(look.get("gold", false)):
			jacket = Figur.LOOK_COLS[lc]
		tall = float(Figur.LOOK_SIZE.get(str(look.get("size", "")), 1.0))
		wide = float(Figur.LOOK_BUILD.get(str(look.get("build", "")), 1.0))
	var ro: Dictionary = look.get("rolle", {}) if controlled else {}
	if not ro.is_empty():                                                  # «Die Karte des Grossvaters»: who the hero is (kit_figur.gd LOOKS)
		sex = str(ro["sex"])
		hair = Color.html(str(ro["haarfarbe"]))
		skin = Color.html(str(ro["haut"]))
		stil = {"bau": str(ro["bau"])}
	var fd: Dictionary = look.get("figur", {}) if controlled else {}
	if not fd.is_empty():                                                  # «Frei erkunden» Etappe 2: the own figure (erkunden_figur.gd)
		var EF = preload("res://scripts/erkunden_figur.gd")
		jacket = EF.farbe(str(fd["jacke"]))
		trousers = EF.farbe(str(fd["hose"]))
		skin = EF.farbe(str(fd["haut"]))
		hair = EF.farbe(str(fd["haarfarbe"]))
		sex = str(fd["sex"])
		tall = EF.hoehe_faktor(fd)
		wide = 1.08 if str(fd["bau"]) == "kraeftig" else 0.95
		stil = {"bau": str(fd["bau"])}
		shorts = false
	var nl: Dictionary = npc_look if not controlled and not preview else {}
	if not nl.is_empty():                                                  # P10: menschen.gd chose the look
		if nl.has("jacket"):
			jacket = nl["jacket"]
		if nl.has("trousers"):
			trousers = nl["trousers"]
		if nl.has("height"):
			tall = float(nl["height"]) / (BASE_H * (0.62 if kid else 1.0))
		if nl.has("shorts"):
			shorts = bool(nl["shorts"])
		if nl.has("sex"):                                                   # a story figure: who it is, not chance
			sex = str(nl["sex"])
		if nl.has("haarfarbe"):
			var hf: Array = nl["haarfarbe"]
			hair = Color(float(hf[0]), float(hf[1]), float(hf[2]))
	body_root.scale = Vector3(wide, tall, wide) * (0.62 if kid else 1.0)
	var open_jacket := not jog and not cold and variant not in ["police", "burglar"] and randf() < 0.4
	var hand_c: Color = Color(0.15, 0.15, 0.16) if cold else skin             # gloves in the cold
	_jacket_c = jacket
	_cloth_t = cloth_t
	if bool(nl.get("schoen", false)):
		schoen = true
	_schoen_ok = FigurPflicht.pflicht(self) and FigurPflicht.bereit(main, self)   # Spielfigur: immer MakeHuman (auch Lite)
	var neu: bool = nl.has("figur") and nl.has("stil")                       # besucher_schoen.gd: ein Besucher mit neuem Gesicht
	if _schoen_ok or neu or Figur.wanted(main):
		_figure_body(jacket, shirt, trousers, skin, hair, shoe, hand_c, cloth_t, shorts, open_jacket, cold, jog, kid, old_, wide)
	else:
		_shape_body(jacket, shirt, trousers, skin, hair, shoe, hand_c, cloth_t, shorts, open_jacket, cold, jog, kid, old_)
	if coat:                                                               # 3D-3.95: a long coat down to the knees
		_part(hips, _cyl(0.2, 0.27, 0.62, 12), Vector3(0, -0.25, 0), jacket.darkened(0.15), cloth_t - 1.0)
	if camo:                                                               # camouflage: darker and brown patches
		for k2 in range(7):
			var pc: Color = Color(0.2, 0.24, 0.13) if k2 % 2 == 0 else Color(0.38, 0.3, 0.18)
			var a2 := randf() * TAU
			_part(torso, _sph(0.07, 0.05), Vector3(cos(a2) * 0.16, randf_range(0.05, 0.45), sin(a2) * 0.12), pc, cloth_t, Vector3(0, a2, 0), Vector3(1.4, 1.0, 0.4))
	var pack: bool = (controlled and bool(look.get("pack", false))) or (not jog and not kid and not controlled and randf() < 0.35)
	if styled:
		pack = bool(stil["rucksack"])
	if nl.has("pack"):
		pack = bool(nl["pack"])
	if pack:   # backpack
		add_backpack(jacket)
	var style := randi() % 5
	var hooded: bool = ((cold or wet) and not jog and randf() < (0.7 if str(stil.get("stil", "")) == "regen" else 0.45)) or variant == "burglar"
	if styled and not hooded and not kid:                                   # menschen_stil.gd: Hut, Mütze, Cap
		style = {"muetze": 3, "hut": 4, "cap": 5}.get(str(stil["kopf"]), style if style < 3 else 0)
	if nl.has("hood"):
		hooded = bool(nl["hood"]) or variant == "burglar"
	if bool(nl.get("cap", false)) and not hooded:
		style = 3
	if nl.has("kopf") and not hooded:                                      # Grossvater K2: the head of a story figure
		style = {"kurz": 0, "lang": 1, "zopf": 2, "muetze": 3, "hut": 4, "cap": 5}.get(str(nl["kopf"]), style)
	if controlled and not look.is_empty():                                  # a player chose
		hooded = look.get("hat", "") == "hood"
		style = 3 if look.get("hat", "") == "cap" else 0
	if not ro.is_empty() and style < 3 and str(ro["haar"]) == "lang":       # the hero of the story: long hair (shapes)
		style = 1
	if not fd.is_empty():                                                  # the own figure: hair style and head
		style = {"kurz": 0, "kurz2": 0, "lang": 1, "dutt": 2}.get(str(fd["haar"]), 0)
		style = {"muetze": 3, "hut": 4, "cap": 5}.get(str(fd["hut"]), style)
	if hooded:                                                             # hood up
		add_hood(jacket)
	else:
		_hair_and_hat(style, hair, jacket, cold and not jog and not controlled, kid, old_)
	body_h = 0.9 * body_root.scale.y
	_person_extras(jacket, cloth_t)
	if not fd.is_empty():                                                  # «Frei erkunden»: beard and equipment
		if bool(fd["bart"]):
			_part(head, _sph(0.072, 0.07), Vector3(0, 0.045, -0.072), hair.darkened(0.12), 30.0, Vector3.ZERO, Vector3(1.15, 1.0, 0.7))
		if bool(fd["feldstecher"]):
			add_binoculars()
		if bool(fd["stoecke"]):
			add_poles()
		if bool(fd["stirnlampe"]):
			add_lamp("head")
	if bool(nl.get("umbrella", wet and not kid and not jog and variant in ["", "elderly"] and not controlled and randf() < 0.55)):   # 3D-3.95: umbrella in the rain
		add_umbrella()
	if styled and bool(stil["stoecke"]):                                 # menschen_stil.gd: two trekking poles
		add_poles()
	elif old_:                                                            # walking stick
		_part(arms[1][2], _cyl(0.014, 0.014, 0.9, 6), Vector3(0.02, -0.75, -0.1), Color(0.3, 0.2, 0.12), main.ambient)
	# at night some people carry a light: a headlamp or the light of the phone (MoveEye sees it)
	var want_lamp: bool = main.is_dark() and not kid and not controlled and not preview and randf() < main.lamp_share
	if nl.has("lamp"):
		want_lamp = str(nl["lamp"]) != "" and not preview
	if want_lamp:
		var how := "head" if randf() < 0.5 else "phone"
		if styled and str(stil.get("licht", "")) != "":                  # menschen_stil.gd: Stirnlampe / Laterne
			how = "head" if str(stil["licht"]) == "stirn" else "lantern"
		add_lamp(str(nl.get("lamp", "")) if nl.has("lamp") else how)


func add_lamp(how := "head") -> void:
	"""a light at night (from 3D-2.7; P10: own function): «head» = headlamp, «phone» = the phone light, «torch» = a hand
	torch (P10 menschen.gd: the walk to the toilet). set_night() switches it on in the dark."""
	if lamp != null or head == null or arms.size() < 2:
		return
	if true:
		lamp = SpotLight3D.new()
		lamp.spot_range = 9.0
		lamp.spot_angle = 24.0
		lamp.light_color = Color(1.0, 0.97, 0.9)
		var bulb := MeshInstance3D.new()
		bulb.mesh = _sph(0.032)
		lamp_mat = StandardMaterial3D.new()                         # seen straight on, a lamp dazzles the camera
		lamp_mat.albedo_color = Color(1.0, 0.98, 0.9)
		lamp_mat.emission_enabled = true
		lamp_mat.emission = Color(1.0, 0.98, 0.9)
		lamp_mat.emission_energy_multiplier = 16.0
		bulb.material_override = lamp_mat
		if how == "head":
			head.add_child(lamp)                                           # headlamp
			lamp.position = Vector3(0, 0.24, -0.16)
			lamp.rotation = Vector3(-0.35, 0, 0)
			_part(head, _box(0.2, 0.025, 0.2), Vector3(0, 0.235, 0), Color(0.1, 0.1, 0.1), 28.0)
			bulb.position = Vector3(0, 0.24, -0.135)
			head.add_child(bulb)
		else:
			arms[1][2].add_child(lamp)                                     # phone in the right hand
			lamp.position = Vector3(0, -0.36, -0.05)
			lamp.rotation = Vector3(-1.2, 0, 0)
			bulb.position = Vector3(0, -0.36, -0.05)
			arms[1][2].add_child(bulb)
			phone_out = true
			if how == "lantern":                                           # «Figuren menschlicher»: a lantern - warm, wide, low
				phone_out = false
				lamp.spot_range = 7.0
				lamp.spot_angle = 75.0
				lamp.light_color = Color(1.0, 0.82, 0.55)
				lamp.position = Vector3(0, -0.42, -0.02)
				lamp.rotation = Vector3(-1.57, 0, 0)
				bulb.position = Vector3(0, -0.44, -0.02)
				lamp_mat.albedo_color = Color(1.0, 0.85, 0.6)
				lamp_mat.emission = Color(1.0, 0.8, 0.5)
				_part(arms[1][2], _cyl(0.045, 0.05, 0.13, 8), Vector3(0, -0.44, -0.02), Color(0.12, 0.12, 0.12), main.ambient + 8.0)
				_part(arms[1][2], _cyl(0.035, 0.035, 0.02, 8), Vector3(0, -0.37, -0.02), Color(0.12, 0.12, 0.12), main.ambient + 4.0)
			if how == "torch":                                             # P10: a torch - brighter, wider, a black body
				lamp.spot_range = 14.0
				lamp.spot_angle = 30.0
				lamp.rotation = Vector3(-1.35, 0, 0)
				_part(arms[1][2], _cyl(0.02, 0.025, 0.16, 8), Vector3(0, -0.33, -0.04), Color(0.08, 0.08, 0.09), main.ambient + 4.0, Vector3(-1.2, 0, 0))
		lamp.light_energy = 6.0 if main.is_dark() else 0.0
		lamp_mat.emission_energy_multiplier = 16.0 if main.is_dark() else 0.0


func _shape_body(jacket: Color, shirt: Color, trousers: Color, skin: Color, hair: Color, shoe: Color, hand_c: Color, cloth_t: float,
		shorts: bool, open_jacket: bool, cold: bool, jog: bool, kid := false, old_ := false) -> void:
	"""the figure from shapes (Grafik «einfach», the Pi): joints with boxes, capsules and spheres.
	«Gelenke» (31.10.2026): balls in the joints close the gaps when they bend, limbs thinner towards hand and foot, the foot
	on its own ankle. «Figuren menschlicher» (01.11.2026): a real trunk (pelvis, waist, ribcage, chest / bust, shoulders,
	collar), neck, hands with a thumb (mitten), shoes with toe cap, heel and sole, a head with chin, jaw, cheekbones, nose,
	lips, ears and eye sockets, hems on sleeves, jacket and trousers. Same joints, places, size and width as before (the
	parts the other scripts look for keep their kind and place: eyes, brows, mouth, first part of hips / torso)."""
	var lt := Quality.lite()                                               # Lite: fewer small parts
	var fem := sex == "f" and not kid
	var leg_c: Color = skin if shorts else trousers
	var leg_t: float = Waerme.skin("leg", main.ambient) if shorts else cloth_t - 1.5
	var hem_j: Color = jacket.darkened(0.28)
	var hem_t: Color = trousers.darkened(0.3)
	# ---- hips and legs ----
	hips = _pivot(body_root, Vector3(0, 0.95, 0))
	_part(hips, _sph(0.17, 0.25), Vector3(0, 0.0, 0.005), trousers, cloth_t, Vector3.ZERO, Vector3(1.16 if fem else 1.06, 1.0, 0.8))   # pelvis (first: vielfalt.gd)
	_part(hips, _ball(0.06), Vector3(0, -0.085, 0.0), trousers, cloth_t - 1.0, Vector3.ZERO, Vector3(1.0, 0.8, 1.15))  # crotch
	if not lt:
		_part(hips, _sph(0.075, 0.12), Vector3(0, -0.02, 0.085), trousers, cloth_t, Vector3.ZERO, Vector3(1.7 if fem else 1.5, 1.0, 0.7))   # seat
		_part(hips, _cyl(0.172, 0.172, 0.03, 14), Vector3(0, 0.085, 0.005), hem_t, cloth_t, Vector3.ZERO, Vector3(1.0 if not fem else 1.06, 1.0, 0.8))   # waistband
	ankles.clear()
	for s in [-1, 1]:
		var hip := _pivot(hips, Vector3(0.1 * s, -0.03, 0))
		_part(hip, _ball(0.087), Vector3.ZERO, trousers, cloth_t - 1.0)                                      # hip joint
		_limb(hip, Vector3(0, -0.02, 0), Vector3(0, -0.445, 0), 0.09 if fem else 0.087, 0.06, trousers, cloth_t - 1.0)   # thigh
		var knee := _pivot(hip, Vector3(0, -0.46, 0))
		_part(knee, _ball(0.063), Vector3.ZERO, leg_c, leg_t)                                                # knee
		_limb(knee, Vector3(0, -0.01, 0), Vector3(0, -0.385 if not lt else -0.405, 0), 0.06, 0.042, leg_c, leg_t)   # shin (bare with shorts)
		if not lt:
			_part(knee, _sph(0.056, 0.2), Vector3(0, -0.13, 0.016), leg_c, leg_t)                            # calf
		if shorts:
			_part(hip, _cyl(0.067, 0.064, 0.03, 10), Vector3(0, -0.4, 0), hem_t, cloth_t)                     # hem of the shorts
		elif not lt:
			_part(knee, _cyl(0.05, 0.052, 0.035, 10), Vector3(0, -0.355, 0), hem_t, cloth_t - 2.0)              # hem of the trousers
		var ank := _pivot(knee, Vector3(0, -0.4, 0))
		if not lt:
			_part(ank, _ball(0.042), Vector3.ZERO, leg_c, leg_t)                                              # ankle
		# shoe: upper with a round toe cap and a heel, the sole below (its bottom on the ground, as before)
		_part(ank, _caps(0.054, 0.28), Vector3(0, -0.022, -0.065), shoe, cloth_t - 4.0, Vector3(PI / 2, 0, 0), Vector3(1.0, 1.0, 0.62))
		_part(ank, _box(0.112, 0.022, 0.285), Vector3(0, -0.049, -0.062), shoe.darkened(0.55), cloth_t - 5.0)   # sole (bottom on the ground)
		if not lt:
			_part(ank, _sph(0.05, 0.08), Vector3(0, -0.015, 0.045), shoe, cloth_t - 4.0, Vector3.ZERO, Vector3(1.05, 1.0, 0.9))   # heel
			_part(ank, _box(0.05, 0.012, 0.09), Vector3(0, 0.012, -0.1), shoe.lightened(0.25), cloth_t - 4.0, Vector3(-0.35, 0, 0))   # laces
		legs.append([hip, s, knee])
		ankles.append(ank)
	# ---- upper body ----
	torso = _pivot(body_root, Vector3(0, 0.98, 0))
	_part(torso, _caps(0.155, 0.32), Vector3(0, 0.11, 0), jacket, cloth_t, Vector3.ZERO, Vector3(1.04 if fem else 1.0, 1.0, 0.7))   # waist (first: vielfalt.gd)
	_part(torso, _caps(0.185, 0.4), Vector3(0, 0.32, 0), jacket, cloth_t, Vector3.ZERO, Vector3(1.0 if fem else 1.12, 1.0, 0.72))   # ribcage
	_part(torso, _sph(0.2, 0.12), Vector3(0, 0.475, 0.005), jacket.lightened(0.04), cloth_t, Vector3.ZERO, Vector3(1.0 if fem else 1.1, 1.0, 0.52))   # shoulder line (soft)
	_part(torso, _sph(0.1, 0.12), Vector3(0, 0.53, 0.012), jacket, cloth_t, Vector3.ZERO, Vector3(1.25, 1.0, 0.85))   # trapezius: up to the neck
	if fem:
		for s2 in [-1, 1]:                                                 # bust
			_part(torso, _sph(0.072, 0.13), Vector3(0.07 * s2, 0.34, -0.1), jacket, cloth_t, Vector3.ZERO, Vector3(1.0, 0.9, 0.75))
	elif not lt and not kid:
		_part(torso, _sph(0.16, 0.12), Vector3(0, 0.38, -0.055), jacket, cloth_t, Vector3.ZERO, Vector3(1.0, 1.0, 0.55))   # chest
	if str(stil.get("bau", "")) == "kraeftig" and not kid:
		_part(torso, _sph(0.15, 0.24), Vector3(0, 0.13, -0.035), jacket, cloth_t, Vector3.ZERO, Vector3(1.0, 1.0, 0.85))   # belly
	if not lt:
		_part(torso, _cyl(0.158, 0.162, 0.03, 14), Vector3(0, -0.03, 0), hem_j, cloth_t, Vector3.ZERO, Vector3(1.06 if fem else 1.02, 1.0, 0.72))   # hem of the jacket
		_part(torso, _cyl(0.062, 0.07, 0.045, 12), Vector3(0, 0.565, 0.01), hem_j, cloth_t, Vector3.ZERO, Vector3(1.0, 1.0, 0.9))   # collar
	if open_jacket:                                                        # open jacket: the shirt shows in front
		_part(torso, _caps(0.17, 0.42), Vector3(0, 0.28, -0.006), shirt, cloth_t + 2.0, Vector3.ZERO, Vector3(0.42, 1.0, 0.8))
	else:
		_part(torso, _box(0.012, 0.44, 0.012), Vector3(0, 0.26, -0.136), jacket.darkened(0.45), cloth_t)               # zip
	var arm_c: Color = skin if _short_sl else jacket
	var arm_t: float = Waerme.skin("arm", main.ambient) if _short_sl else cloth_t
	var hand_t: float = 31.5 if not cold else 22.0
	for s in [-1, 1]:
		var sh := _pivot(torso, Vector3(0.245 * s, 0.48, 0))
		_part(sh, _ball(0.06 if not fem else 0.054), Vector3(0, -0.03, 0), jacket, cloth_t)                # shoulder (deltoid)
		_limb(sh, Vector3(0, -0.01, 0), Vector3(0, -0.29, 0), 0.058 if not fem else 0.052, 0.046, jacket, cloth_t)   # upper arm
		if _short_sl:
			_part(sh, _cyl(0.05, 0.05, 0.03, 10), Vector3(0, -0.2, 0), hem_j, cloth_t)                        # hem of the short sleeve
			_limb(sh, Vector3(0, -0.21, 0), Vector3(0, -0.29, 0), 0.047, 0.045, skin, arm_t)                  # bare arm below it
		var el := _pivot(sh, Vector3(0, -0.3, 0))
		_part(el, _ball(0.047), Vector3.ZERO, arm_c, arm_t)                                                   # elbow
		_limb(el, Vector3(0, -0.005, 0), Vector3(0, -0.255 if not lt else -0.275, 0), 0.046, 0.031, arm_c, arm_t)   # forearm, thinner to the wrist
		if not _short_sl and not lt:
			_part(el, _cyl(0.037, 0.039, 0.03, 10), Vector3(0, -0.235, 0), hem_j, cloth_t)                     # cuff
		if not lt:
			_part(el, _ball(0.031), Vector3(0, -0.268, -0.004), hand_c, hand_t)                               # wrist
		# hand: palm and fingers like a mitten, the thumb in front (palm to the thigh)
		_part(el, _caps(0.041, 0.1), Vector3(0, -0.31, -0.004), hand_c, hand_t, Vector3.ZERO, Vector3(0.62, 1.0, 1.0))   # palm
		if not lt:
			_part(el, _caps(0.035, 0.085), Vector3(0, -0.37, -0.012), hand_c, hand_t, Vector3(-0.25, 0, 0), Vector3(0.55, 1.0, 0.95))   # fingers, a little bent
		_part(el, _caps(0.0135, 0.06), Vector3(-0.008 * s, -0.305, -0.036), hand_c, hand_t, Vector3(-0.55, 0, 0.25 * s))   # thumb
		arms.append([sh, s, el])
	# ---- head ----
	head = _pivot(torso, Vector3(0, 0.6, 0))
	var face_c: Color = skin
	_part(head, _caps(0.054 if fem or kid else 0.06, 0.15), Vector3(0, 0.0, 0.008), skin, 33.0)          # neck
	_part(head, _sph(0.105, 0.25), Vector3(0, 0.16, 0), face_c, 34.0, Vector3.ZERO, Vector3(0.98, 1.0, 1.08))   # head
	_part(head, _sph(0.096, 0.19), Vector3(0, 0.185, 0.028), face_c, 34.0)                                 # back of the skull
	_part(head, _sph(0.062, 0.08), Vector3(0, 0.09, -0.03), face_c, 34.0, Vector3.ZERO, Vector3(1.18 if not fem else 1.05, 1.0, 1.15))   # jaw
	_part(head, _sph(0.022), Vector3(0, 0.074, -0.08), face_c, 34.0, Vector3.ZERO, Vector3(1.3, 0.9, 0.9))   # chin
	if not lt:
		for s3 in [-1, 1]:
			_part(head, _caps(0.018, 0.055), Vector3(0.055 * s3, 0.148, -0.066), face_c, 34.0, Vector3(0, 0, PI / 2), Vector3(1.0, 1.0, 0.7))   # cheekbone
			_part(head, _cyl(0.024, 0.024, 0.01, 10), Vector3(0.042 * s3, 0.178, -0.089), skin.darkened(0.16), 34.0, Vector3(PI / 2, 0, 0), Vector3(1.25, 1.0, 0.9))   # eye socket
		_part(head, _caps(0.016, 0.11), Vector3(0, 0.201, -0.092), face_c, 34.0, Vector3(0, 0, PI / 2), Vector3(1.0, 1.0, 0.8))   # brow ridge
	_part(head, _caps(0.012, 0.05), Vector3(0, 0.15, -0.112), skin.darkened(0.04), 34.0, Vector3(0.38, 0, 0))   # nose bridge
	_part(head, _sph(0.0135), Vector3(0, 0.13, -0.121), skin.darkened(0.05), 34.0, Vector3.ZERO, Vector3(1.15, 0.95, 1.0))   # tip of the nose
	if not lt:
		for s4 in [-1, 1]:
			_part(head, _sph(0.0085), Vector3(0.012 * s4, 0.126, -0.113), skin.darkened(0.08), 34.0)       # nostril wing
	var lip_c: Color = skin.lerp(Color(0.62, 0.25, 0.25), 0.4 if fem else 0.25)
	_part(head, _caps(0.0075, 0.05), Vector3(0, 0.113, -0.104), lip_c, 34.0, Vector3(0, 0, PI / 2))        # upper lip
	_part(head, _caps(0.0085, 0.044), Vector3(0, 0.1, -0.101), lip_c, 34.0, Vector3(0, 0, PI / 2))         # lower lip
	var iris: Color = [Color(0.3, 0.2, 0.1), Color(0.25, 0.4, 0.6), Color(0.3, 0.42, 0.28), Color(0.4, 0.28, 0.15)][randi() % 4]
	if controlled and look.has("rolle"):                                    # the hero of the story: the same eyes every time
		iris = Color(0.3, 0.2, 0.1)
	for s3 in [-1, 1]:
		_part(head, _sph(0.018), Vector3(0.04 * s3, 0.178, -0.094), Color(0.92, 0.9, 0.87), 35.0, Vector3.ZERO, Vector3(1.0, 1.0, 0.8))   # eye white
		_part(head, _sph(0.0095), Vector3(0.04 * s3, 0.178, -0.1035), iris, 35.0, Vector3.ZERO, Vector3(1.0, 1.0, 0.5))   # iris
		_part(head, _sph(0.0048), Vector3(0.04 * s3, 0.178, -0.1072), Color(0.03, 0.03, 0.03), 35.0, Vector3.ZERO, Vector3(1.0, 1.0, 0.5))   # pupil
		_part(head, _caps(0.0085, 0.044), Vector3(0.04 * s3, 0.1885, -0.096), face_c.darkened(0.04), 34.0, Vector3(0.25, 0, PI / 2), Vector3(1.0, 1.0, 1.0))   # upper lid
		if not lt:
			_part(head, _caps(0.007, 0.04), Vector3(0.04 * s3, 0.1665, -0.096), face_c, 34.0, Vector3(-0.2, 0, PI / 2))   # lower lid
		_part(head, _box(0.045, 0.01, 0.012), Vector3(0.044 * s3, 0.21, -0.1), hair.darkened(0.2), 34.0, Vector3(0, 0, -0.12 * s3))   # eyebrow
		_part(head, _sph(0.026, 0.055), Vector3(0.104 * s3, 0.158, 0.004), skin.darkened(0.05), 33.5, Vector3(0, 0, 0), Vector3(0.45, 1.0, 0.75))   # ear
		if not lt:
			_part(head, _sph(0.014, 0.03), Vector3(0.112 * s3, 0.156, 0.0), skin.darkened(0.2), 33.5, Vector3.ZERO, Vector3(0.4, 1.0, 0.7))   # inside of the ear
	_part(head, _box(0.04, 0.006, 0.01), Vector3(0, 0.107, -0.106), Color(0.38, 0.17, 0.15), 34.0)          # mouth (anim_mensch.gd)


func _hair_and_hat(style: int, hair: Color, jacket: Color, cold_cap: bool, kid: bool, old_: bool) -> void:
	"""hair as a volume (crown, back of the head, temples) - and a cap, a hat or a beanie on top.
	style 0 short, 1 long, 2 ponytail, 3 beanie, 4 hat, 5 cap (menschen_stil.gd). All hair in the colour `hair`
	(figur_paket.gd hides it on the figures with a skeleton)."""
	var lt := Quality.lite()
	var long_ := style == 1 or (style == 0 and sex == "f" and randf() < 0.6)
	var tail := style == 2
	var bald: bool = old_ and sex == "m" and randf() < 0.55
	if style >= 3 or (cold_cap and style < 3 and not kid):
		if style == 4:
			_part(head, _cyl(0.112, 0.118, 0.07, 16), Vector3(0, 0.255, 0.004), Color(0.3, 0.25, 0.2), 27.0)    # hat
			_part(head, _cyl(0.17, 0.17, 0.012, 18), Vector3(0, 0.222, 0.004), Color(0.27, 0.22, 0.18), 27.0)
			_part(head, _cyl(0.114, 0.114, 0.018, 16), Vector3(0, 0.236, 0.004), Color(0.12, 0.1, 0.08), 27.0)     # band
		elif style == 5:
			var cc: Color = jacket.lightened(0.2)
			_part(head, _sph(0.112, 0.13), Vector3(0, 0.235, 0.008), cc, 28.0)                                     # cap
			_part(head, _box(0.15, 0.01, 0.09), Vector3(0, 0.21, -0.13), cc.darkened(0.2), 28.0, Vector3(-0.12, 0, 0))   # visor
		else:
			_part(head, _sph(0.118, 0.15), Vector3(0, 0.23, 0.004), jacket.lightened(0.3), 28.0)                 # beanie
			_part(head, _cyl(0.118, 0.118, 0.03, 16), Vector3(0, 0.185, 0.004), jacket.lightened(0.15), 28.0)    # its rim
			_part(head, _sph(0.03), Vector3(0, 0.31, 0.0), Color(0.95, 0.95, 0.95), 26.0)
		_part(head, _sph(0.098, 0.12), Vector3(0, 0.16, 0.045), hair, 30.0, Vector3.ZERO, Vector3(1.05, 1.0, 0.9))   # hair below it at the back
		if long_ or tail:
			_part(head, _caps(0.065, 0.24), Vector3(0, 0.07, 0.085), hair, 30.0)                                 # long hair
		return
	if bald:                                                          # older man: a ring of hair, the crown bare
		_part(head, _sph(0.1, 0.12), Vector3(0, 0.155, 0.04), hair, 30.0, Vector3.ZERO, Vector3(1.06, 1.0, 0.85))
		return
	_part(head, _sph(0.112 if not long_ else 0.115, 0.16), Vector3(0, 0.213, 0.012), hair, 30.0)                # crown
	_part(head, _sph(0.1, 0.15), Vector3(0, 0.165, 0.042), hair, 30.0, Vector3.ZERO, Vector3(1.06, 1.0, 0.92))  # back of the head
	if not lt:
		_part(head, _sph(0.055, 0.05), Vector3(0, 0.25, -0.072), hair, 30.0, Vector3.ZERO, Vector3(1.6, 0.6, 0.8))   # fringe / front
		for s in [-1, 1]:
			_part(head, _sph(0.026, 0.07), Vector3(0.098 * s, 0.19, -0.03), hair, 30.0, Vector3.ZERO, Vector3(0.5, 1.0, 1.2))   # temples
	if long_:
		_part(head, _caps(0.07, 0.26), Vector3(0, 0.08, 0.085), hair, 30.0)                                       # long hair (anim_mensch.gd: in the wind)
		if not lt:
			for s in [-1, 1]:
				_part(head, _caps(0.032, 0.2), Vector3(0.09 * s, 0.1, 0.035), hair, 30.0, Vector3(0, 0, 0.08 * s))   # strands at the side
	elif tail:
		_part(head, _caps(0.035, 0.16), Vector3(0, 0.12, 0.12), hair, 30.0, Vector3(0.4, 0, 0))            # ponytail
		_part(head, _sph(0.022), Vector3(0, 0.175, 0.105), hair.darkened(0.3), 30.0)                       # hair tie


func _figure_body(jacket: Color, shirt: Color, trousers: Color, skin: Color, hair: Color, shoe: Color, hand_c: Color, cloth_t: float,
		shorts: bool, open_jacket: bool, cold: bool, jog: bool, kid: bool, old_: bool, wide: float) -> void:
	"""3D-4.12: the joints only (the same places as the old figure) + one skinned body with a skeleton (figur.gd)"""
	hips = _pivot(body_root, Vector3(0, 0.95, 0))
	for s in [-1, 1]:
		var hip := _pivot(hips, Vector3(0.1 * s, -0.03, 0))
		var knee := _pivot(hip, Vector3(0, -0.46, 0))
		legs.append([hip, s, knee])
	torso = _pivot(body_root, Vector3(0, 0.98, 0))
	for s in [-1, 1]:
		var sh := _pivot(torso, Vector3(0.245 * s, 0.48, 0))
		var el := _pivot(sh, Vector3(0, -0.3, 0))
		arms.append([sh, s, el])
	head = _pivot(torso, Vector3(0, 0.6, 0))
	var q: String = str(main.quality)
	var strong := wide > 1.06
	var p := {"skin": skin, "jacket": jacket, "shirt": shirt, "trousers": trousers, "shoe": shoe, "hand": hand_c, "hair": hair,
			"shorts": shorts, "open": open_jacket, "short_sleeves": _short_sl, "gloves": cold, "stufe": _kleid_stufe, "cloth_t": cloth_t, "active": jog,
			"seg": {"medium": 8, "nice": 10, "ultra": 12}.get(q, 10),
			"sh": 1.0 if kid else randf_range(0.93, 1.07), "hp": 1.0 if kid else randf_range(0.94, 1.1),
			"bl": 0.0 if kid or jog else (randf_range(0.012, 0.045) if randf() < (0.5 if old_ or strong else 0.25) else 0.0),
			"ch": 0.0 if kid else (randf_range(0.012, 0.03) if randf() < 0.4 else 0.0),
			"lt": randf_range(0.93, 1.08) * (1.06 if strong else 1.0)}
	p["wide"] = wide
	p["sex"] = sex
	p["bau"] = str(stil.get("bau", ""))
	var fd2: Dictionary = look.get("figur", {}) if controlled else {}
	if not fd2.is_empty():                                                # «Frei erkunden»: the chosen hair style (figur_mensch.gd)
		p["haar"] = str(fd2["haar"])
		p["sh"] = 1.0
		p["hp"] = 1.0
	var ro2: Dictionary = look.get("rolle", {}) if controlled else {}
	if not ro2.is_empty():                                                # the hero of the story: hair and build never by chance
		p["haar"] = str(ro2["haar"])
		p["fest"] = true                                                  # (figur_paket.gd: sex and hair from p)
		p["sh"] = 1.0
		p["hp"] = 1.0
		p["lt"] = 1.0
		p["bl"] = 0.0
		p["ch"] = 0.0
	var nl2: Dictionary = npc_look if not controlled and not preview else {}
	if nl2.has("haar"):                                                   # a story figure: its hair style (figur_mensch.gd)
		p["haar"] = str(nl2["haar"])
	p["alter"] = "kind" if kid else ("alt" if old_ else "erw")
	p["stil"] = str(stil.get("stil", ""))
	if _schoen_ok or (nl2.has("figur") and nl2.has("stil")) or FigurMensch.wanted(main):                            # «Figuren menschlicher»: MakeHuman (figur_mensch.gd)
		fig = FigurMensch.new()
		if _schoen_ok:
			add_to_group("figur_schoen")
	else:
		fig = FigurPaket.new() if FigurPaket.wanted(main) else Figur.new()   # F5: figure from the pack (Quaternius, figur_paket.gd)
	body_root.add_child(fig)
	Laden.puls()
	fig.build(self, p)
	Laden.puls()


func rand_jacket() -> Color:
	return _pick("jacket")


func add_backpack(col: Color) -> void:
	"""a rounded pack (21.11.2026, Grossvater K2 «weniger klotzig»): a soft body, a lid, a front pocket and two shoulder straps
	- the same place and size as the box before (training pictures, thermal picture)"""
	var bp: Color = col.darkened(0.5).lerp(Color(0.2, 0.3, 0.2), 0.5)
	var t: float = main.ambient + 3.0
	if Quality.lite() and not _schoen_ok:                                   # figur_pflicht.gd: die Spielfigur mit dem runden Rucksack
		_part(torso, _box(0.3, 0.4, 0.15), Vector3(0, 0.3, 0.19), bp, t)
		_part(torso, _box(0.26, 0.12, 0.05), Vector3(0, 0.18, 0.28), bp.darkened(0.2), t)
		return
	_part(torso, _caps(0.15, 0.42), Vector3(0, 0.3, 0.19), bp, t, Vector3.ZERO, Vector3(1.0, 1.0, 0.55))      # the body
	_part(torso, _sph(0.14, 0.12), Vector3(0, 0.5, 0.2), bp.darkened(0.15), t, Vector3.ZERO, Vector3(1.05, 1.0, 0.7))   # the lid
	_part(torso, _caps(0.1, 0.2), Vector3(0, 0.2, 0.275), bp.darkened(0.25), t, Vector3(0, 0, PI / 2), Vector3(1.0, 1.0, 0.45))   # front pocket
	for sx in [-0.1, 0.1]:                                                  # the straps over the shoulders
		_part(torso, _box(0.035, 0.38, 0.02), Vector3(sx, 0.3, -0.13), bp.darkened(0.35), t, Vector3(0.1, 0, 0))
		_part(torso, _box(0.035, 0.02, 0.3), Vector3(sx, 0.5, 0.03), bp.darkened(0.35), t)


func add_hood(col: Color) -> void:
	if fig != null and fig.has_method("hood"):                             # figur_mensch.gd: the hood of the jacket itself
		fig.hood(true)
		return
	_part(head, _sph(0.13, 0.28), Vector3(0, 0.19, 0.055), col.darkened(0.1), _cloth_t - 2.0, Vector3.ZERO, Vector3(1.0, 1.0, 1.05))   # open in front: the face shows
	_part(head, _caps(0.022, 0.22), Vector3(0, 0.235, -0.07), col.darkened(0.25), _cloth_t - 2.0, Vector3(0, 0, PI / 2), Vector3(1.0, 1.0, 0.8))   # rim over the forehead
	_part(torso, _sph(0.11, 0.12), Vector3(0, 0.55, 0.12), col.darkened(0.1), _cloth_t)


func add_binoculars() -> void:
	"""«Frei erkunden» Etappe 2: binoculars on a strap in front of the chest"""
	if torso == null:
		return
	for s in [-1, 1]:
		_part(torso, _cyl(0.024, 0.026, 0.11, 8), Vector3(0.033 * s, 0.3, -0.17), Color(0.12, 0.12, 0.13), main.ambient + 3.0, Vector3(PI / 2, 0, 0))
	_part(torso, _box(0.03, 0.02, 0.03), Vector3(0, 0.3, -0.17), Color(0.2, 0.2, 0.21), main.ambient + 3.0)


func add_poles() -> void:
	"""«Figuren menschlicher»: two trekking poles, one in each hand (they swing with the arms)"""
	for k in range(mini(2, arms.size())):
		var el: Node3D = arms[k][2]
		_part(el, _cyl(0.009, 0.009, 1.12, 6), Vector3(0, -0.72, -0.12), Color(0.55, 0.57, 0.6), main.ambient, Vector3(-0.18, 0, 0))
		_part(el, _cyl(0.017, 0.017, 0.12, 6), Vector3(0, -0.29, -0.05), Color(0.1, 0.1, 0.11), main.ambient + 2.0, Vector3(-0.18, 0, 0))


func add_umbrella() -> void:
	var uc: Color = [Color(0.1, 0.1, 0.12), Color(0.55, 0.1, 0.12), Color(0.1, 0.25, 0.55), Color(0.85, 0.75, 0.2)][randi() % 4]
	_part(torso, _cyl(0.012, 0.012, 0.85, 6), Vector3(0.12, 0.85, -0.12), Color(0.15, 0.15, 0.15), main.ambient)
	_part(torso, _cyl(0.02, 0.55, 0.22, 16), Vector3(0.12, 1.28, -0.12), uc, main.ambient)


static func clean_look(m, out: Dictionary) -> Dictionary:
	"""game.gd: jacket colour, size and build of a player (3D-4.12, figur.gd)"""
	return Figur.clean_look(m, out)


static func tag(p: Dictionary, col: Color) -> void:
	"""game.gd: name, role and team colour above the head of a player - only players and the operator see it"""
	Figur.tag(p, col)


func _person_extras(jacket: Color, cloth_t: float) -> void:
	"""bike, pram, pizza box, police vest (3D-3.39)"""
	match variant:
		"police":
			for y in [0.18, 0.4]:                                              # reflective stripes, a cap
				_part(torso, _caps(0.21, 0.36), Vector3(0, y, 0), Color(0.85, 0.9, 0.2), cloth_t, Vector3.ZERO, Vector3(1.08, 0.12, 0.7))
			_part(head, _cyl(0.12, 0.12, 0.06, 16), Vector3(0, 0.25, 0), Color(0.08, 0.1, 0.2), 27.0)
			_part(head, _box(0.2, 0.015, 0.1), Vector3(0, 0.225, -0.1), Color(0.05, 0.05, 0.05), 27.0)
			if main.is_dark() and not preview:
				add_torch()
		"courier":
			carry = true
			_part(torso, _box(0.36, 0.06, 0.36), Vector3(0, 0.18, -0.32), Color(0.85, 0.75, 0.55), 45.0)   # warm pizza box
			_part(torso, _box(0.34, 0.4, 0.22), Vector3(0, 0.3, 0.2), jacket.darkened(0.3), cloth_t)          # delivery bag
			_part(head, _sph(0.125, 0.16), Vector3(0, 0.22, 0.0), jacket.lightened(0.2), 26.0)               # helmet
		"escooter":                                                            # 3D-4.x: standing on an e-scooter (umgebung.gd)
			var sc := _pivot(body_root, Vector3.ZERO)
			_part(sc, _box(0.16, 0.05, 0.75), Vector3(0, 0.1, 0), Color(0.12, 0.12, 0.13), main.ambient + 3.0)
			_part(sc, _cyl(0.02, 0.02, 1.05, 6), Vector3(0, 0.6, -0.36), Color(0.2, 0.2, 0.22), main.ambient + 1.0, Vector3(-0.12, 0, 0))
			_part(sc, _cyl(0.014, 0.014, 0.48, 6), Vector3(0, 1.12, -0.42), Color(0.1, 0.1, 0.1), main.ambient, Vector3(0, 0, PI / 2))
			for z in [-0.38, 0.36]:
				var we := _pivot(sc, Vector3(0, 0.1, z))
				_part(we, _cyl(0.1, 0.1, 0.05, 14), Vector3.ZERO, Color(0.06, 0.06, 0.06), main.ambient + 5.0, Vector3(0, 0, PI / 2))
				wheels.append([we, 0.1])
			body_root.position.y = 0.12
		"wheelchair":                                                          # 3D-4.x: sitting in a wheelchair (umgebung.gd)
			var wc := _pivot(body_root, Vector3.ZERO)
			_part(wc, _box(0.46, 0.05, 0.45), Vector3(0, 0.5, 0.02), Color(0.15, 0.15, 0.18), main.ambient + 2.0)
			_part(wc, _box(0.46, 0.45, 0.04), Vector3(0, 0.78, 0.24), Color(0.15, 0.15, 0.18), main.ambient + 2.0)
			for sx in [-0.27, 0.27]:
				var ww := _pivot(wc, Vector3(sx, 0.3, 0.1))
				_part(ww, _cyl(0.3, 0.3, 0.03, 18), Vector3.ZERO, Color(0.08, 0.08, 0.08), main.ambient + 3.0, Vector3(0, 0, PI / 2))
				wheels.append([ww, 0.3])
				_part(wc, _cyl(0.06, 0.06, 0.03, 10), Vector3(sx * 0.8, 0.06, -0.3), Color(0.08, 0.08, 0.08), main.ambient + 3.0, Vector3(0, 0, PI / 2))
			body_root.position.y = -0.38
		"stroller":
			var pr := _pivot(body_root, Vector3(0, 0, -0.85))
			_part(pr, _box(0.5, 0.32, 0.75), Vector3(0, 0.62, 0), Color(0.2, 0.25, 0.32), main.ambient + 2.0)
			_part(pr, _sph(0.3, 0.3), Vector3(0, 0.82, 0.2), Color(0.18, 0.22, 0.3), main.ambient + 2.0, Vector3.ZERO, Vector3(0.85, 1.0, 1.0))   # hood
			_part(pr, _sph(0.08), Vector3(0, 0.8, -0.05), Color(0.95, 0.8, 0.7), 34.0)                         # the baby, warm
			_part(pr, _cyl(0.015, 0.015, 0.5, 6), Vector3(0, 0.95, 0.5), Color(0.1, 0.1, 0.1), main.ambient, Vector3(0, 0, PI / 2))   # handle
			for sx in [-0.22, 0.22]:
				_part(pr, _cyl(0.015, 0.015, 0.5, 6), Vector3(sx, 0.75, 0.42), Color(0.1, 0.1, 0.1), main.ambient, Vector3(-0.6, 0, 0))
				for z in [-0.28, 0.3]:
					var w := _pivot(pr, Vector3(sx * 1.05, 0.14, z))
					_part(w, _cyl(0.14, 0.14, 0.04, 14), Vector3.ZERO, Color(0.08, 0.08, 0.08), main.ambient + 3.0, Vector3(0, 0, PI / 2))
					wheels.append([w, 0.14])
		"cyclist":
			var bk := _pivot(body_root, Vector3.ZERO)
			var fc: Color = [Color(0.1, 0.4, 0.75), Color(0.75, 0.1, 0.1), Color(0.15, 0.15, 0.15), Color(0.9, 0.9, 0.9)][randi() % 4]
			for z in [-0.55, 0.55]:
				var w2 := _pivot(bk, Vector3(0, 0.34, z))
				_part(w2, _cyl(0.34, 0.34, 0.035, 20), Vector3.ZERO, Color(0.06, 0.06, 0.06), main.ambient + 4.0, Vector3(0, 0, PI / 2))
				_part(w2, _cyl(0.05, 0.05, 0.05, 8), Vector3.ZERO, Color(0.6, 0.6, 0.62), main.ambient + 2.0, Vector3(0, 0, PI / 2))
				wheels.append([w2, 0.34])
			_part(bk, _cyl(0.022, 0.022, 0.75, 6), Vector3(0, 0.55, -0.05), fc, main.ambient + 1.0, Vector3(PI / 2 - 0.25, 0, 0))   # top tube
			_part(bk, _cyl(0.022, 0.022, 0.62, 6), Vector3(0, 0.48, 0.12), fc, main.ambient + 1.0, Vector3(0.35, 0, 0))            # seat tube
			_part(bk, _cyl(0.022, 0.022, 0.6, 6), Vector3(0, 0.48, -0.45), fc, main.ambient + 1.0, Vector3(-0.3, 0, 0))            # fork
			_part(bk, _box(0.12, 0.04, 0.24), Vector3(0, 0.86, 0.08), Color(0.08, 0.08, 0.08), main.ambient + 3.0)              # saddle
			_part(bk, _cyl(0.016, 0.016, 0.5, 6), Vector3(0, 0.98, -0.5), Color(0.1, 0.1, 0.1), main.ambient, Vector3(0, 0, PI / 2))   # handlebar
			_part(head, _sph(0.12, 0.14), Vector3(0, 0.23, 0.0), fc.lightened(0.3), 27.0)                          # helmet
			body_root.position.y = -0.06
			if not preview:                                                    # 3D-3.95: bike lamps (on at night)
				var fl := MeshInstance3D.new()
				fl.mesh = _sph(0.035)
				var flm := StandardMaterial3D.new()
				flm.albedo_color = Color(1, 1, 0.95)
				flm.emission_enabled = true
				flm.emission = Color(1, 1, 0.95)
				fl.material_override = flm
				fl.position = Vector3(0, 0.8, -0.62)
				bk.add_child(fl)
				var rl := MeshInstance3D.new()
				rl.mesh = _sph(0.03)
				var rlm := StandardMaterial3D.new()
				rlm.albedo_color = Color(0.9, 0.05, 0.05)
				rlm.emission_enabled = true
				rlm.emission = Color(1, 0.05, 0.05)
				rl.material_override = rlm
				rl.position = Vector3(0, 0.75, 0.62)
				bk.add_child(rl)
				var bl := SpotLight3D.new()
				bl.spot_range = 12.0
				bl.spot_angle = 22.0
				bl.position = Vector3(0, 0.8, -0.64)
				bl.rotation = Vector3(-0.12, 0, 0)
				bk.add_child(bl)
				bike_lamp = [bl, flm, rlm]


func _build_animal() -> void:
	# height of the back, body length, colour, body temperature (fur), leg thickness
	# 3D-4.x «Tiere» (31.10.2026): sizes of the real animals - the back is at about 1.32 × the first value (body radius on top).
	# Schulterhöhe: Rotfuchs 35–40 cm, Reh 60–75 cm, Wildschwein 55–100 cm, Hauskatze 25–30 cm, Dachs 25–30 cm, Feldhase ~30 cm
	# 3D-4.45: the fur temperature comes from Waerme.animal(kind, ambient, "body", sun) (waerme.gd) for every kind it knows;
	# the 4th value below is only the fallback for kinds not in waerme.gd (and with «Wärmebild wie echt» off, as before).
	# (Wildtier Schweiz / Schweizerische Vogelwarte-Steckbriefe, Wikipedia-Artikel der Arten). Until 3D-4.26 the deer had
	# the size of a red deer (1.25 m), the fox, badger and cat were a quarter too tall.
	var spec := {"fox": [0.31, 0.62, Color(0.82, 0.38, 0.12), 28.0, 0.03], "deer": [0.55, 1.0, Color(0.58, 0.4, 0.23), 29.0, 0.032],
			"boar": [0.58, 1.05, Color(0.22, 0.19, 0.16), 28.0, 0.07], "cat": [0.22, 0.4, Color(0.35, 0.33, 0.3), 29.0, 0.022],
			"dog": [0.5, 0.7, Color(0.45, 0.35, 0.22), 30.0, 0.045], "badger": [0.22, 0.7, Color(0.42, 0.42, 0.42), 28.0, 0.045],
			"hare": [0.28, 0.42, Color(0.55, 0.45, 0.32), 30.0, 0.03], "hedgehog": [0.12, 0.26, Color(0.35, 0.28, 0.2), 27.0, 0.02],
			# 3D-3.27: wolf, marten, squirrel
			"wolf": [0.66, 1.0, Color(0.5, 0.48, 0.44), 30.0, 0.05], "marten": [0.17, 0.48, Color(0.34, 0.22, 0.12), 30.0, 0.02],
			"squirrel": [0.13, 0.2, Color(0.62, 0.28, 0.1), 31.0, 0.014],
			# 3D-3.39: cow, sheep, horse, chamois, ibex, lynx
			"cow": [1.05, 1.6, Color(0.95, 0.93, 0.9), 32.0, 0.06], "sheep": [0.55, 0.85, Color(0.9, 0.88, 0.8), 29.0, 0.032],
			"horse": [1.25, 1.55, Color(0.45, 0.28, 0.15), 32.0, 0.06], "chamois": [0.7, 0.9, Color(0.38, 0.29, 0.2), 30.0, 0.035],
			"ibex": [0.8, 1.05, Color(0.52, 0.45, 0.36), 30.0, 0.045], "lynx": [0.55, 0.8, Color(0.72, 0.56, 0.38), 30.0, 0.045]}
	var s: Array = spec.get(kind, spec["fox"])
	var hb: float = s[0]
	var L: float = s[1]
	var col: Color = s[2]
	if kind == "cat":
		col = [Color(0.35, 0.33, 0.3), Color(0.85, 0.5, 0.2), Color(0.1, 0.1, 0.1), Color(0.9, 0.88, 0.85)][randi() % 4]
	elif kind == "dog":
		col = [Color(0.45, 0.35, 0.22), Color(0.1, 0.1, 0.1), Color(0.85, 0.75, 0.55), Color(0.6, 0.55, 0.5)][randi() % 4]
	elif kind == "cow":
		col = [Color(0.95, 0.93, 0.9), Color(0.55, 0.36, 0.2), Color(0.7, 0.55, 0.4)][randi() % 3]
	elif kind == "horse":
		col = [Color(0.45, 0.28, 0.15), Color(0.2, 0.14, 0.1), Color(0.75, 0.72, 0.68), Color(0.6, 0.42, 0.25)][randi() % 4]
	col = col.lerp(col.lightened(0.15), randf())
	var t: float = s[3]
	if main.simreal != null and main.simreal.th_real and Waerme.has_animal(kind):   # 3D-4.26: fur insulates (waerme.gd)
		var sun_k: float = 0.0 if main.is_dark() else clampf(main.sun_el() / 50.0, 0.0, 1.0) * (1.0 - main.clouds())
		t = Waerme.animal(kind, main.ambient, "body", sun_k) + 1.5   # +1.5: the parts below are 1-5 K cooler than the body (legs, tail)
	var lw: float = s[4]
	var sc := randf_range(0.9, 1.1)
	body_root.scale = Vector3.ONE * sc
	var bodyr := hb * (0.32 if kind != "boar" else 0.45)
	if kind in ["cow", "sheep"]:
		bodyr = hb * 0.42
	if kind == "hedgehog":
		bodyr = 0.11
	if kind == "badger":
		bodyr = hb * 0.52                        # 3D-4.x: a low, broad body on short legs
	body_h = hb * sc
	body_r = max(L * 0.6, hb * 0.55) * sc
	radius = max(0.15, L * 0.45) * sc
	if kind == "hedgehog":
		_part(body_root, _sph(0.13, 0.18), Vector3(0, 0.1, 0), col, t - 6.0, Vector3.ZERO, Vector3(1, 1, 1.4))
		for i in range(26):                                                  # spines
			var a := randf() * TAU
			var e := randf_range(0.2, 1.3)
			var p := Vector3(cos(a) * 0.12 * cos(e), 0.1 + 0.09 * sin(e), sin(a) * 0.17 * cos(e))
			var sp := _part(body_root, _cyl(0.0, 0.012, 0.07, 4), p, Color(0.25, 0.2, 0.15), t - 8.0)
			sp.look_at_from_position(sp.position, p * 3.0 + Vector3(0, 0.2, 0), Vector3.UP)
		head = _pivot(body_root, Vector3(0, 0.08, -0.2))
		_part(head, _sph(0.05), Vector3.ZERO, Color(0.6, 0.5, 0.4), t)
		_part(head, _sph(0.015), Vector3(0, -0.01, -0.05), Color(0.05, 0.05, 0.05), t)
		for i in range(4):
			var p2 := _pivot(body_root, Vector3(0.07 * (1 if i % 2 == 0 else -1), 0.05, 0.08 if i < 2 else -0.08))
			_part(p2, _caps(lw, 0.06), Vector3(0, -0.02, 0), Color(0.3, 0.25, 0.2), t - 4.0)
			legs.append([p2, 1 if i in [0, 3] else -1, null])
		_eyes(head, 0.03, 0.01, -0.035)
		return
	_part(body_root, _caps(bodyr, L), Vector3(0, hb, 0), col, t, Vector3(PI / 2, 0, 0))
	# from 3D-2.8: a shaped body - chest in front, haunch behind, a darker back, legs thicker at the top
	var bulk: float = {"deer": 0.88, "boar": 1.02, "dog": 1.0}.get(kind, 1.02)
	_part(body_root, _sph(bodyr * bulk, bodyr * bulk * 2.2), Vector3(0, hb + bodyr * 0.05, -L * 0.3), col, t)        # chest / shoulders
	_part(body_root, _sph(bodyr * bulk * 0.96, bodyr * bulk * 2.1), Vector3(0, hb + bodyr * 0.08, L * 0.3), col.darkened(0.04), t)   # haunch
	_part(body_root, _caps(bodyr * 0.45, L * 0.95), Vector3(0, hb + bodyr * 0.68, 0), col.darkened(0.22), t - 1.0, Vector3(PI / 2, 0, 0), Vector3(1.0, 1.0, 0.5))  # darker back
	if kind in ["fox", "deer", "hare", "wolf"]:                               # light belly / chest
		_part(body_root, _caps(bodyr * 0.72, L * 0.65), Vector3(0, hb - bodyr * 0.42, -L * 0.05), col.lightened(0.55), t - 1.0, Vector3(PI / 2, 0, 0))
	if kind == "boar":                                                         # bristle ridge
		_part(body_root, _box(0.06, 0.08, L * 0.8), Vector3(0, hb + bodyr * 0.95, -L * 0.05), col.darkened(0.3), t - 3.0)
	if kind == "badger":
		_part(body_root, _caps(bodyr * 0.8, L * 0.9), Vector3(0, hb - bodyr * 0.3, 0), Color(0.12, 0.12, 0.12), t - 1.0, Vector3(PI / 2, 0, 0))
	if kind == "cow":                                                          # patches and the udder
		if col.r > 0.9:
			for i in range(6):
				var a := randf() * TAU
				_part(body_root, _sph(bodyr * 0.45, bodyr * 0.3), Vector3(cos(a) * bodyr * 0.95, hb + sin(a) * bodyr * 0.7, randf_range(-L * 0.4, L * 0.4)),
						Color(0.08, 0.08, 0.08), t - 1.0, Vector3(0, 0, a + PI / 2), Vector3(1.4, 1.0, 1.4))
		_part(body_root, _sph(bodyr * 0.32), Vector3(0, hb - bodyr * 0.9, L * 0.3), Color(0.95, 0.7, 0.7), t + 2.0, Vector3.ZERO, Vector3(1.0, 0.8, 1.2))
	if kind == "sheep":                                                        # thick wool
		for i in range(10):
			_part(body_root, _sph(bodyr * 0.55), Vector3(randf_range(-0.6, 0.6) * bodyr, hb + randf_range(-0.3, 0.75) * bodyr, randf_range(-0.45, 0.45) * L), col.darkened(randf() * 0.08), t - 4.0)
	if kind == "lynx":                                                         # spots
		for i in range(12):
			var a2 := randf() * PI
			_part(body_root, _sph(0.025), Vector3(cos(a2) * bodyr * 1.0, hb + sin(a2) * bodyr * 0.9, randf_range(-0.4, 0.4) * L), col.darkened(0.55), t - 1.0)
	if kind == "horse":                                                        # mane along the neck comes below
		pass
	# «Gelenke» (31.10.2026): legs with a joint in the middle - in front the wrist (carpus, the paw folds back), behind the
	# hock (it points backwards, the paw swings forward), a ball in the joint, thinner below; hoofed animals also a fetlock.
	# The paws stay on the ground while walking (_animal_ground). Same height and stance as before.
	var hoofed: bool = kind in ["deer", "boar", "cow", "sheep", "horse", "chamois", "ibex"]
	var lt := Quality.lite()
	_paws.clear()
	for i in range(4):
		var fx := 0.6 * bodyr * (1 if i % 2 == 0 else -1)
		var fz := (-L * 0.38) if i < 2 else (L * 0.38)
		var p := _pivot(body_root, Vector3(fx, hb, fz))
		var legc: Color = Color(0.1, 0.08, 0.07) if kind in ["fox", "sheep"] else col.darkened(0.25)
		var hare_back := kind == "hare" and i >= 2
		var paw_c: Color = legc.darkened(0.3)
		if hare_back:                                                       # the long hind feet of the hare: as before
			_part(p, _caps(lw * 1.6, hb * 0.55), Vector3(0, -hb / 3.0, 0), legc, t - 4.0)
			_part(p, _sph(lw * 1.2), Vector3(0, -hb + lw * 1.2, -lw * 0.6), paw_c, t - 5.0)
			legs.append([p, 1 if i in [0, 3] else -1, null])
			_paws.append([p, null, Vector3(0, -hb + lw * 1.2, -lw * 0.6), lw * 1.2])
			continue
		var front := i < 2
		_part(p, _caps(lw * 1.75, hb * 0.48), Vector3(0, -hb * 0.17, 0.0 if front else lw * 0.4), col, t - 1.0)   # upper leg in the colour of the body
		# the joint: front low (wrist), behind a little higher and backwards (hock)
		var kp := Vector3(0, -hb * (0.7 if front else 0.62), 0.0 if front else hb * 0.11)
		var paw := Vector3(0, -hb + lw * 1.2, -lw * 0.6 if front else hb * 0.015 - lw * 0.6)   # centre of the paw: its bottom on the ground
		_limb(p, Vector3(0, -hb * 0.12, 0.0 if front else lw * 0.3), kp, lw * 1.3, lw * 1.0, legc, t - 4.0)
		var kn := _pivot(p, kp)
		if front:
			kn.rotation.y = PI                                              # the front paw folds backwards (like Maggie)
		var pk: Vector3 = kn.basis.inverse() * (paw - kp)                   # the paw seen from the joint
		_part(kn, _ball(lw * 1.1), Vector3.ZERO, legc, t - 4.0)             # wrist / hock
		var fet := pk + Vector3(0, lw * 1.6, 0) if hoofed else pk
		_limb(kn, Vector3(0, -lw * 0.2, 0), fet, lw * 0.95, lw * 0.78, legc, t - 4.5)   # cannon bone, thinner
		if hoofed and not lt:
			_part(kn, _ball(lw * 0.85), fet, legc, t - 4.5)                 # fetlock
		_part(kn, _sph(lw * 1.2), pk, paw_c, t - 5.0)                       # paw / hoof
		legs.append([p, 1 if i in [0, 3] else -1, kn])
		_paws.append([p, kn, pk, lw * 1.2])
	_paw_rest = _lowest_paw()
	var head_y := hb + bodyr * 0.4
	var head_z := -L * 0.55 - bodyr * 0.4
	head = _pivot(body_root, Vector3(0, hb + bodyr * 0.2, -L * 0.45))
	var hy := head_y - head.position.y
	var hz := head_z - head.position.z
	if kind == "deer":
		_part(head, _caps(0.07, 0.6), Vector3(0, 0.25, -0.05), col, t, Vector3(-0.5, 0, 0))     # neck
		hy = 0.55
		hz = -0.18
	elif kind in ["horse", "chamois", "ibex"]:                                  # a neck like the deer, the horse a strong one
		var nk: float = {"horse": 0.13, "chamois": 0.07, "ibex": 0.09}[kind]
		var nl: float = {"horse": 0.72, "chamois": 0.4, "ibex": 0.42}[kind]
		var na := -0.75 if kind == "horse" else -0.6
		_part(head, _caps(nk, nl), Vector3(0, nl * 0.4 * cos(na), nl * 0.4 * sin(na)), col, t, Vector3(na, 0, 0))
		hy = nl * 0.82 * cos(na)
		hz = nl * 0.82 * sin(na)
		if kind == "horse":
			_part(head, _box(0.05, nl * 0.9, 0.12), Vector3(0, nl * 0.45 * cos(na), nl * 0.45 * sin(na) + 0.08), Color(0.1, 0.08, 0.06), t - 4.0, Vector3(na, 0, 0))   # mane
	var hr := bodyr * (0.75 if kind != "boar" else 0.9)
	if kind == "deer":
		hr = 0.12                                                          # a slim head on the long neck
	elif kind in ["horse", "cow"]:
		hr = 0.17 if kind == "horse" else 0.2
	elif kind in ["chamois", "ibex", "sheep"]:
		hr = 0.1 if kind != "sheep" else 0.12
	_part(head, _sph(hr), Vector3(0, hy, hz), col, t + 2.0)
	if kind == "marten":                                                       # the cream patch on the throat
		_part(body_root, _sph(bodyr * 0.7), Vector3(0, hb - bodyr * 0.1, -L * 0.42), Color(0.93, 0.85, 0.6), t, Vector3.ZERO, Vector3(1.0, 0.9, 1.4))
	if kind in ["fox", "dog", "cat", "badger", "hare", "wolf", "marten", "squirrel", "cow", "sheep", "lynx"]:   # neck
		_part(head, _caps(hr * 0.62, max(0.05, Vector2(hy, hz).length()) + hr * 0.6), Vector3(0, hy * 0.5, hz * 0.5), col, t + 1.0, Vector3(-PI / 2 + atan2(hy, -hz), 0, 0))
	if kind == "fox":                                                          # white chin and cheeks
		_part(head, _sph(hr * 0.55), Vector3(0, hy - hr * 0.55, hz - hr * 0.55), Color(0.95, 0.93, 0.88), t + 1.0, Vector3.ZERO, Vector3(1.4, 0.8, 1.2))
	if kind in ["cow", "chamois", "ibex", "sheep", "horse"]:                     # ears to the side / up
		for s7 in [-1, 1]:
			var ear3 := PrismMesh.new()
			ear3.size = Vector3(hr * 0.5, hr * (1.1 if kind == "horse" else 0.7), hr * 0.18)
			_part(head, ear3, Vector3(hr * 0.75 * s7, hy + hr * (0.8 if kind == "horse" else 0.45), hz + hr * 0.2), col.darkened(0.15) if kind != "sheep" else Color(0.15, 0.13, 0.12), t - 2.0, Vector3(0, 0, -0.9 * s7 if kind in ["cow", "sheep"] else -0.2 * s7))
	if kind == "cow":                                                          # short horns
		for s8 in [-1, 1]:
			_part(head, _cyl(0.008, 0.025, 0.14, 6), Vector3(hr * 0.6 * s8, hy + hr * 0.75, hz + hr * 0.1), Color(0.9, 0.88, 0.78), t - 8.0, Vector3(0, 0, -1.0 * s8))
	if kind == "chamois":                                                      # small black hooked horns
		for s8 in [-1, 1]:
			_part(head, _cyl(0.006, 0.014, 0.16, 5), Vector3(hr * 0.3 * s8, hy + hr * 1.3, hz + hr * 0.1), Color(0.05, 0.05, 0.05), t - 8.0, Vector3(0.15, 0, 0))
			_part(head, _cyl(0.004, 0.008, 0.07, 5), Vector3(hr * 0.3 * s8, hy + hr * 2.0, hz + hr * 0.4), Color(0.05, 0.05, 0.05), t - 8.0, Vector3(1.6, 0, 0))
	if kind == "ibex":                                                         # the big curved horns, backwards
		for s8 in [-1, 1]:
			for i in range(5):
				var a3 := 0.25 + i * 0.32
				_part(head, _cyl(0.022 - i * 0.003, 0.026 - i * 0.003, 0.13, 6), Vector3(hr * 0.3 * s8, hy + hr * 0.9 + sin(a3) * 0.2, hz + hr * 0.1 + (1.0 - cos(a3)) * 0.25),
						Color(0.45, 0.4, 0.32), t - 8.0, Vector3(a3, 0, 0))
	if kind == "lynx":                                                         # ear tufts, whiskers
		for s8 in [-1, 1]:
			_part(head, _cyl(0.004, 0.006, 0.06, 4), Vector3(hr * 0.5 * s8, hy + hr * 1.5, hz), Color(0.05, 0.05, 0.05), t - 6.0)
	if kind == "boar" or kind == "badger":                                     # small round ears
		for s6 in [-1, 1]:
			_part(head, _sph(hr * 0.25), Vector3(hr * 0.55 * s6, hy + hr * 0.7, hz + hr * 0.2), col.darkened(0.2), t - 2.0, Vector3.ZERO, Vector3(1.0, 1.2, 0.4))
	var snout := col.darkened(0.1) if kind != "fox" else col
	if kind == "sheep":
		snout = Color(0.15, 0.13, 0.12)
		_part(head, _sph(hr * 1.02), Vector3(0, hy, hz), Color(0.15, 0.13, 0.12), t + 2.0)               # dark face
	if kind == "cow":
		snout = Color(0.85, 0.65, 0.6)
	_part(head, _caps(hr * 0.45, hr * 1.6), Vector3(0, hy - hr * 0.2, hz - hr * 0.9), snout, t + 1.0, Vector3(PI / 2, 0, 0))
	_part(head, _sph(hr * 0.16), Vector3(0, hy - hr * 0.15, hz - hr * 1.7), Color(0.05, 0.05, 0.05), t)         # nose
	if kind == "boar":                                                         # snout disc and tusks
		_part(head, _cyl(hr * 0.32, hr * 0.32, 0.03, 12), Vector3(0, hy - hr * 0.2, hz - hr * 1.72), Color(0.45, 0.35, 0.32), t, Vector3(PI / 2, 0, 0))
		for s2 in [-1, 1]:
			_part(head, _cyl(0.0, 0.012, 0.07, 5), Vector3(hr * 0.3 * s2, hy - hr * 0.3, hz - hr * 1.35), Color(0.95, 0.93, 0.85), t - 6.0, Vector3(-0.6, 0, 0.3 * s2))
	if kind == "badger":                                                       # white stripes on the head
		for s2 in [-1, 1]:
			_part(head, _box(hr * 0.25, hr * 0.3, hr * 1.8), Vector3(hr * 0.35 * s2, hy + hr * 0.6, hz - hr * 0.3), Color(0.92, 0.92, 0.9), t)
	_eyes(head, hr * 0.13, hr * 0.45, hz - hr * 0.75, hy + hr * 0.25)
	var floppy := kind == "dog" and randf() < 0.5
	if kind in ["fox", "cat", "dog", "wolf", "marten", "squirrel", "lynx"] and not floppy:   # pointed ears (fox: black tips)
		for s3 in [-1, 1]:
			var ear := PrismMesh.new()
			ear.size = Vector3(hr * 0.6, hr * 0.8, hr * 0.25)
			_part(head, ear, Vector3(hr * 0.5 * s3, hy + hr * 0.95, hz), col.darkened(0.2), t - 2.0)
			if kind == "fox":
				var tip := PrismMesh.new()
				tip.size = Vector3(hr * 0.25, hr * 0.32, hr * 0.27)
				_part(head, tip, Vector3(hr * 0.5 * s3, hy + hr * 1.23, hz), Color(0.08, 0.06, 0.05), t - 3.0)
	if floppy:                                                                 # hanging ears
		for s3 in [-1, 1]:
			_part(head, _caps(hr * 0.22, hr * 1.2), Vector3(hr * 0.85 * s3, hy - hr * 0.1, hz + hr * 0.1), col.darkened(0.3), t - 2.0, Vector3(0, 0, 0.25 * s3), Vector3(0.6, 1.0, 1.0))
	if kind == "hare":                                                         # long ears
		for s3 in [-1, 1]:
			_part(head, _caps(hr * 0.22, hr * 2.4), Vector3(hr * 0.3 * s3, hy + hr * 1.4, hz + hr * 0.2), col, t - 2.0, Vector3(0.25, 0, 0.15 * s3))
	if kind == "deer":
		for s4 in [-1, 1]:
			var ear2 := PrismMesh.new()
			ear2.size = Vector3(0.08, 0.16, 0.03)
			_part(head, ear2, Vector3(0.08 * s4, hy + 0.13, hz + 0.05), col, t - 2.0, Vector3(0, 0, 0.5 * s4))
		if randf() < 0.4:                                                      # a buck: antlers
			for s5 in [-1, 1]:
				_part(head, _cyl(0.008, 0.014, 0.24, 5), Vector3(0.05 * s5, hy + 0.2, hz + 0.02), Color(0.55, 0.45, 0.32), t - 8.0, Vector3(0.2, 0, 0.25 * s5))
				_part(head, _cyl(0.005, 0.009, 0.1, 5), Vector3(0.09 * s5, hy + 0.27, hz - 0.03), Color(0.55, 0.45, 0.32), t - 8.0, Vector3(-0.6, 0, 0.3 * s5))
		_part(body_root, _sph(0.09), Vector3(0, hb + 0.05, L * 0.55), Color(0.95, 0.93, 0.9), t - 3.0)   # white rump
	# tails
	tail = _pivot(body_root, Vector3(0, hb, L * 0.5))
	if kind == "fox":
		_part(tail, _caps(bodyr * 0.55, L * 0.75), Vector3(0, -0.05, L * 0.3), col, t - 4.0, Vector3(PI / 2 + 0.35, 0, 0))
		_part(tail, _sph(bodyr * 0.45), Vector3(0, -0.17, L * 0.62), Color(0.95, 0.95, 0.92), t - 6.0)
	elif kind == "cat":
		_part(tail, _caps(lw * 0.8, L * 0.8), Vector3(0, 0.15, L * 0.1), col, t - 4.0, Vector3(0.2, 0, 0))
	elif kind == "dog":
		_part(tail, _caps(lw * 0.9, L * 0.45), Vector3(0, 0.1, L * 0.14), col, t - 4.0, Vector3(PI / 2 - 0.8, 0, 0))
	elif kind == "boar":
		_part(tail, _caps(0.015, 0.18), Vector3(0, -0.05, 0.05), col, t - 4.0, Vector3(0.3, 0, 0))
	elif kind == "hare":
		_part(tail, _sph(0.05), Vector3(0, 0.02, 0.0), Color(0.95, 0.95, 0.95), t - 4.0)
	elif kind == "wolf":                                                       # a bushy tail, hanging down
		_part(tail, _caps(bodyr * 0.42, L * 0.62), Vector3(0, -0.2, L * 0.16), col.darkened(0.1), t - 4.0, Vector3(0.45, 0, 0))
	elif kind == "marten":                                                     # long bushy tail, held low
		_part(tail, _caps(bodyr * 0.55, L * 0.75), Vector3(0, -0.03, L * 0.33), col.darkened(0.25), t - 4.0, Vector3(PI / 2 - 0.15, 0, 0))
	elif kind in ["cow", "horse"]:                                             # a long hanging tail (horse: full of hair)
		_part(tail, _caps(0.02 if kind == "cow" else 0.06, L * 0.5), Vector3(0, -0.3, 0.06), col.darkened(0.2) if kind == "cow" else Color(0.1, 0.08, 0.06), t - 4.0, Vector3(0.15, 0, 0))
		if kind == "cow":
			_part(tail, _sph(0.05, 0.12), Vector3(0, -0.6, 0.1), Color(0.1, 0.1, 0.1), t - 4.0)
	elif kind in ["lynx", "chamois", "ibex", "sheep"]:                         # short tails (lynx: black tip)
		_part(tail, _caps(0.035, 0.14), Vector3(0, -0.02, 0.06), col, t - 4.0, Vector3(0.6, 0, 0))
		if kind == "lynx":
			_part(tail, _sph(0.035), Vector3(0, -0.06, 0.12), Color(0.05, 0.05, 0.05), t - 4.0)
	elif kind == "squirrel":                                                   # the big tail, curled up over the back
		_part(tail, _caps(0.045, 0.22), Vector3(0, 0.1, 0.05), col, t - 4.0, Vector3(-0.3, 0, 0))
		_part(tail, _caps(0.05, 0.16), Vector3(0, 0.22, -0.02), col.darkened(0.1), t - 4.0, Vector3(-1.1, 0, 0))


func _eyes(parent: Node3D, r: float, x: float, z: float, y := 0.0) -> void:
	"""eyes: warm, and they shine in the light at night"""
	for s2 in [-1, 1]:
		var e := _part(parent, _sph(r), Vector3(x * s2, y, z), Color(0.05, 0.05, 0.05), 36.5)
		var em := StandardMaterial3D.new()
		em.albedo_color = Color(0.05, 0.05, 0.05)
		em.emission_enabled = true
		em.emission = Color(0.9, 0.95, 0.8)
		em.emission_energy_multiplier = 0.0
		e.material_override = em
		lights.append(em)


func _lowest_paw() -> float:
	"""«Gelenke»: height of the lowest paw in the space of body_root (with the legs as they are now) - 99 if unknown
	(no legs of actor.gd any more, e.g. Maggie builds her own body in maggie_hund.gd)"""
	if _paws.size() != legs.size():
		return 99.0
	var low := 99.0
	for i in range(_paws.size()):
		var e: Array = _paws[i]
		if not is_instance_valid(e[0]) or e[0] != legs[i][0] or (e[1] != null and not is_instance_valid(e[1])):
			_paws.clear()
			return 99.0
		var hp: Node3D = e[0]
		var pt: Vector3 = e[2]
		if e[1] != null:
			pt = (e[1] as Node3D).transform * pt
		low = minf(low, (hp.transform * pt).y - float(e[3]))   # the bottom of the paw (a ball)
	return low


func _build_car() -> void:
	if variant == "tractor":
		_build_tractor()
		return
	if variant == "moto":
		_build_moto()
		return
	if variant == "camper":
		if main.get("fahrzeuge") != null:
			main.fahrzeuge.build_camper(self)              # Paket «Fahrzeuge»: Wohnmobil
			return
		variant = "van"
	var van := variant == "van"
	var col: Color = [Color(0.6, 0.1, 0.1), Color(0.75, 0.75, 0.78), Color(0.08, 0.08, 0.1), Color(0.1, 0.25, 0.55), Color(0.85, 0.85, 0.85), Color(0.25, 0.35, 0.25)][randi() % 6]
	if van:
		col = [Color(0.92, 0.92, 0.9), Color(0.85, 0.75, 0.15), Color(0.1, 0.3, 0.6)][randi() % 3]
		_part(body_root, _box(1.95, 1.55, 3.3), Vector3(0, 1.3, 0.65), col, main.ambient + 3.0)        # the high cargo box
	_part(body_root, _box(1.75, 0.6, 4.2), Vector3(0, 0.6, 0), col, main.ambient + 4.0)
	_part(body_root, _box(1.6, 0.5, 2.1), Vector3(0, 1.15, 0.25), col.darkened(0.15), main.ambient + 2.0)
	_part(body_root, _box(1.5, 0.42, 0.05), Vector3(0, 1.15, -0.82), Color(0.15, 0.2, 0.25), main.ambient + 2.0, Vector3(-0.5, 0, 0))   # windscreen
	_part(body_root, _box(1.5, 0.4, 0.05), Vector3(0, 1.15, 1.32), Color(0.15, 0.2, 0.25), main.ambient + 2.0, Vector3(0.4, 0, 0))     # rear window
	for s in [-1, 1]:
		_part(body_root, _box(0.05, 0.36, 1.9), Vector3(0.81 * s, 1.15, 0.25), Color(0.15, 0.2, 0.25), main.ambient + 2.0)               # side windows
	_part(body_root, _box(1.5, 0.45, 0.6), Vector3(0, 0.75, -1.85), col, 75.0)            # hot engine (front)
	_part(body_root, _box(1.8, 0.18, 0.12), Vector3(0, 0.42, -2.12), Color(0.15, 0.15, 0.15), main.ambient + 3.0)   # bumpers
	_part(body_root, _box(1.8, 0.18, 0.12), Vector3(0, 0.42, 2.12), Color(0.15, 0.15, 0.15), main.ambient + 3.0)
	_part(body_root, _box(0.12, 0.12, 0.3), Vector3(0.5, 0.35, 2.15), Color(0.2, 0.2, 0.2), 90.0)  # exhaust
	for x in [-0.85, 0.85]:
		for z in [-1.35, 1.35]:
			_part(body_root, _cyl(0.33, 0.33, 0.22, 16), Vector3(x, 0.33, z), Color(0.05, 0.05, 0.05), main.ambient + 12.0, Vector3(0, 0, PI / 2))
			_part(body_root, _cyl(0.18, 0.18, 0.23, 12), Vector3(x, 0.33, z), Color(0.6, 0.6, 0.62), main.ambient + 10.0, Vector3(0, 0, PI / 2))
	for x2 in [-0.6, 0.6]:
		var hl := SpotLight3D.new()                       # headlights
		hl.position = Vector3(x2, 0.7, -2.15)
		hl.spot_range = 45.0
		hl.spot_angle = 24.0
		hl.light_energy = 0.0
		hl.light_color = Color(1.0, 0.95, 0.85)
		hl.shadow_enabled = false
		body_root.add_child(hl)
		lights.append(hl)
		var lamp := _part(body_root, _box(0.3, 0.12, 0.05), Vector3(x2, 0.72, -2.11), Color(1, 1, 0.9), main.ambient + 30.0)
		var lm := StandardMaterial3D.new()
		lm.albedo_color = Color(1, 1, 0.9)
		lm.emission_enabled = true
		lm.emission = Color(1, 0.97, 0.85)
		lm.emission_energy_multiplier = 0.0
		lamp.material_override = lm
		lights.append(lm)
		_part(body_root, _box(0.28, 0.1, 0.04), Vector3(x2, 0.72, 2.12), Color(0.7, 0.05, 0.05), main.ambient + 8.0)   # tail lights
	if main.simreal != null and not preview and not van:
		main.simreal.note_car(body_root, false)            # 3D-4.4: number plates that reflect


func _headlight(pos: Vector3) -> void:
	var hl := SpotLight3D.new()
	hl.position = pos
	hl.spot_range = 40.0
	hl.spot_angle = 26.0
	hl.light_energy = 0.0
	hl.light_color = Color(1.0, 0.95, 0.85)
	hl.shadow_enabled = false
	body_root.add_child(hl)
	lights.append(hl)
	var lp := _part(body_root, _box(0.22, 0.14, 0.05), pos + Vector3(0, 0, 0.02), Color(1, 1, 0.9), main.ambient + 30.0)
	var lm := StandardMaterial3D.new()
	lm.albedo_color = Color(1, 1, 0.9)
	lm.emission_enabled = true
	lm.emission = Color(1, 0.97, 0.85)
	lm.emission_energy_multiplier = 0.0
	lp.material_override = lm
	lights.append(lm)


func _build_tractor() -> void:
	var col: Color = [Color(0.15, 0.5, 0.2), Color(0.75, 0.12, 0.1), Color(0.2, 0.35, 0.6)][randi() % 3]
	_part(body_root, _box(0.9, 0.8, 2.0), Vector3(0, 1.0, -0.7), col, 70.0)                       # bonnet (warm engine)
	_part(body_root, _box(1.3, 0.25, 1.2), Vector3(0, 0.95, 0.65), col.darkened(0.2), main.ambient + 6.0)
	_part(body_root, _box(1.2, 1.3, 1.15), Vector3(0, 1.95, 0.65), Color(0.2, 0.25, 0.3), main.ambient + 8.0)   # cab (glass)
	_part(body_root, _box(1.3, 0.08, 1.25), Vector3(0, 2.62, 0.65), col, main.ambient + 4.0)
	_part(body_root, _cyl(0.05, 0.05, 1.2, 8), Vector3(0.35, 1.9, -1.2), Color(0.15, 0.15, 0.15), 120.0)        # exhaust, hot
	for sx in [-1.0, 1.0]:
		_part(body_root, _cyl(0.75, 0.75, 0.45, 18), Vector3(sx * 0.95, 0.75, 0.75), Color(0.07, 0.07, 0.07), main.ambient + 10.0, Vector3(0, 0, PI / 2))
		_part(body_root, _cyl(0.42, 0.42, 0.3, 14), Vector3(sx * 0.75, 0.42, -1.25), Color(0.07, 0.07, 0.07), main.ambient + 10.0, Vector3(0, 0, PI / 2))
		_part(body_root, _cyl(0.3, 0.3, 0.46, 12), Vector3(sx * 0.95, 0.75, 0.75), Color(0.85, 0.75, 0.2), main.ambient + 8.0, Vector3(0, 0, PI / 2))
		_headlight(Vector3(sx * 0.35, 1.25, -1.72))
	_part(body_root, _box(0.06, 0.06, 0.06), Vector3(0, 2.7, 0.65), Color(1.0, 0.6, 0.1), main.ambient + 5.0)   # orange beacon
	body_h = 2.6
	body_r = 1.6


func _build_moto() -> void:
	var col: Color = [Color(0.1, 0.1, 0.1), Color(0.8, 0.1, 0.1), Color(0.1, 0.3, 0.75), Color(0.9, 0.55, 0.1)][randi() % 4]
	for z in [-0.72, 0.72]:
		_part(body_root, _cyl(0.32, 0.32, 0.14, 18), Vector3(0, 0.32, z), Color(0.06, 0.06, 0.06), main.ambient + 10.0, Vector3(0, 0, PI / 2))
	_part(body_root, _box(0.32, 0.4, 1.0), Vector3(0, 0.62, 0.0), col, main.ambient + 4.0)
	_part(body_root, _box(0.3, 0.3, 0.45), Vector3(0, 0.5, -0.05), Color(0.3, 0.3, 0.32), 80.0)            # engine, hot
	_part(body_root, _cyl(0.05, 0.05, 0.8, 8), Vector3(0.2, 0.38, 0.45), Color(0.6, 0.6, 0.6), 110.0, Vector3(PI / 2, 0, 0))   # exhaust
	_part(body_root, _cyl(0.02, 0.02, 0.7, 6), Vector3(0, 1.05, -0.62), Color(0.1, 0.1, 0.1), main.ambient, Vector3(0, 0, PI / 2))
	# the rider (simple): legs, body, arms to the handlebar, helmet
	var rc: Color = [Color(0.1, 0.1, 0.1), Color(0.3, 0.3, 0.35), Color(0.6, 0.15, 0.1)][randi() % 3]
	for sx in [-1.0, 1.0]:
		_part(body_root, _caps(0.08, 0.6), Vector3(sx * 0.2, 0.7, -0.1), rc, 26.0, Vector3(1.2, 0, 0))
		_part(body_root, _caps(0.06, 0.6), Vector3(sx * 0.22, 1.12, -0.38), rc, 26.0, Vector3(1.0, 0, 0))
	_part(body_root, _caps(0.19, 0.6), Vector3(0, 1.15, 0.05), rc, 27.0, Vector3(-0.45, 0, 0))
	_part(body_root, _sph(0.15, 0.3), Vector3(0, 1.55, -0.15), Color(0.9, 0.9, 0.9) if randf() < 0.5 else col, 25.0)   # helmet
	_headlight(Vector3(0, 0.9, -0.95))
	body_h = 1.5
	body_r = 0.9


# ---- moving --------------------------------------------------------------------------------------------------------
func set_night(night: bool) -> void:
	if not bike_lamp.is_empty():
		bike_lamp[0].light_energy = 5.0 if night else 0.0
		bike_lamp[1].emission_energy_multiplier = 12.0 if night else 0.0
		bike_lamp[2].emission_energy_multiplier = 6.0 if night else 0.0
	if lamp != null:
		lamp.light_energy = 6.0 if night else 0.0
		lamp_mat.emission_energy_multiplier = 16.0 if night else 0.0
	for l in lights:
		if l is SpotLight3D:
			l.light_energy = 6.0 if night else 0.0
		elif l is StandardMaterial3D:
			if kind == "car":
				l.emission_energy_multiplier = 4.0 if night else 0.3
			else:
				l.emission_energy_multiplier = main.eye_shine(global_position) if night else 0.0


func scare() -> void:
	if fled or kind == "person" or kind == "car":
		return
	fled = true
	leader = null
	target = position - dir * 60.0                        # turn round and run
	speed *= 2.6
	route.clear()
	idle_until = 0.0
	wait_until = 0.0
	_face(target)


func is_animal() -> bool:
	return kind != "person" and kind != "car"


func _process(dt: float) -> void:
	_step(dt)
	if kind == "person" and not preview and main != null and main.is_dark():
		var tn: float = now_s() + float(get_instance_id() % 97)   # 3D-3.95: lights are not held still - they sweep
		if lamp != null and phone_out:
			lamp.rotation = Vector3(-1.2 + 0.25 * sin(tn * 1.1), 0.5 * sin(tn * 0.7), 0)
		if torch != null and torch.light_energy > 0.0:
			torch.rotation = Vector3(-0.5 + 0.2 * sin(tn * 0.9), 0.6 * sin(tn * 0.55), 0)
	if is_animal() and not preview and main != null and not lights.is_empty():
		_eye_t -= dt
		if _eye_t <= 0.0:                                # 3D-3.95: the eyes glow only when the animal looks into the light
			_eye_t = 0.2
			var base: float = main.eye_shine(global_position) if main.is_dark() else 0.0
			var f := 1.0
			if head != null and base > 0.06:
				var fw: Vector3 = -head.global_transform.basis.z
				var tc: Vector3 = (main.head.global_position - head.global_position).normalized()
				f = pow(maxf(0.0, fw.dot(tc)), 4.0)
			for l in lights:
				if l is StandardMaterial3D:
					l.emission_energy_multiplier = base * f
	if main != null and main.hilly() and not preview and is_inside_tree():
		position.y = main.ground_y(position.x, position.z)   # a real place (from 3D-3.4): on the hills
	if kontakt != null:
		_kontakt_t -= dt
		if _kontakt_t <= 0.0:
			_kontakt_t = 0.25
			Kontakt.tick(self, kontakt)                      # kontaktschatten.gd: schräg wie der Boden, länger beim Liegen
	if anim != null:
		anim.vor_sync(dt)                                    # anim_mensch.gd: up onto a step
	if fig != null:
		fig.sync(dt)                                         # 3D-4.12: the joints -> the bones, feet on the ground
	if anim != null:
		anim.nach_sync(dt)
	if tag_p != null:
		Figur.tag_tick(self, dt)


func _step(dt: float) -> void:
	if done or preview:
		return
	var now := now_s()
	if puppet:
		_animate(dt, cur_speed, now)
		return
	if controlled:
		_player(dt, now)
		return
	if demo >= 0.0:                                       # tests: on the spot
		cur_speed = demo
		_animate(dt, demo, now)
		return
	if _post_smooth:                                      # 3D-4.12: standing <-> crouching <-> crawling smoothly
		var wc := 1.0 if _want_p < prone and prone > 0.3 else _want_c   # getting up from the ground: over the crouch
		crouch = move_toward(crouch, wc, dt * 2.5)
		prone = move_toward(prone, _want_p, dt * 1.6)
		if is_equal_approx(crouch, _want_c) and is_equal_approx(prone, _want_p):
			_post_smooth = false
	if stars != null:
		_dizzy(dt, now)
	if leader != null:                                    # a dog on a walk: goes along with its person
		if not is_instance_valid(leader) or leader.done:
			leader = null
			done = true
			queue_free()
			return
		var off: Vector3 = leader.global_transform.basis * follow_off
		target = leader.position + off
		route.clear()
		if main.simreal != null and main.simreal.anim_real and now >= idle_until:   # 3D-4.4: a herd stops together
			if leader.kind == kind and now < leader.idle_until and leader.idle_kind != "":
				idle_kind = leader.idle_kind if randf() < 0.7 else ["look", "graze", "sniff"][randi() % 3]
				idle_until = leader.idle_until + randf_range(-0.5, 1.0)
			elif is_animal() and leader.kind == "person" and leader.cur_speed < 0.1 and randf() < 0.02:
				idle_kind = "sniff"                              # the dog sniffs while its person stands
				idle_until = now + randf_range(1.5, 4.0)
	if now < wait_until or now < idle_until:
		cur_speed = move_toward(cur_speed, 0.0, dt * 3.0)
		_turn(dt, true)
		_animate(dt, cur_speed, now)
		return
	var to := target - position
	to.y = 0
	var dist := to.length()
	if dist < 0.35 + (0.4 if leader != null else 0.0):
		if leader != null:
			cur_speed = move_toward(cur_speed, 0.0, dt * 3.0)
			_animate(dt, cur_speed, now)
			return
		_next_point(now)
		return
	# graze / look round now and then (not when fleeing, not cars, not on a walk)
	var real_a: bool = is_animal() and main.simreal != null and main.simreal.anim_real   # 3D-4.4: stop and sniff more often
	if kind != "car" and not fled and leader == null and now > next_idle and route.size() >= 0:
		next_idle = now + (randf_range(4.0, 11.0) if real_a else randf_range(8.0, 20.0))
		if randf() < (0.8 if real_a else (0.55 if is_animal() else 0.3)):
			var kinds: Array = {"person": ["look", "look", "phone", "bend"], "deer": ["graze", "graze", "look"], "boar": ["root", "graze"],
					"fox": ["sniff", "look"], "hare": ["sit_up", "graze"], "cat": ["sit", "look"], "dog": ["sniff", "sit"],
					"badger": ["root", "sniff"], "hedgehog": ["sniff"], "wolf": ["look", "sniff", "look"], "marten": ["sniff", "look"],
					"squirrel": ["sit_up", "look", "sit_up"], "cow": ["graze", "graze", "look"], "sheep": ["graze", "graze", "look"],
					"horse": ["graze", "look"], "chamois": ["look", "graze", "look"], "ibex": ["look", "graze"], "lynx": ["look", "sniff", "sit"]}.get(kind, ["look"])
			idle_kind = kinds[randi() % kinds.size()]
			idle_until = now + randf_range(2.0, 5.0)
			if is_animal() and main.is_dark() and main.eye_shine(global_position) > 0.5 and randf() < 0.6:
				idle_kind = "stare"                                  # 3D-3.95: in the light animals stop and stare into it (eyes glow)
				idle_until = now + randf_range(2.5, 6.0)
			if real_a and kind in ["deer", "chamois", "ibex"] and randf() < 0.35:
				idle_kind = "alert"                                  # 3D-4.4: head up high, ears to the noise, very still
				idle_until = now + randf_range(2.5, 6.0)
			look_yaw = randf_range(-0.8, 0.8)
			return
	idle_kind = ""
	dir = Vector3(to.x / dist, 0, to.z / dist)
	if privat and main.privat != null:                   # Wunsch Nr. 2: round your pitch, not across it (privatplatz.gd)
		var pd: Vector2 = main.privat.steer(self, Vector2(dir.x, dir.z))
		dir = Vector3(pd.x, 0, pd.y)
	# steering round obstacles (people and animals; cars stay on their way)
	if kind != "car" and main.avoid_on:
		avoid_t -= dt
		if avoid_t <= 0.0:
			avoid_t = 0.12
			var d2 := Vector2(dir.x, dir.z)
			if now < detour_until:
				d2 = d2.rotated(detour_sign * 1.3)
			var r3: Vector3 = main.avoid(Vector2(position.x, position.z), d2, radius, kind == "person", avoid_side if now < side_until else 0.0)
			avoid_dir = Vector2(r3.x, r3.y)
			if r3.z != 0.0 and (avoid_side != r3.z or now >= side_until):
				avoid_side = r3.z
				side_until = now + 2.5                   # keep going round on this side
			if kind == "person" and main.get("statisten") != null:
				avoid_dir = main.statisten.steer(self, avoid_dir)   # Paket «Statisten»: other figures, pass on the right
		if avoid_dir != Vector2.ZERO:
			dir = Vector3(avoid_dir.x, 0, avoid_dir.y)
	if privat and main.privat != null:                   # ... and the detours round obstacles never lead onto it
		var hd: Vector2 = main.privat.hold(self, Vector2(dir.x, dir.z))
		dir = Vector3(hd.x, 0, hd.y)
	var want: float = speed * main.time_scale_visitors() * (0.3 if prone > 0.5 else (0.6 if crouch > 0.5 else 1.0))
	if anim != null and kind == "person":
		want *= anim.tempo_k                             # anim_mensch.gd: uphill shorter steps, downhill braking
	if route.size() > 0 and typeof(route[0]) == TYPE_ARRAY and dist < 2.0:
		want *= max(0.35, dist / 2.0)                    # slows down before a stop
	if kind == "car" and main.get("fahrzeuge") != null and main.fahrzeuge.fz_real:
		cur_speed = main.fahrzeuge.drive(self, dt, want, dist)   # Paket «Fahrzeuge»: road / place speed, braking before corners
	else:
		cur_speed = move_toward(cur_speed, want, dt * (2.0 if kind != "car" else 3.0) * max(1.0, want))
	_turn(dt, false)
	var fwd := Vector3(-sin(heading), 0, -cos(heading))
	var step: float = cur_speed * dt
	position += fwd * min(step, dist)
	if kind != "car" and main.avoid_on:                   # never inside an object
		var q: Vector2 = main.keep_out(Vector2(position.x, position.z), radius, kind == "person")
		position.x = q.x
		position.z = q.y
	if privat and main.privat != null:
		position = main.privat.keep(self, position)
	# stuck? (against a fence, between trees) - try round the other side for a moment
	if now - stuck_t > 3.0:
		if position.distance_to(stuck_pos) < 0.4 and cur_speed > 0.05 and now > detour_until:
			detour_until = now + 1.8
			detour_sign = 1.0 if randf() < 0.5 else -1.0
			if position.distance_to(stuck_pos) < 0.1 and route.size() > 0 and randf() < 0.3:
				_next_point(now)                          # really stuck: skip this point
		stuck_t = now
		stuck_pos = position
	_animate(dt, cur_speed, now)


const PLAYER_SPEED := [1.5, 0.9, 0.45]   # walking: standing, crouching, crawling (m/s); running: × 2.3 (only standing)


static func _crawl_zug(u: float) -> Array:
	"""army crawl, one elbow (and the opposite knee): [progress 0 ahead … 1 back, lift 0..1]. First half of the cycle: on the
	ground, pulling back at an even pace (the body moves the same way - no skating); second half: lifted, forward again."""
	u = fposmod(u, 1.0)
	if u < 0.5:
		return [u / 0.5, 0.0]
	var r := (u - 0.5) / 0.5
	return [1.0 - smoothstep(0.0, 1.0, r), sin(PI * r)]


func player_speed_now() -> float:
	return cur_speed


func _player(dt: float, now: float) -> void:
	"""moved by the phone: direction from the joystick, posture from the buttons, never inside an object"""
	ctl_posture = clampi(ctl_posture, gear_pmin, gear_pmax)            # 3D-4.x: what the camouflage thing allows (gameplus.gd)
	var want_p := 1.0 if ctl_posture == 2 else 0.0
	var want_c := 1.0 if ctl_posture == 1 or (ctl_posture == 2 and prone < 0.9) or (want_p < prone and prone > 0.3) else 0.0   # 3D-4.12: over the crouch
	crouch = move_toward(crouch, want_c, dt * 2.5)
	prone = move_toward(prone, want_p, dt * 2.8)                      # «Frei erkunden» (owner): down / up in about 0.35 s
	var mv := ctl_move.limit_length(1.0)
	if frozen:
		mv = Vector2.ZERO
	var top: float = PLAYER_SPEED[ctl_posture] * (2.3 if ctl_run and ctl_posture == 0 and not gear_norun else 1.0) * gear_speed
	if run_top > 0.0 and ctl_run and ctl_posture == 0 and not gear_norun:
		top = run_top * gear_speed                                 # «Frei erkunden»: the chosen fast run (explore_person.gd)
	if power == "turbo" and now < power_until:
		top *= 1.45
	top *= 1.0 - 0.07 * handicap
	var want: float = top * mv.length()
	if mv.length() > 0.08:
		dir = Vector3(mv.x, 0, mv.y).normalized()
		want_heading = atan2(-dir.x, -dir.z)
		var diff: float = abs(wrapf(want_heading - heading, -PI, PI))
		want *= clamp(1.15 - diff / 1.8, 0.15, 1.0)            # a sharp turn: slow down, turn, go on (no turning on the spot at full speed)
		var rate: float = [7.0, 5.0, 2.2][ctl_posture] * (0.75 if cur_speed > 2.5 else 1.0)
		heading = rotate_toward(heading, want_heading, rate * dt)
		rotation.y = heading
	else:
		want_heading = heading
	var acc := maxf(1.0, top / 3.5) if run_top > 0.0 else 1.0   # fast run («Frei erkunden»): speeds up in about the same time
	cur_speed = move_toward(cur_speed, want, dt * acc * (4.0 if want > cur_speed else 6.0))   # starts a bit slower than it stops
	if cur_speed > 0.01:
		var mdir := Vector3(-sin(heading), 0, -cos(heading)).slerp(dir, 0.25) if mv.length() > 0.08 else Vector3(-sin(heading), 0, -cos(heading))
		var step := mdir.normalized() * cur_speed * dt
		var n := maxi(1, int(ceil(step.length() / 0.2)))        # fast: steps of at most 0.2 m - never through a thin wall
		for i in range(n):
			position += step / float(n)
			var q: Vector2 = main.keep_out(Vector2(position.x, position.z), radius, true, water_ok)
			position.x = q.x
			position.z = q.y
	speed = max(1.0, top)
	_animate(dt, cur_speed, now)


func _next_point(now: float) -> void:
	if route.size() > 0:
		var nxt = route.pop_front()
		if typeof(nxt) == TYPE_ARRAY:                     # [point, wait seconds, crouch, look at]
			target = nxt[0]
			wait_until = now + float(nxt[1])
			var wc := float(nxt[2]) if nxt.size() > 2 else 0.0
			_want_p = 1.0 if wc >= 1.5 else 0.0            # 3D-3.74: crouch 2 = crawling (a sneaking person)
			_want_c = minf(wc, 1.0)
			_post_smooth = true                            # 3D-4.12: goes down / gets up smoothly (_step)
			_face(nxt[3] if nxt.size() > 3 else target)
		else:
			target = nxt
			_want_c = 1.0 if hold_post >= 1 else 0.0         # P10 (menschen.gd): a sneaking / crawling gait stays down
			_want_p = 1.0 if hold_post >= 2 else 0.0
			_post_smooth = crouch != _want_c or prone != _want_p
			_face(target)
	else:
		done = true
		queue_free()


func _turn(dt: float, standing: bool) -> void:
	"""turn smoothly towards dir (cars a bit slower, small animals quicker)"""
	var want := atan2(-dir.x, -dir.z)
	var rate := 2.2 if kind == "car" else (6.0 if kind in ["cat", "hare", "hedgehog", "fox", "marten", "squirrel"] else 3.5)
	if kind == "car" and main.get("fahrzeuge") != null and main.fahrzeuge.fz_real:
		rate *= clampf(cur_speed / 1.5, 0.25, 1.0)        # Paket «Fahrzeuge»: a car does not turn on the spot
	if fled:
		rate *= 1.6
	if standing and now_s() < wait_until and crouch > 0.0:
		rate *= 0.6
	heading = lerp_angle(heading, want, clamp(rate * dt, 0.0, 1.0))
	rotation.y = heading


static func kurve_neigung(v: float, dreht: float) -> float:
	"""rad: so weit neigt man sich beim Laufen in die Kurve (v m/s, dreht rad/s, + = nach links), höchstens 10°"""
	return clampf(atan(v * dreht / 9.81) * 0.7, -deg_to_rad(10.0), deg_to_rad(10.0)) if v > 0.8 else 0.0


func _animate(dt: float, spd: float, now: float) -> void:
	"""walking, running, crawling, standing about - persons with hips and upper body swinging against each other (3D-2.7),
	animals with their own ways (hopping, jumping when fleeing, stalking, grazing, sniffing, rooting, sitting up)"""
	if anim != null:
		anim.vorher()                                     # anim_*.gd: its changes of the last frame back
	var gait: float = spd / max(0.3, speed if not fled else speed / 2.6)
	var amp: float
	if kind == "person":
		# steps matched to the speed (3D-3.21): the feet stay on the ground instead of sliding. A person walks with about
		# 1.8 steps per second at 1.4 m/s, runs with about 3; the step length gives the swing of the legs.
		var L: float = 0.92 * body_root.scale.y * (1.0 - 0.38 * crouch)
		var turning: bool = controlled and spd < 0.15 and abs(wrapf(want_heading - heading, -PI, PI)) > 0.15
		var fs: float = 0.0
		if prone > 0.5:
			fs = clamp(spd / (CRAWL_STROKE * body_root.scale.y), 0.0, 3.0)   # one half cycle = one pull of CRAWL_STROKE
		elif spd > 0.05:
			fs = clamp(0.95 + 0.6 * spd, 0.95, 3.3)
		elif turning:
			fs = 1.6                                                   # turning on the spot: small steps
		var stepl: float = spd / max(0.6, fs) if spd > 0.05 else (0.18 if turning else 0.0)
		var want_amp: float = asin(clamp(stepl / (2.0 * L), 0.0, 0.8))
		gait_amp = lerp(gait_amp, want_amp, clamp(dt * 8.0, 0.0, 1.0))
		gait_fs = lerp(gait_fs, fs, clamp(dt * 6.0, 0.0, 1.0))
		if gait_fs > 0.05 or (abs(sin(phase)) > 0.05 and prone < 0.5):   # lying still: the crawl stops where it is
			phase += dt * PI * max(gait_fs, 1.2 if gait_fs < 0.05 else 0.0)   # standing: the last step is finished
		amp = gait_amp
		lean_acc = lerp(lean_acc, clamp((spd - last_spd) / max(dt, 0.001) * 0.06, -0.15, 0.15), clamp(dt * 5.0, 0.0, 1.0))
		last_spd = spd
		var dreht: float = wrapf(heading - _kurve_hd, -PI, PI) / maxf(dt, 0.001)
		_kurve_hd = heading
		kurve_lage = lerpf(kurve_lage, kurve_neigung(spd, dreht) if controlled else 0.0, clampf(dt * 5.0, 0.0, 1.0))
	else:
		phase += dt * spd * (9.0 if kind in ["cat", "hedgehog", "hare", "marten", "squirrel"] else 6.5) / max(0.5, body_root.scale.y)
		amp = clamp(spd / 1.2, 0.0, 1.0) * 0.55 * (1.0 + 0.25 * clamp(spd - 1.8, 0.0, 1.0))
	var sw := sin(phase) * amp
	var k: float = clamp(dt * 12.0, 0.0, 1.0)
	var idle: String = idle_kind if now < idle_until else ""
	var leap := kind == "deer" and fled and spd > 2.0                     # a fleeing deer jumps
	_lie_k = move_toward(_lie_k, 1.0 if idle == "lie" else 0.0, dt * (0.9 if idle == "lie" else 0.75))   # 3D-4.4: lying / standing up
	for l in legs:
		if kind == "person":
			break                                         # persons: legs in _animate_person (3D-3.24)
		var want: float = sw * l[1]
		if kind == "hare":
			want = sin(phase * 0.5) * amp * 1.6 * (1 if legs.find(l) < 2 else -1)
		elif leap:
			var air: float = abs(sin(phase * 0.5))
			want = (-0.7 if legs.find(l) < 2 else 0.8) * air + sw * 0.3
		elif kind == "person" and prone > 0.5:
			want = sw * l[1] * 0.5 + 0.2                                   # crawling: legs push a little
		if _lie_k > 0.0:
			want = lerpf(want, -1.45 if legs.find(l) < 2 else 1.45, _lie_k)   # folded under the body
		l[0].rotation.x = want
		if l.size() > 2 and l[2] != null:
			# «Gelenke»: the joint (wrist in front, hock behind) bends while the leg swings forward and lifts the paw - most
			# early in the swing, more when trotting / running; + = the right way for both (front paw back, hind paw forward)
			var bend: float = max(0.0, cos(phase + 0.3) * l[1]) * amp * (1.7 + (0.7 if spd > 2.2 else 0.0)) + 0.06 * amp + crouch * 1.4
			if leap:
				bend = 1.1 * abs(sin(phase * 0.5))                         # tucked in during the jump
			elif kind == "hare":
				bend = 0.5 * abs(sin(phase * 0.5)) * amp
			bend = lerpf(bend, 0.0, _lie_k)
			l[2].rotation.x = lerp(l[2].rotation.x, bend, k)
	if kind == "person":
		_animate_person(dt, spd, now, sw, amp, k, idle)
	elif kind != "car":
		if stars == null:
			var y: float = abs(sin(phase)) * 0.025 * clamp(gait, 0.0, 1.5)
			var rx := 0.0
			if kind == "hare":
				y = abs(sin(phase * 0.5)) * 0.14 * clamp(gait, 0.0, 1.5)          # hopping
			if leap:
				y = abs(sin(phase * 0.5)) * 0.5
				rx = cos(phase * 0.5) * 0.25 * sign(sin(phase * 0.5))
			if kind == "cat" and spd > 0.05 and spd < 0.9:
				y = -0.05                                                      # stalking: low
			match idle:
				"sit_up":
					rx = 0.85
					y = 0.04
				"sit":
					rx = 0.4
					y = -0.03
				"root":
					y = 0.01 * sin(now * 13.0)
			var ground := not leap and kind != "hare" and _lie_k <= 0.0 and idle not in ["sit", "sit_up"] and not _paws.is_empty()
			if ground:                                         # «Gelenke»: the paws stay on the ground (the swinging legs are shorter)
				var low := _lowest_paw()
				if low < 50.0:
					y = -(low - _paw_rest) * body_root.scale.y + (y if y < 0.0 else y * 0.3)
			if _lie_k > 0.0:
				y = lerpf(y, -body_h * 0.62, _lie_k)
			body_root.position.y = lerp(body_root.position.y, y, 1.0 if ground else k) if not leap and kind != "hare" else y
			body_root.rotation.x = lerp(body_root.rotation.x, rx, clamp(dt * 6.0, 0.0, 1.0))
	# head: grazing (down), rooting, sniffing, looking round, else forward
	if head != null:
		var hx := 0.0
		var hyaw := 0.0
		match idle:
			"graze":
				hx = -0.9 + 0.08 * sin(now * 3.0)
			"root":
				hx = -1.0 + 0.15 * sin(now * 12.0)
				hyaw = 0.25 * sin(now * 2.3)
			"sniff":
				hx = -0.55 + 0.08 * sin(now * 15.0)
				hyaw = 0.4 * sin(now * 1.7)
			"look":
				hyaw = look_yaw * sin(min(1.0, (idle_until - now)) * PI)
			"phone":
				hx = -0.25
			"photo":                                                     # Statisten: looks at the phone held up
				hx = 0.0
			"drink", "sitdrink":
				hx = 0.3 * maxf(0.0, sin(now * 0.9 + seed_t)) - 0.05
			"tie":
				hx = -0.6
			"talk":                                                      # P10: in a group - looks at the others, nods
				hyaw = look_yaw
				hx = 0.05 * sin(now * 2.0 + seed_t)
			"stare":                                                     # 3D-3.95: towards the camera
				var to_c: Vector3 = main.head.global_position - global_position
				hyaw = clampf(wrapf(atan2(-to_c.x, -to_c.z) - heading, -PI, PI), -1.3, 1.3)
				hx = 0.1
			"sit_up":
				hx = -0.6
			"lie":                                                       # 3D-4.4: lying, the head up now and then
				hx = 0.15 * sin(now * 0.4 + seed_t)
				hyaw = 0.5 * sin(now * 0.23 + seed_t)
			"alert":                                                     # 3D-4.4: head high, towards the camera
				var to_c2: Vector3 = main.head.global_position - global_position
				hyaw = clampf(wrapf(atan2(-to_c2.x, -to_c2.z) - heading, -PI, PI), -1.2, 1.2)
				hx = 0.45
		if kind == "person" and not controlled and idle == "" and not puppet and not preview:
			hyaw = _glance(now)                                         # 3D-4.12: looks round now and then
		if kind == "person" and (now < startle_until or emote == "caught" and now < emote_until):
			hx = 0.15
		if kind == "person" and idle == "":
			hx += 1.05 * clamp(prone, 0.0, 1.0) + 0.5 * clamp(crouch, 0.0, 1.0) * (1.0 - clamp(prone, 0.0, 1.0))   # crouching / lying: looks ahead
		head.rotation.x = lerp(head.rotation.x, hx, clamp(dt * 4.0, 0.0, 1.0))
		if kind == "person" and controlled and idle == "":
			hyaw = clamp(wrapf(want_heading - heading, -PI, PI), -0.75, 0.75)   # the head turns first, the body follows
		head.rotation.y = lerp(head.rotation.y, hyaw, clamp(dt * (6.0 if controlled else 3.0), 0.0, 1.0))
	if tail != null:
		if tail_wag >= 0.0:
			tail.rotation.y = sin(now * 11.0 + seed_t) * tail_wag
		else:
			tail.rotation.y = sin(now * (9.0 if kind == "dog" else 2.0)) * (0.5 if kind == "dog" else 0.15)
	if anim != null:
		anim.post(dt, spd, now, idle)                     # «Animationen verbessern»: idle, look, face, weather, actions


func _animate_person(dt: float, spd: float, now: float, sw: float, amp: float, k: float, idle: String) -> void:
	"""a person (rebuilt in 3D-3.24): joints bend like a human's - hip + = thigh forward, knee - = lower leg back,
	elbow + = forearm forward, torso - = leaning forward. Crouching = hips and knees bent, the body low and leaning
	forward, the head up; crawling = lying on the belly, arms reach forward in turn, the opposite knee is drawn up."""
	for w in wheels:                                               # bike and pram wheels turn
		w[0].rotation.x -= spd * dt / float(w[1])
	if variant == "cyclist":
		_animate_cyclist(dt, spd, k)
		return
	if variant in ["escooter", "wheelchair"]:
		_animate_ride(dt, spd, k)
		return
	var run_f: float = clamp((spd - 1.8) / 1.5, 0.0, 1.0)
	var jog := variant == "jogger"
	var em: String = emote if now < emote_until else ""
	var still: float = clamp(1.0 - spd / 0.2, 0.0, 1.0) * (1.0 - prone) * (0.0 if em != "" else 1.0)
	var c: float = clamp(crouch, 0.0, 1.0) * (1.0 - prone)
	if idle == "bend":
		c = max(c, 0.35)
	elif idle == "tie":                                            # Statisten: crouched down, tying a shoe
		c = max(c, 0.85)
	_sit_k = move_toward(_sit_k, 1.0 if idle in ["sit", "sitdrink"] and (not controlled or ctl_sit) else 0.0, dt * 1.4)   # P10: sits down / gets up (~0.7 s)
	var sit_k := smoothstep(0.0, 1.0, _sit_k)
	c *= 1.0 - sit_k
	var pr: float = clamp(prone, 0.0, 1.0)
	var kpr: float = smoothstep(0.3, 0.85, pr)                     # the crawl pose blends in while going down (no snapping)
	_crawl_m = move_toward(_crawl_m, clampf(spd / 0.2, 0.0, 1.0) if pr > 0.5 else 0.0, dt * 3.0)
	var cu: float = fposmod(phase / TAU, 1.0)
	var sc: float = body_root.scale.y
	var kl: float = 1.0 if not (now < startle_until or em == "caught") else 0.0
	# ---- legs: base pose of the crouch + the swing of the steps ----
	var hf: float = 1.05 * c                                       # thigh forward
	var kf: float = 1.8 * c                                        # knee bent
	var swing_k: float = 1.0 - 0.45 * c                            # crouched: shorter steps
	# «Gelenke» (31.10.2026): the knee bends much more while the leg swings forward (walking ~1 rad, running up to ~1.9),
	# a little in the stance (more when running), the foot stays flat on its ankle and rolls over heel and toes; the hips
	# go as low as the legs reach, so the feet neither sink into the ground nor float (crouching, kids, all speeds).
	var ext_rest: float = LEG_1 + LEG_2
	var ext_max := 0.0                                             # the longest leg (vertical): it stands on the ground
	for li in range(legs.size()):
		var l: Array = legs[li]
		var side: int = l[1]
		var hip_x: float
		var hip_z := 0.0
		var hip_y := 0.0                                           # (crawling: the thigh turned out - the knee bends along the ground)
		var knee_x: float
		var s := 0.0
		if pr < 1.0:
			s = sin(phase) * amp * side * swing_k * (1.0 - pr)
			var swing_fw: float = max(0.0, cos(phase + 0.3 - 0.6 * run_f) * side)   # this leg is swinging forward: the knee bends (walking: early in the swing most, running: still bent in front)
			var stance: float = max(0.0, -cos(phase) * side)             # this leg carries the weight: a little bent
			hip_x = hf + s
			knee_x = -(kf + minf(1.95 - 0.9 * c, swing_fw * amp * (2.3 + 1.2 * run_f) * (1.0 - 0.5 * c)) + stance * amp * (0.25 + 0.5 * run_f) + 0.05 * amp)
			if idle == "bend":
				knee_x = -0.6
		if kpr > 0.0:
			# belly crawl (army crawl): this knee draws up to the side while the opposite elbow reaches, and pushes back while
			# that elbow pulls - the same progress as the arm (_crawl_zug), so the knee does not skate either
			var lz: Array = _crawl_zug(cu + (0.5 if side > 0 else 0.0))
			var draw: float = (1.0 - float(lz[0])) * _crawl_m
			var c_hx: float = 0.05 + 0.32 * draw                         # (lying: + = towards the ground)
			var c_hz: float = side * (0.12 + 0.8 * draw)                  # the knee comes up at the side, on the ground
			var c_kx: float = -(0.1 + 0.7 * draw)
			hip_y = side * 1.35 * draw * kpr                              # turned out: the shin stays on the ground
			hip_x = lerpf(hip_x, c_hx, kpr)
			hip_z = lerpf(hip_z, c_hz, kpr)
			knee_x = lerpf(knee_x, c_kx, kpr)
		if sit_k > 0.0:                                                # P10: thigh level, shin down (on the ground: legs ahead)
			hip_x = lerpf(hip_x, 1.5 if sit_seat > 0.2 else 1.45, sit_k)
			knee_x = lerpf(knee_x, -1.45 if sit_seat > 0.2 else -0.3, sit_k)
			hip_z = lerpf(hip_z, 0.1 * side, sit_k)
		l[0].rotation.x = lerp(l[0].rotation.x, hip_x, k)
		l[0].rotation.z = lerp(l[0].rotation.z, hip_z, k)
		l[0].rotation.y = lerp(l[0].rotation.y, hip_y, k)
		l[2].rotation.x = lerp(l[2].rotation.x, knee_x, k)
		var h: float = l[0].rotation.x
		var kx: float = l[2].rotation.x
		var sw_now: float = h - hf                                     # the swing part (without the crouch)
		# the foot: flat on the ground, heel up behind, toes up in front (rolls over heel and toes)
		var fa: float = clampf(-(h + kx) + 0.4 * sw_now, -0.9, 0.8)
		fa = lerpf(fa, 0.45 if sit_seat <= 0.2 else fa, sit_k)
		if li < ankles.size():
			(ankles[li] as Node3D).rotation.x = lerpf(fa, -1.2, pr)
		var ft: float = h + kx + fa                                    # the angle of the sole: toe and heel, how deep below the ankle
		var foot: float = maxf(0.06 * cos(ft) - 0.2 * sin(ft), 0.06 * cos(ft) + 0.075 * sin(ft)) - 0.06
		ext_max = maxf(ext_max, LEG_1 * cos(h) * cos(l[0].rotation.z) + LEG_2 * cos(h + kx) + foot)
	# ---- the body ----
	var drop: float = ext_rest - ext_max                               # how much lower the hips are than standing
	if run_f > 0.0:                                                    # running: a short flight, the feet leave the ground
		drop = lerpf(drop, minf(drop, 0.05 + 0.05 * run_f), run_f)
	var jump := 0.0
	if em == "goal":
		jump = abs(sin(now * 7.0)) * 0.18
	var breath: float = sin(now * 1.7 + seed_t) * 0.006                # lying still: breathing
	var crawl_bob: float = abs(sin(phase)) * 0.015 * _crawl_m + breath
	body_root.position.y = lerp((-drop * sc + jump), 0.05 * sc + crawl_bob, pr)
	if sit_k > 0.0:                                                # P10: the hips down on the seat
		body_root.position.y = lerpf(body_root.position.y, sit_seat + 0.07 - 0.95 * sc, sit_k)
	body_root.rotation.x = (-1.52 + hang_lage) * pr
	body_root.rotation.z = sin(phase) * 0.07 * pr * _crawl_m + kurve_lage * (1.0 - pr)          # crawling: the body rolls a little from side to side
	if hang_lage != 0.0:
		body_root.position.y -= 0.95 * pr * sc * sin(hang_lage)
	body_root.position.z = 0.95 * pr * sc * cos(hang_lage) + 0.22 * sin(hang_lage) * pr                              # lying down: the hips stay where the player is
	body_root.position.x = sin(phase) * 0.025 * clamp(amp / 0.35, 0.0, 1.0) * (1.0 - pr) + still * 0.018 * sin(now * 0.45 + seed_t)
	if variant == "drunk":                                         # sways and staggers
		body_root.rotation.z = sin(now * 1.3 + seed_t) * 0.14 + sin(now * 3.1) * 0.04
		body_root.position.x += sin(now * 0.9 + seed_t) * 0.25
	if hips != null:
		hips.rotation.y = sin(phase) * amp * 0.2 * (1.0 - pr) + sin(phase) * 0.12 * kpr * _crawl_m   # crawling: the hips roll
		hips.rotation.z = sin(phase) * 0.05 * amp + still * 0.03 * sin(now * 0.45 + seed_t)
		torso.rotation.y = -sin(phase) * amp * 0.25 * (1.0 - pr) - sin(phase) * 0.08 * kpr * _crawl_m   # crawling: the shoulders against the hips
		var lean := -0.62 * c - 0.28 * run_f - (0.1 if jog and spd > 0.5 else 0.0) - (0.22 if variant == "elderly" else 0.0) - lean_acc * (1.0 - pr) + still * 0.02 * sin(now * 1.6 + seed_t)
		if idle == "bend":
			lean = -1.05
		elif idle == "tie":
			lean = -0.95
		if kl == 0.0:
			lean = 0.12
		if kpr > 0.0:                                                  # lying: the chest a little up on the elbows, breathing
			lean = lerpf(lean, 0.16 + breath * 2.5, kpr)
		if sit_k > 0.0:
			lean = lerpf(lean, 0.06 + 0.04 * sin(now * 0.3 + seed_t), sit_k)   # sits upright, leans back a little now and then
		torso.rotation.x = lerp(torso.rotation.x, lean, k)
	# ---- arms ----
	for a in arms:
		var side: int = a[1]
		var asw: float = -sin(phase) * amp * side * (1.25 if jog or run_f > 0.3 else 0.85) * swing_k
		var sx: float = asw + 0.35 * c
		# «Gelenke»: the elbow is always a little bent and bends more while the arm swings forward (running ~90°)
		var ex: float = minf(1.9, 0.28 + 0.9 * (1.0 - 0.6 * run_f) * maxf(0.0, asw) + (1.0 if jog else 0.0) + 1.15 * run_f * (0.0 if jog else 1.0) + (0.15 if jog else 0.0) * run_f + 0.55 * c)
		var sz := 0.06 * side + 0.1 * c * side
		if kpr > 0.0:                                                 # army crawl: the elbow reaches ahead, is planted, pulls back
			var az: Array = _crawl_zug(cu + (0.0 if side > 0 else 0.5))
			var x: float = float(az[0])                                  # 0 = elbow ahead … 1 = elbow back at the chest
			var lift: float = float(az[1])
			# (lying: + π/2 = the upper arm down to the ground, + π = ahead along the ground; the forearm lies flat ahead:
			# shoulder + elbow ≈ π)
			var c_sx: float = lerpf(2.45, 1.4, x) - 0.25 * lift           # the elbow ahead of the face … back beside the chest
			var c_ex: float = clampf(PI - c_sx - 0.15 + 0.35 * lift, 0.2, 2.2)
			var c_sz: float = side * (0.42 + 0.12 * lift)                 # elbows out; lifted a little while reaching
			c_sx = lerpf(1.7, c_sx, _crawl_m)                            # lying still: both elbows under the shoulders,
			c_ex = lerpf(1.3, c_ex, _crawl_m)                            # forearms flat ahead
			c_sz = lerpf(side * 0.45, c_sz, _crawl_m)
			sx = lerpf(sx, c_sx, kpr)
			ex = lerpf(ex, c_ex, kpr)
			sz = lerpf(sz, c_sz, kpr)
		elif kl == 0.0:                                                # startled / caught: hands up
			sx = 2.8
			ex = 0.35
			sz = 0.3 * side
		elif em == "goal":                                             # cheering
			sx = 2.95 + 0.25 * sin(now * 10.0 + side)
			ex = 0.15
			sz = 0.35 * side
		elif em == "wave" and side > 0:                                # 3D-4.x Erlebniswelt: waving (the sleepwalker in front of MoveEye)
			sx = 2.55
			ex = 0.55 + 0.35 * sin(now * 8.0)
			sz = 0.3 + 0.22 * sin(now * 8.0)
		elif em == "throw" and side > 0:                               # throwing a stone: back over the shoulder, then forward
			var f: float = clamp(1.0 - (emote_until - now) / 0.6, 0.0, 1.0)
			sx = lerp(-2.6, 0.9, f)
			ex = lerp(1.2, 0.1, f)
		elif idle == "wave" and side > 0:                              # F5: waving while standing (idle «wave»)
			sx = 2.55
			ex = 0.55 + 0.35 * sin(now * 8.0)
			sz = 0.3 + 0.22 * sin(now * 8.0)
		elif idle == "photo":                                          # Statisten: a photo with the phone, both hands in front of the face
			sx = 1.45
			ex = 0.75
			sz = -0.12 * side
		elif idle in ["drink", "sitdrink"] and side > 0:               # Statisten: drinking from a bottle now and then
			var sip: float = maxf(0.0, sin(now * 0.9 + seed_t))
			sx = 0.55 + 0.55 * sip
			ex = 1.5 + 0.9 * sip
			sz = 0.2
		elif idle == "tie":                                            # Statisten: the hands down at the shoe
			sx = 1.05 + 0.08 * sin(now * 6.0 + side)
			ex = 0.35
			sz = 0.08 * side
		elif idle == "phone" and side > 0:                             # on the phone
			sx = 0.5
			ex = 2.3
			sz = 0.25
		elif side > 0 and now < wait_until and crouch == 0.0 and _at_door():   # at a door: reaches for the handle
			sx = 1.3
			ex = 0.3
		elif phone_out and side > 0:                                   # walking with the phone light ahead
			sx = 0.9
			ex = 0.9
		elif sit_k > 0.5:                                              # P10: sitting - hands on the thighs, now and then a gesture
			sx = 0.55
			ex = 0.85 + (0.5 * maxf(0.0, sin(now * 0.7 + seed_t * 3.0 + side)) if side > 0 else 0.0)
			sz = 0.12 * side
		elif idle == "talk" and side > 0:                              # P10: talking in a group - the hand moves
			sx = 0.35 + 0.15 * sin(now * 2.3 + seed_t)
			ex = 1.2 + 0.25 * sin(now * 3.1 + seed_t)
			sz = 0.15
		elif arm_hold.has(side):                                       # P10: a bag, an umbrella, a pushed bike, a torch
			var hv: Vector3 = arm_hold[side]
			sx = hv.x + sx * 0.25
			ex = hv.y
			sz = hv.z * side
		elif carry or variant == "stroller":                           # holding the box / pushing the pram
			sx = 0.75 if carry else 0.85
			ex = 1.0 if carry else 0.35
			sz = 0.12 * side
		elif idle == "bend":
			sx = 0.8
			ex = 0.2
		a[0].rotation.x = lerp(a[0].rotation.x, sx, k)
		a[0].rotation.z = lerp(a[0].rotation.z, sz, k)
		if a.size() > 2:
			a[2].rotation.x = lerp(a[2].rotation.x, ex, k)
	if torch != null:
		if controlled:
			torch.light_energy = 4.5 if player_lamp else 0.0
		else:
			torch.light_energy = 3.0 if crouch > 0.5 and int(now * 3.0) % 4 != 0 else 0.0


func _glance(now: float) -> float:
	"""3D-4.12: a person looks to the side now and then - a sneaking one mostly towards the camera"""
	if now >= _glance_next:
		_glance_next = now + randf_range(2.5, 7.0)
		_glance_until = now + randf_range(0.6, 1.6)
		var sneaky: bool = crouch > 0.3 or prone > 0.3 or variant == "burglar"
		_glance_yaw = randf_range(-0.9, 0.9)
		if main != null and main.head != null and randf() < (0.7 if sneaky else 0.3):
			var to_c: Vector3 = main.head.global_position - global_position
			if to_c.length() < 25.0:
				_glance_yaw = clampf(wrapf(atan2(-to_c.x, -to_c.z) - heading, -PI, PI), -1.1, 1.1)
	return _glance_yaw if now < _glance_until else 0.0


func _at_door() -> bool:
	var d = main.obj.get("door", null)
	return d != null and d != Vector3.ZERO and Vector2(position.x - d.x, position.z - d.z).length() < 1.6


func startle() -> void:
	"""the light went on: stop, look at it, hands up for a moment (people only)"""
	if kind == "person" and not controlled:
		startle_until = now_s() + randf_range(0.6, 1.2)


# ---- P10 «Menschen»: behaviour for the scenario system (the work is done in menschen.gd) -------------------------------
func set_gait(g: String) -> void:
	"""stroll | walk | hurry | run | sneak | crawl | stand - speed and posture of the rest of the way"""
	if main != null and main.menschen != null:
		main.menschen.set_gait(self, g)


func sneak_to(p: Vector3, crawl_last := 0.0) -> void:
	"""crouched, stop and go, looking round (towards the camera); the last crawl_last metres on the belly"""
	if main != null and main.menschen != null:
		main.menschen.sneak_to(self, p, crawl_last)


func loiter(center: Vector3, secs: float, radius := 4.0) -> void:
	"""hangs about in this area: a few steps, stands, looks round, on the phone - then goes on with the route"""
	if main != null and main.menschen != null:
		main.menschen.loiter(self, center, secs, radius)


func peek_into(p: Vector3, secs := 5.0) -> void:
	"""goes close to a car or a tent, bends over and looks in (car window, tent door)"""
	if main != null and main.menschen != null:
		main.menschen.peek_into(self, p, secs)


func hide_behind(p = null, secs := 8.0) -> void:
	"""crouches behind the nearest thing (seen from the camera) - or the thing near p"""
	if main != null and main.menschen != null:
		main.menschen.hide_behind(self, p, secs)


func avoid_light(on := true) -> void:
	"""keeps out of the light: when the white light of MoveEye shines on it - away to the side, crouched, lamp off"""
	if main != null and main.menschen != null:
		main.menschen.avoid_light(self, on)


func come_back(after_s: float, center = null) -> void:
	"""leaves, waits out of the picture, comes back (center: where to - else where it was)"""
	if main != null and main.menschen != null:
		main.menschen.come_back(self, after_s, center)


func play_emote(e: String, secs: float) -> void:
	emote = e
	emote_until = now_s() + secs


func aktion(art: String, secs := -1.0, ziel = null) -> bool:
	"""anim_mensch.gd: aufheben | klettern | kurbeln | hebel | highfive | winken | freude | schreck (people only)"""
	return anim != null and kind == "person" and anim.aktion(art, secs, ziel)


func sprechen(secs: float) -> void:
	"""anim_mensch.gd: the mouth moves for secs seconds (a talk, the narrator)"""
	if anim != null and kind == "person":
		anim.sprechen(secs)


func now_s() -> float:
	return Time.get_ticks_msec() / 1000.0


func add_torch() -> void:
	torch = SpotLight3D.new()
	torch.position = Vector3(0.25, 1.1, -0.3)
	torch.rotation = Vector3(-0.5, 0, 0)
	torch.spot_range = 8.0
	torch.spot_angle = 18.0
	torch.light_energy = 0.0
	torch.light_color = Color(1, 0.97, 0.9)
	body_root.add_child(torch)


# ---- the bloodless rifle of the wildlife watching ------------------------------------------------------------------
func hit_spheres() -> Array:
	"""where the rifle can hit: [height, radius] (people and cars too - so a shot at them is noticed and stopped)"""
	if kind == "person":
		var k: float = body_root.scale.y
		return [[0.45 * k, 0.3 * k], [1.05 * k, 0.33 * k], [1.6 * k, 0.25 * k]]
	if kind == "car":
		return [[0.8, 2.2]]
	return [[body_h, body_r]]


func hit() -> int:
	"""hit by the bloodless rifle: a hop with a turn, stars round the head - then away. Points (0 = already dizzy)."""
	if kind == "person" or kind == "car":
		return 0
	var t := now_s()
	if t < dizzy_until:
		return 0
	dizzy_until = t + 2.6
	hop_t = t
	wait_until = max(wait_until, dizzy_until)
	stars = Node3D.new()
	stars.position = Vector3(0, body_h + (0.75 if kind == "deer" else 0.35), 0)
	add_child(stars)
	var sm := StandardMaterial3D.new()
	sm.albedo_color = Color(1.0, 0.9, 0.2)
	sm.emission_enabled = true
	sm.emission = Color(1.0, 0.85, 0.2)
	sm.emission_energy_multiplier = 1.5
	for i in range(5):
		var st := MeshInstance3D.new()
		var pm := PrismMesh.new()
		pm.size = Vector3(0.12, 0.12, 0.03)
		st.mesh = pm
		st.material_override = sm
		st.layers = 1
		var a := i * TAU / 5.0
		st.position = Vector3(cos(a) * 0.3, 0, sin(a) * 0.3)
		stars.add_child(st)
	return int(main.POINTS.get(kind, 10))


func _dizzy(dt: float, t: float) -> void:
	stars.rotation.y += dt * 7.0
	var h := t - hop_t
	if h < 0.7:
		body_root.position.y = sin(h / 0.7 * PI) * 0.7
		body_root.rotation.y = h / 0.7 * TAU
	else:
		body_root.position.y = 0.0
		body_root.rotation.y = 0.0
		body_root.rotation.z = 0.12 * sin(t * 9.0)          # wobbly
	if t >= dizzy_until:
		stars.queue_free()
		stars = null
		body_root.rotation = Vector3.ZERO
		fled = false
		scare()


func _animate_ride(dt: float, spd: float, k: float) -> void:
	"""3D-4.x: on the e-scooter (standing, one foot ahead, hands on the bar) or in the wheelchair (sitting, the arms push)"""
	phase += dt * (1.5 + spd * 0.8)
	var sit := variant == "wheelchair"
	for l in legs:
		var hf: float = (1.5 if sit else (0.18 if l[1] > 0 else -0.08))
		l[0].rotation.x = lerp(l[0].rotation.x, hf, k)
		if l[2] != null:
			l[2].rotation.x = lerp(l[2].rotation.x, (-1.5 if sit else -0.12), k)
	if torso != null:
		torso.rotation.x = lerp(torso.rotation.x, -0.12 if sit else -0.05, k)
	for a2 in arms:
		var push: float = (0.35 + 0.45 * maxf(0.0, sin(phase))) if sit and spd > 0.1 else (0.25 if sit else 0.85)
		a2[0].rotation.x = lerp(a2[0].rotation.x, push, k)
		a2[0].rotation.z = lerp(a2[0].rotation.z, (0.35 if sit else 0.1) * a2[1], k)
		if a2.size() > 2:
			a2[2].rotation.x = lerp(a2[2].rotation.x, 0.5 if sit else 0.3, k)


func _animate_cyclist(dt: float, spd: float, k: float) -> void:
	"""sitting on the bike: the legs go round with the pedals, hands on the handlebar, leaning forward"""
	phase += dt * spd * 1.6
	for l in legs:
		var a: float = phase + (0.0 if l[1] > 0 else PI)
		l[0].rotation.x = lerp(l[0].rotation.x, 1.05 + 0.38 * sin(a), k)
		l[2].rotation.x = lerp(l[2].rotation.x, -(1.15 + 0.45 * cos(a)), k)
	if torso != null:
		torso.rotation.x = lerp(torso.rotation.x, -0.55, k)
	for a2 in arms:
		a2[0].rotation.x = lerp(a2[0].rotation.x, 1.0, k)
		a2[0].rotation.z = lerp(a2[0].rotation.z, 0.12 * a2[1], k)
		if a2.size() > 2:
			a2[2].rotation.x = lerp(a2[2].rotation.x, 0.25, k)
	if head != null:
		head.rotation.x = lerp(head.rotation.x, 0.45, k)
