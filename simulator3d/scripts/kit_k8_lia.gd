extends Node
## Kapitel 8: Lia als Begleiterin auf dem ganzen Weg (Grundlage kit_k7_lia.gd: sie geht der SPUR der Figur nach, was die Figur
## geschafft hat, schafft auch sie – darum nie im Fels). Neu gegenüber Kapitel 7 (dort als Schwächen notiert):
##   * sie kommt der Kamera nicht mehr zu nahe: im engen Tal bleibt sie HINTER der Kamera (deren Abstand + Reserve), und steht die
##     Figur, sucht sie sich einen Platz neben / vor ihr, nie vor dem Bild und nie zwischen Kamera und Figur (_platz_suchen)
##   * wer jemanden heraufzieht, beugt sich wirklich hinunter und bleibt unten (gebueckt(): «aufheben» war nur einen Augenblick tief)
##   * weg_welt(): sie geht über Punkte in der Luft (Baumstamm, Felsbrücke), balancierend, wenn es schmal ist
## Filmschlüssel {"k": "lia8", "ort": "<Anker>", "blick": "<Anker>", "weg": true} setzt sie an einen Anker (weg = sie ist nicht da).
## modus: folgen | wartet (steht, wo sie ist) | skript (ein Rätsel / eine Szene bewegt sie)

const G = preload("res://scripts/kit_k8_gelaende.gd")
const Figur = preload("res://scripts/kit_figur.gd")
const LIA := {"jacke": [0.86, 0.35, 0.3], "look": {"kopf": "zopf", "pack": true, "hose": [0.18, 0.2, 0.24], "umbrella": false, "lamp": ""}}   # like Kapitel 4–6
const PUNKT := 0.5                     # m between two points of the track
const RUF_WEIT := 16.0                 # m behind: she catches up out of the picture
const SEITE := 1.9                     # m beside the track where the valley is wide
const KAM_FREI := 2.3                  # m: nearer to the camera she never stays
const KAM_WEIT := 1.7                  # m behind the camera in the narrow passages

static var PLATTEN: Array = (G as Script).get_script_constant_map().get("PLATTEN", [])
var regeln
var kit
var par
var main
var a = null                           # her actor
var da := false
var modus := "folgen"
var spur: Array = []                   # [Vector2 valley, sprung] from her to the figure
var kern := Vector2.ZERO               # her place on the track (without the step aside)
var off := Vector2.ZERO
var geht := false
var lief_t := 0.0                      # s without getting on (tests, the way out)
var versetzt := 0
var _alt := Vector2.ZERO
var _alt_ok := false
var _luft := false
var _seite := 1.0
var _sprung := {}                      # an arc: {a, b (world), t, d, hoch, art}
var _kl = null                         # kit_figur.gd as a helper: she pulls herself up an edge
var _kl_fertig := Callable()
var _kurz_t := 0.0
var _nische := false
var _nische_t := 0.0
var _aus_t := 0.0
var _kern_alt := Vector2.ZERO
var _ausweg := Vector2.INF
var _platz := Vector2.INF              # a place to stand beside the figure, out of the picture's middle
var _platz_t := 0.0
var _steht_t := 0.0                    # s the figure stands still
var _linie: Array = []                 # weg_welt: world points
var _linie_v := 2.0
var _linie_art := ""
var _linie_cb := Callable()


func _init(k) -> void:
	regeln = k
	kit = k.kit
	par = k.par
	main = k.main
	name = "lia"
	process_priority = 96                                   # after kit_spaet.gd: her climbing, hands on their points


func ok() -> bool:
	a = kit.personen.get("lia", null)
	return a != null and is_instance_valid(a)


func pos() -> Vector2:
	return par.tal_von((a as Node3D).global_position)


func hoch() -> float:
	return (a as Node3D).global_position.y


func holen(p: Vector2, blick := Vector2.INF) -> void:
	"""she is there: at the valley point p"""
	da = true
	if not ok():
		var d: Dictionary = kit.daten.get_script_constant_map().get("LIA", LIA).duplicate(true)
		d["s"] = p.x
		d["q"] = p.y
		var b := blick if blick != Vector2.INF else p + Vector2(1, 0)
		d["blick"] = [b.x, b.y]
		kit._person("lia", d)
		if not ok():
			return
	setzen(p)
	if blick != Vector2.INF:
		schauen(blick)


func weg_() -> void:
	da = false
	if ok():
		a.queue_free()
	kit.personen.erase("lia")
	a = null


func setzen(p: Vector2) -> void:
	"""at once at p (valley), the track starts again"""
	if not ok():
		return
	kit._person_ziel.erase("lia")
	_abbrechen()
	versetzt += 1
	kern = p
	off = Vector2.ZERO
	spur.clear()
	_stelle(p)
	a.cur_speed = 0.0
	geht = false
	lief_t = 0.0


func _abbrechen() -> void:
	_sprung = {}
	_ausweg = Vector2.INF
	_platz = Vector2.INF
	_linie = []
	_linie_cb = Callable()
	_kl_fertig = Callable()
	if _kl != null:
		_kl_ende()


func _stelle(p: Vector2, y = null) -> void:
	var w: Vector3 = par.W(Vector3(p.x, 0, p.y))
	(a as Node3D).global_position = Vector3(w.x, float(main.ground_y(w.x, w.z)) if y == null else float(y), w.z)


func schauen(p: Vector2, dt := 0.0) -> void:
	var d := p - pos()
	if d.length() < 0.05:
		return
	if dt <= 0.0:
		par.face(a, Vector3(d.x, 0, d.y))
	else:
		par.turn_to(a, Vector3(d.x, 0, d.y), dt, 4.0)


static func frei(p: Vector2, rand := 0.7) -> bool:
	"""good ground to walk and stand on: away from the rock and out of the stream"""
	if G.abstand(p.x, p.y) <= rand:
		return false
	if G.bach_bei(p).x > G.BACH_W + 0.45:
		return true
	for pl in PLATTEN:                                      # (a slab lies over the stream there)
		if p.distance_to(Vector2(pl[0], pl[1])) < float(pl[2]) - 0.3:
			return true
	return false


func eben(p: Vector2, q: Vector2, rand := 0.55, nass := false) -> bool:
	"""(nass: wading through the stream is allowed) can she walk straight from p to q: free ground, no step higher than 0.45 m"""
	var n := maxi(1, int(ceil(p.distance_to(q) / 0.4)))
	var h: float = regeln.hoehe(p)
	for i in range(1, n + 1):
		var r := p.lerp(q, float(i) / n)
		var h2: float = regeln.hoehe(r)
		if (G.abstand(r.x, r.y) <= rand if nass else not frei(r, rand)) or absf(h2 - h) > 0.45:
			return false
		h = h2
	return true


func gehen(ziel: Vector2, spd: float, dt: float) -> bool:
	"""scripts: she walks straight to a valley point; true = there"""
	var p := pos()
	var d := ziel - p
	if d.length() < 0.06:
		a.cur_speed = move_toward(float(a.cur_speed), 0.0, dt * 6.0)
		kern = p
		off = Vector2.ZERO
		return true
	par.turn_to(a, Vector3(d.x, 0, d.y), dt, 8.0)
	a.cur_speed = move_toward(float(a.cur_speed), spd, dt * 8.0)
	_stelle(p + d.limit_length(maxf(float(a.cur_speed), 0.4) * dt))
	kern = pos()
	off = Vector2.ZERO
	return false


# =======================================================================================================================
# every frame of the game (kit_regeln.tick)
# =======================================================================================================================
func tick(dt: float) -> void:
	if not da:
		return
	if not ok():                                            # (a jump to another scene took her away)
		holen(_hinter(3.0), par.tal_von(kit.figur.pos()))
		return
	_spur_tick(dt)
	if kit.phase != "spiel" or modus != "folgen":
		if modus == "wartet":
			par.stop(a, dt)
		return
	if beschaeftigt():
		return                                              # (on her way over a gap / up an edge: spaet)
	_nachholen_tick(dt)
	_folgen(dt)


func _hinter(m: float) -> Vector2:
	"""a free place m metres behind the figure: along the way of the valley"""
	var p: Vector2 = par.tal_von(kit.figur.pos())
	var i: int = regeln.pfad_i(p)
	var best := p
	var l := 0.0
	while i > 0 and l < m + 8.0 and (l < m or best == p):
		l += G.pfad[i].distance_to(G.pfad[i - 1])
		i -= 1
		if absf(regeln.hoehe(G.pfad[i]) - regeln.hoehe(p)) < 1.0 and frei(G.pfad[i], 0.4):
			best = G.pfad[i]
	if best.distance_to(p) > m + 6.0 or best == p:          # (off the way: right beside the figure)
		var h: Vector3 = kit.figur.vorne()
		var hinten := Vector2(-h.x, -h.z).normalized()
		for r in [1.8, 1.3, 0.9]:
			for w in [0.6, -0.6, 0.0, 1.2, -1.2, 1.9, -1.9, PI]:
				var q: Vector2 = p + hinten.rotated(float(w)) * float(r)
				if frei(q, 0.4) and absf(regeln.hoehe(q) - regeln.hoehe(p)) < 0.6:
					return q
		return p
	return best


func _spur_tick(dt: float) -> void:
	var f = kit.figur
	var p: Vector2 = par.tal_von(f.pos())
	var weit := p.distance_to(_alt) if _alt_ok else 0.0
	_alt = p
	_alt_ok = true
	if weit > 5.0:                                          # the figure was set somewhere (checkpoint, a jump of the story)
		_luft = false
		if modus == "folgen":
			setzen(_hinter(2.6))
		return
	_nische_t -= dt
	if _nische_t <= 0.0:
		_nische_t = 0.25
		var war := _nische
		_nische = regeln.in_nische(p)
		if _nische and not war:                             # she waits at the trail: the last bit of the track does not count
			while not spur.is_empty() and regeln.weg_d(spur[-1][0]) > 3.0:
				spur.pop_back()
			var wp := _warteplatz()
			if wp != Vector2.INF:                              # (she is already past the mouth: back to the trail)
				spur = [[wp, false]]
	if f.zustand != "boden":
		if not f.zustand in ["film", "steuern"]:
			_luft = true
		return
	if _nische:
		return
	var letzter: Vector2 = spur[-1][0] if not spur.is_empty() else kern
	if _luft or letzter.distance_to(p) > PUNKT:
		spur.append([p, _luft])
		_luft = false
		if spur.size() > 600:
			spur = spur.slice(200)


func _warteplatz() -> Vector2:
	"""where she waits while the figure is in a side place: on the trail, dry, near"""
	if spur.is_empty() and regeln.weg_d(kern) < 3.0 and frei(kern, 0.6):
		return Vector2.INF
	var i: int = regeln.naechst_auf(G.pfad, spur[-1][0] if not spur.is_empty() else kern)
	for n in [0, 2, -2, 4, -4, 6, -6, 8, -8]:
		var q: Vector2 = G.pfad[clampi(i + int(n), 0, G.pfad.size() - 1)]
		if frei(q, 0.6) and eben(kern, q, 0.4, true):
			return q
	return Vector2.INF


func rest() -> float:
	"""m along the track to the figure"""
	var l := 0.0
	var q := kern
	for e in spur:
		l += q.distance_to(e[0])
		q = e[0]
	return l if _nische else l + q.distance_to(par.tal_von(kit.figur.pos()))


func _abkuerzen() -> void:
	"""the track without the loops: straight to the newest point she can walk to"""
	for i in range(spur.size() - 1, 0, -1):
		var q: Vector2 = spur[i][0]
		var d := q.distance_to(kern)
		if d > 9.0:
			continue
		if d < 0.7 and absf(regeln.hoehe(q) - regeln.hoehe(kern)) < 0.5 or eben(kern, q):
			spur = spur.slice(i)
			spur[0] = [q, false]
			return


func _folgen(dt: float) -> void:
	var fp: Vector2 = par.tal_von(kit.figur.pos())
	var p := pos()
	_kurz_t -= dt
	if _kurz_t <= 0.0:
		_kurz_t = 0.2
		_abkuerzen()
	var r := rest()
	var D := G.abstand(kern.x, kern.y)
	var breit := smoothstep(1.8, 3.2, D)
	var kd := p_kam().distance_to(fp)
	var luecke := lerpf(maxf(4.8, minf(kd, 6.0) + KAM_WEIT), 1.1, breit)   # behind each other in the narrow passage: behind the camera, else near
	_steht_t = _steht_t + dt if float(kit.figur.a.cur_speed) < 0.25 else 0.0
	if _nische:
		luecke = 1.2
	var hier := frei(kern, 0.45)
	if _ausweg != Vector2.INF:                              # out of the stream to a dry place
		var dw := _ausweg - kern
		if dw.length() < 0.08 or not _nische and r > 4.0:
			_ausweg = Vector2.INF
		else:
			a.cur_speed = 1.6
			kern += dw.limit_length(1.6 * dt)
			off = off.move_toward(Vector2.ZERO, 2.0 * dt)
			par.turn_to(a, Vector3(dw.x, 0, dw.y), dt, 7.0)
			_stelle(kern + off)
			return
	elif not hier and not geht and par.ding_bei((a as Node3D).global_position) == "":
		_ausweg = _trocken(kern)
	if not hier:
		luecke = 0.7                                        # never standing in the stream or on a stone
	if r > RUF_WEIT and _aufholen(r):
		return
	if _platz_tick(dt, fp, r):
		return
	var fmv: Vector2 = kit.figur.a.ctl_move
	var im_weg := fmv.length() > 0.2 and hier and p.distance_to(fp) < 2.8 and fmv.normalized().dot((p - fp).normalized()) > 0.5
	if im_weg:                                              # somebody comes straight at her: she stands aside
		geht = false
	elif r > luecke + 0.7:
		geht = true
	elif r < luecke:
		geht = false
	if geht and not spur.is_empty():
		var v0: float = float(kit.figur.a.cur_speed)
		var v := clampf(v0 * 0.9 + (r - luecke - 0.2) * 1.2, 0.9, maxf(4.6, v0 * 1.15 + 0.6))
		a.cur_speed = move_toward(float(a.cur_speed), v, dt * 6.0)
		var schritt: float = float(a.cur_speed) * dt
		while schritt > 0.0 and not spur.is_empty():
			var q: Vector2 = spur[0][0]
			if bool(spur[0][1]) and not eben(kern, q):
				if off.length() > 0.12:                      # first back onto the track
					break
				_ueber(q)
				spur.pop_front()
				return
			var l := kern.distance_to(q)
			if l <= schritt:
				kern = q
				schritt -= l
				spur.pop_front()
			else:
				kern += (q - kern) / l * schritt
				schritt = 0.0
	else:
		a.cur_speed = move_toward(float(a.cur_speed), 0.0, dt * 7.0)
	# beside the track (where it is wide), or out of the way of the figure
	var off_z := off
	var enger := false
	for i in range(mini(3, spur.size())):
		enger = enger or bool(spur[i][1])
	if geht:
		var ri := (spur[mini(2, spur.size() - 1)][0] as Vector2) - kern if not spur.is_empty() else fp - kern
		if ri.length() > 0.2:
			var n := Vector2(-ri.y, ri.x).normalized()
			if not frei(kern + n * SEITE * _seite, 0.9) and frei(kern - n * SEITE * _seite, 0.9):
				_seite = -_seite
			off_z = n * SEITE * _seite * breit
	else:
		var d := p - fp
		if im_weg:
			var n2 := Vector2(-fmv.y, fmv.x).normalized()
			var sd := 1.0 if n2.dot(d) >= 0.0 else -1.0
			if not frei(fp + d + n2 * sd * 1.3, 0.5):
				sd = -sd
			off_z = p - kern + n2 * sd * 1.3
			_aus_t = 0.6
	if enger or not hier:
		off_z = Vector2.ZERO
	if off_z.length() > 2.6:
		off_z = off_z.limit_length(2.6)
	var off_v := 3.4 if _aus_t > 0.0 or enger else 1.3
	_aus_t = maxf(0.0, _aus_t - dt)
	var neu := off.move_toward(off_z, off_v * dt)
	for _i in range(5):
		if neu.length() < 0.05 or (frei(kern + neu, 0.5) and absf(regeln.hoehe(kern + neu) - regeln.hoehe(kern)) < 0.7):
			break
		neu *= 0.7
	off = neu
	var np := kern + off
	var mvd := np - p
	if mvd.length() > 0.6:                                  # (the ground gave way beside the track: no jump in the picture)
		np = p + mvd.limit_length(maxf(5.0 * dt, 0.05))
		mvd = np - p
	if mvd.length() > 0.25 * dt:
		if not geht:
			a.cur_speed = maxf(float(a.cur_speed), minf(mvd.length() / maxf(dt, 0.001), 1.6))
		par.turn_to(a, Vector3(mvd.x, 0, mvd.y), dt, 7.0)
	elif not geht:
		schauen(fp, dt)
	_stelle(np)
	lief_t = lief_t + dt if geht and kern.distance_to(_kern_alt) < 0.2 * dt else 0.0
	_kern_alt = kern
	if lief_t > 2.5 and _aufholen(99.0):
		lief_t = 0.0


# ---- never in front of the camera ----------------------------------------------------------------------------------------
func p_kam() -> Vector2:
	return par.tal_von(main.view_cam.global_position)


func stoert(q: Vector2, fp: Vector2) -> bool:
	"""would she fill the picture at q: right at the camera, or between it and the figure"""
	var c := p_kam()
	if c.distance_to(fp) > 14.0:                            # (a film camera far away)
		return false
	if q.distance_to(c) < KAM_FREI:
		return true
	return Geometry2D.get_closest_point_to_segment(q, c, fp).distance_to(q) < 0.75 and q.distance_to(fp) > 0.5 and (q - fp).dot(c - fp) > 0.0


func _platz_suchen(fp: Vector2) -> Vector2:
	"""a free place beside the figure or a little ahead of it, seen from the camera; the nearest one she can walk to"""
	var c := p_kam()
	var vor := (fp - c).normalized() if fp.distance_to(c) > 0.3 else Vector2(0, 1)
	var p := pos()
	var best := Vector2.INF
	var bw := INF
	for r in [2.0, 1.5, 2.6, 3.4]:
		for w in [0.9, -0.9, 1.35, -1.35, 0.5, -0.5, 0.2, -0.2]:
			var q: Vector2 = fp + vor.rotated(float(w)) * float(r)
			if not frei(q, 0.6) or stoert(q, fp) or absf(regeln.hoehe(q) - regeln.hoehe(fp)) > 0.7:
				continue
			var um := Geometry2D.get_closest_point_to_segment(fp, p, q).distance_to(fp) < 0.6   # (straight through the figure)
			if not eben(p, q, 0.4):
				continue
			var g := p.distance_to(q) + (2.5 if um else 0.0) + absf(float(r) - 2.0)
			if g < bw:
				bw = g
				best = q
	if best == Vector2.INF:                                 # a narrow place: further on or back along the trail
		var i: int = regeln.pfad_i(fp)
		for n in [3, -3, 4, -4, 5, -5, 6, -6, 7, -7]:
			var q: Vector2 = G.pfad[clampi(i + int(n), 0, G.pfad.size() - 1)]
			if frei(q, 0.4) and not stoert(q, fp) and eben(p, q, 0.3) and p.distance_to(q) < bw:
				bw = p.distance_to(q)
				best = q
	return best


func _platz_tick(dt: float, fp: Vector2, r: float) -> bool:
	"""the figure stands (or turns the camera): she steps out of the picture's middle; true = she is on her way there or stays"""
	if _nische or _steht_t < 0.35 or r > 9.0:
		if _platz != Vector2.INF:
			_platz = Vector2.INF
		return false
	_platz_t -= dt
	var p := pos()
	if _platz_t <= 0.0 and (_platz == Vector2.INF and stoert(p, fp) or _platz != Vector2.INF and stoert(_platz, fp)):
		_platz_t = 0.4
		_platz = _platz_suchen(fp)
	if _platz == Vector2.INF:
		return false
	geht = false
	var d := _platz - p
	if d.length() < 0.1:
		a.cur_speed = move_toward(float(a.cur_speed), 0.0, dt * 7.0)
		schauen(fp, dt)
		return true
	var n := Vector2.ZERO                                    # round the figure, not through it
	var zu := p - fp
	if zu.length() < 1.0 and d.normalized().dot(-zu.normalized()) > 0.3:
		n = Vector2(-d.y, d.x).normalized()
		n = n * (1.0 if n.dot(zu) >= 0.0 else -1.0)
	var ri := (d.normalized() + n).normalized()
	a.cur_speed = move_toward(float(a.cur_speed), clampf(d.length() * 2.0, 0.8, 2.6), dt * 7.0)
	var np := p + ri * minf(float(a.cur_speed) * dt, d.length())
	if not frei(np, 0.4) or absf(regeln.hoehe(np) - regeln.hoehe(p)) > 0.45:
		_platz = Vector2.INF
		return false
	par.turn_to(a, Vector3(ri.x, 0, ri.y), dt, 7.0)
	kern = np
	off = Vector2.ZERO
	_stelle(np)
	return true


func weiter() -> void:
	"""after a scene: she follows again. Too far or no way to the figure: out of sight she is behind it at once"""
	modus = "folgen"
	if not da or not ok() or beschaeftigt():
		return
	kern = pos()
	off = Vector2.ZERO
	spur.clear()
	_luft = false
	_alt_ok = false
	var fp: Vector2 = par.tal_von(kit.figur.pos())
	if kern.distance_to(fp) > 7.0 or not eben(kern, fp, 0.2):
		_nachholen = 6.0


var _nachholen := 0.0


func _nachholen_tick(dt: float) -> void:
	"""she could not walk after the figure (the scene lies between them): as soon as one does not see it, she is there"""
	if _nachholen <= 0.0 or modus != "folgen" or beschaeftigt():
		return
	_nachholen -= dt
	var fp: Vector2 = par.tal_von(kit.figur.pos())
	var q := _hinter(3.0)
	var w: Vector3 = par.W(par.G(q.x, q.y, 1.0))
	if _nachholen <= 0.0 or par.unseen((a as Node3D).global_position + Vector3(0, 1, 0), 45.0) and par.unseen(w, 45.0):
		_nachholen = 0.0
		if pos().distance_to(fp) > 5.0 or not eben(pos(), fp, 0.2):
			setzen(q)


# ---- over things in the air (a trunk, a bridge of rock) ----------------------------------------------------------------------
func weg_welt(punkte: Array, tempo := 1.6, art := "", fertig := Callable()) -> void:
	"""she goes over world points (their height counts, not the ground's); art «balance»: the arms out"""
	if not ok():
		return
	_abbrechen()
	_linie = punkte.duplicate()
	_linie_v = tempo
	_linie_art = art
	_linie_cb = fertig


func _linie_tick(dt: float) -> void:
	var p: Vector3 = (a as Node3D).global_position
	var s := _linie_v * dt
	a.cur_speed = move_toward(float(a.cur_speed), _linie_v, dt * 6.0)
	while s > 0.0 and not _linie.is_empty():
		var z: Vector3 = _linie[0]
		var d := z - p
		if d.length() <= s:
			p = z
			s -= d.length()
			_linie.pop_front()
		else:
			p += d.normalized() * s
			s = 0.0
			par.turn_to(a, Vector3(d.x, 0, d.z), dt, 7.0)
	(a as Node3D).global_position = p
	if _linie_art != "" and a.anim != null and str(a.anim.info()["akt"]) != _linie_art:
		a.aktion(_linie_art, 1.0)
	if _linie.is_empty():
		kern = pos()
		off = Vector2.ZERO
		a.cur_speed = 0.0
		var cb := _linie_cb
		_linie_cb = Callable()
		if cb.is_valid():
			cb.call()


static func gebueckt(ac, k: float, lang := 4.0) -> void:
	"""call it every picture while somebody pulls (k 0 upright … 1 deep down): the body stays bent as long as one wants.
	(«aufheben» alone goes down and up again within its time - pulling Lia up in Kapitel 7 the figure stood upright half of it)"""
	if ac == null or not is_instance_valid(ac) or ac.anim == null:
		return
	var an = ac.anim
	if str(an.akt) != "aufheben" or ac.now_s() >= float(an._akt_bis):
		ac.aktion("aufheben", lang)
	var f := asin(clampf(k, 0.0, 1.0)) / PI                 # (the pose of anim_mensch.gd: sin(f · PI))
	an._akt_t0 = float(ac.now_s()) - f * lang
	an._akt_bis = float(an._akt_t0) + lang


func _trocken(p: Vector2) -> Vector2:
	"""the nearest dry place round p, on the side of the trail first"""
	var best := Vector2.INF
	var bw := INF
	for e in [1.0, 1.6, 2.3, 3.0, 3.8]:
		for i in range(12):
			var z: Vector2 = p + Vector2(float(e), 0).rotated(TAU * i / 12.0)
			if frei(z, 0.6) and absf(regeln.hoehe(z) - regeln.hoehe(p)) < 0.9:
				var w: float = float(e) + 0.3 * regeln.weg_d(z)
				if w < bw:
					bw = w
					best = z
	return best


func _aufholen(r: float) -> bool:
	"""far behind: out of the picture she is suddenly near again (never where one looks)"""
	if not par.unseen((a as Node3D).global_position + Vector3(0, 1, 0), 45.0):
		return false
	var l := 0.0
	var fp: Vector2 = par.tal_von(kit.figur.pos())
	for i in range(spur.size() - 1, -1, -1):
		var q: Vector2 = spur[i][0]
		l = q.distance_to(fp)
		if l < 5.5 or l > r:
			continue
		var w: Vector3 = par.W(Vector3(q.x, 0, q.y))
		w.y = main.ground_y(w.x, w.z) + 1.0
		if frei(q, 0.5) and par.unseen(w, 45.0):
			kern = q
			off = Vector2.ZERO
			spur = spur.slice(i + 1)
			_stelle(q)
			versetzt += 1
			return true
	return false


# =======================================================================================================================
# over a gap, down a step, up an edge
# =======================================================================================================================
func _ueber(q: Vector2) -> void:
	var y0 := hoch()
	var w: Vector3 = par.W(Vector3(q.x, 0, q.y))
	w.y = main.ground_y(w.x, w.z)
	var dh := w.y - y0
	var d := q - kern
	schauen(q)
	if dh > 0.62:
		var K: Dictionary = regeln.kante(kern, d.normalized(), d.length() + 0.4)
		if not K.is_empty() and float(K["h"]) < 2.9:
			hochziehen(K["ziel"], K["kante"])
			kern = K["ziel_tal"]
			return
	var weit := d.length()
	var t := clampf(0.3 + 0.13 * weit, 0.42, 0.9) if dh < 0.62 else clampf(dh / 0.9, 0.9, 4.0)
	_sprung = {"a": (a as Node3D).global_position, "b": w, "t": 0.0, "d": t, "hoch": clampf(0.12 * weit, 0.15, 0.4) if dh < 0.62 else 0.0, "klettert": dh >= 0.62}
	a.aktion("klettern" if dh >= 0.62 else "sprung", t)
	kern = q
	off = Vector2.ZERO


func hochziehen(ziel: Vector3, kante: Vector3, fertig := Callable()) -> void:
	"""like the figure: hands on the edge, foot on the wall, up (kit_figur.gd does the work on her body)"""
	_kl = Figur.new(kit)
	_kl.a = a
	_kl.y = hoch()
	_kl.zustand = "boden"
	_kl_fertig = fertig
	_kl._hochziehen(ziel, kante)


func _kl_ende() -> void:
	_kl = null
	if a != null and is_instance_valid(a):
		a.puppet = true
		a.frozen = false
		if a.anim != null:
			a.anim.ik = {}
			a.anim.kit = {}


func beschaeftigt() -> bool:
	return not _sprung.is_empty() or _kl != null or not _linie.is_empty()


func _process(dt: float) -> void:
	if not da or not ok() or not kit.running or kit.phase in ["pause", "laden"]:
		return
	if _kl != null:
		_kl.t += dt
		_kl._nach_zustand(dt, {})
		_kl._glieder(dt)
		if _kl.zustand == "boden":
			_kl_ende()
			kern = pos()
			off = Vector2.ZERO
			if _kl_fertig.is_valid():
				var cb := _kl_fertig
				_kl_fertig = Callable()
				cb.call()
		return
	if not _linie.is_empty():
		_linie_tick(dt)
		return
	if not _sprung.is_empty():
		_sprung["t"] = float(_sprung["t"]) + dt
		var u := clampf(float(_sprung["t"]) / float(_sprung["d"]), 0.0, 1.0)
		var va: Vector3 = _sprung["a"]
		var vb: Vector3 = _sprung["b"]
		var p := va.lerp(vb, u if not bool(_sprung["klettert"]) else smoothstep(0.55, 1.0, u))
		p.y = lerpf(va.y, vb.y, smoothstep(0.0, 0.75, u) if bool(_sprung["klettert"]) else u) + sin(u * PI) * float(_sprung["hoch"])
		(a as Node3D).global_position = p
		if u >= 1.0:
			_sprung = {}


func info() -> Dictionary:
	var o := {"da": da, "modus": modus, "spur": spur.size(), "versetzt": versetzt, "nische": _nische, "geht": geht, "platz": _platz != Vector2.INF}
	if da and ok():
		var p := pos()
		o["x"] = snappedf(p.x, 0.01)
		o["z"] = snappedf(p.y, 0.01)
		o["rest"] = snappedf(rest(), 0.1)
	return o
