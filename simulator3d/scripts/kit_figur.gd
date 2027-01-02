extends RefCounted
## Abenteuer-Kit (Grossvater-Neubau, Besitzer 20.11.2026): die eigene Spielfigur in der dritten Person - gehen, rennen,
## springen, der Weg als sanfte Führung, und Kontext-Aktionen aus Auslöse-Bereichen (kit_parcours.gd): Hochklettern (Kante),
## Leiter, Steinsprünge, Baumstamm (Balance), Seil schwingen, Maggie hochheben. Ausrutschen → an der Kante festhalten →
## tippen oder halten zum Hochziehen, sonst zurück zum letzten Checkpoint. Niemand stirbt.
## Die Figur ist actor.gd (controlled, wie explore_person.gd / maggie_story.gd) mit anim_mensch.gd (Handlungen, Fuss-IK über
## figur.gd) und denselben Regeln wie alle Gehenden (main.ground_y, main.keep_out). Die Höhe gehört diesem Skript: vor()
## läuft vor actor.gd (Steuerung setzen), nach() danach (Höhe, Wände, Stürze, Zustände).
## Zustände (zustand): boden · luft · klettern · leiter · balance · seil · haengen · heben · steuern (Maggie) · film · zurueck
## Eingabe (kit_abenteuer.gd → ein): mv (Vector2 Welt x/z, 0..1), run, sprung (gedrückt), sprung_h (gehalten), aktion,
##   vor (−1..1, Stick vorwärts), quer (−1..1, Stick quer zur Blickrichtung der Kamera)

const ActorS = preload("res://scripts/actor.gd")
const Figur = preload("res://scripts/figur.gd")

const STUFE := 0.45                  # m: so hoch steigt man ohne Springen
const FALL_OK := 1.05                # m: so tief geht man einfach hinunter (tiefer: Rand, nur mit Sprung)
const STEIL := 1.25                  # Steigung (dh / Weg): steiler = Wand
const BODEN_SCHRITT := 0.25          # m: the ground is checked in steps of at most this (fast run: several per frame)
const GRAV := 13.0
const SPRUNG_V := 4.4
const HAENGEN_S := 4.0               # s am Rand, bis es zurück zum Checkpoint geht
# «rolle» (22.12.2026): who the hero is - read by actor.gd for the player's own figure (sex, hair, colours, build), like
# STORY_LOOK in kit_abenteuer.gd for the story figures. Without it all of this came by chance (a white-haired man as «Tochter»).
const LOOKS := {"enkelin": {"col": "red", "size": "", "build": "", "hat": "", "pack": true,
			"rolle": {"sex": "f", "bau": "schlank", "haar": "lang", "haarfarbe": "73522e", "haut": "ebbf9e"}},
		"enkel": {"col": "navy", "size": "", "build": "", "hat": "cap", "pack": true,
			"rolle": {"sex": "m", "bau": "schlank", "haar": "kurz", "haarfarbe": "4a321f", "haut": "d9a88c"}},
		"tochter": {"col": "olive", "size": "", "build": "", "hat": "", "pack": true,
			"rolle": {"sex": "f", "bau": "schlank", "haar": "lang", "haarfarbe": "9c7544", "haut": "ebbf9e"}},
		"sohn": {"col": "orange", "size": "", "build": "", "hat": "", "pack": true,
			"rolle": {"sex": "m", "bau": "schlank", "haar": "kurz", "haarfarbe": "2f2219", "haut": "d9a88c"}}}

var kit                              # kit_abenteuer.gd
var main
var par                              # kit_parcours.gd
var a: Node3D = null                 # the actor
var zustand := "film"
var y := 0.0                         # feet (world)
var vy := 0.0
var vh := Vector3.ZERO               # in the air: horizontal speed (world)
var _p0 := Vector3.ZERO              # end of the last nach()
var t := 0.0                         # time in the state
var akt := {}                        # the running action: what it needs
var steil := STEIL                    # «Frei erkunden» (erkunden_hang.gd): auf gesicherten Wegen höher
var grenze := Callable()             # … und darf man von hier dorthin hinauf? (von, nach) -> bool; leer = überall (Geschichten)
var nass := 0                        # how often in the water (badge «Trockene Füsse»)
var hoch := 0.0                      # pulling up: 0..1
var balance := 0.0                   # −1..1 on the log
var _bal_ph := randf() * 10.0
var _absprung := {}                  # where the last jump started: {p, top, ding}
var _coyote := 0.0
var log_: Array = []                 # the last states (tests)
var kinder := false                  # Kindermodus: helps automatically
# 28.11.2026 «Klettern und Hüpfen echt»: Ansatz vor dem Sprung, Landung abfedern, Hände und Füsse an Kante, Sprossen, Steinen
var _ansatz := {}                    # before a jump: {"bis", "mv", "tief", "f": [left sole, right sole]}
var _flug := {}                      # in the air: {"t0", "ziel" (stone or null)}
var _land := {}                      # after landing: {"t0", "bis", "f": [..], "s", "klein", "blick"}
var _ik_bis := 0.0
var _flug_T := 0.0
var _stein_bein := 1                 # stepping stones: the leg that lands next (they take turns, like running over a brook)
var _puffer := -1.0                  # jump pressed in the air / while landing: the next stone follows by itself
var _puffer_mv := Vector2.ZERO
const STEIN_HALT := 0.12             # s on one foot before the next take-off (balance, the eyes on the next stones)
const KANTE_NAH := 0.9               # m: so nah vor einer eingetragenen Kante klettert die Springtaste (G1)
const GREIF_NAH := 0.45              # m: so nah greift man sie aus der Luft
const LEITER_V := 0.8                # m/s up the rungs (real: 0.4-0.9)
const ANSATZ_S := 0.15               # s: knees bend before a jump from the stand (running: shorter)


func _init(k) -> void:
	kit = k
	main = k.main
	par = k.par


func bauen(rolle: String, at: Vector3, heading: float) -> void:
	weg()
	var ac = ActorS.new()
	ac.controlled = true
	ac.look = preload("res://scripts/kit_aussehen.gd").held(main, rolle, LOOKS.get(rolle, LOOKS["enkelin"]))   # die selbst gestaltete Figur
	ac.player_color = Figur.LOOK_COLS.get(str(ac.look["col"]), Color.html(str(ac.look["figur"]["jacke"])))
	ac.name = "kit_figur"
	ac.schoen_neu = func(): _schoen_neu(ac, rolle)       # figur_pflicht.gd: Menschen-Paket nachgeladen -> schöne Figur
	kit.add_child(ac)
	ac.setup(main, "person", at, at + Vector3(-sin(heading), 0, -cos(heading)), 1.5)
	if ac.body_root != null:
		ac.body_root.scale *= 0.95                       # 14–16 years: a little smaller than the grown-ups
	a = ac
	setzen(at, heading)


func _schoen_neu(ac, rolle: String) -> void:
	"""figur_pflicht.gd: das Menschen-Paket ist jetzt da - dieselbe Figur als MakeHuman neu bauen, sobald sie ruhig am
	Boden steht oder geht (keine Handlung, kein Sprung, nicht geduckt / im Wasser); sonst in 1 s nochmals"""
	if not ok() or a != ac or not is_instance_valid(ac):
		return
	var h = kit.get("halt")
	var ruhig: bool = zustand == "boden" and akt.is_empty() and (h == null or (str(h.haltung) == "stehen" and str(h.wasser) == ""))
	if not ruhig:
		main.get_tree().create_timer(1.0).timeout.connect(func(): _schoen_neu(ac, rolle))
		return
	var p := pos()
	var hd := float(a.heading)
	bauen(rolle, p, hd)


func weg() -> void:
	if a != null and is_instance_valid(a):
		a.queue_free()
	a = null


func ok() -> bool:
	return a != null and is_instance_valid(a)


func pos() -> Vector3:
	return Vector3(a.global_position.x, y, a.global_position.z) if ok() else Vector3.ZERO


func vorne() -> Vector3:
	var h := float(a.heading)
	return Vector3(-sin(h), 0, -cos(h))


func setzen(p: Vector3, heading = null) -> void:
	if not ok():
		return
	var g: float = main.ground_y(p.x, p.z)
	a.position = Vector3(p.x, g, p.z)
	y = g
	vy = 0.0
	vh = Vector3.ZERO
	a.cur_speed = 0.0
	a.ctl_move = Vector2.ZERO
	if heading != null:
		a.heading = float(heading)
		a.rotation.y = a.heading
	_p0 = a.position


func geh_zu(z: String) -> void:
	if z == zustand:
		return
	log_.append([snappedf(kit.uhr, 0.01), z])
	if log_.size() > 40:
		log_.pop_front()
	zustand = z
	t = 0.0
	if ok():
		a.puppet = not z in ["boden", "steuern", "film"]
		a.frozen = z in ["steuern", "film"]
		if z in ["boden", "steuern", "film"]:
			a.ctl_move = Vector2.ZERO


# =======================================================================================================================
# before actor.gd: what the figure wants
# =======================================================================================================================
func vor(dt: float, ein: Dictionary) -> void:
	if not ok():
		return
	t += dt
	if zustand == "boden":
		var mv: Vector2 = ein.get("mv", Vector2.ZERO)
		mv = _fuehrung(mv)
		a.ctl_move = mv
		a.ctl_run = bool(ein.get("run", false))
		if bool(_land.get("einbein", false)) and bool(_land.get("klein", false)) and kit.uhr < float(_land["bis"]):
			a.ctl_move = Vector2.ZERO                             # on a stone: the stick only aims the next jump
		if not _ansatz.is_empty():
			if float(a.cur_speed) < 1.0 or int(_ansatz.get("stand", -1)) >= 0:
				a.ctl_move = Vector2.ZERO                         # from the stand: the feet stay while the knees bend
		elif bool(ein.get("aktion", false)):
			_aktion_start()
		elif bool(ein.get("sprung", false)) or (_puffer > 0.0 and kit.uhr - _puffer < 0.5):
			var mv2: Vector2 = mv if bool(ein.get("sprung", false)) else _puffer_mv
			var kn: String = par.kante_bei(pos(), Vector3(mv2.x, 0, mv2.y) if mv2.length() > 0.2 else vorne(), KANTE_NAH)
			if kn != "":                                         # G1: at a registered edge the jump button climbs (like Kapitel 7)
				_puffer = -1.0
				_kante_start(kn)
			elif bool(_land.get("einbein", false)) and kit.uhr - float(_land["t0"]) < STEIN_HALT:
				_puffer = kit.uhr                                  # first the foot must hold: then on in the rhythm
				_puffer_mv = mv2
			else:
				_puffer = -1.0
				_ansatz_start(mv2)
	elif zustand == "film":
		a.ctl_move = kit.film_move
		a.ctl_run = kit.film_run
	else:
		a.ctl_move = Vector2.ZERO
		if zustand == "luft" and bool(ein.get("sprung", false)) and bool(_flug.get("stein", false)):
			_puffer = kit.uhr                                      # pressed before landing: the next stone in the rhythm
			_puffer_mv = ein.get("mv", Vector2.ZERO)


func _fuehrung(mv: Vector2) -> Vector2:
	"""the way as a soft guide: back into the corridor, a little along the way"""
	var pts: PackedVector2Array = kit.weg
	if pts.size() < 2:
		return mv
	var v: Vector2 = par.tal_von(a.global_position)
	var best := Vector2.ZERO
	var bd := 1.0e9
	var tan := Vector2.ZERO
	for i in range(pts.size() - 1):
		var q := Geometry2D.get_closest_point_to_segment(v, pts[i], pts[i + 1])
		var dd := v.distance_to(q)
		if dd < bd:
			bd = dd
			best = q
			tan = (pts[i + 1] - pts[i]).normalized()
	var w := float(kit.daten.WEG_BREITE)
	var to_w: Vector2 = kit.tal_dir_welt(best - v)
	var tan_w: Vector2 = kit.tal_dir_welt(tan)
	if bd > w and mv.length() > 0.05:
		var k := clampf((bd - w) / 2.5, 0.0, 1.0)
		var pull: Vector2 = to_w.normalized()
		if mv.normalized().dot(pull) < 0.0:               # going away from the way: slower and turned back a little
			mv = (mv * (1.0 - 0.7 * k) + pull * mv.length() * 0.8 * k)
	elif mv.length() > 0.2 and bd < w:
		var d := mv.normalized()
		var tw: Vector2 = tan_w.normalized() * (1.0 if d.dot(tan_w) >= 0.0 else -1.0)
		if d.dot(tw) > 0.87:                             # nearly along the way: a little onto it
			mv = d.lerp(tw, 0.2).normalized() * mv.length()
	return mv.limit_length(1.0)


# =======================================================================================================================
# after actor.gd: height, walls, falls, the actions
# =======================================================================================================================
func nach(dt: float, ein: Dictionary) -> void:
	if not ok():
		return
	_nach_zustand(dt, ein)
	_glieder(dt)


func _nach_zustand(dt: float, ein: Dictionary) -> void:
	match zustand:
		"boden":
			_boden(dt)
		"luft":
			_luft(dt)
		"klettern":
			_klettern(dt)
		"leiter":
			_leiter(dt, ein)
		"balance":
			_balance(dt, ein)
		"seil":
			_seil(dt, ein)
		"haengen":
			_haengen(dt, ein)
		"heben":
			_heben(dt)
		"steuern", "film":
			var g: float = main.ground_y(a.position.x, a.position.z)
			if zustand == "film" and kit.film_hang:
				_haenge_pose()
				return
			y = g if absf(g - y) < 1.2 or zustand == "film" else y
		"zurueck":
			pass
	a.position.y = y
	_p0 = a.position


func _boden(dt: float) -> void:
	"""on the ground: the move of this frame, checked in steps of at most BODEN_SCHRITT (fast run up to 40 m/s: a frame is
	0.7 m - checked at once a slope looked like a step / an edge: blocked, a mantle, flying off downhill). Slow: one step, as ever."""
	if not _ansatz.is_empty() and kit.uhr >= float(_ansatz["bis"]):
		_springen(_ansatz["mv"])                          # (_springen reads the take-off leg, then clears _ansatz)
		return
	var ende: Vector3 = a.position
	var start: Vector3 = _p0
	var Lg := Vector2(ende.x - start.x, ende.z - start.z).length()
	var top: float = float(a.get("run_top")) if a.get("run_top") != null else 0.0
	if top > 0.0 and float(a.cur_speed) > 4.0:            # fast run: never more than the chosen speed in a frame
		var lim := maxf(float(a.cur_speed), top * float(a.gear_speed)) * dt + 0.001
		if Lg > lim:
			ende = Vector3(start.x + (ende.x - start.x) * lim / Lg, ende.y, start.z + (ende.z - start.z) * lim / Lg)
			a.position.x = ende.x
			a.position.z = ende.z
			Lg = lim
	var n := maxi(1, int(ceil(Lg / BODEN_SCHRITT)))
	var vh_voll := Vector3(ende.x - start.x, 0, ende.z - start.z) / maxf(dt, 0.001)
	for i in range(1, n + 1):
		var f := float(i) / float(n)
		a.position.x = lerpf(start.x, ende.x, f)
		a.position.z = lerpf(start.z, ende.z, f)
		var r := _boden_teil(dt, vh_voll)
		if r != 0:
			if r == 2:
				return                                    # in the air / a step up: another state
			break                                         # blocked: stays at the last good step
		_p0 = Vector3(a.position.x, y, a.position.z)
	var gf: Dictionary = par.gefahr_bei(a.position)
	if not gf.is_empty() and str(gf["art"]) == "wasser":
		_ins_wasser()


func _boden_teil(dt: float, vh_voll: Vector3) -> int:
	"""one step from _p0 to a.position: 0 = walked on (y on the ground), 1 = blocked (back at _p0), 2 = another state"""
	var p: Vector3 = a.position
	var g: float = main.ground_y(p.x, p.z)
	var mv := Vector2(p.x - _p0.x, p.z - _p0.z)
	var L := mv.length()
	var block := false
	if L > 0.0005:
		var rise := g - y
		if rise > STUFE or (rise > 0.08 and rise / L > steil * 6.0):
			block = true                                  # a wall / a step too high
		else:
			var probe := Vector3(p.x, 0, p.z) + Vector3(mv.x, 0, mv.y) / L * 0.3
			var gp: float = main.ground_y(probe.x, probe.z)
			if (gp - g) / 0.3 > steil and gp - g > 0.12:
				block = true                              # the gorge wall: too steep
			elif y - g > FALL_OK * maxf(1.0, steil / STEIL) or y - gp > (FALL_OK + 0.3) * maxf(1.0, steil / STEIL):
				block = true                              # an edge: only with a jump
		if not block and rise > 0.0 and grenze.is_valid() and not bool(grenze.call(_p0, p)):
			block = true                                  # «Frei erkunden»: too steep to go on up (Nr. sim-81)
	if block and L > 0.0005:
		# a small step (up to 0.6 m) is stepped up by itself (21.11.) - when its top is flat a little further on
		var dir := Vector3(mv.x, 0, mv.y) / L
		var vorn := Vector3(_p0.x, 0, _p0.z) + dir * 0.6
		var g2: float = main.ground_y(vorn.x, vorn.z)
		var g3: float = main.ground_y(vorn.x + dir.x * 0.2, vorn.z + dir.z * 0.2)
		var hs := g2 - y
		if hs > 0.36 and hs <= 0.62 and absf(g3 - g2) < 0.1 and kit.phase == "spiel":
			a.position.x = _p0.x
			a.position.z = _p0.z
			_hochziehen(Vector3(vorn.x, g2, vorn.z), Vector3(_p0.x, g2, _p0.z) + dir * 0.3)
			return 2
	if block:
		a.position.x = _p0.x
		a.position.z = _p0.z
		a.cur_speed = minf(float(a.cur_speed), 0.4)
		g = main.ground_y(_p0.x, _p0.z)
	var ab_ok := maxf(0.22, L * steil) if not block else 0.22   # down a walkable slope (fast: a long step) - on the ground
	if y - g > ab_ok:                                     # a small step down: a short fall
		vy = 0.0
		vh = vh_voll if not block else Vector3.ZERO       # (the speed of the whole frame, not of the step)
		_absprung = {"p": _p0, "top": y, "ding": par.ding_bei(_p0)}
		geh_zu("luft")
		return 2
	y = g
	return 1 if block else 0


func _springen(mv: Vector2) -> void:
	var p := pos()
	var ziel = _stein_ziel(mv)
	_absprung = {"p": p, "top": y, "ding": par.ding_bei(p)}
	var stein := false
	if ziel is Vector3:                                   # stepping stones: the jump lands on the next stone
		var d: Vector3 = ziel - p
		var hd := Vector2(d.x, d.z).length()
		var T := clampf(0.27 + 0.065 * hd + 0.15 * maxf(0.0, d.y), 0.3, 0.45)   # a real flight: short hops are quick
		stein = true
		_flug_T = T
		vh = Vector3(d.x, 0, d.z) / T
		vy = (d.y + 0.5 * GRAV * T * T) / T
		a.heading = atan2(-d.x, -d.z)
		a.rotation.y = a.heading
	else:
		var spd: float = float(a.cur_speed)
		vh = vorne() * spd if spd > 0.2 else Vector3(mv.x, 0, mv.y) * 1.5
		vy = SPRUNG_V
	var stand: int = int(_ansatz.get("stand", 1 - _stein_bein)) if stein else -1
	var fuss_ab = (_ansatz["f"] as Array)[stand] if stein and _ansatz.has("f") and stand >= 0 else null
	_flug = {"t0": kit.uhr, "ziel": ziel, "lauf": Vector2(vh.x, vh.z).length(), "stein": stein, "bein": (1 - stand) if stein else -1}
	if stein:
		_flug["weiter"] = _stein_ziel(Vector2(vorne().x, vorne().z), ziel)      # the eyes: two steps ahead
		_flug["fuss"] = fuss_ab
	_ansatz = {}
	_land = {}
	geh_zu("luft")
	a.aktion("sprung", 0.3)
	kit.ton("sprung")


func _ansatz_start(mv: Vector2) -> void:
	"""a real jump starts in the knees: from the stand ANSATZ_S (arms back, hips and knees bend), walking shorter,
	running only a dip of the take-off leg"""
	var spd: float = float(a.cur_speed)
	var stein: bool = _stein_ziel(mv) is Vector3
	var dauer := ANSATZ_S if spd < 1.0 else (0.12 if spd < 2.5 else 0.06)
	var tief := 1.0 if spd < 1.0 else (0.6 if spd < 2.5 else 0.3)
	var stand := -1
	var f := _fuesse_jetzt()
	var kette := false
	if stein:
		if bool(_land.get("einbein", false)):             # in the rhythm: off the forefoot of the leg it stands on
			stand = int(_land["bein"])
			dauer = 0.09
			tief = 0.45
			f = _land["f"]
			kette = true
		else:                                             # from both feet: the weight onto the take-off leg first
			stand = 1 - _stein_bein
			dauer = 0.15
			tief = 0.6
	_land = {}
	_ansatz = {"bis": kit.uhr + dauer, "mv": mv, "tief": tief, "f": f, "stand": stand, "kette": kette, "dauer": dauer}
	a.aktion("ansatz", dauer + 0.05, tief)


func _fuesse_jetzt() -> Array:
	"""where the soles are now (on the ground under them)"""
	var out := []
	var side := vorne().cross(Vector3.UP).normalized()
	for i in range(2):
		var fp = a.fig.fuss_welt(i) if a.fig != null and a.fig.has_method("fuss_welt") else null
		var w: Vector3 = fp if fp is Vector3 else pos() + side * (0.1 if i == 1 else -0.1)
		w.y = _grund(w)
		if w.y < y - 0.1:                                 # (a foot over the edge of a stone: onto it)
			w = pos() + side * (0.07 if i == 1 else -0.07)
			w.y = _grund(w)
			if w.y < y - 0.1:
				w = pos()
		out.append(w)
	return out


func _grund(w: Vector3) -> float:
	var g: float = main.ground_y(w.x, w.z)
	if a.anim != null:
		g = a.anim.boden(w.x, w.z, g)
	return g


func _stein_ziel(mv: Vector2, von = null):
	"""the next stone in front (or the bank after the last one) - null = a normal jump. von: from another point (the eyes)"""
	var st := {}
	var p: Vector3 = von if von is Vector3 else pos()
	for ak in par.aktionen:
		if str(ak["art"]) == "steine":
			var d: Dictionary = ak["d"]
			var near: bool = (ak["p"] as Vector2).distance_to(par.tal_von(p)) < float(ak["r"]) + 0.5
			for sid in d["kette"]:
				if par.ding_bei(p, 0.25) == str(sid):
					near = true
			if near:
				st = d
	if st.is_empty():
		return null
	var dir := Vector3(mv.x, 0, mv.y)
	if dir.length() < 0.2:
		dir = vorne()
	dir = dir.normalized()
	var best = null
	var bs := -1.0e9
	var kand: Array = []
	for sid in st["kette"]:
		var e: Dictionary = par.dinge[str(sid)]
		var c: Vector2 = e["c"]
		kand.append(par.welt_abs(par.sq(c).x, par.sq(c).y, float(e["top"])))
	var na: Array = st["nach"]
	kand.append(par.welt(float(na[0]), float(na[1])))
	for w in kand:
		var dd: Vector3 = w - p
		var hd := Vector2(dd.x, dd.z).length()
		if hd < 0.5 or hd > 3.4:
			continue
		var al := Vector3(dd.x, 0, dd.z).normalized().dot(dir)
		if al < 0.55:
			continue
		var sc := al * 2.0 - hd * 0.4
		if sc > bs:
			bs = sc
			best = w
	return best


func _luft(dt: float) -> void:
	t += 0.0
	vy -= GRAV * dt
	var np: Vector3 = Vector3(a.position.x, 0, a.position.z) + vh * dt
	var ny := y + vy * dt
	if bool(_flug.get("stein", false)) and _flug.get("ziel") is Vector3 and kit.uhr - float(_flug["t0"]) >= _flug_T:
		var zz: Vector3 = _flug["ziel"]                   # (a slow frame: the flight ends where it was aimed, not past it)
		np = Vector3(zz.x, 0, zz.z)
		ny = minf(ny, zz.y)
	var g: float = main.ground_y(np.x, np.z)
	var wand := g > ny + 0.05 and g - y > 0.5
	var teile := int(ceil(Vector2(np.x - a.position.x, np.z - a.position.z).length() / BODEN_SCHRITT * 2.0))
	for i in range(1, teile):                             # (a slow frame: not through a thin gate or wall - Kapitel 2)
		var f := float(i) / float(teile)
		var gz: float = main.ground_y(lerpf(a.position.x, np.x, f), lerpf(a.position.z, np.z, f))
		wand = wand or (gz > lerpf(y, ny, f) + 0.05 and gz - y > 0.5)
	if not bool(_flug.get("stein", false)):               # G1: a registered edge in front: grab it and pull up
		var wo: Vector3 = _p0 if wand else np
		var hier := maxf(ny, y)                             # (falling: she holds on where she was, not a slow picture lower - 25.12.2026)
		var kn: String = par.kante_bei(Vector3(wo.x, hier, wo.z), vh if Vector2(vh.x, vh.z).length() > 0.3 else vorne(), KANTE_NAH if wand else GREIF_NAH)
		if kn != "":
			a.position.x = wo.x
			a.position.z = wo.z
			y = hier + maxf(0.0, float(_flug.get("by", -9.0)) - a.body_root.position.y)   # (the running legs dip the body in this picture)
			_flug = {}
			kit.ton("greifen")
			_kante_start(kn, true)
			return
	_flug["by"] = a.body_root.position.y
	if wand:                                              # hit a wall in the air: down along it
		np = Vector3(_p0.x, 0, _p0.z)
		vh = Vector3.ZERO
		g = main.ground_y(np.x, np.z)
	a.position.x = np.x
	a.position.z = np.z
	a.cur_speed = Vector2(vh.x, vh.z).length()
	y = ny
	var gf: Dictionary = par.gefahr_bei(a.position)
	if not gf.is_empty() and str(gf["art"]) == "spalt" and float(_absprung.get("top", y)) - y > 1.0:
		_greifen_am_absprung()
		return
	if y <= g:
		var vy_auf := vy
		y = g
		vy = 0.0
		a.cur_speed = minf(Vector2(vh.x, vh.z).length(), 2.0)
		geh_zu("boden")
		_landen(vy_auf)
		kit.ton("landen")
		if not gf.is_empty() and str(gf["art"]) == "wasser":
			_ins_wasser()


func _landen(vy_auf: float) -> void:
	"""on the balls of the feet, knees and hips give way (more after a deeper fall); on a small stone the arms go out"""
	var lauf: float = Vector2(vh.x, vh.z).length()
	var st := clampf((-vy_auf - 2.5) / 5.0, 0.15, 1.0)
	var p := pos()
	var ding: String = par.ding_bei(p)
	var klein := ding != "" and _ist_stein(ding)
	var side := vorne().cross(Vector3.UP).normalized()
	var fw := vorne()
	var dauer := 0.22 + 0.3 * st + (0.45 if klein else 0.0)
	if lauf > 2.6 and not klein:
		dauer = 0.16                                      # running on: only a short dip
	var f := []
	for i in range(2):                                    # the feet side by side, the leading one a little ahead
		var w := p + side * (0.11 if i == 1 else -0.11) + fw * (0.04 if i == 1 else -0.03)
		w.y = _grund(w)
		if w.y < y - 0.1:                                 # beside a stone / at an edge: the foot comes in onto it
			w = p + side * (0.08 if i == 1 else -0.08)
			w.y = _grund(w)
			if w.y < y - 0.1:
				w = Vector3(p.x, y, p.z) + side * (0.03 if i == 1 else -0.03)
		f.append(w)
	var einbein := bool(_flug.get("stein", false))
	var bein: int = int(_flug.get("bein", 1))
	if einbein and _flug.get("ziel") is Vector3:          # (the last frame of the flight: exactly where the jump was aimed)
		var zz: Vector3 = _flug["ziel"]
		if Vector2(zz.x - p.x, zz.z - p.z).length() < 0.16 and absf(_grund(zz) - y) < 0.05:
			a.position.x = zz.x
			a.position.z = zz.z
			p = Vector3(zz.x, y, zz.z)
	if einbein:                                           # stepping stones: onto ONE foot (the leading leg), the weight over it
		a.cur_speed = 0.0                                 # (the leg takes the momentum: no sliding off the stone)
		var sg := 1.0 if bein == 1 else -1.0
		var fl := p + side * 0.05 * sg + fw * 0.02
		fl.y = _grund(fl)
		if fl.y < y - 0.1:
			fl = Vector3(p.x, y, p.z)
		var fr := p - side * 0.12 * sg - fw * 0.02          # where the free foot goes down if it stays
		fr.y = _grund(fr)
		if fr.y < y - 0.1:
			fr = p - side * 0.06 * sg
			fr.y = _grund(fr)
			if fr.y < y - 0.1:
				fr = Vector3(p.x, y, p.z) - side * 0.03 * sg
		f = [fl, fr] if bein == 0 else [fr, fl]           # [left, right]
		st = clampf(st, 0.15, 0.5)
		dauer = 0.85 if klein else 0.6
		_stein_bein = 1 - bein                            # next time the other leg lands
	_land = {"t0": kit.uhr, "bis": kit.uhr + dauer, "f": f, "s": st, "klein": klein, "lauf": lauf, "einbein": einbein, "bein": bein}
	var nxt = _stein_ziel(Vector2(fw.x, fw.z)) if klein or einbein else null
	if nxt is Vector3:
		_land["blick"] = nxt
		var n2 = _stein_ziel(Vector2(fw.x, fw.z), nxt)
		if n2 is Vector3:
			_land["blick"] = (nxt as Vector3).lerp(n2, 0.35)  # 1-2 stones ahead
	_flug = {}
	a.aktion("landung", dauer, {"s": st, "klein": klein, "einbein": bein if einbein else -1})


func _ist_stein(id: String) -> bool:
	for ak in par.aktionen:
		if str(ak["art"]) == "steine" and id in ak["d"]["kette"]:
			return true
	return false


func _ins_wasser() -> void:
	nass += 1
	kit.wasser(pos())
	zurueck()


func zurueck() -> void:
	"""nobody dies: a short fade, then at the last checkpoint"""
	geh_zu("zurueck")
	kit.zurueck_zum_checkpoint()


# ---- actions ----------------------------------------------------------------------------------------------------------
func _aktion_start() -> void:
	var ak: Dictionary = par.aktion_bei(a.global_position)
	if ak.is_empty():
		return
	var d: Dictionary = ak["d"]
	match str(ak["art"]):
		"kante":
			_kante_start(str(d["ding"]))
		"leiter":
			_leiter_start(d)
		"balance":
			_balance_start(d)
		"seil":
			akt = {"d": d, "e": par.dinge[str(d["ding"])], "u": 0.0, "dir": 1.0, "rueck": false}
			geh_zu("seil")
			kit.musik("action")
		"maggie_heben":
			akt = {"d": d}
			geh_zu("heben")
			kit.maggie_heben(d)
		"fund":
			kit.fund(str(d["ding"]))
		"steine":
			kit.sag(kit.tx("Springen: von Stein zu Stein."), "blinki")
		"karte":
			kit.karte_start(d)
			kit._karte["t0"] = kit.uhr
		"ir":
			kit.ir_umschalten()
		_:
			kit.aktion_fertig(str(ak["id"]))


func prompt() -> String:
	"""what the action button would do here (the HUD shows it)"""
	if zustand == "boden":
		var ak: Dictionary = par.aktion_bei(a.global_position)
		if not ak.is_empty() and (ak["d"] as Dictionary).has("prompt"):
			return str(ak["d"]["prompt"])                  # Kapitel 6: the chapter's own actions name themselves
		if not ak.is_empty():
			return {"kante": "Hochklettern", "leiter": "Leiter", "balance": "Balancieren", "seil": "Seil packen",
				"maggie_heben": "Maggie hochheben", "fund": "Aufheben", "steine": "Springen!", "karte": "Kartenstück hochhalten",
				"ir": "IR-Licht ein / aus"}.get(str(ak["art"]), "Aktion")
	elif zustand == "haengen":
		return "Hochziehen!"
	elif zustand == "seil" and _seil_fenster():
		return "Jetzt springen!"
	elif zustand == "leiter":
		return "Hoch / runter"
	elif zustand == "balance":
		return "Gleichgewicht halten"
	return ""


func _kante_start(id: String, luft := false) -> void:
	var e: Dictionary = par.dinge[id]
	var d: Dictionary = e["d"]
	var me: Vector2 = par.sq_von(pos())
	var bs := float(d["s"])
	var sgn := signf(bs - me.x)
	if sgn == 0.0:
		sgn = 1.0
	var ls := float(d.get("ls", 0.5))
	var ts := bs - sgn * (ls - 0.45)
	var tq := clampf(me.y, float(d["q"]) - float(d.get("lq", 0.5)) + 0.3, float(d["q"]) + float(d.get("lq", 0.5)) - 0.3)
	var ziel: Vector3 = par.welt_abs(ts, tq, float(e["top"]))
	var kante: Vector3 = par.welt_abs(bs - sgn * ls, tq, float(e["top"]))   # the edge (front face, at the top)
	_hochziehen(ziel, kante, luft)


func _hochziehen(ziel: Vector3, kante: Vector3, luft := false) -> void:
	"""over an edge (owner 21.11.: «stieg komisch hoch»; 28.11.: «so echt wie möglich»): below 0.6 m a step up (the right
	foot up, push, the left follows); else a mantle - to the wall, both hands on the edge (they stay there), the right foot
	on the wall, pull, press over the edge, the right knee onto it, the left foot up, stand. The time follows the height.
	luft: grabbed in the air - always the mantle, the hands on the edge at once and up from there (no reaching, no steps)"""
	var von := pos()
	var h := ziel.y - von.y
	var dir := Vector3(kante.x - von.x, 0, kante.z - von.z)
	if dir.length() < 0.05:
		dir = Vector3(ziel.x - von.x, 0, ziel.z - von.z)
	dir = dir.normalized() if dir.length() > 0.01 else vorne()
	a.heading = atan2(-dir.x, -dir.z)
	a.rotation.y = a.heading
	_ansatz = {}
	_land = {}
	var side := dir.cross(Vector3.UP).normalized()
	if h < 0.6 and not luft:
		var d0 := 0.5 + 0.6 * maxf(h, 0.0)
		akt = {"art": "stufe", "von": von, "nach": ziel, "dauer": d0, "dir": dir, "side": side, "f0": _fuesse_jetzt()}
		geh_zu("klettern")
		a.aktion("stufe", d0)
		return
	var dauer := clampf(1.1 + 0.6 * h, 1.5, 2.6)
	var wand := Vector3(kante.x, 0, kante.z)                 # the edge (front face, at the top) on the ground plan
	var e0 := maxf(0.36, (wand - Vector3(von.x, 0, von.z)).dot(dir))
	akt = {"art": "mantle", "von": von, "wand": wand, "dir": dir, "side": side, "top": ziel.y, "y0": von.y, "e0": e0,
			"nach": Vector3(wand.x, ziel.y, wand.z) + dir * 0.3, "dauer": dauer, "f0": _fuesse_jetzt()}
	if luft:                                              # reach 0.08 s, pull 0.12 s, then as from the ground
		akt["luft"] = [0.08, 0.2]
		dauer = 0.2 + (1.0 - MANTLE_F[2]) * dauer
		akt["dauer"] = dauer
	geh_zu("klettern")
	a.aktion("hochziehen", dauer, ziel.y)
	kit.ton("klettern")


const MANTLE_F := [0.0, 0.16, 0.46, 0.64, 0.82, 1.0]   # reach · pull (foot on the wall) · press over · knee on the edge · stand


func _klettern_f() -> float:
	"""how far the climb is (0..1); grabbed in the air the first two phases (reach, pull) are short"""
	var d := float(akt["dauer"])
	if not akt.has("luft"):
		return clampf(t / d, 0.0, 1.0)
	var L: Array = akt["luft"]
	if t < float(L[0]):
		return MANTLE_F[1] * t / float(L[0])
	if t < float(L[1]):
		return lerpf(MANTLE_F[1], MANTLE_F[2], (t - float(L[0])) / (float(L[1]) - float(L[0])))
	return clampf(lerpf(MANTLE_F[2], 1.0, (t - float(L[1])) / (d - float(L[1]))), 0.0, 1.0)


func _mantle_k(f: float) -> Vector2:
	"""phase number + progress in it"""
	for i in range(5):
		if f < MANTLE_F[i + 1] or i == 4:
			return Vector2(i, clampf((f - MANTLE_F[i]) / (MANTLE_F[i + 1] - MANTLE_F[i]), 0.0, 1.0))
	return Vector2(4, 1)


func _mantle_koerper(f: float) -> Vector3:
	"""the feet-point of the figure during the mantle: [distance before the wall, height] at the end of each phase"""
	var top: float = akt["top"]
	var y0: float = akt["y0"]
	var sc: float = float(a.body_root.scale.y) if a.body_root != null else 0.95
	var reach_y := maxf(y0, top - 1.95 * sc)                 # a higher edge: a little jump to the hands
	var ks := [[float(akt["e0"]), y0], [0.31, reach_y], [0.25, maxf(y0, top - 1.0 * sc)], [0.12, maxf(y0, top - 0.64 * sc)],
			[-0.1, top - 0.42 * sc], [-0.3, top]]
	var k := _mantle_k(f)
	var i := int(k.x)
	var u := smoothstep(0.0, 1.0, k.y)
	var e := lerpf(float(ks[i][0]), float(ks[i + 1][0]), u)
	var yy := lerpf(float(ks[i][1]), float(ks[i + 1][1]), u if i != 0 else smoothstep(0.3, 1.0, k.y))
	var w: Vector3 = akt["wand"]
	var d: Vector3 = akt["dir"]
	var p := w - d * e
	return Vector3(p.x, yy, p.z)


func _klettern(dt: float) -> void:
	var f := _klettern_f()
	var von: Vector3 = akt["von"]
	var nach: Vector3 = akt["nach"]
	a.cur_speed = 0.0
	var p: Vector3
	match str(akt.get("art", "")):
		"stufe":                                           # the right foot up, the body over it, the left follows
			p = von.lerp(nach, smoothstep(0.12, 0.8, f))
			y = lerpf(von.y, nach.y, smoothstep(0.22, 0.78, f))
		"mantle":
			var m := _mantle_koerper(f)
			p = m
			y = m.y
		"leiter_oben":
			var m2 := _ueberstieg_koerper(f)
			p = m2
			y = m2.y
		_:                                                  # (pulled up from hanging: up, then forward)
			p = von.lerp(nach, smoothstep(0.5, 1.0, f))
			y = lerpf(von.y, nach.y, smoothstep(0.0, 0.65, f))
	a.position.x = p.x
	a.position.z = p.z
	if f >= 1.0:
		y = nach.y
		geh_zu("boden")


# ---- the ladder: hand over hand on real rungs ------------------------------------------------------------------------
# Four-beat diagonal (vertical ladders, Holland & Jensen 2020): right foot, left hand, left foot, right hand - one limb at
# a time, three always hold. The feet leapfrog (two rungs each), the body rises one rung per step of a foot.
# The rungs (par.dinge of the ladder): «sprosse0» height of the first above the foot of the ladder, «sprosse_d» spacing,
# «sprosse_ab» rungs before the feet-point of the figure, «wand_ab» the wall / edge before it - defaults like the
# Klettersteig of kit_parcours.gd (first 0.35 m, every 0.34 m, 0.14 m out of the rock).
func _leiter_start(d: Dictionary) -> void:
	var e: Dictionary = par.dinge[str(d["ding"])]
	var c: Vector2 = e["c"]
	var sqc: Vector2 = par.sq(c)
	var base: Vector3 = par.welt_abs(sqc.x - 0.38, sqc.y, 0.0)
	a.position = Vector3(base.x, y, base.z)
	a.heading = par.yaw_achse()
	a.rotation.y = a.heading
	var dir := vorne()
	akt = {"d": d, "e": e, "p": 0.0, "base": Vector3(base.x, y, base.z), "dir": dir, "side": dir.cross(Vector3.UP).normalized(),
			"r0": float(e.get("sprosse0", 0.35)), "dd": float(e.get("sprosse_d", 0.34)), "ab": float(e.get("sprosse_ab", 0.24)),
			"wand": float(e.get("wand_ab", 0.38))}
	_ansatz = {}
	_land = {}
	geh_zu("leiter")


func _leiter_y(p: float) -> float:
	var b: Vector3 = akt["base"]
	return b.y + maxf(0.0, float(akt["r0"]) + (p - 2.0) * float(akt["dd"]))


func _leiter_glied(j: int, p: float) -> Vector2:
	"""limb j (0 left foot, 1 right foot, 2 left hand, 3 right hand): [rung index (continuous), lift 0..1]"""
	var s: float = [1.0, 0.0, 0.5, 1.5][j]
	var o: float = [-1.0, -2.0, 2.0, 3.0][j]
	var q := p - s
	var k := floorf(q / 2.0)
	var u := clampf((q - 2.0 * k) / 0.5, 0.0, 1.0)
	var ez := u * u * (3.0 - 2.0 * u)
	return Vector2(o + 2.0 * k + 2.0 * ez, sin(u * PI))


func _leiter_punkt(j: int, idx: float, lift: float) -> Vector3:
	"""the point of limb j on rung idx (feet: the sole under the ankle - the ball of the foot on the rung; hands: the grip)"""
	var b: Vector3 = akt["base"]
	var dir: Vector3 = akt["dir"]
	var side: Vector3 = akt["side"]
	var r0: float = akt["r0"]
	var dd: float = akt["dd"]
	var ab: float = akt["ab"]
	var links := j % 2 == 0
	var rung := b + dir * ab
	if j >= 2:
		var hp := rung + side * (-0.17 if links else 0.17) + Vector3(0, r0 + idx * dd + 0.02, 0) - dir * 0.02
		return hp - dir * 0.1 * lift + Vector3(0, 0.03 * lift, 0)
	var hh := maxf(0.0, r0 + idx * dd)
	var auf := clampf(hh / 0.1, 0.0, 1.0)                     # 0 on the ground, 1 on a rung
	var boden := b + side * (-0.1 if links else 0.1)
	var stufe := rung + side * (-0.1 if links else 0.1) - dir * 0.09
	var fp := boden.lerp(stufe, auf)
	fp.y = b.y + hh + 0.02 * auf
	return fp - dir * 0.08 * lift + Vector3(0, 0.05 * lift, 0)


func _leiter(dt: float, ein: Dictionary) -> void:
	var top: float = par.top_welt(str(akt["d"]["ding"]))
	var v := float(ein.get("vor", 0.0))
	var p: float = akt["p"]
	if absf(v) > 0.15:
		p = maxf(0.0, p + v * LEITER_V / float(akt["dd"]) * dt)
		akt["p"] = p
	y = _leiter_y(p)
	a.aktion("klettern", 0.3)
	if v > 0.15 and y >= top - 2.0 * float(akt["dd"]) - 0.03:
		_leiter_oben(top)
	elif v < -0.15 and p <= 0.0:
		geh_zu("boden")


func _leiter_oben(top: float) -> void:
	"""off the top of the ladder: both hands onto the top, the right foot one rung higher, the left foot onto the top,
	the body over the edge, stand (a short mantle from the ladder)"""
	var p: float = akt["p"]
	var dir: Vector3 = akt["dir"]
	var base: Vector3 = akt["base"]
	var wand: Vector3 = Vector3(base.x, 0, base.z) + dir * float(akt["wand"])
	var lg := []
	for j in range(4):
		lg.append(_leiter_punkt(j, round(_leiter_glied(j, p).x), 0.0))
	var r_top := floorf((top - base.y - float(akt["r0"])) / float(akt["dd"]) + 0.001)
	if base.y + float(akt["r0"]) + r_top * float(akt["dd"]) > top - 0.12:
		r_top -= 1.0
	var rr := _leiter_punkt(1, r_top, 0.0)
	var o: Array = akt["d"]["oben"]
	var oben: Vector3 = par.welt_abs(float(o[0]), float(o[1]), float(akt["e"]["top"]))   # where the figure stands afterwards
	oben.y = top                                          # (welt_abs takes the height of the valley, top is the world)
	var weg := Vector3(oben.x - wand.x, 0, oben.z - wand.z)
	if weg.length() > 0.05 and weg.normalized().dot(dir) < 0.7:
		# the way on goes off to the side (the attic of the hut, K1): the short mantle of before, towards that point
		var von := pos()
		akt = {"von": von, "nach": oben, "dauer": 1.0, "d": akt["d"]}
		geh_zu("klettern")
		a.aktion("hochziehen", 1.0, top)
		return
	var e_end := -clampf(weg.dot(dir), 0.2, 1.2)
	akt = {"art": "leiter_oben", "d": akt["d"], "von": pos(), "wand": wand, "dir": dir, "side": akt["side"], "top": top, "y0": y,
			"e0": float(akt["wand"]), "e_end": e_end, "nach": wand - dir * e_end + Vector3(0, top, 0), "dauer": 1.6, "glied": lg, "rr": rr}
	geh_zu("klettern")
	a.aktion("hochziehen", 1.6, top)


const UEBER_F := [0.0, 0.3, 0.5, 0.72, 1.0]


func _ueberstieg_koerper(f: float) -> Vector3:
	var top: float = akt["top"]
	var y0: float = akt["y0"]
	var sc: float = float(a.body_root.scale.y) if a.body_root != null else 0.95
	var ks := [[float(akt["e0"]), y0], [float(akt["e0"]), y0], [0.3, maxf(y0, top - 0.8 * sc)], [0.02, top - 0.45 * sc], [float(akt.get("e_end", -0.3)), top]]
	var i := 0
	while i < 3 and f >= float(UEBER_F[i + 1]):
		i += 1
	var u := smoothstep(0.0, 1.0, clampf((f - float(UEBER_F[i])) / (float(UEBER_F[i + 1]) - float(UEBER_F[i])), 0.0, 1.0))
	var w: Vector3 = akt["wand"]
	var d: Vector3 = akt["dir"]
	var pp := w - d * lerpf(float(ks[i][0]), float(ks[i + 1][0]), u)
	return Vector3(pp.x, lerpf(float(ks[i][1]), float(ks[i + 1][1]), u), pp.z)


func _balance_start(d: Dictionary) -> void:
	var e: Dictionary = par.dinge[str(d["ding"])]
	var c: Vector2 = e["c"]
	var sqc: Vector2 = par.sq(c)
	var ls := float(e["d"]["ls"])
	var me: Vector2 = par.sq_von(pos())
	var sgn := 1.0 if me.x < sqc.x else -1.0
	var a0: Vector3 = par.welt_abs(sqc.x - sgn * ls, sqc.y, float(e["top"]))
	var a1: Vector3 = par.welt_abs(sqc.x + sgn * ls, sqc.y, float(e["top"]))
	if (e["d"] as Dictionary).has("von_tal"):              # Kapitel 6: a plank in its own direction, its ends on the ground there
		var v0 := Vector2(float(e["d"]["von_tal"][0]), float(e["d"]["von_tal"][1]))
		var v1 := Vector2(float(e["d"]["bis_tal"][0]), float(e["d"]["bis_tal"][1]))
		var mt: Vector2 = par.tal_von(pos())
		if mt.distance_to(v1) < mt.distance_to(v0):
			var vt := v0
			v0 = v1
			v1 = vt
		var hb := float(e["d"].get("ueber", 0.15))
		a0 = par.W(Vector3(v0.x, par._H(v0.x, v0.y) + hb, v0.y))
		a1 = par.W(Vector3(v1.x, par._H(v1.x, v1.y) + hb, v1.y))
	akt = {"d": d, "a0": a0, "a1": a1, "u": 0.0, "ding": str(d["ding"])}
	balance = 0.0
	var dd: Vector3 = a1 - a0
	a.heading = atan2(-dd.x, -dd.z)
	a.rotation.y = a.heading
	a.position = Vector3(a0.x, a0.y, a0.z)
	y = a0.y
	geh_zu("balance")
	kit.musik("spannung")


func _balance(dt: float, ein: Dictionary) -> void:
	var a0: Vector3 = akt["a0"]
	var a1: Vector3 = akt["a1"]
	var L := a0.distance_to(a1)
	var v := maxf(0.0, float(ein.get("vor", 0.0)))
	if Vector2(ein.get("mv", Vector2.ZERO)).length() > 0.2 and v < 0.1:
		v = 0.5                                          # touch / pad: any push walks on
	akt["u"] = clampf(float(akt["u"]) + v * 0.85 * dt / L, 0.0, 1.0)
	_bal_ph += dt
	var drift := (sin(_bal_ph * 1.7) * 0.5 + sin(_bal_ph * 3.9 + 1.0) * 0.35) * (0.55 + 0.6 * v)
	balance += (drift + balance * 0.9) * dt * (0.4 if kinder else 1.0)
	balance -= float(ein.get("quer", 0.0)) * 2.4 * dt
	if kinder:
		balance = move_toward(balance, 0.0, dt * 0.5)
	var p := a0.lerp(a1, float(akt["u"]))
	a.position.x = p.x
	a.position.z = p.z
	y = p.y
	a.cur_speed = v * 0.85
	a.aktion("balance", 0.3)
	a.body_root.rotation.z = balance * 0.25
	if absf(balance) >= 1.0:
		a.body_root.rotation.z = 0.0
		var rand_ := p + vorne().cross(Vector3.UP).normalized() * signf(balance) * 0.25
		_haengen_start(Vector3(rand_.x, p.y, rand_.z), p, "balance")
		kit.sag(kit.tx("Hoppla!"), "figur")
	elif float(akt["u"]) >= 1.0:
		a.body_root.rotation.z = 0.0
		var ziel := _balance_ab(a0, a1)
		y = main.ground_y(ziel.x, ziel.z)
		a.position = Vector3(ziel.x, y, ziel.z)
		geh_zu("boden")
		kit.musik("explore")


func _balance_ab(a0: Vector3, a1: Vector3) -> Vector3:
	"""where one steps off the log: up to 0.6 m beyond its end - but never onto something higher (22.12.2026, Kapitel 2: the
	point lay 0.1 m inside the waterfall wall, the figure stood ON the wall, 5.5 m too high, and the step never counted).
	The ground there and a little further on (the body) must not be higher than the log; else nearer, at last the log's end."""
	var dir := Vector3(a1.x - a0.x, 0, a1.z - a0.z)
	if dir.length() < 0.01:
		return a1
	dir = dir.normalized()
	for w in [0.6, 0.45, 0.3, 0.15]:
		var z: Vector3 = a1 + dir * float(w)
		var v: Vector3 = z + dir * 0.25
		if float(main.ground_y(z.x, z.z)) <= a1.y + 0.3 and float(main.ground_y(v.x, v.z)) <= a1.y + 0.3:
			return z
	return a1


func _seil_fenster() -> bool:
	return zustand == "seil" and float(akt.get("dir", 1.0)) > 0.0 and float(akt.get("u", 0.0)) > 0.7 and float(akt.get("u", 0.0)) < 0.99


func _seil(dt: float, ein: Dictionary) -> void:
	var d: Dictionary = akt["d"]
	var e: Dictionary = akt["e"]
	var dd: Dictionary = e["d"]
	var von: Vector2 = par.tal(float(dd["von"][0]), float(dd["von"][1]))
	var nach: Vector2 = par.tal(float(dd["nach"][0]), float(dd["nach"][1]))
	var top: float = float(e["top"])
	akt["u"] = clampf(float(akt["u"]) + float(akt["dir"]) * dt / 1.5, 0.0, 1.0)
	var u := float(akt["u"])
	var k := (1.0 - cos(PI * u)) * 0.5
	var v: Vector2 = von.lerp(nach, k)
	var feet_tal := top + 0.15 - 1.0 * sin(PI * k)
	var w: Vector3 = par.welt_abs(par.sq(v).x, par.sq(v).y, feet_tal)
	a.position.x = w.x
	a.position.z = w.z
	y = w.y
	a.cur_speed = 0.0
	a.aktion("schwingen", 0.3)
	par.seil_zu(str(d["ding"]), v, feet_tal + 2.05)
	if (bool(ein.get("sprung", false)) or (kinder and u > 0.85)) and _seil_fenster():
		var ziel: Vector3 = par.welt_abs(float(dd["nach"][0]), float(dd["nach"][1]), top)
		_absprung = {"p": pos(), "top": y + 1.0, "ding": ""}
		var T := 0.45
		var dz: Vector3 = ziel - pos()
		vh = Vector3(dz.x, 0, dz.z) / T
		vy = (dz.y + 0.5 * GRAV * T * T) / T
		par.seil_zu(str(d["ding"]), nach, top + 1.6)
		geh_zu("luft")
		a.aktion("sprung", 0.6)
		kit.ton("sprung")
		kit.zeitlupe(0.45, 0.5)
		return
	if u >= 1.0 and float(akt["dir"]) > 0.0:
		akt["dir"] = -1.0                                 # missed: back again (no fall, no penalty)
		kit.sag(kit.tx("Zu spät – nochmals!"), "blinki")
	elif u <= 0.0 and float(akt["dir"]) < 0.0:
		var st: Vector3 = par.welt_abs(float(dd["von"][0]), float(dd["von"][1]), top)
		y = st.y
		a.position = st
		par.seil_zu(str(d["ding"]), von, top + 1.6)
		geh_zu("boden")


func _greifen_am_absprung() -> void:
	"""falling into a gap after a jump from a rim: grab the edge where the jump started"""
	var p0: Vector3 = _absprung.get("p", pos())
	var br: Dictionary = par.bruecke.griff(p0) if par.bruecke != null else {}
	if not br.is_empty():                                 # G3: the planks under one's feet broke: hold on to the next one
		_haengen_start(br["griff"], br["auf"], "rand")
		return
	var rand_ := p0 + (Vector3(a.position.x, 0, a.position.z) - Vector3(p0.x, 0, p0.z)).normalized() * 0.3
	_haengen_start(Vector3(rand_.x, float(_absprung["top"]), rand_.z), p0, "rand")


func _haengen_start(griff: Vector3, zurueck_auf: Vector3, art: String) -> void:
	akt = {"griff": griff, "auf": zurueck_auf, "art": art, "von": akt.duplicate()}
	hoch = 0.0
	geh_zu("haengen")
	kit.ton("greifen")
	kit.musik("action")
	kit.regie.schuetteln(0.25)


func _haenge_pose() -> void:
	"""hanging: hands at the edge, the body under it, facing the wall"""
	var g: Vector3 = akt.get("griff", pos()) if zustand == "haengen" else kit.film_hang_p
	var auf: Vector3 = akt.get("auf", g) if zustand == "haengen" else kit.film_hang_auf
	var to := Vector3(auf.x - g.x, 0, auf.z - g.z)
	if to.length() > 0.05:
		a.heading = atan2(-to.x, -to.z)
		a.rotation.y = a.heading
	var back := -to.normalized() * 0.28 if to.length() > 0.05 else Vector3.ZERO
	a.position.x = g.x + back.x
	a.position.z = g.z + back.z
	y = g.y - 1.95 + 0.1 * hoch
	a.position.y = y
	a.cur_speed = 0.0
	a.aktion("haengen", 0.3)


func _haengen(dt: float, ein: Dictionary) -> void:
	_haenge_pose()
	if bool(ein.get("sprung", false)) or bool(ein.get("aktion", false)):
		hoch += 0.24
	if bool(ein.get("sprung_h", false)):
		hoch += dt / 1.2
	hoch = maxf(0.0, hoch - dt * 0.12)
	if kinder:
		hoch += dt * 0.5
	var frist := HAENGEN_S * (2.0 if kinder else 1.0)
	if kit.film_hang:
		frist = 1.0e9                                    # the cold open: no way back down
	if hoch >= 1.0:
		var art := str(akt["art"])
		var auf: Vector3 = akt["auf"]
		kit.aktion_fertig("haengen")
		if art == "balance":
			var alt: Dictionary = akt["von"]
			akt = {"von": pos(), "nach": auf, "dauer": 1.0}
			geh_zu("klettern")
			a.aktion("klettern", 1.0)
			kit.nach_klettern = alt                       # back onto the log afterwards
		else:
			var g: Vector3 = akt["griff"]
			var to := Vector3(auf.x - g.x, 0, auf.z - g.z).normalized() * 0.55
			akt = {"von": pos(), "nach": Vector3(g.x + to.x, g.y, g.z + to.z), "dauer": 1.1}
			geh_zu("klettern")
			a.aktion("klettern", 1.1)
		kit.musik("explore")
	elif t > frist:
		zurueck()


func _heben(dt: float) -> void:
	a.cur_speed = 0.0
	if t > 0.05 and t < 0.1:
		a.aktion("heben", 1.6)
	if t > 1.8:
		kit.aktion_fertig("maggie_heben")
		geh_zu("boden")


# ---- 28.11.2026: hands and feet on their points (anim_mensch.gd ik / kit, figur_paket.gd ik_nach) ----------------------
func _glieder(dt: float) -> void:
	"""after the figure moved: where the hands and feet must be in this frame, and what the body is doing (anim.kit)"""
	var A = a.anim if ok() else null
	if A == null:
		return
	var ik := {}
	var info := {}
	var side := vorne().cross(Vector3.UP).normalized()
	match zustand:
		"boden":
			if not _ansatz.is_empty():                        # the knees bend: the feet stay where they are
				var fa: Array = _ansatz["f"]
				var sb: int = int(_ansatz.get("stand", -1))
				var u_a := 1.0 - clampf((float(_ansatz["bis"]) - kit.uhr) / maxf(float(_ansatz.get("dauer", 0.15)), 0.01), 0.0, 1.0)
				if float(a.cur_speed) < 1.0 or sb >= 0:
					for i in range(2):
						if sb >= 0 and i == sb:
							ik["f%d" % i] = [fa[i], 1.0, 0.55 * smoothstep(0.35, 1.0, u_a)]   # onto the forefoot, the heel up
						elif sb < 0:
							ik["f%d" % i] = [fa[i], 1.0]
						elif not bool(_ansatz.get("kette", false)):
							ik["f%d" % i] = [fa[i], 1.0 - smoothstep(0.3, 1.0, u_a)]   # the leading foot leaves the ground first
						else:                                         # in the rhythm: the free foot swings through, well above the stone
							var fwd := vorne()
							ik["f%d" % i] = [(fa[sb] as Vector3) + fwd * lerpf(-0.26, 0.12, u_a) + Vector3(0, 0.24, 0), 1.0]
				ik["boden"] = true
				info["einbein"] = sb
				var z = _stein_ziel(_ansatz["mv"])
				if z is Vector3:
					info["blick"] = z
					var z2 = _stein_ziel(_ansatz["mv"], z)
					if z2 is Vector3:
						info["blick"] = (z as Vector3).lerp(z2, 0.3)
			elif not _land.is_empty():
				if kit.uhr >= float(_land["bis"]):
					_land = {}
				else:
					var fl: Array = _land["f"]
					var los := 1.0 - smoothstep(0.15, 0.6, a.ctl_move.length())   # walking on: the feet go their way
					if bool(_land.get("einbein", false)):       # one foot holds; the free one comes down if no jump follows
						var lb: int = int(_land["bein"])
						var tl2: float = kit.uhr - float(_land["t0"])
						var ab := smoothstep(0.32, 0.52, tl2) if _puffer < 0.0 else 0.0
						ik["f%d" % lb] = [fl[lb], 1.0]
						var hoch_hinten: Vector3 = (fl[lb] as Vector3) - vorne() * 0.26 + Vector3(0, 0.24, 0)   # the free foot held up behind
						var fb: Vector3 = fl[1 - lb]
						ik["f%d" % (1 - lb)] = [hoch_hinten.lerp(fb, smoothstep(0.0, 1.0, ab)) + Vector3(0, 0.05 * sin(ab * PI), 0), 1.0]
						info["einbein"] = lb
						info["frei"] = ab
					elif float(_land.get("lauf", 0.0)) < 2.6 and los > 0.01:
						ik["f0"] = [fl[0], los]
						ik["f1"] = [fl[1], los]
					ik["boden"] = true
					if _land.has("blick"):
						info["blick"] = _land["blick"]
		"luft":
			a.aktion("sprung", 0.3)
			var ts: float = kit.uhr - float(_flug.get("t0", kit.uhr))
			var g: float = _grund(pos() + vh * 0.1)
			var disc := vy * vy + 2.0 * GRAV * maxf(0.0, y - g)
			info = {"ts": ts, "tl": maxf(0.0, (vy + sqrt(disc)) / GRAV), "lauf": float(_flug.get("lauf", 0.0)),
					"stein": bool(_flug.get("stein", false)), "bein": int(_flug.get("bein", -1))}
			if _flug.get("fuss") is Vector3 and ts < 0.16:      # the swinging foot goes on forward and up (never into the stone)
				var lb2: int = int(_flug.get("bein", 0))
				var ff: Vector3 = (_flug["fuss"] as Vector3) + vorne() * (0.12 + Vector2(vh.x, vh.z).length() * ts) + Vector3(0, 0.24 + 0.6 * ts, 0)
				ik["f%d" % lb2] = [ff, 1.0 - smoothstep(0.08, 0.16, ts)]
			if _flug.get("ziel") is Vector3:
				info["blick"] = _flug["ziel"]
				if _flug.get("weiter") is Vector3 and float(info["tl"]) < 0.25:
					info["blick"] = (_flug["ziel"] as Vector3).lerp(_flug["weiter"], 0.4)   # landing: the eyes go on
			ik["boden"] = true
		"klettern":
			match str(akt.get("art", "")):
				"mantle":
					_glieder_mantle(ik, info)
				"leiter_oben":
					_glieder_ueberstieg(ik, info)
				"stufe":
					_glieder_stufe(ik)
			ik["boden"] = true
		"leiter":
			var p: float = akt["p"]
			var an := smoothstep(0.0, 0.3, t)                 # the hands and feet go to the rungs
			for j in range(4):
				var gl := _leiter_glied(j, p)
				var key: String = ["f0", "f1", "h0", "h1"][j]
				ik[key] = [_leiter_punkt(j, gl.x, gl.y), an]
			info["leiter"] = p
			ik["boden"] = true
		"haengen":
			var gr: Vector3 = akt.get("griff", pos())
			for i in range(2):
				ik["h%d" % i] = [gr + side * (0.21 if i == 1 else -0.21) + Vector3(0, 0.015, 0), 1.0]
		"film":
			if kit.film_hang:
				var gr2: Vector3 = kit.film_hang_p
				for i in range(2):
					ik["h%d" % i] = [gr2 + side * (0.21 if i == 1 else -0.21) + Vector3(0, 0.015, 0), 1.0]
	var arm_l: float = 0.62 * float(a.body_root.scale.y) if a.body_root != null else 0.6
	for i in range(2):                                    # out of reach (the body is past the edge): the hand lets go
		var hk := "h%d" % i
		if ik.has(hk) and a.arms.size() > i:
			var dd: float = (a.arms[i][0] as Node3D).global_position.distance_to(ik[hk][0])
			ik[hk][1] = float(ik[hk][1]) * (1.0 - smoothstep(arm_l * 0.98, arm_l * 1.25, dd))
	var bein_l: float = 0.85 * float(a.body_root.scale.y) if a.body_root != null else 0.8
	for i in range(2):                                    # a foot that cannot stay: it comes along (heel up, toes drag)
		var fk := "f%d" % i
		if ik.has(fk) and a.legs.size() > i:
			var hp: Vector3 = (a.legs[i][0] as Node3D).global_position
			var fz: Vector3 = ik[fk][0] + Vector3(0, 0.06, 0)
			if hp.distance_to(fz) > bein_l:
				ik[fk][0] = hp + (fz - hp).normalized() * bein_l - Vector3(0, 0.06, 0)
	if not ik.is_empty():
		_ik_bis = kit.uhr + 0.5                           # the end of an action fades out: still no foot in the ground
	elif kit.uhr < _ik_bis and zustand == "boden":
		ik["boden"] = true
	A.ik = ik
	A.kit = info
	if not ik.is_empty():
		A.ik_spaet()


static func _bogen(von: Vector3, nach: Vector3, u: float, hoch: float, weg := Vector3.ZERO) -> Vector3:
	"""a foot / hand on its way: up in an arc (and away from a wall), down onto the point"""
	var e := u * u * (3.0 - 2.0 * u)
	var lift := sin(clampf(u, 0.0, 1.0) * PI)
	return von.lerp(nach, e) + Vector3(0, hoch * lift, 0) + weg * lift


func _gewicht(f: float, an0: float, an1: float, ab0 := 2.0, ab1 := 3.0) -> float:
	return smoothstep(an0, an1, f) * (1.0 - smoothstep(ab0, ab1, f))


func _glieder_mantle(ik: Dictionary, info: Dictionary) -> void:
	var f := _klettern_f()
	var luft := akt.has("luft")
	var k := _mantle_k(f)
	info["mantle"] = k.x + k.y
	var w: Vector3 = akt["wand"]
	var dir: Vector3 = akt["dir"]
	var side: Vector3 = akt["side"]
	var top: float = akt["top"]
	var y0: float = akt["y0"]
	var kante := Vector3(w.x, top, w.z)
	info["blick"] = kante + dir * 0.3
	# hands: right first, then left; on the top just behind the edge - they stay until the figure stands
	for i in range(2):
		var g := kante + dir * 0.07 + side * (0.21 if i == 1 else -0.21) + Vector3(0, 0.015, 0)
		var an := 0.03 if i == 1 else 0.07
		if luft:
			an = -0.05                                        # (already there: half on it in the first picture)
		ik["h%d" % i] = [g, _gewicht(f, an, an + 0.09, 0.84 + 0.03 * i, 0.93 + 0.03 * i)]
	# feet: a step to the wall, the right foot on the wall, the left hangs; the right knee onto the edge; both up
	var f0: Array = akt["f0"]
	var st := [w - dir * 0.31 - side * 0.1, w - dir * 0.31 + side * 0.1]
	for i in range(2):
		st[i].y = maxf(_grund(st[i]), y0) if luft else _grund(st[i])   # (grabbed in the air: the feet against the wall)
	var oben := [kante + dir * 0.3 - side * 0.1, kante + dir * 0.33 + side * 0.1]
	var wand_r := w - dir * 0.11 + side * 0.1
	wand_r.y = y0 + clampf(0.42 * (top - y0), 0.25, 0.6)
	# left foot: step, stand, hang (FK) from the pull on, up onto the top at the end
	var lf: Vector3 = _bogen(f0[0], st[0], clampf((f - 0.04) / 0.1, 0.0, 1.0), 0.08)
	var lw := 1.0 - smoothstep(0.24, 0.34, f) if not luft else 0.0   # (in the air there is nothing to stand on: the left leg hangs)
	if f > 0.78:                                              # (the knee came up by itself: anim «hochziehen»)
		var u := clampf((f - 0.8) / 0.1, 0.0, 1.0)
		lf = _bogen(kante + dir * 0.05 - side * 0.1 + Vector3(0, 0.12, 0), oben[0], u, 0.08)
		lw = smoothstep(0.79, 0.84, f)
	ik["f0"] = [lf, lw]
	# right foot: step, onto the wall, off it; the knee on the edge; then the foot on the top
	if f < 0.62:
		var rf: Vector3 = _bogen(f0[1], st[1], clampf(f / 0.1, 0.0, 1.0), 0.08)
		if f > 0.15:
			rf = _bogen(st[1], wand_r, clampf((f - 0.15) / 0.1, 0.0, 1.0), 0.1, -dir * 0.08)
		if luft:                                              # straight onto the wall
			rf = _bogen(f0[1], wand_r, clampf(f / 0.25, 0.0, 1.0), 0.05, -dir * 0.08)
		ik["f1"] = [rf, (1.0 - smoothstep(0.56, 0.62, f)) * (smoothstep(0.0, 0.2, f) if luft else 1.0)]
	elif f < 0.86:
		var knie := kante + dir * 0.13 + side * 0.09 + Vector3(0, 0.06, 0)
		ik["k1"] = [knie, smoothstep(0.62, 0.7, f) * (1.0 - smoothstep(0.82, 0.86, f)), knie - dir * 0.4 + Vector3(0, 0.03, 0)]
	else:
		ik["f1"] = [_bogen(kante + dir * 0.0 + side * 0.1 + Vector3(0, 0.05, 0), oben[1], clampf((f - 0.84) / 0.1, 0.0, 1.0), 0.12),
				smoothstep(0.84, 0.9, f)]


func _glieder_ueberstieg(ik: Dictionary, info: Dictionary) -> void:
	var f := clampf(t / float(akt["dauer"]), 0.0, 1.0)
	info["mantle"] = lerpf(1.0, 2.6, smoothstep(0.25, 0.72, f)) + 1.8 * smoothstep(0.72, 1.0, f)
	var w: Vector3 = akt["wand"]
	var dir: Vector3 = akt["dir"]
	var side: Vector3 = akt["side"]
	var top: float = akt["top"]
	var kante := Vector3(w.x, top, w.z)
	var lg: Array = akt["glied"]
	info["blick"] = kante + dir * 0.4
	for i in range(2):                                        # hands: from the rungs onto the top (left first)
		var g := kante + dir * 0.1 + side * (0.2 if i == 1 else -0.2) + Vector3(0, 0.015, 0)
		var u := clampf((f - (0.0 if i == 0 else 0.12)) / 0.18, 0.0, 1.0)
		var hp := _bogen(lg[2 + i], g, u, 0.06, -dir * 0.02)
		ik["h%d" % i] = [hp, 1.0 - smoothstep(0.78 + 0.04 * i, 0.9 + 0.04 * i, f)]
	var nach2: Vector3 = akt["nach"]
	var oben := [kante + dir * 0.24 - side * 0.1, nach2 + side * 0.1 + dir * 0.03]
	# right foot: one rung up, then onto the top last; left foot: from its rung onto the top
	var rf: Vector3 = _bogen(lg[1], akt["rr"], clampf((f - 0.26) / 0.16, 0.0, 1.0), 0.06, -dir * 0.08)
	if f > 0.76:
		rf = _bogen(akt["rr"], oben[1], clampf((f - 0.76) / 0.16, 0.0, 1.0), 0.14, -dir * 0.05)
	ik["f1"] = [rf, 1.0]
	ik["f0"] = [_bogen(lg[0], oben[0], clampf((f - 0.46) / 0.18, 0.0, 1.0), 0.18, -dir * 0.12), 1.0]


func _glieder_stufe(ik: Dictionary) -> void:
	var f := clampf(t / float(akt["dauer"]), 0.0, 1.0)
	var von: Vector3 = akt["von"]
	var nach: Vector3 = akt["nach"]
	var dir: Vector3 = akt["dir"]
	var side: Vector3 = akt["side"]
	var f0: Array = akt["f0"]
	var h := maxf(0.0, nach.y - von.y)
	var r1 := nach + side * 0.1 + dir * 0.03
	var l1 := nach - side * 0.1
	r1.y = _grund(r1)
	l1.y = _grund(l1)
	ik["f1"] = [_bogen(f0[1], r1, clampf(f / 0.42, 0.0, 1.0), 0.1 + 0.25 * h), 1.0]
	ik["f0"] = [_bogen(f0[0], l1, clampf((f - 0.38) / 0.42, 0.0, 1.0), 0.08 + 0.2 * h), 1.0]


func info() -> Dictionary:
	var p := pos()
	var o := {"zustand": zustand, "t": snappedf(t, 0.01), "x": snappedf(p.x, 0.01), "y": snappedf(p.y, 0.01), "z": snappedf(p.z, 0.01),
		"speed": snappedf(float(a.cur_speed), 0.01) if ok() else 0.0, "nass": nass, "hoch": snappedf(hoch, 0.01),
		"balance": snappedf(balance, 0.01), "log": log_.slice(-10)}
	if ok():
		var sqp: Vector2 = par.sq_von(p)
		o["s"] = snappedf(sqp.x, 0.01)
		o["q"] = snappedf(sqp.y, 0.01)
		o["prompt"] = prompt()
	return o
