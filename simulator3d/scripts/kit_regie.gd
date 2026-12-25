extends RefCounted
## Abenteuer-Kit (Grossvater-Neubau, Besitzer 20.11.2026): die Kamera-Regie. Baut auf der Kamera-Mathematik der Trailer-Bühne
## auf (trailer_buehne.gd kamera(): fahrt / folge / kreis, Boden-Abstand) und ergänzt sie fürs Spielen:
##   * Folgekamera hinter der Figur wie an einem Federarm: weich nachziehen, dreht sich beim Gehen selbst hinter die Figur
##     (Handy/iPad: «Kamera folgt selbst»), Wischen / Maus / rechter Stick schaut um; Kollision mit Gelände und Parcours
##     (main.ground_y entlang der Linie: der Arm wird kürzer, die Kamera bleibt nie im Fels).
##   * Einstellungen (Shots): establish (weit, hoch, langsames Treiben) · schulter (über die Schulter, Blick voraus) ·
##     reveal (tief und nah, dann hoch und weit auf das Ziel) · fahrt (von s, q, h nach «nach», Blick auf
##     «blick») · nah (ganz nah an einem Ding) · fix (fester Punkt) ·
##     maggie (folgt Maggie, wenn man sie steuert). Schnitt = sofort, Blende = weich (d s).
##     22.12.2026: die Kamera ist eine Kugel am Ende des Arms, alles ist eine LÄNGE dieses Arms (_fegen: Boden, Felsbrocken,
##     Wände, Decken) – hinein sofort, hinaus langsam, um die Ecke vorausschauend; nichts wird nachträglich verschoben.
##   * Kino-Balken (Letterbox), kurze Zeitlupe (Engine.time_scale, immer zurück), Rütteln.
##   * Filmszenen: spiele(liste, fertig) – eine einfache Zeitleiste {t, k, …}: shot, sag (Untertitel), zug (Figur / Maggie
##     geht), ton, musik, zeitlupe, balken, wetter, blende, farbe (Rückblende), figur_setzen, figur_haengen, tor_auf,
##     spiel_haengen (Film endet in einer Spielszene) … Überspringen (Esc / Leertaste / Aktion / Knopf) = alles bis zum Ende
##     auf einmal anwenden (Endpositionen, Wetter, Musik), dann weiter.
##   * Ausblicke (G4, Besitzer 24.12.2026): an 1 bis 2 Stellen pro Kapitel (kit_ausblicke.gd) dreht die Folgekamera kurz weich zu
##     etwas Sehenswertem (ausblick()). Eigenes Umschauen, Springen oder eine Aktion beendet das sofort; die Laufrichtung bleibt
##     die der Folgekamera (lauf_basis()). Dasselbe braucht «Frei erkunden» für die Ankunft (erkunden_ankunft.gd). Mit
##     «Bewegung reduzieren» und in engen Räumen gar nicht; Lite: nur nahe Ziele (AB_LITE).
## Lite: kein Kamera-Wippen, der Federarm prüft nur 6 Punkte statt 12.

const AnimKamera = preload("res://scripts/anim_kamera.gd")
const Quality = preload("res://scripts/quality.gd")
const Ausblicke = preload("res://scripts/kit_ausblicke.gd")

var kit
var main
var cam: Camera3D
var art := "folge"                   # folge | shot | maggie
var yaw := 0.0                       # follow: the camera stands behind at this heading (like actor.heading)
var pitch := 0.32
var dist := 4.2
var dist_ist := 4.2
var drag_t := -100.0                 # when the player looked round last (the camera then waits before it follows)
var balken := 0.0                    # 0..1 letterbox (HUD draws it)
var balken_ziel := 0.0
var _shot := {}
var _shot_t := 0.0
var _von := Transform3D()            # blend start
var _blend := 0.0
var _rueck := 0.0
var _zl_bis := -1.0                  # slow motion until (real time, s)
var _zl_f := 1.0
# film
var film: Array = []
var film_t := 0.0
var film_i := 0
var film_fertig: Callable
var film_an := false
var _zuege: Array = []               # [wer, ziel world, done]


func _init(k) -> void:
	kit = k
	main = k.main
	cam = main.view_cam


func ziel_figur() -> Vector3:
	var f = kit.figur
	if str(f.zustand) == "haengen" and f.akt.get("griff", null) is Vector3:
		return (f.akt["griff"] as Vector3) + Vector3(0, 0.25, 0)   # hanging: look at the hands on the edge (not under it)
	var kh := 1.45
	if kit.has_method("kopf_hoehe"):
		kh = float(kit.kopf_hoehe())                       # (the adventure: lower when crouching, crawling, lying, swimming)
	return f.pos() + Vector3(0, kh, 0)


# =======================================================================================================================
# every frame (after the figure)
# =======================================================================================================================
func tick(dt: float, real_dt: float, ein: Dictionary) -> void:
	cam = main.view_cam
	if cam == null:
		return
	AnimKamera.weg(cam)
	main.view_mode = 0
	cam.fov = float(_shot.get("fov", 62.0)) if art == "shot" else (_fov_ist if _wie_folge() else 62.0)
	cam.far = 7000.0
	_zeitlupe_tick(real_dt)
	balken = move_toward(balken, balken_ziel, real_dt * 2.5)
	if film_an:
		_film_tick(dt)
	var look: Vector2 = ein.get("look", Vector2.ZERO)
	if look != Vector2.ZERO:
		yaw -= look.x
		pitch = clampf(pitch + look.y, -0.25, 1.15)
		drag_t = kit.uhr
	if float(ein.get("zoom", 0.0)) != 0.0:
		dist = clampf(dist + float(ein["zoom"]), 2.2, 9.0)
	var want: Transform3D
	match art:
		"shot":
			want = _shot_xform(dt)
		"maggie":
			want = _maggie_xform(dt)
		_:
			want = _folge_xform(ziel_figur(), _dist_fuer_zustand(), dt, float(kit.figur.a.heading))
	_folge_b = want.basis
	want = _ausblick_tick(want, dt, ein)
	if _blend > 0.0:
		_rueck = minf(1.0, _rueck + dt / _blend)
		var k := smoothstep(0.0, 1.0, _rueck)
		cam.global_transform = _von.interpolate_with(want, k)
		if _rueck >= 1.0:
			_blend = 0.0
	else:
		cam.global_transform = want
	_schuetteln_tick(dt)
	if art == "folge" and not Quality.lite():
		AnimKamera.wippen(main, cam, kit.figur.a, dt)


func _maggie_xform(dt: float) -> Transform3D:
	"""steering Maggie: the camera behind her, looking past her to the next target (window, then bolt) - both in the picture.
	22.12.2026 («Maggie zuerst», Kapitel 6): it is pulled towards HER when rock is in the way (it was pulled to the point 2.8 m
	ahead of her and stood in front of her), and under a ceiling (the chamber, the crawling passage) it is the follow camera of
	the figure, near behind her"""
	var hp: Vector3 = kit.hund_pos() + Vector3(0, 0.35, 0)
	var z = kit.ziel_welt()
	var dach := not _raum_bei(kit.hund_pos()).is_empty()
	if dach != _m_dach:
		_m_dach = dach
		if _blend <= 0.0:                                  # softly from one to the other
			_von = cam.global_transform
			_blend = 0.8
			_rueck = 0.0
		if dach:
			var fd := Vector3(-sin(kit.hund_heading()), 0, -cos(kit.hund_heading()))
			if _m_dir != Vector3.ZERO and kit.uhr - _m_uhr < 0.5:
				fd = _m_dir                                 # the way the camera looks already
			elif z is Vector3 and Vector2(z.x - hp.x, z.z - hp.z).length() > 0.3:
				fd = z - hp
			yaw = atan2(-fd.x, -fd.z)
			_tp_ok = false
	if dach or not (z is Vector3):
		return _folge_xform(hp, 1.7 if dach else 2.6, dt, kit.hund_heading())
	var to: Vector3 = (z as Vector3) - hp
	to.y = 0.0
	var dir := to.normalized() if to.length() > 0.3 else Vector3(-sin(kit.hund_heading()), 0, -cos(kit.hund_heading()))
	# (right at the goal the direction to it means nothing: when she ran past it the camera went half round her, 14° a picture)
	if kit.uhr - _m_uhr > 0.5 or _m_dir == Vector3.ZERO:
		_m_dir = dir
	elif to.length() > 1.6:
		var dw := wrapf(atan2(dir.x, dir.z) - atan2(_m_dir.x, _m_dir.z), -PI, PI)
		_m_dir = _m_dir.rotated(Vector3.UP, clampf(dw, -2.5 * dt, 2.5 * dt))
	_m_uhr = kit.uhr
	dir = _m_dir
	# (a goal far away - Maggie steered freely on the meadow of Kapitel 6: the point lay 24 m ahead, and «no rock between the
	# camera and what it looks at» pulled the camera 16 m away from her; goals of the scenes are nearer than 8 m: unchanged)
	var mid: Vector3 = hp + ((z as Vector3) - hp).limit_length(8.0) * 0.35
	var want := frei_ziehen(hp - dir * 3.2 + Vector3(0, 2.0, 0), hp)
	want = hp + (want - hp).limit_length(4.2)              # (lifted over a rock: along the free line, not far up)
	# (pulled near to her: it looks at her, not past her - else she is under the lower edge of the picture)
	var lk := hp.lerp(mid, clampf((want.distance_to(hp) - 1.2) / 2.0, 0.0, 1.0))
	var tr := Transform3D(Basis.IDENTITY, want).looking_at(lk, Vector3.UP)
	return cam.global_transform.interpolate_with(tr, clampf(dt * 4.0, 0.0, 1.0)) if _blend <= 0.0 else tr


func _dist_fuer_zustand() -> float:
	match str(kit.figur.zustand):
		"haengen":
			return 3.0
		"balance", "seil":
			return 4.8
		"leiter", "klettern":
			return 3.6
	return dist


# ---- the follow camera (Besitzer 21.11.: «folgt und dreht schlecht»): springs instead of lerps -------------------------
#   * the point it looks at follows the figure on a critically damped spring, a little ahead in the direction of movement
#   * when the figure moves and nobody turned the camera for AUTO_NACH s, it swings behind it - softly (a spring on the angle,
#     its strength fades in), and not when the figure walks towards the camera (no wild half turns)
#   * mouse / right stick / swipe take over at once; afterwards it comes back smoothly
#   * the spring arm: shorter at once when rock is in the way, longer again only after the way was free for a moment
#     (no jitter between two lengths)
#   * distance and height per state: climbing / ladder / hanging closer and higher, on the log and the rope further away
const AUTO_NACH := 1.4
const VORLAUF := 0.55                 # s of movement the camera looks ahead
var _tp := Vector3.ZERO               # the smoothed point it looks at
var _tp_v := Vector3.ZERO
var _tp_ok := false
var _yaw_v := 0.0
var _vor := Vector3.ZERO              # the smoothed look-ahead
var _arm := 1.0                       # the free part of the spring arm (0.35..1)
var _arm_frei_t := 0.0
var _pit_ist := 0.32
var _p_alt := Vector3.ZERO


static func feder3(x: Vector3, v: Vector3, ziel: Vector3, w: float, dt: float) -> Array:
	"""critically damped spring (no overshoot): [x, v] after dt; w = stiffness (1/s)"""
	var f := 1.0 + 2.0 * dt * w
	var dtw2 := dt * w * w
	var det := f + dt * dtw2
	var v2 := (v + (ziel - x) * dtw2) / det
	return [x + v2 * dt, v2]


static func feder1(x: float, v: float, ziel: float, w: float, dt: float) -> Array:
	var f := 1.0 + 2.0 * dt * w
	var dtw2 := dt * w * w
	var det := f + dt * dtw2
	var v2 := (v + (ziel - x) * dtw2) / det
	return [x + v2 * dt, v2]


func _kugeln_nah(tp: Vector3, want: Vector3) -> Array:
	"""the rock details (kit_schlucht.gd kugeln: boulders, chunks, slabs - not in main.ground_y) near the arm"""
	var sch = kit.par.schlucht if kit.par != null else null
	var alle := []
	if sch != null:
		alle = sch.kugeln_welt(Callable(kit.par, "W"))
	if kit.get("k3") != null:                              # Kapitel 3: the Seeblock
		alle += kit.k3.kugeln_welt()
	if alle.is_empty():
		return []
	var out := []
	var mid := (tp + want) * 0.5
	var r0 := tp.distance_to(want) * 0.5 + 3.0
	for k in alle:
		if (k[0] as Vector3).distance_to(mid) < r0 + float(k[1]):
			out.append(k)
	return out


# ---- 22.12.2026 (Besitzer, Paket C: «Kein Springen an der Tür, kein Flackern an Wänden, mehr Abstand in engen Räumen») ------
# Before: the arm was measured along a line, and afterwards the finished position was pushed about - on to the ground + 0.4 m,
# into the room of the figure, under its ceiling, out of walls and boulders. Each of these pushes jumps at an edge: at the door
# of the hut 3.8 m and 130° in one picture, in front of a wall the camera changed between two places with every picture.
# Now the camera is a ball (KUGEL_R) at the end of the arm, and everything is a LENGTH of this arm: the ball is swept from the
# head along the direction (yaw, pitch); ground, rock details, walls (main's obstacles, with their height) and ceilings end it.
# The position is always head + direction × length - it never leaves the free line to the figure, so nothing is left to push.
#   * in: at once when the ball would be in something («hart»); softly for everything that is only a wish - the room of the
#     figure (the camera comes in through the door behind it), a shorter arm of the state, and what is about to come into the
#     arm (the same sweep 0.25 s ahead: round a corner the arm is already short when the wall arrives)
#   * out: only after the way was free for 0.35 s, slowly (no change between two lengths)
#   * in a room it leans to the side (_raum_schub), so that its end slides along the walls: as long as the room allows
#   * under a ceiling the arm is flatter (it fits under it) instead of the camera being pressed down afterwards
#   * at a wall: «from above» is a state with its own clock (not a question of every picture); turning to where there is room
#     keeps its side; neither works against the hand (mouse / right stick / swipe: 1 s of peace after the last movement)
#   * very near (a narrow room): a wider picture angle (62° → 74°) instead of the back of the head filling the picture
const KUGEL_R := 0.35                 # the ball of the camera: near plane 0.05 m + reserve (ground, rock details)
const WAND_R := 0.22                  # … at walls (main's obstacles): a door of 1 m stays a way through for the arm
const FUEHLER := 0.14                 # rad: two feelers beside the arm (what comes in from the side shortens it softly)
const D_MIN := 0.35
const RAUM_MIN := 2.0                 # the room of the figure never asks for a shorter arm than this (it stands in the door)
const HAND_RUHE := 1.0                # s after the hand turned the camera: no turning / lifting by itself
var _d := 4.2                         # the length of the arm now (m)
var _d_ok := false
var _hoch_t := 0.0                    # > 0: look from above (a wall right behind the figure)
var _schwenk := 0.0                   # the side the arm turned to last (to where there is room)
var _fov_ist := 62.0
var _decken: Array = []
var _decken_ok := false
var _raum := {}                       # the room (DECKEN) the figure is in
var _schnitt_t := 0.0                 # > 0: just after a cut (s)
var _heb := 0.0                       # the camera lifted out of the ground (m)
var _schub := 0.0                     # in a room: the arm leans to the side (rad), sliding along the walls
var _um_ks: Array = []                # what is round the figure in this picture (_umgebung)
var _um_obs: Array = []
var _um_dk: Array = []                # [s, q, ls, lq, height] of the ceilings
var _m_uhr := -100.0
var _m_dach := false                  # steering Maggie under a ceiling: the follow camera behind her
var _m_dir := Vector3.ZERO            # steering Maggie: the direction the camera looks along


func _decken_liste() -> Array:
	if not _decken_ok:
		_decken_ok = true
		if kit.get("daten") != null and kit.daten != null:
			_decken = kit.daten.get_script_constant_map().get("DECKEN", [])
	return _decken


func _wie_folge() -> bool:
	"""rooms and ceilings count: the figure - and Maggie under a ceiling while one steers her"""
	return art == "folge" or (art == "maggie" and _m_dach)


func _decke(sq: Vector2, g: float) -> float:
	"""the ceiling over a point ([s, q], g = the ground there) for the camera (kit_abenteuer.decke_bei), but never lower than
	1.25 m over the ground there: the floor of a room is measured once in its middle - in the sloping passage of Kapitel 6 that
	«ceiling» lay 3 m under the floor of the chamber (the camera of the game check stood in the rock for 523 pictures)"""
	for dc in _um_dk:
		if absf(sq.x - float(dc[0])) < float(dc[2]) and absf(sq.y - float(dc[1])) < float(dc[3]):
			var h := maxf(float(dc[4]), g + 1.25)
			if kit.get("k3") != null and kit.k3.has_method("gang_decke_welt"):
				h = minf(h, kit.k3.gang_decke_welt(sq))      # low behind her / the crawling figure: the real roof of the passage
			return h
	return INF


func _decke_ueber(w: Vector3) -> float:
	return INF if _um_dk.is_empty() else _decke(kit.par.sq_von(w), main.ground_y(w.x, w.z))


func _raum_der_figur() -> Dictionary:
	return _raum_bei(kit.hund_pos() if art == "maggie" else kit.figur.pos())


func _raum_bei(w: Vector3) -> Dictionary:
	var L := _decken_liste()
	if L.is_empty() or kit.par == null:
		return {}
	var fs: Vector2 = kit.par.sq_von(w)
	for dc in L:
		if absf(fs.x - float(dc["s"])) < float(dc["ls"]) and absf(fs.y - float(dc["q"])) < float(dc["lq"]):
			return dc
	return {}


func _umgebung(tp: Vector3, r: float) -> void:
	"""once per picture: everything the arm could meet within r (rock details, main's obstacles, ceilings) - the sweeps of this
	picture (up to a dozen) only look at these lists"""
	_um_ks = _kugeln_nah(tp - Vector3(r, 0, 0), tp + Vector3(r, 0, 0))
	_um_obs = []
	_um_dk = []
	var tp2 := Vector2(tp.x, tp.z)
	if main.has_method("_ob_near"):
		var c: float = main.OB_CELL
		var seen := {}
		for x in range(int(floor((tp2.x - r) / c)) - 1, int(floor((tp2.x + r) / c)) + 2):
			for z in range(int(floor((tp2.y - r) / c)) - 1, int(floor((tp2.y + r) / c)) + 2):
				for o in main.ob_grid.get(Vector2i(x, z), []):
					if seen.has(o["id"]):
						continue
					seen[o["id"]] = true
					if o.has("r") and float(o["r"]) < 0.45:
						continue                           # thin things (trunks, poles) hide nobody: the camera slides round them
					if float(main._ob_closest(o, tp2)[1]) < r:
						_um_obs.append(o)
	if _wie_folge() and not _decken_liste().is_empty() and kit.par != null:
		var fy: float = kit.hund_pos().y if art == "maggie" else kit.figur.pos().y
		for dc in _decken_liste():                         # (kit.decke_bei: the same height everywhere under one ceiling)
			var h: float = kit.decke_bei(kit.par.welt(float(dc["s"]), float(dc["q"])), fy)
			_um_dk.append([float(dc["s"]), float(dc["q"]), float(dc["ls"]), float(dc["lq"]), h])


func _fegen(tp: Vector3, dir: Vector3, L: float) -> Vector2:
	"""the ball of the camera swept from tp along dir: x = how far it is free of ground, rock details, walls and ceilings (m,
	up to L), y = how far it stays in the room of the figure (m, up to x)"""
	var n := clampi(int(ceil(L / (0.3 if Quality.lite() else 0.2))), 6, 30)   # thin walls (0.6 m) are not jumped over
	var mid := tp + dir * (L * 0.5)
	var mid2 := Vector2(mid.x, mid.z)
	var tp2 := Vector2(tp.x, tp.z)
	var ks := []
	for k in _um_ks:
		if (k[0] as Vector3).distance_to(mid) < L * 0.5 + float(k[1]) + KUGEL_R:
			ks.append(k)
	var obs := []
	var rr := []
	for o in _um_obs:
		if float(main._ob_closest(o, mid2)[1]) < L * 0.5 + WAND_R:
			obs.append(o)                                  # the figure at a wall: the ball may be as near to it as the head is
			rr.append(clampf(float(main._ob_closest(o, tp2)[1]) - 0.05, 0.12, WAND_R))
	var mit_decke := not _um_dk.is_empty()
	var mit_raum := _wie_folge() and not _raum.is_empty()
	var mitte := 0.55 if _raum.is_empty() else 0.2         # (in a room: a bunk, a sloping floor - the arm is flat there anyway)
	var weich := -1.0
	var frei := 0.0
	for i in range(1, n + 1):
		var f := float(i) / float(n)
		var s := f * L
		var q := tp + dir * s
		var g: float = main.ground_y(q.x, q.z)
		var zu := false
		if s >= 0.7:                                       # (right at the figure - a step, the log it stands on - does not count)
			# clearance: 0.35 m at the ends, up to 0.9 m in the middle - a wall top just under the line filled the lower half of
			# the picture (21.11., bridge head: the top of the waterfall wall 0.6 m under the camera's line of sight)
			zu = g + 0.35 + mitte * sin(f * PI) > q.y
			if not zu:
				for k in ks:
					if q.distance_to(k[0]) < float(k[1]) + KUGEL_R:
						zu = true
						break
		if not zu and s >= 0.25:
			var q2 := Vector2(q.x, q.z)
			for j in range(obs.size()):
				var o: Dictionary = obs[j]
				if q.y - g > float(o.get("ht", 1.2 if o["po"] else 3.0)) + 0.1:
					continue                               # the arm goes above it
				if float(main._ob_closest(o, q2)[1]) < float(rr[j]):
					zu = true
					break
		var sq := Vector2.ZERO
		if mit_decke:
			sq = kit.par.sq_von(q)
		# (never lower than the head itself: on the ladder it goes through the ceiling, on a bunk of the attic it is just under the
		# roof - there the arm was cut to nothing, 72 of 110 pictures nearer than 1.4 m)
		if not zu and mit_decke and q.y > maxf(_decke(sq, g) - 0.2, tp.y + 0.05):
			zu = true
		if zu:
			break
		if weich < 0.0 and mit_raum:
			if absf(sq.x - float(_raum["s"])) > float(_raum["ls"]) - 0.5 or absf(sq.y - float(_raum["q"])) > float(_raum["lq"]) - 0.5:
				weich = frei
		frei = s
	return Vector2(frei, frei if weich < 0.0 else minf(frei, weich))


func _raum_schub(tp: Vector3, dir: Vector3, L: float) -> float:
	"""in a room: how far the arm leans to the side (rad), so that its end slides along the walls instead of ending at them -
	the longest arm a small room allows (continuous: the point is only clamped into the room)"""
	if _raum.is_empty() or kit.par == null:
		return 0.0
	var s0 := float(_raum["s"])
	var q0 := float(_raum["q"])
	var ls := float(_raum["ls"]) - 0.6
	var lq := float(_raum["lq"]) - 0.6
	var sq: Vector2 = kit.par.sq_von(tp + dir * L)
	var w: Vector3 = kit.par.welt(clampf(sq.x, s0 - ls, s0 + ls), clampf(sq.y, q0 - lq, q0 + lq))
	var v := Vector2(w.x - tp.x, w.z - tp.z)
	return clampf(wrapf(atan2(v.x, v.y) - atan2(dir.x, dir.z), -PI, PI), -0.8, 0.8) * smoothstep(0.5, 1.3, v.length())


func _steckt(at: Vector3) -> bool:
	"""is this place for the camera inside something (not only near it)?"""
	var g: float = main.ground_y(at.x, at.z)
	if at.y < g + 0.18:
		return true
	for k in _um_ks:
		if at.distance_to(k[0]) < float(k[1]) + 0.1:
			return true
	var a2 := Vector2(at.x, at.z)
	for o in _um_obs:
		if float(main._ob_closest(o, a2)[1]) < 0.2 and at.y - g < float(o.get("ht", 1.2 if o["po"] else 3.0)):
			return true
	return not _um_dk.is_empty() and at.y > _decke(kit.par.sq_von(at), g) - 0.06


func _richtung(y: float, p: float) -> Vector3:
	return Vector3(sin(y) * cos(p), sin(p), cos(y) * cos(p))


func _folge_xform(tp: Vector3, d0: float, dt: float, heading: float) -> Transform3D:
	dt = clampf(dt, 0.0, 0.1)
	var steuer := art == "folge"
	var speed: float = float(kit.figur.a.cur_speed) if steuer else kit.hund_tempo()
	var moving := speed > 0.3
	var zst := str(kit.figur.zustand) if steuer else ""
	# the look-ahead: from the real movement (not from the input), smoothed
	var vel := Vector3.ZERO
	if dt > 0.0 and _tp_ok:
		vel = (tp - _p_alt) / dt
		vel.y = 0.0
		if vel.length() > 8.0:
			vel = Vector3.ZERO                             # a jump of the figure (checkpoint, setzen)
	_p_alt = tp
	var vor_ziel := vel * VORLAUF if moving and zst in ["boden", "luft", ""] else Vector3.ZERO
	if _d_ok:
		vor_ziel *= clampf((_d - 0.6) / 1.5, 0.0, 1.0)      # a short arm (a room, a door): no look-ahead - the camera stood in the head
	_vor = _vor.lerp(vor_ziel.limit_length(1.4), clampf(dt * (2.0 if vor_ziel.length() >= _vor.length() else 4.0), 0.0, 1.0))
	if not _tp_ok or _tp.distance_to(tp) > 6.0:
		_tp = tp
		_tp_v = Vector3.ZERO
		_tp_ok = true
		_d_ok = false
	var r := feder3(_tp, _tp_v, tp + _vor, 9.0 if zst in ["klettern", "leiter", "haengen"] else 6.5, dt)
	_tp = r[0]
	_tp_v = r[1]
	# auto-rotate behind the figure
	var frei_seit: float = kit.uhr - drag_t
	var hand := frei_seit >= 0.0 and frei_seit < HAND_RUHE     # the hand turns the camera: nothing works against it
	if moving and frei_seit > AUTO_NACH:
		var diff := wrapf(heading - yaw, -PI, PI)
		var gegen := absf(diff) > 2.4                     # walking towards the camera: leave it (no half turn)
		if not gegen:
			var kraft := clampf((frei_seit - AUTO_NACH) / 1.0, 0.0, 1.0) * clampf(speed / 1.5, 0.4, 1.4)
			var ry := feder1(0.0, _yaw_v, diff, 2.2 * kraft + 0.01, dt)
			_yaw_v = ry[1]
			yaw = wrapf(yaw + float(ry[0]), -PI, PI)
	else:
		_yaw_v = lerpf(_yaw_v, 0.0, clampf(dt * 6.0, 0.0, 1.0))
	# height (pitch) per state
	var pit := pitch
	if steuer and zst in ["seil", "haengen", "leiter", "klettern"]:
		pit = maxf(pitch, 0.62)                             # over a gap / at a wall: from higher up (never from inside the rock)
	elif steuer and zst == "balance":
		pit = maxf(pitch, 0.45)
	# under a ceiling (over the figure, or over the camera where it stands now): the arm flatter, so that it fits under it
	var wie := _wie_folge()
	_raum = _raum_der_figur() if wie else {}
	_umgebung(_tp, d0 + 1.8)
	var decke := _decke_ueber(_tp)
	if _d_ok and not _um_dk.is_empty():
		decke = minf(decke, _decke_ueber(_tp + _richtung(yaw + _schub, _pit_ist) * _d))
	var pit_decke := INF
	if decke < INF:                                        # (flat enough for 3.4 m - for the length of now it never got longer than 2 m)
		pit_decke = asin(clampf((decke - 0.25 - _tp.y) / maxf(minf(d0, 3.4), 1.5), -0.3, 0.9))
		pit = minf(pit, pit_decke)
	# in a room / at a wall: when the arm behind the figure is short, turn it to where there is room (gently, and it keeps its
	# side); the hand goes first
	var spur := 0.0                                        # where the figure came from is free (through a door: the camera comes after it)
	if moving and wie:
		spur = wrapf(heading - yaw, -PI, PI)
	# in a room only the way inside it counts (out of the door in front of the figure is no place for the camera: it was squeezed
	# in the frame when the figure went out) - but not while the figure comes in and the camera follows it through the door
	var innen := not _raum.is_empty()
	var folgt := moving and absf(spur) < 0.7
	# (it leans only where the straight arm is short, and only if that makes it longer - not in the frame of a door)
	var schub := 0.0
	if innen:
		var ge := _fegen(_tp, _richtung(yaw, pit), d0)
		var gerade := ge.x if folgt else ge.y
		var sch := _raum_schub(_tp, _richtung(yaw, minf(pit, 0.5)), d0)
		var schraeg := _fegen(_tp, _richtung(yaw + sch, pit), d0).x
		schub = sch * smoothstep(0.1, 0.7, schraeg - gerade) * (1.0 - smoothstep(2.6, 3.4, gerade))
	_schub = move_toward(_schub, lerpf(_schub, schub, clampf(dt * 6.0, 0.0, 1.0)), 1.5 * dt) if _d_ok else schub
	var fn := _fegen(_tp, _richtung(yaw + _schub, pit), d0)
	var kurz := fn.y if innen and not folgt else fn.x
	var knapp := 1.6
	if innen:                                              # (walking towards the camera: turn in time, before it stands at the wall)
		knapp = 3.4 if moving and absf(spur) > 2.0 else 2.4
	if kurz < knapp and not hand:
		var best := kurz
		var best_off := 0.0
		var offs := [0.5, -0.5, 1.0, -1.0, 1.6, -1.6, 2.3, -2.3]
		if moving and wie:
			if absf(spur) > 2.0 and _schwenk != 0.0 and signf(spur) != _schwenk:
				spur += TAU * _schwenk                      # (walking towards the camera - out of the hut: half round, and always on
			if absf(spur) > 0.25:                          # the same side; it changed its mind with every picture)
				offs.push_front(spur)
			else:
				spur = 0.0
		for off in offs:
			var fw := _fegen(_tp, _richtung(yaw + _schub + off, pit), d0)
			var f2 := fw.y if innen else fw.x
			if spur != 0.0 and off == spur:
				f2 += 1.0
			elif signf(off) != signf(_schwenk) and _schwenk != 0.0:
				f2 -= 0.8                                   # (the other side must be clearly better)
			if f2 > best + 0.8:
				best = f2
				best_off = off
		if best_off != 0.0:
			_schwenk = signf(best_off)
			var stueck := minf(absf(best_off) * clampf(dt * 2.5, 0.0, 1.0), 2.6 * dt)
			if not _d_ok and innen:                         # a cut (start of a scene, checkpoint) in a room: at once where there is
				stueck = absf(best_off)                    # room (outside not: the stick is steered by this heading)
			yaw = wrapf(yaw + signf(best_off) * stueck, -PI, PI)
			fn = _fegen(_tp, _richtung(yaw + _schub, pit), d0)
	elif kurz > knapp + 0.2:
		_schwenk = 0.0
	# very close to a wall behind the figure under the open sky: from higher up instead (over the wall) - a state with a clock
	if decke == INF and not hand and fn.x < 0.45 * d0:
		if _fegen(_tp, _richtung(yaw + _schub, maxf(pit, 1.0)), d0).x > fn.x + 0.2 * d0:
			_hoch_t = 0.8
	if _hoch_t > 0.0:
		_hoch_t -= dt
		if decke == INF:
			pit = maxf(pit, 1.0)
	_pit_ist = lerpf(_pit_ist, pit, clampf(dt * (4.0 if _hoch_t > 0.0 else 3.0), 0.0, 1.0))
	if _pit_ist > pit_decke:
		_pit_ist = lerpf(_pit_ist, pit_decke, clampf(dt * 8.0, 0.0, 1.0))
	# the length of the arm
	var dir := _richtung(yaw + _schub, _pit_ist)
	var fl := fn if absf(_pit_ist - pit) < 0.005 else _fegen(_tp, dir, d0)
	var hart := maxf(fl.x, D_MIN)
	var weich := minf(hart, maxf(fl.y, RAUM_MIN))
	if _tp_v.length() > 0.3 or absf(_yaw_v) > 0.1:         # what comes into the arm in the next quarter second
		var vor := _fegen(_tp + (_tp_v * 0.25).limit_length(1.2), _richtung(yaw + _schub + _yaw_v * 0.25, _pit_ist), d0).x
		weich = minf(weich, maxf(vor, minf(hart, 1.6)))
	if hart > 1.8:                                         # the feelers: an edge beside the arm (the arm turns slowly into it)
		for fo in [FUEHLER, -FUEHLER]:
			var fu := _fegen(_tp, _richtung(yaw + _schub + fo, _pit_ist), d0).x
			if fu < hart:
				weich = minf(weich, maxf(fu, 1.8))
	_schnitt_t = maxf(0.0, _schnitt_t - dt)
	if not _d_ok:
		_schnitt_t = 1.0                                   # right after a cut with a rock behind the figure: out at once, not after a wait
		_d = weich
		_d_ok = true
		_arm_frei_t = 0.0
	if _d > hart and fl.x < d0 - 0.001:
		# something in the arm: in front of it - quickly (12 m/s) where it is only near, at once when the camera would be in it
		var d_neu := maxf(hart, _d - 12.0 * dt)
		_d = hart if d_neu > hart and _steckt(_tp + dir * d_neu) else d_neu
		_arm_frei_t = 0.0
	elif _d > weich + 0.02:
		_d = maxf(weich, lerpf(_d, weich, clampf(dt * 10.0, 0.0, 1.0)))
		_arm_frei_t = 0.0
	elif weich > _d + 0.02:
		_arm_frei_t += dt
		if _schnitt_t > 0.0:
			_d = minf(weich, _d + 8.0 * dt)
		elif _arm_frei_t > 0.35:
			_d = minf(weich, _d + minf((weich - _d) * clampf(dt * (3.5 if _d < 1.4 else 1.8), 0.0, 1.0), 3.0 * dt))
	_d = maxf(_d, D_MIN)
	dist_ist = _d
	_arm = clampf(_d / maxf(d0, 0.1), 0.0, 1.0)
	var at := _tp + dir * _d
	# (right at the head the arm does not count the ground: up on to a rock that begins there, but not in one picture)
	_heb = move_toward(_heb, maxf(0.0, main.ground_y(at.x, at.z) + 0.3 - at.y), 5.0 * dt)
	at.y += _heb
	if _d > 0.9 and main.has_method("_ob_near"):            # thin things (trunks, poles): the camera slides round them
		var a2 := Vector2(at.x, at.z)
		for o in main._ob_near(a2):
			if o.has("r") and float(o["r"]) < 0.45 and at.y - main.ground_y(at.x, at.z) < float(o.get("ht", 1.2 if o["po"] else 3.0)):
				var v: Vector2 = a2 - (o["c"] as Vector2)
				var rr: float = float(o["r"]) + 0.3
				if v.length() < rr:
					a2 = (o["c"] as Vector2) + (v.normalized() if v.length() > 0.01 else Vector2(dir.x, dir.z).normalized()) * rr
		at.x = a2.x
		at.z = a2.y
	# very near (a narrow room): a wider picture angle
	_fov_ist = lerpf(_fov_ist, 62.0 + 12.0 * clampf((2.4 - _d) / 1.4, 0.0, 1.0) if wie else 62.0, clampf(dt * 4.0, 0.0, 1.0))
	cam.near = 0.05
	var tr := Transform3D(Basis.IDENTITY, at).looking_at(_tp, Vector3.UP)
	return tr


func hinter_figur() -> void:
	"""snap the follow camera behind the figure"""
	ausblick_weg()
	if kit.figur.ok():
		yaw = float(kit.figur.a.heading)
	art = "folge"
	_blend = 0.0
	dist_ist = dist
	_tp_ok = false
	_arm = 1.0
	_d = dist
	_d_ok = false
	_hoch_t = 0.0
	_schwenk = 0.0
	_schub = 0.0
	_heb = 0.0
	_fov_ist = 62.0
	_yaw_v = 0.0
	_vor = Vector3.ZERO
	_pit_ist = pitch
	var tp := ziel_figur()
	var back := Vector3(sin(yaw), 0, cos(yaw))
	var at := tp + back * dist * cos(pitch) + Vector3(0, dist * sin(pitch), 0)
	at.y = maxf(at.y, main.ground_y(at.x, at.z) + 0.4)
	main.view_cam.global_transform = Transform3D(Basis.IDENTITY, at).looking_at(tp, Vector3.UP)


func zur_folge(blend := 0.8) -> void:
	ausblick_weg()
	_von = main.view_cam.global_transform
	_blend = blend
	_rueck = 0.0
	if kit.figur.ok():
		yaw = float(kit.figur.a.heading)
	art = "folge"


func zu_maggie(on: bool) -> void:
	ausblick_weg()
	_von = main.view_cam.global_transform
	_blend = 1.1                                           # (often half round: 0.6 s was 14° a picture)
	_rueck = 0.0
	art = "maggie" if on else "folge"
	_m_dach = false
	_m_dir = Vector3.ZERO


# ---- Ausblicke (G4) and Ankunft (E3): the follow camera turns softly to something worth seeing, and back -------------------
# It is a layer over the follow camera, which goes on underneath as always (yaw, pitch, arm are not touched): the camera swings
# round the figure until the goal lies ahead, the figure a little to the left in front. Everything stays a length of the arm
# (_fegen), so it never stands in the rock.
const AB_WINKEL := 1.95               # rad: a goal further round than this is not shown (no half turn)
const AB_RAUM := 1.8                  # m of free arm it needs
const AB_LITE := 160.0                # m: Lite shows only goals nearer than this
const AB_AUS := 0.35                  # s: back after the hand took over
var _folge_b := Basis.IDENTITY        # the camera without the Ausblick (the walking direction hangs on it)
var _ab := {}                         # the running one: {ziel, t, ein, halt, aus, ab}
var _ab_l := 0.0                      # its free arm now
var _ab_gesehen := {}                 # ids shown in this run of the chapter
var _ab_pruef := 0.0


func ausblick_an() -> bool:
	return not _ab.is_empty()


func ausblick_weg() -> void:
	_ab = {}


func lauf_basis() -> Basis:
	"""kit_abenteuer.eingabe: what «forward» means - during an Ausblick the follow camera under it, so nobody changes direction"""
	return _folge_b if not _ab.is_empty() else (main.view_cam as Camera3D).global_transform.basis


func _ab_frei(ziel: Vector3, nah: float) -> bool:
	"""is the goal to be seen from where the camera would stand? (only up to nah m before it: the goal itself hides nothing)"""
	var a := _ab_ort(ziel, 1.0, minf(dist, 3.6))
	var fr := _fegen(_tp, a[0], a[1]).x
	if fr < AB_RAUM:
		return false
	var at: Vector3 = _tp + (a[0] as Vector3) * fr
	var L := at.distance_to(ziel)
	var bis := at.lerp(ziel, clampf(1.0 - nah / maxf(L, 0.1), 0.0, 1.0))
	if _blocker(at, bis, clampi(int(L / 1.5), 16, 400)) > 0.0:
		return false
	return main.line_blocker(at, bis).is_empty() and main.line_blocker(bis, at).is_empty() if main.has_method("line_blocker") else true


func _ab_ort(ziel: Vector3, k: float, laenge: float) -> Array:
	"""[direction, length] from the head to the camera, k = 0 (the follow camera) … 1 (the goal ahead)"""
	var z := ziel - _tp
	var flach := maxf(Vector2(z.x, z.z).length(), 0.1)
	var y := lerp_angle(yaw + _schub, atan2(-z.x, -z.z), k)
	var p := lerpf(_pit_ist, clampf(0.16 - atan2(z.y, flach) * 0.6, 0.0, 0.7), k)
	var rechts := Vector3(cos(y), 0, -sin(y))
	var v := _richtung(y, p) * lerpf(_d, laenge, k) + rechts * (0.9 * k)
	return [v.normalized(), v.length()]


func ausblick(ziel: Vector3, halt := 2.0, nah := 3.0, winkel := AB_WINKEL, gesamt := 0.0) -> bool:
	"""start one; false = not now (another camera, no room, too far round, hidden). gesamt > 0: that long altogether (s)"""
	if art != "folge" or film_an or _blend > 0.0 or not _ab.is_empty() or not _tp_ok or not _raum.is_empty() or _decke_ueber(_tp) < INF:
		return false
	if main.has_method("motion_reduced") and main.motion_reduced():
		return false
	if Quality.lite() and _tp.distance_to(ziel) > AB_LITE:
		return false
	var z := ziel - _tp
	var w := absf(wrapf(atan2(-z.x, -z.z) - yaw, -PI, PI))
	if w > winkel or kit.uhr - drag_t < HAND_RUHE or not _ab_frei(ziel, nah):
		return false
	var hin := 0.8 + 0.65 * (-_folge_b.z).angle_to(z)      # (the further round, the slower)
	if gesamt > 0.0:
		halt = maxf(0.5, gesamt - 2.0 * hin)
	_ab = {"ziel": ziel, "t": 0.0, "ein": hin, "halt": halt, "aus": hin, "ab": -1.0, "k": 0.0}
	_ab_l = _d
	return true


func ausblick_abbrechen() -> void:
	"""the hand takes over: at once on the way back"""
	if not _ab.is_empty() and float(_ab["ab"]) < 0.0:
		_ab["ab"] = float(_ab["k"])
		_ab["t"] = 0.0


func _ausblick_tick(want: Transform3D, dt: float, ein: Dictionary) -> Transform3D:
	if art != "folge":
		_ab = {}
		return want
	if _ab.is_empty():
		_ausblick_suchen(dt)
		if _ab.is_empty():
			return want
	if ein.get("look", Vector2.ZERO) != Vector2.ZERO or float(ein.get("zoom", 0.0)) != 0.0 or bool(ein.get("sprung", false)) \
			or bool(ein.get("aktion", false)) or str(kit.figur.zustand) != "boden" or not _raum.is_empty():
		ausblick_abbrechen()
	_ab["t"] = float(_ab["t"]) + dt
	var t := float(_ab["t"])
	var k := 0.0
	if float(_ab["ab"]) >= 0.0:
		k = float(_ab["ab"]) * (1.0 - smoothstep(0.0, AB_AUS, t))
	else:
		var t2 := t - float(_ab["ein"]) - float(_ab["halt"])
		k = smoothstep(0.0, float(_ab["ein"]), t) * (1.0 - smoothstep(0.0, float(_ab["aus"]), t2))
	_ab["k"] = k
	if k <= 0.0 and t > 0.1:
		_ab = {}
		return want
	var a := _ab_ort(_ab["ziel"], k, minf(dist, 3.6))
	var fr := maxf(_fegen(_tp, a[0], a[1]).x, D_MIN)
	_ab_l = fr if fr < _ab_l else minf(fr, _ab_l + 4.0 * dt)   # (in at once, out softly - like the arm itself)
	var at: Vector3 = _tp + (a[0] as Vector3) * _ab_l
	at.y = maxf(at.y, main.ground_y(at.x, at.z) + 0.3)
	var b1 := Basis.looking_at((_ab["ziel"] as Vector3) - at, Vector3.UP)
	var tr := Transform3D(want.basis.slerp(b1, k), at)
	tr.origin = want.origin.lerp(at, smoothstep(0.0, 0.15, k)) if want.origin.distance_to(at) < 1.0 else at   # (k = 0: exactly the follow camera)
	return tr


func ab_ziel(e: Dictionary) -> Vector3:
	"""the point an entry of kit_ausblicke.gd looks at: a thing - or 80 m away in the direction of something far"""
	if not e.has("richtung_tal"):
		return _blick(e)
	var w: Vector3 = kit.par.W(kit.par.G(float(e["richtung_tal"][0]), float(e["richtung_tal"][1]), 0.0)) - _tp
	w.y = 0.0
	return _tp + w.normalized() * 80.0 + Vector3(0, 80.0 * tan(deg_to_rad(float(e["hoch"]))), 0)


func _ausblick_suchen(dt: float) -> void:
	"""is the figure at one of the places of the chapter (kit_ausblicke.gd)? 5 times a second"""
	_ab_pruef -= dt
	if _ab_pruef > 0.0 or kit.get("kapitel") == null:
		return
	_ab_pruef = 0.2
	var L: Array = Ausblicke.LISTE.get(int(kit.kapitel), [])
	if L.is_empty() or str(kit.phase) != "spiel" or str(kit.figur.zustand) != "boden" or int(kit.szene_i) < 0 \
			or bool(kit.karte_an) or str(kit.ansicht) != "folge" or str(kit.halt.haltung) != "stehen":
		return
	var sz := str(kit.daten.SZENEN[kit.szene_i]["id"])
	var fp: Vector3 = kit.figur.pos()
	for e in L:
		if _ab_gesehen.has(e["id"]) or not sz in e["szenen"] or (Quality.lite() and e.has("richtung_tal")):
			continue
		var o := _p(e)
		if Vector2(o.x - fp.x, o.z - fp.z).length() > float(e["r"]):
			continue
		if ausblick(ab_ziel(e), float(e.get("d", 2.0)), float(e.get("nah", 60.0 if e.has("richtung_tal") else 3.0))):
			_ab_gesehen[e["id"]] = true
		return


# ---- shots ----------------------------------------------------------------------------------------------------------------
func shot(sh: Dictionary, schnitt := true) -> void:
	"""a shot of a film (or for photos): establish | schulter | reveal | nah | fix"""
	ausblick_weg()
	_von = main.view_cam.global_transform
	_shot = sh
	_shot_t = 0.0
	art = "shot"
	_blend = 0.0 if schnitt else float(sh.get("blende", 0.8))
	_rueck = 0.0


func _p(sh: Dictionary, key_s := "s", key_q := "q", key_h := "h") -> Vector3:
	if sh.has("h_see"):                                    # Kapitel 3: over the lake (the ground under it is the lake bed)
		return kit.par.welt_abs(float(sh.get(key_s, 0.0)), float(sh.get(key_q, 0.0)), kit.par.see_y() + float(sh["h_see"]))
	if sh.has("tal"):
		return kit.par.W(kit.par.G(float(sh["tal"][0]), float(sh["tal"][1]), float(sh.get(key_h, 0.0))))
	if bool(sh.get("grat", false)) and kit.par.schlucht != null and kit.par.schlucht.has_method("grat_hoehe"):
		var gs := float(sh.get(key_s, 0.0))                 # Kapitel 5: heights over the crest of the ridge (the flanks fall away)
		return kit.par.welt_abs(gs, float(sh.get(key_q, 0.0)), kit.par.schlucht.grat_hoehe(gs) + float(sh.get(key_h, 0.0)))
	return kit.par.welt(float(sh.get(key_s, 0.0)), float(sh.get(key_q, 0.0)), float(sh.get(key_h, 0.0)))


func _blick(sh: Dictionary) -> Vector3:
	var bs = sh.get("blick_see", null)
	if bs is Array:
		return kit.par.welt_abs(float(bs[0]), float(bs[1]), kit.par.see_y() + float(bs[2]))
	var bt_ = sh.get("blick_tal", null)
	if bt_ is Array:
		return kit.par.W(kit.par.G(float(bt_[0]), float(bt_[1]), float(bt_[2])))
	var b = sh.get("blick", null)
	if b is Array and bool(sh.get("grat", false)) and kit.par.schlucht != null and kit.par.schlucht.has_method("grat_hoehe"):
		return kit.par.welt_abs(float(b[0]), float(b[1]), kit.par.schlucht.grat_hoehe(float(b[0])) + float(b[2]))
	if b is Array:
		return kit.par.welt(float(b[0]), float(b[1]), float(b[2]))
	return ziel_figur()


func _shot_xform(dt: float) -> Transform3D:
	_shot_t += dt
	var sh := _shot
	var d := maxf(0.1, float(sh.get("d", 3.0)))
	var u := smoothstep(0.0, 1.0, clampf(_shot_t / d, 0.0, 1.0))
	var at: Vector3
	var lk: Vector3
	match str(sh.get("art", "fix")):
		"establish":                                       # wide and high, drifting slowly sideways and down
			var p0 := _p(sh)
			var b0 := _blick(sh)
			var side := (b0 - p0).cross(Vector3.UP).normalized()
			at = p0 + side * (u * 3.0) - Vector3(0, u * 1.5, 0)
			lk = b0
		"schulter":                                         # over the right shoulder, looking ahead
			var fp: Vector3 = kit.figur.pos()
			var fw: Vector3 = kit.figur.vorne()
			var rt := fw.cross(Vector3.UP).normalized()
			at = fp + rt * 0.55 + Vector3(0, 1.7, 0) - fw * (1.6 - 0.3 * u)
			lk = sh.get("_blick_w", null) if sh.get("_blick_w", null) is Vector3 else (_blick(sh) if sh.has("blick") else fp + fw * 8.0 + Vector3(0, 1.2, 0))
		"reveal":                                           # low and close, then up and wide onto the goal
			var p0 := _p(sh)
			var b0 := _blick(sh)
			var to := (b0 - p0)
			to.y = 0.0
			at = p0.lerp(p0 - to.normalized() * 2.5 + Vector3(0, 3.2, 0), u)
			lk = (p0 + to.normalized() * 2.0 + Vector3(0, 0.2, 0)).lerp(b0, smoothstep(0.0, 0.8, u))
		"fahrt":                                            # from one point to another (hospiz_filme.gd)
			var n: Array = sh["nach"]
			at = _p(sh).lerp(kit.par.welt(float(n[0]), float(n[1]), float(n[2])), u)
			lk = _blick(sh)
		"nah", "nah_tal":
			var c := _p(sh)
			var ang := u * 0.7
			var rr := float(sh.get("r", 1.1))
			at = c + Vector3(sin(ang) * rr, 0.45 * rr / 1.1, cos(ang) * rr)
			lk = c
		"maggie":
			return _folge_xform(kit.hund_pos() + Vector3(0, 0.5, 0), 2.4, dt, kit.hund_heading())
		_:                                                  # fix
			at = _p(sh)
			lk = _blick(sh)
	at = frei_ziehen(at, lk)
	return Transform3D(Basis.IDENTITY, at).looking_at(lk, Vector3.UP)


func _blocker(at: Vector3, lk: Vector3, n: int) -> float:
	var last := -1.0
	var L := at.distance_to(lk)
	var ks := _kugeln_nah(at, lk)
	for i in range(1, n):
		var f := float(i) / float(n)
		if (1.0 - f) * L < 0.45:
			continue                                       # right at the subject (a thing lying on the ground) does not count
		var q := at.lerp(lk, f)
		if main.ground_y(q.x, q.z) + 0.2 > q.y:
			last = f
			continue
		for k in ks:                                       # the rock details (boulders, chunks, slabs) hide too
			if q.distance_to(k[0]) < float(k[1]):
				last = f
				break
	return last


func frei_ziehen(at: Vector3, lk: Vector3) -> Vector3:
	"""no rock between the camera and what it looks at: pull the camera in front of the last blocker (and above ground)"""
	at.y = maxf(at.y, main.ground_y(at.x, at.z) + 0.35)
	var n := 8 if Quality.lite() else 16
	var last := _blocker(at, lk, n)
	var up := 0.0
	while last > 0.0 and up < 4.0:                         # first: a little higher (keeps the framing)
		up += 1.0
		last = _blocker(at + Vector3(0, up, 0), lk, n)
	if last <= 0.0:
		return wand_frei(at + Vector3(0, up, 0), lk)
	last = _blocker(at, lk, n)
	if last > 0.0:
		at = at.lerp(lk, minf(last + 1.5 / maxf(at.distance_to(lk), 0.5), 0.9))
		at.y = maxf(at.y, main.ground_y(at.x, at.z) + 0.35)
	return wand_frei(at, lk)


func wand_frei(at: Vector3, lk: Vector3) -> Vector3:
	"""walls and boards (obstacles of main) between a film camera and its subject: the camera moves in front of them"""
	if not main.has_method("line_blocker") or not main.has_method("_seg_hits"):
		return at
	for _i in range(3):
		var o: Dictionary = main.line_blocker(at, lk)
		if o.is_empty():
			o = main.line_blocker(lk, at)
		if o.is_empty() or int(o.get("id", -1)) < 0:
			return at
		var t: float = main._seg_hits(o, Vector2(at.x, at.z), Vector2(lk.x, lk.z))
		if t < 0.0:
			t = 1.0 - main._seg_hits(o, Vector2(lk.x, lk.z), Vector2(at.x, at.z))
		if t < 0.0 or t > 1.0:
			return at
		var L := maxf(at.distance_to(lk), 0.5)
		at = at.lerp(lk, minf(t + 0.4 / L, 0.85))
		at.y = maxf(at.y, main.ground_y(at.x, at.z) + 0.35)
	return at


# ---- slow motion, shake ---------------------------------------------------------------------------------------------------
func zeitlupe(f: float, secs: float) -> void:
	_zl_f = clampf(f, 0.1, 1.0)
	_zl_bis = secs
	Engine.time_scale = _zl_f


func _zeitlupe_tick(real_dt: float) -> void:
	if _zl_bis < 0.0:
		return
	_zl_bis -= real_dt
	if _zl_bis <= 0.0:
		_zl_bis = -1.0
		Engine.time_scale = 1.0


func zeitlupe_aus() -> void:
	if _zl_bis >= 0.0 or Engine.time_scale != 1.0:
		_zl_bis = -1.0
		Engine.time_scale = 1.0


var _sch := 0.0


func schuetteln(st: float) -> void:
	_sch = maxf(_sch, st)


func _schuetteln_tick(dt: float) -> void:
	if _sch <= 0.0:
		return
	if main.has_method("motion_reduced") and main.motion_reduced():
		_sch = 0.0
		return
	_sch = maxf(0.0, _sch - dt * 0.8)
	var k := _sch * 0.06
	cam.global_transform.origin += Vector3(randf_range(-k, k), randf_range(-k, k), randf_range(-k, k))


# =======================================================================================================================
# the film timeline
# =======================================================================================================================
func spiele(liste: Array, fertig: Callable) -> void:
	film = liste.duplicate(true)
	film.sort_custom(func(x, y): return float(x.get("t", 0.0)) < float(y.get("t", 0.0)))
	film_t = 0.0
	film_i = 0
	film_fertig = fertig
	film_an = true
	_zuege.clear()
	balken_ziel = 1.0


func film_dauer() -> float:
	var d := 0.0
	for e in film:
		d = maxf(d, float(e.get("t", 0.0)) + float(e.get("d", e.get("s", 0.0) if str(e.get("k", "")) in ["zeitlupe", "blende"] else 0.0)))
	return d + 1.2


func _film_tick(dt: float) -> void:
	film_t += dt
	while film_i < film.size() and float(film[film_i].get("t", 0.0)) <= film_t:
		var e: Dictionary = film[film_i]
		if str(e.get("k", "")) == "sag" and kit.stimme_rest() > 0.0:   # 23.12.2026: nobody is cut off - the film waits for the voice
			film_t = float(e["t"])
			break
		film_i += 1
		_eintrag(e, false)
		if not film_an:
			return
	var offen := false
	for z in _zuege:
		if not bool(z[2]):
			offen = true
	if film_i >= film.size() and film_t >= film_dauer() and not offen and kit.stimme_rest() <= 0.0:
		_film_ende()


var film_eintrag_jetzt := {}


func _eintrag(e: Dictionary, sprung: bool) -> void:
	film_eintrag_jetzt = e
	match str(e.get("k", "")):
		"shot":
			if not sprung:
				shot(e, not e.has("blende"))
		"sag":
			if not sprung:
				kit.sag(kit.tx(str(e["text"])), str(e.get("wer", "erzaehler")), float(e.get("d", 0.0)), "film")
		"zug":
			var w: Vector3 = kit.par.welt(float(e["s"]), float(e["q"]))
			_zuege.append([str(e.get("wer", "figur")), w, sprung])
			kit.zug(str(e.get("wer", "figur")), w, sprung)
		"ton":
			if not sprung:
				kit.ton(str(e["name"]))
		"musik":
			kit.musik(str(e["z"]))
		"zeitlupe":
			if not sprung:
				zeitlupe(float(e.get("f", 0.35)), float(e.get("s", 1.0)))
		"balken":
			balken_ziel = 1.0 if bool(e.get("an", true)) else 0.0
		"wetter":
			main.weather = str(e["w"])
		"blende":
			if not sprung:
				kit.hud.blende(float(e.get("s", 1.0)))
		"farbe":
			kit.hud.farbe(str(e.get("art", "")))
		"figur_setzen":
			kit.figur_setzen(float(e["s"]), float(e["q"]))
		"figur_haengen":
			kit.film_haengen(float(e["s"]), float(e["q"]))
		"spiel_haengen":
			kit.spiel_haengen()
		"tor_auf":
			kit.par.tor_auf(str(e["ding"]))
		"abzeichen_merken":
			kit.merke(str(e["id"]))
		_:
			kit.film_eintrag(e, sprung)


func zug_fertig(wer: String) -> void:
	for z in _zuege:
		if str(z[0]) == wer:
			z[2] = true


func ueberspringen() -> void:
	"""skip: everything left of the film at once (end positions, weather, music), then go on"""
	if not film_an:
		return
	zeitlupe_aus()
	for i in range(film_i, film.size()):
		_eintrag(film[i], true)
	film_i = film.size()
	for z in _zuege:
		if not bool(z[2]):
			kit.zug(str(z[0]), z[1], true)
			z[2] = true
	kit.hud.blende_aus()
	_film_ende()


func _film_ende() -> void:
	if not film_an:
		return
	film_an = false
	balken_ziel = 0.0
	zeitlupe_aus()
	kit.sag("", "")
	zur_folge(0.7)
	if film_fertig.is_valid():
		var cb := film_fertig
		film_fertig = Callable()
		cb.call()


# ---- the automatic check of the film shots (Koordinator 21.11.: subject >= 15 % of the picture height, nothing in front) ----
const PRUEF_ANTEIL := 0.15


func pruef_shot(sh: Dictionary, aspect := 16.0 / 9.0) -> Dictionary:
	"""where this shot puts the camera (half way through) and how it sees its subject: «ziel» [s, q, h] / «ziel_tal» [x, z, h]
	(default: the point it looks at), «groesse» = height of the subject (m, default 1.7 = a person). Returns {anteil, im_bild,
	frei, ok} - follow shots (schulter / maggie) move with the figure and are not checked."""
	var art_ := str(sh.get("art", "fix"))
	if art_ in ["schulter", "maggie"]:
		return {"ok": true, "folge": true}
	var alt := _shot
	var alt_t := _shot_t
	_shot = sh
	_shot_t = float(sh.get("d", 3.0)) * 0.5
	var tr := _shot_xform(0.0)
	_shot = alt
	_shot_t = alt_t
	var ziel: Vector3
	if sh.get("ziel_see", null) is Array:
		var zs: Array = sh["ziel_see"]
		ziel = kit.par.welt_abs(float(zs[0]), float(zs[1]), kit.par.see_y() + float(zs[2]))
	elif sh.get("ziel_tal", null) is Array:
		var zt: Array = sh["ziel_tal"]
		ziel = kit.par.W(kit.par.G(float(zt[0]), float(zt[1]), float(zt[2])))
	elif sh.get("ziel", null) is Array:
		var z: Array = sh["ziel"]
		ziel = kit.par.welt(float(z[0]), float(z[1]), float(z[2]))
		if bool(sh.get("grat", false)) and kit.par.schlucht != null and kit.par.schlucht.has_method("grat_hoehe"):
			ziel = kit.par.welt_abs(float(z[0]), float(z[1]), kit.par.schlucht.grat_hoehe(float(z[0])) + float(z[2]))
	else:
		ziel = _blick(sh)
	var gr := float(sh.get("groesse", 1.7))
	var mitte := ziel + Vector3(0, gr * 0.5, 0) if sh.has("ziel") or sh.has("ziel_tal") or sh.has("ziel_see") else ziel
	var v := mitte - tr.origin
	var fw := -tr.basis.z
	var zt2 := v.dot(fw)
	var th := tan(deg_to_rad(float(sh.get("fov", 62.0)) * 0.5))
	var anteil := gr / maxf(0.01, 2.0 * zt2 * th) if zt2 > 0.1 else 0.0
	var x := v.dot(tr.basis.x) / maxf(0.01, zt2 * th * aspect)
	var y := v.dot(tr.basis.y) / maxf(0.01, zt2 * th)
	var im_bild := zt2 > 0.1 and absf(x) < 0.9 and absf(y) < 0.9
	var frei: bool = _blocker(tr.origin, mitte, 24) <= 0.0 and main.line_blocker(tr.origin, mitte).is_empty() and main.line_blocker(mitte, tr.origin).is_empty()
	return {"anteil": snappedf(anteil, 0.01), "im_bild": im_bild, "frei": frei, "ok": im_bild and frei and anteil >= PRUEF_ANTEIL,
		"kamera": tr.origin, "abstand": snappedf(zt2, 0.1)}


func info() -> Dictionary:
	return {"art": art, "yaw": snappedf(yaw, 0.01), "pitch": snappedf(pitch, 0.01), "dist": snappedf(dist_ist, 0.01),
		"balken": snappedf(balken, 0.01), "film": film_an, "film_t": snappedf(film_t, 0.01), "film_i": film_i, "ausblick": ausblick_an(),
		"time_scale": Engine.time_scale, "shot": str(_shot.get("art", "")) if art == "shot" else ""}
