extends RefCounted
## Roboter-Labor: das Können der Segment-Roboter (Nr. sim-68), gemessen am 8-Segmenter. Alles nur mit den Antrieben.
##   Querhang  der rollende Ring spürt die Neigung quer zur Fahrt, dreht talwärts und klappt ab 6.5° auf, statt zu kippen (danach geht er zu Fuss)
##   Graben    er streckt sich gerade und hält sich steif, bis die vorderen Beine drüben stehen
##   Mauer     er folgt einer Linie schräg hinauf, darüber und schräg hinunter (am sichersten mit Power-Mode)
## Einfach benutzen: sehen() was liegt vor ihm, kann() was schafft er, machen() jetzt, laeuft(), stand = laeuft / fertig / misslungen, grund

var b                                  # roboter_bewegung.gd
var m:
	get: return b.m


func _init(bewegung) -> void:
	b = bewegung


# ==== Querhang (Ring) =====================================================================================================
var hang_an := true
var hang_ab := 5.0                     # ° quer: ab hier dreht er talwärts mit …
var hang_voll := 9.0                   # ° … ab hier ganz (der Fahrer lenkt nicht mehr)
var hang_gier := 2.0                   # so viel mehr drehen die Füsse den Ring dabei
var hang_kv := 2.0                     # so viel stärker halten die Füsse das Tempo
var hang_v := 0.5                      # Tempo am steilen Hang (Anteil)
var hang_k := 0.0                      # 0 … 1: so stark greift es gerade ein
var hang_hoch := 0.0                   # m so viel höher hält er die Mitte (am Hang läge der Ring sonst auf und rollte davon)
var hang_luft := 0.01                  # m Luft dazu
var hang_vor := 0.3                    # m so weit voraus spürt er den Hang
var hang_hinauf := 5.0                 # ° steiler rollt er zum Aufklappen nicht mehr hinauf
var hang_quer := 2.5                   # ° quer: weniger = er rollt gerade hinauf oder hinunter, da ist alles wie bisher
var hang_auf := 6.5                    # ° Neigung: steiler hält er sich nicht sicher (gemessen), da klappt er auf und geht zu Fuss
var hang_schraeg := 30.0               # ° so schräg liegt er am Hang schon fast: auch dann
var hang_zeit := 1.5                   # s, in denen er sich streckt
var aufgeklappt := 0                   # so oft
var hang_info := {}
var hang_ki := 1.0                     # 1 = wie weit er weg ist, holen die Füsse ganz nach
var hang_i_max := 0.10
var _hang_i := 0.0
var _hang_t := 0.0
var _seite := 1


func _boden(p: Vector3, y: float) -> float:
	var h: Dictionary = m.strahl(Vector3(p.x, y, p.z), Vector3(p.x, y - 1.2, p.z))
	return NAN if h.is_empty() else float((h["position"] as Vector3).y)


func _neigung(c: Vector3, fw: Vector3) -> Vector2:
	"""slope of the ground around c (tan): x = along fw, y = to the right of fw; NAN: no even ground (step, gap, stones)"""
	var re := Vector3(-fw.z, 0.0, fw.x)
	var h0 := _boden(c, c.y)
	var s := Vector2.ZERO
	var l := Vector2.ZERO
	for k in 2:
		var d := fw if k == 0 else re
		var v := []
		for a in [-0.2, -0.1, 0.1, 0.2]:
			v.append(_boden(c + d * a, c.y + 0.1))
		s[k] = (0.2 * (float(v[3]) - float(v[0])) + 0.1 * (float(v[2]) - float(v[1]))) / 0.1
		for i in 4:
			l[k] = maxf(l[k], absf(float(v[i]) - h0 - s[k] * float([-0.2, -0.1, 0.1, 0.2][i])))
	return s if is_finite(h0) and is_finite(s.x) and is_finite(s.y) and maxf(l.x, l.y) < 0.015 else Vector2(NAN, NAN)


func hang_weg(dt: float, vt: float, v: float) -> float:
	"""m the feet reach further because he is slower / faster than he should be on the slope (integral)"""
	if hang_k <= 0.0:
		_hang_i = 0.0
		return 0.0
	_hang_i = clampf(_hang_i + (vt - v) * dt, -hang_i_max, hang_i_max)
	return hang_ki * _hang_i * hang_k


func hang(dt: float, rs: Dictionary, dv: float, tv: float) -> Vector2:
	"""the drive command of the ring [drive, turn] → the same, or on a cross slope turned downhill"""
	if not hang_an or b.ring_methode != "c" or b.c_weit < 0.5:
		hang_k = 0.0
		hang_hoch = 0.0
		return Vector2(dv, tv)
	var c: Vector3 = rs["c"]
	var fw: Vector3 = rs["fw"]
	var dirv := 1.0 if b.drive >= 0.0 else -1.0
	var hier := _neigung(c, fw)
	var vorn := _neigung(c + fw * dirv * hang_vor, fw)
	var g := hier if is_finite(hier.x) else vorn
	if is_finite(vorn.x) and is_finite(hier.x) and absf(vorn.y) > absf(hier.y):
		g = vorn
	var quer := rad_to_deg(atan(g.y)) if is_finite(g.x) else 0.0
	var steil_g := rad_to_deg(atan(g.length())) if is_finite(g.x) else 0.0
	_hang_t = 3.0 if steil_g > hang_ab and absf(quer) > hang_quer else maxf(0.0, _hang_t - dt)   # straight up or down a ramp: as before
	var soll := smoothstep(hang_ab, hang_voll, steil_g) if _hang_t > 0.0 else 0.0
	var lenk := smoothstep(hang_ab, hang_voll, absf(quer))
	hang_k = move_toward(hang_k, soll, dt * (3.0 if soll > hang_k else 1.0))
	hang_hoch = hang_k * (b.ring_target() * (sqrt(1.0 + g.length_squared()) - 1.0) + hang_luft) if is_finite(g.x) else 0.0
	var schraeg: float = absf(rs["lean"])
	if b.mode == "ablauf":                                    # he rolls the latch to the top before he opens
		if _hang_t > 0.0 and schraeg > hang_schraeg:
			b.seq[0] = {"t": 1.5, "pose": b.pose("ring")}      # falling over: lie down first, then open flat
			b.seq_t = 0.0
		var berg := g.normalized() * dirv if is_finite(g.x) and steil_g > hang_ab else Vector2(1, 0)
		if berg.x < 0.0:
			berg = -berg                                       # (along the slope line, down or up, whatever is closer)
		return Vector2(dv, clampf(atan2(-berg.y, berg.x) / 0.5, -1.0, 1.0) * hang_k)
	if _hang_t > 0.0 and (steil_g > hang_auf or schraeg > hang_schraeg):
		var steiler: bool = is_finite(vorn.x) and is_finite(hier.x) and vorn.length() > hier.length() + 0.02
		aufklappen(schraeg > hang_schraeg, steiler, dirv, rad_to_deg(atan(g.x * dirv)))
		return Vector2.ZERO
	hang_info = {"quer": snappedf(quer, 0.1), "laengs": snappedf(rad_to_deg(atan(g.x)), 0.1) if is_finite(g.x) else 0.0, "k": snappedf(hang_k, 0.01)}
	if hang_k <= 0.0 or not is_finite(g.x):
		return Vector2(dv, tv)
	# downhill in the frame of the drive: x = ahead, y = right
	var tal := -g.normalized()
	var err := atan2(-tal.y * dirv, tal.x * dirv)             # + = downhill is on the left of where he rolls
	var t := clampf(err / 0.5, -1.0, 1.0)
	return Vector2(lerpf(dv, dirv * hang_v, smoothstep(hang_ab, hang_voll, steil_g)) if absf(dv) > 0.05 else dv, lerpf(tv, t, lenk))


func aufklappen(sofort: bool, steiler: bool, dirv: float, hinauf: float) -> void:
	"""rolls the latch to the top (back to where he came from, if it gets steeper ahead), opens there and stands up; falling over: opens at once"""
	var phi: float = b.latch_phi() * -1.0                   # rad the ring still has to roll forward (−π … π)
	var zurueck := fposmod(-phi * dirv, TAU)                # … or back
	var rolle := -dirv if zurueck < (TAU - deg_to_rad(40.0) if steiler else PI) else dirv
	if absf(hinauf) > hang_hinauf:
		rolle = -dirv * signf(hinauf)                       # (uphill he hardly comes on)
	aufgeklappt += 1
	hang_k = 0.0
	hang_hoch = 0.0
	_hang_t = 0.0
	var N: int = m.n()
	var fahrt: float = signf(b.drive) if absf(b.keys.y) > 0.05 or b.goal != null else 0.0
	var ziel = b.goal
	b.start_oeffnen("gerade")
	var gerade := {}
	for i in range(N - 1):
		gerade["sy%d" % i] = 0.0
		gerade["sp%d" % i] = 0.0
	for i in range(N):
		for sd in ["l", "r"]:
			gerade["hy%d%s" % [i, sd]] = 0.0
			gerade["hp%d%s" % [i, sd]] = 0.0
			gerade["kn%d%s" % [i, sd]] = 0.0
	b.seq = ([{"t": 1.5, "pose": b.pose("ring")}] if sofort else [{"t": 6.0, "roll": rolle}, {"t": 8.0, "roll": -rolle}]) + [{"t": 0.0, "do": "latch_off"}, {"t": hang_zeit, "pose": gerade}, {"t": 0.6, "pose": gerade}, {"t": 0.1, "fn": func(_t: float) -> Dictionary: return _auf(0, fahrt, ziel)}]


func _auf(versuch: int, fahrt: float, ziel) -> Dictionary:
	"""stands up; still lying afterwards: again, over the other side"""
	if versuch > 0 and (b._oben() > 0.75 or versuch > 4):
		if fahrt != 0.0 or ziel != null:
			b.start_gang(b.gang)
			b.goal = ziel
		return {}
	b.start_ablauf("aufstehen")
	b.goal = ziel
	if versuch > 0:
		_seite = -_seite
		b._um_seite = _seite
	else:
		_seite = b._um_seite
	b.seq.append({"t": 0.1, "fn": func(_t: float) -> Dictionary: return _auf(versuch + 1, fahrt, ziel)})
	return {}


# ==== Graben und Mauer ====================================================================================================
# Der Körper folgt einer Linie über das Hindernis wie ein Zug den Schienen: gerade und steif über den Graben, schräg hinauf, über die
# Mauer und schräg hinunter. Jedes Segment weiss, wo es auf der Linie sein soll; die Füsse stehen fest am Boden und stossen es
# dorthin. Beine ohne sicheren Tritt (über dem Graben, neben der Mauer) stehen seitlich ab, bis wieder einer da ist.
const X0 := -1.6                       # so weit hinter und …
const X1 := 2.6                        # … vor seiner Spitze kennt er den Boden (m)
const DX := 0.01

var aktion := ""                       # "" | "graben" | "mauer"
var stand := ""                        # laeuft | fertig | misslungen
var grund := ""                        # why it failed
var steil := 70.0                      # ° so steil steigt er an der Mauer
var frei_oben := 0.11                  # m Körpermitte über der Mauer
var frei_vorn := 0.03                  # m so weit vor der Kante ist er oben
var weg_stand := 0.07                  # m he moves while a foot stands
var beta := 0.75                       # share of the time a foot stands
var v_soll := 0.06                     # m/s
var voraus := 0.03                     # m the wanted place may run ahead of the real one
var info := {}
var _o := Vector3.ZERO
var _fx := Vector3.RIGHT
var _re := Vector3.BACK
var _prof := PackedFloat32Array()
var _linie := []                       # [Vector2(x, y), …]
var _lang := []                        # arc length up to each point
var _hind := {}                        # {art, x0, x1, h}
var _s := 0.0                          # where his tip should be on the line (arc length)
var _weg := 0.0
var _bein := {}
var _sp := []
var _best := 0.0
var _still := 0.0
var _zeit := 0.0


func laeuft() -> bool:
	return stand == "laeuft" and b.mode == "koennen"


func _blick() -> void:
	"""his own direction and the ground along it"""
	var a: Vector3 = m.segment_xf(0) * Vector3(m.pitch_len() * 0.5, 0, 0)
	var e: Vector3 = m.segment_xf(m.n() - 1).origin
	_fx = Vector3(a.x - e.x, 0.0, a.z - e.z).normalized()
	_re = _fx.cross(Vector3.UP)
	_o = Vector3(a.x, a.y, a.z)
	_prof = PackedFloat32Array()
	for i in int((X1 - X0) / DX) + 1:
		var h := -INF
		var luecke := false
		for z in [-0.15, 0.0, 0.15]:
			var p: Vector3 = _o + _fx * (X0 + i * DX) + _re * float(z)
			var t: Dictionary = m.strahl(Vector3(p.x, _o.y + 0.9, p.z), Vector3(p.x, _o.y - 0.3, p.z))
			if t.is_empty():
				luecke = true
			else:
				h = maxf(h, (t["position"] as Vector3).y)
		_prof.append(-INF if luecke and h < _o.y else h)


func _h(x: float) -> float:
	return _prof[clampi(int(round((x - X0) / DX)), 0, _prof.size() - 1)]


func sehen() -> Dictionary:
	"""the next ditch or wall straight ahead (measures of the small robot): {art: graben | mauer | "", abstand, breite, hoehe}"""
	if m.bodies.is_empty():
		return {"art": ""}
	_blick()
	var y0 := _h(-0.1)
	for k in range(2, 60):                                     # (his own ground: the highest near his tip that is no wall)
		if is_finite(y0):
			break
		y0 = _h(-0.1 - k * DX)
	var i := int(round((0.0 - X0) / DX))
	while i < _prof.size():
		var h := _prof[i]
		if absf(h - y0) < 0.045:
			y0 = lerpf(y0, h, 0.2)                              # (a ramp goes on)
			i += 1
			continue
		var j := i
		var hoch := h > y0
		var top := h
		while j < _prof.size() and ((_prof[j] > y0 + 0.03) if hoch else (_prof[j] < y0 - 0.045)):
			top = maxf(top, _prof[j]) if hoch else top
			j += 1
		var x := X0 + i * DX
		if hoch:
			var p := _o + _fx * (x - 0.1)
			var fuss: Dictionary = m.strahl(Vector3(p.x, y0 + 0.03, p.z), Vector3(p.x, y0 + 0.03, p.z) + _fx * 0.25)
			if fuss.is_empty():
				return {"art": ""}                              # a beam: nothing to climb
		return {"art": "mauer" if hoch else "graben", "abstand": x, "x0": x, "x1": X0 + j * DX, "breite": (j - i) * DX, "hoehe": top - y0 if hoch else 0.0,
				"y0": y0, "y1": _prof[j] if j < _prof.size() else (top if hoch else -INF), "offen": j >= _prof.size()}
	return {"art": ""}


func machen(art := "") -> bool:
	"""goes over the ditch / wall ahead now (art = "": whatever it is)"""
	if m.latch["state"] == "locked" or m.n() < 4:
		return false
	var h := sehen()
	if h["art"] == "" or (art != "" and h["art"] != art) or (h["art"] == "graben" and bool(h["offen"])):
		return false
	_hind = h
	aktion = h["art"]
	stand = "laeuft"
	grund = ""
	var hh: float = b.hoehe * float(m.bp["massstab"])
	var y0: float = h["y0"]
	var y1: float = h["y1"]
	if aktion == "graben":
		_linie = [Vector2(X0 - 2.0, y0 + hh), Vector2(h["x0"], y0 + hh), Vector2(h["x1"], y1 + hh), Vector2(X1 + 3.0, y1 + hh)]
	else:
		var oben: float = y0 + float(h["hoehe"]) + frei_oben
		var tn := tan(deg_to_rad(steil))
		var xa: float = float(h["x0"]) - frei_vorn
		_linie = [Vector2(X0 - 2.0, y0 + hh), Vector2(xa - (oben - y0 - hh) / tn, y0 + hh), Vector2(xa, oben)]
		if h["offen"]:
			_linie.append(Vector2(X1 + 3.0, oben))
		else:
			var xe: float = float(h["x1"]) + frei_vorn
			_linie += [Vector2(xe, oben), Vector2(xe + (oben - y1 - hh) / tn, y1 + hh), Vector2(X1 + 3.0, y1 + hh)]
	_lang = [0.0]
	for i in range(1, _linie.size()):
		_lang.append(float(_lang[i - 1]) + (_linie[i] as Vector2).distance_to(_linie[i - 1]))
	_s = -float((_linie[0] as Vector2).x)
	for k in 6:
		_s += _versatz(_rahmen(_s), true)
	_best = _s
	_still = 0.0
	_weg = 0.0
	_zeit = 0.0
	_sp = []
	for i in range(m.n() - 1):
		_sp.append(float(m.targets().get("sp%d" % i, 0.0)))
	_bein = {}
	for i in range(m.n()):
		for s in [-1, 1]:
			var f: Vector3 = m.foot_world(i, s)
			_bein["%d%d" % [i, s]] = {"art": "steht" if m.foot_contact(i, s) else "weg", "ft": f, "t": 0.0}
	b.goal = null if b.goal_reached else b.goal
	b.seq = []
	b.seq_name = ""
	b.mode = "koennen"
	return true


func _punkt(s: float) -> Vector2:
	for i in range(1, _linie.size()):
		if s <= float(_lang[i]) or i == _linie.size() - 1:
			return (_linie[i - 1] as Vector2).lerp(_linie[i], (s - float(_lang[i - 1])) / maxf(1.0e-6, float(_lang[i]) - float(_lang[i - 1])))
	return Vector2.ZERO


func _rahmen(s: float) -> Array:
	"""the wanted place of every segment when his tip is at s: [Transform3D], the joints lie on the line"""
	var P: float = m.pitch_len()
	var out := []
	var q := _punkt(s)
	for i in range(m.n()):
		var lo := s - P * 1.7
		var hi := s - P * 0.98
		for k in 14:
			var mi := (lo + hi) * 0.5
			if _punkt(mi).distance_to(q) > P:
				lo = mi
			else:
				hi = mi
		s = (lo + hi) * 0.5
		var r := _punkt(s)
		var d := (q - r).normalized()
		var x := _fx * d.x + Vector3.UP * d.y
		var mitte := (q + r) * 0.5
		out.append(Transform3D(Basis(x, _re.cross(x), _re), _o + _fx * mitte.x + Vector3.UP * (mitte.y - _o.y)))
		q = r
	return out


func _versatz(R: Array, alle := false) -> float:
	"""how far the real segments are ahead of the wanted ones (m, mean; those with standing feet count)"""
	var su := 0.0
	var k := 0
	for i in range(m.n()):
		if alle or _bein["%d-1" % i]["art"] == "steht" or _bein["%d1" % i]["art"] == "steht":
			var t: Transform3D = R[i]
			su += ((m.segment_xf(i) as Transform3D).origin - t.origin).dot(t.basis.x)
			k += 1
	return su / float(maxi(1, k))


func _tritt(i: int, s: int, vor: float):
	"""a safe place for this foot for the next «vor» metres of the way, or null"""
	var R: Array = _rahmen(_s + vor)
	var t: Transform3D = R[i]
	var w: float = m.u("halbe_breite")
	var hip: Vector3 = t * Vector3(0, 0, s * w)
	var reach: float = (m.u("oberschenkel") + m.u("unterschenkel")) * 0.93
	var sc: float = m.bp["massstab"]
	for quer in [b.spreiz * sc, 0.08]:
		for dx in [0.0, -0.03, 0.03, -0.06, 0.06, -0.09, 0.09]:
			var p: Vector3 = hip + _fx * float(dx) + _re * float(s) * float(quer)
			var y := _boden(p, hip.y + 0.02)
			if not is_finite(y) or hip.y - y < 0.03 or Vector3(p.x, y, p.z).distance_to(hip) > reach:
				continue
			var ya := _boden(p + _fx * 0.02, hip.y + 0.02)
			var yb := _boden(p - _fx * 0.02, hip.y + 0.02)
			if is_finite(ya) and is_finite(yb) and absf(ya - y) < 0.012 and absf(yb - y) < 0.012:
				return Vector3(p.x, y, p.z)
	return null


func step(dt: float) -> void:
	if stand != "laeuft":
		b.mode = ""
		return
	_zeit += dt
	var N: int = m.n()
	var R := _rahmen(_s)
	var ist := _s + _versatz(R)
	# the back follows the line, softly
	var d := {}
	var fehl := 0.0
	for i in range(N - 1):
		var a0 := asin(clampf((R[i] as Transform3D).basis.x.y, -1.0, 1.0))
		var a1 := asin(clampf((R[i + 1] as Transform3D).basis.x.y, -1.0, 1.0))
		var z := rad_to_deg(a0 - a1)
		_sp[i] = move_toward(float(_sp[i]), z, dt * 60.0 * b.flott)
		fehl = maxf(fehl, absf(z - float(_sp[i])))
		d["sp%d" % i] = _sp[i]
		d["sy%d" % i] = 0.0
	var v: float = v_soll * b.flott * clampf(1.0 - fehl / 12.0, 0.0, 1.0) * clampf((voraus - (_s - ist)) / (voraus * 0.5), 0.0, 1.0)
	_s += v * dt
	_weg += v * dt
	var zyklus := weg_stand / beta
	var dauer := maxf(0.25, (1.0 - beta) * zyklus / maxf(0.02, v_soll * b.flott)) # s a step takes
	var steht := 0
	for i in range(N):
		for s in [-1, 1]:
			var key := "%d%d" % [i, s]
			var l: Dictionary = _bein[key]
			var D: Transform3D = R[i]
			var hip: Vector3 = D * Vector3(0, 0, s * m.u("halbe_breite"))
			var u := fposmod(_weg / zyklus + float(N - 1 - i) / N + (0.5 if s > 0 else 0.0), 1.0)
			var rest := maxf(0.0, beta - u) * zyklus              # so far he still goes in this stance
			if l["art"] == "steht":
				var weit: bool = (l["ft"] as Vector3).distance_to(hip) > (m.u("oberschenkel") + m.u("unterschenkel")) * 0.97
				if (u >= beta and not l.get("neu", false)) or weit:
					var z = _tritt(i, s, (1.0 - u) * zyklus * (1.0 if u >= beta else 0.0) + weg_stand * 0.5)
					l["art"] = "weg" if z == null else "schwingt"
					l["von"] = l["ft"]
					l["ziel"] = z
					l["t"] = 0.0
				elif u < beta:
					l["neu"] = false
			elif l["art"] == "weg" and u < beta * 0.6 and int(_zeit * 120.0) % 8 == i % 8:
				var z = _tritt(i, s, rest * 0.5)
				if z != null:
					l["art"] = "schwingt"
					l["von"] = m.foot_world(i, s)
					l["ziel"] = z
					l["t"] = 0.0
			var sd := "l" if s < 0 else "r"
			if l["art"] == "weg":
				d["hy%d%s" % [i, sd]] = 0.0
				d["hp%d%s" % [i, sd]] = 35.0
				d["kn%d%s" % [i, sd]] = 20.0
				continue
			var ft: Vector3 = l["ft"]
			if l["art"] == "schwingt":
				l["t"] = float(l["t"]) + dt / dauer
				var q := clampf(float(l["t"]), 0.0, 1.0)
				var von: Vector3 = l["von"]
				var nach: Vector3 = l["ziel"]
				var ob := maxf(von.y, nach.y) + 0.035
				ft = von.lerp(nach, smoothstep(0.2, 0.8, q))
				ft.y = lerpf(von.y, ob, smoothstep(0.0, 0.35, q)) if q < 0.5 else lerpf(ob, nach.y, smoothstep(0.65, 1.0, q))
				if q >= 1.0:
					l["art"] = "steht"
					l["ft"] = nach
					l["neu"] = u >= beta
					ft = nach
			if l["art"] == "steht":
				steht += 1
				var echt: Vector3 = m.foot_world(i, s)                 # where it really stands (it may have slipped)
				var ab := Vector3(echt.x - ft.x, 0.0, echt.z - ft.z)
				if ab.length() < 0.06:
					ft += ab * clampf(dt * 12.0, 0.0, 1.0)
					l["ft"] = ft
				ft.y -= 0.004
			var a: Array = b.leg_ik(s, D.affine_inverse() * ft)
			d["hy%d%s" % [i, sd]] = a[0]
			d["hp%d%s" % [i, sd]] = a[1]
			d["kn%d%s" % [i, sd]] = a[2]
	b.apply(d)
	if ist > _best + 0.01:
		_best = ist
		_still = 0.0
	else:
		_still += dt
	var letzt: Vector3 = m.segment_xf(N - 1).origin
	var x := (letzt - _o).dot(_fx)
	info = {"s": _s, "ist": ist, "steht": steht, "x": x, "fehl": fehl}
	if x > float(_hind["x0"] if _hind["offen"] else _hind["x1"]) + 0.12 and fehl < 3.0 and absf((m.segment_xf(N - 1) as Transform3D).basis.x.y) < 0.2:
		_ende("fertig", "")
	elif _still > 6.0:
		_ende("misslungen", "kommt nicht weiter")
	elif b._oben() < 0.25:
		_ende("misslungen", "umgefallen")


func _ende(wie: String, warum: String) -> void:
	stand = wie
	grund = warum
	if wie == "fertig":
		b.start_gang(b.gang)
	else:
		b.mode = ""


func abbrechen() -> void:
	if laeuft():
		_ende("misslungen", "abgebrochen")


# ==== was er kann (für «Auto-Power») ======================================================================================
# gemessen 30.12.2026: Segmente → [Mauer mit Power, Graben mit Power, Mauer ohne, Graben ohne] (m, 1 ×), je mit etwas Reserve
const KANN := {8: [0.30, 0.40, 0.25, 0.30], 6: [0.25, 0.25, 0.0, 0.0], 4: [0.15, 0.10, 0.0, 0.0]}


func kann() -> Dictionary:
	"""{klettert: h, weit: b} with the Power-Mode, {mauer, graben}: now (Power-Mode as it is). {} = 2 / 3 segments or another shape"""
	if m == null or not m.built_ok or m.n() < 4:
		return {}
	for k in ["massstab", "laenge_mittelteil", "halbe_breite", "oberschenkel", "unterschenkel", "masse_segment", "masse_bein", "moment_koerper", "moment_bein"]:
		var st := float(preload("res://scripts/roboter_modell.gd").START[k])
		if absf(float(m.bp[k]) - st) > 0.1 * st:
			return {}                                          # (measured only with the shape and drives it comes with)
	var w: Array = KANN[8 if m.n() >= 8 else 6 if m.n() >= 6 else 4]
	return {"klettert": w[0], "weit": w[1], "mauer": w[0] if m.power else w[2], "graben": w[1] if m.power else w[3]}


func anlauf(art: String, _hindernis: Dictionary) -> float:
	"""m from the middle of his head to the edge when he begins (the rest of the way belongs to the skill)"""
	return 0.25 if art == "weit" else 0.40


func bereit() -> bool:
	"""stands on his feet; if not, he gets up first"""
	if b.mode == "ablauf":
		return false
	if b._oben() < 0.6:
		b.start_ablauf("aufstehen")
		return false
	return true
