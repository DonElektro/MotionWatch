extends RefCounted
## Roboter-Labor, Wanderwagen: Robi geht an der Deichsel statt der Figur (freigegeben, Nr. robi-3 Punkt 5 und robi-6). Auswahl «Wer
## zieht» im Bedienfeld des Wagens (roboter_fahrzeug_wagen_seiten.gd), ab Werk die Figur.
##
## Echte Physik, ohne unsichtbare Kraft: ein ganzer Robi (roboter_robi_modell.gd, eigene Körper, 88 kg, 26 Antriebe) hält sich mit
## seiner eigenen Regelung (roboter_robi_bewegung.gd) im Gleichgewicht. Die Kugel der Deichsel hängt an einem Punkt an seinem Becken
## (Hüftgurt) oder am Rumpf (Rucksack). Die Feder mit Dämpfer der Deichsel (roboter_fahrzeug_wagen.gd _deichsel_step) gibt ihre Kraft
## auf den Wagen und gegengleich auf Robi, beide am gleichen Punkt (deichsel_kraft: die EINZIGE Kraft, die hier auf ihn gegeben wird).
##
## Wie er den Zug ausgleicht: er kennt die gemessene Deichselkraft F (Kraftsensor in der Deichsel, geglättet). Sein Schwerpunkt wird für die
## Rechnung um «versatz» verschoben: so weit müsste er sich nach vorne lehnen, damit das Kippmoment von F weg ist (Sicht.com). Und die
## Füsse geben am Boden die Gegenkraft −F dazu (Gang._momente). Damit gilt für ihn genau das gleiche Gesetz wie ohne Wagen,
##   M · ẍ = (c − versatz − p) · Gewicht / Höhe
## und Gang, Schritte, Fangpunkt rechnen unverändert weiter. Ohne Wagen ist F = 0: dann ist alles wie in roboter_robi_bewegung.gd.
##
## Loslassen, Sturz: w.loslassen() (Motoren aus, der Wagen bremst sanft). Er steht auf (roboter_robi_aufstehen.gd) und bleibt dort.
## Ankuppeln: er geht zur Kugel zurück, wenn nötig um den Wagen herum, dann zieht ein Seil am Gurt die Kugel herauf (Kraft auf beide gegengleich).
## Kein Rennen, keine Sprünge am Wagen. Alles in den Massen des kleinen Wagens; 2 × / 4 ×: Sicht (wie roboter_robi_masse.gd).

const MODELL = preload("res://scripts/roboter_robi_modell.gd")
const BEWEGUNG = preload("res://scripts/roboter_robi_bewegung.gd")
const MASSE = preload("res://scripts/roboter_robi_masse.gd")
const AUFSTEHEN = preload("res://scripts/roboter_robi_aufstehen.gd")
const WEG_S := 40.0                    # s: so lange sucht er den Weg zur Deichsel
const NEBEN := 0.95                    # m: so weit neben der Mitte des Wagens geht er an ihm vorbei
const TICKS := 120                     # Schritte / s, die sein Gleichgewicht braucht (Lite hat sonst 60)
const V_VOR := 0.85                    # m/s höchstens (ohne Wagen 1.0): schneller schaukeln sich Wagen und Schritte auf
const V_ZURUECK := 0.5
const ZUG_MAX := 260.0                 # N im Mittel eines Doppelschritts: mehr zieht oder hält er nicht (die Figur 300)
const LANGSAM := [50.0, 130.0]         # N: zwischen diesen Kräften geht er von V_VOR auf V_UNEBEN zurück
const V_UNEBEN := 0.45                 # m/s: vor Rampen, Kuppen und Stufen, mit viel Zug, in engen Kurven
const WEITSICHT := 3.0                 # m
const HALT_VOR := 1.7                  # m: so weit vor einer Kante oder Wand beginnt er anzuhalten
const KURVE := 0.6                     # rad/s: so eng dreht er noch, dann mit V_UNEBEN
const HAENGT_S := 0.6                  # s: so lange zieht er an einem Wagen, der nicht folgt, dann bleibt er stehen
const TAU_HANG := 0.15                 # s: Neigung des Wagens
const TAU_F := 0.05                    # s: letzte Glättung
const IM_ROBI := 1.0 / 30.0            # 1/kg: so leicht gibt er an der Kupplung nach (für die Feder der Deichsel, sie rechnet implizit)
const LIEGT_S := 0.6                   # s nach dem Sturz, dann steht er auf
const SEIL_V := 0.25                   # m/s: so schnell zieht das Seil die Kugel zum Gurt


class Sicht extends MASSE:
	## das Modell, wie es die Regelung sieht: durch die Grösse geteilt und um «versatz» zurück (der Zug der Deichsel)
	var versatz := Vector3.ZERO

	func com() -> Vector3:
		return super.com() - versatz


class Gang extends BEWEGUNG:
	## die Regelung von Robi, dazu die Gegenkraft der Füsse zur Deichsel
	var kraft := Vector3.ZERO              # N, geglättet: die Deichsel auf Robi
	var _last := {-1: 0.0, 1: 0.0}

	func _standbeine(c: Vector3, v: Vector3, xi: Vector3, p_soll: Vector3, xi_soll: Vector3, last: Dictionary, P: Transform3D, H: Basis) -> void:
		_last = last                                           # (the share is still changed in there while he stands)
		super._standbeine(c, v, xi, p_soll, xi_soll, last, P, H)

	func _momente(s: int, f: Vector3, wo: Vector3, my: float) -> void:
		super._momente(s, f - kraft * float(_last[s]), wo, my)

	func _drall(c: Vector3, v: Vector3, dt: float) -> void:
		super._drall(c + m.versatz, v, dt)


var w                                  # roboter_fahrzeug_wagen.gd
var m                                  # roboter_robi_modell.gd
var sicht: Sicht
var gang: Gang
var auf = null                         # roboter_robi_aufstehen.gd, solange er aufsteht
var zustand := "steht"                 # steht | zieht | liegt | steht_auf | kommt (zur Deichsel) | bleibt_liegen
var stuerze := 0
var f_robi := Vector3.ZERO             # N: Deichsel auf Robi, dieser Schritt (Prüfung: = − f_wagen)
var f_wagen := Vector3.ZERO
var _t := 0.0
var _hang := Vector3.ZERO              # N: der Teil der Deichselkraft, den die Neigung des Wagens schon jetzt sagt
var _puffer: Array = []                # die übrige Kraft der letzten zwei Schritte
var _summe := Vector3.ZERO
var _nr := 0
var haengt := 0.0                      # ≠ 0: der Wagen folgt nicht (Vorzeichen = Richtung), er wartet auf einen anderen Befehl
var halt := ""                         # Kante, Wand oder hoher Absatz: darum geht er nicht weiter vorwärts
var _halt_yaw := 0.0
var kein_weg := false                  # er kam nicht bis zur Deichsel
var _will := false                     # ankuppeln, sobald er steht
var _da := false                       # er steht vor der Kugel
var _weg_t := 0.0
var _haengt_t := 0.0
var _v_mittel := 0.0
var _seil := Vector3.ZERO              # so weit ist die Kugel noch vom Gurt weg (Ankuppeln)
var _seil_t := 0.0
var _seil_bild: MeshInstance3D
var _neu := 3                          # so viele Schritte lang wird der Boden unter ihm neu gesucht


func _init(wagen) -> void:
	w = wagen


# ---- aufbauen und hinstellen --------------------------------------------------------------------------------------------------
func bauen() -> void:
	m = MODELL.new()
	m.name = "robi"
	m.space_rid = w.space_rid
	m.set_groesse(w.groesse)
	w.add_child(m)
	m.build(w.root_xf)
	m.set_power(w.power)
	sicht = Sicht.new(m)
	gang = Gang.new(sicht)
	m.tree_exiting.connect(_weg)
	_kupplung_bild()
	if Engine.physics_ticks_per_second < TICKS:
		Engine.physics_ticks_per_second = TICKS
	MODELL.raum_werte(w.space_rid, float(w.groesse))


func _kupplung_bild() -> void:
	"""nur Bild: Bügel mit Kugelpfanne an Gurt oder Rucksack, dazu das Seil fürs Ankuppeln"""
	var hier := Node3D.new()
	hier.name = "kupplung"
	hier.scale = Vector3.ONE * float(m.g)
	(m.bodies[_teil()]["rb"] as Node3D).add_child(hier)
	var p := _punkt()
	var ab := -0.10 if _teil() == m.becken else -0.30          # begins inside the pelvis / the rucksack
	var stahl: Material = w._mat(Color("#8a8d92"), 0.4, 0.5)
	w._kasten(hier, Vector3(ab - p.x - 0.03, 0.03, 0.05), Vector3((ab + p.x + 0.03) * 0.5, p.y, 0), stahl)
	for z in [-1.0, 1.0]:                                      # the fork on both sides of the ball
		w._kasten(hier, Vector3(0.06, 0.03, 0.008), Vector3(p.x + 0.01, p.y, z * 0.038), stahl)
	w._kasten(hier, Vector3(0.012, 0.03, 0.084), Vector3(p.x + 0.044, p.y, 0), stahl)
	_seil_bild = w._zyl(w, 0.006, 1.0, Transform3D(), w._mat(Color("#ef9f27")))
	_seil_bild.name = "seil"
	_seil_bild.visible = false


func _seil_zeichnen() -> void:
	_seil_bild.visible = _seil.length() > 0.05
	if _seil_bild.visible:
		var a := kupplung() * float(m.g)
		var y: Vector3 = (w._xf() * w.kup_lokal()) * float(m.g) - a
		var q := y.normalized()
		var x := q.cross(Vector3(0.0, 0.1, 1.0)).normalized()
		var B := Basis(x * float(m.g), y, x.cross(q) * float(m.g))
		_seil_bild.global_transform = Transform3D(B, a + y * 0.5)


func _weg() -> void:
	"""the bodies go: an unfinished attempt to get up must not touch them any more"""
	if auf != null:
		auf._drosseln(false)
		auf = null


func hinstellen(kugel: Vector3, yaw: float) -> void:
	"""aufrecht vor den Wagen, der Gurt genau dort, wo die Kugel ist (Welt, Masse des kleinen Wagens)"""
	_weg()
	var vor := Vector3(cos(yaw), 0, -sin(yaw))
	var o: Vector3 = kugel + vor * w.kup_hinten()
	o.y -= w.kup_h()
	_stelle(Transform3D(Basis(Vector3.UP, yaw), o))
	_neu = 3


func _stelle(xf: Transform3D) -> void:
	sicht.root_xf = xf
	sicht.versatz = Vector3.ZERO
	gang.kraft = Vector3.ZERO
	_hang = Vector3.ZERO
	_puffer = []
	_summe = Vector3.ZERO
	gang.stell_auf()
	f_robi = Vector3.ZERO
	f_wagen = Vector3.ZERO
	_seil = Vector3.ZERO
	haengt = 0.0
	halt = ""
	_haengt_t = 0.0
	kein_weg = false
	_will = false
	zustand = "steht"


# ---- wo er ist ----------------------------------------------------------------------------------------------------------------
func _teil() -> int:
	return m.rumpf if float(w.bp["kupplung"]) >= 0.5 else m.becken


func _punkt() -> Vector3:
	"""die Kupplung im Rahmen des Teils, an dem sie sitzt: im Stand auf der Höhe der Kugel"""
	var h: float = sicht.u("oberschenkel") + sicht.u("unterschenkel") - 0.035 + sicht.u("fuss_hoehe") + sicht.u("becken_hoehe") * 0.35
	if float(w.bp["kupplung"]) >= 0.5:
		h += sicht.u("becken_hoehe")
	return Vector3(-w.kup_hinten(), w.kup_h() - h, 0)


func kupplung() -> Vector3:
	return sicht.frame_of(_teil()) * _punkt()


func kupplung_v() -> Vector3:
	var bi := _teil()
	return sicht.tempo_von(bi) + sicht.dreh_von(bi).cross(kupplung() - sicht.mitte_von(bi))


func haken() -> Vector3:
	"""wohin die Deichsel die Kugel zieht: die Kupplung; beim Ankuppeln das Ende des Seils, das kürzer wird"""
	return kupplung() + _seil


func haken_v() -> Vector3:
	var v := kupplung_v()
	if _seil == Vector3.ZERO:
		return v
	if _seil.y == 0.0:                                         # the last bit sideways
		return v - _seil.normalized() * SEIL_V * 0.5
	var x: Transform3D = w._xf()                               # a rope that hangs down: it only lifts, the ball swings freely under it
	var vk: Vector3 = w._v() + (w._om() as Vector3).cross(x * w.kup_lokal() - x * w.com_lokal)
	return Vector3(vk.x, v.y - signf(_seil.y) * SEIL_V, vk.z)


func _seil_kuerzen(dt: float) -> void:
	"""zuerst hinauf (der Wagen steht auf den Bremsen, die Kugel geht im Bogen nach hinten: er geht mit), dann heran"""
	if _seil == Vector3.ZERO:
		return
	_seil_t += dt
	if _seil.y != 0.0:
		var k: Vector3 = w._xf() * w.kup_lokal() - kupplung()
		_seil = Vector3(k.x, move_toward(_seil.y, 0.0, SEIL_V * dt), k.z)
		if _seil.y == 0.0 and Vector2(k.x, k.z).length() > 0.05 and _seil_t < 8.0:
			_seil.y = signf(k.y) * 0.0001                          # up, but he does not stand right yet
	else:
		_seil = _seil.move_toward(Vector3.ZERO, SEIL_V * 0.5 * dt)
	w.huefte_h = w.kup_h() - (0.0 if _seil == Vector3.ZERO else 0.03 + absf(_seil.y))


func yaw() -> float:
	var x: Vector3 = sicht.frame_of(m.becken).basis.x
	return atan2(-x.z, x.x)


func _melden() -> void:
	"""was der Wagen über seine «Figur» wissen will"""
	var a := gang.sohle(-1)
	var b := gang.sohle(1)
	w.fig_pos = (a + b) * 0.5
	if zustand in ["liegt", "steht_auf", "bleibt_liegen"]:
		var c: Vector3 = sicht.com()
		w.fig_pos = Vector3(c.x, minf(a.y, b.y), c.z)
		if c.y < w._xf().origin.y - 6.0 and zustand != "bleibt_liegen":      # over the edge of the floor: nobody gets up down there
			auf = null
			zustand = "bleibt_liegen"
	w.fig_yaw = yaw()
	w.fig_v = lerpf(w.fig_v, (sicht.com_tempo() as Vector3).dot(w._vor()), 0.05)
	w.fig_wz = gang.ist_v.y


# ---- jeden Physik-Schritt --------------------------------------------------------------------------------------------------------
func schritt(dt: float) -> void:
	"""vor der Deichsel: Befehl -> Gleichgewicht -> Antriebe"""
	if m.power != w.power:
		m.set_power(w.power)
	if _neu > 0:
		_neu -= 1
		_boden_suchen()
	_kraft_kennen(dt)
	_t += dt
	if w.angekuppelt:
		_seil_kuerzen(dt)
	if _will and zustand == "steht":
		_will = false
		_da = false
		_weg_t = 0.0
		zustand = "kommt"
	match zustand:
		"steht", "zieht", "kommt":
			var v := _befehl(dt)
			_nr += 1
			if _nr % 12 == 0 and v.x > 0.05 and zustand == "zieht":
				_vorausschauen()
			gang.gehen = v != Vector3.ZERO
			gang.soll_v = v
			gang.step(dt)
			if gang.umgefallen:
				_sturz()
		"liegt":
			if _t > LIEGT_S:
				auf = AUFSTEHEN.new(sicht)
				auf.start()
				zustand = "steht_auf"
		"steht_auf":
			auf.step(dt)
			if auf.fertig and auf.uebergib(gang):
				auf = null
				zustand = "steht"
			elif auf.gescheitert:
				auf = null
				zustand = "bleibt_liegen"
	m.step(dt / float(w.zeit()))
	_seil_zeichnen()
	_melden()


func _weg_zur_deichsel(dt: float) -> Vector3:
	"""zu Fuss zur Kugel zurück, um den Wagen herum; steht er richtig davor, zieht das Seil die Kugel herauf"""
	_weg_t += dt
	if w.angekuppelt or w.gekippt or _weg_t > WEG_S:
		zustand = "steht"
		kein_weg = not w.angekuppelt
		return Vector3.ZERO
	var x: Transform3D = w._xf()
	var k: Vector3 = x * w.kup_lokal()
	var vor := Vector3(x.basis.x.x, 0, x.basis.x.z).normalized()
	var quer := vor.cross(Vector3.UP)
	var p: Vector3 = w.fig_pos
	var a := (p - k).dot(vor)                                # ahead of the ball, to its right
	var q := (p - k).dot(quer)
	var s := 1.0 if q >= 0.0 else -1.0
	var hin: Vector3 = k + vor * float(w.kup_hinten())
	var nah := a > 0.0 or a > -0.6 and absf(q) < 0.45         # (let go: the ball sinks and comes a little forward under him)
	if not nah:                                                # beside or behind: first away from the wagon, then forward past it
		hin = k + quer * s * NEBEN + vor * (0.4 if absf(q) > NEBEN - 0.2 else a)
	var weg: Vector3 = hin - p
	weg.y = 0.0
	var blick := atan2(-vor.z, vor.x)
	if weg.length() > 0.8:
		blick = atan2(-weg.z, weg.x)
	var dreh := wrapf(blick - gang.yaw, -PI, PI)
	if nah and weg.length() < 0.06 and absf(dreh) < 0.1 or _da:
		_da = true
		if gang.phase == "stand" and gang.t > 0.4:
			_seil = k - kupplung()
			_seil_t = 0.0
			w.angekuppelt = true
			w._rest = 0.0
			_seil_kuerzen(0.0)
			zustand = "steht"
		return Vector3.ZERO
	var v: Vector3 = Basis(Vector3.UP, -gang.yaw) * weg * 0.8
	var frei := clampf(1.5 - absf(dreh) * 1.5, 0.0, 1.0) if weg.length() > 0.8 else 1.0      # turn first, then walk
	return Vector3(clampf(v.x, -0.35, 0.6) * frei, clampf(dreh * 1.5, -0.6, 0.6), clampf(v.z, -0.25, 0.25) * frei)


func _befehl(dt: float) -> Vector3:
	"""(vor, drehen, seitwärts): the same rules as for the figure (roboter_fahrzeug_wagen.gd _figur_step), slower"""
	if zustand == "kommt" and not w.hold:
		return _weg_zur_deichsel(dt)
	if w.angekuppelt and _seil != Vector3.ZERO and not w.hold:      # back under the ball
		var e: Vector3 = Basis(Vector3.UP, -gang.yaw) * _seil * 1.5
		e.y = 0.0
		return e.limit_length(0.2) if e.length() > 0.05 else Vector3.ZERO
	if not w.angekuppelt or w.wird_angehoben() or w.hold:
		return Vector3.ZERO
	var vt := clampf(w.geh_v, -V_ZURUECK, V_VOR)
	var wt: float = w.geh_wz
	var z: float = -gang.kraft.dot(w._vor())                 # N, mean of the last steps: + he pulls, − it pushes him
	var v_last := lerpf(V_VOR, V_UNEBEN, clampf((absf(z) - LANGSAM[0]) / (LANGSAM[1] - LANGSAM[0]), 0.0, 1.0))
	var v_kurve := lerpf(V_VOR, V_UNEBEN, clampf(absf(wt) / KURVE, 0.0, 1.0))
	vt = clampf(vt, -minf(v_last, v_kurve), minf(v_last, v_kurve))
	vt *= clampf((ZUG_MAX - (z if vt > 0.0 else -z)) / 40.0, 0.0, 1.0)
	# the wagon does not follow (a step, a wall): he stops instead of pulling until he falls
	_v_mittel = lerpf(_v_mittel, w.tempo, dt / (0.3 + dt))
	_haengt_t = _haengt_t + dt if absf(gang.ist_v.x) > 0.1 and absf(_v_mittel) < 0.08 and z * vt > 0.0 and absf(z) > 60.0 else maxf(0.0, _haengt_t - dt)
	if _haengt_t > HAENGT_S:
		haengt = signf(vt)
		_haengt_t = 0.0
	if haengt != 0.0 and w.geh_v * haengt <= 0.02:
		haengt = 0.0                                           # another command: he tries again
	if haengt != 0.0:
		vt = -haengt * 0.2 if z * haengt > 40.0 else 0.0       # … and steps back until the drawbar is loose
		wt = 0.0
	if halt != "" and (w.geh_v <= 0.02 or absf(wrapf(gang.yaw - _halt_yaw, -PI, PI)) > 0.5):
		halt = ""                                              # sent back or turned away: he looks again
	if halt != "":
		vt = minf(vt, 0.0)
	var kn: float = w.knick()
	if absf(kn) > w.KNICK_MAX and wt * kn > 0.0:
		wt = 0.0
	if absf(kn) > w.KNICK_MAX and vt < 0.0:
		vt = 0.0
	zustand = "zieht" if absf(vt) > 0.02 or absf(wt) > 0.02 else "steht"
	return Vector3(vt, wt, 0) if zustand == "zieht" else Vector3.ZERO


func _kraft_kennen(dt: float) -> void:
	"""die gemessene Deichselkraft -> Gegenkraft der Füsse (gang.kraft) und Vorlage (sicht.versatz).
	Sie schwingt mit jedem Schritt um ±300 N, weil 105 kg an ihm hängen. Gleicht er das sofort aus, schaukelt es sich auf (gemessen:
	mit 0.1 s Glättung fällt er in der Ebene nach 5 bis 10 s, mit dem Mittel über einen Doppelschritt nicht). Darum das Mittel über einen Doppelschritt; nur
	was der Neigungsmesser des Wagens sagt (Anfang und Ende einer Rampe), weiss er sofort."""
	var f := f_robi if w.angekuppelt else Vector3.ZERO
	var fwd: Vector3 = w._xf().basis.x
	var hang: float = w._gew * fwd.y if w.angekuppelt and not w.wird_angehoben() else 0.0
	hang *= 1.0 - (w.hilfe_anteil() if hang > 0.0 else w.BREMS_ANTEIL)       # (that much is left for him)
	_hang = _hang.lerp(-fwd * hang, dt / (TAU_HANG + dt))
	f -= _hang
	_puffer.append(f)
	_summe += f
	var n := int((gang.T_ss + gang.T_ds) * 2.0 / dt)
	while _puffer.size() > n:
		_summe -= _puffer.pop_front()
	gang.kraft = gang.kraft.lerp(_summe / _puffer.size() + _hang, dt / (TAU_F + dt))
	# the tipping moment of the force about the point where his feet push = weight × lean
	var F := gang.kraft
	var k: Vector3 = w._xf() * w.kup_lokal()
	var weg: Vector3 = k - sicht.com()
	weg.y = k.y - gang._b
	sicht.versatz = -(Vector3(F.x, 0, F.z) * weg.y - Vector3(weg.x, 0, weg.z) * F.y) / (sicht.total_mass * sicht.schwere())


func deichsel_kraft(F: Vector3, wo: Vector3) -> void:
	"""die Kraft der Deichsel auf den Wagen, gegengleich auf Robi, am gleichen Punkt (Welt, Masse des kleinen Wagens)"""
	f_wagen = F
	f_robi = -F
	var rb: RigidBody3D = m.bodies[_teil()]["rb"]
	var gr := float(m.g)
	rb.apply_force(f_robi * pow(gr, 3.0), wo * gr - rb.global_position)


func _vorausschauen() -> void:
	"""vor einem Knick im Boden (Rampe, Kuppe, Stufe) wird er rechtzeitig langsamer: der Wagen schiebt sonst nach. Vor einer Kante, einem
	hohen Absatz oder einer Wand hält er früher an als ohne Wagen (HALT_VOR), denn 105 kg lassen sich nicht mit einem Schritt halten"""
	var vor := Vector3(cos(gang.yaw), 0, -sin(gang.yaw))
	var o: Vector3 = Vector3(w.fig_pos.x, gang._b, w.fig_pos.z)
	for h in [0.55, 1.2]:
		var wand: Dictionary = sicht.strahl(o + Vector3(0, h, 0), o + Vector3(0, h, 0) + vor * HALT_VOR)
		if not wand.is_empty() and (wand["normal"] as Vector3).y < 0.5:
			_stopp("Wand voraus")
			return
	var y: float = o.y
	var schlecht := 0
	for i in range(1, int(WEITSICHT / 0.15) + 1):
		var q: Vector3 = o + vor * (0.15 * i)
		var hit: Dictionary = sicht.strahl(Vector3(q.x, y + 0.6, q.z), Vector3(q.x, y - 0.6, q.z))
		var dy: float = -1.0 if hit.is_empty() else (hit["position"] as Vector3).y - y
		if absf(dy) > BEWEGUNG.STUFE_MAX:                          # (a gap of one ray is narrow: he steps over it, the wheels roll over it)
			schlecht += 1
			if schlecht >= 2:
				gang._langsam(V_UNEBEN)
				if 0.15 * (i - 1) < HALT_VOR:
					_stopp("Kante: weiter geht es mit dem Wagen nicht" if dy < 0.0 else "Hindernis zu hoch (%d cm)" % int(round(dy * 100.0)))
				return
			continue
		schlecht = 0
		y += dy
		if absf(y - o.y) > 0.03:
			gang._langsam(V_UNEBEN)


func _stopp(warum: String) -> void:
	halt = warum
	_halt_yaw = gang.yaw


func _boden_suchen() -> void:
	"""ein eben gebauter Hang ist erst im nächsten Schritt da: dann nochmals hinstellen, auf dem wirklichen Boden"""
	var x: Transform3D = sicht.root_xf
	var y := -INF
	for s in [-1, 1]:
		for dx in [-0.09, 0.0, 0.17]:
			var h = w._boden_unter(x * Vector3(dx, 0, s * 0.105), 0.6)
			if h != null:
				y = maxf(y, float(h))
	if y > -INF and absf(y - x.origin.y) > 0.002:
		var will := _will
		_stelle(Transform3D(x.basis, Vector3(x.origin.x, y, x.origin.z)))
		_will = will


func _sturz() -> void:
	stuerze += 1
	zustand = "liegt"
	_t = 0.0
	w.loslassen()


func ankuppeln() -> void:
	"""er geht hin, sobald er steht; kam er nicht mehr hoch, wird er neu davor gestellt (wie die Figur)"""
	kein_weg = false
	if zustand == "bleibt_liegen":
		var x: Transform3D = w._xf()
		_stelle(Transform3D(Basis(Vector3.UP, atan2(-x.basis.x.z, x.basis.x.x)), _vor_der_kugel()))
		_neu = 3
	_will = true


func _vor_der_kugel() -> Vector3:
	var x: Transform3D = w._xf()
	var o: Vector3 = x * w.kup_lokal() + Vector3(x.basis.x.x, 0, x.basis.x.z).normalized() * w.kup_hinten()
	var y = w._boden_unter(o, 0.6)
	return Vector3(o.x, float(y) if y != null else o.y, o.z)


func losgelassen() -> void:
	_will = false
	f_robi = Vector3.ZERO
	f_wagen = Vector3.ZERO
	_seil = Vector3.ZERO
	_hang = Vector3.ZERO                                       # nothing pulls any more
	_puffer = []
	_summe = Vector3.ZERO
	haengt = 0.0
	halt = ""
	if zustand == "zieht":
		zustand = "steht"


func grund() -> String:
	"""warum er von selbst stehen geblieben ist"""
	if kein_weg:
		return "Er kommt nicht zur Deichsel"
	return "Der Wagen hängt fest oder ist zu schwer" if haengt != 0.0 else halt if halt != "" else gang.grund


func info() -> Dictionary:
	return {"zustand": zustand, "stuerze": stuerze, "phase": str(auf.phase) if auf != null else gang.phase, "grund": grund(), "schritte": gang.schritte,
			"vorlage": snappedf(sicht.versatz.dot(w._vor()), 0.001), "tempo_max": V_VOR, "tempo_zurueck": V_ZURUECK}
