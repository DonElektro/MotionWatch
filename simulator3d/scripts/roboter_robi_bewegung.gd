extends RefCounted
## Roboter-Labor «Robi»: Gleichgewicht, Stehen, Gehen (roboter_robi_modell.gd, freigegeben, Nr. robi-1). Alles in Metern.
##
## Bedienen: _init(modell), stell_auf(), dann jeden Physik-Schritt step(dt) VOR modell.step(dt). gehen (an / aus), soll_v (x vor
## −0.5 … 1.0 und z rechts ±0.35 m/s, y drehen ±0.8 rad/s), das Tempo führt er selbst weich nach (ist_v). Lesen: phase, schritte,
## sohle(s), umgefallen, grund (warum er von selbst stehen geblieben ist, sonst ""). Nach einem Sturz (umgefallen) rechnet er nichts
## mehr und die Beine sind kraftlos; ein anderes Modul stellt ihn auf, dann uebernimm(): er macht aus der Haltung weiter, in der er steht.
##
## Wie er das Gleichgewicht hält (jeden Physik-Schritt neu, aus Schwerpunkt c und seinem Tempo v):
##   · Fangpunkt ξ = c + v / ω, ω = √(g / h): dort müsste er hintreten, um stehen zu bleiben.
##   · Druckpunkt p unter den Füssen: p = p_soll + K · (ξ − ξ_soll), nie ausserhalb der Sohlen. Er schiebt den Schwerpunkt.
##   · Daraus die Bodenkraft f (Gewicht, Höhe halten, schieben) und ein Moment, das den Rumpf aufrecht hält (samt dem Drall, den
##     Beine und Arme gerade brauchen). Die Antriebe des Standbeins geben genau die Momente, die diese Kraft am Fuss ergeben;
##     stehen beide Füsse, teilen sie sich die Last.
##   · Gehen: der nächste Tritt liegt dort, wo der Fangpunkt beim Aufsetzen sein wird (minus Abstand für das gewünschte Tempo).
##     Aus jedem Schritt lernt er zwei kleine Korrekturen: Trittstelle (_v_korr) und Tempo (_v_zus).
##   · Stoss: der Tritt wandert mit dem Fangpunkt mit - das ist der Ausfallschritt. Läuft der Fangpunkt davon, setzt er den Fuss
##     früher auf; geht es über das Standbein hinaus, stellt er den anderen Fuss sofort ab und tritt mit dem Standbein nach aussen.
##   · Boden: Strahlen unter jeder Trittstelle (_platz) geben Höhe, Neigung und welcher Teil der Sohle aufliegt; er sucht bis 16 cm
##     davor und dahinter die beste Stelle. Einmal pro Schritt schaut er 1.2 m voraus (_schau), passt die Schrittlänge an Kanten an,
##     wird langsamer oder bleibt stehen (Lücke über rund 22 cm, Stufe über 13 cm, Balken, dickes Rohr) und sagt in «grund», warum.

const G := 9.81
const ZEIT := 1.0 / 120.0
# Gang (bei 0 und bei vollem Tempo)
const SS := [0.55, 0.42]               # s auf einem Bein
const DS := [0.12, 0.10]               # s auf beiden
const WEITE := 0.21                    # Abstand der Füsse
const HUB := 0.06                      # so hoch hebt er den Fuss über das Höchste auf dem Weg
const TIEFER := 0.045                  # so viel tiefer geht er bei 1 m/s (die Beine reichen weiter)
const ARM := 0.7                       # Armschwung je Grad Beinschere
# Regler
const K_XI := 1.9                      # Fangpunkt -> Druckpunkt
const K_AUF := 700.0                   # Rumpf aufrichten: Nm je rad
const D_AUF := 120.0                   # … und Nm je rad/s
const VORHALT_DS := 80.0               # Nm je m/s: der nächste Beinschwung drückt den Rumpf nach vorne, er lehnt sich vorher dagegen
const VORHALT_SS := 200.0
const LERN_TRITT := 0.3
const LERN_TEMPO := 0.15
const EILE_MAX := 2.5                  # so viel schneller setzt er den Fuss im Notfall
const AUS_DS := 0.03                   # m: Fangpunkt so weit ausserhalb des neuen Standbeins -> zurück aufs andere
const AUS_SS := 0.08                   # m: ebenso im Schwung -> Fuss sofort ab
const REIB_STAND := 20.0               # Nm Haltebremse der Beingelenke im Stand (sonst kippelt der Fuss 30-mal pro s von Kante zu Kante)
const REIB_GANG := 3.0
const K_INNEN := 1500.0                # N/m: Füsse im Stand auf Abstand halten
# Boden
const RATE_V := 0.45                   # m/s²: so schnell ändert er sein Tempo
const STUFE_MAX := 0.13                # m: höher oder tiefer als das steigt er nicht mit einem Schritt
const UEBER_MAX := 0.15                # m: höher hebt er den Fuss nicht über ein Hindernis
const L_WEIT := 0.39                   # m: ebenso, wenn dazwischen gar kein Boden ist (Lücke von rund 22 cm)
const V_KANTE := 0.2                   # m/s: so geht er an eine Kante heran, vor der er stehen bleibt
const S_WEIT := 0.42                   # m: weiter als so tritt er nicht über eine Lücke (von Fussmitte zu Fussmitte)
const STEIG_MAX := 0.08                # m: höher steigt er nicht über etwas Schmales (Rohr), das er nicht betreten kann
const NEIGUNG_MAX := 0.42              # Steigung, die er noch geht (23°)
const VERSATZ := [0.0, -0.04, 0.04, -0.08, 0.08, -0.12, 0.12, -0.16, 0.16]
const V_RAUH := 0.45                   # m/s auf unebenem Boden
const HALTUNG := {"skl": 0.0, "skr": 0.0, "sxl": 8.0, "sxr": 8.0, "szl": 0.0, "szr": 0.0, "ell": 18.0, "elr": 18.0, "hdl": 0.0, "hdr": 0.0,
		"tz": 0.0, "tk": 0.0, "ay": 0.0, "ah": 0.0}
var m                                  # roboter_robi_modell.gd
var gehen := false
var soll_v := Vector3.ZERO             # x vor, z rechts (m/s), y drehen (rad/s, + = links)
var ist_v := Vector3.ZERO              # soll_v, weich nachgeführt
var hoehe := 0.985                     # Schwerpunkt über dem Boden (aus dem Stand gemessen)
var T_ss := 0.55
var T_ds := 0.12
var phase := "stand"                   # stand | ds | ss
var t := 0.0
var stand_s := 1                       # Standbein (bei «ds»: das Bein, das die Last übernimmt)
var yaw := 0.0                         # Blickrichtung (Soll)
var schwung := {}                      # Schwungbein: Start, Boden am Ziel, Notfall («ab» sofort absetzen, «um» Bein gewechselt)
var ziel := Vector3.ZERO
var info := {}
var umgefallen := false
var schritte := 0
var _eilt := 0.0                       # largest hurry in this step
var nachgeben := 0.4                   # gestossen: so viel vom Aufrichten des Rumpfs opfert er fürs Auffangen (0 … 1)
var tempo_x := 0.0                     # 0 … 1: how fast forward / back
var _L_alt := Vector3.ZERO
var _L_da := false
var _dL := Vector3.ZERO                # change of the angular momentum of legs and arms
var _L_auf := {-1: Vector3.ZERO, 1: Vector3.ZERO}      # angular momentum of the limbs at touch-down (per standing leg)
var _h := 0.985                        # wanted height now
var _v_korr := Vector3.ZERO            # learned: shift of the foothold
var _by := {-1: 0.0, 1: 0.0}           # height of the ground under each foot
var _bn := {-1: Vector3.UP, 1: Vector3.UP}             # and its normal
var _auflage := {-1: Vector2(-0.13, 0.13), 1: Vector2(-0.13, 0.13)}
var _b := 0.0                          # ground level that carries him (follows the steps smoothly)
var _b_v := 0.0
var _v_rauh := V_RAUH
var _plan := -1.0                      # length of the present step if the ground asks for a certain one (−1: free)
var _letzt := 0.0
var _hoehe_davor := 0.0
var _abstand := Vector3.INF            # from foot to foot when he came to rest (heading frame)
var _mi := Vector3.ZERO                # standing: slow part of the uprighting moment …
var _v_zus := Vector3.ZERO             # learned: extra speed, so that the measured one is right
var _v_weg := Vector3.ZERO
var _v_zeit := 0.0
var _hi := 0.0                         # … and of the height
var _rauh := 0.0                       # > 0: uneven ground, he goes slower
var _sperre := Vector3.ZERO            # direction (world) in which he does not go on
var grund := ""                        # why he stopped by himself


func _init(modell) -> void:
	m = modell


func stell_auf() -> void:
	"""standing pose: knees a little bent"""
	var h0: float = m.u("oberschenkel") + m.u("unterschenkel") - 0.035
	for s in [-1, 1]:
		var w: Array = m.bein_ik(s, Transform3D(Basis(), m.huefte(s) + Vector3(0, -h0, 0)))
		for k in range(6):
			m.set_target(m.TEILE_BEIN[k] + ("l" if s < 0 else "r"), w[k])
	for k in HALTUNG:
		m.set_target(k, HALTUNG[k])
	m.place(true)
	hoehe = m.com().y - _boden()
	schritte = 0
	_stand()


func uebernimm() -> bool:
	"""takes over from another module (e.g. after getting up): both feet on the ground, upright and calm. The pose stays as it is,
	he straightens up by himself from there. false = not possible yet, nothing changed"""
	var P: Transform3D = m.frame_of(m.becken)
	var c: Vector3 = m.com()
	if not (m.fuss_kontakt(-1) and m.fuss_kontakt(1)) or P.basis.y.y < 0.85 or m.com_tempo().length() > 0.35:
		return false
	var x := P.basis.x
	var hier := yaw
	yaw = atan2(-x.z, x.x)
	var mitte := flach(c - _in_beiden(c, 0.02)).length()
	if mitte > 0.01 or c.y - _boden() < 0.45:
		yaw = hier
		return false
	_stand()
	return true


func _stand() -> void:
	gehen = false
	phase = "stand"
	t = 0.0
	umgefallen = false
	ist_v = Vector3.ZERO
	var x: Vector3 = m.frame_of(m.becken).basis.x
	yaw = atan2(-x.z, x.x)
	for s in _by:
		_fuss_steht(s, _platz(sohle(s), Basis(Vector3.UP, yaw), sohle(s).y + 0.25))
	_b = (_by[-1] + _by[1]) * 0.5
	_b_v = 0.0
	_plan = -1.0
	_hi = 0.0
	_mi = Vector3.ZERO
	_v_zus = Vector3.ZERO
	_abstand = Vector3.INF
	schwung = {}
	soll_v = Vector3.ZERO
	_rauh = 0.0
	grund = ""
	_h = m.com().y - _b
	_L_da = false
	_L_auf = {-1: Vector3.ZERO, 1: Vector3.ZERO}
	_v_korr = Vector3.ZERO
	_dL = Vector3.ZERO
	for s in m.bein:
		m.bein[s]["art"] = "moment"


func _boden() -> float:
	return minf(sohle(-1).y, sohle(1).y)


func sohle(s: int) -> Vector3:
	"""middle of the sole"""
	return m.fuss_xf(s) * Vector3((m.u("fuss_vorne") - m.u("fuss_hinten")) * 0.5, -m.u("fuss_hoehe"), 0)


func _strahl(p: Vector3, von_y: float) -> Dictionary:
	"""what lies under p (ray down, terrain only): {position, normal} or {}"""
	var w3: World3D = m.get_world_3d()
	if w3 == null:
		return {}
	var q := PhysicsRayQueryParameters3D.create(Vector3(p.x, von_y, p.z), Vector3(p.x, von_y - 1.2, p.z), m.LAYER_GELAENDE)
	return w3.direct_space_state.intersect_ray(q)


func _platz(o: Vector3, H: Basis, von_y: float) -> Dictionary:
	"""is there room for a foot with the middle of its sole at o? {ok, y, n: normal, frei: points without ground, x: supported part}"""
	var L: float = (m.u("fuss_vorne") + m.u("fuss_hinten")) * 0.5
	var xs := [-L * 1.1, -L * 0.5, 0.0, L * 0.5, L * 1.1]
	var bz: float = m.u("fuss_breite") * 0.4
	var hs := []                                               # [x, z, height]
	var frei := 0
	var steine := false                                        # round stones instead of flat ground
	for x in xs:
		for z in [-bz, bz]:
			var hit := _strahl(o + H * Vector3(x, 0, z), von_y)
			if hit.is_empty():
				frei += 1
			else:
				steine = steine or (hit["normal"] as Vector3).y < 0.9
				hs.append(Vector3(x, float((hit["position"] as Vector3).y), z))
	if hs.size() < 4:
		return {"ok": false, "frei": 10, "leer": 10, "steine": false, "tief": 1.0, "y": von_y, "n": Vector3.UP, "x": Vector2(-L, L)}
	# plane y = a + b x + c z through the points
	var mi := Vector3.ZERO
	for q in hs:
		mi += q
	mi /= hs.size()
	var sxx := 1e-6
	var sxy := 0.0
	var szz := 1e-6
	var szy := 0.0
	for q in hs:
		var e: Vector3 = q - mi
		sxx += e.x * e.x
		sxy += e.x * e.y
		szz += e.z * e.z
		szy += e.z * e.y
	var bx := sxy / sxx
	var cz := szy / szz
	var a := mi.y - bx * mi.x - cz * mi.z
	var ueber := 0.0
	var unter := 0.0
	var hoch := -1e9
	var tiefste := 1e9
	for q in hs:
		tiefste = minf(tiefste, q.y)
		var e: float = q.y - (a + bx * q.x + cz * q.z)
		ueber = maxf(ueber, e)
		unter = minf(unter, e)
		hoch = maxf(hoch, q.y)
	if tiefste < hoch - 0.075:
		steine = false                                         # a pipe or an edge, no gravel
	if ueber - unter > 0.02:                                   # an edge or stones: put the sole flat on the highest points
		bx = 0.0
		cz = 0.0
		a = hoch
		ueber = 0.0
	var au := Vector2(L, -L)
	var tiefst := 1.0 if frei > 0 else 0.0
	var leer := frei                                           # points with nothing under them (edge), stones have only gaps
	for q in hs:
		var tiefe: float = a + bx * q.x + cz * q.z + ueber - q.y
		tiefst = maxf(tiefst, tiefe)
		if tiefe > (0.08 if steine else 0.05):
			leer += 1
		if tiefe > 0.025:
			frei += 1
		if tiefe < (0.045 if steine else 0.014):                                      # here the sole touches: only there it can press
			au = Vector2(minf(au.x, q.x), maxf(au.y, q.x))
	if au.x <= xs[0] + 0.001:
		au.x = -L
	if au.y >= xs[4] - 0.001:
		au.y = L
	var ok := leer <= 2 and (frei <= 6 or steine) and au.x < -0.05 and au.y > 0.05 and absf(bx) < NEIGUNG_MAX
	return {"ok": ok, "frei": frei, "leer": leer, "steine": steine, "tief": tiefst, "y": a + ueber, "n": H * Vector3(-bx, 1.0, -cz).normalized(), "x": au}


func _tritt_suchen(o: Vector3, H: Basis, s: int, y_von = null) -> Dictionary:
	"""the best place for the next foot near o: whole sole on the ground, not on an edge (moves it forward or back a little)"""
	var y0: float = _by[-s] if y_von == null else y_von
	var beste := {}
	var wert := 1e9
	for d in VERSATZ:
		if grund != "" and y_von == null and H.x.dot(_sperre) * d > 0.01:
			continue                                           # he is stopping: never further over the edge
		var pl := _platz(o + H * Vector3(d, 0, 0), H, y0 + 0.45)
		pl["d"] = d
		if absf(float(pl["y"]) - y0) > STUFE_MAX:
			pl["ok"] = false
		var k := absf(d) * (1.0 if grund == "" else 3.0) + 0.03 * float(pl["frei"])
		if y_von == null and schwung.has("wo"):                # keep to the place once chosen, late in the step for good
			var weg: float = absf((H.inverse() * (o - (schwung["wo"] as Vector3))).x + d)
			k += weg * 0.5 + (0.5 if weg > 0.07 and t > T_ss * 0.4 else 0.0)
		if pl["ok"] and k < wert:
			wert = k
			beste = pl
		if d == 0.0 and pl["ok"] and int(pl["frei"]) == 0 and k < 0.1:
			break
	return beste


func _schau(H: Basis, S_v: Vector3) -> void:
	"""looks about 1.2 m ahead, once per step: edges, gaps, obstacles. He fits the length of his steps so that a foot stands just
	before the bad place and the next one behind it. Too wide or too high: he stops before it and says why"""
	_plan = -1.0
	_letzt = _by[stand_s]
	var S := S_v.length()
	if S < 0.03:
		return
	var r := S_v / S
	var y0: float = _by[stand_s]
	var o := sohle(stand_s) + H.z * (-stand_s * WEITE * 0.5)   # between the feet
	o.y = y0
	var glatt := true
	var prof := []                                             # height every 3 cm
	var y := y0
	var hoch := 1e9                                            # how far away something too high begins
	for i in range(1, 46):
		var hit := _strahl(o + r * (0.03 * i), y + 0.7)
		if hit.is_empty() or absf(float((hit["position"] as Vector3).y) - y) > 0.022:
			glatt = false
		prof.append(-1e9 if hit.is_empty() else float((hit["position"] as Vector3).y))
		if not hit.is_empty():
			y = (hit["position"] as Vector3).y
			if y - y0 > UEBER_MAX and hoch > 1e8 and (hit["normal"] as Vector3).y > 0.99 and absf(y - _letzt) > UEBER_MAX:
				hoch = 0.03 * i
				_hoehe_davor = y - _letzt
			_letzt = y
	if glatt:
		return
	var a := 0.0                                               # last good place before, first good place behind
	var b := 1e9
	var yv := y0
	var yb := y0
	var why := ""
	var schlimm := false                                       # really no ground (or too high), not only an awkward edge
	for i in range(0, 49):
		var x := 0.025 * i
		if x + 0.17 > hoch:
			why = "Hindernis zu hoch (%d cm)" % int(round(_hoehe_davor * 100.0))
			b = 1e9
			schlimm = true
			break
		var pl := _platz(o + r * x, H, yv + 0.45)
		var dy: float = float(pl["y"]) - yv
		if pl["ok"] and absf(dy) <= STUFE_MAX:
			if why != "":
				b = x
				yb = pl["y"]
				break
			a = x
			yv = pl["y"]
			continue
		if float(pl["tief"]) > STUFE_MAX or absf(dy) > STUFE_MAX or (pl["n"] as Vector3).y < 0.92:
			schlimm = true
		if why == "":
			why = "Lücke: kein Platz für den Fuss"
			if int(pl["leer"]) <= 2 or pl["ok"]:
				why = "Stufe zu hoch (%d cm)" % int(round(dy * 100.0)) if dy > STUFE_MAX else ("Stufe zu TIEFER (%d cm)" % int(round(-dy * 100.0)) if dy < -STUFE_MAX else "Boden zu steil")
	if why == "" or b > 1e8 and a > 0.95:
		return                                                 # nothing, or still too far to tell
	if b - a > S_WEIT and not schlimm:
		return                                                 # awkward but shallow (stairs): the search for each step is enough
	if b < 1e8:                                                # something narrow lies there: may he step over it?
		var gipfel := -1e9
		for i in range(prof.size()):
			if 0.03 * (i + 1) > a and 0.03 * (i + 1) < b:
				gipfel = maxf(gipfel, prof[i])
		gipfel -= maxf(yv, yb)
		if gipfel > STEIG_MAX:
			why = "Hindernis zu hoch (%d cm)" % int(round(gipfel * 100.0))
			b = 1e9
			schlimm = true
	if b - a > (L_WEIT if schlimm else S_WEIT):
		_langsam(V_KANTE)                                      # slowly up to the edge, then stop
		a = maxf(0.0, a - 0.10)                                # the whole sole on the ground: he needs the toes to brake
		if a < S * 1.6:
			_plan = minf(a, S)
			_halt(why, r)
			return
	if a > 0.08:
		_plan = clampf(a / maxf(1.0, round(a / S)), 0.0, S * 1.5)
	else:
		_plan = minf(b + 0.03, S_WEIT)


func _langsam(v: float) -> void:
	_v_rauh = minf(v, _v_rauh) if _rauh > 1.0 else v
	_rauh = 2.0


func _halt(why: String, richtung: Vector3) -> void:
	grund = why
	_sperre = flach(richtung).normalized()


func _hoechstes(a: Vector3, b: Vector3, H: Basis, von_y: float) -> float:
	"""highest ground the sole passes on the way from a to b"""
	var g := -1e9
	var L: float = (m.u("fuss_vorne") + m.u("fuss_hinten")) * 0.5
	var r := H.inverse() * (b - a)
	var n := clampi(int((absf(r.x) + 2.0 * L) / 0.04) + 1, 8, 26)
	for i in range(n + 1):
		var q := float(i) / n
		var hit := _strahl(a + H * Vector3(lerpf(minf(0.0, r.x) - L, maxf(0.0, r.x) + L, q), 0, r.z * q), von_y)
		if not hit.is_empty():
			g = maxf(g, float((hit["position"] as Vector3).y))
	return g


func _in_beiden(q: Vector3, rand := 0.01) -> Vector3:
	"""nearest point to q in the area between and under both soles (heading frame, a rectangle is close enough side by side)"""
	var H := Basis(Vector3.UP, yaw)
	var a := H.inverse() * sohle(-1)
	var b := H.inverse() * sohle(1)
	var d := H.inverse() * q
	var lx: float = (m.u("fuss_vorne") + m.u("fuss_hinten")) * 0.5 - rand
	var lz: float = m.u("fuss_breite") * 0.5 - rand
	return H * Vector3(clampf(d.x, minf(a.x, b.x) - lx, maxf(a.x, b.x) + lx), d.y, clampf(d.z, a.z - lz, b.z + lz))


func _kann_halten(xi: Vector3, H: Basis) -> bool:
	"""feet side by side and the capture point well between them: he may stop stepping"""
	var r := H.inverse() * (sohle(1) - sohle(-1))
	var mi := flach(sohle(1) + sohle(-1)) * 0.5
	return absf(r.x) < 0.06 and r.z < WEITE + 0.10 and flach(xi - mi).length() < 0.10


static func flach(v: Vector3) -> Vector3:
	return Vector3(v.x, 0, v.z)


func _in_sohle(s: int, q: Vector3, rand := 0.012) -> Vector3:
	"""the nearest point to q inside the sole of foot s (world, height of the sole)"""
	var F: Transform3D = m.fuss_xf(s)
	var o := sohle(s)
	var x := flach(F.basis.x).normalized()
	var z := flach(F.basis.z).normalized()
	var d := q - o
	rand += clampf((1.0 - F.basis.y.dot(_bn[s])) * 4.0, 0.0, 0.04)          # standing on its edge: push it flat again
	var au: Vector2 = _auflage[s]                              # the part of the sole that has ground under it
	var lz: float = m.u("fuss_breite") * 0.5 - rand
	return o + F.basis.x * clampf(d.dot(x), minf(au.x + rand, 0.0), maxf(au.y - rand, 0.0)) + F.basis.z * clampf(d.dot(z), -lz, lz)


func _takt(S_v: Vector3, S_w: Vector3, w: float) -> Vector3:
	"""distance capture point – new foot at touch-down in a steady gait (S_v = step of the motion, S_w = sideways part, alternating)"""
	var D := exp(-w * T_ds)
	var E := exp(-w * T_ss)
	var q := (1.0 - D) / (w * T_ds)
	return S_v * (-1.0 + q + E * D) / (1.0 - E * D) + S_w * (-1.0 + q - E * D) / (1.0 + E * D)


func _fuss_steht(s: int, pl: Dictionary) -> void:
	"""foot s is on the ground at the place pl: remember height, slope and what carries it"""
	var o := sohle(s)
	if pl.is_empty() or not pl["ok"] or absf(o.y - float(pl["y"])) > 0.04:
		_by[s] = o.y
		_bn[s] = Vector3.UP
		_auflage[s] = Vector2(-0.13, 0.13)
		return
	_by[s] = pl["y"]
	_bn[s] = pl["n"]
	_auflage[s] = pl["x"]


func _drall(c: Vector3, v: Vector3, dt: float) -> void:
	"""_dL: how fast the angular momentum of legs and arms (about the centre of mass) changes, smoothed"""
	var L := Vector3.ZERO
	for i in range(m.bodies.size()):
		var b: Dictionary = m.bodies[i]
		if int(b["side"]) == 0:
			continue
		var rb: RigidBody3D = b["rb"]
		var X := rb.global_transform
		L += (X * rb.center_of_mass - c).cross(rb.linear_velocity - v) * rb.mass
		L += X.basis * (rb.inertia * (rb.angular_velocity * X.basis))
	if _L_da:
		_dL = _dL.lerp(((L - _L_alt) / dt).limit_length(200.0), minf(1.0, dt / 0.02))
	_L_alt = L
	_L_da = true


func step(dt: float) -> void:
	var c: Vector3 = m.com()
	var v: Vector3 = m.com_tempo()
	var P: Transform3D = m.frame_of(m.becken)
	if P.basis.y.y < 0.6 or c.y - _boden() < hoehe * 0.6:
		umgefallen = true
		for s in m.bein:
			m.bein[s]["tau"] = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
	if umgefallen:
		return
	t += dt
	_drall(c, v, dt)
	var sv := soll_v if gehen else Vector3.ZERO
	_rauh = maxf(0.0, _rauh - dt)
	if _rauh > 0.0:
		sv = Vector3(clampf(sv.x, -_v_rauh, _v_rauh), sv.y, clampf(sv.z, -_v_rauh, _v_rauh))
	var will := gehen
	var rate := RATE_V
	if grund != "":
		var ri := Basis(Vector3.UP, yaw) * flach(sv)
		if gehen and ri.dot(_sperre) > 0.3 * ri.length() and ri.length() > 0.01:
			sv = Vector3.ZERO                                  # blocked: he waits until he is sent another way
			will = false
			rate = 1.5
		else:
			grund = ""
	var dv := flach(sv - ist_v).limit_length(rate * dt)
	ist_v = Vector3(ist_v.x + dv.x, move_toward(ist_v.y, sv.y, 1.5 * dt), ist_v.z + dv.z)
	if phase == "stand":
		ist_v = Vector3.ZERO
	yaw += ist_v.y * dt
	var H := Basis(Vector3.UP, yaw)
	var tempo := clampf(maxf(maxf(absf(ist_v.x), absf(ist_v.z) / 0.35), absf(ist_v.y) * 0.5), 0.0, 1.0)
	tempo_x = clampf(absf(ist_v.x), 0.0, 1.0)
	T_ss = lerpf(SS[0], SS[1], tempo)
	T_ds = lerpf(DS[0], DS[1], tempo)
	_h = move_toward(_h, hoehe - TIEFER * tempo * tempo, 0.15 * dt)
	var w := sqrt(G / _h)
	var xi := flach(c) + flach(v) / w
	var T := T_ss + T_ds
	_v_weg += H.inverse() * flach(v) * dt
	_v_zeit += dt
	if phase == "stand":
		_v_zus = Vector3.ZERO
		_v_weg = Vector3.ZERO
		_v_zeit = 0.0
	var S_v := H * (Vector3(ist_v.x, 0, ist_v.z) + _v_zus) * T
	var S_dann := S_v if grund == "" else Vector3.ZERO           # the step after this one
	if _plan >= 0.0 and S_v.length() > 0.001:                  # a step that fits the ground ahead
		S_v = S_v.normalized() * _plan
	elif _plan >= 0.0 and grund != "":
		S_v = _sperre * _plan
	var breite := WEITE + absf(ist_v.z) * T                    # going sideways: the feet never come closer than in the stand
	var last := {-1: 0.5, 1: 0.5}
	var p_soll := Vector3.ZERO
	var xi_soll := Vector3.ZERO
	info = {}
	if phase == "stand":
		p_soll = flach(sohle(-1) + sohle(1)) * 0.5
		xi_soll = p_soll
		var raus := flach(xi - _in_beiden(xi, 0.03)).length()         # capture point outside the soles: he has to step
		if (will and t > 0.3) or raus > 0.005:
			var seite := (xi - p_soll).dot(H.z)
			phase = "ds"
			t = 0.0
			stand_s = 1 if schritte % 2 == 0 else -1
			if raus > 0.005 and absf(seite) > 0.03:
				stand_s = -1 if seite > 0.0 else 1              # the leg on that side steps out
			schwung = {"p0": p_soll, "td": 0.06 if raus > 0.005 else 0.35}
	if phase == "ds":
		# the load moves over to the leg stand_s
		var neu := flach(sohle(stand_s))
		var alt: Vector3 = schwung["p0"]
		var Td := float(schwung.get("td", T_ds))
		var a := clampf(t / Td, 0.0, 1.0)
		var pd := (neu - alt) / Td
		var S_w := H * Vector3(0, 0, -stand_s * breite)
		var b := _takt(S_dann, S_w, w)
		var d := (S_v + S_w + b) * exp(-w * T_ss)              # capture point against the foot at the start of single support
		p_soll = alt + (neu - alt) * a
		xi_soll = p_soll + pd / w + (d - pd / w) * exp(-w * (Td - t))
		last[stand_s] = a
		last[-stand_s] = 1.0 - a
		var aus := (xi - neu).dot(H.z) * stand_s               # > 0: the capture point runs away on the outer side of the new leg
		if t < Td * 0.7 and aus > AUS_DS and not schwung.has("um") and (neu - flach(sohle(-stand_s))).dot(H.z) * stand_s < WEITE + 0.1:
			# pushed over this leg: back onto the other one, this one steps out
			schwung = {"p0": p_soll, "td": 0.04, "um": true}
			stand_s = -stand_s
			t = 0.0
		elif t >= 0.04 and not will and _kann_halten(xi, H):
			phase = "stand"
			t = 0.0
		elif t >= Td:
			phase = "ss"
			t = 0.0
			var F: Transform3D = m.fuss_xf(-stand_s)
			schwung = {"p": sohle(-stand_s), "F": F, "tick": 0}
			m.bein[-stand_s]["art"] = "lage"
			_eilt = 0.0
			_schau(H, S_v)
			if _rauh <= 0.0:
				_lerne(H.inverse() * (xi - neu - d))
	if phase == "ss":
		var p0 := flach(sohle(stand_s))
		p_soll = p0
		var S_w := H * Vector3(0, 0, -stand_s * breite)
		var b := _takt(S_dann, S_w, w)
		var rest := maxf(0.0, T_ss - t)
		# the swinging leg pushes the mass forward and brakes it again: what is still to come until touch-down
		var dl: Vector3 = (_L_auf[stand_s] - _L_alt)
		var kommt: Vector3 = Vector3(dl.z, 0, -dl.x) * (w / (m.total_mass * G) * exp(w * rest * 0.5))
		xi_soll = p0 + (S_v + S_w + b - kommt) * exp(-w * rest)
		var voraus := (xi - p0).length() - (xi_soll - p0).length()
		var eile := clampf((voraus - 0.05) * 12.0, 0.0, EILE_MAX)     # the capture point runs away: he puts the foot down sooner
		t += dt * eile
		rest /= 1.0 + eile
		_eilt = maxf(_eilt, eile)
		last[stand_s] = 1.0
		last[-stand_s] = 0.0
		var pk := _in_sohle(stand_s, p0 + (xi - xi_soll) * K_XI)
		pk.y = 0
		var xi_ende := pk + (xi - pk) * exp(w * rest) + kommt
		var tritt := xi_ende - b + H * Vector3(_v_korr.x, 0, _v_korr.z)
		# reach: not across the standing foot, not too far
		var rel := H.inverse() * (tritt - p0)
		rel.x = clampf(rel.x, -0.65, 0.75)
		rel.z = -stand_s * clampf(-stand_s * rel.z, 0.15, 0.68)
		ziel = p0 + H * rel
		_ziel_boden(-stand_s, H, rest)
		var aus := (xi - p0).dot(H.z) * stand_s
		if aus > AUS_SS and not schwung.has("ab"):               # pushed over the standing leg: foot down at once, then the other steps out
			schwung["ab"] = sohle(-stand_s)
		_schwungbein(-stand_s, P, H, dt)
		# touch-down: near the expected height or the ground holds the foot up against its target (a stone), not just the toe at a step
		var sy := sohle(-stand_s).y
		var unten := sy < ziel.y + 0.035 or sy - float(schwung.get("soll_y", 0.0)) > 0.012
		var auf: bool = m.fuss_kontakt(-stand_s) and (t > T_ss * 0.6 and unten or t > T_ss * 1.05 or schwung.has("ab") and t > 0.03)
		if auf or t > T_ss + 0.25:
			if schwung.has("kurz") and grund == "" and _eilt < 0.4:
				_halt("Kein Platz für den Fuss", schwung["kurz"])
			phase = "ds"
			t = 0.0
			schwung = {"p0": p0}
			if _eilt > 0.4 or aus > AUS_SS:
				schwung["td"] = 0.04
			_L_auf[stand_s] = _L_auf[stand_s].lerp(_L_alt, 0.4)
			_fuss_steht(-stand_s, _platz(sohle(-stand_s), H, sohle(-stand_s).y + 0.25))
			m.bein[-stand_s]["art"] = "moment"
			stand_s = -stand_s
			schritte += 1
			if schritte % 2 == 0:                              # two steps are one round: is he as fast as he should be?
				if _rauh <= 0.0 and _plan < 0.0 and _eilt < 0.4 and will:
					var fv := flach(ist_v) - _v_weg / maxf(_v_zeit, 0.1)
					_v_zus = (_v_zus + fv.limit_length(0.1) * LERN_TEMPO).limit_length(0.12)
				_v_weg = Vector3.ZERO
				_v_zeit = 0.0
			last = {stand_s: 0.0, -stand_s: 1.0}
			p_soll = p0
			xi_soll = xi
	_haltung(dt)
	_traegt(last, dt)
	info["xi"] = xi
	info["xi_soll"] = xi_soll
	info["p_soll"] = p_soll
	info["c"] = c
	_standbeine(c, v, xi, p_soll, xi_soll, last, P, H)


func _lerne(fehl: Vector3) -> void:
	"""after every step: was the capture point where it belongs? If it lags behind he has put the foot too far ahead"""
	if fehl.length() > 0.25:
		return                                                 # pushed: nothing to learn
	_v_korr.x = clampf(_v_korr.x + clampf(fehl.x, -0.08, 0.08) * LERN_TRITT, -0.15, 0.15)


func _haltung(dt: float) -> void:
	"""arms, trunk, head: calm pose, the arms swing against the legs"""
	var an := 0.0 if phase == "stand" else ARM
	var schnell := 60.0 if phase == "stand" else 200.0         # °/s
	var d: float = float(m.servos[m.bein[1]["si"][2]]["angle"]) - float(m.servos[m.bein[-1]["si"][2]]["angle"])
	for k in HALTUNG:
		var sv: Dictionary = m.servos[m.servo_index(k)]
		var zi: float = HALTUNG[k]
		if k == "skl":
			zi += an * d
		elif k == "skr":
			zi -= an * d
		elif k == "ell" or k == "elr":
			zi += an * 15.0
		var x := float(sv["target"])
		sv["target"] = x + clampf((zi - x) * minf(1.0, dt * 12.0), -schnell * dt, schnell * dt)


func _ziel_boden(s: int, H: Basis, rest: float) -> void:
	"""looks at the ground where the foot will come down (every 4th step of the physics, not in the last moment)"""
	schwung["tick"] += 1
	if not schwung.has("pl") or (schwung["tick"] % 4 == 0 and rest > 0.08):
		var pl := _tritt_suchen(ziel, H, s)
		if pl.is_empty():                                      # no room there: nearer to the standing foot
			var r := H.inverse() * (ziel - sohle(-s))
			for k in [0.6, 0.3, 0.0]:
				pl = _tritt_suchen(ziel - H * Vector3(r.x * (1.0 - k), 0, 0), H, s)
				if not pl.is_empty():
					pl["d"] = float(pl["d"]) - r.x * (1.0 - k)
					break
			schwung["kurz"] = ziel - (schwung["p"] as Vector3)
		else:
			schwung.erase("kurz")
		if pl.is_empty():
			pl = {"ok": false, "y": _by[-s], "n": Vector3.UP, "d": 0.0, "x": Vector2(-0.13, 0.13), "frei": 0}
		schwung["pl"] = pl
		schwung["d"] = pl["d"]
		schwung["wo"] = ziel + H * Vector3(pl["d"], 0, 0)
		var von: Vector3 = schwung["p"]
		var auf: float = maxf(maxf(von.y, float(pl["y"])), _hoechstes(von, ziel + H * Vector3(pl["d"], 0, 0), H, maxf(von.y, float(pl["y"])) + 0.4))
		schwung["oben"] = auf + HUB + (0.02 if pl.get("steine", false) else 0.0)
		if absf(float(pl["y"]) - _by[-s]) > 0.02 or auf - maxf(von.y, float(pl["y"])) > 0.02 or (pl["n"] as Vector3).y < 0.99 or int(pl["frei"]) > 0:
			_langsam(0.3 if pl.get("steine", false) else V_RAUH)
	ziel += H * Vector3(float(schwung["d"]), 0, 0)
	ziel.y = float(schwung["pl"]["y"])


func _schwungbein(s: int, P: Transform3D, H: Basis, dt: float) -> void:
	var a := clampf(t / (T_ss * 0.95), 0.0, 1.0)
	var von: Vector3 = schwung["p"]
	var oben: float = schwung["oben"]
	var ag := a
	if oben - von.y > HUB + 0.02:                              # something in the way: up first, then forward
		ag = clampf((a - 0.08) / 0.92, 0.0, 1.0)
	elif oben - ziel.y > HUB + 0.02:                           # down a step: first forward, then down
		ag = clampf(a / 0.85, 0.0, 1.0)
	var g := ag * ag * (3.0 - 2.0 * ag)
	var q := von.lerp(ziel, g)
	var hin := 0.62 if oben - ziel.y > HUB + 0.02 else 0.45      # an edge behind him: stay up until the heel is past it
	var auf := clampf(a / 0.45, 0.0, 1.0)
	var ab := clampf((a - hin) / (1.0 - hin), 0.0, 1.0)
	q.y = lerpf(von.y, oben, auf * auf * (3.0 - 2.0 * auf)) if a < hin else lerpf(oben, ziel.y, ab * ab * (3.0 - 2.0 * ab))
	if t > T_ss * 0.95:
		q.y -= (t - T_ss * 0.95) * 0.35                        # still in the air: reach down
	if schwung.has("ab"):
		q = schwung["ab"]
		q.y = maxf(q.y - 1.0 * dt, von.y - 0.05)
		schwung["ab"] = q
	schwung["soll_y"] = q.y
	var n: Vector3 = schwung["pl"]["n"]
	var x := (H.x - n * H.x.dot(n)).normalized()
	var R := Basis(x, n, x.cross(n))
	R = (schwung["F"] as Transform3D).basis.orthonormalized().slerp(R, clampf((a - 0.1) / 0.5, 0.0, 1.0))
	var F := Transform3D(R, q + R * Vector3(-(m.u("fuss_vorne") - m.u("fuss_hinten")) * 0.5, m.u("fuss_hoehe"), 0))
	var w: Array = m.bein_ik(s, P.affine_inverse() * F)
	for k in range(6):
		m.servos[m.bein[s]["si"][k]]["target"] = w[k]


func _traegt(last: Dictionary, dt: float) -> void:
	"""_b: the level that carries him. Up only when the upper foot has the load, down already before the lower foot lands"""
	var z: float = _by[-1] * float(last[-1]) + _by[1] * float(last[1])
	if phase == "ss" and schwung.has("pl"):
		z = minf(z, float(schwung["pl"]["y"]))
	var alt := _b
	_b = move_toward(lerpf(_b, z, minf(1.0, dt * 10.0)), z, 0.02 * dt)
	_b_v = lerpf(_b_v, (_b - alt) / dt, minf(1.0, dt * 20.0))


func _standbeine(c: Vector3, v: Vector3, xi: Vector3, p_soll: Vector3, xi_soll: Vector3, last: Dictionary, P: Transform3D, H: Basis) -> void:
	var M: float = m.total_mass
	var beide: bool = float(last[-1]) > 0.0 and float(last[1]) > 0.0
	var boden: float = _by[-1] * float(last[-1]) + _by[1] * float(last[1])
	_hi = clampf(_hi + (_b + _h - c.y) * 25.0 * ZEIT, -3.0, 3.0) if phase == "stand" else _hi * 0.98
	var fz := M * clampf(G + _hi + 60.0 * (_b + _h - c.y) + 14.0 * (_b_v - v.y), 3.0, 20.0)
	# keep the pelvis upright and turned to the heading: moment about the centre of mass
	var q := (H * P.basis.orthonormalized().inverse()).get_rotation_quaternion()
	if q.w < 0:
		q = -q
	var e := Vector3(q.x, q.y, q.z) * 2.0
	var om: Vector3 = (m.bodies[m.becken]["rb"] as RigidBody3D).angular_velocity
	_mi = (_mi + e * 500.0 * ZEIT).limit_length(40.0) if phase == "stand" else Vector3.ZERO
	var Mo := e * K_AUF - om * D_AUF + _mi
	if phase == "ss" and t < T_ss * 0.25:                      # while the leg starts he does not work against leaning back
		Mo *= 1.0 - tempo_x
	Mo.y = clampf(e.y * 200.0 - om.y * 25.0, -30.0, 30.0)
	Mo = Vector3(clampf(Mo.x, -120, 120), Mo.y, clampf(Mo.z, -120, 120)) + (_dL if phase == "ss" else Vector3.ZERO)
	if phase == "ss" and t < T_ss * 0.12:
		Mo += H * Vector3(-ist_v.z, 0, ist_v.x) * VORHALT_SS * tempo_x
	Mo = Vector3(clampf(Mo.x, -150, 150), clampf(Mo.y, -45, 45), clampf(Mo.z, -150, 150))
	if phase == "ds":                                           # the next swing will push the trunk forward: lean against it first
		Mo += H * Vector3(-ist_v.z, 0, ist_v.x) * VORHALT_DS * (0.6 + tempo_x)
	# where the ground force acts: p (moves the mass) + shift by the moment Mo
	var pc := p_soll + (xi - xi_soll) * (K_XI)
	var h := c.y - boden
	var schub := Vector3(Mo.z, 0, -Mo.x) / fz                   # (p − c) × f = Mo  ->  shift of the point of action
	var pt := pc + schub
	# not enough sole for both: catching himself goes first, the trunk may lean for a moment
	var eck := _in_beiden(pt) if beide else _in_sohle(stand_s, pt)
	var zuviel := flach(pt - eck)
	if zuviel.length() > 0.001:
		var ng := lerpf(0.0, nachgeben, clampf(((xi - xi_soll).length() - 0.05) / 0.07, 0.0, 1.0))
		schub -= zuviel.limit_length(schub.length()) * ng
		pt = pc + schub
	var pf := {}
	if beide:
		var mitte := sohle(-1) * float(last[-1]) + sohle(1) * float(last[1])
		if phase == "stand":                                    # share the load so that the point lies between the feet
			var A := flach(sohle(-1))
			var B := flach(sohle(1))
			var l := clampf((pt - A).dot(B - A) / (B - A).length_squared(), 0.02, 0.98)
			last[1] = l
			last[-1] = 1.0 - l
			mitte = sohle(-1) * (1.0 - l) + sohle(1) * l
		var ab := pt - flach(mitte)
		for s in [-1, 1]:
			pf[s] = _in_sohle(s, flach(sohle(s)) + ab)
	else:
		pf[stand_s] = _in_sohle(stand_s, pt)
	var pi := Vector3.ZERO
	for s in pf:
		pi += flach(pf[s]) * float(last[s])
	var f := (flach(c) - (pi - schub)) * (fz / h)
	f = f.limit_length(fz * 0.6)
	f.y = fz
	# standing: the legs press against each other and the contacts of the physics creep slowly the way the friction points (measured,
	# mm per second); a small inner pair of forces between the feet brings them back to the distance he stopped with
	var innen := Vector3.ZERO
	for s in m.bein:
		m.bein[s]["reib"] = lerpf(REIB_GANG, REIB_STAND, clampf((t - 0.6) / 0.8, 0.0, 1.0)) if phase == "stand" else REIB_GANG
	if phase == "stand":
		var ab := H.inverse() * flach(sohle(1) - sohle(-1))
		if not _abstand.is_finite():
			_abstand = ab
		innen = H * ((_abstand - ab) * K_INNEN).limit_length(80.0)
	else:
		_abstand = Vector3.INF
	for s in [-1, 1]:
		if m.bein[s]["art"] != "moment":
			continue
		_momente(s, f * float(last[s]) + innen * s, pf.get(s, sohle(s)), Mo.y * float(last[s]))
	info["pt"] = pi


func _momente(s: int, f: Vector3, wo: Vector3, my: float) -> void:
	"""torques of the six joints for the ground force f at the point «wo» of the sole (weight of the leg parts included)"""
	var L: Dictionary = m.bein[s]
	var kr := f
	var mo := wo.cross(f) + Vector3(0, my, 0)
	for k in range(5, -1, -1):
		var bi: int = L["bi"][k]
		var rb: RigidBody3D = m.bodies[bi]["rb"]
		var sv: Dictionary = m.servos[L["si"][k]]
		var g := Vector3(0, -G * rb.mass, 0)
		kr += g
		mo += (rb.global_transform * rb.center_of_mass).cross(g)
		var pa: Transform3D = m.frame_of(sv["parent"])
		var ax: Vector3 = pa.basis * (sv["axis"] as Vector3)
		var o: Vector3 = m.frame_of(bi).origin
		var tau := -(mo - o.cross(kr)).dot(ax)
		var rel: float = (rb.angular_velocity - (m.bodies[sv["parent"]]["rb"] as RigidBody3D).angular_velocity).dot(ax)
		tau -= rel * 2.0
		if k == 3 and float(sv["angle"]) > -4.0:                # soft stop of the knee
			tau -= (float(sv["angle"]) + 4.0) * 12.0
		L["tau"][k] = tau
