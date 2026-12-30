extends "res://scripts/kit_k8_szene.gd"
## Kapitel 8, Station 8: die bröckelnde Wand (9 m). Vorwärts (oder Springen / Aktion) = weiter zum nächsten Griff. Jeder Griff hält nur
## HALTEN Sekunden: zuerst rieselt es, er zittert, dann bricht er weg. Nach Griff 3 und 6 ein sicherer Absatz zum Durchatmen, das sind
## auch die Checkpoints: Wer abrutscht, den hält das Seil, kurze Blende, weiter vom letzten Absatz. Griff 5 und 8 trügen: sie
## brechen sofort, man rutscht ein Stück und muss nachfassen («Greifen!»). Die Füsse stehen immer an der
## Wand (kein Hangeln). Kindermodus: ein Griff bröckelt erst, wenn man weitergeht.

const HALTEN := [2.5, 2.3, 2.4, 2.2, 2.0, 2.2, 2.0, 1.8, 1.6]   # s a hold carries
const WARN := 0.42                     # from this part of the time on it crumbles visibly
const ABSATZ_NACH := [3, 6]            # holds with a ledge
const TRUEGT := [5, 8]                 # these break as soon as one has them: one slips, hangs on one hand, grabs the next
const TRUEGT_S := 0.3
const NACHFASSEN_S := 1.7              # s for it (Kindermodus: as long as one likes)
const HALTEN_ZAEHLT_S := 0.75          # s: from then on also holding forward counts, not only a new press
const GRIFF_S := 0.72                  # s from hold to hold
const FALL_S := 0.75                   # s until the rope has caught one
const ARM := 1.72                      # m: the hands over the feet
const AB := 0.34                       # m: the body before the wall

var G: Array = []                      # the holds, 1 … n (world); [0] = the foot of the wall
var Gn: Array = []                     # their nodes
var stand_y: Array = []                # height of the feet at each hold
var _abs: Array = []                   # [height, node or null] of the ledges
var _fuss := Vector3.ZERO
var _oben_p := Vector3.ZERO
var _kante := Vector3.ZERO
var d := Vector3.FORWARD
var i := 0                             # the hold one hangs on (0 = still on the ground)
var rast := 0                          # the last safe one: 0, 3, 6
var x := 1.0                           # 0..1 on the way to hold i
var rest := 0.0                        # s it still carries
var _von_p := Vector3.ZERO
var _h_alt := [Vector3.ZERO, Vector3.ZERO]
var _f_alt := [Vector3.ZERO, Vector3.ZERO]
var _h := [Vector3.ZERO, Vector3.ZERO]
var _f := [Vector3.ZERO, Vector3.ZERO]
var _orte: Dictionary = {}             # node -> its place (it trembles)
var _riesel := 0.0
var _drueckte := false
var gerutscht := 0
var _vy := 0.0
var _seil: MeshInstance3D = null


func _init(regeln) -> void:
	super(regeln)
	id = "griffe"


func bedingung(_id: String) -> bool:
	return not an


func _masse() -> void:
	if not G.is_empty():
		return
	_fuss = w3(r.ort("griffe_unten"))
	_oben_p = w3(r.ort("griffe_oben"))
	d = flach(_oben_p - _fuss).normalized()
	var O = orte()
	G = [_fuss]
	Gn = [null]
	stand_y = [_fuss.y]
	var n: int = O.reihe("griffe").size()
	for k in range(1, n + 1):
		var g: Vector3 = par.W(O.griff(k))
		var nd := teil("griff_%d" % k)
		if nd != null:
			g = nd.global_position
		else:                                                # only while the world has none
			g += d * maxf(0.0, _wand_ab(g) - 0.06)
			nd = fels(g, Vector3(0.34, 0.16, 0.24), false)
		G.append(g)
		Gn.append(nd)
		_orte[nd] = nd.global_transform
		stand_y.append(maxf(_fuss.y, g.y - ARM))
	for k in range(ABSATZ_NACH.size()):
		var y: float = _fuss.y + float(O.GRIFF_ABSATZ[k])
		_abs.append(y)
		stand_y[ABSATZ_NACH[k]] = y
		if _welt_fehlt():
			var p: Vector3 = G[ABSATZ_NACH[k]]
			p.y = y - 0.1
			fels(p + d * maxf(0.0, _wand_ab(p) - 0.1), Vector3(1.3, 0.22, 1.3))
	var st: Vector3 = G[n]                                    # the edge above the last hold
	st.y = _oben_p.y + 0.02
	_kante = st + d * _wand_ab(st - Vector3(0, 0.3, 0))
	_kante.y = _oben_p.y


func _welt_fehlt() -> bool:
	return teil("griff_1") == null


func _wand_ab(p: Vector3) -> float:
	"""m from p towards the wall to the rock face (O.wand_x: what one sees leans out before the ground of the game)"""
	var h := p.y - _fuss.y
	if h > 0.15 and orte().has_method("wand_x"):
		return maxf(0.0, float(orte().wand_x(h)) - tal(p).x)
	var m := 0.0
	while m < 2.5:
		if boden(p + d * m) >= p.y:
			return m
		m += 0.05
	return 0.4


func _koerper(k: int) -> Vector3:
	"""the feet-point of the figure at hold k: before the wall, the feet on the rock"""
	if k <= 0:
		return _fuss + d * maxf(0.0, _wand_ab(_fuss + Vector3(0, 1.2, 0)) - 0.5)
	var g: Vector3 = G[k]
	var y: float = stand_y[k]
	var brust := Vector3(g.x, y + 1.1, g.z)
	var w := brust + d * _wand_ab(brust)
	return Vector3(w.x, y, w.z) - d * AB


func _griff_hand(k: int, seite: int) -> Vector3:
	"""where hand 0 (left) / 1 (right) takes hold k"""
	var sg := 1.0 if seite == 1 else -1.0
	return (G[k] as Vector3) + rechts(d) * 0.1 * sg + Vector3(0, 0.05, 0) - d * 0.05


func _tritt(p: Vector3, seite: int, hoch: float) -> Vector3:
	"""a foot on the wall, near the feet-point p"""
	var sg := 1.0 if seite == 1 else -1.0
	var q := p + rechts(d) * 0.15 * sg + Vector3(0, hoch, 0)
	if q.y <= _fuss.y + 0.12:
		q.y = _fuss.y
		return q
	return q + d * maxf(0.0, _wand_ab(q) - 0.1)


func start() -> void:
	if an:
		return
	_masse()
	an = true
	versuche += 1
	rast = 0
	_ganz()
	_nehmen()
	_seil_bauen()
	kit.musik("action")
	if lia_ok():
		r.lia.modus = "skript"
	if hund_da():
		kit.hund.modus = "warten"
	_ansetzen(0)


func _ganz() -> void:
	alles_ganz()
	for nd in _orte:
		if is_instance_valid(nd):
			(nd as Node3D).global_transform = _orte[nd]
			(nd as Node3D).visible = true


func _ansetzen(k: int) -> void:
	"""standing at hold k (0: at the foot of the wall)"""
	i = k
	x = 1.0
	rest = 0.0
	var p := _koerper(k)
	for s in range(2):
		_h[s] = _griff_hand(maxi(k, 1), s) if k > 0 else p + Vector3(0, 1.0, 0) + rechts(d) * (0.25 if s == 1 else -0.25)
		_f[s] = _tritt(p, s, 0.0)
	_phase("anlauf" if k == 0 else "wand")


func _tick(dt: float, ein: Dictionary) -> Dictionary:
	var f = kit.figur
	kamera(d, dt, 4.4, 0.12, 3.0)
	match ph:
		"anlauf":                                            # to the foot of the wall
			var z := _koerper(0)
			var p: Vector3 = f.pos()
			var q := p.move_toward(Vector3(z.x, p.y, z.z), 1.8 * dt)
			q.y = boden(q)
			figur_an(q, d if flach(z - p).length() < 0.2 else z - p, 1.4, dt)
			_ik = {}
			if flach(z - q).length() < 0.05 or t > 3.0:
				_nach(1)
		"wand":
			if x < 1.0:
				x = minf(1.0, x + dt / GRIFF_S)
				if x >= 1.0:
					_angekommen()
			elif will(ein) and not i in TRUEGT:
				if i >= G.size() - 1:
					_oben()
					return nur_schauen(ein)
				_nach(i + 1)
			_griffe_tick(dt)
			if ph != "wand":
				return nur_schauen()
			_an_der_wand(dt)
		"rutscht":                                           # the hold was a liar: down a bit, one hand, the feet scrape along the wall
			var unter := _koerper(i) - Vector3(0, 0.42, 0)
			var p3: Vector3 = f.pos()
			p3 = p3.lerp(unter, 1.0 - exp(-9.0 * dt))
			figur_an(p3, d, 0.0, dt)
			f.a.aktion("klettern", 0.3)
			_info = {"leiter": i + 0.4 * sin(t * 9.0) * exp(-t * 2.0), "blick": G[mini(i + 1, G.size() - 1)]}
			var hs := 1 - i % 2
			_ik = {"h%d" % hs: _griff_hand(i - 1, hs), "f0": _tritt(p3, 0, 0.22), "f1": _tritt(p3, 1, 0.05)}
			_h[0] = p3 + Vector3(0, 1.5, 0) - rechts(d) * 0.3
			_h[1] = p3 + Vector3(0, 1.5, 0) + rechts(d) * 0.3
			_h[hs] = _ik["h%d" % hs]
			_f[0] = _ik["f0"]
			_f[1] = _ik["f1"]
			var neu: bool = bool(ein.get("sprung", false)) or bool(ein.get("aktion", false)) or will(ein) and not _drueckte
			_drueckte = will(ein)
			if t > 0.2 and neu or t > HALTEN_ZAEHLT_S and _drueckte:
				_nach(i + 1)
			elif t > NACHFASSEN_S and not kit.kinder:
				_bricht(i - 1)
				_phase("faellt")
				_vy = 0.0
				ruf("griffe_sturz")
		"faellt":                                            # the rope catches: a short way down, a swing
			_vy -= GRAV * dt
			var p2: Vector3 = f.pos()
			var unten: float = maxf(_fuss.y, float(stand_y[i]) - 1.7)
			p2.y = maxf(unten, p2.y + _vy * dt)
			if p2.y <= unten:
				_vy = 0.0
			p2 += -d * 0.5 * sin(clampf(t / FALL_S, 0.0, 1.0) * PI) * dt
			figur_an(p2, d, 0.0, dt)
			f.a.aktion("haengen", 0.3)
			_ik = {}
			if t > FALL_S:
				_sturz()
		"oben":
			if str(f.zustand) in ["boden", "luft"] or t > 5.0:   # two steps in from the edge: there the ground begins
				_nehmen()
				_von_p = f.pos()
				_von_p.y = _oben_p.y
				_phase("hinein")
		"hinein":
			var w := flach(_oben_p - _von_p).length() / 1.5
			var u := clampf(t / maxf(w, 0.1), 0.0, 1.0)
			figur_an(_von_p.lerp(_oben_p, u), d, 1.5, dt)
			_ik = {}
			if u >= 1.0:
				_lassen(_oben_p, d)
				_fertig()
	return nur_schauen(ein)


func will(ein: Dictionary) -> bool:
	return float(ein.get("vor", 0.0)) > 0.35 or stick(ein, d).y > 0.45 or bool(ein.get("sprung", false)) or bool(ein.get("aktion", false))


func _nach(k: int) -> void:
	_phase("wand")
	_von_p = kit.figur.pos()
	_h_alt = _h.duplicate()
	_f_alt = _f.duplicate()
	i = k
	x = 0.0
	var p := _koerper(k)
	var fuehrt := k % 2                                       # the leading hand and the other foot take turns
	_h[fuehrt] = _griff_hand(k, fuehrt)
	_h[1 - fuehrt] = _griff_hand(k, 1 - fuehrt) if k == 1 or k - 1 in ABSATZ_NACH else _griff_hand(k - 1, 1 - fuehrt)
	if k in ABSATZ_NACH:                                     # standing on the ledge
		_h[1 - fuehrt] = _griff_hand(k, 1 - fuehrt)
		_f[0] = Vector3(p.x, p.y, p.z) - rechts(d) * 0.13 + d * 0.1
		_f[1] = Vector3(p.x, p.y, p.z) + rechts(d) * 0.13 + d * 0.1
	else:
		_f[1 - fuehrt] = _tritt(p, 1 - fuehrt, 0.3)
		_f[fuehrt] = _tritt(p, fuehrt, 0.05)
	rest = float(HALTEN[mini(k - 1, HALTEN.size() - 1)])
	_riesel = 0.0
	kit.ton("klettern")


func _angekommen() -> void:
	kit.ton("greifen")
	if i in ABSATZ_NACH:
		rast = i
		ruf("griffe_absatz")
	elif i == 1:
		ruf("griffe_1")
	elif i == 4:
		ruf("griffe_2")
	elif i == G.size() - 3:                                  # (two are left)
		ruf("griffe_fast")


func sicher() -> bool:
	return i in ABSATZ_NACH


func _griffe_tick(dt: float) -> void:
	"""the hold in the hands crumbles; the one just left breaks away"""
	if i > 1 and x > 0.55 and not (i - 1) in ABSATZ_NACH and not i in TRUEGT:   # (over a liar the old one must hold a little longer)
		_bricht(i - 1)
	if i > 2 and (i - 1) in TRUEGT and x > 0.4:
		_bricht(i - 2)
	if i > 1 and (i - 1) in ABSATZ_NACH and x > 0.8 and not kit.kinder:
		_bricht(i - 1)                                       # (the hold over a ledge too: not the ledge)
	if i < 1 or x < 1.0 or sicher():
		return
	if i in TRUEGT:
		if t > GRIFF_S + TRUEGT_S:
			_bricht(i)
			gerutscht += 1
			_drueckte = true
			_phase("rutscht")
			kit.figur.a.aktion("schreck", 0.3)
			beben(0.7)
			kit.ton("einsturz")
		return
	if not kit.kinder:
		rest -= dt
	var ganz: float = HALTEN[mini(i - 1, HALTEN.size() - 1)]
	var k := 1.0 - rest / ganz
	if k > WARN and not kit.kinder:
		var st := (k - WARN) / (1.0 - WARN)
		_riesel -= dt
		if _riesel <= 0.0:
			_riesel = lerpf(0.42, 0.16, st)
			steine(G[i], Vector3.DOWN - d, 0.7 + st)
			if st > 0.5:
				staub(G[i], 0.4)
				beben(0.12)
		var nd: Node3D = Gn[i]
		if nd != null and is_instance_valid(nd) and _orte.has(nd):
			var o: Transform3D = _orte[nd]
			nd.global_position = o.origin + Vector3(randf_range(-1, 1), randf_range(-1, 0.3), randf_range(-1, 1)) * 0.012 * (1.0 + st) - Vector3(0, 0.05 * st * st, 0)
			nd.global_basis = Basis(rechts(d), 0.35 * st * st) * o.basis
	if rest <= 0.0:
		_bricht(i)
		_phase("faellt")
		_vy = 0.0
		kit.ton("einsturz")
		beben(0.7)
		ruf("griffe_sturz")


func _bricht(k: int) -> void:
	var nd: Node3D = Gn[k]
	if nd == null or gefallen(nd):
		return
	faellt(nd, -d * randf_range(0.5, 1.2))
	staub(G[k], 0.7)
	steine(G[k], -d, 1.6)
	kit.ton("greifen")


func _an_der_wand(dt: float) -> void:
	var ziel := _koerper(i)
	var e := smoothstep(0.0, 1.0, clampf((x - 0.2) / 0.8, 0.0, 1.0))
	var p := _von_p.lerp(ziel, e)
	if x >= 1.0 and not sicher():                            # tiring: small movements
		p.y += 0.012 * sin(kit.uhr * 5.0)
	figur_an(p, d, 0.0, dt)
	kit.figur.a.aktion("klettern", 0.3)
	_info = {"leiter": i + e, "blick": G[mini(i + 1, G.size() - 1)]}
	var fuehrt := i % 2
	var lang := [clampf(x / 0.5, 0.0, 1.0), clampf((x - 0.45) / 0.5, 0.0, 1.0)]
	_ik = {}
	for s in range(2):
		var zuerst := s == fuehrt
		var uh: float = lang[0] if zuerst else lang[1]
		var uf: float = lang[1] if zuerst else lang[0]
		_ik["h%d" % s] = _bogen(_h_alt[s], _h[s], uh, 0.05) if _h_alt[s] != Vector3.ZERO else _h[s]
		_ik["f%d" % s] = _bogen(_f_alt[s], _f[s], uf, 0.07) if _f_alt[s] != Vector3.ZERO else _f[s]


func _bogen(von: Vector3, nach: Vector3, u: float, weg: float) -> Vector3:
	return von.lerp(nach, smoothstep(0.0, 1.0, u)) - d * weg * sin(u * PI)


func _oben() -> void:
	"""both hands onto the edge, up (kit_figur.gd)"""
	_haltung_weg()
	frei = true
	_phase("oben")
	kit.figur.geh_zu("luft")
	kit.figur._hochziehen(_kante + d * 0.55, _kante, true)


func _fertig() -> void:
	frei = false
	an = false
	if i > 0:
		_bricht(i)
	_regie_zurueck()
	_seil_weg()
	kit.musik("explore")
	r.fertig(id)


func sofort() -> void:
	_masse()
	an = false
	frei = false
	_blende = -1.0
	_haltung_weg()
	_regie_zurueck()
	_seil_weg()
	for k in range(1, G.size()):
		_bricht(k)
	_lassen(_oben_p, d)
	kit.musik("explore")


func zurueck() -> void:
	"""on the last ledge (or at the foot of the wall): the holds above are whole again"""
	_ganz()
	_blende = -1.0
	if rast == 0:
		an = false
		_haltung_weg()
		_regie_zurueck()
		_seil_weg()
		_lassen(_fuss, d)
		kit.regie.hinter_figur()
		kit.musik("explore")
		return
	_nehmen()
	_ansetzen(rast)
	_h_alt = _h.duplicate()
	_f_alt = _f.duplicate()
	_von_p = _koerper(rast)
	figur_an(_von_p, d, 0.0, 1.0)


func abbrechen() -> void:
	super()
	frei = false
	_ganz()
	_seil_weg()


# ---- the rope: from her belt down to the last ledge ----------------------------------------------------------------------
func _seil_bauen() -> void:
	if _seil == null or not is_instance_valid(_seil):
		_seil = MeshInstance3D.new()
		var cm := CylinderMesh.new()
		cm.top_radius = 0.012
		cm.bottom_radius = 0.012
		cm.height = 1.0
		cm.radial_segments = 5
		cm.rings = 0
		_seil.mesh = cm
		var mt := StandardMaterial3D.new()
		mt.albedo_color = Color(0.85, 0.35, 0.2)
		_seil.material_override = mt
		_seil.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		holder().add_child(_seil)
	_seil.visible = false


func _seil_weg() -> void:
	if _seil != null and is_instance_valid(_seil):
		_seil.visible = false


func _spaet(_dt: float) -> void:
	if _seil == null or not is_instance_valid(_seil) or ph == "anlauf":
		return
	var a: Vector3 = kit.figur.pos() + Vector3(0, 0.95, 0) + d * 0.12
	var b := _koerper(rast) + d * 0.25
	b.y = float(stand_y[rast]) + 0.03
	var v := a - b
	_seil.visible = v.length() > 0.3
	if _seil.visible:
		_seil.global_position = (a + b) * 0.5
		var re := rechts(d)
		var yv := v.normalized()
		var zv := re.cross(yv).normalized()
		_seil.global_basis = Basis(yv.cross(zv).normalized(), yv * v.length(), zv)


func prompt() -> String:
	return "Greifen!" if ph == "rutscht" else ""


func info() -> Dictionary:
	var o := super()
	o.merge({"griff": i, "rast": rast, "rest": snappedf(rest, 0.01), "x": snappedf(x, 0.01), "griffe": G.size() - 1, "gerutscht": gerutscht})
	return o
