extends "res://scripts/kit_k8_szene.gd"
## Kapitel 8, Station 9, die grosse Szene: die natürliche Felsbrücke (O.BRUECKE.n Segmente, rund 36 m) bricht hinter einem ein.
## hinaus (frei gehen; Lia und Maggie sind seit dem Film schon drüben) → rennt (ab BRICHT_AB m stürzt Segment um Segment ab, die Front kommt näher,
## bleibt aber höchstens VORSPRUNG m zurück) → zwei Lücken, die VOR einem wegbrechen (springen) → der letzte Sprung reicht knapp
## nicht: man hängt an der Kante, die eine Hand rutscht, Lia packt zu → hochziehen (tippen / halten), oben.
## Der Spieler steuert immer selbst (laufen, Seite, springen, hochziehen); die Kamera schneidet nie, sie gleitet.
## Hilfe beim ersten Versuch: ein Sprung kurz vor der Lücke trägt immer hinüber, zu früh gedrückt zählt er noch PUFFER s, an der
## Kante bleiben COYOTE s. Wer fällt: kurze Blende, die Brücke steht wieder. Kindermodus: die Front holt einen nie ein, an den
## Lücken springt man von selbst.

const TEMPO := 4.5                     # m/s: running for one's life
const TEMPO_VOR := 3.2                 # m/s before it breaks (running; walking 1.8)
const KINDER_TEMPO := 0.85
const BRICHT_AB := 4.2                 # m on the bridge: now it breaks
const FRONT_START := -1.0              # m: there the breaking begins
const FRONT_V := 3.7                   # m/s: whoever stops is caught
const VORSPRUNG := 3.0                 # m: farther behind it never is
const LUECKEN := [5, 9]                # segments that break off before one (1 … n)
const LUECKE_VOR := 8.5                # m before a gap it breaks
const LETZTE := 2                      # the last segments: gone, the jump falls short
const SPRUNG_VY := 4.5                 # m/s
const SPRUNG_AB := 2.4                 # m before the gap: from here the jump carries over it
const PUFFER := 0.28
const COYOTE := 0.14
const NACH_LANDUNG := 0.6              # s after landing without a hop for its own sake
const QUER_V := 2.0
const BREIT := 1.1                     # m to the side
const ZITTERN_M := 3.2                 # m before the front the rock trembles
const HAND_S := 1.5                    # s hanging until Lia has the hand
const ZIEHT := 0.16                    # 1/s she pulls all by herself
const LIA_V := 4.0                     # m/s to the edge
const KNIE_TIEF := 0.36                # m: so much lower Lia's body is on one knee (besides bending down)

var a := Vector3.ZERO
var b := Vector3.ZERO
var griff := Vector3.ZERO
var d := Vector3.FORWARD
var L := 36.0
var s_griff := 35.0
var n := 14
var seg := 2.5                         # m per segment
var segs: Array = []                   # nodes, 1 … n at [0 … n − 1]
var _platz: Array = []                 # their transforms
var hat: Array = []                    # does the segment still carry?
var s := 0.0
var q := 0.0
var v := 0.0
var front := -1.0
var _y := 0.0
var _vy := 0.0
var _vs := 0.0                         # in the air: m/s along
var _luft_t := 0.0
var _luft_T := 0.0
var _puffer := -1.0
var _ruhe := 0.0
var _kante_t := 0.0
var _coyote := 0.0
var _von := Vector3.ZERO
var _st_t := 0.0
var _rutsch := false
var _gesprungen := 0
var _gerufen := {}
var _zurueck_t := 0.0
var _hand := 0.0
var _hand_ab := 0.0                    # m between Lia's hands and the arm (≤ 0.05: they hold it)


func _init(regeln) -> void:
	super(regeln)
	id = "bruecke"


func _masse() -> void:
	if not segs.is_empty():
		return
	var O = orte()
	a = w3(r.ort("bruecke_a"))
	b = w3(r.ort("bruecke_b"))
	d = flach(b - a).normalized()
	L = flach(b - a).length()
	griff = w3(r.ort("bruecke_griff"))
	s_griff = flach(griff - a).dot(d)
	griff.y = maxf(boden(b), boden(griff + d * 0.4))
	n = int(O.BRUECKE["n"])
	seg = L / n
	for i in range(1, n + 1):
		var nd := teil("bruecke_%d" % i)
		if nd == null:                                       # only while the world has none
			var m := par.W(O.bruecke(i)) as Vector3
			nd = fels(m - Vector3(0, 0.55, 0), Vector3(float(O.BRUECKE["breit"]), 1.1, seg * 1.02))
			nd.rotation = Vector3(0, atan2(-d.x, -d.z), 0)
			nd.scale = Vector3(float(O.BRUECKE["breit"]), 1.1, seg * 1.02)
		segs.append(nd)
		_platz.append(nd.global_transform)
		hat.append(true)


func hoch(m: float) -> float:
	"""the upper side of the bridge after m metres (like O.bruecke, between the segments)"""
	var u := clampf(m / L, 0.0, 1.0)
	return lerpf(a.y, b.y, u) + 0.7 * sin(PI * u)


func _punkt(m: float, quer := 0.0) -> Vector3:
	var w := a + d * m + rechts(d) * quer
	w.y = hoch(m) if m > 0.0 and m < L else boden(w)
	return w


func _i(m: float) -> int:
	"""the segment (0 … n − 1) at m metres, −1 = solid ground on this side, n = on the other"""
	if m < 0.0:
		return -1
	return mini(int(m / seg), n)


func traegt(m: float) -> bool:
	var i := _i(m)
	return i < 0 or i >= n and m >= s_griff or i < n and i >= 0 and bool(hat[i])


func ende_ab(m: float) -> float:
	"""m where the next gap begins, from m on (INF: none, or the bridge is not measured yet)"""
	if hat.is_empty():
		return INF
	for i in range(maxi(0, _i(m)), n):
		if not hat[i] and (i + 0.5) * seg > m:
			return i * seg
	return INF


func gap_bis(m: float) -> float:
	"""where a gap that begins at m ends"""
	var i := int(round(m / seg))
	while i < n and not hat[i]:
		i += 1
	return i * seg


# =======================================================================================================================
func start() -> void:
	if an:
		return
	_masse()
	an = true
	versuche += 1
	_alles_steht()
	var p: Vector3 = kit.figur.pos()
	s = clampf((p - a).dot(d), -4.0, 0.5)
	q = clampf((p - a).dot(rechts(d)), -2.5, 2.5)
	_y = p.y
	v = float(kit.figur.a.cur_speed)
	_von = p
	_nehmen()
	_phase("hinaus")
	kit.musik("spannung")
	_andere_hinueber()


func _alles_steht() -> void:
	alles_ganz()
	for i in range(n):
		hat[i] = true
		if is_instance_valid(segs[i]):
			(segs[i] as Node3D).global_transform = _platz[i]
			(segs[i] as Node3D).visible = true
	front = FRONT_START
	_gesprungen = 0
	_gerufen = {}
	_rutsch = false
	_puffer = -1.0
	_kante_t = 0.0


func _andere_hinueber() -> void:
	"""Lia and Maggie went first (the film before): they stand over there and look back"""
	if not _lia_ist_da() and lia_skript():
		r.lia.setzen(tal(_punkt(L + 1.4, 0.7)))
	if lia_ok():
		r.lia.modus = "skript"
		r.lia.a.heading = atan2(d.x, d.z)
		r.lia.a.rotation.y = r.lia.a.heading
	if hund_da():
		maggie_an(_punkt(L + 2.2, -0.9), -d, 0.0, 10.0)


func vorbereiten() -> void:
	_masse()


func ruhe(_dt: float) -> void:
	"""kit_k8.gd, every picture while the scene does not run: after the film both are over there and stay"""
	if not r.dran(id) or kit.steuer_maggie:
		return
	_masse()
	if lia_ok() and (str(r.lia.modus) != "skript" or not _lia_ist_da()):
		_andere_hinueber()
	elif hund_da() and str(kit.hund.modus) != "gesteuert":
		_andere_hinueber()


func _lia_ist_da() -> bool:
	return lia_ok() and (r.lia.a.global_position - a).dot(d) > s_griff


func _tick(dt: float, ein: Dictionary) -> Dictionary:
	var e := stick(ein, d)
	var f = kit.figur
	_st_t -= dt
	_puffer -= dt
	_ruhe -= dt
	if bool(ein.get("sprung", false)) or ph in ["rennt", "luft"] and bool(ein.get("aktion", false)):
		if _ruhe <= 0.0 or ende_ab(s - 0.4) - s < SPRUNG_AB + 1.2:
			_puffer = PUFFER
	match ph:
		"hinaus":
			kamera(d, dt, 4.8, 0.3)
			var tempo := 0.0
			if absf(e.y) > 0.15 or absf(e.x) > 0.15:
				tempo = (TEMPO_VOR if bool(ein.get("run", false)) else 1.9) * clampf(e.length(), 0.0, 1.0)
			_gehen(e, tempo, dt)
			_zurueck_t = _zurueck_t + dt if s <= -3.95 and e.y < -0.3 else 0.0
			if _zurueck_t > 0.4:                              # not yet: back into the valley
				_weg()
				return ein
			if s > BRICHT_AB:
				_bricht_los()
		"rennt":
			kamera(d, dt, 4.9, 0.46, 3.0)
			var kin: float = KINDER_TEMPO if kit.kinder else 1.0
			_gehen(e, TEMPO * kin if e.y > 0.25 else (1.4 if e.length() > 0.2 else 0.0), dt)
			_einsturz(dt)
			_sprung_pruefen(dt)
		"luft":
			kamera(d, dt, 4.9, 0.46, 3.0)
			_fliegen(dt, e)
			_einsturz(dt)
		"letzter":
			_letzter_flug(dt)
			_einsturz(dt)
		"haengt":
			_haengt(dt, ein)
			if ph == "haengt":
				return ein                                   # (jump / action pull up: kit_figur.gd)
		"hoch":
			_kam_haengen()
			_lia_am_rand(dt)
			if str(f.zustand) == "boden" or t > 4.0:
				_gerettet()
				return nur_schauen(ein)
		"faellt":
			_vy -= GRAV * dt
			_y += _vy * dt
			var w := _punkt(s, q)
			figur_an(Vector3(w.x, _y, w.z), d, 0.0, dt)
			f.a.aktion("sprung", 0.3)
			_einsturz(dt)
			if t > 0.5:
				_sturz()
	return nur_schauen(ein)


func _gehen(e: Vector2, tempo: float, dt: float) -> void:
	v = move_toward(v, tempo, 12.0 * dt)
	var ri := e.y
	if ph == "rennt":
		ri = maxf(e.y, 0.0) if e.y > 0.25 else e.y
	var l := maxf(e.length(), 0.001)
	var vor := v if ph == "rennt" and e.y > 0.25 else v * ri / l
	var alt := s
	s = clampf(s + vor * dt, -4.0, L)
	if ph == "hinaus":
		s = minf(s, L - 1.0)
	var qg := lerpf(2.6, BREIT, clampf((s + 2.0) / 2.0, 0.0, 1.0))
	q = clampf(q + clampf(e.x, -1.0, 1.0) * (QUER_V if ph == "rennt" else minf(v, 1.9)) * dt, -maxf(qg, absf(q) - 2.0 * dt), maxf(qg, absf(q) - 2.0 * dt))
	var w := _punkt(s, q)
	_y = lerpf(_y, w.y, clampf(dt * 14.0, 0.0, 1.0))
	if t < 0.5 and ph == "hinaus":
		w = _von.lerp(w, smoothstep(0.0, 0.5, t))
	var blick := d
	if ph == "hinaus" and e.length() > 0.2:
		blick = d * e.y + rechts(d) * e.x
	elif absf(e.x) > 0.2:
		blick = d + rechts(d) * e.x * 0.35
	figur_an(Vector3(w.x, _y, w.z), blick, absf(s - alt) / maxf(dt, 0.001) if ph == "rennt" else v, dt, 11.0)


# ---- the bridge breaks -------------------------------------------------------------------------------------------------------
func _bricht_los() -> void:
	_phase("rennt")
	front = FRONT_START
	kit.ton("einsturz")
	kit.musik("action")
	beben(1.0)
	ruf("bruecke_bricht")
	kit.figur.a.aktion("schreck", 0.35)
	staub(_punkt(0.5), 1.6)


func _einsturz(dt: float) -> void:
	"""segment after segment, from behind; the two gaps and the last ones break off before one"""
	var ziel := front + FRONT_V * dt * (0.8 if kit.kinder else 1.0)
	ziel = maxf(ziel, s - VORSPRUNG)
	if kit.kinder:
		ziel = minf(ziel, maxf(front, s - 2.8))
	if ph in ["letzter", "haengt", "hoch"]:
		ziel = front + 9.0 * dt
	front = ziel
	for i in range(n):
		var mitte := (i + 0.5) * seg
		if not hat[i]:
			continue
		if front > mitte:
			_ab(i)
		elif mitte - front < ZITTERN_M:                      # it trembles, stones trickle
			var st := 1.0 - (mitte - front) / ZITTERN_M
			var o: Transform3D = _platz[i]
			(segs[i] as Node3D).global_position = o.origin + Vector3(randf_range(-1, 1), randf_range(-1.4, 0.4), randf_range(-1, 1)) * 0.025 * st
	for k in range(LUECKEN.size()):
		var i2: int = LUECKEN[k] - 1
		if hat[i2] and s > i2 * seg - LUECKE_VOR:
			_ab(i2)
			beben(0.5)
	if hat[n - 1] and s > (n - LETZTE) * seg - LUECKE_VOR:
		for i3 in range(n - LETZTE, n):
			_ab(i3)
		beben(0.7)
	kit.regie.schuetteln(0.3 if ph != "haengt" else 0.1)
	_fov = lerpf(_fov, 9.0 if ph in ["rennt", "luft"] else 0.0, clampf(dt * 2.0, 0.0, 1.0))
	if _st_t <= 0.0 and ph in ["rennt", "luft"]:
		_st_t = 0.5 if handy() else 0.22
		staub(_punkt(maxf(front, 0.0), randf_range(-1.2, 1.2)), 1.4)
		steine(_punkt(s + randf_range(-3.0, 1.0), (1.0 if randf() < 0.5 else -1.0) * randf_range(1.6, 2.6)) + Vector3(0, 2.6, 0), Vector3.DOWN, 1.0)


func _ab(i: int) -> void:
	hat[i] = false
	var nd: Node3D = segs[i]
	if is_instance_valid(nd):
		nd.global_transform = _platz[i]
	faellt(nd, Vector3(randf_range(-0.6, 0.6), -0.8, randf_range(-0.6, 0.6)))
	var m := _punkt((i + 0.5) * seg)
	staub(m, 1.7)
	steine(m, Vector3.UP, 2.4)
	if i % 2 == 0 or i in [LUECKEN[0] - 1, LUECKEN[1] - 1]:
		kit.ton("einsturz")


# ---- jumping ----------------------------------------------------------------------------------------------------------------------
func _letzte_ab() -> float:
	return (n - LETZTE) * seg


func _sprung_pruefen(dt: float) -> void:
	var kante := ende_ab(s - 0.4)
	var bis := kante - s
	if kante < INF and bis < 6.5:
		var k := int(round(kante / seg))
		if not _gerufen.has(k):
			_gerufen[k] = true
			ruf("bruecke_luecke")
	if _puffer > 0.0 or kit.kinder and bis < 0.35 and v > 0.5:
		if kante < INF and bis < SPRUNG_AB:
			_puffer = -1.0
			_abspringen(kante)
			return
		if _puffer > 0.0 and (kante == INF or bis > SPRUNG_AB + 1.2):   # a jump for its own sake: short, on the spot of the way
			_puffer = -1.0
			_luft_start(maxf(v, 0.0) * 0.9, 3.4)
			return
	if not traegt(s):
		_coyote += dt
		if _coyote > COYOTE:
			_abgerutscht()
	else:
		_coyote = 0.0


func _abspringen(kante: float) -> void:
	_gesprungen += 1
	if kante >= _letzte_ab() - 0.1:                          # the last one: it falls short
		_phase("letzter")
		_von = kit.figur.pos()
		_luft_T = clampf(0.5 + 0.09 * (s_griff - s), 0.75, 1.0)
		kit.zeitlupe(0.45, 0.9)
		kit.ton("sprung")
		kit.figur.a.aktion("sprung", 0.4)
		return
	var ziel := gap_bis(kante) + 0.75                        # over it, whatever the distance
	var T := 2.0 * SPRUNG_VY / GRAV
	_luft_start(maxf((ziel - s) / T, v), SPRUNG_VY)


func _luft_start(vs: float, vy: float) -> void:
	_phase("luft")
	_vs = vs
	_vy = vy
	_luft_t = 0.0
	kit.ton("sprung")
	kit.figur.a.aktion("sprung", 0.4)


func _luft_bild() -> void:
	kit.figur.a.aktion("sprung", 0.3)
	var tl := maxf(0.0, (_vy + sqrt(maxf(0.0, _vy * _vy + 2.0 * GRAV * maxf(0.0, _y - hoch(s))))) / GRAV)
	_info = {"ts": t, "tl": tl, "lauf": _vs, "stein": false, "bein": -1}


func _fliegen(dt: float, e: Vector2) -> void:
	_vy -= GRAV * dt
	_y += _vy * dt
	s += _vs * dt
	q = clampf(q + e.x * QUER_V * 0.5 * dt, -BREIT, BREIT)
	var w := _punkt(s, q)
	if _y <= w.y and _vy < 0.0:
		if traegt(s):
			_y = w.y
			_info = {}
			_phase("rennt")
			_coyote = 0.0
			if ende_ab(s - 0.4) - s > SPRUNG_AB + 1.2:       # (pressed twice in the excitement: no second hop that eats the run-up)
				_puffer = -1.0
				_ruhe = NACH_LANDUNG
			v = minf(_vs, TEMPO)
			kit.figur.a.aktion("landung", 0.18, {"s": 0.4, "klein": false})
			kit.ton("landen")
			staub(w, 0.9)
			beben(0.45)
			if _gesprungen == 1:
				ruf("bruecke_weiter")
			elif _gesprungen == 2:
				ruf("bruecke_blinki")
			return
		if _y < w.y - 0.9:
			_abgerutscht()
			return
	figur_an(Vector3(w.x, _y, w.z), d, _vs, dt)
	_luft_bild()


func _abgerutscht() -> void:
	_info = {}
	_phase("faellt")
	_coyote = 0.0
	_vy = minf(_vy, 0.0)
	kit.ton("einsturz")
	ruf("bruecke_sturz")


func _haenge_punkt() -> Vector3:
	return griff + rechts(d) * clampf(q, -0.7, 0.7)


func _letzter_flug(dt: float) -> void:
	"""an arc that ends a little below the edge: the hands just reach it"""
	var g := _haenge_punkt()
	var x := clampf(t / _luft_T, 0.0, 1.0)
	var ziel := g - d * 0.28 - Vector3(0, 1.95, 0)
	var p := _von.lerp(ziel, x)
	var bogen := 0.5 * GRAV * _luft_T * _luft_T * x * (1.0 - x) * 0.62
	p.y = lerpf(_von.y, ziel.y, x) + bogen
	s = (p - a).dot(d)
	_y = p.y
	_vs = (s_griff - 0.3 - (_von - a).dot(d)) / _luft_T
	figur_an(p, d, 0.0, dt)
	kit.figur.a.aktion("sprung", 0.3)
	_info = {"ts": t, "tl": _luft_T - t, "lauf": _vs, "stein": false, "bein": -1, "blick": g}
	if x > 0.72:                                             # the arms go out for the edge
		_ik = {"h0": g - rechts(d) * 0.21, "h1": g + rechts(d) * 0.21}
	if x > 0.25:
		_kam_haengen()
	if x >= 1.0:
		_info = {}
		_ik = {}
		_phase("haengt")
		_rutsch = false
		_hand = 0.0
		kit.figur._haengen_start(g, g + d * 0.8, "rand")
		kit.ton("landen")
		beben(1.0)
		staub(g - Vector3(0, 0.4, 0), 1.2)
		steine(g, -d, 1.5)


# ---- the edge, the hand ---------------------------------------------------------------------------------------------------------------
func _kam_haengen() -> void:
	"""from beside over the gorge: the figure on the edge, Lia above, the last rocks falling"""
	var g := _haenge_punkt()
	var u := clampf(t / 5.0, 0.0, 1.0) if ph != "letzter" else 0.0
	kam_zu(g - d * lerpf(3.4, 2.4, u) + rechts(d) * lerpf(3.9, 3.0, u) + Vector3(0, lerpf(0.9, 1.3, u), 0), g + Vector3(0, -0.25, 0), 1.0, 56.0)


func _haengt(dt: float, _ein: Dictionary) -> void:
	var f = kit.figur
	_kam_haengen()
	_einsturz(dt)
	_lia_am_rand(dt)
	var hat_hand := _hand >= 1.0
	if str(f.zustand) == "klettern":
		frei = true                                          # (kit_figur.gd ends the climb on «boden»)
		_phase("hoch")
		return
	f.t = minf(float(f.t), 1.0)                              # (nobody lets go here: Lia is there)
	if t > 0.7 and not _rutsch:                              # one hand slips
		_rutsch = true
		f.hoch = maxf(0.0, float(f.hoch) - 0.3)
		kit.ton("greifen")
		beben(0.5)
		steine(_haenge_punkt(), -d, 1.2)
		ruf("bruecke_hand")
	if hat_hand:
		f.hoch = float(f.hoch) + ZIEHT * dt + 0.12 * dt      # she pulls: it goes up, faster when one helps
	else:
		f.hoch = minf(float(f.hoch), 0.55)


func _lia_am_rand(dt: float) -> void:
	"""Lia runs to the edge, kneels, takes the arm"""
	if not lia_ok():
		_hand = minf(1.0, _hand + dt / HAND_S) if t > 0.7 else 0.0
		return
	var L_ = r.lia
	if L_.beschaeftigt() and not _lia_ist_da():
		if t < 2.0:
			return
		L_._abbrechen()
	elif L_.beschaeftigt():
		L_._abbrechen()
	var g := _haenge_punkt()
	var z := g + d * 0.32 + rechts(d) * 0.3
	z.y = maxf(boden(z), griff.y)                         # (the ground of the game falls away before the edge one sees)
	var p: Vector3 = L_.a.global_position
	if ph == "hoch":                                         # room for the one who comes up
		var weg := g + d * 1.7 + rechts(d) * 0.85
		weg.y = maxf(boden(weg), griff.y)
		z = z.lerp(weg, smoothstep(0.2, 1.0, t))
	if flach(z - p).length() > 7.0:
		p = z + d * 5.0
	var m := p.move_toward(z, LIA_V * dt)
	m.y = maxf(boden(m), griff.y) if flach(m - g).length() < 1.6 else boden(m)
	var da := flach(z - m).length() < 0.08
	lia_an(m, -d - rechts(d) * 0.15 if da else z - m, 0.0 if da else 3.5, dt)
	if da and t > 0.9 or _hand > 0.0:
		_hand = minf(1.0, _hand + dt / 0.6)
	if da:
		L_.gebueckt(L_.a, _hand if ph == "haengt" else 1.0 - smoothstep(0.3, 1.0, t))


func _spaet(_dt: float) -> void:
	if ph != "haengt" and ph != "hoch" or not lia_ok() or _hand <= 0.0 or ph == "hoch" and t > 0.8:
		return
	var L_ = r.lia.a
	if L_.anim == null or kit.figur.a.arms.size() < 2:
		return
	# on one knee: the body down, the right knee and the left foot on the ground (bent down on both feet the hands were too high)
	var kn := _hand * (1.0 if ph == "haengt" else 1.0 - smoothstep(0.3, 0.8, t))
	L_.anim._add(L_.body_root, ^"position:y", -KNIE_TIEF * float(L_.body_root.scale.y) * kn)
	L_.anim._add(L_.torso, ^"rotation:x", -0.45 * kn)        # and further over the edge
	var g := _haenge_punkt() + rechts(d) * 0.21
	var p: Vector3 = L_.global_position
	var vor := Vector3(-sin(float(L_.heading)), 0, -cos(float(L_.heading)))
	var re := rechts(vor)
	var ik := {"f0": [p + vor * 0.26 - re * 0.13, kn],
		"k1": [p + vor * 0.02 + re * 0.12 + Vector3(0, 0.06, 0), kn, p - vor * 0.38 + re * 0.12 + Vector3(0, 0.06, 0)]}
	if ph == "hoch":                                         # up again, backwards: on both feet
		ik = {"f0": [p + vor * 0.16 - re * 0.12, 1.0], "f1": [p - vor * 0.12 + re * 0.12, 1.0]}
	# her hands on the arm of the figure
	var arm := g
	var fig = kit.figur.a.fig                                # (her real hand, where the bones are)
	if fig != null and fig.get("skel") != null and fig._bi.has("hand_r") and (ph == "haengt" or t < 0.35):
		arm = fig.skel.global_transform * fig.skel.get_bone_global_pose(fig._bi["hand_r"]).origin
	for i in range(2):
		var zi := arm + rechts(d) * (-0.03 if i == 0 else 0.05) + Vector3(0, 0.05 * i, 0)
		var dd: float = (L_.arms[i][0] as Node3D).global_position.distance_to(zi)
		ik["h%d" % i] = [zi, (1.0 - smoothstep(0.8, 1.25, dd)) * _hand]
	_hand_ab = r.lia.glieder(L_, ik)


func _gerettet() -> void:
	var w: Vector3 = kit.figur.pos()
	if str(kit.figur.zustand) != "boden" or (w - a).dot(d) < s_griff:
		_lassen(w3(tal(griff + d * 0.6)), d)
	ruf("bruecke_oben")
	_fertig()


func _fertig() -> void:
	an = false
	frei = false
	for i in range(n):
		if hat[i]:
			_ab(i)
	_regie_zurueck()
	if lia_ok():
		lia_frei(r.lia.pos())
	if hund_da():
		maggie_frei(neben(w3(tal(griff + d * 2.2)), 0.9))
	kit.musik("entdeckung")
	r.fertig(id)


func _weg() -> void:
	"""back into the valley before it began: the others wait over there, the bridge stands"""
	an = false
	_regie_zurueck()
	_lassen(_punkt(s, q), -d)


func sofort() -> void:
	_masse()
	an = false
	_blende = -1.0
	_haltung_weg()
	kit.regie.zeitlupe_aus()
	_regie_zurueck()
	_zug.clear()
	for i in range(n):
		if hat[i]:
			hat[i] = false
			faellt(segs[i])
	for e in _fall:
		e["t"] = FALL_WEG + 1.0
		(e["n"] as Node3D).visible = false
	_lassen(w3(tal(b + d * 0.4)), d)
	maggie_frei(neben(kit.figur.pos()))
	kit.musik("explore")


func zurueck() -> void:
	"""before the bridge again: it stands, Lia and Maggie are over already"""
	_haltung_weg()
	_regie_zurueck()
	_alles_steht()
	_blende = -1.0
	s = -2.0
	q = 0.0
	v = 0.0
	_y = _punkt(s).y
	_von = _punkt(s)
	_nehmen()
	figur_an(_von, d, 0.0, 10.0)
	kit.regie.hinter_figur()
	kit.regie.yaw = atan2(-d.x, -d.z)
	an = true
	_phase("hinaus")
	kit.musik("spannung")


func abbrechen() -> void:
	super()
	frei = false
	kit.regie.zeitlupe_aus()
	if not segs.is_empty():
		_alles_steht()


func info() -> Dictionary:
	var o := super()
	o.merge({"s": snappedf(s, 0.01), "L": snappedf(L, 0.1), "v": snappedf(v, 0.1), "front": snappedf(front, 0.1), "spruenge": _gesprungen,
		"kante": snappedf(minf(ende_ab(s - 0.4), 999.0), 0.01), "hand": snappedf(_hand, 0.01), "steht": hat.count(true)})
	return o
